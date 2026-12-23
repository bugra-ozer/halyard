from datetime import datetime, UTC
from app.services.evaluator import Evaluator
from app.schemas.flags_n_rules import RuleResponse, UserListConditions, AttributeConditions, PercentageConditions
from app.core.enums import RuleType
import pytest, constant as con

@pytest.fixture
def config():
    evaluator=Evaluator()
    return {con.KEY_FLAG_KEY: con.TEST_FLAG_KEY, con.KEY_EVALUATOR: evaluator}

def rule_fixture(rule_type: RuleType, conditions: UserListConditions | AttributeConditions | PercentageConditions, enabled:bool=True):
    """Create rule DB boilerplate internals."""
    return RuleResponse(id=5, feature_flag_id=25, name=con.TEST_RULE_NAME, rule_type=rule_type, conditions=conditions, enabled=enabled, created_at=datetime.now(UTC))

def test_enabled_false(config):
    """Tests if class returns False while rest of the settings are set to be True."""
    config_dict=config
    evaluator, flag_key=config_dict[con.KEY_EVALUATOR], config_dict[con.KEY_FLAG_KEY]
    rule_type=RuleType(con.TEST_ATTR_RULE_TYPE)
    conditions=AttributeConditions(clauses=con.TEST_RULE_ATTR_CONDITIONS)
    rule_request=rule_fixture(rule_type, conditions)
    if not (isinstance(flag_key, str) and isinstance(evaluator, Evaluator) and isinstance(rule_request, RuleResponse)): raise ValueError()
    eval_response=evaluator.evaluate(flag_key=flag_key, enabled=False, rules=[rule_request])
    assert eval_response.result==False

def test_empty_user_attributes(config):
    """Tests given valid attribute conditions, rule_type and empty user_attributes evaluates to False."""
    config_dict=config
    evaluator, flag_key=config_dict[con.KEY_EVALUATOR], config_dict[con.KEY_FLAG_KEY]
    rule_type=RuleType(con.TEST_ATTR_RULE_TYPE)
    conditions=AttributeConditions(clauses=con.TEST_RULE_ATTR_CONDITIONS)
    rule_request=rule_fixture(rule_type, conditions)
    if not (isinstance(flag_key, str) and isinstance(evaluator, Evaluator) and isinstance(rule_request, RuleResponse)): raise ValueError()
    eval_response=evaluator.evaluate(flag_key=flag_key, enabled=True, rules=[rule_request])
    assert eval_response.result==False
    
def test_mismatch_user_attributes(config):
    """Tests given valid attribute conditions, rule_type and valid but mismatched user_attributes evaluates to False."""
    config_dict=config
    evaluator, flag_key=config_dict[con.KEY_EVALUATOR], config_dict[con.KEY_FLAG_KEY]
    rule_type=RuleType(con.TEST_ATTR_RULE_TYPE)
    user_attributes=con.TEST_RULE_MISMATCH_USER_ATTRIBUTES
    conditions=AttributeConditions(clauses=con.TEST_RULE_ATTR_CONDITIONS)
    rule_request=rule_fixture(rule_type, conditions)
    if not (isinstance(flag_key, str) and isinstance(evaluator, Evaluator) and isinstance(rule_request, RuleResponse)): raise ValueError()
    eval_response=evaluator.evaluate(flag_key=flag_key, enabled=True, rules=[rule_request], user_attributes=user_attributes)
    assert eval_response.result==False

def test_valid_user_attributes(config):
    """Tests given valid attribute conditions, rule_type and empty user_attributes evaluates to False."""
    config_dict=config
    evaluator, flag_key=config_dict[con.KEY_EVALUATOR], config_dict[con.KEY_FLAG_KEY]
    rule_type=RuleType(con.TEST_ATTR_RULE_TYPE)
    user_attributes=con.TEST_RULE_USER_ATTRIBUTES
    conditions=AttributeConditions(clauses=con.TEST_RULE_ATTR_CONDITIONS)
    rule_request=rule_fixture(rule_type, conditions)
    if not (isinstance(flag_key, str) and isinstance(evaluator, Evaluator) and isinstance(rule_request, RuleResponse)): raise ValueError()
    eval_response=evaluator.evaluate(flag_key=flag_key, enabled=True, rules=[rule_request], user_attributes=user_attributes)
    assert eval_response.result==True
    
