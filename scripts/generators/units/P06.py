"""P06 · Elasticity — SymPy-verified procedural generators.

Hooke's law (F=YAL/L0), Young's modulus (Y=FL0/(AΔL)), stress (σ=F/A),
and strain (ε=ΔL/L0).
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, build_options_text, latex_expr


class P06HookeForce(BaseGenerator):
    unit_id = "P06"; subject_id = "PHYS"; template = "elas_hooke_force"
    difficulty = "medium"; tags = ["elasticity", "hooke"]

    def make(self, rng: SeededRNG):
        Y = sp.Integer(rng.choice([2, 4, 5]))
        A = sp.Integer(rng.choice([2, 3]))
        L0 = sp.Integer(rng.choice([2, 3, 4]))
        delta = sp.Integer(rng.choice([1, 2]))
        F = sp.simplify(Y * A * delta / L0)
        values = [F, Y * A / L0, F / 2, F + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [F, F + 1, F - 1, F + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A wire has Young's modulus $Y={Y}$, cross-section $A={A}$, length $L_0={L0}$ "
                f"and is stretched by $\\Delta L={delta}$. The restoring force $F$ is (take all lengths in metres and forces in newtons)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$F=\\dfrac{YA\\Delta L}{L_0}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply F = YAΔL/L0",
                     "bodyLatex": f"$F = \\frac{{{Y}\\cdot{A}\\cdot{delta}}}{{{L0}}} = {latex_expr(F)}$."},
                ],
                "verification_note": f"sympy: F = Y*A*dL/L0 = {F}.",
            },
        }


class P06YoungModulus(BaseGenerator):
    unit_id = "P06"; subject_id = "PHYS"; template = "elas_young"
    difficulty = "medium"; tags = ["elasticity", "young"]

    def make(self, rng: SeededRNG):
        F = sp.Integer(rng.choice([10, 20, 30, 40]))
        L0 = sp.Integer(rng.choice([2, 4]))
        A = sp.Integer(rng.choice([2, 4]))
        delta = sp.Integer(rng.choice([1, 2]))
        Y = sp.simplify(F * L0 / (A * delta))
        values = [Y, F * L0 / (A * delta * 2), Y / 2, Y + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [Y, Y + 1, Y - 1, Y + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A wire of length $L_0={L0}$ and area $A={A}$ is stretched by $\\Delta L={delta}$ "
                f"under a load $F={F}$. Young's modulus $Y$ is (take all lengths in metres and forces in newtons)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$Y=\\dfrac{FL_0}{A\\Delta L}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply Y = FL0/(AΔL)",
                     "bodyLatex": f"$Y = \\frac{{{F}\\cdot{L0}}}{{{A}\\cdot{delta}}} = {latex_expr(Y)}$."},
                ],
                "verification_note": f"sympy: Y = F*L0/(A*dL) = {Y}.",
            },
        }


class P06Stress(BaseGenerator):
    unit_id = "P06"; subject_id = "PHYS"; template = "elas_stress"
    difficulty = "easy"; tags = ["elasticity", "stress"]

    def make(self, rng: SeededRNG):
        F = sp.Integer(rng.choice([10, 20, 30, 40, 50]))
        A = sp.Integer(rng.choice([2, 4, 5]))
        sig = sp.simplify(F / A)
        values = [sig, F * A, F - A, sig + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [sig, sig + 1, sig - 1, sig + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"A force $F={F}\\,\\text{{N}}$ acts on a cross-section $A={A}\\,\\text{{m}}^2$. The stress $\\sigma$ is (take all lengths in metres and forces in newtons)",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\sigma=\\dfrac{F}{A}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply σ = F/A",
                     "bodyLatex": f"$\\sigma = \\frac{{{F}}}{{{A}}} = {latex_expr(sig)}\\,\\text{{N/m}}^2$."},
                ],
                "verification_note": f"sympy: stress = F/A = {sig}.",
            },
        }


class P06Strain(BaseGenerator):
    unit_id = "P06"; subject_id = "PHYS"; template = "elas_strain"
    difficulty = "easy"; tags = ["elasticity", "strain"]

    def make(self, rng: SeededRNG):
        L0 = sp.Integer(rng.choice([10, 20, 30, 40]))
        delta = sp.Integer(rng.choice([2, 5, 10]))
        eps = sp.simplify(delta / L0)
        values = [eps, L0 / delta, eps + sp.Rational(1, 100), eps + sp.Rational(1, 200)]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [eps, eps + sp.Rational(1, 100), eps + sp.Rational(1, 200), eps + sp.Rational(1, 50)]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A wire of original length $L_0={L0}$ is stretched to a change $\\Delta L={delta}$. "
                f"The longitudinal strain $\\varepsilon$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\varepsilon=\\dfrac{\\Delta L}{L_0}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply ε = ΔL/L0",
                     "bodyLatex": f"$\\varepsilon = \\frac{{{delta}}}{{{L0}}} = {latex_expr(eps)}$."},
                ],
                "verification_note": f"sympy: strain = dL/L0 = {eps}.",
            },
        }

def _p06_distinct(values):
    """Return the first four pairwise-distinct exact values from `values`
    (gold first), padding with simple perturbations of the gold if a
    wrong-formula candidate collides with another candidate."""
    out, seen = [], set()
    for v in values:
        s = sp.simplify(v)
        if str(s) not in seen:
            seen.add(str(s))
            out.append(s)
    gold = out[0]
    pads = [gold * 2, gold + 1, gold - 1, gold * 3, gold + 2, gold - 2, gold + 3]
    i = 0
    while len(out) < 4 and i < len(pads):
        s = sp.simplify(pads[i])
        i += 1
        if str(s) not in seen:
            seen.add(str(s))
            out.append(s)
    return out[:4]


class P06PoissonVolumeStrain(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2022 q050: volume change 0.4% with length
    change 1% under longitudinal stress; Poisson ratio 0.3)."""

    unit_id = "P06"; subject_id = "PHYS"; template = "poisson_volume_strain"
    difficulty = "medium"; tags = ["elasticity", "poisson"]

    def make(self, rng: SeededRNG):
        pL_s, pV_s = rng.choice([
            ("1", "0.4"), ("2", "0.8"), ("1", "0.2"), ("2", "1.2"), ("0.5", "0.3"),
            ("1", "0.6"), ("2", "0.4"), ("0.5", "0.1"), ("4", "1.6"), ("2.5", "0.5"),
        ])
        pL = sp.Rational(pL_s); pV = sp.Rational(pV_s)
        ans = sp.simplify((1 - pV / pL) / 2)
        values = _p06_distinct([ans, 1 - ans, (pV / pL) / 2, ans / 2])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"When a stress is applied along the length of a rod, its length increases "
                f"by ${pL_s}\\%$ while its volume decreases by ${pV_s}\\%$. "
                f"The Poisson ratio of the material of the rod is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "For a longitudinal strain, $\\dfrac{\\Delta V}{V}=(1-2\\nu)\\dfrac{\\Delta L}{L}$, "
                    "so $\\nu=\\dfrac{1}{2}\\left(1-\\dfrac{\\Delta V/V}{\\Delta L/L}\\right)$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Volume-strain relation",
                     "bodyLatex": (
                         f"$\\dfrac{{\\Delta V}}{{V}}=(1-2\\nu)\\dfrac{{\\Delta L}}{{L}}$, "
                         f"with $\\dfrac{{\\Delta L}}{{L}}={latex_expr(pL/100)}$ and "
                         f"$\\dfrac{{\\Delta V}}{{V}}={latex_expr(pV/100)}$."
                     )},
                    {"stepNumber": 2, "title": "Solve for Poisson ratio",
                     "bodyLatex": (
                         f"$\\nu=\\dfrac{{1}}{{2}}\\left(1-\\dfrac{{{pV_s}}}{{{pL_s}}}\\right) "
                         f"= {latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: nu = (1 - ({pV_s})/({pL_s}))/2 = {ans}.",
            },
        }


