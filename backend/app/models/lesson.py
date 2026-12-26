from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator
from app.models.response_area import ResponseArea
from app.models.worksheet import Worksheet
from app.llm.prompts.word_problems_rules import WordProblems
from app.llm.prompts.sections import SectionKey
from app.validation.result import Result
# from app.validation.answer_check import AnswerCheck

# -------- Problem Models --------
# Need to accomodate all problems including word problems
class Problem(BaseModel):
    uid: str | None = None
    position: int | None = None
    problem: str | None = None
    solution: str | None = None
    explanation: str | None = None
    validation: Result | None = None


class ProblemCreate(Problem):
    pass

class ProblemUpdate(Problem):
    pass

class ProblemResponse(Problem):
    id: int
    problem_set_id: int
    model_config = ConfigDict(from_attributes=True)

class ProblemPage(BaseModel):
    items: list[ProblemResponse]
    limit: int
    offset: int
    has_more: bool
# ----------------------Notes Models (part of ProblemSet)--------------
NoteType = Literal["text", "definition", "formula", "important"]

class Note(BaseModel):
    type: NoteType = "text"
    content: str = Field(min_length=1, max_length=500)

# --------------------- Problem Set Models -----------------------
class ProblemSet(BaseModel):
    position: int | None = None
    problem_type: str | None = None
    question: str | None = None
    instructions: str | None = None
    notes: list[Note] = Field(default_factory=list, max_length=6)
    problems: list[Problem] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    difficulty: str | None = None
    response_area: ResponseArea | None = None

class ProblemSetCreate(ProblemSet):
    pass

class ProblemSetUpdate(ProblemSet):
    pass

class ProblemSetResponse(ProblemSet):
    model_config = ConfigDict(from_attributes=True)
    id: int
    lesson_id: int | None = None
    activity_id: int | None = None
    problems: list[ProblemResponse] = Field(default_factory=list)

class ProblemSetPage(BaseModel):
    items: list[ProblemSetResponse]
    limit: int
    offset: int
    has_more: bool

class SkillProblemMatch(BaseModel):
    skill_name: str
    problem_set: ProblemSetResponse

class SkillProblemMatchPage(BaseModel):
    items: list[SkillProblemMatch]
    limit: int
    offset: int
    has_more: bool

# -------- Activity Models --------
class Activity(BaseModel):
    position: int | None = None
    section: SectionKey | Literal["Default"] | None = "Default"
    name: str | None = None
    duration_minutes: int | None = None
 
    teacher_actions: list[str] = Field(default_factory=list)
    teacher_prompts: list[str] = Field(default_factory=list)
    look_fors: list[str] = Field(default_factory=list)
    teacher_notes_prompts: list[str] = Field(default_factory=list)

class ActivityCreate(Activity):
    problem_sets: list[ProblemSet] = Field(default_factory=list)

class ActivityUpdate(Activity):
    problem_sets: list[ProblemSet] = Field(default_factory=list)
    pass

# use as the model of activity that the AI returns
class ActivityResponse(Activity):
    model_config = ConfigDict(from_attributes=True)
    id: int 
    lesson_id: int | None = None
    

# -------- Lesson Models --------
# the model frontend sent back to request a lesson
class LessonRequest(BaseModel):
    topic: str = Field(max_length=100)
    grade: str = Field(max_length=50)
    duration_minutes: int = Field(ge=10, le=500)
    sections: list[str] | None = None
    learning_outcomes: list[Annotated[str, StringConstraints(max_length=200)]] = Field(min_length=1, max_length=5)
    word_problems: WordProblems = "none"

    @field_validator("learning_outcomes")
    @classmethod
    def validate_learning_outcomes(cls, outcomes: list[str]) -> list[str]:
        normalized_outcomes = [outcome.strip() for outcome in outcomes]
        if any(not outcome for outcome in normalized_outcomes):
            raise ValueError("Learning goals must not be blank")
        return normalized_outcomes

# Backend sends back this model to front end to display to users
# ActivityCreate has its own list of problemset
class LessonResponse(BaseModel):
    title: str
    objectives: list[str] | None = None
    prior_knowledge: list[str] | None = None
    materials: list[str] | None = None
    activities: list[ActivityCreate] | None = None
    worksheet: Worksheet | None = None

# Frontend sent in this model when user "Save Lesson"
class LessonSaveRequest(BaseModel):
    topic: str
    grade: str
    duration_minutes: int
    lesson: LessonResponse

# Frontend sent in this model when user "Save changes" after "Edit Lesson"
class LessonUpdate(BaseModel):
    topic: str
    grade: str
    duration_minutes: int
    title: str
    objectives: list[str]
    prior_knowledge: list[str]
    materials: list[str]
    activities: list[Activity]
    problem_sets: list[ProblemSet]
