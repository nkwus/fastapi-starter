from fastapi.testclient import TestClient


def test_token_route_returns_bearer_token(client: TestClient) -> None:
    response = client.post(
        "/auth/token",
        data={"username": "admin", "password": "change-me"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert isinstance(body["access_token"], str)
    assert body["access_token"]


def test_token_route_rejects_invalid_credentials(client: TestClient) -> None:
    response = client.post(
        "/auth/token",
        data={"username": "admin", "password": "wrong"},
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid username or password."}