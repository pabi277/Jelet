# Phase 15 — implementation record

## Status
**15A framework + 15B scarce-unit banks COMPLETE, reviewed, and all findings resolved.**
7 practice-set packs (**280 questions**, ≥40 per unit) generated, SymPy-verified by an
independent invariant gate, wired into `manifest.practiceSets[]`, and surfaced in
`#/practice`. 15C (remaining 35 units) and 15D are Phase 16–19 scope.

## Slice 15A — framework
- `scripts/generators/` created:
  - `base.py` — `SeededRNG` (deterministic RNG), `BaseGenerator` (`make`/`generate`),
    LaTeX helpers (`latex_expr` uses `mul_symbol="dot"` so output is valid `\cdot x`,
    never the broken `\cdotx`), `build_options` (shuffle + keyed letters, enforces
    finite distinct values), `build_options_cat2` (Category-II statement builder),
    `assert_distinct`, `verification`. Immutable `tags` default.
  - `registry.py` — `REGISTRY` of `(generator_class, template_name)` 2-tuples for all
    7 units (29 templates).
  - `bank_builder.py` — `build_unit(unit_id)` emits one set JSON (schema §2.5) + one
    companion solutions file (schema §2.3, with top-level `setId`); `main()` writes
    files and updates the manifest idempotently (deduped by `setId`). Enforces globally
    unique sequential IDs (`unlim-<UNIT>-qNNN`), `maxTwelfths = sum(fullTwelfths)`,
    disjoint seed windows per (template, index), and stem-level deduplication.
  - `verify_bank.py` — **independent** invariant gate. It deliberately does NOT call
    `build_unit`; it reads the emitted artifacts and checks schema, finite/distinct
    option values, Cat-I/Cat-II key validity, global ID uniqueness, 1-to-1 solution
    coverage, `maxTwelfths` invariant, no duplicate stems, LaTeX sanity (no
    `\cdot<letter>`, balanced `$`), and manifest consistency.
- Decision: generators are pure functions of a seed; correct answers and distractors are
  derived with `sympy` (never hard-coded). Reproducible via `SeededRNG(seed)`.

## Slice 15B — scarce units (7 units; ≥40 distinct Qs each)
Implemented generators (templates per unit):
- `E07` Analog Circuits (OP-AMP, 5 templates → 40 Qs): inverting gain, non-inverting
  gain, virtual-ground output voltage, CMRR/dB, Category-II op-amp facts (truth values
  derived dynamically from sampled parameters via SymPy relationals).
- `P12` Reflection of Light (4 → 40): plane-mirror image distance, inclined-mirror
  image count (object on the angle bisector, so the count is unambiguous), spherical-
  mirror image distance (magnitude `|v|`), spherical-mirror magnification (self-contained
  stems).
- `C07` Water (4 → 40): hardness as CaCO3 (atomic masses stated), temporary vs
  permanent, chlorination dose, EDTA titration hardness.
- `M08` Partial Differentiation (4 → 40): Euler homogeneous, first partial at a point,
  implicit differentiation (curve built & rendered symbolically as `F`, derivative from
  `F`, no degenerate `zoo` distractors), total differential.
- `C06` Metallurgy (4 → 40): Ellingham ΔG°, calcination CaCO3→CaO, blister-copper
  overall balanced equation `Cu2S + O2 → 2Cu + SO2`, cyanidation leaching.
- `P09` Thermal Expansion (4 → 40): linear, area, volume expansion, pendulum clock error.
- `P10` Transmission of Heat (4 → 40): Stefan-Boltzmann (σ = 5.67×10⁻⁸, grey/black body
  labelled correctly), Newton's cooling (t = 10k half-lives, dynamic excess temperature),
  conduction rate, compound-bar series conduction (H₁/H₂ defined).

Each template asserts its SymPy-derived answer against the keyed option before emission.
Distractors are algebraic variants (sign/reciprocal/scale) so they are plausible but
provably wrong; `assert_distinct` guarantees four distinct finite options.

## Slice 15C — remaining 35 units
Pending (mechanical extension of 15B pattern). Tracked in `UNIT_STATUS` below.

## Slice 15D — manifest + gates
Manifest wired: 7 `unlimited-unit` entries in `_data/manifest.json`
(`practiceSets[]`) with `sourceType`, `setKind`, `subjectIds`, `unitIds`, `maxTwelfths`,
`dataFile`, `solutionsFile`. `loadPracticeSet` preserves the declared `sourceType`;
`loadSolutionForQuestion` / `loadSolutionsForQuestions` route **any** practice-set
question (`setId` present, `sourceType !== "official-pyq"`) through
`loadPracticeSolutions`, so the 280 companion solutions load in `#/practice` and
`#/results`.

