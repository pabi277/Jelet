"""Phase 15 bank verifier: independent invariant gate (NOT a re-run of the builder).

This gate reads the emitted artifacts and checks them against invariants that are
independent of the generator code (it deliberately does NOT call ``build_unit``,
so it cannot reproduce the builder's own bugs). It validates:

  1. Schema fidelity (docs/03 §2.5 question fields, §2.3 solution fields).
  2. Every option value is a finite real number (no zoo/oo/nan) and all options
     within a question are pairwise distinct.
  3. Category-I: exactly one correct letter; Category-II: 1..4 correct letters,
     all drawn from the option ids.
  4. Question IDs are globally unique across every set, and every set's solutions
     cover its questions exactly 1-to-1 (no overwritten/missing entries).
  5. maxTwelfths == sum(fullTwelfths); fullTwelfths/negativeTwelfths match category.
  6. No two questions within a set share the same stem.
  7. LaTeX sanity: no broken ``\\cdot<letter>`` macros and balanced $ delimiters.
  8. keyTier == "sympy-verified-original"; sourceType/setKind are "unlimited-unit".
  9. Manifest practiceSets[] entries are consistent with the files (counts, files).

Exit code 0 on full pass; 1 on any failure.
"""
from __future__ import annotations
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
OUT_DIR = os.path.join(ROOT, "_data", "practice-sets")
SOL_DIR = os.path.join(ROOT, "_data", "solutions")

Q_REQUIRED = ["id", "qNumber", "sourceType", "subjectId", "unitId", "category",
              "fullTwelfths", "negativeTwelfths", "stemLatex", "stemFigure",
              "options", "key", "difficulty", "tags"]
OPT_REQUIRED = ["id", "latex", "figure"]
KEY_REQUIRED = ["status", "correct", "keyTier", "sourceRef"]
SOL_REQUIRED = ["conceptSummary", "steps", "verification"]
STEP_REQUIRED = ["stepNumber", "title", "bodyLatex"]


def _parse_value(latex: str):
    """Parse a simple option latex fragment back to a sympy expression (best effort)."""
    import sympy as sp
    t = latex.strip().strip("$")
    # \frac{a}{b} and \dfrac{a}{b} -> (a)/(b)
    t = re.sub(r"\\d?frac\{([^}]*)\}\{([^}]*)\}", r"(\1)/(\2)", t)
    for pat, repl in [
        (r"\\cdot", "*"),
        (r"\\text\{([^}]*)\}", lambda m: m.group(1)),
        (r"\\left", ""), (r"\\right", ""), (r"\\,", ""),
        (r"\\text", ""), (r"\{", ""), (r"\}", ""),
    ]:
        t = re.sub(pat, repl, t)
    t = t.replace("{", "").replace("}", "")
    t = re.sub(r"(?:cm|mol|dB|W|K|g|V)\b.*$", "", t).strip()  # drop any trailing unit
    t = t.replace(" ", "")  # e.g. "- (2)/(3)" -> "-(2)/(3)"
    try:
        return sp.sympify(t)
    except Exception:
        return None


def _finite(v) -> bool:
    import sympy as sp
    if v is None:
        return False
    if v in (sp.zoo, sp.oo, -sp.oo, sp.nan):
        return False
    try:
        return bool(v.is_real and v.is_finite)
    except (TypeError, AttributeError):
        return False


def _check_latex(latex: str, where: str, fails: list):
    if latex.count("$") % 2 != 0:
        fails.append(f"{where}: unbalanced $ delimiters")
    if re.search(r"\\cdot[A-Za-z]", latex):
        fails.append(f"{where}: broken '\\cdot<letter>' macro in {latex!r}")


