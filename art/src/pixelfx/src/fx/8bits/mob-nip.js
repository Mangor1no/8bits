// Both claws of a gloomling come down: three short scratches in the air.
import { Particles, P, Rng, fit, clamp, streak, DUSK, SPARKS } from "./_book.js";
export const meta = { name: "Nip", desc: "Three short scratches, white and then red.", tags: ["impact", "8bits"], size: [56, 52], origin: [28, 36], duration: 0.26, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: DUSK, seed: 50 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 14, sparks: SPARKS });
  for (let i = 0; i < 7; i++) ps.spawn(P.SPARK, R.range(-6, 6), -8, R.range(-90, 90), R.range(-60, 60), R.range(0.08, 0.2));
  let t = 0;
  return { update(dt) { t += dt; ps.update(dt); }, draw(p) { [[0, 0], [-7, 0.02], [7, 0.035]].forEach(([x, late]) => { const u = (t - late) / 0.15; if (u <= 0 || u >= 1) return; const a = clamp(u * 3.4), b = clamp(u * 1.5 - 0.5); streak(p, x + 7 - 13 * b, -20 + 21 * b, x + 7 - 13 * a, -20 + 21 * a, 0.6, 3.6 * (1 - u * 0.6), C, 6.2 - u * 2.6); }); ps.draw(p); } };
}
