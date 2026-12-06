# Phase 20 — Template Authoring Guide

> **Owner amendment (2026-12-06) — EXACTLY FOUR:** every question type/template,
> **existing and new**, must emit **exactly 4 questions** when its unit is processed
> or normalized in Phase 20. This supersedes the older 3–4/new-only count rule and
> the freeze on legacy template counts. Normalize one unit at a time; do not bulk
> regenerate unrelated units. Retain the first four seeded draws of each legacy
> type, preserve retained question IDs, stems, options, keys and solutions, and never
> reuse removed IDs. Only `qNumber` and bank/manifest count metadata may change.
> Retain append-only registry/seed order. Pool exhaustion below four is a failure,
> not an exception. M02 is normalized here; M01 and other units are unchanged and
> need separate normalization work. Historical evidence remains historical; changed
> banks require fresh gates and reviewer approval before DONE.


> **Companion to:** `plan.md` (strategy) · `unit-workflow.md` (execution) ·
> `units-tracker.md` (progress).
> **This file is the deep reference for authoring a new template question.** Read it
> before writing any generator class. It is written to be reusable by students and future
> contributors: it explains *why* each rule exists, not just *what* to do.

---

## 1. What a "template" is

A **template** is one `Generator` subclass in `scripts/generators/units/<UID>.py`. It
represents one *question type* for one unit. The bank builder runs every registered
template of a unit over a seeded RNG and emits `per_tpl` questions per template into the
unit's bank.

- **One class = one template = one question type.** If a unit needs a new *kind* of
  question, write a new class.
- A class is a **pure function of a seed**: `make(rng)` consumes only the `SeededRNG` and
  returns a question dict. No global state, no time, no randomness outside `rng`.
- The correct answer is **computed with SymPy** from the parameters drawn from `rng`.
  Distractors are algebraic variants of the same symbolic expression — plausible but
  provably wrong.

**Historical inventory at Phase 20 start:** 42 units · 170 templates · 1,684 questions. 40 units have
4 templates; E07 and E08 have 5. Existing templates were built at
`DEFAULT_PER_TEMPLATE = 10` (E07 = 8).

**Phase 20 rule (locked):** every template contributes **exactly 4 questions**,
including existing templates when their unit is processed. Retained content and IDs
stay unchanged; legacy surplus draws are removed as authorized above. Breadth of *types*,
not depth per type, is what Phase 20 adds.

---

## 1A. Sourcing a template: the tier model (locked)

Phase 20 does not invent templates in a vacuum, and it does not mirror PYQs blindly. Every
new template is sourced in one of three tiers, decided **before** authoring (full survey
procedure in `unit-workflow.md` Step 0):

| Tier | What it is | Author it? |
|:-----|:-----------|:----------:|
| **Tier 1 — PYQ-backed** | A problem type **actually asked** in the combined JELET + WBJEE + JEE PYQ corpora (Drive) for this unit | **Yes — mandatory.** Every PYQ-backed type of the unit becomes a template. |
| **Tier 2 — Canonical gap-fill** | A standard type that **belongs to the unit's own scope** (unit reference/syllabus, parameter space) but never appeared in the collected PYQs | **Yes.** The PYQ window is a sample of what was *asked*, not the space of what can be asked. A unit with ~15 PYQ types but 19–20 canonical types gets all 19–20. |
| **Tier 3 — Excluded** | A type drifting into another unit's territory, or one that cannot be parameterised with a SymPy-computed answer (no verifiable `SPEC` path) | **No.** Force-fitting these breaks the verification discipline and adds noise, not depth. |

**Rules for tier 2 (gap-fill):**
- It must be **canonical** — justified by the unit's own reference material and syllabus,
  not invented to hit a count.
- It must be **fully parameterisable** — the answer computable by SymPy and the `SPEC`
  regex-extractable, same as tier 1.
- It must stay **in scope** — if it is really another unit's topic, it is tier 3.