class P06PoissonDiameterStrain(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2021 Q91: rod 500 mm x 50 mm, extension
    0.5 mm, diameter decrease 0.015 mm; Poisson ratio 0.3)."""

    unit_id = "P06"; subject_id = "PHYS"; template = "poisson_diameter_strain"
    difficulty = "medium"; tags = ["elasticity", "poisson"]

    def make(self, rng: SeededRNG):
        L_s, dL_s, d_s, dd_s = rng.choice([
            ("500", "0.5", "50", "0.015"), ("400", "0.8", "40", "0.02"),
            ("1000", "2", "100", "0.04"), ("600", "1.2", "60", "0.042"),
            ("800", "2.4", "80", "0.072"), ("300", "0.9", "30", "0.045"),
            ("500", "1", "50", "0.02"), ("1000", "5", "50", "0.075"),
        ])
        L = sp.Rational(L_s); dL = sp.Rational(dL_s)
        d = sp.Rational(d_s); dd = sp.Rational(dd_s)
        long_strain = dL / L; lat_strain = dd / d
        ans = sp.simplify(lat_strain / long_strain)
        values = _p06_distinct([ans, 1 - ans, long_strain / lat_strain, ans / 2])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A metallic rod has $L={L_s}$ mm and diameter $d={d_s}$ mm. Under a tensile "
                f"force it increases in length by $\\Delta L={dL_s}$ mm and decreases in "
                f"diameter by $\\Delta d={dd_s}$ mm. Poisson's ratio of the material is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Poisson's ratio is the ratio of lateral to longitudinal strain, "
                    "$\\nu=\\dfrac{\\Delta d/d}{\\Delta L/L}$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Compute the two strains",
                     "bodyLatex": (
                         f"$\\dfrac{{\\Delta L}}{{L}}=\\dfrac{{{dL_s}}}{{{L_s}}}={latex_expr(long_strain)}$, "
                         f"$\\dfrac{{\\Delta d}}{{d}}=\\dfrac{{{dd_s}}}{{{d_s}}}={latex_expr(lat_strain)}$."
                     )},
                    {"stepNumber": 2, "title": "Ratio of strains",
                     "bodyLatex": f"$\\nu = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: nu = ({dd_s}/{d_s})/({dL_s}/{L_s}) = {ans}.",
            },
        }


class P06ElasticModuliRelation(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2021 Q90: Young's modulus 2.5 times the
    shear modulus; Poisson ratio 0.1)."""

    unit_id = "P06"; subject_id = "PHYS"; template = "elastic_moduli_relation"
    difficulty = "medium"; tags = ["elasticity", "moduli-relation"]

    def make(self, rng: SeededRNG):
        n_s = rng.choice(["2.5", "3", "4", "5", "6", "8", "10", "12", "3.5", "4.5"])
        n = sp.Rational(n_s)
        ans = sp.simplify((n - 2) / (2 * n))
        values = _p06_distinct([ans, (n - 2) / n, ans / 2, 1 / (2 * n)])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The Young's modulus of an isotropic material is ${n_s}$ times its shear "
                f"modulus. Poisson's ratio of the material is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "For an isotropic solid $Y=2G(1+\\nu)$, so with $Y/G=n$ one gets "
                    "$\\nu=\\dfrac{n-2}{2n}$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Relate the moduli",
                     "bodyLatex": (
                         f"$Y=2G(1+\\nu)$ gives $1+\\nu=\\dfrac{{Y}}{{2G}}=\\dfrac{{{n_s}}}{{2}}$."
                     )},
                    {"stepNumber": 2, "title": "Solve for Poisson ratio",
                     "bodyLatex": f"$\\nu = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: nu = (({n_s}) - 2)/(2*({n_s})) = {ans}.",
            },
        }


class P06ElasticStressFromStrain(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE 2022: Y = 2 x 10^11 Pa with strain 0.001;
    stress 2 x 10^8 Pa)."""

    unit_id = "P06"; subject_id = "PHYS"; template = "elastic_stress_from_strain"
    difficulty = "easy"; tags = ["elasticity", "stress", "young"]

    def make(self, rng: SeededRNG):
        Ym_s, Ye, eps_s = rng.choice([
            ("2", 11, "0.001"), ("2", 11, "0.002"), ("1", 11, "0.001"),
            ("3", 11, "0.001"), ("1.5", 11, "0.002"), ("2", 11, "0.0005"),
            ("2", 10, "0.01"), ("5", 10, "0.004"), ("1", 12, "0.0001"), ("4", 11, "0.001"),
        ])
        Ym = sp.Rational(Ym_s); eps = sp.Rational(eps_s)
        Y = Ym * 10**Ye
        ans = sp.simplify(Y * eps / 10**8)
        values = _p06_distinct([ans, ans * 10, ans / 10, ans + 1])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A wire has Young's modulus $Y={Ym_s}\\times10^{{{Ye}}}$ Pa and undergoes "
                f"a strain of ${eps_s}$. The tensile stress in the wire is (in units of "
                f"$10^8$ Pa)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Within the elastic limit, stress is Young's modulus times strain, $\\sigma=Y\\varepsilon$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply stress = Y x strain",
                     "bodyLatex": (
                         f"$\\sigma = {Ym_s}\\times10^{{{Ye}}}\\times{eps_s} "
                         f"= {latex_expr(Y * eps)}$ Pa."
                     )},
                    {"stepNumber": 2, "title": "Express in units of 10^8 Pa",
                     "bodyLatex": f"$\\sigma = {latex_expr(ans)}\\times10^8$ Pa."},
                ],
                "verification_note": f"sympy: stress/(10^8) = ({Ym_s}*10^{Ye})*({eps_s})/10^8 = {ans}.",
            },
        }


class P06WireBreakingMinLength(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2026 Q48: a wire breaks at stress S; the
    minimum self-breaking length is S/(rho g))."""

    unit_id = "P06"; subject_id = "PHYS"; template = "wire_breaking_min_length"
    difficulty = "medium"; tags = ["elasticity", "breaking-stress"]

    def make(self, rng: SeededRNG):
        Sm_s, Se, rho = rng.choice([
            ("8", 8, 8000), ("4", 8, 8000), ("6", 8, 8000), ("9", 8, 8000),
            ("8", 8, 4000), ("5", 8, 5000), ("1.6", 9, 8000), ("3", 8, 6000),
            ("7.2", 8, 8000), ("4.5", 8, 4500),
        ])
        Sm = sp.Rational(Sm_s)
        S = Sm * 10**Se
        g = sp.Integer(10)
        ans = sp.simplify(S / (rho * g))
        values = _p06_distinct([ans, ans / 2, 2 * ans, sp.Rational(rho * g) / S * 10**8])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A wire breaks when subjected to a tensile stress of "
                f"$S={Sm_s}\\times10^{{{Se}}}$ Pa. If $\\rho={rho}$ kg/m$^3$ is the density "
                f"of the material of the wire and $g=10$ m/s$^2$, the minimum length of the "
                f"wire so that it just breaks by its own weight is (in metres)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "A hanging wire of length $L$ has maximum stress $\\rho gL$ at the top; "
                    "breaking occurs when $\\rho gL=S$, i.e. $L=\\dfrac{S}{\\rho g}$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Stress due to own weight",
                     "bodyLatex": (
                         f"$\\sigma_{{max}}=\\rho gL$ with $\\rho={rho}$ and $g=10$ gives "
                         f"$\\sigma_{{max}}={rho * 10}L$."
                     )},
                    {"stepNumber": 2, "title": "Set stress equal to breaking stress",
                     "bodyLatex": (
                         f"$L=\\dfrac{{{Sm_s}\\times10^{{{Se}}}}}{{{rho * 10}}} = {latex_expr(ans)}$ m."
                     )},
                ],
                "verification_note": f"sympy: L = ({Sm_s}*10^{Se})/({rho}*10) = {ans}.",
            },
        }


