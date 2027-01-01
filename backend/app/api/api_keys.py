from sqlalchemy.orm import Session
from app.db.session import get_db
from fastapi import APIRouter, status, Depends
from app.schemas.api_keys import ApiKeyCreateResponse, ApiKeyCreate
from app.services.auth import get_current_user
from app.services.api_keys import issue_user_api_key
from app.db.models import User

router = APIRouter(prefix="/api-keys", tags=["api-keys"])

@router.post("/", response_model=ApiKeyCreateResponse, status_code=status.HTTP_201_CREATED)
def issue_api_key(
    payload: ApiKeyCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_api_key, raw_key = issue_user_api_key(
        db=db,
        user_id=current_user.id,
        name=payload.name,
        expires_in_days=payload.expires_in_days,
    )

    return ApiKeyCreateResponse(
        id=db_api_key.id,
        name=db_api_key.name,
        prefix=db_api_key.prefix,
        expires_at=db_api_key.expires_at,
        revoked=db_api_key.revoked,
        created_at=db_api_key.created_at,
        raw_key=raw_key,
    )
