// The Artificer's fire: what his crossbow spits as it kicks, what his charges do where they go off, and the cogs that turn under him while he winds it.
// A ball of fire is made of lobes that crowd round one another, lit from the top left: each is white first, then yellow, orange and red, and in the end smoke, dark as the night with the fire's light on its rims, that goes from its shaded side on: what is left are curls. (Brown smoke is dirt, grey smoke is mud, and a lobe that stays whole is a stone.)
import { Particles, Lights, P, PF, Rng, fit, clamp, smooth, ease, TAU, LIE, facing, rad, loop, dust, crack, cracks } from "./_lio.js";
import { four, floorRing, broken, h01, hoop } from "./_stars.js";
import { noise2 } from "../../core/index.js";

export const FORGE = ["#2a0d12", "#74190f", "#c43a14", "#f57a1f", "#ffbe45", "#ffec9e", "#ffffff"];
export const SOOT = fit(["#1d1326", "#2f2038", "#463046", "#6b4650", "#d98a58"], 5);
export const FSPARK = ["#ffffff", "#ffe28c", "#ff9a2c", "#c43a14"];
/** Where the point of his bolt is as he shoots, from his feet, by the way he faces (python3 -m handdrawn.lio.points tells it). */
export const MOUTH = {
  shot: { 0: [17, -11], 45: [12, -3], 90: [-2, -2], 135: [-14, -3], 180: [-18, -12], 225: [-15, -19], 270: [15, -22], 315: [17, -18] },
  hip: { 0: [26, -11], 45: [19, 1], 90: [-4, 1], 135: [-20, 0], 180: [-27, -12], 225: [-21, -25], 270: [12, -29], 315: [22, -23] },
  low: { 0: [21, -8], 45: [15, 2], 90: [-2, 3], 135: [-17, 2], 180: [-22, -9], 225: [-18, -18], 270: [16, -22], 315: [20, -17] },
  brand: { 0: [16, -11], 45: [11, -3], 90: [-2, -2], 135: [-14, -3], 180: [-17, -11], 225: [-14, -19], 270: [15, -21], 315: [16, -18] },
};

