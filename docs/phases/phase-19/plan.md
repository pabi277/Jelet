# Phase 19 PLAN — Publish Generators & Companion Corpus to Drive; Branch Commit

> **Previous:** Phase 18 (report) · **Terminal phase.**

## Goal
Ship the Phase 15 artifacts as a sub-folder of `JELET_2028_Master_Vault` and leave the
`arena/826472a9-jelet` branch in a clean, gated, committable state.

## Steps
1. **Drive publish:** under `07_PYQ_Problem_Bank_OCR_Vector/`, add
   `07E_Unlimited_Unit_Practice_Generators/` containing the `scripts/generators/` source,
   the emitted `_data/practice-sets/unlimited-*.json` banks, and the Phase 18
   `CALIBRATION_REPORT.md`. (Reproducible: re-running `build_bank.py` regenerates the banks.)
2. **Repo gates:** run all four gates (verify_corpus, verify_solutions_sympy, verify_bank,
   check_tokens_and_links) + headless browser matrix; attach evidence to this record.
3. **Commit discipline:** record verification evidence in `docs/phases/phase-15/record.md`
   and `phase-18/CALIBRATION_REPORT.md`; commit only the allowed paths
   (`scripts/generators/`, `_data/practice-sets/`, `_data/solutions/`, `_data/manifest.json`,
   `docs/phases/phase-1[5-9]/*`). No PR/merge to `main` without owner sign-off (AGENTS §5.5).

## Acceptance
- Drive folder present and listed; banks + report match the repo.
- All gates green; `git status` shows only the allowed paths; branch ready for owner review.
