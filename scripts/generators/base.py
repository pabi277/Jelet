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
    """Render a sympy expression to LaTeX (clean fractions, dot multiplication).

    Uses the ``"dot"`` mul-symbol preset so the output is ``\\cdot x`` (valid LaTeX),
    never the broken ``\\cdotx`` produced by a raw ``"\\cdot"`` string.
    """
    return sp.latex(
        sp.simplify(e),
        mul_symbol="dot",
        fold_frac_powers=True,
        ln_notation=True,
        mat_str="pmatrix",
    )


def tex(e) -> str:
    """Wrap a sympy expression as a $...$ LaTeX string for the data schema."""
    return "$" + latex_expr(e) + "$"


def _is_finite(v) -> bool:
    """True when a sympy value is a finite real number (no zoo/oo/nan)."""
    if v is None:
        return False
    try:
        f = sp.nsimplify(sp.N(v))
    except (TypeError, ValueError):
        return False
    # reject complex infinity / oo / nan
    if v in (sp.zoo, sp.oo, -sp.oo, sp.nan):
        return False
    return v.is_real and v.is_finite


def assert_distinct(values, ctx: str = "") -> None:
    """Assert all option values are pairwise distinct finite numbers."""
    for i in range(len(values)):
        for j in range(i + 1, len(values)):
            if sp.simplify(values[i] - values[j]) == 0:
                raise AssertionError(
                    f"Duplicate option values: {values[i]} == {values[j]} {ctx}"
                )
    for v in values:
        if not _is_finite(v):
            raise AssertionError(f"Non-finite option value {v} {ctx}")


def build_options(rng: SeededRNG, values, correct_indices):
    """Shuffle `values` (sympy exprs); return (options, correct_letters).

    `correct_indices` are canonical positions in `values` whose latex is the key.
    All values must be distinct finite numbers (enforced by assert_distinct).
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


def build_options_cat2(rng: SeededRNG, items):
    """Category-II option builder for statement-based (boolean) questions.

    `items` is a list of (latex_str, truth_bool). The truth-valued statements are
    keyed; options are shuffled (by their latex) so the key letter varies by seed.
    All option latex strings must be distinct.
    """
    latex_list = [it[0] for it in items]
    if len(set(latex_list)) != len(latex_list):
        raise AssertionError("Duplicate Category-II option statements")
    order = list(range(len(items)))
    rng.shuffle(order)
    letters = LETTERS[:len(items)]
    options = [{"id": letters[pos], "latex": latex_list[src], "figure": None}
               for pos, src in enumerate(order)]
    correct = [letters[pos] for pos, src in enumerate(order) if items[src][1]]
    return options, correct


def build_options_text(rng: SeededRNG, values, correct_indices):
    """Cat-I option builder for TEXT-valued options (dimensional formulas,
    unit names, quantity names, equations — P01 families whose keys are not
    numbers). `values` are raw LaTeX bodies WITHOUT surrounding `$`; each is
    wrapped as `$...$`. Mirrors `build_options`: shuffle, letter ids, and the
    canonical positions whose text becomes the key. All values must be
    distinct strings (numeric `assert_distinct` does not apply here; the
    text uniqueness gate lives in `verify_bank.py` for `"text"` SPECs).
    """
    n = len(values)
    if len(set(values)) != n:
        raise AssertionError(f"Duplicate text option values: {values}")
    perm = list(range(n))
    rng.shuffle(perm)
    letters = LETTERS[:n]
    options = []
    correct_letters = []
    for pos, src in enumerate(perm):
        options.append(
            {"id": letters[pos], "latex": f"${values[src]}$", "figure": None}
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
    tags: tuple = ()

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
