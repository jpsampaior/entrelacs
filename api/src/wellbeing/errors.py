import logging
from enum import StrEnum

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger(__name__)


class ErrorCode(StrEnum):
    UNAUTHENTICATED = "UNAUTHENTICATED"
    INVALID_CREDENTIALS = "INVALID_CREDENTIALS"
    FORBIDDEN = "FORBIDDEN"
    NOT_FOUND = "NOT_FOUND"
    NO_DRAFT = "NO_DRAFT"
    INVALID_INPUT = "INVALID_INPUT"
    INCOMPLETE_CHECKIN = "INCOMPLETE_CHECKIN"
    INTERNAL = "INTERNAL"


class AppError(Exception):
    def __init__(self, status_code: int, code: ErrorCode, message: str) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message


class UnauthenticatedError(AppError):
    def __init__(self) -> None:
        super().__init__(
            status.HTTP_401_UNAUTHORIZED,
            ErrorCode.UNAUTHENTICATED,
            "Sign in to continue.",
        )


class InvalidCredentialsError(AppError):
    def __init__(self) -> None:
        super().__init__(
            status.HTTP_401_UNAUTHORIZED,
            ErrorCode.INVALID_CREDENTIALS,
            "Email or password is incorrect.",
        )


class ForbiddenError(AppError):
    def __init__(self) -> None:
        super().__init__(
            status.HTTP_403_FORBIDDEN, ErrorCode.FORBIDDEN, "You cannot access this."
        )


class NoDraftError(AppError):
    def __init__(self) -> None:
        super().__init__(
            status.HTTP_409_CONFLICT,
            ErrorCode.NO_DRAFT,
            "There is no draft to submit. It may already be submitted.",
        )


class IncompleteCheckinError(AppError):
    def __init__(self) -> None:
        super().__init__(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            ErrorCode.INCOMPLETE_CHECKIN,
            "Answer all three questions before submitting.",
        )


class NotFoundError(AppError):
    def __init__(self) -> None:
        super().__init__(status.HTTP_404_NOT_FOUND, ErrorCode.NOT_FOUND, "Not found.")


_HTTP_STATUS_CODES = {
    status.HTTP_401_UNAUTHORIZED: (ErrorCode.UNAUTHENTICATED, "Sign in to continue."),
    status.HTTP_403_FORBIDDEN: (ErrorCode.FORBIDDEN, "You cannot access this."),
    status.HTTP_404_NOT_FOUND: (ErrorCode.NOT_FOUND, "Not found."),
}


def _error(status_code: int, code: ErrorCode, message: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code, content={"code": code, "message": message}
    )


def _invalid_field_message(exc: RequestValidationError) -> str:
    errors = exc.errors()
    if not errors:
        return "The request is not valid."
    location: tuple[str | int, ...] = errors[0]["loc"]
    names = [part for part in location if isinstance(part, str)]
    # Name the field only: messages never echo submitted values.
    if len(names) > 1:
        return f"Invalid value for '{names[-1]}'."
    return "The request body is not valid."


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def handle_app_error(_: Request, exc: AppError) -> JSONResponse:
        return _error(exc.status_code, exc.code, exc.message)

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        _: Request, exc: RequestValidationError
    ) -> JSONResponse:
        return _error(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            ErrorCode.INVALID_INPUT,
            _invalid_field_message(exc),
        )

    @app.exception_handler(StarletteHTTPException)
    async def handle_http_error(
        _: Request, exc: StarletteHTTPException
    ) -> JSONResponse:
        code, message = _HTTP_STATUS_CODES.get(
            exc.status_code, (ErrorCode.INVALID_INPUT, "The request is not valid.")
        )
        return _error(exc.status_code, code, message)

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
        logger.exception(
            "Unhandled error on %s %s", request.method, request.url.path, exc_info=exc
        )
        return _error(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            ErrorCode.INTERNAL,
            "Something went wrong. Try again later.",
        )
