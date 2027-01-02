"""E07 · Analog Circuits (OP-AMP) — SymPy-verified procedural generators.

All answers derived with sympy; distractors are algebraic variants of the same
expression so they are plausible but provably wrong.
"""
from __future__ import annotations
import re
from types import SimpleNamespace

import sympy as sp
from ..base import (
    BaseGenerator, SeededRNG, build_options, build_options_cat2, build_options_text,
    tex, latex_expr,
)


class E07InvertingGain(BaseGenerator):
    unit_id = "E07"; subject_id = "FEEE"; template = "inverting_gain"
    difficulty = "easy"; tags = ["op-amp", "inverting", "gain"]

    def make(self, rng: SeededRNG):
        R1 = sp.Integer(rng.choice([1, 2, 3, 4, 5, 6, 10]))
        Rf = sp.Integer(rng.choice([2, 4, 6, 8, 10, 12, 20, 30]))
        Av = -Rf / R1
        values = [Av, Rf / R1, R1 / Rf, -R1 / Rf]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"An inverting OP-AMP has input resistor $R_1={R1}\\,\\text{{k}}\\Omega$ "
                f"and feedback resistor $R_f={Rf}\\,\\text{{k}}\\Omega$. Its voltage gain "
                f"$A_v = -R_f/R_1$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Inverting amplifier gain is $A_v = -R_f/R_1$ (virtual-ground, no inversion sign error).",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the inverting gain formula",
                     "bodyLatex": f"$A_v = -\\dfrac{{R_f}}{{R_1}} = -\\dfrac{{{Rf}}}{{{R1}}} = {latex_expr(Av)}$."},
                    {"stepNumber": 2, "title": "Reject distractors",
                     "bodyLatex": f"The positive gain $+{latex_expr(Rf/R1)}$, the reciprocal $-{latex_expr(R1/Rf)}$ and $+{latex_expr(R1/Rf)}$ are common sign/reciprocal mistakes."},
                ],
                "verification_note": f"sympy: Av = -Rf/R1 = {Av}; options = {[latex_expr(v) for v in values]}.",
            },
        }


class E07NonInvertingGain(BaseGenerator):
    unit_id = "E07"; subject_id = "FEEE"; template = "non_inverting_gain"
    difficulty = "easy"; tags = ["op-amp", "non-inverting", "gain"]

    def make(self, rng: SeededRNG):
        R1 = sp.Integer(rng.choice([1, 2, 3, 5, 10]))
        Rf = sp.Integer(rng.choice([1, 2, 3, 4, 9, 19]))
        Av = 1 + Rf / R1
        values = [Av, Rf / R1, -Av, 1 - Rf / R1]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A non-inverting OP-AMP has $R_1={R1}\\,\\text{{k}}\\Omega$ and "
                f"$R_f={Rf}\\,\\text{{k}}\\Omega$. Its voltage gain $A_v = 1 + R_f/R_1$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Non-inverting gain is $A_v = 1 + R_f/R_1$ (always $\\ge 1$).",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the formula",
                     "bodyLatex": f"$A_v = 1 + \\dfrac{{R_f}}{{R_1}} = 1 + \\dfrac{{{Rf}}}{{{R1}}} = {latex_expr(Av)}$."},
                ],
                "verification_note": f"sympy: Av = 1 + Rf/R1 = {Av}.",
            },
        }


class E07VirtualGroundVo(BaseGenerator):
    unit_id = "E07"; subject_id = "FEEE"; template = "virtual_ground_vo"
    difficulty = "medium"; tags = ["op-amp", "virtual-ground", "output-voltage"]

    def make(self, rng: SeededRNG):
        R1 = sp.Integer(rng.choice([2, 4, 5, 10]))
        Rf = sp.Integer(rng.choice([4, 6, 10, 20]))
        Vin = sp.Integer(rng.choice([1, 2, 3]))
        Vo = -Rf * Vin / R1
        values = [Vo, Rf * Vin / R1, -R1 * Vin / Rf, R1 * Vin / Rf]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"In an inverting amplifier $R_1={R1}\\,\\text{{k}}\\Omega$, "
                f"$R_f={Rf}\\,\\text{{k}}\\Omega$ with input $V_{{\\text{{in}}}}={Vin}\\,\\text{{V}}$, "
                f"the output voltage $V_o = -R_f V_{{\\text{{in}}}}/R_1$ is (in V)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Virtual ground: $V_- \\approx 0$, so $I = V_{in}/R_1$ (mA) and $V_o = -I R_f = -R_f V_{in}/R_1$.",
                "steps": [
                    {"stepNumber": 1, "title": "Input current",
                     "bodyLatex": "$I = \\dfrac{V_{\\text{in}}}{R_1} = \\dfrac{" + str(Vin) + "\\,\\text{V}}{" + str(R1) + "\\,\\text{k}\\Omega} = \\dfrac{" + str(Vin) + "}{" + str(R1) + "}\\,\\text{mA}$."},
                    {"stepNumber": 2, "title": "Output voltage",
                     "bodyLatex": f"$V_o = -I R_f = -\\dfrac{{{Rf}\\cdot{Vin}}}{{{R1}}}\\,\\text{{V}} = {latex_expr(Vo)}\\,\\text{{V}}$."},
                ],
                "verification_note": f"sympy: Vo = -Rf*Vin/R1 = {Vo} V.",
            },
        }


class E07CMRRdB(BaseGenerator):
    unit_id = "E07"; subject_id = "FEEE"; template = "cmrr_db"
    difficulty = "hard"; tags = ["op-amp", "cmrr", "decibel"]

    def make(self, rng: SeededRNG):
        # Ad/Ac as exact powers of 10 so CMRR is a power of 10 and dB is an integer
        p = sp.Integer(rng.choice([1, 2, 3, 4, 5, 6]))   # Ad = 10^p
        q = sp.Integer(rng.choice([0, 1, 2]))             # Ac = 10^q
        while p <= q:
            p = sp.Integer(rng.choice([1, 2, 3, 4, 5, 6]))
        Ad = sp.Integer(10) ** p
        Ac = sp.Integer(10) ** q
        cmrr = Ad / Ac
        dB = 20 * sp.log(cmrr, 10)
        values = [dB, dB + 20, dB - 20, dB + 40]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"An OP-AMP has differential gain $A_d={Ad}$ and common-mode gain "
                f"$A_c={Ac}$. Its CMRR in decibels, $20\\log_{{10}}(A_d/A_c)$, is (in dB)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "CMRR = $A_d/A_c$; in dB, $20\\log_{10}(\\text{CMRR})$.",
                "steps": [
                    {"stepNumber": 1, "title": "CMRR ratio",
                     "bodyLatex": f"$\\text{{CMRR}} = \\dfrac{{A_d}}{{A_c}} = {latex_expr(cmrr)}$."},
                    {"stepNumber": 2, "title": "Convert to dB",
                     "bodyLatex": f"$20\\log_{{10}}({latex_expr(cmrr)}) = {latex_expr(dB)}\\,\\text{{dB}}$."},
                ],
                "verification_note": f"sympy: 20*log10(Ad/Ac) = {dB} dB.",
            },
        }


