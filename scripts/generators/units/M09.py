"""M09 · Integral Calculus — SymPy-verified procedural generators.

Definite integrals of linear, constant, and quadratic integrands. All answers are
exact rationals derived with sympy.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


def _trig_cmd(name: str) -> str:
    """LaTeX command for a sympy trig name (sin -> \\sin)."""
    return "\\" + name


def _ints(values):
    """Coerce a sampled parameter tuple to SymPy Integers.

    Python's `/` on two ints returns a float, which would leak decimal options
    (`0.0526315789473684`) instead of exact fractions; SymPy integers keep every
    later division exact.
    """
    return tuple(sp.Integer(v) for v in values)

def _cf(k, body, mult=False):
    """Render ``k * body`` without the degenerate ``1x`` / ``1 \cdot x`` prefix."""
    k = sp.Integer(k)
    if k == 1:
        return body
    if k == -1:
        return "-" + body
    return f"{k} \\cdot {body}" if mult else f"{k}{body}"



class M09DefiniteLinear(BaseGenerator):
    unit_id = "M09"; subject_id = "MATH"; template = "integral_linear"
    difficulty = "medium"; tags = ["integral-calculus", "definite-integral"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        x0 = sp.Integer(rng.choice([1, 2, 3, 4]))
        x = sp.symbols("x")
        val = sp.simplify(sp.integrate(a * x, (x, 0, x0)))
        values = [val, a * x0, a * x0**2, val + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The value of $\\int_0^{{x_0}} a x\\,dx$ with $a={a}$, $x_0={x0}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\int_0^{x_0} a x\\,dx = a\\dfrac{x_0^2}{2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Integrate and evaluate",
                     "bodyLatex": f"$\\int_0^{{{x0}}} {a} x\\,dx = {a}\\cdot\\frac{{{x0}^2}}{{2}} = {latex_expr(val)}$."},
                ],
                "verification_note": f"sympy: integral = a*x0^2/2 = {val}.",
            },
        }


class M09DefiniteConstant(BaseGenerator):
    unit_id = "M09"; subject_id = "MATH"; template = "integral_constant"
    difficulty = "easy"; tags = ["integral-calculus", "definite-integral"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4, 5]))
        x0 = sp.Integer(rng.choice([1, 2, 3]))
        val = sp.simplify(sp.integrate(a, (sp.symbols("x"), 0, x0)))
        values = [val, a, x0, val + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"The value of $\\int_0^{{x_0}} a\\,dx$ with $a={a}$, $x_0={x0}$ is",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\int_0^{x_0} a\\,dx = a x_0$.",
                "steps": [
                    {"stepNumber": 1, "title": "Integrate the constant",
                     "bodyLatex": f"$\\int_0^{{{x0}}} {a}\\,dx = {a}\\cdot{x0} = {latex_expr(val)}$."},
                ],
                "verification_note": f"sympy: integral = a*x0 = {val}.",
            },
        }


class M09DefiniteQuadratic(BaseGenerator):
    unit_id = "M09"; subject_id = "MATH"; template = "integral_quadratic"
    difficulty = "medium"; tags = ["integral-calculus", "definite-integral"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        x0 = sp.Integer(rng.choice([1, 2, 3, 4]))
        x = sp.symbols("x")
        val = sp.simplify(sp.integrate(a * x**2, (x, 0, x0)))
        values = [val, a * x0**2, a * x0**3, val + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"The value of $\\int_0^{{x_0}} a x^2\\,dx$ with $a={a}$, $x_0={x0}$ is",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\int_0^{x_0} a x^2\\,dx = a\\dfrac{x_0^3}{3}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Power rule",
                     "bodyLatex": f"$\\int_0^{{{x0}}} {a} x^2\\,dx = {a}\\cdot\\frac{{{x0}^3}}{{3}} = {latex_expr(val)}$."},
                ],
                "verification_note": f"sympy: integral = a*x0^3/3 = {val}.",
            },
        }


class M09DefiniteBetween(BaseGenerator):
    unit_id = "M09"; subject_id = "MATH"; template = "integral_between"
    difficulty = "medium"; tags = ["integral-calculus", "definite-integral"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        x1 = sp.Integer(rng.choice([1, 2]))
        x2 = sp.Integer(x1 + sp.Integer(rng.choice([1, 2])))
        x = sp.symbols("x")
        val = sp.simplify(sp.integrate(a * x, (x, x1, x2)))
        values = [val, a * (x2 - x1), a * (x2**2 - x1**2), val + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The value of $\\int_{{x_1}}^{{x_2}} a x\\,dx$ with $a={a}$, $x_1={x1}$, "
                f"$x_2={x2}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\int_{x_1}^{x_2} a x\\,dx = \\dfrac{a}{2}(x_2^2-x_1^2)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Evaluate between limits",
                     "bodyLatex": f"$\\int_{{{x1}}}^{{{x2}}} {a} x\\,dx = \\frac{{a}}{{2}}({x2}^2-{x1}^2) = {latex_expr(val)}$."},
                ],
                "verification_note": f"sympy: integral = a/2*(x2^2-x1^2) = {val}.",
            },
        }


# --------------------------------------------------------------------------- #
# Phase 20 exact-four expansion — Tier-1 (JELET/WBJEE PYQ-backed) and Tier-2
# (canonical syllabus / study-pack gap) Integral-Calculus families.
#
# Authoring law for every class below:
#   * the answer is produced by SymPy from the stem's own expression and data
#     (integrate / diff / limit / solve / integrate(f, x).subs) — no hand-typed
#     closed forms, so the SPEC in verify_bank.py can re-derive it independently;
#   * every displayed parameter is active in the answer;
#   * the reported value is always numeric-exact (rationals, pi, sqrt, ln, e)
#     because verify_bank._parse_value cannot compare symbolic answers;
#   * PYQs are design references only — no stem, parameter tuple or answer is
#     transcribed (Drive corpora are never committed: AGENTS.md §5.2).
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
        for cand in (ans_s + step, ans_s - step, ans_s + 2 * step, ans_s - 2 * step):
            cs = sp.simplify(cand)
            if cs.is_real and cs.is_finite and all(sp.simplify(cs - v) != 0 for v in vals):
                vals.append(cs)
            if len(vals) == 4:
                break
        step += 1
        assert step < 100, "could not build four distinct options"
    options, correct = build_options(rng, vals, [0])
    return options, correct


class M09EvenOddMixedIntegrand(BaseGenerator):
    """Tier 1 — JELET 2025 Q6, WBJEE 2019 Q33 (odd part cancels on [-a, a])."""
    unit_id = "M09"; subject_id = "MATH"; template = "even_odd_mixed"
    difficulty = "easy"; tags = ["integral-calculus", "definite-integral", "symmetry"]

    _DATA = [(2, 5, 3, 4), (3, 7, 2, 5), (2, 3, 4, 2), (4, 3, 5, 3), (3, 5, 6, 2),
             (2, 9, 4, 3), (5, 2, 3, 6), (3, 4, 7, 4)]

    def make(self, rng: SeededRNG):
        A, m, b, c = _ints(rng.choice(self._DATA))
        assert m % 2 == 1, "the odd power makes the x^m cos x term vanish"
        b, c = sp.Integer(b), sp.Integer(c)
        x = sp.Symbol("x", real=True)
        # SymPy cannot integrate x^m cos x in closed form on this path, so the exact
        # value comes from the parity argument, and SymPy *proves* the odd part is 0.
        odd_part = sp.simplify(x**m * sp.cos(x) + (-x) ** m * sp.cos(-x))
        assert odd_part == 0, odd_part
        ans = sp.simplify(2 * sp.integrate(b * x**2 + c, (x, 0, A)))
        assert sp.simplify(ans - (sp.Rational(2 * b * A**3, 3) + 2 * c * A)) == 0
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Rational(2 * b * A**3, 3) + 2 * c * A,
             sp.Rational(2 * b * A**3, 3), 2 * c * A,
             sp.Rational(b * A**3, 3) + c * A, ans + 1],
        )
        return {
            "stem": (
                f"The value of $\\displaystyle\\int_{{-{A}}}^{{{A}}}"
                f"\\left(x^{{{m}}}\\cos x + {b}x^{{2}} + {c}\\right)dx$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "On a symmetric interval $[-a,a]$ an odd integrand contributes $0$ "
                    "and an even integrand doubles over $[0,a]$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Detect the parity of each term",
                     "bodyLatex": (
                         f"$x^{{{m}}}\\cos x$ is odd because $x^{{{m}}}$ is odd for the odd "
                         f"power $m={m}$ and $\\cos x$ is even; $x^{{2}}$ is even, and so is "
                         "the constant."
                     )},
                    {"stepNumber": 2, "title": "Integrate the surviving even part",
                     "bodyLatex": (
                         f"$\\displaystyle\\int_{{-{A}}}^{{{A}}}\\left({b}x^{{2}}+{c}\\right)dx"
                         f" = 2\\left[\\dfrac{{{b}x^{{3}}}}{{3}}+{c}x\\right]_{{0}}^{{{A}}}"
                         f" = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: definite integral over [-{A}, {A}] = {ans}.",
            },
        }


class M09EvenModulusValue(BaseGenerator):
    """Tier 1 — JELET 2024 Q22 (even modulus/even symmetry value)."""
    unit_id = "M09"; subject_id = "MATH"; template = "even_modulus_value"
    difficulty = "easy"; tags = ["integral-calculus", "definite-integral", "modulus"]

    def make(self, rng: SeededRNG):
        A = sp.Integer(rng.choice([1, 2, 3]))
        m = sp.Integer(rng.choice([2, 3, 4]))
        b = sp.Integer(rng.choice([2, 3]))
        c = sp.Integer(rng.choice([1, 2, 3]))
        x = sp.Symbol("x", real=True)
        ans = sp.integrate(sp.Abs(x)**m + b * x**2 + c, (x, -A, A))
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Rational(2 * b * A**3, 3) + 2 * c * A,
             sp.Rational(2 * A ** (m + 1), m + 1) + 2 * c * A,
             sp.Rational(2 * A ** (m + 1), m + 1), ans - 2 * A],
        )
        return {
            "stem": (
                f"The value of $\\displaystyle\\int_{{-{A}}}^{{{A}}}"
                f"\\left(|x|^{{{m}}} + {b}x^{{2}} + {c}\\right)dx$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Every term is even, so the integral equals twice the integral over "
                    "$[0,a]$; with $a>0$, $|x|^{m}=x^{m}$ on $[0,a]$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Use evenness",
                     "bodyLatex": (
                         f"$\\displaystyle\\int_{{-{A}}}^{{{A}}}f(x)\\,dx"
                         f"=2\\int_{{0}}^{{{A}}}f(x)\\,dx$ for the even integrand here."
                     )},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": (
                         f"$2\\left[\\dfrac{{x^{{{m + 1}}}}}{{{m + 1}}}+"
                         f"\\dfrac{{{b}x^{{3}}}}{{3}}+{c}x\\right]_{{0}}^{{{A}}}"
                         f" = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: even-function integral = {ans}.",
            },
        }


class M09KingRatioIntegral(BaseGenerator):
    """Tier 1 — JELET 2024 Q24, WBJEE 2022 Q29 (King's rule ratio collapses)."""
    unit_id = "M09"; subject_id = "MATH"; template = "king_ratio"
    difficulty = "medium"; tags = ["integral-calculus", "definite-integral", "king-rule"]

    # The mirror law needs cos(a+b-x) = sin x on [a, b]; that holds exactly when
    # a + b = pi/2 (or 5pi/2), e.g. [pi/6, pi/3], [pi/6, 7pi/6], [2pi/3, 11pi/6].
    # (lo numerator, hi numerator, power, first function, second function)
    _G = [
        (1, 2, 1, "sin", "cos"),
        (1, 2, 3, "sin", "cos"),
        (1, 2, 1, "cos", "sin"),
        (1, 2, 3, "cos", "sin"),
        (4, 11, 1, "cos", "sin"),
        (7, 8, 1, "sin", "cos"),
        (5, 10, 1, "cos", "sin"),
    ]

    def make(self, rng: SeededRNG):
        a, b, k, g1, g2 = rng.choice(self._G)
        x = sp.Symbol("x", real=True)
        lo = sp.Rational(a, 6) * sp.pi
        hi = sp.Rational(b, 6) * sp.pi
        f = getattr(sp, g1)(x) ** k
        g = getattr(sp, g2)(x) ** k
        # prove the reflection identity symbolically before trusting the closed value
        s = sp.Symbol("s", real=True)
        mirrored = sp.simplify((g / (f + g)).subs(x, lo + hi - x))
        assert sp.simplify(mirrored - f / (f + g)) == 0, (g1, g2, k, a, b)
        ans = sp.simplify((hi - lo) / 2)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(hi - lo), sp.simplify((hi - lo) / 3),
             sp.simplify((hi - lo) / 4), sp.simplify(hi + lo)],
        )
        p1 = _trig_cmd(g1) + (f"^{{{k}}}" if k > 1 else "")
        p2 = _trig_cmd(g2) + (f"^{{{k}}}" if k > 1 else "")
        return {
            "stem": (
                f"The value of $\\displaystyle\\int_{{{latex_expr(lo)}}}^{{{latex_expr(hi)}}}"
                f"\\dfrac{{{p1} x}}{{{p1} x + {p2} x}}\\,dx$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "King's property $\\int_a^b f(x)\\,dx=\\int_a^b f(a+b-x)\\,dx$ pairs the "
                    "integral with its reflection; the two numerators swap under "
                    "$x\\mapsto a+b-x$, so $2I=b-a$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Reflect with King's property",
                     "bodyLatex": (
                         f"On $\\left[{latex_expr(lo)},{latex_expr(hi)}\\right]$ the map "
                         f"$x\\mapsto {latex_expr(lo)}+{latex_expr(hi)}-x$ exchanges "
                         f"${p1} x$ and ${p2} x$."
                     )},
                    {"stepNumber": 2, "title": "Add and halve",
                     "bodyLatex": (
                         f"$2I=\\displaystyle\\int_{{{latex_expr(lo)}}}^{{{latex_expr(hi)}}}"
                         f"1\\,dx={latex_expr(hi - lo)}$, so $I={latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: reflection identity verified; 2I = b-a = {hi - lo}.",
            },
        }


class M09ModulusPiecewiseIntegral(BaseGenerator):
    """Tier 1 — JELET 2022 Q25 (break the modulus, then integrate piecewise)."""
    unit_id = "M09"; subject_id = "MATH"; template = "modulus_piecewise"
    difficulty = "medium"; tags = ["integral-calculus", "definite-integral", "modulus"]

    _DATA = [(2, 1, 3), (2, 2, 3), (3, 2, 5), (2, 3, 4), (3, 1, 4),
             (3, 3, 6), (2, 4, 6), (4, 2, 6)]

    def make(self, rng: SeededRNG):
        p, q, hi = _ints(rng.choice(self._DATA))
        x = sp.Symbol("x", real=True)
        # factored quadratic so that SymPy evaluates |.| natively (|x^2-px| does not)
        integrand = sp.Abs(x * (x - p)) + sp.Abs(x - q)
        ans = sp.simplify(sp.integrate(integrand, (x, 0, hi)))
        naive = sp.simplify(sp.integrate(x * (x - p) + (x - q), (x, 0, hi)))
        options, correct = _distinct_opts(
            rng, ans,
            [naive, sp.simplify(ans + 1), sp.simplify(ans - 1),
             sp.simplify(sp.integrate(sp.Abs(x * (x - p)), (x, 0, hi)))],
        )
        assert ans.is_rational, ans
        return {
            "stem": (
                f"The value of $\\displaystyle\\int_{{0}}^{{{hi}}}"
                f"\\left(|x^{{2}} - {p}x| + |x - {q}|\\right)dx$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Remove each modulus by locating its sign changes inside the range of "
                    "integration, then integrate the resulting polynomial pieces."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Locate the break points",
                     "bodyLatex": (
                         f"$x^{{2}}-{p}x=x(x-{p})$ changes sign at $x={p}$ and $x-{q}$ "
                         f"changes sign at $x={q}$; both lie inside $[0,{hi}]$."
                     )},
                    {"stepNumber": 2, "title": "Integrate each piece and add",
                     "bodyLatex": (
                         f"Dropping the moduli without splitting gives "
                         f"${latex_expr(naive)}$, which is wrong; the piecewise evaluation "
                         f"gives $I={latex_expr(ans)}$."
                     )},
                ],
                "verification_note": (
                    f"sympy: piecewise re-integration of the modulus integrand = {ans}."
                ),
            },
        }