**PYQs are design references, never source text:** the PYQ corpora tell you which types,
parameterisations and difficulty levels examiners use. Stems, options, solutions and
figures are **100% originally authored** (AGENTS §5.2). Never transcribe a PYQ into the
repo; never commit any Drive material.

**Traceability:** tag every new template in `record.md` as `pyq-backed` (with the exam(s)
and year(s) it traces to) or `canonical-fill` (gap type, with its justification).

---

## 2. The anatomy of a template class

Every template is a subclass of `BaseGenerator` (`scripts/generators/base.py`). Minimal
skeleton:

```python
"""<UID> · <Unit Title> — SymPy-verified procedural generators.

<one-paragraph description of what this module's templates cover>.
"""
from __future__ import annotations
import sympy as sp
from ..base import BaseGenerator, SeededRNG, build_options, latex_expr   # + build_options_cat2/tex if needed


class <UID><Name>(BaseGenerator):
    unit_id = "<UID>"; subject_id = "<SUBJ>"; template = "<template_name>"
    difficulty = "easy|medium|hard"; tags = ["tag-1", "tag-2"]

    def make(self, rng: SeededRNG):
        # 1. Draw parameters from the seeded RNG
        x = sp.Integer(rng.choice([...pool...]))
        # 2. Compute the correct answer with SymPy (NEVER hard-code it)
        ans = sp.simplify(<expression in x>)
        # 3. Build distractors that are plausible but provably wrong
        values = [ans, <wrong1>, <wrong2>, <wrong3>]
        if len({sp.simplify(v) for v in values}) < 4:   # distractor collision guard
            values = [ans, ans + 1, ans - 1, ans + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": f"...LaTeX with ${x}$...",
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$...$",
                "steps": [
                    {"stepNumber": 1, "title": "...", "bodyLatex": f"$...={latex_expr(ans)}$"},
                ],
                "verification_note": f"sympy: ... = {ans}.",
            },
        }
```

### 2.1 The class attributes

| Attribute | Rule |
|:---------|:-----|
| `unit_id` | Must equal the unit (e.g. `"C01"`). Drives which bank the questions land in. |
| `subject_id` | Must match `bank_builder.UNITS[<UID>][0]` — `MATH`, `PHYS`, `CHEM`, or `FEEE`. |
| `template` | A **unique, snake_case** name (e.g. `atom_debroglie`). Appears in `sourceRef` and must match the `SPEC` key in `verify_bank.py`. |
| `difficulty` | `"easy"` / `"medium"` / `"hard"`. Affects the calibration report's difficulty distribution. |
| `tags` | List of lowercase topic tags. Used for filtering/tagging. |
| `category` | Defaults to `1` (single-correct, +12/−3). Use `2` for multi-correct (see §7). |

### 2.2 The `make(rng)` contract

`make` returns a dict with **exactly** these keys:

| Key | Type | Rule |
|:----|:-----|:-----|
| `stem` | `str` | LaTeX question text. Must contain the parameters in a form the `SPEC` regex can extract (see §5). |
| `options` | `list` | From `build_options` (Cat-I) or `build_options_cat2` (Cat-II). Never hand-built. |
| `correct_letters` | `list` | From the builder. The letter(s) of the correct option(s). |
| `solution` | `dict` | `{conceptSummary, steps[], verification_note}`. `verification_note` is folded into `solution.verification` by `generate()`. |

`BaseGenerator.generate()` wraps `make()`, sets defaults (`category`, `difficulty`,
`tags`), stamps `out["template"] = self.template`, and appends the `verification` block.
**You do not call `generate()` yourself** — the bank builder does.

---

## 3. The helpers you must use (`scripts/generators/base.py`)

