// Keeper of the Light preview page: the Artificer's fire: what his crossbow shoots, the flames on whoever burns, burning ground, his mines, his bomb, his turrets, and the rope of fire between two of them.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const FG_FIRE = ['#2a0d12', '#74190f', '#c43a14', '#f57a1f', '#ffbe45', '#ffec9e', '#ffffff'];
const FG_MOST = 10;                                  // Burn stacks to ten (hero-builds.md)
const fgTones = () => $('power').checked && ST_TONES[$('rank').value] || FG_FIRE;
const fgShine = () => Math.min(1.1, 0.5 + 0.5 * rankLight('forge-')[0]);
const fgBurns = (e, n) => { e.burn = Math.min(FG_MOST, e.burn + n); };

// ---- a tongue of fire that stands on something, h px high, in the k-th of its eight drawings: white-hot at its foot, red at its rim and its tip. Each is painted once
const fgKept = new Map();
function fgTongue(h, k, C) {
  h = Math.max(3, Math.round(h)); k = ((k % 8) + 8) % 8; const key = `${h}|${k}|${C[3]}`; let c = fgKept.get(key); if (c) return c;
  const wide = Math.max(1.6, h * 0.3), w = Math.ceil(wide + h * 0.2) + 1, turn = k / 8 * Math.PI * 2;
  c = Object.assign(document.createElement('canvas'), { width: 2 * w + 1, height: h + 5 }); const p = c.getContext('2d'), tall = h * (0.84 + 0.16 * Math.sin(turn * 2 + 1));
  for (let j = 0; j < tall; j++) {
    const q = j / tall, half = wide * (q < 0.3 ? 0.62 + 0.38 * Math.sin(q / 0.3 * Math.PI / 2) : ((1 - q) / 0.7) ** 0.9), mid = w + Math.sin(turn + q * 4.6) * q * h * 0.15;
    for (let i = Math.ceil(mid - half); i <= mid + half; i++) { p.fillStyle = C[Math.max(1, Math.min(6, Math.round(6.2 - Math.abs(i - mid) / Math.max(0.8, half) * 2 - q * 3.6)))]; p.fillRect(i, h + 4 - j, 1, 1); }
  }
  if (k % 3 === 1) { p.fillStyle = C[3]; p.fillRect(Math.round(w + Math.sin(turn + 4.6) * h * 0.15), h + 2 - Math.ceil(tall), 1, 2); }          // (a bit of it that has come off)
  fgKept.set(key, c); return c;
}
function fgFlame(ctx, x, y, h, k, C) { const c = fgTongue(h, k, C); ctx.drawImage(c, Math.round(x) - (c.width - 1) / 2, Math.round(y) - c.height + 1); }
function fgBlot(ctx, x, y, r, col) { ctx.fillStyle = col; for (let j = -Math.floor(r); j <= r; j++) { const w = Math.floor(Math.sqrt(Math.max(0, r * r - j * j))); ctx.fillRect(Math.round(x) - w, Math.round(y) + j, 2 * w + 1, 1); } }
// The sparks that something sheds on its way: at(t) says where it was t ms after it set off. Each drifts, falls, and goes out; ends: when it stopped. (A third number from at is the ground there: they fall no further)
function fgSheds(ctx, at, t, C, { every = 16, lives = 280, wide = 3, seed = 1, ends = 1e9 } = {}) {
  for (let i = Math.max(1, Math.ceil((t - lives) / every)); i * every <= Math.min(t, ends); i++) {
    const age = (t - i * every) / lives, [x, y, floor = 1e9] = at(i * every), a = hash01(i * 3.3 + seed), b = hash01(i * 5.9 + seed), s = age * lives / 1000, q = b > 0.58 && age < 0.45 ? 2 : 1;
    ctx.fillStyle = C[Math.max(1, Math.round(6 - age * 4.8))]; ctx.fillRect(Math.round(x + (a - 0.5) * wide * 2 * (1 + age * 2.4)), Math.round(Math.min(floor, y - b * 60 * s + 260 * s * s)), q, q);
  }
}

