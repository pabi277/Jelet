"""M11 · Probability — SymPy-verified procedural generators.

Complement, combinations, independent AND, and inclusion-exclusion OR.
All answers are exact rationals derived with sympy.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class M11Complement(BaseGenerator):
    unit_id = "M11"; subject_id = "MATH"; template = "prob_complement"
    difficulty = "easy"; tags = ["probability", "complement"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        n = sp.Integer(rng.choice([4, 5, 6, 8]))
        if a >= n:
            raise AssertionError("complement: a >= n")
        p = sp.Rational(a, n)
        comp = sp.simplify(1 - p)
        values = [comp, p, comp + 1, sp.Rational(a, n + 1)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [comp, comp + 1, comp - 1, comp + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If the probability of an event $A$ is $\\dfrac{{a}}{{n}}$ with $a={a}$, "
                f"$n={n}$, then $P(A')$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$P(A')=1-P(A)=1-\\dfrac{a}{n}=\\dfrac{n-a}{n}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the complement rule",
                     "bodyLatex": f"$P(A') = 1 - \\frac{{{a}}}{{{n}}} = \\frac{{{n}-{a}}}{{{n}}} = {latex_expr(comp)}$."},
                ],
                "verification_note": f"sympy: P(A') = 1 - a/n = {comp}.",
            },
        }


class M11Combination(BaseGenerator):
    unit_id = "M11"; subject_id = "MATH"; template = "prob_combination"
    difficulty = "medium"; tags = ["probability", "combinations"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([5, 6, 7, 8]))
        r = sp.Integer(rng.choice([1, 2, 3]))
        if r > n:
            raise AssertionError("combination: r > n")
        val = sp.simplify(sp.binomial(n, r))
        values = [val, sp.binomial(n, r + 1) if r + 1 <= n else val + 1,
                  sp.factorial(n) / sp.factorial(r), val + 1]
        values = [sp.simplify(v) for v in values]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"The value of $\\binom{{n}}{{r}}$ with $n={n}$, $r={r}$ is",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\binom{n}{r}=\\dfrac{n!}{r!(n-r)!}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the combination formula",
                     "bodyLatex": f"$\\binom{{{n}}}{{{r}}} = \\frac{{{n}!}}{{{r}!({n}-{r})!}} = {latex_expr(val)}$."},
                ],
                "verification_note": f"sympy: C(n,r) = {val}.",
            },
        }


class M11IndependentAnd(BaseGenerator):
    unit_id = "M11"; subject_id = "MATH"; template = "prob_and"
    difficulty = "medium"; tags = ["probability", "independent"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2]))
        n = sp.Integer(rng.choice([4, 5, 6]))
        b = sp.Integer(rng.choice([1, 2]))
        m = sp.Integer(rng.choice([4, 5, 6]))
        pa = sp.Rational(a, n)
        pb = sp.Rational(b, m)
        val = sp.simplify(pa * pb)
        values = [val, pa + pb, pa, pb]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $P(A)=\\dfrac{{a}}{{n}}$ and $P(B)=\\dfrac{{b}}{{m}}$ are independent with "
                f"$a={a}$, $n={n}$, $b={b}$, $m={m}$, then $P(A \\cap B)$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For independent events, $P(A\\cap B)=P(A)P(B)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Multiply the probabilities",
                     "bodyLatex": f"$P(A\\cap B) = \\frac{{{a}}}{{{n}}}\\cdot\\frac{{{b}}}{{{m}}} = {latex_expr(val)}$."},
                ],
                "verification_note": f"sympy: P(A n B) = (a/n)*(b/m) = {val}.",
            },
        }


class M11InclusionExclusion(BaseGenerator):
    unit_id = "M11"; subject_id = "MATH"; template = "prob_or"
    difficulty = "hard"; tags = ["probability", "inclusion-exclusion"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2]))
        n = sp.Integer(rng.choice([4, 5, 6]))
        b = sp.Integer(rng.choice([1, 2]))
        m = sp.Integer(rng.choice([4, 5, 6]))
        pa = sp.Rational(a, n)
        pb = sp.Rational(b, m)
        val = sp.simplify(pa + pb - pa * pb)
        values = [val, pa + pb, pa * pb, pa]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $P(A)=\\dfrac{{a}}{{n}}$ and $P(B)=\\dfrac{{b}}{{m}}$ are independent with "
                f"$a={a}$, $n={n}$, $b={b}$, $m={m}$, then $P(A \\cup B)$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Inclusion-exclusion: $P(A\\cup B)=P(A)+P(B)-P(A)P(B)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply inclusion-exclusion",
                     "bodyLatex": f"$P(A\\cup B) = \\frac{{{a}}}{{{n}}} + \\frac{{{b}}}{{{m}}} - \\frac{{{a}}}{{{n}}}\\cdot\\frac{{{b}}}{{{m}}} = {latex_expr(val)}$."},
                ],
                "verification_note": f"sympy: P(A u B) = a/n + b/m - (a/n)(b/m) = {val}.",
            },
        }
