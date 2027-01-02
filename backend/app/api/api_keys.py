from sqlalchemy.orm import Session
from app.db.session import get_db
from fastapi import APIRouter, status, Depends, HTTPException
from app.schemas.api_keys import ApiKeyCreateResponse, ApiKeyCreate, ApiKeyResponse
from app.services.auth import get_current_user
from app.services.api_keys import create_user_api_key
from app.db.crud import get_api_keys_by_user, revoke_api_key
from app.db.models import User
from app.api import constant as con

router = APIRouter(prefix="/api-keys", tags=["api-keys"])

@router.post("/", response_model=ApiKeyCreateResponse, status_code=status.HTTP_201_CREATED)
def issue_api_key(payload: ApiKeyCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user),):
    db_api_key, raw_key = create_user_api_key(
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

@router.get("/", response_model=list[ApiKeyResponse], status_code=status.HTTP_200_OK)
def get_api_keys(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_api_keys = get_api_keys_by_user(db=db, user_id=current_user.id)

    return db_api_keys

@router.delete("/"+con.EP_API_KEY_ID_KEY, status_code=status.HTTP_204_NO_CONTENT)
def delete_api_key(key_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_api_key = revoke_api_key(db=db, user_id = current_user.id, api_key_id=key_id)

    if not db_api_key: raise HTTPException(status.HTTP_404_NOT_FOUND)