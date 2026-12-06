"""M03 · Complex Numbers — SymPy-verified procedural generators.

Modulus, product real-part, quotient real-part, and square real-part of complex
numbers. Modulus uses Pythagorean triples so the answer is always a clean integer.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class M03Modulus(BaseGenerator):
    unit_id = "M03"; subject_id = "MATH"; template = "complex_modulus"
    difficulty = "easy"; tags = ["complex-numbers", "modulus"]

    def make(self, rng: SeededRNG):
        a, b = rng.choice([(3, 4), (5, 12), (6, 8), (8, 15), (9, 12), (20, 21),
                           (7, 24), (12, 16), (15, 20), (10, 24), (9, 40), (28, 45)])
        a = sp.Integer(a); b = sp.Integer(b)
        modulus = sp.simplify(sp.sqrt(a**2 + b**2))
        values = [modulus, a, b, sp.sqrt(a**2 + b**2) + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [modulus, modulus + 1, modulus - 1, modulus + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"The modulus of the complex number $z={a}+{b}i$ with $a={a}$, $b={b}$ is",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$|z|=\\sqrt{a^2+b^2}$ for $z=a+bi$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the modulus formula",
                     "bodyLatex": f"$|z| = \\sqrt{{a^2+b^2}} = \\sqrt{{{a}^2+{b}^2}} = {latex_expr(modulus)}$."},
                ],
                "verification_note": f"sympy: |z| = sqrt(a^2+b^2) = {modulus}.",
            },
        }


class M03MultiplyReal(BaseGenerator):
    unit_id = "M03"; subject_id = "MATH"; template = "complex_multiply_real"
    difficulty = "medium"; tags = ["complex-numbers", "multiplication"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        b = sp.Integer(rng.choice([1, 2, 3]))
        c = sp.Integer(rng.choice([2, 3]))
        d = sp.Integer(rng.choice([1, 2]))
        real = sp.simplify(a * c - b * d)
        values = [real, a * c + b * d, -real, a * d - b * c]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [real, real + 1, real - 1, real + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $z_1={a}+{b}i$ and $z_2={c}+{d}i$ with $a={a}$, $b={b}$, $c={c}$, "
                f"$d={d}$, the real part of $z_1 z_2$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$(a+bi)(c+di)=(ac-bd)+(ad+bc)i$, so the real part is $ac-bd$.",
                "steps": [
                    {"stepNumber": 1, "title": "Multiply",
                     "bodyLatex": f"$z_1 z_2 = ({a}\\cdot{c} - {b}\\cdot{d}) + ({a}\\cdot{d}+{b}\\cdot{c})i$, real part $= {latex_expr(real)}$."},
                ],
                "verification_note": f"sympy: Re(z1*z2) = a*c - b*d = {real}.",
            },
        }


class M03DivideReal(BaseGenerator):
    unit_id = "M03"; subject_id = "MATH"; template = "complex_divide_real"
    difficulty = "hard"; tags = ["complex-numbers", "division"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        b = sp.Integer(rng.choice([1, 2]))
        c = sp.Integer(rng.choice([1, 2]))
        d = sp.Integer(rng.choice([1, 2, 3]))
        denom = sp.simplify(c**2 + d**2)
        real = sp.simplify((a * c + b * d) / denom)
        values = [real, (a * c - b * d) / denom, -real, (a * d + b * c) / denom]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [real, real + sp.Rational(1, 2), real - sp.Rational(1, 2), real + 1]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $z_1={a}+{b}i$ and $z_2={c}+{d}i$ with $a={a}$, $b={b}$, $c={c}$, "
                f"$d={d}$, the real part of $z_1/z_2$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\dfrac{z_1}{z_2}=\\dfrac{z_1\\bar{z_2}}{|z_2|^2}$, so the real part is $\\dfrac{ac+bd}{c^2+d^2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Rationalise the denominator",
                     "bodyLatex": "Real part $= \\frac{ac+bd}{c^2+d^2} = \\frac{" + str(a * c + b * d) + "}{" + latex_expr(denom) + "} = " + latex_expr(real) + "$."},
                ],
                "verification_note": f"sympy: Re(z1/z2) = (a*c+b*d)/(c^2+d^2) = {real}.",
            },
        }


class M03SquareReal(BaseGenerator):
    unit_id = "M03"; subject_id = "MATH"; template = "complex_square_real"
    difficulty = "medium"; tags = ["complex-numbers", "powers"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        b = sp.Integer(rng.choice([1, 2, 3, 4]))
        real = sp.simplify(a**2 - b**2)
        values = [real, a**2 + b**2, -real, 2 * a * b]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [real, real + 1, real - 1, real + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"If $z={a}+{b}i$ with $a={a}$, $b={b}$, the real part of $z^2$ is",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$(a+bi)^2=(a^2-b^2)+2abi$, so the real part is $a^2-b^2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Square the complex number",
                     "bodyLatex": f"$z^2 = ({a}^2 - {b}^2) + 2ab\\,i$, real part $= {a}^2 - {b}^2 = {latex_expr(real)}$."},
                ],
                "verification_note": f"sympy: Re(z^2) = a^2 - b^2 = {real}.",
            },
        }


# --------------------------------------------------------------------------- #
# Phase 20 — tier-tagged additions (16 templates, 4 questions each).
# Tier 1 (PYQ-backed, exam/year trace in docs/phases/phase-20/record.md) and
# tier 2 (canonical gap-fill, scope-justified). All answers are real numbers
# (integer/rational/surd) computed by SymPy; stems state every drawn parameter
# in canonical ``$a=3$`` form so verify_bank.py SPECS can re-derive them.
# --------------------------------------------------------------------------- #
def _dw(ans, cands, k=3, positive=False):
    """First ``k`` slip values distinct from ``ans`` and each other; pads ans±1, ±2…."""
    out = []
    for v in list(cands) + [ans + t for s_ in range(1, 12) for t in (s_, -s_)]:
        v = sp.simplify(v)
        if not v.is_finite or sp.simplify(v - ans) == 0:
            continue
        if positive and not (v > 0):
            continue
        if all(sp.simplify(v - w) != 0 for w in out):
            out.append(v)
        if len(out) == k:
            break
    if len(out) < k:
        raise AssertionError("not enough distinct distractors")
    return out


# Pythagorean triples (leg1, leg2, hyp) used to keep surds exact integers.
_TRIPS = [(3, 4, 5), (4, 3, 5), (6, 8, 10), (8, 6, 10), (5, 12, 13), (12, 5, 13),
          (8, 15, 17), (15, 8, 17), (9, 12, 15), (12, 9, 15), (12, 16, 20),
          (16, 12, 20), (7, 24, 25), (24, 7, 25), (20, 21, 29), (21, 20, 29),
          (9, 40, 41), (40, 9, 41), (28, 45, 53), (45, 28, 53), (11, 60, 61),
          (60, 11, 61), (16, 30, 34), (30, 16, 34), (35, 12, 37), (12, 35, 37)]


class M03ConjugateLinear(BaseGenerator):
    """Tier 1 (JEE Main 2026 M03): real x, y from a complex rational equation."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_conjugate_linear"
    difficulty = "medium"; tags = ["complex-numbers", "equations"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        b = sp.Integer(rng.choice([1, 2, 3, 4]))
        c = sp.Integer(rng.choice([1, 2, 3, 4]))
        d = sp.Integer(rng.choice([-2, -1, 1, 2]))
        e = sp.Integer(rng.choice([2, 3, 4, 5]))
        if a == b:
            raise AssertionError("a == b makes the system singular")
        u = sp.simplify((-b * c - d) / (a - b))          # u = x/(1+a^2)
        v = sp.simplify((d + a * c) / (a - b))           # v = y/(1+b^2)
        x = sp.simplify(u * (1 + a**2)); y = sp.simplify(v * (1 + b**2))
        ans = sp.simplify(e * (x - y))
        if not ans.is_integer or ans == 0:
            raise AssertionError("non-integer or zero target value")
        slips = _dw(ans, [e * (x + y), e * (y - x), e * x, ans - e])
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Let $x$ and $y$ be real numbers such that "
                f"$\\dfrac{{x}}{{1+ai}}+\\dfrac{{y}}{{1+bi}}=c+di$ ($i=\\sqrt{{-1}}$), "
                f"where $a={a}$, $b={b}$, $c={c}$, $d={d}$ and $e={e}$. "
                f"Then the value of $e\\left(x-y\\right)$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\dfrac{1}{1+ai}=\\dfrac{1-ai}{1+a^2}$; equate real and imaginary parts, solve the $2\\times2$ linear system for $x,y$.",
                "steps": [
                    {"stepNumber": 1, "title": "Rationalise both denominators",
                     "bodyLatex": (f"$\\dfrac{{x}}{{1+ai}}+\\dfrac{{y}}{{1+bi}}=\\dfrac{{x(1-ai)}}{{1+a^2}}+\\dfrac{{y(1-bi)}}{{1+b^2}}$; "
                                   f"with $u=\\dfrac{{x}}{{1+a^2}}$, $v=\\dfrac{{y}}{{1+b^2}}$: $u+v={c}$ and $au+bv={-d}$.")},
                    {"stepNumber": 2, "title": "Solve for u and v",
                     "bodyLatex": f"$v=\\dfrac{{d+ac}}{{a-b}}={latex_expr(v)}$, $u=\\dfrac{{-bc-d}}{{a-b}}={latex_expr(u)}$, so $x=(1+a^2)u={latex_expr(x)}$ and $y=(1+b^2)v={latex_expr(y)}$."},
                    {"stepNumber": 3, "title": "Evaluate the target",
                     "bodyLatex": f"${e}(x-y) = {e}\\left({latex_expr(x)}-{latex_expr(y)}\\right) = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: x=(1+a^2)(-bc-d)/(a-b), y=(1+b^2)(d+ac)/(a-b), e(x-y) = {ans}.",
            },
        }


class M03AbsLinearDecomp(BaseGenerator):
    """Tier 1 (JEE Main 2024): |z+p| = alpha*z + beta*(1+i) with alpha,beta real."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_abs_linear_decomp"
    difficulty = "hard"; tags = ["complex-numbers", "modulus"]

    def make(self, rng: SeededRNG):
        U, v, r = rng.choice(_TRIPS)
        p = sp.Integer(rng.choice([1, 2]))
        s = sp.Integer(rng.choice([1, -1]))
        a = sp.Integer(U) - p
        b = s * sp.Integer(v)
        if a <= 0 or a == b:
            raise AssertionError("degenerate draw")
        radius = sp.sqrt((a + p) ** 2 + b ** 2)
        if not radius.is_integer:
            raise AssertionError("non-integer modulus")
        # alpha(a - b) = r, beta = -alpha*b  =>  alpha + beta = alpha*(1-b)
        alpha = sp.simplify(radius / (a - b))
        ans = sp.simplify(alpha * (1 - b))
        slips = _dw(ans, [radius * (1 + b) / (a - b), radius / (a - b),
                          -ans, radius * (1 - b) / (a + b)])
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $z=a+bi$ ($i=\\sqrt{{-1}}$) is such that $|z+p|=\\alpha z+\\beta(1+i)$ "
                f"with real $\\alpha,\\beta$, where $a={a}$, $b={b}$, $p={p}$, "
                f"then $\\alpha+\\beta$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Write $\\alpha z+\\beta(1+i)=(\\alpha a+\\beta)+(\\alpha b+\\beta)i$ and equate to the real number $|z+p|$.",
                "steps": [
                    {"stepNumber": 1, "title": "Compute the modulus",
                     "bodyLatex": f"$|z+p|=|(a+p)+bi|=\\sqrt{{(a+p)^2+b^2}}=\\sqrt{{{latex_expr((a+p)**2)}+{latex_expr(b**2)}}}={latex_expr(radius)}$."},
                    {"stepNumber": 2, "title": "Equate components",
                     "bodyLatex": f"$\\alpha a+\\beta={latex_expr(radius)}$ and $\\alpha b+\\beta=0$; subtracting gives $\\alpha(a-b)={latex_expr(radius)}$, so $\\alpha={latex_expr(alpha)}$ and $\\beta=-\\alpha b={latex_expr(-alpha*b)}$."},
                    {"stepNumber": 3, "title": "Add",
                     "bodyLatex": f"$\\alpha+\\beta=\\alpha(1-b)={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: r=sqrt((a+p)^2+b^2), alpha=r/(a-b), beta=-b*alpha, alpha+beta = {ans}.",
            },
        }


class M03ModulusSumEq(BaseGenerator):
    """Tier 1 (JEE Main 2019): |z| + z = A + Bi, find |z|."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_modulus_sum_eq"
    difficulty = "easy"; tags = ["complex-numbers", "modulus"]

    def make(self, rng: SeededRNG):
        x, y, m = rng.choice(_TRIPS)
        s = sp.Integer(rng.choice([1, -1]))
        A = sp.Integer(m) + sp.Integer(x)
        B = s * sp.Integer(y)
        ans = sp.Integer(m)
        slips = _dw(ans, [(A**2 - B**2) / (2 * A), (A**2 + B**2) / A, A, ans + 1],
                    positive=True)
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Let $z$ be a complex number such that $|z|+z=A+Bi$ ($i=\\sqrt{{-1}}$), "
                f"where $A={A}$ and $B={B}$. Then $|z|$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Writing $z=A+Bi-|z|$ and squaring gives $|z|=\\dfrac{A^2+B^2}{2A}$ (needs $A>0$).",
                "steps": [
                    {"stepNumber": 1, "title": "Isolate z",
                     "bodyLatex": f"$z=A+Bi-|z|$; hence $\\operatorname{{Re}}(z)=A-|z|$ and $\\operatorname{{Im}}(z)=B$."},
                    {"stepNumber": 2, "title": "Square and solve",
                     "bodyLatex": f"$|z|^2=(A-|z|)^2+B^2 \\Rightarrow 2A|z|=A^2+B^2=\\dfrac{{{latex_expr(A**2)}+{latex_expr(B**2)}}}{{1}}$, so $|z|=\\dfrac{{A^2+B^2}}{{2A}}=\\dfrac{{{latex_expr(A**2+B**2)}}}{{{latex_expr(2*A)}}}={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: |z| = (A^2+B^2)/(2A) = {ans}.",
            },
        }


class M03RootModulusSum(BaseGenerator):
    """Tier 1 (JEE Main 2026 / JELET 2024 Q33): sum of squared moduli of the roots."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_root_modulus_sum"
    difficulty = "hard"; tags = ["complex-numbers", "roots"]

    def make(self, rng: SeededRNG):
        pool = [-3, -2, -1, 0, 1, 2, 3]
        u, v = sp.Integer(rng.choice(pool)), sp.Integer(rng.choice(pool))
        p_, q_ = sp.Integer(rng.choice(pool)), sp.Integer(rng.choice(pool))
        if (u, v) == (p_, q_):
            raise AssertionError("double root")
        if u**2 + v**2 + p_**2 + q_**2 < 3:
            raise AssertionError("trivial draw")
        A = u + p_; B = v + q_
        C = u * p_ - v * q_; D = u * q_ + v * p_
        z = sp.symbols("z")
        roots = sp.solve(z**2 - (A + B * sp.I) * z + (C + D * sp.I), z)
        ans = sp.simplify(sum(sp.Abs(rt) ** 2 for rt in roots))
        if not ans.is_integer:
            raise AssertionError("non-integer answer")
        slips = _dw(ans, [A**2 + B**2, u**2 + v**2, C**2 + D**2, ans + 2])
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Let $z_1$ and $z_2$ be the distinct solutions of "
                f"$z^2-(A+Bi)z+(C+Di)=0$ ($i=\\sqrt{{-1}}$), where $A={A}$, $B={B}$, "
                f"$C={C}$, $D={D}$. Then $|z_1|^2+|z_2|^2$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Solve the quadratic (or use $z_1+z_2=A+Bi$, $z_1z_2=C+Di$), then sum the squared moduli of the two roots.",
                "steps": [
                    {"stepNumber": 1, "title": "Find the roots",
                     "bodyLatex": f"$z^2-({latex_expr(A+B*sp.I)})z+({latex_expr(C+D*sp.I)})=0$ gives $z_1={latex_expr(sp.simplify(roots[0]))}$ and $z_2={latex_expr(sp.simplify(roots[1]))}$."},
                    {"stepNumber": 2, "title": "Sum the squared moduli",
                     "bodyLatex": f"$|z_1|^2+|z_2|^2={latex_expr(sp.Abs(roots[0])**2)}+{latex_expr(sp.Abs(roots[1])**2)}={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: roots of z^2-(A+Bi)z+(C+Di)=0, sum |zi|^2 = {ans}.",
            },
        }


class M03DeMoivrePower(BaseGenerator):
    """Tier 1 (JEE Main 2019-2026 de Moivre): z^n + conj(z)^n on quadrant diagonals."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_de_moivre_power"
    difficulty = "medium"; tags = ["complex-numbers", "de-moivre"]

    def make(self, rng: SeededRNG):
        small = rng.choice([True, False])
        if small:
            a = sp.Integer(rng.choice([1, -1])); b = sp.Integer(rng.choice([1, -1]))
            n = sp.Integer(rng.choice([5, 6, 7, 8, 9, 12]))
        else:
            a = sp.Integer(rng.choice([2, -2])); b = sp.Integer(rng.choice([2, -2]))
            n = sp.Integer(rng.choice([3, 4, 5]))
        zn = sp.expand((a + b * sp.I) ** n)
        ans = sp.simplify(2 * sp.re(zn))
        if not ans.is_integer:
            raise AssertionError("non-integer answer")
        slips = _dw(ans, [2 * sp.im(zn), sp.re(zn),
                          2 * sp.re(sp.expand((a + b * sp.I) ** (n - 1)))])
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $z=a+bi$ ($i=\\sqrt{{-1}}$) with $a={a}$, $b={b}$ and $n={n}$, "
                f"then $z^{{n}}+\\bar{{z}}^{{n}}$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$z^n+\\bar z^n=2\\operatorname{Re}(z^n)$; expand the power by the binomial theorem (de Moivre).",
                "steps": [
                    {"stepNumber": 1, "title": "Expand the power",
                     "bodyLatex": f"$z^{{n}}=({latex_expr(a+b*sp.I)})^{{{n}}}={latex_expr(sp.expand(zn))}$."},
                    {"stepNumber": 2, "title": "Double the real part",
                     "bodyLatex": f"$z^{{n}}+\\bar{{z}}^{{n}}=2\\operatorname{{Re}}(z^{{n}})=2\\left({latex_expr(sp.re(zn))}\\right)={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: 2*Re((a+bi)^n) = {ans}.",
            },
        }


class M03OmegaPowerExpr(BaseGenerator):
    """Tier 1 (JEE Main 2024 / JELET 2023 Q8): cube roots of unity linear form."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_omega_power_expr"
    difficulty = "medium"; tags = ["complex-numbers", "roots-of-unity"]

    def make(self, rng: SeededRNG):
        k = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 11]))
        w = sp.symbols("w")
        rem = sp.rem(sp.expand((1 + w) ** int(k)), w**2 + w + 1, domain=sp.QQ)
        # rem = A' + B'*w is the exact value of (1+omega)^k; rewrite it as
        # A + B*omega + C*omega^2 with A, B, C >= 0 using 1+w+w^2 = 0.
        Ap, Bp = sp.expand(rem).coeff(w, 0), sp.expand(rem).coeff(w, 1)
        table = {(1, 0, 0): "p", (0, 1, 1): "q+r", (0, 0, 1): "r",
                 (0, 1, 0): "q", (1, 0, 1): "p+r", (1, 1, 0): "p+q"}
        # match the canonical non-negative representation
        cand = None
        for (A, B, C) in table:
            if sp.simplify(Ap - (A - C)) == 0 and sp.simplify(Bp - (B - C)) == 0:
                cand = (A, B, C)
        if cand is None:
            raise AssertionError("no canonical form")
        A, B, C = (sp.Integer(t) for t in cand)
        p_, q_, r_ = (sp.Integer(t) for t in rng.choice(
            [(1, 2, 3), (2, 3, 4), (1, 3, 4), (2, 4, 5), (1, 2, 5), (3, 4, 5)]))
        ans = sp.simplify(p_ * A + q_ * B + r_ * C)
        slips = _dw(ans, [p_ * B + q_ * C + r_ * A, p_ * A - q_ * B + r_ * C,
                          p_ * A + q_ * B - r_ * C, p_ + q_ + r_])
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Let $\\omega\\neq1$ be a cube root of unity and let "
                f"$(1+\\omega)^{{k}}=A+B\\omega+C\\omega^{{2}}$ with $A,B,C\\geq0$, "
                f"where $k={k}$. Then $pA+qB+rC$, with $p={p_}$, $q={q_}$, $r={r_}$, "
                f"is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$1+\\omega=-\\omega^2$, so $(1+\\omega)^k=(-\\omega^2)^k=(-1)^k\\omega^{2k}$; reduce the exponent mod 3 and use $1+\\omega+\\omega^2=0$ for negative values.",
                "steps": [
                    {"stepNumber": 1, "title": "Reduce the power",
                     "bodyLatex": f"$(1+\\omega)^{{{k}}}=(-\\omega^2)^{{{k}}}=(-1)^{{{k}}}\\,\\omega^{{{int(k) * 2 % 3}}}$, i.e. $A={A}$, $B={B}$, $C={C}$."},
                    {"stepNumber": 2, "title": "Form the linear combination",
                     "bodyLatex": f"$pA+qB+rC={p_}\\\\cdot{A}+{q_}\\\\cdot{B}+{r_}\\\\cdot{C}={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: rem((1+w)^k, w^2+w+1) = {Ap} + ({Bp})*w = {A}+{B}w+{C}w^2 (A,B,C>=0), pA+qB+rC = {ans}.",
            },
        }


class M03CommonRootsCount(BaseGenerator):
    """Tier 1 (JEE Main 2020/2024, WBJEE 2020): common roots of z^n=1, z^k=1."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_common_roots_count"
    difficulty = "easy"; tags = ["complex-numbers", "roots-of-unity"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([4, 5, 6, 7, 8, 9, 10, 12, 14]))
        k = sp.Integer(rng.choice([3, 4, 5, 6, 8, 9, 10, 12]))
        ans = sp.Integer(sp.gcd(int(n), int(k)))
        slips = _dw(ans, [ans + 1, int(n) - int(k) if int(n) != int(k) else ans + 2,
                          min(int(n), int(k)) - int(ans), int(ans) + 2],
                    positive=True)
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The number of common roots of the equations $z^{{n}}=1$ and "
                f"$z^{{k}}=1$ ($z\\in\\mathbb{{C}}$), where $n={n}$ and $k={k}$, is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "The nth and kth roots of unity are the roots of $z^{\\gcd(n,k)}=1$, so there are $\\gcd(n,k)$ common roots.",
                "steps": [
                    {"stepNumber": 1, "title": "Compute the gcd",
                     "bodyLatex": f"$\\gcd({n},{k})={ans}$, and a complex number satisfies both $z^n=1$ and $z^k=1$ iff it is a $\\gcd(n,k)$-th root of unity."},
                    {"stepNumber": 2, "title": "Count",
                     "bodyLatex": f"There are exactly $\\gcd(n,k)={ans}$ common roots."},
                ],
                "verification_note": f"sympy: gcd(n,k) = {ans}.",
            },
        }


