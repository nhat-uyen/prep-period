from collections import Counter
import io
import csv

from abc import ABC, abstractmethod
from dataclasses import dataclass
import math
import re
from typing import Literal, TypeVar, Generic

from sympy import And, Eq, Expr, Or, Symbol, divisors, factor, factorint, evaluate, false, Basic
from sympy.core.relational import Relational
from sympy.logic.boolalg import BooleanAtom

from app.validation.latex_parser import math_pieces, question_variable, split_answers, split_comparison, to_sympy
from app.validation.math_checkers import check_equation, check_inequality, check_simplify_types, make_real
from app.validation.result import Result, Status
from sympy.parsing.latex import parse_latex

ImplementStatus = Literal["done", "in_progress", "considering"]
P = TypeVar("P")


class CannotParse(Exception):
  """parse() raises this when the problem is not this type, or cannot be read.
  'close' means it looked like it could be that type"""
  def __init__(self, reason:str, close: bool = False):
    super().__init__(reason)
    self.close = close

class ProblemType(ABC, Generic[P]):
  """One kind of problem. The attributes are the columns of the tracking sheet; parse() and check() are the work."""
  name: str
  status: ImplementStatus
  signals: tuple[str, ...] = () 
  sympy_function: str = ""
  returns: str =""
  example: dict[str, str] | None = None
  wrong_example: dict[str, str] | None = None

  #  Step1: categorize the problem
  def matches(self, question: str) -> bool:
    normalized = question.lower()
    return any(signal in normalized for signal in self.signals)

  #  step2: parse to SymPy
  @abstractmethod
  def parse(self, question: str, problem: str, solution: str) -> P:
    """Read the problem and solution into what check() needs. Raise CannotParse if you can't"""

  @abstractmethod
  def check(self, parsed: P) -> Result:
    """Give the parsed problem to a SymPy function to check the answer"""

# =================== helpers shared by several types ===============================
def _variable(question: str, problem, solutions) -> Symbol | None:
  if isinstance(solutions, list):
    for solution in solutions:
      if isinstance(solution, Eq) and isinstance(solution.lhs, Symbol):
        return solution.lhs

    # Extract variable from question such as "Solve for $x$"
  from_question = question_variable(question)

  if from_question is not None:
    return from_question
  symbols = list(problem.free_symbols)
  return symbols[0] if len(symbols) == 1 else None


def _read_answers(solution: str) -> list | And:
  answers = split_answers(solution)
  if isinstance(answers, list):
    answers = [to_sympy(a) for a in answers]
    if answers is None or not all(isinstance(a, Basic) for a in answers):
      raise CannotParse("could not read the math")
  elif not isinstance(answers, (Relational, And)):
    raise CannotParse("could not read the math")
  return answers


# ======================== List of all the types ==================================
# ------------1
@dataclass(frozen=True)
class EquationTask:
  equation: Eq
  values: list[Expr]
  variable: Symbol


class SolvingEquation(ProblemType[EquationTask]):
  name = "Solving Equations"
  status = "done"
  signals = ("solve", "slope-intercept", "equation")
  sympy_function = "solveset()"
  returns = "FinteSet"
  example = {"question": "Solve the equation for $m$.", "problem": "3(2m + 1) = 4m + 15", "solution": "$m = 6$"}
  wrong_example = {**example, "solution": "$m = 3$"}

  def parse(self, question, problem, solution):
    equation = to_sympy(problem)
    if equation is None:
      raise CannotParse("could not read the equation")
    if not isinstance(equation, Eq):
      raise CannotParse("problem not an equation")
    
    answers = _read_answers(solution)
    variable = _variable(question, equation, answers)
    if variable is None:
      raise CannotParse("could not tell which variable is being solved for", close=True)

    values = [a.rhs if isinstance(a, Eq) and a.lhs == variable 
              else a if isinstance(a, Expr)     # this happens when answers bave variables, such as converting to slope-intercept form
              else None 
              for a in answers]
    if None in values:
      raise CannotParse("answer is not in the form varible = value", close=True)

    return EquationTask(equation, values, variable)

  def check(self, parsed):
    return check_equation(parsed.equation, parsed.values, parsed.variable)


# ------------- 2
@dataclass(frozen=True)
class InequalityTask:
  inequality: Relational
  answer: Or | Relational | And
  variable: Symbol