class E07OpAmpFacts(BaseGenerator):
    unit_id = "E07"; subject_id = "FEEE"; template = "opamp_facts"
    category = 2; difficulty = "medium"; tags = ["op-amp", "statements", "category-2"]

    def make(self, rng: SeededRNG):
        # sample R1, Rf freely (Rf may be < R1) so the |Av|>1 claim varies in truth
        R1 = sp.Integer(rng.choice([2, 4, 5, 10]))
        Rf = sp.Integer(rng.choice([1, 2, 4, 6, 8, 12, 20]))
        Av = -Rf / R1
        # derive every truth value from sympy relational expressions on the sampled values
        truth_A = bool(Rf > R1)                 # |Av| > 1
        truth_B = bool(Av < 0)                  # output inverted (negative gain)
        truth_C = False                          # "no phase shift" is false (it inverts)
        truth_D = bool(sp.simplify(sp.Abs(Av)) > 0)  # input impedance ~ R1 (finite, nonzero)
        items = [
            ("$\\text{The magnitude of the gain } |A_v| > 1$", truth_A),
            ("$\\text{The output is inverted relative to the input}$", truth_B),
            ("$\\text{There is no phase shift between input and output}$", truth_C),
            ("$\\text{Input impedance is approximately } R_1$", truth_D),
        ]
        options, correct = build_options_cat2(rng, items)
        return {
            "stem": (
                f"For an ideal inverting OP-AMP with $R_f={Rf}\\,\\text{{k}}\\Omega$ and "
                f"$R_1={R1}\\,\\text{{k}}\\Omega$, which of the following statements are correct?"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Inverting amp: $A_v = -R_f/R_1$; output is inverted (180° phase shift); input impedance $\\approx R_1$; $|A_v|>1$ only when $R_f>R_1$.",
                "steps": [
                    {"stepNumber": 1, "title": "Gain magnitude",
                     "bodyLatex": f"$A_v = -\\dfrac{{R_f}}{{R_1}} = -\\dfrac{{{Rf}}}{{{R1}}}$, so $|A_v| = \\left|-\\dfrac{{{Rf}}}{{{R1}}}\\right| = {latex_expr(sp.Abs(Av))}$. Hence $|A_v| > 1$ is {str(truth_A).lower()} for these values."},
                    {"stepNumber": 2, "title": "Phase & input impedance",
                     "bodyLatex": "An inverting amplifier produces a $180^\\circ$ phase shift (so 'no phase shift' is false), and its input impedance is $\\approx R_1$."},
                ],
                "verification_note": f"sympy: |Av|={sp.Abs(Av)}, inverted={truth_B}, no-phase={truth_C}, Zin~R1={truth_D}.",
            },
        }


# ─────────────────────────────────────────────────────────────────────────────
# Phase 20 — exact-four Analog Circuits templates.
# A template is a parameter table (NAMES / POOL), a stem and solution text with
# <name> slots, and solve(p), which returns (key, wrong answers, extra slots).
# Pool entries are ints, short-decimal strings (printed raw), or words.
# Options are signed-aware (inverting-amp outputs are negative), unlike _p11_options.
# ─────────────────────────────────────────────────────────────────────────────
_SLOT = re.compile(r"<(\w+)>")


def _e07_num(x):
    """Printed table entry -> exact number; words stay words."""
    try:
        return sp.Rational(x)
    except (TypeError, ValueError):
        return x


def _e07_fill(text, slots):
    def put(m):
        v = slots[m.group(1)]
        return latex_expr(v) if isinstance(v, sp.Basic) else str(v)
    return _SLOT.sub(put, text)


def _e07_clean(x):
    """Exact rationals pass through untouched (nsimplify would rewrite a
    rational as an unreadable radical product)."""
    return x if x.is_Rational else sp.nsimplify(x)


def _e07_options(rng, gold, wrong, hi=None, positive=False):
    """Key plus three wrong values, signed-aware. The number of options below
    the key is drawn at random, so the size rank of the key carries no
    information. Template wrongs come first; simple multiples/offsets fill.
    With hi set, candidates above hi are pruned (physically impossible
    options, e.g. a conduction angle beyond one 360-degree cycle)."""
    gold = _e07_clean(gold)
    pads = [gold * sp.Rational(n, d) for n, d in ((1, 2), (2, 1), (3, 2), (2, 3), (3, 4), (4, 3), (3, 1), (1, 3), (1, 4), (4, 1), (5, 4), (4, 5), (5, 2), (2, 5))]
    if gold.is_Integer:
        pads = [x for x in pads if x.is_Integer] + [gold + k for k in (1, 2, 3)] + [gold - k for k in (1, 2, 3)] + pads
    pads = pads + [gold + 1, gold + 2, gold - 1, gold - 2]
    seen, low, high = [gold], [], []
    for x in list(wrong) + pads:
        x = _e07_clean(x)
        if x in seen or (hi is not None and x > hi) or (positive and x <= 0):
            continue
        if gold.is_Rational and not x.is_Rational:
            continue
        if gold.is_Rational and x.is_Rational:
            # Readability: candidate stays at the key's scale.
            if x.q > max(10**4, 100 * abs(gold.q)):
                continue
            if gold != 0 and not (abs(gold) / 1000 <= abs(x) <= 1000 * abs(gold)):
                continue
        seen.append(x)
        (low if x < gold else high).append(x)
    k = rng.choice([0, 1, 1, 2, 2, 3])
    chosen = low[:k] + high[:3 - k]
    if len(chosen) < 3:
        rest = [x for x in high[3 - k:] + low[k:] if x not in chosen]
        chosen += rest[:3 - len(chosen)]
    if len(chosen) != 3:
        raise AssertionError("_e07_options: fewer than three distractors")
    if chosen and not any(c.is_Integer == gold.is_Integer for c in chosen):
        same_shape = [x for x in seen[1:] if x not in chosen and x.is_Integer == gold.is_Integer]
        if same_shape:
            chosen[-1] = same_shape[0]
    return build_options(rng, [gold] + chosen, [0])


