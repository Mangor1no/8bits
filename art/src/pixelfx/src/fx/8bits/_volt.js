// The Mage's lightning: what he flings from the head of his staff, what comes down where he calls it, and the runes he writes on the ground for it to come to.
// A bolt runs in long sharp kinks (small ones read as wool), thick where it comes from and a hair at its end; its forks leave at a kink and go on the same way. It is struck anew in each drawing, and as it goes out it breaks into pieces.
import { Particles, Lights, P, PF, Rng, fit, clamp, smooth, ease, TAU, LIE, facing, rad, loop, dust, crack, cracks } from "./_lio.js";
import { four, floorRing, broken, h01, hoop } from "./_stars.js";

export const VOLT = ["#1e0b4a", "#4a1ea8", "#7c38ee", "#ae6cff", "#d9b0ff", "#f5e8ff", "#ffffff"];
export const VSPARK = ["#ffffff", "#f0d8ff", "#c684ff", "#7c38ee"];
/** Where the head of his staff is as it goes, from his feet, by the way he faces (python3 -m handdrawn.lio.points tells it). */
export const MOUTH = {
  shot: { 0: [26, -12], 45: [18, 1], 90: [-5, 3], 135: [-20, -1], 180: [-26, -13], 225: [-22, -23], 270: [13, -30], 315: [23, -23] },
  cast: { 0: [25, -12], 45: [17, 0], 90: [-5, 1], 135: [-20, -2], 180: [-25, -13], 225: [-21, -22], 270: [13, -28], 315: [22, -22] },
};

// ---- a bolt
/** From (x0, y0) to (x1, y1). step: how far from kink to kink, wild: how far off the straight way they are (a share of the step), forks: how many (a chance at each kink). */
export function bolt(R, x0, y0, x1, y1, o = {}) {
  const L = Math.hypot(x1 - x0, y1 - y0) || 1, step = o.step ?? clamp(L / 5.5, 5, 13), n = Math.max(2, Math.round(L / step)), wild = o.wild ?? 0.46, ux = (x1 - x0) / L, uy = (y1 - y0) / L;
  const pts = [[x0, y0]], forks = []; let side = R.chance(0.5) ? 1 : -1;
  for (let i = 1; i < n; i++) {
    const t = (i + R.range(-0.26, 0.26)) / n, off = side * (L / n) * wild * R.range(0.5, 1.3);
    pts.push([x0 + (x1 - x0) * t - uy * off, y0 + (y1 - y0) * t + ux * off]);
    if (R.chance(o.forks ?? 0.4)) {
      const a = Math.atan2(uy, ux) + side * R.range(0.4, 0.95), l = Math.min(L * 0.4, 34) * R.range(0.45, 1) * (1 - 0.45 * t), [fx, fy] = pts[i];
      forks.push({ at: t, pts: bolt(R, fx, fy, fx + Math.cos(a) * l, fy + Math.sin(a) * l * (o.flat ?? 1), { forks: 0, wild: 0.4, step: Math.max(4, l / 3) }).pts });
    }
    if (R.chance(0.85)) side = -side;
  }
  pts.push([x1, y1]);
  return { pts, forks, L };
}

