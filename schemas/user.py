from pydantic import BaseModel, EmailStr
from helper.enums import UserRole


class UserCreate(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    password: str
    age: int | None = None
    role: UserRole = UserRole.customer


class UserResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: EmailStr
    age: int | None
    role: UserRole

