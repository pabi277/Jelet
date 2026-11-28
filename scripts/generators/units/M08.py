"""M08 · Partial Differentiation — SymPy-verified procedural generators.

Euler's theorem on homogeneous functions, first partial derivatives at a point,
implicit differentiation, and the total-differential (error-propagation) linearisation.
All coefficients are rendered through sympy so unit coefficients simplify cleanly.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class M08Euler(BaseGenerator):
    unit_id = "M08"; subject_id = "MATH"; template = "euler_homogeneous"
    difficulty = "medium"; tags = ["partial-differentiation", "euler-theorem", "homogeneous"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        x0 = sp.Integer(rng.choice([1, 2]))
        y0 = sp.Integer(rng.choice([1, 2]))
        x, y = sp.symbols("x y")
        f = x**2 + a * x * y + y**2
        f0 = sp.simplify(f.subs({x: x0, y: y0}))
        fx = sp.diff(f, x); fy = sp.diff(f, y)
        euler = sp.simplify(x0 * fx.subs({x: x0, y: y0}) + y0 * fy.subs({x: x0, y: y0}))
        values = [euler, f0, 3 * f0, sp.Integer(0)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Let $f(x,y)={latex_expr(f)}$. By Euler's theorem for this degree-2 homogeneous "
                f"function, the value of $x\\dfrac{{\\partial f}}{{\\partial x}}+y\\dfrac{{\\partial f}}{{\\partial y}}$ "
                f"at $(x,y)=({x0},{y0})$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For a homogeneous function of degree $n$, $x f_x + y f_y = n f$; here $n=2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Partial derivatives",
                     "bodyLatex": f"$f_x = {latex_expr(fx)}$, $f_y = {latex_expr(fy)}$."},
                    {"stepNumber": 2, "title": "Euler sum at the point",
                     "bodyLatex": f"At $({x0},{y0})$: $x f_x + y f_y = 2 f = 2\\cdot{latex_expr(f0)} = {latex_expr(euler)}$."},
                ],
                "verification_note": f"sympy: euler = 2*f0 = {euler}.",
            },
        }


class M08FirstPartial(BaseGenerator):
    unit_id = "M08"; subject_id = "MATH"; template = "first_partial"
    difficulty = "easy"; tags = ["partial-differentiation", "first-partial"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3, 4]))
        b = sp.Integer(rng.choice([1, 2, 3]))
        x0 = sp.Integer(rng.choice([1, 2, 3]))
        y0 = sp.Integer(rng.choice([2, 3, 4]))
        x, y = sp.symbols("x y")
        f = x**3 * y**2 + a * x * y + b
        fx = sp.diff(f, x)
        val = sp.simplify(fx.subs({x: x0, y: y0}))
        # distractors: treated y^2 as y, sign error, evaluate f not fx
        wrong1 = sp.simplify(3 * x0**2 * y0 + a * y0)          # treated y^2 as y
        wrong2 = sp.simplify(-(3 * x0**2 * y0**2 + a * y0))     # sign error
        fval = sp.simplify(f.subs({x: x0, y: y0}))
        values = [val, wrong1, wrong2, fval]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For $f(x,y)={latex_expr(f)}$, the value of $\\dfrac{{\\partial f}}{{\\partial x}}$ at "
                f"$({x0},{y0})$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Differentiate w.r.t. $x$ treating $y$ as constant: $\\partial_x(x^3 y^2)=3x^2 y^2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Partial w.r.t. x",
                     "bodyLatex": f"$f_x = {latex_expr(fx)}$."},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"At $({x0},{y0})$: $f_x = {latex_expr(val)}$."},
                ],
                "verification_note": f"sympy: fx = {latex_expr(fx)}; at point = {val}.",
            },
        }


class M08Implicit(BaseGenerator):
    unit_id = "M08"; subject_id = "MATH"; template = "implicit_diff"
    difficulty = "hard"; tags = ["partial-differentiation", "implicit-differentiation"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        x0 = sp.Integer(rng.choice([1, 2]))
        y0 = sp.Integer(rng.choice([1, 2, 3]))
        x, y = sp.symbols("x y")
        # build the curve symbolically and render it (so the stem matches the maths exactly)
        F = x**2 + y**2 + 2 * a * x * y
        yp = -sp.diff(F, x) / sp.diff(F, y)
        yp = sp.simplify(yp)
        val = sp.simplify(yp.subs({x: x0, y: y0}))
        # ensure val is a finite nonzero rational so the scaled distractors stay distinct
        if val == 0 or not val.is_finite:
            raise AssertionError("implicit_diff: degenerate derivative")
        values = [val, -val, 2 * val, val / 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Given $F(x,y)={latex_expr(F)} = k$ defines $y$ implicitly as a function of $x$, "
                f"the value of $\\dfrac{{dy}}{{dx}}$ at $({x0},{y0})$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Differentiate implicitly: $F_x + F_y \\cdot y' = 0 \\Rightarrow y' = -F_x/F_y$.",
                "steps": [
                    {"stepNumber": 1, "title": "Implicit derivative",
                     "bodyLatex": f"$F_x = {latex_expr(sp.diff(F, x))}$, $F_y = {latex_expr(sp.diff(F, y))}$, so $y' = -F_x/F_y = {latex_expr(yp)}$."},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"At $({x0},{y0})$: $y' = {latex_expr(val)}$."},
                ],
                "verification_note": f"sympy: dy/dx = {latex_expr(val)} at point.",
            },
        }


class M08TotalDifferential(BaseGenerator):
    unit_id = "M08"; subject_id = "MATH"; template = "total_differential"
    difficulty = "medium"; tags = ["partial-differentiation", "total-differential", "error-propagation"]

    def make(self, rng: SeededRNG):
        x = sp.Integer(rng.choice([10, 20, 30]))
        y = sp.Integer(rng.choice([4, 5, 6]))
        dx = sp.Rational(1, rng.choice([10, 20]))     # 0.1 or 0.05
        dy = sp.Rational(1, rng.choice([5, 10]))      # 0.2 or 0.1
        # z = x*y, dz = y dx + x dy
        dz = sp.simplify(y * dx + x * dy)
        values = [dz, x * dx + y * dy, (x + y) * (dx + dy), dx * dy]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For $z = xy$, the total differential $\\Delta z \\approx y\\,\\Delta x + x\\,\\Delta y$ with "
                f"$x={x}$, $y={y}$, $\\Delta x={latex_expr(dx)}$, $\\Delta y={latex_expr(dy)}$ gives"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "First-order total differential of $z=xy$ is $dz = y\\,dx + x\\,dy$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the linearisation",
                     "bodyLatex": f"$dz = {y}\\cdot{latex_expr(dx)} + {x}\\cdot{latex_expr(dy)} = {latex_expr(dz)}$."},
                ],
                "verification_note": f"sympy: dz = y*dx + x*dy = {dz}.",
            },
        }
