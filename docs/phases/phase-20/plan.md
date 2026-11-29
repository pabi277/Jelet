# Phase 20 PLAN — Per-Unit Template Expansion (One Unit at a Time, Fully Covered)

> **Previous:** Phase 19 (Drive publish + gates, `932d3e8`/`65718d1`) · **Status:** planning
> only — no code changes in this commit.
> **Next:** Phase 21 (or continued Phase 20 batches, one unit per commit).
> **Driven by:** the owner's request to add **more template questions per unit**, executed
> **one unit at a time** so every unit is *fully covered* before moving on, with durable
> documentation because this work is **the future of students**.

---

## 0. Goal in plain words

Phase 15 shipped **4 templates per unit** (10 questions each → 40/unit), with E07/E08 at
5 templates. That gives every unit a verified 40-question bank, but the parameter space of
each unit is larger than 4 templates can express. **Phase 20 adds new template questions,
unit by unit**: for each unit, author additional `Generator` templates, register them,
rebuild that unit's bank, verify it, and commit — **fully covering one unit before starting
the next**. Each unit ends the phase with a deeper, still-100%-SymPy-verified practice bank,
and the process is documented so students (and future contributors) can extend any unit
themselves.

**Why one unit at a time:** a single unit change is small, reviewable, independently
verifiable, and independently committable. If a template has a defect, it is isolated to
one unit's commit and one unit's bank — never a multi-unit rollback. "Fully covered" means
a unit is not considered done until **every** step in §4 (authoring → registration →
SPEC → rebuild → gates → evidence → commit) passes for that unit.

**Why separate files:** this phase is a *reusable method*, not a one-off. The plan
(`plan.md`), the authoring reference (`template-authoring-guide.md`), the execution
checklist (`unit-workflow.md`), and the live progress tracker (`units-tracker.md`) are
split so a student can read just the piece they need — the "how to write a template", the
"how to run one unit", or "what's done so far".

---

## 1. Current state (verified, script-computed)

| Metric | Value |
|:-------|:------|
| Units | 42 (`M01–M11`, `P01–P15`, `C01–C08`, `E01–E08`) |
| Templates registered | **170** (40 units × 4 + E07 × 5 + E08 × 5) |
| Questions shipped | **1,684** (41 units × 40 + E08 × 44) |
| Default questions/template | **10** (`DEFAULT_PER_TEMPLATE`) |
| Per-template override | **E07 = 8** (`PER_TEMPLATE`), giving 5×8 = 40 |
| Re-derivation specs in `verify_bank.py` | **169** `SPECS` + 1 special Cat-II path (`opamp_facts`) |
| Bank sizes | 40 (41 units), 44 (E08 — 2 templates pool-exhausted) |

**Baseline invariants that Phase 20 must preserve:**
- Every question is a **pure function of its seed** (all randomness via `SeededRNG`).
- Correct answer(s) are **computed by SymPy**, never hard-coded.
- Every emitted question is **independently re-derivable** by `verify_bank.py` from its
  `stemLatex` — which requires a matching `SPEC` (or Cat-II path) for the new template.
- Banks are **deterministic**: re-running `bank_builder.py` reproduces byte-identical files.
- **Zero copied textbook content** (AGENTS §5.2): all stems, options, solutions, figures are
  originally authored.

---

## 2. Architecture (locked — Phase 20 builds on it, does not change it)

Phase 20 adds **new `Generator` classes** and **new `SPECS` entries**. It does **not**
change the app, the client, `sw.js`, the practice-run UI, or the data schema. A new
template flows through automatically as soon as it is registered and the bank is rebuilt,
because the client samples the *bank*, never the template.

The five touchpoints for a single-unit template addition (detailed in
`template-authoring-guide.md` and `unit-workflow.md`):

