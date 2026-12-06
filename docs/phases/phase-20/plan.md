# Phase 20 PLAN — Per-Unit Template Expansion (One Unit at a Time, Fully Covered)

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


> **Previous:** Phase 19 (Drive publish + gates, `932d3e8`/`65718d1`) · **Status:** planning
> complete — **owner clearance locked** (2026-11-29). No code changes in this commit.
> **Next:** Phase 21 (or continued Phase 20 batches, one unit per commit).
> **Driven by:** the owner's request to add **as many template questions per unit as
> possible**, executed **one unit at a time** so every unit is *fully covered* before
> moving on, with durable documentation because this work is **the future of students**.

---

## 0. Goal in plain words

Phase 15 shipped **4 templates per unit** (10 questions each → 40/unit), with E07/E08 at
5 templates. That gives every unit a verified 40-question bank, but the parameter space of
each unit is larger than 4 templates can express. **Phase 20 deepens every unit, unit by
unit**: for each unit, survey all available **JELET + WBJEE + JEE** PYQ material, author a
template for **every problem type** the unit admits — exam-backed or canonical — register
it, rebuild that unit's bank, verify it, and commit. **One unit is fully covered before
the next starts. No unit is skipped, no type is skipped.**

**Original clearance (2026-11-29; count/freeze policy superseded above):**

1. **As many templates as possible per unit** — every problem type the unit's scope
   admits becomes a template, not just the 4–5 the baseline ships.
2. **Exactly 4 questions per type, existing and new** — superseding the original
   new-only 3–4 clearance under the owner amendment above.
3. **All available PYQs of JELET, WBJEE and JEE feed the design** — the three Drive
   corpora are the design floor, not the ceiling (see §4).
4. **Per-unit, nothing skipped** — all 42 units are processed one at a time, each fully
   verified and committed before the next begins.

**Why one unit at a time:** a single unit change is small, reviewable, independently
verifiable, and independently committable. If a template has a defect, it is isolated to
one unit's commit and one unit's bank — never a multi-unit rollback. "Fully covered" means
a unit is not considered done until **every** step in §3 (survey → authoring →
registration → SPEC → rebuild → gates → evidence → commit) passes for that unit.

**Why separate files:** this phase is a *reusable method*, not a one-off. The plan
(`plan.md`), the authoring reference (`template-authoring-guide.md`), the execution
checklist (`unit-workflow.md`), the live progress tracker (`units-tracker.md`) and the
evidence log (`record.md`) are split so a student can read just the piece they need — the
"how to write a template", the "how to run one unit", or "what's done so far".

---

## 1. Baseline at Phase 20 start (verified, script-computed)

| Metric | Value |
|:-------|:------|
| Units | 42 (`M01–M11`, `P01–P15`, `C01–C08`, `E01–E08`) |
| Templates registered | **170** (40 units × 4 + E07 × 5 + E08 × 5) |
| Questions shipped | **1,684** (41 units × 40 + E08 × 44) |
| Default questions/template (Phase 15) | **10** (`DEFAULT_PER_TEMPLATE`) |
| Per-template override (Phase 15) | **E07 = 8** (`PER_TEMPLATE`), giving 5×8 = 40 |
| Re-derivation specs in `verify_bank.py` | **169** `SPECS` + 1 special Cat-II path (`opamp_facts`) |
| Bank sizes | 40 (41 units), 44 (E08 — 2 templates pool-exhausted) |

**Baseline invariants that Phase 20 must preserve:**
- Every question is a **pure function of its seed** (all randomness via `SeededRNG`).
- Correct answer(s) are **computed by SymPy**, never hard-coded.
- Every emitted question is **independently re-derivable** by `verify_bank.py` from its
  `stemLatex` — which requires a matching `SPEC` (or Cat-II path) for the new template.
- Banks are **deterministic**: re-running `bank_builder.py` reproduces byte-identical files.
- **Zero copied textbook content** (AGENTS §5.2): all stems, options, solutions, figures are
  originally authored. PYQ papers/keys are **design references only** — they inform template
  design (types, parameterisation, difficulty) and are never transcribed into the repo.

---

## 2. Architecture (locked — Phase 20 builds on it, does not change it)

