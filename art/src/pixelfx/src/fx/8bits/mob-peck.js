// A goose pecks. It hurts less than one thinks, and lasts longer.
import { Particles, P, Rng, fit, clamp, TAU, flash, streak, SUNNY, GLEAMS } from "./_meadow.js";
export const meta = { name: "Peck", desc: "A short bright star and three ticks round it.", tags: ["impact", "8bits"], size: [64, 56], origin: [32, 34], duration: 0.3, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: SUNNY, seed: 55 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 12, sparks: GLEAMS });
  for (let i = 0; i < 9; i++) { const a = R.range(0, TAU), v = R.range(50, 130); ps.spawn(P.SPARK, 0, -5, Math.cos(a) * v, Math.sin(a) * v * 0.7 - 20, R.range(0.1, 0.24)); }
  let t = 0;
  return { update(dt) { t += dt; ps.update(dt); }, draw(p) { const u = t / 0.14; if (u < 1) flash(p, 0, -5, 13 * (1 - u * 0.5), 5, C, 3, 6.4 - u * 2, 0.8); for (let i = 0; i < 3; i++) { const q = (t - 0.03) / 0.17; if (q <= 0 || q >= 1) break; const a = -Math.PI / 2 + (i - 1) * 0.9, r0 = 11 + 8 * clamp(q * 2 - 0.6), r1 = 11 + 9 * clamp(q * 2.4); streak(p, Math.cos(a) * r0, -5 + Math.sin(a) * r0 * 0.8, Math.cos(a) * r1, -5 + Math.sin(a) * r1 * 0.8, 1, 2.2, C, 6 - q * 2); } ps.draw(p); } };
}
