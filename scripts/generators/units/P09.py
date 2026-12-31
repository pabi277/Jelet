"""P09 · Thermal Expansion of Solids — SymPy-verified procedural generators.

Linear / area / volume expansion (beta≈2α, gamma≈3α) and pendulum-clock error from
length change. All coefficients use exact rational forms so answers are clean fractions.
"""
from __future__ import annotations
import re
from types import SimpleNamespace
import sympy as sp
from ..base import (BaseGenerator, SeededRNG, build_options,
                    build_options_text, latex_expr)


class P09Linear(BaseGenerator):
    unit_id = "P09"; subject_id = "PHYS"; template = "linear_expansion"
    difficulty = "easy"; tags = ["thermal-expansion", "linear"]

    def make(self, rng: SeededRNG):
        p = sp.Integer(rng.choice([11, 12, 13]))        # alpha = p x 10^-6 /K
        L0 = sp.Integer(rng.choice([100, 200, 300]))    # cm
        dT = sp.Integer(rng.choice([20, 30, 50]))       # K
        alpha = sp.Rational(p, 10**6)
        dL = sp.simplify(alpha * L0 * dT)               # cm
        values = [dL, 2 * dL, dL / 2, 3 * dL]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A rod of length $L_0={L0}\\,\\text{{cm}}$ is heated by $\\Delta T={dT}\\,\\text{{K}}$. If its coefficient of "
                f"linear expansion is $\\alpha = {p}\\times 10^{{-6}}\\,\\text{{K}}^{{-1}}$, the increase in length "
                f"(in cm) is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Linear expansion: $\\Delta L = \\alpha L_0 \\Delta T$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the formula", "bodyLatex": f"$\\Delta L = {latex_expr(alpha)}\\cdot {L0} \\cdot {dT} = {latex_expr(dL)}\\,\\text{{cm}}$."},
                ],
                "verification_note": f"sympy: dL = alpha*L0*dT = {dL} cm.",
            },
        }


class P09Area(BaseGenerator):
    unit_id = "P09"; subject_id = "PHYS"; template = "area_expansion"
    difficulty = "medium"; tags = ["thermal-expansion", "area"]

    def make(self, rng: SeededRNG):
        p = sp.Integer(rng.choice([11, 12, 13]))
        A0 = sp.Integer(rng.choice([100, 200]))
        dT = sp.Integer(rng.choice([20, 40, 50]))
        alpha = sp.Rational(p, 10**6)
        dA = sp.simplify(2 * alpha * A0 * dT)
        values = [dA, alpha * A0 * dT, 3 * alpha * A0 * dT, 2 * dA]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A metal sheet of area $A_0={A0}\\,\\text{{cm}}^2$ is heated by $\\Delta T={dT}\\,\\text{{K}}$ with "
                f"$\\alpha = {p}\\times 10^{{-6}}\\,\\text{{K}}^{{-1}}$. Its increase in area, $\\Delta A \\approx 2\\alpha A_0 \\Delta T$, is (in cm²)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Area expansion coefficient $\\beta \\approx 2\\alpha$, so $\\Delta A = 2\\alpha A_0 \\Delta T$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the formula", "bodyLatex": f"$\\Delta A = 2\\cdot{latex_expr(alpha)}\\cdot{A0}\\cdot{dT} = {latex_expr(dA)}\\,\\text{{cm}}^2$."},
                ],
                "verification_note": f"sympy: dA = 2*alpha*A0*dT = {dA}.",
            },
        }


class P09Volume(BaseGenerator):
    unit_id = "P09"; subject_id = "PHYS"; template = "volume_expansion"
    difficulty = "medium"; tags = ["thermal-expansion", "volume"]

    def make(self, rng: SeededRNG):
        p = sp.Integer(rng.choice([11, 12, 13]))
        V0 = sp.Integer(rng.choice([100, 200]))
        dT = sp.Integer(rng.choice([20, 40, 50]))
        alpha = sp.Rational(p, 10**6)
        dV = sp.simplify(3 * alpha * V0 * dT)
        values = [dV, alpha * V0 * dT, 2 * alpha * V0 * dT, dV / 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A solid block of volume $V_0={V0}\\,\\text{{cm}}^3$ is heated by $\\Delta T={dT}\\,\\text{{K}}$ with "
                f"$\\alpha = {p}\\times 10^{{-6}}\\,\\text{{K}}^{{-1}}$. Its increase in volume, $\\Delta V \\approx 3\\alpha V_0 \\Delta T$, is (in cm³)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Volume expansion coefficient $\\gamma \\approx 3\\alpha$, so $\\Delta V = 3\\alpha V_0 \\Delta T$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the formula", "bodyLatex": f"$\\Delta V = 3\\cdot{latex_expr(alpha)}\\cdot{V0}\\cdot{dT} = {latex_expr(dV)}\\,\\text{{cm}}^3$."},
                ],
                "verification_note": f"sympy: dV = 3*alpha*V0*dT = {dV}.",
            },
        }


class P09PendulumError(BaseGenerator):
    unit_id = "P09"; subject_id = "PHYS"; template = "pendulum_error"
    difficulty = "hard"; tags = ["thermal-expansion", "pendulum", "clock-error"]

    def make(self, rng: SeededRNG):
        p = sp.Integer(rng.choice([11, 12, 13, 14]))
        dT = sp.Integer(rng.choice([10, 20, 40]))
        alpha = sp.Rational(p, 10**6)
        frac = sp.simplify(alpha * dT / 2)         # fractional change in time period T
        values = [frac, alpha * dT, 2 * alpha * dT, alpha * dT / 4]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A pendulum clock's rod has $\\alpha = {p}\\times 10^{{-6}}\\,\\text{{K}}^{{-1}}$. If the temperature rises by "
                f"$\\Delta T={dT}\\,\\text{{K}}$, the fractional change in its time period "
                f"$(\\Delta T_{{\\text{{period}}}}/T \\approx \\tfrac{1}{2}\\alpha\\Delta T)$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$T \\propto \\sqrt{L}$, so $\\Delta T/T = \\tfrac12 \\Delta L/L = \\tfrac12 \\alpha \\Delta T$.",
                "steps": [
                    {"stepNumber": 1, "title": "Length change", "bodyLatex": f"$\\dfrac{{\\Delta L}}{{L}} = \\alpha \\Delta T = {latex_expr(alpha)}\\cdot{dT}$."},
                    {"stepNumber": 2, "title": "Period change", "bodyLatex": f"$\\dfrac{{\\Delta T_{{p}}}}{{T}} = \\tfrac{{1}}{{2}}\\alpha \\Delta T = {latex_expr(frac)}$."},
                ],
                "verification_note": f"sympy: frac = alpha*dT/2 = {frac}.",
            },
        }


# ─────────────────────────────────────────────────────────────────────────────
# Phase 20 — exact-four Thermal Expansion templates.
# A template is a parameter table (NAMES / POOL), a stem and solution text with
# <name> slots, and solve(p), which returns (key, wrong answers, extra slots).
# ─────────────────────────────────────────────────────────────────────────────
R = sp.Rational
_SLOT = re.compile(r"<(\w+)>")


def _p09_num(x):
    """Printed table entry -> exact number; words stay words."""
    try:
        return R(x)
    except (TypeError, ValueError):
        return x


def _p09_dec(x):
    """Exact decimal text of a terminating rational (no float arithmetic)."""
    x = R(x)
    for k in range(7):
        n = x * 10**k
        if n.q == 1:
            s = str(n.p).rjust(k + 1, "0")
            return s if k == 0 else s[:-k] + "." + s[-k:]
    raise ValueError(f"not a short decimal: {x}")


