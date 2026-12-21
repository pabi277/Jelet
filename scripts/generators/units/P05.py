"""P05 · Gravitation — SymPy-verified procedural generators.

Universal gravitation (F=GMm/r²), acceleration due to gravity (g=GM/r²),
escape speed (v=√(2GM/r)), and orbital period (T=2π√(r³/GM)).
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr

G = sp.Integer(6.67)  # not used directly; use GM constants instead


class P05GravForce(BaseGenerator):
    unit_id = "P05"; subject_id = "PHYS"; template = "grav_force"
    difficulty = "medium"; tags = ["gravitation", "force"]

    def make(self, rng: SeededRNG):
        GM = sp.Integer(rng.choice([4, 6, 8, 10]))  # GM in SI-like units
        m = sp.Integer(rng.choice([2, 3, 4, 5]))
        r = sp.Integer(rng.choice([2, 3, 4]))
        F = sp.simplify(GM * m / r**2)
        values = [F, GM * m / r, F / 2, F + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [F, F + 1, F - 1, F + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Two point masses attract each other with $GM={GM}$, the attracted mass "
                f"$m={m}$ and separation $r={r}$. The gravitational force $F$ is (all quantities in consistent SI units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$F=\\dfrac{GMm}{r^2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply F = GMm/r²",
                     "bodyLatex": f"$F = \\frac{{{GM}\\cdot{m}}}{{{r}^2}} = {latex_expr(F)}$."},
                ],
                "verification_note": f"sympy: F = GM*m/r^2 = {F}.",
            },
        }


class P05GravAccel(BaseGenerator):
    unit_id = "P05"; subject_id = "PHYS"; template = "grav_accel"
    difficulty = "medium"; tags = ["gravitation", "g"]

    def make(self, rng: SeededRNG):
        GM = sp.Integer(rng.choice([40, 60, 80, 100]))
        r = sp.Integer(rng.choice([2, 4, 5]))
        g = sp.simplify(GM / r**2)
        values = [g, GM / r, g / 2, g + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [g, g + 1, g - 1, g + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A planet has $GM={GM}$ and radius $r={r}$. The acceleration due to gravity "
                f"$g$ at its surface is (all quantities in consistent SI units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$g=\\dfrac{GM}{r^2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply g = GM/r²",
                     "bodyLatex": f"$g = \\frac{{{GM}}}{{{r}^2}} = {latex_expr(g)}$."},
                ],
                "verification_note": f"sympy: g = GM/r^2 = {g}.",
            },
        }


class P05EscapeSpeed(BaseGenerator):
    unit_id = "P05"; subject_id = "PHYS"; template = "grav_escape"
    difficulty = "hard"; tags = ["gravitation", "escape"]

    def make(self, rng: SeededRNG):
        GM = sp.Integer(rng.choice([2, 3, 4, 5, 6, 8]))
        r = sp.Integer(rng.choice([1, 2]))
        v = sp.simplify(sp.sqrt(2 * GM / r))
        values = [v, sp.sqrt(GM / r), v * 2, sp.sqrt(2 * GM)]
        if len({sp.simplify(val) for val in values}) < 4:
            values = [v, v + 1, v - 1, v + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body is at distance $r={r}$ from the centre of a body with $GM={GM}$. "
                f"The escape speed $v$ is (all quantities in consistent SI units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$v=\\sqrt{\\dfrac{2GM}{r}}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply v = √(2GM/r)",
                     "bodyLatex": f"$v = \\sqrt{{\\frac{{2\\cdot{GM}}}{{{r}}}}} = {latex_expr(v)}$."},
                ],
                "verification_note": f"sympy: v = sqrt(2*GM/r) = {v}.",
            },
        }


class P05OrbitalPeriod(BaseGenerator):
    unit_id = "P05"; subject_id = "PHYS"; template = "grav_period"
    difficulty = "hard"; tags = ["gravitation", "orbit"]

    def make(self, rng: SeededRNG):
        GM = sp.Integer(rng.choice([2, 3, 4, 6, 8]))
        r = sp.Integer(rng.choice([1, 2, 3]))
        T = sp.simplify(2 * sp.pi * sp.sqrt(r**3 / GM))
        values = [T, 2 * sp.pi * sp.sqrt(r**3 / (2 * GM)), T / 2, T + 1]
        if len({sp.simplify(val) for val in values}) < 4:
            values = [T, T + 1, T - 1, T + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A satellite orbits at radius $r={r}$ around a body with $GM={GM}$. "
                f"The orbital period $T$ is (all quantities in consistent SI units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$T=2\\pi\\sqrt{\\dfrac{r^3}{GM}}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply T = 2π√(r³/GM)",
                     "bodyLatex": f"$T = 2\\pi\\sqrt{{\\frac{{{r}^3}}{{{GM}}}}} = {latex_expr(T)}$."},
                ],
                "verification_note": f"sympy: T = 2*pi*sqrt(r^3/GM) = {T}.",
            },
        }


def p05_values(ans, cands, positive=False):
    """[ans] + up to three distinct modelled slips; near-miss fill if needed."""
    out = [sp.nsimplify(sp.simplify(ans))]
    for v in cands:
        v = sp.nsimplify(sp.simplify(v))
        try:
            if positive and not bool(v > 0):
                continue
        except TypeError:
            continue
        if all(sp.simplify(v - w) != 0 for w in out):
            out.append(v)
    out = out[:4]
    pad = 1
    while len(out) < 4 and pad < 100:
        for t in (pad, -pad):
            v = sp.simplify(ans + t)
            try:
                if positive and not bool(v > 0):
                    continue
            except TypeError:
                continue
            if all(sp.simplify(v - w) != 0 for w in out):
                out.append(v)
                break
        pad += 1
    assert len(out) == 4, (ans, cands, out)
    return out


class P05EscapeVelocityPlanetScale(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025, P05-JEE-012: escape velocity of a
    planet whose mass and radius are multiples of Earth's; also JELET 2022
    q064 same-density planet ordering and WBJEE 2026 PC Q5 Earth-Moon
    escape-ratio form)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "escape_velocity_planet_scale"
    difficulty = "medium"; tags = ["gravitation", "escape-velocity"]

    def make(self, rng: SeededRNG):
        ve, mn, md, rn, rd = rng.choice([
            (10, 1, 8, 1, 2), (8, 4, 1, 1, 1), (12, 9, 4, 1, 1), (10, 2, 1, 1, 2),
            (16, 1, 4, 1, 1), (6, 3, 1, 1, 3), (10, 3, 2, 1, 1), (8, 1, 2, 1, 4),
        ])
        ve = sp.Integer(ve)
        mf = sp.Rational(mn, md); rf = sp.Rational(rn, rd)
        ans = sp.simplify(ve * sp.sqrt(mf / rf))
        values = p05_values(ans, [ve * sp.sqrt(mf), ve * sp.sqrt(rf), ve], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Planet A has escape velocity $v_A={ve}$. Planet B has "
                f"$M_B/M_A={mn}/{md}$ and $R_B/R_A={rn}/{rd}$. The escape velocity "
                f"from planet B is (all quantities in consistent units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Escape velocity scales as $v_e=\\sqrt{\\dfrac{2GM}{R}}$, "
                                   "so $\\dfrac{v_B}{v_A}=\\sqrt{\\dfrac{M_B/M_A}{R_B/R_A}}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Scaling ratio",
                     "bodyLatex": (f"$\\dfrac{{v_B}}{{v_A}}=\\sqrt{{\\dfrac{{{mn}/{md}}}{{{rn}/{rd}}}}}"
                                   f" = {latex_expr(sp.simplify(sp.sqrt(mf / rf)))}$.")},
                    {"stepNumber": 2, "title": "Escape velocity of B",
                     "bodyLatex": f"$v_B = {ve}\\cdot{latex_expr(sp.simplify(sp.sqrt(mf / rf)))} = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: vB = vA*sqrt(mf/rf) = {ans}.",
            },
        }


class P05EscapeVelocityDensityScale(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P05-JEE-001: escape velocity of a
    planet whose density and radius are fractions of another planet's,
    using v ∝ R√ρ)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "escape_velocity_density_scale"
    difficulty = "medium"; tags = ["gravitation", "escape-velocity", "density"]

    def make(self, rng: SeededRNG):
        ve, rn, rd, dn, dd = rng.choice([
            (10, 1, 10, 1, 10), (20, 1, 2, 1, 4), (12, 2, 1, 4, 1), (8, 1, 4, 1, 1),
            (15, 1, 3, 9, 1), (10, 3, 2, 4, 9),
        ])
        ve = sp.Integer(ve)
        rf = sp.Rational(rn, rd); df = sp.Rational(dn, dd)
        ans = sp.simplify(ve * rf * sp.sqrt(df))
        values = p05_values(ans, [ve * rf, ve * sp.sqrt(df), ve], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The escape velocity from planet A is $v_A={ve}\\,\\text{{km/s}}$. "
                f"Planet B has $R_B/R_A={rn}/{rd}$ and "
                f"$\\rho_B/\\rho_A={dn}/{dd}$. The escape velocity from planet B, "
                f"in km/s, is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("For a spherical planet $M=\\dfrac{4}{3}\\pi R^3\\rho$ gives "
                                   "$v_e=R\\sqrt{\\dfrac{8\\pi G\\rho}{3}}$, so $v_e\\propto R\\sqrt{\\rho}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Scaling ratio",
                     "bodyLatex": (f"$\\dfrac{{v_B}}{{v_A}}=\\dfrac{{{rn}}}{{{rd}}}\\sqrt{{\\dfrac{{{dn}}}{{{dd}}}}}"
                                   f" = {latex_expr(sp.simplify(rf * sp.sqrt(df)))}$.")},
                    {"stepNumber": 2, "title": "Escape velocity of B",
                     "bodyLatex": f"$v_B = {latex_expr(ans)}\\,\\text{{km/s}}$."},
                ],
                "verification_note": f"sympy: vB = vA*rf*sqrt(df) = {ans}.",
            },
        }


class P05DeltaUHeight(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P05-JEE-003: increase in potential
    energy taken to height 2R; also JELET 2024 q063, PE lifted to height R)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "delta_u_height"
    difficulty = "medium"; tags = ["gravitation", "potential-energy"]

    def make(self, rng: SeededRNG):
        m_i, g_i, R_i, h_i = rng.choice([
            (2, 10, 4, 4), (1, 10, 6, 3), (4, 5, 8, 8), (2, 5, 3, 6),
            (1, 20, 5, 5), (3, 10, 9, 3), (2, 10, 12, 4), (5, 4, 10, 10),
        ])
        m = sp.Integer(m_i); g = sp.Integer(g_i); R = sp.Integer(R_i); h = sp.Integer(h_i)
        ans = sp.simplify(m * g * R * h / (R + h))
        values = p05_values(ans, [m * g * h, m * g * R, m * g * R * h / R], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body of mass $m={m}$ is taken from the surface of a planet "
                f"(radius $R={R}$, surface gravity $g={g}$) to a height "
                f"$h={h}$ above the surface. The increase in its gravitational "
                f"potential energy is (consistent units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("With $U(r)=-\\dfrac{GMm}{r}=-\\dfrac{mgR^2}{r}$, the increase "
                                   "from $r=R$ to $r=R+h$ is $\\Delta U=mgR\\dfrac{h}{R+h}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Applied formula",
                     "bodyLatex": (f"$\\Delta U = {m}\\cdot{g}\\cdot{R}\\cdot\\dfrac{{{h}}}{{{R}+{h}}} "
                                   f"= {latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: dU = m*g*R*h/(R+h) = {ans}.",
            },
        }


class P05GPercentDepthHeight(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P05-JEE-004: percentage change in
    g on moving from a small depth to an equal small height; the depth part
    of that item also backs `g_depth_value`)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "g_percent_depth_height"
    difficulty = "medium"; tags = ["gravitation", "variation-of-g"]

    def make(self, rng: SeededRNG):
        R_i, d_i, h_i = rng.choice([
            (6400, 16, 16), (6400, 32, 16), (6400, 64, 32), (6400, 16, 48),
            (3200, 16, 32), (6400, 48, 16), (8000, 40, 40),
        ])
        R = sp.Integer(R_i); d = sp.Integer(d_i); h = sp.Integer(h_i)
        ans = sp.simplify(100 * (2 * h + d) / R)
        values = p05_values(ans, [100 * (2 * h - d) / R, 100 * d / R, 200 * h / R], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"When one moves from a point ${d}\\,\\text{{km}}$ below the earth's surface to a "
                f"point ${h}\\,\\text{{km}}$ above the surface, the change in $g$ is approximately "
                f"$\\alpha\\%$. The value of $\\alpha$ is (radius of earth $R={R}\\,\\text{{km}}$)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("For small depth $g_d\\approx g(1-d/R)$ and small height "
                                   "$g_h\\approx g(1-2h/R)$, so $|\\Delta g|/g=(2h+d)/R$."),
                "steps": [
                    {"stepNumber": 1, "title": "Percentage change",
                     "bodyLatex": (f"$\\alpha = \\dfrac{{2\\cdot{h}+{d}}}{{{R}}}\\times100 "
                                   f"= {latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: alpha = 100*(2h+d)/R = {ans}.",
            },
        }


class P05OrbitTransferEnergy(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P05-JEE-005: energy to be supplied
    to move a satellite from one circular orbit to a higher one)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "orbit_transfer_energy"
    difficulty = "hard"; tags = ["gravitation", "satellite-energy"]

    def make(self, rng: SeededRNG):
        GM_i, m_i, r1_i, r2_i = rng.choice([
            (800, 2, 4, 8), (600, 5, 10, 20), (1200, 1, 6, 12),
            (400, 10, 5, 20), (900, 4, 9, 18), (500, 6, 10, 30),
        ])
        GM = sp.Integer(GM_i); m = sp.Integer(m_i); r1 = sp.Integer(r1_i); r2 = sp.Integer(r2_i)
        ans = sp.simplify(GM * m / 2 * (1 / r1 - 1 / r2))
        values = p05_values(ans, [GM * m * (1 / r1 - 1 / r2), GM * m / (2 * r2), GM * m / (2 * r1)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A satellite of mass $m={m}$ revolves in a circular orbit of radius "
                f"$r_1={r1}$ around a planet with $GM={GM}$. The energy that must be "
                f"supplied to move it to a circular orbit of radius $r_2={r2}$ is "
                f"(consistent units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Total energy in a circular orbit is $E=-\\dfrac{GMm}{2r}$; "
                                   "the supply needed is $E_2-E_1$."),
                "steps": [
                    {"stepNumber": 1, "title": "Total energies",
                     "bodyLatex": (f"$E_1=-\\dfrac{{{GM}\\cdot{m}}}{{2\\cdot{r1}}}={latex_expr(sp.simplify(-GM * m / (2 * r1)))}$, "
                                   f"$E_2=-\\dfrac{{{GM}\\cdot{m}}}{{2\\cdot{r2}}}={latex_expr(sp.simplify(-GM * m / (2 * r2)))}$.")},
                    {"stepNumber": 2, "title": "Energy supplied",
                     "bodyLatex": f"$\\Delta E = E_2-E_1 = {latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: dE = GM*m/2*(1/r1-1/r2) = {ans}.",
            },
        }


class P05KeplerPeriodRatioStars(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P05-JEE-008: ratio of orbital
    periods of planets around two different stars)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "kepler_period_ratio_stars"
    difficulty = "medium"; tags = ["gravitation", "kepler", "orbital-period"]

    def make(self, rng: SeededRNG):
        mn, md, rn, rd = rng.choice([
            (2, 1, 2, 1), (4, 1, 2, 1), (1, 2, 1, 1), (8, 1, 2, 1),
            (1, 1, 2, 1), (4, 1, 4, 1), (9, 1, 3, 1), (2, 1, 3, 1),
        ])
        mf = sp.Rational(mn, md); rf = sp.Rational(rn, rd)
        ans = sp.simplify(sp.sqrt(rf ** 3 / mf))
        values = p05_values(ans, [sp.sqrt(rf ** 3 * mf), rf ** sp.Rational(3, 2), sp.sqrt(rf / mf)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Planet $P_1$ orbits a star of mass $M_1$ at radius $r_1$, and planet "
                f"$P_2$ orbits another star with $M_2/M_1={mn}/{md}$ at radius with "
                f"$r_2/r_1={rn}/{rd}$. The ratio $T_2/T_1$ of their orbital periods is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Kepler's third law $T^2\\propto\\dfrac{r^3}{M}$ gives "
                                   "$\\dfrac{T_2}{T_1}=\\sqrt{\\dfrac{(r_2/r_1)^3}{M_2/M_1}}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Apply Kepler scaling",
                     "bodyLatex": (f"$\\dfrac{{T_2}}{{T_1}}=\\sqrt{{\\dfrac{{({rn}/{rd})^3}}{{{mn}/{md}}}}}"
                                   f" = {latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: T2/T1 = sqrt(rf^3/mf) = {ans}.",
            },
        }


class P05HeightForGFraction(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P05-JEE-009: height at which g
    becomes g/9 of its surface value)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "height_for_g_fraction"
    difficulty = "medium"; tags = ["gravitation", "variation-of-g"]

    def make(self, rng: SeededRNG):
        R = sp.Integer(rng.choice([2, 4, 8]))
        k = sp.Integer(rng.choice([4, 9, 16, 25, 36]))
        ans = sp.simplify(R * (sp.sqrt(k) - 1))
        values = p05_values(ans, [R * sp.sqrt(k), R * (k - 1), R * (sp.sqrt(k) + 1)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The acceleration due to gravity at a height $h$ above the surface of a "
                f"planet of radius $R={R}$ becomes $g/{k}$ of its surface value. "
                f"The height $h$ is (consistent units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("$g_h=g\\left(\\dfrac{R}{R+h}\\right)^2$; setting $g_h/g=1/k$ "
                                   "gives $R+h=R\\sqrt{k}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Solve for h",
                     "bodyLatex": (f"$\\left(\\dfrac{{{R}}}{{{R}+h}}\\right)^2=\\dfrac{{1}}{{{k}}} "
                                   f"\\Rightarrow h = {R}\\cdot({latex_expr(sp.sqrt(k))}-1) = {latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: h = R*(sqrt(k)-1) = {ans}.",
            },
        }


class P05KeplerPeriodScale(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025, P05-JEE-010: period of a satellite
    9 times closer than the Moon; also WBJEE 2024 SOLVED-141 distance-doubling
    scaling and JELET 2024 q059 two-satellite periods)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "kepler_period_scale"
    difficulty = "medium"; tags = ["gravitation", "kepler", "orbital-period"]

    def make(self, rng: SeededRNG):
        T1_i, rn, rd = rng.choice([
            (27, 1, 9), (8, 2, 1), (10, 4, 1), (27, 1, 27),
            (64, 1, 4), (5, 9, 1), (36, 1, 9), (7, 8, 1),
        ])
        T1 = sp.Integer(T1_i); rf = sp.Rational(rn, rd)
        ans = sp.simplify(T1 * rf ** sp.Rational(3, 2))
        values = p05_values(ans, [T1 * rf, T1 * sp.sqrt(rf), T1 * rf ** 2], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body in a circular orbit of radius $r_1$ has period "
                f"$T_1={T1}\\,\\text{{days}}$. Another body in a circular orbit with "
                f"$r_2/r_1={rn}/{rd}$ around the same centre has period"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Kepler's third law $T\\propto r^{3/2}$ gives "
                                   "$T_2=T_1\\left(\\dfrac{r_2}{r_1}\\right)^{3/2}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Apply Kepler scaling",
                     "bodyLatex": (f"$T_2 = {T1}\\cdot\\left(\\dfrac{{{rn}}}{{{rd}}}\\right)^{{3/2}} "
                                   f"= {latex_expr(ans)}\\,\\text{{days}}$.")},
                ],
                "verification_note": f"sympy: T2 = T1*rf^(3/2) = {ans}.",
            },
        }


class P05PeriodPercentIncrease(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025, P05-JEE-011: percentage increase
    in period when the orbit radius is increased by 3%)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "period_percent_increase"
    difficulty = "easy"; tags = ["gravitation", "kepler", "approximation"]

    def make(self, rng: SeededRNG):
        p = sp.Integer(rng.choice([2, 3, 4, 6, 8, 10, 12, 20]))
        ans = sp.simplify(sp.Rational(3, 2) * p)
        values = p05_values(ans, [p, 2 * p, p / 2], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A satellite is in a circular orbit of radius $R$. A second satellite "
                f"is launched into an orbit of radius ${p}\\%$ larger than $R$. The "
                f"time period of the second satellite is larger than the first one "
                f"approximately by"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Since $T\\propto R^{3/2}$, a small fractional increase "
                                   "$\\dfrac{\\Delta R}{R}$ raises $T$ by about "
                                   "$\\dfrac{3}{2}\\dfrac{\\Delta R}{R}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Approximate increase",
                     "bodyLatex": (f"$\\dfrac{{\\Delta T}}{{T}}\\times100 \\approx \\dfrac{{3}}{{2}}\\times{p} "
                                   f"= {latex_expr(ans)}\\%$.")},
                ],
                "verification_note": f"sympy: pct = 3p/2 = {ans}.",
            },
        }


class P05EscapeEnergyInfinity(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025, P05-JEE-013: kinetic energy needed
    to project a body from the surface to infinity is mgR, not mgR/2; also
    the KE part of JEE Main 2026, P05-JEE-002, fall from infinity)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "escape_energy_infinity"
    difficulty = "easy"; tags = ["gravitation", "potential-energy", "escape-velocity"]

    def make(self, rng: SeededRNG):
        m_i, g_i, R_i = rng.choice([(2, 10, 5), (1, 10, 8), (5, 4, 10), (3, 10, 6), (2, 5, 12), (4, 10, 3)])
        m = sp.Integer(m_i); g = sp.Integer(g_i); R = sp.Integer(R_i)
        ans = sp.simplify(m * g * R)
        values = p05_values(ans, [ans / 2, ans / 4, 2 * ans], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The kinetic energy needed to project a body of mass $m={m}$ from the "
                f"surface of a planet (radius $R={R}$, surface gravity $g={g}$) to "
                f"infinity, arriving there with zero speed, is (consistent units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("$U(\\infty)=0$ and $U(R)=-mgR$, so the energy to supply is "
                                   "$\\Delta U=mgR$, half of it being the common slip."),
                "steps": [
                    {"stepNumber": 1, "title": "Energy to infinity",
                     "bodyLatex": (f"$KE = U(\\infty)-U(R) = 0-(-{m}\\cdot{g}\\cdot{R}) "
                                   f"= {latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: KE = m*g*R = {ans}.",
            },
        }


class P05OrbitalAngularMomentum(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025, P05-JEE-015: angular momentum of a
    satellite in a circular orbit; also JELET 2026 Q45, L ∝ R^{1/2} for a
    circular orbit, and the areal-velocity constant of JEE-014)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "orbital_angular_momentum"
    difficulty = "medium"; tags = ["gravitation", "angular-momentum", "orbit"]

    def make(self, rng: SeededRNG):
        GM_i, m_i, r_i = rng.choice([(100, 2, 1), (400, 3, 1), (25, 4, 16), (121, 2, 4), (9, 5, 25), (100, 1, 4)])
        GM = sp.Integer(GM_i); m = sp.Integer(m_i); r = sp.Integer(r_i)
        ans = sp.simplify(m * sp.sqrt(GM * r))
        values = p05_values(ans, [m * sp.sqrt(GM / r), m * GM * r, ans / 2], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A satellite of mass $m={m}$ revolves in a circular orbit of radius "
                f"$r={r}$ around a planet with $GM={GM}$. Its angular momentum is "
                f"(consistent units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Orbital speed $v=\\sqrt{GM/r}$ gives angular momentum "
                                   "$L=mvr=m\\sqrt{GMr}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Angular momentum",
                     "bodyLatex": (f"$L = {m}\\cdot\\sqrt{{{GM}\\cdot{r}}} "
                                   f"= {latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: L = m*sqrt(GM*r) = {ans}.",
            },
        }


class P05GScaleMassRadius(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025, P05-JEE-016: surface g when the
    planet's diameter is reduced with mass unchanged)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "g_scale_mass_radius"
    difficulty = "easy"; tags = ["gravitation", "variation-of-g"]

    def make(self, rng: SeededRNG):
        g_i, mn, md, rn, rd = rng.choice([
            (10, 1, 1, 1, 3), (8, 4, 1, 1, 2), (12, 1, 2, 1, 2),
            (10, 2, 1, 1, 4), (6, 3, 1, 1, 3), (5, 9, 4, 3, 2),
        ])
        g = sp.Integer(g_i); mf = sp.Rational(mn, md); rf = sp.Rational(rn, rd)
        ans = sp.simplify(g * mf / rf ** 2)
        values = p05_values(ans, [g * mf / rf, g / rf ** 2, g * mf], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A planet has surface gravity $g_1={g}$. A second planet has "
                f"$M_2/M_1={mn}/{md}$ and $R_2/R_1={rn}/{rd}$ relative to the first. "
                f"Its surface gravity is (consistent units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Since $g=GM/R^2$, the ratio is "
                                   "$\\dfrac{g_2}{g_1}=\\dfrac{M_2/M_1}{(R_2/R_1)^2}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Scale g",
                     "bodyLatex": (f"$g_2 = {g}\\cdot\\dfrac{{{mn}/{md}}}{{({rn}/{rd})^2}} "
                                   f"= {latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: g2 = g*mf/rf^2 = {ans}.",
            },
        }


class P05SatelliteKeGR(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025, P05-JEE-017: kinetic energy of a
    satellite in a low orbit, KE = GMm/2r with GM = gR²)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "satellite_ke_gR"
    difficulty = "medium"; tags = ["gravitation", "satellite-energy"]

    def make(self, rng: SeededRNG):
        m_i, g_i, R_i, r_i = rng.choice([
            (2, 10, 8, 16), (1, 10, 10, 10), (4, 5, 6, 12), (10, 10, 4, 8), (2, 20, 5, 10), (3, 10, 12, 8),
        ])
        m = sp.Integer(m_i); g = sp.Integer(g_i); R = sp.Integer(R_i); r = sp.Integer(r_i)
        ans = sp.simplify(m * g * R ** 2 / (2 * r))
        values = p05_values(ans, [m * g * R ** 2 / r, m * g * R, ans / 2], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A satellite of mass $m={m}$ is in a circular orbit of radius "
                f"$r={r}$ around a planet of radius $R={R}$ with surface gravity "
                f"$g={g}$. Its kinetic energy is (consistent units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("In a circular orbit $KE=\\dfrac{GMm}{2r}$ and $GM=gR^2$, "
                                   "so $KE=\\dfrac{mgR^2}{2r}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Kinetic energy",
                     "bodyLatex": (f"$KE = \\dfrac{{{m}\\cdot{g}\\cdot{R}^2}}{{2\\cdot{r}}} "
                                   f"= {latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: KE = m*g*R^2/(2r) = {ans}.",
            },
        }


class P05CollapseTimeScale(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025, P05-JEE-018: collision time of
    three identical spheres released from an equilateral triangle, scaled
    by side length and mass)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "collapse_time_scale"
    difficulty = "hard"; tags = ["gravitation", "scaling", "dimensions"]

    def make(self, rng: SeededRNG):
        t1_i, an, ad, mn, md = rng.choice([
            (4, 2, 1, 2, 1), (6, 4, 1, 1, 1), (10, 1, 1, 2, 1), (8, 9, 1, 1, 1),
            (5, 4, 1, 4, 1), (4, 1, 8, 1, 2), (12, 1, 4, 1, 4),
        ])
        t1 = sp.Integer(t1_i); af = sp.Rational(an, ad); mf = sp.Rational(mn, md)
        ans = sp.simplify(t1 * sp.sqrt(af ** 3 / mf))
        values = p05_values(ans, [t1 * af ** sp.Rational(3, 2), t1 * af / sp.sqrt(mf), t1], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Three identical spheres of mass $m$ at the vertices of an equilateral "
                f"triangle of side $a$ are released from rest and collide after "
                f"$t_1={t1}\\,\\text{{s}}$. If the side becomes $a_2/a_1={an}/{ad}$ times "
                f"and each mass becomes $m_2/m_1={mn}/{md}$ times, the collision time is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("By dimensional homogeneity $t\\propto\\sqrt{\\dfrac{a^3}{Gm}}$, "
                                   "so $\\dfrac{t_2}{t_1}=\\sqrt{\\dfrac{(a_2/a_1)^3}{m_2/m_1}}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Scale the time",
                     "bodyLatex": (f"$t_2 = {t1}\\cdot\\sqrt{{\\dfrac{{({an}/{ad})^3}}{{{mn}/{md}}}}} "
                                   f"= {latex_expr(ans)}\\,\\text{{s}}$.")},
                ],
                "verification_note": f"sympy: t2 = t1*sqrt(af^3/mf) = {ans}.",
            },
        }


class P05EscapeSpeedAtHeight(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025, P05-JEE-019: minimum projection
    speed from a height of 3R so the body does not return)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "escape_speed_at_height"
    difficulty = "medium"; tags = ["gravitation", "escape-velocity"]

    def make(self, rng: SeededRNG):
        g_i, R_i, n_i = rng.choice([
            (10, 10, 1), (20, 5, 1), (10, 40, 3), (5, 20, 4),
            (10, 90, 8), (40, 10, 3), (9, 25, 1), (7, 14, 6),
        ])
        g = sp.Integer(g_i); R = sp.Integer(R_i); n = sp.Integer(n_i)
        ans = sp.simplify(sp.sqrt(2 * g * R / (n + 1)))
        values = p05_values(ans, [sp.sqrt(g * R), sp.sqrt(2 * g * R), sp.sqrt(2 * g * R / n) if n > 0 else ans], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"An object is kept at rest at a height $h={n}R$ above the surface of a "
                f"planet of radius $R={R}$ with surface gravity $g={g}$. The minimum "
                f"speed with which it must be projected so that it does not return "
                f"to the planet is (consistent units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Escape from radius $R+h$ needs $v=\\sqrt{\\dfrac{2GM}{R+h}}$ "
                                   "with $GM=gR^2$."),
                "steps": [
                    {"stepNumber": 1, "title": "Escape speed at height",
                     "bodyLatex": (f"$v = \\sqrt{{\\dfrac{{2\\cdot{g}\\cdot{R}^2}}{{{R}+{n}\\cdot{R}}}}} "
                                   f"= {latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: v = sqrt(2*g*R/(n+1)) = {ans}.",
            },
        }


class P05OrbitalAngularMomentumRatio(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025, P05-JEE-020: angular-momentum
    ratio of two planets of different masses in circular orbits of
    different radii around a common star)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "orbital_angular_momentum_ratio"
    difficulty = "medium"; tags = ["gravitation", "angular-momentum", "orbit"]

    def make(self, rng: SeededRNG):
        mn, md, rn, rd = rng.choice([
            (4, 1, 2, 1), (2, 1, 2, 1), (3, 1, 9, 1), (1, 2, 4, 1),
            (5, 1, 1, 4), (2, 3, 3, 1), (8, 1, 1, 2),
        ])
        mf = sp.Rational(mn, md); rf = sp.Rational(rn, rd)
        ans = sp.simplify(mf * sp.sqrt(rf))
        values = p05_values(ans, [mf * rf, sp.sqrt(mf * rf), mf], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Two planets A and B move in circular orbits around a common star. "
                f"Planet B is $m_B/m_A={mn}/{md}$ times as massive as planet A, and "
                f"its orbit radius is $r_B/r_A={rn}/{rd}$ times. The ratio "
                f"$L_B/L_A$ of their angular momenta is closest to (the exact value)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("For a circular orbit $L=m\\sqrt{GMr}$, so "
                                   "$\\dfrac{L_B}{L_A}=\\dfrac{m_B}{m_A}\\sqrt{\\dfrac{r_B}{r_A}}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Angular momentum ratio",
                     "bodyLatex": (f"$\\dfrac{{L_B}}{{L_A}} = \\dfrac{{{mn}}}{{{md}}}\\cdot\\sqrt{{\\dfrac{{{rn}}}{{{rd}}}}} "
                                   f"= {latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: Lratio = mf*sqrt(rf) = {ans}.",
            },
        }


class P05ModifiedForcePeriodExponent(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2024, P05-JEE-021: period scaling when
    the force of attraction is proportional to R^{-3/2})."""

    unit_id = "P05"; subject_id = "PHYS"; template = "modified_force_period_exponent"
    difficulty = "hard"; tags = ["gravitation", "kepler", "scaling"]

    def make(self, rng: SeededRNG):
        pn, pd = rng.choice([(3, 2), (1, 2), (5, 2), (1, 1), (2, 1), (7, 2)])
        p = sp.Rational(pn, pd)
        ans = sp.simplify(p + 1)
        values = p05_values(ans, [p + sp.Rational(1, 2), 2 - p if p < 2 else p - 1, p], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A light planet revolves around a massive star in a circular orbit of "
                f"radius $R$. If the force of attraction between them is proportional "
                f"to $R^{{-{pn}/{pd}}}$, then $T^2\\propto R^{{q}}$ where the exponent "
                f"$q$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Centripetal balance $\\dfrac{mv^2}{R}\\propto R^{{-p}}$ with "
                                   "$v=2\\pi R/T$ gives $T^2\\propto R^{{p+1}}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Exponent",
                     "bodyLatex": (f"$\\dfrac{{4\\pi^2 R^2}}{{T^2}}\\propto R^{{-{pn}/{pd}}} "
                                   f"\\Rightarrow T^2\\propto R^{{{latex_expr(ans)}}}$.")},
                ],
                "verification_note": f"sympy: q = p+1 = {ans}.",
            },
        }