class M09FloorIntegral(BaseGenerator):
    """Tier 1 — WBJEE 2020 Q30, WBJEE 2017 Q28 (greatest-integer integrand)."""
    unit_id = "M09"; subject_id = "MATH"; template = "step_floor_integral"
    difficulty = "medium"; tags = ["integral-calculus", "definite-integral", "floor"]

    _DATA = [(1, 5), (1, 6), (1, 7), (2, 4), (2, 5), (2, 6), (1, 4), (2, 7)]

    def make(self, rng: SeededRNG):
        p, n = _ints(rng.choice(self._DATA))
        k = sp.Symbol("k", integer=True, nonnegative=True)
        if p == 1:
            # floor(x) = k exactly on [k, k+1): a plain arithmetic strip sum
            ans = sp.summation(k, (k, 0, n - 1))
            inner_tex = r"\\lfloor x\\rfloor"
            step = (
                f"$\\lfloor x\\rfloor=k$ on the unit strip $[k,k+1)$, so "
                f"$I=\\sum_{{k=0}}^{{{n - 1}}}k={latex_expr(ans)}$."
            )
        else:
            # floor(x^2) = k on [sqrt(k), sqrt(k+1)) for k = 0 .. n^2-1
            ans = sp.simplify(sp.summation(k * (sp.sqrt(k + 1) - sp.sqrt(k)), (k, 0, n**2 - 1)))
            inner_tex = r"\\lfloor x^{2}\\rfloor"
            step = (
                f"$\\lfloor x^{{2}}\\rfloor=k$ on $\\left[\\sqrt{{k}},\\sqrt{{k+1}}\\right)$ for "
                f"$k=0,\\dots,{n * n - 1}$, so the strip sum collapses to "
                f"$-\\sum_{{k=1}}^{{{n * n - 1}}}\\sqrt{{k}}+{n * n - 1}\\sqrt{{{n * n}}}"
                f"={latex_expr(ans)}$."
            )
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Integer(n * (n - 1) // 2), sp.Integer(n),
             sp.Integer(n * (n + 1) // 2), sp.simplify(ans + 1)],
        )
        return {
            "stem": (
                f"The value of $\\displaystyle\\int_{{0}}^{{{n}}}{inner_tex}\\,dx$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Split the range of integration into the sub-intervals on which the "
                    "greatest-integer step is constant, then add the strip areas."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Where the step is constant", "bodyLatex": step},
                    {"stepNumber": 2, "title": "Value",
                     "bodyLatex": f"$I={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: strip-sum of the step function on [0, {n}] = {ans}.",
            },
        }


class M09LogSubstitutionCosine(BaseGenerator):
    """Tier 1 — JELET 2023 Q24 (x = e^t turns a log-scaled cosine integral into a sine one)."""
    unit_id = "M09"; subject_id = "MATH"; template = "log_substitution_cosine"
    difficulty = "easy"; tags = ["integral-calculus", "definite-integral", "substitution"]

    _DATA = [(1, sp.Rational(5, 2)), (2, sp.Rational(7, 3)), (3, sp.Rational(9, 4)),
             (1, sp.Rational(2, 3)), (4, sp.Rational(5, 2)), (2, sp.Rational(11, 4)),
             (3, sp.Rational(7, 2)), (5, sp.Rational(5, 3))]

    def make(self, rng: SeededRNG):
        A, e_exp = _ints(rng.choice(self._DATA))
        x = sp.Symbol("x", positive=True)
        k = sp.exp(e_exp)
        ans = sp.simplify(sp.integrate(A * sp.cos(sp.pi * sp.log(x)) / x, (x, 1, k)))
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Integer(0), sp.simplify(A / sp.pi), sp.simplify(A * sp.pi),
             sp.simplify(-A / sp.pi), A * e_exp, sp.Integer(2 * A)],
        )
        return {
            "stem": (
                f"With $k=e^{{{latex_expr(e_exp)}}}$, the value of "
                f"$\\displaystyle\\int_{{1}}^{{k}}\\dfrac{{{A}\\cos(\\pi\\log x)}}{{x}}\\,dx$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "$t=\\log x$ gives $dx/x=dt$, converting the integral to "
                    "$\\int A\\cos(\\pi t)\\,dt = \\frac{A}{\\pi}\\sin(\\pi t)$, so the answer is "
                    "governed by a pure sine value at the limits."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Substitute $t=\\log x$",
                     "bodyLatex": (
                         f"Limits $x=1\\Rightarrow t=0$ and $x=k\\Rightarrow t="
                         f"{latex_expr(e_exp)}$, so $I={A}\\displaystyle\\int_{{0}}^{{{latex_expr(e_exp)}}}"
                         f"\\cos(\\pi t)\\,dt$."
                     )},
                    {"stepNumber": 2, "title": "Evaluate the sine",
                     "bodyLatex": (
                         f"$I=\\dfrac{{{A}}}{{\\pi}}\\left[\\sin(\\pi t)\\right]_{{0}}^{{"
                         f"{latex_expr(e_exp)}}}={latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: log-substituted definite integral = {ans}.",
            },
        }


class M09WallisEvenPower(BaseGenerator):
    """Tier 1 — JELET 2021 B.Sc. Q91 (Wallis reduction for sin^n on [0, pi/2])."""
    unit_id = "M09"; subject_id = "MATH"; template = "wallis_power"
    difficulty = "medium"; tags = ["integral-calculus", "definite-integral", "wallis"]

    _N = [2, 3, 4, 5, 6, 7, 8]

    def make(self, rng: SeededRNG):
        n = rng.choice(self._N)
        x = sp.Symbol("x", real=True)
        base = sp.simplify(sp.integrate(sp.sin(x) ** n, (x, 0, sp.pi / 2)))
        # ask for a scaled version so the parameter is active: I = int_0^{pi/2} c sin^n x dx
        c = sp.Integer(rng.choice([1, 2, 3, 4]))
        ans = sp.simplify(c * base)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(base), sp.simplify(c * base * 2), sp.simplify(c * base / sp.pi),
             sp.simplify(2 * c / sp.pi)],
        )
        return {
            "stem": (
                f"The value of $\\displaystyle\\int_{{0}}^{{\\pi/2}}{c}\\sin^{{{n}}}x\\,dx$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Wallis reduction: $\\int_0^{\\pi/2}\\sin^{n}x\\,dx="
                    "\\frac{n-1}{n}\\times\\frac{n-3}{n-2}\\times\\ldots$, ending in $\\frac{\\pi}{2}$ "
                    "for even $n$ and in $1$ for odd $n$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Wallis ladder",
                     "bodyLatex": (
                         f"For $n={n}$ the reduction gives "
                         f"$\\displaystyle\\int_0^{{\\pi/2}}\\sin^{{{n}}}x\\,dx="
                         f"{latex_expr(base)}$."
                     )},
                    {"stepNumber": 2, "title": "Scale",
                     "bodyLatex": f"$I={c}\\cdot{latex_expr(base)}={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: {c}*wallis({n}) = {ans}.",
            },
        }


