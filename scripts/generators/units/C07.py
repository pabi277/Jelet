"""C07 · Water — SymPy-verified procedural generators.

Hardness expressed as CaCO3, temporary/permanent split, chlorination dose, and
EDTA titration hardness. All conversions use exact rational factors so answers
are clean and independently re-derivable.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


def _dec(v) -> str:
    """Format a sympy Rational as a clean decimal string when its expansion is finite."""
    try:
        f = float(v)
        if f == int(f):
            return str(int(f))
        s = f"{f:g}"
        return s
    except (TypeError, ValueError):
        return latex_expr(v)


class C07HardnessCaCO3(BaseGenerator):
    unit_id = "C07"; subject_id = "CHEM"; template = "hardness_caco3"
    difficulty = "medium"; tags = ["hardness", "caco3", "edta"]

    def make(self, rng: SeededRNG):
        ca = sp.Integer(rng.choice([10, 20, 30, 40, 50, 60]))     # mg/L Ca2+
        mg = sp.Rational(rng.choice([243, 486, 729]), 10)         # 24.3, 48.6, 72.9 mg/L Mg2+
        # conversion to mg/L as CaCO3: mass * 50 * valency / atomic_mass
        ca_eq = ca * 50 * 2 / 40
        mg_eq = mg * 50 * 2 / sp.Rational(243, 10)
        total = sp.simplify(ca_eq + mg_eq)
        values = [total, ca_eq, mg_eq, total + 50]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A water sample contains $\\text{{Ca}}^{{2+}} = {ca}\\,\\text{{mg/L}}$ and "
                f"$\\text{{Mg}}^{{2+}} = {_dec(mg)}\\,\\text{{mg/L}}$ (atomic masses: Ca $=40$, Mg $=24.3$). Its hardness "
                f"expressed as $\\text{{CaCO}}_3$ (in mg/L) is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Hardness as CaCO3 = $\\sum \\text{mass}_i \\cdot \\frac{50\\,\\text{valency}_i}{\\text{atomic}_i}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Ca contribution", "bodyLatex": f"$\\text{{Ca}}: {ca} \\times \\dfrac{{50\\times 2}}{{40}} = {latex_expr(ca_eq)}\\,\\text{{mg/L}}$."},
                    {"stepNumber": 2, "title": "Mg contribution", "bodyLatex": f"$\\text{{Mg}}: {_dec(mg)} \\times \\dfrac{{50\\times 2}}{{24.3}} = {latex_expr(mg_eq)}\\,\\text{{mg/L}}$."},
                    {"stepNumber": 3, "title": "Total", "bodyLatex": f"Total $= {latex_expr(ca_eq)} + {latex_expr(mg_eq)} = {latex_expr(total)}\\,\\text{{mg/L}}$ as $\\text{{CaCO}}_3$."},
                ],
                "verification_note": f"sympy: total = {total} mg/L as CaCO3.",
            },
        }


class C07TemporaryHardness(BaseGenerator):
    unit_id = "C07"; subject_id = "CHEM"; template = "temporary_hardness"
    difficulty = "easy"; tags = ["hardness", "temporary", "permanent"]

    def make(self, rng: SeededRNG):
        H = sp.Integer(rng.choice([200, 250, 300, 400]))
        P = sp.Integer(rng.choice([50, 80, 100, 120]))
        while P >= H:
            P = sp.Integer(rng.choice([50, 80, 100, 120]))
        T = H - P
        values = [T, H, P, H + P]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A water sample has total hardness ${H}\\,\\text{{mg/L}}$ as $\\text{{CaCO}}_3$ and permanent "
                f"hardness ${P}\\,\\text{{mg/L}}$ as $\\text{{CaCO}}_3$. Its temporary hardness (removable by boiling) is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Temporary hardness = total hardness − permanent hardness.",
                "steps": [
                    {"stepNumber": 1, "title": "Subtract", "bodyLatex": f"Temporary $= H - P = {H} - {P} = {latex_expr(T)}\\,\\text{{mg/L}}$."},
                ],
                "verification_note": f"sympy: T = H - P = {T}.",
            },
        }


class C07ChlorinationDose(BaseGenerator):
    unit_id = "C07"; subject_id = "CHEM"; template = "chlorination_dose"
    difficulty = "easy"; tags = ["chlorination", "disinfection", "dose"]

    def make(self, rng: SeededRNG):
        D = sp.Integer(rng.choice([2, 3, 4, 5, 6]))     # chlorine demand mg/L
        R = sp.Integer(rng.choice([1, 2, 3]))           # required residual mg/L
        dose = D + R
        values = [dose, D, R, D - R]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"To disinfect water with chlorine demand ${D}\\,\\text{{mg/L}}$ and a required "
                f"residual of ${R}\\,\\text{{mg/L}}$, the applied chlorine dose is (in mg/L)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Applied dose = chlorine demand + desired residual.",
                "steps": [
                    {"stepNumber": 1, "title": "Dose", "bodyLatex": f"Dose $= D + R = {D} + {R} = {latex_expr(dose)}\\,\\text{{mg/L}}$."},
                ],
                "verification_note": f"sympy: dose = D + R = {dose}.",
            },
        }


class C07EDTAHardness(BaseGenerator):
    unit_id = "C07"; subject_id = "CHEM"; template = "edta_hardness"
    difficulty = "hard"; tags = ["edta", "titration", "hardness"]

    def make(self, rng: SeededRNG):
        V = sp.Integer(rng.choice([5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55]))    # mL EDTA
        M = sp.Rational(1, 100)                          # 0.01 M
        Vs = sp.Integer(100)                             # mL sample
        # hardness (mg/L as CaCO3) = V * M * 100000 / Vs  (1 mol EDTA = 1 mol CaCO3 = 100 g)
        hard = sp.simplify(V * M * 100000 / Vs)
        values = [hard, hard / 2, 2 * hard, hard / 5]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A $100\\,\\text{{mL}}$ water sample required ${V}\\,\\text{{mL}}$ of $0.01\\,\\text{{M}}$ EDTA for "
                f"complete titration. The hardness as $\\text{{CaCO}}_3$ is (in mg/L)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Hardness (mg/L as CaCO3) $= \\dfrac{V_{\\text{EDTA}}\\cdot M_{\\text{EDTA}}\\cdot 100000}{V_{\\text{sample}}}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the EDTA formula", "bodyLatex": f"Hardness $= \\dfrac{{{V}\\times 0.01 \\times 100000}}{{{Vs}}} = {latex_expr(hard)}\\,\\text{{mg/L}}$."},
                ],
                "verification_note": f"sympy: hard = V*M*100000/Vs = {hard} mg/L.",
            },
        }