// ---- a ball of fire
/** Lobes: [x, y, r, when, how long, vx, vy, how hot]. Each shoves out and cools; rise: how far they go up in the end (px); keep(x, y): where fire may be. */
export function boil(p, lobes, t, C, o = {}) {
  const { rise = 14 } = o, live = [];
  lobes.forEach(([x, y, r, t0, life, vx = 0, vy = 0, hot = 7.2], i) => {
    const u = (t - t0) / life; if (u < 0 || u >= 1) return;
    const go = 1 - (1 - u) ** 3, R = r * (0.55 + 0.45 * ease.outExpo(clamp(u / 0.16))) * (1 + 0.12 * u), l = { x: x + vx * go, y: y + vy * go - rise * u * u, R, z: (i % 3) * r * 0.16, heat: hot * (1 - clamp(u / 0.62)) - 0.4, wear: smooth(0.4, 0.98, u) };
    live.push(l);
  });
  billow(p, live, t, C, o);
}
/** The lobes as they are right now: { x, y, R, z: which lies over which, heat, wear: how much of it is gone }. */
export function billow(p, live, t, C, o = {}) {
  const { seed = 1, keep, light = 0.3, grain = 4.4, S = SOOT } = o;
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  for (const l of live) { x0 = Math.min(x0, l.x - l.R); y0 = Math.min(y0, l.y - l.R); x1 = Math.max(x1, l.x + l.R); y1 = Math.max(y1, l.y + l.R); }
  if (!live.length) return;
  p.shade(x0, y0, x1, y1, (px, py) => {
    let l = null, z = -1e9, bx = 0, by = 0;
    for (const q of live) { const dx = px - q.x, dy = py - q.y, d = q.R * q.R - dx * dx - dy * dy; if (d <= 0) continue; const h = Math.sqrt(d) + q.z; if (h > z) { z = h; l = q; bx = dx / q.R; by = dy / q.R; } }
    if (!l || (keep && !keep(px, py))) return;
    const nz = Math.sqrt(Math.max(0, 1 - bx * bx - by * by)), n = noise2(px / grain, (py + t * 34) / grain, seed);
    const lit = -bx * 0.55 - by * 0.68 + nz * 0.3; if (l.wear > 0 && Math.hypot(bx - 0.44, by - 0.52) * (1 + n * 0.22) < l.wear * 1.8) return;
    const tone = l.heat + lit * 1.25 - (1 - nz) ** 2 * 1.6 + n * 0.55;
    return tone > 1.35 ? C[Math.min(6, Math.round(tone))] : S[clamp(Math.round(0.9 + lit * 2.9 + n * 0.5), 0, 4)];
  });
  if (light) for (const l of live) if (l.heat > 1.6) p.glow(l.x, l.y, l.R * 2.2 + 3, C[3], light * clamp(l.heat / 6));
}
/** Lobes that melt into one mass, instead of lying one over the other: a stream of fire, or dust that rolls. Each is { x, y, R, heat, w: how much of it is left (1; towards 0 it tears) }. up: how much longer a lobe is upwards (fire licks up); S: what it is made of where it is cold; thin: how much of a lobe's edge is torn away. */
export function mass(p, live, t, C, o = {}) {
  const { seed = 1, S = SOOT, up = 1.5, thin = 0.1, flow = 90, wild = 3, light = 0, relief = 2.7, keep } = o; if (!live.length) return;
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  for (const l of live) { x0 = Math.min(x0, l.x - l.R); y0 = Math.min(y0, l.y - l.R * up); x1 = Math.max(x1, l.x + l.R); y1 = Math.max(y1, l.y + l.R); }
  p.shade(x0 - wild, y0 - wild, x1 + wild, y1 + wild, (px, py) => {
    const n = noise2(px / 6.4, (py + t * flow) / 7, seed), m = noise2(px / 3.1, (py + t * flow * 1.4) / 4.2, seed + 5), X = px + n * wild, Y = py + m * wild * 0.5; let D = 0, H = 0, nx = 0, ny = 0, W = 0;
    for (const l of live) { const dx = (X - l.x) / l.R, dy = (Y - l.y) / (l.R * (Y < l.y ? up : 1)), q = dx * dx + dy * dy; if (q >= 1) continue; const v = (1 - q) * (1 - q), w = v * (l.w ?? 1); W += v; D += w; H += w * l.heat; nx += w * dx; ny += w * dy; }
    if (D < thin + m * thin * 0.7 + (1 - D / Math.max(W, 1e-6)) * (0.16 + 0.5 * n + 0.3 * m) || D <= 0 || (keep && !keep(px, py))) return;
    const heat = H / D, tone = heat * 0.8 + Math.min(1.3, D) * 2.3 - 1.7 + m * 0.45, lit = (-nx * 0.7 - ny * 0.9) / D;
    return tone > 1.3 && heat > 0.4 ? C[clamp(Math.round(tone), 2, 6)] : S[clamp(Math.round(1.7 + (2.7 - relief) * 0.4 + lit * relief + m * 0.35), 0, 4)];
  });
  if (light) for (const l of live) if (l.heat > 1.8) p.glow(l.x, l.y, l.R * 2 + 3, C[3], light * clamp(l.heat / 6));
}
/** The lobes of a blast, r px wide, its middle at (x, y): one in the middle, n round it, some that go up. high: how much further up than to the sides. */
export function ball(R, x, y, r, n, life, o = {}) {
  const { hot = 7.4, t0 = 0, high = 1, wide = 1, out = 0.55 } = o, got = [[x, y, r * 0.66, t0, life * 0.8, 0, -r * 0.1, hot]];
  for (let i = 0; i < n; i++) {
    const a = ((i + R.range(-0.28, 0.28)) / n) * TAU - 0.4, q = r * R.range(0.34, 0.52), d = r - q * 0.7, up = Math.sin(a) < -0.2 ? high : 1;
    got.push([x + Math.cos(a) * d * 0.55 * wide, y + Math.sin(a) * d * 0.5 * up, q, t0 + R.range(0, 0.02), life * R.range(0.72, 1), Math.cos(a) * r * out * wide, Math.sin(a) * r * out * 0.85 * up, hot - R.range(0, 1)]);
  }
  return got;
}
/** The flash of a blast: a star with n uneven points, r px long at the most; white, yellow towards its edge, orange at it. */
export function flash(p, x, y, r, n, C, seed = 0, heat = 6, flat = 1, keep) {
  const long = (i) => 0.62 + 0.38 * h01(seed * 13 + (((i % n) + n) % n) * 7.7);
  p.shade(x - r, y - r, x + r, y + r, (px, py) => {
    const dx = px - x, dy = (py - y) / flat, d = Math.hypot(dx, dy), a = (Math.atan2(dy, dx) / TAU + 1 + h01(seed) * 0.3) * n, i = Math.floor(a), f = Math.abs(a - i - 0.5) * 2, R = r * (0.4 + 0.6 * (1 - f) ** 1.7 * long(i));
    if (d > R || (keep && !keep(px, py))) return; const q = d / R; return C[clamp(Math.round(heat - (q < 0.62 ? 0 : q < 0.84 ? 1 : 2.4)), 1, 6)];
  });
}
/** A tongue of fire from (x, y) the way a: L px long, W wide, torn at its edges and at its end. heat: 6 white-hot; worn: how much of it is gone. */
export function jet(p, x, y, a, L, W, C, o = {}) {
  const { heat = 6.4, seed = 1, worn = 0, belly = 0.55, light = 0.34, t = 0, S = SOOT } = o, ux = Math.cos(a), uy = Math.sin(a), B = W + 2; if (L < 2) return;
  const X = [x - ux * 2, x + ux * L], Y = [y - uy * 2, y + uy * L];
  p.shade(Math.min(...X) - B, Math.min(...Y) - B, Math.max(...X) + B, Math.max(...Y) + B, (px, py) => {
    const u = (px - x) * ux + (py - y) * uy, v = -(px - x) * uy + (py - y) * ux, q = u / L; if (q < -0.04 || q > 1) return;
    const n = noise2((u - t * 160) / 5.2, v / 3 + (v < 0 ? 9 : 0), seed), hw = W * Math.max(0, Math.sin(Math.PI * Math.pow(Math.max(0.02, q), belly))) ** 0.8 * (1 + 0.42 * n) + (q < 0.12 ? W * 0.3 : 0), b = Math.abs(v) / Math.max(0.6, hw);
    if (b > 1 || (worn && n * 0.5 + 0.5 < worn * 1.2 - (1 - b) * 0.25)) return;
    const tone = heat - b * b * 2.4 - q * 2.1 + n * 0.5; return tone > 1.2 ? C[Math.min(6, Math.round(tone))] : S[2 + (b < 0.5)];
  });
  if (light) for (let i = 0; i < 4; i++) p.glow(x + ux * L * (0.1 + i * 0.24), y + uy * L * (0.1 + i * 0.24), W * 1.6 + 5, C[3], light * (1 - i * 0.18) * (1 - worn));
}

