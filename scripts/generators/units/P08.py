"""P08 · Fluid Mechanics / Hydrostatics — SymPy-verified procedural generators.

Archimedes upthrust (F=ρVg), pressure (P=F/A), hydraulic lift (F2=F1·A2/A1),
and Bernoulli speed from height (v=√(2gh)).
"""
from __future__ import annotations
from itertools import combinations
import re
from types import SimpleNamespace
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, build_options_text, latex_expr

G = sp.Integer(10)


class P08Upthrust(BaseGenerator):
    unit_id = "P08"; subject_id = "PHYS"; template = "flu_upthrust"
    difficulty = "medium"; tags = ["fluids", "archimedes"]

    def make(self, rng: SeededRNG):
        rho = sp.Integer(rng.choice([1, 2, 3, 4]))
        V = sp.Integer(rng.choice([1, 2, 3, 4]))
        F = sp.simplify(rho * V * G)
        values = [F, rho * V, F / 2, F + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [F, F + 1, F - 1, F + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body displaces a volume $V={V}\\,\\text{{m}}^3$ of a liquid of density "
                f"$\\rho={rho}\\,\\text{{kg/m}}^3$ with $g=10\\,\\text{{m/s}}^2$. The upthrust $F$ is (in newtons)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$F=\\rho V g$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply F = ρVg",
                     "bodyLatex": f"$F = {rho}\\cdot{V}\\cdot 10 = {latex_expr(F)}\\,\\text{{N}}$."},
                ],
                "verification_note": f"sympy: F = rho*V*g = {F}.",
            },
        }


class P08Pressure(BaseGenerator):
    unit_id = "P08"; subject_id = "PHYS"; template = "flu_pressure"
    difficulty = "easy"; tags = ["fluids", "pressure"]

    def make(self, rng: SeededRNG):
        F = sp.Integer(rng.choice([10, 20, 30, 40, 50]))
        A = sp.Integer(rng.choice([2, 4, 5]))
        P = sp.simplify(F / A)
        values = [P, F * A, F - A, P + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [P, P + 1, P - 1, P + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"A force $F={F}\\,\\text{{N}}$ acts on an area $A={A}\\,\\text{{m}}^2$. The pressure $P$ is (in pascals)",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$P=\\dfrac{F}{A}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply P = F/A",
                     "bodyLatex": f"$P = \\frac{{{F}}}{{{A}}} = {latex_expr(P)}\\,\\text{{Pa}}$."},
                ],
                "verification_note": f"sympy: P = F/A = {P}.",
            },
        }


class P08Hydraulic(BaseGenerator):
    unit_id = "P08"; subject_id = "PHYS"; template = "flu_hydraulic"
    difficulty = "medium"; tags = ["fluids", "hydraulic"]

    def make(self, rng: SeededRNG):
        F1 = sp.Integer(rng.choice([10, 20, 30, 40]))
        A1 = sp.Integer(rng.choice([2, 4]))
        A2 = sp.Integer(rng.choice([2, 4, 8]))
        F2 = sp.simplify(F1 * A2 / A1)
        values = [F2, F1 * A2, F2 / 2, F2 + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [F2, F2 + 1, F2 - 1, F2 + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"In a hydraulic lift, a small force $F_1={F1}\\,\\text{{N}}$ acts on area $A_1={A1}\\,\\text{{m}}^2$. The larger "
                f"piston has area $A_2={A2}\\,\\text{{m}}^2$. The force $F_2$ on it is (in newtons)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$F_2=F_1\\dfrac{A_2}{A_1}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply F2 = F1·A2/A1",
                     "bodyLatex": f"$F_2 = {F1}\\cdot\\frac{{{A2}}}{{{A1}}} = {latex_expr(F2)}$."},
                ],
                "verification_note": f"sympy: F2 = F1*A2/A1 = {F2}.",
            },
        }


class P08BernoulliSpeed(BaseGenerator):
    unit_id = "P08"; subject_id = "PHYS"; template = "flu_bernoulli_speed"
    difficulty = "hard"; tags = ["fluids", "bernoulli"]

    def make(self, rng: SeededRNG):
        h = sp.Integer(rng.choice([1, 2, 3, 4, 5, 6, 7, 8, 9, 10]))
        v = sp.simplify(sp.sqrt(2 * G * h))
        values = [v, sp.sqrt(G * h), v * 2, sp.sqrt(2 * h)]
        if len({sp.simplify(val) for val in values}) < 4:
            values = [v, v + 1, v - 1, v + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A liquid falls through a height $h={h}\\,\\text{{m}}$ with $g=10\\,\\text{{m/s}}^2$. "
                f"The speed $v$ gained is (in m/s)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$v=\\sqrt{2gh}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply v = √(2gh)",
                     "bodyLatex": f"$v = \\sqrt{{2\\cdot 10\\cdot{h}}} = {latex_expr(v)}\\,\\text{{m/s}}$."},
                ],
                "verification_note": f"sympy: v = sqrt(2*g*h) = {v}.",
            },
        }


# ─────────────────────────────────────────────────────────────────────────────
# Phase 20 — exact-four Fluid Mechanics templates.
# A template is a parameter table (NAMES / POOL), a stem and solution text with
# <name> slots, and solve(p), which returns (key, wrong answers, extra slots).
# ─────────────────────────────────────────────────────────────────────────────
R = sp.Rational
_SLOT = re.compile(r"<(\w+)>")


def _p08_num(x):
    """Printed table entry -> exact number; words stay words."""
    try:
        return R(x)
    except (TypeError, ValueError):
        return x


def _p08_dec(x):
    """Exact decimal text of a terminating rational (no float arithmetic)."""
    x = R(x)
    for k in range(7):
        n = x * 10**k
        if n.q == 1:
            s = str(n.p).rjust(k + 1, "0")
            return s if k == 0 else s[:-k] + "." + s[-k:]
    raise ValueError(f"not a short decimal: {x}")


def _p08_fill(text, slots):
    def put(m):
        v = slots[m.group(1)]
        return latex_expr(v) if isinstance(v, sp.Basic) else str(v)
    return _SLOT.sub(put, text)


def _p08_options(rng, gold, wrong):
    """Key plus three wrong values. The number of options below the key is drawn
    at random, so the size rank of the key carries no information. The wrong
    answers of the template come first; simple multiples of the key fill gaps."""
    gold = sp.nsimplify(gold)
    pads = [gold * R(n, d) for n, d in ((1, 2), (2, 1), (3, 2), (2, 3), (3, 4), (4, 3), (3, 1), (1, 3), (1, 4), (4, 1), (5, 4), (4, 5), (5, 2), (2, 5))]
    if gold.is_Integer:
        pads = [x for x in pads if x.is_Integer] + [gold + k for k in (1, 2, 3)] + [gold - k for k in (1, 2, 3) if gold > k] + pads
    seen, low, high = [gold], [], []
    for x in list(wrong) + pads:
        x = sp.nsimplify(x)
        if x <= 0 or x in seen or (gold.is_Rational and not x.is_Rational):
            continue
        seen.append(x)
        (low if x < gold else high).append(x)
    k = rng.choice([0, 1, 1, 2, 2, 3])
    return build_options(rng, [gold] + low[:k] + high[:3 - k], [0])


class _P08Table(BaseGenerator):
    """Common make() of the table-driven templates."""

    unit_id = "P08"; subject_id = "PHYS"
    NAMES = ""; POOL = (); STEM = ""; CONCEPT = ""; STEPS = ()

    def stem_text(self, p):
        return self.STEM

    def solve(self, p):
        raise NotImplementedError

    def options(self, rng, p, gold, wrong):
        return _p08_options(rng, gold, wrong)

    def make(self, rng: SeededRNG):
        row = rng.choice(self.POOL)
        shown = dict(zip(self.NAMES.split(), row))
        p = SimpleNamespace(**{k: _p08_num(v) for k, v in shown.items()})
        gold, wrong, extra = self.solve(p)
        options, correct = self.options(rng, p, gold, wrong)
        slots = {**shown, "ans": gold, **extra}
        return {
            "stem": _p08_fill(self.stem_text(p), slots),
            "options": options, "correct_letters": correct,
            "solution": {
                "conceptSummary": _p08_fill(self.CONCEPT, slots),
                "steps": [{"stepNumber": i, "title": t, "bodyLatex": _p08_fill(b, slots)}
                          for i, (t, b) in enumerate(self.STEPS, start=1)],
                "verification_note": _p08_fill("sympy: <ans>.", {"ans": str(gold)}),
            },
            "dedup_key": row,
        }


# ── Pressure and Pascal's law ────────────────────────────────────────────────

class P08DepthPressurePercent(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2021 JEE-P08-0060: percentage increase of
    the pressure on a submarine when its depth is doubled)."""

    template = "flu_depth_pressure_percent"; difficulty = "medium"; tags = ["fluids", "pressure", "depth"]
    NAMES = "P k"
    POOL = [(P, k) for P in (2, 4, 5, "2.5", "1.6", "1.25") for k in (2, 3, 4)]
    STEM = (r"The total pressure on a diver at a certain depth in a lake is $<P>\times10^5\,\text{Pa}$. The atmospheric pressure is "
            r"$1\times10^5\,\text{Pa}$. When the diver goes to $<k>$ times that depth, the total pressure on the diver increases by (in percent)")
    CONCEPT = r"$P=P_0+\rho gh$. Only the part $\rho gh$ is proportional to the depth."
    STEPS = [("Liquid part of the pressure", r"$\rho gh=(<P>-1)\times10^5=<gauge>\times10^5\,\text{Pa}$."),
             ("Increase", r"The new liquid part is $<k>\rho gh$, so the increase is $(<k>-1)\cdot<gauge>\times10^5\,\text{Pa}$."),
             ("Percentage", r"$\dfrac{(<k>-1)\cdot<gauge>}{<P>}\times100=<ans>$.")]

    def solve(self, p):
        g = p.P - 1
        return (p.k - 1) * g / p.P * 100, [(p.k - 1) * 100, g / p.P * 100, p.k * g / p.P * 100, (p.k - 1) / p.k * 100], {"gauge": g}


class P08DepthDifference(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2019 JEE-P08-0074: extra depth of a
    submarine from two pressure readings)."""

    template = "flu_depth_difference"; difficulty = "easy"; tags = ["fluids", "pressure", "depth"]
    NAMES = "P1 P2 rho"
    POOL = [(a, b, r) for a in (2, 3, 4, 6) for b in (5, 7, 8, 9, 10) for r in (800, 1000, 1250) if b > a]
    STEM = (r"A probe lowered into a liquid of density $\rho=<rho>\,\text{kg/m}^3$ records a pressure $P_1=<P1>\times10^5\,\text{Pa}$ at one depth and "
            r"$P_2=<P2>\times10^5\,\text{Pa}$ at a greater depth. Taking $g=10\,\text{m/s}^2$, the difference between the two depths is (in m)")
    CONCEPT = r"$P_2-P_1=\rho g(h_2-h_1)$. The atmospheric pressure cancels."
    STEPS = [("Pressure difference", r"$P_2-P_1=(<P2>-<P1>)\times10^5\,\text{Pa}$."),
             ("Depth difference", r"$h_2-h_1=\dfrac{<dP>\times10^5}{<rho>\cdot10}=<ans>\,\text{m}$.")]

    def solve(self, p):
        c = 10**4 / p.rho
        return (p.P2 - p.P1) * c, [p.P2 * c, p.P1 * c, (p.P1 + p.P2) * c, (p.P2 - p.P1 + 1) * c, (p.P2 - p.P1) * 10], {"dP": p.P2 - p.P1}


class P08BaseForce(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2024 JEE-P08-0030: force exerted by a
    mercury column on the bottom of a tube, atmospheric pressure included)."""

    template = "flu_base_force"; difficulty = "medium"; tags = ["fluids", "pressure", "force"]
    NAMES = "area h rho"
    POOL = [(s, h, r) for s in (10, 20, 25, 40, 50, 100) for h in (25, 50, 75, 100, 150) for r in (800, 1200, 13600)
            if (s * (10**5 + r * h / 10)) % 10**4 == 0]
    STEM = (r"A vertical cylindrical vessel, open to the atmosphere, has a base of area $<area>\,\text{cm}^2$. It is filled to a height of $<h>\,\text{cm}$ with a "
            r"liquid of density $<rho>\,\text{kg/m}^3$. The atmospheric pressure is $10^5\,\text{Pa}$ and $g=10\,\text{m/s}^2$. The force exerted by the liquid on the "
            r"base is (in N)")
    CONCEPT = r"$F=(P_0+\rho gh)A$. The liquid also transmits the atmospheric pressure to the base."
    STEPS = [("Pressure at the base", r"$P=10^5+<rho>\cdot10\cdot<hm>=<P>\,\text{Pa}$."),
             ("Force", r"$F=<P>\cdot<area>\times10^{-4}=<ans>\,\text{N}$.")]

    def solve(self, p):
        hm = p.h / 100; A = p.area / 10**4; col = p.rho * 10 * hm
        return (10**5 + col) * A, [10**5 * A, col * A, (10**5 - col) * A, (10**5 + 2 * col) * A], {"hm": hm, "P": 10**5 + col}


class P08PartitionForce(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2025 JEE-P08-0020: net force on a small
    window in a partition between two liquids)."""

    template = "flu_partition_force"; difficulty = "medium"; tags = ["fluids", "pressure", "force"]
    NAMES = "r1 r2 h area"
    POOL = [(r1, r2, h, s) for r1, r2 in ((800, 1000), (900, 1200), (1000, 1300), (1000, 1600), (800, 1200)) for h in (2, 4, 5) for s in (50, 150, 200)]
    STEM = (r"A vertical partition divides a tank into two parts, which are filled to the same level with liquids of densities $<r1>\,\text{kg/m}^3$ and "
            r"$<r2>\,\text{kg/m}^3$. A small window of area $<area>\,\text{cm}^2$ is fitted in the partition at a depth of $<h>\,\text{m}$. Taking "
            r"$g=10\,\text{m/s}^2$, the net force of the two liquids on the window is (in N)")
    CONCEPT = r"Each liquid pushes the window with $\rho ghA$, and the two forces are opposite. The atmospheric pressure cancels."
    STEPS = [("Net pressure", r"$\Delta P=(<r2>-<r1>)\cdot10\cdot<h>=<dP>\,\text{Pa}$."),
             ("Net force", r"$F=<dP>\cdot<area>\times10^{-4}=<ans>\,\text{N}$.")]

    def solve(self, p):
        c = 10 * p.h * p.area / 10**4
        return (p.r2 - p.r1) * c, [p.r1 * c, p.r2 * c, (p.r1 + p.r2) * c, (p.r2 - p.r1) * c / 2], {"dP": (p.r2 - p.r1) * 10 * p.h}


