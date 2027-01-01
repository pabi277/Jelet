"""P11 · Thermodynamics — SymPy-verified procedural generators.

Heat (Q=mcΔT), work done in isothermal expansion (W=nRT ln(V2/V1) — using
simplified clean numbers), internal energy change (ΔU=nCvΔT), and Mayer's
relation (Cp−Cv=R).
"""
from __future__ import annotations
import re
from types import SimpleNamespace
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, build_options_text, latex_expr

R = sp.Rational(8314, 1000)  # universal gas constant R = 8.314 J/(mol·K)


class P11Heat(BaseGenerator):
    unit_id = "P11"; subject_id = "PHYS"; template = "thermo_heat"
    difficulty = "easy"; tags = ["thermodynamics", "heat"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([2, 3, 4, 5]))
        c = sp.Integer(rng.choice([2, 4]))
        dT = sp.Integer(rng.choice([2, 3, 4]))
        Q = sp.simplify(m * c * dT)
        values = [Q, m * c, Q / 2, Q + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [Q, Q + 1, Q - 1, Q + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A mass $m={m}\\,\\text{{kg}}$ is heated with specific heat $c={c}\\,\\text{{J/(kg}}\\cdot\\text{{K)}}$ "
                f"through a temperature rise $\\Delta T={dT}\\,\\text{{K}}$. The heat $Q$ supplied is (SI units throughout)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$Q=mc\\Delta T$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply Q = mcΔT",
                     "bodyLatex": f"$Q = {m}\\cdot{c}\\cdot{dT} = {latex_expr(Q)}\\,\\text{{J}}$."},
                ],
                "verification_note": f"sympy: Q = m*c*dT = {Q}.",
            },
        }


class P11InternalEnergy(BaseGenerator):
    unit_id = "P11"; subject_id = "PHYS"; template = "thermo_internal"
    difficulty = "medium"; tags = ["thermodynamics", "internal-energy"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([1, 2, 3]))
        Cv = sp.Integer(rng.choice([3, 5]))
        dT = sp.Integer(rng.choice([2, 4]))
        dU = sp.simplify(n * Cv * dT)
        values = [dU, n * Cv, dU / 2, dU + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [dU, dU + 1, dU - 1, dU + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"An ideal gas has $n={n}$ moles, molar heat capacity at constant volume "
                f"$C_v={Cv}\\,\\text{{J/(mol}}\\cdot\\text{{K)}}$ and is heated through "
                f"$\\Delta T={dT}\\,\\text{{K}}$. The change in internal energy "
                f"$\\Delta U$ is (SI units throughout)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\Delta U=nC_v\\Delta T$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply ΔU = nCvΔT",
                     "bodyLatex": f"$\\Delta U = {n}\\cdot{Cv}\\cdot{dT} = {latex_expr(dU)}\\,\\text{{J}}$."},
                ],
                "verification_note": f"sympy: dU = n*Cv*dT = {dU}.",
            },
        }


class P11WorkIsothermal(BaseGenerator):
    unit_id = "P11"; subject_id = "PHYS"; template = "thermo_work_isobaric"
    difficulty = "hard"; tags = ["thermodynamics", "work"]

    def make(self, rng: SeededRNG):
        P = sp.Integer(rng.choice([2, 3, 4, 5]))
        dV = sp.Integer(rng.choice([2, 3, 4, 5]))
        W = sp.simplify(P * dV)
        values = [W, P + dV, W / 2, W + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [W, W + 1, W - 1, W + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A gas expands at constant pressure $P={P}\\,\\text{{Pa}}$ through a volume "
                f"change $\\Delta V={dV}\\,\\text{{m}}^3$. The work $W$ done by the gas is (SI units throughout)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$W=P\\Delta V$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply W = PΔV",
                     "bodyLatex": f"$W = {P}\\cdot{dV} = {latex_expr(W)}\\,\\text{{J}}$."},
                ],
                "verification_note": f"sympy: W = P*dV = {W}.",
            },
        }


class P11MayerRelation(BaseGenerator):
    unit_id = "P11"; subject_id = "PHYS"; template = "thermo_mayer"
    difficulty = "medium"; tags = ["thermodynamics", "mayer"]

    def make(self, rng: SeededRNG):
        # realistic molar heat capacities at constant volume, in J/(mol·K);
        # a wide pool keeps the template producing >= 10 unique stems.
        Cv = sp.Rational(rng.choice([8, 10, 12, 15, 18, 20, 22, 25, 27, 28, 30]), 1)
        Cp = sp.simplify(Cv + R)
        values = [Cp, Cv, Cp - 1, Cv + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [Cp, Cp + 1, Cp - 1, Cp + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For an ideal gas the molar heat capacity at constant volume is "
                f"$C_v={latex_expr(Cv)}\\,\\text{{J/(mol}}\\cdot\\text{{K)}}$ and "
                f"$R=8.314\\,\\text{{J/(mol}}\\cdot\\text{{K)}}$. The molar heat capacity at constant "
                f"pressure $C_p$ is (SI units throughout)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$C_p=C_v+R$ (Mayer's relation).",
                "steps": [
                    {"stepNumber": 1, "title": "Apply Cp = Cv + R",
                     "bodyLatex": f"$C_p = {latex_expr(Cv)} + 8.314 = {latex_expr(Cp)}\\,\\text{{J/(mol}}\\cdot\\text{{K)}}$."},
                ],
                "verification_note": f"sympy: Cp = Cv + R = {Cp}.",
            },
        }


# ─────────────────────────────────────────────────────────────────────────────
# Phase 20 — exact-four Thermodynamics templates.
# A template is a parameter table (NAMES / POOL), a stem and solution text with
# <name> slots, and solve(p), which returns (key, wrong answers, extra slots).
# Pool entries are ints, short-decimal strings (printed raw), or words.
# ─────────────────────────────────────────────────────────────────────────────
_SLOT = re.compile(r"<(\w+)>")


def _p11_num(x):
    """Printed table entry -> exact number; words stay words."""
    try:
        return sp.Rational(x)
    except (TypeError, ValueError):
        return x


def _p11_fill(text, slots):
    def put(m):
        v = slots[m.group(1)]
        return latex_expr(v) if isinstance(v, sp.Basic) else str(v)
    return _SLOT.sub(put, text)


def _p11_clean(x):
    """Exact rationals pass through untouched (nsimplify would rewrite a
    rational like 4568543/1250 as an unreadable radical product)."""
    return x if x.is_Rational else sp.nsimplify(x)


def _p11_round_int(x):
    """Round to the nearest integer, half up (inputs are positive here)."""
    return sp.Integer(int(x + sp.Rational(1, 2))) if x >= 0 else -sp.Integer(int(-x + sp.Rational(1, 2)))


