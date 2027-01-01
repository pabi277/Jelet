"""P10 · Transmission of Heat — SymPy-verified procedural generators.

Stefan-Boltzmann law, Newton's law of cooling, conduction through a rod, and
heat-flow along a compound bar (series conduction). All coefficients are exact
so the answers are clean rationals/integers.
"""
from __future__ import annotations
import re
from types import SimpleNamespace
import sympy as sp
from ..base import (BaseGenerator, SeededRNG, build_options,
                    build_options_text, latex_expr)


class P10StefanBoltzmann(BaseGenerator):
    unit_id = "P10"; subject_id = "PHYS"; template = "stefan_boltzmann"
    difficulty = "medium"; tags = ["transmission-of-heat", "stefan-boltzmann", "radiation"]

    def make(self, rng: SeededRNG):
        T = sp.Integer(rng.choice([100, 200, 300]))
        A = sp.Integer(rng.choice([1, 2, 5]))            # m^2
        e = sp.Rational(rng.choice([1, 3, 10]), 10)       # 1, 0.3, 0.1
        sigma = sp.Rational(567, 10**10)                  # 5.67e-8 W/m^2/K^4
        power = sp.simplify(e * sigma * A * T**4)
        body = "A black body" if e == 1 else "A grey body"
        values = [power, power / T, 4 * power, power / 4]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"{body} of area $A={A}\\,\\text{{m}}^2$ at temperature $T={T}\\,\\text{{K}}$ with emissivity "
                f"$e={latex_expr(e)}$ radiates at a rate $P = e\\sigma A T^4$ ($\\sigma = 5.67\\times 10^{{-8}}$ W/m²·K⁴). "
                f"The rate of radiation is (in W)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Stefan-Boltzmann law: $P = e \\sigma A T^4$ (with $\\sigma = 5.67\\times10^{-8}$ W/m²·K⁴).",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the law",
                     "bodyLatex": f"$P = {latex_expr(e)}\\cdot 5.67\\times10^{{-8}} \\cdot {A} \\cdot {T}^4 = {latex_expr(power)}\\,\\text{{W}}$."},
                ],
                "verification_note": f"sympy: P = e*sigma*A*T^4 = {power} W.",
            },
        }


class P10NewtonCooling(BaseGenerator):
    unit_id = "P10"; subject_id = "PHYS"; template = "newton_cooling"
    difficulty = "medium"; tags = ["transmission-of-heat", "newton-cooling", "cooling-time"]

    def make(self, rng: SeededRNG):
        k = sp.Integer(rng.choice([2, 3, 4]))             # number of half-lives
        T0 = sp.Integer(rng.choice([20, 30, 40, 50]))     # initial excess above ambient
        t = 10 * k                                        # t minutes = k half-lives (half-time 10 min)
        # excess temperature after k half-lives
        T = sp.simplify(T0 * sp.Rational(1, 2)**k)
        values = [T, T0 / 2, T / 2, T / 4]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body initially ${T0}^\\circ\\text{{C}}$ above its surroundings cools so that its excess temperature "
                f"halves every $10\\,\\text{{min}}$. After $t={t}\\,\\text{{min}}$, the body's excess temperature above the surroundings is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Newton's cooling: excess temperature $\\propto \\left(\\tfrac12\\right)^{t/10}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Exponential decay",
                     "bodyLatex": f"Excess $= {T0}\\cdot\\left(\\tfrac{{1}}{{2}}\\right)^{{t/10}}$. With $t={t}$ min ($={k}$ half-lives): $= {T0}\\cdot\\left(\\tfrac{{1}}{{2}}\\right)^{{k}} = {latex_expr(T)}$."},
                ],
                "verification_note": f"sympy: T0*(1/2)^k = {T} degC excess.",
            },
        }


class P10ConductionRate(BaseGenerator):
    unit_id = "P10"; subject_id = "PHYS"; template = "conduction_rate"
    difficulty = "hard"; tags = ["transmission-of-heat", "conduction", "rod"]

    def make(self, rng: SeededRNG):
        A = sp.Integer(rng.choice([1, 2, 4]))             # cm^2
        dT = sp.Integer(rng.choice([20, 30, 40]))         # K across the rod
        dL = sp.Integer(rng.choice([10, 20]))             # cm
        k = sp.Integer(8)                                  # thermal conductivity
        rate = sp.simplify(k * A * dT / dL)
        values = [rate, k * A * dL / dT, rate / 2, 2 * rate]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A rod of length $L={dL}\\,\\text{{cm}}$ and cross-section $A={A}\\,\\text{{cm}}^2$ has a temperature "
                f"difference $\\Delta T={dT}\\,\\text{{K}}$ across its ends. With thermal conductivity $k=8$, the rate of "
                f"heat conducted (in the same units, $H = kA\\Delta T/L$) is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Fourier conduction: $H = \\dfrac{k A \\Delta T}{L}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the formula",
                     "bodyLatex": f"$H = \\dfrac{{8\\cdot{A}\\cdot{dT}}}{{{dL}}} = {latex_expr(rate)}$."},
                ],
                "verification_note": f"sympy: H = k*A*dT/L = {rate}.",
            },
        }


class P10CompoundBar(BaseGenerator):
    unit_id = "P10"; subject_id = "PHYS"; template = "compound_bar"
    difficulty = "hard"; tags = ["transmission-of-heat", "compound-bar", "series"]

    def make(self, rng: SeededRNG):
        k1 = sp.Integer(rng.choice([2, 3, 4]))
        k2 = sp.Integer(rng.choice([1, 2, 4]))
        A = sp.Integer(1)                                  # cm^2
        dT = sp.Integer(60)                                # K across the whole combination
        L1 = sp.Integer(rng.choice([10, 20]))             # cm
        L2 = sp.Integer(rng.choice([10, 20]))             # cm
        H1 = k1 * A * dT / L1                               # individual rates
        H2 = k2 * A * dT / L2
        H = sp.simplify(H1 * H2 / (H1 + H2))               # series conduction
        values = [H, H1, H2, H1 + H2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Two rods of equal area $A=1\\,\\text{{cm}}^2$ are joined in series; a temperature difference "
                f"$\\Delta T={dT}\\,\\text{{K}}$ is maintained across the whole combination. Rod 1: thermal conductivity "
                f"$k_1={k1}$, length $L_1={L1}\\,\\text{{cm}}$; rod 2: $k_2={k2}$, $L_2={L2}\\,\\text{{cm}}$. If $H_1$ and $H_2$ "
                f"are the heat-flow rates the individual rods would carry ($H_i = k_i A\\Delta T/L_i$), the rate $H$ of the "
                f"series combination ($\\tfrac1H = \\tfrac1{{H_1}} + \\tfrac1{{H_2}}$) is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Series conduction: $\\dfrac1H = \\dfrac1{H_1} + \\dfrac1{H_2}$, where $H_i = k_i A\\Delta T/L_i$.",
                "steps": [
                    {"stepNumber": 1, "title": "Individual rates",
                     "bodyLatex": f"$H_1 = \\dfrac{{k_1A\\Delta T}}{{L_1}} = {latex_expr(H1)}$, $H_2 = \\dfrac{{k_2A\\Delta T}}{{L_2}} = {latex_expr(H2)}$."},
                    {"stepNumber": 2, "title": "Series combination",
                     "bodyLatex": f"$H = \\dfrac{{H_1 H_2}}{{H_1 + H_2}} = {latex_expr(H)}$."},
                ],
                "verification_note": f"sympy: H = H1*H2/(H1+H2) = {H}.",
            },
        }


# ─────────────────────────────────────────────────────────────────────────────
# Phase 20 — exact-four Transmission of Heat templates.
# A template is a parameter table (NAMES / POOL), a stem and solution text with
# <name> slots, and solve(p), which returns (key, wrong answers, extra slots).
# Pool entries are ints, short-decimal strings (printed raw), or words.
# ─────────────────────────────────────────────────────────────────────────────
R = sp.Rational
_SLOT = re.compile(r"<(\w+)>")


def _p10_num(x):
    """Printed table entry -> exact number; words stay words."""
    try:
        return R(x)
    except (TypeError, ValueError):
        return x


