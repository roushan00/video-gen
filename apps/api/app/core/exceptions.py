"""Domain exceptions mapped to HTTP in one place."""
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class AppError(Exception):
    status_code = 500
    detail = "Internal server error"

    def __init__(self, detail: str | None = None) -> None:
        if detail:
            self.detail = detail
        super().__init__(self.detail)


class NotFoundError(AppError):
    status_code = 404
    detail = "Resource not found"


class InvalidTransitionError(AppError):
    status_code = 422
    detail = "Invalid state transition"


class BudgetExceededError(AppError):
    status_code = 422
    detail = "Storyboard exceeds project budget"


class LlmOutputError(AppError):
    status_code = 502
    detail = "LLM returned unusable output"


class RenderError(AppError):
    status_code = 502
    detail = "Render failed"


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})
