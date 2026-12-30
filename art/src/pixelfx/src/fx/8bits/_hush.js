// The ghosts of the Concord shout, and nobody hears it. What one sees of it is breath: cold, as pale as they are, and it rolls away over the ground.
import { mass, noise2 } from "./_forge.js";
import { fumes, ringOf, floorRing, broken, fit, clamp, smooth, ease, Particles, Lights, P, Rng, TAU } from "./_book.js";
export const HUSH = ["#1a2352", "#2f4a94", "#4f80d0", "#86b8f2", "#bcdeff", "#e6f6ff", "#ffffff"];
export const BREATH = ["#1b2348", "#2c3a6c", "#4a62a0", "#7c9ad2", "#b6cff2"];                     // the body of it
export const MOTES = ["#ffffff", "#e6f6ff", "#bcdeff", "#86b8f2"];
export const GROUND = 0.62;                         // how flat the ground lies in the fight: a ring that rolls so far has to lie where its mark does
/** A ring on the ground as the fight measures it. */
export function rung(p, r, th, C, heat, keep = () => true, up = 0) {
  const n = Math.ceil(r * TAU * 1.3); if (r < 1) return;
  for (let j = 0; j < n; j++) { const a = (j / n) * TAU, h = th * (0.72 + 0.28 * Math.sin(a * 9 + r * 0.21)); if (!keep(a)) continue; for (let q = Math.ceil(h) - 0.5; q >= 0; q -= 0.5) if (q <= h) p.px(Math.cos(a) * (r - q), Math.sin(a) * (r - q) * GROUND - up, C[clamp(Math.round(heat - (q / Math.max(1, h)) * 3), 1, 6)]); }
}
export { mass, noise2, fumes, ringOf, floorRing, broken, fit, clamp, smooth, ease, Particles, Lights, P, Rng, TAU };
