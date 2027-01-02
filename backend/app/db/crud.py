from sqlalchemy.orm import Session, selectinload
from app.db.models import FeatureFlag, RefreshToken, ApiKey
from app.schemas.flags_n_rules import FlagCreate, FlagUpdate
from sqlalchemy import select
from app.db.models import User
from datetime import datetime
import constant as con

def create_flag(db: Session, flag_data:FlagCreate):
    """Insert a new feature flag.

    Args:
        db: Active SQLAlchemy session.
        flag_data: Validated payload describing the flag to create. Its
            ``target_users`` value is normalised to a ``list`` before storage.

    Returns:
        The persisted ``FeatureFlag`` ORM instance, refreshed from the database
        so that server-generated values (e.g. ``id``) are populated.
    """

    db_flag=FeatureFlag(flag_key=flag_data.flag_key,
                        enabled=flag_data.enabled)
    db.add(db_flag)
    db.commit()
    db.refresh(db_flag)
    return db_flag

def normalise_target_users(target_users)-> list | None:
    """Normalise a ``target_users`` value into a JSON-serialisable list.

        Converts any non-``None`` iterable (set, tuple, generator, ...) into a
        ``list`` so the value can be stored in a JSON/text column.

        Args:
            target_users: An iterable of user identifiers, or ``None``.

        Returns:
            A ``list`` of user identifiers, or ``None`` if the input was ``None``.
        """
    result = (
        list(target_users)
        if target_users is not None
        else None
    )
    return result

def get_flags(db: Session, skip: int = 0, limit: int = 100)->list[FeatureFlag]:
    """Return a page of feature flags.

    Args:
        db: Active SQLAlchemy session.
        skip: Number of rows to offset (pagination start). Defaults to 0.
        limit: Maximum number of rows to return. Defaults to 100.

    Returns:
        A list of ``FeatureFlag`` instances (empty list if none match).
    """
    stmt = select(FeatureFlag).offset(skip).limit(limit) # build query object in Py memory.
    return list(db.scalars(stmt).all()) # it executes the Python query, and unpacks the objects from [(<FeatureFlag 1>,), (<FeatureFlag 2>,)]
                                        # to [<FeatureFlag 1>, <FeatureFlag 2>]

def get_flag_by_key(db: Session, flag_key:str, user_id:int):
    """Fetch a single feature flag by its unique key.

    Args:
        db: Active SQLAlchemy session.
        flag_key: The flag's unique identifier.
        user_id: FK to query Feature Flag as flag_key has unique constraint.

    Returns:
        The matching ``FeatureFlag``, or ``None`` if no such flag exists.
    """
    stmt=select(FeatureFlag).where(FeatureFlag.flag_key==flag_key, FeatureFlag.user_id==user_id).options(selectinload(FeatureFlag.rules))
    return db.scalar(stmt)

def delete_flag(db: Session, flag_key:str):
    """Delete a feature flag by key.

    Args:
        db: Active SQLAlchemy session.
        flag_key: The flag's unique identifier.

    Returns:
        The deleted ``FeatureFlag`` instance, or ``None`` if no flag with that
        key existed (in which case nothing is committed).
    """
    db_flag=get_flag_by_key(db, flag_key)
    if not db_flag: return None

    db.delete(db_flag)
    db.commit()
    return db_flag

def update_flag(db: Session, flag_key:str, update_data:FlagUpdate)->FeatureFlag|None:
    """Apply an update payload to an existing feature flag.

    Every field present on ``update_data`` is written onto the ORM instance;
    ``target_users`` is coerced to a list when it is not ``None``.

    Args:
        db: Active SQLAlchemy session.
        flag_key: The flag's unique identifier.
        update_data: Validated update payload. Note that dumping uses
            ``exclude_unset=False``, so *all* declared fields are written —
            including fields the client did not send.

    Returns:
        The refreshed ``FeatureFlag`` instance, or ``None`` if no flag with
        that key existed (in which case nothing is committed).
    """
    db_flag=get_flag_by_key(db, flag_key)
    if not db_flag: return None

    updates=update_data.model_dump(exclude_unset=False)

    for field, value in updates.items():
        if field == con.TARGET_USERS_KEY and value is not None:
            value = list(value)
        setattr(db_flag, field, value)

    db.commit()
    db.refresh(db_flag)
    return db_flag

