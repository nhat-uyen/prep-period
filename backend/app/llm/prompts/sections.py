"""The sections are chosen by a teacher to build a lesson.

To add a section later (challenge, homework,...). add one entry to _SPECS. 
The prompt builder loops over whatever the teacher picked, so previous code stays the same.
"""

from dataclasses import dataclass
from typing import Literal


SectionKey = Literal["warm_up", "guided_practice", "independent_practice"]

@dataclass(frozen=True)
class SectionSpec:
  # What the frontend sends: "warm-up"
  key: str 
  # what the model and the teacher see: "Warm up"
  name: str
  # share of class time. 0 means "outside class time" (homework)
  weight: int
  # what the model must do in this section. It must make sense on its own, because it needs to be a standalone section
  rules: str

# _SPECS is a list of SectionSpecs where each contains the description of each SectionKey
_SPECS = [
  SectionSpec(
  key="warm_up", name="Warm up", weight=2, 
  rules=(
    "Review prior knowledge, not the new lesson skill. Include at least "
    "max(2, number of prior_knowledge items) problems in total, with at least "
    "one problem for every item in prior_knowledge. Keep the number small."
  ),
),
  SectionSpec(
    key="guided_practice",
    name="Guided Practice",
    weight=4,
    rules=(
      "Identify each distinct problem type or strategy students need to learn. " 
      "For each type, include one problem set that is a teacher-guiding edample, " \
      "immediately followed by a problem set with a similar problem for students " \
      "The guided problems should start with the simplest form of that type "
      "then progress up on difficulty level. For example, for fraction addition, when relevant, "
      "progress from (example 1) denominators with no common factor, to (example 2) "
      "denominators with common factors(finding the least common denominator" \
      "using prime factors or the GCD method), then to (example 3) adding more than two fractions." \
      "Adapt the sequence to the actual topic rather than forcing fraction examples."
    ),
  ),
  SectionSpec(
    key="independent_practice",
    name="Independent Practice",
    weight=3,
    rules=(
      "Include at least three problems for every problem type or strategy " \
      "students need to practice: the types taught in Guided Practice, or, if " \
      "this lesson has no Guided Practice, the types that fit the topic and " \
      "learning goals. Put problems of the same type into one problem set with " \
      "one question pattern, one set of instructions, skills and difficulty, and " \
      "vary the values or context so every problem is distinct. Order the sets " \
      "from easy to hard."
    ),
  ),
]

# A dict keeps the order above, so SECTIONS is also the canonical lesson order.
SECTIONS: dict[str, SectionSpec] = {spec.key: spec for spec in _SPECS}

def ordered_sections(keys: list[str]) -> list[SectionSpec]:
  unkown = [key for key in keys if key not in SECTIONS]
  if unkown or not keys:
    raise ValueError(f"Choose at least one known section. Got: {keys}")
  return [spec for key, spec in SECTIONS.items() if key in keys]


def allocate_minutes(total_minutes: int, sections: list[SectionSpec]) -> dict[str, int]:
  total_weight = sum(spec.weight for spec in sections)
  if total_weight == 0:
    return {spec.key: 0 for spec in sections}

  # // is whole-number division: it rounds down, so 40*2 // 9 = 8 and not 8.88
  # example of minutes = {"warm_up": 2, "guided practice": 5,}
  minutes = {spec.key: total_minutes * spec.weight // total_weight for spec in sections}

  leftover = total_minutes - sum(minutes.values())
  all_specs = [spec for spec in sections if spec.weight > 0]
  # add the leftover minutes to the last spec 
  minutes[all_specs[-1].key] += leftover
  return minutes
