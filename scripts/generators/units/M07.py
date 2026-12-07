"""M07 · Application of Derivative — SymPy-verified procedural generators.

Maximum value of a downward parabola, rate of change, minimiser x-coordinate,
and normal slope.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class M07MaxValue(BaseGenerator):
    unit_id = "M07"; subject_id = "MATH"; template = "max_value"
    difficulty = "medium"; tags = ["application-of-derivative", "maxima"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        b = sp.Integer(rng.choice([2, 3, 4, 6]))
        # f(x) = -a x^2 + b x ; vertex at x = b/(2a), max = b^2/(4a)
        maxv = sp.simplify(b**2 / (4 * a))
        values = [maxv, b**2 / (2 * a), -maxv, b**2 / a]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [maxv, maxv + 1, maxv - 1, maxv + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For $f(x)=-{a}x^{{2}}+{b}x$ with $a={a}$, $b={b}$, the maximum value of $f(x)$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For a downward parabola $-ax^2+bx$, the maximum is $\\dfrac{b^2}{4a}$ at $x=\\dfrac{b}{2a}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Vertex maximum",
                     "bodyLatex": "Max $= \\frac{b^2}{4a} = \\frac{" + str(b**2) + "}{4\\cdot" + str(a) + "} = " + latex_expr(maxv) + "$."},
                ],
                "verification_note": f"sympy: max = b^2/(4a) = {maxv}.",
            },
        }


class M07RateOfChange(BaseGenerator):
    unit_id = "M07"; subject_id = "MATH"; template = "rate_of_change"
    difficulty = "easy"; tags = ["application-of-derivative", "rate-of-change"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3]))
        b = sp.Integer(rng.choice([1, 2]))
        x0 = sp.Integer(rng.choice([1, 2, 3]))
        x = sp.symbols("x")
        f = a * x**2 + b * x
        roc = sp.simplify(sp.diff(f, x).subs(x, x0))
        values = [roc, -roc, roc + 1, a * x0 + b]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [roc, roc + 1, roc - 1, roc + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The rate of change of $f(x)={a}x^{{2}}+{b}x$ at $x=x_0$ with $a={a}$, $b={b}$, "
                f"$x_0={x0}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Rate of change $=f'(x_0)=2ax_0+b$.",
                "steps": [
                    {"stepNumber": 1, "title": "Evaluate the derivative",
                     "bodyLatex": f"$f'(x_0) = 2\\cdot{a}\\cdot{x0} + {b} = {latex_expr(roc)}$."},
                ],
                "verification_note": f"sympy: rate = 2*a*x0 + b = {roc}.",
            },
        }


class M07MinimizerX(BaseGenerator):
    unit_id = "M07"; subject_id = "MATH"; template = "minimizer_x"
    difficulty = "medium"; tags = ["application-of-derivative", "minima"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4, 5]))
        b = sp.Integer(rng.choice([2, 4, 6, 8, 10]))
        # f(x) = a x^2 + b x ; minimiser at x = -b/(2a)
        xstar = sp.simplify(-sp.Rational(b, 2 * a))
        values = [xstar, sp.Rational(b, 2 * a), -xstar, sp.Rational(b, a)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [xstar, xstar + 1, xstar - 1, xstar + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For $f(x)={a}x^{{2}}+{b}x$ with $a={a}$, $b={b}$, the $x$-coordinate at which "
                f"$f(x)$ is minimum is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Minimiser of $ax^2+bx$ is at $x=-\\dfrac{b}{2a}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Set derivative to zero",
                     "bodyLatex": f"$f'(x)=2ax+b=0 \\Rightarrow x = -\\frac{{b}}{{2a}} = -\\frac{{{b}}}{{2\\cdot{a}}} = {latex_expr(xstar)}$."},
                ],
                "verification_note": f"sympy: x* = -b/(2a) = {xstar}.",
            },
        }


class M07NormalSlope(BaseGenerator):
    unit_id = "M07"; subject_id = "MATH"; template = "normal_slope"
    difficulty = "hard"; tags = ["application-of-derivative", "normal"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3]))
        b = sp.Integer(rng.choice([1, 2, 3]))
        x0 = sp.Integer(rng.choice([1, 2, 3]))
        x = sp.symbols("x")
        f = a * x**2 + b * x
        tangent = sp.simplify(sp.diff(f, x).subs(x, x0))
        if tangent == 0:
            raise AssertionError("normal: zero tangent slope")
        normal = sp.simplify(-1 / tangent)
        values = [normal, tangent, -tangent, 1 / tangent]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [normal, normal + 1, normal - 1, normal + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The slope of the normal to $y={a}x^{{2}}+{b}x$ at $x=x_0$ with $a={a}$, $b={b}$, "
                f"$x_0={x0}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Normal slope $=-\\dfrac{1}{f'(x_0)}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Tangent then normal",
                     "bodyLatex": f"$f'({x0}) = 2\\cdot{a}\\cdot{x0} + {b} = {latex_expr(tangent)}$; normal slope $= -\\frac{{1}}{{{latex_expr(tangent)}}} = {latex_expr(normal)}$."},
                ],
                "verification_note": f"sympy: normal slope = -1/f'(x0) = {normal}.",
            },
        }


# --------------------------------------------------------------------------- #
# Phase 20 helpers — clean algebraic formatting & distinct option builders
# (mirrors the M06 conventions so stems render without 1x, +-, -- artefacts)
# --------------------------------------------------------------------------- #
import math
from functools import lru_cache


def _p(n) -> str:
    """Parenthesize negative numbers when used in products or powers."""
    v = sp.simplify(n)
    s = latex_expr(v)
    return f"({s})" if (v.is_real and v < 0) else s


def _coef(c: int, sym: str) -> str:
    """Format a leading term c*sym (c != 0) without '1x' or '-1x'."""
    ci = int(c)
    if ci == 1:
        return sym
    if ci == -1:
        return f"-{sym}"
    return f"{ci}{sym}"


def _signed_coef(c: int, sym: str) -> str:
    """Format a trailing signed term +/- |c|*sym (c != 0)."""
    ci = int(c)
    ac = abs(ci)
    sign = "+" if ci > 0 else "-"
    body = sym if ac == 1 else f"{ac}{sym}"
    return f" {sign} {body}"


def _signed_const(c: int) -> str:
    """Format a trailing signed integer constant +/- |c| (c != 0)."""
    ci = int(c)
    return f" + {ci}" if ci > 0 else f" - {abs(ci)}"


def _lin_x(a: int, b: int, var: str = "x") -> str:
    """Format a*var + b cleanly (a != 0, b may be 0)."""
    out = _coef(a, var)
    if int(b) != 0:
        out += _signed_const(int(b))
    return out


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


def _quad_tex(a: int, b: int, c: int, var: str = "x") -> str:
    """Format a*var^2 + b*var + c cleanly (a != 0)."""
    out = _coef(a, f"{var}^{{2}}")
    if int(b) != 0:
        out += _signed_coef(int(b), var)
    if int(c) != 0:
        out += _signed_const(int(c))
    return out


# --------------------------------------------------------------------------- #
# Tier 1 — JELET PYQ-backed templates (2021–2026) + WBJEE 2019
# --------------------------------------------------------------------------- #
class M07TangentSlopeParametric(BaseGenerator):
    """Tier 1 — JELET 2023 Q19. Slope dy/dx of a polynomial parametric curve at t=t0."""
    unit_id = "M07"; subject_id = "MATH"; template = "tangent_slope_parametric"
    difficulty = "medium"; tags = ["application-of-derivative", "tangent", "parametric"]

    def make(self, rng: SeededRNG):
        a = rng.choice([1, 2, 3])
        b = rng.choice([1, 2, 3, 4])
        d = rng.choice([1, 2, 3])
        e = rng.choice([1, 2, 3, 4])
        t0 = rng.choice([1, 2, 3])
        # Reject proportional coordinates, for which the slope is constant and t0 is inactive.
        assert a * e != b * d
        # x = a t^2 + b t, y = d t^2 + e t ; dy/dx = (2 d t + e)/(2 a t + b)
        num = 2 * d * t0 + e
        den = 2 * a * t0 + b
        ans = sp.Rational(num, den)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Rational(den, num), sp.Rational(num + 1, den), sp.Rational(num, den + 1), -ans],
        )
        return {
            "stem": (
                f"The slope of the tangent to the curve $x = {a}t^{{2}} + {b}t$, "
                f"$y = {d}t^{{2}} + {e}t$ at $t = {t0}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For a parametric curve, $\\dfrac{dy}{dx} = \\dfrac{dy/dt}{dx/dt}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Differentiate each coordinate",
                     "bodyLatex": f"$\\dfrac{{dx}}{{dt}} = 2\\cdot{a}t + {b}$, $\\dfrac{{dy}}{{dt}} = 2\\cdot{d}t + {e}$."},
                    {"stepNumber": 2, "title": "Evaluate at t0",
                     "bodyLatex": f"$\\dfrac{{dy}}{{dx}}\\Big|_{{t={t0}}} = \\dfrac{{{num}}}{{{den}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: dy/dx = (2*d*t0+e)/(2*a*t0+b) = {ans}.",
            },
        }


class M07TangentSlopeTrigParam(BaseGenerator):
    """Tier 1 — JELET 2023 Q20. Slope of the tangent to x=a cos t, y=b sin t at t=pi/4."""
    unit_id = "M07"; subject_id = "MATH"; template = "tangent_slope_trig_param"
    difficulty = "medium"; tags = ["application-of-derivative", "tangent", "parametric"]

    def make(self, rng: SeededRNG):
        a = rng.choice([2, 3, 4, 5])
        b = rng.choice([2, 3, 4, 5, 6])
        # x = a cos t, y = b sin t ; dy/dx = -(b/a) cot t ; at t=pi/4, cot=1
        ans = sp.Rational(-b, a)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Rational(b, a), sp.Rational(-a, b), sp.Rational(-b, a + 1), -ans + 1],
        )
        return {
            "stem": (
                f"The slope of the tangent to the curve $x = {a}\\cos t$, "
                f"$y = {b}\\sin t$ at $t = \\dfrac{{\\pi}}{{4}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\dfrac{dy}{dx} = \\dfrac{b\\cos t}{-a\\sin t} = -\\dfrac{b}{a}\\cot t$; at $t=\\pi/4$, $\\cot t = 1$.",
                "steps": [
                    {"stepNumber": 1, "title": "Parametric derivative",
                     "bodyLatex": f"$\\dfrac{{dy}}{{dx}} = -\\dfrac{{{b}}}{{{a}}}\\cot t$."},
                    {"stepNumber": 2, "title": "Evaluate at pi/4",
                     "bodyLatex": f"$\\dfrac{{dy}}{{dx}}\\Big|_{{t=\\pi/4}} = -\\dfrac{{{b}}}{{{a}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: slope = -(b/a)*cot(pi/4) = {ans}.",
            },
        }


class M07ShadowRelatedRate(BaseGenerator):
    """Tier 1 — JELET 2022 Q21. Rate of increase of a shadow's length (related rates)."""
    unit_id = "M07"; subject_id = "MATH"; template = "shadow_related_rate"
    difficulty = "medium"; tags = ["application-of-derivative", "related-rates"]

    def make(self, rng: SeededRNG):
        h = rng.choice([1, 2, 3])
        H = rng.choice([h + 2, h + 3, h + 4, h + 5])
        v = rng.choice([2, 3, 4, 5, 6])
        # shadow length s = h x/(H-h) ; ds/dt = h v/(H-h)
        ans = sp.Rational(h * v, H - h)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Rational(h * v, H), sp.Integer(v), sp.Rational(H * v, H - h), sp.Rational(h * v, H + h)],
        )
        return {
            "stem": (
                f"A man of height ${h}$ m walks away from a lamp post of height ${H}$ m "
                f"at a uniform speed of ${v}$ km/h. The rate at which the length of his "
                f"shadow increases is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Similar triangles give shadow length $s = \\dfrac{hx}{H-h}$, so $\\dfrac{ds}{dt} = \\dfrac{h}{H-h}\\dfrac{dx}{dt}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Similar triangles",
                     "bodyLatex": f"$\\dfrac{{s}}{{{h}}} = \\dfrac{{x}}{{{H} - {h}}}$ gives $s = \\dfrac{{{h}x}}{{{H - h}}}$."},
                    {"stepNumber": 2, "title": "Differentiate",
                     "bodyLatex": f"$\\dfrac{{ds}}{{dt}} = \\dfrac{{{h}}}{{{H - h}}}\\cdot{v} = {latex_expr(ans)}$ km/h."},
                ],
                "verification_note": f"sympy: ds/dt = h*v/(H-h) = {ans}.",
            },
        }