def _p09_fill(text, slots):
    def put(m):
        v = slots[m.group(1)]
        return latex_expr(v) if isinstance(v, sp.Basic) else str(v)
    return _SLOT.sub(put, text)


def _p09_options(rng, gold, wrong):
    """Key plus three wrong values. The number of options below the key is drawn
    at random, so the size rank of the key carries no information. The wrong
    answers of the template come first; simple multiples of the key fill gaps."""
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
        if x.is_Rational and 100 % x.q:   # options print with at most two decimals
            continue
        seen.append(x)
        (low if x < gold else high).append(x)
    k = rng.choice([0, 1, 1, 2, 2, 3])
    chosen = low[:k] + high[:3 - k]
    if len(chosen) < 3:   # top up from the other side: always exactly three distractors
        rest = [x for x in high[3 - k:] + low[k:] if x not in chosen]
        chosen += rest[:3 - len(chosen)]
    if len(chosen) != 3:
        raise AssertionError("_p09_options: fewer than three distractors")
    return build_options(rng, [gold] + chosen, [0])


class _P09Table(BaseGenerator):
    """Common make() of the table-driven templates."""

    unit_id = "P09"; subject_id = "PHYS"
    NAMES = ""; POOL = (); STEM = ""; CONCEPT = ""; STEPS = ()

    def stem_text(self, p):
        return self.STEM

    def solve(self, p):
        raise NotImplementedError

    def options(self, rng, p, gold, wrong):
        return _p09_options(rng, gold, wrong)

    def make(self, rng: SeededRNG):
        row = rng.choice(self.POOL)
        shown = dict(zip(self.NAMES.split(), row))
        p = SimpleNamespace(**{k: _p09_num(v) for k, v in shown.items()})
        gold, wrong, extra = self.solve(p)
        options, correct = self.options(rng, p, gold, wrong)
        slots = {**shown, "ans": gold, **extra}
        return {
            "stem": _p09_fill(self.stem_text(p), slots),
            "options": options, "correct_letters": correct,
            "solution": {
                "conceptSummary": _p09_fill(self.CONCEPT, slots),
                "steps": [{"stepNumber": i, "title": t, "bodyLatex": _p09_fill(b, slots)}
                          for i, (t, b) in enumerate(self.STEPS, start=1)],
                "verification_note": _p09_fill("sympy: <ans>.", {"ans": str(gold)}),
            },
            "dedup_key": row,
        }


# ── Real and apparent expansion of liquids ───────────────────────────────────

class P09FlaskMercury(_P09Table):
    """Tier 1 — PYQ-backed (JELET 2022 q054: the air space in a mercury flask
    keeps its volume at every temperature)."""

    template = "thm_flask_mercury"; difficulty = "hard"; tags = ["thermal-expansion", "apparent"]
    NAMES = "V pg pr"
    POOL = [(V, pg, pr) for V in (500, 600, 800, 1000, 1200, 1500) for pg in (6, 7, 8, 9, 10, 12)
            for pr in (90, 108, 120, 144, 150, 160, 180, 200)
            if (3 * pg * V) % pr == 0 and 3 * pg < pr and (V, pg, pr) != (1000, 9, 180)]
    STEM = (r"A glass flask of capacity $<V>\,\text{cm}^3$ holds some mercury, with an air space above it. "
            r"However the temperature varies, the air space always keeps the same volume. The coefficient "
            r"of linear expansion of the glass is $<pg>\times10^{-6}\,\text{K}^{-1}$ and the coefficient of real "
            r"expansion of mercury is $<pr>\times10^{-6}\,\text{K}^{-1}$. The volume of mercury in the flask is "
            r"(in $\text{cm}^3$)")
    CONCEPT = r"The air space keeps its volume, so the mercury expands exactly as much as the flask: $V_m\gamma_m=V(3\alpha_g)$."
    STEPS = [("Flask expansion", r"$V\cdot3\alpha_g=<V>\cdot3\cdot<pg>\times10^{-6}=<fe>\times10^{-6}\,\text{cm}^3$ per kelvin."),
             ("Volume of mercury", r"$V_m=\dfrac{<fe>}{<pr>}=<ans>\,\text{cm}^3$.")]

    def solve(self, p):
        vl = 3 * p.pg * p.V / p.pr
        return vl, [p.V - vl, p.V * p.pg / p.pr, 2 * vl, vl / 2], {"fe": 3 * p.pg * p.V}


class P09WallStress(_P09Table):
    """Tier 1 — PYQ-backed (JELET 2022 q065: a rod between fixed walls with a
    small gap develops stress only from the expansion beyond the gap)."""

    template = "thm_wall_stress"; difficulty = "hard"; tags = ["thermal-expansion", "stress"]
    NAMES = "L0 sep p e dT"
    POOL = [(L0, L0 + gap, p, e, dT) for L0 in (500, 1000, 1500, 2000) for gap in (1, 2, 3)
            for p in (12, 17, 19, 20, 24, 25, 30) for dT in (20, 25, 30, 40, 50) for e in (1, 2)
            if (gap * 10**6) % L0 == 0 and p * dT * L0 > gap * 10**6]
    STEM = (r"Two rigid walls stand $<sep>\,\text{mm}$ apart. At the starting temperature a metal rod of "
            r"natural length $<L0>\,\text{mm}$, with coefficient of linear expansion "
            r"$\alpha=<p>\times10^{-6}\,\text{K}^{-1}$ and Young's modulus $<e>\times10^{11}\,\text{Pa}$, fits "
            r"exactly between the walls. The temperature is then raised by $<dT>\,\text{K}$ while the walls "
            r"stay fixed. The compressive stress developed in the rod is (in Pa)")
    CONCEPT = r"Only the expansion beyond the initial gap is prevented: the compressive strain is $\alpha\Delta T-\dfrac{gap}{L_0}$, and the stress is $E$ times this strain."
    STEPS = [("Free expansion", r"$\alpha\Delta T=<p>\times10^{-6}\cdot<dT>=<free>\times10^{-6}$."),
             ("Gap strain", r"$\dfrac{<sep>-<L0>}{<L0>}=<gm>\times10^{-6}$."),
             ("Stress", r"$\sigma=<e>\times10^{11}\cdot(<free>-<gm>)\times10^{-6}=<ans>\,\text{Pa}$.")]

    def solve(self, p):
        free = p.p * p.dT
        gm = (p.sep - p.L0) * 10**6 / p.L0
        ans = p.e * 10**11 * (free - gm) / 10**6
        return ans, [p.e * 10**11 * free / 10**6, p.e * 10**11 * gm / 10**6,
                     p.e * 10**11 * (free + gm) / 10**6, ans / 2], {"free": free, "gm": gm}


class P09ApparentCoeff(_P09Table):
    """Tier 1 — PYQ-backed (JELET 2024 q048: the apparent coefficient is the
    real coefficient minus the vessel expansion; WBJEE 2025 Physics Q34 uses
    the same relation numerically)."""

    template = "thm_apparent_coeff"; difficulty = "medium"; tags = ["thermal-expansion", "apparent"]
    NAMES = "pr pv"
    POOL = [(pr, pv) for pv in (6, 9, 12, 15, 18, 21, 25)
            for pr in (60, 90, 120, 150, 180, 210, 240) if pr - 3 * pv > 0]
    STEM = (r"A liquid has coefficient of real expansion $<pr>\times10^{-6}\,\text{K}^{-1}$. It is heated in a "
            r"vessel whose material has coefficient of linear expansion $<pv>\times10^{-6}\,\text{K}^{-1}$. The "
            r"coefficient of apparent expansion of the liquid is (in units of $10^{-6}\,\text{K}^{-1}$)")
    CONCEPT = r"The vessel grows too, so the liquid only appears to expand by $\gamma^a=\gamma-3\alpha_{\text{vessel}}$."
    STEPS = [("Apparent coefficient", r"$\gamma^a=<pr>-3\cdot<pv>=<ans>$.")]

    def solve(self, p):
        ans = p.pr - 3 * p.pv
        return ans, [p.pr + 3 * p.pv, p.pr + p.pv, p.pr - p.pv, p.pr], {}