class P06ThermalTensionRatio(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P06-JEE-001: brass wire cooled
    from 27 C to -43 C develops tension T; temperature for 1.4T is -71 C)."""

    unit_id = "P06"; subject_id = "PHYS"; template = "thermal_tension_ratio"
    difficulty = "medium"; tags = ["elasticity", "thermal-stress"]

    def make(self, rng: SeededRNG):
        t0, t1, r_s = rng.choice([
            (27, -43, "1.4"), (20, -30, "1.5"), (30, -20, "1.6"), (25, -15, "1.25"),
            (10, -40, "1.4"), (35, -25, "1.2"), (15, -35, "1.8"), (40, -10, "1.5"),
            (5, -45, "1.3"), (28, -32, "1.6"),
        ])
        r = sp.Rational(r_s)
        drop = sp.Integer(t0 - t1)
        ans = sp.Integer(t0) - r * drop
        values = _p06_distinct([
            ans,
            sp.Integer(t0) - drop / r,
            sp.Integer(t1) - r * drop,
            sp.Integer(t0) - drop,
        ])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A brass wire is held taut between two rigid supports at "
                f"$t_0={t0}^{{\\circ}}$C. It is cooled to $t_1={t1}^{{\\circ}}$C, developing "
                f"a tension $T$ in the wire. The temperature to which the wire must be "
                f"cooled to increase the tension to ${r_s}T$ is (in $^{{\\circ}}$C)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "For a wire clamped between rigid supports the thermal stress is "
                    "$\\sigma=Y\\alpha\\Delta t$, so the tension is proportional to the "
                    "temperature drop from the stress-free temperature."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Tension proportional to cooling",
                     "bodyLatex": (
                         f"Cooling from {t0} to {t1} is a drop of {t0 - t1}. "
                         f"For tension ${r_s}T$ the required drop is "
                         f"${r_s}\\times{t0 - t1} = {latex_expr(r * drop)}$."
                     )},
                    {"stepNumber": 2, "title": "Final temperature",
                     "bodyLatex": (
                         f"$t = {t0} - {latex_expr(r * drop)} = {latex_expr(ans)}^{{\\circ}}$C."
                     )},
                ],
                "verification_note": f"sympy: t = {t0} - ({r_s})*({t0 - t1}) = {ans}.",
            },
        }


class P06BulkPressureForPercent(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025, P06-JEE-016: 0.2% volume decrease
    of water needs 43 x 10^5 Pa with B = 2.15 x 10^9 Pa)."""

    unit_id = "P06"; subject_id = "PHYS"; template = "bulk_pressure_for_percent"
    difficulty = "easy"; tags = ["elasticity", "bulk-modulus"]

    def make(self, rng: SeededRNG):
        Bm_s, Be, pct_s = rng.choice([
            ("2.15", 9, "0.2"), ("2", 9, "0.5"), ("2.1", 9, "0.2"), ("1.8", 9, "0.25"),
            ("2.5", 9, "0.4"), ("1.6", 9, "0.3"), ("2.2", 9, "0.15"), ("2", 9, "0.35"),
            ("1.9", 9, "0.2"), ("2.4", 9, "0.25"),
        ])
        Bm = sp.Rational(Bm_s); pct = sp.Rational(pct_s)
        B = Bm * 10**Be
        ans = sp.simplify(B * pct / 100 / 10**5)
        values = _p06_distinct([ans, ans * 100, ans / 10, ans * 2])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The increase in pressure required to decrease the volume of a water "
                f"sample by ${pct_s}\\%$ is $P\\times10^5$ N/m$^2$. The bulk modulus of "
                f"water is $B={Bm_s}\\times10^{{{Be}}}$ N/m$^2$. The value of $P$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Bulk modulus relates pressure change to fractional volume change, "
                    "$\\Delta P=B\\dfrac{|\\Delta V|}{V}$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Apply the bulk-modulus relation",
                     "bodyLatex": (
                         f"$\\Delta P = {Bm_s}\\times10^{{{Be}}}\\times\\dfrac{{{pct_s}}}{{100}} "
                         f"= {latex_expr(B * pct / 100)}$ N/m$^2$."
                     )},
                    {"stepNumber": 2, "title": "Express in units of 10^5",
                     "bodyLatex": f"$P = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: P = ({Bm_s}*10^{Be})*({pct_s})/100/10^5 = {ans}.",
            },
        }


class P06BulkPercentDecrease(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P06-JEE-002: pressure rise
    6.3 x 10^7 N/m^2 with B = 2.1 x 10^9 N/m^2 gives a 3% volume decrease)."""

    unit_id = "P06"; subject_id = "PHYS"; template = "bulk_percent_decrease"
    difficulty = "easy"; tags = ["elasticity", "bulk-modulus"]

    def make(self, rng: SeededRNG):
        dPm_s, dPe, Bm_s, Be = rng.choice([
            ("6.3", 7, "2.1", 9), ("1", 8, "2", 9), ("3", 7, "1.5", 9), ("8", 7, "2", 9),
            ("4.5", 7, "1.5", 9), ("1.2", 8, "2", 9), ("7", 7, "2", 9), ("9", 7, "1.8", 9),
            ("5", 7, "2.5", 9), ("4", 7, "1.6", 9),
        ])
        dPm = sp.Rational(dPm_s); Bm = sp.Rational(Bm_s)
        dP = dPm * 10**dPe; B = Bm * 10**Be
        ans = sp.simplify(dP / B * 100)
        values = _p06_distinct([ans, ans * 10, ans / 10, ans + 2])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The increase in pressure required to decrease the volume of water is "
                f"$\\Delta P={dPm_s}\\times10^{{{dPe}}}$ N/m$^2$. The bulk modulus of water "
                f"is $B={Bm_s}\\times10^{{{Be}}}$ N/m$^2$. The percentage decrease in the "
                f"volume is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "The fractional volume decrease is $\\dfrac{|\\Delta V|}{V}=\\dfrac{\\Delta P}{B}$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Fractional decrease",
                     "bodyLatex": (
                         f"$\\dfrac{{\\Delta P}}{{B}} = "
                         f"\\dfrac{{{dPm_s}\\times10^{{{dPe}}}}}{{{Bm_s}\\times10^{{{Be}}}}} "
                         f"= {latex_expr(dP / B)}$."
                     )},
                    {"stepNumber": 2, "title": "As a percentage",
                     "bodyLatex": f"Percentage decrease $= {latex_expr(ans)}\\%$."},
                ],
                "verification_note": f"sympy: pct = ({dPm_s}*10^{dPe})/({Bm_s}*10^{Be})*100 = {ans}.",
            },
        }


class P06YoungIntrinsicDimensions(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P06-JEE-003: Young's modulus of
    steel is unchanged when the wire radius and length are doubled)."""

    unit_id = "P06"; subject_id = "PHYS"; template = "young_intrinsic_dimensions"
    difficulty = "easy"; tags = ["elasticity", "young", "conceptual"]

    def make(self, rng: SeededRNG):
        Ym_s, Ye, a, b = rng.choice([
            ("2", 11, 2, 2), ("1.5", 11, 3, 3), ("2.5", 11, 2, 4), ("3", 11, 4, 2),
            ("1", 11, 3, 2), ("2", 11, 2, 3), ("2.2", 11, 5, 5), ("1.8", 11, 4, 4),
            ("1.2", 11, 2, 5), ("2.8", 11, 5, 2),
        ])
        Ym = sp.Rational(Ym_s)
        ans = sp.simplify(Ym * 10**(Ye - 11))
        values = _p06_distinct([ans, ans * a, ans * b, ans * a * b])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The Young's modulus of a steel wire of radius $r$ and length $L$ is "
                f"$Y={Ym_s}\\times10^{{{Ye}}}$ Pa. If the radius is made ${a}$ times and "
                f"the length is made ${b}$ times, the new Young's modulus is (in units of "
                f"$10^{{11}}$ Pa)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Young's modulus is a property of the material (and temperature), "
                    "independent of the wire's dimensions."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Material property",
                     "bodyLatex": (
                         "Changing $r$ and $L$ changes the extension produced by a given "
                         "force, but $Y=\\dfrac{FL}{A\\Delta L}$ itself is unchanged."
                     )},
                    {"stepNumber": 2, "title": "New value",
                     "bodyLatex": f"$Y' = {latex_expr(ans)}\\times10^{{11}}$ Pa."},
                ],
                "verification_note": f"sympy: Y/(10^11) = ({Ym_s}*10^{Ye})/10^11 = {ans}.",
            },
        }

