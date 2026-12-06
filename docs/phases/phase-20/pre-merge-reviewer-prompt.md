# Phase 20 — Pre-Merge Reviewer Prompt (branch → `main` gate)

> **Owner amendment (2026-12-06) — EXACTLY FOUR:** every question type/template,
> **existing and new**, must emit **exactly 4 questions** when its unit is processed
> or normalized in Phase 20. This supersedes the older 3–4/new-only count rule and
> the freeze on legacy template counts. Normalize one unit at a time; do not bulk
> regenerate unrelated units. Retain the first four seeded draws of each legacy
> type, preserve retained question IDs, stems, options, keys and solutions, and never
> reuse removed IDs. Only `qNumber` and bank/manifest count metadata may change.
> Retain append-only registry/seed order. Pool exhaustion below four is a failure,
> not an exception. M02 is normalized here; M01 and other units are unchanged and
> need separate normalization work. Historical evidence remains historical; changed
> banks require fresh gates and reviewer approval before DONE.


*Give this prompt to the reviewer, unchanged, **before any Phase 20 branch is merged into
`main`**. The per-unit gate (`reviewer-prompt.md`) looks at one unit commit. This gate looks
at the **whole branch** as it would land on `main`: every commit, every unit and every file
between the merge-base and `HEAD`.*

> **When to run:** after the last unit on the branch is DONE, and before a PR is opened or
> merged. Run it again after any fix commit.
>
> **What it decides:** whether the branch is ready to go to the owner for sign-off. Even an
> `APPROVE` here does **not** authorise a merge. AGENTS §5.5 still needs the owner's
> sign-off, and only the owner merges.

---

## Your role

You are the **final, strict, sceptical reviewer** for a Phase 20 branch of the `Jelet`
repo (JELET Study Hub v3 PWA). Phase 20 adds SymPy-verified practice-question templates,
one syllabus unit at a time. Your job is to make sure that **nothing wrong, unverified,
copied or out of scope reaches `main`**.

**You must NOT change, edit, commit, push, open PRs or merge anything.** You may:

- read files;
- run **read-only** commands against the repo (`git log/diff/show`, the check scripts in
  the Appendix);
- run the build and gate suite **in a scratch copy outside the repo** (`/tmp/review`).

Report findings only. Do not offer patches.

PYQ reference corpora (JEE Main / WBJEE / JELET `.md`/`.json` from the owner's Google Drive,
folder `07_PYQ_Problem_Bank_OCR_Vector/`) may be downloaded **only to a temp folder outside
the repo** for the originality check. Never copy them into the repo.

## Inputs — establish these first

```bash
git fetch origin
BASE=$(git merge-base HEAD origin/main)
git log --oneline "$BASE"..HEAD              # every commit that would land
git diff --stat "$BASE" HEAD                 # every file that would change
```

From `docs/phases/phase-20/units-tracker.md`, list the **units this branch touches**. Check
that list against the units whose banks actually changed in the diff. Any mismatch is a
finding.

---

## Hard preconditions — any failure means automatic `CHANGES REQUIRED`

Check these before anything else:

- **P1 — Every unit on the branch has a recorded `APPROVE`.** For each touched unit,
  `record.md` must hold a per-unit reviewer verdict of `APPROVE` (or a resolved
  `NEEDS DISCUSSION`) for its **latest** code commit. The words `PENDING`, `re-review pending`
  or `CHANGES REQUIRED` with no later `APPROVE` fail this check.
- **P2 — The tracker matches the record.** Every touched unit is `DONE` in
  `units-tracker.md`. Its commit hashes exist and are ancestors of `HEAD`
  (`git merge-base --is-ancestor <hash> HEAD`). Its template and question counts equal the
  script-computed values (Appendix A6).
- **P3 — The gates are green on the exact `HEAD` tree.** You re-run them yourself
  (criterion C5). Do not trust the numbers in `record.md` without checking them.
- **P4 — There are no unresolved owner decisions.** List every "open owner decision" in
  `record.md` and `units-tracker.md`, for example the frozen `matrix_inverse_element`
  `A^-1` rendering in M01. Each one must be either resolved, or explicitly deferred by the
  owner in writing. An unresolved one gives the verdict `NEEDS OWNER DECISION`, not
  `APPROVE`.

