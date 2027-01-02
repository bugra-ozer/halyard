from datetime import UTC, datetime, timedelta
from sqlalchemy.orm import Session
from fastapi import HTTPException, Depends
from app.db.session import get_db
from app.db.crud import create_api_key, get_api_key_by_hash
from app.db.models import ApiKey
from app.services.auth import hash_token
from app.core.config import api_key_header
import secrets

def generate_api_key_parts() -> tuple[str, str, str]:
    raw_key = "sdk_" + secrets.token_urlsafe(32)
    prefix = raw_key[:16]
    token_hash = hash_token(raw_key)
    return raw_key, prefix, token_hash

def issue_user_api_key(db: Session, user_id: int, name: str, expires_in_days: int | None = None,) -> tuple[ApiKey, str]:
    raw_key, prefix, token_hash = generate_api_key_parts()

    expires_at = None
    if expires_in_days is not None:
        expires_at = datetime.now(UTC) + timedelta(days=expires_in_days)

    db_api_key = create_api_key(
        db=db,
        user_id=user_id,
        token_hash=token_hash,
        prefix=prefix,
        name=name,
        expires_at=expires_at,
    )

    return db_api_key, raw_key

def get_api_key(api_key: str | None = Depends(api_key_header), db: Session = Depends(get_db)):
    if not api_key:
        raise HTTPException(status_code=401)

    token_hash = hash_token(api_key)
    db_api_key = get_api_key_by_hash(db, token_hash)

    if db_api_key is None: raise HTTPException(status_code=401, detail="Invalid or expired API key")
    elif db_api_key.revoked: raise HTTPException(status_code=401, detail="Invalid or expired API key")
    elif db_api_key.expires_at:
        if db_api_key.expires_at < datetime.now(UTC):
            raise HTTPException(status_code=401, detail="Invalid or expired API key")

    return db_api_key