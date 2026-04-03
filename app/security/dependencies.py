import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from app.security.tokens import decode_access_token


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


def require_authenticated_user(token: str = Depends(oauth2_scheme)) -> str:
    unauthorized_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_access_token(token)
    except jwt.PyJWTError as error:
        raise unauthorized_error from error

    subject = payload.get("sub")
    if not isinstance(subject, str) or not subject:
        raise unauthorized_error

    return subject