| Helper | Purpose |
|:-------|:--------|
| `SeededRNG(seed)` | `randint(a,b)`, `choice(seq)`, `sample(seq,k)`, `shuffle(seq)`. **All** randomness must flow through this. |
| `build_options(rng, values, correct_indices)` | Cat-I: shuffle `values` (sympy exprs), return `(options, correct_letters)`. Enforces distinct + finite. `correct_indices` are canonical positions in `values`. |
| `build_options_cat2(rng, items)` | Cat-II: `items` = list of `(latex_str, truth_bool)`. Shuffles, returns `(options, correct_letters)`. |
| `latex_expr(e)` | Render a sympy expr to clean LaTeX (`\cdot`, `pmatrix`, etc.). **Always** use this for computed values in stems/solutions. |
| `tex(e)` | Wrap a sympy expr as `$...$`. |
| `assert_distinct(values)` | Raises on duplicate/non-finite. `build_options` calls it for you. |

**Why `latex_expr`, never `str(expr)`:** raw `str()` produces broken LaTeX like
`\cdotx`; `latex_expr` uses the `"dot"` mul-symbol preset so output is valid `\cdot x`.

---

## 3A. LaTeX pitfalls in Python source (found in the M01 correction pass)

Each of these **parses** through KaTeX, so `render_check.mjs` alone does not catch it —
read a rendered sample of every new template.

| Pitfall | Wrong (Python source) | Right | What the student sees if wrong |
|:--------|:----------------------|:------|:-------------------------------|
| Matrix row separator | `"... {a} & {b} \\\\\\\\ {c} & {d} ..."` | `"... {a} & {b} \\\\ {c} & {d} ..."` | An **empty row** between every real row (`\\\\\\\\` in source = LaTeX `\\\\` = two line breaks). `verify_bank.py` now fails any stem/option/solution containing four consecutive backslashes. |
| Braces in an f-string | `f"{d}^{(3-1)^2}"` | `f"{d}^{{(3-1)^2}}"` | `{...}` is evaluated as **Python**: `(3-1)^2` is XOR (`0`), so the exponent prints as `0` (the M01 double-adjugate bug). Likewise `A^{-1}` renders `A^-1`. Every literal LaTeX brace in an f-string must be doubled. |
| Negative factor | `f"{k}^3 \\cdot {det}"` → `4^3 · -2` | wrap negatives: `4^3 · (-2)` (M01 helper `_p`) | `-4^2` reads as −16, not 16. |
| Matrix values via `latex_expr` | `latex_expr(sp.Matrix(...))` | build a `pmatrix` yourself (M01 helper `_pm`) | Doubled brackets `[( ... )]`. |
| Math outside `$...$` | `f"... count is {k}^{{n}} = {ans}."` | `f"... count is ${k}^{{{n}}} = {ans}$."` | Raw `3^{n(n-1)/2}` printed as text. |
| Stated index variables | `"$r=2$, $c_0=1$, the $(r,c_0)$ element"` | `"the $(2,1)$ element"` (SPEC regex reads the pair) | A confusing extra variable that is not part of the maths. |

---

## 4. Distractor design (the heart of a good template)

The correct answer is computed by SymPy. Distractors must be **algebraically plausible but
provably wrong**. Good patterns:

- **Sign/reciprocal errors**: if answer is `Rf/R1`, distractors `-Rf/R1`, `R1/Rf`, `-R1/Rf`.
- **Formula variants**: if answer is `n²·a₀`, distractors `n·a₀`, `n²·a₀/2`, `n²·a₀+1`.
- **Constant slips**: `13.6/n²` → `13.6/n`, `13.6·n²`, `-13.6·n²`.

**The collision guard** (see skeleton): after building `values`, check
`len({sp.simplify(v) for v in values}) < 4`. If two distractors simplify to the same
value, replace them with `ans±1, ans±2` (or a safe fallback). This prevents
`assert_distinct` from raising and the builder from burning all 60 retries.

**Parameter pool richness (why it matters):** the builder retries up to `MAX_RETRIES = 60`
seeds per question and **stops a template early** when it cannot produce a unique stem
(pool exhaustion — the reason E08 is 44, not 50). Under the Phase 20 rule a new template
only needs to yield **4 unique questions**, so even modest pools are sufficient — but
design pools with ≥6–10 varied values and parameters that interact (multi-parameter
formulas give far more distinct stems than single-parameter ones) so the template always
reaches its full 4. A new template that caps out below 4 is a design signal, not a
silent pass — record it and fix the pool before approval.

