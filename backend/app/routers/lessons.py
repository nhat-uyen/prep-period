from builtins import int
import json
import logging
from typing import cast

from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.models.lesson import LessonRequest, LessonSaveRequest, LessonUpdate
from app.services.lesson_service import build_lesson_generation_prompt, generate_lesson_using_ai_service, parse_streamed_lesson, save_lesson_to_database, get_lesson, validate_solutions
from app.database import lesson_crud
from app.database.database import get_db
from app.llm.ollama_client import generate_streaming_response
from app.models.worksheet import Worksheet
from app.services import worksheet_service as ws
from app.database import problem_crud

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/lessons", tags=["lessons"])
home_router = APIRouter()

@home_router.get("/", response_model=None)
def home():
    return {
        "message": "Welcome to PrepPeriod!"
    }

# POST: create and save lessons

# Streaming endpoint
@router.post('/stream')
def stream_lesson_plan(request: LessonRequest):
    prompt = build_lesson_generation_prompt(request)

    def stream():
        full_response = "" 
        for chunk in generate_streaming_response(prompt):
            # each chunk produced is saved in full_response
            full_response += chunk
            # when Ollama produces chunk of respsonse, this send chunk to React
            yield json.dumps({"type": "chunk", "content": chunk}) + "\n"

        # this happens when Ollama finishes streaming the repsonse
        lesson = validate_solutions(parse_streamed_lesson(full_response, request))
        
        lesson_draft = {
            "topic": request.topic,
            "grade": request.grade,
            "duration_minutes": request.duration_minutes,
            **lesson.model_dump(),
        }

        # Send the validated lesson draft to React without saving it.
        yield json.dumps({
            "type": "complete",
            "lesson": lesson_draft
        }) + "\n"

    return StreamingResponse(stream(), media_type="application/x-ndjson")

@router.post("/save", status_code=201)
def save_generated_lesson(request: LessonSaveRequest, db: Session = Depends(get_db)):
    return save_lesson_to_database(db, request)

# retrive all saved lessons
@router.get("/all")
def get_saved_lessons(db: Session = Depends(get_db)):
    lessons = lesson_crud.get_lessons(db)
    all_lessons = []

    for lesson in lessons:
        lesson_by_id = get_lesson(db, cast(int, lesson.id))
        all_lessons.append(lesson_by_id)
    
    return all_lessons

@router.get("/{lesson_id}")
def get_one_lesson(lesson_id: int, db: Session = Depends(get_db)):
    lesson = lesson_crud.get_lesson_by_id(db, lesson_id)

    if lesson is None:
        raise HTTPException(status_code=404, detail="Lesson not found")

    lesson_by_id = get_lesson(db, cast(int, lesson.id))
    return lesson_by_id

@router.delete("/clear")
def clear_lessons(db: Session = Depends(get_db)):
    lesson_crud.clear_history(db=db)
    return {"message": "Lesson history cleared"}

@router.delete("/{lesson_id}")
def delete_lesson(lesson_id: int, db: Session = Depends(get_db)):
    lesson = lesson_crud.delete_lesson(db, lesson_id)

    if lesson is None:
        raise HTTPException(status_code=404, detail="Lesson not found")

    return { "message": "Lesson deleted successfully" }

# This needs to be changed for the new direction of Prep-Period
@router.put("/{lesson_id}")
def update_lesson(lesson_id: int, update: LessonUpdate, db: Session= Depends(get_db)):
    problem_sets = [ps.model_dump() for ps in update.problem_sets]
    activities = [activity.model_dump() for activity in update.activities]
  
    lesson_data = {
        "topic": update.topic,
        "grade": update.grade,
        "duration_minutes": update.duration_minutes,
        "lesson_json": {
            "title": update.title,
            "objectives": update.objectives,
            "prior_knowledge": update.prior_knowledge,
            "materials": update.materials,
            "activities": activities,
            "problem_sets": problem_sets,
        }
    }

    # if activities and problem_sets/problems are updated in the lesson update, the saved version need to changed as well
    for ps in problem_sets:
        problem_crud.update_problem_set(db=db, problem_set_id=ps.get("id"), problem_set_data=ps)
    
    for activity in activities:
        lesson_crud.update_activity(db=db, activity_id=activity.get("id"), activity_data=activity)

    updated_lesson = lesson_crud.update_lesson(db=db, 
                                               lesson_id=lesson_id, 
                                               lesson_data=lesson_data)
    
    if updated_lesson is None:
        raise HTTPException(status_code=404, detail="Lesson not found")

    lesson = {
        "id": updated_lesson.id,
        "topic": updated_lesson.topic,
        "grade": str(updated_lesson.grade),
        "duration_minutes": updated_lesson.duration_minutes,
        **cast(dict[str, object], updated_lesson.lesson_json)
    }
    return lesson

@router.get("/{lesson_id}/worksheet", response_model=Worksheet | None)
def read_worksheet(lesson_id: int, db: Session = Depends(get_db)):
    try:
        return ws.get_worksheet(db, lesson_id)
    except ws.LessonNotFoundError:
        raise HTTPException(status_code=404, detail="Lesson not found")


@router.put("/{lesson_id}/worksheet", response_model=Worksheet)
def write_worksheet(lesson_id: int, payload: Worksheet, db: Session = Depends(get_db)):
    try:
        return ws.save_worksheet(db, lesson_id, payload)  
    except ws.LessonNotFoundError:
        raise HTTPException(status_code=404, detail="Lesson not found")
    except ws.InvalidWorksheetError as e:
        raise HTTPException(status_code=422, detail=str(e))


@router.delete("/{lesson_id}/worksheet", status_code=204)
def delete_worksheet(lesson_id: int, db: Session = Depends(get_db)):
    try:
        ws.reset_worksheet(db, lesson_id)
    except ws.LessonNotFoundError:
        raise HTTPException(status_code=404, detail="Lesson not found")
    return Response(status_code=204)

# --------------- Not used in main application-----------------------
# --------------- For backend testing only --------------------------
@router.post("")
def create_lesson_plan(request: LessonRequest, db: Session = Depends(get_db)):
    return generate_lesson_using_ai_service(request, db)