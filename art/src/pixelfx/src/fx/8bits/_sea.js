// The grey water of Saltmere, that still runs out of the net wraith's coat, and the net that he drowned in.
import { Particles, Lights, P, Rng, fit, clamp, smooth, ease, TAU, LIE, rad, facing, floorRing, broken, flash, clods, throwsUp, mass, noise2 } from "./_book.js";
export const SEA = ["#0e2c3e", "#17506a", "#1f7f8c", "#3fb0ac", "#7fdccb", "#d0f7ec", "#ffffff"];
export const WET = ["#0e2c3e", "#17506a", "#3fb0ac", "#a4e8da", "#ffffff"];                  // a drop of it
export const FOAM = ["#ffffff", "#d0f7ec", "#7fdccb", "#3fb0ac"];
export const CORD = ["#2a2234", "#85798D", "#BFB3B5", "#F1E8DA"], CORK = ["#6B3D20", "#B2782C", "#EAB746"];
/** The net, spread r px wide round (x, y): turn (rad), high: how far its middle stands over its rim, torn: how much of it is gone. half: -1 what lies beyond the middle, 1 what is on this side of it. */
export function net(p, x, y, r, turn, high, o = {}) {
  if (r < 2) return;
  const { half = 0, torn = 0, floats = 11, step = 7.4, seed = 1 } = o, K = fit(CORD, 4), G = fit(CORK, 3), c = Math.cos(turn), s = Math.sin(turn);
  const at = (u, v) => { const q = Math.min(1, (u * u + v * v) / (r * r)); return [x + u * c - v * s, y + (u * s + v * c) * LIE - high * (1 - q)]; };
  const cords = [], n = Math.floor((r - 1) / step), wild = (a) => 1 + 0.045 * Math.sin(a * 3 + seed) + 0.03 * Math.sin(a * 4 + seed * 2), slack = (q, i) => 1.1 * Math.sin(q * 0.24 + i * 1.7);
  for (let i = -n; i <= n; i++) for (const way of [0, 1]) { const w = i * step, L = Math.sqrt(Math.max(0, r * r - w * w)) * 0.98; let last = null; for (let k = 0; k <= 12; k++) { const q = -L + (2 * L * k) / 12, m = w + slack(q, i + way * 3), e = at(...(way ? [m, q] : [q, m])); if (last) cords.push([last, e, (Math.sin(i * 7.3 + k * 3.1 + way * 5) + 1) / 2]); last = e; } }
  const rim = Array.from({ length: 34 }, (_, i) => { const a = (i / 34) * TAU; return at(Math.cos(a) * r * wild(a), Math.sin(a) * r * wild(a)); });
  const on = (e) => !half || (e < y ? -1 : 1) === half;
  for (const [a, b, k] of cords) if (k >= torn && on((a[1] + b[1]) / 2)) p.line(Math.round(a[0]), Math.round(a[1]), Math.round(b[0]), Math.round(b[1]), K[a[1] + b[1] < 2 * y - high ? 3 : 2]);
  for (const [dy, tone] of [[1, 0], [0, 3]]) rim.forEach((a, i) => { const b = rim[(i + 1) % 34]; if (on(a[1]) && ((i * 7) % 34) / 34 >= torn) p.line(Math.round(a[0]), Math.round(a[1]) + dy, Math.round(b[0]), Math.round(b[1]) + dy, K[tone]); });
  for (let i = 0; i < floats; i++) { const a = rim[Math.round((i / floats) * 34) % 34]; if (!on(a[1]) || i / floats < torn * 0.9) continue; const X = Math.round(a[0]), Y = Math.round(a[1]); for (let j = -1; j <= 1; j++) for (let k = -1; k <= 1; k++) p.px(X + k, Y + j, j === 1 || k === 1 ? G[0] : j === -1 && k === -1 ? G[2] : G[1]); }
}
/** Drops of water. */
export const drops = (R, n, r, o = {}) => clods(R, n, 0, 0, 0, 0, { wide: o.wide ?? 90, up: o.up ?? 150, big: o.big ?? 2.2 }).map((d, i) => { const a = ((i + R.range(-0.3, 0.3)) / n) * TAU; return { ...d, x: Math.cos(a) * r, y: Math.sin(a) * r * LIE, vx: d.vx * 0.4 + Math.cos(a) * (o.out ?? 24), vy: d.vy * 0.4 + Math.sin(a) * (o.out ?? 24) * LIE, t0: o.t0 ?? 0, life: R.range(0.3, 0.5) }; });
export { Particles, Lights, P, Rng, fit, clamp, smooth, ease, TAU, LIE, rad, facing, floorRing, broken, flash, clods, throwsUp, mass, noise2 };
