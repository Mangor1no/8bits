// The shadow scarecrow is full of it, and it is as yellow as on the day it was cut.
import { P, clamp, TAU, LIE } from "./_mob.js";
export const STRAW = ["#6B3D20", "#B2782C", "#EAB746", "#FFEA9E"];
/** Straws that fly out of (x, y): each turns over in the air, comes down, and lies there for a moment. */
export const straws = (R, n, x, y, o = {}) => Array.from({ length: n }, (_, i) => {
  const a = ((i + R.range(-0.4, 0.4)) / n) * TAU, v = R.range(o.near ?? 40, o.far ?? 120);
  return { x: x + Math.cos(a) * (o.r ?? 4), y: y + Math.sin(a) * (o.r ?? 4) * LIE, vx: Math.cos(a) * v, vy: Math.sin(a) * v * LIE, up: R.range(o.lo ?? 60, o.hi ?? 170), long: R.range(2.4, 4.6), a: R.range(0, TAU), spin: R.range(-16, 16), t0: (o.t0 ?? 0) + R.range(0, 0.03), life: R.range(0.44, 0.66), tone: R.int(1, 3) };
});
export function flies(p, list, t, C, half = 0) {
  for (const s of list) {
    const u = t - s.t0, air = (s.up * 2) / 560; if (u <= 0 || u >= s.life) continue;
    const q = Math.min(u, air), g = s.y + s.vy * q, z = s.up * q - 280 * q * q; if (half && (g < 0 ? -1 : 1) !== half) continue;
    const a = s.a + s.spin * q, long = s.long * clamp((s.life - u) / 0.1), x = s.x + s.vx * q, c = Math.cos(a) * long, d = Math.sin(a) * long * (u < air ? 0.9 : 0.4), y = g - z;
    p.line(Math.round(x - c / 2), Math.round(y - d / 2) + 1, Math.round(x + c / 2), Math.round(y + d / 2) + 1, C[0]); p.line(Math.round(x - c / 2), Math.round(y - d / 2), Math.round(x + c / 2), Math.round(y + d / 2), C[s.tone]);
  }
}
export * from "./_mob.js";