class P05SecondsPendulumHeight(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2024, P05-JEE-022: length of a seconds
    pendulum at a height 2R, with surface g = π²)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "seconds_pendulum_height"
    difficulty = "hard"; tags = ["gravitation", "variation-of-g", "pendulum"]

    def make(self, rng: SeededRNG):
        k_i, n_i = rng.choice([(9, 2), (4, 1), (36, 2), (25, 4), (8, 1), (27, 2), (16, 3), (2, 1)])
        k = sp.Integer(k_i); n = sp.Integer(n_i)
        ans = sp.simplify(sp.Rational(k_i, (n_i + 1) ** 2))
        values = p05_values(ans, [sp.Rational(k_i, n_i + 1), sp.Rational(k_i, (n_i + 1) ** 2) * 4, sp.Integer(k_i)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The surface gravity of a planet is $g={k}\\pi^2\\,\\text{{m/s}}^2$ and its "
                f"radius is $R$. The length, in metres, of a seconds pendulum "
                f"(period $2\\,\\text{{s}}$) placed at a height $h={n}R$ above the surface is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("A seconds pendulum has $2=2\\pi\\sqrt{l/g_h}$, so $l=g_h/\\pi^2$ "
                                   "with $g_h=g/(1+h/R)^2$."),
                "steps": [
                    {"stepNumber": 1, "title": "Length at height",
                     "bodyLatex": (f"$l = \\dfrac{{{k}\\pi^2}}{{{latex_expr((n + 1) ** 2)}\\pi^2}} "
                                   f"= {latex_expr(ans)}\\,\\text{{m}}$.")},
                ],
                "verification_note": f"sympy: l = k/(n+1)^2 = {ans}.",
            },
        }


