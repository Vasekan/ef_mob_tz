from uuid import UUID

from fastapi import Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from db import get_session
from api.models.article import Article
from api.models.user import User, UserRole
from api.services.auth import get_current_user


def require_admin(current_user: User = Depends(get_current_user)) -> True:
    if current_user.role != UserRole.admin:
        raise HTTPException(403, "Forbidden")
    return True


async def require_article_editor(
    article_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> Article:
    article = await session.get(Article, article_id)
    if not article:
        raise HTTPException(404, "Article not found")

    if current_user.role in (UserRole.admin, UserRole.moderator):
        return article

    if article.user_id != current_user.id:
        raise HTTPException(403, "Not allowed")

    return article


async def require_article_deleter(
    article_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> Article:
    article = await session.get(Article, article_id)
    if not article:
        raise HTTPException(404, "Article not found")

    if current_user.role == UserRole.admin:
        return article

    if article.user_id != current_user.id:
        raise HTTPException(403, "Not allowed")

    return article