class M03LatticeCount(BaseGenerator):
    """Tier 1 (JEE Main 2022/2024): count Gaussian integers in an annulus."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_lattice_count"
    difficulty = "medium"; tags = ["complex-numbers", "loci"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([1, 2]))
        M = sp.Integer(rng.choice([4, 5]))
        p_, q_ = (sp.Integer(t) for t in rng.choice(
            [(3, -2), (1, 1), (2, 0), (0, 2), (4, 1), (2, 3), (1, -1), (3, 3), (2, -3)]))
        def count(lo, hi):
            """# of integer pairs with lo < d^2 < hi (strict, mirrored by the SPEC)."""
            tot = 0
            for xx in range(int(p_) - int(M) - 1, int(p_) + int(M) + 2):
                for yy in range(int(q_) - int(M) - 1, int(q_) + int(M) + 2):
                    d2 = (xx - int(p_)) ** 2 + (yy - int(q_)) ** 2
                    if lo < d2 < hi:
                        tot += 1
            return tot
        cx = f"-{int(p_)}" if int(p_) >= 0 else f"+{-int(p_)}"
        cy = f"-{int(q_)}" if int(q_) >= 0 else f"+{-int(q_)}"
        ans = sp.Integer(count(int(m) ** 2, int(M) ** 2))
        if ans <= 0:
            raise AssertionError("empty annulus")
        c_closed = sp.Integer(count(int(m) ** 2 - 1, int(M) ** 2 + 1))
        c_disc = sp.Integer(count(-1, int(M) ** 2))
        slips = _dw(ans, [c_closed, c_disc, ans + 1, ans - 1], positive=True)
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The number of elements in the set "
                f"$\\{{z=x+iy\\in\\mathbb{{C}}: x,y\\in\\mathbb{{Z}},\\ "
                f"m<|z-(p+qi)|<M\\}}$, where $m={m}$, $p={p_}$, $q={q_}$ and $M={M}$, is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$|z-(p+qi)|<M$ and $|z-(p+qi)|>m$ bound $(x-p)^2+(y-q)^2$ strictly between $m^2$ and $M^2$; count the integer pairs directly.",
                "steps": [
                    {"stepNumber": 1, "title": "Translate to a lattice count",
                     "bodyLatex": f"Counting integer pairs $(x,y)$ with ${int(m)**2}<(x{cx})^2+(y{cy})^2<{int(M)**2}$, where ${int(m)**2}=m^2$ and ${int(M)**2}=M^2$."},
                    {"stepNumber": 2, "title": "Enumerate",
                     "bodyLatex": f"Enumerating $x\\in[{int(p_)-int(M)},{int(p_)+int(M)}]$, $y\\in[{int(q_)-int(M)},{int(q_)+int(M)}]$ gives exactly ${ans}$ pairs."},
                ],
                "verification_note": f"sympy/independent enumeration: {ans} lattice points with m^2 < d^2 < M^2.",
            },
        }