class M09ReciprocalArctanLog(BaseGenerator):
    """Tier 1 — JELET 2025 Q40, WBJEE 2018 Q37 (x -> 1/x symmetry on [1/a, a])."""
    unit_id = "M09"; subject_id = "MATH"; template = "reciprocal_arctan"
    difficulty = "hard"; tags = ["integral-calculus", "definite-integral", "substitution"]

    _A = [2, 3, 4, 5, 6]

    def make(self, rng: SeededRNG):
        a = rng.choice(self._A)
        x = sp.Symbol("x", positive=True)
        t = sp.Symbol("t", positive=True)
        # Mirror step: x = 1/t gives  int_{1/a}^{a} f(x) dx = int_{1/a}^{a} f(1/t) dt/t...
        # the only ingredient needed is atan(t) + atan(1/t) = pi/2 for t > 0.
        expr = sp.atan(t) + sp.atan(1 / t) - sp.pi / 2
        assert sp.simplify(sp.diff(expr, t)) == 0, "the arctangent identity must be constant"
        assert all(abs(complex(expr.subs(t, v).evalf(30))) < sp.Float("1e-25")
                   for v in (sp.Rational(1, 3), 2, 7, sp.Rational(5, 2), 1000)), expr
        ans = sp.simplify(sp.pi / 2 * sp.log(a))
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(sp.pi / 4 * sp.log(a)), sp.simplify(sp.pi * sp.log(a)),
             sp.simplify(sp.log(a) / 2), sp.simplify(sp.pi / 2 * (a - 1))],
        )
        return {
            "stem": (
                f"The value of $\\displaystyle\\int_{{{latex_expr(sp.Rational(1, a))}}}^{{{a}}}"
                f"\\dfrac{{\\tan^{{-1}}x}}{{x}}\\,dx$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Put $I=\\int_{1/a}^{a}\\frac{\\tan^{-1}x}{x}dx$ and substitute $x\\mapsto 1/t$; "
                    "since $\\tan^{-1}u+\\tan^{-1}(1/u)=\\pi/2$ for $u>0$, adding the two forms "
                    "leaves $2I=\\frac{\\pi}{2}\\int_{1/a}^{a}\\frac{dt}{t}$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Mirror the integral",
                     "bodyLatex": (
                         "$x=\\dfrac{1}{t}\\Rightarrow\\dfrac{dx}{x}=-\\dfrac{dt}{t}$ and the "
                         "limits swap, so "
                         "$I=\\displaystyle\\int_{1/a}^{a}\\dfrac{\\tan^{-1}(1/t)}{t}\\,dt$."
                     )},
                    {"stepNumber": 2, "title": "Add and use the arctangent identity",
                     "bodyLatex": (
                         f"$2I=\\displaystyle\\int_{{{latex_expr(sp.Rational(1, a))}}}^{{{a}}}"
                         f"\\dfrac{{\\pi/2}}{{t}}\\,dt=\\pi\\log {a}$, hence "
                         f"$I={latex_expr(ans)}$."
                     )},
                ],
                "verification_note": (
                    f"sympy: atan(t)+atan(1/t)=pi/2 checked symbolically and numerically; "
                    f"value = {ans}."
                ),
            },
        }


class M09LeibnizVariableLimit(BaseGenerator):
    """Tier 1 — WBJEE 2022 Q34, WBJEE 2019 Q31 (Leibniz rule with chain factors)."""
    unit_id = "M09"; subject_id = "MATH"; template = "leibniz_variable_limit"
    difficulty = "medium"; tags = ["integral-calculus", "leibniz-rule", "differentiation"]

    _DATA = [(2, 3, 1), (2, 3, 2), (3, 3, 1), (2, 5, 2), (3, 2, 1),
             (2, 2, 2), (3, 5, 1), (2, 4, 3)]

    def make(self, rng: SeededRNG):
        p, a, x0 = _ints(rng.choice(self._DATA))
        x = sp.Symbol("x", positive=True)
        t = sp.Symbol("t", positive=True)
        # F(x) = int_0^{x^p} dt/(t^2 + a)  =>  F'(x) = p x^{p-1}/(x^{2p} + a)
        F = sp.Integral(1 / (t**2 + a), (t, 0, x**p))
        dF = sp.simplify(sp.diff(F, x))
        probe = sp.Symbol("q", positive=True)
        assert sp.simplify(dF.subs(x, probe) - p * probe ** (p - 1) / (probe ** (2 * p) + a)) == 0
        ans = sp.simplify(dF.subs(x, x0))
        assert ans.is_rational, ans
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(sp.Rational(1, x0 ** (2 * p) + a)), sp.simplify(ans * p),
             sp.simplify(sp.Rational(ans, x0)), sp.simplify(ans + sp.Rational(1, 2))],
        )
        return {
            "stem": (
                f"If $F(x)=\\displaystyle\\int_{{0}}^{{x^{{{p}}}}}\\dfrac{{dt}}{{t^{{2}}+{a}}}$, "
                f"then the value of $F'({x0})$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Leibniz rule: $\\dfrac{d}{dx}\\int_{g(x)}^{h(x)}f(t)\\,dt=f(h(x))h'(x)"
                    "-f(g(x))g'(x)$ — the chain factor $h'$ must be included."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Apply the rule",
                     "bodyLatex": (
                         f"$F'(x)=\\dfrac{{1}}{{\\left(x^{{{p}}}\\right)^{{2}}+{a}}}\\cdot"
                         f"{p}x^{{{p - 1}}}=\\dfrac{{{p}x^{{{p - 1}}}}}{{x^{{{2 * p}}}+{a}}}$."
                     )},
                    {"stepNumber": 2, "title": "Substitute the point",
                     "bodyLatex": (
                         f"$F'({x0})=\\dfrac{{{latex_expr(p * x0 ** (p - 1))}}}"
                         f"{{{latex_expr(x0 ** (2 * p) + a)}}}={latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: diff of the variable-limit integral at x={x0} = {ans}.",
            },
        }


class M09RiemannSum(BaseGenerator):
    """Tier 1 — WBJEE 2018 Q40, WBJEE 2019 Q34 (limit of a Riemann sum as an integral)."""
    unit_id = "M09"; subject_id = "MATH"; template = "riemann_sum_limit"
    difficulty = "hard"; tags = ["integral-calculus", "riemann-sum", "limit"]

    _DATA = [(3, 2), (4, 1), (2, 2), (5, 3), (3, 3), (4, 2), (2, 1), (5, 2)]

    def make(self, rng: SeededRNG):
        p, c = _ints(rng.choice(self._DATA))
        x = sp.Symbol("x", real=True, nonnegative=True)
        ans = sp.simplify(c * sp.integrate(x**p, (x, 0, 1)))
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Integer(c), sp.Integer(p * c), sp.simplify(sp.Rational(c, p + 1) * sp.pi),
             sp.simplify(ans + 1)],
        )
        return {
            "stem": (
                f"The value of $\\displaystyle\\lim_{{n\\to\\infty}}\\dfrac{{{c}}}{{n}}"
                f"\\sum_{{r=1}}^{{n}}\\left(\\dfrac{{r}}{{n}}\\right)^{{{p}}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "$\\lim_{n\\to\\infty}\\frac{1}{n}\\sum_{r=1}^{n}f\\left(\\frac{r}{n}\\right)"
                    "=\\int_0^{1}f(x)\\,dx$ — recognise the sum as a right-Riemann sum."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Identify $f$",
                     "bodyLatex": (
                         f"The summand is ${c}\\left(\\dfrac{{r}}{{n}}\\right)^{{{p}}}$, so "
                         f"$f(x)={c}x^{{{p}}}$ on $[0,1]$."
                     )},
                    {"stepNumber": 2, "title": "Integrate",
                     "bodyLatex": (
                         f"$\\displaystyle\\int_0^1 {c}x^{{{p}}}\\,dx={latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: c*int_0^1 x^p = {ans}.",
            },
        }


class M09AreaBetweenReciprocalParabolas(BaseGenerator):
    """Tier 1 — JELET 2023 Q26 (area enclosed by a parabola and its reciprocal form)."""
    unit_id = "M09"; subject_id = "MATH"; template = "area_reciprocal_parabolas"
    difficulty = "medium"; tags = ["integral-calculus", "area"]

    _A = [1, 2, 3, 4]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice(self._A))
        x = sp.Symbol("x", real=True, nonnegative=True)
        # curves y = a x^2 and x = a y^2 meet at (0,0) and (1/a, 1/a)
        upper = sp.sqrt(x / a)
        lower = a * x**2
        ans = sp.simplify(sp.integrate(upper - lower, (x, 0, sp.Rational(1, a))))
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(sp.Rational(1, a)), sp.simplify(sp.Rational(1, 2 * a)),
             sp.simplify(sp.Rational(2, 3 * a**2)), ans + sp.Rational(1, 3)],
        )
        return {
            "stem": (
                f"The area of the region bounded by the curves $y={a}x^{{2}}$ and "
                f"$x={a}y^{{2}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Find the two intersection points, decide which curve lies above on the "
                    "enclosed interval, then integrate the height."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Intersections",
                     "bodyLatex": (
                         f"$y={a}x^{{2}}$ and $x={a}y^{{2}}$ meet at $(0,0)$ and "
                         f"$\\left(\\dfrac{{1}}{{{a}}},\\dfrac{{1}}{{{a}}}\\right)$."
                     )},
                    {"stepNumber": 2, "title": "Integrate the height",
                     "bodyLatex": (
                         f"$A=\\displaystyle\\int_0^{{1/{a}}}"
                         f"\\left(\\sqrt{{\\dfrac{{x}}{{{a}}}}}-{a}x^{{2}}\\right)dx"
                         f"={latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: enclosed area = {ans}.",
            },
        }


class M09AreaTwoParabolasY(BaseGenerator):
    """Tier 1 — WBJEE 2022 Q38, WBJEE 2020 Q72, WBJEE 2017 Q57 (two parabolas)."""
    unit_id = "M09"; subject_id = "MATH"; template = "area_two_parabolas_y"
    difficulty = "medium"; tags = ["integral-calculus", "area"]

    _DATA = [(3, 1), (2, 1), (4, 2), (5, 2), (3, 2), (6, 3)]

    def make(self, rng: SeededRNG):
        m, c = _ints(rng.choice(self._DATA))
        y = sp.Symbol("y", real=True)
        # curves x = m y^2 and x = c - m y^2 meet where 2m y^2 = c
        right = c - m * y**2
        left = m * y**2
        ymax = sp.sqrt(sp.Rational(c, 2 * m))
        ans = sp.simplify(sp.integrate(right - left, (y, -ymax, ymax)))
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(ans * sp.Rational(3, 2)), sp.simplify(ans / 2),
             sp.simplify(ans + c), sp.simplify(2 * c)],
        )
        return {
            "stem": (
                f"The area of the region bounded by the parabolas $x={m}y^{{2}}$ and "
                f"$x={c}-{m}y^{{2}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "With both curves given as $x=\\phi(y)$, integrate the horizontal width "
                    "$\\phi_{\\text{right}}-\\phi_{\\text{left}}$ between the intersection "
                    "ordinates $\\pm\\sqrt{c/(2m)}$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Intersections",
                     "bodyLatex": (
                         f"${c}-{m}y^{{2}}={m}y^{{2}}\\Rightarrow y^{{2}}=\\dfrac{{{c}}}"
                         f"{{{2 * m}}}\\Rightarrow y=\\pm\\dfrac{{\\sqrt{{{c}}}}}{{\\sqrt{{{2 * m}}}}}$."
                     )},
                    {"stepNumber": 2, "title": "Integrate the width",
                     "bodyLatex": (
                         f"$A=\\displaystyle\\int_{{-{latex_expr(ymax)}}}^{{{latex_expr(ymax)}}}"
                         f"\\left({c}-{2 * m}y^{{2}}\\right)dy={latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: horizontal-strip area = {ans}.",
            },
        }


class M09AreaEllipseQuadrant(BaseGenerator):
    """Tier 1 — JELET 2024 Q25 (area of an elliptical quadrant)."""
    unit_id = "M09"; subject_id = "MATH"; template = "area_ellipse_quadrant"
    difficulty = "easy"; tags = ["integral-calculus", "area", "ellipse"]

    _AB = [(4, 3), (3, 2), (6, 4), (5, 3), (8, 6), (2, 1), (4, 1), (9, 6)]

    def make(self, rng: SeededRNG):
        a, b = rng.choice(self._AB)
        x = sp.Symbol("x", real=True)
        ans = sp.simplify(sp.integrate(b * sp.sqrt(1 - (x / a) ** 2), (x, 0, a)))
        assert sp.simplify(ans - sp.pi * a * b / 4) == 0
        options, correct = _distinct_opts(
            rng, ans,
            [sp.pi * a * b, sp.pi * a * b / 2, sp.Rational(a * b, 2), ans + 1],
        )
        return {
            "stem": (
                f"The area in the first quadrant bounded by the ellipse "
                f"$\\dfrac{{x^{{2}}}}{{{a * a}}}+\\dfrac{{y^{{2}}}}{{{b * b}}}=1$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "The region is the quadrant $0\\le x\\le a$, "
                    "$0\\le y\\le b\\sqrt{1-x^2/a^2}$; the quarter-ellipse area is one "
                    "quarter of $\\pi ab$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Set up the integral",
                     "bodyLatex": (
                         f"$A=\\displaystyle\\int_0^{{{a}}}{b}"
                         f"\\sqrt{{1-\\dfrac{{x^{{2}}}}{{{a * a}}}}}\\,dx$."
                     )},
                    {"stepNumber": 2, "title": "Quarter of the ellipse",
                     "bodyLatex": (
                         f"$A=\\dfrac{{\\pi {a}\\cdot {b}}}{{4}}={latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: quadrant integral = {ans}.",
            },
        }


class M09AreaLogCurves(BaseGenerator):
    """Tier 1 — JELET 2026 Paper-1 Q34 (area between powers of ln x)."""
    unit_id = "M09"; subject_id = "MATH"; template = "area_log_powers"
    difficulty = "hard"; tags = ["integral-calculus", "area", "logarithm"]

    _DATA = [(2, 3), (3, 4), (2, 4), (3, 5)]

    def make(self, rng: SeededRNG):
        m, n = _ints(rng.choice(self._DATA))
        x = sp.Symbol("x", positive=True)
        ans = sp.simplify(
            sp.integrate((sp.log(x)) ** m - (sp.log(x)) ** n, (x, 1, sp.E))
        )
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(ans + sp.E), sp.simplify(-ans), sp.simplify(ans - 1),
             sp.simplify(ans + 2 * sp.E)],
        )
        return {
            "stem": (
                f"The area bounded by $y=(\\ln x)^{{{m}}}$ and $y=(\\ln x)^{{{n}}}$, "
                f"$x>0$, is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Both curves meet at $x=1$ (where $\\ln x=0$) and at $x=e$ (where "
                    "$\\ln x=1$); between them $t^{m}>t^{n}$ once $t=\\ln x\\in(0,1)$ and "
                    "$m<n$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Intersections and ordering",
                     "bodyLatex": (
                         f"$t=\\ln x\\in[0,1]$ on $[1,e]$ and $t^{{{m}}}\\ge t^{{{n}}}$ there, "
                         f"so the upper curve is $y=(\\ln x)^{{{m}}}$."
                     )},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": (
                         f"$A=\\displaystyle\\int_1^{{e}}\\left((\\ln x)^{{{m}}}"
                         f"-(\\ln x)^{{{n}}}\\right)dx={latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: log-power area on [1, e] = {ans}.",
            },
        }


