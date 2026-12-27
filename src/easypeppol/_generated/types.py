# Generated; do not edit.

from typing import Literal, NotRequired, TypeAlias, TypedDict

__all__ = [
    "ApiFieldError",
    "ApiErrorBody",
    "PeppolInvoiceConflict",
    "PeppolInvoiceAttachment",
    "PeppolInvoiceRequest",
    "PeppolInvoiceCustomer",
    "PeppolInvoiceLine",
    "PeppolInvoiceDetails",
    "PeppolInvoiceDetailsRequest",
    "PeppolInvoiceResponseData",
    "PeppolInvoiceResponse",
    "ReadInvoiceParty",
    "ReadInvoiceLine",
    "ReadInvoiceVat",
    "ReadInvoice",
    "PeppolPdfTotals",
    "PeppolPdfProblem",
    "PeppolPdfReview",
    "PeppolInvoiceStatusResponseData",
    "PeppolInvoiceStatusResponse",
    "PeppolPdfInvoiceResponseData",
    "PeppolPdfInvoiceResponse",
    "PeppolPdfInvoiceRequest",
    "PeppolPdfInvoiceConflict",
    "PeppolPdfInvoiceProblems",
    "PeppolPdfInvoiceApproval",
    "PeppolReceivedDocumentSupplier",
    "PeppolReceivedDocumentUbl",
    "PeppolReceivedDocumentPdf",
    "PeppolReceivedDocumentFiles",
    "PeppolReceivedDocument",
    "PeppolReceivedDocumentResponse",
    "PeppolReceivedDocumentListItem",
    "PeppolReceivedDocumentsResponse",
    "SampleInvoice",
    "SampleInvoicesResponse",
    "ApiErrorCode",
    "ApiErrorProblem",
]


class ApiFieldError(TypedDict):
    field: str
    """The field with the error, as a path from the request body such as `attachments[0].filename`, or the name of a header or path parameter.

    Example: `attachments[0].filename`
    """

    message: str
    """What is wrong with it.

    Example: `filename must not contain a path or a line break`
    """


class ApiErrorBody(TypedDict):
    code: str
    """What went wrong, for your code. A code keeps its meaning, but new codes can be added: handle a code that you do not know by the HTTP status.

    Example: `validation_failed`
    """

    message: str
    """The same in English, for a person or a log. The text can change, so do not let your code depend on it.

    Example: `xml must be base64 encoded`
    """

    errors: NotRequired[list["ApiFieldError"]]
    """The fields with an error, when the input is wrong."""

    requestId: NotRequired[str]
    """The ID of this request, also in the `x-request-id` header of every answer. Send it to support, so that they can find the request.

    Example: `0b8f5d0e-5c0f-4f3e-9d0a-7f0f1f6a2c11`
    """

    statusCode: NotRequired[float]
    """Deprecated.

    The HTTP status, on some errors only. Use the status of the response.

    Example: `400`
    """

    error: NotRequired[str]
    """Deprecated.

    The name of the HTTP status, on some errors only. Use `code`.

    Example: `Bad Request`
    """


class PeppolInvoiceConflict(TypedDict):
    code: Literal["idempotency_key_reused", "duplicate_invoice"]
    """Both mean that nothing was sent, because we already have a submission.

    Example: `duplicate_invoice`
    """

    message: str
    """The same in English, for a person or a log. The text can change, so do not let your code depend on it.

    Example: `xml must be base64 encoded`
    """

    errors: NotRequired[list["ApiFieldError"]]
    """The fields with an error, when the input is wrong."""

    requestId: NotRequired[str]
    """The ID of this request, also in the `x-request-id` header of every answer. Send it to support, so that they can find the request.

    Example: `0b8f5d0e-5c0f-4f3e-9d0a-7f0f1f6a2c11`
    """

    statusCode: NotRequired[float]
    """Deprecated.

    The HTTP status, on some errors only. Use the status of the response.

    Example: `400`
    """

    error: NotRequired[str]
    """Deprecated.

    The name of the HTTP status, on some errors only. Use `code`.

    Example: `Bad Request`
    """

    submissionId: NotRequired[str]
    """For `duplicate_invoice`: the earlier submission with this invoice number. Absent when it was sent through bulk sending.

    Example: `6c5f0f5e-2f1d-4c8e-9a55-3e1b2a7d9c01`
    """


