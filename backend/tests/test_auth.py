import pytest
from fastapi.testclient import TestClient
from app.db.session import get_db
from app.main import app
import constant as con


@pytest.fixture()
def register_config():
    client = TestClient(app)
    endpoint = "/register"
    return client, endpoint

def test_register_user_success(session, register_config):
    """Verify registering a new user returns 200 and user data"""
    user_data = con.TEST_REGISTER_USER

    try:
        client, endpoint = register_config
        app.dependency_overrides[get_db] = lambda: session
        response = client.post(endpoint, json=user_data)
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["username"] == user_data["username"]
        assert response_data["email"] == user_data["email"]

    finally:
        app.dependency_overrides.clear()

def test_register_duplicate_username(session, register_config):
    """Verify creating a duplicate user returns 400"""
    user_data = con.TEST_REGISTER_USER
    duplicate_user = con.TEST_REGISTER_DUPLICATE_USER

    try:
        client, endpoint = register_config
        app.dependency_overrides[get_db] = lambda: session
        client.post(endpoint, json=user_data)
        response = client.post(endpoint, json=duplicate_user)
        assert response.status_code == 400
        response_data = response.json()
        assert response_data["detail"] == "Username already registered"

    finally:
        app.dependency_overrides.clear()

def test_register_duplicate_email(session, register_config):
    """Verify creating a duplicate email returns 400"""
    user_data = con.TEST_REGISTER_USER
    duplicate_user = con.TEST_REGISTER_DUPLICATE_EMAIL

    try:
        client, endpoint = register_config
        app.dependency_overrides[get_db] = lambda: session
        client.post(endpoint, json=user_data)
        response = client.post(endpoint, json=duplicate_user)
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
    user_data = con.TEST_REGISTER_USER
    login_data = con.TEST_LOGIN_USER

    try:
        client, endpoint = login_config
        app.dependency_overrides[get_db] = lambda: session
        monkeypatch.setattr("app.main.SECRET_KEY", "test_secret_key" )
        client.post("/register", json=user_data)
        response = client.post(endpoint, json=login_data)
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["access_token"] is not None
        assert response_data["refresh_token"] is not None
        assert response_data["token_type"] == "bearer"

    finally:
        app.dependency_overrides.clear()

def test_login_wrong_password(session, login_config, monkeypatch):
    """Verify logging in a user with incorrect password returns 401"""
    user_data = con.TEST_REGISTER_USER
    login_data = con.TEST_LOGIN_WRONG_PASSWORD

    try:
        client, endpoint = login_config
        app.dependency_overrides[get_db] = lambda: session
        monkeypatch.setattr("app.main.SECRET_KEY", "test_secret_key" )
        client.post("/register", json=user_data)
        response = client.post(endpoint, json=login_data)
        assert response.status_code == 401
        response_data = response.json()
        assert response_data["detail"] == "Incorrect Username or Password"

    finally:
        app.dependency_overrides.clear()

def test_login_nonexistent_user(session, login_config):
    """Verify logging a nonexistent user returns 401"""
    user_data = con.TEST_REGISTER_USER
    login_data = con.TEST_LOGIN_NONEXISTENT_USER

    try:
        client, endpoint = login_config
        app.dependency_overrides[get_db] = lambda: session
        client.post("/register", json=user_data)
        response = client.post(endpoint, json=login_data)
        assert response.status_code == 401
        response_data = response.json()
        assert response_data["detail"] == "Incorrect Username or Password"

    finally:
        app.dependency_overrides.clear()


