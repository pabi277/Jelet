"""M11 · Probability — SymPy-verified procedural generators.

Complement, combinations, independent AND, and inclusion-exclusion OR.
All answers are exact rationals derived with sympy.
"""
from __future__ import annotations
import itertools
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


def _fallback4(val):
    """Four distinct distractors strictly inside (0, 1) around a probability val.

    Multiplicative/additive mix so tiny or near-one answers never leak a
    negative or above-one option the way val +/- eps can.
    """
    out = []
    for c in (val, val / 2, (1 + val) / 2, (1 + val) / 4, 3 * val / 4):
        c = sp.simplify(c)
        if c not in out and 0 < c < 1:
            out.append(c)
        if len(out) == 4:
            break
    if len(out) < 4:                       # pragma: no cover - belt and braces
        for c in (sp.Rational(1, 5), sp.Rational(2, 5), sp.Rational(3, 5),
                  sp.Rational(4, 5)):
            c = sp.simplify(c)
            if c not in out:
                out.append(c)
            if len(out) == 4:
                break
    return out


class M11Complement(BaseGenerator):
    unit_id = "M11"; subject_id = "MATH"; template = "prob_complement"
    difficulty = "easy"; tags = ["probability", "complement"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        n = sp.Integer(rng.choice([4, 5, 6, 8]))
        if a >= n:
            raise AssertionError("complement: a >= n")
        p = sp.Rational(a, n)
        comp = sp.simplify(1 - p)
        values = [comp, p, comp + 1, sp.Rational(a, n + 1)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [comp, comp + 1, comp - 1, comp + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If the probability of an event $A$ is $\\dfrac{{a}}{{n}}$ with $a={a}$, "
                f"$n={n}$, then $P(A')$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$P(A')=1-P(A)=1-\\dfrac{a}{n}=\\dfrac{n-a}{n}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the complement rule",
                     "bodyLatex": f"$P(A') = 1 - \\frac{{{a}}}{{{n}}} = \\frac{{{n}-{a}}}{{{n}}} = {latex_expr(comp)}$."},
                ],
                "verification_note": f"sympy: P(A') = 1 - a/n = {comp}.",
            },
        }


class M11Combination(BaseGenerator):
    unit_id = "M11"; subject_id = "MATH"; template = "prob_combination"
    difficulty = "medium"; tags = ["probability", "combinations"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([5, 6, 7, 8]))
        r = sp.Integer(rng.choice([1, 2, 3]))
        if r > n:
            raise AssertionError("combination: r > n")
        val = sp.simplify(sp.binomial(n, r))
        values = [val, sp.binomial(n, r + 1) if r + 1 <= n else val + 1,
                  sp.factorial(n) / sp.factorial(r), val + 1]
        values = [sp.simplify(v) for v in values]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"The value of $\\binom{{n}}{{r}}$ with $n={n}$, $r={r}$ is",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\binom{n}{r}=\\dfrac{n!}{r!(n-r)!}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the combination formula",
                     "bodyLatex": f"$\\binom{{{n}}}{{{r}}} = \\frac{{{n}!}}{{{r}!({n}-{r})!}} = {latex_expr(val)}$."},
                ],
                "verification_note": f"sympy: C(n,r) = {val}.",
            },
        }


class M11IndependentAnd(BaseGenerator):
    unit_id = "M11"; subject_id = "MATH"; template = "prob_and"
    difficulty = "medium"; tags = ["probability", "independent"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2]))
        n = sp.Integer(rng.choice([4, 5, 6]))
        b = sp.Integer(rng.choice([1, 2]))
        m = sp.Integer(rng.choice([4, 5, 6]))
        pa = sp.Rational(a, n)
        pb = sp.Rational(b, m)
        val = sp.simplify(pa * pb)
        values = [val, pa + pb, pa, pb]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $P(A)=\\dfrac{{a}}{{n}}$ and $P(B)=\\dfrac{{b}}{{m}}$ are independent with "
                f"$a={a}$, $n={n}$, $b={b}$, $m={m}$, then $P(A \\cap B)$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For independent events, $P(A\\cap B)=P(A)P(B)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Multiply the probabilities",
                     "bodyLatex": f"$P(A\\cap B) = \\frac{{{a}}}{{{n}}}\\cdot\\frac{{{b}}}{{{m}}} = {latex_expr(val)}$."},
                ],
                "verification_note": f"sympy: P(A n B) = (a/n)*(b/m) = {val}.",
            },
        }


class M11InclusionExclusion(BaseGenerator):
    unit_id = "M11"; subject_id = "MATH"; template = "prob_or"
    difficulty = "hard"; tags = ["probability", "inclusion-exclusion"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2]))
        n = sp.Integer(rng.choice([4, 5, 6]))
        b = sp.Integer(rng.choice([1, 2]))
        m = sp.Integer(rng.choice([4, 5, 6]))
        pa = sp.Rational(a, n)
        pb = sp.Rational(b, m)
        val = sp.simplify(pa + pb - pa * pb)
        values = [val, pa + pb, pa * pb, pa]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"If $P(A)=\\dfrac{{a}}{{n}}$ and $P(B)=\\dfrac{{b}}{{m}}$ are independent with "
                f"$a={a}$, $n={n}$, $b={b}$, $m={m}$, then $P(A \\cup B)$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Inclusion-exclusion: $P(A\\cup B)=P(A)+P(B)-P(A)P(B)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply inclusion-exclusion",
                     "bodyLatex": f"$P(A\\cup B) = \\frac{{{a}}}{{{n}}} + \\frac{{{b}}}{{{m}}} - \\frac{{{a}}}{{{n}}}\\cdot\\frac{{{b}}}{{{m}}} = {latex_expr(val)}$."},
                ],
                "verification_note": f"sympy: P(A u B) = a/n + b/m - (a/n)(b/m) = {val}.",
            },
        }


# ---------------------------------------------------------------------------
# Phase 20 · Step 1 — 51 new templates (48 tier-1 PYQ-backed + 3 tier-2).
# Every answer is an exact rational derived with SymPy; every stem prints its
# own parameters so verify_bank's SPEC re-derives the key from the stem alone.
# ---------------------------------------------------------------------------

class M11DieSumCount(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE 2015 SOLVED-260; workbook MCQ03; WBJEE 2018)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_die_sum_count"
    difficulty = "easy"; tags = ["probability", "classical", "dice"]

    def make(self, rng: SeededRNG):
        s = sp.Integer(rng.randint(2, 12))
        count = 6 - abs(int(s) - 7)          # ordered pairs summing to s
        val = sp.Rational(count, 36)
        values = [val,
                  sp.Rational(min(6, count + 1), 36),
                  sp.Rational(max(1, count - 1), 36),
                  sp.Rational(1, 6)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + sp.Rational(1, 36), val - sp.Rational(1, 36),
                      val + sp.Rational(2, 36)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"Two fair dice are thrown together. The probability that the "
                     f"sum of the numbers on the upper faces is $s$ with $s={s}$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Classical probability: count the ordered pairs "
                                   "(i, j) with i + j = s, then divide by 36."),
                "steps": [
                    {"stepNumber": 1, "title": "Count favourable pairs",
                     "bodyLatex": (f"The pairs summing to $s={s}$ number "
                                   f"$6 - |{s} - 7| = {count}$ (each die shows 1 to 6).")},
                    {"stepNumber": 2, "title": "Divide by the sample space",
                     "bodyLatex": (f"$P = \\dfrac{{{count}}}{{36}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": f"sympy: count = 6-|s-7| = {count}; P = {val}.",
            },
        }


class M11FavorableTotal(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE 2019 SOLVED-216; WBJEE 2023 SOLVED-064; workbook SF01)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_favorable_over_total"
    difficulty = "easy"; tags = ["probability", "classical", "urn"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 3, 4, 5]))
        b = sp.Integer(rng.choice([1, 2, 3, 4]))
        n = a + b
        val = sp.Rational(a, n)
        values = [val, sp.Rational(b, n), sp.Rational(a, n + 1),
                  sp.Rational(a + 1, n)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + sp.Rational(1, n), val - sp.Rational(1, n),
                      val + sp.Rational(2, n)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"An urn contains $a$ red balls and $b$ blue balls with "
                     f"$a={a}$, $b={b}$. A ball is drawn at random from the urn. "
                     f"The probability that the ball drawn is red is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Classical probability: favourable outcomes over "
                                   "total equally likely outcomes, P = a/(a + b)."),
                "steps": [
                    {"stepNumber": 1, "title": "Total outcomes",
                     "bodyLatex": (f"The urn holds $a + b = {a} + {b} = {n}$ balls, "
                                   f"each equally likely to be drawn.")},
                    {"stepNumber": 2, "title": "Favourable outcomes",
                     "bodyLatex": (f"$a = {a}$ balls are red, so "
                                   f"$P = \\dfrac{{{a}}}{{{n}}} = {latex_expr(val)}$.")},
                ],
                "verification_note": f"sympy: P = a/(a+b) = {a}/{n} = {val}.",
            },
        }


class M11OrderedPairMin(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2023 Q29 official; JEE Main 2026 minimum-gap family)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_ordered_pair_min"
    difficulty = "medium"; tags = ["probability", "classical", "sampling"]

    def make(self, rng: SeededRNG):
        N = sp.Integer(rng.choice([6, 8, 10, 12, 14]))
        t = sp.Integer(rng.randint(2, int(N) - 1))
        # min >= t  <=>  both draws lie in {t..N}
        complement = sp.Rational(int(sp.binomial(int(N) - int(t) + 1, 2)),
                                 int(sp.binomial(int(N), 2)))
        val = sp.simplify(1 - complement)
        if val <= 0 or val >= 1:
            raise AssertionError("pair-min: degenerate probability")
        values = [val, complement, sp.Rational(2, int(N)), 1 - sp.Rational(2, int(N))]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + sp.Rational(1, 20), val - sp.Rational(1, 20),
                      val + sp.Rational(1, 10)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"Two different integers are chosen at random without replacement "
                     f"from the set $\\{{1, 2, \\ldots, N\\}}$ with $N={N}$. Let $m$ "
                     f"be the smaller of the two chosen integers; with threshold "
                     f"$t={t}$, the probability that $m < t$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Complement counting: P(min < t) = 1 - P(both at "
                                   "least t), and both at least t means both lie in "
                                   "{t, ..., N}."),
                "steps": [
                    {"stepNumber": 1, "title": "Complement event",
                     "bodyLatex": (f"$m \\ge {t}$ exactly when both chosen integers "
                                   f"lie in $\\{{{t}, \\ldots, {N}\\}}$, which holds in "
                                   f"$\\binom{{{int(N) - int(t) + 1}}}{{2}} = "
                                   f"{int(sp.binomial(int(N) - int(t) + 1, 2))}$ ways.")},
                    {"stepNumber": 2, "title": "Total and complement",
                     "bodyLatex": (f"$\\binom{{{N}}}{{2}} = {int(sp.binomial(int(N), 2))}$ "
                                   f"pairs in all, so $P(m \\ge {t}) = {latex_expr(complement)}$.")},
                    {"stepNumber": 3, "title": "Subtract from 1",
                     "bodyLatex": (f"$P(m < t) = 1 - {latex_expr(complement)} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: 1 - C({int(N)-int(t)+1},2)/C({N},2) "
                                      f"= {val}."),
            },
        }


