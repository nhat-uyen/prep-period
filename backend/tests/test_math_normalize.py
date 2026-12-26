import pytest

from app.llm.math_normalizer import normalize_math, normalize_strings



@pytest.mark.parametrize("text, expected", [
    (r"\(x + 1\)", "$x + 1$"),
    (r"Solve \( 3x = 12 \) for \(x\).", "Solve $3x = 12$ for $x$."),
    (r"\[x^2 - 4\]", "$$x^2 - 4$$"),
    (r"\(\frac{1}{2}\)", r"$\frac{1}{2}$"),
    ("$x + 1$", "$x + 1$"),                      # already in dollar signs: untouched
    ("no math here", "no math here"),
    (r"$a$ and \(b\)", "$a$ and $b$"),
])
def test_math_is_written_between_dollar_signs(text, expected):
    assert normalize_math(text) == expected


def test_every_string_in_a_lesson_is_normalized_and_other_values_are_kept():
    lesson = {"title": r"Use \(x\)", "activities": [{"name": "Warm up", "minutes": 8, "tips": [r"\[y\]", "ok"]}], "done": None}

    assert normalize_strings(lesson) == {
        "title": "Use $x$",
        "activities": [{"name": "Warm up", "minutes": 8, "tips": ["$$y$$", "ok"]}],
        "done": None,
    }


def test_normalizing_twice_changes_nothing_more():
    once = normalize_math(r"\(x\) and \[y\]")
    assert normalize_math(once) == once


# ---------- one notation for symbols ----------
@pytest.mark.parametrize("text, expected", [
    (r"$x \leq 4$", r"$x \le 4$"),
    (r"$x \ngtr 4$", r"$x \le 4$"),
    (r"$x \nless 4$", r"$x \ge 4$"),
    ("$x<=4$", r"$x \le 4$"),
    ("$x≤y$", r"$x \le y$"),                         # a space, or \le would swallow the y
    ("$3 × 4 ÷ 2$", r"$3 \times 4 \div 2$"),
    ("$5 − 2$", "$5 - 2$"),
    (r"$\left( x \right) \leq 4$", r"$\left( x \right) \le 4$"),   # \left is not touched by the \le fix
    (r"$x \leqslant 4$", r"$x \leqslant 4$"),        # a different symbol: leave it
    (r"\(x ≥ 2\)", r"$x \ge 2$"),                    # delimiters and symbols in one go
])
def test_symbols_inside_math_are_written_one_way(text, expected):
    assert normalize_math(text) == expected

def test_text_outside_math_is_left_alone():
    text = "Use ≤ or ≥ here, and write 3 × 4 as $3 × 4$."
    assert normalize_math(text) == r"Use ≤ or ≥ here, and write 3 × 4 as $3 \times 4$."

def test_symbol_fixes_are_idempotent():
    once = normalize_math(r"$x ≤ 4$ and \(y \ngtr 2\)")
    assert normalize_math(once) == once


# ---------- safety nets for what a prompt full of doubled backslashes can teach ----------
@pytest.mark.parametrize("text, expected", [
    (r"$\\frac{1}{2}$", r"$\frac{1}{2}$"),                    # one backslash too many
    (r"$\\\\frac{1}{2}$", r"$\frac{1}{2}$"),                  # three too many
    (r"$a \\ b$", r"$a \\ b$"),                               # a real line break (space after it): untouched
    (r"$\frac{1}{2}$", r"$\frac{1}{2}$"),                     # already right
])
def test_commands_with_too_many_backslashes_are_collapsed(text, expected):
    assert normalize_math(text) == expected

def test_money_is_not_mistaken_for_math():
    text = r"It costs \$15 × 3, or \$45."
    assert normalize_math(text) == text                       # the × stays: this is not between math dollar signs

def test_math_next_to_money_is_still_found():
    assert normalize_math(r"A \$5 ticket and $3 × 4$ seats") == r"A \$5 ticket and $3 \times 4$ seats"


# ---------- LaTeX text styling outside math becomes Markdown ----------
@pytest.mark.parametrize("text, expected", [
    (r"Remember to \textbf{subtract} first.", "Remember to **subtract** first."),
    (r"This is \textit{key} and \emph{important}.", "This is *key* and *important*."),
    (r"$\textbf{x}$ stays, but \textbf{this} does not", r"$\textbf{x}$ stays, but **this** does not"),   # inside math KaTeX draws it
    (r"\textbf{a $\frac{1}{2}$}", r"\textbf{a $\frac{1}{2}$}"),                                       # nested braces: left alone
    ("No styling here", "No styling here"),
])
def test_text_styling_commands_become_markdown(text, expected):
    assert normalize_math(text) == expected