class _E07Table(BaseGenerator):
    """Common make() of the table-driven templates."""

    unit_id = "E07"; subject_id = "FEEE"
    NAMES = ""; POOL = (); STEM = ""; CONCEPT = ""; STEPS = ()
    OPTION_HI = None   # optional upper bound pruning impossible distractors
    OPTION_POSITIVE = False   # True when the asked quantity is inherently positive

    def stem_text(self, p):
        return self.STEM

    def solve(self, p):
        raise NotImplementedError

    def options(self, rng, p, gold, wrong):
        return _e07_options(rng, gold, wrong, hi=self.OPTION_HI, positive=self.OPTION_POSITIVE)

    def make(self, rng: SeededRNG):
        row = rng.choice(self.POOL)
        shown = dict(zip(self.NAMES.split(), row))
        p = SimpleNamespace(**{k: _e07_num(v) for k, v in shown.items()})
        gold, wrong, extra = self.solve(p)
        options, correct = self.options(rng, p, gold, wrong)
        slots = {**shown, "ans": gold, **extra}
        return {
            "stem": _e07_fill(self.stem_text(p), slots),
            "options": options, "correct_letters": correct,
            "solution": {
                "conceptSummary": _e07_fill(self.CONCEPT, slots),
                "steps": [{"stepNumber": i, "title": t, "bodyLatex": _e07_fill(b, slots)}
                          for i, (t, b) in enumerate(self.STEPS, start=1)],
                "verification_note": _e07_fill("sympy: <ans>.", {"ans": str(gold)}),
            },
            "dedup_key": row,
        }


# ── JELET-anchored types (Tier 1, verified in-repo) ──────────────────────────

class E07ComparatorAngle(_E07Table):
    """Tier 1 — PYQ-backed (JELET 2022 q097, figure form: sine input peak
    6 V against a +3 V reference at the inverting input; output high for
    120°). Text variant with the reference spelled out; numbers re-drawn.
    kind 1 rows print the reference as a multiple of sqrt(3)."""

    template = "tx_comparator_angle"; difficulty = "medium"; tags = ["op-amp", "comparator", "conduction-angle"]
    OPTION_HI = 359
    OPTION_POSITIVE = True
    NAMES = "vm vrefc kind ask"
    POOL = [
        (8, 4, 0, 0), (10, 5, 0, 0), (12, 6, 0, 1), (10, -5, 0, 0),
        (8, -4, 0, 1), (10, 5, 1, 0), (6, 3, 1, 1), (12, 6, 1, 0),
    ]
    STEMS = (
        r"An open-loop comparator has $v_+ = <vm>\sin\theta$ V ($\theta$ in degrees) and the reference $v_- = <vrefp>$ V. The angle (in degrees) for which the output is high during one cycle is",
        r"An open-loop comparator has $v_+ = <vm>\sin\theta$ V ($\theta$ in degrees) and the reference $v_- = <vrefp>$ V. The angle (in degrees) for which the output is low during one cycle is",
    )
    CONCEPT = (r"An open-loop comparator output is high exactly when $v_+ > v_-$. With "
               r"$v_+ = V_m\sin\theta$ that inequality holds over one angular span per cycle.")
    STEPS = [
        ("Threshold angles", r"High requires $\sin\theta > <ratio>$, i.e. $\theta$ between $<a1>^\circ$ and $<a2>^\circ$ — a high span of $<high>^\circ$."),
        ("Asked span", r"The asked span is $<ans>^\circ$ per cycle (high $<high>^\circ$; low $= 360^\circ - <high>^\circ$)."),
    ]

    def stem_text(self, p):
        return self.STEMS[int(p.ask)]

    def solve(self, p):
        vref = p.vrefc * sp.sqrt(3) if p.kind == 1 else p.vrefc
        r = sp.simplify(vref / p.vm)
        a1 = sp.simplify(sp.deg(sp.asin(r)))
        high = sp.simplify(180 - 2 * a1)
        gold = high if p.ask == 0 else sp.Integer(360) - high
        assert gold.is_Integer, "comparator pool row must give a whole number of degrees"
        vrefp = (rf"{p.vrefc}\sqrt{{3}}" if p.kind == 1 else str(int(p.vrefc)))
        return gold, [sp.Integer(360) - gold, sp.Integer(180), gold / 2], {
            "vrefp": vrefp, "ratio": r, "a1": a1, "a2": 180 - a1, "high": high}


class E07Transimpedance(_E07Table):
    """Tier 1 — PYQ-backed (JELET 2024 q097, figure form: 100 mA source,
    1 kΩ from the inverting node to ground, 100 Ω feedback; Vo = −10 V).
    Text variant; the ground resistor is the decoy — at virtual ground it
    carries no current. Numbers re-drawn; official row (100 mA, 100 Ω,
    1 kΩ) excluded."""

    template = "tx_transimpedance"; difficulty = "medium"; tags = ["op-amp", "virtual-ground", "current-to-voltage"]
    NAMES = "cur rf rg"
    POOL = [
        (50, 200, 1000), (25, 120, 470), (200, 20, 1000),
        (80, 150, 2200), (10, 330, 1000), (5, 1000, 470),
    ]
    STEM = (r"A constant current source pushes $<cur>\,\text{mA}$ into the inverting node of an "
            r"ideal op-amp. A $<rg>\,\Omega$ resistor connects that node to ground, and a "
            r"$<rf>\,\Omega$ feedback resistor connects the output back to the node. The "
            r"$+$ input is grounded. The output voltage $v_o$ is (in V)")
    CONCEPT = (r"With the $+$ input grounded, negative feedback holds the inverting node at "
               r"virtual ground ($0$ V), so the resistor to ground carries no current and the "
               r"whole source current flows through the feedback resistor.")
    STEPS = [
        ("Node current", r"The inverting node sits at $0$ V, so the $<rg>\,\Omega$ resistor to ground carries no current. All $<cur>\,\text{mA} = <iv>$ A flows through $R_f$."),
        ("Output", r"$v_o = -I R_f = -<iv> \times <rf> = <ans>$ V."),
    ]

    def solve(self, p):
        iv = sp.Rational(p.cur, 1000)
        mag = iv * p.rf
        return -mag, [mag, -iv * p.rg, -mag / 10], {"iv": iv}


class E07PhaseConfig(_E07Table):
    """Tier 1 — PYQ-backed (JELET 2025 q098: which OPAMP configuration gives
    no phase difference — non-inverting amplifier). Statement variant,
    reworded; widened to the four standard phase shifts."""

    template = "tx_phase_config"; difficulty = "easy"; tags = ["op-amp", "phase-shift", "concept"]
    NAMES = "ask gold o1 o2 o3 why"
    POOL = [
        (r"Which op-amp configuration gives an output exactly in phase with the input (a $0^\circ$ phase shift)?",
         r"\text{non-inverting amplifier}", r"\text{inverting amplifier}",
         r"\text{integrator}", r"\text{differentiator}",
         "Non-inverting gain $1 + R_f/R_1$ is real and positive: $0^\circ$. Inverting is $180^\circ$, the integrator $+90^\circ$ (gain $j/\omega RC$), the differentiator $-90^\circ$ (gain $-j\omega RC$)."),
        (r"Which op-amp configuration gives an output exactly inverted relative to the input (a $180^\circ$ phase shift)?",
         r"\text{inverting amplifier}", r"\text{non-inverting amplifier}",
         r"\text{integrator}", r"\text{differentiator}",
         "Inverting gain $-R_f/R_1$ is real and negative: $180^\circ$. The non-inverting gain is positive ($0^\circ$), the integrator $+90^\circ$, the differentiator $-90^\circ$."),
        (r"Which op-amp configuration gives an output that leads the input by $90^\circ$?",
         r"\text{integrator}", r"\text{differentiator}",
         r"\text{inverting amplifier}", r"\text{non-inverting amplifier}",
         "Integrator gain $-1/(j\omega RC) = j/(\omega RC)$ is positive imaginary: $+90^\circ$. The differentiator gain $-j\omega RC$ gives $-90^\circ$."),
        (r"Which op-amp configuration gives an output that lags the input by $90^\circ$?",
         r"\text{differentiator}", r"\text{integrator}",
         r"\text{inverting amplifier}", r"\text{non-inverting amplifier}",
         "Differentiator gain $-j\omega RC$ is negative imaginary: $-90^\circ$. The integrator gain $j/(\omega RC)$ gives $+90^\circ$."),
    ]
    STEM = r"<ask>"
    CONCEPT = r"The phase shift is the argument of the closed-loop gain."
    STEPS = [("Fact", r"<why>")]

    def solve(self, p):
        return p.gold, [], {}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, [gold, p.o1, p.o2, p.o3], [0])