class M11DicePairInequality(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET legacy 2021 Q19 with d = 0; JEE Main 2021/2020 threshold pair-counting)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_dice_pair_inequality"
    difficulty = "medium"; tags = ["probability", "classical", "dice"]

    def make(self, rng: SeededRNG):
        d = sp.Integer(rng.choice([-5, -4, -3, -2, -1, 0, 1, 2, 3, 4]))
        # ordered pairs (i, j), i - j <= d
        count = sum(min(6, max(0, j + int(d))) for j in range(1, 7))
        if count in (0, 36):
            raise AssertionError("dice-inequality: degenerate count")
        val = sp.Rational(count, 36)
        values = [val, sp.Rational(36 - count, 36), sp.Rational(1, 2),
                  sp.Rational(count + 1 if count < 36 else count - 1, 36)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + sp.Rational(1, 36), val - sp.Rational(1, 36),
                      val + sp.Rational(2, 36)]
        options, correct = build_options(rng, values, [0])
        d_str = str(int(d))
        d_tex = f"+ {d_str}" if int(d) >= 0 else f"- {-int(d)}"
        return {
            "stem": (f"Two fair dice are thrown once each; let $X$ and $Y$ be the "
                     f"numbers showing on the first and second die. The probability "
                     f"that $X - Y \\le d$ with $d={d_str}$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Count the ordered pairs (i, j) of dice results "
                                   "satisfying i - j <= d and divide by 36."),
                "steps": [
                    {"stepNumber": 1, "title": "Count favourable pairs",
                     "bodyLatex": (f"For each second-die value $j \\in "
                                   f"\\{{1, \\ldots, 6\\}}$ the first die may show any "
                                   f"$i \\le j {d_tex}$; summing the admissible counts "
                                   f"gives ${count}$ ordered pairs.")},
                    {"stepNumber": 2, "title": "Divide by 36",
                     "bodyLatex": (f"$P = \\dfrac{{{count}}}{{36}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": f"sympy: favourable = {count}; P = {val}.",
            },
        }


class M11MultiplesRange(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2024 multiple-of-4/6/7 family; JELET divisibility counting)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_multiples_range"
    difficulty = "medium"; tags = ["probability", "classical", "divisibility"]

    def make(self, rng: SeededRNG):
        import math
        N = sp.Integer(rng.choice([12, 15, 18, 20, 24, 30, 36, 40, 48, 50]))
        a = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7, 8]))
        b = sp.Integer(rng.choice([3, 4, 5, 6, 7, 8, 9]))
        if a >= b:
            a, b = b, a
        if a == b or b > int(N):
            raise AssertionError("multiples: invalid divisor pair")
        lcm_ab = math.lcm(int(a), int(b))
        count = int(N) // int(a) + int(N) // int(b) - int(N) // lcm_ab
        val = sp.Rational(count, int(N))
        if not (0 < val < 1):
            raise AssertionError("multiples: degenerate probability")
        values = [val,
                  sp.Rational(int(N) // int(a) + int(N) // int(b), int(N)),
                  sp.Rational(int(N) // lcm_ab, int(N)),
                  sp.Rational(int(N) // int(a), int(N))]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + sp.Rational(1, int(N)), val - sp.Rational(1, int(N)),
                      val + sp.Rational(2, int(N))]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"An integer is chosen at random from $1, 2, \\ldots, N$ with "
                     f"$N={N}$. The probability that the chosen integer is divisible "
                     f"by $a$ or by $b$ (or by both), where $a={a}$ and $b={b}$, is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Inclusion-exclusion on multiples: |A u B| = "
                                   "|A| + |B| - |A n B| with |A n B| the multiples "
                                   "of lcm(a, b)."),
                "steps": [
                    {"stepNumber": 1, "title": "Count each set of multiples",
                     "bodyLatex": (f"Multiples of $a={a}$: $\\lfloor {N}/{a} \\rfloor = "
                                   f"{int(N)//int(a)}$; of $b={b}$: "
                                   f"$\\lfloor {N}/{b} \\rfloor = {int(N)//int(b)}$.")},
                    {"stepNumber": 2, "title": "Subtract the overlap",
                     "bodyLatex": (f"$\\mathrm{{lcm}}({a},{b}) = {lcm_ab}$ contributes "
                                   f"$\\lfloor {N}/{lcm_ab} \\rfloor = {int(N)//lcm_ab}$ "
                                   f"double-counted integers.")},
                    {"stepNumber": 3, "title": "Divide by N",
                     "bodyLatex": (f"$P = \\dfrac{{{count}}}{{{N}}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: count = {int(N)//int(a)}+{int(N)//int(b)}"
                                      f"-{int(N)//lcm_ab} = {count}; P = {val}."),
            },
        }


class M11ProductDivisible(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET legacy 2019 Q15; JEE Main 2026 product-divisibility)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_product_divisible"
    difficulty = "medium"; tags = ["probability", "classical", "divisibility"]

    def make(self, rng: SeededRNG):
        N = sp.Integer(rng.choice([12, 14, 15, 16, 18, 21, 24, 25, 27, 28, 30]))
        p = sp.Integer(rng.choice([2, 3, 5]))
        k = sp.Integer(rng.choice([2, 3, 4]))
        if k > int(N) or int(N) - int(N) // int(p) < int(k):
            raise AssertionError("product-div: infeasible draw")
        # product divisible by prime p  <=>  not all k draws avoid multiples of p
        bad = int(sp.binomial(int(N) - int(N) // int(p), int(k)))
        tot = int(sp.binomial(int(N), int(k)))
        val = sp.simplify(1 - sp.Rational(bad, tot))
        if not (0 < val < 1):
            raise AssertionError("product-div: degenerate probability")
        values = [val, sp.Rational(bad, tot), sp.Rational(1, 2),
                  sp.Rational(int(N) // int(p), int(N))]
        values = [sp.simplify(v) for v in values]
        if len(set(values)) < 4:
            values = [val, val + sp.Rational(1, tot), val - sp.Rational(1, tot),
                      val + sp.Rational(2, tot)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"$k$ different integers are chosen at random without replacement "
                     f"from $1, 2, \\ldots, N$, with $N={N}$ and $k={k}$. The "
                     f"probability that their product is divisible by the prime "
                     f"$p={p}$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Complement: the product fails to be divisible by "
                                   "the prime p exactly when every chosen integer "
                                   "avoids the multiples of p."),
                "steps": [
                    {"stepNumber": 1, "title": "Avoidance count",
                     "bodyLatex": (f"$\\lfloor {N}/{p} \\rfloor = {int(N)//int(p)}$ "
                                   f"multiples of $p$ lie in the range, so "
                                   f"{int(N) - int(N)//int(p)} integers avoid $p$, and "
                                   f"there are $\\binom{{{int(N) - int(N)//int(p)}}}{{{k}}} "
                                   f"= {bad}$ avoidance draws.")},
                    {"stepNumber": 2, "title": "All draws",
                     "bodyLatex": (f"$\\binom{{{N}}}{{{k}}} = {tot}$ draws in all.")},
                    {"stepNumber": 3, "title": "Complement",
                     "bodyLatex": (f"$P = 1 - \\dfrac{{{bad}}}{{{tot}}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: 1 - C({int(N)-int(N)//int(p)},{k})/"
                                      f"C({N},{k}) = {val}."),
            },
        }


class M11CardsSubset(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE 2018 SOLVED-297 two-aces; classical card drawing)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_cards_subset"
    difficulty = "easy"; tags = ["probability", "classical", "cards"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([4, 8, 12, 13, 26]))
        val = sp.simplify(sp.Rational(int(sp.binomial(int(m), 2)),
                                      int(sp.binomial(52, 2))))
        values = [val, sp.Rational(int(m), 52), sp.Rational(2 * int(m), 52),
                  sp.simplify(2 * val)]                  # double-count slip
        values = [sp.simplify(v) for v in values]
        if len(set(values)) < 4:
            values = [val, val + sp.Rational(1, 1326), val - sp.Rational(1, 1326),
                      val + sp.Rational(2, 1326)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"Two cards are drawn together at random from a well-shuffled "
                     f"pack of $52$ cards. The pack contains a special class of $m$ "
                     f"cards with $m={m}$. The probability that both cards drawn "
                     f"belong to this class is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Classical count: C(m, 2) favourable pairs out of "
                                   "C(52, 2) equally likely pairs."),
                "steps": [
                    {"stepNumber": 1, "title": "Favourable pairs",
                     "bodyLatex": (f"$\\binom{{{m}}}{{2}} = "
                                   f"{int(sp.binomial(int(m), 2))}$ pairs lie inside "
                                   f"the special class.")},
                    {"stepNumber": 2, "title": "All pairs",
                     "bodyLatex": (f"$\\binom{{52}}{{2}} = {int(sp.binomial(52, 2))}$ "
                                   f"pairs in the pack.")},
                    {"stepNumber": 3, "title": "Ratio",
                     "bodyLatex": (f"$P = \\dfrac{{{int(sp.binomial(int(m), 2))}}}"
                                   f"{{{int(sp.binomial(52, 2))}}} = {latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: C({m},2)/C(52,2) = {val}."),
            },
        }


class M11SubsetSpecial(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET legacy 2021 Q20 horses; subset-contains-special counting)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_subset_special"
    difficulty = "easy"; tags = ["probability", "classical", "combinations"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([4, 5, 6, 7, 8]))
        k = sp.Integer(rng.randint(2, int(n) - 1))
        val = sp.Rational(int(k), int(n))
        values = [val, 1 - val, sp.Rational(int(k) + 1, int(n)),
                  sp.Rational(int(k), int(n) + 1)]
        values = [sp.simplify(v) for v in values]
        if len(set(values)) < 4:
            values = [val, val + sp.Rational(1, int(n)), val - sp.Rational(1, int(n)),
                      val + sp.Rational(2, int(n))]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"A race has $n$ horses, and a bettor picks $k$ of them at "
                     f"random, with $n={n}$ and $k={k}$. The probability that his "
                     f"pick includes the winning horse is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Symmetry: each of the n horses is equally likely "
                                   "to be the winner, and k of them are held, so the "
                                   "chance is k/n."),
                "steps": [
                    {"stepNumber": 1, "title": "Favourable horses",
                     "bodyLatex": (f"Among the $n={n}$ horses, the $k={k}$ held ones "
                                   f"include the winner in $k$ of the $n$ equally "
                                   f"likely cases.")},
                    {"stepNumber": 2, "title": "Ratio",
                     "bodyLatex": (f"$P = \\dfrac{{{k}}}{{{n}}} = {latex_expr(val)}$.")},
                ],
                "verification_note": f"sympy: P = k/n = {k}/{n} = {val}.",
            },
        }


class M11QuadraticConditionCount(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE 2026 Q3 discriminant counting; JEE Main 2024/2021 repeated-root family)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_quadratic_condition_count"
    difficulty = "hard"; tags = ["probability", "classical", "quadratic"]

    def make(self, rng: SeededRNG):
        s = sp.Integer(rng.choice([2, 3, 4, 5, 6]))
        cond = rng.choice(["ge", "eq", "lt"])
        total = int(s) ** 3
        ge = eq = 0
        for aa in range(1, int(s) + 1):
            for bb in range(1, int(s) + 1):
                for cc in range(1, int(s) + 1):
                    disc = bb * bb - 4 * aa * cc
                    if disc > 0:
                        ge += 1
                    elif disc == 0:
                        ge += 1
                        eq += 1
        count = {"ge": ge, "eq": eq, "lt": total - ge}[cond]
        if count in (0, total):
            raise AssertionError("quadratic-cond: degenerate count")
        val = sp.Rational(count, total)
        phrase = {"ge": "has at least one real root",
                  "eq": "has a repeated real root",
                  "lt": "has no real root"}[cond]
        values = [val, sp.Rational(total - count, total), sp.Rational(1, 2),
                  sp.Rational(count + 1 if count < total else count - 1, total)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + sp.Rational(1, total), val - sp.Rational(1, total),
                      val + sp.Rational(2, total)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"The coefficients $a$, $b$, $c$ of the quadratic "
                     f"$y = ax^{{2}} + bx + c$ are chosen independently and "
                     f"uniformly at random from $\\{{1, 2, \\ldots, s\\}}$ with "
                     f"$s={s}$. The probability that the equation $y = 0$ {phrase} is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Discriminant test: b^2 - 4ac decides the root "
                                   "type; count the s^3 equally likely coefficient "
                                   "triples."),
                "steps": [
                    {"stepNumber": 1, "title": "Enumerate the discriminant",
                     "bodyLatex": (f"Each triple from $\\{{1, \\ldots, {s}\\}}$ gives "
                                   f"$b^2 - 4ac$; scanning all ${total}$ triples, "
                                   f"{count} satisfy the stated root condition.")},
                    {"stepNumber": 2, "title": "Divide by the total",
                     "bodyLatex": (f"$P = \\dfrac{{{count}}}{{{total}}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: favourable triples = {count} of "
                                      f"{total}; P = {val}."),
            },
        }


class M11ApTriple(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE 2026 Q46; JEE Main 2026/2020 A.P.-triple family)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_ap_triple"
    difficulty = "medium"; tags = ["probability", "classical", "counting"]

    def make(self, rng: SeededRNG):
        N = sp.Integer(rng.choice([4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16]))
        count = 0
        for x in range(1, int(N) - 1):
            for y in range(x + 1, int(N)):
                z = 2 * y - x
                if z <= int(N):
                    count += 1
        tot = int(sp.binomial(int(N), 3))
        if count in (0, tot):
            raise AssertionError("ap-triple: degenerate count")
        val = sp.Rational(count, tot)
        values = [val, sp.Rational(tot - count, tot), sp.Rational(1, 6),
                  sp.Rational(count + 1, tot)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [val, val + sp.Rational(1, tot), val - sp.Rational(1, tot),
                      val + sp.Rational(2, tot)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"Three different integers are chosen at random from "
                     f"$1, 2, \\ldots, N$ with $N={N}$. The probability that they "
                     f"form an arithmetic progression (in some order) is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("A 3-set is an A.P. exactly when its middle element "
                                   "is the average of the other two; count those "
                                   "triples over C(N, 3)."),
                "steps": [
                    {"stepNumber": 1, "title": "Count A.P. triples",
                     "bodyLatex": (f"Choosing the middle term $y$ and the step, every "
                                   f"A.P. is $x < y < z$ with $x + z = 2y$; scanning "
                                   f"the range gives ${count}$ such triples.")},
                    {"stepNumber": 2, "title": "All triples",
                     "bodyLatex": (f"$\\binom{{{N}}}{{3}} = {tot}$ triples in all.")},
                    {"stepNumber": 3, "title": "Ratio",
                     "bodyLatex": (f"$P = \\dfrac{{{count}}}{{{tot}}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: A.P. triples = {count} of {tot}; "
                                      f"P = {val}."),
            },
        }


class M11MinTossesAtLeast(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE 2018 Q11; JEE Main 2019/2020 minimum-toss family)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_min_tosses_atleast"
    difficulty = "medium"; tags = ["probability", "binomial", "inequality"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2]))
        b = sp.Integer(rng.choice([3, 4, 5, 6, 10]))
        if a >= b:
            raise AssertionError("min-tosses: improper fraction")
        p = sp.Rational(int(a), int(b))
        c, d = rng.choice([(1, 2), (3, 4), (9, 10), (19, 20), (99, 100)])
        t = sp.Rational(c, d)
        n = 1
        while 1 - (1 - p) ** n < t:
            n += 1
            if n > 500:
                raise AssertionError("min-tosses: no solution")
        values = [sp.Integer(n), sp.Integer(n) + 1, sp.Integer(n) - 1,
                  sp.Integer(n) + 2]
        if n - 1 < 1:
            values = [sp.Integer(n), sp.Integer(n) + 1, sp.Integer(n) + 2,
                      sp.Integer(n) + 3]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"A coin has probability $p = \\dfrac{{a}}{{b}}$ of landing "
                     f"heads with $a={a}$, $b={b}$, and is tossed repeatedly. The "
                     f"smallest number $n$ of tosses for which the probability of at "
                     f"least one head is at least $t = \\dfrac{{c}}{{d}}$ with "
                     f"$c={c}$, $d={d}$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("P(no head in n tosses) = (1 - p)^n, so the least n "
                                   "with 1 - (1 - p)^n >= t is required."),
                "steps": [
                    {"stepNumber": 1, "title": "Set up the inequality",
                     "bodyLatex": (f"$1 - (1 - \\dfrac{{{a}}}{{{b}}})^{{n}} \\ge "
                                   f"\\dfrac{{{c}}}{{{d}}}$, i.e. "
                                   f"$(1 - \\dfrac{{{a}}}{{{b}}})^{{n}} \\le "
                                   f"{latex_expr(1 - t)}$.")},
                    {"stepNumber": 2, "title": "Test successive n",
                     "bodyLatex": (f"Since $1 - p = {latex_expr(1 - p)}$, the first "
                                   f"exponent meeting the bound is $n = {n}$.")},
                ],
                "verification_note": (f"sympy: least n with 1-(1-{p})^n >= {t} is {n}."),
            },
        }


class M11AtLeastOneN(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET legacy 2017 B.Sc Q80; WBJEE 2019 Q5 four-solver family; n >= 3)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_at_least_one_n"
    difficulty = "medium"; tags = ["probability", "independence", "complement"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([3, 4, 5]))
        a = sp.Integer(rng.choice([1, 2, 3]))
        b = sp.Integer(rng.choice([4, 5, 6, 8, 10]))
        if a >= b:
            raise AssertionError("at-least-one: improper fraction")
        p = sp.Rational(int(a), int(b))
        val = sp.simplify(1 - (1 - p) ** int(n))
        if not (0 < val < 1):
            raise AssertionError("at-least-one: degenerate probability")
        values = [val, sp.simplify((1 - p) ** int(n)),   # P(none)
                  sp.simplify(p),                        # single trial
                  sp.simplify(p ** int(n))]              # P(all): wrong direction
        if len({sp.simplify(v) for v in values}) < 4:
            values = _fallback4(val)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"$n$ independent events each occur with probability "
                     f"$p = \\dfrac{{a}}{{b}}$, where $n={n}$, $a={a}$, $b={b}$. "
                     f"The probability that at least one of the $n$ events occurs is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("P(at least one) = 1 - P(none) = 1 - (1 - p)^n for "
                                   "independent events."),
                "steps": [
                    {"stepNumber": 1, "title": "Probability none occurs",
                     "bodyLatex": (f"$P(\\text{{none}}) = "
                                   f"\\left(1 - \\dfrac{{{a}}}{{{b}}}\\right)^{{{n}}} = "
                                   f"{latex_expr((1 - p) ** int(n))}$.")},
                    {"stepNumber": 2, "title": "Complement",
                     "bodyLatex": (f"$P(\\text{{at least one}}) = 1 - "
                                   f"{latex_expr((1 - p) ** int(n))} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: 1-(1-{p})^{n} = {val}."),
            },
        }


