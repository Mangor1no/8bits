// An arrow that has missed stands in the ground, hums, and puts out three thorns.
import { arrow, thorn, LEAF, BARK, SOIL, MOTE, clods, throwsUp, fit, Particles, Lights, P, Rng, LIE } from "./_thorn.js";
export const meta = { name: "Arrow, stuck", desc: "It hits the ground at a slant and quivers; three small thorns grow at its foot; it sinks away.", tags: ["impact", "8bits"], size: [52, 52], origin: [26, 32], duration: 0.6, loop: false, fps: 30, exportFps: 24, bg: "ground", views: true, dirs: 8, cues: {}, options: { palette: LEAF, deg: 0, seed: 103 } };
export function create(o) {
  const C = fit(o.palette, 7), B = fit(BARK, 5), S = fit(SOIL, 5), R = new Rng(o.seed + Math.round(o.deg)), ps = new Particles({ rng: R, ground: () => 14, sparks: MOTE }), lights = new Lights(), a = (o.deg * Math.PI) / 180, x = Math.cos(a), y = Math.sin(a), bits = clods(R, 6, 0, 0, x * 40, y * 40, { wide: 34, up: 110, big: 1.8 });
  lights.add(0, -3, 18, C[3], 0.4, 0.16); for (let i = 0; i < 7; i++) ps.spawn(P.SPARK, 0, -2, x * R.range(0, 90) + R.range(-60, 60), y * 40 - R.range(30, 110), R.range(0.1, 0.24));
  const all = [[-5, 1, 6, -2], [5, 0, 7, 3], [1, 3, 5, 1]].map(([X, Y, tall, lean], i) => ({ x: X, y: Y, tall, wide: 1.3, lean, t0: 0.05 + i * 0.03, life: 0.4, leaf: 0 })); let t = 0;
  return { update(dt) { t += dt; ps.update(dt); lights.update(dt); }, drawBack(p) { throwsUp(p, bits, t, S, 0, false); }, draw(p) { const q = t < 0.26 ? Math.sin(t * 100) * (1 - t / 0.26) * 0.16 : 0, ux = -x * 0.72 + q * (Math.abs(y) + 0.3), uy = -y * 0.4 - 0.62, l = Math.hypot(ux, uy); if (t < 0.5) arrow(p, 0, 1, ux / l, uy / l, 12); for (const s of all) thorn(p, s, t, B, C); throwsUp(p, bits, t, S, 0, true); ps.draw(p); lights.draw(p); } };
}