Phase 20 adds **new `Generator` classes** and **new `SPECS` entries**. It does **not**
change the app, the client, `sw.js`, the practice-run UI, or the data schema. A new
template flows through automatically as soon as it is registered and the bank is rebuilt,
because the client samples the *bank*, never the template.

### 2.1 The one tooling update: per-template `per_tpl` override

The Phase 15 builder applies a **unit-level** `per_tpl` (`PER_TEMPLATE.get(unit_id,
DEFAULT_PER_TEMPLATE)`). Changing the global default to 4 would shrink *every* existing
template of *every* unit and regenerate all 42 banks — destroying the byte-identical
baseline and breaking the one-unit-per-commit discipline. **Phase 20 therefore makes one
builder change (a build-script tooling update, not a data-schema change):**

- `bank_builder.py` gains a **template-keyed** override, e.g.
  `PER_TEMPLATE_TPL = {"matrix_word_problem": 4, ...}` (exact key TBD in the first unit's
  commit), consulted **after** the unit-level value.
- **Existing templates in the processed unit use `per_tpl = 4`** — retain their
  first four seeded draws and IDs; unrelated units keep their current outputs.
- **Every new Phase 20 template is registered with `per_tpl = 4`** via the override.

This is the only scripts/generators change beyond adding classes + SPECs. It is
documented here and in `unit-workflow.md` (Step 0) and is flagged for owner sign-off
alongside the `_data/` changes, since it affects all unit builds.

### 2.2 The touchpoints for a single-unit template addition

(Detailed in `template-authoring-guide.md` and `unit-workflow.md`.)