class M03CircleDistance(BaseGenerator):
    """Tier 1 (JEE Main 2019/2021/2022): minimum |z-A| on the circle |z-C|=r."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_circle_distance"
    difficulty = "easy"; tags = ["complex-numbers", "loci"]

    def make(self, rng: SeededRNG):
        dx, dy, D = rng.choice(_TRIPS)
        sx = sp.Integer(rng.choice([1, -1])); sy = sp.Integer(rng.choice([1, -1]))
        c = sp.Integer(rng.choice([0, 1, 2]))
        d = sp.Integer(rng.choice([0, 1, 2]))
        r = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 11]))
        a = c + sx * sp.Integer(dx)
        b = d + sy * sp.Integer(dy)
        if a == c and b == d:
            raise AssertionError("point at centre")
        ans = sp.Abs(D - r)
        slips = _dw(ans, [D + r, D, r, sp.Abs(D - r) + 1])
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $z$ lies on the circle $|z-(c+di)|=r$ ($z\\in\\mathbb{{C}}$, "
                f"$i=\\sqrt{{-1}}$), where $a={a}$, $b={b}$, $c={c}$, $d={d}$, $r={r}$, "
                f"then the minimum value of $|z-(a+bi)|$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For a point $A$ and circle centre $C$ radius $r$, $\\min_{z\\in C}|z-A|=\\big||A-C|-r\\big|$.",
                "steps": [
                    {"stepNumber": 1, "title": "Centre-to-point distance",
                     "bodyLatex": f"$|A-C|=\\sqrt{{(a-c)^2+(b-d)^2}}=\\sqrt{{{latex_expr((a-c)**2)}+{latex_expr((b-d)**2)}}}={latex_expr(D)}$."},
                    {"stepNumber": 2, "title": "Subtract the radius",
                     "bodyLatex": f"$\\min|z-A|=\\big|{latex_expr(D)}-{r}\\big|={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: |sqrt((a-c)^2+(b-d)^2)-r| = {ans}.",
            },
        }


class M03Apollonius(BaseGenerator):
    """Tier 1 (JEE Main 2023/2025): radius of the Apollonius circle |z-a|=k|z-b|."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_apollonius"
    difficulty = "medium"; tags = ["complex-numbers", "loci"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        b = sp.Integer(rng.choice([-3, -2, -1, 1, 2, 3, 4, 5, 6]))
        k = sp.Integer(rng.choice([2, 3]))
        if a == b:
            raise AssertionError("a == b")
        ans = sp.simplify(k * sp.Abs(a - b) / (k**2 - 1))
        slips = _dw(ans, [sp.Abs(a - b) / (k**2 - 1), k**2 * sp.Abs(a - b) / (k**2 - 1),
                          sp.Abs(a - b) / 2, k * sp.Abs(a - b) / (k + 1)])
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The locus of $z\\in\\mathbb{{C}}$ satisfying $|z-a|=k|z-b|$, where the "
                f"real constants are $a={a}$, $b={b}$ and $k={k}$ ($k\\neq1$), is a circle "
                f"whose radius is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$|z-a|^2=k^2|z-b|^2$ expands to a circle: radius $\\dfrac{k|a-b|}{|k^2-1|}$ (Apollonius circle).",
                "steps": [
                    {"stepNumber": 1, "title": "Square and expand",
                     "bodyLatex": f"$(x-a)^2+y^2=k^2\\left((x-b)^2+y^2\\right)$, i.e. $(1-k^2)(x^2+y^2)-2(a-k^2b)x+(a^2-k^2b^2)=0$."},
                    {"stepNumber": 2, "title": "Read off the radius",
                     "bodyLatex": f"$R=\\dfrac{{k|a-b|}}{{|k^2-1|}}=\\dfrac{{{k}\\cdot{latex_expr(sp.Abs(a-b))}}}{{{latex_expr(k**2-1)}}}={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: R = k*|a-b|/(k^2-1) = {ans}.",
            },
        }


class M03PureImagLocus(BaseGenerator):
    """Tier 1 (WBJEE 2017 Q34): (z-pi)/(z+qi) purely imaginary -> circle radius."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_pure_imag_locus"
    difficulty = "medium"; tags = ["complex-numbers", "loci"]

    def make(self, rng: SeededRNG):
        p_ = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        q_ = sp.Integer(rng.choice([1, 2, 3, 4, 5, 6]))
        if p_ == q_ or (p_ + q_) % 2 != 0:
            raise AssertionError("degenerate or non-integer radius")
        ans = sp.simplify((p_ + q_) / 2)
        slips = _dw(ans, [sp.Abs(p_ - q_) / 2, sp.sqrt(p_ * q_), p_ + q_, ans + 1])
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For $z\\in\\mathbb{{C}}$ ($z\\neq-qi$), the relation "
                f"$\\dfrac{{z-p\\,i}}{{z+q\\,i}}$ being purely imaginary represents a circle "
                f"whose radius is, where $p={p_}$ and $q={q_}$,"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\dfrac{z-pi}{z+qi}$ purely imaginary $\\Leftrightarrow \\operatorname{Re}\\left((z-pi)\\overline{(z+qi)}\\right)=0$, i.e. $x^2+y^2-(p-q)y-pq=0$.",
                "steps": [
                    {"stepNumber": 1, "title": "Set the real part to zero",
                     "bodyLatex": (f"$(z-pi)(\\bar z-qi)=|z|^2-pq-i(qz+p\\bar z)$; taking real parts "
                                   f"gives $x^2+y^2-(p-q)y-pq=0$.")},
                    {"stepNumber": 2, "title": "Complete the square",
                     "bodyLatex": f"$x^2+\\left(y-\\dfrac{{p-q}}{{2}}\\right)^2=pq+\\dfrac{{(p-q)^2}}{{4}}=\\dfrac{{(p+q)^2}}{{4}}$, so the radius is $\\dfrac{{p+q}}{{2}}=\\dfrac{{{p_}+{q_}}}{{2}}={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: radius = (p+q)/2 = {ans}.",
            },
        }


class M03TriangleArea(BaseGenerator):
    """Tier 1 (JEE Main 2021 / WBJEE 2025): area of the triangle z, iz, z+iz."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_triangle_area"
    difficulty = "easy"; tags = ["complex-numbers", "geometry"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
        b = sp.Integer(rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
        if (a, b) == (0, 0) or a**2 + b**2 < 2:
            raise AssertionError("degenerate triangle")
        ans = sp.simplify((a**2 + b**2) / 2)
        slips = _dw(ans, [a**2 + b**2, (a**2 + b**2) / 4, sp.Abs(a**2 - b**2) / 2,
                          sp.Abs(a * b)], positive=True)
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The points $A(z)$, $B(iz)$ and $C(z+iz)$, where $z=a+bi$ "
                f"($i=\\sqrt{{-1}}$) with $a={a}$, $b={b}$, are the vertices of a triangle "
                f"in the Argand plane. Its area is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "With vertices $z$, $iz$, $z+iz$, two sides from $A$ are $iz-z=z(i-1)$ and $iz$; the area is $\\tfrac12|\\operatorname{Im}((iz-z)\\overline{iz})| = \\tfrac12|z|^2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Sides from A",
                     "bodyLatex": f"$\\overrightarrow{{AB}}=iz-z=z(i-1)$ and $\\overrightarrow{{AC}}=iz$."},
                    {"stepNumber": 2, "title": "Cross-product (imaginary part) formula",
                     "bodyLatex": (f"$\\operatorname{{Im}}\\left(z(i-1)\\overline{{iz}}\\right)=|z|^2\\operatorname{{Im}}((i-1)(-i))=|z|^2$, "
                                   f"so the area is $\\dfrac{{|z|^2}}{{2}}=\\dfrac{{{{{latex_expr(a**2+b**2)}}}}}{{2}}={latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: area = |z|^2/2 = {ans}.",
            },
            "dedup_key": str(a**2 + b**2),
        }


class M03ConjugateEqSum(BaseGenerator):
    """Tier 1 (JEE Main 2022/2023/2026): z^2 + c*conj(z) = 0, sum of |z|^2."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_conjugate_eq_sum"
    difficulty = "medium"; tags = ["complex-numbers", "conjugate"]

    def make(self, rng: SeededRNG):
        c = sp.Integer(rng.choice([1, 2, 3, 4, 5, 6]))
        ans = 3 * c**2
        slips = _dw(ans, [c**2, 4 * c**2, 2 * c**2, 3 * c], positive=True)
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Let $S=\\{{z\\in\\mathbb{{C}}: z^{{2}}+c\\,\\bar{{z}}=0\\}}$, where the real "
                f"constant is $c={c}$. Then $\\sum_{{z\\in S}}|z|^{{2}}$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$|z^2|=|c\\bar z|$ gives $|z|=0$ or $|z|=c$; for $|z|=c$, multiplying $z^2=-c\\bar z$ by $z$ yields $z^3=-c^3$, whose three roots each have modulus $c$.",
                "steps": [
                    {"stepNumber": 1, "title": "Take moduli",
                     "bodyLatex": f"$|z^{{2}}|=|c|\\,|z| \\Rightarrow |z|^{{2}}=c|z| \\Rightarrow |z|=0$ or $|z|={c}$."},
                    {"stepNumber": 2, "title": "Non-zero solutions",
                     "bodyLatex": f"For $|z|={c}$: $z^{{3}}=-c\\,|z|^{{2}}=-c^{{3}}$, giving the three cube roots $-{c},\\ {c}\\left(\\dfrac{{1\\pm i\\sqrt{{3}}}}{{2}}\\right)$, each of modulus ${c}$."},
                    {"stepNumber": 3, "title": "Sum the squared moduli",
                     "bodyLatex": f"$\\sum_{{z\\in S}}|z|^2 = 0 + 3c^2 = 3\\\\cdot{latex_expr(c**2)} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: solutions of z^2+c*conj(z)=0 have moduli 0,c,c,c so the sum is 3c^2 = {ans}.",
            },
        }


class M03QuadraticSym(BaseGenerator):
    """Tier 1 (JEE Main 2019/2022): alpha^n+beta^n for conjugate roots of a real quadratic."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_quadratic_sym"
    difficulty = "hard"; tags = ["complex-numbers", "roots"]

    def make(self, rng: SeededRNG):
        b = sp.Integer(rng.choice([-4, -3, -2, -1, 0, 1, 2, 3, 4]))
        c = sp.Integer(rng.choice([1, 2, 3, 5, 6, 7, 8, 10, 12]))
        n = sp.Integer(rng.choice([5, 6, 7, 8]))
        if b**2 >= 4 * c:
            raise AssertionError("roots not a conjugate pair")
        # Newton sums: P_0 = 2, P_1 = -b, P_m = -b*P_{m-1} - c*P_{m-2}
        P0, P1 = sp.Integer(2), -b
        if n == 1:
            ans = P1
        else:
            Pm1, Pm = P0, P1
            for _ in range(2, int(n) + 1):
                Pm1, Pm = Pm, sp.simplify(-b * Pm - c * Pm1)
            ans = Pm
        zz = sp.symbols("zz")
        roots = sp.solve(zz**2 + b * zz + c, zz)
        check = sp.simplify(roots[0]**n + roots[1]**n)
        if sp.simplify(check - ans) != 0:
            raise AssertionError("recurrence mismatch")
        slips = _dw(ans, [sp.simplify(-b * Pm - c * Pm1), Pm1, ans + b, ans - c])
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $\\alpha$ and $\\beta$ are the roots of $x^{{2}}+bx+c=0$ "
                f"($b^{{2}}<4c$), where $b={b}$, $c={c}$, then $\\alpha^{{n}}+\\beta^{{n}}$ "
                f"for $n={n}$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For roots of $x^2+bx+c$, the power sums obey $P_n=-bP_{n-1}-cP_{n-2}$ with $P_0=2$, $P_1=-b$ (the roots are conjugate, so $P_n$ is real).",
                "steps": [
                    {"stepNumber": 1, "title": "Start the recurrence",
                     "bodyLatex": f"$P_0=2$, $P_1=-b={latex_expr(-b)}$."},
                    {"stepNumber": 2, "title": "Iterate to P_n",
                     "bodyLatex": f"$P_m=-bP_{{m-1}}-cP_{{m-2}}$ up to $P_{{{n}}}={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: alpha^n+beta^n (Newton sums / direct solve) = {ans}.",
            },
        }


class M03SecModulus(BaseGenerator):
    """Tier 1 (JELET 2022 Q7, JELET legacy B.Sc 2017 Q1): modulus of 1 + i*tan(theta)."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_sec_modulus"
    difficulty = "easy"; tags = ["complex-numbers", "modulus"]

    def make(self, rng: SeededRNG):
        t = sp.Rational(rng.choice([1, 2, 3, 4, 5, 2, 3]) ,
                        rng.choice([1, 1, 2, 3]))
        ans = sp.simplify(1 + t**2)
        if ans == 1:
            raise AssertionError("degenerate")
        slips = _dw(ans, [t**2, 1 - t**2, (1 + t)**2, 1 + t], positive=True)
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $z=1+i\\tan\\theta$ ($i=\\sqrt{{-1}}$) and the real number "
                f"$t={latex_expr(t)}$ satisfies $\\tan\\theta=t$, then $|z|^{{2}}$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$|1+i\\tan\\theta|^2 = 1+\\tan^2\\theta = \\sec^2\\theta$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the modulus formula",
                     "bodyLatex": f"$|z|^2=1^2+\\tan^2\\theta=1+t^2=1+\\left({latex_expr(t)}\\right)^2={latex_expr(ans)}$."},
                    {"stepNumber": 2, "title": "Identify the identity",
                     "bodyLatex": f"$1+\\tan^2\\theta=\\sec^2\\theta$, so $|z|=|\\sec\\theta|$ and $|z|^2={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: |z|^2 = 1 + t^2 = {ans}.",
            },
        }


class M03SqrtPart(BaseGenerator):
    """Tier 2 (canonical gap-fill): imaginary part of the principal square root."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_sqrt_part"
    difficulty = "hard"; tags = ["complex-numbers", "square-root"]

    def make(self, rng: SeededRNG):
        x = sp.Integer(rng.choice([1, 2, 3, 4]))
        y = sp.Integer(rng.choice([1, 2, 3, 4]))
        if x == y and x == 1:
            raise AssertionError("degenerate draw")
        a = x**2 - y**2
        b = 2 * x * y
        if a == 0 and b == 0:
            raise AssertionError("zero radicand")
        # principal sqrt of a+bi has positive real part x and imaginary part sign(b)*y
        ans = sp.simplify(sp.sign(b) * y)
        m = sp.sqrt(a**2 + b**2)
        slips = _dw(ans, [x, -ans, sp.Abs(y), sp.sign(b) * y + 1])
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Let $w$ denote the principal square root of $a+bi$ ($i=\\sqrt{{-1}}$) "
                f"with $a={a}$ and $b={b}$ (so $w$ has positive real part). Then the "
                f"imaginary part of $w$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For $\\sqrt{a+bi}=X+iY$: $X=\\sqrt{\\frac{m+a}{2}}$, $Y=\\operatorname{sgn}(b)\\sqrt{\\frac{m-a}{2}}$ with $m=\\sqrt{a^2+b^2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Modulus of the radicand",
                     "bodyLatex": f"$m=\\sqrt{{a^2+b^2}}=\\sqrt{{{latex_expr(a**2)}+{latex_expr(b**2)}}}={latex_expr(m)}$."},
                    {"stepNumber": 2, "title": "Imaginary part of the root",
                     "bodyLatex": f"$Y=\\operatorname{{sgn}}(b)\\sqrt{{\\dfrac{{m-a}}{{2}}}}=\\operatorname{{sgn}}({b})\\sqrt{{\\dfrac{{{latex_expr(m-a)}}}{{2}}}}={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: sqrt(a+bi) principal branch, Im = sign(b)*sqrt((m-a)/2) = {ans}.",
            },
        }


