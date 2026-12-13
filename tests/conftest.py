import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def app():
    app = create_app(":memory:")
    conn = app.state.conn
    conn.executemany(
        "INSERT INTO customers (id, email, api_key, is_admin) VALUES (?, ?, ?, ?)",
        [(1, "alice@example.com", "key-alice", 0),
         (2, "bob@example.com", "key-bob", 0),
         (3, "admin@example.com", "key-admin", 1)],
    )
    conn.commit()
    return app


@pytest.fixture
def client(app):
    return TestClient(app)


ALICE = {"X-API-Key": "key-alice"}
BOB = {"X-API-Key": "key-bob"}
ADMIN = {"X-API-Key": "key-admin"}
