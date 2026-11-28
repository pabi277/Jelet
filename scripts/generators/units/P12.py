"""P12 · Reflection of Light — SymPy-verified procedural generators.

Plane-mirror image geometry, inclined-mirror image count, and spherical-mirror
(mirror formula / magnification) using the real-is-positive convention (all
distances positive for a real object and real image, so no sign ambiguity).
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr


class P12PlaneMirrorDistance(BaseGenerator):
    unit_id = "P12"; subject_id = "PHYS"; template = "plane_mirror_distance"
    difficulty = "easy"; tags = ["plane-mirror", "image-distance"]

    def make(self, rng: SeededRNG):
        d = sp.Integer(rng.choice([10, 15, 20, 25, 30, 40, 50]))
        ans = 2 * d
        values = [ans, d, d / 2, 3 * d]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A point object is placed ${d}\\,\\text{{cm}}$ in front of a plane mirror. "
                f"The distance between the object and its image is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "A plane mirror forms a virtual image as far behind the mirror as the object is in front, so object–image separation = $2d$.",
                "steps": [
                    {"stepNumber": 1, "title": "Image position", "bodyLatex": f"Image is ${d}\\,\\text{{cm}}$ behind the mirror; object is ${d}\\,\\text{{cm}}$ in front."},
                    {"stepNumber": 2, "title": "Separation", "bodyLatex": f"Distance $= d + d = 2d = {latex_expr(ans)}\\,\\text{{cm}}$."},
                ],
                "verification_note": f"sympy: 2*d = {ans} cm.",
            },
        }


class P12InclinedMirrors(BaseGenerator):
    unit_id = "P12"; subject_id = "PHYS"; template = "inclined_mirrors"
    difficulty = "medium"; tags = ["inclined-mirrors", "number-of-images"]

    def make(self, rng: SeededRNG):
        theta = sp.Integer(rng.choice([30, 45, 60, 90, 120]))  # all divide 360
        n = 360 // theta - 1
        values = [n, n + 1, n - 1, n + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"Two plane mirrors are inclined at an angle $\\theta = {theta}^\\circ$. "
                f"The number of images formed of an object placed between them is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "For $\\theta$ dividing $360^\\circ$, number of images $n = 360/\\theta - 1$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the formula", "bodyLatex": f"$n = \\dfrac{{360}}{{{theta}}} - 1 = {360 // theta} - 1 = {latex_expr(n)}$."},
                ],
                "verification_note": f"sympy: 360//theta - 1 = {n}.",
            },
        }


class P12SphericalMirrorV(BaseGenerator):
    unit_id = "P12"; subject_id = "PHYS"; template = "spherical_mirror_v"
    difficulty = "medium"; tags = ["concave-mirror", "mirror-formula", "image-distance"]

    def make(self, rng: SeededRNG):
        f = sp.Integer(rng.choice([10, 15, 20, 25]))
        u = sp.Integer(rng.choice([30, 40, 50, 60]))
        while u <= f:
            u = sp.Integer(rng.choice([30, 40, 50, 60]))
        v = u * f / (u - f)
        values = [v, u * f / (f - u), (u - f) / (u * f), f - u]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"A concave mirror of focal length $f={f}\\,\\text{{cm}}$ forms an image of an "
                f"object placed $u={u}\\,\\text{{cm}}$ in front of it. The image distance $v$ "
                f"(using $1/f = 1/u + 1/v$) is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Mirror formula $\\frac{1}{f}=\\frac{1}{u}+\\frac{1}{v}$ gives $v = \\frac{uf}{u-f}$.",
                "steps": [
                    {"stepNumber": 1, "title": "Solve for v", "bodyLatex": f"$\\dfrac{{1}}{{v}} = \\dfrac{{1}}{{f}} - \\dfrac{{1}}{{u}} = \\dfrac{{u-f}}{{uf}}$, so $v = \\dfrac{{uf}}{{u-f}} = \\dfrac{{{u}\\cdot{f}}}{{{u}-{f}}} = {latex_expr(v)}\\,\\text{{cm}}$."},
                ],
                "verification_note": f"sympy: v = u*f/(u-f) = {v} cm.",
            },
        }


class P12SphericalMirrorMag(BaseGenerator):
    unit_id = "P12"; subject_id = "PHYS"; template = "spherical_mirror_mag"
    difficulty = "hard"; tags = ["concave-mirror", "magnification"]

    def make(self, rng: SeededRNG):
        f = sp.Integer(rng.choice([10, 15, 20]))
        u = sp.Integer(rng.choice([30, 40, 50, 60]))
        while u <= 2 * f:
            u = sp.Integer(rng.choice([30, 40, 50, 60]))
        v = u * f / (u - f)
        m = v / u  # = f/(u-f)  (magnitude)
        values = [m, -m, 2 * m, 1 / m]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"For the same concave mirror ($f={f}\\,\\text{{cm}}$, object at $u={u}\\,\\text{{cm}}$), "
                f"the magnitude of the linear magnification $|m| = |v/u|$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "Magnification $|m| = v/u = f/(u-f)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Use v from the mirror formula", "bodyLatex": f"$v = {latex_expr(v)}\\,\\text{{cm}}$, so $|m| = \\dfrac{{v}}{{u}} = \\dfrac{{{latex_expr(v)}}}{{{u}}} = {latex_expr(m)}$."},
                ],
                "verification_note": f"sympy: m = v/u = {m}.",
            },
        }
