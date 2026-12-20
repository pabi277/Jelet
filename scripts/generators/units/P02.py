"""P02 · Kinematics — SymPy-verified procedural generators.

1D motion (equations of motion, turning points, relative velocity, multi-phase
and drop-chain problems), projectile motion in a plane (range/height ratios,
direction angles, apex energy, incline impacts, angular momentum), circular
motion (angular kinematics, vertical circles, banked roads, drum walls,
turn pendulums) and velocity composition. All answers are exact values
derived with sympy; g = 10 m/s^2 wherever gravity is used.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, build_options_text, latex_expr

G = sp.Integer(10)


def p02_values(ans, cands, positive=False):
    """[ans] + up to three distinct modelled slips; near-miss fill if needed.

    Mirrors the guide's `_distinct_wrong` discipline without importing across
    unit modules. `positive=True` drops non-positive slips so impossible
    options (negative heights/times) are never offered.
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


def p02_fmt(r) -> str:
    """Plain-string rendering for stems: integers plain, decimals trimmed."""
    r = sp.nsimplify(r)
    if r.is_integer:
        return str(int(r))
    s = str(float(r))
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s


def p02_sin(deg) -> sp.Expr:
    """sin of an integer degree angle, exact for the special angles used."""
    return sp.sin(sp.pi * sp.Integer(deg) / 180)


def p02_cos(deg) -> sp.Expr:
    return sp.cos(sp.pi * sp.Integer(deg) / 180)


class P02FinalVelocity(BaseGenerator):
    unit_id = "P02"; subject_id = "PHYS"; template = "kinematics_final_velocity"
    difficulty = "easy"; tags = ["kinematics", "velocity"]

    def make(self, rng: SeededRNG):
        u = sp.Integer(rng.choice([2, 4, 6, 8, 10, 12]))
        a = sp.Integer(rng.choice([1, 2, 3, 4]))
        t = sp.Integer(rng.choice([2, 3, 4, 5]))
        v = sp.simplify(u + a * t)
        values = [v, u - a * t, a * t, v + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [v, v + 1, v - 1, v + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body starts with velocity $u={u}\\,\\text{{m/s}}$ and accelerates at "
                f"$a={a}\\,\\text{{m/s}}^2$ for $t={t}\\,\\text{{s}}$. Its final velocity $v$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$v=u+at$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply v = u + at",
                     "bodyLatex": f"$v = {u} + {a}\\cdot{t} = {latex_expr(v)}\\,\\text{{m/s}}$."},
                ],
                "verification_note": f"sympy: v = u + a*t = {v}.",
            },
        }


class P02Displacement(BaseGenerator):
    unit_id = "P02"; subject_id = "PHYS"; template = "kinematics_displacement"
    difficulty = "medium"; tags = ["kinematics", "displacement"]

    def make(self, rng: SeededRNG):
        u = sp.Integer(rng.choice([2, 4, 6]))
        a = sp.Integer(rng.choice([1, 2, 3]))
        t = sp.Integer(rng.choice([2, 3, 4]))
        s = sp.simplify(u * t + a * t**2 / 2)
        values = [s, u * t, a * t**2, s + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [s, s + 1, s - 1, s + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body starts with velocity $u={u}\\,\\text{{m/s}}$ and accelerates at "
                f"$a={a}\\,\\text{{m/s}}^2$ for $t={t}\\,\\text{{s}}$. Its displacement $s$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$s=ut+\\dfrac{1}{2}at^2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply s = ut + at²/2",
                     "bodyLatex": f"$s = {u}\cdot{t} + \\frac{{a\cdot t^2}}{{2}} = {latex_expr(s)}\,\\text{{m}}$."},
                ],
                "verification_note": f"sympy: s = u*t + a*t^2/2 = {s}.",
            },
        }


class P02Acceleration(BaseGenerator):
    unit_id = "P02"; subject_id = "PHYS"; template = "kinematics_acceleration"
    difficulty = "easy"; tags = ["kinematics", "acceleration"]

    def make(self, rng: SeededRNG):
        v = sp.Integer(rng.choice([10, 12, 14, 16, 18, 20]))
        u = sp.Integer(rng.choice([2, 4, 6, 8, 10]))
        t = sp.Integer(rng.choice([2, 4, 5]))
        a = sp.simplify((v - u) / t)
        values = [a, (v + u) / t, v - u, a + 1]
        if len({sp.simplify(val) for val in values}) < 4:
            values = [a, a + 1, a - 1, a + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body accelerates uniformly from $u={u}\\,\\text{{m/s}}$ to $v={v}\\,\\text{{m/s}}$ "
                f"in $t={t}\\,\\text{{s}}$. Its acceleration $a$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$a=\\dfrac{v-u}{t}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply a = (v-u)/t",
                     "bodyLatex": f"$a = \\frac{{{v}-{u}}}{{{t}}} = {latex_expr(a)}\\,\\text{{m/s}}^2$."},
                ],
                "verification_note": f"sympy: a = (v-u)/t = {a}.",
            },
        }


class P02AverageVelocity(BaseGenerator):
    unit_id = "P02"; subject_id = "PHYS"; template = "kinematics_avg_velocity"
    difficulty = "easy"; tags = ["kinematics", "velocity"]

    def make(self, rng: SeededRNG):
        u = sp.Integer(rng.choice([2, 4, 6, 8]))
        v = sp.Integer(rng.choice([10, 12, 14, 16]))
        if v <= u:
            raise AssertionError("avg velocity: v <= u")
        avg = sp.simplify((u + v) / 2)
        values = [avg, v - u, u + v, avg + 1]
        if len({sp.simplify(val) for val in values}) < 4:
            values = [avg, avg + 1, avg - 1, avg + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body moves with uniform acceleration from $u={u}\\,\\text{{m/s}}$ to "
                f"$v={v}\\,\\text{{m/s}}$. Its average velocity is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For uniform acceleration, $v_{avg}=\\dfrac{u+v}{2}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Average of initial and final",
                     "bodyLatex": f"$v_{{avg}} = \\frac{{{u}+{v}}}{{2}} = {latex_expr(avg)}\\,\\text{{m/s}}$."},
                ],
                "verification_note": f"sympy: v_avg = (u+v)/2 = {avg}.",
            },
        }


class P02NthSecondDisplacement(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-006, nth-second displacement
    S_n = u + a(2n-1)/2 combined with a follow-up momentum ratio)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "nth_second_displacement"
    difficulty = "medium"; tags = ["kinematics", "equations-of-motion"]

    def make(self, rng: SeededRNG):
        u = sp.Integer(rng.choice([2, 4, 6, 8, 10, 12]))
        a = sp.Integer(rng.choice([1, 2, 3, 4, 6]))
        n = sp.Integer(rng.choice([3, 4, 5, 7, 9, 10]))
        ans = sp.simplify(u + a * (2 * n - 1) / 2)
        values = p02_values(ans, [u + a * n, u + a * (2 * n - 1),
                                 u + a * (n - 1), u + a * (n + 1)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A particle starts with velocity $u={u}\\,\\text{{m/s}}$ and "
                f"accelerates uniformly at $a={a}\\,\\text{{m/s}}^2$. The "
                f"distance it covers during the $n$-th second ($n={n}$) is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$S_n = u + \\dfrac{a}{2}(2n-1)$ (nth-second formula).",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the nth-second formula",
                     "bodyLatex": (f"$S_n = {u} + \\dfrac{{{a}}}{{2}}"
                                   f"\\cdot({2 * n} - 1) = {latex_expr(ans)}"
                                   f"\\,\\text{{m}}$.")},
                ],
                "verification_note": f"sympy: S_n = u + a(2n-1)/2 = {ans}.",
            },
        }