# --------------------------------------------------------------------------- #
# Phase 20 — second expansion wave (owner directive 2026-12-06: no cap; every
# family that can be verified as a real-valued Cat-I question is authored).
# 22 further templates; several previously excluded tier-3 clusters were
# redesigned into Cat-I value/count questions and are now included.
# --------------------------------------------------------------------------- #
def _pi_wrap(d):
    """Wrap a sympy angle into the principal interval (-pi, pi]."""
    return sp.simplify(d - 2 * sp.pi * sp.ceiling((d - sp.pi) / (2 * sp.pi)))


def _arg_entries():
    """(coords, argument) pool with single-token components (ints or sqrt{k})."""
    s3 = sp.sqrt(3)
    entries = []
    for k in (1, 2, 3):
        entries += [((sp.Integer(k), sp.Integer(k)), sp.pi / 4),
                    ((sp.Integer(k), -sp.Integer(k)), -sp.pi / 4),
                    ((-sp.Integer(k), sp.Integer(k)), 3 * sp.pi / 4),
                    ((-sp.Integer(k), -sp.Integer(k)), -3 * sp.pi / 4),
                    ((sp.Integer(0), sp.Integer(k)), sp.pi / 2),
                    ((sp.Integer(0), -sp.Integer(k)), -sp.pi / 2),
                    ((-sp.Integer(k), sp.Integer(0)), sp.pi)]
    entries += [((s3, sp.Integer(1)), sp.pi / 6), ((s3, sp.Integer(-1)), -sp.pi / 6),
                ((-s3, sp.Integer(1)), 5 * sp.pi / 6), ((-s3, sp.Integer(-1)), -5 * sp.pi / 6),
                ((sp.Integer(1), s3), sp.pi / 3), ((sp.Integer(1), -s3), -sp.pi / 3),
                ((sp.Integer(-1), s3), 2 * sp.pi / 3), ((sp.Integer(-1), -s3), -2 * sp.pi / 3)]
    return entries