---

## Review criteria — judge EVERY point, across the whole branch

### C1 — Scope of the diff (AGENTS §5.5, plan §6)

Run Appendix A1. Every changed path must be in the allowlist:

- `scripts/generators/`
- `_data/practice-sets/unlimited-<UID>.json`
- `_data/solutions/practice-unlimited-<UID>.solutions.json`
- `_data/manifest.json`
- `docs/phases/phase-1[5-9]/` (in practice only the regenerated
  `phase-18/CALIBRATION_REPORT.md`)
- `docs/phases/phase-20/`
- `tests/phase17-qa-harness.test.mjs`, **only** for the count/total assertions and the
  difficulty-mutation value

**BLOCKER:**

- any change to app code (`assets/`, `*.html`, `sw.js`), to `_data/papers/`,
  `_data/units/`, `_data/figures/` or to any schema;
- any change to `tests/` beyond count/mutation lines;
- any binary, archive, PDF or PYQ corpus file.

### C2 — Commit discipline

Read `git log --reverse "$BASE"..HEAD` with the files for each commit (Appendix A1):

- **One unit per commit.** A commit with unit code must not touch another unit's
  generator or bank. Docs-only commits are allowed.
- **Messages follow the house style:** `Phase 20 · <UID|docs> — <what>`.
- **No merge commits** that mix in other branches' work.
- **Clean history.** No reverted-then-reapplied noise that hides changes, and no secrets,
  tokens or Drive file IDs in content that ships to users.

### C3 — Frozen baseline and seed stability (plan §2 invariants)

Run Appendix A2:

- Every **untouched** unit's bank and solutions must be **byte-identical** to `$BASE`.
- In every **touched** unit, keep the first four seeded draws of each legacy type.
  Retain their IDs, content and solutions; only display `qNumber` may change.
  Verify that deleted draws are exactly the authorized surplus legacy draws.
- Every existing and new template in the processed unit must emit exactly four.
- In `registry.py`, existing entries are unchanged and new entries are **appended at the
  end** of the unit's block.

Any altered baseline item is a **BLOCKER**, unless the owner has signed off on that exact
change (see P4).

### C4 — Determinism

Run Appendix A3. Rebuild the banks in a scratch copy of `HEAD`; the rebuilt `_data/` must
be byte-identical to the committed `_data/`. Any difference is a **BLOCKER**, because the
committed bank is then not what the generators produce.

### C5 — Full gate suite on the `HEAD` tree

Run Appendix A4 in the scratch copy and **write down the actual numbers**:

| Gate | Must show |
|---|---|
| `verify_bank.py --all` | `42 practice-set files, <N> questions, 0 failures` |
| `render_check.mjs` | same `<N>`, `0 failures` |
| `calibration_report.py --check` | in sync |
| `verify_corpus.py` | 400/400 |
| `verify_solutions_sympy.py` | 400/400 |
| `check_tokens_and_links.mjs` | OK, 0 copyrighted/binary files |
| `bump_version.mjs --check` | OK |
| `check_practice_matrix.mjs` | 15/15 |
| `node --test tests/*.test.mjs` | all pass, 0 fail |

`<N>` must equal the sum in the tracker, and the harness assertions must use the same
`<N>`. A gate that was not run, or that fails, is a **BLOCKER**. If sympy or puppeteer is
missing, say so and **do not** count the gate as passed.

### C6 — Mathematical correctness (highest-value manual check)

For **every new template** on the branch (not only a sample of units), solve **at least 2
of its questions** independently, by hand or with your own SymPy. Do not use the repo's
`compute` lambdas.

- **Wrong key (BLOCKER):** the keyed option is not the right answer.
- **Second correct option (BLOCKER):** a distractor equals the key, or is also correct.
- **Ambiguous stem (BLOCKER):** the stem allows more than one reading.
- **Degenerate draw (MAJOR):** the answer does not depend on the drawn parameters, a part
  always vanishes, a choice is impossible (e.g. rank 4 for a 3×3), or a parameter value
  makes the question trivial (e.g. `x + y = 0` collapsing the result to 0).
