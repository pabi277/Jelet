"""P03 · Laws of Motion — SymPy-verified procedural generators.

Newton's laws (force from motion, impulse, tension, pulleys), friction
(vertical plate, pole slide, angle of friction, incline), collisions
(1D elastic, inelastic embedding, oblique, explosion), momentum and centre
of mass, rotation (moment of inertia, torque, rolling energy, angular
momentum), and index-mapped SHM (energy fraction, phase velocities, pendulum
period ratio). All answers are exact values derived with sympy; g = 10 m/s^2
wherever gravity is used.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr

G = sp.Integer(10)


def p03_values(ans, cands, positive=False):
    """[ans] + up to three distinct modelled slips; near-miss fill if needed.

    Same discipline as P02's helper: dedup by symbolic equality, drop
    zoo/non-real/non-positive slips when requested, truncate to exactly four.
    """
    out = [sp.nsimplify(sp.simplify(ans))]
    for v in cands:
        v = sp.nsimplify(sp.simplify(v))
        try:
            if positive and not bool(v > 0):
                continue
        except TypeError:      # zoo / nan / non-real slips are never options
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


class P03NetForce(BaseGenerator):
    unit_id = "P03"; subject_id = "PHYS"; template = "lnm_net_force"
    difficulty = "easy"; tags = ["laws-of-motion", "force"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([2, 3, 4, 5, 6]))
        a = sp.Integer(rng.choice([2, 3, 4, 5]))
        F = sp.simplify(m * a)
        values = [F, m + a, m + a + 1, F + 2]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [F, F + 1, F - 1, F + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body of mass $m={m}\\,\\text{{kg}}$ accelerates at $a={a}\\,\\text{{m/s}}^2$. "
                f"The net force $F$ acting on it is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Newton's second law: $F=ma$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply F = ma",
                     "bodyLatex": f"$F = {m}\\cdot{a} = {latex_expr(F)}\\,\\text{{N}}$."},
                ],
                "verification_note": f"sympy: F = m*a = {F}.",
            },
        }


class P03Acceleration(BaseGenerator):
    unit_id = "P03"; subject_id = "PHYS"; template = "lnm_acceleration"
    difficulty = "easy"; tags = ["laws-of-motion", "force"]

    def make(self, rng: SeededRNG):
        F = sp.Integer(rng.choice([10, 20, 30, 40, 50, 60]))
        m = sp.Integer(rng.choice([2, 4, 5]))
        a = sp.simplify(F / m)
        values = [a, F * m, F - m, a + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [a, a + 1, a - 1, a + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A net force $F={F}\\,\\text{{N}}$ acts on a body of mass $m={m}\\,\\text{{kg}}$. "
                f"The acceleration $a$ produced is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$a=\\dfrac{F}{m}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply a = F/m",
                     "bodyLatex": f"$a = \\frac{{{F}}}{{{m}}} = {latex_expr(a)}\\,\\text{{m/s}}^2$."},
                ],
                "verification_note": f"sympy: a = F/m = {a}.",
            },
        }


class P03Weight(BaseGenerator):
    unit_id = "P03"; subject_id = "PHYS"; template = "lnm_weight"
    difficulty = "easy"; tags = ["laws-of-motion", "gravity"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 11]))
        W = sp.simplify(m * G)
        values = [W, m, m * 5, W + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [W, W + 1, W - 1, W + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"The weight of a body of mass $m={m}\\,\\text{{kg}}$ with $g=10\\,\\text{{m/s}}^2$ is",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$W=mg$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply W = mg",
                     "bodyLatex": f"$W = {m}\\cdot 10 = {latex_expr(W)}\\,\\text{{N}}$."},
                ],
                "verification_note": f"sympy: W = m*g = {W}.",
            },
        }


class P03Friction(BaseGenerator):
    unit_id = "P03"; subject_id = "PHYS"; template = "lnm_friction"
    difficulty = "medium"; tags = ["laws-of-motion", "friction"]

    def make(self, rng: SeededRNG):
        mu = rng.choice([sp.Rational(1, 5), sp.Rational(3, 10), sp.Rational(2, 5), sp.Rational(1, 2)])
        m = sp.Integer(rng.choice([2, 4, 5, 6]))
        f = sp.simplify(mu * m * G)
        values = [f, mu * m, m * G, f + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [f, f + 1, f - 1, f + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body of mass $m={m}\\,\\text{{kg}}$ rests on a surface with coefficient of "
                f"friction $\\mu={float(mu)}$ and $g=10\\,\\text{{m/s}}^2$. The limiting friction $f$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$f=\\mu N=\\mu mg$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply f = μmg",
                     "bodyLatex": f"$f = {latex_expr(mu)}\\cdot{m}\\cdot 10 = {latex_expr(f)}\\,\\text{{N}}$."},
                ],
                "verification_note": f"sympy: f = mu*m*g = {f}.",
            },
        }


class P03ForceTimeIntegration(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P03-JEE-002: time-dependent
    force F(t) integrated to velocity and position)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "force_time_integration"
    difficulty = "medium"; tags = ["laws-of-motion", "force", "impulse"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([2, 3, 4, 6, 8, 9, 12]))
        F0 = sp.Integer(rng.choice([6, 12, 18, 24]))
        c = sp.Integer(rng.choice([4, 8, 12]))
        T = sp.Integer(rng.choice([2, 3, 4, 6]))
        # v(T) = (F0*T + c*T^2/2)/m — pools keep it integral.
        num = F0 * T + c * T**2 / 2
        v = sp.simplify(num / m)
        p = sp.simplify(F0 * T**2 / 2 + c * T**3 / 6) / m
        values = p03_values(v, [v * 2, num / m, F0 * T / m], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body of mass $m={m}\\,\\text{{kg}}$ starts from rest under the "
                f"time-dependent force $F(t)={F0}+{c}t\\,\\text{{N}}$ ($t$ in seconds). "
                f"The speed at $t={T}\\,\\text{{s}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Newton's second law with $F(t)$: "
                                   "$a(t)=F(t)/m$, then $v=\\int_0^T a\\,dt$."),
                "steps": [
                    {"stepNumber": 1, "title": "Integrate the force",
                     "bodyLatex": (f"$v = \\dfrac{{1}}{{m}}\\int_0^{T}({F0}+{c}t)\\,dt "
                                   f"= \\dfrac{{{F0}\\cdot{T} + {c}\\cdot{T}^2/2}}{{{m}}}$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$v = {latex_expr(v)}\\,\\text{{m/s}}$."},
                ],
                "verification_note": f"sympy: v = (F0*T + c*T^2/2)/m = {v} (position p={p}).",
            },
        }


class P03ImpulseMomentum(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET-2025 Q52 bullet-block impulse; JEE Main
    2026 momentum family, P03-JEE-022)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "impulse_momentum_change"
    difficulty = "easy"; tags = ["laws-of-motion", "impulse", "momentum"]

    def make(self, rng: SeededRNG):
        F = sp.Integer(rng.choice([10, 20, 30, 40, 50, 60]))
        t = sp.Integer(rng.choice([2, 3, 4, 5, 6]))
        m = sp.Integer(rng.choice([2, 4, 5, 6, 10]))
        dv = sp.simplify(F * t / m)
        values = p03_values(dv, [F * t, F / m, dv + 2], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A constant force $F={F}\\,\\text{{N}}$ acts on a body of mass "
                f"$m={m}\\,\\text{{kg}}$ initially at rest for $t={t}\\,\\text{{s}}$. "
                f"The change in its speed is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Impulse equals momentum change: $Ft=m\\,\\Delta v$.",
                "steps": [
                    {"stepNumber": 1, "title": "Impulse-momentum theorem",
                     "bodyLatex": (f"$\\Delta v = \\dfrac{{Ft}}{{m}} = "
                                   f"\\dfrac{{{F}\\cdot{t}}}{{{m}}}$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$\\Delta v = {latex_expr(dv)}\\,\\text{{m/s}}$."},
                ],
                "verification_note": f"sympy: dv = F*t/m = {dv}.",
            },
        }


class P03TensionStringLimit(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET-2023 Q45 string max-mass under upward
    acceleration; JELET-2021 Q73 incline-string tension)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "tension_string_limit"
    difficulty = "medium"; tags = ["laws-of-motion", "tension", "string"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([2, 5, 10, 15]))
        # breaking strength S = m(g+a) with m integer
        m = sp.Integer(rng.choice([2, 3, 4, 6]))
        S = sp.simplify(m * (G + a))
        mmax = sp.simplify(S / (G + a))
        values = p03_values(mmax, [S / G, S / a, mmax + 1], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A light string can bear a maximum tension $T_{{max}}={S}\\,\\text{{N}}$. "
                f"It pulls a load upward with acceleration $a={a}\\,\\text{{m/s}}^2$ "
                f"(take $g=10\\,\\text{{m/s}}^2$). The maximum load mass it can carry is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("For upward acceleration the string carries "
                                   "$T=m(g+a)$, so $m_{max}=T_{max}/(g+a)$."),
                "steps": [
                    {"stepNumber": 1, "title": "Tension with upward acceleration",
                     "bodyLatex": (f"$T = m(g+a) \\Rightarrow m = "
                                   f"\\dfrac{{{S}}}{{{G}+{a}}}$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$m = {latex_expr(mmax)}\\,\\text{{kg}}$."},
                ],
                "verification_note": f"sympy: m = S/(g+a) = {mmax}.",
            },
        }


class P03PulleyAtwood(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET-2024 Q54 pulley-statement set; JELET-2025
    Q67 pulley with applied force)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "pulley_atwood"
    difficulty = "medium"; tags = ["laws-of-motion", "pulley", "atwood"]

    def make(self, rng: SeededRNG):
        # T = 2*m1*m2*g/(m1+m2); distractors (m1+m2)g, (m1-m2)g, m1*g —
        # provably distinct for m1 > m2 > 0.
        pairs = [(3, 1), (6, 2), (9, 3), (7, 3), (8, 2), (12, 4), (15, 5), (10, 2)]
        m1, m2 = rng.choice(pairs)
        m1, m2 = sp.Integer(m1), sp.Integer(m2)
        S = m1 + m2
        T = sp.simplify(2 * m1 * m2 * G / S)
        values = p03_values(T, [S * G, (m1 - m2) * G, m1 * G], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Two masses $m_1={m1}\\,\\text{{kg}}$ and $m_2={m2}\\,\\text{{kg}}$ "
                f"hang over a light frictionless pulley (take $g=10\\,\\text{{m/s}}^2$). "
                f"The tension $T$ in the string is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Atwood machine: $a=(m_1-m_2)g/(m_1+m_2)$ and "
                                   "$T=2m_1m_2g/(m_1+m_2)$."),
                "steps": [
                    {"stepNumber": 1, "title": "Solve the Atwood system",
                     "bodyLatex": (f"$T = \\dfrac{{2\\cdot{m1}\\cdot{m2}\\cdot10}}"
                                   f"{{{S}}}$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$T = {latex_expr(T)}\\,\\text{{N}}$."},
                ],
                "verification_note": f"sympy: T = 2*m1*m2*g/(m1+m2) = {T}.",
            },
        }


class P03TablePulleyHanging(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET-2024 Q54 / JELET-2025 Q67 pulley dynamics)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "table_pulley_hanging_mass"
    difficulty = "medium"; tags = ["laws-of-motion", "pulley", "constraint"]

    def make(self, rng: SeededRNG):
        # a = m2*g/(m1+m2); options a, m2*g/m1, g, m1*g/(m1+m2) — distinct
        # for m1 != m2 (proved: equalities force m1=m2 or m2=0).
        pairs = [(9, 1), (8, 2), (7, 3), (6, 4), (4, 6), (3, 7), (2, 8),
                 (12, 3), (9, 6), (6, 9), (3, 12), (18, 2), (16, 4), (14, 6),
                 (12, 8), (8, 12), (6, 14), (4, 16), (2, 18), (10, 5)]
        m1, m2 = rng.choice(pairs)
        m1, m2 = sp.Integer(m1), sp.Integer(m2)
        S = m1 + m2
        a = sp.simplify(m2 * G / S)
        values = p03_values(a, [m2 * G / m1, G, m1 * G / S], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A block of mass $m_1={m1}\\,\\text{{kg}}$ rests on a smooth "
                f"horizontal table and is connected by a light string over a "
                f"frictionless pulley to a hanging mass $m_2={m2}\\,\\text{{kg}}$ "
                f"(take $g=10\\,\\text{{m/s}}^2$). The magnitude of the common "
                f"acceleration is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("The hanging weight drives both masses: "
                                   "$a=m_2g/(m_1+m_2)$."),
                "steps": [
                    {"stepNumber": 1, "title": "Equation of motion",
                     "bodyLatex": (f"$a = \\dfrac{{{m2}\\cdot10}}{{{S}}}$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$a = {latex_expr(a)}\\,\\text{{m/s}}^2$."},
                ],
                "verification_note": f"sympy: a = m2*g/(m1+m2) = {a}.",
            },
        }

class P03FrictionVerticalPlate(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET-2024 Q67: block against a vertical plate
    with horizontal acceleration; friction balance with $\\mu a = g$)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "friction_vertical_plate"
    difficulty = "medium"; tags = ["laws-of-motion", "friction", "vertical"]

    def make(self, rng: SeededRNG):
        # Block pressed against a vertical plate held at horizontal
        # acceleration a; it neither slides nor drops when mu*a = g.
        pool = (12, 15, 20, 25, 30, 40, 50)
        a = sp.Integer(rng.choice(list(pool)))
        mu = sp.simplify(G / a)   # exact g/a over the pool (single-level fractions)
        others = [sp.simplify(G / a2) for a2 in pool if a2 != a][:3]
        values = p03_values(mu, others, positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A block is held pressed against a vertical plate; the plate "
                f"accelerates horizontally with $a={a}\\,\\text{{m/s}}^2$ so that the "
                f"block neither slides down nor moves up (take "
                f"$g=10\\,\\text{{m/s}}^2$). If the coefficient of friction between "
                f"block and plate is $\\mu$, then"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Normal reaction $N=ma$ supplies the limiting "
                                   "friction $\\mu N=mg$, hence $\\mu a = g$."),
                "steps": [
                    {"stepNumber": 1, "title": "Balance the vertical forces",
                     "bodyLatex": (f"$\\mu N = mg$ with $N = ma$, so "
                                   f"$\\mu\\,ma = mg$.")},
                    {"stepNumber": 2, "title": "Solve for $\\mu$",
                     "bodyLatex": f"$\\mu = g/a = {latex_expr(mu)}$."},
                ],
                "verification_note": f"sympy: mu = g/a = {mu}.",
            },
        }


class P03FrictionPoleSlide(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET-2026 Q46: worker on a pole with horizontal
    push; net downward acceleration $a = g - \\mu F/m$)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "friction_pole_slide"
    difficulty = "medium"; tags = ["laws-of-motion", "friction", "pole"]

    def make(self, rng: SeededRNG):
        # Horizontal push F presses the worker against the pole; friction
        # mu*F opposes weight mg -> a = g - mu*F/m. Options g-x, g+x, g, g/2
        # with x = mu*F/m in (0, 4) so all four differ (x < 10/2 = 5).
        combos = [(8, 4, 1), (9, 6, 1), (14, 4, 1), (18, 4, 1), (36, 6, 1),
                  (40, 10, 1), (24, 3, 1), (12, 3, 1), (15, 8, 1), (27, 9, 1),
                  (8, 4, 2), (6, 6, 2), (12, 6, 2), (9, 6, 2), (10, 6, 2),
                  (14, 4, 2), (16, 4, 2), (18, 4, 2), (12, 4, 2), (24, 6, 2),
                  (30, 10, 2), (20, 10, 2), (15, 10, 2), (24, 8, 2), (28, 10, 2),
                  (14, 7, 2), (21, 7, 2), (12, 8, 2), (16, 8, 2), (10, 5, 2),
                  (4, 4, 2), (6, 4, 2), (8, 2, 2), (6, 2, 2), (9, 3, 2),
                  (12, 3, 2), (16, 6, 2), (14, 6, 2)]
        F, m, mu = rng.choice(combos)
        F, m, mu = sp.Integer(F), sp.Integer(m), sp.Integer(mu)
        x = sp.simplify(mu * F / m)
        # key = g - x must stay positive and distinct from g+x, g, g/2:
        # x in (0, 10) with x != 5 guarantees four distinct options.
        if not bool(0 < x < 10) or x == 5:
            raise AssertionError("pool guard")
        a = G - x
        values = p03_values(a, [G + x, G, G / 2], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A worker of mass $m={m}\\,\\text{{kg}}$ grips a vertical pole with "
                f"a horizontal press of force $F={F}\\,\\text{{N}}$. He slides down "
                f"with coefficient of friction $\\mu={mu}$ (take "
                f"$g=10\\,\\text{{m/s}}^2$). His downward acceleration is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Normal reaction $N=F$ gives friction $\\mu F$ "
                                   "opposing weight: $ma = mg - \\mu F$."),
                "steps": [
                    {"stepNumber": 1, "title": "Equation of motion downward",
                     "bodyLatex": (f"$ma = mg - \\mu F \\Rightarrow a = 10 - "
                                   f"\\dfrac{{{mu}\\cdot{F}}}{{{m}}}$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$a = {latex_expr(a)}\\,\\text{{m/s}}^2$."},
                ],
                "verification_note": f"sympy: a = g - mu*F/m = {a}.",
            },
        }


class P03FrictionAnglePlane(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET legacy 2017–2021 solved exemplar: minimum force to
    drag a body on a rough plane; angle of friction family)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "friction_angle_plane"
    difficulty = "medium"; tags = ["laws-of-motion", "friction", "angle"]

    def make(self, rng: SeededRNG):
        # Rough horizontal surface; theta is the ANGLE OF FRICTION
        # (mu = tan theta). Minimum horizontal pull: P = mu*W = W*tan(theta).
        W = sp.Integer(rng.choice([100, 120, 150, 200, 240, 300, 400, 500]))
        th = rng.choice([30, 60])
        P = sp.simplify(W * sp.tan(sp.pi * th / 180))
        values = p03_values(P, [W * sp.sin(sp.pi * th / 180),
                                W * sp.cos(sp.pi * th / 180),
                                W], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body of weight $W={W}\\,\\text{{N}}$ rests on a rough "
                f"horizontal surface. The angle of friction is "
                f"$\\theta={th}^\\circ$, so that $\\mu=\\tan\\theta$. "
                f"The minimum horizontal force $P$ needed to just move the "
                f"body is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("On the rough horizontal surface $N = W$, "
                                   "so the minimum pull is $P = \\mu W = "
                                   "W\\tan\\theta$ (angle of friction)."),
                "steps": [
                    {"stepNumber": 1, "title": "Limiting friction",
                     "bodyLatex": (f"$P = \\mu N = \\mu W = W\\tan\\theta$ "
                                   f"with $\\theta = {th}^\\circ$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$P = {latex_expr(P)}\\,\\text{{N}}$."},
                ],
                "verification_note": f"sympy: P = W*tan(theta) = {P} (theta={th}).",
            },
        }


class P03SpringForceAmplitude(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET-2022 Q46: spring constant, force and
    extension relations)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "spring_force_amplitude"
    difficulty = "medium"; tags = ["laws-of-motion", "spring", "hooke"]

    def make(self, rng: SeededRNG):
        # F = k*x pulls the spring end: x = F/k. r = F/k drawn from integer
        # set; distractors sqrt(2F/k), F/2k, F/4k never equal r for these r.
        k = sp.Integer(rng.choice([5, 10, 15, 20, 25, 50]))
        r = rng.choice([4, 5, 10, 20, 25, 40])
        F = sp.Integer(k * r)
        x = sp.simplify(F / k)
        values = p03_values(x, [sp.sqrt(2 * F / k), F / (2 * k), F / (4 * k)],
                            positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A spring of stiffness $k={k}\\,\\text{{N/m}}$ is pulled by a "
                f"steady force $F={F}\\,\\text{{N}}$ applied at its free end. "
                f"The extension produced is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Hooke's law at the loaded end: $F=kx$.",
                "steps": [
                    {"stepNumber": 1, "title": "Hooke's law",
                     "bodyLatex": f"$x = F/k = {F}/{k}$."},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$x = {latex_expr(x)}\\,\\text{{m}}$."},
                ],
                "verification_note": f"sympy: x = F/k = {x}.",
            },
        }

class P03PseudoForceUTube(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE official 2017–2024: liquid column height difference
    in an accelerating U-tube; $\\Delta h = da/g$)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "pseudo_force_utube"
    difficulty = "hard"; tags = ["laws-of-motion", "pseudo-force", "fluid"]

    def make(self, rng: SeededRNG):
        # U-tube in an accelerating car: dh = d*a/g (d = separation of the
        # limbs). a drawn away from 10 and 20 so dh, 2dh, dh/2, d all differ.
        d = sp.Integer(rng.choice([10, 20, 30, 40, 50]))
        a = sp.Integer(rng.choice([2, 4, 5, 6, 8, 12, 15, 16, 24, 30]))
        dh = sp.simplify(d * a / G)
        values = p03_values(dh, [d * G / a, dh / 2, d], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"An open U-tube has its two limbs separated by $d={d}\\,\\text{{cm}}$ "
                f"and contains liquid of density $\\rho$. The tube is carried in a "
                f"car accelerating horizontally with $a={a}\\,\\text{{m/s}}^2$; the "
                f"liquid settles with a level difference $\\Delta h$ between the "
                f"limbs (take $g=10\\,\\text{{m/s}}^2$). Then $\\Delta h$ equals"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("In the accelerating frame the effective "
                                   "gravity $g$ tilts the free surface: "
                                   "$\\Delta h = d\\,a/g$."),
                "steps": [
                    {"stepNumber": 1, "title": "Effective gravity tilt",
                     "bodyLatex": (f"$\\Delta h = \\dfrac{{d\\,a}}{{g}} = "
                                   f"\\dfrac{{{d}\\cdot{a}}}{{10}}$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$\\Delta h = {latex_expr(dh)}\\,\\text{{cm}}$."},
                ],
                "verification_note": f"sympy: dh = d*a/g = {dh}.",
            },
        }


class P03CollisionElastic1D(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE-2023 PC Q31 elastic collision chain;
    JELET-2022 Q61 momentum-collision statements)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "collision_1d_elastic"
    difficulty = "hard"; tags = ["laws-of-motion", "collision", "elastic"]

    def make(self, rng: SeededRNG):
        # u2 = 0, m1 > m2: v2' = 2*m1*u1/(m1+m2). Options multiply u1 with
        # factors 2m1/S, (m1-m2)/S, 1, m1/S — distinct since m1 > m2 > 0.
        pairs = [(4, 1), (6, 2), (9, 3), (12, 4), (8, 4), (10, 2), (15, 5),
                 (12, 6), (16, 8), (18, 6)]
        m1, m2 = rng.choice(pairs)
        m1, m2 = sp.Integer(m1), sp.Integer(m2)
        u1 = sp.Integer(rng.choice([10, 20, 30, 40, 50]))
        S = m1 + m2
        v2 = sp.simplify(2 * m1 * u1 / S)
        values = p03_values(v2, [(m1 - m2) * u1 / S, u1, m1 * u1 / S],
                            positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body of mass $m_1={m1}\\,\\text{{kg}}$ moving with speed "
                f"$u_1={u1}\\,\\text{{m/s}}$ strikes a stationary body of mass "
                f"$m_2={m2}\\,\\text{{kg}}$ ($m_1>m_2$). The collision is perfectly "
                f"elastic. The speed of $m_2$ just after impact is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Elastic head-on collision with $u_2=0$: "
                                   "$v_2' = 2m_1u_1/(m_1+m_2)$."),
                "steps": [
                    {"stepNumber": 1, "title": "Elastic collision formula",
                     "bodyLatex": (f"$v_2' = \\dfrac{{2\\cdot{m1}\\cdot{u1}}}"
                                   f"{{{S}}}$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$v_2' = {latex_expr(v2)}\\,\\text{{m/s}}$."},
                ],
                "verification_note": f"sympy: v2 = 2*m1*u1/(m1+m2) = {v2}.",
            },
        }


class P03InelasticEmbedded(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET-2025 Q52: bullet embeds in a block;
    composite-speed momentum conservation)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "inelastic_embedded"
    difficulty = "medium"; tags = ["laws-of-motion", "collision", "inelastic"]

    def make(self, rng: SeededRNG):
        # V = m*v/(m+M). Pairs chosen so V is integral and M != 2m (would
        # collide with v/2 distractor).
        triples = [(5, 20, 20), (2, 8, 6), (4, 12, 8),
                   (5, 15, 10), (2, 6, 4), (3, 12, 6), (6, 9, 6),
                   (8, 12, 4), (10, 15, 5), (6, 24, 6), (7, 21, 7)]
        m, M, v = rng.choice(triples)
        m, M, v = sp.Integer(m), sp.Integer(M), sp.Integer(v)
        if M == 2 * m:
            raise AssertionError("pool guard")
        S = m + M
        V = sp.simplify(m * v / S)
        values = p03_values(V, [v / 2, m * v / M, v], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A bullet of mass $m={m}\\,\\text{{g}}$ moving at "
                f"$v={v}\\,\\text{{m/s}}$ embeds itself in a block of mass "
                f"$M={M}\\,\\text{{g}}$ at rest. The common speed of the composite "
                f"just after impact is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Perfectly inelastic impact: momentum "
                                   "$mv = (m+M)V$."),
                "steps": [
                    {"stepNumber": 1, "title": "Momentum conservation",
                     "bodyLatex": (f"$V = \\dfrac{{{m}\\cdot{v}}}{{{S}}}$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$V = {latex_expr(V)}\\,\\text{{m/s}}$."},
                ],
                "verification_note": f"sympy: V = m*v/(m+M) = {V}.",
            },
        }


class P03CollisionOblique2D(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET-2022 Q61: two-particle momentum collision
    statements incl. oblique outcome)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "collision_oblique_2d"
    difficulty = "hard"; tags = ["laws-of-motion", "collision", "oblique"]

    def make(self, rng: SeededRNG):
        # Equal-mass elastic oblique collision with target at rest: speeds
        # are exchanged-directionwise -> v2 = u*sin(theta). theta in {30,60}.
        m = sp.Integer(rng.choice([2, 3, 4, 5, 6, 8, 10]))
        u = sp.Integer(rng.choice([10, 20, 30, 40, 60]))
        th = rng.choice([30, 60])
        v2 = sp.simplify(u * sp.cos(sp.pi * th / 180))
        values = p03_values(v2, [u * sp.sin(sp.pi * th / 180),
                                 u * sp.sqrt(2) / 2, u], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Two equal masses undergo a perfectly elastic oblique collision; "
                f"the target is initially at rest and the incident speed is "
                f"$u={u}\\,\\text{{m/s}}$. If the incident mass is scattered "
                f"through $\\theta={th}^\\circ$ to the original direction, its "
                f"speed after the collision is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("For equal masses and a stationary target in "
                                   "an elastic oblique collision the incident "
                                   "mass keeps speed $u\\cos\\theta$ (the "
                                   "velocities become perpendicular)."),
                "steps": [
                    {"stepNumber": 1, "title": "Momentum components",
                     "bodyLatex": (f"$u = v_1\\cos\\theta + v_2\\cos\\beta$ with "
                                   f"$\\beta$ the target's deflection angle; "
                                   f"energy gives $v_1^2+v_2^2=u^2$.")},
                    {"stepNumber": 2, "title": "Equal-mass result",
                     "bodyLatex": (f"$v_1 = u\\cos\\theta = {latex_expr(v2)}"
                                   f"\\,\\text{{m/s}}$.")},
                ],
                "verification_note": f"sympy: v1 = u*cos(theta) = {v2} (theta={th}).",
            },
        }


class P03ExplosionMomentum(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET-2025 Q50 / JEE Main 2026 P03-JEE-022:
    explosion and momentum partition)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "explosion_momentum"
    difficulty = "medium"; tags = ["laws-of-motion", "explosion", "momentum"]

    def make(self, rng: SeededRNG):
        # At rest, explosion: m1*v1 = m2*v2 -> v2 = m1*v1/m2. Distractors
        # v1, m2*v1/m1, (m1+m2)*v1/m1 differ for m1 != m2 (checked).
        pairs = [(3, 6), (4, 8), (2, 6), (3, 9), (5, 15), (4, 12), (6, 3),
                 (8, 4), (9, 3), (6, 2), (5, 10), (7, 14), (6, 18), (9, 6), (8, 2)]
        m1, m2 = rng.choice(pairs)
        m1, m2 = sp.Integer(m1), sp.Integer(m2)
        v1 = sp.Integer(rng.choice([4, 6, 8, 10, 12, 15, 20]))
        if m1 == m2:
            raise AssertionError("pool guard")
        v2 = sp.simplify(m1 * v1 / m2)
        values = p03_values(v2, [v1, m2 * v1 / m1, (m1 + m2) * v1 / m1],
                            positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body at rest explodes into two fragments of masses "
                f"$m_1={m1}\\,\\text{{kg}}$ and $m_2={m2}\\,\\text{{kg}}$. The "
                f"first flies off with speed $v_1={v1}\\,\\text{{m/s}}$. The speed "
                f"of the second fragment is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Explosion from rest: momentum conservation "
                                   "$m_1v_1 = m_2v_2$."),
                "steps": [
                    {"stepNumber": 1, "title": "Momentum balance",
                     "bodyLatex": (f"$v_2 = \\dfrac{{m_1v_1}}{{m_2}} = "
                                   f"\\dfrac{{{m1}\\cdot{v1}}}{{{m2}}}$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$v_2 = {latex_expr(v2)}\\,\\text{{m/s}}$."},
                ],
                "verification_note": f"sympy: v2 = m1*v1/m2 = {v2}.",
            },
        }


class P03CMVelocityParticles(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET-2023 Q46 centre-of-mass motion with
    momentum factorisation)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "cm_velocity_two_particles"
    difficulty = "medium"; tags = ["laws-of-motion", "centre-of-mass", "momentum"]

    def make(self, rng: SeededRNG):
        # vcm = (m1*v1 + m2*v2)/(m1+m2); distractors mean speed, v2,
        # (m1*v1 - m2*v2)/S — differ when v1 != v2 and m1 != m2 (guard).
        combos = [(2, 6, 3, 15), (3, 9, 4, 12), (4, 8, 2, 10), (5, 15, 3, 9),
                  (2, 10, 5, 4), (3, 12, 4, 6), (4, 4, 6, 10), (6, 3, 4, 12),
                  (5, 20, 2, 5), (7, 14, 4, 7), (8, 6, 5, 10), (9, 3, 6, 12)]
        m1, v1, m2, v2 = rng.choice(combos)
        m1, v1, m2, v2 = (sp.Integer(m1), sp.Integer(v1),
                          sp.Integer(m2), sp.Integer(v2))
        S = m1 + m2
        vcm = sp.simplify((m1 * v1 + m2 * v2) / S)
        values = p03_values(vcm, [(v1 + v2) / 2, v2,
                                  (m1 * v1 - m2 * v2) / S], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Two particles of masses $m_1={m1}\\,\\text{{kg}}$ and "
                f"$m_2={m2}\\,\\text{{kg}}$ move along the same line with speeds "
                f"$v_1={v1}\\,\\text{{m/s}}$ and $v_2={v2}\\,\\text{{m/s}}$ in the "
                f"same direction. The speed of their centre of mass is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("$v_{cm} = (m_1v_1 + m_2v_2)/(m_1+m_2)$ — a "
                                   "mass-weighted mean, not a plain average."),
                "steps": [
                    {"stepNumber": 1, "title": "CM velocity definition",
                     "bodyLatex": (f"$v_{{cm}} = \\dfrac{{{m1}\\cdot{v1} + "
                                   f"{m2}\\cdot{v2}}}{{{S}}}$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$v_{{cm}} = {latex_expr(vcm)}\\,\\text{{m/s}}$."},
                ],
                "verification_note": f"sympy: vcm = (m1*v1+m2*v2)/(m1+m2) = {vcm}.",
            },
        }


class P03CMRodDistribution(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET-2025 Q53: centre-of-mass location of a
    rod with attached masses)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "cm_rod_distribution"
    difficulty = "medium"; tags = ["laws-of-motion", "centre-of-mass", "rod"]

    def make(self, rng: SeededRNG):
        # Uniform rod AB (mass M, length L) with n point masses, each M/2,
        # attached at end B: x_cm = (M*L/2 + n*(M/2)*L)/(M + n*M/2)
        #                      = L*(n+1)/(n+2).
        L = sp.Integer(rng.choice([12, 18, 20, 24, 30, 36, 40, 48]))
        n = rng.choice([1, 2, 3])
        S = n + 2
        x = sp.simplify(L * (n + 1) / S)
        values = p03_values(x, [L / 2, L / 4, L], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A uniform rod AB of mass $M$ and length $L={L}\\,\\text{{cm}}$ "
                f"lies along the x-axis with end A at the origin. Point masses, "
                f"each equal to $M/2$, are attached at end B; their number is "
                f"$n={n}$. The x-coordinate of the centre of mass of the whole "
                f"system is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Mass-weighted mean: rod CM at $L/2$ plus "
                                   "$n$ masses $M/2$ at $L$ give "
                                   "$x_{cm} = L(n+1)/(n+2)$."),
                "steps": [
                    {"stepNumber": 1, "title": "Weighted centre of mass",
                     "bodyLatex": (f"$x_{{cm}} = \\dfrac{{M\\cdot L/2 + "
                                   f"{n}\\cdot(M/2)\\cdot L}}{{M + {n}M/2}} = "
                                   f"\\dfrac{{L({n}+1)}}{{{S}}}$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$x_{{cm}} = {latex_expr(x)}\\,\\text{{cm}}$."},
                ],
                "verification_note": f"sympy: x = L*(n+1)/(n+2) = {x} (n={n}).",
            },
        }

class P03AngularMomentumMagnitude(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET-2024 Q45 angular-momentum magnitude;
    JELET-2026 Q53 angular-momentum direction family)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "angular_momentum_magnitude"
    difficulty = "medium"; tags = ["laws-of-motion", "angular-momentum", "rotation"]

    def make(self, rng: SeededRNG):
        # L = m*v*r*sin(theta); theta in {30, 60} so options
        # mvr*sin, mvr*cos, mvr, mvr/4 are all distinct.
        m = sp.Integer(rng.choice([1, 2, 3, 4, 5, 6, 8, 10]))
        v = sp.Integer(rng.choice([2, 4, 5, 6, 8, 10, 12, 15, 20]))
        r = sp.Integer(rng.choice([1, 2, 3, 4, 5, 6, 10]))
        th = rng.choice([30, 60])
        L = sp.simplify(m * v * r * sp.sin(sp.pi * th / 180))
        values = p03_values(L, [m * v * r * sp.cos(sp.pi * th / 180),
                                m * v * r, m * v * r / 4], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A particle of mass $m={m}\\,\\text{{kg}}$ moves with speed "
                f"$v={v}\\,\\text{{m/s}}$. Its position vector from the origin has "
                f"magnitude $r={r}\\,\\text{{m}}$ and makes an angle "
                f"$\\theta={th}^\\circ$ with the velocity vector. The magnitude of "
                f"its angular momentum about the origin is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("$|\\vec L| = |\\vec r\\times\\vec p| = "
                                   "mvr\\sin\\theta$."),
                "steps": [
                    {"stepNumber": 1, "title": "Cross-product magnitude",
                     "bodyLatex": (f"$L = mvr\\sin\\theta = {m}\\cdot{v}\\cdot{r}"
                                   f"\\cdot\\sin{th}^\\circ$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$L = {latex_expr(L)}\\,\\text{{kg m}}^2\\text{{/s}}$."},
                ],
                "verification_note": f"sympy: L = m*v*r*sin(theta) = {L} (theta={th}).",
            },
        }


class P03MomentOfInertia(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 rotational set, P03-JEE-006/008/010:
    moments of inertia of standard bodies)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "moment_of_inertia"
    difficulty = "medium"; tags = ["laws-of-motion", "moment-of-inertia", "rotation"]

    # shape: (coefficient, stem phrase, [(other_coefficient, other_latex)...])
    _SHAPES = {
        "thin circular ring": (sp.Rational(1, 1), r"MR^2",
                 "thin circular ring about its central axis",
                 [(sp.Rational(1, 2), r"\dfrac{MR^2}{2}"),
                  (sp.Rational(2, 5), r"\dfrac{2MR^2}{5}"),
                  (sp.Rational(1, 3), r"\dfrac{MR^2}{3}")]),
        "uniform circular disc": (sp.Rational(1, 2), r"\dfrac{MR^2}{2}",
                 "uniform circular disc about its central axis",
                 [(sp.Rational(1, 1), r"MR^2"),
                  (sp.Rational(2, 5), r"\dfrac{2MR^2}{5}"),
                  (sp.Rational(1, 3), r"\dfrac{MR^2}{3}")]),
        "solid sphere": (sp.Rational(2, 5), r"\dfrac{2MR^2}{5}",
                 "solid sphere about any diameter",
                 [(sp.Rational(1, 1), r"MR^2"),
                  (sp.Rational(1, 2), r"\dfrac{MR^2}{2}"),
                  (sp.Rational(2, 3), r"\dfrac{2MR^2}{3}")]),
        "hollow sphere": (sp.Rational(2, 3), r"\dfrac{2MR^2}{3}",
                 "thin hollow sphere about any diameter",
                 [(sp.Rational(1, 1), r"MR^2"),
                  (sp.Rational(1, 2), r"\dfrac{MR^2}{2}"),
                  (sp.Rational(2, 5), r"\dfrac{2MR^2}{5}")]),
        "rod about its end": (sp.Rational(1, 3), r"\dfrac{MR^2}{3}",
                 "uniform rod about an axis through one end perpendicular to it",
                 [(sp.Rational(1, 12), r"\dfrac{MR^2}{12}"),
                  (sp.Rational(1, 2), r"\dfrac{MR^2}{2}"),
                  (sp.Rational(1, 1), r"MR^2")]),
        "uniform rod about its centre": (sp.Rational(1, 12), r"\dfrac{MR^2}{12}",
                 "uniform rod about an axis through its centre perpendicular to it",
                 [(sp.Rational(1, 3), r"\dfrac{MR^2}{3}"),
                  (sp.Rational(1, 2), r"\dfrac{MR^2}{2}"),
                  (sp.Rational(1, 1), r"MR^2")]),
    }

    def make(self, rng: SeededRNG):
        shape, (coeff, key_latex, phrase, others) = rng.choice(
            list(self._SHAPES.items()))
        M = sp.Integer(rng.choice([2, 3, 4, 5, 6, 8, 10, 12]))
        R = sp.Integer(rng.choice([2, 3, 4, 5, 6]))
        I = sp.simplify(coeff * M * R**2)
        # four numeric options: key + three other shapes' coefficients
        values = [coeff * M * R**2] + [c * M * R**2 for c, _ in others]
        keep = p03_values(values[0], values[1:], positive=True)
        options, correct = build_options(rng, keep, [0])
        return {
            "stem": (
                f"A body of mass $M={M}\\,\\text{{kg}}$ and radius/length "
                f"$R={R}\\,\\text{{m}}$ is a {phrase}. Its moment of inertia $I$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (f"Standard result for a {shape}: "
                                   f"$I = {latex_expr(coeff)}\\,MR^2$."),
                "steps": [
                    {"stepNumber": 1, "title": "Standard moment of inertia",
                     "bodyLatex": (f"$I = {latex_expr(coeff)}\\,MR^2$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$I = {latex_expr(I)}\\,\\text{{kg m}}^2$."},
                ],
                "verification_note": f"sympy: I = {coeff}*M*R^2 = {I} (shape={shape}).",
            },
        }


class P03TorqueAngularAccel(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 rotational set; WBJEE-SOLVED-012
    torque and angular acceleration of a pulley)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "torque_angular_acceleration"
    difficulty = "hard"; tags = ["laws-of-motion", "torque", "rotation"]

    def make(self, rng: SeededRNG):
        # Constant moment M0 tangentially at radius r on a body with
        # I = coeff*M0's... I = k*M*R^2 -> alpha = F*R/(k*M*R^2).
        # Coefficient set {1, 1/2, 2, 1/4} for distractors vs true k in
        # {1, 1/2, 2/5, 2/3, 1/3, 1/12}: all shape values differ from the
        # three distractors (2, 1/4 not used as true; 1 and 1/2 used as true
        # for ring/disc -> those shapes excluded here to keep key unique).
        F = sp.Integer(rng.choice([6, 12, 18, 24, 30, 36, 48, 60]))
        M = sp.Integer(rng.choice([3, 6, 9, 12, 15, 18]))
        R = sp.Integer(rng.choice([2, 3, 4, 6]))
        k_true = rng.choice([(sp.Rational(2, 5), "solid sphere"),
                             (sp.Rational(2, 3), "hollow sphere"),
                             (sp.Rational(1, 3), "rod about its end"),
                             (sp.Rational(1, 12), "uniform rod about its centre")])
        k, shape = k_true
        alpha = sp.simplify(F * R / (k * M * R**2))
        # distractor alphas with k in {1, 1/2, 2, 1/4}:
        cands = [F * R / (2 * M * R**2), F * R / (M * R**2),
                 2 * F * R / (M * R**2), F * R / (4 * M * R**2)]
        values = p03_values(alpha, cands, positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A constant force $F={F}\\,\\text{{N}}$ acts tangentially at the "
                f"rim (radius $R={R}\\,\\text{{m}}$) of a {shape} of mass "
                f"$M={M}\\,\\text{{kg}}$. The angular acceleration produced is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("$\\tau = Fr$, $\\tau = I\\alpha$ with "
                                   f"$I = {k}MR^2$, so $\\alpha = Fr/I$."),
                "steps": [
                    {"stepNumber": 1, "title": "Torque equals I times alpha",
                     "bodyLatex": (f"$\\alpha = \\dfrac{{Fr}}{{I}} = "
                                   f"\\dfrac{{{F}\\cdot{R}}}{{{k}\\,MR^2}}$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$\\alpha = {latex_expr(alpha)}\\,\\text{{rad/s}}^2$."},
                ],
                "verification_note": f"sympy: alpha = F*R/(k*M*R^2) = {alpha}.",
            },
        }

class P03RollingEnergy(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 rotational-motion family: rolling
    kinetic energy $\\tfrac12 mv^2(1+k)$ of sphere/disc/ring)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "rolling_energy"
    difficulty = "hard"; tags = ["laws-of-motion", "rolling", "energy"]

    # shape: (k coefficient of I = k*m*R^2, stem phrase, energy-factor
    # distractors NOT equal to (1+k)/2)
    _BODIES = {
        "solid sphere": (sp.Rational(2, 5), "solid sphere",
                         [(sp.Rational(1, 2), r"\tfrac12 mv^2"),
                          (sp.Rational(3, 4), r"\tfrac34 mv^2"),
                          (sp.Rational(1, 1), r"mv^2")]),
        "uniform disc": (sp.Rational(1, 2), "uniform disc",
                         [(sp.Rational(1, 2), r"\tfrac12 mv^2"),
                          (sp.Rational(7, 10), r"\tfrac7{10} mv^2"),
                          (sp.Rational(1, 1), r"mv^2")]),
        "thin hollow sphere": (sp.Rational(2, 3), "thin hollow sphere",
                         [(sp.Rational(1, 2), r"\tfrac12 mv^2"),
                          (sp.Rational(3, 4), r"\tfrac34 mv^2"),
                          (sp.Rational(7, 10), r"\tfrac7{10} mv^2")]),
    }

    def make(self, rng: SeededRNG):
        body, (k, phrase, others) = rng.choice(list(self._BODIES.items()))
        m = sp.Integer(rng.choice([1, 2, 3, 4, 5, 6, 8, 10]))
        v = sp.Integer(rng.choice([2, 4, 5, 6, 8, 10, 12, 15, 20]))
        fac = sp.simplify((1 + k) / 2)          # KE = fac * m * v^2
        KE = sp.simplify(fac * m * v**2)
        values = [fac * m * v**2] + [f * m * v**2 for f, _ in others]
        keep = p03_values(values[0], values[1:], positive=True)
        options, correct = build_options(rng, keep, [0])
        return {
            "stem": (
                f"A {phrase} of mass $m={m}\\,\\text{{kg}}$ rolls without "
                f"slipping on a horizontal floor with speed $v={v}\\,\\text{{m/s}}$. "
                f"Its total kinetic energy is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": (f"Rolling: $KE = \\tfrac12 mv^2(1+k)$ with "
                                   f"$k={k}$, i.e. $KE = {latex_expr(fac)}\\,mv^2$."),
                "steps": [
                    {"stepNumber": 1, "title": "Translational plus rotational",
                     "bodyLatex": (f"$KE = \\tfrac12 mv^2 + \\tfrac12 I\\omega^2 = "
                                   f"\\tfrac12 mv^2(1 + {k})$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$KE = {latex_expr(KE)}\\,\\text{{J}}$."},
                ],
                "verification_note": f"sympy: KE = {(1 + k) / 2}*m*v^2 = {KE}.",
            },
        }


class P03SHMEnergyFraction(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 SHM set, P03-JEE-004/005: energy
    partition of a simple harmonic oscillator)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "shm_energy_fraction"
    difficulty = "hard"; tags = ["laws-of-motion", "shm", "energy"]

    def make(self, rng: SeededRNG):
        # KE/Emax = 1 - x^2/A^2 = 1 - r with r a perfect-square ratio != 1/2.
        A = sp.Integer(rng.choice([6, 8, 10, 12, 16, 20, 24, 30]))
        pairs = [(1, 2), (1, 3), (2, 3), (1, 4), (3, 4), (2, 4), (5, 6),
                 (1, 6), (1, 5), (4, 5), (3, 5), (5, 8), (3, 8), (7, 8)]
        xk, ak = rng.choice(pairs)
        if A % ak != 0:
            raise AssertionError("pool guard")
        x = sp.Integer(xk * A // ak)
        if A == 0 or x >= A:
            raise AssertionError("pool guard")
        r = sp.Rational(x**2, A**2)
        if r == sp.Rational(1, 2) or r == 1:
            raise AssertionError("pool guard")
        frac = 1 - r
        values = p03_values(frac, [r, r**2, sp.sqrt(r)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A particle executes SHM of amplitude $A={A}\\,\\text{{cm}}$. At "
                f"displacement $x={x}\\,\\text{{cm}}$ from equilibrium its kinetic "
                f"energy is a fraction of the total energy equal to"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("$E = E_{max}$ conserved: "
                                   "$KE = E_{max}(1 - x^2/A^2)$."),
                "steps": [
                    {"stepNumber": 1, "title": "Energy partition",
                     "bodyLatex": (f"$\\dfrac{{KE}}{{E}} = 1 - \\dfrac{{x^2}}{{A^2}} = "
                                   f"1 - \\dfrac{{{x}^2}}{{{A}^2}}$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$KE/E = {latex_expr(frac)}$."},
                ],
                "verification_note": f"sympy: 1 - x^2/A^2 = {frac} (x={x}, A={A}).",
            },
        }


class P03SHMPhaseVelocity(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET-2023 Q54 / JELET-2025 Q59: SHM phase and
    velocity relations)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "shm_phase_velocity"
    difficulty = "hard"; tags = ["laws-of-motion", "shm", "phase"]

    def make(self, rng: SeededRNG):
        # equilibrium -> nearest extreme: |x| runs 0 -> A (= dx) and the
        # speed runs omega*A -> 0 (= dv), so omega = dv/dx, T = 2*pi*dx/dv.
        dx = sp.Integer(rng.choice([1, 4, 9, 16, 25]))
        dv = sp.Integer(rng.choice([4, 9, 16, 25]))
        w = sp.simplify(dv / dx)             # may be fractional
        T = sp.simplify(2 * sp.pi * dx / dv)
        # options: T, T/2, 2T, 3T/2 — distinct for dv != dx etc.
        values = p03_values(T, [T / 2, 2 * T, 3 * T / 2], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A particle executes SHM. As it moves from the equilibrium "
                f"position to the nearest extreme position, the magnitude of "
                f"its displacement from equilibrium changes by "
                f"$\\Delta x = {dx}\\,\\text{{cm}}$ and its speed changes by "
                f"$\\Delta v = {dv}\\,\\text{{cm/s}}$. The time period of the SHM is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Between equilibrium and an extreme: "
                                   "$\\Delta x = A$, $\\Delta v = \\omega A$, "
                                   "so $\\omega = \\Delta v/\\Delta x$; "
                                   "$T = 2\\pi/\\omega$."),
                "steps": [
                    {"stepNumber": 1, "title": "Extract omega",
                     "bodyLatex": (f"$v_{{eq}}=\\omega A$, $v_{{ext}}=0$, so "
                                   f"$\\omega = \\dfrac{{\\Delta v}}{{\\Delta x}} = "
                                   f"\\dfrac{{{dv}}}{{{dx}}}\\,\\text{{rad/s}}$.")},
                    {"stepNumber": 2, "title": "Period",
                     "bodyLatex": (f"$T = \\dfrac{{2\\pi}}{{\\omega}} = "
                                   f"{latex_expr(T)}\\,\\text{{s}}$.")},
                ],
                "verification_note": f"sympy: T = 2*pi*dx/dv = {T} (w={w}).",
            },
        }


class P03PendulumPeriodRatio(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET-2024 Q64 pendulum length-period ratio;
    JELET-2026 Q41 pendulum dimensions family)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "pendulum_period_ratio"
    difficulty = "medium"; tags = ["laws-of-motion", "pendulum", "shm"]

    def make(self, rng: SeededRNG):
        # T1/T2 = sqrt(L1/L2); options r, 1/r, r^2, 1/r^2 differ for
        # perfect-square ratios with L1 != L2.
        pairs = [(16, 4), (4, 16), (9, 4), (4, 9), (25, 9), (9, 25),
                 (36, 16), (16, 36), (64, 9), (9, 64), (25, 4), (4, 25)]
        L1, L2 = rng.choice(pairs)
        L1, L2 = sp.Integer(L1), sp.Integer(L2)
        if L1 == L2:
            raise AssertionError("pool guard")
        r = sp.sqrt(sp.Rational(L1, L2))
        values = p03_values(r, [1 / r, sp.Rational(L1, L2),
                                sp.Rational(L2, L1)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The lengths of two simple pendulums are $L_1={L1}\\,\\text{{cm}}$ "
                f"and $L_2={L2}\\,\\text{{cm}}$. The ratio of their time periods "
                f"$T_1/T_2$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("$T = 2\\pi\\sqrt{L/g}$, so "
                                   "$T_1/T_2 = \\sqrt{L_1/L_2}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Period scales as sqrt(L)",
                     "bodyLatex": (f"$\\dfrac{{T_1}}{{T_2}} = "
                                   f"\\sqrt{{\\dfrac{{{L1}}}{{{L2}}}}}$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$T_1/T_2 = {latex_expr(r)}$."},
                ],
                "verification_note": f"sympy: T1/T2 = sqrt(L1/L2) = {r}.",
            },
        }


class P03TableFrictionPulley(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET-2025 Q67 pulley with friction on the
    table-block; system acceleration with opposing friction)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "table_friction_pulley"
    difficulty = "hard"; tags = ["laws-of-motion", "pulley", "friction"]

    def make(self, rng: SeededRNG):
        # a = (m2 - mu*m1)g/(m1+m2) with m2 > mu*m1; options a, m2g/S,
        # (m2+mu*m1)g/S, g — all distinct (mu in (0,1), m1 != m2 guards).
        combos = [(6, 4, "1/3"), (6, 4, "1/2"), (8, 4, "1/4"), (9, 4, "1/3"),
                  (9, 6, "1/3"), (10, 4, "1/4"), (12, 6, "1/6"), (12, 6, "1/4"),
                  (9, 3, "1/4"), (8, 6, "1/4"), (14, 4, "1/6"),
                  (10, 6, "1/5"), (15, 6, "1/6"), (15, 5, "1/4"), (12, 4, "1/6")]
        m1, m2, mu_s = rng.choice(combos)
        m1, m2 = sp.Integer(m1), sp.Integer(m2)
        mu = sp.Rational(mu_s)
        if m1 == m2 or not bool(mu * m1 < m2):
            raise AssertionError("pool guard")
        S = m1 + m2
        a = sp.simplify((m2 - mu * m1) * G / S)
        values = p03_values(a, [m2 * G / S, (m2 + mu * m1) * G / S, G],
                            positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A block of mass $m_1={m1}\\,\\text{{kg}}$ on a rough horizontal "
                f"table ($\\mu={latex_expr(mu)}$) is joined by a light string over "
                f"a frictionless pulley to a hanging mass $m_2={m2}\\,\\text{{kg}}$ "
                f"(take $g=10\\,\\text{{m/s}}^2$). The common acceleration of the "
                f"system is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Driving weight $m_2g$ minus friction "
                                   "$\\mu m_1 g$ over the total mass."),
                "steps": [
                    {"stepNumber": 1, "title": "Net driving force",
                     "bodyLatex": (f"$a = \\dfrac{{(m_2 - \\mu m_1)g}}"
                                   f"{{{S}}}$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$a = {latex_expr(a)}\\,\\text{{m/s}}^2$."},
                ],
                "verification_note": f"sympy: a = (m2 - mu*m1)*g/S = {a}.",
            },
        }


class P03NetForceFromMotion(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET-2023 Q42: identify force from motion
    relations)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "net_force_from_motion"
    difficulty = "medium"; tags = ["laws-of-motion", "force", "kinematics"]

    def make(self, rng: SeededRNG):
        # x = p*t^2 + q*t + r (SI units) -> a = 2p, F = 2*m*p. q chosen
        # outside {p, 3p} keeps every distractor distinct.
        m = sp.Integer(rng.choice([1, 2, 3, 4, 5, 6, 8, 10]))
        p = sp.Integer(rng.choice([2, 3, 4, 5]))
        qs = [q for q in (1, 2, 3, 4, 5, 6, 7, 8) if q != p and q != 3 * p]
        q = sp.Integer(rng.choice(qs))
        r = sp.Integer(rng.choice([0, 1, 2, 5, 7]))
        F = sp.Integer(2 * m * p)
        values = p03_values(F, [m * p, 4 * m * p, m * (p + q)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body of mass $m={m}\\,\\text{{kg}}$ moves along the x-axis so "
                f"that its position (in metres) at time $t$ (seconds) is "
                f"$x = {p}t^2 + {q}t + {r}$. The net force acting on it is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Differentiate twice: $a = d^2x/dt^2 = 2p$, "
                                   "then $F = ma$."),
                "steps": [
                    {"stepNumber": 1, "title": "Acceleration from position",
                     "bodyLatex": (f"$v = {2 * p}t + {q}$, $a = {2 * p}\\,\\text{{m/s}}^2$.")},
                    {"stepNumber": 2, "title": "Newton's second law",
                     "bodyLatex": f"$F = {m}\\cdot{2 * p} = {F}\\,\\text{{N}}$."},
                ],
                "verification_note": f"sympy: F = 2*m*p = {F} (q={q} not in {{p, 3p}}).",
            },
        }


class P03InclineFrictionAccel(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET-2024 Q67 block-on-incline friction;
    JELET legacy incline-slide exemplars)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "incline_friction_acceleration"
    difficulty = "hard"; tags = ["laws-of-motion", "friction", "incline"]

    def make(self, rng: SeededRNG):
        # a = g(sin t - mu cos t) > 0 with (sin, cos) = (0.6, 0.8) or
        # (0.8, 0.6) — printed as decimals so the SPEC can read them.
        mu_pool = [sp.Rational(1, 4), sp.Rational(1, 3),
                   sp.Rational(1, 2), sp.Rational(2, 3), sp.Rational(3, 4)]
        pair = rng.choice([(sp.Rational(3, 5), sp.Rational(4, 5)),
                           (sp.Rational(4, 5), sp.Rational(3, 5))])
        sin_t, cos_t = pair
        for _ in range(12):
            mu = rng.choice(mu_pool)
            if bool(G * (sin_t - mu * cos_t) > 0):
                break
        else:
            raise AssertionError("pool guard")
        a = sp.nsimplify(G * (sin_t - mu * cos_t))
        cands = [G * sin_t, G * (sin_t + mu * cos_t), mu * G * sin_t]
        values = p03_values(a, cands, positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A block slides down a rough incline of inclination $\\theta$ "
                f"with $\\sin\\theta={float(sin_t)}$ and "
                f"$\\cos\\theta={float(cos_t)}$. The coefficient of kinetic "
                f"friction is $\\mu={latex_expr(mu)}$ (take "
                f"$g=10\\,\\text{{m/s}}^2$). Its acceleration down the incline is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Down the plane: $ma = mg\\sin\\theta - "
                                   "\\mu mg\\cos\\theta$."),
                "steps": [
                    {"stepNumber": 1, "title": "Forces along the plane",
                     "bodyLatex": (f"$a = g(\\sin\\theta - \\mu\\cos\\theta) = "
                                   f"10({float(sin_t)} - {latex_expr(mu)}"
                                   f"\\cdot{float(cos_t)})$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$a = {latex_expr(a)}\\,\\text{{m/s}}^2$."},
                ],
                "verification_note": (f"sympy: a = g*(sin - mu*cos) = {a} "
                                      f"(mu={mu})."),
            },
        }

class P03PendulumEnergyMax(BaseGenerator):
    """Tier 2 — modelled (conservation of energy in a pendulum swing;
    companion to the PYQ-backed pendulum family, JELET-2024 Q64)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "pendulum_energy_max"
    difficulty = "medium"; tags = ["laws-of-motion", "pendulum", "energy"]

    def make(self, rng: SeededRNG):
        # released from rest at height h: v_max = sqrt(2*g*h); factors
        # {1, 1/sqrt(2), sqrt(2), 2} on sqrt(2gh) never collide for h > 0.
        h = rng.choice([0.05, 0.1, 0.2, 0.4, 0.5, 0.8, 1.0, 1.6, 2.0, 3.2])
        v = sp.sqrt(2 * G * sp.nsimplify(h))   # exact; stem keeps decimal h
        values = p03_values(v, [v / sp.sqrt(2), v * sp.sqrt(2), 2 * v],
                            positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A simple pendulum is released from rest with its bob raised "
                f"through a vertical height $h={h}\\,\\text{{m}}$ above "
                f"the lowest point (take $g=10\\,\\text{{m/s}}^2$). The maximum "
                f"speed of the bob during the swing is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Energy is conserved: $mgh = \\tfrac12 mv^2$ "
                                   "at the lowest point."),
                "steps": [
                    {"stepNumber": 1, "title": "Energy balance",
                     "bodyLatex": (f"$v = \\sqrt{{2gh}} = \\sqrt{{2\\cdot10"
                                   f"\\cdot{latex_expr(h)}}}$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$v = {latex_expr(v)}\\,\\text{{m/s}}$."},
                ],
                "verification_note": f"sympy: v = sqrt(2*g*h) = {v}.",
            },
        }


