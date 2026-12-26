"""Example lesson shown to the model inside the prompt.

One example activity per section. build_example() picks the ones the teacher
chose, so the example always matches what we are asking for.

It is a Python dict (not JSON typed into the prompt) so that:
  1. there are no {{ }} to double in an f-string,
  2. tests can validate it against the real Pydantic models,
  3. json.dumps() turns each LaTeX backslash into two (\\frac -> \\\\frac),
     which is exactly how the model has to write it inside JSON.
"""
import copy

from app.llm.prompts.sections import SectionSpec

_TOP_LEVEL = {
    "title": "Adding Fractions with Unlike Denominators",
    "objectives": [
        "Students will find a common denominator by using least common multiple or common factors",
        "Students will add fractions with unlike denominators",
    ],
    "prior_knowledge": ["Equivalent fractions", "Multiples of whole numbers"],
    "materials": ["Whiteboard", "Fraction strips"],
}

# "name" and "duration_minutes" are filled in by build_example().
# Lesson that introduces a new computation skill gets all computation problems 
EXAMPLE_ACTIVITIES: dict[str, dict] = {
    "warm_up": {
        "name": "",
        "duration_minutes": 0,
        "teacher_actions": ["Pose each problem and have students simplify on mini whiteboards"],
        "teacher_prompts": ["What number divides both the top and the bottom?"],
        "look_fors": ["Students divide the top and the bottom by the same number"],
        "teacher_notes_prompts": ["Which students need a reminder about equivalent fractions?"],
        "problem_sets": [
            {
                "problem_type": "computation",
                "question": "Simplify the fractions.",
                "instructions": "Divide the top and the bottom by the same number.",
                "problems": [
                    {"problem": r"\frac{6}{8}", 
                     "solution": r"\frac{3}{4}", 
                     "explanation": r"Dividing the top and the bottom by the 2 to get $\frac{3}{4}$"},
                    {"problem": r"\frac{4}{12}", 
                     "solution": r"\frac{1}{3}", 
                     "explanation": r"Dividing the top and the bottom by 4 to get $\frac{1}{3}$"},
                ],
                "skills": ["equivalent fractions"],
                "difficulty": "easy",
            }
        ],
    },
    "guided_practice": {
        "name": "",
        "duration_minutes": 0,
        "teacher_actions": ["Model each example, then have students try the paired problem"],
        "teacher_prompts": ["What number do both denominators divide into?"],
        "look_fors": ["Students rewrite both fractions before adding"],
        "teacher_notes_prompts": ["Which students added the denominators?"],
        "problem_sets": [
            {
                "problem_type": "computation",
                "question": "Teacher example: Add the fractions.",
                "instructions": "Find a common denominator first, then add the numerators.",
                "notes": [
                    {"type": "definition",
                     "content": "A common denominator is a mutiple of both denominators."},
                     {"type": "formula", "content": r"\frac{a}{b} + \frac{c}{d} = \frac{a*d + b*c}{b*d}"},
                     {"type": "important", "content": "Always simplify your final answer."},
                ],
                "problems": [{
                    "problem": r"\frac{1}{2} + \frac{1}{3}",
                    "solution": r"\frac{5}{6}", 
                    "explanation": "Rewrite each fraction with the same denominator, then add the tops."}],
                "skills": ["common denominators", "adding fractions"],
                "difficulty": "easy",
            },
            {
                "problem_type": "computation",
                "question": "Your turn: Add the fractions:",
                "instructions": "Find a common denominator first, then add the numerators.",
                "problems": [{
                    "problem": r"\frac{1}{4} + \frac{2}{3}", 
                    "solution": r"\frac{11}{12}", 
                    "explanation": "Rewrite each fraction with the same denominator, then add the tops."}],
                "skills": ["common denominators", "adding fractions"],
                "difficulty": "medium",
            },
        ],
    },
    "independent_practice": {
        "name": "",
        "duration_minutes": 0,
        "teacher_actions": ["Monitor students and note which strategies they use"],
        "teacher_prompts": ["How did you choose your common denominator?"],
        "look_fors": ["Students check that the answer is in simplest form"],
        "teacher_notes_prompts": ["Who is ready for a harder problem?"],
        "problem_sets": [
            {
                "problem_type": "computation",
                "question": "Add the fractions",
                "instructions": "Can we add the numerators when the denominators are different? If not, how do we make the denominators the same?",
                "problems": [
                    {"problem": r"\frac{1}{3} + \frac{1}{7}", 
                     "solution": r"\frac{10}{21}",
                     "explanation": (
                            r"Prime factor of 3 is 3. Prime factor of 7 is 7. "
                            r"Gather all factors of both numbers and for common factors, take the largest one. "
                            r"No common factor between these. "
                            r"Gathered factors: 3, 7 => least common denominator: $3 * 7 = 21$. "
                            r"Convert $\frac{1}{3}$ to $\frac{7}{21}$; $\frac{1}{7}$ to $\frac{3}{21}$. "
                            r"Now the fractions have the same denominator, add their numerators: $7 + 3 = 10$, "
                            r"so the answer is $\frac{10}{21}$."
                        )
                    },
                    {"problem": r"\frac{1}{2} + \frac{5}{9}", 
                     "solution": r"\frac{19}{18}",
                     "explanation": (
                            r"Prime factor of 2 is 2. Prime factors of 9 are 3, 3. "
                            r"Gather all factors of both numbers and for common factors, take the largest one. "
                            r"No common factor between these. "
                            r"Gathered factors: 2, 3, 3 => least common denominator: $2 * 3 * 3 = 18$. "
                            r"Convert $\frac{1}{2}$ to $\frac{9}{18}$; $\frac{5}{9}$ to $\frac{10}{18}$. "
                            r"Now the fractions have the same denominator, add their numerators: $9 + 10 = 19$, "
                            r"so the answer is $\frac{19}{18}$."
                        )
                    },
                    {"problem": r"\frac{2}{3} + \frac{1}{4}", 
                     "solution": r"\frac{11}{12}",
                      "explanation": (
                            r"Prime factor of 3 is 3. Prime factors of 4 are 2, 2. "
                            r"Gather all factors of both numbers and for common factors, take the largest one. "
                            r"No common factor between these. "
                            r"Gathered factors: 2, 2, 3 => least common denominator: $2 * 2 * 3 = 12$. "
                            r"Convert $\frac{2}{3}$ to $\frac{8}{12}$; $\frac{1}{4}$ to $\frac{3}{12}$. "
                            r"Now the fractions have the same denominator, add their numerators: $8 + 3 = 11$, "
                            r"so the answer is $\frac{11}{12}$."
                        )
                    },
                ],
                "skills": ["adding fractions with different denominators that have no common factors"],
                "difficulty": "easy",
            },
            {
                "problem_type": "computation",
                "question": "Add the fractions:",
                "instructions": "Find a common denominator first, then add the numerators.",
                "problems": [
                    {"problem": r"\frac{1}{3} + \frac{1}{6}", 
                     "solution": r"\frac{1}{2}",
                     "explanation": ( r"Prime factor of 3 is 3. Prime factors of 6 are 2, 3."
                                      r"Gather all factors of both number and for common factor, take the largest one."
                                      r"Gathered factors: 2, 3 => least common denominator: $2 * 3 = 6$"
                                      r"Multiply them to find the least common denominator which is 6, then convert $\frac{1}{3} => \frac{2}{6}$. "
                                      r"Now the fractions have the same denominator so we can add the numerators: $2 + 1 = 3$")},
                    {"problem": r"\frac{7}{10} + \frac{1}{5}", 
                     "solution": r"\frac{9}{10}",
                     "explanation": ( r"Prime factors of 10 are 2, 5. Prime factor of 5 is 5. "
                                      r"Gather all factors of both number and for common factor, take the largest one. "
                                      r"Gathered factors: 2, 5 => least common denominator: $2 * 5 = 10$. "
                                      r"Convert $\frac{1}{5} => \frac{2}{10}$. "
                                      r"Now the fractions have the same denominator, add their numerators: $2 + 7 = 9$")},
                    {"problem": r"\frac{5}{6} + \frac{5}{4}", 
                     "solution": r"\frac{25}{12}",
                     "explanation": ( r"Prime factors of 6 are 2, 3. Prime factor of 4 is 2, 2. "
                                      r"Gather all factors of both number, and for common factor, take the largest one. "
                                      r"Gathered factors: 2, 2, 3 => least common denominator: $2 * 2 * 3 = 12$. "
                                      r"Convert $\frac{5}{6} => \frac{10}{12}$; $\frac{5}{4} => \frac{15}{12}$. "
                                      r"Now the fractions have the same denominator, add their numerators: $10 + 15 = 25$,"
                                      r"so the answer is $\frac{25}{12}$")},
                    {"problem": r"\frac{2}{3} + \frac{3}{4} + \frac{1}{5}", 
                     "solution": r"\frac{97}{60}",
                     "explanation": ( r"Prime factors of 3 is 3. Prime factors of 4 are 2, 2. Prime factor of 5 is 5. "
                                      r"Gather all factors of both number and for common factor, take the largest one. "
                                      r"Gathered factors: 2, 2, 3, 5 => least common denominator: $2 * 2 * 3 * 5 = 60$. "
                                      r"Convert $\frac{2}{3} => \frac{40}{60}$; $\frac{3}{4} => \frac{75}{60}$; $\frac{1}{5} => \frac{12}{60}$. "
                                      r"Now the fractions have the same denominator, add their numerators: $40 + 75 + 12 = 97$")},
                ],
                "skills": ["adding different denominators fractions that have common factor"],
                "difficulty": "medium",
            },
            {
                "problem_type": "computation",
                "question": "Add the fractions:",
                "instructions": "Find a common denominator first, then add the numerators.",
                "problems": [
                    {"problem": r"6 + \frac{1}{6}", 
                     "solution": r"\frac{37}{6}",
                     "explanation": (
                            r"Write 6 as $\frac{6}{1}$. The denominator 1 has no prime factors. "
                            r"Prime factors of 6 are 2, 3. "
                            r"Gather all factors of both numbers and for common factors, take the largest one. "
                            r"Gathered factors: 2, 3 => least common denominator is 6. "
                            r"Convert $\frac{6}{1}$ to $\frac{36}{6}$. "
                            r"Now the fractions have the same denominator, add their numerators: $36 + 1 = 37$, "
                            r"so the answer is $\frac{37}{6}$."
                        ),
                    },
                    {"problem": r"\frac{2}{10} - \frac{1}{5}", 
                     "solution": r"0",
                     "explanation": (
                            r"Prime factors of 10 are 2, 5. Prime factor of 5 is 5. "
                            r"Gather all factors of both numbers and for common factors, take the largest one. "
                            r"Gathered factors: 2, 5 => least common denominator is 10. "
                            r"Convert $\frac{1}{5}$ to $\frac{2}{10}$. "
                            r"Now the fractions have the same denominator, subtract their numerators: $2 - 2 = 0$, "
                            r"so the answer is $0$."
                        )
                    },
                    {"problem": r"\frac{1}{10} + \frac{3}{10} + \frac{7}{15}", 
                     "solution": r"\frac{13}{15}",
                       "explanation": (
                            r"Prime factors of 10 are 2, 5. Prime factors of 15 are 3, 5. "
                            r"Gather all factors of both numbers and for common factors, take the largest one. "
                            r"Gathered factors: 2, 3, 5 => least common denominator is 30. "
                            r"Convert $\frac{1}{10}$ to $\frac{3}{30}$; $\frac{3}{10}$ to $\frac{9}{30}$; "
                            r"$\frac{7}{15}$ to $\frac{14}{30}$. "
                            r"Now the fractions have the same denominator, add their numerators: $3 + 9 + 14 = 26$, "
                            r"so the sum is $\frac{26}{30}$, which simplifies to $\frac{13}{15}$."
                        ),
                    },                       
                 ],
                "skills": ["adding different denominators fractions that might or might not have common factors"],
                "difficulty": "hard",
            },
        ],
    },
}


