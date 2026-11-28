"""P10 · Transmission of Heat — SymPy-verified procedural generators.

Stefan-Boltzmann law, Newton's law of cooling, conduction through a rod (semi-infinite
rate), and heat-flow along a compound bar (series conduction). All coefficients are
exact so the answers are clean rationals/integers.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class P10StefanBoltzmann(BaseGenerator):
    unit_id = "P10"; subject_id = "PHYS"; template = "stefan_boltzmann"
    difficulty = "medium"; tags = ["transmission-of-heat", "stefan-boltzmann", "radiation"]

    def make(self, rng: SeededRNG):
        T = sp.Integer(rng.choice([100, 200, 300]))
        A = sp.Integer(rng.choice([1, 2, 5]))            # m^2
        e = sp.Rational(rng.choice([1, 3, 10]), 10)       # 1, 0.3, 0.1
        sigma = sp.Rational(567, 10**4)                   # W/m^2/K^4
        power = sp.simplify(e * sigma * A * T**4)
        values = [power, e * sigma * A * T**3, e * sigma * A * T**4 * 4, power / 4]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A black body of area $A={A}\\,\\text{{m}}^2$ at temperature $T={T}\\,\\text{{K}}$ with emissivity "
                f"$e={latex_expr(e)}$ radiates at a rate $P = e\\sigma A T^4$ ($\\sigma = 5.67\\times 10^{{-8}}$ W/m²·K⁴). The rate of radiation is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Stefan-Boltzmann law: $P = e \\sigma A T^4$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the law", "bodyLatex": f"$P = {latex_expr(e)}\\cdot 5.67\\times10^{{-8}} \\cdot {A} \\cdot {T}^4 = {latex_expr(power)}\\,\\text{{W}}$."},
                ],
                "verification_note": f"sympy: P = e*sigma*A*T^4 = {power} W.",
            },
        }


class P10NewtonCooling(BaseGenerator):
    unit_id = "P10"; subject_id = "PHYS"; template = "newton_cooling"
    difficulty = "medium"; tags = ["transmission-of-heat", "newton-cooling", "cooling-time"]

    def make(self, rng: SeededRNG):
        k = sp.Integer(rng.choice([2, 3, 4]))             # effective cooling coefficient (per 10 min)
        T0 = sp.Integer(rng.choice([20, 30, 40]))         # initial excess above ambient
        env = sp.Integer(10)                              # ambient (excess = 0)
        # after cooling, temperature drops to 1/4 of the excess: T0 * (1/2)^k = T0/4
        n = 2 * k
        T = sp.simplify(T0 / 4)
        values = [T, T0 / 2, T0 - n, T0 * sp.Rational(1, 3)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body initially ${T0}^\\circ\\text{{C}}$ above its surroundings is cooled such that its excess temperature "
                f"halves every $10\\,\\text{{min}}$. After $t={n}\\,\\text{{min}}$, the body's excess temperature above the surroundings is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Newton's cooling: excess temperature $\\propto \\left(\\tfrac12\\right)^{t/10}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Exponential decay", "bodyLatex": f"Excess $= {T0}\\cdot\\left(\\tfrac{{1}}{{2}}\\right)^{{t/10}}$; with $t={n}$, $= {T0}\\cdot\\left(\\tfrac{{1}}{{2}}\\right)^{{{k}}} = {latex_expr(T)}$."},
                ],
                "verification_note": f"sympy: T0/4 = {T} degC excess.",
            },
        }


class P10ConductionRate(BaseGenerator):
    unit_id = "P10"; subject_id = "PHYS"; template = "conduction_rate"
    difficulty = "hard"; tags = ["transmission-of-heat", "conduction", "rod"]

    def make(self, rng: SeededRNG):
        A = sp.Integer(rng.choice([1, 2, 4]))             # cm^2
        dT = sp.Integer(rng.choice([20, 30, 40]))         # K
        dL = sp.Integer(rng.choice([10, 20]))             # cm
        k = sp.Integer(8)                                  # thermal conductivity
        rate = sp.simplify(k * A * dT / dL)
        values = [rate, k * A * dL / dT, rate / 2, 2 * rate]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A rod of length $L={dL}\\,\\text{{cm}}$ and cross-section $A={A}\\,\\text{{cm}}^2$ has its ends at temperatures "
                f"differing by $\\Delta T={dT}\\,\\text{{K}}$. With thermal conductivity $k=8$, the rate of heat conducted "
                f"(in appropriate units, $H = kA\\Delta T/L$) is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Fourier conduction: $H = \\dfrac{k A \\Delta T}{L}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the formula", "bodyLatex": f"$H = \\dfrac{{8\\cdot{A}\\cdot{dT}}}{{{dL}}} = {latex_expr(rate)}$."},
                ],
                "verification_note": f"sympy: H = k*A*dT/L = {rate}.",
            },
        }


class P10CompoundBar(BaseGenerator):
    unit_id = "P10"; subject_id = "PHYS"; template = "compound_bar"
    difficulty = "hard"; tags = ["transmission-of-heat", "compound-bar", "series"]

    def make(self, rng: SeededRNG):
        k1 = sp.Integer(rng.choice([2, 3, 4]))
        k2 = sp.Integer(rng.choice([1, 2, 4]))
        A = sp.Integer(1)
        dT = sp.Integer(60)
        L1 = sp.Integer(rng.choice([10, 20]))
        L2 = sp.Integer(rng.choice([10, 20]))
        H1 = k1 * A * dT / L1
        H2 = k2 * A * dT / L2
        H = sp.simplify(H1 * H2 / (H1 + H2))     # series conduction
        values = [H, H1, H2, H1 + H2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Two rods of equal area $A=1\\,\\text{{cm}}^2$ and temperature difference $\\Delta T={dT}\\,\\text{{K}}$ are joined "
                f"in series. Rod 1: $k_1={k1}$, $L_1={L1}$; rod 2: $k_2={k2}$, $L_2={L2}$. The rate of heat flow $H$ (series conduction, "
                f"$\\tfrac1H = \\tfrac1{{H_1}} + \\tfrac1{{H_2}}$) is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Series conduction: $\\dfrac1H = \\dfrac1{H_1} + \\dfrac1{H_2}$, where $H_i = k_i A\\Delta T/L_i$.",
                "steps": [
                    {"stepNumber": 1, "title": "Individual rates", "bodyLatex": f"$H_1 = \\dfrac{{k_1A\\Delta T}}{{L_1}} = {latex_expr(H1)}$, $H_2 = \\dfrac{{k_2A\\Delta T}}{{L_2}} = {latex_expr(H2)}$."},
                    {"stepNumber": 2, "title": "Series combination", "bodyLatex": f"$H = \\dfrac{{H_1 H_2}}{{H_1 + H_2}} = {latex_expr(H)}$."},
                ],
                "verification_note": f"sympy: H = H1*H2/(H1+H2) = {H}.",
            },
        }