### 4A. Reject degenerate draws

A draw that makes the question trivial must be rejected (`raise AssertionError(...)`
— the builder retries the next seed) or designed out of the pool:

- **Answer independent of the parameters** — e.g. the `(1,1)` entry of
  `[[1,b],[0,1]]^n` is always `1`; ask the `(1,2)` entry (`nb`) instead.
- **A part that vanishes** — e.g. a symmetric `M` has a zero skew-symmetric part, so
  every entry of `AB` is `0`; require `b ≠ c`.
- **An operation that does nothing** — the diagonal of `A^T` equals the diagonal of
  `A`; ask an off-diagonal entry.
- **An undetermined unknown** — if `k` does not enter the equation (zero coefficient),
  reject the draw.
- **Impossible options** — e.g. rank `4` for a `3×3` matrix. When the answer space is
  tiny (rank `0–3`), use it as the option set.

Also check the distractor list actually produces distinct values: a "sign-error"
variant that always equals `-ans` silently forces the `ans±1` fallback every time.

Lessons from the M01 pre-merge reviews:

- **An operation that does nothing (whole matrix).** A symmetric `A` (or symmetric `AB`)
  makes `A^T = A`, so "forgot to transpose" gives the key. Reject `b = c` /
  `(AB)_{12} = (AB)_{21}`.
- **Duplicate problems that the exact-stem dedup misses.** `bank_builder` removes
  exact-duplicate stems only. Two draws that differ only in an *inactive* number (the
  off-diagonal of a triangular determinant, the off-diagonal of a trace question), or
  that are mirror images (x↔y, transposes, `d₁↔d₃`), are the same problem. Either
  canonicalise the draw (e.g. `x ≤ y`) or return an optional `"dedup_key"` from `make()`
  that holds the active parameters: `bank_builder` then rejects a second draw with the
  same `(template, dedup_key)`. Templates without the field behave exactly as before.
- **No blind `ans±1` fallback.** Build options with
  `[ans] + _distinct_wrong(ans, [slip₁, slip₂, …])` (see `units/M01.py`). It keeps the
  modelled slips in order and fills the gap with near-miss values only when slips
  coincide. Pass `positive=True` when the answer can only be positive (counts, `|α|`,
  powers of `|A|`), so an impossible `0` or a negative value is never offered.

### 4B. Solutions must show the working

Students read the solution to learn the method. Every `steps[].bodyLatex` must show the
working with the drawn numbers (the cofactor expansion, the row·column dot product, the
cofactor sign and minor, the traces …). "Computed by SymPy" is a verification note, not a
solution — it belongs in `verification_note` only.

---

## 5. The SPEC requirement (`scripts/generators/verify_bank.py`) — MANDATORY

`verify_bank.py` does **not** import your generator class. It **independently re-derives**
the answer from the question's `stemLatex` and checks it against `key.correct`. It does
this by looking up the template name (parsed from `key.sourceRef`, which the builder sets
to `Unlimited generator <template> (seed=<seed>)`) in the `SPECS` dict.

**Therefore every new template MUST have a `SPEC` entry**, or `verify_bank.py --all`
fails with `no re-derivation spec for template <name>`.

### 5.1 SPEC structure

```python
SPECS = {
    # ... existing specs ...
    "<template_name>": {
        "params": {"x": r"<regex to extract x from stemLatex>",
                   "y": r"<regex to extract y from stemLatex>"},
        "compute": lambda p: <sympy expression in p["x"], p["y"] that equals the correct answer>,
    },
}
```

- `params`: each entry is `{param_name: regex}`. The regex is `re.search`ed against
  `stemLatex`. The first capture group is the value (parsed as a number; special names
  `a`/`coeff`/`O` treat absence of the group as `1`).
- `compute`: a lambda returning the **expected correct value** (a sympy expression). It is
  `sp.simplify`ed and compared against every option's parsed value; the option(s) that
  simplify-equal it must be exactly `key.correct`.

