// Both hind feet of a hare, and all of the hare behind them.
import { Particles, Lights, P, Rng, fit, clamp, ease, TAU, LIE, clods, throwsUp, floorRing, broken, flash, facing, fumes, ringOf, DUSK, SPARKS, SOIL } from "./_beast.js";
import { streak } from "./_stars.js";
export const meta = { name: "Double kick", desc: "Two hard flashes side by side, and streaks that go on ahead of them.", tags: ["impact", "8bits"], size: [124, 108], origin: [62, 66], duration: 0.4, loop: false, fps: 30, exportFps: 24, bg: "ground", views: true, dirs: 8, cues: {}, options: { palette: DUSK, deg: 0, seed: 119 } };
export function create(o) {
  const C = fit(o.palette, 7), S = fit(SOIL, 5), R = new Rng(o.seed + Math.round(o.deg)), f = facing(o.deg), ps = new Particles({ rng: R, ground: () => 26, sparks: SPARKS }), lights = new Lights(), X = f.x * 19, Y = f.y * 19;
  const feet = [-1, 1].map((s) => [X + f.rx * 6 * s + (f.side ? f.side * s * 2 : 0), Y + f.ry * 6 * s - 9 - (f.side ? s : 0), s > 0 ? 0 : 0.025]), bits = clods(R, 8, X * 0.3, Y * 0.3, f.x * 90, f.y / LIE * 90, { wide: 30, up: 120, big: 2 }), puffs = ringOf(R, 10, 5, 15, { big: 0.74, long: 0.8 }).map((q) => ({ ...q, x: q.x + X, y: q.y + Y }));
  lights.add(X, Y - 9, 26, C[4], 0.5, 0.16);
  for (let i = 0; i < 16; i++) { const a = R.range(-0.7, 0.7), v = R.range(90, 250), c = Math.cos(a) * f.x + Math.sin(a) * f.rx, d = Math.cos(a) * f.y + Math.sin(a) * f.ry; ps.spawn(P.SPARK, X, Y - 9, c * v, d * v - R.range(0, 50), R.range(0.1, 0.26)); }
  let t = 0;
  const hits = (p) => {
    for (const [x, y, late] of feet) { const u = (t - late) / 0.13; if (u <= 0 || u >= 1) continue; flash(p, x, y, (11 - 3 * u) * (1 - u * 0.4), 6, C, late ? 5 : 2, 6.6 - u * 2.2, 0.86); }
    for (const [a, far, late] of [[-0.55, 21, 0.03], [-0.2, 29, 0.01], [0.2, 29, 0.02], [0.55, 21, 0.035]]) { const u = (t - late) / 0.17; if (u <= 0 || u >= 1) continue; const c = Math.cos(a) * f.x + Math.sin(a) * f.rx, d = Math.cos(a) * f.y + Math.sin(a) * f.ry, r0 = 8 + far * clamp(u * 1.5 - 0.4), r1 = 8 + far * clamp(u * 2.6); streak(p, X + c * r0, Y - 9 + d * r0, X + c * r1, Y - 9 + d * r1, 0.6, 3.2 * (1 - u * 0.6), C, 6.2 - u * 2.8); }
  };
  return {
    update(dt) { t += dt; ps.update(dt); lights.update(dt); },
    drawBack(p) { const u = t / 0.22; if (u < 1) floorRing(p, X, Y, 5 + 13 * ease.outExpo(u), Math.max(1, 2.6 * (1 - u)), C, 5.6 - u * 3.6, broken(u, 5)); fumes(p, puffs, t, C, { seed: 7, hot: 0.04 }); throwsUp(p, bits, t, S, 0, false); if (f.away) { hits(p); ps.draw(p, "front"); } },
    draw(p) { throwsUp(p, bits, t, S, 0, true); if (!f.away) { hits(p); ps.draw(p, "front"); } if (!f.hidden) lights.draw(p); },
  };
}