class SolvingInequalities(ProblemType[InequalityTask]):
  name = "Solving Inequalities"
  status = "done"
  signals = ("inequalit",)
  sympy_function = "as_set()"
  returns = "Interval/Union"
  example = {"question": "Solve the inequality.", "problem": "|x - 4| > 2", "solution": "$x < 2$ or $x > 6$"}
  wrong_example = {**example, "solution": "$x < 2$ or $x > 2$"}

  def parse(self, question, problem, solution):
    inequality = to_sympy(problem)
    if inequality is None:
      raise CannotParse("could not read the ineqaulity")
    if not isinstance(inequality, Relational) or isinstance(inequality, Eq):
      raise CannotParse("problem is not an inequality")

    answers = _read_answers(solution)
    if isinstance(answers, list) and not all(isinstance(a, (Relational, And)) for a in answers):
      raise CannotParse("answer is not an inequality", close=True)
    
    variable = _variable(question, inequality, answers)
    if variable is None:
      raise CannotParse("could not tell which variable is being solved for", close=True)

    variable, (inequality, answers) = make_real(variable, inequality, answers)

    if isinstance(answers, list):
      if "or" in solution:
        return InequalityTask(inequality, Or(*answers), variable)  
      else:
        return InequalityTask(inequality, And(*answers), variable)
    return InequalityTask(inequality, answers, variable)

  def check(self, parsed):
    return check_inequality(parsed.inequality, parsed.answer, parsed.variable)


# ---------------3
@dataclass(frozen=True)
class ExpressionTask:
  expression: Expr
  answer: Expr


class Simplify(ProblemType[ExpressionTask]):
  name = "Simplify"
  status = "done"
  signals = ("simplify", "write", "express", "multiply", "compute", "calculate", "find the value", "combine", "add", "subtract", "reduce", "equivalent")
  sympy_function = "equals()"
  returns = "True / False / None"
  example = {"question": "Simplify the expression.", "problem": "$(3x^2 + 5x - 2) + (x^2 - 3x + 4)$", "solution": "$4x^2 + 2x + 2$"}
  wrong_example = {**example, "solution": "$4x^2 +2x -2$"}

  def parse(self, question, problem, solution):
    expression = to_sympy(problem)
    if expression is None:
      raise CannotParse("could not read the expression")
    if not isinstance(expression, Expr):
      raise CannotParse("problem is not an expression")

    answers = _read_answers(solution)
    if len(answers) != 1 or not isinstance(answers[0], Expr):
      raise CannotParse("answer is not a one single expression", close=True)
    
    return ExpressionTask(expression, answers)

  def check(self, parsed):
    return check_simplify_types(parsed.expression, parsed.answer)


# --------------------- 4 
@dataclass(frozen=True)
class GivenValueTask:
  variable: Symbol
  given: Expr
  statement: Relational | And
  says_yes: bool


class CheckGivenValue(ProblemType[GivenValueTask]):
  name = 'Evaluate given values'
  status = "done"
  signals = ("is a solution", "check if", "determine if", "evaluate", "given value")
  sympy_function = "subs()"
  returns = "BooleanTrue / BooleanFalse"
  example = {
        "question": "Determine if the given value is a solution to the equation.",
        "problem": "Check if $x=3$ is a solution to $2x + 1 = 7$",
        "solution": "Yes",
    }
  wrong_example = {**example, "solution": "No"}

  def parse(self, question, problem, solution):
    pieces = math_pieces(problem)
    if len(pieces) != 2:
      raise CannotParse("expected a value and a statement, each in LaTex")

    given, statement = to_sympy(pieces[0]), to_sympy(pieces[1])
    if not (isinstance(given, Eq) and isinstance(given.lhs, Symbol)) or not isinstance(statement, (Relational, And)):
      raise CannotParse("could not read the given value and statement", close=True)

    answer = solution.strip().strip("$").strip().lower()
    if answer not in ("yes", "no", "true", "false"):
      raise CannotParse("the answer is not Yes or No", close=True)
    return GivenValueTask(given.lhs, given.rhs, statement, answer)

  def check(self, parsed):
    truth = parsed.statement.subs(parsed.variable, parsed.given)
    if not isinstance(truth, BooleanAtom):
      return Result(Status.UNCHECKED, "could not tell whether the value makes the statement true")
    if truth and parsed.says_yes in ("yes", "true") or truth == False and parsed.says_yes in ("no", "false"):
      return Result(Status.VERIFIED)
    return Result(Status.MISMATCH, f"Solution from the AI model is incorrect")


