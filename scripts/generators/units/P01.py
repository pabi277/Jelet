"""P01 · Units, Dimensions & Measurement — SymPy-verified procedural generators.

Unit conversions (km→m, g→kg), speed conversion (km/h→m/s), and density.
All answers are exact rationals derived with sympy.
"""
from __future__ import annotations
import re
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, build_options_text, latex_expr


class P01KmToM(BaseGenerator):
    unit_id = "P01"; subject_id = "PHYS"; template = "unit_km_to_m"
    difficulty = "easy"; tags = ["units-dimensions", "conversion"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 11]))
        val = sp.simplify(n * 1000)
        values = [val, n, n * 100, n * 10]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"A distance of ${n}\\,\\text{{km}}$ with $n={n}$ expressed in metres is",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$1\\,\\text{km}=1000\\,\\text{m}$, so $n\\,\\text{km}=1000n\\,\\text{m}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Multiply by the conversion factor",
                     "bodyLatex": f"${n}\\,\\text{{km}} = {n}\\cdot 1000\\,\\text{{m}} = {latex_expr(val)}\\,\\text{{m}}$."},
                ],
                "verification_note": f"sympy: n km = n*1000 m = {val}.",
            },
        }


class P01GToKg(BaseGenerator):
    unit_id = "P01"; subject_id = "PHYS"; template = "unit_g_to_kg"
    difficulty = "easy"; tags = ["units-dimensions", "conversion"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([2000, 3000, 4000, 5000, 6000, 7000, 8000, 9000, 10000, 11000]))
        val = sp.simplify(sp.Rational(n, 1000))
        values = [val, n, sp.Rational(n, 100), sp.Rational(n, 10)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"A mass of ${n}\\,\\text{{g}}$ with $n={n}$ expressed in kilograms is",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$1\\,\\text{kg}=1000\\,\\text{g}$, so $n\\,\\text{g}=\\dfrac{n}{1000}\\,\\text{kg}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Divide by 1000",
                     "bodyLatex": f"${n}\\,\\text{{g}} = \\frac{{{n}}}{{1000}}\\,\\text{{kg}} = {latex_expr(val)}\\,\\text{{kg}}$."},
                ],
                "verification_note": f"sympy: n g = n/1000 kg = {val}.",
            },
        }


class P01SpeedMs(BaseGenerator):
    unit_id = "P01"; subject_id = "PHYS"; template = "unit_speed_ms"
    difficulty = "medium"; tags = ["units-dimensions", "conversion"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([18, 36, 54, 72, 90, 108, 126, 144, 162, 180]))
        val = sp.simplify(sp.Rational(n * 5, 18))
        values = [val, sp.Rational(n, 3), sp.Rational(n, 10), sp.Rational(n * 5, 18) + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"A speed of ${n}\\,\\text{{km/h}}$ with $n={n}$ expressed in m/s is",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$1\\,\\text{km/h}=\\dfrac{5}{18}\\,\\text{m/s}$, so $n\\,\\text{km/h}=\\dfrac{5n}{18}\\,\\text{m/s}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the conversion factor",
                     "bodyLatex": f"${n}\\,\\text{{km/h}} = {n}\\cdot\\frac{{5}}{{18}}\\,\\text{{m/s}} = {latex_expr(val)}\\,\\text{{m/s}}$."},
                ],
                "verification_note": f"sympy: n km/h = 5n/18 m/s = {val}.",
            },
        }


class P01Density(BaseGenerator):
    unit_id = "P01"; subject_id = "PHYS"; template = "unit_density"
    difficulty = "easy"; tags = ["units-dimensions", "density"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([100, 200, 300, 400, 500, 600, 700, 800]))
        V = sp.Integer(rng.choice([10, 20, 25, 40, 50, 60, 75, 80]))
        rho = sp.simplify(sp.Rational(m, V))
        values = [rho, sp.Rational(V, m), m * V, rho + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [rho, rho + 1, rho - 1, rho + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A mass of ${m}\\,\\text{{g}}$ occupies a volume of ${V}\\,\\text{{cm}}^3$ with "
                f"$m={m}$, $V={V}$. The density is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\rho=\\dfrac{m}{V}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Divide mass by volume",
                     "bodyLatex": f"$\\rho = \\frac{{{m}}}{{{V}}} = {latex_expr(rho)}\\,\\text{{g/cm}}^3$."},
                ],
                "verification_note": f"sympy: rho = m/V = {rho}.",
            },
        }


