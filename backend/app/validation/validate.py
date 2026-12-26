from app.validation.result import Result, Status
from app.validation.problem_types import CannotParse, candidates



def validate_problem(question: str, problem: str, solution: str) -> Result:
  """Current validation process:
  1) pick the type using signal words from question
  2) parse the problem and solution convert from LaTex to SymPy
  3) check them with SymPy"""

  reasons: list[tuple[bool, str]] = []
  for problem_type in candidates(question):
    if problem_type.status != "done":
      if problem_type.matches(question):
        return Result(Status.UNCHECKED, f"{problem_type.name} problems are not currently checked by the system")
      continue

    try:
      parsed = problem_type.parse(question, problem, solution)
    except CannotParse as error:
      reasons.append((error.close, str(error)))
      continue
    return problem_type.check(parsed)

  # the type that looked most like it
  #  what is this used for???????????
  close = [reason for is_close, reason in reasons if is_close]

  return Result(Status.UNCHECKED, (close or [reason for _, reason in reasons] or ["no checker for this kind of problem"])[0])