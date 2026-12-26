from app.models.lesson import ActivityCreate, LessonResponse, Problem, ProblemSet
from app.services.lesson_service import validate_solutions
from app.validation.result import Status


def make_lesson(*problem_sets: ProblemSet) -> LessonResponse:
    return LessonResponse(title="Validation lesson",
                          activities=[ActivityCreate(problem_sets=list(problem_sets)),],
    )


def test_verified_and_mismatched_solutions_are_assigned_to_their_problems():
    lesson = make_lesson(
        ProblemSet(
            problem_type="equation",
            question="Solve for $x$.",
            problems=[
                Problem(problem="3x = 12", solution="x = 4"),
                Problem(problem="3x = 12", solution="x = 5"),
            ],
        )
    )

    validate_solutions(lesson)

    problems = lesson.activities[0].problem_sets[0].problems
    assert problems[0].validation.status == Status.VERIFIED
    assert problems[1].validation.status == Status.MISMATCH


def test_word_problem_solutions_are_marked_unchecked():
    lesson = make_lesson(ProblemSet(problem_type="word_problem", question="How many apples?", 
                                    problems=[Problem(problem="Maria has 3 bags with 4 apples each.", solution="12 apples",)],
                                    ))

    validate_solutions(lesson)

    validation = lesson.activities[0].problem_sets[0].problems[0].validation
    assert validation.status == Status.UNCHECKED
    assert "word problems" in validation.reason


def test_problem_sets_with_the_same_question_are_both_validated():
    lesson = make_lesson(
        ProblemSet(
            problem_type="equation",
            question="Solve for $x$.",
            problems=[Problem(problem="x^2 - 5x + 6 = 0", solution="x = 2, x = 3")],
        ),
        ProblemSet(
            problem_type="equation",
            question="Solve for $x$.",
            problems=[Problem(problem="x^2 - 5x + 6 = 0", solution="x = 2")],
        ),
    )

    validate_solutions(lesson)

    statuses = [
        problem_set.problems[0].validation.status
        for problem_set in lesson.activities[0].problem_sets
    ]
    assert statuses == [Status.VERIFIED, Status.MISMATCH]


def test_missing_problem_or_solution_is_unchecked():
    lesson = make_lesson(
        ProblemSet(problem_type="equation", question="Solve for $x$.",
            problems=[
                Problem(problem="3x = 12", solution=None),
                Problem(problem=None, solution="x = 4"),
            ],
        )
    )

    validate_solutions(lesson)

    for problem in lesson.activities[0].problem_sets[0].problems:
        assert problem.validation.status == Status.UNCHECKED
        assert "missing" in problem.validation.reason