class PeppolInvoiceAttachment(TypedDict):
    filename: str
    """The file name that the recipient sees. Its extension must match the file: `.pdf`, `.png`, `.jpg`, `.jpeg`, `.csv`, `.xlsx` or `.ods`.

    Example: `work-order-1001.pdf`
    """

    content: str
    """Base64-encoded content of a PDF, PNG, JPEG, CSV, XLSX or ODS file, the file types of Peppol BIS Billing 3.0. A spreadsheet with macros is refused."""

    description: NotRequired[str]
    """A short description that the recipient sees with the file, such as `Work order`.

    Example: `Work order`
    """


class PeppolInvoiceRequest(TypedDict):
    xml: str
    """Base64-encoded content of a single UBL XML invoice document (ZIP is not supported)."""

    targetNetwork: NotRequired[Literal["auto", "peppol", "ksef"]]
    """Optional routing preference. Defaults to `auto` (recommended). With a Test key, the network is always `peppol`.

    Default: `auto`

    Example: `auto`
    """

    pdf: NotRequired[str]
    """Optional base64-encoded PDF of the invoice. We add it to the UBL invoice before the files that the XML already has, named after the invoice number, such as `ABCD.0001.pdf`. Leave it out when the XML already holds the invoice PDF."""

    attachments: NotRequired[list["PeppolInvoiceAttachment"]]
    """Optional supporting documents, such as a work order. We add them to the UBL invoice after the files that the XML already has. At most 10 files, and the invoice can hold at most 10 files in all, `pdf` and the files of the XML included; with `pdf`, at most 10 MB together before base64."""


class PeppolInvoiceCustomer(TypedDict):
    name: str
    """The name of the company.

    Example: `Klant A`
    """

    street: str
    """The street and house number.

    Example: `Klantweg 10`
    """

    zip: NotRequired[str | None]
    """The postal code. Required from a company in the Netherlands to a customer in the Netherlands.

    Example: `3511 AA`
    """

    city: str
    """The city.

    Example: `Utrecht`
    """

    country: str
    """The country as an ISO 3166-1 alpha-2 code.

    Example: `NL`
    """

    companyNumber: NotRequired[str | None]
    """The company registration number: a KVK number or OIN in the Netherlands, an enterprise number in Belgium.

    Example: `87654321`
    """

    vatNumber: NotRequired[str | None]
    """The VAT number, with its country code. Required with `zeroVatReason` `reverse_charge` or `intra_community`.

    Example: `NL000923456B26`
    """

    peppolId: NotRequired[str | None]
    """The Peppol ID that the invoice goes to, as the scheme and the number. Left out, it is the one that `companyNumber` or `vatNumber` stands for, such as `0106:87654321` for KVK number 87654321.

    Example: `0106:87654321`
    """


class PeppolInvoiceLine(TypedDict):
    description: str
    """What the line is for. The first row is the name of the item, the rows below it are its description.

    Example: `Advies`
    """

    quantity: NotRequired[float]
    """The quantity. Left out, it is 1.

    Example: `2`
    """

    unit: NotRequired[Literal["HUR", "DAY", "WEE", "MON", "ANN", "H87", "KMT", "MTR", "MTK", "MTQ", "KGM", "LTR"] | None]
    """UN/ECE code of the unit, such as `HUR` for an hour, or null for no unit

    Example: `HUR`
    """

    unitPrice: float
    """The price of one unit in euros, before the discount of the line. Negative on a line that takes an amount off, such as a deposit that you invoiced before.

    Example: `50`
    """

    vatRate: float
    """The VAT rate, as a percentage. With 0, `zeroVatReason` says why.

    Example: `21`
    """

    discountPercent: NotRequired[float | None]
    """A discount on this line, as a percentage.

    Example: `10`
    """

    discountAmount: NotRequired[float | None]
    """A discount on this line, as an amount instead of a percentage. It includes VAT when the prices do.

    Example: `25`
    """


