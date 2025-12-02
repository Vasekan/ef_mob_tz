from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db import get_session
from api.models.user import User, UserRole
from api.schemas.user import Token, UserCreate, UserMeUpdate, UserRead
from api.services.auth import create_access_token, get_current_user, hash_password, verify_password

router = APIRouter(prefix="/auth")


@router.post("/register", response_model=UserRead)
async def register(
    user: UserCreate,
    session: AsyncSession = Depends(get_session),
):
    """Регистрирует нового пользователя."""
    stmt = await session.execute(select(User).where(User.username == user.username))
    if stmt.scalar_one_or_none():
        raise HTTPException(400, "User already exists")

    new_user = User(
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name,
        password=hash_password(user.password),
        role=UserRole.user,
        is_active=True,
    )
    session.add(new_user)
    await session.commit()
    await session.refresh(new_user)
    return new_user


@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: AsyncSession = Depends(get_session),
):
    """Логинит пользователя"""
    result = await session.execute(select(User).where(User.username == form_data.username))
    db_user = result.scalar_one_or_none()

    if not db_user:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    if not db_user.is_active:
        raise HTTPException(status_code=403, detail="User is deactivated")

    if not verify_password(form_data.password, db_user.password):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    access_token = create_access_token(data={"sub": db_user.username})
    return Token(access_token=access_token, token_type="bearer")


@router.get("/me", response_model=UserRead)
async def get_me(current_user: User = Depends(get_current_user)):
    """Возвращает текущего пользователя."""
    return current_user


@router.patch("/me", response_model=UserRead)
async def update_me(
    data: UserMeUpdate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Обновляет данные текущего пользователя."""
    if data.username is not None and data.username != current_user.username:
        stmt = await session.execute(select(User).where(User.username == data.username))
        if stmt.scalar_one_or_none():
            raise HTTPException(400, "User already exists")
        current_user.username = data.username

    if data.first_name is not None:
        current_user.first_name = data.first_name
    if data.last_name is not None:
        current_user.last_name = data.last_name

    await session.commit()
    await session.refresh(current_user)
    return current_user


@router.delete("/me")
async def delete_me(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """Удаляет текущего пользователя (is_active = False)."""
    if current_user.role == UserRole.admin or current_user.username == "admin":
        raise HTTPException(status_code=403, detail="Admin cannot delete themselves")

    current_user.is_active = False
    await session.commit()
    return {"detail": "Account deactivated"}
