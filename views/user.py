from datetime import datetime, UTC

from fastapi import APIRouter, Depends, HTTPException, status,Body
from fastapi.security import OAuth2PasswordRequestForm
from pyexpat.errors import messages
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from conf import db_session
from dependencies import get_current_user,require_roles
from helper.enums import UserRole
from models.revoked_token import RevokedToken
from models.user import User
from schemas.user import UserCreate, UserResponse, RefreshTokenRequest
from auth.auth import hash_password, verify_password, generate_tokens, verify_refresh_token, create_access_token,decode_jwt

router = APIRouter(prefix="/api/v1/users", tags=["users"])

@router.post("/register", response_model=UserResponse, status_code= status.HTTP_201_CREATED)
async def create_user(payload: UserCreate, db: AsyncSession = Depends(db_session)):
    stmt = select(User).where(User.email == payload.email)
    existing_user = await db.scalar(stmt)

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already exists.",
        )
    data = payload.model_dump(exclude={"password"})
    user = User(**data, password_hash=hash_password(payload.password).decode())
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user

@router.post("/login")
async def login(
        form_data: OAuth2PasswordRequestForm = Depends(),
        session: AsyncSession = Depends(db_session)
):
    stmt = select(User).where(User.email == form_data.username)
    user = await session.scalar(stmt)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    if not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return generate_tokens(user)


@router.get("/profile", response_model=UserResponse)
async def profile(
    current_user: User = Depends(get_current_user)
):
    return current_user

@router.post("/refresh")
async def refresh_token(
    body: RefreshTokenRequest,
    db: AsyncSession = Depends(db_session)
):
    try:
        payload = verify_refresh_token(body.refresh_token)

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    stmt = select(RevokedToken).where(
        RevokedToken.token == body.refresh_token
    )

    revoked_token = await db.scalar(stmt)

    if revoked_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has been revoked"
        )

    user_id = payload.get("sub")

    stmt = select(User).where(User.id == int(user_id))
    user = await db.scalar(stmt)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )

    return {
        "access_token": create_access_token(user),
        "token_type": "bearer"
    }



@router.post("/logout")
async def logout(
    body: RefreshTokenRequest,
    db: AsyncSession = Depends(db_session)
):
    try:
        payload = verify_refresh_token(body.refresh_token)

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    revoked = RevokedToken(
        token=body.refresh_token,
        expires_at=datetime.fromtimestamp(
            payload["exp"],
            UTC
        )
    )

    db.add(revoked)
    await db.commit()

    return {
        "message": "Successfully logged out."
    }


# nor
@router.get("/admin-test")
async def admin_test(
    user: User = Depends(
        require_roles(UserRole.superadmin)
    )
):
    return {
        "message": "Welcome admin",
        "user": user.email
    }