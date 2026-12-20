"""P04 · Work, Power & Energy — SymPy-verified procedural generators.

Work (W=Fd), kinetic energy (KE=mv²/2), power (P=W/t), and potential energy (PE=mgh).
g = 10 m/s² so answers are clean.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr

G = sp.Integer(10)


class P04Work(BaseGenerator):
    unit_id = "P04"; subject_id = "PHYS"; template = "wpe_work"
    difficulty = "easy"; tags = ["work-power-energy", "work"]

    def make(self, rng: SeededRNG):
        F = sp.Integer(rng.choice([2, 3, 4, 5, 6, 7]))
        d = sp.Integer(rng.choice([2, 3, 4, 5]))
        W = sp.simplify(F * d)
        values = [W, F + d, F * d + 1, W + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [W, W + 1, W - 1, W + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A constant force $F={F}\\,\\text{{N}}$ acts over a displacement "
                f"$d={d}\\,\\text{{m}}$. The work done $W$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$W=Fd$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply W = Fd",
                     "bodyLatex": f"$W = {F}\\cdot{d} = {latex_expr(W)}\\,\\text{{J}}$."},
                ],
                "verification_note": f"sympy: W = F*d = {W}.",
            },
        }


class P04KineticEnergy(BaseGenerator):
    unit_id = "P04"; subject_id = "PHYS"; template = "wpe_kinetic"
    difficulty = "medium"; tags = ["work-power-energy", "kinetic"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([2, 4, 6]))
        v = sp.Integer(rng.choice([3, 5, 7, 9]))
        KE = sp.simplify(m * v**2 / 2)
        values = [KE, m * v, m * v**2, KE + 1]
        if len({sp.simplify(val) for val in values}) < 4:
            values = [KE, KE + 1, KE - 1, KE + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body of mass $m={m}\\,\\text{{kg}}$ moves at $v={v}\\,\\text{{m/s}}$. Its kinetic "
                f"energy $KE$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$KE=\\dfrac{1}{2}mv^2$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply KE = mv²/2",
                     "bodyLatex": f"$KE = \\frac{{m\cdot v^2}}{{2}} = {latex_expr(KE)}\,\\text{{J}}$."},
                ],
                "verification_note": f"sympy: KE = m*v^2/2 = {KE}.",
            },
        }


class P04Power(BaseGenerator):
    unit_id = "P04"; subject_id = "PHYS"; template = "wpe_power"
    difficulty = "medium"; tags = ["work-power-energy", "power"]

    def make(self, rng: SeededRNG):
        W = sp.Integer(rng.choice([20, 40, 60, 100, 120, 140]))
        t = sp.Integer(rng.choice([2, 4, 5, 7]))
        P = sp.simplify(W / t)
        values = [P, W * t, W - t, P + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [P, P + 1, P - 1, P + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A work of $W={W}\\,\\text{{J}}$ is done in $t={t}\\,\\text{{s}}$. The power $P$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$P=\\dfrac{W}{t}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply P = W/t",
                     "bodyLatex": f"$P = \\frac{{{W}}}{{{t}}} = {latex_expr(P)}\\,\\text{{W}}$."},
                ],
                "verification_note": f"sympy: P = W/t = {P}.",
            },
        }


class P04PotentialEnergy(BaseGenerator):
    unit_id = "P04"; subject_id = "PHYS"; template = "wpe_potential"
    difficulty = "easy"; tags = ["work-power-energy", "potential"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([2, 3, 4, 5, 6]))
        h = sp.Integer(rng.choice([2, 3, 4, 5]))
        PE = sp.simplify(m * h * G)
        values = [PE, m * h, m + h, PE + 1]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [PE, PE + 1, PE - 1, PE + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body of mass $m={m}\\,\\text{{kg}}$ is raised to a height $h={h}\\,\\text{{m}}$ "
                f"with $g=10\\,\\text{{m/s}}^2$. Its gravitational potential energy $PE$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$PE=mgh$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply PE = mgh",
                     "bodyLatex": f"$PE = {m}\\cdot 10\\cdot{h} = {latex_expr(PE)}\\,\\text{{J}}$."},
                ],
                "verification_note": f"sympy: PE = m*g*h = {PE}.",
            },
        }


def p04_values(ans, cands, positive=False):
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


def p04_cos_deg(deg):
    return sp.simplify(sp.cos(sp.pi * deg / 180))


class P04WorkEnergyXOfT(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P04-JEE-001: work between two
    instants from a quadratic displacement x(t))."""

    unit_id = "P04"; subject_id = "PHYS"; template = "work_energy_x_of_t"
    difficulty = "medium"; tags = ["work-power-energy", "work-energy-theorem"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([1, 2, 3, 4]))
        al = sp.Integer(rng.choice([1, 2, 3]))
        be = sp.Integer(rng.choice([1, 2, 3, 5]))
        t1 = sp.Integer(rng.choice([1, 2, 3]))
        dt = sp.Integer(rng.choice([1, 2, 3]))
        t2 = t1 + dt
        v1 = 2 * al * t1 + be
        v2 = 2 * al * t2 + be
        ans = sp.simplify(m * (v2**2 - v1**2) / 2)
        values = p04_values(ans, [m * (v2 + v1) ** 2 / 2, m * (v2**2 + v1**2) / 2,
                                  m * (v2**2 - v1**2)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body of mass $m={m}\\,\\text{{kg}}$ moves along a straight line with "
                f"displacement $x(t)=\\alpha t^2+\\beta t$ in metres, where "
                f"$\\alpha={al}\\,\\text{{m/s}}^2$ and $\\beta={be}\\,\\text{{m/s}}$. "
                f"The work done on the body between $t_1={t1}\\,\\text{{s}}$ and "
                f"$t_2={t2}\\,\\text{{s}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("By the work-energy theorem $W=\\Delta K$. "
                                   "From $x(t)$, $v(t)=2\\alpha t+\\beta$."),
                "steps": [
                    {"stepNumber": 1, "title": "Speeds at the two instants",
                     "bodyLatex": (f"$v_1 = 2\\cdot{al}\\cdot{t1}+{be} = {latex_expr(v1)}\\,\\text{{m/s}}$ and "
                                   f"$v_2 = 2\\cdot{al}\\cdot{t2}+{be} = {latex_expr(v2)}\\,\\text{{m/s}}$.")},
                    {"stepNumber": 2, "title": "Change in kinetic energy",
                     "bodyLatex": (f"$W = \\dfrac{{{m}}}{{2}}\\left({latex_expr(v2)}^2-{latex_expr(v1)}^2\\right) "
                                   f"= {latex_expr(ans)}\\,\\text{{J}}$.")},
                ],
                "verification_note": f"sympy: W = m*(v2^2-v1^2)/2 = {ans}.",
            },
        }


class P04SandPenetrationForce(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P04-JEE-003: average resistive
    force of sand from fall height and penetration depth)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "sand_penetration_force"
    difficulty = "medium"; tags = ["work-power-energy", "work-energy-theorem", "resistance"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([1, 2, 3, 4]))
        h = sp.Integer(rng.choice([4, 5, 9, 10, 15, 20]))
        D = sp.Integer(rng.choice([10, 20, 25, 50]))
        d = sp.Rational(D, 100)
        ans = sp.simplify(m * 10 * (h + d) / d)
        values = p04_values(ans, [m * 10 * h / d, m * 10 / d, m * 10 * (h + d)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A ball of mass $m={m}\\,\\text{{kg}}$ falls from a height of "
                f"$h={h}\\,\\text{{m}}$ and is brought to rest after penetrating "
                f"$s={D}\\,\\text{{cm}}$ into sand. Taking $g=10\\,\\text{{m/s}}^2$, "
                f"the average force exerted by the sand on the ball is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("The ball starts and ends at rest, so the work of "
                                   "gravity over $h+s$ balances the work of the sand over $s$."),
                "steps": [
                    {"stepNumber": 1, "title": "Work-energy balance",
                     "bodyLatex": (f"$mg(h+s)-Fs=0$ with $s={latex_expr(d)}\\,\\text{{m}}$, "
                                   f"so $F=\\dfrac{{mg(h+s)}}{{s}}$.")},
                    {"stepNumber": 2, "title": "Substitute",
                     "bodyLatex": (f"$F = \\dfrac{{{m}\\cdot 10\\cdot({h}+{latex_expr(d)})}}{{{latex_expr(d)}}} "
                                   f"= {latex_expr(ans)}\\,\\text{{N}}$.")},
                ],
                "verification_note": f"sympy: F = m*g*(h+d)/d = {ans}.",
            },
        }


