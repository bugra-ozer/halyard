from enum import StrEnum, auto

class EvalReason(StrEnum):
    """Belongs to evaluate/evaluator logic, hints caller reason."""
    FLAG_DISABLED = auto()
    NO_ACTIVE_RULES = auto()
    USER_LIST_MATCH = auto()
    ATTRIBUTE_MATCH = auto()
    ROLLOUT_PERCENTAGE_MATCH = auto()
    NO_MATCH = auto()

# Fixed enum strings for API normalization.

class RuleType(StrEnum):
    """Belongs to Pydantic schema's Rule class."""
    USER_LIST = auto()
    ATTRIBUTE = auto()
    PERCENTAGE = auto()

RULE_PRIORITY = {
    RuleType.USER_LIST: 0,
    RuleType.ATTRIBUTE: 1,
    RuleType.PERCENTAGE: 2,
}

class Operator(StrEnum):
    """Belongs to Pydantic schema's Rule Create, Update, Response class' conditions attribute."""
    EQUALS = auto()
    NOT_EQUALS = auto()
    IN = auto()
    CONTAINS = auto()