class P09ApparentVesselAlpha(_P09Table):
    """Tier 1 — PYQ-backed (WBJEE 2025 Physics Q34: the same liquid in copper
    and silver vessels; the second vessel coefficient follows from the two
    apparent coefficients)."""

    template = "thm_apparent_vessel_alpha"; difficulty = "hard"; tags = ["thermal-expansion", "apparent"]
    NAMES = "px cx cy"
    POOL = [(px, gr - 3 * px, gr - 3 * py) for gr in (120, 150, 180, 210)
            for px in (9, 12, 18, 25) for py in (6, 15, 21, 30)
            if gr - 3 * px > 0 and gr - 3 * py > 0 and px != py]
    STEM = (r"The same liquid shows a coefficient of apparent expansion $<cx>\times10^{-6}\,\text{K}^{-1}$ in a "
            r"vessel of material X, whose coefficient of linear expansion is $<px>\times10^{-6}\,\text{K}^{-1}$. "
            r"In a vessel of material Y the apparent coefficient is $<cy>\times10^{-6}\,\text{K}^{-1}$. The "
            r"coefficient of linear expansion of Y is (in units of $10^{-6}\,\text{K}^{-1}$)")
    CONCEPT = r"The real coefficient is the same in both vessels: $\gamma=\gamma^a_X+3\alpha_X=\gamma^a_Y+3\alpha_Y$."
    STEPS = [("Real coefficient", r"$\gamma=<cx>+3\cdot<px>=<gr>\times10^{-6}\,\text{K}^{-1}$."),
             ("Expansion of Y", r"$3\alpha_Y=<gr>-<cy>=<three>$, so $\alpha_Y=<ans>$.")]

    def solve(self, p):
        gr = p.cx + 3 * p.px
        ans = (gr - p.cy) / 3
        return ans, [(p.cy + 3 * p.px - p.cx) / 3, (p.cx - p.cy) / 3,
                     (p.cx + 3 * p.px + p.cy) / 3, ans + p.px], {"gr": gr, "three": gr - p.cy}


class P09OverflowVolume(_P09Table):
    """Tier 2 — canonical gap-fill (unit pack section 3: overflow from a
    brim-full vessel is governed by the apparent coefficient)."""

    template = "thm_overflow_volume"; difficulty = "medium"; tags = ["thermal-expansion", "apparent"]
    NAMES = "V pr pv dT"
    POOL = [(V, pr, pv, dT) for V in (200, 400, 500, 1000, 2000) for pr in (120, 150, 180, 210)
            for pv in (9, 12, 18, 25) for dT in (10, 20, 25, 40, 50)
            if pr - 3 * pv > 0 and (V * (pr - 3 * pv) * dT) % 10000 == 0]
    STEM = (r"A vessel of capacity $<V>\,\text{cm}^3$ is filled to the brim with a liquid. The liquid has "
            r"coefficient of real expansion $<pr>\times10^{-6}\,\text{K}^{-1}$ and the vessel material has "
            r"coefficient of linear expansion $<pv>\times10^{-6}\,\text{K}^{-1}$. On heating by $<dT>\,\text{K}$, "
            r"the volume of liquid that overflows is (in $\text{cm}^3$)")
    CONCEPT = r"Only the apparent expansion spills out: $\Delta V=V\gamma^a\Delta T$ with $\gamma^a=\gamma-3\alpha_{\text{vessel}}$."
    STEPS = [("Apparent coefficient", r"$\gamma^a=(<pr>-3\cdot<pv>)\times10^{-6}=<pa>\times10^{-6}\,\text{K}^{-1}$."),
             ("Overflow", r"$\Delta V=<V>\cdot<pa>\times10^{-6}\cdot<dT>=<ans>\,\text{cm}^3$.")]

    def solve(self, p):
        pa = p.pr - 3 * p.pv
        ans = p.V * pa * p.dT / 10**6
        return ans, [p.V * p.pr * p.dT / 10**6, p.V * (p.pr + 3 * p.pv) * p.dT / 10**6,
                     p.V * 3 * p.pv * p.dT / 10**6, ans / 2], {"pa": pa}


# ── Lengths, holes, areas and volumes ────────────────────────────────────────

class P09CompositeRod(_P09Table):
    """Tier 1 — PYQ-backed (JEE Main 2026 P09-JEE-001: two rods joined to a
    composite rod, heated and measured again)."""

    template = "thm_composite_rod"; difficulty = "medium"; tags = ["thermal-expansion", "linear"]
    NAMES = "L1 p1 L2 p2 T1 T2"
    POOL = [(L1, p1, L2, p2, T1, T1 + dT)
            for (L1, L2) in ((60, 60), (40, 80), (50, 70), (30, 90), (80, 40), (100, 50), (50, 50), (100, 100))
            for (p1, p2) in ((24, 12), (19, 12), (23, 11), (26, 13), (12, 24), (18, 9))
            for T1 in (20, 27, 30) for dT in (40, 50, 60, 70, 80)
            if ((L1 * p1 + L2 * p2) * dT) % 10000 == 0]
    STEM = (r"Two rods are joined end to end. The first rod has length $<L1>\,\text{cm}$ and coefficient of linear "
            r"expansion $<p1>\times10^{-6}\,\text{K}^{-1}$; the second rod has length $<L2>\,\text{cm}$ and "
            r"coefficient $<p2>\times10^{-6}\,\text{K}^{-1}$. The composite rod is at $<T1>^\circ\text{C}$ and is "
            r"heated to $<T2>^\circ\text{C}$. Its total length then is (in cm)")
    CONCEPT = r"Each part expands by its own $\alpha L\Delta T$; the total increase is the sum of the two increases."
    STEPS = [("Temperature rise", r"$\Delta T=<T2>-<T1>=<dT>\,\text{K}$."),
             ("Total increase", r"$\Delta L=(<L1>\cdot<p1>+<L2>\cdot<p2>)\times10^{-6}\cdot<dT>=<dL>\,\text{cm}$."),
             ("Final length", r"$<L1>+<L2>+<dL>=<ans>\,\text{cm}$.")]

    def solve(self, p):
        dT = p.T2 - p.T1
        dL = (p.L1 * p.p1 + p.L2 * p.p2) * dT / 10**6
        swap = (p.L1 * p.p2 + p.L2 * p.p1) * dT / 10**6
        return p.L1 + p.L2 + dL, [p.L1 + p.L2, p.L1 + p.L2 + swap,
                                  p.L1 + p.L2 + 2 * dL, p.L1 + p.L2 + dL / 2], {"dT": dT, "dL": dL}