class P06SeriesEqualElongation(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P06-JEE-004: wires A and B joined
    in series with Y_A/Y_B = 20/11 and equal elongations; L_A = 2.2 m gives
    L_B = 1.21 m)."""

    unit_id = "P06"; subject_id = "PHYS"; template = "series_equal_elongation"
    difficulty = "medium"; tags = ["elasticity", "young", "series-wires"]

    def make(self, rng: SeededRNG):
        a, b, LA_s = rng.choice([
            (20, 11, "2.2"), (5, 4, "2.5"), (3, 2, "3"), (8, 5, "4"), (7, 3, "2.1"),
            (9, 4, "3.6"), (11, 5, "2.75"), (13, 4, "3.25"), (6, 5, "3"), (4, 3, "2.8"),
        ])
        LA = sp.Rational(LA_s)
        ans = sp.simplify(LA * b / a)
        values = _p06_distinct([ans, LA * a / b, LA - ans, ans / 2])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Two wires $A$ and $B$ of equal cross-section but of different materials "
                f"are joined together. The ratio of the Young's modulus of wire $A$ to that "
                f"of wire $B$ is $Y_A/Y_B={a}/{b}$. When the joined wire is kept under a "
                f"certain tension, the elongations in the wires $A$ and $B$ are equal. If "
                f"the length of wire $A$ is $L_A={LA_s}$ m, then the length of wire $B$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Equal elongations under the same tension and area require "
                    "$\\dfrac{L_A}{Y_A}=\\dfrac{L_B}{Y_B}$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Equal-elongation condition",
                     "bodyLatex": (
                         f"$\\dfrac{{L_A}}{{Y_A}}=\\dfrac{{L_B}}{{Y_B}}$ gives "
                         f"$L_B = L_A\\dfrac{{Y_B}}{{Y_A}} = {LA_s}\\times\\dfrac{{{b}}}{{{a}}}$."
                     )},
                    {"stepNumber": 2, "title": "Length of B",
                     "bodyLatex": f"$L_B = {latex_expr(ans)}$ m."},
                ],
                "verification_note": f"sympy: LB = ({LA_s})*({b})/({a}) = {ans}.",
            },
        }


class P06ElasticEnergyStretched(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P06-JEE-005: copper wire, Y =
    1.1 x 10^11 Pa, stretched 3 mm over 3 m with volume 600 x 10^-6 m^3;
    stored energy 33 J)."""

    unit_id = "P06"; subject_id = "PHYS"; template = "elastic_energy_stretched"
    difficulty = "medium"; tags = ["elasticity", "elastic-energy"]

    def make(self, rng: SeededRNG):
        Ym_s, Ye, L, dLmm_s, V6 = rng.choice([
            ("1.1", 11, 3, "3", 600), ("2", 11, 2, "2", 500), ("1", 11, 4, "2", 800),
            ("2", 11, 1, "1", 400), ("0.8", 11, 2, "1", 1000), ("1.5", 11, 3, "3", 900),
            ("2.5", 11, 5, "2.5", 640), ("0.8", 11, 2, "2", 750), ("1.6", 11, 4, "2", 1000),
            ("0.9", 11, 3, "1.5", 800),
        ])
        Ym = sp.Rational(Ym_s); dLmm = sp.Rational(dLmm_s)
        Y = Ym * 10**Ye
        strain = dLmm / (1000 * L)
        V = sp.Rational(V6) * 10**-6
        ans = sp.simplify(sp.Rational(1, 2) * Y * strain**2 * V)
        wrong_nosquare = sp.simplify(sp.Rational(1, 2) * Y * strain * V)
        values = _p06_distinct([ans, 2 * ans, ans / 2, wrong_nosquare])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A wire of length ${L}$ m is stretched by ${dLmm_s}$ mm by applying an "
                f"external force. The volume of the wire is ${V6}\\times10^{{-6}}$ m$^3$. "
                f"If the Young's modulus of the material is "
                f"$Y={Ym_s}\\times10^{{{Ye}}}$ Pa, the elastic potential energy stored in "
                f"the stretched wire is ____ J"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "The stored elastic energy is $U=\\dfrac{1}{2}Y\\varepsilon^2V$, where "
                    "$\\varepsilon=\\dfrac{\\Delta L}{L}$ is the strain and $V$ the volume."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Strain and energy density",
                     "bodyLatex": (
                         f"$\\varepsilon=\\dfrac{{{dLmm_s}/1000}}{{{L}}}={latex_expr(strain)}$, "
                         f"so $u=\\dfrac{{1}}{{2}}Y\\varepsilon^2={latex_expr(sp.Rational(1,2)*Y*strain**2)}$ J/m$^3$."
                     )},
                    {"stepNumber": 2, "title": "Total stored energy",
                     "bodyLatex": (
                         f"$U=uV = {latex_expr(sp.Rational(1,2)*Y*strain**2)}\\times{V6}\\times10^{{-6}} "
                         f"= {latex_expr(ans)}$ J."
                     )},
                ],
                "verification_note": (
                    f"sympy: U = (1/2)*({Ym_s}*10^{Ye})*({dLmm_s}/(1000*{L}))^2*({V6}*10^-6) = {ans}."
                ),
            },
        }


class P06GasCompressionWork(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P06-JEE-006: gas isothermally
    compressed to one-third of 3 litre with B = 3 x 10^5 Pa; work 900 ln 3 J,
    keyed 989 J)."""

    unit_id = "P06"; subject_id = "PHYS"; template = "gas_compression_work"
    difficulty = "medium"; tags = ["elasticity", "bulk-modulus", "work"]

    def make(self, rng: SeededRNG):
        Bm, Be, V0L, k = rng.choice([
            (3, 5, 3, 3), (2, 5, 6, 3), (4, 5, 3, 4), (5, 5, 4, 2), (1, 5, 9, 3),
            (6, 5, 2, 4), (3, 5, 4, 2), (5, 5, 6, 3), (2, 5, 3, 2), (4, 5, 5, 4),
        ])
        BV = Bm * 10**Be * V0L * 10**-3
        BVs = str(int(BV))
        gold_latex = f"{BVs}\\cdot\\ln{{{k}}}"
        bodies = [
            gold_latex,
            BVs,
            f"{int(BV) // k}\\cdot\\ln{{{k}}}",
            str(int(BV) * (k - 1) // k),
        ]
        options, correct = build_options_text(rng, bodies, [0])
        return {
            "stem": (
                f"A certain gas is isothermally compressed to $V_0/{k}$ of its initial "
                f"volume $V_0={V0L}$ litre. If the bulk modulus of the gas is "
                f"$B={Bm}\\times10^{{{Be}}}$ N/m$^2$, the magnitude of the work done on "
                f"the gas is ____ J"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "With $B=-V\\dfrac{dP}{dV}$ constant, the pressure above its initial "
                    "value grows logarithmically, and the work done on the gas is "
                    "$W=BV_0\\ln\\dfrac{V_0}{V_f}$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Logarithmic pressure rise",
                     "bodyLatex": (
                         f"$dP=-B\\dfrac{{dV}}{{V}}$ integrates to a pressure excess "
                         f"$B\\ln\\dfrac{{V_0}}{{V}}$, so the work is "
                         f"$W=BV_0\\ln{k}$."
                     )},
                    {"stepNumber": 2, "title": "Evaluate the work",
                     "bodyLatex": (
                         f"$W = {Bm}\\times10^{{{Be}}}\\times{V0L}\\times10^{{-3}}\\ln{k} "
                         f"= {BVs}\\cdot\\ln{{{k}}}$ J."
                     )},
                ],
                "verification_note": f"sympy: W = {Bm}*10^{Be}*({V0L}*10^-3)*log({k}) = {BV}*log({k}).",
            },
        }


class P06SameExtensionYoungRatio(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P06-JEE-007: wires of lengths
    6.0 cm and 5.4 cm, areas 3.0 and 4.5 x 10^-5 m^2, stretched equally;
    Y_A/Y_B = 5/3)."""

    unit_id = "P06"; subject_id = "PHYS"; template = "same_extension_young_ratio"
    difficulty = "medium"; tags = ["elasticity", "young", "ratio"]

    def make(self, rng: SeededRNG):
        LA_s, AA_s, LB_s, AB_s = rng.choice([
            ("6", "3", "5.4", "4.5"), ("4", "2", "6", "3"), ("9", "3", "4", "8"),
            ("8", "4", "3", "6"), ("10", "5", "6", "4"), ("12", "3", "6", "4"),
            ("5", "1", "7.5", "4.5"), ("7", "7", "3", "7"),
        ])
        LA = sp.Rational(LA_s); AA = sp.Rational(AA_s)
        LB = sp.Rational(LB_s); AB = sp.Rational(AB_s)
        ans = sp.simplify(3 * (LA / AA) / (LB / AB))
        values = _p06_distinct([
            ans,
            sp.simplify(3 * (LB / AB) / (LA / AA)),
            sp.simplify(3 * LA / LB),
            sp.simplify(3 * AA / AB),
        ])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Two wires $A$ and $B$ made of different materials have "
                f"$L_A={LA_s}$ cm and $L_B={LB_s}$ cm, and cross-sectional areas "
                f"$A_A={AA_s}\\times10^{{-5}}$ m$^2$ and "
                f"$A_B={AB_s}\\times10^{{-5}}$ m$^2$. They are stretched by the same "
                f"extension under a given load. The ratio of the Young's moduli "
                f"$Y_A/Y_B$ is $x/3$. The value of $x$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Equal extensions under the same load require "
                    "$\\dfrac{L_A}{Y_AA_A}=\\dfrac{L_B}{Y_BA_B}$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Equal-extension condition",
                     "bodyLatex": (
                         f"$\\dfrac{{Y_A}}{{Y_B}}=\\dfrac{{L_A/A_A}}{{L_B/A_B}}"
                         f"=\\dfrac{{{LA_s}/{AA_s}}}{{{LB_s}/{AB_s}}}={latex_expr(ans/3)}$."
                     )},
                    {"stepNumber": 2, "title": "Compare with the stated ratio",
                     "bodyLatex": f"$\\dfrac{{Y_A}}{{Y_B}}={latex_expr(ans/3)}$, so $x={latex_expr(ans)}$."},
                ],
                "verification_note": (
                    f"sympy: x = 3*(({LA_s}/{AA_s})/({LB_s}/{AB_s})) = {ans}."
                ),
            },
        }


