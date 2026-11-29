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

   **Owner-approved scope exception (Phase 19 recheck remediation):** the recheck
   findings required two paths outside the list above, each committed on this branch
   with owner sign-off:
   - `assets/css/components.css` — product-code fix required by the MAJOR zoomed-launcher
     findings (the `.segmented--compact` overflow, then the label-wrapping readability
     fix). Without it the launcher is clipped/unreadable at 200% zoom and the matrix
     cannot pass. Committed per owner direction to commit the branch.
   - `docs/phases/phase-20/*` — Phase 20 planning deliverables (a separate phase's
     scope), authored and committed on this branch before the Phase 19 recheck
     remediation. Not a Phase 19 change; listed here for transparency so the branch's
     full commit set is accurately described.
   `version.json` + `sw.js` + `assets/js/core/update-manager.js` are also committed
   together as the documented release/versioning treatment for the CSS change
   (DEPLOY.md "Updates, cache & safe auto-reload"), not as a Phase 19 scope overreach.

## Acceptance
- Drive folder present and listed; banks + report match the repo.
- All gates green; `git status` shows only the allowed paths; branch ready for owner review.