class M11ExactlyOneOfTwo(BaseGenerator):
    """Tier 1 — PYQ-backed (workbook SF15/MCQ10; JEE Main 2020/2021 exactly-one family)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_exactly_one_of_two"
    difficulty = "medium"; tags = ["probability", "inclusion-exclusion"]

    def make(self, rng: SeededRNG):
        pa = sp.Rational(*rng.choice([(1, 2), (1, 3), (3, 10), (2, 5), (1, 4)]))
        pb = sp.Rational(*rng.choice([(1, 2), (1, 4), (1, 5), (3, 5), (2, 3)]))
        lo = max(sp.Rational(0), pa + pb - 1)
        hi = min(pa, pb)
        cands = sorted({sp.Rational(j, D)
                        for D in (6, 10, 12, 15, 20, 30)
                        for j in range(0, D + 1) if lo <= sp.Rational(j, D) <= hi})
        if not cands:
            raise AssertionError("exactly-one: empty intersection pool")
        i = rng.choice(cands)
        val = sp.simplify(pa + pb - 2 * i)
        if not (0 < val < 1):
            raise AssertionError("exactly-one: answer out of range")
        values = [val, sp.simplify(pa + pb - i),          # union: missed the -i
                  sp.simplify(1 - pa - pb + i),           # neither occurs
                  sp.simplify(abs(pa - pb))]              # difference slip
        if len({sp.simplify(v) for v in values}) < 4:
            values = _fallback4(val)
        options, correct = build_options(rng, values, [0])
        i_r = sp.Rational(i)
        return {
            "stem": (f"If $P(A) = \\dfrac{{a}}{{n}}$, $P(B) = \\dfrac{{b}}{{m}}$ and "
                     f"$P(A \\cap B) = \\dfrac{{c}}{{k}}$ with $a={pa.p}$, "
                     f"$n={pa.q}$, $b={pb.p}$, $m={pb.q}$, $c={i_r.p}$, "
                     f"$k={i_r.q}$, then the probability that exactly one of the "
                     f"events $A$, $B$ occurs is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Exactly one = P(A) + P(B) - 2 P(A n B): each "
                                   "intersection point is counted twice in the sum "
                                   "and must be removed twice."),
                "steps": [
                    {"stepNumber": 1, "title": "Sum the marginals",
                     "bodyLatex": (f"$P(A) + P(B) = \\dfrac{{{pa.p}}}{{{pa.q}}} + "
                                   f"\\dfrac{{{pb.p}}}{{{pb.q}}} = "
                                   f"{latex_expr(pa + pb)}$.")},
                    {"stepNumber": 2, "title": "Remove the intersection twice",
                     "bodyLatex": (f"$P(A \\text{{ only}}) + P(B \\text{{ only}}) = "
                                   f"{latex_expr(pa + pb)} - 2\\cdot"
                                   f"\\dfrac{{{i_r.p}}}{{{i_r.q}}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: a+b-2i = {pa}+{pb}-2({i_r}) = {val}."),
            },
        }


class M11ComplementSum(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2022 Q30 official: P(A')+P(B') from union and intersection)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_complement_sum"
    difficulty = "medium"; tags = ["probability", "addition-theorem", "complement"]

    def make(self, rng: SeededRNG):
        u, v = rng.choice([(1, 2), (2, 3), (3, 5), (3, 4), (4, 5), (5, 6), (5, 8)])
        union = sp.Rational(u, v)
        cands = sorted({sp.Rational(j, D)
                        for D in (6, 8, 10, 12, 15, 20)
                        for j in range(0, D + 1)
                        if 0 < sp.Rational(j, D) <= union})
        if not cands:
            raise AssertionError("complement-sum: empty intersection pool")
        i = sp.Rational(rng.choice(cands))
        val = sp.simplify(2 - union - i)
        if val <= 0:
            raise AssertionError("complement-sum: non-positive answer")
        values = [val, sp.simplify(2 - union), sp.simplify(union + i),
                  sp.simplify(1 - i)]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = [val, val + sp.Rational(1, 20), val - sp.Rational(1, 20),
                      val + sp.Rational(1, 10)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"If $P(A \\cup B) = \\dfrac{{u}}{{v}}$ and "
                     f"$P(A \\cap B) = \\dfrac{{c}}{{k}}$ with $u={u}$, $v={v}$, "
                     f"$c={i.p}$, $k={i.q}$, then $P(A')+P(B')$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("P(A) + P(B) = P(A u B) + P(A n B), and "
                                   "P(A') + P(B') = 2 - P(A) - P(B)."),
                "steps": [
                    {"stepNumber": 1, "title": "Recover the marginal sum",
                     "bodyLatex": (f"$P(A) + P(B) = \\dfrac{{{u}}}{{{v}}} + "
                                   f"\\dfrac{{{i.p}}}{{{i.q}}} = "
                                   f"{latex_expr(union + i)}$.")},
                    {"stepNumber": 2, "title": "Subtract from 2",
                     "bodyLatex": (f"$P(A')+P(B') = 2 - {latex_expr(union + i)} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: 2 - union - int = 2 - {union} - {i} "
                                      f"= {val}."),
            },
        }


class M11DemorganUnionComplement(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2024 Q30 official: P(A' u B') via De Morgan)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_demorgan_union_complement"
    difficulty = "medium"; tags = ["probability", "de-morgan", "complement"]

    def make(self, rng: SeededRNG):
        pa = sp.Rational(*rng.choice([(1, 2), (1, 3), (2, 5), (3, 10), (1, 4), (3, 5)]))
        pb = sp.Rational(*rng.choice([(1, 2), (1, 4), (1, 5), (2, 3), (3, 4), (2, 5)]))
        lo = max(sp.Rational(0), 1 - pa - pb)
        hi = min(1 - pa, 1 - pb)
        cands = sorted({sp.Rational(j, D)
                        for D in (6, 10, 12, 15, 20, 30)
                        for j in range(0, D + 1) if lo <= sp.Rational(j, D) <= hi})
        cands = [c for c in cands if c > lo]     # strict: keeps P(A' u B') < 1
        if not cands:
            raise AssertionError("demorgan: empty intersection pool")
        pc = sp.Rational(rng.choice(cands))
        val = sp.simplify(2 - pa - pb - pc)
        if not (0 < val < 1):
            raise AssertionError("demorgan: answer out of range")
        values = [val, sp.simplify(1 - pc),          # P(A u B)
                  sp.simplify(pa + pb + pc - 1),     # P(A n B): classic slip
                  pc]                                # P(A' n B'): De Morgan slip
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = _fallback4(val)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"If $P(A) = \\dfrac{{a}}{{n}}$, $P(B) = \\dfrac{{b}}{{m}}$ and "
                     f"$P(A' \\cap B') = \\dfrac{{c}}{{k}}$ with $a={pa.p}$, "
                     f"$n={pa.q}$, $b={pb.p}$, $m={pb.q}$, $c={pc.p}$, "
                     f"$k={pc.q}$, then $P(A' \\cup B')$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("De Morgan: A' u B' is the complement of A n B, "
                                   "so P(A' u B') = 1 - P(A n B) with "
                                   "P(A n B) = P(A) + P(B) - P(A u B)."),
                "steps": [
                    {"stepNumber": 1, "title": "Recover P(A u B)",
                     "bodyLatex": (f"$P(A \\cup B) = 1 - P(A' \\cap B') = "
                                   f"1 - \\dfrac{{{pc.p}}}{{{pc.q}}} = "
                                   f"{latex_expr(1 - pc)}$.")},
                    {"stepNumber": 2, "title": "Intersection then complement",
                     "bodyLatex": (f"$P(A \\cap B) = {latex_expr(pa)} + "
                                   f"{latex_expr(pb)} - {latex_expr(1 - pc)} = "
                                   f"{latex_expr(pa + pb - 1 + pc)}$, so "
                                   f"$P(A' \\cup B') = 1 - "
                                   f"{latex_expr(pa + pb - 1 + pc)} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: 2 - pa - pb - pc = {val}."),
            },
        }


class M11IndependentFromConditionals(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2023 Q30 official numeric kernel: recover P(B) from conditionals)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_independent_from_conditionals"
    difficulty = "medium"; tags = ["probability", "conditional", "independence"]

    def make(self, rng: SeededRNG):
        combos = []
        for (a, n) in [(1, 4), (1, 3), (1, 2), (2, 5), (3, 10)]:
            for (c, k) in [(1, 4), (1, 3), (1, 2), (2, 3), (3, 5)]:
                for (d, l) in [(1, 2), (1, 3), (3, 4), (2, 5), (4, 5)]:
                    pa, v, w = sp.Rational(a, n), sp.Rational(c, k), sp.Rational(d, l)
                    if pa * w < v:             # strict: keeps P(B) = pa*w/v < 1
                        combos.append((a, n, c, k, d, l))
        if not combos:
            raise AssertionError("indep-cond: empty pool")
        a, n, c, k, d, l = rng.choice(combos)
        pa, v, w = sp.Rational(a, n), sp.Rational(c, k), sp.Rational(d, l)
        val = sp.simplify(pa * w / v)
        if not (0 < val < 1):
            raise AssertionError("indep-cond: P(B) out of range")
        values = [val, sp.simplify(pa * w), sp.simplify(w), sp.simplify(v)]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = _fallback4(val)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"Events $A$ and $B$ satisfy $P(A) = \\dfrac{{a}}{{n}}$, "
                     f"$P(A \\mid B) = \\dfrac{{c}}{{k}}$ and "
                     f"$P(B \\mid A) = \\dfrac{{d}}{{l}}$ with $a={a}$, $n={n}$, "
                     f"$c={c}$, $k={k}$, $d={d}$, $l={l}$. Then $P(B)$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("The multiplication rule in both directions: "
                                   "P(A n B) = P(A)P(B|A) = P(B)P(A|B), so "
                                   "P(B) = P(A)P(B|A)/P(A|B)."),
                "steps": [
                    {"stepNumber": 1, "title": "Intersection from A's side",
                     "bodyLatex": (f"$P(A \\cap B) = P(A)\\,P(B \\mid A) = "
                                   f"\\dfrac{{{a}}}{{{n}}}\\cdot\\dfrac{{{d}}}{{{l}}} "
                                   f"= {latex_expr(pa * w)}$.")},
                    {"stepNumber": 2, "title": "Divide by P(A|B)",
                     "bodyLatex": (f"$P(B) = \\dfrac{{P(A \\cap B)}}{{P(A \\mid B)}} "
                                   f"= \\dfrac{{{latex_expr(pa * w)}}}"
                                   f"{{{latex_expr(v)}}} = {latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: P(B) = pa*w/v = {val}."),
            },
        }


class M11MultiplicationConditional(BaseGenerator):
    """Tier 1 — PYQ-backed (workbook MCQ04; JEE Main 2021 missile-interception multiplication)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_multiplication_conditional"
    difficulty = "easy"; tags = ["probability", "conditional", "multiplication"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        n = sp.Integer(rng.choice([4, 5, 6, 8, 10]))
        c = sp.Integer(rng.choice([1, 2, 3]))
        k = sp.Integer(rng.choice([2, 3, 4, 5, 6]))
        if a >= n or c > k:
            raise AssertionError("mult-cond: improper fractions")
        pa, v = sp.Rational(a, n), sp.Rational(c, k)
        val = sp.simplify(pa * v)
        if not (0 < val < 1):
            raise AssertionError("mult-cond: degenerate probability")
        values = [val, pa, v, sp.simplify(pa + v - pa * v)]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = [val, val + sp.Rational(1, 40), val - sp.Rational(1, 40),
                      val + sp.Rational(1, 20)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"If $P(A) = \\dfrac{{a}}{{n}}$ and "
                     f"$P(B \\mid A) = \\dfrac{{c}}{{k}}$ with $a={a}$, $n={n}$, "
                     f"$c={c}$, $k={k}$, then $P(A \\cap B)$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Multiplication rule: P(A n B) = P(A) P(B | A)."),
                "steps": [
                    {"stepNumber": 1, "title": "Identify the factors",
                     "bodyLatex": (f"The rule $P(A \\cap B) = P(A)\\,P(B \\mid A)$ "
                                   f"uses $P(A) = \\dfrac{{{a}}}{{{n}}}$ and "
                                   f"$P(B \\mid A) = \\dfrac{{{c}}}{{{k}}}$.")},
                    {"stepNumber": 2, "title": "Multiply",
                     "bodyLatex": (f"$P(A \\cap B) = \\dfrac{{{a}}}{{{n}}}\\cdot"
                                   f"\\dfrac{{{c}}}{{{k}}} = {latex_expr(val)}$.")},
                ],
                "verification_note": f"sympy: P(A n B) = (a/n)(c/k) = {val}.",
            },
        }


