"""P11 · Thermodynamics — SymPy-verified procedural generators.

Heat (Q=mcΔT), work done in isothermal expansion (W=nRT ln(V2/V1) — using
simplified clean numbers), internal energy change (ΔU=nCvΔT), and Mayer's
relation (Cp−Cv=R).
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr

R = sp.Rational(8314, 1000)  # universal gas constant R = 8.314 J/(mol·K)


class P11Heat(BaseGenerator):
    unit_id = "P11"; subject_id = "PHYS"; template = "thermo_heat"
    difficulty = "easy"; tags = ["thermodynamics", "heat"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([2, 3, 4, 5]))
        c = sp.Integer(rng.choice([2, 4]))
        dT = sp.Integer(rng.choice([2, 3, 4]))
        Q = sp.simplify(m * c * dT)
        values = [Q, m * c, Q / 2, Q + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [Q, Q + 1, Q - 1, Q + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A mass $m={m}\\,\\text{{kg}}$ is heated with specific heat $c={c}\\,\\text{{J/(kg}}\\cdot\\text{{K)}}$ "
                f"through a temperature rise $\\Delta T={dT}\\,\\text{{K}}$. The heat $Q$ supplied is (SI units throughout)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$Q=mc\\Delta T$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply Q = mcΔT",
                     "bodyLatex": f"$Q = {m}\\cdot{c}\\cdot{dT} = {latex_expr(Q)}\\,\\text{{J}}$."},
                ],
                "verification_note": f"sympy: Q = m*c*dT = {Q}.",
            },
        }


class P11InternalEnergy(BaseGenerator):
    unit_id = "P11"; subject_id = "PHYS"; template = "thermo_internal"
    difficulty = "medium"; tags = ["thermodynamics", "internal-energy"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([1, 2, 3]))
        Cv = sp.Integer(rng.choice([3, 5]))
        dT = sp.Integer(rng.choice([2, 4]))
        dU = sp.simplify(n * Cv * dT)
        values = [dU, n * Cv, dU / 2, dU + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [dU, dU + 1, dU - 1, dU + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"An ideal gas has $n={n}$ moles, molar heat capacity at constant volume "
                f"$C_v={Cv}\\,\\text{{J/(mol}}\\cdot\\text{{K)}}$ and is heated through "
                f"$\\Delta T={dT}\\,\\text{{K}}$. The change in internal energy "
                f"$\\Delta U$ is (SI units throughout)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\Delta U=nC_v\\Delta T$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply ΔU = nCvΔT",
                     "bodyLatex": f"$\\Delta U = {n}\\cdot{Cv}\\cdot{dT} = {latex_expr(dU)}\\,\\text{{J}}$."},
                ],
                "verification_note": f"sympy: dU = n*Cv*dT = {dU}.",
            },
        }


class P11WorkIsothermal(BaseGenerator):
    unit_id = "P11"; subject_id = "PHYS"; template = "thermo_work_isobaric"
    difficulty = "hard"; tags = ["thermodynamics", "work"]

    def make(self, rng: SeededRNG):
        P = sp.Integer(rng.choice([2, 3, 4, 5]))
        dV = sp.Integer(rng.choice([2, 3, 4, 5]))
        W = sp.simplify(P * dV)
        values = [W, P + dV, W / 2, W + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [W, W + 1, W - 1, W + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A gas expands at constant pressure $P={P}\\,\\text{{Pa}}$ through a volume "
                f"change $\\Delta V={dV}\\,\\text{{m}}^3$. The work $W$ done by the gas is (SI units throughout)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$W=P\\Delta V$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply W = PΔV",
                     "bodyLatex": f"$W = {P}\\cdot{dV} = {latex_expr(W)}\\,\\text{{J}}$."},
                ],
                "verification_note": f"sympy: W = P*dV = {W}.",
            },
        }


class P11MayerRelation(BaseGenerator):
    unit_id = "P11"; subject_id = "PHYS"; template = "thermo_mayer"
    difficulty = "medium"; tags = ["thermodynamics", "mayer"]

    def make(self, rng: SeededRNG):
        # realistic molar heat capacities at constant volume, in J/(mol·K);
        # a wide pool keeps the template producing >= 10 unique stems.
        Cv = sp.Rational(rng.choice([8, 10, 12, 15, 18, 20, 22, 25, 27, 28, 30]), 1)
        Cp = sp.simplify(Cv + R)
        values = [Cp, Cv, Cp - 1, Cv + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [Cp, Cp + 1, Cp - 1, Cp + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For an ideal gas the molar heat capacity at constant volume is "
                f"$C_v={latex_expr(Cv)}\\,\\text{{J/(mol}}\\cdot\\text{{K)}}$ and "
                f"$R=8.314\\,\\text{{J/(mol}}\\cdot\\text{{K)}}$. The molar heat capacity at constant "
                f"pressure $C_p$ is (SI units throughout)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$C_p=C_v+R$ (Mayer's relation).",
                "steps": [
                    {"stepNumber": 1, "title": "Apply Cp = Cv + R",
                     "bodyLatex": f"$C_p = {latex_expr(Cv)} + 8.314 = {latex_expr(Cp)}\\,\\text{{J/(mol}}\\cdot\\text{{K)}}$."},
                ],
                "verification_note": f"sympy: Cp = Cv + R = {Cp}.",
            },
        }
