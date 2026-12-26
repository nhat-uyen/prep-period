from uuid import uuid4

from sqlalchemy import (Column, DateTime, ForeignKey, Integer, JSON, String, Table, Text, UniqueConstraint,)
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database.database import Base

# this is a table containing all lessons
class Lesson(Base):
    __tablename__ = "lessons"

    id = Column(Integer, primary_key=True, index=True)

    topic = Column(String)
    grade = Column(String)
    duration_minutes = Column(Integer)

    # Store the lesson content as JSON -> this gives the flexibility to modify the lesson structure in the future without needing to change the database schema.
    lesson_json = Column(JSON, nullable=True)
    worksheet = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.now(timezone.utc).astimezone)

class Activity(Base):
    __tablename__ = "activities"
    # this contraint prevents two activities in the same lesson from having the same position
    __table_args__ = (UniqueConstraint("lesson_id", "position", name="uq_lesson_activity_position"),)

    id = Column(Integer, primary_key=True)
    lesson_id = Column(Integer, nullable=True)
    position = Column(Integer, nullable=True)

    section = Column(String, nullable=False)
    name = Column(String, nullable=True, default="Activity")
    duration_minutes = Column(Integer, nullable=True)

    teacher_actions = Column(JSON, nullable=True)
    teacher_prompts = Column(JSON, nullable=True)
    look_fors = Column(JSON, nullable=True)
    teacher_notes_prompts= Column(JSON, nullable=True)

# Link table:
# one skill -> many problem sets; one problem set -> many skills
# A database column holds one value, so the skills table can’t hold “the list of problem set ids” in a clean way
# One row = this problem set uses this skill
problem_set_skills = Table("problem_set_skills", Base.metadata,

    Column("problem_set_id", Integer, ForeignKey("problem_set.id", ondelete="CASCADE"), primary_key=True),
    Column("skill_id", Integer, ForeignKey("skills.id", ondelete="CASCADE"), primary_key=True))


class Problem(Base):
    __tablename__ = "problems"
    __table_args__ = (UniqueConstraint("problem_set_id", "position", name="uq_problem_set_problem_position"),)

    id = Column(Integer, primary_key=True)
    uid = Column(String, nullable=False, unique=True, index=True, default=lambda: uuid4().hex)
    problem_set_id = Column(Integer, ForeignKey("problem_set.id", ondelete="CASCADE"), nullable=False)
    position = Column(Integer, nullable=True)
    
    problem = Column(Text, nullable=True)
    solution = Column(Text, nullable=True)
    explanation = Column(String, nullable=True)
    # validation = Column(JSON, nullable=True)

    problem_set = relationship("ProblemSet", back_populates="problems")

# Using this to group problems of the same difficulty level or similar type
class ProblemSet(Base):
    __tablename__ = "problem_set"
    __table_args__=(UniqueConstraint("lesson_id", "position", name="uq_lesson_problem_set_position"),)

    id = Column(Integer, primary_key=True)
    lesson_id = Column(Integer, nullable=True, index=True)
    activity_id = Column(Integer, nullable=True)
    position = Column(Integer, nullable=True)
    
    problem_type = Column(String, nullable=True)
    question = Column(String, nullable=True)
    instructions = Column(String, nullable=True)
    notes = Column(JSON, nullable=True)
    skills = Column(JSON, nullable=True, default=list)
    difficulty = Column(String, nullable=True)
    response_area = Column(JSON, nullable=True)

    problems = relationship("Problem", back_populates="problem_set", cascade="all, delete-orphan", order_by="Problem.position",)
    skill_objs = relationship("Skill", secondary=problem_set_skills, back_populates="problem_set_links")


class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=True)
    normalized_name = Column(String, nullable=False, unique=True, index=True)

    problem_set_links = relationship("ProblemSet", secondary=problem_set_skills, back_populates="skill_objs")
