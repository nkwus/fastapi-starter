from app.routes.base import BaseRoute, HealthResponse
from app.services.uptime import uptime_seconds


class ApiHealthResponse(HealthResponse):
    uptime_seconds: int


class ApiHealthRoute(BaseRoute):
    def __init__(self) -> None:
        super().__init__()
        self.router.add_api_route(
            "/api_health",
            self.api_health,
            methods=["GET"],
            response_model=ApiHealthResponse,
            tags=["health"],
            summary="Service health",
            description="Returns basic service status information.",
            response_description="Health payload for API status checks.",
        )

    def api_health(self) -> ApiHealthResponse:
        return ApiHealthResponse(
            message="notes-api is available and running",
            status="ok",
            uptime_seconds=uptime_seconds(),
        )


router = ApiHealthRoute().router