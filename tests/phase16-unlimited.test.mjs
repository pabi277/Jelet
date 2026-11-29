/**
 * phase16-unlimited.test.mjs — Phase 16 "Unlimited Unit Practice (∞)" Card
 * ----------------------------------------------------------------------------
 * Verifies the Phase 16 integration in `assets/js/views/practice.js`,
 * `assets/js/core/stats.js`, and `assets/js/core/ai-twist.js`:
 *   1. The "Unlimited Unit Practice (∞)" card renders with unit + batch +
 *      mode (Standard / WBJEE-JEE Twist / Mixed) selectors and a BYOK AI-Twist
 *      toggle, all token-styled (no hardcoded hex).
 *   2. The twist engine reseeds a seeded PRNG for a genuinely different draw
 *      (NOT a no-op array rotation) and never touches `key.correct` /
 *      `sourceType` (Ground-Truth Lock). Mixed honors the selected unit.
 *   3. `createSession()` accepts and persists the `aiTwist` flag.
 *   4. The AI-Twist helper is ground-locked, governance-gated, and returns null
 *      on failure (graceful fallback to the original stem).
 *   5. The service worker precaches `ai-twist.js` + the practice-set packs.
 *   6. BEHAVIORAL: execute `cleanRephrase`, `isAiTwistAvailable`, `rephraseStem`,
 *      and the seeded twist sampling to confirm the fixes from the Phase 16
 *      review (docs/phases/phase-16/record.md).
 */

import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";

const ROOT = process.cwd();
const read = (rel) => fs.readFileSync(path.join(ROOT, rel), "utf8");

// Import the real modules for behavioral tests.
const aiTwist = await import(
  pathToFileURL(path.join(ROOT, "assets/js/core/ai-twist.js")).href
);
const { samplePracticeQuestions } = await import(
  pathToFileURL(path.join(ROOT, "assets/js/core/stats.js")).href
);
const practiceSelect = await import(
  pathToFileURL(path.join(ROOT, "assets/js/core/practice-select.js")).href
);

/** mulberry32 — same seeded PRNG practice.js uses for the Twist variant. */
function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

test("16A: practice.js renders the Unlimited Unit Practice (∞) card with unit/batch/mode/AI-Twist controls", () => {
  const src = read("assets/js/views/practice.js");

  assert.ok(src.includes('Unlimited Unit Practice (∞)'), "∞ card title present");
  assert.ok(src.includes('id="unlimitedUnitSel"'), "unit selector present");
  assert.ok(src.includes('id="unlimitedBatchSel"'), "batch selector present");
  assert.ok(src.includes('id="unlimitedModeToggle"'), "mode selector present");
  assert.ok(src.includes('data-mode="standard"'), "Standard mode option");
  assert.ok(src.includes('data-mode="twist"'), "WBJEE-JEE Twist mode option");
  assert.ok(src.includes('data-mode="mixed"'), "Mixed mode option");
  assert.ok(src.includes('id="unlimitedAiTwistChk"'), "AI-Twist toggle present");
  assert.ok(src.includes('id="launchUnlimitedBtn"'), "launch button present");
  assert.ok(src.includes('kind: "unlimited"'), "session kind is 'unlimited'");
  assert.ok(src.includes('sourceType === "unlimited-unit"'), "filters to unlimited-unit packs");
});

test("16A: ∞ card mode toggle is a keyboard-compliant radiogroup (a11y)", () => {
  const src = read("assets/js/views/practice.js");
  const toggle = src.slice(
    src.indexOf('id="unlimitedModeToggle"'),
    src.indexOf('id="unlimitedModeToggle"') + 900
  );
  assert.ok(toggle.includes('role="radiogroup"'), "toggle is a radiogroup");
  assert.ok(toggle.includes('role="radio"'), "each option is a radio");
  assert.ok(toggle.includes("aria-checked="), "each option exposes aria-checked");
});