class M09AreaCircleAboveChord(BaseGenerator):
    """Tier 1 — WBJEE 2020 Q59 (region inside a circle and above a chord)."""
    unit_id = "M09"; subject_id = "MATH"; template = "area_circle_segment"
    difficulty = "hard"; tags = ["integral-calculus", "area", "circle"]

    _DATA = [(1, 1), (2, 2), (3, 2), (2, 1), (3, 1), (4, 3)]

    def make(self, rng: SeededRNG):
        r, c = _ints(rng.choice(self._DATA))
        x = sp.Symbol("x", real=True)
        # chord x + y = c with c < r*sqrt(2); the region is the circular segment
        # above the chord, integrated in x from c-r .. c (arc above the line).
        f = sp.sqrt(r * r - x**2) - (c - x)
        ans = sp.simplify(sp.integrate(f, (x, c - r, c)))
        assert ans.is_finite
        whole = sp.simplify(sp.integrate(sp.sqrt(r * r - x**2) - (c - x), (x, -r, r)))
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(sp.pi * r * r / 4 - sp.Rational(c * c, 2)),
             sp.simplify(sp.pi * r * r / 2), sp.simplify(ans + sp.pi),
             sp.simplify(sp.Rational(c * c, 2))],
        )
        return {
            "stem": (
                f"The area of the region "
                f"$\\left\\{{(x,y):x^{{2}}+y^{{2}}\\le {r * r},\\;x+y\\ge {c}\\right\\}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "The region is the circular segment cut off by the line $x+y=c$; "
                    "integrate (upper arc $-$ chord) over the $x$-range where the arc is above "
                    "the line."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Set up the integral",
                     "bodyLatex": (
                         f"The line meets the circle where "
                         f"$x^{{2}}+(\\text{{{c}}}-x)^{{2}}={r * r}$, i.e. at "
                         f"$x={c - r}$ and $x={c}$, so "
                         f"$A=\\displaystyle\\int_{{{c - r}}}^{{{c}}}\\left(\\sqrt{{{r * r}-x^{{2}}}}"
                         f"-({c}-x)\\right)dx$."
                     )},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": (
                         f"$A={latex_expr(ans)}$ (the naive full-semicircle minus triangle "
                         f"estimate ${latex_expr(whole)}$ is wrong because the region is only "
                         "the part above the chord inside the circle)."
                     )},
                ],
                "verification_note": f"sympy: circular-segment area = {ans}.",
            },
        }