def _p10_dec(x):
    """Exact decimal text of a terminating rational (no float arithmetic)."""
    x = R(x)
    for k in range(7):
        n = x * 10**k
        if n.q == 1:
            s = str(n.p).rjust(k + 1, "0")
            return s if k == 0 else s[:-k] + "." + s[-k:]
    raise ValueError(f"not a short decimal: {x}")


def _p10_fill(text, slots):
    def put(m):
        v = slots[m.group(1)]
        return latex_expr(v) if isinstance(v, sp.Basic) else str(v)
    return _SLOT.sub(put, text)


def _p10_options(rng, gold, wrong):
    """Key plus three wrong values. The number of options below the key is drawn
    at random, so the size rank of the key carries no information. The wrong
    answers of the template come first; simple multiples of the key fill gaps.
    Always exactly three distractors (top-up from the other side)."""
    gold = sp.nsimplify(gold)
    pads = [gold * R(n, d) for n, d in ((1, 2), (2, 1), (3, 2), (2, 3), (3, 4), (4, 3), (3, 1), (1, 3), (1, 4), (4, 1), (5, 4), (4, 5), (5, 2), (2, 5))]
    if gold.is_Integer:
        pads = [x for x in pads if x.is_Integer] + [gold + k for k in (1, 2, 3)] + [gold - k for k in (1, 2, 3) if gold > k] + pads
    pads = pads + [gold + 1, gold + 2, gold - 1, gold - 2]
    seen, low, high = [gold], [], []
    for x in list(wrong) + pads:
        x = sp.nsimplify(x)
        if x <= 0 or x in seen or (gold.is_Rational and not x.is_Rational):
            continue
        if gold.is_Rational and x.is_Rational:
            # Readability (Step-8 delta-2 MAJOR): a candidate must stay
            # readable at the key's scale — no huge exact denominators, no
            # magnitude orders away from the key. The pads are key multiples,
            # so they always survive; only degenerate explicit traps (exact
            # stacked fractions such as 1/50000 or 43734636349047/10^10) are
            # pruned. A flat bound would re-starve templates whose key itself
            # carries a large numerator/denominator, hence scale-relative.
            if x.q > max(10**4, 100 * gold.q):
                continue
            if gold > 0 and not (gold / 1000 <= x <= 1000 * gold):
                continue
        seen.append(x)
        (low if x < gold else high).append(x)
    k = rng.choice([0, 1, 1, 2, 2, 3])
    chosen = low[:k] + high[:3 - k]
    if len(chosen) < 3:   # top up from the other side: always exactly three distractors
        rest = [x for x in high[3 - k:] + low[k:] if x not in chosen]
        chosen += rest[:3 - len(chosen)]
    if len(chosen) != 3:
        raise AssertionError("_p10_options: fewer than three distractors")
    # No key-by-shape leak: at least one distractor must share the key's
    # integer/non-integer shape (Step-8 delta MINOR).
    if chosen and not any(c.is_Integer == gold.is_Integer for c in chosen):
        same_shape = [x for x in seen[1:] if x not in chosen and x.is_Integer == gold.is_Integer]
        if same_shape:
            chosen[-1] = same_shape[0]
    return build_options(rng, [gold] + chosen, [0])


class _P10Table(BaseGenerator):
    """Common make() of the table-driven templates."""

    unit_id = "P10"; subject_id = "PHYS"
    NAMES = ""; POOL = (); STEM = ""; CONCEPT = ""; STEPS = ()

    def stem_text(self, p):
        return self.STEM

    def solve(self, p):
        raise NotImplementedError

    def options(self, rng, p, gold, wrong):
        return _p10_options(rng, gold, wrong)

    def make(self, rng: SeededRNG):
        row = rng.choice(self.POOL)
        shown = dict(zip(self.NAMES.split(), row))
        p = SimpleNamespace(**{k: _p10_num(v) for k, v in shown.items()})
        gold, wrong, extra = self.solve(p)
        options, correct = self.options(rng, p, gold, wrong)
        slots = {**shown, "ans": gold, **extra}
        return {
            "stem": _p10_fill(self.stem_text(p), slots),
            "options": options, "correct_letters": correct,
            "solution": {
                "conceptSummary": _p10_fill(self.CONCEPT, slots),
                "steps": [{"stepNumber": i, "title": t, "bodyLatex": _p10_fill(b, slots)}
                          for i, (t, b) in enumerate(self.STEPS, start=1)],
                "verification_note": _p10_fill("sympy: <ans>.", {"ans": str(gold)}),
            },
            "dedup_key": row,
        }


# ── JELET-anchored types (Tier 1, verified in-repo) ──────────────────────────

class P10VarKCurrent(_P10Table):
    """Tier 1 — PYQ-backed (JELET 2022 q053: heat current in a rod whose
    conductivity varies linearly with absolute temperature, K = beta + gamma T).
    Numbers are drawn; the official item is symbolic."""

    template = "tx_var_k_current"; difficulty = "hard"; tags = ["transmission-of-heat", "conduction", "variable-k"]
    NAMES = "L A b g T1 T2"
    POOL = [(L, A, b, g, T1, T2)
            for L in (1, 2, 4) for A in ("0.01", "0.02", "0.05")
            for b in (10, 20, 40, 50) for g in ("0.1", "0.2", "0.05", "0.5")
            for (T1, T2) in ((400, 300), (500, 300), (600, 400), (450, 300), (500, 400), (550, 350))
            if ((R(A) * (b * (T1 - T2) + R(g) * (T1**2 - T2**2) / 2) / L) * 100).q == 1]
    STEM = (r"A straight metal bar is $<L>\,\text{m}$ long with uniform cross-section $<A>\,\text{m}^2$. "
            r"It is lagged along its length, so heat flows only from end to end, and the ends are held at "
            r"$<T1>\,\text{K}$ and $<T2>\,\text{K}$. Its thermal conductivity varies with absolute temperature "
            r"as $K=<b>+<g>T$ (in $\text{W m}^{-1}\text{K}^{-1}$). In the steady state, the heat current "
            r"through the bar is (in W)")
    CONCEPT = r"Steady conduction with temperature-dependent $K$: $H=\dfrac{A}{L}\int_{T_2}^{T_1}K\,\mathrm{d}T=\dfrac{A}{L}\left[\beta(T_1-T_2)+\dfrac{\gamma}{2}(T_1^2-T_2^2)\right]$."
    STEPS = [("Beta part", r"$\dfrac{A}{L}\beta(T_1-T_2)=\dfrac{<A>}{<L>}\cdot<b>\cdot(<T1>-<T2>)=<pb>\,\text{W}$."),
             ("Gamma part and total", r"$\dfrac{A}{L}\cdot\dfrac{\gamma}{2}(T_1^2-T_2^2)=\dfrac{<A>}{<L>}\cdot\dfrac{<g>}{2}\cdot(<T1>^2-<T2>^2)=<pg>\,\text{W}$. Adding: $<pb>+<pg>=<ans>\,\text{W}$.")]

    def solve(self, p):
        pb = p.A * p.b * (p.T1 - p.T2) / p.L
        pg = p.A * p.g * (p.T1**2 - p.T2**2) / (2 * p.L)
        wrong = [p.A * (p.b + p.g * p.T1) * (p.T1 - p.T2) / p.L,
                 p.A * (p.b + p.g * p.T2) * (p.T1 - p.T2) / p.L,
                 pg, pb]
        return pb + pg, wrong, {"pb": pb, "pg": pg}


