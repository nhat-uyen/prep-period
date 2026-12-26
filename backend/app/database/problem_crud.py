from typing import cast

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.database.models import (
    Problem as ProblemRecord,
    ProblemSet as ProblemSetRecord,
    Skill as SkillRecord,
)
from app.models.lesson import Problem as LessonProblem
from app.models.pagination_helper import paginate_query
from app.database.lesson_crud import _add_problems_to_problem_set, _sync_problem_set_skills

"""Only variables in the database have name as Name + Record"""

# Exact like the database model
def _add_problem_set(
        db: Session,
        question: str,
        instructions: str,
        problems: list[str] | None = None,
        skills: list[str] | None = None,
        difficulty: str | None = None,
        problem_type: str | None = None,
        response_area: str | None = None,
        activity_id: int | None = None,
        lesson_id: int | None = None,
        position: int | None = None
) -> ProblemSetRecord:
    problem_set = ProblemSetRecord(
                lesson_id=lesson_id,
                activity_id=activity_id,
                position=position,
                question=question,
                instructions=instructions,
                problems=problems,
                skills=skills,
                difficulty=difficulty,
                problem_type=problem_type,
                response_area=response_area,
            )
    db.add(problem_set)
    return problem_set


def _renumber_problem_positions(db: Session, lesson_id: int) -> None:
    problems = db.scalars(select(ProblemRecord)
                          .join(ProblemSetRecord, ProblemRecord.problem_set_id == ProblemSetRecord.id)
                          .where(ProblemSetRecord.lesson_id == lesson_id)
                          .order_by(ProblemSetRecord.position, ProblemRecord.position, ProblemRecord.id)
                          ).all()

    # Because no two problems share the same position per set, and NOT PER LESSON
    # => before assigning the position: Assign every problem with unique negative number
    for i, problem in enumerate(problems):
        problem.position = -(i + 1)
    db.flush()

    for i, problem in enumerate(problems):
        problem.position = i
    db.flush()


#  for adding problem independently and not linked to a lesson
#  Funtion that will be implement later 
def create_problem(
    db: Session,
    problem_set_id: int | None = None,
    position: int | None = None,
    problem: str | None = None,
    solution: str | None = None,
    explanation: str | None = None,
    validation: str | None = None,
    question: str | None = None,
    problem_type: str | None = None,
    instructions: str = "",
) -> ProblemRecord:
    # New problems are appended; accept position for existing callers but do not use it.
    del position

    new_problem = LessonProblem(position=position,
                                problem=problem,
                                solution=solution,
                                explanation=explanation,
                                validation=validation)

    problem_default = LessonProblem().model_dump()
    new_problem = problem_default | new_problem.model_dump()

    try:
        # Case: user chose not to add the problem in an existing problem_set
        if problem_set_id is None:
            new_problem_set = _add_problem_set(
                db,
                question=cast(str, question),
                instructions=instructions,
                problems=[],
                skills=[],
                problem_type=problem_type,
            )
            db.flush()
            problem_set_id = cast(int, new_problem_set.id)
            existing_problems: list[ProblemRecord] = []

        else:
            # Case: use chose an existing problem_set to add this new problem in
            if get_problem_set_by_id(db, problem_set_id) is None:
                raise ValueError(f"Problem set {problem_set_id} not found")
            existing_problems = (db.query(ProblemRecord).filter(ProblemRecord.problem_set_id == problem_set_id)
                .order_by(
                    ProblemRecord.position.asc(),
                    ProblemRecord.id.asc(),
                )
                .all()
            )
            _renumber_problem_positions(db, existing_problems)

        problem_record = ProblemRecord(
            problem_set_id=problem_set_id,
            position=len(existing_problems),
            **new_problem
        )
        db.add(problem_record)
        db.flush()
        db.commit()
        db.refresh(problem_record)
        return problem_record
    except Exception:
        db.rollback()
        raise

# For creating problem set independently and not from a generated lesson
def create_problem_set(
    db: Session,
    question: str,
    instructions: str,
    problems: list[LessonProblem] |  None,
    skills: list[str] | None,
    difficulty: str | None,
    problem_type: str | None,
    response_area: str | None = None,
    activity_id: int | None = None,
    lesson_id: int | None = None,
    position: int | None = None,
) -> ProblemSetRecord:
    position = _get_next_problem_set_position(db, lesson_id)
    problem_set = ProblemSetRecord(
        lesson_id=lesson_id,
        activity_id=activity_id,
        position=position,
        question=question,
        instructions=instructions,
        problems=[],
        skills=[],
        difficulty=difficulty,
        problem_type=problem_type,
        response_area=response_area,
    )
    try:
        db.add(problem_set)
        db.flush()
        _sync_problem_set_skills(db, problem_set, skills or [])
        _add_problems_to_problem_set(db, problem_set, problems or [])
        db.commit()
        db.refresh(problem_set)
        return problem_set
    except Exception:
        db.rollback()
        raise


def _get_next_problem_set_position(db: Session, lesson_id: int| None) -> int:
    if lesson_id is None:
        return
    query = select(func.max(ProblemSetRecord.position)).where(ProblemSetRecord.lesson_id == lesson_id)
    max_position = db.scalar(query)
    return max_position  or 0

