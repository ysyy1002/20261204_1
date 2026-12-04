from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db

router = APIRouter(prefix="/users", tags=["users"])


@router.post("", response_model=schemas.UserRead, status_code=201, summary="사용자 생성")
def create_user(data: schemas.UserCreate, db: Session = Depends(get_db)):
    user = models.User(**data.model_dump())
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "이미 존재하는 이메일 또는 사용자명입니다")
    db.refresh(user)
    return user


@router.get("", response_model=list[schemas.UserRead], summary="사용자 목록")
def list_users(skip: int = 0, limit: int = 20, db: Session = Depends(get_db)):
    stmt = select(models.User).order_by(models.User.id).offset(skip).limit(limit)
    return db.scalars(stmt).all()


@router.get("/{user_id}", response_model=schemas.UserRead, summary="사용자 조회")
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.get(models.User, user_id)
    if not user:
        raise HTTPException(404, "사용자를 찾을 수 없습니다")
    return user


@router.delete("/{user_id}", status_code=204, summary="사용자 삭제 (게시물/댓글도 함께 삭제)")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    user = db.get(models.User, user_id)
    if not user:
        raise HTTPException(404, "사용자를 찾을 수 없습니다")
    db.delete(user)
    db.commit()
