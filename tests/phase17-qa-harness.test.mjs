/**
 * phase17-qa-harness.test.mjs — Phase 17 Automated QA Harness for Generated Questions
 * -----------------------------------------------------------------------------
 * Verifies the Phase 17 QA harness that proves every Phase 15 unlimited-unit
 * bank is safe to ship at scale:
 *
 *   1. `scripts/generators/verify_bank.py --all` exits 0 with per-unit pass
 *      counts (SymPy re-derivation, schema lint, de-dupe, variety, figures).
 *   2. `scripts/generators/render_check.mjs` exits 0 — every stem/option/
 *      solution LaTeX parses through the vendored KaTeX with throwOnError.
 *   3. BEHAVIORAL negative tests: the harness actually catches mutated banks
 *      (wrong key, duplicate stem/pair, bad schema, undeclared difficulty,
 *      raw <img>/examgoal links, missing solution, bad figure ref).
 *
 * The Python gates need `sympy`. The test locates a sympy-capable interpreter
 * (system `python3`, then common venv paths) and gracefully skips the Python
 * assertions when none is available — the Node render gate always runs.
 */

import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import { spawnSync } from "node:child_process";

const ROOT = process.cwd();

/* ------------------------------------------------------------------ *
 * Interpreter discovery
 * ------------------------------------------------------------------ */
function findSympyPython() {
  const candidates = [
    process.env.JELET_PYTHON,
    "python3",
    "/tmp/pyq_work/venv/bin/python",
  ].filter(Boolean);
  for (const cmd of candidates) {
    const r = spawnSync(cmd, ["-c", "import sympy"], { encoding: "utf8" });
    if (r.status === 0) return cmd;
  }
  return null;
}

const PY = findSympyPython();
const HAS_PY = PY !== null;

/* ------------------------------------------------------------------ *
 * 1 + 2. Gate tests
 * ------------------------------------------------------------------ */
test("render_check.mjs parses every bank LaTeX through KaTeX (0 failures)", () => {
  const r = spawnSync("node", ["scripts/generators/render_check.mjs"], {
    cwd: ROOT,
    encoding: "utf8",
  });
  assert.equal(r.status, 0, `render_check failed:\n${r.stdout}\n${r.stderr}`);
  assert.match(r.stdout, /Render-checked 42 practice-set files, 1684 questions, 0 failures/);
  assert.match(r.stdout, /\[ok\]   unlimited-M01\.json/);
});

test("verify_bank.py --all exits 0 with per-unit pass counts", { skip: !HAS_PY }, () => {
  const r = spawnSync(PY, ["scripts/generators/verify_bank.py", "--all"], {
    cwd: ROOT,
    encoding: "utf8",
  });
  assert.equal(r.status, 0, `verify_bank failed:\n${r.stdout}\n${r.stderr}`);
  assert.match(r.stdout, /Verified 42 practice-set files, 1684 questions, 0 failures/);
  assert.match(r.stdout, /Per-unit pass counts:/);
  assert.match(r.stdout, /unlimited-E08\s+44 questions\s+ok/);
  assert.match(r.stdout, /unlimited-M01\s+40 questions\s+ok/);
  assert.match(r.stdout, /\[ok\]   orphan SVGs: 0/);
});

/* ------------------------------------------------------------------ *
 * 3. Behavioral negative tests (mutation → must be caught)
 * ------------------------------------------------------------------ */
const MUTATIONS = [
  ["wrong Cat-I key", (d) => {
    const q = d.questions[0];
    q.key.correct = [q.options[1].id];
  }],
  ["duplicate stem", (d) => {
    d.questions[1].stemLatex = d.questions[0].stemLatex;
  }],
  ["unbalanced $", (d) => {
    d.questions[0].stemLatex += "$";
  }],
  ["missing tags field", (d) => {
    delete d.questions[0].tags;
  }],
  ["extra question field", (d) => {
    d.questions[0].bogus = 1;
  }],
  ["undeclared difficulty", (d) => {
    d.questions[0].difficulty = "hard"; // M01 declares only easy/medium
  }],
  ["bad qNumber sequence", (d) => {
    d.questions[2].qNumber = 99;
  }],
  ["wrong option id", (d) => {
    d.questions[0].options[0].id = "Z";
  }],
  ["normalized duplicate pair", (d) => {
    const q0 = d.questions[0];
    const q1 = d.questions[1];
    q1.stemLatex = q0.stemLatex.replace(/ /g, "  ");
    q1.options = q0.options.map((o) => ({ ...o }));
  }],
  ["raw <img> link", (d) => {
    d.questions[0].stemLatex += " see <img src=x>";
  }],
  ["examgoal link", (d) => {
    d.questions[0].stemLatex += " (examgoal.in)";
  }],
  ["wrong fullTwelfths", (d) => {
    d.questions[0].fullTwelfths = 10;
  }],
  ["missing solution", (d, s) => {
    delete s.solutions[Object.keys(s.solutions)[0]];
  }],
  ["wrong keyTier", (d) => {
    d.questions[0].key.keyTier = "human-verified";
  }],
];

for (const [label, mutate] of MUTATIONS) {
  test(`verify_bank catches: ${label}`, { skip: !HAS_PY }, () => {
    // load a real bank as the mutation base
    const setDoc = JSON.parse(
      fs.readFileSync(path.join(ROOT, "_data/practice-sets/unlimited-M01.json"), "utf8")
    );
    const solDoc = JSON.parse(
      fs.readFileSync(
        path.join(ROOT, "_data/solutions/practice-unlimited-M01.solutions.json"),
        "utf8"
      )
    );
    mutate(setDoc, solDoc);

    // write mutated copies to a temp dir and point verify_file at them
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "phase17-"));
    const setPath = path.join(tmp, "unlimited-M01.json");
    const solPath = path.join(tmp, "practice-unlimited-M01.solutions.json");
    fs.writeFileSync(setPath, JSON.stringify(setDoc));
    fs.writeFileSync(solPath, JSON.stringify(solDoc));

    // run verify_file in-process via a small python driver
    const driver = `
import sys, json
sys.path.insert(0, "scripts")
import generators.verify_bank as vb
vb.OUT_DIR = sys.argv[1]
vb.SOL_DIR = sys.argv[1]
fails = vb.verify_file(sys.argv[2])
print(json.dumps(fails))
`;
    const r = spawnSync(PY, ["-c", driver, tmp, setPath], { cwd: ROOT, encoding: "utf8" });
    assert.equal(r.status, 0, `driver crashed:\n${r.stdout}\n${r.stderr}`);
    const fails = JSON.parse(r.stdout.trim());
    assert.ok(fails.length > 0, `expected the harness to catch "${label}" but it passed`);
    fs.rmSync(tmp, { recursive: true, force: true });
  });
}

test("render_check catches broken LaTeX", () => {
  // The vendored KaTeX must throw on malformed math — prove the gate's primitive.
  const r = spawnSync(
    "node",
    ["--input-type=module", "-e", `
      const katex = (await import('${path.join(ROOT, "assets/vendor/katex/katex.mjs").replace(/\\/g, "/")}')).default;
      try { katex.renderToString('\\\\frac{1}{', { throwOnError: true, strict: false }); console.log('NO_ERROR'); }
      catch (e) { console.log('THREW'); }
    `],
    { encoding: "utf8" }
  );
  assert.equal(r.status, 0, r.stderr);
  assert.match(r.stdout, /THREW/);
});