class M11ConditionalDraw(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025 second-draw conditioning; workbook SF06 family)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_conditional_draw"
    difficulty = "medium"; tags = ["probability", "conditional", "sampling"]

    def make(self, rng: SeededRNG):
        w = sp.Integer(rng.choice([2, 3, 4, 5]))
        b = sp.Integer(rng.choice([2, 3, 4, 5, 6]))
        n = w + b
        second_black = rng.choice([True, False])
        first_black = rng.choice([True, False])
        cX = b if second_black else w          # colour of the given (second) draw
        cY = b if first_black else w           # colour asked about the first draw
        if cX < 2:
            raise AssertionError("cond-draw: given colour has fewer than two balls")
        same_colour = bool(second_black) == bool(first_black)
        if same_colour:
            val = sp.Rational(cX - 1, n - 1)
        else:
            val = sp.Rational(cY, n - 1)
        if not (0 < val < 1):
            raise AssertionError("cond-draw: degenerate probability")
        other = sp.Rational((n - cX) if same_colour else (n - cY), n - 1)
        values = [val, sp.Rational(cX, n), other, sp.Rational(cY, n)]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = [val, val + sp.Rational(1, 20), val - sp.Rational(1, 20),
                      val + sp.Rational(1, 10)]
        options, correct = build_options(rng, values, [0])
        word = lambda black: "black" if black else "white"
        return {
            "stem": (f"A bag contains $w$ white and $b$ black balls with $w={w}$, "
                     f"$b={b}$. Two balls are drawn one after another without "
                     f"replacement. Given that the second ball drawn is "
                     f"{word(second_black)}, the probability that the first ball "
                     f"drawn is {word(first_black)} is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("P(first = Y | second = X) = P(first = Y and "
                                   "second = X) / P(second = X); the second draw's "
                                   "marginal equals the first's by symmetry."),
                "steps": [
                    {"stepNumber": 1, "title": "Joint probability",
                     "bodyLatex": (f"Drawing {word(first_black)} then "
                                   f"{word(second_black)} has probability "
                                   f"$\\dfrac{{{cY}}}{{{n}}}\\cdot"
                                   f"\\dfrac{{{cX - 1 if same_colour else cX}}}{{{n - 1}}}$"
                                   f".")},
                    {"stepNumber": 2, "title": "Divide by the given event",
                     "bodyLatex": (f"$P(\\text{{second is {word(second_black)}}}) = "
                                   f"\\dfrac{{{cX}}}{{{n}}}$, so the ratio simplifies "
                                   f"to $\\dfrac{{{latex_expr(val.numerator)}}}"
                                   f"{{{latex_expr(val.denominator)}}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: conditional ratio = {val} "
                                      f"(n = {n})."),
            },
        }


class M11ConditionalSumEvent(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2020 sum-multiple conditioning; JEE 2019 given-sum-even family)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_conditional_sum_event"
    difficulty = "hard"; tags = ["probability", "conditional", "dice"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([3, 4, 5]))
        both_even = rng.choice([True, False])
        pairs = [(i, j) for i in range(1, 7) for j in range(1, 7)
                 if (i + j) % int(m) == 0]
        if not pairs:
            raise AssertionError("cond-sum: empty conditioning set")
        if both_even:
            r = 0
            fav = [p for p in pairs if p[0] % 2 == 0 and p[1] % 2 == 0]
        else:
            r = sp.Integer(rng.randint(1, 6))
            fav = [p for p in pairs if p[0] == int(r)]
        if not fav or len(fav) == len(pairs):
            raise AssertionError("cond-sum: degenerate conditioning")
        val = sp.Rational(len(fav), len(pairs))
        values = [val, sp.Rational(len(pairs) - len(fav), len(pairs)),
                  sp.Rational(1, 2), sp.Rational(1, 6)]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = [val, val + sp.Rational(1, 36), val - sp.Rational(1, 36),
                      val + sp.Rational(1, 18)]
        options, correct = build_options(rng, values, [0])
        if both_even:
            ask = "both dice show even numbers"
        else:
            ask = f"the first die shows $r$ with $r={r}$"
        return {
            "stem": (f"Two fair dice are thrown together. Given that the sum $s$ of "
                     f"the numbers on the upper faces is divisible by $m$ with "
                     f"$m={m}$, the probability that {ask} is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Conditional probability over the equally likely "
                                   "dice pairs: restrict the sample space to pairs "
                                   "whose sum is divisible by m, then count the "
                                   "favourable ones."),
                "steps": [
                    {"stepNumber": 1, "title": "Conditioning set",
                     "bodyLatex": (f"Of the $36$ pairs, ${len(pairs)}$ have sum "
                                   f"divisible by $m={m}$.")},
                    {"stepNumber": 2, "title": "Favourable pairs",
                     "bodyLatex": (f"{len(fav)} of those satisfy the stated event, so "
                                   f"$P = \\dfrac{{{len(fav)}}}{{{len(pairs)}}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: {len(fav)}/{len(pairs)} = {val}."),
            },
        }


class M11IndependentPairSolve(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2025 Q37 official numeric kernel: p+q from product and neither)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_independent_pair_solve"
    difficulty = "hard"; tags = ["probability", "independence", "algebra"]

    def make(self, rng: SeededRNG):
        pa = sp.Rational(*rng.choice([(1, 2), (1, 3), (2, 5), (1, 4), (3, 10), (2, 7)]))
        pb = sp.Rational(*rng.choice([(1, 2), (1, 4), (1, 5), (3, 4), (2, 3), (3, 7)]))
        # draw the probability pair first; product and neither are derived from it
        prod = sp.simplify(pa * pb)
        neither = sp.simplify((1 - pa) * (1 - pb))
        val = sp.simplify(pa + pb)          # = 1 - neither + prod
        if val <= 0 or val >= 2:
            raise AssertionError("pair-solve: answer out of range")
        values = [val, sp.simplify(prod + neither), sp.simplify(1 - neither),
                  sp.simplify(1 - neither - prod)]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = [val, val + sp.Rational(1, 12), val - sp.Rational(1, 12),
                      val + sp.Rational(1, 6)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"If $A$ and $B$ are independent with "
                     f"$P(A)\\,P(B) = \\dfrac{{u}}{{v}}$ and "
                     f"$P(A' \\cap B') = \\dfrac{{c}}{{k}}$ with $u={prod.p}$, "
                     f"$v={prod.q}$, $c={neither.p}$, $k={neither.q}$, then "
                     f"$P(A) + P(B)$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("For independent events P(A' n B') = "
                                   "(1 - P(A))(1 - P(B)), and expanding gives "
                                   "P(A) + P(B) = 1 - P(A' n B') + P(A)P(B)."),
                "steps": [
                    {"stepNumber": 1, "title": "Expand the complement product",
                     "bodyLatex": (f"$(1 - P(A))(1 - P(B)) = 1 - "
                                   f"[P(A)+P(B)] + P(A)P(B) = "
                                   f"\\dfrac{{{neither.p}}}{{{neither.q}}}$.")},
                    {"stepNumber": 2, "title": "Solve for the sum",
                     "bodyLatex": (f"$P(A)+P(B) = 1 - "
                                   f"\\dfrac{{{neither.p}}}{{{neither.q}}} + "
                                   f"\\dfrac{{{prod.p}}}{{{prod.q}}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: 1 - neither + prod = {val}."),
            },
        }


class M11IndependentSolveOrdered(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2024 Q40 official numeric kernel with P(A)+P(B) > 1 selection)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_independent_solve_ordered"
    difficulty = "hard"; tags = ["probability", "independence", "algebra"]

    def make(self, rng: SeededRNG):
        pa = sp.Rational(*rng.choice([(3, 5), (2, 3), (3, 4), (4, 5), (5, 6), (2, 5)]))
        pb = sp.Rational(*rng.choice([(2, 3), (3, 4), (4, 5), (1, 2), (3, 5), (5, 6)]))
        if pa + pb <= 1:
            raise AssertionError("indep-ordered: need P(A)+P(B) > 1")
        x = sp.simplify((1 - pa) * pb)       # P(A' n B)
        y = sp.simplify(pa * (1 - pb))       # P(A n B')
        val = pb
        values = [val, pa, sp.simplify(1 - pb), sp.simplify(x / (x + y))]
        values = [sp.simplify(v2) for v2 in values]
        if len(set(values)) < 4:
            values = [val, val + sp.Rational(1, 12), val - sp.Rational(1, 12),
                      val + sp.Rational(1, 6)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"If $A$ and $B$ are independent with "
                     f"$P(A' \\cap B) = \\dfrac{{x_1}}{{k_1}}$ and "
                     f"$P(A \\cap B') = \\dfrac{{x_2}}{{k_2}}$ with $x_1={x.p}$, "
                     f"$k_1={x.q}$, $x_2={y.p}$, $k_2={y.q}$, and "
                     f"$P(A) + P(B) > 1$, then $P(B)$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Independence factorises both mixed "
                                   "intersections; the system in P(A), P(B) has two "
                                   "complementary roots, and P(A)+P(B) > 1 selects "
                                   "the drawn solution."),
                "steps": [
                    {"stepNumber": 1, "title": "Set up the system",
                     "bodyLatex": (f"$(1-P(A))P(B) = \\dfrac{{{x.p}}}{{{x.q}}}$ and "
                                   f"$P(A)(1-P(B)) = \\dfrac{{{y.p}}}{{{y.q}}}$; "
                                   f"subtracting gives $P(A) - P(B) = "
                                   f"{latex_expr(y - x)}$.")},
                    {"stepNumber": 2, "title": "Quadratic in P(B)",
                     "bodyLatex": (f"Eliminating P(A) yields "
                                   f"$P(B)^2 - (1 + x - y)P(B) + x = 0$ with "
                                   f"$x = {latex_expr(x)}$, "
                                   f"$y = {latex_expr(y)}$.")},
                    {"stepNumber": 3, "title": "Select the ordered root",
                     "bodyLatex": (f"The two roots pair up as $(P(A), P(B))$ and its "
                                   f"double complement; the condition "
                                   f"$P(A)+P(B) > 1$ keeps "
                                   f"$P(B) = {latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: root with a+b>1 gives P(B) = {val}."),
            },
        }


class M11BayesTwoUrn(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2026 Q8 official; JEE Main 2024 two-bag Bayes)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_bayes_two_urn"
    difficulty = "medium"; tags = ["probability", "bayes", "urn"]

    def make(self, rng: SeededRNG):
        r1 = sp.Integer(rng.randint(1, 6)); b1 = sp.Integer(rng.randint(1, 6))
        r2 = sp.Integer(rng.randint(1, 6)); b2 = sp.Integer(rng.randint(1, 6))
        if r1 + b1 < 3 or r2 + b2 < 3:
            raise AssertionError("bayes-two: urn too small")
        ev_red = rng.choice([True, False])
        j = sp.Integer(rng.choice([1, 2]))
        c1 = r1 if ev_red else b1
        c2 = r2 if ev_red else b2
        n1, n2 = r1 + b1, r2 + b2
        post1 = sp.Rational(c1, n1)
        post2 = sp.Rational(c2, n2)
        val = sp.simplify(post1 / (post1 + post2))
        ask = post1 if int(j) == 1 else post2
        val = sp.simplify(ask / (post1 + post2))
        if not (0 < val < 1):
            raise AssertionError("bayes-two: degenerate posterior")
        other = sp.simplify(1 - val)
        values = [val, other, sp.Rational(1, 2), post1 if int(j) == 1 else post2]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = [val, val + sp.Rational(1, 20), val - sp.Rational(1, 20),
                      val + sp.Rational(1, 10)]
        options, correct = build_options(rng, values, [0])
        colour = "red" if ev_red else "blue"
        urn = "I" if int(j) == 1 else "II"
        return {
            "stem": (f"Urn I contains $r_1$ red and $b_1$ blue balls; urn II "
                     f"contains $r_2$ red and $b_2$ blue balls, with $r_1={r1}$, "
                     f"$b_1={b1}$, $r_2={r2}$, $b_2={b2}$. An urn is chosen at "
                     f"random (each with probability $\\dfrac{{1}}{{2}}$) and one "
                     f"ball is drawn from it; the ball drawn is {colour}. The "
                     f"probability that it came from urn {urn} is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Bayes with equal priors: posterior is "
                                   "likelihood / (sum of likelihoods), where the "
                                   "likelihood of urn X is its share of {colour} "
                                   "balls."),
                "steps": [
                    {"stepNumber": 1, "title": "Likelihoods",
                     "bodyLatex": (f"$P(\\text{{{colour}}} \\mid I) = "
                                   f"\\dfrac{{{c1}}}{{{n1}}}$ and "
                                   f"$P(\\text{{{colour}}} \\mid II) = "
                                   f"\\dfrac{{{c2}}}{{{n2}}}$ (priors cancel).")},
                    {"stepNumber": 2, "title": "Normalise",
                     "bodyLatex": (f"$P({urn} \\mid \\text{{{colour}}}) = "
                                   f"\\dfrac{{{latex_expr(ask)}}}"
                                   f"{{{latex_expr(post1 + post2)}}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: Bayes posterior for urn {urn} = {val}."),
            },
        }


class M11BayesThreeUrn(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2024-0051 / 2025-0026 three-urn Bayes)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_bayes_three_urn"
    difficulty = "medium"; tags = ["probability", "bayes", "urn"]

    def make(self, rng: SeededRNG):
        counts = []
        for _ in range(3):
            r = sp.Integer(rng.randint(1, 6)); b = sp.Integer(rng.randint(1, 6))
            if r + b < 3:
                raise AssertionError("bayes-three: urn too small")
            counts.append((r, b))
        ev_red = rng.choice([True, False])
        j = sp.Integer(rng.choice([1, 2, 3]))
        likes = [sp.Rational(r if ev_red else b, r + b) for (r, b) in counts]
        total = sum(likes)
        val = sp.simplify(likes[int(j) - 1] / total)
        if not (0 < val < 1):
            raise AssertionError("bayes-three: degenerate posterior")
        values = [val, sp.simplify(sum(likes[i] for i in range(3) if i != int(j) - 1) / total),
                  sp.Rational(1, 3), sp.simplify(likes[int(j) - 1])]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = [val, val + sp.Rational(1, 20), val - sp.Rational(1, 20),
                      val + sp.Rational(1, 10)]
        options, correct = build_options(rng, values, [0])
        colour = "red" if ev_red else "blue"
        roman = ["I", "II", "III"][int(j) - 1]
        (r1, b1), (r2, b2), (r3, b3) = counts
        return {
            "stem": (f"Three urns I, II, III contain $r_1$, $b_1$; $r_2$, $b_2$; "
                     f"$r_3$, $b_3$ red, blue balls respectively, with $r_1={r1}$, "
                     f"$b_1={b1}$, $r_2={r2}$, $b_2={b2}$, $r_3={r3}$, $b_3={b3}$. "
                     f"An urn is chosen at random (each with probability "
                     f"$\\dfrac{{1}}{{3}}$) and one ball is drawn from it; the ball "
                     f"drawn is {colour}. The probability that it came from urn "
                     f"{roman} is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Bayes with equal priors 1/3: the priors cancel, "
                                   "so the posterior is the urn's likelihood share "
                                   "of the observed colour."),
                "steps": [
                    {"stepNumber": 1, "title": "Likelihoods",
                     "bodyLatex": (f"$\\ell_I = \\dfrac{{{counts[0][0] if ev_red else counts[0][1]}}}"
                                   f"{{{counts[0][0] + counts[0][1]}}}$, "
                                   f"$\\ell_{{II}} = \\dfrac{{{counts[1][0] if ev_red else counts[1][1]}}}"
                                   f"{{{counts[1][0] + counts[1][1]}}}$, "
                                   f"$\\ell_{{III}} = \\dfrac{{{counts[2][0] if ev_red else counts[2][1]}}}"
                                   f"{{{counts[2][0] + counts[2][1]}}}$ for {colour}.")},
                    {"stepNumber": 2, "title": "Normalise",
                     "bodyLatex": (f"$P(\\text{{urn {roman}}} \\mid {colour}) = "
                                   f"\\dfrac{{\\ell_{{\\text{{urn}}}}}}"
                                   f"{{{latex_expr(total)}}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: Bayes posterior for urn {roman} = {val}."),
            },
        }


class M11BayesPercentageSources(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2023-0084 three-machine / 2024-0055 two-plant; workbook EX02/MCQ05)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_bayes_defective_pct"
    difficulty = "medium"; tags = ["probability", "bayes", "quality"]

    def make(self, rng: SeededRNG):
        three = rng.choice([True, False])
        if three:
            p1 = sp.Integer(rng.choice([10, 20, 25, 30]))
            p2 = sp.Integer(rng.choice([10, 20, 30, 40]))
            p3 = 100 - p1 - p2
            if p3 < 10:
                raise AssertionError("bayes-pct: third share below 10")
            d1 = sp.Integer(rng.randint(1, 8))
            d2 = sp.Integer(rng.randint(1, 8))
            d3 = sp.Integer(rng.randint(1, 8))
            j = sp.Integer(rng.choice([1, 2, 3]))
            shares = [(p1, d1), (p2, d2), (p3, d3)]
        else:
            p1 = sp.Integer(rng.choice([40, 50, 55, 60, 65, 70]))
            p2 = 100 - p1
            d1 = sp.Integer(rng.randint(1, 8))
            d2 = sp.Integer(rng.randint(1, 8))
            p3, d3 = 0, 0
            j = sp.Integer(rng.choice([1, 2]))
            shares = [(p1, d1), (p2, d2)]
        num = shares[int(j) - 1][0] * shares[int(j) - 1][1]
        den = sum(p * d for p, d in shares)
        val = sp.Rational(num, den)
        if not (0 < val < 1):
            raise AssertionError("bayes-pct: degenerate posterior")
        values = [val, sp.simplify(1 - val),
                  sp.Rational(shares[int(j) - 1][0], 100), sp.Rational(1, len(shares))]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = [val, val + sp.Rational(1, 40), val - sp.Rational(1, 40),
                      val + sp.Rational(1, 20)]
        options, correct = build_options(rng, values, [0])
        if three:
            src = (f"Machine A produces $p_1\\%$ of the output, machine B "
                   f"$p_2\\%$ and machine C the rest, with $p_1={p1}$, "
                   f"$p_2={p2}$. Their defective rates are $d_1\\%$, $d_2\\%$, "
                   f"$d_3\\%$ with $d_1={d1}$, $d_2={d2}$, $d_3={d3}$. A "
                   f"randomly chosen item is found defective. The probability "
                   f"that it was made by machine "
                   f"{['A', 'B', 'C'][int(j) - 1]} is")
        else:
            src = (f"Machine A produces $p_1\\%$ of the output and machine B "
                   f"$p_2\\%$, with $p_1={p1}$, $p_2={p2}$. Their defective "
                   f"rates are $d_1\\%$ and $d_2\\%$ with $d_1={d1}$, "
                   f"$d_2={d2}$. A randomly chosen item is found defective. The "
                   f"probability that it was made by machine "
                   f"{['A', 'B'][int(j) - 1]} is")
        return {
            "stem": src,
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Bayes on shares: posterior for source j is "
                                   "(share_j x rate_j) / sum over sources of "
                                   "(share x rate)."),
                "steps": [
                    {"stepNumber": 1, "title": "Weight each source",
                     "bodyLatex": (f"Defective mass: " +
                                   " and ".join(
                                       f"$\\dfrac{{{p}}}{{100}}\\cdot"
                                       f"\\dfrac{{{d}}}{{100}}$"
                                       for p, d in shares) +
                                   f"; the machine asked about contributes "
                                   f"$\\dfrac{{{num}}}{{10000}}$.")},
                    {"stepNumber": 2, "title": "Normalise",
                     "bodyLatex": (f"Common denominators cancel, leaving "
                                   f"$P = \\dfrac{{{num}}}{{{den}}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: share*rate posterior = {num}/{den} = {val}."),
            },
        }


class M11TotalProbabilityCaptain(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 captaincy total probability; workbook SF10)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_total_probability_two"
    difficulty = "medium"; tags = ["probability", "total-probability"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3, 4, 5])); n = sp.Integer(rng.choice([5, 6, 8, 10]))
        c = sp.Integer(rng.choice([1, 2, 3, 4])); d = sp.Integer(rng.choice([4, 5, 6, 8]))
        f = sp.Integer(rng.choice([1, 2, 3])); g = sp.Integer(rng.choice([4, 5, 8, 10, 12]))
        while sp.Rational(f, g) == sp.Rational(c, d):
            # identical branch conditionals collapse the total-probability
            # structure (answer would not depend on a, n) — redraw B's rates
            f = sp.Integer(rng.choice([1, 2, 3])); g = sp.Integer(rng.choice([4, 5, 8, 10, 12]))
        if a >= n or c > d or f >= g:
            raise AssertionError("total-prob: improper fractions")
        h1, e1, e2 = sp.Rational(a, n), sp.Rational(c, d), sp.Rational(f, g)
        val = sp.simplify(h1 * e1 + (1 - h1) * e2)
        if not (0 < val < 1):
            raise AssertionError("total-prob: degenerate probability")
        values = [val, sp.simplify(h1 * e1), sp.simplify((e1 + e2) / 2),
                  sp.simplify(1 - val)]                 # complement slip
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = _fallback4(val)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"The probability that candidate A is chosen as captain is "
                     f"$P(H_1) = \\dfrac{{a}}{{n}}$ with $a={a}$, $n={n}$. If A "
                     f"is captain the team wins with probability "
                     f"$P(E \\mid H_1) = \\dfrac{{c}}{{d}}$ with $c={c}$, "
                     f"$d={d}$; if B is captain (the only alternative) the team "
                     f"wins with probability $P(E \\mid H_2) = \\dfrac{{f}}{{g}}$ "
                     f"with $f={f}$, $g={g}$. The probability that the team wins is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Total probability over the two captains: "
                                   "P(E) = P(H1)P(E|H1) + P(H2)P(E|H2)."),
                "steps": [
                    {"stepNumber": 1, "title": "Branch contributions",
                     "bodyLatex": (f"$P(H_1)P(E\\mid H_1) = "
                                   f"\\dfrac{{{a}}}{{{n}}}\\cdot"
                                   f"\\dfrac{{{c}}}{{{d}}} = "
                                   f"{latex_expr(h1 * e1)}$; "
                                   f"$P(H_2)P(E\\mid H_2) = "
                                   f"\\dfrac{{{n - a}}}{{{n}}}\\cdot"
                                   f"\\dfrac{{{f}}}{{{g}}} = "
                                   f"{latex_expr((1 - h1) * e2)}$.")},
                    {"stepNumber": 2, "title": "Add the branches",
                     "bodyLatex": (f"$P(E) = {latex_expr(h1 * e1)} + "
                                   f"{latex_expr((1 - h1) * e2)} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: h1*e1 + (1-h1)*e2 = {val}."),
            },
        }


class M11TransferDraw(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026-0005 / 2025-0030 inter-bag transfer total probability)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_transfer_draw"
    difficulty = "medium"; tags = ["probability", "total-probability", "urn"]

    def make(self, rng: SeededRNG):
        w1 = sp.Integer(rng.randint(1, 5)); b1 = sp.Integer(rng.randint(1, 5))
        w2 = sp.Integer(rng.randint(1, 5)); b2 = sp.Integer(rng.randint(1, 5))
        n1, n2 = w1 + b1, w2 + b2
        val = sp.simplify(sp.Rational(w1, n1) * sp.Rational(w2 + 1, n2 + 1)
                          + sp.Rational(b1, n1) * sp.Rational(w2, n2 + 1))
        if not (0 < val < 1):
            raise AssertionError("transfer: degenerate probability")
        values = [val, sp.Rational(w2, n2), sp.Rational(w2 + 1, n2 + 1),
                  sp.simplify(sp.Rational(w1, n1) * sp.Rational(w2, n2 + 1)
                              + sp.Rational(b1, n1) * sp.Rational(w2 + 1, n2 + 1))]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = [val, val + sp.Rational(1, 40), val - sp.Rational(1, 40),
                      val + sp.Rational(1, 20)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"Bag P contains $w_1$ white and $b_1$ black balls; bag Q "
                     f"contains $w_2$ white and $b_2$ black balls, with "
                     f"$w_1={w1}$, $b_1={b1}$, $w_2={w2}$, $b_2={b2}$. One ball "
                     f"is drawn at random from bag P and transferred into bag Q. "
                     f"Then one ball is drawn at random from bag Q. The "
                     f"probability that this second ball is white is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Total probability over the colour of the "
                                   "transferred ball: each branch updates bag Q "
                                   "before the final draw."),
                "steps": [
                    {"stepNumber": 1, "title": "Branch on the transfer",
                     "bodyLatex": (f"White transferred (prob $\\dfrac{{{w1}}}{{{n1}}}$): "
                                   f"Q holds $({w2 + 1}, {b2})$, so "
                                   f"$P(\\text{{white}} \\mid \\cdot) = "
                                   f"\\dfrac{{{w2 + 1}}}{{{n2 + 1}}}$; black "
                                   f"transferred (prob $\\dfrac{{{b1}}}{{{n1}}}$): "
                                   f"$P = \\dfrac{{{w2}}}{{{n2 + 1}}}$.")},
                    {"stepNumber": 2, "title": "Weight the branches",
                     "bodyLatex": (f"$P = \\dfrac{{{w1}}}{{{n1}}}\\cdot"
                                   f"\\dfrac{{{w2 + 1}}}{{{n2 + 1}}} + "
                                   f"\\dfrac{{{b1}}}{{{n1}}}\\cdot"
                                   f"\\dfrac{{{w2}}}{{{n2 + 1}}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: transfer total probability = {val}."),
            },
        }


class M11UnknownConfigDraw(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2025 Q15 official: latent ball colours, total probability)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_unknown_config_draw"
    difficulty = "hard"; tags = ["probability", "total-probability", "latent-state"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([1, 2, 3, 4]))
        ask_white = rng.choice([True, False])
        # average over the 2^n equally likely colour configurations
        val = sp.simplify(sum(sp.binomial(int(n), w) * sp.Rational(1, 2 ** int(n))
                              * sp.Rational((w + 1) if ask_white else (int(n) - w),
                                            int(n) + 1)
                              for w in range(int(n) + 1)))
        if not (0 < val < 1):
            raise AssertionError("unknown-config: degenerate probability")
        other = sp.simplify(1 - val)
        values = [val, other, sp.Rational(1, 2), sp.Rational(int(n) + 2, 2 * (int(n) + 1))]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = [val, val + sp.Rational(1, 20), val - sp.Rational(1, 20),
                      val + sp.Rational(1, 10)]
        options, correct = build_options(rng, values, [0])
        colour = "white" if ask_white else "black"
        return {
            "stem": (f"A box contains $n$ balls, each independently equally likely "
                     f"to be white or black, with $n={n}$. One extra white ball is "
                     f"placed in the box. A ball is then drawn at random from the "
                     f"box. The probability it is {colour} is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Total probability over the 2^n equally likely "
                                   "colour configurations of the original balls, "
                                   "then a direct draw from the enlarged box."),
                "steps": [
                    {"stepNumber": 1, "title": "Average over configurations",
                     "bodyLatex": (f"If $w$ of the $n$ original balls are white "
                                   f"(probability $\\binom{{{n}}}{{w}}/2^{{{n}}}$), "
                                   f"the box holds $w+1$ white among $n+1$ balls.")},
                    {"stepNumber": 2, "title": "Sum the branches",
                     "bodyLatex": (f"Weighting each $w$ by its configuration "
                                   f"probability gives $P = {latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: sum over configurations = {val}."),
            },
        }


class M11MissingCardBayes(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2021-0115 / 2026-0039 lost-card Bayes)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_missing_card_bayes"
    difficulty = "hard"; tags = ["probability", "bayes", "cards"]

    def make(self, rng: SeededRNG):
        M = sp.Integer(rng.choice([4, 12, 13, 26]))
        k = sp.Integer(rng.choice([1, 2, 3]))
        if int(k) > int(M) - 1:
            raise AssertionError("missing-card: k exceeds class size minus one")
        like_lost = int(M) * int(sp.binomial(int(M) - 1, int(k)))
        like_not = int(52 - M) * int(sp.binomial(int(M), int(k)))
        val = sp.Rational(like_lost, like_lost + like_not)
        if not (0 < val < 1):
            raise AssertionError("missing-card: degenerate posterior")
        values = [val, sp.Rational(like_not, like_lost + like_not),
                  sp.Rational(int(M), 52), sp.Rational(int(M) - 1, 51)]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = [val, val + sp.Rational(1, 200), val - sp.Rational(1, 200),
                      val + sp.Rational(1, 100)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"From a pack of $52$ cards one card is lost. $k$ cards are "
                     f"then drawn at random from the remaining $51$ and all of them "
                     f"are found to belong to a special class of $M$ cards, with "
                     f"$M={M}$, $k={k}$. The probability that the lost card also "
                     f"belongs to this class is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Bayes with prior M/52: the likelihood of drawing "
                                   "k class cards is C(M-1,k) if the lost card is in "
                                   "the class and C(M,k) otherwise (common C(51,k) "
                                   "denominators cancel)."),
                "steps": [
                    {"stepNumber": 1, "title": "Likelihoods",
                     "bodyLatex": (f"Lost in class: $\\binom{{{M - 1}}}{{{k}}}$ "
                                   f"class cards remain; lost outside: "
                                   f"$\\binom{{{M}}}{{{k}}}$ remain.")},
                    {"stepNumber": 2, "title": "Weight by the prior",
                     "bodyLatex": (f"$P = \\dfrac{{{M}\\cdot\\binom{{{M - 1}}}{{{k}}}}}"
                                   f"{{{M}\\cdot\\binom{{{M - 1}}}{{{k}}} + "
                                   f"{52 - M}\\cdot\\binom{{{M}}}{{{k}}}}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: posterior = {like_lost}/"
                                      f"{like_lost + like_not} = {val}."),
            },
        }


class M11BinomialExact(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET legacy 2017 Q16; workbook MCQ06 binomial exact count)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_binomial_exact"
    difficulty = "medium"; tags = ["probability", "binomial"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3])); b = sp.Integer(rng.choice([4, 5, 6, 8, 10]))
        n = sp.Integer(rng.choice([3, 4, 5, 6, 7, 8]))
        r = sp.Integer(rng.randint(1, int(n) - 1))
        if a >= b:
            raise AssertionError("binom-exact: improper fraction")
        p = sp.Rational(a, b)
        val = sp.simplify(sp.binomial(int(n), int(r)) * p ** int(r) * (1 - p) ** (int(n) - int(r)))
        if not (0 < val < 1):
            raise AssertionError("binom-exact: degenerate probability")
        values = [val,
                  sp.simplify(p ** int(r) * (1 - p) ** (int(n) - int(r))),
                  sp.simplify(p ** int(r)),
                  sp.simplify((1 - p) ** (int(n) - int(r)))]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = [val, val + sp.Rational(1, 100), val - sp.Rational(1, 100),
                      val + sp.Rational(1, 50)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"A trial succeeds with probability $p = \\dfrac{{a}}{{b}}$ "
                     f"with $a={a}$, $b={b}$. It is repeated independently "
                     f"$n={n}$ times. The probability of exactly $r={r}$ successes is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Binomial PMF: P(X = r) = C(n, r) p^r (1-p)^(n-r)."),
                "steps": [
                    {"stepNumber": 1, "title": "Binomial coefficient",
                     "bodyLatex": (f"$\\binom{{{n}}}{{{r}}} = "
                                   f"{int(sp.binomial(int(n), int(r)))}$ ways to "
                                   f"choose the successful trials.")},
                    {"stepNumber": 2, "title": "Weight each arrangement",
                     "bodyLatex": (f"Each has probability "
                                   f"$\\left(\\dfrac{{{a}}}{{{b}}}\\right)^{{{r}}}"
                                   f"\\left(\\dfrac{{{b - a}}}{{{b}}}\\right)^"
                                   f"{{{int(n) - int(r)}}}$, so "
                                   f"$P = {latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: C({n},{r}) p^r q^(n-r) = {val}."),
            },
        }


class M11BinomialAtLeast(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 defective-bulbs at-least-k family)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_binomial_atleast"
    difficulty = "medium"; tags = ["probability", "binomial", "tail"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3])); b = sp.Integer(rng.choice([4, 5, 6, 10]))
        n = sp.Integer(rng.choice([5, 6, 7, 8]))
        k = sp.Integer(rng.randint(2, int(n) - 1))     # n >= 5 keeps k >= 2
        if a >= b:
            raise AssertionError("binom-atleast: improper fraction")
        p = sp.Rational(a, b)
        val = sp.simplify(sum(sp.binomial(int(n), i) * p ** i * (1 - p) ** (int(n) - i)
                              for i in range(int(k), int(n) + 1)))
        if not (0 < val < 1):
            raise AssertionError("binom-atleast: degenerate probability")
        values = [val, sp.simplify(p ** int(k)),
                  sp.simplify(1 - (1 - p) ** int(n)),
                  p]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = [val, val + sp.Rational(1, 200), val - sp.Rational(1, 200),
                      val + sp.Rational(1, 100)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"A component fails with probability $p = \\dfrac{{a}}{{b}}$ "
                     f"with $a={a}$, $b={b}$. $n={n}$ components are tested "
                     f"independently. The probability that at least $k={k}$ of "
                     f"them fail is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Binomial tail: sum the PMF over "
                                   "i = k, k+1, ..., n."),
                "steps": [
                    {"stepNumber": 1, "title": "Write the tail sum",
                     "bodyLatex": (f"$P(X \\ge {k}) = "
                                   f"\\sum_{{i={k}}}^{{{n}}} \\binom{{{n}}}{{i}}"
                                   f"\\left(\\dfrac{{{a}}}{{{b}}}\\right)^{{i}}"
                                   f"\\left(\\dfrac{{{b - a}}}{{{b}}}\\right)^"
                                   f"{{n - i}}$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": (f"Adding the terms for $i = {k}, \\ldots, {n}$ "
                                   f"gives $P = {latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: binomial tail k={k}, n={n} = {val}."),
            },
        }


class M11BinomialMeanFromVariance(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET legacy 2017 B.Sc Q79: SD = 3, p = 1/2, mean = 18)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_binomial_mean_from_variance"
    difficulty = "medium"; tags = ["probability", "binomial", "moments"]

    def make(self, rng: SeededRNG):
        pool = ([(1, 2, n) for n in (4, 8, 12, 16, 20, 24, 36)]
                + [(1, 4, 16), (1, 4, 32), (1, 4, 48), (3, 4, 16), (3, 4, 48),
                   (1, 5, 25), (1, 5, 50), (2, 5, 25), (4, 5, 25)])
        a, b, n = rng.choice(pool)
        p = sp.Rational(a, b)
        var = sp.simplify(n * p * (1 - p))
        if var != int(var):
            raise AssertionError("binom-mean: non-integer variance in pool")
        v = int(var)
        val = sp.simplify(sp.Rational(v, 1) / (1 - p))     # mu = sigma^2 / (1-p)
        if val <= 0:
            raise AssertionError("binom-mean: non-positive mean")
        values = [val, sp.Integer(v), val + 1, val - 1]
        values = [sp.simplify(v2) for v2 in values]
        if len(set(values)) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"A binomial distribution has success probability "
                     f"$p = \\dfrac{{a}}{{b}}$ with $a={a}$, $b={b}$ and variance "
                     f"$\\sigma^{{2}} = v$ with $v={v}$. Its mean $\\mu$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("For a binomial law, sigma^2 = n p (1-p) and "
                                   "mu = n p, so mu = sigma^2 / (1 - p)."),
                "steps": [
                    {"stepNumber": 1, "title": "Relate the moments",
                     "bodyLatex": (f"$\\mu = np$ and $\\sigma^2 = np(1-p)$, hence "
                                   f"$\\mu = \\dfrac{{\\sigma^2}}{{1-p}}$.")},
                    {"stepNumber": 2, "title": "Substitute",
                     "bodyLatex": (f"$\\mu = \\dfrac{{{v}}}{{1 - "
                                   f"\\dfrac{{{a}}}{{{b}}}}} = {latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: mu = v/(1-p) = {val}."),
            },
        }


