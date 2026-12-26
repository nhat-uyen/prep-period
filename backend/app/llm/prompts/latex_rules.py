# TODO: need to improve by putting what are the rules for LaTeX formatting
LATEX_RULES = r"""
Math formatting:
- Write all math as LaTex between dollar signs: $...$. Use this for every equation, expression, and variable.
- Do not use \( \) or \[ \] as delimiters.
- Never write math outside dollar signs (no plain x^2, 1/2, sqrt(x)).
- Plain numbers in ordinary sentences stay as plain text.
- Use \frac{a}{b} for fractions and \times for multiplication. Write mixed numbers like $2\frac{1}{3}$.
- Write at most as \leq  and at least as \geq. Write infinity as \infty.
- Write money with an escaped dollar sign: \$15.
- For bold or italic text outside math, use Markdown (**bold**, *italic*). Do not use LaTeX text commands or document commands such as \textbf, \section or \begin{itemize}.


Correct:   "question": "Graph the equation $y = \frac{1}{2}x + 1$."
Incorrect: "question": "Graph the equation y = \frac{1}{2}x + 1."

Correct:   Solve $3x + 2 = 11$ for $x$.
Incorrect: Solve 3x + 2 = 11 for x.

The "solution" field holds only the final answer, for example "$x = 2$" or "$\\frac{7}{8}$".
Put the working in "explanation", not in "solution".
"""