def _p11_options(rng, gold, wrong, hi=None):
    """Key plus three wrong values. The number of options below the key is drawn
    at random, so the size rank of the key carries no information. The wrong
    answers of the template come first; simple multiples of the key fill gaps.
    Always exactly three distractors (top-up from the other side). With hi set,
    candidates above hi are pruned (physically impossible options, e.g. a
    mixing temperature above 100 °C)."""
    gold = _p11_clean(gold)
    pads = [gold * sp.Rational(n, d) for n, d in ((1, 2), (2, 1), (3, 2), (2, 3), (3, 4), (4, 3), (3, 1), (1, 3), (1, 4), (4, 1), (5, 4), (4, 5), (5, 2), (2, 5))]
    if gold.is_Integer:
        pads = [x for x in pads if x.is_Integer] + [gold + k for k in (1, 2, 3)] + [gold - k for k in (1, 2, 3) if gold > k] + pads
    pads = pads + [gold + 1, gold + 2, gold - 1, gold - 2]
    seen, low, high = [gold], [], []
    for x in list(wrong) + pads:
        x = _p11_clean(x)
        if x <= 0 or x in seen or (hi is not None and x > hi) or (gold.is_Rational and not x.is_Rational):
            continue
        if gold.is_Rational and x.is_Rational:
            # Readability (Step-8 delta-2 lesson from P10): a candidate must stay
            # readable at the key's scale — no huge exact denominators, no
            # magnitude orders away from the key. The pads are key multiples,
            # so they always survive; only degenerate explicit traps are pruned.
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
        raise AssertionError("_p11_options: fewer than three distractors")
    # No key-by-shape leak: at least one distractor must share the key's
    # integer/non-integer shape.
    if chosen and not any(c.is_Integer == gold.is_Integer for c in chosen):
        same_shape = [x for x in seen[1:] if x not in chosen and x.is_Integer == gold.is_Integer]
        if same_shape:
            chosen[-1] = same_shape[0]
    return build_options(rng, [gold] + chosen, [0])


class _P11Table(BaseGenerator):
    """Common make() of the table-driven templates."""

    unit_id = "P11"; subject_id = "PHYS"
    NAMES = ""; POOL = (); STEM = ""; CONCEPT = ""; STEPS = ()
    OPTION_HI = None   # optional upper bound pruning impossible distractors

    def stem_text(self, p):
        return self.STEM

    def solve(self, p):
        raise NotImplementedError

    def options(self, rng, p, gold, wrong):
        return _p11_options(rng, gold, wrong, hi=self.OPTION_HI)

    def make(self, rng: SeededRNG):
        row = rng.choice(self.POOL)
        shown = dict(zip(self.NAMES.split(), row))
        p = SimpleNamespace(**{k: _p11_num(v) for k, v in shown.items()})
        gold, wrong, extra = self.solve(p)
        options, correct = self.options(rng, p, gold, wrong)
        slots = {**shown, "ans": gold, **extra}
        return {
            "stem": _p11_fill(self.stem_text(p), slots),
            "options": options, "correct_letters": correct,
            "solution": {
                "conceptSummary": _p11_fill(self.CONCEPT, slots),
                "steps": [{"stepNumber": i, "title": t, "bodyLatex": _p11_fill(b, slots)}
                          for i, (t, b) in enumerate(self.STEPS, start=1)],
                "verification_note": _p11_fill("sympy: <ans>.", {"ans": str(gold)}),
            },
            "dedup_key": row,
        }


# ── JELET-anchored types (Tier 1, verified in-repo) ──────────────────────────

class P11FirstLawPath(_P11Table):
    """Tier 1 — PYQ-backed (JELET 2025 q057: same two states by two paths;
    ΔU path-independent, so the second work follows from Q1, W1, Q2).
    Numbers re-drawn; the official item is 200 J / 80 J / 144 J."""

    template = "tx_first_law_path"; difficulty = "medium"; tags = ["thermodynamics", "first-law"]
    NAMES = "q1 w1 q2"
    POOL = [
        (300, 120, 210), (250, 90, 185), (400, 150, 320),
        (220, 70, 190), (360, 140, 260), (500, 180, 380),
    ]
    STEM = (r"A gas is taken from state $A$ to state $B$ along path 1, absorbing $<q1>\,\text{J}$ "
            r"of heat and doing $<w1>\,\text{J}$ of work. Along path 2 it absorbs $<q2>\,\text{J}$ "
            r"of heat. The work done by the gas along path 2 is")
    CONCEPT = (r"Internal energy is a state function, so $\Delta U$ is the same on either path. "
               r"With the physics convention $\Delta U = Q - W$ ($W$ = work done by the gas), the "
               r"second work follows from the first path's $\Delta U$.")
    STEPS = [
        ("State-function step", r"Path 1 gives $\Delta U = Q_1 - W_1 = <q1> - <w1> = <du>\,\text{J}$, the same on path 2."),
        ("Second path", r"On path 2, $W_2 = Q_2 - \Delta U = <q2> - <du> = <ans>\,\text{J}$."),
    ]

    def solve(self, p):
        du = p.q1 - p.w1
        gold = p.q2 - du
        return gold, [du, p.w1, p.q2 - p.w1], {"du": du}


class P11IsobaricWorkFraction(_P11Table):
    """Tier 1 — PYQ-backed (JELET 2022 q055, figure form: isobaric W/Q for a
    monoatomic gas; study-pack worked example is the diatomic twin). Text
    variant: gamma printed, ratio of W or ΔU to Q asked."""

    template = "tx_isobaric_work_fraction"; difficulty = "medium"; tags = ["thermodynamics", "first-law", "isobaric"]
    NAMES = "shape gnum gfrac ratio code"
    POOL = [
        ("monoatomic", "5/3", r"\dfrac{5}{3}", r"\dfrac{\Delta W}{\Delta Q}", 0),
        ("rigid diatomic", "7/5", r"\dfrac{7}{5}", r"\dfrac{\Delta W}{\Delta Q}", 0),
        ("monoatomic", "5/3", r"\dfrac{5}{3}", r"\dfrac{\Delta U}{\Delta Q}", 1),
        ("rigid diatomic", "7/5", r"\dfrac{7}{5}", r"\dfrac{\Delta U}{\Delta Q}", 1),
        ("polyatomic", "4/3", r"\dfrac{4}{3}", r"\dfrac{\Delta W}{\Delta Q}", 0),
        ("polyatomic", "4/3", r"\dfrac{4}{3}", r"\dfrac{\Delta U}{\Delta Q}", 1),
    ]
    STEM = (r"An ideal <shape> gas with adiabatic index $\gamma = <gfrac>$ expands at constant "
            r"pressure, absorbing heat $\Delta Q$. The ratio $<ratio>$ is")
    CONCEPT = (r"At constant pressure $W = P\Delta V = nR\Delta T$, $\Delta U = nC_V\Delta T$ and "
               r"$\Delta Q = nC_P\Delta T$, with $C_P/C_V = \gamma$, so the splits are fixed by $\gamma$ alone.")
    STEPS = [
        ("Split the heat", r"$\dfrac{\Delta W}{\Delta Q} = \dfrac{R}{C_P} = 1 - \dfrac{1}{\gamma}$ and $\dfrac{\Delta U}{\Delta Q} = \dfrac{C_V}{C_P} = \dfrac{1}{\gamma}$, with $\gamma = <gfrac>$."),
        ("Ratio", r"The asked ratio is $<ans>$."),
    ]

    def solve(self, p):
        g = p.gnum
        wfrac = 1 - 1 / g
        gold = wfrac if p.code == 0 else 1 / g
        return gold, [1 / g if p.code == 0 else wfrac, g, sp.Rational(1, 2)], {}


