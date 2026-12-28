import pytest
from fastapi.testclient import TestClient
from app.db.session import get_db
from app.main import app
import constant as con
from datetime import datetime, timedelta, UTC
import jwt

@pytest.fixture()
def register_config():
    client = TestClient(app)
    endpoint = "/register"
    return client, endpoint

def test_register_user_success(session, register_config):
    """Verify registering a new user returns 200 and user data"""

    try:
        client, endpoint = register_config
        app.dependency_overrides[get_db] = lambda: session
        response = client.post(endpoint, json=con.TEST_REGISTER_USER)
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["username"] == con.TEST_REGISTER_USER["username"]
        assert response_data["email"] == con.TEST_REGISTER_USER["email"]

    finally:
        app.dependency_overrides.clear()

def test_register_duplicate_username(session, register_config):
    """Verify creating a duplicate user returns 400"""

    try:
        client, endpoint = register_config
        app.dependency_overrides[get_db] = lambda: session
        client.post(endpoint, json=con.TEST_REGISTER_USER)
        response = client.post(endpoint, json=con.TEST_REGISTER_DUPLICATE_USER)
        assert response.status_code == 400
        response_data = response.json()
        assert response_data["detail"] == "Username already registered"

    finally:
        app.dependency_overrides.clear()

def test_register_duplicate_email(session, register_config):
    """Verify creating a duplicate email returns 400"""

    try:
        client, endpoint = register_config
        app.dependency_overrides[get_db] = lambda: session
        client.post(endpoint, json=con.TEST_REGISTER_USER)
        response = client.post(endpoint, json=con.TEST_REGISTER_DUPLICATE_EMAIL)
        assert response.status_code == 400
        response_data = response.json()
        assert response_data["detail"] == "Email already registered"

    finally:
        app.dependency_overrides.clear()

def test_register_pydantic_fail(session, register_config):
    """Verify Pydantic invalid requests return 422."""

    try:
        client, endpoint = register_config
        app.dependency_overrides[get_db] = lambda: session
        response_one = client.post(endpoint, json=con.TEST_REGISTER_PYDANTIC_FAIL_ONE)
        response_two = client.post(endpoint, json=con.TEST_REGISTER_PYDANTIC_FAIL_TWO)
        response_three = client.post(endpoint, json=con.TEST_REGISTER_PYDANTIC_FAIL_THREE)
        assert response_one.status_code == 422
        assert response_two.status_code == 422
        assert response_three.status_code == 422

    finally:
        app.dependency_overrides.clear()

@pytest.fixture()
def login_config():
    client = TestClient(app)
    endpoint = "/login"
    return client, endpoint

def test_login_user_success(session, login_config, monkeypatch):
    """Verify logging a user in returns 200 and tokens"""

    try:
        client, endpoint = login_config
        app.dependency_overrides[get_db] = lambda: session
        monkeypatch.setattr("app.services.auth.SECRET_KEY", "test_secret_key" )
        client.post("/register", json=con.TEST_REGISTER_USER)
        response = client.post(endpoint, json=con.TEST_LOGIN_USER)
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["access_token"] is not None
        assert response_data["refresh_token"] is not None
        assert response_data["token_type"] == "bearer"

    finally:
        app.dependency_overrides.clear()

def test_login_wrong_password(session, login_config, monkeypatch):
    """Verify logging in a user with incorrect password returns 401"""

    try:
        client, endpoint = login_config
        app.dependency_overrides[get_db] = lambda: session
        monkeypatch.setattr("app.services.auth.SECRET_KEY", "test_secret_key" )
        client.post("/register", json=con.TEST_REGISTER_USER)
        response = client.post(endpoint, json=con.TEST_LOGIN_WRONG_PASSWORD)
        assert response.status_code == 401
        response_data = response.json()
        assert response_data["detail"] == "Incorrect Username or Password"

    finally:
        app.dependency_overrides.clear()

def test_login_nonexistent_user(session, login_config):
    """Verify logging a nonexistent user returns 401"""

    try:
        client, endpoint = login_config
        app.dependency_overrides[get_db] = lambda: session
        client.post("/register", json=con.TEST_REGISTER_USER)
        response = client.post(endpoint, json=con.TEST_LOGIN_NONEXISTENT_USER)
        assert response.status_code == 401
        response_data = response.json()
        assert response_data["detail"] == "Incorrect Username or Password"

    finally:
        app.dependency_overrides.clear()

def test_login_pydantic_fail(session, login_config):
    """Verify Pydantic invalid requests return 422."""

    try:
        client, endpoint = login_config
        app.dependency_overrides[get_db] = lambda: session
        client.post("/register", json=con.TEST_REGISTER_USER)
        response_one = client.post(endpoint, json=con.TEST_LOGIN_PYDANTIC_FAIL_ONE)
        response_three = client.post(endpoint, json=con.TEST_LOGIN_PYDANTIC_FAIL_TWO)
        assert response_one.status_code == 422
        assert response_three.status_code == 422

    finally:
        app.dependency_overrides.clear()

@pytest.fixture()
def current_user_config():
    client = TestClient(app)
    endpoint = "/current-user"
    return client, endpoint

def test_get_current_user(session, current_user_config, monkeypatch):
    """Verify the current user is returned"""

    try:
        client, endpoint = current_user_config
        app.dependency_overrides[get_db] = lambda: session
        monkeypatch.setattr("app.services.auth.SECRET_KEY", "test_secret_key" )
        client.post("/register", json=con.TEST_REGISTER_USER)
        login_response = client.post("/login", json=con.TEST_LOGIN_USER)
        access_token = login_response.json()["access_token"]
        response = client.get(endpoint, headers={"Authorization": f"Bearer {access_token}"})
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["username"] == con.TEST_REGISTER_USER["username"]
        assert response_data["email"] == con.TEST_REGISTER_USER["email"]

    finally:
        app.dependency_overrides.clear()

