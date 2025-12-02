from uuid import UUID
from pydantic import BaseModel, Field, ConfigDict

from api.models.user import UserRole


class UserRead(BaseModel):
    id: UUID
    username: str
    first_name: str | None
    last_name: str | None
    is_active: bool
    role: UserRole

    model_config = ConfigDict(from_attributes=True)


class UserCreate(BaseModel):
    username: str
    password: str
    first_name: str
    last_name: str
    is_active: bool = Field(default=True)


class UserMeUpdate(BaseModel):
    username: str | None = None
    first_name: str | None = None
    last_name: str | None = None


class AdminUserUpdate(BaseModel):
    username: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    is_active: bool | None = None
    role: UserRole | None = None


class UserCollection(BaseModel):
    data: list[UserRead]


class Token(BaseModel):
    access_token: str
    token_type: str
