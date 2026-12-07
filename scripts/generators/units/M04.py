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


# --------------------------------------------------------------------------- #
# Phase 20 — 100% zero-gap M04 expansion (82 new templates, 4 questions each:
# 77 Tier-1 PYQ-backed + 5 Tier-2 canonical syllabus gaps).
# Stems state every drawn parameter in canonical ``$p=...$`` form so
# verify_bank.py SPECS re-derive every answer independently.
# --------------------------------------------------------------------------- #
def _par(v) -> str:
    """Render ``v`` via ``latex_expr`` and parenthesise negative expressions."""
    v = sp.simplify(v)
    s = latex_expr(v)
    if v.is_real and v < 0:
        return f"({s})"
    return s


def _dw(ans, cands, k=3, positive=False):
    """Return ``k`` distinct finite SymPy distractors != ``ans``."""
    ans = sp.radsimp(sp.simplify(ans))
    ans_f = float(ans.evalf())
    step_unit = sp.pi / 12 if ans.has(sp.pi) else sp.Integer(1)
    fallbacks = [ans + t * step_unit for s_ in range(1, 16) for t in (s_, -s_)]
    out = []
    out_f = []
    for raw in list(cands) + fallbacks:
        v = sp.radsimp(raw)
        if v in (sp.zoo, sp.oo, -sp.oo, sp.nan) or not (v.is_real and v.is_finite):
            continue
        vf = float(v.evalf())
        if positive and not (vf > 1e-12 and v > 0):
            continue
        if abs(vf - ans_f) <= 1e-9 and sp.simplify(v - ans) == 0:
            continue
        dup = False
        for w, wf in zip(out, out_f):
            if abs(vf - wf) <= 1e-9 and sp.simplify(v - w) == 0:
                dup = True
                break
        if not dup:
            out.append(sp.simplify(v))
            out_f.append(vf)
        if len(out) == k:
            break
    if len(out) < k:
        raise AssertionError("not enough distinct distractors")
    return out


_TRIPS = [
    (3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13),
    (8, 15, 17), (15, 8, 17), (6, 8, 10), (8, 6, 10),
    (7, 24, 25), (24, 7, 25), (9, 12, 15), (12, 9, 15),
    (12, 16, 20), (16, 12, 20), (20, 21, 29), (21, 20, 29),
]


# =========================================================================== #
# Block 1 — Polar Coordinates & Polar Equations of Curves (8 templates)
# =========================================================================== #