class M07ConeWettedRate(BaseGenerator):
    """Tier 1 — JELET 2026 Q30. Rate of increase of the wetted (lateral) surface of a cone."""
    unit_id = "M07"; subject_id = "MATH"; template = "cone_wetted_rate"
    difficulty = "hard"; tags = ["application-of-derivative", "related-rates", "cone"]

    def make(self, rng: SeededRNG):
        R = rng.choice([3, 4, 5, 6])
        D = 2 * R
        d = rng.choice([d for d in range(2, D) if (2 * d) % 1 == 0])
        Q = rng.choice([2, 3, 4])
        # lateral area L = pi (R/D) sqrt(1+(R/D)^2) d^2 ; dL/dt = 2 Q sqrt(D^2+R^2)/(R d)
        ans = sp.simplify(2 * Q * sp.sqrt(D**2 + R**2) / (R * d))
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(ans * 2), sp.simplify(ans / 2), sp.simplify(ans + 1), sp.simplify(ans - 1)],
        )
        return {
            "stem": (
                f"Water is running into a conical reservoir, ${D}$ cm deep and ${R}$ cm in "
                f"radius at the top, at the rate of ${Q}$ cc/min. The rate at which the "
                f"wetted surface of the reservoir is increasing when the water is ${d}$ cm deep is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "With water depth $d$, radius $r = \\frac{R}{D}d$; lateral area $L = \\pi r\\sqrt{r^2+d^2}$ and $\\frac{dL}{dt} = \\frac{2Q\\sqrt{D^2+R^2}}{Rd}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Similar triangles",
                     "bodyLatex": f"$r = \\dfrac{{{R}}}{{{D}}}d$, slant $l = \\sqrt{{r^2 + d^2}} = \\dfrac{{d\\sqrt{{{D**2 + R**2}}}}}{{{D}}}$."},
                    {"stepNumber": 2, "title": "Differentiate the area",
                     "bodyLatex": f"$L = \\pi r l$, $\\dfrac{{dV}}{{dt}} = \\pi r^2\\dfrac{{dd}}{{dt}} = {Q}$ gives $\\dfrac{{dd}}{{dt}} = \\dfrac{{{Q}}}{{\\pi r^2}}$."},
                    {"stepNumber": 3, "title": "Rate of wetted surface",
                     "bodyLatex": f"$\\dfrac{{dL}}{{dt}} = \\dfrac{{2\\cdot{Q}\\sqrt{{{D**2 + R**2}}}}}{{{R}\\cdot{d}}} = {latex_expr(ans)}$ cm$^2$/min."},
                ],
                "verification_note": f"sympy: dL/dt = 2*Q*sqrt(D^2+R^2)/(R*d) = {ans}.",
            },
        }


class M07CylinderMinSurface(BaseGenerator):
    """Tier 1 — JELET 2026 Q14. Radius of a closed cylinder of least surface area for given volume."""
    unit_id = "M07"; subject_id = "MATH"; template = "cylinder_min_surface"
    difficulty = "medium"; tags = ["application-of-derivative", "optimisation", "cylinder"]

    def make(self, rng: SeededRNG):
        n = rng.choice([2, 3, 4, 5])
        k = 2 * n**3
        # V = k pi ; S = 2 pi r^2 + 2V/r ; min at r^3 = V/(2 pi) = n^3
        ans = sp.Integer(n)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Integer(n - 1) if n > 1 else sp.Integer(n + 1), sp.Integer(n + 1), sp.Integer(2 * n), sp.Rational(n, 2)],
        )
        return {
            "stem": (
                f"A closed cylinder has volume $V = {k}\\pi$. If its surface area is least, "
                f"the radius of its circular base is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "With $V = \\pi r^2 h$, surface $S = 2\\pi r^2 + \\frac{2V}{r}$; $S' = 0$ gives $r^3 = \\frac{V}{2\\pi}$ (and $h = 2r$).",
                "steps": [
                    {"stepNumber": 1, "title": "Eliminate h",
                     "bodyLatex": f"$h = \\dfrac{{V}}{{\\pi r^2}}$, so $S = 2\\pi r^2 + \\dfrac{{2V}}{{r}}$."},
                    {"stepNumber": 2, "title": "Minimise",
                     "bodyLatex": f"$S' = 4\\pi r - \\dfrac{{2V}}{{r^2}} = 0 \\Rightarrow r^3 = \\dfrac{{V}}{{2\\pi}} = {n**3}$, so $r = {n}$."},
                ],
                "verification_note": f"sympy: r = (V/(2*pi))^(1/3) = {ans}.",
            },
        }


