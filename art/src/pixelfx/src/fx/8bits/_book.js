// What the Book has touched strikes with a light that is black in its middle, as the Hollow Keeper's sun is: a white edge, night, and violet after it. And those who wrote for it bleed ink.
import { mass, flash, noise2 } from "./_forge.js";
import { floorRing, broken, streak } from "./_stars.js";
import { cut, round, over, crack, cracks, clods, throwsUp, rolls, fumes, ringOf, fit, clamp, smooth, ease, Particles, Lights, P, Rng, TAU, LIE } from "./_mob.js";
export const ECLIPSE = fit(["#321e62", "#623cb6", "#704ecc", "#1a0e34", "#07050e", "#bea0fa", "#f6faff"], 7);          // for an arc: from its tail to its edge
export const VIOLET = ["#1d1238", "#321e62", "#623cb6", "#8a68e0", "#bea0fa", "#e6dcff", "#ffffff"];
export const VSPARK = ["#ffffff", "#e6dcff", "#bea0fa", "#704ecc"];
export const SLAB = ["#0d0916", "#191424", "#262137", "#393252", "#8a7eb0"];                                      // the floor that he breaks
export const INK = fit(["#07050e", "#120c1e", "#241a3e", "#4b3494", "#9a78f0"], 5);
export const INKED = fit(["#1c1236", "#3a2580", "#5a3cb0", "#120c1e", "#07050e", "#9a78f0", "#ece2ff"], 7);

/** Ink as one wet mass, in the air or on the ground: live = [{ x, y, R }]. */
export const ink = (p, live, C, o = {}) => mass(p, live.map((l) => ({ heat: 0, w: 1, ...l })), 0, C, { S: INK, up: 1.05, thin: 0.1, flow: 0, wild: 0.7, relief: 2.9, ...o });
/** Ink thrown up in n spouts, from a ring r px wide: each is a row of drops that hang together at first, then part, and fall. */
export const spouts = (R, n, r, o = {}) => Array.from({ length: n }, (_, i) => {
  const a = o.at ? o.at[i] : ((i + R.range(-0.3, 0.3)) / n) * TAU, out = R.range(o.near ?? 24, o.far ?? 62);
  return { x: Math.cos(a) * r, y: Math.sin(a) * r * LIE, vx: Math.cos(a) * out, vy: Math.sin(a) * out * LIE, up: R.range(o.lo ?? 130, o.hi ?? 215) * (Math.sin(a) > 0.1 ? o.front ?? 1 : 1), t0: (o.t0 ?? 0) + R.range(0, 0.03), big: R.range(2.2, 3.3) * (o.big ?? 1), back: Math.sin(a) < 0 };
});
export function throwsInk(p, list, t, C, half = 0) {
  const live = [];
  for (const s of list) {
    const u = t - s.t0; if (u <= 0 || (half && (s.back ? -1 : 1) !== half)) continue;
    for (let j = 0; j < (u < 0.17 ? 7 : u < 0.27 ? 3 : u < 0.4 ? 2 : 1); j++) { const k = 1 - j * 0.13, z = s.up * k * u - 330 * u * u; if (z > 0) live.push({ x: s.x + s.vx * u * (0.6 + 0.4 * k), y: s.y + s.vy * u * (0.6 + 0.4 * k) - z, R: s.big * (j ? 0.72 + 0.06 * j : 1.12) }); }
  }
  ink(p, live, C);
}
/** Ink that stands on the ground, r px wide: it shimmers, and rings run out over it. */
export function pool(p, r, t, C, seed = 1) {
  if (r < 2) return;
  for (let y = Math.floor(-r * LIE); y <= r * LIE; y++) for (let x = Math.floor(-r); x <= r; x++) {
    const a = Math.atan2(y / LIE, x), wild = 0.05 * Math.sin(a * 3 + seed) + 0.04 * Math.sin(a * 7 + seed * 2) + 0.02 * Math.sin(a * 4 - t * 3), d = Math.hypot(x, y / LIE) / r + wild; if (d > 0.98) continue;
    const n = noise2(x / 6.5, y / 3 + t * 0.9, seed), run = [0, 0.5].some((k) => { const q = (t * 0.55 + k) % 1; return Math.abs(d - q * 0.95) < 0.035 && q < 0.92; });
    p.px(x, y, d > 0.9 ? (y < 0 ? INK[3] : INK[4]) : run ? INK[3] : n > 0.34 ? INK[2] : n > 0.05 ? INK[1] : INK[0]);
  }
}
export * from "./_mob.js";
export { mass, flash, noise2, floorRing, broken, streak };