def create_user(db: Session, registration, hashed_password):
    """Creates a new user account.

    Args:
        db: Active SQLAlchemy session.
        registration: Registration payload containing username, email, and password.
        hashed_password: Securely hashed password.

    Returns:
        The persisted User instance.
    """
    username = registration.username
    email = registration.email

    db_user = User(username=username, email=email, hashed_password=hashed_password)

    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def save_refresh_token(db: Session, user_id: int, token_hash: str):
    """Saves existing refresh token.

    Args:
        db: Active SQLAlchemy session.
        user_id: Foreign key that refresh token attaches to.
        token_hash: Refresh token in SHA256 hashed and hex digested form.

    Returns:
        The persisted User instance.
    """
    db_token = RefreshToken(user_id=user_id, token_hash=token_hash)

    db.add(db_token)
    db.commit()
    db.refresh(db_token)
    return db_token

def get_refresh_token(db: Session, token_hash) -> RefreshToken | None:
    """Finds and returns token on match.

    Args:
        db: Active SQLAlchemy session.
        token_hash: Refresh token in SHA256 hashed and hex digested form.

    Returns:
        The matching RefreshToken instance, or None if not found.
    """
    stmt = select(RefreshToken).where(RefreshToken.token_hash == token_hash)
    return db.scalar(stmt)

def revoke_refresh_token(db: Session, refresh_token: RefreshToken) -> None:
    """Revokes refresh token to True.

    Returns:
        None."""
    refresh_token.revoked = True
    db.commit()

def get_user_by_username(db: Session, username: str) -> User | None:
    """Finds and returns a user by username.

    Args:
        db: Active SQLAlchemy session.
        username: Username being searched for.

    Returns:
        The matching User instance, or None if not found.
    """
    stmt = select(User).where(User.username == username)
    return db.scalar(stmt)

def get_user_by_email(db: Session, email: str):
    """Finds and returns a user by email address.

    Args:
        db: Active SQLAlchemy session.
        email: Email address being searched for.

    Returns:
        The matching User, or None if match not found.
    """
    stmt = select(User).where(User.email == email)
    return db.scalar(stmt)

def store_api_key(db: Session, user_id: int, token_hash: str, prefix: str, name: str | None = None, expires_at: datetime | None = None, ) -> ApiKey:
    """Stores given API Key hash in DB.

    Returns:
        ApiKey ORM model that does not contain explicit key.
    """
    db_api_key = ApiKey(
        user_id=user_id,
        token_hash=token_hash,
        prefix=prefix,
        name=name,
        expires_at=expires_at,
    )

    db.add(db_api_key)
    db.commit()
    db.refresh(db_api_key)
    return db_api_key

def get_api_key_by_hash(db: Session, token_hash: str) -> ApiKey | None:
    """Queries ApiKey table.

    Returns:
        ApiKey ORM model or None."""
    return db.query(ApiKey).filter(ApiKey.token_hash == token_hash).first()

def get_api_keys_by_user(db: Session, user_id) -> list[ApiKey]:
    """Queries ApiKey table by user_id.

    Returns:
        All ApiKey ORMs ordered by newest created_at to oldest created_at."""
    return db.query(ApiKey).filter(ApiKey.user_id == user_id).order_by(ApiKey.created_at.desc()).all()

def revoke_api_key(db: Session, user_id: int, api_key_id: int) -> ApiKey | None:
    """Queries ApiKey table by user_id and api_key_id and turns revoked to True.

    Returns:
        ApiKey ORM model or None."""
    db_api_key = db.query(ApiKey).filter(ApiKey.user_id == user_id, ApiKey.id == api_key_id).first()
    if not db_api_key: return None

    if db_api_key.revoked is False:
        db_api_key.revoked = True
        db.commit()
    return db_api_key