def _coord_latex(v):
    """Stem fragment for a component that may be sqrt(3) or an integer."""
    return latex_expr(v)


class M03DistanceBetween(BaseGenerator):
    """Tier 1 (JEE coord-geo cluster): distance |z1 - z2| on the Argand plane."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_distance_between"
    difficulty = "easy"; tags = ["complex-numbers", "modulus"]

    def make(self, rng: SeededRNG):
        p, q, h = rng.choice(_TRIPS)
        s1 = sp.Integer(rng.choice([1, -1])); s2 = sp.Integer(rng.choice([1, -1]))
        c = sp.Integer(rng.randint(-3, 3)); d = sp.Integer(rng.randint(-3, 3))
        a = c + s1 * sp.Integer(p); b = d + s2 * sp.Integer(q)
        ans = sp.Integer(h)
        slips = _dw(ans, [sp.Integer(p), sp.Integer(q), sp.Integer(p + q), ans - 1],
                    positive=True)
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $z_1=a+bi$ and $z_2=c+di$ ($i=\\sqrt{{-1}}$), where $a={a}$, "
                f"$b={b}$, $c={c}$ and $d={d}$, then $|z_1-z_2|$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$|z_1-z_2|$ is the distance between the points $(a,b)$ and $(c,d)$: $\\sqrt{(a-c)^2+(b-d)^2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Differences",
                     "bodyLatex": f"$a-c={latex_expr(a-c)}$, $b-d={latex_expr(b-d)}$."},
                    {"stepNumber": 2, "title": "Distance",
                     "bodyLatex": f"$|z_1-z_2|=\\sqrt{{(a-c)^2+(b-d)^2}}=\\sqrt{{{latex_expr((a-c)**2)}+{latex_expr((b-d)**2)}}}={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: |z1-z2| = sqrt((a-c)^2+(b-d)^2) = {ans}.",
            },
        }


class M03PrincipalArg(BaseGenerator):
    """Tier 1 (JEE argument cluster): principal argument of a+bi, quadrant rules."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_principal_arg"
    difficulty = "easy"; tags = ["complex-numbers", "argument"]

    def make(self, rng: SeededRNG):
        (a, b), ang = rng.choice(_arg_entries())
        pool = sorted({e[1] for e in _arg_entries()} - {ang}, key=lambda v: v.evalf())
        wrong = rng.sample(pool, 3)
        ans = ang
        values = [ans] + wrong
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The principal argument of $z=a+bi$ ($i=\\sqrt{{-1}}$), where "
                f"$a={_coord_latex(a)}$ and $b={_coord_latex(b)}$, is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\arg z=\\tan^{-1}(b/a)$ adjusted by quadrant; the principal value lies in $(-\\pi,\\pi]$.",
                "steps": [
                    {"stepNumber": 1, "title": "Locate the quadrant",
                     "bodyLatex": f"The point $({_coord_latex(a)},{b})$ lies in quadrant {1 if a>0 and b>0 else 2 if a<0 and b>0 else 3 if a<0 and b<0 else 4}, so $\\arg z=\\tan^{{-1}}\\dfrac{{b}}{{a}}$ adjusted by the quadrant rule."},
                    {"stepNumber": 2, "title": "Principal argument",
                     "bodyLatex": f"$\\arg z={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: arg = atan2(b,a) = {ans}.",
            },
            "dedup_key": str(ans),
        }


class M03ArgQuotient(BaseGenerator):
    """Tier 1 (JEE argument cluster): principal argument of z1/z2."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_arg_quotient"
    difficulty = "medium"; tags = ["complex-numbers", "argument"]

    def make(self, rng: SeededRNG):
        entries = _arg_entries()
        e1, e2 = rng.sample(entries, 2)
        (a, b), ang1 = e1
        (c, d), ang2 = e2
        if sp.simplify(ang1 - ang2) == 0:
            raise AssertionError("same arguments")
        ans = _pi_wrap(ang1 - ang2)
        pool = sorted({sp.pi / 4, -sp.pi / 4, sp.pi / 2, -sp.pi / 2, 3 * sp.pi / 4,
                       -3 * sp.pi / 4, sp.pi / 6, -sp.pi / 6, sp.pi / 3, -sp.pi / 3,
                       2 * sp.pi / 3, -2 * sp.pi / 3, 5 * sp.pi / 6, -5 * sp.pi / 6,
                       sp.pi} - {ans}, key=lambda v: v.evalf())
        wrong = rng.sample(pool, 3)
        values = [ans] + wrong
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $z_1=a+bi$ and $z_2=c+di$ ($i=\\sqrt{{-1}}$), where $a={_coord_latex(a)}$, "
                f"$b={_coord_latex(b)}$, $c={_coord_latex(c)}$ and $d={_coord_latex(d)}$, "
                f"then the principal argument of $\\dfrac{{z_1}}{{z_2}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\arg(z_1/z_2)=\\arg z_1-\\arg z_2$, wrapped into $(-\\pi,\\pi]$.",
                "steps": [
                    {"stepNumber": 1, "title": "Arguments of the factors",
                     "bodyLatex": f"$\\arg z_1={latex_expr(ang1)}$ and $\\arg z_2={latex_expr(ang2)}$."},
                    {"stepNumber": 2, "title": "Subtract and wrap",
                     "bodyLatex": f"$\\arg\\dfrac{{z_1}}{{z_2}}={latex_expr(ang1)}-{latex_expr(ang2)}={latex_expr(_pi_wrap(ang1-ang2))}$ (principal value)."},
                ],
                "verification_note": f"sympy: atan2(b,a)-atan2(d,c) wrapped to (-pi,pi] = {ans}.",
            },
            "dedup_key": f"{ang1}|{ang2}|{a}|{c}",
        }


class M03ModulusSumLaw(BaseGenerator):
    """Tier 1 (WBJEE 2018 Q48 perpendicular-moduli family): |z1+z2|^2."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_modulus_sum_law"
    difficulty = "medium"; tags = ["complex-numbers", "modulus"]

    def make(self, rng: SeededRNG):
        a, b, h = rng.choice(_TRIPS)
        k = sp.Integer(rng.choice([1, 2, 3]))
        c = k * sp.Integer(b); d = -k * sp.Integer(a)
        if c == 0 and d == 0:
            raise AssertionError("degenerate z2")
        ans = sp.expand((a + c) ** 2 + (b + d) ** 2)
        slips = _dw(ans, [sp.Integer(h ** 2), sp.Integer(h ** 2 * k),
                          sp.Integer(h ** 2 * (1 + k) ** 2)], positive=True)
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $z_1=a+bi$ and $z_2=c+di$ ($i=\\sqrt{{-1}}$), where $a={a}$, "
                f"$b={b}$, $c={c}$ and $d={d}$, then $|z_1+z_2|^{{2}}$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$z_1\\bar z_2$ is purely imaginary here, so $z_1\\perp z_2$ and $|z_1+z_2|^2=|z_1|^2+|z_2|^2$; adding the coordinates directly gives the same result.",
                "steps": [
                    {"stepNumber": 1, "title": "Add the numbers",
                     "bodyLatex": f"$z_1+z_2=(a+c)+(b+d)i=({latex_expr(a+c)})+({latex_expr(b+d)})i$."},
                    {"stepNumber": 2, "title": "Square modulus",
                     "bodyLatex": f"$|z_1+z_2|^2=(a+c)^2+(b+d)^2={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: (a+c)^2+(b+d)^2 = {ans}.",
            },
            "dedup_key": f"{a}|{b}|{k}",
        }


class M03UnitCircleCount(BaseGenerator):
    """Tier 1 (WBJEE 2020 Q40): # of z on |z|=1 with Im(z^n)=0."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_unit_circle_count"
    difficulty = "medium"; tags = ["complex-numbers", "roots-of-unity"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([3, 4, 5, 6]))
        ans = 2 * n
        slips = _dw(ans, [n, n + 1, 2 * n - 2, 4 * n], positive=True)
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The number of complex numbers $z$ such that $|z|=1$ and "
                f"$\\operatorname{{Im}}\\left(z^{{n}}\\right)=0$, where $n={n}$, is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$|z|=1$ with $z^n$ real forces $z^n=\\pm1$; each equation has $n$ distinct solutions on the unit circle and the two sets are disjoint.",
                "steps": [
                    {"stepNumber": 1, "title": "Reduce to roots of unity",
                     "bodyLatex": f"$z^{{n}}$ real with $|z|=1$ means $z^{{n}}=\\pm1$; $z^{{n}}=1$ gives $n$ solutions and $z^{{n}}=-1$ gives $n$ more, all distinct."},
                    {"stepNumber": 2, "title": "Count",
                     "bodyLatex": f"Total $=2n={2 * int(n)}$."},
                ],
                "verification_note": f"sympy: 2n = {ans} solutions (n-th roots of 1 and of -1).",
            },
            "dedup_key": str(n),
        }


class M03OmegaProduct(BaseGenerator):
    """Tier 1 (JEE/WBJEE cube-unity cluster): (a-w)(a-w^2)(b-w)(b-w^2)."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_omega_product"
    difficulty = "medium"; tags = ["complex-numbers", "roots-of-unity"]

    def make(self, rng: SeededRNG):
        a, b = rng.sample([1, 2, 3, 4, 5], 2)
        ans = sp.expand((a ** 2 + a + 1) * (b ** 2 + b + 1))
        slips = _dw(ans, [sp.Integer(a ** 2 + a + 1), sp.Integer(b ** 2 + b + 1),
                          sp.Integer((a + b) ** 2 + a + b + 1), ans - 1])
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $\\omega\\neq1$ is a cube root of unity, then the value of "
                f"$(a-\\omega)(a-\\omega^{{2}})(b-\\omega)(b-\\omega^{{2}})$, where "
                f"$a={a}$ and $b={b}$, is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$(t-\\omega)(t-\\omega^2)=t^2-t(\\omega+\\omega^2)+\\omega^3=t^2+t+1$ since $\\omega+\\omega^2=-1$ and $\\omega^3=1$.",
                "steps": [
                    {"stepNumber": 1, "title": "Evaluate one pair",
                     "bodyLatex": f"$(t-\\omega)(t-\\omega^2)=t^2+t+1$; with $t={a}$: ${a ** 2 + a + 1}$, and with $t={b}$: ${b ** 2 + b + 1}$."},
                    {"stepNumber": 2, "title": "Multiply",
                     "bodyLatex": f"$({a ** 2 + a + 1})({b ** 2 + b + 1})={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: (a^2+a+1)(b^2+b+1) = {ans}.",
            },
            "dedup_key": str(frozenset((a, b))),
        }