class P04VOfXWork(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P04-JEE-004: work from a
    speed given as v = a x^2)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "v_of_x_work"
    difficulty = "medium"; tags = ["work-power-energy", "work-energy-theorem"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([1, 2]))
        a = sp.Integer(rng.choice([1, 2]))
        xf = sp.Integer(rng.choice([2, 3, 4, 5]))
        vf = a * xf**2
        ans = sp.simplify(m * vf**2 / 2)
        values = p04_values(ans, [m * vf / 2, m * a**2 * xf**2 / 2, m * vf**2], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body of mass $m={m}\\,\\text{{kg}}$ moves along a straight line with "
                f"speed $v={a}x^2$ in SI units. The work done on the body as it moves "
                f"from $x=0$ to $x_f={xf}\\,\\text{{m}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Work-energy theorem: $W=\\Delta K$. The body starts "
                                   "from rest at $x=0$, so $W$ is its final kinetic energy."),
                "steps": [
                    {"stepNumber": 1, "title": "Final speed",
                     "bodyLatex": f"$v_f = {a}\\cdot{xf}^2 = {latex_expr(vf)}\\,\\text{{m/s}}$."},
                    {"stepNumber": 2, "title": "Work from kinetic energy",
                     "bodyLatex": (f"$W = \\dfrac{{{m}}}{{2}}\\cdot{latex_expr(vf)}^2 "
                                   f"= {latex_expr(ans)}\\,\\text{{J}}$.")},
                ],
                "verification_note": f"sympy: W = m*(a*xf^2)^2/2 = {ans}.",
            },
        }


class P04ZeroWorkCoefficient(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025, P04-JEE-009: value of a force
    component that makes the work zero)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "zero_work_coefficient"
    difficulty = "medium"; tags = ["work-power-energy", "dot-product"]

    def make(self, rng: SeededRNG):
        fx = sp.Integer(rng.choice([2, 3, 4, 6]))
        fz = sp.Integer(rng.choice([1, 2, 3]))
        dx = sp.Integer(rng.choice([1, 2, 3, -1]))
        dy = sp.Integer(rng.choice([-2, -3, 2, 4]))
        dz = sp.Integer(rng.choice([-1, 1, 2, -2]))
        num = fx * dx + fz * dz
        while num == 0:
            dz = sp.Integer(rng.choice([-2, 3, -3]))
            num = fx * dx + fz * dz
        ans = sp.simplify(-num / dy)
        values = p04_values(ans, [num / dy, -num, num], positive=False)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A force has components $F_x={fx}\\,\\text{{N}}$, $F_y=b\\,\\text{{N}}$ and "
                f"$F_z={fz}\\,\\text{{N}}$. A particle undergoes the displacement "
                f"$d_x={dx}\\,\\text{{m}}$, $d_y={dy}\\,\\text{{m}}$ and "
                f"$d_z={dz}\\,\\text{{m}}$. If the work done by the force is zero, "
                f"the value of $b$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Work is the dot product $W=F_xd_x+F_yd_y+F_zd_z$.",
                "steps": [
                    {"stepNumber": 1, "title": "Set the dot product to zero",
                     "bodyLatex": (f"${fx}\\cdot({dx})+b\\cdot({dy})+{fz}\\cdot({dz})=0$, "
                                   f"so $b\\cdot({dy})={latex_expr(-num)}$.")},
                    {"stepNumber": 2, "title": "Solve for b",
                     "bodyLatex": f"$b = {latex_expr(ans)}\\,\\text{{N}}$."},
                ],
                "verification_note": f"sympy: b = -(Fx*dx+Fz*dz)/dy = {ans}.",
            },
        }


class P04VectorForceWork(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P04-JEE-005, and JELET 2025
    q045: work of a constant force between two coordinate points)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "vector_force_work"
    difficulty = "medium"; tags = ["work-power-energy", "dot-product"]

    def make(self, rng: SeededRNG):
        fx = sp.Integer(rng.choice([2, 3, 4, 5]))
        fy = sp.Integer(rng.choice([-3, -2, 1, 2, 3, 4]))
        x1 = sp.Integer(rng.choice([0, 1, 2]))
        y1 = sp.Integer(rng.choice([0, 1, 3]))
        ddx = sp.Integer(rng.choice([2, 3, 4, 5]))
        ddy = sp.Integer(rng.choice([-2, 1, 2, 3, 4]))
        while fx * ddx + fy * ddy == 0:
            ddy = sp.Integer(rng.choice([3, 4, -3]))
        x2 = x1 + ddx
        y2 = y1 + ddy
        ans = sp.simplify(fx * ddx + fy * ddy)
        values = p04_values(ans, [fx * x2 + fy * y2, fx * ddx - fy * ddy,
                                  fx * ddy + fy * ddx], positive=False)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A constant force has components $F_x={fx}\\,\\text{{N}}$ and "
                f"$F_y={fy}\\,\\text{{N}}$. A particle moves from the point "
                f"$x_1={x1}\\,\\text{{m}}$, $y_1={y1}\\,\\text{{m}}$ to the point "
                f"$x_2={x2}\\,\\text{{m}}$, $y_2={y2}\\,\\text{{m}}$. "
                f"The work done by the force is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("For a constant force, $W=\\vec{F}\\cdot\\Delta\\vec{r}$ "
                                   "with $\\Delta x=x_2-x_1$ and $\\Delta y=y_2-y_1$."),
                "steps": [
                    {"stepNumber": 1, "title": "Displacement components",
                     "bodyLatex": (f"$\\Delta x = {x2}-({x1}) = {latex_expr(ddx)}\\,\\text{{m}}$ and "
                                   f"$\\Delta y = {y2}-({y1}) = {latex_expr(ddy)}\\,\\text{{m}}$.")},
                    {"stepNumber": 2, "title": "Dot product",
                     "bodyLatex": (f"$W = {fx}\\cdot({latex_expr(ddx)})+({fy})\\cdot({latex_expr(ddy)}) "
                                   f"= {latex_expr(ans)}\\,\\text{{J}}$.")},
                ],
                "verification_note": f"sympy: W = Fx*dx+Fy*dy = {ans}.",
            },
        }


