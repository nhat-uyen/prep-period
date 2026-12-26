from dataclasses import dataclass

import pytest

from app.validation.latex_parser import split_answers, to_sympy
from app.validation.problem_types import REGISTRY, CannotParse, ProblemType, candidates, registry_csv
from app.validation.result import Result, Status
from app.validation.validate import validate_problem


def status(question, problem, solution):
    return validate_problem(question, problem, solution).status


# ---------- every type carries its own tests: no per-type boilerplate ----------
DONE = [t for t in REGISTRY if t.status == "done"]


@pytest.mark.parametrize("problem_type", DONE, ids=lambda t: t.name)
def test_the_example_of_every_finished_type_is_verified(problem_type):
    assert problem_type.example is not None, f"{problem_type.name} needs an example"
    assert validate_problem(**problem_type.example).status == Status.VERIFIED


@pytest.mark.parametrize("problem_type", DONE, ids=lambda t: t.name)
def test_the_wrong_example_of_every_finished_type_is_a_mismatch(problem_type):
    assert problem_type.wrong_example is not None, f"{problem_type.name} needs a wrong example"
    assert validate_problem(**problem_type.wrong_example).status == Status.MISMATCH


def test_names_are_unique_and_statuses_are_known():
    names = [t.name for t in REGISTRY]
    assert len(names) == len(set(names))
    assert {t.status for t in REGISTRY} <= {"done", "in_progress", "considering"}


# ---------- 1) the question picks the type ----------
@pytest.mark.parametrize("question, expected", [
    ("Solve the following linear inequalities.", "Solving Inequalities"),          # contains "solve", but inequalities come first
    ("Teacher Example: Solve and write the compound inequality for $|x| < 5$.", "Solving Inequalities"),
    ("Determine if the given value is a solution to the equation.", "Evaluate given values"),
    ("Solve the equation for $m$.", "Solving Equations"),
    ("Convert the equation to slope-intercept form and graph the line.", "Solving Equations"),
    ("Simplify the following polynomials.", "Simplify"),
    ("Compute the following integers.", "Simplify"),
    ("Factor each expression.", "Factoring"),
    ("Order the following set of numbers from greatest to least.", "Sort numbers"),
    ("Compare the three fractions", "Sort numbers"),
])
def test_the_question_decides_which_type_is_tried_first(question, expected):
    assert candidates(question)[0].name == expected

def test_a_question_with_no_signal_still_gets_every_type_as_a_fallback():
    assert [t.name for t in candidates("Do the following.")] == [t.name for t in REGISTRY]


# ---------- 2) and 3) parse, then check ----------
def test_the_given_value_type_checks_yes_and_no_answers():
    q = "Determine if the given value is a solution to the equation."
    assert status(q, "Check if $x=3$ is a solution to $2x + 1 = 7$", "Yes") == Status.VERIFIED
    assert status(q, "Check if $x=4$ is a solution to $2x + 1 = 7$", "No") == Status.VERIFIED
    assert status(q, "Check if $x=4$ is a solution to $2x + 1 = 7$", "Yes") == Status.MISMATCH
    assert status(q, "Check if $x=3$ is a solution to $x > 2$", "Yes") == Status.VERIFIED
    assert status(q, "Check if $x=3$ is a solution to $2x + 1 = 7$", "maybe") == Status.UNCHECKED

def test_the_math_can_override_the_question_when_the_shape_does_not_fit():
    # "solve" points at Equations, but this is an expression to evaluate, so the next type reads it
    assert status("Model and solve the expression using a number line.", "$3 + (-6)$", "$-3$") == Status.VERIFIED

def test_a_planned_type_is_reported_not_guessed_at():
    result = validate_problem("Factor the expression.", "x^2 - 5x + 6", "x^2 - 5x + 6")   # equal, but not factored!
    # the answer is not correct hence mismatch
    assert result.status == Status.MISMATCH
    assert "does not match" in result.reason

def test_the_reason_comes_from_the_type_that_looked_most_like_it():
    result = validate_problem("Solve.", "x + y < 5", "x < 5 - y")

    assert result.status == Status.UNCHECKED
    assert "which variable" in result.reason


