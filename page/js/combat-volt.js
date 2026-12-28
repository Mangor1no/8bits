// Keeper of the Light preview page: the Mage's lightning: bolts from one place to another and out of the sky, what flies off the head of his staff, Static on whoever has it, his Blink, and the Tempest's cloud.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const VT_NIGHT = ['#1e0b4a', '#4a1ea8', '#7c38ee', '#ae6cff', '#d9b0ff', '#f5e8ff', '#ffffff'];
const vtTones = () => $('power').checked && $('rank').value === 'Keeper' ? ST_TONES.Keeper : VT_NIGHT;
const vtShine = () => Math.min(1.1, 0.5 + 0.5 * rankLight('volt-')[0]);
const vtRnd = seed => { let s = (Math.floor(seed) * 2654435761 + 97) >>> 0 || 1; return () => { s ^= s << 13; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; };

// ---- a bolt: sharp kinks from side to side (step: px from one to the next, wild: how far out they are, as a share of it), and forks that leave at a kink and go on the same way
function vtPath(R, x0, y0, x1, y1, o = {}) {
  const dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy) || 1, n = Math.max(2, Math.round(L / (o.step ?? Math.min(13, Math.max(5, L / 5.5))))), ux = dx / L, uy = dy / L, wild = o.wild ?? 0.46;
  const pts = [[x0, y0]], forks = []; let side = R() < 0.5 ? 1 : -1;
  for (let i = 1; i < n; i++) {
    const t = (i + (R() - 0.5) * 0.52) / n, off = side * L / n * wild * (0.5 + 0.8 * R());
    pts.push([x0 + dx * t - uy * off, y0 + dy * t + ux * off]);
    if (R() < (o.forks ?? 0.4)) {
      const a = Math.atan2(uy, ux) + side * (0.4 + 0.55 * R()), l = Math.min(L * 0.4, 36) * (0.45 + 0.55 * R()) * (1 - 0.45 * t), [fx, fy] = pts[i];
      forks.push({ at: t, pts: vtPath(R, fx, fy, fx + Math.cos(a) * l, fy + Math.sin(a) * l, { forks: 0, wild: 0.4, step: Math.max(4, l / 3) }).pts });
    }
    if (R() < 0.85) side = -side;
  }
  pts.push([x1, y1]); return { pts, forks };
}
const vtLines = (b, w0, w1) => [...b.forks.map(f => ({ pts: f.pts, w0: (w0 + (w1 - w0) * f.at) * 0.62, w1: 0.4 })), { pts: b.pts, w0, w1 }];
// The pixels that such lines take, as runs [x, y, how many, 1 its dark edge / 2 its body / 3 its white core, …]. worn: how much of it has broken away (0 to 1).
const VT_SIDE = 700, vtGrid = new Uint8Array(VT_SIDE * VT_SIDE);
function vtRuns(lines, worn = 0, seed = 0) {
  let l = 1e9, t = 1e9, r = -1e9, b = -1e9, big = 0;
  for (const { pts, w0 } of lines) { big = Math.max(big, w0); for (const [x, y] of pts) { l = Math.min(l, x); r = Math.max(r, x); t = Math.min(t, y); b = Math.max(b, y); } }
  const pad = Math.ceil(big / 2) + 3, G = vtGrid, runs = []; l = Math.floor(l) - pad; t = Math.floor(t) - pad;
  const W = Math.min(VT_SIDE, Math.ceil(r) + pad - l + 1), H = Math.min(VT_SIDE, Math.ceil(b) + pad - t + 1); if (!(W > 0 && H > 0)) return runs; G.fill(0, 0, W * H);
  const dot = (x, y, q, v) => {
    if (q < 0.7) { const i = Math.round(x), j = Math.round(y); if (i >= 0 && i < W && j >= 0 && j < H && v > G[j * W + i]) G[j * W + i] = v; return; }
    for (let j = Math.max(0, Math.ceil(y - q)); j <= Math.min(H - 1, y + q); j++) for (let i = Math.max(0, Math.ceil(x - q)); i <= Math.min(W - 1, x + q); i++) if ((i - x) ** 2 + (j - y) ** 2 <= q * q && v > G[j * W + i]) G[j * W + i] = v;
  };
  for (const { pts, w0, w1 = w0 } of lines) {
    let all = 0, d = 0; for (let i = 1; i < pts.length; i++) all += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    for (let i = 1; i < pts.length; i++) {
      const [ax, ay] = pts[i - 1], [bx, by] = pts[i], n = Math.max(0.5, Math.hypot(bx - ax, by - ay));
      for (let q = 0; q <= n; q += 0.5) {
        if (worn && hash01(seed + Math.floor((d + q) / 3.4) * 1.7) < worn) continue;
        const x = ax + (bx - ax) * q / n - l, y = ay + (by - ay) * q / n - t, w = (w0 + (w1 - w0) * (d + q) / (all || 1)) * (worn ? Math.max(0.3, 1 - worn * 1.5) : 1);
        if (w > 0.9 && !worn) dot(x, y, w / 2 + 1.1, 1);
        dot(x, y, w > 0.9 ? w / 2 + 0.15 : 0, 2); if (w > 1.3) dot(x, y, Math.max(0, w / 2 - 0.75), 3);
      }
      d += n;
    }
  }
  for (let y = 0; y < H; y++) for (let x = 0; x < W;) { const v = G[y * W + x]; let n = 1; while (x + n < W && G[y * W + x + n] === v) n++; if (v) runs.push(x + l, y + t, n, v); x += n; }
  return runs;
}
// cool: 0 white-hot, up to 3: its last embers
function vtInk(ctx, runs, C, cool = 0, x = 0, y = 0) {
  const T = cool <= 0 ? [2, 4, 6] : cool < 2 ? [2, 4, 5] : cool < 3 ? [1, 3, 4] : [1, 2, 3];
  for (let v = 1; v <= 3; v++) { ctx.fillStyle = C[T[v - 1]]; for (let i = 0; i < runs.length; i += 4) if (runs[i + 3] === v) ctx.fillRect(runs[i] + x, runs[i + 1] + y, runs[i + 2], 1); }
}
// Lightning from one place to another. w, end: how thick it is where it comes from and where it ends; ms: how long it is seen: struck anew every 50 ms, then it stands, cools and breaks to pieces; leader: a thin one goes ahead for so long
function cbBolt(x0, y0, x1, y1, ms = 240, o = {}) {
  const b = { w: 3, x0, y0, x1, y1, ms, g0: cb.g + (o.delay || 0), seed: Math.floor(Math.random() * 1e6), paths: {}, pics: {}, ...o }; b.until = b.g0 + ms; cb.bolts.push(b); return b;
}
function cbDrawBolt(ctx, b, g) {
  if (g < b.g0) return; if (b.draws) { b.draws(ctx, g); return; }
  const t = g - b.g0 - (b.leader || 0), lead = t < 0, ms = b.ms - (b.leader || 0), hot = Math.min(170, ms * 0.45), last = Math.max(1, Math.ceil(hot / 50)) - 1, n = lead ? 0 : Math.min(last, Math.floor(t / 50)), old = t < hot ? 0 : 1 + Math.min(3, Math.floor((t - hot) / (ms - hot) * 4)), C = vtTones();
  const path = b.paths[n] ??= vtPath(vtRnd(b.seed + n * 31), b.x0, b.y0, b.x1, b.y1, b);
  const p = b.pics[(lead ? -1 : n * 5 + old) + C[3]] ??= (() => {         // painted once, and shown from then on
    const f = lead ? 0.2 : [1, 0.74, 0.9, 0.66][n % 4], runs = vtRuns(vtLines(path, b.w * f, (b.end ?? b.w * 0.7) * f), [0, 0.1, 0.32, 0.55, 0.76][old], b.seed % 97); let l = 1e9, u = 1e9, r = -1e9, d = -1e9;
    for (let i = 0; i < runs.length; i += 4) { l = Math.min(l, runs[i]); r = Math.max(r, runs[i] + runs[i + 2]); u = Math.min(u, runs[i + 1]); d = Math.max(d, runs[i + 1] + 1); }
    const c = Object.assign(document.createElement('canvas'), { width: Math.max(1, r - l), height: Math.max(1, d - u) }); vtInk(c.getContext('2d'), runs, C, lead ? 1 : [0, 0.6, 1.4, 2.2, 3][old], -l, -u); return { c, x: l, y: u };
  })();
  ctx.drawImage(p.c, p.x, p.y); if (b.star && !old && !lead) stStar(ctx, b.x1, b.y1, b.star - n, C);
  const much = vtShine() * (lead ? 0.3 : [1, 0.6, 0.36, 0.2, 0.08][old]); let far = 99;
  for (let i = 0; i < path.pts.length; i++) { const [x, y] = path.pts[i]; far += i ? Math.hypot(x - path.pts[i - 1][0], y - path.pts[i - 1][1]) : 0; if (far > 11 || i === path.pts.length - 1) { stGlow(ctx, x, y, 7 + b.w * 2.8, C[3], 0.34 * much); far = 0; } }
}
// down out of the sky, onto (x, y); what it does there begins when it is at its full strength (o.does)
const VT_FALLS = 42;
function vtSky(x, y, o = {}) {
  const b = cbBolt(x + (Math.random() - 0.5) * 74, o.from ?? -12, x, y, o.ms ?? 440, { w: 6, end: 4.4, step: 15, forks: 0.5, leader: VT_FALLS, ...o }); if (o.does) cbAt(b.g0 + VT_FALLS, o.does); return b;
}