class P10SeriesUnequal(_P10Table):
    """Tier 1 — PYQ-backed (JELET 2024 q049: steady heat current in a rod made
    of two pieces of different lengths and conductivities joined end to end)."""

    template = "tx_series_unequal"; difficulty = "medium"; tags = ["transmission-of-heat", "conduction", "series"]
    NAMES = "l1 l2 k1 k2 A dT"
    POOL = [(l1, l2, k1, k2, A, dT)
            for l1 in (1, 2, 3) for l2 in (1, 2, 3, 4) for k1 in (100, 200, 300, 400)
            for k2 in (50, 100, 200, 400) for A in ("0.01", "0.02") for dT in (50, 60, 80, 100)
            if k1 != k2 and ((R(A) * dT / (R(l1) / k1 + R(l2) / k2)) * 100).q == 1
            and (l1, l2, k1, k2) != (1, 2, 1, 2)]
    STEM = (r"Two metal pieces are joined end to end to form a bar of uniform cross-section "
            r"$<A>\,\text{m}^2$. The first piece is $<l1>\,\text{m}$ long with thermal conductivity "
            r"$<k1>\,\text{W m}^{-1}\text{K}^{-1}$; the second is $<l2>\,\text{m}$ long with conductivity "
            r"$<k2>\,\text{W m}^{-1}\text{K}^{-1}$. A temperature difference of $<dT>\,\text{K}$ is maintained "
            r"between the free ends. In the steady state, the heat current through the bar is (in W)")
    CONCEPT = r"Series resistances add: $R=\dfrac{l_1}{k_1A}+\dfrac{l_2}{k_2A}$ and $H=\dfrac{\Delta T}{R}$."
    STEPS = [("Resistances", r"$R_1=\dfrac{<l1>}{<k1>\cdot<A>}=<R1>\,\text{K/W}$ and $R_2=\dfrac{<l2>}{<k2>\cdot<A>}=<R2>\,\text{K/W}$."),
             ("Heat current", r"$H=\dfrac{<dT>}{<R1>+<R2>}=<ans>\,\text{W}$.")]

    def solve(self, p):
        R1 = p.l1 / (p.k1 * p.A); R2 = p.l2 / (p.k2 * p.A)
        ans = p.dT / (R1 + R2)
        wrong = [p.A * p.k1 * p.dT / (p.l1 + p.l2), p.A * p.k2 * p.dT / (p.l1 + p.l2),
                 p.A * p.k1 * p.dT / p.l1, p.A * p.k2 * p.dT / p.l2]
        return ans, wrong, {"R1": R1, "R2": R2}


class P10ConductivityConcept(_P10Table):
    """Tier 1 — PYQ-backed (JELET 2024 q051: what thermal conductivity depends
    on), widened into a small family of dependence questions with different keys."""

    template = "tx_conductivity_concept"; difficulty = "easy"; tags = ["transmission-of-heat", "conduction", "concept"]
    NAMES = "ask gold o1 o2 o3 why"
    POOL = [
        ("Two cylindrical rods are cut from the same copper stock, one three times as long as the other. The thermal conductivity of the longer rod is",
         r"\text{the same as that of the shorter rod}", r"\text{one-third of that of the shorter rod}", r"\text{three times that of the shorter rod}",
         r"\text{nine times that of the shorter rod}",
         "Conductivity is a property of the material (at a given temperature); cutting the rod longer changes the heat current through it, not the conductivity itself."),
        ("In steady conduction the heat current depends on",
         r"\text{conductivity, area, temperature difference and length}", r"\text{conductivity and temperature difference only}",
         r"\text{area and length only}", r"\text{length and temperature difference only}",
         "From $H=kA\\Delta T/L$ the current involves all four quantities."),
        ("Doubling the length of a rod, everything else unchanged, makes the steady heat current",
         r"\text{one-half of its earlier value}", r"\text{twice its earlier value}", r"\text{four times its earlier value}", r"\text{unchanged}",
         "Steady current is inversely proportional to length, $H\\propto 1/L$."),
        ("The SI unit of thermal conductivity is",
         r"\mathrm{W\,m^{-1}K^{-1}}", r"\mathrm{W\,m^{-2}K^{-1}}",
         r"\mathrm{J\,kg^{-1}K^{-1}}", r"\mathrm{W\,K^{-1}}",
         "From $H=kA\\Delta T/L$, conductivity carries one extra inverse length compared with a heat-transfer coefficient."),
    ]
    STEM = r"<ask>"
    CONCEPT = r"Conductivity is a material property; the current $H=kA\Delta T/L$ is what depends on the rod's geometry."
    STEPS = [("Fact", r"<why>")]

    def solve(self, p):
        return p.gold, [], {}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, [gold, p.o1, p.o2, p.o3], [0])


class P10JunctionTemp(_P10Table):
    """Tier 1 — PYQ-backed (JELET 2024 q068: temperature at the common junction
    of three rods whose other ends are held at fixed temperatures)."""

    template = "tx_junction_temp"; difficulty = "hard"; tags = ["transmission-of-heat", "conduction", "junction"]
    NAMES = "l1 a1 t1 l2 a2 t2 l3 a3 t3"
    POOL = [(l1, a1, t1, l2, a2, t2, l3, a3, t3)
            for (l1, a1, l2, a2, l3, a3) in ((1, 10, 1, 10, 2, 20), (1, 10, 1, 20, 1, 10),
                                            (2, 20, 1, 10, 1, 10), (1, 20, 2, 10, 1, 10),
                                            (1, 10, 2, 20, 2, 10), (2, 10, 1, 20, 1, 10),
                                            (1, 30, 1, 10, 2, 20), (3, 10, 1, 10, 1, 30))
            for (t1, t2, t3) in ((0, 100, 100), (20, 80, 60), (10, 90, 50), (0, 60, 90),
                                 (30, 70, 100), (0, 80, 40), (15, 85, 55), (25, 75, 95))
            if ((t1 * R(a1, l1) + t2 * R(a2, l2) + t3 * R(a3, l3)) / (R(a1, l1) + R(a2, l2) + R(a3, l3))).q <= 10
            and (t1 * R(a1, l1) + t2 * R(a2, l2) + t3 * R(a3, l3)) / (R(a1, l1) + R(a2, l2) + R(a3, l3)) != R(t1 + t2 + t3, 3)
            and not ((l1, a1, l2, a2, l3, a3) == (1, 10, 1, 10, 2, 20) and (t1, t2, t3) == (0, 100, 100))]
    STEM = (r"Three rods of the same material are welded together at a common junction. "
            r"Rod 1 is $<l1>\,\text{m}$ long with cross-section $<a1>\,\text{cm}^2$ and its far end is held at "
            r"$<t1>^\circ\text{C}$; rod 2 is $<l2>\,\text{m}$ long with cross-section $<a2>\,\text{cm}^2$ and its far "
            r"end is at $<t2>^\circ\text{C}$; rod 3 is $<l3>\,\text{m}$ long with cross-section $<a3>\,\text{cm}^2$ and "
            r"its far end is at $<t3>^\circ\text{C}$. In the steady state the junction temperature is (in $^\circ\text{C}$)")
    CONCEPT = r"At the junction the currents sum to zero: $\sum \dfrac{t_i-T_J}{R_i}=0$ with $R_i\propto l_i/a_i$, so $T_J$ is the conductance-weighted mean of the end temperatures."
    STEPS = [("Conductances", r"Relative conductances $a_i/l_i$ are $<w1>$, $<w2>$, $<w3>$."),
             ("Junction temperature", r"$T_J=\dfrac{<w1>\cdot<t1>+<w2>\cdot<t2>+<w3>\cdot<t3>}{<w1>+<w2>+<w3>}=<ans>^\circ\text{C}$.")]

    def solve(self, p):
        w = [p.a1 / p.l1, p.a2 / p.l2, p.a3 / p.l3]
        ts = [p.t1, p.t2, p.t3]
        ans = sum(wi * ti for wi, ti in zip(w, ts)) / sum(w)
        inv = sum(ti / wi for wi, ti in zip(w, ts)) / sum(1 / wi for wi in w)
        return ans, [(p.t1 + p.t2 + p.t3) / 3, inv, p.t2], {"w1": w[0], "w2": w[1], "w3": w[2]}