class P09HoleDiameter(_P09Table):
    """Tier 1 — PYQ-backed (JEE Main 2023 P09-JEE-014: diameter of a drilled
    hole on heating; also the unit-pack photographic-enlargement trap)."""

    template = "thm_hole_diameter"; difficulty = "medium"; tags = ["thermal-expansion", "hole"]
    NAMES = "D p T1 T2"
    POOL = [(D, p, T1, T1 + dT) for D in (4, 5, 6, 8, 10) for p in (12, 16, 18, 19, 24)
            for T1 in (20, 27, 30) for dT in (50, 100, 120, 150, 200) if (D * p * dT) % 1000 == 0]
    STEM = (r"A circular hole is drilled in a metal sheet. At $<T1>^\circ\text{C}$ its diameter is "
            r"$<D>\,\text{cm}$. The sheet is heated to $<T2>^\circ\text{C}$. If the coefficient of linear "
            r"expansion of the metal is $<p>\times10^{-6}\,\text{K}^{-1}$, the increase in the diameter of the "
            r"hole is (in units of $10^{-3}\,\text{cm}$)")
    CONCEPT = r"A hole expands exactly like the material around it: $\Delta D=D\alpha\Delta T$."
    STEPS = [("Temperature rise", r"$\Delta T=<T2>-<T1>=<dT>\,\text{K}$."),
             ("Increase", r"$\Delta D=<D>\cdot<p>\times10^{-6}\cdot<dT>=<ans>\times10^{-3}\,\text{cm}$.")]

    def solve(self, p):
        dT = p.T2 - p.T1
        ans = p.D * p.p * dT / 1000
        return ans, [2 * ans, ans / 2, 3 * ans], {"dT": dT}


class P09CubeVolume(_P09Table):
    """Tier 1 — PYQ-backed (JEE Main 2022 P09-JEE-018: a cube of total surface
    area 24 m^2 heated by 10 degrees; the volume increase follows from the side)."""

    template = "thm_cube_volume"; difficulty = "medium"; tags = ["thermal-expansion", "volume"]
    NAMES = "S p dT"
    POOL = [(S, p, dT) for S in (6, 24, 54) for p in (17, 19, 23, 24, 26) for dT in (10, 20, 30)]
    STEM = (r"A solid metallic cube has total surface area $<S>\,\text{m}^2$. It is uniformly heated so that its "
            r"temperature rises by $<dT>\,\text{K}$. If $\alpha=<p>\times10^{-6}\,\text{K}^{-1}$, the increase in "
            r"its volume is (in $\text{cm}^3$)")
    CONCEPT = r"From $6l^2$ get the side $l$; then $\Delta V=3\alpha V\Delta T$ with $V=l^3$."
    STEPS = [("Side and volume", r"$6l^2=<S>$ gives $l=<side>\,\text{m}$ and $V=<vol>\,\text{m}^3$."),
             ("Volume increase", r"$\Delta V=3\cdot<p>\times10^{-6}\cdot<dT>\cdot<vol>=<ansm>\,\text{m}^3=<ans>\,\text{cm}^3$.")]

    def solve(self, p):
        side = sp.sqrt(p.S / 6)
        vol = side**3
        ans = 3 * p.p * vol * p.dT           # cm^3: the 10^-6 and m^3 -> cm^3 factors cancel
        return ans, [p.p * vol * p.dT, 2 * p.p * vol * p.dT, 3 * p.p * p.S * p.dT, ans / 3], \
            {"side": side, "vol": vol, "ansm": ans / 10**6}


class P09RingFit(_P09Table):
    """Tier 1 — PYQ-backed (JEE Main 2022 P09-JEE-021: a gold ring heated so
    that it just fits over a slightly wider wooden bangle)."""

    template = "thm_ring_fit"; difficulty = "hard"; tags = ["thermal-expansion", "hole"]
    NAMES = "metal d D diff p T0"
    POOL = [(m, d, _p09_dec(R(d) + R(df, 1000)), df, p, T0)
            for (m, p) in (("gold", 20), ("steel", 12), ("copper", 17), ("silver", 19), ("iron", 12))
            for d in ("6.250", "5.000", "8.000", "4.000", "10.000")
            for df in (8, 10, 11, 12, 15, 16, 20, 24, 25)
            for T0 in (20, 25, 27, 30)
            if (R(df * 1000) / (R(d) * p)).q == 1 and 20 <= R(df * 1000) / (R(d) * p) <= 250]
    STEM = (r"A <metal> ring must be slipped over a wooden bangle. At $<T0>^\circ\text{C}$ the ring's inner "
            r"diameter is $<d>\,\text{cm}$ and the bangle's diameter is $<D>\,\text{cm}$. With "
            r"$\alpha=<p>\times10^{-6}\,\text{K}^{-1}$ for the ring, the temperature to which the ring must be "
            r"heated so that it just fits over the bangle is (in $^\circ\text{C}$)")
    CONCEPT = r"The inner diameter (a hole) must grow by the difference of the diameters: $\Delta D=D\alpha\Delta T$ gives the heating needed; then add the starting temperature."
    STEPS = [("Diameter increase needed", r"$\Delta D=<D>-<d>=<diff>\times10^{-3}\,\text{cm}$."),
             ("Temperature rise", r"$\Delta T=\dfrac{<diff>\times10^{-3}}{<d>\cdot<p>\times10^{-6}}=<dT>\,\text{K}$."),
             ("Heating temperature", r"$T=<T0>+<dT>=<ans>^\circ\text{C}$.")]

    def solve(self, p):
        dT = (p.D - p.d) * 10**6 / (p.d * p.p)
        return p.T0 + dT, [p.T0 + dT / 2, dT, p.T0 + 2 * dT], {"dT": dT}


class P09SheetAreaHeat(_P09Table):
    """Tier 1 — PYQ-backed (JEE Main 2025 P09-JEE-007: heat supplied to a
    rectangular sheet, first raising its temperature, then its area)."""

    template = "thm_sheet_area_heat"; difficulty = "hard"; tags = ["thermal-expansion", "area"]
    NAMES = "l b p m Cv Q"
    POOL = [(l, b, p, m, Cv, _p09_dec(R(m) * Cv * dT))
            for l in (8, 9, 10, 12, 15) for b in (4, 5, 6, 8, 10) for p in (19, 23, 24, 25, 31)
            for m in ("0.05", "0.1", "0.2") for Cv in (390, 420, 450, 840, 900)
            for dT in (10, 15, 20, 25, 30, 40) if (2 * p * l * b * dT) % 10000 == 0]
    STEM = (r"A rectangular sheet of length $<l>\,\text{cm}$ and width $<b>\,\text{cm}$ has coefficient of linear "
            r"expansion $\alpha=<p>\times10^{-6}\,\text{K}^{-1}$. Its mass is $<m>\,\text{kg}$ and its specific heat "
            r"capacity is $<Cv>\,\text{J kg}^{-1}\text{K}^{-1}$. If heat $<Q>\,\text{J}$ is supplied to it, the "
            r"increase in its area is (in $\text{cm}^2$)")
    CONCEPT = r"The supplied heat first raises the temperature, $\Delta T=\dfrac{Q}{mC}$; the area then grows by $\Delta A=2\alpha A\Delta T$."
    STEPS = [("Temperature rise", r"$\Delta T=\dfrac{<Q>}{<m>\cdot<Cv>}=<dT>\,\text{K}$."),
             ("Area increase", r"$\Delta A=2\cdot<p>\times10^{-6}\cdot<l>\cdot<b>\cdot<dT>=<ans>\,\text{cm}^2$.")]

    def solve(self, p):
        dT = p.Q / (p.m * p.Cv)
        ans = 2 * p.p * p.l * p.b * dT / 10**6
        return ans, [p.p * p.l * p.b * dT / 10**6, 3 * p.p * p.l * p.b * dT / 10**6,
                     2 * p.p * p.l * p.b * p.Q / (p.Cv * 10**6), ans / 2], {"dT": dT}


