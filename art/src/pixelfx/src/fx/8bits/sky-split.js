// Split Arrow: his arrow breaks on whoever it meets, and three go on from there.
import { STARS, GILT, HIGH, four, streak, hanging, broken, Particles, Lights, P, Rng, fit, clamp, ease, TAU, rad, loop } from "./_stars.js";
export const meta = { name: "Split Arrow hit", desc: "The arrow breaks like a star of glass: three points of light go on from it, splinters fly.", tags: ["impact", "star", "8bits"], size: [132, 120], origin: [66, 74], duration: 0.42, loop: false, fps: 30, exportFps: 24, bg: "ground", views: true, dirs: 8, cues: { hit: 0 }, options: { palette: STARS, deg: 0, seed: 27 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed + Math.round(o.deg)), ps = new Particles({ rng: R, ground: () => 26, sparks: GILT }), lights = new Lights(), a = rad(o.deg), stars = [];
  lights.add(0, -HIGH, 28, C[3], 0.5, 0.16);
  for (let i = 0; i < 14; i++) { const b = a + R.range(-0.9, 0.9), v = R.range(70, 240); ps.spawn(P.SPARK, 0, -HIGH, Math.cos(b) * v, Math.sin(b) * v, R.range(0.12, 0.28)); }
  for (let i = 0; i < 5; i++) { const b = a + R.range(-1.2, 1.2), r = R.range(9, 24); stars.push([Math.cos(b) * r, -HIGH + Math.sin(b) * r, i * 0.02, R.range(0.2, 0.36), R.range(1.8, 3.2)]); }
  let t = 0;
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    draw(p) {
      const go = clamp((t + 0.03) / 0.05), gone = clamp((t - 0.05) / 0.1), u = (t + 0.02) / 0.2;
      if (u < 1) loop(p, (b, q) => [Math.cos(b) * q, -HIGH + Math.sin(b) * q * 0.86], 4 + 11 * ease.outExpo(u), Math.max(1, 2.4 * (1 - u)), C, 6 - u * 4, broken(u));
      if (gone < 1) for (const off of [-30, 0, 30]) { const b = a + rad(off), x = Math.cos(b), y = Math.sin(b), far = off ? 30 : 34; streak(p, x * far * gone, -HIGH + y * far * gone, x * far * go, -HIGH + y * far * go, 4.4, 1.2, C, 6, 0.4); four(p, x * far * go, -HIGH + y * far * go, 5 * (1 - gone), C); }
      if (t < 0.13) { const l = 12 * ease.outBack(clamp((t + 0.02) / 0.04)) * (1 - t / 0.13); four(p, 0, -HIGH, l, C); }
      hanging(p, stars, t, C); ps.draw(p); lights.draw(p);
    },
  };
}