// ---- what flies off his staff. long: how much of it flies; w: how thick; star: at its point; hangs: how long what it leaves in the air is seen (trail: how thick, kink: px from kink to kink, wander: how far out they are);
// core: a straight white streak in it, that two bolts wind round, belly px out; forks: how many leave it; rings: it leaves one behind each so many px
const VT_SHOTS = {
  'arcane-bolt':     { long: 46, w: 3.4, star: 7, hangs: 260, trail: 1.6, kink: 9, wander: 3.6, belly: 3.4, forks: 1 },
  'arcane-spark':    { long: 28, w: 2.4, star: 5.5, hangs: 180, trail: 1, kink: 7, wander: 3, belly: 2.6, forks: 0 },
  'charged-bolt':    { long: 84, w: 3.4, star: 10, hangs: 420, trail: 2.2, kink: 11, wander: 5, belly: 6, core: 4.6, forks: 2, rings: 44 },
  'lightning-lance': { long: 150, w: 4.4, star: 17, hangs: 620, trail: 3, kink: 14, wander: 8, belly: 10, core: 8.5, forks: 5, rings: 50 },
};
const vtKept = new Map();
function vtShape(name, S, turn, L, slot) {              // a flying bolt as it is for the next 45 ms, its point at 0, 0
  const key = `${name}|${turn}|${L}|${slot}`; let runs = vtKept.get(key); if (runs) return runs;
  const R = vtRnd(slot * 77 + turn * 13 + L), a = turn * Math.PI / 180, u = [Math.cos(a), Math.sin(a)], lines = [], at = (d, off) => [-u[0] * d - u[1] * off, -u[1] * d + u[0] * off];
  for (const side of S.core ? [1, -1] : [1]) {
    const pts = [[0, 0]]; let s = side, d = 0; const step = S.core ? 11 : 7.5;
    while ((d += step * (0.75 + 0.5 * R())) < L - 3) { pts.push(at(d, s * S.belly * Math.sin(Math.min(1, d / L + 0.12) * Math.PI) ** 0.6 * (0.55 + 0.6 * R()))); s = -s; }
    pts.push(at(L, 0)); lines.push({ pts, w0: S.w, w1: 0.5 });
    for (let i = 0; i < S.forks && pts.length > 3; i++) {
      const j = 1 + Math.floor(R() * (pts.length - 2)), [x, y] = pts[j], way = a + Math.PI + (((j % 2 ? 1 : -1) * side) * (0.35 + 0.5 * R())), l = (7 + S.belly * 1.9 * R()) * Math.min(1, L / 50);
      lines.push({ pts: vtPath(R, x, y, x + Math.cos(way) * l, y + Math.sin(way) * l, { step: 6, forks: 0 }).pts, w0: S.w * 0.55, w1: 0.4 });
    }
  }
  runs = vtRuns(lines); if (vtKept.size > 90) vtKept.clear(); vtKept.set(key, runs); return runs;
}
// one that flies, or has just stopped: as starShot (combat-stars.js)
function vtShot(ctx, name, deg, x, y, d, ms, v, gone = null, flash = 0) {
  const S = VT_SHOTS[name], C = vtTones(), much = vtShine(), a = deg * Math.PI / 180, u = [Math.cos(a), Math.sin(a)], n = [-u[1], u[0]], seed = Math.round(deg) + 720, left = gone === null ? 1 : Math.max(0, 1 - gone / 90), L = Math.min(S.long, d + 4) * left;
  const node = i => { const s = i ? (i % 2 ? 1 : -1) * S.wander * (0.4 + 0.6 * hash01(i * 3.3 + seed)) : 0, at = Math.min(d, i * S.kink); return [x - u[0] * (d - at) + n[0] * s, y - u[1] * (d - at) + n[1] * s, at]; };
  // the way it took still stands in the air, kink by kink, cools, and breaks to pieces
  for (let i = Math.max(0, Math.floor((d - v * (ms + S.hangs)) / S.kink)); i * S.kink < d - 2; i++) {
    const [x0, y0, from] = node(i), [x1, y1, to] = node(i + 1), age = (ms - from / v) / S.hangs; if (age < 0) break; if (age >= 1 || to <= from) continue;
    const m = Math.max(1, Math.round(Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)))), thick = S.trail * (1 - age * 0.9) > 1.3 ? 2 : 1;
    for (let j = 0; j < m; j++) {
      if (hash01(i * 7.7 + Math.floor(j / 3) * 1.9 + seed) < age * 1.5 - 0.35) continue;
      ctx.fillStyle = C[Math.max(2, Math.round(5.6 - age * 4.2 - (thick > 1 && j % 7 === 3 ? 1 : 0)))]; ctx.fillRect(Math.round(x0 + (x1 - x0) * j / m), Math.round(y0 + (y1 - y0) * j / m), thick, thick);
    }
    stGlow(ctx, x1, y1, 5 + S.trail * 3, C[3], 0.22 * (1 - age) * much);
  }
  if (S.rings) stRings(ctx, S.belly * 1.35, S.rings, C, x, y, u, n, d, ms, v);
  if (flash && ms < 90) { const k = 1 - ms / 90, fx = x - u[0] * d, fy = y - u[1] * d; stStar(ctx, fx, fy, flash * k, C); stGlow(ctx, fx, fy, 16, C[3], 0.6 * k * much); }
  if (L > 5) {
    if (S.core) stStreak(ctx, x, y, u, L * 0.92, S.core, C, ms, gone === null ? 0 : 1.2);
    vtInk(ctx, vtShape(name, S, Math.round(deg), Math.round(L / 6) * 6, Math.floor(ms / 45)), C, gone === null ? 0 : 1, Math.round(x), Math.round(y));
    for (let i = 4; i < L * 0.8; i += 7 + S.w * 2) stGlow(ctx, x - u[0] * i, y - u[1] * i, 6 + S.w * 2.6 * (1 - i / S.long), C[3], 0.34 * (1 - i / S.long) * much * left);
  }
  if (gone !== null) return;
  const beat = 0.84 + 0.26 * hash01(Math.floor(ms / 45) * 3.1); stStar(ctx, x, y, S.star * beat, C); stGlow(ctx, x, y, 8 + S.star * 1.9, C[3], 0.55 * much);
}
const vtLoose = o => cbLoose({ back: 20, ...o });       // (the head of his staff is that much further out than an arrow's point)

