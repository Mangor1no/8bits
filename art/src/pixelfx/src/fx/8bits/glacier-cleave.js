// Glacier Cleave, the Breaker's first Art: the axe once round him from one side to the other with all he has. The light goes out as far as it strikes, the ground cracks in a fan, and there the wall stands up (frost-wall).
import { cut, round, crack, cracks, frozen, rad, dust, Rng, FROSTED, LIE, clamp, smooth, ease } from "./_lio.js";
const SWEEP = 0.085, plans = {};
const fan = (deg) => plans[deg] ??= (() => {           // five that break, each with a branch
  const R = new Rng(60 + deg), out = [];
  for (const a of [-78, -40, 4, 42, 80]) { const b = rad(deg + a + R.range(-8, 8)), x = Math.cos(b), y = Math.sin(b) * LIE, c = crack(R, x * 20, y * 20, x, y, R.range(24, 34), 6, 0.8), [bx, by] = c[2 + (out.length % 2)], w = b + (out.length % 4 ? 0.8 : -0.8); out.push(c, crack(R, bx, by, Math.cos(w), Math.sin(w) * LIE, R.range(9, 14), 3, 0.7)); }
  return out;
})();
const W = cut({
  area: true, name: "Glacier cleave", desc: "The axe goes round with all he has: a great crescent of ice, and the ground freezes and cracks as far as it strikes.", palette: FROSTED, sparks: ["#ffffff", "#dcfbff", "#a6ecff", "#62c8f4"], seed: 14, size: [196, 160], origin: [98, 92], duration: 0.7,
  round: true, glint: 12, flicks: 16, shavings: 34,
  arcs: (deg, C) => [round(deg, { true: true, from: -86, to: 92, R: 35, W: 7, t0: 0.02, sweep: SWEEP, trail: 0.16, ramp: C.slice(0, 6), up: 10, k: 0.05 }),
    round(deg, { true: true, from: -102, to: 104, R: 61, W: 27, t0: -0.005, sweep: SWEEP, hold: 0.07, trail: 0.24, hot: 0.36, ramp: C, up: 8, k: 0.04, lines: [[9, 0.2, 0.95, 0.06], [17, 0.35, 0.99, 0.02], [25, 0.45, 0.9, 0.06]] })],
  ground(p, { t, C, f }) {
    const run = ease.outCubic(clamp((t - 0.02) / 0.12)), gone = smooth(0.34, 0.68, t), fx = f.x, fy = f.y / LIE;
    if (run > 0) frozen(p, 54 * (0.3 + 0.7 * run), gone, C, (x, y, n) => { const d = Math.hypot(x, y), a = (x * fx + y * fy) / Math.max(1, d); return d > 12 + n * 2 && a > -0.12 + n * 0.08; });
    cracks(p, fan(((Math.round(Math.atan2(fy, fx) * 180 / Math.PI) % 360) + 360) % 360), run, gone, C);
  },
  land({ ps, R, f }) { dust(R, ps, 14, f.x * 34, f.y * 34, 26, f.x * 30, f.y * 30, 3.8); },
});
export const meta = W.meta, create = W.create;