class M11QualifyAtleastTwo(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2026 Q29 official: mandatory subject plus at least two of three)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_qualify_atleast_two"
    difficulty = "hard"; tags = ["probability", "independence", "compound"]

    def make(self, rng: SeededRNG):
        pool = [(4, 5), (3, 4), (5, 6), (2, 3), (3, 5), (4, 7), (5, 8), (7, 10)]
        ps = [sp.Rational(*rng.choice(pool)) for _ in range(4)]
        p1, p2, p3, p4 = ps
        two = sp.simplify(p2 * p3 + p2 * p4 + p3 * p4 - 2 * p2 * p3 * p4)
        val = sp.simplify(p1 * two)
        if not (0 < val < 1):
            raise AssertionError("qualify: degenerate probability")
        values = [val, sp.simplify(p1 * p2 * p3 * p4),
                  two,   # forgot the mandatory subject 1 pass
                  sp.simplify(p1 * (p2 + p3 + p4 - p2 * p3 - p2 * p4 - p3 * p4))]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = [val, val + sp.Rational(1, 100), val - sp.Rational(1, 100),
                      val + sp.Rational(1, 50)]
        options, correct = build_options(rng, values, [0])
        labels = ["a_1", "b_1", "a_2", "b_2", "a_3", "b_3", "a_4", "b_4"]
        nums = [ps[0].p, ps[0].q, ps[1].p, ps[1].q, ps[2].p, ps[2].q, ps[3].p, ps[3].q]
        printed = ", ".join(f"${lb}={nm}$" for lb, nm in zip(labels, nums))
        return {
            "stem": (f"A student takes four subjects with probabilities of passing "
                     f"$p_1 = \\dfrac{{a_1}}{{b_1}}$, $p_2 = \\dfrac{{a_2}}{{b_2}}$, "
                     f"$p_3 = \\dfrac{{a_3}}{{b_3}}$, $p_4 = \\dfrac{{a_4}}{{b_4}}$ "
                     f"with {printed}. To qualify he must pass subject 1 and at "
                     f"least two of the remaining three subjects. The probability "
                     f"that he qualifies is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Independence: P(qualify) = p1 times the "
                                   "probability of at least two successes among "
                                   "p2, p3, p4 (three doubles plus the triple)."),
                "steps": [
                    {"stepNumber": 1, "title": "At least two of three",
                     "bodyLatex": (f"$P(\\ge 2 \\text{{ of }} p_2,p_3,p_4) = "
                                   f"p_2p_3 + p_2p_4 + p_3p_4 - 2p_2p_3p_4 = "
                                   f"{latex_expr(two)}$.")},
                    {"stepNumber": 2, "title": "Multiply by the mandatory pass",
                     "bodyLatex": (f"$P(\\text{{qualify}}) = "
                                   f"{latex_expr(p1)}\\cdot{latex_expr(two)} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: p1*(sums - 2 triple) = {val}."),
            },
        }


class M11AlternatingWinK(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE 2020 Q4 four-player alternating win; k >= 3 equal chances)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_alternating_win_k"
    difficulty = "hard"; tags = ["probability", "geometric-series", "games"]

    def make(self, rng: SeededRNG):
        k = sp.Integer(rng.choice([3, 4, 5]))
        a = sp.Integer(rng.choice([1, 2, 3])); b = sp.Integer(rng.choice([4, 5, 6, 8, 10]))
        if a >= b:
            raise AssertionError("alt-win-k: improper fraction")
        p = sp.Rational(a, b)
        val = sp.simplify(p / (1 - (1 - p) ** int(k)))
        if not (0 < val < 1):
            raise AssertionError("alt-win-k: degenerate probability")
        qk = sp.simplify((1 - p) ** int(k))
        values = [val, p, sp.simplify(1 - qk), sp.simplify(1 - p)]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = [val, val + sp.Rational(1, 40), val - sp.Rational(1, 40),
                      val + sp.Rational(1, 20)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"$k$ players take turns in a fixed order, starting with "
                     f"player 1; on each turn a player wins the game "
                     f"independently with probability $p = \\dfrac{{a}}{{b}}$. "
                     f"The game ends at the first win. With $k={k}$, $a={a}$, "
                     f"$b={b}$, the probability that player 1 wins is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Player 1 wins on turn 1, k+1, 2k+1, ...; the "
                                   "win probabilities form a geometric series with "
                                   "ratio (1-p)^k."),
                "steps": [
                    {"stepNumber": 1, "title": "Series of opportunities",
                     "bodyLatex": (f"$P = p + p(1-p)^{k} + p(1-p)^{{2k}} + \\ldots$ "
                                   f"with common ratio $(1-p)^{k} = "
                                   f"{latex_expr(qk)}$.")},
                    {"stepNumber": 2, "title": "Sum the series",
                     "bodyLatex": (f"$P = \\dfrac{{p}}{{1 - (1-p)^{k}}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: p/(1-(1-p)^k) = {val}."),
            },
        }


class M11AlternatingWinTwo(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025-0025 / 2020-0146 two-player alternating dice win)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_alternating_win_two"
    difficulty = "hard"; tags = ["probability", "geometric-series", "games"]

    def make(self, rng: SeededRNG):
        sA = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]))
        sB = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]))
        if (int(sA), int(sB)) in ((5, 8), (8, 5)):
            raise AssertionError("alt-win-two: reserved official combination")
        p = sp.Rational(6 - abs(int(sA) - 7), 36)
        q = sp.Rational(6 - abs(int(sB) - 7), 36)
        val = sp.simplify(p / (1 - (1 - p) * (1 - q)))
        if not (0 < val < 1):
            raise AssertionError("alt-win-two: degenerate probability")
        bwin = sp.simplify(1 - val)
        values = [val, bwin, p, sp.Rational(1, 2)]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = [val, val + sp.Rational(1, 72), val - sp.Rational(1, 72),
                      val + sp.Rational(1, 36)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"Players A and B alternately throw a pair of fair dice, A "
                     f"throwing first. A wins as soon as the total on his throw "
                     f"equals $s_A$; B wins as soon as his total equals $s_B$. "
                     f"With $s_A={sA}$ and $s_B={sB}$, the probability that A "
                     f"wins is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("A wins on his first throw, or after both miss "
                                   "one round: P = p / (1 - (1-p)(1-q))."),
                "steps": [
                    {"stepNumber": 1, "title": "Per-throw chances",
                     "bodyLatex": (f"$p = \\dfrac{{{6 - abs(int(sA) - 7)}}}{{36}}$ "
                                   f"for A's total ${sA}$, "
                                   f"$q = \\dfrac{{{6 - abs(int(sB) - 7)}}}{{36}}$ "
                                   f"for B's total ${sB}$.")},
                    {"stepNumber": 2, "title": "Geometric rounds",
                     "bodyLatex": (f"$P(A) = p + p(1-p)(1-q) + [p(1-p)(1-q)]^2 + "
                                   f"\\ldots = \\dfrac{{p}}{{1 - (1-p)(1-q)}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: p/(1-(1-p)(1-q)) = {val}."),
            },
        }