### 5.2 Matching the stem to the SPEC

The regexes must extract the **same numbers** the generator drew, from the **stem text you
wrote**. This is the single most common source of SPEC failures.

- If the stem says `$n=5$`, the SPEC regex should be `r"n=(\d+)"` (or `r"\$n=(\d+)\$"`).
- Keep stem parameter formatting **predictable and unique** so the regex is unambiguous.
- **Test the SPEC immediately**: after building, run `verify_bank.py --all`; if it reports
  `could not extract parameters` or `no option matches re-derived value`, your regex or
  `compute` is wrong. Fix the stem formatting **and** the regex together.

### 5.3 Cat-II (multi-correct) templates

For `category = 2`, `verify_bank` uses a different path:
- `opamp_facts` has a **special** `_rederive_cat2` handler (statement-based, no SPEC).
- **Generic Cat-II**: provide a `SPEC` whose `compute` returns the expected boolean/value;
  `verify_bank` evaluates **every** option at the stem's parameters and keys all that
  match. See the existing generic Cat-II specs for the pattern.

**Default to Cat-I (`category = 1`)** unless the question is genuinely multi-correct.

---

## 6. Naming & registration rules

### 6.1 Template name

- **snake_case**, unique across the whole registry (not just the unit).
- Descriptive: `atom_debroglie`, `kinematics_final_velocity`, not `q1`, `template_a`.
- Must be a valid Python identifier segment (used as a dict key in `SPECS`).

### 6.2 Class name

- `<UID><DescriptiveName>`, e.g. `C01DeBroglie`, `M01Determinant`.
- Matches the import in `registry.py`.

### 6.3 Registry entry — APPEND AT THE END OF THE UNIT'S BLOCK

In `scripts/generators/registry.py`, each unit has a commented block:

```python
    # C01 · Atomic Structure
    (C01DeBroglie, "atom_debroglie"),
    (C01BohrRadius, "atom_bohr_radius"),
    (C01OrbitalEnergy, "atom_orbital_energy"),
    (C01ShellElectrons, "atom_shell_electrons"),
```

**Append** new entries at the **end** of the unit's block:

```python
    # C01 · Atomic Structure
    (C01DeBroglie, "atom_debroglie"),
    ...
    (C01ShellElectrons, "atom_shell_electrons"),
    (C01NewTemplate, "atom_new_template"),   # <-- NEW, appended last
```

**Why append (not insert):** seed windows are `SEED_BASE + unit_index*1000 +
template_index*1000 + question_index*100`. The `template_index` is the position **within
the unit's block**. Inserting a template in the middle shifts the index of every template
after it → their seed windows change → **all their questions regenerate differently**,
breaking byte-identical reproducibility of the existing bank. Appending keeps every
existing template's index — and therefore every existing question — **byte-identical**.

Also **import** the new class at the top of `registry.py` (the existing import block for
that unit), and add it to the `REGISTRY` list.

**Register the question count:** add the template to the builder's per-template override
in `bank_builder.py` (`PER_TEMPLATE_TPL["<template_name>"] = 4`). Set legacy targets to four
for the processed unit too, preserving retained content and IDs as described above.

---

## 7. Category-II (multi-correct) questions — when and how

`category = 2` questions are multi-correct (+24·c/C, 0 negative). Use them only when the
question genuinely has multiple correct statements (e.g. "which of these are true?").

- Build options with `build_options_cat2(rng, items)` where `items = [(latex_str,
  truth_bool), ...]`.
- `fullTwelfths` becomes 24 (vs 12 for Cat-I); `negativeTwelfths` 0.
- `verify_bank` re-derives via the Cat-II path (SPEC `compute` returns the expected
  value/boolean; every matching option is keyed).
- **Prefer Cat-I** unless multi-correct is essential — it is the simpler, more common
  pattern and the default.

---

## 8. Solution format (required fields)

