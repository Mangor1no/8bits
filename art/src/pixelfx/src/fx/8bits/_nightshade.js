// The Archer's Venom Bloom: a nightshade, whose flower is a star. Its vines hold the ground as far as its venom reaches, and the flower breathes the venom out.
import { Particles, Lights, P, PF, Rng, fit, clamp, smooth, ease, TAU, loop, dust, h01 } from "./_stars.js";
import { hex } from "./_lio.js";

export const VENOM = ["#12301c", "#28602a", "#4f9630", "#88c83a", "#c4f05c", "#efffb4", "#ffffff"];
export const VINE = ["#0e2420", "#1f4c2e", "#357236", "#63a03c", "#a4d85c"];
export const PETAL = ["#1c1048", "#3a2690", "#5d42c8", "#8c70ee", "#c6b4ff"];
export const GOLD = ["#7a3c10", "#e0921c", "#ffd050", "#fff4c0"];
const MOSS = ["#1d4630", "#163a2a"].map(hex);
export const WIDE = 52, FLAT = 0.62;                // how far it reaches (3.25 tiles to each side, moves.py) and how flat that lies in the picture
export const TALL = 13, BREATH = 0.6;               // how high its flower stands; how often it breathes (spit_ms)

const N = 9;
/** Its vines: from the middle out to the edge, each with a bend of its own and a curl at its tip. */
export const vines = Array.from({ length: N }, (_, i) => {
  const a0 = (i / N) * TAU + 0.3 * (h01(i + 1) - 0.5) + 0.2, side = i % 2 ? -1 : 1, bend = side * (0.45 + 0.5 * h01(i + 21)), far = WIDE * (0.8 + 0.12 * h01(i + 31)), pts = [];
  for (let k = 0; k <= 40; k++) { const q = k / 40, a = a0 + bend * q * q + 0.1 * Math.sin(q * 8 + i * 2), r = 4 + (far - 4) * q; pts.push([Math.cos(a) * r, Math.sin(a) * r]); }
  let [x, y] = pts.at(-1), d = Math.atan2(y - pts.at(-3)[1], x - pts.at(-3)[0]);
  for (let k = 0; k < 11; k++) { d += side * 0.42; const s = 2.1 - k * 0.12; x += Math.cos(d) * s; y += Math.sin(d) * s; pts.push([x, y]); }
  return { side, pts: pts.map(([u, v]) => [u, v * FLAT]), leaves: [[0.24, side, 7.4], [0.4, -side, 7], [0.55, side, 6.2], [0.7, -side, 5.2]], flower: [0.47, 0.8, 0.33][i % 3] };
});
const dab = (p, x, y, r, c) => { const n = Math.ceil(r); for (let j = -n; j <= n; j++) for (let i = -n; i <= n; i++) if (i * i + j * j <= r * r + 0.2) p.px(x + i, y + j, c); };

/** A pointed leaf from (x, y) on, long px that way; `edge`: only its dark outline. */
export function leaf(p, x, y, a, long, wide, C, edge) {
  const ux = Math.cos(a), uy = Math.sin(a), more = edge ? 1 : 0;
  p.shade(x - long - 2, y - long - 2, x + long + 2, y + long + 2, (px, py) => {
    const d = (px - x) * ux + (py - y) * uy, s = -(px - x) * uy + (py - y) * ux, t = (d + more) / (long + 2 * more); if (t < 0 || t > 1) return;
    if (Math.abs(s) > (wide / 2) * Math.pow(Math.sin(Math.PI * Math.pow(t, 0.72)), 0.8) + more * 0.9) return;
    return edge ? C[0] : C[Math.abs(s) < 0.45 && t > 0.12 ? 1 : s * ux < 0 ? 3 : 2];
  });
}
const STAR = ["...a...", "...b...", "abbgbba", ".abgba.", "..b.b..", ".a...a."];
/** One of its small flowers. */
export function little(p, x, y, C, G) {
  const put = (dx, dy, dark) => STAR.forEach((row, j) => [...row].forEach((k, i) => { if (k !== ".") p.px(x + i - 3 + dx, y + j - 3 + dy, dark ? C[0] : k === "g" ? G[2] : C[k === "a" ? 3 : 2]); }));
  for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1], [0, 1]]) put(dx, dy, true); put(0, 0, false);
}