// ---- Static: it runs over whoever has it in them, the more the more there is; at five it can hold no more
function vtStatics(ctx) {
  for (const e of alive()) {
    if (!e.static || cb.g >= e.staticUntil) continue;
    const full = e.static >= 5, high = stHigh(e), hy = high * 0.52, rx = Math.max(9, (e.r || 0) + (e.boss ? 3 : 8)), cy = e.y - high * 0.46, slot = Math.floor(cb.g / 70), lines = [], C = vtTones(), much = vtShine();
    for (let i = 0; i < (full ? 5 : Math.ceil(e.static * 0.7)); i++) {
      const R = vtRnd(slot * 7 + i * 131 + (e.id || 1) * 1013), a = R() * 6.283, b = a + (0.6 + R()) * (R() < 0.5 ? -1 : 1), q = 0.78 + 0.34 * R();
      lines.push({ pts: vtPath(R, e.x + Math.cos(a) * rx * q, cy + Math.sin(a) * hy * q, e.x + Math.cos(b) * rx * 1.08 * q, cy + Math.sin(b) * hy * 1.05 * q, { step: 5, wild: 0.6, forks: 0 }).pts, w0: full ? 2.3 : 1.4, w1: 0.5 });
    }
    vtInk(ctx, vtRuns(lines), C, full ? 0 : 0.6);
    if (!full) continue;
    const r = rx + 7, turn = cb.g / 260;                 // Charged: a broken ring of it round their feet, as well
    for (let i = 0, m = Math.ceil(r * 7); i < m; i++) { const a = i / m * Math.PI * 2, k = (((a - turn) % 2.094) + 2.094) % 2.094; if (k > 1.35) continue; ctx.fillStyle = C[k > 1.15 ? 6 : k > 0.5 ? 4 : 2]; ctx.fillRect(Math.round(e.x + Math.cos(a) * r), Math.round(e.y + Math.sin(a) * r * 0.56), 1, 1); }
    stGlow(ctx, e.x, cy, 14 + rx, C[3], (0.13 + 0.05 * Math.sin(cb.g / 60)) * much);
  }
}