class P05GAtHeightFraction(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE 2023, WBJEE-SOLVED-004: value of g at a
    height equal to Earth's radius)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "g_at_height_fraction"
    difficulty = "easy"; tags = ["gravitation", "variation-of-g"]

    def make(self, rng: SeededRNG):
        g_i, n_i = rng.choice([(40, 1), (80, 1), (90, 2), (20, 3), (50, 4), (72, 2), (100, 1), (45, 2)])
        g = sp.Integer(g_i); n = sp.Integer(n_i)
        ans = sp.simplify(sp.Rational(g_i, (n_i + 1) ** 2))
        values = p05_values(ans, [sp.Rational(g_i, n_i + 1), g, ans / 2], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The surface value of $g$ on a planet is ${g}\\,\\text{{m/s}}^2$. The value "
                f"of $g$ at a height $h={n}R$ above the surface (radius $R$) is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("$g_h=g\\left(\\dfrac{R}{R+h}\\right)^2$; the reduction factor "
                                   "is $1/(1+h/R)^2$."),
                "steps": [
                    {"stepNumber": 1, "title": "Gravity at height",
                     "bodyLatex": (f"$g_h = \\dfrac{{{g}}}{{{latex_expr((n + 1) ** 2)}}} "
                                   f"= {latex_expr(ans)}\\,\\text{{m/s}}^2$.")},
                ],
                "verification_note": f"sympy: gh = g/(n+1)^2 = {ans}.",
            },
        }


