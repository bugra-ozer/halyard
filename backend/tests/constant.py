from datetime import datetime, timedelta, UTC

URL_TEST="http://test"
TEST_USER_STR= "robert"
TEST_USER_MAIN_STR= "xtpr"
TEST_USER_ID_EMPTY=""
TEST_TARGET_EXC={TEST_USER_STR}
TEST_TARGET_INC= {TEST_USER_STR, TEST_USER_MAIN_STR}
TEST_FLAG_KEY= "feat_click"
TEST_ROLLOUT_Q=25
TEST_ROLLOUT_Q2=50
TEST_ROLLOUT_MAX=100
TEST_ROLLOUT_MIN=0


#Keys
KEY_EXC= "target_user_exc"
KEY_INC= "target_user_inc"
KEY_USER_ID= "user_id"
KEY_EVALUATOR= "evaluator"
KEY_FLAG_KEY="flag_key"
KEY_RULES="rules"
KEY_ID="id"
KEY_ENABLED="enabled"
KEY_ROLLOUT_PERCENTAGE="rollout_percentage"
KEY_TARGET_USERS="target_users"
KEY_DESCRIPTION="description"
KEY_CONDITIONS="conditions"
KEY_NAME="name"
KEY_RULE_TYPE="rule_type"
KEY_RULE_RESPONSE="rule_response"
KEY_USER_ATTRIBUTES="user_attributes"
# Test flags

    # POST /flags
TEST_FLAG_SUCCESS=\
    {
  "flag_key": "beta_dashboard",
  "enabled": True
    }

TEST_FLAG_PYDANTIC_FAIL_ONE=\
    {
  "flag_key": "beta_dashboard",
  "enabled": True,
  "rollout_percentage": 200
    }

TEST_FLAG_PYDANTIC_FAIL_TWO=\
    {
  "enabled": True,
  "rollout_percentage": 100
    }

    #GET /flags/flag_key
TEST_GET_FLAG_KEY="products_dashboard"
TEST_FLAG_DESC="Dashboard that enables products to be discounted, removed, added, changed stocks."
TEST_FLAG_TARGET_U=['2','5','425']
TEST_RULE_NAME="UK_Beta"
TEST_RULE_NAME_ALT="NTH_BETA"
TEST_ATTR_RULE_TYPE="attribute"
TEST_USER_LIST_RULE_TYPE="user_list"
TEST_PERCENTAGE_RULE_TYPE="percentage"
TEST_RULE_ATTR_CONDITIONS= \
    [
            {
            "field": "user_country",
            "operator": "equals",
            "value": "UK"
            }
    ]
TEST_RULE_USER_LIST_CONDITIONS_INC=[TEST_USER_MAIN_STR, TEST_USER_STR]
TEST_RULE_USER_ATTRIBUTES={"user_country": "UK"}
TEST_RULE_MISMATCH_USER_ATTRIBUTES={"region": "England"}

TEST_RULE_ENABLED=True

     # POST /flags/{flag_key}/rules
TEST_RULE_SUCCESS= \
    {
        "name": TEST_RULE_NAME,
        "rule_type": TEST_ATTR_RULE_TYPE,
        "conditions": {"clauses": TEST_RULE_ATTR_CONDITIONS},
        "enabled": True
    }

TEST_RULE_INVALID_FAILURE= \
    {
        "name": "UK Beta Testers",
        "rule_type": "attribute_match",
        "conditions": {
            "country": "UK",
            "plan": "pro"
        },
        "enabled": 52
    }

TEST_RULE_MISMATCH_FAILURE= \
    {
        "name": "UK Beta Testers",
        "rule_type": "attribute",
        "conditions":
            {
            "field": "user_country",
            "operator": "equals",
            "value": "UK"
            },
        "enabled": True
    }

TEST_USER_OVERRIDE_USERNAME= "testuser123"
TEST_OTHER_USER_OVERRIDE_USERNAME= "other_user"
TEST_OTHER_USER_OVERRIDE_EMAIL="other_user@test.com"
TEST_USER_OVERRIDE_EMAIL="testuser123@test.com"
TEST_USER_OVERRIDE_PASSWORD_HASH="a3f1c9e27b4d6a8f0e5c2b7d9146f3a8c7e0b5d2f9a14c6e8b3d7f0a2c5e9b41"

# Test Auth

TEST_REGISTER_USER = \
    {
        "username": "testuser123",
        "email": "testuser123@test.com",
        "password": "password123"
    }

TEST_LOGIN_USER = \
    {
        "username": "testuser123",
        "password": "password123"
    }

TEST_REGISTER_DUPLICATE_USER = \
    {
        "username": "testuser123",
        "email": "testuser345@test.com",
        "password": "password123"
    }

TEST_REGISTER_DUPLICATE_EMAIL = \
    {
        "username": "testuser345",
        "email": "testuser123@test.com",
        "password": "password123"
    }

TEST_REGISTER_PYDANTIC_FAIL_ONE = \
    {
        "email": "testuser123@test.com",
        "password": "password123"
    }

TEST_REGISTER_PYDANTIC_FAIL_TWO = \
    {
        "username": "testuser123",
        "password": "password123"
    }

TEST_REGISTER_PYDANTIC_FAIL_THREE = \
    {
        "username": "testuser123",
        "email": "testuser123@test.com"
    }

TEST_LOGIN_WRONG_PASSWORD = \
    {
        "username": "testuser123",
        "password": "Incorrect123"
    }

TEST_LOGIN_NONEXISTENT_USER = \
    {
        "username": "Incorrect123",
        "password": "password123"
    }

TEST_LOGIN_PYDANTIC_FAIL_ONE = \
    {
        "password": "password123"
    }

TEST_LOGIN_PYDANTIC_FAIL_TWO = \
    {
        "username": "testuser123"
    }

TEST_EXPIRED_ACCESS_TOKEN = \
    {
        "sub":"testuser123",
        "type": "access",
        "exp": datetime.now(UTC) - timedelta(hours=1)
    }

TEST_EXPIRED_REFRESH_TOKEN = \
    {
        "sub":"testuser123",
        "type": "access",
        "exp": datetime.now(UTC) - timedelta(hours=1)
    }

# API_Keys

DUMMY_API_KEY_STR = '9qoPZQgXGqdTn4qKG9QJ_rX8tiPAJWDX_SBb70E4ZFY'
API_KEY_NAME = "CI_Pipeline"