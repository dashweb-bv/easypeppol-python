import math
import time
from typing import Literal, NotRequired, TypedDict

from ._error import ApiError
from ._generated import types
from ._generated.client import USER_AGENT, Operations
from ._http import Http, UrlOpen

FIRST_PAUSE_SECONDS = 1
LONGEST_PAUSE_SECONDS = 5
LONGEST_CHECK_SECONDS = 30


class SendAndWaitResponseData(TypedDict):
    submissionId: str
    status: Literal["sent", "sending", "delivered", "failed", "unconfirmed"]
    """`sending` when the time was up before it was known."""
    errorMessage: NotRequired[str]


class SendAndWaitResponse(TypedDict):
    data: SendAndWaitResponseData


class EasyPeppol(Operations):
    """The API with one API key. Use it on a server only."""

    def __init__(
        self,
        *,
        api_key: str | None,
        base_url: str = "https://api.budgetinvoice.com",
        max_retries: int = 2,
        urlopen: UrlOpen | None = None,
    ) -> None:
        """
        :param api_key: Starts with `fs_test_` or `fs_live_`, which decides
            between Test and Live.
        :param base_url: The address of the API, when it is another one than the
            default.
        :param max_retries: How often a request that goes over a limit is
            repeated, after the wait that the API asks for: 2 times by default. A
            wait of more than a minute gives the error at once.
        :param urlopen: Your own `urlopen`, such as one with a proxy or a log.
        """
        super().__init__(
            Http(
                USER_AGENT,
                api_key=api_key,
                base_url=base_url,
                max_retries=max_retries,
                urlopen=urlopen,
            )
        )

    def send_and_wait(
        self,
        *,
        body: types.PeppolInvoiceDetailsRequest | types.PeppolInvoiceRequest,
        idempotency_key: str,
        timeout: float = 60,
    ) -> SendAndWaitResponse:
        """Send one invoice or credit note and wait until it is sent

        **It does not wait until the recipient has the invoice.** That can take a while: often less than a minute, but sometimes several minutes. Use a [webhook](https://www.budgetinvoice.com/developers/webhooks) or `get_status` to hear whether it was delivered.

        It sends the invoice as `send_invoice` does, from its `details` or from your own UBL in `xml`, and then requests the status every few seconds, so the API key needs the permission for both.

        - `sent`: the network accepted the invoice and is delivering it, which can still fail.
        - `failed`: the invoice was refused. This raises no error, so check the status. `errorMessage` says what went wrong.
        - `unconfirmed`: the network gave no answer. The invoice may have been sent, so ask the recipient before you send it again.
        - `sending`: the time was up before it was known. The API goes on with the invoice, so do not send it again with another key. Call this again with the same `idempotency_key` to wait longer.
        - `delivered`: the recipient already has it, for example when you repeat a call.
        - An error with a `submission_id` means that the API already has the invoice, so do not send it again with another key. You get one when the API key does not have the permission to request the status.

        :param idempotency_key: Your own value for this invoice, which makes it safe to call this again.
        :param timeout: How long to wait at most, in seconds, from the moment that the API accepted the invoice: a minute by default.
        """
        # Mistakes have to show before the invoice is sent.
        if not idempotency_key:
            raise ValueError("idempotency_key is missing")
        if not math.isfinite(timeout):
            raise ValueError("timeout is not a number of seconds")
        # Another type of number, such as a Decimal, cannot be added to the time.
        timeout = float(timeout)

        sent = self.send_invoice(body=body, idempotency_key=idempotency_key)["data"]
        submission_id = sent["submissionId"]
        status: str = sent["status"]
        error_message = sent.get("errorMessage")
        end = time.monotonic() + timeout
        pause = FIRST_PAUSE_SECONDS
        while status == "sending" and time.monotonic() + pause < end:
            time.sleep(pause)
            pause = min(pause + 1, LONGEST_PAUSE_SECONDS)
            left = max(end - time.monotonic(), 0.001)
            # The loop repeats, so that the time limit counts for that too.
            check = Operations(self._http.once(min(left, LONGEST_CHECK_SECONDS)))
            try:
                now = check.get_status(submission_id=submission_id)["data"]
                status = "sent" if now.get("sent") else now["status"]
                error_message = now.get("errorMessage")
            except ApiError as error:
                if error.status < 500 and error.status != 429:
                    error.submission_id = submission_id
                    raise
                pause = max(pause, error.retry_after or 0)
            except Exception:
                # Anything else can be over at the next check.
                continue
        data = {"submissionId": submission_id, "status": status}
        if error_message:
            data["errorMessage"] = error_message
        return {"data": data}  # type: ignore[typeddict-item]
