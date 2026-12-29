// A shadow's blow lands on him: a short, crooked star of the last light, smaller than the blow that made it.
import { Particles, Lights, P, Rng, fit, clamp, ease, TAU, DUSK, SPARKS } from "./_mob.js";
import { flash } from "./_forge.js";
export const meta = { name: "Dusk hit", desc: "A small crooked star, sparks.", tags: ["impact", "8bits"], size: [64, 64], origin: [32, 32], duration: 0.3, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: DUSK, seed: 35 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 30, sparks: SPARKS }), lights = new Lights();
  lights.add(0, 0, 20, C[4], 0.5, 0.14);
  for (let i = 0; i < 11; i++) { const a = R.range(0, TAU), v = R.range(60, 170); ps.spawn(P.SPARK, Math.cos(a) * 3, Math.sin(a) * 3, Math.cos(a) * v, Math.sin(a) * v, R.range(0.1, 0.26)); }
  let t = 0;
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    draw(p) { const u = t / 0.15; if (u < 1) flash(p, 0, 0, 13 * ease.outBack(clamp(t / 0.03 + 0.4)) * (1 - u * 0.6), 7, C, 3, 6 - u * 2.6, 1); ps.draw(p); lights.draw(p); },
  };
}