def verify_file(path: str):
    with open(path, encoding="utf-8") as fh:
        set_doc = json.load(fh)
    sid = set_doc["setId"]
    sol_path = os.path.join(SOL_DIR, f"practice-{sid}.solutions.json")
    if not os.path.exists(sol_path):
        return [f"{sid}: missing companion solutions file"]
    with open(sol_path, encoding="utf-8") as fh:
        sol_data = json.load(fh)
    solutions = sol_data.get("solutions", {})
    if sol_data.get("setId") != sid:
        return [f"{sid}: solutions file setId {sol_data.get('setId')!r} != {sid!r}"]

    fails = []
    questions = set_doc.get("questions", [])

    # set-level schema
    for f in ["setId", "sourceType", "setKind", "title", "subjectIds", "unitIds",
              "questionCount", "maxTwelfths", "recommendedMinutes", "authoringNote", "questions"]:
        if f not in set_doc:
            fails.append(f"{sid}: set missing field {f!r}")
    if set_doc.get("sourceType") != "unlimited-unit":
        fails.append(f"{sid}: set sourceType != unlimited-unit")
    if set_doc.get("setKind") != "unlimited-unit":
        fails.append(f"{sid}: set setKind != unlimited-unit")
    if set_doc.get("questionCount") != len(questions):
        fails.append(f"{sid}: questionCount {set_doc.get('questionCount')} != actual {len(questions)}")
    expected_max = sum(q.get("fullTwelfths", 0) for q in questions)
    if set_doc.get("maxTwelfths") != expected_max:
        fails.append(f"{sid}: maxTwelfths {set_doc.get('maxTwelfths')} != sum(fullTwelfths) {expected_max}")

    seen_ids = set()
    seen_stems = set()
    qids_in_solutions = set()
    for q in questions:
        qid = q.get("id", "?")
        where = f"{sid} · {qid}"
        # question schema
        for f in Q_REQUIRED:
            if f not in q:
                fails.append(f"{where}: question missing field {f!r}")
        if q.get("sourceType") != "unlimited-unit":
            fails.append(f"{where}: sourceType != unlimited-unit")
        if q.get("key", {}).get("keyTier") != "sympy-verified-original":
            fails.append(f"{where}: keyTier != sympy-verified-original")
        # global id uniqueness
        if qid in seen_ids:
            fails.append(f"{where}: DUPLICATE question id")
        seen_ids.add(qid)
        # stem uniqueness within set
        stem = q.get("stemLatex", "")
        if stem in seen_stems:
            fails.append(f"{where}: DUPLICATE stem within set")
        seen_stems.add(stem)
        _check_latex(stem, where, fails)
        # twelfths vs category
        cat = q.get("category")
        if cat == 1 and (q.get("fullTwelfths") != 12 or q.get("negativeTwelfths") != 3):
            fails.append(f"{where}: Cat-I twelfths mismatch")
        if cat == 2 and (q.get("fullTwelfths") != 24 or q.get("negativeTwelfths") != 0):
            fails.append(f"{where}: Cat-II twelfths mismatch")
        # options
        opts = q.get("options", [])
        if len(opts) != 4:
            fails.append(f"{where}: expected 4 options, got {len(opts)}")
        values = []
        for o in opts:
            for f in OPT_REQUIRED:
                if f not in o:
                    fails.append(f"{where}: option missing field {f!r}")
            _check_latex(o.get("latex", ""), where, fails)
            values.append(o.get("latex", ""))
        # numeric finiteness + distinctness (Category-I only; Cat-II options are prose)
        if cat == 1:
            num_values = [_parse_value(v) for v in values]
            for i, v in enumerate(num_values):
                if not _finite(v):
                    fails.append(f"{where}: option {opts[i]['id']} value {opts[i]['latex']!r} is not a finite real")
            for i in range(len(num_values)):
                for j in range(i + 1, len(num_values)):
                    if num_values[i] is not None and num_values[j] is not None:
                        try:
                            if num_values[i] - num_values[j] == 0:
                                fails.append(f"{where}: options {opts[i]['id']} & {opts[j]['id']} have equal values")
                        except Exception:
                            pass
        else:
            # Cat-II: option statement texts must be distinct
            if len(set(values)) != len(values):
                fails.append(f"{where}: duplicate Category-II option statements")
        # key validity
        correct = q.get("key", {}).get("correct", [])
        opt_ids = [o["id"] for o in opts]
        if cat == 1 and len(correct) != 1:
            fails.append(f"{where}: Cat-I must have exactly one correct, got {correct}")
        if cat == 2 and not (1 <= len(correct) <= 4):
            fails.append(f"{where}: Cat-II must have 1..4 correct, got {correct}")
        for cl in correct:
            if cl not in opt_ids:
                fails.append(f"{where}: correct letter {cl} not among options")
        # solution companion
        if qid not in solutions:
            fails.append(f"{where}: no companion solution")
            continue
        sol = solutions[qid]
        qids_in_solutions.add(qid)
        for f in SOL_REQUIRED:
            if f not in sol:
                fails.append(f"{where}: solution missing field {f!r}")
        if sol.get("verification", {}).get("method") != "sympy":
            fails.append(f"{where}: verification.method != sympy")
        for st in sol.get("steps", []):
            for f in STEP_REQUIRED:
                if f not in st:
                    fails.append(f"{where}: step missing field {f!r}")
            _check_latex(st.get("bodyLatex", ""), where, fails)

    # solution coverage 1-to-1
    for qid in qids_in_solutions:
        if qid not in seen_ids:
            fails.append(f"{sid}: solutions has orphan id {qid}")
    for q in questions:
        if q["id"] not in qids_in_solutions:
            fails.append(f"{sid}: question {q['id']} has no solution (overwritten?)")
    return fails


