from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from app.routes.base import BaseRoute
from app.schemas.auth import TokenResponse
from app.security.auth import authenticate_user, create_access_token


class AuthRoute(BaseRoute):
    def __init__(self) -> None:
        super().__init__()
        self.router.add_api_route(
            "/auth/token",
            self.token,
            methods=["POST"],
            response_model=TokenResponse,
            tags=["auth"],
            summary="Create access token",
            description="Returns a JWT access token for authenticated clients. Expects OAuth2 form fields: username and password.",
        )

    def token(self, form_data: Annotated[OAuth2PasswordRequestForm, Depends()]) -> TokenResponse:
        if not authenticate_user(form_data.username, form_data.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return TokenResponse(access_token=create_access_token(form_data.username))


router = AuthRoute().router