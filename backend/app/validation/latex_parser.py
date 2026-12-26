from functools import lru_cache
import re


from sympy import And, Basic, I, Symbol
from lark import Tree
from sympy.core.function import AppliedUndef
from sympy.parsing.latex import parse_latex


# Create a search pattern to catch terms such as, x^2y or x^(-2)y 
# Those terms need to be adjusted before parsing
# this looks for (^2, ^10, or ^(-2)) followed directly by a letter 
# but it makes the \command letter part optional so \sin^2 won't get changed
_POWER_THEN_LETTER = re.compile(r"(?P<command>\\[a-zA-Z]+)?\^(?P<exponent>\{[^}]*\}|\([^)]*\)|\w)(?=\s*[a-zA-Z(\[])")

# If there are multiple answers, needs to separate them
# what separates several answers: ,   ;   \text{or}     \text{and}    \;    \,    or    and
_ANSWER_SEPARATOR = re.compile(r"\s*(?:,|;|\\text\{\s*(?: or|and)\s*\}|\\[;,]|\\q?uad|\\times(?![A-Za-z])|\b(?:or|and)\b)\s*")

#  The comparison signs of a conjunction, ie. -5 < x <= 5
_COMPARISON = re.compile(r"(\\(?:le|leq|ge|geq)(?![A-Za-z])|<|>)")
_WORD_AND = re.compile(r"\band\b")

# the regex here means: match zero or more characters, as long as they are not $
_MATH_IN_TEXT = re.compile(r"\$([^$]+)\$")

# Letters that normally name a function. f(4) is "f applied to 4", while x(x-1) is "x times (x-1)".
FUNCTION_NAMES = frozenset({"f", "g", "h"})


@lru_cache(maxsize=1024)
def to_sympy(text: str) -> Basic | None:
  """parse LaTex text to SymPy object, or None when we can't read it safely. """
  # first strip is any white space before and after string
  # strip($) is for taking away the $     last strip() is any extra space after removing $
  cleaned = text.strip().strip("$").strip()
  # if used, _look_like_words goes here
  if not cleaned or _looks_like_words(cleaned):
    return None
  chain = split_chain(cleaned)
  if chain is not None:
      parts = [to_sympy(piece) for piece in chain]
      return And(*parts) if all(part is not None for part in parts) else None
  try:
      parsed = parse_latex(_multiply_after_powers(cleaned), backend="lark")
  except Exception:
    return None

  reading = _pick_reading(parsed=parsed)
  if reading is None:
    return None
  return reading.subs(Symbol("i"), I)


def split_answers(text: str) -> list[str]:
  """'x =2 \\text{or} x = -3'  =>  ['x = 2', 'x = -3'];
      'x = \\pm 3'  => ['x = 3', 'x = -3']"""
  
  answers = []
  for part in _ANSWER_SEPARATOR.split(text):
    part = part.strip().strip("$").strip()
    if not part:
      continue
    if r"\pm" in part:
      var, value = part.split(r"\pm")
      answers.extend([f"{var}{value.strip()}", f"{var}-{value.strip()}"])
    else:
      answers.append(part)
  if len(answers) == 1:
    chain = split_chain(answers[0])
    if chain is not None:
      parts = [parse_latex(piece, backend="lark") for piece in chain]
      return And(*parts) if all(part is not None for part in parts) else None
  return answers


def question_variable(question: str) -> Symbol | None:
  """'Solve for $y$.'  =>  'Solve for y'"""
  symbols = [to_sympy(piece) for piece in _MATH_IN_TEXT.findall(question)]
  symbols = [s for s in symbols if isinstance(s, Symbol)]
  return symbols[0] if len(symbols) == 1 else None


def joins_with_and(text: str) -> bool:
  return bool(_WORD_AND(text))


def math_pieces(text: str) -> list[str]:
  """Check if a given value is a solution to an equation    -> ['var = value', 'statement']"""
  return [piece.strip() for piece in _MATH_IN_TEXT.findall(text)]

def split_comparison(text: str) -> tuple[list[str], list[str]] | None:
  pieces= [piece.strip() for piece in _COMPARISON.split(text.strip().strip("$").strip())]
  if pieces is None:
    return [], []
  statements = []
  for i in range(0, len(pieces) - 2, 2):
    sm = pieces[i] + pieces[i+1] + pieces[i+2]
    statements.append(sm)
  numbers_only = pieces[0::2]
  return numbers_only, statements

#  Rewrite conjunction of inequalities as two separate inequatlities
def split_chain(text: str) -> list[str] | None:
  """ '-5 < x < 5  becomes ['-5 < x', 'x < 5']'
    Only split inequalities with two signs."""
  #  pieces contain 5 parts: 2 constants, one variable, 2 signs
  #  _COMPARISON contains a capturing group => split() saves the matching patters, aka the signs as well
  pieces = [piece.strip() for piece in _COMPARISON.split(text)]
  if len(pieces) != 5:
    return None

  left, first_sign, variable, second_sign, right = pieces
  return [f"{left} {first_sign} {variable}", f"{variable} {second_sign} {right}"]

# -------Helper functions---------

#  to detect word problems and not flag terms with multiple letters such as 3xy
def _looks_like_words(text: str) -> bool:
  # "a word problem" would otherwise be read as a*o*r*w*d*... multiplied together.
  # Whole tokens only: a regex like [a-z]{2,} would wrongly flag 3xy (three letters-times-numbers).
  return r"\text" in text or any(t.isalpha() and len(t) > 2 for t in text.split())


#  implicit multiplication after exponent
def _multiply_after_powers(text: str) -> str:
  """x^2y -> x^2 \\cdot y   and  x^{10}y -> x^{10} \\cdot y"""
  def add_multiplication(match: re.Match[str]) -> str:
    if match.group("command"): 
      return match.group(0)
    return match.group(0) + r" \cdot "
  return _POWER_THEN_LETTER.sub(add_multiplication, text)


def _calls_a_named_function(reading) -> bool:
  return isinstance(reading, Basic) and any(call.func.__name__ in FUNCTION_NAMES for call in reading.atoms(AppliedUndef))


def _pick_reading(parsed) -> Basic | None:
  # For something like x(x-1), Lark returns a Tree holding every possible reading:
  # "x times (x-1)" and "the function x applied to (x-1)". Keep the sensible one.
  readings = parsed.children if isinstance(parsed, Tree) else [parsed]
  if any(_calls_a_named_function(r) for r in readings):
    # f(4) needs the definition of f, so we can't check it here
    return None

  sensible = [r for r in readings if isinstance(r, Basic) and not r.atoms(AppliedUndef)]
  unique = list(dict.fromkeys(sensible))
  return unique[0] if len(unique) == 1 else None
