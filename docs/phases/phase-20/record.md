# Phase 20 RECORD — Per-Unit Template Expansion (Evidence Log)

> **Companion to:** `plan.md` · `template-authoring-guide.md` · `unit-workflow.md` ·
> `units-tracker.md`.
> **This file is the evidence log.** One section per executed unit, in execution order.
> A unit's section is written at Step 6 of `unit-workflow.md`, before the commit. Do not
> mark a unit DONE in the tracker until its section here is complete and its gates are green.

---

## How to record a unit

For each unit, append a section with:

- **Unit** and **commit** hash.
- **Baseline → new** template count and bank size (script-computed).
- **Option chosen** (A/B/C from `plan.md` §4) and the resulting count.
- **Per-template yield** (from the rebuild) — note any pool exhaustion.
- **Gate results** — one line per gate (pass + key figure).
- **Notes** — any design decisions, SPEC fixes, or caveats.

All figures must be **script-computed**, never hand-typed. Re-running the gates on the
committed tree must reproduce the same numbers.

---

## Units executed

_(No units executed yet. The first unit's evidence goes here, then the next, in order.)_

<!-- Template for one unit's section:

### <UID> — <Unit Title>

- **Commit:** `<hash>`
- **Templates:** <baseline> → <new> (added: <template_names>)
- **Bank:** <baseline> → <new> questions
- **Option:** A/B/C (rationale)
- **Per-template yield:**
  ```
  <template>: <n>
  ...
  ```
- **Gates:**
  - verify_bank: ✅ <n>/<n>, 0 failures
  - render_check: ✅
  - calibration --check: ✅ in sync
  - verify_corpus: ✅
  - verify_solutions_sympy: ✅ 400/400
  - check_tokens_and_links: ✅
  - practice matrix: ✅ 12/12
  - bump_version --check: ✅
  - node tests: ✅ 271/271
- **Notes:** ...
-->