class P11MixtureGamma(_P11Table):
    """Tier 1 — PYQ-backed (JELET 2022 q066: 1 mol H2 + 1 mol He mixture;
    single-correct variant: gamma of a monoatomic/diatomic mixture)."""

    template = "tx_mixture_gamma"; difficulty = "medium"; tags = ["thermodynamics", "gamma", "mixture"]
    NAMES = "n1 n2"
    POOL = [(3, 2), (1, 2), (2, 1), (3, 1), (1, 3), (2, 3)]
    STEM = (r"A closed vessel holds a mixture of $<n1>\,\text{mol}$ of a monoatomic ideal gas "
            r"and $<n2>\,\text{mol}$ of a rigid diatomic ideal gas. The adiabatic index "
            r"$\gamma = C_P/C_V$ of the mixture is")
    CONCEPT = (r"Heat capacities add over the components: per mole of mixture "
               r"$C_V = (n_1 \cdot \tfrac{3}{2}R + n_2 \cdot \tfrac{5}{2}R)/(n_1+n_2)$ and "
               r"$C_P = C_V + R$, so $\gamma$ is their quotient.")
    STEPS = [
        ("Component capacities", r"Monoatomic: $C_V = \tfrac{3}{2}R$, $C_P = \tfrac{5}{2}R$; rigid diatomic: $C_V = \tfrac{5}{2}R$, $C_P = \tfrac{7}{2}R$. Scale by $<n1>$ mol and $<n2>$ mol and add."),
        ("Mixture gamma", r"$\gamma = C_P/C_V = <ans>$."),
    ]

    def solve(self, p):
        n1, n2 = p.n1, p.n2
        cv = (n1 * sp.Rational(3, 2) + n2 * sp.Rational(5, 2)) / (n1 + n2)
        cp = cv + 1
        gold = cp / cv
        trap = (n1 * sp.Rational(5, 3) + n2 * sp.Rational(7, 5)) / (n1 + n2)
        return gold, [trap, sp.Rational(5, 3), sp.Rational(7, 5)], {}


class P11VrmsScaling(_P11Table):
    """Tier 1 — PYQ-backed (JELET 2023 q047: pressure tripled at constant T;
    rms speed unchanged). Variants scale T by perfect squares."""

    template = "tx_vrms_scaling"; difficulty = "easy"; tags = ["thermodynamics", "kinetic-theory", "rms-speed"]
    NAMES = "v chg fac"
    POOL = [
        (300, r"the pressure is made $3$ times, the temperature remaining constant", "1"),
        (200, r"the temperature is made $4$ times", "2"),
        (150, r"the temperature is made $9$ times", "3"),
        (400, r"the temperature is reduced to $\dfrac{1}{4}$ of its initial value", "1/2"),
        (250, r"the pressure is made $2$ times, the temperature remaining constant", "1"),
        (500, r"the temperature is reduced to $\dfrac{1}{9}$ of its initial value", "1/3"),
    ]
    STEM = (r"The root-mean-square speed of the molecules of an ideal gas is $<v>\,\text{m/s}$. "
            r"If <chg>, the root-mean-square speed becomes")
    CONCEPT = (r"For an ideal gas $v_{\text{rms}} = \sqrt{3RT/M}$: it depends on the absolute "
               r"temperature only, never on pressure or density at fixed $T$.")
    STEPS = [
        ("Temperature scaling", r"$v_{\text{rms}} \propto \sqrt{T}$ at fixed gas; a pressure change at constant $T$ leaves it untouched. Here the speed is multiplied by the factor $<fac>$."),
        ("New speed", r"$v' = <v> \times <fac> = <ans>\,\text{m/s}$."),
    ]

    def solve(self, p):
        gold = p.v * p.fac
        return gold, [p.v, p.v / p.fac, p.v * p.fac * p.fac if p.fac != 1 else 2 * p.v], {}


class P11AdiabaticGamma(_P11Table):
    """Tier 1 — PYQ-backed (JELET 2023 q048, figure form: gamma read off an
    adiabat/isotherm figure; the numbers lived only in the figure). Text
    variant: gamma from the temperature ratio of a reversible adiabatic
    volume change, TV^(γ−1) = const, with perfect-power ratios."""

    template = "tx_adiabatic_gamma"; difficulty = "hard"; tags = ["thermodynamics", "adiabatic", "gamma"]
    NAMES = "t1 t2 vfrac g dir"
    POOL = [
        (300, 1200, r"\dfrac{1}{8}", "5/3", 0),
        (300, 1200, r"\dfrac{1}{32}", "7/5", 0),
        (400, 1200, r"\dfrac{1}{27}", "4/3", 0),
        (1200, 300, "8", "5/3", 1),
        (250, 1000, r"\dfrac{1}{8}", "5/3", 0),
        (350, 1050, r"\dfrac{1}{27}", "4/3", 0),
    ]
    STEMS = (
        r"An ideal gas at $<t1>\,\text{K}$ undergoes a reversible adiabatic change in which "
        r"its volume becomes $<vfrac>$ of the initial volume; the temperature ends at "
        r"$<t2>\,\text{K}$. The adiabatic index $\gamma$ of the gas is",
        r"An ideal gas at $<t1>\,\text{K}$ undergoes a reversible adiabatic change in which "
        r"its volume becomes $<vfrac>$ times the initial volume; the temperature ends at "
        r"$<t2>\,\text{K}$. The adiabatic index $\gamma$ of the gas is",
    )
    CONCEPT = (r"For a reversible adiabat $TV^{\gamma-1} = \text{const}$, so "
               r"$T_2/T_1 = (V_1/V_2)^{\gamma-1}$ and $\gamma - 1 = \ln(T_2/T_1)/\ln(V_1/V_2)$.")
    STEPS = [
        ("Adiabatic relation", r"$T V^{\gamma-1} = \text{const}$ connects the temperatures $<t1>\,\text{K}$, $<t2>\,\text{K}$ with the volume ratio."),
        ("Gamma", r"$\gamma = 1 + \ln(T_2/T_1)/\ln(V_1/V_2) = <ans>$."),
    ]

    def stem_text(self, p):
        return self.STEMS[int(p.dir)]

    def solve(self, p):
        g = p.g
        return g, [1 / (g - 1) if g != 1 else 2, g - 1, 2 * g], {}


class P11FirstLawStatement(_P11Table):
    """Tier 1 — PYQ-backed (JELET 2024 q053: first law = conservation of
    energy). Reworded stem and options; widened to the law statements."""

    template = "tx_first_law_statement"; difficulty = "easy"; tags = ["thermodynamics", "first-law", "concept"]
    NAMES = "ask gold o1 o2 o3 why"
    POOL = [
        ("Which quantity does the first law of thermodynamics state is conserved in every process?",
         r"\text{energy}", r"\text{momentum}", r"\text{charge}", r"\text{entropy}",
         "The first law, ΔQ = ΔU + W, is energy conservation for thermal processes."),
        ("The Zeroth law of thermodynamics introduces and defines",
         r"\text{temperature, through thermal equilibrium}", r"\text{work, through a moving piston}",
         r"\text{entropy, through reversible paths}", r"\text{heat capacity, through calorimetry}",
         "The Zeroth law: systems in thermal equilibrium with a third share a common temperature."),
        ("In the physics sign convention ΔQ = ΔU + W, the term W denotes",
         r"\text{the work done by the system}", r"\text{the work done on the system}",
         r"\text{the heat rejected by the system}", r"\text{the change in entropy of the system}",
         "Physics convention: W is work done BY the gas; chemistry flips both signs."),
        ("For an ideal gas, internal energy U depends on",
         r"\text{temperature only}", r"\text{pressure and volume separately}",
         r"\text{the process path taken}", r"\text{the container's shape}",
         "U = (f/2)nRT for an ideal gas — a state function of temperature alone."),
    ]
    STEM = r"<ask>"
    CONCEPT = r"First principles: ΔQ = ΔU + W with the physics sign convention (W = work done by the system)."
    STEPS = [("Fact", r"<why>")]

    def solve(self, p):
        return p.gold, [], {}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, [gold, p.o1, p.o2, p.o3], [0])