class P06StackedStringsRatio(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P06-JEE-008: block M on string B,
    block 2M below it; L_A/L_B = 2, Y_A/Y_B = 0.5; elongation ratio 6)."""

    unit_id = "P06"; subject_id = "PHYS"; template = "stacked_strings_ratio"
    difficulty = "medium"; tags = ["elasticity", "young", "ratio"]

    def make(self, rng: SeededRNG):
        lr_s, yr_s = rng.choice([
            ("2", "0.5"), ("3", "0.5"), ("2", "0.25"), ("1", "0.5"), ("1.5", "0.5"),
            ("4", "2"), ("2", "2"), ("3", "1.5"), ("5", "0.5"), ("1", "0.25"),
        ])
        lr = sp.Rational(lr_s); yr = sp.Rational(yr_s)
        ans = sp.simplify(3 * lr / (2 * yr))
        values = _p06_distinct([ans, lr / yr, sp.Rational(3, 2) * yr / lr * 2, ans + 1])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A metal string $A$ is suspended from a rigid support and its free end is "
                f"attached to a block of mass $M$. A second block of mass $2M$ is suspended "
                f"at the bottom of the first block using a string $B$. The cross-sectional "
                f"areas of strings $A$ and $B$ are the same. If $L_A/L_B={lr_s}$ and "
                f"$Y_A/Y_B={yr_s}$, the ratio of the elongations in $A$ to $B$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "String $A$ carries $3Mg$ and string $B$ carries $2Mg$; with equal areas "
                    "the elongation ratio is $\\dfrac{3L_AY_B}{2L_BY_A}$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Tensions in the two strings",
                     "bodyLatex": (
                         f"$\\Delta L_A=\\dfrac{{3MgL_A}}{{Y_AA}}$ and "
                         f"$\\Delta L_B=\\dfrac{{2MgL_B}}{{Y_BA}}$."
                     )},
                    {"stepNumber": 2, "title": "Ratio of elongations",
                     "bodyLatex": (
                         f"$\\dfrac{{\\Delta L_A}}{{\\Delta L_B}}"
                         f"=\\dfrac{{3}}{{2}}\\times\\dfrac{{{lr_s}}}{{{yr_s}}}={latex_expr(ans)}$."
                     )},
                ],
                "verification_note": f"sympy: ratio = 3*({lr_s})/(2*({yr_s})) = {ans}.",
            },
        }


class P06SeriesStringsExtension(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P06-JEE-009: strings A (0.314 m,
    2 x 10^10 Pa) and B (both length and modulus twice) in series under
    0.8 kg; total extension 2 mm)."""

    unit_id = "P06"; subject_id = "PHYS"; template = "series_strings_extension"
    difficulty = "hard"; tags = ["elasticity", "young", "series-wires"]

    def make(self, rng: SeededRNG):
        LA_s, YAm, fL, fY, m_s, rmm_s = rng.choice([
            ("0.314", 2, 2, 2, "0.8", "0.2"), ("0.628", 2, 2, 2, "0.8", "0.2"),
            ("0.314", 1, 2, 2, "0.8", "0.2"), ("0.157", 2, 2, 2, "0.8", "0.2"),
            ("0.314", 2, 3, 3, "0.8", "0.2"), ("0.314", 2, 2, 4, "0.8", "0.2"),
            ("0.942", 2, 2, 2, "0.4", "0.2"), ("0.314", 2, 2, 2, "0.8", "0.4"),
            ("0.314", 4, 4, 2, "1.6", "0.2"), ("0.471", 3, 2, 2, "1.2", "0.3"),
        ])
        LA = sp.Rational(LA_s); YA = sp.Integer(YAm) * 10**10
        m = sp.Rational(m_s); rmm = sp.Rational(rmm_s)
        pi = sp.Rational(314, 100)
        F = m * 10
        A = pi * (rmm / 1000)**2
        extA = sp.simplify(F * LA / (YA * A) * 1000)
        extB = sp.simplify(F * (fL * LA) / (fY * YA * A) * 1000)
        ans = sp.simplify(extA + extB)
        values = _p06_distinct([ans, extA, extB, 2 * extA])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A string $A$ of length $L_A={LA_s}$ m, Young's modulus "
                f"$Y_A={YAm}\\times10^{{10}}$ N/m$^2$ and radius $r={rmm_s}$ mm is "
                f"connected in series to a string $B$ whose length is ${fL}$ times and "
                f"Young's modulus is ${fY}$ times those of $A$ (same radius). The "
                f"combination is suspended from a rigid support with a load of mass "
                f"$m={m_s}$ kg at the free end. The net change in length of the "
                f"combination is ____ mm (take $g=10$ m/s$^2$ and $\\pi=3.14$)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "Extensions of series strings add: $\\Delta L=\\dfrac{F}{A}"
                    "\\left(\\dfrac{L_A}{Y_A}+\\dfrac{L_B}{Y_B}\\right)$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Extension of A",
                     "bodyLatex": (
                         f"$F={m_s}\\times10={latex_expr(F)}$ N and "
                         f"$A=\\pi r^2={latex_expr(A)}$ m$^2$, so "
                         f"$\\Delta L_A={latex_expr(extA)}$ mm."
                     )},
                    {"stepNumber": 2, "title": "Extension of B and total",
                     "bodyLatex": (
                         f"$\\Delta L_B={latex_expr(extB)}$ mm, giving a total of "
                         f"${latex_expr(ans)}$ mm."
                     )},
                ],
                "verification_note": (
                    f"sympy: total mm = ({m_s}*10)*(({LA_s})/({YAm}*10^10) + "
                    f"({fL}*{LA_s})/({fY}*{YAm}*10^10))/((314/100)*({rmm_s}/1000)^2)*1000 = {ans}."
                ),
            },
        }


class P06LiftMaxAcceleration(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P06-JEE-010: 1600 kg lift on a
    4 mm radius wire withstanding 4 x 10^8 Pa; maximum acceleration)."""

    unit_id = "P06"; subject_id = "PHYS"; template = "lift_max_acceleration"
    difficulty = "medium"; tags = ["elasticity", "stress", "application"]

    def make(self, rng: SeededRNG):
        s8, rmm, M = rng.choice([
            (4, 4, 1600), (4, 5, 2000), (8, 5, 1600), (8, 3, 720), (5, 4, 1000),
            (6, 5, 1500), (2, 10, 4000), (7, 4, 1400), (6, 4, 1200), (9, 5, 1800),
        ])
        pi = sp.Rational(314, 100)
        Fmax = sp.simplify(sp.Integer(s8) * 10**8 * pi * (sp.Integer(rmm) / 1000)**2)
        ans = sp.simplify(Fmax / M - 10)
        values = _p06_distinct([ans, Fmax / M, Fmax / M + 10, ans / 2])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A lift of mass $M={M}$ kg is supported by a thick iron wire of radius "
                f"$r={rmm}$ mm. If the maximum stress which the wire can withstand is "
                f"${s8}\\times10^8$ N/m$^2$, the maximum acceleration the lift can take "
                f"is ____ m/s$^2$ (take $g=10$ m/s$^2$ and $\\pi=3.14$)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "The wire tension satisfies $T-Mg=Ma$ with maximum $T=\\sigma_{max}A$, "
                    "so $a=\\dfrac{\\sigma_{max}A}{M}-g$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Maximum tension in the wire",
                     "bodyLatex": (
                         f"$A=\\pi r^2={latex_expr(pi*(sp.Integer(rmm)/1000)**2)}$ m$^2$ and "
                         f"$T_{{max}}=\\sigma_{{max}}A={latex_expr(Fmax)}$ N."
                     )},
                    {"stepNumber": 2, "title": "Maximum acceleration",
                     "bodyLatex": (
                         f"$a=\\dfrac{{{latex_expr(Fmax)}}}{{{M}}}-10={latex_expr(ans)}$ m/s$^2$."
                     )},
                ],
                "verification_note": (
                    f"sympy: a = ({s8}*10^8)*(314/100)*({rmm}/1000)^2/{M} - 10 = {ans}."
                ),
            },
        }


class P06ShearCubeDisplacement(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P06-JEE-012: cube of side 5 cm,
    modulus of rigidity 10^5 N/m^2, force 10 N on the upper face;
    displacement 2 mm)."""

    unit_id = "P06"; subject_id = "PHYS"; template = "shear_cube_displacement"
    difficulty = "easy"; tags = ["elasticity", "shear-modulus"]

    def make(self, rng: SeededRNG):
        em, ee, s, F = rng.choice([
            (1, 5, 5, 10), (2, 5, 5, 30), (5, 5, 10, 25), (1, 5, 2, 6),
            (8, 5, 5, 20), (2, 6, 5, 400), (3, 5, 6, 54), (4, 5, 8, 64),
        ])
        eta = sp.Integer(em) * 10**ee
        ans = sp.simplify(sp.Integer(F) / (eta * sp.Rational(s, 100)) * 1000)
        values = _p06_distinct([ans, ans * 100, ans / 100, 2 * ans])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A cube has side length ${s}$ cm and modulus of rigidity "
                f"${em}\\times10^{{{ee}}}$ N/m$^2$. The displacement produced by a force "
                f"of ${F}$ N in the upper face of the cube is ____ mm"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "For shear, $\\eta=\\dfrac{F/A}{x/L}$; on a cube of side $L$ the top-face "
                    "displacement is $x=\\dfrac{F}{\\eta L}$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Shear displacement",
                     "bodyLatex": (
                         f"$x=\\dfrac{{{F}}}{{{em}\\times10^{{{ee}}}\\times{s}/100}}"
                         f"={latex_expr(ans/1000)}$ m."
                     )},
                    {"stepNumber": 2, "title": "In millimetres",
                     "bodyLatex": f"$x={latex_expr(ans)}$ mm."},
                ],
                "verification_note": (
                    f"sympy: x_mm = ({F})/(({em}*10^{ee})*({s}/100))*1000 = {ans}."
                ),
            },
        }


