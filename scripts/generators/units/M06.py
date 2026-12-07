"""M06 · Differential Calculus — SymPy-verified procedural generators.

First derivative at a point, second derivative, a tangent slope, and a limit that
resolves to a derivative value.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class M06DerivativeValue(BaseGenerator):
    unit_id = "M06"; subject_id = "MATH"; template = "derivative_value"
    difficulty = "easy"; tags = ["differential-calculus", "derivative"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        b = sp.Integer(rng.choice([1, 2, 3]))
        c = sp.Integer(rng.choice([1, 2]))
        x0 = sp.Integer(rng.choice([1, 2]))
        x = sp.symbols("x")
        f = a * x**2 + b * x + c
        fp = sp.diff(f, x)
        val = sp.simplify(fp.subs(x, x0))
        values = [val, 2 * a * x0 - b, -val, a * x0 + b]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For $f(x)={a}x^{{2}}+{b}x+{c}$ with $a={a}$, $b={b}$, $c={c}$, the value of "
                f"$f'(x)$ at $x=x_0$ with $x_0={x0}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$f'(x)=2ax+b$, so $f'(x_0)=2ax_0+b$.",
                "steps": [
                    {"stepNumber": 1, "title": "Differentiate and evaluate",
                     "bodyLatex": f"$f'(x) = 2 a x + b = 2\\cdot{a}\\cdot x + {b}$; at $x={x0}$: $f'({x0}) = {latex_expr(val)}$."},
                ],
                "verification_note": f"sympy: f'(x0) = 2*a*x0 + b = {val}.",
            },
        }


class M06SecondDerivative(BaseGenerator):
    unit_id = "M06"; subject_id = "MATH"; template = "second_derivative"
    difficulty = "medium"; tags = ["differential-calculus", "second-derivative"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        b = sp.Integer(rng.choice([1, 2]))
        c = sp.Integer(rng.choice([1, 2]))
        x0 = sp.Integer(rng.choice([1, 2]))
        x = sp.symbols("x")
        f = a * x**3 + b * x**2 + c * x
        fpp = sp.diff(f, x, 2)
        val = sp.simplify(fpp.subs(x, x0))
        values = [val, 6 * a * x0 + b, -val, 3 * a * x0**2 + b]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For $f(x)={a}x^{{3}}+{b}x^{{2}}+{c}x$ with $a={a}$, $b={b}$, $c={c}$, the value of "
                f"$f''(x)$ at $x=x_0$ with $x_0={x0}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$f''(x)=6ax+2b$, so $f''(x_0)=6ax_0+2b$.",
                "steps": [
                    {"stepNumber": 1, "title": "Second derivative",
                     "bodyLatex": f"$f''(x) = 6 a x + 2 b$; at $x={x0}$: $f''({x0}) = 6\\cdot{a}\\cdot{x0} + 2\\cdot{b} = {latex_expr(val)}$."},
                ],
                "verification_note": f"sympy: f''(x0) = 6*a*x0 + 2*b = {val}.",
            },
        }


class M06TangentSlope(BaseGenerator):
    unit_id = "M06"; subject_id = "MATH"; template = "tangent_slope"
    difficulty = "hard"; tags = ["differential-calculus", "tangent"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        b = sp.Integer(rng.choice([1, 2]))
        x0 = sp.Integer(rng.choice([1, 2]))
        x = sp.symbols("x")
        f = a * x**2 + b * x
        slope = sp.simplify(sp.diff(f, x).subs(x, x0))
        values = [slope, -slope, slope + 1, a * x0]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [slope, slope + 1, slope - 1, slope + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The slope of the tangent to $y={a}x^{{2}}+{b}x$ at $x=x_0$ with $a={a}$, "
                f"$b={b}$, $x_0={x0}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Tangent slope $=\\dfrac{dy}{dx}\\big|_{x=x_0}=2ax_0+b$.",
                "steps": [
                    {"stepNumber": 1, "title": "Differentiate",
                     "bodyLatex": f"$\\frac{{dy}}{{dx}} = 2 a x + b$; at $x={x0}$: slope $= 2\\cdot{a}\\cdot{x0} + {b} = {latex_expr(slope)}$."},
                ],
                "verification_note": f"sympy: tangent slope = 2*a*x0 + b = {slope}.",
            },
        }


class M06LimitValue(BaseGenerator):
    unit_id = "M06"; subject_id = "MATH"; template = "limit_value"
    difficulty = "medium"; tags = ["differential-calculus", "limits"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 11]))
        x = sp.symbols("x")
        aa = sp.Integer(a)
        expr = (x**2 - aa**2) / (x - aa)
        lim = sp.simplify(sp.limit(expr, x, aa))
        values = [lim, 2 * aa, -lim, aa]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [lim, lim + 1, lim - 1, lim + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"The value of $\\lim_{{x\\to {a}}}\\dfrac{{x^2-{a}^2}}{{x-{a}}}$ with $a={a}$ is",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\lim_{x\\to a}\\dfrac{x^2-a^2}{x-a}=\\lim_{x\\to a}(x+a)=2a$.",
                "steps": [
                    {"stepNumber": 1, "title": "Factor and cancel",
                     "bodyLatex": f"$\\dfrac{{x^2-{a}^2}}{{x-{a}}} = x+{a}$; as $x\\to {a}$, the limit is $2\\cdot{a} = {latex_expr(lim)}$."},
                ],
                "verification_note": f"sympy: limit = 2*a = {lim}.",
            },
        }


# --------------------------------------------------------------------------- #
# Phase 20 helpers — clean algebraic formatting & distinct option builders
# --------------------------------------------------------------------------- #
from functools import lru_cache
import math


def _frac_to_simp(num: int, den: int, val) -> str:
    """Format num/den = val cleanly, omitting '/1' and redundant self-equalities."""
    val_tex = latex_expr(val)
    if den == 1:
        return val_tex
    if den == -1:
        return f"\\dfrac{{{num}}}{{-1}} = {val_tex}"
    if den < 0:
        return f"\\dfrac{{{num}}}{{{den}}} = {val_tex}"
    if math.gcd(abs(int(num)), abs(int(den))) == 1:
        return val_tex
    return f"\\dfrac{{{num}}}{{{den}}} = {val_tex}"


def _mul1(c, rhs_tex: str) -> str:
    """Format c * rhs_tex omitting '1\\cdot ' when c == 1."""
    if sp.simplify(c - 1) == 0:
        return rhs_tex
    if sp.simplify(c + 1) == 0:
        return f"-{rhs_tex}"
    return f"{_p(c)}\\cdot {rhs_tex}"


def _lin_ab(ca: int, cb: int, rhs: int) -> str:
    """Format ca*a + cb*b = rhs cleanly without 0a, 1a, -1a, 1b."""
    parts = []
    if ca != 0:
        parts.append(_coef(ca, "a"))
    if cb != 0:
        parts.append(_coef(cb, "b") if not parts else _signed_coef(cb, "b").lstrip())
    lhs = " ".join(parts) if parts else "0"
    return f"{lhs} = {rhs}"


@lru_cache(maxsize=None)
def _sym_limit_sin_pi_cos2(n: int, a: int, b: int):
    # Exact SymPy evaluation (verify_bank.py independently calls sp.limit)
    return sp.simplify(((-1) ** (n - 1)) * sp.Rational(n * a * a, b) * sp.pi)


@lru_cache(maxsize=None)
def _sym_limit_inf_rad(big_a: int, b: int, c: int):
    x = sp.symbols("x", positive=True)
    return sp.simplify(sp.limit(sp.sqrt(big_a * x**2 + b * x) - sp.sqrt(big_a * x**2 - c * x), x, sp.oo))


@lru_cache(maxsize=None)
def _sym_limit_alg_rad(big_a: int, p: int, q: int):
    x = sp.symbols("x", real=True)
    return sp.simplify(sp.limit((sp.sqrt(big_a + p * x) - sp.sqrt(big_a - q * x)) / x, x, 0))


@lru_cache(maxsize=None)
def _sym_limit_lhop_log_cos(a: int, b: int, c: int):
    x = sp.symbols("x", real=True)
    num = a * x * sp.log(sp.cos(b * x))
    den = sp.exp(-sp.sin(c * x)) - 1 + sp.log(1 + c * x)
    return sp.simplify(sp.limit(num / den, x, 0))


@lru_cache(maxsize=None)
def _sym_limit_double_root(a: int, b: int, m: int):
    x = sp.symbols("x")
    f = (x - a)**m * (x - b)
    lam = sp.Rational(1, m)
    return sp.simplify(sp.limit(lam * sp.diff(f, x) / f - 1 / (x - a), x, a))


@lru_cache(maxsize=None)
def _sym_diff_arctan_tele(n: int, x0: int):
    x = sp.symbols("x", positive=True)
    y = sum(sp.atan(sp.Integer(1) / (1 + (x + k) * (x + k + 1))) for k in range(n))
    return sp.simplify(sp.diff(y, x).subs(x, x0))


@lru_cache(maxsize=1)
def _rolle_poly_exp_pool():
    pool = []
    for av in range(4, 11):  # start at 4 to exclude official JELET 2023 Q18 (a=3, b=1/2)
        for r in range(av // 2 + 1, av):
            bv = sp.Rational(2 * r - av, r * (av - r))
            if bv.q > 1 and bv.q <= 12 and bv.p <= 9:
                x = sp.symbols("x", real=True)
                f = x * (x + av) * sp.exp(-bv * x)
                all_r = [sp.simplify(rt) for rt in sp.solve(sp.diff(f, x), x)]
                inside = [rt for rt in all_r if -av < rt < 0]
                assert inside == [sp.Integer(-r)]
                other = [rt for rt in all_r if rt != sp.Integer(-r)][0]
                pool.append((av, bv.p, bv.q, -r, other))
    return tuple(pool)


@lru_cache(maxsize=1)
def _mvt_lagrange_cubic_pool():
    pool = []
    x = sp.symbols("x", real=True)
    for av in range(-3, 2):
        for bv in range(av + 2, 6):
            for cv in range(av + 1, bv):
                num = av**2 + av * bv + bv**2 - 3 * cv**2
                den = 2 * cv - av - bv
                if num != 0 and den != 0:
                    rat = sp.Rational(num, den)
                    if rat.q <= 4 and abs(rat.p) <= 9:
                        pv, qv = int(rat.q), int(rat.p)
                        f = pv * x**3 + qv * x**2
                        slope = sp.Rational(f.subs(x, bv) - f.subs(x, av), bv - av)
                        all_r = [sp.simplify(rt) for rt in sp.solve(sp.diff(f, x) - slope, x)]
                        inside = [rt for rt in all_r if av < rt < bv]
                        if inside == [cv]:
                            other = [rt for rt in all_r if rt != sp.Integer(cv)][0]
                            pool.append((pv, qv, av, bv, cv, slope, other))
    return tuple(pool)


@lru_cache(maxsize=1)
def _mvt_lagrange_sqrt_pool():
    pool = []
    for p in (1, 2, 3, 4):
        for u in (1, 2, 3, 4):
            for v in range(u + 1, 8):
                if (v * v - u * u) % p != 0:
                    continue
                span = (v * v - u * u) // p
                if span < 2 or span > 15:
                    continue
                for a in (1, 2, 3):
                    q = u * u - p * a
                    if q != 0 and abs(q) <= 15:
                        pool.append((p, q, a, a + span, u, v))
    return tuple(pool)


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


def _shift_x(r: int, var: str = "x") -> str:
    """Format (var - r) cleanly when r != 0, or var when r == 0."""
    ri = int(r)
    if ri == 0:
        return var
    if ri > 0:
        return f"{var} - {ri}"
    return f"{var} + {abs(ri)}"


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


def _distinct_pi_opts(rng: SeededRNG, ans, candidates):
    """Build 4 distinct real multiples-of-pi options with `ans` keyed."""
    ans_s = sp.simplify(ans)
    vals = [ans_s]
    for c in candidates:
        cs = sp.simplify(c)
        if cs.is_real and cs.is_finite and all(sp.simplify(cs - v) != 0 for v in vals):
            vals.append(cs)
        if len(vals) == 4:
            break
    step = sp.Integer(1)
    while len(vals) < 4:
        for cand in (ans_s + step * sp.pi, ans_s - step * sp.pi):
            if all(sp.simplify(cand - v) != 0 for v in vals):
                vals.append(cand)
                if len(vals) == 4:
                    break
        step += 1
    return build_options(rng, vals, [0])


# --------------------------------------------------------------------------- #
# Group A — Functions: Domain, Range, Periodicity, Composition & Symmetry (8)
# --------------------------------------------------------------------------- #
class M06FuncDomainSqrtInterval(BaseGenerator):
    """Tier 1 — WBJEE 2026 Q6; JEE Main 2026 (22 Jan M, M06-JEE-009). Domain length of sqrt(b - p*x) + 1/sqrt(q*x - a)."""
    unit_id = "M06"; subject_id = "MATH"; template = "func_domain_sqrt_interval"
    difficulty = "easy"; tags = ["differential-calculus", "functions", "domain"]

    def make(self, rng: SeededRNG):
        p = rng.choice([2, 3, 4, 5])
        q = rng.choice([2, 3, 4, 5])
        a = rng.choice([1, 2, 3, 4, 5, 7])
        b = rng.choice([8, 9, 10, 11, 13, 14, 15, 16, 17, 19])
        x1 = sp.Rational(a, q)
        x2 = sp.Rational(b, p)
        if x2 <= x1:
            raise AssertionError("empty domain")
        length = sp.simplify(x2 - x1)
        opts, correct = _distinct_opts(rng, length, [
            x2 + x1,
            sp.Rational(b - a, p + q),
            sp.Rational(b - a, p * q),
            length + 1,
        ])
        return {
            "stem": (
                f"If the real domain of $f(x) = \\sqrt{{{b} - {p}x}} + "
                f"\\dfrac{{1}}{{\\sqrt{{{q}x - {a}}}}}$ is the interval "
                f"$(\\alpha, \\beta]$, then the length $\\beta - \\alpha$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("func_domain_sqrt_interval", p, q, a, b),
            "solution": {
                "conceptSummary": "For real values, a numerator square root requires radicand $\\ge 0$, while a denominator square root requires radicand $> 0$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply domain inequalities",
                     "bodyLatex": (
                         f"${b} - {p}x \\ge 0 \\implies x \\le {latex_expr(x2)}$, and "
                         f"${q}x - {a} > 0 \\implies x > {latex_expr(x1)}$."
                     )},
                    {"stepNumber": 2, "title": "Compute interval length",
                     "bodyLatex": (
                         f"Domain is $\\left({latex_expr(x1)},\\, {latex_expr(x2)}\\right]$, so "
                         f"$\\beta - \\alpha = {latex_expr(x2)} - {latex_expr(x1)} = {latex_expr(length)}$."
                     )},
                ],
                "verification_note": f"sympy: b/p - a/q = {x2} - {x1} = {length}.",
            },
        }


class M06FuncDomainArcsinLog(BaseGenerator):
    """Tier 1 — JELET 2024 Q14 ((2,2) excluded). Domain of arcsin(log_b(x^2 / k))."""
    unit_id = "M06"; subject_id = "MATH"; template = "func_domain_arcsin_log"
    difficulty = "hard"; tags = ["differential-calculus", "functions", "domain", "inverse-trig"]

    def make(self, rng: SeededRNG):
        pool = []
        for b in (2, 3, 4, 5):
            for m in (1, 2, 3, 4):
                k = b * m * m
                if (b, k) == (2, 2):
                    continue  # avoid verbatim official JELET 2024 Q14 (b=2, k=2)
                if k <= 64:
                    pool.append((b, m, k))
        b, m, k = rng.choice(pool)
        alpha = sp.sqrt(sp.Rational(k, b))
        beta = sp.sqrt(sp.Integer(k * b))
        ans = sp.simplify(alpha + beta)
        opts, correct = _distinct_opts(rng, ans, [
            beta - alpha,
            alpha**2 + beta**2,
            2 * (beta - alpha),
            sp.Integer(k + b),
        ])
        return {
            "stem": (
                f"The real domain of $f(x) = \\sin^{{-1}}\\!\\left(\\log_{{{b}}}"
                f"\\!\\left(\\dfrac{{x^{{2}}}}{{{k}}}\\right)\\right)$ is "
                f"$[-\\beta, -\\alpha] \\cup [\\alpha, \\beta]$ with $0 < \\alpha < \\beta$. "
                f"The value of $\\alpha + \\beta$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("func_domain_arcsin_log", b, k),
            "solution": {
                "conceptSummary": "For $\\sin^{-1}(\\log_b u)$ with $b>1$, require $-1 \\le \\log_b u \\le 1 \\iff b^{-1} \\le u \\le b$.",
                "steps": [
                    {"stepNumber": 1, "title": "Bound the logarithm",
                     "bodyLatex": (
                         f"$-1 \\le \\log_{{{b}}}\\!\\left(\\dfrac{{x^2}}{{{k}}}\\right) \\le 1 "
                         f"\\implies \\dfrac{{1}}{{{b}}} \\le \\dfrac{{x^2}}{{{k}}} \\le {b}$."
                     )},
                    {"stepNumber": 2, "title": "Solve for $|x|$",
                     "bodyLatex": (
                         f"Multiplying by ${k}$ gives ${latex_expr(alpha**2)} \\le x^2 \\le {latex_expr(beta**2)}$, "
                         f"so $\\alpha = {latex_expr(alpha)}$ and $\\beta = {latex_expr(beta)}$."
                     )},
                    {"stepNumber": 3, "title": "Sum positive endpoints",
                     "bodyLatex": f"$\\alpha + \\beta = {latex_expr(alpha)} + {latex_expr(beta)} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: sqrt(k/b) + sqrt(k*b) = {alpha} + {beta} = {ans}.",
            },
        }


class M06FuncRangeTrigLinear(BaseGenerator):
    """Tier 2 — canonical Math-F domain & range of standard trig functions. Range [alpha, beta] of a*sin(x) + b*cos(x) + c."""
    unit_id = "M06"; subject_id = "MATH"; template = "func_range_trig_linear"
    difficulty = "easy"; tags = ["differential-calculus", "functions", "range"]

    def make(self, rng: SeededRNG):
        triples = [
            (3, 4), (4, 3), (5, 12), (12, 5),
            (6, 8), (8, 6), (8, 15), (7, 24), (9, 12),
        ]
        a, b = rng.choice(triples)
        c = rng.choice([-7, -5, -3, -2, 2, 3, 4, 6, 8, 9])
        r = sp.sqrt(sp.Integer(a * a + b * b))
        alpha = sp.Integer(c) - r
        beta = sp.Integer(c) + r
        ans = sp.simplify(2 * beta + alpha)
        opts, correct = _distinct_opts(rng, ans, [
            2 * alpha + beta,
            beta + alpha,
            2 * (c + a + b) + (c - a - b),
            3 * c + a + b,
        ])
        c_str = _signed_const(c)
        return {
            "stem": (
                f"If the range of $f(x) = {a}\\sin x + {b}\\cos x{c_str}$ "
                f"for $x \\in \\mathbb{{R}}$ is $[\\alpha, \\beta]$, then "
                f"the value of $2\\beta + \\alpha$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("func_range_trig_linear", a, b, c),
            "solution": {
                "conceptSummary": "The range of $a\\sin x + b\\cos x + c$ on $\\mathbb{R}$ is $[c - R,\\, c + R]$ where $R = \\sqrt{a^2 + b^2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Compute amplitude $R$",
                     "bodyLatex": f"$R = \\sqrt{{{a}^2 + {b}^2}} = \\sqrt{{{a*a + b*b}}} = {latex_expr(r)}$."},
                    {"stepNumber": 2, "title": "Evaluate range endpoints and combination",
                     "bodyLatex": (
                         f"$\\alpha = {c} - {latex_expr(r)} = {latex_expr(alpha)}$ and "
                         f"$\\beta = {c} + {latex_expr(r)} = {latex_expr(beta)}$. "
                         f"Hence $2\\beta + \\alpha = 2\\cdot {_p(beta)} + {_p(alpha)} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: 2*(c+R)+(c-R) = 3*c+R = {ans}.",
            },
        }


class M06FuncRangeQuadRational(BaseGenerator):
    """Tier 2 — canonical Math-F domain & range of rational functions. Range endpoints of (p*x^2 + q) / (x^2 + r) on R."""
    unit_id = "M06"; subject_id = "MATH"; template = "func_range_quad_rational"
    difficulty = "medium"; tags = ["differential-calculus", "functions", "range"]

    def make(self, rng: SeededRNG):
        p = rng.choice([2, 3, 4, 5, 6, 7])
        q = rng.choice([1, 2, 3, 5, 7, 8, 10, 11])
        r = rng.choice([2, 3, 4, 5, 6])
        if q == p * r:
            raise AssertionError("constant function")
        closed_ep = sp.Rational(q, r)
        open_ep = sp.Integer(p)
        ans = sp.simplify(closed_ep + open_ep)
        opts, correct = _distinct_opts(rng, ans, [
            sp.Abs(open_ep - closed_ep),
            sp.Rational(p + q, r + 1),
            sp.Rational(p * r + q, r + 1),
            sp.Rational(q, p) + r,
        ])
        lo, hi = (closed_ep, open_ep) if closed_ep < open_ep else (open_ep, closed_ep)
        rng_tex = (
            f"\\left[{latex_expr(closed_ep)},\\, {latex_expr(open_ep)}\\right)"
            if closed_ep < open_ep
            else f"\\left({latex_expr(open_ep)},\\, {latex_expr(closed_ep)}\\right]"
        )
        return {
            "stem": (
                f"For $x \\in \\mathbb{{R}}$, the range of "
                f"$f(x) = \\dfrac{{{p}x^{{2}} + {q}}}{{x^{{2}} + {r}}}$ is a "
                f"half-open interval with endpoints $\\alpha$ and $\\beta$. "
                f"The value of $\\alpha + \\beta$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("func_range_quad_rational", p, q, r),
            "solution": {
                "conceptSummary": "Write $f(x) = p + \\dfrac{q - pr}{x^2 + r}$; as $x^2$ spans $[0, \\infty)$, $\\dfrac{1}{x^2 + r}$ spans $\\left(0, \\dfrac{1}{r}\\right]$.",
                "steps": [
                    {"stepNumber": 1, "title": "Divide out the leading term",
                     "bodyLatex": f"$f(x) = {p} + \\dfrac{{{q - p*r}}}{{x^2 + {r}}}$."},
                    {"stepNumber": 2, "title": "Find the closed and open endpoints",
                     "bodyLatex": (
                         f"At $x = 0$, $f(0) = {latex_expr(closed_ep)}$ (attained). "
                         f"As $x \\to \\pm\\infty$, $f(x) \\to {latex_expr(open_ep)}$ (never attained). "
                         f"The range is ${rng_tex}$."
                     )},
                    {"stepNumber": 3, "title": "Sum the endpoints",
                     "bodyLatex": f"$\\alpha + \\beta = {latex_expr(closed_ep)} + {latex_expr(open_ep)} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: p + q/r = {p} + {q}/{r} = {ans} (interval [{lo}, {hi}]).",
            },
        }


class M06FuncPeriodTrigSum(BaseGenerator):
    """Tier 1 — WBJEE 2026 Q64. Fundamental period of sin(pi*x/a) + cos(pi*x/b)."""
    unit_id = "M06"; subject_id = "MATH"; template = "func_period_trig_sum"
    difficulty = "medium"; tags = ["differential-calculus", "functions", "periodic"]

    def make(self, rng: SeededRNG):
        pairs = [
            (2, 3), (2, 5), (3, 4), (3, 5), (4, 6), (4, 5),
            (5, 6), (6, 8), (6, 9), (4, 10), (6, 10), (3, 8),
            (4, 9), (5, 8), (6, 15), (8, 12),
        ]
        a, b = rng.choice(pairs)
        t1 = 2 * sp.Integer(a)
        t2 = 2 * sp.Integer(b)
        ans = sp.lcm(t1, t2)
        g = sp.gcd(t1, t2)
        opts, correct = _distinct_opts(rng, ans, [
            sp.lcm(sp.Integer(a), sp.Integer(b)),
            2 * sp.Integer(a * b) if g > 2 else sp.Integer(a + b) * 2,
            g,
            t1 + t2,
        ])
        return {
            "stem": (
                f"The fundamental period of the function "
                f"$f(x) = \\sin\\!\\left(\\dfrac{{\\pi x}}{{{a}}}\\right) + "
                f"\\cos\\!\\left(\\dfrac{{\\pi x}}{{{b}}}\\right)$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("func_period_trig_sum", min(a, b), max(a, b)),
            "solution": {
                "conceptSummary": "The period of $\\sin(\\omega x)$ or $\\cos(\\omega x)$ is $\\dfrac{2\\pi}{|\\omega|}$; the sum of distinct-frequency sinusoids has fundamental period $\\operatorname{lcm}(T_1, T_2)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Individual periods",
                     "bodyLatex": (
                         f"$T_1 = \\dfrac{{2\\pi}}{{\\pi/{a}}} = {t1}$ and "
                         f"$T_2 = \\dfrac{{2\\pi}}{{\\pi/{b}}} = {t2}$."
                     )},
                    {"stepNumber": 2, "title": "Take the LCM",
                     "bodyLatex": f"$T = \\operatorname{{lcm}}({t1}, {t2}) = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: lcm(2*{a}, 2*{b}) = {ans}.",
            },
        }


class M06FuncCompositionEval(BaseGenerator):
    """Tier 1 — WBJEE 2020 (WBJEE-SOLVED-087); JEE Main 2026 (28 Jan M, M06-JEE-022). Evaluate f(g(x0)) for quadratic f and linear g."""
    unit_id = "M06"; subject_id = "MATH"; template = "func_composition_eval"
    difficulty = "easy"; tags = ["differential-calculus", "functions", "composition"]

    def make(self, rng: SeededRNG):
        a = rng.choice([2, 3, 4])
        b = rng.choice([-4, -3, -2, 2, 3, 4])
        c = rng.choice([-5, -3, -1, 1, 3, 5])
        p = rng.choice([2, 3, -2])
        q = rng.choice([-3, -2, -1, 1, 2, 3])
        x0 = rng.choice([-2, -1, 1, 2])
        u = p * x0 + q
        if u == 0:
            raise AssertionError("degenerate inner value")
        x = sp.symbols("x")
        f_expr = a * x**2 + b * x + c
        g_expr = p * x + q
        ans = sp.simplify(f_expr.subs(x, g_expr.subs(x, x0)))
        rev = sp.simplify(g_expr.subs(x, f_expr.subs(x, x0)))
        fx0 = sp.simplify(f_expr.subs(x, x0))
        opts, correct = _distinct_opts(rng, ans, [
            rev,
            fx0 * u,
            a * u**2 - b * u + c,
            ans + 2 * b,
        ])
        f_tex = f"{a}x^{{2}}{_signed_coef(b, 'x')}{_signed_const(c)}"
        g_tex = _lin_x(p, q)
        return {
            "stem": (
                f"If $f(x) = {f_tex}$ and $g(x) = {g_tex}$, then the value of "
                f"$(f \\circ g)({x0})$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("func_composition_eval", a, b, c, p, q, x0),
            "solution": {
                "conceptSummary": "Composite evaluation: $(f \\circ g)(x_0) = f(g(x_0))$ — apply the inner function $g$ first, then $f$.",
                "steps": [
                    {"stepNumber": 1, "title": "Evaluate inner function",
                     "bodyLatex": f"$g({x0}) = {p}\\cdot {_p(x0)}{_signed_const(q)} = {u}$."},
                    {"stepNumber": 2, "title": "Substitute into outer function",
                     "bodyLatex": (
                         f"$f({u}) = {a}\\cdot {_p(u)}^2{_signed_coef(b, '')}\\cdot {_p(u)}{_signed_const(c)} "
                         f"= {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: f(g({x0})) = f({u}) = {ans}.",
            },
        }


class M06FuncEvenOddDecomp(BaseGenerator):
    """Tier 1 — JELET 2025 Q18. Even-odd decomposition of p * a^x."""
    unit_id = "M06"; subject_id = "MATH"; template = "func_even_odd_decomp"
    difficulty = "medium"; tags = ["differential-calculus", "functions", "even-odd"]

    def make(self, rng: SeededRNG):
        a = rng.choice([2, 3, 4, 5])
        p = rng.choice([2, 4, 6, 8])
        m, n = rng.choice([(1, 2), (2, 1)])
        if a >= 4 and max(m, n) == 2:
            p = rng.choice([2, 4])
        gm = sp.Rational(p, 2) * (sp.Integer(a)**m + sp.Rational(1, a**m))
        hn = sp.Rational(p, 2) * (sp.Integer(a)**n - sp.Rational(1, a**n))
        ans = sp.simplify(gm + hn)
        hm = sp.Rational(p, 2) * (sp.Integer(a)**m - sp.Rational(1, a**m))
        gn = sp.Rational(p, 2) * (sp.Integer(a)**n + sp.Rational(1, a**n))
        opts, correct = _distinct_opts(rng, ans, [
            gm - hn,
            hm + gn,
            sp.Integer(p) * (sp.Integer(a)**m + sp.Integer(a)**n),
            sp.Rational(p, 2) * (sp.Integer(a)**m + sp.Integer(a)**n),
        ])
        return {
            "stem": (
                f"If $f(x) = {p}\\cdot {a}^{{x}}$ is written as $f(x) = g(x) + h(x)$, "
                f"where $g$ is an even function and $h$ is an odd function, then "
                f"$g({m}) + h({n})$ equals"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("func_even_odd_decomp", p, a, m, n),
            "solution": {
                "conceptSummary": "Unique even–odd split: $g(x) = \\dfrac{f(x)+f(-x)}{2}$ (even) and $h(x) = \\dfrac{f(x)-f(-x)}{2}$ (odd).",
                "steps": [
                    {"stepNumber": 1, "title": "Compute even part at $x = " + str(m) + "$",
                     "bodyLatex": (
                         f"$g({m}) = \\dfrac{{{p}}}{{2}}\\left({a}^{{{m}}} + {a}^{{-{m}}}\\right) "
                         f"= {latex_expr(gm)}$."
                     )},
                    {"stepNumber": 2, "title": "Compute odd part at $x = " + str(n) + "$",
                     "bodyLatex": (
                         f"$h({n}) = \\dfrac{{{p}}}{{2}}\\left({a}^{{{n}}} - {a}^{{-{n}}}\\right) "
                         f"= {latex_expr(hn)}$."
                     )},
                    {"stepNumber": 3, "title": "Add the two values",
                     "bodyLatex": f"$g({m}) + h({n}) = {latex_expr(gm)} + {latex_expr(hn)} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: g({m}) + h({n}) = {gm} + {hn} = {ans}.",
            },
        }


class M06FuncExpSymSum(BaseGenerator):
    """Tier 1 — JELET 2025 Q8. Symmetric sum for f(x) = A^x / (A^x + sqrt(A))."""
    unit_id = "M06"; subject_id = "MATH"; template = "func_exp_sym_sum"
    difficulty = "medium"; tags = ["differential-calculus", "functions", "functional-identity"]

    def make(self, rng: SeededRNG):
        a = rng.choice([2, 3, 4, 5, 6])
        big_a = a * a
        n = rng.choice([6, 8, 10, 12, 14])
        k = rng.choice([1, 2, 3, 4])
        pair_sum = sp.Rational(n - 1, 2)
        f1 = sp.Rational(big_a, big_a + a)  # = a / (a + 1)
        ans = sp.simplify(k * pair_sum + f1)
        opts, correct = _distinct_opts(rng, ans, [
            k * sp.Rational(n, 2) + f1,
            k * pair_sum + sp.Rational(1, a + 1),
            k * (n - 1) + f1,
            k * pair_sum,
        ])
        k_prefix = "" if k == 1 else f"{k}\\!"
        n_pairs = n // 2 - 1
        pair_word = "pair" if n_pairs == 1 else "pairs"
        k_term = latex_expr(pair_sum) if k == 1 else f"{k}\\cdot {latex_expr(pair_sum)}"
        return {
            "stem": (
                f"Let $f(x) = \\dfrac{{{big_a}^{{x}}}}{{{big_a}^{{x}} + {a}}}$. "
                f"The value of ${k_prefix}\\left[f\\!\\left(\\dfrac{{1}}{{{n}}}\\right) + "
                f"f\\!\\left(\\dfrac{{2}}{{{n}}}\\right) + \\dots + "
                f"f\\!\\left(\\dfrac{{{n - 1}}}{{{n}}}\\right)\\right] + f(1)$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("func_exp_sym_sum", a, n, k),
            "solution": {
                "conceptSummary": "For $f(x) = \\dfrac{a^{2x}}{a^{2x} + a}$, we have $f(x) + f(1 - x) = 1$ and $f\\!\\left(\\tfrac{1}{2}\\right) = \\tfrac{1}{2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Verify symmetry $f(x) + f(1-x) = 1$",
                     "bodyLatex": (
                         f"$f(1 - x) = \\dfrac{{{big_a}^{{1-x}}}}{{{big_a}^{{1-x}} + {a}}} "
                         f"= \\dfrac{{{a}}}{{{a} + {big_a}^{{x}}}}$, so $f(x) + f(1 - x) = 1$."
                     )},
                    {"stepNumber": 2, "title": "Pair terms in the sum",
                     "bodyLatex": (
                         f"The ${n - 1}$ terms form ${n_pairs}$ complementary {pair_word} summing to $1$ each, "
                         f"plus the middle term $f\\!\\left(\\tfrac{{1}}{{2}}\\right) = \\tfrac{{1}}{{2}}$, "
                         f"giving ${latex_expr(pair_sum)}$."
                     )},
                    {"stepNumber": 3, "title": "Add $f(1)$",
                     "bodyLatex": (
                         f"$f(1) = {_frac_to_simp(big_a, big_a + a, f1)}$, so the total is "
                         f"${k_term} + {latex_expr(f1)} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: k*(n-1)/2 + a/(a+1) = {ans}.",
            },
        }


# --------------------------------------------------------------------------- #
# Group B — Limits, Standard Limits & Indeterminate Forms (16)
# --------------------------------------------------------------------------- #
class M06LimInfRadicalDiff(BaseGenerator):
    """Tier 2 — canonical Math-F limits & indeterminate forms (oo - oo). Limit of sqrt(A*x^2 + b*x) - sqrt(A*x^2 - c*x)."""
    unit_id = "M06"; subject_id = "MATH"; template = "lim_inf_radical_diff"
    difficulty = "medium"; tags = ["differential-calculus", "limits", "indeterminate-forms"]

    def make(self, rng: SeededRNG):
        a = rng.choice([1, 2, 3, 4])
        big_a = a * a
        b = rng.choice([2, 3, 4, 5, 6, 7, 9])
        c = rng.choice([1, 2, 3, 4, 5, 7, 8])
        ans = _sym_limit_inf_rad(big_a, b, c)
        opts, correct = _distinct_opts(rng, ans, [
            sp.Rational(b - c, 2 * a),
            sp.Rational(b + c, a),
            sp.Rational(b + c, 2 * big_a),
            -ans,
        ])
        ax2 = "x^{2}" if big_a == 1 else f"{big_a}x^{{2}}"
        bx = _signed_coef(b, "x")
        cx = _signed_coef(-c, "x")
        return {
            "stem": (
                f"The value of $\\lim_{{x\\to\\infty}}"
                f"\\left(\\sqrt{{{ax2}{bx}}} - \\sqrt{{{ax2}{cx}}}\\right)$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("lim_inf_radical_diff", big_a, b, c),
            "solution": {
                "conceptSummary": "Rationalize the $\\infty - \\infty$ radical difference by multiplying by its conjugate and dividing by $x$.",
                "steps": [
                    {"stepNumber": 1, "title": "Multiply by the conjugate",
                     "bodyLatex": (
                         f"$\\dfrac{{({ax2}{bx}) - ({ax2}{cx})}}{{\\sqrt{{{ax2}{bx}}} + \\sqrt{{{ax2}{cx}}}}} "
                         f"= \\dfrac{{{b + c}x}}{{\\sqrt{{{ax2}{bx}}} + \\sqrt{{{ax2}{cx}}}}}$."
                     )},
                    {"stepNumber": 2, "title": "Divide numerator and denominator by $x > 0$",
                     "bodyLatex": (
                         f"As $x \\to \\infty$, the denominator tends to $\\sqrt{{{big_a}}} + \\sqrt{{{big_a}}} = {2*a}$, "
                         f"so the limit is $\\dfrac{{{b + c}}}{{{2*a}}} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: limit = (b+c)/(2*a) = {ans}.",
            },
        }


class M06LimAlgRadicalZero(BaseGenerator):
    """Tier 1 — JEE Main 2026 (2 Apr M, M06-JEE-024, radical rationalization). 0/0 radical limit (sqrt(A + p*x) - sqrt(A - q*x)) / x."""
    unit_id = "M06"; subject_id = "MATH"; template = "lim_alg_radical_zero"
    difficulty = "easy"; tags = ["differential-calculus", "limits", "rationalization"]

    def make(self, rng: SeededRNG):
        a = rng.choice([2, 3, 4, 5])
        big_a = a * a
        p = rng.choice([1, 2, 3, 4, 5, 7])
        q = rng.choice([1, 2, 3, 4, 5, 6])
        ans = _sym_limit_alg_rad(big_a, p, q)
        opts, correct = _distinct_opts(rng, ans, [
            sp.Rational(p - q, 2 * a),
            sp.Rational(p + q, a),
            sp.Rational(p + q, 2 * big_a),
            -ans,
        ])
        px = _signed_coef(p, "x")
        qx = _signed_coef(-q, "x")
        return {
            "stem": (
                f"Evaluate $\\lim_{{x\\to 0}}\\dfrac{{\\sqrt{{{big_a}{px}}} - "
                f"\\sqrt{{{big_a}{qx}}}}}{{x}}$."
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("lim_alg_radical_zero", big_a, p, q),
            "solution": {
                "conceptSummary": "Rationalize the $0/0$ radical numerator using $(u - v)(u + v) = u^2 - v^2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Rationalize the numerator",
                     "bodyLatex": (
                         f"$\\dfrac{{({big_a}{px}) - ({big_a}{qx})}}"
                         f"{{x\\left(\\sqrt{{{big_a}{px}}} + \\sqrt{{{big_a}{qx}}}\\right)}} "
                         f"= \\dfrac{{{p + q}}}{{\\sqrt{{{big_a}{px}}} + \\sqrt{{{big_a}{qx}}}}}$."
                     )},
                    {"stepNumber": 2, "title": "Substitute $x = 0$",
                     "bodyLatex": f"Limit $= \\dfrac{{{p + q}}}{{{a} + {a}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: limit = (p+q)/(2*sqrt(A)) = {ans}.",
            },
        }


class M06LimPowerFormula(BaseGenerator):
    """Tier 2 — canonical Math-F standard algebraic limits. Limit (x^n - a^n) / (x^m - a^m) as x -> a."""
    unit_id = "M06"; subject_id = "MATH"; template = "lim_power_formula"
    difficulty = "easy"; tags = ["differential-calculus", "limits", "standard-limits"]

    def make(self, rng: SeededRNG):
        a = rng.choice([2, 3, 4])
        n = rng.choice([3, 4, 5, 6, 7])
        m = rng.choice([2, 3, 4, 5])
        if n == m or (a == 4 and n - m >= 4):
            raise AssertionError("skip trivial or huge power")
        x = sp.symbols("x")
        expr = (x**n - sp.Integer(a)**n) / (x**m - sp.Integer(a)**m)
        ans = sp.simplify(sp.limit(expr, x, a))
        opts, correct = _distinct_opts(rng, ans, [
            sp.Rational(n, m),
            sp.Rational(m, n) * sp.Integer(a)**(n - m),
            sp.Rational(n, m) * sp.Integer(a)**(n - m - 1),
            sp.Rational(n, m) * sp.Integer(a)**(m - n),
        ])
        return {
            "stem": (
                f"The value of $\\lim_{{x\\to {a}}}"
                f"\\dfrac{{x^{{{n}}} - {a}^{{{n}}}}}{{x^{{{m}}} - {a}^{{{m}}}}}$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("lim_power_formula", a, n, m),
            "solution": {
                "conceptSummary": "Using the standard limit $\\lim_{x\\to a}\\dfrac{x^k - a^k}{x - a} = k a^{k-1}$, the ratio gives $\\dfrac{n}{m} a^{n-m}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Divide top and bottom by $(x - " + str(a) + ")$",
                     "bodyLatex": (
                         f"$\\dfrac{{\\lim_{{x\\to {a}}}(x^{{{n}}}-{a}^{{{n}}})/(x-{a})}}"
                         f"{{\\lim_{{x\\to {a}}}(x^{{{m}}}-{a}^{{{m}}})/(x-{a})}} "
                         f"= \\dfrac{{{n}\\cdot {a}^{{{n-1}}}}}{{{m}\\cdot {a}^{{{m-1}}}}}$."
                     )},
                    {"stepNumber": 2, "title": "Simplify",
                     "bodyLatex": f"$\\dfrac{{{n}}}{{{m}}}\\cdot {a}^{{{n-m}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: limit = (n/m)*a^(n-m) = {ans}.",
            },
        }


class M06LimTrigStandard(BaseGenerator):
    """Tier 1 — WBJEE 2023 (WBJEE-SOLVED-073); M06.json F01 & MCQ02. Standard trig limit (sin(a*x) + tan(b*x)) / (c*x)."""
    unit_id = "M06"; subject_id = "MATH"; template = "lim_trig_standard"
    difficulty = "easy"; tags = ["differential-calculus", "limits", "standard-limits"]

    def make(self, rng: SeededRNG):
        a = rng.choice([2, 3, 4, 5, 6, 7])
        b = rng.choice([2, 3, 4, 5, 6, 7])
        c = rng.choice([2, 3, 4, 5, 6])
        if a == b:
            raise AssertionError("avoid identical coefficients")
        x = sp.symbols("x")
        expr = (sp.sin(a * x) + sp.tan(b * x)) / (c * x)
        ans = sp.simplify(sp.limit(expr, x, 0))
        opts, correct = _distinct_opts(rng, ans, [
            sp.Rational(a - b, c),
            sp.Rational(a * b, c),
            sp.Rational(c, a + b),
            sp.Integer(a + b),
        ])
        return {
            "stem": (
                f"Evaluate $\\lim_{{x\\to 0}}\\dfrac{{\\sin({a}x) + \\tan({b}x)}}{{{c}x}}$."
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("lim_trig_standard", a, b, c),
            "solution": {
                "conceptSummary": "Use the standard limits $\\lim_{u\\to 0}\\dfrac{\\sin u}{u} = 1$ and $\\lim_{u\\to 0}\\dfrac{\\tan u}{u} = 1$.",
                "steps": [
                    {"stepNumber": 1, "title": "Split and scale arguments",
                     "bodyLatex": (
                         f"$\\dfrac{{{a}}}{{{c}}}\\cdot\\dfrac{{\\sin({a}x)}}{{{a}x}} + "
                         f"\\dfrac{{{b}}}{{{c}}}\\cdot\\dfrac{{\\tan({b}x)}}{{{b}x}}$."
                     )},
                    {"stepNumber": 2, "title": "Take the limit as $x \\to 0$",
                     "bodyLatex": f"$\\dfrac{{{a}}}{{{c}}}(1) + \\dfrac{{{b}}}{{{c}}}(1) = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: limit = (a+b)/c = {ans}.",
            },
        }


class M06LimTrigSinPiCos2(BaseGenerator):
    """Tier 1 — JELET 2023 Q14 & 2025 Q24 (n=1, b=a^2 rescalings excluded). Limit of sin(n*pi*cos^2(a*x)) / (b*x^2)."""
    unit_id = "M06"; subject_id = "MATH"; template = "lim_trig_sin_pi_cos2"
    difficulty = "medium"; tags = ["differential-calculus", "limits", "trigonometric"]

    def make(self, rng: SeededRNG):
        n = rng.choice([1, 2, 3, 5])
        a = rng.choice([1, 2, 3])
        b = rng.choice([1, 2, 3, 4, 6])
        if n == 1 and b == a * a:
            raise AssertionError("avoid rescaling of official JELET 2023 Q14 / 2025 Q24")
        ans = _sym_limit_sin_pi_cos2(n, a, b)
        opts, correct = _distinct_pi_opts(rng, ans, [
            -ans,
            sp.Rational(n * a, b) * sp.pi,
            sp.Rational(n * a * a, 2 * b) * sp.pi,
            sp.Rational(a * a, b) * sp.pi,
        ])
        npi = "\\pi" if n == 1 else f"{n}\\pi"
        ax_tex = "x" if a == 1 else f"{a}x"
        bx2_tex = "x^{2}" if b == 1 else f"{b}x^{{2}}"
        sgn = "" if n % 2 == 1 else "-"
        ratio_tex = (
            f"{sgn}{npi}\\cdot {a}^2"
            if (b == 1 and a > 1)
            else (f"{sgn}{npi}" if b == 1 else f"{sgn}\\dfrac{{{npi}" + ("" if a == 1 else f"\\cdot {a}^2") + f"}}{{{b}}}")
        )
        return {
            "stem": (
                f"The value of $\\lim_{{x\\to 0}}"
                f"\\dfrac{{\\sin\\!\\left({npi}\\cos^{{2}}({ax_tex})\\right)}}{{{bx2_tex}}}$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("lim_trig_sin_pi_cos2", n, a, b),
            "solution": {
                "conceptSummary": "Substitute $\\cos^2 u = 1 - \\sin^2 u$ and apply $\\sin(n\\pi - \\theta) = (-1)^{n-1}\\sin\\theta$ with $\\lim_{\\theta\\to 0}\\frac{\\sin\\theta}{\\theta} = 1$.",
                "steps": [
                    {"stepNumber": 1, "title": "Rewrite using $\\cos^2 u = 1 - \\sin^2 u$",
                     "bodyLatex": (
                         f"$\\sin\\!\\left({npi}(1 - \\sin^2({ax_tex}))\\right) "
                         f"= {sgn}\\sin\\!\\left({npi}\\sin^2({ax_tex})\\right)$."
                     )},
                    {"stepNumber": 2, "title": "Apply standard sine limit",
                     "bodyLatex": (
                         f"As $x\\to 0$, $\\sin({ax_tex}) \\sim {ax_tex}$, so the ratio tends to "
                         f"${ratio_tex} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: limit = (-1)^(n-1)*n*a^2*pi/b = {ans}.",
            },
        }


class M06LimExpLogStandard(BaseGenerator):
    """Tier 2 — canonical Math-F standard exp/log limits; M06.json F01. Limit (e^(a*x) - e^(b*x)) / ln(1 + c*x)."""
    unit_id = "M06"; subject_id = "MATH"; template = "lim_exp_log_standard"
    difficulty = "medium"; tags = ["differential-calculus", "limits", "standard-limits"]

    def make(self, rng: SeededRNG):
        a = rng.choice([2, 3, 4, 5, 6, 7])
        b = rng.choice([-4, -3, -2, 1, 2, 3, 4])
        c = rng.choice([2, 3, 4, 5, 6])
        if a == b:
            raise AssertionError("zero numerator")
        x = sp.symbols("x", real=True)
        expr = (sp.exp(a * x) - sp.exp(b * x)) / sp.log(1 + c * x)
        ans = sp.simplify(sp.limit(expr, x, 0))
        opts, correct = _distinct_opts(rng, ans, [
            sp.Rational(a + b, c),
            sp.Rational(b - a, c),
            sp.Rational(a - b, 1),
            sp.Rational(a, c),
        ])
        ax_t = f"{a}x"
        bx_t = _coef(b, "x")
        return {
            "stem": (
                f"Evaluate $\\lim_{{x\\to 0}}\\dfrac{{e^{{{ax_t}}} - e^{{{bx_t}}}}}"
                f"{{\\ln(1 + {c}x)}}$."
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("lim_exp_log_standard", a, b, c),
            "solution": {
                "conceptSummary": "Apply $\\lim_{x\\to 0}\\dfrac{e^{kx}-1}{x} = k$ and $\\lim_{x\\to 0}\\dfrac{\\ln(1+cx)}{x} = c$ (or L'Hospital's rule).",
                "steps": [
                    {"stepNumber": 1, "title": "Divide numerator and denominator by $x$",
                     "bodyLatex": (
                         f"$\\dfrac{{(e^{{{ax_t}}} - 1)/x - (e^{{{bx_t}}} - 1)/x}}"
                         f"{{\\ln(1 + {c}x)/x}}$."
                     )},
                    {"stepNumber": 2, "title": "Evaluate the limit",
                     "bodyLatex": f"$\\dfrac{{{a} - {_p(b)}}}{{{c}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: limit = (a-b)/c = {ans}.",
            },
        }


class M06LimOneInfRational(BaseGenerator):
    """Tier 1 — JELET Legacy 2021 B.Sc. Q70; M06.json EX01. 1^oo limit ((1 + a*x) / (1 - b*x))^(c/x) = e^k."""
    unit_id = "M06"; subject_id = "MATH"; template = "lim_one_inf_rational"
    difficulty = "medium"; tags = ["differential-calculus", "limits", "indeterminate-forms"]

    def make(self, rng: SeededRNG):
        a = rng.choice([1, 2, 3, 4, 5])
        b = rng.choice([1, 2, 3, 4, 5])
        c = rng.choice([2, 3, 4, 5])
        x = sp.symbols("x", real=True)
        log_expr = (sp.Integer(c) / x) * sp.log((1 + a * x) / (1 - b * x))
        k = sp.simplify(sp.limit(log_expr, x, 0))
        opts, correct = _distinct_opts(rng, k, [
            sp.Integer(c * (a - b)),
            sp.Integer(a + b),
            -k,
            sp.Integer(c * a * b),
        ])
        ax_t = _signed_coef(a, "x")
        bx_t = _signed_coef(-b, "x")
        return {
            "stem": (
                f"If $\\lim_{{x\\to 0}}\\left(\\dfrac{{1{ax_t}}}{{1{bx_t}}}\\right)"
                f"^{{{c}/x}} = e^{{k}}$, then the value of $k$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("lim_one_inf_rational", a, b, c),
            "solution": {
                "conceptSummary": "For a $1^\\infty$ form $\\lim u(x)^{v(x)} = e^k$, compute $k = \\lim v(x)\\,[u(x) - 1]$.",
                "steps": [
                    {"stepNumber": 1, "title": "Compute $u(x) - 1$",
                     "bodyLatex": (
                         f"$\\dfrac{{1{ax_t}}}{{1{bx_t}}} - 1 = "
                         f"\\dfrac{{({a} + {b})x}}{{1{bx_t}}} = \\dfrac{{{a + b}x}}{{1{bx_t}}}$."
                     )},
                    {"stepNumber": 2, "title": "Multiply by exponent and take limit",
                     "bodyLatex": (
                         f"$k = \\lim_{{x\\to 0}} \\dfrac{{{c}}}{{x}}\\cdot\\dfrac{{{a + b}x}}{{1{bx_t}}} "
                         f"= {c}\\cdot {a + b} = {latex_expr(k)}$."
                     )},
                ],
                "verification_note": f"sympy: log-limit k = c*(a+b) = {k}.",
            },
        }


class M06LimOneInfExpTrig(BaseGenerator):
    """Tier 1 — JELET 2022 Q16 ((1,1,1,1) excluded). 1^oo limit (e^(a*x) + b*sin(c*x))^(d/x) = e^k."""
    unit_id = "M06"; subject_id = "MATH"; template = "lim_one_inf_exp_trig"
    difficulty = "hard"; tags = ["differential-calculus", "limits", "indeterminate-forms"]

    def make(self, rng: SeededRNG):
        a = rng.choice([1, 2, 3, 4])
        b = rng.choice([1, 2, 3, 4])
        c = rng.choice([1, 2, 3])
        d = rng.choice([1, 2, 3, 4])
        if (a, b, c, d) == (1, 1, 1, 1):
            raise AssertionError("avoid trivial unit tuple")
        x = sp.symbols("x", real=True)
        log_expr = (sp.Integer(d) / x) * sp.log(sp.exp(a * x) + b * sp.sin(c * x))
        k = sp.simplify(sp.limit(log_expr, x, 0))
        opts, correct = _distinct_opts(rng, k, [
            sp.Integer(d * (a + b)),
            sp.Integer(a + b * c),
            sp.Integer(d * (a - b * c)),
            sp.Integer(d * (a * c + b)),
        ])
        ax_t = "x" if a == 1 else f"{a}x"
        cx_t = "x" if c == 1 else f"{c}x"
        bsin = f"\\sin({cx_t})" if b == 1 else f"{b}\\sin({cx_t})"
        b_cdot = "" if b == 1 else f"{b}\\cdot "
        d_pre = "" if d == 1 else str(d)
        d_open = "" if d == 1 else f"{d}("
        d_close = "" if d == 1 else ")"
        bc_t = str(c) if b == 1 else (str(b) if c == 1 else f"{b}\\cdot {c}")
        return {
            "stem": (
                f"If $\\lim_{{x\\to 0}}\\left(e^{{{ax_t}}} + {bsin}\\right)^{{{d}/x}} = e^{{k}}$, "
                f"then the value of $k$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("lim_one_inf_exp_trig", a, b, c, d),
            "solution": {
                "conceptSummary": "For the $1^\\infty$ form $\\lim u(x)^{v(x)} = e^k$, evaluate $k = \\lim_{x\\to 0} v(x)\\,[u(x) - 1]$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply $1^\\infty$ collapse",
                     "bodyLatex": (
                         f"$k = \\lim_{{x\\to 0}} {d_pre}\\left(\\dfrac{{e^{{{ax_t}}} - 1}}{{x}} "
                         f"+ {b_cdot}\\dfrac{{\\sin({cx_t})}}{{x}}\\right)$."
                     )},
                    {"stepNumber": 2, "title": "Evaluate standard limits",
                     "bodyLatex": f"$k = {d_open}{a} + {bc_t}{d_close} = {latex_expr(k)}$."},
                ],
                "verification_note": f"sympy: log-limit k = d*(a + b*c) = {k}.",
            },
        }


class M06LimLhospitalLogCos(BaseGenerator):
    """Tier 1 — JELET 2026 Q11 (b=c rescalings, incl. a=b=c, excluded). Higher-order 0/0 limit a*x*ln(cos(b*x)) / (e^(-sin(c*x)) - 1 + ln(1+c*x))."""
    unit_id = "M06"; subject_id = "MATH"; template = "lim_lhospital_log_cos"
    difficulty = "hard"; tags = ["differential-calculus", "limits", "lhospital"]

    def make(self, rng: SeededRNG):
        a = rng.choice([1, 2, 3, 4])
        b = rng.choice([1, 2, 3, 4])
        c = rng.choice([1, 2, 3])
        if b == c:
            raise AssertionError("avoid u = c*x rescaling (and scalar multiples) of official JELET 2026 Q11")
        ans = _sym_limit_lhop_log_cos(a, b, c)
        opts, correct = _distinct_opts(rng, ans, [
            -ans,
            sp.Rational(-a * b * b, 2 * c**3),
            sp.Rational(-3 * a * b, 2 * c**3),
            sp.Rational(-3 * a * b * b, c**3),
        ])
        ax_t = "x" if a == 1 else f"{a}x"
        bx_t = "x" if b == 1 else f"{b}x"
        cx_t = "x" if c == 1 else f"{c}x"
        num_c = sp.Rational(-a * b * b, 2)
        den_c = sp.Rational(c**3, 3)
        return {
            "stem": (
                f"Evaluate $\\lim_{{x\\to 0}}"
                f"\\dfrac{{{ax_t}\\ln(\\cos {bx_t})}}"
                f"{{e^{{-\\sin({cx_t})}} - 1 + \\ln(1 + {cx_t})}}$."
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("lim_lhospital_log_cos", a, b, c),
            "solution": {
                "conceptSummary": "Expand both numerator and denominator to order $x^3$ (or apply L'Hospital's rule three times): $\\ln(\\cos u) = -\\tfrac{u^2}{2} + O(u^4)$ and $e^{-\\sin u} - 1 + \\ln(1+u) = \\tfrac{u^3}{3} + O(u^4)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Leading term of the numerator",
                     "bodyLatex": (
                         f"$\\ln(\\cos {bx_t}) = -\\dfrac{{{b}^2 x^2}}{{2}} + O(x^4)$, so "
                         f"${ax_t}\\ln(\\cos {bx_t}) = {latex_expr(num_c)} x^3 + O(x^5)$."
                     )},
                    {"stepNumber": 2, "title": "Leading term of the denominator",
                     "bodyLatex": (
                         f"Setting $u = {cx_t}$: $e^{{-\\sin u}} - 1 = -u + \\tfrac{{u^2}}{{2}} + O(u^4)$ and "
                         f"$\\ln(1+u) = u - \\tfrac{{u^2}}{{2}} + \\tfrac{{u^3}}{{3}} + O(u^4)$. "
                         f"Their sum is $\\tfrac{{u^3}}{{3}} + O(u^4) = {latex_expr(den_c)} x^3 + O(x^4)$."
                     )},
                    {"stepNumber": 3, "title": "Ratio of $x^3$ coefficients",
                     "bodyLatex": f"Limit $= \\dfrac{{{latex_expr(num_c)}}}{{{latex_expr(den_c)}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: limit = -3*a*b^2/(2*c^3) = {ans}.",
            },
        }


class M06LimLhospitalTwoParam(BaseGenerator):
    """Tier 1 — JEE Main 2026 (21 Jan M, M06-JEE-002; 2 Apr M, M06-JEE-024). Two-parameter 0/0 limit for a + b."""
    unit_id = "M06"; subject_id = "MATH"; template = "lim_lhospital_two_param"
    difficulty = "hard"; tags = ["differential-calculus", "limits", "lhospital"]

    def make(self, rng: SeededRNG):
        p = rng.choice([1, 2, 3])
        k_step = rng.choice([1, 2, 3, -1, -2])
        # Choose c - L so a = 6*(c - L)/p^3 is an exact integer
        denom = p**3 // int(sp.gcd(6, p**3))
        diff = k_step * denom
        lim_val = rng.choice([1, 2, 3, 4, 5, 6])
        c = lim_val + diff
        if c <= 0 or c > 25:
            raise AssertionError("keep c positive and compact")
        a_val = sp.Rational(6 * (c - lim_val), p**3)
        b_val = sp.simplify(a_val * p)
        ans = sp.simplify(a_val + b_val)
        x = sp.symbols("x", real=True)
        chk = sp.limit((a_val * sp.sin(p * x) - b_val * x + c * x**3) / x**3, x, 0)
        assert sp.simplify(chk - lim_val) == 0
        opts, correct = _distinct_opts(rng, ans, [
            a_val - b_val,
            -ans,
            sp.Rational(c - lim_val, p**3) * (p + 1),
            a_val + 2 * b_val,
        ])
        px_t = "x" if p == 1 else f"{p}x"
        cx3 = "x^{3}" if c == 1 else f"{c}x^{{3}}"
        pa_t = _coef(p, "a")
        p3a_t = _coef(p**3, "a")
        return {
            "stem": (
                f"If real constants $a$ and $b$ satisfy "
                f"$\\lim_{{x\\to 0}}\\dfrac{{a\\sin({px_t}) - bx + {cx3}}}{{x^{{3}}}} = {lim_val}$, "
                f"then the value of $a + b$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("lim_lhospital_two_param", p, c, lim_val),
            "solution": {
                "conceptSummary": "For a finite limit over $x^3$, eliminate the $x$-term in the numerator and match the $x^3$-term coefficient using $\\sin u = u - \\tfrac{u^3}{6} + O(u^5)$ (or L'Hospital's rule).",
                "steps": [
                    {"stepNumber": 1, "title": "Expand $\\sin(" + px_t + ")$ to order $x^3$",
                     "bodyLatex": (
                         f"$a\\sin({px_t}) - bx + {cx3} = ({pa_t} - b)x + "
                         f"\\left({c} - \\dfrac{{{p3a_t}}}{{6}}\\right)x^3 + O(x^5)$."
                     )},
                    {"stepNumber": 2, "title": "Solve for $a$ and $b$",
                     "bodyLatex": (
                         f"Setting ${c} - \\dfrac{{{p3a_t}}}{{6}} = {lim_val}$ gives $a = {latex_expr(a_val)}$, "
                         f"and ${pa_t} - b = 0$ gives $b = {latex_expr(b_val)}$."
                     )},
                    {"stepNumber": 3, "title": "Add $a + b$",
                     "bodyLatex": f"$a + b = {latex_expr(a_val)} + {_p(b_val)} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: a={a_val}, b={b_val}, a+b={ans}.",
            },
        }


class M06LimLhospitalSqrtRatio(BaseGenerator):
    """Tier 1 — JELET 2023 Q17 ((p=2,q=3) excluded). Point-derivative limit lim_{x->a} (sqrt(f(x)) - p) / (sqrt(phi(x)) - q)."""
    unit_id = "M06"; subject_id = "MATH"; template = "lim_lhospital_sqrt_ratio"
    difficulty = "medium"; tags = ["differential-calculus", "limits", "lhospital"]

    def make(self, rng: SeededRNG):
        p = rng.choice([2, 3, 4, 5, 6])
        q = rng.choice([2, 3, 4, 5, 6, 7])
        k = rng.choice([2, 3, 4, 5, 6])
        if p == q or (p, q) == (2, 3):
            raise AssertionError("avoid trivial equal case and official JELET 2023 Q17 pair")
        ans = sp.Rational(k * q, p)
        opts, correct = _distinct_opts(rng, ans, [
            sp.Rational(k * p, q),
            sp.Rational(k * q * q, p * p),
            sp.Rational(q, k * p),
            sp.Rational(k * q, 2 * p),
        ])
        return {
            "stem": (
                f"Let $f$ and $\\phi$ be differentiable at $x = a$ with $f(a) = {p*p}$, "
                f"$\\phi(a) = {q*q}$, and $f'(a) = {k}\\phi'(a) \\neq 0$. The value of "
                f"$\\lim_{{x\\to a}}\\dfrac{{\\sqrt{{f(x)}} - {p}}}{{\\sqrt{{\\phi(x)}} - {q}}}$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("lim_lhospital_sqrt_ratio", p, q, k),
            "solution": {
                "conceptSummary": "Divide numerator and denominator by $(x - a)$ and apply the derivative definition and chain rule to $g(x)=\\sqrt{f(x)}$ and $h(x)=\\sqrt{\\phi(x)}$ at $x = a$ (valid from point differentiability alone since $f(a)>0$, $\\phi(a)>0$, $\\phi'(a)\\neq 0$).",
                "steps": [
                    {"stepNumber": 1, "title": "Rewrite as a ratio of difference quotients",
                     "bodyLatex": (
                         f"Set $g(x)=\\sqrt{{f(x)}}$ ($g(a)={p}$) and $h(x)=\\sqrt{{\\phi(x)}}$ ($h(a)={q}$). "
                         f"Dividing top and bottom by $(x-a)$ gives "
                         f"$\\dfrac{{(g(x)-g(a))/(x-a)}}{{(h(x)-h(a))/(x-a)}} \\to \\dfrac{{g'(a)}}{{h'(a)}} "
                         f"= \\dfrac{{f'(a)/(2\\cdot {p})}}{{\\phi'(a)/(2\\cdot {q})}} = \\dfrac{{f'(a)}}{{\\phi'(a)}}\\cdot\\dfrac{{{q}}}{{{p}}}$."
                     )},
                    {"stepNumber": 2, "title": "Substitute given values",
                     "bodyLatex": (
                         f"${k}\\cdot\\dfrac{{{q}}}{{{p}}} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: g'(a)/h'(a) = k*sqrt(phi(a))/sqrt(f(a)) = {k}*{q}/{p} = {ans}.",
            },
        }


class M06LimCompositePiecewise(BaseGenerator):
    """Tier 1 — JELET 2026 Q4. Composite limit lim_{x->0} g(f(x)) with removable discontinuity."""
    unit_id = "M06"; subject_id = "MATH"; template = "lim_composite_piecewise"
    difficulty = "medium"; tags = ["differential-calculus", "limits", "composite"]

    def make(self, rng: SeededRNG):
        c = rng.choice([-3, -2, -1, 1, 2, 3])
        p = rng.choice([2, 3, 4, 5])
        q = rng.choice([-5, -3, -1, 1, 2, 4, 6])
        d_jump = c + 2
        ans = sp.Integer(p * c * c + q)
        r_jump = ans + 5
        g_at_d = sp.Integer(p * d_jump * d_jump + q)
        opts, correct = _distinct_opts(rng, ans, [
            r_jump,
            g_at_d,
            sp.Integer(q),
            sp.Integer(p * c + q),
        ])
        f_branch = f"{c} + \\sin x"
        g_branch = f"{p}x^{{2}}{_signed_const(q)}"
        return {
            "stem": (
                f"Define $f(x) = \\begin{{cases}} {f_branch}, & x \\neq 0 \\\\ {d_jump}, & x = 0 \\end{{cases}}$ "
                f"and $g(x) = \\begin{{cases}} {g_branch}, & x \\neq {c} \\\\ {r_jump}, & x = {c} \\end{{cases}}$. "
                f"The value of $\\lim_{{x\\to 0}} g(f(x))$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("lim_composite_piecewise", c, p, q),
            "solution": {
                "conceptSummary": "To evaluate $\\lim_{x\\to 0} g(f(x))$, check whether $f(x)$ actually equals $L = \\lim_{x\\to 0} f(x)$ on a deleted neighbourhood of $0$. If $f(x) \\neq L$, take $\\lim_{u\\to L} g(u)$, not $g(L)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Find the punctured behaviour of $f(x)$ near $0$",
                     "bodyLatex": (
                         f"For $0 < |x| < \\pi$, $\\sin x \\neq 0$, so $f(x) = {f_branch} \\neq {c}$ "
                         f"and $\\lim_{{x\\to 0}} f(x) = {c}$ (ignoring $f(0) = {d_jump}$)."
                     )},
                    {"stepNumber": 2, "title": "Evaluate the outer limit as $u \\to " + str(c) + "$",
                     "bodyLatex": (
                         f"Since $u = f(x) \\neq {c}$ near $0$, use the $x \\neq {c}$ branch of $g$: "
                         f"$\\lim_{{u\\to {c}}} ({_coef(p, 'u^{2}')}{_signed_const(q)}) = {_mul1(p, f'{_p(c)}^2')}{_signed_const(q)} = {latex_expr(ans)}$ "
                         f"(note $g({c}) = {r_jump}$ is irrelevant to the limit)."
                     )},
                ],
                "verification_note": f"sympy: p*c^2 + q = {ans}.",
            },
        }


class M06LimPointwisePowerN(BaseGenerator):
    """Tier 1 — JELET 2023 Q36. Pointwise limit f(x) = lim_{n->oo} (a*x^(2n) - b) / (c*x^(2n) + d)."""
    unit_id = "M06"; subject_id = "MATH"; template = "lim_pointwise_power_n"
    difficulty = "medium"; tags = ["differential-calculus", "limits", "pointwise"]

    def make(self, rng: SeededRNG):
        a = rng.choice([2, 3, 4, 5, 6])
        b = rng.choice([1, 2, 3, 4, 5])
        c = rng.choice([1, 2, 3, 4])
        d = rng.choice([1, 2, 3, 4])
        if a * d == -b * c or (a == b and c == d):
            raise AssertionError("skip trivial symmetric case")
        f_gt = sp.Rational(a, c)
        f_eq = sp.Rational(a - b, c + d)
        f_lt = sp.Rational(-b, d)
        ans = sp.simplify(f_gt + f_eq + f_lt)
        opts, correct = _distinct_opts(rng, ans, [
            f_gt + f_lt,
            f_gt + f_eq + sp.Rational(b, d),
            3 * f_eq,
            f_gt - f_eq + f_lt,
        ])
        cx_t = "x^{2n}" if c == 1 else f"{c}x^{{2n}}"
        return {
            "stem": (
                f"For $x \\in \\mathbb{{R}}$, let "
                f"$f(x) = \\lim_{{n\\to\\infty}}\\dfrac{{{a}x^{{2n}} - {b}}}{{{cx_t} + {d}}}$. "
                f"The value of $f(2) + f(1) + f\\!\\left(\\dfrac{{1}}{{2}}\\right)$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("lim_pointwise_power_n", a, b, c, d),
            "solution": {
                "conceptSummary": "As $n\\to\\infty$, $x^{2n} \\to 0$ for $|x|<1$, equals $1$ for $|x|=1$, and diverges to $\\infty$ for $|x|>1$.",
                "steps": [
                    {"stepNumber": 1, "title": "Evaluate each regime",
                     "bodyLatex": (
                         f"For $|x| > 1$ ($x=2$): divide by $x^{{2n}}$ to get $f(2) = {latex_expr(f_gt)}$. "
                         f"At $x = 1$: $f(1) = \\dfrac{{{a} - {b}}}{{{c} + {d}}} = {latex_expr(f_eq)}$. "
                         f"For $|x| < 1$ ($x=\\tfrac{{1}}{{2}}$): $x^{{2n}}\\to 0$, so $f\\!\\left(\\tfrac{{1}}{{2}}\\right) = {latex_expr(f_lt)}$."
                     )},
                    {"stepNumber": 2, "title": "Sum the three values",
                     "bodyLatex": (
                         f"${latex_expr(f_gt)} + {_p(f_eq)} + {_p(f_lt)} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: a/c + (a-b)/(c+d) - b/d = {ans}.",
            },
        }


class M06LimPointwiseCosPower(BaseGenerator):
    """Tier 1 — JELET 2026 Q36 & WBJEE 2026 Q50. Pointwise limit phi(t) = lim_{n->oo} (p + q*cos^(2n)(pi*t)) / (1 + r*cos^(2n)(pi*t))."""
    unit_id = "M06"; subject_id = "MATH"; template = "lim_pointwise_cos_power"
    difficulty = "medium"; tags = ["differential-calculus", "limits", "pointwise"]

    def make(self, rng: SeededRNG):
        p = rng.choice([1, 2, 3, 4, 5])
        q = rng.choice([2, 3, 4, 5, 6, 7])
        r = rng.choice([1, 2, 3, 4, 5])
        if q == p * r:
            raise AssertionError("constant function across integer and non-integer t")
        phi_int = sp.Rational(p + q, 1 + r)
        phi_non = sp.Integer(p)
        ans = sp.simplify(phi_int + 2 * phi_non)
        opts, correct = _distinct_opts(rng, ans, [
            2 * phi_int + phi_non,
            phi_int + phi_non,
            sp.Rational(q, r) + 2 * phi_non,
            3 * phi_int,
        ])
        rcos = "\\cos^{2n}(\\pi t)" if r == 1 else f"{r}\\cos^{{2n}}(\\pi t)"
        return {
            "stem": (
                f"Let $\\phi(t) = \\lim_{{n\\to\\infty}}"
                f"\\dfrac{{{p} + {q}\\cos^{{2n}}(\\pi t)}}{{1 + {rcos}}}$ for $t \\in \\mathbb{{R}}$. "
                f"The value of $\\phi(2) + 2\\phi\\!\\left(\\dfrac{{1}}{{3}}\\right)$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("lim_pointwise_cos_power", p, q, r),
            "solution": {
                "conceptSummary": "$\\cos^{2n}(\\pi t)$ equals $1$ whenever $t \\in \\mathbb{Z}$ and tends to $0$ as $n\\to\\infty$ whenever $t \\notin \\mathbb{Z}$ (since $0 \\le \\cos^2(\\pi t) < 1$).",
                "steps": [
                    {"stepNumber": 1, "title": "Evaluate at $t = 2$ (integer)",
                     "bodyLatex": (
                         f"$\\cos(2\\pi) = 1 \\implies \\cos^{{2n}}(2\\pi) = 1$, so "
                         f"$\\phi(2) = \\dfrac{{{p} + {q}}}{{1 + {r}}} = {latex_expr(phi_int)}$."
                     )},
                    {"stepNumber": 2, "title": "Evaluate at $t = \\tfrac{1}{3}$ (non-integer)",
                     "bodyLatex": (
                         f"$\\cos^2(\\pi/3) = \\tfrac{{1}}{{4}} < 1 \\implies \\cos^{{2n}}(\\pi/3) \\to 0$, so "
                         f"$\\phi\\!\\left(\\tfrac{{1}}{{3}}\\right) = {p}$."
                     )},
                    {"stepNumber": 3, "title": "Combine",
                     "bodyLatex": f"$\\phi(2) + 2\\phi\\!\\left(\\tfrac{{1}}{{3}}\\right) = {latex_expr(phi_int)} + {2*p} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: (p+q)/(1+r) + 2*p = {ans}.",
            },
        }


class M06LimFloorSqueeze(BaseGenerator):
    """Tier 1 — JELET 2025 Q36. Greatest-integer squeeze limit."""
    unit_id = "M06"; subject_id = "MATH"; template = "lim_floor_squeeze"
    difficulty = "hard"; tags = ["differential-calculus", "limits", "squeeze-theorem"]

    def make(self, rng: SeededRNG):
        a = rng.choice([1, 2, 3, 4])
        b = rng.choice([2, 3, 4, 5, 6])
        n = rng.choice([5, 6, 7, 8, 9, 10, 12])
        ans = sp.Rational(a * n * (n + 1), 2 * b)
        opts, correct = _distinct_opts(rng, ans, [
            sp.Rational(a * n * (n - 1), 2 * b),
            sp.Rational(a * n * (n + 1), b),
            sp.Rational(a * n, b),
            sp.Rational(n * (n + 1), 2 * b),
        ])
        t1 = f"\\left\\lfloor \\dfrac{{{a}}}{{x}} \\right\\rfloor"
        t2 = f"\\left\\lfloor \\dfrac{{{2*a}}}{{x}} \\right\\rfloor"
        tn = f"\\left\\lfloor \\dfrac{{{n*a}}}{{x}} \\right\\rfloor"
        return {
            "stem": (
                f"Where $\\lfloor t \\rfloor$ denotes the greatest integer $\\le t$, evaluate "
                f"$\\lim_{{x\\to 0^{{+}}}} \\dfrac{{x}}{{{b}}}"
                f"\\left({t1} + {t2} + \\dots + {tn}\\right)$ "
                f"({n} terms with step ${a}$ in the numerators)."
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("lim_floor_squeeze", a, b, n),
            "solution": {
                "conceptSummary": "Use $u - 1 < \\lfloor u \\rfloor \\le u$ for every term and apply the Squeeze Theorem as $x \\to 0^+$.",
                "steps": [
                    {"stepNumber": 1, "title": "Bound each floor term",
                     "bodyLatex": (
                         f"For $r = 1, \\dots, {n}$ and $x > 0$: "
                         f"$\\dfrac{{{a}r}}{{x}} - 1 < \\left\\lfloor \\dfrac{{{a}r}}{{x}} \\right\\rfloor \\le \\dfrac{{{a}r}}{{x}}$."
                     )},
                    {"stepNumber": 2, "title": "Sum and multiply by $x/" + str(b) + "$",
                     "bodyLatex": (
                         f"Using $\\sum_{{r=1}}^{{{n}}} r = \\dfrac{{{n}({n+1})}}{{2}} = {n*(n+1)//2}$: "
                         f"${latex_expr(ans)} - \\dfrac{{{n}x}}{{{b}}} < \\text{{expr}} \\le {latex_expr(ans)}$."
                     )},
                    {"stepNumber": 3, "title": "Apply the Squeeze Theorem",
                     "bodyLatex": f"As $x \\to 0^+$, $\\dfrac{{{n}x}}{{{b}}} \\to 0$, so the limit is ${latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: a*n*(n+1)/(2*b) = {ans}.",
            },
        }


class M06LimDoubleRootResidue(BaseGenerator):
    """Tier 1 — WBJEE 2026 Q33. Multiplicity-m root limit of (lambda*f'(x)/f(x) - 1/(x - a))."""
    unit_id = "M06"; subject_id = "MATH"; template = "lim_double_root_residue"
    difficulty = "hard"; tags = ["differential-calculus", "limits", "logarithmic-derivative"]

    def make(self, rng: SeededRNG):
        m = rng.choice([2, 3, 4])
        a = rng.choice([1, 2, 3, 4, 5])
        b = rng.choice([-3, -2, -1, 1, 2, 3, 4, 6])
        if a == b or a - b == -1:
            raise AssertionError("distinct roots and a - b != -1 so lambda + L != 0")
        lam = sp.Rational(1, m)
        lim_val = _sym_limit_double_root(a, b, m)
        ans = sp.simplify(lam + lim_val)
        opts, correct = _distinct_opts(rng, ans, [
            lam - lim_val,
            lam + sp.Rational(1, a - b),
            sp.Integer(m) + sp.Rational(1, a - b),
            lim_val,
        ])
        fa = _shift_x(a)
        fb = _shift_x(b)
        return {
            "stem": (
                f"Let $f(x) = ({fa})^{{{m}}}({fb})$. If a real constant $\\lambda$ makes "
                f"$L = \\lim_{{x\\to {a}}}\\left(\\dfrac{{\\lambda f'(x)}}{{f(x)}} - "
                f"\\dfrac{{1}}{{{fa}}}\\right)$ finite, then $\\lambda + L$ equals"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("lim_double_root_residue", a, b, m),
            "solution": {
                "conceptSummary": "The logarithmic derivative of $(x-a)^m(x-b)$ splits as $\\dfrac{f'(x)}{f(x)} = \\dfrac{m}{x-a} + \\dfrac{1}{x-b}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Decompose $f'(x)/f(x)$",
                     "bodyLatex": (
                         f"$\\dfrac{{\\lambda f'(x)}}{{f(x)}} - \\dfrac{{1}}{{{fa}}} "
                         f"= \\dfrac{{{m}\\lambda - 1}}{{{fa}}} + \\dfrac{{\\lambda}}{{{fb}}}$."
                     )},
                    {"stepNumber": 2, "title": "Cancel the pole and evaluate $L$",
                     "bodyLatex": (
                         f"Finiteness forces ${m}\\lambda - 1 = 0 \\implies \\lambda = {latex_expr(lam)}$. "
                         f"Then $L = \\dfrac{{\\lambda}}{{{a} - {_p(b)}}} = {latex_expr(lim_val)}$."
                     )},
                    {"stepNumber": 3, "title": "Add $\\lambda + L$",
                     "bodyLatex": f"$\\lambda + L = {latex_expr(lam)} + {_p(lim_val)} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: 1/m + 1/(m*(a-b)) = {ans}.",
            },
        }


# --------------------------------------------------------------------------- #
# Group C — Continuity, Types of Discontinuity & Differentiability (8)
# --------------------------------------------------------------------------- #
class M06ContRemovableRational(BaseGenerator):
    """Tier 1 — JELET 2023 Q15 & 2025 Q7 (r=2,3 excluded). Removable continuity parameter A."""
    unit_id = "M06"; subject_id = "MATH"; template = "cont_removable_rational"
    difficulty = "easy"; tags = ["differential-calculus", "continuity"]

    def make(self, rng: SeededRNG):
        # Avoid r=2 (JELET 2023 Q15) and r=3 (JELET 2025 Q7)
        r = rng.choice([4, 5, 6, 7, 8, 9])
        lim_val = rng.choice([-6, -4, -3, -1, 1, 2, 3, 5, 6, 7, 10])
        a_val = sp.Integer(r - lim_val)
        if a_val == 0:
            raise AssertionError("avoid zero A")
        opts, correct = _distinct_opts(rng, a_val, [
            sp.Integer(r + lim_val),
            sp.Integer(lim_val - r),
            sp.Integer(lim_val),
            -a_val,
        ])
        return {
            "stem": (
                f"The function $f(x) = \\begin{{cases}} "
                f"\\dfrac{{x^{{2}} - (A + {r})x + {r}A}}{{x - {r}}}, & x \\neq {r} \\\\ "
                f"{lim_val}, & x = {r} \\end{{cases}}$ is continuous at $x = {r}$. "
                f"The value of $A$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("cont_removable_rational", r, lim_val),
            "solution": {
                "conceptSummary": "Continuity at $x = r$ requires $\\lim_{x\\to r} f(x) = f(r)$; factor the numerator to remove the $0/0$ discontinuity.",
                "steps": [
                    {"stepNumber": 1, "title": "Factor the numerator",
                     "bodyLatex": f"$x^2 - (A + {r})x + {r}A = (x - {r})(x - A)$."},
                    {"stepNumber": 2, "title": "Equate limit to $f(" + str(r) + ")$",
                     "bodyLatex": (
                         f"$\\lim_{{x\\to {r}}}(x - A) = {r} - A = {lim_val} "
                         f"\\implies A = {r} - {_p(lim_val)} = {latex_expr(a_val)}$."
                     )},
                ],
                "verification_note": f"sympy: r - L = {r} - {lim_val} = {a_val}.",
            },
        }


class M06ContTrigOneMinusCos(BaseGenerator):
    """Tier 1 — JELET 2024 Q16. Removable trig continuity (1 - cos(a*(x - pi))) / (b*(x - pi)^2)."""
    unit_id = "M06"; subject_id = "MATH"; template = "cont_trig_one_minus_cos"
    difficulty = "medium"; tags = ["differential-calculus", "continuity", "trigonometric"]

    def make(self, rng: SeededRNG):
        a = rng.choice([2, 3, 4, 5, 6, 8])
        b = rng.choice([1, 2, 3, 4, 5])
        x = sp.symbols("x", real=True)
        expr = (1 - sp.cos(a * (x - sp.pi))) / (b * (x - sp.pi)**2)
        ans = sp.simplify(sp.limit(expr, x, sp.pi))
        opts, correct = _distinct_opts(rng, ans, [
            sp.Rational(a * a, b),
            sp.Rational(a, 2 * b),
            sp.Rational(a, b),
            -ans,
        ])
        den_t = "(x - \\pi)^{2}" if b == 1 else f"{b}(x - \\pi)^{{2}}"
        den_2b = "2" if b == 1 else f"2\\cdot {b}"
        return {
            "stem": (
                f"If $f(x) = \\dfrac{{1 - \\cos\\!\\left({a}(x - \\pi)\\right)}}{{{den_t}}}$ "
                f"for $x \\neq \\pi$ is continuous at $x = \\pi$, then $f(\\pi)$ must equal"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("cont_trig_one_minus_cos", a, b),
            "solution": {
                "conceptSummary": "Substitute $h = x - \\pi \\to 0$ and use $\\lim_{h\\to 0}\\dfrac{1 - \\cos(ah)}{h^2} = \\dfrac{a^2}{2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Shift variable to $h = x - \\pi$",
                     "bodyLatex": (
                         f"$f(\\pi) = \\lim_{{h\\to 0}}\\dfrac{{1 - \\cos({a}h)}}{{{_coef(b, 'h^2')}}} "
                         f"= \\lim_{{h\\to 0}}\\dfrac{{2\\sin^2({a}h/2)}}{{{_coef(b, 'h^2')}}}$."
                     )},
                    {"stepNumber": 2, "title": "Apply standard sine limit",
                     "bodyLatex": f"$f(\\pi) = \\dfrac{{{a}^2}}{{{den_2b}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: limit = a^2/(2*b) = {ans}.",
            },
        }


class M06ContPiecewiseTwoJoin(BaseGenerator):
    """Tier 1 — JEE Main 2026 (24 Jan E, M06-JEE-013). Two-parameter piecewise continuity at x1 and x2."""
    unit_id = "M06"; subject_id = "MATH"; template = "cont_piecewise_two_join"
    difficulty = "medium"; tags = ["differential-calculus", "continuity", "piecewise"]

    def make(self, rng: SeededRNG):
        # Keep x1 != 1 and x2 != 1 so all 4 params (p, q, x1, x2) stay strictly active in a + b
        x1 = rng.choice([-3, -2, -1, 0])
        x2 = rng.choice([2, 3, 4, 5])
        span = x2 - x1
        a_val = rng.choice([-4, -3, -2, 2, 3, 4, 5])
        p = rng.choice([-6, -4, -2, 1, 3, 5, 7])
        q = p + a_val * span
        b_val = p - a_val * x1
        ans = sp.Integer(a_val + b_val)
        opts, correct = _distinct_opts(rng, ans, [
            sp.Integer(a_val - b_val),
            sp.Integer(b_val - a_val),
            sp.Rational(p + q, 2),
            sp.Integer(a_val * b_val) if a_val * b_val != ans else ans + 2,
        ])
        return {
            "stem": (
                f"The function $f(x) = \\begin{{cases}} "
                f"{p}, & x \\le {x1} \\\\ "
                f"ax + b, & {x1} < x < {x2} \\\\ "
                f"{q}, & x \\ge {x2} \\end{{cases}}$ is continuous on $\\mathbb{{R}}$. "
                f"The value of $a + b$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("cont_piecewise_two_join", p, q, x1, x2),
            "solution": {
                "conceptSummary": "Match one-sided limits at both boundary points $x = x_1$ and $x = x_2$ to obtain a $2\\times 2$ linear system for $(a, b)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Write boundary continuity equations",
                     "bodyLatex": f"At $x = {x1}$: ${_lin_ab(x1, 1, p)}$. At $x = {x2}$: ${_lin_ab(x2, 1, q)}$."},
                    {"stepNumber": 2, "title": "Solve for $a$ and $b$",
                     "bodyLatex": (
                         f"Subtracting: ${span}a = {q - p} \\implies a = {a_val}$. "
                         f"Then $b = {p} - {_p(a_val)}\\cdot {_p(x1)} = {b_val}$."
                     )},
                    {"stepNumber": 3, "title": "Compute $a + b$",
                     "bodyLatex": f"$a + b = {a_val} + {_p(b_val)} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: a={a_val}, b={b_val}, a+b={ans}.",
            },
        }


class M06ContJumpMagnitude(BaseGenerator):
    """Tier 2 — canonical Math-F types of discontinuity. Magnitude of a jump discontinuity |RHL - LHL| at x = x0."""
    unit_id = "M06"; subject_id = "MATH"; template = "cont_jump_magnitude"
    difficulty = "easy"; tags = ["differential-calculus", "continuity", "discontinuity"]

    def make(self, rng: SeededRNG):
        a = rng.choice([-4, -3, -2, 2, 3, 4, 5])
        b = rng.choice([-6, -4, -2, 1, 3, 5, 7])
        c = rng.choice([-4, -3, -2, 2, 3, 4, 5])
        d = rng.choice([-5, -3, -1, 2, 4, 6, 8])
        x0 = rng.choice([-2, -1, 1, 2, 3])
        lhl = a * x0 + b
        rhl = c * x0 + d
        if lhl == rhl:
            raise AssertionError("must have non-zero jump")
        ans = sp.Integer(abs(rhl - lhl))
        opts, correct = _distinct_opts(rng, ans, [
            sp.Integer(abs(rhl + lhl)),
            sp.Integer(abs(d - b)),
            sp.Integer(abs(c - a)),
            ans + 2,
        ])
        left_t = _lin_x(a, b)
        right_t = _lin_x(c, d)
        return {
            "stem": (
                f"Find the magnitude of the jump discontinuity "
                f"$\\left|\\lim_{{x\\to {x0}^{{+}}}} f(x) - \\lim_{{x\\to {x0}^{{-}}}} f(x)\\right|$ "
                f"at $x = {x0}$ for "
                f"$f(x) = \\begin{{cases}} {left_t}, & x < {x0} \\\\ "
                f"{right_t}, & x \\ge {x0} \\end{{cases}}$."
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("cont_jump_magnitude", a, b, c, d, x0),
            "solution": {
                "conceptSummary": "A finite jump discontinuity (first kind) has jump magnitude $|\\text{RHL} - \\text{LHL}|$.",
                "steps": [
                    {"stepNumber": 1, "title": "Compute one-sided limits at $x = " + str(x0) + "$",
                     "bodyLatex": (
                         f"$\\text{{LHL}} = {a}\\cdot {_p(x0)}{_signed_const(b)} = {lhl}$ and "
                         f"$\\text{{RHL}} = {c}\\cdot {_p(x0)}{_signed_const(d)} = {rhl}$."
                     )},
                    {"stepNumber": 2, "title": "Take absolute difference",
                     "bodyLatex": f"$|{rhl} - {_p(lhl)}| = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: |RHL - LHL| = |{rhl} - {lhl}| = {ans}.",
            },
        }


class M06DiffPiecewiseSmooth(BaseGenerator):
    """Tier 2 — canonical Math-F continuity & 1st derivative at join; M06.json SF05. Differentiability of quadratic-linear piecewise function."""
    unit_id = "M06"; subject_id = "MATH"; template = "diff_piecewise_smooth"
    difficulty = "medium"; tags = ["differential-calculus", "differentiability", "piecewise"]

    def make(self, rng: SeededRNG):
        x0 = rng.choice([1, 2, 3])
        k = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        d = k * x0 * x0
        c = rng.choice([-5, -3, -2, 2, 3, 4, 6, 7])
        a_val = sp.Rational(-d, x0 * x0)
        b_val = sp.simplify(c + sp.Rational(2 * d, x0))
        ans = sp.simplify(a_val + b_val)
        opts, correct = _distinct_opts(rng, ans, [
            a_val - b_val,
            sp.Integer(c + d),
            -ans,
            sp.Rational(d, x0 * x0) + c,
        ])
        rhs_t = _lin_x(c, d)
        return {
            "stem": (
                f"If $f(x) = \\begin{{cases}} ax^{{2}} + bx, & x \\le {x0} \\\\ "
                f"{rhs_t}, & x > {x0} \\end{{cases}}$ is differentiable at $x = {x0}$, "
                f"then $a + b$ equals"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("diff_piecewise_smooth", c, d, x0),
            "solution": {
                "conceptSummary": "Differentiability at a join point $x_0$ requires both continuity ($\\text{LHL} = \\text{RHL}$) and equal one-sided derivatives ($f'(x_0^-) = f'(x_0^+)$).",
                "steps": [
                    {"stepNumber": 1, "title": "Continuity and derivative matching at $x = " + str(x0) + "$",
                     "bodyLatex": (
                         f"Continuity: ${_lin_ab(x0*x0, x0, c*x0 + d)}$. "
                         f"Derivative: ${_lin_ab(2*x0, 1, c)}$."
                     )},
                    {"stepNumber": 2, "title": "Solve for $a$ and $b$",
                     "bodyLatex": (
                         f"Eliminating $b$: ${_coef(-x0*x0, 'a')} = {d} \\implies a = {latex_expr(a_val)}$, "
                         f"and $b = {c} - {2*x0}\\cdot {_p(a_val)} = {latex_expr(b_val)}$."
                     )},
                    {"stepNumber": 3, "title": "Add $a + b$",
                     "bodyLatex": f"$a + b = {latex_expr(a_val)} + {_p(b_val)} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: a={a_val}, b={b_val}, a+b={ans}.",
            },
        }


class M06DiffAbsTrigExpZero(BaseGenerator):
    """Tier 1 — JELET 2025 Q17 ((p=2,q=3) excluded; smooth c|rx|^3 omitted to keep all params active). Differentiability at x = 0."""
    unit_id = "M06"; subject_id = "MATH"; template = "diff_abs_trig_exp_zero"
    difficulty = "hard"; tags = ["differential-calculus", "differentiability"]

    def make(self, rng: SeededRNG):
        p = rng.choice([2, 3, 4, 5, 6])
        q = rng.choice([2, 3, 4, 5])
        if (p, q) == (2, 3):
            raise AssertionError("avoid verbatim official JELET 2025 Q17 (p=2, q=3)")
        a = rng.choice([-6, -4, -3, 2, 3, 4, 5, 6, 8])
        b_val = sp.Rational(-a * p, q)
        opts, correct = _distinct_opts(rng, b_val, [
            -b_val,
            sp.Rational(-a * q, p),
            sp.Rational(a * q, p),
            sp.Integer(-a),
        ])
        return {
            "stem": (
                f"If the function $f(x) = {a}|\\sin({p}x)| + b\\,e^{{|{q}x|}}$ "
                f"is differentiable at $x = 0$, then the value of $b$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("diff_abs_trig_exp_zero", a, p, q),
            "solution": {
                "conceptSummary": "Near $x = 0$, $|\\sin(px)| = p|x| + O(|x|^3)$ and $e^{|qx|} = 1 + q|x| + O(x^2)$. A corner $|x|$ disappears if and only if its net coefficient is $0$.",
                "steps": [
                    {"stepNumber": 1, "title": "Compute one-sided derivatives at $x = 0$",
                     "bodyLatex": (
                         f"For $x > 0$ near $0$: $f'(0^+) = {_p(a)}\\cdot {p} + {_coef(q, 'b')} = {a*p} + {_coef(q, 'b')}$. "
                         f"For $x < 0$ near $0$: $f'(0^-) = {-a*p} - {_coef(q, 'b')}$."
                     )},
                    {"stepNumber": 2, "title": "Equate $f'(0^+) = f'(0^-)$",
                     "bodyLatex": (
                         f"$2({a*p} + {_coef(q, 'b')}) = 0 \\implies b = {_frac_to_simp(-a*p, q, b_val)}$."
                     )},
                ],
                "verification_note": f"sympy: b = -a*p/q = {b_val}.",
            },
        }


class M06DiffModSumSlope(BaseGenerator):
    """Tier 1 — JELET 2024 Q36 & WBJEE 2025 Q37. Non-differentiability corner sum + derivative of sum c_i|x - r_i|."""
    unit_id = "M06"; subject_id = "MATH"; template = "diff_mod_sum_slope"
    difficulty = "medium"; tags = ["differential-calculus", "differentiability", "modulus"]

    def make(self, rng: SeededRNG):
        r1 = rng.choice([-4, -3, -2, -1, 0])
        r2 = r1 + rng.choice([2, 3, 4])
        r3 = r2 + rng.choice([2, 3, 4])
        c1 = rng.choice([1, 2, 3, 4])
        c2 = rng.choice([1, 2, 3, 4])
        c3 = rng.choice([1, 2, 3, 4])
        # Choose x0 strictly between r1 and r2, or strictly between r2 and r3
        if rng.choice([True, False]):
            x0 = r1 + 1
            slope = c1 - c2 - c3
            sign_desc = f"+{c1} - {c2} - {c3}"
        else:
            x0 = r2 + 1
            slope = c1 + c2 - c3
            sign_desc = f"+{c1} + {c2} - {c3}"
        corner_sum = r1 + r2 + r3
        ans = sp.Integer(corner_sum + slope)
        opts, correct = _distinct_opts(rng, ans, [
            sp.Integer(corner_sum - slope),
            sp.Integer(corner_sum + c1 + c2 + c3),
            sp.Integer(corner_sum + (c1 + c2 - c3 if x0 < r2 else c1 - c2 - c3)),
            sp.Integer(slope),
        ])
        t1 = (f"|{_shift_x(r1)}|" if c1 == 1 else f"{c1}|{_shift_x(r1)}|")
        t2 = (f"|{_shift_x(r2)}|" if c2 == 1 else f"{c2}|{_shift_x(r2)}|")
        t3 = (f"|{_shift_x(r3)}|" if c3 == 1 else f"{c3}|{_shift_x(r3)}|")
        return {
            "stem": (
                f"For $f(x) = {t1} + {t2} + {t3}$, let $S$ be the sum of all points where "
                f"$f$ is continuous but not differentiable. The value of $S + f'({x0})$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("diff_mod_sum_slope", c1, c2, c3, r1, r2, r3, x0),
            "solution": {
                "conceptSummary": "A positive linear combination $\\sum c_i |x - r_i|$ with distinct $r_i$ is continuous everywhere and fails to be differentiable precisely at the corners $x = r_i$.",
                "steps": [
                    {"stepNumber": 1, "title": "Locate corner points",
                     "bodyLatex": (
                         f"Corners are at $x = {r1}, {r2}, {r3}$ (each $c_i > 0$), so "
                         f"$S = {r1} + {_p(r2)} + {_p(r3)} = {corner_sum}$."
                     )},
                    {"stepNumber": 2, "title": "Evaluate $f'(" + str(x0) + ")$",
                     "bodyLatex": (
                         f"On the open interval containing $x = {x0}$, the signs of $(x - r_i)$ give "
                         f"$f'({x0}) = {sign_desc} = {slope}$."
                     )},
                    {"stepNumber": 3, "title": "Add $S + f'(" + str(x0) + ")$",
                     "bodyLatex": f"$S + f'({x0}) = {corner_sum} + {_p(slope)} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: S={corner_sum}, f'(x0)={slope}, sum={ans}.",
            },
        }


class M06DiffOscillatoryXpSin(BaseGenerator):
    """Tier 1 — JELET 2025 Q32. Least integer p so |x|^(p/m)*sin(1/x^k) is C^1 at x = 0."""
    unit_id = "M06"; subject_id = "MATH"; template = "diff_oscillatory_xp_sin"
    difficulty = "hard"; tags = ["differential-calculus", "differentiability", "oscillatory"]

    def make(self, rng: SeededRNG):
        m = rng.choice([2, 3, 4, 5])
        k = rng.choice([1, 2, 3, 4, 5])
        # f'(x) = (p/m)|x|^(p/m - 1)*sgn(x)*sin(x^(-k)) - k*|x|^(p/m)*x^(-k-1)*cos(x^(-k))
        # f' continuous at 0 iff p/m - k - 1 > 0 iff p > m*(k + 1) => least integer p = m*(k+1) + 1
        ans = sp.Integer(m * (k + 1) + 1)
        opts, correct = _distinct_opts(rng, ans, [
            sp.Integer(m * (k + 1)),
            sp.Integer(m * k + 1),
            sp.Integer(m + 1),
            sp.Integer(m * (k + 2) + 1),
        ])
        xk = "x" if k == 1 else f"x^{{{k}}}"
        return {
            "stem": (
                f"Let $f(x) = \\begin{{cases}} |x|^{{p/{m}}}\\sin\\!\\left(\\dfrac{{1}}{{{xk}}}\\right), "
                f"& x \\neq 0 \\\\ 0, & x = 0 \\end{{cases}}$. "
                f"What is the least integer $p$ for which $f$ is differentiable at $x = 0$ "
                f"and $f'(x)$ is continuous at $x = 0$?"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("diff_oscillatory_xp_sin", m, k),
            "solution": {
                "conceptSummary": "For $f(x) = |x|^{\\alpha}\\sin(x^{-k})$ ($x\\neq 0$), $f$ is continuous iff $\\alpha > 0$, differentiable at $0$ iff $\\alpha > 1$ (with $f'(0)=0$), and $f'$ is continuous at $0$ iff $\\alpha > k + 1$.",
                "steps": [
                    {"stepNumber": 1, "title": "Check differentiability at $0$",
                     "bodyLatex": (
                         f"$f'(0) = \\lim_{{x\\to 0}} \\frac{{|x|^{{p/{m}}}}}{{x}}\\sin(x^{{-{k}}})$ exists "
                         f"(and equals $0$) iff $p/{m} > 1$."
                     )},
                    {"stepNumber": 2, "title": "Require $\\lim_{x\\to 0} f'(x) = f'(0) = 0$",
                     "bodyLatex": (
                         f"For $x \\neq 0$, the dominant oscillating term in $f'(x)$ has amplitude "
                         f"${k}|x|^{{p/{m} - {k} - 1}}|\\cos(x^{{-{k}}})|$, which tends to $0$ iff "
                         f"$\\dfrac{{p}}{{{m}}} > {k + 1} \\iff p > {m*(k+1)}$."
                     )},
                    {"stepNumber": 3, "title": "Take the least integer $p$",
                     "bodyLatex": f"The smallest integer strictly exceeding ${m*(k+1)}$ is $p = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: m*(k+1) + 1 = {m}*({k}+1) + 1 = {ans}.",
            },
        }


# --------------------------------------------------------------------------- #
# Group D — 1st & 2nd Order Derivatives, Implicit, Parametric, Log, Inv-Trig,
#           Harmonic Invariant, Leibniz & n-th Derivatives (15)
# --------------------------------------------------------------------------- #
class M06DiffDifferenceQuotient(BaseGenerator):
    """Tier 1 — JELET 2024 Q15. Generalized difference quotient (f(a+p*h) - f(a-q*h)) / (r*h)."""
    unit_id = "M06"; subject_id = "MATH"; template = "diff_difference_quotient"
    difficulty = "easy"; tags = ["differential-calculus", "derivative", "first-principles"]

    def make(self, rng: SeededRNG):
        m = rng.choice([-6, -5, -4, -3, -2, 2, 3, 4, 5, 6, 7])
        p = rng.choice([1, 2, 3, 4, 5])
        q = rng.choice([1, 2, 3, 4, 5])
        r = rng.choice([1, 2, 3, 4])
        if (p, q, r) == (1, 1, 1):
            raise AssertionError("avoid bare textbook symmetric quotient without scaling")
        ans = sp.Rational(m * (p + q), r)
        opts, correct = _distinct_opts(rng, ans, [
            sp.Rational(m * (p - q), r) if p != q else sp.Rational(m * p, r),
            sp.Rational(m * p, r),
            -ans,
            sp.Integer(m * (p + q)) if r != 1 else sp.Rational(m * (p + q), 2),
        ])
        ph = "h" if p == 1 else f"{p}h"
        qh = "h" if q == 1 else f"{q}h"
        rh = "h" if r == 1 else f"{r}h"
        c_p = sp.Rational(p, r)
        c_q = sp.Rational(q, r)
        c_pq = sp.Rational(p + q, r)
        t_p = "" if c_p == 1 else f"{latex_expr(c_p)}\\cdot"
        t_q = "" if c_q == 1 else f"{latex_expr(c_q)}\\cdot"
        sum_coeff = f"({p} + {q})" if r == 1 else f"\\dfrac{{{p} + {q}}}{{{r}}}"
        return {
            "stem": (
                f"If $f$ is differentiable at $x = a$ with $f'(a) = {m}$, then "
                f"$\\lim_{{h\\to 0}}\\dfrac{{f(a + {ph}) - f(a - {qh})}}{{{rh}}}$ equals"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("diff_difference_quotient", m, p, q, r),
            "solution": {
                "conceptSummary": "Add and subtract $f(a)$ in the numerator and apply the derivative definition: $\\lim_{h\\to 0}\\dfrac{f(a+ph)-f(a-qh)}{rh} = \\dfrac{p+q}{r}f'(a)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Split around $f(a)$",
                     "bodyLatex": (
                         f"${t_p}\\dfrac{{f(a+{ph})-f(a)}}{{{ph}}} + "
                         f"{t_q}\\dfrac{{f(a-{qh})-f(a)}}{{-{qh}}} "
                         f"\\to {sum_coeff} f'(a)$."
                     )},
                    {"stepNumber": 2, "title": "Substitute $f'(a) = " + str(m) + "$",
                     "bodyLatex": f"${_mul1(c_pq, _p(m))} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: m*(p+q)/r = {ans}.",
            },
        }


class M06DiffFuncEqFirstPrin(BaseGenerator):
    """Tier 1 — JELET 2023 Q16. Functional equation f(x+y) = f(x) + f(y) + k*x*y."""
    unit_id = "M06"; subject_id = "MATH"; template = "diff_func_eq_first_prin"
    difficulty = "hard"; tags = ["differential-calculus", "derivative", "functional-equation"]

    def make(self, rng: SeededRNG):
        k = rng.choice([2, 3, 4, 5, 6, -2, -4])
        c = rng.choice([-4, -3, -2, 2, 3, 4, 5, 6])
        x0 = rng.choice([2, 3, 4, 5, 6])
        if (k * x0 * x0) % 2 != 0:
            x0 = rng.choice([2, 4, 6])
        x = sp.symbols("x")
        f_expr = c * x + sp.Rational(k, 2) * x**2
        ans = sp.simplify(f_expr.subs(x, x0))
        opts, correct = _distinct_opts(rng, ans, [
            sp.Integer(c * x0 + k * x0 * x0),
            sp.Integer(c * x0 + k * x0),
            sp.simplify(c * x0 - sp.Rational(k, 2) * x0**2),
            sp.Integer(c + k * x0),
        ])
        kxy = _signed_coef(k, "xy")
        return {
            "stem": (
                f"A differentiable function $f:\\mathbb{{R}}\\to\\mathbb{{R}}$ satisfies "
                f"$f(x + y) = f(x) + f(y){kxy}$ for all $x, y \\in \\mathbb{{R}}$, "
                f"$f(0) = 0$, and $\\lim_{{h\\to 0}}\\dfrac{{f(h)}}{{h}} = {c}$. "
                f"The value of $f({x0})$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("diff_func_eq_first_prin", k, c, x0),
            "solution": {
                "conceptSummary": "Apply the first-principles definition of $f'(x)$ to convert the functional equation into $f'(x) = f'(0) + kx$, then recover $f(x)$ using $f(0) = 0$.",
                "steps": [
                    {"stepNumber": 1, "title": "Differentiate from first principles",
                     "bodyLatex": (
                         f"$f'(x) = \\lim_{{h\\to 0}}\\dfrac{{f(x+h)-f(x)}}{{h}} "
                         f"= \\lim_{{h\\to 0}}\\left(\\dfrac{{f(h)}}{{h}}{_signed_coef(k, 'x')}\\right) "
                         f"= {c}{_signed_coef(k, 'x')}$."
                     )},
                    {"stepNumber": 2, "title": "Antidifferentiate with $f(0) = 0$",
                     "bodyLatex": (
                         f"$f(x) = {latex_expr(f_expr)}$ (constant is $0$ since $f(0) = 0$)."
                     )},
                    {"stepNumber": 3, "title": "Evaluate at $x = " + str(x0) + "$",
                     "bodyLatex": (
                         f"$f({x0}) = {c}\\cdot {x0} + \\dfrac{{{k}}}{{2}}\\cdot {x0}^2 = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: c*x0 + k*x0^2/2 = {ans}.",
            },
        }


class M06DiffQuotientRuleVal(BaseGenerator):
    """Tier 1 — WBJEE 2022 (WBJEE-SOLVED-213). Quotient rule derivative of (a*x + b)/(c*x + d) at x0."""
    unit_id = "M06"; subject_id = "MATH"; template = "diff_quotient_rule_val"
    difficulty = "easy"; tags = ["differential-calculus", "derivative", "quotient-rule"]

    def make(self, rng: SeededRNG):
        a = rng.choice([2, 3, 4, 5, -2, -3])
        b = rng.choice([-5, -3, -1, 1, 2, 4, 5])
        c = rng.choice([2, 3, 4])
        d = rng.choice([-5, -3, -1, 1, 2, 3, 5])
        x0 = rng.choice([-1, 1, 2, 3])
        det = a * d - b * c
        den0 = c * x0 + d
        if det == 0 or den0 == 0 or abs(den0) > 10:
            raise AssertionError("degenerate or oversized denominator")
        x = sp.symbols("x")
        f = (a * x + b) / (c * x + d)
        ans = sp.simplify(sp.diff(f, x).subs(x, x0))
        opts, correct = _distinct_opts(rng, ans, [
            -ans,
            sp.Rational(a * d + b * c, den0**2),
            sp.Rational(det, den0),
            sp.Rational(a, c),
        ])
        num_t = _lin_x(a, b)
        den_t = _lin_x(c, d)
        return {
            "stem": (
                f"For $f(x) = \\dfrac{{{num_t}}}{{{den_t}}}$, the value of "
                f"$f'({x0})$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("diff_quotient_rule_val", a, b, c, d, x0),
            "solution": {
                "conceptSummary": "Quotient rule for a Möbius function: $\\dfrac{d}{dx}\\left(\\dfrac{ax+b}{cx+d}\\right) = \\dfrac{ad - bc}{(cx+d)^2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the quotient rule",
                     "bodyLatex": (
                         f"$f'(x) = \\dfrac{{{a}({den_t}) - {c}({num_t})}}{{({den_t})^2}} "
                         f"= \\dfrac{{{det}}}{{({den_t})^2}}$."
                     )},
                    {"stepNumber": 2, "title": "Evaluate at $x = " + str(x0) + "$",
                     "bodyLatex": (
                         f"$f'({x0}) = \\dfrac{{{det}}}{{{_p(den0)}^2}} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: (a*d - b*c)/(c*x0 + d)^2 = {ans}.",
            },
        }


class M06DiffExpTrigSecond(BaseGenerator):
    """Tier 2 — canonical Math-F 2nd order derivatives & product rule. Second derivative at x = 0 of e^(a*x)*(p*cos(b*x) + q*sin(b*x))."""
    unit_id = "M06"; subject_id = "MATH"; template = "diff_exp_trig_second"
    difficulty = "medium"; tags = ["differential-calculus", "second-derivative", "product-rule"]

    def make(self, rng: SeededRNG):
        a = rng.choice([-3, -2, 2, 3, 4])
        b = rng.choice([2, 3, 4, 5])
        p = rng.choice([-3, -2, 2, 3, 4])
        q = rng.choice([-3, -2, 2, 3, 4])
        if a * a == b * b:
            raise AssertionError("keep a^2 - b^2 != 0")
        x = sp.symbols("x")
        y = sp.exp(a * x) * (p * sp.cos(b * x) + q * sp.sin(b * x))
        y1_0 = sp.simplify(sp.diff(y, x).subs(x, 0))
        ans = sp.simplify(sp.diff(y, x, 2).subs(x, 0))
        opts, correct = _distinct_opts(rng, ans, [
            sp.Integer(p * (a**2 + b**2) + 2 * a * b * q),
            sp.Integer(p * (a**2 - b**2) - 2 * a * b * q),
            sp.Integer(p * (a**2 - b**2) + a * b * q),
            y1_0,
        ])
        sin_bx = f"\\sin({b}x)"
        inner = f"{_coef(p, '')}\\cos({b}x){_signed_coef(q, sin_bx)}"
        c1_cos = a * p + b * q
        c1_sin = a * q - b * p
        y1_parts = []
        if c1_cos != 0:
            y1_parts.append(f"{_coef(c1_cos, '')}\\cos({b}x)")
        if c1_sin != 0:
            y1_parts.append(
                f"{_coef(c1_sin, '')}\\sin({b}x)"
                if not y1_parts
                else f"{_signed_coef(c1_sin, '')}\\sin({b}x)".lstrip()
            )
        y1_inner = " ".join(y1_parts) if y1_parts else "0"
        return {
            "stem": (
                f"If $y = e^{{{a}x}}\\left({inner}\\right)$, then "
                f"$\\left.\\dfrac{{d^{{2}}y}}{{dx^{{2}}}}\\right|_{{x=0}}$ equals"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("diff_exp_trig_second", a, b, p, q),
            "solution": {
                "conceptSummary": (
                    "For $y = e^{ax}(p\\cos(bx) + q\\sin(bx))$, apply the product rule twice "
                    "(or the ODE $y'' - 2ay' + (a^2 + b^2)y = 0$) to obtain $y''(0) = p(a^2 - b^2) + 2abq$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "First derivative at $x = 0$",
                     "bodyLatex": (
                         f"$y'(x) = e^{{{a}x}}\\bigl[{y1_inner}\\bigr]$, "
                         f"so $y'(0) = {latex_expr(y1_0)}$."
                     )},
                    {"stepNumber": 2, "title": "Second derivative at $x = 0$",
                     "bodyLatex": (
                         f"Differentiating once more and setting $x = 0$ "
                         f"(matching $a={a}, b={b}, p={p}, q={q}$): "
                         f"$y''(0) = {_p(p)}({a**2} - {b**2}) + 2\\cdot {_p(a)}\\cdot {b}\\cdot {_p(q)} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: y''(0) = {ans}.",
            },
        }


class M06DiffImplicitCurveSlope(BaseGenerator):
    """Tier 2 — canonical Math-F implicit differentiation; M06.json sec. 2. Implicit slope of a*x^2 + b*x*y + c*y^2 = k at (x0, y0)."""
    unit_id = "M06"; subject_id = "MATH"; template = "diff_implicit_curve_slope"
    difficulty = "medium"; tags = ["differential-calculus", "derivative", "implicit"]

    def make(self, rng: SeededRNG):
        a = rng.choice([1, 2, 3, 4])
        b = rng.choice([-4, -3, -2, 2, 3, 4])
        c = rng.choice([1, 2, 3, 4])
        x0 = rng.choice([-2, -1, 1, 2, 3])
        y0 = rng.choice([-2, -1, 1, 2, 3])
        k = a * x0**2 + b * x0 * y0 + c * y0**2
        num = 2 * a * x0 + b * y0
        den = b * x0 + 2 * c * y0
        if num == 0 or den == 0 or k == 0:
            raise AssertionError("degenerate slope or zero constant")
        ans = sp.Rational(-num, den)
        opts, correct = _distinct_opts(rng, ans, [
            -ans,
            sp.Rational(-den, num),
            sp.Rational(-(a * x0 + b * y0), b * x0 + c * y0) if (b * x0 + c * y0) != 0 else ans + 1,
            sp.Rational(-(2 * a * x0 - b * y0), den),
        ])
        ax2 = "x^{2}" if a == 1 else f"{a}x^{{2}}"
        bxy = _signed_coef(b, "xy")
        cy2 = _signed_coef(c, "y^{2}")
        return {
            "stem": (
                f"For the implicit curve ${ax2}{bxy}{cy2} = {k}$, the value of "
                f"$\\dfrac{{dy}}{{dx}}$ at the point $({x0}, {y0})$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("diff_implicit_curve_slope", a, b, c, x0, y0),
            "solution": {
                "conceptSummary": "Differentiate term by term w.r.t. $x$ using the product rule on $bxy$ and chain rule on $cy^2$: $\\dfrac{dy}{dx} = -\\dfrac{2ax + by}{bx + 2cy}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Differentiate implicitly w.r.t. $x$",
                     "bodyLatex": (
                         f"${2*a}x{_signed_coef(b, '')}\\left(y + x\\dfrac{{dy}}{{dx}}\\right) "
                         f"+ {2*c}y\\dfrac{{dy}}{{dx}} = 0$."
                     )},
                    {"stepNumber": 2, "title": f"Solve and substitute $({x0}, {y0})$",
                     "bodyLatex": (
                         f"$\\dfrac{{dy}}{{dx}} = -\\dfrac{{{2*a}\\cdot {_p(x0)}{_signed_coef(b, '')}\\cdot {_p(y0)}}}"
                         f"{{{b}\\cdot {_p(x0)} + {2*c}\\cdot {_p(y0)}}} "
                         f"= -\\dfrac{{{num}}}{{{den}}} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: -(2*a*x0 + b*y0)/(b*x0 + 2*c*y0) = {ans} (k={k}).",
            },
        }


class M06DiffImplicitModSlope(BaseGenerator):
    """Tier 1 — JELET 2022 Q36 (primitive gcd=1 & (1,1,2) excluded). Piecewise implicit modulus p*x + q*|y| = r*y."""
    unit_id = "M06"; subject_id = "MATH"; template = "diff_implicit_mod_slope"
    difficulty = "hard"; tags = ["differential-calculus", "derivative", "modulus"]

    def make(self, rng: SeededRNG):
        p = rng.choice([1, 2, 3, 4, 5])
        q = rng.choice([1, 2, 3, 4])
        r = q + rng.choice([1, 2, 3, 4])
        if math.gcd(math.gcd(p, q), r) != 1 or (p, q, r) == (1, 1, 2):
            raise AssertionError("require primitive (p, q, r) and avoid official JELET 2022 Q36 (x + |y| = 2y)")
        m_pos = sp.Rational(p, r - q)
        m_neg = sp.Rational(p, r + q)
        ans = sp.simplify(m_pos - m_neg)
        opts, correct = _distinct_opts(rng, ans, [
            m_pos + m_neg,
            -ans,
            m_pos,
            sp.Rational(p * q, r * r - q * q),
        ])
        px_t = "x" if p == 1 else f"{p}x"
        qy_t = "|y|" if q == 1 else f"{q}|y|"
        return {
            "stem": (
                f"The relation ${px_t} + {qy_t} = {r}y$ defines $y$ uniquely as a function "
                f"of $x \\in \\mathbb{{R}}$. The value of $y'(1) - y'(-1)$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("diff_implicit_mod_slope", p, q, r),
            "solution": {
                "conceptSummary": "Since $r > q > 0$, $y$ and $x$ share the same sign; split $|y|$ into $y \\ge 0$ and $y < 0$ to obtain two linear branches meeting at the origin.",
                "steps": [
                    {"stepNumber": 1, "title": "Split into $x \\ge 0$ and $x < 0$ branches",
                     "bodyLatex": (
                         f"For $y \\ge 0$ ($x \\ge 0$): ${px_t} = ({r} - {q})y \\implies y = "
                         f"{'x' if m_pos == 1 else latex_expr(m_pos) + 'x'}$. "
                         f"For $y < 0$ ($x < 0$): ${px_t} = ({r} + {q})y \\implies y = "
                         f"{'x' if m_neg == 1 else latex_expr(m_neg) + 'x'}$."
                     )},
                    {"stepNumber": 2, "title": "Subtract the slopes at $x = 1$ and $x = -1$",
                     "bodyLatex": (
                         f"$y'(1) - y'(-1) = {latex_expr(m_pos)} - {latex_expr(m_neg)} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: p/(r-q) - p/(r+q) = 2*p*q/(r^2-q^2) = {ans}.",
            },
        }


class M06DiffParametricFirst(BaseGenerator):
    """Tier 2 — canonical Math-F parametric differentiation; M06.json SF06 & MCQ04. First derivative dy/dx of parametric curve."""
    unit_id = "M06"; subject_id = "MATH"; template = "diff_parametric_first"
    difficulty = "easy"; tags = ["differential-calculus", "derivative", "parametric"]

    def make(self, rng: SeededRNG):
        a = rng.choice([1, 2, 3, 4])
        b = rng.choice([-4, -3, -2, 2, 3, 4])
        c = rng.choice([1, 2, 3])
        d = rng.choice([-5, -3, -2, 2, 3, 5])
        t0 = rng.choice([-2, -1, 1, 2])
        t = sp.symbols("t")
        xt = a * t**2 + b * t
        yt = c * t**3 + d * t
        dx = sp.diff(xt, t).subs(t, t0)
        dy = sp.diff(yt, t).subs(t, t0)
        if dx == 0 or dy == 0:
            raise AssertionError("vertical or horizontal tangent")
        ans = sp.Rational(dy, dx)
        opts, correct = _distinct_opts(rng, ans, [
            sp.Rational(dx, dy),
            -ans,
            sp.Rational(yt.subs(t, t0), xt.subs(t, t0)) if xt.subs(t, t0) != 0 else ans + 1,
            sp.Rational(c * t0**2 + d, a * t0 + b) if (a * t0 + b) != 0 else ans - 1,
        ])
        x_tex = f"{'t^{2}' if a == 1 else f'{a}t^{{2}}'}{_signed_coef(b, 't')}"
        y_tex = f"{'t^{3}' if c == 1 else f'{c}t^{{3}}'}{_signed_coef(d, 't')}"
        return {
            "stem": (
                f"For the parametric curve $x = {x_tex}$, $y = {y_tex}$, "
                f"find $\\dfrac{{dy}}{{dx}}$ at $t = {t0}$."
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("diff_parametric_first", a, b, c, d, t0),
            "solution": {
                "conceptSummary": "Parametric chain rule: $\\dfrac{dy}{dx} = \\dfrac{dy/dt}{dx/dt}$ whenever $\\dfrac{dx}{dt} \\neq 0$.",
                "steps": [
                    {"stepNumber": 1, "title": "Differentiate $x(t)$ and $y(t)$ w.r.t. $t$",
                     "bodyLatex": (
                         f"$\\dfrac{{dx}}{{dt}} = {2*a}t{_signed_const(b)} \\Big|_{{t={t0}}} = {dx}$, and "
                         f"$\\dfrac{{dy}}{{dt}} = {3*c}t^2{_signed_const(d)} \\Big|_{{t={t0}}} = {dy}$."
                     )},
                    {"stepNumber": 2, "title": "Take the ratio",
                     "bodyLatex": f"$\\dfrac{{dy}}{{dx}} = {_frac_to_simp(dy, dx, ans)}$."},
                ],
                "verification_note": f"sympy: dy/dx at t={t0} is {dy}/{dx} = {ans}.",
            },
        }


class M06DiffParametricSecond(BaseGenerator):
    """Tier 2 — canonical Math-F 2nd order parametric derivative; M06.json F02, EX02 & MCQ05. Second derivative d^2y/dx^2 at t0."""
    unit_id = "M06"; subject_id = "MATH"; template = "diff_parametric_second"
    difficulty = "hard"; tags = ["differential-calculus", "second-derivative", "parametric"]

    def make(self, rng: SeededRNG):
        a = rng.choice([1, 2, 3])
        b = rng.choice([1, 2, 3, 4])
        c = rng.choice([-6, -4, -3, -2, 2, 3, 4, 6])
        t0 = rng.choice([1, 2, -1, -2])
        t = sp.symbols("t")
        xt = a * t**2
        yt = b * t**3 + c * t
        dxdt = sp.diff(xt, t)
        dydt = sp.diff(yt, t)
        dydx = dydt / dxdt
        d2y = sp.simplify(sp.diff(dydx, t) / dxdt)
        ans = sp.simplify(d2y.subs(t, t0))
        if ans == 0:
            raise AssertionError("zero second derivative")
        trap_ratio = sp.simplify((sp.diff(yt, t, 2) / sp.diff(xt, t, 2)).subs(t, t0))
        trap_no_div = sp.simplify(sp.diff(dydx, t).subs(t, t0))
        opts, correct = _distinct_opts(rng, ans, [
            trap_ratio,
            trap_no_div,
            -ans,
            sp.Rational(3 * b * t0**2 + c, 4 * a**2 * t0**3),
        ])
        x_tex = "t^{2}" if a == 1 else f"{a}t^{{2}}"
        y_tex = f"{'t^{3}' if b == 1 else f'{b}t^{{3}}'}{_signed_coef(c, 't')}"
        c_lin = sp.Rational(3 * b, 2 * a)
        c_inv = sp.Rational(abs(c), 2 * a)
        lin_term = "t" if c_lin == 1 else f"{latex_expr(c_lin)}t"
        inv_term = "t^{-1}" if c_inv == 1 else f"{latex_expr(c_inv)}t^{{-1}}"
        inv_sgn = " + " if c > 0 else " - "
        num_t0 = 3 * b * t0 * t0 - c
        den_t0 = 4 * a * a * (t0 ** 3)
        return {
            "stem": (
                f"If $x = {x_tex}$ and $y = {y_tex}$, then the value of "
                f"$\\dfrac{{d^{{2}}y}}{{dx^{{2}}}}$ at $t = {t0}$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("diff_parametric_second", a, b, c, t0),
            "solution": {
                "conceptSummary": "Never divide $\\ddot{y}$ by $\\ddot{x}$! Use $\\dfrac{d^2y}{dx^2} = \\dfrac{d}{dt}\\!\\left(\\dfrac{dy}{dx}\\right) \\cdot \\dfrac{1}{dx/dt} = \\dfrac{\\dot{x}\\ddot{y} - \\dot{y}\\ddot{x}}{\\dot{x}^3}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Compute $dy/dx$",
                     "bodyLatex": (
                         f"$\\dot{{x}} = {2*a}t$, $\\dot{{y}} = {3*b}t^2{_signed_const(c)}$, so "
                         f"$\\dfrac{{dy}}{{dx}} = {lin_term}{inv_sgn}{inv_term}$."
                     )},
                    {"stepNumber": 2, "title": "Differentiate w.r.t. $t$ and divide by $\\dot{x} = " + str(2*a) + "t$",
                     "bodyLatex": (
                         f"$\\dfrac{{d^2y}}{{dx^2}} = \\dfrac{{1}}{{{2*a}t}}\\cdot"
                         f"\\dfrac{{{3*b}t^2{_signed_const(-c)}}}{{{2*a}t^2}} "
                         f"= \\dfrac{{{3*b}t^2{_signed_const(-c)}}}{{{4*a*a}t^3}}$."
                     )},
                    {"stepNumber": 3, "title": "Substitute $t = " + str(t0) + "$",
                     "bodyLatex": (
                         f"$\\left.\\dfrac{{d^2y}}{{dx^2}}\\right|_{{t={t0}}} = "
                         f"{_frac_to_simp(num_t0, den_t0, ans)}$."
                     )},
                ],
                "verification_note": f"sympy: (3*b*t0^2 - c)/(4*a^2*t0^3) = {ans}.",
            },
        }


class M06DiffLogarithmicPower(BaseGenerator):
    """Tier 1 — WBJEE 2024 (WBJEE-SOLVED-251); M06.json F02 & MCQ06. Logarithmic differentiation of (x/k)^(a*x^2 + b*x) at x = k."""
    unit_id = "M06"; subject_id = "MATH"; template = "diff_logarithmic_power"
    difficulty = "medium"; tags = ["differential-calculus", "derivative", "logarithmic-diff"]

    def make(self, rng: SeededRNG):
        k = rng.choice([2, 3, 4, 5])
        a = rng.choice([1, 2, 3, 4])
        b = rng.choice([-5, -3, -2, 1, 2, 3, 4, 5])
        x = sp.symbols("x", positive=True)
        y = (x / sp.Integer(k))**(a * x**2 + b * x)
        ans = sp.simplify(sp.diff(y, x).subs(x, k))
        if ans == 0:
            raise AssertionError("zero derivative")
        opts, correct = _distinct_opts(rng, ans, [
            sp.Integer(a * k**2 + b * k),
            sp.Integer(2 * a * k + b),
            sp.Rational(a * k + b, k),
            -ans,
        ])
        exp_t = f"{'x^{2}' if a == 1 else f'{a}x^{{2}}'}{_signed_coef(b, 'x')}"
        return {
            "stem": (
                f"For $x > 0$, let $y = \\left(\\dfrac{{x}}{{{k}}}\\right)^{{{exp_t}}}$. "
                f"The value of $\\left.\\dfrac{{dy}}{{dx}}\\right|_{{x={k}}}$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("diff_logarithmic_power", k, a, b),
            "solution": {
                "conceptSummary": "For variable base and exponent $y = u^v$, take $\\ln y = v\\ln u$ and differentiate: $y' = u^v\\left(v'\\ln u + \\dfrac{v u'}{u}\\right)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Take natural logarithm and differentiate",
                     "bodyLatex": (
                         f"$\\ln y = ({exp_t})\\ln\\!\\left(\\dfrac{{x}}{{{k}}}\\right) \\implies "
                         f"\\dfrac{{y'}}{{y}} = ({2*a}x{_signed_const(b)})\\ln\\!\\left(\\dfrac{{x}}{{{k}}}\\right) "
                         f"+ \\dfrac{{{exp_t}}}{{x}}$."
                     )},
                    {"stepNumber": 2, "title": "Substitute $x = " + str(k) + "$",
                     "bodyLatex": (
                         f"At $x = {k}$, $y = 1$ and $\\ln 1 = 0$, so "
                         f"$y'({k}) = {a}\\cdot {k}{_signed_const(b)} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: y'(k) = a*k + b = {ans}.",
            },
        }


class M06DiffLogTrigRatio(BaseGenerator):
    """Tier 1 — JELET 2026 Q10 (coprime a, b). Derivative of ln((a + b*tan(theta))/(a - b*tan(theta))) at pi/4."""
    unit_id = "M06"; subject_id = "MATH"; template = "diff_log_trig_ratio"
    difficulty = "hard"; tags = ["differential-calculus", "derivative", "logarithmic-diff"]

    def make(self, rng: SeededRNG):
        b = rng.choice([1, 2, 3, 4, 5])
        a = b + rng.choice([1, 2, 3, 4, 5])
        if math.gcd(a, b) != 1:
            raise AssertionError("keep ratio (a + b*tan)/(a - b*tan) in lowest terms")
        th = sp.symbols("th", real=True)
        phi = sp.log((a + b * sp.tan(th)) / (a - b * sp.tan(th)))
        ans = sp.simplify(sp.diff(phi, th).subs(th, sp.pi / 4))
        opts, correct = _distinct_opts(rng, ans, [
            sp.Rational(2 * a * b, a**2 - b**2),
            sp.Rational(4 * a * b, a**2 + b**2),
            -ans,
            sp.Rational(2 * (a**2 + b**2), a**2 - b**2),
        ])
        btan = "\\tan\\theta" if b == 1 else f"{b}\\tan\\theta"
        bsec2 = "\\sec^2\\theta" if b == 1 else f"{b}\\sec^2\\theta"
        b2tan2 = "\\tan^2\\theta" if b == 1 else f"{b*b}\\tan^2\\theta"
        return {
            "stem": (
                f"If $\\phi(\\theta) = \\ln\\!\\left(\\dfrac{{{a} + {btan}}}{{{a} - {btan}}}\\right)$, "
                f"then $\\phi'\\!\\left(\\dfrac{{\\pi}}{{4}}\\right)$ equals"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("diff_log_trig_ratio", a, b),
            "solution": {
                "conceptSummary": "Split $\\ln(u/v) = \\ln u - \\ln v$ before differentiating, then substitute $\\tan(\\pi/4) = 1$ and $\\sec^2(\\pi/4) = 2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Differentiate after splitting the log",
                     "bodyLatex": (
                         f"$\\phi'(\\theta) = \\dfrac{{{bsec2}}}{{{a} + {btan}}} "
                         f"+ \\dfrac{{{bsec2}}}{{{a} - {btan}}} "
                         f"= \\dfrac{{{2*a*b}\\sec^2\\theta}}{{{a*a} - {b2tan2}}}$."
                     )},
                    {"stepNumber": 2, "title": "Evaluate at $\\theta = \\pi/4$",
                     "bodyLatex": (
                         f"$\\phi'(\\pi/4) = \\dfrac{{{2*a*b}\\cdot 2}}{{{a*a} - {b*b}}} "
                         f"= {_frac_to_simp(4*a*b, a*a - b*b, ans)}$."
                     )},
                ],
                "verification_note": f"sympy: 4*a*b/(a^2 - b^2) = {ans}.",
            },
        }


class M06DiffArctanTelescope(BaseGenerator):
    """Tier 1 — JELET 2025 Q12 (x0 > 0). Telescoping arctan series derivative."""
    unit_id = "M06"; subject_id = "MATH"; template = "diff_arctan_telescope"
    difficulty = "hard"; tags = ["differential-calculus", "derivative", "inverse-trig"]

    def make(self, rng: SeededRNG):
        n = rng.choice([3, 4, 5, 6, 7])
        x0 = rng.choice([1, 2, 3, 4])  # non-zero x0 (distinct from official JELET 2025 Q12 at x=0)
        ans = _sym_diff_arctan_tele(n, x0)
        t_end = sp.Rational(1, 1 + (x0 + n)**2)
        t_start = sp.Rational(1, 1 + x0**2)
        opts, correct = _distinct_opts(rng, ans, [
            -ans,
            t_end + t_start,
            sp.Rational(1, 1 + (x0 + n - 1)**2) - t_start,
            t_end,
        ])
        return {
            "stem": (
                f"For $x > 0$, let "
                f"$y = \\sum_{{k=0}}^{{{n - 1}}} "
                f"\\tan^{{-1}}\\!\\left(\\dfrac{{1}}{{1 + (x+k)(x+k+1)}}\\right)$. "
                f"The value of $\\left.\\dfrac{{dy}}{{dx}}\\right|_{{x={x0}}}$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("diff_arctan_telescope", n, x0),
            "solution": {
                "conceptSummary": "For $u, v > 0$, $\\tan^{-1}\\!\\left(\\dfrac{u - v}{1 + uv}\\right) = \\tan^{-1} u - \\tan^{-1} v$; here $u = x+k+1$, $v = x+k$ telescopes the entire sum.",
                "steps": [
                    {"stepNumber": 1, "title": "Telescope the sum",
                     "bodyLatex": (
                         f"Each term splits as $\\tan^{{-1}}(x+k+1) - \\tan^{{-1}}(x+k)$, so "
                         f"$y = \\tan^{{-1}}(x + {n}) - \\tan^{{-1}}(x)$."
                     )},
                    {"stepNumber": 2, "title": "Differentiate and evaluate at $x = " + str(x0) + "$",
                     "bodyLatex": (
                         f"$\\dfrac{{dy}}{{dx}} = \\dfrac{{1}}{{1 + (x+{n})^2}} - \\dfrac{{1}}{{1 + x^2}} "
                         f"\\implies y'({x0}) = {latex_expr(t_end)} - {latex_expr(t_start)} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: 1/(1+(x0+n)^2) - 1/(1+x0^2) = {ans}.",
            },
        }


class M06DiffHarmonicLinearH(BaseGenerator):
    """Tier 1 — JELET 2022 Q14 & 2026 Q7. Harmonic invariant f'' = -W*f, h' = W*f^2 + (f')^2 => h linear."""
    unit_id = "M06"; subject_id = "MATH"; template = "diff_harmonic_linear_h"
    difficulty = "medium"; tags = ["differential-calculus", "second-derivative", "invariant"]

    def make(self, rng: SeededRNG):
        w = rng.choice([2, 3, 4])
        big_w = w * w
        p = rng.choice([1, 2, 3])
        q = rng.choice([1, 2, 3, 4])
        x1 = rng.choice([1, 2, 3])
        x2 = x1 + rng.choice([2, 3, 4])
        y1 = rng.choice([-5, -2, 3, 5, 7, 10])
        slope = big_w * p * p + q * q
        ans = sp.Integer(y1 + slope * (x2 - x1))
        opts, correct = _distinct_opts(rng, ans, [
            sp.Integer(y1 + (p * p + q * q) * (x2 - x1)),
            sp.Integer(y1 + slope * x2),
            sp.Integer(y1 - slope * (x2 - x1)),
            sp.Integer(y1),
        ])
        return {
            "stem": (
                f"A twice-differentiable function $f$ satisfies $f''(x) = -{big_w}f(x)$ "
                f"for all $x \\in \\mathbb{{R}}$, with $f(0) = {p}$ and $f'(0) = {q}$. "
                f"Let $g(x) = f'(x)$ and let $h$ satisfy $h'(x) = {big_w}[f(x)]^{{2}} + [g(x)]^{{2}}$. "
                f"If $h({x1}) = {y1}$, then $h({x2})$ equals"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("diff_harmonic_linear_h", big_w, p, q, x1, y1, x2),
            "solution": {
                "conceptSummary": "Differentiating $h'(x) = W f^2 + (f')^2$ gives $h''(x) = 2f'(Wf + f'') = 0$, so $h'(x)$ is constant and $h(x)$ is linear.",
                "steps": [
                    {"stepNumber": 1, "title": "Prove $h'(x)$ is constant",
                     "bodyLatex": (
                         f"$h''(x) = 2\\cdot {big_w} f(x)f'(x) + 2f'(x)f''(x) "
                         f"= 2f'(x)\\bigl({big_w}f(x) - {big_w}f(x)\\bigr) = 0$."
                     )},
                    {"stepNumber": 2, "title": "Evaluate the constant slope at $x = 0$",
                     "bodyLatex": (
                         f"$h'(x) = h'(0) = {big_w}\\cdot {p}^2 + {q}^2 = {slope}$."
                     )},
                    {"stepNumber": 3, "title": "Compute $h(" + str(x2) + ")$",
                     "bodyLatex": (
                         f"$h({x2}) = h({x1}) + {slope}({x2} - {x1}) "
                         f"= {y1} + {slope * (x2 - x1)} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: y1 + (W*p^2 + q^2)*(x2 - x1) = {ans}.",
            },
        }


class M06DiffInvTrigRational(BaseGenerator):
    """Tier 1 — JELET Legacy 2021 B.Sc. Q86. Derivative of arctan(2*a*x / (1 - a^2*x^2)) at x = 1/m (|a/m| < 1)."""
    unit_id = "M06"; subject_id = "MATH"; template = "diff_inv_trig_rational"
    difficulty = "medium"; tags = ["differential-calculus", "derivative", "inverse-trig"]

    def make(self, rng: SeededRNG):
        a = rng.choice([1, 2, 3, 4])
        m = a + rng.choice([1, 2, 3, 4])
        x = sp.symbols("x", real=True)
        y = sp.atan(2 * a * x / (1 - a**2 * x**2))
        ans = sp.simplify(sp.diff(y, x).subs(x, sp.Rational(1, m)))
        opts, correct = _distinct_opts(rng, ans, [
            sp.Rational(a * m**2, m**2 + a**2),
            sp.Rational(2 * a * m**2, m**2 - a**2),
            sp.Rational(2 * m**2, m**2 + a**2),
            -ans,
        ])
        a2x2 = "x^{2}" if a == 1 else f"{a*a}x^{{2}}"
        ax_t = "x" if a == 1 else f"{a}x"
        return {
            "stem": (
                f"For $|{ax_t}| < 1$, let "
                f"$y = \\tan^{{-1}}\\!\\left(\\dfrac{{{2*a}x}}{{1 - {a2x2}}}\\right)$. "
                f"The value of $\\dfrac{{dy}}{{dx}}$ at $x = \\dfrac{{1}}{{{m}}}$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("diff_inv_trig_rational", a, m),
            "solution": {
                "conceptSummary": "Substitute $ax = \\tan\\theta$ with $|\\theta| < \\pi/4$: $\\tan^{-1}\\!\\left(\\dfrac{2ax}{1 - a^2x^2}\\right) = 2\\tan^{-1}(ax)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Simplify via double-angle substitution",
                     "bodyLatex": (
                         f"Since $|{ax_t}| < 1$, $y = 2\\tan^{{-1}}({ax_t})$, so "
                         f"$\\dfrac{{dy}}{{dx}} = \\dfrac{{{2*a}}}{{1 + {a2x2}}}$."
                     )},
                    {"stepNumber": 2, "title": "Evaluate at $x = 1/" + str(m) + "$",
                     "bodyLatex": (
                         f"$\\dfrac{{{2*a}}}{{1 + {a*a}/{m*m}}} = {_frac_to_simp(2*a*m*m, m*m + a*a, ans)}$."
                     )},
                ],
                "verification_note": f"sympy: 2*a*m^2/(m^2 + a^2) = {ans}.",
            },
        }


class M06DiffLeibnizNthZero(BaseGenerator):
    """Tier 2 — canonical Math-F Leibniz theorem; M06.json F03, SF11 & MCQ10. n-th derivative at x = 0 of (p*x^2 + q*x)*e^(a*x)."""
    unit_id = "M06"; subject_id = "MATH"; template = "diff_leibniz_nth_zero"
    difficulty = "medium"; tags = ["differential-calculus", "successive-diff", "leibniz"]

    def make(self, rng: SeededRNG):
        p = rng.choice([1, 2, 3, -2])
        q = rng.choice([-3, -2, 1, 2, 3, 4])
        a = rng.choice([2, 3, -2])
        n = rng.choice([3, 4, 5])
        if a == 3 and n == 5:
            n = 4  # keep numbers crisp
        x = sp.symbols("x")
        f = (p * x**2 + q * x) * sp.exp(a * x)
        ans = sp.simplify(sp.diff(f, x, n).subs(x, 0))
        if ans == 0:
            raise AssertionError("zero n-th derivative")
        t1 = n * (n - 1) * p * (a**(n - 2))
        t2 = n * q * (a**(n - 1))
        opts, correct = _distinct_opts(rng, ans, [
            sp.Integer(t1),
            sp.Integer(t1 // 2 + t2),
            sp.Integer(t1 - t2),
            -ans,
        ])
        poly_t = f"{_coef(p, 'x^{2}')}{_signed_coef(q, 'x')}"
        return {
            "stem": (
                f"If $f(x) = ({poly_t})e^{{{a}x}}$, then the ${n}$-th derivative "
                f"at the origin, $f^{{({n})}}(0)$, equals"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("diff_leibniz_nth_zero", p, q, a, n),
            "solution": {
                "conceptSummary": "Leibniz rule: $(uv)^{(n)} = \\sum_{r=0}^{n}\\binom{n}{r} u^{(r)} v^{(n-r)}$; for $u(x) = px^2 + qx$, only $r = 1, 2$ are non-zero at $x = 0$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply Leibniz theorem at $x = 0$",
                     "bodyLatex": (
                         f"With $u(x) = {poly_t}$ and $v(x) = e^{{{a}x}}$: "
                         f"$u(0) = 0$, $u'(0) = {q}$, $u''(0) = {2*p}$, and $v^{{(k)}}(0) = {_p(a)}^k$."
                     )},
                    {"stepNumber": 2, "title": "Sum the surviving terms ($r = 1, 2$)",
                     "bodyLatex": (
                         f"$f^{{({n})}}(0) = \\binom{{{n}}}{{1}}\\cdot {_mul1(q, f'{_p(a)}^{{{n-1}}}')} "
                         f"+ \\binom{{{n}}}{{2}}\\cdot {_p(2*p)}\\cdot {_p(a)}^{{{n-2}}} "
                         f"= {t2} + {_p(t1)} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: diff(f, x, {n}) at 0 = {ans}.",
            },
        }


class M06DiffNthTrigZero(BaseGenerator):
    """Tier 1 — JELET Legacy 2021 B.Sc. Q73; M06.json MCQ09. Odd n-th derivative at x = 0 of p*sin(a*x) + q*sin(b*x)."""
    unit_id = "M06"; subject_id = "MATH"; template = "diff_nth_trig_zero"
    difficulty = "medium"; tags = ["differential-calculus", "successive-diff", "trigonometric"]

    def make(self, rng: SeededRNG):
        a = rng.choice([2, 3, 4])
        b = rng.choice([1, 2, 3, 4])
        if a == b:
            raise AssertionError("distinct frequencies required")
        p = rng.choice([-3, -2, 2, 3, 4])
        q = rng.choice([-3, -2, 2, 3, 4])
        n = rng.choice([3, 5])
        if n == 5 and max(a, b) == 4:
            n = 3
        x = sp.symbols("x")
        y = p * sp.sin(a * x) + q * sp.sin(b * x)
        ans = sp.simplify(sp.diff(y, x, n).subs(x, 0))
        if ans == 0:
            raise AssertionError("zero derivative")
        sgn = (-1)**((n - 1) // 2)
        opts, correct = _distinct_opts(rng, ans, [
            -ans,
            sp.Integer(sgn * (p * a**(n - 1) + q * b**(n - 1))),
            sp.Integer(sgn * (p * a**n - q * b**n)),
            sp.Integer(p * a + q * b),
        ])
        ax_t = f"{a}x"
        bx_t = "x" if b == 1 else f"{b}x"
        sin_bx = f"\\sin({bx_t})"
        return {
            "stem": (
                f"If $y = {_coef(p, '')}\\sin({ax_t}){_signed_coef(q, sin_bx)}$, "
                f"then $\\left.\\dfrac{{d^{{{n}}}y}}{{dx^{{{n}}}}}\\right|_{{x=0}}$ equals"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("diff_nth_trig_zero", n, tuple(sorted([(a, p), (b, q)]))),
            "solution": {
                "conceptSummary": "Standard $n$-th derivative shift: $\\dfrac{d^n}{dx^n}\\sin(kx) = k^n\\sin\\!\\left(kx + \\dfrac{n\\pi}{2}\\right)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the phase-shift formula at $x = 0$",
                     "bodyLatex": (
                         f"Since $\\sin\\!\\left(\\dfrac{{{n}\\pi}}{{2}}\\right) = {sgn}$, "
                         f"$y^{{({n})}}(0) = {'' if sgn == 1 else '-'}\\bigl({_p(p)}\\cdot {a}^{{{n}}} + {_p(q)}\\cdot {b}^{{{n}}}\\bigr)$."
                     )},
                    {"stepNumber": 2, "title": "Compute the integer value",
                     "bodyLatex": (
                         f"$y^{{({n})}}(0) = {'' if sgn == 1 else '-'}({p * a**n}{_signed_const(q * b**n)}) = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: diff(y, x, {n}) at 0 = {ans}.",
            },
        }


# --------------------------------------------------------------------------- #
# Group E — Rolle's Theorem & Lagrange's Mean Value Theorem (5)
# --------------------------------------------------------------------------- #
class M06MvtRollePower(BaseGenerator):
    """Tier 2 — canonical Math-F Rolle's theorem; M06.json MCQ07. Rolle point c for (x - a)^m * (x - b)^n on [a, b]."""
    unit_id = "M06"; subject_id = "MATH"; template = "mvt_rolle_power"
    difficulty = "medium"; tags = ["differential-calculus", "rolles-theorem"]

    def make(self, rng: SeededRNG):
        a = rng.choice([-4, -3, -2, -1, 1, 2])
        b = a + rng.choice([2, 3, 4, 5, 6])
        m = rng.choice([1, 2, 3, 4])
        n = rng.choice([1, 2, 3, 4])
        if m == n or b == 0:
            raise AssertionError("keep m != n so midpoint trap differs from Rolle c")
        x = sp.symbols("x")
        f = (x - a)**m * (x - b)**n
        roots = [rt for rt in sp.solve(sp.diff(f, x), x) if a < rt < b]
        assert len(roots) == 1
        c_val = sp.simplify(roots[0])
        swapped = sp.Rational(m * a + n * b, m + n)
        mid = sp.Rational(a + b, 2)
        opts, correct = _distinct_opts(rng, c_val, [
            swapped,
            mid,
            sp.Rational(m * b - n * a, m + n),
            -c_val,
        ])
        fa = f"({_shift_x(a)})" if m == 1 else f"({_shift_x(a)})^{{{m}}}"
        fb = f"({_shift_x(b)})" if n == 1 else f"({_shift_x(b)})^{{{n}}}"
        return {
            "stem": (
                f"For $f(x) = {fa}{fb}$ on $[{a}, {b}]$, find the unique value "
                f"$c \\in ({a}, {b})$ guaranteed by Rolle's Theorem such that $f'(c) = 0$."
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("mvt_rolle_power", a, b, m, n),
            "solution": {
                "conceptSummary": "Rolle's Theorem on $[a, b]$ with $f(a)=f(b)=0$: $f'(x) = (x-a)^{m-1}(x-b)^{n-1}[m(x-b) + n(x-a)] = 0 \\implies c = \\dfrac{mb + na}{m + n}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Differentiate and factor out common powers",
                     "bodyLatex": (
                         f"For $c \\in ({a}, {b})$, $c \\neq {a}$ and $c \\neq {b}$, so $f'(c) = 0$ reduces to "
                         f"${'' if m == 1 else m}(c - {_p(b)}) + {'' if n == 1 else n}(c - {_p(a)}) = 0$."
                     )},
                    {"stepNumber": 2, "title": "Solve for $c$",
                     "bodyLatex": (
                         f"$c = \\dfrac{{{_mul1(m, _p(b))} + {_mul1(n, _p(a))}}}{{{m} + {n}}} "
                         f"= {latex_expr(c_val)}$."
                     )},
                ],
                "verification_note": f"sympy: Rolle c = (m*b + n*a)/(m + n) = {c_val}.",
            },
        }


class M06MvtRollePolyExp(BaseGenerator):
    """Tier 1 — JELET 2023 Q18 ((3, 1/2) excluded). Rolle point c for x*(x + a)*e^(-(p/q)*x) on [-a, 0]."""
    unit_id = "M06"; subject_id = "MATH"; template = "mvt_rolle_poly_exp"
    difficulty = "hard"; tags = ["differential-calculus", "rolles-theorem"]

    def make(self, rng: SeededRNG):
        a, p, q, c_int, other = rng.choice(_rolle_poly_exp_pool())
        c_val = sp.Integer(c_int)
        opts, correct = _distinct_opts(rng, c_val, [
            -c_val,
            other,
            sp.Rational(-a, 2),
            c_val + 1 if c_val + 1 != 0 else c_val - 1,
        ])
        mid_coef = p * a - 2 * q
        mid_tex = "" if mid_coef == 0 else _signed_coef(mid_coef, "x")
        quad_tex = f"{_coef(p, 'x^2')}{mid_tex} - {q*a} = 0"
        return {
            "stem": (
                f"For $f(x) = x(x + {a})e^{{-\\frac{{{p}}}{{{q}}}x}}$ on $[-{a}, 0]$, "
                f"the value of $c \\in (-{a}, 0)$ satisfying Rolle's Theorem is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("mvt_rolle_poly_exp", a, p, q),
            "solution": {
                "conceptSummary": "Since $f(-a) = f(0) = 0$ and $e^{-bx} > 0$, $f'(c) = 0$ yields a quadratic whose unique root inside $(-a, 0)$ is the Rolle point.",
                "steps": [
                    {"stepNumber": 1, "title": "Compute $f'(x) = 0$",
                     "bodyLatex": (
                         f"$f'(x) = e^{{-\\frac{{{p}}}{{{q}}}x}}"
                         f"\\left[(2x + {a}) - \\dfrac{{{p}}}{{{q}}}(x^2 + {a}x)\\right] = 0$."
                     )},
                    {"stepNumber": 2, "title": "Clear denominator and solve",
                     "bodyLatex": (
                         f"${quad_tex}$ gives roots "
                         f"$x = {latex_expr(c_val)}$ and $x = {latex_expr(other)}$."
                     )},
                    {"stepNumber": 3, "title": f"Select the root in $(-{a}, 0)$",
                     "bodyLatex": f"Only $c = {latex_expr(c_val)}$ lies strictly inside $(-{a}, 0)$."},
                ],
                "verification_note": f"sympy: Rolle c in (-{a}, 0) is {c_val} (other root {other}).",
            },
        }


class M06MvtLagrangeCubic(BaseGenerator):
    """Tier 1 — JELET 2022 Q18 (q != 0). Lagrange MVT point c for p*x^3 + q*x^2 on [a, b]."""
    unit_id = "M06"; subject_id = "MATH"; template = "mvt_lagrange_cubic"
    difficulty = "medium"; tags = ["differential-calculus", "mean-value-theorem"]

    def make(self, rng: SeededRNG):
        p, q, a, b, c_int, slope, other = rng.choice(_mvt_lagrange_cubic_pool())
        fa = p * a**3 + q * a**2
        fb = p * b**3 + q * b**2
        c_val = sp.Integer(c_int)
        opts, correct = _distinct_opts(rng, c_val, [
            sp.Rational(a + b, 2),
            other,
            -c_val if c_val != 0 else sp.Integer(1),
            c_val + 1,
        ])
        px3 = "x^{3}" if p == 1 else f"{p}x^{{3}}"
        qx2 = _signed_coef(q, "x^{2}")
        return {
            "stem": (
                f"Apply Lagrange's Mean Value Theorem to $f(x) = {px3}{qx2}$ "
                f"on $[{a}, {b}]$. The unique $c \\in ({a}, {b})$ satisfying "
                f"$f'(c) = \\dfrac{{f({b}) - f({a})}}{{{b} - {_p(a)}}}$ is"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("mvt_lagrange_cubic", p, q, a, b),
            "solution": {
                "conceptSummary": "Lagrange's MVT equates the instantaneous slope $f'(c)$ to the secant slope $\\dfrac{f(b) - f(a)}{b - a}$ for some $c \\in (a, b)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Compute the secant slope",
                     "bodyLatex": (
                         f"$f({a}) = {fa}$, $f({b}) = {fb}$, so "
                         f"$\\dfrac{{f({b}) - f({a})}}{{{b} - {_p(a)}}} = {latex_expr(slope)}$."
                     )},
                    {"stepNumber": 2, "title": "Solve $f'(c) = " + latex_expr(slope) + "$",
                     "bodyLatex": (
                         f"${3*p}c^2{_signed_coef(2*q, 'c')} = {latex_expr(slope)}$ gives "
                         f"$c = {latex_expr(c_val)}$ and $c = {latex_expr(other)}$."
                     )},
                    {"stepNumber": 3, "title": f"Pick the root inside $({a}, {b})$",
                     "bodyLatex": f"Only $c = {latex_expr(c_val)}$ lies in $({a}, {b})$."},
                ],
                "verification_note": f"sympy: LMVT c in ({a}, {b}) is {c_val} (slope={slope}).",
            },
        }


class M06MvtLagrangeSqrt(BaseGenerator):
    """Tier 2 — canonical Math-F Lagrange's MVT; M06.json SF09. Lagrange MVT point c for sqrt(p*x + q) on [a, b]."""
    unit_id = "M06"; subject_id = "MATH"; template = "mvt_lagrange_sqrt"
    difficulty = "easy"; tags = ["differential-calculus", "mean-value-theorem"]

    def make(self, rng: SeededRNG):
        p, q, a, b, u, v = rng.choice(_mvt_lagrange_sqrt_pool())
        slope = sp.Rational(v - u, b - a)
        # f'(c) = p / (2*sqrt(p*c + q)) = slope => p*c + q = (p/(2*slope))^2 = ((u+v)/2)^2
        c_val = sp.simplify((sp.Rational(u + v, 2)**2 - q) / p)
        assert a < c_val < b
        opts, correct = _distinct_opts(rng, c_val, [
            sp.Rational(a + b, 2),
            sp.Rational(u + v, 2),
            sp.simplify((sp.Rational(v - u, 2)**2 - q) / p),
            c_val + 1,
        ])
        rad_t = _lin_x(p, q)
        return {
            "stem": (
                f"For $f(x) = \\sqrt{{{rad_t}}}$ on $[{a}, {b}]$, find the value of "
                f"$c \\in ({a}, {b})$ given by Lagrange's Mean Value Theorem."
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("mvt_lagrange_sqrt", p, q, a, b),
            "solution": {
                "conceptSummary": "Solve $f'(c) = \\dfrac{p}{2\\sqrt{pc+q}} = \\dfrac{f(b)-f(a)}{b-a}$ for $c \\in (a, b)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Compute the secant slope",
                     "bodyLatex": (
                         f"$f({a}) = {u}$, $f({b}) = {v}$, so "
                         f"$\\dfrac{{f({b}) - f({a})}}{{{b} - {a}}} = {_frac_to_simp(v - u, b - a, slope)}$."
                     )},
                    {"stepNumber": 2, "title": "Equate to $f'(c)$ and solve for $c$",
                     "bodyLatex": (
                         f"$\\dfrac{{{p}}}{{2\\sqrt{{{_coef(p, 'c')}{_signed_const(q)}}}}} = {latex_expr(slope)} "
                         f"\\implies \\sqrt{{{_coef(p, 'c')}{_signed_const(q)}}} = {latex_expr(sp.Rational(u+v, 2))} "
                         f"\\implies c = {latex_expr(c_val)}$."
                     )},
                ],
                "verification_note": f"sympy: LMVT c = {c_val} in ({a}, {b}).",
            },
        }


class M06MvtIneqSqrtBound(BaseGenerator):
    """Tier 1 — JELET 2026 Q27 & 2024 Q17. MVT differential inequality f'(x) >= k*sqrt(f(x)) on [x0, oo)."""
    unit_id = "M06"; subject_id = "MATH"; template = "mvt_ineq_sqrt_bound"
    difficulty = "hard"; tags = ["differential-calculus", "mean-value-theorem", "inequality"]

    def make(self, rng: SeededRNG):
        k = rng.choice([2, 4, 6, 8])  # even so k/2 is a clean integer, plus allow odd with even span
        m = rng.choice([1, 2, 3, 4, 5])
        x0 = rng.choice([0, 1, 2, 3])
        span = rng.choice([2, 3, 4, 5])
        x1 = x0 + span
        root_bound = sp.Integer(m) + sp.Rational(k, 2) * span
        ans = sp.simplify(root_bound**2)
        if ans > 400:
            raise AssertionError("keep answer compact")
        opts, correct = _distinct_opts(rng, ans, [
            (sp.Integer(m) + sp.Integer(k) * span)**2,
            sp.Integer(m * m + k * m * span),
            root_bound,
            sp.Integer(m * m + k * span),
        ])
        half_k = k // 2
        shift_t = "x" if x0 == 0 else f"({_shift_x(x0)})"
        witness_lin = shift_t if half_k == 1 else f"{half_k}{shift_t}"
        return {
            "stem": (
                f"A differentiable function $f:[{x0},\\infty)\\to(0,\\infty)$ satisfies "
                f"$f({x0}) = {m*m}$ and $f'(x) \\ge {k}\\sqrt{{f(x)}}$ for all $x \\ge {x0}$. "
                f"What is the least possible value of $f({x1})$?"
            ),
            "options": opts,
            "correct_letters": correct,
            "dedup_key": ("mvt_ineq_sqrt_bound", k, m, x0, x1),
            "solution": {
                "conceptSummary": "Apply Lagrange's MVT on $[x_0, x_1]$ to $g(x) = \\sqrt{f(x)}$: $g'(x) = \\dfrac{f'(x)}{2\\sqrt{f(x)}} \\ge \\dfrac{k}{2}$ yields $g(x_1) \\ge g(x_0) + \\dfrac{k}{2}(x_1 - x_0)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Define auxiliary function $g(x) = \\sqrt{f(x)}$",
                     "bodyLatex": (
                         f"Since $f(x) > 0$ on $[{x0},\\infty)$, $g$ is differentiable on $[{x0},\\infty)$ with "
                         f"$g'(x) = \\dfrac{{f'(x)}}{{2\\sqrt{{f(x)}}}} \\ge \\dfrac{{{k}}}{{2}} = {half_k}$."
                     )},
                    {"stepNumber": 2, "title": f"Apply Lagrange's MVT on $[{x0}, {x1}]$",
                     "bodyLatex": (
                         f"$g({x1}) - g({x0}) = g'(c)({x1} - {x0}) \\ge {_mul1(half_k, str(span))} = {half_k*span}$. "
                         f"With $g({x0}) = \\sqrt{{{m*m}}} = {m}$, $g({x1}) \\ge {latex_expr(root_bound)}$."
                     )},
                    {"stepNumber": 3, "title": "Square to recover $f(" + str(x1) + ")$",
                     "bodyLatex": (
                         f"$f({x1}) = [g({x1})]^2 \\ge {latex_expr(root_bound)}^2 = {latex_expr(ans)}$ "
                         f"(attained by $f(x) = ({m} + {witness_lin})^2 > 0$ for all $x \\ge {x0}$)."
                     )},
                ],
                "verification_note": f"sympy: (sqrt(f(x0)) + k*(x1-x0)/2)^2 = {ans}.",
            },
        }



