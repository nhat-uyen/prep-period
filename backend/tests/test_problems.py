from fastapi import HTTPException
import pytest
from pydantic import ValidationError

from app.database.lesson_crud import create_activity, create_lesson
from app.database.problem_crud import (
    create_problem,
    delete_problem,
    get_problem_by_id,
    update_problem,
)
from app.database.skill_crud import get_skills_by_name
from app.models.lesson import LessonRequest, ProblemCreate, ProblemUpdate
from app.routers.problems import create_problem as create_problem_endpoint
from app.routers.problems import delete_problem as delete_problem_endpoint
from app.routers.problems import update_problem as update_problem_endpoint
from app.routers.skills import get_problems_by_skill as get_problems_by_skill_endpoint
from app.services.lesson_service import build_lesson_generation_prompt


def test_lesson_request_requires_one_to_five_nonblank_learning_goals():
    request_data = {
        "topic": "Fractions",
        "grade": "5",
        "duration_minutes": 45,
        "activities": ["warm_up"],
    }

    with pytest.raises(ValidationError):
        LessonRequest(**request_data)
    with pytest.raises(ValidationError):
        LessonRequest(**request_data, learning_outcomes=[])
    with pytest.raises(ValidationError):
        LessonRequest(**request_data, learning_outcomes=["Goal"] * 6)
    with pytest.raises(ValidationError):
        LessonRequest(**request_data, learning_outcomes=["  "])

    request = LessonRequest(
        **request_data,
        learning_outcomes=["  Identify fractions  ", "Compare fractions"],
    )
    assert request.learning_outcomes == ["Identify fractions", "Compare fractions"]