class P04TimeForcePower(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P04-JEE-006, and JEE Main 2025,
    P04-JEE-017: instantaneous power of a time-dependent force)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "time_force_power"
    difficulty = "hard"; tags = ["work-power-energy", "power", "dot-product"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([1, 2]))
        a = sp.Integer(rng.choice([2, 4, 6, 8]))
        b = sp.Integer(rng.choice([3, 6, 12]))
        T = sp.Integer(rng.choice([1, 2, 3]))
        vx = a * T**2 / (2 * m)
        vy = b * T**3 / (3 * m)
        fxT = a * T
        fyT = b * T**2
        ans = sp.simplify(fxT * vx + fyT * vy)
        values = p04_values(ans, [fxT * vx, fyT * vy, fxT * vy + fyT * vx], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body of mass $m={m}\\,\\text{{kg}}$ starts from rest under the "
                f"time-dependent force with components $F_x={a}t\\,\\text{{N}}$ and "
                f"$F_y={b}t^2\\,\\text{{N}}$ ($t$ in seconds). The instantaneous "
                f"power delivered by the force at $T={T}\\,\\text{{s}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Instantaneous power is $P=\\vec{F}\\cdot\\vec{v}$. "
                                   "Integrate $\\vec{a}=\\vec{F}/m$ from rest to get $\\vec{v}(t)$, then take the dot product."),
                "steps": [
                    {"stepNumber": 1, "title": "Velocity at the instant",
                     "bodyLatex": (f"$v_x=\\dfrac{{{a}T^2}}{{2m}}={latex_expr(vx)}\\,\\text{{m/s}}$ and "
                                   f"$v_y=\\dfrac{{{b}T^3}}{{3m}}={latex_expr(vy)}\\,\\text{{m/s}}$ at $T={T}$.")},
                    {"stepNumber": 2, "title": "Force at the instant",
                     "bodyLatex": (f"$F_x={latex_expr(fxT)}\\,\\text{{N}}$ and "
                                   f"$F_y={latex_expr(fyT)}\\,\\text{{N}}$.")},
                    {"stepNumber": 3, "title": "Dot product F dot v",
                     "bodyLatex": (f"$P = {latex_expr(fxT)}\\cdot{latex_expr(vx)}+{latex_expr(fyT)}\\cdot{latex_expr(vy)} "
                                   f"= {latex_expr(ans)}\\,\\text{{W}}$.")},
                ],
                "verification_note": f"sympy: P = Fx*vx+Fy*vy = {ans}.",
            },
        }


class P04PolyForceWork(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025, P04-JEE-010: work of
    F(x) = alpha + beta x^2)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "poly_force_work"
    difficulty = "medium"; tags = ["work-power-energy", "variable-force"]

    def make(self, rng: SeededRNG):
        al = sp.Integer(rng.choice([1, 2, 3, 4]))
        be = sp.Integer(rng.choice([3, 6, 9, 12]))
        L = sp.Integer(rng.choice([1, 2, 3]))
        ans = sp.simplify(al * L + be * L**3 / 3)
        values = p04_values(ans, [al * L + be * L**2, (al + be) * L, al * L + be * L**3], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A force $F(x)=\\alpha+\\beta x^2$ in newtons acts in the $x$-direction, "
                f"where $\\alpha={al}$ and $\\beta={be}$. The work done as the point of "
                f"application moves from $x=0$ to $L={L}\\,\\text{{m}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Work of a variable force is $W=\\int F(x)\\,dx$.",
                "steps": [
                    {"stepNumber": 1, "title": "Integrate term by term",
                     "bodyLatex": (f"$W = \\int_0^{{{L}}}({al}+{be}x^2)\\,dx "
                                   f"= {al}L+\\dfrac{{{be}L^3}}{{3}}$ evaluated at $L={L}$.")},
                    {"stepNumber": 2, "title": "Substitute",
                     "bodyLatex": (f"$W = {al}\\cdot{L}+\\dfrac{{{be}\\cdot{L}^3}}{{3}} "
                                   f"= {latex_expr(ans)}\\,\\text{{J}}$.")},
                ],
                "verification_note": f"sympy: W = alpha*L+beta*L^3/3 = {ans}.",
            },
        }


class P04LinearForceRestDistance(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2022 q067: particle from rest under
    F = A - Bx comes to rest again at distance 2A/B)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "linear_force_rest_distance"
    difficulty = "medium"; tags = ["work-power-energy", "variable-force"]

    def make(self, rng: SeededRNG):
        A_ = sp.Integer(rng.choice([6, 12, 18, 24, 30]))
        B_ = sp.Integer(rng.choice([2, 3, 4, 6]))
        while (2 * A_) % B_ != 0:
            B_ = sp.Integer(rng.choice([2, 3, 5, 6]))
        ans = sp.simplify(2 * A_ / B_)
        values = p04_values(ans, [A_ / B_, 2 * A_ / B_**2, A_ * B_], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A particle starts at rest at $x=0$ under the force $F=A-Bx$ in SI units, "
                f"with $A={A_}\\,\\text{{N}}$ and $B={B_}\\,\\text{{N/m}}$. "
                f"The distance it travels before it comes to rest again is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("The particle starts and ends at rest, so the net work "
                                   "over the travelled distance $d$ is zero: $\\int_0^d (A-Bx)\\,dx=0$."),
                "steps": [
                    {"stepNumber": 1, "title": "Zero net work condition",
                     "bodyLatex": (f"${A_}d-\\dfrac{{{B_}}}{{2}}d^2=0$ gives the nonzero root "
                                   f"$d=\\dfrac{{2\\cdot{A_}}}{{{B_}}}$.")},
                    {"stepNumber": 2, "title": "Distance",
                     "bodyLatex": f"$d = {latex_expr(ans)}\\,\\text{{m}}$."},
                ],
                "verification_note": f"sympy: d = 2*A/B = {ans}.",
            },
        }


class P04FrictionWorkDistance(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2024, P04-JEE-022: work against
    friction over a horizontal distance)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "friction_work_distance"
    difficulty = "easy"; tags = ["work-power-energy", "friction"]

    def make(self, rng: SeededRNG):
        mu = sp.Rational(rng.choice(["1/5", "2/5", "3/10", "1/4"]))
        m = sp.Integer(rng.choice([2, 5, 10, 20, 25, 50, 100]))
        s = sp.Integer(rng.choice([5, 10, 20]))
        while (mu * m * 10 * s) % 1 != 0:
            m = sp.Integer(rng.choice([10, 20, 50, 100]))
        ans = sp.simplify(mu * m * 10 * s)
        values = p04_values(ans, [mu * m * s, m * 10 * s, ans / 2], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A block of mass $m={m}\\,\\text{{kg}}$ slides over a horizontal distance "
                f"$s={s}\\,\\text{{m}}$ where the coefficient of friction is "
                f"$\\mu={mu.p}/{mu.q}$ and $g=10\\,\\text{{m/s}}^2$. "
                f"The work done against friction is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Kinetic friction is $f=\\mu mg$ and opposes the motion, "
                                   "so the work done against it over distance $s$ is $fs$."),
                "steps": [
                    {"stepNumber": 1, "title": "Friction force",
                     "bodyLatex": (f"$f = {latex_expr(mu)}\\cdot{m}\\cdot 10 "
                                   f"= {latex_expr(mu * m * 10)}\\,\\text{{N}}$.")},
                    {"stepNumber": 2, "title": "Work against friction",
                     "bodyLatex": (f"$W = f\\cdot{s} = {latex_expr(ans)}\\,\\text{{J}}$.")},
                ],
                "verification_note": f"sympy: W = mu*m*g*s = {ans}.",
            },
        }


class P04AngledForceWork(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025, P04-JEE-019: work done by a
    force applied at an angle to the displacement)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "angled_force_work"
    difficulty = "easy"; tags = ["work-power-energy", "work"]

    def make(self, rng: SeededRNG):
        F = sp.Integer(rng.choice([10, 20, 30, 40]))
        d = sp.Integer(rng.choice([3, 4, 5, 10]))
        th = sp.Integer(rng.choice([60, 120]))
        c = p04_cos_deg(th)
        ans = sp.simplify(F * d * c)
        values = p04_values(ans, [F * d, F * d * p04_cos_deg(90 - th) if th == 60 else F * d * sp.Rational(1, 2),
                                  -ans], positive=False)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A constant force $F={F}\\,\\text{{N}}$ acts at an angle "
                f"$\\theta={th}^\\circ$ with the displacement. The work done by the force "
                f"in a displacement of $d={d}\\,\\text{{m}}$ along its direction of motion is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Work is $W=Fd\\cos\\theta$ for a constant force.",
                "steps": [
                    {"stepNumber": 1, "title": "Cosine factor",
                     "bodyLatex": f"$\\cos{th}^\\circ = {latex_expr(c)}$."},
                    {"stepNumber": 2, "title": "Substitute",
                     "bodyLatex": (f"$W = {F}\\cdot{d}\\cdot({latex_expr(c)}) "
                                   f"= {latex_expr(ans)}\\,\\text{{J}}$.")},
                ],
                "verification_note": f"sympy: W = F*d*cos(theta) = {ans}.",
            },
        }