class P09FinalLength(_P09Table):
    """Tier 1 — PYQ-backed (WBJEE 2018 SOLVED-027: final length of a rod after
    a temperature change)."""

    template = "thm_final_length"; difficulty = "easy"; tags = ["thermal-expansion", "linear"]
    NAMES = "L0 p T1 T2 dir"
    POOL = [(L0, p, T1, T1 + dT, "heated" if dT > 0 else "cooled")
            for L0 in (100, 120, 150, 200, 250, 300) for p in (11, 12, 17, 19, 24)
            for T1 in (20, 27, 30, 40) for dT in (20, -20, 30, -30, 40, -40, 50, -50, 60, -60)
            if (L0 * p * abs(dT)) % 10000 == 0 and T1 + dT >= 0]
    STEM = (r"A metal rod of length $<L0>\,\text{cm}$ has $\alpha=<p>\times10^{-6}\,\text{K}^{-1}$. It is <dir> "
            r"from $<T1>^\circ\text{C}$ to $<T2>^\circ\text{C}$. Its length then is (in cm)")
    CONCEPT = r"$L=L_0(1+\alpha\Delta T)$ with the signed change $\Delta T$."
    STEPS = [("Temperature change", r"$\Delta T=<T2>-<T1>=<dT>\,\text{K}$."),
             ("Final length", r"$L=<L0>(1+<p>\times10^{-6}\cdot(<dT>))=<ans>\,\text{cm}$.")]

    def solve(self, p):
        dT = p.T2 - p.T1
        dL = p.L0 * p.p * dT / 10**6
        return p.L0 + dL, [p.L0 - dL, p.L0 + abs(dL), p.L0 + 2 * dL, p.L0], {"dT": dT}


# ── Coefficients, density, compensated rods and clocks ───────────────────────

class P09ClockDrift(_P09Table):
    """Tier 2 — canonical gap-fill (unit pack section 2: a pendulum clock
    loses or gains half alpha Delta T of the day, 86400 s)."""

    template = "thm_clock_drift"; difficulty = "medium"; tags = ["thermal-expansion", "pendulum", "clock-error"]
    NAMES = "p dT dir verb"
    POOL = [(p, dT, dr, vb) for p in (12, 15, 18, 19, 20, 24, 25) for dT in (10, 20, 25, 40, 50, 60, 80)
            for (dr, vb) in (("rises", "loses"), ("falls", "gains"))
            if (p * dT) % 25 == 0 and (p, dT) != (20, 20)]
    STEM = (r"The pendulum rod of a clock has $\alpha=<p>\times10^{-6}\,\text{K}^{-1}$. The temperature <dir> by "
            r"$<dT>\,\text{K}$. The clock <verb> (in seconds per day)")
    CONCEPT = r"$T\propto\sqrt{L}$ gives $\dfrac{\Delta T}{T}=\tfrac12\alpha\Delta T$; in one day of $86400$ s the drift is $86400\cdot\tfrac12\alpha\Delta T$ seconds."
    STEPS = [("Fractional change", r"$\tfrac12\alpha\Delta T=\tfrac12\cdot<p>\times10^{-6}\cdot<dT>=<frac>$."),
             ("Seconds per day", r"$86400\cdot<frac>=<ans>\,\text{s per day}$.")]

    def solve(self, p):
        frac = p.p * p.dT / (2 * 10**6)
        ans = 86400 * frac
        return ans, [2 * ans, ans / 2, 10 * ans, ans / 10], {"frac": frac}


class P09ArealCubicalFromAlpha(_P09Table):
    """Tier 2 — canonical gap-fill (unit pack section 1: beta = 2 alpha and
    gamma = 3 alpha for an isotropic solid)."""

    template = "thm_areal_cubical_from_alpha"; difficulty = "easy"; tags = ["thermal-expansion", "coefficients"]
    NAMES = "p kind"
    POOL = [(p, k) for p in (9, 11, 12, 13, 17, 19, 23, 24, 26, 29) for k in ("superficial", "cubical")]
    STEM = (r"For an isotropic solid the coefficient of linear expansion is "
            r"$\alpha=<p>\times10^{-6}\,\text{K}^{-1}$. Its coefficient of <kind> expansion is "
            r"(in units of $10^{-6}\,\text{K}^{-1}$)")
    CONCEPT = r"For an isotropic solid $\beta=2\alpha$ and $\gamma=3\alpha$."
    STEPS = [("Scaling", r"Each linear dimension grows by the fraction $\alpha\Delta T$, so the coefficient of <kind> expansion is $<f>\alpha$."),
             ("Value", r"$<sym>=<f>\cdot<p>\times10^{-6}=<ans>$ (in units of $10^{-6}\,\text{K}^{-1}$).")]

    def solve(self, p):
        f = 2 if p.kind == "superficial" else 3
        sym = r"\beta" if p.kind == "superficial" else r"\gamma"
        return f * p.p, [(5 - f) * p.p, p.p, 4 * p.p], {"f": f, "sym": sym}


class P09DensityHeated(_P09Table):
    """Tier 2 — canonical gap-fill (unit pack F01: rho_T = rho_0/(1+gamma
    Delta T); the pool holds only densities with short exact answers)."""

    template = "thm_density_heated"; difficulty = "medium"; tags = ["thermal-expansion", "density"]
    NAMES = "rho p dT"
    POOL = [(628, 16, 100), (628, 20, 80), (628, 25, 64), (788, 24, 120),
            (1006, 16, 125), (1006, 20, 100), (1006, 25, 80), (1564, 16, 20),
            (1564, 20, 16), (1570, 25, 64), (1576, 24, 120), (1618, 30, 125),
            (2006, 20, 50), (2006, 25, 40), (2012, 16, 125), (2018, 24, 125),
            (2018, 30, 100), (2506, 16, 50), (2506, 20, 40), (2506, 25, 32),
            (2518, 24, 100), (2518, 30, 80)]
    STEM = (r"A solid has density $<rho>\,\text{kg/m}^3$ at a certain temperature. Its coefficient of linear "
            r"expansion is $\alpha=<p>\times10^{-6}\,\text{K}^{-1}$. When its temperature rises by $<dT>\,\text{K}$, "
            r"its density becomes (in $\text{kg/m}^3$)")
    CONCEPT = r"The mass stays fixed while the volume grows by the factor $1+\gamma\Delta T$: $\rho_T=\dfrac{\rho_0}{1+\gamma\Delta T}$ with $\gamma=3\alpha$."
    STEPS = [("Volume factor", r"$1+3\alpha\Delta T=1+3\cdot<p>\times10^{-6}\cdot<dT>=<fac>$."),
             ("New density", r"$\rho_T=\dfrac{<rho>}{<fac>}=<ans>\,\text{kg/m}^3$.")]

    def solve(self, p):
        fac = 1 + 3 * p.p * p.dT / 10**6
        ans = p.rho / fac
        return ans, [p.rho * (1 - 3 * p.p * p.dT / 10**6), p.rho / (1 + p.p * p.dT / 10**6),
                     p.rho * fac, p.rho], {"fac": fac}


