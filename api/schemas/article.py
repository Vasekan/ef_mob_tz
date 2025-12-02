import uuid
from pydantic import BaseModel, Field, ConfigDict


class ArticleCreate(BaseModel):
    title: str = Field(..., max_length=200)
    text: str


class ArticleUpdate(BaseModel):
    title: str | None = None
    text: str | None = None


class ArticleRead(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    title: str
    text: str

    model_config = ConfigDict(from_attributes=True)
