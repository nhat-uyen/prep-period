from collections import defaultdict
import json
import logging
from copy import deepcopy
from uuid import uuid4


from fastapi import HTTPException
from pydantic_core import ValidationError
from sqlalchemy.orm import Session

from app.llm.ollama_client import generate_response
from app.llm.prompts.lesson_prompt import build_prompt
from app.models.lesson import Activity, ActivityResponse, LessonRequest, LessonResponse, LessonSaveRequest, ProblemSet, ProblemSetResponse, Problem
from app.database.models import (Lesson as LessonRecord, 
                                 Activity as ActivityRecord, 
                                 ProblemSet as ProblemSetRecord)
from app.database import lesson_crud, problem_crud
from app.llm.json_repair import find_damaged_strings, repair_latex_escapes
from app.services.worksheet_service import InvalidWorksheetError, find_unknown_problem_uids

from app.llm.prompts.sections import SectionKey
from app.llm.latex_audit import find_unsupported
from app.llm.math_normalizer import normalize_strings
from app.validation.result import Result, Status
from app.validation.validate import validate_problem


logger = logging.getLogger(__name__)

def build_lesson_generation_prompt(request: LessonRequest) -> str:
    return build_prompt(
        topic=request.topic,
        grade=request.grade,
        duration_minutes=request.duration_minutes,
        sections=request.sections,
        learning_outcomes=request.learning_outcomes,
        word_problems=request.word_problems,
    )

_DEFAULT_SECTIONS: list[SectionKey] = ["warm_up", "guided_practice", "independent_practice"]

# turn text into the form of LessonResponse => if any of these steps in it fails, the lesson cannot be shown 
def parse_streamed_lesson(full_response: str, request: LessonRequest) -> LessonResponse:
  try:

    logger.info(full_response)

    # before repair LaTex before json.loads
    lesson_data = json.loads(repair_latex_escapes(full_response))

    # after json.loads, find_damaged_string
    damaged_strs = find_damaged_strings(lesson_data)
    if damaged_strs:
        logger.warning("possible broken LaTex esacapes: %s", damaged_strs)
    unsupported = find_unsupported(lesson_data)
    if unsupported:
        logger.warning("LaTex the page cannot draw: %s", unsupported)

    lesson = LessonResponse(**normalize_strings(lesson_data))

     # need to assign section here before displaying the lesson
    _assign_sections(lesson.activities, request.sections or _DEFAULT_SECTIONS)
    _assign_positions(lesson)
    _assign_uids(lesson)

    return lesson
  
  except (json.JSONDecodeError, ValidationError) as e:
          logger.exception("AI returned invalid JSON.")
          raise ValueError(f"Model returned an invalid lesson data: {e}") from e


# Validation is a function on its own.
# Why? if validation encounters an error or taking too long, lesson should still be displayed to users
# If there is a failure in validation, there should be a notes to users that stated that the solutions of the problems were not checked
def validate_solutions(lesson: LessonResponse) -> LessonResponse:
    # Filter word problems out because they are not checked by the symbolic validator.
    word_problems: list[Problem] = []
    non_words: dict[str, list[Problem]] = defaultdict(list)

    for activity in lesson.activities or []:
        for ps in activity.problem_sets:
            if ps.problem_type == "word_problem":
                word_problems.extend(ps.problems)
            else:
                non_words[ps.question or ""].extend(ps.problems)

    for problem in word_problems:
        problem.validation = Result(Status.UNCHECKED, "All word problems are currently not checked by the system",)

    for question, problems in non_words.items():
        for problem in problems:
            if not problem.problem or not problem.solution:
                problem.validation = Result(Status.UNCHECKED, "The problem or solution is missing",)
                continue
            problem.validation = validate_problem(question=question, problem=problem.problem, solution=problem.solution,)

    return lesson
    


def save_lesson_to_database(db: Session, save_request: LessonSaveRequest):
    # This is for saving the lesson to database 
    lesson = save_request.lesson
    worksheet = lesson.worksheet

    if worksheet is not None and lesson.activities is not None:
        uids = {
            p.uid 
            for a in lesson.activities
            for ps in a.problem_sets 
            for p in ps.problems
            if p.uid
        }
        unknown = find_unknown_problem_uids(worksheet, uids)
        if unknown:
          raise InvalidWorksheetError(f"Problems not in this lesson: {unknown[:5]}")

    saved_lesson = lesson_crud.create_lesson(
        db=db,
        topic=save_request.topic,
        grade=save_request.grade,
        duration_minutes= save_request.duration_minutes,
        activities=lesson.activities or [],    # ActivityCreate model here that includes its own list of ProblemSet
        lesson_json=lesson.model_dump(exclude={"worksheet", "activities"}),  # converts the Pydantic model into a dictionary
        worksheet=worksheet.model_dump(mode="json") if worksheet else None,
    )

    return _lesson_form_in_database(db, saved_lesson)