class M11GeometricEvenSuccess(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2024-0045 die-until-2 even-throw probability)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_geometric_even_success"
    difficulty = "medium"; tags = ["probability", "geometric-series"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3])); b = sp.Integer(rng.choice([4, 5, 6, 8, 10]))
        if a >= b:
            raise AssertionError("geom-even: improper fraction")
        p = sp.Rational(a, b)
        qq = 1 - p
        val = sp.simplify(qq / (1 + qq))
        if not (0 < val < 1):
            raise AssertionError("geom-even: degenerate probability")
        values = [val, qq, p, sp.Rational(1, 2)]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = [val, val + sp.Rational(1, 40), val - sp.Rational(1, 40),
                      val + sp.Rational(1, 20)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"Repeated independent trials each succeed with probability "
                     f"$p = \\dfrac{{a}}{{b}}$ with $a={a}$, $b={b}$, and stop at "
                     f"the first success. The probability that the first success "
                     f"occurs on an even-numbered trial is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("The first success on trial 2j needs 2j-1 "
                                   "consecutive failures (j-1 failed pairs plus "
                                   "a final failure) then a success: sum the "
                                   "geometric series in q^2."),
                "steps": [
                    {"stepNumber": 1, "title": "Series",
                     "bodyLatex": (f"$P = qp + q^{3}p + q^{5}p + \\ldots = "
                                   f"\\dfrac{{qp}}{{1 - q^{2}}}$ where "
                                   f"$q = {latex_expr(qq)}$.")},
                    {"stepNumber": 2, "title": "Simplify",
                     "bodyLatex": (f"$1 - q^{2} = (1-q)(1+q) = p(1+q)$, so "
                                   f"$P = \\dfrac{{q}}{{1 + q}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: q/(1+q) = {val}."),
            },
        }


class M11GeometricMemoryless(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2021-0129 / 2024-0058 conditional geometric tail)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_geometric_memoryless"
    difficulty = "medium"; tags = ["probability", "conditional", "geometric"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3])); b = sp.Integer(rng.choice([4, 5, 6, 8, 10]))
        if a >= b:
            raise AssertionError("geom-mem: improper fraction")
        m = sp.Integer(rng.choice([1, 2, 3]))
        r = sp.Integer(int(m) + rng.choice([2, 3, 4]))
        p = sp.Rational(a, b)
        qq = 1 - p
        val = sp.simplify(qq ** (int(r) - int(m) - 1))
        if not (0 < val < 1):
            raise AssertionError("geom-mem: degenerate probability")
        values = [val, sp.simplify(qq ** (int(r) - 1)), sp.simplify(qq ** int(m)),
                  sp.simplify(p)]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = _fallback4(val)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"Repeated independent trials each succeed with probability "
                     f"$p = \\dfrac{{a}}{{b}}$ with $a={a}$, $b={b}$; let $X$ be "
                     f"the number of trials up to and including the first success. "
                     f"Given $X > m$ with $m={m}$, the probability that "
                     f"$X \\ge r$ with $r={r}$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Geometric memorylessness: given X > m, the "
                                   "residual waiting time is still geometric, so "
                                   "P(X >= r | X > m) = q^(r-m-1)."),
                "steps": [
                    {"stepNumber": 1, "title": "Condition away the first m trials",
                     "bodyLatex": (f"Past $m$ failures, the process restarts; we "
                                   f"need $r - m$ further trials to pass, i.e. at "
                                   f"least $r - m - 1 = {int(r) - int(m) - 1}$ "
                                   f"more failures.")},
                    {"stepNumber": 2, "title": "Survival probability",
                     "bodyLatex": (f"$P = q^{{{int(r) - int(m) - 1}}} = "
                                   f"({latex_expr(qq)})^{{{int(r) - int(m) - 1}}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: q^(r-m-1) = {val}."),
            },
        }