class P05WeightOnPlanet(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE 2022, WBJEE-SOLVED-273: weight of a body
    on a planet where g is a fraction of Earth's g)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "weight_on_planet"
    difficulty = "easy"; tags = ["gravitation", "weight"]

    def make(self, rng: SeededRNG):
        W_i, gn, gd = rng.choice([(600, 6, 1), (480, 4, 1), (900, 5, 1), (250, 5, 2), (640, 8, 1), (350, 7, 2)])
        W = sp.Integer(W_i); gf = sp.Rational(gd, gn)
        ans = sp.simplify(W * gf)
        values = p05_values(ans, [sp.Integer(W_i), W * gf ** 2, ans * 2], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The weight of a body is $W={W}\\,\\text{{N}}$ on Earth. On a planet where "
                f"$g_{{\\text{{p}}}}/g_{{\\text{{e}}}}={gd}/{gn}$, its weight is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Weight is $W=mg$ with the same $m$, so weight scales "
                                   "with $g$."),
                "steps": [
                    {"stepNumber": 1, "title": "Scale the weight",
                     "bodyLatex": (f"$W_{{\\text{{p}}}} = {W}\\cdot\\dfrac{{{gd}}}{{{gn}}} "
                                   f"= {latex_expr(ans)}\\,\\text{{N}}$.")},
                ],
                "verification_note": f"sympy: Wp = W*gf = {ans}.",
            },
        }