// ---- what flies off
/** Dust off dry earth, thrown the way (vx, vy) more or less. */
export const soil = (R, ps, n, x, y, wide, vx, vy, big = 3.4) => { for (let i = 0; i < n; i++) ps.spawn(P.DUST, x + R.range(-wide, wide), y + R.range(-wide, wide) * 0.4, vx * R.range(0.2, 1) + R.range(-13, 13), vy * R.range(0.2, 1) - R.range(3, 14), R.range(0.28, 0.55), "#c4a184", R.range(1.8, big), R.range(0, 0.05)); };
/** Burning nails: each flies from (0, -up) to its place on the ground, h px high on its way, sticks there and goes out. [x, y, when, how long, h] */
export const nails = (R, n, r, up, o = {}) => Array.from({ length: n }, (_, i) => { const a = ((i + R.range(-0.4, 0.4)) / n) * TAU, d = r * R.range(o.near ?? 0.6, 1.1); return [Math.cos(a) * d, Math.sin(a) * d * LIE, (o.t0 ?? 0) + R.range(0, 0.02), R.range(0.2, 0.3) * (o.slow ?? 1), up * 0.4 + R.range(2, 13), up]; });
export function fly(p, list, t, C, half = 0) {
  for (const [x, y, t0, T, h, up] of list) {
    if (half && (y < 0 ? -1 : 1) !== half) continue; const u = (t - t0) / T; if (u < 0) continue;
    const at = (q) => [x * q, y * q - up * (1 - q) - h * 4 * q * (1 - q)];
    if (u < 1) { const [a, b] = at(u), [c, d] = at(Math.max(0, u - 0.24)), [e, f] = at(Math.max(0, u - 0.09)); p.line(c, d, a, b, C[u < 0.5 ? 3 : 2]); p.line(e, f, a, b, C[5]); p.px(a, b, C[6]); p.glow(a, b, 5, C[3], 0.3); }
    else if (t - t0 - T < 0.16) { const g = (t - t0 - T) / 0.16; p.line(x, y - 2, x, y, C[g < 0.35 ? 5 : g < 0.7 ? 3 : 2]); p.glow(x, y, 5, C[3], 0.3 * (1 - g)); }
  }
}
/** Scorched ground, r px wide: black, torn at its edge, embers in it that go out; gone: how much of it has blown away. */
export function scorch(p, r, hot, gone, C, seed = 1, S = SOOT) {
  p.shade(-r, -r * LIE, r, r * LIE, (x, y) => {
    const d = Math.hypot(x, y / LIE) / r, n = noise2(x / 5, y / 3.2, seed), m = noise2(x / 2.6, y / 1.8, seed + 7); if (d + n * 0.24 > 0.94 - gone * 0.95 || (gone && m * 0.5 + 0.5 < gone)) return;
    return hot > 0 && m > 0.72 - hot * 0.55 && d < 0.8 ? C[clamp(Math.round(1 + hot * 3.4 - d), 1, 5)] : S[d + n * 0.3 < 0.52 ? 0 : 1];
  });
}

