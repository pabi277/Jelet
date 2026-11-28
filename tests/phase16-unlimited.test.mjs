/**
 * phase16-unlimited.test.mjs — Phase 16 "Unlimited Unit Practice (∞)" Card
 * ----------------------------------------------------------------------------
 * Verifies the Phase 16 integration in `assets/js/views/practice.js`,
 * `assets/js/core/stats.js`, and the new `assets/js/core/ai-twist.js`:
 *   1. The "Unlimited Unit Practice (∞)" card renders with unit + batch +
 *      mode (Standard / WBJEE-JEE Twist / Mixed) selectors and a BYOK AI-Twist
 *      toggle, all token-styled (no hardcoded hex).
 *   2. The twist engine only reseeds/reorders the SAME verified bank and never
 *      touches `key.correct` / `sourceType` (Ground-Truth Lock).
 *   3. `createSession()` accepts and persists the `aiTwist` flag.
 *   4. The AI-Twist helper is ground-locked (buildGroundTruthSystemPrompt) and
 *      returns null on failure (graceful fallback to the original stem).
 *   5. The service worker precaches the new `ai-twist.js` module.
 */

import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";

const ROOT = process.cwd();
const read = (rel) => fs.readFileSync(path.join(ROOT, rel), "utf8");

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

test("16B: twist engine only reseeds/reorders the verified bank (key/sourceType untouched)", () => {
  const src = read("assets/js/views/practice.js");
  // The twist rotates the pool; keys are never rewritten.
  assert.ok(src.includes("unlimitedMode === \"twist\""), "twist branch present");
  assert.ok(src.includes("pool.slice(offset)"), "twist rotates the verified pool");
  // No assignment that mutates a question's key or sourceType anywhere in the launch path.
  const launchFn = src.slice(src.indexOf("async function launchUnlimitedPractice()"), src.indexOf("async function launchUnlimitedPractice()") + 2200);
  assert.ok(!/\.key\s*=/.test(launchFn), "launch path never rewrites .key");
  assert.ok(!/\.sourceType\s*=/.test(launchFn), "launch path never rewrites .sourceType");
  assert.ok(!/\.correct\s*=/.test(launchFn), "launch path never rewrites .correct");
});

test("16B: pool building covers single-unit, mixed, and ALL selections from unlimited packs", () => {
  const src = read("assets/js/views/practice.js");
  assert.ok(src.includes("unitToUnlimitedSet"), "unit -> set map derived");
  assert.ok(src.includes("unlimitedMode === \"mixed\" || unlimitedUnit === \"ALL\""), "mixed/ALL combines all packs");
  assert.ok(src.includes("isVoidedQuestion(q)"), "voided items excluded from the pool");
});

test("16C: createSession accepts and persists the aiTwist flag", () => {
  const src = read("assets/js/core/stats.js");
  assert.ok(src.includes("aiTwist = false"), "createSession has aiTwist param");
  assert.ok(src.includes("aiTwist: Boolean(aiTwist)"), "session object persists aiTwist");
});

test("16C: ai-twist.js is ground-locked and fails gracefully to the original stem", () => {
  const src = read("assets/js/core/ai-twist.js");
  assert.ok(src.includes("buildGroundTruthSystemPrompt"), "uses ground-truth system prompt");
  assert.ok(src.includes("sendGovernedAiRequest"), "uses the governed AI request");
  assert.ok(src.includes("readAiVault"), "reads the BYOK vault");
  // Display-only + fallback guarantees.
  assert.ok(src.includes("return null"), "returns null on failure (fallback)");
  assert.ok(src.includes("display-only"), "documented as display-only");
  assert.ok(!/\.key\s*=/.test(src), "never rewrites .key");
  assert.ok(!/\.sourceType\s*=/.test(src), "never rewrites .sourceType");
});

test("16C: practice.js wires the AI-Twist rephrase into the runner with a key-locked badge", () => {
  const src = read("assets/js/views/practice.js");
  assert.ok(src.includes("import { rephraseStem } from \"../core/ai-twist.js\""), "runner imports rephraseStem");
  assert.ok(src.includes("ensureRephrase"), "runner schedules the rephrase");
  assert.ok(src.includes("refreshRephraseDisplay"), "runner refreshes the stem display");
  assert.ok(src.includes("AI Twist · rephrased (key locked)"), "key-locked badge shown on rephrase");
  assert.ok(src.includes("id=\"pracStemSlot\""), "stem is rendered through a dedicated slot");
});

test("16: sw.js precaches the new ai-twist.js module", () => {
  const sw = read("sw.js");
  assert.ok(sw.includes("./assets/js/core/ai-twist.js"), "service worker precaches ai-twist.js");
});