class P05OrbitalSpeedSurface(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE 2020, WBJEE-SOLVED-095: orbital velocity
    of a satellite at Earth's surface, √gR with g = 10, R = 6400 km)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "orbital_speed_surface"
    difficulty = "medium"; tags = ["gravitation", "orbital-velocity"]

    def make(self, rng: SeededRNG):
        g_i, Rkm_i = rng.choice([
            (10, 6400), (16, 4000), (25, 2560), (10, 14400),
            (36, 4000), (10, 3600), (9, 4000), (4, 9000),
        ])
        g = sp.Integer(g_i); Rkm = sp.Integer(Rkm_i)
        ans = sp.simplify(sp.sqrt(g * Rkm * 1000) / 1000)
        assert ans.is_integer
        values = p05_values(ans, [sp.sqrt(2 * g * Rkm * 1000) / 1000, ans / 2, ans * 2], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The orbital velocity of a satellite just above Earth's surface "
                f"($g={g}\\,\\text{{m/s}}^2$, radius of earth $R={Rkm}\\,\\text{{km}}$), in km/s, is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Near-surface orbital speed is $v_0=\\sqrt{gR}$ with $R$ in metres."),
                "steps": [
                    {"stepNumber": 1, "title": "Surface orbital speed",
                     "bodyLatex": (f"$v_0 = \\sqrt{{{g}\\cdot{Rkm}\\times10^3}} "
                                   f"= {latex_expr(ans * 1000)}\\,\\text{{m/s}} = {latex_expr(ans)}\\,\\text{{km/s}}$.")},
                ],
                "verification_note": f"sympy: v0(km/s) = sqrt(g*R*1000)/1000 = {ans}.",
            },
        }