## UNIT_STATUS (bank question counts; ✅ verified)
| Unit | Templates | Bank Qs | Registered | Verified |
| :-- | --: | --: | :--: | :--: |
| E07 | 5 | 40 | ✅ | ✅ |
| P12 | 4 | 40 | ✅ | ✅ |
| C07 | 4 | 40 | ✅ | ✅ |
| M08 | 4 | 40 | ✅ | ✅ |
| C06 | 4 | 40 | ✅ | ✅ |
| P09 | 4 | 40 | ✅ | ✅ |
| P10 | 4 | 40 | ✅ | ✅ |
| (remaining 35) | — | — | ☐ | ☐ |

**Total Phase 15 15B bank: 280 questions (29 templates).**

## Review round 1 — findings addressed
A reviewer inspected the first commit and returned 19 findings (verdict: CHANGES
REQUIRED). All resolved:
- **Wrong keys (P10 Stefan σ off by 10⁶; P10 Newton hard-coded T0/4; M08 implicit
  `2{a}xy` string-concat + `zoo` distractor)** — fixed in the generators; regenerated.
- **Duplicate P12 SPH IDs overwriting solutions** — sequential unique IDs + 1-to-1
  solution coverage asserted in the gate.
- **`data-loader.js` solution routing threw for unlimited-unit** — both solution
  loaders now route any `setId` practice question through `loadPracticeSolutions`.
- **Wrong `maxTwelfths` on E07** — now `sum(fullTwelfths)`.
- **Tautological `verify_bank.py`** — rewritten as an independent invariant gate (no
  `build_unit` import).
- **P12 inclined mirrors θ=120 ambiguity** — object specified on the angle bisector.
- **C06 blister-copper unbalanced equation** — balanced overall reaction used.
- **`\cdotx` LaTeX (mul_symbol)** — switched to `"dot"` preset.
- **Manifest entries missing sourceType/setKind/metadata** — emitted full metadata.
- **Duplicate stems / retry seed collisions** — disjoint seed windows + stem dedup +
  expanded parameter pools (≥40 unique per unit).
- **P12 mirror-distance sign convention** — asks for magnitude `|v|`.
- **E07 Cat-II hard-coded truth** — derived dynamically via SymPy relationals.
- **P12 magnification dangling "same mirror"** — self-contained stems.
- **Doc/spec discrepancies** — reconciled plan/record/reviewer-prompt; solutions file
  carries `setId`; `sourceRef` records the actual seed; ≥40 Qs/unit met; all 4 gates run.
- **Minor unit/atomic-mass/LaTeX-wrapping** — units added, atomic masses stated,
  chemistry wrapped in LaTeX, `{a}xy` rendered via SymPy.
- **Mutable defaults / registry docstring** — immutable `tags` default; docstring fixed.

## Review round 2 — findings addressed
A second review confirmed all 9 Round-1 blockers resolved (280/280 exact key matches,
0 duplicates, runtime/scoring wiring pass, all gates + `node --test` pass). One MAJOR
and four MINOR findings resolved:
- **MAJOR — `verify_bank.py` did not re-derive answers.** Rewrote it with a template-keyed
  re-derivation engine: for every question it parses parameters from `stemLatex` (keyed by
  the template name in `key.sourceRef`, without importing `units/*.py` or `build_unit`),
  independently computes the expected SymPy answer, and asserts the keyed option matches
  (Cat-I) or judges all four statements against the stem parameters (Cat-II). A negative
  test (mutating a key) is confirmed to fail the gate. `verify_manifest()` now scopes
  `unlimited-unit` assertions to `unlimited-*` entries and accepts `curated-practice` packs.
- **MINOR — P10 Stefan stems began lowercase "a black body".** Capitalized to "A black
  body" / "A grey body"; regenerated.
- **MINOR — P12 inclined mirrors included θ=180°.** Removed (coplanar, not inclined);
  14 submultiples still cover the pool; regenerated.
- **MINOR — DeprecationWarnings (`\,`, `\d`) + unused vars in E07.** Escaped backslashes in
  `E07.py`/`P12.py`; removed unused `Vin`/`Vo`/`av_str` in `E07OpAmpFacts`; regenerated.
- **MINOR — doc casing + README index.** Updated filename casing to
  `unlimited-{E07,P12,C07,M08,C06,P09,P10}.json` in `record.md`/`reviewer-prompt.md`;
  indexed Phases 15–19 in `docs/phases/README.md`.