// ---- what he shoots. long: how much of its fire flies with it; w: how thick, rough: how torn that is; star: at its point; every: it sheds a spark each so many px, for hangs ms, wander px to the side; size: how long the bolt itself is;
// tongues: how many come off it and curl away; rings: it leaves one behind each so many px; turns: it is a thing that turns over, on a sheet of its own (art/src/handdrawn/forge.py)
const FG_SHOTS = {
  'bolt':           { long: 40, w: 5, rough: 0.34, star: 4.6, every: 8, hangs: 300, wander: 2.4, size: 9 },
  'cranked-bolt':   { long: 74, w: 6.4, rough: 0.3, star: 7.4, every: 7, hangs: 360, wander: 3.4, size: 11, tongues: 2, rings: 42 },
  'firebrand-bolt': { long: 104, w: 15, rough: 0.42, star: 11, every: 4.4, hangs: 480, wander: 7, size: 12, tongues: 5, rings: 58 },
  'ballista-bolt':  { long: 50, w: 5, rough: 0.34, star: 5.4, every: 8, hangs: 300, wander: 2.6, size: 12 },
  'scatter-charge': { long: 30, w: 4.4, rough: 0.5, star: 0, every: 4.4, hangs: 380, wander: 3.4, turns: 'forge-charge' },
};
const shotLooks = s => ST_SHOTS[s.name] ?? VT_SHOTS[s.look || s.name] ?? FG_SHOTS[s.look || s.name];          // one that is drawn on the page, and leaves something behind
const shotDraws = name => ST_SHOTS[name] ? starShot : VT_SHOTS[name] ? vtShot : fgShot;
const fgLoose = o => cbLoose({ back: 18, ...o });       // (the bolt's head is that much further out than he is)
// the bolt itself, its point at (x, y): a head that glows, a short shaft, two vanes
function fgBolt(ctx, x, y, u, size, C) {
  const n = [-u[1], u[0]], at = (d, s, c) => { ctx.fillStyle = c; ctx.fillRect(Math.round(x - u[0] * d + n[0] * s), Math.round(y - u[1] * d + n[1] * s), 1, 1); };
  for (let d = 3; d <= size; d += 0.5) for (const s of [-1.6, 1.6]) at(d, s, '#2a1018');
  for (let d = size - 4; d <= size; d += 0.5) for (const s of [-1, 1]) at(d + 0.6, s * 1.9, d < size - 2 ? '#f0683a' : '#b02a1c');
  for (let d = 3; d <= size; d += 0.5) for (const s of [-0.5, 0.5]) at(d, s, s < 0 ? '#d08a4a' : '#8a4a28');
  for (let d = 0; d <= 4; d += 0.5) for (let s = -Math.min(2, d * 0.7); s <= Math.min(2, d * 0.7) + 0.01; s += 0.5) at(d, s, C[d < 2 ? 6 : Math.abs(s) > 1.2 ? 4 : 5]);
}
// one that flies, or has just stopped: as starShot (combat-stars.js)
function fgShot(ctx, name, deg, x, y, d, ms, v, gone = null, flash = 0) {
  const S = FG_SHOTS[name], C = fgTones(), much = fgShine(), a = deg * Math.PI / 180, u = [Math.cos(a), Math.sin(a)], n = [-u[1], u[0]], seed = Math.round(deg) + 720, left = gone === null ? 1 : Math.max(0, 1 - gone / 110), L = Math.min(S.long, d) * left;
  fgSheds(ctx, t => [x - u[0] * (d - t * v), y - u[1] * (d - t * v), y - u[1] * (d - t * v) + 14], ms, C, { every: S.every / v, lives: S.hangs, wide: S.wander, seed, ends: d / v });
  if (S.rings) stRings(ctx, S.w * 0.95, S.rings, C, x, y, u, n, d, ms, v);
  if (flash && ms < 90) { const k = 1 - ms / 90, fx = x - u[0] * d, fy = y - u[1] * d; stStar(ctx, fx, fy, flash * k, C); stGlow(ctx, fx, fy, 16, C[3], 0.6 * k * much); }
  if (L > 3) {
    const head = S.turns ? 3 : Math.min(3, L / 3); stStreak(ctx, x - u[0] * head, y - u[1] * head, u, Math.max(1, L - head), S.w, C, ms, S.turns ? 1.4 : gone === null ? 0 : 1.2, S.rough);
    if (S.tongues) {                                 // each comes off it near its head, goes back along it, and curls away
      const lines = [], at = (e, s) => [x - u[0] * e + n[0] * s, y - u[1] * e + n[1] * s];
      for (let i = 0; i < S.tongues; i++) {
        const k = (ms / 150 + i / S.tongues) % 1, side = i % 2 ? 1 : -1, from = 4 + k * L * 0.6, out = S.w * (0.2 + 0.75 * Math.sin(k * Math.PI) ** 0.7), l = (9 + S.w * 0.9) * (1 - k * 0.4); if (from + l > L + 12) continue;
        lines.push({ pts: [at(from, side * S.w * 0.16), at(from + l * 0.45, side * out * 0.62), at(from + l, side * out)], w0: Math.max(1.4, S.w * 0.36 * (1 - k * 0.6)), w1: 0.4 });
      }
      if (lines.length) vtInk(ctx, vtRuns(lines), C, 0.6);
    }
    for (let i = S.w; i < L * 0.8; i += 6 + S.w) stGlow(ctx, x - u[0] * i, y - u[1] * i, 6 + S.w * 1.5 * (1 - i / S.long), C[3], 0.32 * (1 - i / S.long) * much * left);
  }
  if (gone !== null) return;
  if (S.turns) {
    const s = ARTS.summons[S.turns], A = s.actions[0], k = Math.floor(ms * A.fps / 1000) % A.frames; summonFrame(ctx, S.turns, A.action, k, null, x, y + 4); fgFuse(ctx, x, y + 4, A.spark[k], ms, C, 3.4); stGlow(ctx, x, y, 14, C[3], 0.4 * much); return;
  }
  const beat = 0.84 + 0.22 * Math.sin(ms / 21); if (S.star < 9) { fgBolt(ctx, x, y, u, S.size, C); stStar(ctx, x - u[0], y - u[1], S.star * beat, C); } else { fgBlaze(ctx, x, y, u, S.w * 0.52, ms, C); stStar(ctx, x, y, S.star * beat, C); }
  stGlow(ctx, x, y, 8 + S.star * 1.8, C[3], 0.55 * much);
}
// a head of fire, round before and drawn out behind; r px wide each way
function fgBlaze(ctx, x, y, u, r, ms, C) {
  const n = [-u[1], u[0]], R = Math.ceil(r * 2) + 1;
  for (let j = -R; j <= R; j++) for (let i = -R; i <= R; i++) {
    const a = -(i * u[0] + j * u[1]), b = i * n[0] + j * n[1], turn = Math.atan2(b, a), rr = r * (1 + 0.16 * Math.sin(turn * 3 + ms / 33) + 0.1 * Math.sin(turn * 5 - ms / 21)), q = Math.hypot(a / (a > 0 ? rr * 2 : rr), b / rr);
    if (q <= 1) { ctx.fillStyle = C[q > 0.86 ? 2 : q > 0.68 ? 3 : q > 0.48 ? 4 : q > 0.3 ? 5 : 6]; ctx.fillRect(Math.round(x) + i, Math.round(y) + j, 1, 1); }
  }
}
// a fuse that burns down: (x, y) is what it belongs to, spark: where its end is from there, and whether that is seen
function fgFuse(ctx, x, y, spark, ms, C, big = 3) {
  if (!spark?.[2]) return; const sx = x + spark[0], sy = y + spark[1], beat = hash01(Math.floor(ms / 50) * 2.7);
  stStar(ctx, sx, sy, big * (0.75 + 0.5 * beat), C); stGlow(ctx, sx, sy, 7 + big, C[4], 0.5 * fgShine());
}