class P09ConstantDifference(_P09Table):
    """Tier 2 — canonical gap-fill (unit pack F02: two rods keep a constant
    length difference iff L1 alpha1 = L2 alpha2)."""

    template = "thm_constant_difference"; difficulty = "medium"; tags = ["thermal-expansion", "linear"]
    NAMES = "L1 p1 p2"
    POOL = [(L1, p1, p2) for L1 in (50, 80, 100, 120, 150, 200) for p1 in (24, 19, 23, 26, 12)
            for p2 in (12, 11, 13, 9, 18, 24) if p1 != p2 and (L1 * p1 * 100) % p2 == 0]
    STEM = (r"A rod of length $<L1>\,\text{cm}$ has coefficient of linear expansion "
            r"$<p1>\times10^{-6}\,\text{K}^{-1}$. Another rod of a different material, with coefficient "
            r"$<p2>\times10^{-6}\,\text{K}^{-1}$, is to keep a constant difference of length from the first rod at "
            r"all temperatures. The length of the second rod is (in cm)")
    CONCEPT = r"A constant difference needs equal expansions at every rise: $L_1\alpha_1\Delta T=L_2\alpha_2\Delta T$."
    STEPS = [("Equal expansions", r"$L_1\alpha_1=<prod>\times10^{-6}$ per kelvin, so $L_2\alpha_2$ must equal the same product."),
             ("Second length", r"$L_2=\dfrac{<prod>}{<p2>}=<ans>\,\text{cm}$.")]

    def solve(self, p):
        prod = p.L1 * p.p1
        ans = prod / p.p2
        return ans, [p.L1 * p.p2 / p.p1, p.L1, (p.p1 - p.p2) * p.L1 / p.p2, 2 * ans], {"prod": prod}


class P09AlphaFromData(_P09Table):
    """Tier 2 — canonical gap-fill (unit pack section 1 read backwards:
    alpha recovered from a measured length increase)."""

    template = "thm_alpha_from_data"; difficulty = "easy"; tags = ["thermal-expansion", "linear"]
    NAMES = "L0 dT dL p"
    POOL = [(L0, dT, _p09_dec(R(L0 * p * dT, 10**6)), p)
            for L0 in (100, 150, 200, 250, 300) for p in (11, 12, 17, 19, 24)
            for dT in (20, 25, 40, 50, 60) if (L0 * p * dT) % 10000 == 0]
    STEM = (r"A rod of length $<L0>\,\text{cm}$ is heated by $<dT>\,\text{K}$ and its length increases by "
            r"$<dL>\,\text{cm}$. The coefficient of linear expansion of the rod is (in units of "
            r"$10^{-6}\,\text{K}^{-1}$)")
    CONCEPT = r"$\Delta L=\alpha L_0\Delta T$ solved for $\alpha$."
    STEPS = [("Relation", r"$\Delta L=\alpha L_0\Delta T$ gives $\alpha=\dfrac{\Delta L}{L_0\Delta T}$."),
             ("Substitution", r"$\alpha=\dfrac{<dL>}{<L0>\cdot<dT>}=<ans>\times10^{-6}\,\text{K}^{-1}$.")]

    def solve(self, p):
        ans = p.dL * 10**6 / (p.L0 * p.dT)
        return ans, [2 * ans, ans / 2, ans + 5, 10 * ans], {}


# ── Relations, comparisons and statements ────────────────────────────────────

class P09ApparentCompare(_P09Table):
    """Tier 1 — PYQ-backed (JELET 2024 q048: the same liquid heated in two
    vessels whose materials have different linear coefficients)."""

    template = "thm_apparent_compare"; difficulty = "medium"; tags = ["thermal-expansion", "apparent"]
    NAMES = "pa pb"
    POOL = [(pa, pb) for pa in (6, 9, 12, 15, 18, 21) for pb in (6, 9, 12, 15, 18, 21) if pa != pb]
    STEM = (r"A liquid is heated in two vessels $A$ and $B$ made of materials whose coefficients of linear "
            r"expansion are $\alpha_A=<pa>\times10^{-6}\,\text{K}^{-1}$ and "
            r"$\alpha_B=<pb>\times10^{-6}\,\text{K}^{-1}$. In which vessel does the liquid appear to expand more?")
    CONCEPT = r"$\gamma^a=\gamma-3\alpha_{\text{vessel}}$: the vessel whose material expands less leaves more of the liquid's expansion visible."
    STEPS = [("Comparison", r"$\gamma^a=\gamma-3\alpha_{\text{vessel}}$ is larger when $\alpha_{\text{vessel}}$ is smaller, so the liquid appears to expand more $<ans>$.")]
    TEXTS = [r"\text{in vessel A}", r"\text{in vessel B}", r"\text{equally in both}", r"\text{in neither vessel}"]

    def solve(self, p):
        return (self.TEXTS[0] if p.pa < p.pb else self.TEXTS[1]), [], {}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, [gold] + [t for t in self.TEXTS if t != gold], [0])


class P09TwoStepRelation(_P09Table):
    """Tier 1 — PYQ-backed (JEE Main 2026 P09-JEE-004: two equal temperature
    steps with T3+T1=2T2; the length increase in the second step)."""

    template = "thm_two_step_relation"; difficulty = "hard"; tags = ["thermal-expansion", "linear"]
    NAMES = "metal dv sv"
    POOL = [(m, dv, sv) for m in ("copper", "steel", "brass", "aluminium", "iron", "nickel")
            for (dv, sv) in (("increased", "raises"), ("decreased", "lowers"))]
    STEM = (r"The temperature of a rod of <metal> having coefficient of linear expansion $\alpha$ is <dv> "
            r"from $T_1$ to $T_2$, changing its length by $\Delta L_1$. The temperature is further <dv> "
            r"from $T_2$ to $T_3$ such that $T_3+T_1=2T_2$. Each step <sv> the temperature by the same "
            r"amount $\Delta T$, and the change in length in the second step is $\Delta L_2$. The value of "
            r"$\Delta L_2$ is")
    CONCEPT = r"$\Delta T$ is the positive amount of each step. The second step acts on a rod already changed by $\Delta L_1$: on heating $\Delta L_2=\Delta L_1(1+\alpha\Delta T)$; on cooling $\Delta L_2=\Delta L_1(1-\alpha\Delta T)$."
    STEPS = [("Second step", r"$\Delta L_2=<sgn1>\alpha(L_0+\Delta L_1)\Delta T=\Delta L_1(1<sgn2>\alpha\Delta T)=<ans>$.")]
    RELS_H = [r"\Delta L_1[1+\alpha\Delta T]", r"\Delta L_1[1+2\alpha\Delta T]",
              r"\Delta L_1[1-\alpha\Delta T]", r"\Delta L_1[1+\alpha(\Delta T)^2]",
              r"\Delta L_1[1+2\alpha^2(\Delta T)^2]"]
    RELS_C = [r"\Delta L_1[1-\alpha\Delta T]", r"\Delta L_1[1+\alpha\Delta T]",
              r"\Delta L_1[1-2\alpha\Delta T]", r"\Delta L_1[1+\alpha(\Delta T)^2]"]

    def solve(self, p):
        if p.dv == "increased":
            return self.RELS_H[0], [], {"sgn1": "", "sgn2": "+"}
        return self.RELS_C[0], [], {"sgn1": "-", "sgn2": "-"}

    def options(self, rng, p, gold, wrong):
        pool = self.RELS_H if p.dv == "increased" else self.RELS_C
        return build_options_text(rng, [gold] + rng.sample([r for r in pool if r != gold], 3), [0])