// ---- fire that stands
/** A tongue of fire that stands at (x, y), h px high and w wide, and licks. u: where it is in its loop (0 to 1), k: a number of its own. */
export function tongue(p, x, y, h, w, u, k, C, heat = 5.3) {
  const a = u * TAU, H = h * (0.84 + 0.16 * Math.sin(a * 2 + k * 2.3)), lean = Math.sin(a + k) * h * 0.17; if (H < 1.5) { p.px(x, y, C[2]); return; }
  for (let j = 0; j <= H; j++) {
    const q = j / H, cx = x + lean * q * q + Math.sin(a * 2 - q * 5 + k) * h * 0.08 * q, hw = (w / 2) * Math.pow(1 - q, 0.7) * (q < 0.18 ? 0.7 + q * 1.7 : 1);
    for (let i = Math.floor(cx - hw); i <= Math.ceil(cx + hw); i++) { const b = Math.abs(i - cx) / Math.max(0.55, hw); if (b <= 1) p.px(i, y - j, C[clamp(Math.round(heat - b * b * 2.3 - q * 2.9), 1, 6)]); }
  }
  if (h > 9 && Math.sin(a + k * 1.7) > 0.45) { const s = (Math.sin(a + k * 1.7) - 0.45) * 9, X = x + lean * 1.4; p.px(X, y - H - s, C[3]); p.px(X, y - H - s - 1, C[2]); }          // (its tip comes off)
  p.glow(x, y - h * 0.4, h * 0.8 + 4, C[3], 0.16);
}
/** Burning ground, r px wide: n tongues on scorched earth. grown: how high they stand (0 to 1), gone: how much of the black is gone again. */
export function burning(p, r, n, u, C, o = {}) {
  const { grown = 1, gone = 0, seed = 1, high = 15, half = 0 } = o;
  if (half <= 0) scorch(p, r * (0.6 + 0.4 * Math.min(1, grown + 0.4)), 0.9 * Math.min(1, grown + 0.2), gone, C, seed);
  const at = Array.from({ length: n }, (_, i) => { const a = i * 2.39996 + seed, d = r * 0.8 * Math.sqrt((i + 0.4) / n); return [Math.cos(a) * d, Math.sin(a) * d * LIE, h01(seed * 7 + i * 3.1), i]; }).sort((a, b) => a[1] - b[1]);
  if (grown > 0.02) for (const [x, y, z, i] of at) if (!half || (y < 0 ? -1 : 1) === half) tongue(p, x, y, high * (0.5 + 0.62 * z) * grown, (3.6 + 3 * z) * (0.5 + 0.5 * grown), u + z, i * 2.1 + seed, C);
  for (let i = 0; i < n; i++) { const v = (u + h01(seed + i * 5.3)) % 1, x = (h01(seed + i * 9.1) - 0.5) * r * 1.7, y = (h01(seed + i * 2.7) - 0.5) * r * LIE - v * (high + 10); if (((half || 1) > 0) && v < 0.9 * grown) p.px(x + Math.sin(v * 6 + i) * 2, y, C[v < 0.4 ? 5 : v < 0.7 ? 4 : 3]); }
}

