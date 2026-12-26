import pytest

from app.validation.latex_parser import question_variable, split_answers, to_sympy
from app.validation.result import Status
from app.validation.validate import validate_problem


def status(question, problem, solution):
    return validate_problem(question, problem, solution).status


# ---------- reading LaTeX ----------
def test_dollar_signs_are_stripped():
    assert to_sympy("$3x = 12$") == to_sympy("3x = 12")

def test_x_times_bracket_is_multiplication_not_a_function():
    assert str(to_sympy("x(x-1)")) == "x*(x - 1)"

def test_i_is_the_imaginary_unit():
    assert to_sympy("i^2") == -1

def test_unreadable_text_gives_none():
    assert to_sympy(r"3 \times \square = 18") is None

def test_split_answers():
    assert split_answers(r"x = 2 \text{ or } x = -3") == ["x = 2", "x = -3"]
    assert split_answers("x = 2, x = -3") == ["x = 2", "x = -3"]
    assert split_answers(r"x = \pm 3") == ["x = 3", "x = -3"]
    assert split_answers("$x = 4$") == ["x = 4"]
    assert split_answers(r"$2^3 \times 5^2$") == ["2^3", "5^2"]

def test_variable_comes_from_the_question():
    assert str(question_variable("Your Turn: Solve for $y$.")) == "y"
    assert question_variable("Solve for the missing number.") is None


# ---------- evaluate / simplify / expand / factor ----------
@pytest.mark.parametrize("problem, solution", [
    (r"$5 + (-2)$", "$3$"),
    (r"$\frac{2}{5} + \frac{1}{10}$", r"$\frac{1}{2}$"),
    (r"$-5 + 2 - 3$", "$-6$"),
    (r"\sqrt{50}", r"5\sqrt{2}"),
    ("(x-2)(x-3)", "x^2 - 5x + 6"),
    # ("x^2 - 4", "(x-2)(x+2)"), -> factoring problems
    (r"\frac{x^2-1}{x-1}", "x+1"),
    ("(2+3i)(1-i)", "5 + i"),
    ("x(x-1)", "x^2 - x"),
    (r"\frac{5x+35}{x^2-49}", r"\frac{5}{x-7}"),
    (r"(\frac{-n^3}{7})^2", r"\frac{n^6}{49}")
])
def test_equal_answers_are_verified(problem, solution):
    assert status("Simplify.", problem, solution) == Status.VERIFIED

@pytest.mark.parametrize("problem, solution", [
    ("$4 - 8$", "$4$"),
    ("(x-2)(x-3)", "x^2 + 5x + 6"),
])
def test_different_answers_are_mismatches(problem, solution):
    assert status("Simplify.", problem, solution) == Status.MISMATCH


# ---------- solve equations ----------
@pytest.mark.parametrize("problem, solution", [
    ("$3x = 12$", "$x = 4$"),
    ("$-5x = 25$", "$x = -5$"),
    (r"$y \div (-2) = 8$", "$y = -16$"),
    ("3x = 12", "4"),                                         # bare answer
    ("x^2 - 5x + 6 = 0", "x = 2, x = 3"),
    ("x^2 - 5x + 6 = 0", r"x = 2 \text{ or } x = 3"),
    ("x^2 = 9", r"x = \pm 3"),
    (r"\frac{x+1}{x-2} = 3", "x = 3.5"),
    (r"|x - 3| = 5", "x = 8, x = -2"),
    ("x^2 + 1 = 0", r"x = \pm i"),
    ("3x + y = 7", "y = 7 - 3x"),
    (r"2x - 4y = 8", r"y = \frac{1}{2}x - 2"),
    (r"x + 2y = 6", r"y = -\frac{1}{2}x + 3"),
])
def test_correct_solutions_are_verified(problem, solution):
    assert status("Solve for $x$.", problem, solution) == Status.VERIFIED

@pytest.mark.parametrize("problem, solution", [
    ("3x = 12", "x = 5"),
    ("x^2 - 5x + 6 = 0", "x = 2"),                            # missing a solution
    ("x^2 - 5x + 6 = 0", "x = 2, x = 4"),
    (r"3x - 5y = 15", r"y = \frac{3}{5}x + 3"),
])
def test_wrong_or_incomplete_solutions_are_mismatches(problem, solution):
    assert status("Solve.", problem, solution) == Status.MISMATCH