class P10RodRatio(_P10Table):
    """Tier 1 — PYQ-backed (JELET 2025 q063: ratio of heat currents in two rods
    of the same material with given length and radius ratios)."""

    template = "tx_rod_ratio"; difficulty = "medium"; tags = ["transmission-of-heat", "conduction", "ratio"]
    NAMES = "l1 l2 r1 r2"
    POOL = [(l1, l2, r1, r2)
            for l1 in (1, 2, 3, 4, 6) for l2 in (1, 2, 3, 4, 6)
            for r1 in (1, 2, 3, 4) for r2 in (1, 2, 3, 4)
            if R(r1**2 * l2, r2**2 * l1) != 1
            and R(r1 * l2, r2 * l1) != R(r1**2 * l2, r2**2 * l1)
            and R(r1**2 * l1, r2**2 * l2) != R(r1**2 * l2, r2**2 * l1)
            and (l1, l2, r1, r2) != (1, 2, 2, 3)]
    STEM = (r"Two rods of the same metal have lengths $<l1>\,\text{m}$ and $<l2>\,\text{m}$ and radii "
            r"$<r1>\,\text{cm}$ and $<r2>\,\text{cm}$. In the steady state the temperature difference between "
            r"the ends is the same for both rods. The ratio of the heat currents, $H_1/H_2$, is")
    CONCEPT = r"$H=\dfrac{kA\Delta T}{L}$ with $A=\pi r^2$: with $k$ and $\Delta T$ common, $H\propto r^2/L$."
    STEPS = [("Proportionality", r"$H_1/H_2=\dfrac{r_1^2/l_1}{r_2^2/l_2}=\dfrac{<r1>^2\cdot<l2>}{<r2>^2\cdot<l1>}=<ans>$.")]

    def solve(self, p):
        ans = R(p.r1**2 * p.l2, p.r2**2 * p.l1)
        return ans, [R(p.r1 * p.l2, p.r2 * p.l1), 1 / ans, R(p.r1**2 * p.l1, p.r2**2 * p.l2)], {}


# ── JEE/WBJEE standard types (Tier 1; corpora absent in sandbox) ─────────────

class P10WienPeak(_P10Table):
    """Tier 1 — PYQ-backed (JEE Main: Wien's displacement law, including the
    Celsius-to-kelvin conversion trap)."""

    template = "tx_wien_peak"; difficulty = "medium"; tags = ["transmission-of-heat", "radiation", "wien"]
    NAMES = "v form"
    POOL = [(5800, "K"), (2900, "K"), (1450, "K"), (11600, "K"),
            (5527, "C"), (2627, "C"), (527, "C"),
            (500, "nm"), (1000, "nm"), (2000, "nm"), (250, "nm"), (800, "nm")]
    CONCEPT = r"Wien's displacement law: $\lambda_m T=b$ with $b=2.9\times10^{-3}\,\text{m K}$ and $T$ in kelvin."
    STEPS = [("Wien's law", r"<wstep>")]

    def stem_text(self, p):
        if p.form == "nm":
            return (r"A black-body radiator emits most strongly at wavelength $<v>\,\text{nm}$. Using Wien's law "
                    r"$\lambda_mT=2.9\times10^{-3}\,\text{m K}$, its absolute temperature is (in K)")
        if p.form == "C":
            return (r"A black-body radiator is at $<v>^\circ\text{C}$. Using Wien's law "
                    r"$\lambda_mT=2.9\times10^{-3}\,\text{m K}$, the wavelength of maximum emission is (in nm)")
        return (r"A black-body radiator is at $<v>\,\text{K}$. Using Wien's law "
                r"$\lambda_mT=2.9\times10^{-3}\,\text{m K}$, the wavelength of maximum emission is (in nm)")

    def solve(self, p):
        bnm = R(29, 10) * 10**6        # Wien constant in nm·K
        if p.form == "nm":
            TK = bnm / p.v
            wstep = (r"$\lambda_mT=2.9\times10^{-3}\,\text{m K}$ gives $T=" + str(TK)
                     + r"\,\text{K}$, so the temperature is $" + str(TK) + r"\,\text{K}$.")
            return TK, [2 * TK, TK / 2, TK + 273], {"wstep": wstep}
        TK = p.v + (273 if p.form == "C" else 0)
        lam = bnm / TK
        wrongc = bnm / p.v if p.form == "C" else bnm / (TK - 273)
        conv = (r" (converting: $T=" + str(p.v) + r"+273=" + str(TK) + r"\,\text{K}$)") if p.form == "C" else ""
        wstep = (r"With $T$ in kelvin" + conv
                 + r", $\lambda_m=\dfrac{2.9\times10^{-3}}{" + str(TK) + r"}\,\text{m}=" + str(lam) + r"\,\text{nm}$." )
        return lam, [wrongc, 2 * lam, lam / 2], {"TK": TK, "wstep": wstep}


class P10StefanRatio(_P10Table):
    """Tier 1 — PYQ-backed (JEE Main: radiated power scales as T^4)."""

    template = "tx_stefan_ratio"; difficulty = "easy"; tags = ["transmission-of-heat", "radiation", "stefan-boltzmann"]
    NAMES = "T1 T2"
    POOL = [(300, 600), (600, 300), (500, 1000), (1000, 500), (400, 800), (800, 400),
            (450, 900), (900, 450), (300, 450), (450, 300), (400, 300), (300, 400), (600, 1200), (1200, 600)]
    STEM = (r"A black body at $<T1>\,\text{K}$ radiates energy at some rate $P_1$ (surroundings at $0\,\text{K}$). "
            r"When its temperature is changed to $<T2>\,\text{K}$, the rate becomes $P_2$. The ratio $P_2/P_1$ is")
    CONCEPT = r"Stefan–Boltzmann: $P=\sigma AT^4$, so $P_2/P_1=(T_2/T_1)^4$."
    STEPS = [("Ratio", r"$\dfrac{P_2}{P_1}=\left(\dfrac{<T2>}{<T1>}\right)^4=<ans>$.")]

    def solve(self, p):
        r = R(p.T2, p.T1)
        return r**4, [r**2, r, (1 / r)**4], {}


class P10NewtonTimeRatio(_P10Table):
    """Tier 1 — PYQ-backed (WBJEE/JEE: successive equal temperature drops take
    longer, Newton cooling via mean excess temperature). The study-pack EX02
    value set (80→70→60 °C, 30 °C room, 5 min) is excluded from the pool."""

    template = "tx_newton_time_ratio"; difficulty = "hard"; tags = ["transmission-of-heat", "newton-cooling", "time-ratio"]
    NAMES = "T0 Ta Tb Tc t1"
    POOL = [(T0, Ta, Ta - d, Ta - 2 * d, t1)
            for T0 in (20, 25, 30) for Ta in (70, 80, 90, 100, 110) for d in (10, 20)
            for t1 in (4, 5, 6, 8, 10)
            if Ta - 2 * d > T0
            and ((R(t1) * (Ta + (Ta - d) - 2 * T0) / ((Ta - d) + (Ta - 2 * d) - 2 * T0)) * 100).q == 1
            and (T0, Ta, d, t1) != (30, 80, 10, 5)]
    STEM = (r"A hot liquid cools in a room at $<T0>^\circ\text{C}$. It takes $<t1>\,\text{min}$ to cool from "
            r"$<Ta>^\circ\text{C}$ to $<Tb>^\circ\text{C}$. The time it then takes to cool down to "
            r"$<Tc>^\circ\text{C}$ is (in min); in this temperature range Newton's law of cooling applies "
            r"($\dfrac{\mathrm{d}T}{\mathrm{d}t}=-b(T-T_0)$), with the rate in each interval reckoned at its mean excess temperature")
    CONCEPT = r"Rate is proportional to excess over ambient; using the mean excess in each interval, equal drops take times inversely proportional to their mean excesses."
    STEPS = [("First interval", r"Mean excess $=\dfrac{<Ta>+<Tb>}{2}-<T0>=<m1>$, so $b=\dfrac{<Ta>-<Tb>}{<t1>\cdot<m1>}$."),
             ("Second interval", r"Mean excess $=\dfrac{<Tb>+<Tc>}{2}-<T0>=<m2>$; time $=\dfrac{<Tb>-<Tc>}{b\cdot<m2>}=<ans>\,\text{min}$.")]

    def solve(self, p):
        m1 = (p.Ta + p.Tb) / 2 - p.T0
        m2 = (p.Tb + p.Tc) / 2 - p.T0
        b = (p.Ta - p.Tb) / (p.t1 * m1)
        ans = (p.Tb - p.Tc) / (b * m2)
        return ans, [p.t1, p.t1 * m1 / m2 * 0 + p.t1 * m2 / m1, p.t1 * (p.Tb - p.T0) / (p.Ta - p.T0)], {"m1": m1, "m2": m2}


