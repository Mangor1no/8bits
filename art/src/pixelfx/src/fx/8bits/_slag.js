// What the mines throw at him: slag that still glows under its crust, stone, and powder that is a hundred years old.
import { boil, ball, flash, nails, fly, scorch, tongue, mass, FORGE, FSPARK, SOOT } from "./_forge.js";
import { floorRing, broken, h01 } from "./_stars.js";
import { noise2 } from "../../core/index.js";
import { P, clamp, smooth, ease, TAU, LIE } from "./_mob.js";
export const STONE = ["#17101c", "#2b1f30", "#443349", "#66526a", "#927a90", "#cbb2bc"];        // (the galleries': violet in the shade, a lamp's warmth on their edges)
export const PLANK = ["#2c1826", "#6b3d20", "#b2782c", "#e6b566"];

/** Drops of slag thrown out of (x, y), h px over the ground: each flies, lands, and glows there till its crust has closed. at, half: which way (rad), or all round. */
export const spits = (R, n, x, y, o = {}) => Array.from({ length: n }, (_, i) => {
  const a = o.at === undefined ? ((i + R.range(-0.4, 0.4)) / n) * TAU : o.at + R.range(-(o.half ?? 1), o.half ?? 1), v = R.range(o.near ?? 30, o.far ?? 90);
  return { x, y, h: o.h ?? 0, vx: Math.cos(a) * v, vy: Math.sin(a) * v * LIE, up: R.range(o.lo ?? 60, o.hi ?? 170), s: R.range(o.small ?? 0.7, o.big ?? 1.7), t0: (o.t0 ?? 0) + R.range(0, 0.02), life: R.range(0.36, 0.62) };
});
export function slags(p, list, t, C, half = 0) {
  for (const b of list) {
    const u = t - b.t0, air = (b.up + Math.sqrt(b.up * b.up + 1240 * b.h)) / 620; if (u <= 0 || u >= b.life) continue;
    const at = (q) => [b.x + b.vx * q, b.y + b.vy * q - b.h - b.up * q + 310 * q * q], q = Math.min(u, air), g = b.y + b.vy * q, [x, y] = at(q), s = b.s * clamp((b.life - u) / 0.14), hot = 6 - (u / b.life) * 4.4; if (s < 0.5 || (half && (g < 0 ? -1 : 1) !== half)) continue;
    if (u < air) {                                   // (in the air it is long, the way it flies: a hot head, and a tail that cools)
      const [c, d] = at(Math.max(0, q - 0.03 - s * 0.018)), n = Math.max(1, Math.ceil(Math.hypot(x - c, y - d)));
      for (let k = 0; k <= n; k++) { const v = k / n, w = v > 0.55 && s > 1.1 ? 1 : 0; for (let i = 0; i <= w; i++) p.px(c + (x - c) * v + i, d + (y - d) * v, C[clamp(Math.round(hot - (1 - v) * 3.4 - i), 1, 6)]); }
    } else for (let j = 0; j <= (s > 1.2 ? 1 : 0); j++) for (let i = -Math.round(s); i <= Math.round(s); i++) p.px(x + i, y + j, C[clamp(Math.round(hot - Math.abs(i) * 0.9 - j * 1.2), 0, 6)]);
    if (hot > 3) p.glow(x, y, 3 + s * 2, C[3], 0.18);
  }
}
/** Slag thrown up in spouts (_book.js: spouts): white-hot as it leaves the ground, and crust as it comes down. */
export function spews(p, list, t, C, half = 0) {
  const live = [];
  for (const s of list) {
    const u = t - s.t0; if (u <= 0 || (half && (s.back ? -1 : 1) !== half)) continue;
    for (let j = 0; j < (u < 0.17 ? 7 : u < 0.27 ? 3 : u < 0.4 ? 2 : 1); j++) { const k = 1 - j * 0.13, z = s.up * k * u - 330 * u * u; if (z > 0) live.push({ x: s.x + s.vx * u * (0.25 + 0.75 * k), y: s.y + s.vy * u * (0.25 + 0.75 * k) - z, R: s.big * (j ? 0.72 + 0.06 * j : 1.12) * (1 - clamp((u - 0.2) / 0.22) * 0.6), w: 1, heat: 7.2 - u * 13 }); }
  }
  mass(p, live, 0, C, { S: SOOT, up: 1.05, thin: 0.1, flow: 0, wild: 0.7, relief: 2.6, light: 0.16 });
}
/** Slag that lies on the ground, r px wide: plates of crust that drift, and fire in the seams between them; hot: 1 to 0; gone: how much of the crust has crumbled away. */
export function crusted(p, r, t, hot, C, seed = 1, gone = 0) {
  if (r < 2) return; const cells = [];
  for (let i = 0; i < 26; i++) { const a = i * 2.39996 + seed, d = r * 1.04 * Math.sqrt((i + 0.5) / 26); cells.push([Math.cos(a) * d + Math.sin(t * 1.1 + i) * 1.2, Math.sin(a) * d + Math.cos(t * 0.9 + i * 2) * 1.2, h01(i * 3.7 + seed)]); }
  p.shade(-r * 1.2, -r * 1.2 * LIE, r * 1.2, r * 1.2 * LIE, (x, y) => {
    const gy = y / LIE, e = Math.hypot(x, gy) / r + noise2(x / 7.5, gy / 7.5, seed) * 0.09; if (e > 0.97 || (gone && noise2(x / 3.2, gy / 4, seed + 9) * 0.5 + 0.5 + e * 0.25 < gone * 1.3)) return;
    let a = 1e9, b = 1e9, c = null; for (const q of cells) { const d = Math.hypot(x - q[0], gy - q[1]); if (d < a) { b = a; a = d; c = q; } else if (d < b) b = d; }
    const seam = b - a, glow = 5.6 * hot * (1.06 - e * 0.5) + Math.sin(t * 5 + c[2] * 6.3) * 0.5; if (e > 0.88) return C[clamp(Math.round(glow * 0.62), 0, 3)];
    return seam < 1.5 ? C[clamp(Math.round(glow + 0.6), 1, 6)] : seam < 2.7 ? C[clamp(Math.round(glow - 1.9), 0, 4)] : SOOT[c[2] > 0.72 ? 2 : y < c[1] * LIE ? 1 : 0];
  });
}
/** A slab of the floor that has been thrown up: broad, broken off aslant at its top, one side in the light. */
export function slab(p, x, y, h, w, lean, C, cut = 0.5) {
  if (h < 2) return; const hw = w / 2, on = (i, j) => { const q = j / h, cx = x + lean * q, b = hw * (1 - 0.24 * q); return j >= 0 && Math.abs(i - cx) <= b && j <= h - (0.5 + ((i - cx) / (2 * b)) * (cut < 0 ? -1 : 1)) * Math.abs(cut) * w; };
  for (let j = -1; j <= Math.ceil(h) + 1; j++) for (let i = Math.floor(x - hw - Math.abs(lean) - 2); i <= Math.ceil(x + hw + Math.abs(lean) + 2); i++) {
    if (!on(i, j)) { if (j >= 0 && (on(i - 1, j) || on(i + 1, j) || on(i, j - 1))) p.px(i, y - j, C[0]); continue; }
    const q = j / h, cx = x + lean * q, side = i - cx, top = !on(i, j + 1) || !on(i, j + 2), edge = side > hw * 0.16 + Math.sin(j * 0.9 + x) * 0.8;
    p.px(i, y - j, top ? C[edge ? 4 : 5] : edge ? C[q < 0.3 ? 1 : 2] : !on(i - 1, j) ? C[4] : C[3]);
  }
}
/** Rocks that break up out of the ground: { x, y, h, w, lean, cut, t0, stands }. */
export function rocks(p, list, t, C, half = 0) {
  for (const s of [...list].sort((a, b) => a.y - b.y)) {
    const u = t - s.t0, life = s.stands + 0.16; if (u <= 0 || u >= life || (half && (s.y < 0 ? -1 : 1) !== half)) continue;
    const k = ease.outBack(clamp(u / 0.07), 2.4) * (1 - smooth(s.stands, life, u)); slab(p, s.x, s.y + 1, s.h * k, s.w, s.lean * k, C, s.cut);
  }
}
/** Staves and hoops of a keg that has gone up: they turn over in the air, come down, and lie there. */
export const staves = (R, n, o = {}) => Array.from({ length: n }, (_, i) => { const a = ((i + R.range(-0.35, 0.35)) / n) * TAU, v = R.range(60, 150); return { vx: Math.cos(a) * v, vy: Math.sin(a) * v * LIE, up: R.range(90, 235), a: R.range(0, TAU), spin: R.range(-15, 15), long: R.range(5, 8), t0: (o.t0 ?? 0.02) + R.range(0, 0.02), life: R.range(0.62, 0.84), hoop: i % 4 === 1 }; });
export function strewn(p, list, t, C, W, half = 0) {
  for (const s of list) {
    const u = t - s.t0, air = (s.up + Math.sqrt(s.up * s.up + 1120 * 10)) / 560; if (u <= 0 || u >= s.life) continue; const q = Math.min(u, air), g = s.vy * q, x = s.vx * q, y = g - 10 * (1 - q / air) - s.up * q + 280 * q * q; if (half && (g < 0 ? -1 : 1) !== half) continue;
    const a = s.a + s.spin * q, flat = u < air ? 0.9 : 0.42, c = (Math.cos(a) * s.long) / 2, d = ((Math.sin(a) * s.long) / 2) * flat, lit = clamp(1 - u / 0.3);
    if (s.hoop) { for (let i = 0; i < 9; i++) { const b = a + (i / 9) * 3.6; p.px(x + Math.cos(b) * 3.4, y + Math.sin(b) * 3.4 * flat, i < 4 ? "#6d6680" : "#3a3448"); } continue; }
    p.line(x - c, y - d + 2, x + c, y + d + 2, W[0]); p.line(x - c, y - d + 1, x + c, y + d + 1, W[1]); p.line(x - c, y - d, x + c, y + d, lit > 0.3 ? C[4] : W[2]); p.px(x + c, y + d, lit > 0 ? C[lit > 0.5 ? 6 : 4] : W[3]);
  }
}
export { boil, ball, flash, nails, fly, scorch, tongue, mass, FORGE, FSPARK, SOOT, floorRing, broken, h01, noise2 };
export { spouts } from "./_book.js";
export * from "./_mob.js";
