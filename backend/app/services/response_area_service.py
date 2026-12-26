from app.models.lesson import LessonResponse, Problem
from app.models.response_area import BlankArea, GridArea, NumberLineArea, ResponseArea

# multiple choice and table are left for manual editing from users

NUMBER_LINE_WORDS = ("number line",)
GRID_WORDS = ("graph", "plot", "coordinate", "axis")

def pick_response_area(problem: Problem) -> ResponseArea:
  text = f"{problem.instructions} {problem.question}".lower()

  if any(word in text for word in NUMBER_LINE_WORDS):
    return NumberLineArea(type="number_line", min=-10, max=10, step=1)
  if any(word in text for word in GRID_WORDS):
    return GridArea(type="grid", x_min=-10, x_max=10, y_min=-10, y_max=10, step=1)
  return BlankArea(type="blank", height="medium")

def assign_response_area(lesson: LessonResponse) -> LessonResponse:
  for activity in lesson.activities:
    for problem in activity.problems:
      if problem.response_area is None:
        problem.response_area = pick_response_area(problem)
  return lesson