// ---- Burn: flames stand on whoever has it in them, the more and the higher the more there is. From eight on a ring of them stands round their feet as well: now they Overheat
const FG_AT = [[0.55, 0], [0.95, 0.12], [0.98, 0.34], [0.8, 0.54], [0.4, 0.2]];           // how far out, how far up
function fgBurning(ctx, e, half) {
  const n = e.burn, hot = n >= 8, lift = e.lift ? cbLiftH(e) : 0, high = stHigh(e) - lift, rx = Math.max(7, (e.r || 0) + (e.boss ? 2 : 6)), C = fgTones(), k = Math.floor(cb.g / 75), seed = e.id || 1, x = e.x, y = e.y - lift;
  if (hot) for (let i = 0; i < 10; i++) {
    const w = i / 10 * Math.PI * 2 + 0.3 + (seed % 7), s = Math.sin(w); if ((s < 0) !== (half < 0)) continue;
    fgFlame(ctx, x + Math.cos(w) * (rx + 7), y + s * (rx + 7) * 0.5 + 1, 6 + 4 * hash01(i * 2.3 + seed), k + i * 3, C);
  }
  if (half < 0) return;
  for (let i = 0, all = Math.min(9, Math.ceil(n * 0.9)); i < all; i++) {
    const [out, up] = FG_AT[i >> 1], side = (i % 2 ? 1 : -1) * (seed % 2 ? 1 : -1); fgFlame(ctx, x + side * rx * out, y - up * high + 2, 4 + Math.min(6, n * 0.7) * (0.7 + 0.5 * hash01(i * 3.1 + seed)) * (up ? 0.9 : 1.1), k + i * 3, C);
  }
  for (let i = 0; i < (hot ? 7 : Math.ceil(n / 2)); i++) { const t = (cb.g / 620 + hash01(i * 4.7 + seed)) % 1; ctx.fillStyle = C[t < 0.3 ? 5 : t < 0.65 ? 4 : 2]; ctx.fillRect(Math.round(x + (hash01(i * 7.1 + seed) - 0.5) * 2 * rx + Math.sin(t * 7 + i) * 2), Math.round(y - 4 - t * high * 0.95), 1, hot && t < 0.4 ? 2 : 1); }
  stGlow(ctx, x, y - high * 0.4, 12 + rx + n, C[3], (0.1 + 0.022 * n + (hot ? 0.08 * Math.sin(cb.g / 55) : 0)) * fgShine());
}
function fgStands(list) {                            // each flame before or behind whoever is there
  for (const e of alive()) if (e.burn) { if (e.burn >= 8) list.push({ y: e.y - 0.4, draw: c => fgBurning(c, e, -1) }); list.push({ y: e.y + (e.before || 0) + 0.4, draw: c => fgBurning(c, e, 1) }); }
  for (const o of cb.objs) if (o instanceof FgFire && cb.g >= o.g0) list.push({ y: o.y + 3, draw: c => o.stands(c) });
}
// Overheat: fire leaps from one to the other
function fgLeaps(e, o, does) {
  const [x0, y0] = body(e), [x1, y1] = body(o, e), ms = 200, at = t => { const k = Math.min(1, t / ms); return [x0 + (x1 - x0) * k, y0 + (y1 - y0) * k - 80 * k * (1 - k)]; }, seed = Math.random() * 99;
  cb.bolts.push({ g0: cb.g, until: cb.g + ms + 300, draws(ctx, g) {
    const t = g - this.g0, C = fgTones(); fgSheds(ctx, at, t, C, { every: 7, lives: 300, wide: 3, seed, ends: ms }); if (t >= ms) return;
    for (let j = 9; j >= 0; j--) if (t - j * 8 >= 0) { const [x, y] = at(t - j * 8); fgBlot(ctx, x, y, 5 - j * 0.45, C[Math.max(1, Math.round(6 - j * 0.55))]); }
    const [x, y] = at(t); stStar(ctx, x, y, 7, C); stGlow(ctx, x, y, 22, C[3], 0.6 * fgShine());
  } });
  cbAt(cb.g + ms, does);
}

