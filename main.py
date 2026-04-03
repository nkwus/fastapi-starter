from typing import Final

from fastapi import FastAPI

from app.middleware.https import register_https_only_middleware
from app.routes import ROUTERS
from app.startup import build_lifespan


app: Final[FastAPI] = FastAPI(
    title="Notes API",
    description="Simple API for notes service health and future notes operations.",
    version="0.1.0",
    contact={"name": "Notes API Team"},
    lifespan=build_lifespan(),
)

register_https_only_middleware(app)

for router in ROUTERS:
    app.include_router(router)




