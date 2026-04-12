import hashlib
import os
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import APIRouter, HTTPException, status

from app.models.auth import LoginRequest, TokenResponse


router = APIRouter(prefix="/auth", tags=["auth"])

JWT_SECRET = os.getenv("JWT_SECRET", "change-this-secret-in-production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "60"))


def _sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


# Usuarios de ejemplo para entorno de desarrollo.
FAKE_USERS_DB = {
    "admin": {
        "username": "admin",
        "password_hash": _sha256("admin123"),
        "role": "admin",
    }
}


def _create_access_token(subject: str) -> tuple[str, int]:
    expire_delta = timedelta(minutes=JWT_EXPIRE_MINUTES)
    expires_at = datetime.now(timezone.utc) + expire_delta
    payload = {
        "sub": subject,
        "exp": expires_at,
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return token, int(expire_delta.total_seconds())


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest) -> TokenResponse:
    user = FAKE_USERS_DB.get(data.username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales invalidas",
        )

    if _sha256(data.password) != user["password_hash"]:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales invalidas",
        )

    token, expires_in = _create_access_token(subject=user["username"])
    return TokenResponse(access_token=token, expires_in=expires_in)