// ---- burning ground: it catches when what sets it on fire has come by (after), burns for ms, and burns down. Whoever stands in it has a Burn more each half second
class FgFire {
  constructor(x, y, ms, after = 0, next = new Map()) {          // (next: when it burns each of them again; those of one line have it in common)
    this.opens = VFX['forge-line-open'].frames * 1000 / VFX['forge-line-open'].fps; this.shuts = VFX['forge-line-out'].frames * 1000 / VFX['forge-line-out'].fps;
    Object.assign(this, { x: Math.round(x), y: Math.round(y), g0: cb.g + after, burnt: cb.g + after + ms, until: cb.g + after + ms + this.shuts, ground: true, his: true, turn: Math.random() * 600, next });
  }
  get now() { const t = cb.g - this.g0, w = cb.g - this.burnt; return t < 0 ? null : t < this.opens ? ['forge-line-open', t] : w < 0 ? ['forge-line', t + this.turn] : ['forge-line-out', w]; }
  k([name, t]) { return Math.floor(t * VFX[name].fps / 1000); }
  update() {
    if (cb.g < this.g0 || cb.g >= this.burnt) return;
    for (const e of alive()) if (cb.g >= (this.next.get(e) || 0)) { const q = nearOn(e, this), r = e.r || 0; if (Math.abs(q.x - this.x) < 17 + r && Math.abs(q.y - this.y) < 11 + r * 0.6) { this.next.set(e, cb.g + 500); fgBurns(e, 1); } }
  }
  draw(ctx) { const n = this.now; if (n) vfxFrame(ctx, n[0], 'back', this.k(n), null, this.x, this.y, { his: true }); }
  stands(ctx) { const n = this.now; if (n) vfxFrame(ctx, n[0], 'front', this.k(n), null, this.x, this.y, { his: true }); }
  lights() { const n = this.now; return n ? [[n[0], this.k(n), this.x, this.y]] : []; }
}

