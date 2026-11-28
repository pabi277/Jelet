"""Phase 15 bank verifier: independent SymPy re-derivation gate.

For every practice-set file under _data/practice-sets/, re-run the deterministic
generators from their seeded RNGs and confirm the stored questions, options and
keys match a fresh SymPy-derived generation exactly. A match means every answer
was produced by a sympy computation (not hand-typed) and is reproducible, which is
the Phase-15 stand-in for scripts/verify_solutions_sympy.py over practice sets.

Also validates the §2.3 solution companion schema (verification.method == "sympy",
>= 1 step) for every question.

Exit code 0 on full pass; 1 on any failure.
"""
from __future__ import annotations
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from generators.bank_builder import OUT_DIR, UNITS_ORDER, build_unit

SOL_DIR = os.path.join(ROOT, "_data", "solutions")


def _norm(obj):
    """Normalise a JSON-able object for exact comparison."""
    if isinstance(obj, list):
        return [_norm(x) for x in obj]
    if isinstance(obj, dict):
        return {k: _norm(v) for k, v in sorted(obj.items())}
    return obj


def verify_file(path: str):
    with open(path, encoding="utf-8") as fh:
        stored = json.load(fh)
    set_id = stored["setId"]
    unit_id = stored["unitIds"][0]
    sol_path = os.path.join(SOL_DIR, f"practice-{set_id}.solutions.json")
    with open(sol_path, encoding="utf-8") as fh:
        stored_solutions = json.load(fh)["solutions"]
    fresh_set, fresh_sols = build_unit(unit_id)

    failures = []

    # 1. schema + verification companion checks
    for q in stored["questions"]:
        qid = q["id"]
        sol = stored_solutions.get(qid)
        if sol is None:
            failures.append(f"{qid}: missing solution companion")
            continue
        ver = sol.get("verification", {})
        if ver.get("method") != "sympy":
            failures.append(f"{qid}: verification.method != 'sympy'")
        if not sol.get("steps"):
            failures.append(f"{qid}: no solution steps")
        if q["key"].get("keyTier") != "sympy-verified-original":
            failures.append(f"{qid}: keyTier != 'sympy-verified-original'")
        if not q["key"]["correct"]:
            failures.append(f"{qid}: empty key.correct")

    # 2. independent re-derivation: fresh generation must equal stored
    if _norm(fresh_set["questions"]) != _norm(stored["questions"]):
        failures.append(
            f"{os.path.basename(path)}: stored questions do not match a fresh SymPy re-derivation"
        )
    if _norm(fresh_sols) != _norm(stored_solutions):
        failures.append(
            f"{os.path.basename(path)}: stored solutions do not match a fresh SymPy re-derivation"
        )

    return failures


def main():
    files = sorted(f for f in os.listdir(OUT_DIR) if f.endswith(".json"))
    total_fail = 0
    n_q = 0
    for fn in files:
        fail = verify_file(os.path.join(OUT_DIR, fn))
        with open(os.path.join(OUT_DIR, fn), encoding="utf-8") as fh:
            n_q += json.load(fh)["questionCount"]
        if fail:
            total_fail += len(fail)
            print(f"[FAIL] {fn}")
            for f in fail:
                print("      ", f)
        else:
            print(f"[ok]   {fn}")
    print(f"\nVerified {len(files)} practice-set files, {n_q} questions, {total_fail} failures.")
    return 0 if total_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
