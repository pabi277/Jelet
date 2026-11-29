# Phase 20 — Unit Workflow (One Unit at a Time, Fully Covered)

> **Companion to:** `plan.md` (strategy) · `template-authoring-guide.md` (how to author a
> template) · `units-tracker.md` (progress).
> **This file is the execution checklist.** It is the procedure you run for **each unit,
> one at a time**, from start to a committed, fully-verified state. Do not skip steps; a
> unit is "fully covered" only when every step passes.

---

## Pre-flight (before touching any code)

1. **Confirm the environment** — sympy is available via the venv:
   ```bash
   export PATH="/tmp/pyq_work/venv/bin:$PATH"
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

## The 8-step per-unit workflow

### Step 1 — Author the new template(s)

Follow `template-authoring-guide.md` §2–§4. For each new template:

- Write the `Generator` subclass in `scripts/generators/units/<UID>.py`.
- Compute the answer with SymPy; derive plausible distractors; add the collision guard.
- Use `latex_expr` for computed LaTeX; `build_options` (Cat-I) or `build_options_cat2`
  (Cat-II).
- Build the full `solution` (`conceptSummary`, `steps[]`, `verification_note`).

### Step 2 — Register (append at end of unit's block)

In `scripts/generators/registry.py`:

- Add the class to the unit's **import** block.
- **Append** the `(Class, template_name)` entry at the **END** of the unit's
  `REGISTRY` block (never insert mid-block — see the seed-stability rule in the guide).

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
- Check the **per-template yield** (did every new template reach `per_tpl`?):
  ```bash
  python - <<'EOF'
  import json
  from collections import Counter
  d = json.load(open("_data/practice-sets/unlimited-<UID>.json"))
  c = Counter(q["key"]["sourceRef"].split("(")[0].replace("Unlimited generator ", "") for q in d["questions"])
  for t, n in c.items(): print(f"  {t}: {n}")
  EOF
  ```
  A template that capped out early is a design signal — note it in the record.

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

- Unit, baseline → new template count, baseline → new bank size.
- Per-template yield (from Step 4).
- The option chosen (A/B/C from `plan.md` §4) and the resulting count.
- Gate results (one line each, or the key pass lines).
- Any pool-exhaustion note.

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
git commit -m "Phase 20 <UID>: add N template(s) (<names>), bank <old>→<new> Qs"
```

- **One unit per commit.** No other units, no unrelated files.
- Allowed paths only (`scripts/generators/`, `_data/practice-sets/`, `_data/solutions/`,
  `_data/manifest.json`, `docs/phases/phase-1[5-9]/*`, `docs/phases/phase-20/*`).
- **No PR/merge to `main`** without owner sign-off (AGENTS §5.5). These commits change
  `_data/` truth data.

### Step 8 — Mark the unit DONE in the tracker

Update `docs/phases/phase-20/units-tracker.md`: status → **DONE**, with the new template
count, new question count, and the commit hash. Then move to the next unit.

---

## "Fully covered" acceptance checklist (per unit)

A unit is **fully covered** only when **every** box is checked:

- [ ] Baseline captured (template count + bank size)
- [ ] New template(s) authored per the authoring guide
- [ ] Registered — appended at end of unit's registry block
- [ ] SPEC(s) added and matching the stems
- [ ] `bank_builder.py` rebuild succeeds; bank at intended count
- [ ] Per-template yield checked (no unexpected pool exhaustion, or documented)
- [ ] `verify_bank.py --all` passes
- [ ] `render_check.mjs` passes
- [ ] `calibration_report.py --check` passes (report in sync)
- [ ] Full gate suite green (corpus, solutions, tokens, matrix, version, node tests)
- [ ] Evidence recorded in `record.md`
- [ ] Committed as a single unit-scoped commit on allowed paths
- [ ] `units-tracker.md` updated → DONE

**Do not start the next unit until this list is complete for the current one.**