class P02XofTAnalysis(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-022: acceleration read off a
    polynomial displacement law x(t); companion trace JEE-001)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "x_of_t_analysis"
    difficulty = "medium"; tags = ["kinematics", "graphs"]

    def make(self, rng: SeededRNG):
        p = sp.Integer(rng.choice([1, 2, 3, 4]))
        q = sp.Integer(rng.choice([2, 4, 6, 8, 10]))
        t0 = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        ans = sp.simplify(6 * p * t0 + 2 * q)
        vel = sp.simplify(3 * p * t0 ** 2 + 2 * q * t0)
        values = p02_values(ans, [vel, 6 * p * t0, sp.Integer(3) * p * t0 + 2 * q],
                            positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A particle moves along the $x$-axis with $x(t) = p t^{{3}} + "
                f"q t^{{2}}$ where $p={p}$ and $q={q}$ (SI). Its acceleration "
                f"at $t=t_0={t0}\\,\\text{{s}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$a(t) = \\dfrac{d^2 x}{dt^2} = 6pt + 2q$.",
                "steps": [
                    {"stepNumber": 1, "title": "Differentiate twice",
                     "bodyLatex": (f"$v = 3p t^2 + 2q t$ and "
                                   f"$a = 6p t + 2q$.")},
                    {"stepNumber": 2, "title": "Evaluate at the given time",
                     "bodyLatex": (f"$a({t0}) = 6\\cdot{p}\\cdot{t0} + "
                                   f"2\\cdot{q} = {latex_expr(ans)}\\,"
                                   f"\\text{{m/s}}^2$.")},
                ],
                "verification_note": f"sympy: a(t0) = 6*p*t0 + 2*q = {ans}.",
            },
        }


