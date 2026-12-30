// The arrow is in the ground, and thorns stand up all round it.
import { arrow, thorn, LEAF, BARK, SOIL, MOTE, floorRing, broken, clods, throwsUp, flash, fit, clamp, ease, Particles, Lights, P, Rng, TAU, LIE } from "./_thorn.js";
export const meta = { name: "Thorns", desc: "Eleven thorns shoot up out of the ground round an arrow, with leaves on them, stand, and sink back.", tags: ["ground", "impact", "8bits"], size: [80, 76], origin: [40, 50], duration: 0.66, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: LEAF, seed: 102 } };
export function create(o) {
  const C = fit(o.palette, 7), B = fit(BARK, 5), S = fit(SOIL, 5), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 20, sparks: MOTE }), lights = new Lights(), bits = clods(R, 9, 0, 0, 0, 0, { wide: 80, up: 150, big: 2.2 });
  lights.add(0, -4, 30, C[3], 0.5, 0.22);
  const all = Array.from({ length: 11 }, (_, i) => { const far = i % 2, a = ((i + R.range(-0.2, 0.2)) / 11) * TAU + 0.3, d = far ? R.range(16, 19) : R.range(8, 11), c = Math.cos(a), s = Math.sin(a); return { x: c * d, y: s * d * LIE, tall: (far ? R.range(9, 13) : R.range(14, 19)) * (s > 0.35 ? 0.72 : 1), wide: far ? 1.7 : 2.3, lean: c * R.range(4, 8), t0: d * 0.0014 - 0.012, life: R.range(0.44, 0.58), leaf: i % 3 ? 0 : c < 0 ? -1 : 1 }; }).sort((a, b) => a.y - b.y);
  for (let i = 0; i < 12; i++) ps.spawn(P.SPARK, R.range(-8, 8), -3, R.range(-110, 110), -R.range(40, 150), R.range(0.12, 0.3));
  let t = 0;
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    drawBack(p) { const u = t / 0.24; if (u < 1) floorRing(p, 0, 0, 7 + 15 * ease.outExpo(u), Math.max(1, 3 * (1 - u)), C, 6 - u * 4, broken(u, 6)); for (const l of all) if (l.y < 0) thorn(p, l, t, B, C); throwsUp(p, bits, t, S, 0, false); ps.draw(p, "back"); },
    draw(p) { const q = t < 0.2 ? Math.sin(t * 90) * (1 - t / 0.2) * 0.14 : 0; if (t < 0.46) arrow(p, 0, 0, 0.27 + q, -0.963); for (const l of all) if (l.y >= 0) thorn(p, l, t, B, C); const u = t / 0.09; if (u < 1) flash(p, 0, -2, 13 * (1 - u * 0.5), 7, C, 4, 6 - u * 2, 0.6); throwsUp(p, bits, t, S, 0, true); ps.draw(p, "front"); lights.draw(p); },
  };
}