class M07ConeCylinderVolumeRatio(BaseGenerator):
    """Tier 1 — JELET 2025 Q26. Volume of the largest cylinder inscribed in a cone."""
    unit_id = "M07"; subject_id = "MATH"; template = "cone_cylinder_volume_ratio"
    difficulty = "medium"; tags = ["application-of-derivative", "optimisation", "cone"]

    def make(self, rng: SeededRNG):
        R = rng.choice([3, 6])
        H = rng.choice([6, 9, 12])
        # cone vol p = (1/3) pi R^2 H ; largest cylinder r=2R/3, h=H/3 ; q = (4/27) pi R^2 H
        ans = sp.simplify(sp.Rational(4, 27) * sp.pi * R**2 * H)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(sp.Rational(1, 3) * sp.pi * R**2 * H),
             sp.simplify(sp.Rational(4, 27) * sp.pi * R * H),
             sp.simplify(ans * 2), sp.simplify(ans / 2)],
        )
        return {
            "stem": (
                f"A right circular cone has base radius ${R}$ and height ${H}$. The volume "
                f"of the largest right circular cylinder that can be inscribed in the cone is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For an inscribed cylinder of radius $r$, height $h = H(1 - r/R)$; volume is maximised at $r = 2R/3$, $h = H/3$.",
                "steps": [
                    {"stepNumber": 1, "title": "Relate r and h",
                     "bodyLatex": f"$\\dfrac{{r}}{{{R}}} + \\dfrac{{h}}{{{H}}} = 1$, so $h = {H}\\left(1 - \\dfrac{{r}}{{{R}}}\\right)$."},
                    {"stepNumber": 2, "title": "Maximise the volume",
                     "bodyLatex": f"$q = \\pi r^2 h$ is max at $r = \\dfrac{{2R}}{{3}}$, $h = \\dfrac{{H}}{{3}}$, giving $q = \\dfrac{{4}}{{27}}\\pi R^2 H = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: q = (4/27)*pi*R^2*H = {ans}.",
            },
        }


class M07MaxProductLinearConstraint(BaseGenerator):
    """Tier 1 — JELET 2024 Q19. Maximum of xy subject to ax+by=c (AM-GM / Lagrange)."""
    unit_id = "M07"; subject_id = "MATH"; template = "max_product_linear_constraint"
    difficulty = "medium"; tags = ["application-of-derivative", "optimisation", "am-gm"]

    def make(self, rng: SeededRNG):
        a = rng.choice([1, 2, 3])
        b = rng.choice([2, 3, 4])
        c = rng.choice([4, 5, 6])
        # max xy = c^2/(4ab) at ax = by = c/2
        ans = sp.Rational(c**2, 4 * a * b)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Rational(c**2, 2 * a * b), sp.Rational(c**2, 4 * a), sp.Rational(c, 4 * a * b), sp.Rational(c**2, a * b)],
        )
        return {
            "stem": (
                f"The maximum value of $xy$ subject to the condition ${a}x + {b}y = {c}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "By AM-GM, $ax + by \\ge 2\\sqrt{abxy}$, so $xy \\le \\dfrac{c^2}{4ab}$ with equality at $ax = by = c/2$.",
                "steps": [
                    {"stepNumber": 1, "title": "AM-GM bound",
                     "bodyLatex": f"${c} = {a}x + {b}y \\ge 2\\sqrt{{{a * b}xy}}$, so $xy \\le \\dfrac{{{c**2}}}{{4\\cdot{a}\\cdot{b}}}$."},
                    {"stepNumber": 2, "title": "Maximum",
                     "bodyLatex": f"$\\max xy = {latex_expr(ans)}$, attained at $x = \\dfrac{{{c}}}{{2\\cdot{a}}}$, $y = \\dfrac{{{c}}}{{2\\cdot{b}}}$."},
                ],
                "verification_note": f"sympy: max xy = c^2/(4ab) = {ans}.",
            },
        }


class M07MinMaxQuadraticRelation(BaseGenerator):
    """Tier 1 — JELET 2023 Q21. min f - max g for the paired quadratics."""
    unit_id = "M07"; subject_id = "MATH"; template = "min_max_quadratic_relation"
    difficulty = "medium"; tags = ["application-of-derivative", "maxima", "minima"]

    def make(self, rng: SeededRNG):
        b = rng.choice([1, 2, 3])
        c = rng.choice([2, 3, 4])
        # f = x^2+2bx+2c^2, min = 2c^2-b^2 ; g = -x^2-2cx+b^2, max = b^2+c^2
        ans = sp.Integer(c**2 - 2 * b**2)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Integer(2 * c**2 - b**2), sp.Integer(b**2 + c**2), sp.Integer(c**2 + 2 * b**2), sp.Integer(2 * b**2 - c**2)],
        )
        return {
            "stem": (
                f"If $f(x) = x^{{2}} + {2 * b}x + {2 * c**2}$ and "
                f"$g(x) = -x^{{2}} - {2 * c}x + {b**2}$, then $\\min f(x) - \\max g(x)$ equals"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\min f = 2c^2 - b^2$ at $x = -b$ and $\\max g = b^2 + c^2$ at $x = -c$.",
                "steps": [
                    {"stepNumber": 1, "title": "Vertex values",
                     "bodyLatex": f"$f'(x) = 2x + {2 * b} = 0 \\Rightarrow x = -{b}$, $\\min f = {2 * c**2 - b**2}$; $g'(x) = -2x - {2 * c} = 0 \\Rightarrow x = -{c}$, $\\max g = {b**2 + c**2}$."},
                    {"stepNumber": 2, "title": "Difference",
                     "bodyLatex": f"$(2c^2 - b^2) - (b^2 + c^2) = c^2 - 2b^2 = {ans}$."},
                ],
                "verification_note": f"sympy: min f - max g = c^2 - 2b^2 = {ans}.",
            },
        }


class M07NormalHyperbolaChord(BaseGenerator):
    """Tier 1 — JELET 2024 Q9. Second intersection of a normal to xy=k^2 (t1^3 t2 = -1)."""
    unit_id = "M07"; subject_id = "MATH"; template = "normal_hyperbola_chord"
    difficulty = "hard"; tags = ["application-of-derivative", "normal", "hyperbola"]

    def make(self, rng: SeededRNG):
        k = rng.choice([2, 3])
        t1 = rng.choice([2, 3])
        # normal at (k t1, k/t1) meets xy=k^2 again at t2 with t1^3 t2 = -1
        ans = sp.Rational(-1, t1**3)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Rational(1, t1**3), sp.Rational(-1, t1**2), sp.Rational(-t1**3), sp.Rational(-1, t1)],
        )
        return {
            "stem": (
                f"If the normal to the curve $xy = {k**2}$ at the point "
                f"$({k}t_1, \\dfrac{{{k}}}{{t_1}})$ meets the curve again at the point "
                f"$({k}t_2, \\dfrac{{{k}}}{{t_2}})$, where $t_1 = {t1}$, then $t_2$ equals"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "The normal at $(kt_1, k/t_1)$ has slope $t_1^2$; imposing the second point gives $t_1^3 t_2 = -1$.",
                "steps": [
                    {"stepNumber": 1, "title": "Normal slope",
                     "bodyLatex": f"$\\dfrac{{dy}}{{dx}} = -\\dfrac{{y}}{{x}} = -\\dfrac{{1}}{{t_1^2}}$, so the normal slope is $t_1^2$."},
                    {"stepNumber": 2, "title": "Second intersection",
                     "bodyLatex": f"$\\dfrac{{k}}{{t_2}} - \\dfrac{{k}}{{t_1}} = t_1^2(k t_2 - k t_1)$ simplifies to $t_1^3 t_2 = -1$, so $t_2 = -\\dfrac{{1}}{{t_1^3}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: t2 = -1/t1^3 = {ans}.",
            },
        }


class M07IncreasingIntervalLogQuad(BaseGenerator):
    """Tier 1 — JELET 2024 Q18. Right endpoint of the increasing interval of a log-quadratic."""
    unit_id = "M07"; subject_id = "MATH"; template = "increasing_interval_log_quad"
    difficulty = "medium"; tags = ["application-of-derivative", "monotonicity"]

    def make(self, rng: SeededRNG):
        a = rng.choice([2, 8, 18])
        h = rng.choice([1, 2, 3])
        # f = a log(x-h) - x^2 + 2 h x + 1 ; f' = a/(x-h) - 2(x-h) ; increasing till h+sqrt(a/2)
        root = int(math.isqrt(a // 2))
        ans = sp.Integer(h + root)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Integer(h + root + 1), sp.Integer(h + root - 1), sp.Integer(h), sp.Integer(h + 2 * root)],
        )
        return {
            "stem": (
                f"The function $f(x) = {a}\\log_e(x - {h}) - x^{{2}} + {2 * h}x + 1$ "
                f"increases in the interval"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$f'(x) = \\dfrac{a}{x-h} - 2(x-h)$; with $u = x - h$, $f' > 0 \\iff u^2 < a/2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Derivative",
                     "bodyLatex": f"$f'(x) = \\dfrac{{{a}}}{{x - {h}}} - 2x + {2 * h} = \\dfrac{{{a} - 2(x - {h})^2}}{{x - {h}}}$."},
                    {"stepNumber": 2, "title": "Sign",
                     "bodyLatex": f"For $x > {h}$, $f' > 0 \\iff (x - {h})^2 < {a // 2}$, i.e. $x < {h} + {root}$. The interval is $({h}, {ans})$."},
                ],
                "verification_note": f"sympy: right endpoint = h + sqrt(a/2) = {ans}.",
            },
        }