class PeppolInvoiceDetails(TypedDict):
    type: NotRequired[Literal["invoice", "credit_note"]]
    """Whether it is an invoice or a credit note. Give all amounts of a credit note as positive amounts.

    Default: `invoice`

    Example: `invoice`
    """

    number: str
    """The number of the invoice or credit note. With a Live key you send each number once.

    Example: `ABCD.0001`
    """

    issueDate: str
    """The invoice date.

    Example: `2027-01-15`
    """

    dueDate: NotRequired[str | None]
    """The day on which it has to be paid. Required when there is an amount to pay, unless you collect it with `payment` `direct_debit`.

    Example: `2027-01-29`
    """

    deliveryDate: NotRequired[str | None]
    """The day on which you delivered. Required with `zeroVatReason` `intra_community`.

    Example: `2027-01-14`
    """

    reference: NotRequired[str | None]
    """The order number or other reference of the customer. Peppol asks for one, so without it the customer gets the number of the invoice as the reference. Required for a Dutch government body, whose Peppol ID starts with `0190:`.

    Example: `PO-1`
    """

    creditedInvoice: NotRequired[str | None]
    """The number of the invoice that a credit note is about. Required on a credit note, and only there.

    Example: `ABCD.0001`
    """

    customer: "PeppolInvoiceCustomer"
    """The company that gets the invoice."""

    lines: list["PeppolInvoiceLine"]
    """The lines of the invoice. We calculate the totals and VAT."""

    pricesIncludeVat: NotRequired[bool]
    """Whether the prices and discount amounts include VAT. Left out, they do not.

    Example: `false`
    """

    discountPercent: NotRequired[float | None]
    """A discount on the whole invoice, as a percentage.

    Example: `10`
    """

    discountAmount: NotRequired[float | None]
    """A discount on the whole invoice, as an amount instead of a percentage. It includes VAT when the prices do.

    Example: `25`
    """

    zeroVatReason: NotRequired[Literal["reverse_charge", "intra_community", "export", "exempt", "zero_rate"]]
    """Why the lines with `vatRate` 0 have no VAT. Required when there is such a line. `reverse_charge`: the customer pays the VAT. `intra_community`: goods to a company in another EU country. `export`: goods to a country outside the EU. `exempt`: what you sell is exempt, or your company uses a small business scheme. `zero_rate`: the rate is 0%.

    Example: `reverse_charge`
    """

    zeroVatText: NotRequired[str | None]
    """The sentence on the invoice that says why there is no VAT, such as the article of the law. Left out, we use the usual one for `zeroVatReason`. Not with `zero_rate`, which has none.

    Example: `Btw verlegd`
    """

    payment: NotRequired[Literal["transfer", "direct_debit"]]
    """How the customer pays: by `transfer` to your `iban`, or by `direct_debit`, when you collect it.

    Default: `transfer`

    Example: `transfer`
    """

    iban: NotRequired[str | None]
    """The IBAN that the customer pays to. Required for a company in the Netherlands when there is an amount to transfer.

    Example: `NL91ABNA0417164300`
    """

    paymentReference: NotRequired[str | None]
    """What the customer has to mention with the payment, such as a Belgian structured communication. Left out, it is the number of the invoice. It goes with your `iban`, so not with a direct debit.

    Example: `+++090/9337/55493+++`
    """

    paid: NotRequired[float | None]
    """What the customer already paid, including VAT. Only on an invoice.

    Example: `25`
    """

    note: NotRequired[str | None]
    """A text for the customer on the invoice.

    Example: `Bedankt voor uw opdracht.`
    """

    language: NotRequired[Literal["nl", "en"]]
    """The language of the PDF that we make and of the standard texts. Left out, it is Dutch for a customer in the Netherlands or Belgium and English for any other.

    Example: `nl`
    """


