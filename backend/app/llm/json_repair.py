"""Fix LaTex backlashes in model output so json.loads can read it.

In JSON a backlash starts an escape. LaTex is full of backlashes, so:
- \\f \\t \\b \\r \\n are value escapes, so "\\frac" silently turns into a form-feed + "rac" (no error, just corrupted text);
- everything else (\\( \\) \\left \\cdot ...) is an invalid escape and makes json.loads raise an error.

We read the text left to right, one backlash taken at a time, and double every backlash that is LaTex. 
Real JSON escapes are left alone."""

import re

# LaTeX commands starting with a letter that JSON treats as an escape (f, t, b, r, n)
_LATEX_CMDS = "|".join(sorted({
    # f
    "frac", "dfrac", "forall", "flat", "fbox",
    # t
    "times", "theta", "text", "textbf", "textit", "tan", "tau", "to", "top", "triangle", "therefore", "tilde", "tfrac", "textrm", "tanh", "thinspace",
    # b
    "beta", "bar", "binom", "boxed", "begin", "bigcup", "bigcap", "bullet", "because", "boldsymbol", "bot", "big", "bigg", "backlash",
    # r
    "rightarrow", "right", "rho", "rangle", "rfloor", "rceil", "rbrace", "rback",
    # n
    "neq", "ne", "nu", "nabla", "not", "notin", "ni", "neg", "nless", "ngtr", "nleq", "ngeq", "nmid", "ncong", "nsim", "nRightarrow", "nLeftarrow",
}, key=len, reverse=True))

# 1) \ngtr, \times, \frac12 ...: JSON accepts these but turns them into a newline, tab or form feed.
#    (?![A-Za-z]) ends the command name, so a digit may follow: \times4
#  look up words that contain LATEX_CMDS
_LOOKALIKE_ESCAPE = re.compile(rf"(?<!\\)\\(?=(?:{_LATEX_CMDS})(?![A-Za-z]))")

# 2) \sqrt, \cdot, \le, \{...: JSON refuses these ("Invalid \escape")
# Look up the terms that have a backlash in front but they are not json escapes bc they are LaTex notation
# exclude the correct json escape because they don't need to be fixed
_OTHER_LATEX_CMDS = re.compile(r'(?<!\\)\\(?![\\"/bfnrtu])')

# a damaged escape leaves behind: a form feed or backspace , or a tab/newline stuck to a lowercase word.
# look up words that can contain those escapes
#  \x08 = backspace (hexadecimal character code 08)
#  \x0c = form feed (hexadecimal character code 0C)
#  \t  = tab      \n = newline      \r = carriage return
_DAMAGE = re.compile(r"[\x08\x0c]|[\t\n\r](?=[a-z])")

def repair_latex_escapes(raw: str) -> str:
  """Double the single backlashes that belong to LaTex.
  Run on raw text before json.loads"""
  raw = _LOOKALIKE_ESCAPE.sub(r"\\\\", raw)
  return _OTHER_LATEX_CMDS.sub(r"\\\\", raw)


#  data can be any types: str, dict or list => we check the type first then decide what to do afterwards
def find_damaged_strings(data) -> list[str]:
  """After json.loads --- every string that still looks damaged which could be due to a command missing from LATEX_CMDS and OTHER_LATEX_CMDS"""
  if isinstance(data, str):
    return [data] if _DAMAGE.search(data) else []
  if isinstance(data, dict):
    data = list(data.values())
  if isinstance(data, list):
    # this is a nested list that recursively searches every item on the list
    return [found for item in data for found in find_damaged_strings(item)]
  return []