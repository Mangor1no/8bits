// What his sword leaves behind before he has a class. It is plain steel, so its light is the day's: white at the edge, cool behind it. He swings too far and hits the ground a lot: that is earth, it flies up in clods
// and rolls away low. Only when he holds a blow back there is another light in it, a warm one, and he is as surprised as anybody.
import { clamp, smooth, TAU, LIE } from "./_lio.js";
import { mass } from "./_forge.js";
import { DUST } from "./_titan.js";
export const STEEL = ["#2f3658", "#56628e", "#8896c2", "#b8c6e6", "#dfe8f8", "#f8fbff", "#ffffff"];
export const EARTH = ["#3a2420", "#5e3c2c", "#86593c", "#ab7a50", "#cba06e"];
export const GLINT = ["#ffffff", "#f8fbff", "#dfe8f8", "#8896c2"];                               // what flies off steel

/** Earth that rolls away over the ground, low, as one mass, and tears as it settles: puffs = [{ x, y, dx, dy, R, up, t0, life }], dx and dy: how far it goes. */
export function rolls(p, puffs, t, C, seed = 1) {
  const live = [];
  for (const l of puffs) { const u = (t - l.t0) / l.life; if (u <= 0 || u >= 1) continue; const g = 1 - (1 - u) ** 2.6; live.push({ x: l.x + l.dx * g, y: l.y + l.dy * g - l.up * g - l.R * 0.3, R: l.R * (0.62 + 0.42 * g), w: 1 - smooth(0.14, 0.84, u) * 0.97, heat: 0 }); }
  mass(p, live, t * 0.4, C, { seed, S: DUST, up: 0.8, thin: 0.09, flow: 24, wild: 2.6, relief: 2 });
}
/** Clods knocked out of the ground at (x, y): they fly the way (dx, dy) more or less, fall, and lie there for a moment. flying: only those in the air (true), or on the ground (false): these lie under the dust. */
export const clods = (R, n, x, y, dx, dy, o = {}) => Array.from({ length: n }, () => {
  const a = R.range(0, TAU), v = R.range(10, o.wide ?? 46);
  return { x: x + R.range(-4, 4), y: y + R.range(-2, 2), vx: dx * R.range(0.3, 1) + Math.cos(a) * v, vy: (dy * R.range(0.3, 1) + Math.sin(a) * v) * LIE, up: R.range(60, o.up ?? 170), s: R.range(1.1, o.big ?? 2.7), t0: o.t0 ?? 0, life: R.range(0.46, 0.72) };
});
export function throwsUp(p, list, t, C, side = 0, flying = null) {
  for (const b of list) {
    const u = t - b.t0, air = (b.up * 2) / 620; if (u <= 0 || u >= b.life || (flying !== null && u < air !== flying)) continue;
    const q = Math.min(u, air), x = b.x + b.vx * q, g = b.y + b.vy * q, y = g - (b.up * q - 310 * q * q), s = b.s * clamp((b.life - u) / 0.12);
    if (s < 0.6 || (side && (g < 0 ? -1 : 1) !== side)) continue;
    for (let j = -Math.round(s); j <= Math.round(s * 0.8); j++) for (let i = -Math.round(s * 1.2); i <= Math.round(s * 1.2); i++) {
      if ((i / (s * 1.25)) ** 2 + (j / s) ** 2 > 1.05) continue;
      p.px(x + i, y + j - 1, C[clamp(Math.round(2.4 - (j / s) * 1.3 - (i / s) * 0.7), 0, 4)]);
    }
  }
}
export * from "./_lio.js";