// ---- his things: which drawing of one is up, t ms after it began (once: it stops at the last)
const fgAct = (name, action) => ARTS.summons[name].actions.find(a => a.action === action);
const fgLasts = (name, action) => { const a = fgAct(name, action); return a.frames * 1000 / a.fps; };
function fgShows(ctx, name, action, t, x, y, dir = null, once = false) { const a = fgAct(name, action), k = Math.floor(Math.max(0, t) * a.fps / 1000); summonFrame(ctx, name, action, once ? Math.min(a.frames - 1, k) : k, dir, Math.round(x), Math.round(y)); }

// ---- a mine. from: where it is tossed from ([x, y, how high]; without one he has left it there), after: when, ms from now; it lands, springs open, waits with its eye on you, and goes off when somebody comes near (o.near, px) or its turn comes
function fgMine(x, y, o) {
  const g0 = cb.g + (o.after || 0), fly = o.from ? 360 : 0, down = g0 + fly, lands = fgLasts('forge-mine', 'land'); let lid = null;
  const at = t => { const k = Math.min(1, t / fly), [fx, fy, fz] = o.from; return [fx + (x - fx) * k, fy + (y - fy) * k, fz * (1 - k) + 100 * k * (1 - k)]; };
  const m = { x, y, until: cb.g + 20000, done: false, sortY: () => y, update() {
    if (m.done || cb.g < down + (o.arm_ms ?? 0) || lid !== null) return;
    if (alive().some(e => dist(e, m) < (o.near ?? 14) + (e.r || 0))) o.trips(m);
  }, springs() { if (lid === null) lid = cb.g; },        // its lid springs up: it is about to go
  blow() { if (m.done) return; m.done = true; m.until = 0; o.blows(m); }, draw(ctx) {
    const t = cb.g - g0, C = fgTones(); if (t < 0) return;
    if (t < fly) { const [gx, gy, z] = at(t); groundShadow(ctx, gx, gy, 6, 2); fgSheds(ctx, s => { const [a, b, c] = at(s); return [a, b - c - 4, b]; }, t, C, { every: 14, lives: 200, wide: 2, seed: x }); fgShows(ctx, 'forge-mine', 'toss', t, gx, gy - z); return; }
    groundShadow(ctx, x, y, 9, 3); if (lid !== null) { fgShows(ctx, 'forge-mine', 'blow', cb.g - lid, x, y, null, true); stGlow(ctx, x, y - 6, 18, C[4], 0.7); return; }
    if (cb.g - down < lands) { fgShows(ctx, 'forge-mine', 'land', cb.g - down, x, y, null, true); return; }
    const i = cb.g - down - lands; fgShows(ctx, 'forge-mine', 'idle', i, x, y); stGlow(ctx, x, y - 5, 12, C[3], 0.42 * Math.max(0, Math.cos(i / 800 * Math.PI * 2)) + 0.08);
  } };
  return m;
}
// a fuse that runs along the ground from one mine to the next; little flames stand where it has been
function fgRuns(p, q, ms) {
  const L = Math.hypot(q.x - p.x, q.y - p.y), n = Math.max(2, Math.round(L / 6)), seed = p.x + q.y;
  cb.bolts.push({ g0: cb.g, until: cb.g + ms + 380, draws(ctx, g) {
    const t = g - this.g0, C = fgTones(), at = k => [p.x + (q.x - p.x) * k + Math.sin(k * n * 1.7 + seed) * 1.6, p.y + (q.y - p.y) * k + Math.cos(k * n * 1.3 + seed) * 1.2];
    for (let i = 0; i <= n; i++) { const age = (t - i / n * ms) / 380; if (age < 0 || age >= 1) continue; const [x, y] = at(i / n); fgFlame(ctx, x, y, (4 + 5 * hash01(i * 3.7 + seed)) * (age < 0.2 ? 0.6 + age * 2 : 1.12 - age), Math.floor(g / 70) + i, C); }
    if (t < ms) { const [x, y] = at(t / ms); stStar(ctx, x, y - 2, 6, C); stGlow(ctx, x, y - 2, 18, C[3], 0.6 * fgShine()); }
  } });
}