// ---- cogs
const ring = (n, at) => Array.from({ length: n + 1 }, (_, i) => at(i / n));
/** A cog that lies on the ground, red-hot: r px to the bottom of its teeth, n teeth, turned by `turn` (in teeth). out: how far its teeth stand out (0 to 1), arms: how many spokes, bright: tooth i is that much brighter. */
export function cog(p, x, y, r, n, turn, C, o = {}) {
  const { out = 1, arms = 4, heat = 3.6, tall = 3.4, lie = 0.6, wear = 0, bright = () => 0, seed = 2, light = 0.2 } = o, pitch = TAU / n, a0 = turn * pitch, at = (a, q) => [x + Math.cos(a) * q, y + Math.sin(a) * q * lie], gone = (k) => wear > 0 && h01(seed + k * 3.1) < wear, T = (h) => C[clamp(Math.round(h), 0, 6)];
  const inner = r * 0.7, top = r + tall * out;
  p.shade(x - top - 1, y - (top + 1) * lie, x + top + 1, y + (top + 1) * lie, (px, py) => {        // its body: iron that glows darkly
    const dx = px - x, dy = (py - y) / lie, d = Math.hypot(dx, dy); if (d < inner || d > top) return; const a = Math.atan2(dy, dx) - a0, f = (((a / pitch) % 1) + 1) % 1; if (d > r && (f > 0.52 || f < 0.04)) return; if (gone(Math.floor(((a / TAU + 9) % 1) * 24))) return;
    const mid = Math.abs(d - (inner + r) / 2), v = ((((a / TAU) * n) % 2) + 2) % 2; return C[d > r ? 2 : r > 14 && mid < 1.1 && Math.abs(v - 1) < 0.13 ? 4 : (-dx * 0.5 - dy * 0.8) / d > 0.35 ? 2 : 1];
  });
  for (let i = 0; i < n; i++) {                       // its teeth, one after the other
    const a = a0 + i * pitch, b = heat + bright(i), pts = [at(a + pitch * 0.02, r), at(a + pitch * 0.1, top), at(a + pitch * 0.46, top), at(a + pitch * 0.54, r), at(a + pitch * 1.02, r)]; if (gone(i)) continue;
    for (let j = 1; j < pts.length; j++) p.line(...pts[j - 1], ...pts[j], T(b + (j === 2 ? 0.8 : 0)));
    if (bright(i) > 1) p.glow(...at(a + pitch * 0.3, r), 7, C[3], 0.3);
  }
  const line = (pts, h) => { for (let j = 1; j < pts.length; j++) if (!gone(j + 40)) p.line(...pts[j - 1], ...pts[j], T(h)); };
  line(ring(Math.ceil(inner * 2.4), (u) => at(u * TAU, inner)), heat - 0.4); if (r > 14) line(ring(20, (u) => at(u * TAU, r * 0.24)), heat);
  for (let i = 0; i < arms; i++) for (const s of [-1, 1]) { const a = a0 * 1 + (i / arms) * TAU, w = 1.5; if (r > 14 && !gone(i + 70)) p.line(x + Math.cos(a) * r * 0.24 - Math.sin(a) * w * s, y + (Math.sin(a) * r * 0.24 + Math.cos(a) * w * s) * lie, x + Math.cos(a) * inner - Math.sin(a) * w * s, y + (Math.sin(a) * inner + Math.cos(a) * w * s) * lie, T(heat - 0.8)); }
  if (light) for (let i = 0; i < 8; i++) { const [gx, gy] = at((i / 8) * TAU, r); p.glow(gx, gy, r * 0.45 + 3, C[3], light * (1 - wear)); }
}
/** How far a cog has turned that goes tooth by tooth: each click it jumps on and shakes. u: in clicks. */
export const clicks = (u) => { const k = Math.floor(u), f = u - k; return k + (f < 0.5 ? ease.outBack(f / 0.5, 2.6) : 1); };

