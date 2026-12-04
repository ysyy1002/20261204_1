from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app import models  # noqa: F401  (모델 등록)
from app.database import Base, engine, get_db
from app.routers import comments, posts, users

tags_metadata = [
    {"name": "health", "description": "서버/DB 상태 확인"},
    {"name": "users", "description": "사용자"},
    {"name": "posts", "description": "게시물"},
    {"name": "comments", "description": "댓글"},
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 개발 편의용: 테이블이 없으면 생성. 운영에서는 Alembic 마이그레이션으로 대체.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Community API",
    description="FastAPI + PostgreSQL(SQLAlchemy) 커뮤니티 예시",
    version="0.1.0",
    openapi_tags=tags_metadata,
    lifespan=lifespan,
)

app.include_router(users.router)
app.include_router(posts.router)
app.include_router(comments.router)


@app.get("/health/db", tags=["health"], summary="DB 연결 확인")
def health_db(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"db": "ok"}