class P04InclineFrictionWork(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P04-JEE-007: work done by
    friction for motion on an inclined plane, mu supplied cleanly)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "incline_friction_work"
    difficulty = "medium"; tags = ["work-power-energy", "friction", "incline"]

    def make(self, rng: SeededRNG):
        mu = sp.Rational(rng.choice(["1/5", "1/4", "2/5", "1/2"]))
        m = sp.Integer(rng.choice([2, 5, 10]))
        s = sp.Integer(rng.choice([4, 5, 10]))
        th = sp.Integer(60)
        c = p04_cos_deg(th)
        ans = sp.simplify(mu * m * 10 * c * s)
        values = p04_values(ans, [mu * m * 10 * s, mu * m * 10 * p04_cos_deg(30) * s,
                                  m * 10 * c * s], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A block of mass $m={m}\\,\\text{{kg}}$ is pushed a distance "
                f"$s={s}\\,\\text{{m}}$ up a plane inclined at $\\theta={th}^\\circ$ to the "
                f"horizontal, where the coefficient of friction is $\\mu={mu.p}/{mu.q}$ "
                f"and $g=10\\,\\text{{m/s}}^2$. The work done against friction is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("On the incline $N=mg\\cos\\theta$, so friction is "
                                   "$f=\\mu mg\\cos\\theta$ and its work against motion over $s$ is $fs$."),
                "steps": [
                    {"stepNumber": 1, "title": "Normal reaction and friction",
                     "bodyLatex": (f"$f = {latex_expr(mu)}\\cdot{m}\\cdot 10\\cdot\\cos{th}^\\circ "
                                   f"= {latex_expr(mu * m * 10 * c)}\\,\\text{{N}}$.")},
                    {"stepNumber": 2, "title": "Work against friction",
                     "bodyLatex": (f"$W = f\\cdot{s} = {latex_expr(ans)}\\,\\text{{J}}$.")},
                ],
                "verification_note": f"sympy: W = mu*m*g*cos(theta)*s = {ans}.",
            },
        }


class P04SpringPotentialEnergy(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE 2022, WBJEE-SOLVED-093: elastic
    potential energy of a compressed spring)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "spring_potential_energy"
    difficulty = "easy"; tags = ["work-power-energy", "spring"]

    def make(self, rng: SeededRNG):
        k = sp.Integer(rng.choice([200, 500, 800, 1000, 1250]))
        x_str = rng.choice(["0.1", "0.2", "0.3"])
        x = sp.Rational(x_str)
        ans = sp.simplify(k * x**2 / 2)
        values = p04_values(ans, [k * x**2, k * x, k * x**2 / 2 + 1], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A spring of spring constant $k={k}\\,\\text{{N/m}}$ is compressed by "
                f"$x={x_str}\\,\\text{{m}}$. The elastic potential energy stored in it is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Elastic potential energy of a spring compressed by $x$ "
                                   "is $U=\\dfrac{1}{2}kx^2$."),
                "steps": [
                    {"stepNumber": 1, "title": "Apply spring potential energy",
                     "bodyLatex": (f"$U = \\dfrac{{1}}{{2}}\\cdot{k}\\cdot({x_str})^2 "
                                   f"= {latex_expr(ans)}\\,\\text{{J}}$.")},
                ],
                "verification_note": f"sympy: U = k*x^2/2 = {ans}.",
            },
        }


class P04SpringReleaseSpeed(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P04-JEE-020: speed of a
    spring-block system released from a compressed length)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "spring_release_speed"
    difficulty = "medium"; tags = ["work-power-energy", "spring", "conservation"]

    def make(self, rng: SeededRNG):
        k, m = rng.choice([(100, 1), (200, 2), (500, 5), (800, 8), (450, 2), (200, 8)])
        k = sp.Integer(k); m = sp.Integer(m)
        x_str = rng.choice(["0.1", "0.2", "0.4"])
        x = sp.Rational(x_str)
        ans = sp.simplify(x * sp.sqrt(k / m))
        values = p04_values(ans, [x * k / m, sp.simplify(k * x**2 / (2 * m)), x * sp.sqrt(m / k)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A block of mass $m={m}\\,\\text{{kg}}$ attached to a spring of spring "
                f"constant $k={k}\\,\\text{{N/m}}$ on a frictionless table is released from "
                f"rest with the spring compressed by $x={x_str}\\,\\text{{m}}$. "
                f"Its speed as the spring returns to its natural length is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Spring potential converts fully to kinetic energy: "
                                   "$\\dfrac{1}{2}kx^2=\\dfrac{1}{2}mv^2$, so $v=x\\sqrt{k/m}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Energy conversion",
                     "bodyLatex": (f"$\\dfrac{{1}}{{2}}\\cdot{k}\\cdot({x_str})^2 "
                                   f"= \\dfrac{{{m}}}{{2}}v^2$.")},
                    {"stepNumber": 2, "title": "Speed",
                     "bodyLatex": (f"$v = {x_str}\\cdot\\sqrt{{\\dfrac{{{k}}}{{{m}}}}} "
                                   f"= {latex_expr(ans)}\\,\\text{{m/s}}$.")},
                ],
                "verification_note": f"sympy: v = x*sqrt(k/m) = {ans}.",
            },
        }


class P04SpringConstantForceMax(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2023 q066: constant horizontal force on
    a spring-block system starting from the unstretched state)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "spring_constant_force_max"
    difficulty = "medium"; tags = ["work-power-energy", "spring"]

    def make(self, rng: SeededRNG):
        F = sp.Integer(rng.choice([10, 20, 30, 40, 60]))
        k = sp.Integer(rng.choice([5, 10, 20]))
        while (2 * F) % k != 0:
            F = sp.Integer(rng.choice([20, 40, 60]))
        ans = sp.simplify(2 * F / k)
        values = p04_values(ans, [F / k, F / (2 * k), 4 * F / k], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A block tied to a spring of spring constant $k={k}\\,\\text{{N/m}}$ rests on "
                f"a frictionless table with the spring unstretched. A constant horizontal "
                f"force $F={F}\\,\\text{{N}}$ is applied to the block. "
                f"The maximum extension of the spring is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("At maximum extension the block is momentarily at rest, so the "
                                   "work of $F$ equals the spring potential gained: $Fx=\\dfrac{1}{2}kx^2$."),
                "steps": [
                    {"stepNumber": 1, "title": "Work-energy balance",
                     "bodyLatex": (f"${F}x-\\dfrac{{1}}{{2}}\\cdot{k}x^2=0$ gives "
                                   f"$x=\\dfrac{{2\\cdot{F}}}{{{k}}}$.")},
                    {"stepNumber": 2, "title": "Maximum extension",
                     "bodyLatex": f"$x = {latex_expr(ans)}\\,\\text{{m}}$."},
                ],
                "verification_note": f"sympy: x = 2*F/k = {ans}.",
            },
        }


