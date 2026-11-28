"""P14 · Lens — SymPy-verified procedural generators.

Thin-lens formula (1/v − 1/u = 1/f), lens-maker (1/f = (n−1)(1/R1−1/R2)),
image distance (v from u and f), and lens power (P=1/f).
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class P14ImageDistance(BaseGenerator):
    unit_id = "P14"; subject_id = "PHYS"; template = "lens_image_distance"
    difficulty = "medium"; tags = ["lens", "image"]

    def make(self, rng: SeededRNG):
        u = sp.Integer(rng.choice([-20, -30, -40, -50, -60, -80]))
        f = sp.Integer(rng.choice([10, 20, 30]))
        # 1/v = 1/f + 1/u
        v = sp.simplify(1 / (sp.Rational(1, f) + sp.Rational(1, u)))
        values = [v, u, f, v / 2]
        if len({sp.simplify(val) for val in values}) < 4:
            values = [v, v + 1, v - 1, v + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A thin lens has focal length $f={f}$ and an object is placed at distance "
                f"$u={u}$. The image distance $v$ is (all distances in the same unit, SI units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\dfrac{1}{v}=\\dfrac{1}{f}+\\dfrac{1}{u}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply 1/v = 1/f + 1/u",
                     "bodyLatex": f"$\\frac{{1}}{{v}} = \\frac{{1}}{{{f}}} + \\frac{{1}}{{{u}}}$, so $v = {latex_expr(v)}$."},
                ],
                "verification_note": f"sympy: v = 1/(1/f + 1/u) = {v}.",
            },
        }


class P14LensPower(BaseGenerator):
    unit_id = "P14"; subject_id = "PHYS"; template = "lens_power"
    difficulty = "easy"; tags = ["lens", "power"]

    def make(self, rng: SeededRNG):
        f = sp.Integer(rng.choice([1, 2, 3, 4, 5, 6, 8, 10, 12, 15]))
        # f is in cm; power in dioptres uses f in metres: P = 1/(f_cm/100) = 100/f_cm
        P = sp.simplify(100 / f)
        values = [P, P / 2, P + 1, P - 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [P, P + 1, P - 1, P + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A thin lens in air has focal length $f={f}\\,\\text{{cm}}$. "
                f"The power $P$ of the lens is (in dioptres, with $f$ in metres) (all distances in the same unit, SI units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$P=\\dfrac{100}{f_{\\text{{cm}}}}$ (f in cm).",
                "steps": [
                    {"stepNumber": 1, "title": "Apply P = 100/f (f in cm)",
                     "bodyLatex": f"$P = \\frac{{100}}{{{f}}} = {latex_expr(P)}\\,\\text{{D}}$."},
                ],
                "verification_note": f"sympy: P = 100/f_cm = {P}.",
            },
        }


class P14LensMaker(BaseGenerator):
    unit_id = "P14"; subject_id = "PHYS"; template = "lens_maker"
    difficulty = "hard"; tags = ["lens", "maker"]

    def make(self, rng: SeededRNG):
        n = rng.choice([sp.Rational(3, 2), sp.Integer(2)])
        R1 = sp.Integer(rng.choice([10, 20]))
        R2 = sp.Integer(rng.choice([10, 20, -10, -20]))
        invf = sp.simplify((n - 1) * (sp.Rational(1, R1) - sp.Rational(1, R2)))
        f = sp.simplify(1 / invf)
        values = [f, invf, f / 2, f + 1]
        if len({sp.simplify(val) for val in values}) < 4:
            values = [f, f + 1, f - 1, f + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A thin lens is made of material with refractive index $n={latex_expr(n)}$ and "
                f"radii of curvature $R_1={R1}$, $R_2={R2}$. Its focal length $f$ is (all distances in the same unit, SI units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\dfrac{1}{f}=(n-1)\\left(\\dfrac{1}{R_1}-\\dfrac{1}{R_2}\\right)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply lens-maker formula",
                     "bodyLatex": f"$\\frac{{1}}{{f}} = ({latex_expr(n)}-1)\\left(\\frac{{1}}{{{R1}}}-\\frac{{1}}{{{R2}}}\\right) = {latex_expr(invf)}$, so $f={latex_expr(f)}$."},
                ],
                "verification_note": f"sympy: 1/f = (n-1)(1/R1-1/R2) = {invf}; f = {f}.",
            },
        }


class P14Magnification(BaseGenerator):
    unit_id = "P14"; subject_id = "PHYS"; template = "lens_magnification"
    difficulty = "medium"; tags = ["lens", "magnification"]

    def make(self, rng: SeededRNG):
        f = sp.Integer(rng.choice([10, 20, 30]))
        u = sp.Integer(rng.choice([-20, -30, -40, -50, -60, -80]))
        v = sp.simplify(1 / (sp.Rational(1, f) + sp.Rational(1, u)))
        # Cartesian thin-lens relation 1/v = 1/f + 1/u gives linear magnification m = v/u
        m = sp.simplify(v / u)
        values = [m, sp.simplify(-u / v), m / 2, m + 1]
        if len({sp.simplify(val) for val in values}) < 4:
            values = [m, m + 1, m - 1, m + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A thin lens has focal length $f={f}$ and an object is at $u={u}$. "
                f"The linear magnification $m$ produced is (all distances in the same unit, SI units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$m=\\dfrac{v}{u}$ with $\\dfrac{1}{v}=\\dfrac{1}{f}+\\dfrac{1}{u}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Find v, then m = v/u",
                     "bodyLatex": f"$v = {latex_expr(v)}$, so $m = \\frac{{{latex_expr(v)}}}{{{u}}} = {latex_expr(m)}$."},
                ],
                "verification_note": f"sympy: m = v/u = {m}.",
            },
        }
