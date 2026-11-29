"""M01 · Matrices up to Order 3 — SymPy-verified procedural generators.

2x2 determinant, a product entry, an inverse element, and an adjugate element.
All values are rendered through sympy; parameters are listed in the stem in a
canonical ``$a=3$`` form so verify_bank can re-derive them.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


def _mat2(a, b, c, d):
    return sp.Matrix([[a, b], [c, d]])


class M01Determinant(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_determinant"
    difficulty = "easy"; tags = ["matrices", "determinant"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4, 5]))
        b = sp.Integer(rng.choice([1, 2, 3]))
        c = sp.Integer(rng.choice([1, 2, 4]))
        d = sp.Integer(rng.choice([2, 3, 5]))
        det = sp.simplify(a * d - b * c)
        # distractors: sign error, swapped product, sum
        values = [det, -det, b * c - a * d if (b * c - a * d) != det else det + 1, a * d + b * c]
        values = [sp.simplify(v) for v in values]
        # ensure distinct
        if len({sp.simplify(v) for v in values}) < 4:
            values = [det, -det, det + 2, det - 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For the matrix $\\begin{{pmatrix}} {a} & {b} \\\\ {c} & {d} "
                f"\\end{{pmatrix}}$ with $a={a}$, $b={b}$, $c={c}$, $d={d}$, the determinant is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For a 2×2 matrix, $\\det = ad - bc$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the 2×2 determinant rule",
                     "bodyLatex": f"$\\det = a d - b c = {a}\\cdot{d} - {b}\\cdot{c} = {latex_expr(det)}$."},
                ],
                "verification_note": f"sympy: det = a*d - b*c = {det}.",
            },
        }


class M01ProductEntry(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_product_entry"
    difficulty = "medium"; tags = ["matrices", "multiplication"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        b = sp.Integer(rng.choice([1, 2]))
        c = sp.Integer(rng.choice([1, 2, 3]))
        d = sp.Integer(rng.choice([1, 2]))
        e = sp.Integer(rng.choice([1, 2]))
        f = sp.Integer(rng.choice([1, 2, 3]))
        g = sp.Integer(rng.choice([1, 2]))
        h = sp.Integer(rng.choice([1, 2, 3]))
        P = _mat2(a, b, c, d) * _mat2(e, f, g, h)
        # pick the (1,1) entry deterministically from the seed via rng
        entry = P[0, 0]
        wrong1 = sp.simplify(a * e + b * g + 1)
        wrong2 = sp.simplify(a * e + c * g)
        wrong3 = sp.simplify(a * f + b * h)
        values = [entry, wrong1, wrong2, wrong3]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [entry, entry + 1, entry - 1, entry + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $A=\\begin{{pmatrix}} {a} & {b} \\\\ {c} & {d} \\end{{pmatrix}}$ and "
                f"$B=\\begin{{pmatrix}} {e} & {f} \\\\ {g} & {h} \\end{{pmatrix}}$ with "
                f"$a={a}$, $b={b}$, $c={c}$, $d={d}$, $e={e}$, $f={f}$, $g={g}$, $h={h}$, "
                f"the $(1,1)$ entry of $AB$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "The $(1,1)$ entry of $AB$ is the dot product of row 1 of $A$ with column 1 of $B$.",
                "steps": [
                    {"stepNumber": 1, "title": "Row 1 · Column 1",
                     "bodyLatex": f"$(AB)_{{11}} = a e + b g = {a}\\cdot{e} + {b}\\cdot{g} = {latex_expr(entry)}$."},
                ],
                "verification_note": f"sympy: (AB)11 = a*e + b*g = {entry}.",
            },
        }


class M01InverseElement(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_inverse_element"
    difficulty = "medium"; tags = ["matrices", "inverse"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        b = sp.Integer(rng.choice([1, 2]))
        c = sp.Integer(rng.choice([1, 2]))
        d = sp.Integer(rng.choice([3, 4, 5]))
        det = sp.simplify(a * d - b * c)
        if det == 0:
            raise AssertionError("inverse: singular matrix")
        inv = _mat2(a, b, c, d).inv()
        entry = sp.simplify(inv[0, 0])
        wrong1 = sp.simplify(d / det)
        wrong2 = sp.simplify(-b / det)
        wrong3 = sp.simplify(1 / det)
        values = [entry, wrong1, wrong2, wrong3]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [entry, entry + sp.Rational(1, 2), entry - sp.Rational(1, 2), entry + 1]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For $A=\\begin{{pmatrix}} {a} & {b} \\\\ {c} & {d} \\end{{pmatrix}}$ with "
                f"$a={a}$, $b={b}$, $c={c}$, $d={d}$, the $(1,1)$ element of $A^{-1}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For a 2×2 matrix, $A^{-1}=\\tfrac{1}{\\det}\\begin{pmatrix}d&-b\\\\-c&a\\end{pmatrix}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Determinant",
                     "bodyLatex": f"$\\det A = a d - b c = {latex_expr(det)}$."},
                    {"stepNumber": 2, "title": "Top-left of inverse",
                     "bodyLatex": "$(A^{-1})_{11} = \\frac{" + str(d) + "}{\\det A} = \\frac{" + str(d) + "}{" + latex_expr(det) + "} = " + latex_expr(entry) + "$"},
                ],
                "verification_note": f"sympy: (A^-1)11 = d/det = {entry}.",
            },
        }


class M01AdjugateElement(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_adjugate_element"
    difficulty = "medium"; tags = ["matrices", "adjugate"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        b = sp.Integer(rng.choice([1, 2, 3]))
        c = sp.Integer(rng.choice([1, 2]))
        d = sp.Integer(rng.choice([3, 4, 5]))
        adj = _mat2(a, b, c, d).adjugate()
        entry = sp.simplify(adj[0, 1])
        wrong1 = sp.simplify(b)
        wrong2 = sp.simplify(-c)
        wrong3 = sp.simplify(a)
        values = [entry, wrong1, wrong2, wrong3]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [entry, entry + 1, entry - 1, entry + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For $A=\\begin{{pmatrix}} {a} & {b} \\\\ {c} & {d} \\end{{pmatrix}}$ with "
                f"$a={a}$, $b={b}$, $c={c}$, $d={d}$, the $(1,2)$ element of the adjugate of $A$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "The adjugate of a 2×2 matrix swaps the diagonal and negates the off-diagonal: $\\operatorname{adj}(A)=\\begin{pmatrix}d&-b\\\\-c&a\\end{pmatrix}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Adjugate form",
                     "bodyLatex": f"$\\operatorname{{adj}}(A) = \\begin{{pmatrix}} {d} & -{b} \\\\ -{c} & {a} \\end{{pmatrix}}$, so the $(1,2)$ element is ${latex_expr(entry)}$."},
                ],
                "verification_note": f"sympy: adj(A)[1,2] = {entry}.",
            },
        }