class PeppolInvoiceDetailsRequest(TypedDict):
    details: "PeppolInvoiceDetails"
    """The invoice or credit note, instead of a UBL file in `xml`. We make the UBL. The sender is the company of the API key, with the details from the settings of the app."""

    pdf: NotRequired[str]
    """Optional base64-encoded PDF of the invoice for the recipient. Left out, we make one from `details`."""

    attachments: NotRequired[list["PeppolInvoiceAttachment"]]
    """Optional supporting documents, such as a work order. At most 9 files, as the PDF of the invoice is one of the 10 that an invoice can hold; with the PDF, at most 10 MB together before base64."""


class PeppolInvoiceResponseData(TypedDict):
    submissionId: str
    """Server-generated submission identifier

    Example: `bd9f47f3-7bc4-4760-a1dc-8c33df6496f3`
    """

    success: bool
    """Whether the invoice was accepted for sending. `false` only for a repeated request of which the submission is `failed` or `unconfirmed`

    Example: `true`
    """

    status: Literal["sending", "delivered", "failed", "unconfirmed"]
    """Always `sending` for a new submission. A repeated request with the same `Idempotency-Key` returns the current status of the original submission

    Example: `sending`
    """

    errorMessage: NotRequired[str]
    """Present when status is `failed` or `unconfirmed`; contains a user-facing reason"""


class PeppolInvoiceResponse(TypedDict):
    data: "PeppolInvoiceResponseData"


class ReadInvoiceParty(TypedDict):
    name: str
    """The name of the company.

    Example: `Klant A`
    """

    street: str
    """The street and house number.

    Example: `Parklaan 45`
    """

    zip: str
    """The postal code.

    Example: `3561 LM`
    """

    city: str
    """The city.

    Example: `Utrecht`
    """

    country: str
    """The country as an ISO 3166-1 alpha-2 code, or empty when unknown.

    Example: `NL`
    """

    vatNumber: str
    """The VAT number, with its country code.

    Example: `NL000923456B26`
    """

    companyNumber: str
    """The company registration number, such as a KVK number or a Belgian enterprise number.

    Example: `00844444`
    """

    peppolId: str
    """The Peppol ID, as the scheme and the number. Empty when unknown.

    Example: `0106:00844444`
    """


class ReadInvoiceLine(TypedDict):
    description: str
    """What the line is for.

    Example: `Advies`
    """

    quantity: float | None
    """The quantity.

    Example: `2`
    """

    unit: str
    """The unit, as the PDF shows it.

    Example: `uur`
    """

    unitPrice: float | None
    """The price of one unit, before the discount of the line.

    Example: `50`
    """

    discountPercent: float | None
    """The discount on this line, as a percentage.

    Example: `null`
    """

    vatRate: float | None
    """The VAT rate, as a percentage.

    Example: `21`
    """

    amount: float | None
    """The amount of the line, after its discount.

    Example: `100`
    """


class ReadInvoiceVat(TypedDict):
    rate: float | None
    """The VAT rate, as a percentage.

    Example: `21`
    """

    base: float | None
    """The amount that this VAT is calculated on.

    Example: `100`
    """

    amount: float | None
    """The VAT.

    Example: `21`
    """


