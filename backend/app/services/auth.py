from datetime import datetime, UTC, timedelta
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.crud import get_user_by_username
from passlib.context import CryptContext
from fastapi import HTTPException, Depends
import jwt, os
from fastapi.security import OAuth2PasswordBearer

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def create_refresh_token(username: str):
    """Create a JWT refresh token for a user.

        Args:
            username: Username to encode into the JWT.

        Returns:
            Encoded JWT refresh token.
        """
    payload = {"sub": username, "type": "refresh", "exp": datetime.now(UTC) + timedelta(days=30)}
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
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