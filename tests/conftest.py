from collections.abc import Generator
from pathlib import Path
import sys
import os

import pytest
from fastapi.testclient import TestClient


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from main import app
from app.config import get_settings
from app.database import reset_engine


TEST_DB_PATH = PROJECT_ROOT / "tests" / "test.db"


@pytest.fixture(autouse=True)
def use_test_db() -> Generator[None, None, None]:
    os.environ["DB_PATH"] = str(TEST_DB_PATH)
    os.environ["API_AUTH_USERNAME"] = "admin"
    os.environ["API_AUTH_PASSWORD"] = "change-me"
    os.environ["JWT_SECRET_KEY"] = "test-secret-key-minimum-32-bytes!!"
    get_settings.cache_clear()
    reset_engine()
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()
    yield
    get_settings.cache_clear()
    reset_engine()
    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    with TestClient(app, base_url="https://testserver") as test_client:
        yield test_client


@pytest.fixture
def auth_headers(client: TestClient) -> dict[str, str]:
    response = client.post(
        "/auth/token",
        data={"username": "admin", "password": "change-me"},
    )

    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