/** What lies on the ground. run: how far its vines have grown (0 to 1); lit: where a pulse of light is on its way out along them (0 to 1, or null). */
export function onGround(p, run, lit = null, dim = 0) {
  if (run <= 0) return;
  const V = fit(VINE, 5), C = fit(VENOM, 7), F = fit(PETAL, 5), G = fit(GOLD, 4), R = WIDE * run, tone = (k) => V[clamp(k - dim, 0, 4)];
  p.shade(-R - 1, -R * FLAT - 1, R + 1, R * FLAT + 1, (x, y) => {              // the ground it has poisoned: moss, ragged at the edge
    const q = Math.hypot(x, y / FLAT) / R, n = 0.5 * h01(Math.floor(x / 2) * 7 + Math.floor(y / 2) * 131) + 0.5 * h01(Math.floor(x / 5) * 13 + Math.floor(y / 4) * 57); if (q > 0.6 + 0.44 * n || (q > 0.34 && n > 0.72)) return;                // (thinner towards the edge, and with holes in it: it is moss and no pit)
    return n > 0.42 ? MOSS[0] : MOSS[1];
  });
  p.glow(0, 0, R * 0.8, C[2], 0.24 * (1 - 0.4 * dim)); p.glow(-R * 0.45, 4, R * 0.4, C[2], 0.14); p.glow(R * 0.45, -3, R * 0.4, C[2], 0.14);
  const w = (q) => 3.4 * (1 - q) + 1.1, each = (f) => vines.forEach((v, i) => { const m = v.pts.length - 1, stop = m * run; for (let k = 0; k < stop; k += 0.34) { const j = Math.floor(k), u = k - j, a = v.pts[j], b = v.pts[Math.min(m, j + 1)]; f(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, k / m, i, j); } });
  const leaves = (edge) => vines.forEach((v) => { for (const [q, s, l] of v.leaves) { if (q > run - 0.04) continue; const m = v.pts.length - 1, k = Math.floor(q * m), [x, y] = v.pts[k], [x2, y2] = v.pts[k + 1], g = clamp((run - q) / 0.16), a = Math.atan2(y2 - y, x2 - x) + s * 1.05; leaf(p, x + Math.cos(a) * 1.5, y + Math.sin(a) * 1.5, a, l * g, l * 0.56 * g, dim ? [V[0], V[0], V[1], V[2]] : V, edge); } });
  each((x, y, q) => dab(p, x, y, w(q) / 2 + 1, V[0])); leaves(true);
  each((x, y, q) => dab(p, x, y, w(q) / 2, tone(1)));
  each((x, y, q, i, j) => { if (h01(j * 3 + i * 17) > 0.22) p.px(x - 0.5, y - w(q) * 0.3, tone(q > 0.8 ? 3 : 2)); }); leaves(false);
  if (lit !== null) each((x, y, q) => { const d = Math.abs(q - lit); if (d < 0.11) p.px(x, y - 0.4, C[d < 0.05 ? 5 : 4]); if (d < 0.02) p.glow(x, y, 6, C[3], 0.1); });
  if (run < 1 && !dim) vines.forEach((v) => { const [x, y] = v.pts[Math.floor((v.pts.length - 1) * run)]; dab(p, x, y, 1, C[5]); p.glow(x, y, 8, C[3], 0.5); });       // (the tips glow as they grow)
  vines.forEach((v, i) => { if (run < v.flower + 0.1 || dim > 1) return; const [x, y] = v.pts[Math.floor(v.flower * (v.pts.length - 1))]; if (Math.hypot(x, y / FLAT) > 14) little(p, x, y - 1, F, G); });
}

