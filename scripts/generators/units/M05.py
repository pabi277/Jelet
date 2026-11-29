"""M05 · Vector Algebra — SymPy-verified procedural generators.

Dot product, 2D cross-product magnitude, vector magnitude, and scalar projection.
Magnitude/projection use Pythagorean triples so denominators stay clean.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class M05DotProduct(BaseGenerator):
    unit_id = "M05"; subject_id = "MATH"; template = "vector_dot"
    difficulty = "easy"; tags = ["vector-algebra", "dot-product"]

    def make(self, rng: SeededRNG):
        a1 = sp.Integer(rng.choice([1, 2, 3]))
        a2 = sp.Integer(rng.choice([1, 2, 3]))
        b1 = sp.Integer(rng.choice([1, 2]))
        b2 = sp.Integer(rng.choice([1, 2, 3]))
        dot = sp.simplify(a1 * b1 + a2 * b2)
        values = [dot, a1 * b1 - a2 * b2, a1 * b2 + a2 * b1, -dot]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [dot, dot + 1, dot - 1, dot + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For vectors $\\vec{{a}}=({a1},{a2})$ and $\\vec{{b}}=({b1},{b2})$ with "
                f"$a_1={a1}$, $a_2={a2}$, $b_1={b1}$, $b_2={b2}$, the dot product $\\vec{{a}}\\cdot\\vec{{b}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\vec{a}\\cdot\\vec{b}=a_1b_1+a_2b_2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Component multiplication",
                     "bodyLatex": f"$\\vec{{a}}\\cdot\\vec{{b}} = {a1}\\cdot{b1} + {a2}\\cdot{b2} = {latex_expr(dot)}$."},
                ],
                "verification_note": f"sympy: dot = a1*b1 + a2*b2 = {dot}.",
            },
        }


class M05CrossMagnitude(BaseGenerator):
    unit_id = "M05"; subject_id = "MATH"; template = "vector_cross_mag"
    difficulty = "medium"; tags = ["vector-algebra", "cross-product"]

    def make(self, rng: SeededRNG):
        a1 = sp.Integer(rng.choice([1, 2, 3]))
        a2 = sp.Integer(rng.choice([1, 2]))
        b1 = sp.Integer(rng.choice([1, 2]))
        b2 = sp.Integer(rng.choice([2, 3, 4]))
        cross = sp.simplify(a1 * b2 - a2 * b1)
        mag = sp.Abs(cross)
        values = [mag, cross, -mag, a1 * b1 + a2 * b2]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [mag, mag + 1, mag - 1, mag + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For vectors $\\vec{{a}}=({a1},{a2})$ and $\\vec{{b}}=({b1},{b2})$ with "
                f"$a_1={a1}$, $a_2={a2}$, $b_1={b1}$, $b_2={b2}$, the magnitude $|\\vec{{a}}\\times\\vec{{b}}|$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For 2D vectors, $|\\vec{a}\\times\\vec{b}|=|a_1b_2-a_2b_1|$.",
                "steps": [
                    {"stepNumber": 1, "title": "Cross-product magnitude",
                     "bodyLatex": f"$|\\vec{{a}}\\times\\vec{{b}}| = |{a1}\\cdot{b2} - {a2}\\cdot{b1}| = |{latex_expr(cross)}| = {latex_expr(mag)}$."},
                ],
                "verification_note": f"sympy: |a x b| = |a1*b2 - a2*b1| = {mag}.",
            },
        }


class M05VectorMagnitude(BaseGenerator):
    unit_id = "M05"; subject_id = "MATH"; template = "vector_magnitude"
    difficulty = "easy"; tags = ["vector-algebra", "magnitude"]

    def make(self, rng: SeededRNG):
        a1, a2 = rng.choice([(3, 4), (5, 12), (6, 8), (8, 15), (9, 12), (20, 21),
                            (7, 24), (12, 16), (15, 20), (10, 24), (9, 40), (28, 45)])
        a1 = sp.Integer(a1); a2 = sp.Integer(a2)
        mag = sp.simplify(sp.sqrt(a1**2 + a2**2))
        values = [mag, a1, a2, mag + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [mag, mag + 1, mag - 1, mag + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"The magnitude of the vector $\\vec{{a}}=({a1},{a2})$ with $a_1={a1}$, $a_2={a2}$ is",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$|\\vec{a}|=\\sqrt{a_1^2+a_2^2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the magnitude formula",
                     "bodyLatex": f"$|\\vec{{a}}| = \\sqrt{{a_1^2+a_2^2}} = \\sqrt{{{a1}^2+{a2}^2}} = {latex_expr(mag)}$."},
                ],
                "verification_note": f"sympy: |a| = sqrt(a1^2+a2^2) = {mag}.",
            },
        }


class M05ScalarProjection(BaseGenerator):
    unit_id = "M05"; subject_id = "MATH"; template = "vector_projection"
    difficulty = "medium"; tags = ["vector-algebra", "projection"]

    def make(self, rng: SeededRNG):
        b1, b2 = rng.choice([(3, 4), (5, 12), (6, 8), (8, 15), (9, 12)])
        b1 = sp.Integer(b1); b2 = sp.Integer(b2)
        bmag = sp.simplify(sp.sqrt(b1**2 + b2**2))
        a1 = sp.Integer(rng.choice([1, 2, 3]))
        a2 = sp.Integer(rng.choice([1, 2]))
        proj = sp.simplify((a1 * b1 + a2 * b2) / bmag)
        values = [proj, (a1 * b1 + a2 * b2) / (b1 + b2), -proj, a1 * b1 + a2 * b2]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [proj, proj + 1, proj - 1, proj + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The scalar projection of $\\vec{{a}}=({a1},{a2})$ on $\\vec{{b}}=({b1},{b2})$ with "
                f"$a_1={a1}$, $a_2={a2}$, $b_1={b1}$, $b_2={b2}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Scalar projection $=\\dfrac{\\vec{a}\\cdot\\vec{b}}{|\\vec{b}|}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Project",
                     "bodyLatex": "Projection $= \\frac{a_1 b_1 + a_2 b_2}{|\\vec{b}|} = \\frac{" + str(a1 * b1 + a2 * b2) + "}{" + latex_expr(bmag) + "} = " + latex_expr(proj) + "$."},
                ],
                "verification_note": f"sympy: proj = (a1*b1+a2*b2)/|b| = {proj}.",
            },
        }
