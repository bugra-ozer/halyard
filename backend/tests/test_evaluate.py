from app.db.models import FeatureFlag, Rule
from app.db.session import get_db
from app.api.constant import EP_EVALUATE
from app.main import app
from fastapi.testclient import TestClient
from app.schemas.evaluate import EvalResponse
from app.schemas.flags_n_rules import AttributeConditions
from app.services.auth import get_api_key
import pytest, constant as con

@pytest.fixture()
def config():
    """Provide a TestClient and the flag endpoint path for tests."""
    client=TestClient(app)
    endpoint = "/" + EP_EVALUATE
    return client, endpoint

def test_attribute_success(session, config, test_user, api_key_headers):
    """Test valid flag and rules with user_attribute match returns status code 200 and EvalResponse.result (in JSON form) True."""
    try:
        client , endpoint = config
        flag_key = con.TEST_GET_FLAG_KEY
        app.dependency_overrides[get_db] = lambda: session  # fixture session

        fake_db_flag=FeatureFlag(flag_key=flag_key, user_id=test_user.id, enabled=True, description=con.TEST_FLAG_DESC)
        session.add(fake_db_flag)
        session.commit()

        conditions=AttributeConditions(clauses=con.TEST_RULE_ATTR_CONDITIONS)
        attribute_conditions=conditions.model_dump(mode="json")
        fake_db_rule=Rule(feature_flag_id=fake_db_flag.id, name=con.TEST_RULE_NAME, rule_type=con.TEST_ATTR_RULE_TYPE, conditions=attribute_conditions, enabled=True)
        session.add(fake_db_rule)
        session.commit()

        request = {con.KEY_FLAG_KEY: fake_db_flag.flag_key, con.KEY_USER_ID: con.TEST_USER_MAIN_STR, con.KEY_USER_ATTRIBUTES: con.TEST_RULE_USER_ATTRIBUTES}
        response = client.post(endpoint, json=request, headers=api_key_headers)
        data=response.json()
        assert response.status_code == 200
        assert data['result'] == True
    finally:
        app.dependency_overrides.clear()

def test_attribute_mismatch_success(session, config, test_user, api_key_headers):
    """Test valid flag and rules with mismatch user_attributes returns status code 200 and EvalResponse.result (in JSON form) False."""
    try:
        client , endpoint = config
        flag_key = con.TEST_GET_FLAG_KEY
        app.dependency_overrides[get_db] = lambda: session  # fixture session

        fake_db_flag=FeatureFlag(flag_key=flag_key, user_id=test_user.id, enabled=True, description=con.TEST_FLAG_DESC)
        session.add(fake_db_flag)
        session.commit()

        conditions=AttributeConditions(clauses=con.TEST_RULE_ATTR_CONDITIONS)
        attribute_conditions=conditions.model_dump(mode="json")
        fake_db_rule=Rule(feature_flag_id=fake_db_flag.id, name=con.TEST_RULE_NAME, rule_type=con.TEST_ATTR_RULE_TYPE, conditions=attribute_conditions, enabled=True)
        session.add(fake_db_rule)
        session.commit()

        request = {con.KEY_FLAG_KEY: fake_db_flag.flag_key, con.KEY_USER_ID: con.TEST_USER_MAIN_STR, con.KEY_USER_ATTRIBUTES: con.TEST_RULE_MISMATCH_USER_ATTRIBUTES}
        response = client.post(endpoint, json=request, headers=api_key_headers)
        data=response.json()
        assert response.status_code == 200
        assert data['result'] == False
    finally:
        app.dependency_overrides.clear()

