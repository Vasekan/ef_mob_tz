from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db import get_session
from api.models.user import User, UserRole
from api.schemas.user import AdminUserUpdate, UserRead
from dependencies import require_admin

router = APIRouter(prefix="/admin")


@router.get("/users", response_model=list[UserRead])
async def list_users(
    session: AsyncSession = Depends(get_session),
    is_admin: bool = Depends(require_admin),
):
    """Возвращает список всех пользователей в системе."""
    result = await session.execute(select(User))
    return result.scalars().all()


@router.patch("/users/{user_id}", response_model=UserRead)
async def update_user(
    user_id: UUID,
    data: AdminUserUpdate,
    session: AsyncSession = Depends(get_session),
    is_admin: bool = Depends(require_admin),
):
    """Обновляет пользователя по id (кроме admin)."""
    user = await session.get(User, user_id)
    if not user:
        raise HTTPException(404, "User not found")

    if user.role == UserRole.admin or user.username == "admin":
        raise HTTPException(403, "Admin cannot be modified")

    if data.username is not None and data.username != user.username:
        stmt = await session.execute(select(User).where(User.username == data.username))
        if stmt.scalar_one_or_none():
            raise HTTPException(400, "User already exists")
        user.username = data.username

    if data.first_name is not None:
        user.first_name = data.first_name
    if data.last_name is not None:
        user.last_name = data.last_name
    if data.is_active is not None:
        user.is_active = data.is_active
    if data.role is not None:
        user.role = data.role

    await session.commit()
    await session.refresh(user)
    return user


@router.delete("/users/{user_id}")
async def disable_user(
    user_id: UUID,
    session: AsyncSession = Depends(get_session),
    is_admin: bool = Depends(require_admin),
):
    """Выполняет удаление пользователя (is_active = False)."""
    user = await session.get(User, user_id)
    if not user:
        raise HTTPException(404, "User not found")

    if user.role == UserRole.admin or user.username == "admin":
        raise HTTPException(403, "Admin cannot be disabled")

    user.is_active = False
    await session.commit()
    return {"status": "disabled"}
