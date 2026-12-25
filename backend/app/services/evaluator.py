from app.core.enums import RULE_PRIORITY, Operator, EvalReason
from app.schemas.flags_n_rules import RuleResponse, UserListConditions, AttributeConditions, PercentageConditions, \
    AttributeClause
from app.schemas.evaluate import EvalResponse
from typing import Any
import hashlib

class Evaluator():
    """Evaluate feature flags based on enabled state, target users, and rollout percentage."""
    def __init__(self):
        pass

    def evaluate(
            self,
            flag_key: str,
            enabled: bool,
            user_id: str | None = None,
            rules: list[RuleResponse] | None = None,
            user_attributes: dict[str, Any] | None = None
    )->EvalResponse:
        """Determine if a feature flag is active for a given request.

        Args:
            flag_key: Identifier of the feature flag, used for bucketing.
            enabled: Whether the flag is globally enabled.
            user_id: ID of the requesting user, used for targeting and bucketing.
            rules: list of RuleResponse that are tied to Pydantic schemas
            user_attributes: API given data

        Returns:
            True if the flag is active for this request, otherwise False.
        """
        guards=self._global_guards(enabled, rules)
        if guards is not None: return EvalResponse(flag_key=flag_key, user_id=user_id, result=False, reason=guards)

        ordered_rules = sorted(rules, key=lambda rule: RULE_PRIORITY[rule.rule_type]) # noqa, rules checked in _global_guards
        for rule in ordered_rules:
            if isinstance(rule.conditions, UserListConditions):
                if user_id in rule.conditions.user_ids: return EvalResponse(flag_key=flag_key, user_id=user_id, result=True, reason=EvalReason.USER_LIST_MATCH)
            elif isinstance(rule.conditions, AttributeConditions):
                if self._evaluate_attribute(rule, user_attributes): return EvalResponse(flag_key=flag_key, user_id=user_id, result=True, reason=EvalReason.ATTRIBUTE_MATCH)
            elif isinstance(rule.conditions, PercentageConditions):
                if self._evaluate_percentage(rule, user_id, flag_key): return EvalResponse(flag_key=flag_key, user_id=user_id, result=True, reason=EvalReason.ROLLOUT_PERCENTAGE_MATCH)
        return EvalResponse(flag_key=flag_key, user_id=user_id, result=False, reason=EvalReason.NO_MATCH)

    @staticmethod
    def _global_guards(enabled, rules):
        """Return an immediate decision from guards, or None to continue to bucketing.

        Returns:
            True or False if a guard decides, otherwise None.
        """
        if not enabled: return EvalReason.FLAG_DISABLED
        elif not rules: return EvalReason.NO_ACTIVE_RULES
        return None

    def _evaluate_percentage(self, rule:RuleResponse, user_id: str | None, flag_key: str)->bool:
        """Returns boolean based on whether given user's deterministic bucket falls into rollout percentage of the rule."""
        if rule.conditions.percentage is None: return False # noqa checked as isinstance at top level

        rollout_percentage=rule.conditions.percentage # noqa
        if rollout_percentage == 0: return False
        elif rollout_percentage == 100: return True
        elif 1 <= rollout_percentage <= 99:
            if isinstance(user_id, str) and user_id.strip() != "":
                bucket=self._get_user_bucket(flag_key, user_id)
                return bucket<rollout_percentage
            return False
        return False

    def _evaluate_attribute(self, rule:RuleResponse, user_attributes:dict[str, Any] | None)->bool:
        """Compares rule clauses to user_attributes.

        Returns:
            True if `field`, `operator` `value` rule clauses matches given user_attributes.
            False on missing attribute that exists in rule but not in `user_attribute`, empty clauses or user_attribute."""
        if not user_attributes: return False
        if not rule.conditions.clauses: return False # noqa

        for clause in rule.conditions.clauses: # noqa
            user_value = user_attributes.get(clause.field)
            if user_value is None: return False
            if not self._evaluate_operators(clause, user_value): return False
        return True

    @staticmethod
    def _evaluate_operators(clause:AttributeClause, user_value)-> bool:
        """Checks operators' semantic False cases. The clause value and user_value bool cases depend on operators.

        While operator is NOT_EQUALS and user_value equals clause.value returns False, stopping evaluation and returning False.

        Returns:
            bool.
        """
        # EQUAL / NOT EQUALS
        if clause.operator == Operator.EQUALS:
            if user_value != clause.value: return False
            return True
        elif clause.operator == Operator.NOT_EQUALS:
            if user_value == clause.value: return False
            return True

        # IN
        elif clause.operator == Operator.IN:
            if not isinstance(clause.value, list): return False
            if user_value not in clause.value: return False
            return True

        # CONTAINS
        elif clause.operator == Operator.CONTAINS:
            if not (isinstance(clause.value, str) and isinstance(user_value, str)): return False
            if clause.value not in user_value: return False
            return True

    @staticmethod
    def _get_user_bucket(flag_key: str, user_id: str):
        """Map a (flag_key, user_id) pair deterministically to a 0-99 bucket.

        Args:
            flag_key: Identifier of the feature flag.
            user_id: ID of the requesting user.

        Returns:
            Integer bucket in the range 0-99.
        """
        hash_string = flag_key + user_id
        hash_res = int(hashlib.sha256(hash_string.encode()).hexdigest(),16)  # create user_id+flag_key string hash and convert to integer
        bucket = hash_res % 100
        return bucket