def test_attribute_empty_success(session, config, test_user, api_key_headers):
    """Test valid flag and rules with empty user_attributes returns status code 200 and EvalResponse.result (in JSON form) False."""
    try:
        client , endpoint = config
        flag_key = con.TEST_GET_FLAG_KEY
        app.dependency_overrides[get_db] = lambda: session  # fixture session

        fake_db_flag=FeatureFlag(flag_key=flag_key, user_id=test_user.id, enabled=True, description=con.TEST_FLAG_DESC)
        session.add(fake_db_flag)
        session.commit()

        conditions=AttributeConditions(clauses=con.TEST_RULE_ATTR_CONDITIONS)
        attribute_conditions=conditions.model_dump(mode="json")
        fake_db_rule=Rule(feature_flag_id=fake_db_flag.id, name=con.TEST_RULE_NAME, rule_type=con.TEST_ATTR_RULE_TYPE, conditions=attribute_conditions, enabled=True)
        session.add(fake_db_rule)
        session.commit()

        request = {con.KEY_FLAG_KEY: fake_db_flag.flag_key, con.KEY_USER_ID: con.TEST_USER_MAIN_STR}
        response = client.post(endpoint, json=request, headers=api_key_headers)
        data=response.json()
        assert response.status_code == 200
        assert data['result'] == False
    finally:
        app.dependency_overrides.clear()

def test_kill_switch_success(session, config, test_user, api_key_headers):
    """Test valid flag and rules with enabled kill-switch (Feature Flag) and attribute match returns status code 200 and EvalResponse.result (in JSON form) False."""
    try:
        client , endpoint = config
        flag_key = con.TEST_GET_FLAG_KEY
        app.dependency_overrides[get_db] = lambda: session  # fixture session

        fake_db_flag=FeatureFlag(flag_key=flag_key, user_id=test_user.id, enabled=False, description=con.TEST_FLAG_DESC)
        session.add(fake_db_flag)
        session.commit()

        conditions=AttributeConditions(clauses=con.TEST_RULE_ATTR_CONDITIONS)
        attribute_conditions=conditions.model_dump(mode="json")
        fake_db_rule=Rule(feature_flag_id=fake_db_flag.id, name=con.TEST_RULE_NAME, rule_type=con.TEST_ATTR_RULE_TYPE, conditions=attribute_conditions, enabled=True)
        session.add(fake_db_rule)
        session.commit()

        request = {con.KEY_FLAG_KEY: fake_db_flag.flag_key, con.KEY_USER_ID: con.TEST_USER_MAIN_STR, con.KEY_USER_ATTRIBUTES: con.TEST_RULE_USER_ATTRIBUTES}
        response = client.post(endpoint, json=request, headers=api_key_headers)
        data=response.json()
        assert response.status_code == 200
        assert data['result'] == False
    finally:
        app.dependency_overrides.clear()

def test_non_flag_failure(session, config, test_user, api_key_headers):
    """Test non-existing flag and non-existing rules returns 404."""
    try:
        client , endpoint = config
        flag_key = con.TEST_GET_FLAG_KEY
        app.dependency_overrides[get_db] = lambda: session  # fixture session

        fake_db_flag=FeatureFlag(flag_key=flag_key, user_id=test_user.id, enabled=False, description=con.TEST_FLAG_DESC)

        request = {con.KEY_FLAG_KEY: fake_db_flag.flag_key, con.KEY_USER_ID: con.TEST_USER_MAIN_STR, con.KEY_USER_ATTRIBUTES: con.TEST_RULE_USER_ATTRIBUTES}
        response = client.post(endpoint, json=request, headers=api_key_headers)
        assert response.status_code == 404
    finally:
        app.dependency_overrides.clear()

def test_invalid_request(session, config, test_user, api_key_headers):
    """Test non-existing flag, non-existing rules and invalid user_id returns 422 before 404 (It does not reach route)."""
    try:
        client , endpoint = config
        flag_key = con.TEST_GET_FLAG_KEY
        app.dependency_overrides[get_db] = lambda: session  # fixture session

        fake_db_flag=FeatureFlag(flag_key=flag_key, user_id=test_user.id, enabled=False, description=con.TEST_FLAG_DESC)

        request = {con.KEY_FLAG_KEY: fake_db_flag.flag_key, con.KEY_USER_ID: con.TEST_USER_ID_EMPTY, con.KEY_USER_ATTRIBUTES: con.TEST_RULE_MISMATCH_USER_ATTRIBUTES}
        response = client.post(endpoint, json=request, headers=api_key_headers)
        assert response.status_code == 422
    finally:
        app.dependency_overrides.clear()