class P11AdiabatSteepness(_P11Table):
    """Tier 1 — PYQ-backed (JELET 2024 q070, figure form: steepness of two
    adiabats identifies the gases). Text variant: gases named in words,
    options are the gas names."""

    template = "tx_adiabat_steepness"; difficulty = "easy"; tags = ["thermodynamics", "adiabatic", "gamma", "concept"]
    NAMES = "ask gold o1 o2 o3 why"
    POOL = [
        ("On a P–V diagram, adiabats for helium and for nitrogen pass through a common point. The steeper adiabat is the one for",
         r"\text{helium}", r"\text{nitrogen}", r"\text{neither; both curves coincide}", r"\text{it cannot be decided from the diagram}",
         "A monoatomic gas (γ = 5/3) has a steeper adiabat than a diatomic gas (γ = 7/5)."),
        ("On a P–V diagram, adiabats for argon and for oxygen pass through a common point. The steeper adiabat is the one for",
         r"\text{argon}", r"\text{oxygen}", r"\text{neither; both curves coincide}", r"\text{it cannot be decided from the diagram}",
         "Argon is monoatomic (γ = 5/3); oxygen is diatomic (γ = 7/5), so its adiabat is less steep."),
        ("On a P–V diagram, adiabats for neon and for carbon dioxide pass through a common point. The shallower adiabat is the one for",
         r"\text{carbon dioxide}", r"\text{neon}", r"\text{neither; both curves coincide}", r"\text{it cannot be decided from the diagram}",
         "Carbon dioxide (polyatomic, γ ≈ 4/3) has the shallower adiabat, below neon (γ = 5/3)."),
        ("On a P–V diagram, adiabats for hydrogen and for helium pass through a common point. The shallower adiabat is the one for",
         r"\text{hydrogen}", r"\text{helium}", r"\text{neither; both curves coincide}", r"\text{it cannot be decided from the diagram}",
         "Hydrogen is diatomic (γ = 7/5); helium is monoatomic (γ = 5/3) and hence steeper."),
    ]
    STEM = r"<ask>"
    CONCEPT = r"The adiabat slope −γP/V is γ times the isotherm slope, so a larger γ means a steeper adiabat."
    STEPS = [("Fact", r"<why>")]

    def solve(self, p):
        return p.gold, [], {}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, [gold, p.o1, p.o2, p.o3], [0])


class P11MixingTemperature(_P11Table):
    """Tier 1 — PYQ-backed (JELET 2025 q061: equal masses of three liquids,
    two mixed temperatures given, third asked; specific heats inferred).
    Numbers re-drawn."""

    template = "tx_mixing_temperature"; difficulty = "medium"; tags = ["thermodynamics", "calorimetry", "mixing"]
    NAMES = "ta tb tc tab tbc"
    POOL = [
        (20, 30, 40, 26, 34), (10, 20, 30, 15, 24), (5, 15, 25, 10, 19),
        (12, 18, 27, 15, 22), (15, 25, 35, 20, 29), (8, 14, 20, 11, 17),
    ]
    STEM = (r"Liquid A is at $<ta>^\circ\text{C}$, liquid B at $<tb>^\circ\text{C}$ and liquid C "
            r"at $<tc>^\circ\text{C}$. Equal masses of A and B mixed together settle at "
            r"$<tab>^\circ\text{C}$, and equal masses of B and C mixed together settle at "
            r"$<tbc>^\circ\text{C}$. The temperature when equal masses of A and C are mixed is")
    CONCEPT = (r"In an isolated mixture the heat lost equals the heat gained: $m s \Delta T$ balances "
               r"pair by pair, which fixes the specific-heat ratios; the third mixture then follows.")
    STEPS = [
        ("Specific-heat ratios", r"From A+B: $s_A(<tab>-<ta>) = s_B(<tb>-<tab>)$; from B+C: $s_B(<tbc>-<tb>) = s_C(<tc>-<tbc>)$."),
        ("Third mixture", r"Equal masses of A and C settle at $<ans>^\circ\text{C}$."),
    ]

    def solve(self, p):
        sa = sp.Rational(p.tb - p.tab, p.tab - p.ta)
        sc = sp.Rational(p.tbc - p.tb, p.tc - p.tbc)
        gold = (sa * p.ta + sc * p.tc) / (sa + sc)
        return gold, [(p.ta + p.tc) / 2, p.tab, p.tbc], {}


class P11HeatingCurve(_P11Table):
    """Tier 1 — PYQ-backed (JELET 2025 q062, figure form: slope of segment DE
    on a temperature–heat graph). Text variant: segment meanings in words."""

    template = "tx_heating_curve"; difficulty = "easy"; tags = ["thermodynamics", "heating-curve", "concept"]
    NAMES = "ask gold o1 o2 o3 why"
    POOL = [
        ("On a temperature versus heat-supplied graph for a substance heated at a steady rate, a horizontal segment represents",
         r"\text{a change of state at constant temperature}", r"\text{the substance warming up steadily}",
         r"\text{heat being lost to the surroundings}", r"\text{the substance cooling down}",
         "During a phase change all supplied heat goes into latent heat; the temperature stays fixed."),
        ("On a temperature versus heat-supplied graph, the slope of a sloping segment in a single phase is governed by",
         r"\text{the reciprocal of the heat capacity}", r"\text{the latent heat of the substance}",
         r"\text{the rate of heat supply}", r"\text{the melting point of the substance}",
         "In one phase Q = msΔT, so dT/dQ = 1/(ms): the slope measures inverse heat capacity."),
        ("On a temperature versus heat-supplied graph, a steeper sloping segment (same mass) indicates",
         r"\text{a smaller heat capacity}", r"\text{a larger heat capacity}",
         r"\text{a higher latent heat}", r"\text{a lower melting point}",
         "Slope = 1/(ms); steeper means smaller heat capacity for the same mass."),
        ("On a temperature versus heat-supplied graph, a flat segment after a sloping liquid segment represents",
         r"\text{boiling at constant temperature}", r"\text{the liquid warming up}",
         r"\text{the vapour cooling down}", r"\text{no heat being supplied}",
         "The second flat segment is vaporisation: heat becomes latent heat of vaporisation."),
    ]
    STEM = r"<ask>"
    CONCEPT = r"With steady heating, temperature rises as Q = msΔT in one phase (slope 1/(ms)) and stays flat during a phase change."
    STEPS = [("Fact", r"<why>")]

    def solve(self, p):
        return p.gold, [], {}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, [gold, p.o1, p.o2, p.o3], [0])