class M07CubicDerivativeMin(BaseGenerator):
    """Tier 1 — JELET 2024 Q37. Minimum value of f' for a cubic with no local extrema."""
    unit_id = "M07"; subject_id = "MATH"; template = "cubic_derivative_min"
    difficulty = "medium"; tags = ["application-of-derivative", "monotonicity", "cubic"]

    def make(self, rng: SeededRNG):
        p = rng.choice([0, 2, 4])
        q = rng.choice([3, 4, 6])
        while p * p >= 3 * q:
            q += 1
        r = rng.choice([1, 2, 5])
        # f = x^3 + p x^2 + q x + r ; f' = 3x^2+2px+q ; min f' = q - p^2/3 (no extrema)
        ans = sp.Rational(3 * q - p * p, 3)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Rational(3 * q - p * p, 2), sp.Integer(q), sp.Rational(q - p * p, 3), sp.Rational(3 * q + p * p, 3)],
        )
        return {
            "stem": (
                f"For the function $f(x) = x^{{3}} + {p}x^{{2}} + {q}x + {r}$ with "
                f"${p**2} < {3 * q}$, the minimum value of $f'(x)$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$f'(x) = 3x^2 + 2px + q$ is an upward parabola with minimum $q - p^2/3$; since $p^2 < 3q$ this is positive, so $f$ has no local extremum.",
                "steps": [
                    {"stepNumber": 1, "title": "Derivative",
                     "bodyLatex": f"$f'(x) = 3x^2 + {2 * p}x + {q}$."},
                    {"stepNumber": 2, "title": "Minimum of f'",
                     "bodyLatex": f"$\\min f' = q - \\dfrac{{p^2}}{{3}} = \\dfrac{{{3 * q - p * p}}}{{3}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: min f' = (3q-p^2)/3 = {ans}.",
            },
        }


class M07MonotonicityInverseTrigLog(BaseGenerator):
    """Tier 1 — JELET 2025 Q25. f'(x0) for f = ax + cot^-1 x + log(sqrt(1+x^2)-x)."""
    unit_id = "M07"; subject_id = "MATH"; template = "monotonicity_inverse_trig_log"
    difficulty = "medium"; tags = ["application-of-derivative", "monotonicity", "inverse-trig"]

    def make(self, rng: SeededRNG):
        a = rng.choice([2, 3])
        m = rng.choice([3, 8, 15])
        # f' = a - 1/(1+x^2) - 1/sqrt(1+x^2) ; at x0=sqrt(m), 1+m is a perfect square
        x0 = sp.sqrt(m)
        ans = sp.simplify(a - sp.Rational(1, 1 + m) - 1 / sp.sqrt(1 + m))
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(a - sp.Rational(1, 1 + m)), sp.simplify(a - 1 / sp.sqrt(1 + m)),
             sp.simplify(ans + 1), sp.simplify(ans - 1)],
        )
        return {
            "stem": (
                f"If $y = {a}x + \\cot^{{-1}} x + \\log\\left(\\sqrt{{1 + x^{{2}}}} - x\\right)$, "
                f"then $\\dfrac{{dy}}{{dx}}$ at $x = \\sqrt{{{m}}}$ equals"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\dfrac{d}{dx}\\cot^{-1}x = -\\dfrac{1}{1+x^2}$ and $\\dfrac{d}{dx}\\log(\\sqrt{1+x^2}-x) = -\\dfrac{1}{\\sqrt{1+x^2}}$, so $y' = a - \\dfrac{1}{1+x^2} - \\dfrac{1}{\\sqrt{1+x^2}} \\ge 0$.",
                "steps": [
                    {"stepNumber": 1, "title": "Differentiate",
                     "bodyLatex": f"$y' = {a} - \\dfrac{{1}}{{1 + x^2}} - \\dfrac{{1}}{{\\sqrt{{1 + x^2}}}}$."},
                    {"stepNumber": 2, "title": "Evaluate at sqrt(m)",
                     "bodyLatex": f"At $x = \\sqrt{{{m}}}$, $1 + x^2 = {1 + m}$, so $y' = {a} - \\dfrac{{1}}{{{1 + m}}} - \\dfrac{{1}}{{{int(sp.sqrt(1 + m))}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: y'(sqrt(m)) = a - 1/(1+m) - 1/sqrt(1+m) = {ans}.",
            },
        }


class M07PiecewiseMaxValue(BaseGenerator):
    """Tier 1 — JELET 2025 Q35. Maximum value of a piecewise quadratic/linear function."""
    unit_id = "M07"; subject_id = "MATH"; template = "piecewise_max_value"
    difficulty = "medium"; tags = ["application-of-derivative", "piecewise", "maxima"]

    def make(self, rng: SeededRNG):
        a = rng.choice([1, 2, 3])
        b = rng.choice([2 * a + 1, 2 * a + 3, 2 * a + 5])
        c = rng.choice([1, 2, 3, 5])
        # f = a x^2 + b x + c on [-1,2] (increasing since b>2a, a>0) ; (f(2)+2)-x on (2,3]
        f2 = 4 * a + 2 * b + c
        m = f2 + 2
        ans = sp.Integer(f2)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Integer(f2 + 1), sp.Integer(f2 - 1), sp.Integer(a + b + c), sp.Integer(4 * a + b + c)],
        )
        return {
            "stem": (
                f"Let $f(x) = \\begin{{cases}} {a}x^{{2}} + {b}x + {c}, & -1 \\le x \\le 2 \\\\ "
                f"{m} - x, & 2 < x \\le 3 \\end{{cases}}$. The maximum value of $f(x)$ on $[-1, 3]$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "On $[-1,2]$, $f'(x) = 2ax + b > 0$ (as $b > 2a$), so $f$ increases to $f(2)$; on $(2,3]$ it decreases from $f(2)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Monotonicity on [-1,2]",
                     "bodyLatex": f"$f'(x) = {2 * a}x + {b} \\ge -{2 * a} + {b} > 0$ on $[-1, 2]$."},
                    {"stepNumber": 2, "title": "Maximum at the junction",
                     "bodyLatex": f"$f(2) = 4\\cdot{a} + 2\\cdot{b} + {c} = {f2}$, and $f$ decreases on $(2, 3]$, so $\\max f = {f2}$."},
                ],
                "verification_note": f"sympy: max f = f(2) = 4a+2b+c = {ans}.",
            },
        }


