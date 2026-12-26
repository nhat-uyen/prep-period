# Prep-Period Product Workflow

```text
PREP-PERIOD
                         |
                 Generate Math Lesson
                         |
          +--------------+--------------+
          |                             |
   Teacher Version               Student Version
          |                             |
   Actions / Prompts              Problems
   Look-Fors                      Instructions
   Notes                          Workspace
          |                             |
          +--------------+--------------+
                         |
                      Problems
                         |
                    Save Problem
                         |
                         v
                  +--------------+
                  | Problem Bank |
                  +--------------+
                         |
                 +-------+-------+
                 |               |
               Topic           Skills
                 |               |
                 +-------+-------+
                         |
                  Search / Filter
                         |
                         v
                 Future Lessons
                         |
                         v
```

## Generated lesson structure

```text
Lesson
|
|- Teacher Version
|  |- Teacher Actions
|  |- Teacher Prompts
|  |- Look-Fors
|  `- Teacher Notes Prompts
|
|- Student Version
|  |- Instructions
|  `- Problems
|     |- Question
|     |- Instructions
|     |- Answer
|     |- Explanation
|     `- Skills
|
`- Assessment
```

## Solution validation

The validator supports equations, inequalities, simplification, given values, factoring, and number ordering/comparison, but lesson generation does not call it yet. Word problems and unreadable solutions are unchecked.

## Core product concepts

- Generate teacher and student math lessons.
- Save and find reusable problems by topic and skill.
- Reflect on lessons to improve future planning.