class P04PotentialGradientForce(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2023 q067: force from a quadratic
    potential energy U(x))."""

    unit_id = "P04"; subject_id = "PHYS"; template = "potential_gradient_force"
    difficulty = "medium"; tags = ["work-power-energy", "potential", "conservative"]

    def make(self, rng: SeededRNG):
        a = sp.Integer(rng.choice([1, 2, 3]))
        b = sp.Integer(rng.choice([-5, -2, 3, 4, 6]))
        x0 = sp.Integer(rng.choice([1, 2, 3, 4]))
        while 2 * a * x0 + b == 0:
            b = sp.Integer(rng.choice([5, -3, 7]))
        ans = sp.simplify(-(2 * a * x0 + b))
        values = p04_values(ans, [2 * a * x0 + b, 2 * a * x0 - b, a * x0 + b], positive=False)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The potential energy of a particle moving along a straight line is "
                f"$U(x)=ax^2+bx$ in joules, where $a={a}$ and $b={b}$. "
                f"The force on the particle at $x_0={x0}\\,\\text{{m}}$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("For a one-dimensional potential, $F_x=-\\dfrac{dU}{dx}$. "
                                   "Here $\\dfrac{dU}{dx}=2ax+b$."),
                "steps": [
                    {"stepNumber": 1, "title": "Differentiate the potential",
                     "bodyLatex": (f"$F_x = -(2\\cdot{a}x+({b}))$ at $x={x0}$ gives "
                                   f"$F_x = {latex_expr(ans)}\\,\\text{{N}}$.")},
                ],
                "verification_note": f"sympy: F = -(2*a*x0+b) = {ans}.",
            },
        }


class P04BounceHeightAfterN(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE 2025 PC Q30 bounce family, and the P04
    unit-note bounce law h_n = e^2n h_0)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "bounce_height_after_n"
    difficulty = "easy"; tags = ["work-power-energy", "restitution"]

    def make(self, rng: SeededRNG):
        e = sp.Rational(rng.choice(["1/2", "2/3"]))
        h0 = sp.Integer(rng.choice([16, 27, 32, 45, 64, 80]))
        n = sp.Integer(rng.choice([1, 2, 3]))
        ans = sp.simplify(h0 * e**(2 * n))
        values = p04_values(ans, [h0 * e**n, h0 * e**(2 * (n + 1)), h0 / e**(2 * n)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A ball dropped from a height $h_0={h0}\\,\\text{{m}}$ rebounds from a floor "
                f"with coefficient of restitution $e={e.p}/{e.q}$. "
                f"The height it reaches after the $n$-th bounce, with $n={n}$, is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Each bounce multiplies the rebound speed by $e$, so the rebound "
                                   "height is multiplied by $e^2$ each time: $h_n=e^{2n}h_0$."),
                "steps": [
                    {"stepNumber": 1, "title": "Height after n bounces",
                     "bodyLatex": (f"$h_{n} = ({latex_expr(e)})^{{{2*n}}}\\cdot{h0}$ "
                                   f"with $n={n}$.")},
                    {"stepNumber": 2, "title": "Evaluate",
                     "bodyLatex": f"$h_n = {latex_expr(ans)}\\,\\text{{m}}$."},
                ],
                "verification_note": f"sympy: h_n = h0*e^(2n) = {ans}.",
            },
        }


class P04BounceTotalDistance(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE 2025 PC Q30: total distance covered by
    a bouncing ball before rest)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "bounce_total_distance"
    difficulty = "medium"; tags = ["work-power-energy", "restitution"]

    def make(self, rng: SeededRNG):
        e = sp.Rational(rng.choice(["1/2", "1/3"]))
        h = sp.Integer(rng.choice([6, 12, 18, 24, 30]))
        ans = sp.simplify(h * (1 + e**2) / (1 - e**2))
        values = p04_values(ans, [h / (1 - e**2), h * (1 - e**2) / (1 + e**2),
                                  h * (1 + e) / (1 - e)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A ball dropped from a height $h={h}\\,\\text{{m}}$ bounces on a floor with "
                f"coefficient of restitution $e={e.p}/{e.q}$ until it comes to rest. "
                f"The total distance covered by the ball is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Successive fall heights form a geometric series with ratio $e^2$: "
                                   "total distance is $h+2h(e^2+e^4+\\ldots)=h\\dfrac{1+e^2}{1-e^2}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Sum of the bounce series",
                     "bodyLatex": (f"$D = {h}\\cdot\\dfrac{{1+({latex_expr(e)})^2}}{{1-({latex_expr(e)})^2}}$ "
                                   f"$= {latex_expr(ans)}\\,\\text{{m}}$.")},
                ],
                "verification_note": f"sympy: D = h*(1+e^2)/(1-e^2) = {ans}.",
            },
        }


class P04GrooveRestitutionInterval(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET legacy 2019 Q83: second impact interval
    in a smooth circular groove with restitution e)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "groove_restitution_interval"
    difficulty = "easy"; tags = ["work-power-energy", "restitution", "collision"]

    def make(self, rng: SeededRNG):
        e = sp.Rational(rng.choice(["1/2", "2/3", "1/4"]))
        t = sp.Integer(rng.choice([2, 3, 4, 6, 8, 12]))
        ans = sp.simplify(t / e)
        values = p04_values(ans, [t * e, t * e**2, 2 * t / e], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Two equal smooth balls slide in a circular groove and collide after a "
                f"time $t={t}\\,\\text{{s}}$. If the coefficient of restitution is "
                f"$e={e.p}/{e.q}$, the time between this impact and the next impact is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("At an impact the relative speed of approach is multiplied by $e$ "
                                   "on separation, so the same arc is retraced in time $t/e$."),
                "steps": [
                    {"stepNumber": 1, "title": "New interval",
                     "bodyLatex": (f"$t_{{\\text{{next}}}} = \\dfrac{{{t}}}{{{latex_expr(e)}}} "
                                   f"= {latex_expr(ans)}\\,\\text{{s}}$.")},
                ],
                "verification_note": f"sympy: interval = t/e = {ans}.",
            },
        }


class P04PendulumMaxKE(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2026 Q54: maximum kinetic energy of a
    pendulum bob released at angular displacement theta)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "pendulum_max_ke"
    difficulty = "medium"; tags = ["work-power-energy", "conservation", "pendulum"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([1, 2, 4, 5]))
        l = sp.Integer(rng.choice([1, 2, 5, 10]))
        th = sp.Integer(rng.choice([60, 90]))
        c = p04_cos_deg(th)
        ans = sp.simplify(m * 10 * l * (1 - c))
        values = p04_values(ans, [m * 10 * l * (1 + c), m * 10 * l * c,
                                  m * 10 * l * p04_cos_deg(90 - th)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A simple pendulum of length $l={l}\\,\\text{{m}}$ has a bob of mass "
                f"$m={m}\\,\\text{{kg}}$. Released from rest at an angular displacement "
                f"$\\theta={th}^\\circ$ from the vertical, the maximum kinetic energy of "
                f"the bob (with $g=10\\,\\text{{m/s}}^2$) is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("The bob falls by $l(1-\\cos\\theta)$, and that loss of "
                                   "potential energy becomes its maximum kinetic energy."),
                "steps": [
                    {"stepNumber": 1, "title": "Fall in height",
                     "bodyLatex": (f"$\\Delta h = {l}(1-\\cos{th}^\\circ) "
                                   f"= {latex_expr(l * (1 - c))}\\,\\text{{m}}$.")},
                    {"stepNumber": 2, "title": "Maximum kinetic energy",
                     "bodyLatex": (f"$K_{{\\text{{max}}}} = {m}\\cdot 10\\cdot{latex_expr(l * (1 - c))} "
                                   f"= {latex_expr(ans)}\\,\\text{{J}}$.")},
                ],
                "verification_note": f"sympy: K = m*g*l*(1-cos theta) = {ans}.",
            },
        }


class P04KEPERatioHeight(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025, P04-JEE-015: height where the
    kinetic energy is a given multiple of the potential energy; this single
    PYQ item also backs `fall_speed_height`, whose docstring says so)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "ke_pe_ratio_height"
    difficulty = "medium"; tags = ["work-power-energy", "conservation"]

    def make(self, rng: SeededRNG):
        S = sp.Integer(rng.choice([20, 30, 40, 60, 80, 100]))
        r = sp.Integer(rng.choice([1, 3, 4, 9]))
        while S % (r + 1) != 0:
            S = sp.Integer(rng.choice([40, 60, 80, 100, 120]))
        ans = sp.simplify(S / (r + 1))
        values = p04_values(ans, [S / r, S * r / (r + 1), S / (r - 1) if r > 1 else S], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A particle is released from rest at a height $S={S}\\,\\text{{m}}$ above "
                f"the ground. At a certain height its kinetic energy is $r={r}$ times its "
                f"potential energy. That height above the ground is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Total mechanical energy is $mgS$. At the instant in question "
                                   "$K=rU$ and $K+U=mgS$, so $U=mgS/(r+1)$."),
                "steps": [
                    {"stepNumber": 1, "title": "Share of potential energy",
                     "bodyLatex": (f"$mgh = \\dfrac{{mgS}}{{{r}+1}}$ with $S={S}$ gives "
                                   f"$h=\\dfrac{{{S}}}{{{r+1}}}$.")},
                    {"stepNumber": 2, "title": "Height",
                     "bodyLatex": f"$h = {latex_expr(ans)}\\,\\text{{m}}$."},
                ],
                "verification_note": f"sympy: h = S/(r+1) = {ans}.",
            },
        }


class P04FallSpeedHeight(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2025, P04-JEE-015: speed at a given
    height in free fall from rest, by energy conservation; same single PYQ
    item as `ke_pe_ratio_height`, which carries the primary trace)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "fall_speed_height"
    difficulty = "easy"; tags = ["work-power-energy", "conservation"]

    def make(self, rng: SeededRNG):
        h = sp.Integer(rng.choice([5, 10, 15, 20]))
        drop = sp.Integer(rng.choice([5, 20, 45, 80]))
        S = h + drop
        ans = sp.simplify(sp.sqrt(20 * drop))
        values = p04_values(ans, [sp.sqrt(10 * drop), 20 * drop, sp.sqrt(20 * h)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A particle is released from rest at a height $S={S}\\,\\text{{m}}$ above "
                f"the ground. Taking $g=10\\,\\text{{m/s}}^2$, its speed at a height "
                f"$h={h}\\,\\text{{m}}$ above the ground is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("The loss of potential energy over the fall $S-h$ becomes "
                                   "$\\dfrac{1}{2}mv^2$, so $v=\\sqrt{2g(S-h)}$."),
                "steps": [
                    {"stepNumber": 1, "title": "Fall distance",
                     "bodyLatex": f"$S-h = {S}-{h} = {drop}\\,\\text{{m}}$."},
                    {"stepNumber": 2, "title": "Speed",
                     "bodyLatex": (f"$v = \\sqrt{{2\\cdot 10\\cdot{drop}}} "
                                   f"= {latex_expr(ans)}\\,\\text{{m/s}}$.")},
                ],
                "verification_note": f"sympy: v = sqrt(2*g*(S-h)) = {ans}.",
            },
        }


class P04BulletPenetrationExtra(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2024, P04-JEE-021: further penetration
    after losing one third of the speed)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "bullet_penetration_extra"
    difficulty = "hard"; tags = ["work-power-energy", "work-energy-theorem", "resistance"]

    def make(self, rng: SeededRNG):
        s = sp.Integer(rng.choice([20, 25, 30, 40, 50, 60, 75, 80, 100]))
        ans = sp.simplify(4 * s / 5)
        values = p04_values(ans, [s / 2, 2 * s / 3, s], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A bullet fired into a fixed target loses one third of its velocity after "
                f"travelling $s={s}\\,\\text{{mm}}$. Against a constant resistive force, "
                f"the further distance it travels before coming to rest is, in mm,"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("With constant resistance, the kinetic energy lost is proportional "
                                   "to the distance travelled against it. Losing one third of the speed "
                                   "loses $1-(2/3)^2=5/9$ of the initial kinetic energy."),
                "steps": [
                    {"stepNumber": 1, "title": "Remaining energy share",
                     "bodyLatex": (f"Remaining share $(2/3)^2=4/9$ of the initial energy, so the "
                                   f"extra distance is $\\dfrac{{4/9}}{{5/9}}\\cdot{s}$.")},
                    {"stepNumber": 2, "title": "Extra distance",
                     "bodyLatex": (f"$D = \\dfrac{{4}}{{5}}\\cdot{s} = {latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: D = 4*s/5 = {ans}.",
            },
        }


class P04ChainTableWork(BaseGenerator):
    """Tier 1 — PYQ-backed (WBJEE 2023 PC Q30: work to pull a hanging
    uniform rope onto a frictionless table)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "chain_table_work"
    difficulty = "medium"; tags = ["work-power-energy", "potential"]

    def make(self, rng: SeededRNG):
        mh = sp.Integer(rng.choice([1, 2, 3, 6]))
        Lh = sp.Integer(rng.choice([2, 3, 4, 6]))
        while (mh * Lh) % 2 != 0:
            Lh = sp.Integer(rng.choice([2, 4, 6]))
        ans = sp.simplify(mh * 10 * Lh / 2)
        values = p04_values(ans, [mh * 10 * Lh, mh * 10 * Lh / 4, mh * Lh], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A uniform rope lies partly on a frictionless horizontal table with a "
                f"hanging portion of mass $m_h={mh}\\,\\text{{kg}}$ and length "
                f"$L={Lh}\\,\\text{{m}}$ over the edge. Taking $g=10\\,\\text{{m/s}}^2$, "
                f"the work done in pulling the hanging portion onto the table is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Each element of the hanging part is raised to table level; "
                                   "equivalently the centre of mass of the hanging part rises by $L/2$."),
                "steps": [
                    {"stepNumber": 1, "title": "Rise of the hanging centre of mass",
                     "bodyLatex": (f"$\\Delta h = \\dfrac{{{Lh}}}{{2}} "
                                   f"= {latex_expr(sp.Rational(Lh, 2))}\\,\\text{{m}}$.")},
                    {"stepNumber": 2, "title": "Work against gravity",
                     "bodyLatex": (f"$W = {mh}\\cdot 10\\cdot{latex_expr(sp.Rational(Lh, 2))} "
                                   f"= {latex_expr(ans)}\\,\\text{{J}}$.")},
                ],
                "verification_note": f"sympy: W = m_h*g*L/2 = {ans}.",
            },
        }