/** Its flower, on a stem. open: 0 a bud, 1 open (more: thrown wide). */
export function flower(p, open, rise = 1, dim = 0) {
  const V = fit(VINE, 5), C = fit(VENOM, 7), F = fit(PETAL, 5), G = fit(GOLD, 4), top = -TALL * rise, tone = (k) => F[clamp(k - dim, 0, 4)];
  const foot = [[2.5, 9, 5.4], [0.64, 9, 5.4], [3.3, 7.6, 4.6], [-0.16, 7.6, 4.6]]; for (const e of [true, false]) for (const [a, l, w] of foot) leaf(p, 0, 0, a, l * rise, w * rise, V, e);
  for (let y = 0; y >= top; y--) { const x = Math.round(Math.sin(y * 0.24) * 1.2); for (const [i, c] of [[-2, 0], [2, 0], [-1, 3], [0, 2], [1, 1]]) p.px(x + i, y, V[c]); }
  if (open < 0.4) {                                  // a bud: shut petals, twisted to a point
    const h = 13 * (0.6 + open), w = 4.4 + 4 * open;
    p.shade(-8, top - h - 1, 8, top + 3, (x, y) => { const t = (top + 2 - y) / (h + 2); if (t < 0 || t > 1) return; const hw = w * Math.pow(Math.sin(Math.PI * Math.pow(t, 0.6)), 0.8) * 0.62 + 0.9; if (Math.abs(x) > hw) return; return Math.abs(x) > hw - 1 || t < 0.05 || t > 0.95 ? tone(0) : t < 0.3 ? V[Math.abs(x + 1) < 1.4 ? 3 : 2] : tone(1 + Math.round(1.2 + Math.sin(x * 1.3 + y * 0.8) - x * 0.22)); });
    return;
  }
  const R = Math.round(15 * open), tilt = 0.7, five = (k) => -Math.PI / 2 + (k * TAU) / 5;
  p.glow(0, top, R * 1.5, C[3], 0.3 * (1 - 0.4 * dim));
  const at = (x, y) => {                             // which petal this is, how far along it (0 to 1) and how far to its side
    const Y = (y - top) / tilt, r = Math.hypot(x, Y), a = Math.atan2(Y, x); let k = Math.round(((a + Math.PI / 2) / TAU) * 5); const d = a - five(k); k = ((k % 5) + 5) % 5;
    const long = R * [0.92, 1, 1.12, 1.12, 1][k]; return [k, (r * Math.cos(d)) / long, r * Math.sin(d), r];
  };
  const half = (t) => 4.7 * open ** 0.5 * (t < 0.36 ? Math.pow(t / 0.36, 0.5) * 0.92 + 0.08 : Math.pow(1 - (t - 0.36) / 0.64, 0.86));
  for (const edge of [true, false]) p.shade(-R - 4, top - R - 2, R + 4, top + R + 3, (x, y) => {
    const [k, t, s, r] = at(x, y); if (edge) { if (t > 1 + 1.6 / R || Math.abs(s) > half(clamp(t, 0, 0.98)) + 1.2) return; return tone(0); }
    if (t > 1 || Math.abs(s) > half(t)) return; if (r < 4.6) return C[dim ? 1 : 3];                      // (the green at the foot of each petal)
    const lit = [1, -0.2, -0.9, 0.2, 1][k] + (s < 0 ? 0.55 : -0.55) * (k === 2 || k === 3 ? -1 : 1); return tone(Math.abs(s) < 0.5 && t < 0.82 ? 1 : clamp(Math.round(2.1 + lit * 0.9 + (t > 0.8 ? 0.6 : 0)), 1, 4));
  });
  for (let y = -5; y <= 2; y++) for (let x = -3; x <= 3; x++) { const q = Math.hypot(x / 2.6, (y + 1.6) / 3.6); if (q <= 1.05) p.px(x, top + y, G[q > 0.8 ? 0 : x + y * 0.4 < -1.6 ? 3 : x > 0 ? 1 : 2]); }          // its golden heart
  if (!dim) p.glow(0, top - 2, 9, C[4], 0.4 * open);
}

/** Its breath goes in and out: how wide the flower is, at t. */
export const breathes = (t) => { const b = (((t / BREATH) % 1) + 1) % 1; return b < 0.1 ? 1.16 : b < 0.24 ? 1.06 : b < 0.68 ? 1 : b < 0.86 ? 0.94 : 0.88; };

/** Spores that rise from the ground, for ever (T: 0 to 1 is one round). */
export function spores(p, T, n, far = false) {
  const C = fit(VENOM, 7);
  for (let i = 0; i < n; i++) {
    const a = h01(i + 300) * TAU, r = WIDE * Math.sqrt(0.06 + 0.8 * h01(i + 400)), x0 = Math.cos(a) * r, y0 = Math.sin(a) * r * FLAT; if (y0 < 0 !== far) continue;
    const u = (T * (i % 3 ? 1 : 2) + h01(i + 500)) % 1, x = x0 + 3 * Math.sin(u * 5 + i), y = y0 - 1 - 17 * u, s = Math.sin(Math.PI * u); if (s < 0.2) continue;
    if (s > 0.75 && i % 2) { p.px(x + 1, y, C[4]); p.px(x, y + 1, C[3]); p.px(x + 1, y + 1, C[3]); } p.px(x, y, C[s > 0.6 ? 5 : 3]); p.glow(x, y, 5, C[3], 0.22 * s);
  }
}

/** A puff of its pollen: a small cloud in three tones, r px; worn: how far it has crumbled (0 to 1). */
export function puff(p, x, y, r, C, heat = 5, worn = 0) {
  if (r < 0.8 || worn >= 1) return;
  const k = Math.round(x * 3 + y * 7), lump = (a) => 1 + 0.16 * Math.sin(a * 3 + k) + 0.1 * Math.sin(a * 5 + k * 1.7);
  p.shade(x - r, y - r, x + r, y + r, (px, py) => { const d = Math.hypot(px - x, py - y) / r / lump(Math.atan2(py - y, px - x)) * 1.06; if (d > 1) return; if (worn && h01(Math.round(px - x) * 5.3 + Math.round(py - y) * 9.7 + k) < worn * (0.7 + 0.6 * d)) return; const l = d + ((px - x) * 0.4 + (py - y) * 0.6) / r * 0.5; return C[clamp(Math.round(heat - (l < 0.35 ? 0 : l < 0.85 ? 1 : 2)), 1, 6)]; });
}

export { Particles, Lights, P, PF, Rng, fit, clamp, smooth, ease, TAU, loop, dust, h01 };