const N = 1024, HALF = 512, GRID = new Uint8Array(N * N), HIT = [];
const mark = (x, y, v) => { const i = (y + HALF) * N + x + HALF; if (x < -HALF || x >= HALF || y < -HALF || y >= HALF) return; if (!GRID[i]) HIT.push(i); if (v > GRID[i]) GRID[i] = v; };
const blob = (x, y, r, v) => {
  if (r < 0.7) { mark(Math.round(x), Math.round(y), v); return; }
  for (let j = Math.floor(y - r); j <= Math.ceil(y + r); j++) for (let i = Math.floor(x - r); i <= Math.ceil(x + r); i++) if ((i - x) ** 2 + (j - y) ** 2 <= r * r) mark(i, j, v);
};
/** Lays down a line through pts, w0 px thick at first and w1 in the end; worn: how much of it has broken away (0 to 1). */
export function lay(pts, w0, w1, worn = 0, seed = 0, upTo = 1) {
  let all = 0, d = 0; for (let i = 1; i < pts.length; i++) all += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
  for (let i = 1; i < pts.length; i++) {
    const [ax, ay] = pts[i - 1], [bx, by] = pts[i], l = Math.max(0.5, Math.hypot(bx - ax, by - ay));
    for (let q = 0; q <= l; q += 0.5) {
      const t = (d + q) / (all || 1); if (t > upTo) return;
      if (worn && h01(seed + Math.floor((d + q) / 3.4) * 1.7) < worn) continue;
      const x = ax + ((bx - ax) * q) / l, y = ay + ((by - ay) * q) / l, w = (w0 + (w1 - w0) * t) * (worn ? Math.max(0.3, 1 - worn * 1.5) : 1);
      if (w > 0.9 && !worn) blob(x, y, w / 2 + 1.1, 1);                                 // (a dark edge round a crumb of it makes a bead of it)
      blob(x, y, w > 0.9 ? w / 2 + 0.15 : 0, 2);
      if (w > 1.3) blob(x, y, Math.max(0, w / 2 - 0.75), 3);
    }
    d += l;
  }
}
/** Paints what was laid down. cool: 0 white-hot, 1 its first glow is gone, 2 only embers of it; keep(x, y): where it may be. */
export function paint(p, C, cool = 0, keep) {
  const T = cool <= 0 ? [C[2], C[4], C[6]] : cool < 1 ? [C[2], C[4], C[5]] : cool < 2 ? [C[2], C[4], C[5]] : [C[1], C[3], C[3]];
  for (const i of HIT) { const v = GRID[i], x = (i % N) - HALF, y = ((i / N) | 0) - HALF; GRID[i] = 0; if (!keep || keep(x, y)) p.px(x, y, T[v - 1]); }
  HIT.length = 0;
}
/** The light along it. */
export function shine(p, pts, w, C, much = 0.4) { for (let i = 0; i < pts.length; i++) p.glow(pts[i][0], pts[i][1], 6 + w * 3.4, C[3], much); }
/** A whole bolt with its forks, painted at once. */
export function strike(p, b, w0, w1, C, o = {}) {
  const { cool = 0, worn = 0, seed = 0, upTo = 1, keep, light = 0.4 } = o;
  if (!worn || worn < 0.6) for (const f of b.forks) if (f.at < upTo) { const w = (w0 + (w1 - w0) * f.at) * 0.62; lay(f.pts, w, 0.4, worn, seed + 5); }
  lay(b.pts, w0, w1, worn, seed, upTo); paint(p, C, cool, keep);
  if (light && upTo >= 1) shine(p, b.pts, (w0 + w1) / 2, C, light * (1 - worn) * (cool > 1 ? 0.4 : cool > 0 ? 0.7 : 1));
}

/** Small arcs that run over something, new ones in each drawing (k: which drawing). spots(R): where one of them begins and ends. */
export function crackle(p, seed, k, n, spots, C, w = 1.1, cool = 0, keep) {
  const R = new Rng(seed * 131 + k * 17 + 3);
  for (let i = 0; i < n; i++) { const [x0, y0, x1, y1] = spots(R, i); strike(p, bolt(R, x0, y0, x1, y1, { step: 4, wild: 0.6, forks: 0.15 }), w, 0.5, C, { cool, keep, light: 0.22 }); }
}