# ---------- how a new type is added: one class, one line in the registry ----------
@dataclass(frozen=True)
class OppositeTask:
    number: object
    answer: object


class OppositeOfANumber(ProblemType[OppositeTask]):
    name = "Opposite of a number (example of a new type)"
    status = "done"
    signals = ("opposite of",)
    example = {"question": "Find the opposite of the number.", "problem": "$-5$", "solution": "$5$"}
    wrong_example = {**example, "solution": "$-5$"}

    def parse(self, question, problem, solution):
        number, answer = to_sympy(problem), to_sympy(solution)
        if number is None or answer is None:
            raise CannotParse("could not read the numbers")
        return OppositeTask(number, answer)

    def check(self, parsed):
        return Result(Status.VERIFIED) if parsed.answer == -parsed.number else Result(Status.MISMATCH, "not the opposite")


def test_a_new_type_needs_nothing_but_its_class_and_a_registry_line(monkeypatch):
    new_type = OppositeOfANumber()
    monkeypatch.setattr("app.validation.problem_types.REGISTRY", [new_type] + REGISTRY)

    assert validate_problem(**new_type.example).status == Status.VERIFIED
    assert validate_problem(**new_type.wrong_example).status == Status.MISMATCH


# ---------- sorting: the two kinds of answer seen in real lessons ----------
COMPARE = "Compare the three fractions"
ORDER_DOWN = "Order the following set of numbers from greatest to least."

def test_comparing_with_signs_is_checked_by_the_numbers_and_the_signs():
    problem = r"\frac{1}{2} \text{ vs } \frac{2}{3} \text{ vs } \frac{3}{4}"

    assert status(COMPARE, problem, r"\frac{1}{2} < \frac{2}{3} < \frac{3}{4}") == Status.VERIFIED
    assert status(COMPARE, problem, r"\frac{3}{4} > \frac{2}{3} > \frac{1}{2}") == Status.VERIFIED
    assert status(COMPARE, problem, r"\frac{3}{4} < \frac{2}{3} < \frac{1}{2}") == Status.MISMATCH      # signs say something false
    assert status(COMPARE, problem, r"\frac{1}{2} < \frac{2}{3} < \frac{4}{5}") == Status.MISMATCH      # a different number

def test_a_list_is_checked_against_the_direction_in_the_question():
    problem = r"$\frac{11}{10}, 1, \frac{13}{12}$"

    assert status(ORDER_DOWN, problem, r"$\frac{11}{10}, \frac{13}{12}, 1$") == Status.VERIFIED
    assert status("Order these from least to greatest.", problem, r"$1, \frac{13}{12}, \frac{11}{10}$") == Status.VERIFIED

def test_a_list_left_in_its_original_order_is_not_sorted():
    # this exact answer came from a generated lesson: it is just the problem copied, not sorted
    result = validate_problem(ORDER_DOWN, r"$\frac{11}{10}, 1, \frac{13}{12}$", r"$\frac{11}{10}, 1, \frac{13}{12}$")

    assert result.status == Status.MISMATCH
    assert "not in the required order" in result.reason

def test_a_missing_closing_dollar_sign_is_tolerated():
    assert to_sympy(r"$\frac{11}{10}") == to_sympy(r"\frac{11}{10}")

def test_the_answer_direction_must_match_the_question():
    problem = r"$3, 1, 2$"

    assert status("Order from least to greatest.", problem, "$3 > 2 > 1$") == Status.MISMATCH
    assert "not in the required order" in validate_problem("Order from least to greatest.", problem, "$3, 2, 1$").reason

def test_a_list_without_a_direction_is_not_guessed():
    result = validate_problem("Put these numbers in a row.", "$3, 1, 2$", "$1, 2, 3$")

    assert result.status == Status.UNCHECKED

@pytest.mark.parametrize("problem, solution", [
    ("$x, 2, 3$", "$2, 3, x$"),                       # not plain numbers
    ("$5$", "$5$"),                                   # nothing to sort
    ("$3 \\times 4$", "$12$"),                         # one number, not a list
])
def test_things_that_are_not_a_list_of_numbers_are_left_alone(problem, solution):
    assert validate_problem("Order from least to greatest.", problem, solution).status != Status.MISMATCH