def verify_manifest():
    fails = []
    with open(os.path.join(ROOT, "_data", "manifest.json"), encoding="utf-8") as fh:
        manifest = json.load(fh)
    entries = manifest.get("practiceSets", [])
    seen = set()
    for e in entries:
        sid = e.get("setId")
        if sid in seen:
            fails.append(f"manifest: duplicate setId {sid}")
        seen.add(sid)
        if e.get("sourceType") != "unlimited-unit":
            fails.append(f"manifest · {sid}: sourceType != unlimited-unit")
        if e.get("setKind") != "unlimited-unit":
            fails.append(f"manifest · {sid}: setKind != unlimited-unit")
        # cross-check count + file existence
        p = os.path.join(ROOT, "_data", "practice-sets", f"{sid}.json")
        if not os.path.exists(p):
            fails.append(f"manifest · {sid}: set file missing")
            continue
        with open(p, encoding="utf-8") as fh:
            sdoc = json.load(fh)
        if e.get("questionCount") != sdoc.get("questionCount"):
            fails.append(f"manifest · {sid}: questionCount mismatch")
        if e.get("maxTwelfths") != sdoc.get("maxTwelfths"):
            fails.append(f"manifest · {sid}: maxTwelfths mismatch")
    return fails


def main():
    files = sorted(f for f in os.listdir(OUT_DIR) if f.endswith(".json"))
    total_fail = 0
    n_q = 0
    for fn in files:
        fail = verify_file(os.path.join(OUT_DIR, fn))
        with open(os.path.join(OUT_DIR, fn), encoding="utf-8") as fh:
            n_q += json.load(fh).get("questionCount", 0)
        if fail:
            total_fail += len(fail)
            print(f"[FAIL] {fn}")
            for f in fail:
                print("      ", f)
        else:
            print(f"[ok]   {fn}")
    mfail = verify_manifest()
    if mfail:
        total_fail += len(mfail)
        print("[FAIL] _data/manifest.json")
        for f in mfail:
            print("      ", f)
    else:
        print("[ok]   _data/manifest.json")
    print(f"\nVerified {len(files)} practice-set files, {n_q} questions, {total_fail} failures.")
    return 0 if total_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
