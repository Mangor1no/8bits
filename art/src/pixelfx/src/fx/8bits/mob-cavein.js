// The ground breaks open, one place after the other, and the rock comes up out of it.
import { Particles, Lights, P, Rng, fit, clamp, smooth, ease, TAU, LIE, clods, throwsUp, rolls, rocks, noise2, STONE, DUSK, SPARKS } from "./_slag.js";
export const meta = { name: "Cave-in", desc: "A hole opens with a red glow far down in it; rock breaks up round it, stones and dust fly; it closes.", tags: ["ground", "impact", "8bits"], size: [88, 84], origin: [44, 56], duration: 0.74, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: DUSK, seed: 86 } };
export function create(o) {
  const C = fit(o.palette, 7), S = fit(STONE, 6), T = fit(STONE.slice(0, 5), 5), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 20, sparks: SPARKS }), lights = new Lights();
  lights.add(0, -2, 28, C[4], 0.6, 0.26);
  const up = Array.from({ length: 8 }, (_, i) => { const a = ((i + R.range(-0.2, 0.2)) / 8) * TAU + 0.3, d = R.range(13, 16.5), h = (i % 2 ? R.range(13, 18) : R.range(7, 10)) * (Math.sin(a) > 0.2 ? 0.7 : 1); return { x: Math.cos(a) * d, y: Math.sin(a) * d * LIE, h, w: R.range(8, 11), lean: Math.cos(a) * h * 0.5, cut: (Math.cos(a) < 0 ? 1 : -1) * R.range(0.4, 0.75), t0: R.range(0, 0.03), stands: R.range(0.24, 0.36) }; });
  const bits = clods(R, 13, 0, -2, 0, 0, { wide: 74, up: 220, big: 3 }), puffs = Array.from({ length: 13 }, (_, i) => { const a = (i / 13) * TAU + R.range(-0.2, 0.2), d = R.range(9, 13); return { x: Math.cos(a) * 11, y: Math.sin(a) * 11 * LIE, dx: Math.cos(a) * d, dy: Math.sin(a) * d * LIE, R: R.range(3.4, 5.4), up: R.range(2, 8), t0: R.range(0, 0.05), life: R.range(0.34, 0.52) }; });
  for (let i = 0; i < 12; i++) ps.spawn(P.SPARK, R.range(-6, 6), -2, R.range(-70, 70), -R.range(80, 230), R.range(0.16, 0.36));
  let t = 0;
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    drawBack(p) {
      rolls(p, puffs, t, C, 5); const r = 16 * ease.outBack(clamp(t / 0.07), 1.4) * (1 - smooth(0.4, 0.7, t)), hot = 1 - smooth(0.08, 0.5, t);
      if (r > 1.5) p.shade(-r - 1, -(r + 1) * LIE, r + 1, (r + 1) * LIE, (x, y) => { const e = Math.hypot(x, y / LIE) / r + noise2(x / 3.4, y / 2.4, 4) * 0.16; if (e > 1) return; return e > 0.84 ? S[y < 0 ? 1 : 4] : y < -r * LIE * 0.25 ? S[e > 0.62 ? 1 : 0] : C[clamp(Math.round((1.1 - e) * 5.4 * hot), 0, 5)]; });
      throwsUp(p, bits, t, T, 0, false); rocks(p, up, t, S, -1); ps.draw(p, "back");
    },
    draw(p) { rocks(p, up, t, S, 1); throwsUp(p, bits, t, T, 0, true); ps.draw(p, "front"); lights.draw(p); },
  };
}
