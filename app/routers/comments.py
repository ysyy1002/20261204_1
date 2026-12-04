from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import models
from app.database import get_db

router = APIRouter(prefix="/comments", tags=["comments"])


@router.delete("/{comment_id}", status_code=204, summary="댓글 삭제")
def delete_comment(comment_id: int, db: Session = Depends(get_db)):
    comment = db.get(models.Comment, comment_id)
    if not comment:
        raise HTTPException(404, "댓글을 찾을 수 없습니다")
    db.delete(comment)
    db.commit()