class M07RectangleTriangleMaxArea(BaseGenerator):
    """Tier 1 — JELET 2022 Q19. Maximum area of a rectangle inscribed in a right triangle."""
    unit_id = "M07"; subject_id = "MATH"; template = "rectangle_triangle_max_area"
    difficulty = "medium"; tags = ["application-of-derivative", "optimisation", "area"]

    def make(self, rng: SeededRNG):
        p = rng.choice([4, 6, 8, 10])
        q = rng.choice([3, 4, 6, 8])
        # rectangle with sides x, y, x/p + y/q = 1 ; area xy max = pq/4 at x=p/2, y=q/2
        ans = sp.Rational(p * q, 4)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Rational(p * q, 2), sp.Rational(p * q, 8), sp.Rational(p + q, 2), sp.Rational(p * q, 3)],
        )
        return {
            "stem": (
                f"A rectangle is inscribed in a right-angled triangle with legs ${p}$ and ${q}$, "
                f"so as to have one corner coincident with the right angle. The maximum area of "
                f"the rectangle is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "If the rectangle has sides $x, y$ then $\\frac{x}{p} + \\frac{y}{q} = 1$; the area $xy$ is maximal when $x = p/2$, $y = q/2$ (the far corner bisects the hypotenuse).",
                "steps": [
                    {"stepNumber": 1, "title": "Constraint",
                     "bodyLatex": f"$y = q\\left(1 - \\dfrac{{x}}{{{p}}}\\right)$, so $A = xy = {q}x - \\dfrac{{{q}}}{{{p}}}x^2$."},
                    {"stepNumber": 2, "title": "Maximise",
                     "bodyLatex": f"$A' = 0 \\Rightarrow x = \\dfrac{{{p}}}{{2}}$, $A_{{\\max}} = \\dfrac{{pq}}{{4}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: max area = p*q/4 = {ans}.",
            },
        }


class M07InterpErrorBound(BaseGenerator):
    """Tier 1 — JELET 2021 Q7. Linear-interpolation maximum error h^2/8 (unit second derivative)."""
    unit_id = "M07"; subject_id = "MATH"; template = "interp_error_bound"
    difficulty = "medium"; tags = ["application-of-derivative", "approximation", "error"]

    def make(self, rng: SeededRNG):
        n = rng.choice([4, 5, 8, 10])
        # f(x)=x^2/2, f''=1 ; linear interp on [0,h], h=1/n ; max error = h^2/8
        ans = sp.Rational(1, 8 * n * n)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Rational(1, 4 * n * n), sp.Rational(1, 8 * n), sp.Rational(1, 2 * n * n), sp.Rational(1, n * n)],
        )
        return {
            "stem": (
                f"For the function $f(x) = \\dfrac{{x^{{2}}}}{{2}}$, the maximum error in linear "
                f"interpolation over an interval of length $h = \\dfrac{{1}}{{{n}}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "The interpolation error is $\\frac{f''(\\xi)}{2}(x-x_0)(x-x_1)$; its maximum on an interval of length $h$ is $\\frac{h^2}{8}\\max|f''|$.",
                "steps": [
                    {"stepNumber": 1, "title": "Error formula",
                     "bodyLatex": "$f(x) - P_1(x) = \\dfrac{f''(\\xi)}{2}(x - x_0)(x - x_1)$, and $\\max|(x-x_0)(x-x_1)| = \\dfrac{h^2}{4}$ at the midpoint."},
                    {"stepNumber": 2, "title": "Maximum error",
                     "bodyLatex": f"$f'' = 1$, so $\\max|\\text{{error}}| = \\dfrac{{h^2}}{{8}} = \\dfrac{{1}}{{8\\cdot{n}^2}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: max error = h^2/8 = 1/(8 n^2) = {ans}.",
            },
        }


class M07NormalHyperbolaSlope(BaseGenerator):
    """Tier 1 — JELET 2023 Q37. Slope of the normal to xy=k at a point (x0, k/x0)."""
    unit_id = "M07"; subject_id = "MATH"; template = "normal_hyperbola_slope"
    difficulty = "medium"; tags = ["application-of-derivative", "normal", "hyperbola"]

    def make(self, rng: SeededRNG):
        k = rng.choice([2, 3, 4])
        x0 = rng.choice([1, 2, 3])
        # xy=k ; dy/dx = -y/x = -k/x0^2 ; normal slope = x0^2/k
        ans = sp.Rational(x0**2, k)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Rational(-x0**2, k), sp.Rational(k, x0**2), sp.Rational(x0, k), sp.Rational(x0**2, k + 1)],
        )
        return {
            "stem": (
                f"The slope of the normal to the curve $xy = {k}$ at the point "
                f"$({x0}, \\dfrac{{{k}}}{{{x0}}})$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Differentiating $xy = k$ gives $y + x\\frac{dy}{dx} = 0$, so the tangent slope is $-y/x$ and the normal slope is $x/y$.",
                "steps": [
                    {"stepNumber": 1, "title": "Tangent slope",
                     "bodyLatex": f"$\\dfrac{{dy}}{{dx}} = -\\dfrac{{y}}{{x}} = -\\dfrac{{{k}}}{{{x0**2}}}$ at the point."},
                    {"stepNumber": 2, "title": "Normal slope",
                     "bodyLatex": f"Normal slope $= \\dfrac{{x_0^2}}{{k}} = \\dfrac{{{x0**2}}}{{{k}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: normal slope = x0^2/k = {ans}.",
            },
        }


class M07ParabolaMinValue(BaseGenerator):
    """Tier 1 — WBJEE 2019. Minimum value of an upward parabola (no maximum)."""
    unit_id = "M07"; subject_id = "MATH"; template = "parabola_min_value"
    difficulty = "easy"; tags = ["application-of-derivative", "minima", "parabola"]

    def make(self, rng: SeededRNG):
        a = rng.choice([1, 2, 3])
        b = rng.choice([-12, -8, -6, -4])
        c = rng.choice([5, 7, 9])
        # f = a x^2 + b x + c, a>0 ; min value = c - b^2/(4a) at x = -b/(2a)
        ans = sp.simplify(c - sp.Rational(b**2, 4 * a))
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(c + sp.Rational(b**2, 4 * a)), sp.Integer(c), sp.simplify(ans + 1), sp.simplify(ans - 1)],
        )
        return {
            "stem": (
                f"The minimum value of $f(x) = {a}x^{{2}}{_signed_coef(b, 'x')}{_signed_const(c)}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "An upward parabola has no maximum; its minimum is $c - \\frac{b^2}{4a}$ at $x = -\\frac{b}{2a}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Vertex",
                     "bodyLatex": f"$f'(x) = {2 * a}x{_signed_const(b)} = 0 \\Rightarrow x = {latex_expr(sp.Rational(-b, 2 * a))}$."},
                    {"stepNumber": 2, "title": "Minimum value",
                     "bodyLatex": f"$f_{{\\min}} = {c} - \\dfrac{{{b**2}}}{{4\\cdot{a}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: min value = c - b^2/(4a) = {ans}.",
            },
        }


# --------------------------------------------------------------------------- #
# Tier 2 — canonical syllabus / study-pack gaps (no direct PYQ)
# --------------------------------------------------------------------------- #
class M07LadderSlidingRate(BaseGenerator):
    """Tier 2 — Ladder sliding down a wall: rate of descent of the top."""
    unit_id = "M07"; subject_id = "MATH"; template = "ladder_sliding_rate"
    difficulty = "medium"; tags = ["application-of-derivative", "related-rates"]

    def make(self, rng: SeededRNG):
        x = rng.choice([3, 4, 5])
        y = rng.choice([y for y in (3, 4, 5, 6) if y != x])
        v = rng.choice([1, 2, 3])
        # x^2 + y^2 = L^2 ; dy/dt = -(x/y) dx/dt
        ans = sp.Rational(-x * v, y)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Rational(x * v, y), sp.Rational(-y * v, x), sp.Rational(-x * v, y + 1), sp.Rational(-x, y)],
        )
        return {
            "stem": (
                f"A ladder slides down a wall. When its foot is ${x}$ m from the wall and its "
                f"top is ${y}$ m above the ground, the foot slides away from the wall at "
                f"${v}$ m/s. The rate at which the top of the ladder is descending is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "With $x^2 + y^2 = L^2$, differentiating gives $x\\frac{dx}{dt} + y\\frac{dy}{dt} = 0$.",
                "steps": [
                    {"stepNumber": 1, "title": "Differentiate the constraint",
                     "bodyLatex": f"${x}\\cdot{v} + {y}\\dfrac{{dy}}{{dt}} = 0$."},
                    {"stepNumber": 2, "title": "Rate of descent",
                     "bodyLatex": f"$\\dfrac{{dy}}{{dt}} = -\\dfrac{{{x}\\cdot{v}}}{{{y}}} = {latex_expr(ans)}$ m/s (negative: descending)."},
                ],
                "verification_note": f"sympy: dy/dt = -(x/y)*v = {ans}.",
            },
        }


class M07SphereVolumeRate(BaseGenerator):
    """Tier 2 — Rate of change of a sphere's radius given dV/dt."""
    unit_id = "M07"; subject_id = "MATH"; template = "sphere_volume_rate"
    difficulty = "easy"; tags = ["application-of-derivative", "related-rates", "sphere"]

    def make(self, rng: SeededRNG):
        r = rng.choice([2, 3, 4])
        k = rng.choice([2, 4, 8])
        # V = (4/3) pi r^3 ; dV/dt = 4 pi r^2 dr/dt = 4 pi k ; dr/dt = k/r^2
        ans = sp.Rational(k, r**2)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Rational(k, r), sp.Rational(4 * k, r**2), sp.Rational(k, 4 * r**2), sp.Rational(r**2, k)],
        )
        return {
            "stem": (
                f"A spherical balloon has radius ${r}$ cm and its volume is increasing at "
                f"$4\\pi k$ cm$^3$/s with $k = {k}$. The rate of increase of its radius is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$V = \\frac{4}{3}\\pi r^3$ gives $\\frac{dV}{dt} = 4\\pi r^2\\frac{dr}{dt}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Differentiate",
                     "bodyLatex": f"$4\\pi\\cdot{r**2}\\dfrac{{dr}}{{dt}} = 4\\pi\\cdot{k}$."},
                    {"stepNumber": 2, "title": "Radius rate",
                     "bodyLatex": f"$\\dfrac{{dr}}{{dt}} = \\dfrac{{{k}}}{{{r**2}}} = {latex_expr(ans)}$ cm/s."},
                ],
                "verification_note": f"sympy: dr/dt = k/r^2 = {ans}.",
            },
        }