test("16A: ∞ card is phone-first and uses tokens only (no hardcoded hex colors)", () => {
  const src = read("assets/js/views/practice.js");
  // Extract the ∞ card template block.
  const block = src.slice(
    src.indexOf("Unlimited Unit Practice (∞)"),
    src.indexOf("launchUnlimitedBtn")
  );
  const hex = block.match(/#[0-9A-Fa-f]{3,8}\b/g);
  assert.equal(hex, null, "no hardcoded hex colors inside the ∞ card");
});

test("16B: twist uses a weighted, seeded draw (genuine), not a no-op array rotation", () => {
  const src = read("assets/js/views/practice.js");
  const launchFn = src.slice(
    src.indexOf("async function launchUnlimitedPractice()"),
    src.indexOf("async function launchUnlimitedPractice()") + 2600
  );
  // The Twist variant draws via a weighted, seeded sample — the fix for the
  // order-independent no-op. It weights Category-II / hard items higher.
  assert.ok(launchFn.includes("mulberry32"), "twist uses a seeded PRNG");
  assert.ok(launchFn.includes("twistWeight"), "twist weights questions by difficulty");
  assert.ok(launchFn.includes("weightedSampleNoReplace"), "twist uses weighted sampling");
  assert.ok(!launchFn.includes("pool.slice(offset)"), "no no-op array rotation");
  // Ground-Truth Lock: never rewrite key/sourceType/correct in the launch path.
  assert.ok(!/\.key\s*=/.test(launchFn), "launch path never rewrites .key");
  assert.ok(!/\.sourceType\s*=/.test(launchFn), "launch path never rewrites .sourceType");
  assert.ok(!/\.correct\s*=/.test(launchFn), "launch path never rewrites .correct");
});

test("16B: Mixed honors the selected unit via getUnlimitedPool (UI state matches title)", () => {
  const src = read("assets/js/views/practice.js");
  assert.ok(src.includes("function getUnlimitedPool"), "dedicated pool helper exists");
  assert.ok(src.includes("getUnlimitedPool(unlimitedUnit)"), "launch scopes to the selected unit");
  // Mixed no longer force-combines ALL packs regardless of unit selection.
  assert.ok(
    !src.includes('unlimitedMode === "mixed" || unlimitedUnit === "ALL"'),
    "mixed no longer ignores the selected unit"
  );
  // Mixed draws via a stratified, seeded sample (difficulty round-robin), not a
  // uniform whole-bank mix.
  assert.ok(src.includes("stratifiedSample"), "stratified sampling helper used");
  assert.ok(src.includes("stratifiedSample(pool, unlimitedBatch, rng)"), "Mixed uses stratified sampling");
  assert.ok(
    src.includes('from "../core/practice-select.js"'),
    "selection helpers imported from practice-select.js"
  );
});

test("16B: launch button count reflects the active filtered pool, not the grand total", () => {
  const src = read("assets/js/views/practice.js");
  assert.ok(src.includes("activeUnlimitedCount"), "active pool count computed");
  assert.ok(src.includes("Math.min(unlimitedBatch, activeUnlimitedCount)"), "button count uses active pool");
});

test("16B: curated-practice and unlimited-unit are kept separate in source chips", () => {
  const src = read("assets/js/views/practice.js");
  assert.ok(src.includes("curatedPracticeQs"), "curated pool separated");
  assert.ok(src.includes("unlimitedPracticeQs"), "unlimited pool separated");
  // "Extra Practice Question Sets" card lists only curated packs.
  const setsCard = src.slice(
    src.indexOf("Extra Practice Question Sets"),
    src.indexOf("Extra Practice Question Sets") + 1400
  );
  assert.ok(setsCard.includes("curatedSets"), "sets card uses curatedSets only");
  assert.ok(!setsCard.includes("unlimitedSets.length\n                ?"), "sets card does not conflated with unlimited");
});

test("16C: createSession accepts and persists the aiTwist flag", () => {
  const src = read("assets/js/core/stats.js");
  assert.ok(src.includes("aiTwist = false"), "createSession has aiTwist param");
  assert.ok(src.includes("aiTwist: Boolean(aiTwist)"), "session object persists aiTwist");
});

test("16C: ai-twist.js is governance-gated, ground-locked, and fails gracefully", () => {
  const src = read("assets/js/core/ai-twist.js");
  assert.ok(src.includes("buildGroundTruthSystemPrompt"), "uses ground-truth system prompt");
  assert.ok(src.includes("sendGovernedAiRequest"), "uses the governed AI request");
  assert.ok(src.includes("readAiVault"), "reads the BYOK vault");
  // Governance gate: unlocked key + welcome version.
  assert.ok(src.includes("vault.keyLocked"), "rejects a locked key");
  assert.ok(src.includes("WELCOME_VERSION"), "checks the welcome version");
  // Display-only + fallback guarantees.
  assert.ok(src.includes("return null"), "returns null on failure (fallback)");
  assert.ok(src.includes("display-only"), "documented as display-only");
  assert.ok(!/\.key\s*=/.test(src), "never rewrites .key");
  assert.ok(!/\.sourceType\s*=/.test(src), "never rewrites .sourceType");
});

test("16C: practice.js wires the AI-Twist rephrase with governance, abort, and fallback", () => {
  const src = read("assets/js/views/practice.js");
  assert.ok(
    src.includes('import { rephraseStem, isAiTwistAvailable, isAiTwistAutoSend } from "../core/ai-twist.js"'),
    "runner imports rephraseStem + isAiTwistAvailable + isAiTwistAutoSend"
  );
  assert.ok(src.includes("ensureRephrase"), "runner schedules the rephrase");
  assert.ok(src.includes("refreshRephraseDisplay"), "runner refreshes the stem display");
  // Independent-mode solution preloading is stopped.
  assert.ok(src.includes("isSessionAssisted"), "solution preload gated on assisted mode");
  assert.ok(src.includes("AbortController"), "rephrase uses an AbortController signal");
  assert.ok(src.includes("AI Twist unavailable"), "fallback toast on null rephrase");
  assert.ok(src.includes("isAiTwistAvailable()"), "AI Twist gated on availability");
  // Finding #6: aborted requests must not cache as permanent failure.
  assert.ok(src.includes("signal.aborted"), "aborted requests skipped (no permanent-failure cache)");
  assert.ok(src.includes("isAiTwistAutoSend()"), "AI Twist honors prompt-preview-before-send gate");
  // The auto-send gate itself keys off vault.previewPrompt in ai-twist.js.
  const twistSrc = read("assets/js/core/ai-twist.js");
  assert.ok(twistSrc.includes("vault.previewPrompt"), "auto-send gate checks previewPrompt");
});

test("16: sw.js precaches ai-twist.js and the practice-set packs (dataFile + solutionsFile)", () => {
  const sw = read("sw.js");
  assert.ok(sw.includes("./assets/js/core/ai-twist.js"), "service worker precaches ai-twist.js");
  assert.ok(sw.includes("manifest.practiceSets"), "precaches practice-set manifest entries");
  assert.ok(sw.includes("s.dataFile"), "precaches practice-set dataFile");
  assert.ok(sw.includes("s.solutionsFile"), "precaches practice-set solutionsFile");
});

test("16: SW_VERSION + version.json are in sync (bump_version gate)", () => {
  const sw = read("sw.js");
  const version = JSON.parse(read("version.json"));
  const swMatch = sw.match(/const SW_VERSION = "([^"]+)"/);
  assert.ok(swMatch, "sw.js SW_VERSION found");
  assert.equal(swMatch[1], version.swVersion, "sw.js SW_VERSION matches version.json");
});