class P06SeaDepthCompression(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025, P06-JEE-013: fractional
    compression of water at 2.5 km depth with B = 2 x 10^9 Pa)."""

    unit_id = "P06"; subject_id = "PHYS"; template = "sea_depth_compression"
    difficulty = "easy"; tags = ["elasticity", "bulk-modulus"]

    def make(self, rng: SeededRNG):
        Bm_s, Be, rho, g, h = rng.choice([
            ("2", 9, 1000, 10, 2500), ("2", 9, 1000, 10, 4000), ("1.6", 9, 1000, 10, 3200),
            ("2.5", 9, 1000, 10, 5000), ("2", 9, 1000, 10, 1000), ("4", 9, 1000, 10, 6000),
            ("1.5", 9, 1000, 10, 2700), ("2", 9, 1000, 10, 3500),
        ])
        Bm = sp.Rational(Bm_s)
        B = Bm * 10**Be
        ans = sp.simplify(sp.Rational(rho * g * h) / B * 100)
        values = _p06_distinct([ans, 10 * ans, ans / 10, ans * 2])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The fractional compression of water at a depth of ${h}$ m below the sea "
                f"level is ____ %. Given the bulk modulus of water is "
                f"$B={Bm_s}\\times10^{{{Be}}}$ N/m$^2$, the density of water is "
                f"$\\rho={rho}$ kg/m$^3$ and $g={g}$ m/s$^2$"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "At depth $h$ the pressure excess is $\\rho gh$, and "
                    "$\\dfrac{|\\Delta V|}{V}=\\dfrac{\\rho gh}{B}$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Pressure at depth",
                     "bodyLatex": (
                         f"$\\Delta P=\\rho gh={rho}\\times{g}\\times{h}={rho*g*h}$ Pa."
                     )},
                    {"stepNumber": 2, "title": "Fractional compression in percent",
                     "bodyLatex": (
                         f"$\\dfrac{{\\Delta P}}{{B}}\\times100={latex_expr(ans)}\\%$."
                     )},
                ],
                "verification_note": (
                    f"sympy: pct = ({rho}*{g}*{h})/({Bm_s}*10^{Be})*100 = {ans}."
                ),
            },
        }

class P06EqualForceElongationRatio(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025, P06-JEE-014: same-material wires,
    L_A/L_B = 1/3 and d_A/d_B = 2 under equal force; elongation ratio 1/12)."""

    unit_id = "P06"; subject_id = "PHYS"; template = "equal_force_elongation_ratio"
    difficulty = "medium"; tags = ["elasticity", "young", "ratio"]

    def make(self, rng: SeededRNG):
        a, b, c, d = rng.choice([
            (1, 3, 2, 1), (2, 3, 2, 1), (1, 4, 1, 1), (3, 5, 3, 2), (2, 5, 2, 1),
            (4, 3, 2, 1), (1, 2, 3, 2), (5, 6, 2, 1), (3, 4, 4, 3), (5, 8, 2, 3),
        ])
        lr = sp.Rational(a, b); dr = sp.Rational(c, d)
        ans = sp.simplify(lr / dr**2)
        values = _p06_distinct([
            ans,
            sp.simplify(lr / dr),
            sp.simplify((1 / lr) * dr**2),
            sp.simplify(lr * dr**2),
        ])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Two wires $A$ and $B$ are made of the same material having the ratio "
                f"of lengths $L_A/L_B={a}/{b}$ and the ratio of diameters "
                f"$d_A/d_B={c}/{d}$. If both wires are stretched using the same force, "
                f"the ratio of their respective elongations "
                f"$\\Delta L_A/\\Delta L_B$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "With the same material and force, $\\Delta L\\propto\\dfrac{L}{d^2}$, so "
                    "$\\dfrac{\\Delta L_A}{\\Delta L_B}=\\dfrac{L_A}{L_B}"
                    "\\left(\\dfrac{d_B}{d_A}\\right)^2$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Elongation scaling",
                     "bodyLatex": (
                         f"$\\dfrac{{\\Delta L_A}}{{\\Delta L_B}}"
                         f"=\\dfrac{{{a}/{b}}}{{({c}/{d})^2}}$."
                     )},
                    {"stepNumber": 2, "title": "Evaluate the ratio",
                     "bodyLatex": f"$\\dfrac{{\\Delta L_A}}{{\\Delta L_B}}={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: ratio = ({a}/{b})/(({c}/{d})^2) = {ans}.",
            },
        }


class P06YoungModulusExperiment(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025, P06-JEE-015: 3 m wire of radius
    3 mm extending 0.1 mm under 50 kg with g = 3pi; Y = 5 x 10^11 Pa)."""

    unit_id = "P06"; subject_id = "PHYS"; template = "young_modulus_experiment"
    difficulty = "medium"; tags = ["elasticity", "young", "experiment"]

    def make(self, rng: SeededRNG):
        m, L, r, dL_s = rng.choice([
            (50, 3, 3, "0.1"), (40, 2, 2, "0.15"), (25, 2, 2, "0.25"), (80, 4, 2, "0.2"),
            (30, 2, 1, "0.3"), (45, 3, 3, "0.15"), (100, 5, 2, "0.25"), (20, 1, 2, "0.1"),
            (90, 3, 3, "0.2"), (60, 4, 4, "0.3"),
        ])
        dL = sp.Rational(dL_s)
        ans = sp.simplify(sp.Rational(3 * m * L, 100) / (r * r * dL))
        values = _p06_distinct([ans, ans / 4, ans / 3, 10 * ans])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A ${L}$ m long wire of radius ${r}$ mm shows an extension of ${dL_s}$ mm "
                f"when loaded vertically by a mass of ${m}$ kg in an experiment to "
                f"determine Young's modulus. Taking $g=3\\pi$ m/s$^2$, the value of "
                f"Young's modulus of the wire is $P\\times10^{{11}}$ Pa, where $P$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "From $Y=\\dfrac{FL}{A\\Delta L}$ with $F=mg$ and $A=\\pi r^2$, the "
                    "factor $\\pi$ cancels when $g=3\\pi$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Apply Young's modulus formula",
                     "bodyLatex": (
                         f"$Y=\\dfrac{{mgL}}{{\\pi r^2\\Delta L}}"
                         f"=\\dfrac{{{m}\\times3\\pi\\times{L}}}"
                         f"{{\\pi\\times({r}\\times10^{{-3}})^2\\times({dL_s}\\times10^{{-3}})}}$ Pa."
                     )},
                    {"stepNumber": 2, "title": "Evaluate and rescale",
                     "bodyLatex": f"$Y={latex_expr(ans)}\\times10^{{11}}$ Pa, so $P={latex_expr(ans)}$."},
                ],
                "verification_note": (
                    f"sympy: P = 3*({m})*({L})/(100*({r})^2*({dL_s})) = {ans}."
                ),
            },
        }


class P06ElasticEnergyDensity(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025, P06-JEE-019: Y = 2 x 10^11 Pa,
    Poisson ratio 0.2, transverse strain 10^-3; energy density
    25 x 10^5 J/m^3)."""

    unit_id = "P06"; subject_id = "PHYS"; template = "elastic_energy_density"
    difficulty = "medium"; tags = ["elasticity", "elastic-energy", "poisson"]

    def make(self, rng: SeededRNG):
        Ym_s, Ye, nu_s, epsT_s = rng.choice([
            ("2", 11, "0.2", "0.001"), ("1", 11, "0.25", "0.002"), ("2", 11, "0.4", "0.002"),
            ("4", 11, "0.2", "0.001"), ("1.5", 11, "0.3", "0.003"), ("2", 11, "0.5", "0.0025"),
            ("1", 11, "0.2", "0.002"), ("3", 11, "0.25", "0.002"),
        ])
        Ym = sp.Rational(Ym_s); nu = sp.Rational(nu_s); epsT = sp.Rational(epsT_s)
        Y = Ym * 10**Ye
        epsL = sp.simplify(epsT / nu)
        ans = sp.simplify(sp.Rational(1, 2) * Y * epsL**2 / 10**5)
        values = _p06_distinct([ans, sp.simplify(ans * nu**2), 2 * ans, ans / 2])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A steel wire has Young's modulus $Y={Ym_s}\\times10^{{{Ye}}}$ Pa. It is "
                f"stretched by a force so that the transverse strain for the wire is "
                f"${epsT_s}$ and the Poisson ratio is ${nu_s}$. The elastic potential "
                f"energy density of the wire is $P\\times10^5$ J/m$^3$ (in SI units). "
                f"The value of $P$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "The longitudinal strain is $\\varepsilon_L=\\dfrac{\\varepsilon_T}{\\nu}$, "
                    "and the stored energy density is $u=\\dfrac{1}{2}Y\\varepsilon_L^2$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Longitudinal strain from Poisson ratio",
                     "bodyLatex": (
                         f"$\\varepsilon_L=\\dfrac{{{epsT_s}}}{{{nu_s}}}={latex_expr(epsL)}$."
                     )},
                    {"stepNumber": 2, "title": "Energy density",
                     "bodyLatex": (
                         f"$u=\\dfrac{{1}}{{2}}\\times{Ym_s}\\times10^{{{Ye}}}"
                         f"\\times({latex_expr(epsL)})^2={latex_expr(ans)}\\times10^5$ J/m$^3$."
                     )},
                ],
                "verification_note": (
                    f"sympy: P = (1/2)*({Ym_s}*10^{Ye})*(({epsT_s})/({nu_s}))^2/10^5 = {ans}."
                ),
            },
        }


