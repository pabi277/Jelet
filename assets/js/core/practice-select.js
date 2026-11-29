/**
 * practice-select.js — JELET Study Hub (v3) · Unlimited-practice selection helpers.
 *
 * Pure, side-effect-free samplers used by the "Unlimited Unit Practice (∞)"
 * card (Phase 16). Extracted to a module so they can be exercised directly by
 * behavioral tests (they must return unwrapped question records, never
 * `{ q, w }` / `{ it, w }` wrappers — the caller relies on `q.id`,
 * `q.stemLatex`, `q.key`, etc.).
 */

/**
 * WBJEE-JEE Twist difficulty weight — biases the draw toward harder,
 * multi-concept items (Category-II, hard difficulty) so the Twist mode is a
 * genuine "harder multi-concept framing" rather than a plain reseed.
 */
export function twistWeight(q) {
  if (Number(q.category) === 2) return 6;
  if (q.difficulty === "hard") return 3;
  if (q.difficulty === "medium") return 2;
  return 1;
}

/**
 * Weighted sample without replacement using a seeded PRNG.
 *
 * `items` are `{ it: <Question>, w: <number> }` wrappers; the returned array
 * contains the **unwrapped** `<Question>` records (`.it`), preserving id,
 * stemLatex, options, and key. Falls back to a uniform draw when all weights
 * are exhausted.
 */
export function weightedSampleNoReplace(items, count, rng) {
  // `items` are { it: <Question>, w: <number> } wrappers. Normalise weights
  // but keep the `.it` reference to the unwrapped question so the returned
  // array contains plain question records (id, stemLatex, key, ...).
  const remaining = items.map((entry) => ({ it: entry.it, w: Math.max(0, entry.w || 0) }));
  const picked = [];
  while (picked.length < count && remaining.length) {
    let total = 0;
    for (const r of remaining) total += r.w;
    if (total <= 0) {
      // all weights exhausted: fall back to uniform for the rest
      const idx = Math.floor(rng() * remaining.length);
      picked.push(remaining.splice(idx, 1)[0].it);
      continue;
    }
    let threshold = rng() * total;
    let chosen = remaining.length - 1;
    for (let i = 0; i < remaining.length; i++) {
      threshold -= remaining[i].w;
      if (threshold <= 0) {
        chosen = i;
        break;
      }
    }
    picked.push(remaining.splice(chosen, 1)[0].it);
  }
  return picked;
}

/**
 * Stratified sample: split the pool by difficulty, shuffle each stratum with
 * the seeded PRNG, then take round-robin so the batch "mixes" across
 * difficulties/templates rather than drawing uniformly from the whole bank.
 */
export function stratifiedSample(pool, count, rng) {
  const strata = { easy: [], medium: [], hard: [] };
  for (const q of pool) {
    const key = strata[q.difficulty] ? q.difficulty : "easy";
    strata[key].push(q);
  }
  for (const k of Object.keys(strata)) {
    for (let i = strata[k].length - 1; i > 0; i--) {
      const j = Math.floor(rng() * (i + 1));
      [strata[k][i], strata[k][j]] = [strata[k][j], strata[k][i]];
    }
  }
  const keys = Object.keys(strata).filter((k) => strata[k].length);
  const picked = [];
  let cursor = 0;
  while (picked.length < count) {
    let advanced = false;
    for (let i = 0; i < keys.length && picked.length < count; i++) {
      const k = keys[(cursor + i) % keys.length];
      if (strata[k].length) {
        picked.push(strata[k].shift());
        advanced = true;
      }
    }
    if (!advanced) break;
    cursor++;
  }
  return picked;
}