class P04DragWorkDrop(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P04-JEE-008: work done by an
    unknown resistive force on a falling drop)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "drag_work_drop"
    difficulty = "medium"; tags = ["work-power-energy", "work-energy-theorem"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([1, 2]))
        H = sp.Integer(rng.choice([20, 45, 80, 125]))
        v = sp.Integer(rng.choice([5, 10]))
        ans = sp.simplify(m * v**2 / 2 - m * 10 * H)
        values = p04_values(ans, [m * 10 * H - m * v**2 / 2, m * v**2 / 2 + m * 10 * H,
                                  -m * 10 * H], positive=False)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A body of mass $m={m}\\,\\text{{kg}}$ starts from rest and falls through "
                f"$H={H}\\,\\text{{m}}$, hitting the ground with speed $v={v}\\,\\text{{m/s}}$. "
                f"Taking $g=10\\,\\text{{m/s}}^2$, the work done by the resistive force during "
                f"the fall is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Work-energy theorem for all forces: gravity does $mgH$ and the "
                                   "resistive force does $W_r$, together equal to the final kinetic energy."),
                "steps": [
                    {"stepNumber": 1, "title": "Energy balance",
                     "bodyLatex": (f"${m}\\cdot 10\\cdot{H}+W_r=\\dfrac{{{m}}}{{2}}\\cdot{v}^2$.")},
                    {"stepNumber": 2, "title": "Resistive work",
                     "bodyLatex": (f"$W_r = {latex_expr(m * v**2 / 2)}-{m * 10 * H} "
                                   f"= {latex_expr(ans)}\\,\\text{{J}}$.")},
                ],
                "verification_note": f"sympy: W_r = m*v^2/2-m*g*H = {ans}.",
            },
        }


