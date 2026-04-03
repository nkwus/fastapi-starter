from app.routes.api_health import router as api_health_router
from app.routes.auth import router as auth_router
from app.routes.local_datetime import router as local_datetime_router


ROUTERS = (
    api_health_router,
    auth_router,
    local_datetime_router,
)