class P05NearSurfacePeriod(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P05-JEE-006: period of a satellite
    very close to Earth's surface, T = 2π√(R/g))."""

    unit_id = "P05"; subject_id = "PHYS"; template = "near_surface_period"
    difficulty = "medium"; tags = ["gravitation", "orbital-period"]

    def make(self, rng: SeededRNG):
        R_i, g_i = rng.choice([(1600, 100), (3600, 100), (10, 10), (40, 10), (90, 10), (6400, 10), (2500, 100)])
        R = sp.Integer(R_i); g = sp.Integer(g_i)
        ans = sp.simplify(2 * sp.pi * sp.sqrt(R / g))
        values = p05_values(ans, [2 * sp.pi * sp.sqrt(R / (2 * g)), sp.pi * sp.sqrt(R / g), ans / 2], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A satellite moves in a circular orbit very close to the surface of a "
                f"planet of radius $R={R}$ with surface gravity $g={g}$ (consistent "
                f"units). Its time period is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("For a near-surface orbit $T=2\\pi\\sqrt{\\dfrac{R}{g}}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Near-surface period",
                     "bodyLatex": (f"$T = 2\\pi\\sqrt{{\\dfrac{{{R}}}{{{g}}}}} "
                                   f"= {latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: T = 2*pi*sqrt(R/g) = {ans}.",
            },
        }


class P05DensityPeriodRatio(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE 2023 PC Q32: equal 90-minute low-altitude
    periods around Earth and Moon imply equal densities, via
    T = √(3π/(Gρ)) for a near-surface orbit)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "density_period_ratio"
    difficulty = "medium"; tags = ["gravitation", "density", "orbital-period"]

    def make(self, rng: SeededRNG):
        T1_i, T2_i = rng.choice([(90, 90), (12, 6), (8, 4), (9, 3), (10, 5), (7, 14), (16, 8)])
        T1 = sp.Integer(T1_i); T2 = sp.Integer(T2_i)
        ans = sp.simplify((T1 / T2) ** 2)
        values = p05_values(ans, [T2 / T1, (T1 / T2), ans / 2], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Low-altitude (near-surface) satellites around planet 1 and planet 2 "
                f"have periods $T_1={T1}$ and $T_2={T2}$ (same time units). The ratio "
                f"$\\rho_2/\\rho_1$ of their mean densities is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("A near-surface period obeys $T=\\sqrt{\\dfrac{3\\pi}{G\\rho}}$, "
                                   "so $\\rho\\propto 1/T^2$."),
                "steps": [
                    {"stepNumber": 1, "title": "Density ratio",
                     "bodyLatex": (f"$\\dfrac{{\\rho_2}}{{\\rho_1}} = \\left(\\dfrac{{{T1}}}{{{T2}}}\\right)^2 "
                                   f"= {latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: rho2/rho1 = (T1/T2)^2 = {ans}.",
            },
        }


class P05SatelliteEnergyRelation(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2025 q049 and WBJEE 2026 PC Q2: potential
    energy of a satellite whose total energy is E0 is 2E0)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "satellite_energy_relation"
    difficulty = "easy"; tags = ["gravitation", "satellite-energy"]

    def make(self, rng: SeededRNG):
        E0 = sp.Integer(rng.choice([-10, -20, -50, -100, -8, -60]))
        ans = sp.simplify(2 * E0)
        values = p05_values(ans, [E0, -E0, E0 / 2])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"An artificial satellite moving in a circular orbit around the earth "
                f"has a total energy (kinetic + potential energy) of "
                f"$E_0={E0}$ (consistent units). Its potential energy is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("In a circular orbit $KE=-E$ and $U=2E$, so a total energy "
                                   "$E_0$ means $U=2E_0$."),
                "steps": [
                    {"stepNumber": 1, "title": "Potential energy",
                     "bodyLatex": (f"$U = 2E_0 = 2\\cdot({E0}) = {latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: U = 2*E0 = {ans}.",
            },
        }


class P05PerihelionSpeedRatio(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2025 q068: constants of an elliptical
    orbit, via angular-momentum conservation v_p r_p = v_a r_a)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "perihelion_speed_ratio"
    difficulty = "medium"; tags = ["gravitation", "kepler", "angular-momentum"]

    def make(self, rng: SeededRNG):
        rp_i, ra_i, vp_i = rng.choice([(2, 4, 20), (3, 6, 12), (5, 10, 30), (4, 12, 24), (1, 3, 18), (6, 10, 25)])
        rp = sp.Integer(rp_i); ra = sp.Integer(ra_i); vp = sp.Integer(vp_i)
        ans = sp.simplify(vp * rp / ra)
        values = p05_values(ans, [vp * ra / rp, vp, ans / 2], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A planet revolving around the Sun in an elliptical orbit has perihelion "
                f"distance $r_p={rp}$ with speed $v_p={vp}$ (consistent units). At "
                f"aphelion, at distance $r_a={ra}$, its speed is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Angular momentum about the Sun is conserved: "
                                   "$v_p r_p=v_a r_a$ (Kepler's second law)."),
                "steps": [
                    {"stepNumber": 1, "title": "Aphelion speed",
                     "bodyLatex": (f"$v_a = \\dfrac{{v_p r_p}}{{r_a}} = \\dfrac{{{vp}\\cdot{rp}}}{{{ra}}} "
                                   f"= {latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: va = vp*rp/ra = {ans}.",
            },
        }


class P05TwoMassPotential(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2022 q049: gravitational potential of two
    identical masses placed at y = a and y = -a, as a function of position;
    here asked numerically on the perpendicular axis)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "two_mass_potential"
    difficulty = "hard"; tags = ["gravitation", "potential"]

    def make(self, rng: SeededRNG):
        GM_i, a_i, x_i = rng.choice([(5, 3, 4), (10, 6, 8), (15, 5, 12), (7, 8, 6), (9, 12, 5), (4, 3, 4)])
        GM = sp.Integer(GM_i); a = sp.Integer(a_i); x = sp.Integer(x_i)
        ans = sp.simplify(-2 * GM / sp.sqrt(x ** 2 + a ** 2))
        values = p05_values(ans, [-2 * GM / a, -GM / sp.sqrt(x ** 2 + a ** 2), -2 * GM / x])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Two identical point masses $M$ are placed on the $y$-axis at "
                f"$y=+a$ and $y=-a$ with $a={a}$ (consistent units, $GM={GM}$). The "
                f"gravitational potential at a point on the $x$-axis at distance "
                f"$x={x}$ from the origin is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Each mass is at distance $\\sqrt{x^2+a^2}$ from the point, "
                                   "so potentials add: $V=-\\dfrac{2GM}{\\sqrt{x^2+a^2}}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Add the potentials",
                     "bodyLatex": (f"$V = \\dfrac{{{-2}\\cdot{GM}}}{{\\sqrt{{{x}^2+{a}^2}}}} "
                                   f"= {latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: V = -2*GM/sqrt(x^2+a^2) = {ans}.",
            },
        }


class P05RotationWeightlessnessOmega(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2026 Q44: angular speed of Earth's
    rotation for weightlessness at the equator, ω = √(g/R))."""

    unit_id = "P05"; subject_id = "PHYS"; template = "rotation_weightlessness_omega"
    difficulty = "medium"; tags = ["gravitation", "rotation", "variation-of-g"]

    def make(self, rng: SeededRNG):
        g_i, R_i = rng.choice([(10, 10), (40, 10), (90, 10), (10, 40), (5, 20), (36, 4), (2, 8), (25, 100)])
        g = sp.Integer(g_i); R = sp.Integer(R_i)
        ans = sp.simplify(sp.sqrt(g / R))
        values = p05_values(ans, [sp.sqrt(R / g), g / R, 2 * ans], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A planet has radius $R={R}$ and surface gravity $g={g}$ (consistent "
                f"units). The planet rotates about its axis so that a body on its "
                f"equator is just weightless. The angular speed of rotation is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Weightlessness at the equator needs the centripetal "
                                   "acceleration $\\omega^2R$ to equal $g$."),
                "steps": [
                    {"stepNumber": 1, "title": "Weightlessness condition",
                     "bodyLatex": (f"$\\omega^2\\cdot{R}={g}\\Rightarrow\\omega="
                                   f"\\sqrt{{{latex_expr(g / R)}}}={latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: omega = sqrt(g/R) = {ans}.",
            },
        }


class P05GDepthValue(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P05-JEE-004: the depth part of
    that item asks for g at a small depth, via g_d = g(1 - d/R))."""

    unit_id = "P05"; subject_id = "PHYS"; template = "g_depth_value"
    difficulty = "easy"; tags = ["gravitation", "variation-of-g"]

    def make(self, rng: SeededRNG):
        g_i, R_i, d_i = rng.choice([
            (10, 6400, 1600), (10, 6400, 3200), (9, 3000, 1000), (12, 6000, 1500),
            (8, 4000, 1000), (20, 8000, 2000), (7, 7000, 3500),
        ])
        g = sp.Integer(g_i); R = sp.Integer(R_i); d = sp.Integer(d_i)
        ans = sp.simplify(g * (1 - d / R))
        values = p05_values(ans, [g * (1 - 2 * d / R), g, g * (1 + d / R)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The surface gravity of a planet of radius $R={R}$ is $g={g}$. "
                f"The value of $g$ at a depth $d={d}$ below the surface is "
                f"(consistent units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Inside a uniform-density planet "
                                   "$g_d=g\\left(1-\\dfrac{d}{R}\\right)$."),
                "steps": [
                    {"stepNumber": 1, "title": "Gravity at depth",
                     "bodyLatex": (f"$g_d={g}\\left(1-\\dfrac{{{d}}}{{{R}}}\\right)"
                                   f"={latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: gd = g*(1-d/R) = {ans}.",
            },
        }


class P05RelativeAngularVelocity(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2024 q059: relative angular velocity of
    two satellites with periods 1 h and 8 h)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "relative_angular_velocity"
    difficulty = "medium"; tags = ["gravitation", "angular-velocity", "orbit"]

    def make(self, rng: SeededRNG):
        T1_i, T2_i = rng.choice([(1, 8), (2, 4), (1, 4), (3, 6), (2, 8), (1, 2), (4, 8)])
        T1 = sp.Integer(T1_i); T2 = sp.Integer(T2_i)
        ans = sp.simplify(2 * sp.pi * abs(1 / T1 - 1 / T2))
        values = p05_values(ans, [2 * sp.pi / T1, 2 * sp.pi / T2, 2 * sp.pi * (1 / T1 + 1 / T2)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Two satellites move in circular orbits around the earth with "
                f"time periods $T_1={T1}\\,\\text{{h}}$ and $T_2={T2}\\,\\text{{h}}$. "
                f"Their relative angular velocity is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Angular speed is $\\omega=2\\pi/T$; the relative angular "
                                   "velocity is $|\\omega_1-\\omega_2|$."),
                "steps": [
                    {"stepNumber": 1, "title": "Relative angular velocity",
                     "bodyLatex": (f"$\\omega_{{\\text{{rel}}}}=2\\pi\\left|\\dfrac{{1}}{{{T1}}}-\\dfrac{{1}}{{{T2}}}\\right|"
                                   f"={latex_expr(ans)}\\,\\text{{rad/h}}$.")},
                ],
                "verification_note": f"sympy: wrel = 2*pi*|1/T1-1/T2| = {ans}.",
            },
        }


class P05HeightForGPercentChange(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2024 q058: height at which g differs
    from its surface value by about 2%)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "height_for_g_percent_change"
    difficulty = "medium"; tags = ["gravitation", "variation-of-g", "approximation"]

    def make(self, rng: SeededRNG):
        R_i, p_i = rng.choice([(6400, 2), (6400, 4), (8000, 5), (10000, 2), (5000, 8), (6400, 1), (7200, 3)])
        R = sp.Integer(R_i); p = sp.Integer(p_i)
        ans = sp.simplify(p * R / 200)
        values = p05_values(ans, [p * R / 100, p * R / 400, p * R / 50], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The value of $g$ decreases by about ${p}\\%$ at a height $h$ above "
                f"the surface of a planet of radius $R={R}\\,\\text{{km}}$. The height "
                f"$h$, approximately, is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("For small heights $g_h\\approx g(1-2h/R)$, so a fall of "
                                   "$p\\%$ needs $h=pR/200$."),
                "steps": [
                    {"stepNumber": 1, "title": "Height for the fall",
                     "bodyLatex": (f"$\\dfrac{{2h}}{{{R}}}\\approx\\dfrac{{{p}}}{{100}}\\Rightarrow "
                                   f"h\\approx{latex_expr(ans)}\\,\\text{{km}}$.")},
                ],
                "verification_note": f"sympy: h = p*R/200 = {ans}.",
            },
        }


class P05BindingEnergySatellite(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025, P05-JEE-013 family: total energy
    of a circular-orbit satellite is -GMm/2r, so freeing it needs GMm/2r)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "binding_energy_satellite"
    difficulty = "medium"; tags = ["gravitation", "satellite-energy"]

    def make(self, rng: SeededRNG):
        GM_i, m_i, r_i = rng.choice([
            (800, 2, 4), (600, 5, 10), (1200, 1, 6), (400, 10, 5),
            (900, 4, 9), (500, 6, 10), (1000, 3, 5),
        ])
        GM = sp.Integer(GM_i); m = sp.Integer(m_i); r = sp.Integer(r_i)
        ans = sp.simplify(GM * m / (2 * r))
        values = p05_values(ans, [2 * ans, ans / 2, 3 * ans], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A satellite of mass $m={m}$ moves in a circular orbit of radius "
                f"$r={r}$ around a planet with $GM={GM}$ (consistent units). The "
                f"energy required to free the satellite from its orbit, taking it "
                f"to infinity at rest, is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Total energy in a circular orbit is "
                                   "$E=-\\dfrac{GMm}{2r}$; freeing the satellite needs $|E|$."),
                "steps": [
                    {"stepNumber": 1, "title": "Binding energy",
                     "bodyLatex": (f"$E_{{\\text{{req}}}}={latex_expr(GM)}\\cdot{latex_expr(m)}"
                                   f"\\dfrac{{1}}{{2\\cdot{latex_expr(r)}}}={latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: E = GM*m/(2r) = {ans}.",
            },
        }


class P05OrbitalSpeedAtHeight(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE 2020, WBJEE-SOLVED-095: orbital velocity
    of a satellite, here at a general orbital radius via v = √(GM/r))."""

    unit_id = "P05"; subject_id = "PHYS"; template = "orbital_speed_at_height"
    difficulty = "easy"; tags = ["gravitation", "orbital-velocity"]

    def make(self, rng: SeededRNG):
        GM_i, r_i = rng.choice([
            (1800, 2), (800, 8), (2450, 2), (450, 2),
            (7200, 8), (125, 5), (980, 20), (200, 2),
        ])
        GM = sp.Integer(GM_i); r = sp.Integer(r_i)
        ans = sp.simplify(sp.sqrt(GM / r))
        values = p05_values(ans, [sp.sqrt(2 * GM / r), ans / 2, 2 * ans], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A satellite moves in a circular orbit of radius $r={r}$ around a "
                f"planet with $GM={GM}$ (consistent units). Its orbital speed is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Circular-orbit speed follows from "
                                   "$\\dfrac{mv^2}{r}=\\dfrac{GMm}{r^2}$, giving $v=\\sqrt{GM/r}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Orbital speed",
                     "bodyLatex": (f"$v=\\sqrt{{\\dfrac{{{GM}}}{{{r}}}}}={latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: v = sqrt(GM/r) = {ans}.",
            },
        }


class P05WorkInfinityCentre(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2026 Q64: work done in bringing a mass
    from infinity to the centre of the earth; the centre potential of a
    uniform sphere is -3GM/2R, so an external agent gains 3mgR/2)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "work_infinity_centre"
    difficulty = "hard"; tags = ["gravitation", "potential", "work"]

    def make(self, rng: SeededRNG):
        m_i, g_i, R_i = rng.choice([(2, 10, 4), (1, 10, 6), (4, 5, 8), (2, 5, 3), (3, 10, 9), (5, 4, 10)])
        m = sp.Integer(m_i); g = sp.Integer(g_i); R = sp.Integer(R_i)
        ans = sp.simplify(-3 * m * g * R / 2)
        values = p05_values(ans, [-m * g * R, -m * g * R / 2, 3 * m * g * R / 2])
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A mass $m={m}$ is brought slowly from infinity to the centre of a "
                f"uniform planet of radius $R={R}$ with surface gravity $g={g}$. "
                f"The work done by the external agent is (consistent units)"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Inside a uniform sphere the centre potential is "
                                   "$V_c=-\\dfrac{3GM}{2R}=-\\dfrac{3gR}{2}$; work by a slow "
                                   "external agent is $mV_c$."),
                "steps": [
                    {"stepNumber": 1, "title": "Work to the centre",
                     "bodyLatex": (f"$W=mV_c=-\\dfrac{{3\\cdot{m}\\cdot{g}\\cdot{R}}}{{2}}"
                                   f"={latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: W = -3*m*g*R/2 = {ans}.",
            },
        }


class P05EscapeOrderingDensity(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2022 q064: two same-density planets with
    different radii, escape velocities ordered via v_e ∝ R)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "escape_velocity_density_ordering"
    difficulty = "medium"; tags = ["gravitation", "escape-velocity", "density"]

    def make(self, rng: SeededRNG):
        v1_i, R1_i, R2_i = rng.choice([
            (10, 1, 2), (8, 2, 1), (12, 3, 1), (10, 2, 5),
            (15, 4, 1), (9, 1, 3), (20, 5, 2),
        ])
        v1 = sp.Integer(v1_i); R1 = sp.Integer(R1_i); R2 = sp.Integer(R2_i)
        ans = sp.simplify(v1 * R2 / R1)
        values = p05_values(ans, [v1 * (R2 / R1) ** 2, v1 * sp.sqrt(R2 / R1), v1], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Two spherical planets $A$ and $B$ have the same mean density. "
                f"Planet $A$ has radius $R_A={R1}$ and escape velocity "
                f"$v_A={v1}$; planet $B$ has radius $R_B={R2}$ (consistent units). "
                f"The escape velocity from planet $B$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("For fixed density $M\\propto R^3$, so "
                                   "$v_e=\\sqrt{2GM/R}\\propto R$."),
                "steps": [
                    {"stepNumber": 1, "title": "Scale with radius",
                     "bodyLatex": (f"$v_B=v_A\\dfrac{{R_B}}{{R_A}}={v1}\\cdot\\dfrac{{{R2}}}{{{R1}}}"
                                   f"={latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: vB = v1*R2/R1 = {ans}.",
            },
        }


class P05TriangleRearrangementWork(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P05-JEE-007: work done in
    rearranging three masses from one equilateral triangle to a larger
    concentric one; system PE is -G(m1m2+m2m3+m3m1)/a)."""

    unit_id = "P05"; subject_id = "PHYS"; template = "triangle_rearrangement_work"
    difficulty = "hard"; tags = ["gravitation", "potential-energy", "system"]

    def make(self, rng: SeededRNG):
        G_i, m1_i, m2_i, m3_i, a1_i, a2_i = rng.choice([
            (1, 1, 2, 3, 2, 4), (2, 1, 1, 2, 1, 2), (3, 2, 2, 2, 3, 6),
            (1, 3, 1, 2, 2, 6), (5, 1, 2, 1, 4, 8), (2, 2, 3, 1, 5, 10),
            (1, 4, 1, 1, 3, 6),
        ])
        G = sp.Integer(G_i); m1 = sp.Integer(m1_i); m2 = sp.Integer(m2_i); m3 = sp.Integer(m3_i)
        a1 = sp.Integer(a1_i); a2 = sp.Integer(a2_i)
        S = m1 * m2 + m2 * m3 + m3 * m1
        ans = sp.simplify(G * S * (1 / a1 - 1 / a2))
        values = p05_values(ans, [G * S / a1, 2 * ans, ans / 2], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Three point masses $m_1={m1}$, $m_2={m2}$ and $m_3={m3}$ are "
                f"placed at the vertices of an equilateral triangle of side "
                f"$a_1={a1}$ (consistent units, $G={G}$). They are rearranged at "
                f"the vertices of an equilateral triangle of side $a_2={a2}$ "
                f"with the same centre. The work done in this process is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("The potential energy of the system is "
                                   "$U=-G\\dfrac{m_1m_2+m_2m_3+m_3m_1}{a}$; the work "
                                   "done is $\\Delta U$ between the configurations."),
                "steps": [
                    {"stepNumber": 1, "title": "Pair sum and energies",
                     "bodyLatex": (f"$S={m1}\\cdot{m2}+{m2}\\cdot{m3}+{m3}\\cdot{m1}={latex_expr(S)}$, "
                                   f"$U_1=-{G}\\cdot\\dfrac{{{latex_expr(S)}}}{{{a1}}}={latex_expr(sp.simplify(-G * S / a1))}$, "
                                   f"$U_2=-{G}\\cdot\\dfrac{{{latex_expr(S)}}}{{{a2}}}={latex_expr(sp.simplify(-G * S / a2))}$.")},
                    {"stepNumber": 2, "title": "Work done",
                     "bodyLatex": f"$W=U_2-U_1={latex_expr(ans)}$."},
                ],
                "verification_note": f"sympy: W = G*S*(1/a1-1/a2) = {ans}.",
            },
        }