// ---- a rune circle on the ground
const RUNES = [["x...x", ".x.x.", "..x..", "..x.."], ["..xx.", ".xx..", "xxxx.", "..x.."], ["xxxxx", "x...x", ".x.x.", "..x.."], ["..x..", ".xxx.", "x.x.x", "..x.."], ["x.x.x", ".xxx.", "..x..", ".x.x."], ["xxx..", "..xx.", ".xx..", ".xxxx"], [".xxx.", "x...x", ".x.x.", "xx.xx"]];
/** r px wide, as he writes it: u is how much of it stands there (0 to 1), turn how far it has turned, heat how bright (0 to 6), wear: how much of it is gone again. signs: how many runes, points: of the star in it, lie: how flat it lies. */
export function circle(p, r, C, o = {}) {
  const { u = 1, turn = 0, spin = -turn * 1.6, heat = 4, wear = 0, signs = 9, points = 7, skip = 3, lie = 0.6, seed = 1, bold = 1, light = 0.2, core = true } = o;
  const at = (a, q) => [Math.cos(a) * q, Math.sin(a) * q * lie], on = (v, from, to) => clamp((v - from) / (to - from)), T = (h) => C[clamp(Math.round(h), 0, 6)];
  const there = (a, i) => !wear || h01(seed * 7 + i * 31 + Math.floor((((a % TAU) + TAU) % TAU) * 9)) >= wear;
  const ring = (q, th, from, to, h, i) => {
    const k = on(u, from, to), end = -Math.PI / 2 + turn + TAU * k; if (k <= 0) return;
    loop(p, (a, d) => at(a, d), q, th, C, h, (a) => { const v = (((a + Math.PI / 2 - turn) % TAU) + TAU) % TAU; return v <= TAU * k && there(a, i); });
    if (k < 1) { const [x, y] = at(end, q); four(p, x, y, 5, C, 6); p.glow(x, y, 11, C[3], 0.5); }                    // (the point that writes it)
  };
  ring(r, 1 + bold, 0, 0.55, heat + 0.6, 1); ring(r * 0.74, 1, 0.2, 0.68, heat - 0.6, 2); if (r > 26) ring(r * 0.3, 1, 0.5, 0.86, heat, 3);
  const tips = Array.from({ length: points }, (_, i) => at(-Math.PI / 2 + spin + (i / points) * TAU, r * 0.74)), lines = points * on(u, 0.42, 0.95);
  for (let i = 0; i < points; i++) {                  // the star in it, line after line
    const k = clamp(lines - i); if (k <= 0) break;
    const [x0, y0] = tips[(i * skip) % points], [x1, y1] = tips[((i + 1) * skip) % points], m = Math.ceil(Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)));
    for (let j = 0; j <= m * k; j++) if (!wear || h01(i * 97 + Math.floor(j / 4) + seed) >= wear) p.px(x0 + ((x1 - x0) * j) / m, y0 + ((y1 - y0) * j) / m, T(heat - 1.4 + (k < 1 && j > m * k - 3 ? 3 : 0)));
  }
  for (let i = 0; i < signs; i++) {                   // the runes between its rings: upright, or nobody could read them
    const k = on(u, 0.3 + (i / signs) * 0.55, 0.42 + (i / signs) * 0.55); if (k <= 0 || (wear && h01(i * 13 + seed) < wear)) continue;
    const [x, y] = at(-Math.PI / 2 + turn + ((i + 0.5) / signs) * TAU, r * 0.87), g = RUNES[(i * 3 + seed) % RUNES.length];
    g.forEach((row, j) => [...row].forEach((c, l) => { if (c === "x") p.px(Math.round(x) + l - 2, Math.round(y) + j - 2, T(k < 1 ? 6 : heat + 0.8)); }));
  }
  if (core && u > 0.8 && !wear) four(p, 0, 0, (r > 26 ? 6 : 4) * on(u, 0.8, 0.95), C, heat + 1);
  if (light) for (let i = 0; i < 10; i++) { const a = (i / 10) * TAU; if (i / 10 < u / 0.55) p.glow(Math.cos(a) * r, Math.sin(a) * r * lie, r * 0.42, C[3], light * (1 - wear)); }
}

