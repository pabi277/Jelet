# Phase 20 — Unit Workflow (One Unit at a Time, Fully Covered)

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


> **Companion to:** `plan.md` (strategy) · `template-authoring-guide.md` (how to author a
> template) · `units-tracker.md` (progress).
> **This file is the execution checklist.** It is the procedure you run for **each unit,
> one at a time**, from start to a committed, fully-verified state. Do not skip steps; a
> unit is "fully covered" only when every step passes.
>
> **Phase 20 locked rule:** every template, existing and new, contributes **exactly 4 questions**
> (via the builder's unit/per-template overrides). Templates are sourced from the **tier model** — tier 1 PYQ-backed
> (mandatory), tier 2 canonical gap-fill (include), tier 3 excluded (see `plan.md` §4.2
> and the authoring guide §1A). **No unit is skipped.**

---

## Pre-flight (before touching any code)

1. **Confirm the environment** — sympy is available via the venv:
   ```bash
   export PATH="/tmp/pyq_work/venv/bin:$PATH"            # or any venv with sympy installed
   python -c "import sympy; print(sympy.__version__)"   # must print a version, not an error
   ```
   If sympy is missing, the freshness gate (`calibration_report.py --check`) will **fail
   loudly** — install it before proceeding. Never let a gate silently pass without its
   dependency.

2. **Pick the next unit** from `units-tracker.md` (any not-yet-DONE unit). Record which
   unit you are starting.

3. **Capture the unit's baseline** (script-computed, for the record):
   ```bash
   python - <<'EOF'
   import sys; sys.path.insert(0, "scripts")
   from generators.registry import REGISTRY
   from collections import Counter
   uid = "<UID>"
   tpls = [t for (c, t) in REGISTRY if c.unit_id == uid]
   print(f"{uid}: {len(tpls)} templates -> {tpls}")
   import json
   d = json.load(open(f"_data/practice-sets/unlimited-{uid}.json"))
   print(f"  bank: {len(d['questions'])} questions")
   EOF
   ```
   Record the baseline template count and bank size.

---

## The per-unit workflow (survey + 9 steps)

### Step 0 — Survey the unit's type inventory (do this FIRST)

Before writing any code, reconstruct the unit's **full problem-type space** and turn it
into a typed target list (`plan.md` §4.2–4.3):

1. **Mine the three PYQ corpora** (Drive) for this unit — JEE Main 2019–2026 (mapped to
   the 42 units), WBJEE 2015–2026, JELET legacy 2017–2021 + 2022–2026. Group every question
   seen by **problem type** (structural pattern, not numbers).
2. **Expand from the unit's canonical scope** — the unit reference/syllabus and its
   parameter space (`docs/references/`): list the standard types the PYQs missed.
3. **Classify every type**: tier 1 (PYQ-backed) · tier 2 (canonical gap-fill) ·
   tier 3 (excluded: out of scope, or not SymPy-verifiable).
4. **Compute the target**: all tier 1 + tier 2 types, minus those already registered.
   Typical scale: ~15 PYQ types + ~4–5 canonical types ≈ **19–20 templates** per unit.
5. **Record the inventory** in `record.md` before authoring: tier counts, the target
   template list, and the expected bank size at 4 per template (e.g. 19–20 × 4 =
   76–80 questions).

If the survey yields **zero** new types for a unit (every canonical type is already
registered), record that fact explicitly — that unit's phase-20 work is a no-op, and it
is still marked DONE so it is never re-worked.

### Step 1 — Author the new template(s)

Follow `template-authoring-guide.md` §2–§4 and the tier model (§1A). For each new
template, from the Step 0 target list:

- Write the `Generator` subclass in `scripts/generators/units/<UID>.py`.
- Compute the answer with SymPy; derive plausible distractors; add the collision guard.
- Use `latex_expr` for computed LaTeX; `build_options` (Cat-I) or `build_options_cat2`
  (Cat-II).
- Build the full `solution` (`conceptSummary`, `steps[]`, `verification_note`) — the steps
  must show the actual working with the drawn numbers, never just "computed by SymPy".
- Check the LaTeX pitfalls in the authoring guide §3A (row separators, f-string braces,
  negative factors) and reject degenerate draws (§4A).
- **Keep the target at 4 questions** — design the parameter pool to reach it
  (≥6–10 varied values, interacting parameters). Never design for more.
- **Note the tier** of each template (tier 1 PYQ-backed with exam/year trace, or tier 2
  canonical gap-fill with scope justification) for the evidence log.

### Step 2 — Register (append at end of unit's block) + set the 4 count

In `scripts/generators/registry.py`:

- Add the class to the unit's **import** block.
- **Append** the `(Class, template_name)` entry at the **END** of the unit's
  `REGISTRY` block (never insert mid-block — see the seed-stability rule in the guide).

In `scripts/generators/bank_builder.py`, register each new template's **4** target in
the per-template override (`PER_TEMPLATE_TPL["<template_name>"] = 4`). Also normalize legacy
templates to four using the owner amendment above; unrelated units stay byte-identical.

### Step 3 — Add the SPEC(s)

In `scripts/generators/verify_bank.py`, add one `SPEC` per new template in the `SPECS`
dict:

- `params`: regexes that extract the drawn parameters from the **stem text you wrote**.
- `compute`: a lambda returning the expected correct value (SymPy expression).

> For Cat-II templates, follow the Cat-II path (special `_rederive_cat2` for
> `opamp_facts`; generic Cat-II via SPEC). Prefer Cat-I unless multi-correct is essential.

### Step 4 — Rebuild the bank

```bash
export PATH="/tmp/pyq_work/venv/bin:$PATH"
python scripts/generators/bank_builder.py
```

- Regenerates **all** 42 banks + solutions + manifest deterministically.
- **Only the changed unit's bank content differs**; every other unit is byte-identical
  (deterministic), so `git diff` shows only this unit's files.
- Confirm the target count:
  ```bash
  python -c "import json; d=json.load(open('_data/practice-sets/unlimited-<UID>.json')); \
  print(len(d['questions']), 'questions')"
  ```
- Check the **per-template yield** — every existing and new template must reach exactly four:
  ```bash
  python - <<'EOF'
  import json
  from collections import Counter
  d = json.load(open("_data/practice-sets/unlimited-<UID>.json"))
  c = Counter(q["key"]["sourceRef"].split("(")[0].replace("Unlimited generator ", "") for q in d["questions"])
  for t, n in c.items(): print(f"  {t}: {n}")
  EOF
  ```
  A new template that capped out **below 4** is a design signal — fix the parameter pool
  (record any shortfall, but fix it before approval; no exception below four).

### Step 5 — Run the full gate suite

```bash
export PATH="/tmp/pyq_work/venv/bin:$PATH"
echo "=== verify_bank ===";     python scripts/generators/verify_bank.py --all 2>&1 | tail -1
echo "=== render_check ===";    node scripts/generators/render_check.mjs 2>&1 | tail -1
echo "=== calibration ===";     python scripts/generators/calibration_report.py --check 2>&1 | tail -1
echo "=== verify_corpus ===";   python scripts/verify_corpus.py 2>&1 | tail -1
echo "=== verify_solutions ===";python scripts/verify_solutions_sympy.py 2>&1 | tail -1
echo "=== tokens_links ===";    node scripts/check_tokens_and_links.mjs 2>&1 | tail -1
echo "=== bump_version ===";    node scripts/bump_version.mjs --check 2>&1 | tail -1
echo "=== practice matrix ==="; node scripts/generators/check_practice_matrix.mjs 2>&1 | tail -1
echo "=== node tests ===";      node --test tests/*.test.mjs 2>&1 | tail -4
```

**All must pass.** If `verify_bank` fails on the new template, the cause is almost always
a SPEC mismatch (regex doesn't match the stem, or `compute` doesn't equal the answer) —
fix the stem formatting and the SPEC together, rebuild, re-run.

### Step 6 — Record evidence

Append to `docs/phases/phase-20/record.md`:

- **Type inventory** (from Step 0): tier 1 / tier 2 / tier 3 counts, and the target
  template list (tier-tagged).
- Unit, baseline → new template count, baseline → new bank size.
- **Per-template yield** (from Step 4), with tier tags per template; any pool-exhaustion
  note.
- **The 4 rule**: confirm every existing/new template yields exactly 4 questions.
- Gate results (one line each, or the key pass lines).
- Any design decisions, SPEC fixes, or caveats.

### Step 7 — Commit (one unit, allowed paths only)

```bash
git add scripts/generators/units/<UID>.py \
        scripts/generators/registry.py \
        scripts/generators/verify_bank.py \
        _data/practice-sets/unlimited-<UID>.json \
        _data/solutions/practice-unlimited-<UID>.solutions.json \
        _data/manifest.json \
        docs/phases/phase-18/CALIBRATION_REPORT.md \
        docs/phases/phase-20/record.md \
        docs/phases/phase-20/units-tracker.md
# only if the rebuild changed asserted counts/totals (count + mutation assertions only):
git add tests/phase17-qa-harness.test.mjs
git commit -m "Phase 20 <UID>: add N template(s) (<names>), bank <old>→<new> Qs"
```

- **One unit per commit.** No other units, no unrelated files.
- Allowed paths only (`scripts/generators/`, `_data/practice-sets/`, `_data/solutions/`,
  `_data/manifest.json`, `docs/phases/phase-1[5-9]/*`, `docs/phases/phase-20/*`), plus
  `tests/phase17-qa-harness.test.mjs` for count/total and mutation assertions only.
- **No PR/merge to `main`** without owner sign-off (AGENTS §5.5). These commits change
  `_data/` truth data.

### Step 8 — Reviewer gate (mandatory, after every unit)

**A unit is not "finished" until a reviewer has checked it.** Write the reviewer prompt
at `docs/phases/phase-20/reviewer-prompt.md` out **in full in the chat** (AGENTS §5.8),
scoped to this unit's committed diff, **stating the working branch name** (e.g.
`arena/<id>-jelet`), the base commit, the review range and the expected end state, so
the owner can paste it verbatim into a fresh independent reviewer session. The
reviewer reads and judges only — they do not edit files.