#------------------- 5 
@dataclass(frozen=True)
class FactoringTask:
  question: str | None
  variable: Symbol | None
  expression: Expr
  answer: Expr | list


class Factoring(ProblemType[FactoringTask]):
  name = "Factoring"
  status = "done"
  signals = ("factor", "list all factors", "prime factorization")
  sympy_function = "factor()"
  returns = "True / False / None"
  example = {
    "question": "Factor the following expressions completely",
    "problem": "14x^3y^2 - 7x^2y^3 + 21xy^2",
    "solution": "7xy^2(2x^2 - xy + 3)"
  }
  wrong_example = {**example, "solution": "7xy^2(2x^2 - xy - 3)"}

  def parse(self, question, problem, solution):
    expression = to_sympy(problem)
    if expression is None:
      raise CannotParse("could not read the problem")
    if not isinstance(expression, Expr):
      raise CannotParse("problem is not of the right type for factoring")
    if "prime factorization" in question:
      answers = split_answers(solution)
    else:
      answers = _read_answers(solution)
    variable = bool(expression.free_symbols)
    # for factoring integers: list all factors or prime factorizations
    if not variable:
      return FactoringTask(question=question.lower(), variable=None, expression=expression, answer=answers)
    # for factoring polynomials
    return FactoringTask(question=None, variable=variable, expression=expression, answer=answers)

  def check(self, parsed):
    list_factors = ("all positive factors", "pairs of factor", "all factors")
    correct = None

    if parsed.question == None:
      # for factoring polynomials
      correct = bool(factor(parsed.expression) == parsed.answer[0])
    elif any(phase in parsed.question for phase in list_factors):
      # for listing all factors
      correct = Counter(divisors(parsed.expression)) == Counter(parsed.answer)
    elif "prime factorization" in parsed.question:
      # for listing prime factorization
      with evaluate(False):
        answers = [parse_latex(a, backend="lark") for a in parsed.answer]
      truth = factorint(parsed.expression)
      answers_dict = dict(a.as_base_exp() for a in answers)
      correct = truth == answers_dict
    if correct is None:
      return Result(Status.UNCHECKED, "Could not verified the answer from the AI model")
    return Result(Status.VERIFIED) if correct else Result(Status.MISMATCH, "Solution from AI model is does not match the actual answer")


# ----------------- 6 
_VS = re.compile(r"\\text\{\s*(?:vs\.?|versus)\s*\}|\bvs\b\.?|\bversus\b")      # "1/2 \\text{ vs } 2/3"
_DESCENDING_WORDS = ("greatest to least", "largest to smallest", "biggest to smallest", "highest to lowest", "descending", "decreasing")
_ASCENDING_WORDS = ("least to greatest", "smallest to largest", "lowest to highest", "smallest to biggest", "ascending", "increasing")

def _direction_in(question: str) -> str | None:
    lowered = question.lower()
    if any(words in lowered for words in _DESCENDING_WORDS):
        return "descending"
    if any(words in lowered for words in _ASCENDING_WORDS):
        return "ascending"
    return None

def _same_number(first: list[Expr], second: list[Expr]) -> bool:
  remaining = list(second)
  for number in first:
    index = next((i for i, other in enumerate(remaining) if number.equals(other) is True), None)
    if index is None:
      return False
    remaining.pop(index)
  return not remaining

@dataclass(frozen=True)
class SortTask:
  numbers: list[Expr]                   # list of numbers to compare / sort
  answers: list[str] | list[Expr]       # separate the numbers or statements in parse() but turn it into sympy in check()
  comp_statements: list[str] | None = None
  sort_direction: str | None = None