class M04PolarToCartesianSum(BaseGenerator):
    """Tier 2 (canonical M04 syllabus: polar-to-Cartesian conversion)."""
    unit_id = "M04"; subject_id = "MATH"; template = "polar_to_cartesian_sum"
    difficulty = "easy"; tags = ["coordinate-geometry", "polar-coordinates"]

    def make(self, rng: SeededRNG):
        r = sp.Integer(rng.choice([2, 4, 6, 8, 10, 12]))
        theta = rng.choice([
            sp.pi / 6, sp.pi / 4, sp.pi / 3, 2 * sp.pi / 3,
            5 * sp.pi / 6, -sp.pi / 6, -sp.pi / 3,
        ])
        x = sp.simplify(r * sp.cos(theta))
        y = sp.simplify(r * sp.sin(theta))
        ans = sp.simplify(x + y)
        if ans == 0:
            raise AssertionError("zero sum")
        slips = _dw(ans, [x - y, y - x, x, y, -ans])
        options, correct = build_options(rng, [ans] + slips, [0])
        th_l = latex_expr(theta)
        return {
            "stem": (
                f"A point $P$ has polar coordinates $(r,\\theta)$ with $r={r}$ and "
                f"$\\theta={th_l}$. If $(x,y)$ are its Cartesian coordinates, then "
                f"$x+y$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(r), str(theta)),
            "solution": {
                "conceptSummary": "$x=r\\cos\\theta$ and $y=r\\sin\\theta$.",
                "steps": [
                    {"stepNumber": 1, "title": "Evaluate x and y",
                     "bodyLatex": (f"$x = {r}\\cos\\left({th_l}\\right) = {latex_expr(x)}$ and "
                                   f"$y = {r}\\sin\\left({th_l}\\right) = {latex_expr(y)}$.")},
                    {"stepNumber": 2, "title": "Add the Cartesian coordinates",
                     "bodyLatex": f"$x+y = {latex_expr(x)} + {_par(y)} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: r*(cos(theta)+sin(theta)) = {ans}.",
            },
        }


class M04CartesianToPolarAngle(BaseGenerator):
    """Tier 2 (canonical M04 syllabus: Cartesian-to-polar principal angle)."""
    unit_id = "M04"; subject_id = "MATH"; template = "cartesian_to_polar_angle"
    difficulty = "medium"; tags = ["coordinate-geometry", "polar-coordinates"]

    def make(self, rng: SeededRNG):
        k = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        ux, uy = rng.choice([
            (-sp.Integer(1), sp.Integer(1)),
            (-sp.Integer(1), -sp.Integer(1)),
            (sp.Integer(1), -sp.Integer(1)),
            (-sp.sqrt(3), sp.Integer(1)),
            (sp.Integer(1), -sp.sqrt(3)),
            (-sp.Integer(1), sp.sqrt(3)),
            (-sp.sqrt(3), -sp.Integer(1)),
            (sp.sqrt(3), -sp.Integer(1)),
        ])
        x0 = sp.simplify(k * ux)
        y0 = sp.simplify(k * uy)
        ans = sp.simplify(sp.atan2(y0, x0))
        ref = sp.simplify(sp.atan(sp.Abs(y0 / x0)))
        slips = _dw(ans, [-ans, ref, -ref, sp.pi - sp.Abs(ans)])
        options, correct = build_options(rng, [ans] + slips, [0])
        x0_l, y0_l = latex_expr(x0), latex_expr(y0)
        return {
            "stem": (
                f"For the Cartesian point $P(x_0,y_0)$ with $x_0={x0_l}$ and "
                f"$y_0={y0_l}$, its principal polar angle $\\theta\\in(-\\pi,\\pi]$ "
                f"(with $r>0$) is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (str(ux), str(uy), int(k)),
            "solution": {
                "conceptSummary": "For $r>0$, $\\theta=\\operatorname{atan2}(y_0,x_0)\\in(-\\pi,\\pi]$ determined by the quadrant of $(x_0,y_0)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Find the acute reference angle",
                     "bodyLatex": f"$\\left|\\dfrac{{y_0}}{{x_0}}\\right| = \\left|\\dfrac{{{y0_l}}}{{{x0_l}}}\\right| = {latex_expr(sp.Abs(y0 / x0))}$, giving reference angle $\\alpha = {latex_expr(ref)}$."},
                    {"stepNumber": 2, "title": "Place the angle in the quadrant of P",
                     "bodyLatex": f"Using the signs of $x_0={x0_l}$ and $y_0={y0_l}$, $\\theta = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: atan2(y0, x0) = {ans}.",
            },
        }


class M04PolarDistancePoints(BaseGenerator):
    """Tier 2 (canonical M04 syllabus: distance between two polar points)."""
    unit_id = "M04"; subject_id = "MATH"; template = "polar_distance_points"
    difficulty = "medium"; tags = ["coordinate-geometry", "polar-coordinates", "distance"]

    def make(self, rng: SeededRNG):
        r1 = sp.Integer(rng.choice([2, 3, 4, 5, 6]))
        r2 = sp.Integer(rng.choice([3, 4, 5, 6, 8]))
        t1, t2 = rng.choice([
            (sp.pi / 6, sp.pi / 2),
            (sp.pi / 12, 5 * sp.pi / 12),
            (sp.pi / 6, 5 * sp.pi / 6),
            (sp.pi / 4, 11 * sp.pi / 12),
            (sp.pi / 12, 3 * sp.pi / 4),
            (sp.pi / 3, 2 * sp.pi / 3),
            (sp.pi / 6, 2 * sp.pi / 3),
        ])
        d_sq = sp.simplify(r1**2 + r2**2 - 2 * r1 * r2 * sp.cos(t1 - t2))
        ans = sp.simplify(sp.sqrt(d_sq))
        plus_d = sp.simplify(sp.sqrt(r1**2 + r2**2 + 2 * r1 * r2 * sp.cos(t1 - t2)))
        slips = _dw(ans, [plus_d, sp.sqrt(r1**2 + r2**2), sp.Abs(r1 - r2) + 1, r1 + r2], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        t1_l, t2_l = latex_expr(t1), latex_expr(t2)
        return {
            "stem": (
                f"In polar coordinates, the distance between the points "
                f"$P(r_1,\\theta_1)$ and $Q(r_2,\\theta_2)$ with $r_1={r1}$, "
                f"$\\theta_1={t1_l}$, $r_2={r2}$ and $\\theta_2={t2_l}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (frozenset({(int(r1), str(t1)), (int(r2), str(t2))}),),
            "solution": {
                "conceptSummary": "$PQ = \\sqrt{r_1^2 + r_2^2 - 2r_1 r_2\\cos(\\theta_1-\\theta_2)}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Compute the included polar angle",
                     "bodyLatex": f"$|\\theta_2 - \\theta_1| = {latex_expr(sp.Abs(t2 - t1))}$, so $\\cos(\\theta_1-\\theta_2) = {latex_expr(sp.cos(t1 - t2))}$."},
                    {"stepNumber": 2, "title": "Apply the polar distance formula",
                     "bodyLatex": f"$PQ = \\sqrt{{{r1}^2 + {r2}^2 - 2\\cdot{r1}\\cdot{r2}\\cdot{_par(sp.cos(t1 - t2))}}} = \\sqrt{{{latex_expr(d_sq)}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: sqrt(r1^2+r2^2-2*r1*r2*cos(t1-t2)) = {ans}.",
            },
        }


class M04PolarCirclePoleRadius(BaseGenerator):
    """Tier 1 (JELET Legacy BSc 2018 Q33, BSc 2021 Q50): polar circle r = g cos theta + f sin theta."""
    unit_id = "M04"; subject_id = "MATH"; template = "polar_circle_pole_radius"
    difficulty = "easy"; tags = ["coordinate-geometry", "polar-coordinates", "circle"]

    def make(self, rng: SeededRNG):
        g0, f0, hyp = rng.choice(_TRIPS)
        sgn_g = rng.choice([1, -1])
        sgn_f = rng.choice([1, -1])
        g = sp.Integer(sgn_g * g0)
        f = sp.Integer(sgn_f * f0)
        ans = sp.simplify(sp.sqrt(g**2 + f**2) / 2)
        slips = _dw(ans, [sp.sqrt(g**2 + f**2), (sp.Abs(g) + sp.Abs(f)) / 2,
                          (g**2 + f**2) / 4, ans + 1], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"For the circle given in polar coordinates by "
                f"$r=g\\cos\\theta+f\\sin\\theta$ with $g={g}$ and $f={f}$, "
                f"the radius of the circle is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(g), int(f)),
            "solution": {
                "conceptSummary": "Multiplying $r=g\\cos\\theta+f\\sin\\theta$ by $r$ gives $x^2+y^2-gx-fy=0$, with centre $(g/2,f/2)$ and radius $\\frac{1}{2}\\sqrt{g^2+f^2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Convert to Cartesian form",
                     "bodyLatex": f"$r^2 = gx + fy \\iff x^2 + y^2 - {_par(g)}x - {_par(f)}y = 0$."},
                    {"stepNumber": 2, "title": "Read off the radius",
                     "bodyLatex": f"$R = \\dfrac{{1}}{{2}}\\sqrt{{{_par(g)}^2 + {_par(f)}^2}} = \\dfrac{{\\sqrt{{{g**2 + f**2}}}}}{{2}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: sqrt(g^2+f^2)/2 = {ans}.",
            },
        }


class M04PolarConicEccentricity(BaseGenerator):
    """Tier 1 (JELET Legacy BSc 2018 Q35): eccentricity of polar conic 1/r = A - B cos theta."""
    unit_id = "M04"; subject_id = "MATH"; template = "polar_conic_eccentricity"
    difficulty = "easy"; tags = ["coordinate-geometry", "polar-coordinates", "conics"]

    def make(self, rng: SeededRNG):
        A, B = rng.choice([
            (5, 3), (7, 4), (9, 5), (8, 3), (4, 7), (5, 8),
            (6, 5), (7, 2), (3, 5), (11, 6), (9, 4), (5, 9),
        ])
        A = sp.Integer(A); B = sp.Integer(B)
        ans = sp.simplify(B / A)
        slips = _dw(ans, [A / B, B / (A + B), sp.Abs(A - B) / A, B], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"The polar equation of a conic with focus at the pole is "
                f"$\\dfrac{{1}}{{r}}=A-B\\cos\\theta$, where $A={A}$ and $B={B}$. "
                f"Its eccentricity is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(A), int(B)),
            "solution": {
                "conceptSummary": "Standard polar conic $\\dfrac{l}{r}=1-e\\cos\\theta$: divide through by $A$ to get $l=\\dfrac{1}{A}$ and $e=\\dfrac{B}{A}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Normalise the constant term to 1",
                     "bodyLatex": f"Dividing both sides by ${A}$ gives $\\dfrac{{1/{A}}}{{r}} = 1 - \\dfrac{{{B}}}{{{A}}}\\cos\\theta$."},
                    {"stepNumber": 2, "title": "Identify the eccentricity",
                     "bodyLatex": f"Comparing with $\\dfrac{{l}}{{r}} = 1 - e\\cos\\theta$, the eccentricity is $e = \\dfrac{{{B}}}{{{A}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: e = B/A = {ans}.",
            },
        }


class M04PolarConicMinRadius(BaseGenerator):
    """Tier 1 (JELET 2026 Set A Q5): smallest radius vector on L/r = A - B cos theta."""
    unit_id = "M04"; subject_id = "MATH"; template = "polar_conic_min_radius"
    difficulty = "medium"; tags = ["coordinate-geometry", "polar-coordinates", "conics"]

    def make(self, rng: SeededRNG):
        A, B = rng.choice([
            (5, 2), (5, 3), (7, 2), (7, 3), (8, 3), (9, 4), (6, 1), (11, 4),
        ])
        L = sp.Integer(rng.choice([12, 14, 15, 18, 20, 21, 24, 28, 30]))
        A = sp.Integer(A); B = sp.Integer(B)
        ans = sp.simplify(L / (A + B))
        r_max = sp.simplify(L / (A - B))
        slips = _dw(ans, [r_max, L / A, (A + B) / L, L / B], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"A point moves on the polar conic $\\dfrac{{L}}{{r}}=A-B\\cos\\theta$ "
                f"with $L={L}$, $A={A}$ and $B={B}$. The length of the smallest radius "
                f"vector from the pole to the conic is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(L), int(A), int(B)),
            "solution": {
                "conceptSummary": "For $r(\\theta)=\\dfrac{L}{A-B\\cos\\theta}$ with $A>B>0$, $r$ is minimum when $A-B\\cos\\theta$ is maximum ($\\cos\\theta=-1$).",
                "steps": [
                    {"stepNumber": 1, "title": "Maximise the denominator",
                     "bodyLatex": f"Since $\\cos\\theta\\in[-1,1]$ and $B={B}>0$, the maximum of ${A}-{B}\\cos\\theta$ occurs at $\\cos\\theta=-1$ and equals ${A}+{B}={A+B}$."},
                    {"stepNumber": 2, "title": "Evaluate the minimum radius vector",
                     "bodyLatex": f"$r_{{\\min}} = \\dfrac{{{L}}}{{{A}+{B}}} = \\dfrac{{{L}}}{{{A+B}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: r_min = L/(A+B) = {ans}.",
            },
        }


class M04LineSectionFormula(BaseGenerator):
    """Tier 1 (JEE Main 2022/2024/2025): internal section formula."""
    unit_id = "M04"; subject_id = "MATH"; template = "line_section_formula"
    difficulty = "easy"; tags = ["coordinate-geometry", "section-formula"]

    def make(self, rng: SeededRNG):
        x1 = sp.Integer(rng.choice([-4, -2, -1, 1, 2, 3]))
        y1 = sp.Integer(rng.choice([-3, -1, 2, 4, 5]))
        x2 = sp.Integer(rng.choice([4, 5, 6, 7, 8]))
        y2 = sp.Integer(rng.choice([-4, -2, 1, 3, 6]))
        m, n = rng.choice([(1, 2), (2, 1), (2, 3), (3, 2), (1, 3), (3, 1), (2, 5), (3, 4)])
        m = sp.Integer(m); n = sp.Integer(n)
        if x1 == x2 and y1 == y2:
            raise AssertionError("identical points")
        xp = sp.simplify((m * x2 + n * x1) / (m + n))
        yp = sp.simplify((m * y2 + n * y1) / (m + n))
        ans = sp.simplify(xp + yp)
        ext_sum = sp.simplify(((m * x2 - n * x1) + (m * y2 - n * y1)) / (m - n))
        swap_sum = sp.simplify(((n * x2 + m * x1) + (n * y2 + m * y1)) / (m + n))
        mid_sum = sp.simplify((x1 + x2 + y1 + y2) / 2)
        slips = _dw(ans, [swap_sum, ext_sum, mid_sum, xp - yp])
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"Point $P(x_P,y_P)$ divides the segment joining $A(x_1,y_1)$ and "
                f"$B(x_2,y_2)$ internally in the ratio $m:n$, where $x_1={x1}$, "
                f"$y_1={y1}$, $x_2={x2}$, $y_2={y2}$, $m={m}$ and $n={n}$. "
                f"Then $x_P+y_P$ equals"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(x1), int(y1), int(x2), int(y2), int(m), int(n)),
            "solution": {
                "conceptSummary": "Internal division in ratio $m:n$: $P=\\left(\\dfrac{mx_2+nx_1}{m+n},\\dfrac{my_2+ny_1}{m+n}\\right)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Compute each coordinate of P",
                     "bodyLatex": f"$x_P = \\dfrac{{{m}\\cdot{_par(x2)}+{n}\\cdot{_par(x1)}}}{{{m}+{n}}} = {latex_expr(xp)}$ and $y_P = \\dfrac{{{m}\\cdot{_par(y2)}+{n}\\cdot{_par(y1)}}}{{{m}+{n}}} = {latex_expr(yp)}$."},
                    {"stepNumber": 2, "title": "Sum the coordinates",
                     "bodyLatex": f"$x_P + y_P = {latex_expr(xp)} + {_par(yp)} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: (m*(x2+y2)+n*(x1+y1))/(m+n) = {ans}.",
            },
        }


class M04LineCollinearParam(BaseGenerator):
    """Tier 1 (JELET 2023 Set A Q5; JEE Main 2022): collinearity of three points."""
    unit_id = "M04"; subject_id = "MATH"; template = "line_collinear_param"
    difficulty = "easy"; tags = ["coordinate-geometry", "collinearity"]

    def make(self, rng: SeededRNG):
        x1 = sp.Integer(rng.choice([-3, -2, -1, 1, 2]))
        y1 = sp.Integer(rng.choice([-2, 1, 3, 4]))
        dx = sp.Integer(rng.choice([2, 3, 4, 5]))
        dy = sp.Integer(rng.choice([-4, -3, -2, 2, 3, 5]))
        x2 = x1 + dx
        y2 = y1 + dy
        x3 = sp.Integer(rng.choice([-4, 5, 6, 7, 8]))
        if x3 in (x1, x2):
            raise AssertionError("duplicate x")
        ans = sp.simplify(y1 + dy * (x3 - x1) / dx)
        slips = _dw(ans, [y1 - dy * (x3 - x1) / dx, y1 + dx * (x3 - x1) / dy,
                          -ans, ans + 2])
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"If the three points $A(x_1,y_1)$, $B(x_2,y_2)$ and $C(x_3,k)$ are "
                f"collinear, where $x_1={x1}$, $y_1={y1}$, $x_2={x2}$, $y_2={y2}$ "
                f"and $x_3={x3}$, then $k$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(x1), int(y1), int(x2), int(y2), int(x3)),
            "solution": {
                "conceptSummary": "Three points are collinear iff $\\dfrac{y_2-y_1}{x_2-x_1}=\\dfrac{k-y_1}{x_3-x_1}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Equate the slopes of AB and AC",
                     "bodyLatex": f"$\\dfrac{{{y2}-{_par(y1)}}}{{{x2}-{_par(x1)}}} = \\dfrac{{k-{_par(y1)}}}{{{x3}-{_par(x1)}}}$, so $\\dfrac{{{dy}}}{{{dx}}} = \\dfrac{{k-{_par(y1)}}}{{{x3-x1}}}$."},
                    {"stepNumber": 2, "title": "Solve for k",
                     "bodyLatex": f"$k = {y1} + \\dfrac{{{dy}\\cdot{_par(x3 - x1)}}}{{{dx}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: y1 + (y2-y1)*(x3-x1)/(x2-x1) = {ans}.",
            },
        }


class M04LineTriangleAreaVertex(BaseGenerator):
    """Tier 1 (JELET 2023 Set A Q34; JEE Main 2024): shoelace area with vertex on line."""
    unit_id = "M04"; subject_id = "MATH"; template = "line_triangle_area_vertex"
    difficulty = "medium"; tags = ["coordinate-geometry", "triangle-area"]

    def make(self, rng: SeededRNG):
        x1 = sp.Integer(rng.choice([-2, -1, 0, 1, 2]))
        y1 = sp.Integer(rng.choice([-1, 0, 1, 2, 3]))
        x2 = sp.Integer(rng.choice([3, 4, 5, 6]))
        y2 = sp.Integer(rng.choice([-2, -1, 2, 4]))
        m = sp.Integer(rng.choice([1, 2, 3]))
        c = sp.Integer(rng.choice([1, 2, 3, 4]))
        t = sp.Integer(rng.choice([2, 3, 4, 5]))
        x3 = t
        y3 = m * t + c
        det2 = sp.Abs(x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
        if det2 == 0:
            raise AssertionError("collinear vertices")
        ans = sp.simplify(det2 / 2)
        slips = _dw(ans, [det2, det2 / 4, ans + sp.Rational(3, 2), sp.Abs(ans - 2)], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"A triangle $ABC$ has vertices $A(x_1,y_1)$, $B(x_2,y_2)$ and $C$ on the "
                f"line $y=mx+c$ with abscissa $x_3=t$, where $x_1={x1}$, $y_1={y1}$, "
                f"$x_2={x2}$, $y_2={y2}$, $m={m}$, $c={c}$ and $t={t}$. "
                f"The area of $\\triangle ABC$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(x1), int(y1), int(x2), int(y2), int(x3), int(y3)),
            "solution": {
                "conceptSummary": "Shoelace area: $\\Delta=\\frac{1}{2}|x_1(y_2-y_3)+x_2(y_3-y_1)+x_3(y_1-y_2)|$.",
                "steps": [
                    {"stepNumber": 1, "title": "Locate vertex C on y = mx + c",
                     "bodyLatex": f"At $x_3={t}$, $y_3 = {m}\\cdot{t}+{c} = {y3}$, so $C=({x3},{y3})$."},
                    {"stepNumber": 2, "title": "Apply the shoelace determinant",
                     "bodyLatex": (f"$\\Delta = \\dfrac{{1}}{{2}}\\left|{_par(x1)}({y2}-{y3}) + {_par(x2)}({y3}-{_par(y1)}) + "
                                   f"{x3}({_par(y1)}-{_par(y2)})\\right| = \\dfrac{{{det2}}}{{2}} = {latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: |x1(y2-y3)+x2(y3-y1)+x3(y1-y2)|/2 = {ans}.",
            },
        }


class M04LineAcuteAngleTan(BaseGenerator):
    """Tier 1 (JEE Main 2021/2024/2025; M04 SF01): acute angle tan between two lines."""
    unit_id = "M04"; subject_id = "MATH"; template = "line_acute_angle_tan"
    difficulty = "easy"; tags = ["coordinate-geometry", "line", "angle"]

    def make(self, rng: SeededRNG):
        p1 = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        q1 = sp.Integer(rng.choice([-4, -3, -2, -1, 1, 2, 3]))
        p2 = sp.Integer(rng.choice([1, 2, 3, 4]))
        q2 = sp.Integer(rng.choice([-3, -2, 1, 2, 4, 5]))
        num = sp.Abs(p1 * q2 - p2 * q1)
        den = sp.Abs(p1 * p2 + q1 * q2)
        if num == 0 or den == 0:
            raise AssertionError("parallel or perpendicular")
        ans = sp.simplify(num / den)
        slips = _dw(ans, [den / num, sp.Abs(p1 * q2 + p2 * q1) / den,
                          num / sp.Abs(p1 * p2 - q1 * q2) if p1 * p2 != q1 * q2 else ans + 1,
                          ans + sp.Rational(1, 2)], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"If $\\theta$ is the acute angle between the straight lines "
                f"$p_1 x + q_1 y + 1 = 0$ and $p_2 x + q_2 y + 2 = 0$, where "
                f"$p_1={p1}$, $q_1={q1}$, $p_2={p2}$ and $q_2={q2}$, then $\\tan\\theta$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (frozenset({(int(p1), int(q1)), (int(p2), int(q2))}),),
            "solution": {
                "conceptSummary": "For $p_1 x+q_1 y+c_1=0$ and $p_2 x+q_2 y+c_2=0$, $\\tan\\theta=\\dfrac{|p_1 q_2 - p_2 q_1|}{|p_1 p_2 + q_1 q_2|}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Evaluate cross and dot expressions",
                     "bodyLatex": f"$|p_1 q_2 - p_2 q_1| = |{p1}\\cdot{_par(q2)} - {p2}\\cdot{_par(q1)}| = {num}$ and $|p_1 p_2 + q_1 q_2| = |{p1}\\cdot{p2} + {_par(q1)}\\cdot{_par(q2)}| = {den}$."},
                    {"stepNumber": 2, "title": "Form the tangent ratio",
                     "bodyLatex": f"$\\tan\\theta = \\dfrac{{{num}}}{{{den}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: |p1*q2-p2*q1|/|p1*p2+q1*q2| = {ans}.",
            },
        }


class M04LinePerpBisectorIntercept(BaseGenerator):
    """Tier 1 (WBJEE Solved #247; JEE Main 2019/2026): perpendicular bisector x-intercept."""
    unit_id = "M04"; subject_id = "MATH"; template = "line_perp_bisector_intercept"
    difficulty = "medium"; tags = ["coordinate-geometry", "perpendicular-bisector"]

    def make(self, rng: SeededRNG):
        x1 = sp.Integer(rng.choice([-3, -2, -1, 0, 1, 2]))
        y1 = sp.Integer(rng.choice([-4, -2, 1, 2, 3]))
        x2 = sp.Integer(rng.choice([3, 4, 5, 6, 7]))
        y2 = sp.Integer(rng.choice([-3, -1, 2, 4, 6]))
        if x1 == x2 or y1 == y2:
            raise AssertionError("axis-parallel segment")
        # Equidistant point (x, 0): (x-x1)^2 + y1^2 = (x-x2)^2 + y2^2
        # => 2*(x2-x1)*x = x2^2 - x1^2 + y2^2 - y1^2
        ans = sp.simplify((x2**2 - x1**2 + y2**2 - y1**2) / (2 * (x2 - x1)))
        if ans == 0:
            raise AssertionError("through origin")
        mid_x = sp.simplify((x1 + x2) / 2)
        y_int = sp.simplify((x2**2 - x1**2 + y2**2 - y1**2) / (2 * (y2 - y1)))
        slips = _dw(ans, [mid_x, y_int, (x2**2 - x1**2 - y2**2 + y1**2) / (2 * (x2 - x1)), -ans])
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"The perpendicular bisector of the line segment joining $A(x_1,y_1)$ "
                f"and $B(x_2,y_2)$, where $x_1={x1}$, $y_1={y1}$, $x_2={x2}$ and "
                f"$y_2={y2}$, meets the $x$-axis at $(x_0,0)$. Then $x_0$ equals"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (frozenset({(int(x1), int(y1)), (int(x2), int(y2))}),),
            "solution": {
                "conceptSummary": "Any point $(x_0,0)$ on the perpendicular bisector satisfies $PA^2 = PB^2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Equate squared distances to A and B",
                     "bodyLatex": f"$(x_0 - {_par(x1)})^2 + {_par(y1)}^2 = (x_0 - {_par(x2)})^2 + {_par(y2)}^2$."},
                    {"stepNumber": 2, "title": "Solve for the x-intercept",
                     "bodyLatex": f"$2({x2}-{_par(x1)})x_0 = ({x2**2}-{x1**2}) + ({y2**2}-{y1**2}) = {x2**2 - x1**2 + y2**2 - y1**2}$, hence $x_0 = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: (x2^2-x1^2+y2^2-y1^2)/(2*(x2-x1)) = {ans}.",
            },
        }


class M04LineRotationSlope(BaseGenerator):
    """Tier 1 (JELET 2023 Set A Q9; JEE Main 2024/2025): slope after anticlockwise rotation."""
    unit_id = "M04"; subject_id = "MATH"; template = "line_rotation_slope"
    difficulty = "medium"; tags = ["coordinate-geometry", "line", "rotation"]

    def make(self, rng: SeededRNG):
        m = rng.choice([
            sp.Rational(1, 2), sp.Rational(1, 3), sp.Rational(2, 3),
            sp.Rational(3, 4), sp.Integer(2), sp.Integer(-2), sp.Rational(-1, 2),
        ])
        alpha = rng.choice([sp.pi / 4, sp.pi / 6, sp.pi / 3, sp.pi / 12])
        t = sp.simplify(sp.tan(alpha))
        if sp.simplify(1 - m * t) == 0:
            raise AssertionError("vertical rotated line")
        ans = sp.simplify((m + t) / (1 - m * t))
        cw = sp.simplify((m - t) / (1 + m * t)) if sp.simplify(1 + m * t) != 0 else ans + 1
        slips = _dw(ans, [cw, (m + t) / (1 + m * t) if sp.simplify(1 + m * t) != 0 else ans - 1,
                          m + t, -ans])
        options, correct = build_options(rng, [ans] + slips, [0])
        m_l, al_l = latex_expr(m), latex_expr(alpha)
        return {
            "stem": (
                f"A straight line of slope $m={m_l}$ is rotated anticlockwise about "
                f"one of its points through an angle $\\alpha={al_l}$. The slope of "
                f"the line in its new position is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (str(m), str(alpha)),
            "solution": {
                "conceptSummary": "Rotating a line of slope $m=\\tan\\phi$ anticlockwise by $\\alpha$ gives new slope $\\tan(\\phi+\\alpha)=\\dfrac{m+\\tan\\alpha}{1-m\\tan\\alpha}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Evaluate tan(alpha)",
                     "bodyLatex": f"$\\tan\\left({al_l}\\right) = {latex_expr(t)}$."},
                    {"stepNumber": 2, "title": "Apply the tangent addition formula",
                     "bodyLatex": f"$m' = \\dfrac{{{m_l} + {latex_expr(t)}}}{{1 - {_par(m)}\\cdot{latex_expr(t)}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: (m + tan(alpha))/(1 - m*tan(alpha)) = {ans}.",
            },
        }


class M04LinePointDistance(BaseGenerator):
    """Tier 1 (JEE Main 2024/2026; M04 SF03): perpendicular distance of point from line."""
    unit_id = "M04"; subject_id = "MATH"; template = "line_point_distance"
    difficulty = "easy"; tags = ["coordinate-geometry", "line", "distance"]

    def make(self, rng: SeededRNG):
        p0, q0, hyp = rng.choice(_TRIPS)
        p = sp.Integer(p0)
        q = sp.Integer(rng.choice([1, -1]) * q0)
        x0 = sp.Integer(rng.choice([-3, -2, -1, 1, 2, 3, 4]))
        y0 = sp.Integer(rng.choice([-4, -2, -1, 1, 2, 3, 5]))
        c = sp.Integer(rng.choice([-9, -5, -3, 2, 4, 7, 11]))
        num = sp.Abs(p * x0 + q * y0 + c)
        if num == 0:
            raise AssertionError("point lies on line")
        ans = sp.simplify(num / hyp)
        slips = _dw(ans, [num / (p**2 + q**2), num, sp.Abs(p * x0 + q * y0 - c) / hyp,
                          ans + 1], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"The perpendicular distance of the point $P(x_0,y_0)$ from the straight "
                f"line $px+qy+c=0$, where $p={p}$, $q={q}$, $c={c}$, $x_0={x0}$ and "
                f"$y_0={y0}$, is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(p), int(q), int(c), int(x0), int(y0)),
            "solution": {
                "conceptSummary": "$d = \\dfrac{|px_0 + qy_0 + c|}{\\sqrt{p^2 + q^2}}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Evaluate numerator and normaliser",
                     "bodyLatex": f"$|px_0+qy_0+c| = |{p}\\cdot{_par(x0)} + {_par(q)}\\cdot{_par(y0)} + {_par(c)}| = {num}$ and $\\sqrt{{{p}^2+{_par(q)}^2}} = {hyp}$."},
                    {"stepNumber": 2, "title": "Divide to obtain the distance",
                     "bodyLatex": f"$d = \\dfrac{{{num}}}{{{hyp}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: |p*x0+q*y0+c|/sqrt(p^2+q^2) = {ans}.",
            },
        }


class M04LineParallelDistance(BaseGenerator):
    """Tier 1 (JEE Main 2020/2025/2026; M04 SF04 + trap #2): distance between parallel lines."""
    unit_id = "M04"; subject_id = "MATH"; template = "line_parallel_distance"
    difficulty = "medium"; tags = ["coordinate-geometry", "parallel-lines", "distance"]

    def make(self, rng: SeededRNG):
        p0, q0, hyp = rng.choice(_TRIPS[:10])
        p1 = sp.Integer(p0)
        q1 = sp.Integer(rng.choice([1, -1]) * q0)
        k = sp.Integer(rng.choice([2, 3, 4]))
        c1 = sp.Integer(rng.choice([-7, -5, -3, 2, 4, 6, 9]))
        c2 = sp.Integer(rng.choice([-15, -11, -4, 3, 7, 13, 17]))
        p2 = k * p1
        q2 = k * q1
        if k * c1 == c2:
            raise AssertionError("coincident lines")
        ans = sp.simplify(sp.Abs(c1 - sp.Rational(c2, k)) / hyp)
        unnorm = sp.simplify(sp.Abs(c1 - c2) / hyp)
        slips = _dw(ans, [unnorm, sp.Abs(c1 - c2) / (k * hyp),
                          sp.Abs(c1 + sp.Rational(c2, k)) / hyp, ans + 1], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"The straight line $p_2 x + \\lambda y + c_2 = 0$ is parallel to "
                f"$p_1 x + q_1 y + c_1 = 0$, where $p_1={p1}$, $q_1={q1}$, $c_1={c1}$, "
                f"$p_2={p2}$ and $c_2={c2}$. What is the perpendicular separation "
                f"between these two lines?"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(p1), int(q1), int(c1), int(k), int(c2)),
            "solution": {
                "conceptSummary": "Parallelism fixes $k=p_2/p_1$ and $\\lambda=k q_1$; dividing the second line by $k$ gives $d=\\dfrac{|c_1 - c_2/k|}{\\sqrt{p_1^2+q_1^2}}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Use parallelism to normalise the second line",
                     "bodyLatex": f"Scale ratio $k = \\dfrac{{p_2}}{{p_1}} = \\dfrac{{{p2}}}{{{p1}}} = {k}$ gives $\\lambda={q2}$; dividing by ${k}$ yields ${p1}x + {_par(q1)}y + {_par(sp.Rational(c2, k))} = 0$."},
                    {"stepNumber": 2, "title": "Compute the perpendicular separation",
                     "bodyLatex": f"$d = \\dfrac{{\\left|{c1} - {_par(sp.Rational(c2, k))}\\right|}}{{\\sqrt{{{p1}^2+{_par(q1)}^2}}}} = \\dfrac{{{latex_expr(sp.Abs(c1 - sp.Rational(c2, k)))}}}{{{hyp}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: |c1 - c2*p1/p2|/sqrt(p1^2+q1^2) = {ans}.",
            },
        }


class M04CircleGeneralRadius(BaseGenerator):
    """Tier 1 (WBJEE Solved #074; M04 EX01 + trap #1): radius of kx^2+ky^2+Dx+Ey+F=0."""
    unit_id = "M04"; subject_id = "MATH"; template = "circle_general_radius"
    difficulty = "easy"; tags = ["coordinate-geometry", "circle", "radius"]

    def make(self, rng: SeededRNG):
        k = sp.Integer(rng.choice([2, 3, 4]))
        h = sp.Integer(rng.choice([-3, -2, -1, 1, 2, 3, 4]))
        m = sp.Integer(rng.choice([-3, -2, 1, 2, 3]))
        R = sp.Rational(rng.choice([3, 4, 5, 6, 7, 9]), rng.choice([1, 2]))
        D = sp.simplify(-2 * k * h)
        E = sp.simplify(-2 * k * m)
        F_val = sp.simplify(k * (h**2 + m**2 - R**2))
        if not F_val.is_integer:
            raise AssertionError("non-integer F")
        F_val = sp.Integer(F_val)
        ans = sp.simplify(sp.sqrt(D**2 + E**2 - 4 * k * F_val) / (2 * k))
        assert ans == R
        unnorm = sp.simplify(sp.sqrt((D / 2)**2 + (E / 2)**2 - F_val)) if (D / 2)**2 + (E / 2)**2 - F_val > 0 else ans * k
        slips = _dw(ans, [unnorm, ans * k, ans**2, ans + 1], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"The radius of the circle $kx^2 + ky^2 + Dx + Ey + F = 0$, where "
                f"$k={k}$, $D={D}$, $E={E}$ and $F={F_val}$, is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(k), int(D), int(E), int(F_val)),
            "solution": {
                "conceptSummary": "Divide by $k$ first: $x^2+y^2+\\frac{D}{k}x+\\frac{E}{k}y+\\frac{F}{k}=0$ has radius $\\sqrt{\\left(\\frac{D}{2k}\\right)^2+\\left(\\frac{E}{2k}\\right)^2-\\frac{F}{k}}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Divide through by k",
                     "bodyLatex": f"Dividing by ${k}$ gives $g=\\dfrac{{{D}}}{{{2*k}}}={latex_expr(D/(2*k))}$, $f=\\dfrac{{{E}}}{{{2*k}}}={latex_expr(E/(2*k))}$ and $c=\\dfrac{{{F_val}}}{{{k}}}={latex_expr(sp.Rational(F_val, k))}$."},
                    {"stepNumber": 2, "title": "Compute the radius",
                     "bodyLatex": f"$R = \\sqrt{{{_par(D/(2*k))}^2 + {_par(E/(2*k))}^2 - {_par(sp.Rational(F_val, k))}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: sqrt(D^2+E^2-4*k*F)/(2*k) = {ans}.",
            },
        }


class M04CircleAxesInterceptSum(BaseGenerator):
    """Tier 1 (JEE Main 2021/2022/2026): sum of x- and y-axis intercepts of a circle."""
    unit_id = "M04"; subject_id = "MATH"; template = "circle_axes_intercept_sum"
    difficulty = "medium"; tags = ["coordinate-geometry", "circle", "intercepts"]

    def make(self, rng: SeededRNG):
        c = sp.Integer(rng.choice([-8, -5, -3, 1, 3, 5, 7]))
        u = sp.Integer(rng.choice([2, 3, 4, 5, 6]))
        v = sp.Integer(rng.choice([2, 3, 4, 5, 7]))
        # Choose g, f so g^2 - c >= 1 and f^2 - c >= 1 with integer g, f
        g = sp.Integer(rng.choice([1, -1]) * u)
        f = sp.Integer(rng.choice([1, -1]) * v)
        if g**2 - c <= 0 or f**2 - c <= 0:
            raise AssertionError("circle misses an axis")
        lx = sp.simplify(2 * sp.sqrt(g**2 - c))
        ly = sp.simplify(2 * sp.sqrt(f**2 - c))
        ans = sp.simplify(lx + ly)
        slips = _dw(ans, [(lx + ly) / 2, 2 * sp.sqrt(g**2 + f**2 - c),
                          2 * (sp.sqrt(g**2 + c) if g**2 + c > 0 else u) + ly,
                          ans + 2], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"For the circle $x^2 + y^2 + 2gx + 2fy + c = 0$ with $g={g}$, "
                f"$f={f}$ and $c={c}$, the sum of the lengths of the intercepts cut "
                f"off on the $x$-axis and the $y$-axis is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (frozenset({abs(int(g)), abs(int(f))}), int(c)),
            "solution": {
                "conceptSummary": "Axis intercepts of $x^2+y^2+2gx+2fy+c=0$ have lengths $2\\sqrt{g^2-c}$ (on $x$-axis) and $2\\sqrt{f^2-c}$ (on $y$-axis).",
                "steps": [
                    {"stepNumber": 1, "title": "Compute each axis intercept",
                     "bodyLatex": f"$L_x = 2\\sqrt{{{_par(g)}^2 - {_par(c)}}} = {latex_expr(lx)}$ and $L_y = 2\\sqrt{{{_par(f)}^2 - {_par(c)}}} = {latex_expr(ly)}$."},
                    {"stepNumber": 2, "title": "Sum the two intercept lengths",
                     "bodyLatex": f"$L_x + L_y = {latex_expr(lx)} + {latex_expr(ly)} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: 2*sqrt(g^2-c) + 2*sqrt(f^2-c) = {ans}.",
            },
        }


class M04CircleTouchAxisIntercept(BaseGenerator):
    """Tier 1 (JEE Main 2021-0351, 2025-0116, 2026-0065): circle touching axis & cutting intercept."""
    unit_id = "M04"; subject_id = "MATH"; template = "circle_touch_axis_intercept"
    difficulty = "medium"; tags = ["coordinate-geometry", "circle", "intercepts"]

    def make(self, rng: SeededRNG):
        u = sp.Integer(rng.choice([-6, -5, -4, -3, 2, 3, 4, 5, 6]))
        v = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7, 8]))
        ans = sp.simplify(sp.sqrt(u**2 + v**2))
        slips = _dw(ans, [sp.sqrt(u**2 + 4 * v**2), sp.Abs(u) + v,
                          u**2 + v**2, sp.sqrt(sp.Abs(u**2 - v**2)) if u**2 != v**2 else ans + 1], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"A circle touches the $x$-axis at the point $(u,0)$ and cuts off an "
                f"intercept of length $2v$ on the $y$-axis, where $u={u}$ and $v={v}$. "
                f"The radius of the circle is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (abs(int(u)), int(v)),
            "solution": {
                "conceptSummary": "Touching the $x$-axis at $(u,0)$ sets the centre at $(u,\\pm R)$; distance $|u|$ to the $y$-axis and half-chord $v$ give $R=\\sqrt{u^2+v^2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Relate radius, centre abscissa, and half-chord",
                     "bodyLatex": f"Perpendicular from centre $(u,\\pm R)$ to the $y$-axis has length $|u|={abs(int(u))}$, and half the $y$-intercept is $v={v}$."},
                    {"stepNumber": 2, "title": "Apply Pythagoras' theorem",
                     "bodyLatex": f"$R = \\sqrt{{{_par(u)}^2 + {v}^2}} = \\sqrt{{{u**2 + v**2}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: R = sqrt(u^2 + v^2) = {ans}.",
            },
        }


class M04CircleDiameterQuadratic(BaseGenerator):
    """Tier 1 (JEE Main 2022-0263, 2022-0283): diameter endpoints from quadratic roots."""
    unit_id = "M04"; subject_id = "MATH"; template = "circle_diameter_quadratic"
    difficulty = "medium"; tags = ["coordinate-geometry", "circle", "diameter-form"]

    def make(self, rng: SeededRNG):
        p = sp.Integer(rng.choice([-6, -5, -4, -3, 3, 4, 5, 6]))
        q = sp.Integer(rng.choice([-7, -5, -4, -2, 1, 2]))
        r = sp.Integer(rng.choice([-6, -4, -2, 2, 4, 5, 6]))
        s = sp.Integer(rng.choice([-8, -6, -3, -1, 1, 2]))
        if p**2 - 4 * q <= 0 or r**2 - 4 * s <= 0:
            raise AssertionError("non-distinct real roots")
        ans = sp.simplify(sp.Rational(p**2 + r**2, 4) - (q + s))
        if ans <= 0:
            raise AssertionError("non-positive R^2")
        slips = _dw(ans, [4 * ans, sp.Rational(p**2 + r**2, 4) + (q + s),
                          p**2 + r**2 - (q + s), ans + 2], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"The abscissae of two points $P$ and $Q$ are the roots of "
                f"$x^2 + px + q = 0$ and their ordinates are the roots of "
                f"$y^2 + ry + s = 0$, where $p={p}$, $q={q}$, $r={r}$ and $s={s}$. "
                f"If $PQ$ is a diameter of a circle of radius $R$, then $R^2$ equals"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(p), int(q), int(r), int(s)),
            "solution": {
                "conceptSummary": "Diameter form $(x-x_1)(x-x_2)+(y-y_1)(y-y_2)=0$ becomes $x^2+y^2+px+ry+(q+s)=0$, so $R^2=\\dfrac{p^2+r^2}{4}-(q+s)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Write the circle equation from the quadratics",
                     "bodyLatex": f"Replacing $(x-x_1)(x-x_2)$ and $(y-y_1)(y-y_2)$ gives $x^2 + y^2 + {_par(p)}x + {_par(r)}y + {_par(q+s)} = 0$."},
                    {"stepNumber": 2, "title": "Evaluate the squared radius",
                     "bodyLatex": f"$R^2 = \\left(\\dfrac{{{p}}}{{2}}\\right)^2 + \\left(\\dfrac{{{r}}}{{2}}\\right)^2 - {_par(q+s)} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: (p^2+r^2)/4 - (q+s) = {ans}.",
            },
        }


class M04CircleSecantProductPower(BaseGenerator):
    """Tier 1 (JELET 2025 Set A Q16): secant power PA * PB from external point."""
    unit_id = "M04"; subject_id = "MATH"; template = "circle_secant_product_power"
    difficulty = "easy"; tags = ["coordinate-geometry", "circle", "power-of-point"]

    def make(self, rng: SeededRNG):
        g = sp.Integer(rng.choice([-3, -2, -1, 1, 2, 3]))
        f = sp.Integer(rng.choice([-3, -2, 1, 2, 3]))
        c = sp.Integer(rng.choice([-6, -4, -2, 1, 2]))
        if g**2 + f**2 - c <= 0:
            raise AssertionError("non-real circle")
        x1 = sp.Integer(rng.choice([3, 4, 5, 6]))
        y1 = sp.Integer(rng.choice([2, 3, 4, 5]))
        s1 = sp.simplify(x1**2 + y1**2 + 2 * g * x1 + 2 * f * y1 + c)
        if s1 <= 0:
            raise AssertionError("point not external")
        ans = s1
        slips = _dw(ans, [sp.sqrt(s1), x1**2 + y1**2 + g * x1 + f * y1 + c,
                          x1**2 + y1**2 - 2 * g * x1 - 2 * f * y1 + c, ans + 4], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"A straight line drawn through the external point $P(x_1,y_1)$ "
                f"intersects the circle $x^2 + y^2 + 2gx + 2fy + c = 0$ at $A$ and $B$, "
                f"where $g={g}$, $f={f}$, $c={c}$, $x_1={x1}$ and $y_1={y1}$. "
                f"Then $PA\\cdot PB$ equals"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(g), int(f), int(c), int(x1), int(y1)),
            "solution": {
                "conceptSummary": "Power-of-a-point theorem: for any secant through external $P(x_1,y_1)$, $PA\\cdot PB = S_1 = x_1^2+y_1^2+2gx_1+2fy_1+c$.",
                "steps": [
                    {"stepNumber": 1, "title": "Evaluate the power of the external point",
                     "bodyLatex": f"$PA\\cdot PB = {x1}^2 + {y1}^2 + 2\\cdot{_par(g)}\\cdot{x1} + 2\\cdot{_par(f)}\\cdot{y1} + {_par(c)} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: S1 = x1^2+y1^2+2*g*x1+2*f*y1+c = {ans}.",
            },
        }


class M04CircleConcentricTangentLen(BaseGenerator):
    """Tier 1 (JELET 2024 Set A Q10; JELET 2025 Set A Q20): tangent between concentric circles."""
    unit_id = "M04"; subject_id = "MATH"; template = "circle_concentric_tangent_len"
    difficulty = "easy"; tags = ["coordinate-geometry", "circle", "tangent"]

    def make(self, rng: SeededRNG):
        h = sp.Integer(rng.choice([-4, -3, -2, 1, 2, 3, 4]))
        k = sp.Integer(rng.choice([-3, -2, 1, 2, 3, 4]))
        r_in_sq = sp.Integer(rng.choice([2, 3, 4, 5, 6, 8, 9]))
        diff = sp.Integer(rng.choice([4, 5, 7, 8, 9, 11, 12, 16, 20]))
        c = h**2 + k**2 - r_in_sq
        R_sq = r_in_sq + diff
        R = sp.simplify(sp.sqrt(R_sq))
        ans = sp.simplify(sp.sqrt(R_sq - r_in_sq))
        r_in = sp.simplify(sp.sqrt(r_in_sq))
        slips = _dw(ans, [R_sq - r_in_sq, sp.Abs(R - r_in), sp.sqrt(R_sq + r_in_sq), r_in], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        R_l = latex_expr(R)
        return {
            "stem": (
                f"From an arbitrary point on the outer circle $(x-h)^2 + (y-k)^2 = R^2$, "
                f"a tangent segment is drawn to the concentric inner circle "
                f"$x^2 + y^2 - 2hx - 2ky + c = 0$, where $h={h}$, $k={k}$, $R={R_l}$ "
                f"and $c={c}$. Find the length of this tangent segment."
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(h), int(k), int(R_sq), int(c)),
            "solution": {
                "conceptSummary": "The inner circle has $r_{\\text{in}}^2 = h^2+k^2-c$; by Pythagoras' theorem on the concentric radii, tangent length $=\\sqrt{R^2 - (h^2+k^2-c)}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Find the squared radius of the inner circle",
                     "bodyLatex": f"$r_{{\\text{{in}}}}^2 = {_par(h)}^2 + {_par(k)}^2 - {_par(c)} = {r_in_sq}$."},
                    {"stepNumber": 2, "title": "Apply Pythagoras' theorem to the concentric radii",
                     "bodyLatex": f"$L = \\sqrt{{{R_sq} - {r_in_sq}}} = \\sqrt{{{diff}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: sqrt(R^2 - (h^2 + k^2 - c)) = {ans}.",
            },
        }


class M04CircleLineChordLength(BaseGenerator):
    """Tier 1 (JEE Main 2022/2025): length of chord cut by a circle on a line."""
    unit_id = "M04"; subject_id = "MATH"; template = "circle_line_chord_length"
    difficulty = "medium"; tags = ["coordinate-geometry", "circle", "chord"]

    def make(self, rng: SeededRNG):
        p0, q0, hyp = rng.choice(_TRIPS[:10])
        p = sp.Integer(p0)
        q = sp.Integer(rng.choice([1, -1]) * q0)
        h = sp.Integer(rng.choice([-2, -1, 1, 2, 3]))
        k = sp.Integer(rng.choice([-2, 1, 2, 3, 4]))
        R = sp.Integer(rng.choice([4, 5, 6, 7, 8]))
        # Pick c so d = |ph+qk+c|/hyp < R and d > 0
        mult = sp.Integer(rng.choice([1, 2, 3]))
        if mult >= R:
            raise AssertionError("line does not cut circle in two points")
        c = mult * hyp - (p * h + q * k)
        d = sp.simplify(sp.Abs(p * h + q * k + c) / hyp)
        ans = sp.simplify(2 * sp.sqrt(R**2 - d**2))
        slips = _dw(ans, [sp.sqrt(R**2 - d**2), 2 * sp.sqrt(R**2 + d**2),
                          4 * (R**2 - d**2), 2 * (R - d)], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"The straight line $px + qy + c = 0$ cuts the circle "
                f"$(x-h)^2 + (y-k)^2 = R^2$ at two points $A$ and $B$, where "
                f"$h={h}$, $k={k}$, $R={R}$, $p={p}$, $q={q}$ and $c={c}$. "
                f"Find the chord length $AB$."
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(h), int(k), int(R), int(p), int(q), int(c)),
            "solution": {
                "conceptSummary": "Perpendicular distance from centre $(h,k)$ to the line is $d=\\dfrac{|ph+qk+c|}{\\sqrt{p^2+q^2}}$, and chord length $=2\\sqrt{R^2-d^2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Distance from centre to the line",
                     "bodyLatex": f"$d = \\dfrac{{|{p}\\cdot{_par(h)} + {_par(q)}\\cdot{_par(k)} + {_par(c)}|}}{{\\sqrt{{{p}^2+{_par(q)}^2}}}} = {latex_expr(d)}$."},
                    {"stepNumber": 2, "title": "Compute the chord length",
                     "bodyLatex": f"$\\text{{Chord}} = 2\\sqrt{{{R}^2 - \\left({latex_expr(d)}\\right)^2}} = 2\\sqrt{{{latex_expr(R**2 - d**2)}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: 2*sqrt(R^2 - d^2) = {ans}.",
            },
        }


class M04CircleOrthogonalParam(BaseGenerator):
    """Tier 1 (M04 SF06/MCQ03; JEE Main 2024-0211): orthogonality of two circles."""
    unit_id = "M04"; subject_id = "MATH"; template = "circle_orthogonal_param"
    difficulty = "medium"; tags = ["coordinate-geometry", "circle", "orthogonality"]

    def make(self, rng: SeededRNG):
        g1 = sp.Integer(rng.choice([-4, -3, -2, 2, 3, 4]))
        f1 = sp.Integer(rng.choice([-4, -2, 1, 2, 3, 4]))
        c1 = sp.Integer(rng.choice([-6, -3, -1, 1, 2, 4]))
        g2 = sp.Integer(rng.choice([-5, -3, -1, 2, 3, 5]))
        f2 = sp.Integer(rng.choice([-4, -3, 2, 3, 4, 5]))
        if g1**2 + f1**2 - c1 <= 0:
            raise AssertionError("first circle non-real")
        ans = sp.simplify(2 * g1 * g2 + 2 * f1 * f2 - c1)
        if g2**2 + f2**2 - ans <= 0:
            raise AssertionError("second circle non-real")
        slips = _dw(ans, [g1 * g2 + f1 * f2 - c1, 2 * g1 * g2 + 2 * f1 * f2 + c1,
                          -ans, ans + 4])
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"If the circles $x^2 + y^2 + 2g_1 x + 2f_1 y + c_1 = 0$ and "
                f"$x^2 + y^2 + 2g_2 x + 2f_2 y + k = 0$ cut each other orthogonally, "
                f"where $g_1={g1}$, $f_1={f1}$, $c_1={c1}$, $g_2={g2}$ and "
                f"$f_2={f2}$, then $k$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(g1), int(f1), int(c1), int(g2), int(f2)),
            "solution": {
                "conceptSummary": "Two circles $x^2+y^2+2g_i x+2f_i y+c_i=0$ are orthogonal iff $2g_1 g_2 + 2f_1 f_2 = c_1 + c_2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the orthogonality condition",
                     "bodyLatex": f"$2\\cdot{_par(g1)}\\cdot{_par(g2)} + 2\\cdot{_par(f1)}\\cdot{_par(f2)} = {c1} + k$, i.e. ${2*g1*g2 + 2*f1*f2} = {c1} + k$."},
                    {"stepNumber": 2, "title": "Solve for k",
                     "bodyLatex": f"$k = {2*g1*g2 + 2*f1*f2} - {_par(c1)} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: k = 2*g1*g2 + 2*f1*f2 - c1 = {ans}.",
            },
        }


class M04CircleCommonTangentsCount(BaseGenerator):
    """Tier 1 (JELET 2025 Set A Q14; JEE Main 2020/2024/2025/2026): number of common tangents."""
    unit_id = "M04"; subject_id = "MATH"; template = "circle_common_tangents_count"
    difficulty = "medium"; tags = ["coordinate-geometry", "circle", "common-tangents"]

    def make(self, rng: SeededRNG):
        dx, dy, d = rng.choice(_TRIPS[:8])
        x1 = sp.Integer(rng.choice([-2, -1, 0, 1, 2]))
        y1 = sp.Integer(rng.choice([-2, 0, 1, 2]))
        x2 = x1 + sp.Integer(dx)
        y2 = y1 + sp.Integer(dy)
        d = sp.Integer(d)
        mode = rng.choice(["4", "3", "2", "1", "0"])
        if mode == "4":
            # d > r1 + r2 (e.g. d=5: r1=1,r2=2; d=10: r1=3,r2=4; d=13: r1=4,r2=5)
            r1 = sp.Integer(max(1, int(d) // 4))
            r2 = sp.Integer(max(1, int(d) // 3))
            if d <= r1 + r2:
                raise AssertionError("not disjoint external")
            ans = sp.Integer(4)
        elif mode == "3":
            r1 = sp.Integer(max(1, int(d) // 3))
            r2 = d - r1
            ans = sp.Integer(3)
        elif mode == "2":
            r1 = sp.Integer(int(d) // 2 + 1)
            r2 = sp.Integer(int(d) // 2 + 2)
            if not (sp.Abs(r1 - r2) < d < r1 + r2):
                raise AssertionError("not intersecting")
            ans = sp.Integer(2)
        elif mode == "1":
            r2 = sp.Integer(rng.choice([1, 2, 3]))
            r1 = d + r2
            ans = sp.Integer(1)
        else:
            r2 = sp.Integer(rng.choice([1, 2]))
            r1 = d + r2 + sp.Integer(rng.choice([1, 2, 3]))
            ans = sp.Integer(0)
        pool_opts = [v for v in [sp.Integer(0), sp.Integer(1), sp.Integer(2), sp.Integer(3), sp.Integer(4)] if v != ans][:3]
        options, correct = build_options(rng, [ans] + pool_opts, [0])
        return {
            "stem": (
                f"The number of common tangents (direct and transverse) that can be "
                f"drawn to the two circles $(x-x_1)^2+(y-y_1)^2=r_1^2$ and "
                f"$(x-x_2)^2+(y-y_2)^2=r_2^2$, where $x_1={x1}$, $y_1={y1}$, "
                f"$r_1={r1}$, $x_2={x2}$, $y_2={y2}$ and $r_2={r2}$, is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": int(ans),
            "solution": {
                "conceptSummary": "Compare $d=|C_1 C_2|$ with $|r_1-r_2|$ and $r_1+r_2$: $>r_1+r_2\\to 4$, $=r_1+r_2\\to 3$, $(|r_1-r_2|,r_1+r_2)\\to 2$, $=|r_1-r_2|\\to 1$, $<|r_1-r_2|\\to 0$.",
                "steps": [
                    {"stepNumber": 1, "title": "Compute centre distance and radius bounds",
                     "bodyLatex": f"$d = \\sqrt{{({x2}-{_par(x1)})^2+({y2}-{_par(y1)})^2}} = {d}$, while $|r_1-r_2|={sp.Abs(r1-r2)}$ and $r_1+r_2={r1+r2}$."},
                    {"stepNumber": 2, "title": "Classify the relative position",
                     "bodyLatex": f"Comparing $d={d}$ against ${sp.Abs(r1-r2)}$ and ${r1+r2}$ gives exactly ${ans}$ common tangent(s)."},
                ],
                "verification_note": f"sympy: d={d}, r1={r1}, r2={r2} => common tangents = {ans}.",
            },
        }


class M04CirclePointMinDistance(BaseGenerator):
    """Tier 1 (JEE Main 2021-0312, 2024-0196, 2026-0027): shortest distance from point to circle."""
    unit_id = "M04"; subject_id = "MATH"; template = "circle_point_min_distance"
    difficulty = "easy"; tags = ["coordinate-geometry", "circle", "distance"]

    def make(self, rng: SeededRNG):
        dx, dy, dc = rng.choice(_TRIPS[:12])
        g = sp.Integer(rng.choice([-3, -2, -1, 1, 2, 3]))
        f = sp.Integer(rng.choice([-3, -1, 1, 2, 3]))
        R = sp.Integer(rng.choice([2, 3, 4]))
        if dc <= R:
            raise AssertionError("point not outside circle")
        c = sp.Integer(g**2 + f**2 - R**2)
        x0 = -g + sp.Integer(rng.choice([1, -1]) * dx)
        y0 = -f + sp.Integer(rng.choice([1, -1]) * dy)
        ans = sp.Integer(dc) - R
        slips = _dw(ans, [sp.Integer(dc) + R, sp.Integer(dc),
                          sp.sqrt(sp.Integer(dc)**2 - R**2), ans + 2], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"The shortest distance from the external point $P(x_0,y_0)$ to the "
                f"circle $x^2 + y^2 + 2gx + 2fy + c = 0$, where $g={g}$, $f={f}$, "
                f"$c={c}$, $x_0={x0}$ and $y_0={y0}$, is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(g), int(f), int(c), int(x0), int(y0)),
            "solution": {
                "conceptSummary": "For external $P(x_0,y_0)$ and circle of centre $C(-g,-f)$ and radius $R$, shortest distance $=|PC|-R$.",
                "steps": [
                    {"stepNumber": 1, "title": "Compute |PC| and radius R",
                     "bodyLatex": f"$C=({-g},{-f})$, $|PC|=\\sqrt{{({x0}-{_par(-g)})^2+({y0}-{_par(-f)})^2}}={dc}$, and $R=\\sqrt{{{_par(g)}^2+{_par(f)}^2-{_par(c)}}}={R}$."},
                    {"stepNumber": 2, "title": "Subtract radius from centre distance",
                     "bodyLatex": f"$d_{{\\min}} = |PC| - R = {dc} - {R} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: sqrt((x0+g)^2+(y0+f)^2) - sqrt(g^2+f^2-c) = {ans}.",
            },
        }


class M04ParabolaShiftedFocusSum(BaseGenerator):
    """Tier 1 (WBJEE Solved #080, 2017 Q75; JELET Legacy BSc 2018 Q32; JEE Main 2025): shifted focus."""
    unit_id = "M04"; subject_id = "MATH"; template = "parabola_shifted_focus_sum"
    difficulty = "medium"; tags = ["coordinate-geometry", "parabola", "focus"]

    def make(self, rng: SeededRNG):
        xv = sp.Integer(rng.choice([-3, -2, -1, 1, 2, 3, 4]))
        yv = sp.Integer(rng.choice([-3, -2, -1, 1, 2, 3]))
        a_sig = sp.Integer(rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
        # (y - yv)^2 = 4*a_sig*(x - xv) <=> y^2 - 4*a_sig*x - 2*yv*y + (yv^2 + 4*a_sig*xv) = 0
        D = -4 * a_sig
        E = -2 * yv
        F_val = yv**2 + 4 * a_sig * xv
        xf = sp.simplify((E**2 - 4 * F_val - D**2) / (4 * D))
        yf = sp.simplify(-E / 2)
        assert xf == xv + a_sig and yf == yv
        ans = sp.simplify(xf + yf)
        slips = _dw(ans, [xv + yv, (xv - a_sig) + yv, xf - yf, xv + 4 * a_sig + yv])
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"If $(x_F,y_F)$ is the focus of the parabola $y^2 + Dx + Ey + F = 0$, "
                f"where $D={D}$, $E={E}$ and $F={F_val}$, then $x_F + y_F$ equals"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(D), int(E), int(F_val)),
            "solution": {
                "conceptSummary": "Complete the square in $y$: $(y+E/2)^2 = -D\\left(x - \\dfrac{E^2-4F}{4D}\\right)$, so vertex is $\\left(\\dfrac{E^2-4F}{4D},-\\dfrac{E}{2}\\right)$ and focus adds $-\\dfrac{D}{4}$ to $x_V$.",
                "steps": [
                    {"stepNumber": 1, "title": "Complete the square",
                     "bodyLatex": f"$(y - {_par(yv)})^2 = {4*a_sig}(x - {_par(xv)})$, with vertex $({xv},{yv})$ and signed focal parameter ${a_sig}$."},
                    {"stepNumber": 2, "title": "Locate the focus and add coordinates",
                     "bodyLatex": f"$F = ({xv}+{_par(a_sig)}, {yv}) = ({xf},{yf})$, giving $x_F + y_F = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: (E^2 - 4*F - D^2)/(4*D) - E/2 = {ans}.",
            },
        }


class M04ParabolaFocalChordSegment(BaseGenerator):
    """Tier 1 (WBJEE 2018 Q23; JEE Main 2025/2026): focal chord harmonic mean property."""
    unit_id = "M04"; subject_id = "MATH"; template = "parabola_focal_chord_segment"
    difficulty = "medium"; tags = ["coordinate-geometry", "parabola", "focal-chord"]

    def make(self, rng: SeededRNG):
        p = sp.Integer(rng.choice([2, 3, 4, 5, 6]))
        s = sp.Integer(p + rng.choice([1, 2, 3, 4, 5, 6]))
        ans = sp.simplify(p * s / (s - p))
        slips = _dw(ans, [2 * p - s if 2 * p - s > 0 else p + s,
                          p * s / (s + p), s**2 / (s - p), (s - p) / (p * s)], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"Let $PQ$ be a focal chord of the parabola $y^2 = 4px$ with focus $S$. "
                f"If $p={p}$ and $SP=s$ with $s={s}$, then the length $SQ$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(p), int(s)),
            "solution": {
                "conceptSummary": "Semi-latus rectum $p$ is the harmonic mean of focal chord segments $SP$ and $SQ$: $\\dfrac{1}{SP}+\\dfrac{1}{SQ}=\\dfrac{1}{p}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply 1/SP + 1/SQ = 1/p",
                     "bodyLatex": f"$\\dfrac{{1}}{{SQ}} = \\dfrac{{1}}{{{p}}} - \\dfrac{{1}}{{{s}}} = \\dfrac{{{s-p}}}{{{p*s}}}$."},
                    {"stepNumber": 2, "title": "Invert to find SQ",
                     "bodyLatex": f"$SQ = \\dfrac{{{p}\\cdot{s}}}{{{s}-{p}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: SQ = p*s/(s - p) = {ans}.",
            },
        }


class M04ParabolaLineChordLength(BaseGenerator):
    """Tier 1 (JELET 2023 Set A Q10; JEE Main 2023/2026): chord length cut by y^2=4px on y=mx+c."""
    unit_id = "M04"; subject_id = "MATH"; template = "parabola_line_chord_length"
    difficulty = "hard"; tags = ["coordinate-geometry", "parabola", "chord"]

    def make(self, rng: SeededRNG):
        p = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        m = sp.Integer(rng.choice([-2, -1, 1, 2]))
        c = sp.Integer(rng.choice([-3, -2, -1, 1, 2]))
        if p - m * c <= 0:
            raise AssertionError("line does not cut parabola in two real points")
        ans = sp.simplify(4 * sp.sqrt(p * (p - m * c) * (1 + m**2)) / m**2)
        slips = _dw(ans, [ans / 2, 2 * ans,
                          4 * sp.sqrt(p * (p - m * c)) / m**2,
                          4 * sp.sqrt(p * sp.Abs(p + m * c) * (1 + m**2)) / m**2 if p + m * c > 0 else ans + 2], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"A straight line $y = mx + c$ intersects the parabola $y^2 = 4px$ at "
                f"two distinct points $A$ and $B$, where $p={p}$, $m={m}$ and $c={c}$. "
                f"What is the chord length $AB$?"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(p), int(m), int(c)),
            "solution": {
                "conceptSummary": "Eliminating $y$ gives $m^2 x^2 + (2mc-4p)x + c^2 = 0$, so $|x_1-x_2|=\\dfrac{4\\sqrt{p(p-mc)}}{m^2}$ and chord $=\\sqrt{1+m^2}|x_1-x_2|$.",
                "steps": [
                    {"stepNumber": 1, "title": "Form the quadratic in x and its discriminant",
                     "bodyLatex": f"Substituting $y={_par(m)}x+{_par(c)}$ into $y^2={4*p}x$ gives ${m**2}x^2 + {_par(2*m*c-4*p)}x + {c**2} = 0$, with $\\Delta = 16\\cdot{p}\\cdot({p}-{_par(m*c)}) = {16*p*(p-m*c)}$."},
                    {"stepNumber": 2, "title": "Scale the abscissa difference by the slope factor",
                     "bodyLatex": f"$\\text{{Chord}} = \\sqrt{{1+{_par(m)}^2}}\\cdot\\dfrac{{\\sqrt{{{16*p*(p-m*c)}}}}}{{{m**2}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: 4*sqrt(p*(p-m*c)*(1+m^2))/m^2 = {ans}.",
            },
        }


class M04ParabolaFocalTriangleArea(BaseGenerator):
    """Tier 1 (JELET 2022 Set A Q10; JEE Main 2020/2026): area of triangle OPQ on focal chord."""
    unit_id = "M04"; subject_id = "MATH"; template = "parabola_focal_triangle_area"
    difficulty = "medium"; tags = ["coordinate-geometry", "parabola", "focal-chord"]

    def make(self, rng: SeededRNG):
        p = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        t = rng.choice([sp.Integer(1), sp.Integer(2), sp.Integer(3), sp.Integer(4),
                        sp.Rational(3, 2), sp.Rational(5, 2)])
        ans = sp.simplify(p**2 * (t + 1 / t))
        slips = _dw(ans, [ans / 2, 2 * ans, p * (t + 1 / t),
                          p**2 * (t + 1 / t)**2], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        t_l = latex_expr(t)
        return {
            "stem": (
                f"Let $O(0,0)$ be the vertex of the parabola $y^2 = 4px$ and $PQ$ be "
                f"the focal chord having one end at $P(pt^2, 2pt)$, where $p={p}$ and "
                f"$t={t_l}$. The area of $\\triangle OPQ$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(p), str(sp.simplify(t + 1 / t))),
            "solution": {
                "conceptSummary": "For focal chord $PQ$ with $t_1=t$ and $t_2=-1/t$, chord $PQ$ passes through $(p,0)$ and $\\text{Area}(\\triangle OPQ)=\\frac{1}{2}p|y_P-y_Q|=p^2\\left(t+\\frac{1}{t}\\right)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Identify the other extremity Q",
                     "bodyLatex": f"Since $PQ$ is a focal chord, $t_2=-1/t=-\\dfrac{{1}}{{{t_l}}}$, so $y_P=2pt$ and $y_Q=-\\dfrac{{2p}}{{t}}$."},
                    {"stepNumber": 2, "title": "Use base OS = p along the x-axis",
                     "bodyLatex": f"$\\text{{Area}}(\\triangle OPQ) = \\dfrac{{1}}{{2}}\\cdot{p}\\cdot(|y_P|+|y_Q|) = {p}^2\\left({t_l}+\\dfrac{{1}}{{{t_l}}}\\right) = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: p^2*(t + 1/t) = {ans}.",
            },
        }


class M04ParabolaSlopeTangentContact(BaseGenerator):
    """Tier 1 (M04 SF15/MCQ08; JEE Main 2024-0173): point of contact of slope-m tangent."""
    unit_id = "M04"; subject_id = "MATH"; template = "parabola_slope_tangent_contact"
    difficulty = "easy"; tags = ["coordinate-geometry", "parabola", "tangent"]

    def make(self, rng: SeededRNG):
        p = sp.Integer(rng.choice([2, 3, 4, 5, 6, 8]))
        m = rng.choice([sp.Integer(1), sp.Integer(2), sp.Integer(3), sp.Integer(-1),
                        sp.Integer(-2), sp.Rational(1, 2), sp.Rational(2, 3)])
        xt = sp.simplify(p / m**2)
        yt = sp.simplify(2 * p / m)
        ans = sp.simplify(xt + yt)
        if ans == 0:
            raise AssertionError("zero sum")
        slips = _dw(ans, [xt - yt, p * m**2 + 2 * p * m, p / m + xt, -ans])
        options, correct = build_options(rng, [ans] + slips, [0])
        m_l = latex_expr(m)
        return {
            "stem": (
                f"If the tangent of slope $m$ to the parabola $y^2 = 4px$ touches the "
                f"curve at the point $T(x_T,y_T)$, where $p={p}$ and $m={m_l}$, then "
                f"$x_T + y_T$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(p), str(m)),
            "solution": {
                "conceptSummary": "Tangent of slope $m$ to $y^2=4px$ is $y=mx+\\dfrac{p}{m}$, touching at $T=\\left(\\dfrac{p}{m^2},\\dfrac{2p}{m}\\right)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Compute coordinates of the point of contact",
                     "bodyLatex": f"$x_T = \\dfrac{{{p}}}{{\\left({m_l}\\right)^2}} = {latex_expr(xt)}$ and $y_T = \\dfrac{{2\\cdot{p}}}{{{m_l}}} = {latex_expr(yt)}$."},
                    {"stepNumber": 2, "title": "Sum the coordinates of the contact point",
                     "bodyLatex": f"$x_T + y_T = {latex_expr(xt)} + {_par(yt)} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: p/m^2 + 2*p/m = {ans}.",
            },
        }


class M04ParabolaCommonTangentIntercept(BaseGenerator):
    """Tier 1 (JELET 2026 Set A Q6; JEE Main 2024/2025): common tangent to y^2=4p1*x and x^2=4p2*y."""
    unit_id = "M04"; subject_id = "MATH"; template = "parabola_common_tangent_intercept"
    difficulty = "hard"; tags = ["coordinate-geometry", "parabola", "common-tangent"]

    def make(self, rng: SeededRNG):
        u = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        v = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        if u == v:
            raise AssertionError("symmetric case u == v")
        p1 = u**3
        p2 = v**3
        # Common tangent: u*x + v*y + u^2*v^2 = 0 => y-intercept = -u^2*v
        ans = sp.simplify(-u**2 * v)
        slips = _dw(ans, [-u * v**2, u**2 * v, -u**2 * v**2, -p1 * v])
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"The common tangent to the two parabolas $y^2 = 4p_1 x$ and "
                f"$x^2 = 4p_2 y$, where $p_1={p1}$ and $p_2={p2}$, has $y$-intercept "
                f"equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(p1), int(p2)),
            "solution": {
                "conceptSummary": "Line $y=mx+\\dfrac{p_1}{m}$ touches $x^2=4p_2 y$ iff the quadratic $x^2-4p_2 mx-\\dfrac{4p_1 p_2}{m}=0$ has zero discriminant, giving $m=-\\left(\\dfrac{p_1}{p_2}\\right)^{1/3}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Impose zero discriminant on the second parabola",
                     "bodyLatex": f"Putting $y=mx+\\dfrac{{{p1}}}{{m}}$ into $x^2={4*p2}y$ gives $x^2 - {4*p2}mx - \\dfrac{{{4*p1*p2}}}{{m}} = 0$; tangency requires $16p_2^2 m^2 + \\dfrac{{16p_1 p_2}}{{m}} = 0 \\implies m = -\\left(\\dfrac{{{p1}}}{{{p2}}}\\right)^{{1/3}} = -\\dfrac{{{u}}}{{{v}}}$."},
                    {"stepNumber": 2, "title": "Evaluate the y-intercept",
                     "bodyLatex": f"$c = \\dfrac{{p_1}}{{m}} = \\dfrac{{{p1}}}{{-{u}/{v}}} = -({u}^2\\cdot{v}) = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: -p1^(2/3)*p2^(1/3) = {ans}.",
            },
        }


class M04ParabolaTwoTangentsAngleTan(BaseGenerator):
    """Tier 1 (JELET 2026 Q21; JELET Legacy 2017/2019; WBJEE 2022 Q60; JEE 2021): angle between tangents."""
    unit_id = "M04"; subject_id = "MATH"; template = "parabola_two_tangents_angle_tan"
    difficulty = "medium"; tags = ["coordinate-geometry", "parabola", "tangent"]

    def make(self, rng: SeededRNG):
        p = sp.Integer(rng.choice([1, 2, 3, 4]))
        x0 = sp.Integer(rng.choice([-4, -3, -2, 1, 2, 3]))
        y0 = sp.Integer(rng.choice([3, 4, 5, 6, 7, 8]))
        disc = y0**2 - 4 * p * x0
        if disc <= 0 or x0 + p == 0:
            raise AssertionError("not external or perpendicular tangents on directrix")
        ans = sp.simplify(sp.sqrt(disc) / sp.Abs(x0 + p))
        slips = _dw(ans, [sp.sqrt(disc) / sp.Abs(x0) if x0 != 0 else ans + 1,
                          sp.sqrt(disc) / sp.Abs(x0 - p) if x0 != p else ans + 2,
                          disc / (x0 + p)**2, ans / 2], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"If $\\theta$ is the acute angle between the two tangents drawn from "
                f"the external point $P(x_0,y_0)$ to the parabola $y^2 = 4px$, where "
                f"$p={p}$, $x_0={x0}$ and $y_0={y0}$, then $\\tan\\theta$ equals"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(p), int(x0), abs(int(y0))),
            "solution": {
                "conceptSummary": "Slopes of tangents from $(x_0,y_0)$ to $y^2=4px$ satisfy $x_0 m^2 - y_0 m + p = 0$, giving $\\tan\\theta = \\dfrac{|m_1-m_2|}{|1+m_1 m_2|} = \\dfrac{\\sqrt{y_0^2-4px_0}}{|x_0+p|}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Form the slope quadratic",
                     "bodyLatex": f"Passing $y=mx+\\dfrac{{{p}}}{{m}}$ through $({x0},{y0})$ gives ${_par(x0)}m^2 - {y0}m + {p} = 0$, with $y_0^2-4px_0 = {disc}$."},
                    {"stepNumber": 2, "title": "Compute tan(theta)",
                     "bodyLatex": f"$\\tan\\theta = \\dfrac{{\\sqrt{{{disc}}}}}{{|{x0}+{p}|}} = \\dfrac{{\\sqrt{{{disc}}}}}{{{sp.Abs(x0+p)}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: sqrt(y0^2 - 4*p*x0)/|x0 + p| = {ans}.",
            },
        }


class M04ParabolaNormalReintersect(BaseGenerator):
    """Tier 1 (WBJEE 2026 Q40; JELET Legacy BSc 2018 Q72): normal re-intersection t2 = -t1 - 2/t1."""
    unit_id = "M04"; subject_id = "MATH"; template = "parabola_normal_reintersect"
    difficulty = "medium"; tags = ["coordinate-geometry", "parabola", "normal"]

    def make(self, rng: SeededRNG):
        p = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        t1 = rng.choice([sp.Integer(1), sp.Integer(2), sp.Integer(3), sp.Integer(4),
                         sp.Rational(1, 2), sp.Rational(3, 2)])
        t2 = sp.simplify(-t1 - 2 / t1)
        ans = sp.simplify(2 * p * t2)
        slips = _dw(ans, [-ans, 2 * p * (-t1 - 1 / t1), 2 * p * (t1 - 2 / t1), p * t2**2])
        options, correct = build_options(rng, [ans] + slips, [0])
        t1_l = latex_expr(t1)
        return {
            "stem": (
                f"The normal to the parabola $y^2 = 4px$ at the point "
                f"$P(pt_1^2, 2pt_1)$ meets the parabola again at $Q(x_2,y_2)$, where "
                f"$p={p}$ and $t_1={t1_l}$. The ordinate $y_2$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(p), str(t1)),
            "solution": {
                "conceptSummary": "The normal to $y^2=4px$ at parameter $t_1\\neq 0$ re-intersects the parabola at $t_2 = -t_1 - \\dfrac{2}{t_1}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Find the parameter of the second intersection",
                     "bodyLatex": f"$t_2 = -t_1 - \\dfrac{{2}}{{t_1}} = -{t1_l} - \\dfrac{{2}}{{{t1_l}}} = {latex_expr(t2)}$."},
                    {"stepNumber": 2, "title": "Compute the ordinate of the second intersection",
                     "bodyLatex": f"$y_2 = 2\\cdot{p}\\cdot{_par(t2)} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: y2 = -2*p*(t1 + 2/t1) = {ans}.",
            },
        }


class M04EllipseEccentricityMajorY(BaseGenerator):
    """Tier 1 (WBJEE Solved #084; M04 EX02/MCQ06 + trap #3; JEE Main 2026): y-major eccentricity."""
    unit_id = "M04"; subject_id = "MATH"; template = "ellipse_eccentricity_major_y"
    difficulty = "easy"; tags = ["coordinate-geometry", "ellipse", "eccentricity"]

    def make(self, rng: SeededRNG):
        p, q = rng.choice([
            (3, 5), (4, 5), (5, 13), (12, 13), (8, 17), (15, 17),
            (2, 3), (3, 4), (4, 7), (5, 6), (3, 7), (2, 5),
        ])
        p = sp.Integer(p); q = sp.Integer(q)
        ans = sp.simplify(sp.sqrt(1 - p**2 / q**2))
        slips = _dw(ans, [sp.sqrt(1 + p**2 / q**2), sp.sqrt(q**2 / p**2 - 1),
                          p / q, 1 - p**2 / q**2], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"The eccentricity of the ellipse "
                f"$\\dfrac{{x^2}}{{p^2}} + \\dfrac{{y^2}}{{q^2}} = 1$, where "
                f"$p={p}$ and $q={q}$, is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(p), int(q)),
            "solution": {
                "conceptSummary": "Since $q>p$, the major axis lies along the $y$-axis and $e = \\sqrt{1 - \\dfrac{p^2}{q^2}}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Identify the larger semi-axis",
                     "bodyLatex": f"Here $q={q} > p={p}$, so semi-major axis is $q={q}$ and semi-minor axis is $p={p}$."},
                    {"stepNumber": 2, "title": "Evaluate the eccentricity",
                     "bodyLatex": f"$e = \\sqrt{{1 - \\dfrac{{{p}^2}}{{{q}^2}}}} = \\sqrt{{\\dfrac{{{q**2-p**2}}}{{{q**2}}}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: sqrt(1 - p^2/q^2) = {ans}.",
            },
        }


class M04EllipseLatusFociParams(BaseGenerator):
    """Tier 1 (JEE Main 2022/2026): latus rectum from eccentricity and directrix."""
    unit_id = "M04"; subject_id = "MATH"; template = "ellipse_latus_foci_params"
    difficulty = "medium"; tags = ["coordinate-geometry", "ellipse", "latus-rectum"]

    def make(self, rng: SeededRNG):
        e = rng.choice([
            sp.Rational(1, 2), sp.Rational(1, 3), sp.Rational(2, 3),
            sp.Rational(3, 5), sp.Rational(4, 5), sp.Rational(2, 5),
        ])
        d = sp.Integer(rng.choice([6, 8, 9, 10, 12, 15, 18, 20]))
        A = sp.simplify(d * e)
        B2 = sp.simplify(A**2 * (1 - e**2))
        ans = sp.simplify(2 * B2 / A)
        slips = _dw(ans, [ans / 2, 2 * d * (1 - e**2), 2 * A * (1 + e**2), 2 * A * e], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        e_l = latex_expr(e)
        return {
            "stem": (
                f"An ellipse $\\dfrac{{x^2}}{{A^2}} + \\dfrac{{y^2}}{{B^2}} = 1$ ($A>B>0$) "
                f"has eccentricity $e={e_l}$ and one of its directrices is the line "
                f"$x=d$ with $d={d}$. The length of its latus rectum is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (str(e), int(d)),
            "solution": {
                "conceptSummary": "Directrix $x=\\dfrac{A}{e}=d$ gives $A=de$, $B^2=A^2(1-e^2)$, and latus rectum $=\\dfrac{2B^2}{A}=2de(1-e^2)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Find the semi-axes of the ellipse",
                     "bodyLatex": f"From $\\dfrac{{A}}{{e}}={d}$, $A = {d}\\cdot{e_l} = {latex_expr(A)}$ and $B^2 = A^2(1-e^2) = {latex_expr(B2)}$."},
                    {"stepNumber": 2, "title": "Evaluate the latus rectum length",
                     "bodyLatex": f"$\\text{{LR}} = \\dfrac{{2B^2}}{{A}} = 2\\cdot{latex_expr(A)}\\cdot\\left(1-\\left({e_l}\\right)^2\\right) = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: 2*d*e*(1 - e^2) = {ans}.",
            },
        }


class M04EllipseFocalRadiiProduct(BaseGenerator):
    """Tier 1 (JEE Main 2020-0369, 2026-0004, 2026-0026): product of focal radii SP * S'P."""
    unit_id = "M04"; subject_id = "MATH"; template = "ellipse_focal_radii_product"
    difficulty = "medium"; tags = ["coordinate-geometry", "ellipse", "focal-distance"]

    def make(self, rng: SeededRNG):
        A = sp.Integer(rng.choice([4, 5, 6, 7, 8, 9, 10]))
        B = sp.Integer(rng.choice([2, 3, 4, 5, 6]))
        if B >= A:
            raise AssertionError("require A > B")
        x0 = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        if x0 >= A:
            raise AssertionError("x0 must be < A")
        e2 = sp.simplify((A**2 - B**2) / A**2)
        ans = sp.simplify(A**2 - e2 * x0**2)
        slips = _dw(ans, [A**2 + e2 * x0**2, 2 * A, B**2 + e2 * x0**2, A**2 - x0**2], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"Let $S$ and $S'$ be the foci of the ellipse "
                f"$\\dfrac{{x^2}}{{A^2}} + \\dfrac{{y^2}}{{B^2}} = 1$ ($A>B$), where "
                f"$A={A}$ and $B={B}$. If $P$ is a point on the ellipse with abscissa "
                f"$x_0={x0}$, then $SP\\cdot S'P$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(A), int(B), int(x0)),
            "solution": {
                "conceptSummary": "Focal radii on $\\dfrac{x^2}{A^2}+\\dfrac{y^2}{B^2}=1$ ($A>B$) are $A-ex_0$ and $A+ex_0$, so $SP\\cdot S'P = A^2 - e^2 x_0^2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Compute the squared eccentricity",
                     "bodyLatex": f"$e^2 = \\dfrac{{A^2-B^2}}{{A^2}} = \\dfrac{{{A**2}-{B**2}}}{{{A**2}}} = {latex_expr(e2)}$."},
                    {"stepNumber": 2, "title": "Multiply the two focal radii",
                     "bodyLatex": f"$SP\\cdot S'P = {A}^2 - {latex_expr(e2)}\\cdot{x0}^2 = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: A^2 - ((A^2-B^2)/A^2)*x0^2 = {ans}.",
            },
        }


class M04EllipseSlopeTangentC(BaseGenerator):
    """Tier 1 (JELET 2022 Set A Q37; M04 SF15; JEE Main 2025/2026): slope-form tangent to ellipse."""
    unit_id = "M04"; subject_id = "MATH"; template = "ellipse_slope_tangent_c"
    difficulty = "easy"; tags = ["coordinate-geometry", "ellipse", "tangent"]

    def make(self, rng: SeededRNG):
        A = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7]))
        B = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        if A == B:
            raise AssertionError("circle")
        m = rng.choice([sp.Integer(1), sp.Integer(2), sp.Integer(3), sp.Integer(-2),
                        sp.Rational(1, 2), sp.Rational(3, 2)])
        ans = sp.simplify(sp.sqrt(A**2 * m**2 + B**2))
        minus_rad = sp.simplify(sp.sqrt(sp.Abs(A**2 * m**2 - B**2))) if A**2 * m**2 != B**2 else ans + 1
        slips = _dw(ans, [A**2 * m**2 + B**2, minus_rad,
                          sp.sqrt(B**2 * m**2 + A**2), A * sp.Abs(m) + B], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        m_l = latex_expr(m)
        return {
            "stem": (
                f"If the straight line $y = mx + c$ ($c>0$) is tangent to the ellipse "
                f"$\\dfrac{{x^2}}{{A^2}} + \\dfrac{{y^2}}{{B^2}} = 1$, where $A={A}$, "
                f"$B={B}$ and $m={m_l}$, then $c$ equals"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(A), int(B), str(sp.Abs(m))),
            "solution": {
                "conceptSummary": "Tangents of slope $m$ to $\\dfrac{x^2}{A^2}+\\dfrac{y^2}{B^2}=1$ are $y = mx \\pm \\sqrt{A^2 m^2 + B^2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Evaluate the tangent intercept expression",
                     "bodyLatex": f"$A^2 m^2 + B^2 = {A}^2\\cdot\\left({m_l}\\right)^2 + {B}^2 = {latex_expr(A**2 * m**2 + B**2)}$."},
                    {"stepNumber": 2, "title": "Take the positive square root",
                     "bodyLatex": f"Since $c>0$, $c = \\sqrt{{{latex_expr(A**2 * m**2 + B**2)}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: sqrt(A^2*m^2 + B^2) = {ans}.",
            },
        }


class M04EllipseNormalIntercept(BaseGenerator):
    """Tier 2 (canonical M04 syllabus: normal to an ellipse at a point)."""
    unit_id = "M04"; subject_id = "MATH"; template = "ellipse_normal_intercept"
    difficulty = "medium"; tags = ["coordinate-geometry", "ellipse", "normal"]

    def make(self, rng: SeededRNG):
        A = sp.Integer(rng.choice([4, 5, 6, 8, 9, 10]))
        B = sp.Integer(rng.choice([2, 3, 4, 5, 6]))
        if B >= A:
            raise AssertionError("require A > B")
        x1 = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        if x1 >= A:
            raise AssertionError("require x1 < A")
        ans = sp.simplify((A**2 - B**2) * x1 / A**2)
        slips = _dw(ans, [(A**2 + B**2) * x1 / A**2, A**2 / x1,
                          (A**2 - B**2) * x1 / B**2, ans / 2], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"The normal to the ellipse "
                f"$\\dfrac{{x^2}}{{A^2}} + \\dfrac{{y^2}}{{B^2}} = 1$ at a point $P$ "
                f"on the curve in the first quadrant with abscissa $x_1$, where "
                f"$A={A}$, $B={B}$ and $x_1={x1}$, meets the $x$-axis at $(x_0,0)$. "
                f"Then $x_0$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(A), int(B), int(x1)),
            "solution": {
                "conceptSummary": "Normal at $(x_1,y_1)$ on $\\dfrac{x^2}{A^2}+\\dfrac{y^2}{B^2}=1$ is $\\dfrac{A^2 x}{x_1}-\\dfrac{B^2 y}{y_1}=A^2-B^2$; setting $y=0$ gives $x_0=\\dfrac{(A^2-B^2)x_1}{A^2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Write the ellipse normal equation",
                     "bodyLatex": f"$\\dfrac{{{A**2}x}}{{{x1}}} - \\dfrac{{{B**2}y}}{{y_1}} = {A**2} - {B**2} = {A**2 - B**2}$."},
                    {"stepNumber": 2, "title": "Set y = 0 to find the x-intercept",
                     "bodyLatex": f"$x_0 = \\dfrac{{({A**2}-{B**2})\\cdot{x1}}}{{{A**2}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: (A^2 - B^2)*x1/A^2 = {ans}.",
            },
        }


class M04HyperbolaFocalDiffEccentricity(BaseGenerator):
    """Tier 1 (JELET 2022 Set A Q9; WBJEE Solved #085; M04 SF12): focal difference locus."""
    unit_id = "M04"; subject_id = "MATH"; template = "hyperbola_focal_diff_eccentricity"
    difficulty = "easy"; tags = ["coordinate-geometry", "hyperbola", "eccentricity"]

    def make(self, rng: SeededRNG):
        dx, dy, dist = rng.choice(_TRIPS[:12])
        x1 = sp.Integer(rng.choice([-3, -2, -1, 0, 1, 2]))
        y1 = sp.Integer(rng.choice([-2, -1, 0, 1, 2]))
        x2 = x1 + sp.Integer(dx)
        y2 = y1 + sp.Integer(dy)
        two_u = sp.Integer(rng.choice([2, 3, 4, 6, 8]))
        if two_u >= dist:
            raise AssertionError("require 2u < |F1 F2| for hyperbola")
        ans = sp.simplify(sp.Integer(dist) / two_u)
        slips = _dw(ans, [two_u / sp.Integer(dist), sp.Integer(dist) / (2 * two_u),
                          sp.sqrt(sp.Integer(dist)**2 - two_u**2) / two_u, ans + 1], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"A point $P$ moves in the plane such that $|PF_1 - PF_2| = k$, where "
                f"$F_1(x_1,y_1)$ and $F_2(x_2,y_2)$ are fixed points with $x_1={x1}$, "
                f"$y_1={y1}$, $x_2={x2}$, $y_2={y2}$ and $k={two_u}$. The eccentricity "
                f"of the hyperbola traced by $P$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(dist), int(two_u), int(x1), int(y1)),
            "solution": {
                "conceptSummary": "For $|PF_1-PF_2|=k<|F_1 F_2|$, transverse axis length is $2A=k$ and focal separation is $2Ae=|F_1 F_2|$, so $e=\\dfrac{|F_1 F_2|}{k}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Compute the distance between the two foci",
                     "bodyLatex": f"$2Ae = |F_1 F_2| = \\sqrt{{({x2}-{_par(x1)})^2+({y2}-{_par(y1)})^2}} = \\sqrt{{{dx}^2+{dy}^2}} = {dist}$."},
                    {"stepNumber": 2, "title": "Divide by 2A = k",
                     "bodyLatex": f"$e = \\dfrac{{{dist}}}{{{two_u}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: sqrt((x2-x1)^2+(y2-y1)^2)/k = {ans}.",
            },
        }


class M04HyperbolaParametricFocusX(BaseGenerator):
    """Tier 1 (JELET 2023 Set A Q11; JELET 2022 Q11; WBJEE 2019 Q17; JEE 2022/2026): parametric foci."""
    unit_id = "M04"; subject_id = "MATH"; template = "hyperbola_parametric_focus_x"
    difficulty = "medium"; tags = ["coordinate-geometry", "hyperbola", "parametric"]

    def make(self, rng: SeededRNG):
        h = sp.Integer(rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
        k = sp.Integer(rng.choice([-3, -2, -1, 1, 2, 3, 5]))
        A = sp.Integer(rng.choice([1, 2, 3, 4, 5, 6]))
        B = sp.Integer(rng.choice([2, 3, 4, 5, 8]))
        c_foc = sp.simplify(sp.sqrt(A**2 + B**2))
        ans = sp.simplify(h + c_foc + k)
        minus_foc = sp.simplify(h - c_foc + k)
        ell_slip = sp.simplify(h + sp.sqrt(sp.Abs(A**2 - B**2)) + k) if A != B else ans - 1
        slips = _dw(ans, [minus_foc, ell_slip, h + A + k, c_foc])
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"Consider the conic given parametrically by $x = h + A\\sec t$ and "
                f"$y = k + B\\tan t$, where $h={h}$, $k={k}$, $A={A}$ and $B={B}$. "
                f"If $(x_F,y_F)$ is the focus having the larger abscissa, then "
                f"$x_F + y_F$ equals"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(h), int(k), int(A), int(B)),
            "solution": {
                "conceptSummary": "Eliminating $t$ via $\\sec^2 t-\\tan^2 t=1$ gives $\\dfrac{(x-h)^2}{A^2}-\\dfrac{(y-k)^2}{B^2}=1$, with foci $(h\\pm\\sqrt{A^2+B^2},k)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Identify centre and focal semi-distance",
                     "bodyLatex": f"Centre is $({h},{k})$ and $c = \\sqrt{{{A}^2+{B}^2}} = {latex_expr(c_foc)}$."},
                    {"stepNumber": 2, "title": "Take the right focus and add coordinates",
                     "bodyLatex": f"$F = \\left({h}+{latex_expr(c_foc)},\\;{k}\\right)$, so $x_F + y_F = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: h + sqrt(A^2+B^2) + k = {ans}.",
            },
        }


class M04HyperbolaSlopeTangentC(BaseGenerator):
    """Tier 1 (JELET 2025 Set A Q27; JEE Main 2024/2026; M04 SF15): slope-form tangent to hyperbola."""
    unit_id = "M04"; subject_id = "MATH"; template = "hyperbola_slope_tangent_c"
    difficulty = "medium"; tags = ["coordinate-geometry", "hyperbola", "tangent"]

    def make(self, rng: SeededRNG):
        A = sp.Integer(rng.choice([2, 3, 4, 5, 6]))
        B = sp.Integer(rng.choice([1, 2, 3, 4]))
        p = sp.Integer(rng.choice([1, 2, 3]))
        q = sp.Integer(rng.choice([2, 3, 4, 5]))
        # Perpendicular to p*x + q*y + 1 = 0 => slope m = q/p
        m = sp.Rational(q, p)
        rad = sp.simplify(A**2 * m**2 - B**2)
        if rad <= 0:
            raise AssertionError("no real tangent of this slope")
        ans = sp.simplify(sp.sqrt(rad))
        slips = _dw(ans, [sp.sqrt(A**2 * m**2 + B**2), rad,
                          sp.sqrt(sp.Abs(A**2 * (p / q)**2 - B**2)) if A**2 * p**2 != B**2 * q**2 else ans + 1,
                          ans + 1], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"A tangent to the hyperbola "
                f"$\\dfrac{{x^2}}{{A^2}} - \\dfrac{{y^2}}{{B^2}} = 1$ is perpendicular "
                f"to the straight line $px + qy + 1 = 0$, where $A={A}$, $B={B}$, "
                f"$p={p}$ and $q={q}$. If its $y$-intercept $c$ is positive, then $c$ equals"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(A), int(B), sp.Rational(int(q), int(p))),
            "solution": {
                "conceptSummary": "Line perpendicular to $px+qy+1=0$ has slope $m=\\dfrac{q}{p}$, and tangents of slope $m$ to $\\dfrac{x^2}{A^2}-\\dfrac{y^2}{B^2}=1$ satisfy $c = \\pm\\sqrt{A^2 m^2 - B^2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Determine the tangent slope m",
                     "bodyLatex": f"Slope of $px+qy+1=0$ is $-\\dfrac{{{p}}}{{{q}}}$, so the perpendicular tangent has slope $m = \\dfrac{{{q}}}{{{p}}} = {latex_expr(m)}$."},
                    {"stepNumber": 2, "title": "Evaluate the positive y-intercept",
                     "bodyLatex": f"$c = \\sqrt{{{A}^2\\cdot\\left({latex_expr(m)}\\right)^2 - {B}^2}} = \\sqrt{{{latex_expr(rad)}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: sqrt(A^2*(q/p)^2 - B^2) = {ans}.",
            },
        }


class M04HyperbolaNormalIntercept(BaseGenerator):
    """Tier 2 (canonical M04 syllabus: normal to a standard hyperbola)."""
    unit_id = "M04"; subject_id = "MATH"; template = "hyperbola_normal_intercept"
    difficulty = "medium"; tags = ["coordinate-geometry", "hyperbola", "normal"]

    def make(self, rng: SeededRNG):
        A = sp.Integer(rng.choice([2, 3, 4, 5, 6]))
        B = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        x1 = sp.Integer(A + rng.choice([1, 2, 3, 4, 5]))
        ans = sp.simplify((A**2 + B**2) * x1 / A**2)
        slips = _dw(ans, [sp.Abs(A**2 - B**2) * x1 / A**2 if A != B else ans - 1,
                          A**2 / x1, (A**2 + B**2) * x1 / B**2, ans / 2], positive=True)
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"The normal to the hyperbola "
                f"$\\dfrac{{x^2}}{{A^2}} - \\dfrac{{y^2}}{{B^2}} = 1$ at a point $P$ "
                f"on the curve in the first quadrant with abscissa $x_1$, where "
                f"$A={A}$, $B={B}$ and $x_1={x1}$, meets the $x$-axis at $(x_0,0)$. "
                f"Then $x_0$ equals"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(A), int(B), int(x1)),
            "solution": {
                "conceptSummary": "Normal at $(x_1,y_1)$ on $\\dfrac{x^2}{A^2}-\\dfrac{y^2}{B^2}=1$ is $\\dfrac{A^2 x}{x_1}+\\dfrac{B^2 y}{y_1}=A^2+B^2$; setting $y=0$ yields $x_0=\\dfrac{(A^2+B^2)x_1}{A^2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Write the hyperbola normal equation",
                     "bodyLatex": f"$\\dfrac{{{A**2}x}}{{{x1}}} + \\dfrac{{{B**2}y}}{{y_1}} = {A**2} + {B**2} = {A**2 + B**2}$."},
                    {"stepNumber": 2, "title": "Set y = 0 for the x-intercept",
                     "bodyLatex": f"$x_0 = \\dfrac{{{A**2+B**2}\\cdot{x1}}}{{{A**2}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: (A^2 + B^2)*x1/A^2 = {ans}.",
            },
        }


class M04ConicGeneralCentreSum(BaseGenerator):
    """Tier 1 (JELET 2026 Set A Q32; JELET Legacy BSc 2021 Q40; WBJEE 2017 Q9): centre of conic."""
    unit_id = "M04"; subject_id = "MATH"; template = "conic_general_centre_sum"
    difficulty = "hard"; tags = ["coordinate-geometry", "general-conic", "centre"]

    def make(self, rng: SeededRNG):
        p = sp.Integer(rng.choice([2, 3, 4, 5, 7, 13]))
        q = sp.Integer(rng.choice([2, 3, 4, 5, 6]))
        h = sp.Integer(rng.choice([-3, -2, -1, 1, 2, 3, 5]))
        det = p * q - h**2
        if det == 0:
            raise AssertionError("parabolic case has no unique centre")
        g = sp.Integer(rng.choice([-7, -5, -3, -2, 2, 4, 6, 8]))
        f = sp.Integer(rng.choice([-6, -4, -2, 1, 3, 5, 7]))
        x0 = sp.simplify((h * f - q * g) / det)
        y0 = sp.simplify((h * g - p * f) / det)
        ans = sp.simplify(x0 + y0)
        if ans == 0:
            raise AssertionError("zero sum")
        slips = _dw(ans, [-ans, (-g / p) + (-f / q), x0 - y0, (q * g + p * f) / det])
        options, correct = build_options(rng, [ans] + slips, [0])
        return {
            "stem": (
                f"If $(x_0,y_0)$ is the centre of the central conic "
                f"$px^2 + 2hxy + qy^2 + 2gx + 2fy + 1 = 0$, where $p={p}$, $h={h}$, "
                f"$q={q}$, $g={g}$ and $f={f}$, then $x_0 + y_0$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(p), int(h), int(q), int(g), int(f)),
            "solution": {
                "conceptSummary": "The centre $(x_0,y_0)$ of $S(x,y)=0$ satisfies $\\dfrac{\\partial S}{\\partial x}=0$ and $\\dfrac{\\partial S}{\\partial y}=0$, i.e. $px_0+hy_0+g=0$ and $hx_0+qy_0+f=0$.",
                "steps": [
                    {"stepNumber": 1, "title": "Set partial derivatives to zero",
                     "bodyLatex": f"${p}x_0 + {_par(h)}y_0 = {-g}$ and ${_par(h)}x_0 + {q}y_0 = {-f}$, with $pq-h^2 = {det}$."},
                    {"stepNumber": 2, "title": "Solve the partial-derivative system and sum",
                     "bodyLatex": f"$x_0 = {latex_expr(x0)}$ and $y_0 = {latex_expr(y0)}$, giving $x_0 + y_0 = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: ((h-q)*g + (h-p)*f)/(p*q - h^2) = {ans}.",
            },
        }