| # | File | What changes |
|:-:|:-----|:-------------|
| 0 | `scripts/generators/bank_builder.py` | (once, first unit) per-template `per_tpl` override — new templates at 4, normalize existing templates in the processed unit too |
| 1 | `scripts/generators/units/<UID>.py` | New `Generator` class(es) — the template logic |
| 2 | `scripts/generators/registry.py` | One `(Class, template_name)` entry per new template, **appended at the END of the unit's block** |
| 3 | `scripts/generators/verify_bank.py` | One `SPEC` entry (`params` regexes + `compute` lambda) per new template, so the answer is independently re-derived |
| 4 | `_data/practice-sets/unlimited-<UID>.json` | **Regenerated** by `bank_builder.py` (only this unit's content changes) |
| 5 | `_data/solutions/practice-unlimited-<UID>.solutions.json` | **Regenerated** companion solutions |
| 6 | `_data/manifest.json` | **Regenerated** entry (`questionCount`, `maxTwelfths`) for this unit |
| 7 | `docs/phases/phase-18/CALIBRATION_REPORT.md` | **Regenerated** (per-unit table + capacity sample reflect the new templates) |
| 8 | `docs/phases/phase-20/record.md` | Evidence for this unit's commit (type inventory + tier breakdown + gate output) |
| 9 | `docs/phases/phase-20/units-tracker.md` | Unit marked DONE with new counts |

> **Seed-stability rule (critical):** the seed window of each template is
> `SEED_BASE + unit_index*1000 + template_index*1000 + question_index*100`.
> **New templates MUST be appended at the END of the unit's registry block.**
> Inserting a template in the middle shifts the `template_index` of every template after
> it, changing their seed windows and silently regenerating all their questions.
> Appending keeps every existing template's seeds — and therefore every existing question —
> **byte-identical**.

---

## 3. The one-unit-at-a-time strategy

Phase 20 is executed as a **sequence of single-unit commits**. Each unit is a complete,
self-contained work item:

```
For each unit (in UNITS_ORDER or any chosen order):
   0. Survey        — inventory the unit's problem types from JELET + WBJEE + JEE PYQs
                      plus the unit's canonical scope (see §4); record the target
   1. Pre-flight    — confirm the unit's current template count + bank size
   2. Author        — write the new template classes in units/<UID>.py (tier-tagged)
   3. Register      — append (Class, template) to registry.py (END of unit block)
   4. Spec          — add SPEC to verify_bank.py for each new template
   5. Rebuild       — run bank_builder.py (regenerates this unit's bank + manifest)
   6. Gates         — verify_bank --all, render_check, calibration --check,
                      verify_corpus, verify_solutions_sympy, check_tokens_and_links,
                      bump_version --check, check_practice_matrix, node tests
   7. Evidence      — record type inventory + tier breakdown + per-template yield +
                      gate output in phase-20/record.md
   8. Commit        — ONE commit, ONLY this unit's allowed paths
   9. Reviewer gate — hand reviewer-prompt.md to an independent reviewer; record the
                      verdict in record.md; fix + re-review until APPROVE
  10. Next unit     — only after this unit is green, committed, and APPROVED
```

**Definition of "fully covered" for a unit (acceptance):**
- ✅ Type inventory built and documented (PYQ-backed + canonical gap types).
- ✅ All new template classes authored, registered (appended), and specced.
- ✅ `bank_builder.py` rebuild succeeds; the unit's bank has the intended question count.
- ✅ `verify_bank.py --all` passes (every new question re-derives correctly).
- ✅ `render_check.mjs` passes (every new stem/option/solution LaTeX parses).
- ✅ `calibration_report.py --check` passes (report regenerated and in sync).
- ✅ Full gate suite green (see §5).
- ✅ Evidence recorded in `docs/phases/phase-20/record.md` (inventory + tiers + yield).
- ✅ Committed as a single unit-scoped commit on allowed paths only.
- ✅ Reviewer gate (`reviewer-prompt.md`) verdict `APPROVE` recorded in `record.md`.
- ✅ `units-tracker.md` updated: this unit marked DONE with its new counts (only after
  `APPROVE`; before that the row reads `GATES GREEN — Step 8 re-review pending`).

Only then does the phase move to the next unit. **A unit is never left half-done.**

---

## 4. Per-unit decision: which types, how many templates, how many questions each

### 4.1 The 4 per-template rule (locked)

**Every template contributes exactly 4 questions**, including legacy types when
their unit is processed. The Phase 15 defaults remain only for units awaiting
normalization (§2.1); do not change their banks as a side effect.

The 4 cap is deliberate:
- **Depth over volume per type** — breadth of *types* is what "as many as possible"
  means; stuffing one type with 10 near-identical draws does not.
- **Pool-exhaustion becomes cheap** — a canonical type only needs 4 unique
  SymPy-verified draws, so modest parameter pools no longer risk silently capping out.
- **The bank still grows** — breadth of types, not depth per type, drives the count:
  a unit with 19–20 types at 4 each yields **76–80 questions**, far above the
  Phase 15 baseline of 40.

### 4.2 The type inventory: PYQs as floor, canonical types as ceiling fill (locked)

For each unit, the template set is built from a **type inventory** — the unit's full
problem-type space, reconstructed in two tiers:

| Tier | Definition | Action |
|:-----|:-----------|:-------|
| **Tier 1 — PYQ-backed** | Problem types **actually asked** across the combined JELET + WBJEE + JEE PYQ corpora (Drive) for this unit | **Mandatory.** Every PYQ-backed type becomes a template. These are the exam-facing core. |
| **Tier 2 — Canonical gap-fill** | Problem types that **belong to the unit's own scope** (per the unit reference/syllabus and its parameter space) but never appeared in the collected PYQs | **Include.** The PYQ window is a sample of what was *asked*, not the space of what can be asked; gap-fill is insurance against new variants. |
| **Tier 3 — Excluded** | Types drifting into another unit's territory, or types that cannot be parameterised with a SymPy-computed answer | **Exclude.** Force-fitting breaks the verification discipline and adds noise, not depth. |

**Decision rule (the "15 vs 19–20" question, answered):** if a unit shows ~15 types in
the combined PYQs but its scope admits 19–20, **author all 19–20** — the ~15 PYQ-backed
types are tier 1 (non-negotiable), the remaining ~4–5 canonical types are tier 2 (fill
the gap). PYQs define what examiners *have asked*; tier 2 is insurance against what they
*can* ask. Both tiers pass the same gates, so both belong in the bank.

**100% coverage rule (owner amendment 2026-12-06 — MUST, AGENTS §5.7):** there is **no
template count cap**. The unit is DONE only when **every tier-1 family and every
tier-2 canonical gap in the enumerated inventory is authored** — 100% coverage of the
in-scope type space. A type stays out only with a recorded, valid reason in
`record.md` (verification grammar such as interval/multi-correct answers that cannot be
independently re-derived, unverifiable source integrity such as damaged OCR, or
genuinely out of scope); if such a constraint is later lifted (e.g. Cat-II
re-derivation support), the excluded families are rescued in a follow-up wave.
Coverage is completeness of the inventory, not a number: no skipping families, no
redundant duplicates of an already-covered family, no padding to hit a count. The
reviewer verifies this list.

**Worked scale example (M01 · Matrices):** 15 PYQ-backed types + 4–5 canonical types =
19–20 total templates × 4 questions = **76–80 questions**, including normalized
legacy templates (not an extra baseline of 40).

### 4.3 How the inventory is built (per unit, in the survey step)

1. **Mine the three PYQ corpora** (Drive): JEE Main 2019–2026 (mapped to the 42 units),
   WBJEE 2015–2026 (topicwise + official papers), JELET legacy 2017–2021 + 2022–2026
   (official papers + answer keys). Group every question seen for the unit by
   *problem type* (the structural pattern, not the numbers).
2. **Expand from the unit's canonical scope** — the unit's reference material and
   parameter space (see `docs/references/`). List the standard types the unit admits
   that the PYQs missed.
3. **De-duplicate and classify** each type as Tier 1 / Tier 2 / Tier 3.
4. **Target** = all Tier 1 + Tier 2 types, minus any already registered. Record the
   inventory and target in `record.md` before authoring.

**Pool-exhaustion reality:** a template still contributes its full 4 only if its
parameter pool is rich enough. The builder retries 60 seeds per question and **stops a
template early** when it cannot produce a unique stem (this is why E08 is 44, not 50).
Design each new template with a **large, varied parameter pool** (see the authoring
guide). Measure the actual per-template yield in the gate output and record it — a
template that caps out below 4 is a failure: fix its parameter pool before approval.

---

## 5. Gates (AGENTS §5.4 — all must pass before a unit is "done")

Run the **full** suite after each unit (not a subset):

| Gate | Command (sympy venv) | What it proves |
|:-----|:---------------------|:---------------|
| verify_bank | `python scripts/generators/verify_bank.py --all` | Every new question's answer re-derives from its stem via the new SPEC; schema, de-dupe, variety, figures |
| render_check | `node scripts/generators/render_check.mjs` | Every new stem/option/solution LaTeX parses through KaTeX |
| calibration | `python scripts/generators/calibration_report.py --check` | Regenerated report matches the new banks (in sync) |
| verify_corpus | `python scripts/verify_corpus.py` | 400-question corpus integrity unchanged |
| verify_solutions_sympy | `python scripts/verify_solutions_sympy.py` | 400/400 SymPy-verified |
| check_tokens_and_links | `node scripts/check_tokens_and_links.mjs` | Zero raw hex, zero absolute paths, zero broken links, zero copyrighted files |
| practice matrix | `node scripts/generators/check_practice_matrix.mjs` | 15/15 checks: 12 mode×condition flows (360×800, 1440×900, 200% zoom, offline × 3 modes) + 3 launcher-bounds checks |
| bump_version | `node scripts/bump_version.mjs --check` | Build stamp + SW version in sync |
| node tests | `node --test tests/*.test.mjs` | 271/271 |

> SymPy is provided via a venv (e.g. `/tmp/pyq_work/venv` — any venv with `sympy` works);
> system `python3` may have no sympy. The practice-matrix gate needs `puppeteer-core` +
> `@sparticuz/chromium` (installed outside the repo, e.g. `JELET_PW_ROOT=/tmp/pptr`).
> The freshness gate (`calibration_report.py --check`) **must not silently pass** when
> sympy is missing — it fails loudly, which is correct.

---

## 6. Commit discipline (AGENTS §5.5)

- **One unit per commit.** Each commit contains **only** that unit's changes.
- **Allowed paths only:** `scripts/generators/` (the new template + registry + SPEC + the
  one-time builder override), `_data/practice-sets/`, `_data/solutions/`,
  `_data/manifest.json`, and `docs/phases/phase-20/*` (plus the regenerated
  `docs/phases/phase-18/CALIBRATION_REPORT.md`). `tests/phase17-qa-harness.test.mjs` may
  change **only** for count/total and mutation assertions that the rebuild invalidates.
- **No PR/merge to `main` without owner sign-off** (AGENTS §5.5). Phase 20 changes
  `_data/practice-sets/`, `_data/solutions/`, and `_data/manifest.json` — `_data/` truth
  data — so every unit commit (or a batch) requires documented evidence in
  `docs/phases/phase-20/` **and** owner sign-off before any merge to `main`.
- **Path note:** the Phase 19 allowed-path glob was `docs/phases/phase-1[5-9]/*`. Phase 20
  docs live in `docs/phases/phase-20/`, which that glob does **not** cover. Phase 20
  therefore **adds `docs/phases/phase-20/*` to the allowed-path set** — this is a
  documentation-path expansion (not a `_data/` schema change) and is flagged for owner
  sign-off alongside the data changes.

---

## 7. Files created by this plan (the "future of students" documentation)

| File | Purpose |
|:-----|:--------|
| `docs/phases/phase-20/plan.md` | This master plan: goal, state, architecture, strategy, gates, discipline |
| `docs/phases/phase-20/template-authoring-guide.md` | **The deep reference** — exactly how to author a new template class, its contract, sympy/distractor/solution rules, the SPEC requirement, seed windows, naming, do's & don'ts, worked example, **and the tier model (PYQ-backed vs canonical gap-fill)** |
| `docs/phases/phase-20/unit-workflow.md` | **The execution checklist** — the step-by-step per-unit procedure (survey → author → register → spec → rebuild → gates → evidence → commit → **reviewer gate** → DONE), commands, and the "fully covered" acceptance checklist |
| `docs/phases/phase-20/reviewer-prompt.md` | **The reviewer prompt** — handed verbatim to a reviewer after **every** unit finishes; the reviewer reads/judges only and returns an `APPROVE` / `CHANGES REQUIRED` / `NEEDS DISCUSSION` verdict (a unit is not DONE until approved) |
| `docs/phases/phase-20/pre-merge-reviewer-prompt.md` | **The pre-merge reviewer prompt** — handed verbatim to a reviewer before any Phase 20 branch is merged to `main`; reviews the whole branch (scope, frozen baseline, determinism, full gates, maths, near-duplicates, LaTeX, originality vs PYQ corpora, mergeability) and returns `APPROVE FOR OWNER SIGN-OFF` / `CHANGES REQUIRED` / `NEEDS OWNER DECISION`. Owner sign-off is still required to merge |
| `docs/phases/phase-20/units-tracker.md` | **Live progress** — one row per unit: inventory, tiers, templates, questions, commit |
| `docs/phases/phase-20/record.md` | **Evidence log** — per-unit type inventory, tier breakdown, yield and gate output |

These are intentionally separate so a student can jump to exactly the file they need.

---

## 8. Acceptance (phase-level)

- ✅ Plan + authoring guide + unit workflow + tracker are in place and accurate.
- ✅ The one-time builder override (§2.1) is implemented and documented.
- ✅ At least one unit is executed end-to-end (survey → author → register → spec →
  rebuild → gates → evidence → commit) and marked DONE in the tracker, proving the
  method works.
- ✅ Every executed unit: full gate suite green, evidence in `record.md`, single
  unit-scoped commit on allowed paths.
- ✅ **100% coverage per executed unit** (AGENTS §5.7): the unit's type inventory fully
  covered — every tier-1/tier-2 family authored or excluded with a recorded valid
  reason verified by review.
- ✅ Every executed unit's review prompt written in the chat with the working branch
  (AGENTS §5.8) and the reviewer verdict recorded.
- ✅ `units-tracker.md` reflects real progress (no unit marked DONE without a green commit).
- ✅ **No unit is skipped** — every unit in `UNITS_ORDER` reaches DONE before the phase
  is complete.
- ✅ No merge to `main` without owner sign-off (AGENTS §5.5); all `_data/` changes gated.