class SortNumbers(ProblemType[SortTask]):
  name = "Sort numbers"
  status= "done"
  signals = ("order the", "least to greatest", "greatest to least", "ascending", "descending", "in order", "sort",
             "arrange", "compare", "smallest to biggest", "biggest to smallest")
  sympy_function = "sorted()"
  returns = "BooleanTrue / BooleanFalse"
  example =  {"question": "Order the following numbers from least to greatest.",
        "problem": r"$\frac{1}{2}, 0.4, -\frac{1}{3}$",
        "solution": r"$-\frac{1}{3}, 0.4, \frac{1}{2}$",}
  wrong_example = {**example, "solution": r"$0.4, -\frac{1}{3}, \frac{1}{2}$"}


  def parse(self, question, problem, solution):
    #  for sorting: make a list of problem and solution, check that all numbers are in both, then sort problem and compare to solution
    if _VS.search(problem):
      cleaned = _VS.sub(",", problem)
    else:
      cleaned = ",".join(part for part in math_pieces(problem))
      
    numbers = [to_sympy(number) for number in split_answers(cleaned)]
    
    if not numbers or not all(isinstance(n, Expr) and n.is_number for n in numbers):
      raise CannotParse("sorting needs plain numbers")
    if len(numbers) < 2:
      raise CannotParse("sorting needs at least two numbers")

    answers, statements = split_comparison(solution)
    if not statements:
      answers = split_answers(solution)

    answers = [to_sympy(a) for a in answers]
    if len(answers) < 2:
      raise CannotParse("sorting needs at least two numbers")
    if not answers or not all(isinstance(a, Expr) and a.is_number for a in answers):
      raise CannotParse("the answer is not a list of plain numbers", close=True)
    return SortTask(numbers, answers, statements, _direction_in(question))
    

  def check(self, parsed):
    # sorting problems
    if not _same_number(parsed.numbers, parsed.answers):
      return Result(Status.MISMATCH, "The answer does not contain the same number as the problem")
    if parsed.comp_statements:
    # comparing problems
      truth = [to_sympy(statement) for statement in parsed.comp_statements]
      if not all(isinstance(t, BooleanAtom) for t in truth):
        return Result(Status.UNCHECKED, "could not tell whether the comparisons are true")
      if not all(truth):
        return Result(Status.MISMATCH, "a comparison in the answer is false")

      first, last = float(parsed.answers[0]), float(parsed.answers[-1])
      if parsed.sort_direction and (first <= last) != (parsed.sort_direction == "ascending"):
        return Result(Status.MISMATCH, f"the answer is in the opposite order to the required direction")
      return Result(Status.VERIFIED)

    if parsed.sort_direction is None or "":
      return Result(Status.UNCHECKED, "there is not sorting direction in the question")
    expected = sorted(parsed.numbers, key=float, reverse=parsed.sort_direction=="descending")
    if all(math.isclose(float(x), float(y)) for x, y in zip(expected, parsed.answers)):
      return Result(Status.VERIFIED)
    return Result(Status.MISMATCH, "the numbers are not in the required order")
    
      

# ======= Planning for types to implement later ==========
class Planned(ProblemType[None]):
  """A problem type that is not yet implemented in Prep-period's validation system.
  Questions that match it are reported as unchecked, never guess the type"""
  status = "considering"

  def parse(self, question, problem, solution):
    return CannotParse(f"{self.name} problems are not being checked by system yet")

  def check(self, parsed):
    return Result(Status.UNCHECKED, f"{self.name} problems are not being checked by system yet")




# ============================= the registry =================================
# The order matters as it gives priority to types that place higher
#  A more specific type goes before a general one
#  example of how this works: "Solve the inequalities" contains "solve", so Inequalities comes before Equations

REGISTRY: list[ProblemType] = [CheckGivenValue(),
                               Factoring(),
                               SortNumbers(),
                               SolvingInequalities(),
                               SolvingEquation(),
                               Simplify(),]

def candidates(question: str) -> list[ProblemType]:
  matching = [t for t in REGISTRY if t.matches(question)]
  return matching + [t for t in REGISTRY if t not in matching]


# =========== updating the csv file ======================
def registry_csv() -> str:
  """The registry as rows for the tracking sheet, so the sheet can always be regenerated from the code."""
  labels = {"done": "Done",
            "in_progress": "In progress",
            "considering": "Considering"}

  out = io.StringIO()
  writer = csv.writer(out)
  writer.writerow(["Problem Type", 
                   "Implement Status", 
                   "Signal terms/words in question",
                   "Json form (question, problem, solution)", 
                   "SymPy function to check", 
                   "Return type(from SymPy)"])

  for t in REGISTRY:
    writer.writerow([t.name, 
                     labels[t.status], 
                     "\n".join(f"{i}) {s}" for i, s in enumerate(t.signals, 1)),
                     "\n".join(f'"{k}": "{v}",' for k, v in (t.example or {}).items()),
                     t.sympy_function,
                     t.returns])
    return out.getvalue()

if __name__ == "__main__":
  print(registry_csv())
  

