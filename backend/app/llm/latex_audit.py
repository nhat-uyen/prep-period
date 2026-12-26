import json
import re
import sqlite3
import sys
from collections import Counter

from app.llm.json_repair import find_damaged_strings

"""A diagnostic tool that scan the database to see 
if the model has written any LaTex document structure so we can clean those out. """

# To run this file -> python -m app.llm.latex_audit prep_period.db
# scan the database to see if the model is writing any 

_COMMAND = re.compile(r"\\([A-Za-z]+)")
_ENVIRONMENT = re.compile(r"\\begin\{([A-Za-z*]+)\}")

# What KaTeX (the math drawer in MathText) cannot draw. Checked with KaTeX 0.19.1.
# Text styling inside math is fine: \textbf \textit \underline \color \quad \newline \boxed \cancel ...
DOCUMENT_COMMANDS = frozenset({
    "documentclass", "usepackage", "maketitle", "tableofcontents", "chapter", "section", "subsection",
    "subsubsection", "paragraph", "item", "par", "noindent", "centering", "hfill", "vspace", "newpage",
    "clearpage", "label", "ref", "cite", "footnote", "caption", "includegraphics",
})
UNSUPPORTED_ENVIRONMENTS = frozenset({
    "itemize", "enumerate", "description", "tabular", "table", "figure", "document", "center",
    "verbatim", "minipage", "tikzpicture",
})


def _strings(data):
    """Every piece of text inside parsed JSON (dicts, lists and strings)."""
    if isinstance(data, str):
        yield data
    elif isinstance(data, dict):
        for value in data.values():
            yield from _strings(value)
    elif isinstance(data, list):
        for item in data:
            yield from _strings(item)


def count_commands(data) -> Counter:
    """How many times each LaTeX command (\\frac -> 'frac') appears."""
    counts: Counter = Counter()
    for text in _strings(data):
        counts.update(_COMMAND.findall(text))
    return counts


def find_unsupported(data) -> list[str]:
    """LaTeX document commands and environments that the page cannot draw, e.g. ['\\section', '\\begin{itemize}']."""
    found = set()
    for text in _strings(data):
        found.update(f"\\{name}" for name in _COMMAND.findall(text) if name in DOCUMENT_COMMANDS)
        found.update(f"\\begin{{{name}}}" for name in _ENVIRONMENT.findall(text) if name in UNSUPPORTED_ENVIRONMENTS)
    return sorted(found)


def _decode(value: str):
    """A JSON column holds text like '[{"a": "\\\\frac"}]': decode it to see the real backslashes."""
    if value[:1] in ("[", "{"):
        try:
            return json.loads(value)
        except ValueError:
            pass
    return value


def audit_database(path: str) -> Counter:
    """Count LaTeX commands in every text column of every table of a SQLite database."""
    counts: Counter = Counter()
    with sqlite3.connect(path) as db:
        tables = [row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")]
        for table in tables:
            for row in db.execute(f'SELECT * FROM "{table}"'):
                for value in row:
                    if isinstance(value, str):
                        counts += count_commands(_decode(value))
    return counts


def find_damaged_in_database(path: str) -> list[str]:
    """Rows saved with broken escape (a form feed, tab or newline where LaTex command should be)."""
    found: list[str] = []
    with sqlite3.connect(path) as db:
        tables = [row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")]
        for table in tables:
            cursor = db.execute(f'SELECT * FROM "{table}"')
            columns = [column[0] for column in cursor.description]
            for row in cursor:
                for column, value in zip(columns, row):
                    if isinstance(value, str):
                        found += [f"{table}.{column}: {text[:70]!r}" for text in find_damaged_strings(_decode(value))]
    return found


if __name__ == "__main__":
    counts = audit_database(sys.argv[1])
    for name, number in counts.most_common():
        flag = "   <-- KaTeX cannot draw this" if name in DOCUMENT_COMMANDS else ""
        print(f"{number:6}  \\{name}{flag}")

    damaged = find_damaged_in_database(sys.argv[1])
    print(f"\n{len(damaged)} damaged string(s)")
    for line in damaged[:20]:
        print(" ", line)