class P10InterfaceTemp(_P10Table):
    """Tier 1 — PYQ-backed (WBJEE: steady interface temperature of two slabs in
    series). The study-pack EX01 value set (300/100, 100→0 °C) is excluded."""

    template = "tx_interface_temp"; difficulty = "medium"; tags = ["transmission-of-heat", "conduction", "interface"]
    NAMES = "k1 k2 t1 t2"
    POOL = [(k1, k2, t1, t2)
            for k1 in (50, 100, 150, 200, 300, 400) for k2 in (50, 100, 150, 200, 300, 400)
            for (t1, t2) in ((90, 10), (120, 20), (100, 30), (80, 0), (110, 40), (95, 25))
            if k1 != k2 and ((k1 * t1 + k2 * t2) / R(k1 + k2)).q <= 10
            and (k1 * t1 + k2 * t2) / R(k1 + k2) != R(t1 + t2, 2)
            and (k1, k2, t1, t2) != (300, 100, 100, 0)]
    STEM = (r"Two slabs of equal thickness and equal area are pressed into good thermal contact. "
            r"Slab 1 has conductivity $<k1>\,\text{W m}^{-1}\text{K}^{-1}$ and slab 2 has conductivity "
            r"$<k2>\,\text{W m}^{-1}\text{K}^{-1}$. The outer face of slab 1 is held at $<t1>^\circ\text{C}$ and "
            r"the outer face of slab 2 at $<t2>^\circ\text{C}$. In the steady state, the temperature of the "
            r"interface between the slabs is (in $^\circ\text{C}$)")
    CONCEPT = r"Equal thickness and area: the same current crosses both slabs, $k_1(t_1-T_J)=k_2(T_J-t_2)$, giving the conductivity-weighted mean $T_J=\dfrac{k_1t_1+k_2t_2}{k_1+k_2}$."
    STEPS = [("Equal currents", r"$k_1(t_1-T_J)=k_2(T_J-t_2)$ gives $T_J=\dfrac{<k1>\cdot<t1>+<k2>\cdot<t2>}{<k1>+<k2>}$."),
             ("Value", r"$T_J=\dfrac{<k1>\cdot<t1>+<k2>\cdot<t2>}{<k1>+<k2>}=<ans>^\circ\text{C}$.")]

    def solve(self, p):
        ans = (p.k1 * p.t1 + p.k2 * p.t2) / (p.k1 + p.k2)
        return ans, [(p.t1 + p.t2) / 2, (p.k2 * p.t1 + p.k1 * p.t2) / (p.k1 + p.k2), p.t1], {}


class P10NetRadiation(_P10Table):
    """Tier 1 — PYQ-backed (JEE Main: net radiated power e*sigma*A*(T^4 - T0^4))."""

    template = "tx_net_radiation"; difficulty = "medium"; tags = ["transmission-of-heat", "radiation", "net-power"]
    NAMES = "e A T T0"
    POOL = [(e, A, T, T0)
            for e in ("1", "0.8", "0.5", "0.6", "0.9") for A in ("1", "2", "0.5", "0.1")
            for (T, T0) in ((400, 300), (500, 300), (600, 400), (350, 300), (450, 300), (500, 400))
            if ((R(e) * R(A) * (T**4 - T0**4) * R(567, 10**10)) * 100).q == 1]
    STEM = (r"A body of area $<A>\,\text{m}^2$ and emissivity $<e>$ is at $<T>\,\text{K}$ in large surroundings "
            r"at $<T0>\,\text{K}$ ($\sigma=5.67\times10^{-8}\,\text{W m}^{-2}\text{K}^{-4}$). The net rate at "
            r"which the body radiates energy away is (in W)")
    CONCEPT = r"Net radiation is emission minus absorption: $P=e\sigma A(T^4-T_0^4)$."
    STEPS = [("Emission and absorption", r"$P=e\sigma A(T^4-T_0^4)=<e>\cdot5.67\times10^{-8}\cdot<A>\cdot(<T>^4-<T0>^4)$."),
             ("Value", r"$P=<ans>\,\text{W}$.")]

    def solve(self, p):
        sig = R(567, 10**10)
        ans = p.e * sig * p.A * (p.T**4 - p.T0**4)
        wrong = [p.e * sig * p.A * p.T**4,
                 p.e * sig * p.A * (p.T - p.T0)**4,
                 p.e * sig * p.A * (p.T**4 + p.T0**4)]
        return ans, wrong, {}


# ── Tier 2 — canonical gap-fill (numeric) ─────────────────────────────────────

class P10FindConductivity(_P10Table):
    """Tier 2 — canonical gap-fill (Fourier's law read backwards: k from a
    measured steady heat current)."""

    template = "tx_find_conductivity"; difficulty = "medium"; tags = ["transmission-of-heat", "conduction", "inverse"]
    NAMES = "k A L dT H"
    POOL = [(k, A, L, dT, _p10_dec(R(k) * R(A) * dT / L))
            for k in (100, 200, 250, 300, 400, 500) for A in ("0.01", "0.02", "0.05")
            for L in (1, 2, 4) for dT in (40, 60, 80, 100)]
    STEM = (r"A slab of thickness $<L>\,\text{m}$ and face area $<A>\,\text{m}^2$ carries a steady heat current "
            r"of $<H>\,\text{W}$ when its faces differ in temperature by $<dT>\,\text{K}$. The thermal "
            r"conductivity of its material is (in $\text{W m}^{-1}\text{K}^{-1}$)")
    CONCEPT = r"Steady conduction $H=\dfrac{kA\Delta T}{L}$ solved for $k=\dfrac{HL}{A\Delta T}$."
    STEPS = [("Rearrange", r"$k=\dfrac{HL}{A\Delta T}=\dfrac{<H>\cdot<L>}{<A>\cdot<dT>}$."),
             ("Value", r"$k=<ans>\,\text{W m}^{-1}\text{K}^{-1}$.")]

    def solve(self, p):
        return p.k, [p.H * p.A / (p.L * p.dT), p.H / (p.A * p.dT), p.H * p.L / p.dT], {}


class P10HeatTransferred(_P10Table):
    """Tier 2 — canonical gap-fill (total heat conducted in a time interval, Q = Ht)."""

    template = "tx_heat_transferred"; difficulty = "easy"; tags = ["transmission-of-heat", "conduction", "heat-time"]
    NAMES = "k A L dT tmin H"
    POOL = [(k, A, L, dT, tm, _p10_dec(R(k) * R(A) * dT / L))
            for k in (100, 200, 400) for A in ("0.01", "0.02") for L in (1, 2) for dT in (50, 80, 100)
            for tm in (10, 30, 60, 120)]
    STEM = (r"A slab of thickness $<L>\,\text{m}$ and face area $<A>\,\text{m}^2$ has conductivity "
            r"$<k>\,\text{W m}^{-1}\text{K}^{-1}$ and its faces are held $<dT>\,\text{K}$ apart. The total heat "
            r"conducted through it in $<tmin>\,\text{min}$ is (in J)")
    CONCEPT = r"First the steady current $H=kA\Delta T/L$, then $Q=Ht$ with $t$ converted to seconds."
    STEPS = [("Current", r"$H=\dfrac{<k>\cdot<A>\cdot<dT>}{<L>}=<H>\,\text{W}$."),
             ("Heat", r"$Q=Ht=<H>\cdot<tsec>=<ans>\,\text{J}$ (with $<tmin>$ min $=<tsec>$ s).")]

    def solve(self, p):
        tsec = p.tmin * 60
        return p.H * tsec, [p.H, p.H * p.tmin, p.H * p.tmin * 3600], {"tsec": tsec}


class P10ThermalResistance(_P10Table):
    """Tier 2 — canonical gap-fill (section 1: thermal resistance R = L/(kA))."""

    template = "tx_thermal_resistance"; difficulty = "easy"; tags = ["transmission-of-heat", "conduction", "resistance"]
    NAMES = "L k A"
    POOL = [(L, k, A) for L in (1, 2, 4, 5) for k in (100, 200, 250, 400, 500)
            for A in ("0.01", "0.02", "0.05", "0.1")
            if ((R(L) / (k * R(A))) * 100).q == 1]
    STEM = (r"A slab is $<L>\,\text{m}$ thick, has face area $<A>\,\text{m}^2$ and conductivity "
            r"$<k>\,\text{W m}^{-1}\text{K}^{-1}$. Its thermal resistance, defined by $\Delta T=HR$, is (in K/W)")
    CONCEPT = r"From $H=\dfrac{kA\Delta T}{L}$ the resistance is $R=\dfrac{L}{kA}$ (the thermal Ohm's law)."
    STEPS = [("Resistance", r"$R=\dfrac{L}{kA}=\dfrac{<L>}{<k>\cdot<A>}=<ans>\,\text{K/W}$.")]

    def solve(self, p):
        ans = p.L / (p.k * p.A)
        return ans, [p.k * p.A / p.L, p.L * p.k / p.A, p.A / (p.k * p.L)], {}