def test_questions_about_sorting_find_the_sort_type():
    for question in (ORDER_DOWN, COMPARE, "Arrange the numbers in ascending order.", "Put the numbers in order."):
        assert candidates(question)[0].name == "Sort numbers", question

#  ---------- cases found by trying the first version of the sorting check ----------
UP, DOWN, CMP = "Order from least to greatest.", "Order from greatest to least.", "Compare the three fractions"
THIRDS = r"$\frac{1}{2}, \frac{2}{3}, \frac{3}{4}$"
FOURTHS = r"$\frac{2}{3}, \frac{3}{4}, \frac{4}{5}$"
p1 = "Sort: $0.01$, $\\frac{1}{100}$, $0.009$"
s1 = "$0.009$, $\\frac{1}{100}$, $0.01$"
@pytest.mark.parametrize("question, problem, solution, expected", [
    # wrong order: caught whatever kind of number it is (an old version only noticed when the kinds differed)
    (UP, THIRDS, r"$\frac{3}{4}, \frac{2}{3}, \frac{1}{2}$", Status.MISMATCH),
    (UP, FOURTHS, r"$\frac{4}{5}, \frac{3}{4}, \frac{2}{3}$", Status.MISMATCH),
    (UP, "$2, 3, 4$", "$4, 3, 2$", Status.MISMATCH),
    # the answer does not have the problem's numbers
    (UP, THIRDS, r"$\frac{1}{2}, \frac{2}{3}, \frac{4}{5}$", Status.MISMATCH),                  # a different number
    (UP, THIRDS, r"$\frac{1}{2}, \frac{2}{3}$", Status.MISMATCH),                                # one missing
    (UP, THIRDS, r"$\frac{1}{2}, \frac{2}{3}, \frac{3}{4}, \frac{3}{4}$", Status.MISMATCH),     # one repeated
    # the same number written another way is still the same number
    (UP, r"$0.5, \frac{1}{3}$", r"$\frac{1}{3}, \frac{1}{2}$", Status.VERIFIED),
    # wording
    ("Sort from smallest to biggest.", THIRDS, THIRDS, Status.VERIFIED),
    ("Compare and order from least to greatest.", THIRDS, THIRDS, Status.VERIFIED),
    # the answer written as a chain, whatever the question says
    (UP, THIRDS, r"$\frac{1}{2} < \frac{2}{3} < \frac{3}{4}$", Status.VERIFIED),
    (UP, THIRDS, r"$\frac{3}{4} > \frac{2}{3} > \frac{1}{2}$", Status.MISMATCH),               # true, but the wrong way round
    (CMP, r"\frac{1}{2} \text{ vs } \frac{2}{3}", r"\frac{1}{2}, \frac{2}{3}", Status.UNCHECKED),  # no direction anywhere
    (UP, p1, s1, Status.VERIFIED),
])
def test_sorting_cases(question, problem, solution, expected):
    assert status(question, problem, solution) == expected

def test_a_single_number_is_left_to_the_ordinary_check():
    assert status(UP, "$5$", "$5$") == Status.UNCHECKED          # sorting steps aside, Simplify agrees that 5 = 5


# ------------- test different types of factoring
def test_listing_all_factors_of_a_number():
    q = "List all positive factors of the following integers."
    assert status(q, "48", "1, 2, 3, 4, 6, 8, 12, 16, 24, 48") == Status.VERIFIED

def test_prime_factorization_problem():
    q = "Find the prime factorization of the following integers."
    assert status(q, "144", "$2^4 \\times 3^2$") == Status.VERIFIED
    assert status(q, "125", "$5^3$") == Status.VERIFIED
    assert status(q, "200", "$12^2$") == Status.MISMATCH

def test_sorting_with_decimal_numbers():
    q = "Order the following numbers from greatest to least."
    assert status(q, "Sort: $15.7, 15.77, 15.707, 15$", "$15.77, 15.707, 15.7, 15$",) == Status.VERIFIED

def test_compare_problem_with_vs():
    q = "Compare the following pairs of numbers using $<$, $>$, or $=$."
    assert status(q, "$7.12$ vs $7.1$", "$7.12 > 7.1$") == Status.VERIFIED
