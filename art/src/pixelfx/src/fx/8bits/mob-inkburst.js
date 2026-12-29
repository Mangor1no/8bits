// The ink shade shoots up out of its pool: a crown of ink stands round it, breaks into drops, and falls.
import { Particles, Lights, P, Rng, fit, clamp, ease, TAU, LIE, spouts, throwsInk, ink, floorRing, broken, VIOLET, VSPARK } from "./_book.js";
export const meta = { name: "Ink burst", desc: "A crown of ink shoots up round it, breaks into drops and falls; a violet ring runs out.", tags: ["ground", "impact", "8bits"], size: [112, 108], origin: [56, 78], duration: 0.72, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: VIOLET, seed: 47 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 24, sparks: VSPARK }), lights = new Lights();
  lights.add(0, -6, 38, C[3], 0.65, 0.26);
  const tall = spouts(R, 11, 11, { near: 34, far: 66, lo: 150, hi: 225, big: 1.15, front: 0.52 }), low = spouts(R, 13, 17, { near: 46, far: 92, lo: 70, hi: 130, big: 0.85, front: 0.8 });
  const wave = Array.from({ length: 22 }, (_, i) => { const a = (i / 22) * TAU; return { c: Math.cos(a), s: Math.sin(a) * LIE, R: R.range(3, 4.6), k: R.range(0.86, 1.06) }; });
  for (let i = 0; i < 14; i++) { const a = R.range(0, TAU), v = R.range(50, 150); ps.spawn(P.SPARK, Math.cos(a) * 9, Math.sin(a) * 5 - 3, Math.cos(a) * v, Math.sin(a) * v * 0.5 - R.range(40, 130), R.range(0.14, 0.34)); }
  let t = 0;
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    drawBack(p) {
      const u = clamp(t / 0.34), r = 9 + 19 * ease.outCubic(u);
      if (u < 1) ink(p, wave.map((w) => ({ x: w.c * r * w.k, y: w.s * r * w.k, R: w.R * (1.1 - u * 0.75) })), C);
      if (u < 0.9) floorRing(p, 0, 0, 10 + 22 * ease.outExpo(u), Math.max(1, 3 * (1 - u)), C, 5.6 - u * 4, broken(u, 5));
      throwsInk(p, tall, t, C, -1); throwsInk(p, low, t, C, -1); ps.draw(p, "back");
    },
    draw(p) { throwsInk(p, low, t, C, 1); throwsInk(p, tall, t, C, 1); ps.draw(p, "front"); lights.draw(p); },
  };
}
