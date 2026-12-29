// Where the hollow knight's sword comes down: the floor splits in a star, night stands in the cracks, and slabs of it jump.
import { Particles, Lights, P, Rng, fit, clamp, smooth, ease, TAU, LIE, crack, clods, throwsUp, floorRing, broken, flash, rolls, VIOLET, VSPARK, SLAB } from "./_book.js";
export const meta = { name: "Hollow crack", desc: "The floor splits in a star with violet light in it, slabs jump, a ring runs out.", tags: ["ground", "impact", "8bits"], size: [104, 88], origin: [52, 54], duration: 0.7, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: VIOLET, seed: 43 } };
export function create(o) {
  const C = fit(o.palette, 7), S = fit(SLAB, 5), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 22, sparks: VSPARK }), lights = new Lights();
  lights.add(0, -2, 34, C[3], 0.6, 0.22);
  const lines = Array.from({ length: 8 }, (_, i) => { const a = ((i + 0.5) / 8) * TAU + R.range(-0.2, 0.2); return crack(R, 0, 0, Math.cos(a), Math.sin(a) * LIE, i % 2 ? R.range(15, 20) : R.range(24, 29), 6, 0.62); });
  const bits = clods(R, 17, 0, 0, 0, 0, { wide: 118, up: 205, big: 3.1 });
  const puffs = Array.from({ length: 16 }, (_, i) => { const a = (i / 16) * TAU + R.range(-0.2, 0.2); return { x: Math.cos(a) * 8, y: Math.sin(a) * 8 * LIE, dx: Math.cos(a) * R.range(14, 21), dy: Math.sin(a) * R.range(14, 21) * LIE, R: R.range(3.4, 5.6), up: R.range(1, 6), t0: R.range(0, 0.04), life: R.range(0.32, 0.5) }; });
  for (let i = 0; i < 16; i++) ps.spawn(P.SPARK, R.range(-5, 5), 0, R.range(-120, 120), -R.range(60, 210), R.range(0.14, 0.34));
  let t = 0;
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    drawBack(p) {
      const run = ease.outExpo(clamp(t / 0.09)), gone = smooth(0.36, 0.66, t), hot = 1 - smooth(0.05, 0.4, t);
      for (const pts of lines) { const n = pts.length - 1; for (let i = 1; i <= n; i++) { const q = i / n; if (q > run + 0.02 || q < gone * 1.05) continue; const [a, b] = pts[i - 1], [c, d] = pts[i], w = q < 0.45 ? 1 : 0; p.line(a, b - 1, c, d - 1, C[clamp(Math.round(5.4 * hot + 1.6 - q * 1.6), 1, 6)]); for (let k = 0; k <= w; k++) p.line(a, b + k, c, d + k, S[0]); p.line(a, b + w + 1, c, d + w + 1, C[clamp(Math.round(3.4 * hot + 1 - q), 1, 5)]); } }
      const u = t / 0.26; if (u < 1) floorRing(p, 0, 0, 7 + 23 * ease.outExpo(u), Math.max(1, 3.4 * (1 - u)), C, 6 - u * 4, broken(u, 6));
      throwsUp(p, bits, t, S, 0, false); ps.draw(p, "back");
    },
    draw(p) { const u = t / 0.11; if (u < 1) flash(p, 0, -2, 17 * (1 - u * 0.5), 8, C, 4, 6 - u * 2, 0.62); throwsUp(p, bits, t, S, 0, true); ps.draw(p, "front"); lights.draw(p); },
  };
}
