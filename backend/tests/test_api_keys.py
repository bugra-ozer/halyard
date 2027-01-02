from fastapi.testclient import TestClient
from app.db.session import get_db
from app.main import app
from app.api.constant import EP_API_KEYS
import pytest

@pytest.fixture()
def config():
    """Provide a TestClient and the flag endpoint path for tests."""
    client=TestClient(app)
    endpoint = "/" + EP_API_KEYS
    return client, endpoint


# POST /api-keys/

def test_create_api_key_success(session, config, auth_headers):
    client, endpoint = config
    app.dependency_overrides[get_db] = lambda: session  # fixture session
    endpoint += "/"
    res = client.post(endpoint, json={"name": "prod-sdk"}, headers=auth_headers)

    assert res.status_code == 201
    data = res.json()
    assert data["name"] == "prod-sdk"
    assert data["revoked"] is False
    assert data["raw_key"].startswith(data["prefix"])
    assert "token_hash" not in data

def test_create_api_key_unauthorized(session, config):
    client, endpoint = config
    app.dependency_overrides[get_db] = lambda: session  # fixture session
    endpoint += "/"
    res = client.post(endpoint, json={"name": "no-auth-key"})
    assert res.status_code == 401


# --- GET /api-keys/ ---

def test_list_api_keys_empty(session, config, auth_headers):
    client, endpoint = config
    app.dependency_overrides[get_db] = lambda: session  # fixture session
    endpoint += "/"
    res = client.get(endpoint, headers=auth_headers)

    assert res.status_code == 200
    assert res.json() == []

def test_list_api_keys_scoped_to_user(session, config, auth_headers, other_auth_headers):
    client, endpoint = config
    app.dependency_overrides[get_db] = lambda: session  # fixture session
    endpoint += "/"
    key_a = client.post(endpoint, json={"name": "user-a-key"}, headers=auth_headers).json()
    client.post(endpoint, json={"name": "user-b-key"}, headers=other_auth_headers)

    res = client.get(endpoint, headers=auth_headers)

    assert res.status_code == 200
    keys = res.json()
    assert len(keys) == 1
    assert keys[0]["id"] == key_a["id"]
    assert "raw_key" not in keys[0]
    assert "token_hash" not in keys[0]


# DELETE /api-keys/{key_id}

def test_revoke_api_key_success_and_idempotent(session, config, auth_headers):
    client, endpoint = config
    app.dependency_overrides[get_db] = lambda: session  # fixture session
    endpoint += "/"
    key_id = client.post(endpoint, json={"name": "temp-key"}, headers=auth_headers).json()["id"]

    first_res = client.delete(endpoint+f"{key_id}", headers=auth_headers)
    second_res = client.delete(endpoint+f"{key_id}", headers=auth_headers)

    assert first_res.status_code == 204
    assert second_res.status_code == 204

    listed = client.get(endpoint, headers=auth_headers).json()
    assert listed[0]["revoked"] is True

def test_revoke_api_key_other_user_returns_404(session, config, auth_headers, other_auth_headers):
    client, endpoint = config
    app.dependency_overrides[get_db] = lambda: session  # fixture session
    endpoint += "/"
    key_id = client.post(endpoint, json={"name": "user-a-key"}, headers=auth_headers).json()["id"]

    res = client.delete(endpoint+f"{key_id}", headers=other_auth_headers)
    assert res.status_code == 404

    listed = client.get(endpoint, headers=auth_headers).json()
    assert listed[0]["revoked"] is False

def test_revoke_api_key_not_found(session, config, auth_headers):
    client, endpoint = config
    app.dependency_overrides[get_db] = lambda: session  # fixture session
    endpoint += "/"
    res = client.delete(endpoint+"99999", headers=auth_headers)
    assert res.status_code == 404