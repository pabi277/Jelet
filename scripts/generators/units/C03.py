"""C03 · Acids, Bases & Salts — SymPy-verified procedural generators.

Molarity (M = moles/volume), normality (N = eq/volume), moles from mass
(moles = mass/molar mass), and pH (pH = −log[H⁺]).
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class C03Molarity(BaseGenerator):
    unit_id = "C03"; subject_id = "CHEM"; template = "acid_molarity"
    difficulty = "easy"; tags = ["acids-bases", "molarity"]

    def make(self, rng: SeededRNG):
        mol = sp.Integer(rng.choice([1, 2, 3, 4]))
        V = sp.Integer(rng.choice([1, 2, 4, 5]))
        M = sp.simplify(mol / V)
        values = [M, mol * V, M / 2, M + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [M, M + 1, M - 1, M + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A solution contains $n={mol}$ moles of solute dissolved in $V={V}\\,\\text{{L}}$. "
                f"The molarity $M$ is (concentrations in mol/L, SI-compatible units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$M=\\dfrac{\\text{{moles}}}{\\text{{litres}}}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply M = moles/L",
                     "bodyLatex": f"$M = \\frac{{{mol}}}{{{V}}} = {latex_expr(M)}\\,\\text{{M}}$."},
                ],
                "verification_note": f"sympy: M = mol/V = {M}.",
            },
        }


class C03Normality(BaseGenerator):
    unit_id = "C03"; subject_id = "CHEM"; template = "acid_normality"
    difficulty = "medium"; tags = ["acids-bases", "normality"]

    def make(self, rng: SeededRNG):
        eq = sp.Integer(rng.choice([2, 4, 6, 8]))
        V = sp.Integer(rng.choice([1, 2, 4]))
        N = sp.simplify(eq / V)
        values = [N, eq * V, N / 2, N + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [N, N + 1, N - 1, N + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A solution contains $E={eq}$ equivalents of solute in $V={V}\\,\\text{{L}}$. "
                f"The normality $N$ is (concentrations in mol/L, SI-compatible units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$N=\\dfrac{\\text{{equivalents}}}{\\text{{litres}}}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply N = eq/L",
                     "bodyLatex": f"$N = \\frac{{{eq}}}{{{V}}} = {latex_expr(N)}\\,\\text{{N}}$."},
                ],
                "verification_note": f"sympy: N = eq/V = {N}.",
            },
        }


class C03MolesFromMass(BaseGenerator):
    unit_id = "C03"; subject_id = "CHEM"; template = "acid_moles_mass"
    difficulty = "easy"; tags = ["acids-bases", "moles"]

    def make(self, rng: SeededRNG):
        mass = sp.Integer(rng.choice([10, 20, 30, 40]))
        MM = sp.Integer(rng.choice([2, 4, 5, 10]))
        n = sp.simplify(mass / MM)
        values = [n, mass * MM, n / 2, n + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [n, n + 1, n - 1, n + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A sample has mass $m={mass}\\,\\text{{g}}$ and molar mass $M={MM}\\,\\text{{g/mol}}$. "
                f"The number of moles is (concentrations in mol/L, SI-compatible units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$n=\\dfrac{\\text{{mass}}}{\\text{{molar mass}}}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply n = mass/MM",
                     "bodyLatex": f"$n = \\frac{{{mass}}}{{{MM}}} = {latex_expr(n)}$."},
                ],
                "verification_note": f"sympy: n = mass/MM = {n}.",
            },
        }


class C03PhValue(BaseGenerator):
    unit_id = "C03"; subject_id = "CHEM"; template = "acid_ph"
    difficulty = "medium"; tags = ["acids-bases", "ph"]

    def make(self, rng: SeededRNG):
        # choose [H+] as a power of 10 so pH is a clean integer
        k = sp.Integer(rng.choice([1, 2, 3, 4, 5, 6, 7, 8, 9, 10]))
        H = sp.Rational(1, 10**k)
        ph = sp.simplify(-sp.log(H, 10))
        values = [ph, k, ph / 2, ph + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [ph, ph + 1, ph - 1, ph + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A solution has hydrogen-ion concentration $[H^+]=10^{{-{k}}}\\,\\text{{M}}$. "
                f"The pH of the solution is (concentrations in mol/L, SI-compatible units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\text{{pH}}=-\\log_{10}[H^+]$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply pH = −log₁₀[H⁺]",
                     "bodyLatex": f"$\\text{{pH}} = -\\log_{{10}}\\left(10^{{-{k}}}\\right) = {latex_expr(ph)}$."},
                ],
                "verification_note": f"sympy: pH = -log10(10^-k) = {ph}.",
            },
        }