// ---- he holds the attack: it climbs from the rim of the circle to the head of his staff, on the staff's own side (never across his face), and gathers there. (x, y): his feet, at: the staff's head from there
function vtCharge(ctx, x, y, at, held, g) {
  const k = Math.min(1, held / 600), full = held >= 600, C = vtTones(), much = vtShine(), hx = x + at[0], hy = y + at[1], side = Math.sign(at[0]) || 1, lines = [], slot = Math.floor(g / 60);
  if (held > 120) for (let i = 0; i < (full ? 3 : 1 + Math.floor(k * 1.9)); i++) { const R = vtRnd(slot * 11 + i * 517); if (R() < 0.2) continue; const a = (R() - 0.35) * 2, fx = x + Math.cos(a) * 27 * side, fy = y + Math.sin(a) * 27 * 0.6; lines.push(...vtLines(vtPath(R, fx, fy, hx, hy, { step: 8, forks: 0.3 }), full ? 2.4 : 1.5, 1)); }
  if (lines.length) vtInk(ctx, vtRuns(lines), C, full ? 0 : 0.6);
  for (let i = 0; i < 7; i++) { const t = (g / 380 + hash01(i * 3.7)) % 1, a = i * 0.9 + g / 260, d = 17 * (1 - t) + 3; ctx.fillStyle = C[t > 0.6 ? 6 : 4]; ctx.fillRect(Math.round(hx + Math.cos(a) * d), Math.round(hy + Math.sin(a) * d * 0.8), 1, 1); }          // light that is drawn in
  const beat = 0.85 + 0.3 * hash01(slot * 2.3); stStar(ctx, hx, hy, (2.2 + 4.2 * k + (full ? 1.6 : 0)) * beat, C); stGlow(ctx, hx, hy, 4 + 3 * k, C[3], 0.4 * much);
}
// The wide light round what he gathers (the head of his staff, or of his bolt) is drawn before he is: it lies round him, not on his hair and face. (x, y): his feet, at: the point from there
function cbHalo(ctx, x, y, at, held, forge) { const k = Math.min(1, held / 600); stGlow(ctx, x + at[0], y + at[1], 8 + 14 * k, (forge ? fgTones() : vtTones())[3], (0.32 + 0.34 * k) * (forge ? fgShine() : vtShine())); }