// ---- what he flings
/** Lightning leaves the head of his staff: a star flashes there, arcs reach out ahead, a ring opens round the way it goes. big: how much of it there is; floor: a ring under him so wide; along: it runs up the staff from his hand first; lets: when (s). */
export function fling(w) {
  const { mouth, big = 1, floor = 0, arcs = 3, reach = 20, spread = 0.5, rings = 1 } = w;
  const meta = { name: w.name, desc: w.desc, tags: ["shot", "lightning", "8bits"], size: w.size ?? [136, 124], origin: w.origin ?? [68, 76], duration: w.duration ?? 0.38, loop: false, fps: 30, exportFps: 24, bg: "ground", views: true, dirs: 8, cues: { loose: 0 }, options: { palette: VOLT, deg: 0, seed: w.seed ?? 5 } };
  function create(o) {
    const C = fit(o.palette, 7), R = new Rng(o.seed + Math.round(o.deg)), ps = new Particles({ rng: R, ground: () => 60, sparks: VSPARK }), lights = new Lights();
    const a = rad(o.deg), ux = Math.cos(a), uy = Math.sin(a), f = facing(o.deg), [mx, my] = mouth[o.deg]; let t = 0;
    const out = Array.from({ length: 3 }, (_, k) => Array.from({ length: arcs }, (_, i) => { const b = a + (arcs > 1 ? (i / (arcs - 1) - 0.5) * 2 * spread : 0) + R.range(-0.14, 0.14), l = reach * R.range(0.7, 1.15) * (k ? 0.8 : 1); return bolt(R, mx + Math.cos(b) * 3, my + Math.sin(b) * 3, mx + Math.cos(b) * l, my + Math.sin(b) * l, { step: Math.max(5, l / 3.4), forks: 0.3 * big }); }));
    lights.add(mx + ux * 5, my + uy * 5, 20 + 15 * big, C[3], 0.42 + 0.12 * big, 0.12 + 0.05 * big);
    for (let i = 0; i < 9 * big; i++) { const b = a + R.range(-0.7, 0.7), v = R.range(70, 200 + 70 * big); ps.spawn(P.SPARK, mx, my, Math.cos(b) * v, Math.sin(b) * v, R.range(0.1, 0.22 + 0.06 * big)); }
    for (let i = 0; i < 5 * big; i++) { const b = R.range(0, TAU), v = R.range(20, 80); ps.spawn(P.MOTE, mx, my, Math.cos(b) * v, Math.sin(b) * v, R.range(0.16, 0.36), C[R.int(3, 5)], R.range(0.6, 1.3)); }
    if (floor) dust(R, ps, 12, 0, 2, 9, 0, 0, 3.4);
    const ahead = (p) => {
      for (let i = rings - 1; i >= 0; i--) {
        const u = (t + 0.02 - i * 0.03) / (0.15 + 0.04 * big); if (u <= 0 || u >= 1) continue;
        const d = 2 + i * (6 + 4 * big) + (4 + 5 * big) * ease.outExpo(u);
        hoop(p, mx + ux * d, my + uy * d, o.deg, 3 + (5 + 3.6 * big - i * 1.4) * ease.outExpo(u), Math.max(1, 1.5 * big * (1 - u) + 0.6), C, 5.4 - u * 3.4, broken(u, 5, 0.3, i));
      }
      const k = Math.floor(t * 24 + 0.01), w0 = 1.2 + 1.1 * big;
      if (k < 3) for (const b of out[k]) strike(p, b, k === 0 ? w0 : w0 * 0.7, 0.4, C, { cool: k === 0 ? 0 : 0.5, light: 0.26 });
      else if (k < 6) for (const b of out[0]) strike(p, b, w0 * 0.4, 0.3, C, { cool: k > 4 ? 2 : 1, worn: 0.25 + 0.22 * (k - 3), seed: 3, light: 0.12 });
      const life = 0.13 + 0.04 * big;
      if (t < life) { const l = (6.4 + 4.4 * big) * ease.outBack(clamp((t + 0.03) / 0.035)) * (1 - t / life); four(p, mx, my, l * 0.62, C, 4, Math.PI / 4, 1); four(p, mx, my, l, C); }
      if (k >= 2 && k < 8) crackle(p, o.seed, k, 2, (Q) => { const b = Q.range(0, TAU), c = b + Q.range(0.9, 2); return [mx + Math.cos(b) * 6, my + Math.sin(b) * 6, mx + Math.cos(c) * 6.5, my + Math.sin(c) * 6.5]; }, C, 0.8, k > 5 ? 2 : 1);
    };
    const quiet = (p, draw) => { const glow = p.glow; if (f.hidden) p.glow = () => {}; draw(p); if (f.hidden) p.glow = glow; };        // (no light on his back)
    return {
      update(dt) { t += dt; ps.update(dt); lights.update(dt); },
      drawBack(p) {
        const u = (t + 0.02) / 0.3; if (floor && u < 1) floorRing(p, 0, 0, 7 + floor * ease.outExpo(u), Math.max(1, 3.2 * (1 - u)), C, 6 - u * 4, broken(u));
        if (f.away) quiet(p, (q) => { ahead(q); ps.draw(q, "front"); }); ps.draw(p, "back");
      },
      draw(p) { if (!f.away) { ahead(p); ps.draw(p, "front"); } if (!f.hidden) lights.draw(p); },
    };
  }
  return { meta, create };
}

