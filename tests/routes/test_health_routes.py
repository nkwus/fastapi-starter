from fastapi.testclient import TestClient

from main import app


def test_api_health_returns_health_payload(client: TestClient) -> None:
    response = client.get("/api_health")

    assert response.status_code == 200
    body = response.json()

    assert isinstance(body["message"], str)
    assert body["message"]
    assert body["status"] == "ok"
    assert isinstance(body["uptime_seconds"], int)
    assert body["uptime_seconds"] >= 0


def test_server_local_datetime_route_returns_expected_shape(client: TestClient) -> None:
    response = client.get("/server_local_datetime")

    assert response.status_code == 200
    body = response.json()

    assert body["status"] == "ok"
    assert body["message"].startswith("Current server local date and time: ")


def test_http_requests_are_blocked() -> None:
    with TestClient(app, base_url="http://testserver") as http_client:
        response = http_client.get("/api_health")

    assert response.status_code == 403
    assert response.json() == {"detail": "HTTPS is required for all requests."}
