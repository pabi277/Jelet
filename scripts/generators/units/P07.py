"""P07 · Surface Tension — SymPy-verified procedural generators.

Excess pressure inside a soap bubble (ΔP=4T/r), inside a droplet (ΔP=2T/r),
capillary rise (h=2Tcosθ/(ρgr)), and surface energy (E=T×area).
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr

G = sp.Integer(10)


class P07BubblePressure(BaseGenerator):
    unit_id = "P07"; subject_id = "PHYS"; template = "sft_bubble_pressure"
    difficulty = "medium"; tags = ["surface-tension", "bubble"]

    def make(self, rng: SeededRNG):
        T = sp.Integer(rng.choice([2, 3, 4, 5, 6]))
        r = sp.Integer(rng.choice([1, 2, 3]))
        dP = sp.simplify(4 * T / r)
        values = [dP, 2 * T / r, dP / 2, dP + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [dP, dP + 1, dP - 1, dP + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A soap bubble of radius $r={r}\\,\\text{{m}}$ has surface tension $T={T}\\,\\text{{N/m}}$. "
                f"The excess pressure $\\Delta P$ inside it is (in pascals)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\Delta P=\\dfrac{4T}{r}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply ΔP = 4T/r",
                     "bodyLatex": f"$\\Delta P = \\frac{{4\\cdot{T}}}{{{r}}} = {latex_expr(dP)}$."},
                ],
                "verification_note": f"sympy: dP = 4T/r = {dP}.",
            },
        }


class P07DropletPressure(BaseGenerator):
    unit_id = "P07"; subject_id = "PHYS"; template = "sft_droplet_pressure"
    difficulty = "medium"; tags = ["surface-tension", "droplet"]

    def make(self, rng: SeededRNG):
        T = sp.Integer(rng.choice([2, 3, 4, 5, 6]))
        r = sp.Integer(rng.choice([1, 2, 3]))
        dP = sp.simplify(2 * T / r)
        values = [dP, 4 * T / r, dP / 2, dP + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [dP, dP + 1, dP - 1, dP + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A liquid drop of radius $r={r}\\,\\text{{m}}$ has surface tension $T={T}\\,\\text{{N/m}}$. "
                f"The excess pressure $\\Delta P$ inside it is (in pascals)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\Delta P=\\dfrac{2T}{r}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply ΔP = 2T/r",
                     "bodyLatex": f"$\\Delta P = \\frac{{2\\cdot{T}}}{{{r}}} = {latex_expr(dP)}$."},
                ],
                "verification_note": f"sympy: dP = 2T/r = {dP}.",
            },
        }


class P07CapillaryRise(BaseGenerator):
    unit_id = "P07"; subject_id = "PHYS"; template = "sft_capillary_rise"
    difficulty = "hard"; tags = ["surface-tension", "capillary"]

    def make(self, rng: SeededRNG):
        T = sp.Integer(rng.choice([2, 3, 4]))
        r = sp.Integer(rng.choice([1, 2]))
        rho = sp.Integer(rng.choice([1, 2]))
        h = sp.simplify(2 * T / (rho * G * r))
        values = [h, 2 * T / r, T / (rho * G * r), h / 2]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [h, h + 1, h - 1, h + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A capillary tube of radius $r={r}\\,\\text{{m}}$ is dipped in a liquid of density "
                f"$\\rho={rho}\\,\\text{{kg/m}}^3$ and surface tension $T={T}\\,\\text{{N/m}}$, with $g=10\\,\\text{{m/s}}^2$ and complete wetting (contact angle $\\theta=0^\\circ$). The capillary rise $h$ is (in metres)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$h=\\dfrac{2T}{\\rho g r}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply h = 2T/(ρgr)",
                     "bodyLatex": f"$h = \\frac{{2\\cdot{T}}}{{{rho}\\cdot 10\\cdot{r}}} = {latex_expr(h)}$."},
                ],
                "verification_note": f"sympy: h = 2T/(rho*g*r) = {h}.",
            },
        }


class P07SurfaceEnergy(BaseGenerator):
    unit_id = "P07"; subject_id = "PHYS"; template = "sft_surface_energy"
    difficulty = "easy"; tags = ["surface-tension", "energy"]

    def make(self, rng: SeededRNG):
        T = sp.Integer(rng.choice([2, 3, 4, 5]))
        A = sp.Integer(rng.choice([2, 3, 4, 5]))
        E = sp.simplify(T * A)
        values = [E, T + A, T * A + 1, E + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [E, E + 1, E - 1, E + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A liquid surface of area $A={A}\\,\\text{{m}}^2$ has surface tension "
                f"$T={T}\\,\\text{{N/m}}$. The surface energy $E$ is (in joules)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$E=T\\times A$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply E = T×A",
                     "bodyLatex": f"$E = {T}\\cdot{A} = {latex_expr(E)}\\,\\text{{J}}$."},
                ],
                "verification_note": f"sympy: E = T*A = {E}.",
            },
        }
