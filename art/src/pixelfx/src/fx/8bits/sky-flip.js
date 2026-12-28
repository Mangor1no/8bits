// Backflip: he throws himself back over his own head, and stars stay where he was. It is placed where he took off; deg is the way he looks, and he goes the other way.
import { STARS, GILT, four, links, floorRing, broken, h01, Particles, Lights, P, PF, Rng, fit, clamp, ease, TAU, rad, dust } from "./_stars.js";
const FAR = 40, OVER = 0.21, N = 7;
export const meta = { name: "Backflip", desc: "Dust and a ring where he takes off; a bow of stars, joined by a thin line, along the way he goes through the air.", tags: ["dash", "star", "8bits"], size: [152, 132], origin: [76, 78], duration: 0.72, loop: false, fps: 30, exportFps: 24, bg: "ground", views: true, dirs: 8, cues: {}, options: { palette: STARS, deg: 0, seed: 43 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed + Math.round(o.deg)), ps = new Particles({ rng: R, ground: () => 60, sparks: GILT }), lights = new Lights(), a = rad(o.deg), ux = -Math.cos(a), uy = -Math.sin(a);
  dust(R, ps, 13, 0, 1, 7, -ux * 60, -uy * 34, 3.8);
  for (let i = 0; i < 9; i++) { const b = a + R.range(-0.9, 0.9), v = R.range(40, 150); ps.spawn(P.SPARK, 0, 0, Math.cos(b) * v, Math.sin(b) * v * 0.6 - R.range(10, 40), R.range(0.12, 0.26)); }
  const aside = Math.abs(ux) < 0.3 ? 62 : 0, at = (q) => [ux * FAR * q + aside * q * (1 - q), uy * FAR * q - 5 - 122 * q * (1 - q)],          // (end-on it goes round beside him, or it is a line behind his back)
     stars = Array.from({ length: N }, (_, i) => { const q = 0.03 + (0.94 * i) / (N - 1), [x, y] = at(q), s = (h01(i + 5) - 0.5) * 7; return [x + s * 0.4, y + s, q * OVER, i]; });
  let t = 0;
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    drawBack(p) {
      const u = (t + 0.02) / 0.3, been = clamp((t + 0.03) / OVER); if (u < 1) floorRing(p, 0, 0, 5 + 19 * ease.outExpo(u), Math.max(1, 3 * (1 - u)), C, 6 - u * 4, broken(u));
      const tail = clamp((t - 0.05) / (OVER + 0.02)), n = 60;                                // the light he draws through the air
      for (let i = 0; i < n; i++) { const q = i / n; if (q > been || q < tail) continue; const [x, y] = at(q), k = (q - tail) / Math.max(0.05, been - tail), w = 2.6 * k; for (let b = -w; b <= w; b += 0.5) p.px(x + b * 0.4, y + b, C[clamp(Math.round(5.6 - (Math.abs(b) / Math.max(0.6, w)) * 2.6 - (1 - k) * 2), 1, 6)]); }
      const lit = stars.filter((s) => t + 0.02 > s[2]), old = clamp((t - 0.3) / 0.3);
      if (lit.length > 1 && old < 1) links(p, lit, 1, C, 3.6 - old * 2.6);
      for (const [x, y, t0, i] of lit) { const v = t + 0.02 - t0, l = (i % 2 ? 3 : 4.4) * (1 - clamp((v - 0.14) / 0.3)) * (v < 0.05 ? 1.4 : 0.85 + 0.2 * Math.sin(v * 40 + i)); if (l > 0.6) { four(p, x, y, l, C, 6 - clamp((v - 0.1) / 0.3) * 2.4); p.glow(x, y, 9, C[3], 0.3 * (1 - old)); } }
      ps.draw(p, "back"); ps.draw(p, "front");
    },
    draw() {},
  };
}
