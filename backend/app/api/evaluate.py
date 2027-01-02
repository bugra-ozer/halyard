from fastapi import status, HTTPException, APIRouter, Depends
from app.db.models import ApiKey
from app.db.session import get_db
from app.db.crud import get_flag_by_key
from sqlalchemy.orm import Session
from app.schemas.evaluate import EvalRequest, EvalResponse
from app.schemas.flags_n_rules import RuleResponse
from app.services.evaluator import Evaluator
from app.services.api_keys import get_api_key
from app.api import constant as con

router = APIRouter(prefix="/"+con.EP_EVALUATE, tags=[con.EP_EVALUATE], dependencies=[Depends(get_api_key)])

@router.post("", response_model=EvalResponse, status_code=status.HTTP_200_OK)
def evaluate(schema: EvalRequest, session:Session=Depends(get_db), api_key:ApiKey=Depends(get_api_key))->EvalResponse:
    """Evaluate a feature flag for a given user context.

    Looks up the feature flag identified by the provided ``EvalRequest``
    payload, validates its targeting rules, and evaluates them against the
    user ID and optional attributes.

    Args:
        schema: Validated payload containing the flag key, user ID, and
            optional user attributes.
        session: Database session injected via dependency.
        api_key: FastAPI custom API-Key verification dependency.

    Returns:
        EvalResponse: The evaluation outcome, including the boolean decision,
        evaluation reason, and matched rule ID if any.

    Raises:
        HTTPException: 404 Not Found if no flag with the given ``flag_key``
            exists.
    """
    evaluator=Evaluator()
    feature_flag=get_flag_by_key(session, schema.flag_key, user_id=api_key.user_id)
    if feature_flag is None: raise HTTPException(status.HTTP_404_NOT_FOUND, detail=con.ERROR_NO_FLAG_FOUND)

    rules=[RuleResponse.model_validate(rule) for rule in feature_flag.rules]

    result = evaluator.evaluate(flag_key=feature_flag.flag_key,
                       enabled=feature_flag.enabled,
                       user_id=schema.user_id,
                       rules=rules,
                       user_attributes=schema.user_attributes)

    return result