from typing import Literal


WordProblems = Literal["none", "included", "only"]

WORD_PROBLEMS_RULES: dict[str, str] ={
  "none": (
        "Problem mix: computation only.\n"
        'Every problem set has problem_type "computation" or "equation". Do not write word problems.'
    ),
    "included": (
            "Problem mix: computation and word problems.\n"
            "Warm-up and Guided Practice use computation problem sets only.\n"
            "In Independent Practice, include both computation problem sets and word_problem sets. "
            "For each type or strategy, write a computation set and a word_problem set, and keep the "
            "two kinds in separate problem sets."
        ),
    "only": (
        "Problem mix: word problems.\n"
        "This lesson is about using the skill to solve word problems, so it is a lesson of its own.\n"
        "In Warm-up, review the computation skill with computation problem sets.\n"
        'In every other section, every problem set has problem_type "word_problem".\n'
        "In Guided Practice, each teacher example shows how to find what the question asks, choose "
        "the operation based on the key mathematical terms appear in the word problems, write an expression, and solve.\n"
        "Each word problem tells a realistic or a bit exaggerated story that uses the skill and has one correct answer."
        "Answer for word problems must contain a number and the unit from the word problem."
    ),
}