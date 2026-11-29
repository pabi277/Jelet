"""M03 · Complex Numbers — SymPy-verified procedural generators.

Modulus, product real-part, quotient real-part, and square real-part of complex
numbers. Modulus uses Pythagorean triples so the answer is always a clean integer.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class M03Modulus(BaseGenerator):
    unit_id = "M03"; subject_id = "MATH"; template = "complex_modulus"
    difficulty = "easy"; tags = ["complex-numbers", "modulus"]

    def make(self, rng: SeededRNG):
        a, b = rng.choice([(3, 4), (5, 12), (6, 8), (8, 15), (9, 12), (20, 21),
                           (7, 24), (12, 16), (15, 20), (10, 24), (9, 40), (28, 45)])
        a = sp.Integer(a); b = sp.Integer(b)
        modulus = sp.simplify(sp.sqrt(a**2 + b**2))
        values = [modulus, a, b, sp.sqrt(a**2 + b**2) + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [modulus, modulus + 1, modulus - 1, modulus + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"The modulus of the complex number $z={a}+{b}i$ with $a={a}$, $b={b}$ is",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$|z|=\\sqrt{a^2+b^2}$ for $z=a+bi$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the modulus formula",
                     "bodyLatex": f"$|z| = \\sqrt{{a^2+b^2}} = \\sqrt{{{a}^2+{b}^2}} = {latex_expr(modulus)}$."},
                ],
                "verification_note": f"sympy: |z| = sqrt(a^2+b^2) = {modulus}.",
            },
        }


class M03MultiplyReal(BaseGenerator):
    unit_id = "M03"; subject_id = "MATH"; template = "complex_multiply_real"
    difficulty = "medium"; tags = ["complex-numbers", "multiplication"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        b = sp.Integer(rng.choice([1, 2, 3]))
        c = sp.Integer(rng.choice([2, 3]))
        d = sp.Integer(rng.choice([1, 2]))
        real = sp.simplify(a * c - b * d)
        values = [real, a * c + b * d, -real, a * d - b * c]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [real, real + 1, real - 1, real + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $z_1={a}+{b}i$ and $z_2={c}+{d}i$ with $a={a}$, $b={b}$, $c={c}$, "
                f"$d={d}$, the real part of $z_1 z_2$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$(a+bi)(c+di)=(ac-bd)+(ad+bc)i$, so the real part is $ac-bd$.",
                "steps": [
                    {"stepNumber": 1, "title": "Multiply",
                     "bodyLatex": f"$z_1 z_2 = ({a}\\cdot{c} - {b}\\cdot{d}) + ({a}\\cdot{d}+{b}\\cdot{c})i$, real part $= {latex_expr(real)}$."},
                ],
                "verification_note": f"sympy: Re(z1*z2) = a*c - b*d = {real}.",
            },
        }


class M03DivideReal(BaseGenerator):
    unit_id = "M03"; subject_id = "MATH"; template = "complex_divide_real"
    difficulty = "hard"; tags = ["complex-numbers", "division"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        b = sp.Integer(rng.choice([1, 2]))
        c = sp.Integer(rng.choice([1, 2]))
        d = sp.Integer(rng.choice([1, 2, 3]))
        denom = sp.simplify(c**2 + d**2)
        real = sp.simplify((a * c + b * d) / denom)
        values = [real, (a * c - b * d) / denom, -real, (a * d + b * c) / denom]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [real, real + sp.Rational(1, 2), real - sp.Rational(1, 2), real + 1]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $z_1={a}+{b}i$ and $z_2={c}+{d}i$ with $a={a}$, $b={b}$, $c={c}$, "
                f"$d={d}$, the real part of $z_1/z_2$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\dfrac{z_1}{z_2}=\\dfrac{z_1\\bar{z_2}}{|z_2|^2}$, so the real part is $\\dfrac{ac+bd}{c^2+d^2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Rationalise the denominator",
                     "bodyLatex": "Real part $= \\frac{ac+bd}{c^2+d^2} = \\frac{" + str(a * c + b * d) + "}{" + latex_expr(denom) + "} = " + latex_expr(real) + "$."},
                ],
                "verification_note": f"sympy: Re(z1/z2) = (a*c+b*d)/(c^2+d^2) = {real}.",
            },
        }


class M03SquareReal(BaseGenerator):
    unit_id = "M03"; subject_id = "MATH"; template = "complex_square_real"
    difficulty = "medium"; tags = ["complex-numbers", "powers"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        b = sp.Integer(rng.choice([1, 2, 3, 4]))
        real = sp.simplify(a**2 - b**2)
        values = [real, a**2 + b**2, -real, 2 * a * b]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [real, real + 1, real - 1, real + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"If $z={a}+{b}i$ with $a={a}$, $b={b}$, the real part of $z^2$ is",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$(a+bi)^2=(a^2-b^2)+2abi$, so the real part is $a^2-b^2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Square the complex number",
                     "bodyLatex": f"$z^2 = ({a}^2 - {b}^2) + 2ab\\,i$, real part $= {a}^2 - {b}^2 = {latex_expr(real)}$."},
                ],
                "verification_note": f"sympy: Re(z^2) = a^2 - b^2 = {real}.",
            },
        }