class M09ExpTimesFHatF(BaseGenerator):
    """Tier 1 — JELET 2025 Q9 (the e^x[f + f'] cancellation)."""
    unit_id = "M09"; subject_id = "MATH"; template = "exp_f_plus_derivative"
    difficulty = "medium"; tags = ["integral-calculus", "indefinite-integral", "by-parts"]

    _DATA = [(1, 2, 0, 2), (2, 1, 1, 2), (1, 3, 0, 1), (2, 2, 1, 3),
             (1, 4, 0, 2), (3, 1, 0, 2), (2, 3, 2, 3), (1, 1, 0, 3)]

    def make(self, rng: SeededRNG):
        a, b, lo, hi = _ints(rng.choice(self._DATA))
        x = sp.Symbol("x", real=True)
        # f(x) = a x^2 + b x, integrand e^x [f + f'] = d/dx (e^x f)
        f = a * x**2 + b * x
        integrand = sp.exp(x) * (f + sp.diff(f, x))
        ans = sp.simplify(sp.integrate(integrand, (x, lo, hi)))
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(sp.integrate(sp.exp(x) * sp.diff(f, x), (x, lo, hi))),
             sp.simplify(sp.integrate(sp.exp(x) * f, (x, lo, hi))),
             sp.simplify(ans + 1), sp.simplify(ans - 1)],
        )
        return {
            "stem": (
                f"The value of $\\displaystyle\\int_{{{lo}}}^{{{hi}}}e^{{x}}"
                f"\\left[\\left({_cf(a, 'x^{2}')}+{_cf(b, 'x')}\\right)+\\dfrac{{d}}{{dx}}"
                f"\\left({_cf(a, 'x^{2}')}+{_cf(b, 'x')}\\right)\\right]dx$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "$\\dfrac{d}{dx}\\left[e^{x}f(x)\\right]=e^{x}\\left[f(x)+f'(x)\\right]$, "
                    "so the integral is simply $e^{x}f(x)$ evaluated at the limits."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Recognise the exact derivative",
                     "bodyLatex": (
                         f"With $f(x)={a}x^{{2}}+{b}x$ the integrand is exactly "
                         "$\\dfrac{d}{dx}\\left[e^{x}f(x)\\right]$."
                     )},
                    {"stepNumber": 2, "title": "Evaluate at the limits",
                     "bodyLatex": (
                         f"$\\left[e^{{x}}\\left({a}x^{{2}}+{b}x\\right)\\right]_{{{lo}}}^{{{hi}}}"
                         f"={latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: definite e^x(f+f') integral = {ans}.",
            },
        }


class M09SeriesLimitAntiderivative(BaseGenerator):
    """Tier 1 — JELET 2025 Q28 (sum an arithmetico-geometric series, then integrate)."""
    unit_id = "M09"; subject_id = "MATH"; template = "series_limit_antiderivative"
    difficulty = "hard"; tags = ["integral-calculus", "series", "indefinite-integral"]

    _DATA = [(2, 2, 2), (2, 1, 2), (3, 1, 2), (2, 3, 2), (4, 1, 3), (3, 2, 3)]

    def make(self, rng: SeededRNG):
        c, k, p = _ints(rng.choice(self._DATA))
        x = sp.Symbol("x", positive=True)
        # f(x) = sum_{n>=1} c n x^{k n - 1} = c x^{k-1}/(1-x^k)^2 for |x|<1;
        # SymPy does not close this series symbolically, so the identity is proven
        # by matching the closed form's Taylor coefficients term by term.
        f_closed = sp.simplify(c * x ** (k - 1) / (1 - x**k) ** 2)
        if k == 1:
            n_exp = "n-1"
            closed_tex = (f"\\dfrac{{{c}}}{{\\left(1-x\\right)^{{2}}}}")
        else:
            n_exp = f"{k}n-1"
            xpow = "x" if k - 1 == 1 else f"x^{{{k - 1}}}"
            closed_tex = (f"\\dfrac{{{c}{xpow}}}"
                          f"{{\\left(1-x^{{{k}}}\\right)^{{2}}}}")
        partial = sum(c * m * x ** (k * m - 1) for m in range(1, 10))
        lhs = sp.series(f_closed, x, 0, k * 9).removeO()
        rhs = sp.series(partial, x, 0, k * 9).removeO()
        assert sp.simplify(sp.expand(lhs - rhs)) == 0, "series identity"
        upper = sp.Rational(1, p)
        ans = sp.simplify(sp.integrate(f_closed, (x, 0, upper)))
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(c / (1 - upper**k)), sp.simplify(ans + 1),
             sp.simplify(ans - 1), sp.simplify(ans * 2)],
        )
        return {
            "stem": (
                f"If $f(x)=\\displaystyle\\sum_{{n=1}}^{{\\infty}}{c}n\\,x^{{{n_exp}}}$ for "
                f"$|x|<1$, then $\\displaystyle\\int_{{0}}^{{{latex_expr(upper)}}}f(x)\\,dx$ equals"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "The series is arithmetico-geometric: $\\sum_{n\\ge1}n r^{n}=r/(1-r)^2$ "
                    "with $r=x^{k}$, giving an elementary closed form to integrate."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Sum the series",
                     "bodyLatex": (
                         f"$f(x)={c}\\displaystyle\\sum_{{n\\ge1}}n"
                         f"\\left(x^{{{k}}}\\right)^{{n}}={closed_tex}$ for $|x|<1$."
                     )},
                    {"stepNumber": 2, "title": "Integrate",
                     "bodyLatex": (
                         f"$\\displaystyle\\int_0^{{{latex_expr(upper)}}}f(x)\\,dx="
                         f"{latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: symbolic summation identity checked; integral = {ans}.",
            },
        }


class M09QuotientRuleReverse(BaseGenerator):
    """Tier 1 — JELET 2025 Q33 (reverse quotient rule, x^n/(x^m+1)^2)."""
    unit_id = "M09"; subject_id = "MATH"; template = "quotient_rule_reverse"
    difficulty = "hard"; tags = ["integral-calculus", "indefinite-integral", "rational"]

    _DATA = [(2, 3, 1, 1), (3, 2, 2, 1), (2, 4, 1, 1), (4, 3, 1, 2),
             (3, 4, 1, 1), (2, 5, 2, 1)]

    def make(self, rng: SeededRNG):
        m, n, c, hi = _ints(rng.choice(self._DATA))
        x = sp.Symbol("x", positive=True)
        # d/dx [ -1/(m(n-1)(x^m + c)^(n-1)) ] = x^(m-1) / (x^m + c)^n
        F = -1 / (m * (n - 1) * (x**m + c) ** (n - 1))
        integrand = sp.simplify(sp.diff(F, x))
        ans = sp.simplify(F.subs(x, hi) - F.subs(x, 0))
        assert sp.simplify(ans - sp.integrate(integrand, (x, 0, hi))) == 0
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(sp.integrate(integrand, (x, 0, hi)) * m),
             sp.simplify(ans * (n - 1)), sp.simplify(ans + 1), sp.simplify(-ans)],
        )
        num_tex = "x" if m - 1 == 1 else f"x^{{{m - 1}}}"
        den_tex = f"\\left(x^{{{m}}}+{c}\\right)^{{{n}}}"
        # %-formatting (not f-strings) keeps the nested LaTeX braces readable
        step1 = ("$u=x^{%d}+%d$, $du=%d%s\\,dx$, so "
                 "$I=\\dfrac{1}{%d}\\displaystyle\\int u^{-%d}\\,du"
                 "=-\\dfrac{1}{%d(%d - 1)u^{%d}}$."
                 % (m, c, m, num_tex, m, n, m, n, n - 1))
        step2 = ("$\\left[\\dfrac{-1}{%d(%d - 1)\\left(x^{%d}+%d\\right)^{%d}}"
                 "\\right]_{0}^{%d}=%s$."
                 % (m, n, m, c, n - 1, hi, latex_expr(ans)))
        return {
            "stem": (
                f"The value of $\\displaystyle\\int_{{0}}^{{{hi}}}\\dfrac{{{num_tex}}}"
                f"{{{den_tex}}}\\,dx$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Recognise a reverse quotient/power rule: with $u=x^{m}+c$, "
                    "$du=m\\,x^{m-1}dx$, so "
                    "$\\dfrac{d}{dx}\\left[\\dfrac{-1}{m(n-1)(x^{m}+c)^{n-1}}\\right]="
                    "\\dfrac{x^{m-1}}{(x^{m}+c)^{n}}$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Substitute u = x^m + c",
                     "bodyLatex": step1},
                    {"stepNumber": 2, "title": "Evaluate at the limits",
                     "bodyLatex": step2},
                ],
                "verification_note": f"sympy: reverse-quotient definite integral = {ans}.",
            },
        }


class M09PartialFractionsLog(BaseGenerator):
    """Tier 2 — study-pack PRD01/SF01 (partial fractions; the M08 mistag's true home)."""
    unit_id = "M09"; subject_id = "MATH"; template = "partial_fractions_log"
    difficulty = "medium"; tags = ["integral-calculus", "indefinite-integral", "partial-fractions"]

    _DATA = [(1, 2, 0, 2), (1, 3, 0, 2), (2, 3, 1, 3), (1, 4, 1, 2),
             (2, 5, 0, 1), (1, 5, 0, 3), (3, 4, 1, 2), (2, 4, 0, 3)]

    def make(self, rng: SeededRNG):
        a, b, lo, hi = _ints(rng.choice(self._DATA))
        assert a != b
        x = sp.Symbol("x", real=True)
        f = 1 / ((x + a) * (x + b))
        # partial fractions 1/((x+a)(x+b)) = 1/(b-a) [1/(x+a) - 1/(x+b)]
        A_part = sp.Rational(1, b - a)
        pf = sp.simplify(A_part / (x + a) - A_part / (x + b))
        q = sp.Symbol("q", real=True)
        assert sp.simplify(pf - f) == 0
        ans = sp.simplify(sp.integrate(f, (x, lo, hi)))
        naive = sp.simplify(sp.integrate(f, x).subs(x, hi))  # forgetting the lower limit
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(ans - sp.log(sp.Rational(hi + a, hi + b)) / (b - a)),
             sp.simplify(-ans), sp.simplify(ans + 1), sp.simplify(ans - 1)],
        )
        return {
            "stem": (
                f"The value of $\\displaystyle\\int_{{{lo}}}^{{{hi}}}"
                f"\\dfrac{{dx}}{{(x+{a})(x+{b})}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Resolve into partial fractions "
                    "$\\dfrac{1}{(x+a)(x+b)}=\\dfrac{1}{b-a}\\left(\\dfrac{1}{x+a}"
                    "-\\dfrac{1}{x+b}\\right)$ and integrate each term logarithmically."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Partial fractions",
                     "bodyLatex": (
                         f"$\\dfrac{{1}}{{(x+{a})(x+{b})}}=\\dfrac{{1}}{{{b - a}}}"
                         f"\\left(\\dfrac{{1}}{{x+{a}}}-\\dfrac{{1}}{{x+{b}}}\\right)$."
                     )},
                    {"stepNumber": 2, "title": "Integrate and substitute the limits",
                     "bodyLatex": (
                         f"$I=\\dfrac{{1}}{{{b - a}}}\\left[\\ln\\left|\\dfrac{{x+{a}}}{{x+{b}}}"
                         f"\\right|\\right]_{{{lo}}}^{{{hi}}}={latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: logarithmic definite integral = {ans}.",
            },
        }


class M09StandardArctanForm(BaseGenerator):
    """Tier 2 — study-pack PRD01/SF02 (the 1/(x^2+a^2) arctangent standard form)."""
    unit_id = "M09"; subject_id = "MATH"; template = "standard_arctan_form"
    difficulty = "easy"; tags = ["integral-calculus", "indefinite-integral", "standard-form"]

    _DATA = [(1, 2, 1), (2, 3, 1), (1, 3, 2), (2, 1, 3), (3, 2, 1),
             (1, 4, 1), (2, 5, 2), (3, 4, 2)]

    def make(self, rng: SeededRNG):
        c, a, n = _ints(rng.choice(self._DATA))
        x = sp.Symbol("x", real=True)
        f = c / (x**2 + a * a)
        ans = sp.simplify(sp.integrate(f, (x, 0, n * a)))
        base = sp.Rational(c, a) * sp.atan(sp.Rational(n, 1))
        assert sp.simplify(ans - base) == 0
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(sp.Rational(c, a * a) * sp.atan(sp.Rational(n, 1))),
             sp.simplify(c * a * sp.atan(sp.Rational(n, 1))),
             sp.simplify(sp.Rational(c, a) * sp.atan(n * a)),
             sp.simplify(ans + sp.pi / 4)],
        )
        return {
            "stem": (
                f"The value of $\\displaystyle\\int_{{0}}^{{{n * a}}}"
                f"\\dfrac{{{c}\\,dx}}{{x^{{2}}+{a * a}}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "$\\displaystyle\\int\\dfrac{dx}{x^{2}+a^{2}}="
                    "\\dfrac{1}{a}\\tan^{-1}\\dfrac{x}{a}+C$ — the coefficient $1/a$, not "
                    "$1/a^{2}$, is the classic trap."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Apply the standard form",
                     "bodyLatex": (
                         f"$\\displaystyle\\int\\dfrac{{{c}\\,dx}}{{x^{{2}}+{a * a}}}="
                         f"\\dfrac{{{c}}}{{{a}}}\\tan^{{-1}}\\dfrac{{x}}{{{a}}}+C$."
                     )},
                    {"stepNumber": 2, "title": "Substitute the limits",
                     "bodyLatex": (
                         f"$I=\\dfrac{{{c}}}{{{a}}}\\left[\\tan^{{-1}}\\dfrac{{x}}{{{a}}}"
                         f"\\right]_{{0}}^{{{n * a}}}={latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: arctangent standard form = {ans}.",
            },
        }


class M09LogSubstitutionForm(BaseGenerator):
    """Tier 2 — study-pack PRD01/SF01 (the f'/f logarithmic standard form)."""
    unit_id = "M09"; subject_id = "MATH"; template = "log_form_standard"
    difficulty = "easy"; tags = ["integral-calculus", "indefinite-integral", "standard-form"]

    _DATA = [(1, 1, 1, 2), (2, 1, 1, 2), (1, 2, 2, 3), (3, 1, 2, 4),
             (2, 3, 1, 2), (1, 3, 1, 1), (4, 1, 1, 3)]

    def make(self, rng: SeededRNG):
        c, a, b, hi = _ints(rng.choice(self._DATA))
        x = sp.Symbol("x", real=True)
        # denominator f = a x^2 + 2 b x + c, numerator f' = 2 a x + 2 b
        den = a * x**2 + 2 * b * x + c
        num = sp.diff(den, x)
        f = num / den
        ans = sp.simplify(sp.integrate(f, (x, 0, hi)))
        exact = sp.simplify(sp.log(den.subs(x, hi)) - sp.log(den.subs(x, 0)))
        assert sp.simplify(ans - exact) == 0, (ans, exact)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(sp.log(den.subs(x, hi))),
             sp.simplify(-ans), sp.simplify(ans + sp.log(2)),
             sp.simplify(exact / 2)],
        )
        return {
            "stem": (
                f"The value of $\\displaystyle\\int_{{0}}^{{{hi}}}"
                f"\\dfrac{{{_cf(num, 'x', mult=True) if False else latex_expr(num)}}}{{"
                f"{_cf(a, 'x^{2}')}+{_cf(2 * b, 'x')}+{c}}}\\,dx$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "$\\displaystyle\\int\\dfrac{f'(x)}{f(x)}dx=\\ln|f(x)|+C$: check that the "
                    "numerator is exactly the derivative of the denominator."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Identify f'/f",
                     "bodyLatex": (
                         f"The denominator is $f(x)={_cf(a, 'x^{2}')}+{_cf(2 * b, 'x')}+{c}$ and its "
                         f"derivative is exactly the numerator."
                     )},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": (
                         f"$I=\\left[\\ln\\left({_cf(a, 'x^{2}')}+{_cf(2 * b, 'x')}+{c}\\right)\\right]_{{0}}"
                         f"^{{{hi}}}={latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: f'/f logarithmic form = {ans}.",
            },
        }


