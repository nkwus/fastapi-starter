from datetime import UTC, datetime, timedelta

import jwt

from app.security.settings import JWT_ALGORITHM, jwt_expires_minutes, jwt_secret


def create_access_token(subject: str) -> str:
    expires_at = datetime.now(UTC) + timedelta(minutes=jwt_expires_minutes())
    payload = {
        "sub": subject,
        "exp": expires_at,
    }
    return jwt.encode(payload, jwt_secret(), algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> dict:
    return jwt.decode(token, jwt_secret(), algorithms=[JWT_ALGORITHM])