// ---- his bomb on its way from one bounce to the next: it turns over, hotter each time (heat: 0 to 2); it lies pressed flat for a moment, and is drawn out as it leaves the ground
const FG_SIT = 55;
function fgBomb(x, y, tx, ty, ms, heat, o = {}) {
  const g0 = cb.g, sit = o.from ? 0 : FG_SIT, z0 = o.from || 0, high = o.high ?? 26, fuse = (action, k) => fgAct('forge-bomb', action).spark[k];
  const at = t => { const k = Math.max(0, Math.min(1, (t - sit) / ms)); return [x + (tx - x) * k, y + (ty - y) * k, z0 * (1 - k) + high * 4 * k * (1 - k)]; };
  cb.objs.push({ until: g0 + sit + ms, sortY: () => at(cb.g - g0)[1], draw(ctx) {
    const t = cb.g - g0, [gx, gy, z] = at(t), C = fgTones(), leaves = t < sit + 62 && !z0, action = leaves ? `bounce-${heat}` : `spin-${heat}`, k = leaves ? (t < sit ? 0 : 1) : Math.floor((t + x) / 62) % 8;
    groundShadow(ctx, gx, gy, Math.round(9 - 4 * z / high), 3);
    fgSheds(ctx, s => { const [a, b, c] = at(s); return [a, b - c - 9, b]; }, t, C, { every: 9, lives: 320, wide: 3, seed: x + y });
    for (let j = 7; j > 0; j--) if (t - j * 11 > sit) { const [a, b, c] = at(t - j * 11); fgBlot(ctx, a, b - c - 8, 5.6 - j * 0.66, C[Math.max(1, Math.round(3.8 + heat * 0.6 - j * 0.45))]); }          // (the fire behind it)
    summonFrame(ctx, 'forge-bomb', action, k, null, Math.round(gx), Math.round(gy - z)); fgFuse(ctx, gx, gy - z, fuse(action, k), t, C, 3.6); stGlow(ctx, gx, gy - z - 8, 20 + 5 * heat, C[3], (0.3 + 0.14 * heat) * fgShine());
  } });
  return sit + ms;
}

