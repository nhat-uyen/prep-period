from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database.models import Lesson


def get_problem_uids(db: Session, lesson_id: int) -> set[str]:
    rows =text("""
    SELECT problems.uid
    FROM problems
    INNER JOIN problem_set ON problems.problem_set_id = problem_set.id
    INNER JOIN lessons ON problem_set.lesson_id = lessons.id
    WHERE problem_set.lesson_id = :lesson_id;
    """)
    return set(db.execute(rows,{"lesson_id" : lesson_id}).scalars().all())


def set_worksheet(db: Session, lesson: Lesson, data: dict | None) -> None:
    lesson.worksheet = data
    db.commit()