def get_lesson(db: Session, lesson_id: int):
    lesson = lesson_crud.get_lesson_by_id(db=db, lesson_id=lesson_id)
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")

    return _lesson_form_in_database(db, lesson)



# ------------------- helper functions ----------
# this is for getting the id before sending the data to front end 
def _lesson_form_in_database(db: Session, lesson: LessonRecord,) -> dict:
    lesson_json = deepcopy(lesson.lesson_json)
    if not isinstance(lesson_json, dict):
        lesson_json = {}

    activities = lesson_crud.get_activities_by_lesson(db=db, lesson_id=lesson.id)
    problem_sets = problem_crud.get_problem_sets_by_lesson(db=db, lesson_id=lesson.id)

    sets_by_activity = defaultdict(list)
    for ps in problem_sets:
        sets_by_activity[ps.activity_id].append(ps)


    skip_fields = {"activities", "problem_sets"}
    rest = {k: v for k, v in lesson.lesson_json.items() if k not in skip_fields }

    lesson_data = {
        "id": lesson.id,
        "topic": lesson.topic,
        "grade": lesson.grade,
        "duration_minutes": lesson.duration_minutes,
        "worksheet": lesson.worksheet,
        **rest
    }   

    lesson_data["activities"] = [{
            **_activity_to_dict(a),
            "problem_sets": [_problem_sets_to_dict(ps) for ps in sets_by_activity.get(a.id, [])]
            } for a in activities
    ]

    return lesson_data

def _activity_to_dict(a: ActivityRecord):
    activity = ActivityResponse.model_validate(a)
    return activity.model_dump(exclude={"lesson_id"})

def _problem_sets_to_dict(ps: ProblemSetRecord):
    problem_set = ProblemSetResponse.model_validate(ps)
    return problem_set.model_dump(exclude={"lesson_id"})

def _assign_sections(activities: list[Activity], sections: list[SectionKey]) -> None:
    # zip would be the activity in the same order as SectionKey => 1st act = Warm-up and so on
    for activity, key in zip(activities, sections):
        activity.section = key

def _assign_uids(lesson: LessonResponse) -> None:
    for activity in lesson.activities:
        for problem_set in activity.problem_sets:
            for problem in problem_set.problems:
                problem.uid = uuid4().hex

def _assign_positions(lesson: LessonResponse) -> None:
    ps_position = 0
    problem_position = 0
    for i, activity in enumerate(lesson.activities):
        activity.position = i
        for s in activity.problem_sets:
            s.position = ps_position
            ps_position += 1
            for problem in s.problems:
                problem.position = problem_position
                problem_position += 1

# ---------------------------------------------------------


# -------------Not use in main application------------
# -------------Keep for testing purpose--------------
# No latex perser

def generate_lesson_using_ai_service(request: LessonRequest, db: Session):
    logger.info("Generating lesson | Topic: %s, Grade: %s", request.topic, request.grade)

    prompt = build_lesson_generation_prompt(request)
    
    try:
        lesson_data= json.loads(generate_response(prompt))
        logger.info("Lesson generated successfully.")
        lesson = LessonResponse(**lesson_data)
        # _assign_sections(lesson.activities, request.sections or list[SectionKey])
        # _assign_positions(lesson)
        # _assign_uids(lesson)

        save_request = LessonSaveRequest(
            topic=request.topic,
            grade=request.grade,
            duration_minutes=request.duration_minutes,
            lesson=lesson)
        
        return save_lesson_to_database(db, save_request)

    
    # Catch errors when AI did not return valid JSON
    except json.JSONDecodeError:
        logger.exception("AI returned invalid JSON.")
        raise HTTPException(status_code=500, detail="Invalid response from AI")
    # Catch errors when AI returned valid JSON but it does not match the LessonResponse schema
    except ValidationError as e:
        logger.exception("AI returned JSON that does not match the LessonResponse schema.")
        raise HTTPException(status_code=500, detail=f"Validation error: {e}")
