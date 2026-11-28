# Phase 17 PLAN — Automated QA Harness for Generated Questions

> **Previous:** Phase 16 (UI) · **Next:** Phase 18 (calibration report).

## Goal
A repeatable harness that proves every Phase 15 item is safe to ship at scale.

## Checks
1. **Solvable & unique:** each stem has exactly one correct option set; for Cat-II all 4
   options judged; no option equals another after simplification.
2. **SymPy consistency:** `verify_bank.py` re-derives every answer from the emitted stem
   values and requires a match with the keyed option(s) — independent of the generator.
3. **Render check:** stem/option LaTeX parses; figures (if any) reference a real
   `_data/figures/` asset; no orphan SVGs; no raw `<img>`/examgoal links.
4. **De-dupe & variety:** within a unit bank, no two questions share identical
   (stemLatex, options) after normalization; difficulty spread sane (easy/medium/hard ≥ mix).
5. **Schema lint:** every field matches docs/03 §2.5; `keyTier:"sympy-verified-original"`;
   `sourceType:"unlimited-unit"`; twelfths exact (Cat-I 12/-3, Cat-II 24*c/C, 0 neg).

## Acceptance
- `python3 scripts/generators/verify_bank.py --all` exits 0 with per-unit pass counts.
- Integrated into the pre-phase-close gate list alongside `verify_corpus.py` and
  `verify_solutions_sympy.py`.
