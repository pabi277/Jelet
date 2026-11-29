# Phase 16 RECORD — Unlimited Unit Practice ∞ Card

> **Previous:** Phase 15 + 15C (generators + banks, APPROVED) · **Next:** Phase 17 (QA harness).

## Goal
Wire the Phase-15C `unlimited-<unitId>` banks (42 units, 1684 SymPy-verified
questions) into `#/practice` as a dedicated **"Unlimited Unit Practice (∞)"** card, with
a unit selector, Batch 10/20/30/50, a Standard / WBJEE-JEE Twist / Mixed mode selector,
and an optional BYOK AI Twist.

## Phase 16 Review — CHANGES REQUIRED (all addressed)
The Phase 16 review (written against pre-15C commit `6b2525d`) raised 8 findings.
Finding #1 (15C unimplemented) was already resolved by the completed 15C work.
Findings #2–#8 were fixed below and re-verified.

### #2 BLOCKER — `ai-twist.js` `cleanRephrase` stem-format corruption (FIXED)
`cleanRephrase()` previously regex-extracted only the first `$...$` span (dropping all
surrounding prose and later math expressions) or wrapped a bare English sentence in a
single `$...$` math span (feeding prose to KaTeX). Rewritten to:
- **Preserve the full mixed-prose string** with all inline `$...$` / `$$...$$` spans.
- **Return `null`** on empty / whitespace / provider sentinels ("No response text returned.",
  "No response.", "(no response)", "error: no response") and on unbalanced delimiters.
- **Reject a lone single `$...$` / `$$...$$` wrapper** around the whole output (the model
  wrapping a bare sentence in math mode) — falls back to the original stem.
- **Ground-truth numeric lock**: `cleanRephrase(text, originalStem)` requires every numeric
  token in the original stem to survive verbatim in the output, enforced on **all** return
  paths (including the math-free bare-prose branch) so a rephrase cannot drop or alter
  problem values (AGENTS.md §4.3).
- Bare prose with no math is returned unwrapped (never wrapped in `$...$`), provided the
  numeric lock holds.
`rephraseStem()`'s `userMessage` reworded to instruct mixed English prose + inline
`$...$`, not a single `$...$` span, with no commentary; it passes `question.stemLatex` as
the lock reference.

### #3 MAJOR — BYOK governance for AI Twist (FIXED)
- `isAiTwistAvailable()` gated on an **unlocked key** (`!vault.keyLocked`) **and**
  `acceptedWelcomeVersion >= WELCOME_VERSION`.
- `rephraseStem()` enforces the same governance gate, returning `null` when not satisfied.
- `#unlimitedAiTwistChk` is **disabled with an explanatory note** when no key is available;
  the AI-Twist note reflects the gate (on / off / disabled).
- **Independent-mode solution preloading stopped** in `ensureRephrase()` — the worked
  solution is no longer loaded into the session in Independent mode (would leak the
  answer); it is only preloaded in Assisted mode.