class P08LiftPressure(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2023 JEE-P08-0038: greatest pressure that
    the small piston of an automobile lift must bear)."""

    template = "flu_lift_pressure"; difficulty = "easy"; tags = ["fluids", "pascal", "hydraulic"]
    NAMES = "M area"
    POOL = [(M, s) for M in (1200, 1500, 1800, 2400, 3000, 3600) for s in (150, 200, 300, 400, 600) if (M * 100) % s == 0]
    STEM = (r"A hydraulic lift raises cars of mass up to $<M>\,\text{kg}$ on a piston of cross-sectional area $<area>\,\text{cm}^2$. Taking $g=10\,\text{m/s}^2$ and "
            r"both pistons at the same level, the greatest extra pressure that must be applied to the smaller piston is (in kPa)")
    CONCEPT = r"By Pascal's law the extra pressure is the same at both pistons: $P=\dfrac{Mg}{A}$."
    STEPS = [("Load", r"$Mg=<M>\cdot10\,\text{N}$ acts on $A=<area>\times10^{-4}\,\text{m}^2$."),
             ("Pressure", r"$P=\dfrac{<M>\cdot10}{<area>\times10^{-4}}=<ans>\times10^3\,\text{Pa}=<ans>\,\text{kPa}$.")]

    def solve(self, p):
        x = p.M * 100 / p.area
        return x, [x / 10, 10 * x, 2 * x, x / 2], {}


class P08LiftWork(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2025 JEE-P08-0019: work done when the
    output piston of a hydraulic lift is raised)."""

    template = "flu_lift_work"; difficulty = "medium"; tags = ["fluids", "pascal", "work"]
    NAMES = "a1 a2 F d"
    POOL = [(a1, a2, F, d) for a1 in (4, 5, 8) for a2 in (200, 400, 600, 800) for F in (40, 50, 80) for d in (10, 15, 25)
            if a2 % a1 == 0 and (a2 // a1 * F * d) % 100 == 0]
    STEM = (r"The input and output pistons of an ideal hydraulic lift have areas $<a1>\,\text{cm}^2$ and $<a2>\,\text{cm}^2$ respectively. A force of $<F>\,\text{N}$ on the input "
            r"piston raises the output piston slowly through $<d>\,\text{cm}$. The work done on the load is (in J)")
    CONCEPT = r"$F_2=F_1\dfrac{A_2}{A_1}$ and $W=F_2d_2$."
    STEPS = [("Output force", r"$F_2=<F>\cdot\dfrac{<a2>}{<a1>}=<F2>\,\text{N}$."),
             ("Work", r"$W=<F2>\cdot\dfrac{<d>}{100}=<ans>\,\text{J}$. The input piston does the same work over a longer distance.")]

    def solve(self, p):
        F2 = p.F * p.a2 / p.a1
        return F2 * p.d / 100, [p.F * p.d / 100, F2 * p.d / 200, F2 * p.d / 50, F2 * p.d / 10, p.F * p.a2 * p.d / 100], {"F2": F2}


class P08PressDiameter(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2021 JEE-P08-0063: load of a hydraulic
    press after both piston diameters are changed)."""

    template = "flu_press_diameter"; difficulty = "medium"; tags = ["fluids", "pascal", "ratio"]
    NAMES = "M p q"
    POOL = [(M, p, q) for M in (20, 40, 50, 60, 80) for p in (2, 3) for q in (2, 3, 5)]
    STEM = (r"A hydraulic press balances a load of $<M>\,\text{kg}$ when a certain mass rests on its smaller piston. The diameter of the larger piston is then made "
            r"$<p>$ times as large, and that of the smaller piston is reduced to $\dfrac{1}{<q>}$ of its value. With the same mass on the smaller piston, the "
            r"press balances a load of (in kg)")
    CONCEPT = r"$\dfrac{M}{m}=\dfrac{A_2}{A_1}=\left(\dfrac{D_2}{D_1}\right)^2$."
    STEPS = [("Change of the area ratio", r"$\dfrac{D_2}{D_1}$ becomes $<p>\cdot<q>=<pq>$ times as large, so $\dfrac{A_2}{A_1}$ becomes $<pq>^2$ times as large."),
             ("New load", r"$M'=<M>\cdot<pq>^2=<ans>\,\text{kg}$.")]

    def solve(self, p):
        k = p.p * p.q
        return p.M * k**2, [p.M * k, p.M * p.p**2, p.M * p.q**2, p.M * k**3, p.M * p.p**2 * p.q, 2 * p.M * k**2], {"pq": k}


class P08ConnectedVessels(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2025 JEE-P08-0015, 2022 0056 and 2020
    0065: work done by gravity when two vessels are connected)."""

    template = "flu_connected_vessels"; difficulty = "hard"; tags = ["fluids", "energy", "work"]
    NAMES = "S h1 h2"
    POOL = [(s, a, b) for s in (1, 2, 3, 4) for a in (5, 7, 8, 9, 12) for b in (1, 2, 3, 4) if a - b in (2, 4, 6, 8) and (s, a - b) != (2, 4)]
    STEM = (r"Two identical vertical cylindrical vessels, each of base area $<S>\,\text{m}^2$, stand on level ground and hold water to heights of $<h1>\,\text{m}$ and "
            r"$<h2>\,\text{m}$. They are joined at the bottom by a thin tube. The density of water is $1000\,\text{kg/m}^3$ and $g=10\,\text{m/s}^2$. The work done "
            r"by gravity until the levels become equal is (in kJ)")
    CONCEPT = r"The potential energy of a column of height $h$ is $\dfrac12\rho gSh^2$. The work done by gravity is the loss of this energy."
    STEPS = [("Common level", r"$h=\dfrac{<h1>+<h2>}{2}=<hm>\,\text{m}$."),
             ("Energy lost", r"$W=\dfrac12\rho gS\left(h_1^2+h_2^2-2h^2\right)=\dfrac14\rho gS(h_1-h_2)^2$."),
             ("Substitute", r"$W=\dfrac14\cdot10^4\cdot<S>\cdot<d>^2\,\text{J}=<ans>\,\text{kJ}$.")]

    def solve(self, p):
        d = p.h1 - p.h2; w = 10 * p.S * d**2 / 4
        return w, [2 * w, 4 * w, w / 2, 10 * p.S * (p.h1**2 - p.h2**2) / 4], {"d": d, "hm": (p.h1 + p.h2) / 2}


class P08BarometerLift(_P08Table):
    """Tier 1 — PYQ-backed (JELET 2026 Q52: reading of a barometer in an
    accelerating lift)."""

    template = "flu_barometer_lift"; difficulty = "medium"; tags = ["fluids", "barometer", "effective-gravity"]
    NAMES = "h way acc"
    POOL = [(h, w, f) for h in (72, 75, 76, 70) for w in ("upwards", "downwards") for f in ("2", "2.5", "4", "5")
            if (R(h) * 10 / (10 + (1 if w == "upwards" else -1) * R(f))).q == 1]
    STEM = (r"A mercury barometer in a lift at rest reads $<h>\,\text{cm}$. The lift then accelerates $\text{<way>}$ at $<acc>\,\text{m/s}^2$ while the air pressure in "
            r"it stays the same. Taking $g=10\,\text{m/s}^2$, the barometer now reads (in cm)")
    CONCEPT = r"The mercury column balances the air pressure with the effective gravity: $h'\rho g'=h\rho g$."
    STEPS = [("Effective gravity", r"The lift accelerates $\text{<way>}$, so $g'=<ge>\,\text{m/s}^2$."),
             ("New reading", r"$h'=\dfrac{<h>\cdot10}{<ge>}=<ans>\,\text{cm}$.")]

    def solve(self, p):
        s = 1 if p.way == "upwards" else -1; ge = 10 + s * p.acc
        return p.h * 10 / ge, [p.h, p.h * ge / 10, p.h * 10 / (10 - s * p.acc), p.h * (10 - s * p.acc) / 10], {"ge": ge}


class P08UTubeLiquids(_P08Table):
    """Tier 1 — PYQ-backed (WBJEE 2025 Physics Q25: balance of three immiscible
    liquids in a U-tube; the levels are given in words here, not in a figure)."""

    template = "flu_utube_liquids"; difficulty = "medium"; tags = ["fluids", "pressure", "u-tube"]
    NAMES = "ra ha rb hb hc"
    POOL = [(ra, ha, rb, hb, hc) for ra in (900, 1000, 1200) for rb in (700, 800) for ha in (6, 8, 10, 12) for hb in (4, 5, 10) for hc in (5, 8, 10, 11)
            if (ra * ha + rb * hb) % hc == 0 and ra * 11 <= (ra * ha + rb * hb) / hc * 10 <= 26000 and ((ra * ha + rb * hb) // hc) % 50 == 0]
    STEM = (r"A vertical U-tube, open at both ends, holds three liquids that do not mix. In the left limb a column of liquid $A$ (density $<ra>\,\text{kg/m}^3$, height "
            r"$<ha>\,\text{cm}$) rests on liquid $C$, and a column of liquid $B$ (density $<rb>\,\text{kg/m}^3$, height $<hb>\,\text{cm}$) rests on $A$. The right "
            r"limb holds only $C$, whose surface is $<hc>\,\text{cm}$ above the boundary between $A$ and $C$. The density of $C$ is (in $\text{kg/m}^3$)")
    CONCEPT = r"In a liquid at rest the pressure is the same at all points of one level in the same liquid."
    STEPS = [("Pressures at the boundary level", r"Left: $P_0+(<ra>\cdot<ha>+<rb>\cdot<hb>)g/100$. Right: $P_0+\rho_C\cdot<hc>\,g/100$."),
             ("Equate them", r"$\rho_C=\dfrac{<ra>\cdot<ha>+<rb>\cdot<hb>}{<hc>}=<ans>\,\text{kg/m}^3$.")]

    def solve(self, p):
        t = p.ra * p.ha + p.rb * p.hb
        return t / p.hc, [t / (p.ha + p.hb), p.ra * p.ha / p.hc, p.ra + p.rb, (p.ra + p.rb) / 2, (p.ra + p.rb) * p.hc / (p.ha + p.hb), t / p.hc + 200], {}


class P08RotatingVessel(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2019 JEE-P08-0081: height difference of the
    liquid surface in a rotating cylinder)."""

    template = "flu_rotating_vessel"; difficulty = "hard"; tags = ["fluids", "rotation", "pressure"]
    NAMES = "w r"
    POOL = [(w, r) for w in (5, 10, 15, 20) for r in (4, 6, 8, 10, 12, 20) if (R(w * r, 100)**2 * 5).q in (1, 2, 5)]
    STEM = (r"A tall cylindrical vessel of radius $<r>\,\text{cm}$, partly filled with a liquid, rotates about its vertical axis at $<w>\,\text{rad/s}$. The liquid rotates with "
            r"it, does not spill, and covers the whole base. Taking $g=10\,\text{m/s}^2$, the liquid stands higher at the wall than on the axis by (in cm)")
    CONCEPT = r"$\Delta h=\dfrac{\omega^2r^2}{2g}$, because the pressure at radius $x$ rises by $\dfrac12\rho\omega^2x^2$."
    STEPS = [("Speed at the wall", r"$\omega r=<w>\cdot\dfrac{<r>}{100}=<v>\,\text{m/s}$."),
             ("Height difference", r"$\Delta h=\dfrac{\left(<v>\right)^2}{2\cdot10}\,\text{m}=<ans>\,\text{cm}$.")]

    def solve(self, p):
        v = p.w * p.r / 100; x = v**2 * 5
        return x, [2 * x, x / 2, 4 * x, x / 4], {"v": v}


class P08RotatingTube(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2022 JEE-P08-0058: force of the liquid on
    the far end of a horizontal tube rotating about one end)."""

    template = "flu_rotating_tube"; difficulty = "medium"; tags = ["fluids", "rotation", "force"]
    NAMES = "L m w"
    POOL = [(L, m, w) for L in (40, 60, 80, 100) for m in (200, 300, 500) for w in (4, 5, 6, 10) if (R(L * m * w * w, 200000)).q in (1, 2)]
    STEM = (r"A narrow tube of length $<L>\,\text{cm}$ is completely filled with $<m>\,\text{g}$ of an incompressible liquid and closed at both ends. It rotates in a "
            r"horizontal plane about one of its ends at $<w>\,\text{rad/s}$. The force of the liquid on the closed far end is (in N)")
    CONCEPT = r"The far end supplies the centripetal force of the whole liquid, whose centre of mass is at $\dfrac L2$: $F=\dfrac{m\omega^2L}{2}$."
    STEPS = [("Data", r"$m=<mk>\,\text{kg}$ and the centre of mass moves in a circle of radius $\dfrac{<Lm>}{2}\,\text{m}$."),
             ("Force", r"$F=<mk>\cdot<w>^2\cdot\dfrac{<Lm>}{2}=<ans>\,\text{N}$.")]

    def solve(self, p):
        x = p.m / 1000 * p.w**2 * p.L / 200
        return x, [2 * x, x * R(2, 3), x / 2, 4 * x], {"mk": p.m / 1000, "Lm": p.L / 100}


class P08BubbleRises(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-P08-0002 and 2023 0039: volume of
    an air bubble at the surface of a lake)."""

    template = "flu_bubble_rises"; difficulty = "medium"; tags = ["fluids", "pressure", "air-bubble"]
    NAMES = "V d t1 t2"
    POOL = [(V, d, t1, t2) for V in (2, 3, 4, 5, 6) for d in (10, 15, 20, 25, 30) for t1, t2 in ((7, 7), (17, 17), (7, 35), (22, 22), (7, 21))
            if (R(V) * (1 + R(d, 10)) * R(273 + t2, 273 + t1)).q in (1, 2)]
    STEM = (r"An air bubble has a volume of $<V>\,\text{cm}^3$ at a depth of $<d>\,\text{m}$ in a lake, where the temperature is $<t1>^\circ\text{C}$. It rises to the surface, "
            r"where the temperature is $<t2>^\circ\text{C}$. The atmospheric pressure is $10^5\,\text{Pa}$, the density of water is $1000\,\text{kg/m}^3$ and "
            r"$g=10\,\text{m/s}^2$. Neglecting surface tension, its volume at the surface is (in $\text{cm}^3$)")
    CONCEPT = r"The pressure at depth $h$ is $P_0+\rho gh$, and for a fixed amount of air $\dfrac{PV}{T}$ is constant."
    STEPS = [("Pressure at the depth", r"$P_1=10^5+10^4\cdot<d>=<k>\times10^5\,\text{Pa}$."),
             ("Volume at the surface", r"$V_2=<V>\cdot<k>\cdot\dfrac{273+<t2>}{273+<t1>}=<ans>\,\text{cm}^3$.")]

    def solve(self, p):
        k = 1 + p.d / 10; T = (273 + p.t2) / (273 + p.t1)
        return p.V * k * T, [p.V * (k - 1) * T, p.V * (k + 1) * T, p.V * k / T, p.V * T, p.V * k], {"k": k}


# ── Buoyancy and floating bodies ─────────────────────────────────────────────

class P08SubmergedHeight(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-P08-0004: submerged height of a
    floating block; WBJEE 2022 WBJEE-SOLVED-013: density from the submerged part)."""

    template = "flu_submerged_height"; difficulty = "easy"; tags = ["fluids", "buoyancy", "floating"]
    NAMES = "rb rl H"
    POOL = [(b, l, H) for b in (400, 500, 600, 750, 800) for l in (1000, 1200, 1250) for H in (12, 15, 20, 24, 30) if (b * H) % l == 0]
    STEM = (r"A cubical block of side $<H>\,\text{cm}$ and density $<rb>\,\text{kg/m}^3$ floats upright in a liquid of density $<rl>\,\text{kg/m}^3$. The depth of its "
            r"submerged part is (in cm)")
    CONCEPT = r"A floating body displaces its own weight of liquid: $\rho_bAHg=\rho_lAyg$."
    STEPS = [("Submerged fraction", r"$\dfrac yH=\dfrac{\rho_b}{\rho_l}=\dfrac{<rb>}{<rl>}$."),
             ("Submerged depth", r"$y=<H>\cdot\dfrac{<rb>}{<rl>}=<ans>\,\text{cm}$.")]

    def solve(self, p):
        y = p.H * p.rb / p.rl
        return y, [p.H - y, y / 2, p.H, (p.H + y) / 2, p.H * p.rl / p.rb], {}


class P08VolumeOutside(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2025 JEE-P08-0013: volume of a floating
    cube outside the water)."""

    template = "flu_volume_outside"; difficulty = "easy"; tags = ["fluids", "buoyancy", "floating"]
    NAMES = "m edge rho"
    POOL = [(m, e, r) for e in (5, 10, 20) for m in (60, 75, 90, 300, 480, 600, 750, 2400, 5000, 6000) for r in ("0.8", "1", "1.2") if R(m) / R(r) < e**3 and (R(m) / R(r)).q == 1
            and R(m) / R(r) > R(e**3, 5)]
    STEM = (r"A solid cube of mass $<m>\,\text{g}$ and edge $<edge>\,\text{cm}$ floats in a liquid of density $<rho>\,\text{g/cm}^3$. The volume of the cube above the "
            r"liquid surface is (in $\text{cm}^3$)")
    CONCEPT = r"The displaced liquid has the mass of the floating body."
    STEPS = [("Submerged volume", r"$V_s=\dfrac{<m>}{<rho>}=<Vs>\,\text{cm}^3$."),
             ("Volume above the surface", r"$V=<edge>^3-<Vs>=<ans>\,\text{cm}^3$.")]

    def solve(self, p):
        s = p.m / p.rho; V = p.edge**3
        return V - s, [s, V, V - s / 2, p.m, V - 2 * s, V + s], {"Vs": s}


class P08ExtraLoadDepth(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-P08-0010: mass of a coin that sinks
    a floating cube a little further)."""

    template = "flu_extra_load_depth"; difficulty = "easy"; tags = ["fluids", "buoyancy", "floating"]
    NAMES = "edge y"
    POOL = [(e, y) for e in (10, 12, 15, 20) for y in ("0.5", "1.5", "2", "2.5") if (R(e)**2 * R(y)).q == 1]
    STEM = (r"A wooden cube of edge $<edge>\,\text{cm}$ floats upright in water of density $1\,\text{g/cm}^3$. When a small metal piece is placed on it, the cube sinks a further "
            r"$<y>\,\text{cm}$ and still floats with its top above water. The mass of the metal piece is (in g)")
    CONCEPT = r"The extra displaced water has the mass of the added load: $m=\rho_wA\,\Delta y$."
    STEPS = [("Extra displaced volume", r"$A\,\Delta y=<edge>^2\cdot<y>=<ans>\,\text{cm}^3$."), ("Mass", r"$m=1\cdot<ans>=<ans>\,\text{g}$.")]

    def solve(self, p):
        x = p.edge**2 * p.y
        return x, [p.edge * p.y, p.edge**2 * (p.y + 1), p.edge**2, x / 2, 4 * p.edge * p.y, 2 * x], {}


class P08MaxLoad(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2019 JEE-P08-0075: greatest load that a
    floating block carries without going under)."""

    template = "flu_max_load"; difficulty = "medium"; tags = ["fluids", "buoyancy", "floating"]
    NAMES = "side f"
    POOL = [(s, f) for s in (20, 40, 50, 100) for f in (20, 25, 40, 60, 75, 80) if (R(s)**3 * (100 - f) / 10**5).q in (1, 2)]
    STEM = (r"A cubical block of side $<side>\,\text{cm}$ floats upright on water of density $1000\,\text{kg/m}^3$ with $<f>\%$ of its volume under water. The greatest mass that "
            r"can rest on the block without its top going under water is (in kg)")
    CONCEPT = r"At the limit the whole block is submerged, and the extra buoyant force carries the load."
    STEPS = [("Volume still above water", r"$\left(1-\dfrac{<f>}{100}\right)\cdot\left(\dfrac{<side>}{100}\right)^3=<Vo>\,\text{m}^3$."),
             ("Greatest load", r"$m=1000\cdot<Vo>=<ans>\,\text{kg}$.")]

    def solve(self, p):
        V = (p.side / 100)**3; x = 1000 * V * (1 - p.f / 100)
        return x, [1000 * V * p.f / 100, 1000 * V, x / 2, 2 * x], {"Vo": x / 1000}


class P08HollowSphere(_P08Table):
    """Tier 1 — PYQ-backed (JELET 2026 Q65, JEE Main 2024 JEE-P08-0026 and 2020
    0071: concentric cavity of a shell that just floats)."""

    template = "flu_hollow_sphere"; difficulty = "hard"; tags = ["fluids", "buoyancy", "shell"]
    NAMES = "u w Ro"
    POOL = [(u, w, k * n) for (u, w), k in (((8, 7), 2), ((27, 19), 3), ((27, 26), 3), ((64, 37), 4), ((125, 61), 5), ((125, 98), 5)) for n in (2, 3, 4)]
    STEM = (r"A spherical shell of outer radius $<Ro>\,\text{cm}$ has a concentric spherical cavity. The relative density of its material is $\dfrac{<u>}{<w>}$. The shell "
            r"just floats when fully submerged in water. The radius of the cavity is (in cm)")
    CONCEPT = r"The weight equals the weight of the displaced water: $\sigma(R^3-r^3)=R^3$."
    STEPS = [("Volume ratio", r"$\left(\dfrac rR\right)^3=1-\dfrac1\sigma=1-\dfrac{<w>}{<u>}=<c>$."),
             ("Cavity radius", r"$r=<Ro>\cdot<k>=<ans>\,\text{cm}$.")]

    def solve(self, p):
        c = 1 - p.w / p.u; k = sp.cbrt(c)
        return p.Ro * k, [p.Ro * (1 - k), p.Ro * c, p.Ro * p.w / p.u, p.Ro * k**2, p.Ro * (1 + k) / 2], {"c": c, "k": k}


class P08VariableDensity(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2020 JEE-P08-0072: least density of a
    liquid in which a sphere of radially varying density floats)."""

    template = "flu_variable_density"; difficulty = "hard"; tags = ["fluids", "buoyancy", "integration"]
    NAMES = "q n"
    POOL = [(q, n) for q in (2, 3, 4, 5) for n in (2, 3, 4, 5)]
    STEM = (r"The density of a solid sphere of radius $R$ at a distance $r$ from its centre is $\rho(r)=\rho_0\left(1-\dfrac{r^{<n>}}{<q>R^{<n>}}\right)$. The least density of a "
            r"liquid in which the sphere can float is $k\rho_0$. The value of $k$ is")
    CONCEPT = r"The sphere floats if the liquid is at least as dense as the sphere is on average: $\bar\rho=\dfrac{3}{R^3}\int_0^R\rho(r)\,r^2\,dr$."
    STEPS = [("Integrate", r"$\bar\rho=\dfrac{3\rho_0}{R^3}\left(\dfrac{R^3}{3}-\dfrac{R^3}{<q>\cdot<n3>}\right)$."),
             ("Average density", r"$\bar\rho=\left(1-\dfrac{3}{<q>\cdot<n3>}\right)\rho_0=<ans>\rho_0$.")]

    def solve(self, p):
        x = 1 - 3 / (p.q * (p.n + 3))
        return x, [1 - 1 / p.q, 1 - 1 / (p.q * (p.n + 1)), 1 - 2 / (p.q * (p.n + 2)), 1 - x, 1 - 1 / (p.q * (p.n + 3)), 1 - 1 / (2 * p.q)], {"n3": p.n + 3}


class P08TwoLiquidCylinder(_P08Table):
    """Tier 1 — PYQ-backed (JELET 2025 q056: density of a cylinder floating
    across the boundary of two liquids)."""

    template = "flu_two_liquid_cylinder"; difficulty = "medium"; tags = ["fluids", "buoyancy", "two-liquids"]
    NAMES = "r1 r2 L y"
    POOL = [(r1, r2, L, y) for r1, r2 in ((800, 1000), (700, 1000), (800, 1200), (900, 1400)) for L in (10, 20, 25) for y in (4, 5, 8, 12, 15) if 5 * y > L and y < L
            and 2 * y != L and ((r2 - r1) * y) % L == 0]
    STEM = (r"A tall vessel holds two liquids that do not mix, of densities $<r1>\,\text{kg/m}^3$ and $<r2>\,\text{kg/m}^3$. A solid cylinder of length $<L>\,\text{cm}$ floats "
            r"with its axis vertical, $<y>\,\text{cm}$ of its length being in the denser liquid and the rest in the other liquid. The density of the cylinder is (in $\text{kg/m}^3$)")
    CONCEPT = r"The weight equals the sum of the two buoyant forces: $\rho L=\rho_1(L-y)+\rho_2y$."
    STEPS = [("Length in the lighter liquid", r"$<L>-<y>=<z>\,\text{cm}$."),
             ("Density", r"$\rho=\dfrac{<r1>\cdot<z>+<r2>\cdot<y>}{<L>}=<ans>\,\text{kg/m}^3$.")]

    def solve(self, p):
        z = p.L - p.y
        return (p.r1 * z + p.r2 * p.y) / p.L, [(p.r1 * p.y + p.r2 * z) / p.L, (p.r1 + p.r2) / 2, p.r1, p.r2, p.r2 * p.y / p.L, p.r1 + p.r2], {"z": z}


class P08OilLayer(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2019 JEE-P08-0079: density of an oil from
    the change of the part of a block under water)."""

    template = "flu_oil_layer"; difficulty = "medium"; tags = ["fluids", "buoyancy", "two-liquids"]
    NAMES = "f1 f2"
    POOL = [(a, b) for a in (60, 70, 75, 80, 84, 85, 90, 95) for b in (20, 25, 40, 50, 60, 70, 75) if b < a and (a, b) != (80, 50)
            and (R(1000 * (a - b), 100 - b)).q == 1 and 500 <= R(1000 * (a - b), 100 - b) <= 950]
    STEM = (r"A wooden block floats in water of density $1000\,\text{kg/m}^3$ with $<f1>\%$ of its volume submerged. Oil is poured on the water until it just covers the top of "
            r"the block. Now $<f2>\%$ of the volume of the block is in water and the rest is in oil. The density of the oil is (in $\text{kg/m}^3$)")
    CONCEPT = r"The weight of the block does not change, so the total buoyant force is the same in both cases."
    STEPS = [("Density of the block", r"$\rho_b=\dfrac{<f1>}{100}\cdot1000=<rb>\,\text{kg/m}^3$."),
             ("With oil", r"$<rb>=\dfrac{<f2>}{100}\cdot1000+\left(1-\dfrac{<f2>}{100}\right)\rho_o$, so $\rho_o=<ans>\,\text{kg/m}^3$.")]

    def solve(self, p):
        return 1000 * (p.f1 - p.f2) / (100 - p.f2), [10 * p.f1, 10 * (p.f1 - p.f2), 1000 * p.f2 / p.f1, 10 * p.f2, 10 * (100 - p.f2), 1000], {"rb": 10 * p.f1}


class P08InterfaceRatio(_P08Table):
    """Tier 1 — PYQ-backed (WBJEE 2025 Physics Q33: solid floating at the
    boundary of water and mercury, ratio of the two parts of its volume)."""

    template = "flu_interface_ratio"; difficulty = "medium"; tags = ["fluids", "buoyancy", "two-liquids"]
    NAMES = "r r1 r2"
    POOL = [(r, a, b) for r in (1200, 1500, 2700, 4000, 7000, 7600, 7800) for a, b in ((1000, 13600), (800, 13600), (1000, 1600), (900, 3000)) if a < r < b
            and R(b - r, r - a).q <= 12 and R(b - r, r - a) != 1]
    STEM = (r"A solid of density $<r>\,\text{kg/m}^3$ floats, completely covered, at the boundary of two liquids of densities $<r1>\,\text{kg/m}^3$ and "
            r"$<r2>\,\text{kg/m}^3$. The ratio (volume in the lighter liquid) : (volume in the denser liquid) is")
    CONCEPT = r"$\rho(V_1+V_2)=\rho_1V_1+\rho_2V_2$."
    STEPS = [("Collect the volumes", r"$V_1(\rho-\rho_1)=V_2(\rho_2-\rho)$."),
             ("Ratio", r"$\dfrac{V_1}{V_2}=\dfrac{<r2>-<r>}{<r>-<r1>}=<ans>$.")]

    def solve(self, p):
        x = (p.r2 - p.r) / (p.r - p.r1)
        return x, [1 / x, p.r2 / p.r1, (p.r2 - p.r) / (p.r2 - p.r1), (p.r - p.r1) / (p.r2 - p.r1)], {}


class P08IceMelts(_P08Table):
    """Tier 1 — PYQ-backed (JELET 2022 q063: change of level when ice floating
    in a liquid of another density melts; ice holding a stone, cork or air is
    the standard extension)."""

    template = "flu_ice_melts"; difficulty = "medium"; tags = ["fluids", "buoyancy", "ice"]
    NAMES = "liq thing"
    POOL = [(d, "") for d in (950, 1050, 1100, 1200, 1250)] + [(1000, t) for t in ("a small stone", "a piece of cork", "a bubble of air", "a steel ball")]
    WORDS = [r"\text{higher than before}", r"\text{lower than before}", r"\text{the same as before}", r"\text{higher or lower, depending on the mass of the ice}"]
    PURE = (r"A piece of pure ice floats in a liquid of density $<liq>\,\text{kg/m}^3$ in a beaker. The density of water is $1000\,\text{kg/m}^3$, and the volumes of the liquid "
            r"and the melted ice simply add. After all the ice has melted, the level in the beaker is")
    LOADED = (r"A piece of ice with $\text{<thing>}$ frozen inside it floats in a beaker of water. After all the ice has "
              r"melted, the level of the water is")
    LOADED_AIR = (r"A piece of ice with $\text{<thing>}$ frozen inside it floats in a beaker of water. The mass and any buoyancy of trapped air are negligible. After all the ice has "
                  r"melted, the level of the water is")
    CONCEPT = r"Compare the volume displaced while floating with the volume present after melting."

    def stem_text(self, p):
        if not p.thing:
            return self.PURE
        return self.LOADED_AIR if p.thing == "a bubble of air" else self.LOADED

    def solve(self, p):
        i = {"a small stone": 1, "a steel ball": 1}.get(p.thing, 2) if p.thing else (0 if p.liq > 1000 else 1 if p.liq < 1000 else 2)
        return self.WORDS[i], [], {}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, [gold] + [w for w in self.WORDS if w != gold], [0])

    def make(self, rng: SeededRNG):
        out = super().make(rng)
        liq, thing = out["dedup_key"]
        gold = self.solve(SimpleNamespace(liq=liq, thing=thing))[0]
        if not thing:
            why = "greater than" if liq > 1000 else "less than"
            body = [("While floating", rf"Ice of mass $m$ displaces the volume $\dfrac{{m}}{{{liq}}}$."),
                    ("After melting", rf"It becomes water of volume $\dfrac{{m}}{{1000}}$, which is {why} $\dfrac{{m}}{{{liq}}}$, so the level is ${gold}$.")]
        elif thing in ("a small stone", "a steel ball"):
            body = [("While floating", rf"The ice carries {thing}, so water of the full weight of {thing} is displaced for it."),
                    ("After melting", rf"The sunken object displaces only its own volume, which is less because it is denser than water. The level is ${gold}$.")]
        else:
            body = [("The ice itself", "The melted ice fills exactly the volume that its weight displaced."),
                    ("The enclosed part", rf"After melting, {thing} displaces the same water as before (cork still floats, air has no weight). The level is ${gold}$.")]
        out["solution"]["steps"] = [{"stepNumber": i, "title": t, "bodyLatex": b} for i, (t, b) in enumerate(body, start=1)]
        return out


class P08BoatStone(_P08Table):
    """Tier 2 — canonical in-scope gap (Archimedes' principle: level of a small
    pond when a stone is dropped from a boat into the water)."""

    template = "flu_boat_stone"; difficulty = "hard"; tags = ["fluids", "buoyancy", "floating"]
    NAMES = "m rho S"
    POOL = [(m, r, s) for m in (60, 90, 120, 150, 180, 200) for r in (2000, 2500, 3000) for s in (3, 4, 5, 6, 12) if (R(m) * (1 - R(1000, r)) / s).q in (1, 2)]
    STEM = (r"A boat carrying a stone of mass $<m>\,\text{kg}$ and density $<rho>\,\text{kg/m}^3$ floats in a tank of surface area $<S>\,\text{m}^2$ filled with water of density "
            r"$1000\,\text{kg/m}^3$. The stone is dropped into the water and sinks. The water level in the tank falls by (in mm)")
    CONCEPT = r"In the boat the stone displaces its weight of water. On the bottom it displaces only its own volume."
    STEPS = [("Displaced volumes", r"Before: $\dfrac{<m>}{1000}\,\text{m}^3$. After: $\dfrac{<m>}{<rho>}\,\text{m}^3$."),
             ("Fall of the level", r"$\Delta h=\dfrac{1}{<S>}\left(\dfrac{<m>}{1000}-\dfrac{<m>}{<rho>}\right)\,\text{m}=<ans>\,\text{mm}$.")]

    def solve(self, p):
        a, b = p.m / p.S, p.m * 1000 / p.rho / p.S
        return a - b, [a, b, a + b, (a - b) / 2], {}


class P08EqualWeights(_P08Table):
    """Tier 1 — PYQ-backed (JELET 2023 q055: two solids of equal weight but
    different density weighed under water)."""

    template = "flu_equal_weights"; difficulty = "medium"; tags = ["fluids", "archimedes", "apparent-weight"]
    NAMES = "W d1 d2"
    POOL = [(W, a, b) for W in (24, 30, 36, 40, 60) for a in (6, 8, 10) for b in ("2.5", 3, 4, 5) if (R(W) / R(b) - R(W, a)).q in (1, 2)]
    STEM = (r"Two solids $X$ and $Y$ each weigh $<W>\,\text{N}$ in air. Their relative densities are $<d1>$ and $<d2>$ respectively. When both are fully immersed in water, the "
            r"apparent weight of $X$ exceeds that of $Y$ by (in N)")
    CONCEPT = r"The loss of weight in water is $\dfrac{W}{d}$ for a solid of relative density $d$."
    STEPS = [("Losses of weight", r"$X$ loses $\dfrac{<W>}{<d1>}=<l1>\,\text{N}$ and $Y$ loses $\dfrac{<W>}{<d2>}=<l2>\,\text{N}$."),
             ("Difference", r"$<l2>-<l1>=<ans>\,\text{N}$ in favour of the denser solid $X$.")]

    def solve(self, p):
        a, b = p.W / p.d1, p.W / p.d2
        return b - a, [a, b, a + b, p.d1 - p.d2, p.W - b], {"l1": a, "l2": b}


class P08SinkingAcceleration(_P08Table):
    """Tier 1 — PYQ-backed (JELET 2025 q048: acceleration of a stone of given
    relative density sinking in a lake without viscous drag)."""

    template = "flu_sinking_acceleration"; difficulty = "easy"; tags = ["fluids", "buoyancy", "acceleration"]
    NAMES = "s"
    POOL = [(s,) for s in ("1.25", "1.6", "2", "2.5", "4", "5", "8", "10")]
    STEM = (r"A solid ball of relative density $<s>$ is released from rest deep inside a lake. Viscous forces and the added mass of the water are ignored. Taking "
            r"$g=10\,\text{m/s}^2$, the ball sinks with an acceleration of (in $\text{m/s}^2$)")
    CONCEPT = r"$ma=mg-\dfrac{m}{\sigma}g$, because the displaced water has the mass $\dfrac m\sigma$."
    STEPS = [("Net force per unit mass", r"$a=g\left(1-\dfrac1\sigma\right)$."), ("Substitute", r"$a=10\left(1-\dfrac{1}{<s>}\right)=<ans>\,\text{m/s}^2$.")]

    def solve(self, p):
        return 10 * (1 - 1 / p.s), [10 / p.s, 10 * (1 + 1 / p.s), 10, 10 * (p.s - 1), 5 * (1 - 1 / p.s)], {}


class P08FloatOscillation(_P08Table):
    """Tier 1 — PYQ-backed (JELET 2024 q056: small vertical oscillation of a
    floating cylinder)."""

    template = "flu_float_oscillation"; difficulty = "hard"; tags = ["fluids", "buoyancy", "oscillation"]
    NAMES = "H rb rl"
    POOL = [(H, b, l) for H in (5, 8, 10, 15, 16, 20, 25, 40, 50, 60, 80) for b in (500, 600, 640, 750, 800, 900) for l in (800, 1000, 1200, 1250) if b < l
            and (1000 * R(l, b * H)).is_Rational and sp.sqrt(1000 * R(l, b * H)).is_Rational]
    STEM = (r"A solid cylinder of height $<H>\,\text{cm}$ and density $<rb>\,\text{kg/m}^3$ floats upright in a large tank of liquid of density $<rl>\,\text{kg/m}^3$. It is pushed "
            r"down slightly and released. Taking $g=10\,\text{m/s}^2$ and neglecting viscosity and the motion of the liquid, the angular frequency of its oscillation is (in rad/s)")
    CONCEPT = r"An extra depth $x$ gives the restoring force $\rho_lAgx$, so $\omega=\sqrt{\dfrac{\rho_lg}{\rho_bH}}$."
    STEPS = [("Equation of motion", r"$\rho_bAH\ddot x=-\rho_lAgx$."),
             ("Angular frequency", r"$\omega^2=\dfrac{<rl>\cdot10}{<rb>\cdot<Hm>}=<w2>\,\text{s}^{-2}$, so $\omega=<ans>\,\text{rad/s}$.")]

    def solve(self, p):
        w2 = p.rl * 1000 / (p.rb * p.H); w = sp.sqrt(w2)
        return w, [w / 2, 2 * w, w2 / 10, w2], {"w2": w2, "Hm": p.H / 100}


class P08BubbleMass(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2020 JEE-P08-0069: mass of a bubble from
    its upward acceleration in water)."""

    template = "flu_bubble_mass"; difficulty = "medium"; tags = ["fluids", "buoyancy", "acceleration"]
    NAMES = "V acc"
    POOL = [(V, f) for V in (6, 12, 18, 24, 30, 36, 60) for f in ("2", "2.5", "5", "10") if (R(V) * 10 / (10 + R(f))).q == 1]
    STEM = (r"A hollow plastic ball of volume $<V>\,\text{cm}^3$ is released deep inside water of density $1\,\text{g/cm}^3$ and moves up with an acceleration of $<acc>\,\text{m/s}^2$. The "
            r"drag and the added mass of the water are ignored, and $g=10\,\text{m/s}^2$. The mass of the ball is (in g)")
    CONCEPT = r"$\rho_wVg-mg=ma$, so $m=\dfrac{\rho_wVg}{g+a}$."
    STEPS = [("Displaced water", r"$\rho_wV=<V>\,\text{g}$."), ("Mass", r"$m=\dfrac{<V>\cdot10}{10+<acc>}=<ans>\,\text{g}$.")]

    def solve(self, p):
        return p.V * 10 / (10 + p.acc), [p.V, p.V * (10 - p.acc) / 10, p.V * p.acc / 10, p.V * (10 + p.acc) / 10, p.V * p.acc / (10 + p.acc)], {}


class P08WarmWaterFloat(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2020 JEE-P08-0068: density ratio of water at
    two temperatures from the height of a floating cylinder)."""

    template = "flu_warm_water_float"; difficulty = "medium"; tags = ["fluids", "buoyancy", "density"]
    NAMES = "L x1 x2"
    POOL = [(L, a, b) for L in (50, 60, 80, 120) for a in (10, 12, 15, 20) for b in (6, 8, 9, 11, 14, 16, 18) if abs(a - b) in (2, 3, 4)]
    STEM = (r"A uniform cylinder of length $<L>\,\text{cm}$, whose own expansion is negligible, floats upright in a liquid with $<x1>\,\text{cm}$ above the surface at temperature "
            r"$t_1$ and $<x2>\,\text{cm}$ above the surface at temperature $t_2$. The ratio (density of the liquid at $t_2$) : (density at $t_1$) is")
    CONCEPT = r"The weight is constant, so (density of the liquid) $\times$ (submerged length) is constant."
    STEPS = [("Submerged lengths", r"$<L>-<x1>=<s1>\,\text{cm}$ and $<L>-<x2>=<s2>\,\text{cm}$."), ("Ratio", r"$\rho_1\cdot<s1>=\rho_2\cdot<s2>$ gives $\dfrac{\rho_2}{\rho_1}=\dfrac{<s1>}{<s2>}$.")]

    def solve(self, p):
        a, b = p.L - p.x1, p.L - p.x2
        return a / b, [b / a, p.x1 / p.x2, p.x2 / p.x1, p.L / b, a / p.L, b / p.L, p.L / a], {"s1": a, "s2": b}


class P08RodBalance(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2025 JEE-P08-0021: cube on a balanced rod,
    partly immersed in water)."""

    template = "flu_rod_balance"; difficulty = "hard"; tags = ["fluids", "buoyancy", "moments"]
    NAMES = "edge x m y f"
    POOL = [(e, x, m, y, f) for e in (5, 6, 10) for x in (4, 5, 8, 10) for m in (150, 200, 250, 300, 400) for y in (20, 30, 40) for f in (40, 50, 75)
            if (m * y) % x == 0 and (e**3 * f) % 100 == 0 and R(m * y, x) + R(e**3 * f, 100) > 2 * e**3 and R(m * y, x) < 9 * e**3]
    STEM = (r"A light rod rests on a knife edge. A solid cube of edge $<edge>\,\text{cm}$ hangs from it at $<x>\,\text{cm}$ from the knife edge, and a mass of $<m>\,\text{g}$ hangs on the other "
            r"side at $<y>\,\text{cm}$ from the knife edge. The rod is horizontal when $<f>\%$ of the volume of the cube is under water of density $1\,\text{g/cm}^3$. The mass of the "
            r"cube is (in g)")
    CONCEPT = r"The moments balance with the apparent weight of the cube: $(M-\rho_wV_s)x=my$."
    STEPS = [("Submerged volume", r"$V_s=\dfrac{<f>}{100}\cdot<edge>^3=<Vs>\,\text{cm}^3$, so the buoyancy supports $<Vs>\,\text{g}$."),
             ("Balance of moments", r"$(M-<Vs>)\cdot<x>=<m>\cdot<y>$, so $M=<q>+<Vs>=<ans>\,\text{g}$.")]

    def solve(self, p):
        s = p.f * p.edge**3 / 100; q = p.m * p.y / p.x
        return q + s, [q, q - s, q + p.edge**3, q + 2 * s, q + s / 2], {"Vs": s, "q": q}


class P08LiquidByWeighing(_P08Table):
    """Tier 2 — canonical in-scope gap (Archimedes' principle: relative density
    of a liquid from weighings in air, water and the liquid)."""

    template = "flu_liquid_by_weighing"; difficulty = "easy"; tags = ["fluids", "archimedes", "relative-density"]
    NAMES = "W1 W2 W3"
    POOL = [(a, a - w, a - l) for a in (40, 50, 60, 75) for w in (10, 20, 25) for l in (8, 9, 12, 15, 16, 18, 22, 24, 30) if l != w and R(l, w) < 2 and R(l, w) > R(3, 5)]
    STEM = (r"A solid weighs $<W1>\,\text{N}$ in air, $<W2>\,\text{N}$ when fully immersed in water and $<W3>\,\text{N}$ when fully immersed in a liquid. The relative density of the liquid is")
    CONCEPT = r"The loss of weight is proportional to the density of the liquid, because the displaced volume is the same."
    STEPS = [("Losses of weight", r"In water $<W1>-<W2>=<lw>\,\text{N}$ and in the liquid $<W1>-<W3>=<ll>\,\text{N}$."), ("Relative density", r"$\dfrac{<ll>}{<lw>}=<ans>$.")]

    def solve(self, p):
        w, l = p.W1 - p.W2, p.W1 - p.W3
        return l / w, [w / l, p.W3 / p.W2, p.W2 / p.W3, p.W1 / w, p.W1 / l], {"lw": w, "ll": l}


class P08SolidByWeighing(_P08Table):
    """Tier 2 — canonical in-scope gap (Archimedes' principle: density of a solid
    from its weights in air and in water)."""

    template = "flu_solid_by_weighing"; difficulty = "easy"; tags = ["fluids", "archimedes", "density"]
    NAMES = "W1 W2"
    POOL = [(a, a - l) for a in (20, 24, 30, 36, 40, 45, 54, 60) for l in (4, 5, 6, 8, 10, 12, 15) if a - l > 0 and (R(1000 * a, l)).q == 1 and a > 2 * l]
    STEM = (r"A metal piece weighs $<W1>\,\text{N}$ in air and $<W2>\,\text{N}$ when fully immersed in water of density $1000\,\text{kg/m}^3$. The density of the metal is (in $\text{kg/m}^3$)")
    CONCEPT = r"$\rho=\rho_w\cdot\dfrac{\text{weight in air}}{\text{loss of weight in water}}$."
    STEPS = [("Loss of weight", r"$<W1>-<W2>=<lo>\,\text{N}$."), ("Density", r"$\rho=1000\cdot\dfrac{<W1>}{<lo>}=<ans>\,\text{kg/m}^3$.")]

    def solve(self, p):
        l = p.W1 - p.W2
        return 1000 * p.W1 / l, [1000 * p.W2 / l, 1000 * (p.W1 + l) / l, 1000 * (p.W1 + p.W2) / l, 500 * p.W1 / l], {"lo": l}


class P08FloatTwoLiquids(_P08Table):
    """Tier 2 — canonical in-scope gap (law of floatation: density of a liquid
    from the submerged fractions of one body in water and in the liquid)."""

    template = "flu_float_two_liquids"; difficulty = "easy"; tags = ["fluids", "buoyancy", "floating"]
    NAMES = "f1 f2"
    POOL = [(a, b) for a in (40, 45, 48, 54, 60, 64, 72, 75) for b in (32, 36, 40, 50, 60, 75, 80) if a != b and (R(1000 * a, b)).q == 1 and 600 <= R(1000 * a, b) <= 1800]
    STEM = (r"A body floats in water of density $1000\,\text{kg/m}^3$ with $<f1>\%$ of its volume submerged. In another liquid the same body floats with $<f2>\%$ of its volume submerged. "
            r"The density of this liquid is (in $\text{kg/m}^3$)")
    CONCEPT = r"The weight of the displaced liquid is the same in both cases: $\rho_wf_1=\rho_lf_2$."
    STEPS = [("Balance", r"$1000\cdot<f1>=\rho_l\cdot<f2>$."), ("Density", r"$\rho_l=\dfrac{1000\cdot<f1>}{<f2>}=<ans>\,\text{kg/m}^3$.")]

    def solve(self, p):
        return 1000 * p.f1 / p.f2, [1000 * p.f2 / p.f1, 10 * p.f1, 10 * p.f2, 1000 * (100 - p.f1) / (100 - p.f2)], {}


# ── Continuity, Bernoulli's theorem and efflux ───────────────────────────────

class P08HoseHoles(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-P08-0003: speed of water from the
    perforations of a spray gun)."""

    template = "flu_hose_holes"; difficulty = "easy"; tags = ["fluids", "continuity"]
    NAMES = "area v n hole"
    POOL = [(s, v, n, h) for s in (6, 12, 18, 24) for v in (40, 60, 80, 100) for n in (12, 20, 25, 40) for h in (4, 5, 6, 8)
            if R(s * v, n * h).q == 1 and 3 <= s * v // (n * h) <= 20]
    STEM = (r"Water moves at $<v>\,\text{cm/s}$ in a hose of cross-sectional area $<area>\,\text{cm}^2$ and leaves through a nozzle with $<n>$ equal holes, each of area "
            r"$<hole>\,\text{mm}^2$. The speed of the water leaving each hole is (in m/s)")
    CONCEPT = r"Equation of continuity: $Av=nav'$."
    STEPS = [("Total area of the holes", r"$na=<n>\cdot<hole>=<tot>\,\text{mm}^2$."),
             ("Speed", r"$v'=\dfrac{<area>\cdot100\cdot<v>}{<tot>}\,\text{cm/s}=<ans>\,\text{m/s}$.")]

    def solve(self, p):
        x = p.area * p.v / (p.n * p.hole)
        return x, [x / 10, 10 * x, x / 2, 2 * x], {"tot": p.n * p.hole}


class P08PipeSpeedRatio(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2020 JEE-P08-0067: ratio of least and
    greatest speeds in a pipe of varying diameter)."""

    template = "flu_pipe_speed_ratio"; difficulty = "easy"; tags = ["fluids", "continuity", "ratio"]
    NAMES = "D d"
    POOL = [(6, 4), (5, 2), (10, 4), (8, 6), (9, 6), (5, 4), (10, 8), (7, 5), (6, 5), (12, 9), (5, 3), (10, 6)]
    STEM = (r"An ideal liquid flows steadily through a pipe whose diameter varies between a greatest value of $<D>\,\text{cm}$ and a least value of $<d>\,\text{cm}$. "
            r"The ratio (least speed) : (greatest speed) of the liquid is")
    CONCEPT = r"$Av$ is constant and $A\propto D^2$, so $v\propto\dfrac{1}{D^2}$."
    STEPS = [("Where the speeds occur", "The speed is least at the widest part and greatest at the narrowest part."),
             ("Ratio", r"$\left(\dfrac{<d>}{<D>}\right)^2=<ans>$.")]

    def solve(self, p):
        k = p.d / p.D
        return k**2, [k, 1 / k**2, 1 / k, k**4, k**3], {}


class P08TankLevelRate(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2023 JEE-P08-0041: rate of fall of the water
    level in a tank while a tap is open)."""

    template = "flu_tank_level_rate"; difficulty = "easy"; tags = ["fluids", "continuity"]
    NAMES = "S tap v"
    POOL = [(s, t, v) for s in (500, 600, 800, 1200, 1500) for t in (100, 200, 300, 400) for v in (40, 50, 60, 90, 120) if R(t * v, 10 * s).q in (1, 2)]
    STEM = (r"A tank of horizontal cross-section $<S>\,\text{cm}^2$ is emptied through a tap of cross-section $<tap>\,\text{mm}^2$. At one instant the water leaves the tap at "
            r"$<v>\,\text{cm/s}$. The water level in the tank is then falling at (in mm/s)")
    CONCEPT = r"The volume lost by the tank each second leaves through the tap: $S\,\dfrac{dh}{dt}=av$."
    STEPS = [("Same units", r"$a=<tap>\,\text{mm}^2=<tc>\,\text{cm}^2$."), ("Rate", r"$\dfrac{dh}{dt}=\dfrac{<tc>\cdot<v>}{<S>}\,\text{cm/s}=<ans>\,\text{mm/s}$.")]

    def solve(self, p):
        x = p.tap * p.v / (10 * p.S)
        return x, [x / 10, 10 * x, x / 2, 2 * x], {"tc": p.tap / 100}


class P08FallingStream(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2019 JEE-P08-0073: cross-section of a tap
    stream some distance below the tap)."""

    template = "flu_falling_stream"; difficulty = "medium"; tags = ["fluids", "continuity", "bernoulli"]
    NAMES = "u h area"
    POOL = [(u, h, s) for u, h, n in ((2, 25, 3), (1, 40, 3), (3, 35, 4), (2, 60, 4), (1, 75, 4), (3, 80, 5), (4, 45, 5), (2, 105, 5))
            for s in (60, 90, 120, 150, 180, 240) if s * u % n == 0]
    STEM = (r"Water leaves a tap vertically downwards at $<u>\,\text{m/s}$ in a stream of cross-section $<area>\,\text{mm}^2$. The flow is steady and the pressure in the stream is "
            r"atmospheric throughout. Taking $g=10\,\text{m/s}^2$, the cross-section of the stream $<h>\,\text{cm}$ below the tap is (in $\text{mm}^2$)")
    CONCEPT = r"$v^2=u^2+2gh$ gives the speed, and $Av$ is constant along the stream."
    STEPS = [("Speed", r"$v^2=<u>^2+2\cdot10\cdot\dfrac{<h>}{100}=<v2>$, so $v=<v>\,\text{m/s}$."), ("Cross-section", r"$A=\dfrac{<area>\cdot<u>}{<v>}=<ans>\,\text{mm}^2$.")]

    def solve(self, p):
        v2 = p.u**2 + p.h / 5; v = sp.sqrt(v2)
        return p.area * p.u / v, [p.area * v / p.u, p.area * p.u**2 / v2, p.area, p.area * (1 - p.u / v), p.area / v], {"v2": v2, "v": v}


class P08BernoulliDrop(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-P08-0007: pressure difference
    between two sections of a horizontal pipe)."""

    template = "flu_bernoulli_drop"; difficulty = "medium"; tags = ["fluids", "bernoulli", "continuity"]
    NAMES = "rho A1 A2 v"
    POOL = [(r, s, t, v) for r in (800, 900, 1000, 1200) for s, t in ((6, 3), (6, 2), (8, 2), (10, 5), (9, 3), (12, 4)) for v in (20, 30, 40, 50)
            if R(r * v * v * ((s // t)**2 - 1), 20000).q == 1]
    STEM = (r"A non-viscous liquid of density $<rho>\,\text{kg/m}^3$ flows steadily in a horizontal pipe. Its speed is $<v>\,\text{cm/s}$ where the cross-section is $<A1>\,\text{cm}^2$. The "
            r"pressure there exceeds the pressure at a section of $<A2>\,\text{cm}^2$ by (in Pa)")
    CONCEPT = r"$A_1v_1=A_2v_2$ and $P_1-P_2=\dfrac12\rho(v_2^2-v_1^2)$."
    STEPS = [("Speed in the narrow section", r"$v_2=\dfrac{<A1>\cdot<v>}{<A2>}=<v2>\,\text{cm/s}$."),
             ("Pressure difference", r"$\Delta P=\dfrac12\cdot<rho>\cdot\dfrac{<v2>^2-<v>^2}{100^2}=<ans>\,\text{Pa}$.")]

    def solve(self, p):
        w = p.v * p.A1 / p.A2; c = p.rho / 20000
        return c * (w**2 - p.v**2), [c * w**2, 2 * c * (w**2 - p.v**2), c * (w - p.v)**2, c * p.v**2, c * (w**2 + p.v**2)], {"v2": w}


class P08FlowRate(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2023 JEE-P08-0040 and 2022 0057: flow rate
    from the pressure drop along a tapering pipe)."""

    template = "flu_flow_rate"; difficulty = "hard"; tags = ["fluids", "bernoulli", "continuity"]
    NAMES = "rho A1 A2 dP"
    POOL = [(r, t * k, t, _p08_dec(R(r * v * v * (k * k - 1), 20000))) for r in (800, 1000, 1200) for t in (2, 4, 5) for k in (2, 3) for v in (10, 20, 30, 40, 50)
            if R(r * v * v * (k * k - 1), 20000).q == 1]
    STEM = (r"A non-viscous liquid of density $<rho>\,\text{kg/m}^3$ flows steadily through a horizontal pipe that narrows from $<A1>\,\text{cm}^2$ to $<A2>\,\text{cm}^2$. The pressure "
            r"falls by $<dP>\,\text{Pa}$ from the wide to the narrow part. The volume flowing through the pipe each second is (in $\text{cm}^3$)")
    CONCEPT = r"With $v_2=\dfrac{A_1}{A_2}v_1$, Bernoulli's theorem gives $\Delta P=\dfrac12\rho v_1^2\left(\dfrac{A_1^2}{A_2^2}-1\right)$."
    STEPS = [("Speed in the wide part", r"$v_1^2=\dfrac{2\cdot<dP>}{<rho>\cdot(<k>^2-1)}=<v2>\,\text{m}^2/\text{s}^2$, so $v_1=<vc>\,\text{cm/s}$."),
             ("Flow rate", r"$Q=<A1>\cdot<vc>=<ans>\,\text{cm}^3/\text{s}$.")]

    def solve(self, p):
        k = p.A1 / p.A2; v2 = 2 * p.dP / (p.rho * (k**2 - 1)); v = 100 * sp.sqrt(v2)
        return p.A1 * v, [p.A2 * v, p.A1 * k * v, p.A1 * v / 2, 2 * p.A1 * v, (p.A1 - p.A2) * v], {"k": k, "v2": v2, "vc": v}


class P08PressureFraction(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2020 JEE-P08-0066: speed where the pressure
    has fallen to half its value in a horizontal pipe)."""

    template = "flu_pressure_fraction"; difficulty = "medium"; tags = ["fluids", "bernoulli"]
    NAMES = "P n u"
    POOL = [(P, n, u) for P in range(6, 121, 2) for n in (2, 3, 4) for u in (1, 2, 3, 4, 5, 6) if P % n == 0 and sp.sqrt(u * u + 2 * R(P * (n - 1), n)).is_Integer]
    STEM = (r"Water of density $1000\,\text{kg/m}^3$ flows without friction in a horizontal pipe of varying cross-section. At one point the pressure is $<P>\,\text{kPa}$ and the speed is "
            r"$<u>\,\text{m/s}$. At a second point the pressure is $\dfrac{1}{<n>}$ of this value. The speed at the second point is (in m/s)")
    CONCEPT = r"$P_1+\dfrac12\rho v_1^2=P_2+\dfrac12\rho v_2^2$ in a horizontal pipe."
    STEPS = [("Pressure fall", r"$P_1-P_2=<P>-\dfrac{<P>}{<n>}=<dP>\,\text{kPa}$."),
             ("Speed", r"$v_2^2=<u>^2+\dfrac{2\cdot<dP>\times10^3}{1000}=<v2>$, so $v_2=<ans>\,\text{m/s}$.")]

    def solve(self, p):
        d = p.P * (1 - 1 / p.n); v2 = p.u**2 + 2 * d; v = sp.sqrt(v2)
        return v, [sp.sqrt(2 * d), sp.sqrt(p.u**2 + d), p.n * p.u, p.u, v + p.u, v - 1, v + 1], {"dP": d, "v2": v2}


class P08ValveGauge(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2024 JEE-P08-0028 and 2025 0011: speed of
    water from the fall of a pressure gauge when a valve is opened)."""

    template = "flu_valve_gauge"; difficulty = "medium"; tags = ["fluids", "bernoulli"]
    NAMES = "P1 P2"
    POOL = [(_p08_dec(b + R(d)), b) for b in (12, 15, 20, 30, 40) for d in ("2", "4.5", "8", "12.5", "18", "32")]
    STEM = (r"The gauge on a horizontal water pipe reads $<P1>\,\text{kPa}$ while the valve at its end is closed. When the valve is opened and the flow is steady, it reads "
            r"$<P2>\,\text{kPa}$. The density of water is $1000\,\text{kg/m}^3$ and friction is negligible. The speed of the water in the pipe is (in m/s)")
    CONCEPT = r"The pressure falls by the dynamic pressure: $P_1-P_2=\dfrac12\rho v^2$."
    STEPS = [("Pressure fall", r"$P_1-P_2=<P1>-<P2>=<d>\,\text{kPa}$."), ("Speed", r"$v^2=\dfrac{2\cdot<d>\times10^3}{1000}=<v2>$, so $v=<ans>\,\text{m/s}$.")]

    def solve(self, p):
        d = p.P1 - p.P2; v = sp.sqrt(2 * d)
        return v, [2 * v, v / 2, 2 * d, d, v + 1], {"d": d, "v2": 2 * d}


class P08WingLift(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2024 JEE-P08-0027 and 0029: lift from the
    air speeds above and below the wings)."""

    template = "flu_wing_lift"; difficulty = "medium"; tags = ["fluids", "bernoulli", "aircraft"]
    NAMES = "S v1 v2 rho"
    POOL = [(s, u, w, r) for s in (20, 25, 40, 60) for u, w in ((40, 60), (50, 60), (60, 80), (55, 65), (70, 80)) for r in ("1", "1.2")
            if (s * R(r) * (w * w - u * u) / 20).q == 1]
    STEM = (r"An aeroplane with a total wing area of $<S>\,\text{m}^2$ flies level at constant speed. The air moves at $<v1>\,\text{m/s}$ over the lower surface and at $<v2>\,\text{m/s}$ "
            r"over the upper surface of the wings. The density of air is $<rho>\,\text{kg/m}^3$ and $g=10\,\text{m/s}^2$. The mass of the aeroplane is (in kg)")
    CONCEPT = r"The lift $\dfrac12\rho(v_2^2-v_1^2)S$ balances the weight $Mg$."
    STEPS = [("Pressure difference", r"$\Delta P=\dfrac12\cdot<rho>\cdot(<v2>^2-<v1>^2)=<dP>\,\text{Pa}$."), ("Mass", r"$M=\dfrac{<dP>\cdot<S>}{10}=<ans>\,\text{kg}$.")]

    def solve(self, p):
        d = p.rho * (p.v2**2 - p.v1**2) / 2; m = d * p.S / 10
        return m, [2 * m, 10 * m, m / 2, p.rho * (p.v2 - p.v1)**2 * p.S / 20], {"dP": d}


class P08WingPercent(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2023 JEE-P08-0035: percentage difference of
    the air speeds over and under the wing of a loaded aircraft)."""

    template = "flu_wing_percent"; difficulty = "hard"; tags = ["fluids", "bernoulli", "aircraft"]
    NAMES = "M S v"
    POOL = [(M, s, v) for M in (12, 24, 36, 48, 60, 96, 120, 180, 240) for s in (100, 150, 200, 250, 400) for v in (100, 150, 200, 250)
            if R(10**7 * M, 12 * s * v * v).q in (1, 2) and 2 <= R(10**7 * M, 12 * s * v * v) <= 15]
    STEM = (r"An aircraft of mass $<M>\times10^3\,\text{kg}$ and total wing area $<S>\,\text{m}^2$ is in level flight. The mean of the air speeds over the upper and lower wing surfaces is "
            r"$<v>\,\text{m/s}$. The density of air is $1.2\,\text{kg/m}^3$ and $g=10\,\text{m/s}^2$. The difference of the two air speeds, as a percentage of their mean, is")
    CONCEPT = r"$v_2^2-v_1^2=2\bar v\,(v_2-v_1)$, so $Mg=\rho\bar v\,\Delta v\,S$."
    STEPS = [("Difference of the speeds", r"$\Delta v=\dfrac{Mg}{\rho\bar vS}=\dfrac{<M>\times10^4}{1.2\cdot<v>\cdot<S>}=<dv>\,\text{m/s}$."),
             ("Percentage", r"$\dfrac{\Delta v}{\bar v}\times100=<ans>$.")]

    def solve(self, p):
        dv = p.M * 10**4 / (R(6, 5) * p.v * p.S); x = dv / p.v * 100
        return x, [2 * x, x / 2, dv, 10 * x, x / 10], {"dv": dv}


class P08BernoulliForm(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2024 JEE-P08-0024: correct form of
    Bernoulli's equation; WBJEE 2019 WBJEE-SOLVED-106: when it holds)."""

    template = "flu_bernoulli_form"; difficulty = "easy"; tags = ["fluids", "bernoulli", "concept"]
    FORMS = {
        "unit volume": [r"P+\rho gh+\dfrac12\rho v^2", r"P+\rho gh+\rho v^2", r"P+gh+\dfrac12v^2", r"P+\dfrac12\rho gh+\dfrac12\rho v^2"],
        "unit mass": [r"\dfrac{P}{\rho}+gh+\dfrac12v^2", r"P+gh+\dfrac12v^2", r"\dfrac{P}{\rho}+gh+v^2", r"\rho P+gh+\dfrac12v^2"],
        "unit weight": [r"\dfrac{P}{\rho g}+h+\dfrac{v^2}{2g}", r"\dfrac{P}{\rho}+h+\dfrac{v^2}{2g}", r"\dfrac{P}{\rho g}+h+\dfrac{v^2}{g}", r"\dfrac{P}{\rho g}+gh+\dfrac{v^2}{2}"],
    }
    DIV = {"unit volume": r"the volume $\dfrac m\rho$", "unit mass": r"the mass $m$", "unit weight": r"the weight $mg$"}
    NAMES = "basis where"
    POOL = [(b, w) for b in FORMS for w in ("along a streamline", "at the two ends of a stream tube")]
    STEM = (r"An incompressible, non-viscous liquid flows steadily. At a point it has pressure $P$, density $\rho$, speed $v$ and height $h$ above a fixed level. With every term "
            r"written as an energy per $\text{<basis>}$, the quantity that has the same value $\text{<where>}$ is")
    CONCEPT = "Bernoulli's theorem: the pressure energy, potential energy and kinetic energy of the liquid have a constant sum."
    STEPS = [("Energies of a mass $m$", r"$\dfrac{mP}{\rho}$, $mgh$ and $\dfrac12mv^2$."), ("Divide", r"Dividing their sum by <div> of the liquid gives $<ans>$.")]

    def solve(self, p):
        return self.FORMS[p.basis][0], [], {"div": self.DIV[p.basis]}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, self.FORMS[p.basis], [0])


class P08LoadedTank(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2025 JEE-P08-0018 and 2022 0052: efflux
    speed from a tank with a load on the water surface)."""

    template = "flu_loaded_tank"; difficulty = "hard"; tags = ["fluids", "efflux", "bernoulli"]
    NAMES = "S M h"
    POOL = [(s, _p08_dec(R(s) * m), h) for s in ("0.2", "0.4", "0.5", "1") for m in (50, 100, 150, 200, 250)
            for h in (10, 15, 20, 30, 35, 40, 60, 65, 70, 75, 100, 105, 110, 115, 160) if sp.sqrt(R(10 * h + m, 50)).is_Rational and (s, m, h) != ("0.5", 100, 70)]
    STEM = (r"The water in a tank of cross-section $<S>\,\text{m}^2$ is covered by a light, close-fitting piston carrying a load of $<M>\,\text{kg}$. A small hole is opened in the side wall "
            r"$<h>\,\text{cm}$ below the piston. The density of water is $1000\,\text{kg/m}^3$ and $g=10\,\text{m/s}^2$. The water leaves the hole at (in m/s)")
    CONCEPT = r"The load adds the pressure $\dfrac{Mg}{S}$, so $\dfrac12\rho v^2=\rho gh+\dfrac{Mg}{S}$."
    STEPS = [("Extra pressure as a water column", r"$\dfrac{M}{\rho S}=\dfrac{<M>}{1000\cdot<S>}=<e>\,\text{m}$."),
             ("Speed", r"$v^2=2\cdot10\cdot\left(\dfrac{<h>}{100}+<e>\right)=<v2>$, so $v=<ans>\,\text{m/s}$.")]

    def solve(self, p):
        e = p.M / (1000 * p.S); v2 = 20 * (p.h / 100 + e); v = sp.sqrt(v2)
        return v, [v / 2, 2 * v, v + 1, v2, sp.sqrt(20 * p.h / 100), sp.sqrt(20 * e)], {"e": e, "v2": v2}


class P08JetRange(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-P08-0006: horizontal range of the
    jet from a tank standing on a block)."""

    template = "flu_jet_range"; difficulty = "medium"; tags = ["fluids", "efflux", "projectile"]
    NAMES = "H S y"
    POOL = [(H, s, y) for H in (40, 50, 60, 80, 90, 100, 120) for s in (20, 30, 40, 50, 60, 80) for y in range(5, 100, 5) if y < H and H != s and sp.sqrt(y * (H + s - y)).is_Integer]
    STEM = (r"A wide open tank stands on a platform $<S>\,\text{cm}$ above the ground and holds water to a depth of $<H>\,\text{cm}$. A small hole is made in the side wall at the edge of the platform, "
            r"$<y>\,\text{cm}$ below the water surface. The jet first strikes the ground at a horizontal distance from the hole of (in cm)")
    CONCEPT = r"$v=\sqrt{2gy}$ and the fall from height $z$ takes $t=\sqrt{\dfrac{2z}{g}}$, so $x=2\sqrt{yz}$."
    STEPS = [("Height of the hole above the ground", r"$z=<S>+<H>-<y>=<z>\,\text{cm}$."), ("Range", r"$x=2\sqrt{<y>\cdot<z>}=<ans>\,\text{cm}$.")]

    def solve(self, p):
        z = p.S + p.H - p.y; x = 2 * sp.sqrt(p.y * z)
        return x, [x / 2, 2 * sp.sqrt(p.y * (p.H - p.y)), z, p.H + p.S, 2 * x], {"z": z}


class P08MaxRangeDepth(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2021 JEE-P08-0064: depth of the hole for the
    greatest range; the tank is raised here)."""

    template = "flu_max_range_depth"; difficulty = "medium"; tags = ["fluids", "efflux", "maximum"]
    NAMES = "H S"
    POOL = [(H, s) for H in (6, 8, 9, 10, 12, 14, 15, 16) for s in (1, 2, 3, 4, 5) if s < H and (H + s) % 2 == 0]
    STEM = (r"A tank with vertical walls is filled with water to a depth of $<H>\,\text{m}$ and stands on a platform $<S>\,\text{m}$ above the ground. A small hole is to be made in a side "
            r"wall so that the jet strikes the ground as far away as possible. Its depth below the water surface must be (in m)")
    CONCEPT = r"$x=2\sqrt{y(D-y)}$, where $D$ is the height of the water surface above the ground. It is greatest for $y=\dfrac D2$."
    STEPS = [("Height of the surface", r"$D=<H>+<S>=<D>\,\text{m}$."), ("Best depth", r"$y=\dfrac{<D>}{2}=<ans>\,\text{m}$, which is less than $<H>\,\text{m}$, so the hole is in the wall.")]

    def solve(self, p):
        D = p.H + p.S
        return D / 2, [p.H / 2, (p.H - p.S) / 2, D, p.H, p.S], {"D": D}


class P08TwoHoles(_P08Table):
    """Tier 1 — PYQ-backed (JELET 2022 q051: holes at two depths of a tank that
    deliver equal flow rates)."""

    template = "flu_two_holes"; difficulty = "hard"; tags = ["fluids", "efflux", "ratio"]
    NAMES = "r1 y1 y2"
    POOL = [(r, y, z) for r in (2, 3, 4, 6, 8, 9, 12) for y, z in ((10, 160), (5, 80), (160, 10), (80, 5), (4, 64), (16, 81), (81, 16)) if (r * sp.root(R(y, z), 4)).is_Integer]
    STEM = (r"A wide open tank has two small circular holes in its wall. The first has radius $<r1>\,\text{mm}$ and lies $<y1>\,\text{cm}$ below the water surface. The second lies "
            r"$<y2>\,\text{cm}$ below the surface. Equal volumes of water leave the two holes each second. The radius of the second hole is (in mm)")
    CONCEPT = r"$Q=\pi r^2\sqrt{2gy}$, so $r^2\sqrt y$ is the same for both holes."
    STEPS = [("Ratio of the areas", r"$\dfrac{r_2^2}{r_1^2}=\sqrt{\dfrac{<y1>}{<y2>}}=<k2>$."), ("Radius", r"$r_2=<r1>\cdot<k>=<ans>\,\text{mm}$.")]

    def solve(self, p):
        k = sp.root(p.y1 / p.y2, 4)
        return p.r1 * k, [p.r1 * k**2, p.r1 / k, p.r1 / k**2, p.r1 * k**4, p.r1], {"k": k, "k2": k**2}


class P08SteadyLevel(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2019 JEE-P08-0080 and 0082: steady water
    level in a tank that is filled and leaks at the same rate)."""

    template = "flu_steady_level"; difficulty = "medium"; tags = ["fluids", "efflux", "continuity"]
    NAMES = "Q area"
    POOL = [(q, s) for q in (150, 200, 240, 300, 400, 600, 800, 900) for s in (1, 2, 3, 4, 5) if (R(q, s)**2 / 2000).q in (1, 2) and 5 <= R(q, s)**2 / 2000 <= 200]
    STEM = (r"Water flows into a wide tank at $<Q>\,\text{cm}^3/\text{s}$ and leaves through a small hole of area $<area>\,\text{cm}^2$ in the bottom. The contraction of the jet is ignored "
            r"and $g=1000\,\text{cm/s}^2$. The water level in the tank becomes steady at a height of (in cm)")
    CONCEPT = r"In the steady state inflow equals outflow: $Q=a\sqrt{2gh}$."
    STEPS = [("Efflux speed", r"$v=\dfrac{<Q>}{<area>}=<v>\,\text{cm/s}$."), ("Height", r"$h=\dfrac{v^2}{2g}=\dfrac{<v>^2}{2000}=<ans>\,\text{cm}$.")]

    def solve(self, p):
        v = p.Q / p.area; h = v**2 / 2000
        return h, [2 * h, h / 2, 4 * h, v / 10, p.Q**2 / 2000 / p.area], {"v": v}


class P08JetForce(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2022 JEE-P08-0047: force of a water jet that
    is stopped by a wall)."""

    template = "flu_jet_force"; difficulty = "easy"; tags = ["fluids", "momentum", "force"]
    NAMES = "area v"
    POOL = [(s, v) for s in (4, 5, 6, 8, 12, 15, 20) for v in (5, 10, 15, 25, 30) if R(s * v * v, 10).q in (1, 2)]
    STEM = (r"A horizontal jet of water of cross-section $<area>\,\text{cm}^2$ and speed $<v>\,\text{m/s}$ strikes a vertical wall at right angles. The water does not rebound. The density of "
            r"water is $1000\,\text{kg/m}^3$. The force of the jet on the wall is (in N)")
    CONCEPT = r"The force is the momentum stopped each second: $F=(\rho Av)v=\rho Av^2$."
    STEPS = [("Mass arriving each second", r"$\rho Av=1000\cdot<area>\times10^{-4}\cdot<v>=<mr>\,\text{kg/s}$."), ("Force", r"$F=<mr>\cdot<v>=<ans>\,\text{N}$.")]

    def solve(self, p):
        m = p.area * p.v / 10; F = m * p.v
        return F, [2 * F, F / 2, m, 10 * F, F / 10], {"mr": m}


class P08MeshPressure(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2019 JEE-P08-0076: pressure of a stream on a
    mesh that passes, stops and reflects parts of it)."""

    template = "flu_mesh_pressure"; difficulty = "hard"; tags = ["fluids", "momentum", "pressure"]
    NAMES = "a1 a2 a3"
    POOL = [(100 - s - r, s, r) for s in (10, 20, 30, 40, 50) for r in (10, 20, 30, 40) if 100 - s - r > 0]
    STEM = (r"A stream of liquid of density $\rho$ and speed $v$ hits a mesh at right angles. Of the liquid, $<a1>\%$ passes through with its speed unchanged, $<a2>\%$ loses all its momentum "
            r"and $<a3>\%$ comes straight back with the same speed. The pressure on the mesh is $k\rho v^2$. The value of $k$ is")
    CONCEPT = r"The momentum brought by the stream per unit area each second is $\rho v^2$. A stopped part gives all of its share, a reflected part twice its share."
    STEPS = [("Contributions", r"Passed: $0$. Stopped: $\dfrac{<a2>}{100}$. Reflected: $2\cdot\dfrac{<a3>}{100}$."), ("Sum", r"$k=\dfrac{<a2>+2\cdot<a3>}{100}=<ans>$.")]

    def solve(self, p):
        return (p.a2 + 2 * p.a3) / 100, [(p.a2 + p.a3) / 100, 2 * (p.a2 + p.a3) / 100, (2 * p.a2 + p.a3) / 100, p.a1 / 100, sp.Integer(1), p.a3 / 50], {}


class P08Venturi(_P08Table):
    """Tier 2 — canonical in-scope gap (study pack: Venturi meter, flow rate from
    the difference of two vertical water columns)."""

    template = "flu_venturi"; difficulty = "hard"; tags = ["fluids", "bernoulli", "venturi"]
    NAMES = "A2 k h"
    POOL = [(s, k, _p08_dec(R(v * v * (k * k - 1), 2000))) for s in (4, 5, 10) for k in (2, 3) for v in (20, 40, 50, 60, 80, 100)]
    STEM = (r"Water flows steadily through a horizontal Venturi tube. The cross-section of the wide part is $<k>$ times that of the throat, which is $<A2>\,\text{cm}^2$. Vertical open tubes "
            r"fitted to the wide part and to the throat show water levels that differ by $<h>\,\text{cm}$. Taking $g=1000\,\text{cm/s}^2$ and neglecting friction, the volume flowing each "
            r"second is (in $\text{cm}^3$)")
    CONCEPT = r"$\rho gh=\dfrac12\rho v_1^2(k^2-1)$, where $k$ is the ratio of the cross-sections."
    STEPS = [("Speed in the wide part", r"$v_1^2=\dfrac{2\cdot1000\cdot<h>}{<k>^2-1}=<v2>$, so $v_1=<v>\,\text{cm/s}$."), ("Flow rate", r"$Q=<k>\cdot<A2>\cdot<v>=<ans>\,\text{cm}^3/\text{s}$.")]

    def solve(self, p):
        v2 = 2000 * p.h / (p.k**2 - 1); v = sp.sqrt(v2); Q = p.k * p.A2 * v
        return Q, [Q / p.k, Q * p.k, Q / 2, 2 * Q, (p.k + 1) * p.A2 * v], {"v2": v2, "v": v}


class P08RisingPipe(_P08Table):
    """Tier 2 — canonical in-scope gap (Bernoulli's theorem with a change of
    both height and cross-section)."""

    template = "flu_rising_pipe"; difficulty = "hard"; tags = ["fluids", "bernoulli", "continuity"]
    NAMES = "P u k y"
    POOL = [(P, u, k, y) for P in (120, 150, 180, 200, 250) for u in (1, 2, 3, 4) for k in (2, 3) for y in (2, 3, 4, 5)
            if (u * u * (k * k - 1)) % 2 == 0 and 10 * y + u * u * (k * k - 1) // 2 < P - 30]
    STEM = (r"Water enters the lower end of a pipe at a pressure of $<P>\,\text{kPa}$ and a speed of $<u>\,\text{m/s}$. At the upper end, $<y>\,\text{m}$ higher, the cross-section is "
            r"$\dfrac{1}{<k>}$ of that at the lower end. The density of water is $1000\,\text{kg/m}^3$, $g=10\,\text{m/s}^2$ and friction is negligible. The pressure at the upper end is (in kPa)")
    CONCEPT = r"$P_1+\dfrac12\rho v_1^2=P_2+\dfrac12\rho v_2^2+\rho gy$ with $v_2=\dfrac{A_1}{A_2}v_1$."
    STEPS = [("Speed at the upper end", r"$v_2=<k>\cdot<u>=<w>\,\text{m/s}$."),
             ("Pressure", r"$P_2=<P>-10\cdot<y>-\dfrac{<w>^2-<u>^2}{2}=<ans>\,\text{kPa}$.")]

    def solve(self, p):
        w = p.k * p.u; e = (w**2 - p.u**2) / 2; z = 10 * p.y
        return p.P - z - e, [p.P - z, p.P - e, p.P + z - e, p.P - z + e, p.P + z + e, p.P - z - 2 * e], {"w": w}


# ── Reynolds number, viscosity and Stokes' law ───────────────────────────────

class P08ReynoldsForm(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2022 JEE-P08-0045: formula of the Reynolds
    number)."""

    template = "flu_reynolds_form"; difficulty = "easy"; tags = ["fluids", "reynolds-number", "concept"]
    NAMES = "want"
    FORMS = {
        "Reynolds number of the flow": (r"\dfrac{\rho vd}{\eta}", r"\dfrac{\eta vd}{\rho}", r"\dfrac{\rho v}{\eta d}", r"\dfrac{\eta}{\rho vd}"),
        "coefficient of viscosity of the liquid": (r"\dfrac{\rho vd}{R_e}", r"\rho vdR_e", r"\dfrac{R_e}{\rho vd}", r"\dfrac{\rho v}{R_ed}"),
        "speed of the flow": (r"\dfrac{R_e\eta}{\rho d}", r"\dfrac{R_e\rho}{\eta d}", r"\dfrac{\rho d}{R_e\eta}", r"\dfrac{R_e\eta d}{\rho}"),
        "diameter of the pipe": (r"\dfrac{R_e\eta}{\rho v}", r"\dfrac{\rho v}{R_e\eta}", r"\dfrac{R_e\rho}{\eta v}", r"\dfrac{R_ev}{\rho\eta}"),
        "density of the liquid": (r"\dfrac{R_e\eta}{vd}", r"\dfrac{vd}{R_e\eta}", r"\dfrac{R_ed}{\eta v}", r"\dfrac{\eta v}{R_ed}"),
    }
    POOL = [(k,) for k in FORMS]
    STEM = r"A liquid of density $\rho$ and coefficient of viscosity $\eta$ flows at speed $v$ through a pipe of diameter $d$. The Reynolds number is $R_e$. The $\text{<want>}$ is given by"
    CONCEPT = r"$R_e=\dfrac{\rho vd}{\eta}$, a number without dimensions."
    STEPS = [("Check the dimensions", r"$[\rho vd]=[ML^{-3}][LT^{-1}][L]=[ML^{-1}T^{-1}]=[\eta]$, so $\dfrac{\rho vd}{\eta}$ is a pure number."),
             ("Result", r"$R_e=\dfrac{\rho vd}{\eta}$ gives $<ans>$ for the required quantity.")]

    def solve(self, p):
        return self.FORMS[p.want][0], [], {}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, list(self.FORMS[p.want]), [0])


class P08ReynoldsFlow(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2019 JEE-P08-0078: Reynolds number from the
    volume delivered by a pipe)."""

    template = "flu_reynolds_flow"; difficulty = "medium"; tags = ["fluids", "reynolds-number"]
    NAMES = "Q r eta"
    POOL = [(q, r, e) for q in (100, 200, 300, 500, 600) for r in (1, 2, 4, 5) for e in (1, 2, 4) if R(200 * q, r * e).q == 1]
    STEM = (r"A pipe of radius $<r>\,\text{cm}$ delivers $<Q>\,\text{cm}^3$ of a liquid each second. The density of the liquid is $1000\,\text{kg/m}^3$ and its coefficient of viscosity is "
            r"$<eta>\times10^{-3}\,\text{Pa s}$. The Reynolds number, based on the diameter of the pipe, is $\dfrac{N}{\pi}$. The value of $N$ is")
    CONCEPT = r"$R_e=\dfrac{\rho vd}{\eta}$ with $v=\dfrac{Q}{\pi r^2}$ and $d=2r$, so $R_e=\dfrac{2\rho Q}{\pi\eta r}$."
    STEPS = [("Mean speed", r"$v=\dfrac{<Q>\times10^{-6}}{\pi(<r>\times10^{-2})^2}\,\text{m/s}$."),
             ("Reynolds number", r"$R_e=\dfrac{2\cdot1000\cdot<Q>\times10^{-6}}{\pi\cdot<eta>\times10^{-3}\cdot<r>\times10^{-2}}=\dfrac{<ans>}{\pi}$.")]

    def solve(self, p):
        x = 200 * p.Q / (p.r * p.eta)
        return x, [x / 2, 2 * x, x / 10, 10 * x], {}


class P08FlowNature(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2021 JEE-P08-0059: change in the nature of a
    flow when the rate of flow changes)."""

    template = "flu_flow_nature"; difficulty = "medium"; tags = ["fluids", "reynolds-number", "concept"]
    NAMES = "d v1 v2"
    POOL = [(d, u, w) for d in (1, 2, 4) for u in (4, 8, 15, 25, 40, 60) for w in (4, 8, 15, 25, 40, 60) if u != w and not any(1800 < 100 * d * v < 3600 for v in (u, w))]
    WORDS = {(0, 0): r"\text{streamline in both cases}", (0, 1): r"\text{streamline at first and turbulent later}",
             (1, 0): r"\text{turbulent at first and streamline later}", (1, 1): r"\text{turbulent in both cases}"}
    STEM = (r"Water of density $1000\,\text{kg/m}^3$ and coefficient of viscosity $10^{-3}\,\text{Pa s}$ flows in a pipe of diameter $<d>\,\text{cm}$. Its mean speed is changed from "
            r"$<v1>\,\text{cm/s}$ to $<v2>\,\text{cm/s}$. Take the flow as streamline for a Reynolds number below $2000$ and turbulent above $3000$. The flow is")
    CONCEPT = r"Compare $R_e=\dfrac{\rho vd}{\eta}$ with the limiting values."
    STEPS = [("First speed", r"$R_e=\dfrac{1000\cdot<v1>\times10^{-2}\cdot<d>\times10^{-2}}{10^{-3}}=<R1>$."),
             ("Second speed", r"$R_e=\dfrac{1000\cdot<v2>\times10^{-2}\cdot<d>\times10^{-2}}{10^{-3}}=<R2>$."), ("Compare", r"The flow is $<ans>$.")]

    def solve(self, p):
        r = [100 * p.d * v for v in (p.v1, p.v2)]
        return self.WORDS[tuple(int(bool(x > 3000)) for x in r)], [], {"R1": r[0], "R2": r[1]}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, [gold] + [w for w in self.WORDS.values() if w != gold], [0])


class P08CriticalSpeed(_P08Table):
    """Tier 2 — canonical in-scope gap (critical velocity of a liquid in a pipe)."""

    template = "flu_critical_speed"; difficulty = "easy"; tags = ["fluids", "reynolds-number", "critical-velocity"]
    NAMES = "rho eta d"
    POOL = [(r, e, d) for r in (800, 900, 1000, 1200, 1250) for e in (2, 3, 4, 5, 6, 8, 9) for d in (1, 2, 4, 5) if R(20000 * e, r * d).q == 1 and 20000 * e >= 8 * r * d]
    STEM = (r"A liquid of density $<rho>\,\text{kg/m}^3$ and coefficient of viscosity $<eta>\times10^{-3}\,\text{Pa s}$ flows through a pipe of diameter $<d>\,\text{cm}$. The flow stays "
            r"streamline up to a Reynolds number of $2000$. The critical speed of the liquid is (in cm/s)")
    CONCEPT = r"$v_c=\dfrac{R_e\eta}{\rho d}$."
    STEPS = [("Substitute", r"$v_c=\dfrac{2000\cdot<eta>\times10^{-3}}{<rho>\cdot<d>\times10^{-2}}\,\text{m/s}$."), ("Convert", r"$v_c=<ans>\,\text{cm/s}$.")]

    def solve(self, p):
        x = 20000 * p.eta / (p.rho * p.d)
        return x, [2 * x, x / 2, 10 * x, x / 10], {}


# (density of the ball, density of the liquid) in kg/m^3
_P08_BALLS = [(7800, 1500), (8700, 1500), (2700, 900), (2800, 1000), (10000, 1000), (6300, 900), (8000, 800), (3600, 900)]


def _p08_vt(r, b, l, e):
    """Terminal speed in cm/s for r in mm, densities in kg/m^3, eta in Pa s, g = 10."""
    return 2 * R(r)**2 * (R(b) - R(l)) / (9000 * R(e))


class P08TerminalSpeed(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-P08-0001, 2022 0048 and 2021 0062:
    terminal velocity of a sphere)."""

    template = "flu_terminal_speed"; difficulty = "medium"; tags = ["fluids", "stokes", "terminal-velocity"]
    NAMES = "r rb rl eta"
    POOL = [(r, b, l, e) for r in ("0.5", "1", "1.5", "2") for b, l in _P08_BALLS for e in ("0.1", "0.2", "0.4", "0.5", "0.7", "0.8", "1", "1.4")
            if _p08_vt(r, b, l, e).q in (1, 2) and R(1, 2) <= _p08_vt(r, b, l, e) <= 12]
    STEM = (r"A small ball of radius $<r>\,\text{mm}$ and density $<rb>\,\text{kg/m}^3$ falls through a tall column of liquid of density $<rl>\,\text{kg/m}^3$ and coefficient of viscosity "
            r"$<eta>\,\text{Pa s}$. Stokes' law holds and $g=10\,\text{m/s}^2$. The terminal speed of the ball is (in cm/s)")
    CONCEPT = r"$v_t=\dfrac{2r^2(\rho-\sigma)g}{9\eta}$."
    STEPS = [("Difference of the densities", r"$\rho-\sigma=<rb>-<rl>=<dr>\,\text{kg/m}^3$."),
             ("Terminal speed", r"$v_t=\dfrac{2\left(<r>\times10^{-3}\right)^2\cdot<dr>\cdot10}{9\cdot<eta>}\,\text{m/s}=<ans>\,\text{cm/s}$.")]

    def solve(self, p):
        x = _p08_vt(p.r, p.rb, p.rl, p.eta); c = x / (p.rb - p.rl)
        return x, [c * p.rb, c * (p.rb + p.rl), x / 2, 2 * x, 4 * x, x / 4], {"dr": p.rb - p.rl}


class P08ViscosityFromBall(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2025 JEE-P08-0016: viscosity of an oil from
    the terminal velocity of a steel ball)."""

    template = "flu_viscosity_from_ball"; difficulty = "medium"; tags = ["fluids", "stokes", "viscosity"]
    NAMES = "d rb rl v"
    POOL = [(d, b, l, v) for d in (2, 3, 4, 6) for b, l in _P08_BALLS for v in (1, 2, 3, 4, 5) if (R(d * d * (b - l), 18000 * v)).q in (1, 2, 5, 10) and R(1, 5) <= R(d * d * (b - l), 18000 * v) <= 6]
    STEM = (r"A ball of diameter $<d>\,\text{mm}$ and density $<rb>\,\text{kg/m}^3$ falls through an oil of density $<rl>\,\text{kg/m}^3$ with a constant speed of $<v>\,\text{cm/s}$. "
            r"Stokes' law holds and $g=10\,\text{m/s}^2$. The coefficient of viscosity of the oil is (in Pa s)")
    CONCEPT = r"$\eta=\dfrac{2r^2(\rho-\sigma)g}{9v}$, where $r$ is the radius."
    STEPS = [("Radius", r"$r=\dfrac{<d>}{2}\,\text{mm}=<rr>\times10^{-3}\,\text{m}$."),
             ("Viscosity", r"$\eta=\dfrac{2\left(<rr>\times10^{-3}\right)^2\cdot(<rb>-<rl>)\cdot10}{9\cdot<v>\times10^{-2}}=<ans>\,\text{Pa s}$.")]

    def solve(self, p):
        x = p.d**2 * (p.rb - p.rl) / (18000 * p.v)
        return x, [4 * x, x / 4, 2 * x, x / 2, x * p.rb / (p.rb - p.rl)], {"rr": _p08_dec(p.d / 2)}


class P08BubbleViscosity(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-P08-0005, 2023 0042, 2022 0050 and
    0053: viscosity from an air bubble rising steadily)."""

    template = "flu_bubble_viscosity"; difficulty = "medium"; tags = ["fluids", "stokes", "air-bubble"]
    NAMES = "d rho v"
    POOL = [(d, r, v) for d in (2, 3, 4, 6) for r in (900, 1200, 1350, 1500, 1800) for v in ("0.1", "0.2", "0.25", "0.4", "0.5", "1") if (d * d * r / (1800 * R(v))).q in (1, 2)
            and 3 <= d * d * r / (1800 * R(v)) <= 120]
    STEM = (r"An air bubble of diameter $<d>\,\text{mm}$ rises through a liquid of density $<rho>\,\text{kg/m}^3$ at a steady $<v>\,\text{cm/s}$. The density of air is neglected, Stokes' law "
            r"holds and $g=10\,\text{m/s}^2$. The coefficient of viscosity of the liquid is (in poise)")
    CONCEPT = r"The buoyant force balances the viscous drag: $\dfrac43\pi r^3\sigma g=6\pi\eta rv$, so $\eta=\dfrac{2r^2\sigma g}{9v}$."
    STEPS = [("Viscosity in SI units", r"$\eta=\dfrac{2\left(<rr>\times10^{-3}\right)^2\cdot<rho>\cdot10}{9\cdot<v>\times10^{-2}}=<si>\,\text{Pa s}$."),
             ("Convert", r"$1\,\text{Pa s}=10\,\text{poise}$, so $\eta=<ans>\,\text{poise}$.")]

    def solve(self, p):
        x = p.d**2 * p.rho / (1800 * p.v)
        return x, [4 * x, x / 4, x / 10, 2 * x, x / 2, 10 * x], {"rr": _p08_dec(p.d / 2), "si": x / 10}


class P08TerminalScaling(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-P08-0008, 2022 0044 and WBJEE 2016
    WBJEE-SOLVED-029: terminal velocity proportional to the square of the radius)."""

    template = "flu_terminal_scaling"; difficulty = "easy"; tags = ["fluids", "stokes", "ratio"]
    NAMES = "r1 v1 r2"
    POOL = [(s, v, t) for s in (2, 3, 4, 5, 6) for v in (4, 5, 8, 9, 12, 16, 18) for t in (1, 2, 3, 4, 5, 6) if s != t and R(t * t * v, s * s).q == 1 and t * t * v > s * s]
    STEM = (r"A metal ball of radius $<r1>\,\text{mm}$ falls through a viscous liquid with a terminal speed of $<v1>\,\text{cm/s}$. For a ball of the same metal with radius $<r2>\,\text{mm}$ in "
            r"the same liquid, Stokes' law gives a terminal speed of (in cm/s)")
    CONCEPT = r"For the same material and liquid $v_t\propto r^2$."
    STEPS = [("Ratio", r"$\dfrac{v_2}{v_1}=\left(\dfrac{<r2>}{<r1>}\right)^2$."), ("Speed", r"$v_2=<v1>\cdot\left(\dfrac{<r2>}{<r1>}\right)^2=<ans>\,\text{cm/s}$.")]

    def solve(self, p):
        k = p.r2 / p.r1
        return p.v1 * k**2, [p.v1 * k, p.v1 * k**3, p.v1 / k**2, p.v1 / k, p.v1], {}


class P08DropsCoalesce(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-P08-0009, 2024 0031 and 2023 0033:
    terminal velocity of a drop formed from equal droplets)."""

    template = "flu_drops_coalesce"; difficulty = "medium"; tags = ["fluids", "stokes", "droplets"]
    NAMES = "n v"
    POOL = [(n, v) for n in (8, 27, 64, 125) for v in ("0.5", "1", "1.5", "3", "4", "6") if (R(v) * sp.cbrt(n)**2).q == 1]
    STEM = (r"$<n>$ equal water droplets fall through still air, each with a terminal speed of $<v>\,\text{cm/s}$. They merge into one drop. Stokes' law holds for the droplets and for the drop. "
            r"The terminal speed of the drop is (in cm/s)")
    CONCEPT = r"The volume is conserved, so $R=n^{1/3}r$, and $v_t\propto r^2$."
    STEPS = [("Radius", r"$R=<m>r$, because $<m>^3=<n>$."), ("Speed", r"$v'=<v>\cdot<m>^2=<ans>\,\text{cm/s}$.")]

    def solve(self, p):
        m = sp.cbrt(p.n)
        return p.v * m**2, [p.v * m, p.v * p.n, p.v, p.v * (m + 1), 2 * p.v * m**2], {"m": m}


class P08SphereSplits(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2019 JEE-P08-0077 and 2026 JEE-P07-0009:
    terminal velocity of the equal pieces of a sphere or drop)."""

    template = "flu_sphere_splits"; difficulty = "medium"; tags = ["fluids", "stokes", "droplets"]
    NAMES = "v n"
    POOL = [(w * m * m, m**3) for m in (2, 3, 4, 5) for w in (1, 2, 3, 4, 5, 6)]
    STEM = (r"A solid sphere falls through a viscous liquid with a terminal speed of $<v>\,\text{mm/s}$. It is melted and recast into $<n>$ equal solid spheres. Stokes' law holds. Each of them "
            r"falls through the same liquid with a terminal speed of (in mm/s)")
    CONCEPT = r"Each small sphere has the radius $r=\dfrac{R}{n^{1/3}}$, and $v_t\propto r^2$."
    STEPS = [("Radius", r"$r=\dfrac{R}{<m>}$, because $<m>^3=<n>$."), ("Speed", r"$v'=\dfrac{<v>}{<m>^2}=<ans>\,\text{mm/s}$.")]

    def solve(self, p):
        m = sp.cbrt(p.n)
        return p.v / m**2, [p.v / m, p.v / p.n, p.v, p.v * m, 2 * p.v / m**2], {"m": m}


class P08SameMass(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2024 JEE-P08-0022: balls of equal mass and
    different radius in a medium of negligible density)."""

    template = "flu_same_mass"; difficulty = "medium"; tags = ["fluids", "stokes", "ratio"]
    NAMES = "v r1 r2"
    POOL = [(v, s, t) for v in (6, 8, 12, 15, 18, 20, 24) for s in (1, 2, 3, 4) for t in (2, 3, 4, 5, 6) if s != t and (s, t) != (1, 2) and v * s % t == 0]
    STEM = (r"A small ball of radius $<r1>\,\text{mm}$ falls through a viscous medium of negligible density with a terminal speed of $<v>\,\text{cm/s}$. Another ball has the same mass but a "
            r"radius of $<r2>\,\text{mm}$. In the same medium its terminal speed is (in cm/s)")
    CONCEPT = r"With negligible buoyancy $mg=6\pi\eta rv$, so $v\propto\dfrac1r$ for equal masses."
    STEPS = [("Equal drag", r"The weight is the same, so $r_1v_1=r_2v_2$."), ("Speed", r"$v_2=\dfrac{<r1>\cdot<v>}{<r2>}=<ans>\,\text{cm/s}$.")]

    def solve(self, p):
        k = p.r2 / p.r1
        return p.v / k, [p.v * k**2, p.v * k, p.v / k**2, p.v, p.v / k**3], {}


class P08DragFromMass(_P08Table):
    """Tier 1 — PYQ-backed (JELET 2026 Q51, JEE Main 2025 JEE-P08-0017, 2024
    0023, 2023 0037, 2022 0046 and 0054: viscous force at terminal velocity)."""

    template = "flu_drag_from_mass"; difficulty = "easy"; tags = ["fluids", "viscous-force", "terminal-velocity"]
    NAMES = "m rb rl"
    POOL = [(m, b, l) for m in ("0.5", "0.8", "1.2", "1.6", "2", "2.4", "3") for b, l in ((8, "1.2"), (8, "1.6"), (10, "1.2"), (5, "1"), (4, "0.8"), (3, "0.9"), (6, "0.9"))
            if (10 * R(m) * (1 - R(l) / b)).q in (1, 2)]
    STEM = (r"A small ball of mass $<m>\,\text{g}$ and density $<rb>\,\text{g/cm}^3$ falls with constant velocity through a liquid of density $<rl>\,\text{g/cm}^3$. Taking "
            r"$g=10\,\text{m/s}^2$, the viscous force on the ball is (in mN)")
    CONCEPT = r"At terminal velocity the drag balances the weight minus the buoyant force: $F=mg\left(1-\dfrac{\sigma}{\rho}\right)$."
    STEPS = [("Weight", r"$mg=<m>\cdot10=<w>\,\text{mN}$."), ("Buoyant force", r"$mg\cdot\dfrac{<rl>}{<rb>}=<b>\,\text{mN}$."), ("Viscous force", r"$F=<w>-<b>=<ans>\,\text{mN}$.")]

    def solve(self, p):
        w = 10 * p.m; b = w * p.rl / p.rb
        return w - b, [w, b, w + b, (w - b) / 2, 2 * (w - b)], {"w": w, "b": b}


class P08DragFromRadius(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2023 JEE-P08-0043 and 2021 0061: viscous
    force on a sphere of given radius at constant velocity)."""

    template = "flu_drag_from_radius"; difficulty = "medium"; tags = ["fluids", "viscous-force", "terminal-velocity"]
    NAMES = "r rb rl"
    POOL = [(r, b, l) for r in ("0.5", "1", "1.5", "2", "3") for b, l in _P08_BALLS if (R(r)**3 * (b - l) / 75).q in (1, 2)]
    STEM = (r"A ball of radius $<r>\,\text{mm}$ and density $<rb>\,\text{kg/m}^3$ falls with constant velocity through a liquid of density $<rl>\,\text{kg/m}^3$. Taking "
            r"$g=10\,\text{m/s}^2$, the viscous force on the ball is $k\pi\times10^{-6}\,\text{N}$. The value of $k$ is")
    CONCEPT = r"At constant velocity $F=\dfrac43\pi r^3(\rho-\sigma)g$."
    STEPS = [("Difference of the densities", r"$<rb>-<rl>=<dr>\,\text{kg/m}^3$."), ("Force", r"$F=\dfrac43\pi\left(<r>\times10^{-3}\right)^3\cdot<dr>\cdot10=<ans>\pi\times10^{-6}\,\text{N}$.")]

    def solve(self, p):
        c = p.r**3 / 75; x = c * (p.rb - p.rl)
        return x, [c * p.rb, c * (p.rb + p.rl), x * R(3, 4), 2 * x, x / 2, c * p.rl], {"dr": p.rb - p.rl}


class P08FallHeight(_P08Table):
    """Tier 1 — PYQ-backed (JELET 2025 q065, JEE Main 2024 JEE-P08-0025 and 2022
    0055: height of free fall that gives exactly the terminal velocity)."""

    template = "flu_fall_height"; difficulty = "hard"; tags = ["fluids", "stokes", "free-fall"]
    NAMES = "r rb rl eta"
    # Entry Reynolds numbers are all below 1 (max 3/4), so Stokes' law is
    # realistic at the entry speed (Step-8 remediation; the old pool
    # reached Reynolds numbers of roughly 2 to 48).
    POOL = [("1.5", 10000, 1000, "0.45"), ("1.5", 8000, 800, "0.36"), ("2", 10000, 1000, "0.8"),
            ("2", 8000, 800, "0.8"), ("2", 6300, 900, "0.48"), ("2.5", 8700, 1500, "1"),
            ("2.5", 8000, 800, "1"), ("2.5", 10000, 1000, "1"), ("3", 8700, 1500, "1.44"),
            ("3", 6300, 900, "1.08"), ("3", 8000, 800, "1.28"), ("3", 10000, 1000, "1.44"),
            ("3", 10000, 1000, "1.2"), ("3", 8000, 800, "1.2")]
    STEM = (r"A small ball of radius $<r>\,\text{mm}$ and density $<rb>\,\text{kg/m}^3$ is dropped from rest at a height $h$ above the surface of a deep liquid of density "
            r"$<rl>\,\text{kg/m}^3$ and coefficient of viscosity $<eta>\,\text{Pa s}$. Its velocity does not change after it enters the liquid. Assume that Stokes' law holds in the liquid and that "
            r"the drag of air is negligible, with $g=10\,\text{m/s}^2$. The value of $h$ is (in mm)")
    CONCEPT = r"The speed of free fall $\sqrt{2gh}$ must equal the terminal speed $v_t=\dfrac{2r^2(\rho-\sigma)g}{9\eta}$."
    STEPS = [("Terminal speed", r"$v_t=\dfrac{2\left(<r>\times10^{-3}\right)^2\cdot(<rb>-<rl>)\cdot10}{9\cdot<eta>}\,\text{m/s}=<v>\,\text{cm/s}$."),
             ("Height", r"$h=\dfrac{<v>^2}{2\cdot1000}\,\text{cm}=\dfrac{<v>^2}{200}\,\text{mm}=<ans>\,\text{mm}$.")]

    def solve(self, p):
        v = _p08_vt(p.r, p.rb, p.rl, p.eta); h = v**2 / 200
        return h, [2 * h, h / 2, 4 * h, v / 10, h * 10], {"v": v}


class P08FallHeightScaling(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2020 JEE-P08-0070: height of free fall
    proportional to the fourth power of the radius)."""

    template = "flu_fall_height_scaling"; difficulty = "medium"; tags = ["fluids", "stokes", "ratio"]
    NAMES = "h r1 r2"
    POOL = [(h, s, t) for h in (1, 2, 3, 4, 5, 16, 32, 48, 81, 162) for s, t in ((1, 2), (2, 3), (1, 3), (2, 1), (3, 2), (3, 1), (2, 4), (4, 2)) if R(h * t**4, s**4).q == 1 and R(h * t**4, s**4) <= 500]
    STEM = (r"A ball of radius $<r1>\,\text{mm}$ dropped from $<h>\,\text{cm}$ above a viscous liquid enters it with exactly its terminal velocity. A ball of the same material with radius "
            r"$<r2>\,\text{mm}$ must also enter the same liquid with its terminal velocity. Air drag is negligible and Stokes' law holds. It must be dropped from a height of (in cm)")
    CONCEPT = r"$2gh=v_t^2$ and $v_t\propto r^2$, so $h\propto r^4$."
    STEPS = [("Ratio of the terminal speeds", r"$\left(\dfrac{<r2>}{<r1>}\right)^2=<k2>$."), ("Height", r"$h_2=<h>\cdot\left(<k2>\right)^2=<ans>\,\text{cm}$.")]

    def solve(self, p):
        k = p.r2 / p.r1
        return p.h * k**4, [p.h * k**2, p.h * k, p.h * k**3, p.h / k**4, p.h, p.h * k**5], {"k2": k**2}


class P08HeatRate(_P08Table):
    """Tier 1 — PYQ-backed (JELET 2022 q052: rate of heat production of a sphere
    at terminal velocity, proportional to the fifth power of the radius)."""

    template = "flu_heat_rate"; difficulty = "hard"; tags = ["fluids", "stokes", "power"]
    NAMES = "H r1 r2"
    POOL = [(h, s, t) for h in (2, 3, 4, 5, 32, 64, 96, 243, 486) for s, t in ((1, 2), (2, 1), (3, 2), (2, 3), (1, 3), (3, 1), (2, 4)) if R(h * t**5, s**5).q == 1 and R(h * t**5, s**5) <= 1500]
    STEM = (r"A small sphere of radius $<r1>\,\text{mm}$ falls through a viscous liquid with its terminal velocity, and heat is produced at the rate of $<H>\,\mu\text{W}$. For a sphere of the "
            r"same material with radius $<r2>\,\text{mm}$ falling with its terminal velocity in the same liquid, Stokes' law gives heat production at the rate of (in $\mu\text{W}$)")
    CONCEPT = r"The rate is $Fv_t$ with $F=\dfrac43\pi r^3(\rho-\sigma)g\propto r^3$ and $v_t\propto r^2$, so it is proportional to $r^5$."
    STEPS = [("Ratio of the radii", r"$\dfrac{r_2}{r_1}=\dfrac{<r2>}{<r1>}$."), ("Rate", r"$H_2=<H>\cdot\left(\dfrac{<r2>}{<r1>}\right)^5=<ans>\,\mu\text{W}$.")]

    def solve(self, p):
        k = p.r2 / p.r1
        return p.H * k**5, [p.H * k**2, p.H * k**3, p.H * k**4, p.H, p.H * k**6, p.H / k**5], {}


class P08RiverShear(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2022 JEE-P08-0051: depth of a river from the
    shearing stress between its layers)."""

    template = "flu_river_shear"; difficulty = "easy"; tags = ["fluids", "viscosity", "velocity-gradient"]
    NAMES = "v tau"
    POOL = [(v, t) for v in ("1", "1.5", "2", "3", "4", "4.5", "6") for t in ("0.25", "0.5", "0.75", "1.5", "2") if (R(v) / R(t)).q in (1, 2) and 1 < R(v) / R(t) <= 16]
    STEM = (r"The surface water of a river moves at $<v>\,\text{m/s}$ and the water at the bed is at rest. The speed changes uniformly with depth. The shearing stress between horizontal layers is "
            r"$<tau>\times10^{-3}\,\text{N/m}^2$ and the coefficient of viscosity of water is $10^{-3}\,\text{Pa s}$. The depth of the river is (in m)")
    CONCEPT = r"Newton's law of viscosity: $\dfrac FA=\dfrac{\eta v}{d}$."
    STEPS = [("Velocity gradient", r"$\dfrac vd=\dfrac{<tau>\times10^{-3}}{10^{-3}}=<tau>\,\text{s}^{-1}$."), ("Depth", r"$d=\dfrac{<v>}{<tau>}=<ans>\,\text{m}$.")]

    def solve(self, p):
        x = p.v / p.tau
        return x, [p.v * p.tau, 1 / x, 2 * x, x / 2, 10 * x], {}


class P08PlateDrag(_P08Table):
    """Tier 2 — canonical in-scope gap (Newton's law of viscosity: force that
    drags a plate over a liquid film)."""

    template = "flu_plate_drag"; difficulty = "easy"; tags = ["fluids", "viscosity", "velocity-gradient"]
    NAMES = "S t eta v"
    POOL = [(s, t, e, v) for s in (50, 100, 200, 400) for t in ("0.5", "1", "2", "2.5") for e in ("0.8", "1", "1.2", "1.5") for v in (2, 3, 5, 10)
            if (s * R(e) * v / R(t)).q == 1 and 50 <= s * R(e) * v / R(t) <= 3000]
    STEM = (r"A flat plate of area $<S>\,\text{cm}^2$ rests on an oil film $<t>\,\text{mm}$ thick that covers a fixed table. The coefficient of viscosity of the oil is $<eta>\,\text{Pa s}$. The "
            r"velocity in the film changes uniformly. The horizontal force that keeps the plate moving at $<v>\,\text{cm/s}$ is (in mN)")
    CONCEPT = r"$F=\eta A\dfrac vt$, where $t$ is the thickness of the film."
    STEPS = [("Velocity gradient", r"$\dfrac vt=\dfrac{<v>\times10^{-2}}{<t>\times10^{-3}}=<gr>\,\text{s}^{-1}$."), ("Force", r"$F=<eta>\cdot<S>\times10^{-4}\cdot<gr>\,\text{N}=<ans>\,\text{mN}$.")]

    def solve(self, p):
        x = p.eta * p.S * p.v / p.t
        return x, [x / 10, 10 * x, 2 * x, x / 2, p.eta * p.S * p.v * p.t], {"gr": 10 * p.v / p.t}


class P08SeriesTubes(_P08Table):
    """Tier 1 — PYQ-backed (JELET 2026 Q49: pressure differences across two
    capillary tubes joined in series)."""

    template = "flu_series_tubes"; difficulty = "medium"; tags = ["fluids", "poiseuille", "ratio"]
    NAMES = "p q"
    POOL = [(p, q) for p in (2, 3, 4, 6, 8) for q in (2, 3) if (p, q) != (2, 2)]
    STEM = (r"Two narrow tubes $A$ and $B$ are joined end to end and carry the same streamline flow of a viscous liquid. Tube $B$ is $<p>$ times as long as $A$, and its radius is $<q>$ times that "
            r"of $A$. The ratio (pressure difference across $A$) : (pressure difference across $B$) is")
    CONCEPT = r"Poiseuille's equation $Q=\dfrac{\pi\,\Delta P\,r^4}{8\eta L}$ with equal $Q$ gives $\Delta P\propto\dfrac{L}{r^4}$."
    STEPS = [("Write the ratio", r"$\dfrac{\Delta P_A}{\Delta P_B}=\dfrac{L_A}{L_B}\left(\dfrac{r_B}{r_A}\right)^4$."), ("Substitute", r"$\dfrac{<q>^4}{<p>}=<ans>$.")]

    def solve(self, p):
        return p.q**4 / p.p, [p.p / p.q**4, p.q**2 / p.p, p.q**4 * p.p, p.q**4, p.q / p.p], {}


class P08PipeFlowScaling(_P08Table):
    """Tier 2 — canonical in-scope gap (Poiseuille's equation: flow rate after
    the length and radius of the tube are changed)."""

    template = "flu_pipe_flow_scaling"; difficulty = "medium"; tags = ["fluids", "poiseuille", "ratio"]
    NAMES = "Q k l"
    POOL = [(q, k, l) for q in (4, 5, 6, 8, 10, 12) for k in (2, 3) for l in (2, 3, 4, 8) if q * k**4 % l == 0]
    STEM = (r"A liquid flows in streamlines through a narrow tube at $<Q>\,\text{cm}^3/\text{s}$. The tube is replaced by one with $<k>$ times its radius and $<l>$ times its length, and the "
            r"pressure difference between the ends is kept the same. The flow is still streamline. The rate of flow becomes (in $\text{cm}^3/\text{s}$)")
    CONCEPT = r"$Q=\dfrac{\pi\,\Delta P\,r^4}{8\eta L}\propto\dfrac{r^4}{L}$."
    STEPS = [("Factor", r"$\dfrac{<k>^4}{<l>}=<c>$."), ("Rate", r"$Q'=<Q>\cdot<c>=<ans>\,\text{cm}^3/\text{s}$.")]

    def solve(self, p):
        c = p.k**4 / p.l
        return p.Q * c, [p.Q * p.k**2 / p.l, p.Q * p.k**4, p.Q * p.k / p.l, p.Q * p.k**4 * p.l, p.Q * p.k**3 / p.l], {"c": c}


class P08GraphShape(_P08Table):
    """Tier 1 — PYQ-backed (JELET 2025 q051 and WBJEE 2026 Physics Q27: v-t graph
    of a sphere falling in a viscous fluid; WBJEE 2020 Physics Q3 and JEE Main
    2025 JEE-P08-0014: terminal velocity against viscosity and radius). The
    curves are described in words, so no figure is needed."""

    template = "flu_graph_shape"; difficulty = "medium"; tags = ["fluids", "stokes", "graph"]
    NAMES = "yy xx"
    SHAPES = {
        "level": r"\text{a curve that rises ever more slowly and levels off}", "decay": r"\text{a curve that falls ever more slowly towards zero}",
        "parabola": r"\text{a parabola that starts at the origin}", "line": r"\text{a straight line through the origin}", "hyperbola": r"\text{a rectangular hyperbola}",
    }
    FACTS = {
        ("the speed of the ball", "time"): ("level", r"$v=v_t\left(1-e^{-t/\tau}\right)$"),
        ("the acceleration of the ball", "time"): ("decay", r"$\dfrac{dv}{dt}=\dfrac{v_t}{\tau}\,e^{-t/\tau}$"),
        ("the viscous force on the ball", "time"): ("level", r"$F=6\pi\eta rv$ with $v=v_t\left(1-e^{-t/\tau}\right)$"),
        ("the viscous force on the ball", "its speed"): ("line", r"$F=6\pi\eta rv$"),
        ("the terminal speed", "the radius of the ball"): ("parabola", r"$v_t=\dfrac{2(\rho-\sigma)g}{9\eta}\,r^2$"),
        ("the terminal speed", "the square of the radius of the ball"): ("line", r"$v_t=\dfrac{2(\rho-\sigma)g}{9\eta}\,r^2$"),
        ("the terminal speed", "the coefficient of viscosity of the liquid"): ("hyperbola", r"$v_t\,\eta=\dfrac{2r^2(\rho-\sigma)g}{9}$, a constant"),
    }
    POOL = list(FACTS)
    STEM = (r"A small solid ball is released from rest just below the surface of a deep viscous liquid less dense than the ball. Stokes' law holds, and all quantities that are not plotted stay "
            r"fixed. The graph of $\text{<yy>}$ (vertical axis) against $\text{<xx>}$ (horizontal axis) is")
    CONCEPT = r"The equation of motion is $m\dfrac{dv}{dt}=(m-m_l)g-6\pi\eta rv$, where $m_l$ is the mass of the displaced liquid."
    STEPS = [("Relation between the plotted quantities", r"<rel>."), ("Shape", r"This relation gives $<ans>$.")]

    def solve(self, p):
        s, rel = self.FACTS[p.yy, p.xx]
        return self.SHAPES[s], [], {"rel": rel}

    def options(self, rng, p, gold, wrong):
        # A rectangular hyperbola (v_t against eta) also falls ever more
        # slowly towards zero, so the decay description is never offered
        # alongside it: exactly one option may be true (Step-8 MAJOR).
        gold_key = next(k for k, w in self.SHAPES.items() if w == gold)
        rest = [w for k, w in self.SHAPES.items()
                if k != gold_key and not (gold_key == "hyperbola" and k == "decay")]
        return build_options_text(rng, [gold] + rng.sample(rest, 3), [0])


# ── Statements and reasons ───────────────────────────────────────────────────

_P08_TRUE = [
    ("The pressure is the same at all points of one horizontal level in a connected liquid at rest", r"$P=P_0+\rho gh$ depends only on the depth"),
    ("Extra pressure applied to an enclosed liquid is passed on equally in all directions", "this is Pascal's law"),
    ("Liquids become less viscous when they are heated", "the cohesion between their molecules weakens"),
    ("Gases become more viscous when they are heated", "faster molecules carry more momentum between the layers"),
    ("Two streamlines of a steady flow never cross", "at a crossing point the liquid would have two velocities at once"),
    ("The nature of the flow in a pipe is decided by the Reynolds number", "a small number means streamline flow, a large one turbulent flow"),
    ("In a horizontal pipe the pressure of a non-viscous liquid is lower where it moves faster", r"$P+\dfrac12\rho v^2$ is constant"),
    ("The buoyant force on a body fully under water does not depend on its depth", r"the water is incompressible, so $\rho Vg$ stays the same"),
    ("Bernoulli's equation applies to the steady flow of a non-viscous, incompressible liquid", "these are the conditions used to derive it"),
    ("A ball that falls at its terminal velocity has zero acceleration", "the weight, the buoyant force and the drag balance"),
    ("A ball falling through oil has a greater terminal velocity when the oil is warmer", r"$v_t\propto\dfrac1\eta$ and warm oil is less viscous"),
    ("The pressure at the bottom of an open vessel depends on the depth of the liquid and not on the shape of the vessel", r"$P=P_0+\rho gh$"),
]
_P08_FALSE = [
    ("Liquids become more viscous when they are heated", "their viscosity falls on heating"),
    ("The buoyant force on a body equals its own weight whether it floats or sinks", "for a sinking body the buoyant force is less than the weight"),
    ("In a pipe of varying width a liquid moves faster where the pipe is wider", "$Av$ is constant, so it is slower there"),
    ("The terminal velocity of a ball is proportional to its radius", "it is proportional to the square of the radius"),
    ("The speed of the liquid leaving a small hole in an open tank depends on the density of the liquid", r"$v=\sqrt{2gh}$ does not contain the density"),
    ("Bernoulli's equation is an expression of the conservation of momentum", "it expresses the conservation of energy"),
    ("Streamline flow occurs only when the Reynolds number is very large", "it occurs at small Reynolds numbers"),
    ("A ball thrown fast into oil has a greater terminal velocity than one released from rest", "the terminal velocity does not depend on the starting speed"),
    ("When ice floating in pure water melts, the water level rises", "the melted ice fills just the volume it displaced"),
    ("A hydraulic lift gives out more work than is put in", "it multiplies the force, not the work"),
]


class P08StatementPair(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2023 JEE-P08-0032: two statements on the
    pressure in a liquid; WBJEE 2019 WBJEE-SOLVED-106: validity of Bernoulli's
    equation)."""

    template = "flu_statement_pair"; difficulty = "medium"; tags = ["fluids", "concept", "statements"]
    WORDS = [r"\text{Both I and II are true}", r"\text{I is true but II is false}", r"\text{I is false but II is true}", r"\text{Both I and II are false}"]
    STEM = r"Statement I: $\text{<s1>}$. Statement II: $\text{<s2>}$. Choose the correct option."

    def make(self, rng: SeededRNG):
        t1, t2 = rng.choice([(1, 1), (1, 0), (0, 1), (0, 0)])
        s1, s2 = rng.choice(_P08_TRUE if t1 else _P08_FALSE), rng.choice(_P08_TRUE if t2 else _P08_FALSE)
        assert s1 != s2
        gold = 2 * (1 - t1) + (1 - t2)
        options, correct = build_options_text(rng, self.WORDS, [gold])
        body = [("Statement I", t1, s1), ("Statement II", t2, s2)]
        return {
            "stem": _p08_fill(self.STEM, {"s1": s1[0], "s2": s2[0]}), "options": options, "correct_letters": correct,
            "solution": {
                "conceptSummary": "Judge each statement separately.",
                "steps": [{"stepNumber": i, "title": n, "bodyLatex": f"{'True' if t else 'False'}: {s[1]}."} for i, (n, t, s) in enumerate(body, start=1)],
                "verification_note": f"fact table: ({t1}, {t2}).",
            },
            "dedup_key": tuple(sorted((s1[0], s2[0]))),
        }


class P08StatementSelect(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2025 JEE-P08-0014 and JEE-P07-0012: choose
    all correct statements on viscosity and flow)."""

    template = "flu_statement_select"; difficulty = "hard"; tags = ["fluids", "concept", "statements"]
    STEM = r"Consider the statements. P: $\text{<P>}$. Q: $\text{<Q>}$. R: $\text{<R>}$. S: $\text{<S>}$. The correct statements are"

    def make(self, rng: SeededRNG):
        n = rng.choice([2, 3])
        rows = [(1, s) for s in rng.sample(_P08_TRUE, n)] + [(0, s) for s in rng.sample(_P08_FALSE, 4 - n)]
        rows = rng.sample(rows, 4)

        def name(ls):
            return r"\text{" + ", ".join(ls[:-1]) + " and " + ls[-1] + " only}"

        true = [L for L, (t, _) in zip("PQRS", rows) if t]
        subsets = [list(c) for k in (2, 3) for c in combinations("PQRS", k) if list(c) != true]
        options, correct = build_options_text(rng, [name(true)] + [name(c) for c in rng.sample(subsets, 3)], [0])
        return {
            "stem": _p08_fill(self.STEM, {L: s[0] for L, (_, s) in zip("PQRS", rows)}), "options": options, "correct_letters": correct,
            "solution": {
                "conceptSummary": "Judge each statement separately.",
                "steps": [{"stepNumber": i, "title": f"Statement {L}", "bodyLatex": f"{'True' if t else 'False'}: {s[1]}."}
                          for i, (L, (t, s)) in enumerate(zip("PQRS", rows), start=1)],
                "verification_note": f"fact table: true = {''.join(true)}.",
            },
            "dedup_key": tuple(sorted(s[0] for _, s in rows)),
        }


class P08AssertionReason(_P08Table):
    """Tier 1 — PYQ-backed (JEE Main 2023 JEE-P08-0034 and 0036, 2022 0049:
    assertion and reason on terminal velocity, Pascal's law and viscosity)."""

    template = "flu_assertion_reason"; difficulty = "medium"; tags = ["fluids", "concept", "assertion-reason"]
    NAMES = "A R code why"
    WORDS = {"E": r"\text{A and R are true; R explains A}", "N": r"\text{A and R are true; R does not explain A}",
             "TF": r"\text{A is true but R is false}", "FT": r"\text{A is false but R is true}"}
    POOL = [
        ("Pressing the brake pedal of a car lightly can produce a large force at the wheels", "Pressure applied to an enclosed liquid is transmitted undiminished to every part of it", "E",
         "The same pressure acts on pistons of larger area."),
        ("A steel ship floats although a solid steel ball sinks", "The mean density of the ship with the air inside it is less than that of water", "E",
         "The ship displaces its own weight of water before it is covered."),
        ("Large raindrops reach the ground faster than fine drizzle", "The terminal velocity of a drop increases with its radius", "E", "A larger drop has a larger terminal velocity."),
        ("The stream of water from a tap becomes narrower as it falls", "The volume of water crossing every section of the stream each second is the same", "E",
         "The falling water speeds up, so its cross-section must shrink."),
        ("Honey flows more easily on a hot day", "The viscosity of a liquid decreases when its temperature rises", "E", "Warm honey is less viscous."),
        ("A roof can be lifted off a house during a storm", "The pressure in a horizontal air stream is lower where its speed is higher", "E",
         "Fast air above the roof has a lower pressure than the still air below it."),
        ("Pressure multiplied by time has the same dimensions as the coefficient of viscosity", "The coefficient of viscosity is the tangential force per unit area divided by the velocity gradient", "E",
         "The velocity gradient has the dimension of 1/time, so stress divided by it has the dimensions of pressure times time."),
        ("An error of 1 percent in the radius of a ball gives an error of 2 percent in its calculated terminal velocity", "The terminal velocity of a ball is inversely proportional to its radius", "TF",
         r"$v_t\propto r^2$ gives the factor 2, so the reason is false."),
        ("A body weighs less in water than in air", "The buoyant force on an immersed body equals the weight of the body", "TF", "The buoyant force equals the weight of the displaced water."),
        ("Dam walls are made thicker at the bottom", "The pressure in a liquid decreases with depth", "TF", "The pressure increases with depth, and so the wall is thicker there."),
        ("The viscosity of air increases when it is heated", "The Reynolds number has no dimensions", "N", "Both sentences are true, but they are not related."),
        ("Water leaves a hole near the bottom of a tank faster than one near the top", "Two streamlines of a steady flow never cross", "N",
         "Both sentences are true, but the speed is greater because the lower hole is deeper."),
        ("A ball falling at terminal velocity has no net force on it", "Ice floats on water because it is less dense", "N", "Both sentences are true, but they are not related."),
        ("The terminal velocity of a ball depends on the speed with which it is thrown into the liquid", "At terminal velocity the weight of the ball is balanced by the drag and the buoyant force", "FT",
         "The balance of forces does not contain the starting speed."),
        ("A floating block of wood would sink deeper in the same water on the Moon", "The weight of the block and the buoyant force are both proportional to the acceleration due to gravity", "FT",
         "The acceleration due to gravity cancels, so the submerged part does not change."),
        ("The speed of water in a full horizontal pipe is greater where the pipe is wider", "The volume of an incompressible liquid entering a pipe each second equals the volume leaving it", "FT",
         "Equal volumes per second mean a lower speed in the wider part."),
    ]
    STEM = r"Assertion (A): $\text{<A>}$. Reason (R): $\text{<R>}$. Choose the correct option."
    CONCEPT = "Decide first whether each sentence is true, then whether the reason accounts for the assertion."
    STEPS = [("Physics", r"<why>"), ("Conclusion", r"$<ans>$.")]

    def solve(self, p):
        return self.WORDS[p.code], [], {}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, [gold] + [w for w in self.WORDS.values() if w != gold], [0])
