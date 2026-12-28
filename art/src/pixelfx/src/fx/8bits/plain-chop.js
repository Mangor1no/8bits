// The third: he jumps, comes down with all he has, and most of it goes into the ground.
import { cut, over, rolls, clods, throwsUp, crack, cracks, fit, clamp, smooth, ease, P, LIE, STEEL, EARTH, GLINT } from "./_plain.js";
const HITS = 0.07, FAR = 25;                        // when its point is in the ground, and how far ahead of him that is
const W = cut({
  name: "Plain chop", desc: "Straight down from as high as he can jump, and into the ground: it cracks, earth rolls away to both sides and clods fly.", palette: STEEL, sparks: GLINT, seed: 6, upright: true, size: [164, 156], origin: [82, 96], duration: 0.8, glint: 9, flicks: 0, shavings: 8,
  arcs: (deg, C) => [over(deg, { from: 152, to: -26, R: 39, W: 14, up: 16, t0: -0.007, sweep: 0.075, hot: 0.35, ramp: C, hold: 0.04, lines: [[6, 0.3, 0.95, 0.05], [11, 0.45, 0.98]] })],
  land({ ps, R, C, f, lights }) {
    const x = f.x * FAR, y = f.y * FAR, side = (k, q) => [f.rx * k * q, f.ry * k * q];
    f.soil = fit(EARTH, 5); f.t0 = HITS;
    f.puffs = [-1, 1].flatMap((k) => Array.from({ length: 22 }, (_, i) => { const q = (i + R.range(0, 0.9)) / 22, [a, b] = side(k, 5 + 28 * q); return { x: x + side(k, 3)[0], y: y + side(k, 3)[1], dx: a + f.x * R.range(-5, 13) * (1 - q * 0.5), dy: b + f.y * R.range(-5, 13) * (1 - q * 0.5), R: 6.2 - 3 * q + R.range(-0.9, 0.9), up: R.range(0.5, 6.5) * (1 - q * 0.6), t0: HITS - 0.03 + 0.05 * q, life: R.range(0.4, 0.56) - 0.1 * q }; }));
    if (!f.hidden) for (let i = 0; i < 10; i++) ps.spawn(P.SPARK, x, y, R.range(-90, 90) + f.x * 40, -R.range(70, 190), R.range(0.14, 0.3));
    f.bits = clods(R, 14, x, y, f.x * 70, f.y * 70, { wide: 104, up: 200, big: 2.3, t0: HITS });
    f.lines = [0, 0.7, -0.75, 1.9, -2.05].map((off, i) => { const a = Math.atan2(f.y / LIE, f.x) + off; return crack(R, x, y, Math.cos(a), Math.sin(a) * LIE, i ? 15 + R.range(0, 5) : 24, i ? 4 : 5); });
    if (!f.hidden) lights.add(x, y, 22, C[4], 0.42, 0.16);
  },
  ground(p, { t, C, f }) {
    if (!f.lines) return;
    const u = t - HITS, run = ease.outExpo(clamp(u / 0.1)), gone = smooth(0.34, 0.7, u);
    if (u > 0) for (const pts of f.lines) { const n = pts.length - 1; for (let i = 1; i <= n; i++) { const q = i / n; if (q > run + 0.02 || q < gone * 1.05) continue; const [a, b] = pts[i - 1], [c, d] = pts[i]; if (q < 0.8) p.line(a, b + 1, c, d + 1, f.soil[1]); p.line(a, b, c, d, f.soil[0]); } }
    throwsUp(p, f.bits, t, f.soil, 0, false); rolls(p, f.puffs, t, C, 4); throwsUp(p, f.bits, t, f.soil, 0, true);
  },
});
export const meta = W.meta, create = W.create;
