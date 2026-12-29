// A gloomling lands on whoever was there: a small ring of smoke, and the ground gives a little.
import { Particles, Lights, P, Rng, fit, clamp, ease, floorRing, broken, fumes, ringOf, DUSK, SPARKS } from "./_book.js";
export const meta = { name: "Pounce", desc: "A small ring runs out, smoke rolls away low, a few embers.", tags: ["ground", "impact", "8bits"], size: [72, 56], origin: [36, 36], duration: 0.44, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: DUSK, seed: 49 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 16, sparks: SPARKS }), lights = new Lights(), puffs = ringOf(R, 11, 5, 13, { big: 0.72, long: 0.72 });
  lights.add(0, -2, 17, C[4], 0.4, 0.14);
  for (let i = 0; i < 9; i++) { const a = R.range(0, 6.28), v = R.range(40, 110); ps.spawn(P.SPARK, Math.cos(a) * 5, Math.sin(a) * 3, Math.cos(a) * v, Math.sin(a) * v * 0.5 - R.range(20, 80), R.range(0.12, 0.28)); }
  let t = 0;
  return { update(dt) { t += dt; ps.update(dt); lights.update(dt); }, drawBack(p) { const u = t / 0.2; if (u < 1) floorRing(p, 0, 0, 5 + 12 * ease.outExpo(u), Math.max(1, 2.6 * (1 - u)), C, 5.6 - u * 3.6, broken(u, 5)); fumes(p, puffs, t, C, { seed: 9, hot: 0.05 }); ps.draw(p, "back"); }, draw(p) { ps.draw(p, "front"); lights.draw(p); } };
}
