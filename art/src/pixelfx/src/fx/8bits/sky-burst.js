// Starburst: the Mark on somebody bursts, as a Starshot or a Comet Draw meets it.
import { STARS, GILT, HIGH, four, floorRing, links, hanging, broken, h01, Particles, Lights, P, Rng, fit, clamp, ease, TAU, LIE, loop, dust } from "./_stars.js";
export const meta = { name: "Starburst", desc: "The Mark over them bursts: a star with eight long points, two rings, and for a moment the stars that fly off are joined by lines, like a picture in the sky.", tags: ["impact", "star", "8bits"], size: [168, 160], origin: [84, 98], duration: 0.8, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: { hit: 0 }, options: { palette: STARS, deg: 0, seed: 31 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 30, sparks: GILT }), lights = new Lights();
  lights.add(0, -HIGH, 62, C[3], 0.85, 0.3);
  for (let i = 0; i < 40; i++) { const a = R.range(0, TAU), v = R.range(100, 320); ps.spawn(P.SPARK, 0, -HIGH, Math.cos(a) * v, Math.sin(a) * v * 0.8 - R.range(0, 40), R.range(0.16, 0.4)); }
  for (let i = 0; i < 26; i++) { const a = R.range(0, TAU), v = R.range(20, 100); ps.spawn(P.MOTE, Math.cos(a) * 6, -HIGH + Math.sin(a) * 5, Math.cos(a) * v, Math.sin(a) * v * 0.7 - 16, R.range(0.3, 0.6), C[R.int(3, 5)], R.range(0.8, 1.5)); }
  dust(R, ps, 12, 0, 1, 10, 0, 0, 3.8);
  const N = 9, out = Array.from({ length: N }, (_, i) => { const a = (i / N) * TAU + 0.4 + 0.3 * (h01(i + 3) - 0.5), r = 38 * (i % 2 ? 0.62 : 1) * (0.9 + 0.3 * h01(i + 13)); return [Math.cos(a) * r, -HIGH + Math.sin(a) * r * 0.86]; });
  let t = 0;
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    drawBack(p) { const u = (t + 0.02) / 0.36; if (u < 1) floorRing(p, 0, 0, 10 + 44 * ease.outExpo(u), Math.max(1, 5 * (1 - u)), C, 6 - u * 4, broken(u)); ps.draw(p, "back"); },
    draw(p) {
      const u = (t + 0.02) / 0.3, go = ease.outExpo(clamp((t + 0.01) / 0.16)), at = out.map(([x, y]) => [x * go, -HIGH + (y + HIGH) * go]), old = clamp((t - 0.2) / 0.36);
      if (u < 1) loop(p, (a, r) => [Math.cos(a) * r, -HIGH + Math.sin(a) * r * 0.86], 8 + 36 * ease.outExpo(u), Math.max(1, 4.6 * (1 - u)), C, 6 - u * 4, broken(u, 5, 0.3, 0.9));
      if (t > 0.05 && old < 1) links(p, at, clamp((t - 0.05) / 0.1), C, 4.4 - old * 3.4, true);
      at.forEach(([x, y], i) => { const l = (i % 2 ? 3 : 4.6) * (1 - clamp((t - 0.3 - 0.03 * i) / 0.22)); if (l > 0.6) { four(p, x, y, l, C, 6 - old * 2); p.glow(x, y, 8, C[3], 0.3 * (1 - old)); } });
      if (t < 0.2) { const k = t / 0.2, l = 33 * ease.outBack(clamp((t + 0.02) / 0.04)) * (1 - k); four(p, 0, -HIGH, l * 0.7, C, 4, Math.PI / 4, 1); four(p, 0, -HIGH, l, C); }
      ps.draw(p, "front"); lights.draw(p);
    },
  };
}
