from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ---- User ----
class UserCreate(BaseModel):
    email: str = Field(examples=["user@example.com"])
    username: str = Field(max_length=50, examples=["홍길동"])


class UserRead(ORMModel):
    id: int
    email: str
    username: str
    created_at: datetime


# ---- Post ----
class PostCreate(BaseModel):
    title: str = Field(max_length=200, examples=["첫 게시물"])
    content: str = Field(examples=["안녕하세요!"])
    author_id: int = Field(examples=[1])


class PostUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=200)
    content: str | None = None


class PostRead(ORMModel):
    id: int
    title: str
    content: str
    author_id: int
    created_at: datetime
    updated_at: datetime


# ---- Comment ----
class CommentCreate(BaseModel):
    content: str = Field(examples=["좋은 글이네요"])
    author_id: int = Field(examples=[1])


class CommentRead(ORMModel):
    id: int
    content: str
    post_id: int
    author_id: int
    created_at: datetime