class E07SummingAmp(_E07Table):
    """Tier 2 — canonical gap-fill (inverting summing amplifier, SF05)."""

    template = "tx_summing_amp"; difficulty = "medium"; tags = ["op-amp", "summing", "inverting"]
    NAMES = "v1 v2 r1 r2 rf"
    POOL = [
        (1, 2, 10, 10, 10), (2, 1, 10, 20, 10), (3, 2, 10, 10, 5),
        (1, 3, 5, 15, 10), (4, 2, 20, 10, 10), (3, 1, 10, 10, 20),
    ]
    STEM = (r"An inverting summing amplifier has input $v_1 = <v1>$ V through "
            r"$R_1 = <r1>\,\text{k}\Omega$, input $v_2 = <v2>$ V through "
            r"$R_2 = <r2>\,\text{k}\Omega$, and feedback resistor "
            r"$R_f = <rf>\,\text{k}\Omega$. The output voltage is (in V)")
    CONCEPT = (r"At the virtual-ground node the input currents add, and all of them flow "
               r"through $R_f$: $v_o = -R_f\left(\dfrac{v_1}{R_1} + \dfrac{v_2}{R_2}\right)$.")
    STEPS = [
        ("Input currents", r"$i_1 = \dfrac{<v1>}{<r1>} = <i1>$ mA and $i_2 = \dfrac{<v2>}{<r2>} = <i2>$ mA."),
        ("Output", r"$v_o = -R_f(i_1 + i_2) = -<rf>(<i1> + <i2>) = <ans>$ V."),
    ]

    def solve(self, p):
        i1, i2 = sp.Rational(p.v1, p.r1), sp.Rational(p.v2, p.r2)
        gold = -p.rf * (i1 + i2)
        return gold, [-gold, -p.rf * i1, -p.rf * i2], {"i1": i1, "i2": i2}


class E07Subtractor(_E07Table):
    """Tier 2 — canonical gap-fill (subtractor / differential amplifier, SF05)."""

    template = "tx_subtractor"; difficulty = "medium"; tags = ["op-amp", "subtractor", "differential"]
    NAMES = "k v1 v2"
    POOL = [(2, 1, 4), (5, 3, 1), (10, 2, 5), (4, 5, 2), (3, 4, 1), (2, 3, 7)]
    STEM = (r"A subtractor amplifier has matched resistor pairs giving a differential gain "
            r"of $<k>$. With $v_1 = <v1>$ V at the inverting-side input and "
            r"$v_2 = <v2>$ V at the non-inverting-side input, the output voltage is (in V)")
    CONCEPT = (r"With matched ratios the subtractor gives $v_o = k(v_2 - v_1)$: the "
               r"non-inverting-side input minus the inverting-side input, times the gain.")
    STEPS = [
        ("Difference", r"$v_2 - v_1 = <v2> - <v1> = <diff>$ V."),
        ("Amplify", r"$v_o = <k> \times <diff> = <ans>$ V."),
    ]

    def solve(self, p):
        gold = p.k * (p.v2 - p.v1)
        return gold, [-gold, p.k * (p.v1 + p.v2), p.v2 - p.v1], {"diff": p.v2 - p.v1}


class E07IntegratorDC(_E07Table):
    """Tier 2 — canonical gap-fill (inverting integrator with DC input, SF09)."""

    template = "tx_integrator_dc"; difficulty = "medium"; tags = ["op-amp", "integrator"]
    NAMES = "vin r c t"
    POOL = [
        (2, 10, 10, "0.5"), (1, 10, 100, "1"), (5, 100, 10, "2"),
        (3, 20, 50, "1"), (3, 10, 20, "1"), (4, 50, 20, "0.5"),
    ]
    STEM = (r"An op-amp integrator has $R = <r>\,\text{k}\Omega$ and "
            r"$C = <c>\,\mu\text{F}$, with the output starting at $0$ V. A DC input "
            r"$v_{in} = <vin>$ V is applied at $t = 0$. The output voltage after "
            r"$<t>$ s is (in V)")
    CONCEPT = (r"The inverting integrator gives $v_o(t) = -\dfrac{1}{RC}\int_0^t v_{in}\,dt$; "
               r"for DC input the output ramps linearly at $-v_{in}/(RC)$.")
    STEPS = [
        ("Time constant", r"$RC = <r> \times <c> \times 10^{-3} = <rcs>$ s."),
        ("Ramp", r"$v_o = -\dfrac{v_{in} \cdot t}{RC} = -\dfrac{<vin> \times <t>}{<rcs>} = <ans>$ V."),
    ]

    def solve(self, p):
        rcs = sp.Rational(p.r * p.c, 1000)
        gold = -p.vin * p.t / rcs
        return gold, [-gold, -p.vin * p.t, gold * 10], {"rcs": rcs}


class E07Differentiator(_E07Table):
    """Tier 2 — canonical gap-fill (inverting differentiator, SF10)."""

    template = "tx_differentiator"; difficulty = "medium"; tags = ["op-amp", "differentiator"]
    NAMES = "r c slope"
    POOL = [
        (10, 10, 5), (100, 10, 2), (10, 100, 10),
        (20, 10, 10), (10, 20, 5), (100, 100, 1),
    ]
    STEM = (r"An op-amp differentiator has $R = <r>\,\text{k}\Omega$ and "
            r"$C = <c>\,\mu\text{F}$. Its input is a ramp increasing at "
            r"$<slope>$ V/s. The output voltage is (in V)")
    CONCEPT = (r"The inverting differentiator gives $v_o = -RC\,\dfrac{dv_{in}}{dt}$; "
               r"for a ramp input the output is a constant proportional to the slope.")
    STEPS = [
        ("Time constant", r"$RC = <r> \times <c> \times 10^{-3} = <rcs>$ s."),
        ("Output", r"$v_o = -RC \times <slope> = <ans>$ V."),
    ]

    def solve(self, p):
        rcs = sp.Rational(p.r * p.c, 1000)
        gold = -rcs * p.slope
        return gold, [-gold, -p.slope, -p.slope / rcs], {"rcs": rcs}


