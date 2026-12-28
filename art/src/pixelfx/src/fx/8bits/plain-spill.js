// Let go of: he brings it down as he would any sword, and all of that light falls out of it at once, over the ground, much further than he had thought.
import { cut, over, fit, clamp, smooth, ease, loop, dust, Rng, P, PF, TAU, LIE, DAWN } from "./_plain.js";
const HITS = 0.07, FAR = 27, WIDE = 40;             // when it falls out, how far ahead of him, how far it runs
const W = cut({
  name: "Plain spill", desc: "The sword comes down and its light falls out of it: a flash, a ring that runs over the ground, and a swarm of little lights that hang in the air and go out.", palette: DAWN, seed: 7, upright: true, round: true, size: [196, 172], origin: [98, 104], duration: 1, glint: 14, flicks: 14, shavings: 12,
  arcs: (deg, C) => [over(deg, { from: 112, to: 4, R: 27, W: 5, up: 15, t0: 0.02, ramp: C.slice(0, 5) }), over(deg, { from: 152, to: -26, R: 40, W: 16, up: 18, t0: -0.007, sweep: 0.07, hot: 0.55, ramp: C, hold: 0.06, lines: [[7, 0.3, 0.95, 0.05], [12.5, 0.45, 0.98]] })],
  land({ ps, lights, R, C, f }) {
    const x = f.x * FAR, y = f.y * FAR;
    lights.add(x, y, f.hidden ? 26 : 62, C[3], f.away ? 0.34 : 0.62, 0.3);
    for (let i = 0; i < 34; i++) { const a = R.range(0, TAU), v = R.range(60, 230); ps.spawn(P.SPARK, x, y - 2, Math.cos(a) * v, Math.sin(a) * v * LIE - R.range(10, 90), R.range(0.16, 0.4), undefined, 1, 0, PF.BACK); }
    f.flies = Array.from({ length: 26 }, (_, i) => { const a = R.range(0, TAU), d = WIDE * Math.sqrt(R.range(0.06, 1)); return { x: x + Math.cos(a) * d, y: y + Math.sin(a) * d * LIE, up: R.range(5, 26), t0: HITS + R.range(0.02, 0.14) + (d / WIDE) * 0.05, life: R.range(0.42, 0.84), s: R.range(0, TAU), big: i % 3 === 0 }; });
    f.rays = Array.from({ length: 13 }, (_, i) => ({ a: (i / 13) * TAU + R.range(-0.14, 0.14), l: R.range(0.62, 1) }));
  },
  ground(p, { t, C, f }) {                           // (round: the ring runs past him, so all of it lies under him)
    const u = t - HITS; if (!f.rays || u < -0.02) return;
    const x = f.x * FAR, y = f.y * FAR, k = clamp((u + 0.02) / 0.3), run = ease.outExpo(k), hot = 1 - smooth(0.05, 0.34, u);
    if (hot > 0) for (const { a, l } of f.rays) { const r1 = WIDE * l * run, r0 = r1 * smooth(0.02, 0.32, u) * 0.92; if (r1 - r0 < 1.5) continue; const c = Math.cos(a), s = Math.sin(a) * LIE; p.line(x + c * r0, y + s * r0, x + c * r1, y + s * r1, (v) => C[clamp(Math.round(6.4 - v * 2.6 - (1 - hot) * 3), 1, 6)]); if (l > 0.78 && hot > 0.4) p.line(x + c * r0, y + s * r0 + 1, x + c * r1 * 0.7, y + s * r1 * 0.7 + 1, C[4]); }
    if (k < 1) loop(p, (a, r) => [x + Math.cos(a) * r, y + Math.sin(a) * r * LIE], 9 + (WIDE - 4) * run, Math.max(1, 5 * (1 - k)), C, 6.6 - k * 4.6, (a) => k < 0.5 || Math.sin(a * 7 + 1) > k * 3 - 2.3);
    if (hot > 0.05 && !f.hidden) p.glow(x, y, 30 * run + 8, C[3], 0.4 * hot);
    for (const b of f.flies) { const v = (t - b.t0) / b.life; if (v <= 0 || v >= 1) continue; const X = b.x + Math.sin(b.s + v * 5) * 2.4, Y = b.y - 2 - b.up * ease.outCubic(v), h = clamp(6 - v * 4.6 + Math.sin(b.s + v * 21) * 0.9, 1, 6); p.px(X, Y, C[Math.round(h)]); if (b.big && v < 0.7) { p.px(X + 1, Y, C[Math.round(Math.max(1, h - 1))]); p.px(X, Y - 1, C[Math.round(Math.max(1, h - 1))]); } p.glow(X, Y, 5, C[3], 0.26 * (1 - v)); }
  },
});
export const meta = W.meta, create = W.create;