class P11PhaseMixing(_P11Table):
    """Tier 1 — PYQ-backed (JELET 2025 q069, multi-correct steam+ice form;
    single-correct variant: final equilibrium temperature). Heat balance:
    the steam side releases latent heat PLUS cooling of the condensate from
    100 °C to T, i.e. ms[540 + (100 − T)] = mi[80 + T] (S = 1 cal/g°C);
    forgetting the condensate-cooling term is the designed trap (and was
    the round-1 build's own error, caught at Step 8). Numbers re-drawn;
    every pool row sits strictly inside the all-condense/all-melt regime
    (solve asserts 0 < T < 100). Distractors are capped at 100 °C."""

    template = "tx_phase_mixing"; difficulty = "medium"; tags = ["thermodynamics", "calorimetry", "phase-change"]
    NAMES = "ms mi"
    OPTION_HI = 100
    POOL = [(1, 4), (2, 7), (1, 6), (2, 9), (3, 10), (1, 5)]
    STEM = (r"$<ms>\,\text{kg}$ of steam at $100^\circ\text{C}$ is mixed with $<mi>\,\text{kg}$ of ice "
            r"at $0^\circ\text{C}$ in an insulated vessel. Given $S_{\text{water}} = 1\,\text{cal/g}^\circ\text{C}$, "
            r"$L_F = 80\,\text{cal/g}$ and $L_V = 540\,\text{cal/g}$, the final equilibrium "
            r"temperature of the mixture is")
    CONCEPT = (r"Heat lost by the condensing steam — latent heat plus cooling of the "
               r"condensate from $100^\circ\text{C}$ down to the final $T$ — melts the ice "
               r"and warms its water: $m_s[540 + (100-T)] = m_i[80+T]$ (kcal, "
               r"$S = 1\,\text{cal/g}^\circ\text{C}$).")
    STEPS = [
        ("Heat balance", r"Condensing $<ms>\,\text{kg}$ of steam releases $<ms> \times 540$ kcal, and cooling that condensate to the final $T$ releases a further $<ms>(100-T)$ kcal. Melting $<mi>\,\text{kg}$ of ice takes $<mi> \times 80$ kcal, and warming the melt water to $T$ takes $<mi>T$ kcal."),
        ("Equilibrium", r"$<ms>[540+(100-T)] = <mi>[80+T]$, so $T = (<cn> - <ml>)/(<ms> + <mi>) = <ans>^\circ\text{C}$."),
    ]

    def solve(self, p):
        # ms[540 + (100-T)] = mi[80 + T]  =>  T = (640 ms - 80 mi)/(ms + mi)
        gold = (640 * p.ms - 80 * p.mi) / (p.ms + p.mi)
        assert 0 < gold < 100, "phase-mixing pool row outside the all-condense/all-melt regime"
        old_law = (540 * p.ms - 80 * p.mi) / (p.ms + p.mi)   # condensate cooling forgotten
        forgot_melt = 640 * p.ms / (p.ms + p.mi)             # latent heat of fusion forgotten
        return gold, [old_law, forgot_melt, 100 - gold], {"cn": 640 * p.ms, "ml": 80 * p.mi}


class P11FirstLawNumeric(_P11Table):
    """Tier 2 — canonical gap-fill (first law ΔU = Q − W, physics convention;
    three ask directions; the printed step names the rearranged relation
    per kind (ΔU = Q − W / W = Q − ΔU / Q = ΔU + W, Step-8 delta minor A).
    The same numeric shape appears as jelet-2022-q084
    (tagged C05 in the papers); kept Tier-2 here since that item is not
    P11-tagged."""

    template = "tx_first_law_numeric"; difficulty = "easy"; tags = ["thermodynamics", "first-law"]
    NAMES = "kind q w du"
    POOL = [
        (0, 250, 90, 0), (0, 180, 75, 0), (0, 320, 140, 0),
        (1, 300, 0, 190), (1, 420, 0, 250), (1, 260, 0, 150),
        (2, 0, 140, 230), (2, 0, 85, 160), (2, 0, 210, 340),
    ]
    STEMS = (
        r"An ideal-gas system absorbs $<q>\,\text{J}$ of heat and does $<w>\,\text{J}$ of work. Its change in internal energy $\Delta U$ is",
        r"An ideal-gas system absorbs $<q>\,\text{J}$ of heat and its internal energy changes by $\Delta U = <du>\,\text{J}$. The work done by the system is",
        r"An ideal-gas system does $<w>\,\text{J}$ of work and its internal energy changes by $\Delta U = <du>\,\text{J}$. The heat absorbed by the system is",
    )
    CONCEPT = r"Physics sign convention: $\Delta Q = \Delta U + W$, so $\Delta U = Q - W$ with $W$ the work done by the gas."
    STEPS = [
        ("First law", r"Apply $<rel>$ (physics convention) with the stated values: $<eq> = <ans>\,\text{J}$."),
        ("Result", r"The asked quantity is $<ans>\,\text{J}$."),
    ]

    def stem_text(self, p):
        return self.STEMS[int(p.kind)]

    def solve(self, p):
        if p.kind == 0:
            gold = p.q - p.w
            wrong = [p.q + p.w, p.w, p.du]
            eq = f"{p.q} - {p.w}"
            rel = r"\Delta U = Q - W"
        elif p.kind == 1:
            gold = p.q - p.du
            wrong = [p.q + p.du, p.du, p.w]
            eq = f"{p.q} - {p.du}"
            rel = r"W = Q - \Delta U"
        else:
            gold = p.du + p.w
            wrong = [p.du - p.w if p.du > p.w else p.du + p.w + 10, p.du, p.w]
            eq = f"{p.du} + {p.w}"
            rel = r"Q = \Delta U + W"
        return gold, wrong, {"eq": eq, "rel": rel}


class P11GammaFromF(_P11Table):
    """Tier 2 — canonical gap-fill (γ = 1 + 2/f from degrees of freedom)."""

    template = "tx_gamma_from_f"; difficulty = "easy"; tags = ["thermodynamics", "gamma", "degrees-of-freedom"]
    NAMES = "f shape mode"
    POOL = [
        (3, "monoatomic", 0), (5, "rigid diatomic", 0), (6, "polyatomic", 0),
        (3, "monoatomic", 1), (5, "rigid diatomic", 1), (6, "polyatomic", 1),
    ]
    STEMS = (
        r"An ideal gas has $<f>$ degrees of freedom per molecule. Its adiabatic index $\gamma = C_P/C_V$ is",
        r"A <shape> ideal gas (rigid molecules) has adiabatic index $\gamma = C_P/C_V$ equal to",
    )
    CONCEPT = r"Equipartition gives $C_V = \tfrac{f}{2}R$ and Mayer's relation $C_P = C_V + R$, hence $\gamma = 1 + 2/f$."
    STEPS = [
        ("Mayer plus equipartition", r"$C_V = \tfrac{f}{2}R$ and $C_P = C_V + R$, so $\gamma = C_P/C_V = 1 + 2/f$."),
        ("Gamma", r"For the stated gas, $\gamma = <ans>$."),
    ]

    def stem_text(self, p):
        return self.STEMS[int(p.mode)]

    def solve(self, p):
        gold = 1 + sp.Rational(2, 1) / p.f
        return gold, [p.f / (p.f + 2), sp.Rational(2, 1) / p.f, gold + sp.Rational(1, 3)], {}


