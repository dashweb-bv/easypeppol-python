import json
import re
import socket
import time
from collections.abc import Callable, Iterator, Mapping
from concurrent.futures import Future
from contextlib import suppress
from contextvars import copy_context
from copy import copy
from email.message import Message
from http.client import HTTPException
from threading import Thread
from typing import Any, Protocol
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import (
    HTTPErrorProcessor,
    HTTPHandler,
    HTTPSHandler,
    Request,
    build_opener,
)

from ._error import ApiError

MAX_WAIT_SECONDS = 60
# Long enough to send large files over a slow connection.
TIME_LIMIT_SECONDS = 5 * 60


class UrlOpen(Protocol):
    """A function such as `urllib.request.urlopen`."""

    def __call__(self, request: Request, /, *, timeout: float) -> Any: ...


class _EveryAnswer(HTTPErrorProcessor):
    """Gives a redirect and an error as they are, and so follows no redirect."""

    def http_response(self, request, response):
        return response

    https_response = http_response


class _Request(Request):
    """A request that another thread can stop."""

    stopped = False
    sock: socket.socket | None = None

    def stop(self) -> None:
        self.stopped = True
        if self.sock:
            # The shutdown of a TLS socket itself first turns the encryption off.
            with suppress(OSError):
                socket.socket.shutdown(self.sock, socket.SHUT_RDWR)


class _Stoppable:
    """Makes the connection of a request that can stop."""

    def do_open(self, http_class, request, **options):
        class Connection(http_class):
            def connect(self):
                super().connect()
                request.sock = self.sock
                if request.stopped:
                    raise TimeoutError("The time was up before the request was sent")

        return super().do_open(Connection, request, **options)


class _HttpHandler(_Stoppable, HTTPHandler):
    pass


class _HttpsHandler(_Stoppable, HTTPSHandler):
    pass


class Http:
    """Makes the requests of the client."""

    def __init__(
        self,
        user_agent: str,
        *,
        api_key: str | None,
        base_url: str,
        max_retries: int,
        urlopen: UrlOpen | None,
    ) -> None:
        # The name says to tools that report a crash that they must hide it.
        api_key = (api_key or "").strip()
        # The error of urllib for a key with a wrong character shows the key.
        if not re.fullmatch(r"[\x21-\x7e]+", api_key):
            raise ValueError("api_key is missing or not valid")
        self._api_key = api_key
        self._user_agent = user_agent
        self._base_url = base_url.removesuffix("/")
        self._max_retries = max_retries
        self._time_limit: float = TIME_LIMIT_SECONDS
        self._urlopen = (
            urlopen or build_opener(_EveryAnswer, _HttpHandler, _HttpsHandler).open
        )

    def once(self, time_limit: float) -> "Http":
        """The same, but it repeats nothing and waits for this number of seconds."""
        http = copy(self)
        http._max_retries = 0
        http._time_limit = min(time_limit, TIME_LIMIT_SECONDS)
        return http

    def request(
        self,
        method: str,
        route: str,
        *,
        query: Mapping[str, Any] | None = None,
        body: Mapping[str, Any] | None = None,
        idempotency_key: str | None = None,
        **path: str,
    ) -> Any:
        """The answer of the API, or an ApiError."""
        for name, value in path.items():
            # An empty ID would call another route.
            if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", value):
                raise ValueError(f"{name} is missing or not valid")
        if idempotency_key is not None:
            idempotency_key = str(idempotency_key)
            # The rule of the API. The error of urllib for another key shows the
            # API key.
            if not re.fullmatch(r"[\x21-\x7e]+", idempotency_key):
                raise ValueError("idempotency_key is missing or not valid")
        url = self._base_url + route.format(**path)
        given = {
            name: str(value).lower() if isinstance(value, bool) else value
            for name, value in (query or {}).items()
            if value is not None
        }
        if given:
            url += f"?{urlencode(given)}"
        # Before the first attempt, so that a repeated request is the same one.
        data = None if body is None else json.dumps(body, allow_nan=False).encode()

        retries = 0
        while True:
            request = _Request(url, data, method=method)
            # A redirect that a function of the caller follows does not get it.
            request.add_unredirected_header("Authorization", f"Bearer {self._api_key}")
            request.add_header("User-Agent", self._user_agent)
            if idempotency_key is not None:
                request.add_header("Idempotency-Key", idempotency_key)
            if data is not None:
                request.add_header("Content-Type", "application/json")
            status, headers, content = self._send(request)
            retry_after = _seconds(headers.get("Retry-After"))
            # Only a request over a limit was certainly not carried out.
            if (
                status != 429
                # Written so that a `max_retries` that is not a number repeats nothing.
                or not retries < self._max_retries
                or retry_after is None
                or retry_after > MAX_WAIT_SECONDS
            ):
                break
            retries += 1
            time.sleep(retry_after)

        answer = _json_object(content)
        # A server in between can answer with a page of its own.
        if 200 <= status < 300 and "data" in answer:
            return answer
        error = ApiError(
            answer.get("message") or f"The API answered with HTTP status {status}"
        )
        error.status = status
        error.code = answer.get("code")
        error.errors = answer.get("errors")
        error.request_id = answer.get("requestId") or headers.get("x-request-id")
        error.retry_after = retry_after
        error.submission_id = answer.get("submissionId")
        error.problems = answer.get("problems")
        raise error

    def _send(self, request: _Request) -> tuple[int, Message, bytes]:
        """The status, the headers and the content of the answer."""

        def read() -> tuple[int, Message, bytes]:
            try:
                response = self._urlopen(request, timeout=self._time_limit)
            except HTTPError as error:
                response = error
            with response:
                return response.status, response.headers, response.read()

        def run() -> None:
            try:
                result.set_result(read())
            except BaseException as error:
                result.set_exception(error)

        # The time limit of urllib is for each step, such as the connection to
        # each address of the API, and not for the whole. So this waits for a
        # thread, and stops the request when the time is up: nothing may be sent
        # after the caller has the error.
        result: Future[tuple[int, Message, bytes]] = Future()
        Thread(target=copy_context().run, args=(run,), daemon=True).start()
        try:
            error = result.exception(self._time_limit)
        except TimeoutError:
            request.stop()
            error = TimeoutError("The API gave no answer in time")
        if error is None:
            return result.result()
        if isinstance(error, URLError) and isinstance(error.reason, OSError):
            error = error.reason
        if isinstance(error, HTTPException) and not isinstance(error, OSError):
            error = ConnectionError(f"The answer of the API was broken off: {error!r}")
        if isinstance(error, OSError):
            # Without the steps of urllib, which hold the API key: a tool that
            # reports a crash can show those.
            error = error.with_traceback(None)
        raise error


def all_pages(get_page: Callable[[str | None], Any]) -> Iterator[Any]:
    """The records of all pages, one page at a time."""
    cursor = None
    while True:
        page = get_page(cursor)
        yield from page["data"]
        cursor = page.get("nextCursor")
        if not cursor:
            return


def _seconds(header: str | None) -> int | None:
    """The wait in a Retry-After, which can also hold a date."""
    return int(header) if re.fullmatch("[1-9][0-9]*", header or "") else None


def _json_object(content: bytes) -> dict[str, Any]:
    """The answer. A server in between can answer without JSON."""
    try:
        answer = json.loads(content)
    except ValueError:
        return {}
    return answer if isinstance(answer, dict) else {}