// ---- what he shoots
/** His crossbow goes off: fire out of its front (none of it back towards his face), sparks, and dust under his heels where it kicks him. big: how much of it there is; vents: fire to both sides as well; rings: how many rings of heat the shot goes through; floor: a ring under him so wide. */
export function shot(w) {
  const { mouth, big = 1, vents = 0, rings = 1, floor = 0, heels = 8 } = w;
  const meta = { name: w.name, desc: w.desc, tags: ["shot", "fire", "8bits"], size: w.size ?? [148, 132], origin: w.origin ?? [74, 80], duration: w.duration ?? 0.38, loop: false, fps: 30, exportFps: 24, bg: "ground", views: true, dirs: 8, cues: { shoots: 0 }, options: { palette: w.palette ?? FORGE, deg: 0, seed: w.seed ?? 3 } };
  function create(o) {
    const C = fit(o.palette, 7), R = new Rng(o.seed + Math.round(o.deg)), ps = new Particles({ rng: R, ground: () => 60, sparks: FSPARK }), lights = new Lights();
    const a = rad(o.deg), ux = Math.cos(a), uy = Math.sin(a), f = facing(o.deg), [mx, my] = mouth[o.deg]; let t = 0;
    lights.add(mx + ux * 8, my + uy * 8, 22 + 16 * big, C[3], 0.5 + 0.12 * big, 0.12 + 0.05 * big);
    for (let i = 0; i < 9 * big; i++) { const b = a + R.range(-0.55, 0.55), v = R.range(90, 230 + 80 * big); ps.spawn(P.SPARK, mx, my, Math.cos(b) * v, Math.sin(b) * v, R.range(0.12, 0.26 + 0.07 * big)); }
    for (let i = 0; i < 4 * big; i++) { const b = a + R.range(-1.2, 1.2), v = R.range(20, 80); ps.spawn(P.EMBER, mx + ux * 6, my + uy * 6, Math.cos(b) * v, Math.sin(b) * v - 20, R.range(0.24, 0.5), C[4], 1); }
    if (heels) soil(R, ps, heels, -ux * 7, 1 - uy * 4, 5, -ux * (50 + 30 * big), -uy * (26 + 14 * big), 2.6 + big * 0.7);
    const front = (x, y) => (x - mx) * ux + (y - my) * uy > -2.5;
    const ahead = (p) => {
      for (let i = rings - 1; i >= 0; i--) {
        const u = (t + 0.02 - i * 0.03) / (0.15 + 0.04 * big); if (u <= 0 || u >= 1) continue; const d = 5 + i * (7 + 4 * big) + (5 + 5 * big) * ease.outExpo(u);
        hoop(p, mx + ux * d, my + uy * d, o.deg, 3 + (5 + 3.4 * big - i * 1.3) * ease.outExpo(u), Math.max(1, 1.4 * big * (1 - u) + 0.5), C, 5 - u * 3.4, broken(u, 5, 0.3, i));
      }
      const k = Math.floor(t * 24 + 0.01), L = 15 + 13 * big, W = 3 + 2.3 * big;
      if (k < 4) {
        const much = [1, 1.12, 0.86, 0.6][k], worn = [0, 0, 0.42, 0.7][k], heat = [7.4, 6.4, 4.8, 3.6][k];
        if (vents) for (const s of [-1, 1]) for (const [turn, l] of vents > 1 ? [[0.66, 0.66], [1.36, 0.5]] : [[1.05, 0.5]]) jet(p, mx - ux * 2, my - uy * 2, a + s * turn, L * l * much, W * 0.6, C, { heat: heat - 0.5, worn, seed: o.seed + s + turn, light: 0.16 });
        jet(p, mx - ux, my - uy, a, L * much, W * [0.9, 1, 0.9, 0.8][k], C, { heat, worn, seed: o.seed + k });
        if (k < 2) flash(p, mx + ux * 2, my + uy * 2, (7 + 4.6 * big) * (k ? 0.66 : 1), 9, C, o.seed + k, 6, 1, front);
      }
    };
    const quiet = (p, draw) => { const glow = p.glow; if (f.hidden) p.glow = () => {}; draw(p); if (f.hidden) p.glow = glow; };        // (no light on his back)
    return {
      update(dt) { t += dt; ps.update(dt); lights.update(dt); },
      drawBack(p) {
        const u = (t + 0.02) / 0.3; if (floor && u < 1) floorRing(p, 0, 0, 7 + floor * ease.outExpo(u), Math.max(1, 3 * (1 - u)), C, 5.4 - u * 4, broken(u));
        if (f.away) quiet(p, (q) => { ahead(q); ps.draw(q, "front"); }); ps.draw(p, "back");
      },
      draw(p) { if (!f.away) { ahead(p); ps.draw(p, "front"); } if (!f.hidden) lights.draw(p); },
    };
  }
  return { meta, create };
}

