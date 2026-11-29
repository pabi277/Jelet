"""M02 · Determinants — SymPy-verified procedural generators.

3×3 determinant, a cofactor/minor, Cramer's-rule solution, and a scalar-multiple
determinant. Parameters are listed in the stem in a canonical $a=3$ form.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class M02Det3x3(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_3x3"
    difficulty = "medium"; tags = ["determinants", "3x3"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        b = sp.Integer(rng.choice([1, 2]))
        c = sp.Integer(rng.choice([1, 2]))
        d = sp.Integer(rng.choice([1, 2, 3]))
        e = sp.Integer(rng.choice([1, 2]))
        f = sp.Integer(rng.choice([1, 2, 3]))
        g = sp.Integer(rng.choice([1, 2]))
        h = sp.Integer(rng.choice([1, 2]))
        i = sp.Integer(rng.choice([1, 2, 3]))
        M = sp.Matrix([[a, b, c], [d, e, f], [g, h, i]])
        det = sp.simplify(M.det())
        values = [det, -det, det + 1, det - 1]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For the matrix $\\begin{{pmatrix}} {a} & {b} & {c} \\\\ {d} & {e} & {f} \\\\ "
                f"{g} & {h} & {i} \\end{{pmatrix}}$ with $a={a}$, $b={b}$, $c={c}$, $d={d}$, "
                f"$e={e}$, $f={f}$, $g={g}$, $h={h}$, $i={i}$, the determinant is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Expand a 3×3 determinant along the first row: $a(ei-fh)-b(di-fg)+c(dh-eg)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Cofactor expansion",
                     "bodyLatex": f"$\\det = a(ei-fh)-b(di-fg)+c(dh-eg) = {latex_expr(det)}$."},
                ],
                "verification_note": f"sympy: det(3x3) = {det}.",
            },
        }


class M02CofactorMinor(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "cofactor_minor"
    difficulty = "medium"; tags = ["determinants", "cofactor"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        b = sp.Integer(rng.choice([1, 2]))
        c = sp.Integer(rng.choice([1, 2]))
        d = sp.Integer(rng.choice([1, 2]))
        e = sp.Integer(rng.choice([1, 2, 3]))
        f = sp.Integer(rng.choice([1, 2]))
        g = sp.Integer(rng.choice([1, 2]))
        h = sp.Integer(rng.choice([1, 2, 3]))
        i = sp.Integer(rng.choice([1, 2]))
        # cofactor C_11 = (+1) * det of [[e,f],[h,i]] = ei - fh
        cof = sp.simplify(e * i - f * h)
        values = [cof, -cof, cof + 1, e * h - f * i]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [cof, cof + 1, cof - 1, cof + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For $A=\\begin{{pmatrix}} {a} & {b} & {c} \\\\ {d} & {e} & {f} \\\\ {g} & {h} & "
                f"{i} \\end{{pmatrix}}$ with $a={a}$, $b={b}$, $c={c}$, $d={d}$, $e={e}$, "
                f"$f={f}$, $g={g}$, $h={h}$, $i={i}$, the cofactor $C_{{11}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$C_{11}=(-1)^{1+1}\\det\\begin{pmatrix}e&f\\\\h&i\\end{pmatrix}=ei-fh$.",
                "steps": [
                    {"stepNumber": 1, "title": "Minor M_11",
                     "bodyLatex": f"$M_{{11}} = \\det\\begin{{pmatrix}} {e} & {f} \\\\ {h} & {i} \\end{{pmatrix}} = {e}\\cdot{i} - {f}\\cdot{h} = {latex_expr(cof)}$."},
                ],
                "verification_note": f"sympy: C11 = e*i - f*h = {cof}.",
            },
        }


class M02CramersX(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "cramers_x"
    difficulty = "medium"; tags = ["determinants", "cramers-rule"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        b = sp.Integer(rng.choice([1, 2]))
        c = sp.Integer(rng.choice([1, 2, 3]))
        d = sp.Integer(rng.choice([1, 2]))
        e = sp.Integer(rng.choice([2, 3, 4]))
        f = sp.Integer(rng.choice([1, 2]))
        det = sp.simplify(a * d - b * c)
        if det == 0:
            raise AssertionError("cramers: singular")
        x = sp.simplify((e * d - b * f) / det)
        values = [x, -x, (e * d + b * f) / det, (e * c - b * f) / det]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [x, x + 1, x - 1, x + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For the system $ax+by=e$, $cx+dy=f$ with $a={a}$, $b={b}$, $c={c}$, "
                f"$d={d}$, $e={e}$, $f={f}$, the value of $x$ by Cramer's rule is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Cramer's rule: $x=\\dfrac{\\det\\begin{pmatrix}e&b\\\\f&d\\end{pmatrix}}{\\det\\begin{pmatrix}a&b\\\\c&d\\end{pmatrix}}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Denominator determinant",
                     "bodyLatex": f"$\\det = a d - b c = {a}\\cdot{d} - {b}\\cdot{c} = {latex_expr(det)}$."},
                    {"stepNumber": 2, "title": "Numerator determinant",
                     "bodyLatex": f"$x = \\frac{{e d - b f}}{{\\det}} = \\frac{{{e}\\cdot{d} - {b}\\cdot{f}}}{{{latex_expr(det)}}} = {latex_expr(x)}$."},
                ],
                "verification_note": f"sympy: x = (e*d - b*f)/det = {x}.",
            },
        }


class M02DetScale(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_scale"
    difficulty = "easy"; tags = ["determinants", "scalar-multiple"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3]))
        b = sp.Integer(rng.choice([1, 2]))
        c = sp.Integer(rng.choice([1, 2]))
        d = sp.Integer(rng.choice([3, 4]))
        k = sp.Integer(rng.choice([2, 3]))
        detA = sp.simplify(a * d - b * c)
        detkA = sp.simplify((k ** 2) * detA)
        values = [detkA, k * detA, detA, (k ** 2) * detA + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [detkA, detkA + 1, detkA - 1, detkA + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $A=\\begin{{pmatrix}} {a} & {b} \\\\ {c} & {d} \\end{{pmatrix}}$ with "
                f"$a={a}$, $b={b}$, $c={c}$, $d={d}$, and $k={k}$, then $\\det(kA)$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For an $n\\times n$ matrix, $\\det(kA)=k^n\\det A$; here $n=2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the scalar rule",
                     "bodyLatex": f"$\\det(kA) = k^2 \\det A = {k}^2 \\cdot ({a}\\cdot{d} - {b}\\cdot{c}) = {latex_expr(detkA)}$."},
                ],
                "verification_note": f"sympy: det(kA) = k^2*detA = {detkA}.",
            },
        }