test("16: every practice-set pack the SW precaches actually exists on disk (offline availability)", () => {
  const manifest = JSON.parse(read("_data/manifest.json"));
  const sets = manifest.practiceSets || [];
  assert.ok(sets.length > 0, "manifest has practiceSets");
  for (const s of sets) {
    if (s.dataFile) {
      assert.ok(fs.existsSync(path.join(ROOT, s.dataFile)), `${s.dataFile} exists on disk`);
    }
    if (s.solutionsFile) {
      assert.ok(fs.existsSync(path.join(ROOT, s.solutionsFile)), `${s.solutionsFile} exists on disk`);
    }
  }
  // Confirm the unlimited-unit banks are among the precached packs.
  assert.ok(
    sets.some((s) => s.sourceType === "unlimited-unit"),
    "unlimited-unit packs are precached"
  );
});

test("16: segmented control CSS enforces a 48px tap target and a single-row auto-fit grid", () => {
  const css = read("assets/css/components.css");
  // Container: auto-fit so 3 options never wrap into a broken 2-row pill.
  assert.ok(css.includes("grid-template-columns: repeat(auto-fit, minmax(0, 1fr))"), "auto-fit single row");
  // Container + options enforce the 48px tap minimum.
  assert.ok(/\.segmented\s*\{[^}]*min-height:\s*var\(--tap-min\)/s.test(css), ".segmented has --tap-min");
  assert.ok(/\.segmented__opt\s*\{[^}]*min-height:\s*var\(--tap-min\)/s.test(css), ".segmented__opt has --tap-min");
  // Compact variant must NOT drop below the tap minimum.
  assert.ok(
    /\.segmented--compact\s+\.segmented__opt\s*\{[^}]*min-height:\s*var\(--tap-min\)/s.test(css),
    "compact option keeps --tap-min (no 36px regression)"
  );
});