/** What a bolt does to whoever it meets: a flash with uneven points, fire that goes on the way it flew, sparks and iron with it. big; r: how wide the fire is; through: it comes out of them behind, that far; ring, floor: rings round them and on the ground. */
export function struck(w) {
  const { big = 1, r = 9, through = 0, ring: hoops = 0, floor = 0, sparks = 11, iron = 3, up: HIGH = 14, points = 9, long = 17 } = w;
  const meta = { name: w.name, desc: w.desc, tags: ["impact", "fire", "8bits"], size: w.size ?? [112, 104], origin: w.origin ?? [56, 66], duration: w.duration ?? 0.42, loop: false, fps: 30, exportFps: 24, bg: "ground", views: true, dirs: 8, cues: { hit: 0 }, options: { palette: w.palette ?? FORGE, deg: 0, seed: w.seed ?? 7 } };
  function create(o) {
    const C = fit(o.palette, 7), R = new Rng(o.seed + Math.round(o.deg)), ps = new Particles({ rng: R, ground: () => R.range(0, 8), sparks: FSPARK }), lights = new Lights(), a = rad(o.deg), ux = Math.cos(a), uy = Math.sin(a); let t = 0;
    const fire = ball(R, ux * 3, -HIGH + uy * 3, r, 5 + Math.round(big), 0.3 + 0.07 * big, { out: 0.4 }).map((l, i) => [l[0], l[1], l[2], l[3] + 0.02, l[4], l[5] + ux * r * 0.7, l[6] + uy * r * 0.7, l[7] - 0.6]);
    lights.add(0, -HIGH, 20 + 14 * big, C[3], 0.5 + 0.12 * big, 0.12 + 0.06 * big);
    for (let i = 0; i < sparks; i++) { const b = a + R.range(-0.75, 0.75) + (i % 4 ? 0 : Math.PI), v = R.range(70, 210 + 60 * big); ps.spawn(P.SPARK, 0, -HIGH, Math.cos(b) * v, Math.sin(b) * v * 0.9 - R.range(0, 50), R.range(0.16, 0.36 + 0.06 * big)); }
    for (let i = 0; i < iron; i++) { const b = a + R.range(-1, 1), v = R.range(50, 130); ps.spawn(P.GRIT, 0, -HIGH, Math.cos(b) * v, Math.sin(b) * v * 0.5 - R.range(60, 150), 0.5, i % 2 ? SOOT[3] : SOOT[1], 2); }
    return {
      update(dt) { t += dt; ps.update(dt); lights.update(dt); },
      drawBack(p) { const u = (t + 0.02) / 0.32; if (floor && u < 1) floorRing(p, 0, 0, 7 + floor * ease.outExpo(u), Math.max(1, (2 + big) * (1 - u)), C, 5.6 - u * 4, broken(u)); ps.draw(p, "back"); },
      draw(p) {
        const u = (t + 0.02) / (0.17 + 0.05 * big), k = Math.floor(t * 24 + 0.01);
        if (hoops && u < 1) loop(p, (b, q) => [Math.cos(b) * q, -HIGH + Math.sin(b) * q * 0.86], 5 + hoops * ease.outExpo(u), Math.max(1, (1.4 + big) * (1 - u)), C, 5.6 - u * 4, broken(u));
        boil(p, fire, t, C, { seed: o.seed, rise: 9 });
        if (through && k < 4) jet(p, -ux * 4, -HIGH - uy * 4, a, through * [0.8, 1.05, 0.85, 0.6][k], (3 + 2.4 * big) * [1, 1, 0.9, 0.8][k], C, { heat: [7.4, 6.2, 4.6, 3.4][k], worn: [0, 0, 0.42, 0.7][k], seed: o.seed + k });
        if (k < 3) flash(p, ux * 2, -HIGH + uy * 2, long * [1, 0.72, 0.4][k], points, C, o.seed + k, [6, 6, 5][k]);
        ps.draw(p, "front"); lights.draw(p);
      },
    };
  }
  return { meta, create };
}

