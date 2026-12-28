// The Forge Titan goes up, with all the fire that it was given.
import { weight, mass, flash, jet, fly, nails, soil, scorch, Particles, P, Rng, clamp, smooth, ease, TAU, LIE, FSPARK, SOOT, Lights } from "./_titan.js";
const W = weight({ name: "The Titan goes up", desc: "All of its fire at once: a pillar that stands as high as a house, fire that rolls out over the ground, burning iron all round.", r: 76, n: 12, hot: 1.6, rings: 3, clods: 16, dust: 0, big: 9, life: 0.95, duration: 1.12, seed: 73, up: 190 });
export const meta = W.meta;
export function create(o) {
  const fx = W.create(o), C = fx.C, R = new Rng(o.seed + 3), ps = new Particles({ rng: R, ground: () => R.range(4, 44), sparks: FSPARK }), lights = new Lights(), iron = nails(R, 24, 92, 26); let t = 0;
  const body = Array.from({ length: 20 }, (_, i) => { const a = i * 2.39996, d = Math.sqrt((i + 0.5) / 20); return { x: Math.cos(a) * d * 26, y: -26 + Math.sin(a) * d * 20, vx: Math.cos(a) * d * 20, vy: Math.sin(a) * d * 12 - 12, R: R.range(14, 20), t0: R.range(0, 0.03), life: R.range(0.56, 0.86), hot: R.range(-0.4, 0.4) }; });
  const pillar = Array.from({ length: 16 }, (_, i) => ({ x: R.range(-9, 9), y: -30, vx: R.range(-17, 17), vy: -R.range(30, 104) * (0.7 + 0.3 * (i % 2)), R: R.range(8, 14), t0: R.range(0, 0.08), life: R.range(0.42, 0.74), hot: R.range(-0.3, 0.6) }));
  const floor = Array.from({ length: 30 }, (_, i) => { const a = ((i + R.range(-0.4, 0.4)) / 30) * TAU, d = R.range(44, 74); return { x: Math.cos(a) * 14, y: Math.sin(a) * 14 * LIE - 4, vx: Math.cos(a) * d, vy: Math.sin(a) * d * LIE, R: R.range(8, 13), t0: R.range(0, 0.05), life: R.range(0.46, 0.76), hot: R.range(-0.9, 0) }; });
  const live = (list, keep = () => true) => { const got = []; for (const l of list) { const u = (t + 0.03 - l.t0) / l.life; if (u < 0 || u >= 1 || !keep(l)) continue; const g = 1 - (1 - u) ** 2.8; got.push({ x: l.x + l.vx * g, y: l.y + l.vy * g - 20 * u * u, R: l.R * (0.62 + 0.55 * g), w: 1 - smooth(0.4, 1, u) * 0.96, heat: 7.8 * (1 - clamp(u / 0.84) ** 1.15) + l.hot }); } return got; };
  lights.add(0, -28, 104, C[3], 0.85, 0.3); lights.add(0, -28, 60, C[5], 0.5, 0.14);
  for (let i = 0; i < 70; i++) { const a = R.range(0, TAU), v = R.range(80, 380); ps.spawn(P.SPARK, 0, -26, Math.cos(a) * v, Math.sin(a) * v * 0.7 - R.range(40, 190), R.range(0.24, 0.62)); }
  for (let i = 0; i < 24; i++) { const a = R.range(0, TAU), v = R.range(70, 210); ps.spawn(P.GRIT, Math.cos(a) * 24, -26 - R.range(0, 22), Math.cos(a) * v, -R.range(70, 230), 1, i % 3 ? SOOT[1] : SOOT[3], i % 4 ? 2 : 3, 0.05 + R.range(0, 0.05)); }
  const rays = Array.from({ length: 15 }, (_, i) => [((i + R.range(-0.3, 0.3)) / 15) * TAU, R.range(58, 92)]);
  return {
    update(dt) { t += dt; fx.update(dt); ps.update(dt); lights.update(dt); },
    drawBack(p) { const gone = smooth(0.7, 1.1, t); if (gone < 1) scorch(p, 46 * (0.7 + 0.3 * clamp(t / 0.06)), 1 - t / 0.8, gone, C, o.seed); fx.drawBack(p); fly(p, iron, t, C, -1); mass(p, live(floor, (l) => l.vy < 0), t, C, { seed: o.seed, up: 1.3, thin: 0.14, flow: 100, light: 0.05 }); ps.draw(p, "back"); },
    draw(p) {
      const k = Math.floor(t * 24 + 0.01);
      mass(p, [...live(pillar), ...live(body)], t, C, { seed: o.seed + 1, up: 1.5, thin: 0.14, flow: 130, wild: 4, light: 0.05 }); mass(p, live(floor, (l) => l.vy >= 0), t, C, { seed: o.seed + 2, up: 1.3, thin: 0.14, flow: 100, light: 0.05 });
      if (k < 4) for (const [a, l] of rays) { const from = [18, 34, 50, 64][k], to = l * [0.86, 1.1, 1.24, 1.3][k]; if (to > from) p.line(Math.cos(a) * from, -26 + Math.sin(a) * from * 0.86, Math.cos(a) * to, -26 + Math.sin(a) * to * 0.86, C[[6, 5, 4, 3][k]]); }
      if (k < 3) flash(p, 0, -26, [70, 54, 30][k], 13, C, o.seed + k, [6, 6, 5][k], 0.92);
      fly(p, iron, t, C, 1); fx.draw(p); ps.draw(p, "front"); lights.draw(p);
    },
  };
}