class P06BulkInitialVolume(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025, P06-JEE-020: liquid compressed
    from 1 atm to 5 atm, volume change 0.8 cm^3, B = 2 GPa; initial volume
    4 litre)."""

    unit_id = "P06"; subject_id = "PHYS"; template = "bulk_initial_volume"
    difficulty = "medium"; tags = ["elasticity", "bulk-modulus"]

    def make(self, rng: SeededRNG):
        pi_, pf_, dV_s, Bg_s = rng.choice([
            (1, 5, "0.8", "2"), (1, 3, "0.5", "2"), (2, 5, "0.9", "1.5"), (1, 6, "1.2", "2.5"),
            (1, 4, "0.45", "3"), (3, 7, "1.6", "2"), (1, 2, "0.3", "1.8"), (2, 6, "1.0", "1.6"),
        ])
        dV = sp.Rational(dV_s); Bg = sp.Rational(Bg_s)
        ans = sp.simplify(Bg * 10 * dV / (pf_ - pi_))
        values = _p06_distinct([
            ans,
            sp.simplify(Bg * 10 * dV / pf_),
            ans / 10,
            sp.simplify(Bg * 10 * dV / (pf_ - pi_) * 2),
        ])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A sample of a liquid is kept at ${pi_}$ atm. It is compressed to "
                f"${pf_}$ atm which leads to a change of volume of ${dV_s}$ cm$^3$. If "
                f"the bulk modulus of the liquid is ${Bg_s}$ GPa, the initial volume of "
                f"the liquid was ____ litre (take $1$ atm $=10^5$ Pa)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "From $B=-\\dfrac{\\Delta P}{\\Delta V/V}$ the initial volume is "
                    "$V=-\\dfrac{B\\Delta V}{\\Delta P}$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Pressure change",
                     "bodyLatex": (
                         f"$\\Delta P=({pf_}-{pi_})\\times10^5={latex_expr((pf_-pi_)*10**5)}$ Pa "
                         f"and $B={Bg_s}\\times10^9$ Pa."
                     )},
                    {"stepNumber": 2, "title": "Initial volume",
                     "bodyLatex": (
                         f"$V=\\dfrac{{{Bg_s}\\times10^9\\times{dV_s}\\times10^{{-6}}}}"
                         f"{{({pf_}-{pi_})\\times10^5}}={latex_expr(ans)}$ litre."
                     )},
                ],
                "verification_note": (
                    f"sympy: V_L = ({Bg_s})*10*({dV_s})/({pf_}-{pi_}) = {ans}."
                ),
            },
        }


class P06ShearAngleRod(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025, P06-JEE-021: cylindrical rod radius
    4 cm under 10^5 N tangential force with shear modulus 10^10 Pa; tilt
    angle 1/(160 pi))."""

    unit_id = "P06"; subject_id = "PHYS"; template = "shear_angle_rod"
    difficulty = "medium"; tags = ["elasticity", "shear-modulus"]

    def make(self, rng: SeededRNG):
        em_s, ee, rcm, Fm_s, Fe = rng.choice([
            ("1", 10, 4, "1", 5), ("2", 10, 5, "1", 5), ("5", 9, 2, "1", 5),
            ("3", 10, 4, "3", 5), ("7", 9, 5, "3.5", 5), ("1.6", 10, 5, "2", 5),
            ("9", 9, 3, "1.8", 5), ("4", 10, 2, "2", 5),
        ])
        em = sp.Rational(em_s); Fm = sp.Rational(Fm_s)
        eta = em * 10**ee
        F = Fm * 10**Fe
        k = sp.simplify(eta * (sp.Integer(rcm) / 100)**2 / F)
        ans = sp.simplify(1 / (k * sp.pi))
        values = _p06_distinct([ans, 2 * ans, ans / 2, 4 * ans])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A cylindrical rod of length $1$ m and radius ${rcm}$ cm is mounted "
                f"vertically. It is subjected to a tangential force of "
                f"${Fm_s}\\times10^{{{Fe}}}$ N at the top. Considering infinitesimally "
                f"small displacement in the upper edge, the angular displacement "
                f"$\\theta$ of the rod axis from its original position is (shear modulus "
                f"$\\eta={em_s}\\times10^{{{ee}}}$ Pa)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "The shear angle satisfies $\\theta=\\dfrac{\\tau}{\\eta}$ with shear "
                    "stress $\\tau=\\dfrac{F}{\\pi r^2}$, so "
                    "$\\theta=\\dfrac{F}{\\eta\\pi r^2}$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Shear stress in the rod",
                     "bodyLatex": (
                         f"$\\tau=\\dfrac{{{Fm_s}\\times10^{{{Fe}}}}}"
                         f"{{\\pi\\times({rcm}/100)^2}}$."
                     )},
                    {"stepNumber": 2, "title": "Angular displacement",
                     "bodyLatex": (
                         f"$\\theta=\\dfrac{{F}}{{\\eta\\pi r^2}}"
                         f"=\\dfrac{{1}}{{{latex_expr(k)}\\pi}}$ rad."
                     )},
                ],
                "verification_note": (
                    f"sympy: theta = ({Fm_s}*10^{Fe})/(({em_s}*10^{ee})*pi*({rcm}/100)^2) = {ans}."
                ),
            },
        }


