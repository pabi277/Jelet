"""P15 · Photoelectricity — SymPy-verified procedural generators.

Photon energy (E=hν, use E=h·ν with h=1 for clean units), maximum kinetic
energy (Kmax=hν−φ0), stopping potential (V0=Kmax/e, with e=1), and threshold
frequency (ν0=φ0/h).
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class P15PhotonEnergy(BaseGenerator):
    unit_id = "P15"; subject_id = "PHYS"; template = "photo_photon_energy"
    difficulty = "easy"; tags = ["photoelectric", "photon"]

    def make(self, rng: SeededRNG):
        h = sp.Integer(rng.choice([2, 3, 4, 5]))
        nu = sp.Integer(rng.choice([3, 5, 7, 9]))
        E = sp.simplify(h * nu)
        values = [E, h + nu, E / 2, E + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [E, E + 1, E - 1, E + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A photon has frequency $\\nu={nu}$ and Planck's constant $h={h}$. "
                f"The energy $E$ of the photon is (energy in joules, consistent SI units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$E=h\\nu$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply E = hν",
                     "bodyLatex": f"$E = {h}\\cdot{nu} = {latex_expr(E)}$."},
                ],
                "verification_note": f"sympy: E = h*nu = {E}.",
            },
        }


class P15KineticEnergy(BaseGenerator):
    unit_id = "P15"; subject_id = "PHYS"; template = "photo_kinetic"
    difficulty = "medium"; tags = ["photoelectric", "kinetic"]

    def make(self, rng: SeededRNG):
        h = sp.Integer(rng.choice([2, 3, 4]))
        nu = sp.Integer(rng.choice([5, 7, 9, 11]))
        phi = sp.Integer(rng.choice([2, 3, 4, 5]))
        K = sp.simplify(h * nu - phi)
        if K <= 0:
            phi = sp.Integer(2); K = sp.simplify(h * nu - phi)
        values = [K, h * nu, K / 2, K + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [K, K + 1, K - 1, K + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Light of frequency $\\nu={nu}$ falls on a metal with work function "
                f"$\\phi_0={phi}$ and $h={h}$. The maximum kinetic energy $K_{{\\max}}$ of the "
                f"emitted electrons is (energy in joules, consistent SI units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$K_{\\max}=h\\nu-\\phi_0$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply Kmax = hν − φ0",
                     "bodyLatex": f"$K_{{\\max}} = {h}\\cdot{nu} - {phi} = {latex_expr(K)}$."},
                ],
                "verification_note": f"sympy: Kmax = h*nu - phi = {K}.",
            },
        }


class P15StoppingPotential(BaseGenerator):
    unit_id = "P15"; subject_id = "PHYS"; template = "photo_stopping"
    difficulty = "hard"; tags = ["photoelectric", "stopping"]

    def make(self, rng: SeededRNG):
        h = sp.Integer(rng.choice([2, 3]))
        nu = sp.Integer(rng.choice([7, 9, 11, 13]))
        phi = sp.Integer(rng.choice([2, 3]))
        K = sp.simplify(h * nu - phi)
        V0 = sp.simplify(K)  # e = 1 in these units
        values = [V0, h * nu, V0 / 2, V0 + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [V0, V0 + 1, V0 - 1, V0 + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Light of frequency $\\nu={nu}$ falls on a metal with work function "
                f"$\\phi_0={phi}$ and $h={h}$. The stopping potential $V_0$ is (with $e=1$) (energy in joules, consistent SI units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$V_0=\\dfrac{K_{\\max}}{e}=h\\nu-\\phi_0$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply V0 = Kmax/e = hν − φ0",
                     "bodyLatex": f"$V_0 = \\frac{{{latex_expr(K)}}}{{1}} = {latex_expr(V0)}$."},
                ],
                "verification_note": f"sympy: V0 = h*nu - phi = {V0}.",
            },
        }


class P15ThresholdFrequency(BaseGenerator):
    unit_id = "P15"; subject_id = "PHYS"; template = "photo_threshold"
    difficulty = "medium"; tags = ["photoelectric", "threshold"]

    def make(self, rng: SeededRNG):
        h = sp.Integer(rng.choice([2, 3, 4]))
        phi = sp.Integer(rng.choice([4, 6, 8, 12]))
        nu0 = sp.simplify(phi / h)
        values = [nu0, phi * h, nu0 / 2, nu0 + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [nu0, nu0 + 1, nu0 - 1, nu0 + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A metal has work function $\\phi_0={phi}$ and $h={h}$. "
                f"The threshold frequency $\\nu_0$ is (energy in joules, consistent SI units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\nu_0=\\dfrac{\\phi_0}{h}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply ν0 = φ0/h",
                     "bodyLatex": f"$\\nu_0 = \\frac{{{phi}}}{{{h}}} = {latex_expr(nu0)}$."},
                ],
                "verification_note": f"sympy: nu0 = phi/h = {nu0}.",
            },
        }
