"""M01 · Matrices up to Order 3 — SymPy-verified procedural generators.

Phase 15 templates (frozen, 10 questions each): 2x2 determinant, a product entry, an
inverse element, and an adjugate element. Phase 20 appends 28 templates (4 questions
each): 20 PYQ-backed types (JEE 2019-2026, JELET, WBJEE) and 8 canonical gap-fill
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
                f"$a={a}$, $b={b}$, $c={c}$, $d={d}$, the $(1,1)$ element of $A^{-1}$ is"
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
        values = [ans, d ** n, d ** (n + 1), 2 * ans]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [ans, ans + 1, ans - 1, ans + 2]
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
        values = [ans, d ** 3, d ** 2, d ** 5]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [ans, ans + 1, ans - 1, ans + 2]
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
                f"For the matrix $\\begin{{pmatrix}} {a} & {b} & {c} \\\\ "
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
        A = _mat2(a, b, c, d)
        B = sp.simplify(A * sp.Matrix([x1, x2]))
        b1, b2 = B[0, 0], B[1, 0]
        ans = sp.simplify(x1 + x2)
        values = [ans, x1, x2, sp.simplify(x1 - x2)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [ans, ans + 1, ans - 1, ans + 2]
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
                    {"stepNumber": 1, "title": "Invert and multiply",
                     "bodyLatex": f"$X = A^{{-1}}B$, giving $x_1 = {x1}$, $x_2 = {x2}$, so $x_1 + x_2 = {latex_expr(ans)}$."},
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
        tr = sp.simplify(a + d)
        k = sp.simplify(a * d - b * c)               # Cayley-Hamilton constant
        values = [k, tr, -k, sp.simplify(a * d + b * c)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [k, k + 1, k - 1, k + 2]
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

    def make(self, rng: SeededRNG):
        x = rng.choice(self._POOL)
        y = rng.choice(self._POOL)
        t = sp.simplify((x + y) / (1 + x * y))       # A(x)A(y) = sqrt(1+xy) A(t)
        values = [t, sp.simplify((x - y) / (1 + x * y)),
                  sp.simplify((x + y) / (1 - x * y)),
                  sp.simplify((x - y) / (1 - x * y))]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [t, t + 1, t - 1, t + 2]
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
                     "bodyLatex": f"$t = \\dfrac{{x+y}}{{1+xy}} = \\dfrac{{{self._dec(x)}+{self._dec(y)}}}{{1+({self._dec(x)}\\cdot{self._dec(y)})}} = {latex_expr(t)}$."},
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
        A = _mat2(a, b, c, d)
        ans = sp.simplify(A.T[r - 1, col - 1])       # (A^T)[r,col] = A[col,r]
        values = [ans, sp.simplify(A[r - 1, col - 1]),
                  sp.simplify(ans + 1), sp.simplify(-ans)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [ans, ans + 1, ans - 1, ans + 2]
        options, correct = build_options(rng, values, [0])
        return {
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
                     "bodyLatex": f"$(A^T)_{{{r},{col}}} = A_{{{col},{r}}} = {latex_expr(ans)}$."},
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
        tr = sp.simplify(a + d)
        values = [tr, sp.simplify(b + c), sp.simplify(a * d),
                  sp.simplify(a + b + c + d)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [tr, tr + 1, tr - 1, tr + 2]
        options, correct = build_options(rng, values, [0])
        return {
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
        values = [det, -det, det_slip, sp.simplify(det + 1)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [det, -det, det + 1, det - 1]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For the matrix $\\begin{{pmatrix}} {a} & {b} & {c} \\\\ "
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
        values = [ans, wrong1, wrong2, sp.simplify(ans + 1)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [ans, ans + 1, ans - 1, ans + 2]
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
                    {"stepNumber": 1, "title": "Row r of A · Column c of B",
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
        values = [ans, cof, minor, sp.simplify(-ans)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [ans, ans + 1, ans - 1, ans + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For the matrix $\\begin{{pmatrix}} {a} & {b} & {c} \\\\ "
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
        values = [ans, sp.simplify(adj[r - 1, col - 1]),
                  sp.simplify(adj[col - 1, r - 1] / det),
                  sp.simplify(1 / det)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [ans, ans + 1, ans - 1, ans + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For the matrix $\\begin{{pmatrix}} {a} & {b} & {c} \\\\ "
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
        ans = sp.simplify(P.T[r - 1, col - 1])       # (AB)^T[r,col] = (AB)[col,r]
        values = [ans, sp.simplify(P[r - 1, col - 1]),
                  sp.simplify(P[r - 1, r - 1]), sp.simplify(ans + 1)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [ans, ans + 1, ans - 1, ans + 2]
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
        values = [ans, sp.simplify(A[r - 1, col - 1] ** 2),
                  sp.simplify(S[col - 1, r - 1]), sp.simplify(ans + 1)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [ans, ans + 1, ans - 1, ans + 2]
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
                    {"stepNumber": 1, "title": "Row r of A · Column c of A",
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
        values = [ans, sp.simplify(-ans), sp.simplify(ans + 1),
                  sp.simplify(A[r - 1, col - 1] * B[r - 1, col - 1])]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [ans, ans + 1, ans - 1, ans + 2]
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
        return f"\\frac{{{v.p}}}{{{v.q}}}" if v.q != 1 else f"{v}"

    def make(self, rng: SeededRNG):
        a, b, c, d = rng.choice(self._POOL)
        ans = sp.simplify(d)
        values = [ans, sp.simplify(-ans), sp.simplify(a * c / b), sp.simplify(a + b)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [ans, ans + 1, ans - 1, ans + 2]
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
        values = [ans, sp.simplify((n - 1) * b), sp.simplify(b ** n), sp.simplify(n + b)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [ans, ans + 1, ans - 1, ans + 2]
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
        values = [ans, sp.simplify(4 * (alpha + beta)), sp.simplify(alpha),
                  sp.simplify(4 * beta)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [ans, ans + 1, ans - 1, ans + 2]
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
        values = [ans, sp.simplify(l2), sp.simplify(a + d), sp.simplify(a * d - b * c)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [ans, ans + 1, ans - 1, ans + 2]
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
        x = sp.Integer(rng.choice([1, 2]))
        y = sp.Integer(rng.choice([1, 2]))
        z = sp.Integer(rng.choice([1, 2]))
        det = sp.simplify(d1 * alpha * d3)
        k = sp.simplify(det ** 2)                   # |A|^2
        ans = sp.simplify(sp.sqrt(k) / (d1 * d3))   # |alpha|
        # slips: forgetting the square root, or dividing by only one diagonal entry
        values = [ans, sp.simplify(k / (d1 * d3)), sp.simplify(sp.sqrt(k) / d1),
                  sp.simplify(sp.sqrt(k) / d3)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [ans, ans + 1, ans - 1, ans + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For the matrix $\\begin{{pmatrix}} {d1} & {x} & {y} \\\\ 0 & \\alpha & {z} \\\\ "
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
        values = [ans, sp.simplify(-ans), sp.simplify(ans + 1), sp.simplify(ans - 1)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [ans, ans + 1, ans - 1, ans + 2]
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
                    {"stepNumber": 1, "title": "Solve from the adjugate determinant",
                     "bodyLatex": f"$\\left|\\operatorname{{adj}} A\\right| = |A|^{{3-1}} = {_p(det)}^2 = {latex_expr(det ** 2)}$. Expanding the given determinant gives an expression linear in $k$; setting it equal to ${latex_expr(det ** 2)}$ gives $k = {latex_expr(ans)}$."},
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
        values = [ans, sp.simplify(m * p * (n - 1)), sp.simplify(m * n),
                  sp.simplify(n * p)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [ans, ans + 1, ans - 1, ans + 2]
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
                     "bodyLatex": f"$m \\times p$ entries $\\times$ $n$ multiplications each $= {latex_expr(ans)}$."},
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
        values = [ans, sp.simplify(k * detM), sp.simplify(k ** 2 * detM),
                  sp.simplify(k ** 3 + detM)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [ans, ans + 1, ans - 1, ans + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For the matrix $\\begin{{pmatrix}} {a} & {b} & {c} \\\\ "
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
        values = [tr, sp.simplify((a + d) ** n), sp.simplify(tr + 1),
                  sp.simplify(a ** n + d ** n)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [tr, tr + 1, tr - 1, tr + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For $A=\\begin{{pmatrix}} {a} & {b} \\\\ {c} & {d} \\end{{pmatrix}}$ with "
                f"$a={a}$, $b={b}$, $c={c}$, $d={d}$, $n={n}$, the trace of $A^n$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Multiply out $A^n$ (repeated squaring or step by step) and add its diagonal entries.",
                "steps": [
                    {"stepNumber": 1, "title": "Matrix power then trace",
                     "bodyLatex": f"$A^{{{n}}} = {_pm(P)}$, so $\\operatorname{{tr}}(A^{{{n}}}) = {latex_expr(P[0, 0])} + {latex_expr(P[1, 1])} = {latex_expr(tr)}$."},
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
        values = [ans, sp.simplify(k ** (n * n)), sp.simplify(k ** n),
                  sp.simplify(k ** (n * (n - 1) // 2))]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [ans, ans + 1, ans - 1, ans + 2]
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
        values = [ans, sp.simplify(set_size ** (n * n)),
                  sp.simplify(set_size ** (n * (n + 1) // 2)),
                  sp.simplify(set_size ** n)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [ans, ans + 1, ans - 1, ans + 2]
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
        a1, b1 = M1[0, 0], M1[0, 1]
        c1, d1 = M1[1, 0], M1[1, 1]
        a2, b2 = M2[0, 0], M2[0, 1]
        c2, d2 = M2[1, 0], M2[1, 1]
        # A + 2B = M1, 2A - B = M2  ->  A = (M1 + 2M2)/5, B = (2M1 - M2)/5
        A = sp.simplify((M1 + 2 * M2) / 5)
        B = sp.simplify((2 * M1 - M2) / 5)
        ans = sp.simplify(A.trace() - B.trace())
        values = [ans, sp.simplify(A.trace() + B.trace()), sp.simplify(-ans),
                  sp.simplify(A.trace())]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [ans, ans + 1, ans - 1, ans + 2]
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
                    {"stepNumber": 1, "title": "Solve for A and B",
                     "bodyLatex": f"$A = \\dfrac{{M_1 + 2M_2}}{{5}}$, $B = \\dfrac{{2M_1 - M_2}}{{5}}$; with $\\operatorname{{tr}} M_1 = {tr1}$, $\\operatorname{{tr}} M_2 = {tr2}$: $\\operatorname{{tr}}(A) - \\operatorname{{tr}}(B) = \\dfrac{{3\\operatorname{{tr}} M_2 - \\operatorname{{tr}} M_1}}{{5}} = {latex_expr(ans)}$."},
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
        values = [ans, sp.Integer(count + 1), sp.Integer(max(count - 1, 0)),
                  sp.Integer(k ** (n * m))]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [ans, ans + 1, ans - 1, ans + 2]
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
                    {"stepNumber": 1, "title": "Sum of squares condition",
                     "bodyLatex": f"$\\operatorname{{tr}}(A^T A) = \\sum a_{{ij}}^2 = {target}$; enumerating all ${k}^6 = {k ** 6}$ matrices gives ${ans}$ such matrices."},
                ],
                "verification_note": f"sympy: count of matrices with sum of squares = {target} is {ans}.",
            },
        }