// --------------------------------------------------------------------------- //
// BEHAVIORAL TESTS — actually execute the fixed functions (Phase 16 review #8)
// --------------------------------------------------------------------------- //

test("16D BEHAVIORAL: cleanRephrase preserves mixed prose + inline $...$ (no extraction)", () => {
  const mixed = "Evaluate the value of $x^2 + 1$ when $x = 3$.";
  assert.equal(aiTwist.cleanRephrase(mixed), mixed, "full mixed text preserved");

  const two = "If $a = 2$ and $b = 3$, find $a + b$.";
  assert.equal(aiTwist.cleanRephrase(two), two, "multiple inline spans preserved");
});

test("16D BEHAVIORAL: cleanRephrase never wraps a bare English sentence in $...$ math mode", () => {
  // A lone single $...$ wrapper around prose is rejected (fallback to original).
  assert.equal(aiTwist.cleanRephrase("$The value of x is 5.$"), null, "lone prose wrapper rejected");
  assert.equal(aiTwist.cleanRephrase("$x^2 + 1$"), null, "lone math wrapper rejected");
  // Bare prose (no math) is kept as plain text, NOT wrapped.
  assert.equal(
    aiTwist.cleanRephrase("Find the value of the expression."),
    "Find the value of the expression.",
    "bare prose kept unwrapped"
  );
});

test("16D BEHAVIORAL: cleanRephrase returns null on empty / sentinel / unbalanced", () => {
  assert.equal(aiTwist.cleanRephrase(""), null, "empty -> null");
  assert.equal(aiTwist.cleanRephrase("   "), null, "whitespace -> null");
  assert.equal(aiTwist.cleanRephrase("No response text returned."), null, "sentinel -> null");
  assert.equal(aiTwist.cleanRephrase("No response."), null, "sentinel variant -> null");
  assert.equal(aiTwist.cleanRephrase("Value of $x is 5."), null, "unbalanced delimiters -> null");
});

test("16D BEHAVIORAL: isAiTwistAvailable returns false without an unlocked vault", () => {
  // No localStorage/vault in node -> readAiVault throws -> false (governance gate).
  assert.equal(aiTwist.isAiTwistAvailable(), false, "no vault -> not available");
});

test("16D BEHAVIORAL: rephraseStem returns null without a governed vault (graceful fallback)", async () => {
  const q = { stemLatex: "Find $x$.", options: [], key: { correct: 0 } };
  const out = await aiTwist.rephraseStem(q, null);
  assert.equal(out, null, "no key -> null (caller falls back to original stem)");
});

test("16D BEHAVIORAL: seeded twist sampling produces a genuine, reproducible draw", () => {
  const pool = Array.from({ length: 20 }, (_, i) => ({ id: `q${i}` }));
  const drawA = samplePracticeQuestions(pool, 5, { strategy: "balanced", rng: mulberry32(12345) }).questions;
  const drawB = samplePracticeQuestions(pool, 5, { strategy: "balanced", rng: mulberry32(12345) }).questions;
  const drawC = samplePracticeQuestions(pool, 5, { strategy: "balanced", rng: mulberry32(99999) }).questions;

  assert.equal(drawA.length, 5, "draws 5 questions");
  // Same seed -> identical draw (reproducible).
  assert.deepEqual(drawA.map((x) => x.id), drawB.map((x) => x.id), "same seed reproduces");
  // Different seed -> different draw (genuine twist, not a no-op).
  const idsA = drawA.map((x) => x.id).join(",");
  const idsC = drawC.map((x) => x.id).join(",");
  assert.notEqual(idsA, idsC, "different seed yields a different draw");
});