class P11IsothermalWork(_P11Table):
    """Tier 2 — canonical gap-fill (isothermal work W = nRT ln(V2/V1);
    the logarithm value is supplied in the stem, keeping options exact)."""

    template = "tx_isothermal_work"; difficulty = "medium"; tags = ["thermodynamics", "isothermal", "work"]
    NAMES = "n T lnv lnval"
    POOL = [
        (1, 300, "2", "0.693"), (2, 300, "2", "0.693"), (3, 300, "2", "0.693"),
        (1, 400, "3", "1.099"), (2, 350, "3", "1.099"), (1, 300, "3", "1.099"),
    ]
    STEM = (r"$<n>$ mol of an ideal gas at $<T>\,\text{K}$ expands isothermally until its volume "
            r"is $<lnv>$ times the initial volume. Taking $\ln <lnv> = <lnval>$ (with "
            r"$R = 8.314\,\text{J mol}^{-1}\text{K}^{-1}$), the work done by the gas is")
    CONCEPT = (r"Isothermally $\Delta U = 0$, so the absorbed heat equals the work: "
               r"$W = \int P\,dV = nRT\ln(V_2/V_1)$.")
    STEPS = [
        ("Isothermal work", r"$W = nRT\ln(V_2/V_1) = <n> \times 8.314 \times <T> \times <lnval>$."),
        ("Work", r"$W \approx <ans>\,\text{J}$ (nearest joule; the printed logarithm has three decimals)."),
    ]

    def solve(self, p):
        # Inputs carry 3-4 significant figures; the key is rounded to the
        # nearest joule rather than printed as a many-digit exact fraction.
        gold = _p11_round_int(p.n * R * p.T * p.lnval)
        wrong = [_p11_round_int(p.n * R * p.T * (p.lnv - 1)), _p11_round_int(p.n * R * p.T), gold / 2]
        return gold, wrong, {}


class P11IsochoricHeat(_P11Table):
    """Tier 2 — canonical gap-fill (constant-volume heating: W = 0,
    ΔQ = ΔU = nCvΔT; Cp substitution is the trap)."""

    template = "tx_isochoric_heat"; difficulty = "medium"; tags = ["thermodynamics", "isochoric", "heat"]
    NAMES = "n f shape dt"
    POOL = [
        (2, 3, "monoatomic", 50), (1, 5, "rigid diatomic", 40), (3, 5, "rigid diatomic", 30),
        (2, 5, "rigid diatomic", 60), (4, 3, "monoatomic", 25), (1, 3, "monoatomic", 80),
    ]
    STEM = (r"$<n>$ mol of a <shape> ideal gas ($f = <f>$) in a rigid vessel "
            r"($R = 8.314\,\text{J mol}^{-1}\text{K}^{-1}$) is heated through "
            r"$\Delta T = <dt>\,\text{K}$. The heat absorbed is")
    CONCEPT = (r"At constant volume $W = P\Delta V = 0$, so $\Delta Q = \Delta U = nC_V\Delta T$ "
               r"with $C_V = \tfrac{f}{2}R$ — $C_P$ would be the wrong capacity here.")
    STEPS = [
        ("No work at constant V", r"$C_V = \tfrac{f}{2}R$ for $f = <f>$; $\Delta Q = nC_V\Delta T$."),
        ("Heat", r"$\Delta Q = <ans>\,\text{J}$."),
    ]

    def solve(self, p):
        cv = p.f * R / 2
        gold = p.n * cv * p.dt
        return gold, [p.n * (cv + R) * p.dt, p.n * cv * (p.dt + 10), gold / 2], {}


class P11AdiabaticWork(_P11Table):
    """Tier 2 — canonical gap-fill (adiabatic expansion work W = −ΔU =
    nCv(T1 − T2); Cp substitution is the trap)."""

    template = "tx_adiabatic_work"; difficulty = "medium"; tags = ["thermodynamics", "adiabatic", "work"]
    NAMES = "n f t1 t2"
    POOL = [
        (1, 3, 500, 300), (2, 5, 600, 350), (1, 5, 450, 300),
        (3, 3, 550, 400), (2, 3, 700, 500), (1, 5, 800, 500),
    ]
    STEM = (r"$<n>$ mol of an ideal gas with $f = <f>$ degrees of freedom "
            r"($R = 8.314\,\text{J mol}^{-1}\text{K}^{-1}$) expands adiabatically, its "
            r"temperature falling from $<t1>\,\text{K}$ to $<t2>\,\text{K}$. The work done "
            r"by the gas is")
    CONCEPT = (r"Adiabatically $Q = 0$, so the work comes from internal energy: "
               r"$W = -\Delta U = nC_V(T_1 - T_2)$ with $C_V = \tfrac{f}{2}R$.")
    STEPS = [
        ("Work from ΔU", r"$W = n \cdot \tfrac{f}{2}R \cdot (T_1 - T_2)$ with the given values."),
        ("Work", r"$W = <ans>\,\text{J}$."),
    ]

    def solve(self, p):
        cv = p.f * R / 2
        gold = p.n * cv * (p.t1 - p.t2)
        return gold, [p.n * (cv + R) * (p.t1 - p.t2), p.n * cv * (p.t1 - p.t2) / 2], {}


class P11CarnotEfficiency(_P11Table):
    """Tier 2 — canonical gap-fill (Carnot efficiency in kelvin; the °C
    ratio is the designed trap)."""

    template = "tx_carnot_efficiency"; difficulty = "easy"; tags = ["thermodynamics", "carnot", "efficiency"]
    NAMES = "th tc"
    POOL = [(127, 27), (227, 27), (327, 127), (177, 77), (97, 37), (277, 27)]
    STEM = (r"A Carnot engine works between a source at $<th>^\circ\text{C}$ and a sink at "
            r"$<tc>^\circ\text{C}$. Its efficiency is")
    CONCEPT = (r"Carnot efficiency $\eta = 1 - T_C/T_H$ needs absolute temperatures: "
               r"convert $^\circ\text{C}$ to kelvin (add 273) before taking the ratio.")
    STEPS = [
        ("To kelvin", r"$T_H = <th> + 273 = <thk>\,\text{K}$ and $T_C = <tc> + 273 = <tck>\,\text{K}$."),
        ("Efficiency", r"$\eta = 1 - T_C/T_H = <ans>$."),
    ]

    def solve(self, p):
        thk = p.th + 273
        tck = p.tc + 273
        gold = 1 - tck / thk
        return gold, [1 - p.tc / p.th, tck / thk, 1 - tck / (thk + 100)], {"thk": thk, "tck": tck}


