from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db

router = APIRouter(prefix="/posts", tags=["posts"])


def _get_post_or_404(db: Session, post_id: int) -> models.Post:
    post = db.get(models.Post, post_id)
    if not post:
        raise HTTPException(404, "게시물을 찾을 수 없습니다")
    return post


@router.post("", response_model=schemas.PostRead, status_code=201, summary="게시물 작성")
def create_post(data: schemas.PostCreate, db: Session = Depends(get_db)):
    if not db.get(models.User, data.author_id):
        raise HTTPException(404, "작성자를 찾을 수 없습니다")
    post = models.Post(**data.model_dump())
    db.add(post)
    db.commit()
    db.refresh(post)
    return post


@router.get("", response_model=list[schemas.PostRead], summary="게시물 목록 (최신순)")
def list_posts(skip: int = 0, limit: int = 20, db: Session = Depends(get_db)):
    stmt = select(models.Post).order_by(models.Post.id.desc()).offset(skip).limit(limit)
    return db.scalars(stmt).all()


@router.get("/{post_id}", response_model=schemas.PostRead, summary="게시물 조회")
def get_post(post_id: int, db: Session = Depends(get_db)):
    return _get_post_or_404(db, post_id)


@router.patch("/{post_id}", response_model=schemas.PostRead, summary="게시물 수정")
def update_post(post_id: int, data: schemas.PostUpdate, db: Session = Depends(get_db)):
    post = _get_post_or_404(db, post_id)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(post, key, value)
    db.commit()
    db.refresh(post)
    return post


@router.delete("/{post_id}", status_code=204, summary="게시물 삭제 (댓글도 함께 삭제)")
def delete_post(post_id: int, db: Session = Depends(get_db)):
    db.delete(_get_post_or_404(db, post_id))
    db.commit()


# ---- 댓글 (게시물 하위 리소스) ----
@router.post(
    "/{post_id}/comments",
    response_model=schemas.CommentRead,
    status_code=201,
    tags=["comments"],
    summary="댓글 작성",
)
def create_comment(post_id: int, data: schemas.CommentCreate, db: Session = Depends(get_db)):
    _get_post_or_404(db, post_id)
    if not db.get(models.User, data.author_id):
        raise HTTPException(404, "작성자를 찾을 수 없습니다")
    comment = models.Comment(post_id=post_id, **data.model_dump())
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


@router.get(
    "/{post_id}/comments",
    response_model=list[schemas.CommentRead],
    tags=["comments"],
    summary="댓글 목록",
)
def list_comments(post_id: int, skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    _get_post_or_404(db, post_id)
    stmt = (
        select(models.Comment)
        .where(models.Comment.post_id == post_id)
        .order_by(models.Comment.id)
        .offset(skip)
        .limit(limit)
    )
    return db.scalars(stmt).all()