class M03QuotientModulus(BaseGenerator):
    """Tier 1 (JEE modulus cluster): |(a+bi)/(c+di)|^2 via |z1/z2|=|z1|/|z2|."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_quotient_modulus"
    difficulty = "easy"; tags = ["complex-numbers", "modulus"]

    def make(self, rng: SeededRNG):
        p1, q1, h1 = rng.choice(_TRIPS)
        p2, q2, h2 = rng.choice(_TRIPS)
        if h1 <= h2:
            raise AssertionError("denominator too large")
        s1 = sp.Integer(rng.choice([1, -1])); s2 = sp.Integer(rng.choice([1, -1]))
        t1 = sp.Integer(rng.choice([1, -1])); t2 = sp.Integer(rng.choice([1, -1]))
        a, b = s1 * sp.Integer(p1), s2 * sp.Integer(q1)
        c, d = t1 * sp.Integer(p2), t2 * sp.Integer(q2)
        ans = sp.Rational(h1 ** 2, h2 ** 2)
        slips = _dw(ans, [sp.Rational(h2 ** 2, h1 ** 2), sp.Rational((h1 + 1) ** 2, h2 ** 2),
                          sp.Rational(h1 ** 2, (h2 + 1) ** 2), sp.Rational(h1, h2)],
                    positive=True)
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $z_1=a+bi$ and $z_2=c+di$ ($i=\\sqrt{{-1}}$), where $a={a}$, "
                f"$b={b}$, $c={c}$ and $d={d}$, then $\\left|\\dfrac{{z_1}}{{z_2}}\\right|^{{2}}$ "
                f"is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\left|\\dfrac{z_1}{z_2}\\right|^2=\\dfrac{|z_1|^2}{|z_2|^2}=\\dfrac{a^2+b^2}{c^2+d^2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Squared moduli",
                     "bodyLatex": f"$|z_1|^2={latex_expr(a**2+b**2)}$ and $|z_2|^2={latex_expr(c**2+d**2)}$."},
                    {"stepNumber": 2, "title": "Divide",
                     "bodyLatex": f"$\\left|\\dfrac{{z_1}}{{z_2}}\\right|^2=\\dfrac{{{latex_expr(a**2+b**2)}}}{{{latex_expr(c**2+d**2)}}}={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: (a^2+b^2)/(c^2+d^2) = {ans}.",
            },
            "dedup_key": f"{h1}|{h2}|{p1}|{p2}",
        }


class M03MultiplyImag(BaseGenerator):
    """Tier 1 (JEE algebra cluster): Im(z1 z2) = ad + bc."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_multiply_imag"
    difficulty = "easy"; tags = ["complex-numbers", "algebra"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.randint(-5, 5)); b = sp.Integer(rng.randint(-5, 5))
        c = sp.Integer(rng.randint(-5, 5)); d = sp.Integer(rng.randint(-5, 5))
        if (a, b) == (0, 0) or (c, d) == (0, 0) or a * d + b * c == 0:
            raise AssertionError("degenerate draw")
        ans = sp.expand(a * d + b * c)
        slips = _dw(ans, [sp.expand(a * c - b * d), sp.expand(a * d - b * c),
                          ans - 1, ans + 1])
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $z_1=a+bi$ and $z_2=c+di$ ($i=\\sqrt{{-1}}$), where $a={a}$, "
                f"$b={b}$, $c={c}$ and $d={d}$, then $\\operatorname{{Im}}\\left(z_1z_2\\right)$ "
                f"is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$(a+bi)(c+di)=(ac-bd)+(ad+bc)i$, so $\\operatorname{Im}(z_1z_2)=ad+bc$.",
                "steps": [
                    {"stepNumber": 1, "title": "Expand the product",
                     "bodyLatex": f"$z_1z_2=({latex_expr(a*c-b*d)})+({latex_expr(a*d+b*c)})i$."},
                    {"stepNumber": 2, "title": "Read the imaginary part",
                     "bodyLatex": f"$\\operatorname{{Im}}(z_1z_2)=ad+bc={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: Im((a+bi)(c+di)) = ad+bc = {ans}.",
            },
            "dedup_key": f"{a}|{b}|{c}|{d}",
        }


class M03SquareImag(BaseGenerator):
    """Tier 1 (JEE algebra cluster): Im(z^2) = 2ab."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_square_imag"
    difficulty = "easy"; tags = ["complex-numbers", "algebra"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([-6, -5, -4, -3, -2, 2, 3, 4, 5, 6]))
        b = sp.Integer(rng.choice([-6, -5, -4, -3, -2, 2, 3, 4, 5, 6]))
        ans = sp.expand(2 * a * b)
        slips = _dw(ans, [sp.expand(a ** 2 - b ** 2), -ans, sp.Integer(a * b), ans - 1])
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $z=a+bi$ ($i=\\sqrt{{-1}}$) with $a={a}$ and $b={b}$, then "
                f"$\\operatorname{{Im}}\\left(z^{{2}}\\right)$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$z^2=(a^2-b^2)+2abi$, so $\\operatorname{Im}(z^2)=2ab$.",
                "steps": [
                    {"stepNumber": 1, "title": "Square",
                     "bodyLatex": f"$z^2=({latex_expr(a**2-b**2)})+({latex_expr(2*a*b)})i$."},
                    {"stepNumber": 2, "title": "Imaginary part",
                     "bodyLatex": f"$\\operatorname{{Im}}(z^2)=2ab={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: Im((a+bi)^2) = 2ab = {ans}.",
            },
            "dedup_key": str(sorted((int(a), int(b)))),
        }


class M03LinearZConj(BaseGenerator):
    """Tier 1 (JEE conjugate-equation cluster): pz + q*conj(z) = c + di, find |z|^2."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_linear_z_conj"
    difficulty = "hard"; tags = ["complex-numbers", "conjugate"]

    def make(self, rng: SeededRNG):
        p_ = sp.Integer(rng.choice([1, 2, 3]))
        q_ = sp.Integer(rng.choice([1, 2, 3]))
        if p_ == q_:
            raise AssertionError("p == q")
        x = sp.Integer(rng.randint(1, 4)); y = sp.Integer(rng.randint(1, 4))
        c = sp.expand(x * (p_ + q_)); d = sp.expand(y * (p_ - q_))
        if d == 0:
            raise AssertionError("zero imaginary part")
        ans = sp.expand(x ** 2 + y ** 2)
        slips = _dw(ans, [sp.Integer((x + y) ** 2), sp.expand(x ** 2 - y ** 2),
                          2 * ans, ans - 1], positive=True)
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $z$ is a complex number ($i=\\sqrt{{-1}}$) satisfying "
                f"$pz+q\\bar{{z}}=c+di$ with real constants $p={p_}$, $q={q_}$, "
                f"$c={c}$ and $d={d}$, then $|z|^{{2}}$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Writing $z=x+iy$: $pz+q\\bar z=(p+q)x+i(p-q)y$, so $x=\\dfrac{c}{p+q}$, $y=\\dfrac{d}{p-q}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Split into components",
                     "bodyLatex": f"$(p+q)x=c$ and $(p-q)y=d$ give $x=\\dfrac{{{c}}}{{{p_ + q_}}}={latex_expr(x)}$, $y=\\dfrac{{{d}}}{{{p_ - q_}}}={latex_expr(y)}$."},
                    {"stepNumber": 2, "title": "Squared modulus",
                     "bodyLatex": f"$|z|^2=x^2+y^2={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: (c/(p+q))^2+(d/(p-q))^2 = {ans}.",
            },
            "dedup_key": f"{p_}|{q_}|{x}|{y}",
        }


