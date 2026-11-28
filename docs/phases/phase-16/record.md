# Phase 16 RECORD — Unlimited Unit Practice ∞ Card

> **Previous:** Phase 15 (generators + banks, APPROVED) · **Next:** Phase 17 (QA harness).

## Goal
Wire the Phase 15 `unlimited-<unitId>` banks (7 units, 280 SymPy-verified questions)
into `#/practice` as a dedicated **"Unlimited Unit Practice (∞)"** card, with a unit
selector, Batch 10/20/30/50, a Standard / WBJEE-JEE Twist / Mixed mode selector, and an
optional BYOK AI Twist.

## Slices

### Slice 16A — Unlimited Unit Practice card (core UI)
- **Status:** ✅ Done
- `assets/js/views/practice.js`: new **"Unlimited Unit Practice (∞)"** card (first mode
  card), expanded by default when `unlimited-unit` packs exist. Unit selector (7 units +
  "All Units"), Batch selector (10/20/30/50), launch → `createSession({ kind: "unlimited" })`
  → `#/practice-run/:sessionId`. Pool built from `loadAllPracticeSets()` filtered to
  `sourceType === "unlimited-unit"` (unit → set map derived from `unitIds`). Phone-first,
  tokens only (no hardcoded hex).

### Slice 16B — Mode selector + twist engine
- **Status:** ✅ Done
- `Standard JELET` (verbatim unit bank) · `WBJEE-JEE Twist` (rotates the verified bank
  by a stable offset for a different subset/order) · `Mixed` (combines all 7 packs).
- `launchUnlimitedPractice()` applies `samplePracticeQuestions()` (adaptive/balanced) over
  the verified pool. **Twists never rewrite `key.correct` / `sourceType` / options** —
  pure pool-selection + ordering transforms (Ground-Truth Lock). Verified by runtime smoke:
  all 280 Qs load with keys intact across all modes; twist order differs from standard.

### Slice 16C — Optional BYOK AI Twist
- **Status:** ✅ Done
- New `assets/js/core/ai-twist.js`: `rephraseStem()` rephrases a stem via the governed AI
  request with the verified question + solution injected as **immutable ground truth**
  (`buildGroundTruthSystemPrompt`); returns null on any failure.
- Runner (`renderPracticeRunner`): when `session.aiTwist`, fires `ensureRephrase()` in the
  background, renders the rephrase through a dedicated `#pracStemSlot` with a
  "AI Twist · rephrased (key locked)" badge, and falls back to the original stem on error.
  **Display-only** — never writes back to the bank or affects scoring.
- `createSession()` gained an optional `aiTwist` flag (persisted on the session).
- `sw.js` precaches `ai-twist.js`.

## Data flow
- `manifest.practiceSets[]` → `loadAllPracticeSets()` → filter `sourceType:"unlimited-unit"`.
- Solutions route via `loadSolutionForQuestion()` (Phase 15 fix).
- Mistake Queue / Leitner key off `sourceType` → unlimited items flow with zero-code
  extensibility; "Official PYQs Practiced" counter untouched.

## Acceptance (verified at the end)
- [x] Phone-first card, tokens only, no hardcoded hex.
- [x] Unit + Batch + Mode selectors functional; AI-Twist toggle functional with BYOK.
- [x] Every served question SymPy-verified — twists never alter `key.correct`/`sourceType`.
- [x] `check_tokens_and_links.mjs` clean; `node --test` passes.

## Gates run (all, per AGENTS.md §5.4) — all PASS
- `node --test` — ✅ **205 pass** (197 prior + 8 new `phase16-unlimited.test.mjs`), 0 fail.
- `python3 scripts/generators/verify_bank.py` — ✅ 7 files, 280 Qs, 0 failures.
- `python3 scripts/verify_corpus.py` — ✅ 400 questions, 109 figures, 42 units.
- `python3 scripts/verify_solutions_sympy.py` — ✅ 400/400 SymPy-verified.
- `node scripts/check_tokens_and_links.mjs` — ✅ 0 raw hex, 0 broken links (448 files).
- Runtime smoke — ✅ all 280 unlimited Qs load; keys/sourceType intact in
  Standard/Twist/Mixed; twist reorders safely; batch sampling yields unique ids.

## Test added
- `tests/phase16-unlimited.test.mjs` — 8 assertions covering the ∞ card controls,
  token-only styling, twist Ground-Truth Lock, `aiTwist` session flag, AI-Twist
  ground-lock/fallback, runner wiring, and SW precache.

## Artifacts
- `assets/js/views/practice.js` — new "Unlimited Unit Practice (∞)" card + twist engine.
- `assets/js/core/ai-vault.js` / `ai-governor-runtime.js` — AI Twist grounding (reused).

## Handoff to Phase 17
- QA harness for the ∞ card: automated render/sampling checks across unit/batch/mode combos.