```python
"solution": {
    "conceptSummary": "$...$",          # the key formula/concept, as LaTeX
    "steps": [
        {"stepNumber": 1, "title": "...", "bodyLatex": "..."},
        {"stepNumber": 2, "title": "...", "bodyLatex": "..."},   # optional
    ],
    "verification_note": "sympy: ... = <ans>.",   # required; folded into verification
}
```

- `conceptSummary` and every `bodyLatex` must parse through KaTeX (`render_check.mjs`).
- Use `latex_expr(...)` for any computed value in `bodyLatex`.
- `verification_note` is a human/sympy note; `generate()` stores it under
  `solution.verification.note` with `method: "sympy"`.

---

## 9. Worked example — adding a PYQ-backed template to C01 (Atomic Structure)

**Goal:** add `atom_rydberg` (Rydberg formula: `1/λ = R(1/n1² − 1/n2²)`) to C01 — a
**Tier 1 (PYQ-backed)** type seen in the JEE Main / WBJEE PYQ corpora for this unit.
The template targets **4 questions** (Phase 20 rule); C01's bank changes 40 → 20
(four existing types normalized plus this new type), then grows by four per added type.

### Step 1 — author the class in `scripts/generators/units/C01.py`

```python
class C01Rydberg(BaseGenerator):
    unit_id = "C01"; subject_id = "CHEM"; template = "atom_rydberg"
    difficulty = "medium"; tags = ["atomic-structure", "rydberg"]

    def make(self, rng: SeededRNG):
        R = sp.Integer(rng.choice([1, 2, 3]))            # scaled Rydberg constant
        n1 = sp.Integer(rng.choice([1, 2, 3]))
        n2 = sp.Integer(rng.choice([2, 3, 4, 5, 6]))
        if n2 <= n1:
            n2 = n1 + 1
        inv_lam = sp.simplify(R * (1 / n1**2 - 1 / n2**2))
        values = [inv_lam, R * (1 / n1**2 + 1 / n2**2), R / n1**2, R / n2**2]
        if len({sp.simplify(v) for v in values}) < 4:
            values = [inv_lam, inv_lam + 1, inv_lam - 1, inv_lam + 2]
        options, correct = build_options(rng, values, [0])
        return {
            "stem": (
                f"The Rydberg formula gives $1/\\lambda = R(1/n_1^2 - 1/n_2^2)$. "
                f"With $R={R}$, $n_1={n1}$ and $n_2={n2}$, the value of $1/\\lambda$ is"
            ),
            "options": options,
            "correct_letters": correct,
            "solution": {
                "conceptSummary": "$\\dfrac{1}{\\lambda}=R\\left(\\dfrac{1}{n_1^2}-\\dfrac{1}{n_2^2}\\right)$.",
                "steps": [
                    {"stepNumber": 1, "title": "Apply the Rydberg formula",
                     "bodyLatex": f"$\\dfrac{{1}}{{\\lambda}} = {R}\\left(\\dfrac{{1}}{{{n1}^2}}-\\dfrac{{1}}{{{n2}^2}}\\right) = {latex_expr(inv_lam)}$."},
                ],
                "verification_note": f"sympy: 1/lambda = R(1/n1^2 - 1/n2^2) = {inv_lam}.",
            },
        }
```

### Step 2 — register (append at end of C01 block in `registry.py`)

Add `C01Rydberg` to the C01 import, then append:
```python
    (C01Rydberg, "atom_rydberg"),
```

### Step 3 — add the SPEC in `verify_bank.py`

```python
    "atom_rydberg": {
        "params": {"R": r"R=(\d+)", "n1": r"n_1=(\d+)", "n2": r"n_2=(\d+)"},
        "compute": lambda p: sp.simplify(
            p["R"] * (1 / p["n1"]**2 - 1 / p["n2"]**2)),
    },
```

> The regexes must match the **exact** stem formatting (`$R=3$`, `$n_1=2$`, `$n_2=5$`).
> If you change the stem wording, update the regexes to match.

### Step 4 — register the per-template count + rebuild + gate (see `unit-workflow.md`)

