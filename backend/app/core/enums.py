from enum import StrEnum, auto

class EvalReason(StrEnum):
    """"""
    FLAG_DISABLED = auto()
    NO_ACTIVE_RULES = auto()
    USER_LIST_MATCH = auto()
    ATTRIBUTE_MATCH = auto()
    PERCENTAGE_ROLLOUT = auto()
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

class EvaluationReason(StrEnum):
    """Belongs to Pydantic EvalRequest schema, reason attribute."""
    FLAG_DISABLED = auto()
    RULE_MATCHED = auto()
    PERCENTAGE_ROLLOUT = auto()
    DEFAULT = auto()