// ---- the Blink: he is lightning, along the ground, from where he was to where he comes out
function vtBlinks(from, ms) {
  const h = cb.hero, R = vtRnd(Math.random() * 1e6), way = [[from.x, from.y - 7]]; let side = 1, kept = null;
  cb.bolts.push({ g0: cb.g, until: cb.g + ms + 340, draws(ctx, g) {
    const t = g - this.g0, C = vtTones(), end = way[way.length - 1], there = t >= ms;
    if (!there || !kept) {
      const dx = h.x - from.x, dy = h.y - from.y, L = Math.hypot(dx, dy); let last = Math.hypot(end[0] - from.x, end[1] + 7 - from.y);
      while (L - last > 13) { last += 13; const off = side * (3.5 + 4.5 * R()); side = -side; way.push([from.x + dx / L * last - dy / L * off, from.y - 7 + dy / L * last + dx / L * off]); }
      if (there) kept = [...way, [h.x, h.y - 7]];
    }
    const pts = kept ?? [...way, [h.x, h.y - 7]], k = there ? 1 + Math.min(3, Math.floor((t - ms) / 85)) : 0;
    vtInk(ctx, vtRuns([{ pts, w0: 3.4, w1: 5 }], [0, 0.08, 0.32, 0.56, 0.78][k], 5), C, [0, 0.6, 1.4, 2.2, 3][k]);
    for (const [x, y] of pts) stGlow(ctx, x, y, 17, C[3], [0.42, 0.26, 0.16, 0.08, 0.04][k] * vtShine());
    if (!there) { stStar(ctx, h.x, h.y - 9, 12, C); stGlow(ctx, h.x, h.y - 9, 24, C[3], 0.6 * vtShine()); }
  } });
}

