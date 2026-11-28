/**
 * ai-twist.js — Phase 16 · BYOK "AI Twist" stem rephrase (display-only)
 * -------------------------------------------------------------------
 * Rephrases a question's stem via the governed BYOK AI request while injecting
 * the SymPy-verified question + solution as IMMUTABLE ground truth, so the model
 * can never contradict the key (AGENTS §4.3 Ground-Truth Lock).
 *
 * The rephrase is a DISPLAY-ONLY transform: it never writes back to the bank,
 * never changes `options`, `key.correct`, or `sourceType`, and never affects
 * scoring. On any failure (no key, rate-limit, abort, network) it returns null
 * and the caller falls back to the original stem.
 */

import {
  readAiVault,
  buildGroundTruthSystemPrompt,
  buildAiRequestPayload,
  withAiRequestKey,
} from "./ai-vault.js";
import { sendGovernedAiRequest } from "./ai-governor-runtime.js";

/** True when a BYOK vault with an API key is configured. */
export function isAiTwistAvailable() {
  try {
    const vault = readAiVault();
    return Boolean(vault && vault.apiKey && String(vault.apiKey).trim());
  } catch {
    return false;
  }
}

/**
 * Rephrase a question's stem for exam-variety, ground-locked to the verified
 * answer. Returns the rephrased stem LaTeX string, or null on any failure.
 *
 * @param {object} question  the verified question (stemLatex, options, key, …)
 * @param {object|null} solution  the companion worked solution (or null)
 * @param {object} [opts]  { signal }
 * @returns {Promise<string|null>}
 */
export async function rephraseStem(question, solution, { signal } = {}) {
  if (!question) return null;
  let vault;
  try {
    vault = readAiVault();
  } catch {
    return null;
  }
  if (!vault || !vault.apiKey || !String(vault.apiKey).trim()) return null;

  const sysPrompt = buildGroundTruthSystemPrompt({
    question,
    solution,
    origin: "Unlimited Unit Practice (AI Twist)",
    languageMode: "English",
  });

  const userMessage = [
    "Rewrite ONLY the wording of the question stem above for exam-variety practice.",
    "Keep every number, symbol, unit, option letter, and math expression byte-identical.",
    "Do NOT change the options or the correct answer in any way.",
    "Return ONLY the rewritten stem in valid KaTeX, wrapped in a single $...$ span. No commentary.",
  ].join("\n");

  // Try the active key first, then any other stored key for the same provider.
  const candidates = (vault.vaultKeys || []).filter(
    (k) => k.provider === vault.provider && k.secret
  );
  const activeKey =
    candidates.find((k) => k.secret === vault.apiKey) || candidates[0];
  const tried = new Set(activeKey ? [activeKey.id] : []);

  const makeReq = (keySecret) =>
    buildAiRequestPayload({
      vault: { ...vault, apiKey: keySecret || vault.apiKey },
      systemPrompt: sysPrompt,
      history: [],
      userMessage,
      stream: true,
    });

  try {
    const result = await sendGovernedAiRequest({
      request: makeReq(activeKey?.secret || vault.apiKey),
      signal,
      onKeyFailure: (failedRequest) => {
        if (vault.keyModes?.[vault.provider] === "manual") return null;
        const next = candidates.find((k) => !tried.has(k.id));
        if (!next) return null;
        tried.add(next.id);
        return { request: withAiRequestKey(failedRequest, next.secret), label: next.label };
      },
    });
    const text = (result && result.text) ? String(result.text) : "";
    const cleaned = cleanRephrase(text);
    return cleaned || null;
  } catch {
    // Any failure → graceful fallback to the original stem.
    return null;
  }
}

/**
 * Extract a single $...$ span from the model output. If the model wraps the
 * stem in prose, pull the first math span; if it returns bare text, wrap it.
 */
function cleanRephrase(text) {
  if (!text) return null;
  const trimmed = text.trim();
  const span = trimmed.match(/\$([^$]+)\$/);
  if (span) return `$${span[1]}$`;
  // Bare text (no math span): return as-is only if it looks like a stem.
  if (trimmed.length && trimmed.length < 4000) return `$${trimmed}$`;
  return null;
}
