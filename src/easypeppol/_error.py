from ._generated.types import ApiErrorCode, ApiErrorProblem, ApiFieldError


class ApiError(Exception):
    """An error that the API answered with."""

    message: str
    """What went wrong, in English."""
    status: int
    """The HTTP status."""
    code: ApiErrorCode | str | None = None
    """What went wrong. The API can add codes: go by `status` for a new one."""
    errors: list[ApiFieldError] | None = None
    """For wrong input: what is wrong with each field."""
    request_id: str | None = None
    """The ID of the request, for your log and for support."""
    retry_after: int | None = None
    """With status 429: the number of seconds to wait."""
    submission_id: str | None = None
    """The submission of the invoice, when the API already has one."""
    problems: list[ApiErrorProblem] | None = None
    """With `invoice_has_problems`: what is wrong in the invoice."""

    # Only the message, because a copy in another process is made with that.
    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message