class ReadInvoice(TypedDict):
    type: Literal["invoice", "credit_note"]
    """Whether it is an invoice or a credit note. All amounts of a credit note are positive.

    Example: `invoice`
    """

    number: str
    """The invoice number.

    Example: `ABCD.0001`
    """

    issueDate: str
    """The invoice date. As YYYY-MM-DD, or empty when unknown.

    Example: `2027-01-15`
    """

    dueDate: str
    """The day on which it has to be paid. As YYYY-MM-DD, or empty when unknown.

    Example: `2027-01-29`
    """

    currency: str
    """The currency as an ISO 4217 code. Only `EUR` can be sent.

    Example: `EUR`
    """

    reference: str
    """The reference or order number of the customer, which Dutch government bodies need.

    Example: `PO-77`
    """

    creditedInvoice: str
    """On a credit note, the number of the invoice that it credits."""

    supplier: "ReadInvoiceParty"
    """The company that sends the invoice, which has to be your own. It cannot be changed: we use the details of your account."""

    customer: "ReadInvoiceParty"
    """The customer. The invoice goes to its `peppolId`."""

    pricesIncludeVat: bool
    """Whether the prices of the lines include VAT.

    Example: `false`
    """

    lines: list["ReadInvoiceLine"]
    """The lines of the invoice."""

    discountPercent: float | None
    """A discount on the whole invoice, as a percentage.

    Example: `null`
    """

    discountAmount: float | None
    """A discount on the whole invoice, as an amount.

    Example: `null`
    """

    vat: list["ReadInvoiceVat"]
    """The VAT for each rate, as the PDF shows it."""

    totalExclVat: float | None
    """The total without VAT, as the PDF shows it.

    Example: `100`
    """

    totalVat: float | None
    """The VAT, as the PDF shows it.

    Example: `21`
    """

    totalInclVat: float | None
    """The total with VAT, as the PDF shows it. We compare the lines with it.

    Example: `121`
    """

    paid: float | None
    """What the customer already paid.

    Example: `null`
    """

    amountDue: float | None
    """What the customer still has to pay, as the PDF shows it.

    Example: `null`
    """

    zeroVatReason: Literal["none", "reverse_charge", "intra_community", "export", "exempt", "zero_rate"]
    """Why a line has no VAT, or `none`. `intra_community` and `export` cannot be sent from a PDF yet.

    Example: `none`
    """

    zeroVatText: str
    """The sentence on the PDF that says why there is no VAT."""

    payment: Literal["transfer", "direct_debit"]
    """How the customer pays.

    Example: `transfer`
    """

    iban: str
    """The IBAN that the customer pays to.

    Example: `NL91ABNA0417164300`
    """

    paymentReference: str
    """The payment reference. Without one, we use the invoice number."""


class PeppolPdfTotals(TypedDict):
    exclVat: float
    """The total without VAT.

    Example: `100`
    """

    vat: float
    """The VAT.

    Example: `21`
    """

    inclVat: float
    """The total with VAT.

    Example: `121`
    """

    amountDue: float
    """What the customer still has to pay.

    Example: `121`
    """


class PeppolPdfProblem(TypedDict):
    code: Literal["number", "issue_date", "issue_date_unusual", "due_date", "due_before_issue", "currency", "supplier_name", "supplier_country", "supplier_vat_number", "customer_name", "customer_country", "customer_vat_number", "customer_vat_number_invalid", "customer_company_number_invalid", "lines", "line_description", "line_incomplete", "line_amount", "total_missing", "total_excl_vat", "vat", "total", "total_rounding", "amount_due", "credit_note_negative", "zero_vat_reason", "zero_vat_unsupported", "iban", "payment_reference", "supplier_other", "supplier_number", "supplier_details", "recipient_missing", "recipient_unconfirmed", "reference", "customer_address", "customer_company_number", "payment", "number_twice", "number_already_sent"]
    """What is wrong, for your code. New codes can be added: handle a code that you do not know by `blocking`.

    Example: `recipient_missing`
    """

    field: str
    """Where to solve it, as a path such as `invoice.lines[0].amount`.

    Example: `invoice.customer.peppolId`
    """

    message: str
    """The same in English, for a person. The text can change.

    Example: `The Peppol ID of the customer is unknown.`
    """

    blocking: bool
    """`true` when the invoice cannot be sent before you solve it, `false` when you only have to look at it.

    Example: `true`
    """