class P02TurningPointTime(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-001: turning point where
    v(t) = 0 for a polynomial x(t))."""

    unit_id = "P02"; subject_id = "PHYS"; template = "turning_point_time"
    difficulty = "medium"; tags = ["kinematics", "graphs"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        b = sp.Integer(rng.choice([6, 8, 10, 12, 16, 20, 24]))
        ans = sp.Rational(b, 2 * a)
        values = p02_values(ans, [sp.Rational(b, a), sp.Rational(b, 4 * a),
                                 sp.Rational(2 * b, a), sp.Rational(a, b)],
                            positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A particle moves along the $x$-axis with $x(t) = a t^{{2}} - "
                f"b t$ where $a={a}$ and $b={b}$ (SI). The time at which the "
                f"particle momentarily comes to rest (turning point) is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$v = \\dfrac{dx}{dt} = 2at - b$; the turning point solves $v = 0$.",
                "steps": [
                    {"stepNumber": 1, "title": "Set the velocity to zero",
                     "bodyLatex": (f"$2a t - b = 0 \\Rightarrow t = "
                                   f"\\dfrac{{b}}{{2a}}$.")},
                    {"stepNumber": 2, "title": "Substitute the values",
                     "bodyLatex": (f"$t = \\dfrac{{{b}}}{{2\\cdot{a}}} = "
                                   f"{latex_expr(ans)}\\,\\text{{s}}$.")},
                ],
                "verification_note": f"sympy: t = b/(2a) = {ans}.",
            },
        }


class P02StoppingDistance(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE-SOLVED-091 (2024): braking distance from
    v^2 = u^2 - 2as)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "stopping_distance"
    difficulty = "easy"; tags = ["kinematics", "equations-of-motion"]

    def make(self, rng: SeededRNG):
        u = sp.Integer(rng.choice([10, 20, 30, 40, 50, 60]))
        a = sp.Integer(rng.choice([2, 4, 5, 8, 10]))
        ans = sp.simplify(u ** 2 / (2 * a))
        values = p02_values(ans, [sp.Rational(u ** 2, a), sp.Rational(u, a),
                                 sp.Rational(u ** 2, 4 * a)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A vehicle moving at $u={u}\\,\\text{{m/s}}$ brakes with a "
                f"deceleration of $a={a}\\,\\text{{m/s}}^2$. The distance "
                f"covered before it comes to rest is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$v^2 = u^2 - 2as$ with $v = 0$ gives $s = \\dfrac{u^2}{2a}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply v^2 = u^2 - 2as",
                     "bodyLatex": (f"$0 = {u}^2 - 2\\cdot{a}\\cdot s "
                                   f"\\Rightarrow s = \\dfrac{{{u}^2}}"
                                   f"{{2\\cdot{a}}} = {latex_expr(ans)}"
                                   f"\\,\\text{{m}}$.")},
                ],
                "verification_note": f"sympy: s = u^2/(2a) = {ans}.",
            },
        }


class P02VerticalThrowHeight(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE-SOLVED-108 (2017): maximum height of a
    vertical throw, H = u^2/2g)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "vertical_throw_height"
    difficulty = "easy"; tags = ["kinematics", "vertical-motion"]

    def make(self, rng: SeededRNG):
        u = sp.Integer(rng.choice([10, 20, 30, 40, 50, 60, 80]))
        ans = sp.simplify(u ** 2 / (2 * G))
        values = p02_values(ans, [sp.Rational(u ** 2, G), sp.Rational(u ** 2, 4 * G),
                                 sp.Rational(5 * u, G)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A ball is thrown vertically upward with speed $u={u}\\,"
                f"\\text{{m/s}}$ (take $g = 10\\,\\text{{m/s}}^2$). The "
                f"maximum height it reaches is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "At the top $v = 0$, so $v^2 = u^2 - 2gH$ gives $H = \\dfrac{u^2}{2g}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply v^2 = u^2 - 2gH",
                     "bodyLatex": (f"$0 = {u}^2 - 2\\cdot10\\cdot H "
                                   f"\\Rightarrow H = \\dfrac{{{u}^2}}"
                                   f"{{20}} = {latex_expr(ans)}\\,"
                                   f"\\text{{m}}$.")},
                ],
                "verification_note": f"sympy: H = u^2/(2g) = {ans}.",
            },
        }


class P02FreeFallSpeedHeight(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-005: height at which the speed
    of a dropped body takes a given value, v^2 = 2gy)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "free_fall_speed_height"
    difficulty = "easy"; tags = ["kinematics", "vertical-motion"]

    def make(self, rng: SeededRNG):
        H = sp.Integer(rng.choice([50, 80, 100, 120, 180, 200]))
        v = sp.Integer(rng.choice([10, 20, 30, 40]))
        fall = sp.simplify(v ** 2 / (2 * G))
        assert fall < H, (H, v)
        ans = sp.simplify(H - fall)
        values = p02_values(ans, [fall, sp.simplify(H + fall), sp.simplify(H - fall / 2)],
                            positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A ball is dropped from rest from a height $H={H}\\,"
                f"\\text{{m}}$ (take $g = 10\\,\\text{{m/s}}^2$). The height "
                f"above the ground at which its speed is $v={v}\\,"
                f"\\text{{m/s}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$v^2 = 2gy$ for the fall from rest, so the height above ground is $H - v^2/2g$.",
                "steps": [
                    {"stepNumber": 1, "title": "Distance already fallen",
                     "bodyLatex": (f"$y = \\dfrac{{v^2}}{{2g}} = "
                                   f"\\dfrac{{{v}^2}}{{20}} = "
                                   f"{latex_expr(fall)}\\,\\text{{m}}$.")},
                    {"stepNumber": 2, "title": "Height above ground",
                     "bodyLatex": (f"$h = H - y = {H} - {latex_expr(fall)} = "
                                   f"{latex_expr(ans)}\\,\\text{{m}}$.")},
                ],
                "verification_note": f"sympy: h = H - v^2/(2g) = {ans}.",
            },
        }


class P02FreeFallCarrier(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-004: stone dropped from a
    rising balloon; find the balloon's height when the stone lands)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "free_fall_from_carrier"
    difficulty = "hard"; tags = ["kinematics", "vertical-motion", "relative-motion"]

    def make(self, rng: SeededRNG):
        tf = sp.Integer(rng.choice([3, 4, 5, 6]))
        vb = sp.Integer(rng.choice([5, 10, 15, 20, 25]))
        h0 = sp.simplify(5 * tf ** 2 - vb * tf)   # g = 10: h0 = g tf^2/2 - vb*tf
        assert h0 > 0, (tf, vb)
        disc = sp.simplify(vb ** 2 + 2 * G * h0)
        t = sp.simplify((vb + sp.sqrt(disc)) / G)
        assert t == tf, (t, tf)
        ans = sp.simplify(h0 + vb * t)
        values = p02_values(ans, [2 * h0, sp.simplify(h0 + vb * sp.sqrt(h0 / 5)), h0],
                            positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A balloon rises vertically with constant speed $v_b={vb}\\,"
                f"\\text{{m/s}}$. When it is at a height $h_0={h0}\\,"
                f"\\text{{m}}$ a stone is dropped from it (take $g = 10\\,"
                f"\\text{{m/s}}^2$). The height of the balloon from the "
                f"ground at the instant the stone strikes the ground is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("The stone keeps the upward speed $v_b$; "
                                   "the fall time solves $-h_0 = v_b t - "
                                   "\\tfrac{1}{2} g t^2$, then the balloon "
                                   "rises $v_b t$ more."),
                "steps": [
                    {"stepNumber": 1, "title": "Time of flight of the stone",
                     "bodyLatex": (f"$-\\!{h0} = {vb}\\,t - 5t^2 \\Rightarrow "
                                   f"t = \\dfrac{{{vb} + \\sqrt{{{vb}^2 + "
                                   f"20\\cdot{h0}}}}}{{10}} = {latex_expr(t)}"
                                   f"\\,\\text{{s}}$.")},
                    {"stepNumber": 2, "title": "Balloon's rise in that time",
                     "bodyLatex": (f"$h = h_0 + v_b t = {h0} + {vb}\\cdot"
                                   f"{latex_expr(t)} = {latex_expr(ans)}\\,"
                                   f"\\text{{m}}$.")},
                ],
                "verification_note": f"sympy: t = (v_b + sqrt(v_b^2+20 h0))/10 = {t}; h = {ans}.",
            },
        }


class P02RelativeVelocityPursuit(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-003: stone thrown forward from
    one moving car toward another; speed relative to the target car)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "relative_velocity_pursuit"
    difficulty = "medium"; tags = ["kinematics", "relative-velocity"]

    def make(self, rng: SeededRNG):
        uA = sp.Integer(rng.choice([20, 25, 30, 40]))
        uB = sp.Integer(rng.choice([5, 10, 15]))
        v = sp.Integer(rng.choice([20, 30, 40, 50, 60]))
        ans = sp.simplify(uB + v - uA)
        assert ans > 0, (uA, uB, v)
        values = p02_values(ans, [v, sp.simplify(uB + v), sp.simplify(uA + v)],
                            positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Car $A$ moves ahead at $u_A={uA}\\,\\text{{m/s}}$ and car "
                f"$B$ follows at $u_B={uB}\\,\\text{{m/s}}$, both along the "
                f"same straight line. A stone projected forward from $B$ "
                f"leaves it with speed $v={v}\\,\\text{{m/s}}$ relative to "
                f"$B$. The speed of the stone relative to car $A$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Speed relative to the ground is $u_B + v$; "
                                   "subtract $u_A$ for the speed relative to "
                                   "car $A$."),
                "steps": [
                    {"stepNumber": 1, "title": "Ground speed of the stone",
                     "bodyLatex": (f"$v_{{\\text{{ground}}}} = u_B + v = "
                                   f"{uB} + {v} = {sp.simplify(uB + v)}\\,"
                                   f"\\text{{m/s}}$.")},
                    {"stepNumber": 2, "title": "Go to car A's frame",
                     "bodyLatex": (f"$v_{{A}} = v_{{\\text{{ground}}}} - u_A "
                                   f"= {sp.simplify(uB + v)} - {uA} = "
                                   f"{latex_expr(ans)}\\,\\text{{m/s}}$.")},
                ],
                "verification_note": f"sympy: v_A = u_B + v - u_A = {ans}.",
            },
        }


class P02TwoPhaseMotion(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE-SOLVED-271 (2024): accelerate for t1 then
    cruise at the attained speed; total distance)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "two_phase_motion"
    difficulty = "medium"; tags = ["kinematics", "equations-of-motion"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        t1 = sp.Integer(rng.choice([5, 10, 12, 15, 20]))
        t2 = sp.Integer(rng.choice([10, 20, 30, 40]))
        s1 = sp.Rational(a * t1 ** 2, 2)
        v1 = a * t1
        ans = sp.simplify(s1 + v1 * t2)
        values = p02_values(ans, [sp.simplify(v1 * t2), sp.simplify(s1 + t1 * t2),
                                 sp.simplify(sp.Rational(a, 2) * (t1 + t2) ** 2)],
                            positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A car starts from rest and accelerates at $a={a}\\,"
                f"\\text{{m/s}}^2$ for $t_1={t1}\\,\\text{{s}}$, then "
                f"continues at the attained speed for $t_2={t2}\\,"
                f"\\text{{s}}$. The total distance covered is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Distance = acceleration-phase distance "
                                   "$\\tfrac{1}{2}at_1^2$ plus cruise-phase "
                                   "distance $(at_1)t_2$."),
                "steps": [
                    {"stepNumber": 1, "title": "Acceleration phase",
                     "bodyLatex": (f"$s_1 = \\tfrac{{1}}{{2}}\\cdot{a}\\cdot"
                                   f"{t1}^2 = {latex_expr(s1)}\\,"
                                   f"\\text{{m}}$; final speed $v = "
                                   f"{a}\\cdot{t1} = {v1}\\,\\text{{m/s}}$.")},
                    {"stepNumber": 2, "title": "Cruise phase and total",
                     "bodyLatex": (f"$s_2 = {v1}\\cdot{t2} = {v1 * t2}\\,"
                                   f"\\text{{m}}$; $s = {latex_expr(s1)} + "
                                   f"{v1 * t2} = {latex_expr(ans)}\\,"
                                   f"\\text{{m}}$.")},
                ],
                "verification_note": f"sympy: s = a t1^2/2 + a t1 t2 = {ans}.",
            },
        }


class P02DropChainHeights(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-011: water drops at regular
    intervals; height of one drop when the first strikes the floor)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "drop_chain_heights"
    difficulty = "medium"; tags = ["kinematics", "vertical-motion"]

    PAIRS = [(3, "1"), (4, "1"), (5, "1"), (6, "1"), (8, "1"), (10, "1"),
             (4, "0.5"), (6, "0.5"), (8, "0.5"), (10, "0.5"),
             (4, "1.5"), (6, "1.5"), (8, "1.5"), (4, "2"), (6, "2")]

    def make(self, rng: SeededRNG):
        k, dt_str = rng.choice(self.PAIRS)
        dt = sp.Rational(dt_str)
        H = sp.simplify(5 * (k * dt) ** 2)      # fall time = k*dt, H = g T^2/2
        assert H.is_integer, (k, dt_str)
        H = sp.Integer(H)
        m = sp.Integer(rng.choice([2, 3, 4]))
        assert m <= k, (m, k)
        ans = sp.simplify(H - 5 * (m - 1) ** 2 * dt ** 2)
        assert ans > 0, (H, dt, m)
        values = p02_values(ans, [H, sp.simplify(H - 5 * m ** 2 * dt ** 2),
                                  sp.simplify(H - 5 * (m - 1) * dt ** 2)],
                            positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Water drops detach from a tap at fixed intervals of "
                f"$\\Delta t={dt_str}\\,\\text{{s}}$ from a height "
                f"$H={H}\\,\\text{{m}}$ above the floor ($g = 10\\,"
                f"\\text{{m/s}}^2$). The first drop strikes the floor "
                f"$k\\Delta t$ after it detaches ($k={k}$) — exactly when "
                f"the $(k+1)$-th drop begins to fall. At that instant, the "
                f"height above the floor of the drop that has been falling "
                f"for $(m-1)\\Delta t$ ($m={m}$) is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Every drop falls the same way, spaced "
                                   "$\\Delta t$ apart; the drop asked about "
                                   "has been falling $(m-1)\\Delta t$."),
                "steps": [
                    {"stepNumber": 1, "title": "Time already fallen",
                     "bodyLatex": (f"$t_m = (m - 1)\\Delta t = {m - 1} \\times "
                                   f"{dt_str} = {latex_expr((m - 1) * dt)}\\,"
                                   f"\\text{{s}}$.")},
                    {"stepNumber": 2, "title": "Its height above the floor",
                     "bodyLatex": (f"$h = H - \\tfrac{{1}}{{2}} g t_m^2 = "
                                   f"{H} - 5\\cdot{latex_expr((m - 1) * dt)}^2 "
                                   f"= {latex_expr(ans)}\\,\\text{{m}}$.")},
                ],
                "verification_note": (f"sympy: h = H - 5 (m-1)^2 dt^2 = {ans} "
                                      f"(H = 5 (k dt)^2 = {H})."),
            },
        }


class P02RiverBoatCrossing(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-007: boat crosses a river in
    minimum time — heading straight across — and drifts downstream)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "river_boat_crossing"
    difficulty = "medium"; tags = ["kinematics", "relative-velocity"]

    def make(self, rng: SeededRNG):
        w = sp.Integer(rng.choice([100, 150, 200, 300, 400]))
        vr = sp.Integer(rng.choice([3, 4, 5, 6, 8, 10]))
        vb = sp.Integer(rng.choice([10, 15, 20, 25, 30, 50]))
        ans = sp.simplify(vr * w / vb)
        values = p02_values(ans, [sp.simplify(w / vb), sp.simplify(vr * w / (2 * vb)),
                                  sp.simplify(2 * vr * w / vb)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A river $w={w}\\,\\text{{m}}$ wide flows at $v_r={vr}\\,"
                f"\\text{{m/s}}$. A boat heads straight across (perpendicular "
                f"to the bank) with speed $v_b={vb}\\,\\text{{m/s}}$ in "
                f"still water — the minimum-time crossing. The drift "
                f"downstream when it reaches the opposite bank is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Minimum time means heading perpendicular: "
                                   "$t = w/v_b$; the river carries the boat "
                                   "$v_r t$ downstream."),
                "steps": [
                    {"stepNumber": 1, "title": "Crossing time",
                     "bodyLatex": (f"$t = \\dfrac{{w}}{{v_b}} = "
                                   f"\\dfrac{{{w}}}{{{vb}}} = "
                                   f"{latex_expr(sp.Rational(w, vb))}\\,"
                                   f"\\text{{s}}$.")},
                    {"stepNumber": 2, "title": "Downstream drift",
                     "bodyLatex": (f"$d = v_r t = {vr} \\times "
                                   f"{latex_expr(sp.Rational(w, vb))} = "
                                   f"{latex_expr(ans)}\\,\\text{{m}}$.")},
                ],
                "verification_note": f"sympy: d = v_r w / v_b = {ans}.",
            },
        }


class P02ProjectileHeightAtTime(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-010: height of a projectile
    at a given instant before it lands)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "projectile_height_at_time"
    difficulty = "medium"; tags = ["kinematics", "projectile"]

    def make(self, rng: SeededRNG):
        u = sp.Integer(rng.choice([20, 30, 40, 50, 60]))
        th = sp.Integer(rng.choice([30, 45, 60]))
        vy = sp.simplify(u * p02_sin(th))
        t = sp.Integer(rng.choice([1, 2, 3]))
        assert t < sp.simplify(2 * vy / G), (u, th, t)   # still in flight
        ans = sp.simplify(vy * t - G * t ** 2 / 2)
        assert ans > 0, (u, th, t)
        values = p02_values(ans, [sp.simplify(vy * t + G * t ** 2 / 2),
                                  sp.simplify(u * t - G * t ** 2 / 2),
                                  sp.simplify(vy * t)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A projectile is launched with speed $u={u}\\,\\text{{m/s}}$ "
                f"at $\\theta={th}^\\circ$ to the horizontal (take $g = 10\\,"
                f"\\text{{m/s}}^2$). Its height above the launch level at "
                f"$t={t}\\,\\text{{s}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$y = u\\sin\\theta\\, t - \\tfrac{1}{2} g t^2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Vertical component",
                     "bodyLatex": (f"$u_y = u\\sin\\theta = {u}\\sin{th}^\\circ "
                                   f"= {latex_expr(vy)}\\,\\text{{m/s}}$.")},
                    {"stepNumber": 2, "title": "Height at time t",
                     "bodyLatex": (f"$y = {latex_expr(vy)}\\cdot{t} - 5\\cdot"
                                   f"{t}^2 = {latex_expr(ans)}\\,"
                                   f"\\text{{m}}$.")},
                ],
                "verification_note": f"sympy: y = u sin(theta) t - 5 t^2 = {ans}.",
            },
        }


class P02ProjectileDirectionAngle(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-008/JEE-013: direction of the
    velocity of a projectile at an instant, from its components)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "projectile_direction_angle"
    difficulty = "hard"; tags = ["kinematics", "projectile"]

    def make(self, rng: SeededRNG):
        u = sp.Integer(rng.choice([20, 40, 60, 80, 100]))
        th = sp.Integer(rng.choice([30, 45, 60]))
        t = sp.Integer(rng.choice([1, 2, 3, 4]))
        vy = sp.simplify(u * p02_sin(th))
        vx = sp.simplify(u * p02_cos(th))
        assert vy > G * t, (u, th, t)               # still rising: angle above horizontal
        ans = sp.simplify((vy - G * t) / vx)
        values = p02_values(ans, [sp.simplify((vy + G * t) / vx),
                                  sp.simplify(vy / vx),
                                  sp.simplify((vy - G * t) / vy)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A projectile is launched with speed $u={u}\\,\\text{{m/s}}$ "
                f"at $\\theta={th}^\\circ$ to the horizontal (take $g = 10\\,"
                f"\\text{{m/s}}^2$). At $t={t}\\,\\text{{s}}$, the tangent of "
                f"the angle its velocity makes with the horizontal is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$v_x = u\\cos\\theta$ is constant, $v_y = u\\sin\\theta - gt$; $\\tan\\phi = v_y/v_x$.",
                "steps": [
                    {"stepNumber": 1, "title": "Velocity components at t",
                     "bodyLatex": (f"$v_x = {latex_expr(vx)}\\,\\text{{m/s}}$, "
                                   f"$v_y = {latex_expr(vy)} - {10 * t} = "
                                   f"{latex_expr(vy - G * t)}\\,"
                                   f"\\text{{m/s}}$.")},
                    {"stepNumber": 2, "title": "Divide for the tangent",
                     "bodyLatex": (f"$\\tan\\phi = \\dfrac{{v_y}}{{v_x}} = "
                                   f"{latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: tan(phi) = (u sin(theta) - g t)/(u cos(theta)) = {ans}.",
            },
        }


class P02ProjectileRangeRatio(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-014: ratio of ranges of two
    projectiles at different angles with the same speed)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "projectile_range_ratio"
    difficulty = "hard"; tags = ["kinematics", "projectile"]

    PAIRS = [(15, 30), (15, 45), (30, 45), (45, 60), (45, 75),
             (30, 75), (75, 45), (60, 15), (75, 30), (15, 60)]

    def make(self, rng: SeededRNG):
        t1, t2 = rng.choice(self.PAIRS)
        r1 = p02_sin(2 * t1)
        r2 = p02_sin(2 * t2)
        ans = sp.simplify(r1 / r2)
        assert ans != 1, (t1, t2)
        # Distractors stay single-level radicals: sin(theta1)/sin(theta2)
        # with 15/75-degree angles simplifies to nested radicals the option
        # parser cannot evaluate, so the height-ratio confusion is used
        # instead (sin^2 ratio always reduces to a + b*sqrt(3) form).
        values = p02_values(ans, [sp.simplify(1 / ans),
                                  sp.simplify(p02_sin(t1) ** 2 / p02_sin(t2) ** 2),
                                  sp.simplify(ans / 2)],
                            positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Two projectiles are launched with the same speed at "
                f"$\\theta_1={t1}^\\circ$ and $\\theta_2={t2}^\\circ$ to the "
                f"horizontal. The ratio $R_1/R_2$ of their ranges is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$R = \\dfrac{u^2 \\sin 2\\theta}{g}$, so $R_1/R_2 = \\sin 2\\theta_1 / \\sin 2\\theta_2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Cancel the common factors",
                     "bodyLatex": (f"$\\dfrac{{R_1}}{{R_2}} = "
                                   f"\\dfrac{{\\sin(2\\cdot{t1}^\\circ)}}"
                                   f"{{\\sin(2\\cdot{t2}^\\circ)}}$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": (f"$= \\dfrac{{{latex_expr(r1)}}}"
                                   f"{{{latex_expr(r2)}}} = "
                                   f"{latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: R1/R2 = sin(2 t1)/sin(2 t2) = {ans}.",
            },
        }


class P02ProjectileHeightRatio(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-020 and JELET-2026 Q67: ratio
    of maximum heights of two projectiles at different angles)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "projectile_height_ratio"
    difficulty = "medium"; tags = ["kinematics", "projectile"]

    PAIRS = [(30, 60), (60, 30), (45, 30), (30, 45), (60, 45), (45, 60),
             (15, 45), (45, 15), (30, 15), (75, 45)]

    def make(self, rng: SeededRNG):
        t1, t2 = rng.choice(self.PAIRS)
        h1 = p02_sin(t1) ** 2
        h2 = p02_sin(t2) ** 2
        ans = sp.simplify(h1 / h2)
        assert ans != 1, (t1, t2)
        # Range-ratio confusion (sin 2theta form) and the complementary
        # cos^2 ratio — both single-level radicals for the angle pool.
        values = p02_values(ans, [sp.simplify(1 / ans),
                                  sp.simplify(p02_sin(2 * t1) / p02_sin(2 * t2)),
                                  sp.simplify(p02_cos(t1) ** 2 / p02_cos(t2) ** 2)],
                            positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Two projectiles are launched with the same speed at "
                f"$\\theta_1={t1}^\\circ$ and $\\theta_2={t2}^\\circ$ to the "
                f"horizontal. The ratio $H_1/H_2$ of their maximum heights is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$H = \\dfrac{u^2 \\sin^2\\theta}{2g}$, so $H_1/H_2 = \\sin^2\\theta_1 / \\sin^2\\theta_2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Cancel the common factors",
                     "bodyLatex": (f"$\\dfrac{{H_1}}{{H_2}} = "
                                   f"\\dfrac{{\\sin^2({t1}^\\circ)}}"
                                   f"{{\\sin^2({t2}^\\circ)}}$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": (f"$= \\dfrac{{{latex_expr(h1)}}}"
                                   f"{{{latex_expr(h2)}}} = "
                                   f"{latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: H1/H2 = sin^2(t1)/sin^2(t2) = {ans}.",
            },
        }


class P02ProjectileSameRangeTimes(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-016: complementary-angle
    projectiles share a range; recover R from the two times of flight)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "projectile_same_range_times"
    difficulty = "hard"; tags = ["kinematics", "projectile"]

    def make(self, rng: SeededRNG):
        T1 = sp.Integer(rng.choice([2, 3, 4, 5, 6, 8, 10]))
        T2 = sp.Integer(rng.choice([2, 3, 4, 5, 6, 8, 10]))
        assert T1 != T2, (T1, T2)
        ans = sp.simplify(G * T1 * T2 / 2)
        values = p02_values(ans, [sp.Integer(T1 * T2),
                                  sp.simplify(sp.Rational(G, 8) * (T1 ** 2 + T2 ** 2)),
                                  sp.simplify(sp.Rational(G, 8) * (T1 + T2) ** 2)],
                            positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Two projectiles launched with the same speed at "
                f"complementary angles have times of flight $T_1={T1}\\,"
                f"\\text{{s}}$ and $T_2={T2}\\,\\text{{s}}$ (take $g = 10\\,"
                f"\\text{{m/s}}^2$). Their common range is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("$T_1 T_2 = \\dfrac{4u^2\\sin\\theta"
                                   "\\cos\\theta}{g^2} = \\dfrac{2u^2\\sin"
                                   "2\\theta}{g^2}$, hence $R = \\dfrac{g T_1"
                                   " T_2}{2}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Product of the times",
                     "bodyLatex": (f"$T_1 T_2 = {T1}\\cdot{T2} = "
                                   f"{T1 * T2}\\,\\text{{s}}^2$.")},
                    {"stepNumber": 2, "title": "Recover the range",
                     "bodyLatex": (f"$R = \\dfrac{{g T_1 T_2}}{{2}} = "
                                   f"\\dfrac{{10 \\times {T1 * T2}}}{{2}} = "
                                   f"{latex_expr(ans)}\\,\\text{{m}}$.")},
                ],
                "verification_note": f"sympy: R = g T1 T2 / 2 = {ans}.",
            },
        }


class P02ProjectileMaxRange(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-017: launch speed from the
    maximum range on level ground; companion trace WBJEE-SOLVED-145)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "projectile_max_range"
    difficulty = "easy"; tags = ["kinematics", "projectile"]

    def make(self, rng: SeededRNG):
        R = sp.Integer(rng.choice([40, 90, 160, 250, 360, 490]))
        ans = sp.simplify(sp.sqrt(G * R))
        assert ans.is_integer, (R, ans)
        values = p02_values(ans, [sp.sqrt(R), sp.sqrt(2 * G * R),
                                  sp.Rational(R, 4)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A projectile fired from level ground has a maximum "
                f"horizontal range $R={R}\\,\\text{{m}}$ (take $g = 10\\,"
                f"\\text{{m/s}}^2$). Its launch speed is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$R_{\\max} = \\dfrac{u^2}{g}$ at $\\theta = 45^\\circ$.",
                "steps": [
                    {"stepNumber": 1, "title": "Invert the maximum-range formula",
                     "bodyLatex": (f"$u = \\sqrt{{gR}} = \\sqrt{{10\\cdot{R}}} "
                                   f"= {latex_expr(ans)}\\,\\text{{m/s}}$.")},
                ],
                "verification_note": f"sympy: u = sqrt(g R) = {ans}.",
            },
        }


class P02ProjectileKeApex(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-018: kinetic energy of a
    projectile at the apex; companion trace JELET legacy KE-min-at-half-range)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "projectile_ke_apex"
    difficulty = "medium"; tags = ["kinematics", "projectile"]

    def make(self, rng: SeededRNG):
        K = sp.Integer(rng.choice([80, 100, 120, 200, 240, 400]))
        th = sp.Integer(rng.choice([30, 45, 60]))
        ans = sp.simplify(K * p02_cos(th) ** 2)
        values = p02_values(ans, [sp.simplify(K * p02_cos(th)),
                                  sp.simplify(K * p02_sin(th) ** 2),
                                  sp.simplify(K / 2)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A ball with kinetic energy $K={K}\\,\\text{{J}}$ is "
                f"projected at $\\theta={th}^\\circ$ to the horizontal. Its "
                f"kinetic energy at the highest point of the flight is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("At the apex only the horizontal "
                                   "component $u\\cos\\theta$ survives, so "
                                   "$K_{\\text{top}} = K\\cos^2\\theta$."),
                "steps": [
                    {"stepNumber": 1, "title": "Speed at the apex",
                     "bodyLatex": (f"$v_{{\\text{{top}}}} = u\\cos\\theta$, "
                                   f"i.e. keep $\\cos{th}^\\circ$ of the "
                                   f"launch speed.")},
                    {"stepNumber": 2, "title": "Scale the energy",
                     "bodyLatex": (f"$K_{{\\text{{top}}}} = K\\cos^2"
                                   f"{th}^\\circ = {K}\\cdot"
                                   f"{latex_expr(p02_cos(th) ** 2)} = "
                                   f"{latex_expr(ans)}\\,\\text{{J}}$.")},
                ],
                "verification_note": f"sympy: K_top = K cos^2(theta) = {ans}.",
            },
        }


class P02ProjectileInclineRange(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET-2018 Q78: projectile launched up an
    inclined plane; time to strike the plane)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "projectile_incline_range"
    difficulty = "hard"; tags = ["kinematics", "projectile", "incline"]

    def make(self, rng: SeededRNG):
        u = sp.Integer(rng.choice([20, 30, 40, 50]))
        al = sp.Integer(rng.choice([30, 45, 60]))
        be = sp.Integer(rng.choice([30, 45]))
        ans = sp.simplify(2 * u * p02_sin(al) / (G * p02_cos(be)))
        # Third distractor: time-to-peak computed with the untilted g
        # (u sin(alpha)/g = T cos(beta)/2) — never equal to the key or the
        # other two distractors for beta in {30, 45}, and unlike
        # 2u sin(alpha+beta)/(g cos beta) it never yields a nested radical
        # (alpha+beta = 75/105 degrees printed as sqrt(3 sqrt(3)+6), which
        # _latex_num/_parse_value cannot round-trip).
        values = p02_values(ans, [sp.simplify(2 * u * p02_sin(al) / G),
                                  sp.simplify(2 * u * p02_sin(al) * p02_cos(be) / G),
                                  sp.simplify(u * p02_sin(al) / G)],
                            positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A projectile is fired up an incline of slope "
                f"$\\beta={be}^\\circ$ with speed $u={u}\\,\\text{{m/s}}$ at "
                f"an angle $\\alpha={al}^\\circ$ above the incline (take "
                f"$g = 10\\,\\text{{m/s}}^2$). The time taken to strike the "
                f"incline is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("In the tilted frame the plane is "
                                   "horizontal with effective $g\\cos\\beta$ "
                                   "and launch angle $\\alpha$: "
                                   "$T = \\dfrac{2u\\sin\\alpha}{g\\cos\\beta}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Tilted-frame flight time",
                     "bodyLatex": (f"$T = \\dfrac{{2\\cdot{u}\\cdot\\sin"
                                   f"{al}^\\circ}}{{10\\cos{be}^\\circ}}$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": (f"$T = {latex_expr(ans)}\\,\\text{{s}}$.")},
                ],
                "verification_note": f"sympy: T = 2 u sin(alpha)/(g cos(beta)) = {ans}.",
            },
        }


class P02ProjectileAngularMomentum(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE-2023 PC Q1: angular momentum of a
    projectile about the launch point at maximum height)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "projectile_angular_momentum"
    difficulty = "hard"; tags = ["kinematics", "projectile", "angular-momentum"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        u = sp.Integer(rng.choice([10, 20, 30, 40]))
        th = sp.Integer(rng.choice([30, 45, 60]))
        ans = sp.simplify(m * u ** 3 * p02_sin(th) ** 2 * p02_cos(th) / (2 * G))
        values = p02_values(ans, [sp.simplify(m * u ** 3 * p02_sin(th) * p02_cos(th) ** 2 / (2 * G)),
                                  sp.simplify(m * u ** 3 * p02_sin(th) ** 2 * p02_cos(th) / G),
                                  sp.simplify(m * u ** 2 * p02_sin(th) ** 2 * p02_cos(th) / (2 * G))],
                            positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A projectile of mass $m={m}\\,\\text{{kg}}$ is launched at "
                f"$\\theta={th}^\\circ$ with speed $u={u}\\,\\text{{m/s}}$ "
                f"(take $g = 10\\,\\text{{m/s}}^2$). The magnitude of its "
                f"angular momentum about the launch point at the highest "
                f"point of the flight is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("At the apex $\\vec r = (R/2, H)$ and "
                                   "$\\vec p = (mu\\cos\\theta, 0)$, so "
                                   "$L = m u\\cos\\theta \\cdot H = "
                                   "\\dfrac{m u^3\\sin^2\\theta\\cos\\theta}{2g}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Height and horizontal momentum",
                     "bodyLatex": (f"$H = \\dfrac{{u^2\\sin^2\\theta}}{{2g}}$, "
                                   f"$p_x = m u\\cos\\theta$.")},
                    {"stepNumber": 2, "title": "Multiply lever arm by momentum",
                     "bodyLatex": (f"$L = p_x H = {latex_expr(ans)}\\,"
                                   f"\\text{{kg}}\\cdot\\text{{m}}^2/"
                                   f"\\text{{s}}$.")},
                ],
                "verification_note": f"sympy: L = m u^3 sin^2(theta) cos(theta)/(2g) = {ans}.",
            },
        }


class P02AngularKinematics(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-002: angular acceleration from
    a given angular-displacement law theta(t))."""

    unit_id = "P02"; subject_id = "PHYS"; template = "angular_kinematics"
    difficulty = "medium"; tags = ["kinematics", "circular-motion"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        b = sp.Integer(rng.choice([2, 4, 6, 8, 10, 12]))
        t = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        assert 12 * a * t ** 2 > 6 * b * t, (a, b, t)   # alpha > 0
        ans = sp.simplify(12 * a * t ** 2 - 6 * b * t)
        omega = sp.simplify(4 * a * t ** 3 - 3 * b * t ** 2)
        values = p02_values(ans, [omega, sp.simplify(12 * a * t - 6 * b),
                                  sp.simplify(6 * a * t ** 2 - 3 * b * t)],
                            positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The angular position of a wheel is $\\theta = a t^{{4}} - "
                f"b t^{{3}}$ with $a={a}$ and $b={b}$ (SI). Its angular "
                f"acceleration at $t={t}\\,\\text{{s}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\omega = \\dfrac{d\\theta}{dt} = 4at^3 - 3bt^2$, $\\alpha = \\dfrac{d\\omega}{dt} = 12at^2 - 6bt$.",
                "steps": [
                    {"stepNumber": 1, "title": "Differentiate twice",
                     "bodyLatex": (f"$\\alpha = 12a t^2 - 6b t$.")},
                    {"stepNumber": 2, "title": "Evaluate at t",
                     "bodyLatex": (f"$\\alpha = 12\\cdot{a}\\cdot{t}^2 - "
                                   f"6\\cdot{b}\\cdot{t} = "
                                   f"{latex_expr(ans)}\\,\\text{{rad/s}}^2$.")},
                ],
                "verification_note": f"sympy: alpha = 12 a t^2 - 6 b t = {ans}.",
            },
        }


