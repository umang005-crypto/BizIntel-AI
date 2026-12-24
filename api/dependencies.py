"""FastAPI authentication and database dependencies."""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from api.security import decode_access_token_claims
from database.user_models import SessionLocal, User


bearer_scheme = HTTPBearer(auto_error=False)


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:

    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired access token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise credentials_error

    token = credentials.credentials

    try:
        claims = decode_access_token_claims(token)
    except ValueError:
        raise credentials_error

    user = db.get(User, claims["user_id"])

    if (
        not user
        or not user.is_active
        or int(user.token_version or 0) != claims["token_version"]
    ):
        raise credentials_error

    return user