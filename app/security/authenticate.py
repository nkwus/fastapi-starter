from app.security.settings import auth_password, auth_username


def authenticate_user(username: str, password: str) -> bool:
    return username == auth_username() and password == auth_password()