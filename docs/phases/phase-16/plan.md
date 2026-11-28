# Phase 16 PLAN — Practice UI Integration ("Unlimited Unit Practice ∞" 5-Card Layout)

> **Previous:** Phase 15 (generators + banks) · **Next:** Phase 17 (QA harness).

## Goal
Wire the Phase 15 `unlimited-<unitId>` banks into `#/practice` without breaking the existing
5-destination nav (Today · Learn · Practice · Papers · You) or the token/CSS laws.

## What ships
1. **New Practice mode card "Unlimited Unit Practice (∞)"** alongside the existing
   Mode cards (Cat-I drill, Cat-II mastery, Extra Practice Sets). Selecting a unit (or "All
   42") opens a batch config: **Batch 10 / 20 / 30 / 50**.
2. **Mode selector:** `Standard JELET` (verbatim bank) · `WBJEE-JEE Twist` (value/parameter
   reshuffle of the same verified template) · `Mixed`. Twists are client-side transforms that
   **never alter the SymPy-verified answer** — they re-pick a seed from the same template.
3. **Optional BYOK "AI Twist":** rephrases the stem via the existing CodeC BYOK vault
   (docs/04), injecting the verified question + solution as ground truth (AGENTS §4.3
   Ground-Truth Lock) so the model cannot contradict the key.
4. Bank loading uses `data-loader.loadPracticeSet('unlimited-<unitId>')`; the set metadata
   carries `sourceType:"unlimited-unit"` so it is counted separately from `official-pyq` and
   `curated-practice` (Official PYQs Practiced counter untouched).
5. Mistake Queue + Leitner (`questionStats.sourceType`) already key off `sourceType`, so
   unlimited items flow in automatically (zero-code extensibility, docs/03 §2.5).

## Acceptance
- Phone-first (360–430px) card renders with tokens only; no hardcoded hex.
- Batch + twist + AI-Twist selectors functional; every served question remains
  SymPy-verified (twist only reseeds the same template).
- `node scripts/check_tokens_and_links.mjs` clean; headless 360×800 + 1440×900 + 200% zoom pass.
