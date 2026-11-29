"""P13 · Refraction of Light — SymPy-verified procedural generators.

Snell's law (n=sin i/sin r), refractive index (n=c/v), critical angle
(θc=arcsin(1/n)), and speed in a medium (v=c/n).
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr

C = sp.Integer(3)  # c in units of 10⁸ m/s for clean numbers


class P13SnellIndex(BaseGenerator):
    unit_id = "P13"; subject_id = "PHYS"; template = "refr_snell_index"
    difficulty = "medium"; tags = ["refraction", "snell"]

    def make(self, rng: SeededRNG):
        # sin i, sin r must both lie in (0, 1) for real angles, and for a ray
        # entering an optical medium from air we need sin i > sin r so n > 1.
        sines = [sp.Rational(1, 2), sp.Rational(1, 3), sp.Rational(2, 3),
                 sp.Rational(1, 4), sp.Rational(3, 4), sp.Rational(2, 5),
                 sp.Rational(3, 5), sp.Rational(4, 5)]
        # pick two distinct sines; assign the larger to sin i, smaller to sin r
        a = rng.choice(sines)
        b = rng.choice([s for s in sines if s != a])
        si = max(a, b)
        sr = min(a, b)
        n = sp.simplify(si / sr)
        values = [n, si, sr, n + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [n, n + 1, n - 1, n + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A ray enters a medium from air with $\\sin i={latex_expr(si)}$ and "
                f"$\\sin r={latex_expr(sr)}$. The refractive index $n$ of the medium is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$n=\\dfrac{\\sin i}{\\sin r}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply n = sin i/sin r",
                     "bodyLatex": f"$n = \\frac{{{latex_expr(si)}}}{{{latex_expr(sr)}}} = {latex_expr(n)}$."},
                ],
                "verification_note": f"sympy: n = sin_i/sin_r = {n}.",
            },
        }


class P13RefractiveSpeed(BaseGenerator):
    unit_id = "P13"; subject_id = "PHYS"; template = "refr_speed"
    difficulty = "easy"; tags = ["refraction", "speed"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 12]))
        v = sp.simplify(C / n)
        values = [v, n * C, v / 2, v + 1]
        if len({sp.simplify(val) for val in values}) < 4:
            values = [v, v + 1, v - 1, v + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The speed of light in vacuum is $c=3\\times 10^8\\,\\text{{m/s}}$. In a medium "
                f"of refractive index $n={n}$, the speed $v$ is (in units of $10^8\\,\\text{{m/s}}$)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$v=\\dfrac{c}{n}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply v = c/n",
                     "bodyLatex": f"$v = \\frac{{3}}{{{n}}} = {latex_expr(v)}$."},
                ],
                "verification_note": f"sympy: v = c/n = {v}.",
            },
        }


class P13CriticalAngle(BaseGenerator):
    unit_id = "P13"; subject_id = "PHYS"; template = "refr_critical"
    difficulty = "hard"; tags = ["refraction", "critical-angle"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 12]))
        theta = sp.simplify(sp.asin(sp.Rational(1, n)))
        values = [theta, sp.asin(sp.Rational(2, n)), theta / 2, sp.pi / n]
        if len({sp.simplify(val) for val in values}) < 4:
            values = [theta, theta + sp.Rational(1, 100), theta - sp.Rational(1, 100), theta + sp.Rational(1, 50)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A medium has refractive index $n={n}$. The critical angle $\\theta_c$ for "
                f"total internal reflection is (SI units; angles in radians)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\theta_c=\\arcsin\\left(\\dfrac{1}{n}\\right)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply θc = arcsin(1/n)",
                     "bodyLatex": f"$\\theta_c = \\arcsin\\left(\\frac{{1}}{{{n}}}\\right) = {latex_expr(theta)}$."},
                ],
                "verification_note": f"sympy: theta_c = asin(1/n) = {theta}.",
            },
        }


class P13RefractiveIndex(BaseGenerator):
    unit_id = "P13"; subject_id = "PHYS"; template = "refr_index_speed"
    difficulty = "easy"; tags = ["refraction", "index"]

    def make(self, rng: SeededRNG):
        # v must be < c (=3 in units of 10^8 m/s) so n = c/v > 1; a wide pool
        # of distinct speeds keeps the template producing >= 10 unique stems.
        speeds = [sp.Rational(1, 2), sp.Rational(2, 3), sp.Rational(3, 4),
                  sp.Rational(4, 5), sp.Integer(1), sp.Rational(6, 5),
                  sp.Rational(5, 4), sp.Rational(4, 3), sp.Rational(3, 2),
                  sp.Rational(8, 5), sp.Rational(5, 3), sp.Integer(2),
                  sp.Rational(9, 5), sp.Rational(7, 4), sp.Rational(11, 6),
                  sp.Rational(5, 2)]
        v = rng.choice(speeds)
        n = sp.simplify(C / v)
        values = [n, C * v, n / 2, n + 1]
        if len({sp.simplify(val) for val in values}) < 4:
            values = [n, n + 1, n - 1, n + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Light travels in a medium at speed $v={latex_expr(v)}\\times 10^8\\,\\text{{m/s}}$. "
                f"With $c=3\\times 10^8\\,\\text{{m/s}}$, the refractive index $n$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$n=\\dfrac{c}{v}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply n = c/v",
                     "bodyLatex": f"$n = \\frac{{3}}{{{latex_expr(v)}}} = {latex_expr(n)}$."},
                ],
                "verification_note": f"sympy: n = c/v = {n}.",
            },
        }
