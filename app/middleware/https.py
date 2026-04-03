from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response


def register_https_only_middleware(app: FastAPI) -> None:
    @app.middleware("http")
    async def enforce_https_only(
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        if request.url.scheme != "https":
            return JSONResponse(
                status_code=403,
                content={"detail": "HTTPS is required for all requests."},
            )

        return await call_next(request)