// --------------------------------------------------------------------------- //
// BEHAVIORAL TESTS — cleanRephrase hardening (Phase 16 review #7)
// --------------------------------------------------------------------------- //

test("16D BEHAVIORAL: cleanRephrase strips markdown code fences around math", () => {
  const fenced = "```\nIf $a = 2$ and $b = 3$, find $a + b$.\n```";
  assert.equal(
    aiTwist.cleanRephrase(fenced),
    "If $a = 2$ and $b = 3$, find $a + b$.",
    "fences stripped, math preserved"
  );
  const fencedLang = "```latex\nThe value of $x^2$ is\n```";
  assert.equal(aiTwist.cleanRephrase(fencedLang), "The value of $x^2$ is", "lang fence stripped");
});

test("16D BEHAVIORAL: cleanRephrase rejects unbalanced / mismatched delimiters", () => {
  // Odd delimiter count (unmatched trailing $).
  assert.equal(aiTwist.cleanRephrase("$x^2$ and $y"), null, "odd delimiter count rejected");
  // Valid two-span mixed is kept.
  assert.equal(
    aiTwist.cleanRephrase("$\\frac{1}{2}$ + $y$"),
    "$\\frac{1}{2}$ + $y$",
    "valid two-span mixed kept"
  );
});

test("16D BEHAVIORAL: cleanRephrase validates every span with KaTeX and rejects invalid LaTeX", () => {
  // Valid inline + valid display (balanced $$...$$).
  const valid = "Use $x^2$ and $" + "$\\frac{a}{b}$" + "$.";
  assert.equal(aiTwist.cleanRephrase(valid), valid, "valid inline + display kept");
  // Invalid LaTeX in a span -> reject (caller falls back to the original stem).
  assert.equal(aiTwist.cleanRephrase("Value of $\\frac{1}{2}$ and $\\fracX$ is"), null, "invalid KaTeX rejected");
});

test("16D BEHAVIORAL: cleanRephrase preserves numeric tokens and formula structure", () => {
  const stem = "If $n = 4$ moles are in $V = 2$ L, the molarity $M$ is";
  const out = aiTwist.cleanRephrase(stem);
  assert.equal(out, stem, "numeric params + structure preserved verbatim");
  assert.ok(out.includes("n = 4"), "numeric token '4' preserved");
  assert.ok(out.includes("V = 2"), "numeric token '2' preserved");
});

test("16D BEHAVIORAL: cleanRephrase keeps a valid display span mixed with prose", () => {
  const stem = "The energy is given by $$E = mc^2$$ for a body of mass m.";
  assert.equal(aiTwist.cleanRephrase(stem), stem, "display math + prose preserved");
});

// --------------------------------------------------------------------------- //
// BEHAVIORAL TESTS — selection helpers return unwrapped question records (#1)
// --------------------------------------------------------------------------- //

