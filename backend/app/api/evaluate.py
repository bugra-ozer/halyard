from fastapi import status, HTTPException
from fastapi import APIRouter, Depends
from app.db.session import get_db
from app.db.crud import get_flag_by_key
from sqlalchemy.orm import Session
from app.schemas.evaluate import EvalRequest, EvalResponse
from app.services.evaluator import Evaluator
from app.api import constant as con

router = APIRouter(prefix="/"+con.EP_EVALUATE, tags=[con.EP_EVALUATE])

@router.post("", response_model=EvalResponse, status_code=status.HTTP_200_OK)
def evaluate(schema: EvalRequest, session:Session=Depends(get_db))->EvalResponse:
    """"""
    evaluator=Evaluator()
    feature_flag=get_flag_by_key(session, schema.flag_key)
    if feature_flag is None: raise HTTPException(status.HTTP_404_NOT_FOUND, detail=con.ERROR_NO_FLAG_FOUND)

    rules=feature_flag.rules

    result = evaluator.evaluate(flag_key=feature_flag.flag_key,
                       enabled=feature_flag.enabled,
                       user_id=schema.user_id,
                       rules=rules,
                       user_attributes=schema.user_attributes)

    return result