from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db import get_session
from api.models.article import Article
from api.schemas.article import ArticleCreate, ArticleRead, ArticleUpdate
from api.services.auth import get_current_user
from dependencies import require_article_editor, require_article_deleter

router = APIRouter(prefix="/articles")


@router.post("", response_model=ArticleRead)
async def create_article(
    data: ArticleCreate,
    session: AsyncSession = Depends(get_session),
    current_user=Depends(get_current_user),
):
    """Создаёт новую статью."""
    article = Article(user_id=current_user.id, title=data.title, text=data.text)
    session.add(article)
    await session.commit()
    await session.refresh(article)
    return article


@router.get("", response_model=list[ArticleRead])
async def list_articles(
    session: AsyncSession = Depends(get_session),
    current_user=Depends(get_current_user),
):
    """Возвращает список всех статей."""
    result = await session.execute(select(Article))
    return result.scalars().all()


@router.get("/{article_id}", response_model=ArticleRead)
async def get_article(
    article_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user=Depends(get_current_user),
):
    """Возвращает статью по ID."""
    article = await session.get(Article, article_id)
    if not article:
        raise HTTPException(404, "Article not found")
    return article


@router.patch("/{article_id}", response_model=ArticleRead)
async def update_article(
    article_id: UUID,
    data: ArticleUpdate,
    session: AsyncSession = Depends(get_session),
    article: Article = Depends(require_article_editor),
):
    """Обновляет статью частично."""
    if data.title is not None:
        article.title = data.title
    if data.text is not None:
        article.text = data.text

    await session.commit()
    await session.refresh(article)
    return article


@router.delete("/{article_id}")
async def delete_article(
    article_id: UUID,
    session: AsyncSession = Depends(get_session),
    article: Article = Depends(require_article_deleter),
):
    """Удаляет статью."""
    await session.delete(article)
    await session.commit()
    return {"status": "deleted"}
