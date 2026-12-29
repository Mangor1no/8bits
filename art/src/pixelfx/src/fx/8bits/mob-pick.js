// The mine shade brings its pick down: iron on stone.
import { Particles, Lights, P, Rng, fit, clamp, smooth, ease, TAU, LIE, crack, throwsUp, rolls, floorRing, broken, flash, STONE, DUSK, SPARKS } from "./_slag.js";
export const meta = { name: "Pick", desc: "Sparks off the iron; the floor splits, stones jump, dust rolls out.", tags: ["ground", "impact", "8bits"], size: [112, 100], origin: [56, 64], duration: 0.7, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: DUSK, seed: 85 } };
export function create(o) {
  const C = fit(o.palette, 7), S = fit(STONE, 6), T = fit(STONE.slice(0, 5), 5), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 24, sparks: SPARKS }), lights = new Lights();
  lights.add(0, -3, 38, C[4], 0.7, 0.2);
  const lines = Array.from({ length: 7 }, (_, i) => { const a = ((i + 0.5) / 7) * TAU + R.range(-0.2, 0.2); return crack(R, 0, 0, Math.cos(a), Math.sin(a) * LIE, i % 2 ? R.range(14, 18) : R.range(22, 26), 5, 0.6); });
  // the stones leave from a ring and fly low: nothing may cross the face of who stands in the middle
  const bits = Array.from({ length: 18 }, (_, i) => { const a = (i / 18) * TAU + R.range(-0.15, 0.15), v = R.range(48, 118), d = R.range(9, 14); return { x: Math.cos(a) * d, y: Math.sin(a) * d * LIE, vx: Math.cos(a) * v, vy: Math.sin(a) * v * LIE, up: R.range(70, 160), s: R.range(1.2, 3.3), t0: 0, life: R.range(0.46, 0.72) }; });
  const puffs = Array.from({ length: 17 }, (_, i) => { const a = (i / 17) * TAU + R.range(-0.2, 0.2), d = R.range(14, 20); return { x: Math.cos(a) * 8, y: Math.sin(a) * 8 * LIE, dx: Math.cos(a) * d, dy: Math.sin(a) * d * LIE, R: R.range(3.6, 5.8), up: R.range(1, 7), t0: R.range(0, 0.05), life: R.range(0.36, 0.56) }; });
  for (let i = 0; i < 26; i++) { const a = -Math.PI / 2 + R.range(-1.35, 1.35), v = R.range(110, 290); ps.spawn(P.SPARK, R.range(-3, 3), -2, Math.cos(a) * v, Math.sin(a) * v, R.range(0.14, 0.36)); }
  let t = 0;
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    drawBack(p) {
      const run = ease.outExpo(clamp(t / 0.08)), gone = smooth(0.4, 0.68, t), hot = 1 - smooth(0.03, 0.3, t);
      for (const pts of lines) { const n = pts.length - 1; for (let i = 1; i <= n; i++) { const q = i / n; if (q > run + 0.02 || q < gone * 1.05) continue; const [a, b] = pts[i - 1], [c, d] = pts[i], w = q < 0.5 ? 1 : 0; p.line(a, b - 1, c, d - 1, S[q < 0.6 ? 4 : 3]); for (let k = 0; k <= w; k++) p.line(a, b + k, c, d + k, hot > 0.4 ? C[clamp(Math.round(6 * hot - q * 2), 1, 6)] : S[0]); p.line(a, b + w + 1, c, d + w + 1, S[1]); } }
      const u = t / 0.26; if (u < 1) floorRing(p, 0, 0, 7 + 20 * ease.outExpo(u), Math.max(1, 3.8 * (1 - u)), C, 6 - u * 4, broken(u, 6)); rolls(p, puffs, t, C, 4); throwsUp(p, bits, t, T, 0, false); ps.draw(p, "back");
    },
    draw(p) { const u = t / 0.12; if (u < 1) flash(p, 0, -3, 23 * (1 - u * 0.5), 10, C, 6, 6 - u * 2, 0.66); throwsUp(p, bits, t, T, 0, true); ps.draw(p, "front"); lights.draw(p); },
  };
}
