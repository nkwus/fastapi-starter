from app.services.local_datetime import current_local_datetime_iso
from app.routes.base import BaseRoute, HealthResponse


class LocalDateTimeRoute(BaseRoute):
    def __init__(self) -> None:
        super().__init__()
        self.router.add_api_route(
            "/server_local_datetime",
            self.get_server_local_datetime,
            methods=["GET"],
            response_model=HealthResponse,
            tags=["health"],
            summary="Current date and time",
            description="Returns the current local date and time from the server.",
            response_description="Current date and time information.",
        )

    def get_server_local_datetime(self) -> HealthResponse:
        current_time = current_local_datetime_iso()
        return HealthResponse(message=f"Current server local date and time: {current_time}", status="ok")


router = LocalDateTimeRoute().router