def test_current_user_missing_token(session, current_user_config, monkeypatch):
    """verify a current user without a token returns 401"""

    try:
        client, endpoint = current_user_config
        app.dependency_overrides[get_db] = lambda: session
        monkeypatch.setattr("app.services.auth.SECRET_KEY", "test_secret_key")
        response = client.get(endpoint)
        assert response.status_code == 401

    finally:
        app.dependency_overrides.clear()

def test_current_user_invalid_token(session, current_user_config, monkeypatch):
    """verify a current user with an invalid token returns 401"""

    try:
        client, endpoint = current_user_config
        app.dependency_overrides[get_db] = lambda: session
        monkeypatch.setattr("app.services.auth.SECRET_KEY", "test_secret_key")
        response = client.get(endpoint, headers={"Authorization": "Bearer invalid_token"})
        assert response.status_code == 401

    finally:
        app.dependency_overrides.clear()

def test_current_user_refresh_token(session, current_user_config, monkeypatch):
    """Verify using a refresh token instead of access token returns 401"""

    try:
        client, endpoint = current_user_config
        app.dependency_overrides[get_db] = lambda: session
        monkeypatch.setattr("app.services.auth.SECRET_KEY", "test_secret_key" )
        client.post("/register", json=con.TEST_REGISTER_USER)
        login_response = client.post("/login", json=con.TEST_LOGIN_USER)
        refresh_token = login_response.json()["refresh_token"]
        response = client.get(endpoint, headers={"Authorization": f"Bearer {refresh_token}"})
        assert response.status_code == 401

    finally:
        app.dependency_overrides.clear()

def test_current_user_expired_token(session, current_user_config, monkeypatch):
    """verify an expired access token returns 401"""

    try:
        client, endpoint = current_user_config
        app.dependency_overrides[get_db] = lambda: session
        monkeypatch.setattr("app.services.auth.SECRET_KEY", "test_secret_key" )
        expired_token = jwt.encode(con.TEST_EXPIRED_ACCESS_TOKEN, "test_secret_key", algorithm="HS256")
        response = client.get(endpoint, headers={"Authorization": f"Bearer {expired_token}"})
        assert response.status_code == 401

    finally:
        app.dependency_overrides.clear()

@pytest.fixture()
def refresh_config():
    client = TestClient(app)
    endpoint = "/refresh"
    return client, endpoint

def test_get_refresh_token(session, refresh_config, monkeypatch):
    """Verify refreshing a token returns 200 and a new access token"""
    try:
        client, endpoint = refresh_config
        app.dependency_overrides[get_db] = lambda: session
        monkeypatch.setattr("app.services.auth.SECRET_KEY", "test_secret_key" )
        monkeypatch.setattr("app.api.auth.SECRET_KEY", "test_secret_key")
        client.post("/register", json=con.TEST_REGISTER_USER)
        login_response = client.post("/login", json=con.TEST_LOGIN_USER)
        refresh_token = login_response.json()["refresh_token"]
        response = client.post(endpoint, headers={"Authorization": f"Bearer {refresh_token}"})
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["access_token"] is not None

    finally:
        app.dependency_overrides.clear()

def test_missing_refresh_token(session, refresh_config, monkeypatch):
    """verify a missing refresh token returns 401"""

    try:
        client, endpoint = refresh_config
        app.dependency_overrides[get_db] = lambda: session
        monkeypatch.setattr("app.services.auth.SECRET_KEY", "test_secret_key")
        response = client.post(endpoint)
        assert response.status_code == 401

    finally:
        app.dependency_overrides.clear()

def test_invalid_refresh_token(session, refresh_config, monkeypatch):
    """verify a invalid refresh token returns 401"""

    try:
        client, endpoint = refresh_config
        app.dependency_overrides[get_db] = lambda: session
        monkeypatch.setattr("app.services.auth.SECRET_KEY", "test_secret_key")
        response = client.post(endpoint, headers={"Authorization": "Bearer invalid_token"})
        assert response.status_code == 401

    finally:
        app.dependency_overrides.clear()

def test_refresh_access_token(session, refresh_config, monkeypatch):
    """Verify using an access token instead of refresh token returns 401"""

    try:
        client, endpoint = refresh_config
        app.dependency_overrides[get_db] = lambda: session
        monkeypatch.setattr("app.services.auth.SECRET_KEY", "test_secret_key" )
        monkeypatch.setattr("app.api.auth.SECRET_KEY", "test_secret_key")
        client.post("/register", json=con.TEST_REGISTER_USER)
        login_response = client.post("/login", json=con.TEST_LOGIN_USER)
        access_token = login_response.json()["access_token"]
        response = client.post(endpoint, headers={"Authorization": f"Bearer {access_token}"})
        assert response.status_code == 401

    finally:
        app.dependency_overrides.clear()

def test_expired_refresh_token(session, refresh_config, monkeypatch):
    """verify an expired refresh token returns 401"""

    try:
        client, endpoint = refresh_config
        app.dependency_overrides[get_db] = lambda: session
        monkeypatch.setattr("app.services.auth.SECRET_KEY", "test_secret_key" )
        monkeypatch.setattr("app.api.auth.SECRET_KEY", "test_secret_key")
        expired_token = jwt.encode(con.TEST_EXPIRED_REFRESH_TOKEN, "test_secret_key", algorithm="HS256")
        response = client.post(endpoint, headers={"Authorization": f"Bearer {expired_token}"})
        assert response.status_code == 401

    finally:
        app.dependency_overrides.clear()

