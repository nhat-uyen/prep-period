#  For simplify expressions
#  equals or subtract the two expressions


from sympy import And, Or, S, Eq, Expr, FiniteSet, ratsimp, reduce_inequalities, solveset, Symbol, Rational
from sympy.core.relational import Relational

from app.validation.result import Result, Status

# Numbers to try in place of the letters (none of them is 0, 1 or -1, where fractions often break)
_SAMPLES = (Rational(2), Rational(3), Rational(5,2), Rational(7,3), Rational(-3, 2))


# ----Problem types: Simplify, reduce to lowest terms, write something as, express something as. multiply out
def check_simplify_types(problem: Expr, sol: Expr) -> Result:
  """True when problem - solution = 0
     False if problem - solution != 0"""
  same = ratsimp(problem) == sol[0]
  if same is True:
    return Result(Status.VERIFIED)
  if same is False:
    return Result(Status.MISMATCH, f"{sol} is incorrect")
  return Result(Status.UNCHECKED, "could not compare the two expressions")


# -----Problem types: solve for something
def check_equation(problem: Eq, values: list[Expr], variable: Symbol) -> Result:
  """Solve an equation: the answers must contain the the variable with its value"""
  # S.Reals = a set of all real numbers
  # S.Complexes = a set of all complex numbers 
  domain = S.Complexes if any(v.is_real is False for v in values) else S.Reals
  if domain == S.Reals:
    variable, (problem, *values) = make_real(variable, problem, *values)
  roots = solveset(problem, variable, domain)

  if not isinstance(roots, FiniteSet):
    return Result(Status.UNCHECKED, "could not list the solution")

  expected = list(roots)
  if len(values) != len(expected):
    return Result(Status.MISMATCH, f"equation has {len(expected)} solutions, ai model gives {len(values)}")


  for value in values:
    matches = [_same(root, value) for root in expected]       # matches is a list of True /False 
    if None in matches:
       return Result(Status.UNCHECKED, "could not compare check the ai model's answers")
    if True not in matches:
       return Result(Status.MISMATCH, f"{variable} = {value} is not a solution")
    expected.pop(matches.index(True))
  return Result(Status.VERIFIED)



def check_inequality(problem: Relational, solution: Relational | And | Or, variable: Symbol) -> Result:
   """Solve an inequality: both must describe the same set of numbers (answers joined by 'or' are already one Or)"""
   try:
      other_symbols = (problem.free_symbols | solution.free_symbols) - {variable}
      if other_symbols and not isinstance(problem, Or) and not isinstance(solution, Or):
         problem_parts = problem.args if isinstance(problem, And) else [problem]
         solution_parts = solution.args if isinstance(solution, And) else [solution]
         wanted = reduce_inequalities(problem_parts, variable)
         given = reduce_inequalities(solution_parts, variable)
      else:
         wanted, given = problem.as_set(), solution.as_set()
   except Exception:
      
      return Result(Status.UNCHECKED, "could not turn the inequality into a set of numbers")
  
   if wanted == given:
      return Result(Status.VERIFIED)
   return Result(Status.MISMATCH, f"solution set is {wanted}, ai model gives {given}")


# -------------- Helper functions --------------------
#  *things: accept any number of arguments -> * allows you to pass multiple arguments without putting them in a list
#  added the condition if thing is a list
def make_real(variable: Symbol, *things):
  """Tell SymPy every letter is a real number, or it refuses to list solutions like y = 7 -3x"""
  symbols = {variable}.union(*(item.free_symbols for thing in things 
                               for item in (thing if isinstance(thing, list) else [thing])))

  swap = {s: Symbol(s.name, real=True) for s in symbols}

  return swap[variable], [[item.subs(swap) for item in thing] 
                          if isinstance(thing, list) else thing.subs(swap) for thing in things]


def _same(a: Expr, b: Expr) -> bool | None:
    """True / False when we can tell whether two expressions are equal, else None."""
    try:
        result = a.equals(b)
    except Exception:
        result = None
    #  For answer from solving for y in problems like converting to slope-intercept form 
    #  If the rhs is not written the same, 
    if result is None and _differ_somewhere(a, b):    # SymPy gave up, but we found a case where they differ
        return False
    return result

#  plug in a couple of numbers to check wether the expressions are equal when _same cannot tell if they are equal
def _differ_somewhere(a: Expr, b: Expr) -> bool:
    """Try a few numbers for the letters. One clear difference proves the expressions are not equal."""
    letters = sorted(a.free_symbols | b.free_symbols, key=str)
    for shift in range(len(_SAMPLES)):
        point = {letter: _SAMPLES[(i + shift) % len(_SAMPLES)] for i, letter in enumerate(letters)}
        try:
            difference = complex((a - b).subs(point).evalf())
        except (TypeError, ValueError):               # not defined at this point (division by zero)
            continue
        if abs(difference) > 1e-9:
            return True
    return False