class P06ShearSlabModuli(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025, P06-JEE-022: slabs with d2 = 2 d1
    and theta2 = 2 theta1 under equal shearing force on narrow faces;
    eta1 = 4 x 10^9 Pa gives eta2 = 1 x 10^9 Pa)."""

    unit_id = "P06"; subject_id = "PHYS"; template = "shear_slab_moduli"
    difficulty = "hard"; tags = ["elasticity", "shear-modulus", "ratio"]

    def make(self, rng: SeededRNG):
        e1_s, t_s, s = rng.choice([
            ("4", "2", 2), ("8", "2", 2), ("6", "3", 2), ("9", "1.5", 2), ("12", "3", 4),
            ("10", "2.5", 2), ("15", "3", 5), ("7", "3.5", 2), ("16", "4", 4), ("6", "1.5", 2),
        ])
        e1 = sp.Rational(e1_s); t = sp.Rational(t_s)
        ans = sp.simplify(e1 / (s * t))
        values = _p06_distinct([ans, e1 / t, e1 * s / t, 2 * ans])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Two slabs with square cross section of different materials (1,2) have "
                f"equal side $l$ and thicknesses $d_1$ and $d_2$ such that "
                f"$d_2={s}d_1$. The lower edges of these slabs are fixed to the floor, and "
                f"equal shearing forces are applied on their narrow faces. The angle of "
                f"deformation satisfies $\\theta_2={t_s}\\theta_1$. If the shear modulus "
                f"of material 1 is $\\eta_1={e1_s}\\times10^9$ N/m$^2$, then the shear "
                f"modulus of material 2 is $x\\times10^9$ N/m$^2$, where the value of $x$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "On the narrow face of area $ld$, the shear angle is "
                    "$\\theta=\\dfrac{F}{\\eta l d}$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Ratio of deformation angles",
                     "bodyLatex": (
                         f"$\\dfrac{{\\theta_2}}{{\\theta_1}}"
                         f"=\\dfrac{{\\eta_1 d_1}}{{\\eta_2 d_2}}={t_s}$, with "
                         f"$d_2={s}d_1$."
                     )},
                    {"stepNumber": 2, "title": "Solve for the second modulus",
                     "bodyLatex": (
                         f"$\\eta_2=\\dfrac{{\\eta_1}}{{{s}\\times{t_s}}}={latex_expr(ans)}\\times10^9$ N/m$^2$."
                     )},
                ],
                "verification_note": f"sympy: x = ({e1_s})/({s}*({t_s})) = {ans}.",
            },
        }


class P06HookeNaturalLength(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025, P06-JEE-018: light string length
    1.4 m at 5 N tension and 1.56 m at 7 N; natural length 1 m)."""

    unit_id = "P06"; subject_id = "PHYS"; template = "hooke_natural_length"
    difficulty = "medium"; tags = ["elasticity", "hooke"]

    def make(self, rng: SeededRNG):
        l0_s, K_s, T1_s, l1_s, T2_s, l2_s = rng.choice([
            ("1", "12.5", "5", "1.4", "7", "1.56"), ("1.2", "10", "3", "1.5", "5", "1.7"),
            ("0.8", "20", "4", "1.0", "6", "1.1"), ("1.5", "15", "3", "1.7", "6", "1.9"),
            ("2", "25", "5", "2.2", "10", "2.4"), ("0.6", "16", "4", "0.85", "8", "1.1"),
            ("1.1", "9", "2.7", "1.4", "4.5", "1.6"), ("0.9", "14", "2.8", "1.1", "4.2", "1.2"),
        ])
        T1 = sp.Rational(T1_s); T2 = sp.Rational(T2_s)
        l1 = sp.Rational(l1_s); l2 = sp.Rational(l2_s)
        ans = sp.simplify((T2 * l1 - T1 * l2) / (T2 - T1))
        values = _p06_distinct([
            ans,
            sp.simplify(l1 - (l2 - l1)),
            sp.simplify((l1 + l2) / 2),
            sp.simplify(l1 - 2 * (l1 - ans)),
        ])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The length of a light string is $l_1={l1_s}$ m when the tension on it "
                f"is $T_1={T1_s}$ N. If the tension increases to $T_2={T2_s}$ N, the "
                f"length of the string is $l_2={l2_s}$ m. The original length of the "
                f"string is ____ m"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "With $T=K(l-l_0)$ at two tensions, eliminating $K$ gives "
                    "$l_0=\\dfrac{T_2l_1-T_1l_2}{T_2-T_1}$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Eliminate the spring constant",
                     "bodyLatex": (
                         f"$T_1=K(l_1-l_0)$ and $T_2=K(l_2-l_0)$ give "
                         f"$l_0=\\dfrac{{{T2_s}\\times{l1_s}-{T1_s}\\times{l2_s}}}{{{T2_s}-{T1_s}}}$."
                     )},
                    {"stepNumber": 2, "title": "Natural length",
                     "bodyLatex": f"$l_0={latex_expr(ans)}$ m."},
                ],
                "verification_note": (
                    f"sympy: l0 = (({T2_s})*({l1_s})-({T1_s})*({l2_s}))/({T2_s}-{T1_s}) = {ans}."
                ),
            },
        }


class P06WireStressHeightFraction(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P06-JEE-011: uniform wire of
    weight w with load W; stress at l/3 from the top carries coefficient
    2/3 of w)."""

    unit_id = "P06"; subject_id = "PHYS"; template = "wire_stress_height_fraction"
    difficulty = "medium"; tags = ["elasticity", "stress", "self-weight"]

    def make(self, rng: SeededRNG):
        fn, fd = rng.choice([
            (1, 3), (1, 4), (1, 2), (2, 5), (3, 4), (1, 5), (2, 3), (3, 5),
        ])
        f = sp.Rational(fn, fd)
        ans = sp.simplify(1 - f)
        values = _p06_distinct([ans, f, ans / 2, sp.simplify(1 - 2 * f)])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A uniform wire of length $l$ of weight $w$ is suspended from the roof "
                f"with a weight $W$ at the other end. The stress in the wire at a "
                f"distance $\\dfrac{{{fn}}}{{{fd}}}l$ from the top is $(W+kw)/A$, where "
                f"$A$ is the cross-sectional area of the wire. The value of $k$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "At a distance $x$ from the top the wire below weighs "
                    "$w(1-x/l)$, contributing stress $(W+w(1-x/l))/A$."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Weight below the section",
                     "bodyLatex": (
                         f"Below a point at $\\dfrac{{{fn}}}{{{fd}}}l$ from the top lies a "
                         f"fraction $1-\\dfrac{{{fn}}}{{{fd}}}={latex_expr(ans)}$ of the wire."
                     )},
                    {"stepNumber": 2, "title": "Stress coefficient",
                     "bodyLatex": f"$\\sigma=\\dfrac{{W+kw}}{{A}}$ with $k={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: k = 1 - ({fn}/{fd}) = {ans}.",
            },
        }


class P06BulkVolumeContraction(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025, P06-JEE-017: copper cube of edge
    10 cm under 7 x 10^6 Pa with B = 1.4 x 10^11 Pa; contraction 50 mm^3)."""

    unit_id = "P06"; subject_id = "PHYS"; template = "bulk_volume_contraction"
    difficulty = "easy"; tags = ["elasticity", "bulk-modulus"]

    def make(self, rng: SeededRNG):
        edge, Pm_s, Pe, Bm_s, Be = rng.choice([
            (10, "7", 6, "1.4", 11), (10, "5", 6, "1", 11), (20, "7", 6, "1.4", 11),
            (5, "8", 6, "1", 11), (10, "9", 6, "1.5", 11), (15, "4", 6, "1", 11),
            (10, "3.5", 6, "1.4", 11), (20, "3", 6, "2", 11),
        ])
        Pm = sp.Rational(Pm_s); Bm = sp.Rational(Bm_s)
        P = Pm * 10**Pe; B = Bm * 10**Be
        V0 = sp.Integer(edge)**3
        ans = sp.simplify(V0 * 1000 * P / B)
        values = _p06_distinct([ans, ans / 10, 10 * ans, ans / edge])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The volume contraction of a solid copper cube of edge length ${edge}$ "
                f"cm, when subjected to a hydraulic pressure of "
                f"${Pm_s}\\times10^{{{Pe}}}$ Pa, would be ____ mm$^3$. (Given bulk "
                f"modulus of copper $B={Bm_s}\\times10^{{{Be}}}$ N/m$^2$)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (
                    "The fractional contraction is $\\dfrac{|\\Delta V|}{V}=\\dfrac{P}{B}$; "
                    "the cube's volume is the cube of its edge."
                ),
                "steps": [
                    {"stepNumber": 1, "title": "Volume of the cube",
                     "bodyLatex": (
                         f"$V={edge}^3={V0}$ cm$^3$ $={V0 * 1000}$ mm$^3$."
                     )},
                    {"stepNumber": 2, "title": "Contraction",
                     "bodyLatex": (
                         f"$|\\Delta V|=V\\dfrac{{P}}{{B}}={V0 * 1000}\\times"
                         f"\\dfrac{{{Pm_s}\\times10^{{{Pe}}}}}{{{Bm_s}\\times10^{{{Be}}}}}"
                         f"={latex_expr(ans)}$ mm$^3$."
                     )},
                ],
                "verification_note": (
                    f"sympy: dV_mm3 = ({edge}^3)*1000*({Pm_s}*10^{Pe})/({Bm_s}*10^{Be}) = {ans}."
                ),
            },
        }
