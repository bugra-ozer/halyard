from datetime import datetime, UTC, timedelta
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.crud import get_user_by_username #get_api_key_by_hash
from fastapi import HTTPException, Depends
from app.core.config import SECRET_KEY, ALGORITHM, pwd_context, oauth2_scheme, api_key_header
import jwt, secrets, os, hashlib

def create_refresh_token():
    """Create a random refresh token string for a user.

        Returns:
            Random secrets, size 32 string.
        """
    token = secrets.token_urlsafe(32)
    return token

def create_access_token(username: str):
    """Create a JWT access token for a user.

    Args:
        username: Username to encode into the JWT.

    Returns:
        Encoded JWT access token.
    """
    payload = {"sub": username, "type": "access", "exp": datetime.now(UTC) + timedelta(minutes=15)}
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return token

def get_current_user(token=Depends(oauth2_scheme), db: Session = Depends(get_db)):
    """get current authenticated user from JWT access token.

    Args:
        token: JWT access token.
        db: Active SQLAlchemy session.

    Returns:
        the authenticated user.
    """
    try:
        decoded_token = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.exceptions.PyJWTError as e:
        raise HTTPException(status_code=401, detail=str(e))

    username = decoded_token.get("sub")
    if username is None:
        raise HTTPException(status_code=401, detail="Unauthorized")

    token_type = decoded_token.get("type")
    if token_type is None:
        raise HTTPException(status_code=401, detail="Unauthorized")

    user = get_user_by_username(db, username)

    if user is None:
        raise HTTPException(status_code=401, detail="Unauthorized")

    if token_type == "access":
        return user
    else:
        raise HTTPException(status_code=401, detail="Unauthorized")

'''def get_api_key(api_key: str | None = Depends(api_key_header), db: Session = Depends(get_db)):
    if not api_key:
        raise HTTPException(status_code=401)

    token_hash = hash_token(api_key)
    db_api_key = get_api_key_by_hash(db, token_hash)

    if db_api_key is None: raise HTTPException(status_code=401, detail="Invalid or expired API key")
    elif db_api_key.revoked: raise HTTPException(status_code=401, detail="Invalid or expired API key")
    elif db_api_key.expires_at:
        if db_api_key.expires_at < datetime.now(UTC):
            raise HTTPException(status_code=401, detail="Invalid or expired API key")

    return db_api_key'''

def hash_token(key:str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()