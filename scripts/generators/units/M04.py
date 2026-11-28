"""M04 · Co-ordinate Geometry (2D) — SymPy-verified procedural generators.

Distance between two points, slope of a line, y-intercept of a line, and the
y-value of a line at a given x. Distance uses Pythagorean triples for clean answers.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class M04Distance(BaseGenerator):
    unit_id = "M04"; subject_id = "MATH"; template = "coord_distance"
    difficulty = "easy"; tags = ["coordinate-geometry", "distance"]

    def make(self, rng: SeededRNG):
        dx, dy = rng.choice([(3, 4), (5, 12), (6, 8), (8, 15), (9, 12)])
        dx = sp.Integer(dx); dy = sp.Integer(dy)
        x1 = sp.Integer(rng.choice([0, 1, 2]))
        y1 = sp.Integer(rng.choice([0, 1, 2]))
        x2 = sp.Integer(x1 + dx)
        y2 = sp.Integer(y1 + dy)
        dist = sp.simplify(sp.sqrt(dx**2 + dy**2))
        values = [dist, dx, dy, sp.sqrt(dx**2 + dy**2) + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [dist, dist + 1, dist - 1, dist + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The distance between the points $({x1},{y1})$ and $({x2},{y2})$ with "
                f"$x_1={x1}$, $y_1={y1}$, $x_2={x2}$, $y_2={y2}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$d=\\sqrt{(x_2-x_1)^2+(y_2-y_1)^2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the distance formula",
                     "bodyLatex": f"$d = \\sqrt{{({x2}-{x1})^2+({y2}-{y1})^2}} = \\sqrt{{{dx}^2+{dy}^2}} = {latex_expr(dist)}$."},
                ],
                "verification_note": f"sympy: d = sqrt(dx^2+dy^2) = {dist}.",
            },
        }


class M04Slope(BaseGenerator):
    unit_id = "M04"; subject_id = "MATH"; template = "coord_slope"
    difficulty = "easy"; tags = ["coordinate-geometry", "slope"]

    def make(self, rng: SeededRNG):
        dx = sp.Integer(rng.choice([2, 3, 4]))
        dy = sp.Integer(rng.choice([2, 3, 4, 6]))
        x1 = sp.Integer(rng.choice([0, 1]))
        y1 = sp.Integer(rng.choice([0, 1]))
        x2 = x1 + dx
        y2 = y1 + dy
        slope = sp.simplify(dy / dx)
        values = [slope, dx / dy, -slope, dy - dx]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [slope, slope + 1, slope - 1, slope + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The slope of the line through $({x1},{y1})$ and $({x2},{y2})$ with "
                f"$x_1={x1}$, $y_1={y1}$, $x_2={x2}$, $y_2={y2}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$m=\\dfrac{y_2-y_1}{x_2-x_1}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Rise over run",
                     "bodyLatex": f"$m = \\frac{{{y2}-{y1}}}{{{x2}-{x1}}} = \\frac{{{dy}}}{{{dx}}} = {latex_expr(slope)}$."},
                ],
                "verification_note": f"sympy: m = dy/dx = {slope}.",
            },
        }


class M04YIntercept(BaseGenerator):
    unit_id = "M04"; subject_id = "MATH"; template = "coord_y_intercept"
    difficulty = "medium"; tags = ["coordinate-geometry", "line"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([2, 3, 4]))
        x0 = sp.Integer(rng.choice([1, 2]))
        y0 = sp.Integer(rng.choice([3, 4, 5]))
        c = sp.simplify(y0 - m * x0)
        values = [c, y0 + m * x0, -c, y0 - m]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [c, c + 1, c - 1, c + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A line has slope $m={m}$ and passes through the point $({x0},{y0})$ with "
                f"$m={m}$, $x_0={x0}$, $y_0={y0}$. Its y-intercept is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For $y=mx+c$ through $(x_0,y_0)$: $c=y_0-mx_0$.",
                "steps": [
                    {"stepNumber": 1, "title": "Solve for c",
                     "bodyLatex": f"$c = y_0 - m x_0 = {y0} - {m}\\cdot{x0} = {latex_expr(c)}$."},
                ],
                "verification_note": f"sympy: c = y0 - m*x0 = {c}.",
            },
        }


class M04LineAtX(BaseGenerator):
    unit_id = "M04"; subject_id = "MATH"; template = "coord_line_at_x"
    difficulty = "medium"; tags = ["coordinate-geometry", "line"]

    def make(self, rng: SeededRNG):
        x1 = sp.Integer(rng.choice([0, 1]))
        y1 = sp.Integer(rng.choice([2, 3]))
        x2 = sp.Integer(rng.choice([3, 4]))
        y2 = sp.Integer(rng.choice([5, 6, 7]))
        x0 = sp.Integer(rng.choice([2, 5]))
        slope = sp.simplify((y2 - y1) / (x2 - x1))
        y_at = sp.simplify(y1 + slope * (x0 - x1))
        values = [y_at, y1 + slope * (x0 + 1), y2 + slope * (x0 - x2), y_at + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [y_at, y_at + 1, y_at - 1, y_at + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The line through $({x1},{y1})$ and $({x2},{y2})$ with $x_1={x1}$, $y_1={y1}$, "
                f"$x_2={x2}$, $y_2={y2}$, evaluated at $x=x_0$ with $x_0={x0}$, gives $y$ equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Using point-slope form: $y=y_1+\\dfrac{y_2-y_1}{x_2-x_1}(x-x_1)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Point-slope evaluation",
                     "bodyLatex": f"$y = {y1} + \\frac{{{y2}-{y1}}}{{{x2}-{x1}}}({x0}-{x1}) = {latex_expr(y_at)}$."},
                ],
                "verification_note": f"sympy: y(x0) = y1 + slope*(x0-x1) = {y_at}.",
            },
        }