// ---- a turret: it builds itself, watches, shoots, and folds up in the end. [x, y]: the ground under it
class FgTurret {
  constructor(x, y, a, surged) { Object.assign(this, { x: Math.round(x), y: Math.round(y), a, surged, g0: cb.g, built: cb.g + fgLasts('ballista-turret', 'build'), folds: null, dir: dirOf8(cb.hero.aim), shot: -1e9 }); this.next = this.built + 60; this.until = this.built + a.lasts_s * 1000 + 1e4; this.ends = this.built + a.lasts_s * 1000; }
  get up() { return this.folds === null; }
  get mouth() { const [x, y] = ARTS.summons['ballista-turret'].muzzle[this.dir]; return [this.x + x, this.y + y]; }
  shuts() { if (this.up) { this.folds = cb.g; this.until = cb.g + fgLasts('ballista-turret', 'fold'); cbAt(this.until - 40, () => cbVfx('forge-land', this.x, this.y, { his: true })); } }
  update() {
    if (!this.up) return; if (cb.g >= this.ends) { this.shuts(); return; } if (cb.g < this.next) return; this.next = cb.g + this.a.fire_ms;
    const e = cbNearest(this, T(9)); if (!e) return; const [bx, by] = body(e, this); this.dir = dirOf8(Math.atan2(by - this.y + 20, bx - this.x) * 180 / Math.PI); this.shot = cb.g;
    const [mx, my] = this.mouth, deg = Math.atan2(by - my, bx - mx) * 180 / Math.PI; cbVfx('forge-snap', mx, my, { his: true, dir: this.dir, foot: this.y });
    cbLoose({ name: 'ballista-bolt', back: 10, x: mx, y: my, deg, range: T(9), pierce: true, onHit: (o, s) => { cbStruck('forge-hit', s.x, s.y, s.deg); fgBurns(o, 1); cbHit(o, { what: 'Turret bolt', dmg: this.a.damage * 100, tier: 'light', src: [this.x, this.y], quiet: true }); } });
  }
  blocks(px, py, e) { return e && Math.hypot(px - this.x, py - this.y) < 9; }
  sortY() { return this.y; }
  draw(ctx) {
    const name = 'ballista-turret', t = cb.g - this.g0, s = cb.g - this.shot, build = cb.g < this.built; groundShadow(ctx, this.x, this.y, 13, 4);
    if (!this.up) fgShows(ctx, name, 'fold', cb.g - this.folds, this.x, this.y, this.dir, true); else if (build) fgShows(ctx, name, 'build', t, this.x, this.y, this.dir, true);
    else if (s < fgLasts(name, 'fire')) fgShows(ctx, name, 'fire', s, this.x, this.y, this.dir, true); else fgShows(ctx, name, 'idle', t, this.x, this.y, this.dir);
    if (build || !this.up) return;
    const [cx, cy] = ARTS.summons[name].chimney[this.dir], C = fgTones();                 // embers out of its chimney, more of them as it shoots
    for (let i = 0; i < (s < 420 ? 7 : 3); i++) { const k = (cb.g / 700 + hash01(i * 4.1 + this.x)) % 1; ctx.fillStyle = C[k < 0.35 ? 5 : k < 0.7 ? 3 : 2]; ctx.fillRect(Math.round(this.x + cx + Math.sin(k * 5 + i * 2) * 3 * k), Math.round(this.y + cy - k * 17), 1, 1); }
  }
}
// the rope of fire between two of them: it hangs from mouth to mouth, waves, and burns upwards. Painted eighteen times a second, and laid out piece by piece, each before or behind whoever is there
class FgRope {
  constructor(tick) { Object.assign(this, { tick, next: 0, until: 1e12, slot: null, g0: cb.g }); }
  get two() { const [p, q] = cb.turrets.filter(t => t.up && cb.g < t.until && cb.g >= t.built); return p && q ? [p, q] : null; }
  get hot() { return cb.turrets.some(t => t.up && t.surged); }
  update() {
    const two = this.two; if (cb.turrets.filter(t => t.up && cb.g < t.until).length < 2) { this.until = 0; cb.beam = null; return; } if (!two) { this.g0 = cb.g; return; }
    if (cb.g < this.next) return; this.next = cb.g + this.tick / (this.hot ? 2 : 1); const [p, q] = two;
    for (const e of alive()) { const [d] = segDist(nearOn(e, { x: (p.x + q.x) / 2, y: (p.y + q.y) / 2 }), p, q); if (Math.min(d, segDist(e, p, q)[0]) < 14 + (e.r || 0)) { fgBurns(e, 1); cbHit(e, { what: 'Fire rope', dmg: 20, tier: 'light', src: [e.x, e.y - 4], quiet: true }); } }
  }
  paints(p, q) {
    const x0 = p.x, y0 = p.y - 19, x1 = q.x, y1 = q.y - 19, dx = x1 - x0, dy = y1 - y0, flat = Math.abs(dx) >= Math.abs(dy), n = Math.max(2, Math.round(Math.max(Math.abs(dx), Math.abs(dy)))), s = this.slot, C = fgTones(), hot = this.hot, pad = 26;
    const l = Math.min(x0, x1) - pad, t = Math.min(y0, y1) - pad, c = this.c ??= document.createElement('canvas'); c.width = Math.abs(dx) + 2 * pad; c.height = Math.abs(dy) + 2 * pad; const ctx = c.getContext('2d'), grown = Math.min(1, (cb.g - this.g0) / 220);
    for (let m = 0; m <= n * grown; m++) {
      const k = m / n, in0 = Math.min(1, m / 9, (n - m) / 9 + (grown < 1 ? 1 : 0)), wave = (Math.sin(m * 0.085 - s * 0.55) * 2.6 + Math.sin(m * 0.21 + s * 0.8) * 1.2 + Math.sin(k * Math.PI) * 3) * in0, beat = hot ? 1 + 0.7 * Math.max(0, Math.sin(m * 0.12 - s * 1.1)) ** 3 : 1;
      const lick = (Math.max(0, Math.sin(m * 0.34 + s * 1.9)) * Math.max(0.15, Math.sin(m * 0.127 - s * 0.7 + 1)) + 0.25 * hash01(m * 1.7 + s * 3.1)) * in0 * beat, x = Math.round(x0 + dx * k - l), y = Math.round(y0 + dy * k - t);
      const R = flat ? [[4 + 14 * lick, 4, 2], [3.2 + 10 * lick, 3, 3], [2.4 + 5.6 * lick, 2.4, 4], [1.6 + 2.4 * lick, 1.6, 5], [0.8, 0.8, 6]] : [[3.4 + 5.5 * lick, 3.4 + 5.5 * hash01(m * 0.9 + s), 2], [2.8 + 3.4 * lick, 3, 3], [2.4, 2.4, 4], [1.5, 1.5, 5], [0.7, 0.7, 6]];
      for (const [a, b, tone] of R) { const u = Math.round(a * in0 * (tone > 2 ? beat : 1)), d = Math.round(b * in0 * (tone > 2 ? beat : 1)); ctx.fillStyle = C[tone]; if (flat) ctx.fillRect(x, y + Math.round(wave) - u, 1, u + d + 1); else ctx.fillRect(x + Math.round(wave) - u, y, u + d + 1, 1); }
    }
    this.corner = [l, t]; this.flat = flat;
  }
  drawList() {
    const two = this.two; if (!two) return []; const [p, q] = two, slot = Math.floor(cb.g / 55); if (slot !== this.slot) { this.slot = slot; this.paints(p, q); }
    const [l, t] = this.corner, c = this.c, long = this.flat ? c.width : c.height, got = [];
    for (let i = 0; i < long; i += 12) {
      const w = Math.min(12, long - i), on = this.flat ? l + i + 6 : t + i + 6 + 19, k = this.flat ? Math.max(0, Math.min(1, (on - p.x) / ((q.x - p.x) || 1))) : 0, y = this.flat ? p.y + (q.y - p.y) * k : on;
      got.push({ y, draw: ctx => { if (this.flat) ctx.drawImage(c, i, 0, w, c.height, l + i, t, w, c.height); else ctx.drawImage(c, 0, i, c.width, w, l, t + i, c.width, w); } });
    }
    got.push({ y: Math.max(p.y, q.y), draw: ctx => { const L = Math.hypot(q.x - p.x, q.y - p.y), C = fgTones(); for (let i = 8; i < L; i += 15) stGlow(ctx, p.x + (q.x - p.x) * i / L, p.y - 20 + (q.y - p.y) * i / L, 19, C[3], (0.26 + 0.06 * Math.sin(cb.g / 60 + i)) * fgShine()); } });
    return got;
  }
}

