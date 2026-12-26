import json
from typing import cast
from uuid import uuid4

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.database.models import (
    Activity as ActivityRecord,
    Lesson as LessonRecord,
    Problem as ProblemRecord,
    ProblemSet as ProblemSetRecord,
)
from app.database import skill_crud
from app.models.lesson import (
    ActivityCreate as LessonActivity,
    Problem as LessonProblem,
    ProblemSet as LessonProblemSet,
)
from app.services import worksheet_service

#  ActivityRecord is the database model for activities
#  LessonActivity is the pydantic model for activities within a lesson
#  lessoon_json does not contain activity data

def _add_activity(
    db: Session,
    lesson_id: int | None,
    position: int | None,
    name: str,
    section: str,
    duration_minutes: int,
    teacher_notes_prompts: list[str],
    teacher_actions: list[str] | None = None,
    teacher_prompts: list[str] | None = None,
    look_fors: list[str] | None = None,
) -> ActivityRecord:
    activity = ActivityRecord(
        lesson_id=lesson_id,
        position=position,
        section=section,
        name=name,
        duration_minutes=duration_minutes,
        teacher_actions=teacher_actions if teacher_actions is not None else [],
        teacher_prompts=teacher_prompts if teacher_prompts is not None else [],
        look_fors=look_fors if look_fors is not None else [],
        teacher_notes_prompts=teacher_notes_prompts,
    )
    db.add(activity)
    return activity

#  for adding activities independently and not linked to a lesson
# TODO: need to check the position again when getting to this function
def create_activity(
    db: Session,
    lesson_id: int | None,
    name: str,
    section: str,
    duration_minutes: int,
    teacher_notes_prompts: list[str],
    teacher_actions: list[str] | None = None,
    teacher_prompts: list[str] | None = None,
    look_fors: list[str] | None = None,
    problem_sets: list[LessonProblemSet] | None = None,
) -> ActivityRecord:
    position = _get_next_activity_position(db, lesson_id)
    activity = _add_activity(
        db=db,
        lesson_id=lesson_id,
        position=position,
        section=section,
        name=name,
        duration_minutes=duration_minutes,
        teacher_notes_prompts=teacher_notes_prompts,
        teacher_actions=teacher_actions,
        teacher_prompts=teacher_prompts,
        look_fors=look_fors,
    )
    try:
        db.flush()
        _add_problem_sets_to_activity(db, activity, problem_sets or [], 0)
        db.commit()
        return activity
    except Exception:
        db.rollback()
        raise

# Use to save lesson to the database
def create_lesson(
    db: Session,
    topic: str,
    grade: str,
    duration_minutes: int,
    lesson_json: dict,
    activities: list[LessonActivity],
    worksheet: dict,
) -> LessonRecord:
    ps_position = 0
    problem_position = 0
    try:
        lesson = LessonRecord(
            topic=topic,
            grade=grade,
            duration_minutes=duration_minutes,
            lesson_json=lesson_json,
            worksheet=worksheet,
        )
        
        db.add(lesson)
        db.flush()

        for position, activity in enumerate(activities):
            activity_record = _add_activity(
                db=db,
                lesson_id=cast(int, lesson.id),
                position=position,
                section=activity.section,
                name=activity.name,
                duration_minutes=activity.duration_minutes,
                teacher_notes_prompts=activity.teacher_notes_prompts,
                teacher_actions=activity.teacher_actions,
                teacher_prompts=activity.teacher_prompts,
                look_fors=activity.look_fors,
            )
            db.flush()
            ps_position, problem_position = _add_problem_sets_to_activity(
                db, activity_record, activity.problem_sets, ps_position, problem_position)
            
        db.commit()
        db.refresh(lesson)
        return lesson
    except Exception:
        db.rollback()
        raise

# uses only when there is a lesson_id
def _get_next_activity_position(db: Session, lesson_id: int| None) -> int:
    if lesson_id is None:
        return
    query = select(func.max(ActivityRecord.position)).where(ActivityRecord.lesson_id == lesson_id)
    max_position = db.scalar(query)
    return max_position  or 0


# use for whole lesson edit
def _reorder_activities(db: Session, lesson_id: int | None) -> None:
    if lesson_id is None:     # if not belong to a lesson, no position 
        return
    
    query = (select(ActivityRecord)
             .where(ActivityRecord.lesson_id == lesson_id)
             .order_by(ActivityRecord.position, ActivityRecord.id))
    activities = db.scalars(query).all()

    for position, activity in enumerate(activities):
        activity.position = position
    db.flush()


def _add_problem_sets_to_activity(
    db: Session,
    activity: ActivityRecord,
    problem_sets: list[LessonProblemSet],
    ps_position: int,
    problem_position: int,
) -> tuple[int, int]:
    for raw_set in problem_sets:
        problem_set = (
            raw_set
            if isinstance(raw_set, LessonProblemSet)
            else LessonProblemSet.model_validate(raw_set)
        )

        problem_set_data = problem_set.model_dump(mode="json", exclude={"problems", "position"})
        skill_names = problem_set_data.pop("skills", [])

        problem_set_record = ProblemSetRecord(
            lesson_id=activity.lesson_id,
            activity_id=activity.id,
            position=ps_position,
            skills=[],
            **problem_set_data,
        )

        db.add(problem_set_record)
        db.flush()
        
        _sync_problem_set_skills(db, problem_set_record, skill_names)
        problem_position = _add_problems_to_problem_set(db, problem_set_record, problem_set.problems, problem_position)
        ps_position += 1

    return ps_position, problem_position
        