/** What it does to whoever it meets: it bursts out of them on all sides, is struck anew twice, and small arcs run over them till it is gone. big, arcs: how many, reach: how far, star: how big the one that flashes there; ring, floor: rings that jump out, in the air and on the
 * ground; stays: how long arcs run over them (s). through: it goes on behind them, the way it flew; up: how high over the ground it is. */
export function shocked(w) {
  const { big = 1, arcs = 6, reach = 19, star = 11, ring = 0, floor = 0, stays = 0.3, sparks = 10, through = 0, crumbs = 6, up: HIGH = 14 } = w, dirs = through > 0;
  const meta = { name: w.name, desc: w.desc, tags: ["impact", "lightning", "8bits"], size: w.size ?? [112, 104], origin: w.origin ?? [56, 66], duration: w.duration ?? 0.42, loop: false, fps: 30, exportFps: 24, bg: "ground", ...(dirs ? { views: true, dirs: 8 } : {}), cues: { hit: 0 }, options: { palette: VOLT, deg: 0, seed: w.seed ?? 7 } };
  function create(o) {
    const C = fit(o.palette, 7), R = new Rng(o.seed + Math.round(o.deg)), ps = new Particles({ rng: R, ground: () => 24, sparks: VSPARK }), lights = new Lights(), a = rad(o.deg), ux = Math.cos(a), uy = Math.sin(a); let t = 0;
    const burst = [1, 0.86, 0.62].map((much, k) => Array.from({ length: arcs }, (_, i) => { const b = ((i + R.range(-0.3, 0.3)) / arcs) * TAU + k * 0.5 + (o.seed % 7), l = reach * much * R.range(0.62, 1.12); return bolt(R, Math.cos(b) * 2, -HIGH + Math.sin(b) * 2, Math.cos(b) * l, -HIGH + Math.sin(b) * l * 0.86, { step: Math.max(4.5, l / 3), forks: 0.22 * big, wild: 0.5 }); }));
    const on = dirs ? [0, 1].map(() => bolt(R, -ux * 8, -HIGH - uy * 8, ux * through, -HIGH + uy * through, { step: through / 4, forks: 0.6 })) : [];
    lights.add(0, -HIGH, 20 + 13 * big, C[3], 0.42 + 0.12 * big, 0.12 + 0.06 * big);
    for (let i = 0; i < sparks; i++) { const b = dirs ? a + R.range(-0.8, 0.8) : R.range(0, TAU), v = R.range(70, 190 + 50 * big); ps.spawn(P.SPARK, 0, -HIGH, Math.cos(b) * v, Math.sin(b) * v * 0.9 - R.range(0, 40), R.range(0.12, 0.28 + 0.05 * big)); }
    for (let i = 0; i < crumbs; i++) { const b = R.range(0, TAU), v = R.range(20, 80); ps.spawn(P.MOTE, Math.cos(b) * 5, -HIGH + Math.sin(b) * 5, Math.cos(b) * v, Math.sin(b) * v * 0.7 - 14, R.range(0.2, 0.44), C[R.int(3, 5)], R.range(0.6, 1.3)); }
    return {
      update(dt) { t += dt; ps.update(dt); lights.update(dt); },
      drawBack(p) { const u = (t + 0.02) / 0.32; if (floor && u < 1) floorRing(p, 0, 0, 7 + floor * ease.outExpo(u), Math.max(1, (2 + big) * (1 - u)), C, 6 - u * 4, broken(u)); ps.draw(p, "back"); },
      draw(p) {
        const u = (t + 0.02) / (0.18 + 0.05 * big), k = Math.floor(t * 24 + 0.01), w0 = 1.3 + 1.1 * big;
        if (ring && u < 1) loop(p, (b, q) => [Math.cos(b) * q, -HIGH + Math.sin(b) * q * 0.86], 5 + ring * ease.outExpo(u), Math.max(1, (1.6 + big) * (1 - u)), C, 6 - u * 4, broken(u));
        if (k < 3) { for (const b of burst[k]) strike(p, b, w0 * [1, 0.8, 0.55][k], 0.4, C, { cool: [0, 0, 0.6][k], light: 0.2 }); if (dirs && k < 2) strike(p, on[k], w0 * (k ? 1 : 1.5), 0.5, C, { light: 0.3 }); }
        else if (k < 6) { for (const b of burst[1]) strike(p, b, w0 * 0.36, 0.3, C, { cool: k > 4 ? 2 : 1, worn: 0.3 + 0.2 * (k - 3), seed: 2, light: 0.08 }); if (dirs) strike(p, on[0], w0 * 0.5, 0.3, C, { cool: 1, worn: 0.25 + 0.2 * (k - 3), light: 0.1 }); }
        const life = 0.11 + 0.04 * big;
        if (t < life) { const l = star * ease.outBack(clamp((t + 0.025) / 0.035)) * (1 - t / life); if (big > 1.1) four(p, 0, -HIGH, l * 0.66, C, 4, Math.PI / 4, 1); four(p, 0, -HIGH, l, C); }
        if (k >= 2 && t < stays) crackle(p, o.seed, k >> 1, 2 + Math.round(big), (Q) => { const b = Q.range(0, TAU), c = b + Q.range(0.7, 1.9), m = 0.7 + 0.4 * Q.range(0, 1); return [Math.cos(b) * 8 * m, -HIGH + Math.sin(b) * 13 * m, Math.cos(c) * 8.5 * m, -HIGH + Math.sin(c) * 13.5 * m]; }, C, 1, t > stays * 0.7 ? 1.4 : 0.6);
        ps.draw(p, "front"); lights.draw(p);
      },
    };
  }
  return { meta, create };
}