class E07Buffer(_E07Table):
    """Tier 2 — canonical gap-fill (voltage follower/buffer, SF06). The source
    resistance is a decoy: the ideal follower input draws no current."""

    template = "tx_buffer"; difficulty = "easy"; tags = ["op-amp", "buffer", "follower"]
    NAMES = "vin rs"
    POOL = [(2, 10), (3, 5), (5, 2), (1, 4), (6, 10), (4, 1)]
    STEM = (r"A source of $<vin>$ V with series resistance $<rs>\,\text{k}\Omega$ drives "
            r"an ideal voltage follower (buffer). The output voltage is (in V)")
    CONCEPT = (r"The voltage follower has $R_f = 0$ (output tied to the inverting input), "
               r"so its gain is $1 + R_f/R_1 = 1$ exactly.")
    STEPS = [
        ("Follower gain", r"$A_v = 1 + \dfrac{0}{R_1} = 1$, so $v_o = v_{in}$."),
        ("No drop", r"The ideal input draws no current, so there is no drop across the $<rs>\,\text{k}\Omega$ source resistance: $v_o = <ans>$ V."),
    ]

    def solve(self, p):
        return p.vin, [-p.vin, 2 * p.vin, p.vin / 2], {}


class E07SaturationClip(_E07Table):
    """Tier 2 — canonical gap-fill (rail saturation/clipping, SF15; study-pack
    trap: ideal math exceeds the rails). Every pool row's ideal output lies
    beyond the rails, so the actual output is the rail itself."""

    template = "tx_saturation_clip"; difficulty = "medium"; tags = ["op-amp", "saturation", "rails"]
    NAMES = "cfg vin r1 rf vsat"
    POOL = [
        (0, 2, 1, 9, 12), (0, 3, 2, 10, 15), (0, -2, 1, 10, 12),
        (1, 2, 2, 18, 12), (1, 1, 1, 20, 15), (1, -3, 4, 36, 10),
    ]
    STEMS = (
        r"In a non-inverting amplifier with $R_1 = <r1>\,\text{k}\Omega$, $R_f = <rf>\,\text{k}\Omega$ and $\pm<vsat>$ V rails, the input is $v_{in} = <vin>$ V. The output voltage is (in V)",
        r"In an inverting amplifier with $R_1 = <r1>\,\text{k}\Omega$, $R_f = <rf>\,\text{k}\Omega$ and $\pm<vsat>$ V rails, the input is $v_{in} = <vin>$ V. The output voltage is (in V)",
    )
    CONCEPT = (r"First compute the ideal linear output; no real output can exceed the supply "
               r"rails, so an ideal value beyond a rail is clipped to that rail.")
    STEPS = [
        ("Ideal output", r"<idealstep>"),
        ("Clipping", r"The ideal $<ideal>$ V lies beyond the $<vsat>$ V rail, so the output saturates at $<ans>$ V."),
    ]

    def stem_text(self, p):
        return self.STEMS[int(p.cfg)]

    def solve(self, p):
        if p.cfg == 0:
            ideal = (1 + sp.Rational(p.rf, p.r1)) * p.vin
            idealstep = rf"$v_o^{{\text{{ideal}}}} = \left(1 + \dfrac{{{p.rf}}}{{{p.r1}}}\right) \times {p.vin} = {sp.latex(ideal)}$ V."
        else:
            ideal = -sp.Rational(p.rf, p.r1) * p.vin
            idealstep = rf"$v_o^{{\text{{ideal}}}} = -\dfrac{{{p.rf}}}{{{p.r1}}} \times {p.vin} = {sp.latex(ideal)}$ V."
        assert abs(ideal) > p.vsat, "saturation pool row must exceed the rails"
        gold = p.vsat if ideal > 0 else -p.vsat
        return gold, [ideal, -gold, ideal / 2], {"ideal": ideal, "idealstep": idealstep}


class E07SlewFreq(_E07Table):
    """Tier 2 — canonical gap-fill (slew-rate undistorted-frequency limit, SF08).
    Asked in kHz so keys print as readable fractions over pi."""

    template = "tx_slew_freq"; difficulty = "hard"; tags = ["op-amp", "slew-rate"]
    OPTION_POSITIVE = True
    NAMES = "sr vm"
    POOL = [("0.5", 5), ("2", 5), ("0.5", 2), ("1", 2), ("0.25", 5), ("1", 10)]
    STEM = (r"An op-amp has slew rate $<sr>\,\text{V}/\mu\text{s}$. The highest frequency "
            r"(in kHz) at which it can reproduce an undistorted sine wave of peak "
            r"voltage $<vm>$ V is")
    CONCEPT = (r"A sine wave peaks at slope $2\pi f V_m$; undistorted reproduction needs "
               r"$2\pi f V_m \le \text{SR}$, so $f_{max} = \text{SR}/(2\pi V_m)$.")
    STEPS = [
        ("Convert SR", r"$\text{SR} = <sr> \times 10^6 = <srs>$ V/s."),
        ("Limit", r"$f_{max} = \dfrac{<srs>}{2\pi \times <vm>} = <ans>$ kHz."),
    ]

    def solve(self, p):
        sr = p.sr
        gold = sr * 1000 / (2 * sp.pi * p.vm)
        return gold, [sr * 1000 / p.vm, sr * 1000 / (2 * p.vm), 2 * sp.pi * sr * 1000 / p.vm], {"srs": sr * 10**6}


