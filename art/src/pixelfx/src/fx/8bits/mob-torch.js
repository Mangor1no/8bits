// The dusk fox comes down nose first, with both its tails over it like torches: so there is fire all round.
import { Particles, Lights, P, Rng, fit, clamp, ease, TAU, LIE, floorRing, broken, flash, fumes, ringOf, DUSK, SPARKS } from "./_beast.js";
import { flame } from "./_fox.js";
export const meta = { name: "Like a torch", desc: "A ring of low flames jumps up round where it lands, sparks fly out of it.", tags: ["ground", "impact", "fire", "8bits"], size: [104, 92], origin: [52, 62], duration: 0.56, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: DUSK, seed: 121 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 20, sparks: SPARKS }), lights = new Lights(), puffs = ringOf(R, 12, 6, 17, { big: 0.8, long: 0.9 });
  const fire = Array.from({ length: 11 }, (_, i) => { const a = ((i + R.range(-0.25, 0.25)) / 11) * TAU, d = i % 2 ? 15 : 10.5, c = Math.cos(a), s = Math.sin(a); return { x: c * d, y: s * d * LIE, h: (i % 2 ? 11 : 15) * (s > 0.3 ? 0.72 : 1) * R.range(0.85, 1.15), lean: c * 5, t0: R.range(0, 0.04), life: R.range(0.28, 0.46), i }; }).sort((a, b) => a.y - b.y);
  lights.add(0, -5, 36, C[4], 0.7, 0.3);
  for (let i = 0; i < 24; i++) { const a = R.range(0, TAU), v = R.range(50, 160); ps.spawn(P.SPARK, Math.cos(a) * 6, Math.sin(a) * 3 - 3, Math.cos(a) * v, Math.sin(a) * v * 0.5 - R.range(50, 150), R.range(0.14, 0.36)); }
  for (let i = 0; i < 9; i++) { const a = R.range(0, TAU); ps.spawn(P.EMBER, Math.cos(a) * 11, Math.sin(a) * 6 - 4, Math.cos(a) * 20, -R.range(20, 70), R.range(0.3, 0.54), C[R.int(3, 5)]); }
  let t = 0;
  const burns = (p, half) => { for (const l of fire) { if ((l.y < 0 ? -1 : 1) !== half) continue; const u = (t - l.t0) / l.life; if (u > 0 && u < 0.94) flame(p, l.x, l.y, l.h * Math.sin(Math.PI * Math.min(1, u * 1.1 + 0.16)), 3.4, t, C, 6.4 - u * 3.4, l.i, l.lean); } };
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    drawBack(p) { const u = t / 0.24; if (u < 1) floorRing(p, 0, 0, 6 + 13 * ease.outExpo(u), Math.max(1, 3 * (1 - u)), C, 6 - u * 3.6, broken(u, 6)); fumes(p, puffs, t, C, { seed: 5, hot: 0.12 }); burns(p, -1); ps.draw(p, "back"); },
    draw(p) { const u = t / 0.08; if (u < 1) flash(p, 0, -3, 13 * (1 - u * 0.5), 7, C, 4, 6.4 - u * 2, 0.62); burns(p, 1); ps.draw(p, "front"); lights.draw(p); },
  };
}