class M11Year53Weekdays(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2026 Q33 official; WBJEE 2017 Q48 / 2025 Q62 calendar family)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_year_53_weekdays"
    difficulty = "medium"; tags = ["probability", "calendar", "classical"]

    def make(self, rng: SeededRNG):
        y1 = sp.Integer(rng.choice([1990, 1995, 2000, 2005, 2010, 2015]))
        y2 = sp.Integer(rng.choice([2005, 2010, 2015, 2020, 2024]))
        if int(y2) < int(y1):
            raise AssertionError("year-53: reversed range")
        nl = L = 0
        for y in range(int(y1), int(y2) + 1):
            if y % 4 == 0 and (y % 100 != 0 or y % 400 == 0):
                L += 1
            else:
                nl += 1
        n = nl + L
        # standard model: Jan 1 equally likely to fall on any weekday; a non-leap
        # year has 53 of one weekday w.p. 1/7, a leap year w.p. 2/7.
        val = sp.Rational(nl + 2 * L, 7 * n)
        if not (0 < val < 1):
            raise AssertionError("year-53: degenerate probability")
        weekday = rng.choice(["Mondays", "Tuesdays", "Wednesdays", "Thursdays",
                              "Fridays", "Saturdays", "Sundays"])
        values = [val, sp.Rational(1, 7), sp.Rational(2, 7),
                  sp.Rational(nl + L, 7 * n)]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = [val, val + sp.Rational(1, 70), val - sp.Rational(1, 70),
                      val + sp.Rational(1, 35)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"A year is chosen at random from the years $y_1$ to $y_2$ "
                     f"inclusive, with $y_1={y1}$ and $y_2={y2}$. Assuming "
                     f"January 1 of the chosen year is equally likely to fall "
                     f"on any weekday, the probability that the chosen year "
                     f"contains 53 {weekday} is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("A year has 53 of a weekday only through its "
                                   "extra day(s): probability 1/7 for a non-leap "
                                   "year, 2/7 for a leap year; average over the "
                                   "range."),
                "steps": [
                    {"stepNumber": 1, "title": "Split the range",
                     "bodyLatex": (f"Among the ${n}$ years from ${y1}$ to ${y2}$, "
                                   f"${nl}$ are non-leap and ${L}$ are leap.")},
                    {"stepNumber": 2, "title": "Average the two rates",
                     "bodyLatex": (f"$P = \\dfrac{{{nl}\\cdot 1 + {L}\\cdot 2}}"
                                   f"{{7 \\cdot {n}}} = {latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: (nl+2L)/(7n) = ({nl}+{2 * L})/"
                                      f"{7 * n} = {val}."),
            },
        }


class M11DetBinaryInvertible(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2025 Q13 official; WBJEE 2022 Q7; JEE 2025-0024)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_det_binary_invertible"
    difficulty = "medium"; tags = ["probability", "classical", "matrices"]

    def make(self, rng: SeededRNG):
        d = sp.Integer(rng.choice([2, 3]))
        if int(d) == 2:
            s = sp.Integer(rng.choice([2, 3, 4, 5]))
        else:
            s = sp.Integer(rng.choice([2, 3]))          # 3x3 loop stays cheap
        count = 0
        if int(d) == 2:
            for aa in range(int(s)):
                for bb in range(int(s)):
                    for cc in range(int(s)):
                        for dd in range(int(s)):
                            if aa * dd - bb * cc != 0:
                                count += 1
        else:
            for t in itertools.product(range(int(s)), repeat=9):
                a0, a1, a2, a3, a4, a5, a6, a7, a8 = t
                det = (a0 * (a4 * a8 - a5 * a7)
                       - a1 * (a3 * a8 - a5 * a6)
                       + a2 * (a3 * a7 - a4 * a6))
                if det != 0:
                    count += 1
        total = int(s) ** (int(d) * int(d))     # s^(d*d) matrices in total
        if count in (0, total):
            raise AssertionError("det-binary: degenerate count")
        val = sp.Rational(count, total)
        values = [val, sp.Rational(total - count, total),
                  sp.Rational(int(s) * int(s) - 1, int(s) * int(s)), sp.Rational(1, 2)]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = [val, val + sp.Rational(1, total), val - sp.Rational(1, total),
                      val + sp.Rational(2, total)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"The entries of a $d \\times d$ matrix $A$ are chosen "
                     f"independently and uniformly at random from "
                     f"$\\{{0, 1, \\ldots, s-1\\}}$ with $d={d}$, $s={s}$. The "
                     f"probability that the determinant of $A$ is non-zero is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (f"Enumerate all s^{int(d) * int(d)} equally "
                                   f"likely {int(d)} x {int(d)} entry matrices "
                                   f"and count those with non-zero determinant "
                                   f"(ad - bc != 0 when d = 2)."),
                "steps": [
                    {"stepNumber": 1, "title": "Count invertible matrices",
                     "bodyLatex": (f"Scanning the ${total}$ matrices of size "
                                   f"${d} \\times {d}$ over "
                                   f"$\\{{0, \\ldots, {int(s) - 1}\\}}$, "
                                   f"${count}$ have non-zero determinant.")},
                    {"stepNumber": 2, "title": "Divide",
                     "bodyLatex": (f"$P = \\dfrac{{{count}}}{{{total}}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: det != 0 count = {count}/{total} = {val}."),
            },
        }


class M11SetNeitherCount(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE 2018 SOLVED-227 neither-sport; JEE 2019-0169 NCC/NSS family)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_set_neither_count"
    difficulty = "easy"; tags = ["probability", "sets", "classical"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([30, 40, 50, 60]))
        c = sp.Integer(rng.choice([10, 12, 15, 18, 20]))
        f = sp.Integer(rng.choice([8, 10, 12, 15]))
        b = sp.Integer(rng.choice([2, 3, 4, 5]))
        if int(b) > min(int(c), int(f)):
            raise AssertionError("set-neither: both exceeds a group")
        neither = int(n) - int(c) - int(f) + int(b)
        if neither < 1:
            raise AssertionError("set-neither: nobody left outside")
        val = sp.Rational(neither, int(n))
        if not (0 < val < 1):
            raise AssertionError("set-neither: degenerate probability")
        values = [val, sp.Rational(int(c) + int(f) - int(b), int(n)),
                  sp.Rational(int(n) - int(c) - int(f) + 2 * int(b), int(n)),
                  sp.Rational(1, 2)]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = [val, val + sp.Rational(1, int(n)), val - sp.Rational(1, int(n)),
                      val + sp.Rational(2, int(n))]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"In a class of $n$ students with $n={n}$, $c$ play cricket "
                     f"with $c={c}$, $f$ play football with $f={f}$, and $b$ play "
                     f"both with $b={b}$. A student is chosen at random. The "
                     f"probability that the student plays neither sport is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Inclusion-exclusion: |C u F| = c + f - b, so "
                                   "n - (c + f - b) students play neither."),
                "steps": [
                    {"stepNumber": 1, "title": "Union of the two groups",
                     "bodyLatex": (f"$|C \\cup F| = {c} + {f} - {b} = "
                                   f"{int(c) + int(f) - int(b)}$.")},
                    {"stepNumber": 2, "title": "Outside the union",
                     "bodyLatex": (f"Neither = ${n} - "
                                   f"{int(c) + int(f) - int(b)} = {neither}$, so "
                                   f"$P = \\dfrac{{{neither}}}{{{n}}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: neither = {neither}; P = {val}."),
            },
        }


class M11InjectiveMappings(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE 2026 Q31: injective mappings among all functions)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_injective_mappings"
    difficulty = "medium"; tags = ["probability", "counting", "functions"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([2, 3, 4]))
        m = sp.Integer(rng.choice([4, 5, 6, 7]))
        if int(n) >= int(m):
            raise AssertionError("injective: need n < m")
        injections = int(sp.factorial(int(m)) / sp.factorial(int(m) - int(n)))
        total = int(m) ** int(n)
        val = sp.Rational(injections, total)
        if not (0 < val < 1):
            raise AssertionError("injective: degenerate probability")
        values = [val, sp.Rational(int(sp.binomial(int(m), int(n))), total),
                  sp.Rational(int(sp.factorial(int(n))), total),
                  sp.Rational(1, int(m))]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = _fallback4(val)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"A function $f$ is chosen uniformly at random from all "
                     f"functions from a set of $n$ elements to a set of $m$ "
                     f"elements, with $n={n}$, $m={m}$. The probability that $f$ "
                     f"is injective is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Injective functions: choose ordered distinct "
                                   "images m(m-1)...(m-n+1) out of all m^n "
                                   "functions."),
                "steps": [
                    {"stepNumber": 1, "title": "Count injections",
                     "bodyLatex": (f"$m(m-1)\\ldots(m-n+1) = P({m}, {n}) = "
                                   f"{injections}$.")},
                    {"stepNumber": 2, "title": "Divide by all functions",
                     "bodyLatex": (f"Total functions $= {m}^{{{n}}} = {total}$, so "
                                   f"$P = \\dfrac{{{injections}}}{{{total}}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: P({m},{n})/{m}^{n} = {val}."),
            },
        }


class M11MatchingFixedPoint(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE 2023-0079: random permutation with no fixed point; WBJEE 2019 Q45 asks the counting form only)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_matching_fixed_point"
    difficulty = "hard"; tags = ["probability", "permutations", "derangements"]

    @staticmethod
    def _derang(k: int) -> int:
        return sum((-1) ** j * int(sp.binomial(k, j)) * int(sp.factorial(k - j))
                   for j in range(k + 1))

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([4, 5, 6, 7, 8, 9, 10]))
        der = self._derang(int(n))
        val = sp.Rational(der, int(sp.factorial(int(n))))
        exactly_one = sp.Rational(int(n) * self._derang(int(n) - 1),
                                  int(sp.factorial(int(n))))
        if not (0 < val < 1):
            raise AssertionError("fixed-point: degenerate probability")
        values = [val, exactly_one, sp.Rational(1, int(sp.factorial(int(n)))),
                  sp.Rational(1, int(n))]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = _fallback4(val)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"A permutation is chosen uniformly at random from all "
                     f"permutations of $n$ distinct objects, with $n={n}$. The "
                     f"probability that no object appears in its original "
                     f"position is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Derangement: inclusion-exclusion over the n! "
                                   "permutations gives !n fixed-point-free "
                                   "permutations."),
                "steps": [
                    {"stepNumber": 1, "title": "Inclusion-exclusion count",
                     "bodyLatex": (f"$!n = \\sum_{{j=0}}^{{{n}}} (-1)^{{j}}"
                                   f"\\binom{{{n}}}{{j}}({n}-j)! = {der}$.")},
                    {"stepNumber": 2, "title": "Ratio",
                     "bodyLatex": (f"$P = \\dfrac{{{der}}}{{{int(sp.factorial(int(n)))}}} "
                                   f"= {latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: !{n} = {der}; P = {val}."),
            },
        }


class M11MinmaxSubset(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE 2025 Q71: smallest element of a random non-empty subset)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_minmax_subset"
    difficulty = "medium"; tags = ["probability", "subsets", "classical"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([6, 7, 8]))
        r = sp.Integer(rng.randint(1, int(n)))
        fav = 2 ** (int(n) - int(r))          # r in; 1..r-1 out; r+1..n free
        total = 2 ** int(n) - 1               # non-empty subsets
        val = sp.Rational(fav, total)
        if not (0 < val < 1):
            raise AssertionError("minmax: degenerate probability")
        values = [val, sp.Rational(1, 2 ** int(r)),
                  sp.Rational(1, int(n)),
                  sp.simplify(1 - sp.Rational(2 ** (int(n) - int(r)), total))]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = _fallback4(val)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"A non-empty subset is chosen uniformly at random from all "
                     f"non-empty subsets of $\\{{1, 2, \\ldots, n\\}}$ with "
                     f"$n={n}$. The probability that the smallest element of the "
                     f"subset equals $r$ with $r={r}$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Fix the minimum at r: r must be in, 1..r-1 "
                                   "must be out, the n-r larger elements are "
                                   "free."),
                "steps": [
                    {"stepNumber": 1, "title": "Favourable subsets",
                     "bodyLatex": (f"Choices: $1$ way for $1..{int(r) - 1}$, $r$ "
                                   f"in, $2^{{{int(n) - int(r)}}} = {fav}$ free "
                                   f"above $r$.")},
                    {"stepNumber": 2, "title": "Divide by non-empty total",
                     "bodyLatex": (f"$P = \\dfrac{{{fav}}}{{2^{{{n}}} - 1}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: 2^(n-r)/(2^n-1) = {fav}/{total} = {val}."),
            },
        }


class M11DisjointSubsets(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE 2026-0016: two random subsets with empty intersection)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_disjoint_subsets"
    difficulty = "easy"; tags = ["probability", "subsets", "independence"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7, 8]))
        val = sp.Rational(3, 4) ** int(n)
        if not (0 < val < 1):
            raise AssertionError("disjoint: degenerate probability")
        values = [val, sp.simplify(1 - val),
                  sp.Rational(1, 2) ** int(n),
                  sp.Rational(1, 4) ** int(n)]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = _fallback4(val)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"Two subsets $A$ and $B$ are chosen independently and "
                     f"uniformly at random from all subsets of a set with $n$ "
                     f"elements, with $n={n}$. The probability that "
                     f"$A \\cap B$ is empty is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Element-wise: each element avoids A n B with "
                                   "probability 1 - (1/2)(1/2) = 3/4, and the "
                                   "elements are independent."),
                "steps": [
                    {"stepNumber": 1, "title": "One element's fate",
                     "bodyLatex": (f"$P(e \\notin A \\cap B) = 1 - "
                                   f"\\dfrac{{1}}{{2}}\\cdot\\dfrac{{1}}{{2}} = "
                                   f"\\dfrac{{3}}{{4}}$.")},
                    {"stepNumber": 2, "title": "Raise to the n-th power",
                     "bodyLatex": (f"All ${n}$ elements independent: $P = "
                                   f"\\left(\\dfrac{{3}}{{4}}\\right)^{{{n}}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: (3/4)^{n} = {val}."),
            },
        }


class M11PandigitalDiv(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2022 Q29 official, divisor parameterised to k in 2..9 with full re-count)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_pandigital_div"
    difficulty = "hard"; tags = ["probability", "divisibility", "counting"]

    def make(self, rng: SeededRNG):
        k = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7, 8, 9]))
        count = 0
        for perm in itertools.permutations(range(1, 10), 4):
            num = perm[0] * 1000 + perm[1] * 100 + perm[2] * 10 + perm[3]
            if num % int(k) == 0:
                count += 1
        total = 9 * 8 * 7 * 6                   # ordered distinct-digit choices
        if count in (0, total):
            raise AssertionError("pandigital: degenerate count")
        val = sp.Rational(count, total)
        values = [val, sp.Rational(1, int(k)), sp.Rational(1, 10),
                  sp.simplify(1 - sp.Rational(1, int(k)))]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = _fallback4(val)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"A four-digit number is formed by choosing four distinct "
                     f"digits from $\\{{1, 2, \\ldots, 9\\}}$ at random; all "
                     f"$9 \\times 8 \\times 7 \\times 6$ ordered arrangements "
                     f"are equally likely. The probability that the number is "
                     f"divisible by $k$ with $k={k}$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Classical count: scan every ordered 4-tuple "
                                   "of distinct digits 1-9 and keep those whose "
                                   "value is divisible by k."),
                "steps": [
                    {"stepNumber": 1, "title": "Sample space",
                     "bodyLatex": (f"$9 \\cdot 8 \\cdot 7 \\cdot 6 = {total}$ "
                                   f"equally likely numbers.")},
                    {"stepNumber": 2, "title": "Count the multiples",
                     "bodyLatex": (f"Scanning all ${total}$ values, ${count}$ "
                                   f"are divisible by ${k}$.")},
                    {"stepNumber": 3, "title": "Ratio",
                     "bodyLatex": (f"$P = \\dfrac{{{count}}}{{{total}}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: multiples of {k} = {count}/{total} = {val}."),
            },
        }