# ---------------------------------------------------------------------------
# P01 shared tables & helpers (new families, Phase 20 unit cycle).
# NOTE: verify_bank.py keeps its own independent copies of the canonical
# formatters/judges below (SPEC "text" entries) — never import across.
# ---------------------------------------------------------------------------
# Quantity name -> (M, L, T) exponents of its dimensional formula.
P01_NAMED_DIMS = {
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
# Same-dimensions partner pairs for dim_same_as (positive form).
P01_SAME_AS_PARTNERS = {
    "impulse": "momentum", "momentum": "impulse",
    "torque": "energy", "energy": "torque",
    "pressure": "stress", "stress": "pressure",
    "frequency": "angular velocity", "angular velocity": "frequency",
}
# Group members sharing exactly the given dims (for the negative polarity).
P01_DIM_GROUPS = {
    (1, 1, -2): ["force", "weight", "tension", "thrust"],
    (1, 2, -2): ["energy", "work", "torque", "heat"],
}
# Symbol -> (M, L, T) for monomial expressions (dim_alt_base / consistency /
# unit_of_expression). Single-letter symbols only.
P01_SYM_DIMS = {
    "F": (1, 1, -2), "m": (1, 0, 0), "t": (0, 0, 1), "s": (0, 1, 0),
    "v": (0, 1, -1), "a": (0, 1, -2), "P": (1, 2, -3), "E": (1, 2, -2),
    "p": (1, 1, -1), "d": (1, -3, 0), "A": (0, 2, 0), "V": (0, 3, 0),
    "r": (0, 1, 0), "h": (0, 1, 0), "u": (0, 1, -1), "g": (0, 1, -2),
    "l": (0, 1, 0), "T": (0, 0, 1), "n": (0, 0, -1),
}
# Dimension formula choices used as dim_* distractors.
P01_DIM_CHOICES = [
    (1, 1, -2), (1, -1, -2), (1, 2, -3), (1, 2, -2), (1, 1, -1),
    (1, 0, -2), (1, -1, -1), (1, 2, -1), (0, 0, -1), (0, 1, -2),
    (0, 1, -1), (1, -3, 0), (0, 2, -1), (1, 0, -1), (2, 1, -2),
    (1, 1, -3), (0, 1, 0), (1, 0, 0), (0, 0, 1), (1, -2, -2),
]


def p01_dim_latex(a: int, b: int, c: int) -> str:
    """Canonical dimensional formula in M, L, T (factors with exponent 0 are
    dropped; exponent 1 is implicit). Both the generator and verify_bank's
    independent copy must produce byte-identical strings."""
    parts = []
    for sym, e in (("M", a), ("L", b), ("T", c)):
        if e == 0:
            continue
        parts.append(sym if e == 1 else f"{sym}^{{{e}}}")
    return "".join(parts) if parts else "1"


def p01_parse_monomial(body: str):
    """Parse a canonical monomial like `F t^{2} v^{-1}` (space-separated
    single-letter symbols with optional integer exponents) into a symbol ->
    exponent dict. Returns None when the body is not a clean monomial."""
    body = body.strip()
    if not body:
        return None
    out = {}
    pos = 0
    for tok in body.split():
        mm = re.fullmatch(r"([A-Za-z])(?:\^\{(-?\d+)\})?", tok)
        if mm is None:
            return None
        sym, exp = mm.group(1), mm.group(2)
        if sym in out:
            return None
        out[sym] = int(exp) if exp is not None else 1
        pos += 1
    return out if pos else None


def p01_monomial_dims(body: str):
    """(M, L, T) exponents of a canonical monomial, or None if unparseable
    or it references an unknown symbol."""
    mono = p01_parse_monomial(body)
    if mono is None:
        return None
    a = b = c = 0
    for sym, e in mono.items():
        dims = P01_SYM_DIMS.get(sym)
        if dims is None:
            return None
        a += dims[0] * e
        b += dims[1] * e
        c += dims[2] * e
    return (a, b, c)


def p01_sigfigs(num_str: str) -> int:
    """Significant-figure count of a plain decimal / scientific notation
    string (no LaTeX): '0.0650' -> 4, '6.020e23' mantissa counted, etc."""
    s = num_str.strip().lstrip("+-")
    if "e" in s.lower():
        s = s.lower().split("e")[0]
    if "." in s:
        body = s.lstrip("0")
        if body.startswith("."):
            body = body[1:]
        return len(body.replace(".", ""))
    body = s.lstrip("0")
    return len(body) if body else 1


def p01_decimal_places(num_str: str) -> int:
    s = num_str.strip().lstrip("+-")
    if "e" in s.lower():
        s = s.lower().split("e")[0]
    return len(s.split(".")[1]) if "." in s else 0


def p01_fmt_num(r) -> str:
    """Plain-string rendering of a sympy Rational for stems: integers stay
    integers, terminating decimals keep at most 3 places, no exponent."""
    r = sp.nsimplify(r)
    if r.is_integer:
        return str(int(r))
    s = str(float(r))
    if "e" in s:
        s = f"{float(r):.6f}".rstrip("0").rstrip(".")
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s


class P01DimParamsEquation(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE-2026 001·002 Bernoulli; WBJEE-2026 PC Q24;
    repo 2022/2023/2025 Q41): dimensions of a parameter inside a given
    physical relation via homogeneity."""

    unit_id = "P01"; subject_id = "PHYS"; template = "dim_params_equation"
    difficulty = "medium"; tags = ["units-dimensions", "dimensional-analysis"]

    RELATIONS = [
        ("s = u t + \\dfrac{1}{2} a t^{2}", "a", (0, 1, -2)),
        ("P + \\dfrac{1}{2} \\rho v^{2} + \\rho g h = \\text{constant}", "P", (1, -1, -2)),
        ("E = \\dfrac{p^{2}}{2 m}", "p", (1, 1, -1)),
        ("F = \\dfrac{G m_{1} m_{2}}{r^{2}}", "G", (-1, 3, -2)),
        ("T = 2 \\pi \\sqrt{\\dfrac{l}{g}}", "g", (0, 1, -2)),
        ("v = u + a t", "a", (0, 1, -2)),
    ]

    def make(self, rng: SeededRNG):
        rel, param, dims = rng.choice(self.RELATIONS)
        correct = p01_dim_latex(*dims)
        pool = [p01_dim_latex(*d) for d in P01_DIM_CHOICES
                if p01_dim_latex(*d) != correct]
        distractors = rng.sample(pool, 3)
        options, letters = build_options_text(
            rng, [correct] + distractors, [0])
        return {
            "stem": (f"The physical relation ${rel}$ holds between the "
                     f"quantities involved. The dimensions of ${param}$ "
                     f"(in terms of $M$, $L$ and $T$) are"),
            "options": options,
            "correct_letters": letters,
            "solution": {
                "conceptSummary": ("Dimensional homogeneity: every term of a "
                                   "valid relation has the same dimensions."),
                "steps": [
                    {"stepNumber": 1, "title": "Isolate the parameter",
                     "bodyLatex": (f"Rewrite the relation so that ${param}$ "
                                   f"stands alone; every remaining factor keeps "
                                   f"its own dimensions.")},
                    {"stepNumber": 2, "title": "Combine the dimensions",
                     "bodyLatex": (f"Multiplying and dividing the dimensions of "
                                   f"the remaining quantities gives "
                                   f"${correct}$.")},
                ],
                "verification_note": (f"sympy-independent: relation terms "
                                      f"homogeneous -> dims({param}) = {correct}."),
            },
        }


class P01DimMatch(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026: JEE-004, JEE-008, JEE-011, JEE-018): List-I /
    List-II matching of quantities against dimensional formulae."""

    unit_id = "P01"; subject_id = "PHYS"; template = "dim_match"
    difficulty = "hard"; tags = ["units-dimensions", "matching"]

    QUANTITY_DIMS = [
        ("pressure", (1, -1, -2)), ("power", (1, 2, -3)),
        ("impulse", (1, 1, -1)), ("density", (1, -3, 0)),
        ("force", (1, 1, -2)), ("energy", (1, 2, -2)),
        ("viscosity", (1, -1, -1)), ("angular momentum", (1, 2, -1)),
        ("acceleration", (0, 1, -2)), ("velocity", (0, 1, -1)),
        ("frequency", (0, 0, -1)), ("surface tension", (1, 0, -2)),
    ]
    ROMAN = ["I", "II", "III", "IV"]

    def make(self, rng: SeededRNG):
        picks = rng.sample(self.QUANTITY_DIMS, 4)
        dims_to_roman = {}
        for i, (_name, dims) in enumerate(picks):
            dims_to_roman[dims] = self.ROMAN[i]  # List-II is shuffled below
        # List-II: the four dims in a shuffled label order.
        dim_list = [d for (_n, d) in picks]
        rng.shuffle(dim_list)
        ll_of = {d: self.ROMAN[i] for i, d in enumerate(dim_list)}
        correct_pairs = [f"{self.ROMAN[i]}-{ll_of[picks[i][1]]}"
                         for i in range(4)]
        correct = ", ".join(correct_pairs)
        # Distractors: swap the partners of two adjacent positions.
        base = [ll_of[picks[i][1]] for i in range(4)]
        distractors = []
        for k in range(3):
            sw = list(base)
            sw[k], sw[k + 1] = sw[k + 1], sw[k]
            distractors.append(", ".join(
                f"{self.ROMAN[i]}-{sw[i]}" for i in range(4)))
        options, letters = build_options_text(
            rng, [correct] + distractors, [0])
        li_cells = " \\quad ".join(
            f"\\text{{{self.ROMAN[i]}. {picks[i][0]}}}" for i in range(4))
        ll_cells = " \\quad ".join(
            f"\\text{{{self.ROMAN[i]}.}} {p01_dim_latex(*dim_list[i])}"
            for i in range(4))
        return {
            "stem": ("Match the quantities in List-I with their dimensional "
                     f"formulae in List-II. List-I: ${li_cells}$ "
                     f"List-II: ${ll_cells}$"),
            "options": options,
            "correct_letters": letters,
            "solution": {
                "conceptSummary": ("Write each quantity's dimensions in "
                                   "M, L, T and pair the equal formulae."),
                "steps": [
                    {"stepNumber": 1, "title": "Dimensions of List-I",
                     "bodyLatex": ("; ".join(
                         f"$\\text{{{n}}}$ is ${p01_dim_latex(*d)}$"
                         for n, d in picks)) + "."},
                    {"stepNumber": 2, "title": "Pair with List-II",
                     "bodyLatex": (f"Equating formulae gives the matching "
                                   f"${correct}$.")},
                ],
                "verification_note": (f"pairing = {correct} by dimension "
                                      f"equality; distractors swap partners."),
            },
        }


class P01DimDirect(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE-SOLVED-021 (2024) pressure, WBJEE-SOLVED-135
    (2020) velocity): direct 'dimensions of X are ...'."""

    unit_id = "P01"; subject_id = "PHYS"; template = "dim_direct"
    difficulty = "easy"; tags = ["units-dimensions", "dimensional-analysis"]

    def make(self, rng: SeededRNG):
        name, dims = rng.choice(list(P01_NAMED_DIMS.items()))
        correct = p01_dim_latex(*dims)
        pool = [p01_dim_latex(*d) for d in P01_DIM_CHOICES
                if p01_dim_latex(*d) != correct]
        distractors = rng.sample(pool, 3)
        options, letters = build_options_text(
            rng, [correct] + distractors, [0])
        return {
            "stem": (f"The dimensions of $\\text{{{name}}}$ (in terms of "
                     f"$M$, $L$ and $T$) are"),
            "options": options,
            "correct_letters": letters,
            "solution": {
                "conceptSummary": (f"$\\text{{{name}}}$ is built from base "
                                   f"quantities; collect the M, L, T powers."),
                "steps": [
                    {"stepNumber": 1, "title": "Decompose into base quantities",
                     "bodyLatex": (f"Express $\\text{{{name}}}$ through mass, "
                                   f"length and time only.")},
                    {"stepNumber": 2, "title": "Collect the powers",
                     "bodyLatex": (f"Adding exponents of each base quantity "
                                   f"gives ${correct}$.")},
                ],
                "verification_note": f"sympy-independent: dims = {correct}.",
            },
        }


class P01DimSameAs(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE-SOLVED-124 impulse, WBJEE-2025 PC Q7,
    JELET-2018 Q71 negative polarity): 'dimension of X is the same as ...'
    with an explicit NOT variant."""

    unit_id = "P01"; subject_id = "PHYS"; template = "dim_same_as"
    difficulty = "easy"; tags = ["units-dimensions", "dimensional-analysis"]

    def make(self, rng: SeededRNG):
        neg = bool(rng.choice([False, False, True]))
        if neg:
            group_dims = rng.choice(list(P01_DIM_GROUPS))
            group = P01_DIM_GROUPS[group_dims]
            target = rng.choice(group)
            others = [g for g in group if g != target]
            wrong_dims = [d for d in P01_DIM_CHOICES if d != group_dims]
            diff = rng.choice([n for n, dd in P01_NAMED_DIMS.items()
                               if dd in wrong_dims])
            values = others + [diff]
        else:
            target = rng.choice(list(P01_SAME_AS_PARTNERS))
            partner = P01_SAME_AS_PARTNERS[target]
            tdims = P01_NAMED_DIMS[target]
            others = rng.sample(
                [n for n, dd in P01_NAMED_DIMS.items()
                 if dd != tdims and n != target and n != partner], 3)
            values = [partner] + others
        assert len(set(values)) == 4, values
        # canonical position 0 holds the keyed text
        if neg:
            keyed = diff
            key_idx = values.index(diff)
        else:
            keyed = partner
            key_idx = 0
        options, letters = build_options_text(
            rng, [f"\\text{{{v}}}" for v in values], [key_idx])
        not_mark = " $\\text{NOT}$" if neg else ""
        return {
            "stem": (f"The dimensions of $\\text{{{target}}}$ are{not_mark} "
                     f"the same as those of"),
            "options": options,
            "correct_letters": letters,
            "solution": {
                "conceptSummary": ("Quantities share a dimension exactly when "
                                   "their M, L, T triples are identical."),
                "steps": [
                    {"stepNumber": 1, "title": "Dimensions of the given quantity",
                     "bodyLatex": (f"$\\text{{{target}}}$ has dimensions "
                                   f"${p01_dim_latex(*P01_NAMED_DIMS[target])}$.")},
                    {"stepNumber": 2, "title": "Compare with the options",
                     "bodyLatex": (
                         f"Only $\\text{{{keyed}}}$ has the same "
                         f"triple (the rest differ)." if not neg else
                         f"Only $\\text{{{keyed}}}$ has a different "
                         f"triple; the other three match "
                         f"$\\text{{{target}}}$, so it is the exception "
                         f"keyed.")},
                ],
                "verification_note": (f"sympy-independent: dims(target) = "
                                      f"{p01_dim_latex(*P01_NAMED_DIMS[target])}; "
                                      f"key = {keyed}."),
            },
        }


class P01DimAltBase(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE-014 G via constants, JEE-020 base units,
    repo 2024 Q41 express mass via F, t, v): express a quantity in terms of
    a given pair of others."""

    unit_id = "P01"; subject_id = "PHYS"; template = "dim_alt_base"
    difficulty = "hard"; tags = ["units-dimensions", "dimensional-analysis"]

    PATTERNS = [
        ("m", "F", "a", "F a^{-1}"),
        ("P", "F", "v", "F v"),
        ("E", "F", "s", "F s"),
        ("a", "v", "t", "v t^{-1}"),
        ("p", "F", "t", "F t"),
        ("E", "m", "v", "m v^{2}"),
        ("P", "E", "t", "E t^{-1}"),
        ("F", "m", "a", "m a"),
        ("s", "v", "t", "v t"),
        ("p", "m", "v", "m v"),
    ]

    @staticmethod
    def _all_variants(mono: str, target_dims, blocks):
        """Wrong-but-well-formed monomials over the same blocks whose
        dimensions differ from the target's."""
        parsed = p01_parse_monomial(mono)
        syms = sorted(parsed)
        cands = []

        def fmt(p):
            return " ".join(
                k if p[k] == 1 else f"{k}^{{{p[k]}}}" for k in sorted(p))

        s0 = syms[0]
        for delta in (1, -1, 2, -2, 3):
            p2 = dict(parsed)
            p2[s0] = p2[s0] + delta
            cands.append(fmt(p2))
        if len(syms) > 1:
            s1 = syms[1]
            for delta in (1, -1, 2):
                p5 = dict(parsed)
                p5[s1] = p5[s1] + delta
                cands.append(fmt(p5))
            p3 = {syms[0]: parsed[syms[1]], syms[1]: parsed[syms[0]]}
            cands.append(fmt(p3))
        p4 = {k: -v for k, v in parsed.items()}
        cands.append(fmt(p4))
        out = []
        for body in cands:
            parsed2 = p01_parse_monomial(body)
            d = p01_monomial_dims(body)
            if (body != mono and d is not None and d != target_dims
                    and set(parsed2) <= set(blocks)
                    and all(e != 0 for e in parsed2.values())
                    and body not in out):
                out.append(body)
        return out

    def make(self, rng: SeededRNG):
        target, b1, b2, correct = rng.choice(self.PATTERNS)
        target_dims = P01_SYM_DIMS[target]
        cands = self._all_variants(correct, target_dims, (b1, b2))
        assert len(cands) >= 3, (correct, cands)
        distractors = cands[:3]
        options, letters = build_options_text(
            rng, [correct] + distractors, [0])
        return {
            "stem": (f"Which of the following expresses ${target}$ in terms "
                     f"of ${b1}$ and ${b2}$?"),
            "options": options,
            "correct_letters": letters,
            "solution": {
                "conceptSummary": ("Both sides of a valid expression must "
                                   "share dimensions; solve for the target."),
                "steps": [
                    {"stepNumber": 1, "title": "Target dimensions",
                     "bodyLatex": (f"${target}$ has dimensions "
                                   f"${p01_dim_latex(*target_dims)}$.")},
                    {"stepNumber": 2, "title": "Test the candidates",
                     "bodyLatex": (f"Combining ${b1}$ and ${b2}$ with integer "
                                   f"powers reproduces ${correct}$.")},
                ],
                "verification_note": (f"sympy-independent: dims({target}) = "
                                      f"{p01_dim_latex(*target_dims)}; key = "
                                      f"{correct}."),
            },
        }


class P01DimExponentCombo(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026: JEE-016, 2a-b+c of the given expression's
    dimensions M^a L^b T^c): numeric combination of the exponents."""

    unit_id = "P01"; subject_id = "PHYS"; template = "dim_exponent_combo"
    difficulty = "medium"; tags = ["units-dimensions", "dimensional-analysis"]

    QUANTITIES = [
        ("u = \\dfrac{1}{2}\\varepsilon_0 E^{2}", (1, -1, -2)),
        ("F v", (1, 2, -3)),
        ("m g h", (1, 2, -2)),
        ("F s", (1, 2, -2)),
        ("\\dfrac{m v}{t}", (1, 1, -2)),
        ("\\rho v^{2}", (1, -1, -2)),
        ("E t^{-1}", (1, 2, -3)),
    ]
    COMBOS = ["2a - b + c", "a + b + c", "a - b - c", "3a + b - 2c",
              "2a + b - c", "a + 2b + c"]

    @staticmethod
    def _eval_combo(expr: str, a, b, c) -> int:
        m = re.fullmatch(r"(\d+)?a\s*([+-])\s*(\d+)?b\s*([+-])\s*(\d+)?c",
                         expr.strip())
        assert m, expr
        n1 = int(m.group(1) or 1)
        n2 = int(m.group(3) or 1)
        n3 = int(m.group(5) or 1)
        val = n1 * a
        val = val + n2 * b if m.group(2) == "+" else val - n2 * b
        val = val + n3 * c if m.group(4) == "+" else val - n3 * c
        return int(val)

    def make(self, rng: SeededRNG):
        expr, dims = rng.choice(self.QUANTITIES)
        combo = rng.choice(self.COMBOS)
        a, b, c = dims
        ans = self._eval_combo(combo, a, b, c)
        values = [sp.Integer(ans), sp.Integer(ans + 1),
                  sp.Integer(ans - 1), sp.Integer(ans + 2)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [sp.Integer(ans), sp.Integer(ans + 1),
                      sp.Integer(ans - 1), sp.Integer(ans + 3)]
        options, letters = build_options(rng, values, [0])
        return {
            "stem": (f"The quantity ${expr}$ has dimensions "
                     f"$M^{{a}}L^{{b}}T^{{c}}$. If $k = {combo}$, then $k$ "
                     f"equals"),
            "options": options,
            "correct_letters": letters,
            "solution": {
                "conceptSummary": ("Write the expression's dimensions in "
                                   "M, L, T, then evaluate the combination."),
                "steps": [
                    {"stepNumber": 1, "title": "Find a, b, c",
                     "bodyLatex": (f"${expr}$ has dimensions "
                                   f"${p01_dim_latex(*dims)}$, so "
                                   f"$a={a}$, $b={b}$, $c={c}$.")},
                    {"stepNumber": 2, "title": "Evaluate the combination",
                     "bodyLatex": (f"$k = {combo} = {ans}$.")},
                ],
                "verification_note": (f"sympy-independent: combo {combo} at "
                                      f"({a},{b},{c}) = {ans}."),
            },
        }


class P01UnitOfExpression(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026: JEE-003, SI unit of a composite expression):
    the SI unit of a mechanical monomial."""

    unit_id = "P01"; subject_id = "PHYS"; template = "unit_of_expression"
    difficulty = "easy"; tags = ["units-dimensions", "si-units"]

    EXPRS = [
        ("v^{2} a^{-1}", "\\text{m}", (0, 1, 0)),
        ("a t", "\\text{m/s}", (0, 1, -1)),
        ("F m^{-1}", "\\text{m}/\\text{s}^{2}", (0, 1, -2)),
        ("P E^{-1}", "\\text{Hz}", (0, 0, -1)),
        ("F s", "\\text{J}", (1, 2, -2)),
        ("E t^{-1}", "\\text{W}", (1, 2, -3)),
        ("P F^{-1}", "\\text{m/s}", (0, 1, -1)),
        ("F v", "\\text{W}", (1, 2, -3)),
        ("s t^{-1}", "\\text{m/s}", (0, 1, -1)),
        ("F A^{-1}", "\\text{Pa}", (1, -1, -2)),
        ("m", "\\text{kg}", (1, 0, 0)),
        ("t", "\\text{s}", (0, 0, 1)),
    ]
    UNITS = [
        ("\\text{m}", (0, 1, 0)), ("\\text{s}", (0, 0, 1)),
        ("\\text{kg}", (1, 0, 0)), ("\\text{m/s}", (0, 1, -1)),
        ("\\text{m}/\\text{s}^{2}", (0, 1, -2)), ("\\text{N}", (1, 1, -2)),
        ("\\text{J}", (1, 2, -2)), ("\\text{W}", (1, 2, -3)),
        ("\\text{Pa}", (1, -1, -2)), ("\\text{Hz}", (0, 0, -1)),
    ]

    def make(self, rng: SeededRNG):
        expr, unit, udims = rng.choice(self.EXPRS)
        wrong = [u for (u, d) in self.UNITS if d != udims]
        distractors = rng.sample(wrong, 3)
        options, letters = build_options_text(
            rng, [unit] + distractors, [0])
        return {
            "stem": f"The SI unit of ${expr}$ is",
            "options": options,
            "correct_letters": letters,
            "solution": {
                "conceptSummary": ("Reduce the expression to M, L, T and read "
                                   "off the coherent SI unit with those "
                                   "dimensions."),
                "steps": [
                    {"stepNumber": 1, "title": "Dimensions of the expression",
                     "bodyLatex": (f"${expr}$ has dimensions "
                                   f"${p01_dim_latex(*p01_monomial_dims(expr))}$.")},
                    {"stepNumber": 2, "title": "Match the coherent unit",
                     "bodyLatex": (f"The coherent SI unit with these "
                                   f"dimensions is ${unit}$.")},
                ],
                "verification_note": (f"sympy-independent: dims({expr}) = "
                                      f"{p01_dim_latex(*p01_monomial_dims(expr))}"
                                      f" -> {unit}."),
            },
        }


class P01SigfigSum(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026: JEE-001), significant figures of an
    addition/subtraction result (least decimal places rule)."""

    unit_id = "P01"; subject_id = "PHYS"; template = "sigfig_sum"
    difficulty = "medium"; tags = ["units-dimensions", "significant-figures"]

    PAIRS = [
        ("2.748", "4.10"), ("1.234", "5.60"), ("3.1415", "0.07"),
        ("12.345", "0.6"), ("6.02", "0.003"), ("8.75", "0.333"),
        ("5.678", "0.4"), ("0.45", "2.30"), ("9.8765", "1.2"),
        ("0.123", "7.8"),
    ]

    def make(self, rng: SeededRNG):
        sa, sb = rng.choice(self.PAIRS)
        a = sp.Rational(sa)
        b = sp.Rational(sb)
        dp = min(p01_decimal_places(sa), p01_decimal_places(sb))
        total = a + b
        scaled = total * 10 ** dp
        frac = scaled - sp.floor(scaled)
        assert frac != sp.Rational(1, 2), (sa, sb)  # no rounding tie by pool
        rounded = sp.Rational(int(scaled.round()), 10 ** dp)
        sf = p01_sigfigs(p01_fmt_num(rounded))
        values = [sp.Integer(v) for v in (sf, sf + 1, sf - 1, sf + 2)
                  if v >= 1]
        values = list(dict.fromkeys(values))[:4]
        assert len(values) == 4, values
        options, letters = build_options(rng, values, [0])
        return {
            "stem": (f"The result of ${sa} + {sb}$ (same unit), rounded to "
                     f"the correct number of significant figures, has how "
                     f"many significant figures?"),
            "options": options,
            "correct_letters": letters,
            "solution": {
                "conceptSummary": ("Addition keeps the least number of decimal "
                                   "places of the addends; then count the "
                                   "significant figures of that rounded sum."),
                "steps": [
                    {"stepNumber": 1, "title": "Add exactly",
                     "bodyLatex": (f"${sa} + {sb} = {p01_fmt_num(total)}$ "
                                   f"({dp} decimal places least).")},
                    {"stepNumber": 2, "title": "Round and count",
                     "bodyLatex": (f"Rounded to {dp} places: "
                                   f"${p01_fmt_num(rounded)}$, which has "
                                   f"${sf}$ significant figures.")},
                ],
                "verification_note": (f"sympy: sum={total}, round dp={dp} -> "
                                      f"{rounded}, sigfigs={sf}."),
            },
        }


class P01SigfigCount(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE-2023 PC Q27, 0.0650 m): count the
    significant figures of a measurement, incl. scientific notation."""

    unit_id = "P01"; subject_id = "PHYS"; template = "sigfig_count"
    difficulty = "easy"; tags = ["units-dimensions", "significant-figures"]

    NUMBERS = [
        "0.0650", "0.00045", "1.007", "3.050", "500.0", "0.500",
        "12.40", "0.00100", "7.00", "6.020 \\times 10^{23}",
        "1.60 \\times 10^{-19}", "9.00 \\times 10^{5}",
        "2.500 \\times 10^{-3}", "0.0100",
    ]

    @staticmethod
    def _count(latex_num: str) -> int:
        mant = latex_num.split(" \\times ")[0]
        return p01_sigfigs(mant)

    def make(self, rng: SeededRNG):
        token = rng.choice(self.NUMBERS)
        sf = self._count(token)
        values = [sp.Integer(v) for v in (sf, sf + 1, sf - 1, sf + 2)
                  if v >= 1]
        values = list(dict.fromkeys(values))[:4]
        assert len(values) == 4, values
        options, letters = build_options(rng, values, [0])
        return {
            "stem": f"The number of significant figures in ${token}$ is",
            "options": options,
            "correct_letters": letters,
            "solution": {
                "conceptSummary": ("Leading zeros never count; trapped and "
                                   "trailing zeros after a decimal point do; "
                                   "exponent digits never count."),
                "steps": [
                    {"stepNumber": 1, "title": "Inspect the digits",
                     "bodyLatex": (f"For ${token}$ keep every non-leading "
                                   f"significant digit.")},
                    {"stepNumber": 2, "title": "Count",
                     "bodyLatex": (f"The count is ${sf}$.")},
                ],
                "verification_note": f"sympy-independent: sigfigs = {sf}.",
            },
        }


class P01SigfigProduct(BaseGenerator):
    """Tier 2 — canonical gap-fill (significant figures): multiplication and
    division rule (least significant figures) — rounded product value."""

    unit_id = "P01"; subject_id = "PHYS"; template = "sigfig_product"
    difficulty = "medium"; tags = ["units-dimensions", "significant-figures"]

    PAIRS = [
        ("3.5", "4.25"), ("1.5", "2.34"), ("4.2", "1.5"),
        ("0.25", "8.4"), ("6.3", "1.4"), ("2.4", "1.35"),
        ("12.5", "3.2"), ("2.5", "3.16"),
    ]

    @staticmethod
    def _round_sig(v: sp.Rational, k: int) -> sp.Rational:
        if v == 0:
            return sp.Integer(0)
        import math
        e = math.floor(math.log10(float(v)))
        step = sp.Integer(10) ** (e - k + 1)
        scaled = v / step
        assert scaled != scaled.round() + sp.Rational(1, 2) and \
            scaled != scaled.round() - sp.Rational(1, 2), (v, k)
        return sp.Rational(int(scaled.round())) * step

    def make(self, rng: SeededRNG):
        sa, sb = rng.choice(self.PAIRS)
        a, b = sp.Rational(sa), sp.Rational(sb)
        k = min(p01_sigfigs(sa), p01_sigfigs(sb))
        prod = a * b
        ans = self._round_sig(prod, k)
        values = [ans + d for d in (0, 1, -1, 2) if ans + d > 0]
        values = list(dict.fromkeys(values))[:4]
        assert len(values) == 4, values
        options, letters = build_options(rng, values, [0])
        return {
            "stem": (f"The product ${sa} \\times {sb}$, rounded to the "
                     f"correct number of significant figures, equals"),
            "options": options,
            "correct_letters": letters,
            "solution": {
                "conceptSummary": ("A product keeps the least number of "
                                   "significant factors, then is rounded to "
                                   "that many figures."),
                "steps": [
                    {"stepNumber": 1, "title": "Multiply exactly",
                     "bodyLatex": (f"${sa} \\times {sb} = {p01_fmt_num(prod)}$, "
                                   f"with {k} significant figures allowed.")},
                    {"stepNumber": 2, "title": "Round",
                     "bodyLatex": (f"Rounded to {k} figures: "
                                   f"${p01_fmt_num(ans)}$.")},
                ],
                "verification_note": (f"sympy: product={prod}, k={k} -> {ans}."),
            },
        }


class P01ErrorPct(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE-009/010, WBJEE-2025 PC Q12, JELET-2026 Q59,
    repo 2022/2025 Q42): percentage-error propagation through a monomial."""

    unit_id = "P01"; subject_id = "PHYS"; template = "error_pct"
    difficulty = "medium"; tags = ["units-dimensions", "errors"]

    FORMS = [
        ("\\dfrac{a^{3} b^{2}}{\\sqrt{c d}}", {"a": 3, "b": 2, "c": sp.Rational(1, 2), "d": sp.Rational(1, 2)}),
        ("\\dfrac{a^{2}}{b^{3} c}", {"a": 2, "b": 3, "c": 1}),
        ("a b^{2} c^{-1}", {"a": 1, "b": 2, "c": 1}),
        ("\\dfrac{\\sqrt{a} b}{c^{2}}", {"a": sp.Rational(1, 2), "b": 1, "c": 2}),
        ("\\dfrac{a^{4}}{b^{2} \\sqrt{c}}", {"a": 4, "b": 2, "c": sp.Rational(1, 2)}),
    ]

    def make(self, rng: SeededRNG):
        expr, coeffs = rng.choice(self.FORMS)
        vars_ = list(coeffs)
        errs = [sp.Integer(rng.choice([2, 3, 4, 5, 6, 8, 10]))
                for _ in vars_]
        ans = sp.simplify(sum(coeffs[v] * e for v, e in zip(vars_, errs)))
        values = [ans + d for d in (0, 1, -1, 2)]
        values = list(dict.fromkeys(values))[:4]
        assert len(values) == 4 and all(v > 0 for v in values), values
        options, letters = build_options(rng, values, [0])
        err_cells = ", ".join(f"${e}\\%$" for e in errs[:-1])
        if len(errs) > 1:
            err_cells += f" and ${errs[-1]}\\%$"
        var_cells = ", ".join(f"${v}$" for v in vars_[:-1])
        if len(vars_) > 1:
            var_cells += f" and ${vars_[-1]}$"
        return {
            "stem": (f"In the expression $X = {expr}$, the percentage errors "
                     f"in {var_cells} are {err_cells} respectively. The "
                     f"percentage error in $X$ is"),
            "options": options,
            "correct_letters": letters,
            "solution": {
                "conceptSummary": ("For a product/quotient of powers, the "
                                   "relative error is the weighted sum of the "
                                   "relative errors, weights = |exponents|."),
                "steps": [
                    {"stepNumber": 1, "title": "Read the weights",
                     "bodyLatex": (f"Exponent magnitudes: "
                                   + ", ".join(
                                       f"${v} \\to {coeffs[v]}$"
                                       for v in vars_) + ".")},
                    {"stepNumber": 2, "title": "Weighted sum",
                     "bodyLatex": (f"Adding the weighted percentage errors "
                                   f"gives ${latex_expr(ans)}\\%$.")},
                ],
                "verification_note": (f"sympy: sum |exponent|*err = {ans}."),
            },
        }


class P01ErrorAbsLc(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026: JEE-017 Young's modulus, JEE-021 R = V/I):
    absolute error of a computed quantity from instrument least counts."""

    unit_id = "P01"; subject_id = "PHYS"; template = "error_abs_lc"
    difficulty = "hard"; tags = ["units-dimensions", "errors"]

    def make(self, rng: SeededRNG):
        F = sp.Integer(rng.choice([50, 100, 150, 200, 250]))
        lcF = sp.Rational(rng.choice(["0.5", "1", "2"]))
        L = sp.Rational(rng.choice(["0.2", "0.4", "0.5", "0.8", "1.2"]))
        lcL = sp.Rational(rng.choice(["0.01", "0.02", "0.05"]))
        A = sp.Rational(rng.choice(["0.02", "0.04", "0.05", "0.08", "0.1"]))
        lcA = sp.Rational(rng.choice(["0.001", "0.002", "0.005"]))
        E = sp.simplify(F * L / A)
        t1, t2, t3 = lcF / F, lcL / L, lcA / A
        rel = t1 + t2 + t3
        full = sp.simplify(E * rel)
        cands = [full, full - t1 * E, full - t2 * E, full - t3 * E,
                 full - (t1 + t2) * E, full + t1 * E]
        values = []
        for v in cands:
            v = sp.simplify(v)
            if v > 0 and all(sp.simplify(v - w) != 0 for w in values):
                values.append(v)
            if len(values) == 4:
                break
        assert len(values) == 4, values
        options, letters = build_options(rng, values, [0])
        return {
            "stem": (f"A wire of length $L$ and cross-section $A$ is pulled "
                     f"by a force $F$, and $E = \\dfrac{{F L}}{{A}}$. The "
                     f"readings are $F = {F}$ N with least count "
                     f"${p01_fmt_num(lcF)}$ N, $L = {p01_fmt_num(L)}$ m with "
                     f"least count ${p01_fmt_num(lcL)}$ m, and "
                     f"$A = {p01_fmt_num(A)}$ $\\text{{m}}^{{2}}$ with least "
                     f"count ${p01_fmt_num(lcA)}$ $\\text{{m}}^{{2}}$. The "
                     f"absolute error in $E$ is"),
            "options": options,
            "correct_letters": letters,
            "solution": {
                "conceptSummary": ("For a product/quotient, add the relative "
                                   "errors (least counts over readings); "
                                   "absolute error = value x relative error."),
                "steps": [
                    {"stepNumber": 1, "title": "Relative errors",
                     "bodyLatex": (f"$\\dfrac{{\\Delta F}}{{F}} + "
                                   f"\\dfrac{{\\Delta L}}{{L}} + "
                                   f"\\dfrac{{\\Delta A}}{{A}} = "
                                   f"{latex_expr(rel)}$.")},
                    {"stepNumber": 2, "title": "Value and absolute error",
                     "bodyLatex": (f"$E = {latex_expr(E)}$ and "
                                   f"$\\Delta E = E \\times {latex_expr(rel)} "
                                   f"= {latex_expr(full)}$.")},
                ],
                "verification_note": (f"sympy: E={E}, rel={rel} -> "
                                      f"dE={full}."),
            },
        }


class P01ErrorRelativeReadings(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026: JEE-006, four length readings): relative error
    of the mean from repeated readings."""

    unit_id = "P01"; subject_id = "PHYS"; template = "error_relative_readings"
    difficulty = "medium"; tags = ["units-dimensions", "errors"]

    BASES = ["2.10", "5.40", "3.25", "4.60", "1.85"]
    STEPS = ["0.02", "0.04", "0.05", "0.10"]

    def make(self, rng: SeededRNG):
        base = sp.Rational(rng.choice(self.BASES))
        d = sp.Rational(rng.choice(self.STEPS))
        ks = [0, 1, 2, 3]
        rng.shuffle(ks)
        readings = [base + k * d for k in ks]
        mean = sp.simplify(sum(readings) / 4)
        mad = sp.simplify(sum(abs(r - mean) for r in readings) / 4)
        rel = sp.simplify(mad / mean)
        values = [rel, mad, rel / 2, rel * 2]
        values = list(dict.fromkeys(values))
        assert len(values) == 4, values
        options, letters = build_options(rng, values, [0])
        cells = ", ".join(
            f"$x_{{{i + 1}}} = {p01_fmt_num(readings[i])}$"
            for i in range(3))
        return {
            "stem": (f"Four measurements of a length are {cells} and "
                     f"$x_{{4}} = {p01_fmt_num(readings[3])}$ cm. The relative "
                     f"error in the mean (mean absolute deviation divided by "
                     f"the mean) is"),
            "options": options,
            "correct_letters": letters,
            "solution": {
                "conceptSummary": ("Relative error of a mean = mean absolute "
                                   "deviation / mean."),
                "steps": [
                    {"stepNumber": 1, "title": "Mean and deviations",
                     "bodyLatex": (f"Mean $= {latex_expr(mean)}$ cm; the "
                                   f"deviations from the mean average to "
                                   f"${latex_expr(mad)}$ cm.")},
                    {"stepNumber": 2, "title": "Divide by the mean",
                     "bodyLatex": (f"Relative error $= "
                                   f"\\dfrac{{{latex_expr(mad)}}}"
                                   f"{{{latex_expr(mean)}}} = "
                                   f"{latex_expr(rel)}$.")},
                ],
                "verification_note": (f"sympy: mean={mean}, mad={mad} -> "
                                      f"rel={rel}."),
            },
        }


class P01VernierLc(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026: JEE-007, 50 VSD = 48 MSD): vernier least count
    from the coincidence relation n VSD = m MSD."""

    unit_id = "P01"; subject_id = "PHYS"; template = "vernier_lc"
    difficulty = "easy"; tags = ["units-dimensions", "vernier"]

    PAIRS = [
        (50, 49, "0.5"), (20, 19, "0.5"), (10, 9, "1"),
        (50, 49, "1"), (25, 24, "1"), (20, 19, "1"),
        (50, 49, "0.25"), (100, 99, "1"),
    ]

    def make(self, rng: SeededRNG):
        n, m, d_str = rng.choice(self.PAIRS)
        d = sp.Rational(d_str)
        lc = sp.simplify(d * (n - m) / n)
        values = [lc, d, sp.simplify(d * m / n), sp.simplify(d / 2)]
        values = list(dict.fromkeys(values))
        assert len(values) == 4, values
        options, letters = build_options(rng, values, [0])
        return {
            "stem": (f"On a vernier caliper, ${n}$ vernier scale divisions "
                     f"coincide with ${m}$ main scale divisions, the main "
                     f"scale being divided into ${d_str}$ mm parts. The "
                     f"least count of the vernier is"),
            "options": options,
            "correct_letters": letters,
            "solution": {
                "conceptSummary": ("LC = MSD - VSD, with VSD = (m/n) MSD "
                                   "from the coincidence relation."),
                "steps": [
                    {"stepNumber": 1, "title": "Vernier division size",
                     "bodyLatex": (f"$1$ VSD $= \\dfrac{{{m}}}{{{n}}} \\times "
                                   f"{d_str}$ mm.")},
                    {"stepNumber": 2, "title": "Subtract from the main scale",
                     "bodyLatex": (f"LC $= {d_str} - "
                                   f"\\dfrac{{{m} \\cdot {d_str}}}{{{n}}} = "
                                   f"{latex_expr(lc)}$ mm.")},
                ],
                "verification_note": f"sympy: LC = d(n-m)/n = {lc} mm.",
            },
        }


class P01VernierReading(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026: JEE-013), vernier measured length with
    least count and signed zero-error correction."""

    unit_id = "P01"; subject_id = "PHYS"; template = "vernier_reading"
    difficulty = "medium"; tags = ["units-dimensions", "vernier"]

    COUNTS = ["0.01", "0.02", "0.05", "0.1"]
    MAIN = ["5", "10", "23", "41", "12", "30"]
    COINC = ["3", "5", "7", "12"]
    ZEROS = ["-0.03", "0.05", "-0.02", "0.06", "-0.06", "0.10", "-0.10", "0.03"]

    def make(self, rng: SeededRNG):
        c = sp.Rational(rng.choice(self.COUNTS))
        M = sp.Integer(rng.choice(self.MAIN))
        max_k = int(1 / c) - 1
        k = sp.Integer(rng.choice(
            [x for x in self.COINC if int(x) <= max_k]))
        z_str = rng.choice(self.ZEROS)
        z = sp.Rational(z_str)
        reading = sp.simplify(M + k * c - z)
        no_ze = M + k * c
        values = [reading, no_ze, no_ze + z, reading - z]
        values = list(dict.fromkeys(values))
        assert len(values) == 4, values
        options, letters = build_options(rng, values, [0])
        return {
            "stem": (f"A vernier caliper has least count ${p01_fmt_num(c)}$ mm. Its main "
                     f"scale reads ${M}$ mm and the ${k}$-th vernier division "
                     f"coincides with a main scale division. The zero error "
                     f"is ${z_str}$ mm. The measured length is"),
            "options": options,
            "correct_letters": letters,
            "solution": {
                "conceptSummary": ("Observed = main reading + coincidence x "
                                   "LC - zero error (signed)."),
                "steps": [
                    {"stepNumber": 1, "title": "Vernier part",
                     "bodyLatex": (f"${k} \\times {latex_expr(c)} = "
                                   f"{latex_expr(k * c)}$ mm.")},
                    {"stepNumber": 2, "title": "Correct the zero error",
                     "bodyLatex": (f"$L = {M} + {latex_expr(k * c)} - "
                                   f"({z_str}) = {latex_expr(reading)}$ mm.")},
                ],
                "verification_note": (f"sympy: L = M + k*c - z = {reading} mm."),
            },
        }


class P01VernierZeroError(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026: JEE-022), zero-error sign and magnitude from
    the position of the vernier zero when the jaws are closed."""

    unit_id = "P01"; subject_id = "PHYS"; template = "vernier_zero_error"
    difficulty = "easy"; tags = ["units-dimensions", "vernier"]

    GAPS = ["0.02", "0.04", "0.06", "0.08", "0.10", "0.12", "0.15"]

    def make(self, rng: SeededRNG):
        q_str = rng.choice(self.GAPS)
        q = sp.Rational(q_str)
        left = bool(rng.choice([True, False]))
        ze = -q if left else q
        values = [ze, -ze, ze / 2, -ze / 2]
        values = list(dict.fromkeys(values))
        assert len(values) == 4, values
        options, letters = build_options(rng, values, [0])
        side = "left" if left else "right"
        return {
            "stem": (f"With the jaws closed, the zero of the vernier scale "
                     f"lies ${q_str}$ mm to the $\\text{{{side}}}$ of the "
                     f"main scale zero. The zero error of the caliper is"),
            "options": options,
            "correct_letters": letters,
            "solution": {
                "conceptSummary": ("A vernier zero left of the main zero gives "
                                   "a negative zero error; right of it gives "
                                   "a positive one, magnitude = the gap."),
                "steps": [
                    {"stepNumber": 1, "title": "Sign from the position",
                     "bodyLatex": (f"The zero lies to the $\\text{{{side}}}$, "
                                   f"so the error is "
                                   f"{'negative' if left else 'positive'}.")},
                    {"stepNumber": 2, "title": "Magnitude",
                     "bodyLatex": (f"ZE $= {latex_expr(ze)}$ mm.")},
                ],
                "verification_note": (f"sympy-independent: ZE = "
                                      f"{'-' if left else '+'}{q} mm."),
            },
        }


class P01ScrewReading(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026: JEE-005 negative ZE, JEE-015 positive ZE):
    screw-gauge reading with pitch, circular coincidence and zero error."""

    unit_id = "P01"; subject_id = "PHYS"; template = "screw_reading"
    difficulty = "medium"; tags = ["units-dimensions", "screw-gauge"]

    PITCH = ["0.5"]
    DIVS = ["50", "100", "200"]
    MAIN = ["5", "10", "12", "23", "7"]
    COINC = ["3", "12", "25", "40"]
    ZEROS = ["-0.04", "0.03", "-0.02", "0.05", "-0.05", "0.02"]

    def make(self, rng: SeededRNG):
        p_str = rng.choice(self.PITCH)
        N = sp.Integer(rng.choice(self.DIVS))
        M = sp.Integer(rng.choice(self.MAIN))
        k = sp.Integer(rng.choice(self.COINC))
        assert k < N
        z_str = rng.choice(self.ZEROS)
        z = sp.Rational(z_str)
        p = sp.Rational(p_str)
        half = bool(rng.choice([True, False]))
        msr = M + (p if half else 0)  # half-mm mark = one pitch (0.5 mm)
        circ = sp.simplify(k * p / N)
        reading = sp.simplify(msr + circ - z)
        no_ze = msr + circ
        values = [reading, no_ze, no_ze + z, reading - z]
        values = list(dict.fromkeys(values))
        assert len(values) == 4, values
        options, letters = build_options(rng, values, [0])
        flag = "visible" if half else "not visible"
        return {
            "stem": (f"A screw gauge has pitch ${p_str}$ mm and ${N}$ "
                     f"circular divisions. The main scale reads ${M}$ mm "
                     f"(the half-millimetre mark is $\\text{{{flag}}}$), the "
                     f"${k}$-th circular division coincides, and the zero "
                     f"error is ${z_str}$ mm. The reading is"),
            "options": options,
            "correct_letters": letters,
            "solution": {
                "conceptSummary": ("Reading = main scale (+ half pitch when "
                                   "the mark shows) + circular division x LC "
                                   "- zero error."),
                "steps": [
                    {"stepNumber": 1, "title": "Least count and circular part",
                     "bodyLatex": (f"LC $= \\dfrac{{{p_str}}}{{{N}}} = "
                                   f"{latex_expr(p / N)}$ mm; circular part "
                                   f"$= {k} \\times {latex_expr(p / N)} = "
                                   f"{latex_expr(circ)}$ mm.")},
                    {"stepNumber": 2, "title": "Assemble the reading",
                     "bodyLatex": (f"Reading $= {latex_expr(msr)} + "
                                   f"{latex_expr(circ)} - ({z_str}) = "
                                   f"{latex_expr(reading)}$ mm.")},
                ],
                "verification_note": (f"sympy: reading = {reading} mm."),
            },
        }


class P01ScrewLc(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026: JEE-019, 5 rotations = 2.5 mm, 100 divisions):
    screw-gauge least count from pitch and circular divisions."""

    unit_id = "P01"; subject_id = "PHYS"; template = "screw_lc"
    difficulty = "easy"; tags = ["units-dimensions", "screw-gauge"]

    TRAVELS = ["2.5", "5", "4", "1.5", "2"]
    ROTATIONS = ["5", "10", "4", "2"]
    DIVS = ["100", "50", "200"]

    def make(self, rng: SeededRNG):
        d_str = rng.choice(self.TRAVELS)
        r = sp.Integer(rng.choice(self.ROTATIONS))
        N = sp.Integer(rng.choice(self.DIVS))
        D = sp.Rational(d_str)
        lc = sp.simplify(D / (r * N))
        values = [lc, sp.simplify(D / N), sp.simplify(D / r),
                  sp.simplify(D / (2 * r * N))]
        values = list(dict.fromkeys(values))
        assert len(values) == 4, values
        options, letters = build_options(rng, values, [0])
        return {
            "stem": (f"The spindle of a screw gauge advances ${d_str}$ mm in "
                     f"${r}$ complete rotations, and the circular scale has "
                     f"${N}$ divisions. The least count of the gauge is"),
            "options": options,
            "correct_letters": letters,
            "solution": {
                "conceptSummary": ("Pitch = travel / rotations; LC = pitch / "
                                   "circular divisions."),
                "steps": [
                    {"stepNumber": 1, "title": "Pitch",
                     "bodyLatex": (f"Pitch $= \\dfrac{{{d_str}}}{{{r}}} = "
                                   f"{latex_expr(D / r)}$ mm.")},
                    {"stepNumber": 2, "title": "Divide by the divisions",
                     "bodyLatex": (f"LC $= \\dfrac{{{latex_expr(D / r)}}}"
                                   f"{{{N}}} = {latex_expr(lc)}$ mm.")},
                ],
                "verification_note": f"sympy: LC = D/(r N) = {lc} mm.",
            },
        }


class P01LcInference(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026: JEE-012, readings 1.24/1.25/1.23/1.21 mm):
    infer an instrument's least count from its reading set."""

    unit_id = "P01"; subject_id = "PHYS"; template = "lc_inference"
    difficulty = "easy"; tags = ["units-dimensions", "measurement"]

    BASES = ["1.20", "2.50", "5.00", "0.75", "3.10"]
    STEPS = ["0.01", "0.02", "0.05", "0.1"]
    OFFSETS = [[0, 1, 3, 4], [0, 1, 2, 5], [0, 2, 3, 5], [0, 1, 4, 6]]

    @staticmethod
    def _fmt(r) -> str:
        return p01_fmt_num(r)

    def make(self, rng: SeededRNG):
        base = sp.Rational(rng.choice(self.BASES))
        d = sp.Rational(rng.choice(self.STEPS))
        offs = rng.choice(self.OFFSETS)
        readings = [base + o * d for o in offs]
        lc = d
        values = [lc, sp.simplify(d / 2), sp.simplify(d * 2),
                  sp.simplify(d * 5)]
        values = list(dict.fromkeys(values))
        assert len(values) == 4, values
        options, letters = build_options(rng, values, [0])
        cells = ", ".join(f"${self._fmt(r)}$" for r in readings)
        return {
            "stem": (f"An instrument gives the readings {cells} mm. The "
                     f"least count of the instrument is"),
            "options": options,
            "correct_letters": letters,
            "solution": {
                "conceptSummary": ("The least count is the greatest common "
                                   "measure of the differences between any "
                                   "two readings."),
                "steps": [
                    {"stepNumber": 1, "title": "Differences of readings",
                     "bodyLatex": ("All pairwise differences are multiples "
                                   "of "
                                   f"${self._fmt(d)}$ mm.")},
                    {"stepNumber": 2, "title": "Greatest common measure",
                     "bodyLatex": (f"The largest such measure is "
                                   f"${self._fmt(lc)}$ mm, the least count.")},
                ],
                "verification_note": (f"sympy: gcd of differences = {lc} mm; "
                                      f"readings = base + offsets*d."),
            },
        }


class P01UnitConvertSystems(BaseGenerator):
    """Tier 2 — canonical gap-fill (unit scope: CGS, MKS, SI): cross-system
    unit conversion with exact decimal factors."""

    unit_id = "P01"; subject_id = "PHYS"; template = "unit_convert_systems"
    difficulty = "easy"; tags = ["units-dimensions", "conversion"]

    PAIRS = [
        ("dyne", "newton", sp.Rational(1, 10 ** 5)),
        ("erg", "joule", sp.Rational(1, 10 ** 7)),
        ("bar", "pascal", sp.Integer(10 ** 5)),
        ("gauss", "tesla", sp.Rational(1, 10 ** 4)),
    ]

    def make(self, rng: SeededRNG):
        src_u, dst_u, factor = rng.choice(self.PAIRS)
        n = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7, 8, 9]))
        val = sp.simplify(n * factor)
        values = [val, n, sp.simplify(n * factor * 10),
                  sp.simplify(n * factor / 10)]
        values = list(dict.fromkeys(values))
        assert len(values) == 4, values
        options, letters = build_options(rng, values, [0])
        return {
            "stem": (f"${n}$ $\\text{{{src_u}}}$ expressed in "
                     f"$\\text{{{dst_u}}}$ is"),
            "options": options,
            "correct_letters": letters,
            "solution": {
                "conceptSummary": (f"$1\\ \\text{{{src_u}}} = "
                                   f"{latex_expr(factor)}\\ \\text{{{dst_u}}}$ "
                                   f"(exact CGS/MKS or prefix factor)."),
                "steps": [
                    {"stepNumber": 1, "title": "Conversion factor",
                     "bodyLatex": (f"Multiply by "
                                   f"${latex_expr(factor)}$: "
                                   f"${n} \\times {latex_expr(factor)} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: {n} {src_u} = {val} {dst_u}."),
            },
        }


class P01DimConsistency(BaseGenerator):
    """Tier 2 — canonical gap-fill (dimensional analysis): which equation is
    dimensionally consistent."""

    unit_id = "P01"; subject_id = "PHYS"; template = "dim_consistency"
    difficulty = "medium"; tags = ["units-dimensions", "dimensional-analysis"]

    TRUE_EQS = [
        "F = m a", "P = F v", "E = m v^{2}", "p = m v",
        "a = v t^{-1}", "s = v t", "P = E t^{-1}", "F = p t^{-1}",
        "E = F s", "d = m V^{-1}",
    ]
    FALSE_EQS = [
        "F = m v", "P = F v^{-1}", "E = m v", "s = v t^{2}",
        "a = v t", "F = p v", "p = m a", "E = F v",
        "P = F s", "s = a t",
    ]

    @staticmethod
    def _eq_dims(eq: str):
        lhs, rhs = eq.split(" = ")
        dl = p01_monomial_dims(lhs)
        dr = p01_monomial_dims(rhs)
        if dl is None or dr is None:
            return None
        return dl == dr

    def make(self, rng: SeededRNG):
        true_eq = rng.choice(self.TRUE_EQS)
        false_eqs = rng.sample(
            [e for e in self.FALSE_EQS if not self._eq_dims(e)], 3)
        assert all(not self._eq_dims(e) for e in false_eqs), false_eqs
        values = [true_eq] + false_eqs
        assert len(set(values)) == 4, values
        options, letters = build_options_text(rng, values, [0])
        # Enumerate every symbol that appears in ANY of the four candidate
        # relations (true + distractors), so the stem's quantity list is
        # factually complete (review finding 2).
        syms = set()
        for eq in values:
            for side in eq.split(" = "):
                mono = p01_parse_monomial(side)
                if mono:
                    syms.update(mono)
        syms = sorted(syms)
        return {
            "stem": ("Which of the following relations between the "
                     f"quantities ${'$, $'.join(syms)}$ is dimensionally "
                     "consistent?"),
            "options": options,
            "correct_letters": letters,
            "solution": {
                "conceptSummary": ("Both sides of a consistent relation must "
                                   "reduce to identical M, L, T powers."),
                "steps": [
                    {"stepNumber": 1, "title": "Reduce both sides",
                     "bodyLatex": (f"For ${true_eq}$ both sides reduce to "
                                   f"${p01_dim_latex(*p01_monomial_dims(true_eq.split(' = ')[0]))}$.")},
                    {"stepNumber": 2, "title": "Reject the mismatches",
                     "bodyLatex": ("Each other option leaves different powers "
                                   "on its two sides.")},
                ],
                "verification_note": (f"only {true_eq} is homogeneous; "
                                      f"distractors are checked false "
                                      f"independently."),
            },
        }


class P01BaseVsDerived(BaseGenerator):
    """Tier 2 — canonical gap-fill (unit scope: CGS, MKS, SI): base vs
    derived SI units."""

    unit_id = "P01"; subject_id = "PHYS"; template = "base_vs_derived"
    difficulty = "easy"; tags = ["units-dimensions", "si-units"]

    BASE = ["metre", "kilogram", "second", "ampere", "kelvin", "mole",
            "candela"]
    DERIVED = ["newton", "joule", "watt", "pascal", "hertz", "coulomb",
               "volt", "ohm"]

    def make(self, rng: SeededRNG):
        want_derived = bool(rng.choice([True, False]))
        pool_true = self.DERIVED if want_derived else self.BASE
        pool_false = self.BASE if want_derived else self.DERIVED
        target = rng.choice(pool_true)
        others = rng.sample(pool_false, 3)
        values = [target] + others
        assert len(set(values)) == 4, values
        key_idx = 0
        options, letters = build_options_text(
            rng, [f"\\text{{{v}}}" for v in values], [key_idx])
        mode = "derived" if want_derived else "base"
        return {
            "stem": (f"Which of the following is a $\\text{{{mode}}}$ SI "
                     f"unit? Candidates: $\\text{{"
                     + ", ".join(sorted(values))
                     + "}$"),
            "options": options,
            "correct_letters": letters,
            "solution": {
                "conceptSummary": ("The seven SI base units are metre, "
                                   "kilogram, second, ampere, kelvin, mole "
                                   "and candela; everything else is derived."),
                "steps": [
                    {"stepNumber": 1, "title": "Recall the base set",
                     "bodyLatex": ("Base units: metre, kilogram, second, "
                                   "ampere, kelvin, mole, candela.")},
                    {"stepNumber": 2, "title": "Classify the candidates",
                     "bodyLatex": (f"$\\text{{{target}}}$ is "
                                   f"$\\text{{{mode}}}$, the others belong to "
                                   f"the complementary set.")},
                ],
                "verification_note": (f"sympy-independent: {target} is "
                                      f"{mode}; key = the {mode} candidate."),
            },
        }


class P01AccuracyPrecisionScenario(BaseGenerator):
    """Tier 2 — canonical gap-fill (unit scope: accuracy, precision,
    resolution): scenario-based statement with rule-table re-derivation."""

    unit_id = "P01"; subject_id = "PHYS"
    template = "accuracy_precision_scenario"
    difficulty = "hard"; tags = ["units-dimensions", "measurement"]

    CLAIMS = [
        "\\text{A is more precise than B}",
        "\\text{A is more accurate than B}",
        "\\text{A has better resolution than B}",
        "\\text{B is more precise than A}",
    ]

    @staticmethod
    def _truths(T, lA, lB, xA, xB, dA, dB):
        # bool() unwraps sympy BooleanAtom relations to plain Python bools.
        return [
            bool(dA < dB),                 # A more precise (smaller spread)
            bool(abs(xA - T) < abs(xB - T)),  # A more accurate (closer to truth)
            bool(lA < lB),                 # A better resolution
            bool(dB < dA),                 # B more precise
        ]

    def make(self, rng: SeededRNG):
        T = sp.Integer(rng.choice([50, 100, 120, 200]))
        # Four mutually exclusive designs, each yielding exactly one true
        # claim: (0) A precise only, (1) B precise only,
        # (2) equal spread + A accurate, (3) equal spread + A resolves better.
        case = rng.choice([0, 1, 2, 3])
        small = sp.Rational(rng.choice(["0.05", "0.10", "0.20"]))
        big = sp.Rational(rng.choice(["0.40", "0.50", "0.80"]))
        w_close = sp.Rational(rng.choice(["0.10", "0.20", "0.30"]))
        w_far = sp.Rational(rng.choice(["0.60", "0.80", "1.00"]))
        if case == 0:
            dA, dB = small, big
            bias_A, bias_B = w_far, w_close
            lA = lB = sp.Rational("0.1")
        elif case == 1:
            dA, dB = big, small
            bias_A, bias_B = w_far, w_close
            lA = lB = sp.Rational("0.1")
        elif case == 2:
            dA = dB = small
            bias_A, bias_B = w_close, w_far
            lA = lB = sp.Rational("0.1")
        else:
            dA = dB = small
            bias_A, bias_B = w_far, w_close
            lA, lB = sp.Rational("0.05"), sp.Rational("0.1")
        xA = T + bias_A
        xB = T + bias_B
        truths = self._truths(T, lA, lB, xA, xB, dA, dB)
        assert sum(truths) == 1, (case, truths)
        key_claim = self.CLAIMS[truths.index(True)]
        values = list(self.CLAIMS)
        assert len(set(values)) == 4
        options, letters = build_options_text(rng, values,
                                              [values.index(key_claim)])
        return {
            "stem": (f"Instrument $A$ and instrument $B$ measure a length "
                     f"whose true value is ${T}$ mm. Instrument $A$ has "
                     f"least count ${p01_fmt_num(lA)}$ mm, mean reading "
                     f"${p01_fmt_num(xA)}$ mm and spread ${p01_fmt_num(dA)}$ "
                     f"mm; instrument $B$ has least count "
                     f"${p01_fmt_num(lB)}$ mm, mean reading "
                     f"${p01_fmt_num(xB)}$ mm and spread ${p01_fmt_num(dB)}$ "
                     f"mm. Which statement is correct?"),
            "options": options,
            "correct_letters": letters,
            "solution": {
                "conceptSummary": ("Precision = small spread; accuracy = "
                                   "closeness of the mean to the true value; "
                                   "resolution = smallest graduation."),
                "steps": [
                    {"stepNumber": 1, "title": "Compare spreads and biases",
                     "bodyLatex": (f"Spread $A = {latex_expr(dA)}$ vs "
                                   f"$B = {latex_expr(dB)}$ mm; bias "
                                   f"$|x_A - T| = {latex_expr(bias_A)}$ vs "
                                   f"$|x_B - T| = {latex_expr(bias_B)}$ mm.")},
                    {"stepNumber": 2, "title": "Judge the claims",
                     "bodyLatex": (f"Resolution is equal, so only one of the "
                                   f"precision/accuracy claims holds: "
                                   f"${key_claim}$.")},
                ],
                "verification_note": (f"rule table: truths = {truths}; "
                                      f"key = {key_claim}."),
            },
        }