class M09ByPartsPolynomialLog(BaseGenerator):
    """Tier 1 — WBJEE 2019 Q28, study-pack PRD02 (integration by parts with a logarithm)."""
    unit_id = "M09"; subject_id = "MATH"; template = "by_parts_log"
    difficulty = "medium"; tags = ["integral-calculus", "indefinite-integral", "by-parts"]

    _DATA = [(1, 1, 2), (1, 2, 3), (2, 1, 2), (1, 1, 3), (2, 2, 2), (3, 1, 2)]

    def make(self, rng: SeededRNG):
        a, b, hi = _ints(rng.choice(self._DATA))
        x = sp.Symbol("x", positive=True)
        f = a * x * sp.log(b * x)
        ans = sp.simplify(sp.integrate(f, (x, 1, hi)))
        # by parts: u = ln(bx), dv = a x dx
        bp_val = sp.simplify(
            (sp.Rational(a, 2) * x**2 * sp.log(b * x)
             - sp.Rational(a, 4) * x**2).subs(x, hi)
            - (sp.Rational(a, 2) * x**2 * sp.log(b * x)
               - sp.Rational(a, 4) * x**2).subs(x, 1)
        )
        assert sp.simplify(ans - bp_val) == 0
        log_arg = f"\\ln({_cf(b, 'x')})"   # never prints the degenerate `1x`
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(sp.Rational(a * hi**2, 2) * sp.log(b * hi)),
             sp.simplify(sp.Rational(a * hi**2, 4) * sp.log(b * hi)),
             sp.simplify(-ans), sp.simplify(ans + 1)],
        )
        return {
            "stem": (
                f"The value of $\\displaystyle\\int_{{1}}^{{{hi}}}{_cf(a, 'x')}"
                f"\\ln({_cf(b, 'x')})\\,dx$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "By parts with ILATE: take $u=\\ln(bx)$ (the logarithm first) and "
                    "$dv=ax\\,dx$, so $\\int u\\,dv=uv-\\int v\\,du$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Choose u and dv",
                     "bodyLatex": (
                         f"$u={log_arg}$, $du=\\dfrac{{dx}}{{x}}$; "
                         f"$dv={_cf(a, 'x')}\\,dx$, "
                         f"$v=\\dfrac{{{_cf(a, 'x^{2}')}}}{{2}}$."
                     )},
                    {"stepNumber": 2, "title": "Apply parts and the limits",
                     "bodyLatex": (
                         f"$I=\\left[\\dfrac{{{_cf(a, 'x^{2}')}}}{{2}}{log_arg}-"
                         f"\\dfrac{{{_cf(a, 'x^{2}')}}}{{4}}\\right]_{{1}}^{{{hi}}}"
                         f"={latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: by-parts logarithmic integral = {ans}.",
            },
        }


class M09ByPartsExponential(BaseGenerator):
    """Tier 1 — WBJEE 2023/2022 by-parts family, study-pack PRD02 (x^n e^{ax}).
    (WBJEE-2026 Q19 shows the e^{2x}(3x-4) pattern.)"""
    unit_id = "M09"; subject_id = "MATH"; template = "by_parts_exponential"
    difficulty = "medium"; tags = ["integral-calculus", "indefinite-integral", "by-parts"]

    _DATA = [(1, 1, 1, 1), (1, 2, 1, 2), (2, 1, 1, 1), (1, 3, 2, 1),
             (2, 1, 2, 1), (1, 1, 3, 1), (3, 1, 1, 1)]

    def make(self, rng: SeededRNG):
        a, b, c, hi = _ints(rng.choice(self._DATA))
        x = sp.Symbol("x", real=True)
        f = x**a * sp.exp(b * x)
        ans = sp.simplify(sp.integrate(f, (x, 0, c)))
        assert ans.is_finite
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(sp.exp(b * c) * c**a), sp.simplify(ans - sp.Rational(1, b)),
             sp.simplify(-ans), sp.simplify(ans + 1)],
        )
        return {
            "stem": (
                f"The value of $\\displaystyle\\int_{{0}}^{{{c}}}x"
                f"{'^{' + str(a) + '}' if a > 1 else ''}e^{{{_cf(b, 'x')}}}\\,dx$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "By parts with ILATE: the algebraic factor is $u$ and $e^{ax}dx$ is $dv$; "
                    "the algebraic factor drops in degree at each application."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Apply parts",
                     "bodyLatex": (
                         f"$\\displaystyle\\int x"
                         f"{'^{' + str(a) + '}' if a > 1 else ''}e^{{{b}x}}dx$ is reduced "
                         f"to boundary terms plus a simpler exponential integral."
                     )},
                    {"stepNumber": 2, "title": "Substitute the limits",
                     "bodyLatex": f"$I={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: by-parts exponential integral = {ans}.",
            },
        }


class M09SubstitutionPowerU(BaseGenerator):
    """Tier 2 — study-pack PRD01 (u = x^2 + b style substitution)."""
    unit_id = "M09"; subject_id = "MATH"; template = "power_substitution"
    difficulty = "medium"; tags = ["integral-calculus", "indefinite-integral", "substitution"]

    _DATA = [(2, 1, 1, 3), (3, 1, 1, 2), (2, 2, 1, 2), (4, 1, 1, 2),
             (2, 1, 2, 3), (3, 2, 1, 3), (2, 3, 1, 2)]

    def make(self, rng: SeededRNG):
        n, b, c, hi = _ints(rng.choice(self._DATA))
        x = sp.Symbol("x", positive=True)
        f = x**n / (c + x ** (n + 1))
        ans = sp.simplify(sp.integrate(f, (x, 0, hi)))
        exact = sp.simplify(
            sp.log(hi ** (n + 1) + c) / (n + 1) - sp.log(c) / (n + 1)
        )
        assert sp.simplify(ans - exact) == 0, (ans, exact)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(exact * (n + 1)), sp.simplify(sp.log(hi ** (n + 1) + c)),
             sp.simplify(-ans), sp.simplify(ans + 1)],
        )
        return {
            "stem": (
                f"The value of $\\displaystyle\\int_{{0}}^{{{hi}}}\\dfrac{{x^{{{n}}}\\,dx}}"
                f"{{{c}+x^{{{n + 1}}}}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Put $u=c+x^{n+1}$, so $du=(n+1)x^{n}dx$; the integral becomes a "
                    "$\\ln$ form once the constant factor $1/(n+1)$ is pulled out."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Substitute",
                     "bodyLatex": (
                         f"$u={c}+x^{{{n + 1}}}$, $du={n + 1}x^{{{n}}}dx$, so "
                         f"$I=\\dfrac{{1}}{{{n + 1}}}\\displaystyle\\int\\dfrac{{du}}{{u}}$."
                     )},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": (
                         f"$I=\\dfrac{{1}}{{{n + 1}}}\\left[\\ln\\left({c}+x^{{{n + 1}}}"
                         f"\\right)\\right]_{{0}}^{{{hi}}}={latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: power-substitution integral = {ans}.",
            },
        }


class M09DefiniteByPartsPi(BaseGenerator):
    """Tier 2 — study-pack MCQ10 / WBJEE King-rule family (int x sin x on [0, pi])."""
    unit_id = "M09"; subject_id = "MATH"; template = "definite_by_parts_trig"
    difficulty = "medium"; tags = ["integral-calculus", "definite-integral", "by-parts"]

    _DATA = [(1, 1), (2, 1), (1, 2), (3, 1), (2, 2), (1, 3)]

    def make(self, rng: SeededRNG):
        c, n = _ints(rng.choice(self._DATA))
        x = sp.Symbol("x", real=True)
        f = c * x * sp.sin(n * x)
        ans = sp.simplify(sp.integrate(f, (x, 0, sp.pi)))
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(c * sp.pi), sp.simplify(c * sp.pi / 2), sp.simplify(-ans),
             sp.simplify(ans + 1)],
        )
        return {
            "stem": (
                f"The value of $\\displaystyle\\int_{{0}}^{{\\pi}}{_cf(c, 'x')}"
                f"\\sin({_cf(n, 'x')})\\,dx$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "By parts with $u=x$, $dv=\\sin(nx)dx$; the boundary term "
                    "$\\left[-x\\cos(nx)/n\\right]_0^{\\pi}$ carries the whole answer here."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "By parts",
                     "bodyLatex": (
                         f"$\\displaystyle\\int x\\sin({n}x)dx=-\\dfrac{{x\\cos({n}x)}}{{{n}}}"
                         f"+\\dfrac{{\\sin({n}x)}}{{{n * n}}}$."
                     )},
                    {"stepNumber": 2, "title": "Insert the limits",
                     "bodyLatex": (
                         f"$I={c}\\left[-\\dfrac{{x\\cos({n}x)}}{{{n}}}"
                         f"+\\dfrac{{\\sin({n}x)}}{{{n * n}}}\\right]_{{0}}^{{\\pi}}"
                         f"={latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: definite by-parts trigonometric integral = {ans}.",
            },
        }


class M09SubstitutionSqrtLinear(BaseGenerator):
    """Tier 2 — study-pack PRD01 (u = sqrt(ax+b) rationalising substitution)."""
    unit_id = "M09"; subject_id = "MATH"; template = "sqrt_substitution"
    difficulty = "medium"; tags = ["integral-calculus", "indefinite-integral", "substitution"]

    _DATA = [(1, 1, 4, 9), (2, 1, 4, 9), (1, 2, 1, 4), (1, 3, 4, 16),
             (2, 3, 1, 4), (1, 1, 9, 16), (3, 1, 4, 9)]

    def make(self, rng: SeededRNG):
        a, b, lo, hi = _ints(rng.choice(self._DATA))
        x = sp.Symbol("x", positive=True)
        f = 1 / (sp.sqrt(a * x + b) * sp.sqrt(x))
        # u = sqrt(a x + b) => x = (u^2-b)/a, dx = 2u/a du, so
        # dx/(sqrt(ax+b) sqrt(x)) = 2 du / (a sqrt((u^2-b)/a)) -> use integral directly
        ans = sp.simplify(sp.integrate(f, (x, lo, hi)))
        assert ans.is_finite
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(ans - 1), sp.simplify(-ans), sp.simplify(ans + 1),
             sp.simplify(sp.sqrt(hi) - sp.sqrt(lo))],
        )
        return {
            "stem": (
                f"The value of $\\displaystyle\\int_{{{lo}}}^{{{hi}}}\\dfrac{{dx}}"
                f"{{\\left(\\sqrt{{{_cf(a, 'x')}+{b}}}\\right)\\sqrt{{x}}}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "With $u=\\sqrt{ax+b}$ the integrand rationalises in $u$: "
                    "$x=(u^{2}-b)/a$ and $dx=2u\\,du/a$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Substitute",
                     "bodyLatex": (
                         f"$u=\\sqrt{{{a}x+{b}}}\\Rightarrow x=\\dfrac{{u^{{2}}-{b}}}{{{a}}}$, "
                         f"$dx=\\dfrac{{2u}}{{{a}}}du$."
                     )},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": (
                         f"$I=\\dfrac{{2}}{{\\sqrt{{{a}}}}}\\left[\\sqrt{{x}}\\right]_{{{lo}}}"
                         f"^{{{hi}}}={latex_expr(ans)}$ for this perfect-square form."
                     )},
                ],
                "verification_note": f"sympy: sqrt-substitution integral = {ans}.",
            },
        }