// the blast that he leaps out of: he is in front of it, but not when he leaps away from us
const fgHopFoot = (y, uy) => y - (uy < -0.3 ? 0 : 7);

// ---- he winds it: sparks spray from the winch with each click, the bolt's head begins to burn, and at the full a star stands on it. (x, y): his feet, at: the bolt's point from there, dir: the way he looks
function fgCharge(ctx, x, y, at, held, g, dir) {
  const k = Math.min(1, held / 600), full = held >= 600, C = fgTones(), much = fgShine(), u = VEC[dir], hx = x + at[0], hy = y + at[1], bx = hx - u[0] * 17, by = hy - u[1] * 13 + 1, slot = Math.floor(g / 75);
  if (held > 90) for (let i = 0; i < 9; i++) {           // off the winch, away from where he aims
    const t = ((g / 230 + i / 9) % 1), a = Math.atan2(-u[1], -u[0]) + (hash01(i * 3.1 + Math.floor(g / 230 + i / 9)) - 0.5) * 2, r = 4 + 15 * t; if (hash01(i * 1.9 + slot) > 0.5 + 0.5 * k) continue;
    ctx.fillStyle = C[Math.max(1, Math.round(6 - t * 4))]; ctx.fillRect(Math.round(bx + Math.cos(a) * r), Math.round(by + Math.sin(a) * r * 0.8 + 12 * t * t), t < 0.4 ? 2 : 1, 1);
  }
  for (let i = 0; i < 1 + Math.round(k); i++) fgFlame(ctx, hx - u[0] * i * 4, hy - u[1] * i * 4 + 1, (3 + 5.5 * k) * (1 - i * 0.35), slot + i * 3, C);          // (at the bolt's head alone: his face is close behind it)
  for (let i = 0; i < 5; i++) { const t = (g / 420 + hash01(i * 3.7)) % 1, a = i * 1.26 + g / 300, d = 14 * (1 - t) + 2; ctx.fillStyle = C[t > 0.6 ? 5 : 3]; ctx.fillRect(Math.round(hx + Math.cos(a) * d), Math.round(hy + Math.sin(a) * d * 0.8), 1, 1); }          // heat that is drawn in
  if (full) stStar(ctx, hx, hy, 5.8 + 1.6 * hash01(slot * 2.3), C); stGlow(ctx, hx, hy, 4 + 3 * k, C[3], 0.36 * much);
}