## Review round 3 — findings addressed
A third review confirmed all Round-2 items resolved, then flagged one regression
introduced by the Round-2 escape fix plus one tightening note. Both resolved:
- **BLOCKER — `E07.py` line 97 dropped a closing brace.** The `\,` escape edit
  accidentally removed the `\dfrac` denominator's closing `}}`, so the 8
  `virtual_ground_vo` solutions emitted an unclosed `\dfrac` and crashed KaTeX
  (`Unexpected end of input ... expected '}'`). Restored `{{{R1}}}` → the denominator
  now closes correctly and renders as `-\\dfrac{20\\cdot3}{2}\\,\\text{V} = -30\\,\\text{V}`.
  Regenerated `practice-unlimited-E07.solutions.json`.
- **Preventive — `verify_bank.py` brace-balance check.** `_check_latex` now also asserts
  `{`/`}` balance (and this check now runs over `conceptSummary` in addition to
  `steps[].bodyLatex`), so broken `\\frac`/`\\dfrac` macros fail the gate automatically.
  A negative test (dropped brace) confirms the gate catches this class.
- **MINOR — `_rederive_cat2` silently skipped unrecognized statements.** Added
  `else: return None` so any option not in `OPAMP_CANON` fails loudly instead of being
  judged. A negative test (altered statement text) confirms the gate fires.
- **Post-fix verification:** KaTeX (`throwOnError: true`) compiled all **1008 solution**
  and **2180 question** TeX expressions with zero errors.

## Review round 4 — APPROVE (final)
A fourth review returned **`APPROVE`** with **0 open findings** across all 7 criteria:
mathematical correctness (280/280 SymPy-exact), schema fidelity, 100% originality,
self-consistency (manifest/docs), LaTeX validity (0 KaTeX errors, 0 strict warnings),
twelfths/scoring correctness, and code quality & gates (0 DeprecationWarnings,
independent re-derivation with all four negative-mutation guards, all gates pass).
No code changes were required. Phase 15 is **complete and approved**.

## Gates run (all 4, per AGENTS.md §5.4)
- `python3 scripts/generators/verify_bank.py` — ✅ 7 files, 280 Qs, 0 failures.
- `python3 scripts/verify_solutions_sympy.py` — ✅ PASSED: 400 solutions validated,
  400 SymPy-verified (official corpus unaffected).
- `python3 scripts/verify_corpus.py` — ✅ PASSED: 400 questions, 109 figures, 42 units.
- `node scripts/check_tokens_and_links.mjs` — ✅ PASSED: 0 raw hex, 0 broken links.

## Artifacts
- `_data/practice-sets/unlimited-{E07,P12,C07,M08,C06,P09,P10}.json`
- `_data/solutions/practice-unlimited-<unit>.solutions.json`
- `_data/manifest.json` — `practiceSets[]` (7 entries)
- `assets/js/core/data-loader.js` — sourceType preservation + solution routing
- `docs/phases/phase-15/reviewer-prompt.md`

## Handoff to Phase 16
- Build the dedicated **"Unlimited Unit Practice (∞)"** card with Batch 10/20/30/50 and
  modes Standard / WBJEE-JEE Twist / Mixed (+ optional BYOK AI Twist), drawing from
  these `sourceType:"unlimited-unit"` packs.
- Extend the remaining 35 units (15C) following the same `BaseGenerator` pattern.

## Phase 19 — Drive publish & final gates (terminal)
The Phase 15 artifacts were published to Drive as
`07_PYQ_Problem_Bank_OCR_Vector/07E_Unlimited_Unit_Practice_Generators/`
(folder `1FyahrDs19pDrUPXm4JVFyBnHfkuzamQ1`), alongside the generator source, the
Phase 18 `CALIBRATION_REPORT.md`, and a `README.md` manifest.

**Repo gates re-run at HEAD `a2196d5` (all green):**
- `verify_bank.py --all` — 42 files, 1,684 questions, 0 failures.
- `render_check.mjs` — 42 files, 1,684 questions, 0 failures.
- `verify_corpus.py` — 400 questions, 109 figures, 42 units, solutions complete.
- `verify_solutions_sympy.py` — 400/400 SymPy-verified.
- `check_tokens_and_links.mjs` — 0 raw hex, 0 broken links, 0 copyrighted files.
- `node --test tests/*.test.mjs` — 271 pass / 0 fail.

**Drive publish note:** all **94 intended files** were uploaded to the Drive folder
`07_PYQ_Problem_Bank_OCR_Vector/07E_Unlimited_Unit_Practice_Generators/`
(folder `1FyahrDs19pDrUPXm4JVFyBnHfkuzamQ1`): 42 banks, 43 `units/*.py` files, 7 top-level
generator sources, `README.md`, and `CALIBRATION_REPORT.md`. A mid-way upload quota was
cleared after reconnecting the Drive app; a final `list_files` confirms 94/94 present.
No PR/merge to `main` — awaits owner sign-off (AGENTS §5.5). See
`docs/phases/phase-19/record.md` for full details.