class P09BimetalSide(_P09Table):
    """Tier 2 — canonical gap-fill (unit pack section 2: on heating the
    higher-alpha metal takes the outer convex side; on cooling it contracts
    most and takes the inner side)."""

    template = "thm_bimetal_side"; difficulty = "medium"; tags = ["thermal-expansion", "bimetal"]
    NAMES = "m1 p1 m2 p2 dir"
    POOL = [(m1, p1, m2, p2, d) for (m1, p1, m2, p2) in
            (("brass", 19, "steel", 12), ("steel", 12, "brass", 19),
             ("copper", 17, "iron", 12), ("iron", 12, "copper", 17),
             ("aluminium", 24, "steel", 12), ("steel", 12, "aluminium", 24),
             ("zinc", 30, "copper", 17), ("copper", 17, "zinc", 30))
            for d in ("heated", "cooled")]
    STEM = (r"A bimetallic strip is made by welding a strip of <m1> "
            r"($\alpha=<p1>\times10^{-6}\,\text{K}^{-1}$) to a strip of <m2> "
            r"($\alpha=<p2>\times10^{-6}\,\text{K}^{-1}$). The strip is <dir> uniformly. The metal that lies on "
            r"the outer convex side is")
    CONCEPT = r"The metal that expands more on heating takes the longer, outer arc; on cooling the metal that contracts more takes the inner arc."
    STEPS = [("Expansion comparison", r"<why>"), ("Outer side", r"The <win> strip lies on the outer convex side: $<ans>$.")]
    FLAT = [r"\text{neither metal; the strip stays flat}", r"\text{both metals together on the outer side}"]

    def _win(self, p):
        hi, lo = (p.m1, p.m2) if p.p1 > p.p2 else (p.m2, p.m1)
        return (hi, hi, lo) if p.dir == "heated" else (lo, hi, lo)

    def solve(self, p):
        win, hi, lo = self._win(p)
        if p.dir == "heated":
            why = f"The {hi} expands more, so on heating it forms the longer outer arc."
        else:
            why = f"The {hi} contracts more on cooling, so it forms the inner arc and the {lo} takes the outer side."
        return r"\text{the %s strip}" % win, [], {"win": win, "why": why}

    def options(self, rng, p, gold, wrong):
        win = self._win(p)[0]
        other = r"\text{the %s strip}" % (p.m2 if win == p.m1 else p.m1)
        return build_options_text(rng, [gold, other] + self.FLAT, [0])


class P09DensityMaxTemp(_P09Table):
    """Tier 2 — canonical gap-fill (unit pack section 3: water has maximum
    density, hence minimum volume, at 4 degrees Celsius)."""

    template = "thm_density_max_temp"; difficulty = "easy"; tags = ["thermal-expansion", "water"]
    NAMES = "ask gold"
    POOL = [("The density of water is maximum at", r"4^\circ\text{C}"),
            ("The volume of a given mass of water is minimum at", r"4^\circ\text{C}"),
            ("A fixed mass of water occupies the smallest volume at", r"4^\circ\text{C}"),
            ("Water is densest at", r"4^\circ\text{C}"),
            ("The temperature of maximum density of water is", r"4^\circ\text{C}"),
            ("Cooling water from room temperature, it keeps contracting until it reaches", r"4^\circ\text{C}"),
            ("Between 0 and 100 degrees Celsius, water has its smallest density at", r"100^\circ\text{C}"),
            ("Between the freezing and boiling points, water is least dense at", r"100^\circ\text{C}"),
            ("Heated steadily all the way to boiling, water becomes least dense at", r"100^\circ\text{C}")]
    STEM = r"<ask>"
    CONCEPT = r"Below $4^\circ\text{C}$ water expands on cooling and above $4^\circ\text{C}$ it expands on heating, so $4^\circ\text{C}$ is the temperature of maximum density; the density then falls steadily up to boiling."
    STEPS = [("Anomaly", r"Water contracts on warming up to $4^\circ\text{C}$ and expands thereafter."),
             ("Temperature", r"$<ans>$.")]
    TEMPS = [r"0^\circ\text{C}", r"4^\circ\text{C}", r"20^\circ\text{C}", r"100^\circ\text{C}"]

    def solve(self, p):
        return p.gold, [], {}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, [gold] + [t for t in self.TEMPS if t != gold], [0])


class P09WaterBrim(_P09Table):
    """Tier 2 — canonical gap-fill (unit pack section 3 and trap 2: a vessel
    brim-full at 4 degrees overflows on heating and on cooling alike)."""

    template = "thm_water_brim"; difficulty = "medium"; tags = ["thermal-expansion", "water"]
    NAMES = "noun action"
    POOL = [(n, a) for n in ("beaker", "flask", "bottle", "tank")
            for a in ("heated gently", "cooled below 4 degrees Celsius", "kept at exactly 4 degrees Celsius")]
    STEM = (r"A <noun> is filled exactly to the brim with water at $4^\circ\text{C}$. The water is then <action> "
            r"(the change in the size of the <noun> being neglected). The level of the water in the vessel will")
    CONCEPT = r"The volume of water is minimum at $4^\circ\text{C}$; any departure from that temperature expands the water."
    STEPS = [("Effect", r"<why>"), ("Level", r"$<ans>$.")]
    OVERFLOW = r"\text{overflow}"
    STAY = r"\text{stay exactly at the brim}"
    OTHERS = [OVERFLOW, STAY, r"\text{fall}", r"\text{fall and then overflow}"]

    def solve(self, p):
        if "kept" in p.action:
            return self.STAY, [], {"why": "Held at the temperature of minimum volume, the water neither expands nor contracts."}
        return self.OVERFLOW, [], {"why": r"Away from $4^\circ\text{C}$ the water occupies more volume, so it spills over the brim."}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, [gold] + [o for o in self.OTHERS if o != gold], [0])


class P09GraphShape(_P09Table):
    """Tier 2 — canonical gap-fill (expansion laws are linear in the
    temperature change; lengths and volumes are affine in the temperature)."""

    template = "thm_graph_shape"; difficulty = "medium"; tags = ["thermal-expansion", "graph"]
    NAMES = "yy xx"
    SHAPES = {
        "origin": r"\text{a straight line through the origin}",
        "offset": r"\text{a straight line that does not pass through the origin}",
        "decay": r"\text{a curve that falls ever more slowly towards zero}",
        "steep": r"\text{a curve that rises ever more steeply}",
        "parabola": r"\text{a parabola opening upwards}",
    }
    FACTS = {
        ("the length of the rod", "the temperature"): ("offset", r"$L=L_0(1+\alpha(T-T_0))$"),
        ("the volume of the block", "the temperature"): ("offset", r"$V=V_0(1+\gamma(T-T_0))$"),
        ("the increase in length", "the rise in temperature"): ("origin", r"$\Delta L=\alpha L_0\Delta T$"),
        ("the increase in volume", "the rise in temperature"): ("origin", r"$\Delta V=\gamma V_0\Delta T$"),
        ("the mass of the rod", "the temperature"): ("offset", r"the mass of the rod does not change on heating"),
    }
    POOL = list(FACTS)
    STEM = (r"A solid is heated uniformly, and every quantity that is not plotted stays fixed. The graph of "
            r"$\text{<yy>}$ (vertical axis) against $\text{<xx>}$ (horizontal axis) is")
    CONCEPT = r"The expansion laws are linear in the temperature change."
    STEPS = [("Relation between the plotted quantities", r"<rel>."), ("Shape", r"This relation gives $<ans>$.")]

    def solve(self, p):
        s, rel = self.FACTS[p.yy, p.xx]
        return self.SHAPES[s], [], {"rel": rel}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, [gold] + rng.sample([w for w in self.SHAPES.values() if w != gold], 3), [0])


# ── Statements and reasons ───────────────────────────────────────────────────