class M07ApproxDeltaY(BaseGenerator):
    """Tier 2 — Linear approximation Delta y approx f'(x) Delta x (study-pack SF formula)."""
    unit_id = "M07"; subject_id = "MATH"; template = "approx_delta_y"
    difficulty = "easy"; tags = ["application-of-derivative", "approximation"]

    def make(self, rng: SeededRNG):
        a = rng.choice([1, 2, 3])
        b = rng.choice([1, 2, 3])
        x0 = rng.choice([1, 2, 3])
        n = rng.choice([5, 10, 20])
        # f = a x^2 + b x ; f'(x0) = 2 a x0 + b ; Delta y approx f'(x0)/n
        ans = sp.Rational(2 * a * x0 + b, n)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Rational(2 * a * x0 + b, n + 1), sp.Rational(a * x0 + b, n), sp.Rational(2 * a * x0 + b, 2 * n), sp.Rational(2 * a + b, n)],
        )
        return {
            "stem": (
                f"Using linear approximation, the approximate change in $f(x) = {a}x^{{2}} + {b}x$ "
                f"when $x$ increases from ${x0}$ by $\\Delta x = \\dfrac{{1}}{{{n}}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\Delta y \\approx f'(x_0)\\Delta x$ with $f'(x) = 2ax + b$.",
                "steps": [
                    {"stepNumber": 1, "title": "Derivative at x0",
                     "bodyLatex": f"$f'({x0}) = 2\\cdot{a}\\cdot{x0} + {b} = {2 * a * x0 + b}$."},
                    {"stepNumber": 2, "title": "Approximate change",
                     "bodyLatex": f"$\\Delta y \\approx {2 * a * x0 + b}\\cdot\\dfrac{{1}}{{{n}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: Delta y = (2 a x0 + b)/n = {ans}.",
            },
        }


class M07TangentInterceptX(BaseGenerator):
    """Tier 2 — x-intercept of the tangent to y=ax^2+bx at x0."""
    unit_id = "M07"; subject_id = "MATH"; template = "tangent_intercept_x"
    difficulty = "medium"; tags = ["application-of-derivative", "tangent", "intercept"]

    def make(self, rng: SeededRNG):
        a = rng.choice([1, 2, 3])
        b = rng.choice([1, 2, 3])
        x0 = rng.choice([1, 2, 3])
        # x_int = x0 - y0/f'(x0) = x0 (a x0 + b)/(2 a x0 + b)
        ans = sp.Rational(x0 * (a * x0 + b), 2 * a * x0 + b)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Rational(x0 * (a * x0 + b), a * x0 + b), sp.Rational(x0, 2 * a * x0 + b), sp.Rational(a * x0 + b, 2 * a * x0 + b), sp.Rational(x0 * (2 * a * x0 + b), a * x0 + b)],
        )
        return {
            "stem": (
                f"The tangent to $y = {a}x^{{2}} + {b}x$ at $x = {x0}$ meets the $x$-axis at $x$ equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "The tangent is $y - y_0 = f'(x_0)(x - x_0)$; setting $y = 0$ gives $x = x_0 - \\frac{y_0}{f'(x_0)}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Point and slope",
                     "bodyLatex": f"$y_0 = {a}\\cdot{x0**2} + {b}\\cdot{x0} = {a * x0**2 + b * x0}$, $f'({x0}) = {2 * a * x0 + b}$."},
                    {"stepNumber": 2, "title": "x-intercept",
                     "bodyLatex": f"$x = {x0} - \\dfrac{{{a * x0**2 + b * x0}}}{{{2 * a * x0 + b}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: x_int = x0*(a x0+b)/(2 a x0+b) = {ans}.",
            },
        }


class M07NormalInterceptX(BaseGenerator):
    """Tier 2 — x-intercept of the normal to y=ax^2+bx at x0."""
    unit_id = "M07"; subject_id = "MATH"; template = "normal_intercept_x"
    difficulty = "medium"; tags = ["application-of-derivative", "normal", "intercept"]

    def make(self, rng: SeededRNG):
        a = rng.choice([1, 2])
        b = rng.choice([2, 3])
        x0 = rng.choice([1, 2])
        # x_int = x0 + y0 f'(x0) = x0 + (a x0^2 + b x0)(2 a x0 + b)
        y0 = a * x0**2 + b * x0
        fp = 2 * a * x0 + b
        ans = sp.Integer(x0 + y0 * fp)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Integer(x0 + y0), sp.Integer(y0 * fp), sp.Integer(x0 - y0 * fp), sp.Integer(x0 + y0 * fp + 1)],
        )
        return {
            "stem": (
                f"The normal to $y = {a}x^{{2}}{_signed_coef(b, 'x') if b else ''}$ at $x = {x0}$ "
                f"meets the $x$-axis at $x$ equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "The normal is $y - y_0 = -\\frac{1}{f'(x_0)}(x - x_0)$; setting $y = 0$ gives $x = x_0 + y_0 f'(x_0)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Point and slope",
                     "bodyLatex": f"$y_0 = {y0}$, $f'({x0}) = {fp}$."},
                    {"stepNumber": 2, "title": "x-intercept",
                     "bodyLatex": f"$x = {x0} + {y0}\\cdot{fp} = {ans}$."},
                ],
                "verification_note": f"sympy: x_int = x0 + y0 f'(x0) = {ans}.",
            },
        }


class M07TangentParallelLine(BaseGenerator):
    """Tier 2 — Point where the tangent to y=ax^2+bx is parallel to a given line."""
    unit_id = "M07"; subject_id = "MATH"; template = "tangent_parallel_line"
    difficulty = "easy"; tags = ["application-of-derivative", "tangent"]

    def make(self, rng: SeededRNG):
        a = rng.choice([1, 2, 3])
        b = rng.choice([2, 3])
        m = rng.choice([2 * a + b + 2, 2 * a + b + 4, 2 * a + b + 6])
        # f'(x) = 2 a x + b = m ; x = (m-b)/(2a)
        ans = sp.Rational(m - b, 2 * a)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Rational(m - b, a), sp.Rational(m + b, 2 * a), sp.Rational(m - b, 2), sp.Rational(m, 2 * a)],
        )
        return {
            "stem": (
                f"The tangent to $y = {a}x^{{2}}{_signed_coef(b, 'x') if b else ''}$ is parallel to "
                f"the line of slope ${m}$. The $x$-coordinate of the point of contact is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Parallel tangents have equal slopes: $f'(x) = m$.",
                "steps": [
                    {"stepNumber": 1, "title": "Set slopes equal",
                     "bodyLatex": f"$f'(x) = {2 * a}x + {b} = {m}$."},
                    {"stepNumber": 2, "title": "Solve",
                     "bodyLatex": f"$x = \\dfrac{{{m} - {b}}}{{{2 * a}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: x = (m-b)/(2a) = {ans}.",
            },
        }


class M07SubtangentLength(BaseGenerator):
    """Tier 2 — Subtangent length |y/f'| (study-pack SF formula)."""
    unit_id = "M07"; subject_id = "MATH"; template = "subtangent_length"
    difficulty = "medium"; tags = ["application-of-derivative", "subtangent"]

    def make(self, rng: SeededRNG):
        a = rng.choice([1, 2, 3])
        b = rng.choice([1, 2, 3])
        x0 = rng.choice([1, 2, 3])
        # subtangent = |y0/f'(x0)| = (a x0^2 + b x0)/(2 a x0 + b)
        ans = sp.Rational(a * x0**2 + b * x0, 2 * a * x0 + b)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Rational(a * x0**2 + b * x0, a * x0 + b), sp.Rational(2 * a * x0 + b, a * x0**2 + b * x0), sp.Rational(a * x0 + b, 2 * a * x0 + b), sp.Rational(a * x0**2 + b * x0, 2 * a * x0)],
        )
        return {
            "stem": (
                f"The length of the subtangent to $y = {a}x^{{2}} + {b}x$ at $x = {x0}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "The subtangent length is $\\left|\\dfrac{y_0}{f'(x_0)}\\right|$.",
                "steps": [
                    {"stepNumber": 1, "title": "Point and slope",
                     "bodyLatex": f"$y_0 = {a * x0**2 + b * x0}$, $f'({x0}) = {2 * a * x0 + b}$."},
                    {"stepNumber": 2, "title": "Subtangent",
                     "bodyLatex": f"$\\left|\\dfrac{{y_0}}{{f'(x_0)}}\\right| = \\dfrac{{{a * x0**2 + b * x0}}}{{{2 * a * x0 + b}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: subtangent = (a x0^2+b x0)/(2 a x0+b) = {ans}.",
            },
        }


class M07SubnormalLength(BaseGenerator):
    """Tier 2 — Subnormal length |y f'| (study-pack SF formula)."""
    unit_id = "M07"; subject_id = "MATH"; template = "subnormal_length"
    difficulty = "medium"; tags = ["application-of-derivative", "subnormal"]

    def make(self, rng: SeededRNG):
        a = rng.choice([1, 2])
        b = rng.choice([1, 2])
        x0 = rng.choice([1, 2])
        # subnormal = |y0 f'(x0)| = (a x0^2 + b x0)(2 a x0 + b)
        ans = sp.Integer((a * x0**2 + b * x0) * (2 * a * x0 + b))
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Integer((a * x0**2 + b * x0) * (a * x0 + b)), sp.Integer(a * x0**2 + b * x0), sp.Integer(2 * a * x0 + b), sp.Integer(ans + 1)],
        )
        return {
            "stem": (
                f"The length of the subnormal to $y = {a}x^{{2}} + {b}x$ at $x = {x0}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "The subnormal length is $|y_0 f'(x_0)|$.",
                "steps": [
                    {"stepNumber": 1, "title": "Point and slope",
                     "bodyLatex": f"$y_0 = {a * x0**2 + b * x0}$, $f'({x0}) = {2 * a * x0 + b}$."},
                    {"stepNumber": 2, "title": "Subnormal",
                     "bodyLatex": f"$|y_0 f'(x_0)| = {a * x0**2 + b * x0}\\cdot{2 * a * x0 + b} = {ans}$."},
                ],
                "verification_note": f"sympy: subnormal = (a x0^2+b x0)(2 a x0+b) = {ans}.",
            },
        }


class M07IncreasingIntervalCubic(BaseGenerator):
    """Tier 2 — Left critical point of a cubic (start of the decreasing interval)."""
    unit_id = "M07"; subject_id = "MATH"; template = "increasing_interval_cubic"
    difficulty = "medium"; tags = ["application-of-derivative", "monotonicity", "cubic"]

    def make(self, rng: SeededRNG):
        # Choose (p, disc) so p^2 - 3q = disc is a positive perfect square.
        p, disc = rng.choice([(4, 4), (5, 4), (5, 16), (7, 4), (7, 16), (7, 25)])
        q = (p * p - disc) // 3
        r = rng.choice([1, 2])
        # f' = 3x^2+2px+q ; roots (-p +/- sqrt(p^2-3q))/3 ; left root is local max
        root = int(math.isqrt(disc))
        ans = sp.Rational(-p - root, 3)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Rational(-p + root, 3), sp.Rational(-p, 3), sp.Rational(p + root, 3), sp.Rational(-p - root, 2)],
        )
        return {
            "stem": (
                f"The function $f(x) = x^{{3}} + {p}x^{{2}} + {q}x + {r}$ is increasing on "
                f"$(-\\infty, x_1]$ for some $x_1$. The value of $x_1$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$f'(x) = 3x^2 + 2px + q$; its roots are $\\frac{-p \\pm \\sqrt{p^2-3q}}{3}$ and $f$ increases outside them.",
                "steps": [
                    {"stepNumber": 1, "title": "Critical points",
                     "bodyLatex": f"$f'(x) = 3x^2 + {2 * p}x + {q} = 0 \\Rightarrow x = \\dfrac{{-{p} \\pm {root}}}{{3}}$."},
                    {"stepNumber": 2, "title": "Left critical point",
                     "bodyLatex": f"$x = \\dfrac{{-{p} - {root}}}{{3}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: left critical point = (-p-sqrt(p^2-3q))/3 = {ans}.",
            },
        }


class M07LocalMaxMinValuesCubic(BaseGenerator):
    """Tier 2 — Local maximum value of a cubic."""
    unit_id = "M07"; subject_id = "MATH"; template = "local_max_min_values_cubic"
    difficulty = "hard"; tags = ["application-of-derivative", "maxima", "cubic"]

    def make(self, rng: SeededRNG):
        # Choose (p, disc) so p^2 - 3q = disc is a positive perfect square.
        p, disc = rng.choice([(4, 4), (5, 4), (5, 16), (7, 4), (7, 16), (7, 25)])
        q = (p * p - disc) // 3
        r = rng.choice([1, 2, 3])
        root = int(math.isqrt(disc))
        x1 = sp.Rational(-p - root, 3)
        x = sp.symbols("x")
        f = x**3 + p * x**2 + q * x + r
        ans = sp.simplify(f.subs(x, x1))
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(f.subs(x, sp.Rational(-p + root, 3))), sp.simplify(ans + 1), sp.simplify(ans - 1), sp.Integer(r)],
        )
        return {
            "stem": (
                f"The local maximum value of $f(x) = x^{{3}} + {p}x^{{2}} + {q}x + {r}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "The local maximum occurs at the left critical point $x_1 = \\frac{-p - \\sqrt{p^2-3q}}{3}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Critical point",
                     "bodyLatex": f"$f'(x) = 3x^2 + {2 * p}x + {q} = 0 \\Rightarrow x_1 = \\dfrac{{-{p} - {root}}}{{3}} = {latex_expr(x1)}$."},
                    {"stepNumber": 2, "title": "Local maximum value",
                     "bodyLatex": f"$f(x_1) = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: f(x1) = {ans}.",
            },
        }


