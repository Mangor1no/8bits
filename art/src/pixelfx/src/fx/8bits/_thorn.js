// The archers of Sylvanreach shoot thorn wood, and it still lives: where an arrow comes down, it takes root at once.
import { hex } from "../../core/index.js";
import { floorRing, broken, clods, throwsUp, rolls, flash, fit, clamp, smooth, ease, Particles, Lights, P, Rng, TAU, LIE } from "./_book.js";
export const LEAF = ["#1f3d2a", "#356b34", "#66a63c", "#aede58", "#e2f48e", "#f8ffcc", "#ffffff"];
export const BARK = ["#1e1220", "#4c2c34", "#83523e", "#b98754", "#ecca92"];
export const SOIL = ["#1c1424", "#38283a", "#5c4448", "#86665a", "#b8967a"];
export const MOTE = ["#ffffff", "#f8ffcc", "#e2f48e", "#aede58"];
const TONE = { i: hex("#f1e8da"), t: hex("#d5524b"), z: hex("#c8955e"), p: hex("#e6eefa") }, DARK = hex("#160e22");
/** An arrow whose point is at (x, y); (ux, uy): where its feathers are from there, one px long. */
export function arrow(p, x, y, ux, uy, long = 13) {
  const at = (d) => [Math.round(x + ux * d), Math.round(y + uy * d)], c = (d) => (d < 2 ? "p" : d > long - 3 ? "i" : d > long - 4 ? "t" : "z");
  for (let d = 0; d < long; d++) { const [X, Y] = at(d); p.px(X - 1, Y, DARK); p.px(X + 1, Y, DARK); p.px(X, Y - 1, DARK); p.px(X, Y + 1, DARK); }
  for (let d = 0; d < long; d++) p.px(...at(d), TONE[c(d)]);
  const s = Math.abs(ux) > Math.abs(uy) ? [0, 1] : [1, 0]; for (const k of [1, -1]) { const [X, Y] = at(long - 1); p.px(X + s[0] * k, Y + s[1] * k, TONE.i); }
}
/** A thorn that shoots up out of the ground: { x, y, tall, wide, lean (px at its tip), t0, life, leaf }. */
export function thorn(p, l, t, B, L) {
  const u = t - l.t0; if (u <= 0 || u >= l.life) return; const h = l.tall * ease.outBack(clamp(u / 0.075), 1.7) * (1 - smooth(l.life - 0.17, l.life, u)); if (h < 1.5) return; const hot = u < 0.07;
  const row = (z) => { const q = z / h, w = Math.max(0.3, l.wide * (1 - q) ** 0.8), m = l.x + l.lean * q * q; return [Math.round(m - w), Math.round(m + w)]; };
  for (let z = 0; z <= Math.round(h); z++) { const [a, b] = row(Math.min(z, h - 0.01)); for (let x = a - 1; x <= b + 1; x++) { const e = x < a || x > b || z === Math.round(h); p.px(x, l.y - z, hot ? L[e ? 3 : 5] : e ? B[0] : z / h > 0.72 ? B[4] : B[clamp(Math.round(3.2 - ((x - a) / Math.max(1, b - a)) * 2.2), 1, 3)]); } }
  if (l.leaf && !hot) { const z = h * 0.42, [a, b] = row(z), s = l.leaf, x = s < 0 ? a - 1 : b + 1; [[0, 0, 2], [1, 0, 3], [1, -1, 3], [2, -1, 4], [2, 0, 2], [3, -1, 3]].forEach(([i, j, c]) => p.px(x + i * s, l.y - z + j, L[c])); }
}
export { floorRing, broken, clods, throwsUp, rolls, flash, fit, clamp, smooth, ease, Particles, Lights, P, Rng, TAU, LIE };
