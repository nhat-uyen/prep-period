from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.database import lesson_crud
from app.models.worksheet import ProblemItem, Worksheet
from app.database import worksheet_crud

class LessonNotFoundError(Exception):
  pass

class InvalidWorksheetError(Exception):
  pass

def _require_lesson(db: Session, lesson_id: int):
  lesson = lesson_crud.get_lesson_by_id(db, lesson_id)
  if lesson is None:
    raise LessonNotFoundError(lesson_id)
  return lesson

def get_worksheet(db: Session, lesson_id: int) -> Worksheet | None:
  lesson = _require_lesson(db, lesson_id)
  if not lesson.worksheet:
    return None
  try: 
    return Worksheet.model_validate(lesson.worksheet)
  except ValidationError:
    return None

# this will be used for saving after user edit the lesson
def save_worksheet(db: Session, lesson_id: int, worksheet: Worksheet) -> Worksheet:
  lesson = _require_lesson(db, lesson_id)

  valid_uids = worksheet_crud.get_problem_uids(db, lesson_id)
  unknown = find_unknown_problem_uids(worksheet, valid_uids)
  if unknown:
    raise InvalidWorksheetError(f"Problems not in this lesson: {unknown}")

  worksheet_crud.set_worksheet(db, lesson, worksheet.model_dump(mode="json"))
  db.flush()
  return worksheet

def reset_worksheet(db: Session, lesson_id: int) -> None:
  lesson = _require_lesson(db, lesson_id)
  worksheet_crud.set_worksheet(db, lesson, None)


def find_unknown_problem_uids(worksheet: Worksheet, valid_uids: set[str]) -> list[str]:
  if worksheet.layout is None:
    return []
  return [
    item.problem_uid for item in worksheet.layout.items
    if isinstance(item, ProblemItem) and item.problem_uid not in valid_uids
  ]