def test_extraneous_root_is_caught():
    # x = 2 makes the bottom zero, so the only real answer is x = -1... check both
    assert status("Solve.", r"\frac{x^2-4}{x-2} = 0", "x = -2") == Status.VERIFIED
    assert status("Solve.", r"\frac{x^2-4}{x-2} = 0", "x = -2, x = 2") == Status.MISMATCH

def test_question_names_the_variable_when_the_answer_is_bare():
    assert status("Solve for $y$.", "3x + y = 7", "7 - 3x") == Status.VERIFIED
    assert status("Solve.", "3x + y = 7", "7 - 3x") == Status.UNCHECKED


# ---------- inequalities ----------
def test_inequalities():
    assert status("Solve.", "2x + 3 < 7", "x < 2") == Status.VERIFIED
    assert status("Solve.", "2x + 3 < 7", "x < 3") == Status.MISMATCH

def test_solving_inequalities_for_y():
    assert status("Solve for $y$.", r"3x - 2y \ge - 4", r"y \le 2 + \frac{3}{2}x") == Status.VERIFIED


# ---------- honest "unchecked" ----------
@pytest.mark.parametrize("problem, solution", [
    (r"3 \times \square = 18", "6"),
    ("Maria has 3 bags with 4 apples each. How many apples?", "12 apples"),
    ("3x = 12", "the answer is four"),
])
def test_things_we_cannot_read_are_unchecked(problem, solution):
    assert status("Solve.", problem, solution) == Status.UNCHECKED


# ---------- several letters in one term (x^2y) ----------
from app.validation.latex_parser import _multiply_after_powers


@pytest.mark.parametrize("text, expected", [
    ("x^2y", r"x^2 \cdot y"),
    ("4x^2y + 3xy^2", r"4x^2 \cdot y + 3xy^2"),
    ("x^{10}y", r"x^{10} \cdot y"),
    ("x^2 y^3", r"x^2 \cdot  y^3"),
    ("x^2 + 1", "x^2 + 1"),             # nothing to fix
    (r"\sin^2 x", r"\sin^2 x"),         # sin squared of x is not sin^2 times x
])
def test_a_multiplication_sign_is_added_after_a_power(text, expected):
    assert _multiply_after_powers(text) == expected

def test_terms_with_several_letters_are_read():
    assert to_sympy("4x^2y + 3xy^2") == to_sympy(r"4x^2 \cdot y + 3xy^2")

@pytest.mark.parametrize("problem, solution", [
    ("4x^2y + 3xy^2 - 2x^2y + 5xy^2", "2x^2y + 8xy^2"),
    ("7a^2b + 2ab^2 - 3a^2b + 4ab^2", "4a^2b + 6ab^2"),
    ("x^3y + 5xy^3 - 2x^3y + 3xy^3", "-x^3y + 8xy^3"),
])
def test_polynomials_with_several_variables(problem, solution):
    assert status("Simplify.", problem, solution) == Status.VERIFIED

def test_a_wrong_multi_variable_answer_is_caught():
    assert status("Simplify.", "4x^2y + 3xy^2 - 2x^2y + 5xy^2", "2x^2y + 8x^2y") == Status.MISMATCH


# ---------- the regex-based helpers ----------
def test_nested_braces_in_an_exponent_are_left_unchanged_so_the_problem_is_unchecked():
    # x^{x^{2}}y is too unusual for the regex; leaving it alone gives "unchecked", never a wrong answer
    assert _multiply_after_powers("x^{x^{2}}y") == "x^{x^{2}}y"
    assert to_sympy("x^{x^{2}}y") is None

def test_letters_next_to_numbers_are_not_mistaken_for_words():
    assert to_sympy("3xy") == to_sympy(r"3 \cdot x \cdot y")

def test_answers_can_be_separated_in_every_common_way():
    for text in ["x = 2, x = 3", "x = 2; x = 3", r"x = 2 \text{ or } x = 3",
                 r"x = 2 \text{and} x = 3", r"x = 2 \; x = 3", "$x = 2$, $x = 3$"]:
        assert split_answers(text) == ["x = 2", "x = 3"], text

