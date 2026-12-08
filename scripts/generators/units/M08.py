"""M08 · Partial Differentiation — SymPy-verified procedural generators.

Euler's theorem on homogeneous functions, first partial derivatives at a point,
implicit differentiation, and the total-differential (error-propagation) linearisation.
All coefficients are rendered through sympy so unit coefficients simplify cleanly.

Phase 20 exact-four expansion: 4 legacy templates (10-draw blocks, first four
draws retained) plus 18 new Tier-1/Tier-2 templates, each emitting exactly four
questions. Every answer is numeric and independently re-derivable from the stem.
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


# --------------------------------------------------------------------------- #
# Phase 20 exact-four expansion: 18 new Partial-Differentiation templates.
# Every answer is numeric, SymPy-derived, and independently re-derivable from
# the stem by verify_bank.py SPECs. PYQ stems are design references only —
# parameters, points and asked quantities are original (AGENTS §5.2).
# --------------------------------------------------------------------------- #
def _distinct_opts(rng: SeededRNG, ans, candidates):
    """Build 4 distinct finite real SymPy options with `ans` keyed."""
    ans_s = sp.simplify(ans)
    assert ans_s.is_real and ans_s.is_finite, f"Non-finite answer: {ans_s}"
    vals = [ans_s]
    for c in candidates:
        cs = sp.simplify(c)
        if cs.is_real and cs.is_finite and all(sp.simplify(cs - v) != 0 for v in vals):
            vals.append(cs)
        if len(vals) == 4:
            break
    step = sp.Integer(1)
    while len(vals) < 4:
        for cand in (ans_s + step, ans_s - step):
            if all(sp.simplify(cand - v) != 0 for v in vals):
                vals.append(cand)
                if len(vals) == 4:
                    break
        step += 1
    return build_options(rng, vals, [0])


# --------------------------------------------------------------------------- #
# Tier 1 — JELET PYQ-backed templates (2021–2026 official papers)
# --------------------------------------------------------------------------- #
class M08WrappedEulerLog(BaseGenerator):
    """Tier 1 — JELET 2023 Q22. u = ln(homogeneous ratio): x*u_x + y*u_y = deg."""
    unit_id = "M08"; subject_id = "MATH"; template = "wrapped_euler_log_degree"
    difficulty = "medium"; tags = ["partial-differentiation", "euler", "wrapped-function"]

    def make(self, rng: SeededRNG):
        b = sp.Integer(rng.choice([2, 3]))
        a = sp.Integer(rng.choice([x for x in (4, 5, 6) if x > b]))
        # R = (x^a - y^a)/(x^b - y^b) is homogeneous of degree a - b; for
        # u = ln R the wrapped Euler rule gives x u_x + y u_y = a - b (constant).
        ans = sp.Integer(a - b)
        options, correct = _distinct_opts(
            rng, ans, [sp.Integer(b - a), sp.Integer(a + b), sp.Integer(a), sp.Integer(b)],
        )
        return {
            "stem": (
                f"For $u = \\ln\\left(\\dfrac{{x^{{a}} - y^{{a}}}}{{x^{{b}} - y^{{b}}}}\\right)$ "
                f"with $a = {a}$, $b = {b}$, the value of "
                f"$x\\dfrac{{\\partial u}}{{\\partial x}} + y\\dfrac{{\\partial u}}{{\\partial y}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "If $R$ is homogeneous of degree $n$ then $u = \\ln R$ satisfies "
                    "$x u_x + y u_y = n$ (wrapped Euler rule with $\\psi = \\ln$)."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Degree of the ratio",
                     "bodyLatex": (
                         f"$\\dfrac{{x^{{a}} - y^{{a}}}}{{x^{{b}} - y^{{b}}}}$ is homogeneous of "
                         f"degree $a - b = {a} - {b} = {latex_expr(ans)}$."
                     )},
                    {"stepNumber": 2, "title": "Wrapped Euler rule",
                     "bodyLatex": (
                         f"$x u_x + y u_y = n\\dfrac{{\\psi(u)}}{{\\psi'(u)}}\\cdot"
                         f"\\dfrac{{R'}}{{R}} = n = {latex_expr(ans)}$ for $\\psi = \\ln$."
                     )},
                ],
                "verification_note": f"sympy: degree = a - b = {ans}.",
            },
        }


class M08WrappedEulerArctanPoint(BaseGenerator):
    """Tier 1 — JELET 2024 Q20, 2025 Q5. arctan-wrapped Euler value at a point."""
    unit_id = "M08"; subject_id = "MATH"; template = "wrapped_euler_arctan_point"
    difficulty = "hard"; tags = ["partial-differentiation", "euler", "wrapped-function"]

    _POINTS = [(1, 1), (1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2),
               (2, 2), (1, 4), (4, 1), (4, 3), (3, 4)]

    def make(self, rng: SeededRNG):
        c = sp.Integer(rng.choice([2, 3]))
        valid = [(x, y) for (x, y) in self._POINTS
                 if x * x - c * x * y + y * y >= 1]
        assert len(valid) >= 4, "arctan wrap: point pool exhausted"
        x0, y0 = rng.choice(valid)
        # u = tan^-1(R), R = x^2 - cxy + y^2 homogeneous of degree 2:
        # x u_x + y u_y = sin(2u) at the point, with tan u = R(x0,y0) = r.
        r = x0 * x0 - c * x0 * y0 + y0 * y0
        ans = sp.Rational(2 * r, 1 + r * r)
        options, correct = _distinct_opts(
            rng, ans, [sp.Rational(1 + r * r, 2 * r), ans + 1, ans - 1, -ans],
        )
        return {
            "stem": (
                f"For $u = \\tan^{{-1}}\\left(x^{{2}} - {c}\\cdot xy + y^{{2}}\\right)$, "
                f"the value of $x\\dfrac{{\\partial u}}{{\\partial x}} + "
                f"y\\dfrac{{\\partial u}}{{\\partial y}}$ at the point "
                f"$(x_0, y_0) = ({x0}, {y0})$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "For $u = \\tan^{-1}R$ with $R$ homogeneous of degree $n$, "
                    "$x u_x + y u_y = \\dfrac{n}{2}\\sin 2u$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Evaluate the wrap at the point",
                     "bodyLatex": (
                         f"$r = R({x0}, {y0}) = {x0}^{{2}} - {c}\\cdot{x0}\\cdot{y0} + "
                         f"{y0}^{{2}} = {r}$, so $u_0 = \\tan^{{-1}} r$."
                     )},
                    {"stepNumber": 2, "title": "Wrapped Euler value",
                     "bodyLatex": (
                         f"$x u_x + y u_y = \\sin 2u_0 = \\dfrac{{2r}}{{1+r^{{2}}}} = "
                         f"\\dfrac{{{2 * r}}}{{{1 + r * r}}} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: 2r/(1+r^2) with r = {r} gives {ans}.",
            },
        }


_ARCSIN_FORMS = [
    ((3, 4, 25), [(1, 1), (1, 3), (4, 2), (4, 3)]),
    ((5, 12, 169), [(1, 5), (19, 2), (7, 7), (12, 5), (24, 3), (12, 8)]),
]
_ARCSIN_FORMS_2 = [
    ((7, 24, 625), [(1, 7), (72, 4), (48, 11), (24, 18), (33, 6),
                    (9, 13), (68, 1), (44, 8), (20, 15)]),
    ((8, 15, 289), [(2, 8), (30, 1), (15, 9)]),
]


class M08WrappedEulerArcsinPoint(BaseGenerator):
    """Tier 1 — JELET 2022 Q23. arcsin-wrapped Euler value at a point."""
    unit_id = "M08"; subject_id = "MATH"; template = "wrapped_euler_arcsin_point"
    difficulty = "hard"; tags = ["partial-differentiation", "euler", "wrapped-function"]

    def make(self, rng: SeededRNG):
        (fa, fb, fc), points = rng.choice(_ARCSIN_FORMS)
        x0, y0 = rng.choice(points)
        # u = sin^-1(g), g = (fa*x + fb*y)/fc linear (degree 1):
        # x u_x + y u_y = g/sqrt(1-g^2) at the point.
        r = sp.Rational(fa * x0 + fb * y0, fc)
        assert 0 < r < 1, "arcsin wrap: radicand out of range"
        root = sp.sqrt(1 - r * r)
        assert root.is_rational, "arcsin wrap: irrational complement"
        ans = sp.simplify(r / root)
        options, correct = _distinct_opts(
            rng, ans, [sp.simplify(1 / ans), ans + 1, ans - 1, -ans],
        )
        return {
            "stem": (
                f"For $u = \\sin^{{-1}}\\left(\\dfrac{{{fa}x + {fb}y}}{{{fc}}}\\right)$, "
                f"the value of $x\\dfrac{{\\partial u}}{{\\partial x}} + "
                f"y\\dfrac{{\\partial u}}{{\\partial y}}$ at the point "
                f"$(x_0, y_0) = ({x0}, {y0})$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "For $u = \\sin^{-1}g$ with $g$ homogeneous of degree $n$, "
                    "$x u_x + y u_y = \\dfrac{n g}{\\sqrt{1-g^2}} = n\\tan u$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Evaluate the radicand",
                     "bodyLatex": (
                         f"$r = g({x0}, {y0}) = \\dfrac{{{fa}\\cdot{x0} + {fb}\\cdot{y0}}}{{{fc}}} "
                         f"= {latex_expr(r)}$."
                     )},
                    {"stepNumber": 2, "title": "Wrapped Euler value",
                     "bodyLatex": (
                         f"$x u_x + y u_y = \\dfrac{{r}}{{\\sqrt{{1-r^{{2}}}}}} = "
                         f"{latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: r/sqrt(1-r^2) with r = {r} gives {ans}.",
            },
        }


class M08SecondOrderEulerWrap(BaseGenerator):
    """Tier 1 — JELET 2026 Q28. Second-order Euler form on an arcsin wrap."""
    unit_id = "M08"; subject_id = "MATH"; template = "second_order_euler_wrap"
    difficulty = "hard"; tags = ["partial-differentiation", "euler", "second-order"]

    def make(self, rng: SeededRNG):
        (fa, fb, fc), points = rng.choice(_ARCSIN_FORMS_2)
        x0, y0 = rng.choice(points)
        # For u = sin^-1(g) with g linear: E2 = x^2 u_xx + 2xy u_xy + y^2 u_yy
        # equals D^2 u - D u = tan^3 u at the point (D = x d_x + y d_y, n = 1).
        r = sp.Rational(fa * x0 + fb * y0, fc)
        assert 0 < r < 1, "arcsin wrap: radicand out of range"
        root = sp.sqrt(1 - r * r)
        assert root.is_rational, "arcsin wrap: irrational complement"
        t = sp.simplify(r / root)
        ans = sp.simplify(t ** 3)
        options, correct = _distinct_opts(
            rng, ans, [-ans, ans + 1, ans - 1, 2 * ans],
        )
        return {
            "stem": (
                f"For $u = \\sin^{{-1}}\\left(\\dfrac{{{fa}x + {fb}y}}{{{fc}}}\\right)$, "
                f"the value of $x^{{2}}\\dfrac{{\\partial^{{2}}u}}{{\\partial x^{{2}}}} + "
                f"2xy\\dfrac{{\\partial^{{2}}u}}{{\\partial x\\partial y}} + "
                f"y^{{2}}\\dfrac{{\\partial^{{2}}u}}{{\\partial y^{{2}}}}$ at the point "
                f"$(x_0, y_0) = ({x0}, {y0})$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "With $D = x\\partial_x + y\\partial_y$ one has "
                    "$x^2u_{xx} + 2xyu_{xy} + y^2u_{yy} = D^2u - Du$; for the "
                    "arcsin wrap this reduces to $\\tan^3 u$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "First-order Euler value",
                     "bodyLatex": (
                         f"$Du = \\tan u_0 = \\dfrac{{r}}{{\\sqrt{{1-r^{{2}}}}}} = "
                         f"{latex_expr(t)}$ at the point."
                     )},
                    {"stepNumber": 2, "title": "Second-order form",
                     "bodyLatex": (
                         f"$D^2u = \\sec^2 u_0\\cdot Du$, so $D^2u - Du = "
                         f"\\tan^3 u_0 = {latex_expr(t)}^3 = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: (r/sqrt(1-r^2))^3 with r = {r} gives {ans}.",
            },
        }


class M08PdeExponentMatch(BaseGenerator):
    """Tier 1 — JELET 2026 Q18. PDE identity fixes the exponent n of a Gaussian."""
    unit_id = "M08"; subject_id = "MATH"; template = "pde_exponent_match"
    difficulty = "hard"; tags = ["partial-differentiation", "pde", "exponent"]

    def make(self, rng: SeededRNG):
        p = sp.Integer(rng.choice([2, 3, 4, 5]))
        # theta = t^n e^{-r^2/(4t)}: (1/r^p) d_r(r^p d_r theta) = d_t theta
        # forces n = -(p+1)/2 (coefficient of the 1/t term).
        ans = -sp.Rational(p + 1, 2)
        options, correct = _distinct_opts(
            rng, ans, [-ans, ans + 1, ans - 1, sp.Integer(p)],
        )
        return {
            "stem": (
                f"For $\\theta(r,t) = t^{{n}}e^{{-r^{{2}}/(4t)}}$ the identity "
                f"$\\dfrac{{1}}{{r^{{{p}}}}}\\dfrac{{\\partial}}{{\\partial r}}"
                f"\\left(r^{{{p}}}\\dfrac{{\\partial \\theta}}{{\\partial r}}\\right) = "
                f"\\dfrac{{\\partial \\theta}}{{\\partial t}}$ holds for every $r > 0$, "
                f"$t > 0$. The value of $n$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Matching the coefficients of the $1/t$ term on both sides of the "
                    "radial identity fixes $n$ in terms of the dimension exponent $p$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Expand both sides",
                     "bodyLatex": (
                         f"$\\dfrac{{1}}{{r^{{{p}}}}}\\partial_r(r^{{p}}\\theta_r) = "
                         f"\\left[-\\dfrac{{{p}+1}}{{2t}} + \\dfrac{{r^{{2}}}}{{4t^{{2}}}}"
                         f"\\right]\\theta$ and $\\theta_t = \\left[\\dfrac{{n}}{{t}} + "
                         f"\\dfrac{{r^{{2}}}}{{4t^{{2}}}}\\right]\\theta$."
                     )},
                    {"stepNumber": 2, "title": "Match the 1/t coefficient",
                     "bodyLatex": (
                         f"$n = -\\dfrac{{{p}+1}}{{2}} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: n = -(p+1)/2 with p = {p} gives {ans}.",
            },
        }


class M08DirectionalCancellation(BaseGenerator):
    """Tier 1 — JELET 2022 Q22, legacy JELET 2021 Engg Q13. a*u_x + b*u_y collapse."""
    unit_id = "M08"; subject_id = "MATH"; template = "directional_cancellation"
    difficulty = "medium"; tags = ["partial-differentiation", "directional", "characteristic"]

    def make(self, rng: SeededRNG):
        al = sp.Integer(rng.choice([1, 2, 3]))
        be = sp.Integer(rng.choice([1, 2, 3]))
        aa = sp.Integer(rng.choice([1, 2, 3]))
        bb = sp.Integer(rng.choice([1, 2, 3]))
        # u = al*x + be*y + f(a*y - b*x): the f' terms cancel in a*u_x + b*u_y.
        ans = aa * al + bb * be
        options, correct = _distinct_opts(
            rng, ans, [aa * be, bb * al, ans + 1, ans - 1],
        )
        op_a = "" if aa == 1 else str(aa)
        op_b = "" if bb == 1 else str(bb)
        op = (f"{op_a}\\dfrac{{\\partial u}}{{\\partial x}} + "
              f"{op_b}\\dfrac{{\\partial u}}{{\\partial y}}")
        return {
            "stem": (
                f"If $u = \\alpha x + \\beta y + f(ay - bx)$ with $\\alpha = {al}$, "
                f"$\\beta = {be}$, $a = {aa}$, $b = {bb}$, then ${op}$ equals"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Along the characteristic direction $(a, b)$ the derivatives of "
                    "$f(ay - bx)$ cancel, leaving $a\\alpha + b\\beta$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Differentiate",
                     "bodyLatex": (
                         f"$u_x = {al} - {bb}f'$, $u_y = {be} + {aa}f'$."
                     )},
                    {"stepNumber": 2, "title": "Cancel the functional term",
                     "bodyLatex": (
                         f"${op} = {aa}({al} - {bb}f') + {bb}({be} + {aa}f') = "
                         f"{latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: a*al + b*be = {ans}.",
            },
        }


class M08EqualityOfPartials(BaseGenerator):
    """Tier 1 — JELET 2023 Q23. Equality of partials pins the coefficient ratio a/b."""
    unit_id = "M08"; subject_id = "MATH"; template = "equality_of_partials"
    difficulty = "hard"; tags = ["partial-differentiation", "equality", "parameters"]

    _POINTS = [(i, j) for i in (1, 2, 3, 4) for j in (1, 2, 3, 4)]

    def make(self, rng: SeededRNG):
        x0, y0 = rng.choice(self._POINTS)
        # f = a x^2/y + b y^2/x; f_x = f_y at (x0,y0) fixes a/b.
        # Round-2 blocker fix: derive the ratio by symbolic solve of the stem's
        # own partials (f_x = 2ax/y - b y^2/x^2, f_y = -a x^2/y^2 + 2by/x)
        # instead of a hand-typed closed form (which had y/x^2 for y^2/x^2).
        a_, b_, xs, ys = sp.symbols("a b x y", positive=True)
        f_ = a_ * xs ** 2 / ys + b_ * ys ** 2 / xs
        b_of_a = sp.solve(sp.diff(f_, xs) - sp.diff(f_, ys), b_)[0]
        ans = sp.simplify(a_ / b_of_a).subs({xs: x0, ys: y0})
        options, correct = _distinct_opts(
            rng, ans, [sp.simplify(1 / ans), ans + 1, ans - 1, sp.Integer(1)],
        )
        return {
            "stem": (
                f"If $f(x,y) = \\dfrac{{a x^{{2}}}}{{y}} + \\dfrac{{b y^{{2}}}}{{x}}$ "
                f"satisfies $\\dfrac{{\\partial f}}{{\\partial x}} = "
                f"\\dfrac{{\\partial f}}{{\\partial y}}$ at the point "
                f"$(x_0, y_0) = ({x0}, {y0})$, the value of $\\dfrac{{a}}{{b}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Setting the two partials equal at the point separates the "
                    "unknown coefficients and fixes their ratio."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Compute the partials",
                     "bodyLatex": (
                         "$f_x = \\dfrac{2ax}{y} - \\dfrac{by^2}{x^2}$, "
                         "$f_y = -\\dfrac{ax^2}{y^2} + \\dfrac{2by}{x}$."
                     )},
                    {"stepNumber": 2, "title": "Equate at the point",
                     "bodyLatex": (
                         f"$\\dfrac{{a}}{{b}} = "
                         f"\\dfrac{{2y_0/x_0 + y_0^2/x_0^{{2}}}}{{2x_0/y_0 + x_0^{{2}}/y_0^{{2}}}}"
                         f" = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: a/b = {ans} at ({x0}, {y0}).",
            },
        }


class M08ThreeVarLogPartialSum(BaseGenerator):
    """Tier 1 — JELET 2024 Q21. Sum of first partials of a three-variable log."""
    unit_id = "M08"; subject_id = "MATH"; template = "three_var_log_partial_sum"
    difficulty = "medium"; tags = ["partial-differentiation", "logarithmic", "three-variable"]

    _POINTS = [(1, 2, 3), (1, 1, 2), (1, 2, 2), (2, 3, 4), (1, 3, 4), (1, 1, 3),
               (2, 2, 3), (3, 4, 5), (1, 4, 5), (2, 3, 5), (1, 2, 4), (2, 4, 5)]

    def make(self, rng: SeededRNG):
        x0, y0, z0 = rng.choice(self._POINTS)
        # u = ln[(x+y)(y+z)(z+x)] => u_x+u_y+u_z = 2[1/(x+y)+1/(y+z)+1/(z+x)].
        ans = sp.simplify(2 * (sp.Rational(1, x0 + y0) + sp.Rational(1, y0 + z0)
                               + sp.Rational(1, z0 + x0)))
        options, correct = _distinct_opts(
            rng, ans, [ans + 1, ans - 1, -ans, ans + 2],
        )
        return {
            "stem": (
                f"For $u = \\ln\\left((x+y)(y+z)(z+x)\\right)$, the value of "
                f"$\\dfrac{{\\partial u}}{{\\partial x}} + \\dfrac{{\\partial u}}{{\\partial y}} + "
                f"\\dfrac{{\\partial u}}{{\\partial z}}$ at the point "
                f"$(x, y, z) = ({x0}, {y0}, {z0})$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Splitting the log turns $u$ into three two-variable logs; each "
                    "partial contributes two reciprocal terms."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Split the logarithm",
                     "bodyLatex": (
                         "$u = \\ln(x+y) + \\ln(y+z) + \\ln(z+x)$, so "
                         "$u_x = \\dfrac{1}{x+y} + \\dfrac{1}{z+x}$."
                     )},
                    {"stepNumber": 2, "title": "Sum the three partials",
                     "bodyLatex": (
                         f"$u_x + u_y + u_z = 2\\left[\\dfrac{{1}}{{x+y}} + "
                         f"\\dfrac{{1}}{{y+z}} + \\dfrac{{1}}{{z+x}}\\right] = "
                         f"{latex_expr(ans)}$ at $({x0}, {y0}, {z0})$."
                     )},
                ],
                "verification_note": f"sympy: partial sum = {ans} at ({x0}, {y0}, {z0}).",
            },
        }


class M08PiecewisePartialOrigin(BaseGenerator):
    """Tier 1 — JELET 2022 Q38. Partial at the origin via the limit definition."""
    unit_id = "M08"; subject_id = "MATH"; template = "piecewise_partial_origin"
    difficulty = "medium"; tags = ["partial-differentiation", "piecewise", "definition"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        c = sp.Integer(rng.choice([1, 2, 3]))
        # f(h,0) = h*(a h^2)/(c h^2) = (a/c) h, so f_x(0,0) = a/c.
        ans = sp.Rational(a, c)
        options, correct = _distinct_opts(
            rng, ans, [sp.Rational(c, a), 0, ans + 1, ans - 1],
        )
        return {
            "stem": (
                f"Let $f(x,y) = \\begin{{cases}} "
                f"\\dfrac{{x(ax^{{2}} + y^{{2}})}}{{cx^{{2}} + y^{{2}}}}, & (x,y) \\neq (0,0) \\\\ "
                f"0, & (x,y) = (0,0) \\end{{cases}}$ with $a = {a}$, $c = {c}$. "
                f"The value of $\\dfrac{{\\partial f}}{{\\partial x}}$ at $(0,0)$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "At a corner the partial is taken from the definition: "
                    "$f_x(0,0) = \\lim_{h \\to 0} \\dfrac{f(h,0) - f(0,0)}{h}$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Restrict to the x-axis",
                     "bodyLatex": (
                         f"$f(h,0) = \\dfrac{{h\\cdot a h^{{2}}}}{{c h^{{2}}}} = "
                         f"\\dfrac{{{a}}}{{{c}}}h$ for $h \\neq 0$."
                     )},
                    {"stepNumber": 2, "title": "Take the limit",
                     "bodyLatex": (
                         f"$f_x(0,0) = \\lim_{{h \\to 0}} \\dfrac{{(a/c)h}}{{h}} = "
                         f"{latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: f_x(0,0) = a/c = {ans}.",
            },
        }


class M08LogWeightedPartialValue(BaseGenerator):
    """Tier 1 — JELET 2023 Q38. Weighted Euler sum x*z_x + y*z_y for a non-homogeneous log."""
    unit_id = "M08"; subject_id = "MATH"; template = "log_weighted_partial_value"
    difficulty = "medium"; tags = ["partial-differentiation", "logarithmic", "euler"]

    _POINTS = [(1, 1), (1, 2), (2, 1), (2, 3), (3, 2), (1, 3), (3, 1),
               (2, 2), (1, 4), (4, 1), (3, 4), (4, 3)]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        b = sp.Integer(rng.choice([x for x in (1, 2, 3, 4) if x != a]))
        x0, y0 = rng.choice(self._POINTS)
        # z = ln(x^a + y^b): x z_x + y z_y = (a x^a + b y^b)/(x^a + y^b).
        num = a * x0 ** a + b * y0 ** b
        den = x0 ** a + y0 ** b
        ans = sp.Rational(num, den)
        options, correct = _distinct_opts(
            rng, ans, [ans + 1, ans - 1, -ans, ans + 2],
        )
        return {
            "stem": (
                f"For $z = \\ln\\left(x^{{a}} + y^{{b}}\\right)$ with $a = {a}$, $b = {b}$, "
                f"the value of $x\\dfrac{{\\partial z}}{{\\partial x}} + "
                f"y\\dfrac{{\\partial z}}{{\\partial y}}$ at the point "
                f"$(x_0, y_0) = ({x0}, {y0})$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "$x z_x + y z_y$ weights each partial by its variable; for a log "
                    "the numerator collects the exponent of each term."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Differentiate the log",
                     "bodyLatex": (
                         f"$z_x = \\dfrac{{a x^{{a-1}}}}{{x^{{a}} + y^{{b}}}}$, so "
                         f"$x z_x = \\dfrac{{a x^{{a}}}}{{x^{{a}} + y^{{b}}}}$."
                     )},
                    {"stepNumber": 2, "title": "Add the y-part and evaluate",
                     "bodyLatex": (
                         f"$x z_x + y z_y = \\dfrac{{a x^{{a}} + b y^{{b}}}}{{x^{{a}} + y^{{b}}}} "
                         f"= \\dfrac{{{num}}}{{{den}}} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: weighted sum = {ans} at ({x0}, {y0}).",
            },
        }


class M08WeightedTrigLogSum(BaseGenerator):
    """Tier 1 — legacy JELET 2021 Engg Q11. sin2x-weighted partials of a tan log."""
    unit_id = "M08"; subject_id = "MATH"; template = "weighted_trig_log_sum"
    difficulty = "hard"; tags = ["partial-differentiation", "trigonometric", "logarithmic"]

    def make(self, rng: SeededRNG):
        k = sp.Integer(rng.choice([2, 3, 4, 5]))
        # z = ln(tan^k x + tan^k y): sin2x*z_x + sin2y*z_y collapses to 2k.
        ans = 2 * k
        options, correct = _distinct_opts(
            rng, ans, [sp.Integer(-2 * k), sp.Integer(k), sp.Integer(4 * k),
                       sp.Integer(2 * k + 2)],
        )
        return {
            "stem": (
                f"For $z = \\ln\\left(\\tan^{{k}} x + \\tan^{{k}} y\\right)$ with $k = {k}$, "
                f"the value of $\\sin 2x\\dfrac{{\\partial z}}{{\\partial x}} + "
                f"\\sin 2y\\dfrac{{\\partial z}}{{\\partial y}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "The weight $\\sin 2x = 2\\tan x\\cos^2 x$ turns each partial into "
                    "$2k\\tan^k x$, which collapses over the common denominator."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Weighted x-partial",
                     "bodyLatex": (
                         f"$\\sin 2x\\, z_x = \\dfrac{{2k\\tan^{{k}}x}}{{"
                         f"\\tan^{{k}}x + \\tan^{{k}}y}}$."
                     )},
                    {"stepNumber": 2, "title": "Collapse the sum",
                     "bodyLatex": (
                         f"$\\sin 2x\\,z_x + \\sin 2y\\,z_y = "
                         f"\\dfrac{{2k(\\tan^{{k}}x + \\tan^{{k}}y)}}{{"
                         f"\\tan^{{k}}x + \\tan^{{k}}y}} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: weighted sum = 2k = {ans}.",
            },
        }


class M08LogPowerImplicitPartial(BaseGenerator):
    """Tier 1 — legacy JELET 2021 Engg Q12. Logarithmic differentiation of x^x z = c y."""
    unit_id = "M08"; subject_id = "MATH"; template = "log_power_implicit_partial"
    difficulty = "hard"; tags = ["partial-differentiation", "implicit", "logarithmic"]

    def make(self, rng: SeededRNG):
        c = sp.Integer(rng.choice([2, 3]))
        y0 = sp.Integer(rng.choice([1, 2, 3, 4]))
        z0 = c * y0
        x0 = sp.Integer(1)
        # ln: x ln x + ln z = ln c + ln y => z_x = -z(1 + ln x), z_y = c/x^x.
        # At x = 1: z_x + z_y = -z0 + c.
        ans = sp.simplify(-z0 * (1 + sp.log(x0)) + c * sp.Integer(x0) ** (-sp.Integer(x0)))
        options, correct = _distinct_opts(
            rng, ans, [sp.Integer(c), sp.Integer(-z0), ans + 1, ans - 1],
        )
        return {
            "stem": (
                f"The function $z(x,y)$ satisfies $x^{{x}}z = {c}y$. At the point "
                f"where $x = {x0}$ and $z = {z0}$, the value of "
                f"$\\dfrac{{\\partial z}}{{\\partial x}} + \\dfrac{{\\partial z}}{{\\partial y}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Taking $\\ln$ of $x^x z = cy$ linearises the power: "
                    "$x\\ln x + \\ln z = \\ln c + \\ln y$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Logarithmic differentiation",
                     "bodyLatex": (
                         "$z_x = -z(1 + \\ln x)$ and $z_y = \\dfrac{c}{x^x}$."
                     )},
                    {"stepNumber": 2, "title": "Evaluate at the point",
                     "bodyLatex": (
                         f"At $x = 1$: $z_x + z_y = -{z0} + {c} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: -z0*(1+ln 1) + c = {ans}.",
            },
        }


# --------------------------------------------------------------------------- #
# Tier 2 — canonical syllabus / study-pack gaps (no PYQ asked them directly)
# --------------------------------------------------------------------------- #
class M08SecondPartialValue(BaseGenerator):
    """Tier 2 — study-pack PRD01/SF01. Mixed second partial of a bivariate polynomial."""
    unit_id = "M08"; subject_id = "MATH"; template = "second_partial_value"
    difficulty = "easy"; tags = ["partial-differentiation", "second-order", "polynomial"]

    _POINTS = [(1, 1), (1, 2), (2, 1), (2, 3), (3, 2), (1, 3), (3, 1), (2, 2)]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3]))
        b = sp.Integer(rng.choice([2, 3]))
        m = sp.Integer(rng.choice([2, 3, 4]))
        n = sp.Integer(rng.choice([x for x in (1, 2) if x < m]))
        x0, y0 = rng.choice(self._POINTS)
        # u = a x^m y^n + b x^n y^m: u_xy = m n (a x^{m-1} y^{n-1} + b x^{n-1} y^{m-1}).
        ans = sp.Integer(m * n) * (a * x0 ** (m - 1) * y0 ** (n - 1)
                                   + b * x0 ** (n - 1) * y0 ** (m - 1))
        options, correct = _distinct_opts(
            rng, ans, [ans + 1, ans - 1, -ans, ans + 2],
        )
        return {
            "stem": (
                f"For $u = ax^{{m}}y^{{n}} + bx^{{n}}y^{{m}}$ with $a = {a}$, $b = {b}$, "
                f"$m = {m}$, $n = {n}$, the value of "
                f"$\\dfrac{{\\partial^{{2}}u}}{{\\partial x\\partial y}}$ at the point "
                f"$(x_0, y_0) = ({x0}, {y0})$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Differentiate with respect to $x$ first, then $y$: each monomial "
                    "$x^m y^n$ contributes $mn\\,x^{m-1}y^{n-1}$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "First partial",
                     "bodyLatex": (
                         f"$u_x = {a}{m}x^{{{m}-1}}y^{{{n}}} + {b}{n}x^{{{n}-1}}y^{{{m}}}$."
                     )},
                    {"stepNumber": 2, "title": "Differentiate in y and evaluate",
                     "bodyLatex": (
                         f"$u_{{xy}} = {m}{n}\\left({a}x^{{{m}-1}}y^{{{n}-1}} + "
                         f"{b}x^{{{n}-1}}y^{{{m}-1}}\\right) = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: u_xy = {ans} at ({x0}, {y0}).",
            },
        }


class M08HarmonicLaplacianValue(BaseGenerator):
    """Tier 2 — study-pack MCQ02/SF02. Laplacian value of a cubic polynomial."""
    unit_id = "M08"; subject_id = "MATH"; template = "harmonic_laplacian_value"
    difficulty = "medium"; tags = ["partial-differentiation", "second-order", "laplacian"]

    _POINTS = [(1, 1), (1, 2), (2, 1), (2, 3), (3, 2), (1, 3), (3, 1),
               (2, 2), (3, 4), (4, 3)]

    def make(self, rng: SeededRNG):
        A = sp.Integer(rng.choice([2, 3]))
        B = sp.Integer(rng.choice([2, 3]))
        C = sp.Integer(rng.choice([2, 3]))
        D = sp.Integer(rng.choice([2, 3]))
        x0, y0 = rng.choice(self._POINTS)
        # u = A x^3 + B x y^2 + C x^2 y + D y^3:
        # u_xx + u_yy = (6A + 2B) x + (2C + 6D) y.
        ans = (6 * A + 2 * B) * x0 + (2 * C + 6 * D) * y0
        options, correct = _distinct_opts(
            rng, ans, [ans + 1, ans - 1, -ans, ans + 2],
        )
        return {
            "stem": (
                f"For $u = Ax^{{3}} + Bxy^{{2}} + Cx^{{2}}y + Dy^{{3}}$ with $A = {A}$, "
                f"$B = {B}$, $C = {C}$, $D = {D}$, the value of "
                f"$\\dfrac{{\\partial^{{2}}u}}{{\\partial x^{{2}}}} + "
                f"\\dfrac{{\\partial^{{2}}u}}{{\\partial y^{{2}}}}$ at the point "
                f"$(x_0, y_0) = ({x0}, {y0})$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "The Laplacian sums the two pure second partials; each cubic "
                    "monomial contributes its power twice."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Second pure partials",
                     "bodyLatex": (
                         f"$u_{{xx}} = 6{A}x + 2{C}y$, $u_{{yy}} = 2{B}x + 6{D}y$."
                     )},
                    {"stepNumber": 2, "title": "Sum and evaluate",
                     "bodyLatex": (
                         f"$u_{{xx}} + u_{{yy}} = {6 * A + 2 * B}\\,x + "
                         f"{2 * C + 6 * D}\\,y = {latex_expr(ans)}$ at $({x0}, {y0})$."
                     )},
                ],
                "verification_note": f"sympy: Laplacian = {ans} at ({x0}, {y0}).",
            },
        }


class M08EulerSecondOrderValue(BaseGenerator):
    """Tier 2 — study-pack SF05/MCQ07. Second-order Euler form on a homogeneous polynomial."""
    unit_id = "M08"; subject_id = "MATH"; template = "euler_second_order_value"
    difficulty = "hard"; tags = ["partial-differentiation", "euler", "second-order"]

    _POINTS = [(1, 2), (2, 1), (2, 3), (3, 2), (1, 3), (3, 1), (1, 4), (4, 1)]

    def make(self, rng: SeededRNG):
        p = sp.Integer(rng.choice([3, 4]))
        q = sp.Integer(rng.choice([x for x in (1, 2) if x < p]))
        c = sp.Integer(rng.choice([2, 3]))
        x0, y0 = rng.choice(self._POINTS)
        # f homogeneous of degree p: x^2 f_xx + 2xy f_xy + y^2 f_yy = p(p-1) f.
        f0 = x0 ** p + c * x0 ** (p - q) * y0 ** q + y0 ** p
        ans = p * (p - 1) * f0
        options, correct = _distinct_opts(
            rng, ans, [ans + 1, ans - 1, -ans, ans + 2],
        )
        return {
            "stem": (
                f"For $f = x^{{p}} + cx^{{p-q}}y^{{q}} + y^{{p}}$ with $p = {p}$, "
                f"$q = {q}$, $c = {c}$, the value of "
                f"$x^{{2}}\\dfrac{{\\partial^{{2}}f}}{{\\partial x^{{2}}}} + "
                f"2xy\\dfrac{{\\partial^{{2}}f}}{{\\partial x\\partial y}} + "
                f"y^{{2}}\\dfrac{{\\partial^{{2}}f}}{{\\partial y^{{2}}}}$ at the point "
                f"$(x_0, y_0) = ({x0}, {y0})$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "For a homogeneous $f$ of degree $p$ the second-order Euler form "
                    "equals $p(p-1)f$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Evaluate f at the point",
                     "bodyLatex": (
                         f"$f({x0}, {y0}) = {x0}^{{{p}}} + {c}\\cdot{x0}^{{{p}-{q}}}\\cdot"
                         f"{y0}^{{{q}}} + {y0}^{{{p}}} = {f0}$."
                     )},
                    {"stepNumber": 2, "title": "Apply the second-order Euler identity",
                     "bodyLatex": (
                         f"$x^2f_{{xx}} + 2xyf_{{xy}} + y^2f_{{yy}} = "
                         f"{p}({p}-1)f = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: p(p-1)*f = {ans} at ({x0}, {y0}).",
            },
        }


class M08ChainRuleTotalDerivative(BaseGenerator):
    """Tier 2 — study-pack SF10/MCQ05. dz/dt along parametric x(t), y(t)."""
    unit_id = "M08"; subject_id = "MATH"; template = "chain_rule_total_derivative"
    difficulty = "medium"; tags = ["partial-differentiation", "chain-rule", "parametric"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3]))
        b = sp.Integer(rng.choice([2, 3]))
        c = sp.Integer(rng.choice([2, 3]))
        d = sp.Integer(rng.choice([2, 3]))
        t0 = sp.Integer(rng.choice([1, 2, 3]))
        t = sp.symbols("t")
        x = t ** 2 + c * t
        y = t ** 3 + d * t
        z = x ** a * y ** b
        ans = sp.simplify(sp.diff(z, t).subs(t, t0))
        assert ans != 0, "chain rule: zero derivative"
        options, correct = _distinct_opts(
            rng, ans, [ans + 1, ans - 1, -ans, ans + 2],
        )
        return {
            "stem": (
                f"If $z = x^{{{a}}}y^{{{b}}}$, $x = t^{{2}} + {c}t$ and "
                f"$y = t^{{3}} + {d}t$, the value of $\\dfrac{{dz}}{{dt}}$ at "
                f"$t = {t0}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Chain rule: $\\dfrac{dz}{dt} = z_x\\dfrac{dx}{dt} + "
                    "z_y\\dfrac{dy}{dt}$ with both paths evaluated at $t_0$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Path derivatives",
                     "bodyLatex": (
                         f"$\\dfrac{{dx}}{{dt}} = 2t + {c}$, "
                         f"$\\dfrac{{dy}}{{dt}} = 3t^{{2}} + {d}$."
                     )},
                    {"stepNumber": 2, "title": "Assemble and evaluate",
                     "bodyLatex": (
                         f"$\\dfrac{{dz}}{{dt}} = {a}x^{{{a}-1}}y^{{{b}}}(2t + {c}) + "
                         f"{b}x^{{{a}}}y^{{{b}-1}}(3t^{{2}} + {d}) = {latex_expr(ans)}$ "
                         f"at $t = {t0}$."
                     )},
                ],
                "verification_note": f"sympy: dz/dt at t0 = {ans}.",
            },
        }


class M08TotalDifferentialGeneral(BaseGenerator):
    """Tier 2 — study-pack MCQ06/SF06. Total-differential error for a general quadratic."""
    unit_id = "M08"; subject_id = "MATH"; template = "total_differential_general"
    difficulty = "easy"; tags = ["partial-differentiation", "total-differential", "error"]

    _POINTS = [(1, 1), (1, 2), (2, 1), (2, 3), (3, 2), (1, 3), (3, 1),
               (2, 2), (3, 4), (4, 3)]

    def make(self, rng: SeededRNG):
        A = sp.Integer(rng.choice([2, 3]))
        B = sp.Integer(rng.choice([2, 3]))
        C = sp.Integer(rng.choice([2, 3]))
        x0, y0 = rng.choice(self._POINTS)
        dx = sp.Integer(rng.choice([1, 2]))
        dy = sp.Integer(rng.choice([1, 2]))
        # dz = (2A x + C y) dx + (2B y + C x) dy at the point.
        ans = (2 * A * x0 + C * y0) * dx + (2 * B * y0 + C * x0) * dy
        options, correct = _distinct_opts(
            rng, ans, [ans + 1, ans - 1, -ans, ans + 2],
        )
        return {
            "stem": (
                f"For $z = Ax^{{2}} + By^{{2}} + Cxy$ with $A = {A}$, $B = {B}$, "
                f"$C = {C}$, at the point $(x_0, y_0) = ({x0}, {y0})$ the increments "
                f"are $\\Delta x = {dx}$ and $\\Delta y = {dy}$. The approximate change "
                f"$\\Delta z$ in $z$, using total differentials, is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "$\\Delta z \\approx dz = z_x\\,\\Delta x + z_y\\,\\Delta y$ with "
                    "both partials evaluated at the base point."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Partial derivatives at the point",
                     "bodyLatex": (
                         f"$z_x = 2{A}x + {C}y = {2 * A * x0 + C * y0}$, "
                         f"$z_y = 2{B}y + {C}x = {2 * B * y0 + C * x0}$."
                     )},
                    {"stepNumber": 2, "title": "Linearise",
                     "bodyLatex": (
                         f"$dz = {2 * A * x0 + C * y0}\\cdot{dx} + "
                         f"{2 * B * y0 + C * x0}\\cdot{dy} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: dz = {ans}.",
            },
        }


class M08ImplicitSurfacePartial(BaseGenerator):
    """Tier 2 — study-pack SF12/PRD06. Partial of z from an implicit surface."""
    unit_id = "M08"; subject_id = "MATH"; template = "implicit_surface_partial"
    difficulty = "hard"; tags = ["partial-differentiation", "implicit", "surface"]

    _POINTS = [(1, 3, 2), (2, 3, 1), (1, 3, 4), (4, 3, 1), (2, 3, 4), (5, 3, 2),
               (1, 4, 2), (2, 4, 5), (3, 4, 1), (4, 4, 3), (1, 5, 3), (4, 5, 2),
               (2, 5, 1), (3, 5, 4), (5, 5, 2), (3, 3, 5)]

    def make(self, rng: SeededRNG):
        k = sp.Integer(rng.choice([2, 3]))
        x0, y0, z0 = rng.choice(self._POINTS)
        # F = x^2 + y^2 + z^2 + k x y z: dz/dx = -F_x/F_z.
        ans = sp.Rational(-(2 * x0 + k * y0 * z0), 2 * z0 + k * x0 * y0)
        options, correct = _distinct_opts(
            rng, ans, [-ans, ans + 1, ans - 1, ans + 2],
        )
        return {
            "stem": (
                f"The surface $x^{{2}} + y^{{2}} + z^{{2}} + {k}xyz = c$ passes through "
                f"$(x, y, z) = ({x0}, {y0}, {z0})$. The value of "
                f"$\\dfrac{{\\partial z}}{{\\partial x}}$ at this point is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "For $F(x,y,z) = c$ with $F_z \\neq 0$ the implicit function "
                    "theorem gives $\\dfrac{\\partial z}{\\partial x} = -\\dfrac{F_x}{F_z}$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Form the gradient",
                     "bodyLatex": (
                         f"$F_x = 2x + {k}yz$, $F_z = 2z + {k}xy$."
                     )},
                    {"stepNumber": 2, "title": "Evaluate the ratio",
                     "bodyLatex": (
                         f"$\\dfrac{{\\partial z}}{{\\partial x}} = "
                         f"-\\dfrac{{2\\cdot{x0} + {k}\\cdot{y0}\\cdot{z0}}}{{"
                         f"2\\cdot{z0} + {k}\\cdot{x0}\\cdot{y0}}} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: -F_x/F_z = {ans} at ({x0}, {y0}, {z0}).",
            },
        }