class PeppolPdfReview(TypedDict):
    invoice: "ReadInvoice"
    """The invoice as we read it. Change what is wrong and send it back when you approve."""

    totals: "PeppolPdfTotals"
    """What we calculated from the lines, in euros, and what goes to Peppol. Positive on a credit note too."""

    problems: list["PeppolPdfProblem"]
    """What we found when we checked the invoice."""

    canApprove: bool
    """Whether you can approve the invoice as it is.

    Example: `true`
    """

    expiresAt: str
    """Until when you can approve it. After that it is `failed`.

    Example: `2027-01-22T09:30:00.000Z`
    """


class PeppolInvoiceStatusResponseData(TypedDict):
    submissionId: str
    """Server-generated submission identifier

    Example: `bd9f47f3-7bc4-4760-a1dc-8c33df6496f3`
    """

    status: Literal["reading", "awaiting_approval", "sending", "delivered", "failed", "unconfirmed"]
    """`sending`: queued or on its way. `delivered`: the recipient has it. `failed`: not delivered. `unconfirmed`: it may have been delivered, but the network gave no answer or did not confirm it within an hour; it is not sent again automatically. Only for an invoice that you sent as a PDF: `reading`, while we read it, and `awaiting_approval`, while it waits for your approval

    Example: `delivered`
    """

    sent: NotRequired[bool]
    """Only while the status is `sending`: whether the invoice was sent. `true`: the network accepted it and is delivering it, which can still fail. `false`: the network has not confirmed that yet

    Example: `true`
    """

    errorMessage: NotRequired[str]
    """Present when status is `failed` or `unconfirmed`; contains a user-facing reason"""

    review: NotRequired["PeppolPdfReview"]
    """The invoice that we read from the PDF. Only while the status is `awaiting_approval`"""

    createdAt: str
    """When the submission was accepted

    Example: `2026-01-15T09:30:00.000Z`
    """

    updatedAt: str
    """When the submission last changed

    Example: `2026-01-15T09:30:12.000Z`
    """


class PeppolInvoiceStatusResponse(TypedDict):
    data: "PeppolInvoiceStatusResponseData"


class PeppolPdfInvoiceResponseData(TypedDict):
    submissionId: str
    """Server-generated submission identifier

    Example: `bd9f47f3-7bc4-4760-a1dc-8c33df6496f3`
    """

    success: bool
    """Whether the invoice was accepted for sending. `false` only for a repeated request of which the submission is `failed` or `unconfirmed`

    Example: `true`
    """

    errorMessage: NotRequired[str]
    """Present when status is `failed` or `unconfirmed`; contains a user-facing reason"""

    status: Literal["reading", "awaiting_approval", "sending", "delivered", "failed", "unconfirmed"]
    """`reading` for a new PDF and `sending` for one that you approved. A repeated request with the same `Idempotency-Key` returns the current status of the original submission

    Example: `reading`
    """


class PeppolPdfInvoiceResponse(TypedDict):
    data: "PeppolPdfInvoiceResponseData"


class PeppolPdfInvoiceRequest(TypedDict):
    pdf: str
    """Base64-encoded PDF of one invoice or credit note, at most 5 MB before base64 and 20 pages. The recipient gets it with the invoice."""

    filename: NotRequired[str]
    """The file name that the recipient sees, which ends in `.pdf`. Without it we make one up.

    Example: `ABCD.0001.pdf`
    """

    sendImmediately: NotRequired[bool]
    """Whether to send the invoice as soon as we read it, without your approval. We still do that only when our checks find nothing at all. Otherwise the invoice waits for your approval, as it does by default.

    Default: `false`

    Example: `false`
    """