class M11UnitDigitProduct(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE 2026 Q61: unit digit of a product of two random digits)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_unit_digit_product"
    difficulty = "easy"; tags = ["probability", "digits", "classical"]

    def make(self, rng: SeededRNG):
        r = sp.Integer(rng.choice([0, 1, 2, 3, 4, 5, 6, 7, 8, 9]))
        count = sum(1 for a in range(10) for b in range(10)
                    if (a * b) % 10 == int(r))
        if count == 0:
            raise AssertionError("unit-digit: empty count")
        val = sp.Rational(count, 100)
        if not (0 < val < 1):
            raise AssertionError("unit-digit: degenerate probability")
        values = [val, sp.Rational(1, 10), sp.Rational(1, 20),
                  sp.Rational(9, 10)]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = _fallback4(val)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"Two digits $a$ and $b$ are chosen independently and "
                     f"uniformly at random from $\\{{0, 1, \\ldots, 9\\}}$. The "
                     f"probability that the unit digit of $a \\times b$ equals "
                     f"$r$ with $r={r}$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Classical count over the 100 equally likely "
                                   "ordered digit pairs."),
                "steps": [
                    {"stepNumber": 1, "title": "Scan the pairs",
                     "bodyLatex": (f"Of the $100$ pairs $(a, b)$, ${count}$ have "
                                   f"$ab \\equiv {r} \\pmod{{10}}$.")},
                    {"stepNumber": 2, "title": "Ratio",
                     "bodyLatex": (f"$P = \\dfrac{{{count}}}{{100}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: unit-digit count = {count}/100 = {val}."),
            },
        }


class M11NoneIndependent(BaseGenerator):
    """Tier 1 — PYQ-backed (workbook SF05/EX01; WBJEE 2026 Q68 none-of-n independent events)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_none_independent"
    difficulty = "easy"; tags = ["probability", "independence", "complement"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([3, 4, 5, 6]))
        a = sp.Integer(rng.choice([1, 2, 3])); b = sp.Integer(rng.choice([4, 5, 6, 8, 10]))
        if a >= b:
            raise AssertionError("none-indep: improper fraction")
        p = sp.Rational(a, b)
        val = sp.simplify((1 - p) ** int(n))
        if not (0 < val < 1):
            raise AssertionError("none-indep: degenerate probability")
        values = [val, sp.simplify(p ** int(n)), sp.simplify(1 - val), p]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = _fallback4(val)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"$n$ independent events each occur with probability "
                     f"$p = \\dfrac{{a}}{{b}}$ with $n={n}$, $a={a}$, $b={b}$. "
                     f"The probability that none of the $n$ events occurs is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Independence multiplies: P(none) = "
                                   "(1-p)^n for n independent events."),
                "steps": [
                    {"stepNumber": 1, "title": "Failure probability",
                     "bodyLatex": (f"Each event fails with probability "
                                   f"$1 - \\dfrac{{{a}}}{{{b}}} = "
                                   f"\\dfrac{{{b - a}}}{{{b}}}$, i.e. "
                                   f"${latex_expr(1 - p)}$.")},
                    {"stepNumber": 2, "title": "Multiply n times",
                     "bodyLatex": (f"$P = \\left(\\dfrac{{{b - a}}}{{{b}}}"
                                   f"\\right)^{{{n}}} = {latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: (1-p)^{n} = {val}."),
            },
        }


class M11SystemUniqueCount(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE 2023-0073, 2021-0130: linear system with a parameter; own design)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_system_unique_count"
    difficulty = "hard"; tags = ["probability", "linear-systems", "counting"]

    def make(self, rng: SeededRNG):
        M = sp.Integer(rng.choice([6, 8, 10, 12, 15, 20]))
        # det(N) = N(N-5) - 2(-3) = N^2 - 5N + 6 = (N-2)(N-3)
        count = sum(1 for N in range(1, int(M) + 1)
                    if N * N - 5 * N + 6 != 0)
        if count in (0, int(M)):
            raise AssertionError("system-unique: degenerate count")
        val = sp.Rational(count, int(M))
        if not (0 < val < 1):
            raise AssertionError("system-unique: degenerate probability")
        values = [val, sp.Rational(int(M) - 1, int(M)),
                  sp.Rational(int(M) - 3, int(M)), sp.Rational(1, 2)]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = _fallback4(val)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"An integer $N$ is chosen uniformly at random from "
                     f"$\\{{1, 2, \\ldots, M\\}}$ with $M={M}$. The system "
                     f"$Nx + 2y = 1$, $-3x + (N-5)y = 1$ then has a unique "
                     f"solution for $x$ and $y$. The probability that it does is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("A 2x2 linear system has a unique solution iff "
                                   "its determinant is non-zero; count the N in "
                                   "1..M with det != 0."),
                "steps": [
                    {"stepNumber": 1, "title": "Determinant in N",
                     "bodyLatex": (f"$\\det = N(N-5) - 2\\cdot(-3) = "
                                   f"N^{{2}} - 5N + 6 = (N-2)(N-3)$.")},
                    {"stepNumber": 2, "title": "Count the good N",
                     "bodyLatex": (f"$\\det = 0$ only at $N = 2, 3$, both inside "
                                   f"$1..{M}$, so ${count}$ of the ${M}$ values "
                                   f"work.")},
                    {"stepNumber": 3, "title": "Ratio",
                     "bodyLatex": (f"$P = \\dfrac{{{count}}}{{{M}}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: det = (N-2)(N-3); count = {count}/{M} = {val}."),
            },
        }


class M11UrnRecolorDraw(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE 2019-0165: draw, reverse the colour, return, redraw)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_urn_recolor_draw"
    difficulty = "hard"; tags = ["probability", "total-probability", "urn"]

    def make(self, rng: SeededRNG):
        w = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        b = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        n = int(w) + int(b)
        # first draw white (w/n): returns w-1 white, b+1 black -> P2w = (w-1)/n
        # first draw black (b/n): returns w+1 white, b-1 black -> P2w = (w+1)/n
        val = sp.simplify(sp.Rational(int(w) * (int(w) - 1) + int(b) * (int(w) + 1),
                                      n * n))
        if not (0 < val < 1):
            raise AssertionError("urn-recolor: degenerate probability")
        raw = [val, sp.Rational(int(w), n),
               sp.Rational(int(w) - 1, n),
               sp.Rational(int(w) + 1, n),
               sp.Rational(int(w) - 1, n - 1)]
        values = []
        for v in raw:
            v = sp.simplify(v)
            if v not in values:
                values.append(v)
            if len(values) == 4:
                break
        if len(values) < 4:
            values = _fallback4(val)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"An urn contains $w$ white balls and $b$ black balls with "
                     f"$w={w}$, $b={b}$. One ball is drawn at random, its colour "
                     f"is reversed, and it is returned to the urn. A ball is "
                     f"then drawn at random. The probability that the second "
                     f"ball drawn is white is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Total probability over the colour of the "
                                   "first (recoloured) ball; the composition "
                                   "after the return depends on that case."),
                "steps": [
                    {"stepNumber": 1, "title": "Case white drawn first",
                     "bodyLatex": (f"Prob $\\dfrac{{{w}}}{{{n}}}$, urn then has "
                                   f"${int(w) - 1}$ white: second white with "
                                   f"prob $\\dfrac{{{int(w) - 1}}}{{{n}}}$.")},
                    {"stepNumber": 2, "title": "Case black drawn first",
                     "bodyLatex": (f"Prob $\\dfrac{{{b}}}{{{n}}}$, urn then has "
                                   f"${int(w) + 1}$ white: second white with "
                                   f"prob $\\dfrac{{{int(w) + 1}}}{{{n}}}$.")},
                    {"stepNumber": 3, "title": "Weight the cases",
                     "bodyLatex": (f"$P = \\dfrac{{{w}}}{{{n}}}"
                                   f"\\cdot\\dfrac{{{int(w) - 1}}}{{{n}}} + "
                                   f"\\dfrac{{{b}}}{{{n}}}\\cdot"
                                   f"\\dfrac{{{int(w) + 1}}}{{{n}}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: [w(w-1)+b(w+1)]/n^2 = {val}."),
            },
        }


class M11UnionGeneral(BaseGenerator):
    """Tier 2 — workbook SF03/MCQ02 (non-independent union P(A u B) = a + b - c; legacy prob_or covers only the independent case)."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_union_general"
    difficulty = "medium"; tags = ["probability", "addition-theorem"]

    def make(self, rng: SeededRNG):
        pa = sp.Rational(*rng.choice([(1, 2), (1, 3), (2, 5), (3, 10), (1, 4), (3, 5)]))
        pb = sp.Rational(*rng.choice([(1, 2), (1, 4), (1, 5), (2, 3), (3, 4), (2, 5)]))
        lo = max(sp.Rational(0), pa + pb - 1)
        cands = sorted({sp.Rational(j, D)
                        for D in (6, 10, 12, 15, 20, 30)
                        for j in range(0, D + 1)
                        if lo <= sp.Rational(j, D) <= min(pa, pb)
                        and pa + pb - sp.Rational(j, D) < 1})
        if not cands:
            raise AssertionError("union-general: empty intersection pool")
        pc = sp.Rational(rng.choice(cands))
        val = sp.simplify(pa + pb - pc)
        if not (0 < val < 1):
            raise AssertionError("union-general: answer out of range")
        values = [val, sp.simplify(1 - val), sp.simplify(pa * pb), pc]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = _fallback4(val)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"If $P(A) = \\dfrac{{a}}{{n}}$, $P(B) = \\dfrac{{b}}{{m}}$ "
                     f"and $P(A \\cap B) = \\dfrac{{c}}{{k}}$ with "
                     f"$a={pa.p}$, $n={pa.q}$, $b={pb.p}$, $m={pb.q}$, "
                     f"$c={pc.p}$, $k={pc.q}$, then $P(A \\cup B)$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Addition theorem without independence: "
                                   "P(A u B) = P(A) + P(B) - P(A n B)."),
                "steps": [
                    {"stepNumber": 1, "title": "Add the marginals",
                     "bodyLatex": (f"$P(A) + P(B) = "
                                   f"\\dfrac{{{pa.p}}}{{{pa.q}}} + "
                                   f"\\dfrac{{{pb.p}}}{{{pb.q}}} = "
                                   f"{latex_expr(pa + pb)}$.")},
                    {"stepNumber": 2, "title": "Subtract the overlap",
                     "bodyLatex": (f"$P(A \\cup B) = {latex_expr(pa + pb)} - "
                                   f"\\dfrac{{{pc.p}}}{{{pc.q}}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: pa+pb-pc = {pa}+{pb}-{pc} = {val}."),
            },
        }


class M11ConditionalValue(BaseGenerator):
    """Tier 2 — workbook SF06 (direct conditional P(A|B) = P(A n B)/P(B))."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_conditional_value"
    difficulty = "medium"; tags = ["probability", "conditional"]

    def make(self, rng: SeededRNG):
        pb = sp.Rational(*rng.choice([(1, 2), (2, 3), (3, 4), (4, 5), (3, 5),
                                      (5, 6), (5, 8), (7, 10)]))
        cands = sorted({sp.Rational(j, D)
                        for D in (6, 8, 10, 12, 15, 20, 24, 30)
                        for j in range(0, D + 1)
                        if 0 < sp.Rational(j, D) < pb})
        if not cands:
            raise AssertionError("cond-value: empty intersection pool")
        pc = sp.Rational(rng.choice(cands))
        val = sp.simplify(pc / pb)
        if not (0 < val < 1):
            raise AssertionError("cond-value: answer out of range")
        values = [val, pc, pb, sp.Rational(1, 2)]
        if len({sp.simplify(v2) for v2 in values}) < 4:
            values = _fallback4(val)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"If $P(A \\cap B) = \\dfrac{{c}}{{k}}$ and "
                     f"$P(B) = \\dfrac{{b}}{{m}}$ with $c={pc.p}$, $k={pc.q}$, "
                     f"$b={pb.p}$, $m={pb.q}$, then $P(A \\mid B)$ is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Definition of conditioning: "
                                   "P(A|B) = P(A n B)/P(B)."),
                "steps": [
                    {"stepNumber": 1, "title": "Identify the givens",
                     "bodyLatex": (f"By definition $P(A \\mid B) = "
                                   f"\\dfrac{{P(A \\cap B)}}{{P(B)}}$ with "
                                   f"$P(A \\cap B) = \\dfrac{{{pc.p}}}{{{pc.q}}}$ and "
                                   f"$P(B) = \\dfrac{{{pb.p}}}{{{pb.q}}}$.")},
                    {"stepNumber": 2, "title": "Divide",
                     "bodyLatex": (f"$P(A \\mid B) = "
                                   f"\\dfrac{{{pc.p}}}{{{pc.q}}} \\big/ "
                                   f"\\dfrac{{{pb.p}}}{{{pb.q}}} = "
                                   f"{latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: pc/pb = {pc}/{pb} = {val}."),
            },
        }


class M11BinomialNFromMoments(BaseGenerator):
    """Tier 2 — workbook MCQ08/SF13 (binomial mean and variance determine n = mu^2/(mu - sigma^2))."""

    unit_id = "M11"; subject_id = "MATH"; template = "prob_binomial_n_from_moments"
    difficulty = "hard"; tags = ["probability", "binomial", "moments"]

    def make(self, rng: SeededRNG):
        pool = [(n, a, b) for n in (4, 5, 6, 8, 10, 12)
                for a in (1, 2, 3) for b in (4, 5, 6, 8, 10) if a < b]
        n, a, b = rng.choice(pool)
        u0, v0 = n * a, b                       # mean = u0/v0 = n p
        g1 = int(sp.gcd(u0, v0)); u, v = u0 // g1, v0 // g1
        x0, y0 = n * a * (b - a), b * b         # variance = x0/y0 = n p q
        g2 = int(sp.gcd(x0, y0)); x, y = x0 // g2, y0 // g2
        # n = mu^2 / (mu - sigma^2) must reproduce the drawn n exactly
        nc = sp.simplify(sp.Rational(u * u * y, v * (u * y - v * x)))
        if nc != n:
            raise AssertionError("binom-moments: moment round-trip failed")
        val = sp.Integer(n)
        other = sp.Rational(b, b - a)           # slip: n = mu / sigma^2 = 1/q
        values = [val, other, val + 1, val - 1]
        values = [sp.simplify(v2) for v2 in values]
        if len(set(values)) < 4:
            values = [val, val + 1, val - 1, val + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (f"A binomial distribution has mean "
                     f"$\\mu = \\dfrac{{u}}{{v}}$ with $u={u}$, $v={v}$ and "
                     f"variance $\\sigma^{{2}} = \\dfrac{{x}}{{y}}$ with "
                     f"$x={x}$, $y={y}$. The number of trials $n$ of this "
                     f"distribution is"),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("For a binomial law sigma^2/mu = q, so "
                                   "p = 1 - q and n = mu/p = mu^2/(mu - sigma^2)."),
                "steps": [
                    {"stepNumber": 1, "title": "Recover q and p",
                     "bodyLatex": (f"$q = \\sigma^2/\\mu = "
                                   f"\\dfrac{{{x}}}{{{y}}} \\big/ "
                                   f"\\dfrac{{{u}}}{{{v}}}$, so "
                                   f"$p = 1 - q$.")},
                    {"stepNumber": 2, "title": "Solve for n",
                     "bodyLatex": (f"$n = \\mu / p = \\dfrac{{\\mu^2}}"
                                   f"{{\\mu - \\sigma^2}} = {latex_expr(val)}$.")},
                ],
                "verification_note": (f"sympy: mu^2/(mu-sigma^2) = {nc} = {n}."),
            },
        }