def test_the_question_variable_ignores_text_without_dollars():
    assert str(question_variable("Teacher Example: Solve for $x$.")) == "x"
    assert question_variable("Solve both $x$ and $y$.") is None      # two variables: can't tell


# ---------- powers written with brackets: x^(-2)y ----------
@pytest.mark.parametrize("text", ["x^(-2)y", "x^(-2) y", "x^{-2}y"])
def test_a_negative_power_followed_by_a_letter(text):
    assert to_sympy(text) == to_sympy(r"y \cdot x^{-2}")

def test_a_power_in_brackets_followed_by_a_letter():
    assert to_sympy("3x^(2)y + 1") == to_sympy(r"3 \cdot x^{2} \cdot y + 1")

def test_brackets_after_a_power_are_checked_like_any_other_expression():
    assert status("Simplify.", "x^(-2)y", r"\frac{y}{x^2}") == Status.VERIFIED
    assert status("Simplify.", "x^(-2)y", r"\frac{x^2}{y}") == Status.MISMATCH


# ---------- when SymPy cannot decide, a counter-example still proves "not equal" ----------
def test_a_counter_example_proves_two_expressions_differ():
    from sympy import symbols
    x, y = symbols("x y")
    assert (y / x**2).equals(x**2 / y) is None      # SymPy alone gives no answer here ...
    assert status("Simplify.", "y/x^2", "x^2/y") == Status.MISMATCH    # ... but x=2, y=3 gives 3/4 vs 4/3

def test_equal_expressions_are_still_not_called_different():
    assert status("Simplify.", r"\frac{x^2-4}{x-2}", "x+2") == Status.VERIFIED


# ---------- function notation f(x) is not multiplication ----------
@pytest.mark.parametrize("text", ["f(4)", "f(x) = 2x + 3", "g(x) = x^2", "h(a + 1)"])
def test_function_notation_is_not_read_as_multiplication(text):
    assert to_sympy(text) is None

def test_a_problem_that_needs_a_function_definition_is_unchecked_not_wrong():
    assert status("Find f(4) if f(x) = 2x + 3.", "f(4)", "11") == Status.UNCHECKED

def test_x_times_a_bracket_is_still_multiplication():
    assert str(to_sympy("x(x-1)")) == "x*(x - 1)"
    assert str(to_sympy("a(b+2)")) == "a*(b + 2)"


# ---------- \quad between answers ----------
@pytest.mark.parametrize("text", [r"x = 2 \quad x = 3"])
def test_quad_spacing_can_separate_answers(text):
    assert split_answers(text) == ["x = 2", "x = 3"]

def test_two_answers_separated_by_quad_are_checked():
    assert status("Solve.", "x^2 - 5x + 6 = 0", r"x = 2 \quad x = 3") == Status.VERIFIED
    assert status("Solve.", "x^2 - 5x + 6 = 0", r"x = 2 \quad x = 4") == Status.MISMATCH


# ---------- the numbers tried in place of letters ----------
def test_different_letters_get_different_numbers_and_never_just_0_or_1():
    from sympy import symbols
    from app.validation.math_checkers import _differ_somewhere
    x, y = symbols("x y")

    assert _differ_somewhere(x / y, y / x)                 # equal if x and y were the same number
    assert _differ_somewhere(x, x**2)                      # equal at 0 and at 1
    assert _differ_somewhere(x, x**3)                      # equal at 0, 1 and -1
    assert not _differ_somewhere((x - 2) * (x + 2), x**2 - 4)    # really equal: no counter-example exists
    assert _differ_somewhere(1 / (x - 1), 1 / (x - 1) + 1)       # a point where it divides by zero is skipped, not fatal


# ---------- _same: SymPy's answer first, our counter-example search second ----------
@pytest.mark.parametrize("make_pair", [
    lambda x, y: (y / x**2, x**2 / y),
    lambda x, y: (x / y, y / x),
])
def test_sympy_gives_up_but_a_counter_example_settles_it(make_pair):
    from sympy import symbols
    from app.validation.math_checkers import _same
    a, b = make_pair(*symbols("x y"))

    assert a.equals(b) is None          # SymPy alone: "can't tell"
    assert _same(a, b) is False         # with the number search: "different"