class P02VerticalCircleEnergy(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-021: kinetic-energy ratio
    bottom/top of a vertical circle given the top speed n*sqrt(gR))."""

    unit_id = "P02"; subject_id = "PHYS"; template = "vertical_circle_energy"
    difficulty = "medium"; tags = ["kinematics", "circular-motion"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([1, 2, 3, 4, 5, 6, 10]))
        ans = sp.simplify(1 + sp.Rational(4, n ** 2))
        values = p02_values(ans, [sp.Rational(1, ans),
                                  sp.sqrt(ans),
                                  sp.simplify(sp.Rational(n + 4, n))],
                            positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A bob tied to a string moves in a vertical circle of "
                f"radius $R$ under gravity. Its speed at the top is "
                f"$v_t = n\\sqrt{{gR}}$ with $n={n}$. The ratio of its "
                f"kinetic energy at the bottom to that at the top is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Energy conservation: $v_b^2 = v_t^2 + "
                                   "4gR = gR(n^2 + 4)$, so $K_b/K_t = "
                                   "v_b^2/v_t^2$."),
                "steps": [
                    {"stepNumber": 1, "title": "Bottom speed squared",
                     "bodyLatex": (f"$v_b^2 = gR(n^2 + 4)$ with $v_t^2 = "
                                   f"gR\\cdot{n}^2$.")},
                    {"stepNumber": 2, "title": "Form the ratio",
                     "bodyLatex": (f"$\\dfrac{{K_b}}{{K_t}} = "
                                   f"\\dfrac{{n^2 + 4}}{{n^2}} = "
                                   f"{latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: K_b/K_t = 1 + 4/n^2 = {ans}.",
            },
        }


class P02BankedRoadFriction(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-019: coefficient of friction
    for a banked road at its maximum permissible speed)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "banked_road_friction"
    difficulty = "hard"; tags = ["kinematics", "circular-motion", "banking"]

    TANS = ["0.5", "0.25", "1", "2", "3"]

    def make(self, rng: SeededRNG):
        t_str = rng.choice(self.TANS)
        t = sp.Rational(t_str)
        v = sp.Integer(rng.choice([10, 15, 20, 25, 30]))
        r = sp.Integer(rng.choice([5, 10, 15, 20, 25, 50]))
        num = sp.simplify(v ** 2 - G * r * t)
        assert num > 0, (v, r, t_str)
        ans = sp.simplify(num / (G * r + v ** 2 * t))
        values = p02_values(ans, [sp.simplify((v ** 2 + G * r * t) / (G * r + v ** 2 * t)),
                                  sp.simplify(num / (G * r - v ** 2 * t)),
                                  sp.simplify((G * r * t - v ** 2) / (G * r + v ** 2 * t))],
                            positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A car travels on a banked road of radius $r={r}\\,"
                f"\\text{{m}}$ at a speed $v={v}\\,\\text{{m/s}}$; the "
                f"banking angle satisfies $\\tan\\theta = {t_str}$ (take "
                f"$g = 10\\,\\text{{m/s}}^2$). The minimum coefficient of "
                f"friction required so the car does not slip is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("At the maximum safe speed with friction "
                                   "acting down the slope, "
                                   "$\\mu = \\dfrac{v^2 - rg\\tan\\theta}"
                                   "{rg + v^2\\tan\\theta}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Radial balance terms",
                     "bodyLatex": (f"Numerator $v^2 - rg\\tan\\theta = "
                                   f"{v}^2 - {10 * r}\\cdot{t_str} = "
                                   f"{latex_expr(num)}$; denominator "
                                   f"$rg + v^2\\tan\\theta = {latex_expr(G * r)} "
                                   f"+ {v}^2\\cdot{t_str} = "
                                   f"{latex_expr(G * r + v ** 2 * t)}$.")},
                    {"stepNumber": 2, "title": "Divide",
                     "bodyLatex": (f"$\\mu = {latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: mu = (v^2 - r g tan)/(r g + v^2 tan) = {ans}.",
            },
        }


class P02DrumWallFriction(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-012: mass held against the
    wall of a rotating drum without falling)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "drum_wall_friction"
    difficulty = "medium"; tags = ["kinematics", "circular-motion"]

    PAIRS = [(2, 5), (4, 5), (5, 2), (10, 1), (2, 10), (4, 10),
             (10, 2), (5, 5), (2, 2), (4, 2), (5, 1), (10, 5)]

    def make(self, rng: SeededRNG):
        w, R = rng.choice(self.PAIRS)
        w = sp.Integer(w); R = sp.Integer(R)
        ans = sp.simplify(G / (w ** 2 * R))
        values = p02_values(ans, [sp.simplify(G / (w * R)),
                                  sp.simplify(w ** 2 * R / G),
                                  sp.simplify(G * R / w ** 2)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A mass is held against the inner wall of a drum of radius "
                f"$R={R}\\,\\text{{m}}$ rotating about its vertical axis at "
                f"$\\omega={w}\\,\\text{{rad/s}}$ (take $g = 10\\,"
                f"\\text{{m/s}}^2$). The minimum coefficient of friction "
                f"between the wall and the mass so that it does not slide "
                f"down is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("The normal force $N = m\\omega^2 R$ "
                                   "provides friction $\\mu N = mg$, so "
                                   "$\\mu = g/(\\omega^2 R)$."),
                "steps": [
                    {"stepNumber": 1, "title": "Balance the forces",
                     "bodyLatex": (f"$\\mu\\, m\\omega^2 R = m g \\Rightarrow "
                                   f"\\mu = \\dfrac{{g}}{{\\omega^2 R}}$.")},
                    {"stepNumber": 2, "title": "Substitute",
                     "bodyLatex": (f"$\\mu = \\dfrac{{10}}{{{w}^2\\cdot{R}}} "
                                   f"= {latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: mu = g/(omega^2 R) = {ans}.",
            },
        }


class P02TurnPendulumAngle(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026 JEE-015: angle of a pendulum
    suspended inside a car making a turn)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "turn_pendulum_angle"
    difficulty = "medium"; tags = ["kinematics", "circular-motion"]

    def make(self, rng: SeededRNG):
        v = sp.Integer(rng.choice([5, 10, 15, 20, 25]))
        r = sp.Integer(rng.choice([5, 10, 20, 25, 50]))
        ans = sp.simplify(v ** 2 / (G * r))
        values = p02_values(ans, [sp.simplify(v ** 2 / r),
                                  sp.simplify(G * r / v ** 2),
                                  sp.simplify(v / (G * r))], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A car moves along a turn of radius $r={r}\\,\\text{{m}}$ "
                f"at a steady speed $v={v}\\,\\text{{m/s}}$. A pendulum "
                f"suspended from the ceiling of the car makes an angle with "
                f"the vertical; the tangent of this angle (take $g = 10\\,"
                f"\\text{{m/s}}^2$) is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("The horizontal resultant $mv^2/r$ tilts "
                                   "the string: $\\tan\\phi = v^2/(rg)$."),
                "steps": [
                    {"stepNumber": 1, "title": "Force balance",
                     "bodyLatex": (f"$T\\sin\\phi = mv^2/r$, $T\\cos\\phi = mg$ "
                                   f"so $\\tan\\phi = v^2/(rg)$.")},
                    {"stepNumber": 2, "title": "Substitute",
                     "bodyLatex": (f"$\\tan\\phi = \\dfrac{{{v}^2}}"
                                   f"{{10\\cdot{r}}} = {latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: tan(phi) = v^2/(r g) = {ans}.",
            },
        }


class P02VelocityCompositionAbsolute(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET-2021 Q83: absolute velocity of a shell
    leaving a swinging barrel — relative plus transport velocity)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "velocity_composition_absolute"
    difficulty = "easy"; tags = ["kinematics", "relative-velocity"]

    def make(self, rng: SeededRNG):
        v = sp.Integer(rng.choice([10, 20, 30, 40, 50, 60]))
        w = sp.Integer(rng.choice([1, 2, 3, 4, 5]))
        L = sp.Integer(rng.choice([2, 4, 5, 8, 10]))
        ans = sp.simplify(v + w * L)
        values = p02_values(ans, [sp.sqrt(v ** 2 + (w * L) ** 2),
                                  sp.Integer(w * L), sp.Integer(v)],
                            positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A shell leaves a barrel of length $L={L}\\,\\text{{m}}$ "
                f"with speed $v={v}\\,\\text{{m/s}}$ relative to the barrel "
                f"at the instant the barrel swings about its base with "
                f"angular velocity $\\omega={w}\\,\\text{{rad/s}}$. The "
                f"absolute speed of the shell along the barrel at that "
                f"instant is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Along the barrel the transport speed is "
                                   "$\\omega L$; add it to the relative "
                                   "speed for the absolute speed."),
                "steps": [
                    {"stepNumber": 1, "title": "Transport speed",
                     "bodyLatex": (f"$v_{{\\text{{tr}}}} = \\omega L = "
                                   f"{w}\\cdot{L} = {w * L}\\,"
                                   f"\\text{{m/s}}$.")},
                    {"stepNumber": 2, "title": "Add the relative speed",
                     "bodyLatex": (f"$v_{{\\text{{abs}}}} = v + \\omega L = "
                                   f"{v} + {w * L} = {latex_expr(ans)}\\,"
                                   f"\\text{{m/s}}$.")},
                ],
                "verification_note": f"sympy: v_abs = v + omega L = {ans}.",
            },
        }


class P02VtGraphValidity(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE-2026 PC Q37: which v-t relation can
    represent one-dimensional motion — single-valued in time)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "v_t_graph_validity"
    difficulty = "medium"; tags = ["kinematics", "graphs"]

    def make(self, rng: SeededRNG):
        n = sp.Integer(rng.choice([2, 4, 6, 8, 10]))
        correct_str = f"v = t^{{{n}}}"
        wrongs = [f"v^{{{n}}} = t", f"t = v^{{2}} + {n}",
                  f"v^{{2}} + t^{{2}} = {n}"]
        values = [correct_str] + wrongs
        assert len(set(values)) == 4, values
        options, letters = build_options_text(rng, values, [0])
        return {
            "stem": (
                f"Which of the following relations can represent the "
                f"velocity $v$ of a particle in one-dimensional motion as a "
                f"single-valued function of time $t$? The shared parameter "
                f"is $n={n}$."
            ),
            "options": options,
            "correct_letters": letters,
            "solution": {
                "conceptSummary": ("A motion graph must give exactly one "
                                   "velocity for each instant: $v$ must be "
                                   "a function of $t$."),
                "steps": [
                    {"stepNumber": 1, "title": "Test the candidates",
                     "bodyLatex": (f"$v = t^{{{n}}}$ assigns one $v$ to each "
                                   f"$t$, while $v^{{{n}}} = t$ (even $n$) "
                                   f"gives $\\pm$ branches, "
                                   f"$t = v^{{2}} + {n}$ gives "
                                   f"$v = \\pm\\sqrt{{t - {n}}}$, and "
                                   f"$v^{{2}} + t^{{2}} = {n}$ is a circle.")},
                    {"stepNumber": 2, "title": "Pick the function",
                     "bodyLatex": (f"Only $v = t^{{{n}}}$ is single-valued "
                                   f"in $t$.")},
                ],
                "verification_note": (f"only '{correct_str}' is single-valued "
                                      f"in t; the other three relations give "
                                      f"two v-values for some t."),
            },
        }


class P02UniformMotionConcept(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE-SOLVED-121 (2024): acceleration of a body
    moving with uniform velocity — concept statements)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "uniform_motion_concept"
    difficulty = "easy"; tags = ["kinematics", "concepts"]

    CASES = {
        "uniform velocity": (
            "\\text{its acceleration is zero}",
            ["\\text{its acceleration is a non-zero constant}",
             "\\text{its displacement is proportional to }t^{2}",
             "\\text{an unbalanced net force acts on it}"],
        ),
        "constant non-zero acceleration": (
            "\\text{its acceleration does not change with time}",
            ["\\text{its velocity does not change with time}",
             "\\text{its displacement is proportional to }t",
             "\\text{its acceleration is zero}"],
        ),
        "rest": (
            "\\text{its velocity and acceleration are both zero}",
            ["\\text{its velocity is zero but its acceleration is non-zero}",
             "\\text{its speed keeps increasing}",
             "\\text{it moves with uniform velocity}"],
        ),
        "uniform retardation": (
            "\\text{its acceleration is opposite to its velocity}",
            ["\\text{its acceleration is zero}",
             "\\text{its speed is constant}",
             "\\text{its velocity is constant}"],
        ),
        "uniform circular motion": (
            "\\text{its acceleration is perpendicular to its velocity}",
            ["\\text{its acceleration is zero}",
             "\\text{its speed is changing}",
             "\\text{its acceleration is along its velocity}"],
        ),
    }

    def make(self, rng: SeededRNG):
        label = rng.choice(list(self.CASES))
        correct_str, wrongs = self.CASES[label]
        values = [correct_str] + list(wrongs)
        assert len(set(values)) == 4, values
        options, letters = build_options_text(rng, values, [0])
        return {
            "stem": (
                f"A body is in the state of $\\text{{{label}}}$. Which of "
                f"the following statements about it is correct?"
            ),
            "options": options,
            "correct_letters": letters,
            "solution": {
                "conceptSummary": ("Uniform velocity: $\\Delta v = 0$ "
                                   "($a = 0$); constant non-zero acceleration: "
                                   "$a$ constant, $v$ changes linearly; rest: "
                                   "$v = 0$, $a = 0$; uniform retardation: "
                                   "$a$ opposite to $v$; uniform circular "
                                   "motion: $a \\perp v$."),
                "steps": [
                    {"stepNumber": 1, "title": "Read the state",
                     "bodyLatex": (f"The state is $\\text{{{label}}}$.")},
                    {"stepNumber": 2, "title": "Judge the statements",
                     "bodyLatex": (f"Exactly one statement follows: "
                                   f"${correct_str}$.")},
                ],
                "verification_note": (f"rule table: state '{label}' -> key "
                                      f"{correct_str}; other three statements "
                                      f"are false for this state."),
            },
        }


class P02ProjectileTimeOfFlight(BaseGenerator):
    """Tier 2 — canonical gap-fill (projectile scope: time of flight
    T = 2u sin(theta)/g — no direct trace in the sampled corpora)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "projectile_time_of_flight"
    difficulty = "easy"; tags = ["kinematics", "projectile"]

    def make(self, rng: SeededRNG):
        u = sp.Integer(rng.choice([10, 20, 30, 40, 50, 60]))
        th = sp.Integer(rng.choice([30, 45, 60]))
        ans = sp.simplify(2 * u * p02_sin(th) / G)
        values = p02_values(ans, [sp.simplify(u * p02_sin(th) / G),
                                  sp.simplify(2 * u / G),
                                  sp.simplify(u / G)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A projectile is launched with speed $u={u}\\,\\text{{m/s}}$ "
                f"at $\\theta={th}^\\circ$ to the horizontal (take $g = 10\\,"
                f"\\text{{m/s}}^2$). Its time of flight is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$T = \\dfrac{2u\\sin\\theta}{g}$ (flight between equal heights).",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the time-of-flight formula",
                     "bodyLatex": (f"$T = \\dfrac{{2\\cdot{u}\\sin{th}^\\circ}}"
                                   f"{{10}} = {latex_expr(ans)}\\,"
                                   f"\\text{{s}}$.")},
                ],
                "verification_note": f"sympy: T = 2 u sin(theta)/g = {ans}.",
            },
        }


