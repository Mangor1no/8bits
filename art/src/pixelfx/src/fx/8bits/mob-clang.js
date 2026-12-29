// A blow on his shield: gold sparks, and nothing got through.
import { Particles, Lights, P, Rng, fit, clamp, ease, TAU, flash } from "./_book.js";
const GILT = ["#5a2a18", "#aa583a", "#e28e42", "#ffc862", "#ffe8a0", "#fffce8", "#ffffff"];
export const meta = { name: "Clang", desc: "A blow glances off a shield: a flat star, gold sparks.", tags: ["impact", "8bits"], size: [56, 56], origin: [28, 28], duration: 0.26, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: GILT, seed: 45 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 24, sparks: ["#ffffff", "#ffe8a0", "#ffc862", "#e28e42"] }), lights = new Lights();
  lights.add(0, 0, 16, C[3], 0.45, 0.12);
  for (let i = 0; i < 12; i++) { const a = R.range(0, TAU), v = R.range(70, 180); ps.spawn(P.SPARK, 0, 0, Math.cos(a) * v, Math.sin(a) * v * 0.8 - 20, R.range(0.08, 0.24)); }
  let t = 0;
  return { update(dt) { t += dt; ps.update(dt); lights.update(dt); }, draw(p) { const u = t / 0.1; if (u < 1) flash(p, 0, 0, 10 * ease.outBack(clamp(t / 0.03 + 0.5)) * (1 - u * 0.6), 6, C, 6, 6 - u * 2, 0.7); ps.draw(p); lights.draw(p); } };
}
