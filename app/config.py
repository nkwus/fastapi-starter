from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

JWT_ALGORITHM = "HS256"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    db_path: str = Field(default="app.db")

    api_auth_username: str = Field(default="admin")
    api_auth_password: str = Field(default="change-me")

    jwt_secret_key: str = Field(default="dev-only-secret-change-me")
    jwt_expires_minutes: int = Field(default=30, gt=0)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