class M03LineDistance(BaseGenerator):
    """Tier 1 (JEE coord-geo cluster): least |z-p| for z on the line z1z2."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_line_distance"
    difficulty = "hard"; tags = ["complex-numbers", "loci"]

    def make(self, rng: SeededRNG):
        dx, dy, L = rng.choice(_TRIPS)
        m = sp.Integer(rng.choice([1, 2, 3, 4]))
        g = sp.gcd(int(dx), int(dy))
        N = int(L) * int(m)
        # solve dx*v - dy*u = N over the integers via an extended-gcd identity
        A, B = sp.extended_euclid(int(dx), int(dy)) if hasattr(sp, "extended_euclid") else (None, None)
        if A is None:
            def egcd(a_, b_):
                if b_ == 0:
                    return (1, 0)
                q_, r_ = divmod(a_, b_)
                A_, B_ = egcd(b_, r_)
                return (B_, A_ - q_ * B_)
            A, B = egcd(int(dx), int(dy))
        u0 = -B * N // g
        v0 = A * N // g
        t = sp.Integer(rng.randint(-3, 3))
        u = sp.Integer(u0 + t * int(dx) // g)
        v = sp.Integer(v0 + t * int(dy) // g)
        if sp.simplify(sp.Integer(dx) * v - sp.Integer(dy) * u) != N:
            raise AssertionError("egcd construction failed")
        ans = m
        slips = _dw(ans, [ans + 1, ans - 1 if ans > 1 else ans + 3, ans + 2,
                          sp.Integer(int(L) - int(m))], positive=True)
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For $z=x+iy$ ($i=\\sqrt{{-1}}$) lying on the line through "
                f"$z_1=x_1+y_1i$ and $z_2=x_2+y_2i$, the least value of $|z-p|$, where "
                f"$p=u+vi$, is: $x_1=0$, $y_1=0$, $x_2={dx}$, $y_2={dy}$, $u={u}$, $v={v}$"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "The least distance from $p$ to the line equals $\\dfrac{|(x_2-x_1)(v-y_1)-(y_2-y_1)(u-x_1)|}{|z_2-z_1|}$ (cross-product over base length).",
                "steps": [
                    {"stepNumber": 1, "title": "Cross product with the direction",
                     "bodyLatex": f"$|(x_2-x_1)(v-y_1)-(y_2-y_1)(u-x_1)|=|{dx}\\\\cdot{v}-{dy}\\\\cdot{u}|={latex_expr(sp.Integer(dx) * v - sp.Integer(dy) * u)}$."},
                    {"stepNumber": 2, "title": "Divide by the base length",
                     "bodyLatex": f"$|z_2-z_1|=\\sqrt{{{latex_expr(dx**2)}+{latex_expr(dy**2)}}}={latex_expr(L)}$, so the least distance is $\\dfrac{{{latex_expr(sp.Integer(dx) * v - sp.Integer(dy) * u)}}}{{{latex_expr(L)}}}={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: |cross|/|z2-z1| = {ans}.",
            },
            "dedup_key": f"{dx}|{dy}|{m}|{t}",
        }


class M03RootsPolygonArea(BaseGenerator):
    """Tier 1 (WBJEE 2025 Q53 family): area of the n-gon formed by z^n = r^n."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_roots_polygon_area"
    difficulty = "medium"; tags = ["complex-numbers", "roots-of-unity"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([3, 4, 6]))
        r = sp.Integer(rng.choice([1, 2, 3]))
        base = sp.simplify(n * sp.sin(2 * sp.pi / int(n)) / 2)
        ans = sp.simplify(r ** 2 * base)
        others = [sp.simplify(rr ** 2 * sp.simplify(nn * sp.sin(2 * sp.pi / int(nn)) / 2))
                  for nn, rr in ((3, 1), (4, 1), (6, 1)) if nn != int(n)]
        slips = _dw(ans, others + [sp.simplify(r * base), sp.simplify(r ** 2 * base / 2)],
                    positive=True)
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The solutions of $z^{{n}}=r^{{n}}$ ($r>0$) form a regular polygon of "
                f"$n$ sides inscribed in the circle $|z|=r$. Its area, for $n={n}$ and "
                f"$r={r}$, is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "A regular $n$-gon inscribed in a circle of radius $r$ has area $\\dfrac{n}{2}r^2\\sin\\dfrac{2\\pi}{n}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Area formula",
                     "bodyLatex": f"$\\dfrac{{n}}{{2}}r^2\\sin\\dfrac{{2\\pi}}{{n}}=\\dfrac{{{n}}}{{2}}\\\\cdot{latex_expr(r**2)}\\\\cdot\\sin\\dfrac{{2\\pi}}{{{n}}}$."},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: r^2 * n/2 * sin(2*pi/n) = {ans}.",
            },
            "dedup_key": f"{n}|{r}",
        }


class M03SolutionCount(BaseGenerator):
    """Tier 1 (JELET 2024 Q33 family, Cat-I redesign): solutions of z^n = conj(z)."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_solution_count"
    difficulty = "medium"; tags = ["complex-numbers", "conjugate"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([2, 3, 4, 5]))
        ans = n + 2
        slips = _dw(ans, [n + 1, n, n + 3, 2 * n], positive=True)
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The number of solutions of $z^{{n}}=\\bar{{z}}$ ($z\\in\\mathbb{{C}}$, "
                f"$i=\\sqrt{{-1}}$), where $n={n}$, is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Taking moduli: $|z|^{n}=|z|$, so $z=0$ or $|z|=1$; for $|z|=1$, $\\bar z=z^{-1}$ gives $z^{n+1}=1$ with $n+1$ roots.",
                "steps": [
                    {"stepNumber": 1, "title": "Modulus analysis",
                     "bodyLatex": f"$|z|^{{n}}=|z| \\Rightarrow |z|=0$ or $|z|=1$."},
                    {"stepNumber": 2, "title": "Count the unit-circle branch",
                     "bodyLatex": f"For $|z|=1$: $z^{{n}}=z^{{-1}} \\Rightarrow z^{{{{n + 1}}}}=1$ has ${int(n) + 1}$ solutions; together with $z=0$ the total is ${int(n) + 2}$."},
                ],
                "verification_note": f"sympy: (n+1 roots of z^(n+1)=1) + z=0 = {ans}.",
            },
            "dedup_key": str(n),
        }


class M03EulerCosSum(BaseGenerator):
    """Tier 2 (Euler form in M03 scope): z^n + z^-n = 2 cos(n pi/k)."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_euler_cos_sum"
    difficulty = "medium"; tags = ["complex-numbers", "euler-form"]

    def make(self, rng: SeededRNG):
        k = sp.Integer(rng.choice([2, 3, 4, 6]))
        n = sp.Integer(rng.choice([1, 2, 3]))
        ans = sp.simplify(2 * sp.cos(int(n) * sp.pi / int(k)))
        pool = sorted({sp.Integer(0), sp.Integer(1), sp.Integer(-1), sp.Integer(2),
                       sp.Integer(-2), sp.sqrt(2), -sp.sqrt(2), sp.sqrt(3), -sp.sqrt(3)}
                      - {ans}, key=lambda v: v.evalf())
        wrong = rng.sample(pool, 3)
        values = [ans] + wrong
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $z=e^{{i\\pi/k}}$ ($i=\\sqrt{{-1}}$), then $z^{{n}}+z^{{-n}}$ for "
                f"$k={k}$ and $n={n}$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "By Euler's form $e^{i\\theta}+e^{-i\\theta}=2\\cos\\theta$, so $z^n+z^{-n}=2\\cos\\dfrac{n\\pi}{k}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply Euler's identity",
                     "bodyLatex": f"$z^{{n}}+z^{{-n}}=2\\cos\\dfrac{{n\\pi}}{{k}}=2\\cos\\dfrac{{{n}\\pi}}{{{k}}}$."},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: 2*cos(n*pi/k) = {ans}.",
            },
            "dedup_key": f"{k}|{n}",
        }


class M03PowerModulus(BaseGenerator):
    """Tier 1 (JEE modulus cluster): |(a+bi)^n| = (a^2+b^2)^(n/2) = h^n."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_power_modulus"
    difficulty = "easy"; tags = ["complex-numbers", "modulus"]

    def make(self, rng: SeededRNG):
        a, b, h = rng.choice(_TRIPS)
        if a == 0 or b == 0:
            raise AssertionError("zero component")
        n = sp.Integer(rng.choice([2, 3, 4]))
        ans = sp.Integer(h) ** n
        slips = _dw(ans, [sp.Integer(h) ** (n - 1), sp.Integer(h) ** (n + 1),
                          n * sp.Integer(h) ** 2, ans - sp.Integer(h)], positive=True)
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $z=a+bi$ ($i=\\sqrt{{-1}}$) with $a={a}$, $b={b}$ and $n={n}$, "
                f"then $\\left|z^{{n}}\\right|$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$|z^n|=|z|^n=(a^2+b^2)^{n/2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Modulus of z",
                     "bodyLatex": f"$|z|=\\sqrt{{{latex_expr(a**2)}+{latex_expr(b**2)}}}={latex_expr(h)}$."},
                    {"stepNumber": 2, "title": "Raise to the power",
                     "bodyLatex": f"$|z^{{n}}|=|z|^{{n}}={latex_expr(h)}^{{{n}}}={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: sqrt(a^2+b^2)^n = {ans}.",
            },
            "dedup_key": f"{a}|{b}|{n}",
        }


class M03PureRealParam(BaseGenerator):
    """Tier 1 (JEE purely-real/imaginary cluster): real x making (a+xi)(c-di) purely imaginary."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_pure_real_param"
    difficulty = "medium"; tags = ["complex-numbers", "algebra"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.randint(1, 5)); c = sp.Integer(rng.randint(1, 5))
        d = sp.Integer(rng.choice([1, 2, 3]))
        if (a * c) % d != 0:
            raise AssertionError("non-integer x")
        ans = sp.simplify(-a * c / d)
        if ans == 0:
            raise AssertionError("zero x")
        slips = _dw(ans, [sp.simplify(a * c / d), sp.simplify(-a * c * d),
                          ans - 1, ans + 1])
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $x$ is real and $(a+xi)(c-di)$ ($i=\\sqrt{{-1}}$) is purely "
                f"imaginary, where $a={a}$, $c={c}$ and $d={d}$, then $x$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$(a+xi)(c-di)=(ac+xd)+(xc-ad)i$; purely imaginary forces the real part $ac+xd$ to vanish.",
                "steps": [
                    {"stepNumber": 1, "title": "Set the real part to zero",
                     "bodyLatex": f"$ac+xd={a * c}+{d}x=0$."},
                    {"stepNumber": 2, "title": "Solve",
                     "bodyLatex": f"$x=-\\dfrac{{ac}}{{d}}={latex_expr(ans)}$ (the imaginary part $xc-ad={latex_expr(ans * c - a * d)}\\neq0$, so the number is indeed purely imaginary)."},
                ],
                "verification_note": f"sympy: x = -a*c/d = {ans}.",
            },
            "dedup_key": f"{a}|{c}|{d}",
        }


