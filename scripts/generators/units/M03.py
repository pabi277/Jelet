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