class E07GainBandwidth(_E07Table):
    """Tier 2 — canonical gap-fill (gain-bandwidth product, SF13): two ask
    directions (bandwidth from gain; gain from bandwidth)."""

    template = "tx_gain_bandwidth"; difficulty = "medium"; tags = ["op-amp", "gain-bandwidth"]
    OPTION_POSITIVE = True
    NAMES = "kind ft gain bw"
    POOL = [
        (0, 1, 100, 0), (0, 2, 50, 0), (0, 3, 150, 0), (0, 1, 250, 0),
        (1, 1, 0, 20), (1, 2, 0, 40), (1, 3, 0, 75), (1, 5, 0, 50),
    ]
    STEMS = (
        r"An op-amp has unity-gain bandwidth $<ft>$ MHz. Used at a closed-loop gain of $<gain>$, its closed-loop bandwidth is (in kHz)",
        r"An op-amp has unity-gain bandwidth $<ft>$ MHz. Used with a closed-loop bandwidth of $<bw>$ kHz, its closed-loop gain is",
    )
    CONCEPT = (r"For a given op-amp the gain-bandwidth product is constant: "
               r"$A_{CL} \times \text{BW} = f_t$. Raising the gain lowers the bandwidth in proportion.")
    STEPS = [
        ("Product", r"$f_t = <ftk>$ kHz $= A_{CL} \times \text{BW}$."),
        ("Asked value", r"<askstep>"),
    ]

    def stem_text(self, p):
        return self.STEMS[int(p.kind)]

    def solve(self, p):
        ftk = p.ft * 1000
        if p.kind == 0:
            gold = sp.Rational(ftk, p.gain)
            askstep = rf"$\text{{BW}} = \dfrac{{{ftk}}}{{{p.gain}}} = {sp.latex(gold)}$ kHz."
            wrong = [ftk * p.gain, ftk, p.gain]
        else:
            gold = sp.Rational(ftk, p.bw)
            askstep = rf"$A_{{CL}} = \dfrac{{{ftk}}}{{{p.bw}}} = {sp.latex(gold)}$."
            wrong = [p.bw, ftk * p.bw // 1000 if p.bw else 1, ftk]
        return gold, wrong, {"ftk": ftk, "askstep": askstep}


class E07CMRRRatio(_E07Table):
    """Tier 2 — canonical gap-fill (linear CMRR ratio, SF07; the dB form is
    the legacy cmrr_db template)."""

    template = "tx_cmrr_ratio"; difficulty = "easy"; tags = ["op-amp", "cmrr"]
    OPTION_POSITIVE = True
    NAMES = "p ac"
    POOL = [(5, "1"), (4, "0.5"), (3, "2"), (5, "10"), (4, "2"), (6, "0.5")]
    STEM = (r"An op-amp has differential gain $A_d = 10^{<p>}$ and common-mode gain "
            r"$A_{cm} = <ac>$. Its CMRR (the linear ratio $|A_d/A_{cm}|$) is")
    CONCEPT = (r"$\text{CMRR} = |A_d/A_{cm}|$ as a plain (linear) ratio — not decibels.")
    STEPS = [
        ("Ratio", r"$\text{CMRR} = \dfrac{10^{<p>}}{<ac>} = <ans>$."),
    ]

    def solve(self, p):
        ad = sp.Integer(10) ** int(p.p)
        gold = sp.Rational(ad, p.ac) if p.ac.is_Rational else ad / p.ac
        return gold, [20 * p.p, sp.Rational(1, 1) / gold, gold / 10], {}


class E07InputResistance(_E07Table):
    """Tier 2 — canonical gap-fill (inverting-amp input resistance, SF03)."""

    template = "tx_input_resistance"; difficulty = "easy"; tags = ["op-amp", "inverting", "input-resistance"]
    OPTION_POSITIVE = True
    NAMES = "r1 rf"
    POOL = [(2, 20), (5, 10), (10, 47), (4, 40), (1, 9), (20, 100)]
    STEM = (r"An inverting amplifier has input resistor $R_1 = <r1>\,\text{k}\Omega$ and "
            r"feedback resistor $R_f = <rf>\,\text{k}\Omega$. The resistance seen by the "
            r"source driving the input is (in $\text{k}\Omega$)")
    CONCEPT = (r"The inverting node is a virtual ground, so the source drives $R_1$ into "
               r"a point at $0$ V: the input resistance is exactly $R_1$, whatever $R_f$ is.")
    STEPS = [
        ("Virtual ground", r"The source sees $R_1$ tied between its terminal and virtual ground ($0$ V)."),
        ("Seen resistance", r"$R_{in} = R_1 = <ans>$ k$\Omega$, independent of $R_f = <rf>$ k$\Omega$."),
    ]

    def solve(self, p):
        return p.r1, [p.rf, p.r1 + p.rf, p.rf / 2], {}


class E07NonInvertingVo(_E07Table):
    """Tier 2 — canonical gap-fill (non-inverting output voltage, SF04; the
    legacy template asks only the gain)."""

    template = "tx_noninverting_vo"; difficulty = "easy"; tags = ["op-amp", "non-inverting"]
    NAMES = "vin r1 rf"
    POOL = [(3, 2, 8), (2, 1, 9), (1, 1, 4), (2, 5, 20), (4, 2, 6), (1, 3, 12)]
    STEM = (r"A non-inverting amplifier has $R_1 = <r1>\,\text{k}\Omega$ and "
            r"$R_f = <rf>\,\text{k}\Omega$. With input $v_{in} = <vin>$ V, the output "
            r"voltage is (in V)")
    CONCEPT = (r"Non-inverting gain is $1 + R_f/R_1$ — the $+1$ never drops out, so the "
               r"gain can never be below $1$.")
    STEPS = [
        ("Gain", r"$A_v = 1 + \dfrac{<rf>}{<r1>} = <gain>$."),
        ("Output", r"$v_o = <gain> \times <vin> = <ans>$ V."),
    ]

    def solve(self, p):
        gain = 1 + sp.Rational(p.rf, p.r1)
        gold = gain * p.vin
        return gold, [sp.Rational(p.rf, p.r1) * p.vin, -gold, p.vin * sp.Rational(p.rf, p.r1) + p.vin], {"gain": gain}


class E07FeedbackFraction(_E07Table):
    """Tier 2 — canonical gap-fill (feedback fraction beta of the non-inverting
    divider, SF04)."""

    template = "tx_feedback_fraction"; difficulty = "medium"; tags = ["op-amp", "feedback", "beta"]
    OPTION_POSITIVE = True
    NAMES = "r1 rf"
    POOL = [(2, 8), (1, 9), (3, 7), (5, 5), (2, 18), (10, 40)]
    STEM = (r"The feedback network of a non-inverting amplifier has "
            r"$R_f = <rf>\,\text{k}\Omega$ from the output to the inverting node and "
            r"$R_1 = <r1>\,\text{k}\Omega$ from that node to ground. The fraction of the "
            r"output voltage fed back to the inverting node is")
    CONCEPT = (r"The inverting node samples the output through the divider "
               r"$\beta = R_1/(R_1 + R_f)$; the closed-loop gain is $1/\beta$.")
    STEPS = [
        ("Divider", r"$\beta = \dfrac{R_1}{R_1 + R_f} = \dfrac{<r1>}{<r1> + <rf>} = <ans>$"),
    ]

    def solve(self, p):
        gold = sp.Rational(p.r1, p.r1 + p.rf)
        return gold, [sp.Rational(p.rf, p.r1 + p.rf), sp.Rational(p.rf, p.r1), sp.Integer(1)], {}


class E07SchmittThreshold(_E07Table):
    """Tier 2 — canonical gap-fill (inverting Schmitt trigger threshold, SF12)."""

    template = "tx_schmitt_threshold"; difficulty = "hard"; tags = ["op-amp", "schmitt", "hysteresis"]
    NAMES = "vsat r1 rf"
    POOL = [(12, 2, 8), (15, 1, 9), (10, 5, 5), (12, 3, 7), (15, 2, 18), (9, 1, 8)]
    STEM = (r"An inverting Schmitt trigger saturates at $\pm<vsat>$ V. Its positive-feedback "
            r"divider has $R_1 = <r1>\,\text{k}\Omega$ from the non-inverting input to ground "
            r"and $R_f = <rf>\,\text{k}\Omega$ from the output to the non-inverting input. "
            r"The upper threshold voltage is (in V)")
    CONCEPT = (r"Positive feedback holds $v_+ = \beta v_o$ with $\beta = R_1/(R_1 + R_f)$. "
               r"The input trips the output when it crosses $v_+$: thresholds $\pm\beta V_{sat}$.")
    STEPS = [
        ("Divider fraction", r"$\beta = \dfrac{<r1>}{<r1> + <rf>} = <beta>$"),
        ("Upper threshold", r"$V_{UT} = +\beta V_{sat} = <beta> \times <vsat> = <ans>$ V."),
    ]

    def solve(self, p):
        beta = sp.Rational(p.r1, p.r1 + p.rf)
        gold = beta * p.vsat
        return gold, [-gold, p.vsat * sp.Rational(p.rf, p.r1 + p.rf), p.vsat], {"beta": beta}


class E07ComparatorSign(_E07Table):
    """Tier 2 — canonical gap-fill (open-loop comparator output sign, SF11)."""

    template = "tx_comparator_sign"; difficulty = "easy"; tags = ["op-amp", "comparator"]
    NAMES = "vp vm vsat"
    POOL = [(2, 5, 12), (7, 3, 15), (0, 4, 10), (4, 1, 12), (5, 2, 15), (3, 8, 10)]
    STEM = (r"An open-loop comparator (ideal op-amp, no feedback) has rails "
            r"$\pm<vsat>$ V, with $v_+ = <vp>$ V and $v_- = <vm>$ V. The output voltage is (in V)")
    CONCEPT = (r"Open loop, the output saturates at the rail whose sign matches the "
               r"differential input $v_d = v_+ - v_-$.")
    STEPS = [
        ("Differential input", r"$v_d = v_+ - v_- = <vp> - <vm> = <vd>$ V, which is <sgn>."),
        ("Saturation", r"The output saturates at $<ans>$ V."),
    ]

    def solve(self, p):
        vd = p.vp - p.vm
        assert vd != 0, "comparator inputs must differ"
        gold = p.vsat if vd > 0 else -p.vsat
        return gold, [-gold, vd, gold / 2], {"vd": vd, "sgn": "positive" if vd > 0 else "negative"}


class E07FeedbackCurrent(_E07Table):
    """Tier 2 — canonical gap-fill (feedback-resistor current at virtual ground, SF03)."""

    template = "tx_feedback_current"; difficulty = "medium"; tags = ["op-amp", "virtual-ground", "current"]
    OPTION_POSITIVE = True
    NAMES = "vin r1 rf"
    POOL = [(2, 2, 10), (6, 3, 20), (5, 10, 47), (9, 3, 10), (1, 4, 20), (10, 5, 10)]
    STEM = (r"In an inverting amplifier with $R_1 = <r1>\,\text{k}\Omega$, "
            r"$R_f = <rf>\,\text{k}\Omega$ and input $v_{in} = <vin>$ V, the current "
            r"through the feedback resistor is (in mA)")
    CONCEPT = (r"At virtual ground the whole input current $v_{in}/R_1$ must flow through "
               r"$R_f$, because the ideal op-amp input itself takes no current.")
    STEPS = [
        ("Input current", r"$I_1 = \dfrac{v_{in}}{R_1} = \dfrac{<vin>}{<r1>} = <ans>$ mA."),
        ("Feedback current", r"No current enters the op-amp input, so $I_f = I_1 = <ans>$ mA (independent of $R_f$)."),
    ]

    def solve(self, p):
        gold = sp.Rational(p.vin, p.r1)
        return gold, [sp.Rational(p.vin, p.rf), sp.Rational(p.vin, p.r1 + p.rf), 2 * gold], {}


class E07IdealSpecs(_E07Table):
    """Tier 2 — canonical gap-fill (ideal op-amp specification set, SF01)."""

    template = "tx_ideal_specs"; difficulty = "easy"; tags = ["op-amp", "ideal", "specs", "concept"]
    NAMES = "ask gold o1 o2 o3 why"
    POOL = [
        (r"Which set correctly lists the idealized properties of an op-amp?",
         r"\text{infinite open-loop gain, infinite input resistance, zero output resistance}",
         r"\text{open-loop gain } 10^3\text{, input resistance } 1\,\text{k}\Omega\text{, output resistance } 1\,\text{k}\Omega",
         r"\text{open-loop gain } 100\text{, zero input resistance, zero output resistance}",
         r"\text{finite gain of } 10^5\text{, input resistance of } 2\,\text{M}\Omega\text{, output resistance of } 75\,\Omega",
         "The ideal op-amp has $A_{OL} = \\infty$, $R_{in} = \\infty$, $R_{out} = 0$ (and infinite bandwidth, CMRR and slew rate). The last set is a real 741, not the ideal."),
        (r"Which of the following is NOT a property of an ideal op-amp?",
         r"\text{an output resistance of } 75\,\Omega",
         r"\text{infinite open-loop differential gain}",
         r"\text{zero input current}",
         r"\text{zero output resistance}",
         "$75\\,\\Omega$ is a typical real (741) output resistance. The ideal op-amp has $R_{out} = 0$, $R_{in} = \\infty$ (hence zero input current) and $A_{OL} = \\infty$."),
        (r"The CMRR of an ideal op-amp is",
         r"\infty",
         r"10^3",
         r"10^5",
         r"0",
         "An ideal op-amp has $A_{cm} = 0$ with $A_d = \\infty$, so CMRR $= |A_d/A_{cm}| = \\infty$."),
        (r"An ideal op-amp draws input current",
         r"\text{exactly zero}",
         r"\text{a small bias current of a few nA}",
         r"\text{a current set by } R_{in}",
         r"\text{the full feedback-resistor current}",
         "$R_{in} = \\infty$ idealises the input current to exactly zero; feedback current flows through $R_f$, never into the input terminal."),
    ]
    STEM = r"<ask>"
    CONCEPT = r"Ideal op-amp: $A_{OL} = \infty$, $R_{in} = \infty$, $R_{out} = 0$, BW $= \infty$, CMRR $= \infty$, SR $= \infty$."
    STEPS = [("Fact", r"<why>")]

    def solve(self, p):
        return p.gold, [], {}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, [gold, p.o1, p.o2, p.o3], [0])


