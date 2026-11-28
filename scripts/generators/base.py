"""Phase 15 base: seeded RNG, LaTeX rendering, option/distractor builders, verification.

Design invariants (AGENTS.md §1.3, §2, §4.1, §5.2):
- Every generator is a *pure function of a seed*: all randomness flows through SeededRNG.
- Correct answers and distractors are derived with sympy (never hard-coded), so the
  emitted bank is independently re-derivable by verify_bank.py.
- No backend, no PDFs: output is JSON + LaTeX text only.
"""
from __future__ import annotations
import random
import sympy as sp

LETTERS = ["A", "B", "C", "D", "E", "F"]


class SeededRNG:
    """Thin wrapper over random.Random so generation is fully reproducible."""

    def __init__(self, seed: int):
        self._r = random.Random(seed)

    def randint(self, a: int, b: int) -> int:
        return self._r.randint(a, b)

    def choice(self, seq):
        return self._r.choice(seq)

    def sample(self, seq, k):
        return self._r.sample(seq, k)

    def shuffle(self, seq):
        self._r.shuffle(seq)
        return seq


def latex_expr(e) -> str:
    """Render a sympy expression to LaTeX (clean fractions, dot multiplication)."""
    return sp.latex(
        sp.simplify(e),
        mul_symbol="\\cdot",
        fold_frac_powers=True,
        ln_notation=True,
        mat_str="pmatrix",
    )


def tex(e) -> str:
    """Wrap a sympy expression as a $...$ LaTeX string for the data schema."""
    return "$" + latex_expr(e) + "$"


def assert_distinct(values, ctx: str = "") -> None:
    for i in range(len(values)):
        for j in range(i + 1, len(values)):
            if sp.simplify(values[i] - values[j]) == 0:
                raise AssertionError(
                    f"Duplicate option values: {values[i]} == {values[j]} {ctx}"
                )


def build_options(rng: SeededRNG, values, correct_indices):
    """Shuffle `values` (sympy exprs); return (options, correct_letters).

    `correct_indices` are canonical positions in `values` whose latex is the key.
    """
    n = len(values)
    assert_distinct(values, ctx=f"n={n}")
    perm = list(range(n))
    rng.shuffle(perm)
    letters = LETTERS[:n]
    options = []
    correct_letters = []
    for pos, src in enumerate(perm):
        options.append(
            {"id": letters[pos], "latex": tex(values[src]), "figure": None}
        )
        if src in correct_indices:
            correct_letters.append(letters[pos])
    return options, correct_letters


def verification(note: str) -> dict:
    return {"method": "sympy", "verifiedAt": "2026-11-28", "note": note}


class BaseGenerator:
    """Subclass and implement `make(rng)` returning the raw question dict."""

    unit_id: str = None
    subject_id: str = None
    template: str = "base"
    category: int = 1  # 1 = single-correct (+12/-3); 2 = multi-correct (+24*c/C, 0 neg)
    difficulty: str = "medium"
    tags: list = []
    # Optional independent checks: list of (seed, expected_correct_letters)
    EXAMPLES: list = []

    def make(self, rng: SeededRNG) -> dict:
        raise NotImplementedError

    def generate(self, rng: SeededRNG) -> dict:
        out = self.make(rng)
        out.setdefault("category", self.category)
        out.setdefault("difficulty", self.difficulty)
        out.setdefault("tags", list(self.tags))
        out["template"] = self.template
        sol = out["solution"]
        note = sol.pop("verification_note", "")
        sol.setdefault("conceptSummary", "")
        sol.setdefault("steps", [])
        sol["verification"] = verification(note)
        return out