class P10ParallelCurrent(_P10Table):
    """Tier 2 — canonical gap-fill (two rods in parallel between the same two
    temperatures: currents add)."""

    template = "tx_parallel_current"; difficulty = "medium"; tags = ["transmission-of-heat", "conduction", "parallel"]
    NAMES = "k1 A1 L1 k2 A2 L2 dT"
    POOL = [(k1, A1, L1, k2, A2, L2, dT)
            for k1 in (100, 200, 400) for A1 in ("0.01", "0.02") for L1 in (1, 2)
            for k2 in (50, 100, 200) for A2 in ("0.01", "0.02", "0.05") for L2 in (1, 2, 4)
            for dT in (60, 80, 100)
            if ((k1 * R(A1) * dT / L1 + k2 * R(A2) * dT / L2) * 100).q == 1]
    STEM = (r"Two rods are joined between the same two reservoirs, so each has the temperature difference "
            r"$<dT>\,\text{K}$ across it. Rod 1 has conductivity $<k1>\,\text{W m}^{-1}\text{K}^{-1}$, area "
            r"$<A1>\,\text{m}^2$ and length $<L1>\,\text{m}$; rod 2 has conductivity "
            r"$<k2>\,\text{W m}^{-1}\text{K}^{-1}$, area $<A2>\,\text{m}^2$ and length $<L2>\,\text{m}$. The total "
            r"steady heat current taken from the hot reservoir is (in W)")
    CONCEPT = r"Parallel paths share the same $\Delta T$: currents add, $H=H_1+H_2$ with $H_i=k_iA_i\Delta T/L_i$."
    STEPS = [("Individual currents", r"$H_1=\dfrac{<k1>\cdot<A1>\cdot<dT>}{<L1>}=<H1>\,\text{W}$ and $H_2=\dfrac{<k2>\cdot<A2>\cdot<dT>}{<L2>}=<H2>\,\text{W}$."),
             ("Total", r"$H=H_1+H_2=<ans>\,\text{W}$.")]

    def solve(self, p):
        H1 = p.k1 * p.A1 * p.dT / p.L1; H2 = p.k2 * p.A2 * p.dT / p.L2
        series = p.dT / (p.L1 / (p.k1 * p.A1) + p.L2 / (p.k2 * p.A2))
        return H1 + H2, [series, H1, H2], {"H1": H1, "H2": H2}


class P10SeriesKeq(_P10Table):
    """Tier 2 — canonical gap-fill (equivalent conductivity: harmonic mean for
    equal-thickness series layers, arithmetic mean for parallel halves)."""

    template = "tx_series_keq"; difficulty = "medium"; tags = ["transmission-of-heat", "conduction", "equivalent-k"]
    NAMES = "k1 k2 mode"
    POOL = [(k1, k2, m) for k1 in (50, 100, 150, 200, 300, 400) for k2 in (50, 100, 150, 200, 300, 400)
            for m in ("series", "parallel") if k1 != k2
            and ((2 * k1 * k2 / R(k1 + k2)) * 100).q == 1 and (R(k1 + k2, 2) * 100).q == 1]
    CONCEPT = r"Series layers of equal thickness give the harmonic mean; parallel halves give the arithmetic mean."
    STEPS = [("Equivalent K", r"$K_{\text{eq}}=<keqexpr>=<ans>\,\text{W m}^{-1}\text{K}^{-1}$.")]

    def stem_text(self, p):
        if p.mode == "series":
            return (r"A composite slab consists of two layers of equal thickness, with conductivities "
                    r"$<k1>\,\text{W m}^{-1}\text{K}^{-1}$ and $<k2>\,\text{W m}^{-1}\text{K}^{-1}$ in series. The "
                    r"equivalent conductivity of the composite (for the same total thickness) is (in "
                    r"$\text{W m}^{-1}\text{K}^{-1}$)")
        return (r"A slab is made side by side of two materials, each filling half "
                r"the cross-section, with conductivities $<k1>\,\text{W m}^{-1}\text{K}^{-1}$ and "
                r"$<k2>\,\text{W m}^{-1}\text{K}^{-1}$ between the same two faces. The equivalent conductivity "
                r"of the slab is (in $\text{W m}^{-1}\text{K}^{-1}$)")

    def solve(self, p):
        harm = 2 * p.k1 * p.k2 / (p.k1 + p.k2)
        arith = (p.k1 + p.k2) / 2
        if p.mode == "series":
            return harm, [arith, p.k1 + p.k2, p.k1 * p.k2 / (p.k1 + p.k2)], {"l": 1, "keqexpr": r"\dfrac{2k_1k_2}{k_1+k_2}"}
        return arith, [harm, p.k1 + p.k2, p.k1 * p.k2 / (p.k1 + p.k2)], {"l": 1, "keqexpr": r"\dfrac{k_1+k_2}{2}"}


class P10NewtonAbsolute(_P10Table):
    """Tier 2 — canonical gap-fill (section 2: exact exponential form of
    Newton's cooling, absolute temperature with ambient present)."""

    template = "tx_newton_absolute"; difficulty = "medium"; tags = ["transmission-of-heat", "newton-cooling", "exponential"]
    NAMES = "T0 Ti tau n"
    POOL = [(T0, Ti, tau, n) for T0 in (20, 25, 30) for Ti in (70, 80, 90, 100, 110)
            for tau in (5, 10, 15) for n in (2, 3, 4)
            if ((T0 + R(Ti - T0, 2**n)) * 100).q == 1]
    STEM = (r"A body cools in surroundings at $<T0>^\circ\text{C}$; its excess temperature over the surroundings "
            r"halves every $<tau>\,\text{min}$. Starting at $<Ti>^\circ\text{C}$, its temperature after "
            r"$<tval>\,\text{min}$ is (in $^\circ\text{C}$)")
    CONCEPT = r"Excess temperature decays geometrically: $T-T_0=(T_i-T_0)\left(\tfrac12\right)^{t/\tau}$."
    STEPS = [("Excess", r"After $<n>$ half-lives the excess is $\dfrac{<Ti>-<T0>}{2^{<n>}}=<exc>^\circ\text{C}$."),
             ("Temperature", r"$T=<T0>+<exc>=<ans>^\circ\text{C}$.")]

    def solve(self, p):
        exc = (p.Ti - p.T0) / 2**p.n
        return p.T0 + exc, [exc, p.Ti / 2**p.n, p.T0 + (p.Ti - p.T0) / 2**(p.n - 1)], {"tval": p.tau * p.n, "exc": exc}


