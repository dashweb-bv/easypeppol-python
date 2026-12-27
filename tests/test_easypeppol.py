import inspect
import json
import pickle
import socket
import threading
import time
import traceback
import unittest
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch
from urllib.request import urlopen

from easypeppol import ApiError, EasyPeppol

ID = "bd9f47f3-7bc4-4760-a1dc-8c33df6496f3"
INVOICE = {"idempotency_key": "invoice-1", "body": {"xml": "PEludm9pY2UvPg=="}}


class Api(BaseHTTPRequestHandler):
    """Takes the place of the API: keeps the requests and answers one by one."""

    requests = []
    answers = []

    def answer(self):
        length = int(self.headers["Content-Length"] or 0)
        body = json.loads(self.rfile.read(length)) if length else None
        self.requests.append((f"{self.command} {self.path}", self.headers, body))
        if not self.answers:
            # Without an answer the request hangs, longer than a test waits.
            time.sleep(30)
            return
        status, answer, headers = self.answers.pop(0)
        self.send_response(status)
        for name, value in headers.items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(json.dumps(answer).encode())

    do_GET = do_POST = answer

    def log_message(self, *args):
        pass


def answer(data, status=200, **headers):
    return status, data, {name.replace("_", "-"): value for name, value in headers.items()}


def answer_with(status, **fields):
    return answer({"data": {"submissionId": ID, "status": status, **fields}})


class EasyPeppolTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Api)
        cls.server.daemon_threads = True
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        self.peppol = EasyPeppol(api_key="fs_test_key", base_url=self.url)

    def answer(self, *answers):
        Api.requests[:] = []
        Api.answers[:] = answers

    def test_sends_an_invoice_and_requests_its_status(self):
        self.answer(answer_with("sending", success=True), answer_with("delivered"))
        sent = self.peppol.send_invoice(**INVOICE)["data"]
        self.assertEqual(sent, {"submissionId": ID, "status": "sending", "success": True})
        status = self.peppol.get_status(submission_id=sent["submissionId"])["data"]
        self.assertEqual(status["status"], "delivered")

        (send, headers, body), (check, *_) = Api.requests
        self.assertEqual(send, "POST /v1/peppol/invoice")
        self.assertEqual(headers["Authorization"], "Bearer fs_test_key")
        self.assertEqual(headers["Idempotency-Key"], "invoice-1")
        self.assertEqual(headers["Content-Type"], "application/json")
        self.assertRegex(headers["User-Agent"], r"^easypeppol-python/\d+\.\d+\.\d+$")
        self.assertEqual(body, INVOICE["body"])
        self.assertEqual(check, f"GET /v1/peppol/invoice/{ID}")

    def test_sends_the_invoice_that_it_read_back_as_it_came(self):
        # A field that this version does not know must not get lost.
        invoice = {"number": "ABCD.0001", "newField": {"a_b": None}, "note": "é€"}
        self.answer(answer_with("awaiting_approval", review={"invoice": invoice}), answer_with("sending"))
        read = self.peppol.get_status(submission_id=ID)["data"]["review"]["invoice"]
        self.peppol.approve_pdf(submission_id=ID, body={"invoice": read})
        self.assertEqual(Api.requests[1][2], {"invoice": invoice})

    def test_gives_an_error_of_the_api_as_an_api_error(self):
        problems = [{"code": "total", "field": "lines", "message": "Wrong", "blocking": True}]
        error = {
            "code": "duplicate_invoice",
            "message": "This invoice number was already sent.",
            "requestId": ID,
            "submissionId": ID,
            "problems": problems,
        }
        self.answer(answer(error, 409))
        with self.assertRaises(ApiError) as caught:
            self.peppol.send_invoice(**INVOICE)
        # Also after a queue sent it to another process.
        for given in (caught.exception, pickle.loads(pickle.dumps(caught.exception))):
            self.assertEqual(str(given), error["message"])
            self.assertEqual(given.message, error["message"])
            self.assertEqual((given.status, given.code), (409, "duplicate_invoice"))
            self.assertEqual((given.request_id, given.submission_id), (ID, ID))
            self.assertEqual(given.problems, problems)
            self.assertIsNone(given.errors)
            self.assertIsNone(given.retry_after)
        self.assertEqual(len(Api.requests), 1)

    def test_repeats_the_same_request_after_a_limit(self):
        limited = {"code": "rate_limit_exceeded", "message": "Too many requests"}
        self.answer(answer(limited, 429, Retry_After="1"), answer_with("sending"))
        body = {"xml": "PEludm9pY2UvPg=="}
        # The caller uses the object for the next invoice in the meantime.
        with patch("easypeppol._http.time.sleep", side_effect=lambda _: body.clear()) as wait:
            self.peppol.send_invoice(body=body, idempotency_key="invoice-1")
        wait.assert_called_once_with(1)
        self.assertEqual([body for *_, body in Api.requests], [INVOICE["body"]] * 2)

    def test_gives_the_received_documents_of_all_pages(self):
        self.answer(
            answer({"data": [{"documentId": "1"}], "nextCursor": "a&b"}),
            answer({"data": [{"documentId": "2"}], "nextCursor": None}),
        )
        found = self.peppol.list_received_documents_all(fetched=False)
        self.assertEqual([item["documentId"] for item in found], ["1", "2"])
        self.assertEqual(
            [request for request, *_ in Api.requests],
            [
                "GET /v1/peppol/received-documents?fetched=false&limit=100",
                "GET /v1/peppol/received-documents?fetched=false&limit=100&cursor=a%26b",
            ],
        )

    def test_sends_an_invoice_and_waits_until_it_is_sent(self):
        self.answer(answer_with("sending"), answer_with("sending", sent=True))
        self.assertEqual(
            self.peppol.send_and_wait(**INVOICE),
            {"data": {"submissionId": ID, "status": "sent"}},
        )

    def test_stops_when_the_time_is_up(self):
        self.answer(answer_with("sending"))
        start = time.monotonic()
        # The check is after a second, so a busy computer has time to make it.
        answer = self.peppol.send_and_wait(**INVOICE, timeout=4)
        self.assertEqual(answer["data"]["status"], "sending")
        self.assertLess(time.monotonic() - start, 7)
        self.assertEqual(len(Api.requests), 2)
        waits = inspect.signature(EasyPeppol.send_and_wait).parameters["timeout"]
        self.assertEqual(waits.default, 60)

    def test_sends_nothing_after_the_time_is_up(self):
        connect = socket.create_connection
        time_is_up = threading.Event()

        def slowly(*args, **options):
            time_is_up.wait(10)
            return connect(*args, **options)

        self.answer()
        threads = threading.enumerate()
        with (
            patch("easypeppol._http.TIME_LIMIT_SECONDS", 0.2),
            patch("socket.create_connection", slowly),
        ):
            peppol = EasyPeppol(api_key="fs_test_key", base_url=self.url)
            with self.assertRaisesRegex(TimeoutError, "no answer in time"):
                peppol.send_invoice(**INVOICE)
            (sending,) = (one for one in threading.enumerate() if one not in threads)
            time_is_up.set()
            sending.join(10)
        self.assertFalse(sending.is_alive())
        self.assertEqual(Api.requests, [])

    def test_takes_other_numbers(self):
        self.answer(answer_with("sending"), answer_with("delivered"))
        sent = self.peppol.send_and_wait(**INVOICE, timeout=Decimal("9.5"))
        self.assertEqual(sent["data"]["status"], "delivered")
        peppol = EasyPeppol(api_key="fs_test_key", base_url=self.url, max_retries=float("nan"))
        limited = answer({"code": "rate_limit_exceeded", "message": ""}, 429, Retry_After="1")
        self.answer(limited, limited)
        with self.assertRaises(ApiError):
            peppol.send_invoice(**INVOICE)
        self.assertEqual(len(Api.requests), 1)

    def test_uses_the_given_urlopen(self):
        limits = []

        def own(request, timeout):
            limits.append(timeout)
            return urlopen(request, timeout=timeout)

        peppol = EasyPeppol(api_key="fs_test_key", base_url=self.url, urlopen=own)
        # urllib itself raises an error for this status and follows a redirect.
        self.answer(answer({"code": "unauthorized", "message": "No"}, 401))
        with self.assertRaises(ApiError) as caught:
            peppol.list_test_invoices()
        self.assertEqual(caught.exception.status, 401)
        self.answer(answer(None, 302, Location=f"{self.url}/other"), answer({"data": []}))
        peppol.list_test_invoices()
        self.assertIsNone(Api.requests[1][1]["Authorization"])
        self.answer(answer_with("sending"), answer_with("delivered"))
        peppol.send_and_wait(**INVOICE)
        *requests, check = limits
        self.assertEqual(requests, [300, 300, 300])
        self.assertEqual(check, 30)

    def test_gives_another_error_without_an_answer_and_without_the_key(self):
        nothing = ThreadingHTTPServer(("127.0.0.1", 0), Api)
        nothing.server_close()
        closed = f"http://127.0.0.1:{nothing.server_port}"
        peppol = EasyPeppol(api_key="fs_test_key", base_url=closed)
        try:
            peppol.send_invoice(**INVOICE)
            self.fail("There was no error")
        except ConnectionRefusedError as error:
            # With the variables of each step, as a crash report has them.
            steps = traceback.TracebackException.from_exception(error, capture_locals=True)
            self.assertNotIn("fs_test_key", "".join(steps.format()))

    def test_sends_nothing_after_a_mistake(self):
        self.answer()
        for key in (None, "", " ", "fs_test\nkey"):
            with self.assertRaisesRegex(ValueError, "^api_key is missing or not valid$"):
                EasyPeppol(api_key=key)
        for mistake in (
            {"idempotency_key": ""},
            {"timeout": "1.3"},
            {"timeout": float("inf")},
            {"body": {"xml": b"PEludm9pY2UvPg=="}},
            {"body": {"xml": "", "number": float("nan")}},
        ):
            with self.assertRaises((TypeError, ValueError)):
                self.peppol.send_and_wait(**{**INVOICE, **mistake})
        self.assertEqual(Api.requests, [])


if __name__ == "__main__":
    unittest.main()
