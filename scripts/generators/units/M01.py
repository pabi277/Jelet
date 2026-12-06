"""M01 · Matrices up to Order 3 — SymPy-verified procedural generators.

Phase 15 templates (frozen, 10 questions each): 2x2 determinant, a product entry, an
inverse element, and an adjugate element. Phase 20 appends 33 templates (4 questions
each): 25 PYQ-backed types (JEE 2019-2026, JELET, WBJEE) and 8 canonical gap-fill
types — see docs/phases/phase-20/record.md for the tier-tagged inventory.
All values are rendered through sympy; parameters are listed in the stem in a
canonical ``$a=3$`` form (entry positions as ``the $(r,c)$ element``) so verify_bank
can re-derive them. Matrix rows are separated by a single LaTeX ``\\``.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


def _mat2(a, b, c, d):
    return sp.Matrix([[a, b], [c, d]])


class M01Determinant(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_determinant"
    difficulty = "easy"; tags = ["matrices", "determinant"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4, 5]))
        b = sp.Integer(rng.choice([1, 2, 3]))
        c = sp.Integer(rng.choice([1, 2, 4]))
        d = sp.Integer(rng.choice([2, 3, 5]))
        det = sp.simplify(a * d - b * c)
        # distractors: sign error, swapped product, sum
        values = [det, -det, b * c - a * d if (b * c - a * d) != det else det + 1, a * d + b * c]
        values = [sp.simplify(v) for v in values]
        # ensure distinct
        if len({sp.simplify(v) for v in values}) < 4:
            values = [det, -det, det + 2, det - 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For the matrix $\\begin{{pmatrix}} {a} & {b} \\\\ {c} & {d} "
                f"\\end{{pmatrix}}$ with $a={a}$, $b={b}$, $c={c}$, $d={d}$, the determinant is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For a 2×2 matrix, $\\det = ad - bc$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the 2×2 determinant rule",
                     "bodyLatex": f"$\\det = a d - b c = {a}\\cdot{d} - {b}\\cdot{c} = {latex_expr(det)}$."},
                ],
                "verification_note": f"sympy: det = a*d - b*c = {det}.",
            },
        }


class M01ProductEntry(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_product_entry"
    difficulty = "medium"; tags = ["matrices", "multiplication"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        b = sp.Integer(rng.choice([1, 2]))
        c = sp.Integer(rng.choice([1, 2, 3]))
        d = sp.Integer(rng.choice([1, 2]))
        e = sp.Integer(rng.choice([1, 2]))
        f = sp.Integer(rng.choice([1, 2, 3]))
        g = sp.Integer(rng.choice([1, 2]))
        h = sp.Integer(rng.choice([1, 2, 3]))
        P = _mat2(a, b, c, d) * _mat2(e, f, g, h)
        # pick the (1,1) entry deterministically from the seed via rng
        entry = P[0, 0]
        wrong1 = sp.simplify(a * e + b * g + 1)
        wrong2 = sp.simplify(a * e + c * g)
        wrong3 = sp.simplify(a * f + b * h)
        values = [entry, wrong1, wrong2, wrong3]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [entry, entry + 1, entry - 1, entry + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $A=\\begin{{pmatrix}} {a} & {b} \\\\ {c} & {d} \\end{{pmatrix}}$ and "
                f"$B=\\begin{{pmatrix}} {e} & {f} \\\\ {g} & {h} \\end{{pmatrix}}$ with "
                f"$a={a}$, $b={b}$, $c={c}$, $d={d}$, $e={e}$, $f={f}$, $g={g}$, $h={h}$, "
                f"the $(1,1)$ entry of $AB$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "The $(1,1)$ entry of $AB$ is the dot product of row 1 of $A$ with column 1 of $B$.",
                "steps": [
                    {"stepNumber": 1, "title": "Row 1 · Column 1",
                     "bodyLatex": f"$(AB)_{{11}} = a e + b g = {a}\\cdot{e} + {b}\\cdot{g} = {latex_expr(entry)}$."},
                ],
                "verification_note": f"sympy: (AB)11 = a*e + b*g = {entry}.",
            },
        }


class M01InverseElement(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_inverse_element"
    difficulty = "medium"; tags = ["matrices", "inverse"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        b = sp.Integer(rng.choice([1, 2]))
        c = sp.Integer(rng.choice([1, 2]))
        d = sp.Integer(rng.choice([3, 4, 5]))
        det = sp.simplify(a * d - b * c)
        if det == 0:
            raise AssertionError("inverse: singular matrix")
        inv = _mat2(a, b, c, d).inv()
        entry = sp.simplify(inv[0, 0])
        wrong1 = sp.simplify(d / det)
        wrong2 = sp.simplify(-b / det)
        wrong3 = sp.simplify(1 / det)
        values = [entry, wrong1, wrong2, wrong3]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [entry, entry + sp.Rational(1, 2), entry - sp.Rational(1, 2), entry + 1]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For $A=\\begin{{pmatrix}} {a} & {b} \\\\ {c} & {d} \\end{{pmatrix}}$ with "
                f"$a={a}$, $b={b}$, $c={c}$, $d={d}$, the $(1,1)$ element of $A^{{-1}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For a 2×2 matrix, $A^{-1}=\\tfrac{1}{\\det}\\begin{pmatrix}d&-b\\\\-c&a\\end{pmatrix}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Determinant",
                     "bodyLatex": f"$\\det A = a d - b c = {latex_expr(det)}$."},
                    {"stepNumber": 2, "title": "Top-left of inverse",
                     "bodyLatex": "$(A^{-1})_{11} = \\frac{" + str(d) + "}{\\det A} = \\frac{" + str(d) + "}{" + latex_expr(det) + "} = " + latex_expr(entry) + "$"},
                ],
                "verification_note": f"sympy: (A^-1)11 = d/det = {entry}.",
            },
        }


class M01AdjugateElement(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_adjugate_element"
    difficulty = "medium"; tags = ["matrices", "adjugate"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        b = sp.Integer(rng.choice([1, 2, 3]))
        c = sp.Integer(rng.choice([1, 2]))
        d = sp.Integer(rng.choice([3, 4, 5]))
        adj = _mat2(a, b, c, d).adjugate()
        entry = sp.simplify(adj[0, 1])
        wrong1 = sp.simplify(b)
        wrong2 = sp.simplify(-c)
        wrong3 = sp.simplify(a)
        values = [entry, wrong1, wrong2, wrong3]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [entry, entry + 1, entry - 1, entry + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For $A=\\begin{{pmatrix}} {a} & {b} \\\\ {c} & {d} \\end{{pmatrix}}$ with "
                f"$a={a}$, $b={b}$, $c={c}$, $d={d}$, the $(1,2)$ element of the adjugate of $A$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "The adjugate of a 2×2 matrix swaps the diagonal and negates the off-diagonal: $\\operatorname{adj}(A)=\\begin{pmatrix}d&-b\\\\-c&a\\end{pmatrix}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Adjugate form",
                     "bodyLatex": f"$\\operatorname{{adj}}(A) = \\begin{{pmatrix}} {d} & -{b} \\\\ -{c} & {a} \\end{{pmatrix}}$, so the $(1,2)$ element is ${latex_expr(entry)}$."},
                ],
                "verification_note": f"sympy: adj(A)[1,2] = {entry}.",
            },
        }


# --------------------------------------------------------------------------- #
# Phase 20 — tier 1: PYQ-backed types
# --------------------------------------------------------------------------- #
def _mat3(a, b, c, d, e, f, g, h, i):
    return sp.Matrix([[a, b, c], [d, e, f], [g, h, i]])


def _pm(M):
    """Render a sympy Matrix as a single-backslash-row ``pmatrix`` (no \\left[ \\right])."""
    rows = [" & ".join(latex_expr(M[i, j]) for j in range(M.cols)) for i in range(M.rows)]
    return "\\begin{pmatrix} " + " \\\\ ".join(rows) + " \\end{pmatrix}"


def _p(v):
    """LaTeX for a value, wrapped in parentheses when negative (e.g. ``4^3 \\cdot (-2)``)."""
    s = latex_expr(v)
    return f"\\left({s}\\right)" if sp.sympify(v).is_negative else s


def _row1_minors(M):
    """The three row-1 minors of a 3x3 matrix: (ei-fh, di-fg, dh-eg)."""
    return tuple(sp.simplify(M.minor_submatrix(0, j).det()) for j in range(3))


def _dot(A, B, r, c):
    """Worked (r, c) entry of AB as a row-by-column dot product (1-based r, c)."""
    terms = " + ".join(f"{_p(A[r - 1, k])} \\cdot {_p(B[k, c - 1])}" for k in range(A.cols))
    return f"{terms} = {latex_expr(sp.simplify((A * B)[r - 1, c - 1]))}"


def _cofactor_tex(M, i, j):
    """Worked cofactor C_ij = (-1)^(i+j) * minor_ij of a 3x3 matrix (1-based i, j)."""
    sub = M.minor_submatrix(i - 1, j - 1)
    minor = sp.simplify(sub.det())
    cof = sp.simplify((-1) ** (i + j) * minor)
    return (f"C_{{{i}{j}}} = (-1)^{{{i}+{j}}}\\left({_p(sub[0, 0])} \\cdot {_p(sub[1, 1])} - "
            f"{_p(sub[0, 1])} \\cdot {_p(sub[1, 0])}\\right) = {latex_expr(cof)}")


def _expand3(M):
    """Worked row-1 cofactor expansion of a 3x3 determinant, as LaTeX (no $ delimiters)."""
    (a, b, c), (d, e, f), (g, h, i) = [[M[r, k] for k in range(3)] for r in range(3)]
    m1, m2, m3 = _row1_minors(M)
    return (f"{_p(a)}({_p(e)} \\cdot {_p(i)} - {_p(f)} \\cdot {_p(h)}) "
            f"- {_p(b)}({_p(d)} \\cdot {_p(i)} - {_p(f)} \\cdot {_p(g)}) "
            f"+ {_p(c)}({_p(d)} \\cdot {_p(h)} - {_p(e)} \\cdot {_p(g)}) "
            f"= {_p(a)} \\cdot {_p(m1)} - {_p(b)} \\cdot {_p(m2)} + {_p(c)} \\cdot {_p(m3)} "
            f"= {latex_expr(sp.simplify(M.det()))}")


class M01AdjugateDet(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_adj_det_property"
    difficulty = "medium"; tags = ["matrices", "adjugate", "determinant-property"]

    def make(self, rng: SeededRNG):
        d = sp.Integer(rng.choice([2, 3, 4, 5]))       # |A|
        n = sp.Integer(rng.choice([2, 3]))             # order of A
        ans = sp.simplify(d ** (n - 1))               # |adj A| = |A|^(n-1)
        values = [ans] + _distinct_wrong(ans, [d ** n, d ** (n + 1), 2 * ans], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $|A| = {d}$ and $A$ is a square matrix of order {n}, "
                f"then the value of $\\left|\\operatorname{{adj}} A\\right|$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For a square matrix of order $n$, $\\left|\\operatorname{adj} A\\right| = |A|^{n-1}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the adjugate-determinant property",
                     "bodyLatex": f"$\\left|\\operatorname{{adj}} A\\right| = |A|^{{{n}-1}} = {d}^{{{n}-1}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: |adj A| = |A|^(n-1) = {d}^({n}-1) = {ans}.",
            },
        }


class M01DoubleAdjugateDet(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_double_adj_det"
    difficulty = "hard"; tags = ["matrices", "adjugate", "determinant-property"]

    def make(self, rng: SeededRNG):
        d = sp.Integer(rng.choice([2, 3, 4, 5]))       # |A|, A of order 3
        ans = sp.simplify(d ** 4)                     # |adj(adj A)| = |A|^((n-1)^2), n=3
        values = [ans] + _distinct_wrong(ans, [d ** 3, d ** 2, d ** 5], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $|A| = {d}$ for a square matrix $A$ of order $3$, "
                f"then $\\left|\\operatorname{{adj}}\\left(\\operatorname{{adj}} A\\right)\\right|$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For order $n$, $\\left|\\operatorname{adj}(\\operatorname{adj} A)\\right| = |A|^{(n-1)^2}$; here $n=3$, so the exponent is $4$.",
                "steps": [
                    {"stepNumber": 1, "title": "Double-adjugate determinant property",
                     "bodyLatex": f"$\\left|\\operatorname{{adj}}\\left(\\operatorname{{adj}} A\\right)\\right| = |A|^{{(3-1)^2}} = {d}^4 = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: |adj(adj A)| = |A|^((3-1)^2) = {d}^4 = {ans}.",
            },
        }


class M01Rank(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_rank"
    difficulty = "medium"; tags = ["matrices", "rank"]

    def make(self, rng: SeededRNG):
        scenario = rng.choice(["full", "row_combo", "zero_row", "col_combo"])
        rows = [[sp.Integer(rng.choice([1, 2, 3])) for _ in range(3)] for _ in range(2)]
        # keep row1, row2 linearly independent
        while sp.Matrix(rows).rank() < 2:
            rows = [[sp.Integer(rng.choice([1, 2, 3])) for _ in range(3)] for _ in range(2)]
        if scenario == "full":
            row3 = [sp.Integer(rng.choice([1, 2, 3])) for _ in range(3)]
        elif scenario == "row_combo":
            row3 = [rows[0][k] + rows[1][k] for k in range(3)]
        elif scenario == "zero_row":
            row3 = [sp.Integer(0), sp.Integer(0), sp.Integer(0)]
        else:  # col_combo: third row built from first-column entries (rank found by SymPy)
            row3 = [rows[0][0], rows[1][0], rows[0][0] + rows[1][0]]
        M = sp.Matrix([rows[0], rows[1], row3])
        r = sp.Integer(M.rank())
        # a 3x3 matrix has rank 0..3, so those four values are the natural options
        values = [r] + [sp.Integer(v) for v in range(4) if v != int(r)]
        detM = sp.simplify(M.det())
        if r == 3:
            why = f"$\\det A = {latex_expr(detM)} \\neq 0$, so all three rows are independent"
        else:
            # rows 1-2 are independent by construction: find a non-zero 2x2 minor
            minor = None
            for (c1, c2) in [(0, 1), (0, 2), (1, 2)]:
                mval = sp.simplify(M[0, c1] * M[1, c2] - M[0, c2] * M[1, c1])
                if mval != 0:
                    minor = (c1 + 1, c2 + 1, mval)
                    break
            why = (f"$\\det A = 0$, so the rank is below 3; the $2 \\times 2$ minor from rows "
                   f"$1,2$ and columns ${minor[0]},{minor[1]}$ equals ${latex_expr(minor[2])} \\neq 0$, "
                   f"so the rank is $2$")
        a, b, c = M[0, 0], M[0, 1], M[0, 2]
        d, e, f = M[1, 0], M[1, 1], M[1, 2]
        g, h, i = M[2, 0], M[2, 1], M[2, 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For the matrix $A = \\begin{{pmatrix}} {a} & {b} & {c} \\\\ "
                f"{d} & {e} & {f} \\\\ {g} & {h} & {i} \\end{{pmatrix}}$ with "
                f"$a={a}$, $b={b}$, $c={c}$, $d={d}$, $e={e}$, $f={f}$, "
                f"$g={g}$, $h={h}$, $i={i}$, the rank of the matrix is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "The rank is the number of linearly independent rows (or columns) of the matrix.",
                "steps": [
                    {"stepNumber": 1, "title": "Test the determinant, then a 2x2 minor",
                     "bodyLatex": f"{why}. Hence $\\operatorname{{rank}} = {r}$."},
                ],
                "verification_note": f"sympy: rank of the given 3x3 matrix = {r}.",
            },
        }


class M01EquationSolve(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_equation_solve"
    difficulty = "hard"; tags = ["matrices", "equation", "solving"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        b = sp.Integer(rng.choice([1, 2]))
        c = sp.Integer(rng.choice([1, 2]))
        d = sp.Integer(rng.choice([3, 4, 5]))
        det = sp.simplify(a * d - b * c)
        if det == 0:
            raise AssertionError("equation solve: singular A")
        x1 = sp.Integer(rng.choice([-3, -2, -1, 1, 2, 3]))
        x2 = sp.Integer(rng.choice([-3, -2, -1, 1, 2, 3]))
        if x1 + x2 == 0:
            # x2 = -x1 makes every draw answer 0 (degenerate across the template)
            raise AssertionError("equation solve: x1 + x2 = 0")
        A = _mat2(a, b, c, d)
        B = sp.simplify(A * sp.Matrix([x1, x2]))
        b1, b2 = B[0, 0], B[1, 0]
        ans = sp.simplify(x1 + x2)
        values = [ans] + _distinct_wrong(ans, [x1, x2, sp.simplify(x1 - x2)])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $A=\\begin{{pmatrix}} {a} & {b} \\\\ {c} & {d} \\end{{pmatrix}}$ and "
                f"$A\\begin{{pmatrix}} x_1 \\\\ x_2 \\end{{pmatrix}} = "
                f"\\begin{{pmatrix}} {b1} \\\\ {b2} \\end{{pmatrix}}$ with "
                f"$a={a}$, $b={b}$, $c={c}$, $d={d}$, $b_1={b1}$, $b_2={b2}$, "
                f"then $x_1 + x_2$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Solve $AX=B$ by inverting $A$: $X = A^{-1}B$.",
                "steps": [
                    {"stepNumber": 1, "title": "Invert A",
                     "bodyLatex": f"$\\det A = {a} \\cdot {d} - {b} \\cdot {c} = {latex_expr(det)}$, so $A^{{-1}} = \\dfrac{{1}}{{{latex_expr(det)}}}\\begin{{pmatrix}} {d} & {latex_expr(-b)} \\\\ {latex_expr(-c)} & {a} \\end{{pmatrix}}$."},
                    {"stepNumber": 2, "title": "Multiply by the inverse",
                     "bodyLatex": f"$X = A^{{-1}}B = \\dfrac{{1}}{{{latex_expr(det)}}}\\begin{{pmatrix}} {d} \\cdot {_p(b1)} - {b} \\cdot {_p(b2)} \\\\ -{c} \\cdot {_p(b1)} + {a} \\cdot {_p(b2)} \\end{{pmatrix}} = \\dfrac{{1}}{{{latex_expr(det)}}}\\begin{{pmatrix}} {latex_expr(d * b1 - b * b2)} \\\\ {latex_expr(-c * b1 + a * b2)} \\end{{pmatrix}}$, so $x_1 = {latex_expr(x1)}$, $x_2 = {latex_expr(x2)}$ and $x_1 + x_2 = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: solve AX=B -> x1+x2 = {ans}.",
            },
        }


class M01CayleyHamiltonK(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_cayley_hamilton_k"
    difficulty = "hard"; tags = ["matrices", "cayley-hamilton"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        b = sp.Integer(rng.choice([1, 2]))
        c = sp.Integer(rng.choice([1, 2]))
        d = sp.Integer(rng.choice([2, 3, 4]))
        if b < c:
            # A and A^T have the same trace and determinant (same question, same key):
            # canonicalise so a transpose pair renders the same stem and is de-duplicated
            b, c = c, b
        tr = sp.simplify(a + d)
        k = sp.simplify(a * d - b * c)               # Cayley-Hamilton constant
        values = [k] + _distinct_wrong(k, [tr, -k, a * d + b * c, a * d])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $A^2 - {tr}A + kI = 0$ for "
                f"$A=\\begin{{pmatrix}} {a} & {b} \\\\ {c} & {d} \\end{{pmatrix}}$ with "
                f"$a={a}$, $b={b}$, $c={c}$, $d={d}$, then $k$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Cayley-Hamilton: $A^2 - (\\operatorname{tr} A)A + (\\det A)I = 0$, so $k = \\det A$.",
                "steps": [
                    {"stepNumber": 1, "title": "Match with Cayley-Hamilton",
                     "bodyLatex": f"$\\operatorname{{tr}} A = {tr}$ matches the linear coefficient, so $k = \\det A = {a}\\cdot{d} - {b}\\cdot{c} = {latex_expr(k)}$."},
                ],
                "verification_note": f"sympy: CH constant k = det A = {k}.",
            },
        }


class M01ProductIdentityT(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_product_identity_t"
    difficulty = "hard"; tags = ["matrices", "multiplication", "identity"]

    _POOL = [sp.Rational(1, 2), sp.Rational(-1, 2), sp.Rational(1, 4),
             sp.Rational(3, 4), sp.Rational(-1, 4), sp.Rational(2, 5)]

    @staticmethod
    def _dec(v):
        return f"{float(v):g}"

    @classmethod
    def _decp(cls, v):
        """Decimal, wrapped in parentheses when negative (e.g. ``0.25 + (-0.5)``)."""
        return f"({cls._dec(v)})" if v < 0 else cls._dec(v)

    def make(self, rng: SeededRNG):
        x = rng.choice(self._POOL)
        y = rng.choice(self._POOL)
        if x + y == 0:
            raise AssertionError("product identity: x + y = 0 collapses t to 0")
        if x > y:
            # t is symmetric in x and y: canonical order so a swapped pair is de-duplicated
            x, y = y, x
        t = sp.simplify((x + y) / (1 + x * y))       # A(x)A(y) = sqrt(1+xy) A(t)
        values = [t, sp.simplify((x - y) / (1 + x * y)),
                  sp.simplify((x + y) / (1 - x * y)),
                  sp.simplify((x - y) / (1 - x * y))]
        values = [t] + _distinct_wrong(t, values[1:] + [x + y, x * y])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                "If $A(x)A(y) = \\sqrt{1+xy}\\,A(t)$ where "
                "$A(u) = \\dfrac{1}{\\sqrt{1-u}}\\begin{pmatrix}1&-u\\\\-u&1\\end{pmatrix}$, "
                f"and $x={self._dec(x)}$, $y={self._dec(y)}$, then $t$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For this family, $A(x)A(y) = \\sqrt{1+xy}\\,A(t)$ with $t = \\dfrac{x+y}{1+xy}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the product identity",
                     "bodyLatex": f"$t = \\dfrac{{x+y}}{{1+xy}} = \\dfrac{{{self._dec(x)} + {self._decp(y)}}}{{1 + {self._decp(x)} \\cdot {self._decp(y)}}} = {latex_expr(t)}$."},
                ],
                "verification_note": f"sympy: t = (x+y)/(1+xy) = {t}.",
            },
        }


# --------------------------------------------------------------------------- #
# Phase 20 — tier 2: canonical gap-fill types
# --------------------------------------------------------------------------- #
class M01TransposeEntry(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_transpose_entry"
    difficulty = "easy"; tags = ["matrices", "transpose"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        b = sp.Integer(rng.choice([1, 2, 3]))
        c = sp.Integer(rng.choice([1, 2]))
        d = sp.Integer(rng.choice([3, 4, 5]))
        r = sp.Integer(rng.choice([1, 2]))
        col = sp.Integer(3 - r)          # off-diagonal: a diagonal entry is unchanged by T
        if b == c:
            raise AssertionError("transpose entry: symmetric A (transpose is a no-op)")
        A = _mat2(a, b, c, d)
        ans = sp.simplify(A.T[r - 1, col - 1])       # (A^T)[r,col] = A[col,r]
        # slips: forgot to transpose, sign error, read a diagonal entry, off by one
        values = [ans] + _distinct_wrong(ans, [A[r - 1, col - 1], -ans, A[r - 1, r - 1],
                                               A[col - 1, col - 1], ans + 1])
        options, correct = build_options(rng, values, [0])
        return {
            "dedup_key": f"{r},{col}|{ans}|{sorted(str(v) for v in values)}",
            "stem": (
                f"For $A=\\begin{{pmatrix}} {a} & {b} \\\\ {c} & {d} \\end{{pmatrix}}$ with "
                f"$a={a}$, $b={b}$, $c={c}$, $d={d}$, "
                f"the $({r},{col})$ element of $A^T$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "The transpose swaps rows and columns: $(A^T)_{ij} = A_{ji}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Swap the indices",
                     "bodyLatex": f"$A^T = {_pm(A.T)}$, so $(A^T)_{{{r},{col}}} = A_{{{col},{r}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: (A^T)[{r},{col}] = {ans}.",
            },
        }


class M01Trace(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_trace"
    difficulty = "easy"; tags = ["matrices", "trace"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        b = sp.Integer(rng.choice([1, 2, 3]))
        c = sp.Integer(rng.choice([1, 2]))
        d = sp.Integer(rng.choice([3, 4, 5]))
        if a > d:
            a, d = d, a
        tr = sp.simplify(a + d)
        values = [tr, sp.simplify(b + c), sp.simplify(a * d),
                  sp.simplify(a + b + c + d)]
        values = [tr] + _distinct_wrong(tr, values[1:] + [a + b, a * d - b * c])
        options, correct = build_options(rng, values, [0])
        return {
            "dedup_key": f"{min(a, d)},{max(a, d)}",
            "stem": (
                f"For $A=\\begin{{pmatrix}} {a} & {b} \\\\ {c} & {d} \\end{{pmatrix}}$ with "
                f"$a={a}$, $b={b}$, $c={c}$, $d={d}$, the trace of $A$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "The trace is the sum of the diagonal elements: $\\operatorname{tr}(A) = a + d$.",
                "steps": [
                    {"stepNumber": 1, "title": "Sum the diagonal",
                     "bodyLatex": f"$\\operatorname{{tr}}(A) = {a} + {d} = {latex_expr(tr)}$."},
                ],
                "verification_note": f"sympy: tr(A) = a+d = {tr}.",
            },
        }


class M01Det3x3(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_det_3x3"
    difficulty = "medium"; tags = ["matrices", "determinant"]

    def make(self, rng: SeededRNG):
        vals = [sp.Integer(rng.choice([1, 2, 3])) for _ in range(9)]
        a, b, c, d, e, f, g, h, i = vals
        M = _mat3(a, b, c, d, e, f, g, h, i)
        det = sp.simplify(M.det())
        m1, m2, m3 = _row1_minors(M)
        det_slip = sp.simplify(a * m1 + b * m2 + c * m3)   # forgot the (-) on the middle cofactor
        # slips: overall sign, minus dropped on the middle cofactor, minus put on the last one
        values = [det] + _distinct_wrong(det, [-det, det_slip, a * m1 - b * m2 - c * m3,
                                               det + 1])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For the matrix $A = \\begin{{pmatrix}} {a} & {b} & {c} \\\\ "
                f"{d} & {e} & {f} \\\\ {g} & {h} & {i} \\end{{pmatrix}}$ with "
                f"$a={a}$, $b={b}$, $c={c}$, $d={d}$, $e={e}$, $f={f}$, "
                f"$g={g}$, $h={h}$, $i={i}$, the determinant is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Expand along row 1 with alternating signs: $\\det A = a(ei-fh) - b(di-fg) + c(dh-eg)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Cofactor expansion along row 1",
                     "bodyLatex": f"$\\det A = {_expand3(M)}$."},
                ],
                "verification_note": f"sympy: det of the given 3x3 matrix = {det}.",
            },
        }


class M01Product3x3Entry(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_product_3x3_entry"
    difficulty = "medium"; tags = ["matrices", "multiplication"]

    def make(self, rng: SeededRNG):
        A = sp.Matrix([[sp.Integer(rng.choice([1, 2])) for _ in range(3)] for _ in range(3)])
        B = sp.Matrix([[sp.Integer(rng.choice([1, 2])) for _ in range(3)] for _ in range(3)])
        r = sp.Integer(rng.choice([1, 2, 3]))
        col = sp.Integer(rng.choice([1, 2, 3]))
        P = sp.simplify(A * B)
        ans = sp.simplify(P[r - 1, col - 1])
        wrong_col = sp.Integer((col % 3) + 1)
        wrong1 = sp.simplify(P[r - 1, wrong_col - 1])
        wrong2 = sp.simplify(P[col - 1, r - 1])
        BA = sp.simplify(B * A)
        ABt = sp.simplify(A * B.T)
        # slips: wrong column, transposed position, multiplied in the order BA, row·row
        values = [ans] + _distinct_wrong(ans, [wrong1, wrong2, BA[r - 1, col - 1],
                                               ABt[r - 1, col - 1], ans + 1])
        a, b, c = A[0, 0], A[0, 1], A[0, 2]
        d, e, f = A[1, 0], A[1, 1], A[1, 2]
        g, h, i = A[2, 0], A[2, 1], A[2, 2]
        p, q, s = B[0, 0], B[0, 1], B[0, 2]
        t, u, v = B[1, 0], B[1, 1], B[1, 2]
        w, x, y = B[2, 0], B[2, 1], B[2, 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $A=\\begin{{pmatrix}} {a} & {b} & {c} \\\\ {d} & {e} & {f} \\\\ "
                f"{g} & {h} & {i} \\end{{pmatrix}}$ and $B=\\begin{{pmatrix}} {p} & {q} & {s} \\\\ "
                f"{t} & {u} & {v} \\\\ {w} & {x} & {y} \\end{{pmatrix}}$ with "
                f"$a={a}$, $b={b}$, $c={c}$, $d={d}$, $e={e}$, $f={f}$, $g={g}$, $h={h}$, $i={i}$, "
                f"$p={p}$, $q={q}$, $s={s}$, $t={t}$, $u={u}$, $v={v}$, $w={w}$, $x={x}$, $y={y}$, "
                f"the $({r},{col})$ element of $AB$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "The $(r,c)$ entry of $AB$ is the dot product of row $r$ of $A$ with column $c$ of $B$.",
                "steps": [
                    {"stepNumber": 1, "title": f"Row {r} of A · Column {col} of B",
                     "bodyLatex": f"$(AB)_{{{r},{col}}} = {_dot(A, B, int(r), int(col))}$."},
                ],
                "verification_note": f"sympy: (AB)[{r},{col}] = {ans}.",
            },
        }


class M01Adjugate3x3Entry(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_adj_3x3_entry"
    difficulty = "hard"; tags = ["matrices", "adjugate"]

    def make(self, rng: SeededRNG):
        vals = [sp.Integer(rng.choice([1, 2, 3])) for _ in range(9)]
        a, b, c, d, e, f, g, h, i = vals
        M = _mat3(a, b, c, d, e, f, g, h, i)
        adj = sp.simplify(M.adjugate())
        r = sp.Integer(rng.choice([1, 2, 3]))
        col = sp.Integer(rng.choice([1, 2, 3]))
        ans = sp.simplify(adj[r - 1, col - 1])
        cof = sp.simplify((-1) ** (r + col) * M.minor_submatrix(r - 1, col - 1).det())
        minor = sp.simplify(M.minor_submatrix(r - 1, col - 1).det())
        values = [ans] + _distinct_wrong(ans, [cof, minor, sp.simplify(-ans)])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For the matrix $A = \\begin{{pmatrix}} {a} & {b} & {c} \\\\ "
                f"{d} & {e} & {f} \\\\ {g} & {h} & {i} \\end{{pmatrix}}$ with "
                f"$a={a}$, $b={b}$, $c={c}$, $d={d}$, $e={e}$, $f={f}$, "
                f"$g={g}$, $h={h}$, $i={i}$, "
                f"the $({r},{col})$ element of $\\operatorname{{adj}} A$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "The adjugate is the transpose of the cofactor matrix: $\\operatorname{adj}(A)_{ij} = C_{ji}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Cofactor transpose",
                     "bodyLatex": f"$\\operatorname{{adj}}(A)_{{{r},{col}}} = C_{{{col}{r}}}$, and ${_cofactor_tex(M, int(col), int(r))}$."},
                ],
                "verification_note": f"sympy: adj(A)[{r},{col}] = {ans}.",
            },
        }


class M01Inverse3x3Entry(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_inverse_3x3_entry"
    difficulty = "hard"; tags = ["matrices", "inverse"]

    def make(self, rng: SeededRNG):
        vals = [sp.Integer(rng.choice([1, 2, 3])) for _ in range(9)]
        a, b, c, d, e, f, g, h, i = vals
        M = _mat3(a, b, c, d, e, f, g, h, i)
        det = sp.simplify(M.det())
        if det == 0:
            raise AssertionError("inverse 3x3: singular matrix")
        inv = sp.simplify(M.inv())
        r = sp.Integer(rng.choice([1, 2, 3]))
        col = sp.Integer(rng.choice([1, 2, 3]))
        ans = sp.simplify(inv[r - 1, col - 1])
        adj = sp.simplify(M.adjugate())
        values = [ans] + _distinct_wrong(ans, [sp.simplify(adj[r - 1, col - 1]),
                  sp.simplify(adj[col - 1, r - 1] / det),
                  sp.simplify(1 / det)])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For the matrix $A = \\begin{{pmatrix}} {a} & {b} & {c} \\\\ "
                f"{d} & {e} & {f} \\\\ {g} & {h} & {i} \\end{{pmatrix}}$ with "
                f"$a={a}$, $b={b}$, $c={c}$, $d={d}$, $e={e}$, $f={f}$, "
                f"$g={g}$, $h={h}$, $i={i}$, "
                f"the $({r},{col})$ element of $A^{{-1}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$A^{-1} = \\dfrac{1}{\\det A}\\operatorname{adj}(A)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Determinant (row-1 expansion)",
                     "bodyLatex": f"$\\det A = {_expand3(M)}$."},
                    {"stepNumber": 2, "title": "The needed adjugate entry",
                     "bodyLatex": f"$\\operatorname{{adj}}(A)_{{{r},{col}}} = C_{{{col}{r}}}$, and ${_cofactor_tex(M, int(col), int(r))}$."},
                    {"stepNumber": 3, "title": "Adjugate over determinant",
                     "bodyLatex": f"$(A^{{-1}})_{{{r},{col}}} = \\dfrac{{\\operatorname{{adj}}(A)_{{{r},{col}}}}}{{\\det A}} = \\dfrac{{{latex_expr(adj[r - 1, col - 1])}}}{{{latex_expr(det)}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: (A^-1)[{r},{col}] = {ans}.",
            },
        }


class M01TransposeProductEntry(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_transpose_product_entry"
    difficulty = "medium"; tags = ["matrices", "transpose", "multiplication"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        b = sp.Integer(rng.choice([1, 2]))
        c = sp.Integer(rng.choice([1, 2]))
        d = sp.Integer(rng.choice([2, 3, 4]))
        e = sp.Integer(rng.choice([1, 2, 3]))
        f = sp.Integer(rng.choice([1, 2]))
        g = sp.Integer(rng.choice([1, 2]))
        h = sp.Integer(rng.choice([2, 3, 4]))
        A = _mat2(a, b, c, d)
        B = _mat2(e, f, g, h)
        P = sp.simplify(A * B)
        r = sp.Integer(rng.choice([1, 2]))
        col = sp.Integer(3 - r)          # off-diagonal: (AB)^T and AB share their diagonal
        if P[0, 1] == P[1, 0]:
            raise AssertionError("transpose product: symmetric AB (transpose is a no-op)")
        ans = sp.simplify(P.T[r - 1, col - 1])       # (AB)^T[r,col] = (AB)[col,r]
        BA = sp.simplify(B * A)
        # slips: forgot to transpose, read a diagonal entry, used B^T A^T in the wrong order
        values = [ans] + _distinct_wrong(ans, [P[r - 1, col - 1], P[r - 1, r - 1],
                                               BA[r - 1, col - 1], P[col - 1, col - 1],
                                               ans + 1])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $A=\\begin{{pmatrix}} {a} & {b} \\\\ {c} & {d} \\end{{pmatrix}}$ and "
                f"$B=\\begin{{pmatrix}} {e} & {f} \\\\ {g} & {h} \\end{{pmatrix}}$ with "
                f"$a={a}$, $b={b}$, $c={c}$, $d={d}$, $e={e}$, $f={f}$, $g={g}$, $h={h}$, "
                f"the $({r},{col})$ element of $(AB)^T$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$(AB)^T = B^T A^T$, so $(AB)^T_{ij} = (AB)_{ji}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Transpose the product",
                     "bodyLatex": f"$AB = {_pm(P)}$, and $(AB)^T_{{{r},{col}}} = (AB)_{{{col},{r}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: (AB)^T[{r},{col}] = {ans}.",
            },
        }


class M01SquareEntry(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_square_entry"
    difficulty = "medium"; tags = ["matrices", "square"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        b = sp.Integer(rng.choice([1, 2]))
        c = sp.Integer(rng.choice([1, 2]))
        d = sp.Integer(rng.choice([2, 3, 4]))
        A = _mat2(a, b, c, d)
        S = sp.simplify(A * A)
        r = sp.Integer(rng.choice([1, 2]))
        col = sp.Integer(rng.choice([1, 2]))
        ans = sp.simplify(S[r - 1, col - 1])
        values = [ans] + _distinct_wrong(ans, [sp.simplify(A[r - 1, col - 1] ** 2),
                  sp.simplify(S[col - 1, r - 1]), sp.simplify(ans + 1)])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For $A=\\begin{{pmatrix}} {a} & {b} \\\\ {c} & {d} \\end{{pmatrix}}$ with "
                f"$a={a}$, $b={b}$, $c={c}$, $d={d}$, "
                f"the $({r},{col})$ element of $A^2$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$A^2 = A \\cdot A$; its $(r,c)$ entry is the dot product of row $r$ of $A$ with column $c$ of $A$.",
                "steps": [
                    {"stepNumber": 1, "title": f"Row {r} of A · Column {col} of A",
                     "bodyLatex": f"$(A^2)_{{{r},{col}}} = {_dot(A, A, int(r), int(col))}$."},
                ],
                "verification_note": f"sympy: (A^2)[{r},{col}] = {ans}.",
            },
        }


# --------------------------------------------------------------------------- #
# Phase 20 — audit remediation: PYQ-backed types found in the full corpora
# (JEE 2019-2026 complete corpus, JELET legacy 2017-2021 + 2026, WBJEE 2021 + 2025)
# --------------------------------------------------------------------------- #
class M01SymSkewEntry(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_sym_skew_entry"
    difficulty = "medium"; tags = ["matrices", "symmetric", "skew-symmetric"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        b = sp.Integer(rng.choice([1, 2, 3]))
        c = sp.Integer(rng.choice([1, 2, 3]))
        d = sp.Integer(rng.choice([3, 4, 5]))
        if b == c:
            # M already symmetric -> B = 0 and every entry of AB is 0 (degenerate item)
            raise AssertionError("sym/skew: M is symmetric, skew part vanishes")
        # A = symmetric part, B = skew-symmetric part of M = A + B
        A = sp.Matrix([[a, (b + c) / 2], [(b + c) / 2, d]])
        B = sp.Matrix([[0, (b - c) / 2], [(c - b) / 2, 0]])
        AB = sp.simplify(A * B)
        r = sp.Integer(rng.choice([1, 2]))
        col = sp.Integer(rng.choice([1, 2]))
        ans = sp.simplify(AB[r - 1, col - 1])
        values = [ans] + _distinct_wrong(ans, [sp.simplify(-ans), sp.simplify(ans + 1),
                  sp.simplify(A[r - 1, col - 1] * B[r - 1, col - 1])])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For $M=\\begin{{pmatrix}} {a} & {b} \\\\ {c} & {d} \\end{{pmatrix}}$ with "
                f"$a={a}$, $b={b}$, $c={c}$, $d={d}$, if $A$ is the symmetric and $B$ the "
                f"skew-symmetric part of $M$ (so $M = A + B$), "
                f"the $({r},{col})$ element of $AB$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Split $M$ into symmetric $A=(M+M^T)/2$ and skew-symmetric $B=(M-M^T)/2$, then multiply.",
                "steps": [
                    {"stepNumber": 1, "title": "Decompose and multiply",
                     "bodyLatex": f"$A = \\frac{{M+M^T}}{{2}} = {_pm(A)}$, $B = \\frac{{M-M^T}}{{2}} = {_pm(B)}$, $AB = {_pm(AB)}$, so $(AB)_{{{r},{col}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: (AB)[{r},{col}] = {ans}.",
            },
        }


class M01OrthogonalParams(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_orthogonal_params"
    difficulty = "medium"; tags = ["matrices", "orthogonal"]

    # orthogonal 2x2 completions: (a, b, c) -> d = -ac/b, with a^2+b^2 = 1
    _POOL = [(sp.Rational(3, 5), sp.Rational(4, 5), sp.Rational(4, 5), sp.Rational(-3, 5)),
             (sp.Rational(3, 5), sp.Rational(4, 5), sp.Rational(-4, 5), sp.Rational(3, 5)),
             (sp.Rational(4, 5), sp.Rational(3, 5), sp.Rational(3, 5), sp.Rational(-4, 5)),
             (sp.Rational(4, 5), sp.Rational(3, 5), sp.Rational(-3, 5), sp.Rational(4, 5)),
             (sp.Rational(5, 13), sp.Rational(12, 13), sp.Rational(12, 13), sp.Rational(-5, 13)),
             (sp.Rational(5, 13), sp.Rational(12, 13), sp.Rational(-12, 13), sp.Rational(5, 13))]

    @staticmethod
    def _frac(v):
        if v.q == 1:
            return f"{v}"
        sign = "-" if v < 0 else ""
        return f"{sign}\\frac{{{abs(v.p)}}}{{{v.q}}}"

    def make(self, rng: SeededRNG):
        a, b, c, d = rng.choice(self._POOL)
        ans = sp.simplify(d)
        values = [ans] + _distinct_wrong(ans, [sp.simplify(-ans), sp.simplify(a * c / b), sp.simplify(a + b)])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $A=\\begin{{pmatrix}} {self._frac(a)} & {self._frac(b)} \\\\ "
                f"{self._frac(c)} & d \\end{{pmatrix}}$ is an orthogonal matrix with "
                f"$a={self._frac(a)}$, $b={self._frac(b)}$, $c={self._frac(c)}$, "
                f"then $d$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Orthogonality gives $AA^T = I$; the $(1,2)$ entry of $AA^T$ is $ac + bd = 0$, so $d = -ac/b$.",
                "steps": [
                    {"stepNumber": 1, "title": "Use the orthogonality condition",
                     "bodyLatex": f"$ac + bd = 0 \\Rightarrow d = -\\dfrac{{ac}}{{b}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: d = -a*c/b = {ans}.",
            },
        }


class M01PowerPolynomial(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_power_polynomial"
    difficulty = "medium"; tags = ["matrices", "power"]

    def make(self, rng: SeededRNG):
        b = sp.Integer(rng.choice([1, 2, 3]))
        n = sp.Integer(rng.choice([3, 4, 5, 6]))
        # A = [[1, b], [0, 1]] = I + N with N nilpotent (N^2 = 0); A^n = [[1, n*b], [0, 1]].
        # Only the (1,2) entry depends on n and b — the other three are always 1, 0, 1 —
        # so that is the entry asked (asking (1,1) or (2,1) would be a trivial question).
        A = sp.Matrix([[1, b], [0, 1]])
        P = sp.simplify(A ** n)
        ans = sp.simplify(P[0, 1])
        values = [ans] + _distinct_wrong(ans, [sp.simplify((n - 1) * b), sp.simplify(b ** n), sp.simplify(n + b)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For $A=\\begin{{pmatrix}} 1 & {b} \\\\ 0 & 1 \\end{{pmatrix}}$ with "
                f"$b={b}$, $n={n}$, the $(1,2)$ element of $A^n$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$A = I + N$ with $N^2 = 0$, so by the binomial theorem $A^n = I + nN = \\begin{pmatrix}1 & nb\\\\0 & 1\\end{pmatrix}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Binomial expansion of the nilpotent part",
                     "bodyLatex": f"$N = \\begin{{pmatrix}} 0 & {b} \\\\ 0 & 0 \\end{{pmatrix}}$, $N^2 = 0$, so $A^n = I + nN$ and $(A^n)_{{1,2}} = nb = {n} \\cdot {b} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: (A^n)[1,2] = n*b = {ans}.",
            },
        }


class M01InverseLinear(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_inverse_linear"
    difficulty = "hard"; tags = ["matrices", "inverse", "linear-combination"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        b = sp.Integer(rng.choice([1, 2]))
        c = sp.Integer(rng.choice([1, 2]))
        d = sp.Integer(rng.choice([3, 4, 5]))
        det = sp.simplify(a * d - b * c)
        if det == 0:
            raise AssertionError("inverse linear: singular A")
        # A^{-1} = alpha I + beta A  ->  alpha = (a+d)/det, beta = -1/det
        alpha = sp.simplify((a + d) / det)
        beta = sp.simplify(-1 / det)
        ans = sp.simplify(4 * (alpha - beta))
        values = [ans] + _distinct_wrong(ans, [sp.simplify(4 * (alpha + beta)), sp.simplify(alpha),
                  sp.simplify(4 * beta)])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $A=\\begin{{pmatrix}} {a} & {b} \\\\ {c} & {d} \\end{{pmatrix}}$ with "
                f"$a={a}$, $b={b}$, $c={c}$, $d={d}$, and $A^{{-1}} = \\alpha I + \\beta A$ "
                f"for real $\\alpha, \\beta$, then $4(\\alpha - \\beta)$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Equating $A^{-1} = \\frac{1}{\\det A}\\operatorname{adj} A$ with $\\alpha I + \\beta A$ gives $\\alpha = \\frac{a+d}{\\det A}$, $\\beta = -\\frac{1}{\\det A}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Solve for alpha and beta",
                     "bodyLatex": f"$\\alpha = \\dfrac{{a+d}}{{\\det A}} = {latex_expr(alpha)}$, $\\beta = -\\dfrac{{1}}{{\\det A}} = {latex_expr(beta)}$, so $4(\\alpha-\\beta) = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: 4(alpha-beta) = {ans}.",
            },
        }


class M01Eigen2x2(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_eigen_2x2"
    difficulty = "medium"; tags = ["matrices", "eigenvalues"]

    def make(self, rng: SeededRNG):
        # build A = P diag(l1, l2) P^{-1} with P = [[1,1],[1,2]], integer eigenvalues
        l1 = sp.Integer(rng.choice([3, 4, 5]))
        l2 = sp.Integer(rng.choice([1, 2]))
        P = sp.Matrix([[1, 1], [1, 2]])
        A = sp.simplify(P * sp.diag(l1, l2) * P.inv())
        a, b = A[0, 0], A[0, 1]
        c, d = A[1, 0], A[1, 1]
        ans = sp.simplify(l1)                       # larger eigenvalue
        values = [ans] + _distinct_wrong(ans, [sp.simplify(l2), sp.simplify(a + d), sp.simplify(a * d - b * c)])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For $A=\\begin{{pmatrix}} {a} & {b} \\\\ {c} & {d} \\end{{pmatrix}}$ with "
                f"$a={a}$, $b={b}$, $c={c}$, $d={d}$, the larger eigenvalue of $A$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "The eigenvalues are the roots of $\\det(A - \\lambda I) = \\lambda^2 - (\\operatorname{tr} A)\\lambda + \\det A = 0$.",
                "steps": [
                    {"stepNumber": 1, "title": "Quadratic formula on the characteristic equation",
                     "bodyLatex": f"$\\operatorname{{tr}} A = {latex_expr(a + d)}$, $\\det A = {latex_expr(a * d - b * c)}$, so $\\lambda^2 - {_p(a + d)}\\lambda + {_p(a * d - b * c)} = 0 \\Rightarrow (\\lambda - {l1})(\\lambda - {l2}) = 0$; the larger root is ${latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: larger eigenvalue = {ans}.",
            },
        }


class M01TriDetParam(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_tri_det_param"
    difficulty = "medium"; tags = ["matrices", "determinant", "triangular"]

    def make(self, rng: SeededRNG):
        d1 = sp.Integer(rng.choice([2, 3, 4]))
        d3 = sp.Integer(rng.choice([2, 3]))
        alpha = sp.Integer(rng.choice([1, 2, 3]))
        if d1 == d3:
            raise AssertionError("tri det: d1 == d3 makes two slips coincide")
        x = sp.Integer(rng.choice([1, 2, 3]))
        y = sp.Integer(rng.choice([1, 2, 3]))
        z = sp.Integer(rng.choice([1, 2, 3]))
        det = sp.simplify(d1 * alpha * d3)
        k = sp.simplify(det ** 2)                   # |A|^2
        ans = sp.simplify(sp.sqrt(k) / (d1 * d3))   # |alpha|
        # slips: forgetting the square root, or dividing by only one diagonal entry
        values = [ans] + _distinct_wrong(ans, [k / (d1 * d3), sp.sqrt(k) / d1,
                                               sp.sqrt(k) / d3, sp.sqrt(k)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "dedup_key": f"{min(d1, d3)},{max(d1, d3)},{alpha}",
            "stem": (
                f"For the matrix $A = \\begin{{pmatrix}} {d1} & {x} & {y} \\\\ 0 & \\alpha & {z} \\\\ "
                f"0 & 0 & {d3} \\end{{pmatrix}}$ with $d_1={d1}$, $x={x}$, $y={y}$, $z={z}$, "
                f"$d_3={d3}$, if $|A|^2 = {k}$, then $|\\alpha|$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "The determinant of a triangular matrix is the product of its diagonal entries: $|A| = d_1 \\alpha d_3$.",
                "steps": [
                    {"stepNumber": 1, "title": "Product of diagonal entries",
                     "bodyLatex": f"$|A| = d_1 \\cdot \\alpha \\cdot d_3$, so $|A| = \\pm\\sqrt{{{k}}} = \\pm {latex_expr(sp.sqrt(k))}$ and $|\\alpha| = \\dfrac{{{latex_expr(sp.sqrt(k))}}}{{{d1} \\cdot {d3}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: |alpha| = sqrt(k)/(d1*d3) = {ans}.",
            },
        }


class M01AdjParam(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_adj_param"
    difficulty = "hard"; tags = ["matrices", "adjugate"]

    def make(self, rng: SeededRNG):
        vals = [sp.Integer(rng.choice([1, 2, 3])) for _ in range(9)]
        A = _mat3(*vals)
        det = sp.simplify(A.det())
        if det == 0:
            raise AssertionError("adj param: singular A")
        adj = sp.simplify(A.adjugate())
        r = sp.Integer(rng.choice([1, 2, 3]))
        col = sp.Integer(rng.choice([1, 2, 3]))
        k_val = sp.simplify(adj[r - 1, col - 1])
        # build the adjugate matrix cells, placing the symbolic k at (r, col) only
        cells = [[sp.simplify(adj[i, j]) for j in range(3)] for i in range(3)]
        cells[r - 1][col - 1] = sp.Symbol("k")
        # det(adj A) must actually depend on k, else k is undetermined
        coeff = sp.Poly(sp.Matrix(cells).det(), sp.Symbol("k")).coeff_monomial(sp.Symbol("k"))
        if coeff == 0:
            raise AssertionError("adj param: k does not enter det(adj A)")
        def row(i):
            return " & ".join(latex_expr(cells[i][j]) for j in range(3))
        ans = sp.simplify(k_val)
        kk = sp.Symbol("k")
        det_expr = sp.expand(sp.Matrix(cells).det())
        const = sp.simplify(det_expr - coeff * kk)
        # cofactor of the k cell in the given matrix = coefficient of k
        cof_tex = (f"(-1)^{{{r}+{col}}}\\begin{{vmatrix}} "
                   + " \\\\ ".join(" & ".join(latex_expr(cells[i][j]) for j in range(3) if j != col - 1)
                                    for i in range(3) if i != r - 1)
                   + " \\end{vmatrix}")
        # slips: used |adj A| = |A| (forgot the square), sign error, off by one
        slip = (det - const) / coeff
        cands = [slip] if slip.is_integer else []
        values = [ans] + _distinct_wrong(ans, cands + [-ans, ans + 1, ans - 1])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $|A| = {det}$ and $\\operatorname{{adj}} A = \\begin{{pmatrix}} "
                f"{row(0)} \\\\ {row(1)} \\\\ {row(2)} "
                f"\\end{{pmatrix}}$, "
                f"then $k$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\left|\\operatorname{adj} A\\right| = |A|^{n-1}$; expanding the determinant of the given adjugate (linear in $k$) and solving gives $k$.",
                "steps": [
                    {"stepNumber": 1, "title": "Value of the adjugate determinant",
                     "bodyLatex": f"$\\left|\\operatorname{{adj}} A\\right| = |A|^{{3-1}} = {_p(det)}^2 = {latex_expr(det ** 2)}$."},
                    {"stepNumber": 2, "title": "Expand the given determinant along the row containing k",
                     "bodyLatex": f"The coefficient of $k$ is its cofactor ${cof_tex} = {latex_expr(coeff)}$; the other two terms of row ${r}$ add up to ${latex_expr(const)}$. So $\\left|\\operatorname{{adj}} A\\right| = {latex_expr(det_expr)}$."},
                    {"stepNumber": 3, "title": "Solve the linear equation",
                     "bodyLatex": f"${latex_expr(det_expr)} = {latex_expr(det ** 2)} \\Rightarrow k = \\dfrac{{{latex_expr(det ** 2)} - {_p(const)}}}{{{latex_expr(coeff)}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: solve det(adj A) = |A|^2 for k -> k = {ans}.",
            },
        }


class M01MulOps(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_mul_ops"
    difficulty = "easy"; tags = ["matrices", "multiplication"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([2, 3, 4]))
        n = sp.Integer(rng.choice([2, 3, 4]))
        p = sp.Integer(rng.choice([2, 3]))
        ans = sp.simplify(m * n * p)               # multiplications
        values = [ans] + _distinct_wrong(ans, [sp.simplify(m * p * (n - 1)), sp.simplify(m * n),
                  sp.simplify(n * p)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $A$ is a ${m} \\times {n}$ matrix and $B$ is a ${n} \\times {p}$ matrix, "
                f"with $m={m}$, $n={n}$, $p={p}$, then the number of multiplication "
                f"operations needed to compute the matrix $AB$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Each of the $m \\times p$ entries of $AB$ is a dot product of length $n$, requiring $n$ multiplications.",
                "steps": [
                    {"stepNumber": 1, "title": "Count the multiplications",
                     "bodyLatex": f"$AB$ is ${m} \\times {p}$, so it has ${m} \\cdot {p} = {latex_expr(m * p)}$ entries; each entry is a row-column dot product of length ${n}$, needing ${n}$ multiplications. Total $= {latex_expr(m * p)} \\cdot {n} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: m*n*p = {ans}.",
            },
        }


class M01DetScalar(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_det_scalar"
    difficulty = "medium"; tags = ["matrices", "determinant", "scalar"]

    def make(self, rng: SeededRNG):
        vals = [sp.Integer(rng.choice([1, 2, 3])) for _ in range(9)]
        a, b, c, d, e, f, g, h, i = vals
        M = _mat3(a, b, c, d, e, f, g, h, i)
        k = sp.Integer(rng.choice([2, 3, 4]))
        detM = sp.simplify(M.det())
        ans = sp.simplify(k ** 3 * detM)           # det(kA) = k^3 det(A) for 3x3
        values = [ans] + _distinct_wrong(ans, [sp.simplify(k * detM), sp.simplify(k ** 2 * detM),
                  sp.simplify(k ** 3 + detM)])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For the matrix $A = \\begin{{pmatrix}} {a} & {b} & {c} \\\\ "
                f"{d} & {e} & {f} \\\\ {g} & {h} & {i} \\end{{pmatrix}}$ with "
                f"$a={a}$, $b={b}$, $c={c}$, $d={d}$, $e={e}$, $f={f}$, "
                f"$g={g}$, $h={h}$, $i={i}$, $k={k}$, the value of $\\det(kA)$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Scaling every entry of an $n \\times n$ matrix by $k$ scales the determinant by $k^n$: $\\det(kA) = k^n \\det A$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the scalar-multiplication rule",
                     "bodyLatex": f"$\\det A = {_expand3(M)}$, so $\\det(kA) = k^3 \\det A = {k}^3 \\cdot {_p(detM)} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: det(kA) = k^3 * det(A) = {ans}.",
            },
        }


class M01TracePower(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_trace_power"
    difficulty = "hard"; tags = ["matrices", "trace", "power"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2]))
        b = sp.Integer(rng.choice([1, 2, 3]))
        c = sp.Integer(rng.choice([1, 2]))
        d = sp.Integer(rng.choice([2, 3, 4]))
        n = sp.Integer(rng.choice([2, 3, 4, 5]))
        A = _mat2(a, b, c, d)
        P = sp.simplify(A ** n)
        tr = sp.simplify(P.trace())
        t1, dt = sp.simplify(a + d), sp.simplify(a * d - b * c)
        traces = [sp.Integer(2), t1]                  # tr(A^0), tr(A^1)
        for _ in range(2, int(n) + 1):
            traces.append(sp.simplify(t1 * traces[-1] - dt * traces[-2]))
        assert traces[int(n)] == tr
        rec = ", ".join(
            f"\\operatorname{{tr}}(A^{{{m}}}) = {_p(t1)} \\cdot {_p(traces[m - 1])} - {_p(dt)} \\cdot {_p(traces[m - 2])} = {latex_expr(traces[m])}"
            for m in range(2, int(n) + 1))
        values = [tr, sp.simplify((a + d) ** n), sp.simplify(tr + 1),
                  sp.simplify(a ** n + d ** n)]
        values = [tr] + _distinct_wrong(tr, values[1:] + [traces[int(n) - 1], (a + d) * n])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For $A=\\begin{{pmatrix}} {a} & {b} \\\\ {c} & {d} \\end{{pmatrix}}$ with "
                f"$a={a}$, $b={b}$, $c={c}$, $d={d}$, $n={n}$, the trace of $A^n$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Cayley-Hamilton: $A^2 = (\\operatorname{tr} A)A - (\\det A)I$. Multiplying by $A^{m-2}$ and taking traces gives $\\operatorname{tr}(A^m) = (\\operatorname{tr} A)\\operatorname{tr}(A^{m-1}) - (\\det A)\\operatorname{tr}(A^{m-2})$, with $\\operatorname{tr}(A^0) = 2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Trace and determinant",
                     "bodyLatex": f"$\\operatorname{{tr}} A = {a} + {d} = {latex_expr(t1)}$, $\\det A = {a} \\cdot {d} - {b} \\cdot {c} = {latex_expr(dt)}$."},
                    {"stepNumber": 2, "title": "Run the trace recurrence",
                     "bodyLatex": f"${rec}$."},
                    {"stepNumber": 3, "title": "Check by direct multiplication",
                     "bodyLatex": f"$A^{{{n}}} = {_pm(P)}$, and ${latex_expr(P[0, 0])} + {latex_expr(P[1, 1])} = {latex_expr(tr)}$."},
                ],
                "verification_note": f"sympy: trace(A^n) = {tr}.",
            },
        }


class M01SymCount(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_sym_count"
    difficulty = "medium"; tags = ["matrices", "symmetric", "counting"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([2, 3]))
        k = sp.Integer(rng.choice([2, 3, 4, 5]))
        ans = sp.simplify(k ** (n * (n + 1) // 2))   # symmetric: n(n+1)/2 free entries
        values = [ans] + _distinct_wrong(ans, [sp.simplify(k ** (n * n)), sp.simplify(k ** n),
                  sp.simplify(k ** (n * (n - 1) // 2))], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The number of symmetric matrices of order {n}, with each entry chosen "
                f"from a set of {k} elements, is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "A symmetric $n \\times n$ matrix has $n(n+1)/2$ independent entries (diagonal plus upper triangle); each can be chosen independently from the given set.",
                "steps": [
                    {"stepNumber": 1, "title": "Count the free entries",
                     "bodyLatex": f"$\\dfrac{{n(n+1)}}{{2}} = \\dfrac{{{n}({n}+1)}}{{2}} = {n * (n + 1) // 2}$ free entries, each with ${k}$ choices, so the count is ${k}^{{{n * (n + 1) // 2}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: k^(n(n+1)/2) = {ans}.",
            },
        }


class M01SkewCount(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_skew_count"
    difficulty = "medium"; tags = ["matrices", "skew-symmetric", "counting"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([2, 3]))
        m = sp.Integer(rng.choice([1, 2, 3]))
        # symmetric set {0, ±1, ..., ±m}: size 2m+1, contains 0, closed under
        # additive inverses — the condition that makes the count well-defined.
        set_size = 2 * m + 1
        ans = sp.simplify(set_size ** (n * (n - 1) // 2))   # skew-symmetric: n(n-1)/2 free entries
        values = [ans] + _distinct_wrong(ans, [sp.simplify(set_size ** (n * n)),
                  sp.simplify(set_size ** (n * (n + 1) // 2)),
                  sp.simplify(set_size ** n)], positive=True)
        options, correct = build_options(rng, values, [0])
        if m == 1:
            set_str = "$\\{0, \\pm 1\\}$"
        else:
            set_str = f"$\\{{0, \\pm 1, \\ldots, \\pm {m}\\}}$"
        return {
            "stem": (
                f"The number of skew-symmetric matrices of order {n}, with each entry "
                f"chosen from the set {set_str} (a set of "
                f"{set_size} elements containing 0 and closed under additive inverses), is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "A skew-symmetric $n \\times n$ matrix has zero diagonal (so $0$ must be in the set) and $n(n-1)/2$ independent off-diagonal entries. Because the set is closed under additive inverses, each free entry has $|S|$ choices, giving $|S|^{n(n-1)/2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Count the free off-diagonal entries",
                     "bodyLatex": f"$\\dfrac{{n(n-1)}}{{2}} = \\dfrac{{{n}({n}-1)}}{{2}} = {n * (n - 1) // 2}$ free entries, each with ${set_size}$ choices, so the count is ${set_size}^{{{n * (n - 1) // 2}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: set_size^(n(n-1)/2) = {ans}.",
            },
        }


class M01SimultaneousSolve(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_simultaneous_solve"
    difficulty = "hard"; tags = ["matrices", "equation", "solving"]

    def make(self, rng: SeededRNG):
        # pick traces that are multiples of 5 for clean answers
        tr1 = sp.Integer(rng.choice([5, 10, 15]))
        tr2 = sp.Integer(rng.choice([5, 10, 15]))
        # build 2x2 M1, M2 with those traces
        def mat_with_trace(tr):
            a = sp.Integer(rng.choice([1, 2, 3]))
            d = sp.simplify(tr - a)
            b = sp.Integer(rng.choice([1, 2]))
            c = sp.Integer(rng.choice([1, 2]))
            return sp.Matrix([[a, b], [c, d]])
        M1 = mat_with_trace(tr1)
        M2 = mat_with_trace(tr2)
        if M1 == M2:
            # A + 2B = 2A - B forces A = B by inspection (degenerate item)
            raise AssertionError("simultaneous solve: M1 == M2")
        a1, b1 = M1[0, 0], M1[0, 1]
        c1, d1 = M1[1, 0], M1[1, 1]
        a2, b2 = M2[0, 0], M2[0, 1]
        c2, d2 = M2[1, 0], M2[1, 1]
        # A + 2B = M1, 2A - B = M2  ->  A = (M1 + 2M2)/5, B = (2M1 - M2)/5
        A = sp.simplify((M1 + 2 * M2) / 5)
        B = sp.simplify((2 * M1 - M2) / 5)
        ans = sp.simplify(A.trace() - B.trace())
        values = [ans] + _distinct_wrong(ans, [sp.simplify(A.trace() + B.trace()), sp.simplify(-ans),
                  sp.simplify(A.trace())])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $A + 2B = \\begin{{pmatrix}} {a1} & {b1} \\\\ {c1} & {d1} \\end{{pmatrix}}$ "
                f"and $2A - B = \\begin{{pmatrix}} {a2} & {b2} \\\\ {c2} & {d2} \\end{{pmatrix}}$ "
                f"with $a_1={a1}$, $b_1={b1}$, $c_1={c1}$, $d_1={d1}$, "
                f"$a_2={a2}$, $b_2={b2}$, $c_2={c2}$, $d_2={d2}$, "
                f"then $\\operatorname{{tr}}(A) - \\operatorname{{tr}}(B)$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Treat the two equations like ordinary simultaneous equations. With $M_1 = A + 2B$ and $M_2 = 2A - B$: $A = (M_1 + 2M_2)/5$, $B = (2M_1 - M_2)/5$. Trace is linear, so only the traces are needed.",
                "steps": [
                    {"stepNumber": 1, "title": "Eliminate to get A and B",
                     "bodyLatex": "$(A + 2B) + 2(2A - B) = 5A \\Rightarrow A = \\dfrac{M_1 + 2M_2}{5}$ and $2(A + 2B) - (2A - B) = 5B \\Rightarrow B = \\dfrac{2M_1 - M_2}{5}$."},
                    {"stepNumber": 2, "title": "Use linearity of the trace",
                     "bodyLatex": f"$\\operatorname{{tr}} M_1 = {a1} + {d1} = {tr1}$, $\\operatorname{{tr}} M_2 = {a2} + {d2} = {tr2}$, so $\\operatorname{{tr}}(A) = \\dfrac{{{tr1} + 2 \\cdot {tr2}}}{{5}} = {latex_expr(A.trace())}$ and $\\operatorname{{tr}}(B) = \\dfrac{{2 \\cdot {tr1} - {tr2}}}{{5}} = {latex_expr(B.trace())}$. Hence $\\operatorname{{tr}}(A) - \\operatorname{{tr}}(B) = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: tr(A) - tr(B) = {ans}.",
            },
        }


class M01CountTrAta(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_count_tr_ata"
    difficulty = "hard"; tags = ["matrices", "transpose", "counting"]

    def make(self, rng: SeededRNG):
        # tr(A^T A) = sum of squares of all entries; count 3x2 matrices whose
        # entries come from {0, 1, ..., k-1} (a set of k elements) with a fixed square-sum
        k = sp.Integer(rng.choice([2, 3]))
        pool = [sp.Integer(v) for v in range(int(k))]
        n, m = 3, 2
        target = sp.Integer(rng.choice([1, 2, 3, 4]))
        count = 0
        for combo in __import__("itertools").product(pool, repeat=n * m):
            if sum(x * x for x in combo) == target:
                count += 1
        ans = sp.Integer(count)
        from math import comb
        cases, total = [], 0
        for n2 in range(0, 2 if k == 3 else 1):          # entries equal to 2 (square 4)
            n1 = int(target) - 4 * n2                     # entries equal to 1 (square 1)
            if n1 < 0 or n1 + n2 > 6:
                continue
            ways = comb(6, n2) * comb(6 - n2, n1)
            total += ways
            if n2:
                cases.append(f"one entry $2$ and {n1} entr{'y' if n1 == 1 else 'ies'} $1$: "
                             f"$\\binom{{6}}{{1}}\\binom{{5}}{{{n1}}} = {ways}$")
            else:
                cases.append(f"{n1} entr{'y' if n1 == 1 else 'ies'} $1$, rest $0$: $\\binom{{6}}{{{n1}}} = {ways}$")
        assert total == count
        values = [ans] + _distinct_wrong(ans, [sp.Integer(count + 1), sp.Integer(count - 1),
                  sp.Integer(k ** (n * m))], positive=True)
        opts_list = ", ".join(str(v) for v in pool)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The number of $3 \\times 2$ matrices $A$ with entries chosen from a set "
                f"of {k} elements, namely $\\{{ {opts_list} \\}}$, for which the sum of "
                f"the diagonal elements of $A^T A$ is {target}, is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$A^T A$ is $2 \\times 2$; its trace is the sum of squares of all six entries of $A$. Count the matrices whose entries square-sum to the target.",
                "steps": [
                    {"stepNumber": 1, "title": "Turn the trace into a sum of squares",
                     "bodyLatex": f"$(A^T A)_{{jj}} = \\sum_i a_{{ij}}^2$, so $\\operatorname{{tr}}(A^T A) = \\sum_{{i,j}} a_{{ij}}^2 = {target}$ over the six entries. The possible squares are " + ("$0, 1$" if k == 2 else "$0, 1, 4$") + "."},
                    {"stepNumber": 2, "title": "Count by cases",
                     "bodyLatex": "; ".join(cases) + f". Total $= {ans}$."},
                ],
                "verification_note": f"sympy: count of matrices with sum of squares = {target} is {ans}.",
            },
        }


# --------------------------------------------------------------------------- #
# Phase 20 — pre-merge review remediation (2026-12-06): five recurring PYQ types
# that had neither a template nor an exclusion (JELET 2022-2025 official papers,
# WBJEE 2017-2024, JEE Main 2019-2026). See record.md for the traces.
# --------------------------------------------------------------------------- #
def _distinct_wrong(ans, cands, k=3, positive=False):
    """First ``k`` slip values that differ from ``ans`` and from each other (after simplify).

    ``cands`` are the template's modelled slips, in priority order. If slips coincide
    (so fewer than ``k`` distinct values remain), near-miss values ans±1, ans±2, ... fill
    the gap. ``positive=True`` drops non-positive values for answers that can only be
    positive (counts, |A|-powers), so an impossible option such as 0 is never offered.
    """
    out = []
    def ok(v):
        if not v.is_finite or sp.simplify(v - ans) == 0:
            return False
        if positive and not (v > 0):
            return False
        return all(sp.simplify(v - w) != 0 for w in out)
    pads = [ans + t for s_ in range(1, 12) for t in (s_, -s_)]
    for v in list(cands) + pads:
        v = sp.nsimplify(sp.simplify(v))
        if ok(v):
            out.append(v)
        if len(out) == k:
            return out
    raise AssertionError("not enough distinct distractors")


class M01SingularParam(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_singular_param"
    difficulty = "medium"; tags = ["matrices", "singular", "determinant"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        b = sp.Integer(rng.choice([1, 2, 3]))
        d, e, f, g, h, i = [sp.Integer(rng.choice([1, 2, 3, 4])) for _ in range(6)]
        m1 = sp.simplify(e * i - f * h)
        m2 = sp.simplify(d * i - f * g)
        m3 = sp.simplify(d * h - e * g)
        if m3 == 0:
            raise AssertionError("singular param: lambda does not enter det A")
        # det A = a*m1 - b*m2 + lambda*m3 = 0
        ans = sp.simplify((b * m2 - a * m1) / m3)
        if not ans.is_integer or ans == 0:
            raise AssertionError("singular param: want a non-zero integer lambda")
        slip = sp.simplify(-(a * m1 + b * m2) / m3)    # dropped the minus on the middle cofactor
        # slips: sign error; dropped the minus on the middle cofactor (and its sign-flipped form)
        values = [ans] + _distinct_wrong(ans, [-ans, slip, -slip])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If the matrix $A = \\begin{{pmatrix}} {a} & {b} & \\lambda \\\\ "
                f"{d} & {e} & {f} \\\\ {g} & {h} & {i} \\end{{pmatrix}}$ with "
                f"$a={a}$, $b={b}$, $d={d}$, $e={e}$, $f={f}$, $g={g}$, $h={h}$, $i={i}$ "
                f"is singular, then $\\lambda$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "A matrix is singular exactly when its determinant is $0$; expanding along the row that contains $\\lambda$ gives a linear equation in $\\lambda$.",
                "steps": [
                    {"stepNumber": 1, "title": "Expand the determinant along row 1",
                     "bodyLatex": f"$\\det A = {a}({e} \\cdot {i} - {f} \\cdot {h}) - {b}({d} \\cdot {i} - {f} \\cdot {g}) + \\lambda({d} \\cdot {h} - {e} \\cdot {g}) = {a} \\cdot {_p(m1)} - {b} \\cdot {_p(m2)} + {_p(m3)}\\lambda$."},
                    {"stepNumber": 2, "title": "Set the determinant to zero",
                     "bodyLatex": f"${latex_expr(sp.simplify(a * m1 - b * m2))} + {_p(m3)}\\lambda = 0 \\Rightarrow \\lambda = \\dfrac{{{latex_expr(sp.simplify(b * m2 - a * m1))}}}{{{latex_expr(m3)}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: solve det(A) = 0 for lambda -> {ans}.",
            },
        }


class M01RotationPower(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_rotation_power"
    difficulty = "medium"; tags = ["matrices", "rotation", "power"]

    @staticmethod
    def _rot(phi):
        return sp.Matrix([[sp.cos(phi), -sp.sin(phi)], [sp.sin(phi), sp.cos(phi)]])

    def make(self, rng: SeededRNG):
        k = sp.Integer(rng.choice([3, 4, 6]))
        n = sp.Integer(rng.choice([2, 3, 4, 5, 7, 8]))
        r = sp.Integer(rng.choice([1, 2]))
        col = sp.Integer(rng.choice([1, 2]))
        theta = sp.pi / k
        if sp.simplify(sp.Mod(n * theta, 2 * sp.pi)) == 0:
            raise AssertionError("rotation power: A^n = I (trivial)")
        P = sp.simplify(self._rot(n * theta))
        ans = sp.nsimplify(sp.simplify(P[r - 1, col - 1]))
        # slips: transposed position (sign of sin), off-by-one angle, R(theta) entry ** n
        cands = [P[col - 1, r - 1], self._rot((n - 1) * theta)[r - 1, col - 1],
                 self._rot((n + 1) * theta)[r - 1, col - 1],
                 self._rot(theta)[r - 1, col - 1] ** n, -P[r - 1, col - 1]]
        values = [ans] + _distinct_wrong(ans, cands)
        options, correct = build_options(rng, values, [0])
        angle = sp.simplify(n * theta)
        return {
            "stem": (
                "If $A = \\begin{pmatrix} \\cos\\theta & -\\sin\\theta \\\\ \\sin\\theta & \\cos\\theta \\end{pmatrix}$ "
                f"with $\\theta = \\dfrac{{\\pi}}{{{k}}}$ and $n={n}$, "
                f"then the $({r},{col})$ element of $A^n$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$A = R(\\theta)$ is a rotation matrix. By the angle-addition formulas $R(\\alpha)R(\\beta) = R(\\alpha + \\beta)$, so $A^n = R(n\\theta)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Rotations add their angles",
                     "bodyLatex": "$R(\\alpha)R(\\beta) = \\begin{pmatrix} \\cos\\alpha\\cos\\beta - \\sin\\alpha\\sin\\beta & -(\\sin\\alpha\\cos\\beta + \\cos\\alpha\\sin\\beta) \\\\ \\sin\\alpha\\cos\\beta + \\cos\\alpha\\sin\\beta & \\cos\\alpha\\cos\\beta - \\sin\\alpha\\sin\\beta \\end{pmatrix} = R(\\alpha + \\beta)$, so $A^n = R(n\\theta)$."},
                    {"stepNumber": 2, "title": "Evaluate at the given angle",
                     "bodyLatex": f"$n\\theta = {n} \\cdot \\dfrac{{\\pi}}{{{k}}} = {sp.latex(angle)}$, so $A^{{{n}}} = {_pm(P)}$ and its $({r},{col})$ element is ${latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: R(pi/{k})^{n} entry ({r},{col}) = {ans}.",
            },
        }


class M01UnipotentPower3(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_unipotent_power_3x3"
    difficulty = "hard"; tags = ["matrices", "power", "binomial"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        b = sp.Integer(rng.choice([1, 2, 3]))
        c = sp.Integer(rng.choice([1, 2, 3]))
        n = sp.Integer(rng.choice([3, 4, 5, 6, 7, 8]))
        A = sp.Matrix([[1, a, b], [0, 1, c], [0, 0, 1]])
        ans = sp.simplify((A ** n)[0, 2])
        c2 = sp.simplify(n * (n - 1) / 2)
        assert ans == n * b + c2 * a * c
        values = [ans] + _distinct_wrong(ans, [sp.simplify(n * b), sp.simplify(n * b + n * (n - 1) * a * c),
                  sp.simplify(n * b + n * a * c)], positive=True)
        options, correct = build_options(rng, values, [0])
        N = sp.Matrix([[0, a, b], [0, 0, c], [0, 0, 0]])
        return {
            "stem": (
                f"For $A = \\begin{{pmatrix}} 1 & {a} & {b} \\\\ 0 & 1 & {c} \\\\ 0 & 0 & 1 \\end{{pmatrix}}$ "
                f"with $a={a}$, $b={b}$, $c={c}$, $n={n}$, the $(1,3)$ element of $A^n$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Write $A = I + N$ with $N$ strictly upper triangular, so $N^3 = 0$. Since $I$ and $N$ commute, the binomial theorem gives $A^n = I + nN + \\binom{n}{2}N^2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Split off the nilpotent part",
                     "bodyLatex": f"$N = {_pm(N)}$, $N^2 = {_pm(N * N)}$, $N^3 = 0$."},
                    {"stepNumber": 2, "title": "Binomial expansion",
                     "bodyLatex": f"$A^n = I + nN + \\dfrac{{n(n-1)}}{{2}}N^2$, so $(A^n)_{{1,3}} = nb + \\dfrac{{n(n-1)}}{{2}}ac = {n} \\cdot {b} + \\dfrac{{{n} \\cdot {n - 1}}}{{2}} \\cdot {a} \\cdot {c} = {latex_expr(n * b)} + {latex_expr(c2 * a * c)} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: (A^{n})[1,3] = {ans}.",
            },
        }


class M01AdjScalarDet(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_adj_scalar_det"
    difficulty = "hard"; tags = ["matrices", "adjugate", "determinant-property", "scalar"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([2, 3]))
        d = sp.Integer(rng.choice([1, 2, 3]))
        k = sp.Integer(rng.choice([2, 3]))
        m = sp.Integer(rng.choice([2, 3]))
        det_mA = sp.simplify(m ** n * d)               # |mA| = m^n |A|
        det_adj = sp.simplify(det_mA ** (n - 1))       # |adj B| = |B|^(n-1)
        ans = sp.simplify(k ** n * det_adj)            # |kC| = k^n |C|
        # slips: k not raised to n; m not raised to n; adjugate power dropped; k^(n-1) outside
        cands = [k * det_adj, k ** n * (m * d) ** (n - 1), k ** n * det_mA,
                 k ** (n - 1) * det_adj, det_adj, k * det_mA]
        values = [ans] + _distinct_wrong(ans, cands)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $A$ is a square matrix of order ${n}$ with $|A| = {d}$, $k={k}$ and $m={m}$, "
                f"then the value of $\\left|k\\,\\operatorname{{adj}}(mA)\\right|$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For order $n$: $|cB| = c^n|B|$ and $\\left|\\operatorname{adj} B\\right| = |B|^{n-1}$. Apply them from the inside out.",
                "steps": [
                    {"stepNumber": 1, "title": "Scale inside the adjugate",
                     "bodyLatex": f"$|mA| = m^n|A| = {m}^{{{n}}} \\cdot {d} = {latex_expr(det_mA)}$."},
                    {"stepNumber": 2, "title": "Determinant of the adjugate",
                     "bodyLatex": f"$\\left|\\operatorname{{adj}}(mA)\\right| = |mA|^{{n-1}} = {latex_expr(det_mA)}^{{{n - 1}}} = {latex_expr(det_adj)}$."},
                    {"stepNumber": 3, "title": "Scale outside",
                     "bodyLatex": f"$\\left|k\\,\\operatorname{{adj}}(mA)\\right| = k^n\\left|\\operatorname{{adj}}(mA)\\right| = {k}^{{{n}}} \\cdot {latex_expr(det_adj)} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: k^n * (m^n |A|)^(n-1) = {ans}.",
            },
        }


class M01InvolutoryIdempotent(BaseGenerator):
    unit_id = "M01"; subject_id = "MATH"; template = "matrix_involutory_idempotent"
    difficulty = "medium"; tags = ["matrices", "involutory", "idempotent"]

    def make(self, rng: SeededRNG):
        kind = rng.choice(["I", "A"])                 # A^2 = I (involutory) or A^2 = A (idempotent)
        p = sp.Integer(rng.choice([2, 3, 4, 5]))
        q = sp.Integer(rng.choice([1, 2, 3, 4, 5, 6]))
        if kind == "I":
            s = -p                                     # (1,2): q(p + s) = 0
            ans = sp.simplify((1 - p ** 2) / q)        # (1,1): p^2 + qr = 1
            wrong = [(p ** 2 - 1) / q, -(1 + p ** 2) / q, s, (1 - p ** 2) * q, 1 - p ** 2]
            rhs12, rhs11, cond = "0", "1", "A^2 = I"
        else:
            s = 1 - p                                  # (1,2): q(p + s) = q
            ans = sp.simplify((p - p ** 2) / q)        # (1,1): p^2 + qr = p
            wrong = [(p ** 2 - p) / q, -(p + p ** 2) / q, s, (p - p ** 2) * q, p - p ** 2]
            rhs12, rhs11, cond = str(q), str(p), "A^2 = A"
        if not ans.is_integer:
            raise AssertionError("involutory/idempotent: want an integer r")
        # slips: sign of (1 - p^2), sign of p^2, r confused with s, multiplied by q
        values = [ans] + _distinct_wrong(ans, wrong)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $A = \\begin{{pmatrix}} p & q \\\\ r & s \\end{{pmatrix}}$ with $p={p}$, $q={q}$ "
                f"satisfies ${cond}$, then $r$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Write out $A^2 = \\begin{pmatrix} p^2 + qr & q(p+s) \\\\ r(p+s) & qr + s^2 \\end{pmatrix}$ and compare it entry by entry with "
                                  + ("$I$." if kind == "I" else "$A$."),
                "steps": [
                    {"stepNumber": 1, "title": "Compare the (1,2) entries",
                     "bodyLatex": f"$q(p + s) = {rhs12}$ with $q = {q} \\neq 0$ gives $p + s = {'0' if kind == 'I' else '1'}$, so $s = {latex_expr(s)}$."},
                    {"stepNumber": 2, "title": "Compare the (1,1) entries",
                     "bodyLatex": f"$p^2 + qr = {rhs11} \\Rightarrow {p}^2 + {q}r = {rhs11} \\Rightarrow r = \\dfrac{{{rhs11} - {latex_expr(p ** 2)}}}{{{q}}} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: r from {cond} with p={p}, q={q} -> {ans}.",
            },
        }