def _add_problems_to_problem_set(db: Session, 
                                problem_set: ProblemSetRecord,
                                problems: list[LessonProblem],
                                start_position: int,) -> int:
    for index, problem in enumerate(problems, start=start_position):
        problem_data = problem.model_dump(mode="json", exclude={"position"})
        problem_data["uid"] = problem_data.get("uid") or uuid4().hex

        db.add(ProblemRecord(
            problem_set_id=problem_set.id, position = index, **problem_data))
        db.flush()
    return start_position + len(problems)


def _sync_problem_set_skills(db: Session, problem_set: ProblemSetRecord, skill_names: list[str],) -> None:
    names_by_normalized: dict[str, str] = {}
    for raw_name in skill_names:
        name = raw_name.strip()
        names_by_normalized.setdefault(name.casefold(), name)
    if not names_by_normalized:
        return []

    # Searching the database to see if there is any exact match to the input skills
    existing_skills = skill_crud.get_skills_by_names(db, list(names_by_normalized.keys()))
    # this list contains skills whose name matches exactly the ones in the input skills
    matched_skills = {skill.normalized_name: skill for skill in existing_skills}
    # contains skills that are not in the database => create an entry
    new_skills = [skill_crud.create_skill(db, s) for key, s in names_by_normalized.items()
                  if key not in matched_skills]

    ps_skills = [*existing_skills, *new_skills]
    problem_set.skill_objs = ps_skills
    # need to update the Skills column that is in JSON form
    problem_set.skills = [s.name for s in ps_skills ]
    db.flush()

# used in lesson_form_in_database in lesson_service
def get_activities_by_lesson(db: Session,lesson_id: int | None = None,in_a_lesson: bool = True,) -> list[ActivityRecord]:
    query = select(ActivityRecord)
    if not in_a_lesson:
        query = query.where(ActivityRecord.lesson_id.is_(None))
    elif lesson_id is not None:
        query = query.where(ActivityRecord.lesson_id == lesson_id)
    query = query.order_by(ActivityRecord.position)
    activities = list(db.scalars(query).all())
    return activities


def get_activity_by_id(db: Session, activity_id: int) -> ActivityRecord | None:
    return db.get(ActivityRecord, activity_id)


# activity_data does not have problem_sets
def update_activity(db: Session, activity_id: int, activity_data: dict) -> ActivityRecord | None:
    activity = get_activity_by_id(db, activity_id)
    if activity is None:
        return None

    if("lesson_id" in activity_data 
       and activity_data["lesson_id"] != activity.lesson_id
       and "position" not in activity_data):
        activity_data["position"] = _get_next_activity_position(db, activity_data["lesson_id"])

    try:
        for field, value in activity_data.items():
            setattr(activity, field, value)

        db.commit()
        db.refresh(activity)
        return activity
    except Exception:
        db.rollback()
        raise


def delete_activity(db: Session, activity_id: int) -> ActivityRecord | None:
    activity = get_activity_by_id(db, activity_id)
    if activity is None:
        return None

    lesson_id = activity.lesson_id
    try: 
      query = (update(ProblemSetRecord).where(ProblemSetRecord.activity_id == activity_id)
               .values(lesson_id= None, activity_id=None))
      db.execute(query)
      db.delete(activity)
      db.flush()

      _reorder_activities(db, lesson_id)
      db.commit()
      return activity
    
    except Exception:
        db.rollback()
        raise


def get_lessons(db: Session) -> list[LessonRecord]:
    query = select(LessonRecord).order_by(LessonRecord.id.desc())
    return list(db.scalars(query).all())


# This can be used because lesson_id is the primary key
def get_lesson_by_id(db: Session, lesson_id: int) -> LessonRecord | None:
    return db.get(LessonRecord, lesson_id)

# When lesson is deleted, only the lesson_id items get updated
# Activity, and Problem Set is still in the database
def delete_lesson(db: Session, lesson_id: int) -> LessonRecord | None:
    lesson = get_lesson_by_id(db, lesson_id)
    if lesson is None:
        return None

    # Activities and problem sets are reusable, so detach them from deleted lessons.
    db.query(ActivityRecord).filter(ActivityRecord.lesson_id == lesson_id).update(
        {ActivityRecord.lesson_id: None}, synchronize_session=False
    )
    db.query(ProblemSetRecord).filter(
        ProblemSetRecord.lesson_id == lesson_id
    ).update(
        {ProblemSetRecord.lesson_id: None}, synchronize_session=False
    )
  
    db.delete(lesson)
    db.commit()
    return lesson


def update_lesson(db: Session, lesson_id: int, lesson_data: dict) -> LessonRecord | None:
    lesson = get_lesson_by_id(db, lesson_id)
    if lesson is None:
        return None

    try:
      for key, value in lesson_data.items():
        if hasattr(lesson, key):
           setattr(lesson, key, value)
      
      db.commit()
      db.refresh(lesson)
      return lesson
    except Exception:
      db.rollback()
      raise


def clear_history(db: Session) -> None:
    db.query(ActivityRecord).filter(ActivityRecord.lesson_id.is_not(None)).update(
        {ActivityRecord.lesson_id: None}, synchronize_session=False
    )
    db.query(ProblemSetRecord).filter(ProblemSetRecord.lesson_id.is_not(None)).update(
        {ProblemSetRecord.lesson_id: None}, synchronize_session=False
    )
    db.query(LessonRecord).delete()
    db.commit()
