from datetime import datetime, UTC, timedelta
from fastapi import FastAPI
from app.constant import constant as con
from app.core import logger
from app.api.flags_n_rules import router as flags_router
from app.api.evaluate import router as evaluate_router
from sqlalchemy.orm import Session
from app.schemas.auth import Registration, UserResponse, Login
from app.db.session import get_db
from app.db.crud import create_user, get_user_by_username, get_user_by_email
from fastapi import Depends
from passlib.context import CryptContext
from fastapi import HTTPException
import jwt, logging, os
from jwt import exceptions
from fastapi.security import OAuth2PasswordBearer

app=FastAPI()
log_handler=logger.LogHandler()
logger=logging.getLogger(__name__)

@app.get(con.HEALTH_ROUTE)
def health():
    return {con.KEY_STATUS: con.KEY_OK}

app.include_router(flags_router)
app.include_router(evaluate_router)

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

@app.post("/register", response_model=UserResponse)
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


@app.post("/login")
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
    refresh_token = create_refresh_token(user.username)
    return {"access_token": access_token, "token_type": "bearer", "refresh_token": refresh_token}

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

@app.get("/current-user", response_model=UserResponse)
def get_me(current_user = Depends(get_current_user)):
    return current_user

@app.post("/refresh")
def refresh(refresh_token=Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        decoded_token = jwt.decode(refresh_token, SECRET_KEY, algorithms=[ALGORITHM])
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

    if token_type == "refresh":
        access_token = create_access_token(user.username)
        return {"access_token": access_token, "token_type": "bearer"}
    else:
        raise HTTPException(status_code=401, detail="Unauthorized")


