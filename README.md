# easypeppol

[![PyPI version](https://img.shields.io/pypi/v/easypeppol.svg)](https://pypi.org/project/easypeppol/)
[![License](https://img.shields.io/pypi/l/easypeppol.svg)](https://opensource.org/license/mit)

Send your UBL invoices through Peppol from Python with one call, together with the PDF and attachments.

- **No access point of your own.** The [Factuur Simpel Peppol API](https://www.budgetinvoice.com/features/peppol-api) checks your invoice, sends it over the Peppol network and follows its status.
- **Free to test.** With a Test key the invoice arrives in your own account and never at your customer.
- **No need to keep asking.** A [webhook](#webhooks) tells your server when an invoice is delivered, or why not.
- **No UBL needed.** Do you only have a PDF? The API [reads the invoice from it](#only-a-pdf), and sends it after your approval.
- **Nothing is sent twice.** Give each invoice a key of its own, and you can safely repeat a request.
- **Types** for every request, answer and error, and no other dependencies.

## Before you start

1. [Create an account](https://www.budgetinvoice.com/developers/getting-started) and a Test key in the Peppol & PDF API console.
2. Store the key as the environment variable `API_KEY` on your server. Never use this package in a browser or app: others can read your key there.
3. [Request activation](https://www.budgetinvoice.com/support) of the Peppol API for your company. You can already do the first request below without it.

## Install

```sh
pip install easypeppol
```

You need Python 3.11 or later.

## First request

Check that your Test key works:

```py
import os

from easypeppol import EasyPeppol

peppol = EasyPeppol(api_key=os.environ["API_KEY"])

answer = peppol.list_test_invoices()
print(answer["data"])
```

Do you use `asyncio`? Then call each method in a thread, such as `await asyncio.to_thread(peppol.list_test_invoices)`.

## Send an invoice

```py
import os
from base64 import b64encode
from pathlib import Path

from easypeppol import EasyPeppol

peppol = EasyPeppol(api_key=os.environ["API_KEY"])

answer = peppol.send_invoice(
    # Your own value for this invoice. Use it again when no answer comes.
    idempotency_key="invoice-2026-0001",
    body={"xml": b64encode(Path("invoice.xml").read_bytes()).decode()},
)
print(answer["data"]["submissionId"], answer["data"]["status"])
```

`xml` is one UBL invoice in base64, with the Peppol address of the recipient in it. Do you have the XML as a text? Then use `b64encode(xml.encode()).decode()`.

### With the PDF and attachments

```py
import os
from base64 import b64encode
from pathlib import Path

from easypeppol import EasyPeppol

peppol = EasyPeppol(api_key=os.environ["API_KEY"])

peppol.send_invoice(
    idempotency_key="invoice-2026-0002",
    body={
        "xml": b64encode(Path("invoice.xml").read_bytes()).decode(),
        "pdf": b64encode(Path("invoice.pdf").read_bytes()).decode(),
        "attachments": [
            {
                "filename": "work-order.pdf",
                "content": b64encode(Path("work-order.pdf").read_bytes()).decode(),
            },
        ],
    },
)
```

The API puts the files in the UBL invoice for you.

Do you still need to make the PDF? The [PDF API](https://www.budgetinvoice.com/developers/reference/pdf-api) creates it from your data. One API key can have the permissions for both APIs.

### Only a PDF

Does your software make no UBL? Then send the PDF:

```py
import os
from base64 import b64encode
from pathlib import Path

from easypeppol import EasyPeppol

peppol = EasyPeppol(api_key=os.environ["API_KEY"])

answer = peppol.send_pdf(
    idempotency_key="invoice-2026-0003",
    body={"pdf": b64encode(Path("invoice.pdf").read_bytes()).decode()},
)
print(answer["data"]["submissionId"], answer["data"]["status"])
```

The API reads the invoice with AI, which can make mistakes. So it sends nothing yet: the status becomes `awaiting_approval`, or `failed` when the PDF cannot be used. The [webhook message](#webhooks) and `get_status` then have a `review`, with the `invoice` that it read and the `problems` that it found. Compare the invoice with the PDF before you approve it:

```py
import os

from easypeppol import EasyPeppol

peppol = EasyPeppol(api_key=os.environ["API_KEY"])

peppol.approve_pdf(
    # The submissionId that send_pdf gave you.
    submission_id="4d1c2f0a-8b7e-4c55-9f43-2a6be1d07c38",
)
```

Is something wrong? Then correct `review.invoice` and send it along, whole, as `body={"invoice": invoice}`. Only the sender, `supplier`, cannot be changed. You have 7 days to approve an invoice.

With `"sendImmediately": True` next to `pdf`, an invoice goes out without your approval when the API finds nothing wrong. Otherwise it still waits for you.

## Webhooks

The invoice is sent in the background. With a webhook, your server gets a message as soon as the status changes, so you do not have to keep asking.

1. Open Webhooks in the [Peppol & PDF API console](https://app.budgetinvoice.com/api-console).
2. Fill in the address of your server for Test, for Live or for both. It has to start with `https://`.
3. Copy the signing secret there, and set it as the environment variable `WEBHOOK_SECRET` on your server. Test and Live each have their own.

Anyone who knows the address can send something to it, so check the signature of every message. That takes one more package:

```sh
pip install standardwebhooks
```

```py
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from standardwebhooks import Webhook, WebhookVerificationError

webhook = Webhook(os.environ["WEBHOOK_SECRET"])


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        try:
            # The signature is for the body as it came in, so do not parse it first.
            message = webhook.verify(body, dict(self.headers))
        except WebhookVerificationError:
            self.send_response(400)
            self.end_headers()
            return
        print(message["submissionId"], message["status"], message.get("errorMessage"))
        self.send_response(204)
        self.end_headers()


ThreadingHTTPServer(("", 3000), Handler).serve_forever()
```

Do you use Flask? Then check `request.get_data()`. In Django that is `request.body`, and in FastAPI `await request.body()`.

A message looks like this. [The reference](https://www.budgetinvoice.com/developers/reference/peppol-api#webhook) has all fields.

```json
{
  "submissionId": "bd9f47f3-7bc4-4760-a1dc-8c33df6496f3",
  "filename": "invoice-bd9f47f3.xml",
  "status": "delivered",
  "targetNetwork": "auto",
  "recipient": { "scheme": "0106", "id": "00844444" },
  "updatedAt": "2027-01-15T09:42:11.202Z"
}
```

- Answer within 10 seconds with a status from 200 to 299, and do heavy work after that. Otherwise the API tries again, seven more times in about a day.
- The same message can come more than once, with the same `webhook-id` in its headers. Process it once.
- Messages can come in a different order. Skip one with an older `updatedAt` than you already have.

With **Send test message** in the console you try your address. That message has `test: true` and is about an invoice that does not exist. [Read more about webhooks](https://www.budgetinvoice.com/developers/webhooks).

### Received invoices

Your webhook can also get the invoices and credit notes that you receive through Peppol, once you [turn on forwarding](https://www.budgetinvoice.com/developers/webhooks#received-documents). Such a message has the `type` `peppol.document.received`, while a message about a status has no `type`. Let your server handle both before you turn it on, and download the files within 30 days. The links in `files.ubl.url` and `files.pdf.url` need no API key: anyone who has them can download the files, so keep them secret.

## Wait until the invoice is sent

`send_invoice` answers as soon as the API has the invoice. Do you want to know that it was sent, without a webhook? Then use `send_and_wait`:

```py
import os
from base64 import b64encode
from pathlib import Path

from easypeppol import EasyPeppol

peppol = EasyPeppol(api_key=os.environ["API_KEY"])

answer = peppol.send_and_wait(
    idempotency_key="invoice-2026-0004",
    body={"xml": b64encode(Path("invoice.xml").read_bytes()).decode()},
)
data = answer["data"]
print(data["submissionId"], data["status"], data.get("errorMessage"))
```

**It does not wait until the recipient has the invoice.** That can take a while: often less than a minute, but sometimes several minutes. Use a [webhook](#webhooks) or [request the status](#request-the-status-yourself) to hear whether it was delivered.

Check the `status` that you get:

- `sent`: the network accepted the invoice and is delivering it, which can still fail.
- `failed`: the invoice was refused. You get no error for this. `errorMessage` says why, such as a recipient who is not on Peppol.
- `unconfirmed`: the network gave no answer. The invoice may have been sent, so ask the recipient before you send it again.
- `sending`: the time was up before it was known. The API goes on with the invoice, so do not send it again with another key. Call `send_and_wait` again with the same `idempotency_key` to wait longer.
- `delivered`: the recipient already has it, for example when you repeat a call.

It waits for a minute at most, or for the number of seconds in `timeout`. The API key needs the permissions to send and to request the status. Without the second one, the API still takes the invoice, and you get an error with its `submission_id`. For [only a PDF](#only-a-pdf), use a webhook.

## Request the status yourself

```py
import os

from easypeppol import EasyPeppol

peppol = EasyPeppol(api_key=os.environ["API_KEY"])

answer = peppol.get_status(
    # The submissionId that send_invoice gave you.
    submission_id="bd9f47f3-7bc4-4760-a1dc-8c33df6496f3",
)
print(answer["data"]["status"])
```

While the status is `sending`, `answer["data"]["sent"]` says whether the invoice went out.

## Statuses

| Status              | Meaning                                                                                        |
| ------------------- | ---------------------------------------------------------------------------------------------- |
| `reading`           | Only for a PDF without UBL: the API reads the invoice. You get no webhook message for this.    |
| `awaiting_approval` | Only for a PDF without UBL: the invoice waits for your approval.                               |
| `sending`           | The invoice is on its way. That often takes less than a minute, but sometimes several minutes. |
| `delivered`         | The invoice was delivered.                                                                     |
| `failed`            | The invoice was not delivered. `errorMessage` says why. Send it again with a new key.          |
| `unconfirmed`       | The network did not confirm the delivery. Ask the recipient before you send the invoice again. |

## Errors

An error from the API is an `ApiError`:

```py
import os
from base64 import b64encode
from pathlib import Path

from easypeppol import ApiError, EasyPeppol

peppol = EasyPeppol(api_key=os.environ["API_KEY"])

try:
    peppol.send_invoice(
        idempotency_key="invoice-2026-0005",
        body={"xml": b64encode(Path("invoice.xml").read_bytes()).decode()},
    )
except ApiError as error:
    # Without an answer from the API it is another error, such as a TimeoutError.
    print(error.status, error.code, error.message, error.request_id)
```

- `status` and `code` are for your code. [All codes](https://www.budgetinvoice.com/developers/errors) are in the documentation. The API can add codes, so go by `status` for a code that you do not know.
- `errors` has the field and the message of each error in your input.
- `request_id` lets support find the request. Keep it in your log. Only an error that does not reach the API has none.
- `submission_id` is the submission that the API already has: the earlier one when the `code` is `duplicate_invoice`, if you sent that one with the API, or the new one after `send_and_wait`.
- `problems` is what is wrong in the invoice when the `code` is `invoice_has_problems`, after `approve_pdf`.

### Repeat a request

When a request goes over a [limit](https://www.budgetinvoice.com/developers/limits), the package waits for as long as the API asks and repeats it, at most two times. When the API asks for more than a minute, you get the error at once, with the number of seconds in `retry_after`.

It repeats nothing else, because the invoice may already have been accepted. When no answer comes within five minutes, or one with status 500 or 503, repeat the request yourself with the same `idempotency_key`. The invoice is then not sent twice: you get the first submission back, with the status that it has by then. Check that status, because it can already be `failed`.

`approve_pdf` has no key. When no answer comes, request the status first: with `awaiting_approval` you can approve the invoice again.

## Go live

Replace the Test key, which starts with `fs_test_`, by a Live key, which starts with `fs_live_`. Do you use a webhook? Then set the Live signing secret with it. Your code stays the same, but `list_test_invoices` only works with a Test key. With a Live key the invoice really goes to your customer and you [pay per invoice](https://www.budgetinvoice.com/features/peppol-api).

## Options

```py
import os
import urllib.request

from easypeppol import EasyPeppol


def urlopen(request, timeout):
    response = urllib.request.urlopen(request, timeout=timeout)
    print(response.status, response.headers["x-request-id"])
    return response


peppol = EasyPeppol(
    api_key=os.environ["API_KEY"],
    # How often a request over a limit is repeated. 0 turns it off.
    max_retries=5,
    # Your own urlopen, such as one with a shorter time limit. This one keeps a log.
    urlopen=urlopen,
)

peppol.list_test_invoices()
```

`base_url` is for another address of the API than `https://api.budgetinvoice.com`.

## Versions

This package follows [semantic versioning](https://semver.org). A new major version is a change that can ask something of your code. A minor version can add to the types what the API has added, such as a status. An older version keeps working for as long as the [version of the API](https://www.budgetinvoice.com/developers/versions) that it calls.

## Support

Read the [API reference](https://www.budgetinvoice.com/developers/reference/peppol-api). Does the package not do what it should? [Open an issue](https://github.com/dashweb-bv/easypeppol-python/issues), without an API key or an invoice in it. For your account and your invoices, [ask us](https://www.budgetinvoice.com/support).

This package is made by Dashweb B.V., the company behind Factuur Simpel, and not by OpenPeppol.

[MIT license](https://opensource.org/license/mit)