# Examples for "word_priblems" mix. Warm-up has none: it reviews the computation skill.
# The Expression: in each explanation is checked by a test against the story's numbers.

EXAMPLE_WORD_ACTIVITIES: dict[str, dict] = {
    "guided_practice": {
        "name": "",
        "duration_minutes": 0,
        "teacher_actions": ["Model each problem aloud: identify the key terms that form the expression or equation to find the answer and lastly, solve"],
        "teacher_prompts": [
            "What is the question asking us to find?",
            "What terms in the problem tell us how to find the answer?",
        ],
        "look_fors": ["Students underline the question and circle the key math terms."],
        "teacher_notes_prompts": ["Which students chose the wrong operation?"],
        "problem_sets": [
            {
                "problem_type": "word_problem",
                "question": "Teacher example: Solve the problem.",
                "instructions": "Find what is asked, choose the operation from the key terms, write an expression, then solve.",
                "notes": [
                    {
                        "type": "important",
                        "content": "Words like total and in all tell you to add. Words like left and how much more tell you to subtract.",
                    }
                ],
                "problems": [
                    {
                        "problem": r"Maria ate $\frac{1}{4}$ of a pizza and Sam ate $\frac{1}{2}$ of the same pizza. How much of the pizza did they eat in all?",
                        "solution": r"$\frac{3}{4}$",
                        "explanation": (
                            r"We need the total amount of pizza, so we add. Expression: $\frac{1}{4} + \frac{1}{2}$. "
                            r"The least common denominator is 4. Convert $\frac{1}{2}$ to $\frac{2}{4}$. "
                            r"Now the fractions have the same denominator, add their numerators: $1 + 2 = 3$, "
                            r"so the answer is $\frac{3}{4}$ of the pizza."
                        ),
                    }
                ],
                "skills": ["fraction word problems"],
                "difficulty": "easy",
            },
            {
                "problem_type": "word_problem",
                "question": "Your turn: Solve the problem.",
                "instructions": "Find what is asked, choose the operation from the key terms, write an expression, then solve.",
                "problems": [
                    {
                        "problem": r"A recipe uses $\frac{1}{3}$ cup of milk and $\frac{1}{2}$ cup of cream. How many cups of liquid does the recipe use in all?",
                        "solution": r"$\frac{5}{6}$",
                        "explanation": (
                            r"We need the total amount of liquid, so we add. Expression: $\frac{1}{3} + \frac{1}{2}$. "
                            r"The least common denominator is 6. Convert $\frac{1}{3}$ to $\frac{2}{6}$; $\frac{1}{2}$ to $\frac{3}{6}$. "
                            r"Now the fractions have the same denominator, add their numerators: $2 + 3 = 5$, "
                            r"so the answer is $\frac{5}{6}$ of a cup."
                        ),
                    }
                ],
                "skills": ["fraction word problems"],
                "difficulty": "medium",
            },
        ],
    },
    "independent_practice": {
        "name": "",
        "duration_minutes": 0,
        "teacher_actions": ["Monitor students and note whether they choose the right operation"],
        "teacher_prompts": ["How did you decide whether to add or subtract?"],
        "look_fors": ["Students write an expression before they solve"],
        "teacher_notes_prompts": ["Who needs help turning the story into an expression?"],
        "problem_sets": [
            {
                "problem_type": "word_problem",
                "question": "Solve each problem.",
                "instructions": "Find what is asked, choose the operation from the key terms, write an expression, then solve.",
                "problems": [
                    {
                        "problem": r"Jo walked $\frac{2}{5}$ mile in the morning and $\frac{1}{4}$ mile after school. How far did Jo walk in all?",
                        "solution": r"$\frac{13}{20}$",
                        "explanation": (
                            r"We need the total distance, so we add. Expression: $\frac{2}{5} + \frac{1}{4}$. "
                            r"The least common denominator is 20. Convert $\frac{2}{5}$ to $\frac{8}{20}$; $\frac{1}{4}$ to $\frac{5}{20}$. "
                            r"Now the fractions have the same denominator, add their numerators: $8 + 5 = 13$, "
                            r"so the answer is $\frac{13}{20}$ of a mile."
                        ),
                    },
                    {
                        "problem": r"Sam had $\frac{3}{4}$ of a gallon of paint and used $\frac{1}{3}$ of a gallon. How much paint is left?",
                        "solution": r"$\frac{5}{12}$",
                        "explanation": (
                            r"We need how much is left, so we subtract. Expression: $\frac{3}{4} - \frac{1}{3}$. "
                            r"The least common denominator is 12. Convert $\frac{3}{4}$ to $\frac{9}{12}$; $\frac{1}{3}$ to $\frac{4}{12}$. "
                            r"Now the fractions have the same denominator, subtract their numerators: $9 - 4 = 5$, "
                            r"so the answer is $\frac{5}{12}$ of a gallon."
                        ),
                    },
                    {
                        "problem": r"One bag holds $\frac{1}{6}$ pound of nuts and another holds $\frac{3}{8}$ pound. How many pounds of nuts are in the two bags in all?",
                        "solution": r"$\frac{13}{24}$",
                        "explanation": (
                            r"We need the total weight, so we add. Expression: $\frac{1}{6} + \frac{3}{8}$. "
                            r"The least common denominator is 24. Convert $\frac{1}{6}$ to $\frac{4}{24}$; $\frac{3}{8}$ to $\frac{9}{24}$. "
                            r"Now the fractions have the same denominator, add their numerators: $4 + 9 = 13$, "
                            r"so the answer is $\frac{13}{24}$ of a pound."
                        ),
                    },
                ],
                "skills": ["fraction word problems"],
                "difficulty": "medium",
            }
        ],
    },
}

def _example_activity(key: str, wp: str) -> dict:
    if wp == "only" and key in EXAMPLE_WORD_ACTIVITIES:
        return EXAMPLE_WORD_ACTIVITIES[key]
    if wp == "included" and key == "independent_practice":
        # one computation set followed by one word-problem set
        activity = copy.deepcopy(EXAMPLE_ACTIVITIES[key])
        word_set = EXAMPLE_WORD_ACTIVITIES[key]["problem_sets"][0]
        activity["problem_sets"] = activity["problem_sets"][:1] + [copy.deepcopy(word_set)]
        return activity
    return EXAMPLE_ACTIVITIES[key] 
        


def build_example(chosen: list[SectionSpec], minutes: dict[str, int], wp: str = "none") -> dict:
    activities = []
    for spec in chosen:
        activity = copy.deepcopy(_example_activity(spec.key, wp))
        activity["name"] = spec.name
        activity["duration_minutes"] = minutes[spec.key]
        activities.append(activity)
    return {**copy.deepcopy(_TOP_LEVEL), "activities": activities}