function mulberry32Local(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function makeQ(i, category, difficulty) {
  return {
    id: `q${i}`,
    stemLatex: `Stem ${i}`,
    options: [],
    key: { correct: 0 },
    category,
    difficulty,
  };
}

test("16D BEHAVIORAL: weightedSampleNoReplace returns unwrapped question records", () => {
  const pool = Array.from({ length: 20 }, (_, i) => makeQ(i, i % 4 === 0 ? 2 : 1, "medium"));
  const weighted = pool.map((q) => ({ it: q, w: practiceSelect.twistWeight(q) }));
  const rng = mulberry32Local(42);
  const picked = practiceSelect.weightedSampleNoReplace(weighted, 8, rng);
  assert.equal(picked.length, 8, "draws the requested count");
  for (const item of picked) {
    assert.ok(item && typeof item === "object", "item is an object");
    assert.equal(typeof item.id, "string", "item has a string id (not a {it,w} wrapper)");
    assert.ok("stemLatex" in item, "item has stemLatex");
    assert.ok("key" in item, "item has key");
    assert.equal(item.w, undefined, "item is NOT a {q,w}/{it,w} wrapper");
    assert.equal(item.it, undefined, "item is NOT an {it,w} wrapper");
  }
  // No duplicates (sampling without replacement).
  const ids = picked.map((q) => q.id);
  assert.equal(new Set(ids).size, ids.length, "no duplicate draws");
});

test("16D BEHAVIORAL: twistWeight biases Category-II / hard items higher", () => {
  assert.equal(practiceSelect.twistWeight(makeQ(1, 2, "easy")), 6, "Cat-II -> 6");
  assert.equal(practiceSelect.twistWeight(makeQ(1, 1, "hard")), 3, "hard -> 3");
  assert.equal(practiceSelect.twistWeight(makeQ(1, 1, "medium")), 2, "medium -> 2");
  assert.equal(practiceSelect.twistWeight(makeQ(1, 1, "easy")), 1, "easy -> 1");
});

test("16D BEHAVIORAL: stratifiedSample returns unwrapped records and mixes strata", () => {
  const pool = [
    makeQ(1, 1, "easy"), makeQ(2, 1, "easy"), makeQ(3, 1, "easy"),
    makeQ(4, 1, "medium"), makeQ(5, 1, "medium"), makeQ(6, 1, "medium"),
    makeQ(7, 1, "hard"), makeQ(8, 1, "hard"), makeQ(9, 1, "hard"),
  ];
  const rng = mulberry32Local(7);
  const picked = practiceSelect.stratifiedSample(pool, 6, rng);
  assert.equal(picked.length, 6, "draws the requested count");
  for (const item of picked) {
    assert.equal(typeof item.id, "string", "item is an unwrapped question record");
  }
  const diffs = new Set(picked.map((q) => q.difficulty));
  assert.equal(diffs.size, 3, "round-robin mixes all three difficulty strata");
});

// --------------------------------------------------------------------------- //
// BEHAVIORAL TESTS — cleanRephrase ground-truth numeric lock (#7)
// --------------------------------------------------------------------------- //

test("16D BEHAVIORAL: cleanRephrase rejects rephrases that drop original numbers", () => {
  const original = "If $n = 4$ moles are in $V = 2$ L, the molarity $M$ is";
  const droppedNumber = "If $n$ moles are in $V$ L, the molarity $M$ is";
  assert.equal(aiTwist.cleanRephrase(droppedNumber, original), null, "dropped number rejected");
  const changedNumber = "If $n = 5$ moles are in $V = 2$ L, the molarity $M$ is";
  assert.equal(aiTwist.cleanRephrase(changedNumber, original), null, "changed number rejected");
});

test("16D BEHAVIORAL: cleanRephrase accepts rephrases that preserve numbers", () => {
  const original = "If $n = 4$ moles are in $V = 2$ L, the molarity $M$ is";
  const kept = "Suppose $n = 4$ moles are dissolved in $V = 2$ L; the molarity $M$ is";
  assert.equal(aiTwist.cleanRephrase(kept, original), kept, "preserved numbers accepted");
});

test("16D BEHAVIORAL: cleanRephrase rejects whole-stem math wrap with trailing punctuation", () => {
  // "$$What is x when a is 3?$$." — only trailing punctuation outside math.
  const wrapped = "$$What is x when a is 3?$$.";
  assert.equal(aiTwist.cleanRephrase(wrapped), null, "whole-stem math wrap rejected");
});

test("16D BEHAVIORAL: cleanRephrase locks numbers on the math-free (no-\$) branch too", () => {
  const original = "If $n = 4$ moles are in $V = 2$ L, the molarity $M$ is";
  // Math-free rephrase that drops all numbers -> must be rejected.
  assert.equal(
    aiTwist.cleanRephrase("Find the molarity of the solution.", original),
    null,
    "math-free rephrase dropping numbers rejected"
  );
  // Math-free rephrase that alters numbers -> must be rejected.
  assert.equal(
    aiTwist.cleanRephrase("If 99 moles are in 7 L, the molarity is", original),
    null,
    "math-free rephrase altering numbers rejected"
  );
  // Math-free rephrase that preserves the numbers -> accepted.
  const kept = "Suppose 4 moles are dissolved in 2 L; find the molarity.";
  assert.equal(
    aiTwist.cleanRephrase(kept, original),
    kept,
    "math-free rephrase preserving numbers accepted"
  );
});