_P09_TRUE = [
    ("A hole in a heated metal plate becomes larger", "every linear dimension, including the hole, scales up"),
    ("For an isotropic solid the cubical coefficient is three times the linear coefficient", r"$\gamma=3\alpha$"),
    ("The apparent expansion of a liquid is less than its real expansion", r"$\gamma^a=\gamma-3\alpha_{\text{vessel}}$"),
    ("The density of water is maximum near 4 degrees Celsius", "its volume is minimum there"),
    ("A vessel filled to the brim with water at 4 degrees Celsius overflows when the water is cooled below 4 degrees", "water expands on cooling below 4 degrees"),
    ("A pendulum clock runs slow when its rod is heated", r"the period grows like $\sqrt{L}$"),
    ("The density of a solid decreases when it is heated", "its mass stays fixed while its volume grows"),
    ("Heating a bimetallic strip puts the metal of larger coefficient on the outer convex side", "it expands more and takes the longer arc"),
    ("Two rods keep a constant length difference only when the products of their lengths and coefficients are equal", r"$L_1\alpha_1=L_2\alpha_2$"),
    ("The apparent coefficient of a liquid can be negative when the vessel expands faster than the liquid", r"$\gamma^a=\gamma-3\alpha_{\text{vessel}}$"),
]
_P09_FALSE = [
    ("A hole in a heated metal plate becomes smaller as the metal swells into it", "the hole grows like every other length"),
    ("For an isotropic solid the areal coefficient is three times the linear coefficient", r"$\beta=2\alpha$, not $3\alpha$"),
    ("The apparent expansion of a liquid exceeds its real expansion", "the vessel takes up part of the liquid expansion"),
    ("Water filled to the brim at 4 degrees Celsius falls in level when cooled below that temperature", "it expands below 4 degrees and overflows"),
    ("A pendulum clock gains time when its rod is heated", "a longer pendulum has a longer period and runs slow"),
    ("The density of a solid increases when it is heated at constant pressure", "the volume grows at fixed mass, so the density falls"),
    ("On heating a bimetallic strip, the metal of smaller coefficient lies on the outer convex side", "the greater expansion takes the outer, longer arc"),
    ("Two rods of equal length always keep the same length difference at every temperature", r"equal expansions need $L_1\alpha_1=L_2\alpha_2$"),
]


class P09StatementPair(_P09Table):
    """Tier 2 — canonical gap-fill (unit pack sections 1-3 facts and traps as
    statement pairs)."""

    template = "thm_statement_pair"; difficulty = "medium"; tags = ["thermal-expansion", "concept", "statements"]
    WORDS = [r"\text{Both I and II are true}", r"\text{I is true but II is false}", r"\text{I is false but II is true}", r"\text{Both I and II are false}"]
    STEM = r"Statement I: $\text{<s1>}$. Statement II: $\text{<s2>}$. Choose the correct option."

    def make(self, rng: SeededRNG):
        while True:
            t1, t2 = rng.choice([(1, 1), (1, 0), (0, 1), (0, 0)])
            s1, s2 = rng.choice(_P09_TRUE if t1 else _P09_FALSE), rng.choice(_P09_TRUE if t2 else _P09_FALSE)
            if s1 != s2:
                break
        gold = 2 * (1 - t1) + (1 - t2)
        options, correct = build_options_text(rng, self.WORDS, [gold])
        body = [("Statement I", t1, s1), ("Statement II", t2, s2)]
        return {
            "stem": _p09_fill(self.STEM, {"s1": s1[0], "s2": s2[0]}), "options": options, "correct_letters": correct,
            "solution": {
                "conceptSummary": "Judge each statement separately.",
                "steps": [{"stepNumber": i, "title": n, "bodyLatex": f"{'True' if t else 'False'}: {s[1]}."}
                          for i, (n, t, s) in enumerate(body, start=1)],
                "verification_note": f"fact table: ({t1}, {t2}).",
            },
            "dedup_key": tuple(sorted((s1[0], s2[0]))),
        }


class P09AssertionReason(_P09Table):
    """Tier 2 — canonical gap-fill (unit pack sections 1-3: assertion-reason
    pairs on holes, pendulums, water anomaly, apparent expansion, bimetals)."""

    template = "thm_assertion_reason"; difficulty = "medium"; tags = ["thermal-expansion", "concept", "assertion-reason"]
    NAMES = "A R code why"
    WORDS = {"E": r"\text{A and R are true; R explains A}", "N": r"\text{A and R are true; R does not explain A}",
             "TF": r"\text{A is true but R is false}", "FT": r"\text{A is false but R is true}"}
    POOL = [
        ("A circular hole in a metal plate grows when the plate is heated", "Every linear dimension of the plate, the diameter of the hole included, increases by the same fraction", "E",
         "The hole scales exactly like the surrounding metal."),
        ("A pendulum clock loses time on a hot day", "The period of a pendulum increases with the length of its rod", "E",
         "Heating lengthens the rod, so each swing takes longer."),
        ("Water filled to the brim at 4 degrees Celsius overflows when it is cooled to 0 degrees", "The volume of water is minimum at 4 degrees Celsius", "E",
         "Below 4 degrees water expands again, so cooling also pushes it over the brim."),
        ("A liquid appears to expand less in a vessel that itself expands a lot", "Part of the expansion of the liquid is taken up by the growing capacity of the vessel", "E",
         "Only the excess over the vessel growth appears outside, so the apparent coefficient is smaller."),
        ("Two rods can keep the same length difference at every temperature", "Their increases in length are equal for every temperature rise", "E",
         r"Equal $\alpha L$ products make the two expansions match."),
        ("A heated bimetallic strip bends towards the metal of smaller coefficient", "The metal of larger coefficient expands more and forms the longer outer arc", "E",
         "The strip curves towards the shorter, inner side."),
        ("The density of a brass block falls when the block is heated", "Its volume increases while its mass remains the same", "E",
         "Fixed mass in a larger volume means a smaller density."),
        ("A river bridge needs expansion gaps in its girders", "The girders become longer in summer", "E",
         "Seasonal lengthening would buckle a bridge built without gaps."),
        ("The cubical coefficient of a solid is twice its linear coefficient", "Each of the three dimensions of the solid grows by the same fraction on heating", "FT",
         r"Three growing dimensions give $\gamma=3\alpha$, so the assertion is false."),
        ("A hole in a heated plate shrinks because the metal expands into it", "Every length in the plate, hole diameters included, grows on heating", "FT",
         "Photographic enlargement: the hole grows with the plate."),
        ("On cooling below 4 degrees, a vessel brim-full of water falls in level", "Water expands on cooling below 4 degrees", "FT",
         "The expansion pushes water over the brim instead."),
        ("A pendulum clock gains time when its pendulum rod is heated", "The time period of a pendulum is proportional to the square root of its length", "FT",
         r"$T\propto\sqrt{L}$: a longer rod gives a longer period, so the clock runs slow."),
        ("A pendulum clock with a heated rod runs slow", "The mass of the bob increases with temperature", "TF",
         "The period depends on length and gravity, not on mass; heating lengthens the rod."),
        ("The apparent coefficient of a liquid is always greater than its real coefficient", "Heating a vessel increases its capacity", "FT",
         "The growing capacity reduces the apparent expansion below the real one."),
        ("The volume of a heated solid increases", "Water has its greatest density at 4 degrees Celsius", "N",
         "Both sentences are true, but they are not related."),
        ("A solid becomes less dense when it is heated", "The linear coefficient of an isotropic solid is the same in every direction", "N",
         "Both sentences are true, but they are not related."),
    ]
    STEM = r"Assertion (A): $\text{<A>}$. Reason (R): $\text{<R>}$. Choose the correct option."
    CONCEPT = "Decide first whether each sentence is true, then whether the reason accounts for the assertion."
    STEPS = [("Physics", r"<why>"), ("Conclusion", r"$<ans>$.")]

    def solve(self, p):
        return self.WORDS[p.code], [], {}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, [gold] + [w for w in self.WORDS.values() if w != gold], [0])
