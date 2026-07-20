import bcrypt
import jwt

from conf import settings
from models.user import User
from datetime import datetime, timedelta, UTC
from fastapi import status, HTTPException

def hash_password(password: str):
    return bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    )


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(
        password.encode("utf-8"),
        password_hash.encode("utf-8")
    )

def encode_jwt(payload: dict) -> str:
    return jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )

def decode_jwt(token: str) -> dict:
    return jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=[settings.ALGORITHM]
    )


def create_access_token(user: User) -> str:
    now = datetime.now(UTC)
    expires = now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {
        "sub":str(user.id),
        "email": user.email,
        "type": "access",
        "exp": expires
    }
    return encode_jwt(payload)

def create_refresh_token(user: User) -> str:
    now = datetime.now(UTC)
    expire =    now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    payload = {
        "sub": str(user.id),
        "type": "refresh",
        "exp": expire
    }

    return encode_jwt(payload)

def generate_tokens(user: User):
    return {
        "access_token": create_access_token(user),
        "refresh_token": create_refresh_token(user),
        "token_type": "bearer"
    }

def verify_refresh_token(token: str):
    try:
        payload = decode_jwt(token)
        if payload.get("type") != "refresh":
            raise Exception(
                status_code=401,
                detail="Invalid token type"
            )
        return payload

    except jwt.InvalidTokenError:
        raise HTTPException(
        status_code=401,
        detail="Invalid refresh token"
        )
