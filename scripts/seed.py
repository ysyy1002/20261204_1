"""더미 데이터 입력: 유저 5, 게시물 40, 댓글 50.

실행: python -m scripts.seed
"""
import random

from sqlalchemy import func, select

from app import models
from app.database import Base, SessionLocal, engine

random.seed(42)

USERS = 5
POSTS = 40
COMMENTS = 50

NAMES = ["김민준", "이서연", "박지호", "최수아", "정도윤"]
TOPICS = ["맛집", "여행", "개발", "운동", "영화", "음악", "독서", "게임"]
TITLES = [
    "{t} 추천해주세요",
    "오늘 {t} 다녀왔어요",
    "{t} 처음 시작하는 분들께",
    "{t} 관련 질문 있습니다",
    "요즘 {t}에 빠졌어요",
]
COMMENT_TEXTS = [
    "좋은 글 감사합니다!",
    "저도 같은 생각이에요.",
    "도움이 많이 됐어요.",
    "혹시 더 자세히 알려주실 수 있나요?",
    "공감합니다 ㅎㅎ",
    "다음 글도 기대할게요.",
]


def main() -> None:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        offset = db.scalar(select(func.count()).select_from(models.User)) or 0

        users = [
            models.User(email=f"dummy{offset + i + 1}@example.com", username=f"{NAMES[i]}{offset + i + 1}")
            for i in range(USERS)
        ]
        db.add_all(users)
        db.flush()

        posts = []
        for i in range(POSTS):
            topic = random.choice(TOPICS)
            posts.append(
                models.Post(
                    title=random.choice(TITLES).format(t=topic),
                    content=f"{topic}에 대한 더미 게시물 본문입니다. (#{i + 1})\n" * 3,
                    author_id=random.choice(users).id,
                )
            )
        db.add_all(posts)
        db.flush()

        db.add_all(
            models.Comment(
                content=random.choice(COMMENT_TEXTS),
                post_id=random.choice(posts).id,
                author_id=random.choice(users).id,
            )
            for _ in range(COMMENTS)
        )
        db.commit()

        for model in (models.User, models.Post, models.Comment):
            n = db.scalar(select(func.count()).select_from(model))
            print(f"{model.__tablename__}: {n}")


if __name__ == "__main__":
    main()