// ---- a rune that he writes on the ground. The Rune Burst's is written while he lifts his staff, under whoever it is meant for, and goes with them
function vtTells(m, ms) {
  const h = cb.hero, e = cbNearest(h, T(7)), [ux, uy] = uv(h.aim), spot = e ?? { x: h.x + ux * T(m.ahead_tiles || 3), y: h.y + uy * T(m.ahead_tiles || 3) };
  const o = { x: spot.x, y: spot.y, foe: e, until: cb.g + ms, g0: cb.g, ground: true, update() { if (e && !e.dead) { o.x = e.x; o.y = e.y; } },
    draw(ctx) { const v = VFX['volt-trap-open']; vfxFrame(ctx, 'volt-trap-open', 'back', Math.min(v.frames - 5, Math.floor((cb.g - o.g0) * v.fps / 1000)), null, o.x, o.y, { his: true }); } };
  cb.objs.push(o); cb.told = o;
}
// how it stands there: it is written, turns for so long, and goes out
function vtRune(name, x, y, ms) {
  const open = VFX[`${name}-open`].frames * 1000 / VFX[`${name}-open`].fps;
  return [cbVfx(`${name}-open`, x, y), cbVfx(name, x, y, { delay: open, until: cb.g + ms })];
}

// ---- the Tempest's cloud: it comes in over the top of the field, and lights up from within where it strikes
function vtCloud(ms) {
  const o = { x: CB.MID, y: 0, g0: cb.g, until: cb.g + ms, over: true, shocks: [], draw(ctx) {
    const t = cb.g - o.g0, off = o.until - cb.g, down = 1 - (1 - Math.min(1, t / 420, off / 420)) ** 2, C = vtTones();
    for (const [name, pace, y] of [['volt-cloud-far', -70, -4], ['volt-cloud-near', 44, 0]]) {
      const w = VFX[name].frame[0], shift = (((cb.g / 1000 * pace) % w) + w) % w; for (let x = CB.L - w + shift; x < CB.R + w; x += w) vfxFrame(ctx, name, 'back', 0, null, Math.round(x), Math.round(y - 62 * (1 - down)), { his: true });
      if (name.endsWith('far')) for (const s of o.shocks) { const age = (cb.g - s.g0) / 260; if (age < 1) stGlow(ctx, s.x, 20, 46, C[3], 0.9 * (1 - age)); }
    }
    for (const s of o.shocks) { const age = (cb.g - s.g0) / 200; if (age < 1) stGlow(ctx, s.x, 30, 26, C[4], 0.7 * (1 - age) * vtShine()); }
  } };
  cb.objs.push(o); return o;
}
