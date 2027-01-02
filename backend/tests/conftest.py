from collections.abc import Generator
from datetime import datetime, timedelta, UTC
from sqlalchemy import Connection, Engine, create_engine
from sqlalchemy.orm import Session
from app.db.session import DATABASE_URL_LOCAL
from app.db.models import User, ApiKey
from app.services.auth import hash_token, create_access_token
from app.services.api_keys import create_user_api_key
from tests import constant as con
import pytest, jwt

@pytest.fixture(scope="session")
def test_engine()->Engine:
    """Prepares an engine per test suite, without a live session via given DATABASE_URL."""
    return create_engine(DATABASE_URL_LOCAL)

@pytest.fixture(scope="function")
def db_connection(test_engine: Engine)->Generator[Connection, None, None]:
    """Creates live connection on the fly per test starting from clean state and closes it automatically."""
    with test_engine.connect() as con:
        yield con

@pytest.fixture(scope="function")
def session(db_connection:Connection)->Generator[Session, None, None]:
    """Interrupts all transactions and rolls back DB to default state."""
    transaction = db_connection.begin()
    session = Session(bind=db_connection)
    try:yield session
    finally:
        session.close()
        transaction.rollback()

@pytest.fixture(scope="function")
def test_user(session):
    user = User(username=con.TEST_USER_OVERRIDE_USERNAME,
                email=con.TEST_USER_OVERRIDE_EMAIL,
                hashed_password=con.TEST_USER_OVERRIDE_PASSWORD_HASH)

    session.add(user)
    session.commit()

    return user

@pytest.fixture(scope="function")
def test_other_user(session):
    user = User(username=con.TEST_OTHER_USER_OVERRIDE_USERNAME,
                email=con.TEST_OTHER_USER_OVERRIDE_EMAIL,
                hashed_password=con.TEST_USER_OVERRIDE_PASSWORD_HASH)

    session.add(user)
    session.commit()

    return user

@pytest.fixture(scope="function")
def api_key_headers(session, test_user):
    db_api_key, raw_key = create_user_api_key(session, test_user.id, con.API_KEY_NAME)
    headers = {"X-API-Key": raw_key}
    return headers

@pytest.fixture(scope="function")
def api_key_object(session, test_user):
    db_api_key, raw_key = create_user_api_key(session, test_user.id, con.API_KEY_NAME)
    return db_api_key

@pytest.fixture(scope="function")
def auth_headers(test_user):
    token = create_access_token(test_user.username)
    headers = {"Authorization": f"Bearer {token}"}
    return headers

@pytest.fixture(scope="function")
def other_auth_headers(test_other_user):
    token = create_access_token(test_other_user.username)
    headers = {"Authorization": f"Bearer {token}"}
    return headers