class P02VerticalCircleMinVelocity(BaseGenerator):
    """Tier 2 — canonical gap-fill (vertical-circle scope: minimum speed at
    the top for a string to stay taut, v = sqrt(gR))."""

    unit_id = "P02"; subject_id = "PHYS"; template = "vertical_circle_min_velocity"
    difficulty = "medium"; tags = ["kinematics", "circular-motion"]

    RADII = ["0.4", "0.9", "1.6", "2.5", "3.6", "4.9"]

    def make(self, rng: SeededRNG):
        R_str = rng.choice(self.RADII)
        R = sp.Rational(R_str)
        ans = sp.simplify(sp.sqrt(G * R))
        assert ans.is_integer, (R_str, ans)
        values = p02_values(ans, [sp.simplify(sp.sqrt(5 * G * R)),
                                  sp.simplify(G * R),
                                  sp.simplify(sp.sqrt(2 * G * R))], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A bob tied to a string moves in a vertical circle of "
                f"radius $R={R_str}\\,\\text{{m}}$ (take $g = 10\\,"
                f"\\text{{m/s}}^2$). The minimum speed it must have at the "
                f"highest point so that the string stays taut is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("At the top the limiting case is tension "
                                   "zero: $mg = mv^2/R \\Rightarrow "
                                   "v = \\sqrt{gR}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Limiting tension condition",
                     "bodyLatex": (f"$T = 0$ at the top gives $v_{{\\min}} = "
                                   f"\\sqrt{{gR}}$.")},
                    {"stepNumber": 2, "title": "Substitute",
                     "bodyLatex": (f"$v_{{\\min}} = \\sqrt{{10\\cdot{R_str}}} "
                                   f"= {latex_expr(ans)}\\,\\text{{m/s}}$.")},
                ],
                "verification_note": f"sympy: v_min = sqrt(g R) = {ans}.",
            },
        }


