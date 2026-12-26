import re

# One row per thing the model writes that we want written another way. To handle a new case: add a row (and a test).
# A key starting with a backslash is a LaTeX command. The others are plain symbols the model sometimes types.
SYMBOL_FIXES = {
    r"\leq": r"\le", 
    r"\geq": r"\ge",
    r"\ngtr": r"\le",     # "not greater than" is the same as "at most"
    r"\nless": r"\ge",    # "not less than" is the same as "at least"
    "<=": r"\le", 
    ">=": r"\ge", 
    "!=": r"\ne",
    "≤": r"\le", 
    "≥": r"\ge", 
    "≠": r"\ne", 
    "×": r"\times", 
    "÷": r"\div", 
    "·": r"\cdot", 
    "−": "-",
}

# LaTeX text styling outside math, written the way the page understands it (Markdown).
TEXT_STYLES = {"textbf": "**", "textit": "*", "emph": "*"}
_TEXT_STYLE = re.compile(r"\\(?P<style>" + "|".join(TEXT_STYLES) + r")\{(?P<content>[^{}]*)\}")

_PAREN_MATH = re.compile(r"\\\((?P<paren>.+?)\\\)", re.DOTALL)      # \( ... \)
_BRACKET_MATH = re.compile(r"\\\[(?P<bracket>.+?)\\\]", re.DOTALL)    # \[ ... \]
_MATH_SEGMENT = re.compile(r"(?P<math>(?<!\\)\$\$.+?(?<!\\)\$\$|(?<!\\)\$.+?(?<!\\)\$)", re.DOTALL)   # \$15 is money, not math
_OVER_ESCAPED = re.compile(r"\\{2,}(?=[A-Za-z])")                     # \\frac: one backslash too many


def _symbol_pattern(key: str) -> str:
    pattern = re.escape(key)
    return pattern + r"(?![A-Za-z])" if key.startswith("\\") else pattern   # \le must not match inside \left

_SYMBOLS = re.compile(r"(?P<symbols>" +"|".join(_symbol_pattern(k) for k in sorted(SYMBOL_FIXES, key=len, reverse=True))+ r")")


def _fix_symbol(match: re.Match[str]) -> str:
    found = match.group("symbols")
    fixed = SYMBOL_FIXES[found]
    return fixed if found.startswith("\\") else f" {fixed} "     # spaces, so x≤y becomes x \le y and not x \ley


def _fix_math_segment(match: re.Match[str]) -> str:
    segment = _OVER_ESCAPED.sub(lambda m: "\\", match.group("math"))
    fixed = _SYMBOLS.sub(_fix_symbol, segment)
    return re.sub(r" {2,}", " ", fixed)                          # 3 × 4 became 3  \times  4: tidy the spaces


def _markdown_styles(text: str) -> str:
    return _TEXT_STYLE.sub(lambda m: (
        f"{TEXT_STYLES[m.group("style")]}"
        f"{m.group("content")}"
        f"{TEXT_STYLES[m.group("style")]}")
        , text)


def normalize_math(text: str) -> str:
    """Math always between dollar signs and written one way; \\textbf outside math becomes Markdown bold."""
    text = _BRACKET_MATH.sub(lambda m: f"$${m.group("bracket").strip()}$$", text)
    text = _PAREN_MATH.sub(lambda m: f"${m.group("paren").strip()}$", text)

    pieces, last = [], 0
    for math in _MATH_SEGMENT.finditer(text):
        pieces.append(_markdown_styles(text[last:math.start()]))      # the words between the math
        pieces.append(_fix_math_segment(math))                         # the math itself
        last = math.end()
    pieces.append(_markdown_styles(text[last:]))
    return "".join(pieces)


def normalize_strings(data):
    """Apply normalize_math to every string inside parsed JSON (dicts, lists and text)."""
    if isinstance(data, str):
        return normalize_math(data)
    if isinstance(data, dict):
        return {key: normalize_strings(value) for key, value in data.items()}
    if isinstance(data, list):
        return [normalize_strings(item) for item in data]
    return data