/** A charge goes off on the ground: a flash with uneven points, a ball of fire that boils up and goes to smoke, burning nails and iron all round, a ring that runs out over the ground, and scorched earth. r: how wide the ball is; high: how much of it goes up; tower: tongues of fire shoot up out of it, so high, crown of them (never a ball on a ball: that is a pawn); n: nails, reach: how far they fly. */
export function blast(w) {
  const { r = 16, high = 1.15, up = r * 0.7, lobes = 8, n = 12, reach = r * 2.1, floor = r * 1.9, tower = 0, crown = 5, chinks = 0, iron = 6, rays = 8, burnt = r * 1.15, sparks = 16, life = 0.66 } = w;
  const meta = { name: w.name, desc: w.desc, tags: ["ground", "explosion", "fire", "8bits"], size: w.size, origin: w.origin, duration: w.duration ?? life + 0.17, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: { hit: 0 }, options: { palette: w.palette ?? FORGE, seed: w.seed ?? 5 } };
  function create(o) {
    const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: (x) => 2 + h01(Math.round(x)) * r * 0.5, sparks: FSPARK }), lights = new Lights(); let t = 0;
    const fire = lobes ? ball(R, 0, -up, r, lobes, life, { high }) : [], burning = nails(R, n, reach, up), cr = Array.from({ length: chinks }, (_, i) => { const a = ((i + R.range(-0.3, 0.3)) / chinks) * TAU; return crack(R, Math.cos(a) * 4, Math.sin(a) * 4 * LIE, Math.cos(a), Math.sin(a) * LIE, r * R.range(1.2, 1.9), 5); });
    const tongues = tower ? Array.from({ length: crown }, (_, i) => { const s = i ? (i % 2 ? 1 : -1) * Math.ceil(i / 2) : 0, far = Math.abs(s); return [-Math.PI / 2 + s * R.range(0.23, 0.33) + 0.05, (r * 0.7 + tower * (1 - far * 0.21)) * R.range(0.92, 1.06), r * (0.42 - far * 0.045), far * 0.014, s]; }).sort((a, b) => Math.abs(b[4]) - Math.abs(a[4])) : [];
    lights.add(0, -up, r * 2.4 + 14, C[3], 0.8, 0.26); lights.add(0, -up, r * 1.4 + 8, C[5], 0.5, 0.12);
    for (let i = 0; i < sparks; i++) { const a = R.range(0, TAU), v = R.range(60, 90 + r * 7); ps.spawn(P.SPARK, 0, -up, Math.cos(a) * v, Math.sin(a) * v * 0.7 - R.range(40, 150), R.range(0.24, 0.55)); }
    for (let i = 0; i < iron; i++) { const a = R.range(0, TAU), v = R.range(50, 80 + r * 3); ps.spawn(P.GRIT, Math.cos(a) * r * 0.8, -up - r * R.range(0.1, 0.7), Math.cos(a) * v, -R.range(60, 130 + r * 2), life + 0.1, i % 3 ? SOOT[1] : SOOT[3], 2, 0.06 + R.range(0, 0.05)); }
    for (let i = 0; i < r * 0.5; i++) { const a = R.range(0, TAU); ps.spawn(P.EMBER, Math.cos(a) * r * 0.6, -up + Math.sin(a) * r * 0.5, Math.cos(a) * 30, -R.range(10, 50), R.range(0.35, life + 0.1), C[4], R.chance(0.3) ? 2 : 1, 0.08); }
    soil(R, ps, 10, 0, 2, r * 0.8, 0, 0, 3.4);
    const beams = Array.from({ length: rays }, (_, i) => [((i + R.range(-0.3, 0.3)) / rays) * TAU, r * R.range(1.5, 2.2)]);
    return {
      update(dt) { t += dt; ps.update(dt); lights.update(dt); },
      drawBack(p) {
        const u = (t + 0.02) / 0.34, gone = smooth(life * 0.7, life + 0.15, t); if (gone < 1) { scorch(p, burnt * (0.7 + 0.3 * clamp(t / 0.06)), 1 - t / (life * 0.8), gone, C, o.seed); if (cr.length) { const cold = Math.min(4, Math.floor(t * 9)); cracks(p, cr, clamp((t + 0.04) / 0.07), gone, C.map((_, i) => C[Math.max(0, i - cold)])); } }
        if (u < 1) floorRing(p, 0, 0, r * 0.6 + floor * ease.outExpo(u), Math.max(1, (2.2 + r * 0.09) * (1 - u)), C, 5.8 - u * 4.2, broken(u));
        fly(p, burning, t, C, -1); ps.draw(p, "back");
      },
      draw(p) {
        const k = Math.floor(t * 24 + 0.01);
        for (const [a, L, W, late, s] of tongues) { const u = (t + 0.03 - late) / (life * 0.66); if (u > 0 && u < 1) jet(p, Math.cos(a) * r * 0.2, -up, a, L * (0.4 + 0.6 * ease.outExpo(clamp(u / 0.3))) * (1 + 0.1 * u), W * (1 - 0.25 * u), C, { heat: 7.6 - u * 5.6, worn: smooth(0.42, 1, u) * 0.95, seed: o.seed + s * 3, t, belly: 0.42, light: 0.16 }); }
        boil(p, fire, t, C, { seed: o.seed, rise: r * 0.7 });
        if (k < 3) for (const [a, l] of beams) { const from = r * [0.5, 0.9, 1.3][k], to = l * [0.86, 1.1, 1.2][k]; if (to > from) p.line(Math.cos(a) * from, -up + Math.sin(a) * from * 0.86, Math.cos(a) * to, -up + Math.sin(a) * to * 0.86, C[[6, 5, 4][k]]); }
        if (k < 2) flash(p, 0, -up, r * [1.75, 1.3][k], 11, C, o.seed + k, 6, 0.9);
        fly(p, burning, t, C, 1); ps.draw(p, "front"); lights.draw(p);
      },
    };
  }
  return { meta, create };
}

export { Particles, Lights, P, PF, Rng, fit, clamp, smooth, ease, TAU, LIE, facing, rad, loop, dust, crack, cracks, four, floorRing, broken, h01, hoop, noise2 };