class M07GlobalMaxEndpoint(BaseGenerator):
    """Tier 2 — Global maximum of a downward parabola on an interval (at an endpoint)."""
    unit_id = "M07"; subject_id = "MATH"; template = "global_max_endpoint"
    difficulty = "medium"; tags = ["application-of-derivative", "maxima", "interval"]

    def make(self, rng: SeededRNG):
        a = rng.choice([-1, -2])
        b = rng.choice([2, 4])
        c = rng.choice([10, 15, 20])
        l = rng.choice([3, 4])
        # vertex x* = -b/(2a) ; ensure x* < l so f decreasing on [l, u], max = f(l)
        while sp.Rational(-b, 2 * a) >= l:
            b -= 2
        ans = sp.Integer(a * l * l + b * l + c)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Integer(a * l * l + b * l + c + 1), sp.Integer(c), sp.Integer(a * l * l + b * l + c - 1), sp.Integer(a * (l + 1) ** 2 + b * (l + 1) + c)],
        )
        return {
            "stem": (
                f"The maximum value of $f(x) = {a}x^{{2}}{_signed_coef(b, 'x')}{_signed_const(c)}$ "
                f"on the interval $[{l}, {l + 3}]$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "The vertex $x^* = -\\frac{b}{2a}$ lies left of the interval, so $f$ is decreasing on it and the maximum is at the left endpoint.",
                "steps": [
                    {"stepNumber": 1, "title": "Locate the vertex",
                     "bodyLatex": f"$x^* = -\\dfrac{{{b}}}{{2\\cdot{a}}} = {latex_expr(sp.Rational(-b, 2 * a))} < {l}$."},
                    {"stepNumber": 2, "title": "Maximum at endpoint",
                     "bodyLatex": f"$f({l}) = {a}\\cdot{l**2} + {b}\\cdot{l} + {c} = {ans}$."},
                ],
                "verification_note": f"sympy: max = f(l) = {ans}.",
            },
        }


class M07InflectionPointX(BaseGenerator):
    """Tier 2 — x-coordinate of the inflection point of a cubic."""
    unit_id = "M07"; subject_id = "MATH"; template = "inflection_point_x"
    difficulty = "easy"; tags = ["application-of-derivative", "inflection", "cubic"]

    def make(self, rng: SeededRNG):
        p = rng.choice([3, 6, 9])
        q = rng.choice([2, 3, 5])
        r = rng.choice([1, 4])
        # f'' = 6x + 2p = 0 ; x = -p/3
        ans = sp.Rational(-p, 3)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Rational(p, 3), sp.Rational(-p, 2), sp.Rational(-2 * p, 3), sp.Integer(0)],
        )
        return {
            "stem": (
                f"The $x$-coordinate of the point of inflection of "
                f"$f(x) = x^{{3}} + {p}x^{{2}} + {q}x + {r}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Inflection points satisfy $f''(x) = 0$ with a sign change; $f''(x) = 6x + 2p$.",
                "steps": [
                    {"stepNumber": 1, "title": "Second derivative",
                     "bodyLatex": f"$f''(x) = 6x + {2 * p}$."},
                    {"stepNumber": 2, "title": "Inflection point",
                     "bodyLatex": f"$6x + {2 * p} = 0 \\Rightarrow x = -\\dfrac{{p}}{{3}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: inflection x = -p/3 = {ans}.",
            },
        }


class M07OpenBoxMaxVolume(BaseGenerator):
    """Tier 2 — Maximum volume of an open box cut from a square sheet."""
    unit_id = "M07"; subject_id = "MATH"; template = "open_box_max_volume"
    difficulty = "medium"; tags = ["application-of-derivative", "optimisation", "volume"]

    def make(self, rng: SeededRNG):
        W = rng.choice([6, 9, 12, 15])
        # cut x from each corner of W x W sheet ; V = x (W-2x)^2 ; max at x=W/6 ; V=2W^3/27
        ans = sp.Rational(2 * W**3, 27)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Rational(W**3, 27), sp.Rational(4 * W**3, 27), sp.Rational(2 * W**3, 9), sp.Rational(W**3, 9)],
        )
        return {
            "stem": (
                f"Square corners are cut from a square sheet of side ${W}$ to form an open box. "
                f"The maximum volume of the box is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "With cut size $x$, $V = x(W-2x)^2$; $V' = 0$ gives $x = W/6$.",
                "steps": [
                    {"stepNumber": 1, "title": "Volume function",
                     "bodyLatex": f"$V = x({W} - 2x)^2$."},
                    {"stepNumber": 2, "title": "Maximise",
                     "bodyLatex": f"$V' = 0 \\Rightarrow x = \\dfrac{{W}}{{6}}$, $V_{{\\max}} = \\dfrac{{2W^3}}{{27}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: Vmax = 2 W^3/27 = {ans}.",
            },
        }


class M07FenceMaxArea(BaseGenerator):
    """Tier 2 — Maximum area enclosed by a fence against a wall (three sides)."""
    unit_id = "M07"; subject_id = "MATH"; template = "fence_max_area"
    difficulty = "easy"; tags = ["application-of-derivative", "optimisation", "area"]

    def make(self, rng: SeededRNG):
        F = rng.choice([8, 12, 16, 20])
        # fence F for three sides ; A = x(F-2x) ; max at x=F/4 ; A=F^2/8
        ans = sp.Rational(F**2, 8)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Rational(F**2, 4), sp.Rational(F**2, 16), sp.Rational(F**2, 2), sp.Rational(F, 2)],
        )
        return {
            "stem": (
                f"A fence of length ${F}$ m is used to enclose a rectangular area against a "
                f"straight wall (three sides fenced). The maximum area enclosed is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "If the two perpendicular sides have length $x$, the parallel side is $F - 2x$ and $A = x(F-2x)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Area function",
                     "bodyLatex": f"$A = x({F} - 2x) = {F}x - 2x^2$."},
                    {"stepNumber": 2, "title": "Maximise",
                     "bodyLatex": f"$A' = 0 \\Rightarrow x = \\dfrac{{F}}{{4}}$, $A_{{\\max}} = \\dfrac{{F^2}}{{8}} = {latex_expr(ans)}$ m$^2$."},
                ],
                "verification_note": f"sympy: Amax = F^2/8 = {ans}.",
            },
        }


