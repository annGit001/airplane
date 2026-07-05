from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from conf import db_session
from models.user import User
from schemas.user import UserCreate, UserResponse
from auth.auth import hash_password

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
