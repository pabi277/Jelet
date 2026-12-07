"""M05 · Vector Algebra — SymPy-verified procedural generators.

Dot product, 2D cross-product magnitude, vector magnitude, and scalar projection,
plus 24 Phase-20 JELET-focused 3D Vector Algebra templates (23 Tier-1 PYQ-backed
+ 1 Tier-2 canonical syllabus gap).
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class M05DotProduct(BaseGenerator):
    unit_id = "M05"; subject_id = "MATH"; template = "vector_dot"
    difficulty = "easy"; tags = ["vector-algebra", "dot-product"]

    def make(self, rng: SeededRNG):
        a1 = sp.Integer(rng.choice([1, 2, 3]))
        a2 = sp.Integer(rng.choice([1, 2, 3]))
        b1 = sp.Integer(rng.choice([1, 2]))
        b2 = sp.Integer(rng.choice([1, 2, 3]))
        dot = sp.simplify(a1 * b1 + a2 * b2)
        values = [dot, a1 * b1 - a2 * b2, a1 * b2 + a2 * b1, -dot]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [dot, dot + 1, dot - 1, dot + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For vectors $\\vec{{a}}=({a1},{a2})$ and $\\vec{{b}}=({b1},{b2})$ with "
                f"$a_1={a1}$, $a_2={a2}$, $b_1={b1}$, $b_2={b2}$, the dot product $\\vec{{a}}\\cdot\\vec{{b}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\vec{a}\\cdot\\vec{b}=a_1b_1+a_2b_2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Component multiplication",
                     "bodyLatex": f"$\\vec{{a}}\\cdot\\vec{{b}} = {a1}\\cdot{b1} + {a2}\\cdot{b2} = {latex_expr(dot)}$."},
                ],
                "verification_note": f"sympy: dot = a1*b1 + a2*b2 = {dot}.",
            },
        }


class M05CrossMagnitude(BaseGenerator):
    unit_id = "M05"; subject_id = "MATH"; template = "vector_cross_mag"
    difficulty = "medium"; tags = ["vector-algebra", "cross-product"]

    def make(self, rng: SeededRNG):
        a1 = sp.Integer(rng.choice([1, 2, 3]))
        a2 = sp.Integer(rng.choice([1, 2]))
        b1 = sp.Integer(rng.choice([1, 2]))
        b2 = sp.Integer(rng.choice([2, 3, 4]))
        cross = sp.simplify(a1 * b2 - a2 * b1)
        mag = sp.Abs(cross)
        values = [mag, cross, -mag, a1 * b1 + a2 * b2]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [mag, mag + 1, mag - 1, mag + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For vectors $\\vec{{a}}=({a1},{a2})$ and $\\vec{{b}}=({b1},{b2})$ with "
                f"$a_1={a1}$, $a_2={a2}$, $b_1={b1}$, $b_2={b2}$, the magnitude $|\\vec{{a}}\\times\\vec{{b}}|$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For 2D vectors, $|\\vec{a}\\times\\vec{b}|=|a_1b_2-a_2b_1|$.",
                "steps": [
                    {"stepNumber": 1, "title": "Cross-product magnitude",
                     "bodyLatex": f"$|\\vec{{a}}\\times\\vec{{b}}| = |{a1}\\cdot{b2} - {a2}\\cdot{b1}| = |{latex_expr(cross)}| = {latex_expr(mag)}$."},
                ],
                "verification_note": f"sympy: |a x b| = |a1*b2 - a2*b1| = {mag}.",
            },
        }


class M05VectorMagnitude(BaseGenerator):
    unit_id = "M05"; subject_id = "MATH"; template = "vector_magnitude"
    difficulty = "easy"; tags = ["vector-algebra", "magnitude"]

    def make(self, rng: SeededRNG):
        a1, a2 = rng.choice([(3, 4), (5, 12), (6, 8), (8, 15), (9, 12), (20, 21),
                            (7, 24), (12, 16), (15, 20), (10, 24), (9, 40), (28, 45)])
        a1 = sp.Integer(a1); a2 = sp.Integer(a2)
        mag = sp.simplify(sp.sqrt(a1**2 + a2**2))
        values = [mag, a1, a2, mag + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [mag, mag + 1, mag - 1, mag + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"The magnitude of the vector $\\vec{{a}}=({a1},{a2})$ with $a_1={a1}$, $a_2={a2}$ is",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$|\\vec{a}|=\\sqrt{a_1^2+a_2^2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the magnitude formula",
                     "bodyLatex": f"$|\\vec{{a}}| = \\sqrt{{a_1^2+a_2^2}} = \\sqrt{{{a1}^2+{a2}^2}} = {latex_expr(mag)}$."},
                ],
                "verification_note": f"sympy: |a| = sqrt(a1^2+a2^2) = {mag}.",
            },
        }


class M05ScalarProjection(BaseGenerator):
    unit_id = "M05"; subject_id = "MATH"; template = "vector_projection"
    difficulty = "medium"; tags = ["vector-algebra", "projection"]

    def make(self, rng: SeededRNG):
        b1, b2 = rng.choice([(3, 4), (5, 12), (6, 8), (8, 15), (9, 12)])
        b1 = sp.Integer(b1); b2 = sp.Integer(b2)
        bmag = sp.simplify(sp.sqrt(b1**2 + b2**2))
        a1 = sp.Integer(rng.choice([1, 2, 3]))
        a2 = sp.Integer(rng.choice([1, 2]))
        proj = sp.simplify((a1 * b1 + a2 * b2) / bmag)
        values = [proj, (a1 * b1 + a2 * b2) / (b1 + b2), -proj, a1 * b1 + a2 * b2]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [proj, proj + 1, proj - 1, proj + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The scalar projection of $\\vec{{a}}=({a1},{a2})$ on $\\vec{{b}}=({b1},{b2})$ with "
                f"$a_1={a1}$, $a_2={a2}$, $b_1={b1}$, $b_2={b2}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Scalar projection $=\\dfrac{\\vec{a}\\cdot\\vec{b}}{|\\vec{b}|}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Project",
                     "bodyLatex": "Projection $= \\frac{a_1 b_1 + a_2 b_2}{|\\vec{b}|} = \\frac{" + str(a1 * b1 + a2 * b2) + "}{" + latex_expr(bmag) + "} = " + latex_expr(proj) + "$."},
                ],
                "verification_note": f"sympy: proj = (a1*b1+a2*b2)/|b| = {proj}.",
            },
        }


# --------------------------------------------------------------------------- #
# Phase 20 helpers — clean 3D vector formatting & distinct option builders
# --------------------------------------------------------------------------- #
_NZ_IJK = (-5, -4, -3, -2, 2, 3, 4, 5)
_SMALL_IJK = (-4, -3, -2, 2, 3, 4)


def _p(n) -> str:
    """Parenthesize negative numbers when used in products or powers."""
    v = sp.simplify(n)
    s = latex_expr(v)
    return f"({s})" if v.is_real and v < 0 else s


def _ijk(x, y, z) -> str:
    """Format x*i + y*j + z*k cleanly for non-zero integer coefficients (|c| >= 2)."""
    xi, yi, zi = int(x), int(y), int(z)
    assert abs(xi) >= 2 and abs(yi) >= 2 and abs(zi) >= 2
    sy = f"+ {yi}" if yi > 0 else f"- {abs(yi)}"
    sz = f"+ {zi}" if zi > 0 else f"- {abs(zi)}"
    return f"{xi}\\hat{{i}} {sy}\\hat{{j}} {sz}\\hat{{k}}"


def _ijk_any(x, y, z) -> str:
    """Format any 3D vector x*i + y*j + z*k cleanly for solution display."""
    parts = []
    for c, hat in ((sp.simplify(x), "\\hat{i}"), (sp.simplify(y), "\\hat{j}"), (sp.simplify(z), "\\hat{k}")):
        if c == 0:
            continue
        neg = bool(c.is_real and c < 0)
        ac = sp.Abs(c)
        coeff = "" if ac == 1 else latex_expr(ac)
        if not parts:
            parts.append(f"-{coeff}{hat}" if neg else f"{coeff}{hat}")
        else:
            parts.append(f"- {coeff}{hat}" if neg else f"+ {coeff}{hat}")
    return " ".join(parts) if parts else "0"


def _distinct_opts(rng: SeededRNG, ans, candidates):
    """Ensure 4 distinct finite real SymPy options with ans at index 0 before shuffle."""
    ans_s = sp.simplify(ans)
    assert ans_s.is_real and ans_s.is_finite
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
# Block A — Position Vectors, Section/Ratio Formula & Collinearity
# --------------------------------------------------------------------------- #
class M05SectionInternalSum(BaseGenerator):
    """Tier 1 — JEE Main 2025-0026, 2020-0175; JELET Legacy 2021 Q6."""
    unit_id = "M05"; subject_id = "MATH"; template = "vec_section_internal_sum"
    difficulty = "easy"; tags = ["vector-algebra", "section-formula", "position-vector"]

    def make(self, rng: SeededRNG):
        a1 = sp.Integer(rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
        a2 = sp.Integer(rng.choice([-3, -2, -1, 1, 2, 3, 4]))
        a3 = sp.Integer(rng.choice([-4, -2, -1, 1, 2, 3, 5]))
        b1 = sp.Integer(rng.choice([-3, -1, 1, 2, 4, 5]))
        b2 = sp.Integer(rng.choice([-4, -1, 1, 2, 3, 5]))
        b3 = sp.Integer(rng.choice([-3, -2, 1, 2, 4, 6]))
        m, n = rng.choice([(1, 2), (2, 3), (3, 2), (1, 3), (3, 4), (2, 5), (4, 1)])
        m, n = sp.Integer(m), sp.Integer(n)
        assert (a1, a2, a3) != (b1, b2, b3)
        rx = sp.Rational(m * b1 + n * a1, m + n)
        ry = sp.Rational(m * b2 + n * a2, m + n)
        rz = sp.Rational(m * b3 + n * a3, m + n)
        ans = sp.simplify(rx + ry + rz)
        assert ans != 0
        wrong_swap = sp.Rational(n * (b1 + b2 + b3) + m * (a1 + a2 + a3), m + n)
        wrong_ext = sp.Rational(m * (b1 + b2 + b3) - n * (a1 + a2 + a3), m - n)
        wrong_mid = sp.Rational((a1 + a2 + a3) + (b1 + b2 + b3), 2)
        options, correct = _distinct_opts(rng, ans, [wrong_swap, wrong_ext, wrong_mid])
        return {
            "stem": (
                f"Point $P$ divides the line segment joining $A({a1}, {a2}, {a3})$ and "
                f"$B({b1}, {b2}, {b3})$ internally in the ratio ${m}:{n}$. "
                f"If $\\vec{{r}}_P$ is the position vector of $P$, then "
                f"$\\vec{{r}}_P\\cdot(\\hat{{i}}+\\hat{{j}}+\\hat{{k}})$ equals"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(m), int(n), int(a1 + a2 + a3), int(b1 + b2 + b3)),
            "solution": {
                "conceptSummary": "Internal section formula: $\\vec{r}_P = \\dfrac{m\\vec{b} + n\\vec{a}}{m + n}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the internal section formula",
                     "bodyLatex": (
                         f"$\\vec{{r}}_P = \\dfrac{{{m}({b1},{b2},{b3}) + {n}({a1},{a2},{a3})}}{{{m}+{n}}} "
                         f"= \\left({latex_expr(rx)},\\,{latex_expr(ry)},\\,{latex_expr(rz)}\\right)$."
                     )},
                    {"stepNumber": 2, "title": "Sum the three rectangular components",
                     "bodyLatex": (
                         f"$\\vec{{r}}_P\\cdot(\\hat{{i}}+\\hat{{j}}+\\hat{{k}}) = "
                         f"{latex_expr(rx)} + {_p(ry)} + {_p(rz)} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: r_P.(1,1,1) = {ans}.",
            },
        }


class M05SectionExternalMagSq(BaseGenerator):
    """Tier 2 — canonical Math-E external section/ratio formula gap."""
    unit_id = "M05"; subject_id = "MATH"; template = "vec_section_external_mag_sq"
    difficulty = "medium"; tags = ["vector-algebra", "section-formula", "magnitude"]

    def make(self, rng: SeededRNG):
        a1 = sp.Integer(rng.choice([-3, -2, -1, 1, 2, 3]))
        a2 = sp.Integer(rng.choice([-2, -1, 1, 2, 3, 4]))
        a3 = sp.Integer(rng.choice([-3, -1, 1, 2, 4]))
        b1 = sp.Integer(rng.choice([-2, -1, 1, 2, 3, 4]))
        b2 = sp.Integer(rng.choice([-3, -2, 1, 2, 3]))
        b3 = sp.Integer(rng.choice([-2, -1, 1, 3, 4]))
        m, n = rng.choice([(2, 1), (3, 1), (3, 2), (4, 3), (1, 2), (2, 3)])
        m, n = sp.Integer(m), sp.Integer(n)
        assert (a1, a2, a3) != (b1, b2, b3)
        qx = sp.Rational(m * b1 - n * a1, m - n)
        qy = sp.Rational(m * b2 - n * a2, m - n)
        qz = sp.Rational(m * b3 - n * a3, m - n)
        assert qx != 0 and qy != 0 and qz != 0
        ans = sp.simplify(qx**2 + qy**2 + qz**2)
        wrong_int = sp.simplify(
            sp.Rational(m * b1 + n * a1, m + n)**2
            + sp.Rational(m * b2 + n * a2, m + n)**2
            + sp.Rational(m * b3 + n * a3, m + n)**2
        )
        wrong_swap = sp.simplify(
            sp.Rational(n * b1 - m * a1, n - m)**2
            + sp.Rational(n * b2 - m * a2, n - m)**2
            + sp.Rational(n * b3 - m * a3, n - m)**2
        )
        wrong_denom = sp.simplify(((m * b1 - n * a1)**2 + (m * b2 - n * a2)**2 + (m * b3 - n * a3)**2) / (m + n)**2)
        options, correct = _distinct_opts(rng, ans, [wrong_int, wrong_swap, wrong_denom])
        return {
            "stem": (
                f"Point $Q$ divides the segment joining $A({a1}, {a2}, {a3})$ and "
                f"$B({b1}, {b2}, {b3})$ externally in the ratio ${m}:{n}$. "
                f"If $\\vec{{r}}_Q$ is the position vector of $Q$, then $|\\vec{{r}}_Q|^{{2}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(m), int(n), str(ans)),
            "solution": {
                "conceptSummary": "External section formula: $\\vec{r}_Q = \\dfrac{m\\vec{b} - n\\vec{a}}{m - n}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Compute the position vector of Q",
                     "bodyLatex": (
                         f"$\\vec{{r}}_Q = \\dfrac{{{m}({b1},{b2},{b3}) - {n}({a1},{a2},{a3})}}{{{m}-{n}}} "
                         f"= \\left({latex_expr(qx)},\\,{latex_expr(qy)},\\,{latex_expr(qz)}\\right)$."
                     )},
                    {"stepNumber": 2, "title": "Evaluate the squared magnitude",
                     "bodyLatex": (
                         f"$|\\vec{{r}}_Q|^{{2}} = {_p(qx)}^{{2}} + {_p(qy)}^{{2}} + {_p(qz)}^{{2}} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: |r_Q|^2 = {ans}.",
            },
        }


class M05CollinearPointsParam(BaseGenerator):
    """Tier 1 — JELET Legacy 2019 Q6, 2018 Q20; JEE Main 2023-0106."""
    unit_id = "M05"; subject_id = "MATH"; template = "vec_collinear_points_param"
    difficulty = "easy"; tags = ["vector-algebra", "collinearity", "position-vector"]

    def make(self, rng: SeededRNG):
        a1 = sp.Integer(rng.choice([-3, -2, -1, 1, 2, 3]))
        a2 = sp.Integer(rng.choice([-4, -2, -1, 1, 2, 4]))
        a3 = sp.Integer(rng.choice([-3, -1, 1, 2, 3]))
        dx = sp.Integer(rng.choice([-3, -2, -1, 1, 2, 3]))
        dy = sp.Integer(rng.choice([-3, -2, 1, 2, 4]))
        dz = sp.Integer(rng.choice([-3, -2, 2, 3]))
        assert dx + dy != 0
        b1, b2, b3 = a1 + dx, a2 + dy, a3 + dz
        lam = rng.choice([sp.Integer(-2), sp.Integer(2), sp.Integer(3), sp.Integer(-3), sp.Rational(3, 2), sp.Rational(-1, 2)])
        c3 = sp.simplify(a3 + lam * dz)
        assert c3.is_integer and c3 != a3 and c3 != b3
        alpha = sp.simplify(a1 + lam * dx)
        beta = sp.simplify(a2 + lam * dy)
        ans = sp.simplify(alpha + beta)
        wrong1 = sp.simplify(a1 - lam * dx + a2 - lam * dy)
        wrong2 = sp.simplify(alpha - beta)
        wrong3 = sp.simplify(b1 + lam * dx + b2 + lam * dy)
        options, correct = _distinct_opts(rng, ans, [wrong1, wrong2, wrong3])
        return {
            "stem": (
                f"If the points with position vectors $A({a1}, {a2}, {a3})$, "
                f"$B({b1}, {b2}, {b3})$, and $C(\\alpha, \\beta, {c3})$ are collinear, "
                f"then $\\alpha + \\beta$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (str(lam), int(dx), int(dy), int(dz), str(ans)),
            "solution": {
                "conceptSummary": "Three points $A, B, C$ are collinear iff $\\overrightarrow{AC} = \\lambda\\overrightarrow{AB}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Find the scalar multiple from the z-components",
                     "bodyLatex": (
                         f"$\\overrightarrow{{AB}} = ({dx}, {dy}, {dz})$ and $c_z - a_z = {c3} - {_p(a3)} = {c3 - a3}$, "
                         f"so $\\lambda = \\dfrac{{{c3 - a3}}}{{{dz}}} = {latex_expr(lam)}$."
                     )},
                    {"stepNumber": 2, "title": "Compute the unknown coordinates and add",
                     "bodyLatex": (
                         f"$\\alpha = {a1} + {_p(lam)}\\cdot{_p(dx)} = {latex_expr(alpha)}$ and "
                         f"$\\beta = {a2} + {_p(lam)}\\cdot{_p(dy)} = {latex_expr(beta)}$, "
                         f"giving $\\alpha + \\beta = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: alpha={alpha}, beta={beta}, alpha+beta={ans}.",
            },
        }


# --------------------------------------------------------------------------- #
# Block B — Rectangular Resolution, Unit Vectors & Direction Cosines
# --------------------------------------------------------------------------- #
class M05DirectionCosinesComp(BaseGenerator):
    """Tier 1 — M05.json SF02; WBJEE Solved #244; JEE Main 2019-0182, 2023-0101."""
    unit_id = "M05"; subject_id = "MATH"; template = "vec_direction_cosines_comp"
    difficulty = "easy"; tags = ["vector-algebra", "direction-cosines", "resolution"]

    def make(self, rng: SeededRNG):
        a_deg, b_deg = rng.choice([(60, 45), (45, 60), (60, 60)])
        a_deg, b_deg = sp.Integer(a_deg), sp.Integer(b_deg)
        alpha = a_deg * sp.pi / 180
        beta = b_deg * sp.pi / 180
        R = sp.Integer(rng.choice([4, 6, 8, 10, 12, 14, 16]))
        l = sp.cos(alpha)
        m = sp.cos(beta)
        n = sp.simplify(sp.sqrt(1 - l**2 - m**2))
        ans = sp.simplify(R * n)
        wrong_sq = sp.simplify(R * (1 - l**2 - m**2))
        wrong_lin = sp.simplify(R * (1 - l - m))
        wrong_sin = sp.simplify(R * sp.sqrt(sp.sin(alpha)**2 + sp.sin(beta)**2))
        options, correct = _distinct_opts(rng, ans, [wrong_sq, wrong_lin, wrong_sin, -ans])
        return {
            "stem": (
                f"A vector $\\vec{{r}}$ of magnitude $R={R}$ lies in the first octant and makes "
                f"angles $\\alpha={a_deg}^{{\\circ}}$ with the positive $x$-axis and $\\beta={b_deg}^{{\\circ}}$ "
                f"with the positive $y$-axis. Its $z$-component $\\vec{{r}}\\cdot\\hat{{k}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(R), tuple(sorted([int(a_deg), int(b_deg)]))),
            "solution": {
                "conceptSummary": "Direction cosines satisfy $\\cos^{2}\\alpha + \\cos^{2}\\beta + \\cos^{2}\\gamma = 1$, and $r_z = R\\cos\\gamma$.",
                "steps": [
                    {"stepNumber": 1, "title": "Use the direction-cosine identity",
                     "bodyLatex": (
                         f"$\\cos^{{2}}\\gamma = 1 - \\cos^{{2}}{a_deg}^{{\\circ}} - \\cos^{{2}}{b_deg}^{{\\circ}} "
                         f"= 1 - {latex_expr(l**2)} - {latex_expr(m**2)} = {latex_expr(n**2)}$."
                     )},
                    {"stepNumber": 2, "title": "Take the positive first-octant root and scale by R",
                     "bodyLatex": (
                         f"In the first octant $\\cos\\gamma = {latex_expr(n)} > 0$, so "
                         f"$r_z = {R}\\cdot{latex_expr(n)} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: r_z = R*sqrt(1 - cos^2(alpha) - cos^2(beta)) = {ans}.",
            },
        }


class M05UnitXYPerpWeighted(BaseGenerator):
    """Tier 1 — Official JELET 2026 Set A Q26; JELET Legacy B.Sc. 2021 Q56."""
    unit_id = "M05"; subject_id = "MATH"; template = "vec_unit_xy_perp_weighted"
    difficulty = "easy"; tags = ["vector-algebra", "unit-vector", "orthogonality"]

    def make(self, rng: SeededRNG):
        p, q = rng.choice([(3, 4), (4, 3), (5, 12), (12, 5), (8, 15), (7, 24), (1, 2), (2, 3)])
        p, q = sp.Integer(p), sp.Integer(q)
        c1, c2 = rng.choice([(1, 2), (2, 3), (3, 1), (2, -1), (3, 2), (4, 1)])
        c1, c2 = sp.Integer(c1), sp.Integer(c2)
        # Vector p*i - q*j + k; in xy-plane u = (u1, u2, 0) with u1 > 0 and p*u1 - q*u2 = 0 => (q, p)/sqrt(p^2+q^2)
        norm = sp.simplify(sp.sqrt(p**2 + q**2))
        u1 = sp.simplify(q / norm)
        u2 = sp.simplify(p / norm)
        ans = sp.simplify(c1 * u1 + c2 * u2)
        assert ans != 0
        wrong_3d = sp.simplify((c1 * q + c2 * p) / sp.sqrt(p**2 + q**2 + 1))
        wrong_swap = sp.simplify((c1 * p + c2 * q) / norm)
        wrong_sign = sp.simplify((c1 * q - c2 * p) / norm)
        options, correct = _distinct_opts(rng, ans, [wrong_3d, wrong_swap, wrong_sign])
        c2_term = f"+ {c2}u_{{2}}" if c2 > 1 else (f"+ u_{{2}}" if c2 == 1 else (f"- u_{{2}}" if c2 == -1 else f"- {abs(int(c2))}u_{{2}}"))
        c1_term = f"u_{{1}}" if c1 == 1 else f"{c1}u_{{1}}"
        return {
            "stem": (
                f"Let $\\hat{{u}} = u_{{1}}\\hat{{i}} + u_{{2}}\\hat{{j}}$ with $u_{{1}} > 0$ be the unit vector "
                f"parallel to the $xy$-plane and perpendicular to $\\vec{{v}} = {p}\\hat{{i}} - {q}\\hat{{j}} + \\hat{{k}}$. "
                f"With weights $w_{{1}}={c1}$ and $w_{{2}}={c2}$, the value of ${c1_term} {c2_term}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(p), int(q), int(c1), int(c2)),
            "solution": {
                "conceptSummary": "A vector in the $xy$-plane has zero $\\hat{k}$-component, and $\\hat{u}\\cdot\\vec{v}=0$.",
                "steps": [
                    {"stepNumber": 1, "title": "Impose orthogonality in the xy-plane",
                     "bodyLatex": (
                         f"Since $\\hat{{u}} = u_{{1}}\\hat{{i}} + u_{{2}}\\hat{{j}}$, $\\hat{{u}}\\cdot\\vec{{v}} = "
                         f"{p}u_{{1}} - {q}u_{{2}} = 0$, so $(u_{{1}}, u_{{2}}) \\propto ({q}, {p})$ with $u_{{1}} > 0$."
                     )},
                    {"stepNumber": 2, "title": "Normalize to unit length and evaluate",
                     "bodyLatex": (
                         f"$\\sqrt{{{q}^{{2}}+{p}^{{2}}}} = {latex_expr(norm)}$, so "
                         f"$u_{{1}} = {latex_expr(u1)}$ and $u_{{2}} = {latex_expr(u2)}$. "
                         f"Hence ${c1_term} {c2_term} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: u=({u1},{u2},0), w1*u1+w2*u2={ans}.",
            },
        }


class M05DecompPerpMagSq(BaseGenerator):
    """Tier 1 — JEE Main 2025-0029, 2023-0095, 2019-0183; Math-E rectangular resolution."""
    unit_id = "M05"; subject_id = "MATH"; template = "vec_decomp_perp_mag_sq"
    difficulty = "medium"; tags = ["vector-algebra", "resolution", "projection"]

    def make(self, rng: SeededRNG):
        a1, a2, a3 = [sp.Integer(rng.choice(_SMALL_IJK)) for _ in range(3)]
        b1, b2, b3 = [sp.Integer(rng.choice(_SMALL_IJK)) for _ in range(3)]
        dot = a1 * b1 + a2 * b2 + a3 * b3
        assert dot != 0
        # Ensure non-collinear
        cx = a2 * b3 - a3 * b2
        cy = a3 * b1 - a1 * b3
        cz = a1 * b2 - a2 * b1
        assert cx != 0 or cy != 0 or cz != 0
        asq = a1**2 + a2**2 + a3**2
        bsq = b1**2 + b2**2 + b3**2
        par_sq = sp.Rational(dot**2, bsq)
        ans = sp.simplify(asq - par_sq)
        assert ans > 0
        wrong_par = par_sq
        wrong_div_a = sp.simplify(bsq - sp.Rational(dot**2, asq))
        wrong_nosq = sp.simplify(asq - sp.Rational(sp.Abs(dot), bsq))
        options, correct = _distinct_opts(rng, ans, [wrong_par, wrong_div_a, wrong_nosq])
        return {
            "stem": (
                f"Let $\\vec{{a}} = {_ijk(a1, a2, a3)}$ be resolved as $\\vec{{a}} = \\vec{{a}}_{{\\parallel}} + \\vec{{a}}_{{\\perp}}$, "
                f"where $\\vec{{a}}_{{\\parallel}}$ is parallel to $\\vec{{b}} = {_ijk(b1, b2, b3)}$ and "
                f"$\\vec{{a}}_{{\\perp}}$ is perpendicular to $\\vec{{b}}$. Then $|\\vec{{a}}_{{\\perp}}|^{{2}}$ equals"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(asq), int(bsq), int(abs(dot))),
            "solution": {
                "conceptSummary": "$\\vec{a}_{\\parallel} = \\dfrac{\\vec{a}\\cdot\\vec{b}}{|\\vec{b}|^{2}}\\vec{b}$ and $|\\vec{a}_{\\perp}|^{2} = |\\vec{a}|^{2} - \\dfrac{(\\vec{a}\\cdot\\vec{b})^{2}}{|\\vec{b}|^{2}}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Compute the dot product and squared lengths",
                     "bodyLatex": (
                         f"$\\vec{{a}}\\cdot\\vec{{b}} = {dot}$, $|\\vec{{a}}|^{{2}} = {asq}$, and $|\\vec{{b}}|^{{2}} = {bsq}$."
                     )},
                    {"stepNumber": 2, "title": "Subtract the parallel component squared length",
                     "bodyLatex": (
                         f"$|\\vec{{a}}_{{\\perp}}|^{{2}} = {asq} - \\dfrac{{{_p(dot)}^{{2}}}}{{{bsq}}} "
                         f"= {asq} - {latex_expr(par_sq)} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: |a_perp|^2 = |a|^2 - (a.b)^2/|b|^2 = {ans}.",
            },
        }


# --------------------------------------------------------------------------- #
# Block C — Vector Addition, Subtraction, Scalar Multiplication & Modulus Laws
# --------------------------------------------------------------------------- #
class M05ZeroSumPairwiseDot(BaseGenerator):
    """Tier 1 — Official JELET 2024 Q19 (`q011`), JELET Legacy 2017 Q3, JEE 2020-0166."""
    unit_id = "M05"; subject_id = "MATH"; template = "vec_zero_sum_pairwise_dot"
    difficulty = "easy"; tags = ["vector-algebra", "dot-product", "modulus-identity"]

    def make(self, rng: SeededRNG):
        p, q, r = rng.choice([
            (3, 4, 5), (3, 5, 7), (2, 3, 4), (4, 5, 6),
            (5, 6, 7), (3, 6, 7), (4, 7, 9), (5, 7, 8),
            (2, 5, 6), (6, 7, 9),
        ])
        p, q, r = sp.Integer(p), sp.Integer(q), sp.Integer(r)
        assert abs(p - q) < r < p + q
        ssq = p**2 + q**2 + r**2
        ans = sp.Rational(-ssq, 2)
        options, correct = _distinct_opts(rng, ans, [sp.Rational(ssq, 2), -ssq, ssq])
        return {
            "stem": (
                f"Three vectors $\\vec{{a}}, \\vec{{b}}, \\vec{{c}}$ satisfy $\\vec{{a}} + \\vec{{b}} + \\vec{{c}} = \\vec{{0}}$ "
                f"with $|\\vec{{a}}|={p}$, $|\\vec{{b}}|={q}$, and $|\\vec{{c}}|={r}$. "
                f"The value of $\\vec{{a}}\\cdot\\vec{{b}} + \\vec{{b}}\\cdot\\vec{{c}} + \\vec{{c}}\\cdot\\vec{{a}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": tuple(sorted([int(p), int(q), int(r)])),
            "solution": {
                "conceptSummary": "$|\\vec{a}+\\vec{b}+\\vec{c}|^{2} = |\\vec{a}|^{2}+|\\vec{b}|^{2}+|\\vec{c}|^{2} + 2(\\vec{a}\\cdot\\vec{b}+\\vec{b}\\cdot\\vec{c}+\\vec{c}\\cdot\\vec{a})$.",
                "steps": [
                    {"stepNumber": 1, "title": "Square the zero-sum vector identity",
                     "bodyLatex": (
                         f"From $|\\vec{{a}}+\\vec{{b}}+\\vec{{c}}|^{{2}} = 0$, we get "
                         f"${p}^{{2}} + {q}^{{2}} + {r}^{{2}} + 2S = 0$, where $S = \\vec{{a}}\\cdot\\vec{{b}}+\\vec{{b}}\\cdot\\vec{{c}}+\\vec{{c}}\\cdot\\vec{{a}}$."
                     )},
                    {"stepNumber": 2, "title": "Solve for the pairwise scalar-product sum",
                     "bodyLatex": (
                         f"$2S = -({p**2} + {q**2} + {r**2}) = -{ssq} \\implies S = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: S = -(p^2+q^2+r^2)/2 = {ans}.",
            },
        }


class M05ZeroSumAngleCos(BaseGenerator):
    """Tier 1 — JELET Legacy B.Sc. 2021 Q55; WBJEE 2017 Q61."""
    unit_id = "M05"; subject_id = "MATH"; template = "vec_zero_sum_angle_cos"
    difficulty = "medium"; tags = ["vector-algebra", "dot-product", "angle"]

    def make(self, rng: SeededRNG):
        p, q, r = rng.choice([
            (3, 5, 7), (5, 7, 8), (3, 7, 8), (2, 3, 4),
            (4, 5, 7), (5, 6, 9), (4, 6, 7), (3, 6, 8),
            (5, 8, 7), (6, 7, 10),
        ])
        p, q, r = sp.Integer(p), sp.Integer(q), sp.Integer(r)
        assert abs(p - q) < r < p + q
        ans = sp.Rational(r**2 - p**2 - q**2, 2 * p * q)
        assert ans != 0 and sp.Abs(ans) < 1
        wrong_sign = -ans
        wrong_no2 = sp.Rational(r**2 - p**2 - q**2, p * q)
        wrong_bc = sp.Rational(p**2 - q**2 - r**2, 2 * q * r)
        options, correct = _distinct_opts(rng, ans, [wrong_sign, wrong_no2, wrong_bc])
        return {
            "stem": (
                f"If three vectors $\\vec{{a}}, \\vec{{b}}, \\vec{{c}}$ satisfy $\\vec{{a}} + \\vec{{b}} + \\vec{{c}} = \\vec{{0}}$ "
                f"and $|\\vec{{a}}|={p}$, $|\\vec{{b}}|={q}$, $|\\vec{{c}}|={r}$, "
                f"then $\\cos\\theta$, where $\\theta$ is the angle between $\\vec{{a}}$ and $\\vec{{b}}$, equals"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (tuple(sorted([int(p), int(q)])), int(r)),
            "solution": {
                "conceptSummary": "Rearrange $\\vec{a} + \\vec{b} = -\\vec{c}$ and square: $|\\vec{a}|^{2}+|\\vec{b}|^{2}+2|\\vec{a}||\\vec{b}|\\cos\\theta = |\\vec{c}|^{2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Isolate c and square both sides",
                     "bodyLatex": (
                         f"$|\\vec{{a}}+\\vec{{b}}|^{{2}} = |-\\vec{{c}}|^{{2}} \\implies "
                         f"{p}^{{2}} + {q}^{{2}} + 2\\cdot{p}\\cdot{q}\\cos\\theta = {r}^{{2}}$."
                     )},
                    {"stepNumber": 2, "title": "Solve for cosine of the angle",
                     "bodyLatex": (
                         f"$\\cos\\theta = \\dfrac{{{r**2} - {p**2} - {q**2}}}{{2\\cdot{p}\\cdot{q}}} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: cos(theta) = (r^2 - p^2 - q^2)/(2*p*q) = {ans}.",
            },
        }


class M05LinearCombModulusSq(BaseGenerator):
    """Tier 1 — Official JELET 2025 Q37, WBJEE Solved #075, JEE Main 2021-0150."""
    unit_id = "M05"; subject_id = "MATH"; template = "vec_linear_comb_modulus_sq"
    difficulty = "easy"; tags = ["vector-algebra", "scalar-multiplication", "modulus-identity"]

    def make(self, rng: SeededRNG):
        p = sp.Integer(rng.choice([2, 3, 4, 5]))
        q = sp.Integer(rng.choice([2, 3, 4, 6]))
        m = sp.Integer(rng.choice([2, 3, 4]))
        n = sp.Integer(rng.choice([1, 2, 3]))
        th_deg = sp.Integer(rng.choice([60, 120]))
        theta = th_deg * sp.pi / 180
        dot = sp.simplify(p * q * sp.cos(theta))
        ans = sp.simplify(m**2 * p**2 + n**2 * q**2 - 2 * m * n * dot)
        assert ans.is_integer and ans > 0
        wrong_plus = sp.simplify(m**2 * p**2 + n**2 * q**2 + 2 * m * n * dot)
        wrong_no2 = sp.simplify(m**2 * p**2 + n**2 * q**2 - m * n * dot)
        wrong_orth = sp.simplify(m**2 * p**2 + n**2 * q**2)
        options, correct = _distinct_opts(rng, ans, [wrong_plus, wrong_no2, wrong_orth])
        n_term = "\\vec{b}" if n == 1 else f"{n}\\vec{{b}}"
        return {
            "stem": (
                f"Two vectors $\\vec{{a}}$ and $\\vec{{b}}$ have magnitudes $|\\vec{{a}}|={p}$ and $|\\vec{{b}}|={q}$, "
                f"and the angle between them is $\\theta={th_deg}^{{\\circ}}$. "
                f"With coefficients $m={m}$ and $n={n}$, the value of $|{m}\\vec{{a}} - {n_term}|^{{2}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(m * p), int(n * q), int(th_deg)),
            "solution": {
                "conceptSummary": "$|m\\vec{a} - n\\vec{b}|^{2} = m^{2}|\\vec{a}|^{2} + n^{2}|\\vec{b}|^{2} - 2mn|\\vec{a}||\\vec{b}|\\cos\\theta$.",
                "steps": [
                    {"stepNumber": 1, "title": "Evaluate the scalar product",
                     "bodyLatex": (
                         f"$\\vec{{a}}\\cdot\\vec{{b}} = {p}\\cdot{q}\\cos {th_deg}^{{\\circ}} = {latex_expr(dot)}$."
                     )},
                    {"stepNumber": 2, "title": "Expand the squared norm",
                     "bodyLatex": (
                         f"$|{m}\\vec{{a}} - {n_term}|^{{2}} = {m}^{{2}}\\cdot{p}^{{2}} + {n}^{{2}}\\cdot{q}^{{2}} "
                         f"- 2\\cdot{m}\\cdot{n}\\cdot{_p(dot)} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: |m*a - n*b|^2 = {ans}.",
            },
        }


# --------------------------------------------------------------------------- #
# Block D — 3D Dot Product, Angle, Orthogonality, Work Done & Projection
# --------------------------------------------------------------------------- #
class M05AngleCos3D(BaseGenerator):
    """Tier 1 — WBJEE Solved #244, #299; M05.json SF03; JEE Main 2024-0056."""
    unit_id = "M05"; subject_id = "MATH"; template = "vec_angle_cos_3d"
    difficulty = "easy"; tags = ["vector-algebra", "dot-product", "angle"]

    def make(self, rng: SeededRNG):
        a1, a2, a3 = rng.choice([(2, 3, 6), (2, -3, 6), (3, -6, 2), (-2, 6, 3), (4, 4, 2), (2, -4, 4)])
        b1, b2, b3 = rng.choice([(2, -2, 4), (4, 2, -4), (-4, 4, 2), (6, 2, -3), (-3, 2, 6), (2, 6, -3)])
        a1, a2, a3 = sp.Integer(a1), sp.Integer(a2), sp.Integer(a3)
        b1, b2, b3 = sp.Integer(b1), sp.Integer(b2), sp.Integer(b3)
        dot = a1 * b1 + a2 * b2 + a3 * b3
        assert dot != 0
        ma = sp.simplify(sp.sqrt(a1**2 + a2**2 + a3**2))
        mb = sp.simplify(sp.sqrt(b1**2 + b2**2 + b3**2))
        ans = sp.simplify(dot / (ma * mb))
        assert sp.Abs(ans) < 1
        options, correct = _distinct_opts(rng, ans, [-ans, sp.simplify(dot / (ma**2)), sp.simplify(dot / (ma + mb))])
        return {
            "stem": (
                f"If $\\theta$ is the angle between $\\vec{{a}} = {_ijk(a1, a2, a3)}$ and "
                f"$\\vec{{b}} = {_ijk(b1, b2, b3)}$, then $\\cos\\theta$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (tuple(sorted([(int(a1), int(a2), int(a3)), (int(b1), int(b2), int(b3))])), str(ans)),
            "solution": {
                "conceptSummary": "$\\cos\\theta = \\dfrac{\\vec{a}\\cdot\\vec{b}}{|\\vec{a}||\\vec{b}|}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Compute the dot product and 3D magnitudes",
                     "bodyLatex": (
                         f"$\\vec{{a}}\\cdot\\vec{{b}} = {dot}$, $|\\vec{{a}}| = {latex_expr(ma)}$, "
                         f"and $|\\vec{{b}}| = {latex_expr(mb)}$."
                     )},
                    {"stepNumber": 2, "title": "Divide by the product of magnitudes",
                     "bodyLatex": (
                         f"$\\cos\\theta = \\dfrac{{{dot}}}{{{latex_expr(ma)}\\cdot{latex_expr(mb)}}} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: cos(theta) = {ans}.",
            },
        }


class M05OrthogonalParam(BaseGenerator):
    """Tier 1 — M05.json SF04; JEE Main 2024-0056, 2019-0177."""
    unit_id = "M05"; subject_id = "MATH"; template = "vec_orthogonal_param"
    difficulty = "easy"; tags = ["vector-algebra", "dot-product", "orthogonality"]

    def make(self, rng: SeededRNG):
        a1 = sp.Integer(rng.choice(_NZ_IJK))
        a3 = sp.Integer(rng.choice(_NZ_IJK))
        b1, b2, b3 = [sp.Integer(rng.choice(_NZ_IJK)) for _ in range(3)]
        num = -(a1 * b1 + a3 * b3)
        assert num != 0
        ans = sp.Rational(num, b2)
        wrong_sign = -ans
        wrong_b1 = sp.Rational(num, b1)
        wrong_sum = sp.Rational(a1 * b1 - a3 * b3, b2)
        options, correct = _distinct_opts(rng, ans, [wrong_sign, wrong_b1, wrong_sum])
        a3_str = f"+ {a3}" if a3 > 0 else f"- {abs(int(a3))}"
        return {
            "stem": (
                f"The value of $\\lambda$ for which the vectors "
                f"$\\vec{{a}} = {a1}\\hat{{i}} + \\lambda\\hat{{j}} {a3_str}\\hat{{k}}$ and "
                f"$\\vec{{b}} = {_ijk(b1, b2, b3)}$ are mutually perpendicular is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(a1), int(a3), int(b1), int(b2), int(b3)),
            "solution": {
                "conceptSummary": "Non-zero vectors $\\vec{a}$ and $\\vec{b}$ are perpendicular iff $\\vec{a}\\cdot\\vec{b} = 0$.",
                "steps": [
                    {"stepNumber": 1, "title": "Set the 3D dot product to zero",
                     "bodyLatex": (
                         f"$\\vec{{a}}\\cdot\\vec{{b}} = {_p(a1)}\\cdot{_p(b1)} + \\lambda\\cdot{_p(b2)} + {_p(a3)}\\cdot{_p(b3)} "
                         f"= {a1 * b1 + a3 * b3} + {_p(b2)}\\lambda = 0$."
                     )},
                    {"stepNumber": 2, "title": "Solve for lambda",
                     "bodyLatex": (
                         f"$\\lambda = \\dfrac{{{num}}}{{{b2}}} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: lambda = -(a1*b1 + a3*b3)/b2 = {ans}.",
            },
        }


class M05WorkDoneResultant(BaseGenerator):
    """Tier 1 — Official JELET 2022 Set A Q13 (`q013`), Official JELET 2024 Set A Q35 (`q035`)."""
    unit_id = "M05"; subject_id = "MATH"; template = "vec_work_done_resultant"
    difficulty = "easy"; tags = ["vector-algebra", "dot-product", "work-done"]

    def make(self, rng: SeededRNG):
        f1, f2, f3 = [sp.Integer(rng.choice(_SMALL_IJK)) for _ in range(3)]
        g1, g2, g3 = [sp.Integer(rng.choice(_SMALL_IJK)) for _ in range(3)]
        x1 = sp.Integer(rng.choice([-2, -1, 1, 2, 3]))
        y1 = sp.Integer(rng.choice([-3, -1, 1, 2]))
        z1 = sp.Integer(rng.choice([-2, -1, 1, 3]))
        x2 = sp.Integer(rng.choice([-1, 1, 3, 4, 5]))
        y2 = sp.Integer(rng.choice([-2, 2, 3, 4, 5]))
        z2 = sp.Integer(rng.choice([-3, 2, 4, 5]))
        F = (f1 + g1, f2 + g2, f3 + g3)
        d = (x2 - x1, y2 - y1, z2 - z1)
        assert all(c != 0 for c in F) and all(c != 0 for c in d)
        ans = sp.simplify(F[0] * d[0] + F[1] * d[1] + F[2] * d[2])
        assert ans > 0
        wrong_rev = -ans
        wrong_add = sp.simplify(F[0] * (x2 + x1) + F[1] * (y2 + y1) + F[2] * (z2 + z1))
        wrong_f1 = sp.simplify(f1 * d[0] + f2 * d[1] + f3 * d[2])
        options, correct = _distinct_opts(rng, ans, [wrong_rev, wrong_add, wrong_f1])
        return {
            "stem": (
                f"Constant forces $\\vec{{F}}_1 = {_ijk(f1, f2, f3)}$ and $\\vec{{F}}_2 = {_ijk(g1, g2, g3)}$ "
                f"act together on a particle displaced from $A({x1}, {y1}, {z1})$ to $B({x2}, {y2}, {z2})$. "
                f"The total work done by the resultant force is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (F, d, int(ans)),
            "solution": {
                "conceptSummary": "Total work done $W = (\\vec{F}_1 + \\vec{F}_2)\\cdot(\\vec{r}_B - \\vec{r}_A)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Find the resultant force and displacement vector",
                     "bodyLatex": (
                         f"$\\vec{{F}} = \\vec{{F}}_1 + \\vec{{F}}_2 = ({F[0]}, {F[1]}, {F[2]})$ and "
                         f"$\\vec{{d}} = \\overrightarrow{{AB}} = ({d[0]}, {d[1]}, {d[2]})$."
                     )},
                    {"stepNumber": 2, "title": "Evaluate the scalar product",
                     "bodyLatex": (
                         f"$W = \\vec{{F}}\\cdot\\vec{{d}} = {_p(F[0])}\\cdot{_p(d[0])} + {_p(F[1])}\\cdot{_p(d[1])} "
                         f"+ {_p(F[2])}\\cdot{_p(d[2])} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: W = (F1+F2).(rB-rA) = {ans}.",
            },
        }


class M05Projection3DOnSum(BaseGenerator):
    """Tier 1 — M05.json EX01 & SF05; JEE Main 2026-0004, 2021-0158."""
    unit_id = "M05"; subject_id = "MATH"; template = "vec_projection_3d_on_sum"
    difficulty = "medium"; tags = ["vector-algebra", "projection", "dot-product"]

    def make(self, rng: SeededRNG):
        a1, a2, a3 = [sp.Integer(rng.choice(_SMALL_IJK)) for _ in range(3)]
        b1, b2, b3 = [sp.Integer(rng.choice(_SMALL_IJK)) for _ in range(3)]
        c1, c2, c3 = [sp.Integer(rng.choice(_SMALL_IJK)) for _ in range(3)]
        sx, sy, sz = b1 + c1, b2 + c2, b3 + c3
        assert sx != 0 and sy != 0 and sz != 0
        dot = a1 * sx + a2 * sy + a3 * sz
        assert dot != 0
        smag = sp.simplify(sp.sqrt(sx**2 + sy**2 + sz**2))
        amag = sp.simplify(sp.sqrt(a1**2 + a2**2 + a3**2))
        ans = sp.simplify(dot / smag)
        wrong_div_a = sp.simplify(dot / amag)
        wrong_sq = sp.simplify(dot / (sx**2 + sy**2 + sz**2))
        options, correct = _distinct_opts(rng, ans, [wrong_div_a, wrong_sq, -ans])
        return {
            "stem": (
                f"For $\\vec{{a}} = {_ijk(a1, a2, a3)}$, $\\vec{{b}} = {_ijk(b1, b2, b3)}$, and "
                f"$\\vec{{c}} = {_ijk(c1, c2, c3)}$, the scalar projection of $\\vec{{a}}$ "
                f"onto $\\vec{{b}} + \\vec{{c}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": ((int(a1), int(a2), int(a3)), (int(sx), int(sy), int(sz))),
            "solution": {
                "conceptSummary": "Scalar projection of $\\vec{a}$ on $\\vec{s} = \\vec{b}+\\vec{c}$ is $\\dfrac{\\vec{a}\\cdot\\vec{s}}{|\\vec{s}|}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Add b and c and find its magnitude",
                     "bodyLatex": (
                         f"$\\vec{{s}} = \\vec{{b}} + \\vec{{c}} = ({sx}, {sy}, {sz})$ and "
                         f"$|\\vec{{s}}| = \\sqrt{{{_p(sx)}^{{2}}+{_p(sy)}^{{2}}+{_p(sz)}^{{2}}}} = {latex_expr(smag)}$."
                     )},
                    {"stepNumber": 2, "title": "Divide the dot product by the length of s",
                     "bodyLatex": (
                         f"$\\vec{{a}}\\cdot\\vec{{s}} = {dot}$, so projection $= \\dfrac{{{dot}}}{{{latex_expr(smag)}}} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: a.(b+c)/|b+c| = {ans}.",
            },
        }


# --------------------------------------------------------------------------- #
# Block E — 3D Cross Product, Lagrange's Identity, Vector Area & Moment of Force
# --------------------------------------------------------------------------- #
class M05PerpBothScaled(BaseGenerator):
    """Tier 1 — Official JELET 2025 Set A Q19, JELET 2024 Q12, JELET B.Sc. 2018 Q40."""
    unit_id = "M05"; subject_id = "MATH"; template = "vec_perp_both_scaled"
    difficulty = "medium"; tags = ["vector-algebra", "cross-product", "unit-vector"]

    def make(self, rng: SeededRNG):
        a1, a2, a3 = [sp.Integer(rng.choice(_SMALL_IJK)) for _ in range(3)]
        b1, b2, b3 = [sp.Integer(rng.choice(_SMALL_IJK)) for _ in range(3)]
        nx = a2 * b3 - a3 * b2
        ny = a3 * b1 - a1 * b3
        nz = a1 * b2 - a2 * b1
        assert nx != 0 and ny != 0 and nz != 0
        M = sp.Integer(rng.choice([3, 6, 9, 12, 15]))
        sgn = sp.Integer(1) if nz > 0 else sp.Integer(-1)
        nmag = sp.simplify(sp.sqrt(nx**2 + ny**2 + nz**2))
        vx, vy, vz = sgn * M * nx / nmag, sgn * M * ny / nmag, sgn * M * nz / nmag
        ans = sp.simplify(vx + 2 * vy + 3 * vz)
        assert ans != 0
        wrong_opp = -ans
        wrong_unnorm = sp.simplify(sgn * M * (nx + 2 * ny + 3 * nz))
        wrong_ny = sp.simplify(sgn * M * (nx - 2 * ny + 3 * nz) / nmag)
        options, correct = _distinct_opts(rng, ans, [wrong_opp, wrong_unnorm, wrong_ny])
        return {
            "stem": (
                f"Let $\\vec{{v}}$ be the vector of magnitude $M={M}$ perpendicular to both "
                f"$\\vec{{a}} = {_ijk(a1, a2, a3)}$ and $\\vec{{b}} = {_ijk(b1, b2, b3)}$ "
                f"such that $\\vec{{v}}\\cdot\\hat{{k}} > 0$. Then $\\vec{{v}}\\cdot(\\hat{{i}}+2\\hat{{j}}+3\\hat{{k}})$ equals"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(M), str(ans), int(nx**2 + ny**2 + nz**2)),
            "solution": {
                "conceptSummary": "A vector of magnitude $M$ perpendicular to $\\vec{a}$ and $\\vec{b}$ is $\\pm M\\dfrac{\\vec{a}\\times\\vec{b}}{|\\vec{a}\\times\\vec{b}|}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Compute the cross product and its length",
                     "bodyLatex": (
                         f"$\\vec{{n}} = \\vec{{a}}\\times\\vec{{b}} = ({nx}, {ny}, {nz})$ with "
                         f"$|\\vec{{n}}| = {latex_expr(nmag)}$."
                     )},
                    {"stepNumber": 2, "title": "Choose the orientation with positive z-component",
                     "bodyLatex": (
                         f"Since $\\vec{{v}}\\cdot\\hat{{k}} > 0$, $\\vec{{v}} = {_p(sgn)}\\cdot\\dfrac{{{M}}}{{{latex_expr(nmag)}}}({nx}, {ny}, {nz})$, "
                         f"so $\\vec{{v}}\\cdot(1,2,3) = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: v.(1,2,3) = {ans}.",
            },
        }


class M05LagrangeIdentity(BaseGenerator):
    """Tier 1 — Official JELET 2023 Set A Q12 (`q012`), WBJEE 2025 Q42 & Q43, M05.json SF08."""
    unit_id = "M05"; subject_id = "MATH"; template = "vec_lagrange_identity"
    difficulty = "easy"; tags = ["vector-algebra", "cross-product", "lagrange-identity"]

    def make(self, rng: SeededRNG):
        p, q, d = rng.choice([
            (2, 5, 6), (3, 5, 9), (3, 5, 12), (5, 4, 12),
            (5, 5, 7), (5, 5, 15), (4, 5, 16), (2, 7, 6),
            (3, 4, 6), (4, 7, 12), (3, 7, 9),
        ])
        p, q, d = sp.Integer(p), sp.Integer(q), sp.Integer(d)
        if rng.choice([True, False]):
            d = -d
        ans = sp.simplify(sp.sqrt(p**2 * q**2 - d**2))
        wrong_sq = p**2 * q**2 - d**2
        wrong_plus = sp.simplify(sp.sqrt(p**2 * q**2 + d**2))
        wrong_half = sp.simplify(ans / 2)
        options, correct = _distinct_opts(rng, ans, [wrong_sq, wrong_plus, wrong_half])
        return {
            "stem": (
                f"If two vectors $\\vec{{a}}$ and $\\vec{{b}}$ satisfy $|\\vec{{a}}|={p}$, "
                f"$|\\vec{{b}}|={q}$, and $\\vec{{a}}\\cdot\\vec{{b}}={d}$, "
                f"then $|\\vec{{a}}\\times\\vec{{b}}|$ is equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (tuple(sorted([int(p), int(q)])), int(d)),
            "solution": {
                "conceptSummary": "Lagrange's identity: $|\\vec{a}\\times\\vec{b}|^{2} + (\\vec{a}\\cdot\\vec{b})^{2} = |\\vec{a}|^{2}|\\vec{b}|^{2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply Lagrange's identity",
                     "bodyLatex": (
                         f"$|\\vec{{a}}\\times\\vec{{b}}|^{{2}} = {p}^{{2}}\\cdot{q}^{{2}} - {_p(d)}^{{2}} "
                         f"= {p**2 * q**2} - {d**2} = {p**2 * q**2 - d**2}$."
                     )},
                    {"stepNumber": 2, "title": "Take the non-negative square root",
                     "bodyLatex": (
                         f"$|\\vec{{a}}\\times\\vec{{b}}| = \\sqrt{{{p**2 * q**2 - d**2}}} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: sqrt(p^2*q^2 - d^2) = {ans}.",
            },
        }


class M05TriangleArea3D(BaseGenerator):
    """Tier 1 — Official JELET 2023 Set A Q13 (`q013`), JELET 2022 Q43, JEE Main 2026-0019."""
    unit_id = "M05"; subject_id = "MATH"; template = "vec_triangle_area_3d"
    difficulty = "medium"; tags = ["vector-algebra", "cross-product", "area"]

    def make(self, rng: SeededRNG):
        a1, a2, a3 = [sp.Integer(rng.choice([-2, -1, 1, 2, 3])) for _ in range(3)]
        u1, u2, u3 = [sp.Integer(rng.choice([-3, -2, -1, 1, 2, 3])) for _ in range(3)]
        v1, v2, v3 = [sp.Integer(rng.choice([-3, -2, -1, 1, 2, 3])) for _ in range(3)]
        b1, b2, b3 = a1 + u1, a2 + u2, a3 + u3
        c1, c2, c3 = a1 + v1, a2 + v2, a3 + v3
        nx = u2 * v3 - u3 * v2
        ny = u3 * v1 - u1 * v3
        nz = u1 * v2 - u2 * v1
        assert nx != 0 and ny != 0 and nz != 0
        # Ensure all 9 vertex coordinates have non-zero gradient on |n|^2
        # d(|n|^2)/db1 = 2*(ny*v3... wait: n = u x v; d|n|^2/du = 2*(v x n))
        assert (v2 * nz - v3 * ny) != 0 and (v3 * nx - v1 * nz) != 0 and (v1 * ny - v2 * nx) != 0
        assert (u2 * nz - u3 * ny) != 0 and (u3 * nx - u1 * nz) != 0 and (u1 * ny - u2 * nx) != 0
        assert ((v2 - u2) * nz - (v3 - u3) * ny) != 0
        assert ((v3 - u3) * nx - (v1 - u1) * nz) != 0
        assert ((v1 - u1) * ny - (v2 - u2) * nx) != 0
        nmag = sp.simplify(sp.sqrt(nx**2 + ny**2 + nz**2))
        ans = sp.simplify(nmag / 2)
        options, correct = _distinct_opts(rng, ans, [nmag, sp.simplify(nmag / 4), sp.Rational(nx**2 + ny**2 + nz**2, 2)])
        return {
            "stem": (
                f"The area of $\\triangle ABC$ in space with vertices "
                f"$A({a1}, {a2}, {a3})$, $B({b1}, {b2}, {b3})$, and $C({c1}, {c2}, {c3})$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(nx**2 + ny**2 + nz**2), tuple(sorted([int(a1 + b1 + c1), int(a2 + b2 + c2), int(a3 + b3 + c3)]))),
            "solution": {
                "conceptSummary": "$\\text{Area}(\\triangle ABC) = \\dfrac{1}{2}|\\overrightarrow{AB}\\times\\overrightarrow{AC}|$.",
                "steps": [
                    {"stepNumber": 1, "title": "Form the two adjacent edge vectors from A",
                     "bodyLatex": (
                         f"$\\overrightarrow{{AB}} = ({u1}, {u2}, {u3})$ and $\\overrightarrow{{AC}} = ({v1}, {v2}, {v3})$."
                     )},
                    {"stepNumber": 2, "title": "Take half the magnitude of their cross product",
                     "bodyLatex": (
                         f"$\\overrightarrow{{AB}}\\times\\overrightarrow{{AC}} = ({nx}, {ny}, {nz})$, so "
                         f"$\\text{{Area}} = \\dfrac{{1}}{{2}}\\sqrt{{{_p(nx)}^{{2}}+{_p(ny)}^{{2}}+{_p(nz)}^{{2}}}} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: 1/2 * |(B-A) x (C-A)| = {ans}.",
            },
        }


class M05ParallelogramDiagArea(BaseGenerator):
    """Tier 1 — M05.json CMP03; JEE Main 2024-0054, 2024-0068."""
    unit_id = "M05"; subject_id = "MATH"; template = "vec_parallelogram_diag_area"
    difficulty = "medium"; tags = ["vector-algebra", "cross-product", "area"]

    def make(self, rng: SeededRNG):
        a1, a2, a3 = [sp.Integer(rng.choice(_SMALL_IJK)) for _ in range(3)]
        b1, b2, b3 = [sp.Integer(rng.choice(_SMALL_IJK)) for _ in range(3)]
        nx = a2 * b3 - a3 * b2
        ny = a3 * b1 - a1 * b3
        nz = a1 * b2 - a2 * b1
        assert nx != 0 and ny != 0 and nz != 0
        assert (b2 * nz - b3 * ny) != 0 and (b3 * nx - b1 * nz) != 0 and (b1 * ny - b2 * nx) != 0
        assert (a2 * nz - a3 * ny) != 0 and (a3 * nx - a1 * nz) != 0 and (a1 * ny - a2 * nx) != 0
        nmag = sp.simplify(sp.sqrt(nx**2 + ny**2 + nz**2))
        ans = sp.simplify(nmag / 2)
        options, correct = _distinct_opts(rng, ans, [nmag, sp.simplify(2 * nmag), sp.Rational(nx**2 + ny**2 + nz**2, 2)])
        return {
            "stem": (
                f"The diagonals of a parallelogram are represented by the vectors "
                f"$\\vec{{d}}_1 = {_ijk(a1, a2, a3)}$ and $\\vec{{d}}_2 = {_ijk(b1, b2, b3)}$. "
                f"The area of the parallelogram is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(nx**2 + ny**2 + nz**2), int(abs(a1 * b1 + a2 * b2 + a3 * b3))),
            "solution": {
                "conceptSummary": "For diagonals $\\vec{d}_1, \\vec{d}_2$, parallelogram area $= \\dfrac{1}{2}|\\vec{d}_1\\times\\vec{d}_2|$.",
                "steps": [
                    {"stepNumber": 1, "title": "Evaluate the cross product of the diagonals",
                     "bodyLatex": (
                         f"$\\vec{{d}}_1\\times\\vec{{d}}_2 = ({nx}, {ny}, {nz})$, with magnitude "
                         f"$|\\vec{{d}}_1\\times\\vec{{d}}_2| = {latex_expr(nmag)}$."
                     )},
                    {"stepNumber": 2, "title": "Apply the half-diagonal-cross formula",
                     "bodyLatex": (
                         f"Unlike adjacent sides, diagonal vectors give $\\text{{Area}} = \\dfrac{{1}}{{2}}|\\vec{{d}}_1\\times\\vec{{d}}_2| = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: 1/2 * |d1 x d2| = {ans}.",
            },
        }


class M05MomentOfForceDir(BaseGenerator):
    """Tier 1 — Official JELET 2026 Set A Q35 & Official JELET 2024 Set A Q35."""
    unit_id = "M05"; subject_id = "MATH"; template = "vec_moment_of_force_dir"
    difficulty = "hard"; tags = ["vector-algebra", "cross-product", "moment-of-force"]

    def make(self, rng: SeededRNG):
        u1, u2, u3 = rng.choice([(2, -3, 6), (3, -6, 2), (-2, 6, 3), (4, -4, 2), (2, 4, -4), (-4, 2, 4)])
        u1, u2, u3 = sp.Integer(u1), sp.Integer(u2), sp.Integer(u3)
        umag = sp.simplify(sp.sqrt(u1**2 + u2**2 + u3**2))
        k_scale = sp.Integer(rng.choice([2, 3, 4, 5]))
        Fmag = sp.simplify(k_scale * umag)
        x1, y1, z1 = [sp.Integer(rng.choice([-2, -1, 1, 2, 3, 4])) for _ in range(3)]
        x0, y0, z0 = [sp.Integer(rng.choice([-3, -2, -1, 1, 2, 3])) for _ in range(3)]
        rx, ry, rz = x1 - x0, y1 - y0, z1 - z0
        assert rx != 0 and ry != 0 and rz != 0
        fx, fy, fz = k_scale * u1, k_scale * u2, k_scale * u3
        mx = ry * fz - rz * fy
        my = rz * fx - rx * fz
        mz = rx * fy - ry * fx
        assert mx != 0 and my != 0 and mz != 0
        # Ensure non-zero partial wrt each coordinate of r and u
        assert (fy * mz - fz * my) != 0 and (fz * mx - fx * mz) != 0 and (fx * my - fy * mx) != 0
        ans = sp.simplify(mx + 2 * my + 3 * mz)
        assert ans != 0
        wrong_rev = -ans
        wrong_unnorm = sp.simplify(Fmag * (mx + 2 * my + 3 * mz) / k_scale)
        wrong_r_sum = sp.simplify(((y1 + y0) * fz - (z1 + z0) * fy) + 2 * ((z1 + z0) * fx - (x1 + x0) * fz) + 3 * ((x1 + x0) * fy - (y1 + y0) * fx))
        options, correct = _distinct_opts(rng, ans, [wrong_rev, wrong_unnorm, wrong_r_sum])
        return {
            "stem": (
                f"A force of magnitude $F={Fmag}$ acts in the direction of $\\vec{{u}} = {_ijk(u1, u2, u3)}$ "
                f"and passes through the point $P({x1}, {y1}, {z1})$. "
                f"If $\\vec{{M}}$ is the moment of this force about $A({x0}, {y0}, {z0})$, "
                f"then $\\vec{{M}}\\cdot(\\hat{{i}}+2\\hat{{j}}+3\\hat{{k}})$ equals"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(Fmag), (int(mx), int(my), int(mz))),
            "solution": {
                "conceptSummary": "$\\vec{F} = F\\dfrac{\\vec{u}}{|\\vec{u}|}$ and moment about $A$ is $\\vec{M} = (\\vec{r}_P - \\vec{r}_A)\\times\\vec{F}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Construct the force vector and position arm",
                     "bodyLatex": (
                         f"$|\\vec{{u}}| = {latex_expr(umag)}$, so $\\vec{{F}} = \\dfrac{{{Fmag}}}{{{latex_expr(umag)}}}({u1},{u2},{u3}) "
                         f"= ({fx}, {fy}, {fz})$, and $\\vec{{r}} = \\overrightarrow{{AP}} = ({rx}, {ry}, {rz})$."
                     )},
                    {"stepNumber": 2, "title": "Evaluate the moment cross product",
                     "bodyLatex": (
                         f"$\\vec{{M}} = \\vec{{r}}\\times\\vec{{F}} = ({mx}, {my}, {mz})$, giving "
                         f"$\\vec{{M}}\\cdot(1,2,3) = {mx} + 2\\cdot{_p(my)} + 3\\cdot{_p(mz)} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: M = (rP - rA) x (F*u/|u|) = ({mx},{my},{mz}), M.(1,2,3) = {ans}.",
            },
        }


# --------------------------------------------------------------------------- #
# Block F — Scalar & Vector Triple Products & Geometrical Interpretation
# --------------------------------------------------------------------------- #
class M05ParallelepipedVolume(BaseGenerator):
    """Tier 1 — Official JELET 2022 Set A Q12 (`q012`); M05.json SF09."""
    unit_id = "M05"; subject_id = "MATH"; template = "vec_parallelepiped_volume"
    difficulty = "medium"; tags = ["vector-algebra", "scalar-triple-product", "volume"]

    def make(self, rng: SeededRNG):
        a1, a2, a3 = [sp.Integer(rng.choice(_SMALL_IJK)) for _ in range(3)]
        b1, b2, b3 = [sp.Integer(rng.choice(_SMALL_IJK)) for _ in range(3)]
        c1, c2, c3 = [sp.Integer(rng.choice(_SMALL_IJK)) for _ in range(3)]
        M = sp.Matrix([[a1, a2, a3], [b1, b2, b3], [c1, c2, c3]])
        det = M.det()
        assert det != 0
        # Ensure all 9 cofactors are non-zero so every component strictly affects |det|
        for i in range(3):
            for j in range(3):
                assert M.cofactor(i, j) != 0
        ans = sp.Abs(det)
        options, correct = _distinct_opts(rng, ans, [-ans, sp.Rational(ans, 6), sp.Rational(ans, 2), 2 * ans])
        return {
            "stem": (
                f"The volume of the parallelepiped whose coterminous edges are "
                f"$\\vec{{a}} = {_ijk(a1, a2, a3)}$, $\\vec{{b}} = {_ijk(b1, b2, b3)}$, and "
                f"$\\vec{{c}} = {_ijk(c1, c2, c3)}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(ans), tuple(sorted([int(a1**2 + a2**2 + a3**2), int(b1**2 + b2**2 + b3**2), int(c1**2 + c2**2 + c3**2)]))),
            "solution": {
                "conceptSummary": "Parallelepiped volume $= |[\\vec{a}\\;\\vec{b}\\;\\vec{c}]| = |\\vec{a}\\cdot(\\vec{b}\\times\\vec{c})|$.",
                "steps": [
                    {"stepNumber": 1, "title": "Evaluate the scalar triple product determinant",
                     "bodyLatex": (
                         f"$[\\vec{{a}}\\;\\vec{{b}}\\;\\vec{{c}}] = "
                         f"\\begin{{vmatrix}} {a1} & {a2} & {a3} \\\\ {b1} & {b2} & {b3} \\\\ {c1} & {c2} & {c3} \\end{{vmatrix}} = {det}$."
                     )},
                    {"stepNumber": 2, "title": "Take the absolute value for geometric volume",
                     "bodyLatex": f"$\\text{{Volume}} = |{det}| = {latex_expr(ans)}$.",
                    },
                ],
                "verification_note": f"sympy: |det([a,b,c])| = {ans}.",
            },
        }


class M05TetrahedronFourthVertex(BaseGenerator):
    """Tier 1 — Official JELET 2026 Set A Q17; JELET Legacy B.Sc. 2017 Q24."""
    unit_id = "M05"; subject_id = "MATH"; template = "vec_tetrahedron_fourth_vertex"
    difficulty = "hard"; tags = ["vector-algebra", "scalar-triple-product", "tetrahedron"]

    def make(self, rng: SeededRNG):
        a1, a2, a3 = [sp.Integer(rng.choice([-2, -1, 1, 2, 3])) for _ in range(3)]
        u1, u2, u3 = [sp.Integer(rng.choice([-3, -2, -1, 1, 2, 3])) for _ in range(3)]
        v1, v2, v3 = [sp.Integer(rng.choice([-3, -2, -1, 1, 2, 3])) for _ in range(3)]
        b1, b2, b3 = a1 + u1, a2 + u2, a3 + u3
        c1, c2, c3 = a1 + v1, a2 + v2, a3 + v3
        nx = u2 * v3 - u3 * v2
        ny = u3 * v1 - u1 * v3
        nz = u1 * v2 - u2 * v1
        assert nx != 0 and ny != 0 and nz != 0
        x0 = sp.Integer(rng.choice([-2, -1, 1, 2, 4]))
        y0 = sp.Integer(rng.choice([-3, -1, 1, 2, 3]))
        assert x0 != a1 and y0 != a2
        V = sp.Integer(rng.choice([2, 3, 4, 5, 6]))
        # (D - A) . (AB x AC) = 6*V => nx*(x0-a1) + ny*(y0-a2) + nz*(z - a3) = 6*V
        rhs = 6 * V - nx * (x0 - a1) - ny * (y0 - a2)
        assert rhs != 0
        ans = sp.simplify(a3 + sp.Rational(rhs, nz))
        # Ensure non-zero sensitivity wrt all 12 coordinates/volume
        sa1, sa2, sa3, sb1, sb2, sb3, sc1, sc2, sc3, sx0, sy0, sV = sp.symbols(
            "sa1 sa2 sa3 sb1 sb2 sb3 sc1 sc2 sc3 sx0 sy0 sV"
        )
        snx = (sb2 - sa2) * (sc3 - sa3) - (sb3 - sa3) * (sc2 - sa2)
        sny = (sb3 - sa3) * (sc1 - sa1) - (sb1 - sa1) * (sc3 - sa3)
        snz = (sb1 - sa1) * (sc2 - sa2) - (sb2 - sa2) * (sc1 - sa1)
        sz_expr = sa3 + (6 * sV - snx * (sx0 - sa1) - sny * (sy0 - sa2)) / snz
        subs_map = {
            sa1: a1, sa2: a2, sa3: a3, sb1: b1, sb2: b2, sb3: b3,
            sc1: c1, sc2: c2, sc3: c3, sx0: x0, sy0: y0, sV: V,
        }
        for sym in subs_map:
            assert sp.simplify(sp.diff(sz_expr, sym).subs(subs_map)) != 0
        wrong_no6 = sp.simplify(a3 + sp.Rational(V - nx * (x0 - a1) - ny * (y0 - a2), nz))
        wrong_negV = sp.simplify(a3 + sp.Rational(-6 * V - nx * (x0 - a1) - ny * (y0 - a2), nz))
        wrong_3V = sp.simplify(a3 + sp.Rational(3 * V - nx * (x0 - a1) - ny * (y0 - a2), nz))
        options, correct = _distinct_opts(rng, ans, [wrong_no6, wrong_negV, wrong_3V])
        return {
            "stem": (
                f"Three vertices of a tetrahedron $ABCD$ of volume $V={V}$ are "
                f"$A({a1}, {a2}, {a3})$, $B({b1}, {b2}, {b3})$, and $C({c1}, {c2}, {c3})$. "
                f"If the fourth vertex $D({x0}, {y0}, z)$ satisfies "
                f"$[\\overrightarrow{{AB}}\\;\\overrightarrow{{AC}}\\;\\overrightarrow{{AD}}] > 0$, then $z$ equals"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(V), (int(nx), int(ny), int(nz)), str(ans)),
            "solution": {
                "conceptSummary": "Tetrahedron volume $V = \\dfrac{1}{6}|[\\overrightarrow{AB}\\;\\overrightarrow{AC}\\;\\overrightarrow{AD}]|$.",
                "steps": [
                    {"stepNumber": 1, "title": "Compute the normal vector to face ABC",
                     "bodyLatex": (
                         f"$\\overrightarrow{{AB}} = ({u1},{u2},{u3})$ and $\\overrightarrow{{AC}} = ({v1},{v2},{v3})$, so "
                         f"$\\vec{{n}} = \\overrightarrow{{AB}}\\times\\overrightarrow{{AC}} = ({nx}, {ny}, {nz})$."
                     )},
                    {"stepNumber": 2, "title": "Equate the positive scalar triple product to 6V",
                     "bodyLatex": (
                         f"$\\overrightarrow{{AD}}\\cdot\\vec{{n}} = {_p(nx)}({x0}-{_p(a1)}) + {_p(ny)}({y0}-{_p(a2)}) "
                         f"+ {_p(nz)}(z - {_p(a3)}) = 6\\cdot{V} = {6 * V}$, whence $z = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: z = {ans} gives [AB, AC, AD]/6 = {V}.",
            },
        }


class M05CoplanarParam(BaseGenerator):
    """Tier 1 — Official JELET 2025 Set A Q11 (`q011`), WBJEE 2019 Q63, JEE 2023-0099."""
    unit_id = "M05"; subject_id = "MATH"; template = "vec_coplanar_param"
    difficulty = "medium"; tags = ["vector-algebra", "coplanarity", "scalar-triple-product"]

    def make(self, rng: SeededRNG):
        a1, a2, a3 = [sp.Integer(rng.choice(_SMALL_IJK)) for _ in range(3)]
        b1, b2, b3 = [sp.Integer(rng.choice(_SMALL_IJK)) for _ in range(3)]
        c2, c3 = [sp.Integer(rng.choice(_SMALL_IJK)) for _ in range(2)]
        nx = a2 * b3 - a3 * b2
        ny = a3 * b1 - a1 * b3
        nz = a1 * b2 - a2 * b1
        assert nx != 0 and ny != 0 and nz != 0
        num = -(c2 * ny + c3 * nz)
        assert num != 0
        ans = sp.Rational(num, nx)
        options, correct = _distinct_opts(rng, ans, [-ans, sp.Rational(c2 * ny - c3 * nz, nx), sp.Rational(num, ny)])
        c2_str = f"+ {c2}" if c2 > 0 else f"- {abs(int(c2))}"
        c3_str = f"+ {c3}" if c3 > 0 else f"- {abs(int(c3))}"
        return {
            "stem": (
                f"The value of $\\lambda$ for which the three vectors "
                f"$\\vec{{a}} = {_ijk(a1, a2, a3)}$, $\\vec{{b}} = {_ijk(b1, b2, b3)}$, and "
                f"$\\vec{{c}} = \\lambda\\hat{{i}} {c2_str}\\hat{{j}} {c3_str}\\hat{{k}}$ are coplanar is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": ((int(nx), int(ny), int(nz)), int(c2), int(c3)),
            "solution": {
                "conceptSummary": "Three vectors are coplanar iff their scalar triple product $[\\vec{a}\\;\\vec{b}\\;\\vec{c}] = 0$.",
                "steps": [
                    {"stepNumber": 1, "title": "Compute a cross b",
                     "bodyLatex": (
                         f"$\\vec{{a}}\\times\\vec{{b}} = ({nx}, {ny}, {nz})$."
                     )},
                    {"stepNumber": 2, "title": "Set the dot product with c to zero",
                     "bodyLatex": (
                         f"$(\\vec{{a}}\\times\\vec{{b}})\\cdot\\vec{{c}} = {_p(nx)}\\lambda + {_p(ny)}\\cdot{_p(c2)} "
                         f"+ {_p(nz)}\\cdot{_p(c3)} = 0 \\implies \\lambda = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: lambda = -(c2*ny + c3*nz)/nx = {ans}.",
            },
        }


class M05STPLinearCycle(BaseGenerator):
    """Tier 1 — JELET Legacy B.Sc. 2019 Q57; M05.json SF13 & MCQ07; WBJEE 2026 Q2."""
    unit_id = "M05"; subject_id = "MATH"; template = "vec_stp_linear_cycle"
    difficulty = "medium"; tags = ["vector-algebra", "scalar-triple-product", "identities"]

    def make(self, rng: SeededRNG):
        p, q, r, s, t, u = [sp.Integer(rng.choice([-3, -2, 2, 3, 4])) for _ in range(6)]
        K = sp.Integer(rng.choice([-6, -5, -4, 3, 4, 5, 6, 7]))
        det_coeff = p * r * t + q * s * u
        assert det_coeff != 0 and p * r * t != q * s * u
        ans = det_coeff * K
        wrong_diff = (p * r * t - q * s * u) * K
        wrong_sum = (p + q + r + s + t + u) * K
        wrong_k = det_coeff
        options, correct = _distinct_opts(rng, ans, [wrong_diff, wrong_sum, wrong_k, -ans])

        def _lin2(c1, v1, c2, v2):
            s2 = f"+ {c2}{v2}" if c2 > 0 else f"- {abs(int(c2))}{v2}"
            return f"{c1}{v1} {s2}"

        e1 = _lin2(p, "\\vec{a}", q, "\\vec{b}")
        e2 = _lin2(r, "\\vec{b}", s, "\\vec{c}")
        e3 = _lin2(t, "\\vec{c}", u, "\\vec{a}")
        return {
            "stem": (
                f"If $[\\vec{{a}}\\;\\vec{{b}}\\;\\vec{{c}}] = {K}$, then the scalar triple product "
                f"$[{e1},\\; {e2},\\; {e3}]$ equals"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(K), int(det_coeff), int(p * r * t), int(q * s * u)),
            "solution": {
                "conceptSummary": "$[p\\vec{a}+q\\vec{b},\\; r\\vec{b}+s\\vec{c},\\; t\\vec{c}+u\\vec{a}] = (prt + qsu)[\\vec{a}\\;\\vec{b}\\;\\vec{c}]$.",
                "steps": [
                    {"stepNumber": 1, "title": "Evaluate the 3x3 transition determinant",
                     "bodyLatex": (
                         f"$\\begin{{vmatrix}} {p} & {q} & 0 \\\\ 0 & {r} & {s} \\\\ {u} & 0 & {t} \\end{{vmatrix}} "
                         f"= {_p(p)}\\cdot{_p(r)}\\cdot{_p(t)} + {_p(q)}\\cdot{_p(s)}\\cdot{_p(u)} = {det_coeff}$."
                     )},
                    {"stepNumber": 2, "title": "Multiply by the base scalar triple product",
                     "bodyLatex": (
                         f"Value $= {_p(det_coeff)}\\cdot{_p(K)} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: (p*r*t + q*s*u)*K = {ans}.",
            },
        }


class M05VTPBacCabDot(BaseGenerator):
    """Tier 1 — Official JELET 2023 Set A Q35 (`q035`), M05.json SF12, JEE Main 2025-0027."""
    unit_id = "M05"; subject_id = "MATH"; template = "vec_vtp_baccab_dot"
    difficulty = "hard"; tags = ["vector-algebra", "vector-triple-product", "bac-cab"]

    def make(self, rng: SeededRNG):
        a1, a2, a3 = [sp.Integer(rng.choice(_SMALL_IJK)) for _ in range(3)]
        b1, b2, b3 = [sp.Integer(rng.choice(_SMALL_IJK)) for _ in range(3)]
        c1, c2, c3 = [sp.Integer(rng.choice(_SMALL_IJK)) for _ in range(3)]
        ac = a1 * c1 + a2 * c2 + a3 * c3
        ab = a1 * b1 + a2 * b2 + a3 * b3
        bu = b1 + 2 * b2 + 3 * b3
        cu = c1 + 2 * c2 + 3 * c3
        assert ac != 0 and ab != 0 and bu != 0 and cu != 0
        wx = ac * b1 - ab * c1
        wy = ac * b2 - ab * c2
        wz = ac * b3 - ab * c3
        assert (wx, wy, wz) != (0, 0, 0)
        # Ensure non-zero partial derivatives wrt all 9 components
        # f = ac*bu - ab*cu; df/da_i = c_i*bu - b_i*cu; df/db_i = ac*u_i - a_i*cu; df/dc_i = a_i*bu - ab*u_i ( wait: df/db_i = ac*u_i - a_i*cu )
        u_vec = (sp.Integer(1), sp.Integer(2), sp.Integer(3))
        for i, (ai, bi, ci, ui) in enumerate(zip((a1, a2, a3), (b1, b2, b3), (c1, c2, c3), u_vec)):
            assert ci * bu - bi * cu != 0
            assert ac * ui - ai * cu != 0
            assert ai * bu - ab * ui != 0
        ans = sp.simplify(wx + 2 * wy + 3 * wz)
        assert ans != 0
        # Classic non-associativity trap: (a x b) x c = (a.c)b - (b.c)a
        bc = b1 * c1 + b2 * c2 + b3 * c3
        au = a1 + 2 * a2 + 3 * a3
        wrong_assoc = sp.simplify(ac * bu - bc * au)
        wrong_sign = sp.simplify(ab * cu - ac * bu)
        wrong_plus = sp.simplify(ac * bu + ab * cu)
        options, correct = _distinct_opts(rng, ans, [wrong_assoc, wrong_sign, wrong_plus])
        return {
            "stem": (
                f"For $\\vec{{a}} = {_ijk(a1, a2, a3)}$, $\\vec{{b}} = {_ijk(b1, b2, b3)}$, and "
                f"$\\vec{{c}} = {_ijk(c1, c2, c3)}$, let $\\vec{{w}} = \\vec{{a}}\\times(\\vec{{b}}\\times\\vec{{c}})$. "
                f"The value of $\\vec{{w}}\\cdot(\\hat{{i}}+2\\hat{{j}}+3\\hat{{k}})$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": (int(ac), int(ab), int(ans)),
            "solution": {
                "conceptSummary": "BAC-CAB rule: $\\vec{a}\\times(\\vec{b}\\times\\vec{c}) = (\\vec{a}\\cdot\\vec{c})\\vec{b} - (\\vec{a}\\cdot\\vec{b})\\vec{c}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Expand by the BAC-CAB rule",
                     "bodyLatex": (
                         f"$\\vec{{a}}\\cdot\\vec{{c}} = {ac}$ and $\\vec{{a}}\\cdot\\vec{{b}} = {ab}$, so "
                         f"$\\vec{{w}} = {_p(ac)}\\vec{{b}} - {_p(ab)}\\vec{{c}} = ({wx}, {wy}, {wz})$."
                     )},
                    {"stepNumber": 2, "title": "Take the scalar product with the probe vector",
                     "bodyLatex": (
                         f"$\\vec{{w}}\\cdot(1,2,3) = {wx} + 2\\cdot{_p(wy)} + 3\\cdot{_p(wz)} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: (a x (b x c)).(1,2,3) = {ans}.",
            },
        }


# --------------------------------------------------------------------------- #
# Block G — Linear Combination, Dependence & Independence of 3 Vectors
# --------------------------------------------------------------------------- #
class M05LinearComb3DCoeffs(BaseGenerator):
    """Tier 1 — Official JELET 2022 Set A Q35 (`q035`); Math-E linear combination of 3 vectors."""
    unit_id = "M05"; subject_id = "MATH"; template = "vec_linear_comb_3d_coeffs"
    difficulty = "hard"; tags = ["vector-algebra", "linear-combination", "linear-independence"]

    def make(self, rng: SeededRNG):
        a1, a2, a3 = [sp.Integer(rng.choice([-3, -2, 2, 3])) for _ in range(3)]
        b1, b2, b3 = [sp.Integer(rng.choice([-3, -2, 2, 3])) for _ in range(3)]
        c1, c2, c3 = [sp.Integer(rng.choice([-3, -2, 2, 3])) for _ in range(3)]
        # Columns are a, b, c: A * [x, y, z]^T = v
        A = sp.Matrix([[a1, b1, c1], [a2, b2, c2], [a3, b3, c3]])
        detA = A.det()
        assert detA != 0
        x = sp.Integer(rng.choice([-2, -1, 1, 2]))
        y = sp.Integer(rng.choice([-2, -1, 1, 2]))
        z = sp.Integer(rng.choice([-2, -1, 1, 2]))
        v = A * sp.Matrix([x, y, z])
        v1, v2, v3 = v[0], v[1], v[2]
        assert abs(int(v1)) >= 2 and abs(int(v2)) >= 2 and abs(int(v3)) >= 2
        # Sensitivity check: f = w^T A^{-1} v where w = [1, 2, 3]^T
        # df/dv = (A^{-T} w) must have all 3 entries non-zero; df/dA_{ij} = -(A^{-T} w)_i * x_j non-zero since x,y,z != 0!
        w_dual = A.T.inv() * sp.Matrix([1, 2, 3])
        assert all(w_dual[i] != 0 for i in range(3))
        ans = sp.simplify(x + 2 * y + 3 * z)
        assert ans != 0
        wrong_sum = sp.simplify(x + y + z)
        wrong_sign = -ans
        wrong_swap = sp.simplify(3 * x + 2 * y + z)
        options, correct = _distinct_opts(rng, ans, [wrong_sum, wrong_sign, wrong_swap])
        return {
            "stem": (
                f"Let $\\vec{{a}} = {_ijk(a1, a2, a3)}$, $\\vec{{b}} = {_ijk(b1, b2, b3)}$, and "
                f"$\\vec{{c}} = {_ijk(c1, c2, c3)}$ be three linearly independent vectors. "
                f"If $\\vec{{v}} = {_ijk(v1, v2, v3)} = x\\vec{{a}} + y\\vec{{b}} + z\\vec{{c}}$, "
                f"then $x + 2y + 3z$ equals"
            ),
            "options": options,
            "correct_letters": correct,
            "dedup_key": ((int(x), int(y), int(z)), int(detA)),
            "solution": {
                "conceptSummary": "Since $[\\vec{a}\\;\\vec{b}\\;\\vec{c}] \\neq 0$, every vector $\\vec{v}\\in\\mathbb{R}^{3}$ has a unique representation $\\vec{v}=x\\vec{a}+y\\vec{b}+z\\vec{c}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Set up the 3x3 linear system of components",
                     "bodyLatex": (
                         f"Equating $\\hat{{i}}, \\hat{{j}}, \\hat{{k}}$ coefficients gives "
                         f"$\\begin{{pmatrix}} {a1} & {b1} & {c1} \\\\ {a2} & {b2} & {c2} \\\\ {a3} & {b3} & {c3} \\end{{pmatrix}}"
                         f"\\begin{{pmatrix}} x \\\\ y \\\\ z \\end{{pmatrix}} = \\begin{{pmatrix}} {v1} \\\\ {v2} \\\\ {v3} \\end{{pmatrix}}$ "
                         f"with $\\det = {detA} \\neq 0$."
                     )},
                    {"stepNumber": 2, "title": "Solve for the scalar weights and evaluate",
                     "bodyLatex": (
                         f"Solving yields $(x, y, z) = ({x}, {y}, {z})$, so "
                         f"$x + 2y + 3z = {x} + 2\\cdot{_p(y)} + 3\\cdot{_p(z)} = {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: A*[x,y,z] = v with (x,y,z)=({x},{y},{z}), x+2y+3z={ans}.",
            },
        }
