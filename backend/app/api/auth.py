from datetime import datetime, UTC, timedelta
from sqlalchemy.orm import Session
from app.schemas.auth import Registration, UserResponse, Login, TokenResponse
from app.db.session import get_db
from app.db.crud import create_user, get_user_by_username, get_user_by_email, save_refresh_token, get_refresh_token, revoke_refresh_token
from fastapi import HTTPException, Depends, APIRouter, status
from app.services.auth import pwd_context, create_access_token, create_refresh_token, get_current_user, oauth2_scheme, \
    SECRET_KEY, ALGORITHM, hash_token
from app.api import constant as con

router = APIRouter()

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_200_OK)
def register_user(registration: Registration, db: Session = Depends(get_db)):
    """Registers a new user account.

    Checks for duplicate usernames and email addresses before
    creating and storing a new user.

    Args:
        registration: User registration payload.
        db: Active SQLAlchemy session.

    Returns:
        The new created user.
    """
    user = get_user_by_username(db, registration.username)
    email = get_user_by_email(db, registration.email)
    if user:
        raise HTTPException(status_code=400, detail="Username already registered")
    if email:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed_password = pwd_context.hash(registration.password)
    created_user = create_user(db, registration, hashed_password)
    return created_user

@router.post("/login", response_model=TokenResponse, status_code=status.HTTP_200_OK)
def login_user(login: Login, db: Session = Depends(get_db)):
    """Authenticates a user and return both a JWT access and refresh token.

    Args:
        login: User login credentials.
        db: Active SQLAlchemy session.

    Returns:
        JWT access and refresh token.
        token type for authenticated users.
    """
    user = get_user_by_username(db, login.username)
    if not user:
        raise HTTPException(status_code=401, detail="Incorrect Username or Password")

    if not pwd_context.verify(login.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect Username or Password")

    access_token = create_access_token(user.username)
    refresh_token_str = create_refresh_token()
    token_hash = hash_token(refresh_token_str)
    save_refresh_token(db=db, user_id=user.id, token_hash=token_hash)
    return {"access_token": access_token, "token_type": "bearer", "refresh_token": refresh_token_str}

@router.get("/current-user", response_model=UserResponse, status_code=status.HTTP_200_OK)
def get_me(current_user = Depends(get_current_user)):
    return current_user

@router.post("/refresh", response_model=TokenResponse, status_code=status.HTTP_200_OK)
def refresh(refresh_token:str=Depends(oauth2_scheme), db: Session = Depends(get_db)):
    token_hash = hash_token(refresh_token)
    db_refresh_token = get_refresh_token(db=db, token_hash=token_hash)
    if not db_refresh_token: raise HTTPException(status_code=401, detail=con.ERROR_NO_TOKEN_MATCH)

    if db_refresh_token.revoked: raise HTTPException(status_code=401, detail="Unauthorized")
    elif db_refresh_token.expires_at<datetime.now(UTC): raise HTTPException(status_code=401, detail="Unauthorized")

    user = db_refresh_token.user
    if user is None:
        raise HTTPException(status_code=401, detail="Unauthorized")

    access_token = create_access_token(user.username)
    revoke_refresh_token(db=db, refresh_token=db_refresh_token)
    refresh_token_str = create_refresh_token()
    token_hash = hash_token(refresh_token_str)
    save_refresh_token(db=db, user_id=user.id, token_hash=token_hash)

    return {"access_token": access_token, "refresh_token": refresh_token_str, "token_type": "bearer"}

@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(refresh_token:str=Depends(oauth2_scheme), db: Session = Depends(get_db)):
    token_hash = hash_token(refresh_token)
    db_refresh_token = get_refresh_token(db=db, token_hash=token_hash)
    if not db_refresh_token: raise HTTPException(status_code=401, detail=con.ERROR_NO_TOKEN_MATCH)

    if not db_refresh_token.revoked: revoke_refresh_token(db=db, refresh_token=db_refresh_token)