- `ensureRephrase()` passes an **`AbortController` signal** to `rephraseStem()` (aborts any
  in-flight request on a new one) and shows a **fallback toast** ("AI Twist unavailable —
  showing the original stem.") when the result is `null`.

### #4 MAJOR — `#unlimitedModeToggle` 3-way segmented control (FIXED)
- `.segmented` now uses `grid-template-columns: repeat(auto-fit, minmax(0, 1fr))` so the
  3 options stay on **one row** (no broken 2-row pill from the old `1fr 1fr` grid).
- Container and `.segmented__opt` enforce `min-height: var(--tap-min)` (48px); the compact
  variant no longer drops to 36px.
- `#unlimitedModeToggle` is a keyboard-compliant **`radiogroup`** of `role="radio"`
  buttons with `aria-checked` and **roving `tabindex`** (0 on the checked radio, -1 on
  the rest); arrow keys move focus + selection and re-focus the freshly-rendered radio
  after `renderModeCards()` rebuilds the card.

### #5 MAJOR — mode logic (FIXED)
- **WBJEE-JEE Twist** is now a **genuine distinct variant**: a seeded **weighted draw**
  (`weightedSampleNoReplace` in `assets/js/core/practice-select.js`) biased toward harder /
  multi-concept items (Category-II weight 6, hard 3, medium 2, easy 1) with a fresh
  `mulberry32` seed per launch. The old array-rotation was an order-independent no-op.
- **Mixed** now **honors the selected unit** (via `getUnlimitedPool(unlimitedUnit)`) and
  uses a **stratified** difficulty round-robin sample (`stratifiedSample` in
  `practice-select.js`) — so the batch mixes templates/difficulties rather than drawing
  uniformly. It no longer force-combined all packs regardless of the selected unit.
- **Launch-button count** now reflects the **active filtered pool** (`activeUnlimitedCount`)
  for the selected unit, not the grand total.
- The selection helpers are extracted to `assets/js/core/practice-select.js` (pure,
  testable); `weightedSampleNoReplace` returns **unwrapped question records** (never
  `{ q, w }` / `{ it, w }` wrappers) so `createSession` sees valid `q.id` / `stemLatex` /
  `key`.

### #6 MAJOR — Service worker precache + version (FIXED)
- `sw.js` `collectCorpusUrls()` now precaches every `manifest.practiceSets[]` entry's
  `dataFile` **and** `solutionsFile` (curated + unlimited packs).
- `SW_VERSION` + `version.json` bumped via `scripts/bump_version.mjs` →
  `jelet-v3-sw-32`, build `2026-11-28-6690403`. `ai-twist.js` was already in `SHELL_ASSETS`.

### #7 MINOR — source-chip separation (FIXED)
`curated-practice` and `unlimited-unit` are now strictly separate:
- `curatedPracticeQs` / `unlimitedPracticeQs` split at load; the `curated-practice`
  source-chip count and pool use only curated packs.
- The "Extra Practice Question Sets" card lists **only** `curatedSets` (not unlimited).

### #8 MINOR — behavioral tests + headless checks (ADDRESSED)
- `tests/phase16-unlimited.test.mjs` extended to **execute** the fixed functions:
  `cleanRephrase` (mixed/bare/lone-wrapper/sentinel/unbalanced cases), `isAiTwistAvailable`,
  `rephraseStem` (null without a governed vault), and the **seeded twist sampling**
  (same seed reproduces; different seed yields a different draw). Static tests updated to
  match the new twist/pool logic; added SW-version sync, offline-file-existence, and
  segmented-control CSS tap-target tests.

## Slices

### Slice 16A — Unlimited Unit Practice card (core UI)
- **Status:** ✅ Done
- `assets/js/views/practice.js`: **"Unlimited Unit Practice (∞)"** card (first mode card),
  expanded by default when `unlimited-unit` packs exist. Unit selector (42 units +
  "All Units"), Batch selector (10/20/30/50), launch → `createSession({ kind: "unlimited" })`
  → `#/practice-run/:sessionId`. Pool built from `loadAllPracticeSets()` filtered to
  `sourceType === "unlimited-unit"` (unit → set map derived from `unitIds`). Phone-first,
  tokens only (no hardcoded hex).

### Slice 16B — Mode selector + twist engine
- **Status:** ✅ Done (review #4/#5 applied)
- `Standard` (default routing-strategy sample) · `WBJEE-JEE Twist` (seeded weighted draw) ·
  `Mixed` (selected unit + stratified difficulty sample).
- `launchUnlimitedPractice()` applies the selection helpers over the verified pool.
  **Twists never rewrite `key.correct` / `sourceType` / options** — pure pool-selection +
  ordering transforms (Ground-Truth Lock).

### Slice 16C — Optional BYOK AI Twist
- **Status:** ✅ Done (review #2/#3 applied)
- `assets/js/core/ai-twist.js`: `rephraseStem()` rephrases a stem via the governed AI
  request with the verified question (+ solution in Assisted mode) injected as immutable
  ground truth; governance-gated; returns null on any failure.
- Runner (`renderPracticeRunner`): when `session.aiTwist` **and** `isAiTwistAvailable()`,
  fires `ensureRephrase()` (abort-controlled) in the background, renders through
  `#pracStemSlot` with a "AI Twist · rephrased (key locked)" badge, falls back to the
  original stem on error/null with a toast. **Display-only**.
- `createSession()` persists the `aiTwist` flag.

## Data flow
- `manifest.practiceSets[]` → `loadAllPracticeSets()` → split `curated-practice` /
  `unlimited-unit`; unlimited pool scoped to the selected unit.
- Solutions route via `loadSolutionForQuestion()` (only preloaded in Assisted mode).
- Service worker precaches all practice-set `dataFile` + `solutionsFile`.

## Acceptance (verified at the end)
- [x] Phone-first card, tokens only, no hardcoded hex.
- [x] Unit + Batch + Mode selectors functional; AI-Twist toggle governed by vault.
- [x] Every served question SymPy-verified — twists never alter `key.correct`/`sourceType`.
- [x] Twist is a genuine seeded variant; Mixed honors the selected unit; button count matches.
- [x] `check_tokens_and_links.mjs` clean; `node --test` passes; SW version in sync.

## Headless / viewport / zoom / offline checks
The sandbox has **no Chromium/Playwright** available, so live browser viewport/zoom
captures were not possible. Checks were performed via the closest equivalents and recorded
here per the review:

- **Viewport / zoom (tap targets):** verified at the CSS level — `.segmented` and
  `.segmented__opt` enforce `min-height: var(--tap-min)` (48px), the compact variant keeps
  `--tap-min` (no 36px regression), and the `auto-fit` grid keeps the 3-option control on a
  single row. Enforced by `tests/phase16-unlimited.test.mjs` ("segmented control CSS
  enforces a 48px tap target and a single-row auto-fit grid").
- **Offline (service-worker precache):** verified that every `manifest.practiceSets[]`
  `dataFile` + `solutionsFile` the SW precaches **exists on disk** (so the precache resolves
  offline). Enforced by the "every practice-set pack the SW precaches actually exists on
  disk" test; `sw.js` `collectCorpusUrls()` adds each pack's `dataFile` + `solutionsFile`.
- **Governance / fallback (behavioral):** `isAiTwistAvailable()` → false without a vault;
  `rephraseStem()` → null without a governed vault; `cleanRephrase()` null on
  sentinel/empty/unbalanced/lone-wrapper and full-preservation on mixed prose. Executed in
  node (the module graph is node-safe via memory-mode storage fallback).
- **Twist sampling (behavioral):** seeded `mulberry32` draw is reproducible per seed and
  differs across seeds — confirming the twist is a genuine variant, not a no-op.

## Gates run (all, per AGENTS.md §5.4) — all PASS
- `node --test` — ✅ **229 pass**, 0 fail (incl. 32 `phase16-unlimited.test.mjs`).
- `python3 scripts/generators/verify_bank.py` — ✅ 42 files, 1684 Qs, 0 failures.
- `python3 scripts/verify_corpus.py` — ✅ 400 official + 1684 unlimited, 42 units.
- `python3 scripts/verify_solutions_sympy.py` — ✅ 400/400 SymPy-verified.
- `node scripts/check_tokens_and_links.mjs` — ✅ 0 raw hex, 0 broken links (590 files).
- `node scripts/bump_version.mjs --check` — ✅ build + SW version in sync.

## Test added
- `tests/phase16-unlimited.test.mjs` — 32 assertions: ∞ card controls, a11y radiogroup
  (radiogroup/radio/aria-checked/roving tabindex), token-only styling, weighted-twist
  Ground-Truth Lock, Mixed unit-honoring + stratified sampling, active-pool button count,
  source-chip separation, `aiTwist` session flag, AI-Twist governance/fallback, runner
  wiring (abort/toast/previewPrompt), SW precache + version sync, offline file existence,
  segmented CSS tap targets, and behavioral execution of `cleanRephrase` (incl. the
  numeric ground-truth lock on the math-free branch), `isAiTwistAvailable`, `rephraseStem`,
  `weightedSampleNoReplace` / `twistWeight` / `stratifiedSample` (unwrapped records), and
  seeded twist sampling.

## Artifacts
- `assets/js/views/practice.js` — ∞ card + twist engine + BYOK governance wiring.
- `assets/js/core/ai-twist.js` — `rephraseStem` / `isAiTwistAvailable` / `isAiTwistAutoSend`
  / `cleanRephrase` (numeric ground-truth lock).
- `assets/js/core/practice-select.js` — `twistWeight` / `weightedSampleNoReplace` /
  `stratifiedSample` selection helpers.
- `assets/css/components.css` — `.segmented` auto-fit + 48px tap targets.
- `sw.js` — practice-set precache (+ `practice-select.js`); `version.json` +
  `update-manager.js` — version bump.

## Handoff to Phase 17
- QA harness for the ∞ card: automated render/sampling checks across unit/batch/mode combos.