class P04DrillingPowerHeating(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2024 q047: temperature rise from a
    drilling machine of given power and efficiency)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "drilling_power_heating"
    difficulty = "hard"; tags = ["work-power-energy", "power"]

    def make(self, rng: SeededRNG):
        P = sp.Integer(rng.choice([500, 1000, 2000]))
        M = sp.Integer(rng.choice([2, 4, 5]))
        s = sp.Integer(rng.choice([100, 250, 500]))
        eta = sp.Integer(rng.choice([50, 75, 80]))
        # t is drawn as a multiple of the reduced denominator, so the
        # temperature rise below is always an exact integer (no redraw loop).
        _den = int(100 * M * s)
        _g = sp.igcd(int(eta * P), _den)
        t = sp.Integer((_den // _g) * rng.choice([1, 2]))
        ans = sp.simplify(eta * P * t / (100 * M * s))
        values = p04_values(ans, [P * t / (M * s), eta * P * t / (M * s),
                                  ans / 2], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A drilling machine of power $P={P}\\,\\text{{W}}$ works for "
                f"$t={t}\\,\\text{{s}}$ on a block of mass $M={M}\\,\\text{{kg}}$ with "
                f"specific heat $s={s}$ in SI units. The machine delivers a fraction "
                f"$\\eta={eta}\\%$ of its power to heating the block. "
                f"The rise in temperature of the block is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Only the fraction $\\eta$ of the supplied energy heats the block: "
                                   "$\\eta Pt = Ms\\Delta T$ with $\\eta$ as a percentage."),
                "steps": [
                    {"stepNumber": 1, "title": "Heat delivered",
                     "bodyLatex": (f"$Q = \\dfrac{{{eta}}}{{100}}\\cdot{P}\\cdot{t} "
                                   f"= {latex_expr(sp.Rational(eta * P * t, 100))}\\,\\text{{J}}$.")},
                    {"stepNumber": 2, "title": "Temperature rise",
                     "bodyLatex": (f"$\\Delta T = \\dfrac{{Q}}{{{M}\\cdot{s}}} "
                                   f"= {latex_expr(ans)}$ degrees.")},
                ],
                "verification_note": f"sympy: dT = eta*P*t/(100*M*s) = {ans}.",
            },
        }


class P04ConstantPowerSpeed(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2023 q044: constant power supplied to a
    system from rest; speed after time t)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "constant_power_speed"
    difficulty = "medium"; tags = ["work-power-energy", "power"]

    def make(self, rng: SeededRNG):
        # Deterministic perfect-square construction: pick the target speed
        # first, then a (P, t, m) triple with 2Pt/m = v^2 exactly, so the
        # key is always an integer (no best-effort redraw loop).
        _cands = []
        for _m in (1, 2, 4, 5, 8):
            for _v in (4, 6, 8, 10, 12, 15, 20, 25, 30):
                for _t in (2, 4, 5, 8, 10, 20):
                    if (_m * _v * _v) % (2 * _t) == 0:
                        _P = (_m * _v * _v) // (2 * _t)
                        if 100 <= _P <= 4000:
                            _cands.append((_P, _t, _m, _v))
        P_i, t_i, m_i, v_i = rng.choice(_cands)
        P = sp.Integer(P_i); t = sp.Integer(t_i); m = sp.Integer(m_i)
        ans = sp.Integer(v_i)
        assert bool(sp.sqrt(2 * P * t / m).is_integer)
        values = p04_values(ans, [sp.sqrt(P * t / m), P * t / m, ans / 2], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A machine of constant power $P={P}\\,\\text{{W}}$ drives a body of mass "
                f"$m={m}\\,\\text{{kg}}$ starting from rest. After $t={t}\\,\\text{{s}}$ "
                f"of motion, the speed of the body is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Constant power supplies energy $Pt$, which becomes kinetic energy "
                                   "from rest: $Pt=\\dfrac{1}{2}mv^2$."),
                "steps": [
                    {"stepNumber": 1, "title": "Energy supplied",
                     "bodyLatex": (f"$E = {P}\\cdot{t} = {latex_expr(P * t)}\\,\\text{{J}}$ "
                                   f"$= \\dfrac{{{m}}}{{2}}v^2$.")},
                    {"stepNumber": 2, "title": "Speed",
                     "bodyLatex": (f"$v = \\sqrt{{\\dfrac{{2\\cdot{P}\\cdot{t}}}{{{m}}}}} "
                                   f"= {latex_expr(ans)}\\,\\text{{m/s}}$.")},
                ],
                "verification_note": f"sympy: v = sqrt(2*P*t/m) = {ans}.",
            },
        }


class P04ConservativeWorkPotentialDiff(BaseGenerator):
    """Tier 1 — PYQ-backed (JEE Main 2026, P04-JEE-002, and JEE Main 2025,
    P04-JEE-012: work of a conservative force from endpoint potentials)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "conservative_work_potential_diff"
    difficulty = "easy"; tags = ["work-power-energy", "conservative", "potential"]

    def make(self, rng: SeededRNG):
        Ui = sp.Integer(rng.choice([30, 50, 80, 120, 200]))
        Uf = sp.Integer(rng.choice([10, 20, 40, 60]))
        while Uf >= Ui:
            Uf = sp.Integer(rng.choice([5, 15, 25]))
        ans = sp.simplify(Ui - Uf)
        values = p04_values(ans, [Uf - Ui, Ui + Uf, Ui], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A particle moves under a conservative force from a point where the "
                f"potential energy is $U_i={Ui}\\,\\text{{J}}$ to a point where it is "
                f"$U_f={Uf}\\,\\text{{J}}$, along any path. The work done by the "
                f"conservative force is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("For a conservative force the work depends only on the endpoints: "
                                   "$W=U_i-U_f=-\\Delta U$, the same along every path."),
                "steps": [
                    {"stepNumber": 1, "title": "Endpoint difference",
                     "bodyLatex": (f"$W = {Ui}-{Uf} = {latex_expr(ans)}\\,\\text{{J}}$ "
                                   f"along every path.")},
                ],
                "verification_note": f"sympy: W = Ui-Uf = {ans}.",
            },
        }


class P04MomentumKEValue(BaseGenerator):
    """Tier 2 — canonical gap-fill (P04 unit scope section 1: the
    momentum-kinetic-energy link K = p^2/(2m) as an isolated value)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "momentum_ke_value"
    difficulty = "easy"; tags = ["work-power-energy", "momentum"]

    def make(self, rng: SeededRNG):
        m = sp.Integer(rng.choice([2, 4, 8, 18]))
        p = sp.Integer(rng.choice([6, 12, 20, 30, 60]))
        ans = sp.simplify(p**2 / (2 * m))
        values = p04_values(ans, [p**2 / m, p * m / 2, p / (2 * m)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A particle of mass $m={m}\\,\\text{{kg}}$ has linear momentum "
                f"$p={p}\\,\\text{{kg m/s}}$. Its kinetic energy is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Kinetic energy in terms of momentum is $K=\\dfrac{p^2}{2m}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Substitute",
                     "bodyLatex": (f"$K = \\dfrac{{{p}^2}}{{2\\cdot{m}}} "
                                   f"= {latex_expr(ans)}\\,\\text{{J}}$.")},
                ],
                "verification_note": f"sympy: K = p^2/(2*m) = {ans}.",
            },
        }


