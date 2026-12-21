import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db.session import get_db

@pytest.fixture()
def config():
    client = TestClient(app)
    endpoint = "/register"
    return client, endpoint

def test_register_user_success(session, config):
    """Verfiy registering a new user returns 200 and user data"""
    user_data = {"username": "testuser123", "email": "testuser123@test.com", "password": "password123"}

    try:
        client, endpoint = config
        app.dependency_overrides[get_db] = lambda: session
        response = client.post(endpoint, json=user_data)
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["username"] == user_data["username"]
        assert response_data["email"] == user_data["email"]

    finally:
        app.dependency_overrides.clear()

def test_register_duplicate_username(session, config):
    """Verify creating a duplicate user returns 400"""
    user_data = {"username": "testuser123", "email": "testuser123@test.com", "password": "password123"}
    duplicate_user = {"username": "testuser123", "email": "testuser345@test.com", "password": "password345"}

    try:
        client, endpoint = config
        app.dependency_overrides[get_db] = lambda: session
        client.post(endpoint, json=user_data)
        response = client.post(endpoint, json=duplicate_user)
        assert response.status_code == 400
        response_data = response.json()
        assert response_data["detail"] == "Username already registered"

    finally:
        app.dependency_overrides.clear()

def test_register_duplicate_email(session, config):
    """Verify creating a duplicate email returns 400"""
    user_data = {"username": "testuser123", "email": "testuser123@test.com", "password": "password123"}
    duplicate_user = {"username": "testuser345", "email": "testuser123@test.com", "password": "password345"}

    try:
        client, endpoint = config
        app.dependency_overrides[get_db] = lambda: session
        client.post(endpoint, json=user_data)
        response = client.post(endpoint, json=duplicate_user)
        assert response.status_code == 400
        response_data = response.json()
        assert response_data["detail"] == "Email already registered"

    finally:
        app.dependency_overrides.clear()