class M09TrigProductPower(BaseGenerator):
    """Tier 2 — syllabus 'standard forms' (int cos^n x sin x, p-substitution)."""
    unit_id = "M09"; subject_id = "MATH"; template = "trig_product_power"
    difficulty = "easy"; tags = ["integral-calculus", "indefinite-integral", "substitution"]

    _DATA = [(2, 2, 2), (3, 1, 2), (2, 1, 3), (4, 2, 2), (3, 2, 3), (2, 3, 4)]

    def make(self, rng: SeededRNG):
        n, c, k = _ints(rng.choice(self._DATA))
        x = sp.Symbol("x", real=True)
        f = c * sp.cos(x) ** n * sp.sin(x)
        lo, hi = 0, sp.Rational(k, 6) * sp.pi
        ans = sp.simplify(sp.integrate(f, (x, lo, hi)))
        exact = sp.simplify(
            sp.Rational(c, n + 1)
            * ((1 - sp.cos(hi) ** (n + 1)) - (1 - sp.cos(lo) ** (n + 1)))
        )
        assert sp.simplify(ans - exact) == 0
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(sp.Rational(c, n)), sp.simplify(-ans), sp.simplify(ans + 1),
             sp.simplify(sp.Rational(c, n + 1))],
        )
        cos_body = f"\\cos^{{{n}}}x\\sin x"
        return {
            "stem": (
                f"The value of $\\displaystyle\\int_{{0}}^{{{latex_expr(hi)}}}"
                f"{_cf(c, cos_body)}\\,dx$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Put $u=\\cos x$, $du=-\\sin x\\,dx$; then "
                    "$\\int\\cos^{n}x\\sin x\\,dx=-\\dfrac{\\cos^{n+1}x}{n+1}+C$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Substitute $u=\\cos x$",
                     "bodyLatex": (
                         f"$I=-{c}\\displaystyle\\int\\cos^{{{n}}}x\\,d(\\cos x)="
                         f"-\\dfrac{{{c}}}{{{n + 1}}}\\left[\\cos^{{{n + 1}}}x\\right]_{{0}}"
                         f"^{{{latex_expr(hi)}}}$."
                     )},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$I={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: cosine-power substitution = {ans}.",
            },
        }


class M09TrapezoidalRuleValue(BaseGenerator):
    """Tier 1 — JELET legacy 2017 Q8 / 2021 Q10 (trapezoidal rule on a tabulated f)."""
    unit_id = "M09"; subject_id = "MATH"; template = "trapezoidal_rule_value"
    difficulty = "medium"; tags = ["integral-calculus", "numerical-integration", "trapezoidal"]

    _DATA = [(1, 1, 4, 1), (1, 2, 3, 1), (2, 1, 3, 1), (1, 1, 3, 2),
             (1, 3, 4, 1), (2, 2, 4, 1)]

    def make(self, rng: SeededRNG):
        a, b, c, lo = _ints(rng.choice(self._DATA))
        # f(x) = a x^2 + b x + c on [lo, lo+2] with h = 1: T = (h/2)[f0 + 2 f1 + f2]
        x = sp.Symbol("x", real=True)
        f = a * x**2 + b * x + c
        x0, x1, x2 = lo, lo + 1, lo + 2
        h = sp.Integer(1)
        T = sp.simplify(h / 2 * (f.subs(x, x0) + 2 * f.subs(x, x1) + f.subs(x, x2)))
        # Simpson 1/3 (exact here) as the distractor: (h/3)[f0 + 4 f1 + f2]
        S = sp.simplify(h / 3 * (f.subs(x, x0) + 4 * f.subs(x, x1) + f.subs(x, x2)))
        exact = sp.simplify(sp.integrate(f, (x, x0, x2)))
        ans = T
        options, correct = _distinct_opts(
            rng, ans, [S, exact, sp.simplify(ans + 1)],
        )
        return {
            "stem": (
                f"Applying the trapezoidal rule with step $h=1$ to $f(x)={latex_expr(f)}$ on "
                f"$[{x0},{x2}]$, the value of $\\displaystyle\\int_{{{x0}}}^{{{x2}}}f(x)\\,dx$ "
                f"is approximated by"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Trapezoidal rule with two sub-intervals: "
                    "$T=\\dfrac{h}{2}\\left[f(x_0)+2f(x_1)+f(x_2)\\right]$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Ordinates",
                     "bodyLatex": (
                         f"$f({x0})={latex_expr(f.subs(x, x0))}$, "
                         f"$f({x1})={latex_expr(f.subs(x, x1))}$, "
                         f"$f({x2})={latex_expr(f.subs(x, x2))}$."
                     )},
                    {"stepNumber": 2, "title": "Trapezoidal sum",
                     "bodyLatex": (
                         f"$T=\\dfrac{{1}}{{2}}\\left[(f({x0}))+2(f({x1}))+(f({x2}))"
                         f"\\right]={latex_expr(ans)}$ "
                         f"(the Simpson value ${latex_expr(S)}$ is the coefficient trap)."
                     )},
                ],
                "verification_note": f"sympy: trapezoidal sum = {ans}; exact integral = {exact}.",
            },
        }


class M09SimpsonsRuleValue(BaseGenerator):
    """Tier 1 — JELET legacy 2019 Q17 / 2017 Q6 (Simpson's 1/3 rule)."""
    unit_id = "M09"; subject_id = "MATH"; template = "simpsons_rule_value"
    difficulty = "medium"; tags = ["integral-calculus", "numerical-integration", "simpson"]

    _DATA = [(1, 1, 2, 0), (2, 1, 1, 0), (1, 2, 1, 1), (3, 1, 1, 0), (1, 1, 3, 1)]

    def make(self, rng: SeededRNG):
        k, b, c, lo = _ints(rng.choice(self._DATA))
        x = sp.Symbol("x", real=True)
        f = k * sp.exp(b * x) + c
        x0, x1, x2 = lo, lo + 1, lo + 2
        h = sp.Integer(1)
        S = sp.simplify(h / 3 * (f.subs(x, x0) + 4 * f.subs(x, x1) + f.subs(x, x2)))
        T = sp.simplify(h / 2 * (f.subs(x, x0) + 2 * f.subs(x, x1) + f.subs(x, x2)))
        exact = sp.simplify(sp.integrate(f, (x, x0, x2)))
        ans = S
        options, correct = _distinct_opts(
            rng, ans, [T, sp.simplify(ans / 2), sp.simplify(ans + 1)],
        )
        return {
            "stem": (
                f"Applying Simpson's $\\dfrac{{1}}{{3}}$ rule with step $h=1$ to "
                f"$f(x)={latex_expr(f)}$ on $[{x0},{x2}]$, the approximation to "
                f"$\\displaystyle\\int_{{{x0}}}^{{{x2}}}f(x)\\,dx$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Simpson's $\\frac13$ rule with two sub-intervals: "
                    "$S=\\dfrac{h}{3}\\left[f(x_0)+4f(x_1)+f(x_2)\\right]$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Ordinates",
                     "bodyLatex": (
                         f"$f({x0})={latex_expr(f.subs(x, x0))}$, "
                         f"$f({x1})={latex_expr(f.subs(x, x1))}$, "
                         f"$f({x2})={latex_expr(f.subs(x, x2))}$."
                     )},
                    {"stepNumber": 2, "title": "Simpson sum",
                     "bodyLatex": (
                         f"$S=\\dfrac{{1}}{{3}}\\left[(f({x0}))"
                         f"+4(f({x1}))+(f({x2}))\\right]={latex_expr(ans)}$ "
                         f"(trapezoidal would give ${latex_expr(T)}$)."
                     )},
                ],
                "verification_note": f"sympy: Simpson 1/3 sum = {ans}; exact = {exact}.",
            },
        }


class M09OddFunctionSymmetricZero(BaseGenerator):
    """Tier 1 — JELET 2023 Q25, WBJEE 2019 Q30 (odd factor forces the integral to 0)."""
    unit_id = "M09"; subject_id = "MATH"; template = "odd_function_zero"
    difficulty = "easy"; tags = ["integral-calculus", "definite-integral", "symmetry"]

    _DATA = [(1, 1), (3, 1), (1, 2), (3, 2), (5, 1), (1, 3)]

    def make(self, rng: SeededRNG):
        m, a = _ints(rng.choice(self._DATA))
        assert m % 2 == 1
        x = sp.Symbol("x", real=True)
        # x^m (3+x^2)/(1+x^2): odd numerator against an even weight -> exact 0
        f = x**m * (3 + x**2) / (1 + x**2)
        assert sp.simplify(f.subs(x, -x) + f) == 0
        ans = sp.simplify(sp.integrate(f, (x, -a, a)))
        assert sp.simplify(ans) == 0, ans
        even = sp.simplify(sp.integrate(x**2 * (3 + x**2) / (1 + x**2), (x, -a, a)))
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(even), sp.Integer(a), sp.Integer(1), sp.Integer(-a)],
        )
        return {
            "stem": (
                f"The value of $\\displaystyle\\int_{{-{a}}}^{{{a}}}\\dfrac{{"
                f"{_cf(m, 'x', mult=True) if m == 1 else 'x^{' + str(m) + '}'}"
                f"\\left(3+x^{{2}}\\right)}}{{1+x^{{2}}}}\\,dx$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "If $f(-x)=-f(x)$ on a symmetric interval then $\\int_{-a}^{a}f(x)\\,dx=0$; "
                    "an odd power of $x$ multiplied by even factors is odd."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Test the parity",
                     "bodyLatex": (
                         f"$(-x)^{{{m}}}=-x^{{{m}}}$ because $m={m}$ is odd, while "
                         "$3+x^{2}$ and $1+x^{2}$ are even, so the integrand is odd."
                     )},
                    {"stepNumber": 2, "title": "Conclude",
                     "bodyLatex": f"$\\displaystyle\\int_{{-{a}}}^{{{a}}}f(x)\\,dx=0$."},
                ],
                "verification_note": f"sympy: odd integrand over [-{a},{a}] = {ans}.",
            },
        }