Register the template's 4 target in the builder's per-template override
(`PER_TEMPLATE_TPL["atom_rydberg"] = 4`, once per template — normalize existing templates in this unit too). Run `bank_builder.py`, then the full gate suite. C01's bank should now be
20 questions, with the new template contributing 4, and `verify_bank.py --all`
re-deriving every `atom_rydberg` question from its stem.

---

## 10. Do's and Don'ts

**DO**
- Compute every correct answer with SymPy; derive distractors from the same expression.
- Use `latex_expr` for all computed LaTeX; use `build_options`/`build_options_cat2`.
- Design rich parameter pools (≥6–10 values, interacting parameters) so the template
  reaches its full **4** questions.
- Source every template from the tier model: PYQ-backed (tier 1) or canonical gap-fill
  (tier 2, justified by the unit's scope); tag it in `record.md`.
- Append new templates at the **end** of the unit's registry block.
- Register each new template's **4** target in the builder's per-template override.
- Add a `SPEC` for every new template **before** running `verify_bank.py`.
- Keep stem parameter formatting predictable so the SPEC regex is unambiguous.
- Run the full gate suite after each unit (see `unit-workflow.md`).

**DON'T**
- Don't hard-code the correct answer or pick it randomly independent of the formula.
- Don't use `str(expr)` for LaTeX (produces broken `\cdotx`); use `latex_expr`.
- Don't insert a template mid-block in `registry.py` (shifts seed windows).
- Don't skip the SPEC (verify_bank will fail with `no re-derivation spec`).
- Don't use a tiny parameter pool (pool exhaustion → template caps out below 4).
- Require **exactly 4 questions per existing or new template** — breadth of types, not depth per type,
  is the Phase 20 goal.
- Don't add a tier-3 type (out of scope / unverifiable) to pad the count.
- Don't transcribe PYQ text into stems, options, solutions, or figures — PYQs are design
  references only (AGENTS §5.2). Never commit Drive material to the repo.
- Don't copy textbook prose, exercises, or figures (AGENTS §5.2 — 100% originally authored).
- Don't change existing template parameters or retained IDs/content. Normalize its
  count to exactly four when processing the unit, as authorized above.
- Don't use absolute paths or raw hex in any generated content (check_tokens gate).
- Don't write a matrix row separator as eight backslashes in source, or leave single
  braces inside an f-string (§3A).
- Don't ship degenerate draws or "computed by SymPy" solution steps (§4A, §4B).
- Don't leave a unit half-done — finish the full workflow (survey → author → register →
  spec → rebuild → gates → evidence → commit) before moving to the next unit.

---

## 11. Quick-reference checklist (per new template)

- [ ] Template sourced and tier-tagged: **tier 1 (PYQ-backed, exam+year noted)** or
  **tier 2 (canonical gap-fill, justified by unit scope)**; not tier 3
- [ ] Class authored in `units/<UID>.py`, subclass of `BaseGenerator`, correct `unit_id`/`subject_id`/`template`/`difficulty`/`tags`
- [ ] `make(rng)` uses only `SeededRNG`; answer computed with SymPy; distractors plausible
- [ ] Collision guard present (`len({...}) < 4` fallback)
- [ ] `latex_expr` used for all computed LaTeX; `build_options`/`build_options_cat2` used
- [ ] Solution has `conceptSummary`, `steps[]`, `verification_note`
- [ ] Template name is unique, snake_case
- [ ] Class imported + registry entry **appended at end** of unit's block
- [ ] Template's **4** target registered in the builder's per-template override
- [ ] `SPEC` added to `verify_bank.py` with regexes matching the stem + correct `compute`
- [ ] `bank_builder.py` rebuild succeeds; unit bank at intended count
- [ ] Per-template yield = 4 (pool exhaustion is a failure)
- [ ] `verify_bank.py --all` passes (new template re-derives)
- [ ] `render_check.mjs` passes
- [ ] Full gate suite green
- [ ] Evidence (inventory + tiers + yield) + commit per `unit-workflow.md`