class P10NewtonRate(_P10Table):
    """Tier 2 — canonical gap-fill (section 2: instantaneous cooling rate,
    dT/dt = -b(T-T0), with b fitted from a measured first interval by the
    mean-excess approximation)."""

    template = "tx_newton_rate"; difficulty = "hard"; tags = ["transmission-of-heat", "newton-cooling", "rate"]
    NAMES = "T0 Ta Tb Tstar t1"
    POOL = [(T0, Ta, Tb, Ts, t1)
            for T0 in (20, 25, 30) for Ta in (80, 90, 100) for Tb in (60, 70, 80)
            for Ts in (50, 60, 70, 80) for t1 in (5, 8, 10, 20)
            if Ta > Tb > Ts > T0
            and ((R(Ta - Tb) / (t1 * (R(Ta + Tb, 2) - T0))) * 1000).q == 1
            and ((R(Ta - Tb) / (t1 * (R(Ta + Tb, 2) - T0))) * (Ts - T0) * 100).q == 1
            and (T0, Ta, Tb, t1) != (30, 80, 70, 5)]
    STEM = (r"A body cools in surroundings at $<T0>^\circ\text{C}$ obeying Newton's law "
            r"$\dfrac{\mathrm{d}T}{\mathrm{d}t}=-b(T-T_0)$. It cools from $<Ta>^\circ\text{C}$ to "
            r"$<Tb>^\circ\text{C}$ in $<t1>\,\text{min}$. Its instantaneous rate of cooling when it is at "
            r"$<Tstar>^\circ\text{C}$ is (in $^\circ\text{C}$/min); rates are reckoned at the mean excess temperature of each interval, so $b$ is fitted from the first interval's mean excess")
    CONCEPT = r"Fit $b$ from the first interval with the mean excess temperature, then rates are $b$ times the present excess."
    STEPS = [("Fit b", r"Mean excess in interval 1 is $\dfrac{<Ta>+<Tb>}{2}-<T0>=<m1>$; the average rate is $\dfrac{<Ta>-<Tb>}{<t1>}$, so $b=<bval>\,\text{min}^{-1}$."),
             ("Rate now", r"At $<Tstar>^\circ\text{C}$ the excess is $<exc>$, giving rate $<bval>\cdot<exc>=<ans>^\circ\text{C/min}$.")]

    def solve(self, p):
        m1 = (p.Ta + p.Tb) / 2 - p.T0
        b = (p.Ta - p.Tb) / (p.t1 * m1)
        exc = p.Tstar - p.T0
        return b * exc, [b * (p.Tb - p.T0), (p.Ta - p.Tb) / p.t1, 2 * b * exc], {"m1": m1, "bval": b, "exc": exc}


class P10StefanInverse(_P10Table):
    """Tier 2 — canonical gap-fill (Stefan–Boltzmann read backwards: emissivity
    from a measured radiated power)."""

    template = "tx_stefan_inverse"; difficulty = "medium"; tags = ["transmission-of-heat", "radiation", "emissivity"]
    NAMES = "e A T P"
    POOL = [(e, A, T, _p10_dec(R(e) * R(A) * T**4 * R(567, 10**10)))
            for e in ("0.25", "0.4", "0.5", "0.8", "0.9", "1") for A in ("0.5", "1", "2")
            for T in (300, 400, 500, 600)]
    STEM = (r"A body of area $<A>\,\text{m}^2$ at $<T>\,\text{K}$ radiates $<P>\,\text{W}$ into surroundings "
            r"at $0\,\text{K}$ ($\sigma=5.67\times10^{-8}\,\text{W m}^{-2}\text{K}^{-4}$). Its emissivity is")
    CONCEPT = r"From $P=e\sigma AT^4$, the emissivity is $e=\dfrac{P}{\sigma AT^4}$."
    STEPS = [("Emissivity", r"$e=\dfrac{<P>}{5.67\times10^{-8}\cdot<A>\cdot<T>^4}=<ans>$.")]

    def solve(self, p):
        return p.e, [p.e / 2, p.e**2, 1 - p.e], {}


class P10StefanCelsius(_P10Table):
    """Tier 2 — canonical gap-fill (Kelvin trap: Stefan–Boltzmann with the
    temperature quoted in degrees Celsius)."""

    template = "tx_stefan_celsius"; difficulty = "medium"; tags = ["transmission-of-heat", "radiation", "kelvin-trap"]
    NAMES = "t e A"
    POOL = [(t, e, A) for t in (27, 127, 227, 527, 1027) for e in ("1", "0.5", "0.8") for A in ("1", "2")
            if ((R(e) * R(A) * (t + 273)**4 * R(567, 10**10)) * 100).q == 1]
    STEM = (r"A blackened body of area $<A>\,\text{m}^2$ and emissivity $<e>$ is at $<t>^\circ\text{C}$ and "
            r"radiates into surroundings at $0\,\text{K}$. The power it radiates is (in W)")
    CONCEPT = r"Stefan–Boltzmann needs absolute temperature: convert $T=t+273$ before using $P=e\sigma AT^4$."
    STEPS = [("Convert", r"$T=<t>+273=<TK>\,\text{K}$."),
             ("Power", r"$P=<e>\cdot5.67\times10^{-8}\cdot<A>\cdot<TK>^4=<ans>\,\text{W}$.")]

    def solve(self, p):
        TK = p.t + 273
        ans = p.e * R(567, 10**10) * p.A * TK**4
        wrongc = p.e * R(567, 10**10) * p.A * p.t**4
        return ans, [wrongc, 2 * ans, ans / 2], {"TK": TK}


# ── Tier 2 — canonical gap-fill (concepts, graphs, statements) ────────────────

class P10KirchhoffConcept(_P10Table):
    """Tier 2 — canonical gap-fill (section 3: Kirchhoff's law — good absorbers
    are good emitters; the perfect black body has emissivity one)."""

    template = "tx_kirchhoff_concept"; difficulty = "easy"; tags = ["transmission-of-heat", "radiation", "kirchhoff", "concept"]
    NAMES = "ask gold o1 o2 o3 why"
    POOL = [
        ("A perfect black body has emissivity exactly",
         r"100\%", r"90\%", r"10\%", r"50\%",
         "A perfect black body absorbs and emits with emissivity one, the maximum possible."),
        ("Kirchhoff's law says that a surface which absorbs radiation strongly at a wavelength also",
         r"\text{emits strongly at that wavelength}", r"\text{emits weakly at that wavelength}",
         r"\text{reflects strongly at that wavelength}", r"\text{absorbs no radiation at that wavelength}",
         "At each wavelength emissivity equals absorptivity under thermal equilibrium."),
        ("A polished metal surface stays relatively cool in sunlight mainly because it",
         r"\text{absorbs and emits radiation poorly}", r"\text{has a low specific heat}", r"\text{has a very high conductivity}", r"\text{has a very small area}",
         "Polished metal has low absorptivity and hence (Kirchhoff) low emissivity."),
        ("Good absorbers of thermal radiation are generally",
         r"\text{good emitters of thermal radiation}", r"\text{poor emitters of thermal radiation}",
         r"\text{always white in colour}", r"\text{always hotter than their surroundings}",
         "Absorptivity and emissivity rise together, wavelength by wavelength."),
    ]
    STEM = r"<ask>"
    CONCEPT = r"Kirchhoff's law: at each wavelength, emissivity equals absorptivity."
    STEPS = [("Fact", r"<why>")]

    def solve(self, p):
        return p.gold, [], {}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, [gold, p.o1, p.o2, p.o3], [0])


class P10GraphShape(_P10Table):
    """Tier 2 — canonical gap-fill (expansion/radiation/cooling laws as
    straight lines, hyperbolas and exponentials)."""

    template = "tx_graph_shape"; difficulty = "medium"; tags = ["transmission-of-heat", "graph"]
    NAMES = "yy xx"
    SHAPES = {
        "origin": r"\text{a straight line through the origin}",
        "offset": r"\text{a straight line that does not pass through the origin}",
        "decay": r"\text{a curve that falls ever more slowly towards zero}",
        "steep": r"\text{a curve that rises ever more steeply}",
        "parabola": r"\text{a parabola opening upwards}",
    }
    FACTS = {
        ("the power radiated by a black body", "its absolute temperature"): ("steep", r"$P=\sigma AT^4$"),
        ("the power radiated by a black body", "the fourth power of its absolute temperature"): ("origin", r"$P=\sigma AT^4$ is linear in $T^4$"),
        ("the excess temperature of a cooling body", "the time"): ("decay", r"excess $\propto e^{-bt}$ under Newton's law"),
        ("the heat current through a rod", "the temperature difference across the rod"): ("origin", r"$H=\dfrac{kA}{L}\Delta T$"),
        ("the wavelength of maximum emission", "the absolute temperature"): ("decay", r"$\lambda_m=b/T$"),
        ("the heat current through a rod", "the length of the rod"): ("decay", r"$H=\dfrac{kA\Delta T}{L}$"),
    }
    POOL = list(FACTS)
    STEM = (r"For a fixed setup, every quantity that is not plotted stays fixed. The graph of "
            r"$\text{<yy>}$ (vertical axis) against $\text{<xx>}$ (horizontal axis) is")
    CONCEPT = r"The transmission laws are direct or inverse proportions, quartic in $T$, or exponential decays."
    STEPS = [("Relation between the plotted quantities", r"<rel>."), ("Shape", r"This relation gives $<ans>$.")]

    def solve(self, p):
        s, rel = self.FACTS[p.yy, p.xx]
        return self.SHAPES[s], [], {"rel": rel}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, [gold] + rng.sample([w for w in self.SHAPES.values() if w != gold], 3), [0])