# use for whole lesson edit
def _reorder_problem_sets(db: Session, lesson_id: int | None) -> None:
    if lesson_id is None:     # if not belong to a lesson, no position 
        return
    
    query = (select(ProblemSetRecord)
             .where(ProblemSetRecord.lesson_id == lesson_id)
             .order_by(ProblemSetRecord.position, ProblemSetRecord.id))
    problem_sets = db.scalars(query).all()

    for position, ps in enumerate(problem_sets):
        ps.position = position
    db.flush()

# fetch one problem set by its id
def get_problem_set_by_id(db: Session, problem_set_id: int) -> ProblemSetRecord | None:
    return db.get(ProblemSetRecord, problem_set_id)


# fetch one problem by its id
def get_problem_by_id(db: Session, problem_id: int) -> ProblemRecord | None:
    return db.get(ProblemRecord, problem_id)


# When does problem_set get updated?
# When new problems are added to the set
def update_problem_set(db: Session, 
                       problem_set_id: int,
                       problem_set_data: dict[str, object],) -> ProblemSetRecord | None:
    problem_set = get_problem_set_by_id(db, problem_set_id)
    if problem_set is None:
        return None
    try:
        skills = problem_set_data.get("skills")
        for key, value in problem_set_data.items():
            if hasattr(problem_set, key):
                setattr(problem_set, key, value)

        if skills is not None:
            _sync_problem_set_skills(db, problem_set, cast(list[str], skills))

        db.commit()
        db.refresh(problem_set)
        return problem_set
    except Exception:
        db.rollback()
        raise


# uses for fetching problems of the selected skill in the Browse Skills Tab
def get_problem_set_by_skill_id(db: Session, skill_id: int, limit: int, offset: int) -> tuple[list[ProblemSetRecord], bool]:
    query = (select(ProblemSetRecord)
             .join(ProblemSetRecord.skill_objs)
             .where(SkillRecord.id == skill_id)
             .options(selectinload(ProblemSetRecord.problems))     # add loading settings => so position of problems stay the same in the their set
             .order_by(ProblemSetRecord.id))
    return paginate_query(db, query, limit=limit, offset=offset)


# used for fetching problems from the skill search in the Browse Skills Tab
# def get_problem_sets_by_skill_ids(db: Session, skill_ids: list[int]) -> dict[int, list[ProblemSetRecord]]:
#     if not skill_ids:
#         return {}

#     results: dict[int, list[ProblemSetRecord]] = {skill_id: [] for skill_id in skill_ids}
#     select_problems = (select(Skill.id, ProblemSetRecord)
#                        .join(ProblemRecord, .id == ProblemSetSkill.problem_set_id)
#                        .where(ProblemSetSkill.skill_id.in_(skill_ids))
#                        .order_by(ProblemSetRecord.id.desc()))

#     rows = db.execute(select_problems).all()

#     for skill_id, problem_set in rows:
#         results[skill_id].append(problem_set)
#     return results

# Use this to fetch problem_sets for lesson to get the whole lesson record in the database
# def get_problem_sets_by_activity(db: Session, activity_id: int) -> list[ProblemSetRecord]:
#     select_problems = (select(ProblemSetRecord)
#                       .where(ProblemSetRecord.activity_id == activity_id)
#                       .order_by(ProblemSetRecord.id.asc()))
#     return list(db.scalars(select_problems).all())

def get_problem_sets_by_lesson(db: Session, lesson_id: int) -> list[ProblemSetRecord]:
    query = (select(ProblemSetRecord)
             .where(ProblemSetRecord.lesson_id == lesson_id)
             .order_by(ProblemSetRecord.position))
    return list(db.scalars(query).all())

def update_problem(
    db: Session, problem_id: int, problem_data: dict[str, object]) -> ProblemRecord | None:
    problem = get_problem_by_id(db, problem_id)

    if problem is None:
        return None
    try:
        # update only the fields present in the dict
        for key, value in problem_data.items():
            if hasattr(problem, key):  # prevent errors if dict has extra keys
                setattr(problem, key, value)
        db.commit()
        db.refresh(problem)
        return problem
    except Exception:
          db.rollback()
          raise

# Deleting a problem would result in the problem.position to renumber so there is no gap
def delete_problem(db: Session, problem_id: int) -> ProblemRecord | None:
    problem = get_problem_by_id(db, problem_id)
    if problem is None:
        return None

    try:
        query = (select(ProblemRecord).where(ProblemRecord.problem_set_id == problem.problem_set_id, ProblemRecord.id != problem.id)
                 .order_by(ProblemRecord.position.asc(), ProblemRecord.id.asc()))
        remaining_problems = list(db.scalars(query).all())
        
        db.delete(problem)
        db.flush()
        _renumber_problem_positions(db, remaining_problems)

        db.commit()
        return problem
    except Exception:
        db.rollback()
        raise


def delete_problem_set(db: Session, problem_set_id: int) -> ProblemSetRecord | None:
    problem_set = get_problem_set_by_id(db, problem_set_id)
    if problem_set is None:
        return None

    try:
        db.delete(problem_set)
        db.flush()
        _reorder_problem_sets(db, problem_set.lesson_id)

        db.commit()
        return problem_set
    except Exception:
        db.rollback()
        raise


def delete_all_problem_sets(db: Session) -> None:
    try:
        for problem_set in db.query(ProblemSetRecord).all():
            db.delete(problem_set)
        db.commit()
    except Exception:
        db.rollback()
        raise