class PeppolPdfInvoiceConflict(TypedDict):
    code: Literal["not_awaiting_approval", "duplicate_invoice"]
    """Both mean that this request sent nothing.

    Example: `not_awaiting_approval`
    """

    message: str
    """The same in English, for a person or a log. The text can change, so do not let your code depend on it.

    Example: `xml must be base64 encoded`
    """

    errors: NotRequired[list["ApiFieldError"]]
    """The fields with an error, when the input is wrong."""

    requestId: NotRequired[str]
    """The ID of this request, also in the `x-request-id` header of every answer. Send it to support, so that they can find the request.

    Example: `0b8f5d0e-5c0f-4f3e-9d0a-7f0f1f6a2c11`
    """

    statusCode: NotRequired[float]
    """Deprecated.

    The HTTP status, on some errors only. Use the status of the response.

    Example: `400`
    """

    error: NotRequired[str]
    """Deprecated.

    The name of the HTTP status, on some errors only. Use `code`.

    Example: `Bad Request`
    """

    submissionId: NotRequired[str]
    """For `duplicate_invoice`: the earlier submission with this invoice number. Absent when it was sent through bulk sending.

    Example: `6c5f0f5e-2f1d-4c8e-9a55-3e1b2a7d9c01`
    """


class PeppolPdfInvoiceProblems(TypedDict):
    code: str
    """What went wrong, for your code. A code keeps its meaning, but new codes can be added: handle a code that you do not know by the HTTP status.

    Example: `validation_failed`
    """

    message: str
    """The same in English, for a person or a log. The text can change, so do not let your code depend on it.

    Example: `xml must be base64 encoded`
    """

    errors: NotRequired[list["ApiFieldError"]]
    """The fields with an error, when the input is wrong."""

    requestId: NotRequired[str]
    """The ID of this request, also in the `x-request-id` header of every answer. Send it to support, so that they can find the request.

    Example: `0b8f5d0e-5c0f-4f3e-9d0a-7f0f1f6a2c11`
    """

    statusCode: NotRequired[float]
    """Deprecated.

    The HTTP status, on some errors only. Use the status of the response.

    Example: `400`
    """

    error: NotRequired[str]
    """Deprecated.

    The name of the HTTP status, on some errors only. Use `code`.

    Example: `Bad Request`
    """

    problems: NotRequired[list["PeppolPdfProblem"]]
    """For `invoice_has_problems`: everything that we found in the invoice, as in `review.problems`."""


class PeppolPdfInvoiceApproval(TypedDict):
    invoice: NotRequired["ReadInvoice"]
    """The whole invoice as it has to be, when we read something wrong: `review.invoice` with your corrections. Without it, the invoice goes out as we read it. The sender, `supplier`, cannot be changed: what you send there is ignored."""


class PeppolReceivedDocumentSupplier(TypedDict):
    name: str | None
    """Example: `Leverancier A`"""

    vatNumber: str | None
    """Example: `NL123456789B01`"""

    companyNumber: str | None
    """The registration number of the company, such as a KVK number.

    Example: `12345678`
    """


class PeppolReceivedDocumentUbl(TypedDict):
    url: str
    """Downloads the file, without an API key.

    Example: `https://api.example.com/v1/peppol/received-documents/q3Vb0y6mS1d8Jt5L/ubl`
    """

    contentType: str
    """Example: `application/xml`"""


class PeppolReceivedDocumentPdf(TypedDict):
    url: str
    """Downloads the file, without an API key.

    Example: `https://api.example.com/v1/peppol/received-documents/q3Vb0y6mS1d8Jt5L/pdf`
    """

    contentType: str
    """Example: `application/pdf`"""

    source: Literal["supplier", "generated"]
    """`supplier` for the PDF that came with the document, `generated` for one that we made of it.

    Example: `generated`
    """


class PeppolReceivedDocumentFiles(TypedDict):
    ubl: "PeppolReceivedDocumentUbl"
    """The UBL file as the supplier sent it."""

    pdf: "PeppolReceivedDocumentPdf"
    """The document as a PDF."""

    expiresAt: str
    """Until when the links work, and until when you can get the document.

    Example: `2027-02-14T09:42:11.202Z`
    """


