// The second: the staff comes round level from his left, and three sparks fly off its head as it passes before him.
import { round, crescent, fitted } from "./_lio.js";
import { fling, bolt, strike, crackle, four, clamp, ease, rad, facing, fit, Rng, VOLT, LIE } from "./_volt.js";
const UP = 11, R0 = 23, F = fling({ name: "Spark Fan", desc: "The head of his staff draws a band of light round him, and lightning jumps off it ahead.", big: 0.8, arcs: 3, reach: 20, spread: 0.36, duration: 0.42, size: [140, 124], origin: [70, 76], seed: 14,
  mouth: Object.fromEntries([0, 45, 90, 135, 180, 225, 270, 315].map((d) => [d, [Math.cos(rad(d)) * R0, Math.sin(rad(d)) * R0 * LIE - UP]])) });
export const meta = F.meta;
export function create(o) {
  const fx = F.create(o), C = fit(o.palette, 7), f = facing(o.deg), R = new Rng(o.seed * 3 + o.deg), s = fitted(round(o.deg, { true: 1, from: -122, to: o.deg === 0 ? 12 : 66, R: 31, W: 9, up: 13, ahead: 1, ramp: C, t0: -0.045, sweep: 0.05, hold: 0.085, trail: 0.17, hot: 0.35, lines: [[4, 0.25, 0.98], [8, 0.42, 0.9, 0.04]] }));
  const at = (a, q) => [Math.cos(rad(o.deg + a)) * q, Math.sin(rad(o.deg + a)) * q * LIE - UP], jumps = [0, 1, 2].map((k) => [-96, -62, -30, 34, 58].map((a) => { const b = a + R.range(-10, 10), [x0, y0] = at(b, 25), [x1, y1] = at(b + R.range(-8, 14), 25 + R.range(9, 17) * (k ? 0.75 : 1)); return bolt(R, x0, y0, x1, y1, { step: 5, forks: 0.2 }); }));
  let t = 0;
  const off = (p, half) => { const k = Math.floor(t * 24 + 0.01); if (k < 4) for (const b of jumps[k % 3]) if ((b.pts[0][1] + UP < 0 ? -1 : 1) === half) strike(p, b, k < 2 ? 1.7 : 0.9, 0.4, C, { cool: k > 2 ? 1 : 0, worn: k > 2 ? 0.3 : 0, light: 0.14 }); };
  const dark = (p, draw) => { const glow = p.glow; if (f.away) p.glow = () => {}; draw(); p.glow = glow; };         // (seen from behind: no light on his back or his hair)
  return {
    update(dt) { t += dt; fx.update(dt); },
    drawBack(p) { dark(p, () => { crescent(p, s, t, -1); off(p, -1); }); fx.drawBack(p); },
    draw(p) { dark(p, () => { crescent(p, s, t, 1); off(p, 1); }); fx.draw(p); },
  };
}