class P10ConductionScaling(_P10Table):
    """Tier 2 — canonical gap-fill (section 1: how the steady current scales
    with k, A, ΔT and L)."""

    template = "tx_conduction_scaling"; difficulty = "medium"; tags = ["transmission-of-heat", "conduction", "scaling"]
    NAMES = "H1 fA fL fdT"
    POOL = [( _p10_dec(R(k) * R(A) * dT / L), fA, fL, fdT)
            for k in (100, 200, 400) for A in ("0.01", "0.02") for L in (1, 2) for dT in (50, 100)
            for fA in ("2", "3", "0.5", "0.25") for fL in ("2", "3", "0.5") for fdT in ("2", "0.5", "3")
            if ((R(k) * R(A) * dT / L) * R(fA) * R(fdT) / R(fL) * 100).q == 1
            and R(fA) * R(fdT) / R(fL) != 1]
    STEM = (r"A rod of a given material carries a steady heat current of $<H1>\,\text{W}$. A second rod of the "
            r"same material has its cross-sectional area multiplied by $<fA>$, its length multiplied by $<fL>$ "
            r"and its end-to-end temperature difference multiplied by $<fdT>$ (all else unchanged). Its steady "
            r"heat current is (in W)")
    CONCEPT = r"$H=\dfrac{kA\Delta T}{L}$: the current scales with area and temperature difference, and inversely with length."
    STEPS = [("Scaling", r"$H_2=H_1\cdot\dfrac{<fA>\cdot<fdT>}{<fL>}=<ans>\,\text{W}$.")]

    def solve(self, p):
        return p.H1 * p.fA * p.fdT / p.fL, [p.H1 * p.fA * p.fL * p.fdT, p.H1 * p.fA / p.fL, p.H1 * p.fA * p.fdT], {}


_P10_TRUE = [
    ("In the steady state the heat current is the same at every cross-section of a joined rod", "no heat accumulates anywhere in steady flow"),
    ("The thermal resistance of a rod increases with its length", r"$R=L/kA$"),
    ("A good absorber of radiation is also a good emitter at the same wavelength", "Kirchhoff's law equates absorptivity and emissivity"),
    ("The peak emission wavelength decreases as the temperature rises", r"$\lambda_m=b/T$"),
    ("Radiated power is proportional to the fourth power of absolute temperature", r"$P=e\sigma AT^4$"),
    ("Equal-thickness series slabs have the harmonic mean as equivalent conductivity", r"$K_{eq}=2K_1K_2/(K_1+K_2)$"),
]
_P10_FALSE = [
    ("Thermal conductivity depends mainly on the length of the rod", "it is a material property"),
    ("The heat current through a rod is directly proportional to its length", r"$H\propto 1/L$"),
    ("A perfect reflector is a strong emitter of thermal radiation", "low absorptivity means low emissivity"),
    ("The peak wavelength is proportional to absolute temperature", r"$\lambda_m\propto 1/T$"),
    ("Doubling the absolute temperature doubles the radiated power", r"$P\propto T^4$: the factor is 16"),
    ("In series slabs the temperature drop is the same across each slab whatever their conductivities", r"$\Delta T_i\propto 1/k_i$ for equal thickness"),
]


class P10StatementPair(_P10Table):
    """Tier 2 — canonical gap-fill (unit pack sections 1-3 facts and traps as
    statement pairs)."""

    template = "tx_statement_pair"; difficulty = "medium"; tags = ["transmission-of-heat", "concept", "statements"]
    WORDS = [r"\text{Both I and II are true}", r"\text{I is true but II is false}", r"\text{I is false but II is true}", r"\text{Both I and II are false}"]
    STEM = r"Statement I: $\text{<s1>}$. Statement II: $\text{<s2>}$. Choose the correct option."

    def make(self, rng: SeededRNG):
        while True:
            t1, t2 = rng.choice([(1, 1), (1, 0), (0, 1), (0, 0)])
            s1, s2 = rng.choice(_P10_TRUE if t1 else _P10_FALSE), rng.choice(_P10_TRUE if t2 else _P10_FALSE)
            if s1 != s2:
                break
        gold = 2 * (1 - t1) + (1 - t2)
        options, correct = build_options_text(rng, self.WORDS, [gold])
        body = [("Statement I", t1, s1), ("Statement II", t2, s2)]
        return {
            "stem": _p10_fill(self.STEM, {"s1": s1[0], "s2": s2[0]}), "options": options, "correct_letters": correct,
            "solution": {
                "conceptSummary": "Judge each statement separately.",
                "steps": [{"stepNumber": i, "title": n, "bodyLatex": f"{'True' if t else 'False'}: {s[1]}."}
                          for i, (n, t, s) in enumerate(body, start=1)],
                "verification_note": f"fact table: ({t1}, {t2}).",
            },
            "dedup_key": tuple(sorted((s1[0], s2[0]))),
        }


class P10AssertionReason(_P10Table):
    """Tier 2 — canonical gap-fill (unit pack sections 1-3: assertion-reason
    pairs on conduction, cooling and radiation)."""

    template = "tx_assertion_reason"; difficulty = "medium"; tags = ["transmission-of-heat", "concept", "assertion-reason"]
    NAMES = "A R code why"
    WORDS = {"E": r"\text{A and R are true; R explains A}", "N": r"\text{A and R are true; R does not explain A}",
             "TF": r"\text{A is true but R is false}", "FT": r"\text{A is false but R is true}"}
    POOL = [
        ("A body cools faster the larger its excess temperature above the surroundings",
         "Newton's law makes the cooling rate proportional to the excess temperature", "E",
         "The rate is $b(T-T_0)$, so a larger excess means faster cooling."),
        ("Two slabs in series carry the same steady heat current at every section",
         "In steady state no heat accumulates anywhere, so the current is the same throughout", "E",
         "Whatever enters a slice must leave it; otherwise its temperature would change."),
        ("A black body at higher temperature peaks at a shorter wavelength",
         "Wien's law makes the peak wavelength inversely proportional to absolute temperature", "E",
         r"$\lambda_m=b/T$: hotter bodies peak further into the blue/ultraviolet."),
        ("A polished surface is a poor absorber and therefore also a poor emitter",
         "Kirchhoff's law equates emissivity and absorptivity at each wavelength", "E",
         "Low absorptivity forces low emissivity at the same wavelength."),
        ("In series slabs of equal thickness the temperature drops are in the inverse ratio of the conductivities",
         "The same current flows through both slabs",
         "E", "With $H=kA\\Delta T/L$ common and $A$, $L$ equal, $\\Delta T\\propto 1/k$."),
        ("Doubling the absolute temperature of a black body doubles its radiated power",
         "Radiated power varies as the fourth power of absolute temperature", "FT",
         "The factor is $2^4=16$, not 2, so the assertion is false."),
        ("The thermal conductivity of copper rises when the rod is made longer",
         "Conductivity depends on the material and its temperature, not on the rod's dimensions", "FT",
         "Length changes the current, never the conductivity itself."),
        ("The steady heat current through a rod does not depend on its cross-sectional area",
         "From Fourier's law the heat current is directly proportional to the cross-sectional area", "FT",
         "Fourier's law gives $H\\propto A$ for fixed $k$, $\\Delta T$ and $L$, so the assertion is false and the reason is true."),
        ("A good absorber of radiation is a good emitter of radiation",
         "Thermal conductivity is a property of the material", "N",
         "Both statements are true, but they belong to different laws."),
    ]
    STEM = r"Assertion (A): $\text{<A>}$. Reason (R): $\text{<R>}$. Choose the correct option."
    CONCEPT = r"Judge A and R separately, then ask whether R is the reason for A."
    STEPS = [("Verdict", r"<why>")]

    def solve(self, p):
        return self.WORDS[p.code], [], {}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, [gold] + [w for w in self.WORDS.values() if w != gold], [0])
