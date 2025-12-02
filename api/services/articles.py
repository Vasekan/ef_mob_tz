from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.models.article import Article
from api.schemas.article import ArticleCreate, ArticleUpdate


async def create_article(
    session: AsyncSession,
    user_id: UUID,
    data: ArticleCreate,
) -> Article:
    article = Article(user_id=user_id, title=data.title, text=data.text)
    session.add(article)
    await session.commit()
    await session.refresh(article)
    return article


async def get_article(
    session: AsyncSession,
    article_id: UUID,
) -> Article | None:
    return await session.get(Article, article_id)


async def list_articles(
    session: AsyncSession,
) -> list[Article]:
    result = await session.execute(select(Article))
    return list(result.scalars().all())


async def update_article(
    session: AsyncSession,
    article: Article,
    data: ArticleUpdate,
) -> Article:
    if data.title is not None:
        article.title = data.title
    if data.text is not None:
        article.text = data.text

    await session.commit()
    await session.refresh(article)
    return article


async def delete_article(
    session: AsyncSession,
    article: Article,
) -> None:
    await session.delete(article)
    await session.commit()