def test_the_answer_does_not_depend_on_which_way_sympy_leans():
    # SymPy's equals() uses random numbers: for sqrt(x**2) vs x it says False on some runs and None on others.
    # Either way the number search must end up at "different" (x = -3/2 gives 3/2 against -3/2).
    from sympy import sqrt, symbols
    from app.validation.math_checkers import _same
    x = symbols("x")

    for _ in range(15):
        assert _same(sqrt(x**2), x) is False

def test_when_sympy_can_tell_its_answer_is_used():
    from sympy import symbols
    from app.validation.math_checkers import _same
    x = symbols("x")

    assert _same((x - 2) * (x + 2), x**2 - 4) is True

# ---------- chains (-5 < x < 5), plain "or", and absolute value inequalities ----------
from sympy import And

@pytest.mark.parametrize("text", ["-5 < x < 5", r"-3 \le x \le 3", r"1 \leq x < 4", "$$-2 < x < 4$$"])
def test_a_chain_of_comparisons_is_read_as_both_at_once(text):
    assert isinstance(to_sympy(text), And)

def test_a_chain_is_the_same_as_its_two_halves():
    assert to_sympy("-5 < x < 5") == And(to_sympy("-5 < x"), to_sympy("x < 5"))

def test_other_numbers_of_comparison_signs_are_not_a_chain():
    assert to_sympy("x < 5") is not None and not isinstance(to_sympy("x < 5"), And)
    assert to_sympy("1 < x < 2 < 3") is None

def test_plain_or_and_and_separate_answers():
    assert split_answers("$x < 2$ or $x > 6$") == ["x < 2", "x > 6"]
    assert split_answers("x = 2 and x = 3") == ["x = 2", "x = 3"]
    assert split_answers("x = 2 or x = 3, x = 4") == ["x = 2", "x = 3", "x = 4"]


ABSOLUTE_VALUE_LESSON = [
    # problem, solution, expected
    ("|x| = 5", "$x = 5$ or $x = -5$", Status.VERIFIED),
    ("|x - 2| = 3", "$x = 5$ or $x = -1$", Status.VERIFIED),
    ("|x| < 5", "$-5 < x < 5$", Status.VERIFIED),
    (r"|x| \le 3", r"$-3 \le x \le 3$", Status.VERIFIED),
    ("|2x - 1| < 5", "$-2 < x < 3$", Status.VERIFIED),
    ("|x - 4| > 2", "$x < 2$ or $x > 6$", Status.VERIFIED),
    ("|2x + 1| > 5", "$x < -3$ or $x > 2$", Status.VERIFIED),
    ("|x - 1| < 3", "$$-2 < x < 4$$", Status.VERIFIED),
    (r"|3x + 2| \le 10", r"$-4 \le x \le 2$", Status.MISMATCH),          # should end at 8/3
    (r"|4x - 3| \le 5", r"$-1 \le x \le 2$", Status.MISMATCH),           # should start at -1/2
    ("|2x + 3| > 7", "$x < 2$ or $x > 2$", Status.MISMATCH),             # should be x < -5 or x > 2
]

@pytest.mark.parametrize("problem, solution, expected", ABSOLUTE_VALUE_LESSON)
def test_the_absolute_value_lesson(problem, solution, expected):
    assert status("Solve the following absolute value inequalities.", problem, solution) == expected

def test_a_mismatch_shows_both_sets_of_numbers():
    result = validate_problem("Solve.", r"|3x + 2| \le 10", r"-4 \le x \le 2")

    assert "8/3" in result.reason

def test_two_inequalities_joined_by_and_are_not_guessed_at():
    assert status("Solve.", "|x| < 5", "x > -5 and x < 5") == Status.VERIFIED

def test_an_inequality_with_two_letters_is_unchecked():
    assert status("Solve.", "x + y < 5", "x < 5 - y") == Status.UNCHECKED

def test_an_inequality_sympy_cannot_convert_to_a_set_is_unchecked():
    assert status("Solve for $x$.", r"\sin(x) > 0", "x > 0") == Status.UNCHECKED
