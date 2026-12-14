# tests/integration/test_stats.py
import uuid

import pytest
from fastapi.testclient import TestClient

from app.main import app

PASSWORD = "SecurePass123!"


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:  # context manager runs the lifespan (creates tables)
        yield c


def _auth_headers(client: TestClient) -> dict:
    suffix = uuid.uuid4().hex[:10]
    user = {
        "username": f"user_{suffix}",
        "email": f"user_{suffix}@example.com",
        "first_name": "Test",
        "last_name": "User",
        "password": PASSWORD,
        "confirm_password": PASSWORD,
    }
    assert client.post("/auth/register", json=user).status_code == 201
    login = client.post("/auth/login", json={"username": user["username"], "password": PASSWORD})
    assert login.status_code == 200
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def test_stats_requires_authentication(client):
    assert client.get("/calculations/stats").status_code == 401


def test_stats_empty_for_new_user(client):
    resp = client.get("/calculations/stats", headers=_auth_headers(client))
    assert resp.status_code == 200
    body = resp.json()
    assert body["total_calculations"] == 0
    assert body["calculations_by_type"] == {}
    assert body["most_used_type"] is None


def test_stats_reflect_created_calculations(client):
    headers = _auth_headers(client)
    for calc_type, inputs in [("addition", [1, 2]), ("addition", [10, 20, 30]), ("multiplication", [3, 4])]:
        assert client.post("/calculations", json={"type": calc_type, "inputs": inputs}, headers=headers).status_code == 201

    body = client.get("/calculations/stats", headers=headers).json()
    assert body["total_calculations"] == 3
    assert body["calculations_by_type"] == {"addition": 2, "multiplication": 1}
    assert body["average_operands"] == 2.3333
    assert body["min_result"] == 3
    assert body["max_result"] == 60
    assert body["most_used_type"] == "addition"


def test_stats_are_per_user(client):
    headers_a = _auth_headers(client)
    headers_b = _auth_headers(client)
    client.post("/calculations", json={"type": "addition", "inputs": [1, 2]}, headers=headers_a)

    assert client.get("/calculations/stats", headers=headers_a).json()["total_calculations"] == 1
    assert client.get("/calculations/stats", headers=headers_b).json()["total_calculations"] == 0


def test_stats_route_not_shadowed_by_id_route(client):
    # Would be 400 "Invalid calculation id format" if /{calc_id} matched first
    assert client.get("/calculations/stats", headers=_auth_headers(client)).status_code == 200


def test_stats_update_after_delete(client):
    headers = _auth_headers(client)
    created = client.post("/calculations", json={"type": "addition", "inputs": [1, 2]}, headers=headers).json()
    assert client.delete(f"/calculations/{created['id']}", headers=headers).status_code == 204
    assert client.get("/calculations/stats", headers=headers).json()["total_calculations"] == 0