class P03SHMSuperposition(BaseGenerator):
    """Tier 2 — modelled (resultant amplitude of two SHM oscillations with a
    phase difference; companion to the PYQ-backed SHM family)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "shm_superposition"
    difficulty = "hard"; tags = ["laws-of-motion", "shm", "superposition"]

    # (A1, A2) pools — for every pair all four option values differ:
    # A != A1+A2 != |A1-A2| != sqrt(A1^2+A2^2) != A (verified by exact
    # arithmetic; A1 != A2 and A1*A2 > 0 guarantees the strict chain).
    _POOLS = [(3, 5), (5, 3), (7, 8), (8, 7), (5, 16), (16, 5),
              (9, 15), (15, 9), (6, 10), (10, 6)]

    def make(self, rng: SeededRNG):
        A1, A2 = rng.choice(self._POOLS)
        A1, A2 = sp.Integer(A1), sp.Integer(A2)
        A = sp.sqrt(A1**2 + A2**2 + A1 * A2)
        vals = [A, A1 + A2, abs(A1 - A2), sp.sqrt(A1**2 + A2**2)]
        keep = p03_values(vals[0], vals[1:], positive=True)
        if len(set(str(v) for v in keep)) < 4:
            raise AssertionError("pool guard")
        options, correct = build_options(rng, keep, [0])
        return {
            "stem": (
                f"Two simple harmonic motions along the same line have amplitudes "
                f"$A_1={A1}\\,\\text{{cm}}$ and $A_2={A2}\\,\\text{{cm}}$ with a "
                f"phase difference of $60^\\circ$. The amplitude of the resultant "
                f"motion is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Phasor sum at $\\phi=60^\\circ$: "
                                   "$A = \\sqrt{A_1^2 + A_2^2 + A_1A_2}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Cosine-law phasor addition",
                     "bodyLatex": (f"$A^2 = A_1^2 + A_2^2 + 2A_1A_2\\cos60^\\circ "
                                   f"= A_1^2 + A_2^2 + A_1A_2$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$A = {latex_expr(A)}\\,\\text{{cm}}$."},
                ],
                "verification_note": f"sympy: A = sqrt(A1^2+A2^2+A1*A2) = {A}.",
            },
        }


class P03ConstraintMovablePulley(BaseGenerator):
    """Tier 2 — modelled (movable-pulley constraint and accelerating frame;
    companion to the PYQ-backed pulley family, JELET-2024 Q54)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "constraint_movable_pulley"
    difficulty = "hard"; tags = ["laws-of-motion", "pulley", "constraint"]

    def make(self, rng: SeededRNG):
        # F pulls one end; pulley carries mass m: 2F - mg = m*a when
        # a = 2F/m - g > 0. Pools avoid F = mg/2 and F = mg (options equal
        # g and key equal F/m respectively in those degenerate cases).
        m = sp.Integer(rng.choice([2, 4, 5, 6]))
        Fs = [F for F in (6, 8, 9, 10, 12, 15, 16, 18, 20, 24, 25, 30, 36, 40)
              if F not in (m * G // 2, m * G)]
        F = sp.Integer(rng.choice(Fs))
        a = sp.simplify(2 * F / m - G)
        if not bool(a > 0):
            raise AssertionError("pool guard")
        values = p03_values(a, [F / m, 2 * F / m, G], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A light rope is fixed at one end, passes under a movable "
                f"pulley carrying a block of mass $m={m}\\,\\text{{kg}}$, and its "
                f"free end is pulled upward with force $F={F}\\,\\text{{N}}$ (take "
                f"$g=10\\,\\text{{m/s}}^2$). The upward acceleration of the block "
                f"is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("The pulley feels $2F$ upward and $mg$ "
                                   "downward on the block mass: "
                                   "$a = 2F/m - g$."),
                "steps": [
                    {"stepNumber": 1, "title": "Constraint and Newton's law",
                     "bodyLatex": (f"$ma = 2F - mg \\Rightarrow a = "
                                   f"\\dfrac{{2\\cdot{F}}}{{{m}}} - 10$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$a = {latex_expr(a)}\\,\\text{{m/s}}^2$."},
                ],
                "verification_note": f"sympy: a = 2*F/m - g = {a}.",
            },
        }


class P03ResultantTwoForces(BaseGenerator):
    """Tier 2 — modelled (resultant of two perpendicular forces; companion to
    the PYQ-backed force-addition family, JELET-2023 Q42)."""

    unit_id = "P03"; subject_id = "PHYS"; template = "resultant_two_forces"
    difficulty = "easy"; tags = ["laws-of-motion", "force", "resultant"]

    # Pythagorean (F1, F2) pools with F1 != F2 and F1+F2, |F1-F2|, max
    # all different from R = sqrt(F1^2+F2^2) (strict for positive legs).
    _TRIPLES = [(3, 4), (6, 8), (5, 12), (9, 12), (8, 15), (12, 16),
                (10, 24), (7, 24), (20, 21), (9, 40), (15, 20), (11, 60)]

    def make(self, rng: SeededRNG):
        F1, F2 = rng.choice(self._TRIPLES)
        F1, F2 = sp.Integer(F1), sp.Integer(F2)
        R = sp.sqrt(F1**2 + F2**2)
        values = p03_values(R, [F1 + F2, abs(F1 - F2), max(F1, F2)],
                            positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Two forces of magnitudes $F_1={F1}\\,\\text{{N}}$ and "
                f"$F_2={F2}\\,\\text{{N}}$ act at a point at right angles to each "
                f"other. The magnitude of their resultant is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Perpendicular forces add vectorially: "
                                   "$R = \\sqrt{F_1^2 + F_2^2}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Pythagoras for vectors",
                     "bodyLatex": (f"$R = \\sqrt{{{F1}^2 + {F2}^2}}$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$R = {latex_expr(R)}\\,\\text{{N}}$."},
                ],
                "verification_note": f"sympy: R = sqrt(F1^2+F2^2) = {R}.",
            },
        }
