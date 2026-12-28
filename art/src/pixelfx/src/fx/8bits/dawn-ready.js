// The blow is full: placed at the point of his sword. It says "now", so it is the brightest thing on the field, and short.
import { Particles, Lights, P, Rng, fit, sparkle, ease, clamp, TAU, loop, DAWN, WARM } from "./_lio.js";
export const meta = { name: "Dawn ready", desc: "A star of light bursts at the point of the sword.", tags: ["charge", "8bits"], size: [84, 84], origin: [42, 42], duration: 0.42, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: DAWN, seed: 2 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 60, sparks: WARM }), lights = new Lights();
  lights.add(0, 0, 30, C[4], 0.7, 0.26);
  for (let i = 0; i < 14; i++) { const a = (i / 14) * TAU + R.range(-0.2, 0.2), v = R.range(70, 180); ps.spawn(P.SPARK, 0, 0, Math.cos(a) * v, Math.sin(a) * v, R.range(0.15, 0.36)); }
  let t = 0;
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    draw(p) {
      const u = t / 0.26, k = clamp(t / 0.26);
      if (u < 1) loop(p, (a, r) => [Math.cos(a) * r, Math.sin(a) * r], 5 + 19 * ease.outExpo(k), Math.max(1, 2.6 * (1 - k)), C, 6 - k * 4, (a) => k < 0.5 || Math.sin(a * 4 + 0.8) > k * 3 - 2.4);
      if (t < 0.28) {
        const l = 18 * ease.outBack(Math.min(1, t / 0.06)) * (1 - t / 0.28);
        sparkle(p, 0, 0, l, C[6], C[4], 0.8);
        for (const [x, y] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) p.line(x, y, x * l * 0.42, y * l * 0.42, C[5]);
      }
      ps.draw(p); lights.draw(p);
    },
  };
}
