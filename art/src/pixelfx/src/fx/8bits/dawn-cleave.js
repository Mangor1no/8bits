// Let go of half-way: the sword comes down from over his head, and a crack of light runs on along the ground.
import { cut, over, dust, DAWN, P, clamp, smooth, ease, beside } from "./_lio.js";
const CRACK = 0.055, ZIG = [0, 2.6, -1.4, 3.2, -2.6, 0.8, -3, 1.8, -0.6, 2.2, 0], TALL = [0, 9, 0, 15, 0, 0, 12, 0, 8, 0, 5];   // no two teeth of it alike
const W = cut({
  name: "Dawn cleave", desc: "The sword comes down with all the light it had gathered; the ground opens ahead of it in a crack of light.", palette: DAWN, seed: 7, upright: true, size: [164, 156], origin: [82, 96], duration: 0.72, glint: 11, flicks: 14, shavings: 14,
  arcs: (deg, C) => [over(deg, { from: 122, to: 2, R: 24, W: 5, t0: 0.02, ramp: C.slice(0, 5) }), over(deg, { from: 150, to: -24, R: 37, W: 17, t0: -0.007, hot: 0.5, ramp: C, hold: 0.06, lines: [[7, 0.3, 0.95, 0.05], [12.5, 0.45, 0.98]] })],
  land({ ps, lights, R, C, f }) {
    for (const d of f.hidden ? [] : [20, 32, 44]) lights.add(f.x * d, f.y * d, f.away ? 15 : 24, C[3], f.away ? 0.2 : 0.45, 0.32);
    for (let i = 0; i < 24; i++) {
      const d = R.range(16, 48), v = R.range(60, 200);
      ps.spawn(P.SPARK, beside(R, f, f.x * d), f.y * d, f.x * R.range(0, 90) + R.range(-50, 50), -v, R.range(0.2, 0.46));
    }
    dust(R, ps, 9, f.x * 24, f.y * 24, 13, 0, 0, 3.8);
  },
  ground(p, { t, C, f }) {
    const u = t - CRACK;
    if (u < 0 || u > 0.55) return;
    const run = ease.outExpo(clamp(u / 0.12)), gone = smooth(0.16, 0.52, u), heat = 1 - gone, across = Math.abs(f.x) > 0.5;
    const pts = [];
    for (let i = 0; i <= 10; i++) { const q = i / 10, d = 13 + 38 * q, off = ZIG[i] * (1.15 - q * 0.4); pts.push([f.x * d + f.rx * off, f.y * d + f.ry * off, q]); }
    const line = (w, c) => { for (let i = 1; i < pts.length; i++) { const [x, y, q] = pts[i], [px, py, pq] = pts[i - 1]; if (q > run + 0.05 || pq < gone * 0.75) continue; const k = Math.max(0, Math.round(w * (1 - q * 0.7) * heat)); for (let e = -k; e <= k; e++) p.line(px + (across ? 0 : e), py + (across ? e : 0), x + (across ? 0 : e), y + (across ? e : 0), C[Math.max(0, Math.round(c - gone * 3))]); } };
    line(3, 1); line(2, 3); line(1, 5); line(0, 6);
    for (let i = 1; i < pts.length; i++) {
      const [x, y, q] = pts[i];
      if (q > run + 0.05) continue;
      if (!f.away || q > 0.35 && !f.hidden) p.glow(x, y, f.away ? 7 : 10, C[3], 0.24 * heat);
      for (let h = 0, top = f.hidden ? 0 : TALL[i] * heat * Math.min(1, u / 0.08); h < top; h++) for (let e = 0; e < (h < top * 0.45 ? 2 : 1); e++) p.px(x + e, y - h - 2, C[clamp(Math.round(6 - (h / top) * 4), 1, 6)]);   // light stands up out of it
    }
    for (const [i, side, long] of [[3, 1, 9], [6, -1, 8], [8, 1, 6]]) {              // and it forks
      const [x, y, q] = pts[i];
      if (q > run || q < gone * 0.75) continue;
      const l = long * heat, k = [x + f.x * l * 0.8 + f.rx * side * l, y + f.y * l * 0.8 + f.ry * side * l];
      p.line(x, y, k[0], k[1], (v) => C[clamp(Math.round(5 - v * 3 - gone * 2), 0, 6)]);
    }
  },
});
export const meta = W.meta, create = W.create;
