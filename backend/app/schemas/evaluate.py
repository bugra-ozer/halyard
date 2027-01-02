from typing import Any
from pydantic import BaseModel, field_validator
from app.core.enums import EvalReason

class EvalResponse(BaseModel):
    """Output to the flag-evaluation endpoint that sits in evaluate logic.

    Answers should ``user_id`` see ``flag_key`` right now? the answer is
    computed, not stored.

    Attributes:
        flag_key: The flag to evaluate.
        user_id: The user whose exposure is being decided. Used for explicit
            targeting checks and as the rollout bucket key (so the same user
            gets a stable answer for a given flag).
        result: The bool result of the caller request.
        reason: Field that informs the caller what triggered the result.
        matched_rule_id: Optional field that specifies which rule matched as attributes can have multiple clauses.
    """
    flag_key: str
    user_id: str | None
    result: bool
    reason: EvalReason
    matched_rule_id: int | None = None

class EvalRequest(BaseModel):
    """Input to the flag-evaluation endpoint that sits at HTTP boundary.

    Client side query: should ``user_id`` see ``flag_key``

    Attributes:
        flag_key: The flag to evaluate.
        user_id: The user whose exposure is being decided. Used for explicit
            targeting checks and as the rollout bucket key (so the same user
            gets a stable answer for a given flag).
        user_attributes: Optional parameter but may be enforced by FeatureFlag rules (making it required).
    """
    flag_key: str
    user_id: str | None
    user_attributes: dict[str, Any] | None = None

    @field_validator("user_id", mode="after")
    @classmethod
    def check_user_id(cls, v: str | None):
        if isinstance(v, str):
            if len(v.strip())<1: raise ValueError("User id can not be empty.")
            return v.strip()
        return v