class PeppolReceivedDocument(TypedDict):
    documentId: str
    """The ID of the document, a UUID.

    Example: `6f1c2b1e-3a52-4c55-9f6d-2a7f0c9e8b10`
    """

    type: Literal["invoice", "credit_note"]
    """Example: `invoice`"""

    number: str | None
    """The number that the supplier gave it.

    Example: `ABCD.0001`
    """

    receivedAt: str
    """When we received it.

    Example: `2027-01-15T09:42:11.202Z`
    """

    issueDate: str | None
    """The date on the document.

    Example: `2027-01-15`
    """

    dueDate: str | None
    """Until when it can be paid.

    Example: `2027-02-14`
    """

    currency: str | None
    """The currency of `total`.

    Example: `EUR`
    """

    total: float | None
    """The total with VAT. The total of a credit note is positive too: `type` tells which it is.

    Example: `121`
    """

    supplier: "PeppolReceivedDocumentSupplier"
    """Who sent it."""

    files: "PeppolReceivedDocumentFiles"
    """The document itself."""


class PeppolReceivedDocumentResponse(TypedDict):
    data: "PeppolReceivedDocument"


class PeppolReceivedDocumentListItem(TypedDict):
    documentId: str
    """The ID of the document, a UUID.

    Example: `6f1c2b1e-3a52-4c55-9f6d-2a7f0c9e8b10`
    """

    type: Literal["invoice", "credit_note"]
    """Example: `invoice`"""

    number: str | None
    """The number that the supplier gave it.

    Example: `ABCD.0001`
    """

    receivedAt: str
    """When we received it.

    Example: `2027-01-15T09:42:11.202Z`
    """

    fetchedAt: str | None
    """When your software first got this document with an API key; null when it did not.

    Example: `null`
    """


class PeppolReceivedDocumentsResponse(TypedDict):
    data: list["PeppolReceivedDocumentListItem"]
    """The documents, the last one first."""

    nextCursor: str | None
    """Send this as `cursor` to get the next page; null on the last page.

    Example: `null`
    """


class SampleInvoice(TypedDict):
    number: str
    """Example: `ABCD.0001`"""

    status: str
    """Example: `paid`"""


class SampleInvoicesResponse(TypedDict):
    data: list["SampleInvoice"]


ApiErrorCode: TypeAlias = Literal[
    "account_suspended",
    "api_access_required",
    "attachments_not_supported_on_ksef",
    "attachments_too_large",
    "balance_blocked",
    "company_details_incomplete",
    "company_not_found",
    "country_not_found",
    "duplicate_attachment",
    "duplicate_invoice",
    "enterprise_required",
    "idempotency_key_reused",
    "insufficient_balance",
    "insufficient_permission",
    "internal_error",
    "invalid_api_key",
    "invalid_attachment_filename",
    "invalid_base64_file",
    "invalid_base64_xml",
    "invalid_cursor",
    "invalid_idempotency_key",
    "invalid_json",
    "invalid_pdf",
    "invalid_ubl_xml",
    "invoice_has_problems",
    "missing_recipient",
    "missing_test_recipient",
    "multipart_not_supported",
    "no_legal_entity",
    "no_production_legal_entity",
    "not_awaiting_approval",
    "payload_too_large",
    "pdf_encrypted",
    "pdf_too_large",
    "pdf_too_many_pages",
    "peppol_ownership_required",
    "peppol_registration_mismatch",
    "peppol_sending_not_enabled",
    "rate_limit_exceeded",
    "received_document_not_found",
    "signed_ubl_not_supported",
    "single_xml_only",
    "submission_not_found",
    "submission_not_saved",
    "supplier_mismatch",
    "test_key_required",
    "too_many_attachments",
    "too_many_open_pdfs",
    "unsupported_attachment_type",
    "unsupported_media_type",
    "usage_invoice_unpaid",
    "validation_failed",
]
"""Every code that the documentation has. The API can add more."""


ApiErrorProblem: TypeAlias = PeppolPdfProblem
"""One of the `problems` of an error."""