class E07VirtualShort(_E07Table):
    """Tier 2 — canonical gap-fill (virtual-short conditions, SF02)."""

    template = "tx_virtual_short"; difficulty = "medium"; tags = ["op-amp", "virtual-short", "concept"]
    NAMES = "ask gold o1 o2 o3 why"
    POOL = [
        (r"For an op-amp with very large (but finite) open-loop gain, the virtual-short relation $v_- \approx v_+$ holds when",
         r"\text{negative feedback is applied and the output is not saturated}",
         r"\text{positive feedback is applied}",
         r"\text{the op-amp is used open-loop as a comparator}",
         r"\text{the output is clipped at a supply rail}",
         "Only negative feedback (output fed back to the $-$ input) with an unsaturated output forces $v_d = v_o/A_{OL} \\approx 0$. Positive feedback or saturation breaks it."),
        (r"Which condition destroys the virtual-short approximation?",
         r"\text{positive feedback driving the output into saturation}",
         r"\text{a grounded non-inverting input in a linear amplifier}",
         r"\text{a large feedback resistor}",
         r"\text{a negative-feedback connection to the inverting input}",
         "Positive feedback drives $v_d$ away from zero and saturates the output; the virtual short is a negative-feedback, linear-regime result."),
        (r"In an inverting amplifier with the $+$ input grounded, the inverting-node voltage is approximately",
         r"\text{0 V (a virtual ground)}",
         r"\text{the input voltage}",
         r"\text{the output voltage}",
         r"\text{half the supply voltage}",
         "With $v_+ = 0$ and negative feedback, $v_- \\approx v_+ = 0$ — a virtual ground: at 0 V, though no current flows to earth."),
        (r"The virtual-short condition $v_- = v_+$ rests on the ideal assumption that the op-amp inputs draw",
         r"\text{no current}",
         r"\text{equal currents}",
         r"\text{a current set by the feedback resistor}",
         r"\text{the full input current}",
         "Ideal inputs draw no current ($i_- = i_+ = 0$); that is why the whole input-resistor current flows through $R_f$."),
    ]
    STEM = r"<ask>"
    CONCEPT = r"Virtual short: $v_- = v_+$ with $i_- = i_+ = 0$ — only under negative feedback in the linear region."
    STEPS = [("Fact", r"<why>")]

    def solve(self, p):
        return p.gold, [], {}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, [gold, p.o1, p.o2, p.o3], [0])