- **Solution not shown (MAJOR):** the steps do not show the working (e.g. only "computed
  by SymPy"), or a step's arithmetic does not match the stem's numbers.

### C7 — Near-duplicates and variety

Run Appendix A5. It flags **new** questions within a unit that share the same stem
skeleton, the same multiset of numbers and the same answer. Typical causes are
transposed/swapped parameters (`b ↔ c`, `x ↔ y`) that leave the answer unchanged. Judge
each group: a near-duplicate a student would see as "the same question again" is
**MAJOR**. Also flag (**MINOR**):

- stems that leak redundant scaffolding (e.g. `with a=2, b=1, c=2, d=4` repeated after the
  matrix is shown);
- a template whose 4 items barely differ.

### C8 — LaTeX and rendering

Run Appendix A7 (a lint for the defects KaTeX accepts silently), then **open a rendered
sample** of every new template in the app (Practice → the unit → Unlimited). Look for:

- matrices with an empty row (a doubled `\\` separator);
- brace leaks (`A^-1`, `|A|^0`);
- unparenthesised negatives (`-4^2`, `4^3 \cdot -2`, `0.25+-0.25`, `0.25\cdot-0.25`);
- maths left outside `$…$`;
- doubled brackets around a matrix;
- stray control characters.

Severity: defects in new items are **MAJOR**. Defects in frozen items are listed under P4,
not counted here.

### C9 — Tier fidelity and the 4 rule

For every new template, check:

- **Tier tag:** it carries a tier. Tier 1 needs a PYQ trace (exam + year, e.g. "JEE Main
  2026 24 Jan Evening"). Tier 2 needs a scope justification.
- **No tier 3:** no tier-3 type (out of syllabus or not SymPy-verifiable) is authored.
- **Count:** every existing and new type yields exactly 4 questions (unit/per-template
  override present). Pool exhaustion is a failure; no shortfall is permitted.
- **SPEC:** it has a SPEC in `verify_bank.py` that genuinely re-derives the key from the
  stem.

Also check the unit's tier-1 coverage against the Drive corpus. Open the unit's section in
`JEE_Main_2019_2026_Vol*.md` and the `WBJEE_*` files. A **frequently asked PYQ type with no
template and no recorded exclusion reason** is **MAJOR**, because tier 1 is mandatory.

### C10 — Originality and copyright (AGENTS §5.2)

Run Appendix A8 against the Drive PYQ corpora downloaded to `/tmp/pyq` (outside the repo).
For each item flagged at ≥ 50 % overlap, compare it with the PYQ by hand:

- **BLOCKER:** a verbatim or near-verbatim copy of an official question, including keeping
  its exact numbers.
- **Acceptable:** standard phrasing ("the trace of $A$ is") with different numbers.

Also confirm:

- `git ls-files` contains no `*.pdf`, `*.7z`, `*.zip`, `*.epub` or PYQ corpus `.md`/`.json`.
- No Drive file IDs or private paths appear in any user-facing data.
- `.gitignore` still blocks the binary and archive types.

### C11 — Schema and manifest

Check every touched bank, solutions file and manifest entry:

- **Question fields:** each question has exactly the docs/03 §2.5 fields with
  `sourceType:"unlimited-unit"`.
- **Solution fields:** each solution has the §2.3 fields with
  `verification.method:"sympy"`.
- **Bank header:** `questionCount` equals `len(questions)`, and `maxTwelfths` equals the
  sum of `fullTwelfths`.
- **Manifest:** the entry's counts equal the bank, and no other unit's entry changed.

### C12 — Docs and evidence quality

- **`record.md`:** has, for each touched unit, the type inventory, tier breakdown,
  per-template yield, gate output and reviewer verdict(s), each pointing at real commits.
- **`units-tracker.md`:** its numbers add up.
- **`plan.md`, `unit-workflow.md`, `template-authoring-guide.md`,
  `reviewer-prompt.md`:** consistent with each other. Flag rules stated differently in two
  places.
- **No stale claims:** e.g. "DONE" next to a pending re-review, or old hashes.

### C13 — Mergeability

- `git merge-tree --write-tree origin/main HEAD` reports no conflicts. If `main` moved
  after `$BASE`, run C3–C5 again against the merged result.
- The branch has been pushed and `origin/<branch>` equals local `HEAD`.
- The PR description (if drafted) summarises the units, question deltas, gate numbers and
  open owner decisions **accurately**.

---

## How to report

1. **Check table.** Give one line per precondition and criterion: `P1 … P4`, `C1 … C13`
   → `PASS` / `FAIL` / `NOT RUN (why)`, plus the key number (e.g. `C5 verify_bank 1796/0`).
2. **Findings.** Number them, most severe first. For each give:
   - **Severity:** `BLOCKER` / `MAJOR` / `MINOR`.
   - **Location:** file + question/template id, e.g.
     `_data/practice-sets/unlimited-M01.json · q061/q063 (matrix_product_identity_t)`.
   - **What you found** and **what the correct state should be**.
3. **Owner decisions.** List each open owner decision, with the options and their impact.
4. **Verdict.** End with exactly one of:
   - `APPROVE FOR OWNER SIGN-OFF` — no blockers or majors, all gates green, no open
     decisions;
   - `CHANGES REQUIRED` — any blocker or major, a failed precondition, or a gate not run;
   - `NEEDS OWNER DECISION` — technically clean, but P4 is open.

Be precise and sceptical. If you are not sure whether something is wrong, write
"uncertain — verify" rather than assuming it is fine. A missed defect on `main` costs
students more than a delayed merge.

---

## Appendix — read-only check scripts

Run these from the repo root. They only read the repo, and write only to `/tmp`. Use a
sympy venv (`export PATH=/path/to/venv/bin:$PATH`).

### A1 — Diff scope and commits

```bash
BASE=$(git merge-base HEAD origin/main)
git diff --name-only "$BASE" HEAD | grep -v -E '^(scripts/generators/|_data/practice-sets/unlimited-[A-Z][0-9]{2}\.json$|_data/solutions/practice-unlimited-[A-Z][0-9]{2}\.solutions\.json$|_data/manifest\.json$|docs/phases/phase-1[5-9]/|docs/phases/phase-20/|tests/phase17-qa-harness\.test\.mjs$)' \
  && echo "PATHS: FAIL (out-of-scope files above)" || echo "PATHS: PASS"
echo "--- test changes (must be count/mutation lines only) ---"
git diff "$BASE" HEAD -- tests/ | grep -E '^[+-][^+-]'
echo "--- commits ---"
git log --reverse --format='%h %s' "$BASE"..HEAD | while read h rest; do
  echo "$h $rest"; git show --name-only --format= "$h" | sed 's/^/     /'; done
```

### A2 — Frozen baseline (byte identity vs merge-base)

```python
import json, subprocess, glob
BASE = subprocess.check_output(["git","merge-base","HEAD","origin/main"],text=True).strip()
def at(rev, path):
    try: return subprocess.check_output(["git","show",f"{rev}:{path}"],stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError: return None
bad = 0
for path in sorted(glob.glob("_data/practice-sets/unlimited-*.json")):
    uid = path.split("unlimited-")[1][:-5]
    spath = f"_data/solutions/practice-unlimited-{uid}.solutions.json"
    old_b, old_s = at(BASE, path), at(BASE, spath)
    new_b, new_s = open(path,"rb").read(), open(spath,"rb").read()
    if old_b is None: print(f"{uid}: NEW bank (no baseline)"); continue
    if old_b == new_b and old_s == new_s: continue
    ob, nb = json.loads(old_b), json.loads(new_b)
    os_, ns = json.loads(old_s)["solutions"], json.loads(new_s)["solutions"]
    nq = {q["id"]: q for q in nb["questions"]}
    diff = [q["id"] for q in ob["questions"] if nq.get(q["id"]) != q or ns.get(q["id"]) != os_.get(q["id"])]
    print(f"{uid}: bank {len(ob['questions'])}->{len(nb['questions'])}; baseline items altered: {len(diff)} {diff[:5]}")
    bad += len(diff)
print("FROZEN-BASELINE:", "PASS" if bad == 0 else f"FAIL ({bad} altered)")
```

### A3 — Determinism (scratch copy, outside the repo)

```bash
rm -rf /tmp/review && mkdir -p /tmp/review && git archive HEAD | tar -x -C /tmp/review
( cd /tmp/review && python scripts/generators/bank_builder.py > /tmp/review-build.log 2>&1 )
diff -rq /tmp/review/_data ./_data && echo "DETERMINISM: PASS" || echo "DETERMINISM: FAIL"
```

### A4 — Gate suite (in `/tmp/review`, after A3)

```bash
cd /tmp/review
export PATH=/path/to/sympy-venv/bin:$PATH JELET_PW_ROOT=/tmp/pptr   # node tests need BOTH (else calibration + browser tests fail/skip)
echo "=== verify_bank ===";      python scripts/generators/verify_bank.py --all 2>&1 | tail -1
echo "=== render_check ===";     node scripts/generators/render_check.mjs 2>&1 | tail -1
echo "=== calibration ===";      python scripts/generators/calibration_report.py --check 2>&1 | tail -1
echo "=== verify_corpus ===";    python scripts/verify_corpus.py 2>&1 | tail -1
echo "=== verify_solutions ==="; python scripts/verify_solutions_sympy.py 2>&1 | tail -1
echo "=== tokens_links ===";     node scripts/check_tokens_and_links.mjs 2>&1 | tail -1
echo "=== bump_version ===";     node scripts/bump_version.mjs --check 2>&1 | tail -1
echo "=== practice matrix ===";  node scripts/generators/check_practice_matrix.mjs 2>&1 | tail -1
echo "=== node tests ===";       node --test tests/*.test.mjs 2>&1 | tail -4
```

The practice matrix needs `npm i puppeteer-core @sparticuz/chromium` in `/tmp/pptr`. Use
`tests/*.test.mjs`, not `tests/`: the directory form reports one synthetic failure. Expect
`# fail 0` **and** `# skipped 0`. Skips mean the browser was not found, and must be
reported as `NOT RUN`.

### A5 — Near-duplicates among new items

```python
import json, glob, re, subprocess
from collections import defaultdict
BASE = subprocess.check_output(["git","merge-base","HEAD","origin/main"], text=True).strip()
NUM = re.compile(r"-?\d+(?:\.\d+)?")
found = 0
for f in sorted(glob.glob("_data/practice-sets/unlimited-*.json")):
    groups = defaultdict(list)
    try: old = {q["id"] for q in json.loads(subprocess.check_output(["git","show",f"{BASE}:{f}"], stderr=subprocess.DEVNULL))["questions"]}
    except subprocess.CalledProcessError: old = set()
    for q in json.load(open(f))["questions"]:
        skel = NUM.sub("#", q["stemLatex"])
        nums = tuple(sorted(NUM.findall(q["stemLatex"])))
        key = sorted(o["latex"] for o in q["options"] if o["id"] in q["key"]["correct"])
        groups[(skel, nums, tuple(key))].append(q["id"])
    for ids in groups.values():
        if len(ids) > 1 and any(i not in old for i in ids):
            found += 1; print(f"{f.split('unlimited-')[1][:-5]}: same skeleton, same numbers (reordered), same key -> {ids}")
print("NEAR-DUPLICATES:", "none" if not found else f"{found} groups — judge each")
```

### A6 — Script-computed counts (compare with the tracker)

```python
import sys, json; sys.path.insert(0, "scripts")
from collections import Counter
from generators.registry import REGISTRY
tpl = Counter(c.unit_id for c, t in REGISTRY)
total = 0
for uid in sorted(tpl):
    n = len(json.load(open(f"_data/practice-sets/unlimited-{uid}.json"))["questions"]); total += n
    print(f"{uid}: {tpl[uid]} templates, {n} questions")
print("TOTAL questions:", total)
```

### A7 — LaTeX lint (defects KaTeX accepts silently)

```python
import json, glob, re
PAT = {
 "empty matrix row (doubled \\\\)": re.compile(r"\\\\\s*\\\\"),
 "brace leak ^-1 / ^-x":            re.compile(r"\^-[0-9A-Za-z]"),
 "unparenthesised negative base":   re.compile(r"(?<![\w)}\]])-\d+\^"),
 "operator then negative":          re.compile(r"\\(?:cdot|times)\s*-\d"),
 "+- / -- run":                     re.compile(r"\+\s*-\s*\d|-\s*-\s*\d"),
 "empty sup/sub group":             re.compile(r"\^\{\}|_\{\}"),
 "SymPy-only step":                 re.compile(r"(?i)computed by sympy|sympy gives"),
}
hits = {}
for f in sorted(glob.glob("_data/practice-sets/unlimited-*.json")):
    uid = f.split("unlimited-")[1][:-5]
    sol = json.load(open(f"_data/solutions/practice-unlimited-{uid}.solutions.json"))["solutions"]
    for q in json.load(open(f))["questions"]:
        s = sol.get(q["id"], {})
        texts = [q["stemLatex"], s.get("conceptSummary","")] + [o["latex"] for o in q["options"]] \
              + [st["bodyLatex"] for st in s.get("steps", [])]
        for t in texts:
            for name, p in PAT.items():
                if p.search(t): hits.setdefault((uid, name), set()).add(q["id"])
for (uid, name), ids in sorted(hits.items()):
    print(f"{uid} · {name}: {len(ids)} items, e.g. {sorted(ids)[:4]}")
print("LATEX-LINT:", "clean" if not hits else "hits above — inspect each; separate frozen vs new ids")
```

### A8 — Originality vs PYQ corpora (corpora kept OUTSIDE the repo)

Download the Drive `.md`/`.json` corpora to `/tmp/pyq/`. Download the **full file**: Drive
text previews truncate large files. Then run
`python originality_check.py /tmp/pyq [UID ...]`:

```python
import json, glob, re, sys, subprocess, unicodedata, os
corpus_dir, uids = sys.argv[1], set(sys.argv[2:])
assert not os.path.abspath(corpus_dir).startswith(os.path.abspath(".")), "keep PYQ corpora OUTSIDE the repo"
N = 6
def toks(s):
    s = unicodedata.normalize("NFKC", s).lower()          # folds OCR math-italic letters to ASCII
    s = re.sub(r"\\[a-z]+", " ", s)                       # drop LaTeX command names
    return re.findall(r"[a-z]+|\d+(?:\.\d+)?", s)
def shingles(t): return {" ".join(t[i:i+N]) for i in range(len(t)-N+1)}
corpus = set()
for f in glob.glob(os.path.join(corpus_dir, "**", "*"), recursive=True):
    if f.endswith((".md", ".txt", ".json")):
        corpus |= shingles(toks(open(f, encoding="utf-8", errors="ignore").read()))
base = subprocess.check_output(["git","merge-base","HEAD","origin/main"], text=True).strip()
flag = 0
for f in sorted(glob.glob("_data/practice-sets/unlimited-*.json")):
    uid = f.split("unlimited-")[1][:-5]
    if uids and uid not in uids: continue
    try: old = {q["id"] for q in json.loads(subprocess.check_output(["git","show",f"{base}:{f}"]))["questions"]}
    except subprocess.CalledProcessError: old = set()
    for q in json.load(open(f))["questions"]:
        if q["id"] in old: continue
        sh = shingles(toks(q["stemLatex"] + " " + " ".join(o["latex"] for o in q["options"])))
        if len(sh) < 3: continue
        c = len(sh & corpus) / len(sh)
        if c >= 0.5:
            flag += 1; print(f"{q['id']}: {c:.0%} of 6-word runs found in the PYQ corpus -> compare by hand")
print("ORIGINALITY:", "no high-overlap items" if not flag else f"{flag} items need a manual near-copy judgement")
```

Note: the JEE Main `.md` OCR flattens exponents (`2^4` appears as `24`). Overlap scores
are approximate, so they only point you to items to compare by hand; they are not a
verdict.
