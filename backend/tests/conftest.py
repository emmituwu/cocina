"""
Los tests usan una base SQLite temporal y nunca llaman a OpenAI:
las variables se fijan antes de importar la app, así el .env no las pisa.
"""
import os
import sys
import tempfile
from pathlib import Path

import pytest

DB_FILE = Path(tempfile.mkdtemp()) / "test.db"
os.environ["DATABASE_URL"] = f"sqlite:///{DB_FILE.as_posix()}"
os.environ["OPENAI_API_KEY"] = ""
os.environ["SECRET_KEY"] = "clave-solo-para-tests"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient  # noqa: E402

from main import app  # noqa: E402


@pytest.fixture(scope="session")
def client():
    return TestClient(app)


def _login(client, username):
    client.post("/auth/register", json={
        "username": username,
        "email": f"{username}@example.com",
        "password": "una-clave-larga-123",
        "first_name": "Test",
        "last_name": "Persona",
    })
    r = client.post("/auth/login", json={"username": username, "password": "una-clave-larga-123"})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture(scope="session")
def ana(client):
    return _login(client, "ana")


@pytest.fixture(scope="session")
def beto(client):
    return _login(client, "beto")