class M03RotationImage(BaseGenerator):
    """Tier 2 (Argand rotation): Re of the image of z under a 90-degree turn about C."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_rotation_image"
    difficulty = "medium"; tags = ["complex-numbers", "geometry"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.randint(-5, 5)); b = sp.Integer(rng.randint(-5, 5))
        c = sp.Integer(rng.randint(-3, 3)); d = sp.Integer(rng.randint(-3, 3))
        if (a, b) == (c, d):
            raise AssertionError("point equals centre")
        ans = sp.expand(c - b + d)
        slips = _dw(ans, [sp.expand(c + b - d), sp.expand(-b + d - c),
                          sp.expand(a + d - c), ans - 1])
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The point $z=a+bi$ ($i=\\sqrt{{-1}}$) is rotated through a right angle "
                f"in the anticlockwise direction about the point $C=c+di$, where "
                f"$a={a}$, $b={b}$, $c={c}$ and $d={d}$. The real part of the image is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "A $90^\\circ$ anticlockwise turn about $C$ maps $z$ to $z'=C+i(z-C)$; multiplication by $i$ swaps and negates components.",
                "steps": [
                    {"stepNumber": 1, "title": "Relative position",
                     "bodyLatex": f"$z-C=({latex_expr(a-c)})+({latex_expr(b-d)})i$."},
                    {"stepNumber": 2, "title": "Rotate and translate",
                     "bodyLatex": f"$i(z-C)=({latex_expr(-(b-d))})+({latex_expr(a-c)})i$, so $z'=({latex_expr(c-(b-d))})+({latex_expr(d+(a-c))})i$ and $\\operatorname{{Re}}(z')={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: Re(c + i(z-c)) = c-b+d = {ans}.",
            },
            "dedup_key": f"{a}|{b}|{c}|{d}",
        }


class M03ISeries(BaseGenerator):
    """Tier 2 (canonical geometric-series gap): |1 + i + ... + i^(n-1)|."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_i_series"
    difficulty = "easy"; tags = ["complex-numbers", "series"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.randint(7, 30))
        top = int(n) - 1
        ans = sp.simplify(sp.Abs((1 - sp.I ** int(n)) / (1 - sp.I)))
        pool = sorted({sp.Integer(0), sp.Integer(1), sp.sqrt(2), sp.Integer(2)}
                      - {ans}, key=lambda v: v.evalf())
        wrong = rng.sample(pool, 3)
        values = [ans] + wrong
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $S=1+i+i^{{2}}+\\ldots+i^{{{top}}}$ ($n$ terms, "
                f"$i=\\sqrt{{-1}}$) with $n={n}$, then $|S|$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$S=\\dfrac{1-i^n}{1-i}$ (geometric series); powers of $i$ repeat with period $4$, so $|S|\\in\\{0,1,\\sqrt2\\}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Sum the series",
                     "bodyLatex": f"$S=\\dfrac{{1-i^{{n}}}}{{1-i}}=\\dfrac{{1-i^{{{n}}}}}{{1-i}}={latex_expr(sp.simplify((1 - sp.I ** int(n)) / (1 - sp.I)))}$."},
                    {"stepNumber": 2, "title": "Modulus",
                     "bodyLatex": f"$|S|={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: |(1-i^n)/(1-i)| = {ans}.",
            },
            "dedup_key": str(n),
        }


class M03CircleDistanceMax(BaseGenerator):
    """Tier 1 (JEE locus-distance cluster): maximum |z-A| on |z-C|=r."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_circle_distance_max"
    difficulty = "easy"; tags = ["complex-numbers", "loci"]

    def make(self, rng: SeededRNG):
        dx, dy, D = rng.choice(_TRIPS)
        sx = sp.Integer(rng.choice([1, -1])); sy = sp.Integer(rng.choice([1, -1]))
        c = sp.Integer(rng.choice([0, 1, 2]))
        d = sp.Integer(rng.choice([0, 1, 2]))
        r = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 11]))
        a = c + sx * sp.Integer(dx)
        b = d + sy * sp.Integer(dy)
        ans = sp.Integer(D) + r
        slips = _dw(ans, [sp.Abs(sp.Integer(D) - r), sp.Integer(D), r, ans - 1],
                    positive=True)
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $z$ lies on the circle $|z-(c+di)|=r$ ($z\\in\\mathbb{{C}}$, "
                f"$i=\\sqrt{{-1}}$), where $a={a}$, $b={b}$, $c={c}$, $d={d}$, $r={r}$, "
                f"then the maximum value of $|z-(a+bi)|$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For a point $A$ and circle centre $C$ radius $r$, $\\max_{z\\in C}|z-A|=|A-C|+r$.",
                "steps": [
                    {"stepNumber": 1, "title": "Centre-to-point distance",
                     "bodyLatex": f"$|A-C|=\\sqrt{{(a-c)^2+(b-d)^2}}=\\sqrt{{{latex_expr((a-c)**2)}+{latex_expr((b-d)**2)}}}={latex_expr(D)}$."},
                    {"stepNumber": 2, "title": "Add the radius",
                     "bodyLatex": f"$\\max|z-A|={latex_expr(D)}+{r}={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: sqrt((a-c)^2+(b-d)^2)+r = {ans}.",
            },
            "dedup_key": f"{a}|{b}|{c}|{d}|{r}",
        }


class M03TriangleAreaGeneral(BaseGenerator):
    """Tier 1 (JEE area items): shoelace area of a triangle with Gaussian vertices."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_triangle_area_general"
    difficulty = "medium"; tags = ["complex-numbers", "geometry"]

    def make(self, rng: SeededRNG):
        x1 = sp.Integer(rng.randint(-3, 3)); y1 = sp.Integer(rng.randint(-3, 3))
        p, q, _h = rng.choice(_TRIPS)
        s1 = sp.Integer(rng.choice([1, -1])); s2 = sp.Integer(rng.choice([1, -1]))
        x2 = x1 + s1 * sp.Integer(p); y2 = y1 + s2 * sp.Integer(q)
        u = sp.Integer(rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
        w = sp.Integer(rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
        x3 = x1 + u; y3 = y1 + w
        cross = sp.expand((x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1))
        if cross == 0:
            raise AssertionError("collinear vertices")
        ans = sp.Abs(cross) / 2
        slips = _dw(ans, [sp.Abs(cross), sp.Abs(cross) / 4,
                          (sp.Abs(cross) + 2) / 2, (sp.Abs(cross) - 2) / 2],
                    positive=True)
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The points $A(z_1)$, $B(z_2)$ and $C(z_3)$ in the Argand plane "
                f"($i=\\sqrt{{-1}}$) have $z_1=x_1+y_1i$, $z_2=x_2+y_2i$, "
                f"$z_3=x_3+y_3i$, where $x_1={x1}$, $y_1={y1}$, $x_2={x2}$, $y_2={y2}$, "
                f"$x_3={x3}$, $y_3={y3}$. The area of triangle $ABC$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "The area equals half the absolute cross product $\\tfrac12\\left|(x_2-x_1)(y_3-y_1)-(y_2-y_1)(x_3-x_1)\\right|$.",
                "steps": [
                    {"stepNumber": 1, "title": "Cross product",
                     "bodyLatex": f"$\\left|(x_2-x_1)(y_3-y_1)-(y_2-y_1)(x_3-x_1)\\right|={latex_expr(sp.Abs(cross))}$."},
                    {"stepNumber": 2, "title": "Half",
                     "bodyLatex": f"$\\text{{area}}=\\dfrac{{{latex_expr(sp.Abs(cross))}}}{{2}}={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: |cross|/2 = {ans}.",
            },
            "dedup_key": f"{cross}|{x1}|{y1}",
        }


class M03CollinearParam(BaseGenerator):
    """Tier 1 (JELET legacy 2019 q3 family): real y making three Argand points collinear."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_collinear_param"
    difficulty = "medium"; tags = ["complex-numbers", "geometry"]

    def make(self, rng: SeededRNG):
        for _ in range(10):
            x1 = sp.Integer(rng.randint(-4, 4)); y1 = sp.Integer(rng.randint(-4, 4))
            x2 = sp.Integer(rng.randint(-4, 4)); y2 = sp.Integer(rng.randint(-4, 4))
            x3 = sp.Integer(rng.randint(-4, 4))
            if x1 == x2 or x3 == x1 or x3 == x2 or y1 == y2:
                continue
            num = sp.expand((y2 - y1) * (x3 - x1))
            if num % (x2 - x1) != 0:
                continue
            ans = sp.simplify(y1 + num / (x2 - x1))
            if not ans.is_Integer or ans == y1 or (ans == y2 and x3 == x2) or ans == 0:
                continue
            break
        else:
            raise AssertionError("no collinear draw")
        slips = _dw(ans, [y1, y2, ans + 1, ans - 1])
        values = [ans] + slips
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The points $z_1=x_1+y_1i$, $z_2=x_2+y_2i$ and $z_3=x_3+yi$ "
                f"($i=\\sqrt{{-1}}$) are collinear, where $x_1={x1}$, $y_1={y1}$, "
                f"$x_2={x2}$, $y_2={y2}$ and $x_3={x3}$. The real number $y$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Collinearity means the cross product vanishes: $(x_2-x_1)(y-y_1)-(y_2-y_1)(x_3-x_1)=0$.",
                "steps": [
                    {"stepNumber": 1, "title": "Cross-product condition",
                     "bodyLatex": f"$(x_2-x_1)(y-y_1)=(y_2-y_1)(x_3-x_1)={latex_expr(num)}$."},
                    {"stepNumber": 2, "title": "Solve for y",
                     "bodyLatex": f"$y=y_1+\\dfrac{{(y_2-y_1)(x_3-x_1)}}{{x_2-x_1}}={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: y1+(y2-y1)(x3-x1)/(x2-x1) = {ans}.",
            },
            "dedup_key": f"{x1}|{y1}|{x2}|{y2}|{x3}",
        }


class M03AmpPowerRatio(BaseGenerator):
    """Tier 1 (JEE argument cluster): principal argument of (1+i)^m/(1-i)^n."""
    unit_id = "M03"; subject_id = "MATH"; template = "complex_amp_power_ratio"
    difficulty = "hard"; tags = ["complex-numbers", "argument"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.randint(1, 4)); n = sp.Integer(rng.randint(1, 4))
        r = (int(m) + int(n)) % 8
        if r == 0:
            raise AssertionError("zero argument")
        ans = sp.simplify(r * sp.pi / 4) if r <= 4 else sp.simplify((r - 8) * sp.pi / 4)
        pool = sorted({sp.pi / 2, 3 * sp.pi / 4, sp.pi, -3 * sp.pi / 4, -sp.pi / 2,
                       -sp.pi / 4, sp.pi / 4} - {ans}, key=lambda v: v.evalf())
        wrong = rng.sample(pool, 3)
        values = [ans] + wrong
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The principal argument of $\\dfrac{{(1+i)^{{m}}}}{{(1-i)^{{n}}}}$ "
                f"($i=\\sqrt{{-1}}$), where $m={m}$ and $n={n}$, is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\arg(1+i)=\\pi/4$ and $\\arg(1-i)=-\\pi/4$, so the quotient has argument $(m+n)\\pi/4$, wrapped into $(-\\pi,\\pi]$.",
                "steps": [
                    {"stepNumber": 1, "title": "Argument of the quotient",
                     "bodyLatex": f"$m\\cdot\\dfrac{{\\pi}}{{4}}-n\\left(-\\dfrac{{\\pi}}{{4}}\\right)=\\dfrac{{(m+n)\\pi}}{{4}}=\\dfrac{{{int(m) + int(n)}\\pi}}{{4}}$."},
                    {"stepNumber": 2, "title": "Principal value",
                     "bodyLatex": f"$\\arg={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: (m+n)*pi/4 wrapped into (-pi,pi] = {ans}.",
            },
            "dedup_key": f"{m + n}",
        }