1. **Run the reviewer** on the committed tree for this unit (after Step 7's commit).
   The prompt lists the artifacts to review and the 10 criteria (math correctness, the
   4 rule, tier fidelity, seed-stability, schema, originality, SPEC correctness,
   LaTeX, gates green, commit discipline).
2. **Record the verdict** in `docs/phases/phase-20/record.md` (one line: the reviewer's
   `APPROVE` / `CHANGES REQUIRED` / `NEEDS DISCUSSION` verdict + the commit hash it
   reviewed).
3. **If `CHANGES REQUIRED`:** fix the reported blockers/majors, re-run the affected
   gates, **re-commit** (amend or a follow-up commit on the same unit), then re-run the
   reviewer. The unit is DONE only when the reviewer returns `APPROVE` (or a resolved
   `NEEDS DISCUSSION`).
4. **If `APPROVE`:** proceed to Step 9.

Do **not** mark the unit DONE in the tracker (Step 9) until the reviewer has approved.
This gate runs for **every** unit — including no-op units (the reviewer confirms the
survey correctly found zero new types).

### Step 9 — Mark the unit DONE in the tracker

Update `docs/phases/phase-20/units-tracker.md`: status → **DONE**, with the new template
count, new question count, and the commit hash (and note the reviewer verdict). Then move
to the next unit.

---

## "Fully covered" acceptance checklist (per unit)

A unit is **fully covered** only when **every** box is checked:

- [ ] **Type inventory built** (Step 0): PYQ-backed + canonical gap types classified and
  recorded, target template list produced
- [ ] **100% coverage confirmed** (AGENTS §5.7): every tier-1 and tier-2 family in the
  inventory is authored, or carries a recorded valid exclusion reason in `record.md`
  — no skipped families, no count cap, no redundant duplicates
- [ ] Baseline captured (template count + bank size)
- [ ] New template(s) authored per the authoring guide — each at a **4** target,
  tier-tagged
- [ ] Registered — appended at end of unit's registry block; 4 targets set in the
  builder override
- [ ] SPEC(s) added and matching the stems
- [ ] `bank_builder.py` rebuild succeeds; bank at intended count; retained IDs/content/solutions
  unchanged except display `qNumber`; only authorized surplus legacy draws removed
- [ ] Per-template yield checked — every existing/new template at 4 (no shortfall allowed)
- [ ] `verify_bank.py --all` passes
- [ ] `render_check.mjs` passes
- [ ] `calibration_report.py --check` passes (report in sync)
- [ ] Full gate suite green (corpus, solutions, tokens, matrix, version, node tests)
- [ ] Evidence recorded in `record.md` (inventory + tier breakdown + yield)
- [ ] Committed as a single unit-scoped commit on allowed paths
- [ ] **Reviewer gate passed** — the review prompt written out **in the chat with the
      working branch name** (AGENTS §5.8; `reviewer-prompt.md` as the base text);
      reviewer verdict (`APPROVE` or resolved `NEEDS DISCUSSION`) recorded in
      `record.md`; any `CHANGES REQUIRED` fixed and re-committed before DONE
- [ ] `units-tracker.md` updated → DONE (with reviewer verdict noted)

> **Before merging the branch to `main`:** after the last unit on the branch is DONE, hand
> `pre-merge-reviewer-prompt.md` to a reviewer for the whole branch, record its verdict in
> `record.md`, then ask the owner for sign-off (AGENTS §5.5). Never merge on an
> `APPROVE` alone.

**Do not start the next unit until this list is complete for the current one. No unit is
skipped — if the survey shows zero new types, that fact is recorded and the unit is still
marked DONE.**
