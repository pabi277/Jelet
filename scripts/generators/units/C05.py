"""C05 · Chemical Equilibrium — SymPy-verified procedural generators.

Equilibrium constant Kc (from concentrations), degree of dissociation
(α from Kc and initial concentration), reaction quotient Q, and the
relation Kp = Kc(RT)^Δn.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class C05EquilibriumConstant(BaseGenerator):
    unit_id = "C05"; subject_id = "CHEM"; template = "equil_kc"
    difficulty = "medium"; tags = ["equilibrium", "kc"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        b = sp.Integer(rng.choice([1, 2, 3]))
        # Kc = [A]^a * [B]^b  with clean concentrations
        ca = sp.Rational(rng.choice([1, 2, 3]), rng.choice([1, 2]))
        cb = sp.Rational(rng.choice([1, 2, 3]), rng.choice([1, 2]))
        Kc = sp.simplify(ca**a * cb**b)
        values = [Kc, ca * cb, Kc / 2, Kc + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [Kc, Kc + 1, Kc - 1, Kc + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"At equilibrium $[A]={latex_expr(ca)}$ and $[B]={latex_expr(cb)}$. For the reaction "
                f"$A\\rightleftharpoons B$ with $K_c=[A]^a[B]^b$ where $a={a}$, $b={b}$, "
                f"the equilibrium constant $K_c$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$K_c=[A]^a[B]^b$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply Kc = [A]^a · [B]^b",
                     "bodyLatex": f"$K_c = {latex_expr(ca)}^{a}\\cdot{latex_expr(cb)}^{b} = {latex_expr(Kc)}$."},
                ],
                "verification_note": f"sympy: Kc = ca^a * cb^b = {Kc}.",
            },
        }


class C05DegreeDissociation(BaseGenerator):
    unit_id = "C05"; subject_id = "CHEM"; template = "equil_alpha"
    difficulty = "hard"; tags = ["equilibrium", "dissociation"]

    def make(self, rng: SeededRNG):
        C = sp.Integer(rng.choice([1, 2, 4]))
        # Kc = C*alpha^2 / (1-alpha^2) for AB <-> A + B ; choose alpha cleanly
        alpha = sp.Rational(rng.choice([1, 2, 3]), rng.choice([4, 5, 10]))
        Kc = sp.simplify(C * alpha**2 / (1 - alpha**2))
        values = [alpha, Kc, alpha / 2, alpha + sp.Rational(1, 20)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [alpha, alpha + sp.Rational(1, 20), alpha - sp.Rational(1, 20), alpha + sp.Rational(1, 10)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For the dissociation $AB\\rightleftharpoons A+B$, the initial concentration is "
                f"$C={C}$ and the equilibrium constant is $K_c={latex_expr(Kc)}$. "
                f"The degree of dissociation $\\alpha$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$K_c=\\dfrac{C\\alpha^2}{1-\\alpha^2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Solve Kc = Cα²/(1−α²) for α",
                     "bodyLatex": f"$\\alpha = {latex_expr(alpha)}$."},
                ],
                "verification_note": f"sympy: alpha = {alpha} (Kc = {Kc}).",
            },
        }


class C05ReactionQuotient(BaseGenerator):
    unit_id = "C05"; subject_id = "CHEM"; template = "equil_quotient"
    difficulty = "medium"; tags = ["equilibrium", "quotient"]

    def make(self, rng: SeededRNG):
        p = sp.Rational(rng.choice([1, 2, 3]), rng.choice([1, 2]))
        q = sp.Rational(rng.choice([1, 2, 3]), rng.choice([1, 2]))
        Q = sp.simplify(p / q)
        values = [Q, p * q, Q / 2, Q + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [Q, Q + 1, Q - 1, Q + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For a reaction, the product concentrations give numerator $={latex_expr(p)}$ and "
                f"the reactant concentrations give denominator $={latex_expr(q)}$. "
                f"The reaction quotient $Q$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$Q=\\dfrac{\\text{{products}}}{\\text{{reactants}}}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply Q = products/reactants",
                     "bodyLatex": f"$Q = \\frac{{{latex_expr(p)}}}{{{latex_expr(q)}}} = {latex_expr(Q)}$."},
                ],
                "verification_note": f"sympy: Q = p/q = {Q}.",
            },
        }


class C05KpKcRelation(BaseGenerator):
    unit_id = "C05"; subject_id = "CHEM"; template = "equil_kp_kc"
    difficulty = "hard"; tags = ["equilibrium", "kp"]

    def make(self, rng: SeededRNG):
        Kc = sp.Rational(rng.choice([1, 2, 4]), rng.choice([1, 2]))
        RT = sp.Integer(rng.choice([2, 4, 8]))
        dn = sp.Integer(rng.choice([1, 2]))
        Kp = sp.simplify(Kc * RT**dn)
        values = [Kp, Kc * RT, Kp / 2, Kp + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [Kp, Kp + 1, Kp - 1, Kp + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For a gaseous reaction, $K_c={latex_expr(Kc)}$, $RT={RT}$ and the change in "
                f"number of moles $\\Delta n={dn}$. The relation $K_p=K_c(RT)^{{\\Delta n}}$ gives $K_p$ as"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$K_p=K_c(RT)^{\\Delta n}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply Kp = Kc(RT)^Δn",
                     "bodyLatex": f"$K_p = {latex_expr(Kc)}\\cdot{RT}^{{{dn}}} = {latex_expr(Kp)}$."},
                ],
                "verification_note": f"sympy: Kp = Kc*(RT)^dn = {Kp}.",
            },
        }
