"""Phase 17 QA harness: bank verifier for generated (unlimited-unit) questions.

This gate reads the emitted artifacts and proves every Phase 15 item is safe to
ship at scale. It is the pre-phase-close gate for the unlimited banks, run as:

    python3 scripts/generators/verify_bank.py --all

Checks performed (Phase 17 plan, docs/phases/phase-17/plan.md):

  1. Solvable & unique: Cat-I has exactly one correct letter; Cat-II has 1..4
     correct letters and EVERY option is individually judged (an option that
     cannot be evaluated fails loudly); no two options share a value/statement
     after simplification.
  2. SymPy consistency: for every question the expected answer is independently
     re-derived from its ``stemLatex`` — keyed by the template name in
     ``key.sourceRef`` — without importing ``units/*.py`` or ``build_unit``,
     and must match the keyed option(s).
  3. Render safety: figure references (if any) resolve to real, well-formed
     ``_data/figures/`` SVG assets; no orphan SVGs on disk; no raw ``<img>``
     or examgoal links in any text. (Full KaTeX parse is the companion Node
     gate ``scripts/generators/render_check.mjs``.)
  4. De-dupe & variety: within a unit bank no two questions share an identical
     (stemLatex, options) pair after whitespace normalization; the emitted
     difficulty spread matches the difficulties the unit's generators declare.
  5. Schema lint: every object's key set matches docs/03 §2.5 exactly;
     ``keyTier:"sympy-verified-original"``; ``sourceType:"unlimited-unit"``;
     twelfths exact (Cat-I 12/-3, Cat-II 24/0); qNumber sequence; option ids
     A-D; subject/unit consistency; difficulty enum.

Exit code 0 on full pass; 1 on any failure.
"""
from __future__ import annotations
import argparse
import glob
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

ROOT = os.environ.get("JELET_VERIFY_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
# Code root is always derived from __file__ so the generator registry imports
# cleanly even when JELET_VERIFY_ROOT points at a temp test fixture (Finding #3).
CODE_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
OUT_DIR = os.path.join(ROOT, "_data", "practice-sets")
SOL_DIR = os.path.join(ROOT, "_data", "solutions")

Q_REQUIRED = ["id", "qNumber", "sourceType", "subjectId", "unitId", "category",
              "fullTwelfths", "negativeTwelfths", "stemLatex", "stemFigure",
              "options", "key", "difficulty", "tags"]
OPT_REQUIRED = ["id", "latex", "figure"]
KEY_REQUIRED = ["status", "correct", "keyTier", "sourceRef"]
SOL_REQUIRED = ["conceptSummary", "steps", "verification"]
STEP_REQUIRED = ["stepNumber", "title", "bodyLatex"]
VERIFY_KEYS = {"method", "verifiedAt", "note"}

# Exact key sets (docs/03 §2.5) — schema lint rejects extra/missing fields.
Q_KEYS = set(Q_REQUIRED)
OPT_KEYS = set(OPT_REQUIRED)
KEY_KEYS = set(KEY_REQUIRED)
SOL_KEYS = set(SOL_REQUIRED)
STEP_KEYS = set(STEP_REQUIRED)
SET_KEYS = {"setId", "sourceType", "setKind", "title", "subjectIds", "unitIds",
            "questionCount", "maxTwelfths", "recommendedMinutes", "authoringNote",
            "questions"}

DIFFICULTIES = ("easy", "medium", "hard")

import sympy as sp


# --------------------------------------------------------------------------- #
# LaTeX number / option-value parsing
# --------------------------------------------------------------------------- #
def _frac_to_ratio(s: str) -> str:
    """Replace \\frac{X}{Y} (X/Y may contain nested braces) with (X)/(Y)."""
    out = []
    i = 0
    while i < len(s):
        if s[i:i + 3] in ("\\fr", "\\dfr") and s[i:].startswith("\\frac"):
            # find the two {...} groups
            j = i + 5
            if s[j] != "{":
                out.append(s[i]); i += 1; continue
            def read_group(k):
                assert s[k] == "{"
                depth = 0; k += 1; start = k
                while k < len(s):
                    if s[k] == "{": depth += 1
                    elif s[k] == "}":
                        if depth == 0:
                            return s[start:k], k + 1
                        depth -= 1
                    k += 1
                return s[start:], k
            x, j2 = read_group(j)
            if j2 < len(s) and s[j2] == "{":
                y, j3 = read_group(j2)
                out.append("(" + x + ")/(" + y + ")")
                i = j3
                continue
            out.append(s[i]); i += 1; continue
        out.append(s[i]); i += 1
    return "".join(out)


def _wrap_latex_function(s: str, name: str, arity: int = 1, bare: bool = False) -> str:
    """Rewrite ``\\name{...}`` (sympy's ``\\ln{x}`` style) into ``name(...)``.

    ``bare=True`` also accepts the un-backslashed form, which is what the ``e^{..}``
    rewrite produces before it becomes ``exp(..)``.
    """
    marker = "\\" + name
    out, i = [], 0
    while i < len(s):
        marker_len = len(marker)
        hit = s.startswith(marker, i)
        if not hit and bare:
            hit = (s.startswith(name, i)
                   and (i == 0 or not (s[i - 1].isalnum() or s[i - 1] in "_.")))
            if hit:
                marker_len = len(name)
        # the marker must be a whole LaTeX command: `\ln` inside `\lneq` is not one
        if not hit or s[i + marker_len:i + marker_len + 1].isalpha():
            out.append(s[i]); i += 1; continue
        j = i + marker_len
        args, ok = [], True
        for _ in range(arity):
            if j >= len(s) or s[j] != "{":
                ok = False; break
            depth, k = 0, j + 1
            start = k
            while k < len(s):
                if s[k] == "{": depth += 1
                elif s[k] == "}":
                    if depth == 0:
                        break
                    depth -= 1
                k += 1
            if k >= len(s):
                ok = False; break
            args.append(s[start:k]); j = k + 1
        if not ok:
            out.append(s[i]); i += 1; continue
        out.append(name + "(" + ",".join(args) + ")")
        i = j
    return "".join(out)


def _latex_num(s):
    """Parse a latex number fragment (int, decimal, \\frac, \\sqrt, \\pi, logs, e)."""
    s = s.strip()
    prev = None
    while prev != s:
        prev = s
        s = _frac_to_ratio(s)
    s = re.sub(r"\\sqrt\{([^}]*)\}", r"sqrt(\1)", s)
    s = re.sub(r"\\sqrt([^({ ]*)", r"sqrt(\1)", s)
    # logarithms / exponentials appear in exact integral answers: \ln{3},
    # \log{...}, e^{1/2} (Euler's number, never a variable)
    s = s.replace("\\left", "").replace("\\right", "")
    s = _wrap_latex_function(s, "ln")
    s = _wrap_latex_function(s, "log")
    s = re.sub(r"(?<![A-Za-z0-9_])e\s*\^\s*\{", "exp{", s)
    s = _wrap_latex_function(s, "exp", bare=True)
    s = re.sub(r"(?<![A-Za-z0-9_.])e(?![A-Za-z0-9_(])", "E", s)
    s = s.replace("\\pi", "pi")
    s = s.replace("\\cdot", "*").replace("\\times", "*")
    # implicit multiplication survives on rendered exact answers: 7\sqrt{21}, 2\pi
    s = re.sub(r"(?<=[0-9)])\s*\*?\s*(?=\\?sqrt\b)", "*", s)
    s = re.sub(r"(?<=[0-9)])(?=\\?sqrt\b)", "*", s)
    s = re.sub(r"(?<=\d)(?=pi\b)", "*", s)
    s = re.sub(r"\)(?=\d)", ")*", s)
    s = re.sub(r"\\operatorname\{(\w+)\}", r"\1", s)
    s = re.sub(r"\\(?:left|right)", "", s)
    s = re.sub(r"\\text\{[^}]*\}", "", s)
    s = s.replace("\\,", "").replace("\\;", "").replace("\\ ", "")
    s = s.replace("{", "").replace("}", "").replace(" ", "")
    try:
        # parse plain integers/decimals as exact Rationals (avoid Float rounding)
        if re.fullmatch(r"-?\d+(\.\d+)?", s):
            return sp.Rational(s)
        expr = sp.sympify(s)
        # canonicalise e**n -> exp(n) so e^{2} and exp(2) always compare equal
        return expr.replace(lambda a: a.is_Pow and a.base == sp.E,
                            lambda a: sp.exp(a.exp))
    except Exception:
        return None


def _parse_value(latex: str):
    """Parse a full option latex string (with $...$) to a sympy expression."""
    return _latex_num(latex.strip().strip("$"))


def _finite(v) -> bool:
    if v is None:
        return False
    if v in (sp.zoo, sp.oo, -sp.oo, sp.nan):
        return False
    try:
        return bool(v.is_real and v.is_finite)
    except (TypeError, AttributeError):
        return False


def _nonempty(value, where, field, fails):
    """Reject empty/whitespace-only strings on text/LaTeX/metadata fields
    (Finding #2). Non-string values are also rejected."""
    if not isinstance(value, str) or not value.strip():
        fails.append(f"{where}: {field} must be a non-empty string (got {value!r})")


# Math-mode-only control sequences that are invalid inside \text{...}.
_TEXT_FORBIDDEN_MACROS = ("\\cdot", "\\times", "\\frac", "\\dfrac", "\\sqrt",
                          "\\sin", "\\cos", "\\tan", "\\log", "\\ln", "\\pi")


def _extract_text_spans(latex: str):
    """Yield the content of every \text{...} span (brace-balanced, nested ok)."""
    i = 0
    while True:
        j = latex.find("\\text", i)
        if j == -1:
            return
        k = j + len("\\text")
        # skip whitespace between \text and {
        while k < len(latex) and latex[k] in " \t":
            k += 1
        if k < len(latex) and latex[k] == "{":
            depth = 0
            k += 1
            start = k
            while k < len(latex):
                if latex[k] == "{":
                    depth += 1
                elif latex[k] == "}":
                    if depth == 0:
                        yield latex[start:k]
                        break
                    depth -= 1
                k += 1
            i = k + 1
        else:
            i = k


def _check_dollar_pairing(latex: str, where: str, fails: list):
    """Validate $...$ / $$...$$ pairing, ignoring escaped \\$ (mirrors math.js).

    A stray unescaped ``$`` left outside any matched math token, or mismatched
    ``$$``/``$`` pairing, is a render error. Escaped ``\\$`` is literal text
    and never counts as a delimiter.
    """
    stripped = re.sub(r"\\\$", "", latex)  # drop escaped dollars
    pat = re.compile(r"\$\$([\s\S]+?)\$\$|\$((?:\\.|[^$\\])+)\$")
    pos = 0
    for m in pat.finditer(stripped):
        if "$" in stripped[pos:m.start()]:
            fails.append(f"{where}: stray '$' outside math delimiters")
        pos = m.end()
    if "$" in stripped[pos:]:
        fails.append(f"{where}: stray '$' outside math delimiters")


def _check_latex(latex: str, where: str, fails: list):
    _check_dollar_pairing(latex, where, fails)
    if latex.count("{") != latex.count("}"):
        fails.append(
            f"{where}: unbalanced braces '{{' vs '}}' "
            f"({latex.count('{')} vs {latex.count('}')}) in {latex!r}"
        )
    # A doubled row separator (four backslashes) makes KaTeX insert an empty
    # matrix row between every real row — it parses, so render_check misses it.
    if "\\\\\\\\" in latex:
        fails.append(f"{where}: doubled row separator (four backslashes) in {latex!r}")
    if re.search(r"\\cdot[A-Za-z]", latex):
        fails.append(f"{where}: broken '\\cdot<letter>' macro in {latex!r}")
    # Reject math-mode-only macros used inside \text{...} (KaTeX parse error).
    for span in _extract_text_spans(latex):
        for macro in _TEXT_FORBIDDEN_MACROS:
            if macro in span:
                fails.append(
                    f"{where}: math-mode macro {macro!r} inside \\text{{...}} "
                    f"in {latex!r}"
                )
                break


# --------------------------------------------------------------------------- #
# Template re-derivation engine (independent of units/*.py and build_unit)
# Each spec: params = {name: regex}, compute = lambda p -> expected sympy value.
# RAW_PARAMS are kept as strings (not run through _latex_num) — used for
# multi-token blocks like a pmatrix that the compute lambda parses itself.
# --------------------------------------------------------------------------- #
RAW_PARAMS = {"matrix", "kind"}
# Entry position stated in the stem as "the $(r,c)$ element of ..." (1-based).
RC_ROW = r"the \$\((\d+),\d+\)\$ element"
RC_COL = r"the \$\(\d+,(\d+)\)\$ element"


def _adj_matrix(matrix_str: str):
    """Parse a 3x3 pmatrix LaTeX string into a sympy Matrix, keeping 'k' symbolic."""
    cells = re.split(r"[\\&]+", matrix_str.strip())
    cells = [c.strip() for c in cells if c.strip()]
    if len(cells) != 9:
        raise ValueError(f"_adj_matrix: expected 9 cells, got {len(cells)}: {cells}")
    M = sp.zeros(3, 3)
    for idx, c in enumerate(cells):
        if c == "k":
            M[idx // 3, idx % 3] = sp.Symbol("k")
        else:
            M[idx // 3, idx % 3] = sp.Integer(int(c))
    return M


def _count_combos(pool, target):
    """Count 3x2 matrices from pool whose entries square-sum to target."""
    from itertools import product
    count = 0
    for combo in product(pool, repeat=6):
        if sum(x * x for x in combo) == target:
            count += 1
    return count


def _m02_params(names):
    """Exact signed integer assignments in the Phase-20 M02 symbolic stems."""
    return {name: rf"\${name}=(-?\d+)\$" for name in names.split()}


def _m02_complementary_ratio(p):
    A = sp.Matrix([[p["a"], p["h"], p["g"]],
                   [p["h"], p["b"], p["f"]],
                   [p["g"], p["f"], p["c"]]])
    return sp.simplify((A.cofactor(1, 1)*A.cofactor(2, 2)
                        - A.cofactor(1, 2)**2)/A.det())


def _m02_nonsingular_fraction(m):
    # Independent counting: for each first row count second rows not proportional.
    nonsingular = 0
    for a in range(m+1):
        for b in range(m+1):
            for c in range(m+1):
                for d in range(m+1):
                    nonsingular += (a*d != b*c)
    return sp.Rational(nonsingular, (m+1)**4)


def _m03_omega_form(k):
    """(A, B, C) with A,B,C >= 0 in (1+omega)^k = A + B*omega + C*omega^2.

    (1+omega) = -omega^2, so (1+omega)^k = (-1)^k * omega^(2k mod 3); negative
    values are rewritten with 1+omega+omega^2 = 0 (e.g. -1 = omega+omega^2).
    """
    m = int(k) % 3
    if m == 0:
        return (1, 0, 0) if int(k) % 2 == 0 else (0, 1, 1)
    if m == 1:
        # 2k = 2 (mod 3): value is (+/-)omega^2; -omega^2 = 1+omega
        return (0, 0, 1) if int(k) % 2 == 0 else (1, 1, 0)
    # m == 2: 2k = 1 (mod 3): value is (+/-)omega; -omega = 1+omega^2
    return (0, 1, 0) if int(k) % 2 == 0 else (1, 0, 1)


def _pi_wrap_spec(d):
    """Wrap a sympy angle into the principal interval (-pi, pi]."""
    return sp.simplify(d - 2 * sp.pi * sp.ceiling((d - sp.pi) / (2 * sp.pi)))


def _m04_family_max_dist(p):
    """Independent intersection P of L1=0, L2=0 and Euclidean distance |PQ|."""
    M = sp.Matrix([[p["p1"], p["q1"]], [p["p2"], p["q2"]]])
    rhs = sp.Matrix([-p["c1"], -p["c2"]])
    pt = M.LUsolve(rhs)
    return sp.sqrt((p["u"] - pt[0]) ** 2 + (p["v"] - pt[1]) ** 2)


def _m04_concurrent_param(p):
    """Independent concurrency solve: -det([[p1,q1,c1],[p2,q2,c2],[p3,q3,0]]) / det2."""
    M = sp.Matrix([[p["p1"], p["q1"]], [p["p2"], p["q2"]]])
    pt = M.LUsolve(sp.Matrix([-p["c1"], -p["c2"]]))
    return -(p["p3"] * pt[0] + p["q3"] * pt[1])


def _m04_acute_bisector_yint(p):
    """Independent y-intercept of acute-angle bisector of two lines."""
    r1 = sp.sqrt(p["p1"] ** 2 + p["q1"] ** 2)
    r2 = sp.sqrt(p["p2"] ** 2 + p["q2"] ** 2)
    dot = p["p1"] * p["p2"] + p["q1"] * p["q2"]
    sgn = sp.Integer(1) if dot > 0 else sp.Integer(-1)
    return -(r2 * p["c1"] + sgn * r1 * p["c2"]) / (r2 * p["q1"] + sgn * r1 * p["q2"])


def _m04_orthocentre_sum(p):
    """Independent 2x2 linear solve for orthocentre (alpha, beta)."""
    M = sp.Matrix([
        [p["x3"] - p["x2"], p["y3"] - p["y2"]],
        [p["x3"] - p["x1"], p["y3"] - p["y1"]],
    ])
    rhs = sp.Matrix([
        (p["x3"] - p["x2"]) * p["x1"] + (p["y3"] - p["y2"]) * p["y1"],
        (p["x3"] - p["x1"]) * p["x2"] + (p["y3"] - p["y1"]) * p["y2"],
    ])
    pt = M.LUsolve(rhs)
    return sp.simplify(pt[0] + pt[1])


def _m04_circumcentre_sum(p):
    """Independent 2x2 perpendicular-bisector solve for circumcentre (alpha, beta)."""
    M = sp.Matrix([
        [2 * (p["x2"] - p["x1"]), 2 * (p["y2"] - p["y1"])],
        [2 * (p["x3"] - p["x1"]), 2 * (p["y3"] - p["y1"])],
    ])
    rhs = sp.Matrix([
        p["x2"] ** 2 + p["y2"] ** 2 - p["x1"] ** 2 - p["y1"] ** 2,
        p["x3"] ** 2 + p["y3"] ** 2 - p["x1"] ** 2 - p["y1"] ** 2,
    ])
    pt = M.LUsolve(rhs)
    return sp.simplify(pt[0] + pt[1])


def _m04_incentre_sum(p):
    """Independent incentre (u*A + v*B + w*C)/(u+v+w) coordinate sum."""
    u = sp.sqrt((p["x3"] - p["x2"]) ** 2 + (p["y3"] - p["y2"]) ** 2)
    v = sp.sqrt((p["x3"] - p["x1"]) ** 2 + (p["y3"] - p["y1"]) ** 2)
    w = sp.sqrt((p["x2"] - p["x1"]) ** 2 + (p["y2"] - p["y1"]) ** 2)
    return ((u * p["x1"] + v * p["x2"] + w * p["x3"]) +
            (u * p["y1"] + v * p["y2"] + w * p["y3"])) / (u + v + w)


def _m04_common_tangents(p):
    """Independent count of common tangents to two circles."""
    d = sp.sqrt((p["x2"] - p["x1"]) ** 2 + (p["y2"] - p["y1"]) ** 2)
    rs = p["r1"] + p["r2"]
    rd = sp.Abs(p["r1"] - p["r2"])
    if d > rs:
        return sp.Integer(4)
    if sp.simplify(d - rs) == 0:
        return sp.Integer(3)
    if d > rd:
        return sp.Integer(2)
    if sp.simplify(d - rd) == 0:
        return sp.Integer(1)
    return sp.Integer(0)


def _m04_mirror_circle_sum(p):
    """Independent G + F + C of mirror-image circle across p*x + q*y + d = 0."""
    x0, y0 = -p["g0"], -p["f0"]
    r2 = p["g0"] ** 2 + p["f0"] ** 2 - p["c0"]
    t = -2 * (p["p"] * x0 + p["q"] * y0 + p["d"]) / (p["p"] ** 2 + p["q"] ** 2)
    xc = x0 + p["p"] * t
    yc = y0 + p["q"] * t
    return (-2 * xc) + (-2 * yc) + (xc ** 2 + yc ** 2 - r2)


def _m06_unique_root_in(expr, x, lo, hi):
    """Solve `expr == 0` and return the unique real root strictly in `(lo, hi)`."""
    lo_s, hi_s = sp.simplify(lo), sp.simplify(hi)
    roots = []
    for rt in sp.solve(expr, x):
        rt_s = sp.simplify(rt)
        if rt_s.is_real is False:
            continue
        try:
            if float(sp.N(lo_s)) < float(sp.N(rt_s)) < float(sp.N(hi_s)):
                roots.append(rt_s)
        except (TypeError, ValueError):
            continue
    assert len(roots) == 1, f"Expected 1 root in ({lo_s}, {hi_s}), got {roots}"
    return roots[0]


def _m06_mod_sum(c1, s1, c2, s2, c3, s3, x0):
    """Corner sum + f'(x0) for c1|x + s1| + c2|x + s2| + c3|x + s3|."""
    r1, r2, r3 = -s1, -s2, -s3
    if x0 in (r1, r2, r3):
        raise ValueError("x0 lies on a corner")
    corner_sum = r1 + r2 + r3
    slope = (
        c1 * (1 if x0 > r1 else -1)
        + c2 * (1 if x0 > r2 else -1)
        + c3 * (1 if x0 > r3 else -1)
    )
    return sp.simplify(corner_sum + slope)


def _m06_implicit_slope(ca, cb, cc, ck, x0, y0):
    """Implicit dy/dx for ca*x^2 + cb*x*y + cc*y^2 = ck at (x0, y0)."""
    x, y = sp.symbols("x y")
    F = ca * x**2 + cb * x * y + cc * y**2 - ck
    return sp.simplify(-sp.diff(F, x).subs({x: x0, y: y0}) / sp.diff(F, y).subs({x: x0, y: y0}))

# --------------------------------------------------------------------------- #
# Phase 20 M09 — independent helpers for the Integral-Calculus SPEC re-derivations.
# These deliberately do NOT import generators/units/M09.py: each rebuilds the
# stem's own mathematics from the numbers printed in the stem.
# --------------------------------------------------------------------------- #
def _tex_to_sympy(tex, var="x"):
    """Small LaTeX->SymPy reader for the rendered expression blocks of this unit.

    Covers exactly what the M09 stems print inside a raw parameter: polynomial and
    exponential bodies (trapezoid/Simpson rules), plus \\pi and simple fractions in
    the exponent bounds. Anything richer is rejected by sympify and the SPEC skips.
    """
    if isinstance(tex, sp.Expr):
        return tex
    t = tex.strip().strip("$")
    t = t.replace("\\left", "").replace("\\right", "")
    t = t.replace("\\dfrac", "\\frac").replace("\\tfrac", "\\frac")
    for _ in range(4):
        new = re.sub(r"\\frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}", r"((\1)/(\2))", t)
        if new == t:
            break
        t = new
    # Euler's number is always exp(..), never a free symbol: e^{..}, e^2
    t = re.sub(r"(?<![A-Za-z0-9_])e(?![A-Za-z])\s*\^\s*\{([^{}]*)\}", r"exp(\1)", t)
    t = re.sub(r"\^\{([^{}]*)\}", r"**(\1)", t)
    t = re.sub(r"\^(\w)", r"**\1", t)
    t = t.replace("\\cdot", "*").replace("\\times", "*")
    t = t.replace("\\pi", "pi")
    t = re.sub(r"\\ln|\\log", "log", t)
    # \sin x, \cos 2x, \exp x -> name(token)
    t = re.sub(r"\\(sin|cos|tan|sec|csc|cot|exp|log|sqrt|sinh|cosh|tanh)"
               r"\s*([0-9A-Za-z]+)", r"\1(\2)", t)
    t = re.sub(r"\\(sin|cos|tan|sec|csc|cot|exp|log|sqrt|sinh|cosh|tanh)", r"\1", t)
    # implicit multiplication: 2x, 2(x+1), x sin(x), (x+1)(x-1), )x
    t = re.sub(r"(?<=[0-9\)])(?=[A-Za-z(])", "*", t)
    t = re.sub(r"(?<=[xyz])(?=(?:sin|cos|tan|sec|csc|cot|exp|log|sqrt|pi)\b)", "*", t)
    t = re.sub(r"(?<!=)(?<=[xyz])(?=[(])", "*", t)
    return sp.sympify(t, locals={var: sp.Symbol(var), "pi": sp.pi})


def _latex_fraction(tex):
    """Parse the tiny LaTeX subset M09 emits for exponents: \\frac{p}{q}, p or {p}."""
    tex = tex.strip()
    m = re.fullmatch(r"\\frac\{(\d+)\}\{(\d+)\}", tex)
    if m:
        return sp.Rational(int(m.group(1)), int(m.group(2)))
    m = re.fullmatch(r"\{?(\d+)\}?", tex)
    if m:
        return sp.Integer(int(m.group(1)))
    raise ValueError(f"unparsable exponent {tex!r}")


def _int_abs_power(A, m):
    """int_{-A}^{A} |x|^m dx for an even power m (A > 0)."""
    return sp.Rational(2 * A ** (m + 1), m + 1)


def _int_modulus_sum(p, q, hi):
    """int_0^hi (|x^2 - p x| + |x - q|) dx, split at every sign change in (0, hi)."""
    x = sp.Symbol("x", real=True)
    pts = sorted({sp.Integer(0), sp.Integer(hi), sp.Integer(p), sp.Integer(q)})
    pts = [v for v in pts if 0 <= v <= hi]
    total = sp.Integer(0)
    for lo_, hi_ in zip(pts, pts[1:]):
        mid = sp.Rational(lo_ + hi_, 2)
        s1 = 1 if mid * (mid - p) >= 0 else -1
        s2 = 1 if mid - q >= 0 else -1
        total += sp.integrate(s1 * x * (x - p) + s2 * (x - q), (x, lo_, hi_))
    return sp.simplify(total)


def _int_floor(n, squared=False):
    """int_0^n floor(x) dx (sum 0..n-1), or int_0^n floor(x^2) dx by sqrt strips."""
    k = sp.Symbol("k", integer=True, nonnegative=True)
    if not squared:
        return sp.summation(k, (k, 0, n - 1))
    return sp.simplify(sp.summation(k * (sp.sqrt(k + 1) - sp.sqrt(k)),
                                    (k, 0, n**2 - 1)))


def _int_log_cosine(A, k_tex):
    """int_1^{e^K} A cos(pi log x)/x dx with t = log x: A/pi [sin(pi t)]_0^K."""
    K = k_tex if isinstance(k_tex, sp.Expr) else _latex_fraction(k_tex)
    return sp.simplify(A / sp.pi * sp.sin(sp.pi * K))


def _int_wallis(n):
    """int_0^{pi/2} sin^n x dx by the Wallis ladder."""
    x = sp.Symbol("x", real=True)
    return sp.integrate(sp.sin(x) ** n, (x, 0, sp.pi / 2))


def _area_two_parabolas(m, c):
    """Area between x = m y^2 and x = c - m y^2."""
    y = sp.Symbol("y", real=True)
    ymax = sp.sqrt(sp.Rational(c, 2 * m))
    return sp.simplify(sp.integrate(c - 2 * m * y**2, (y, -ymax, ymax)))


def _int_log_powers_area(m, n):
    """Area between y = (ln x)^m and y = (ln x)^n on [1, e] for m < n."""
    x = sp.Symbol("x", positive=True)
    return sp.simplify(sp.integrate(sp.log(x) ** m - sp.log(x) ** n, (x, 1, sp.E)))


def _area_circle_segment(r, c):
    """Area inside x^2+y^2 <= r^2 above the chord x + y = c."""
    x = sp.Symbol("x", real=True)
    return sp.simplify(sp.integrate(sp.sqrt(r**2 - x**2) - (c - x), (x, c - r, c)))


def _int_ags_series(c, k, upper):
    """int_0^U sum_{n>=1} c n x^{k n - 1} dx using sum n r^n = r/(1-r)^2."""
    x = sp.Symbol("x", positive=True)
    f = c * x ** (k - 1) / (1 - x**k) ** 2
    return sp.simplify(sp.integrate(f, (x, 0, upper)))


def _int_reverse_quotient_stem(power, base, c, n, hi):
    """int_0^{hi} x^{power}/(x^{base}+c)^n dx, all five numbers read from the stem.

    With u = x^{base} + c we have du = base*x^{base-1} dx, so when power = base - 1
    the integral is (1/base) * [u^{1-n}/(1-n)] at the two endpoint u-values.
    """
    x = sp.Symbol("x", positive=True)
    if power != base - 1 or n < 2:
        return sp.simplify(sp.integrate(x**power / (x**base + c) ** n, (x, 0, hi)))
    u0, u1 = c, hi**base + c
    return sp.simplify(sp.Rational(1, base) * (u1 ** (1 - n) - u0 ** (1 - n)) / (1 - n))


def _int_partial_fractions(a, b, lo, hi):
    """int_lo^hi dx/((x+a)(x+b)) by partial fractions."""
    x = sp.Symbol("x", real=True)
    return sp.simplify(sp.integrate(1 / ((x + a) * (x + b)), (x, lo, hi)))


def _int_log_form_text(num, den_a, den_b, den_c, hi):
    """int_0^{hi} (printed numerator)/(den_a x^2 + den_b x + den_c) dx by f'/f."""
    x = sorted(num.free_symbols, key=str)[0] if num.free_symbols else sp.Symbol("x")
    den = den_a * x**2 + den_b * x + den_c
    # the printed numerator must be exactly the derivative of the printed denominator
    assert sp.expand(sp.diff(den, x) - num) == 0, (num, den)
    return sp.simplify(sp.log(den.subs(x, hi)) - sp.log(den.subs(x, 0)))


def _int_x_ln(a, b, hi):
    """int_1^hi a x ln(b x) dx by parts."""
    x = sp.Symbol("x", positive=True)
    return sp.simplify(sp.integrate(a * x * sp.log(b * x), (x, 1, hi)))


def _int_x_pow_exp(a, b, c):
    """int_0^c x^a e^{b x} dx by parts."""
    x = sp.Symbol("x", real=True)
    return sp.simplify(sp.integrate(x**a * sp.exp(b * x), (x, 0, c)))


def _int_power_sub(n, c, hi):
    """int_0^hi x^n/(c + x^{n+1}) dx by u = c + x^{n+1}."""
    x = sp.Symbol("x", positive=True)
    return sp.simplify(sp.integrate(x**n / (c + x ** (n + 1)), (x, 0, hi)))


def _int_sqrt_sub(a, b, lo, hi):
    """int_lo^hi dx/(sqrt(a x + b) sqrt(x))."""
    x = sp.Symbol("x", positive=True)
    return sp.simplify(sp.integrate(1 / (sp.sqrt(a * x + b) * sp.sqrt(x)), (x, lo, hi)))


def _int_cos_power_sin(c, n, hi):
    """int_0^{hi} c cos^n x sin x dx, u = cos x: c/(n+1) [1 - cos^{n+1} hi]."""
    x = sp.Symbol("x", real=True)
    return sp.simplify(sp.integrate(c * sp.cos(x) ** n * sp.sin(x), (x, 0, hi)))


def _rule_value_from_tex(body_tex, lo, kind):
    """Composite trapezoidal / Simpson 1/3 value with h = 1 on [lo, lo+2]."""
    f = sp.lambdify(sp.Symbol("x"), _tex_to_sympy(body_tex), "sympy")
    f0, f1, f2 = f(lo), f(lo + 1), f(lo + 2)
    if kind == "trapezoid":
        return sp.simplify(sp.Rational(1, 2) * (f0 + 2 * f1 + f2))
    return sp.simplify(sp.Rational(1, 3) * (f0 + 4 * f1 + f2))


def _int_exp_f(a, b, lo, hi):
    """int_lo^hi e^x [f + f'] dx = [e^x f]_lo^hi for f = a x^2 + b x."""
    def f(v):
        return a * v**2 + b * v
    return sp.simplify(sp.exp(hi) * f(hi) - sp.exp(lo) * f(lo))


def _int_log_form(num_a, den_a, den_b, den_c, hi):
    """int_0^hi (2 num_a x + 2 den_b)/(den_a x^2 + 2 den_b x + den_c) dx."""
    x = sp.Symbol("x", real=True)
    num = 2 * num_a * x + 2 * den_b
    den = den_a * x**2 + 2 * den_b * x + den_c
    return sp.simplify(sp.integrate(num / den, (x, 0, hi)))


def _int_trig_square(c, hi):
    """int_0^{hi} c sin^2 x dx."""
    x = sp.Symbol("x", real=True)
    return sp.simplify(sp.integrate(c * sp.sin(x) ** 2, (x, 0, hi)))


def _area_line_parabola(a, c, slope=1):
    """Area between y = c + slope*x and y = a x^2."""
    x = sp.Symbol("x", real=True)
    roots = sorted(sp.solve(sp.Eq(a * x**2, c + slope * x), x), key=lambda r: sp.N(r))
    return sp.simplify(sp.integrate((c + slope * x) - a * x**2, (x, roots[0], roots[1])))



def _m11_dice_pair(d):
    """Ordered pairs (i, j) of six-sided dice results with i - j <= d."""
    return sum(min(6, max(0, j + d)) for j in range(1, 7))


def _m11_quad_count(s, cond):
    """Coefficient triples in 1..s with b^2-4ac satisfying cond (ge/eq/lt)."""
    n = 0
    for a in range(1, s + 1):
        for b in range(1, s + 1):
            for c in range(1, s + 1):
                disc = b * b - 4 * a * c
                if ((cond == "ge" and disc >= 0)
                        or (cond == "eq" and disc == 0)
                        or (cond == "lt" and disc < 0)):
                    n += 1
    return n


def _m11_ap_count(N):
    """3-subsets x<y<z of 1..N with x+z=2y (arithmetic-progressions)."""
    n = 0
    for x in range(1, N - 1):
        for y in range(x + 1, N):
            if 2 * y - x <= N:
                n += 1
    return n


def _m11_min_tosses(a, b, c, d):
    """Least n with 1 - (1 - a/b)^n >= c/d (WBJEE 2018 Q11 kernel)."""
    p = sp.Rational(a, b)
    t = sp.Rational(c, d)
    n = 1
    while 1 - (1 - p) ** n < t:
        n += 1
        if n > 500:
            raise ValueError("min-tosses: no solution")
    return sp.Integer(n)


def _m11_derangements(n):
    """Permutations of n objects with no fixed point (matching family)."""
    return sum((-1) ** j * int(sp.binomial(n, j)) * int(sp.factorial(n - j))
               for j in range(n + 1))


def _m11_det_binary(d, s):
    """d x d matrices over {0..s-1} with non-zero determinant."""
    from itertools import product
    cnt = 0
    for entries in product(range(s), repeat=d * d):
        if sp.Matrix(d, d, entries).det() != 0:
            cnt += 1
    return cnt


def _m11_pandigital(k):
    """Four-digit numbers on distinct digits 1..9 divisible by k."""
    n = 0
    for a in range(1, 10):
        for b in range(1, 10):
            if b == a:
                continue
            for c in range(1, 10):
                if c in (a, b):
                    continue
                for d in range(1, 10):
                    if d in (a, b, c):
                        continue
                    if (1000 * a + 100 * b + 10 * c + d) % k == 0:
                        n += 1
    return n


def _m11_year53(y1, y2):
    """(nl + 2L)/(7n) over the Gregorian year range y1..y2."""
    nl = L = 0
    for y in range(y1, y2 + 1):
        if y % 4 == 0 and (y % 100 != 0 or y % 400 == 0):
            L += 1
        else:
            nl += 1
    return sp.Rational(nl + 2 * L, 7 * (nl + L))


def _m11_solve_ordered(x, y):
    """P(B) from (1-a)b = x, a(1-b) = y with a+b > 1 (JELET 2024 Q40)."""
    disc = sp.sqrt((1 + x - y) ** 2 - 4 * x)
    for u in ((1 + x - y + disc) / 2, (1 + x - y - disc) / 2):
        a = u - (x - y)
        if 0 < a < 1 and 0 < u < 1 and a + u > 1:
            return sp.simplify(u)
    raise ValueError("indep-ordered: no admissible root")


def _m11_bayes_two(r1, b1, r2, b2, ev_red, j2):
    """Posterior P(urn | colour), equal priors (JELET 2026 Q8 kernel)."""
    c1 = r1 if ev_red else b1
    c2 = r2 if ev_red else b2
    post1 = sp.Rational(c1, r1 + b1)
    post2 = sp.Rational(c2, r2 + b2)
    ask = post2 if j2 else post1
    return sp.simplify(ask / (post1 + post2))


def _m11_bayes_three(r1, b1, r2, b2, r3, b3, ev_red, j):
    """Posterior over three equally likely urns, j in 1..3."""
    likes = [sp.Rational(r if ev_red else b, r + b)
             for (r, b) in ((r1, b1), (r2, b2), (r3, b3))]
    return sp.simplify(likes[j - 1] / sum(likes))


def _m11_bayes_pct(p1, d1, p2, d2, d3, three, j):
    """Share x rate posterior; the third share is the unprinted 100-p1-p2."""
    shares = [(p1, d1), (p2, d2)] + ([(100 - p1 - p2, d3)] if three else [])
    num = shares[j - 1][0] * shares[j - 1][1]
    den = sum(p * d for p, d in shares)
    return sp.Rational(num, den)


def _m11_cond_sum(m, even, r):
    """P(first die = r) or P(both even) given m divides the dice sum."""
    pairs = [(i, j) for i in range(1, 7) for j in range(1, 7)
             if (i + j) % m == 0]
    if even:
        fav = [t for t in pairs if t[0] % 2 == 0 and t[1] % 2 == 0]
    else:
        fav = [t for t in pairs if t[0] == r]
    return sp.Rational(len(fav), len(pairs))


def _m11_unknown_config(n, white):
    """Average the draw colour over the 2^n latent configurations."""
    tot = 0
    for w in range(n + 1):
        cfg = sp.Rational(int(sp.binomial(n, w)), 2 ** n)
        tot += cfg * sp.Rational((w + 1) if white else (n - w), n + 1)
    return sp.simplify(tot)


def _m11_qualify(p):
    """Mandatory subject 1 plus at least two of subjects 2-4 (JELET 2026 Q29)."""
    p1 = sp.Rational(int(p["a_1"]), int(p["b_1"]))
    p2 = sp.Rational(int(p["a_2"]), int(p["b_2"]))
    p3 = sp.Rational(int(p["a_3"]), int(p["b_3"]))
    p4 = sp.Rational(int(p["a_4"]), int(p["b_4"]))
    two = p2 * p3 + p2 * p4 + p3 * p4 - 2 * p2 * p3 * p4
    return sp.simplify(p1 * two)


# ---------------------------------------------------------------------------
# P01 (Phase 20) — verify-side copies of the canonical formatters and rule
# tables for TEXT-keyed Cat-I templates. verify_bank never imports units/*.py,
# so these are maintained as an independent second copy (guide section 5).
# ---------------------------------------------------------------------------
def _p01_dim_latex(a, b, c) -> str:
    parts = []
    for sym, e in (("M", a), ("L", b), ("T", c)):
        if e == 0:
            continue
        parts.append(sym if e == 1 else f"{sym}^{{{e}}}")
    return "".join(parts) if parts else "1"


_P01_NAMED_DIMS = {
    "force": (1, 1, -2), "weight": (1, 1, -2), "tension": (1, 1, -2),
    "thrust": (1, 1, -2),
    "pressure": (1, -1, -2), "stress": (1, -1, -2),
    "power": (1, 2, -3),
    "energy": (1, 2, -2), "work": (1, 2, -2), "torque": (1, 2, -2),
    "heat": (1, 2, -2),
    "impulse": (1, 1, -1), "momentum": (1, 1, -1),
    "surface tension": (1, 0, -2),
    "viscosity": (1, -1, -1),
    "angular momentum": (1, 2, -1),
    "frequency": (0, 0, -1), "angular velocity": (0, 0, -1),
    "acceleration": (0, 1, -2),
    "velocity": (0, 1, -1),
    "density": (1, -3, 0),
}
_P01_SYM_DIMS = {
    "F": (1, 1, -2), "m": (1, 0, 0), "t": (0, 0, 1), "s": (0, 1, 0),
    "v": (0, 1, -1), "a": (0, 1, -2), "P": (1, 2, -3), "E": (1, 2, -2),
    "p": (1, 1, -1), "d": (1, -3, 0), "A": (0, 2, 0), "V": (0, 3, 0),
    "r": (0, 1, 0), "h": (0, 1, 0), "u": (0, 1, -1), "g": (0, 1, -2),
    "l": (0, 1, 0), "T": (0, 0, 1), "n": (0, 0, -1),
}


def _p01_parse_monomial(body: str):
    body = body.strip()
    if not body:
        return None
    out = {}
    for tok in body.split():
        mm = re.fullmatch(r"([A-Za-z])(?:\^\{(-?\d+)\})?", tok)
        if mm is None:
            return None
        sym, exp = mm.group(1), mm.group(2)
        if sym in out:
            return None
        out[sym] = int(exp) if exp is not None else 1
    return out


def _p01_monomial_dims(body: str):
    mono = _p01_parse_monomial(body)
    if mono is None:
        return None
    a = b = c = 0
    for sym, e in mono.items():
        dims = _P01_SYM_DIMS.get(sym)
        if dims is None:
            return None
        a += dims[0] * e
        b += dims[1] * e
        c += dims[2] * e
    return (a, b, c)


def _p01_sigfigs(s: str) -> int:
    s = s.strip().lstrip("+-")
    if "." in s:
        body = s.lstrip("0")
        if body.startswith("."):
            body = body[1:]
        return len(body.replace(".", ""))
    body = s.lstrip("0")
    return len(body) if body else 1


def _p01_dp(s: str) -> int:
    s = s.strip().lstrip("+-")
    return len(s.split(".")[1]) if "." in s else 0


_P01_RELATIONS = [
    ("s = u t + \\dfrac{1}{2} a t^{2}", "a", (0, 1, -2)),
    ("P + \\dfrac{1}{2} \\rho v^{2} + \\rho g h = \\text{constant}",
     "P", (1, -1, -2)),
    ("E = \\dfrac{p^{2}}{2 m}", "p", (1, 1, -1)),
    ("F = \\dfrac{G m_{1} m_{2}}{r^{2}}", "G", (-1, 3, -2)),
    ("T = 2 \\pi \\sqrt{\\dfrac{l}{g}}", "g", (0, 1, -2)),
    ("v = u + a t", "a", (0, 1, -2)),
]
_P01_QUANTITIES = [
    ("u = \\dfrac{1}{2}\\varepsilon_0 E^{2}", (1, -1, -2)),
    ("F v", (1, 2, -3)),
    ("m g h", (1, 2, -2)),
    ("F s", (1, 2, -2)),
    ("\\dfrac{m v}{t}", (1, 1, -2)),
    ("\\rho v^{2}", (1, -1, -2)),
    ("E t^{-1}", (1, 2, -3)),
]
_P01_UNITS_BY_DIMS = {
    (0, 1, 0): "\\text{m}", (0, 0, 1): "\\text{s}",
    (1, 0, 0): "\\text{kg}", (0, 1, -1): "\\text{m/s}",
    (0, 1, -2): "\\text{m}/\\text{s}^{2}", (1, 1, -2): "\\text{N}",
    (1, 2, -2): "\\text{J}", (1, 2, -3): "\\text{W}",
    (1, -1, -2): "\\text{Pa}", (0, 0, -1): "\\text{Hz}",
}
_P01_ERROR_FORMS = [
    ("\\dfrac{a^{3} b^{2}}{\\sqrt{c d}}",
     [("a", 3), ("b", 2), ("c", sp.Rational(1, 2)),
      ("d", sp.Rational(1, 2))]),
    ("\\dfrac{a^{2}}{b^{3} c}", [("a", 2), ("b", 3), ("c", 1)]),
    ("a b^{2} c^{-1}", [("a", 1), ("b", 2), ("c", 1)]),
    ("\\dfrac{\\sqrt{a} b}{c^{2}}",
     [("a", sp.Rational(1, 2)), ("b", 1), ("c", 2)]),
    ("\\dfrac{a^{4}}{b^{2} \\sqrt{c}}",
     [("a", 4), ("b", 2), ("c", sp.Rational(1, 2))]),
]
_P01_UNIT_FACTORS = {
    ("dyne", "newton"): sp.Rational(1, 10 ** 5),
    ("erg", "joule"): sp.Rational(1, 10 ** 7),
    ("bar", "pascal"): sp.Integer(10 ** 5),
    ("gauss", "tesla"): sp.Rational(1, 10 ** 4),
}
_P01_BASE_UNITS = ["metre", "kilogram", "second", "ampere", "kelvin",
                   "mole", "candela"]
_P01_DERIVED_UNITS = ["newton", "joule", "watt", "pascal", "hertz",
                      "coulomb", "volt", "ohm"]
_P01_CLAIMS = [
    "\\text{A is more precise than B}",
    "\\text{A is more accurate than B}",
    "\\text{A has better resolution than B}",
    "\\text{B is more precise than A}",
]


def _p01_truths(T, lA, lB, xA, xB, dA, dB):
    return [bool(dA < dB), bool(abs(xA - T) < abs(xB - T)),
            bool(lA < lB), bool(dB < dA)]


def _p01_compute_dim_params(p, opts):
    rel = p["rel"].strip()
    for stored, param, dims in _P01_RELATIONS:
        if stored.replace(" ", "") == rel.replace(" ", ""):
            if p["p"] != param:
                raise AssertionError(
                    f"dim_params_equation: stem asks {p['p']} but relation "
                    f"defines {param}")
            return _p01_dim_latex(*dims)
    raise AssertionError(f"dim_params_equation: unknown relation {rel!r}")


def _p01_compute_dim_match(p, opts):
    q_cells = re.findall(
        r"\\text\{((?:I{1,3}V?)\.\s+[a-z][a-z\s]+)\}", p["li"])
    d_cells = re.findall(
        r"\\text\{((?:I{1,3}V?)\.)\}([^&$]+?)(?=\\quad|\\text\{|$)",
        p["ll"])
    d_cells = [(lab.rstrip("."), dims) for lab, dims in d_cells]
    if len(q_cells) != 4 or len(d_cells) != 4:
        raise AssertionError(
            f"dim_match: parsed {len(q_cells)} quantities, "
            f"{len(d_cells)} dims")
    dims_map = {re.sub(r"\s+", "", d): lab for lab, d in d_cells}
    pairs = []
    for cell in q_cells:
        lab, name = cell.split(".", 1)
        dd = _P01_NAMED_DIMS[name.strip()]
        want = re.sub(r"\s+", "", _p01_dim_latex(*dd))
        pairs.append(f"{lab.strip()}-{dims_map[want]}")
    return ", ".join(pairs)


def _p01_compute_dim_same_as(p, opts):
    td = _P01_NAMED_DIMS[p["target"]]
    neg = bool(p.get("neg"))
    out = set()
    for o in opts:
        name = o["latex"].replace("$", "")
        if name.startswith("\\text{") and name.endswith("}"):
            name = name[len("\\text{"):-1]
        dd = _P01_NAMED_DIMS[name]
        if (dd == td) != neg:
            out.add(o["id"])
    return out


def _p01_compute_dim_alt_base(p, opts):
    td = _P01_SYM_DIMS[p["q"]]
    out = set()
    for o in opts:
        dims = _p01_monomial_dims(o["latex"].replace("$", ""))
        if dims is not None and dims == td:
            out.add(o["id"])
    return out


def _p01_compute_dim_consistency(p, opts):
    out = set()
    for o in opts:
        body = o["latex"].replace("$", "")
        lhs, rhs = body.split(" = ")
        dl = _p01_monomial_dims(lhs)
        dr = _p01_monomial_dims(rhs)
        if dl is not None and dl == dr:
            out.add(o["id"])
    return out


def _p01_compute_unit_of(p, opts):
    dims = _p01_monomial_dims(p["expr"])
    if dims is None:
        raise AssertionError(f"unit_of_expression: unparsable {p['expr']!r}")
    return _P01_UNITS_BY_DIMS[dims]


def _p01_compute_dim_exponent(p, opts=None):
    expr = p["expr"].replace(" ", "")
    dims = None
    for stored, dd in _P01_QUANTITIES:
        if stored.replace(" ", "") == expr:
            dims = dd
            break
    if dims is None:
        raise AssertionError(f"dim_exponent_combo: unknown quantity {p['expr']!r}")
    m = re.fullmatch(r"(\d+)?a\s*([+-])\s*(\d+)?b\s*([+-])\s*(\d+)?c",
                     p["combo"].strip())
    if m is None:
        raise AssertionError(f"dim_exponent_combo: bad combo {p['combo']!r}")
    a, b, c = dims
    n1 = int(m.group(1) or 1)
    n2 = int(m.group(3) or 1)
    n3 = int(m.group(5) or 1)
    val = n1 * a
    val = val + n2 * b if m.group(2) == "+" else val - n2 * b
    val = val + n3 * c if m.group(4) == "+" else val - n3 * c
    return sp.Integer(val)


def _p01_compute_sigfig_sum(p, opts=None):
    a_s, b_s = p["p1"], p["p2"]
    dp = min(_p01_dp(a_s), _p01_dp(b_s))
    total = sp.Rational(a_s) + sp.Rational(b_s)
    scaled = total * 10 ** dp
    frac = scaled - sp.floor(scaled)
    if frac == sp.Rational(1, 2):
        raise AssertionError(f"sigfig_sum: rounding tie at {a_s}+{b_s}")
    rounded = sp.Rational(int(scaled.round())) / 10 ** dp
    s = str(float(rounded))
    if "." in s:
        s = s.rstrip("0").rstrip(".") if dp == 0 else s
    return sp.Integer(_p01_sigfigs(s))


def _p01_compute_sigfig_count(p, opts=None):
    mant = p["tok"].split(" \\times ")[0]
    return sp.Integer(_p01_sigfigs(mant))


def _p01_compute_sigfig_product(p, opts=None):
    a_s, b_s = p["p1"], p["p2"]
    k = min(_p01_sigfigs(a_s), _p01_sigfigs(b_s))
    prod = sp.Rational(a_s) * sp.Rational(b_s)
    import math
    e = math.floor(math.log10(float(prod)))
    step = sp.Integer(10) ** (e - k + 1)
    scaled = prod / step
    return sp.Rational(int(scaled.round())) * step


def _p01_compute_error_pct(p, opts=None):
    expr = p["expr"].replace(" ", "")
    form = None
    for stored, coeffs in _P01_ERROR_FORMS:
        if stored.replace(" ", "") == expr:
            form = coeffs
            break
    if form is None:
        raise AssertionError(f"error_pct: unknown expression {p['expr']!r}")
    errs = [sp.Rational(x) for x in re.findall(r"[\d.]+", p["errs"])]
    if len(errs) != len(form):
        raise AssertionError(f"error_pct: {len(errs)} errors vs "
                             f"{len(form)} variables")
    return sp.simplify(sum(c * e for (_v, c), e in zip(form, errs)))


def _p01_compute_error_abs_lc(p, opts=None):
    F = sp.Integer(p["F"])
    lcF = sp.Rational(p["lcF"])
    L = sp.Rational(p["L"])
    lcL = sp.Rational(p["lcL"])
    A = sp.Rational(p["A"])
    lcA = sp.Rational(p["lcA"])
    E = F * L / A
    return sp.simplify(E * (lcF / F + lcL / L + lcA / A))


def _p01_compute_error_rel(p, opts=None):
    xs = [sp.Rational(p[f"x{i}"]) for i in (1, 2, 3, 4)]
    mean = sum(xs) / 4
    mad = sum(abs(x - mean) for x in xs) / 4
    return sp.simplify(mad / mean)


def _p01_compute_lc_inference(p, opts=None):
    vals = [sp.Rational(x) for x in re.findall(r"[\d.]+", p["rd"])]
    if len(vals) < 3:
        raise AssertionError(f"lc_inference: {len(vals)} readings")
    ints = [int(round(v * 1000)) for v in vals]
    g = 0
    import math
    for i in range(len(ints)):
        for j in range(i + 1, len(ints)):
            g = math.gcd(g, abs(ints[i] - ints[j]))
    if g == 0:
        raise AssertionError("lc_inference: zero differences")
    return sp.Rational(g, 1000)


def _p01_compute_accuracy(p, opts):
    T = sp.Integer(p["T"])
    lA, lB = sp.Rational(p["lA"]), sp.Rational(p["lB"])
    xA, xB = sp.Rational(p["xA"]), sp.Rational(p["xB"])
    dA, dB = sp.Rational(p["dA"]), sp.Rational(p["dB"])
    truths = _p01_truths(T, lA, lB, xA, xB, dA, dB)
    if sum(truths) != 1:
        raise AssertionError(f"accuracy_precision_scenario: truths "
                             f"{truths} are not unique")
    claim = _P01_CLAIMS[truths.index(True)]
    want = _norm_txt(claim)
    return {o["id"] for o in opts if _norm_txt(o["latex"]) == want}


# P02 text-SPEC judges — independent copies of the generator's rule tables
# (authoring guide: verify_bank never imports from unit modules).
_P02_MOTION_CASES = {
    "uniform velocity": "\\text{its acceleration is zero}",
    "constant non-zero acceleration":
        "\\text{its acceleration does not change with time}",
    "rest": "\\text{its velocity and acceleration are both zero}",
    "uniform retardation": "\\text{its acceleration is opposite to its velocity}",
    "uniform circular motion":
        "\\text{its acceleration is perpendicular to its velocity}",
}


def _p02_compute_vt_graph(p, opts):
    n = int(p["n"])
    want = _norm_txt(f"v = t^{{{n}}}")
    ids = {o["id"] for o in opts if _norm_txt(o["latex"]) == want}
    if not ids:
        raise AssertionError(f"v_t_graph_validity: no option {want!r}")
    return ids


def _p02_compute_uniform_motion(p, opts):
    label = p["label"]
    if label not in _P02_MOTION_CASES:
        raise AssertionError(f"uniform_motion_concept: unknown state {label!r}")
    want = _norm_txt(_P02_MOTION_CASES[label])
    ids = {o["id"] for o in opts if _norm_txt(o["latex"]) == want}
    if not ids:
        raise AssertionError(f"uniform_motion_concept: no option {want!r}")
    return ids



def _p06_series_strings_mm(p):
    """Phase-20 P06 series_strings_extension: total extension (mm) of two
    series strings from stem parameters (pi taken as 3.14, g = 10)."""
    YA = p["YAm"] * 10**10
    A = sp.Rational(314, 100) * (p["r"] / 1000) ** 2
    F = p["m"] * 10
    return F * (p["LA"] / YA + p["fL"] * p["LA"] / (p["fY"] * YA)) / A * 1000


# ---- Phase-20 P07 · Surface Tension judges (independent of units/P07.py) ----
def _p07_area_sum(n, r):
    """Total surface area (without the common 4*pi) of n drops of radius r."""
    return n * r**2


def _p07_split_radius(n, R0):
    """Radius of each of n equal drops with the volume of one drop R0."""
    return R0 / sp.root(sp.Integer(n), 3)


def _p07_balance(expr, x):
    """Unique positive root of a pressure / force / energy balance."""
    sols = [s for s in sp.solve(expr, x) if s.is_real and s > 0]
    if len(sols) != 1:
        raise AssertionError(f"P07 balance has roots {sols}")
    return sols[0]


_P07_X = sp.Symbol("x", positive=True)


def _p07_radical_judge(p, opts):
    n = sp.Integer(p["n"])
    want = _p07_area_sum(n, 1) - sp.root(n, 3)**2
    ids = set()
    for o in opts:
        m = re.search(r"4\\pi r\^2T\\left\((.+)\\right\)", o["latex"])
        body = re.sub(r"\^\{([^}]*)\}", r"**(\1)", m.group(1))
        if sp.simplify(sp.sympify(body, rational=True) - want) == 0:
            ids.add(o["id"])
    return ids


def _p07_cosine_judge(p, opts):
    cos_a = p["K"] * (1 if p["up"] else -1)      # cos(theta_B) = +-1 in sign
    level = "flat" if cos_a == 0 else ("rises" if cos_a > 0 else "depressed")
    shape = {"flat": "flat", "rises": "concave", "depressed": "convex"}[level]
    return {o["id"] for o in opts if level in o["latex"] and shape in o["latex"]}


def _p07_relation_judge(p, opts):
    """Try many height ratios H = h1/h2 allowed by each option and compute the
    ratio of the unknown quantity that h*rho*r/T = const then requires."""
    k = p["k"]
    x = k if p["lhs"] == "1" else 1 / k           # ratio of the given quantity
    cmp = {">": lambda v: v > 1, "=": lambda v: v == 1, "<": lambda v: v < 1}
    grid = {sp.Rational(a, b) for a in range(1, 13) for b in range(1, 13)}
    ids = set()
    for o in opts:
        m = re.search(r"h_1([<>=])h_2\\text\{ and \}(T|\\rho)_1([<>=])", o["latex"])
        for H in grid:
            if not cmp[m.group(1)](H):
                continue
            need = H * x if m.group(2) == "T" else 1 / (H * x)
            if cmp[m.group(3)](need):
                ids.add(o["id"])
                break
    return ids


_P07_FACTS = {
    "The surface tension of water decreases when its temperature rises": 1,
    "Molecules at a liquid surface have more potential energy than those in the interior": 1,
    "Adding a detergent to water lowers its surface tension": 1,
    "Dissolving common salt in water raises its surface tension": 1,
    "The angle of contact depends on both the solid and the liquid": 1,
    "Water rises less in a given capillary tube when the water is hot than when it is cold": 1,
    "A small free liquid drop is spherical because a sphere has the least area for a given volume": 1,
    "The surface tension of a liquid vanishes at its critical temperature": 1,
    "Water wets clean glass because water-glass adhesion is stronger than water-water cohesion": 1,
    "Among bubbles of the same soap solution, the smaller one has the greater excess pressure": 1,
    "Soap solution has a higher surface tension than pure water": 0,
    "Water rises to the same height in a wide and in a narrow capillary tube of the same glass": 0,
    "A liquid that neither rises nor falls in a capillary tube has a contact angle of zero degrees": 0,
    "Molecules in the interior of a liquid have more potential energy than those at its surface": 0,
    "Mercury rises in a glass capillary tube because its contact angle with glass is acute": 0,
    "Water overflows from a capillary tube that is shorter than the calculated rise": 0,
    "Air flows from the larger to the smaller of two connected bubbles of the same soap solution": 0,
    "The surface tension of a liquid increases when its surface area is increased": 0,
    "Cohesion is the attraction between molecules of two different substances": 0,
    "A soap bubble and a drop of equal radius and equal surface tension have equal excess pressures": 0,
}


def _p07_pair_judge(p, opts):
    a, b = _P07_FACTS[p["s1"]], _P07_FACTS[p["s2"]]
    return {(1, 1): r"\text{Both I and II are true}", (1, 0): r"\text{I is true but II is false}",
            (0, 1): r"\text{I is false but II is true}", (0, 0): r"\text{Both I and II are false}"}[(a, b)]


def _p07_select_judge(p, opts):
    true = [L for L in "PQRS" if _P07_FACTS[p[L]]]
    return {o["id"] for o in opts
            if re.findall(r"\b[PQRS]\b", o["latex"]) == true}


# assertion -> true?, reason -> true?, and the assertion each reason accounts for
_P07_ASSERTIONS = {
    "Rainwater stands in rounded beads on a freshly waxed car": 1,
    "Very small raindrops are almost spherical": 1,
    "The excess pressure in a soap bubble is twice that in a liquid drop of equal radius and equal surface tension": 1,
    "Hot water rises less than cold water in the same capillary tube": 1,
    "The mercury level in a glass capillary tube is depressed": 1,
    "A greased steel needle can rest on the surface of water": 1,
    "Water overflows from the top of a capillary tube of insufficient length": 0,
    "Adding a detergent increases the surface tension of water": 0,
    "A small soap bubble has a larger excess pressure than a big one of the same solution": 1,
}
_P07_REASONS = {
    "Water makes an obtuse angle of contact with wax": (1, "Rainwater stands"),
    "For a given volume a sphere has the least surface area": (1, "Very small raindrops"),
    "A soap bubble has two free surfaces while a liquid drop has one": (1, "The excess pressure in a soap bubble is twice"),
    "The surface tension of water decreases as its temperature rises": (1, "Hot water rises less"),
    "The angle of contact of mercury with glass is acute": (0, None),
    "The surface tension of water becomes zero at its critical temperature": (1, None),
    "The radius of curvature of a meniscus can change to balance the pressure": (1, None),
    "The surface tension equals the surface energy per unit area": (1, None),
    "Soap solution has a smaller surface tension than pure water": (1, None),
}


def _p07_reason_judge(p, opts):
    a = _P07_ASSERTIONS[p["A"]]
    r, explains = _P07_REASONS[p["R"]]
    if a and r:
        return (r"\text{A and R are true; R explains A}" if explains and p["A"].startswith(explains)
                else r"\text{A and R are true; R does not explain A}")
    return {(1, 0): r"\text{A is true but R is false}", (0, 1): r"\text{A is false but R is true}"}[(a, r)]


_P07_DIMS = {   # (M, L, T)
    "surface tension": (1, 0, -2), "surface energy per unit area": (1, 0, -2),
    "force constant of a spring": (1, 0, -2), "excess pressure": (1, -1, -2),
    "excess pressure in a drop": (1, -1, -2), "stress": (1, -1, -2),
    "Young's modulus": (1, -1, -2), "energy per unit volume": (1, -1, -2),
    "surface energy": (1, 2, -2), "work": (1, 2, -2), "torque": (1, 2, -2),
    "strain": (0, 0, 0), "angle of contact": (0, 0, 0), "relative density": (0, 0, 0),
    "force": (1, 1, -2), "weight": (1, 1, -2), "force due to surface tension": (1, 1, -2),
    "coefficient of viscosity": (1, -1, -1), "momentum": (1, 1, -1), "impulse": (1, 1, -1),
}


def _p07_unit_judge(p, opts):
    base = {"kg": (1, 0, 0), "m": (0, 1, 0), "s": (0, 0, 1), "N": (1, 1, -2), "J": (1, 2, -2)}
    ids = set()
    for o in opts:
        plain = re.sub(r"\\text\{([^}]*)\}", r"\1", o["latex"]).strip("$")
        dim = [0, 0, 0]
        for u, e in re.findall(r"([A-Za-z]+)(?:\^\{(-?\d+)\})?", plain):
            for i in range(3):
                dim[i] += base[u][i] * int(e or 1)
        if tuple(dim) == _P07_DIMS[p["name"]]:
            ids.add(o["id"])
    return ids


def _p07_dims_judge(p, opts):
    return {o["id"] for o in opts
            if _P07_DIMS[re.search(r"\\text\{([^}]+)\}", o["latex"]).group(1)] == _P07_DIMS[p["name"]]}


def _p07_power_judge(p, opts):
    """Power of every option quantity, read from the governing formula."""
    T, c, rho, g, r, P0 = sp.symbols("T c rho g r P0", positive=True)
    h = 2 * T * c / (rho * g * r)
    formula = {"height of a liquid column raised in a capillary tube": h,
               "mass of the liquid raised in a capillary tube": sp.pi * r**2 * h * rho,
               "excess pressure inside a soap bubble": 2 * (2 * T / r)}[p["name"]]
    sym = {"surface tension": T, "cosine of the angle of contact": c, "radius of the tube": r,
           "radius of the bubble": r, "density of the liquid": rho, "density of the solution": rho,
           "acceleration due to gravity": g, "atmospheric pressure": P0}
    want = 1 if p["way"] == "directly" else -1
    ids = set()
    for o in opts:
        s = sym[re.search(r"\\text\{([^}]+)\}", o["latex"]).group(1)]
        if sp.simplify(s * sp.diff(formula, s) / formula) == want:
            ids.add(o["id"])
    return ids


# ---- Phase-20 P08 · Fluid Mechanics judges (independent of units/P08.py) ----
def _p08_rx(text):
    """Printed phrase -> regex. `#` captures a number, `&` a word in \\text{...},
    `@` skips text; everything else, units included, must match literally."""
    return re.escape(text).replace(r"\#", r"([\d.]+)").replace("#", r"([\d.]+)").replace(r"\&", r"([^{}]+)").replace("&", r"([^{}]+)").replace("@", ".*?")


def _p08_spec(need, compute, words=(), text=False, optional=None, extra=None, **params):
    """SPEC whose stem must also contain every phrase of `need`."""
    spec = {"params": {k: _p08_rx(v) for k, v in params.items()}, "strings": tuple(words), "compute": compute,
            "check_stem": lambda s, p: all(x in s for x in need) and (extra is None or extra(s, p))}
    if text:
        spec["text"] = True
    if optional:
        spec["optional"] = optional
    return spec


_P08_X = sp.Symbol("x", positive=True)
_P08_PA = 10**5          # atmospheric pressure printed as 10^5 Pa


def _p08_root(expr):
    """The unique positive root of a force, pressure, energy or volume balance."""
    sols = [s for s in sp.solve(expr, _P08_X) if s.is_real and s > 0]
    if len(sols) != 1:
        raise AssertionError(f"P08 balance has roots {sols}")
    return sols[0]


def _p08_net(r, b, l, e, v, g=10):
    """(weight - upthrust - Stokes drag)/pi of a sphere; r in mm, v in cm/s, SI otherwise."""
    r, v = r / 1000, v / 100
    return sp.Rational(4, 3) * r**3 * (b - l) * g - 6 * e * r * v


def _p08_ice_judge(p, opts):
    """Compare displaced and final volumes for 1 kg of ice (plus 1 kg of load)."""
    if p["thing"]:
        rho = {"a small stone": 2500, "a steel ball": 7800, "a piece of cork": 240, "a bubble of air": None}[p["thing"]]
        load = 0 if rho is None else 1
        before = sp.Rational(1 + load, 1000)
        after = sp.Rational(1, 1000) + (0 if rho is None else min(sp.Rational(1, rho), sp.Rational(1, 1000)))
    else:
        before, after = 1 / p["liq"], sp.Rational(1, 1000)
    return r"\text{%s than before}" % ("higher" if after > before else "lower") if after != before else r"\text{the same as before}"


def _p08_value(tex, at):
    """Value of a formula option (products, \\dfrac, powers, sums) at numbers `at`."""
    s = re.sub(r"\s+", "", tex.strip("$")).replace(r"\dfrac12", "(1/2)")
    s = re.sub(r"\\dfrac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", s)
    names = {r"\rho": "rho", r"\eta": "eta", "R_e": "Rey"}
    parts = re.findall(r"\\rho|\\eta|R_e|[Pghvd]|\d+|[()+/^]", s)
    if "".join(parts) != s:
        raise ValueError(f"P08 formula {tex!r}")
    out = []
    for t in parts:
        atom = t not in "()+/^"
        if out and (atom or t == "(") and out[-1] not in ("(", "+", "/", "**"):
            out.append("*")
        out.append("**" if t == "^" else f"Rational({t})" if t.isdigit() else f"Rational({at[names.get(t, t)]})" if atom else t)
    return sp.sympify("".join(out))


def _p08_form_ids(opts, at, want):
    return {o["id"] for o in opts if _p08_value(o["latex"], at) == want}


def _p08_bernoulli_judge(p, opts):
    at = {"P": 7, "rho": 3, "g": 10, "h": 5, "v": 11}
    m = sp.Integer(6)                                  # energies of a mass m
    total = m * at["P"] / at["rho"] + m * at["g"] * at["h"] + m * at["v"]**2 / 2
    per = {"unit volume": m / at["rho"], "unit mass": m, "unit weight": m * at["g"]}[p["basis"]]
    return _p08_form_ids(opts, at, total / per)


def _p08_reynolds_judge(p, opts):
    at = {"rho": 3, "eta": 7, "v": 11, "d": 5}
    at["Rey"] = sp.Rational(at["rho"] * at["v"] * at["d"], at["eta"])
    key = {"Reynolds number of the flow": "Rey", "coefficient of viscosity of the liquid": "eta", "speed of the flow": "v",
           "diameter of the pipe": "d", "density of the liquid": "rho"}[p["name"]]
    return _p08_form_ids(opts, at, at[key])


def _p08_flow_judge(p, opts):
    word = []
    for u in (p["v1"], p["v2"]):
        re_no = p["rho"] * u / 100 * p["d"] / 100 / sp.Rational(1, 1000)
        if p["lo"] <= re_no <= p["hi"]:
            raise AssertionError("P08 flow between the limits")
        word.append("streamline" if re_no < p["lo"] else "turbulent")
    return r"\text{%s in both cases}" % word[0] if word[0] == word[1] else r"\text{%s at first and %s later}" % tuple(word)


def _p08_graph_judge(p, opts):
    """Sample the plotted function from the force balance and classify its shape."""
    fall = lambda t: 1 - sp.exp(-t)                    # solves dv/dt = 1 - v, v(0) = 0
    vt = lambda r, eta: _p08_net(r, 3, 1, eta, _P08_X)
    f = {("the speed of the ball", "time"): fall, ("the viscous force on the ball", "time"): lambda t: 6 * fall(t),
         ("the acceleration of the ball", "time"): lambda t: 1 - fall(t),
         ("the viscous force on the ball", "its speed"): lambda v: 6 * v,
         ("the terminal speed", "the radius of the ball"): lambda r: _p08_root(vt(r, 1)),
         ("the terminal speed", "the square of the radius of the ball"): lambda q: _p08_root(vt(sp.sqrt(q), 1)),
         ("the terminal speed", "the coefficient of viscosity of the liquid"): lambda e: _p08_root(vt(1, e))}[(p["yy"], p["xx"])]
    xs = [sp.Integer(k) for k in (1, 2, 4)]
    ys = [f(x) for x in xs]
    same = lambda g: len({sp.simplify(g(x, y)) for x, y in zip(xs, ys)}) == 1
    if same(lambda x, y: y / x):
        shape = "a straight line through the origin"
    elif same(lambda x, y: y / x**2):
        shape = "a parabola that starts at the origin"
    elif same(lambda x, y: y * x):
        shape = "a rectangular hyperbola"
    else:
        shape = "a curve that rises ever more slowly and levels off" if ys[0] < ys[1] < ys[2] else "a curve that falls ever more slowly towards zero"
    if shape == "a rectangular hyperbola" and any("falls ever more slowly" in (o["latex"] if isinstance(o, dict) else str(o)) for o in opts):
        raise AssertionError("P08 graph: hyperbola and decay-to-zero both offered")
    return r"\text{%s}" % shape


_P08_FACTS = {
    "The pressure is the same at all points of one horizontal level in a connected liquid at rest": 1,
    "Extra pressure applied to an enclosed liquid is passed on equally in all directions": 1,
    "Liquids become less viscous when they are heated": 1,
    "Gases become more viscous when they are heated": 1,
    "Two streamlines of a steady flow never cross": 1,
    "The nature of the flow in a pipe is decided by the Reynolds number": 1,
    "In a horizontal pipe the pressure of a non-viscous liquid is lower where it moves faster": 1,
    "The buoyant force on a body fully under water does not depend on its depth": 1,
    "Bernoulli's equation applies to the steady flow of a non-viscous, incompressible liquid": 1,
    "A ball that falls at its terminal velocity has zero acceleration": 1,
    "A ball falling through oil has a greater terminal velocity when the oil is warmer": 1,
    "The pressure at the bottom of an open vessel depends on the depth of the liquid and not on the shape of the vessel": 1,
    "Liquids become more viscous when they are heated": 0,
    "The buoyant force on a body equals its own weight whether it floats or sinks": 0,
    "In a pipe of varying width a liquid moves faster where the pipe is wider": 0,
    "The terminal velocity of a ball is proportional to its radius": 0,
    "The speed of the liquid leaving a small hole in an open tank depends on the density of the liquid": 0,
    "Bernoulli's equation is an expression of the conservation of momentum": 0,
    "Streamline flow occurs only when the Reynolds number is very large": 0,
    "A ball thrown fast into oil has a greater terminal velocity than one released from rest": 0,
    "When ice floating in pure water melts, the water level rises": 0,
    "A hydraulic lift gives out more work than is put in": 0,
}


def _p08_pair_judge(p, opts):
    t = (_P08_FACTS[p["s1"]], _P08_FACTS[p["s2"]])
    return {(1, 1): r"\text{Both I and II are true}", (1, 0): r"\text{I is true but II is false}",
            (0, 1): r"\text{I is false but II is true}", (0, 0): r"\text{Both I and II are false}"}[t]


def _p08_select_judge(p, opts):
    true = [L for L in "PQRS" if _P08_FACTS[p[L]]]
    return {o["id"] for o in opts if re.findall(r"\b[PQRS]\b", o["latex"]) == true}


# assertion -> true?; reason -> (true?, start of the assertion that it explains)
_P08_ASSERTIONS = {
    "Pressing the brake pedal of a car lightly can produce a large force at the wheels": 1,
    "A steel ship floats although a solid steel ball sinks": 1,
    "Large raindrops reach the ground faster than fine drizzle": 1,
    "The stream of water from a tap becomes narrower as it falls": 1,
    "Honey flows more easily on a hot day": 1,
    "A roof can be lifted off a house during a storm": 1,
    "Pressure multiplied by time has the same dimensions as the coefficient of viscosity": 1,
    "An error of 1 percent in the radius of a ball gives an error of 2 percent in its calculated terminal velocity": 1,
    "A body weighs less in water than in air": 1,
    "Dam walls are made thicker at the bottom": 1,
    "The viscosity of air increases when it is heated": 1,
    "Water leaves a hole near the bottom of a tank faster than one near the top": 1,
    "A ball falling at terminal velocity has no net force on it": 1,
    "The terminal velocity of a ball depends on the speed with which it is thrown into the liquid": 0,
    "A floating block of wood would sink deeper in the same water on the Moon": 0,
    "The speed of water in a full horizontal pipe is greater where the pipe is wider": 0,
}
_P08_REASONS = {
    "Pressure applied to an enclosed liquid is transmitted undiminished to every part of it": (1, "Pressing the brake"),
    "The mean density of the ship with the air inside it is less than that of water": (1, "A steel ship"),
    "The terminal velocity of a drop increases with its radius": (1, "Large raindrops"),
    "The volume of water crossing every section of the stream each second is the same": (1, "The stream of water"),
    "The viscosity of a liquid decreases when its temperature rises": (1, "Honey flows"),
    "The pressure in a horizontal air stream is lower where its speed is higher": (1, "A roof"),
    "The coefficient of viscosity is the tangential force per unit area divided by the velocity gradient": (1, "Pressure multiplied"),
    "The terminal velocity of a ball is inversely proportional to its radius": (0, None),
    "The buoyant force on an immersed body equals the weight of the body": (0, None),
    "The pressure in a liquid decreases with depth": (0, None),
    "The Reynolds number has no dimensions": (1, None),
    "Two streamlines of a steady flow never cross": (1, None),
    "Ice floats on water because it is less dense": (1, None),
    "At terminal velocity the weight of the ball is balanced by the drag and the buoyant force": (1, None),
    "The weight of the block and the buoyant force are both proportional to the acceleration due to gravity": (1, None),
    "The volume of an incompressible liquid entering a pipe each second equals the volume leaving it": (1, None),
}


def _p08_reason_judge(p, opts):
    a_true, (r_true, about) = _P08_ASSERTIONS[p["A"]], _P08_REASONS[p["R"]]
    if not a_true:
        return r"\text{A is false but R is true}" if r_true else r"\text{Both A and R are false}"
    if not r_true:
        return r"\text{A is true but R is false}"
    return r"\text{A and R are true; R explains A}" if about and p["A"].startswith(about) else r"\text{A and R are true; R does not explain A}"


# ---- Phase-20 P09 · Thermal Expansion judges (independent of units/P09.py) ----
def _p09_rx(text):
    """Printed phrase -> regex. `#` captures a number, `&` a word, `@` skips text;
    everything else, units included, must match literally."""
    return re.escape(text).replace(r"\#", r"([\d.]+)").replace("#", r"([\d.]+)").replace(r"\&", r"([^{}]+)").replace("&", r"([^{}]+)").replace("@", ".*?")


def _p09_spec(need, compute, words=(), text=False, counts=None, **params):
    """SPEC whose stem must also contain every phrase of `need`."""
    spec = {"params": {k: _p09_rx(v) for k, v in params.items()}, "strings": tuple(words), "compute": compute,
            "check_stem": lambda s, p: all(x in s for x in need)}
    if text:
        spec["text"] = True
    if counts:
        spec["counts"] = counts
    return spec


def _p09_compare_judge(p, opts):
    return r"\text{in vessel A}" if p["pa"] < p["pb"] else r"\text{in vessel B}"


def _p09_twostep_judge(p, opts):
    if p["metal"] not in ("copper", "steel", "brass", "aluminium", "iron", "nickel"):
        raise AssertionError(f"P09 two-step metal {p['metal']!r}")
    if (p["dv"], p["sv"]) not in (("increased", "raises"), ("decreased", "lowers")) or p["dv2"] != p["dv"]:
        raise AssertionError(f"P09 two-step direction words {p['dv']!r} {p['dv2']!r} {p['sv']!r}")
    # Delta T is the positive step amount; cooling therefore takes the minus form.
    return r"$\Delta L_1[1+\alpha\Delta T]$" if p["dv"] == "increased" else r"$\Delta L_1[1-\alpha\Delta T]$"


def _p09_clock_judge(p, opts=None):
    if (p["dir"], p["verb"]) not in (("rises", "loses"), ("falls", "gains")):
        raise AssertionError(f"P09 clock direction words {p['dir']!r} {p['verb']!r}")
    return 86400 * p["p"] * p["dT"] / (2 * 10**6)


def _p09_ring_judge(p, opts=None):
    if p["dir"] != "heated":
        raise AssertionError(f"P09 ring direction {p['dir']!r} (the ring must expand to fit the bangle)")
    if not p["D"] > p["d"]:
        raise AssertionError("P09 ring: bangle diameter not greater than ring inner diameter")
    return p["T0"] + (p["D"] - p["d"]) * 10**6 / (p["d"] * p["p"])


def _p09_finlen_judge(p, opts=None):
    dT = p["T2"] - p["T1"]
    if p["dir"] not in ("heated", "cooled") or dT == 0 or (dT > 0) != (p["dir"] == "heated"):
        raise AssertionError(f"P09 final-length direction {p['dir']!r} against {p['T1']}->{p['T2']}")
    return p["L0"] * (1 + p["p"] * dT / 10**6)


def _p09_bimetal_judge(p, opts):
    hi, lo = (p["m1"], p["m2"]) if p["p1"] > p["p2"] else (p["m2"], p["m1"])
    return r"\text{the %s strip}" % (hi if p["heated"] else lo)


_P09_DENSITY_ASKS = {
    "The density of water is maximum at": "4",
    "The volume of a given mass of water is minimum at": "4",
    "A fixed mass of water occupies the smallest volume at": "4",
    "Water is densest at": "4",
    "The temperature of maximum density of water is": "4",
    "Cooling water from room temperature, it keeps contracting until it reaches": "4",
    "Between 0 and 100 degrees Celsius, water has its smallest density at": "100",
    "Between the freezing and boiling points, water is least dense at": "100",
    "Heated steadily all the way to boiling, water becomes least dense at": "100",
}


def _p09_density_max_judge(p, opts):
    if p["ask"] not in _P09_DENSITY_ASKS:
        raise AssertionError(f"P09 density-max stem {p['ask']!r}")
    return r"$%s^\circ\text{C}$" % _P09_DENSITY_ASKS[p["ask"]]


def _p09_water_brim_judge(p, opts):
    if p["T0"] != 4:
        raise AssertionError(f"P09 water-brim starting temperature {p['T0']!r}")
    a = p["action"].strip()
    if a == "kept at exactly 4 degrees Celsius":
        return r"\text{stay exactly at the brim}"
    if a in ("heated gently", "cooled below 4 degrees Celsius"):
        return r"\text{overflow}"
    raise AssertionError(f"P09 water-brim action {a!r}")


_P09_SHAPES = {
    "origin": r"\text{a straight line through the origin}",
    "offset": r"\text{a straight line that does not pass through the origin}",
    "decay": r"\text{a curve that falls ever more slowly towards zero}",
}
_P09_GRAPH_FACTS = {
    ("the length of the rod", "the temperature"): "offset",
    ("the volume of the block", "the temperature"): "offset",
    ("the increase in length", "the rise in temperature"): "origin",
    ("the increase in volume", "the rise in temperature"): "origin",
    ("the mass of the rod", "the temperature"): "offset",
}


def _p09_graph_judge(p, opts):
    return _P09_SHAPES[_P09_GRAPH_FACTS[p["yy"], p["xx"]]]


_P09_FACTS = {
    "A hole in a heated metal plate becomes larger": 1,
    "For an isotropic solid the cubical coefficient is three times the linear coefficient": 1,
    "The apparent expansion of a liquid is less than its real expansion": 1,
    "The density of water is maximum near 4 degrees Celsius": 1,
    "A vessel filled to the brim with water at 4 degrees Celsius overflows when the water is cooled below 4 degrees": 1,
    "A pendulum clock runs slow when its rod is heated": 1,
    "The density of a solid decreases when it is heated": 1,
    "Heating a bimetallic strip puts the metal of larger coefficient on the outer convex side": 1,
    "Two rods keep a constant length difference only when the products of their lengths and coefficients are equal": 1,
    "The apparent coefficient of a liquid can be negative when the vessel expands faster than the liquid": 1,
    "A hole in a heated metal plate becomes smaller as the metal swells into it": 0,
    "For an isotropic solid the areal coefficient is three times the linear coefficient": 0,
    "The apparent expansion of a liquid exceeds its real expansion": 0,
    "Water filled to the brim at 4 degrees Celsius falls in level when cooled below that temperature": 0,
    "A pendulum clock gains time when its rod is heated": 0,
    "The density of a solid increases when it is heated at constant pressure": 0,
    "On heating a bimetallic strip, the metal of smaller coefficient lies on the outer convex side": 0,
    "Two rods of equal length always keep the same length difference at every temperature": 0,
}


def _p09_pair_judge(p, opts):
    t = (_P09_FACTS[p["s1"]], _P09_FACTS[p["s2"]])
    return {(1, 1): r"\text{Both I and II are true}", (1, 0): r"\text{I is true but II is false}",
            (0, 1): r"\text{I is false but II is true}", (0, 0): r"\text{Both I and II are false}"}[t]


# assertion -> true?; reason -> (true?, start of the assertion that it explains)
_P09_ASSERTIONS = {
    "A circular hole in a metal plate grows when the plate is heated": 1,
    "A pendulum clock loses time on a hot day": 1,
    "Water filled to the brim at 4 degrees Celsius overflows when it is cooled to 0 degrees": 1,
    "A liquid appears to expand less in a vessel that itself expands a lot": 1,
    "Two rods can keep the same length difference at every temperature": 1,
    "A heated bimetallic strip bends towards the metal of smaller coefficient": 1,
    "The density of a brass block falls when the block is heated": 1,
    "A river bridge needs expansion gaps in its girders": 1,
    "The cubical coefficient of a solid is twice its linear coefficient": 0,
    "A hole in a heated plate shrinks because the metal expands into it": 0,
    "On cooling below 4 degrees, a vessel brim-full of water falls in level": 0,
    "A pendulum clock gains time when its pendulum rod is heated": 0,
    "A pendulum clock with a heated rod runs slow": 1,
    "The apparent coefficient of a liquid is always greater than its real coefficient": 0,
    "The volume of a heated solid increases": 1,
    "A solid becomes less dense when it is heated": 1,
}
_P09_REASONS = {
    "Every linear dimension of the plate, the diameter of the hole included, increases by the same fraction": (1, "A circular hole"),
    "The period of a pendulum increases with the length of its rod": (1, "A pendulum clock"),
    "The volume of water is minimum at 4 degrees Celsius": (1, "Water filled"),
    "Part of the expansion of the liquid is taken up by the growing capacity of the vessel": (1, "A liquid appears"),
    "Their increases in length are equal for every temperature rise": (1, "Two rods can"),
    "The metal of larger coefficient expands more and forms the longer outer arc": (1, "A heated bimetallic"),
    "Its volume increases while its mass remains the same": (1, "The density of a brass"),
    "The girders become longer in summer": (1, "A river bridge"),
    "Each of the three dimensions of the solid grows by the same fraction on heating": (1, None),
    "Every length in the plate, hole diameters included, grows on heating": (1, None),
    "Water expands on cooling below 4 degrees": (1, None),
    "The time period of a pendulum is proportional to the square root of its length": (1, None),
    "The mass of the bob increases with temperature": (0, None),
    "Heating a vessel increases its capacity": (1, None),
    "Water has its greatest density at 4 degrees Celsius": (1, None),
    "The linear coefficient of an isotropic solid is the same in every direction": (1, None),
}


def _p09_reason_judge(p, opts):
    a_true, (r_true, about) = _P09_ASSERTIONS[p["A"]], _P09_REASONS[p["R"]]
    if not a_true:
        if not r_true:
            raise AssertionError("P09 assertion-reason row has both sentences false")
        return r"\text{A is false but R is true}"
    if not r_true:
        return r"\text{A is true but R is false}"
    return r"\text{A and R are true; R explains A}" if about and p["A"].startswith(about) else r"\text{A and R are true; R does not explain A}"


# ── Phase 20 P10 — Transmission of Heat SPEC helpers/judges ──────────────────
# _p10_spec mirrors _p09_spec (# number capture, & word capture, @ skip).

def _p10_spec(need, compute, words=(), text=False, counts=None, **params):
    return _p09_spec(need, compute, words=words, text=text, counts=counts, **params)


def _p10_wien_judge(p):
    bnm = sp.Rational(29, 10) * 10**6        # Wien constant in nm·K
    if p["nmform"]:
        return bnm / p["v"]
    TK = p["v"] + 273 if p["Cform"] else p["v"]
    return bnm / TK


def _p10_keq_judge(p):
    if p["series"]:
        return 2 * p["k1"] * p["k2"] / (p["k1"] + p["k2"])
    return (p["k1"] + p["k2"]) / 2


_P10_COND_GOLDS = {
    "Two cylindrical rods are cut from the same copper stock, one three times as long as the other. The thermal conductivity of the longer rod is": r"\text{the same as that of the shorter rod}",
    "In steady conduction the heat current depends on": r"\text{conductivity, area, temperature difference and length}",
    "Doubling the length of a rod, everything else unchanged, makes the steady heat current": r"\text{one-half of its earlier value}",
    "The SI unit of thermal conductivity is": r"\mathrm{W\,m^{-1}K^{-1}}",
}


def _p10_cond_judge(p, opts):
    if p["ask"] not in _P10_COND_GOLDS:
        raise AssertionError(f"P10 conductivity-concept stem {p['ask']!r}")
    return _P10_COND_GOLDS[p["ask"]]


_P10_KIRCHHOFF_GOLDS = {
    "A perfect black body has emissivity exactly": r"100\%",
    "Kirchhoff's law says that a surface which absorbs radiation strongly at a wavelength also": r"\text{emits strongly at that wavelength}",
    "A polished metal surface stays relatively cool in sunlight mainly because it": r"\text{absorbs and emits radiation poorly}",
    "Good absorbers of thermal radiation are generally": r"\text{good emitters of thermal radiation}",
}


def _p10_kirchhoff_judge(p, opts):
    if p["ask"] not in _P10_KIRCHHOFF_GOLDS:
        raise AssertionError(f"P10 kirchhoff-concept stem {p['ask']!r}")
    return _P10_KIRCHHOFF_GOLDS[p["ask"]]


# ── Phase 20 P11 — Thermodynamics SPEC helpers/judges ────────────────────────
# Stems print rationals as \dfrac{a}{b}; _latex_num cannot parse \dfrac, so
# fraction-bearing params are captured as strings and parsed by _p11_frac.

def _p11_frac(s):
    """Parse a stem-printed rational: \\dfrac{a}{b} or a plain integer."""
    t = s.strip()
    m = re.fullmatch(r"\\dfrac\{(\d+)\}\{(\d+)\}", t)
    if m:
        return sp.Rational(int(m.group(1)), int(m.group(2)))
    m = re.fullmatch(r"(\d+)", t)
    if m:
        return sp.Integer(int(m.group(1)))
    raise AssertionError(f"P11: unparseable printed rational {s!r}")


def _p11_spec(need, compute, words=(), text=False, counts=None, raw=None, optional=None, **params):
    """_p09_spec wrapper: raw single-group regex overrides plus optional
    numeric defaults for params absent in some stem variants."""
    spec = _p09_spec(need, compute, words=words, text=text, counts=counts, **params)
    if raw:
        spec["params"].update(raw)
    if optional:
        spec["optional"] = optional
    return spec


def _p12_spec(need, compute, words=(), text=False, counts=None, raw=None, optional=None, **params):
    """_p09_spec wrapper (P12 alias of the _p11_spec pattern)."""
    spec = _p09_spec(need, compute, words=words, text=text, counts=counts, **params)
    if raw:
        spec["params"].update(raw)
    if optional:
        spec["optional"] = optional
    return spec


def _p11_isobaric_judge(p):
    g = _p11_frac(p["gamma"])
    return 1 / g if p["code"] else 1 - 1 / g


def _p11_adiabatic_gamma_judge(p):
    vf = _p11_frac(p["vf"])          # V2/V1 as printed in the stem
    return 1 + sp.log(p["t2"] / p["t1"]) / sp.log(1 / vf)


def _p11_adiabatic_temperature_judge(p):
    g = _p11_frac(p["gamma"])
    vf = _p11_frac(p["vf"])          # V2/V1 as printed in the stem
    return p["t1"] * (1 / vf) ** (g - 1)


_P11_VRMS_FACTORS = {"press": sp.Integer(1), "m4": sp.Integer(2), "m9": sp.Integer(3),
                     "r4": sp.Rational(1, 2), "r9": sp.Rational(1, 3)}


def _p11_vrms_judge(p):
    flags = [k for k in ("press", "m4", "m9", "r4", "r9") if p[k]]
    if len(flags) != 1:
        raise AssertionError(f"P11 vrms-scaling flags {flags}")
    return p["v"] * _P11_VRMS_FACTORS[flags[0]]


def _p11_gamma_from_f_judge(p):
    s = p["fshape"]
    fmap = {"monoatomic": 3, "rigid diatomic": 5, "polyatomic": 6}
    if s.isdigit():
        f = int(s)
    elif s in fmap:
        f = fmap[s]
    else:
        raise AssertionError(f"P11 gamma-from-f token {s!r}")
    return 1 + sp.Rational(2, f)


def _p11_first_law_numeric_judge(p):
    if p["k2"]:
        if not p["k1"]:
            raise AssertionError("P11 first-law-numeric kind flag mismatch (k2 without du)")
        return p["du"] + p["w"]
    if p["k1"]:
        return p["q"] - p["du"]
    return p["q"] - p["w"]


def _p11_isothermal_work_judge(p):
    # The volume factor, the argument of the printed ln, and its printed
    # value must agree (2 <-> ln 2 = 0.693, 3 <-> ln 3 = 1.099); trebling any
    # one print alone is rejected. The key is the exact product rounded to
    # the nearest joule (the generator prints three-decimal logarithms).
    if p["lnarg"] != p["lnv"] or (p["lnv"], p["lnval"]) not in ((2, sp.Rational(693, 1000)), (3, sp.Rational(1099, 1000))):
        raise AssertionError(f"P11 isothermal-work ln prints {p['lnv']}, {p['lnarg']}, {p['lnval']}")
    x = p["n"] * sp.Rational(8314, 1000) * p["T"] * p["lnval"]
    return sp.Integer(int(x + sp.Rational(1, 2))) if x >= 0 else -sp.Integer(int(-x + sp.Rational(1, 2)))


def _e07_spec(need, compute, words=(), text=False, counts=None, raw=None, rawnames=(), optional=None, **params):
    """_p09_spec wrapper: raw single-group regex overrides, string-kept raw
    params (spec["raw"]), and optional defaults for params absent in some
    stem variants (mirrors _p11_spec, plus rawnames)."""
    spec = _p09_spec(need, compute, words=words, text=text, counts=counts, **params)
    if raw:
        spec["params"].update(raw)
    if rawnames:
        spec["raw"] = tuple(rawnames)
    if optional:
        spec["optional"] = optional
    return spec


def _e07_vrefp(s):
    """Parse the printed comparator reference: a signed integer, or '<n>\\sqrt{3}'."""
    t = s.strip()
    m = re.fullmatch(r"(\d+)\\sqrt\{3\}", t)
    if m:
        return sp.Integer(int(m.group(1))) * sp.sqrt(3)
    return sp.Rational(t)


def _e07_comparator_angle_judge(p):
    if p["lo"] + p["hi"] != 1:
        raise AssertionError("E07 comparator-angle: stem must state exactly one of output is high/low")
    vref = p["vrefp"]   # numeric path: _latex_num parses signed ints and n*sqrt(3)
    high = 180 - 2 * sp.deg(sp.asin(vref / p["vm"]))
    return sp.simplify(360 - high) if p["lo"] else sp.simplify(high)


def _e07_saturation_judge(p):
    if p["cfg0"]:
        ideal = (1 + p["rf"] / p["r1"]) * p["vin"]
    else:
        ideal = -(p["rf"] / p["r1"]) * p["vin"]
    if abs(ideal) <= p["vsat"]:
        raise AssertionError(f"E07 saturation-clip: ideal {ideal} inside the rails {p['vsat']}")
    return p["vsat"] if ideal > 0 else -p["vsat"]


def _e07_comparator_sign_judge(p):
    if p["vp"] == p["vm"]:
        raise AssertionError("E07 comparator-sign: v+ == v- has no defined saturation sign")
    return p["vsat"] if p["vp"] > p["vm"] else -p["vsat"]


def _e07_gain_bandwidth_judge(p):
    ftk = p["ft"] * 1000
    if p["kbw"] and p["kgain"]:
        raise AssertionError("E07 gain-bandwidth: both ask flags set")
    if p["kbw"]:
        return ftk / p["gain"]
    return ftk / p["bw"]


_E07_PHASE_GOLDS = {
    'Which op-amp configuration gives an output exactly in phase with the input (a $0^\\circ$ phase shift)?': '\\text{non-inverting amplifier}',
    'Which op-amp configuration gives an output exactly inverted relative to the input (a $180^\\circ$ phase shift)?': '\\text{inverting amplifier}',
    'Which op-amp configuration gives an output that leads the input by $90^\\circ$?': '\\text{integrator}',
    'Which op-amp configuration gives an output that lags the input by $90^\\circ$?': '\\text{differentiator}',
}


def _e07_phase_judge(p, opts=None):
    if p["ask"] not in _E07_PHASE_GOLDS:
        raise AssertionError(f"E07 phase-config stem {p['ask']!r}")
    return _E07_PHASE_GOLDS[p["ask"]]


_E07_IDEAL_GOLDS = {
    'Which set correctly lists the idealized properties of an op-amp?': '\\text{infinite open-loop gain, infinite input resistance, zero output resistance}',
    'Which of the following is NOT a property of an ideal op-amp?': '\\text{an output resistance of } 75\\,\\Omega',
    'The CMRR of an ideal op-amp is': '\\infty',
    'An ideal op-amp draws input current': '\\text{exactly zero}',
}


def _e07_ideal_judge(p, opts=None):
    if p["ask"] not in _E07_IDEAL_GOLDS:
        raise AssertionError(f"E07 ideal-specs stem {p['ask']!r}")
    return _E07_IDEAL_GOLDS[p["ask"]]


_E07_VIRTUAL_GOLDS = {
    'For an op-amp with very large (but finite) open-loop gain, the virtual-short relation $v_- \\approx v_+$ holds when': '\\text{negative feedback is applied and the output is not saturated}',
    'Which condition destroys the virtual-short approximation?': '\\text{positive feedback driving the output into saturation}',
    'In an inverting amplifier with the $+$ input grounded, the inverting-node voltage is approximately': '\\text{0 V (a virtual ground)}',
    'The virtual-short condition $v_- = v_+$ rests on the ideal assumption that the op-amp inputs draw': '\\text{no current}',
}


def _e07_virtual_judge(p, opts=None):
    if p["ask"] not in _E07_VIRTUAL_GOLDS:
        raise AssertionError(f"E07 virtual-short stem {p['ask']!r}")
    return _E07_VIRTUAL_GOLDS[p["ask"]]


_E07_CONFIG_GOLDS = {
    'Replacing the feedback resistor $R_f$ by a capacitor in an inverting amplifier produces': '\\text{an integrator}',
    'Replacing the input resistor $R_1$ by a capacitor in an inverting amplifier produces': '\\text{a differentiator}',
    'An op-amp with $R_f = 0$ (output tied straight back to the inverting input) works as': '\\text{a voltage follower (buffer)}',
    'An op-amp used with no feedback network at all works as': '\\text{a comparator}',
    'A square-wave input is applied to an op-amp integrator. The output waveform is': '\\text{a triangular wave}',
    'A square-wave input is applied to an op-amp differentiator. The output waveform consists of': '\\text{narrow spikes at each edge}',
}


def _e07_config_judge(p, opts=None):
    if p["ask"] not in _E07_CONFIG_GOLDS:
        raise AssertionError(f"E07 config-elements stem {p['ask']!r}")
    return _E07_CONFIG_GOLDS[p["ask"]]


_E07_741_GOLDS = {
    'The slew rate of a typical 741 op-amp is about': '\\text{0.5 V}/\\mu\\text{s}',
    'The open-loop differential gain of a typical 741 op-amp is about': '2 \\times 10^5',
    'The input resistance of a typical 741 op-amp is about': '\\text{2 M}\\Omega',
    'The output resistance of a typical 741 op-amp is about': '\\text{75 }\\Omega',
}


def _e07_741_judge(p, opts=None):
    if p["ask"] not in _E07_741_GOLDS:
        raise AssertionError(f"E07 741-specs stem {p['ask']!r}")
    return _E07_741_GOLDS[p["ask"]]


def _p11_refrigerator_judge(p):
    if p["mode1"]:
        thk, tck = p["th"], p["tc"]
    else:
        thk, tck = p["th"] + 273, p["tc"] + 273
    return tck / (thk - tck)


_P11_FIRST_LAW_GOLDS = {
    "Which quantity does the first law of thermodynamics state is conserved in every process?": r"\text{energy}",
    "The Zeroth law of thermodynamics introduces and defines": r"\text{temperature, through thermal equilibrium}",
    "In the physics sign convention ΔQ = ΔU + W, the term W denotes": r"\text{the work done by the system}",
    "For an ideal gas, internal energy U depends on": r"\text{temperature only}",
}


def _p11_first_law_statement_judge(p, opts):
    if p["ask"] not in _P11_FIRST_LAW_GOLDS:
        raise AssertionError(f"P11 first-law-statement stem {p['ask']!r}")
    return _P11_FIRST_LAW_GOLDS[p["ask"]]


_P11_ADIABAT_GOLDS = {
    "On a P–V diagram, adiabats for helium and for nitrogen pass through a common point. The steeper adiabat is the one for": r"\text{helium}",
    "On a P–V diagram, adiabats for argon and for oxygen pass through a common point. The steeper adiabat is the one for": r"\text{argon}",
    "On a P–V diagram, adiabats for neon and for carbon dioxide pass through a common point. The shallower adiabat is the one for": r"\text{carbon dioxide}",
    "On a P–V diagram, adiabats for hydrogen and for helium pass through a common point. The shallower adiabat is the one for": r"\text{hydrogen}",
}


def _p11_adiabat_judge(p, opts):
    if p["ask"] not in _P11_ADIABAT_GOLDS:
        raise AssertionError(f"P11 adiabat-steepness stem {p['ask']!r}")
    return _P11_ADIABAT_GOLDS[p["ask"]]


_P11_HEATING_GOLDS = {
    "On a temperature versus heat-supplied graph for a substance heated at a steady rate, a horizontal segment represents": r"\text{a change of state at constant temperature}",
    "On a temperature versus heat-supplied graph, the slope of a sloping segment in a single phase is governed by": r"\text{the reciprocal of the heat capacity}",
    "On a temperature versus heat-supplied graph, a steeper sloping segment (same mass) indicates": r"\text{a smaller heat capacity}",
    "On a temperature versus heat-supplied graph, a flat segment after a sloping liquid segment represents": r"\text{boiling at constant temperature}",
}


def _p11_heating_curve_judge(p, opts):
    if p["ask"] not in _P11_HEATING_GOLDS:
        raise AssertionError(f"P11 heating-curve stem {p['ask']!r}")
    return _P11_HEATING_GOLDS[p["ask"]]


_P11_SECOND_LAW_GOLDS = {
    "Which of the following is the Kelvin–Planck statement of the second law?": r"\text{no cyclic engine can convert heat entirely into work}",
    "Which of the following is the Clausius statement of the second law?": r"\text{heat never flows from cold to hot by itself}",
    "A proposed engine absorbs heat from a single reservoir and converts it entirely into work in a cycle. This device is impossible because it violates": r"\text{the Kelvin–Planck statement}",
    "A proposed device transfers heat from a cold body to a hot body with no work input and no other change. This device is impossible because it violates": r"\text{the Clausius statement}",
}


def _p11_second_law_judge(p, opts):
    if p["ask"] not in _P11_SECOND_LAW_GOLDS:
        raise AssertionError(f"P11 second-law stem {p['ask']!r}")
    return _P11_SECOND_LAW_GOLDS[p["ask"]]


_P11_FREE_EXPANSION_GOLDS = {
    "An ideal gas expands freely into an evacuated chamber (no external pressure). Its temperature": r"\text{remains unchanged}",
    "In the free expansion of an ideal gas into vacuum, the change in internal energy ΔU is": r"\text{zero}",
    "For the free expansion of an ideal gas, the relation PV^γ = const": r"\text{does not apply, as the process is irreversible}",
    "In a free expansion, the heat absorbed Q and the work done by the gas W are": r"\text{Q = 0 and W = 0}",
}


def _p11_free_expansion_judge(p, opts):
    if p["ask"] not in _P11_FREE_EXPANSION_GOLDS:
        raise AssertionError(f"P11 free-expansion stem {p['ask']!r}")
    return _P11_FREE_EXPANSION_GOLDS[p["ask"]]


_P10_SHAPES = {
    "origin": r"\text{a straight line through the origin}",
    "offset": r"\text{a straight line that does not pass through the origin}",
    "decay": r"\text{a curve that falls ever more slowly towards zero}",
    "steep": r"\text{a curve that rises ever more steeply}",
    "parabola": r"\text{a parabola opening upwards}",
}
_P10_GRAPH_FACTS = {
    ("the power radiated by a black body", "its absolute temperature"): "steep",
    ("the power radiated by a black body", "the fourth power of its absolute temperature"): "origin",
    ("the excess temperature of a cooling body", "the time"): "decay",
    ("the heat current through a rod", "the temperature difference across the rod"): "origin",
    ("the wavelength of maximum emission", "the absolute temperature"): "decay",
    ("the heat current through a rod", "the length of the rod"): "decay",
}


def _p10_graph_judge(p, opts):
    return _P10_SHAPES[_P10_GRAPH_FACTS[p["yy"], p["xx"]]]


_P10_FACTS = {
    "In the steady state the heat current is the same at every cross-section of a joined rod": 1,
    "The thermal resistance of a rod increases with its length": 1,
    "A good absorber of radiation is also a good emitter at the same wavelength": 1,
    "The peak emission wavelength decreases as the temperature rises": 1,
    "Radiated power is proportional to the fourth power of absolute temperature": 1,
    "Equal-thickness series slabs have the harmonic mean as equivalent conductivity": 1,
    "Thermal conductivity depends mainly on the length of the rod": 0,
    "The heat current through a rod is directly proportional to its length": 0,
    "A perfect reflector is a strong emitter of thermal radiation": 0,
    "The peak wavelength is proportional to absolute temperature": 0,
    "Doubling the absolute temperature doubles the radiated power": 0,
    "In series slabs the temperature drop is the same across each slab whatever their conductivities": 0,
}


def _p10_pair_judge(p, opts):
    t = (_P10_FACTS[p["s1"]], _P10_FACTS[p["s2"]])
    return {(1, 1): r"\text{Both I and II are true}", (1, 0): r"\text{I is true but II is false}",
            (0, 1): r"\text{I is false but II is true}", (0, 0): r"\text{Both I and II are false}"}[t]


_P10_ASSERTIONS = {
    "A body cools faster the larger its excess temperature above the surroundings": 1,
    "Two slabs in series carry the same steady heat current at every section": 1,
    "A black body at higher temperature peaks at a shorter wavelength": 1,
    "A polished surface is a poor absorber and therefore also a poor emitter": 1,
    "In series slabs of equal thickness the temperature drops are in the inverse ratio of the conductivities": 1,
    "Doubling the absolute temperature of a black body doubles its radiated power": 0,
    "The thermal conductivity of copper rises when the rod is made longer": 0,
    "The steady heat current through a rod does not depend on its cross-sectional area": 0,
    "A good absorber of radiation is a good emitter of radiation": 1,
}
_P10_REASONS = {
    "Newton's law makes the cooling rate proportional to the excess temperature": (1, "A body cools faster"),
    "In steady state no heat accumulates anywhere, so the current is the same throughout": (1, "Two slabs in series"),
    "Wien's law makes the peak wavelength inversely proportional to absolute temperature": (1, "A black body at higher"),
    "Kirchhoff's law equates emissivity and absorptivity at each wavelength": (1, "A polished surface"),
    "The same current flows through both slabs": (1, "In series slabs of equal thickness"),
    "Radiated power varies as the fourth power of absolute temperature": (1, None),
    "Conductivity depends on the material and its temperature, not on the rod's dimensions": (1, None),
    "From Fourier's law the heat current is directly proportional to the cross-sectional area": (1, None),
    "Thermal conductivity is a property of the material": (1, None),
}


def _p10_reason_judge(p, opts):
    a_true, (r_true, about) = _P10_ASSERTIONS[p["A"]], _P10_REASONS[p["R"]]
    if not a_true:
        if not r_true:
            raise AssertionError("P10 assertion-reason row has both sentences false")
        return r"\text{A is false but R is true}"
    if not r_true:
        return r"\text{A is true but R is false}"
    return r"\text{A and R are true; R explains A}" if about and p["A"].startswith(about) else r"\text{A and R are true; R does not explain A}"



_P12_PARALLEL_GOLDS = {
    'Two plane mirrors face each other in parallel, and a point object is placed between them. The number of images formed altogether is': '\\text{infinitely many}',
    'A small candle is placed between two large parallel plane mirrors facing each other. Ignoring absorption in the glass, the images formed are': '\\text{infinitely many}',
    'As the angle between two plane mirrors is made smaller and smaller, the count of images grows without bound. With the mirrors exactly parallel (angle zero) the number of images is': '\\text{infinitely many}',
    'Two identical plane mirrors are mounted parallel and facing, with an object between them. In the ideal perfectly reflecting limit, the number of distinct images is': '\\text{infinitely many}',
}

def _p12_parallel_judge(p, opts):
    if p["ask"] not in _P12_PARALLEL_GOLDS:
        raise AssertionError(f"P12 tx_parallel_mirror_images stem {p['ask']!r}")
    return _P12_PARALLEL_GOLDS[p["ask"]]

_P12_LATERAL_GOLDS = {
    'The image of a printed page in a plane mirror has its left and right interchanged, while up and down are not. This left-right interchange is called': '\\text{lateral inversion}',
    'An arrow pointing toward the right is placed before a vertical plane mirror. Its image arrow points': '\\text{to the left}',
    'Which property names the left-right reversal seen in every plane-mirror image?': '\\text{lateral inversion}',
    "A person raises their right hand before a plane mirror. In the image, the raised hand appears to be the person's": '\\text{left hand}',
}

def _p12_lateral_judge(p, opts):
    if p["ask"] not in _P12_LATERAL_GOLDS:
        raise AssertionError(f"P12 tx_lateral_inversion stem {p['ask']!r}")
    return _P12_LATERAL_GOLDS[p["ask"]]

_P12_WATER_GOLDS = {
    'When a concave mirror is placed wholly beneath the surface of water, its focal length there, as compared with in air, is': '\\text{unchanged}',
    'A convex mirror works in air, and is then taken completely under oil. Its focal length': '\\text{remains unchanged}',
    "Unlike a lens, a spherical mirror's focal length when immersed in a liquid is": '\\text{unchanged}',
    'A spherical mirror whose radius of curvature measures 50 cm is lowered under water. The magnitude of its focal length there is': '\\text{still 25 cm}',
}

def _p12_water_judge(p, opts):
    if p["ask"] not in _P12_WATER_GOLDS:
        raise AssertionError(f"P12 tx_mirror_in_water stem {p['ask']!r}")
    return _P12_WATER_GOLDS[p["ask"]]

_P12_CONVEX_NATURE_GOLDS = {
    'A real object is placed at an arbitrary distance in front of a convex mirror. The image formed is always': '\\text{virtual, upright and diminished}',
    'An object beyond the focal point of a convex mirror forms an image that is': '\\text{virtual, upright and diminished}',
    'A real object close to the pole of a convex mirror, well within its focal length, forms an image that is': '\\text{virtual, upright and diminished}',
    'For any real object position, the image given by a convex mirror is': '\\text{virtual, upright and diminished}',
}

def _p12_convex_nature_judge(p, opts):
    if p["ask"] not in _P12_CONVEX_NATURE_GOLDS:
        raise AssertionError(f"P12 tx_convex_image_nature stem {p['ask']!r}")
    return _P12_CONVEX_NATURE_GOLDS[p["ask"]]

def _p12_nonint_judge(p):
    return sp.Integer(int(sp.floor(360 / p["th"])))


def _p12_angle_from_images_judge(p):
    if not p["int360"]:
        raise AssertionError("P12 angle-from-images: integer-m clause missing")
    return sp.Rational(360, 1) / (p["n"] + 1)


SPECS = {
    # E07
    "inverting_gain": {
        "params": {"R1": r"R_1=(\d+)", "Rf": r"R_f=(\d+)"},
        "compute": lambda p: -p["Rf"] / p["R1"],
    },
    "non_inverting_gain": {
        "params": {"R1": r"R_1=(\d+)", "Rf": r"R_f=(\d+)"},
        "compute": lambda p: 1 + p["Rf"] / p["R1"],
    },
    "virtual_ground_vo": {
        "params": {"R1": r"R_1=(\d+)", "Rf": r"R_f=(\d+)", "Vin": r"in\}\}=(\d+)"},
        "compute": lambda p: -p["Rf"] * p["Vin"] / p["R1"],
    },
    "cmrr_db": {
        "params": {"Ad": r"A_d=(\d+)", "Ac": r"A_c=(\d+)"},
        "compute": lambda p: 20 * sp.log(p["Ad"] / p["Ac"], 10),
    },
    # P12
    "plane_mirror_distance": {
        "params": {"d": r"placed \$(\d+)"},
        "compute": lambda p: 2 * p["d"],
    },
    "inclined_mirrors": {
        "params": {"theta": r"theta = (\d+)"},
        "compute": lambda p: sp.Integer(360) // p["theta"] - 1,
    },
    "spherical_mirror_v": {
        "params": {"f": r"f=(\d+)", "u": r"u=(\d+)"},
        "compute": lambda p: p["u"] * p["f"] / (p["u"] - p["f"]),
    },
    "spherical_mirror_mag": {
        "params": {"f": r"f=(\d+)", "u": r"u=(\d+)"},
        "compute": lambda p: p["f"] / (p["u"] - p["f"]),
    },
    # P12 Phase-20 tx templates (all Tier-2 canonical; 0 in-repo PYQs tagged P12)
    "tx_plane_deviation": _p12_spec(
        ("angle of incidence", "its deviation"),
        lambda p: 180 - 2 * p["i"],
        i=r"angle of incidence $i = #^\circ$"),
    "tx_grazing_reflection_angle": _p12_spec(
        ("with the mirror surface", "measured from the normal"),
        lambda p: 90 - p["ts"],
        ts=r"making an angle of $#^\circ$ with the mirror surface"),
    "tx_mirror_rotation": _p12_spec(
        ("incoming ray stays put", "reflected ray swing"),
        lambda p: 2 * p["th"],
        th=r"turned through $#^\circ$ about an axis perpendicular"),
    "tx_image_approach_speed": _p12_spec(
        ("fixed plane mirror", "approach the walker"),
        lambda p: 2 * p["v"],
        v=r"steady $#\,\text{m/s}$"),
    "tx_moving_mirror_image_speed": _p12_spec(
        ("advances toward an approaching object", "relative to the ground"),
        lambda p: p["a"] + 2 * p["b"],
        b=r"advances toward an approaching object at $#\,\text{m/s}$",
        a=r"object itself moves toward the mirror at $#\,\text{m/s}$"),
    "tx_min_mirror_height": _p12_spec(
        ("vertical plane mirror", "complete image"),
        lambda p: p["H"] / 2,
        H=r"by a $#\,\text{cm}$ tall person",
        d=r"standing $#\,\text{cm}$ away"),
    "tx_two_mirror_deviation": _p12_spec(
        ("two plane mirrors inclined", "angle between the incident ray and the emergent ray"),
        lambda p: 360 - 2 * p["th"],
        th=r"$\theta = #^\circ$"),
    "tx_parallel_mirror_images": _p12_spec((), _p12_parallel_judge, words=("ask",), text=True, ask=r"&"),
    "tx_lateral_inversion": _p12_spec((), _p12_lateral_judge, words=("ask",), text=True, ask=r"&"),
    "tx_inclined_images_odd": _p12_spec(
        ("between the mirrors", "number of images formed is"),
        lambda p: sp.Integer(360) // p["th"],
        th=r"$\theta = #^\circ$"),
    "tx_inclined_images_noninteger": _p12_spec(
        ("not on the angle bisector", "number of images formed is"),
        _p12_nonint_judge,
        th=r"$\theta = #^\circ$"),
    "tx_mirror_angle_from_images": _p12_spec(
        ("angle bisector", "exactly"),
        _p12_angle_from_images_judge,
        counts={"int360": r"360\^\\circ/\\theta\$ an integer"},
        n=r"forms exactly $#$ images"),
    "tx_focal_from_radius": _p12_spec(
        ("radius of curvature", "focal length, in magnitude"),
        lambda p: p["R"] / 2,
        R=r"spherical mirror is $R = #\,\text{cm}$"),
    "tx_convex_image_distance": _p12_spec(
        ("convex mirror", "behind the mirror"),
        lambda p: p["f"] * p["u"] / (p["f"] + p["u"]),
        u=r"placed $#\,\text{cm}$ in front of a convex mirror",
        f=r"focal length $#\,\text{cm}$ (distances are magnitudes)"),
    "tx_convex_magnification": _p12_spec(
        ("convex mirror", "magnitude of the linear"),
        lambda p: p["f"] / (p["f"] + p["u"]),
        u=r"placed $#\,\text{cm}$ in front of a convex mirror",
        f=r"focal length $#\,\text{cm}$ (distances are magnitudes)"),
    "tx_concave_signed_image_distance": _p12_spec(
        ("Cartesian sign convention", "image distance"),
        lambda p: p["f"] * p["u"] / (p["u"] - p["f"]),
        raw={"f": r"\$f = (-\d+)", "u": r"\$u = (-\d+)"}),
    "tx_concave_signed_magnification": _p12_spec(
        ("Cartesian", "magnification $m = -v/u$"),
        lambda p: -p["f"] / (p["u"] - p["f"]),
        f=r"magnitude $|f| = #\,\text{cm}$",
        u=r"distance magnitude $|u| = #\,\text{cm}$"),
    "tx_concave_inside_focus_distance": _p12_spec(
        ("between the pole and the focus", "behind the mirror at a distance"),
        lambda p: p["f"] * p["u"] / (p["f"] - p["u"]),
        u=r"placed $#\,\text{cm}$ from a concave mirror",
        f=r"focal length $#\,\text{cm}$, between the pole and the focus"),
    "tx_concave_between_magnification": _p12_spec(
        ("between its focus and its centre", "magnitude"),
        lambda p: p["f"] / (p["u"] - p["f"]),
        u=r"placed $#\,\text{cm}$ in front of a concave mirror",
        f=r"focal length $#\,\text{cm}$, between its focus and its centre of curvature"),
    "tx_concave_at_centre_distance": _p12_spec(
        ("centre of curvature", "distance from the mirror of"),
        lambda p: 2 * p["f"],
        f=r"focal length $#\,\text{cm}$. The image is formed at a distance"),
    "tx_image_height": _p12_spec(
        ("tall stands", "real image formed is"),
        lambda p: p["h"] * p["f"] / (p["u"] - p["f"]),
        h=r"object $#\,\text{cm}$ tall",
        u=r"stands $#\,\text{cm}$ in front of a concave mirror",
        f=r"focal length $#\,\text{cm}$. The height of the real image"),
    "tx_object_distance_from_image": _p12_spec(
        ("real image", "object distance from the mirror is"),
        lambda p: p["f"] * p["v"] / (p["v"] - p["f"]),
        f=r"focal length $#\,\text{cm}$ forms a real image",
        v=r"forms a real image $#\,\text{cm}$ in front of it"),
    "tx_mirror_in_water": _p12_spec((), _p12_water_judge, words=("ask",), text=True, ask=r"&"),
    "tx_convex_image_nature": _p12_spec((), _p12_convex_nature_judge, words=("ask",), text=True, ask=r"&"),
    # C07
    "hardness_caco3": {
        "params": {"ca": r"Ca\}\^\{2\+\}\s*=\s*(\d+)",
                   "mg": r"Mg\}\^\{2\+\}\s*=\s*([\d.]+)"},
        "compute": lambda p: p["ca"] * 50 * 2 / 40 + p["mg"] * 50 * 2 / sp.Rational(243, 10),
    },
    "temporary_hardness": {
        "params": {"H": r"total hardness \$(\d+)", "P": r"permanent hardness \$(\d+)"},
        "compute": lambda p: p["H"] - p["P"],
    },
    "chlorination_dose": {
        "params": {"D": r"demand \$(\d+)", "R": r"residual of \$(\d+)"},
        "compute": lambda p: p["D"] + p["R"],
    },
    "edta_hardness": {
        "params": {"V": r"required \$(\d+)"},
        "compute": lambda p: p["V"] * sp.Rational(1, 100) * 100000 / 100,
    },
    # M08
    "euler_homogeneous": {
        "params": {"a": r"(?:(\d+)\s*\\cdot\s*)?x\s*\\cdot\s*y",
                   "x0": r"\(x,y\)=\((\d+)", "y0": r"\(x,y\)=\(\d+,(\d+)"},
        "compute": lambda p: 2 * (p["x0"] ** 2 + p["a"] * p["x0"] * p["y0"] + p["y0"] ** 2),
    },
    "first_partial": {
        "params": {"a": r"(?:(\d+)\s*\\cdot\s*)?x\s*\\cdot\s*y",
                   "b": r"\\cdot y\s*\+\s*(\d+)",
                   "x0": r"at \$\((\d+)", "y0": r"at \$\(\d+,(\d+)\)"},
        "compute": lambda p: 3 * p["x0"] ** 2 * p["y0"] ** 2 + p["a"] * p["y0"],
    },
    "implicit_diff": {
        "params": {"coeff": r"(?:(\d+)\s*\\cdot\s*)?x\s*\\cdot\s*y",
                   "x0": r"at \$\((\d+)", "y0": r"at \$\(\d+,(\d+)\)"},
        "compute": lambda p: -(p["x0"] + (p["coeff"] / 2) * p["y0"]) / (p["y0"] + (p["coeff"] / 2) * p["x0"]),
    },
    "total_differential": {
        "params": {"x": r"\$x=(\d+)", "y": r"\$y=(\d+)",
                   "dx": r"Delta x=([^$]+)", "dy": r"Delta y=([^$]+)"},
        "compute": lambda p: p["y"] * p["dx"] + p["x"] * p["dy"],
    },
    # Phase 20 M08 — 18 new exact-four templates: independent stem re-derivation.
    "wrapped_euler_log_degree": {
        "params": {"a": r"\$a = (\d+)\$", "b": r"\$b = (\d+)\$"},
        "check_stem": lambda s, p: 4 <= p["a"] <= 6 and 2 <= p["b"] <= 3 and p["a"] > p["b"],
        "compute": lambda p: p["a"] - p["b"],
    },
    "wrapped_euler_arctan_point": {
        "params": {
            "c": r"x\^\{2\} - (\d+)\\cdot xy",
            "x0": r"\(x_0, y_0\) = \((\d+),",
            "y0": r"\(x_0, y_0\) = \(\d+, (\d+)\)",
        },
        "check_stem": lambda s, p: (p["c"] in (2, 3) and 1 <= p["x0"] <= 4
                                    and 1 <= p["y0"] <= 4
                                    and p["x0"]**2 - p["c"] * p["x0"] * p["y0"] + p["y0"]**2 >= 1),
        "compute": lambda p: (2 * (p["x0"]**2 - p["c"] * p["x0"] * p["y0"] + p["y0"]**2)
                              / (1 + (p["x0"]**2 - p["c"] * p["x0"] * p["y0"] + p["y0"]**2)**2)),
    },
    "wrapped_euler_arcsin_point": {
        "params": {
            "fa": r"\\sin\^\{-1\}\\left\(\\dfrac\{(\d+)x",
            "fb": r"x \+ (\d+)y",
            "fc": r"y\}\{(\d+)\}",
            "x0": r"\(x_0, y_0\) = \((\d+),",
            "y0": r"\(x_0, y_0\) = \(\d+, (\d+)\)",
        },
        "check_stem": lambda s, p: (
            (p["fa"], p["fb"], p["fc"]) in ((3, 4, 25), (5, 12, 169))
            and 0 < sp.Rational(p["fa"] * p["x0"] + p["fb"] * p["y0"], p["fc"]) < 1
            and sp.sqrt(1 - sp.Rational(p["fa"] * p["x0"] + p["fb"] * p["y0"], p["fc"])**2).is_rational),
        "compute": lambda p: (
            lambda r: sp.simplify(r / sp.sqrt(1 - r * r)))(
            sp.Rational(p["fa"] * p["x0"] + p["fb"] * p["y0"], p["fc"])),
    },
    "second_order_euler_wrap": {
        "params": {
            "fa": r"\\sin\^\{-1\}\\left\(\\dfrac\{(\d+)x",
            "fb": r"x \+ (\d+)y",
            "fc": r"y\}\{(\d+)\}",
            "x0": r"\(x_0, y_0\) = \((\d+),",
            "y0": r"\(x_0, y_0\) = \(\d+, (\d+)\)",
        },
        "check_stem": lambda s, p: (
            (p["fa"], p["fb"], p["fc"]) in ((7, 24, 625), (8, 15, 289))
            and 0 < sp.Rational(p["fa"] * p["x0"] + p["fb"] * p["y0"], p["fc"]) < 1
            and sp.sqrt(1 - sp.Rational(p["fa"] * p["x0"] + p["fb"] * p["y0"], p["fc"])**2).is_rational),
        "compute": lambda p: (
            lambda r: sp.simplify((r / sp.sqrt(1 - r * r))**3))(
            sp.Rational(p["fa"] * p["x0"] + p["fb"] * p["y0"], p["fc"])),
    },
    "pde_exponent_match": {
        "params": {"p": r"\\dfrac\{1\}\{r\^\{(\d+)\}\}"},
        "check_stem": lambda s, p: (2 <= p["p"] <= 5
                                    and s.count("r^{%d}" % int(p["p"])) >= 2),
        "compute": lambda p: -sp.Rational(p["p"] + 1, 2),
    },
    "directional_cancellation": {
        "params": {
            "alpha": r"\\alpha = (\d+)",
            "beta": r"\\beta = (\d+)",
            "a": r"\$a = (\d+)\$",
            "b": r"\$b = (\d+)\$",
        },
        "check_stem": lambda s, p: (
            all(1 <= p[k] <= 3 for k in ("alpha", "beta", "a", "b"))
            and (("" if int(p["a"]) == 1 else str(int(p["a"])))
                 + r"\dfrac{\partial u}{\partial x} + "
                 + ("" if int(p["b"]) == 1 else str(int(p["b"])))
                 + r"\dfrac{\partial u}{\partial y}") in s),
        "compute": lambda p: p["a"] * p["alpha"] + p["b"] * p["beta"],
    },
    "equality_of_partials": {
        "params": {
            "x0": r"\(x_0, y_0\) = \((\d+),",
            "y0": r"\(x_0, y_0\) = \(\d+, (\d+)\)",
        },
        "check_stem": lambda s, p: 1 <= p["x0"] <= 4 and 1 <= p["y0"] <= 4,
        "compute": lambda p: (
            lambda a_, b_, xs, ys: sp.simplify(
                a_ / sp.solve(
                    sp.diff(a_ * xs**2 / ys + b_ * ys**2 / xs, xs)
                    - sp.diff(a_ * xs**2 / ys + b_ * ys**2 / xs, ys), b_)[0]
            ).subs({xs: p["x0"], ys: p["y0"]})
        )(*sp.symbols("a b x y")),
    },
    "three_var_log_partial_sum": {
        "params": {
            "x0": r"\(x, y, z\) = \((\d+),",
            "y0": r"\(x, y, z\) = \(\d+, (\d+),",
            "z0": r"\(x, y, z\) = \(\d+, \d+, (\d+)\)",
        },
        "check_stem": lambda s, p: all(1 <= p[k] <= 5 for k in ("x0", "y0", "z0")),
        "compute": lambda p: 2 * (sp.Rational(1, p["x0"] + p["y0"])
                                  + sp.Rational(1, p["y0"] + p["z0"])
                                  + sp.Rational(1, p["z0"] + p["x0"])),
    },
    "piecewise_partial_origin": {
        "params": {"a": r"\$a = (\d+)\$", "c": r"\$c = (\d+)\$"},
        "check_stem": lambda s, p: 1 <= p["a"] <= 3 and 1 <= p["c"] <= 3,
        "compute": lambda p: sp.Rational(p["a"], p["c"]),
    },
    "log_weighted_partial_value": {
        "params": {
            "a": r"\$a = (\d+)\$", "b": r"\$b = (\d+)\$",
            "x0": r"\(x_0, y_0\) = \((\d+),",
            "y0": r"\(x_0, y_0\) = \(\d+, (\d+)\)",
        },
        "check_stem": lambda s, p: (p["a"] != p["b"] and 1 <= p["a"] <= 3
                                    and 1 <= p["b"] <= 4 and 1 <= p["x0"] <= 4
                                    and 1 <= p["y0"] <= 4),
        "compute": lambda p: ((p["a"] * p["x0"]**p["a"] + p["b"] * p["y0"]**p["b"])
                              / (p["x0"]**p["a"] + p["y0"]**p["b"])),
    },
    "weighted_trig_log_sum": {
        "params": {"k": r"\$k = (\d+)\$"},
        "check_stem": lambda s, p: (2 <= p["k"] <= 5
                                    and "\\tan^{k} x" in s
                                    and "\\tan^{k} y" in s),
        "compute": lambda p: 2 * p["k"],
    },
    "log_power_implicit_partial": {
        "params": {
            "c": r"x\^\{x\}z = (\d+)y",
            "x0": r"where \$x = (\d+)\$",
            "z0": r"and \$z = (\d+)\$",
        },
        "check_stem": lambda s, p: (p["c"] in (2, 3) and p["x0"] == 1
                                    and 1 <= p["z0"] <= 12 and p["z0"] % p["c"] == 0),
        "compute": lambda p: (-p["z0"] * (1 + sp.log(p["x0"]))
                              + p["c"] * sp.Integer(p["x0"]) ** (-sp.Integer(p["x0"]))),
    },
    "second_partial_value": {
        "params": {
            "a": r"\$a = (\d+)\$", "b": r"\$b = (\d+)\$",
            "m": r"\$m = (\d+)\$", "n": r"\$n = (\d+)\$",
            "x0": r"\(x_0, y_0\) = \((\d+),",
            "y0": r"\(x_0, y_0\) = \(\d+, (\d+)\)",
        },
        "check_stem": lambda s, p: (p["a"] in (2, 3) and p["b"] in (2, 3)
                                    and 2 <= p["m"] <= 4 and p["n"] in (1, 2)
                                    and p["n"] < p["m"]
                                    and 1 <= p["x0"] <= 3 and 1 <= p["y0"] <= 3),
        "compute": lambda p: (p["m"] * p["n"]
                              * (p["a"] * p["x0"]**(p["m"] - 1) * p["y0"]**(p["n"] - 1)
                                 + p["b"] * p["x0"]**(p["n"] - 1) * p["y0"]**(p["m"] - 1))),
    },
    "harmonic_laplacian_value": {
        "params": {
            "A": r"\$A = (\d+)\$", "B": r"\$B = (\d+)\$",
            "C": r"\$C = (\d+)\$", "D": r"\$D = (\d+)\$",
            "x0": r"\(x_0, y_0\) = \((\d+),",
            "y0": r"\(x_0, y_0\) = \(\d+, (\d+)\)",
        },
        "check_stem": lambda s, p: (all(p[k] in (2, 3) for k in ("A", "B", "C", "D"))
                                    and 1 <= p["x0"] <= 4 and 1 <= p["y0"] <= 4),
        "compute": lambda p: ((6 * p["A"] + 2 * p["B"]) * p["x0"]
                              + (2 * p["C"] + 6 * p["D"]) * p["y0"]),
    },
    "euler_second_order_value": {
        "params": {
            "p": r"\$p = (\d+)\$", "q": r"\$q = (\d+)\$", "c": r"\$c = (\d+)\$",
            "x0": r"\(x_0, y_0\) = \((\d+),",
            "y0": r"\(x_0, y_0\) = \(\d+, (\d+)\)",
        },
        "check_stem": lambda s, p: (p["p"] in (3, 4) and p["q"] in (1, 2)
                                    and p["q"] < p["p"] and p["c"] in (2, 3)
                                    and 1 <= p["x0"] <= 4 and 1 <= p["y0"] <= 4
                                    and p["x0"] != p["y0"]),
        "compute": lambda p: (p["p"] * (p["p"] - 1)
                              * (p["x0"]**p["p"] + p["c"] * p["x0"]**(p["p"] - p["q"])
                                 * p["y0"]**p["q"] + p["y0"]**p["p"])),
    },
    "chain_rule_total_derivative": {
        "params": {
            "a": r"z = x\^\{(\d+)\}y",
            "b": r"x\^\{\d+\}y\^\{(\d+)\}",
            "c": r"x = t\^\{2\} \+ (\d+)t",
            "d": r"y = t\^\{3\} \+ (\d+)t",
            "t0": r"at \$t = (\d+)\$",
        },
        "check_stem": lambda s, p: (all(p[k] in (2, 3) for k in ("a", "b", "c", "d"))
                                    and 1 <= p["t0"] <= 3),
        "compute": lambda p: (
            lambda t: sp.diff((t**2 + p["c"] * t)**p["a"] * (t**3 + p["d"] * t)**p["b"],
                              t).subs(t, p["t0"]))(sp.symbols("t")),
    },
    "total_differential_general": {
        "params": {
            "A": r"\$A = (\d+)\$", "B": r"\$B = (\d+)\$", "C": r"\$C = (\d+)\$",
            "x0": r"\(x_0, y_0\) = \((\d+),",
            "y0": r"\(x_0, y_0\) = \(\d+, (\d+)\)",
            "dx": r"\\Delta x = (\d+)", "dy": r"\\Delta y = (\d+)",
        },
        "check_stem": lambda s, p: (all(p[k] in (2, 3) for k in ("A", "B", "C"))
                                    and 1 <= p["x0"] <= 4 and 1 <= p["y0"] <= 4
                                    and p["dx"] in (1, 2) and p["dy"] in (1, 2)),
        "compute": lambda p: ((2 * p["A"] * p["x0"] + p["C"] * p["y0"]) * p["dx"]
                              + (2 * p["B"] * p["y0"] + p["C"] * p["x0"]) * p["dy"]),
    },
    "implicit_surface_partial": {
        "params": {
            "k": r"\+ (\d+)xyz",
            "x0": r"\(x, y, z\) = \((\d+),",
            "y0": r"\(x, y, z\) = \(\d+, (\d+),",
            "z0": r"\(x, y, z\) = \(\d+, \d+, (\d+)\)",
        },
        "check_stem": lambda s, p: (p["k"] in (2, 3) and p["y0"] in (3, 4, 5)
                                    and 1 <= p["x0"] <= 5 and 1 <= p["z0"] <= 5
                                    and p["x0"] != p["z0"]),
        "compute": lambda p: (-(2 * p["x0"] + p["k"] * p["y0"] * p["z0"])
                              / (2 * p["z0"] + p["k"] * p["x0"] * p["y0"])),
    },
    # C06
    "ellingham_stability": {
        "params": {"dGA": r"A-oxide is \$(-?\d+)", "dGB": r"B-oxide is \$(-?\d+)"},
        "compute": lambda p: min(p["dGA"], p["dGB"]),
    },
    "calcination_cao": {
        "params": {"m": r"From \$(\d+)"},
        "compute": lambda p: p["m"] * 56 / 100,
    },
    "blister_copper": {
        "params": {"x": r"From \$(\d+)"},
        "compute": lambda p: 2 * p["x"],
    },
    "cyanidation": {
        "params": {"x": r"leach \$(\d+)"},
        "compute": lambda p: 2 * p["x"],
    },
    # P09
    "linear_expansion": {
        "params": {"p": r"alpha = (\d+)", "L0": r"L_0=(\d+)", "dT": r"Delta T=(\d+)"},
        "compute": lambda p: sp.Rational(p["p"], 10**6) * p["L0"] * p["dT"],
    },
    "area_expansion": {
        "params": {"p": r"alpha = (\d+)", "A0": r"A_0=(\d+)", "dT": r"Delta T=(\d+)"},
        "compute": lambda p: 2 * sp.Rational(p["p"], 10**6) * p["A0"] * p["dT"],
    },
    "volume_expansion": {
        "params": {"p": r"alpha = (\d+)", "V0": r"V_0=(\d+)", "dT": r"Delta T=(\d+)"},
        "compute": lambda p: 3 * sp.Rational(p["p"], 10**6) * p["V0"] * p["dT"],
    },
    "pendulum_error": {
        "params": {"p": r"alpha = (\d+)", "dT": r"Delta T=(\d+)"},
        "compute": lambda p: sp.Rational(p["p"], 10**6) * p["dT"] / 2,
    },
    # P10
    "stefan_boltzmann": {
        "params": {"A": r"A=(\d+)", "T": r"T=(\d+)", "e": r"e=([^$]+)"},
        "compute": lambda p: p["e"] * sp.Rational(567, 10**10) * p["A"] * p["T"] ** 4,
    },
    "newton_cooling": {
        "params": {"T0": r"initially \$(\d+)", "t": r"t=(\d+)"},
        "compute": lambda p: p["T0"] * sp.Rational(1, 2) ** (p["t"] // 10),
    },
    "conduction_rate": {
        "params": {"A": r"A=(\d+)", "dT": r"Delta T=(\d+)", "dL": r"L=(\d+)"},
        "compute": lambda p: 8 * p["A"] * p["dT"] / p["dL"],
    },
    "compound_bar": {
        "params": {"k1": r"k_1=(\d+)", "L1": r"L_1=(\d+)",
                   "k2": r"k_2=(\d+)", "L2": r"L_2=(\d+)"},
        "compute": lambda p: (lambda h1, h2: h1 * h2 / (h1 + h2))(
            p["k1"] * 60 / p["L1"], p["k2"] * 60 / p["L2"]),
    },
    # M01
    "matrix_determinant": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)",
                   "c": r"\$c=(\d+)", "d": r"\$d=(\d+)"},
        "compute": lambda p: p["a"] * p["d"] - p["b"] * p["c"],
    },
    "matrix_product_entry": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(\d+)", "d": r"\$d=(\d+)",
                   "e": r"\$e=(\d+)", "f": r"\$f=(\d+)", "g": r"\$g=(\d+)", "h": r"\$h=(\d+)"},
        "compute": lambda p: p["a"] * p["e"] + p["b"] * p["g"],
    },
    "matrix_inverse_element": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(\d+)", "d": r"\$d=(\d+)"},
        "compute": lambda p: p["d"] / (p["a"] * p["d"] - p["b"] * p["c"]),
    },
    "matrix_adjugate_element": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(\d+)", "d": r"\$d=(\d+)"},
        "compute": lambda p: -p["b"],
    },
    # M01 · Phase 20 additions
    "matrix_adj_det_property": {
        "params": {"d": r"\$\|A\| = (\d+)", "n": r"order (\d+)"},
        "compute": lambda p: p["d"] ** (p["n"] - 1),
    },
    "matrix_double_adj_det": {
        "params": {"d": r"\$\|A\| = (\d+)"},
        "compute": lambda p: p["d"] ** 4,
    },
    "matrix_rank": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(\d+)",
                   "d": r"\$d=(\d+)", "e": r"\$e=(\d+)", "f": r"\$f=(\d+)",
                   "g": r"\$g=(\d+)", "h": r"\$h=(\d+)", "i": r"\$i=(\d+)"},
        "compute": lambda p: sp.Matrix([[p["a"], p["b"], p["c"]],
                                        [p["d"], p["e"], p["f"]],
                                        [p["g"], p["h"], p["i"]]]).rank(),
    },
    "matrix_equation_solve": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(\d+)", "d": r"\$d=(\d+)",
                   "b1": r"\$b_1=(-?\d+)", "b2": r"\$b_2=(-?\d+)"},
        "compute": lambda p: (p["d"] * p["b1"] - p["b"] * p["b2"]
                              + p["a"] * p["b2"] - p["c"] * p["b1"])
                            / (p["a"] * p["d"] - p["b"] * p["c"]),
    },
    "matrix_cayley_hamilton_k": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(\d+)", "d": r"\$d=(\d+)"},
        "compute": lambda p: p["a"] * p["d"] - p["b"] * p["c"],
    },
    "matrix_product_identity_t": {
        "params": {"x": r"\$x=(-?[\d.]+)", "y": r"\$y=(-?[\d.]+)"},
        "compute": lambda p: (p["x"] + p["y"]) / (1 + p["x"] * p["y"]),
    },
    "matrix_transpose_entry": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(\d+)", "d": r"\$d=(\d+)",
                   "r": RC_ROW, "c0": RC_COL},
        "compute": lambda p: sp.Matrix([[p["a"], p["b"]], [p["c"], p["d"]]])[p["c0"] - 1, p["r"] - 1],
    },
    "matrix_trace": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(\d+)", "d": r"\$d=(\d+)"},
        "compute": lambda p: p["a"] + p["d"],
    },
    "matrix_det_3x3": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(\d+)",
                   "d": r"\$d=(\d+)", "e": r"\$e=(\d+)", "f": r"\$f=(\d+)",
                   "g": r"\$g=(\d+)", "h": r"\$h=(\d+)", "i": r"\$i=(\d+)"},
        "compute": lambda p: sp.Matrix([[p["a"], p["b"], p["c"]],
                                        [p["d"], p["e"], p["f"]],
                                        [p["g"], p["h"], p["i"]]]).det(),
    },
    "matrix_product_3x3_entry": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(\d+)",
                   "d": r"\$d=(\d+)", "e": r"\$e=(\d+)", "f": r"\$f=(\d+)",
                   "g": r"\$g=(\d+)", "h": r"\$h=(\d+)", "i": r"\$i=(\d+)",
                   "p": r"\$p=(\d+)", "q": r"\$q=(\d+)", "s": r"\$s=(\d+)",
                   "t": r"\$t=(\d+)", "u": r"\$u=(\d+)", "v": r"\$v=(\d+)",
                   "w": r"\$w=(\d+)", "x": r"\$x=(\d+)", "y": r"\$y=(\d+)",
                   "r": RC_ROW, "c0": RC_COL},
        "compute": lambda p: (sp.Matrix([[p["a"], p["b"], p["c"]], [p["d"], p["e"], p["f"]],
                                          [p["g"], p["h"], p["i"]]])
                             * sp.Matrix([[p["p"], p["q"], p["s"]], [p["t"], p["u"], p["v"]],
                                          [p["w"], p["x"], p["y"]]]))[p["r"] - 1, p["c0"] - 1],
    },
    "matrix_adj_3x3_entry": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(\d+)",
                   "d": r"\$d=(\d+)", "e": r"\$e=(\d+)", "f": r"\$f=(\d+)",
                   "g": r"\$g=(\d+)", "h": r"\$h=(\d+)", "i": r"\$i=(\d+)",
                   "r": RC_ROW, "c0": RC_COL},
        "compute": lambda p: sp.Matrix([[p["a"], p["b"], p["c"]],
                                        [p["d"], p["e"], p["f"]],
                                        [p["g"], p["h"], p["i"]]]).adjugate()[p["r"] - 1, p["c0"] - 1],
    },
    "matrix_inverse_3x3_entry": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(\d+)",
                   "d": r"\$d=(\d+)", "e": r"\$e=(\d+)", "f": r"\$f=(\d+)",
                   "g": r"\$g=(\d+)", "h": r"\$h=(\d+)", "i": r"\$i=(\d+)",
                   "r": RC_ROW, "c0": RC_COL},
        "compute": lambda p: sp.Matrix([[p["a"], p["b"], p["c"]],
                                        [p["d"], p["e"], p["f"]],
                                        [p["g"], p["h"], p["i"]]]).inv()[p["r"] - 1, p["c0"] - 1],
    },
    "matrix_transpose_product_entry": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(\d+)", "d": r"\$d=(\d+)",
                   "e": r"\$e=(\d+)", "f": r"\$f=(\d+)", "g": r"\$g=(\d+)", "h": r"\$h=(\d+)",
                   "r": RC_ROW, "c0": RC_COL},
        "compute": lambda p: (sp.Matrix([[p["a"], p["b"]], [p["c"], p["d"]]])
                             * sp.Matrix([[p["e"], p["f"]], [p["g"], p["h"]]])).T[p["r"] - 1, p["c0"] - 1],
    },
    "matrix_square_entry": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(\d+)", "d": r"\$d=(\d+)",
                   "r": RC_ROW, "c0": RC_COL},
        "compute": lambda p: (sp.Matrix([[p["a"], p["b"]], [p["c"], p["d"]]])
                             ** 2)[p["r"] - 1, p["c0"] - 1],
    },
    # M01 · Phase 20 audit-remediation additions (PYQ-backed types, all years)
    "matrix_sym_skew_entry": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(\d+)", "d": r"\$d=(\d+)",
                   "r": RC_ROW, "c0": RC_COL},
        "compute": lambda p: (sp.Matrix([[p["a"], sp.Rational(p["b"] + p["c"], 2)],
                                        [sp.Rational(p["b"] + p["c"], 2), p["d"]]])
                             * sp.Matrix([[0, sp.Rational(p["b"] - p["c"], 2)],
                                          [sp.Rational(p["c"] - p["b"], 2), 0]]))
                             [p["r"] - 1, p["c0"] - 1],
    },
    "matrix_orthogonal_params": {
        "params": {"aa": r"\$a=(-?\\frac\{[^}]+\}\{[^}]+\})",
                   "bb": r"\$b=(-?\\frac\{[^}]+\}\{[^}]+\})",
                   "cc": r"\$c=(-?\\frac\{[^}]+\}\{[^}]+\})"},
        "compute": lambda p: sp.simplify(-p["aa"] * p["cc"] / p["bb"]),
    },
    "matrix_power_polynomial": {
        # only the (1,2) entry of A^n = [[1, nb], [0, 1]] is asked (the others are constant)
        "params": {"b": r"\$b=(\d+)", "n": r"\$n=(\d+)"},
        "compute": lambda p: sp.Integer(p["n"]) * sp.Integer(p["b"]),
    },
    "matrix_inverse_linear": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(\d+)", "d": r"\$d=(\d+)"},
        "compute": lambda p: 4 * ((sp.Integer(p["a"]) + sp.Integer(p["d"]) + 1)
                                 / (sp.Integer(p["a"]) * sp.Integer(p["d"])
                                    - sp.Integer(p["b"]) * sp.Integer(p["c"]))),
    },
    "matrix_eigen_2x2": {
        "params": {"a": r"\$a=(-?\d+)", "b": r"\$b=(-?\d+)", "c": r"\$c=(-?\d+)", "d": r"\$d=(-?\d+)"},
        "compute": lambda p: (sp.Integer(p["a"]) + sp.Integer(p["d"])
                              + sp.sqrt((sp.Integer(p["a"]) + sp.Integer(p["d"])) ** 2
                                        - 4 * (sp.Integer(p["a"]) * sp.Integer(p["d"])
                                               - sp.Integer(p["b"]) * sp.Integer(p["c"])))) / 2,
    },
    "matrix_tri_det_param": {
        "params": {"d1": r"\$d_1=(\d+)", "d3": r"\$d_3=(\d+)", "k": r"\^2 = (\d+)"},
        "compute": lambda p: sp.sqrt(sp.Integer(p["k"]))
                             / (sp.Integer(p["d1"]) * sp.Integer(p["d3"])),
    },
    "matrix_adj_param": {
        "params": {"det": r"= (-?\d+)\$ and",
                   "matrix": r"\\begin\{pmatrix\}(.*?)\\end\{pmatrix\}"},
        "compute": lambda p: sp.solve(
            _adj_matrix(p["matrix"]).det() - sp.Integer(p["det"]) ** 2,
            sp.Symbol("k"))[0],
    },
    "matrix_mul_ops": {
        "params": {"m": r"\$m=(\d+)", "n": r"\$n=(\d+)", "p": r"\$p=(\d+)"},
        "compute": lambda p: sp.Integer(p["m"]) * sp.Integer(p["n"]) * sp.Integer(p["p"]),
    },
    "matrix_det_scalar": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(\d+)",
                   "d": r"\$d=(\d+)", "e": r"\$e=(\d+)", "f": r"\$f=(\d+)",
                   "g": r"\$g=(\d+)", "h": r"\$h=(\d+)", "i": r"\$i=(\d+)",
                   "k": r"\$k=(\d+)"},
        "compute": lambda p: sp.Integer(p["k"]) ** 3 * sp.Matrix(
            [[p["a"], p["b"], p["c"]], [p["d"], p["e"], p["f"]],
             [p["g"], p["h"], p["i"]]]).det(),
    },
    "matrix_trace_power": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(\d+)", "d": r"\$d=(\d+)",
                   "n": r"\$n=(\d+)"},
        "compute": lambda p: (sp.Matrix([[p["a"], p["b"]], [p["c"], p["d"]]]) ** int(p["n"])).trace(),
    },
    "matrix_sym_count": {
        "params": {"n": r"order (\d+)", "k": r"set of (\d+) elements"},
        "compute": lambda p: sp.Integer(p["k"]) ** (sp.Integer(p["n"]) * (sp.Integer(p["n"]) + 1) // 2),
    },
    "matrix_skew_count": {
        "params": {"n": r"order (\d+)", "k": r"set of (\d+) elements"},
        "compute": lambda p: sp.Integer(p["k"]) ** (sp.Integer(p["n"]) * (sp.Integer(p["n"]) - 1) // 2),
    },
    "matrix_simultaneous_solve": {
        "params": {"a1": r"\$a_1=(\d+)", "b1": r"\$b_1=(\d+)", "c1": r"\$c_1=(\d+)", "d1": r"\$d_1=(\d+)",
                   "a2": r"\$a_2=(\d+)", "b2": r"\$b_2=(\d+)", "c2": r"\$c_2=(\d+)", "d2": r"\$d_2=(\d+)"},
        "compute": lambda p: (3 * (sp.Integer(p["a2"]) + sp.Integer(p["d2"]))
                              - (sp.Integer(p["a1"]) + sp.Integer(p["d1"]))) / 5,
    },
    "matrix_count_tr_ata": {
        "params": {"k": r"set of (\d+) elements", "target": r"is (\d+)"},
        "compute": lambda p: sp.Integer(_count_combos(
            [sp.Integer(v) for v in range(int(p["k"]))], int(p["target"]))),
    },
    # M01 · Phase 20 pre-merge review remediation (2026-12-06)
    "matrix_singular_param": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "d": r"\$d=(\d+)", "e": r"\$e=(\d+)",
                   "f": r"\$f=(\d+)", "g": r"\$g=(\d+)", "h": r"\$h=(\d+)", "i": r"\$i=(\d+)"},
        "compute": lambda p: sp.solve(sp.Matrix([[p["a"], p["b"], sp.Symbol("lam")],
                                                 [p["d"], p["e"], p["f"]],
                                                 [p["g"], p["h"], p["i"]]]).det(),
                                      sp.Symbol("lam"))[0],
    },
    "matrix_rotation_power": {
        "params": {"k": r"\\theta = \\dfrac\{\\pi\}\{(\d+)\}", "n": r"\$n=(\d+)",
                   "r": RC_ROW, "c0": RC_COL},
        "compute": lambda p: sp.simplify((sp.Matrix([[sp.cos(sp.pi / p["k"]), -sp.sin(sp.pi / p["k"])],
                                                     [sp.sin(sp.pi / p["k"]), sp.cos(sp.pi / p["k"])]])
                                          ** int(p["n"]))[p["r"] - 1, p["c0"] - 1]),
    },
    "matrix_unipotent_power_3x3": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(\d+)", "n": r"\$n=(\d+)"},
        "compute": lambda p: (sp.Matrix([[1, p["a"], p["b"]], [0, 1, p["c"]], [0, 0, 1]])
                              ** int(p["n"]))[0, 2],
    },
    "matrix_adj_scalar_det": {
        "params": {"n": r"order \$(\d+)\$", "d": r"\|A\| = (\d+)", "k": r"\$k=(\d+)", "m": r"\$m=(\d+)"},
        "compute": lambda p: p["k"] ** p["n"] * (p["m"] ** p["n"] * p["d"]) ** (p["n"] - 1),
    },
    "matrix_involutory_idempotent": {
        # A = [[p, q], [r, s]] with A^2 = I (target 1) or A^2 = A (target p): p^2 + q r = target
        "params": {"p": r"\$p=(\d+)", "q": r"\$q=(\d+)", "kind": r"satisfies \$A\^2 = ([IA])\$"},
        "compute": lambda p: ((1 if p["kind"] == "I" else p["p"]) - p["p"] ** 2) / p["q"],
    },
    # M02
    "det_3x3": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(\d+)", "d": r"\$d=(\d+)",
                   "e": r"\$e=(\d+)", "f": r"\$f=(\d+)", "g": r"\$g=(\d+)", "h": r"\$h=(\d+)", "i": r"\$i=(\d+)"},
        "compute": lambda p: (p["a"] * (p["e"] * p["i"] - p["f"] * p["h"])
                             - p["b"] * (p["d"] * p["i"] - p["f"] * p["g"])
                             + p["c"] * (p["d"] * p["h"] - p["e"] * p["g"])),
    },
    "cofactor_minor": {
        "params": {"e": r"\$e=(\d+)", "f": r"\$f=(\d+)", "h": r"\$h=(\d+)", "i": r"\$i=(\d+)"},
        "compute": lambda p: p["e"] * p["i"] - p["f"] * p["h"],
    },
    "cramers_x": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(\d+)", "d": r"\$d=(\d+)",
                   "e": r"\$e=(\d+)", "f": r"\$f=(\d+)"},
        "compute": lambda p: (p["e"] * p["d"] - p["b"] * p["f"]) / (p["a"] * p["d"] - p["b"] * p["c"]),
    },
    "det_scale": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(\d+)", "d": r"\$d=(\d+)", "k": r"\$k=(\d+)"},
        "compute": lambda p: (p["k"] ** 2) * (p["a"] * p["d"] - p["b"] * p["c"]),
    },
    # Phase 20 M02 — independent re-derivation from symbolic stem parameters.
    "det_infinite_params": {
        "params": _m02_params("a b c d u v"),
        "compute": lambda p: p["b"]+p["d"]+2*(p["u"]+p["v"]),
    },
    "det_inconsistent_param": {
        "params": _m02_params("a b c d u v w"),
        "compute": lambda p: sp.solve(sp.Matrix([[1,p["a"],p["b"]],[1,p["c"],p["d"]],[2,p["a"]+p["c"],sp.Symbol("t")]]).det(), sp.Symbol("t"))[0],
    },
    "det_unique_count": {
        "params": _m02_params("a b n"),
        "compute": lambda p: sp.Integer(sum(t not in (p["a"],p["b"]) for t in range(1,int(p["n"])+1))),
    },
    "det_homogeneous_root": {
        "params": _m02_params("a b c"),
        "compute": lambda p: max(p["a"],p["b"],p["c"]),
    },
    "det_null_ratio": {
        "params": _m02_params("a b c"),
        "compute": lambda p: p["a"]*p["c"]-p["b"],
    },
    "det_integer_solutions": {
        "params": _m02_params("a b L"),
        "compute": lambda p: 2*sp.floor(sp.sqrt(p["L"]/(p["a"]**2+p["b"]**2+1)))+1,
    },
    "det_vandermonde": {
        "params": _m02_params("a b c"),
        "compute": lambda p: sp.Matrix([[1,p["a"],p["a"]**2],[1,p["b"],p["b"]**2],[1,p["c"],p["c"]**2]]).det(),
    },
    "det_rank_one": {
        "params": _m02_params("a b c s"),
        "compute": lambda p: (p["s"]*sp.eye(3)+sp.ones(3,1)*sp.Matrix([[p["a"],p["b"],p["c"]]])).det(),
    },
    "det_circulant": {
        "params": _m02_params("a b c"),
        "compute": lambda p: sp.Matrix([[p["a"],p["b"],p["c"]],[p["c"],p["a"],p["b"]],[p["b"],p["c"],p["a"]]]).det(),
    },
    "det_polynomial_coeff": {
        "params": _m02_params("a b c d"),
        "compute": lambda p: sp.Poly(sp.Matrix([[sp.Symbol("x")+p["a"],1,0],[p["b"],sp.Symbol("x")+p["c"],1],[0,p["d"],sp.Symbol("x")**2+1]]).det(),sp.Symbol("x")).nth(2),
    },
    "det_linearity_sum": {
        "params": _m02_params("a b c d n"),
        "compute": lambda p: sum(sp.Matrix([[r,p["a"],p["b"]],[r*r,p["c"],p["d"]],[1,1,1]]).det() for r in range(1,int(p["n"])+1)),
    },
    "det_row_transform": {
        "params": _m02_params("d k h"),
        "compute": lambda p: -p["k"]*p["d"],
    },
    "det_cofactor_sum": {
        "params": _m02_params("a b c u v w"),
        "compute": lambda p: sp.Matrix([[p["u"],p["v"],p["w"]],[1,2,3],[2,1,1]]).det(),
    },
    "det_adjugate_product": {
        "params": _m02_params("d e k"),
        "compute": lambda p: p["k"]**3*p["d"]**2/p["e"],
    },
    "det_power_polynomial": {
        "params": _m02_params("a b c n"),
        "compute": lambda p: (sp.Matrix([[p["a"],1],[0,p["b"]]])**int(p["n"])-p["c"]*sp.Matrix([[p["a"],1],[0,p["b"]]])**(int(p["n"])-1)).det(),
    },
    "det_gram": {
        "params": _m02_params("a b c"),
        "compute": lambda p: (1+p["a"]*p["b"]*p["c"])**2,
    },
    "det_trig_range": {
        "params": _m02_params("a b c s"),
        "compute": lambda p: p["s"]**2*(p["s"]+p["a"]+p["b"]+sp.Abs(p["c"])),
    },
    "det_trig_roots": {
        "params": _m02_params("a b m"),
        "compute": lambda p: 2*p["m"],
    },
    "det_logarithms": {
        "params": _m02_params("b p q r s"),
        "compute": lambda p: sp.Matrix([[1,p["p"],p["q"]],[1,p["r"],p["s"]],[1,p["p"]+1,p["q"]+2]]).det(),
    },
    "det_rank_parameter": {
        "params": _m02_params("a b c d k t"),
        "compute": lambda p: sp.Matrix([[1,p["a"],p["b"]],[p["c"],p["a"]*p["c"]+p["t"],p["b"]*p["c"]],[p["d"],p["a"]*p["d"],p["b"]*p["d"]+p["t"]*(p["t"]-p["k"])]]).rank(),
    },
    "det_symmetric_cofactor": {
        "params": _m02_params("a b c f g h"),
        "compute": lambda p: _m02_complementary_ratio(p),
    },
    "det_bordered_factor": {
        "params": _m02_params("a b c"),
        "compute": lambda p: max(sp.solve(p["a"]*sp.Symbol("t")**2+2*p["b"]*sp.Symbol("t")+p["c"],sp.Symbol("t"))),
    },
    "det_floor_interval": {
        "params": _m02_params("a b c N"),
        "compute": lambda p: p["N"]/p["c"]+p["a"]*p["b"]+1,
    },
    "det_factor_multiplicity": {
        "params": _m02_params("a b c e m"),
        "compute": lambda p: p["m"]+1,
    },
    "det_skew_shift": {
        "params": _m02_params("a b c t"),
        "compute": lambda p: sp.Matrix([[p["t"],p["a"],p["b"]],[-p["a"],p["t"],p["c"]],[-p["b"],-p["c"],p["t"]]]).det(),
    },
    "det_linear_maps": {
        "params": _m02_params("a b c d e f"),
        "compute": lambda p: p["f"]*(p["d"]*p["e"]-1)/(p["a"]*p["b"]*p["c"]),
    },
    "det_hermitian": {
        "params": _m02_params("a b c d"),
        "compute": lambda p: sp.Matrix([[p["a"],p["b"]+sp.I*p["c"],0],[p["b"]-sp.I*p["c"],p["d"],1],[0,1,p["a"]]]).det(),
    },
    "det_dependency_param": {
        "params": _m02_params("a b c d"),
        "compute": lambda p: p["b"]+p["d"],
    },
    "det_rect_product": {
        "params": _m02_params("a b c d"),
        "compute": lambda p: (sp.Matrix([[1,p["a"],0],[0,1,p["b"]]])*sp.Matrix([[p["c"],0],[1,p["d"]],[0,1]])).det(),
    },
    "det_nonsingular_probability": {
        "params": _m02_params("m k"),
        "compute": lambda p: _m02_nonsingular_fraction(int(p["m"])),
    },
    "det_order2": {
        "params": _m02_params("a b c d"),
        "compute": lambda p: p["a"]*p["d"]-p["b"]*p["c"],
    },
    "det_signed_cofactor": {
        "params": _m02_params("a b c d"),
        "compute": lambda p: p["b"]*p["c"]-p["a"]*p["d"],
    },
    "det_cramer3": {
        "params": _m02_params("a b c u v w"),
        "compute": lambda p: sp.Matrix([[p["a"],1,p["u"]],[1,p["b"],p["v"]],[2,1,p["w"]]]).det()/sp.Matrix([[p["a"],1,2],[1,p["b"],1],[2,1,p["c"]]]).det(),
    },
    "det_triangle_area": {
        "params": _m02_params("a b c d"),
        "compute": lambda p: sp.Abs(p["a"]*p["d"]-p["b"]*p["c"])/2,
    },
    "det_rank_consistency": {
        "params": _m02_params("a b u k h"),
        "compute": lambda p: 3-sp.Matrix([[1,p["a"],p["b"]],[0,p["k"],0],[0,0,p["h"]]]).rank(),
    },
    "det_row_sum_max": {
        "params": _m02_params("s"),
        "compute": lambda p: p["s"]**3,
    },
    "det_positive_min": {
        "params": _m02_params("u v w"),
        "compute": lambda p: 2*p["w"]*sp.sqrt(p["u"]*p["v"]*(p["u"]-1)),
    },
    # M03
    "complex_modulus": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)"},
        "compute": lambda p: sp.sqrt(p["a"] ** 2 + p["b"] ** 2),
    },
    "complex_multiply_real": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(\d+)", "d": r"\$d=(\d+)"},
        "compute": lambda p: p["a"] * p["c"] - p["b"] * p["d"],
    },
    "complex_divide_real": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(\d+)", "d": r"\$d=(\d+)"},
        "compute": lambda p: (p["a"] * p["c"] + p["b"] * p["d"]) / (p["c"] ** 2 + p["d"] ** 2),
    },
    "complex_square_real": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)"},
        "compute": lambda p: p["a"] ** 2 - p["b"] ** 2,
    },
    # Phase 20 M03 additions (independent re-derivations)
    "complex_conjugate_linear": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(-?\d+)",
                   "d": r"\$d=(-?\d+)", "e": r"\$e=(\d+)"},
        "compute": lambda p: p["e"] * (
            (1 + p["a"] ** 2) * (-p["b"] * p["c"] - p["d"]) / (p["a"] - p["b"])
            - (1 + p["b"] ** 2) * (p["d"] + p["a"] * p["c"]) / (p["a"] - p["b"])),
    },
    "complex_abs_linear_decomp": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(-?\d+)", "p": r"\$p=(\d+)"},
        "compute": lambda p: sp.sqrt((p["a"] + p["p"]) ** 2 + p["b"] ** 2) * (1 - p["b"]) / (p["a"] - p["b"]),
    },
    "complex_modulus_sum_eq": {
        "params": {"A": r"\$A=(\d+)", "B": r"\$B=(-?\d+)"},
        "compute": lambda p: (p["A"] ** 2 + p["B"] ** 2) / (2 * p["A"]),
    },
    "complex_root_modulus_sum": {
        "params": {"A": r"\$A=(-?\d+)", "B": r"\$B=(-?\d+)", "C": r"\$C=(-?\d+)", "D": r"\$D=(-?\d+)"},
        "compute": lambda p: sp.simplify(sum(sp.Abs(rt) ** 2 for rt in sp.solve(
            sp.Symbol("z") ** 2 - (p["A"] + p["B"] * sp.I) * sp.Symbol("z")
            + (p["C"] + p["D"] * sp.I), sp.Symbol("z")))),
    },
    "complex_de_moivre_power": {
        "params": {"a": r"\$a=(-?\d+)", "b": r"\$b=(-?\d+)", "n": r"\$n=(\d+)"},
        "compute": lambda p: 2 * sp.re(sp.expand((p["a"] + p["b"] * sp.I) ** p["n"])),
    },
    "complex_omega_power_expr": {
        "params": {"k": r"\$k=(\d+)", "p": r"\$p=(\d+)", "q": r"\$q=(\d+)", "r": r"\$r=(\d+)"},
        "compute": lambda p: (lambda f: p["p"] * f[0] + p["q"] * f[1] + p["r"] * f[2])(
            _m03_omega_form(p["k"])),
    },
    "complex_common_roots_count": {
        "params": {"n": r"\$n=(\d+)", "k": r"\$k=(\d+)"},
        "compute": lambda p: sp.gcd(int(p["n"]), int(p["k"])),
    },
    "complex_lattice_count": {
        "params": {"m": r"\$m=(\d+)", "p": r"\$p=(-?\d+)", "q": r"\$q=(-?\d+)", "M": r"\$M=(\d+)"},
        "compute": lambda p: sum(1 for xx in range(int(p["p"]) - int(p["M"]) - 1, int(p["p"]) + int(p["M"]) + 2)
                                 for yy in range(int(p["q"]) - int(p["M"]) - 1, int(p["q"]) + int(p["M"]) + 2)
                                 if int(p["m"]) ** 2 < (xx - int(p["p"])) ** 2 + (yy - int(p["q"])) ** 2 < int(p["M"]) ** 2),
    },
    "complex_circle_distance": {
        "params": {"a": r"\$a=(-?\d+)", "b": r"\$b=(-?\d+)", "c": r"\$c=(-?\d+)",
                   "d": r"\$d=(-?\d+)", "r": r"\$r=(\d+)"},
        "compute": lambda p: sp.Abs(sp.sqrt((p["a"] - p["c"]) ** 2 + (p["b"] - p["d"]) ** 2) - p["r"]),
    },
    "complex_apollonius": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(-?\d+)", "k": r"\$k=(\d+)"},
        "compute": lambda p: p["k"] * sp.Abs(p["a"] - p["b"]) / (p["k"] ** 2 - 1),
    },
    "complex_pure_imag_locus": {
        "params": {"p": r"\$p=(\d+)", "q": r"\$q=(\d+)"},
        "compute": lambda p: (p["p"] + p["q"]) / 2,
    },
    "complex_triangle_area": {
        "params": {"a": r"\$a=(-?\d+)", "b": r"\$b=(-?\d+)"},
        "compute": lambda p: (p["a"] ** 2 + p["b"] ** 2) / 2,
    },
    "complex_conjugate_eq_sum": {
        "params": {"c": r"\$c=(\d+)"},
        "compute": lambda p: 3 * p["c"] ** 2,
    },
    "complex_quadratic_sym": {
        "params": {"b": r"\$b=(-?\d+)", "c": r"\$c=(\d+)", "n": r"\$n=(\d+)"},
        "compute": lambda p: (lambda roots: sp.simplify(roots[0] ** p["n"] + roots[1] ** p["n"]))(
            sp.solve(sp.Symbol("x") ** 2 + p["b"] * sp.Symbol("x") + p["c"], sp.Symbol("x"))),
    },
    "complex_sec_modulus": {
        "params": {"t": r"\$t=([^$]+)\$"},
        "compute": lambda p: 1 + p["t"] ** 2,
    },
    "complex_sqrt_part": {
        "params": {"a": r"\$a=(-?\d+)", "b": r"\$b=(-?\d+)"},
        "compute": lambda p: sp.sign(p["b"]) * sp.sqrt((sp.sqrt(p["a"] ** 2 + p["b"] ** 2) - p["a"]) / 2),
    },
    # Phase 20 M03 second wave (owner directive: no cap)
    "complex_distance_between": {
        "params": {"a": r"\$a=(-?\d+)", "b": r"\$b=(-?\d+)",
                   "c": r"\$c=(-?\d+)", "d": r"\$d=(-?\d+)"},
        "compute": lambda p: sp.sqrt((p["a"] - p["c"]) ** 2 + (p["b"] - p["d"]) ** 2),
    },
    "complex_principal_arg": {
        "params": {"re": r"\$a=([^$]+)", "im": r"\$b=([^$]+)"},
        "compute": lambda p: sp.atan2(p["im"], p["re"]),
    },
    "complex_arg_quotient": {
        "params": {"re1": r"\$a=([^$]+)", "im1": r"\$b=([^$]+)",
                   "re2": r"\$c=([^$]+)", "im2": r"\$d=([^$]+)"},
        "compute": lambda p: _pi_wrap_spec(sp.atan2(p["im1"], p["re1"]) - sp.atan2(p["im2"], p["re2"])),
    },
    "complex_modulus_sum_law": {
        "params": {"a": r"\$a=(-?\d+)", "b": r"\$b=(-?\d+)",
                   "c": r"\$c=(-?\d+)", "d": r"\$d=(-?\d+)"},
        "compute": lambda p: (p["a"] + p["c"]) ** 2 + (p["b"] + p["d"]) ** 2,
    },
    "complex_unit_circle_count": {
        "params": {"n": r"\$n=(\d+)"},
        "compute": lambda p: 2 * p["n"],
    },
    "complex_omega_product": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)"},
        "compute": lambda p: (p["a"] ** 2 + p["a"] + 1) * (p["b"] ** 2 + p["b"] + 1),
    },
    "complex_quotient_modulus": {
        "params": {"a": r"\$a=(-?\d+)", "b": r"\$b=(-?\d+)",
                   "c": r"\$c=(-?\d+)", "d": r"\$d=(-?\d+)"},
        "compute": lambda p: sp.Rational(int(p["a"]) ** 2 + int(p["b"]) ** 2,
                                         int(p["c"]) ** 2 + int(p["d"]) ** 2),
    },
    "complex_multiply_imag": {
        "params": {"a": r"\$a=(-?\d+)", "b": r"\$b=(-?\d+)",
                   "c": r"\$c=(-?\d+)", "d": r"\$d=(-?\d+)"},
        "compute": lambda p: p["a"] * p["d"] + p["b"] * p["c"],
    },
    "complex_square_imag": {
        "params": {"a": r"\$a=(-?\d+)", "b": r"\$b=(-?\d+)"},
        "compute": lambda p: 2 * p["a"] * p["b"],
    },
    "complex_linear_z_conj": {
        "params": {"p": r"\$p=(\d+)", "q": r"\$q=(\d+)",
                   "c": r"\$c=(-?\d+)", "d": r"\$d=(-?\d+)"},
        "compute": lambda p: (p["c"] / (p["p"] + p["q"])) ** 2 + (p["d"] / (p["p"] - p["q"])) ** 2,
    },
    "complex_line_distance": {
        "params": {"x1": r"\$x_1=(-?\d+)", "y1": r"\$y_1=(-?\d+)",
                   "x2": r"\$x_2=(-?\d+)", "y2": r"\$y_2=(-?\d+)",
                   "u": r"\$u=(-?\d+)", "v": r"\$v=(-?\d+)"},
        "compute": lambda p: sp.Abs((p["x2"] - p["x1"]) * (p["v"] - p["y1"])
                                    - (p["y2"] - p["y1"]) * (p["u"] - p["x1"])) / \
                   sp.sqrt((p["x2"] - p["x1"]) ** 2 + (p["y2"] - p["y1"]) ** 2),
    },
    "complex_roots_polygon_area": {
        "params": {"n": r"\$n=(\d+)", "r": r"\$r=(\d+)"},
        "compute": lambda p: sp.simplify(p["r"] ** 2 * p["n"] * sp.sin(2 * sp.pi / int(p["n"])) / 2),
    },
    "complex_solution_count": {
        "params": {"n": r"\$n=(\d+)"},
        "compute": lambda p: len(sp.solve(sp.Symbol("z") ** (int(p["n"]) + 1) - 1, sp.Symbol("z"))) + 1,
    },
    "complex_euler_cos_sum": {
        "params": {"k": r"\$k=(\d+)", "n": r"\$n=(\d+)"},
        "compute": lambda p: sp.simplify(2 * sp.cos(int(p["n"]) * sp.pi / int(p["k"]))),
    },
    "complex_power_modulus": {
        "params": {"a": r"\$a=(-?\d+)", "b": r"\$b=(-?\d+)", "n": r"\$n=(\d+)"},
        "compute": lambda p: sp.simplify(sp.sqrt(p["a"] ** 2 + p["b"] ** 2) ** p["n"]),
    },
    "complex_pure_real_param": {
        "params": {"a": r"\$a=(\d+)", "c": r"\$c=(\d+)", "d": r"\$d=(\d+)"},
        "compute": lambda p: -p["a"] * p["c"] / p["d"],
    },
    "complex_rotation_image": {
        "params": {"a": r"\$a=(-?\d+)", "b": r"\$b=(-?\d+)",
                   "c": r"\$c=(-?\d+)", "d": r"\$d=(-?\d+)"},
        "compute": lambda p: p["c"] - p["b"] + p["d"],
    },
    "complex_i_series": {
        "params": {"n": r"\$n=(\d+)"},
        "compute": lambda p: sp.simplify(sp.Abs((1 - sp.I ** int(p["n"])) / (1 - sp.I))),
    },
    "complex_circle_distance_max": {
        "params": {"a": r"\$a=(-?\d+)", "b": r"\$b=(-?\d+)", "c": r"\$c=(-?\d+)",
                   "d": r"\$d=(-?\d+)", "r": r"\$r=(\d+)"},
        "compute": lambda p: sp.sqrt((p["a"] - p["c"]) ** 2 + (p["b"] - p["d"]) ** 2) + p["r"],
    },
    "complex_triangle_area_general": {
        "params": {"x1": r"\$x_1=(-?\d+)", "y1": r"\$y_1=(-?\d+)",
                   "x2": r"\$x_2=(-?\d+)", "y2": r"\$y_2=(-?\d+)",
                   "x3": r"\$x_3=(-?\d+)", "y3": r"\$y_3=(-?\d+)"},
        "compute": lambda p: sp.Abs((p["x2"] - p["x1"]) * (p["y3"] - p["y1"])
                                    - (p["y2"] - p["y1"]) * (p["x3"] - p["x1"])) / 2,
    },
    "complex_collinear_param": {
        "params": {"x1": r"\$x_1=(-?\d+)", "y1": r"\$y_1=(-?\d+)",
                   "x2": r"\$x_2=(-?\d+)", "y2": r"\$y_2=(-?\d+)",
                   "x3": r"\$x_3=(-?\d+)"},
        "compute": lambda p: p["y1"] + (p["y2"] - p["y1"]) * (p["x3"] - p["x1"]) / (p["x2"] - p["x1"]),
    },
    "complex_amp_power_ratio": {
        "params": {"m": r"\$m=(\d+)", "n": r"\$n=(\d+)"},
        "compute": lambda p: (lambda r_: sp.simplify(r_ * sp.pi / 4) if r_ <= 4
                              else sp.simplify((r_ - 8) * sp.pi / 4))((int(p["m"]) + int(p["n"])) % 8),
    },
    # M04
    "coord_distance": {
        "params": {"x1": r"\$x_1=(\d+)", "y1": r"\$y_1=(\d+)", "x2": r"\$x_2=(\d+)", "y2": r"\$y_2=(\d+)"},
        "compute": lambda p: sp.sqrt((p["x2"] - p["x1"]) ** 2 + (p["y2"] - p["y1"]) ** 2),
    },
    "coord_slope": {
        "params": {"x1": r"\$x_1=(\d+)", "y1": r"\$y_1=(\d+)", "x2": r"\$x_2=(\d+)", "y2": r"\$y_2=(\d+)"},
        "compute": lambda p: (p["y2"] - p["y1"]) / (p["x2"] - p["x1"]),
    },
    "coord_y_intercept": {
        "params": {"m": r"\$m=(\d+)", "x0": r"\$x_0=(\d+)", "y0": r"\$y_0=(\d+)"},
        "compute": lambda p: p["y0"] - p["m"] * p["x0"],
    },
    "coord_line_at_x": {
        "params": {"x1": r"\$x_1=(\d+)", "y1": r"\$y_1=(\d+)", "x2": r"\$x_2=(\d+)",
                   "y2": r"\$y_2=(\d+)", "x0": r"\$x_0=(\d+)"},
        "compute": lambda p: p["y1"] + ((p["y2"] - p["y1"]) / (p["x2"] - p["x1"])) * (p["x0"] - p["x1"]),
    },
    # Phase 20 M04 — 82 new templates (polar, lines, circles, parabola, ellipse, hyperbola, conics)
    "polar_to_cartesian_sum": {
        "params": {"r": r"\$r=([^$]+)\$", "theta": r"\$\\theta=([^$]+)\$"},
        "compute": lambda p: p["r"] * (sp.cos(p["theta"]) + sp.sin(p["theta"])),
    },
    "cartesian_to_polar_angle": {
        "params": {"x0": r"\$x_0=([^$]+)\$", "y0": r"\$y_0=([^$]+)\$"},
        "compute": lambda p: sp.atan2(p["y0"], p["x0"]),
    },
    "polar_distance_points": {
        "params": {"r1": r"\$r_1=([^$]+)\$", "t1": r"\$\\theta_1=([^$]+)\$",
                   "r2": r"\$r_2=([^$]+)\$", "t2": r"\$\\theta_2=([^$]+)\$"},
        "compute": lambda p: sp.sqrt(p["r1"] ** 2 + p["r2"] ** 2 - 2 * p["r1"] * p["r2"] * sp.cos(p["t1"] - p["t2"])),
    },
    "polar_circle_pole_radius": {
        "params": {"g": r"\$g=([^$]+)\$", "f": r"\$f=([^$]+)\$"},
        "compute": lambda p: sp.sqrt(p["g"] ** 2 + p["f"] ** 2) / 2,
    },
    "polar_conic_eccentricity": {
        "params": {"A": r"\$A=([^$]+)\$", "B": r"\$B=([^$]+)\$"},
        "compute": lambda p: p["B"] / p["A"],
    },
    "polar_conic_min_radius": {
        "params": {"L": r"\$L=([^$]+)\$", "A": r"\$A=([^$]+)\$", "B": r"\$B=([^$]+)\$"},
        "compute": lambda p: p["L"] / (p["A"] + p["B"]),
    },
    "line_section_formula": {
        "params": {"x1": r"\$x_1=([^$]+)\$", "y1": r"\$y_1=([^$]+)\$",
                   "x2": r"\$x_2=([^$]+)\$", "y2": r"\$y_2=([^$]+)\$",
                   "m": r"\$m=([^$]+)\$", "n": r"\$n=([^$]+)\$"},
        "compute": lambda p: ((p["m"] * p["x2"] + p["n"] * p["x1"]) + (p["m"] * p["y2"] + p["n"] * p["y1"])) / (p["m"] + p["n"]),
    },
    "line_collinear_param": {
        "params": {"x1": r"\$x_1=([^$]+)\$", "y1": r"\$y_1=([^$]+)\$",
                   "x2": r"\$x_2=([^$]+)\$", "y2": r"\$y_2=([^$]+)\$",
                   "x3": r"\$x_3=([^$]+)\$"},
        "compute": lambda p: p["y1"] + (p["y2"] - p["y1"]) * (p["x3"] - p["x1"]) / (p["x2"] - p["x1"]),
    },
    "line_triangle_area_vertex": {
        "params": {"x1": r"\$x_1=([^$]+)\$", "y1": r"\$y_1=([^$]+)\$",
                   "x2": r"\$x_2=([^$]+)\$", "y2": r"\$y_2=([^$]+)\$",
                   "m": r"\$m=([^$]+)\$", "c": r"\$c=([^$]+)\$", "t": r"\$t=([^$]+)\$"},
        "compute": lambda p: sp.Abs(
            p["x1"] * (p["y2"] - (p["m"] * p["t"] + p["c"])) +
            p["x2"] * ((p["m"] * p["t"] + p["c"]) - p["y1"]) +
            p["t"] * (p["y1"] - p["y2"])
        ) / 2,
    },
    "line_acute_angle_tan": {
        "params": {"p1": r"\$p_1=([^$]+)\$", "q1": r"\$q_1=([^$]+)\$",
                   "p2": r"\$p_2=([^$]+)\$", "q2": r"\$q_2=([^$]+)\$"},
        "compute": lambda p: sp.Abs(p["p1"] * p["q2"] - p["p2"] * p["q1"]) / sp.Abs(p["p1"] * p["p2"] + p["q1"] * p["q2"]),
    },
    "line_perp_bisector_intercept": {
        "params": {"x1": r"\$x_1=([^$]+)\$", "y1": r"\$y_1=([^$]+)\$",
                   "x2": r"\$x_2=([^$]+)\$", "y2": r"\$y_2=([^$]+)\$"},
        "compute": lambda p: (p["x2"] ** 2 - p["x1"] ** 2 + p["y2"] ** 2 - p["y1"] ** 2) / (2 * (p["x2"] - p["x1"])),
    },
    "line_rotation_slope": {
        "params": {"m": r"\$m=([^$]+)\$", "alpha": r"\$\\alpha=([^$]+)\$"},
        "compute": lambda p: (p["m"] + sp.tan(p["alpha"])) / (1 - p["m"] * sp.tan(p["alpha"])),
    },
    "line_point_distance": {
        "params": {"p": r"\$p=([^$]+)\$", "q": r"\$q=([^$]+)\$", "c": r"\$c=([^$]+)\$",
                   "x0": r"\$x_0=([^$]+)\$", "y0": r"\$y_0=([^$]+)\$"},
        "compute": lambda p: sp.Abs(p["p"] * p["x0"] + p["q"] * p["y0"] + p["c"]) / sp.sqrt(p["p"] ** 2 + p["q"] ** 2),
    },
    "line_parallel_distance": {
        "params": {"p1": r"\$p_1=([^$]+)\$", "q1": r"\$q_1=([^$]+)\$", "c1": r"\$c_1=([^$]+)\$",
                   "p2": r"\$p_2=([^$]+)\$", "c2": r"\$c_2=([^$]+)\$"},
        "compute": lambda p: sp.Abs(p["c1"] - p["c2"] * p["p1"] / p["p2"]) / sp.sqrt(p["p1"] ** 2 + p["q1"] ** 2),
    },
    "circle_general_radius": {
        "params": {"k": r"\$k=([^$]+)\$", "D": r"\$D=([^$]+)\$", "E": r"\$E=([^$]+)\$", "F": r"\$F=([^$]+)\$"},
        "compute": lambda p: sp.sqrt(p["D"] ** 2 + p["E"] ** 2 - 4 * p["k"] * p["F"]) / (2 * p["k"]),
    },
    "circle_axes_intercept_sum": {
        "params": {"g": r"\$g=([^$]+)\$", "f": r"\$f=([^$]+)\$", "c": r"\$c=([^$]+)\$"},
        "compute": lambda p: 2 * sp.sqrt(p["g"] ** 2 - p["c"]) + 2 * sp.sqrt(p["f"] ** 2 - p["c"]),
    },
    "circle_touch_axis_intercept": {
        "params": {"u": r"\$u=([^$]+)\$", "v": r"\$v=([^$]+)\$"},
        "compute": lambda p: sp.sqrt(p["u"] ** 2 + p["v"] ** 2),
    },
    "circle_diameter_quadratic": {
        "params": {"p": r"\$p=([^$]+)\$", "q": r"\$q=([^$]+)\$", "r": r"\$r=([^$]+)\$", "s": r"\$s=([^$]+)\$"},
        "compute": lambda p: (p["p"] ** 2 + p["r"] ** 2) / 4 - (p["q"] + p["s"]),
    },
    "circle_secant_product_power": {
        "params": {"g": r"\$g=([^$]+)\$", "f": r"\$f=([^$]+)\$", "c": r"\$c=([^$]+)\$",
                   "x1": r"\$x_1=([^$]+)\$", "y1": r"\$y_1=([^$]+)\$"},
        "compute": lambda p: p["x1"] ** 2 + p["y1"] ** 2 + 2 * p["g"] * p["x1"] + 2 * p["f"] * p["y1"] + p["c"],
    },
    "circle_concentric_tangent_len": {
        "params": {"h": r"\$h=([^$]+)\$", "k": r"\$k=([^$]+)\$", "R": r"\$R=([^$]+)\$", "c": r"\$c=([^$]+)\$"},
        "compute": lambda p: sp.sqrt(p["R"] ** 2 - (p["h"] ** 2 + p["k"] ** 2 - p["c"])),
    },
    "circle_line_chord_length": {
        "params": {"h": r"\$h=([^$]+)\$", "k": r"\$k=([^$]+)\$", "R": r"\$R=([^$]+)\$",
                   "p": r"\$p=([^$]+)\$", "q": r"\$q=([^$]+)\$", "c": r"\$c=([^$]+)\$"},
        "compute": lambda p: 2 * sp.sqrt(p["R"] ** 2 - (p["p"] * p["h"] + p["q"] * p["k"] + p["c"]) ** 2 / (p["p"] ** 2 + p["q"] ** 2)),
    },
    "circle_orthogonal_param": {
        "params": {"g1": r"\$g_1=([^$]+)\$", "f1": r"\$f_1=([^$]+)\$", "c1": r"\$c_1=([^$]+)\$",
                   "g2": r"\$g_2=([^$]+)\$", "f2": r"\$f_2=([^$]+)\$"},
        "compute": lambda p: 2 * p["g1"] * p["g2"] + 2 * p["f1"] * p["f2"] - p["c1"],
    },
    "circle_common_tangents_count": {
        "params": {"x1": r"\$x_1=([^$]+)\$", "y1": r"\$y_1=([^$]+)\$", "r1": r"\$r_1=([^$]+)\$",
                   "x2": r"\$x_2=([^$]+)\$", "y2": r"\$y_2=([^$]+)\$", "r2": r"\$r_2=([^$]+)\$"},
        "compute": _m04_common_tangents,
    },
    "circle_point_min_distance": {
        "params": {"g": r"\$g=([^$]+)\$", "f": r"\$f=([^$]+)\$", "c": r"\$c=([^$]+)\$",
                   "x0": r"\$x_0=([^$]+)\$", "y0": r"\$y_0=([^$]+)\$"},
        "compute": lambda p: sp.sqrt((p["x0"] + p["g"]) ** 2 + (p["y0"] + p["f"]) ** 2) - sp.sqrt(p["g"] ** 2 + p["f"] ** 2 - p["c"]),
    },
    "parabola_shifted_focus_sum": {
        "params": {"D": r"\$D=([^$]+)\$", "E": r"\$E=([^$]+)\$", "F": r"\$F=([^$]+)\$"},
        "compute": lambda p: (p["E"] ** 2 - 4 * p["F"] - p["D"] ** 2) / (4 * p["D"]) - p["E"] / 2,
    },
    "parabola_focal_chord_segment": {
        "params": {"p": r"\$p=([^$]+)\$", "s": r"\$s=([^$]+)\$"},
        "compute": lambda p: p["p"] * p["s"] / (p["s"] - p["p"]),
    },
    "parabola_line_chord_length": {
        "params": {"p": r"\$p=([^$]+)\$", "m": r"\$m=([^$]+)\$", "c": r"\$c=([^$]+)\$"},
        "compute": lambda p: 4 * sp.sqrt(p["p"] * (p["p"] - p["m"] * p["c"]) * (1 + p["m"] ** 2)) / p["m"] ** 2,
    },
    "parabola_focal_triangle_area": {
        "params": {"p": r"\$p=([^$]+)\$", "t": r"\$t=([^$]+)\$"},
        "compute": lambda p: p["p"] ** 2 * (p["t"] + 1 / p["t"]),
    },
    "parabola_slope_tangent_contact": {
        "params": {"p": r"\$p=([^$]+)\$", "m": r"\$m=([^$]+)\$"},
        "compute": lambda p: p["p"] / p["m"] ** 2 + 2 * p["p"] / p["m"],
    },
    "parabola_common_tangent_intercept": {
        "params": {"p1": r"\$p_1=([^$]+)\$", "p2": r"\$p_2=([^$]+)\$"},
        "compute": lambda p: -(p["p1"] ** sp.Rational(2, 3)) * (p["p2"] ** sp.Rational(1, 3)),
    },
    "parabola_two_tangents_angle_tan": {
        "params": {"p": r"\$p=([^$]+)\$", "x0": r"\$x_0=([^$]+)\$", "y0": r"\$y_0=([^$]+)\$"},
        "compute": lambda p: sp.sqrt(p["y0"] ** 2 - 4 * p["p"] * p["x0"]) / sp.Abs(p["x0"] + p["p"]),
    },
    "parabola_normal_reintersect": {
        "params": {"p": r"\$p=([^$]+)\$", "t1": r"\$t_1=([^$]+)\$"},
        "compute": lambda p: -2 * p["p"] * (p["t1"] + 2 / p["t1"]),
    },
    "ellipse_eccentricity_major_y": {
        "params": {"p": r"\$p=([^$]+)\$", "q": r"\$q=([^$]+)\$"},
        "compute": lambda p: sp.sqrt(1 - p["p"] ** 2 / p["q"] ** 2),
    },
    "ellipse_latus_foci_params": {
        "params": {"e": r"\$e=([^$]+)\$", "d": r"\$d=([^$]+)\$"},
        "compute": lambda p: 2 * p["d"] * p["e"] * (1 - p["e"] ** 2),
    },
    "ellipse_focal_radii_product": {
        "params": {"A": r"\$A=([^$]+)\$", "B": r"\$B=([^$]+)\$", "x0": r"\$x_0=([^$]+)\$"},
        "compute": lambda p: p["A"] ** 2 - ((p["A"] ** 2 - p["B"] ** 2) / p["A"] ** 2) * p["x0"] ** 2,
    },
    "ellipse_slope_tangent_c": {
        "params": {"A": r"\$A=([^$]+)\$", "B": r"\$B=([^$]+)\$", "m": r"\$m=([^$]+)\$"},
        "compute": lambda p: sp.sqrt(p["A"] ** 2 * p["m"] ** 2 + p["B"] ** 2),
    },
    "ellipse_normal_intercept": {
        "params": {"A": r"\$A=([^$]+)\$", "B": r"\$B=([^$]+)\$", "x1": r"\$x_1=([^$]+)\$"},
        "compute": lambda p: (p["A"] ** 2 - p["B"] ** 2) * p["x1"] / p["A"] ** 2,
    },
    "hyperbola_focal_diff_eccentricity": {
        "params": {"x1": r"\$x_1=([^$]+)\$", "y1": r"\$y_1=([^$]+)\$",
                   "x2": r"\$x_2=([^$]+)\$", "y2": r"\$y_2=([^$]+)\$", "k": r"\$k=([^$]+)\$"},
        "compute": lambda p: sp.sqrt((p["x2"] - p["x1"]) ** 2 + (p["y2"] - p["y1"]) ** 2) / p["k"],
    },
    "hyperbola_parametric_focus_x": {
        "params": {"h": r"\$h=([^$]+)\$", "k": r"\$k=([^$]+)\$",
                   "A": r"\$A=([^$]+)\$", "B": r"\$B=([^$]+)\$"},
        "compute": lambda p: p["h"] + sp.sqrt(p["A"] ** 2 + p["B"] ** 2) + p["k"],
    },
    "hyperbola_slope_tangent_c": {
        "params": {"A": r"\$A=([^$]+)\$", "B": r"\$B=([^$]+)\$",
                   "p": r"\$p=([^$]+)\$", "q": r"\$q=([^$]+)\$"},
        "compute": lambda p: sp.sqrt(p["A"] ** 2 * (p["q"] / p["p"]) ** 2 - p["B"] ** 2),
    },
    "hyperbola_normal_intercept": {
        "params": {"A": r"\$A=([^$]+)\$", "B": r"\$B=([^$]+)\$", "x1": r"\$x_1=([^$]+)\$"},
        "compute": lambda p: (p["A"] ** 2 + p["B"] ** 2) * p["x1"] / p["A"] ** 2,
    },
    "conic_general_centre_sum": {
        "params": {"p": r"\$p=([^$]+)\$", "h": r"\$h=([^$]+)\$", "q": r"\$q=([^$]+)\$",
                   "g": r"\$g=([^$]+)\$", "f": r"\$f=([^$]+)\$"},
        "compute": lambda p: ((p["h"] * p["f"] - p["q"] * p["g"]) + (p["h"] * p["g"] - p["p"] * p["f"])) / (p["p"] * p["q"] - p["h"] ** 2),
    },
    # M05
    "vector_dot": {
        "params": {"a1": r"\$a_1=(\d+)", "a2": r"\$a_2=(\d+)", "b1": r"\$b_1=(\d+)", "b2": r"\$b_2=(\d+)"},
        "compute": lambda p: p["a1"] * p["b1"] + p["a2"] * p["b2"],
    },
    "vector_cross_mag": {
        "params": {"a1": r"\$a_1=(\d+)", "a2": r"\$a_2=(\d+)", "b1": r"\$b_1=(\d+)", "b2": r"\$b_2=(\d+)"},
        "compute": lambda p: sp.Abs(p["a1"] * p["b2"] - p["a2"] * p["b1"]),
    },
    "vector_magnitude": {
        "params": {"a1": r"\$a_1=(\d+)", "a2": r"\$a_2=(\d+)"},
        "compute": lambda p: sp.sqrt(p["a1"] ** 2 + p["a2"] ** 2),
    },
    "vector_projection": {
        "params": {"a1": r"\$a_1=(\d+)", "a2": r"\$a_2=(\d+)", "b1": r"\$b_1=(\d+)", "b2": r"\$b_2=(\d+)"},
        "compute": lambda p: (p["a1"] * p["b1"] + p["a2"] * p["b2"]) / sp.sqrt(p["b1"] ** 2 + p["b2"] ** 2),
    },
    # Phase 20 — 24 JELET-focused 3D Vector Algebra templates (M05)
    "vec_section_internal_sum": {
        "params": {
            "a1": r"\$A\((-?\d+),\s*-?\d+,\s*-?\d+\)\$",
            "a2": r"\$A\(-?\d+,\s*(-?\d+),\s*-?\d+\)\$",
            "a3": r"\$A\(-?\d+,\s*-?\d+,\s*(-?\d+)\)\$",
            "b1": r"\$B\((-?\d+),\s*-?\d+,\s*-?\d+\)\$",
            "b2": r"\$B\(-?\d+,\s*(-?\d+),\s*-?\d+\)\$",
            "b3": r"\$B\(-?\d+,\s*-?\d+,\s*(-?\d+)\)\$",
            "m": r"ratio \$(\d+):\d+\$",
            "n": r"ratio \$\d+:(\d+)\$",
        },
        "compute": lambda p: sum(
            (p["m"] * sp.Matrix([p["b1"], p["b2"], p["b3"]]) + p["n"] * sp.Matrix([p["a1"], p["a2"], p["a3"]]))
            / (p["m"] + p["n"])
        ),
    },
    "vec_section_external_mag_sq": {
        "params": {
            "a1": r"\$A\((-?\d+),\s*-?\d+,\s*-?\d+\)\$",
            "a2": r"\$A\(-?\d+,\s*(-?\d+),\s*-?\d+\)\$",
            "a3": r"\$A\(-?\d+,\s*-?\d+,\s*(-?\d+)\)\$",
            "b1": r"\$B\((-?\d+),\s*-?\d+,\s*-?\d+\)\$",
            "b2": r"\$B\(-?\d+,\s*(-?\d+),\s*-?\d+\)\$",
            "b3": r"\$B\(-?\d+,\s*-?\d+,\s*(-?\d+)\)\$",
            "m": r"ratio \$(\d+):\d+\$",
            "n": r"ratio \$\d+:(\d+)\$",
        },
        "compute": lambda p: (
            (p["m"] * sp.Matrix([p["b1"], p["b2"], p["b3"]]) - p["n"] * sp.Matrix([p["a1"], p["a2"], p["a3"]]))
            / (p["m"] - p["n"])
        ).dot(
            (p["m"] * sp.Matrix([p["b1"], p["b2"], p["b3"]]) - p["n"] * sp.Matrix([p["a1"], p["a2"], p["a3"]]))
            / (p["m"] - p["n"])
        ),
    },
    "vec_collinear_points_param": {
        "params": {
            "a1": r"\$A\((-?\d+),\s*-?\d+,\s*-?\d+\)\$",
            "a2": r"\$A\(-?\d+,\s*(-?\d+),\s*-?\d+\)\$",
            "a3": r"\$A\(-?\d+,\s*-?\d+,\s*(-?\d+)\)\$",
            "b1": r"\$B\((-?\d+),\s*-?\d+,\s*-?\d+\)\$",
            "b2": r"\$B\(-?\d+,\s*(-?\d+),\s*-?\d+\)\$",
            "b3": r"\$B\(-?\d+,\s*-?\d+,\s*(-?\d+)\)\$",
            "c3": r"\$C\(\\alpha,\s*\\beta,\s*(-?\d+)\)\$",
        },
        "compute": lambda p: (
            p["a1"] + p["a2"]
            + ((p["c3"] - p["a3"]) / (p["b3"] - p["a3"])) * ((p["b1"] - p["a1"]) + (p["b2"] - p["a2"]))
        ),
    },
    "vec_direction_cosines_comp": {
        "params": {
            "R": r"\$R=(\d+)\$",
            "a_deg": r"\$\\alpha=(\d+)\^\{\\circ\}\$",
            "b_deg": r"\$\\beta=(\d+)\^\{\\circ\}\$",
        },
        "compute": lambda p: p["R"] * sp.sqrt(
            1 - sp.cos(p["a_deg"] * sp.pi / 180) ** 2 - sp.cos(p["b_deg"] * sp.pi / 180) ** 2
        ),
    },
    "vec_unit_xy_perp_weighted": {
        "params": {
            "vp": r"\\vec\{v\}\s*=\s*(\d+)\\hat\{i\}",
            "vq": r"\\vec\{v\}\s*=\s*\d+\\hat\{i\}\s*-\s*(\d+)\\hat\{j\}",
            "w1": r"\$w_\{1\}=(-?\d+)\$",
            "w2": r"\$w_\{2\}=(-?\d+)\$",
        },
        "compute": lambda p: (p["w1"] * p["vq"] + p["w2"] * p["vp"]) / sp.sqrt(p["vp"] ** 2 + p["vq"] ** 2),
    },
    "vec_decomp_perp_mag_sq": {
        "params": {
            "a1": r"\$\\vec\{a\}\s*=\s*(-?\d+)\\hat\{i\}",
            "a2": r"\$\\vec\{a\}\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "a3": r"\$\\vec\{a\}\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
            "b1": r"\$\\vec\{b\}\s*=\s*(-?\d+)\\hat\{i\}",
            "b2": r"\$\\vec\{b\}\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "b3": r"\$\\vec\{b\}\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
        },
        "compute": lambda p: (
            sp.Matrix([p["a1"], p["a2"], p["a3"]]).cross(sp.Matrix([p["b1"], p["b2"], p["b3"]])).dot(
                sp.Matrix([p["a1"], p["a2"], p["a3"]]).cross(sp.Matrix([p["b1"], p["b2"], p["b3"]]))
            )
            / sp.Matrix([p["b1"], p["b2"], p["b3"]]).dot(sp.Matrix([p["b1"], p["b2"], p["b3"]]))
        ),
    },
    "vec_zero_sum_pairwise_dot": {
        "params": {
            "ma": r"\$\|\\vec\{a\}\|=(\d+)\$",
            "mb": r"\$\|\\vec\{b\}\|=(\d+)\$",
            "mc": r"\$\|\\vec\{c\}\|=(\d+)\$",
        },
        "compute": lambda p: -(p["ma"] ** 2 + p["mb"] ** 2 + p["mc"] ** 2) / sp.Integer(2),
    },
    "vec_zero_sum_angle_cos": {
        "params": {
            "ma": r"\$\|\\vec\{a\}\|=(\d+)\$",
            "mb": r"\$\|\\vec\{b\}\|=(\d+)\$",
            "mc": r"\$\|\\vec\{c\}\|=(\d+)\$",
        },
        "compute": lambda p: (p["mc"] ** 2 - p["ma"] ** 2 - p["mb"] ** 2) / (2 * p["ma"] * p["mb"]),
    },
    "vec_linear_comb_modulus_sq": {
        "params": {
            "ma": r"\$\|\\vec\{a\}\|=(\d+)\$",
            "mb": r"\$\|\\vec\{b\}\|=(\d+)\$",
            "th_deg": r"\$\\theta=(\d+)\^\{\\circ\}\$",
            "m": r"\$m=(\d+)\$",
            "n": r"\$n=(\d+)\$",
        },
        "compute": lambda p: (
            p["m"] ** 2 * p["ma"] ** 2
            + p["n"] ** 2 * p["mb"] ** 2
            - 2 * p["m"] * p["n"] * p["ma"] * p["mb"] * sp.cos(p["th_deg"] * sp.pi / 180)
        ),
    },
    "vec_angle_cos_3d": {
        "params": {
            "a1": r"\$\\vec\{a\}\s*=\s*(-?\d+)\\hat\{i\}",
            "a2": r"\$\\vec\{a\}\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "a3": r"\$\\vec\{a\}\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
            "b1": r"\$\\vec\{b\}\s*=\s*(-?\d+)\\hat\{i\}",
            "b2": r"\$\\vec\{b\}\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "b3": r"\$\\vec\{b\}\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
        },
        "compute": lambda p: (
            sp.Matrix([p["a1"], p["a2"], p["a3"]]).dot(sp.Matrix([p["b1"], p["b2"], p["b3"]]))
            / (
                sp.Matrix([p["a1"], p["a2"], p["a3"]]).norm()
                * sp.Matrix([p["b1"], p["b2"], p["b3"]]).norm()
            )
        ),
    },
    "vec_orthogonal_param": {
        "params": {
            "a1": r"\$\\vec\{a\}\s*=\s*(-?\d+)\\hat\{i\}\s*\+\s*\\lambda\\hat\{j\}",
            "a3": r"\$\\vec\{a\}\s*=\s*-?\d+\\hat\{i\}\s*\+\s*\\lambda\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
            "b1": r"\$\\vec\{b\}\s*=\s*(-?\d+)\\hat\{i\}",
            "b2": r"\$\\vec\{b\}\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "b3": r"\$\\vec\{b\}\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
        },
        "compute": lambda p: -(p["a1"] * p["b1"] + p["a3"] * p["b3"]) / p["b2"],
    },
    "vec_work_done_resultant": {
        "params": {
            "f1": r"\$\\vec\{F\}_1\s*=\s*(-?\d+)\\hat\{i\}",
            "f2": r"\$\\vec\{F\}_1\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "f3": r"\$\\vec\{F\}_1\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
            "g1": r"\$\\vec\{F\}_2\s*=\s*(-?\d+)\\hat\{i\}",
            "g2": r"\$\\vec\{F\}_2\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "g3": r"\$\\vec\{F\}_2\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
            "x1": r"\$A\((-?\d+),\s*-?\d+,\s*-?\d+\)\$",
            "y1": r"\$A\(-?\d+,\s*(-?\d+),\s*-?\d+\)\$",
            "z1": r"\$A\(-?\d+,\s*-?\d+,\s*(-?\d+)\)\$",
            "x2": r"\$B\((-?\d+),\s*-?\d+,\s*-?\d+\)\$",
            "y2": r"\$B\(-?\d+,\s*(-?\d+),\s*-?\d+\)\$",
            "z2": r"\$B\(-?\d+,\s*-?\d+,\s*(-?\d+)\)\$",
        },
        "compute": lambda p: (
            sp.Matrix([p["f1"] + p["g1"], p["f2"] + p["g2"], p["f3"] + p["g3"]]).dot(
                sp.Matrix([p["x2"] - p["x1"], p["y2"] - p["y1"], p["z2"] - p["z1"]])
            )
        ),
    },
    "vec_projection_3d_on_sum": {
        "params": {
            "a1": r"\$\\vec\{a\}\s*=\s*(-?\d+)\\hat\{i\}",
            "a2": r"\$\\vec\{a\}\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "a3": r"\$\\vec\{a\}\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
            "b1": r"\$\\vec\{b\}\s*=\s*(-?\d+)\\hat\{i\}",
            "b2": r"\$\\vec\{b\}\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "b3": r"\$\\vec\{b\}\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
            "c1": r"\$\\vec\{c\}\s*=\s*(-?\d+)\\hat\{i\}",
            "c2": r"\$\\vec\{c\}\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "c3": r"\$\\vec\{c\}\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
        },
        "compute": lambda p: (
            sp.Matrix([p["a1"], p["a2"], p["a3"]]).dot(
                sp.Matrix([p["b1"] + p["c1"], p["b2"] + p["c2"], p["b3"] + p["c3"]])
            )
            / sp.Matrix([p["b1"] + p["c1"], p["b2"] + p["c2"], p["b3"] + p["c3"]]).norm()
        ),
    },
    "vec_perp_both_scaled": {
        "params": {
            "M": r"\$M=(\d+)\$",
            "a1": r"\$\\vec\{a\}\s*=\s*(-?\d+)\\hat\{i\}",
            "a2": r"\$\\vec\{a\}\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "a3": r"\$\\vec\{a\}\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
            "b1": r"\$\\vec\{b\}\s*=\s*(-?\d+)\\hat\{i\}",
            "b2": r"\$\\vec\{b\}\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "b3": r"\$\\vec\{b\}\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
        },
        "compute": lambda p: (
            lambda n_vec: (
                sp.sign(n_vec[2]) * p["M"] * n_vec.dot(sp.Matrix([1, 2, 3])) / n_vec.norm()
            )
        )(sp.Matrix([p["a1"], p["a2"], p["a3"]]).cross(sp.Matrix([p["b1"], p["b2"], p["b3"]]))),
    },
    "vec_lagrange_identity": {
        "params": {
            "ma": r"\$\|\\vec\{a\}\|=(\d+)\$",
            "mb": r"\$\|\\vec\{b\}\|=(\d+)\$",
            "dot": r"\$\\vec\{a\}\\cdot\\vec\{b\}=(-?\d+)\$",
        },
        "compute": lambda p: sp.sqrt(p["ma"] ** 2 * p["mb"] ** 2 - p["dot"] ** 2),
    },
    "vec_triangle_area_3d": {
        "params": {
            "a1": r"\$A\((-?\d+),\s*-?\d+,\s*-?\d+\)\$",
            "a2": r"\$A\(-?\d+,\s*(-?\d+),\s*-?\d+\)\$",
            "a3": r"\$A\(-?\d+,\s*-?\d+,\s*(-?\d+)\)\$",
            "b1": r"\$B\((-?\d+),\s*-?\d+,\s*-?\d+\)\$",
            "b2": r"\$B\(-?\d+,\s*(-?\d+),\s*-?\d+\)\$",
            "b3": r"\$B\(-?\d+,\s*-?\d+,\s*(-?\d+)\)\$",
            "c1": r"\$C\((-?\d+),\s*-?\d+,\s*-?\d+\)\$",
            "c2": r"\$C\(-?\d+,\s*(-?\d+),\s*-?\d+\)\$",
            "c3": r"\$C\(-?\d+,\s*-?\d+,\s*(-?\d+)\)\$",
        },
        "compute": lambda p: (
            sp.Matrix([p["b1"] - p["a1"], p["b2"] - p["a2"], p["b3"] - p["a3"]])
            .cross(sp.Matrix([p["c1"] - p["a1"], p["c2"] - p["a2"], p["c3"] - p["a3"]]))
            .norm()
            / sp.Integer(2)
        ),
    },
    "vec_parallelogram_diag_area": {
        "params": {
            "a1": r"\$\\vec\{d\}_1\s*=\s*(-?\d+)\\hat\{i\}",
            "a2": r"\$\\vec\{d\}_1\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "a3": r"\$\\vec\{d\}_1\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
            "b1": r"\$\\vec\{d\}_2\s*=\s*(-?\d+)\\hat\{i\}",
            "b2": r"\$\\vec\{d\}_2\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "b3": r"\$\\vec\{d\}_2\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
        },
        "compute": lambda p: (
            sp.Matrix([p["a1"], p["a2"], p["a3"]]).cross(sp.Matrix([p["b1"], p["b2"], p["b3"]])).norm()
            / sp.Integer(2)
        ),
    },
    "vec_moment_of_force_dir": {
        "params": {
            "Fmag": r"\$F=(\d+)\$",
            "u1": r"\$\\vec\{u\}\s*=\s*(-?\d+)\\hat\{i\}",
            "u2": r"\$\\vec\{u\}\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "u3": r"\$\\vec\{u\}\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
            "x1": r"\$P\((-?\d+),\s*-?\d+,\s*-?\d+\)\$",
            "y1": r"\$P\(-?\d+,\s*(-?\d+),\s*-?\d+\)\$",
            "z1": r"\$P\(-?\d+,\s*-?\d+,\s*(-?\d+)\)\$",
            "x0": r"\$A\((-?\d+),\s*-?\d+,\s*-?\d+\)\$",
            "y0": r"\$A\(-?\d+,\s*(-?\d+),\s*-?\d+\)\$",
            "z0": r"\$A\(-?\d+,\s*-?\d+,\s*(-?\d+)\)\$",
        },
        "compute": lambda p: (
            lambda u_vec, r_vec: (
                r_vec.cross(p["Fmag"] * u_vec / u_vec.norm()).dot(sp.Matrix([1, 2, 3]))
            )
        )(
            sp.Matrix([p["u1"], p["u2"], p["u3"]]),
            sp.Matrix([p["x1"] - p["x0"], p["y1"] - p["y0"], p["z1"] - p["z0"]]),
        ),
    },
    "vec_parallelepiped_volume": {
        "params": {
            "a1": r"\$\\vec\{a\}\s*=\s*(-?\d+)\\hat\{i\}",
            "a2": r"\$\\vec\{a\}\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "a3": r"\$\\vec\{a\}\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
            "b1": r"\$\\vec\{b\}\s*=\s*(-?\d+)\\hat\{i\}",
            "b2": r"\$\\vec\{b\}\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "b3": r"\$\\vec\{b\}\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
            "c1": r"\$\\vec\{c\}\s*=\s*(-?\d+)\\hat\{i\}",
            "c2": r"\$\\vec\{c\}\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "c3": r"\$\\vec\{c\}\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
        },
        "compute": lambda p: sp.Abs(
            sp.Matrix([[p["a1"], p["a2"], p["a3"]], [p["b1"], p["b2"], p["b3"]], [p["c1"], p["c2"], p["c3"]]]).det()
        ),
    },
    "vec_tetrahedron_fourth_vertex": {
        "params": {
            "V": r"\$V=(\d+)\$",
            "a1": r"\$A\((-?\d+),\s*-?\d+,\s*-?\d+\)\$",
            "a2": r"\$A\(-?\d+,\s*(-?\d+),\s*-?\d+\)\$",
            "a3": r"\$A\(-?\d+,\s*-?\d+,\s*(-?\d+)\)\$",
            "b1": r"\$B\((-?\d+),\s*-?\d+,\s*-?\d+\)\$",
            "b2": r"\$B\(-?\d+,\s*(-?\d+),\s*-?\d+\)\$",
            "b3": r"\$B\(-?\d+,\s*-?\d+,\s*(-?\d+)\)\$",
            "c1": r"\$C\((-?\d+),\s*-?\d+,\s*-?\d+\)\$",
            "c2": r"\$C\(-?\d+,\s*(-?\d+),\s*-?\d+\)\$",
            "c3": r"\$C\(-?\d+,\s*-?\d+,\s*(-?\d+)\)\$",
            "x0": r"\$D\((-?\d+),\s*-?\d+,\s*z\)\$",
            "y0": r"\$D\(-?\d+,\s*(-?\d+),\s*z\)\$",
        },
        "compute": lambda p: sp.solve(
            sp.Matrix([
                [p["b1"] - p["a1"], p["b2"] - p["a2"], p["b3"] - p["a3"]],
                [p["c1"] - p["a1"], p["c2"] - p["a2"], p["c3"] - p["a3"]],
                [p["x0"] - p["a1"], p["y0"] - p["a2"], sp.Symbol("z") - p["a3"]],
            ]).det() - 6 * p["V"],
            sp.Symbol("z"),
        )[0],
    },
    "vec_coplanar_param": {
        "params": {
            "a1": r"\$\\vec\{a\}\s*=\s*(-?\d+)\\hat\{i\}",
            "a2": r"\$\\vec\{a\}\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "a3": r"\$\\vec\{a\}\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
            "b1": r"\$\\vec\{b\}\s*=\s*(-?\d+)\\hat\{i\}",
            "b2": r"\$\\vec\{b\}\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "b3": r"\$\\vec\{b\}\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
            "c2": r"\$\\vec\{c\}\s*=\s*\\lambda\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "c3": r"\$\\vec\{c\}\s*=\s*\\lambda\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
        },
        "compute": lambda p: sp.solve(
            sp.Matrix([
                [p["a1"], p["a2"], p["a3"]],
                [p["b1"], p["b2"], p["b3"]],
                [sp.Symbol("lam"), p["c2"], p["c3"]],
            ]).det(),
            sp.Symbol("lam"),
        )[0],
    },
    "vec_stp_linear_cycle": {
        "params": {
            "K": r"\$\[\\vec\{a\}\\\;\\vec\{b\}\\\;\\vec\{c\}\]\s*=\s*(-?\d+)\$",
            "p": r"\$\[(-?\d+)\\vec\{a\}",
            "q": r"\$\[-?\d+\\vec\{a\}\s*([+-]\s*\d+)\\vec\{b\}",
            "r": r"\\vec\{b\},\s*\\;\s*(-?\d+)\\vec\{b\}",
            "s": r"\\vec\{b\},\s*\\;\s*-?\d+\\vec\{b\}\s*([+-]\s*\d+)\\vec\{c\}",
            "t": r"\\vec\{c\},\s*\\;\s*(-?\d+)\\vec\{c\}",
            "u": r"\\vec\{c\},\s*\\;\s*-?\d+\\vec\{c\}\s*([+-]\s*\d+)\\vec\{a\}\]\$",
        },
        "compute": lambda p: sp.Matrix([
            [p["p"], p["q"], 0],
            [0, p["r"], p["s"]],
            [p["u"], 0, p["t"]],
        ]).det() * p["K"],
    },
    "vec_vtp_baccab_dot": {
        "params": {
            "a1": r"\$\\vec\{a\}\s*=\s*(-?\d+)\\hat\{i\}",
            "a2": r"\$\\vec\{a\}\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "a3": r"\$\\vec\{a\}\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
            "b1": r"\$\\vec\{b\}\s*=\s*(-?\d+)\\hat\{i\}",
            "b2": r"\$\\vec\{b\}\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "b3": r"\$\\vec\{b\}\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
            "c1": r"\$\\vec\{c\}\s*=\s*(-?\d+)\\hat\{i\}",
            "c2": r"\$\\vec\{c\}\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "c3": r"\$\\vec\{c\}\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
        },
        "compute": lambda p: (
            sp.Matrix([p["a1"], p["a2"], p["a3"]])
            .cross(
                sp.Matrix([p["b1"], p["b2"], p["b3"]]).cross(sp.Matrix([p["c1"], p["c2"], p["c3"]]))
            )
            .dot(sp.Matrix([1, 2, 3]))
        ),
    },
    "vec_linear_comb_3d_coeffs": {
        "params": {
            "a1": r"\$\\vec\{a\}\s*=\s*(-?\d+)\\hat\{i\}",
            "a2": r"\$\\vec\{a\}\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "a3": r"\$\\vec\{a\}\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
            "b1": r"\$\\vec\{b\}\s*=\s*(-?\d+)\\hat\{i\}",
            "b2": r"\$\\vec\{b\}\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "b3": r"\$\\vec\{b\}\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
            "c1": r"\$\\vec\{c\}\s*=\s*(-?\d+)\\hat\{i\}",
            "c2": r"\$\\vec\{c\}\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "c3": r"\$\\vec\{c\}\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\$",
            "v1": r"\$\\vec\{v\}\s*=\s*(-?\d+)\\hat\{i\}",
            "v2": r"\$\\vec\{v\}\s*=\s*-?\d+\\hat\{i\}\s*([+-]\s*\d+)\\hat\{j\}",
            "v3": r"\$\\vec\{v\}\s*=\s*-?\d+\\hat\{i\}\s*[+-]\s*\d+\\hat\{j\}\s*([+-]\s*\d+)\\hat\{k\}\s*=",
        },
        "compute": lambda p: (
            sp.Matrix([1, 2, 3]).dot(
                sp.Matrix([
                    [p["a1"], p["b1"], p["c1"]],
                    [p["a2"], p["b2"], p["c2"]],
                    [p["a3"], p["b3"], p["c3"]],
                ]).inv()
                * sp.Matrix([p["v1"], p["v2"], p["v3"]])
            )
        ),
    },
    # M06
    "derivative_value": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(\d+)", "x0": r"\$x_0=(\d+)"},
        "compute": lambda p: 2 * p["a"] * p["x0"] + p["b"],
    },
    "second_derivative": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "c": r"\$c=(\d+)", "x0": r"\$x_0=(\d+)"},
        "compute": lambda p: 6 * p["a"] * p["x0"] + 2 * p["b"],
    },
    "tangent_slope": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "x0": r"\$x_0=(\d+)"},
        "compute": lambda p: 2 * p["a"] * p["x0"] + p["b"],
    },
    "limit_value": {
        "params": {"a": r"\$a=(\d+)"},
        "compute": lambda p: 2 * p["a"],
    },
    # M06 Phase 20 independent SymPy re-derivation specs (52 new types)
    "func_domain_sqrt_interval": {
        "params": {
            "b": r"\\sqrt\{(\d+)\s*-\s*\d+x\}",
            "p": r"\\sqrt\{\d+\s*-\s*(\d+)x\}",
            "q": r"\\dfrac\{1\}\{\\sqrt\{(\d+)x\s*-\s*\d+\}\}",
            "a0": r"\\dfrac\{1\}\{\\sqrt\{\d+x\s*-\s*(\d+)\}\}",
        },
        "compute": lambda p: sp.Rational(p["b"], p["p"]) - sp.Rational(p["a0"], p["q"]),
    },
    "func_domain_arcsin_log": {
        "params": {
            "b": r"\\log_\{(\d+)\}",
            "k": r"\\dfrac\{x\^\{2\}\}\{(\d+)\}",
        },
        "compute": lambda p: sp.sqrt(sp.Rational(p["k"], p["b"])) + sp.sqrt(p["k"] * p["b"]),
    },
    "func_range_trig_linear": {
        "params": {
            "p": r"f\(x\)\s*=\s*(\d+)\\sin x",
            "q": r"\\sin x\s*\+\s*(\d+)\\cos x",
            "c": r"\\cos x\s*([+-]\s*\d+)",
        },
        "compute": lambda p: (
            2 * (p["c"] + sp.sqrt(p["p"]**2 + p["q"]**2))
            + (p["c"] - sp.sqrt(p["p"]**2 + p["q"]**2))
        ),
    },
    "func_range_quad_rational": {
        "params": {
            "p": r"\\dfrac\{(\d+)x\^\{2\}",
            "q": r"x\^\{2\}\s*\+\s*(\d+)\}\{x\^\{2\}",
            "r": r"\}\{x\^\{2\}\s*\+\s*(\d+)\}",
        },
        "compute": lambda p: (
            sp.limit((p["p"] * sp.Symbol("x")**2 + p["q"]) / (sp.Symbol("x")**2 + p["r"]), sp.Symbol("x"), sp.oo)
            + sp.Rational(p["q"], p["r"])
        ),
    },
    "func_period_trig_sum": {
        "params": {
            "p": r"\\sin\\!\\left\(\\dfrac\{\\pi x\}\{(\d+)\}",
            "q": r"\\cos\\!\\left\(\\dfrac\{\\pi x\}\{(\d+)\}",
        },
        "compute": lambda p: sp.lcm(2 * p["p"], 2 * p["q"]),
    },
    "func_composition_eval": {
        "params": {
            "ca": r"f\(x\)\s*=\s*(-?\d+)x\^\{2\}",
            "cb": r"x\^\{2\}\s*([+-]\s*\d+)x",
            "cc": r"x\s*([+-]\s*\d+)\$\s*and\s*\$g",
            "gp": r"g\(x\)\s*=\s*(-?\d+)x",
            "gq": r"g\(x\)\s*=\s*-?\d+x\s*([+-]\s*\d+)\$",
            "x0": r"\\circ g\)\((-?\d+)\)",
        },
        "compute": lambda p: (
            lambda u: p["ca"] * u**2 + p["cb"] * u + p["cc"]
        )(p["gp"] * p["x0"] + p["gq"]),
    },
    "func_even_odd_decomp": {
        "params": {
            "p": r"f\(x\)\s*=\s*(\d+)\\cdot",
            "base": r"\\cdot\s*(\d+)\^\{x\}",
            "m": r"\$g\((\d+)\)",
            "n": r"\+\s*h\((\d+)\)\$",
        },
        "compute": lambda p: (
            sp.Rational(p["p"], 2) * (p["base"]**p["m"] + p["base"]**(-p["m"]))
            + sp.Rational(p["p"], 2) * (p["base"]**p["n"] - p["base"]**(-p["n"]))
        ),
    },
    "func_exp_sym_sum": {
        "defaults": {"k": 1},
        "params": {
            "big_a": r"f\(x\)\s*=\s*\\dfrac\{(\d+)\^\{x\}\}",
            "n": r"f\\!\\left\(\\dfrac\{1\}\{(\d+)\}",
            "k": r"value of \$(\d*)(?:\\!)?\\left\[f",
        },
        "check_stem": lambda s, p: (
            sp.sqrt(p["big_a"]).is_integer
            and int(p["n"]) >= 4
            and int(p["n"]) % 2 == 0
            and f"\\dfrac{{{int(p['big_a'])}^{{x}}}}{{{int(p['big_a'])}^{{x}} + {int(sp.sqrt(p['big_a']))}}}" in s
            and f"f\\!\\left(\\dfrac{{2}}{{{int(p['n'])}}}\\right)" in s
            and f"f\\!\\left(\\dfrac{{{int(p['n']) - 1}}}{{{int(p['n'])}}}\\right)\\right] + f(1)$" in s
        ),
        "compute": lambda p: (
            p["k"] * sum(
                sp.simplify(
                    p["big_a"]**sp.Rational(r, int(p["n"]))
                    / (p["big_a"]**sp.Rational(r, int(p["n"])) + sp.sqrt(p["big_a"]))
                )
                for r in range(1, int(p["n"]))
            )
            + sp.Rational(p["big_a"], p["big_a"] + sp.sqrt(p["big_a"]))
        ),
    },
    "lim_inf_radical_diff": {
        "defaults": {"big_a": 1, "b": 1, "c": 1},
        "params": {
            "big_a": r"\\sqrt\{(\d*)x\^\{2\}\s*\+",
            "b": r"\\sqrt\{\d*x\^\{2\}\s*\+\s*(\d*)x\}",
            "c": r"-\s*\\sqrt\{\d*x\^\{2\}\s*-\s*(\d*)x\}",
        },
        "compute": lambda p: (
            lambda x: sp.limit(
                sp.sqrt(p["big_a"] * x**2 + p["b"] * x)
                - sp.sqrt(p["big_a"] * x**2 - p["c"] * x),
                x, sp.oo,
            )
        )(sp.Symbol("x", positive=True)),
    },
    "lim_alg_radical_zero": {
        "defaults": {"p": 1, "q": 1},
        "params": {
            "big_a": r"\\sqrt\{(\d+)\s*\+",
            "p": r"\\sqrt\{\d+\s*\+\s*(\d*)x\}",
            "q": r"-\s*\\sqrt\{\d+\s*-\s*(\d*)x\}",
        },
        "compute": lambda p: (
            lambda x: sp.limit(
                (sp.sqrt(p["big_a"] + p["p"] * x) - sp.sqrt(p["big_a"] - p["q"] * x)) / x,
                x, 0,
            )
        )(sp.Symbol("x", real=True)),
    },
    "lim_power_formula": {
        "params": {
            "a0": r"\\lim_\{x\\to\s*(\d+)\}",
            "n": r"\\dfrac\{x\^\{(\d+)\}",
            "m": r"\}\{x\^\{(\d+)\}",
        },
        "compute": lambda p: (
            lambda x: sp.limit(
                (x**p["n"] - p["a0"]**p["n"]) / (x**p["m"] - p["a0"]**p["m"]),
                x, p["a0"],
            )
        )(sp.Symbol("x")),
    },
    "lim_trig_standard": {
        "params": {
            "p": r"\\sin\((\d+)x\)",
            "q": r"\\tan\((\d+)x\)",
            "r": r"\}\{(\d+)x\}",
        },
        "compute": lambda p: (
            lambda x: sp.limit((sp.sin(p["p"] * x) + sp.tan(p["q"] * x)) / (p["r"] * x), x, 0)
        )(sp.Symbol("x")),
    },
    "lim_trig_sin_pi_cos2": {
        "defaults": {"n": 1, "p": 1, "b": 1},
        "params": {
            "n": r"\\sin\\!\\left\((\d*)\\pi",
            "p": r"\\cos\^\{2\}\((\d*)x\)",
            "b": r"\}\{(\d*)x\^\{2\}\}",
        },
        "compute": lambda p: (
            lambda x: sp.limit(
                sp.sin(p["n"] * sp.pi * sp.cos(p["p"] * x)**2) / (p["b"] * x**2),
                x, 0,
            )
        )(sp.Symbol("x", real=True)),
    },
    "lim_exp_log_standard": {
        "defaults": {"b": 1},
        "params": {
            "p": r"\\dfrac\{e\^\{(-?\d+)x\}",
            "b": r"-\s*e\^\{(-?\d*)x\}\}",
            "c": r"\\ln\(1\s*\+\s*(\d+)x\)",
        },
        "compute": lambda p: (
            lambda x: sp.limit(
                (sp.exp(p["p"] * x) - sp.exp(p["b"] * x)) / sp.log(1 + p["c"] * x),
                x, 0,
            )
        )(sp.Symbol("x", real=True)),
    },
    "lim_one_inf_rational": {
        "defaults": {"p": 1, "b": 1},
        "params": {
            "p": r"\\dfrac\{1\s*\+\s*(\d*)x\}",
            "b": r"\}\{1\s*-\s*(\d*)x\}",
            "c": r"\^\{(\d+)/x\}",
        },
        "compute": lambda p: (
            lambda x: sp.limit(
                (p["c"] / x) * sp.log((1 + p["p"] * x) / (1 - p["b"] * x)),
                x, 0,
            )
        )(sp.Symbol("x", real=True)),
    },
    "lim_one_inf_exp_trig": {
        "defaults": {"p": 1, "b": 1, "c": 1},
        "params": {
            "p": r"e\^\{(\d*)x\}",
            "b": r"\+\s*(\d*)\\sin\(",
            "c": r"\\sin\((\d*)x\)",
            "d": r"\^\{(\d+)/x\}",
        },
        "compute": lambda p: (
            lambda x: sp.limit(
                (p["d"] / x) * sp.log(sp.exp(p["p"] * x) + p["b"] * sp.sin(p["c"] * x)),
                x, 0,
            )
        )(sp.Symbol("x", real=True)),
    },
    "lim_lhospital_log_cos": {
        "defaults": {"p": 1, "b": 1, "c": 1},
        "params": {
            "p": r"\\dfrac\{(\d*)x\\ln",
            "b": r"\\cos\s*(\d*)x\)",
            "c": r"\\ln\(1\s*\+\s*(\d*)x\)",
        },
        "check_stem": lambda s, p: (
            (lambda cx: f"e^{{-\\sin({cx})}} - 1 + \\ln(1 + {cx})" in s)(
                "x" if p["c"] == 1 else f"{int(p['c'])}x"
            )
        ),
        "compute": lambda p: (
            lambda x: sp.limit(
                p["p"] * x * sp.log(sp.cos(p["b"] * x))
                / (sp.exp(-sp.sin(p["c"] * x)) - 1 + sp.log(1 + p["c"] * x)),
                x, 0,
            )
        )(sp.Symbol("x", real=True)),
    },
    "lim_lhospital_two_param": {
        "defaults": {"p": 1, "c": 1},
        "params": {
            "p": r"a\\sin\((\d*)x\)",
            "c": r"-\s*bx\s*\+\s*(\d*)x\^\{3\}",
            "L": r"=\s*(-?\d+)\$",
        },
        "compute": lambda p: (
            lambda a_s, b_s, x: (
                lambda sol: sp.simplify(sol[a_s] + sol[b_s])
            )(
                sp.solve(
                    [
                        sp.series(a_s * sp.sin(p["p"] * x) - b_s * x + p["c"] * x**3, x, 0, 4).removeO().coeff(x, 1),
                        sp.series(a_s * sp.sin(p["p"] * x) - b_s * x + p["c"] * x**3, x, 0, 4).removeO().coeff(x, 3) - p["L"],
                    ],
                    [a_s, b_s],
                )
            )
        )(*sp.symbols("a_s b_s x")),
    },
    "lim_lhospital_sqrt_ratio": {
        "params": {
            "fa": r"f\(a\)\s*=\s*(\d+)",
            "pa": r"\\phi\(a\)\s*=\s*(\d+)",
            "k": r"f'\(a\)\s*=\s*(\d+)\\phi'\(a\)",
        },
        "compute": lambda p: p["k"] * sp.sqrt(p["pa"]) / sp.sqrt(p["fa"]),
    },
    "lim_composite_piecewise": {
        "params": {
            "c": r"\\begin\{cases\}\s*(-?\d+)\s*\+\s*\\sin x",
            "p": r"g\(x\)\s*=\s*\\begin\{cases\}\s*(\d+)x\^\{2\}",
            "q": r"g\(x\)\s*=\s*\\begin\{cases\}\s*\d+x\^\{2\}\s*([+-]\s*\d+),",
        },
        "compute": lambda p: p["p"] * p["c"]**2 + p["q"],
    },
    "lim_pointwise_power_n": {
        "defaults": {"c": 1},
        "params": {
            "p": r"\\dfrac\{(\d+)x\^\{2n\}",
            "b": r"x\^\{2n\}\s*-\s*(\d+)\}",
            "c": r"\}\{(\d*)x\^\{2n\}\s*\+",
            "d": r"x\^\{2n\}\s*\+\s*(\d+)\}",
        },
        "compute": lambda p: (
            lambda n: sum(
                sp.limit(
                    (p["p"] * xv**(2 * n) - p["b"]) / (p["c"] * xv**(2 * n) + p["d"]),
                    n, sp.oo,
                )
                for xv in (sp.Integer(2), sp.Integer(1), sp.Rational(1, 2))
            )
        )(sp.Symbol("n", integer=True, positive=True)),
    },
    "lim_pointwise_cos_power": {
        "defaults": {"r": 1},
        "params": {
            "p": r"\\dfrac\{(\d+)\s*\+",
            "q": r"\+\s*(\d+)\\cos\^\{2n\}",
            "r": r"\}\{1\s*\+\s*(\d*)\\cos\^\{2n\}",
        },
        "compute": lambda p: (
            sp.Rational(p["p"] + p["q"], 1 + p["r"]) + 2 * p["p"]
        ),
    },
    "lim_floor_squeeze": {
        "params": {
            "b": r"\\dfrac\{x\}\{(\d+)\}",
            "step": r"\\left\\lfloor\s*\\dfrac\{(\d+)\}\{x\}",
            "n": r"\((\d+)\s+terms",
        },
        "compute": lambda p: sp.Rational(p["step"] * p["n"] * (p["n"] + 1), 2 * p["b"]),
    },
    "lim_double_root_residue": {
        "params": {
            "sa": r"f\(x\)\s*=\s*\(x\s*([+-]\s*\d+)\)\^",
            "m": r"\)\^\{(\d+)\}\(",
            "sb": r"\)\^\{\d+\}\(x\s*([+-]\s*\d+)\)",
        },
        "compute": lambda p: (
            lambda x, av, bv, mv: (
                sp.Rational(1, mv)
                + sp.limit(
                    sp.Rational(1, mv) * sp.diff((x - av)**mv * (x - bv), x) / ((x - av)**mv * (x - bv))
                    - 1 / (x - av),
                    x, av,
                )
            )
        )(sp.Symbol("x"), -p["sa"], -p["sb"], p["m"]),
    },
    "cont_removable_rational": {
        "params": {
            "r": r"x\s*-\s*(\d+)\},",
            "L": r"\\\\\s*(-?\d+),\s*&\s*x\s*=",
        },
        "check_stem": lambda s, p: (
            f"\\dfrac{{x^{{2}} - (A + {int(p['r'])})x + {int(p['r'])}A}}{{x - {int(p['r'])}}}, "
            f"& x \\neq {int(p['r'])} \\\\ {int(p['L'])}, & x = {int(p['r'])} \\end{{cases}}$ "
            f"is continuous at $x = {int(p['r'])}$."
        ) in s,
        "compute": lambda p: p["r"] - p["L"],
    },
    "cont_trig_one_minus_cos": {
        "defaults": {"b": 1},
        "params": {
            "p": r"\\cos\\!\\left\((\d+)\(x\s*-\s*\\pi\)",
            "b": r"\}\{(\d*)\(x\s*-\s*\\pi\)\^\{2\}\}",
        },
        "compute": lambda p: (
            lambda x: sp.limit(
                (1 - sp.cos(p["p"] * (x - sp.pi))) / (p["b"] * (x - sp.pi)**2),
                x, sp.pi,
            )
        )(sp.Symbol("x", real=True)),
    },
    "cont_piecewise_two_join": {
        "params": {
            "p": r"\\begin\{cases\}\s*(-?\d+),\s*&\s*x\s*\\le",
            "x1": r"x\s*\\le\s*(-?\d+)\s*\\\\",
            "x2": r"<\s*x\s*<\s*(-?\d+)\s*\\\\",
            "q": r"\\\\\s*(-?\d+),\s*&\s*x\s*\\ge",
        },
        "compute": lambda p: (
            lambda a_s, b_s: (
                lambda sol: sp.simplify(sol[a_s] + sol[b_s])
            )(sp.solve([a_s * p["x1"] + b_s - p["p"], a_s * p["x2"] + b_s - p["q"]], [a_s, b_s]))
        )(*sp.symbols("a_s b_s")),
    },
    "cont_jump_magnitude": {
        "params": {
            "x0": r"at \$x\s*=\s*(-?\d+)\$",
            "la": r"\\begin\{cases\}\s*(-?\d+)x",
            "lb": r"\\begin\{cases\}\s*-?\d+x\s*([+-]\s*\d+),",
            "ra": r"\\\\\s*(-?\d+)x",
            "rb": r"\\\\\s*-?\d+x\s*([+-]\s*\d+),",
        },
        "compute": lambda p: sp.Abs(
            (p["ra"] * p["x0"] + p["rb"]) - (p["la"] * p["x0"] + p["lb"])
        ),
    },
    "diff_piecewise_smooth": {
        "params": {
            "x0": r"x\s*\\le\s*(\d+)\s*\\\\",
            "c": r"\\\\\s*(-?\d+)x",
            "d": r"\\\\\s*-?\d+x\s*([+-]\s*\d+),",
        },
        "compute": lambda p: (
            lambda a_s, b_s: (
                lambda sol: sp.simplify(sol[a_s] + sol[b_s])
            )(
                sp.solve(
                    [
                        a_s * p["x0"]**2 + b_s * p["x0"] - (p["c"] * p["x0"] + p["d"]),
                        2 * a_s * p["x0"] + b_s - p["c"],
                    ],
                    [a_s, b_s],
                )
            )
        )(*sp.symbols("a_s b_s")),
    },
    "diff_abs_trig_exp_zero": {
        "params": {
            "ca": r"f\(x\)\s*=\s*(-?\d+)\|\\sin",
            "p": r"\\sin\((\d+)x\)",
            "q": r"e\^\{\|(\d+)x\|\}",
        },
        "compute": lambda p: sp.Rational(-p["ca"] * p["p"], p["q"]),
    },
    "diff_mod_sum_slope": {
        "defaults": {"c1": 1, "c2": 1, "c3": 1, "s1": 0, "s2": 0, "s3": 0},
        "params": {
            "c1": r"f\(x\)\s*=\s*(\d*)\|x",
            "s1": r"f\(x\)\s*=\s*\d*\|x(\s*[+-]\s*\d+)?\|",
            "c2": r"f\(x\)\s*=\s*\d*\|x(?:\s*[+-]\s*\d+)?\|\s*\+\s*(\d*)\|x",
            "s2": r"f\(x\)\s*=\s*\d*\|x(?:\s*[+-]\s*\d+)?\|\s*\+\s*\d*\|x(\s*[+-]\s*\d+)?\|",
            "c3": r"\+\s*(\d*)\|x(?:\s*[+-]\s*\d+)?\|\$,",
            "s3": r"\+\s*\d*\|x(\s*[+-]\s*\d+)?\|\$,",
            "x0": r"f'\((-?\d+)\)",
        },
        "compute": lambda p: _m06_mod_sum(
            p["c1"], p["s1"], p["c2"], p["s2"], p["c3"], p["s3"], p["x0"]
        ),
    },
    "diff_oscillatory_xp_sin": {
        "defaults": {"k": 1},
        "params": {
            "m": r"\|x\|\^\{p/(\d+)\}",
            "k": r"\\dfrac\{1\}\{x(?:\^\{(\d+)\})?\}",
        },
        "compute": lambda p: p["m"] * (p["k"] + 1) + 1,
    },
    "diff_difference_quotient": {
        "defaults": {"p": 1, "q": 1, "r": 1},
        "params": {
            "m": r"f'\(a\)\s*=\s*(-?\d+)\$",
            "p": r"f\(a\s*\+\s*(\d*)h\)",
            "q": r"f\(a\s*-\s*(\d*)h\)",
            "r": r"\}\{(\d*)h\}",
        },
        "compute": lambda p: sp.Rational(p["m"] * (p["p"] + p["q"]), p["r"]),
    },
    "diff_func_eq_first_prin": {
        "params": {
            "k": r"f\(y\)\s*([+-]\s*\d+)xy",
            "c": r"\\dfrac\{f\(h\)\}\{h\}\s*=\s*(-?\d+)\$",
            "x0": r"value of \$f\((\d+)\)\$",
        },
        "compute": lambda p: p["c"] * p["x0"] + sp.Rational(p["k"] * p["x0"]**2, 2),
    },
    "diff_quotient_rule_val": {
        "params": {
            "ca": r"\\dfrac\{(-?\d+)x",
            "cb": r"\\dfrac\{-?\d+x\s*([+-]\s*\d+)\}",
            "cc": r"\}\{(-?\d+)x",
            "cd": r"\}\{-?\d+x\s*([+-]\s*\d+)\}",
            "x0": r"f'\((-?\d+)\)",
        },
        "compute": lambda p: (
            lambda x: sp.diff((p["ca"] * x + p["cb"]) / (p["cc"] * x + p["cd"]), x).subs(x, p["x0"])
        )(sp.Symbol("x")),
    },
    "diff_exp_trig_second": {
        "params": {
            "ca": r"e\^\{(-?\d+)x\}",
            "p": r"\\left\((-?\d+)\\cos",
            "b": r"\\cos\((\d+)x\)",
            "q": r"\\cos\(\d+x\)\s*([+-]\s*\d+)\\sin",
        },
        "check_stem": lambda s, p: f"\\sin({int(p['b'])}x)\\right)" in s,
        "compute": lambda p: (
            lambda x: sp.diff(
                sp.exp(p["ca"] * x) * (p["p"] * sp.cos(p["b"] * x) + p["q"] * sp.sin(p["b"] * x)),
                x, 2,
            ).subs(x, 0)
        )(sp.Symbol("x")),
    },
    "diff_implicit_curve_slope": {
        "defaults": {"ca": 1, "cc": 1},
        "params": {
            "ca": r"curve \$(\d*)x\^\{2\}",
            "cb": r"x\^\{2\}\s*([+-]\s*\d+)xy",
            "cc": r"xy\s*\+\s*(\d*)y\^\{2\}",
            "x0": r"point \$\((-?\d+),",
            "y0": r"point \$\(-?\d+,\s*(-?\d+)\)\$",
        },
        "check_stem": lambda s, p: bool(
            (m := re.search(r"y\^\{2\}\s*=\s*(-?\d+)\$", s))
            and sp.Integer(m.group(1))
            == p["ca"] * p["x0"]**2 + p["cb"] * p["x0"] * p["y0"] + p["cc"] * p["y0"]**2
        ),
        "compute": lambda p: _m06_implicit_slope(
            p["ca"], p["cb"], p["cc"],
            p["ca"] * p["x0"]**2 + p["cb"] * p["x0"] * p["y0"] + p["cc"] * p["y0"]**2,
            p["x0"], p["y0"],
        ),
    },
    "diff_implicit_mod_slope": {
        "defaults": {"p": 1, "q": 1},
        "params": {
            "p": r"relation \$(\d*)x\s*\+",
            "q": r"\+\s*(\d*)\|y\|",
            "r": r"=\s*(\d+)y\$",
        },
        "compute": lambda p: sp.Rational(p["p"], p["r"] - p["q"]) - sp.Rational(p["p"], p["r"] + p["q"]),
    },
    "diff_parametric_first": {
        "defaults": {"ca": 1, "cc": 1},
        "params": {
            "ca": r"\$x\s*=\s*(\d*)t\^\{2\}",
            "cb": r"t\^\{2\}\s*([+-]\s*\d+)t\$",
            "cc": r"\$y\s*=\s*(\d*)t\^\{3\}",
            "cd": r"t\^\{3\}\s*([+-]\s*\d+)t\$",
            "t0": r"at \$t\s*=\s*(-?\d+)\$",
        },
        "compute": lambda p: (
            lambda t: (
                sp.diff(p["cc"] * t**3 + p["cd"] * t, t)
                / sp.diff(p["ca"] * t**2 + p["cb"] * t, t)
            ).subs(t, p["t0"])
        )(sp.Symbol("t")),
    },
    "diff_parametric_second": {
        "defaults": {"ca": 1, "cb": 1},
        "params": {
            "ca": r"\$x\s*=\s*(\d*)t\^\{2\}\$",
            "cb": r"\$y\s*=\s*(\d*)t\^\{3\}",
            "cc": r"t\^\{3\}\s*([+-]\s*\d+)t\$",
            "t0": r"at \$t\s*=\s*(-?\d+)\$",
        },
        "compute": lambda p: (
            lambda t: (
                sp.diff(
                    sp.diff(p["cb"] * t**3 + p["cc"] * t, t) / sp.diff(p["ca"] * t**2, t),
                    t,
                ) / sp.diff(p["ca"] * t**2, t)
            ).subs(t, p["t0"])
        )(sp.Symbol("t")),
    },
    "diff_logarithmic_power": {
        "defaults": {"ca": 1, "cb": 1},
        "params": {
            "k": r"\\dfrac\{x\}\{(\d+)\}",
            "ca": r"\)\^\{(\d*)x\^\{2\}",
            "cb": r"x\^\{2\}\s*([+-]\s*\d*)x\}",
        },
        "compute": lambda p: (
            lambda x: sp.diff(
                (x / p["k"])**(p["ca"] * x**2 + p["cb"] * x), x
            ).subs(x, p["k"])
        )(sp.Symbol("x", positive=True)),
    },
    "diff_log_trig_ratio": {
        "defaults": {"b": 1},
        "params": {
            "p": r"\\dfrac\{(\d+)\s*\+",
            "b": r"\+\s*(\d*)\\tan\\theta",
        },
        "check_stem": lambda s, p: (
            (lambda bt: f"\\dfrac{{{int(p['p'])} + {bt}}}{{{int(p['p'])} - {bt}}}" in s)(
                "\\tan\\theta" if p["b"] == 1 else f"{int(p['b'])}\\tan\\theta"
            )
            and r"\phi'\!\left(\dfrac{\pi}{4}\right)" in s
        ),
        "compute": lambda p: (
            lambda th: sp.diff(
                sp.log((p["p"] + p["b"] * sp.tan(th)) / (p["p"] - p["b"] * sp.tan(th))),
                th,
            ).subs(th, sp.pi / 4)
        )(sp.Symbol("th", real=True)),
    },
    "diff_arctan_telescope": {
        "params": {
            "n_m1": r"\\sum_\{k=0\}\^\{(\d+)\}",
            "x0": r"x=(\d+)\}\$",
        },
        "compute": lambda p: (
            lambda x: sp.diff(
                sum(sp.atan(sp.Integer(1) / (1 + (x + k) * (x + k + 1))) for k in range(int(p["n_m1"]) + 1)),
                x,
            ).subs(x, p["x0"])
        )(sp.Symbol("x", positive=True)),
    },
    "diff_harmonic_linear_h": {
        "params": {
            "W": r"f''\(x\)\s*=\s*-(\d+)f\(x\)",
            "p": r"f\(0\)\s*=\s*(\d+)",
            "q": r"f'\(0\)\s*=\s*(\d+)",
            "x1": r"If \$h\((\d+)\)\s*=",
            "y1": r"If \$h\(\d+\)\s*=\s*(-?\d+)\$",
            "x2": r"then \$h\((\d+)\)\$",
        },
        "compute": lambda p: p["y1"] + (p["W"] * p["p"]**2 + p["q"]**2) * (p["x2"] - p["x1"]),
    },
    "diff_inv_trig_rational": {
        "defaults": {"p": 1},
        "params": {
            "p": r"For \$\|(\d*)x\|\s*<\s*1\$",
            "m": r"x\s*=\s*\\dfrac\{1\}\{(\d+)\}",
        },
        "check_stem": lambda s, p: (
            p["p"] < p["m"]
            and (
                lambda a, a2x2: f"\\dfrac{{{2 * a}x}}{{1 - {a2x2}}}" in s
            )(int(p["p"]), "x^{2}" if p["p"] == 1 else f"{int(p['p'])**2}x^{{2}}")
        ),
        "compute": lambda p: (
            lambda x: sp.diff(
                sp.atan(2 * p["p"] * x / (1 - p["p"]**2 * x**2)), x
            ).subs(x, sp.Rational(1, p["m"]))
        )(sp.Symbol("x", real=True)),
    },
    "diff_leibniz_nth_zero": {
        "defaults": {"p": 1, "q": 1},
        "params": {
            "p": r"f\(x\)\s*=\s*\((-?\d*)x\^\{2\}",
            "q": r"x\^\{2\}\s*([+-]\s*\d*)x\)",
            "ca": r"e\^\{(-?\d+)x\}",
            "n": r"f\^\{\((\d+)\)\}\(0\)",
        },
        "compute": lambda p: (
            lambda x: sp.diff(
                (p["p"] * x**2 + p["q"] * x) * sp.exp(p["ca"] * x),
                x, int(p["n"]),
            ).subs(x, 0)
        )(sp.Symbol("x")),
    },
    "diff_nth_trig_zero": {
        "defaults": {"ca": 1, "cb": 1},
        "params": {
            "p": r"y\s*=\s*(-?\d+)\\sin\(",
            "ca": r"y\s*=\s*-?\d+\\sin\((\d*)x\)",
            "q": r"\\sin\(\d*x\)\s*([+-]\s*\d+)\\sin\(",
            "cb": r"\\sin\(\d*x\)\s*[+-]\s*\d+\\sin\((\d*)x\)",
            "n": r"d\^\{(\d+)\}y",
        },
        "compute": lambda p: (
            lambda x: sp.diff(
                p["p"] * sp.sin(p["ca"] * x) + p["q"] * sp.sin(p["cb"] * x),
                x, int(p["n"]),
            ).subs(x, 0)
        )(sp.Symbol("x")),
    },
    "mvt_rolle_power": {
        "defaults": {"m": 1, "n": 1},
        "params": {
            "lo": r"on \$\[(-?\d+),",
            "hi": r"on \$\[-?\d+,\s*(-?\d+)\]\$",
            "m": r"f\(x\)\s*=\s*\(x\s*[+-]\s*\d+\)(?:\^\{(\d+)\})?\(",
            "n": r"f\(x\)\s*=\s*\(x\s*[+-]\s*\d+\)(?:\^\{\d+\})?\(x\s*[+-]\s*\d+\)(?:\^\{(\d+)\})?\$",
        },
        "check_stem": lambda s, p: (
            (lambda sx, lo, hi, m, n: (
                f"f(x) = ({sx(lo)}){'' if m == 1 else f'^{{{m}}}'}"
                f"({sx(hi)}){'' if n == 1 else f'^{{{n}}}'}$ on $[{lo}, {hi}]$" in s
                and f"c \\in ({lo}, {hi})$" in s
            ))(
                lambda r: f"x - {r}" if r > 0 else (f"x + {-r}" if r < 0 else "x"),
                int(p["lo"]), int(p["hi"]), int(p["m"]), int(p["n"]),
            )
        ),
        "compute": lambda p: (
            lambda x: _m06_unique_root_in(
                sp.diff((x - p["lo"])**p["m"] * (x - p["hi"])**p["n"], x),
                x, p["lo"], p["hi"],
            )
        )(sp.Symbol("x", real=True)),
    },
    "mvt_rolle_poly_exp": {
        "params": {
            "a0": r"x\(x\s*\+\s*(\d+)\)",
            "p": r"e\^\{-\\frac\{(\d+)\}",
            "q": r"e\^\{-\\frac\{\d+\}\{(\d+)\}x\}",
        },
        "compute": lambda p: (
            lambda x: _m06_unique_root_in(
                sp.diff(x * (x + p["a0"]) * sp.exp(-sp.Rational(p["p"], p["q"]) * x), x),
                x, -p["a0"], 0,
            )
        )(sp.Symbol("x", real=True)),
    },
    "mvt_lagrange_cubic": {
        "defaults": {"p": 1, "q": 1},
        "params": {
            "p": r"f\(x\)\s*=\s*(\d*)x\^\{3\}",
            "q": r"x\^\{3\}\s*([+-]\s*\d*)x\^\{2\}\$",
            "lo": r"on \$\[(-?\d+),",
            "hi": r"on \$\[-?\d+,\s*(-?\d+)\]\$",
        },
        "compute": lambda p: (
            lambda x: (
                lambda f: _m06_unique_root_in(
                    sp.diff(f, x) - (f.subs(x, p["hi"]) - f.subs(x, p["lo"])) / (p["hi"] - p["lo"]),
                    x, p["lo"], p["hi"],
                )
            )(p["p"] * x**3 + p["q"] * x**2)
        )(sp.Symbol("x", real=True)),
    },
    "mvt_lagrange_sqrt": {
        "defaults": {"p": 1},
        "params": {
            "p": r"\\sqrt\{(\d*)x",
            "q": r"\\sqrt\{\d*x\s*([+-]\s*\d+)\}",
            "lo": r"on \$\[(-?\d+),",
            "hi": r"on \$\[-?\d+,\s*(-?\d+)\]\$",
        },
        "compute": lambda p: (
            lambda x: (
                lambda f: _m06_unique_root_in(
                    sp.diff(f, x) - (f.subs(x, p["hi"]) - f.subs(x, p["lo"])) / (p["hi"] - p["lo"]),
                    x, p["lo"], p["hi"],
                )
            )(sp.sqrt(p["p"] * x + p["q"]))
        )(sp.Symbol("x", real=True)),
    },
    "mvt_ineq_sqrt_bound": {
        "params": {
            "x0": r"f\((\d+)\)\s*=\s*\d+",
            "y0": r"f\(\d+\)\s*=\s*(\d+)\$",
            "k": r"\\ge\s*(\d+)\\sqrt\{f\(x\)\}",
            "x1": r"value of \$f\((\d+)\)\$",
        },
        "check_stem": lambda s, p: (
            p["y0"] > 0
            and p["x1"] > p["x0"]
            and f"$f:[{int(p['x0'])},\\infty)\\to(0,\\infty)$" in s
            and f"for all $x \\ge {int(p['x0'])}$." in s
        ),
        "compute": lambda p: (sp.sqrt(p["y0"]) + sp.Rational(p["k"], 2) * (p["x1"] - p["x0"]))**2,
    },
    # M07
    "max_value": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)"},
        "compute": lambda p: p["b"] ** 2 / (4 * p["a"]),
    },
    "rate_of_change": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "x0": r"\$x_0=(\d+)"},
        "compute": lambda p: 2 * p["a"] * p["x0"] + p["b"],
    },
    "minimizer_x": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)"},
        "compute": lambda p: -sp.Rational(p["b"], 2 * p["a"]),
    },
    "normal_slope": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "x0": r"\$x_0=(\d+)"},
        "compute": lambda p: -1 / (2 * p["a"] * p["x0"] + p["b"]),
    },
    # Phase 20 M07 — JELET-focused Application of Derivative (36 new types)
    "tangent_slope_parametric": {
        "params": {
            "a": r"x = (\d+)t\^\{2\}",
            "b": r"x = \d+t\^\{2\} \+ (\d+)t\$,",
            "d": r"\$y = (\d+)t\^\{2\}",
            "e": r"\$y = \d+t\^\{2\} \+ (\d+)t\$",
            "t0": r"at \$t = (\d+)\$",
        },
        "compute": lambda p: sp.Rational(2 * p["d"] * p["t0"] + p["e"], 2 * p["a"] * p["t0"] + p["b"]),
    },
    "tangent_slope_trig_param": {
        "params": {
            "a": r"x = (\d+)\\cos t",
            "b": r"y = (\d+)\\sin t",
        },
        "compute": lambda p: sp.Rational(-p["b"], p["a"]),
    },
    "shadow_related_rate": {
        "params": {
            "h": r"height \$(\d+)\$ m walks",
            "H": r"lamp post of height \$(\d+)\$ m",
            "v": r"speed of \$(\d+)\$ km/h",
        },
        "compute": lambda p: sp.Rational(p["h"] * p["v"], p["H"] - p["h"]),
    },
    "cone_wetted_rate": {
        "params": {
            "D": r"reservoir, \$(\d+)\$ cm deep",
            "R": r"\$(\d+)\$ cm in radius",
            "Q": r"rate of \$(\d+)\$ cc/min",
            "d": r"water is \$(\d+)\$ cm deep",
        },
        "check_stem": lambda s, p: p["D"] == 2 * p["R"] and p["d"] < p["D"],
        "compute": lambda p: 2 * p["Q"] * sp.sqrt(p["D"]**2 + p["R"]**2) / (p["R"] * p["d"]),
    },
    "cylinder_min_surface": {
        "params": {"k": r"volume \$V = (\d+)\\pi\$"},
        "compute": lambda p: (p["k"] / 2) ** sp.Rational(1, 3),
    },
    "cone_cylinder_volume_ratio": {
        "params": {
            "R": r"base radius \$(\d+)\$",
            "H": r"height \$(\d+)\$",
        },
        "compute": lambda p: sp.Rational(4, 27) * sp.pi * p["R"]**2 * p["H"],
    },
    "max_product_linear_constraint": {
        "params": {
            "a": r"condition \$(\d+)x \+ ",
            "b": r"condition \$\d+x \+ (\d+)y = ",
            "c": r"condition \$\d+x \+ \d+y = (\d+)\$",
        },
        "compute": lambda p: sp.Rational(p["c"]**2, 4 * p["a"] * p["b"]),
    },
    "min_max_quadratic_relation": {
        "params": {
            "B": r"f\(x\) = x\^\{2\} \+ (\d+)x",
            "C": r"g\(x\) = -x\^\{2\} - (\d+)x",
        },
        "compute": lambda p: sp.Rational(p["C"]**2, 4) - sp.Rational(p["B"]**2, 2),
    },
    "normal_hyperbola_chord": {
        "params": {"t1": r"t_1 = (\d+)"},
        "compute": lambda p: sp.Rational(-1, p["t1"]**3),
    },
    "increasing_interval_log_quad": {
        "params": {
            "a": r"\$f\(x\) = (\d+)\\log_e",
            "h": r"\\log_e\(x - (\d+)\)",
        },
        "compute": lambda p: p["h"] + sp.sqrt(sp.Rational(p["a"], 2)),
    },
    "cubic_derivative_min": {
        "params": {
            "p": r"f\(x\) = x\^\{3\} \+ (\d+)x\^\{2\}",
            "q": r"f\(x\) = x\^\{3\} \+ \d+x\^\{2\} \+ (\d+)x",
        },
        "check_stem": lambda s, p: p["p"]**2 < 3 * p["q"],
        "compute": lambda p: sp.Rational(3 * p["q"] - p["p"]**2, 3),
    },
    "monotonicity_inverse_trig_log": {
        "params": {
            "a": r"\$y = (\d+)x \+ \\cot",
            "m": r"at \$x = \\sqrt\{(\d+)\}\$",
        },
        "compute": lambda p: p["a"] - sp.Rational(1, 1 + p["m"]) - 1 / sp.sqrt(1 + p["m"]),
    },
    "piecewise_max_value": {
        "params": {
            "a": r"\{cases\} (\d+)x\^\{2\}",
            "b": r"\{cases\} \d+x\^\{2\} \+ (\d+)x",
            "c": r"\{cases\} \d+x\^\{2\} \+ \d+x \+ (\d+),",
        },
        "check_stem": lambda s, p: p["a"] > 0 and p["b"] > 2 * p["a"],
        "compute": lambda p: 4 * p["a"] + 2 * p["b"] + p["c"],
    },
    "rectangle_triangle_max_area": {
        "params": {
            "p": r"legs \$(\d+)\$ and",
            "q": r"legs \$\d+\$ and \$(\d+)\$",
        },
        "compute": lambda p: sp.Rational(p["p"] * p["q"], 4),
    },
    "interp_error_bound": {
        "params": {"n": r"h = \\dfrac\{1\}\{(\d+)\}"},
        "compute": lambda p: sp.Rational(1, 8 * p["n"]**2),
    },
    "normal_hyperbola_slope": {
        "params": {
            "k": r"curve \$xy = (\d+)\$",
            "x0": r"point \$\((\d+), \\dfrac",
        },
        "compute": lambda p: sp.Rational(p["x0"]**2, p["k"]),
    },
    "parabola_min_value": {
        "params": {
            "a": r"\$f\(x\) = (\d+)x\^\{2\}",
            "b": r"\$f\(x\) = \d+x\^\{2\} - (\d+)x",
            "c": r"\$f\(x\) = \d+x\^\{2\} - \d+x \+ (\d+)\$",
        },
        "compute": lambda p: p["c"] - sp.Rational(p["b"]**2, 4 * p["a"]),
    },
    "ladder_sliding_rate": {
        "params": {
            "x": r"foot is \$(\d+)\$ m from",
            "y": r"top is \$(\d+)\$ m above",
            "v": r"at \$(\d+)\$ m/s",
        },
        "compute": lambda p: sp.Rational(-p["x"] * p["v"], p["y"]),
    },
    "sphere_volume_rate": {
        "params": {
            "r": r"radius \$(\d+)\$ cm",
            "k": r"with \$k = (\d+)\$",
        },
        "compute": lambda p: sp.Rational(p["k"], p["r"]**2),
    },
    "approx_delta_y": {
        "params": {
            "a": r"\$f\(x\) = (\d+)x\^\{2\}",
            "b": r"\$f\(x\) = \d+x\^\{2\} \+ (\d+)x\$",
            "x0": r"increases from \$(\d+)\$ by",
            "n": r"\\Delta x = \\dfrac\{1\}\{(\d+)\}",
        },
        "compute": lambda p: sp.Rational(2 * p["a"] * p["x0"] + p["b"], p["n"]),
    },
    "tangent_intercept_x": {
        "params": {
            "a": r"\$y = (\d+)x\^\{2\}",
            "b": r"\$y = \d+x\^\{2\} \+ (\d+)x\$",
            "x0": r"at \$x = (\d+)\$ meets",
        },
        "compute": lambda p: sp.Rational(p["x0"] * (p["a"] * p["x0"] + p["b"]), 2 * p["a"] * p["x0"] + p["b"]),
    },
    "normal_intercept_x": {
        "params": {
            "a": r"\$y = (\d+)x\^\{2\}",
            "b": r"\$y = \d+x\^\{2\} \+ (\d+)x\$",
            "x0": r"at \$x = (\d+)\$",
        },
        "compute": lambda p: p["x0"] + (p["a"] * p["x0"]**2 + p["b"] * p["x0"]) * (2 * p["a"] * p["x0"] + p["b"]),
    },
    "tangent_parallel_line": {
        "params": {
            "a": r"\$y = (\d+)x\^\{2\}",
            "b": r"\$y = \d+x\^\{2\} \+ (\d+)x\$",
            "m": r"slope \$(\d+)\$",
        },
        "compute": lambda p: sp.Rational(p["m"] - p["b"], 2 * p["a"]),
    },
    "subtangent_length": {
        "params": {
            "a": r"\$y = (\d+)x\^\{2\}",
            "b": r"\$y = \d+x\^\{2\} \+ (\d+)x\$",
            "x0": r"at \$x = (\d+)\$ is",
        },
        "compute": lambda p: sp.Rational(p["a"] * p["x0"]**2 + p["b"] * p["x0"], 2 * p["a"] * p["x0"] + p["b"]),
    },
    "subnormal_length": {
        "params": {
            "a": r"\$y = (\d+)x\^\{2\}",
            "b": r"\$y = \d+x\^\{2\} \+ (\d+)x\$",
            "x0": r"at \$x = (\d+)\$ is",
        },
        "compute": lambda p: (p["a"] * p["x0"]**2 + p["b"] * p["x0"]) * (2 * p["a"] * p["x0"] + p["b"]),
    },
    "increasing_interval_cubic": {
        "params": {
            "p": r"f\(x\) = x\^\{3\} \+ (\d+)x\^\{2\}",
            "q": r"f\(x\) = x\^\{3\} \+ \d+x\^\{2\} \+ (\d+)x",
        },
        "check_stem": lambda s, p: p["p"]**2 > 3 * p["q"],
        "compute": lambda p: (-p["p"] - sp.sqrt(p["p"]**2 - 3 * p["q"])) / 3,
    },
    "local_max_min_values_cubic": {
        "params": {
            "p": r"f\(x\) = x\^\{3\} \+ (\d+)x\^\{2\}",
            "q": r"f\(x\) = x\^\{3\} \+ \d+x\^\{2\} \+ (\d+)x",
            "r": r"f\(x\) = x\^\{3\} \+ \d+x\^\{2\} \+ \d+x \+ (\d+)\$",
        },
        "check_stem": lambda s, p: p["p"]**2 > 3 * p["q"],
        "compute": lambda p: (lambda x1: x1**3 + p["p"] * x1**2 + p["q"] * x1 + p["r"])((-p["p"] - sp.sqrt(p["p"]**2 - 3 * p["q"])) / 3),
    },
    "global_max_endpoint": {
        "params": {
            "a": r"\$f\(x\) = (-?\d+)x\^\{2\}",
            "b": r"\$f\(x\) = -?\d+x\^\{2\} \+ (\d+)x",
            "c": r"\$f\(x\) = -?\d+x\^\{2\} \+ \d+x \+ (\d+)\$",
            "l": r"interval \$\[(\d+),",
        },
        "check_stem": lambda s, p: p["a"] < 0 and sp.Rational(-p["b"], 2 * p["a"]) < p["l"],
        "compute": lambda p: p["a"] * p["l"]**2 + p["b"] * p["l"] + p["c"],
    },
    "inflection_point_x": {
        "params": {"p": r"f\(x\) = x\^\{3\} \+ (\d+)x\^\{2\}"},
        "compute": lambda p: sp.Rational(-p["p"], 3),
    },
    "open_box_max_volume": {
        "params": {"W": r"side \$(\d+)\$ to form"},
        "compute": lambda p: sp.Rational(2 * p["W"]**3, 27),
    },
    "fence_max_area": {
        "params": {"F": r"length \$(\d+)\$ m is used"},
        "compute": lambda p: sp.Rational(p["F"]**2, 8),
    },
    "min_distance_point_curve": {
        "params": {
            "n": r"point \$\(0, \\dfrac\{(\d+)\}",
            "d": r"point \$\(0, \\dfrac\{\d+\}\{(\d+)\}\)\$",
        },
        "compute": lambda p: sp.sqrt(sp.Rational(p["n"], p["d"]) - sp.Rational(1, 4)),
    },
    "open_cylinder_min_surface": {
        "params": {"n": r"with \$n = (\d+)\$"},
        "compute": lambda p: 3 * sp.pi * p["n"]**2,
    },
    "normal_line_y_intercept": {
        "params": {
            "a": r"\$y = (\d+)x\^\{2\}",
            "b": r"\$y = \d+x\^\{2\} \+ (\d+)x\$",
            "x0": r"at \$x = (\d+)\$ meets",
        },
        "compute": lambda p: p["a"] * p["x0"]**2 + p["b"] * p["x0"] + sp.Rational(p["x0"], 2 * p["a"] * p["x0"] + p["b"]),
    },
    "tangent_line_y_intercept": {
        "params": {
            "a": r"\$y = (\d+)x\^\{2\}",
            "x0": r"at \$x = (\d+)\$ meets",
        },
        "compute": lambda p: -p["a"] * p["x0"]**2,
    },
    "cubic_extrema_count": {
        "params": {
            "p": r"f\(x\) = x\^\{3\} \+ (\d+)x\^\{2\}",
            "q": r"f\(x\) = x\^\{3\} \+ \d+x\^\{2\} \+ (\d+)x",
        },
        "compute": lambda p: sp.Integer(0) if p["p"]**2 < 3 * p["q"] else sp.Integer(2),
    },
    # M09
    "integral_linear": {
        "params": {"a": r"\$a=(\d+)", "x0": r"\$x_0=(\d+)"},
        "compute": lambda p: p["a"] * p["x0"] ** 2 / 2,
    },
    "integral_constant": {
        "params": {"a": r"\$a=(\d+)", "x0": r"\$x_0=(\d+)"},
        "compute": lambda p: p["a"] * p["x0"],
    },
    "integral_quadratic": {
        "params": {"a": r"\$a=(\d+)", "x0": r"\$x_0=(\d+)"},
        "compute": lambda p: p["a"] * p["x0"] ** 3 / 3,
    },
    "integral_between": {
        "params": {"a": r"\$a=(\d+)", "x1": r"\$x_1=(\d+)", "x2": r"\$x_2=(\d+)"},
        "compute": lambda p: p["a"] / 2 * (p["x2"] ** 2 - p["x1"] ** 2),
    },
    # Phase 20 M09 — 35 new exact-four templates: independent stem re-derivation.
    # Every `compute` rebuilds the answer from the numbers printed in the stem and
    # never imports units/M09.py, so a generator formula slip cannot pass the gate.
    #   optional : coefficients that disappear from the stem when they equal 1
    #   raw      : the captured text is a LaTeX expression, parsed by _tex_to_sympy
    #   counts   : 0/1 flags tested with re.search
    "even_odd_mixed": {
        "params": {"A": r"\\int_\{-(\d+)\}\^",
                   "m": r"x\^\{(\d+)\}\\cos x",
                   "b": r"cos x \+ (\d+)x\^\{2\}",
                   "c": r"x\^\{2\} \+ (\d+)\\right\)dx"},
        "check_stem": lambda s, p: p["m"] % 2 == 1,
        "compute": lambda p: (sp.Rational(2 * p["b"] * p["A"] ** 3, 3)
                              + 2 * p["c"] * p["A"]),
    },
    "even_modulus_value": {
        "params": {"A": r"\\int_\{-(\d+)\}\^",
                   "m": r"\|x\|\^\{(\d+)\}",
                   "b": r"\|x\|\^\{\d+\} \+ (\d+)x\^\{2\}",
                   "c": r"x\^\{2\} \+ (\d+)\\right\)"},
        "compute": lambda p: (_int_abs_power(p["A"], p["m"])
                              + sp.Rational(2 * p["b"] * p["A"] ** 3, 3)
                              + 2 * p["c"] * p["A"]),
    },
    "king_ratio": {
        "params": {"lo_n": r"\\int_\{\\frac\{(?:\\pi|(\d+) \\cdot \\pi)\}",
                   "lo_d": r"\\int_\{\\frac\{(?:\\pi|\d+ \\cdot \\pi)\}\{(\d+)\}",
                   "hi_n": r"\}\^\{\\frac\{(?:\\pi|(\d+) \\cdot \\pi)\}",
                   "hi_d": r"\}\^\{\\frac\{(?:\\pi|\d+ \\cdot \\pi)\}\{(\d+)\}",
                   "k": r"(?:\\(?:sin|cos)\^\{(\d+)\} x)?"},
        "optional": {"lo_n": 1, "hi_n": 1, "k": 1},
        "check_stem": lambda s, p: ("\\sin" in s and "\\cos" in s
                                    and sp.Rational(p["hi_n"], p["hi_d"])
                                    > sp.Rational(p["lo_n"], p["lo_d"])),
        "compute": lambda p: sp.simplify(
            (sp.Rational(p["hi_n"], p["hi_d"]) - sp.Rational(p["lo_n"], p["lo_d"]))
            / 2 * sp.pi),
    },
    "modulus_piecewise": {
        "params": {"hi": r"\\int_\{0\}\^\{(\d+)\}",
                   "p": r"\|x\^\{2\} - (\d+)x\|",
                   "q": r"\+ \|x - (\d+)\|"},
        "check_stem": lambda s, p: 0 < p["q"] < p["hi"] and 0 < p["p"] < p["hi"],
        "compute": lambda p: _int_modulus_sum(p["p"], p["q"], p["hi"]),
    },
    "step_floor_integral": {
        "params": {"n": r"\\int_\{0\}\^\{(\d+)\}"},
        "counts": {"sq": r"x\^\{2\}"},
        "check_stem": lambda s, p: "\\lfloor" in s,
        "compute": lambda p: _int_floor(p["n"], bool(p["sq"])),
    },
    "log_substitution_cosine": {
        "params": {"A": r"\\dfrac\{(?:(\d+))?\\cos\(\\pi\\log x\)\}",
                   "k_tex": r"\$k=e\^\{(.+?)\}\$"},
        "optional": {"A": 1},
        "raw": ("k_tex",),
        "compute": lambda p: _int_log_cosine(p["A"], p["k"]),
    },
    "wallis_power": {
        "params": {"c": r"\\pi/2\}(?:(\d+))?\\sin",
                   "n": r"\\sin\^\{(\d+)\}x\\,dx"},
        "optional": {"c": 1},
        "compute": lambda p: p["c"] * _int_wallis(p["n"]),
    },
    "reciprocal_arctan": {
        "params": {"a": r"\\int_\{\\frac\{1\}\{(\d+)\}\}"},
        "compute": lambda p: sp.pi / 2 * sp.log(p["a"]),
    },
    "leibniz_variable_limit": {
        "params": {"p": r"\\int_\{0\}\^\{x\^\{(\d+)\}\}",
                   "a": r"t\^\{2\}\+(\d+)\}",
                   "x0": r"F'\((\d+)\)"},
        "compute": lambda p: sp.Rational(p["p"] * p["x0"] ** (p["p"] - 1),
                                         p["x0"] ** (2 * p["p"]) + p["a"]),
    },
    "riemann_sum_limit": {
        "params": {"c": r"\\dfrac\{(?:(\d+))?\}\{n\}",
                   "p": r"\{n\}\\right\)\^\{(\d+)\}"},
        "optional": {"c": 1},
        "compute": lambda p: sp.Rational(p["c"], p["p"] + 1),
    },
    "area_reciprocal_parabolas": {
        "params": {"a": r"curves \$y=(?:(\d+))?x\^\{2\}\$"},
        "optional": {"a": 1},
        "compute": lambda p: sp.Rational(1, 3 * p["a"] ** 2),
    },
    "area_two_parabolas_y": {
        "params": {"m": r"parabolas \$x=(?:(\d+))?y\^\{2\}\$",
                   "c": r"\$x=(?:(\d+))?-"},
        "optional": {"m": 1, "c": 1},
        "compute": lambda p: _area_two_parabolas(p["m"], p["c"]),
    },
    "area_ellipse_quadrant": {
        "params": {"a2": r"\{x\^\{2\}\}\{(\d+)\}",
                   "b2": r"\{y\^\{2\}\}\{(\d+)\}=1"},
        "compute": lambda p: sp.pi * sp.sqrt(p["a2"]) * sp.sqrt(p["b2"]) / 4,
    },
    "area_log_powers": {
        "params": {"m": r"\(\\ln x\)\^\{(\d+)\}\$ and",
                   "n": r"and \$y=\(\\ln x\)\^\{(\d+)\}\$"},
        "check_stem": lambda s, p: p["m"] < p["n"],
        "compute": lambda p: _int_log_powers_area(p["m"], p["n"]),
    },
    "area_circle_segment": {
        "params": {"r2": r"x\^\{2\}\+y\^\{2\}\\le (\d+)",
                   "c": r"x\+y\\ge (\d+)"},
        "compute": lambda p: _area_circle_segment(sp.sqrt(p["r2"]), p["c"]),
    },
    "exp_f_plus_derivative": {
        "params": {"lo": r"\\int_\{(\d+)\}\^",
                   "hi": r"\^\{(\d+)\}e\^\{x\}",
                   "a": r"\\left\((?:(?:(\d+)x\^\{2\})|x\^\{2\})\+",
                   "b": r"x\^\{2\}\+x\)|(\d+)x\\right\)"},
        "optional": {"a": 1, "b": 1},
        "compute": lambda p: _int_exp_f(p["a"], p["b"], p["lo"], p["hi"]),
    },
    "series_limit_antiderivative": {
        "params": {"c": r"\\infty\}(?:(\d+))?n\\,",
                   "k": r"x\^\{(?:(\d+))?n-1\}",
                   "p": r"\\int_\{0\}\^\{\\frac\{1\}\{(\d+)\}\}"},
        "optional": {"c": 1, "k": 1},
        "compute": lambda p: _int_ags_series(p["c"], p["k"], sp.Rational(1, p["p"])),
    },
    "quotient_rule_reverse": {
        "params": {"hi": r"\\int_\{0\}\^\{(\d+)\}",
                   "power": r"\\dfrac\{x(?:(?:\^\{(\d+)\})|(?=\}))\}",
                   "base": r"\\left\(x\^\{(\d+)\}\+",
                   "c": r"\\left\(x\^\{\d+\}\+(\d+)\\right\)",
                   "n": r"\\right\)\^\{(\d+)\}"},
        "optional": {"power": 1},
        "compute": lambda p: _int_reverse_quotient_stem(p["power"], p["base"], p["c"],
                                                        p["n"], p["hi"]),
    },
    "partial_fractions_log": {
        "params": {"lo": r"\\int_\{(\d+)\}\^",
                   "hi": r"\^\{(\d+)\}\\dfrac\{dx\}",
                   "a": r"\(x\+(\d+)\)\(x\+",
                   "b": r"\(x\+\d+\)\(x\+(\d+)\)"},
        "compute": lambda p: _int_partial_fractions(p["a"], p["b"], p["lo"], p["hi"]),
    },
    "standard_arctan_form": {
        "params": {"c": r"\\dfrac\{(?:(\d+))?\\,dx\}\{x\^\{2\}",
                   "a2": r"x\^\{2\}\+(\d+)\}",
                   "hi": r"\\int_\{0\}\^\{(\d+)\}"},
        "optional": {"c": 1},
        "compute": lambda p: sp.Rational(p["c"], sp.sqrt(p["a2"])) * sp.atan(
            sp.Rational(p["hi"], sp.sqrt(p["a2"]))),
    },
    "log_form_standard": {
        "params": {"hi": r"\\int_\{0\}\^\{(\d+)\}",
                   "num": r"\\dfrac\{([^{}]+?)\}",
                   "den_a": r"\\dfrac\{[^{}]+?\}\{(?:(\d+))?x\^\{2\}",
                   "den_b": r"x\^\{2\}\+(\d+)x\+",
                   "den_c": r"x\^\{2\}\+\d+x\+(\d+)\}"},
        "optional": {"den_a": 1},
        "compute": lambda p: _int_log_form_text(p["num"], p["den_a"], p["den_b"],
                                                p["den_c"], p["hi"]),
    },
    "by_parts_log": {
        "params": {"hi": r"\\int_\{1\}\^\{(\d+)\}",
                   "a": r"\}(?:(\d+))?x\\ln",
                   "b": r"\\ln\((?:(\d+))?x\)"},
        "optional": {"a": 1, "b": 1},
        "compute": lambda p: _int_x_ln(p["a"], p["b"], p["hi"]),
    },
    "by_parts_exponential": {
        "params": {"hi": r"\\int_\{0\}\^\{(\d+)\}",
                   "a": r"x\^\{(\d+)\}",
                   "b": r"e\^\{(?:(\d+))?x\}"},
        "optional": {"a": 1, "b": 1},
        "compute": lambda p: _int_x_pow_exp(p["a"], p["b"], p["hi"]),
    },
    "power_substitution": {
        "params": {"hi": r"\\int_\{0\}\^\{(\d+)\}\\dfrac",
                   "n": r"\\dfrac\{x\^\{(\d+)\}\\,dx\}",
                   "c": r"\{(?:(\d+))?\+x\^\{",},
        "optional": {"c": 1},
        "compute": lambda p: _int_power_sub(p["n"], p["c"], p["hi"]),
    },
    "definite_by_parts_trig": {
        "params": {"c": r"\\int_\{0\}\^\{\\pi\}(?:(\d+))?x\\sin",
                   "n": r"\\sin\((?:(\d+))?x\)"},
        "optional": {"c": 1, "n": 1},
        "compute": lambda p: sp.Rational(p["c"] * (-1) ** (p["n"] + 1), p["n"]) * sp.pi,
    },
    "sqrt_substitution": {
        "params": {"lo": r"\\int_\{(\d+)\}\^",
                   "hi": r"\^\{(\d+)\}\\dfrac\{dx\}",
                   "a": r"\\sqrt\{(?:(\d+))?x\+",
                   "b": r"x\+(\d+)\}"},
        "optional": {"a": 1},
        "compute": lambda p: _int_sqrt_sub(p["a"], p["b"], p["lo"], p["hi"]),
    },
    "trig_product_power": {
        "params": {"hi_n": r"\\int_\{0\}\^\{\\frac\{(?:\\pi|(\d+) \\cdot \\pi)\}",
                   "hi_den": r"\\int_\{0\}\^\{\\frac\{(?:\\pi|\d+ \\cdot \\pi)\}\{(\d+)\}",
                   "c": r"\}\s*(?:(\d+))?\\cos",
                   "n": r"\\cos\^\{(\d+)\}x\\sin"},
        "optional": {"hi_n": 1, "c": 1},
        "compute": lambda p: _int_cos_power_sin(
            p["c"], p["n"], sp.Rational(p["hi_n"], p["hi_den"]) * sp.pi),
    },
    "trapezoidal_rule_value": {
        "params": {"body": r"\$f\(x\)=(.+?)\$ on",
                   "lo": r"on \$\[(\d+),"},
        "raw": ("body",),
        "check_stem": lambda s, p: "trapezoidal" in s.lower(),
        "compute": lambda p: _rule_value_from_tex(p["body"], p["lo"], "trapezoid"),
    },
    "simpsons_rule_value": {
        "params": {"body": r"\$f\(x\)=(.+?)\$ on",
                   "lo": r"on \$\[(\d+),"},
        "raw": ("body",),
        "check_stem": lambda s, p: "Simpson" in s,
        "compute": lambda p: _rule_value_from_tex(p["body"], p["lo"], "simpson"),
    },
    "odd_function_zero": {
        "params": {"a": r"\\int_\{-(\d+)\}\^",
                   "m": r"\\dfrac\{x\^\{(\d+)\}"},
        "optional": {"m": 1},
        "check_stem": lambda s, p: p["m"] % 2 == 1,
        "compute": lambda p: sp.Integer(0),
    },
    "area_line_parabola": {
        "params": {"c": r"line \$y=(\d+)\+x\$",
                   "a": r"parabola \$y=(?:(\d+))?x\^\{2\}\$"},
        "optional": {"a": 1},
        "compute": lambda p: _area_line_parabola(p["a"], p["c"]),
    },
    "area_modulus_sine": {
        "params": {"n": r"bounded by \$y=(?:(\d+))?\|\\sin x\|",
                   "per": r"x=(?:\{(\d+)\}|(\d+))?\s*(?:\\cdot )?\\pi\$ is"},
        "optional": {"n": 1, "per": 1},
        "compute": lambda p: sp.Integer(2 * p["n"] * p["per"]),
    },
    "area_under_log": {
        "params": {"n": r"bounded by \$y=(?:(\d+))?\\ln x\$",
                   "k": r"x=e\^\{(\d+)\}\$ is"},
        "optional": {"n": 1},
        "compute": lambda p: p["n"] * (sp.exp(p["k"]) * (p["k"] - 1) + 1),
    },
    "definite_trig_square": {
        "params": {"hi_tex": r"\\int_\{0\}\^\{(\\frac\{\\pi\}\{2\}|\\pi)\}",
                   "c": r"\}(?:(\d+))?(?:\\sin|\\cos)"},
        "optional": {"c": 1},
        "raw": ("hi_tex",),
        "compute": lambda p: _int_trig_square(p["c"], p["hi"]),
    },
    "area_ratio_split": {
        "params": {"c": r"enclosed by \$y=(\d+)\+7x\$",
                   "a": r"and \$y=(?:(\d+))?x\^\{2\}\$"},
        "optional": {"a": 1},
        "compute": lambda p: _area_line_parabola(p["a"], p["c"], 7),
    },
    # M10
    "ode_constant_slope": {
        "params": {"k": r"\$k=(\d+)", "x0": r"\$x_0=(\d+)", "y0": r"\$y_0=(\d+)"},
        "compute": lambda p: p["k"] * p["x0"] + p["y0"],
    },
    "ode_linear_forcing": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "x0": r"\$x_0=(\d+)", "y0": r"\$y_0=(\d+)"},
        "compute": lambda p: p["a"] * p["x0"] ** 2 / 2 + p["b"] * p["x0"] + p["y0"],
    },
    "ode_cubic_forcing": {
        "params": {"a": r"\$a=(\d+)", "x0": r"\$x_0=(\d+)", "y0": r"\$y_0=(\d+)"},
        "compute": lambda p: p["a"] * p["x0"] ** 3 / 3 + p["y0"],
    },
    "ode_decay_poly": {
        "params": {"a": r"\$a=(\d+)", "x0": r"\$x_0=(\d+)", "y0": r"\$y_0=(\d+)"},
        "compute": lambda p: p["y0"] - p["a"] * p["x0"] ** 2 / 2,
    },
    # --- Phase 20 · M10 ordinary differential equations ---------------------- #
    # Every `compute` rebuilds the answer from the numbers the stem prints, by a
    # textbook route (separation, integrating factors, the $1/f(D)$ rules, the
    # singular solution of Clairaut). Nothing here imports units/M10.py, so a
    # generator formula slip cannot pass this gate. Each constant part of a pattern
    # is written with re.escape() of the literal LaTeX the stem prints, so the
    # backslash count can never drift away from what the stem really contains.
    # ---- order & degree ----------------------------------------------------- #
    "ode_order_degree_linear": {
        "params": {},
        "check_stem": lambda s, p: (re.search(re.escape(r"\dfrac{d^{2}y}{dx^{2}}"), s)
                                    is not None
                                    and not re.search(re.escape(r"\dfrac{d^{3}y}"), s)),
        "compute": lambda p: sp.Integer(2),
    },
    "ode_order_degree_quadratic": {
        "params": {"m": re.escape(r"\dfrac{d^{2}y}{dx^{2}}\right)^{") + r"(\d+)"},
        "check_stem": lambda s, p: bool(re.search(re.escape(r"\dfrac{d^{2}y}{dx^{2}}"), s)),
        "compute": lambda p: p["m"],
    },
    "ode_order_degree_radical": {
        "params": {"m": re.escape(r"\dfrac{d^{2}y}{dx^{2}}\right)^{") + r"(\d+)",
                   "a": re.escape("equation $") + r"(\d+)?" + re.escape(r"\left(")},
        "check_stem": lambda s, p: bool(re.search(re.escape(r"\dfrac{d^{2}y}{dx^{2}}"), s)),
        "compute": lambda p: p["m"],
    },
    # ---- variable separable ------------------------------------------------- #
    "ode_separable_exponential": {
        "params": {"a": re.escape(r"\dfrac{dy}{dx} = ") + r"(\d+)?",
                   "b": re.escape("$e^{-") + r"(\d+)" + re.escape("y}$"),
                   "x0": re.escape("at $x = ") + r"(\\frac\{\d+\}\{\d+\}|\d+)"},
        "optional": {"a": 1},
        # e^{-by}=1-abx; parse the exact integer/fraction printed in the stem.
        "compute": lambda p: 1 - p["a"] * p["b"] * p["x0"],
    },
    "ode_separable_arctan": {
        "params": {"a": re.escape("solution of $") + r"(\d+)?"
                        + re.escape(r"(1+x^{2})"),
                   "b": re.escape(r"\,dy = ") + r"(\d+)?" + re.escape(r"(1+y^{2})")},
        "optional": {"a": 1, "b": 1},
        # a(1+x^2)dy = b(1+y^2)dx through the origin -> y'(0) = b/a
        "compute": lambda p: p["b"] / p["a"],
    },
    "ode_separable_logistic": {
        "params": {"k": re.escape(r"$\dfrac{dy}{dx} = ") + r"(\d+)?",
                   "y0": re.escape("$y(0) = ") + r"(\d+)",
                   "x0": re.escape("then $y(") + r"(\d+)" + re.escape(")$ is")},
        "optional": {"k": 1},
        "compute": lambda p: p["y0"] * sp.exp(p["k"] * p["x0"]),
    },
    # ---- homogeneous equations ---------------------------------------------- #
    "ode_homogeneous_classic": {
        "params": {"a": re.escape(r"\dfrac{dy}{dx} = -\dfrac{x + ") + r"(\d+)?" + re.escape("y}{"),
                   "b": re.escape("}{") + r"(\d+)?" + re.escape("x - y}$")},
        "optional": {"a": 1, "b": 1},
        "check_stem": lambda s, p: (p["a"] == p["b"] and bool(re.search(
            re.escape("$x^{2} + ") + str(2 * int(p["a"]))
            + re.escape(r"xy - y^{2} = C$"), s))),
        "compute": lambda p: 2 * p["a"],
    },
    "ode_homogeneous_parameter": {
        "params": {"a": re.escape(r"\log(c x^{") + r"(\d+)"},
        # y = x/log(c x^a) satisfies y' = y/x + phi(x/y) with phi(u) = u(1 - a/log)
        "compute": lambda p: 1 - p["a"],
    },
    "ode_homogeneous_tan_substitution": {
        "params": {"a": re.escape(r"\dfrac{y}{x} - ") + r"(\d+)" + re.escape(r"\cos^{2}")},
        # at (1, 0): dy/dx = 0 - a*cos^2(0) = -a
        "compute": lambda p: -p["a"],
    },
    # ---- exact equations ---------------------------------------------------- #
    "ode_exact_polynomial": {
        "params": {"a": re.escape(r"\left(") + r"(\d+)" + re.escape("x^{2}")},
        "check_stem": lambda s, p: bool(re.search(re.escape("is exact"), s)),
        "compute": lambda p: p["a"],
    },
    "ode_exact_grouped": {
        "params": {"k": re.escape(" = ") + r"(\d+)?" + re.escape(r"y^{2}\,dy$"),
                   "px": re.escape("through $(") + r"(\d+)",
                   "py": re.escape(", ") + r"(\d+)" + re.escape(")$ is")},
        "optional": {"k": 1},
        # x/y - k y = C at (px, py)
        "compute": lambda p: p["px"] / p["py"] - p["k"] * p["py"],
    },
    "ode_exact_integrating_factor": {
        "params": {"k": re.escape("(y^{2} + ") + r"(\d+)?" + re.escape("x^{2}y)")},
        "optional": {"k": 1},
        # mu = x/y at (1, 1) is 1 and M(1, 1) = 1 + k
        "compute": lambda p: 1 + p["k"],
    },
    "ode_exact_solution_curve": {
        "params": {"a": re.escape("equation $") + r"(\d+)?" + re.escape(r"y\,dy + "),
                   "k": re.escape(r"y\,dy + ") + r"(\d+)?" + re.escape(r"x\,dx = 0$"),
                   "px": re.escape("through the point $(") + r"(\d+)",
                   "py": re.escape(", ") + r"(\d+)" + re.escape(")$ is")},
        "optional": {"a": 1, "k": 1},
        "compute": lambda p: p["a"] * p["py"] ** 2 + p["k"] * p["px"] ** 2,
    },
    # ---- linear equations dy/dx + Py = Q ------------------------------------ #
    "ode_integrating_factor_power": {
        "params": {"k": re.escape(r"\dfrac{dy}{dx} + \dfrac{") + r"(\d+)" + re.escape("}{x}"),
                   "xn": re.escape("evaluated at $x = ") + r"(\d+)"},
        # IF = x^k
        "compute": lambda p: p["xn"] ** p["k"],
    },
    "ode_linear_sin_coefficient": {
        "params": {"k": re.escape(r"\dfrac{\sin x}{x^{") + r"(\d+)" + re.escape("}")},
        # x^k y + cos x = C through (pi, 1) gives C = pi^k - 1
        "compute": lambda p: sp.pi ** p["k"] - 1,
    },
    "ode_linear_sec_tan": {
        "params": {"k": re.escape(r"y\sin x = ") + r"(\d+)",
                   "q": re.escape(r"\dfrac{\pi}{") + r"(\d+)" + re.escape(r"}\right)$")},
        # y sec x = k tan x with y(0) = 0, so y(pi/q) = k sin(pi/q)
        "compute": lambda p: p["k"] * sp.sin(sp.pi / p["q"]),
    },
    "ode_linear_reciprocal": {
        "params": {"k": re.escape(r"$x\dfrac{dy}{dx} - y = ") + r"(\d+)"
                        + re.escape(r"x^{2}\cot x$")},
        # (y/x)' = k cot x, so the slope at pi/4 is k
        "compute": lambda p: p["k"],
    },
    "ode_linear_initial_value": {
        "params": {"a": re.escape(r"$y(0) = 1$ and $\dfrac{dy}{dx} + ") + r"(\d+)"
                        + re.escape("xy = x$"),
                   "x0": re.escape("then $y(") + r"(\d+)" + re.escape(")$ is")},
        # y = 1/a + (1 - 1/a) e^{-a x^2/2}
        "compute": lambda p: (1 / p["a"] + (1 - 1 / p["a"])
                              * sp.exp(-p["a"] * p["x0"] ** 2 / 2)),
    },
    "ode_linear_substitution_trig": {
        "params": {"a": re.escape(r"$\sec x\,\dfrac{dy}{dx} - ") + r"(\d+)"
                        + re.escape("y = "),
                   "b": re.escape(" + ") + r"(\d+)?" + re.escape(r"\sin x$ with")},
        "optional": {"b": 1},
        # y' - a cos x y = cos x (a + b sin x) with y(0) = 0 integrates to
        # y = -1 - b/a^2 - (b/a) sin x + (1 + b/a^2) e^{a sin x}
        "compute": lambda p: (-1 - p["b"] / p["a"] ** 2 - p["b"] / p["a"] * sp.sin(sp.pi / 6)
                              + (1 + p["b"] / p["a"] ** 2) * sp.exp(p["a"] * sp.sin(sp.pi / 6))),
    },
    "ode_linear_multiply_arctan": {
        "params": {"a": re.escape(r"\dfrac{dy}{dx} + ") + r"(\d+)?" + re.escape("y = "),
                   "c": re.escape("y = ") + r"(\d+)" + re.escape(r"\tan^{-1}x$")},
        "optional": {"a": 1},
        "check_stem": lambda s, p: p["c"] == 5 * p["a"],
        # (1+x^2)y' + ay = 5a arctan x with y(0) = 1 gives
        # y = (5/1) arctan x - c/a^2 + (1 + c/a^2) e^{-a arctan x} at x = 1
        "compute": lambda p: (p["c"] / p["a"] * sp.pi / 4 - p["c"] / p["a"] ** 2
                              + (1 + p["c"] / p["a"] ** 2)
                              * sp.exp(-p["a"] * sp.pi / 4)),
    },
    # ---- first order, higher degree ----------------------------------------- #
    "ode_higher_degree_solvable_p": {
        "params": {"a": re.escape(r"\left(\dfrac{dy}{dx}\right)^{2} - ") + r"(\d+)?"
                        + re.escape(r"\left(e^{x}"),
                   "a2": re.escape(r"\right)\dfrac{dy}{dx} + ") + r"(\d+)" + re.escape(" = 0$")},
        "optional": {"a": 1},
        # at x = 0 the equation collapses to p^2 - 2a p + a^2 = 0, so p = a
        "check_stem": lambda s, p: p["a2"] == p["a"] ** 2,
        "compute": lambda p: p["a"],
    },
    "ode_higher_degree_quadratic_p": {
        "params": {"b": re.escape(r"\right)^{2} - ") + r"(\d+)" + re.escape(r"\dfrac{dy}{dx}"),
                   "c": re.escape(r"\dfrac{dy}{dx} + ") + r"(\d+)" + re.escape(" = 0$")},
        "compute": lambda p: max(sp.solve(sp.Symbol("p") ** 2
                                          - p["b"] * sp.Symbol("p") + p["c"],
                                          sp.Symbol("p"))),
    },
    "ode_clairaut": {
        "params": {"k": re.escape("Clairaut equation $y = x")
                        + re.escape(r"\dfrac{dy}{dx} + ") + r"(\d+)?"
                        + re.escape(r"\left(\dfrac{dy}{dx}"),
                   "q": re.escape("is the parabola $x^{2} + ") + r"(\d+)"
                        + re.escape("y = 0$")},
        "optional": {"k": 1},
        # the singular solution printed in the stem must be x^2 + 4ky = 0
        "check_stem": lambda s, p: p["q"] == 4 * p["k"],
        "compute": lambda p: -sp.Rational(1, 4 * p["k"]),
    },
    "ode_orthogonal_family": {
        "params": {"px": re.escape("through $(") + r"(\d+)",
                   "py": re.escape(", ") + r"(\d+)" + re.escape(")$ the value of")},
        "check_stem": lambda s, p: bool(re.search(
            re.escape("are circles $x^{2} + y^{2} = C$"), s)),
        "compute": lambda p: p["px"] ** 2 + p["py"] ** 2,
    },
    # ---- second order, constant coefficients -------------------------------- #
    "ode_cf_repeated_root": {
        "params": {"op": re.escape("equation $\\left(") + r"([^$]*)"
                        + re.escape("\\right)y = 0$")},
        "raw": ("op",),
        "check_stem": lambda s, p: sp.discriminant(sp.Poly(sp.expand(p["op"]),
                                                           sp.Symbol("D"))) == 0,
        "compute": lambda p: sp.solve(sum(
            c * sp.Symbol("m") ** i
            for i, c in enumerate(_m10_coeffs(p["op"]))), sp.Symbol("m"))[0],
    },
    "ode_cf_complex_roots": {
        "params": {"op": re.escape("For $\\left(") + r"([^$]*)"
                        + re.escape("\\right)y = 0$")},
        "raw": ("op",),
        # the printed operator must be D^2 + k^2: no D term, positive constant
        "check_stem": lambda s, p: (_m10_coeffs(p["op"])[1] == 0
                                    and _m10_coeffs(p["op"])[0] > 0),
        "compute": lambda p: sp.sqrt(_m10_coeffs(p["op"])[0]),
    },
    "ode_pi_distinct_real": {
        "params": {"op": re.escape("For $\\left(") + r"([^$]*)"
                        + re.escape("\\right)y = e^{"),
                   "k": re.escape(r"\right)y = e^{") + r"(\d+)?"
                        + re.escape("x}$, the particular")},
        "raw": ("op",),
        "optional": {"k": 1},
        # The M10 generator takes f(D) = (D + p)(D - q) = D^2 + (q - p)D - pq, so
        # its printed operator does NOT factor as (D - p)(D + q); A = 1/f(k).
        "check_stem": lambda s, p: _m10_fk(_m10_coeffs(p["op"]), p["k"]) != 0,
        "compute": lambda p: 1 / _m10_fk(_m10_coeffs(p["op"]), p["k"]),
    },
    "ode_pi_polynomial": {
        "params": {"op": re.escape("For $\\left(") + r"([^$]*)"
                        + re.escape("\\right)y = "),
                   "a": re.escape("y = ") + r"(\d+)?" + re.escape("x$ the particular")},
        "raw": ("op",),
        "optional": {"a": 1},
        # f(D) acting on Bx keeps only the constant coefficient c0, so B = a / c0
        "check_stem": lambda s, p: _m10_coeffs(p["op"])[1] == 0,
        "compute": lambda p: p["a"] / _m10_coeffs(p["op"])[0],
    },
    "ode_pi_sine_cosine": {
        "params": {"op": re.escape("For $\\left(") + r"([^$]*)"
                        + re.escape("\\right)y = \\sin "),
                   "w": re.escape(r"\right)y = \sin ") + r"(\d+)"
                        + re.escape("x$ the particular")},
        "raw": ("op",),
        # f(D) on sin(wx) only ever sees D^2 -> -w^2, so the odd coefficients vanish
        "check_stem": lambda s, p: all(c == 0 for c in _m10_coeffs(p["op"])[1::2]),
        "compute": lambda p: 1 / sum(
            c * (-p["w"] ** 2) ** (i // 2)
            for i, c in enumerate(_m10_coeffs(p["op"])) if i % 2 == 0),
    },
    "ode_pi_eax_vx": {
        "params": {"op": re.escape("For $\\left(") + r"([^$]*)"
                        + re.escape("\\right)y = xe^{"),
                   "a": re.escape(r"\right)y = xe^{") + r"(\d+)?"
                        + re.escape("x}$ the particular")},
        "raw": ("op",),
        "optional": {"a": 1},
        "check_stem": lambda s, p: _m10_fk(_m10_coeffs(p["op"]), p["a"]) != 0,
        # the trial e^{ax}(C1 x + C0) forces C1 = 1/f(a)
        "compute": lambda p: 1 / _m10_fk(_m10_coeffs(p["op"]), p["a"]),
    },
    "ode_pi_resonance": {
        "params": {"op": re.escape("For $\\left(") + r"([^$]*)"
                        + re.escape("\\right)y = "),
                   "b": re.escape("\\right)y = ") + r"(\d+)?",
                   "a": re.escape("e^{") + r"(\d+)?"
                        + re.escape("x}$ the particular integral equals")},
        "raw": ("op",),
        "optional": {"a": 1, "b": 1},
        # f(D) = (D-a)^2 g(D) with g(a) != 0 gives lambda = b / (2 g(a)), and g(a)
        # is the leading coefficient of f
        "check_stem": lambda s, p: (_m10_fk(_m10_coeffs(p["op"]), p["a"]) == 0
                                    and _m10_fk([i * c for i, c in
                                                 enumerate(_m10_coeffs(p["op"]))],
                                                p["a"]) == 0),
        "compute": lambda p: p["b"] / (2 * _m10_coeffs(p["op"])[-1]),
    },
    # M11
    "prob_complement": {
        "params": {"a": r"\$a=(\d+)", "n": r"\$n=(\d+)"},
        "compute": lambda p: sp.Rational(p["n"] - p["a"], p["n"]),
    },
    "prob_combination": {
        "params": {"n": r"\$n=(\d+)", "r": r"\$r=(\d+)"},
        "compute": lambda p: sp.binomial(p["n"], p["r"]),
    },
    "prob_and": {
        "params": {"a": r"\$a=(\d+)", "n": r"\$n=(\d+)", "b": r"\$b=(\d+)", "m": r"\$m=(\d+)"},
        "compute": lambda p: sp.Rational(p["a"], p["n"]) * sp.Rational(p["b"], p["m"]),
    },
    "prob_or": {
        "params": {"a": r"\$a=(\d+)", "n": r"\$n=(\d+)", "b": r"\$b=(\d+)", "m": r"\$m=(\d+)"},
        "compute": lambda p: (sp.Rational(p["a"], p["n"]) + sp.Rational(p["b"], p["m"])
                              - sp.Rational(p["a"], p["n"]) * sp.Rational(p["b"], p["m"])),
    },

    # Phase 20 M11 — 51 new probability templates (48 Tier-1 + 3 Tier-2).
    "prob_die_sum_count": {
        "params": {"s": r"\$s=(\d+)"},
        "compute": lambda p: sp.Rational(6 - abs(int(p["s"]) - 7), 36),
    },
    "prob_favorable_over_total": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)"},
        "compute": lambda p: sp.Rational(int(p["a"]), int(p["a"]) + int(p["b"])),
    },
    "prob_ordered_pair_min": {
        "params": {"N": r"\$N=(\d+)", "t": r"\$t=(\d+)"},
        "compute": lambda p: 1 - sp.Rational(
            int(sp.binomial(int(p["N"]) - int(p["t"]) + 1, 2)),
            int(sp.binomial(int(p["N"]), 2))),
    },
    "prob_dice_pair_inequality": {
        "params": {"d": r"\$d=(-?\d+)"},
        "compute": lambda p: sp.Rational(_m11_dice_pair(int(p["d"])), 36),
    },
    "prob_multiples_range": {
        "params": {"N": r"\$N=(\d+)", "a": r"\$a=(\d+)", "b": r"\$b=(\d+)"},
        "compute": lambda p: sp.Rational(
            int(p["N"]) // int(p["a"]) + int(p["N"]) // int(p["b"])
            - int(p["N"]) // int(sp.ilcm(p["a"], p["b"])), int(p["N"])),
    },
    "prob_product_divisible": {
        "params": {"N": r"\$N=(\d+)", "k": r"\$k=(\d+)", "p": r"\$p=(\d+)"},
        "compute": lambda p: 1 - sp.Rational(
            int(sp.binomial(int(p["N"]) - int(p["N"]) // int(p["p"]), int(p["k"]))),
            int(sp.binomial(int(p["N"]), int(p["k"])))),
    },
    "prob_cards_subset": {
        "params": {"m": r"\$m=(\d+)"},
        "compute": lambda p: sp.binomial(int(p["m"]), 2) / sp.binomial(52, 2),
    },
    "prob_subset_special": {
        "params": {"n": r"\$n=(\d+)", "k": r"\$k=(\d+)"},
        "compute": lambda p: sp.Rational(int(p["k"]), int(p["n"])),
    },
    "prob_quadratic_condition_count": {
        "params": {"s": r"\$s=(\d+)"},
        "counts": {"ge": r"at least one real root",
                   "eq": r"repeated real root",
                   "lt": r"no real root"},
        "compute": lambda p: sp.Rational(
            _m11_quad_count(int(p["s"]),
                            "eq" if p["eq"] else "ge" if p["ge"] else "lt"),
            int(p["s"]) ** 3),
    },
    "prob_ap_triple": {
        "params": {"N": r"\$N=(\d+)"},
        "compute": lambda p: sp.Rational(
            _m11_ap_count(int(p["N"])), int(sp.binomial(int(p["N"]), 3))),
    },
    "prob_min_tosses_atleast": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)",
                   "c": r"\$c=(\d+)", "d": r"\$d=(\d+)"},
        "compute": lambda p: _m11_min_tosses(int(p["a"]), int(p["b"]),
                                             int(p["c"]), int(p["d"])),
    },
    "prob_at_least_one_n": {
        "params": {"n": r"\$n=(\d+)", "a": r"\$a=(\d+)", "b": r"\$b=(\d+)"},
        "compute": lambda p: 1 - sp.Rational(int(p["b"]) - int(p["a"]),
                                              int(p["b"])) ** int(p["n"]),
    },
    "prob_exactly_one_of_two": {
        "params": {"a": r"\$a=(\d+)", "n": r"\$n=(\d+)", "b": r"\$b=(\d+)",
                   "m": r"\$m=(\d+)", "c": r"\$c=(\d+)", "k": r"\$k=(\d+)"},
        "compute": lambda p: (sp.Rational(int(p["a"]), int(p["n"]))
                              + sp.Rational(int(p["b"]), int(p["m"]))
                              - 2 * sp.Rational(int(p["c"]), int(p["k"]))),
    },
    "prob_complement_sum": {
        "params": {"u": r"\$u=(\d+)", "v": r"\$v=(\d+)",
                   "c": r"\$c=(\d+)", "k": r"\$k=(\d+)"},
        "compute": lambda p: (2 - sp.Rational(int(p["u"]), int(p["v"]))
                              - sp.Rational(int(p["c"]), int(p["k"]))),
    },
    "prob_demorgan_union_complement": {
        "params": {"a": r"\$a=(\d+)", "n": r"\$n=(\d+)", "b": r"\$b=(\d+)",
                   "m": r"\$m=(\d+)", "c": r"\$c=(\d+)", "k": r"\$k=(\d+)"},
        "compute": lambda p: (2 - sp.Rational(int(p["a"]), int(p["n"]))
                              - sp.Rational(int(p["b"]), int(p["m"]))
                              - sp.Rational(int(p["c"]), int(p["k"]))),
    },
    "prob_independent_from_conditionals": {
        "params": {"a": r"\$a=(\d+)", "n": r"\$n=(\d+)", "c": r"\$c=(\d+)",
                   "k": r"\$k=(\d+)", "d": r"\$d=(\d+)", "l": r"\$l=(\d+)"},
        "compute": lambda p: sp.Rational(
            int(p["a"]) * int(p["d"]) * int(p["k"]),
            int(p["n"]) * int(p["l"]) * int(p["c"])),
    },
    "prob_multiplication_conditional": {
        "params": {"a": r"\$a=(\d+)", "n": r"\$n=(\d+)",
                   "c": r"\$c=(\d+)", "k": r"\$k=(\d+)"},
        "compute": lambda p: (sp.Rational(int(p["a"]), int(p["n"]))
                              * sp.Rational(int(p["c"]), int(p["k"]))),
    },
    "prob_conditional_draw": {
        "params": {"w": r"\$w=(\d+)", "b": r"\$b=(\d+)"},
        "counts": {"second_black": r"second ball drawn is black",
                   "first_black": r"first ball drawn is black"},
        "compute": lambda p: (
            sp.Rational((int(p["b"]) if p["second_black"] else int(p["w"])) - 1,
                        int(p["w"]) + int(p["b"]) - 1)
            if p["second_black"] == p["first_black"] else
            sp.Rational(int(p["b"]) if p["first_black"] else int(p["w"]),
                        int(p["w"]) + int(p["b"]) - 1)),
    },
    "prob_conditional_sum_event": {
        "params": {"m": r"\$m=(\d+)", "r": r"\$r=(\d+)"},
        "optional": {"r": 0},
        "counts": {"even": r"both dice show even numbers"},
        "compute": lambda p: _m11_cond_sum(int(p["m"]), bool(p["even"]),
                                           int(p["r"])),
    },
    "prob_independent_pair_solve": {
        "params": {"u": r"\$u=(\d+)", "v": r"\$v=(\d+)",
                   "c": r"\$c=(\d+)", "k": r"\$k=(\d+)"},
        "compute": lambda p: (1 - sp.Rational(int(p["c"]), int(p["k"]))
                              + sp.Rational(int(p["u"]), int(p["v"]))),
    },
    "prob_independent_solve_ordered": {
        "params": {"x_1": r"\$x_1=(\d+)", "k_1": r"\$k_1=(\d+)",
                   "x_2": r"\$x_2=(\d+)", "k_2": r"\$k_2=(\d+)"},
        "compute": lambda p: _m11_solve_ordered(
            sp.Rational(int(p["x_1"]), int(p["k_1"])),
            sp.Rational(int(p["x_2"]), int(p["k_2"]))),
    },
    "prob_bayes_two_urn": {
        "params": {"r_1": r"\$r_1=(\d+)", "b_1": r"\$b_1=(\d+)",
                   "r_2": r"\$r_2=(\d+)", "b_2": r"\$b_2=(\d+)"},
        "counts": {"ev_red": r"drawn is red", "j2": r"came from urn II is"},
        "compute": lambda p: _m11_bayes_two(
            int(p["r_1"]), int(p["b_1"]), int(p["r_2"]), int(p["b_2"]),
            bool(p["ev_red"]), bool(p["j2"])),
    },
    "prob_bayes_three_urn": {
        "params": {"r_1": r"\$r_1=(\d+)", "b_1": r"\$b_1=(\d+)",
                   "r_2": r"\$r_2=(\d+)", "b_2": r"\$b_2=(\d+)",
                   "r_3": r"\$r_3=(\d+)", "b_3": r"\$b_3=(\d+)"},
        "counts": {"ev_red": r"drawn is red",
                   "j2": r"came from urn II is",
                   "j3": r"came from urn III is"},
        "compute": lambda p: _m11_bayes_three(
            int(p["r_1"]), int(p["b_1"]), int(p["r_2"]), int(p["b_2"]),
            int(p["r_3"]), int(p["b_3"]), bool(p["ev_red"]),
            1 + p["j2"] + 2 * p["j3"]),
    },
    "prob_bayes_defective_pct": {
        "params": {"p_1": r"\$p_1=(\d+)", "d_1": r"\$d_1=(\d+)",
                   "p_2": r"\$p_2=(\d+)", "d_2": r"\$d_2=(\d+)",
                   "d_3": r"\$d_3=(\d+)"},
        "optional": {"d_3": 0},
        "counts": {"three": r"machine C",
                   "ja": r"made by machine A",
                   "jb": r"made by machine B",
                   "jc": r"made by machine C"},
        "compute": lambda p: _m11_bayes_pct(
            int(p["p_1"]), int(p["d_1"]), int(p["p_2"]), int(p["d_2"]),
            int(p["d_3"]), bool(p["three"]), 1 + p["jb"] + 2 * p["jc"]),
    },
    "prob_total_probability_two": {
        "params": {"a": r"\$a=(\d+)", "n": r"\$n=(\d+)", "c": r"\$c=(\d+)",
                   "d": r"\$d=(\d+)", "f": r"\$f=(\d+)", "g": r"\$g=(\d+)"},
        "compute": lambda p: (
            sp.Rational(int(p["a"]), int(p["n"])) * sp.Rational(int(p["c"]), int(p["d"]))
            + (1 - sp.Rational(int(p["a"]), int(p["n"])))
            * sp.Rational(int(p["f"]), int(p["g"]))),
    },
    "prob_transfer_draw": {
        "params": {"w_1": r"\$w_1=(\d+)", "b_1": r"\$b_1=(\d+)",
                   "w_2": r"\$w_2=(\d+)", "b_2": r"\$b_2=(\d+)"},
        "compute": lambda p: (
            sp.Rational(int(p["w_1"]), int(p["w_1"]) + int(p["b_1"]))
            * sp.Rational(int(p["w_2"]) + 1,
                          int(p["w_2"]) + int(p["b_2"]) + 1)
            + sp.Rational(int(p["b_1"]), int(p["w_1"]) + int(p["b_1"]))
            * sp.Rational(int(p["w_2"]),
                          int(p["w_2"]) + int(p["b_2"]) + 1)),
    },
    "prob_unknown_config_draw": {
        "params": {"n": r"\$n=(\d+)"},
        "counts": {"white": r"probability it is white"},
        "compute": lambda p: _m11_unknown_config(int(p["n"]), bool(p["white"])),
    },
    "prob_missing_card_bayes": {
        "params": {"M": r"\$M=(\d+)", "k": r"\$k=(\d+)"},
        "compute": lambda p: sp.Rational(
            int(p["M"]) * int(sp.binomial(int(p["M"]) - 1, int(p["k"]))),
            int(p["M"]) * int(sp.binomial(int(p["M"]) - 1, int(p["k"])))
            + (52 - int(p["M"])) * int(sp.binomial(int(p["M"]), int(p["k"])))),
    },
    "prob_binomial_exact": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)",
                   "n": r"\$n=(\d+)", "r": r"\$r=(\d+)"},
        "compute": lambda p: (sp.binomial(int(p["n"]), int(p["r"]))
                              * sp.Rational(int(p["a"]), int(p["b"])) ** int(p["r"])
                              * sp.Rational(int(p["b"]) - int(p["a"]), int(p["b"]))
                              ** (int(p["n"]) - int(p["r"]))),
    },
    "prob_binomial_atleast": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)",
                   "n": r"\$n=(\d+)", "k": r"\$k=(\d+)"},
        "compute": lambda p: sum(
            sp.binomial(int(p["n"]), j)
            * sp.Rational(int(p["a"]), int(p["b"])) ** j
            * sp.Rational(int(p["b"]) - int(p["a"]), int(p["b"]))
            ** (int(p["n"]) - j)
            for j in range(int(p["k"]), int(p["n"]) + 1)),
    },
    "prob_binomial_mean_from_variance": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "v": r"\$v=(\d+)"},
        "compute": lambda p: sp.Rational(int(p["v"]) * int(p["b"]),
                                         int(p["b"]) - int(p["a"])),
    },
    "prob_qualify_atleast_two": {
        "params": {"a_1": r"\$a_1=(\d+)", "b_1": r"\$b_1=(\d+)",
                   "a_2": r"\$a_2=(\d+)", "b_2": r"\$b_2=(\d+)",
                   "a_3": r"\$a_3=(\d+)", "b_3": r"\$b_3=(\d+)",
                   "a_4": r"\$a_4=(\d+)", "b_4": r"\$b_4=(\d+)"},
        "compute": lambda p: _m11_qualify(p),
    },
    "prob_alternating_win_k": {
        "params": {"k": r"\$k=(\d+)", "a": r"\$a=(\d+)", "b": r"\$b=(\d+)"},
        "compute": lambda p: (
            sp.Rational(int(p["a"]), int(p["b"]))
            / (1 - sp.Rational(int(p["b"]) - int(p["a"]), int(p["b"]))
               ** int(p["k"]))),
    },
    "prob_alternating_win_two": {
        "params": {"s_A": r"\$s_A=(\d+)", "s_B": r"\$s_B=(\d+)"},
        "compute": lambda p: (
            (lambda pa, pb: sp.simplify(pa / (1 - (1 - pa) * (1 - pb))))(
                sp.Rational(6 - abs(int(p["s_A"]) - 7), 36),
                sp.Rational(6 - abs(int(p["s_B"]) - 7), 36))),
    },
    "prob_geometric_even_success": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)"},
        "compute": lambda p: sp.Rational(int(p["b"]) - int(p["a"]),
                                         2 * int(p["b"]) - int(p["a"])),
    },
    "prob_geometric_memoryless": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)",
                   "m": r"\$m=(\d+)", "r": r"\$r=(\d+)"},
        "compute": lambda p: (
            sp.Rational(int(p["b"]) - int(p["a"]), int(p["b"]))
            ** (int(p["r"]) - int(p["m"]) - 1)),
    },
    "prob_year_53_weekdays": {
        "params": {"y_1": r"\$y_1=(\d+)", "y_2": r"\$y_2=(\d+)"},
        "compute": lambda p: _m11_year53(int(p["y_1"]), int(p["y_2"])),
    },
    "prob_det_binary_invertible": {
        "params": {"d": r"\$d=(\d+)", "s": r"\$s=(\d+)"},
        "compute": lambda p: sp.Rational(
            _m11_det_binary(int(p["d"]), int(p["s"])),
            int(p["s"]) ** (int(p["d"]) * int(p["d"]))),
    },
    "prob_set_neither_count": {
        "params": {"n": r"\$n=(\d+)", "c": r"\$c=(\d+)",
                   "f": r"\$f=(\d+)", "b": r"\$b=(\d+)"},
        "compute": lambda p: sp.Rational(
            int(p["n"]) - int(p["c"]) - int(p["f"]) + int(p["b"]), int(p["n"])),
    },
    "prob_injective_mappings": {
        "params": {"n": r"\$n=(\d+)", "m": r"\$m=(\d+)"},
        "compute": lambda p: (sp.factorial(int(p["m"]))
                              / (sp.factorial(int(p["m"]) - int(p["n"]))
                                 * int(p["m"]) ** int(p["n"]))),
    },
    "prob_matching_fixed_point": {
        "params": {"n": r"\$n=(\d+)"},
        "compute": lambda p: sp.Rational(
            _m11_derangements(int(p["n"])), int(sp.factorial(int(p["n"])))),
    },
    "prob_minmax_subset": {
        "params": {"n": r"\$n=(\d+)", "r": r"\$r=(\d+)"},
        "compute": lambda p: sp.Rational(
            2 ** (int(p["n"]) - int(p["r"])), 2 ** int(p["n"]) - 1),
    },
    "prob_disjoint_subsets": {
        "params": {"n": r"\$n=(\d+)"},
        "compute": lambda p: sp.Rational(3 ** int(p["n"]), 4 ** int(p["n"])),
    },
    "prob_pandigital_div": {
        "params": {"k": r"\$k=(\d+)"},
        "compute": lambda p: sp.Rational(_m11_pandigital(int(p["k"])), 3024),
    },
    "prob_unit_digit_product": {
        "params": {"r": r"\$r=(\d+)"},
        "compute": lambda p: sp.Rational(
            sum(1 for a in range(10) for b in range(10)
                if (a * b) % 10 == int(p["r"])), 100),
    },
    "prob_none_independent": {
        "params": {"n": r"\$n=(\d+)", "a": r"\$a=(\d+)", "b": r"\$b=(\d+)"},
        "compute": lambda p: (sp.Rational(int(p["b"]) - int(p["a"]), int(p["b"]))
                              ** int(p["n"])),
    },
    "prob_system_unique_count": {
        "params": {"M": r"\$M=(\d+)"},
        "check_stem": lambda s, p: "(N-5)" in s,
        "compute": lambda p: sp.Rational(
            sum(1 for n in range(1, int(p["M"]) + 1)
                if n * n - 5 * n + 6 != 0), int(p["M"])),
    },
    "prob_urn_recolor_draw": {
        "params": {"w": r"\$w=(\d+)", "b": r"\$b=(\d+)"},
        "compute": lambda p: sp.Rational(
            int(p["w"]) * (int(p["w"]) - 1) + int(p["b"]) * (int(p["w"]) + 1),
            (int(p["w"]) + int(p["b"])) ** 2),
    },
    "prob_union_general": {
        "params": {"a": r"\$a=(\d+)", "n": r"\$n=(\d+)", "b": r"\$b=(\d+)",
                   "m": r"\$m=(\d+)", "c": r"\$c=(\d+)", "k": r"\$k=(\d+)"},
        "compute": lambda p: (sp.Rational(int(p["a"]), int(p["n"]))
                              + sp.Rational(int(p["b"]), int(p["m"]))
                              - sp.Rational(int(p["c"]), int(p["k"]))),
    },
    "prob_conditional_value": {
        "params": {"c": r"\$c=(\d+)", "k": r"\$k=(\d+)",
                   "b": r"\$b=(\d+)", "m": r"\$m=(\d+)"},
        "compute": lambda p: sp.Rational(int(p["c"]) * int(p["m"]),
                                         int(p["k"]) * int(p["b"])),
    },
    "prob_binomial_n_from_moments": {
        "params": {"u": r"\$u=(\d+)", "v": r"\$v=(\d+)",
                   "x": r"\$x=(\d+)", "y": r"\$y=(\d+)"},
        "compute": lambda p: sp.Rational(
            int(p["u"]) ** 2 * int(p["y"]),
            int(p["v"]) * (int(p["u"]) * int(p["y"]) - int(p["v"]) * int(p["x"]))),
    },
    # P01
    "unit_km_to_m": {
        "params": {"n": r"\$n=(\d+)"},
        "compute": lambda p: p["n"] * 1000,
    },
    "unit_g_to_kg": {
        "params": {"n": r"\$n=(\d+)"},
        "compute": lambda p: sp.Rational(p["n"], 1000),
    },
    "unit_speed_ms": {
        "params": {"n": r"\$n=(\d+)"},
        "compute": lambda p: sp.Rational(p["n"] * 5, 18),
    },
    "unit_density": {
        "params": {"m": r"\$m=(\d+)", "V": r"\$V=(\d+)"},
        "compute": lambda p: sp.Rational(p["m"], p["V"]),
    },
    # P01 · Phase 20 new families (text-keyed entries carry "text": True)
    "dim_params_equation": {
        "params": {"rel": r"relation \$([^$]+)\$",
                   "p": r"dimensions of \$([A-Za-z])\$"},
        "strings": ("rel", "p"),
        "text": True,
        "compute": _p01_compute_dim_params,
    },
    "dim_match": {
        "params": {"li": r"List-I: \$([^$]+)\$",
                   "ll": r"List-II: \$([^$]+)\$"},
        "strings": ("li", "ll"),
        "text": True,
        "compute": _p01_compute_dim_match,
    },
    "dim_direct": {
        "params": {"name": r"dimensions of \$\\text\{([^}]+)\}\$"},
        "strings": ("name",),
        "text": True,
        "compute": lambda p, opts: _p01_dim_latex(
            *_P01_NAMED_DIMS[p["name"]]),
    },
    "dim_same_as": {
        "params": {"target": r"dimensions of \$\\text\{([^}]+)\}\$"},
        "strings": ("target",),
        "counts": {"neg": r"\\text\{NOT\}"},
        "text": True,
        "compute": _p01_compute_dim_same_as,
    },
    "dim_alt_base": {
        "params": {"q": r"expresses \$([A-Za-z])\$",
                   "b1": r"in terms of \$([A-Za-z])\$ and",
                   "b2": r"and \$([A-Za-z])\$"},
        "strings": ("q", "b1", "b2"),
        "text": True,
        "compute": _p01_compute_dim_alt_base,
    },
    "dim_exponent_combo": {
        "params": {"expr": r"quantity \$([^$]+)\$",
                   "combo": r"\$k = ([^$]+)\$"},
        "strings": ("expr", "combo"),
        "compute": _p01_compute_dim_exponent,
    },
    "unit_of_expression": {
        "params": {"expr": r"unit of \$([^$]+)\$"},
        "strings": ("expr",),
        "text": True,
        "compute": _p01_compute_unit_of,
    },
    "sigfig_sum": {
        "params": {"p1": r"result of \$([\d.]+) \+",
                   "p2": r"\+ ([\d.]+)\$"},
        "strings": ("p1", "p2"),
        "compute": _p01_compute_sigfig_sum,
    },
    "sigfig_count": {
        "params": {"tok": r"figures in \$([^$]+)\$"},
        "strings": ("tok",),
        "compute": _p01_compute_sigfig_count,
    },
    "sigfig_product": {
        "params": {"p1": r"product \$([\d.]+) \\times",
                   "p2": r"\\times ([\d.]+)\$"},
        "strings": ("p1", "p2"),
        "compute": _p01_compute_sigfig_product,
    },
    "error_pct": {
        "params": {"expr": r"\$X = ([^$]+)\$",
                   "errs": r"are (.+?) respectively"},
        "strings": ("expr", "errs"),
        "compute": _p01_compute_error_pct,
    },
    "error_abs_lc": {
        "params": {"F": r"\$F = (\d+)\$ N",
                   "lcF": r"N with least count \$([\d.]+)\$",
                   "L": r"\$L = ([\d.]+)\$",
                   "lcL": r"m with least count \$([\d.]+)\$",
                   "A": r"\$A = ([\d.]+)\$",
                   "lcA": r"least count \$([\d.]+)\$ \$\\text\{m\}\^\{2\}\$"},
        "strings": ("lcF", "L", "lcL", "A", "lcA"),
        "compute": _p01_compute_error_abs_lc,
    },
    "error_relative_readings": {
        "params": {"x1": r"\$x_\{1\} = ([\d.]+)\$",
                   "x2": r"\$x_\{2\} = ([\d.]+)\$",
                   "x3": r"\$x_\{3\} = ([\d.]+)\$",
                   "x4": r"\$x_\{4\} = ([\d.]+)\$"},
        "strings": ("x1", "x2", "x3", "x4"),
        "compute": _p01_compute_error_rel,
    },
    "vernier_lc": {
        "params": {"n": r"\$(\d+)\$ vernier scale divisions",
                   "m": r"coincide with \$(\d+)\$ main scale",
                   "d": r"divided into \$([\d.]+)\$ mm"},
        "strings": ("d",),
        "compute": lambda p: sp.Rational(p["d"]) * (p["n"] - p["m"]) / p["n"],
    },
    "vernier_reading": {
        "params": {"c": r"caliper has least count \$([\d.]+)\$ mm",
                   "M": r"main scale reads \$(\d+)\$ mm",
                   "k": r"\$(\d+)\$-th vernier division",
                   "z": r"zero error is \$([+-]?[\d.]+)\$"},
        "strings": ("c", "z"),
        "compute": lambda p: (sp.Integer(p["M"])
                              + sp.Integer(p["k"]) * sp.Rational(p["c"])
                              - sp.Rational(p["z"])),
    },
    "vernier_zero_error": {
        "params": {"q": r"lies \$([\d.]+)\$ mm"},
        "strings": ("q",),
        "counts": {"left": r"\\text\{left\}"},
        "compute": lambda p: (-sp.Rational(p["q"]) if p.get("left")
                              else sp.Rational(p["q"])),
    },
    "screw_reading": {
        "params": {"p": r"pitch \$([\d.]+)\$ mm",
                   "N": r"\$(\d+)\$ circular divisions",
                   "M": r"main scale reads \$(\d+)\$ mm",
                   "k": r"\$(\d+)\$-th circular division",
                   "z": r"zero error is \$([+-]?[\d.]+)\$"},
        "strings": ("p", "z"),
        "counts": {"half": r"\\text\{visible\}"},
        "compute": lambda p: (
            sp.Integer(p["M"]) + (sp.Rational(p["p"]) if p.get("half") else 0)
            + sp.Integer(p["k"]) * sp.Rational(p["p"]) / sp.Integer(p["N"])
            - sp.Rational(p["z"])),
    },
    "screw_lc": {
        "params": {"D": r"advances \$([\d.]+)\$ mm",
                   "r": r"in \$(\d+)\$ complete rotations",
                   "N": r"circular scale has \$(\d+)\$ divisions"},
        "strings": ("D",),
        "compute": lambda p: sp.Rational(p["D"]) / (sp.Integer(p["r"])
                                                    * sp.Integer(p["N"])),
    },
    "lc_inference": {
        "params": {"rd": r"readings (.+?) mm"},
        "strings": ("rd",),
        "compute": _p01_compute_lc_inference,
    },
    "unit_convert_systems": {
        "params": {"n": r"\$(\d+)\$",
                   "src": r"\$\\text\{([a-z]+)\}\$ expressed",
                   "dst": r"expressed in \$\\text\{([a-z]+)\}\$"},
        "strings": ("src", "dst"),
        "compute": lambda p: sp.Integer(p["n"])
        * _P01_UNIT_FACTORS[(p["src"], p["dst"])],
    },
    "dim_consistency": {
        "params": {},
        "text": True,
        "compute": _p01_compute_dim_consistency,
    },
    "base_vs_derived": {
        "params": {},
        "counts": {"derived": r"\\text\{derived\}"},
        "text": True,
        "compute": lambda p, opts: {
            o["id"] for o in opts
            if o["latex"].replace("$", "").replace("\\text{", "")
            .rstrip("}")
            in (_P01_DERIVED_UNITS if p.get("derived")
                else _P01_BASE_UNITS)},
    },
    "accuracy_precision_scenario": {
        "params": {"T": r"true value is \$(\d+)\$ mm",
                   "lA": r"Instrument \$A\$ has least count \$([\d.]+)\$",
                   "xA": r"Instrument \$A\$.*?mean reading \$([\d.]+)\$",
                   "dA": r"Instrument \$A\$.*?spread \$([\d.]+)\$",
                   "lB": r"; instrument \$B\$ has least count \$([\d.]+)\$",
                   "xB": r"; instrument \$B\$.*?mean reading \$([\d.]+)\$",
                   "dB": r"; instrument \$B\$.*?spread \$([\d.]+)\$"},
        "strings": ("lA", "xA", "dA", "lB", "xB", "dB"),
        "text": True,
        "compute": _p01_compute_accuracy,
    },
    # P02
    "kinematics_final_velocity": {
        "params": {"u": r"\$u=(\d+)", "a": r"\$a=(\d+)", "t": r"\$t=(\d+)"},
        "compute": lambda p: p["u"] + p["a"] * p["t"],
    },
    "kinematics_displacement": {
        "params": {"u": r"\$u=(\d+)", "a": r"\$a=(\d+)", "t": r"\$t=(\d+)"},
        "compute": lambda p: p["u"] * p["t"] + p["a"] * p["t"] ** 2 / 2,
    },
    "kinematics_acceleration": {
        "params": {"v": r"\$v=(\d+)", "u": r"\$u=(\d+)", "t": r"\$t=(\d+)"},
        "compute": lambda p: (p["v"] - p["u"]) / p["t"],
    },
    "kinematics_avg_velocity": {
        "params": {"u": r"\$u=(\d+)", "v": r"\$v=(\d+)"},
        "compute": lambda p: (p["u"] + p["v"]) / 2,
    },
    # P02 Phase 20 — 28 tier-1 PYQ-backed + 4 tier-2 canonical templates.
    "nth_second_displacement": {
        "params": {"u": r"\$u=(\d+)", "a": r"\$a=(\d+)", "n": r"\$n=(\d+)"},
        "compute": lambda p: p["u"] + p["a"] * (2 * p["n"] - 1) / 2,
    },
    "x_of_t_analysis": {
        "params": {"p": r"\$p=(\d+)", "q": r"\$q=(\d+)", "t0": r"t_0=(\d+)"},
        "compute": lambda p: 6 * p["p"] * p["t0"] + 2 * p["q"],
    },
    "turning_point_time": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)"},
        "compute": lambda p: p["b"] / (2 * p["a"]),
    },
    "stopping_distance": {
        "params": {"u": r"\$u=(\d+)", "a": r"\$a=(\d+)"},
        "compute": lambda p: p["u"] ** 2 / (2 * p["a"]),
    },
    "vertical_throw_height": {
        "params": {"u": r"\$u=(\d+)"},
        "compute": lambda p: p["u"] ** 2 / 20,
    },
    "free_fall_speed_height": {
        "params": {"H": r"\$H=(\d+)", "v": r"\$v=(\d+)"},
        "compute": lambda p: p["H"] - p["v"] ** 2 / 20,
    },
    "free_fall_from_carrier": {
        "params": {"vb": r"\$v_b=(\d+)", "h0": r"\$h_0=(\d+)"},
        "compute": lambda p: (p["h0"] + p["vb"] *
                              (p["vb"] + sp.sqrt(p["vb"] ** 2 + 20 * p["h0"])) / 10),
    },
    "relative_velocity_pursuit": {
        "params": {"uA": r"\$u_A=(\d+)", "uB": r"\$u_B=(\d+)", "v": r"\$v=(\d+)"},
        "compute": lambda p: p["uB"] + p["v"] - p["uA"],
    },
    "two_phase_motion": {
        "params": {"a": r"\$a=(\d+)", "t1": r"\$t_1=(\d+)", "t2": r"\$t_2=(\d+)"},
        "compute": lambda p: p["a"] * p["t1"] ** 2 / 2 + p["a"] * p["t1"] * p["t2"],
    },
    "drop_chain_heights": {
        "params": {"H": r"\$H=(\d+)", "dt": r"\\Delta t=([\d.]+)", "m": r"\$m=(\d+)"},
        "compute": lambda p: p["H"] - 5 * (p["m"] - 1) ** 2 * p["dt"] ** 2,
    },
    "river_boat_crossing": {
        "params": {"w": r"\$w=(\d+)", "vr": r"\$v_r=(\d+)", "vb": r"\$v_b=(\d+)"},
        "compute": lambda p: p["vr"] * p["w"] / p["vb"],
    },
    "projectile_height_at_time": {
        "params": {"u": r"\$u=(\d+)", "th": r"\\theta=(\d+)", "t": r"\$t=(\d+)"},
        "compute": lambda p: (p["u"] * sp.sin(sp.pi * p["th"] / 180) * p["t"]
                              - 5 * p["t"] ** 2),
    },
    "projectile_direction_angle": {
        "params": {"u": r"\$u=(\d+)", "th": r"\\theta=(\d+)", "t": r"\$t=(\d+)"},
        "compute": lambda p: ((p["u"] * sp.sin(sp.pi * p["th"] / 180) - 10 * p["t"])
                              / (p["u"] * sp.cos(sp.pi * p["th"] / 180))),
    },
    "projectile_range_ratio": {
        "params": {"t1": r"\\theta_1=(\d+)", "t2": r"\\theta_2=(\d+)"},
        "compute": lambda p: (sp.sin(2 * sp.pi * p["t1"] / 180)
                              / sp.sin(2 * sp.pi * p["t2"] / 180)),
    },
    "projectile_height_ratio": {
        "params": {"t1": r"\\theta_1=(\d+)", "t2": r"\\theta_2=(\d+)"},
        "compute": lambda p: (sp.sin(sp.pi * p["t1"] / 180) ** 2
                              / sp.sin(sp.pi * p["t2"] / 180) ** 2),
    },
    "projectile_same_range_times": {
        "params": {"T1": r"\$T_1=(\d+)", "T2": r"\$T_2=(\d+)"},
        "compute": lambda p: 10 * p["T1"] * p["T2"] / 2,
    },
    "projectile_max_range": {
        "params": {"R": r"\$R=(\d+)"},
        "compute": lambda p: sp.sqrt(10 * p["R"]),
    },
    "projectile_ke_apex": {
        "params": {"K": r"\$K=(\d+)", "th": r"\\theta=(\d+)"},
        "compute": lambda p: p["K"] * sp.cos(sp.pi * p["th"] / 180) ** 2,
    },
    "projectile_incline_range": {
        "params": {"u": r"\$u=(\d+)", "al": r"\\alpha=(\d+)", "be": r"\\beta=(\d+)"},
        "compute": lambda p: (2 * p["u"] * sp.sin(sp.pi * p["al"] / 180)
                              / (10 * sp.cos(sp.pi * p["be"] / 180))),
    },
    "projectile_angular_momentum": {
        "params": {"m": r"\$m=(\d+)", "u": r"\$u=(\d+)", "th": r"\\theta=(\d+)"},
        "compute": lambda p: (p["m"] * p["u"] ** 3
                              * sp.sin(sp.pi * p["th"] / 180) ** 2
                              * sp.cos(sp.pi * p["th"] / 180) / 20),
    },
    "angular_kinematics": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "t": r"\$t=(\d+)"},
        "compute": lambda p: 12 * p["a"] * p["t"] ** 2 - 6 * p["b"] * p["t"],
    },
    "vertical_circle_energy": {
        "params": {"n": r"\$n=(\d+)"},
        "compute": lambda p: 1 + sp.Rational(4, p["n"] ** 2),
    },
    "banked_road_friction": {
        "params": {"r": r"\$r=(\d+)", "v": r"\$v=(\d+)",
                   "tanth": r"\\tan\\theta = ([\d.]+)"},
        "compute": lambda p: ((p["v"] ** 2 - 10 * p["r"] * p["tanth"])
                              / (10 * p["r"] + p["v"] ** 2 * p["tanth"])),
    },
    "drum_wall_friction": {
        "params": {"R": r"\$R=(\d+)", "w": r"\\omega=(\d+)"},
        "compute": lambda p: 10 / (p["w"] ** 2 * p["R"]),
    },
    "turn_pendulum_angle": {
        "params": {"v": r"\$v=(\d+)", "r": r"\$r=(\d+)"},
        "compute": lambda p: p["v"] ** 2 / (10 * p["r"]),
    },
    "velocity_composition_absolute": {
        "params": {"L": r"\$L=(\d+)", "v": r"\$v=(\d+)", "w": r"\\omega=(\d+)"},
        "compute": lambda p: p["v"] + p["w"] * p["L"],
    },
    "v_t_graph_validity": {
        "params": {"n": r"\$n=(\d+)"},
        "text": True,
        "compute": _p02_compute_vt_graph,
    },
    "uniform_motion_concept": {
        "params": {"label": r"state of \$\\text\{([\w \-]+)\}\$"},
        "strings": ("label",),
        "text": True,
        "compute": _p02_compute_uniform_motion,
    },
    "projectile_time_of_flight": {
        "params": {"u": r"\$u=(\d+)", "th": r"\\theta=(\d+)"},
        "compute": lambda p: 2 * p["u"] * sp.sin(sp.pi * p["th"] / 180) / 10,
    },
    "vertical_circle_min_velocity": {
        "params": {"R": r"\$R=([\d.]+)"},
        "compute": lambda p: sp.sqrt(10 * p["R"]),
    },
    "graph_reading_xt_vt": {
        "params": {"v2": r"\$v_2=(\d+)", "t": r"\$t=(\d+)"},
        "compute": lambda p: p["v2"] * p["t"] / 2,
    },
    "horizontal_projectile": {
        "params": {"u": r"\$u=(\d+)", "H": r"\$H=(\d+)"},
        "compute": lambda p: p["u"] * sp.sqrt(p["H"] / 5),
    },
    # P03
    "lnm_net_force": {
        "params": {"m": r"\$m=(\d+)", "a": r"\$a=(\d+)"},
        "compute": lambda p: p["m"] * p["a"],
    },
    "lnm_acceleration": {
        "params": {"F": r"\$F=(\d+)", "m": r"\$m=(\d+)"},
        "compute": lambda p: p["F"] / p["m"],
    },
    "lnm_weight": {
        "params": {"m": r"\$m=(\d+)"},
        "compute": lambda p: p["m"] * 10,
    },
    "lnm_friction": {
        "params": {"mu": r"\\mu=([\d.]+)", "m": r"\$m=(\d+)"},
        "compute": lambda p: p["mu"] * p["m"] * 10,
    },
    # P03 additions — Phase-20 procedural templates (30)
    "force_time_integration": {
        "params": {"m": r"\$m=(\d+)", "F0": r"F\(t\)=(\d+)\+",
                   "c": r"F\(t\)=\d+\+(\d+)t", "T": r"at \$t=(\d+)"},
        "compute": lambda p: (p["F0"] * p["T"] + p["c"] * p["T"] ** 2 / 2) / p["m"],
    },
    "impulse_momentum_change": {
        "params": {"F": r"\$F=(\d+)", "m": r"\$m=(\d+)", "t": r"for \$t=(\d+)"},
        "compute": lambda p: p["F"] * p["t"] / p["m"],
    },
    "tension_string_limit": {
        "params": {"S": r"T_\{max\}=(\d+)", "a": r"\$a=(\d+)"},
        "compute": lambda p: p["S"] / (10 + p["a"]),
    },
    "pulley_atwood": {
        "params": {"m1": r"m_1=(\d+)", "m2": r"m_2=(\d+)"},
        "compute": lambda p: 2 * p["m1"] * p["m2"] * 10 / (p["m1"] + p["m2"]),
    },
    "table_pulley_hanging_mass": {
        "params": {"m1": r"m_1=(\d+)", "m2": r"m_2=(\d+)"},
        "compute": lambda p: p["m2"] * 10 / (p["m1"] + p["m2"]),
    },
    "friction_vertical_plate": {
        "params": {"a": r"\$a=(\d+)"},
        "compute": lambda p: sp.Rational(10, p["a"]),
    },
    "friction_pole_slide": {
        "params": {"m": r"\$m=(\d+)", "F": r"\$F=(\d+)",
                   "mu": r"\\mu=(\d+)"},
        "compute": lambda p: 10 - p["mu"] * p["F"] / p["m"],
    },
    "friction_angle_plane": {
        "params": {"W": r"\$W=(\d+)", "th": r"\\theta=(\d+)"},
        "compute": lambda p: p["W"] * sp.tan(sp.pi * p["th"] / 180),
    },
    "spring_force_amplitude": {
        "params": {"k": r"\$k=(\d+)", "F": r"\$F=(\d+)"},
        "compute": lambda p: p["F"] / p["k"],
    },
    "pseudo_force_utube": {
        "params": {"d": r"\$d=(\d+)", "a": r"\$a=(\d+)"},
        "compute": lambda p: p["d"] * p["a"] / 10,
    },
    "collision_1d_elastic": {
        "params": {"m1": r"m_1=(\d+)", "m2": r"m_2=(\d+)",
                   "u1": r"u_1=(\d+)"},
        "compute": lambda p: 2 * p["m1"] * p["u1"] / (p["m1"] + p["m2"]),
    },
    "inelastic_embedded": {
        "params": {"m": r"\$m=(\d+)", "v": r"\$v=(\d+)", "M": r"\$M=(\d+)"},
        "compute": lambda p: p["m"] * p["v"] / (p["m"] + p["M"]),
    },
    "collision_oblique_2d": {
        "params": {"u": r"\$u=(\d+)", "th": r"\\theta=(\d+)"},
        "compute": lambda p: p["u"] * sp.cos(sp.pi * p["th"] / 180),
    },
    "explosion_momentum": {
        "params": {"m1": r"m_1=(\d+)", "m2": r"m_2=(\d+)",
                   "v1": r"v_1=(\d+)"},
        "compute": lambda p: p["m1"] * p["v1"] / p["m2"],
    },
    "cm_velocity_two_particles": {
        "params": {"m1": r"m_1=(\d+)", "m2": r"m_2=(\d+)",
                   "v1": r"v_1=(\d+)", "v2": r"v_2=(\d+)"},
        "compute": lambda p: (p["m1"] * p["v1"] + p["m2"] * p["v2"])
                             / (p["m1"] + p["m2"]),
    },
    "cm_rod_distribution": {
        "params": {"L": r"\$L=(\d+)", "n": r"\$n=(\d+)"},
        "compute": lambda p: p["L"] * (p["n"] + 1) / (p["n"] + 2),
    },
    "angular_momentum_magnitude": {
        "params": {"m": r"\$m=(\d+)", "v": r"\$v=(\d+)", "r": r"\$r=(\d+)",
                   "th": r"\\theta=(\d+)"},
        "compute": lambda p: p["m"] * p["v"] * p["r"] * sp.sin(sp.pi * p["th"] / 180),
    },
    "moment_of_inertia": {
        "params": {"M": r"\$M=(\d+)", "R": r"\$R=(\d+)",
                   "shape": r"is a (.+?)\."},
        "strings": ["shape"],
        "compute": lambda p: ({
            "thin circular ring about its central axis": sp.Integer(1),
            "uniform circular disc about its central axis": sp.Rational(1, 2),
            "solid sphere about any diameter": sp.Rational(2, 5),
            "thin hollow sphere about any diameter": sp.Rational(2, 3),
            "uniform rod about an axis through one end perpendicular to it":
                sp.Rational(1, 3),
            "uniform rod about an axis through its centre perpendicular to it":
                sp.Rational(1, 12),
        }[p["shape"]]) * p["M"] * p["R"] ** 2,
    },
    "net_force_from_motion": {
        "params": {"m": r"\$m=(\d+)", "p": r"x = (\d+)t\^2",
                   "q": r"t\^2 \+ (\d+)t"},
        "compute": lambda p: 2 * p["m"] * p["p"],
    },
    "pendulum_energy_max": {
        "params": {"h": r"\$h=([\d.]+)"},
        "compute": lambda p: sp.sqrt(2 * 10 * p["h"]),
    },
    "pendulum_period_ratio": {
        "params": {"L1": r"L_1=(\d+)", "L2": r"L_2=(\d+)"},
        "compute": lambda p: sp.sqrt(p["L1"] / p["L2"]),
    },
        "resultant_two_forces": {
        "params": {"F1": r"F_1=(\d+)", "F2": r"F_2=(\d+)"},
        "compute": lambda p: sp.sqrt(p["F1"] ** 2 + p["F2"] ** 2),
    },
    "rolling_energy": {
        "params": {"m": r"\$m=(\d+)", "v": r"\$v=(\d+)",
                   "body": r"A (.+?) of mass"},
        "strings": ["body"],
        "compute": lambda p: ({
            "solid sphere": sp.Rational(7, 10),
            "uniform disc": sp.Rational(3, 4),
            "thin hollow sphere": sp.Rational(5, 6),
        }[p["body"]]) * p["m"] * p["v"] ** 2,
    },
    "shm_energy_fraction": {
        "params": {"A": r"\$A=(\d+)", "x": r"\$x=(\d+)"},
        "compute": lambda p: 1 - p["x"] ** 2 / p["A"] ** 2,
    },
    "shm_phase_velocity": {
        "params": {"dx": r"\\Delta x = (\d+)", "dv": r"\\Delta v = (\d+)"},
        "compute": lambda p: 2 * sp.pi * p["dx"] / p["dv"],
    },
    "shm_superposition": {
        "params": {"A1": r"A_1=(\d+)", "A2": r"A_2=(\d+)"},
        "compute": lambda p: sp.sqrt(p["A1"] ** 2 + p["A2"] ** 2
                                     + p["A1"] * p["A2"]),
    },
        "table_friction_pulley": {
        "params": {"m1": r"m_1=(\d+)", "m2": r"m_2=(\d+)",
                   "mu_n": r"\\mu=\\frac\{(\d+)\}",
                   "mu_d": r"\\mu=\\frac\{\d+\}\{(\d+)\}"},
        "compute": lambda p: (p["m2"] - sp.Rational(p["mu_n"], p["mu_d"])
                              * p["m1"]) * 10 / (p["m1"] + p["m2"]),
    },
            "torque_angular_acceleration": {
        "params": {"F": r"\$F=(\d+)", "R": r"radius \$R=(\d+)",
                   "M": r"\$M=(\d+)", "shape": r"of a (.+?) of mass"},
        "strings": ["shape"],
        "compute": lambda p: p["F"] * p["R"] / ({
            "solid sphere": sp.Rational(2, 5),
            "hollow sphere": sp.Rational(2, 3),
            "rod about its end": sp.Rational(1, 3),
            "uniform rod about its centre": sp.Rational(1, 12),
        }[p["shape"]] * p["M"] * p["R"] ** 2),
    },
    "incline_friction_acceleration": {
        "params": {"sin_t": r"\\sin\\theta=([\d.]+)",
                   "cos_t": r"\\cos\\theta=([\d.]+)",
                   "mu_n": r"\\mu=\\frac\{(\d+)\}",
                   "mu_d": r"\\mu=\\frac\{\d+\}\{(\d+)\}"},
        "compute": lambda p: 10 * (p["sin_t"]
                                   - sp.Rational(p["mu_n"], p["mu_d"])
                                   * p["cos_t"]),
    },
    "constraint_movable_pulley": {
        "params": {"m": r"\$m=(\d+)", "F": r"\$F=(\d+)"},
        "compute": lambda p: 2 * p["F"] / p["m"] - 10,
    },
    # P04
    "wpe_work": {
        "params": {"F": r"\$F=(\d+)", "d": r"\$d=(\d+)"},
        "compute": lambda p: p["F"] * p["d"],
    },
    "wpe_kinetic": {
        "params": {"m": r"\$m=(\d+)", "v": r"\$v=(\d+)"},
        "compute": lambda p: p["m"] * p["v"] ** 2 / 2,
    },
    "wpe_power": {
        "params": {"W": r"\$W=(\d+)", "t": r"\$t=(\d+)"},
        "compute": lambda p: p["W"] / p["t"],
    },
    "wpe_potential": {
        "params": {"m": r"\$m=(\d+)", "h": r"\$h=(\d+)"},
        "compute": lambda p: p["m"] * 10 * p["h"],
    },
    # Phase-20 P04 additions — 31 Work/Power/Energy SPECs
    "angled_force_work": {
        "params": {"F": r"\$F=(\d+)", "d": r"\$d=(\d+)", "th": r"\\theta=(\d+)"},
        "compute": lambda p: p["F"] * p["d"] * sp.cos(sp.pi * p["th"] / 180),
    },
    "bounce_height_after_n": {
        "params": {"h0": r"h_0=(\d+)", "e": r"\$e=(\d+/\d+)", "n": r"\$n=(\d+)"},
        "compute": lambda p: p["h0"] * p["e"] ** (2 * p["n"]),
    },
    "bounce_total_distance": {
        "params": {"h": r"\$h=(\d+)", "e": r"\$e=(\d+/\d+)"},
        "compute": lambda p: p["h"] * (1 + p["e"] ** 2) / (1 - p["e"] ** 2),
    },
    "bullet_penetration_extra": {
        "params": {"s": r"\$s=(\d+)"},
        "compute": lambda p: 4 * p["s"] / 5,
    },
    "chain_table_work": {
        "params": {"mh": r"m_h=(\d+)", "L": r"\$L=(\d+)"},
        "compute": lambda p: p["mh"] * 10 * p["L"] / 2,
    },
    "constant_power_speed": {
        "params": {"P": r"\$P=(\d+)", "t": r"\$t=(\d+)", "m": r"\$m=(\d+)"},
        "compute": lambda p: sp.sqrt(2 * p["P"] * p["t"] / p["m"]),
    },
    "conservative_work_potential_diff": {
        "params": {"Ui": r"U_i=(\d+)", "Uf": r"U_f=(\d+)"},
        "compute": lambda p: p["Ui"] - p["Uf"],
    },
    "drag_work_drop": {
        "params": {"m": r"\$m=(\d+)", "H": r"\$H=(\d+)", "v": r"\$v=(\d+)"},
        "compute": lambda p: p["m"] * p["v"] ** 2 / 2 - p["m"] * 10 * p["H"],
    },
    "drilling_power_heating": {
        "params": {"P": r"\$P=(\d+)", "t": r"\$t=(\d+)", "M": r"\$M=(\d+)", "s": r"\$s=(\d+)", "eta": r"\\eta=(\d+)"},
        "compute": lambda p: p["eta"] * p["P"] * p["t"] / (100 * p["M"] * p["s"]),
    },
    "equal_momentum_ke_ratio": {
        "params": {"m1": r"m_1=(\d+)", "m2": r"m_2=(\d+)"},
        "compute": lambda p: p["m2"] / p["m1"],
    },
    "fall_speed_height": {
        "params": {"S": r"\$S=(\d+)", "h": r"\$h=(\d+)"},
        "compute": lambda p: sp.sqrt(20 * (p["S"] - p["h"])),
    },
    "friction_work_distance": {
        "params": {"m": r"\$m=(\d+)", "mu": r"\\mu=(\d+/\d+|\d+\.\d+)", "s": r"\$s=(\d+)"},
        "compute": lambda p: p["mu"] * p["m"] * 10 * p["s"],
    },
    "groove_restitution_interval": {
        "params": {"t": r"\$t=(\d+)", "e": r"\$e=(\d+/\d+)"},
        "compute": lambda p: p["t"] / p["e"],
    },
    "incline_friction_work": {
        "params": {"m": r"\$m=(\d+)", "s": r"\$s=(\d+)", "th": r"\\theta=(\d+)", "mu": r"\\mu=(\d+/\d+|\d+\.\d+)"},
        "compute": lambda p: p["mu"] * p["m"] * 10 * sp.cos(sp.pi * p["th"] / 180) * p["s"],
    },
    "ke_gain_percent": {
        "params": {"q": r"\$q=(\d+)"},
        "compute": lambda p: ((1 + p["q"] / 100) ** 2 - 1) * 100,
    },
    "ke_pe_ratio_height": {
        "params": {"S": r"\$S=(\d+)", "r": r"\$r=(\d+)"},
        "compute": lambda p: p["S"] / (p["r"] + 1),
    },
    "linear_force_rest_distance": {
        "params": {"A": r"\$A=(\d+)", "B": r"\$B=(\d+)"},
        "compute": lambda p: 2 * p["A"] / p["B"],
    },
    "momentum_ke_value": {
        "params": {"m": r"\$m=(\d+)", "p": r"\$p=(\d+)"},
        "compute": lambda p: p["p"] ** 2 / (2 * p["m"]),
    },
    "pendulum_max_ke": {
        "params": {"l": r"\$l=(\d+)", "m": r"\$m=(\d+)", "th": r"\\theta=(\d+)"},
        "compute": lambda p: p["m"] * 10 * p["l"] * (1 - sp.cos(sp.pi * p["th"] / 180)),
    },
    "poly_force_work": {
        "params": {"al": r"\\alpha=(\d+)", "be": r"\\beta=(\d+)", "L": r"\$L=(\d+)"},
        "compute": lambda p: p["al"] * p["L"] + p["be"] * p["L"] ** 3 / 3,
    },
    "potential_gradient_force": {
        "params": {"a": r"\$a=(-?\d+)", "b": r"\$b=(-?\d+)", "x0": r"x_0=(\d+)"},
        "compute": lambda p: -(2 * p["a"] * p["x0"] + p["b"]),
    },
    "sand_penetration_force": {
        "params": {"m": r"\$m=(\d+)", "h": r"\$h=(\d+)", "D": r"\$s=(\d+)"},
        "compute": lambda p: 10 * p["m"] * (p["h"] + p["D"] / 100) / (p["D"] / 100),
    },
    "spring_constant_force_max": {
        "params": {"k": r"\$k=(\d+)", "F": r"\$F=(\d+)"},
        "compute": lambda p: 2 * p["F"] / p["k"],
    },
    "spring_potential_energy": {
        "params": {"k": r"\$k=(\d+)", "x": r"\$x=(\d+\.\d+)"},
        "compute": lambda p: p["k"] * p["x"] ** 2 / 2,
    },
    "spring_release_speed": {
        "params": {"m": r"\$m=(\d+)", "k": r"\$k=(\d+)", "x": r"\$x=(\d+\.\d+)"},
        "compute": lambda p: p["x"] * sp.sqrt(p["k"] / p["m"]),
    },
    "time_force_power": {
        "params": {"m": r"\$m=(\d+)", "a": r"F_x=(\d+)t", "b": r"F_y=(\d+)t\^2", "T": r"\$T=(\d+)"},
        "compute": lambda p: p["a"] * p["T"] * (p["a"] * p["T"] ** 2 / (2 * p["m"])) + p["b"] * p["T"] ** 2 * (p["b"] * p["T"] ** 3 / (3 * p["m"])),
    },
    "v_of_x_work": {
        "params": {"m": r"\$m=(\d+)", "coef": r"\$v=(\d+)x\^2", "xf": r"x_f=(\d+)"},
        "compute": lambda p: p["m"] * (p["coef"] * p["xf"] ** 2) ** 2 / 2,
    },
    "vector_force_work": {
        "params": {"Fx": r"F_x=(-?\d+)", "Fy": r"F_y=(-?\d+)", "x1": r"x_1=(-?\d+)", "y1": r"y_1=(-?\d+)", "x2": r"x_2=(-?\d+)", "y2": r"y_2=(-?\d+)"},
        "compute": lambda p: p["Fx"] * (p["x2"] - p["x1"]) + p["Fy"] * (p["y2"] - p["y1"]),
    },
    "vertical_loop_bottom_speed": {
        "params": {"R": r"\$R=(\d+\.\d+)"},
        "compute": lambda p: sp.sqrt(50 * p["R"]),
    },
    "work_energy_x_of_t": {
        "params": {"m": r"\$m=(\d+)", "al": r"\\alpha=(\d+)", "be": r"\\beta=(\d+)", "t1": r"t_1=(\d+)", "t2": r"t_2=(\d+)"},
        "compute": lambda p: p["m"] * ((2 * p["al"] * p["t2"] + p["be"]) ** 2 - (2 * p["al"] * p["t1"] + p["be"]) ** 2) / 2,
    },
    "zero_work_coefficient": {
        "params": {"Fx": r"F_x=(-?\d+)", "Fz": r"F_z=(-?\d+)", "dx": r"d_x=(-?\d+)", "dy": r"d_y=(-?\d+)", "dz": r"d_z=(-?\d+)"},
        "compute": lambda p: -(p["Fx"] * p["dx"] + p["Fz"] * p["dz"]) / p["dy"],
    },
    "inverse_force_work": {
        "params": {"m": r"\$m=(\d+)", "v": r"\$v=(\d+)", "k": r"\$k=([0-9]+(?:\.[0-9]+)?)", "x1": r"x_1=(\d+)", "x2": r"x_2=(\d+)", "L": r"\\ln\(x_2/x_1\)=([0-9]+(?:\.[0-9]+)?)"},
        "compute": lambda p: p["m"] * p["v"] ** 2 / 2 - sp.Rational(str(p["k"])) * sp.Rational(str(p["L"])),
    },
    # P05
    "grav_force": {
        "params": {"GM": r"\$GM=(\d+)", "m": r"\$m=(\d+)", "r": r"\$r=(\d+)"},
        "compute": lambda p: sp.Rational(p["GM"] * p["m"], p["r"] ** 2),
    },
    "grav_accel": {
        "params": {"GM": r"\$GM=(\d+)", "r": r"\$r=(\d+)"},
        "compute": lambda p: sp.Rational(p["GM"], p["r"] ** 2),
    },
    "grav_escape": {
        "params": {"GM": r"\$GM=(\d+)", "r": r"\$r=(\d+)"},
        "compute": lambda p: sp.sqrt(2 * p["GM"] / p["r"]),
    },
    "grav_period": {
        "params": {"GM": r"\$GM=(\d+)", "r": r"\$r=(\d+)"},
        "compute": lambda p: 2 * sp.pi * sp.sqrt(p["r"] ** 3 / p["GM"]),
    },
    "escape_velocity_planet_scale": {
        "params": {"vA": r"v_A=(\d+)", "mn": r"M_B/M_A=(\d+)", "md": r"M_B/M_A=\d+/(\d+)", "rn": r"R_B/R_A=(\d+)", "rd": r"R_B/R_A=\d+/(\d+)"},
        "compute": lambda p: p["vA"] * sp.sqrt(sp.Rational(p["mn"] * p["rd"], p["md"] * p["rn"])),
    },
    "escape_velocity_density_scale": {
        "params": {"vA": r"v_A=(\d+)", "rn": r"R_B/R_A=(\d+)", "rd": r"R_B/R_A=\d+/(\d+)", "dn": r"\\rho_B/\\rho_A=(\d+)", "dd": r"\\rho_B/\\rho_A=\d+/(\d+)"},
        "compute": lambda p: p["vA"] * sp.Rational(p["rn"], p["rd"]) * sp.sqrt(sp.Rational(p["dn"], p["dd"])),
    },
    "delta_u_height": {
        "params": {"m": r"\$m=(\d+)", "R": r"\$R=(\d+)", "g": r"\$g=(\d+)", "h": r"\$h=(\d+)"},
        "compute": lambda p: sp.Rational(p["m"] * p["g"] * p["R"] * p["h"], p["R"] + p["h"]),
    },
    "g_percent_depth_height": {
        "params": {"d": r"\$(\d+)\\,\\text\{km\}\$ below", "h": r"\$(\d+)\\,\\text\{km\}\$ above", "R": r"\$R=(\d+)"},
        "compute": lambda p: sp.Rational(100 * (2 * p["h"] + p["d"]), p["R"]),
    },
    "orbit_transfer_energy": {
        "params": {"m": r"\$m=(\d+)", "r1": r"r_1=(\d+)", "GM": r"\$GM=(\d+)", "r2": r"r_2=(\d+)"},
        "compute": lambda p: sp.Rational(p["GM"] * p["m"], 2) * (sp.Rational(1, p["r1"]) - sp.Rational(1, p["r2"])),
    },
    "kepler_period_ratio_stars": {
        "params": {"mn": r"M_2/M_1=(\d+)", "md": r"M_2/M_1=\d+/(\d+)", "rn": r"r_2/r_1=(\d+)", "rd": r"r_2/r_1=\d+/(\d+)"},
        "compute": lambda p: sp.sqrt(sp.Rational(p["rn"] ** 3 * p["md"], p["rd"] ** 3 * p["mn"])),
    },
    "height_for_g_fraction": {
        "params": {"R": r"\$R=(\d+)", "k": r"\$g/(\d+)"},
        "compute": lambda p: p["R"] * (sp.sqrt(p["k"]) - 1),
    },
    "kepler_period_scale": {
        "params": {"T1": r"T_1=(\d+)", "rn": r"r_2/r_1=(\d+)", "rd": r"r_2/r_1=\d+/(\d+)"},
        "compute": lambda p: p["T1"] * sp.Rational(p["rn"], p["rd"]) ** sp.Rational(3, 2),
    },
    "period_percent_increase": {
        "params": {"p": r"radius \$(\d+)\\%"},
        "compute": lambda p: sp.Rational(3 * p["p"], 2),
    },
    "escape_energy_infinity": {
        "params": {"m": r"\$m=(\d+)", "R": r"\$R=(\d+)", "g": r"\$g=(\d+)"},
        "compute": lambda p: p["m"] * p["g"] * p["R"],
    },
    "orbital_angular_momentum": {
        "params": {"m": r"\$m=(\d+)", "r": r"\$r=(\d+)", "GM": r"\$GM=(\d+)"},
        "compute": lambda p: p["m"] * sp.sqrt(p["GM"] * p["r"]),
    },
    "g_scale_mass_radius": {
        "params": {"g": r"g_1=(\d+)", "mn": r"M_2/M_1=(\d+)", "md": r"M_2/M_1=\d+/(\d+)", "rn": r"R_2/R_1=(\d+)", "rd": r"R_2/R_1=\d+/(\d+)"},
        "compute": lambda p: sp.Rational(p["g"] * p["mn"] * p["rd"] ** 2, p["md"] * p["rn"] ** 2),
    },
    "satellite_ke_gR": {
        "params": {"m": r"\$m=(\d+)", "r": r"\$r=(\d+)", "R": r"\$R=(\d+)", "g": r"\$g=(\d+)"},
        "compute": lambda p: sp.Rational(p["m"] * p["g"] * p["R"] ** 2, 2 * p["r"]),
    },
    "collapse_time_scale": {
        "params": {"t1": r"t_1=(\d+)", "an": r"a_2/a_1=(\d+)", "ad": r"a_2/a_1=\d+/(\d+)", "mn": r"m_2/m_1=(\d+)", "md": r"m_2/m_1=\d+/(\d+)"},
        "compute": lambda p: p["t1"] * sp.sqrt(sp.Rational(p["an"] ** 3 * p["md"], p["ad"] ** 3 * p["mn"])),
    },
    "escape_speed_at_height": {
        "params": {"n": r"\$h=(\d+)R", "R": r"\$R=(\d+)", "g": r"\$g=(\d+)"},
        "compute": lambda p: sp.sqrt(sp.Rational(2 * p["g"] * p["R"], p["n"] + 1)),
    },
    "orbital_angular_momentum_ratio": {
        "params": {"mn": r"m_B/m_A=(\d+)", "md": r"m_B/m_A=\d+/(\d+)", "rn": r"r_B/r_A=(\d+)", "rd": r"r_B/r_A=\d+/(\d+)"},
        "compute": lambda p: sp.Rational(p["mn"], p["md"]) * sp.sqrt(sp.Rational(p["rn"], p["rd"])),
    },
    "modified_force_period_exponent": {
        "params": {"pn": r"R\^\{-(\d+)/", "pd": r"R\^\{-\d+/(\d+)"},
        "compute": lambda p: sp.Rational(p["pn"], p["pd"]) + 1,
    },
    "seconds_pendulum_height": {
        "params": {"k": r"\$g=(\d+)\\pi", "n": r"\$h=(\d+)R"},
        "compute": lambda p: sp.Rational(p["k"], (p["n"] + 1) ** 2),
    },
    "g_at_height_fraction": {
        "params": {"g": r"planet is \$(\d+)", "n": r"\$h=(\d+)R"},
        "compute": lambda p: sp.Rational(p["g"], (p["n"] + 1) ** 2),
    },
    "weight_on_planet": {
        "params": {"W": r"\$W=(\d+)", "gd": r"=(\d+)/\d+\$, its weight", "gn": r"=\d+/(\d+)\$, its weight"},
        "compute": lambda p: sp.Rational(p["W"] * p["gd"], p["gn"]),
    },
    "orbital_speed_surface": {
        "params": {"g": r"\$g=(\d+)", "R": r"\$R=(\d+)"},
        "compute": lambda p: sp.sqrt(sp.Rational(p["g"] * p["R"] * 1000)) / 1000,
    },
    "near_surface_period": {
        "params": {"R": r"\$R=(\d+)", "g": r"\$g=(\d+)"},
        "compute": lambda p: 2 * sp.pi * sp.sqrt(sp.Rational(p["R"], p["g"])),
    },
    "density_period_ratio": {
        "params": {"T1": r"T_1=(\d+)", "T2": r"T_2=(\d+)"},
        "compute": lambda p: sp.Rational(p["T1"] ** 2, p["T2"] ** 2),
    },
    "satellite_energy_relation": {
        "params": {"E0": r"E_0=(-?\d+)"},
        "compute": lambda p: 2 * p["E0"],
    },
    "perihelion_speed_ratio": {
        "params": {"rp": r"r_p=(\d+)", "vp": r"v_p=(\d+)", "ra": r"r_a=(\d+)"},
        "compute": lambda p: sp.Rational(p["vp"] * p["rp"], p["ra"]),
    },
    "two_mass_potential": {
        "params": {"a": r"\$a=(\d+)", "GM": r"GM=(\d+)", "x": r"\$x=(\d+)"},
        "compute": lambda p: sp.Rational(-2 * p["GM"]) / sp.sqrt(p["x"] ** 2 + p["a"] ** 2),
    },
    "rotation_weightlessness_omega": {
        "params": {"R": r"\$R=(\d+)", "g": r"\$g=(\d+)"},
        "compute": lambda p: sp.sqrt(sp.Rational(p["g"], p["R"])),
    },
    "g_depth_value": {
        "params": {"g": r"\$g=(\d+)", "R": r"\$R=(\d+)", "d": r"\$d=(\d+)"},
        "compute": lambda p: p["g"] * (1 - sp.Rational(p["d"], p["R"])),
    },
    "relative_angular_velocity": {
        "params": {"T1": r"T_1=(\d+)", "T2": r"T_2=(\d+)"},
        "compute": lambda p: 2 * sp.pi * abs(sp.Rational(1, p["T1"]) - sp.Rational(1, p["T2"])),
    },
    "height_for_g_percent_change": {
        "params": {"pp": r"about \$(\d+)\\%", "R": r"\$R=(\d+)"},
        "compute": lambda p: sp.Rational(p["pp"] * p["R"], 200),
    },
    "binding_energy_satellite": {
        "params": {"m": r"\$m=(\d+)", "r": r"\$r=(\d+)", "GM": r"\$GM=(\d+)"},
        "compute": lambda p: sp.Rational(p["GM"] * p["m"], 2 * p["r"]),
    },
    "orbital_speed_at_height": {
        "params": {"r": r"\$r=(\d+)", "GM": r"\$GM=(\d+)"},
        "compute": lambda p: sp.sqrt(sp.Rational(p["GM"], p["r"])),
    },
    "work_infinity_centre": {
        "params": {"m": r"\$m=(\d+)", "R": r"\$R=(\d+)", "g": r"\$g=(\d+)"},
        "compute": lambda p: sp.Rational(-3 * p["m"] * p["g"] * p["R"], 2),
    },
    "escape_velocity_density_ordering": {
        "params": {"R1": r"R_A=(\d+)", "v1": r"v_A=(\d+)", "R2": r"R_B=(\d+)"},
        "compute": lambda p: sp.Rational(p["v1"] * p["R2"], p["R1"]),
    },
    "triangle_rearrangement_work": {
        "params": {"m1": r"m_1=(\d+)", "m2": r"m_2=(\d+)", "m3": r"m_3=(\d+)", "a1": r"a_1=(\d+)", "a2": r"a_2=(\d+)", "G": r"\$G=(\d+)"},
        "compute": lambda p: p["G"] * (p["m1"] * p["m2"] + p["m2"] * p["m3"] + p["m3"] * p["m1"]) * (sp.Rational(1, p["a1"]) - sp.Rational(1, p["a2"])),
    },
    # P06
    "elas_hooke_force": {
        "params": {"Y": r"\$Y=(\d+)", "A": r"\$A=(\d+)", "L0": r"\$L_0=(\d+)", "delta": r"\\Delta L=(\d+)"},
        "compute": lambda p: sp.Rational(p["Y"] * p["A"] * p["delta"], p["L0"]),
    },
    "elas_young": {
        "params": {"F": r"\$F=(\d+)", "L0": r"\$L_0=(\d+)", "A": r"\$A=(\d+)", "delta": r"\\Delta L=(\d+)"},
        "compute": lambda p: sp.Rational(p["F"] * p["L0"], p["A"] * p["delta"]),
    },
    "elas_stress": {
        "params": {"F": r"\$F=(\d+)", "A": r"\$A=(\d+)"},
        "compute": lambda p: sp.Rational(p["F"], p["A"]),
    },
    "elas_strain": {
        "params": {"L0": r"\$L_0=(\d+)", "delta": r"\\Delta L=(\d+)"},
        "compute": lambda p: sp.Rational(p["delta"], p["L0"]),
    },
    # Phase-20 P06 · Elasticity new templates (all Category-I numeric)
    "poisson_volume_strain": {
        "params": {"pL": r"increases by \$([\d.]+)", "pV": r"decreases by \$([\d.]+)"},
        "compute": lambda p: (1 - p["pV"] / p["pL"]) / 2,
    },
    "poisson_diameter_strain": {
        "params": {"L": r"\$L=([\d.]+)", "dL": r"\\Delta L=([\d.]+)", "d": r"\$d=([\d.]+)", "dd": r"\\Delta d=([\d.]+)"},
        "compute": lambda p: (p["dd"] / p["d"]) / (p["dL"] / p["L"]),
    },
    "elastic_moduli_relation": {
        "params": {"n": r"is \$([\d.]+)\$ times"},
        "compute": lambda p: p["n"] / 2 - 1,
    },
    "elastic_stress_from_strain": {
        "params": {"Ym": r"Y=([\d.]+)\\times10", "Ye": r"Y=[\d.]+\\times10\^\{(\d+)\}", "eps": r"strain of \$([\d.]+)\$"},
        "compute": lambda p: p["Ym"] * 10 ** (p["Ye"] - 8) * p["eps"],
    },
    "wire_breaking_min_length": {
        "params": {"Sm": r"S=([\d.]+)\\times10", "Se": r"S=[\d.]+\\times10\^\{(\d+)\}", "rho": r"\\rho=(\d+)"},
        "compute": lambda p: p["Sm"] * 10 ** p["Se"] / (p["rho"] * 10),
    },
    "thermal_tension_ratio": {
        "params": {"t0": r"t_0=(-?\d+)", "t1": r"t_1=(-?\d+)", "r": r"to \$([\d.]+)T\$"},
        "compute": lambda p: p["t0"] - p["r"] * (p["t0"] - p["t1"]),
    },
    "bulk_pressure_for_percent": {
        "params": {"pct": r"by \$([\d.]+)\\%", "Bm": r"B=([\d.]+)\\times10", "Be": r"B=[\d.]+\\times10\^\{(\d+)\}"},
        "compute": lambda p: p["Bm"] * 10 ** (p["Be"] - 5) * p["pct"] / 100,
    },
    "bulk_percent_decrease": {
        "params": {"dPm": r"\\Delta P=([\d.]+)\\times10", "dPe": r"\\Delta P=[\d.]+\\times10\^\{(\d+)\}", "Bm": r"B=([\d.]+)\\times10", "Be": r"B=[\d.]+\\times10\^\{(\d+)\}"},
        "compute": lambda p: p["dPm"] / p["Bm"] * 10 ** (p["dPe"] - p["Be"]) * 100,
    },
    "young_intrinsic_dimensions": {
        "params": {"Ym": r"Y=([\d.]+)\\times10", "Ye": r"Y=[\d.]+\\times10\^\{(\d+)\}", "a": r"radius is made \$(\d+)\$", "b": r"length is made \$(\d+)\$"},
        "compute": lambda p: p["Ym"] * 10 ** (p["Ye"] - 11),
    },
    "series_equal_elongation": {
        "params": {"a1": r"Y_A/Y_B=(\d+)/", "a2": r"Y_A/Y_B=\d+/(\d+)", "LA": r"L_A=([\d.]+)"},
        "compute": lambda p: p["LA"] * p["a2"] / p["a1"],
    },
    "elastic_energy_stretched": {
        "params": {"L": r"length \$(\d+)\$ m", "dLmm": r"stretched by \$([\d.]+)\$", "Ym": r"Y=([\d.]+)\\times10", "Ye": r"Y=[\d.]+\\times10\^\{(\d+)\}", "V6": r"volume of the wire is \$(\d+)\\times10"},
        "compute": lambda p: sp.Rational(1, 2) * p["Ym"] * 10 ** p["Ye"] * (p["dLmm"] / (1000 * p["L"])) ** 2 * p["V6"] * sp.Rational(1, 10 ** 6),
    },
    "gas_compression_work": {
        "params": {"Bm": r"B=(\d+)\\times10", "Be": r"B=\d+\\times10\^\{(\d+)\}", "V0": r"V_0=(\d+)", "k": r"V_0/(\d+)"},
        "compute": lambda p: p["Bm"] * 10 ** p["Be"] * p["V0"] * sp.Rational(1, 1000) * sp.log(p["k"]),
    },
    "same_extension_young_ratio": {
        "params": {"LA": r"L_A=([\d.]+)", "LB": r"L_B=([\d.]+)", "AA": r"A_A=([\d.]+)", "AB": r"A_B=([\d.]+)"},
        "compute": lambda p: 3 * (p["LA"] / p["AA"]) / (p["LB"] / p["AB"]),
    },
    "stacked_strings_ratio": {
        "params": {"lr": r"L_A/L_B=([\d.]+)", "yr": r"Y_A/Y_B=([\d.]+)"},
        "compute": lambda p: 3 * p["lr"] / (2 * p["yr"]),
    },
    "series_strings_extension": {
        "params": {"LA": r"L_A=([\d.]+)", "YAm": r"Y_A=([\d.]+)\\times10\^\{10\}", "fL": r"whose length is \$(\d+)\$", "fY": r"Young's modulus is \$(\d+)\$", "r": r"radius \$r=([\d.]+)\$", "m": r"mass \$m=([\d.]+)\$"},
        "compute": _p06_series_strings_mm,
    },
    "lift_max_acceleration": {
        "params": {"s8": r"(\d+)\\times10\^8", "r": r"\$r=(\d+)\$ mm", "M": r"\$M=(\d+)\$"},
        "compute": lambda p: p["s8"] * 10 ** 8 * sp.Rational(314, 100) * (p["r"] / 1000) ** 2 / p["M"] - 10,
    },
    "shear_cube_displacement": {
        "params": {"s": r"side length \$(\d+)\$", "em": r"rigidity \$([\d.]+)\\times10", "ee": r"rigidity \$[\d.]+\\times10\^\{(\d+)\}", "F": r"force of \$(\d+)\$"},
        "compute": lambda p: p["F"] / ((p["em"] * 10 ** p["ee"]) * (p["s"] / 100)) * 1000,
    },
    "sea_depth_compression": {
        "params": {"h": r"depth of \$(\d+)\$ m", "Bm": r"B=([\d.]+)\\times10", "Be": r"B=[\d.]+\\times10\^\{(\d+)\}", "rho": r"\\rho=(\d+)", "g": r"\$g=(\d+)\$ m/s"},
        "compute": lambda p: p["rho"] * p["g"] * p["h"] / (p["Bm"] * 10 ** p["Be"]) * 100,
    },
    "equal_force_elongation_ratio": {
        "params": {"a1": r"L_A/L_B=(\d+)/", "a2": r"L_A/L_B=\d+/(\d+)", "c1": r"d_A/d_B=(\d+)/", "c2": r"d_A/d_B=\d+/(\d+)"},
        "compute": lambda p: sp.Rational(p["a1"], p["a2"]) * (sp.Rational(p["c2"], p["c1"])) ** 2,
    },
    "young_modulus_experiment": {
        "params": {"L": r"A \$(\d+)\$ m long", "r": r"radius \$(\d+)\$ mm", "dL": r"extension of \$([\d.]+)\$ mm", "m": r"mass of \$(\d+)\$ kg"},
        "compute": lambda p: 3 * p["m"] * p["L"] / (100 * p["r"] ** 2 * p["dL"]),
    },
    "elastic_energy_density": {
        "params": {"Ym": r"Y=([\d.]+)\\times10", "Ye": r"Y=[\d.]+\\times10\^\{(\d+)\}", "epsT": r"strain for the wire is \$([\d.]+)\$", "nu": r"Poisson ratio is \$([\d.]+)\$"},
        "compute": lambda p: p["Ym"] * 10 ** (p["Ye"] - 5) * (p["epsT"] / p["nu"]) ** 2 / 2,
    },
    "bulk_initial_volume": {
        "params": {"pi": r"kept at \$(\d+)\$ atm", "pf": r"compressed to \$(\d+)\$ atm", "dV": r"change of volume of \$([\d.]+)\$ cm", "Bg": r"is \$([\d.]+)\$ GPa"},
        "compute": lambda p: p["Bg"] * 10 * p["dV"] / (p["pf"] - p["pi"]),
    },
    "shear_angle_rod": {
        "params": {"r": r"radius \$(\d+)\$ cm", "Fm": r"force of \$([\d.]+)\\times10", "Fe": r"force of \$[\d.]+\\times10\^\{(\d+)\}", "em": r"\\eta=([\d.]+)\\times10", "ee": r"\\eta=[\d.]+\\times10\^\{(\d+)\}"},
        "compute": lambda p: 1 / ((p["em"] * 10 ** p["ee"] * (p["r"] / 100) ** 2 / (p["Fm"] * 10 ** p["Fe"])) * sp.pi),
    },
    "shear_slab_moduli": {
        "params": {"s": r"d_2=(\d+)d_1", "t": r"\\theta_2=([\d.]+)\\theta_1", "e1": r"\\eta_1=([\d.]+)"},
        "compute": lambda p: p["e1"] / (p["s"] * p["t"]),
    },
    "hooke_natural_length": {
        "params": {"l1": r"l_1=([\d.]+)", "T1": r"T_1=([\d.]+)", "l2": r"l_2=([\d.]+)", "T2": r"T_2=([\d.]+)"},
        "compute": lambda p: (p["T2"] * p["l1"] - p["T1"] * p["l2"]) / (p["T2"] - p["T1"]),
    },
    "wire_stress_height_fraction": {
        "params": {"fn": r"\\dfrac\{(\d+)\}", "fd": r"\\dfrac\{\d+\}\{(\d+)\}"},
        "compute": lambda p: 1 - sp.Rational(p["fn"], p["fd"]),
    },
    "bulk_volume_contraction": {
        "params": {"edge": r"edge length \$(\d+)\$", "Pm": r"pressure of \$([\d.]+)\\times10", "Pe": r"pressure of \$[\d.]+\\times10\^\{(\d+)\}", "Bm": r"B=([\d.]+)\\times10", "Be": r"B=[\d.]+\\times10\^\{(\d+)\}"},
        "compute": lambda p: p["edge"] ** 3 * 1000 * (p["Pm"] * 10 ** p["Pe"]) / (p["Bm"] * 10 ** p["Be"]),
    },
    # P07
    "sft_bubble_pressure": {
        "params": {"T": r"\$T=(\d+)", "r": r"\$r=(\d+)"},
        "compute": lambda p: sp.Rational(4 * p["T"], p["r"]),
    },
    "sft_droplet_pressure": {
        "params": {"T": r"\$T=(\d+)", "r": r"\$r=(\d+)"},
        "compute": lambda p: sp.Rational(2 * p["T"], p["r"]),
    },
    "sft_capillary_rise": {
        "params": {"T": r"\$T=(\d+)", "r": r"\$r=(\d+)", "rho": r"\\rho=(\d+)"},
        "compute": lambda p: sp.Rational(2 * p["T"], p["rho"] * 10 * p["r"]),
    },
    "sft_surface_energy": {
        "params": {"T": r"\$T=(\d+)", "A": r"\$A=(\d+)"},
        "compute": lambda p: p["T"] * p["A"],
    },
    # Phase-20 P07 · Surface Tension new templates. SI balances are solved from
    # first principles; text entries use the _p07_* judges above SPECS.
    "sft_coalesce_energy_ratio": {
        "params": {"n": r"\$n=(\d+)\$"},
        "counts": {"fi": r"ratio \(final"},
        "compute": lambda p: (_p07_area_sum(1, 1) / _p07_area_sum(p["n"], _p07_split_radius(p["n"], 1))) ** (1 if p["fi"] else -1),
    },
    "sft_split_energy_gain": {
        "params": {"R": r"\$R=(\d+)", "n": r"\$n=(\d+)\$", "T": r"\$T=([\d.]+)"},
        "compute": lambda p: 4 * p["T"] * (_p07_area_sum(p["n"], _p07_split_radius(p["n"], p["R"])) - p["R"]**2),
    },
    "sft_split_work_symbolic": {
        "params": {"n": r"\$n=(\d+)\$"},
        "counts": {"dia": r"diameter \$D\$"},
        "compute": lambda p: 4 * (_p07_area_sum(p["n"], _p07_split_radius(p["n"], 1)) - 1) / (4 if p["dia"] else 1),
    },
    "sft_split_work_two_ways": {
        "params": {"n1": r"\$n_1=(\d+)\$", "W1": r"\$W_1=(\d+)", "n2": r"\$n_2=(\d+)\$"},
        "compute": lambda p: p["W1"] * (_p07_area_sum(p["n2"], _p07_split_radius(p["n2"], 1)) - 1)
        / (_p07_area_sum(p["n1"], _p07_split_radius(p["n1"], 1)) - 1),
    },
    "sft_coalesce_released_numeric": {
        "params": {"n": r"\$n=(\d+)\$", "r": r"\$r=(\d+)", "T": r"\$T=([\d.]+)"},
        "compute": lambda p: 4 * p["T"] * (_p07_area_sum(p["n"], p["r"]) - _p07_balance(_P07_X**3 - p["n"] * p["r"]**3, _P07_X)**2),
    },
    "sft_coalesce_released_symbolic": {
        "params": {"n": r"\$n=(\d+)\$"},
        "compute": lambda p: 4 * (_p07_area_sum(p["n"], 1) - _p07_balance(_P07_X**3 - p["n"], _P07_X)**2),
    },
    "sft_coalesce_released_radical": {
        "params": {"n": r"\$n=(\d+)\$"},
        "text": True,
        "compute": _p07_radical_judge,
    },
    "sft_bubble_expansion_work": {
        "params": {"T": r"\$T=([\d.]+)", "a": r"from \$(\d+)", "b": r"to \$(\d+)"},
        "counts": {"dia": r"its diameter has grown"},
        "compute": lambda p: 2 * 4 * p["T"] * (p["b"]**2 - p["a"]**2) / (4 if p["dia"] else 1) * 100,
    },
    "sft_bubble_new_radius": {
        "params": {"a": r"\$r_1=(\d+)", "W": r"\$W=(\d+)\\pi", "T": r"\$T=([\d.]+)"},
        "compute": lambda p: _p07_balance(8 * p["T"] * (_P07_X**2 - p["a"]**2) * 100 - p["W"], _P07_X),
    },
    "sft_submerged_bubble_pressure": {
        "params": {"r": r"\$r=(\d+)", "h": r"\$h=(\d+)", "rho": r"\\rho=(\d+)", "T": r"\$T=([\d.]+)", "g": r"\$g=(\d+)"},
        "compute": lambda p: p["rho"] * p["g"] * p["h"] / 100 + 2 * p["T"] / (p["r"] / 1000),
    },
    "sft_submerged_bubble_tension": {
        "params": {"r": r"\$r=(\d+)", "h": r"\$h=(\d+)", "rho": r"\\rho=(\d+)", "dP": r"gauge pressure of the air in the bubble is \$(\d+)", "g": r"\$g=(\d+)"},
        "compute": lambda p: _p07_balance(p["rho"] * p["g"] * p["h"] / 100 + 2 * _P07_X / (p["r"] / 1000) - p["dP"], _P07_X) * 1000,
    },
    "sft_common_surface_radius": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)"},
        "compute": lambda p: _p07_balance(4 / _P07_X - 4 / p["a"] + 4 / p["b"], _P07_X),
    },
    "sft_excess_pressure_volume_ratio": {
        "params": {"k": r"\$k=([^$]+)\$"},
        "compute": lambda p: _p07_balance(4 / _P07_X - 4 * p["k"], _P07_X)**3,
    },
    "sft_absolute_pressure_volume_ratio": {
        "params": {"p1": r"\$P_1=([\d.]+)", "p2": r"\$P_2=([\d.]+)", "p0": r"outside is \$(\d+)"},
        "compute": lambda p: ((4 / (p["p1"] - p["p0"])) / (4 / (p["p2"] - p["p0"])))**3,
    },
    "sft_vacuum_bubbles_merge": {
        "params": {"a": r"\$r_1=(\d+)", "b": r"\$r_2=(\d+)"},
        "compute": lambda p: _p07_balance((4 / _P07_X) * _P07_X**3 - (4 / p["a"]) * p["a"]**3 - (4 / p["b"]) * p["b"]**3, _P07_X),
    },
    "sft_concentric_bubble_radius": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)"},
        "compute": lambda p: _p07_balance(4 / _P07_X - 4 / p["a"] - 4 / p["b"], _P07_X),
    },
    "sft_column_balances_bubble": {
        "params": {"h": r"\$h=(\d+)", "rho": r"\\rho=(\d+)", "T": r"\$T=([\d.]+)", "g": r"\$g=(\d+)"},
        "compute": lambda p: 2 * _p07_balance(4 * p["T"] / _P07_X - p["rho"] * p["g"] * p["h"] / 1000, _P07_X) * 1000,
    },
    "sft_drop_tension_from_excess": {
        "params": {"r": r"\$r=(\d+)", "dP": r"\\Delta P=(\d+)"},
        "compute": lambda p: _p07_balance(2 * _P07_X / (p["r"] / 1000) - p["dP"], _P07_X) * 1000,
    },
    "sft_half_immersed_drop": {
        "params": {"d": r"\$d=(\d+)", "rho": r"\\rho=(\d+)", "T": r"\$T=([\d.]+)", "g": r"\$g=(\d+)"},
        "compute": lambda p: _p07_balance(sp.Rational(4, 3) * _P07_X**2 * p["d"] * p["g"]
                                          - sp.Rational(2, 3) * _P07_X**2 * p["rho"] * p["g"] - 2 * p["T"], _P07_X) * 1000,
    },
    "sft_coalesce_energy_per_volume": {
        "params": {"r": r"\$r=(\d+)", "R": r"\$R=(\d+)", "T": r"\$T=([\d.]+)"},
        "compute": lambda p: p["T"] * 1000 * ((p["R"] / p["r"])**3 * 4 * p["r"]**2 - 4 * p["R"]**2) / (sp.Rational(4, 3) * p["R"]**3),
    },
    "sft_capillary_percent_change": {
        "params": {"t": r"surface tension \w+ by \$(\d+)", "r": r"radius of the tube \w+ by \$(\d+)", "d": r"density of the liquid \w+ by \$(\d+)"},
        "stem_flags": {"t": r"surface tension decreases", "r": r"radius of the tube decreases", "d": r"density of the liquid decreases"},
        # first-order change of h = 2T/(rho g r): derivative at zero of the scaled height
        "compute": lambda p: sp.diff((1 + p["t"] * _P07_X) / ((1 + p["r"] * _P07_X) * (1 + p["d"] * _P07_X)), _P07_X).subs(_P07_X, 0),
    },
    "sft_capillary_liquid_b": {
        "params": {"h": r"\$h_A=(\d+)", "p": r"surface tension \$(\d+)\$ times", "q": r"density \$(\d+)\$ times"},
        "compute": lambda p: _p07_balance(p["q"] * _P07_X / p["p"] - p["h"], _P07_X),
    },
    "sft_capillary_inclined": {
        "params": {"rho": r"density \$(\d+)", "th": r"angle of contact is \$(\d+)\^\\circ\$", "r": r"\$r=([\d.]+)", "T": r"\$T=([\d.]+)", "c": r"\\cos\\alpha=([^$]+)\$", "g": r"\$g=(\d+)"},
        "compute": lambda p: _p07_balance(p["rho"] * p["g"] * _P07_X * p["c"] - 2 * p["T"] * sp.cos(sp.rad(p["th"])) / (p["r"] / 1000), _P07_X) * 100,
    },
    "sft_tension_from_capillary": {
        "params": {"th": r"angle of contact is close to \$(\d+)\^\\circ\$", "rho": r"\\rho=(\d+)", "h": r"\$h=(\d+)", "r": r"\$r=([\d.]+)", "g": r"\$g=(\d+)"},
        "compute": lambda p: _p07_balance(2 * _P07_X * sp.cos(sp.rad(p["th"])) / (p["r"] / 1000) - p["rho"] * p["g"] * p["h"] / 100, _P07_X) * 1000,
    },
    "sft_capillary_tangent_angle": {
        "params": {"rho": r"density \$(\d+)", "r": r"\$r=([\d.]+)", "T": r"\$T=([\d.]+)", "phi": r"\\varphi=(\d+)", "g": r"\$g=(\d+)"},
        "compute": lambda p: 2 * p["T"] * sp.cos(sp.rad(p["phi"] / 2)) / (p["rho"] * p["g"] * p["r"] / 1000) * 100,
    },
    "sft_depression_rise_radius_ratio": {
        "params": {"a": r"\$a=(\d+)", "b": r"\$b=(\d+)", "tP": r"\\theta_P=(\d+)", "tQ": r"\\theta_Q=(\d+)"},
        "compute": lambda p: sp.Abs(sp.Integer(p["a"]) * sp.cos(sp.rad(p["tP"])) / p["b"]) / sp.cos(sp.rad(p["tQ"])),
    },
    "sft_capillary_mass_scaling": {
        "params": {"M": r"\$M=(\d+)", "k": r"with \$k=([^$]+)\$"},
        # volume pi r^2 h with h -> h/k when r -> k r
        "compute": lambda p: p["M"] * p["k"]**2 * (1 / p["k"]),
    },
    "sft_utube_level_difference": {
        "params": {"rho": r"density \$(\d+)", "th": r"angle of contact \$(\d+)\^\\circ\$", "d1": r"\$d_1=(\d+)", "d2": r"\$d_2=(\d+)", "T": r"\$T=([\d.]+)", "g": r"\$g=(\d+)"},
        "compute": lambda p: (2 * p["T"] / (p["d1"] / 2000) - 2 * p["T"] / (p["d2"] / 2000)) * sp.cos(sp.rad(p["th"])) / (p["rho"] * p["g"]) * 1000,
    },
    "sft_contact_cosine_ratio": {
        "params": {"K": r"with \$K=([^$]+)\$"},
        "counts": {"up": r"Liquid \$B\$ rises"},
        "text": True,
        "compute": _p07_cosine_judge,
    },
    "sft_capillary_relation_set": {
        "params": {"lhs": r"and \$(?:r|\\rho)_(\d)=\d", "k": r"_\d=(\d+)(?:r|\\rho)_"},
        "strings": ("lhs",),
        "text": True,
        "compute": _p07_relation_judge,
    },
    "sft_statement_pair": {
        "params": {"s1": r"Statement I: (.+?)\. Statement II", "s2": r"Statement II: (.+?)\. Choose"},
        "strings": ("s1", "s2"),
        "text": True,
        "compute": _p07_pair_judge,
    },
    "sft_statement_select": {
        "params": {"P": r"\(P\) (.+?)\. \(Q", "Q": r"\(Q\) (.+?)\. \(R", "R": r"\(R\) (.+?)\. \(S", "S": r"\(S\) (.+?)\. The correct"},
        "strings": ("P", "Q", "R", "S"),
        "text": True,
        "compute": _p07_select_judge,
    },
    "sft_assertion_reason": {
        "params": {"A": r"Assertion \(A\): (.+?)\. Reason", "R": r"Reason \(R\): (.+?)\. Choose"},
        "strings": ("A", "R"),
        "text": True,
        "compute": _p07_reason_judge,
    },
    "sft_unit_forms": {
        "params": {"name": r"SI unit of \$\\text\{([^}]+)\}\$"},
        "strings": ("name",),
        "text": True,
        "compute": _p07_unit_judge,
    },
    "sft_same_dimensions": {
        "params": {"name": r"dimensions of \$\\text\{([^}]+)\}\$"},
        "strings": ("name",),
        "text": True,
        "compute": _p07_dims_judge,
    },
    "sft_proportionality": {
        "params": {"name": r"the \$\\text\{([^}]+)\}\$ is", "way": r"(directly|inversely) proportional"},
        "strings": ("name", "way"),
        "text": True,
        "compute": _p07_power_judge,
    },
    "sft_short_tube_meniscus": {
        "params": {"h": r"\$h=(\d+)", "r": r"\$r=(\d+)", "l": r"\\ell=(\d+)"},
        "compute": lambda p: _p07_balance(1 / _P07_X - p["l"] / (p["r"] * p["h"]), _P07_X),
    },
    "sft_film_slider_force": {
        "params": {"T": r"\$T=([\d.]+)", "L": r"\$L=(\d+)"},
        "compute": lambda p: 2 * p["T"] * p["L"] / 100 * 1000,
    },
    "sft_ring_pull_force": {
        "params": {"r": r"\$r=(\d+)", "T": r"\$T=([\d.]+)"},
        "compute": lambda p: 2 * (2 * p["r"] / 100) * p["T"] * 1000,
    },
    "sft_floating_needle": {
        "params": {"L": r"\$L=(\d+)", "T": r"\$T=([\d.]+)", "g": r"\$g=(\d+)"},
        "compute": lambda p: _p07_balance(_P07_X * p["g"] - 2 * p["T"] * p["L"] / 100, _P07_X) * 10**6,
    },
    "sft_film_area_work": {
        "params": {"T": r"\$T=([\d.]+)", "a": r"from \$(\d+)", "b": r"from \$\d+\\,\\text\{cm\}\\times(\d+)",
                   "c": r"to \$(\d+)", "d": r"to \$\d+\\,\\text\{cm\}\\times(\d+)"},
        "compute": lambda p: 2 * p["T"] * (p["c"] * p["d"] - p["a"] * p["b"]) / 10**4 * 10**6,
    },
    "sft_plates_film_force": {
        "params": {"th": r"contact angle \$(\d+)\^\\circ\$", "T": r"\$T=([\d.]+)", "A": r"\$A=(\d+)", "d": r"\$d=([\d.]+)"},
        "compute": lambda p: p["T"] * sp.cos(sp.rad(p["th"])) / (p["d"] / 2000) * p["A"] / 10**4,
    },
    "sft_capillary_in_lift": {
        "params": {"h": r"\$h=(\d+)", "acc": r"\$a=(\d+)", "g": r"\$g=(\d+)"},
        "counts": {"up": r"accelerates upward"},
        "compute": lambda p: _p07_balance((p["g"] + (p["acc"] if p["up"] else -p["acc"])) * _P07_X - p["g"] * p["h"], _P07_X),
    },
    "sft_dropper_mass": {
        "params": {"T": r"\$T=([\d.]+)", "r": r"\$r=(\d+)", "g": r"\$g=(\d+)"},
        "compute": lambda p: _p07_balance(_P07_X * p["g"] - 2 * p["T"] * p["r"] / 1000, _P07_X) * 10**6,
    },
    "sft_capillary_height_radius": {
        "params": {"h": r"\$h_1=(\d+)", "r": r"\$r_1=(\d+)", "x": r"\$[hr]_2=(\d+)"},
        "counts": {"gives_r": r"\$r_2="},
        # the weight of the raised column per unit rim length, rho g h r/2, equals T in both tubes
        "check_stem": lambda s, p: ("climbs to (in cm)" in s) == bool(p["gives_r"]),
        "compute": lambda p: _p07_balance(p["x"] * _P07_X / 2 - p["h"] * p["r"] / 2, _P07_X),
    },
    # P08
    "flu_upthrust": {
        "params": {"rho": r"\\rho=(\d+)", "V": r"\$V=(\d+)"},
        "compute": lambda p: p["rho"] * p["V"] * 10,
    },
    "flu_pressure": {
        "params": {"F": r"\$F=(\d+)", "A": r"\$A=(\d+)"},
        "compute": lambda p: sp.Rational(p["F"], p["A"]),
    },
    "flu_hydraulic": {
        "params": {"F1": r"\$F_1=(\d+)", "A1": r"\$A_1=(\d+)", "A2": r"\$A_2=(\d+)"},
        "compute": lambda p: sp.Rational(p["F1"] * p["A2"], p["A1"]),
    },
    "flu_bernoulli_speed": {
        "params": {"h": r"\$h=(\d+)"},
        "compute": lambda p: sp.sqrt(2 * 10 * p["h"]),
    },
    # P08 exact-four templates: every answer is the root of a balance written from
    # first principles; `need` lists the printed conditions that select the law.
    "flu_depth_pressure_percent": _p08_spec(
        ("total pressure on a diver", "increases by (in percent)"),
        lambda p: ((p["P0"] + p["k"] * (p["P"] - p["P0"])) / p["P"] - 1) * 100,
        P=r"lake is $#\times10^5\,\text{Pa}$", P0=r"atmospheric pressure is $#\times10^5\,\text{Pa}$", k=r"goes to $#$ times that depth"),
    "flu_depth_difference": _p08_spec(
        ("at a greater depth", "difference between the two depths is (in m)"),
        lambda p: _p08_root(p["P1"] * 10**5 + p["rho"] * p["g"] * _P08_X - p["P2"] * 10**5),
        rho=r"\rho=#\,\text{kg/m}^3$", P1=r"P_1=#\times10^5\,\text{Pa}$", P2=r"P_2=#\times10^5\,\text{Pa}$", g=r"$g=#\,\text{m/s}^2$"),
    "flu_base_force": _p08_spec(
        ("vertical cylindrical vessel", "open to the atmosphere", r"atmospheric pressure is $10^5\,\text{Pa}$", "force exerted by the liquid on the base is (in N)"),
        lambda p: _p08_root(_P08_X / (p["S"] / 10**4) - _P08_PA - p["rho"] * p["g"] * p["h"] / 100),
        S=r"base of area $#\,\text{cm}^2$", h=r"height of $#\,\text{cm}$", rho=r"density $#\,\text{kg/m}^3$", g=r"$g=#\,\text{m/s}^2$"),
    "flu_partition_force": _p08_spec(
        ("vertical partition", "filled to the same level", "net force of the two liquids on the window is (in N)"),
        lambda p: abs((_P08_PA + p["r2"] * p["g"] * p["h"]) - (_P08_PA + p["r1"] * p["g"] * p["h"])) * p["S"] / 10**4,
        r1=r"densities $#\,\text{kg/m}^3$", r2=r"and $#\,\text{kg/m}^3$", S=r"window of area $#\,\text{cm}^2$", h=r"depth of $#\,\text{m}$", g=r"$g=#\,\text{m/s}^2$"),
    "flu_lift_pressure": _p08_spec(
        ("greatest extra pressure", "hydraulic lift", "both pistons at the same level", "smaller piston is (in kPa)"),
        lambda p: _p08_root(_P08_X * 1000 * p["S"] / 10**4 - p["M"] * p["g"]),
        M=r"up to $#\,\text{kg}$", S=r"area $#\,\text{cm}^2$", g=r"$g=#\,\text{m/s}^2$"),
    "flu_lift_work": _p08_spec(
        ("ideal hydraulic lift", "on the input piston raises the output piston slowly", "work done on the load is (in J)"),
        # equal swept volumes give the travel of the input piston; no work is lost
        lambda p: p["F"] * _p08_root(p["s1"] * _P08_X - p["s2"] * p["d"]) / 100,
        s1=r"areas $#\,\text{cm}^2$", s2=r"and $#\,\text{cm}^2$ respectively", F=r"force of $#\,\text{N}$", d=r"through $#\,\text{cm}$"),
    "flu_press_diameter": _p08_spec(
        ("The diameter of the larger piston is then made", "that of the smaller piston is reduced to", "same mass on the smaller piston", "balances a load of (in kg)"),
        lambda p: _p08_root(_P08_X / p["k"]**2 - (p["M"] / 1**2) / (1 / p["q"])**2),
        M=r"load of $#\,\text{kg}$", k=r"made $#$ times as large", q=r"\dfrac{1}{#}$ of its value"),
    "flu_connected_vessels": _p08_spec(
        ("Two identical vertical cylindrical vessels", "joined at the bottom", "until the levels become equal is (in kJ)"),
        # weight times height of the centre of mass, before and after
        lambda p: p["rho"] * p["g"] * p["S"] * (p["h1"] * p["h1"] / 2 + p["h2"] * p["h2"] / 2 - (p["h1"] + p["h2"]) * (p["h1"] + p["h2"]) / 4) / 1000,
        S=r"base area $#\,\text{m}^2$", h1=r"heights of $#\,\text{m}$", h2=r"and $#\,\text{m}$", rho=r"water is $#\,\text{kg/m}^3$", g=r"$g=#\,\text{m/s}^2$"),
    "flu_barometer_lift": _p08_spec(
        ("mercury barometer in a lift at rest", "air pressure in it stays the same", "now reads (in cm)"),
        lambda p: _p08_root((p["g"] + {"upwards": 1, "downwards": -1}[p["way"]] * p["acc"]) * _P08_X - p["g"] * p["h"]),
        words=("way",), h=r"reads $#\,\text{cm}$", way=r"accelerates $\text{&}$", acc=r"at $#\,\text{m/s}^2$", g=r"$g=#\,\text{m/s}^2$"),
    "flu_utube_liquids": _p08_spec(
        ("open at both ends", "rests on liquid $C$", "rests on $A$", "right limb holds only $C$", r"density of $C$ is (in $\text{kg/m}^3$)"),
        lambda p: _p08_root(p["ra"] * p["ha"] + p["rb"] * p["hb"] - _P08_X * p["hc"]),
        ra=r"liquid $A$ (density $#\,\text{kg/m}^3$", ha=r"liquid $A$ (density $@height $#\,\text{cm}$", rb=r"liquid $B$ (density $#\,\text{kg/m}^3$",
        hb=r"liquid $B$ (density $@height $#\,\text{cm}$", hc=r"surface is $#\,\text{cm}$ above the boundary between $A$ and $C$"),
    "flu_rotating_vessel": _p08_spec(
        ("rotates about its vertical axis", "covers the whole base", "higher at the wall than on the axis by (in cm)"),
        # surface slope w^2 x / g, integrated from the axis to the wall
        lambda p: sp.integrate(p["w"]**2 * _P08_X / p["g"], (_P08_X, 0, p["r"] / 100)) * 100,
        r=r"radius $#\,\text{cm}$", w=r"at $#\,\text{rad/s}$", g=r"$g=#\,\text{m/s}^2$"),
    "flu_rotating_tube": _p08_spec(
        ("completely filled", "horizontal plane about one of its ends", "force of the liquid on the closed far end is (in N)"),
        lambda p: sp.integrate((p["m"] / 1000) / (p["L"] / 100) * p["w"]**2 * _P08_X, (_P08_X, 0, p["L"] / 100)),
        L=r"length $#\,\text{cm}$", m=r"filled with $#\,\text{g}$", w=r"at $#\,\text{rad/s}$"),
    "flu_bubble_rises": _p08_spec(
        ("air bubble", "rises to the surface", r"atmospheric pressure is $10^5\,\text{Pa}$", "Neglecting surface tension", r"volume at the surface is (in $\text{cm}^3$)"),
        lambda p: _p08_root(_P08_PA * _P08_X / (273 + p["t2"]) - (_P08_PA + p["rho"] * p["g"] * p["d"]) * p["V"] / (273 + p["t1"])),
        V=r"volume of $#\,\text{cm}^3$", d=r"depth of $#\,\text{m}$", t1=r"lake, where the temperature is $#^\circ\text{C}$", t2=r"surface, where the temperature is $#^\circ\text{C}$",
        rho=r"water is $#\,\text{kg/m}^3$", g=r"$g=#\,\text{m/s}^2$"),
    "flu_submerged_height": _p08_spec(
        ("cubical block", "floats upright", "submerged part is (in cm)"),
        lambda p: _p08_root(p["rb"] * p["H"] - p["rl"] * _P08_X),
        H=r"side $#\,\text{cm}$", rb=r"and density $#\,\text{kg/m}^3$", rl=r"liquid of density $#\,\text{kg/m}^3$"),
    "flu_volume_outside": _p08_spec(
        ("solid cube", "floats", r"above the liquid surface is (in $\text{cm}^3$)"),
        lambda p: _p08_root(p["rho"] * (p["e"]**3 - _P08_X) - p["m"]),
        m=r"mass $#\,\text{g}$", e=r"edge $#\,\text{cm}$", rho=r"density $#\,\text{g/cm}^3$"),
    "flu_extra_load_depth": _p08_spec(
        ("wooden cube", "floats upright", "still floats with its top above water", "mass of the metal piece is (in g)"),
        lambda p: _p08_root(p["rho"] * p["e"] * p["e"] * p["y"] - _P08_X),
        e=r"edge $#\,\text{cm}$", rho=r"water of density $#\,\text{g/cm}^3$", y=r"further $#\,\text{cm}$"),
    "flu_max_load": _p08_spec(
        ("cubical block", "greatest mass", "without its top going under water is (in kg)"),
        lambda p: _p08_root(p["rho"] * (p["e"] / 100)**3 * p["f"] / 100 + _P08_X - p["rho"] * (p["e"] / 100)**3),
        e=r"side $#\,\text{cm}$", rho=r"water of density $#\,\text{kg/m}^3$", f=r"with $#\%$ of its volume under water"),
    "flu_hollow_sphere": _p08_spec(
        ("concentric spherical cavity", "just floats when fully submerged in water", "radius of the cavity is (in cm)"),
        lambda p: _p08_root(p["u"] * (p["R"]**3 - _P08_X**3) - p["w"] * p["R"]**3),
        R=r"outer radius $#\,\text{cm}$", u=r"relative density of its material is $\dfrac{#}", w=r"relative density of its material is $\dfrac{@}{#}$"),
    "flu_variable_density": _p08_spec(
        ("solid sphere of radius $R$", "least density of a liquid in which the sphere can float", r"\rho(r)=\rho_0\left(1-\dfrac", r"k\rho_0$"),
        lambda p: sp.integrate(4 * _P08_X**2 * (1 - _P08_X**p["n"] / p["q"]), (_P08_X, 0, 1)) / sp.Rational(4, 3),
        extra=lambda s, p: p["n"] == p["n2"], n=r"\dfrac{r^{#}}", q=r"}}{#R^{", n2=r"R^{#}"),
    "flu_two_liquid_cylinder": _p08_spec(
        ("do not mix", "axis vertical", "being in the denser liquid and the rest in the other liquid", r"density of the cylinder is (in $\text{kg/m}^3$)"),
        lambda p: _p08_root(_P08_X * p["L"] - max(p["r1"], p["r2"]) * p["y"] - min(p["r1"], p["r2"]) * (p["L"] - p["y"])),
        r1=r"densities $#\,\text{kg/m}^3$", r2=r"and $#\,\text{kg/m}^3$", L=r"length $#\,\text{cm}$", y=r"vertical, $#\,\text{cm}$"),
    "flu_oil_layer": _p08_spec(
        ("just covers the top of the block", "is in water and the rest is in oil", r"density of the oil is (in $\text{kg/m}^3$)"),
        lambda p: _p08_root(p["rho"] * p["f2"] + _P08_X * (100 - p["f2"]) - p["rho"] * p["f1"]),
        rho=r"water of density $#\,\text{kg/m}^3$", f1=r"with $#\%$ of its volume submerged", f2=r"Now $#\%$ of the volume of the block"),
    "flu_interface_ratio": _p08_spec(
        ("floats, completely covered, at the boundary", "(volume in the lighter liquid) : (volume in the denser liquid)"),
        lambda p: _p08_root(p["r"] * (_P08_X + 1) - min(p["r1"], p["r2"]) * _P08_X - max(p["r1"], p["r2"])),
        r=r"solid of density $#\,\text{kg/m}^3$", r1=r"liquids of densities $#\,\text{kg/m}^3$", r2=r"and $#\,\text{kg/m}^3$"),
    "flu_ice_melts": {
        "params": {"liq": _p08_rx(r"pure ice floats in a liquid of density $#\,\text{kg/m}^3$"), "thing": _p08_rx(r"piece of ice with $\text{&}$ frozen inside it floats in a beaker of water")},
        "optional": {"liq": 0, "thing": 0}, "strings": ("thing",), "text": True,
        "check_stem": lambda s, p: bool(p["liq"]) != bool(p["thing"]) and "After all the ice has melted" in s
        and (bool(p["thing"]) or (r"density of water is $1000\,\text{kg/m}^3$" in s and "simply add" in s)),
        "compute": _p08_ice_judge,
    },
    "flu_boat_stone": _p08_spec(
        ("A boat carrying a stone", "dropped into the water and sinks", "water level in the tank falls by (in mm)"),
        lambda p: _p08_root(p["S"] * _P08_X / 1000 - p["m"] / p["w"] + p["m"] / p["rho"]),
        m=r"mass $#\,\text{kg}$", rho=r"and density $#\,\text{kg/m}^3$", S=r"area $#\,\text{m}^2$", w=r"water of density $#\,\text{kg/m}^3$"),
    "flu_equal_weights": _p08_spec(
        ("in air", "fully immersed in water", "apparent weight of $X$ exceeds that of $Y$ by (in N)"),
        lambda p: (p["W"] - p["W"] / p["d1"]) - (p["W"] - p["W"] / p["d2"]),
        W=r"each weigh $#\,\text{N}$", d1=r"relative densities are $#$", d2=r"and $#$ respectively"),
    "flu_sinking_acceleration": _p08_spec(
        ("released from rest deep inside a lake", "Viscous forces and the added mass of the water are ignored", r"sinks with an acceleration of (in $\text{m/s}^2$)"),
        lambda p: _p08_root(p["s"] * p["g"] - p["g"] - p["s"] * _P08_X),
        s=r"relative density $#$", g=r"$g=#\,\text{m/s}^2$"),
    "flu_float_oscillation": _p08_spec(
        ("floats upright", "pushed down slightly and released", "neglecting viscosity", "angular frequency of its oscillation is (in rad/s)"),
        lambda p: _p08_root(p["rb"] * p["H"] / 100 * _P08_X**2 - p["rl"] * p["g"]),
        H=r"height $#\,\text{cm}$", rb=r"and density $#\,\text{kg/m}^3$", rl=r"liquid of density $#\,\text{kg/m}^3$", g=r"$g=#\,\text{m/s}^2$"),
    "flu_bubble_mass": _p08_spec(
        ("moves up with an acceleration", "drag and the added mass of the water are ignored", "mass of the ball is (in g)"),
        lambda p: _p08_root(p["rho"] * p["V"] * p["g"] - _P08_X * p["g"] - _P08_X * p["acc"]),
        V=r"volume $#\,\text{cm}^3$", rho=r"water of density $#\,\text{g/cm}^3$", acc=r"acceleration of $#\,\text{m/s}^2$", g=r"$g=#\,\text{m/s}^2$"),
    "flu_warm_water_float": _p08_spec(
        ("own expansion is negligible", "floats upright", "(density of the liquid at $t_2$) : (density at $t_1$)"),
        lambda p: _p08_root(_P08_X * (p["L"] - p["x2"]) - (p["L"] - p["x1"])),
        L=r"length $#\,\text{cm}$", x1=r"with $#\,\text{cm}$ above the surface at temperature $t_1$", x2=r"and $#\,\text{cm}$ above the surface at temperature $t_2$"),
    "flu_rod_balance": _p08_spec(
        ("light rod", "on the other side", "rod is horizontal", "mass of the cube is (in g)"),
        lambda p: _p08_root((_P08_X - p["rho"] * p["e"]**3 * p["f"] / 100) * p["x"] - p["m"] * p["y"]),
        e=r"edge $#\,\text{cm}$", x=r"hangs from it at $#\,\text{cm}$", m=r"mass of $#\,\text{g}$", y=r"other side at $#\,\text{cm}$",
        f=r"when $#\%$ of the volume of the cube is under water", rho=r"density $#\,\text{g/cm}^3$"),
    "flu_liquid_by_weighing": _p08_spec(
        ("relative density of the liquid is",),
        lambda p: _p08_root(_P08_X * (p["W1"] - p["W2"]) - (p["W1"] - p["W3"])),
        W1=r"weighs $#\,\text{N}$ in air", W2=r"$#\,\text{N}$ when fully immersed in water", W3=r"$#\,\text{N}$ when fully immersed in a liquid"),
    "flu_solid_by_weighing": _p08_spec(
        (r"density of the metal is (in $\text{kg/m}^3$)",),
        # upthrust = weight of an equal volume of water
        lambda p: _p08_root(p["W1"] * p["rho"] - _P08_X * (p["W1"] - p["W2"])),
        W1=r"weighs $#\,\text{N}$ in air", W2=r"$#\,\text{N}$ when fully immersed in water", rho=r"water of density $#\,\text{kg/m}^3$"),
    "flu_float_two_liquids": _p08_spec(
        ("In another liquid", r"density of this liquid is (in $\text{kg/m}^3$)"),
        lambda p: _p08_root(p["rho"] * p["f1"] - _P08_X * p["f2"]),
        rho=r"water of density $#\,\text{kg/m}^3$", f1=r"with $#\%$ of its volume submerged. In", f2=r"the same body floats with $#\%$ of its volume submerged"),
    "flu_hose_holes": _p08_spec(
        ("leaving each hole is (in m/s)",),
        lambda p: _p08_root(p["S"] * 100 * p["v"] - p["n"] * p["s"] * _P08_X * 100),
        v=r"moves at $#\,\text{cm/s}$", S=r"cross-sectional area $#\,\text{cm}^2$", n=r"with $#$ equal holes", s=r"each of area $#\,\text{mm}^2$"),
    "flu_pipe_speed_ratio": _p08_spec(
        ("ideal liquid", "flows steadily", "whose diameter varies", "(least speed) : (greatest speed)"),
        lambda p: _p08_root(_P08_X * p["D"]**2 - p["d"]**2),
        D=r"greatest value of $#\,\text{cm}$", d=r"least value of $#\,\text{cm}$"),
    "flu_tank_level_rate": _p08_spec(
        ("falling at (in mm/s)",),
        lambda p: _p08_root(p["S"] * 100 * _P08_X - p["s"] * p["v"] * 10),
        S=r"horizontal cross-section $#\,\text{cm}^2$", s=r"tap of cross-section $#\,\text{mm}^2$", v=r"at $#\,\text{cm/s}$"),
    "flu_falling_stream": _p08_spec(
        ("flow is steady and the pressure", "vertically downwards", "atmospheric throughout", r"below the tap is (in $\text{mm}^2$)"),
        lambda p: _p08_root(_P08_X**2 * (p["u"]**2 + 2 * p["g"] * p["h"] / 100) - (p["S"] * p["u"])**2),
        u=r"downwards at $#\,\text{m/s}$", S=r"cross-section $#\,\text{mm}^2$", g=r"$g=#\,\text{m/s}^2$", h=r"stream $#\,\text{cm}$ below"),
    "flu_bernoulli_drop": _p08_spec(
        ("non-viscous", "horizontal pipe", "pressure there exceeds the pressure at a section", "by (in Pa)"),
        lambda p: _p08_root(_P08_X + p["rho"] * (p["v"] / 100)**2 / 2 - p["rho"] * (p["v"] / 100 * p["A1"] / p["A2"])**2 / 2),
        rho=r"density $#\,\text{kg/m}^3$", v=r"speed is $#\,\text{cm/s}$", A1=r"where the cross-section is $#\,\text{cm}^2$", A2=r"at a section of $#\,\text{cm}^2$"),
    "flu_flow_rate": _p08_spec(
        ("non-viscous", "horizontal pipe", "from the wide to the narrow part", r"each second is (in $\text{cm}^3$)"),
        lambda p: _p08_root(p["dP"] - p["rho"] / 2 * ((_P08_X / p["A2"] / 100)**2 - (_P08_X / p["A1"] / 100)**2)),
        rho=r"density $#\,\text{kg/m}^3$", A1=r"narrows from $#\,\text{cm}^2$", A2=r"to $#\,\text{cm}^2$", dP=r"falls by $#\,\text{Pa}$"),
    "flu_pressure_fraction": _p08_spec(
        ("without friction", "horizontal pipe", "speed at the second point is (in m/s)"),
        lambda p: _p08_root(p["P"] * 1000 + p["rho"] * p["u"]**2 / 2 - p["P"] * 1000 / p["n"] - p["rho"] * _P08_X**2 / 2),
        rho=r"density $#\,\text{kg/m}^3$", P=r"pressure is $#\,\text{kPa}$", u=r"speed is $#\,\text{m/s}$", n=r"pressure is $\dfrac{1}{#}$ of this value"),
    "flu_valve_gauge": _p08_spec(
        ("the flow is steady", "horizontal water pipe", "friction is negligible", "speed of the water in the pipe is (in m/s)"),
        lambda p: _p08_root(p["P1"] * 1000 - p["P2"] * 1000 - p["rho"] * _P08_X**2 / 2),
        P1=r"reads $#\,\text{kPa}$ while the valve at its end is closed", P2=r"it reads $#\,\text{kPa}$", rho=r"water is $#\,\text{kg/m}^3$"),
    "flu_wing_lift": _p08_spec(
        ("total wing area", "flies level at constant speed", "mass of the aeroplane is (in kg)"),
        lambda p: _p08_root(p["rho"] / 2 * (p["v2"]**2 - p["v1"]**2) * p["S"] - _P08_X * p["g"]),
        S=r"wing area of $#\,\text{m}^2$", v1=r"$#\,\text{m/s}$ over the lower surface", v2=r"$#\,\text{m/s}$ over the upper surface", rho=r"air is $#\,\text{kg/m}^3$", g=r"$g=#\,\text{m/s}^2$"),
    "flu_wing_percent": _p08_spec(
        ("total wing area", "level flight", "The mean of the air speeds over the upper and lower wing surfaces", "as a percentage of their mean, is"),
        lambda p: _p08_root(p["rho"] / 2 * p["S"] * p["v"]**2 * ((1 + _P08_X / 200)**2 - (1 - _P08_X / 200)**2) - p["M"] * 1000 * p["g"]),
        M=r"mass $#\times10^3\,\text{kg}$", S=r"wing area $#\,\text{m}^2$", v=r"surfaces is $#\,\text{m/s}$", rho=r"air is $#\,\text{kg/m}^3$", g=r"$g=#\,\text{m/s}^2$"),
    "flu_bernoulli_form": _p08_spec(
        ("incompressible, non-viscous liquid flows steadily", r"pressure $P$, density $\rho$, speed $v$ and height $h$", "has the same value"),
        _p08_bernoulli_judge, words=("basis",), text=True, basis=r"an energy per $\text{&}$"),
    "flu_loaded_tank": _p08_spec(
        ("light, close-fitting piston", "small hole", "leaves the hole at (in m/s)"),
        lambda p: _p08_root(p["rho"] * _P08_X**2 / 2 - p["rho"] * p["g"] * p["h"] / 100 - p["M"] * p["g"] / p["S"]),
        S=r"cross-section $#\,\text{m}^2$", M=r"load of $#\,\text{kg}$", h=r"$#\,\text{cm}$ below the piston", rho=r"water is $#\,\text{kg/m}^3$", g=r"$g=#\,\text{m/s}^2$"),
    "flu_jet_range": _p08_spec(
        ("wide open tank", "small hole", "strikes the ground at a horizontal distance from the hole of (in cm)"),
        # speed from the head above the hole, time from the free fall to the ground (g cancels)
        lambda p: sp.sqrt(2 * 1000 * p["y"]) * _p08_root(500 * _P08_X**2 - (p["S"] + p["H"] - p["y"])),
        S=r"platform $#\,\text{cm}$ above the ground", H=r"depth of $#\,\text{cm}$", y=r"$#\,\text{cm}$ below the water surface"),
    "flu_max_range_depth": _p08_spec(
        ("vertical walls", "small hole", "as far away as possible", "depth below the water surface must be (in m)"),
        lambda p: _p08_root(sp.diff(_P08_X * (p["S"] + p["H"] - _P08_X), _P08_X)),
        H=r"depth of $#\,\text{m}$", S=r"platform $#\,\text{m}$ above the ground"),
    "flu_two_holes": _p08_spec(
        ("wide open tank", "two small circular holes", "Equal volumes of water leave the two holes each second", "radius of the second hole is (in mm)"),
        lambda p: _p08_root(_P08_X**4 * p["y2"] - p["r1"]**4 * p["y1"]),
        r1=r"radius $#\,\text{mm}$", y1=r"lies $#\,\text{cm}$ below the water surface", y2=r"second lies $#\,\text{cm}$ below"),
    "flu_steady_level": _p08_spec(
        ("wide tank", "small hole", "in the bottom", "contraction of the jet is ignored", "becomes steady at a height of (in cm)"),
        lambda p: _p08_root(p["Q"]**2 - p["s"]**2 * 2 * p["g"] * _P08_X),
        Q=r"tank at $#\,\text{cm}^3/\text{s}$", s=r"area $#\,\text{cm}^2$", g=r"$g=#\,\text{cm/s}^2$"),
    "flu_jet_force": _p08_spec(
        ("horizontal jet", "strikes a vertical wall at right angles", "does not rebound", "force of the jet on the wall is (in N)"),
        lambda p: p["rho"] * (p["s"] / 10**4 * p["v"]) * (p["v"] - 0),
        s=r"cross-section $#\,\text{cm}^2$", v=r"speed $#\,\text{m/s}$", rho=r"water is $#\,\text{kg/m}^3$"),
    "flu_mesh_pressure": _p08_spec(
        ("at right angles", r"pressure on the mesh is $k\rho v^2$"),
        # fraction times change of velocity (in units of v) for the three parts
        lambda p: sum(f * dv for f, dv in ((p["f1"], 0), (p["f2"], 1), (p["f3"], 1 - (-1)))) / (p["f1"] + p["f2"] + p["f3"]),
        f1=r"$#\%$ passes through with its speed unchanged", f2=r"$#\%$ loses all its momentum", f3=r"$#\%$ comes straight back with the same speed"),
    "flu_venturi": _p08_spec(
        ("horizontal Venturi tube", "Vertical open tubes", "neglecting friction", r"each second is (in $\text{cm}^3$)"),
        lambda p: _p08_root(2 * p["g"] * p["h"] - (_P08_X / p["s"])**2 + (_P08_X / (p["k"] * p["s"]))**2),
        k=r"wide part is $#$ times that of the throat", s=r"which is $#\,\text{cm}^2$", h=r"differ by $#\,\text{cm}$", g=r"$g=#\,\text{cm/s}^2$"),
    "flu_rising_pipe": _p08_spec(
        ("lower end of a pipe", "of that at the lower end", "friction is negligible", "pressure at the upper end is (in kPa)"),
        lambda p: _p08_root(p["P"] * 1000 + p["rho"] * p["u"]**2 / 2 - _P08_X * 1000 - p["rho"] * p["g"] * p["y"] - p["rho"] * (p["u"] / (1 / p["k"]))**2 / 2),
        P=r"pressure of $#\,\text{kPa}$", u=r"speed of $#\,\text{m/s}$", y=r"upper end, $#\,\text{m}$ higher", k=r"cross-section is $\dfrac{1}{#}$", rho=r"water is $#\,\text{kg/m}^3$", g=r"$g=#\,\text{m/s}^2$"),
    "flu_reynolds_form": _p08_spec(
        (r"density $\rho$", r"viscosity $\eta$", "speed $v$", "pipe of diameter $d$", "Reynolds number is $R_e$"),
        _p08_reynolds_judge, words=("name",), text=True, name=r"The $\text{&}$ is given by"),
    "flu_reynolds_flow": _p08_spec(
        ("based on the diameter of the pipe", r"$\dfrac{N}{\pi}$"),
        lambda p: sp.pi * p["rho"] * (p["Q"] / 10**6 / (sp.pi * (p["r"] / 100)**2)) * (2 * p["r"] / 100) / (p["eta"] / 1000),
        r=r"radius $#\,\text{cm}$", Q=r"delivers $#\,\text{cm}^3$", rho=r"liquid is $#\,\text{kg/m}^3$", eta=r"viscosity is $#\times10^{-3}\,\text{Pa s}$"),
    "flu_flow_nature": _p08_spec(
        (r"viscosity $10^{-3}\,\text{Pa s}$", "mean speed is changed", "The flow is"), _p08_flow_judge, text=True,
        rho=r"density $#\,\text{kg/m}^3$", d=r"diameter $#\,\text{cm}$", v1=r"from $#\,\text{cm/s}$", v2=r"to $#\,\text{cm/s}$", lo=r"streamline for a Reynolds number below $#$", hi=r"turbulent above $#$"),
    "flu_critical_speed": _p08_spec(
        ("stays streamline up to", "critical speed of the liquid is (in cm/s)"),
        lambda p: _p08_root(p["rho"] * _P08_X / 100 * p["d"] / 100 - p["N"] * p["eta"] / 1000),
        rho=r"density $#\,\text{kg/m}^3$", eta=r"viscosity $#\times10^{-3}\,\text{Pa s}$", d=r"diameter $#\,\text{cm}$", N=r"Reynolds number of $#$"),
    "flu_terminal_speed": _p08_spec(
        ("falls through", "Stokes' law holds", "terminal speed of the ball is (in cm/s)"),
        lambda p: _p08_root(_p08_net(p["r"], p["rb"], p["rl"], p["eta"], _P08_X, p["g"])),
        r=r"radius $#\,\text{mm}$", rb=r"and density $#\,\text{kg/m}^3$", rl=r"liquid of density $#\,\text{kg/m}^3$", eta=r"viscosity $#\,\text{Pa s}$", g=r"$g=#\,\text{m/s}^2$"),
    "flu_viscosity_from_ball": _p08_spec(
        ("with a constant speed", "Stokes' law holds", "viscosity of the oil is (in Pa s)"),
        lambda p: _p08_root(_p08_net(p["d"] / 2, p["rb"], p["rl"], _P08_X, p["v"], p["g"])),
        d=r"diameter $#\,\text{mm}$", rb=r"and density $#\,\text{kg/m}^3$", rl=r"oil of density $#\,\text{kg/m}^3$", v=r"speed of $#\,\text{cm/s}$", g=r"$g=#\,\text{m/s}^2$"),
    "flu_bubble_viscosity": _p08_spec(
        ("at a steady $", "air bubble", "rises through a liquid", "density of air is neglected", "Stokes' law holds", "viscosity of the liquid is (in poise)"),
        # upthrust on the bubble = drag; 1 poise = 0.1 Pa s
        lambda p: _p08_root(_p08_net(p["d"] / 2, p["rho"], 0, _P08_X / 10, p["v"], p["g"])),
        d=r"diameter $#\,\text{mm}$", rho=r"density $#\,\text{kg/m}^3$", v=r"steady $#\,\text{cm/s}$", g=r"$g=#\,\text{m/s}^2$"),
    "flu_terminal_scaling": _p08_spec(
        ("falls through a viscous liquid", "ball of the same metal", "in the same liquid", "Stokes' law", "terminal speed of (in cm/s)"),
        lambda p: _p08_root(p["r1"]**3 * p["r2"] * _P08_X - p["r2"]**3 * p["r1"] * p["v1"]),
        r1=r"ball of radius $#\,\text{mm}$", v1=r"speed of $#\,\text{cm/s}$", r2=r"metal with radius $#\,\text{mm}$"),
    "flu_drops_coalesce": _p08_spec(
        ("equal water droplets", "They merge into one drop", "Stokes' law holds", "speed of the drop is (in cm/s)"),
        # weight n times, drag radius times: n / R * v
        lambda p: p["n"] * p["v"] / _p08_root(_P08_X**3 - p["n"]),
        n=r"$#$ equal water droplets", v=r"speed of $#\,\text{cm/s}$"),
    "flu_sphere_splits": _p08_spec(
        ("solid sphere", "recast into", "Stokes' law holds", "the same liquid with a terminal speed of (in mm/s)"),
        lambda p: p["v"] / p["n"] * _p08_root(_P08_X**3 - p["n"]),
        v=r"speed of $#\,\text{mm/s}$", n=r"into $#$ equal solid spheres"),
    "flu_same_mass": _p08_spec(
        ("medium of negligible density", "Another ball has the same mass", "In the same medium its terminal speed is (in cm/s)"),
        lambda p: _p08_root(p["r1"] * p["v"] - p["r2"] * _P08_X),
        r1=r"ball of radius $#\,\text{mm}$", v=r"speed of $#\,\text{cm/s}$", r2=r"but a radius of $#\,\text{mm}$"),
    "flu_drag_from_mass": _p08_spec(
        ("falls with constant velocity", "viscous force on the ball is (in mN)"),
        lambda p: _p08_root(p["m"] * p["g"] - p["rl"] * (p["m"] / p["rb"]) * p["g"] - _P08_X),
        m=r"mass $#\,\text{g}$", rb=r"and density $#\,\text{g/cm}^3$", rl=r"liquid of density $#\,\text{g/cm}^3$", g=r"$g=#\,\text{m/s}^2$"),
    "flu_drag_from_radius": _p08_spec(
        ("falls with constant velocity", r"viscous force on the ball is $k\pi\times10^{-6}\,\text{N}$"),
        lambda p: _p08_root(_p08_net(p["r"], p["rb"], p["rl"], 0, 0, p["g"]) - _P08_X / 10**6),
        r=r"radius $#\,\text{mm}$", rb=r"and density $#\,\text{kg/m}^3$", rl=r"liquid of density $#\,\text{kg/m}^3$", g=r"$g=#\,\text{m/s}^2$"),
    "flu_fall_height": _p08_spec(
        ("dropped from rest", "velocity does not change after it enters the liquid", "Stokes' law holds", "drag of air is negligible", "value of $h$ is (in mm)"),
        # drag at the speed of entry sqrt(2 g h) balances the weight and the upthrust
        lambda p: _p08_root(_p08_net(p["r"], p["rb"], p["rl"], p["eta"], _P08_X, p["g"]))**2 / (2 * p["g"] * 10),
        r=r"radius $#\,\text{mm}$", rb=r"and density $#\,\text{kg/m}^3$", rl=r"liquid of density $#\,\text{kg/m}^3$", eta=r"viscosity $#\,\text{Pa s}$", g=r"$g=#\,\text{m/s}^2$"),
    "flu_fall_height_scaling": _p08_spec(
        ("exactly its terminal velocity", "same material", "the same liquid with its terminal velocity", "Air drag is negligible", "Stokes' law holds", "height of (in cm)"),
        lambda p: _p08_root(sp.sqrt(_P08_X) * p["r2"] * p["r1"]**3 - sp.sqrt(p["h"]) * p["r1"] * p["r2"]**3),
        r1=r"ball of radius $#\,\text{mm}$", h=r"from $#\,\text{cm}$", r2=r"material with radius $#\,\text{mm}$"),
    "flu_heat_rate": _p08_spec(
        ("terminal velocity", "same material", "in the same liquid", "Stokes' law", r"rate of (in $\mu\text{W}$)"),
        # power = net weight (r^3) times terminal speed (net weight / r)
        lambda p: p["H"] * (p["r2"]**3 * p["r2"]**3 / p["r2"]) / (p["r1"]**3 * p["r1"]**3 / p["r1"]),
        r1=r"sphere of radius $#\,\text{mm}$", H=r"rate of $#\,\mu\text{W}$", r2=r"material with radius $#\,\text{mm}$"),
    "flu_river_shear": _p08_spec(
        ("between horizontal layers", "water at the bed is at rest", "changes uniformly with depth", r"viscosity of water is $10^{-3}\,\text{Pa s}$", "depth of the river is (in m)"),
        lambda p: _p08_root(p["tau"] / 1000 * _P08_X - p["v"] / 1000),
        v=r"moves at $#\,\text{m/s}$", tau=r"layers is $#\times10^{-3}\,\text{N/m}^2$"),
    "flu_plate_drag": _p08_spec(
        ("horizontal force", "covers a fixed table", "changes uniformly", r"is (in mN)"),
        lambda p: _p08_root(_P08_X / 1000 / (p["S"] / 10**4) - p["eta"] * (p["v"] / 100) / (p["t"] / 1000)),
        S=r"area $#\,\text{cm}^2$", t=r"film $#\,\text{mm}$ thick", eta=r"oil is $#\,\text{Pa s}$", v=r"moving at $#\,\text{cm/s}$"),
    "flu_series_tubes": _p08_spec(
        ("joined end to end", "same streamline flow", "(pressure difference across $A$) : (pressure difference across $B$)"),
        # A: L = r = 1; B: L = k, r = q; equal flow rates dP r^4 / L
        lambda p: _p08_root(_P08_X * 1**4 / 1 - 1 * p["q"]**4 / p["k"]),
        k=r"Tube $B$ is $#$ times as long as $A$", q=r"its radius is $#$ times that of $A$"),
    "flu_pipe_flow_scaling": _p08_spec(
        ("streamlines", "pressure difference between the ends is kept the same", "still streamline", r"rate of flow becomes (in $\text{cm}^3/\text{s}$)"),
        lambda p: _p08_root(_P08_X * p["n"] / p["k"]**4 - p["Q"]),
        Q=r"tube at $#\,\text{cm}^3/\text{s}$", k=r"with $#$ times its radius", n=r"and $#$ times its length"),
    "flu_graph_shape": _p08_spec(
        ("released from rest", "less dense than the ball", "Stokes' law holds", "not plotted stay fixed"),
        _p08_graph_judge, words=("yy", "xx"), text=True, yy=r"graph of $\text{&}$ (vertical axis)", xx=r"against $\text{&}$ (horizontal axis)"),
    "flu_statement_pair": _p08_spec(
        ("Choose the correct option.",), _p08_pair_judge, words=("s1", "s2"), text=True, s1=r"Statement I: $\text{&}$.", s2=r"Statement II: $\text{&}$."),
    "flu_statement_select": _p08_spec(
        ("The correct statements are",), _p08_select_judge, words=tuple("PQRS"), text=True,
        P=r"P: $\text{&}$.", Q=r"Q: $\text{&}$.", R=r"R: $\text{&}$.", S=r"S: $\text{&}$."),
    "flu_assertion_reason": _p08_spec(
        ("Choose the correct option.",), _p08_reason_judge, words=("A", "R"), text=True, A=r"Assertion (A): $\text{&}$.", R=r"Reason (R): $\text{&}$."),
    # P09 exact-four templates: coefficients are printed in units of 10^-6 K^-1.
    "thm_flask_mercury": _p09_spec(
        ("the air space always keeps the same volume", "volume of mercury in the flask is"),
        lambda p: 3 * p["pg"] * p["V"] / p["pr"],
        V=r"capacity $#\,\text{cm}^3$ holds", pg=r"linear expansion of the glass is $#\times10^{-6}", pr=r"real expansion of mercury is $#\times10^{-6}"),
    "thm_wall_stress": _p09_spec(
        ("Two rigid walls stand", "fits exactly between the walls", "compressive stress developed in the rod is"),
        lambda p: p["e"] * 10**11 * (p["p"] * p["dT"] - (p["sep"] - p["L0"]) * 10**6 / p["L0"]) / 10**6,
        L0=r"natural length $#\,\text{mm}$", p=r"$\alpha=#\times10^{-6}", sep=r"walls stand $#\,\text{mm}$",
        e=r"Young's modulus $#\times10^{11}", dT=r"raised by $#\,\text{K}$"),
    "thm_apparent_coeff": _p09_spec(
        ("coefficient of apparent expansion of the liquid is",),
        lambda p: p["pr"] - 3 * p["pv"],
        pr=r"real expansion $#\times10^{-6}", pv=r"coefficient of linear expansion $#\times10^{-6}"),
    "thm_apparent_vessel_alpha": _p09_spec(
        ("vessel of material X", "vessel of material Y the apparent coefficient is"),
        lambda p: (p["cx"] + 3 * p["px"] - p["cy"]) / 3,
        cx=r"apparent expansion $#\times10^{-6}\,\text{K}^{-1}$ in a vessel of material X",
        px=r"whose coefficient of linear expansion is $#\times10^{-6}", cy=r"apparent coefficient is $#\times10^{-6}"),
    "thm_overflow_volume": _p09_spec(
        ("filled to the brim with a liquid", "volume of liquid that overflows is"),
        lambda p: p["V"] * (p["pr"] - 3 * p["pv"]) * p["dT"] / 10**6,
        V=r"capacity $#\,\text{cm}^3$", pr=r"real expansion $#\times10^{-6}",
        pv=r"coefficient of linear expansion $#\times10^{-6}", dT=r"On heating by $#\,\text{K}$"),
    "thm_composite_rod": _p09_spec(
        ("Two rods are joined end to end", "Its total length then is"),
        lambda p: p["L1"] + p["L2"] + (p["L1"] * p["p1"] + p["L2"] * p["p2"]) * (p["T2"] - p["T1"]) / 10**6,
        L1=r"first rod has length $#\,\text{cm}$", p1=r"expansion $#\times10^{-6}\,\text{K}^{-1}$; the second",
        L2=r"second rod has length $#\,\text{cm}$", p2=r"coefficient $#\times10^{-6}",
        T1=r"composite rod is at $#^\circ\text{C}$ and is heated to", T2=r"heated to $#^\circ\text{C}$"),
    "thm_hole_diameter": _p09_spec(
        ("circular hole is drilled", "increase in the diameter of the hole is"),
        lambda p: p["D"] * p["p"] * (p["T2"] - p["T1"]) / 1000,
        T1=r"At $#^\circ\text{C}$ its diameter is", D=r"diameter is $#\,\text{cm}$",
        T2=r"sheet is heated to $#^\circ\text{C}$", p=r"linear expansion of the metal is $#\times10^{-6}"),
    "thm_cube_volume": _p09_spec(
        ("solid metallic cube has total surface area", "increase in its volume is"),
        lambda p: 3 * p["p"] * sp.sqrt(p["S"] / 6)**3 * p["dT"],
        S=r"surface area $#\,\text{m}^2$", dT=r"temperature rises by $#\,\text{K}$", p=r"$\alpha=#\times10^{-6}"),
    "thm_ring_fit": _p09_spec(
        ("must be slipped over a wooden bangle", "must be heated so that it just fits", "just fits over the bangle is"),
        _p09_ring_judge, words=("dir",),
        d=r"inner diameter is $#\,\text{cm}$", D=r"bangle's diameter is $#\,\text{cm}$",
        T0=r"At $#^\circ\text{C}$ the ring's inner", p=r"$\alpha=#\times10^{-6}",
        dir=r"must be & so that it just fits"),
    "thm_sheet_area_heat": _p09_spec(
        ("rectangular sheet of length", "increase in its area is"),
        lambda p: 2 * p["p"] * p["l"] * p["b"] * (p["Q"] / (p["m"] * p["Cv"])) / 10**6,
        l=r"length $#\,\text{cm}$ and width", b=r"width $#\,\text{cm}$ has coefficient", p=r"$\alpha=#\times10^{-6}",
        m=r"Its mass is $#\,\text{kg}$", Cv=r"specific heat capacity is $#\,\text{J kg}^{-1}", Q=r"heat $#\,\text{J}$ is supplied"),
    "thm_final_length": _p09_spec(
        ("metal rod of length", "Its length then is"),
        _p09_finlen_judge, words=("dir",),
        L0=r"length $#\,\text{cm}$ has", p=r"$\alpha=#\times10^{-6}", T1=r"from $#^\circ\text{C}$ to", T2=r"to $#^\circ\text{C}$",
        dir=r"It is & from $"),
    "thm_clock_drift": _p09_spec(
        ("pendulum rod of a clock has", "seconds per day"),
        _p09_clock_judge, words=("dir", "verb"),
        p=r"$\alpha=#\times10^{-6}", dT=r"by $#\,\text{K}$",
        dir=r"The temperature & by $", verb=r"The clock & (in seconds"),
    "thm_areal_cubical_from_alpha": _p09_spec(
        ("For an isotropic solid the coefficient of linear expansion is",),
        lambda p: (2 if p["kind"] == "superficial" else 3) * p["p"], words=("kind",),
        p=r"$\alpha=#\times10^{-6}", kind=r"Its coefficient of & expansion is"),
    "thm_density_heated": _p09_spec(
        ("density $", "its density becomes"),
        lambda p: p["rho"] / (1 + 3 * p["p"] * p["dT"] / 10**6),
        rho=r"density $#\,\text{kg/m}^3$", p=r"$\alpha=#\times10^{-6}", dT=r"temperature rises by $#\,\text{K}$"),
    "thm_constant_difference": _p09_spec(
        ("keep a constant difference of length",),
        lambda p: p["L1"] * p["p1"] / p["p2"],
        L1=r"length $#\,\text{cm}$ has coefficient of linear expansion", p1=r"linear expansion $#\times10^{-6}\,\text{K}^{-1}$. Another rod",
        p2=r"with coefficient $#\times10^{-6}"),
    "thm_alpha_from_data": _p09_spec(
        ("its length increases by", "coefficient of linear expansion of the rod is"),
        lambda p: p["dL"] * 10**6 / (p["L0"] * p["dT"]),
        L0=r"length $#\,\text{cm}$ is heated by", dT=r"heated by $#\,\text{K}$ and its length increases by", dL=r"increases by $#\,\text{cm}$"),
    "thm_apparent_compare": _p09_spec(
        ("In which vessel does the liquid appear to expand more?",),
        _p09_compare_judge, text=True,
        pa=r"$\alpha_A=#\times10^{-6}", pb=r"$\alpha_B=#\times10^{-6}"),
    "thm_two_step_relation": _p09_spec(
        ("$T_3+T_1=2T_2$", "same amount $\\Delta T$", "value of $\\Delta L_2$ is"),
        _p09_twostep_judge, words=("metal", "dv", "dv2", "sv"), text=True,
        metal=r"rod of & having", dv=r"is & from $T_1$", dv2=r"further & from $T_2$ to $T_3$",
        sv=r"Each step & the temperature by"),
    "thm_bimetal_side": _p09_spec(
        ("bimetallic strip is made by welding", "outer convex side is"),
        _p09_bimetal_judge, words=("m1", "m2"), text=True, counts={"heated": r"The strip is heated uniformly"},
        m1=r"strip of & ($", m2=r"to a strip of & ($",
        p1=r"strip of @$\alpha=#\times10^{-6}", p2=r"to a strip of @$\alpha=#\times10^{-6}"),
    "thm_density_max_temp": _p09_spec(
        (), _p09_density_max_judge, words=("ask",), text=True, ask=r"&"),
    "thm_water_brim": _p09_spec(
        ("exactly to the brim", "level of the water in the vessel will"),
        _p09_water_brim_judge, words=("noun", "action"), text=True,
        noun=r"A & is filled exactly to the brim", T0=r"with water at $#^\circ",
        action=r"The water is then & (the change"),
    "thm_graph_shape": _p09_spec(
        ("every quantity that is not plotted stays fixed",),
        _p09_graph_judge, words=("yy", "xx"), text=True,
        yy=r"graph of $\text{&}$ (vertical axis)", xx=r"against $\text{&}$ (horizontal axis)"),
    "thm_statement_pair": _p09_spec(
        ("Choose the correct option.",), _p09_pair_judge, words=("s1", "s2"), text=True,
        s1=r"Statement I: $\text{&}$.", s2=r"Statement II: $\text{&}$."),
    "thm_assertion_reason": _p09_spec(
        ("Choose the correct option.",), _p09_reason_judge, words=("A", "R"), text=True,
        A=r"Assertion (A): $\text{&}$.", R=r"Reason (R): $\text{&}$."),
    # Phase-20 P10 exact-four templates: Transmission of Heat.
    "tx_var_k_current": _p10_spec(
        ("lagged along its length", "heat current through the bar is (in W)"),
        lambda p: p["A"] / p["L"] * (p["b"] * (p["T1"] - p["T2"]) + p["g"] * (p["T1"]**2 - p["T2"]**2) / 2),
        L=r"bar is $#\,\text{m}$ long", A=r"cross-section $#\,\text{m}^2$",
        T1=r"ends are held at $#\,\text{K}$ and", T2=r"$#\,\text{K}$. Its thermal conductivity varies",
        b=r"$K=#+", g=r"+#T$ (in"),
    "tx_series_unequal": _p10_spec(
        ("joined end to end", "heat current through the bar is (in W)"),
        lambda p: p["A"] * p["dT"] / (p["l1"] / p["k1"] + p["l2"] / p["k2"]),
        A=r"uniform cross-section $#\,\text{m}^2$", l1=r"first piece is $#\,\text{m}$ long",
        k1=r"thermal conductivity $#\,\text{W m}^{-1}\text{K}^{-1}$; the second",
        l2=r"second is $#\,\text{m}$ long with conductivity",
        k2=r"with conductivity $#\,\text{W m}^{-1}\text{K}^{-1}$. A temperature difference",
        dT=r"temperature difference of $#\,\text{K}$ is maintained"),
    "tx_conductivity_concept": _p10_spec((), _p10_cond_judge, words=("ask",), text=True, ask=r"&"),
    "tx_junction_temp": _p10_spec(
        ("welded together at a common junction", "junction temperature is (in"),
        lambda p: (p["a1"] / p["l1"] * p["t1"] + p["a2"] / p["l2"] * p["t2"] + p["a3"] / p["l3"] * p["t3"])
                  / (p["a1"] / p["l1"] + p["a2"] / p["l2"] + p["a3"] / p["l3"]),
        l1=r"Rod 1 is $#\,\text{m}$ long", a1=r"cross-section $#\,\text{cm}^2$ and its far end is held at",
        t1=r"held at $#^\circ\text{C}$; rod 2 is",
        l2=r"rod 2 is $#\,\text{m}$ long", a2=r"cross-section $#\,\text{cm}^2$ and its far end is at",
        t2=r"end is at $#^\circ\text{C}$; rod 3 is",
        l3=r"rod 3 is $#\,\text{m}$ long", a3=r"rod 3 is @with cross-section $#\,\text{cm}^2$",
        t3=r"end is at $#^\circ\text{C}$. In the steady state"),
    "tx_rod_ratio": _p10_spec(
        ("ratio of the heat currents",),
        lambda p: p["r1"]**2 * p["l2"] / (p["r2"]**2 * p["l1"]),
        l1=r"lengths $#\,\text{m}$ and", l2=r"$#\,\text{m}$ and radii",
        r1=r"radii $#\,\text{cm}$ and", r2=r"$#\,\text{cm}$. In the steady state"),
    "tx_wien_peak": {
        "params": {"v": r"(?:is at|at wavelength) \$([\d.]+)"},
        "counts": {"nmform": r"emits most strongly at wavelength", "Cform": r"\^\\circ\\text\{C\}"},
        "compute": _p10_wien_judge,
        "check_stem": lambda s, p: "Wien's law" in s,
    },
    "tx_stefan_ratio": _p10_spec(
        ("The ratio $P_2/P_1$ is",),
        lambda p: (p["T2"] / p["T1"])**4,
        T1=r"black body at $#\,\text{K}$ radiates", T2=r"changed to $#\,\text{K}$, the rate becomes"),
    "tx_newton_time_ratio": _p10_spec(
        ("Newton's law of cooling applies",),
        lambda p: (p["Tb"] - p["Tc"]) / (((p["Ta"] - p["Tb"]) / (p["t1"] * ((p["Ta"] + p["Tb"]) / 2 - p["T0"]))) * ((p["Tb"] + p["Tc"]) / 2 - p["T0"])),
        T0=r"room at $#^\circ\text{C}$. It takes", t1=r"It takes $#\,\text{min}$ to cool from",
        Ta=r"cool from $#^\circ\text{C}$ to", Tb=r"to $#^\circ\text{C}$. The time it then takes",
        Tc=r"cool down to $#^\circ\text{C}$ is (in min)"),
    "tx_interface_temp": _p10_spec(
        ("temperature of the interface",),
        lambda p: (p["k1"] * p["t1"] + p["k2"] * p["t2"]) / (p["k1"] + p["k2"]),
        k1=r"Slab 1 has conductivity $#\,\text{W m}^{-1}\text{K}^{-1}$ and slab 2 has conductivity",
        k2=r"slab 2 has conductivity $#\,\text{W m}^{-1}\text{K}^{-1}$. The outer face",
        t1=r"slab 1 is held at $#^\circ\text{C}$ and", t2=r"slab 2 at $#^\circ\text{C}$. In the steady state"),
    "tx_net_radiation": _p10_spec(
        ("net rate at which the body radiates",),
        lambda p: p["e"] * sp.Rational(567, 10**10) * p["A"] * (p["T"]**4 - p["T0"]**4),
        A=r"area $#\,\text{m}^2$ and emissivity", e=r"emissivity $#$ is at",
        T=r"is at $#\,\text{K}$ in large surroundings", T0=r"surroundings at $#\,\text{K}$ ($\sigma="),
    "tx_find_conductivity": _p10_spec(
        ("thermal conductivity of its material is",),
        lambda p: p["H"] * p["L"] / (p["A"] * p["dT"]),
        L=r"thickness $#\,\text{m}$ and face area", A=r"face area $#\,\text{m}^2$ carries",
        H=r"steady heat current of $#\,\text{W}$ when", dT=r"differ in temperature by $#\,\text{K}$"),
    "tx_heat_transferred": _p10_spec(
        ("total heat conducted through it",),
        lambda p: p["k"] * p["A"] * p["dT"] / p["L"] * p["tmin"] * 60,
        L=r"thickness $#\,\text{m}$ and face area", A=r"face area $#\,\text{m}^2$ has conductivity",
        k=r"has conductivity $#\,\text{W m}^{-1}\text{K}^{-1}$ and its faces are held",
        dT=r"faces are held $#\,\text{K}$ apart", tmin=r"conducted through it in $#\,\text{min}$ is (in J)"),
    "tx_thermal_resistance": _p10_spec(
        ("thermal resistance, defined by",),
        lambda p: p["L"] / (p["k"] * p["A"]),
        L=r"slab is $#\,\text{m}$ thick", A=r"face area $#\,\text{m}^2$ and conductivity",
        k=r"conductivity $#\,\text{W m}^{-1}\text{K}^{-1}$. Its thermal resistance"),
    "tx_parallel_current": _p10_spec(
        ("total steady heat current taken from the hot reservoir",),
        lambda p: p["k1"] * p["A1"] * p["dT"] / p["L1"] + p["k2"] * p["A2"] * p["dT"] / p["L2"],
        dT=r"temperature difference $#\,\text{K}$ across it. Rod 1",
        k1=r"Rod 1 has conductivity $#\,\text{W m}^{-1}\text{K}^{-1}$, area",
        A1=r"area $#\,\text{m}^2$ and length", L1=r"length $#\,\text{m}$; rod 2 has conductivity",
        k2=r"rod 2 has conductivity $#\,\text{W m}^{-1}\text{K}^{-1}$, area",
        A2=r"area $#\,\text{m}^2$ and length $#\,\text{m}$. The total",
        L2=r"length $#\,\text{m}$. The total"),
    "tx_series_keq": _p10_spec(
        ("equivalent conductivity",),
        _p10_keq_judge, counts={"series": r"in series\. The equivalent"},
        k1=r"conductivities $#\,\text{W m}^{-1}\text{K}^{-1}$ and", k2=r"and $#\,\text{W m}^{-1}\text{K}^{-1}$"),
    "tx_newton_absolute": _p10_spec(
        ("excess temperature over the surroundings",),
        lambda p: p["T0"] + (p["Ti"] - p["T0"]) * sp.Rational(1, 2) ** (p["tval"] / p["tau"]),
        T0=r"surroundings at $#^\circ\text{C}$; its excess", tau=r"halves every $#\,\text{min}$",
        Ti=r"Starting at $#^\circ\text{C}$, its temperature after", tval=r"temperature after $#\,\text{min}$ is (in"),
    "tx_newton_rate": _p10_spec(
        ("instantaneous rate of cooling",),
        lambda p: (p["Ta"] - p["Tb"]) / (p["t1"] * ((p["Ta"] + p["Tb"]) / 2 - p["T0"])) * (p["Tstar"] - p["T0"]),
        T0=r"surroundings at $#^\circ\text{C}$ obeying", Ta=r"It cools from $#^\circ\text{C}$ to",
        Tb=r"to $#^\circ\text{C}$ in", t1=r"in $#\,\text{min}$. Its instantaneous rate",
        Tstar=r"when it is at $#^\circ\text{C}$ is (in"),
    "tx_stefan_inverse": _p10_spec(
        ("emissivity is",),
        lambda p: p["P"] / (sp.Rational(567, 10**10) * p["A"] * p["T"]**4),
        A=r"area $#\,\text{m}^2$ at", T=r"at $#\,\text{K}$ radiates", P=r"radiates $#\,\text{W}$ into surroundings"),
    "tx_stefan_celsius": _p10_spec(
        (r"radiates into surroundings at $0\,\text{K}$",),
        lambda p: p["e"] * sp.Rational(567, 10**10) * p["A"] * (p["t"] + 273)**4,
        A=r"area $#\,\text{m}^2$ and emissivity", e=r"emissivity $#$ is at",
        t=r"is at $#^\circ\text{C}$ and"),
    "tx_kirchhoff_concept": _p10_spec((), _p10_kirchhoff_judge, words=("ask",), text=True, ask=r"&"),
    "tx_graph_shape": _p10_spec(
        ("every quantity that is not plotted stays fixed",),
        _p10_graph_judge, words=("yy", "xx"), text=True,
        yy=r"graph of $\text{&}$ (vertical axis)", xx=r"against $\text{&}$ (horizontal axis)"),
    "tx_conduction_scaling": _p10_spec(
        ("all else unchanged",),
        lambda p: p["H1"] * p["fA"] * p["fdT"] / p["fL"],
        H1=r"steady heat current of $#\,\text{W}$. A second rod",
        fA=r"cross-sectional area multiplied by $#$, its length multiplied by",
        fL=r"length multiplied by $#$ and its end-to-end temperature difference multiplied by",
        fdT=r"temperature difference multiplied by $#$ (all else unchanged)"),
    "tx_statement_pair": _p10_spec(
        ("Choose the correct option.",), _p10_pair_judge, words=("s1", "s2"), text=True,
        s1=r"Statement I: $\text{&}$.", s2=r"Statement II: $\text{&}$."),
    "tx_assertion_reason": _p10_spec(
        ("Choose the correct option.",), _p10_reason_judge, words=("A", "R"), text=True,
        A=r"Assertion (A): $\text{&}$.", R=r"Reason (R): $\text{&}$."),
    # Phase-20 P11 exact-four templates: Thermodynamics.
    "tx_first_law_path": _p11_spec(
        ("path 2 it absorbs", "The work done by the gas along path 2 is"),
        lambda p: p["q2"] - (p["q1"] - p["w1"]),
        q1=r"absorbing $#\,\text{J}$ of heat and doing", w1=r"doing $#\,\text{J}$ of work",
        q2=r"Along path 2 it absorbs $#\,\text{J}$ of heat"),
    "tx_isobaric_work_fraction": _p11_spec(
        ("expands at constant pressure,", "absorbing heat"), _p11_isobaric_judge,
        words=("gamma",), counts={"code": r"\\Delta U"},
        raw={"gamma": r"\\gamma = (\\dfrac\{\d+\}\{\d+\})"}),
    "tx_mixture_gamma": _p11_spec(
        ("mixture of", "adiabatic index"),
        lambda p: ((p["n1"] * sp.Rational(3, 2) + p["n2"] * sp.Rational(5, 2)) / (p["n1"] + p["n2"]) + 1)
                  / ((p["n1"] * sp.Rational(3, 2) + p["n2"] * sp.Rational(5, 2)) / (p["n1"] + p["n2"])),
        n1=r"mixture of $#\,\text{mol}$ of a monoatomic", n2=r"and $#\,\text{mol}$ of a rigid diatomic"),
    "tx_vrms_scaling": _p11_spec(
        ("root-mean-square speed of the molecules", "the root-mean-square speed becomes"),
        _p11_vrms_judge,
        counts={"press": r"pressure is made \$[23]\$ times", "m4": r"temperature is made \$4\$ times",
                "m9": r"temperature is made \$9\$ times", "r4": r"reduced to \$\\dfrac\{1\}\{4\}\$",
                "r9": r"reduced to \$\\dfrac\{1\}\{9\}\$"},
        v=r"ideal gas is $#\,\text{m/s}$"),
    "tx_adiabatic_gamma": _p11_spec(
        ("reversible adiabatic change",), _p11_adiabatic_gamma_judge, words=("vf",),
        raw={"vf": r"volume becomes \$(\\dfrac\{\d+\}\{\d+\}|\d+)\$"},
        t1=r"gas at $#\,\text{K}$ undergoes", t2=r"temperature ends at $#\,\text{K}$"),
    "tx_first_law_statement": _p11_spec((), _p11_first_law_statement_judge, words=("ask",), text=True, ask=r"&"),
    "tx_adiabat_steepness": _p11_spec((), _p11_adiabat_judge, words=("ask",), text=True, ask=r"&"),
    "tx_mixing_temperature": _p11_spec(
        ("Equal masses of A and B mixed together settle at", "equal masses of A and C are mixed is"),
        lambda p: (((p["tb"] - p["tab"]) / (p["tab"] - p["ta"])) * p["ta"]
                   + ((p["tbc"] - p["tb"]) / (p["tc"] - p["tbc"])) * p["tc"])
                  / ((p["tb"] - p["tab"]) / (p["tab"] - p["ta"]) + (p["tbc"] - p["tb"]) / (p["tc"] - p["tbc"])),
        ta=r"Liquid A is at $#^\circ\text{C}$", tb=r"liquid B at $#^\circ\text{C}$",
        tc=r"liquid C at $#^\circ\text{C}$",
        tab=r"settle at $#^\circ\text{C}$, and equal masses of B and C",
        tbc=r"settle at $#^\circ\text{C}$. The temperature when"),
    "tx_heating_curve": _p11_spec((), _p11_heating_curve_judge, words=("ask",), text=True, ask=r"&"),
    "tx_phase_mixing": _p11_spec(
        (r"of steam at $100^\circ\text{C}$ is mixed with", "insulated vessel",
         "$L_F = 80", "$L_V = 540", "final equilibrium"),
        lambda p: (p["ms"] * 640 - p["mi"] * 80) / (p["ms"] + p["mi"]),
        ms=r"$#\,\text{kg}$ of steam", mi=r"mixed with $#\,\text{kg}$ of ice"),
    "tx_first_law_numeric": _p11_spec(
        ("ideal-gas system", "internal energy"), _p11_first_law_numeric_judge,
        counts={"k2": r"system does \$", "k1": r"internal energy changes by"},
        optional={"q": 0, "w": 0, "du": 0},
        q=r"absorbs $#\,\text{J}$ of heat", w=r"does $#\,\text{J}$ of work",
        du=r"$\Delta U = #\,\text{J}$"),
    "tx_gamma_from_f": _p11_spec(
        ("adiabatic index",), _p11_gamma_from_f_judge, words=("fshape",),
        raw={"fshape": r"(\d+|monoatomic|rigid diatomic|polyatomic)"}),
    "tx_isothermal_work": _p11_spec(
        ("expands isothermally until its volume is", "the work done by the gas is"),
        _p11_isothermal_work_judge,
        raw={"lnval": r"\\ln \d+ = ([\d.]+)", "lnarg": r"\\ln (\d+) ="},
        n=r"$#$ mol of an ideal gas", T=r"gas at $#\,\text{K}$ expands",
        lnv=r"volume is $#$ times"),
    "tx_isochoric_heat": _p11_spec(
        ("rigid vessel", "The heat absorbed is"),
        lambda p: p["n"] * (p["f"] / 2 * sp.Rational(8314, 1000)) * p["dt"],
        n=r"$#$ mol of a", f=r"($f = #$) in a rigid vessel",
        dt=r"$\Delta T = #\,\text{K}$"),
    "tx_adiabatic_work": _p11_spec(
        ("expands adiabatically, its temperature falling from", "The work done"),
        lambda p: p["n"] * (p["f"] / 2 * sp.Rational(8314, 1000)) * (p["t1"] - p["t2"]),
        n=r"$#$ mol of an ideal gas with", f=r"with $f = #$ degrees of freedom",
        t1=r"falling from $#\,\text{K}$ to", t2=r"to $#\,\text{K}$. The work done"),
    "tx_carnot_efficiency": _p11_spec(
        ("A Carnot engine works between a source at", "Its efficiency is"),
        lambda p: 1 - (p["tc"] + 273) / (p["th"] + 273),
        th=r"source at $#^\circ\text{C}$", tc=r"sink at $#^\circ\text{C}$"),
    "tx_carnot_work": _p11_spec(
        ("per cycle. The work output", "from the source per cycle"),
        lambda p: (1 - (p["tc"] + 273) / (p["th"] + 273)) * p["qh"],
        th=r"between $#^\circ\text{C}$ and", tc=r"and $#^\circ\text{C}$ absorbs",
        qh=r"absorbs $#\,\text{J}$ of heat"),
    "tx_refrigerator_cop": _p11_spec(
        ("Carnot refrigerator works between", "coefficient of performance"),
        _p11_refrigerator_judge, counts={"mode1": r"\\,\\text\{K\}\$ and"},
        raw={"th": r"between \$([\d.]+)(?:\^\\circ\\text\{C\}|\\,\\text\{K\})\$",
             "tc": r"and \$([\d.]+)(?:\^\\circ\\text\{C\}|\\,\\text\{K\})\$"}),
    "tx_cyclic_area": _p11_spec(
        ("clockwise rectangular cycle", "net work done by the gas in one cycle is"),
        lambda p: (p["p2"] - p["p1"]) * (p["v2"] - p["v1"]) * 100000,
        p1=r"rises from $# \times 10^5", p2=r"to $# \times 10^5\,\text{Pa}$ and",
        v1=r"volume from $#\,\text{m}^3$ to", v2=r"to $#\,\text{m}^3$. The net work"),
    "tx_second_law": _p11_spec((), _p11_second_law_judge, words=("ask",), text=True, ask=r"&"),
    "tx_free_expansion": _p11_spec((), _p11_free_expansion_judge, words=("ask",), text=True, ask=r"&"),
    "tx_adiabatic_temperature": _p11_spec(
        ("adiabatically until its volume is",), _p11_adiabatic_temperature_judge,
        words=("gamma", "vf"),
        raw={"gamma": r"\\gamma = (\\dfrac\{\d+\}\{\d+\})",
             "vf": r"volume is \$(\\dfrac\{\d+\}\{\d+\}|\d+)\$"},
        t1=r"at $#\,\text{K}$"),
    "tx_bulk_modulus": _p11_spec(
        ("adiabatic bulk modulus is",),
        lambda p: _p11_frac(p["gamma"]) * p["pbar"], words=("gamma",),
        raw={"gamma": r"\\gamma = (\\dfrac\{\d+\}\{\d+\})"},
        pbar=r"pressure of $#\,\text{bar}$"),
    "tx_isothermal_split": _p11_spec(
        ("In an isothermal expansion, an ideal gas",),
        lambda p: p["qa"] + p["qw"], optional={"qa": 0, "qw": 0},
        qa=r"absorbs $#\,\text{J}$ of heat", qw=r"does $#\,\text{J}$ of work"),
    # E07 Phase-20 tx templates
    "tx_comparator_angle": _e07_spec(
        ("open-loop comparator",), _e07_comparator_angle_judge,
        counts={"lo": r"output is low", "hi": r"output is high"},
        raw={"vrefp": r"reference \$v_- = ([^$]+)\$"},
        vm=r"$v_+ = #\sin\theta$"),
    "tx_transimpedance": _e07_spec(
        ("inverting node", "feedback resistor"),
        lambda p: -p["cur"] * p["rf"] / 1000,
        cur=r"pushes $#\,\text{mA}$", rg=r"A $#\,\Omega$ resistor connects",
        rf=r"$#\,\Omega$ feedback resistor connects"),
    "tx_phase_config": _e07_spec((), _e07_phase_judge, words=("ask",), text=True, ask=r"&"),
    "tx_summing_amp": _e07_spec(
        ("summing amplifier",),
        lambda p: -p["rf"] * (p["v1"] / p["r1"] + p["v2"] / p["r2"]),
        v1=r"$v_1 = #$", v2=r"$v_2 = #$", r1=r"$R_1 = #\,\text{k}\Omega$",
        r2=r"$R_2 = #\,\text{k}\Omega$", rf=r"$R_f = #\,\text{k}\Omega$"),
    "tx_subtractor": _e07_spec(
        ("subtractor amplifier",),
        lambda p: p["k"] * (p["v2"] - p["v1"]),
        k=r"differential gain of $#$", v1=r"$v_1 = #$", v2=r"$v_2 = #$"),
    "tx_integrator_dc": _e07_spec(
        ("integrator has", "DC input"),
        lambda p: -p["vin"] * p["t"] / (p["r"] * p["c"] / 1000),
        vin=r"$v_{in} = #$", r=r"$R = #\,\text{k}\Omega$",
        c=r"$C = #\,\mu\text{F}$", t=r"after $#$ s"),
    "tx_differentiator": _e07_spec(
        ("differentiator has",),
        lambda p: -(p["r"] * p["c"] / 1000) * p["slope"],
        r=r"$R = #\,\text{k}\Omega$", c=r"$C = #\,\mu\text{F}$",
        slope=r"increasing at $#$ V/s"),
    "tx_buffer": _e07_spec(
        ("voltage follower (buffer)",), lambda p: p["vin"],
        vin=r"A source of $#$ V"),
    "tx_saturation_clip": _e07_spec(
        ("rails",), _e07_saturation_judge,
        counts={"cfg0": r"non-inverting amplifier"},
        raw={"vin": r"v_\{in\} = (-?[\d.]+)"},
        r1=r"$R_1 = #\,\text{k}\Omega$", rf=r"$R_f = #\,\text{k}\Omega$",
        vsat=r"$\pm#$"),
    "tx_slew_freq": _e07_spec(
        ("slew rate",), lambda p: p["sr"] * 1000 / (2 * sp.pi * p["vm"]),
        sr=r"slew rate $#\,\text{V}/\mu\text{s}$", vm=r"peak voltage $#$ V"),
    "tx_gain_bandwidth": _e07_spec(
        ("unity-gain bandwidth",), _e07_gain_bandwidth_judge,
        counts={"kbw": r"closed-loop bandwidth is", "kgain": r"closed-loop gain is"},
        optional={"gain": 0, "bw": 0},
        ft=r"unity-gain bandwidth $#$ MHz", gain=r"closed-loop gain of $#$",
        bw=r"closed-loop bandwidth of $#$ kHz"),
    "tx_cmrr_ratio": _e07_spec(
        ("common-mode gain",), lambda p: (10 ** p["p"]) / p["ac"],
        p=r"$A_d = 10^{#}$", ac=r"$A_{cm} = #$"),
    "tx_input_resistance": _e07_spec(
        ("inverting amplifier has input resistor",), lambda p: p["r1"],
        r1=r"$R_1 = #\,\text{k}\Omega$", rf=r"$R_f = #\,\text{k}\Omega$"),
    "tx_noninverting_vo": _e07_spec(
        ("non-inverting amplifier has",),
        lambda p: (1 + p["rf"] / p["r1"]) * p["vin"],
        vin=r"$v_{in} = #$", r1=r"$R_1 = #\,\text{k}\Omega$",
        rf=r"$R_f = #\,\text{k}\Omega$"),
    "tx_feedback_fraction": _e07_spec(
        ("feedback network of a non-inverting amplifier",),
        lambda p: p["r1"] / (p["r1"] + p["rf"]),
        rf=r"$R_f = #\,\text{k}\Omega$ from the output",
        r1=r"$R_1 = #\,\text{k}\Omega$ from that node"),
    "tx_schmitt_threshold": _e07_spec(
        ("Schmitt trigger",),
        lambda p: p["vsat"] * p["r1"] / (p["r1"] + p["rf"]),
        vsat=r"saturates at $\pm#$ V",
        r1=r"$R_1 = #\,\text{k}\Omega$ from the non-inverting input to ground",
        rf=r"$R_f = #\,\text{k}\Omega$ from the output"),
    "tx_comparator_sign": _e07_spec(
        ("open-loop comparator",),
        _e07_comparator_sign_judge,
        vp=r"$v_+ = #$", vm=r"$v_- = #$", vsat=r"$\pm#$"),
    "tx_feedback_current": _e07_spec(
        ("inverting amplifier with",), lambda p: p["vin"] / p["r1"],
        vin=r"$v_{in} = #$", r1=r"$R_1 = #\,\text{k}\Omega$",
        rf=r"$R_f = #\,\text{k}\Omega$"),
    "tx_ideal_specs": _e07_spec((), _e07_ideal_judge, words=("ask",), text=True, ask=r"&"),
    "tx_virtual_short": _e07_spec((), _e07_virtual_judge, words=("ask",), text=True, ask=r"&"),
    "tx_config_elements": _e07_spec((), _e07_config_judge, words=("ask",), text=True, ask=r"&"),
    "tx_741_specs": _e07_spec((), _e07_741_judge, words=("ask",), text=True, ask=r"&"),
    # P11
    "thermo_heat": {
        "params": {"m": r"\$m=(\d+)", "c": r"\$c=(\d+)", "dT": r"\\Delta T=(\d+)"},
        "compute": lambda p: p["m"] * p["c"] * p["dT"],
    },
    "thermo_internal": {
        "params": {"n": r"\$n=(\d+)", "Cv": r"\$C_v=(\d+)", "dT": r"\\Delta T=(\d+)"},
        "compute": lambda p: p["n"] * p["Cv"] * p["dT"],
    },
    "thermo_work_isobaric": {
        "params": {"P": r"\$P=(\d+)", "dV": r"\\Delta V=(\d+)"},
        "compute": lambda p: p["P"] * p["dV"],
    },
    "thermo_mayer": {
        "params": {"Cv": r"\$C_v=(\d+)"},
        "compute": lambda p: p["Cv"] + sp.Rational(8314, 1000),
    },
    # P13
    "refr_snell_index": {
        "params": {"si": r"\\sin i=([^$]+)", "sr": r"\\sin r=([^$]+)"},
        "compute": lambda p: p["si"] / p["sr"],
    },
    "refr_speed": {
        "params": {"n": r"\$n=(\d+)"},
        "compute": lambda p: sp.Rational(3, p["n"]),
    },
    "refr_critical": {
        "params": {"n": r"\$n=(\d+)"},
        "compute": lambda p: sp.asin(sp.Rational(1, p["n"])),
    },
    "refr_index_speed": {
        "params": {"v": r"\$v=([^$]+)"},
        "compute": lambda p: sp.Rational(3, 1) * 10**8 / p["v"],
    },
    # P14
    "lens_image_distance": {
        "params": {"u": r"\$u=(-?\d+)", "f": r"\$f=(\d+)"},
        "compute": lambda p: 1 / (sp.Rational(1, p["f"]) + sp.Rational(1, p["u"])),
    },
    "lens_power": {
        "params": {"f": r"\$f=(\d+)"},
        "compute": lambda p: sp.Rational(100, p["f"]),
    },
    "lens_maker": {
        "params": {"n": r"\$n=([^$]+)", "R1": r"\$R_1=(\d+)", "R2": r"\$R_2=(-?\d+)"},
        "compute": lambda p: 1 / ((p["n"] - 1) * (sp.Rational(1, p["R1"]) - sp.Rational(1, p["R2"]))),
    },
    "lens_magnification": {
        "params": {"f": r"\$f=(\d+)", "u": r"\$u=(-?\d+)"},
        "compute": lambda p: (1 / (sp.Rational(1, p["f"]) + sp.Rational(1, p["u"]))) / p["u"],
    },
    # P15
    "photo_photon_energy": {
        "params": {"h": r"\$h=(\d+)", "nu": r"\\nu=(\d+)"},
        "compute": lambda p: p["h"] * p["nu"],
    },
    "photo_kinetic": {
        "params": {"h": r"\$h=(\d+)", "nu": r"\\nu=(\d+)", "phi": r"\\phi_0=(\d+)"},
        "compute": lambda p: p["h"] * p["nu"] - p["phi"],
    },
    "photo_stopping": {
        "params": {"h": r"\$h=(\d+)", "nu": r"\\nu=(\d+)", "phi": r"\\phi_0=(\d+)"},
        "compute": lambda p: p["h"] * p["nu"] - p["phi"],
    },
    "photo_threshold": {
        "params": {"phi": r"\\phi_0=(\d+)", "h": r"\$h=(\d+)"},
        "compute": lambda p: sp.Rational(p["phi"], p["h"]),
    },
    # C01
    "atom_debroglie": {
        "params": {"h": r"\$h=(\d+)", "p": r"\$p=(\d+)"},
        "compute": lambda p: sp.Rational(p["h"], p["p"]),
    },
    "atom_bohr_radius": {
        "params": {"a0": r"\$a_0=(\d+)", "n": r"\$n=(\d+)"},
        "compute": lambda p: p["n"] ** 2 * p["a0"],
    },
    "atom_orbital_energy": {
        "params": {"n": r"\$n=(\d+)"},
        "compute": lambda p: -sp.Rational(136, 10) / p["n"] ** 2,
    },
    "atom_shell_electrons": {
        "params": {"n": r"\$n=(\d+)"},
        "compute": lambda p: 2 * p["n"] ** 2,
    },
    # C02
    "bond_bond_order": {
        "params": {"bo": r"\$(\d+)\$ bonding electrons", "an": r"\$(\d+)\$ antibonding electrons"},
        "compute": lambda p: sp.Rational(p["bo"] - p["an"], 2),
    },
    "bond_formal_charge": {
        "params": {"val": r"valence electrons \$V=(\d+)", "lone": r"lone-pair electrons \$N=(\d+)", "bonds": r"\$B=(\d+)\$ bonding electrons"},
        "compute": lambda p: p["val"] - p["lone"] - sp.Rational(p["bonds"], 2),
    },
    "bond_electrons": {
        "params": {"bonds": r"\$B=(\d+)\$ covalent bonds"},
        "compute": lambda p: 2 * p["bonds"],
    },
    "bond_octet": {
        "params": {"val": r"\$V=(\d+)\$ valence electrons"},
        "compute": lambda p: 8 - p["val"],
    },
    # C03
    "acid_molarity": {
        "params": {"mol": r"contains \$n=(\d+)\$ moles", "V": r"in \$V=(\d+)"},
        "compute": lambda p: sp.Rational(p["mol"], p["V"]),
    },
    "acid_normality": {
        "params": {"eq": r"contains \$E=(\d+)\$ equivalents", "V": r"in \$V=(\d+)"},
        "compute": lambda p: sp.Rational(p["eq"], p["V"]),
    },
    "acid_moles_mass": {
        "params": {"mass": r"mass \$m=(\d+)", "MM": r"molar mass \$M=(\d+)"},
        "compute": lambda p: sp.Rational(p["mass"], p["MM"]),
    },
    "acid_ph": {
        "params": {"k": r"10\^\{-(\d+)\}"},
        "compute": lambda p: sp.Integer(p["k"]),
    },
    # C04
    "redox_oxnum": {
        "params": {"total": r"is \$(\S+)\$", "known": r"sum to \$(\S+)\$", "n": r"\$n=(\d+)\$ atoms"},
        "compute": lambda p: (p["total"] - p["known"]) / p["n"],
    },
    "redox_faraday": {
        "params": {"Z": r"\$Z=([^$]+)", "I": r"\$I=(\d+)", "t": r"\$t=(\d+)"},
        "compute": lambda p: p["Z"] * p["I"] * p["t"],
    },
    "redox_eqweight": {
        "params": {"MM": r"molar mass \$M=(\d+)", "nf": r"-factor \$n=(\d+)"},
        "compute": lambda p: sp.Rational(p["MM"], p["nf"]),
    },
    "redox_charge": {
        "params": {"I": r"\$I=(\d+)", "t": r"\$t=(\d+)"},
        "compute": lambda p: p["I"] * p["t"],
    },
    # C05
    "equil_kc": {
        "params": {"ca": r"\[A\]=([^$]+)", "cb": r"\[B\]=([^$]+)", "a": r"\$a=(\d+)", "b": r"\$b=(\d+)"},
        "compute": lambda p: p["cb"] ** p["b"] / p["ca"] ** p["a"],
    },
    "equil_alpha": {
        "params": {"C": r"\$C=(\d+)", "Kc": r"\$K_c=([^$]+)"},
        "compute": lambda p: (-p["Kc"] + sp.sqrt(p["Kc"] ** 2 + 4 * p["C"] * p["Kc"])) / (2 * p["C"]),
    },
    "equil_quotient": {
        "params": {"p": r"\$P=([^$]+)\$", "q": r"\$R=([^$]+)\$"},
        "compute": lambda p: p["p"] / p["q"],
    },
    "equil_kp_kc": {
        "params": {"Kc": r"\$K_c=([^$]+)", "RT": r"\$RT=(\d+)", "dn": r"\\Delta n=(\d+)"},
        "compute": lambda p: p["Kc"] * p["RT"] ** p["dn"],
    },
    # C08
    "org_dou": {
        "params": {"C": r"C_\{?(\d+)\}?", "H": r"H_\{?(\d+)\}?"},
        "compute": lambda p: sp.Rational(2 * p["C"] + 2 - p["H"], 2),
    },
    "org_alkane_h": {
        "params": {"n": r"\$n=(\d+)\$ carbon"},
        "compute": lambda p: 2 * p["n"] + 2,
    },
    "org_combustion_co2": {
        "params": {"n": r"\$n=(\d+)\$ carbon", "molecules": r"\$m=(\d+)\$ molecules"},
        "compute": lambda p: p["n"] * p["molecules"],
    },
    "org_molar_mass": {
        "params": {"C": r"C_\{?(\d+)\}?", "H": r"H_\{?(\d+)\}?", "O": r"O(?:_\{?(\d+)\}?)?(?=\$)"},
        "compute": lambda p: 12 * p["C"] + p["H"] + 16 * p["O"],
    },
    # E01
    "elec_ohms_law": {
        "params": {"R": r"\$R=(\d+)", "I": r"\$I=(\d+)"},
        "compute": lambda p: p["I"] * p["R"],
    },
    "elec_series_r": {
        "params": {"R1": r"\$R_1=(\d+)", "R2": r"\$R_2=(\d+)"},
        "compute": lambda p: p["R1"] + p["R2"],
    },
    "elec_parallel_r": {
        "params": {"R1": r"\$R_1=(\d+)", "R2": r"\$R_2=(\d+)"},
        "compute": lambda p: 1 / (sp.Rational(1, p["R1"]) + sp.Rational(1, p["R2"])),
    },
    "elec_wheatstone": {
        "params": {"R1": r"\$R_1=(\d+)", "R2": r"\$R_2=(\d+)", "R3": r"\$R_3=(\d+)"},
        "compute": lambda p: sp.Rational(p["R2"] * p["R3"], p["R1"]),
    },
    # E02
    "xfmr_ratio": {
        "params": {"N1": r"\$N_1=(\d+)", "N2": r"\$N_2=(\d+)"},
        "compute": lambda p: sp.Rational(p["N2"], p["N1"]),
    },
    "xfmr_v2": {
        "params": {"V1": r"\$V_1=(\d+)", "N1": r"\$N_1=(\d+)", "N2": r"\$N_2=(\d+)"},
        "compute": lambda p: sp.Rational(p["V1"] * p["N2"], p["N1"]),
    },
    "xfmr_current_ratio": {
        "params": {"I1": r"\$I_1=(\d+)", "I2": r"\$I_2=(\d+)"},
        "compute": lambda p: sp.Rational(p["I2"], p["I1"]),
    },
    "xfmr_copper_loss": {
        "params": {"I": r"\$I=(\d+)", "R": r"\$R=(\d+)"},
        "compute": lambda p: p["I"] ** 2 * p["R"],
    },
    # E03
    "mach_sync_speed": {
        "params": {"f": r"\$f=(\d+)", "P": r"\$P=(\d+)"},
        "compute": lambda p: sp.Rational(120 * p["f"], p["P"]),
    },
    "mach_back_emf": {
        "params": {"V": r"\$V=(\d+)", "Ia": r"\$I_a=(\d+)", "Ra": r"\$R_a=(\d+)"},
        "compute": lambda p: p["V"] - p["Ia"] * p["Ra"],
    },
    "mach_torque": {
        "params": {"P": r"\$P=(\d+)", "w": r"\$\\omega=(\d+)"},
        "compute": lambda p: sp.Rational(p["P"], p["w"]),
    },
    "mach_armature_current": {
        "params": {"V": r"\$V=(\d+)", "Eb": r"\$E_b=(\d+)", "Ra": r"\$R_a=(\d+)"},
        "compute": lambda p: sp.Rational(p["V"] - p["Eb"], p["Ra"]),
    },
    # E04
    "dc_rc_tau": {
        "params": {"R": r"\$R=(\d+)", "C": r"\$C=(\d+)"},
        "compute": lambda p: p["R"] * p["C"],
    },
    "dc_rl_tau": {
        "params": {"L": r"\$L=(\d+)", "R": r"\$R=(\d+)"},
        "compute": lambda p: sp.Rational(p["L"], p["R"]),
    },
    "dc_thevenin_r": {
        "params": {"R1": r"\$R_1=(\d+)", "R2": r"\$R_2=(\d+)"},
        "compute": lambda p: 1 / (sp.Rational(1, p["R1"]) + sp.Rational(1, p["R2"])),
    },
    "dc_current_divider": {
        "params": {"I": r"\$I=(\d+)", "R1": r"\$R_1=(\d+)", "R2": r"\$R_2=(\d+)"},
        "compute": lambda p: sp.Rational(p["I"] * p["R1"], p["R1"] + p["R2"]),
    },
    # E05
    "ac_rms": {
        "params": {"Vp": r"\$V_\{p\}=(\d+)"},
        "compute": lambda p: sp.Rational(p["Vp"]) / sp.sqrt(2),
    },
    "ac_xl": {
        "params": {"f": r"\$f=(\d+)", "L": r"\$L=(\d+)"},
        "compute": lambda p: 2 * sp.pi * p["f"] * p["L"],
    },
    "ac_xc": {
        "params": {"f": r"\$f=(\d+)", "C": r"\$C=([^$]+)"},
        "compute": lambda p: 1 / (2 * sp.pi * p["f"] * p["C"]),
    },
    "ac_rl_impedance": {
        "params": {"R": r"\$R=(\d+)", "XL": r"\$X_L=(\d+)"},
        "compute": lambda p: sp.sqrt(p["R"] ** 2 + p["XL"] ** 2),
    },
    # E06
    "semi_ic_beta": {
        "params": {"beta": r"\\beta=(\d+)", "IB": r"\$I_B=([^$]+)"},
        "compute": lambda p: p["beta"] * p["IB"],
    },
    "semi_alpha_beta": {
        "params": {"alpha": r"\\alpha=([^$]+)"},
        "compute": lambda p: p["alpha"] / (1 - p["alpha"]),
    },
    "semi_ie_ib": {
        "params": {"IE": r"\$I_E=(\d+)", "IB": r"\$I_B=([^$]+)"},
        "compute": lambda p: p["IE"] - p["IB"],
    },
    "semi_bias_current": {
        "params": {"V": r"\$V=(\d+)", "R": r"\$R=(\d+)"},
        "compute": lambda p: sp.Rational(p["V"], p["R"]),
    },
    # E08
    "dig_demorgan": {
        "params": {"a": r"\$A=(\d)", "b": r"\$B=(\d)", "c": r"\$C=(\d)"},
        "compute": lambda p: sp.Integer(1) if not (bool(p["a"]) and bool(p["b"]) and bool(p["c"])) else sp.Integer(0),
    },
    "dig_and_gate": {
        "params": {"a": r"\$A=(\d)", "b": r"\$B=(\d)", "c": r"\$C=(\d)"},
        "compute": lambda p: sp.Integer(1) if (bool(p["a"]) and bool(p["b"]) and bool(p["c"])) else sp.Integer(0),
    },
    "dig_or_gate": {
        "params": {"a": r"\$A=(\d)", "b": r"\$B=(\d)", "c": r"\$C=(\d)"},
        "compute": lambda p: sp.Integer(1) if (bool(p["a"]) or bool(p["b"]) or bool(p["c"])) else sp.Integer(0),
    },
    "dig_truth_rows": {
        "params": {"n": r"\$n=(\d+)\$ input"},
        "compute": lambda p: 2 ** p["n"],
    },
    "dig_minterms": {
        "params": {"n": r"\$n=(\d+)\$ variables"},
        "compute": lambda p: 2 ** p["n"],
    },
}


# Phase-20 P07: facts of the stem that select the law (number of free surfaces, radius or
# diameter, contact angle, immersion). A stem without them must not verify.
_P07_STEM_FACTS = {
    "sft_coalesce_energy_ratio": ["identical dr", "surface energy of"],
    "sft_split_energy_gain": ["A liquid drop of radius $R=", "breaks into"],
    "sft_split_work_symbolic": ["A liquid drop of ", "is divided into"],
    "sft_split_work_two_ways": ["liquid drop", "same liquid and size"],
    "sft_coalesce_released_numeric": ["liquid drops, each of radius $r=", "single drop"],
    "sft_coalesce_released_symbolic": ["drops has radius $r$", "into one drop"],
    "sft_coalesce_released_radical": ["droplets of radius $r$", "single raindrop"],
    "sft_bubble_expansion_work": ["A soap bubble is blown", " has grown from "],
    "sft_bubble_new_radius": ["A soap bubble of radius $r_1=", "The new radius is"],
    "sft_submerged_bubble_pressure": ["An air bubble of radius $r=", "exceeds the atmospheric pressure"],
    "sft_submerged_bubble_tension": ["air bubble of radius $r=", "gauge pressure"],
    "sft_common_surface_radius": ["Two bubbles blown from one soap solution have radii $a="],
    "sft_excess_pressure_volume_ratio": ["inside a soap bubble $A$", "inside a soap bubble $B$", "(volume of $A$) : (volume of $B$)"],
    "sft_absolute_pressure_volume_ratio": ["inside two soap bubbles", "$V_1:V_2$"],
    "sft_vacuum_bubbles_merge": ["soap bubbles of radii $r_1=", "vacuum", "isothermal"],
    "sft_concentric_bubble_radius": ["A soap bubble of radius $a=", "another soap bubble of radius $b=", "single soap bubble of radius $r$"],
    "sft_column_balances_bubble": ["inside a soap bubble", "The diameter of the bubble"],
    "sft_drop_tension_from_excess": ["inside a liquid drop of radius $r="],
    "sft_half_immersed_drop": ["spherical drop", "exactly half immersed", "the radius of the drop"],
    "sft_coalesce_energy_per_volume": ["liquid drops, each of radius $r=", "a drop of radius $R=", "per unit volume"],
    "sft_capillary_inclined": ["tube of radius $r=", "inclined to the vertical", "The length of the water column"],
    "sft_tension_from_capillary": ["tube of radius $r="],
    "sft_capillary_tangent_angle": ["tube of radius $r=", "on opposite sides", "with each other"],
    "sft_depression_rise_radius_ratio": ["is depressed by $h$", "rises by the same height $h$", "tube of radius $r_1$", "tube of radius $r_2$"],
    "sft_capillary_mass_scaling": ["mass of water", "tube of radius $r$", "of radius $kr$"],
    "sft_utube_level_difference": ["bores of diameters $d_1="],
    "sft_capillary_relation_set": ["zero angle of contact"],
    "sft_short_tube_meniscus": ["zero angle of contact", "tube of radius $r=", "above the water surface"],
    "sft_film_slider_force": ["A soap film"],
    "sft_ring_pull_force": ["wire ring of radius $r=", "angle of contact is $0^\\circ$"],
    "sft_floating_needle": ["needle of length $L="],
    "sft_film_area_work": ["plane soap film"],
    "sft_plates_film_force": ["between two glass plates"],
    "sft_dropper_mass": ["opening has radius $r="],
}


def _p07_require(phrases):
    return lambda s, p: all(x in s for x in phrases)


for _tpl, _phrases in _P07_STEM_FACTS.items():
    SPECS[_tpl]["check_stem"] = _p07_require(_phrases)

# Category-II opamp_facts: canonical statements and their truth as functions of params.
OPAMP_CANON = [
    "$\\text{The magnitude of the gain } |A_v| > 1$",
    "$\\text{The output is inverted relative to the input}$",
    "$\\text{There is no phase shift between input and output}$",
    "$\\text{Input impedance is approximately } R_1$",
]


def _eval_bool_latex(latex, a, b, c):
    """Evaluate a Category-II option (numeric '0'/'1' or symbolic Boolean) at (a,b,c).

    Translates the LaTeX Boolean expression (``\\overline{...}``, ``\\cdot``,
    ``+``) into Python and evaluates it, so every option is judged on its actual
    truth value under the stem's assignment — not on a literal string compare.
    Returns True/False, or None if it cannot be evaluated.
    """
    import re as _re
    s = latex.strip().strip("$")
    while "\\overline{" in s:
        i = s.rfind("\\overline{")
        j = i + len("\\overline{")
        depth = 1
        k = j
        while k < len(s) and depth:
            if s[k] == "{":
                depth += 1
            elif s[k] == "}":
                depth -= 1
            k += 1
        inner = s[j:k - 1]
        s = s[:i] + "not(" + inner + ")" + s[k:]
    s = s.replace("\\cdot", " and ").replace("+", " or ")
    s = _re.sub(r"\bA\b", str(bool(a)), s)
    s = _re.sub(r"\bB\b", str(bool(b)), s)
    s = _re.sub(r"\bC\b", str(bool(c)), s)
    try:
        return bool(eval(s, {"__builtins__": {}}, {}))
    except Exception:
        return None


# --------------------------------------------------------------------------- #
# M10 · ordinary differential equations — independent re-derivation helpers.
# Nothing here imports the generators: every quantity is rebuilt from the numbers
# the stem itself prints, by textbook routes (separation, integrating factors,
# the $1/f(D)$ rules, the singular solution of a Clairaut equation).
# --------------------------------------------------------------------------- #
def _m10_coeffs(op_expr):
    """Low-to-high coefficients of a constant-coefficient operator in $D$."""
    D = sp.Symbol("D")
    poly = sp.Poly(sp.expand(op_expr), D)
    return [poly.coeff_monomial(D ** i) for i in range(poly.degree() + 1)]


def _m10_fk(coeffs, k):
    """$f(k)$: the operator acting on $e^{kx}$."""
    return sum(c * k ** i for i, c in enumerate(coeffs))


def _m10_linear_iv(P, Q, x0, ics_at=0, ics_val=1):
    """Integrating-factor solution of $y' + P(x)y = Q(x)$, evaluated at $x_0$."""
    x = sp.Symbol("x")
    mu = sp.exp(sp.integrate(P(x), x))
    y = (sp.integrate(sp.simplify(mu * Q(x)), x) + sp.Symbol("C1")) / mu
    c1 = sp.solve(sp.Eq(y.subs(x, ics_at), ics_val), sp.Symbol("C1"))[0]
    return sp.simplify(y.subs(sp.Symbol("C1"), c1).subs(x, x0))


def _rederive_cat2(stem, options):
    """Return the expected correct letter set for the opamp_facts Cat-II template."""
    mRf = re.search(r"R_f=(\d+)", stem)
    mR1 = re.search(r"R_1=(\d+)", stem)
    if not (mRf and mR1):
        return None
    Rf, R1 = sp.Integer(mRf.group(1)), sp.Integer(mR1.group(1))
    truth = [Rf > R1, True, False, True]
    expected = set()
    for o in options:
        latex = o["latex"]
        if latex in OPAMP_CANON:
            if truth[OPAMP_CANON.index(latex)]:
                expected.add(o["id"])
        else:
            # unrecognized option statement: fail loudly rather than silently skip
            return None
    return expected


def _template_of(source_ref: str):
    m = re.search(r"generator (\w+)", source_ref or "")
    return m.group(1) if m else None


def _norm_txt(s: str) -> str:
    """Whitespace- and $-insensitive normalisation for text-keyed Cat-I
    options (P01 'text' SPECs)."""
    return re.sub(r"\s+", "", (s or "").replace("$", ""))


def _first_group(m):
    """First non-None capture group (alternation branches use separate groups)."""
    for g in m.groups():
        if g is not None:
            return g
    return None


def _extract_params(spec, stem):
    params = {}
    for name, pat in (spec.get("counts") or {}).items():
        params[name] = 1 if re.search(pat, stem) else 0
    optional = spec.get("optional") or {}
    raw_names = set(spec.get("raw") or ())
    # "strings": captures kept as plain Python str (no _tex_to_sympy pass) —
    # used by P01 text SPECs whose computes re-parse names/LaTeX themselves.
    str_names = set(spec.get("strings") or ())
    for name, pat in spec["params"].items():
        m = re.search(pat, stem)
        if not m:
            # a coefficient of 1 is simply not printed in these stems
            if name in optional:
                params[name] = sp.Integer(optional[name])
                continue
            return None
        # 'a'/'coeff' use an optional leading coefficient group; absence means 1.
        # 'O' in a Hill formula is a bare 'O' when its subscript is 1.
        if name in ("a", "coeff", "O"):
            g = _first_group(m)
            params[name] = sp.Integer(g) if g else sp.Integer(1)
            continue
        # Plain-string params (names, equations, lists) stay strings.
        if name in str_names:
            params[name] = _first_group(m)
            continue
        # Raw params (e.g. a pmatrix block) are kept as strings, not parsed.
        if name in RAW_PARAMS or name in raw_names:
            params[name] = _first_group(m)
            continue
        val = _first_group(m)
        if val is None:
            # a spec may pin the implied value of an unprinted capture (e.g. a
            # repeated factor whose power is suppressed in the stem text)
            defaults = spec.get("defaults") or {}
            if name in defaults:
                params[name] = sp.Integer(defaults[name])
                continue
            if name in optional:
                params[name] = sp.Integer(optional[name])
                continue
            return None
        defaults = spec.get("defaults")
        if defaults and name in defaults:
            stripped = (val or "").replace(" ", "")
            if stripped == "":
                params[name] = sp.Integer(defaults[name])
                continue
            if stripped == "+":
                params[name] = sp.Integer(1)
                continue
            if stripped == "-":
                params[name] = sp.Integer(-1)
                continue
        num = _latex_num(val)
        if num is None:
            return None
        flags = spec.get("stem_flags") or {}
        if name in flags and re.search(flags[name], stem):
            num = -num
        params[name] = num
    for name in raw_names:
        if name not in params:
            return None
        try:
            params[name[:-4] if name.endswith("_tex") else name] = _tex_to_sympy(params[name])
        except Exception:
            return None
    check_stem = spec.get("check_stem")
    if check_stem and not check_stem(stem, params):
        return None
    return params


def _verify_answer(q, fails):
    """Independently re-derive the expected answer and check it against key.correct."""
    where = f"{q['_sid']} · {q['id']}"
    tpl = _template_of(q["key"].get("sourceRef", ""))
    cat = q.get("category")
    options = q["options"]
    if cat == 2:
        if tpl == "opamp_facts":
            expected = _rederive_cat2(q["stemLatex"], options)
            if expected is None:
                fails.append(f"{where}: could not parse opamp_facts parameters")
                return
            if set(q["key"]["correct"]) != expected:
                fails.append(f"{where}: Cat-II key {q['key']['correct']} != re-derived {sorted(expected)}")
            return
        # Generic Cat-II: re-derive the expected boolean value via SPEC, then
        # evaluate EVERY option (numeric '0'/'1' or symbolic Boolean expression)
        # at the stem's input triple and key all options whose value matches.
        spec = SPECS.get(tpl)
        if not spec:
            fails.append(f"{where}: unhandled Cat-II template {tpl}")
            return
        params = _extract_params(spec, q["stemLatex"])
        if params is None:
            fails.append(f"{where}: could not extract parameters for {tpl} from stem")
            return
        try:
            expected = sp.simplify(spec["compute"](params))
        except Exception as e:
            fails.append(f"{where}: re-derivation error for {tpl}: {e}")
            return
        exp_val = bool(expected)
        a = bool(params.get("a", 0))
        b = bool(params.get("b", 0))
        c = bool(params.get("c", 0))
        matched = []
        for o in options:
            val = _eval_bool_latex(o["latex"], a, b, c)
            if val is None:
                # Phase 17: every Cat-II option must be individually judged;
                # an option that cannot be evaluated fails loudly (no silent skip)
                fails.append(f"{where}: Cat-II option {o['id']} could not be judged: {o['latex']!r}")
                continue
            if val == exp_val:
                matched.append(o["id"])
        if not matched:
            fails.append(f"{where}: no Cat-II option matches re-derived value {expected} (tpl {tpl})")
            return
        if set(q["key"]["correct"]) != set(matched):
            fails.append(f"{where}: Cat-II key {q['key']['correct']} != re-derived {matched} (tpl {tpl})")
        return
    spec = SPECS.get(tpl)
    if not spec:
        fails.append(f"{where}: no re-derivation spec for template {tpl!r}")
        return
    params = _extract_params(spec, q["stemLatex"])
    if params is None:
        fails.append(f"{where}: could not extract parameters for {tpl} from stem")
        return
    try:
        if spec.get("text"):
            # Text-keyed template (P01): compute(params, options) returns the
            # canonical option text or the set of correct option ids.
            expected = spec["compute"](params, options)
        else:
            expected = sp.simplify(spec["compute"](params))
    except Exception as e:
        fails.append(f"{where}: re-derivation error for {tpl}: {e}")
        return
    matched = []
    if spec.get("text"):
        if isinstance(expected, str):
            want = _norm_txt(expected)
            matched = [o["id"] for o in options
                       if _norm_txt(o["latex"]) == want]
        else:
            exp_ids = set(expected)
            known = {o["id"] for o in options}
            if not exp_ids <= known:
                fails.append(f"{where}: text judge returned unknown ids "
                             f"{sorted(exp_ids - known)} (tpl {tpl})")
                return
            matched = [o["id"] for o in options if o["id"] in exp_ids]
        if not matched:
            fails.append(f"{where}: no option matches re-derived text "
                         f"{expected!r} (tpl {tpl})")
            return
    else:
        # Collect ALL options whose value equals the re-derived answer under
        # sp.simplify. Cat-I must have exactly one — a second algebraically
        # equal option is a uniqueness violation (Finding #2).
        for o in options:
            v = _parse_value(o["latex"])
            if v is not None:
                try:
                    if sp.simplify(expected - v) == 0:
                        matched.append(o["id"])
                except Exception:
                    pass
        if not matched:
            fails.append(f"{where}: no option matches re-derived value {expected} (tpl {tpl})")
            return
    if set(matched) != set(q["key"]["correct"]):
        fails.append(f"{where}: key {q['key']['correct']} != re-derived correct {matched} (tpl {tpl})")


# --------------------------------------------------------------------------- #
# Phase 17 checks: figures/links, de-dupe, variety
# --------------------------------------------------------------------------- #
def _check_figures(questions, solutions, sid, fails):
    """Check figure references + forbidden raw links in one set's questions
    and their companion solutions (Finding #1)."""
    def scan_text(where, field, text):
        """Case-insensitive scan for raw <img> tags and examgoal links."""
        if not text:
            return
        low = text.lower()
        if "<img" in low:
            fails.append(f"{where}: raw <img> tag in {field}")
        if "examgoal" in low:
            fails.append(f"{where}: examgoal link in {field}")

    for q in questions:
        where = f"{sid} · {q.get('id', '?')}"
        figs = [q.get("stemFigure")] + [o.get("figure") for o in q.get("options", [])]
        for fig in figs:
            if not fig:
                continue
            src = fig.get("src", "")
            if not src:
                fails.append(f"{where}: figure object has no src")
                continue
            # Canonicalize the path BEFORE any containment/prefix check so
            # traversal segments (..) cannot bypass the _data/figures/ rule
            # or the official-paper-dir rule (Finding #1).
            rel = src.replace("\\", "/")
            rel = os.path.normpath(rel).replace("\\", "/")
            if rel.startswith("../") or rel.startswith("/"):
                fails.append(f"{where}: figure src {src!r} escapes _data/figures/")
                continue
            if not rel.startswith("_data/figures/"):
                fails.append(f"{where}: figure src {src!r} not under _data/figures/")
                continue
            # Bank figures must not reference the official PYQ paper figure dirs
            # (2022-2026); those belong to the official corpus, not this bank.
            parts = rel.split("/")
            if len(parts) >= 3 and parts[2] in ("2022", "2023", "2024", "2025", "2026"):
                fails.append(f"{where}: figure src {src!r} references official paper figure dir {parts[2]}")
                continue
            path = os.path.join(ROOT, rel)
            if not os.path.exists(path):
                fails.append(f"{where}: figure file missing: {src}")
                continue
            try:
                svg_text = open(path, encoding="utf-8").read()
                ET.fromstring(svg_text)
            except ET.ParseError as e:
                fails.append(f"{where}: figure {src} is not valid XML: {e}")
                continue
            if "viewBox" not in svg_text:
                fails.append(f"{where}: figure {src} lacks viewBox")
            if not fig.get("alt"):
                fails.append(f"{where}: figure {src} missing alt text")
            if re.search(r"#[0-9a-fA-F]{3,8}\b", svg_text):
                fails.append(f"{where}: figure {src} contains raw hex colour")

        # no raw <img> tags or examgoal links in question text fields
        scan_text(where, "stem", q.get("stemLatex", ""))
        for o in q.get("options", []):
            scan_text(where, f"option {o.get('id')}", o.get("latex", ""))
        # and in the companion solution (conceptSummary + step bodies)
        sol = solutions.get(q.get("id"))
        if sol:
            scan_text(where, "solution conceptSummary", sol.get("conceptSummary", ""))
            for st in sol.get("steps", []):
                scan_text(where, f"solution step {st.get('stepNumber')}", st.get("bodyLatex", ""))


def _check_orphan_svgs(bank_questions, fails):
    """Every SVG under _data/figures/ (recursively) must be referenced by a
    paper or a bank (Finding #1: os.walk, not depth-1 glob)."""
    referenced = set()
    for q in bank_questions:
        figs = [q.get("stemFigure")] + [o.get("figure") for o in q.get("options", [])]
        for fig in figs:
            if fig and fig.get("src"):
                referenced.add(os.path.normpath(os.path.join(ROOT, fig["src"])))
    for paper_path in glob.glob(os.path.join(ROOT, "_data", "papers", "*.json")):
        try:
            with open(paper_path, encoding="utf-8") as fh:
                for q in json.load(fh).get("questions", []):
                    figs = [q.get("stemFigure")] + [o.get("figure") for o in q.get("options", [])]
                    for fig in figs:
                        if fig and fig.get("src"):
                            referenced.add(os.path.normpath(os.path.join(ROOT, fig["src"])))
        except (OSError, json.JSONDecodeError):
            continue
    # Recursively walk the whole figures tree so orphans at depth 0 or >= 2
    # are caught (Finding #1).
    on_disk = set()
    figures_root = os.path.join(ROOT, "_data", "figures")
    for dirpath, _dirnames, filenames in os.walk(figures_root):
        for fname in filenames:
            if fname.endswith(".svg"):
                on_disk.add(os.path.normpath(os.path.join(dirpath, fname)))
    orphans = sorted(os.path.relpath(p, ROOT) for p in on_disk - referenced)
    if orphans:
        fails.append(f"orphan SVG(s) not referenced by any question: {orphans}")


def _norm_key(stem, options):
    """Normalized (stemLatex, options) de-dupe key: collapse whitespace and
    sort option values so option order does not affect the key (Finding #6)."""
    def norm(s):
        return re.sub(r"\s+", " ", (s or "")).strip()
    return (norm(stem), tuple(sorted(norm(o.get("latex", "")) for o in options)))


def _check_variety(unit_id, questions, fails):
    """Emitted difficulty spread must match the unit's declared generator difficulties."""
    try:
        sys.path.insert(0, os.path.join(CODE_ROOT, "scripts"))
        from generators.registry import REGISTRY
    except Exception as e:
        fails.append(f"{unit_id}: could not load generator registry for variety check: {e}")
        return
    declared = {cls.difficulty for (cls, _tpl) in REGISTRY if cls.unit_id == unit_id}
    if not declared:
        fails.append(f"{unit_id}: no generators registered for this unit")
        return
    emitted = {q.get("difficulty") for q in questions}
    if not emitted <= declared:
        undeclared = sorted(emitted - declared)
        fails.append(f"{unit_id}: emitted difficulty {undeclared} not declared by any generator")
    # every declared level must actually appear in the bank
    missing = sorted(declared - emitted)
    if missing:
        fails.append(f"{unit_id}: declared difficulty {missing} never emitted")
    # a bank must offer a multi-level mix (>= 2 distinct difficulties); a
    # single-level bank gives the learner no difficulty variety (Finding #6).
    if len(emitted) < 2:
        fails.append(f"{unit_id}: bank is single-level ({sorted(emitted)}); "
                     f"a multi-level difficulty mix is required")


# --------------------------------------------------------------------------- #
# File + manifest verification
# --------------------------------------------------------------------------- #
def verify_file(path: str):
    with open(path, encoding="utf-8") as fh:
        set_doc = json.load(fh)
    sid = set_doc["setId"]
    sol_path = os.path.join(SOL_DIR, f"practice-{sid}.solutions.json")
    if not os.path.exists(sol_path):
        return [f"{sid}: missing companion solutions file"]
    with open(sol_path, encoding="utf-8") as fh:
        sol_data = json.load(fh)
    solutions = sol_data.get("solutions", {})
    if sol_data.get("setId") != sid:
        return [f"{sid}: solutions file setId {sol_data.get('setId')!r} != {sid!r}"]

    fails = []
    questions = set_doc.get("questions", [])

    # schema lint: exact key set (docs/03 §2.5) — reject extra/missing fields
    if set(set_doc.keys()) != SET_KEYS:
        extra = sorted(set(set_doc.keys()) - SET_KEYS)
        missing = sorted(SET_KEYS - set(set_doc.keys()))
        if extra:
            fails.append(f"{sid}: set has extra field(s) {extra}")
        if missing:
            fails.append(f"{sid}: set missing field(s) {missing}")

    for f in ["setId", "sourceType", "setKind", "title", "subjectIds", "unitIds",
              "questionCount", "maxTwelfths", "recommendedMinutes", "authoringNote", "questions"]:
        if f not in set_doc:
            fails.append(f"{sid}: set missing field {f!r}")
    if set_doc.get("sourceType") != "unlimited-unit":
        fails.append(f"{sid}: set sourceType != unlimited-unit")
    if set_doc.get("setKind") != "unlimited-unit":
        fails.append(f"{sid}: set setKind != unlimited-unit")
    if set_doc.get("questionCount") != len(questions):
        fails.append(f"{sid}: questionCount {set_doc.get('questionCount')} != actual {len(questions)}")
    # Phase 15 acceptance: every unlimited-unit bank must carry >= 40 questions.
    if len(questions) < 40:
        fails.append(f"{sid}: only {len(questions)} questions (Phase 15 requires >= 40)")
    expected_max = sum(q.get("fullTwelfths", 0) for q in questions)
    if set_doc.get("maxTwelfths") != expected_max:
        fails.append(f"{sid}: maxTwelfths {set_doc.get('maxTwelfths')} != sum(fullTwelfths) {expected_max}")

    seen_ids = set()
    seen_stems = set()
    seen_pairs = set()
    all_solution_ids = set()
    qids_in_solutions = set()
    for idx, q in enumerate(questions, start=1):
        q["_sid"] = sid
        qid = q.get("id", "?")
        where = f"{sid} · {qid}"
        # schema lint: exact key set (docs/03 §2.5)
        if set(q.keys()) != Q_KEYS:
            extra = sorted(set(q.keys()) - Q_KEYS - {"_sid"})
            missing = sorted(Q_KEYS - set(q.keys()))
            if extra:
                fails.append(f"{where}: question has extra field(s) {extra}")
            if missing:
                fails.append(f"{where}: question missing field(s) {missing}")
        for f in Q_REQUIRED:
            if f not in q:
                fails.append(f"{where}: question missing field {f!r}")
        # qNumber sequence: 1..N in order
        if q.get("qNumber") != idx:
            fails.append(f"{where}: qNumber {q.get('qNumber')} != sequence position {idx}")
        if q.get("sourceType") != "unlimited-unit":
            fails.append(f"{where}: sourceType != unlimited-unit")
        if q.get("key", {}).get("keyTier") != "sympy-verified-original":
            fails.append(f"{where}: keyTier != sympy-verified-original")
        if q.get("difficulty") not in DIFFICULTIES:
            fails.append(f"{where}: difficulty {q.get('difficulty')!r} not in {DIFFICULTIES}")
        # type() is int (not bool) so JSON true/false is rejected (Finding #2)
        cat = q.get("category")
        if not (type(cat) is int and cat in (1, 2)):
            fails.append(f"{where}: category {cat!r} not in {{1, 2}}")
        if not isinstance(q.get("tags"), list) or not q.get("tags"):
            fails.append(f"{where}: tags must be a non-empty list")
        if qid in seen_ids:
            fails.append(f"{where}: DUPLICATE question id")
        seen_ids.add(qid)
        stem = q.get("stemLatex", "")
        if stem in seen_stems:
            fails.append(f"{where}: DUPLICATE stem within set")
        seen_stems.add(stem)
        # normalized (stem, options) de-dupe
        pair_key = _norm_key(stem, q.get("options", []))
        if pair_key in seen_pairs:
            fails.append(f"{where}: DUPLICATE (stem, options) pair after normalization")
        seen_pairs.add(pair_key)
        _check_latex(stem, where, fails)
        _nonempty(stem, where, "stemLatex", fails)
        cat = q.get("category")
        if cat == 1 and (q.get("fullTwelfths") != 12 or q.get("negativeTwelfths") != 3):
            fails.append(f"{where}: Cat-I twelfths mismatch")
        if cat == 2 and (q.get("fullTwelfths") != 24 or q.get("negativeTwelfths") != 0):
            fails.append(f"{where}: Cat-II twelfths mismatch")

        opts = q.get("options", [])
        if len(opts) != 4:
            fails.append(f"{where}: expected 4 options, got {len(opts)}")
        # option ids must be exactly A, B, C, D in order
        if [o.get("id") for o in opts] != ["A", "B", "C", "D"]:
            fails.append(f"{where}: option ids {[o.get('id') for o in opts]} != ['A','B','C','D']")
        # subject/unit consistency with the set
        if q.get("subjectId") not in set_doc.get("subjectIds", []):
            fails.append(f"{where}: subjectId {q.get('subjectId')!r} not in set subjectIds")
        if q.get("unitId") not in set_doc.get("unitIds", []):
            fails.append(f"{where}: unitId {q.get('unitId')!r} not in set unitIds")
        values = []
        for o in opts:
            if set(o.keys()) != OPT_KEYS:
                extra = sorted(set(o.keys()) - OPT_KEYS)
                missing = sorted(OPT_KEYS - set(o.keys()))
                if extra:
                    fails.append(f"{where}: option {o.get('id')} has extra field(s) {extra}")
                if missing:
                    fails.append(f"{where}: option {o.get('id')} missing field(s) {missing}")
            for f in OPT_REQUIRED:
                if f not in o:
                    fails.append(f"{where}: option missing field {f!r}")
            _check_latex(o.get("latex", ""), where, fails)
            _nonempty(o.get("latex", ""), where, f"option {o.get('id')} latex", fails)
            values.append(o.get("latex", ""))
        if cat == 1:
            tpl_g = _template_of(q.get("key", {}).get("sourceRef", ""))
            spec_g = SPECS.get(tpl_g) if tpl_g else None
            if spec_g is not None and spec_g.get("text"):
                # Text-keyed template: options are non-numeric by design; the
                # numeric finiteness gate is replaced by exact-string
                # distinctness (the re-derivation path then keys by string).
                if len(set(values)) != len(values):
                    fails.append(f"{where}: duplicate text option strings")
                num_values = [None] * len(values)
            else:
                num_values = [_parse_value(v) for v in values]
                for i, v in enumerate(num_values):
                    if not _finite(v):
                        fails.append(f"{where}: option {opts[i]['id']} value {opts[i]['latex']!r} is not a finite real")
            for i in range(len(num_values)):
                for j in range(i + 1, len(num_values)):
                    if num_values[i] is not None and num_values[j] is not None:
                        try:
                            if sp.simplify(num_values[i] - num_values[j]) == 0:
                                fails.append(f"{where}: options {opts[i]['id']} & {opts[j]['id']} have equal values after simplification")
                        except Exception:
                            pass
        else:
            if len(set(values)) != len(values):
                fails.append(f"{where}: duplicate Category-II option statements")

        correct = q.get("key", {}).get("correct", [])
        opt_ids = [o["id"] for o in opts]
        if set(q.get("key", {}).keys()) != KEY_KEYS:
            extra = sorted(set(q.get("key", {}).keys()) - KEY_KEYS)
            missing = sorted(KEY_KEYS - set(q.get("key", {}).keys()))
            if extra:
                fails.append(f"{where}: key has extra field(s) {extra}")
            if missing:
                fails.append(f"{where}: key missing field(s) {missing}")
        kstatus = q.get("key", {}).get("status")
        if kstatus != "active":
            fails.append(f"{where}: key.status {kstatus!r} != 'active'")
        if cat == 1 and len(correct) != 1:
            fails.append(f"{where}: Cat-I must have exactly one correct, got {correct}")
        if cat == 2 and not (1 <= len(correct) <= 4):
            fails.append(f"{where}: Cat-II must have 1..4 correct, got {correct}")
        for cl in correct:
            if cl not in opt_ids:
                fails.append(f"{where}: correct letter {cl} not among options")

        if qid not in solutions:
            fails.append(f"{where}: no companion solution")
        else:
            qids_in_solutions.add(qid)
            sol = solutions[qid]
            if set(sol.keys()) != SOL_KEYS:
                extra = sorted(set(sol.keys()) - SOL_KEYS)
                missing = sorted(SOL_KEYS - set(sol.keys()))
                if extra:
                    fails.append(f"{where}: solution has extra field(s) {extra}")
                if missing:
                    fails.append(f"{where}: solution missing field(s) {missing}")
            for f in SOL_REQUIRED:
                if f not in sol:
                    fails.append(f"{where}: solution missing field {f!r}")
            # steps must be a non-empty list (Finding #2)
            steps = sol.get("steps")
            if not isinstance(steps, list) or len(steps) < 1:
                fails.append(f"{where}: solution steps must be a non-empty list")
            if sol.get("verification", {}).get("method") != "sympy":
                fails.append(f"{where}: verification.method != sympy")
            vkeys = set(sol.get("verification", {}).keys())
            if vkeys != VERIFY_KEYS:
                extra = sorted(vkeys - VERIFY_KEYS)
                missing = sorted(VERIFY_KEYS - vkeys)
                if extra:
                    fails.append(f"{where}: verification has extra field(s) {extra}")
                if missing:
                    fails.append(f"{where}: verification missing field(s) {missing}")
            # verification metadata must be non-empty (Finding #2)
            verif = sol.get("verification", {})
            _nonempty(verif.get("verifiedAt"), where, "verification.verifiedAt", fails)
            _nonempty(verif.get("note"), where, "verification.note", fails)
            for si, st in enumerate(steps or [], start=1):
                if set(st.keys()) != STEP_KEYS:
                    extra = sorted(set(st.keys()) - STEP_KEYS)
                    missing = sorted(STEP_KEYS - set(st.keys()))
                    if extra:
                        fails.append(f"{where}: step {st.get('stepNumber')} has extra field(s) {extra}")
                    if missing:
                        fails.append(f"{where}: step {st.get('stepNumber')} missing field(s) {missing}")
                for f in STEP_REQUIRED:
                    if f not in st:
                        fails.append(f"{where}: step missing field {f!r}")
                # stepNumber must be sequential 1..len(steps) (Finding #2)
                if st.get("stepNumber") != si:
                    fails.append(f"{where}: step stepNumber {st.get('stepNumber')} != sequence position {si}")
                _nonempty(st.get("title"), where, f"step {st.get('stepNumber')} title", fails)
                _nonempty(st.get("bodyLatex"), where, f"step {st.get('stepNumber')} bodyLatex", fails)
                _check_latex(st.get("bodyLatex", ""), where, fails)
            _nonempty(sol.get("conceptSummary", ""), where, "conceptSummary", fails)
            _check_latex(sol.get("conceptSummary", ""), where, fails)

        # independent answer re-derivation
        _verify_answer(q, fails)

    all_solution_ids = set(solutions.keys())
    orphan_solution_ids = sorted(all_solution_ids - seen_ids)
    if orphan_solution_ids:
        fails.append(f"{sid}: solutions has orphan id(s) {orphan_solution_ids}")
    for q in questions:
        if q["id"] not in qids_in_solutions:
            fails.append(f"{sid}: question {q['id']} has no solution (overwritten?)")

    # Phase 17: figure references + forbidden raw links (per set + solutions)
    _check_figures(questions, solutions, sid, fails)
    # Phase 17: difficulty variety vs the unit's declared generators
    unit_id = (set_doc.get("unitIds") or [None])[0]
    if unit_id:
        _check_variety(unit_id, questions, fails)
    return fails


def verify_manifest():
    fails = []
    with open(os.path.join(ROOT, "_data", "manifest.json"), encoding="utf-8") as fh:
        manifest = json.load(fh)
    entries = manifest.get("practiceSets", [])
    seen = set()
    for e in entries:
        sid = e.get("setId")
        if sid in seen:
            fails.append(f"manifest: duplicate setId {sid}")
        seen.add(sid)
        # unlimited-unit-specific assertions only apply to unlimited-unit packs
        if e.get("sourceType") == "unlimited-unit":
            if e.get("setKind") != "unlimited-unit":
                fails.append(f"manifest · {sid}: setKind != unlimited-unit")
        p = os.path.join(ROOT, "_data", "practice-sets", f"{sid}.json")
        if not os.path.exists(p):
            fails.append(f"manifest · {sid}: set file missing")
            continue
        with open(p, encoding="utf-8") as fh:
            sdoc = json.load(fh)
        if e.get("questionCount") != sdoc.get("questionCount"):
            fails.append(f"manifest · {sid}: questionCount mismatch")
        if e.get("maxTwelfths") is not None and e.get("maxTwelfths") != sdoc.get("maxTwelfths"):
            fails.append(f"manifest · {sid}: maxTwelfths mismatch")
    return fails


def main():
    ap = argparse.ArgumentParser(
        description="Phase 17 QA harness: verify unlimited-unit practice banks.")
    ap.add_argument("--all", action="store_true",
                    help="verify every unlimited-unit bank (default: all files in the dir)")
    args = ap.parse_args()

    # Scope to unlimited-unit banks only (the harness validates this pack type).
    all_files = sorted(f for f in os.listdir(OUT_DIR) if f.endswith(".json"))
    files = []
    for fn in all_files:
        with open(os.path.join(OUT_DIR, fn), encoding="utf-8") as fh:
            if json.load(fh).get("sourceType") == "unlimited-unit":
                files.append(fn)
    total_fail = 0
    n_q = 0
    per_unit = []  # (setId, questionCount, failures) for the per-unit report
    global_ids = {}  # qid -> setId for cross-bank uniqueness (Finding #5/#3)
    # Seed global_ids with all official PYQ ids and non-unlimited practice-set
    # ids so a generated question reusing an official id is caught (Finding #3).
    for paper_path in glob.glob(os.path.join(ROOT, "_data", "papers", "*.json")):
        try:
            with open(paper_path, encoding="utf-8") as fh:
                for q in json.load(fh).get("questions", []):
                    pid = q.get("id")
                    if pid:
                        global_ids[pid] = "official-papers"
        except (OSError, json.JSONDecodeError):
            continue
    for fn in all_files:
        if fn in files:
            continue  # unlimited-unit banks are checked in the loop below
        try:
            with open(os.path.join(OUT_DIR, fn), encoding="utf-8") as fh:
                for q in json.load(fh).get("questions", []):
                    pid = q.get("id")
                    if pid:
                        global_ids[pid] = fn[:-len(".json")]
        except (OSError, json.JSONDecodeError):
            continue
    for fn in files:
        fail = verify_file(os.path.join(OUT_DIR, fn))
        with open(os.path.join(OUT_DIR, fn), encoding="utf-8") as fh:
            sdoc = json.load(fh)
            qcount = sdoc.get("questionCount", 0)
            for q in sdoc.get("questions", []):
                qid = q.get("id")
                if qid in global_ids:
                    fail.append(f"GLOBAL: duplicate question id {qid!r} "
                                f"(also in {global_ids[qid]})")
                else:
                    global_ids[qid] = fn[:-len(".json")]
        n_q += qcount
        sid = fn[:-len(".json")]
        per_unit.append((sid, qcount, len(fail)))
        if fail:
            total_fail += len(fail)
            print(f"[FAIL] {fn}")
            for f in fail:
                print("      ", f)
        else:
            print(f"[ok]   {fn}")
    mfail = verify_manifest()
    if mfail:
        total_fail += len(mfail)
        print("[FAIL] _data/manifest.json")
        for f in mfail:
            print("      ", f)
    else:
        print("[ok]   _data/manifest.json")

    # 42-unit coverage: every unlimited-unit bank on disk must be in the
    # manifest, every manifest entry must have a bank file, and all 42
    # canonical syllabus unit banks (from REGISTRY) must be present (Finding #3).
    with open(os.path.join(ROOT, "_data", "manifest.json"), encoding="utf-8") as fh:
        manifest_ids = {e.get("setId") for e in json.load(fh).get("practiceSets", [])
                        if e.get("sourceType") == "unlimited-unit"}
    on_disk_ids = {fn[:-len(".json")] for fn in files}
    missing_manifest = sorted(on_disk_ids - manifest_ids)
    missing_files = sorted(manifest_ids - on_disk_ids)
    # Canonical 42-unit set from the generator registry (test fixtures may
    # opt out via JELET_VERIFY_FIXTURE=1 to run on a subset).
    registry_ids = set()
    try:
        sys.path.insert(0, os.path.join(CODE_ROOT, "scripts"))
        from generators.registry import REGISTRY
        registry_ids = {"unlimited-" + cls.unit_id for (cls, _tpl) in REGISTRY}
    except Exception:
        pass
    missing_registry = []
    if registry_ids and not os.environ.get("JELET_VERIFY_FIXTURE"):
        missing_registry = sorted(registry_ids - on_disk_ids)
    if missing_manifest:
        total_fail += len(missing_manifest)
        print("[FAIL] banks not in manifest:")
        for sid in missing_manifest:
            print("      ", sid)
    if missing_files:
        total_fail += len(missing_files)
        print("[FAIL] manifest banks missing on disk:")
        for sid in missing_files:
            print("      ", sid)
    if missing_registry:
        total_fail += len(missing_registry)
        print("[FAIL] canonical 42-unit banks missing on disk:")
        for sid in missing_registry:
            print("      ", sid)
    if not missing_manifest and not missing_files and not missing_registry:
        cov = "{}/{} banks in manifest".format(len(on_disk_ids), len(manifest_ids))
        if registry_ids:
            cov += ", {}/{} canonical units".format(len(on_disk_ids), len(registry_ids))
        print("[ok]   unit coverage: " + cov)

    # Phase 17: orphan-SVG check (global, across all banks + papers)
    all_questions = []
    for fn in files:
        with open(os.path.join(OUT_DIR, fn), encoding="utf-8") as fh:
            all_questions.extend(json.load(fh).get("questions", []))
    ofail = []
    _check_orphan_svgs(all_questions, ofail)
    if ofail:
        total_fail += len(ofail)
        print("[FAIL] orphan SVGs")
        for f in ofail:
            print("      ", f)
    else:
        print("[ok]   orphan SVGs: 0")

    print("\nPer-unit pass counts:")
    for sid, count, nfail in per_unit:
        status = "ok" if nfail == 0 else f"{nfail} failures"
        print(f"  {sid:20s} {count:4d} questions  {status}")
    print(f"\nVerified {len(files)} practice-set files, {n_q} questions, {total_fail} failures.")
    return 0 if total_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