class P11CarnotWork(_P11Table):
    """Tier 2 — canonical gap-fill (Carnot work output W = ηQH; the rejected
    heat QH − W is the designed trap)."""

    template = "tx_carnot_work"; difficulty = "medium"; tags = ["thermodynamics", "carnot", "engine"]
    NAMES = "th tc qh"
    POOL = [
        (127, 27, 600), (227, 127, 900), (327, 87, 1200),
        (177, 27, 750), (97, 37, 740), (277, 77, 1050),
    ]
    STEM = (r"A Carnot engine working between $<th>^\circ\text{C}$ and $<tc>^\circ\text{C}$ "
            r"absorbs $<qh>\,\text{J}$ of heat from the source per cycle. The work output "
            r"per cycle is")
    CONCEPT = (r"$\eta = 1 - T_C/T_H$ in kelvin and $W = \eta Q_H$; the rest of the heat, "
               r"$Q_H - W$, is rejected to the sink.")
    STEPS = [
        ("Efficiency first", r"$T_H = <thk>\,\text{K}$, $T_C = <tck>\,\text{K}$, so $\eta = 1 - T_C/T_H$."),
        ("Work", r"$W = \eta Q_H = <ans>\,\text{J}$ per cycle."),
    ]

    def solve(self, p):
        thk = p.th + 273
        tck = p.tc + 273
        eta = 1 - tck / thk
        gold = eta * p.qh
        return gold, [p.qh - gold, eta * p.qh * 2, p.qh * (1 - p.tc / p.th)], {"thk": thk, "tck": tck}


class P11RefrigeratorCOP(_P11Table):
    """Tier 2 — canonical gap-fill (refrigerator COP = TC/(TH − TC) in
    kelvin; the heat-pump COP + 1 is the designed trap). Mode 0 prints °C,
    mode 1 prints kelvin (sub-zero sinks)."""

    template = "tx_refrigerator_cop"; difficulty = "medium"; tags = ["thermodynamics", "carnot", "refrigerator", "cop"]
    NAMES = "th tc mode"
    POOL = [
        (127, 27, 0), (227, 27, 0), (177, 77, 0),
        (400, 300, 1), (500, 300, 1), (350, 250, 1),
    ]
    STEMS = (
        r"A Carnot refrigerator works between $<th>^\circ\text{C}$ and $<tc>^\circ\text{C}$. Its coefficient of performance is",
        r"A Carnot refrigerator works between $<th>\,\text{K}$ and $<tc>\,\text{K}$. Its coefficient of performance is",
    )
    CONCEPT = (r"Refrigerator COP $= Q_C/W = T_C/(T_H - T_C)$ in kelvin; the heat-pump figure "
               r"for the same machine would be exactly one more.")
    STEPS = [
        ("Kelvin first", r"$T_H = <thk>\,\text{K}$ and $T_C = <tck>\,\text{K}$."),
        ("COP", r"$\text{COP} = T_C/(T_H - T_C) = <ans>$."),
    ]

    def stem_text(self, p):
        return self.STEMS[int(p.mode)]

    def solve(self, p):
        if p.mode == 0:
            thk, tck = p.th + 273, p.tc + 273
        else:
            thk, tck = p.th, p.tc
        gold = tck / (thk - tck)
        return gold, [gold + 1, 1 - tck / thk, thk / (thk - tck)], {"thk": thk, "tck": tck}


class P11CyclicArea(_P11Table):
    """Tier 2 — canonical gap-fill (net work in a clockwise rectangular
    P–V cycle = enclosed area ΔP·ΔV; cyclic ΔU = 0)."""

    template = "tx_cyclic_area"; difficulty = "medium"; tags = ["thermodynamics", "cyclic", "work"]
    NAMES = "p1 p2 v1 v2"
    POOL = [
        (1, 2, 1, 4), (2, 5, 1, 3), (1, 4, 2, 6),
        (3, 5, 2, 7), (1, 3, 1, 5), (2, 4, 3, 6),
    ]
    STEM = (r"An ideal gas describes a clockwise rectangular cycle $A \to B \to C \to D \to A$ on a "
            r"P–V diagram: its pressure rises from $<p1> \times 10^5\,\text{Pa}$ to "
            r"$<p2> \times 10^5\,\text{Pa}$ and its volume from $<v1>\,\text{m}^3$ to "
            r"$<v2>\,\text{m}^3$. The net work done by the gas in one cycle is")
    CONCEPT = (r"In a cycle $\Delta U = 0$, so net work equals net heat; on a P–V diagram the net "
               r"work is the enclosed area, positive for a clockwise cycle.")
    STEPS = [
        ("Enclosed area", r"Net work $= \Delta P \times \Delta V = (<p2>-<p1>) \times 10^5 \times (<v2>-<v1>)$."),
        ("Work", r"$W = <ans>\,\text{J}$ per cycle."),
    ]

    def solve(self, p):
        gold = (p.p2 - p.p1) * (p.v2 - p.v1) * 100000
        return gold, [p.p2 * p.v2 * 100000 - p.p1 * p.v1 * 100000,
                      (p.p2 - p.p1 + p.v2 - p.v1) * 100000, gold / 2], {}


class P11SecondLaw(_P11Table):
    """Tier 2 — canonical gap-fill (Kelvin–Planck and Clausius statements;
    identifying which statement is which / what is impossible)."""

    template = "tx_second_law"; difficulty = "easy"; tags = ["thermodynamics", "second-law", "concept"]
    NAMES = "ask gold o1 o2 o3 why"
    POOL = [
        ("Which of the following is the Kelvin–Planck statement of the second law?",
         r"\text{no cyclic engine can convert heat entirely into work}",
         r"\text{heat never flows from cold to hot by itself}",
         r"\text{entropy of an isolated system never decreases}",
         r"\text{energy is conserved in every process}",
         "Kelvin–Planck forbids 100 % efficient cyclic engines; the other options are Clausius, entropy form, and the first law."),
        ("Which of the following is the Clausius statement of the second law?",
         r"\text{heat never flows from cold to hot by itself}",
         r"\text{no cyclic engine can convert heat entirely into work}",
         r"\text{absolute zero cannot be reached in finite steps}",
         r"\text{internal energy is a state function}",
         "Clausius forbids spontaneous cold-to-hot heat flow without external work."),
        ("A proposed engine absorbs heat from a single reservoir and converts it entirely into work in a cycle. This device is impossible because it violates",
         r"\text{the Kelvin–Planck statement}", r"\text{the Clausius statement}",
         r"\text{the Zeroth law}", r"\text{Mayer's relation}",
         "A single-reservoir 100 % engine is exactly what Kelvin–Planck forbids."),
        ("A proposed device transfers heat from a cold body to a hot body with no work input and no other change. This device is impossible because it violates",
         r"\text{the Clausius statement}", r"\text{the Kelvin–Planck statement}",
         r"\text{the first law}", r"\text{the Zeroth law}",
         "Spontaneous cold-to-hot transfer with no other effect is what Clausius forbids."),
    ]
    STEM = r"<ask>"
    CONCEPT = r"Kelvin–Planck bans 100 % cyclic engines; Clausius bans spontaneous cold-to-hot heat flow."
    STEPS = [("Fact", r"<why>")]

    def solve(self, p):
        return p.gold, [], {}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, [gold, p.o1, p.o2, p.o3], [0])