def test_user_id_in_target_users(config):
    """Tests given a user in the target users list evaluates to True."""
    config_dict=config
    evaluator, flag_key = config_dict[con.KEY_EVALUATOR], config_dict[con.KEY_FLAG_KEY]
    user_id = con.TEST_USER_MAIN_STR
    rule_type = RuleType(con.TEST_ATTR_RULE_TYPE)
    conditions = UserListConditions(user_ids=con.TEST_RULE_USER_LIST_CONDITIONS_INC)
    rule_request = rule_fixture(rule_type, conditions)
    if not (isinstance(flag_key, str) and isinstance(evaluator, Evaluator) and isinstance(rule_request,RuleResponse)): raise ValueError()
    eval_response=evaluator.evaluate(flag_key=flag_key, enabled=True, rules=[rule_request], user_id=user_id)
    assert eval_response.result==True

def test_rollout_min(config):
    """Tests rollout at the minimum fallout value for an excluded-target user."""
    config_dict=config
    evaluator, flag_key = config_dict[con.KEY_EVALUATOR], config_dict[con.KEY_FLAG_KEY]
    rule_type = RuleType(con.TEST_ATTR_RULE_TYPE)
    conditions = PercentageConditions(percentage=con.TEST_ROLLOUT_MIN)
    rule_request = rule_fixture(rule_type, conditions)
    if not (isinstance(flag_key, str) and isinstance(evaluator, Evaluator) and isinstance(rule_request,RuleResponse)): raise ValueError()
    eval_response=evaluator.evaluate(flag_key=flag_key, enabled=True, rules=[rule_request])
    assert eval_response.result==False

def test_rollout_max(config):
    """Tests rollout at the maximum fallout value for an excluded-target user."""
    config_dict = config
    evaluator, flag_key = config_dict[con.KEY_EVALUATOR], config_dict[con.KEY_FLAG_KEY]
    rule_type = RuleType(con.TEST_ATTR_RULE_TYPE)
    conditions = PercentageConditions(percentage=con.TEST_ROLLOUT_MAX)
    rule_request = rule_fixture(rule_type, conditions)
    if not (isinstance(flag_key, str) and isinstance(evaluator, Evaluator) and isinstance(rule_request,RuleResponse)): raise ValueError()
    eval_response=evaluator.evaluate(flag_key=flag_key, enabled=True, rules=[rule_request])
    assert eval_response.result == True

def test_rollout_mid_empty_user(config):
    """Tests mid-range rollout values with an empty user ID."""
    config_dict = config
    evaluator, flag_key = config_dict[con.KEY_EVALUATOR], config_dict[con.KEY_FLAG_KEY]
    user_id=con.TEST_USER_ID_EMPTY
    rule_type = RuleType(con.TEST_ATTR_RULE_TYPE)

    conditions_one = PercentageConditions(percentage=con.TEST_ROLLOUT_Q)
    rule_request = rule_fixture(rule_type, conditions_one)
    if not (isinstance(flag_key, str) and isinstance(evaluator, Evaluator) and isinstance(rule_request,RuleResponse)): raise ValueError()
    eval_response_one = evaluator.evaluate(flag_key=flag_key, enabled=True, rules=[rule_request], user_id=user_id)

    conditions_two = PercentageConditions(percentage=con.TEST_ROLLOUT_Q2)
    rule_request = rule_fixture(rule_type, conditions_two)
    if not (isinstance(flag_key, str) and isinstance(evaluator, Evaluator) and isinstance(rule_request,RuleResponse)): raise ValueError()
    eval_response_two = evaluator.evaluate(flag_key=flag_key, enabled=True, rules=[rule_request], user_id=user_id)
    assert eval_response_one.result == False and eval_response_two.result == False

def test_rollout_mid(config):
    """Tests mid-range rollout values for a normal user ID."""
    config_dict = config
    evaluator, flag_key = config_dict[con.KEY_EVALUATOR], config_dict[con.KEY_FLAG_KEY]
    user_id=con.TEST_USER_MAIN_STR
    rule_type = RuleType(con.TEST_ATTR_RULE_TYPE)

    conditions_one = PercentageConditions(percentage=con.TEST_ROLLOUT_Q)
    rule_request = rule_fixture(rule_type, conditions_one)
    if not (isinstance(flag_key, str) and isinstance(evaluator, Evaluator) and isinstance(rule_request,RuleResponse)): raise ValueError()
    eval_response_one = evaluator.evaluate(flag_key=flag_key, enabled=True, rules=[rule_request], user_id=user_id)

    conditions_two = PercentageConditions(percentage=con.TEST_ROLLOUT_Q2)
    rule_request = rule_fixture(rule_type, conditions_two)
    if not (isinstance(flag_key, str) and isinstance(evaluator, Evaluator) and isinstance(rule_request,RuleResponse)): raise ValueError()
    eval_response_two = evaluator.evaluate(flag_key=flag_key, enabled=True, rules=[rule_request], user_id=user_id)
    assert eval_response_one.result == False and eval_response_two.result == True