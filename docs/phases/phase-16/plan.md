# Phase 16 PLAN — Practice UI Integration ("Unlimited Unit Practice ∞" Card)

> **Previous:** Phase 15 (generators + banks) · **Next:** Phase 17 (QA harness).
> **Status:** Execution-ready. Slices 16A–16C below are the authoritative build order.

## Goal
Wire the Phase 15 `unlimited-<unitId>` banks (all 42 units after the Phase 15C
extension, 1,672 SymPy-verified questions) into `#/practice` as a dedicated
**"Unlimited Unit Practice (∞)"** card, without breaking
the existing 5-destination nav (Today · Learn · Practice · Papers · You) or the
token/CSS laws (no hardcoded hex, tokens-only styling).

> **Amendment A (2026-11-28):** Slices 16A–16C were originally scoped to the 7 Phase-15A
> units (`E07, P12, C07, M08, C06, P09, P10`; 280 questions). The Phase 15C generator
> extension added the remaining 35 units, so the card now offers **all 42 units**
> (1,672 questions). All "7 units / 280 questions" references below refer to the original
> 16A baseline; the shipped card iterates every `unlimited-<unitId>` set in the manifest.

## What ships (slices)

### Slice 16A — Unlimited Unit Practice card (core UI)
1. New **Practice mode card "Unlimited Unit Practice (∞)"** in `assets/js/views/practice.js`
   (`renderModeCards()`), placed alongside the existing mode cards.
2. **Unit selector** — every Phase-15 unit (15A scarce 7 + 15C remaining 35; see the
   manifest `practiceSets[]` entries carrying `sourceType === "unlimited-unit"`), plus
   "All Units". Each entry shows unit id, subject, and available question count.
3. **Batch selector** — `10 / 20 / 30 / 50`.
4. Launch → `createSession({ kind: "unlimited", ... })` → `#/practice-run/:sessionId`.
5. Pool built from `loadAllPracticeSets()` filtered to `sourceType === "unlimited-unit"`
   (via the manifest `practiceSets[]` entries already carrying `sourceType`).

### Slice 16B — Mode selector + twist engine
1. **`Standard JELET`** — verbatim bank: the selected unit's own questions.
2. **`WBJEE-JEE Twist`** — re-picks a different seed/order/subset of the *same* verified
   unit bank (a client-side reshuffle). **Never alters `key.correct`** — every question
   is SymPy-verified, so any subset/order is answer-safe (AGENTS §4.3 Ground-Truth Lock).
3. **`Mixed`** — draws across all 7 units' banks combined (subject/unit mixed).
4. Twists are pure **pool-selection + ordering transforms** over the verified bank; they
   re-use `samplePracticeQuestions()` for adaptive/balanced sampling and never mutate a
   question object or its key.

### Slice 16C — Optional BYOK "AI Twist"
1. Toggle in the card. **Requires an active BYOK vault** (`vault.apiKey`); when off/absent
   the card behaves like Standard and shows an explanatory note.
2. When on, for each served question the AI **rephrases the stem** via the governed AI
   request (`sendGovernedAiRequest`) with the **verified question + solution injected as
   immutable ground truth** (`buildGroundTruthSystemPrompt`) — the model cannot contradict
   the key. The rephrase is a **display-only** transform applied in the runner; the
   original `stemLatex`, `options`, and `key` are never written back to the bank.
3. **Graceful fallback**: on any error (no key, rate-limit, abort), fall back to the
   original stem and surface a toast. AI Twist never changes the answer or scoring.

## Data flow
- `manifest.practiceSets[]` → `loadAllPracticeSets()` → filter `sourceType:"unlimited-unit"`
  → unit pools. Each question carries `sourceType:"unlimited-unit"` and `setId`.
- `data-loader.loadSolutionForQuestion(q)` already routes any non-`official-pyq` `setId`
  to `loadPracticeSolutions()` (Phase 15 fix) → solutions flow automatically.
- Mistake Queue + Leitner key off `questionStats.sourceType`, so unlimited items flow in
  with **zero-code extensibility** (docs/03 §2.5). The "Official PYQs Practiced" counter
  is untouched (only `official-pyq` counts).

## Acceptance
- Phone-first (360–430px) card renders with **tokens only**; no hardcoded hex.
- Unit + Batch + Mode selectors functional; AI-Twist toggle functional with BYOK vault.
- **Every served question remains SymPy-verified** — twists only reseed/reorder/present;
  `key.correct` and `sourceType` are never altered.
- `node scripts/check_tokens_and_links.mjs` clean; `node --test` suite passes.
- Headless render pass: 360×800 + 1440×900 + 200% zoom (token/CSS laws intact).

## Gates (AGENTS.md §5.4)
- `verify_bank.py` · `verify_corpus.py` · `verify_solutions_sympy.py` ·
  `check_tokens_and_links.mjs` · `node --test`.

## Scope guard
Phase 16 is **UI integration only** — no new generator code, no bank changes. 15C
(remaining 35 units) is Phase 17+ scope; the card is unit-agnostic and will surface new
`unlimited-*` packs automatically once their banks exist.