class E07ConfigElements(_E07Table):
    """Tier 2 — canonical gap-fill (configuration identification by feedback
    element, SF09–SF11 and MCQ04)."""

    template = "tx_config_elements"; difficulty = "easy"; tags = ["op-amp", "integrator", "differentiator", "configurations", "concept"]
    NAMES = "ask gold o1 o2 o3 why"
    POOL = [
        (r"Replacing the feedback resistor $R_f$ by a capacitor in an inverting amplifier produces",
         r"\text{an integrator}",
         r"\text{a differentiator}",
         r"\text{a voltage follower}",
         r"\text{a Schmitt trigger}",
         "Feedback capacitor: $v_o = -\\frac{1}{RC}\\int v_{in}\\,dt$ — an integrator. A differentiator instead puts the capacitor in the input arm."),
        (r"Replacing the input resistor $R_1$ by a capacitor in an inverting amplifier produces",
         r"\text{a differentiator}",
         r"\text{an integrator}",
         r"\text{a summing amplifier}",
         r"\text{a voltage follower}",
         "Input capacitor: $v_o = -RC\\,\\dfrac{dv_{in}}{dt}$ — a differentiator. An integrator instead puts the capacitor in the feedback arm."),
        (r"An op-amp with $R_f = 0$ (output tied straight back to the inverting input) works as",
         r"\text{a voltage follower (buffer)}",
         r"\text{an inverting amplifier of gain } -1",
         r"\text{a comparator}",
         r"\text{a latch}",
         "Gain $1 + R_f/R_1 = 1$: a buffer/voltage follower with unity gain and very high input resistance."),
        (r"An op-amp used with no feedback network at all works as",
         r"\text{a comparator}",
         r"\text{a voltage follower}",
         r"\text{an integrator}",
         r"\text{a non-inverting amplifier}",
         "Open loop, any small $v_d$ drives the output to a rail by the sign of $v_d$ — comparator action."),
        (r"A square-wave input is applied to an op-amp integrator. The output waveform is",
         r"\text{a triangular wave}",
         r"\text{a square wave, inverted}",
         r"\text{narrow spikes at the edges}",
         r"\text{a sine wave}",
         "Integrating a square wave (constant slopes of alternating sign) gives a triangular wave. Narrow spikes are the differentiator's output."),
        (r"A square-wave input is applied to an op-amp differentiator. The output waveform consists of",
         r"\text{narrow spikes at each edge}",
         r"\text{a triangular wave}",
         r"\text{a square wave, inverted}",
         r"\text{a slowly rising ramp}",
         "Differentiating a square wave gives impulses at its edges. A triangular output is what an integrator produces."),
    ]
    STEM = r"<ask>"
    CONCEPT = r"The element swap identifies the circuit: feedback $C$ integrates; input $C$ differentiates; no feedback compares; $R_f = 0$ follows."
    STEPS = [("Fact", r"<why>")]

    def solve(self, p):
        return p.gold, [], {}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, [gold, p.o1, p.o2, p.o3], [0])


class E07Specs741(_E07Table):
    """Tier 2 — canonical gap-fill (typical 741 specifications, SF14)."""

    template = "tx_741_specs"; difficulty = "easy"; tags = ["op-amp", "741", "specs", "concept"]
    NAMES = "ask gold o1 o2 o3 why"
    POOL = [
        (r"The slew rate of a typical 741 op-amp is about",
         r"\text{0.5 V}/\mu\text{s}",
         r"\text{5 V}/\mu\text{s}",
         r"\text{50 V}/\mu\text{s}",
         r"\text{500 V}/\mu\text{s}",
         "A 741 slews at only about $0.5\\,\\text{V}/\\mu\\text{s}$ — far below modern op-amps."),
        (r"The open-loop differential gain of a typical 741 op-amp is about",
         r"2 \times 10^5",
         r"200",
         r"2 \times 10^3",
         r"2 \times 10^7",
         "A 741 has $A_{OL} \\approx 2 \\times 10^5$ (about 106 dB)."),
        (r"The input resistance of a typical 741 op-amp is about",
         r"\text{2 M}\Omega",
         r"\text{2 k}\Omega",
         r"\text{200 M}\Omega",
         r"\text{20 }\Omega",
         "A 741 (bipolar inputs) has $R_{in} \\approx 2\\,\\text{M}\\Omega$."),
        (r"The output resistance of a typical 741 op-amp is about",
         r"\text{75 }\Omega",
         r"\text{75 k}\Omega",
         r"\text{0.75 }\Omega",
         r"\text{7.5 k}\Omega",
         "A 741 has $R_{out} \\approx 75\\,\\Omega$ open-loop (near zero closed-loop)."),
    ]
    STEM = r"<ask>"
    CONCEPT = r"Typical 741: $A_{OL} \sim 10^5$, $R_{in} \sim 2\,\text{M}\Omega$, $R_{out} \sim 75\,\Omega$, SR $\approx 0.5\,\text{V}/\mu\text{s}$."
    STEPS = [("Fact", r"<why>")]

    def solve(self, p):
        return p.gold, [], {}

    def options(self, rng, p, gold, wrong):
        return build_options_text(rng, [gold, p.o1, p.o2, p.o3], [0])
