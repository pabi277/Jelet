# Phase 18 PLAN — Calibration Report vs 9,356 Mapped Pool

> **Previous:** Phase 17 (QA) · **Next:** Phase 19 (publish & commit).

## Goal
Quantify how the unlimited banks change per-unit coverage and close the scarcity gaps the
`07_PYQ_Problem_Bank_OCR_Vector` matrix exposed.

## Deliverable
`docs/phases/phase-18/CALIBRATION_REPORT.md` with:
- **Before/after combined pool** per unit (Repo + 07A + 07B + 07C/D JEE Main + new unlimited
  bank), highlighting the previously thin units `E07, P10, C06, P12, M08, P09`.
- **Difficulty & category distribution** per unit (Cat-I vs Cat-II, easy/medium/hard).
- **Twist leverage:** effective distinct items = bank size × twist factor, demonstrating the
  "∞" claim is backed by a verifiable, reproducible multiplier.
- **Gap closure table:** target ≥40 verified Qs for every unit; list any unit still under
  target and the planned template additions.

## Acceptance
- Report generated from the actual emitted banks (script-computed, not hand-typed).
- Every unit meets the ≥40 verified-Qs target or has a documented remediation plan.
