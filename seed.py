import asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from api.models.article import Article
from api.models.user import User
from api.services.auth import hash_password

DB_URL = "postgresql+asyncpg://postgres:admin@db:5432/users_auth"

engine = create_async_engine(DB_URL, echo=True)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_user_by_username(session, username: str) -> User | None:
    res = await session.execute(select(User).where(User.username == username))
    return res.scalar_one_or_none()


async def ensure_user(
    session,
    *,
    username: str,
    first_name: str,
    last_name: str,
    password: str,
    role: str,
) -> User:
    user = await get_user_by_username(session, username)
    if user:
        return user

    user = User(
        username=username,
        first_name=first_name,
        last_name=last_name,
        password=hash_password(password),
        is_active=True,
        role=role,
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def ensure_article(
    session,
    *,
    user_id,
    title: str,
    text: str,
) -> Article:
    res = await session.execute(
        select(Article).where(Article.user_id == user_id, Article.title == title)
    )
    article = res.scalar_one_or_none()
    if article:
        return article

    article = Article(user_id=user_id, title=title, text=text)
    session.add(article)
    await session.commit()
    await session.refresh(article)
    return article


async def seed():
    async with SessionLocal() as session:
        admin = await ensure_user(
            session,
            username="admin",
            first_name="Super",
            last_name="Admin",
            password="admin",
            role="admin",
        )
        moderator = await ensure_user(
            session,
            username="moderator",
            first_name="Mod",
            last_name="User",
            password="moderator",
            role="moderator",
        )
        user = await ensure_user(
            session,
            username="user",
            first_name="Regular",
            last_name="User",
            password="user",
            role="user",
        )

        await ensure_article(
            session,
            user_id=user.id,
            title="Первая статья",
            text="Это первая статья",
        )
        await ensure_article(
            session,
            user_id=moderator.id,
            title="Статья модератора",
            text="Статья модератора.",
        )


if __name__ == "__main__":
    asyncio.run(seed())