| # | File | What changes |
|:-:|:-----|:-------------|
| 1 | `scripts/generators/units/<UID>.py` | New `Generator` class(es) — the template logic |
| 2 | `scripts/generators/registry.py` | One `(Class, template_name)` entry per new template, **appended at the END of the unit's block** |
| 3 | `scripts/generators/verify_bank.py` | One `SPEC` entry (`params` regexes + `compute` lambda) per new template, so the answer is independently re-derived |
| 4 | `_data/practice-sets/unlimited-<UID>.json` | **Regenerated** by `bank_builder.py` (only this unit's content changes) |
| 5 | `_data/solutions/practice-unlimited-<UID>.solutions.json` | **Regenerated** companion solutions |
| 6 | `_data/manifest.json` | **Regenerated** entry (`questionCount`, `maxTwelfths`) for this unit |
| 7 | `docs/phases/phase-18/CALIBRATION_REPORT.md` | **Regenerated** (per-unit table + capacity sample reflect the new templates) |
| 8 | `docs/phases/phase-20/record.md` | Evidence for this unit's commit |

> **Seed-stability rule (critical):** the seed window of each template is
> `SEED_BASE + unit_index*1000 + template_index*1000 + question_index*100`.
> **New templates MUST be appended at the END of the unit's registry block.** Inserting a
> template in the middle shifts the `template_index` of every template after it, changing
> their seed windows and silently regenerating all their questions. Appending keeps every
> existing template's seeds — and therefore every existing question — **byte-identical**.

---

## 3. The one-unit-at-a-time strategy

Phase 20 is executed as a **sequence of single-unit commits**. Each unit is a complete,
self-contained work item:

```
For each unit (in UNITS_ORDER or any chosen order):
   1. Pre-flight      — confirm the unit's current template count + bank size
   2. Author          — write N new template classes in units/<UID>.py
   3. Register        — append (Class, template) to registry.py (END of unit block)
   4. Spec            — add SPEC to verify_bank.py for each new template
   5. Rebuild         — run bank_builder.py (regenerates this unit's bank + manifest)
   6. Gates           — verify_bank --all, render_check, calibration --check,
                        verify_corpus, verify_solutions_sympy, check_tokens_and_links,
                        bump_version --check, check_practice_matrix, node tests
   7. Evidence        — record per-template counts + gate output in phase-20/record.md
   8. Commit          — ONE commit, ONLY this unit's allowed paths
   9. Next unit       — only after this unit is fully green and committed
```

**Definition of "fully covered" for a unit (acceptance):**
- ✅ All new template classes authored, registered (appended), and specced.
- ✅ `bank_builder.py` rebuild succeeds; the unit's bank has the intended question count.
- ✅ `verify_bank.py --all` passes (every new question re-derives correctly).
- ✅ `render_check.mjs` passes (every new stem/option/solution LaTeX parses).
- ✅ `calibration_report.py --check` passes (report regenerated and in sync).
- ✅ Full gate suite green (see §5).
- ✅ Evidence recorded in `docs/phases/phase-20/record.md`.
- ✅ Committed as a single unit-scoped commit on allowed paths only.
- ✅ `units-tracker.md` updated: this unit marked DONE with its new counts.

Only then does the phase move to the next unit. **A unit is never left half-done.**

---

## 4. Per-unit decision: how many templates, and how many questions each?

When a unit goes from 4 → 5 templates at the default 10/template, it becomes **50**
questions (not 40). The ≥40 floor is a *floor, not a cap*. The plan offers three
deliberate options; pick **one per unit** and record the choice in `record.md`:

| Option | Templates | Per-template | Total | When to use |
|:------:|:---------:|:------------:|:-----:|:------------|
| **A. Default grow** | 4 → 5 | 10 | **50** | Prefer more questions; no override needed. |
| **B. Keep 40** | 4 → 5 | 8 (`PER_TEMPLATE`) | **40** | Want the new template *without* growing the bank (E07 pattern). Trades 2 Qs/template. |
| **C. Targeted depth** | 4 → N | mixed | **≥40** | Add several templates at once with an explicit per-template map. |

**Recommendation:** default to **Option A** (grow to 50) unless there is a reason to hold
the count at 40. More verified questions per unit is the point of Phase 20. Record the
choice and the resulting count per unit in the tracker.

**Pool-exhaustion reality:** a template only contributes its full `per_tpl` questions if its
parameter pool is rich enough. The builder retries 60 seeds per question and **stops a
template early** when it cannot produce a unique stem (this is why E08 is 44, not 50).
Design each new template with a **large, varied parameter pool** (see the authoring guide)
so it reaches its full count. Measure the actual per-template yield in the gate output and
record it — a template that caps out early is a design signal, not a silent pass.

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
| practice matrix | `node scripts/generators/check_practice_matrix.mjs` | 12/12 mode×condition cells (360×800, 1440×900, 200% zoom, offline × 3 modes) |
| bump_version | `node scripts/bump_version.mjs --check` | Build stamp + SW version in sync |
| node tests | `node --test tests/*.test.mjs` | 271/271 |

> SymPy is provided via the venv (`/tmp/pyq_work/venv`); system `python3` has no sympy.
> The freshness gate (`calibration_report.py --check`) **must not silently pass** when
> sympy is missing — it fails loudly, which is correct.

---

## 6. Commit discipline (AGENTS §5.5)

- **One unit per commit.** Each commit contains **only** that unit's changes.
- **Allowed paths only:** `scripts/generators/` (the new template + registry + SPEC),
  `_data/practice-sets/`, `_data/solutions/`, `_data/manifest.json`, and
  `docs/phases/phase-20/*` (plus the regenerated `docs/phases/phase-18/CALIBRATION_REPORT.md`).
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
| `docs/phases/phase-20/plan.md` | This master plan: goal, state, strategy, gates, discipline |
| `docs/phases/phase-20/template-authoring-guide.md` | **The deep reference** — exactly how to author a new template class, its contract, sympy/distractor/solution rules, the SPEC requirement, seed windows, naming, do's & don'ts, worked example |
| `docs/phases/phase-20/unit-workflow.md` | **The execution checklist** — the step-by-step per-unit procedure, commands, and the "fully covered" acceptance checklist |
| `docs/phases/phase-20/units-tracker.md` | **Live progress** — one row per unit: status, templates, questions, commit |
| `docs/phases/phase-20/record.md` | **Evidence log** — per-unit gate output and decisions (created on first unit execution) |

These are intentionally separate so a student can jump to exactly the file they need.

---

## 8. Acceptance (phase-level)

- ✅ Plan + authoring guide + unit workflow + tracker are in place and accurate.
- ✅ At least one unit is executed end-to-end (author → register → spec → rebuild → gates →
  evidence → commit) and marked DONE in the tracker, proving the method works.
- ✅ Every executed unit: full gate suite green, evidence in `record.md`, single unit-scoped
  commit on allowed paths.
- ✅ `units-tracker.md` reflects real progress (no unit marked DONE without a green commit).
- ✅ No merge to `main` without owner sign-off (AGENTS §5.5); all `_data/` changes gated.
