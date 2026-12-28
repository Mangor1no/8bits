// Smoke Hop: he comes down on three points, and sparks fly off his heels.
import { floorRing, broken, fit, Particles, P, Rng, clamp, ease, TAU, LIE, FORGE, FSPARK, soil } from "./_forge.js";
export const meta = { name: "Smoke Hop, there", desc: "Dust to all sides, a thin ring, sparks.", tags: ["ground", "8bits"], size: [100, 72], origin: [50, 44], duration: 0.42, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: FORGE, seed: 6 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 8, sparks: FSPARK }); let t = 0;
  for (let i = 0; i < 18; i++) { const a = R.range(0, TAU), v = R.range(30, 120); soil(R, ps, 1, Math.cos(a) * 5, Math.sin(a) * 3, 3, Math.cos(a) * v, Math.sin(a) * v * LIE, R.range(2, 4.4)); if (i % 2) ps.spawn(P.SPARK, Math.cos(a) * 5, 1, Math.cos(a) * R.range(60, 140), Math.sin(a) * 60 - R.range(10, 60), R.range(0.14, 0.3)); }
  return { update(dt) { t += dt; ps.update(dt); }, drawBack(p) { const u = (t + 0.02) / 0.26; if (u < 1) floorRing(p, 0, 0, 7 + 26 * ease.outExpo(clamp(u)), Math.max(1, 2.4 * (1 - u)), C, 5 - u * 4, broken(u)); ps.draw(p, "back"); }, draw(p) { ps.draw(p, "front"); } };
}