class P11FreeExpansion(_P11Table):
    """Tier 2 — canonical gap-fill (free expansion of an ideal gas into
    vacuum: Q = W = ΔU = 0, ΔT = 0; PV^γ does not apply)."""

    template = "tx_free_expansion"; difficulty = "easy"; tags = ["thermodynamics", "free-expansion", "concept"]
    NAMES = "ask gold o1 o2 o3 why"
    POOL = [
        ("An ideal gas expands freely into an evacuated chamber (no external pressure). Its temperature",
         r"\text{remains unchanged}", r"\text{falls}", r"\text{rises}",
         r"\text{cannot be decided without the equation of state}",
         "Free expansion: Q = 0 and W = 0, so ΔU = 0; for an ideal gas U depends on T only."),
        ("In the free expansion of an ideal gas into vacuum, the change in internal energy ΔU is",
         r"\text{zero}", r"\text{positive}", r"\text{negative}", r"\text{equal to the work done by the gas}",
         "No heat flows and no work is done against zero external pressure, so ΔU = 0."),
        ("For the free expansion of an ideal gas, the relation PV^γ = const",
         r"\text{does not apply, as the process is irreversible}",
         r"\text{applies exactly, as in any adiabatic change}",
         r"\text{applies only above room temperature}",
         r"\text{applies only for monoatomic gases}",
         "PV^γ = const holds for reversible (quasi-static) adiabats only; free expansion is irreversible."),
        ("In a free expansion, the heat absorbed Q and the work done by the gas W are",
         r"\text{Q = 0 and W = 0}", r"\text{Q > 0 and W = 0}", r"\text{Q = 0 and W > 0}", r"\text{Q > 0 and W > 0}",
         "Insulated free expansion into vacuum exchanges neither heat nor work."),
    ]
    STEM = r"<ask>"
    CONCEPT = r"Free expansion: P_ext = 0 gives W = 0 and insulation gives Q = 0, hence ΔU = 0 and ΔT = 0 for an ideal gas."
    STEPS = [("Fact", r"<why>")]

    def solve(self, p):
        return p.gold, [], {}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, [gold, p.o1, p.o2, p.o3], [0])


class P11AdiabaticTemperature(_P11Table):
    """Tier 2 — canonical gap-fill (final temperature in a reversible
    adiabatic volume change, T2 = T1(V1/V2)^(γ−1); perfect-power ratios
    keep every key exact)."""

    template = "tx_adiabatic_temperature"; difficulty = "hard"; tags = ["thermodynamics", "adiabatic", "temperature"]
    NAMES = "t1 vfrac vfnum gfrac gnum dir"
    POOL = [
        (300, r"\dfrac{1}{8}", "1/8", r"\dfrac{5}{3}", "5/3", 0),
        (300, r"\dfrac{1}{32}", "1/32", r"\dfrac{7}{5}", "7/5", 0),
        (350, r"\dfrac{1}{27}", "1/27", r"\dfrac{4}{3}", "4/3", 0),
        (1200, "8", "8", r"\dfrac{5}{3}", "5/3", 1),
        (1050, "27", "27", r"\dfrac{4}{3}", "4/3", 1),
        (1400, "32", "32", r"\dfrac{7}{5}", "7/5", 1),
    ]
    STEMS = (
        r"An ideal gas ($\gamma = <gfrac>$) at $<t1>\,\text{K}$ is compressed reversibly and "
        r"adiabatically until its volume is $<vfrac>$ of the initial volume. Its final "
        r"temperature is",
        r"An ideal gas ($\gamma = <gfrac>$) at $<t1>\,\text{K}$ expands reversibly and "
        r"adiabatically until its volume is $<vfrac>$ times the initial volume. Its final "
        r"temperature is",
    )
    CONCEPT = (r"Reversible adiabat: $TV^{\gamma-1} = \text{const}$, so "
               r"$T_2 = T_1 (V_1/V_2)^{\gamma-1}$.")
    STEPS = [
        ("Adiabatic relation", r"$T_2 = T_1 (V_1/V_2)^{\gamma-1}$ with $\gamma = <gfrac>$ and the stated volume change."),
        ("Final temperature", r"$T_2 = <ans>\,\text{K}$."),
    ]

    def stem_text(self, p):
        return self.STEMS[int(p.dir)]

    def solve(self, p):
        gold = p.t1 * (1 / p.vfnum) ** (p.gnum - 1)
        return gold, [p.t1 * (1 / p.vfnum), p.t1, gold / 2], {}


class P11BulkModulus(_P11Table):
    """Tier 2 — canonical gap-fill (adiabatic bulk modulus K = γP vs the
    isothermal K = P trap)."""

    template = "tx_bulk_modulus"; difficulty = "easy"; tags = ["thermodynamics", "adiabatic", "bulk-modulus"]
    NAMES = "pbar gnum gfrac shape"
    POOL = [
        (2, "5/3", r"\dfrac{5}{3}", "monoatomic"), (3, "7/5", r"\dfrac{7}{5}", "rigid diatomic"), (1, "5/3", r"\dfrac{5}{3}", "monoatomic"),
        (4, "7/5", r"\dfrac{7}{5}", "rigid diatomic"), (5, "4/3", r"\dfrac{4}{3}", "polyatomic"), (2, "7/5", r"\dfrac{7}{5}", "rigid diatomic"),
    ]
    STEM = (r"A <shape> ideal gas ($\gamma = <gfrac>$) is at a pressure of $<pbar>\,\text{bar}$. "
            r"Its adiabatic bulk modulus is")
    CONCEPT = (r"Bulk modulus $K = -V\,dP/dV$: isothermal $K_T = P$, adiabatic "
               r"$K_{\text{ad}} = \gamma P$ — stiffer by the factor $\gamma$.")
    STEPS = [
        ("Adiabatic stiffness", r"$K_{\text{ad}} = \gamma P$ with $\gamma = <gfrac>$ and $P = <pbar>\,\text{bar}$."),
        ("Modulus", r"$K = <ans>\,\text{bar}$."),
    ]

    def solve(self, p):
        gold = p.gnum * p.pbar
        return gold, [p.pbar, p.gnum * p.gnum * p.pbar, gold / 2], {}


class P11IsothermalSplit(_P11Table):
    """Tier 2 — canonical gap-fill (isothermal ideal gas: ΔU = 0, so the
    absorbed heat equals the work done)."""

    template = "tx_isothermal_split"; difficulty = "easy"; tags = ["thermodynamics", "isothermal", "first-law"]
    NAMES = "kind q"
    POOL = [(0, 450), (1, 320), (0, 275), (1, 560), (0, 640), (1, 190)]
    STEMS = (
        r"In an isothermal expansion, an ideal gas absorbs $<q>\,\text{J}$ of heat. The work done by the gas is",
        r"In an isothermal expansion, an ideal gas does $<q>\,\text{J}$ of work. The heat absorbed by the gas is",
    )
    CONCEPT = (r"For an ideal gas $U$ depends on $T$ only, so isothermally $\Delta U = 0$ and "
               r"$Q = W$ by the first law.")
    STEPS = [
        ("Isothermal split", r"$\Delta U = 0$ forces $Q = W$: <split>."),
        ("Asked quantity", r"It equals $<ans>\,\text{J}$."),
    ]

    def stem_text(self, p):
        return self.STEMS[int(p.kind)]

    def solve(self, p):
        if p.kind == 0:
            split = f"the absorbed heat is ${p.q}\\,\\text{{J}}$, and that is exactly the work done by the gas"
        else:
            split = f"the work done by the gas is ${p.q}\\,\\text{{J}}$, and that is exactly the heat absorbed"
        return p.q, [p.q / 2, 2 * p.q, p.q + 10], {"split": split}