class M07MinDistancePointCurve(BaseGenerator):
    """Tier 2 — Minimum distance from (0,k) to the parabola y=x^2."""
    unit_id = "M07"; subject_id = "MATH"; template = "min_distance_point_curve"
    difficulty = "hard"; tags = ["application-of-derivative", "optimisation", "distance"]

    def make(self, rng: SeededRNG):
        m = rng.choice([1, 2, 3, 4])
        # k = m^2 + 1/4 ; min distance = sqrt(k - 1/4) = m
        k_num = 4 * m * m + 1
        ans = sp.Integer(m)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Integer(m + 1), sp.Integer(m - 1) if m > 1 else sp.Integer(m + 2), sp.Rational(m, 2), sp.Integer(2 * m)],
        )
        return {
            "stem": (
                f"The minimum distance from the point $(0, \\dfrac{{{k_num}}}{{4}})$ to the "
                f"parabola $y = x^{{2}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Minimising $D^2 = x^2 + (x^2-k)^2$ gives $x^2 = k - \\frac{1}{2}$ and $D^2 = k - \\frac{1}{4}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Distance squared",
                     "bodyLatex": f"$D^2 = x^2 + (x^2 - \\dfrac{{{k_num}}}{{4}})^2$."},
                    {"stepNumber": 2, "title": "Minimise",
                     "bodyLatex": f"$\\dfrac{{dD^2}}{{dx}} = 0 \\Rightarrow x^2 = \\dfrac{{{k_num}}}{{4}} - \\dfrac{{1}}{{2}}$, $D^2 = \\dfrac{{{k_num}}}{{4}} - \\dfrac{{1}}{{4}} = {m**2}$, so $D = {m}$."},
                ],
                "verification_note": f"sympy: min distance = sqrt(k-1/4) = {ans}.",
            },
        }


class M07OpenCylinderMinSurface(BaseGenerator):
    """Tier 2 — Least surface area of an open-top cylinder of given volume."""
    unit_id = "M07"; subject_id = "MATH"; template = "open_cylinder_min_surface"
    difficulty = "medium"; tags = ["application-of-derivative", "optimisation", "cylinder"]

    def make(self, rng: SeededRNG):
        n = rng.choice([2, 3, 4, 5])
        # V = pi n^3 ; open S = pi r^2 + 2V/r ; min at r^3 = V/pi = n^3 ; S = 3 pi n^2
        ans = sp.simplify(3 * sp.pi * n**2)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(2 * sp.pi * n**2), sp.simplify(6 * sp.pi * n**2), sp.simplify(3 * sp.pi * n), sp.simplify(3 * n**2)],
        )
        return {
            "stem": (
                f"An open-top cylinder has volume $V = \\pi n^{{3}}$ with $n = {n}$. Its least "
                f"surface area (base plus curved surface) is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "With $V = \\pi r^2 h$, $S = \\pi r^2 + \\frac{2V}{r}$; $S' = 0$ gives $r^3 = \\frac{V}{\\pi}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Eliminate h",
                     "bodyLatex": f"$S = \\pi r^2 + \\dfrac{{2V}}{{r}}$."},
                    {"stepNumber": 2, "title": "Minimise",
                     "bodyLatex": f"$S' = 2\\pi r - \\dfrac{{2V}}{{r^2}} = 0 \\Rightarrow r^3 = \\dfrac{{V}}{{\\pi}} = {n**3}$, $S_{{\\min}} = 3\\pi n^2 = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: Smin = 3 pi n^2 = {ans}.",
            },
        }


class M07NormalLineYIntercept(BaseGenerator):
    """Tier 2 — y-intercept of the normal to y=ax^2+bx at x0."""
    unit_id = "M07"; subject_id = "MATH"; template = "normal_line_y_intercept"
    difficulty = "medium"; tags = ["application-of-derivative", "normal", "intercept"]

    def make(self, rng: SeededRNG):
        a = rng.choice([1, 2])
        b = rng.choice([1, 2])
        x0 = rng.choice([1, 2])
        # y_int = y0 + x0/f'(x0) = (a x0^2 + b x0) + x0/(2 a x0 + b)
        ans = sp.simplify(a * x0**2 + b * x0 + sp.Rational(x0, 2 * a * x0 + b))
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Integer(a * x0**2 + b * x0), sp.simplify(a * x0**2 + b * x0 + sp.Rational(x0, a * x0 + b)), sp.simplify(ans + 1), sp.simplify(ans - 1)],
        )
        return {
            "stem": (
                f"The normal to $y = {a}x^{{2}} + {b}x$ at $x = {x0}$ meets the $y$-axis at $y$ equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "The normal is $y - y_0 = -\\frac{1}{f'(x_0)}(x - x_0)$; at $x = 0$, $y = y_0 + \\frac{x_0}{f'(x_0)}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Point and slope",
                     "bodyLatex": f"$y_0 = {a * x0**2 + b * x0}$, $f'({x0}) = {2 * a * x0 + b}$."},
                    {"stepNumber": 2, "title": "y-intercept",
                     "bodyLatex": f"$y = {a * x0**2 + b * x0} + \\dfrac{{{x0}}}{{{2 * a * x0 + b}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: y_int = y0 + x0/f'(x0) = {ans}.",
            },
        }


class M07TangentLineYIntercept(BaseGenerator):
    """Tier 2 — y-intercept of the tangent to y=ax^2+bx at x0 (equals -a x0^2)."""
    unit_id = "M07"; subject_id = "MATH"; template = "tangent_line_y_intercept"
    difficulty = "easy"; tags = ["application-of-derivative", "tangent", "intercept"]

    def make(self, rng: SeededRNG):
        a = rng.choice([1, 2, 3])
        b = rng.choice([1, 2, 3])
        x0 = rng.choice([1, 2, 3])
        # y_int = y0 - f'(x0) x0 = (a x0^2 + b x0) - (2 a x0 + b) x0 = -a x0^2
        ans = sp.Integer(-a * x0**2)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Integer(a * x0**2), sp.Integer(-a * x0), sp.Integer(a * x0**2 + b * x0), sp.Integer(ans + 1)],
        )
        return {
            "stem": (
                f"The tangent to $y = {a}x^{{2}} + {b}x$ at $x = {x0}$ meets the $y$-axis at $y$ equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "The tangent is $y - y_0 = f'(x_0)(x - x_0)$; at $x = 0$, $y = y_0 - x_0 f'(x_0) = -a x_0^2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Point and slope",
                     "bodyLatex": f"$y_0 = {a * x0**2 + b * x0}$, $f'({x0}) = {2 * a * x0 + b}$."},
                    {"stepNumber": 2, "title": "y-intercept",
                     "bodyLatex": f"$y = {a * x0**2 + b * x0} - {x0}\\cdot{2 * a * x0 + b} = {ans}$."},
                ],
                "verification_note": f"sympy: y_int = -a x0^2 = {ans}.",
            },
        }


class M07CubicExtremaCount(BaseGenerator):
    """Tier 2 — Number of local extrema of a cubic (0 or 2)."""
    unit_id = "M07"; subject_id = "MATH"; template = "cubic_extrema_count"
    difficulty = "medium"; tags = ["application-of-derivative", "extrema", "cubic"]

    def make(self, rng: SeededRNG):
        p = rng.choice([2, 4, 5])
        # choose q so that p^2-3q has a definite sign
        if rng.choice([True, False]):
            q = (p * p + 3) // 3 + 1  # p^2 < 3q -> no extrema
            count = 0
        else:
            q = max(1, (p * p - 4) // 3)  # p^2 > 3q -> two extrema
            count = 2
        r = rng.choice([1, 2])
        ans = sp.Integer(count)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Integer(1), sp.Integer(3), sp.Integer(4), sp.Integer(2 if count == 0 else 0)],
        )
        return {
            "stem": (
                f"The number of local extrema of $f(x) = x^{{3}} + {p}x^{{2}} + {q}x + {r}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Local extrema are the real roots of $f'(x) = 3x^2 + 2px + q$, governed by the discriminant $4p^2 - 12q = 4(p^2 - 3q)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Discriminant",
                     "bodyLatex": f"$\\Delta = 4({p**2} - 3\\cdot{q}) = {4 * (p * p - 3 * q)}$."},
                    {"stepNumber": 2, "title": "Count",
                     "bodyLatex": f"$\\Delta {'< 0' if count == 0 else '> 0'}$, so $f'$ has {'no' if count == 0 else 'two'} real roots and $f$ has {count} local extrema."},
                ],
                "verification_note": f"sympy: extrema count = {ans} (p^2-3q = {p*p-3*q}).",
            },
        }
