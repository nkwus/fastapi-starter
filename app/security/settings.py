from app.config import JWT_ALGORITHM, get_settings

__all__ = [
    "JWT_ALGORITHM",
    "auth_password",
    "auth_username",
    "jwt_expires_minutes",
    "jwt_secret",
]


def jwt_secret() -> str:
    return get_settings().jwt_secret_key


def jwt_expires_minutes() -> int:
    return get_settings().jwt_expires_minutes


def auth_username() -> str:
    return get_settings().api_auth_username


def auth_password() -> str:
    return get_settings().api_auth_password