class M09AreaFirstQuadrantLineParabola(BaseGenerator):
    """Tier 2 — syllabus 'area of bounded planar regions' (line meeting a parabola)."""
    unit_id = "M09"; subject_id = "MATH"; template = "area_line_parabola"
    difficulty = "medium"; tags = ["integral-calculus", "area"]

    _DATA = [(1, 1), (2, 1), (1, 2), (2, 3), (3, 1), (1, 3)]

    def make(self, rng: SeededRNG):
        a, c = _ints(rng.choice(self._DATA))
        x = sp.Symbol("x", real=True)
        # y = c + x and y = a x^2 meet at a x^2 - x - c = 0
        roots = sp.solve(sp.Eq(a * x**2, c + x), x)
        r1, r2 = sorted(roots, key=lambda r: sp.N(r))
        ans = sp.simplify(sp.integrate((c + x) - a * x**2, (x, r1, r2)))
        assert sp.simplify(ans - (sp.sqrt(1 + 4 * a * c)) ** 3 / (6 * a * a)) == 0
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(ans * 2), sp.simplify(ans / 2), sp.simplify(ans + 1),
             sp.simplify(sp.Rational(1, 2) + c)],
        )
        return {
            "stem": (
                f"The area of the region bounded by the line $y={c}+x$ and the parabola "
                f"$y={_cf(a, 'x^{2}')}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Solve for the two intersection abscissae, then integrate "
                    "$(\\text{upper}-\\text{lower})$ between them."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Intersections",
                     "bodyLatex": (
                         f"${a}x^{{2}}={c}+x$ gives $x=\\dfrac{{1\\pm"
                         f"\\sqrt{{{1 + 4 * a * c}}}}}{{{2 * a}}}$."
                     )},
                    {"stepNumber": 2, "title": "Integrate the height",
                     "bodyLatex": (
                         f"$A=\\displaystyle\\int_{{{latex_expr(r1)}}}^{{{latex_expr(r2)}}}"
                         f"\\left({c}+x-{a}x^{{2}}\\right)dx={latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: line-parabola area = {ans}.",
            },
        }


class M09AreaSinAbs(BaseGenerator):
    """Tier 2 — study-pack MCQ08 / M09-CMP01 (geometric area needs |sin x|)."""
    unit_id = "M09"; subject_id = "MATH"; template = "area_modulus_sine"
    difficulty = "medium"; tags = ["integral-calculus", "area", "modulus"]

    _DATA = [(2, 2), (3, 1), (2, 3), (4, 1), (2, 4), (3, 2)]

    def make(self, rng: SeededRNG):
        n, hi_period = _ints(rng.choice(self._DATA))
        n = sp.Integer(n)
        x = sp.Symbol("x", real=True)
        hi = sp.pi * hi_period
        # |sin x| = (-1)^k sin x on each half-loop, so one loop encloses area 2
        loop = sp.simplify(sp.integrate(-sp.sin(x), (x, sp.pi, 2 * sp.pi)))
        assert loop == 2, loop
        ans = sp.simplify(n * 2 * hi_period)
        assert sp.simplify(sp.integrate(n * sp.Abs(sp.sin(x)), (x, 0, sp.pi))) == 2 * n
        signed = sp.simplify(sp.integrate(n * sp.sin(x), (x, 0, hi)))
        options, correct = _distinct_opts(
            rng, ans,
            [sp.Integer(signed), sp.Integer(n), sp.Integer(n * hi_period),
             sp.simplify(ans + 2)],
        )
        y_body = "|\\sin x|"
        x_end = _cf(hi_period, "\\pi")
        return {
            "stem": (
                f"The area bounded by $y={_cf(n, y_body)}$, the $x$-axis, $x=0$ and "
                f"$x={x_end}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Geometric area is $\\int|f|$, never $\\int f$: each half-loop of "
                    "$\\sin x$ contributes $2$, and $|\\sin x|$ is non-negative throughout."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Count the loops",
                     "bodyLatex": (
                         f"$[0,{hi_period}\\pi]$ contains ${hi_period}$ full period(s), i.e. "
                         f"${2 * hi_period}$ half-loops of area $2$ each for "
                         f"${n}\\sin x$."
                     )},
                    {"stepNumber": 2, "title": "Add them",
                     "bodyLatex": (
                         f"$A={n}\\cdot 2\\cdot{hi_period}={latex_expr(ans)}$ "
                         f"(the signed integral would be ${latex_expr(signed)}$)."
                     )},
                ],
                "verification_note": f"sympy: |sin| area = {ans}; signed = {signed}.",
            },
        }


class M09AreaUnderLog(BaseGenerator):
    """Tier 2 — syllabus area + by-parts (area between ln x, the axes and x = e^k)."""
    unit_id = "M09"; subject_id = "MATH"; template = "area_under_log"
    difficulty = "medium"; tags = ["integral-calculus", "area", "logarithm"]

    _DATA = [(2, 2), (3, 2), (2, 3), (4, 2), (3, 3), (5, 2)]

    def make(self, rng: SeededRNG):
        n, k = _ints(rng.choice(self._DATA))
        n = sp.Integer(n)
        x = sp.Symbol("x", positive=True)
        a = sp.exp(k)
        # ln x >= 0 on [1, e^k], so the geometric area is the plain integral there
        ans = sp.simplify(n * sp.integrate(sp.log(x), (x, 1, a)))
        exact = sp.simplify(n * (a * (k - 1) + 1))
        assert sp.simplify(ans - exact) == 0, (ans, exact)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(n * a * k), sp.simplify(n * a), sp.simplify(ans - n * a),
             sp.simplify(n * (a * k - 1))],
        )
        return {
            "stem": (
                f"The area bounded by $y={n}\\ln x$, the $x$-axis, $x=1$ and "
                f"$x=e^{{{k}}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "On $[1,e^{k}]$ we have $\\ln x\\ge 0$, so the area is "
                    "$n\\int_1^{e^{k}}\\ln x\\,dx$, evaluated by parts as $x\\ln x-x$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "By parts",
                     "bodyLatex": (
                         "$\\displaystyle\\int\\ln x\\,dx=x\\ln x-x+C$ "
                         "(take $u=\\ln x$, $dv=dx$)."
                     )},
                    {"stepNumber": 2, "title": "Substitute the limits",
                     "bodyLatex": (
                         f"$A={n}\\left[x\\ln x-x\\right]_{{1}}^{{e^{{{k}}}}}"
                         f"={latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: logarithmic area = {ans}.",
            },
        }


class M09DefiniteTrigSquare(BaseGenerator):
    """Tier 2 — study-pack MCQ09 (Wallis/double-angle for sin^2 on [0, pi/2])."""
    unit_id = "M09"; subject_id = "MATH"; template = "definite_trig_square"
    difficulty = "easy"; tags = ["integral-calculus", "definite-integral", "wallis"]

    _DATA = [(1, 1, 1), (2, 1, 1), (1, 2, 1), (3, 1, 1), (1, 1, 2), (2, 2, 1)]
    _WHICH = ["\\sin^{2}", "\\cos^{2}"]

    def make(self, rng: SeededRNG):
        c, k, which = _ints(rng.choice(self._DATA))
        x = sp.Symbol("x", real=True)
        f = c * sp.sin(x) ** 2 if which == 1 else c * sp.cos(x) ** 2
        hi = sp.Rational(k, 2) * sp.pi
        ans = sp.simplify(sp.integrate(f, (x, 0, hi)))
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(c * hi), sp.simplify(c * hi / 4), sp.Integer(c),
             sp.simplify(ans + 1)],
        )
        name = self._WHICH[which - 1]
        return {
            "stem": (
                f"The value of $\\displaystyle\\int_{{0}}^{{{latex_expr(hi)}}}"
                f"{_cf(c, name + ' x')}\\,dx$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Use $\\sin^{2}x=\\frac{1-\\cos 2x}{2}$ (or "
                    "$\\cos^{2}x=\\frac{1+\\cos 2x}{2}$); on a whole number of half-periods the "
                    "oscillating cosine term integrates away."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Linearise",
                     "bodyLatex": (
                         f"${c}{name} x=\\dfrac{{{c}}}{{2}}"
                         + ("(1-\\cos 2x)" if which == 1 else "(1+\\cos 2x)")
                         + "$."
                     )},
                    {"stepNumber": 2, "title": "Integrate",
                     "bodyLatex": f"$I={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: squared-trigonometic definite integral = {ans}.",
            },
        }


class M09AreaRatioSplitLine(BaseGenerator):
    """Tier 1 — JEE Main 2026 Q5 pattern (a vertical line splits an enclosed area)."""
    unit_id = "M09"; subject_id = "MATH"; template = "area_ratio_split"
    difficulty = "hard"; tags = ["integral-calculus", "area", "ratio"]

    # (a, c) chosen so that a x^2 = c + 7x has two real roots with an interior split.
    _DATA = [(1, 3, 3), (1, 2, 4), (1, 4, 5), (1, 5, 3), (2, 3, 4), (1, 6, 4)]

    def make(self, rng: SeededRNG):
        a, c, split = _ints(rng.choice(self._DATA))
        x = sp.Symbol("x", real=True)
        lower = a * x**2
        upper = c + 7 * x
        roots = sorted(sp.solve(sp.Eq(lower, upper), x), key=lambda r: sp.N(r))
        r1, r2 = roots
        assert sp.N(r1) < split < sp.N(r2), (r1, r2, split)
        A1 = sp.simplify(sp.integrate(upper - lower, (x, r1, split)))
        A2 = sp.simplify(sp.integrate(upper - lower, (x, split, r2)))
        ratio = sp.simplify(A1 / A2)
        ans = sp.simplify(A1 + A2)
        options, correct = _distinct_opts(
            rng, ans,
            [sp.simplify(A1), sp.simplify(A2), sp.simplify(ratio), sp.simplify(2 * A1)],
        )
        lower_tex = "x^{2}" if a == 1 else f"{a}x^{{2}}"
        return {
            "stem": (
                f"The line $x={split}$ divides the area enclosed by $y={c}+7x$ and "
                f"$y={lower_tex}$ into pieces of areas $A_1$ (left of the line) and "
                f"$A_2$ (right of the line). The total enclosed area $A_1+A_2$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Locate both intersection abscissae, integrate the vertical gap "
                    "$(\\text{line}-\\text{parabola})$ over each piece, then add."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Intersections",
                     "bodyLatex": (
                         f"${c}+7x={lower_tex}$ gives "
                         f"$x={latex_expr(r1)}$ and $x={latex_expr(r2)}$."
                     )},
                    {"stepNumber": 2, "title": "Both pieces",
                     "bodyLatex": (
                         f"$A_1={latex_expr(A1)}$, $A_2={latex_expr(A2)}$, hence "
                         f"$A_1+A_2={latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: split areas {A1} + {A2} = {ans}.",
            },
        }