class P02GraphReadingVt(BaseGenerator):
    """Tier 2 — canonical gap-fill (graph scope: displacement as the area
    under a linear v-t graph — no direct reading trace in the corpora)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "graph_reading_xt_vt"
    difficulty = "easy"; tags = ["kinematics", "graphs"]

    def make(self, rng: SeededRNG):
        v2 = sp.Integer(rng.choice([4, 6, 8, 10, 12, 20]))
        t = sp.Integer(rng.choice([2, 4, 5, 6, 8, 10]))
        ans = sp.simplify(v2 * t / 2)
        values = p02_values(ans, [sp.Integer(v2 * t), sp.Rational(v2 * t, 4),
                                  sp.Rational(v2 * t, 3)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The velocity-time graph of a particle is a straight line "
                f"rising from $v_1=0$ to $v_2={v2}\\,\\text{{m/s}}$ over "
                f"$t={t}\\,\\text{{s}}$. The displacement of the particle "
                f"during this interval is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Displacement = area under the v-t graph = area of the triangle $\\tfrac{1}{2}\\times\\text{base}\\times\\text{height}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Read the area",
                     "bodyLatex": (f"$s = \\tfrac{{1}}{{2}} v_2 t = "
                                   f"\\tfrac{{1}}{{2}}\\cdot{v2}\\cdot{t} = "
                                   f"{latex_expr(ans)}\\,\\text{{m}}$.")},
                ],
                "verification_note": f"sympy: s = v2 t / 2 = {ans}.",
            },
        }


class P02HorizontalProjectile(BaseGenerator):
    """Tier 2 — canonical gap-fill (projectile scope: horizontal launch from
    a height — range on the ground below)."""

    unit_id = "P02"; subject_id = "PHYS"; template = "horizontal_projectile"
    difficulty = "medium"; tags = ["kinematics", "projectile"]

    HEIGHTS = [20, 45, 80, 125, 180, 245]

    def make(self, rng: SeededRNG):
        u = sp.Integer(rng.choice([5, 10, 15, 20, 25, 30]))
        H = sp.Integer(rng.choice(self.HEIGHTS))
        T = sp.simplify(sp.sqrt(sp.Rational(H, 5)))     # sqrt(2H/g)
        assert T.is_integer, (H, T)
        ans = sp.simplify(u * T)
        values = p02_values(ans, [sp.simplify(u * sp.Rational(H, 5)),
                                  sp.simplify(2 * u * T),
                                  sp.simplify(u * sp.sqrt(H))], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A projectile is launched horizontally with speed $u={u}\\,"
                f"\\text{{m/s}}$ from a height $H={H}\\,\\text{{m}}$ (take "
                f"$g = 10\\,\\text{{m/s}}^2$). Its horizontal range on the "
                f"ground below the launch point is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Fall time $T = \\sqrt{2H/g}$ sets the "
                                   "range $R = uT$ (horizontal speed is "
                                   "constant)."),
                "steps": [
                    {"stepNumber": 1, "title": "Time to fall",
                     "bodyLatex": (f"$T = \\sqrt{{\\dfrac{{2H}}{{g}}}} = "
                                   f"\\sqrt{{\\dfrac{{2\\cdot{H}}}{{10}}}} = "
                                   f"{latex_expr(T)}\\,\\text{{s}}$.")},
                    {"stepNumber": 2, "title": "Horizontal range",
                     "bodyLatex": (f"$R = uT = {u}\\cdot{latex_expr(T)} = "
                                   f"{latex_expr(ans)}\\,\\text{{m}}$.")},
                ],
                "verification_note": f"sympy: R = u sqrt(2H/g) = {ans}.",
            },
        }
