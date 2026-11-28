"""C01 · Atomic Structure — SymPy-verified procedural generators.

de Broglie wavelength (λ=h/p), Bohr radius (r=n²a₀), orbital energy
(E=−13.6/n² eV), and number of electrons in a shell (2n²).
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class C01DeBroglie(BaseGenerator):
    unit_id = "C01"; subject_id = "CHEM"; template = "atom_debroglie"
    difficulty = "medium"; tags = ["atomic-structure", "debroglie"]

    def make(self, rng: SeededRNG):
        h = sp.Integer(rng.choice([2, 3, 4]))
        p = sp.Integer(rng.choice([2, 3, 4, 5]))
        lam = sp.simplify(h / p)
        values = [lam, p / h, lam / 2, lam + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [lam, lam + 1, lam - 1, lam + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A particle has momentum $p={p}$ and Planck's constant $h={h}$. "
                f"The de Broglie wavelength $\\lambda$ is (consistent SI units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\lambda=\\dfrac{h}{p}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply λ = h/p",
                     "bodyLatex": f"$\\lambda = \\frac{{{h}}}{{{p}}} = {latex_expr(lam)}$."},
                ],
                "verification_note": f"sympy: lambda = h/p = {lam}.",
            },
        }


class C01BohrRadius(BaseGenerator):
    unit_id = "C01"; subject_id = "CHEM"; template = "atom_bohr_radius"
    difficulty = "easy"; tags = ["atomic-structure", "bohr"]

    def make(self, rng: SeededRNG):
        a0 = sp.Integer(rng.choice([1, 2, 3, 4]))
        n = sp.Integer(rng.choice([2, 3, 4, 5]))
        r = sp.simplify(n**2 * a0)
        values = [r, n * a0, r / 2, r + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [r, r + 1, r - 1, r + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"In the Bohr model, the ground-state radius is $a_0={a0}$. For an orbit with "
                f"principal quantum number $n={n}$, the radius $r$ is (consistent SI units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$r=n^2 a_0$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply r = n²a₀",
                     "bodyLatex": f"$r = {n}^2\\cdot{a0} = {latex_expr(r)}$."},
                ],
                "verification_note": f"sympy: r = n^2*a0 = {r}.",
            },
        }


class C01OrbitalEnergy(BaseGenerator):
    unit_id = "C01"; subject_id = "CHEM"; template = "atom_orbital_energy"
    difficulty = "medium"; tags = ["atomic-structure", "energy"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 12]))
        E = sp.simplify(-sp.Rational(136, 10) / n**2)
        values = [E, -sp.Rational(136, 10) / n, E / 2, E - 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [E, E - 1, E + 1, E - 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The energy of an electron in the $n$-th Bohr orbit is $E=-\dfrac{{13.6}}{{{n}^2}}$ eV. "
                f"For $n={n}$, the energy $E$ is (consistent SI units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$E=-\dfrac{13.6}{n^2}\\,\\text{eV}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply E = -13.6/n²",
                     "bodyLatex": f"$E = -\\frac{{13.6}}{{{n}^2}} = {latex_expr(E)}\\,\\text{{eV}}$."},
                ],
                "verification_note": f"sympy: E = -13.6/n^2 = {E}.",
            },
        }


class C01ShellElectrons(BaseGenerator):
    unit_id = "C01"; subject_id = "CHEM"; template = "atom_shell_electrons"
    difficulty = "easy"; tags = ["atomic-structure", "shell"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([3, 4, 5, 6, 7, 8, 9, 10, 11, 12]))
        e = sp.simplify(2 * n**2)
        values = [e, n**2, e / 2, e + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [e, e + 1, e - 1, e + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The maximum number of electrons in the $n$-th shell is $2n^2$. "
                f"For $n={n}$, this maximum is (consistent SI units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$N_{\\max}=2n^2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply Nmax = 2n²",
                     "bodyLatex": f"$N_{{\\max}} = 2\\cdot{n}^2 = {latex_expr(e)}$."},
                ],
                "verification_note": f"sympy: Nmax = 2*n^2 = {e}.",
            },
        }