/** Out of the ground: bolts shoot up out of a ring, r px wide, as high as `high`, and one thick one out of its middle. The ground cracks under it. mid: how high that one is; rune: the circle that it comes out of flashes; splash: bolts that run out over the ground, so far. */
export function risen(w) {
  const { r = 22, high = 40, mid = 56, bolts = 9, big = 1.2, floor = 34, rune = 1, splash = 0, sparks = 22, star = 14, chinks = 5 } = w;
  const meta = { name: w.name, desc: w.desc, tags: ["ground", "lightning", "8bits"], size: w.size ?? [124, 116], origin: w.origin ?? [62, 84], duration: w.duration ?? 0.58, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: { hit: 0 }, options: { palette: VOLT, seed: w.seed ?? 11 } };
  function create(o) {
    const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: (x) => 3 + h01(Math.round(x)) * r * 0.4, sparks: VSPARK }), lights = new Lights(); let t = 0;
    const roots = Array.from({ length: bolts }, (_, i) => { const a = ((i + 0.5 + R.range(-0.25, 0.25)) / bolts) * TAU; return [Math.cos(a) * r * 0.86, Math.sin(a) * r * 0.86 * LIE, a, R.range(0.62, 1.1), R.range(0, 0.05)]; }).sort((a, b) => a[1] - b[1]);
    const grown = [0, 1, 2, 3].map((k) => roots.map(([x, y, a, h]) => bolt(R, x, y, x + Math.cos(a) * high * 0.26 * h, y - high * h * [0.84, 1.06, 0.92, 0.7][k], { step: 9, forks: 0.34, wild: 0.44 })));
    const pillar = [0, 1, 2].map((k) => bolt(R, R.range(-2, 2), 0, R.range(-5, 5), -mid * [1, 1.1, 0.85][k], { step: 10, forks: 0.6 })), run = [0, 1, 2].map(() => Array.from({ length: splash ? 7 : 0 }, (_, i) => { const a = ((i + R.range(-0.3, 0.3)) / 7) * TAU, l = splash * R.range(0.7, 1.1); return bolt(R, Math.cos(a) * 6, Math.sin(a) * 6 * LIE, Math.cos(a) * l, Math.sin(a) * l * LIE, { step: 8, forks: 0.5, flat: LIE }); }));
    const cr = Array.from({ length: chinks }, (_, i) => { const a = ((i + R.range(-0.3, 0.3)) / chinks) * TAU; return crack(R, Math.cos(a) * 4, Math.sin(a) * 4 * LIE, Math.cos(a), Math.sin(a) * LIE, r * R.range(0.95, 1.4), 5); });
    lights.add(0, -8, 26 + 16 * big, C[3], 0.6, 0.2); lights.add(0, -mid * 0.5, 22, C[4], 0.4, 0.12);
    for (let i = 0; i < sparks; i++) { const a = R.range(0, TAU), v = R.range(20, 90); ps.spawn(P.SPARK, Math.cos(a) * r * 0.6, Math.sin(a) * r * 0.3, Math.cos(a) * v, -R.range(90, 260), R.range(0.2, 0.5)); }
    for (let i = 0; i < 10; i++) { const a = R.range(0, TAU); ps.spawn(P.MOTE, Math.cos(a) * r * 0.8, Math.sin(a) * r * 0.45, Math.cos(a) * 14, -R.range(20, 70), R.range(0.3, 0.56), C[R.int(3, 5)], R.range(0.7, 1.4)); }
    dust(R, ps, 12, 0, 2, r * 0.8, 0, 0, 3.2);
    const some = (p, half) => {
      const k = Math.floor(t * 24 + 0.01), w0 = 1.8 + 1.2 * big;
      roots.forEach(([, y, , , late], i) => {
        if ((y < 0 ? -1 : 1) !== half) return; const n = k - Math.round(late * 24); if (n < 0) return;
        if (n < 4) strike(p, grown[n][i], w0 * [0.8, 1, 0.8, 0.5][n], 0.4, C, { cool: n > 2 ? 0.6 : 0, light: 0.2 }); else if (n < 8) strike(p, grown[1][i], w0 * 0.4, 0.3, C, { cool: n > 5 ? 2 : 1, worn: 0.24 + 0.17 * (n - 4), seed: i * 9, light: 0.08 });
      });
      if (half > 0 && mid > 1) { if (k < 3) strike(p, pillar[k], (w0 + 2.2) * [1, 1, 0.6][k], 0.8, C, { cool: k > 1 ? 0.6 : 0, light: 0.34 }); else if (k < 7) strike(p, pillar[1], w0 * 0.5, 0.4, C, { cool: k > 4 ? 2 : 1, worn: 0.25 + 0.17 * (k - 3), seed: 4, light: 0.1 }); }
    };
    return {
      update(dt) { t += dt; ps.update(dt); lights.update(dt); },
      drawBack(p) {
        const u = (t + 0.02) / 0.36, gone = smooth(0.26, 0.56, t);
        if (gone < 1) cracks(p, cr, clamp((t + 0.04) / 0.07), gone, C);
        if (rune && t < 0.4) circle(p, r, C, { heat: 6 - t * 9, wear: smooth(0.12, 0.4, t), signs: 8, points: 5, skip: 2, light: 0.2, lie: LIE, seed: 3 });
        if (u < 1) floorRing(p, 0, 0, r * 0.5 + floor * ease.outExpo(u), Math.max(1, (2.2 + big) * (1 - u)), C, 6 - u * 4, broken(u));
        if (splash) { const k = Math.floor(t * 24 + 0.01); if (k < 3) for (const b of run[k]) strike(p, b, 2.6 - k * 0.5, 0.4, C, { cool: k > 1 ? 0.6 : 0, light: 0.2 }); else if (k < 7) for (const b of run[1]) strike(p, b, 1, 0.3, C, { cool: k > 4 ? 2 : 1, worn: 0.2 + 0.18 * (k - 3), light: 0.08 }); }
        some(p, -1); ps.draw(p, "back");
      },
      draw(p) {
        some(p, 1); const life = 0.17;
        if (star && t < life) { const l = star * ease.outBack(clamp((t + 0.025) / 0.035)) * (1 - t / life); four(p, 0, -4, l * 0.62, C, 4, Math.PI / 4, 0.8); four(p, 0, -4, l, C); }
        ps.draw(p, "front"); lights.draw(p);
      },
    };
  }
  return { meta, create };
}

export { Particles, Lights, P, PF, Rng, fit, clamp, smooth, ease, TAU, LIE, facing, rad, loop, dust, crack, cracks, four, floorRing, broken, h01, hoop };
