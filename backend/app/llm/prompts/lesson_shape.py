"""After the models generated the lesson. 
We need check whether it gave the correct sections that we asked for.

The server decides each activity's kind and minutes."""

from app.models.lesson import LessonResponse
from backend.app.llm.prompts.sections import SectionSpec


class WrongLessonShape(Exception):
  """The model did not return the sections we asked for 
  Retry once, then show an error."""

def apply_sections(lesson: LessonResponse, chosen: list[SectionSpec], minutes: dict[str, int]):
  if len(lesson.activities) != len(chosen):
    raise WrongLessonShape(f"Asked for {len(chosen)} activities, got {len(lesson.activities)}")
  for activity, spec in zip(lesson.activities, chosen):
    activity.name = spec.name
    activity.duration_minutes = minutes[spec.key]
  return lesson