class P04KEGainPercent(BaseGenerator):
    """Tier 2 — canonical gap-fill (P04 unit scope section 1: percentage
    gain in kinetic energy when momentum grows by a given percentage)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "ke_gain_percent"
    difficulty = "easy"; tags = ["work-power-energy", "momentum", "percentage"]

    def make(self, rng: SeededRNG):
        q = sp.Integer(rng.choice([10, 20, 25, 50, 100, 40, 60]))
        ans = sp.simplify((1 + q / 100) ** 2 - 1)
        ans_pct = sp.simplify(ans * 100)
        values = p04_values(ans_pct, [2 * q, q, sp.simplify(100 * (1 + q / 100))], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The linear momentum of a particle increases by $q={q}\\%$. "
                f"The percentage increase in its kinetic energy is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("Since $K\\propto p^2$, a factor $(1+q/100)$ in momentum gives a "
                                   "factor $(1+q/100)^2$ in kinetic energy."),
                "steps": [
                    {"stepNumber": 1, "title": "Energy factor",
                     "bodyLatex": (f"$K'/K = (1+{q}/100)^2 = {latex_expr((1 + q / 100) ** 2)}$.")},
                    {"stepNumber": 2, "title": "Percentage increase",
                     "bodyLatex": (f"$\\left({latex_expr((1 + q / 100) ** 2)}-1\\right)\\cdot 100 "
                                   f"= {latex_expr(ans_pct)}$.")},
                ],
                "verification_note": f"sympy: pct = ((1+q/100)^2-1)*100 = {ans_pct}.",
            },
        }


class P04EqualMomentumKERatio(BaseGenerator):
    """Tier 2 — canonical gap-fill (P04 unit scope section 1: at equal
    momentum, K is inversely proportional to mass)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "equal_momentum_ke_ratio"
    difficulty = "easy"; tags = ["work-power-energy", "momentum"]

    def make(self, rng: SeededRNG):
        m1 = sp.Integer(rng.choice([1, 2, 3, 4]))
        ratio = sp.Integer(rng.choice([2, 3, 4, 5]))
        m2 = m1 * ratio
        ans = sp.simplify(m2 / m1)
        values = p04_values(ans, [m1 / m2, sp.sqrt(ratio), ratio**2], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Two particles have the same magnitude of linear momentum. Their masses "
                f"are $m_1={m1}\\,\\text{{kg}}$ and $m_2={m2}\\,\\text{{kg}}$. "
                f"The ratio of their kinetic energies, first particle to second, is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("At fixed momentum $K=p^2/(2m)\\propto 1/m$, so "
                                   "$K_1/K_2=m_2/m_1$."),
                "steps": [
                    {"stepNumber": 1, "title": "Inverse mass ratio",
                     "bodyLatex": (f"$K_1/K_2 = \\dfrac{{{m2}}}{{{m1}}} "
                                   f"= {latex_expr(ans)}$.")},
                ],
                "verification_note": f"sympy: ratio = m2/m1 = {ans}.",
            },
        }


class P04VerticalLoopBottomSpeed(BaseGenerator):
    """Tier 2 — canonical gap-fill (P04 unit scope section 3: minimum
    bottom speed sqrt(5gR) for a string loop, from energy conservation)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "vertical_loop_bottom_speed"
    difficulty = "hard"; tags = ["work-power-energy", "conservation", "vertical-circle"]

    RADII = ["0.4", "0.9", "1.6", "2.5", "3.6", "4.9"]

    def make(self, rng: SeededRNG):
        R_str = rng.choice(self.RADII)
        R = sp.Rational(R_str)
        ans = sp.simplify(sp.sqrt(5 * G * R))
        values = p04_values(ans, [sp.sqrt(G * R), sp.sqrt(4 * G * R), sp.sqrt(6 * G * R)], positive=True)
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A bob on a light string moves in a vertical circle of radius "
                f"$R={R_str}\\,\\text{{m}}$ with $g=10\\,\\text{{m/s}}^2$. The minimum speed "
                f"it must have at the lowest point to complete the circle is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("At the top the string just stays taut when $v_{top}=\\sqrt{gR}$; "
                                   "energy conservation over the diameter $2R$ then fixes the bottom speed."),
                "steps": [
                    {"stepNumber": 1, "title": "Top-speed condition",
                     "bodyLatex": (f"$v_{{\\text{{top}}}}^2=gR={latex_expr(G * R)}$ in SI units.")},
                    {"stepNumber": 2, "title": "Energy to the bottom",
                     "bodyLatex": (f"$v_{{\\text{{bot}}}}^2 = gR+4gR = 5\\cdot 10\\cdot{R_str} "
                                   f"= {latex_expr(ans**2)}$, so $v_{{\\text{{bot}}}}={latex_expr(ans)}\\,\\text{{m/s}}$.")},
                ],
                "verification_note": f"sympy: v_bot = sqrt(5*g*R) = {ans}.",
            },
        }


class P04InverseForceWork(BaseGenerator):
    """Tier 1 — PYQ-backed (JELET 2022 q047: retarding force F = -k/x acting
    between x1 and x2 on a moving block; kinetic energy at x2 from the
    work-energy theorem with ln(x2/x1) supplied)."""

    unit_id = "P04"; subject_id = "PHYS"; template = "inverse_force_work"
    difficulty = "medium"; tags = ["work-power-energy", "work-energy-theorem", "variable-force"]

    def make(self, rng: SeededRNG):
        m_i, v_i, k, ratio = rng.choice([
            (1, 2, sp.Rational(1, 2), 10), (2, 3, sp.Integer(1), 10),
            (1, 4, sp.Integer(2), 10), (2, 2, sp.Rational(1, 2), 100),
            (4, 3, sp.Integer(1), 100), (1, 5, sp.Integer(1), 10),
            (2, 4, sp.Integer(2), 100), (4, 2, sp.Rational(1, 2), 10),
            (1, 3, sp.Rational(1, 2), 100), (2, 5, sp.Integer(2), 10),
            (4, 4, sp.Integer(1), 10), (1, 6, sp.Integer(2), 100),
        ])
        m = sp.Integer(m_i); v = sp.Integer(v_i); k = sp.Rational(k)
        x1 = sp.Integer(rng.choice([5, 10, 20, 25, 50]))
        x2 = x1 * ratio
        ln_val = sp.Rational(23, 10) if ratio == 10 else sp.Rational(46, 10)
        ke1 = sp.simplify(m * v ** 2 / 2)
        work = sp.simplify(-k * ln_val)
        ans = sp.simplify(ke1 + work)
        assert ans > 0
        values = p04_values(ans, [ke1, ke1 - work, ke1 + k], positive=True)
        options, correct = build_options(rng, values, [0])
        k_str = "0.5" if k == sp.Rational(1, 2) else str(int(k))
        ln_str = "2.3" if ratio == 10 else "4.6"
        return {
            "stem": (
                f"A block of mass $m={m}\\,\\text{{kg}}$ moves on a smooth horizontal "
                f"surface with speed $v={v}\\,\\text{{m/s}}$ at $x_1={x1}\\,\\text{{m}}$. "
                f"A retarding force $F_r=-k/x$ acts on the block between $x_1$ and "
                f"$x_2={x2}\\,\\text{{m}}$, where $k={k_str}\\,\\text{{J}}$. Given "
                f"$\\ln(x_2/x_1)={ln_str}$, the kinetic energy of the block at $x_2$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": ("By the work-energy theorem the change in kinetic energy "
                                   "equals the work of the retarding force: "
                                   "$W=\\int_{x_1}^{x_2}(-k/x)\\,dx=-k\\ln(x_2/x_1)$."),
                "steps": [
                    {"stepNumber": 1, "title": "Initial kinetic energy",
                     "bodyLatex": (f"$KE_1 = \\dfrac{{1}}{{2}}mv^2 = \\dfrac{{1}}{{2}}\\cdot{m}\\cdot{v}^2 "
                                   f"= {latex_expr(ke1)}\\,\\text{{J}}$.")},
                    {"stepNumber": 2, "title": "Work of the retarding force",
                     "bodyLatex": (f"$W = -{k_str}\\cdot\\ln\\dfrac{{{x2}}}{{{x1}}} "
                                   f"= -{k_str}\\times{ln_str} = {latex_expr(work)}\\,\\text{{J}}$.")},
                    {"stepNumber": 3, "title": "Final kinetic energy",
                     "bodyLatex": (f"$KE_2 = KE_1 + W = {latex_expr(ke1)}+({latex_expr(work)}) "
                                   f"= {latex_expr(ans)}\\,\\text{{J}}$.")},
                ],
                "verification_note": f"sympy: KE2 = m*v^2/2 - k*ln(x2/x1) = {ans}.",
            },
        }
