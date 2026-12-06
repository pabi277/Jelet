"""M02 · Determinants — SymPy-verified procedural generators.

3×3 determinant, a cofactor/minor, Cramer's-rule solution, and a scalar-multiple
determinant. Parameters are listed in the stem in a canonical $a=3$ form.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class M02Det3x3(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_3x3"
    difficulty = "medium"; tags = ["determinants", "3x3"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        b = sp.Integer(rng.choice([1, 2]))
        c = sp.Integer(rng.choice([1, 2]))
        d = sp.Integer(rng.choice([1, 2, 3]))
        e = sp.Integer(rng.choice([1, 2]))
        f = sp.Integer(rng.choice([1, 2, 3]))
        g = sp.Integer(rng.choice([1, 2]))
        h = sp.Integer(rng.choice([1, 2]))
        i = sp.Integer(rng.choice([1, 2, 3]))
        M = sp.Matrix([[a, b, c], [d, e, f], [g, h, i]])
        det = sp.simplify(M.det())
        values = [det, -det, det + 1, det - 1]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For the matrix $\\begin{{pmatrix}} {a} & {b} & {c} \\\\ {d} & {e} & {f} \\\\ "
                f"{g} & {h} & {i} \\end{{pmatrix}}$ with $a={a}$, $b={b}$, $c={c}$, $d={d}$, "
                f"$e={e}$, $f={f}$, $g={g}$, $h={h}$, $i={i}$, the determinant is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Expand a 3×3 determinant along the first row: $a(ei-fh)-b(di-fg)+c(dh-eg)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Cofactor expansion",
                     "bodyLatex": f"$\\det = a(ei-fh)-b(di-fg)+c(dh-eg) = {latex_expr(det)}$."},
                ],
                "verification_note": f"sympy: det(3x3) = {det}.",
            },
        }


class M02CofactorMinor(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "cofactor_minor"
    difficulty = "medium"; tags = ["determinants", "cofactor"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        b = sp.Integer(rng.choice([1, 2]))
        c = sp.Integer(rng.choice([1, 2]))
        d = sp.Integer(rng.choice([1, 2]))
        e = sp.Integer(rng.choice([1, 2, 3]))
        f = sp.Integer(rng.choice([1, 2]))
        g = sp.Integer(rng.choice([1, 2]))
        h = sp.Integer(rng.choice([1, 2, 3]))
        i = sp.Integer(rng.choice([1, 2]))
        # cofactor C_11 = (+1) * det of [[e,f],[h,i]] = ei - fh
        cof = sp.simplify(e * i - f * h)
        values = [cof, -cof, cof + 1, e * h - f * i]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [cof, cof + 1, cof - 1, cof + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For $A=\\begin{{pmatrix}} {a} & {b} & {c} \\\\ {d} & {e} & {f} \\\\ {g} & {h} & "
                f"{i} \\end{{pmatrix}}$ with $a={a}$, $b={b}$, $c={c}$, $d={d}$, $e={e}$, "
                f"$f={f}$, $g={g}$, $h={h}$, $i={i}$, the cofactor $C_{{11}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$C_{11}=(-1)^{1+1}\\det\\begin{pmatrix}e&f\\\\h&i\\end{pmatrix}=ei-fh$.",
                "steps": [
                    {"stepNumber": 1, "title": "Minor M_11",
                     "bodyLatex": f"$M_{{11}} = \\det\\begin{{pmatrix}} {e} & {f} \\\\ {h} & {i} \\end{{pmatrix}} = {e}\\cdot{i} - {f}\\cdot{h} = {latex_expr(cof)}$."},
                ],
                "verification_note": f"sympy: C11 = e*i - f*h = {cof}.",
            },
        }


class M02CramersX(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "cramers_x"
    difficulty = "medium"; tags = ["determinants", "cramers-rule"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4]))
        b = sp.Integer(rng.choice([1, 2]))
        c = sp.Integer(rng.choice([1, 2, 3]))
        d = sp.Integer(rng.choice([1, 2]))
        e = sp.Integer(rng.choice([2, 3, 4]))
        f = sp.Integer(rng.choice([1, 2]))
        det = sp.simplify(a * d - b * c)
        if det == 0:
            raise AssertionError("cramers: singular")
        x = sp.simplify((e * d - b * f) / det)
        values = [x, -x, (e * d + b * f) / det, (e * c - b * f) / det]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [x, x + 1, x - 1, x + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For the system $ax+by=e$, $cx+dy=f$ with $a={a}$, $b={b}$, $c={c}$, "
                f"$d={d}$, $e={e}$, $f={f}$, the value of $x$ by Cramer's rule is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Cramer's rule: $x=\\dfrac{\\det\\begin{pmatrix}e&b\\\\f&d\\end{pmatrix}}{\\det\\begin{pmatrix}a&b\\\\c&d\\end{pmatrix}}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Denominator determinant",
                     "bodyLatex": f"$\\det = a d - b c = {a}\\cdot{d} - {b}\\cdot{c} = {latex_expr(det)}$."},
                    {"stepNumber": 2, "title": "Numerator determinant",
                     "bodyLatex": f"$x = \\frac{{e d - b f}}{{\\det}} = \\frac{{{e}\\cdot{d} - {b}\\cdot{f}}}{{{latex_expr(det)}}} = {latex_expr(x)}$."},
                ],
                "verification_note": f"sympy: x = (e*d - b*f)/det = {x}.",
            },
        }


class M02DetScale(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_scale"
    difficulty = "easy"; tags = ["determinants", "scalar-multiple"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3]))
        b = sp.Integer(rng.choice([1, 2]))
        c = sp.Integer(rng.choice([1, 2]))
        d = sp.Integer(rng.choice([3, 4]))
        k = sp.Integer(rng.choice([2, 3]))
        detA = sp.simplify(a * d - b * c)
        detkA = sp.simplify((k ** 2) * detA)
        values = [detkA, k * detA, detA, (k ** 2) * detA + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [detkA, detkA + 1, detkA - 1, detkA + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $A=\\begin{{pmatrix}} {a} & {b} \\\\ {c} & {d} \\end{{pmatrix}}$ with "
                f"$a={a}$, $b={b}$, $c={c}$, $d={d}$, and $k={k}$, then $\\det(kA)$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For an $n\\times n$ matrix, $\\det(kA)=k^n\\det A$; here $n=2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the scalar rule",
                     "bodyLatex": f"$\\det(kA) = k^2 \\det A = {k}^2 \\cdot ({a}\\cdot{d} - {b}\\cdot{c}) = {latex_expr(detkA)}$."},
                ],
                "verification_note": f"sympy: det(kA) = k^2*detA = {detkA}.",
            },
        }


# Phase 20: all helpers below are local to the new templates. Baseline stays frozen.
def _pm(rows):
    return r"\begin{pmatrix}" + r" \\ ".join(
        " & ".join(latex_expr(v) for v in row) for row in rows) + r"\end{pmatrix}"


def _p(value):
    return r"\left(" + latex_expr(value) + r"\right)"


def _params(**values):
    return ", ".join(f"${k}={latex_expr(v)}$" for k, v in values.items())


def _ints(rng, n=3):
    return [sp.Integer(rng.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6])) for _ in range(n)]


def _expand3(matrix):
    """First-row expansion with the actual minors, signs and numbers shown."""
    terms = [matrix.minor_submatrix(0, j).det() for j in range(3)]
    return (f"{_p(matrix[0, 0])}{_p(terms[0])}"
            f"-{_p(matrix[0, 1])}{_p(terms[1])}"
            f"+{_p(matrix[0, 2])}{_p(terms[2])}={latex_expr(matrix.det())}")


def _question(rng, ans, stem, concept, steps, wrong=None):
    ans = sp.simplify(ans)
    values = [ans] + list(wrong if wrong is not None else [-ans, ans + 1, ans - 1])
    values = [sp.sympify(v) for v in values]
    if len({sp.simplify(v) for v in values}) < 4:
        values = [ans, ans + 1, ans - 1, ans + 2]
    options, correct = build_options(rng, values, [0])
    return {"stem": stem, "options": options, "correct_letters": correct,
            "solution": {"conceptSummary": concept,
                         "steps": [{"stepNumber": i, "title": title, "bodyLatex": body}
                                   for i, (title, body) in enumerate(steps, 1)],
                         "verification_note": f"sympy: independently computed value = {ans}."}}


class M02InfiniteParams(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_infinite_params"
    difficulty = "medium"; tags = ["determinants", "consistency"]

    def make(self, rng):
        a, b, c, d, u, v = _ints(rng, 6)
        if a == c or b + d == 0 or u + v == 0:
            raise AssertionError("independent first two rows and nonzero missing values")
        lam, mu = b + d, u + v
        return _question(rng, lam + 2*mu,
            r"For $x+ay+bz=u$, $x+cy+dz=v$, $2x+(a+c)y+\lambda z=\mu$, "
            + _params(a=a,b=b,c=c,d=d,u=u,v=v)
            + r", choose $\lambda,\mu$ so there are infinitely many solutions. Find $\lambda+2\mu$.",
            "A rank-two coefficient matrix gives infinitely many solutions exactly when the augmented row obeys the same dependence.",
            [("Find the row dependence", f"$R_3-R_1-R_2=(0,0,\\lambda-{_p(lam)})$. "
              f"The first two rows are independent since $c-a={latex_expr(c-a)}\\ne0$."),
             ("Match both sides", f"$\\lambda={latex_expr(lam)},\\quad \\mu={latex_expr(u)}+{_p(v)}={latex_expr(mu)}$. "
              f"Thus $\\lambda+2\\mu={latex_expr(lam+2*mu)}$.")])


class M02InconsistentParam(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_inconsistent_param"
    difficulty = "medium"; tags = ["determinants", "inconsistency"]

    def make(self, rng):
        a,b,c,d,u,v,w = _ints(rng,7)
        if a == c or w == u+v or b+d == 0:
            raise AssertionError("need rank-two singular case and contradictory constants")
        return _question(rng, b+d,
            r"The equations $x+ay+bz=u$, $x+cy+dz=v$, $2x+(a+c)y+tz=w$ have no solution. "
            + _params(a=a,b=b,c=c,d=d,u=u,v=v,w=w) + ". Find $t$.",
            r"Inconsistency requires $\det A=0$ and a contradiction in the augmented equations.",
            [("Locate the singular case", f"$\\det A=(c-a)(t-b-d)={_p(c-a)}(t-{_p(b+d)})$. "
              f"Hence only $t={latex_expr(b+d)}$ can fail to have a unique solution."),
             ("Check inconsistency", f"At that value, $R_3-R_1-R_2$ gives "
              f"$0=w-u-v={latex_expr(w-u-v)}$, a contradiction.")])


class M02UniqueCount(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_unique_count"
    difficulty = "medium"; tags = ["determinants", "unique-solution"]

    def make(self, rng):
        n = rng.randint(4,12); a,b = rng.sample(list(range(1,n+4)),2)
        ans = sp.Integer(sum(t not in (a,b) for t in range(1,n+1)))
        # All choices count members of the same n-element candidate set.
        wrong = [sp.Integer(j) for j in (n, n-1, n-2, n-3) if j != ans]
        return _question(rng, ans,
            r"Let $A(t)=\begin{pmatrix}t-a&1&2\\0&t-b&1\\0&0&3\end{pmatrix}$. "
            + _params(a=a,b=b,n=n)
            + r". How many integers $t\in\{1,\ldots,n\}$ make $A(t)X=(1,2,3)^T$ have a unique solution?",
            r"A square linear system has a unique solution iff its coefficient determinant is nonzero.",
            [("Use triangularity", f"$\\det A(t)=3(t-{a})(t-{b})$. The singular parameters are ${a},{b}$."),
             ("Count only parameters in the set", f"Of the ${n}$ allowed integers, "
              f"${n-int(ans)}$ are singular, leaving ${n}-{n-int(ans)}={ans}$.")],
            wrong[:3])


class M02HomogeneousRoot(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_homogeneous_root"
    difficulty = "medium"; tags = ["determinants", "homogeneous"]

    def make(self, rng):
        a,b,c = map(sp.Integer,rng.sample(list(range(-6,8)),3))
        return _question(rng, max(a,b,c),
            r"For $A(t)=\begin{pmatrix}t-a&1&1\\t-a&t-b+1&2\\2(t-a)&t-b+2&t-c+3\end{pmatrix}$, "
            + _params(a=a,b=b,c=c) + r", find the largest real $t$ for which $A(t)X=0$ has a nonzero solution.",
            r"A homogeneous square system has nontrivial solutions exactly when its determinant vanishes.",
            [("Reduce without changing determinant", r"Apply $R_2\gets R_2-R_1$, $R_3\gets R_3-2R_1$, then $R_3\gets R_3-R_2$. "
              + f"The diagonal becomes $t-{_p(a)},t-{_p(b)},t-{_p(c)}$."),
             ("Solve the factored determinant", f"$\\det A=(t-{_p(a)})(t-{_p(b)})(t-{_p(c)})=0$. "
              f"The largest root is ${latex_expr(max(a,b,c))}$.")],
            [min(a,b,c), sorted([a,b,c])[1], max(a,b,c)+1])


class M02NullRatio(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_null_ratio"
    difficulty = "medium"; tags = ["determinants", "nullspace"]

    def make(self, rng):
        a,b,c = _ints(rng); ans=sp.simplify(a*c-b)
        if ans == 0: raise AssertionError("nonzero ratio")
        return _question(rng, ans,
            r"A nonzero triple satisfies $x+ay+bz=0$, $y+cz=0$, "
            r"$x+(a+1)y+(b+c)z=0$. " + _params(a=a,b=b,c=c) + r". Find $x/z$.",
            "Use two independent equations; the third is their sum.",
            [("Express the null vector", f"$y={latex_expr(-c)}z$, so $x=-ay-bz=({latex_expr(a*c)}-{_p(b)})z={latex_expr(ans)}z$."),
             ("Justify division", f"If $z=0$, then $y=x=0$, contrary to the hypothesis. Hence $x/z={latex_expr(ans)}$.")],
            [a*c+b, b-a*c, a+c-b])


class M02IntegerSolutions(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_integer_solutions"
    difficulty = "hard"; tags = ["determinants", "integer-solutions"]

    def make(self, rng):
        a,b = _ints(rng,2); norm=a*a+b*b+1
        m=rng.randint(2,7); L=norm*m*m+rng.randint(0,int(norm)-1)
        bound=sp.floor(sp.sqrt(sp.Rational(L,norm))); ans=2*bound+1
        return _question(rng, ans,
            r"Count integer triples solving $x-az=0$, $y-bz=0$, $x+y-(a+b)z=0$ "
            r"and $x^2+y^2+z^2\le L$, where " + _params(a=a,b=b,L=L) + ".",
            "A rank-two homogeneous system has one free parameter; impose the integer norm bound on it.",
            [("Parameterize all solutions", f"$(x,y,z)=({a}k,{b}k,k)$ for $k\\in\\mathbb Z$. "
              f"Then $x^2+y^2+z^2={norm}k^2$."),
             ("Count both signs and zero", f"$|k|\\le\\left\\lfloor\\sqrt{{{latex_expr(sp.Rational(L,norm))}}}\\right\\rfloor={bound}$. "
              f"There are $2\\cdot{bound}+1={ans}$ triples.")], [2*bound, bound+1, 2*bound-1])


class M02Vandermonde(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_vandermonde"
    difficulty = "medium"; tags = ["determinants", "vandermonde"]

    def make(self, rng):
        a,b,c = map(sp.Integer,rng.sample(list(range(-5,9)),3))
        A=sp.Matrix([[1,a,a*a],[1,b,b*b],[1,c,c*c]])
        return _question(rng, A.det(),
            r"Evaluate $\det\begin{pmatrix}1&a&a^2\\1&b&b^2\\1&c&c^2\end{pmatrix}$ for " + _params(a=a,b=b,c=c) + ".",
            r"The three-row Vandermonde determinant is $(b-a)(c-a)(c-b)$.",
            [("Subtract the first row", f"Factor $b-a={latex_expr(b-a)}$ from row 2 and $c-a={latex_expr(c-a)}$ from row 3."),
             ("Finish the remaining minor", f"$D={_p(b-a)}{_p(c-a)}{_p(c-b)}={latex_expr(A.det())}$.")],
            [-A.det(), (b-a)*(c-a), (b-a)*(c-b)])


class M02RankOne(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_rank_one"
    difficulty = "medium"; tags = ["determinants", "row-operations"]

    def make(self, rng):
        a,b,c,s = _ints(rng,4)
        A=s*sp.eye(3)+sp.ones(3,1)*sp.Matrix([[a,b,c]])
        if A.det()==0 or a+b+c==0: raise AssertionError("nontrivial update")
        return _question(rng,A.det(),
            r"For $A=\begin{pmatrix}s+a&b&c\\a&s+b&c\\a&b&s+c\end{pmatrix}$, "
            + _params(a=a,b=b,c=c,s=s) + r", calculate $\det A$.",
            r"For $sI+uv^T$ in order three, the determinant is $s^2(s+v^Tu)$.",
            [("Combine the rank-one contribution", f"$a+b+c={latex_expr(a+b+c)}$, so $s+a+b+c={latex_expr(s+a+b+c)}$."),
             ("Evaluate the determinant", f"$D=s^2(s+a+b+c)={_p(s)}^2{_p(s+a+b+c)}={latex_expr(A.det())}$.")],
            [s*(s+a+b+c), s**3, s**2*(s-a-b-c)])


class M02Circulant(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_circulant"
    difficulty = "medium"; tags = ["determinants", "cyclic"]

    def make(self,rng):
        a,b,c=_ints(rng); A=sp.Matrix([[a,b,c],[c,a,b],[b,c,a]])
        if A.det()==0: raise AssertionError("nonzero cyclic determinant")
        return _question(rng,A.det(),
            r"Evaluate $\det\begin{pmatrix}a&b&c\\c&a&b\\b&c&a\end{pmatrix}$ when " + _params(a=a,b=b,c=c) + ".",
            r"A cyclic determinant factors as $(a+b+c)(a^2+b^2+c^2-ab-bc-ca)$.",
            [("Expand with signed minors", "$D="+_expand3(A)+"$."),
             ("Factor check", f"$a+b+c={latex_expr(a+b+c)}$, and the second factor is "
              f"${latex_expr(a*a+b*b+c*c-a*b-b*c-c*a)}$, giving ${latex_expr(A.det())}$.")])


class M02PolynomialCoeff(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_polynomial_coeff"
    difficulty = "medium"; tags = ["determinants", "polynomial"]

    def make(self,rng):
        a,b,c,d=_ints(rng,4); x=sp.Symbol('x')
        A=sp.Matrix([[x+a,1,0],[b,x+c,1],[0,d,x*x+1]])
        poly=sp.expand(A.det()); ans=poly.coeff(x,2)
        if ans==0: raise AssertionError("nonzero coefficient")
        return _question(rng,ans,
            r"Let $D(x)=\det\begin{pmatrix}x+a&1&0\\b&x+c&1\\0&d&x^2+1\end{pmatrix}$. "
            + _params(a=a,b=b,c=c,d=d) + r". Find the coefficient of $x^2$ in $D(x)$.",
            "Expand the determinant as a polynomial before collecting the requested coefficient.",
            [("Expand along the first row", r"$D(x)=(x+a)((x+c)(x^2+1)-d)-b(x^2+1)$."),
             ("Collect powers", f"$D(x)={latex_expr(poly)}$. The coefficient of $x^2$ is ${latex_expr(ans)}$.")],
            [a*c-b, a*c+b+1, a+c-d])


class M02LinearitySum(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_linearity_sum"
    difficulty = "medium"; tags = ["determinants", "linearity"]

    def make(self,rng):
        a,b,c,d=_ints(rng,4); n=sp.Integer(rng.randint(3,10))
        r=sp.Symbol('r',integer=True); A=sp.Matrix([[r,a,b],[r*r,c,d],[1,1,1]])
        ans=sp.summation(A.det(),(r,1,n))
        if ans==0 or a==b or c==d: raise AssertionError("both variable terms must contribute")
        S1=n*(n+1)/2; S2=n*(n+1)*(2*n+1)/6
        return _question(rng,ans,
            r"For $D_r=\det\begin{pmatrix}r&a&b\\r^2&c&d\\1&1&1\end{pmatrix}$, "
            +_params(a=a,b=b,c=c,d=d,n=n)+r", compute $\sum_{r=1}^{n}D_r$.",
            "Linearity allows a finite sum of determinant polynomials to be evaluated termwise.",
            [("Expand once", f"$D_r={latex_expr(sp.expand(A.det()))}$; "
              f"$\\sum r={S1}$ and $\\sum r^2={S2}$."),
             ("Sum all three terms", f"$S={_p(b-a)}{_p(S2)}+{_p(c-d)}{_p(S1)}+{_p(n)}{_p(a*d-b*c)}={latex_expr(ans)}$.")])


class M02RowTransform(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_row_transform"
    difficulty = "easy"; tags = ["determinants", "elementary-properties"]

    def make(self,rng):
        d,k,h=_ints(rng)
        if abs(k)==1: raise AssertionError("nonunit row scaling")
        ans=sp.simplify(-k*d)
        return _question(rng,ans,
            r"A real $3\times3$ matrix has $\det A=d$. In order, swap rows 1 and 3, "
            r"multiply row 2 by $k$, then add $h$ times the current row 2 to row 1. "
            +_params(d=d,k=k,h=h)+r". What is the final determinant?",
            "One row swap negates the determinant; scaling a single row multiplies it; adding a multiple of another row preserves it.",
            [("Track each operation", f"$d={latex_expr(d)}\\longmapsto {latex_expr(-d)}"
              f"\\longmapsto {_p(k)}{_p(-d)}={latex_expr(ans)}\\longmapsto {latex_expr(ans)}$.")],
            [k*d,k**3*d,-d])


class M02CofactorSum(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_cofactor_sum"
    difficulty = "medium"; tags = ["determinants", "cofactors"]

    def make(self,rng):
        a,b,c,u,v,w=_ints(rng,6)
        A=sp.Matrix([[a,b,c],[1,2,3],[2,1,1]])
        cof=[A.cofactor(0,j) for j in range(3)]; ans=sp.Matrix([[u,v,w]])*sp.Matrix(cof); ans=ans[0]
        if ans==0: raise AssertionError("nonzero weighted sum")
        return _question(rng,ans,
            r"Let $C_{1j}$ be the cofactors in row 1 of $A=\begin{pmatrix}a&b&c\\1&2&3\\2&1&1\end{pmatrix}$. "
            +_params(a=a,b=b,c=c,u=u,v=v,w=w)+r". Evaluate $uC_{11}+vC_{12}+wC_{13}$.",
            "A weighted row-cofactor sum is the determinant after replacing that row by the weights.",
            [("Compute the signed cofactors", f"$(C_{{11}},C_{{12}},C_{{13}})=({cof[0]},{cof[1]},{cof[2]})$."),
             ("Apply the weights", f"$S={_p(u)}{_p(cof[0])}+{_p(v)}{_p(cof[1])}+{_p(w)}{_p(cof[2])}={latex_expr(ans)}$.")])


class M02AdjugateProduct(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_adjugate_product"
    difficulty = "hard"; tags = ["determinants", "adjugate"]

    def make(self,rng):
        d,e,k=_ints(rng)
        if abs(d)==1 or abs(e)==1 or abs(k)==1: raise AssertionError("nonunit factors")
        ans=sp.simplify(k**3*d*d/e)
        return _question(rng,ans,
            r"Invertible real $3\times3$ matrices satisfy $\det A=d$ and $\det B=e$. "
            +_params(d=d,e=e,k=k)+r". Evaluate $\det(k\,\operatorname{adj}(A)B^{-1})$.",
            r"In order three, $\det(\operatorname{adj}A)=(\det A)^2$; determinants multiply and $\det B^{-1}=1/\det B$.",
            [("Evaluate each determinant factor", f"$\\det(kI)={_p(k)}^3={latex_expr(k**3)}$, "
              f"$\\det(\\operatorname{{adj}}A)={_p(d)}^2={latex_expr(d*d)}$, "
              f"$\\det B^{{-1}}={latex_expr(1/e)}$."),
             ("Multiply", f"$D={_p(k**3)}{_p(d*d)}{_p(1/e)}={latex_expr(ans)}$.")],
            [k*d*d/e,k**3*d/e,k**3*d*d*e])


class M02PowerPolynomial(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_power_polynomial"
    difficulty = "medium"; tags = ["determinants", "matrix-powers"]

    def make(self,rng):
        a,b=map(sp.Integer,[rng.choice([-3,-2,2,3]) for _ in range(2)])
        c=sp.Integer(rng.choice([-2,-1,1,2,3])); n=sp.Integer(rng.randint(2,4))
        if a*b==0 or (a-c)*(b-c)==0 or abs(a*b)==1: raise AssertionError("nontrivial product")
        A=sp.Matrix([[a,1],[0,b]]); ans=sp.simplify((A**n-c*A**(n-1)).det())
        return _question(rng,ans,
            r"For $A=\begin{pmatrix}a&1\\0&b\end{pmatrix}$, " +_params(a=a,b=b,c=c,n=n)
            +r", find $\det(A^n-cA^{n-1})$.",
            r"Factor $A^{n-1}(A-cI)$ before taking determinants.",
            [("Compute the two small determinants", f"$\\det A={latex_expr(a*b)}$, "
              f"$\\det(A-cI)={_p(a-c)}{_p(b-c)}={latex_expr((a-c)*(b-c))}$."),
             ("Use multiplicativity", f"$D={_p(a*b)}^{{{n-1}}}{_p((a-c)*(b-c))}={latex_expr(ans)}$.")],
            [(a*b)**n, (a*b)**(n-1)*((a-c)+(b-c)), (a*b)**(n-2)*(a-c)*(b-c)])


class M02Gram(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_gram"
    difficulty = "medium"; tags = ["determinants", "gram"]

    def make(self,rng):
        a,b,c=_ints(rng); V=sp.Matrix([[1,a,0],[0,1,b],[c,0,1]])
        if abs(V.det())<=1: raise AssertionError("nontrivial independent vectors")
        ans=(V*V.T).det()
        return _question(rng,ans,
            r"Vectors $u=(1,a,0)$, $v=(0,1,b)$, $w=(c,0,1)$ form the Gram matrix "
            r"$G=(v_i\cdot v_j)_{i,j=1}^{3}$, where $(v_1,v_2,v_3)=(u,v,w)$. "
            +_params(a=a,b=b,c=c)+r". Find $\det G$.",
            r"For row vectors assembled into $V$, $G=VV^T$, hence $\det G=(\det V)^2$.",
            [("Evaluate the vector determinant", f"$\\det V=1+abc=1+{_p(a*b*c)}={latex_expr(V.det())}$."),
             ("Square", f"$\\det G={_p(V.det())}^2={latex_expr(ans)}$.")],
            [(abs(V.det())-1)**2, (abs(V.det())+1)**2, (abs(V.det())+2)**2])


class M02TrigRange(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_trig_range"
    difficulty = "medium"; tags = ["determinants", "trigonometric"]

    def make(self,rng):
        a,b,c=_ints(rng); s=sp.Integer(rng.randint(2,5))
        ans=sp.simplify(s**2*(s+a+b+abs(c)))
        if ans==0: raise AssertionError("nonzero maximum")
        return _question(rng,ans,
            r"For real $\theta$, let $D(\theta)=\det\begin{pmatrix}s+a&b&c\sin\theta\\a&s+b&c\sin\theta\\a&b&s+c\sin\theta\end{pmatrix}$. "
            +_params(a=a,b=b,c=c,s=s)+r". What is the maximum of $D(\theta)$?",
            r"Reduce the rank-one update to a linear function of $\sin\theta$, whose range is $[-1,1]$.",
            [("Simplify determinant", f"$D(\\theta)={latex_expr(s*s*(s+a+b))}+{_p(s*s*c)}\\sin\\theta$."),
             ("Maximize the sine contribution", f"$D_{{\\max}}={_p(s*s*(s+a+b))}+{_p(abs(s*s*c))}={latex_expr(ans)}$.")])


class M02TrigRoots(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_trig_roots"
    difficulty = "medium"; tags = ["determinants", "homogeneous", "trigonometric"]

    def make(self,rng):
        m=sp.Integer(rng.randint(1,6)); a=sp.Integer(rng.randint(2,7)); b=sp.Integer(rng.randint(2,7))
        # det A = a*b*(sin(m theta)-1/2); both other pivots are nonzero.
        ans=sp.Integer(2*m)
        return _question(rng,ans,
            r"Let $A(\theta)=\begin{pmatrix}2\sin(m\theta)-1&1&0\\0&a&1\\0&0&b\end{pmatrix}$. "
            +_params(a=a,b=b,m=m)+r". How many distinct $\theta\in[0,2\pi)$ make $A(\theta)X=0$ have a nonzero solution?",
            r"Singularity gives a sine equation, with two solutions per full period.",
            [("Set the determinant to zero", f"$\\det A={latex_expr(a*b)}(2\\sin({m}\\theta)-1)=0$, "
              f"so $\\sin({m}\\theta)=1/2$."),
             ("Count complete periods", f"For $0\\le {m}\\theta< {2*m}\\pi$ there are ${m}$ full periods, "
              f"each with two roots. Total: $2\\cdot{m}={ans}$.")], [m,4*m,2*m+1])


class M02Logarithms(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_logarithms"
    difficulty = "medium"; tags = ["determinants", "logarithms"]

    def make(self,rng):
        b=sp.Integer(rng.randint(2,7)); p,q,r,s=_ints(rng,4)
        A=sp.Matrix([[1,p,q],[1,r,s],[1,p+1,q+2]])
        if A.det()==0: raise AssertionError("perturbed rows must remain independent")
        return _question(rng,A.det(),
            r"Using logarithms to base $b$, evaluate $\det\begin{pmatrix}1&\log_b(b^p)&\log_b(b^q)\\1&\log_b(b^r)&\log_b(b^s)\\1&p+1&q+2\end{pmatrix}$ for "
            +_params(b=b,p=p,q=q,r=r,s=s)+".",
            r"Use $\log_b(b^t)=t$ for $b>0$, $b\ne1$, then subtract the first row.",
            [("Reduce logarithms and rows", f"$R_2-R_1=(0,{latex_expr(r-p)},{latex_expr(s-q)})$, $R_3-R_1=(0,1,2)$."),
             ("Evaluate the remaining minor", f"$D=2{_p(r-p)}-{_p(s-q)}={latex_expr(A.det())}$.")])


class M02RankParameter(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_rank_parameter"
    difficulty = "medium"; tags = ["determinants", "rank", "minors"]

    def make(self,rng):
        case=rng.randint(0,2)
        a,b,c,d,k=_ints(rng,5); t=sp.Integer([0,k,k+1][case])
        A=sp.Matrix([[1,a,b],[c,a*c+t,b*c],[d,a*d,b*d+t*(t-k)]])
        rank=sp.Integer(A.rank())
        return _question(rng,rank,
            r"Find the rank of $A=\begin{pmatrix}1&a&b\\c&ac+t&bc\\d&ad&bd+t(t-k)\end{pmatrix}$ when "
            +_params(a=a,b=b,c=c,d=d,k=k,t=t)+".",
            "Use row reduction to identify nonzero pivots; all options are possible ranks for a 3×3 matrix.",
            [("Clear the first column", f"$R_2\\gets R_2-cR_1$, $R_3\\gets R_3-dR_1$ give "
              f"${_pm([[1,a,b],[0,t,0],[0,0,t*(t-k)]])}$."),
             ("Count pivots", f"The diagonal entries are $1,{latex_expr(t)},{latex_expr(t*(t-k))}$, "
              f"of which ${rank}$ are nonzero. Rank $={rank}$.")],
            [sp.Integer(v) for v in range(4) if v!=rank])


class M02SymmetricCofactor(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_symmetric_cofactor"
    difficulty = "hard"; tags = ["determinants", "cofactor-identity"]

    def make(self,rng):
        a,b,c,f,g,h=_ints(rng,6); A=sp.Matrix([[a,h,g],[h,b,f],[g,f,c]])
        B=A.cofactor(1,1); C=A.cofactor(2,2); F=A.cofactor(1,2); ans=sp.simplify((B*C-F*F)/A.det()) if A.det()!=0 else None
        if ans is None: raise AssertionError("nonzero denominator determinant")
        return _question(rng,ans,
            r"Let $\Delta=\det\begin{pmatrix}a&h&g\\h&b&f\\g&f&c\end{pmatrix}$ and let $B,C,F$ be the cofactors at $(2,2),(3,3),(2,3)$. "
            +_params(a=a,b=b,c=c,f=f,g=g,h=h)+r". Evaluate $(BC-F^2)/\Delta$.",
            r"The complementary-minor identity gives $BC-F^2=a\Delta$.",
            [("Calculate the three cofactors", f"$B=ac-g^2={latex_expr(B)}$, $C=ab-h^2={latex_expr(C)}$, "
              f"$F=gh-af={latex_expr(F)}$."),
             ("Evaluate the ratio", f"$\\Delta={latex_expr(A.det())}$, so "
              f"$\\frac{{{_p(B)}{_p(C)}-{_p(F)}^2}}{{{latex_expr(A.det())}}}={latex_expr(ans)}$.")],
            [a*a,b,c])


class M02BorderedFactor(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_bordered_factor"
    difficulty = "hard"; tags = ["determinants", "bordered"]

    def make(self,rng):
        # b=-a(p+q)/2, c=a*p*q makes the quadratic roots p,q exactly.
        a=sp.Integer(2*rng.randint(1,4)); p,q=map(sp.Integer,rng.sample(list(range(-6,7)),2))
        b=-a*(p+q)/2; c=a*p*q; t=sp.Symbol('t')
        A=sp.Matrix([[a,b,a*t+b],[b,c,b*t+c],[a*t+b,b*t+c,0]])
        if a*c-b*b==0: raise AssertionError("exclude identically singular base minor")
        roots=sp.solve(A.det(),t); ans=max(roots)
        return _question(rng,ans,
            r"For $D(t)=\det\begin{pmatrix}a&b&at+b\\b&c&bt+c\\at+b&bt+c&0\end{pmatrix}$, "
            +_params(a=a,b=b,c=c)+r", find the larger real root of $D(t)=0$.",
            r"Subtracting $tR_1+R_2$ from row 3 factors the bordered determinant.",
            [("Factor the determinant", r"$D(t)=-(ac-b^2)(at^2+2bt+c)$, so here "
              + f"$D(t)={latex_expr(sp.factor(A.det()))}$."),
             ("Solve the remaining quadratic", f"The two roots are ${latex_expr(min(roots))}$ and ${latex_expr(max(roots))}$. "
              f"The larger is ${latex_expr(ans)}$.")], [min(roots),max(roots)+1,min(roots)-1])


class M02FloorInterval(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_floor_interval"
    difficulty = "medium"; tags = ["determinants", "floor"]

    def make(self,rng):
        a,b,c=_ints(rng); k=sp.Integer(rng.randint(-5,8)); N=sp.simplify(c*(k-a*b))
        return _question(rng,k+1,
            r"Let $D(x)=\det\begin{pmatrix}\lfloor x\rfloor&a&0\\b&1&0\\0&0&c\end{pmatrix}$. "
            +_params(a=a,b=b,c=c,N=N)+r". The real solutions of $D(x)=N$ form $[L,U)$. Find $U$.",
            r"Solve for the integer $\lfloor x\rfloor$ first, then use $\lfloor x\rfloor=k\iff k\le x<k+1$.",
            [("Evaluate the block determinant", f"$D(x)={_p(c)}(\\lfloor x\\rfloor-{_p(a*b)})={latex_expr(N)}$, "
              f"so $\\lfloor x\\rfloor={latex_expr(k)}$."),
             ("Read the endpoint", f"$x\\in[{latex_expr(k)},{latex_expr(k+1)})$, hence $U={latex_expr(k+1)}$.")],
            [k,k+2,k-1])


class M02FactorMultiplicity(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_factor_multiplicity"
    difficulty = "medium"; tags = ["determinants", "polynomial-factor"]

    def make(self,rng):
        m=sp.Integer(rng.randint(1,5)); a,b,c,e=_ints(rng,4); x=sp.Symbol('x')
        A=sp.Matrix([[1,b,c],[1,b+x-a,c],[1,b,c+e*(x-a)**m]])
        multiplicity=sp.Integer(m+1)
        assert sp.expand(A.det()-e*(x-a)**(m+1))==0
        question = _question(rng,multiplicity,
            r"For $D(x)=\det\begin{pmatrix}1&b&c\\1&b+x-a&c\\1&b&c+e(x-a)^m\end{pmatrix}$, "
            +_params(a=a,b=b,c=c,e=e,m=m)+r", find the exact multiplicity of the root $x=a$.",
            "Subtract the first row from the other two, then factor the resulting diagonal entries.",
            [("Separate the vanishing factors", f"$D(x)=(x-{_p(a)})\\,{_p(e)}(x-{_p(a)})^{{{m}}}"
              f"={_p(e)}(x-{_p(a)})^{{{m+1}}}$."),
             ("Check exactness", f"Since $e={latex_expr(e)}\\ne0$, the exact multiplicity is ${multiplicity}$.")],
            [m,m+2,m+3])
        # Only m changes the multiplicity calculation. Do not spend the four
        # slots on repeated exponents disguised by a shifted root or multiplier.
        question["dedup_key"] = str(m)
        return question


class M02SkewShift(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_skew_shift"
    difficulty = "medium"; tags = ["determinants", "skew-symmetric"]

    def make(self,rng):
        a,b,c,t=_ints(rng,4); S=sp.Matrix([[0,a,b],[-a,0,c],[-b,-c,0]])
        A=t*sp.eye(3)+S; ans=A.det()
        return _question(rng,ans,
            r"Given $S=\begin{pmatrix}0&a&b\\-a&0&c\\-b&-c&0\end{pmatrix}$ and "
            +_params(a=a,b=b,c=c,t=t)+r", evaluate $\det(tI_3+S)$.",
            r"An odd-order skew-symmetric determinant is zero, but a nonzero diagonal shift gives $t(t^2+a^2+b^2+c^2)$.",
            [("Expand the shifted determinant", "$D="+_expand3(A)+"$."),
             ("Group paired terms", f"$D={_p(t)}\\left({_p(t)}^2+{_p(a)}^2+{_p(b)}^2+{_p(c)}^2\\right)={latex_expr(ans)}$.")],
            [t**3,-ans,t*(a*a+b*b+c*c)])


class M02LinearMaps(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_linear_maps"
    difficulty = "medium"; tags = ["determinants", "linear-map"]

    def make(self,rng):
        a,b,c,d,e,f=_ints(rng,6); P=sp.Matrix([[a,1,0],[0,b,1],[0,0,c]]); Q=sp.Matrix([[d,1,0],[1,e,1],[0,0,f]])
        if Q.det()==0: raise AssertionError("invertible image matrix")
        ans=(Q*P.inv()).det()
        return _question(rng,ans,
            r"A linear map $T$ on $\mathbb R^3$ sends $(a,0,0)$ to $(d,1,0)$, "
            r"$(1,b,0)$ to $(1,e,0)$, and $(0,1,c)$ to $(0,1,f)$. "
            +_params(a=a,b=b,c=c,d=d,e=e,f=f)+r". Find the determinant of its standard matrix.",
            r"Place input and output vectors in columns: $AP=Q$, so $\det A=\det Q/\det P$.",
            [("Evaluate both basis determinants", f"$\\det P=abc={latex_expr(P.det())}$; "
              f"$\\det Q=f(de-1)={latex_expr(Q.det())}$."),
             ("Divide", f"$\\det A=\\frac{{{latex_expr(Q.det())}}}{{{latex_expr(P.det())}}}={latex_expr(ans)}$.")],
            [1/ans,Q.det()*P.det(),-ans])


class M02Hermitian(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_hermitian"
    difficulty = "medium"; tags = ["determinants", "complex-entries"]

    def make(self,rng):
        a,b,c,d=_ints(rng,4); A=sp.Matrix([[a,b+sp.I*c,0],[b-sp.I*c,d,1],[0,1,a]])
        ans=sp.simplify(A.det())
        if ans==0: raise AssertionError("nonzero Hermitian determinant")
        return _question(rng,ans,
            r"With $i^2=-1$, evaluate $\det\begin{pmatrix}a&b+ic&0\\b-ic&d&1\\0&1&a\end{pmatrix}$ for "
            +_params(a=a,b=b,c=c,d=d)+".",
            r"Conjugate factors multiply to $(b+ic)(b-ic)=b^2+c^2$.",
            [("Expand and combine conjugates", r"$D=a(ad-1)-a(b^2+c^2)$."),
             ("Substitute", f"$D={_p(a)}{_p(a*d-1)}-{_p(a)}{_p(b*b+c*c)}={latex_expr(ans)}$.")],
            [a*(a*d-1)-a*(b*b-c*c),-ans,a*(a*d+1)-a*(b*b+c*c)])


class M02DependencyParam(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_dependency_param"
    difficulty = "easy"; tags = ["determinants", "row-dependence"]

    def make(self,rng):
        a,b,c,d=_ints(rng,4); t=sp.Symbol('t')
        A=sp.Matrix([[1,a,b],[1,c,d],[2,a+c,t]])
        if a==c or b+d==0: raise AssertionError("unique nonzero missing entry")
        ans=sp.solve(A.det(),t)[0]
        return _question(rng,ans,
            r"Find the real $t$ that makes $\det\begin{pmatrix}1&a&b\\1&c&d\\2&a+c&t\end{pmatrix}=0$, given "
            +_params(a=a,b=b,c=c,d=d)+".",
            "An elementary row operation exposes the only factor that can vanish.",
            [("Remove the dependent part", r"Apply $R_3\gets R_3-R_1-R_2$. "
              +f"Then $D={_p(c-a)}(t-{_p(b+d)})$."),
             ("Use the nonzero minor", f"Since $c-a={latex_expr(c-a)}\\ne0$, $t={latex_expr(ans)}$.")])


class M02RectProduct(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_rect_product"
    difficulty = "medium"; tags = ["determinants", "rectangular-product"]

    def make(self,rng):
        a,b,c,d=_ints(rng,4); A=sp.Matrix([[1,a,0],[0,1,b]]); B=sp.Matrix([[c,0],[1,d],[0,1]])
        C=A*B; ans=C.det()
        if ans==0: raise AssertionError("nonzero product determinant")
        return _question(rng,ans,
            r"Let $A=\begin{pmatrix}1&a&0\\0&1&b\end{pmatrix}$ and $B=\begin{pmatrix}c&0\\1&d\\0&1\end{pmatrix}$. "
            +_params(a=a,b=b,c=c,d=d)+r". Evaluate $\det(AB)$ (the factors themselves are not square).",
            "Form the square product first; the determinant product law does not apply separately to rectangular factors.",
            [("Multiply the two factors", f"$AB={_pm(C.tolist())}$."),
             ("Take its order-two determinant", f"$D={_p(c+a)}{_p(d+b)}-{_p(a*d)}={latex_expr(ans)}$.")],
            [(c+a)*(d+b)+a*d, c*d, -ans])


class M02NonsingularProbability(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_nonsingular_probability"
    difficulty = "hard"; tags = ["determinants", "finite-enumeration"]

    def make(self,rng):
        m=rng.randint(1,4); k=sp.Integer(rng.randint(2,7))
        from itertools import product
        singular=sum(a*d==b*c for a,b,c,d in product(range(m+1),repeat=4))
        total=(m+1)**4; ans=sp.Rational(total-singular,total)
        # Translation is deliberately absent: only scaling preserves singularity.
        return _question(rng,ans,
            r"Each entry of a $2\times2$ matrix is chosen independently and uniformly from "
            r"$\{0,k,2k,\ldots,mk\}$. " +_params(m=m,k=k)+r". What is the probability that its determinant is nonzero?",
            r"Scale out $k$: $ad-bc=0$ is unchanged for the integer coefficient entries $0,\ldots,m$.",
            [("Count singular cases exactly", f"For each $(a,b)\\in\\{{0,\\ldots,{m}\\}}^2$, count $(c,d)$ with $ad=bc$. "
              f"The counts grouped by $a$ are $"
              +", ".join(str(sum(a*d==b*c for b,c,d in product(range(m+1),repeat=3))) for a in range(m+1))
              +f"$, totaling ${singular}$ singular matrices."),
             ("Take the complement", f"There are $({m}+1)^4={total}$ equally likely matrices. "
              f"$P=\\frac{{{total}-{singular}}}{{{total}}}={latex_expr(ans)}$.")],
            [1-ans,ans/2,(total-singular+1)/sp.Integer(total)])


class M02Order2(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_order2"
    difficulty = "easy"; tags = ["determinants", "2x2"]

    def make(self,rng):
        a,b,c,d=_ints(rng,4); A=sp.Matrix([[a,b],[c,d]])
        if A.det()==0: raise AssertionError("nonzero signed determinant")
        return _question(rng,A.det(),r"Evaluate $\det\begin{pmatrix}a&b\\c&d\end{pmatrix}$ for "
            +_params(a=a,b=b,c=c,d=d)+".",r"The order-two determinant is $ad-bc$.",
            [("Subtract diagonal products",f"$D={_p(a)}{_p(d)}-{_p(b)}{_p(c)}={latex_expr(A.det())}$.")],
            [a*d+b*c,-A.det(),a*b-c*d])


class M02SignedCofactor(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_signed_cofactor"
    difficulty = "easy"; tags = ["determinants", "signed-cofactor"]

    def make(self,rng):
        a,b,c,d=_ints(rng,4); A=sp.Matrix([[1,2,3],[a,1,b],[c,2,d]])
        ans=A.cofactor(0,1)
        if ans==0: raise AssertionError("nonzero cofactor")
        return _question(rng,ans,
            r"For $A=\begin{pmatrix}1&2&3\\a&1&b\\c&2&d\end{pmatrix}$, "
            +_params(a=a,b=b,c=c,d=d)+r", find the cofactor $C_{12}$, not the unsigned minor.",
            r"$C_{12}=(-1)^{1+2}M_{12}=-M_{12}$.",
            [("Delete row 1 and column 2",f"$M_{{12}}={_p(a)}{_p(d)}-{_p(b)}{_p(c)}={latex_expr(-ans)}$."),
             ("Apply the checkerboard sign",f"$C_{{12}}=-{_p(-ans)}={latex_expr(ans)}$.")],
            [-ans,a*d+b*c,-a*d-b*c])


class M02Cramer3(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_cramer3"
    difficulty = "medium"; tags = ["determinants", "cramers-rule", "3-unknowns"]

    def make(self,rng):
        a,b,c,u,v,w=_ints(rng,6); A=sp.Matrix([[a,1,2],[1,b,1],[2,1,c]])
        if A.det()==0: raise AssertionError("Cramer denominator")
        Z=A.copy(); Z[:,2]=sp.Matrix([u,v,w]); ans=sp.simplify(Z.det()/A.det())
        if ans==0: raise AssertionError("nonzero third component")
        return _question(rng,ans,
            r"Solve for $z$ by determinants: $ax+y+2z=u$, $x+by+z=v$, $2x+y+cz=w$, where "
            +_params(a=a,b=b,c=c,u=u,v=v,w=w)+".",
            r"For three unknowns, $z=D_z/D$ with the constants replacing column 3.",
            [("Coefficient determinant",f"$D={_expand3(A)}$."),
             ("Replace the third column",f"$D_z=\\det{_pm(Z.tolist())}={_expand3(Z)}$."),
             ("Divide",f"$z=\\frac{{{latex_expr(Z.det())}}}{{{latex_expr(A.det())}}}={latex_expr(ans)}$.")],
            [-ans,1/ans,sp.Rational(Z.det()+1,A.det())])


class M02TriangleArea(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_triangle_area"
    difficulty = "easy"; tags = ["determinants", "area"]

    def make(self,rng):
        a,b,c,d=_ints(rng,4); A=sp.Matrix([[a,b,1],[c,d,1],[0,0,1]])
        if A.det()==0: raise AssertionError("noncollinear vertices")
        ans=sp.Abs(A.det())/2
        return _question(rng,ans,
            r"Use an order-three determinant to find the area of the triangle with vertices $(0,0),(a,b),(c,d)$, where "
            +_params(a=a,b=b,c=c,d=d)+".",
            r"Triangle area is half the absolute value of the coordinate determinant.",
            [("Compute signed double area",f"$D=ad-bc={_p(a)}{_p(d)}-{_p(b)}{_p(c)}={latex_expr(A.det())}$."),
             ("Take absolute value and halve",f"$\\text{{Area}}=\\frac{{|{latex_expr(A.det())}|}}{{2}}={latex_expr(ans)}$.")],
            [2*ans,4*ans,ans/2])


class M02RankConsistency(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_rank_consistency"
    difficulty = "medium"; tags = ["determinants", "rank", "nonhomogeneous"]

    def make(self,rng):
        a,b,u=_ints(rng); k=sp.Integer(rng.choice([0,0,1,2,3])); h=sp.Integer(rng.choice([0,0,1,2,3]))
        A=sp.Matrix([[1,a,b],[0,k,0],[0,0,h]]); rank=sp.Integer(A.rank()); ans=3-rank
        return _question(rng,ans,
            r"For the consistent system $A X=(u,k,h)^T$ with $A=\begin{pmatrix}1&a&b\\0&k&0\\0&0&h\end{pmatrix}$, "
            +_params(a=a,b=b,u=u,k=k,h=h)+r", what is the dimension of its real solution set?",
            r"A consistent system in three unknowns has solution-set dimension $3-\operatorname{rank}A$.",
            [("Verify consistency and rank",f"$(x,y,z)=({latex_expr(u-a-b)},1,1)$ is a solution. "
              f"The row pivots are $1,{k},{h}$; rank $={rank}$."),
             ("Count free unknowns",f"$\\dim=3-{rank}={ans}$.")],
            [sp.Integer(v) for v in range(4) if v!=ans])


class M02RowSumMax(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_row_sum_max"
    difficulty = "hard"; tags = ["determinants", "linearity", "maximum"]

    def make(self,rng):
        s=sp.Integer(rng.randint(2,12))
        # Each row simplex has three vertices. Multilinearity reduces the bound
        # to the 27 vertex matrices; no optimization oracle is assumed.
        from itertools import product
        values=[sp.Matrix([list(s*sp.eye(3).row(j)) for j in idx]).det()
                for idx in product(range(3),repeat=3)]
        ans=max(values)
        return _question(rng,ans,
            r"Every entry of a real $3\times3$ matrix $A$ is nonnegative and each row sums to $s$. "
            +_params(s=s)+r". What is the greatest possible value of $\det A$?",
            "The determinant is linear in each row. With the other rows fixed, a maximum over a row simplex occurs at a vertex.",
            [("Reduce to the row vertices", f"Each row is a convex combination of $({s},0,0),(0,{s},0),(0,0,{s})$. "
              r"Repeated linearity makes the determinant a convex combination of the 27 vertex determinants. "
              f"Those determinants are $0$ or $\\pm {latex_expr(ans)}$."),
             ("Exhibit equality", f"$A={s}I_3$ is allowed and $\\det A={s}^3={latex_expr(ans)}$, so this bound is attained.")],
            [s**2,s,2*s**3])


class M02PositiveMin(BaseGenerator):
    unit_id = "M02"; subject_id = "MATH"; template = "det_positive_min"
    difficulty = "hard"; tags = ["determinants", "minimum", "positive-parameter"]

    def make(self,rng):
        u=sp.Integer(rng.randint(2,6)); v=sp.Integer(rng.randint(1,7)); w=sp.Integer(rng.randint(1,5))
        x=sp.Symbol('x',positive=True)
        A=sp.Matrix([[u,x,0],[x,x*x+v,0],[0,0,w]])
        stationary=sp.sqrt(u*v/(u-1)); ans=sp.simplify(A.det().subs(x,stationary)/stationary)
        return _question(rng,ans,
            r"For $x>0$ define $A(x)=\begin{pmatrix}u&x&0\\x&x^2+v&0\\0&0&w\end{pmatrix}$. "
            +_params(u=u,v=v,w=w)+r". Find the minimum value of $\det A(x)/x$.",
            r"After expansion apply $\alpha x+\beta/x\ge2\sqrt{\alpha\beta}$ for positive $x,\alpha,\beta$.",
            [("Expand and divide", f"$\\frac{{\\det A(x)}}{{x}}={latex_expr(w*(u-1))}x+\\frac{{{latex_expr(w*u*v)}}}{{x}}$."),
             ("Use AM–GM and check equality", f"The minimum is $2\\sqrt{{{latex_expr(w*w*(u-1)*u*v)}}}={latex_expr(ans)}$. "
              f"It is attained at $x={latex_expr(stationary)}>0$.")],
            [ans/2,2*ans,w*((u-1)+u*v)])
