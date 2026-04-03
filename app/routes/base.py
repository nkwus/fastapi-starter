from fastapi import APIRouter
from pydantic import BaseModel


class BaseRoute:
    def __init__(self) -> None:
        self.router = APIRouter()


class HealthResponse(BaseModel):
    message: str
    status: str