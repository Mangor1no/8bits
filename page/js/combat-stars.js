// Keeper of the Light preview page: the Archer's starlight: his arrows in flight, the stars they leave along their way, the Mark, and what his four Arts put on the field.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const ST_NIGHT = ['#171a52', '#34409c', '#5a74dc', '#8fb0ff', '#c6dcff', '#f0f6ff', '#ffffff'];
const ST_TONES = { Flickering: ['#241048', '#4a2490', '#7c3ad6', '#a060ff', '#ccaaff', '#efe2ff', '#ffffff'], Keeper: ['#5a2c08', '#a8620e', '#e09a1e', '#ffc94a', '#ffe69a', '#fff6d8', '#ffffff'] };
const ST_VENOM = ['#12301c', '#28602a', '#4f9630', '#88c83a', '#c4f05c', '#efffb4', '#ffffff'];
// what flies: long and wide, its streak; star: at its point (0: the arrow itself is seen there); every: a star stays behind each so many px, for hangs ms, wander: how far off to the side; lines: joined like a picture in the sky;
// winds: how wide two threads of light wind round it; rings: one stays behind each so many px; bare: a splinter of a star and no arrow
const ST_SHOTS = {
  'arrow':         { long: 42, wide: 3.4, star: 4.4, every: 22, hangs: 280, wander: 4 },
  'volley-arrow':  { long: 44, wide: 3.6, star: 5, every: 18, hangs: 300, wander: 5 },
  'piercing-shot': { long: 66, wide: 4.6, star: 7, every: 24, hangs: 420, wander: 6, rings: 46 },
  'starshot':      { long: 74, wide: 6.4, star: 9.5, every: 21, hangs: 620, wander: 10, lines: true, winds: 5 },
  'comet-draw':    { long: 136, wide: 12, star: 15, every: 25, hangs: 820, wander: 16, lines: true, winds: 9, rings: 56 },
  'venom-arrow':   { long: 34, wide: 4, star: 5, every: 12, hangs: 380, wander: 5, venom: true },
  'star-shard':    { long: 40, wide: 3.6, star: 6.5, every: 14, hangs: 300, wander: 4, bare: true },
};
const stLooses = (name, dir = dir8(cb.hero.aim)) => cbVfx(name, cb.hero.x, cb.hero.y, { his: true, dir });          // the light at his bow
const stTones = S => S.venom ? ST_VENOM : $('power').checked && ST_TONES[$('rank').value] || ST_NIGHT;
const stShine = S => S.venom ? 0.8 : Math.min(1.1, 0.5 + 0.5 * rankLight('sky-')[0]);

// a round light, solid pixels in soft steps, laid on by adding
const stDiscs = {};
function stGlow(ctx, x, y, r, col, a) {
  r = Math.round(r); if (r < 2 || a <= 0.01) return;
  const c = stDiscs[r + col] ??= (() => {
    const c = Object.assign(document.createElement('canvas'), { width: 2 * r + 1, height: 2 * r + 1 }), p = c.getContext('2d'); p.fillStyle = col;
    for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) { const q = 1 - (i * i + j * j) / (r * r); if (q > 0) { p.globalAlpha = q * q; p.fillRect(i + r, j + r, 1, 1); } }
    return c;
  })();
  const was = ctx.globalCompositeOperation; ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = Math.min(1, a); ctx.drawImage(c, Math.round(x) - r, Math.round(y) - r); ctx.globalAlpha = 1; ctx.globalCompositeOperation = was;
}
// a star with four points
function stStar(ctx, x, y, long, C, heat = 6) {
  if (long < 0.7) return; x = Math.round(x); y = Math.round(y);
  const n = Math.ceil(long * 1.2);
  for (let j = -n; j <= n; j++) for (let i = -n; i <= n; i++) {
    const q = Math.sqrt(Math.abs(i) / long) + Math.sqrt(Math.abs(j) / (long * 1.2)); if (q > 1) continue;
    ctx.fillStyle = C[Math.max(1, Math.min(6, Math.round(heat - (q < 0.62 ? 0 : q < 0.82 ? 1 : 2))))]; ctx.fillRect(x + i, y + j, 1, 1);
  }
}
// the arrow he had on the string, its point at (x, y), as long as it was there
function stArrow(ctx, x, y, u) {
  const n = [-u[1], u[0]], at = (d, s, c) => { ctx.fillStyle = c; ctx.fillRect(Math.round(x - u[0] * d + n[0] * s), Math.round(y - u[1] * d + n[1] * s), 1, 1); };
  for (let d = 3; d <= 13; d += 0.5) for (const s of [-1, 1]) at(d, s, '#3a1c14');
  for (let d = 9; d <= 13; d += 0.5) for (const s of [-1, 1]) { at(d + 0.8, s * 1.9, d < 11 ? '#f2ece0' : '#c8302a'); at(d, s * 1.1, d < 11 ? '#c9beb0' : '#8a1622'); }
  for (let d = 2; d <= 13; d += 0.5) at(d, 0, d < 9 ? '#c88a50' : '#9a6038');
  for (const [d, s, c] of [[2.6, -1.2, '#7f93b4'], [2.6, 1.2, '#7f93b4'], [1.6, 0, '#c6d4ea'], [2.4, 0, '#a8b8d4'], [0.6, 0, '#ffffff'], [0, 0, '#ffffff']]) at(d, s, c);
}
// its streak: column by column along its longer way, white in the middle, blue at the edges, crumbling at its end
function stStreak(ctx, x, y, u, L, wide, C, ms, cool = 0, rough = 0.16) {
  const flat = Math.abs(u[0]) >= Math.abs(u[1]), big = Math.max(Math.abs(u[0]), Math.abs(u[1]));
  for (let m = 0; m <= L * big; m++) {
    const along = m / big, q = along / L, hw = wide / 2 * Math.min(1, Math.sqrt((along + 1) / 4)) * Math.pow(1 - q, 0.75) * (1 + rough * Math.sin(along * 0.55 - ms / 28)); if (hw < 0.3) continue;
    const cx = x - u[0] * along, cy = y - u[1] * along, mid = flat ? cy : cx, line = Math.round(flat ? cx : cy), n = Math.ceil(hw / big);
    let from = null, tone = -1; const c0 = Math.round(mid);
    for (let j = -n; j <= n + 1; j++) {
      const b = Math.abs(c0 + j - mid) * big / Math.max(0.7, hw), worn = q > 0.5 && hash01(Math.floor(along + ms / 14) * 7.7 + j * 3.1) < (q - 0.5) * 1.5;
      const t = b > 1.04 || j > n || worn ? -1 : Math.max(1, Math.min(6, Math.round(6 - cool - b * 2.1 - q * 2.8)));
      if (t === tone) continue;
      if (tone > 0) { ctx.fillStyle = C[tone]; if (flat) ctx.fillRect(line, from, 1, c0 + j - from); else ctx.fillRect(from, line, c0 + j - from, 1); }
      tone = t; from = c0 + j;
    }
  }
}
// rings that a shot went through: one hangs behind it each so many px, opens, and breaks up
function stRings(ctx, wide, each, C, x, y, u, n, d, ms, v) {
  for (let i = 0; i < 6; i++) {
    const at = d - ((d % each) + i * each); if (at < 6) break; const age = (ms - at / v) / 300; if (age < 0 || age >= 1) continue;
    const r = wide * (0.6 + 1.1 * (1 - (1 - age) ** 3)), rx = x - u[0] * (d - at), ry = y - u[1] * (d - at), k = 0.24 + 0.26 * u[1] * u[1], m = Math.ceil(r * 7), seen = new Set();
    for (let j = 0; j < m; j++) { const w = j / m * Math.PI * 2; if (age > 0.4 && Math.sin(w * 4 + i) < age * 3 - 1.9) continue; const p = [Math.round(rx + (n[0] * Math.cos(w) + u[0] * k * Math.sin(w)) * r), Math.round(ry + (n[1] * Math.cos(w) + u[1] * k * Math.sin(w)) * r)], key = p[0] * 4096 + p[1]; if (seen.has(key)) continue; seen.add(key); ctx.fillStyle = C[Math.max(1, Math.round(5.4 - age * 4))]; ctx.fillRect(p[0], p[1], 1, 1); }
  }
}
// one that flies: its point is at (x, y), d px from where it set off, ms ago; gone: how long ago it stopped (null: it still flies)
const stStays = S => S.hangs + 40;                   // what it left behind goes on that long after it has stopped
function starShot(ctx, name, deg, x, y, d, ms, v, gone = null, flash = 0) {
  const S = ST_SHOTS[name], C = stTones(S), much = stShine(S), a = deg * Math.PI / 180, u = [Math.cos(a), Math.sin(a)], n = [-u[1], u[0]], seed = Math.round(deg) + 720;
  const left = gone === null ? 1 : Math.max(0, 1 - gone / 110), L = Math.min(S.long, d) * left;
  // the stars along its way: each hangs where it was left, twinkles, and goes out
  let last = null;
  for (let i = Math.ceil((d - v * (ms + S.hangs)) / S.every), i0 = Math.max(1, i); i0 * S.every <= d - 6; i0++) {
    const at = i0 * S.every, age = (ms - at / v) / S.hangs; if (age < 0) break; if (age >= 1) { last = null; continue; }
    const s = (i0 % 2 ? 1 : -1) * S.wander * (0.45 + 0.55 * hash01(i0 * 3.3 + seed)), sx = x - u[0] * (d - at) + n[0] * s, sy = y - u[1] * (d - at) + n[1] * s, here = [Math.round(sx), Math.round(sy)];
    if (S.lines && last) { const m = Math.max(1, Math.abs(here[0] - last[0]), Math.abs(here[1] - last[1])); ctx.fillStyle = C[Math.max(1, Math.round(4 - age * 3.4))]; for (let k = 2; k < m - 1; k++) ctx.fillRect(Math.round(last[0] + (here[0] - last[0]) * k / m), Math.round(last[1] + (here[1] - last[1]) * k / m), 1, 1); }
    last = here;
  }
  for (let i0 = Math.max(1, Math.ceil((d - v * (ms + S.hangs)) / S.every)); i0 * S.every <= d - 6; i0++) {
    const at = i0 * S.every, age = (ms - at / v) / S.hangs; if (age < 0) break; if (age >= 1) continue;
    const s = (i0 % 2 ? 1 : -1) * S.wander * (0.45 + 0.55 * hash01(i0 * 3.3 + seed)), sx = x - u[0] * (d - at) + n[0] * s, sy = y - u[1] * (d - at) + n[1] * s + (S.venom ? 26 * age * age : 0);
    const l = (1.3 + S.star * 0.34 * (0.6 + 0.7 * hash01(i0 * 5.1 + seed))) * (age < 0.12 ? 1.5 : 1 - (age - 0.12) / 0.88) * (0.82 + 0.26 * Math.sin(ms / 46 + i0 * 2)); if (l < 0.6) continue;
    if (S.venom) { ctx.fillStyle = C[Math.round(5 - age * 3)]; ctx.fillRect(Math.round(sx), Math.round(sy), l > 2 ? 2 : 1, l > 1.6 ? 2 : 1); } else if (l < 1.5) { ctx.fillStyle = C[Math.max(2, Math.round(6 - age * 3))]; ctx.fillRect(Math.round(sx), Math.round(sy), 1, 1); } else stStar(ctx, sx, sy, l, C, 6 - age * 2.4);
    stGlow(ctx, sx, sy, 3 + l * 1.8, C[3], 0.24 * (1 - age) * much);
  }
  if (S.rings) stRings(ctx, S.wide, S.rings, C, x, y, u, n, d, ms, v);
  if (flash && ms < 90) { const k = 1 - ms / 90, fx = x - u[0] * d, fy = y - u[1] * d; stStar(ctx, fx, fy, flash * k, C); stGlow(ctx, fx, fy, 16, C[3], 0.6 * k * much); }          // (where he let it go)
  if (L > 2) {
    if (S.winds) for (const side of [0, Math.PI]) for (let i = 3; i < L * 0.86; i += 0.8) { const w = i * 0.17 - ms / 70 + side, far = S.winds * Math.min(1, i / 16) * (1 - i / L), z = Math.cos(w); ctx.fillStyle = C[z > 0 ? 4 : 2]; ctx.fillRect(Math.round(x - u[0] * i + n[0] * far * Math.sin(w)), Math.round(y - u[1] * i + n[1] * far * Math.sin(w)), 1, 1); }
    stStreak(ctx, x - (S.bare || S.star > 5 ? 0 : u[0] * 9), y - (S.bare || S.star > 5 ? 0 : u[1] * 9), u, S.bare || S.star > 5 ? L : Math.max(1, L - 9), S.wide, C, ms, gone === null ? 0 : 1.2);
    for (let i = S.wide; i < L * 0.7; i += 5 + S.wide) stGlow(ctx, x - u[0] * i, y - u[1] * i, 4 + S.wide * 1.7 * (1 - i / S.long), C[3], 0.3 * (1 - i / S.long) * much * left);
  }
  if (gone !== null) return;
  if (!S.bare && S.star < 12) stArrow(ctx, x, y, u);
  const beat = 0.86 + 0.2 * Math.sin(ms / 22); stStar(ctx, x, y, S.star * beat, C); stGlow(ctx, x, y, 6 + S.star * 1.7, C[3], 0.5 * much);
}

// ---- how he shoots: the arrow flies from where its point is now, and whoever stands nearer than that is met too
function cbLoose(o) {
  const [ux, uy] = uv(o.deg), b = o.back ?? 12, s = cbShot({ ...o, x: o.x - ux * b, y: o.y - uy * b, range: o.range + b }); s.late = b; cbShotStep(s, b / s.v); if (o.near && !s.done) cbBeside(s); return s;
}
// what it does to whoever it meets, drawn the way it flew
function cbStruck(name, x, y, deg, o = {}) { const v = VFX[name]; if (v) cbVfx(name, x, y + 14, { ...o, dir: v.dirs ? dir8(deg) : null }); else cbImpact(name, x, y); }

// ---- the Mark: a star over whoever a Starshot went through
const stHigh = e => (e.boss ? BOSSES[e.boss].ay - BOSSES[e.boss].top : e.shadow ? SHADOW_FIGHT[e.shadow].top + 6 : cbFoe() === 'orc' ? ORC.top[e.big ? 'big' : 'small'] + 7 : 46) + (e.lift ? cbLiftH(e) : 0);          // how high somebody stands
function stMarks(ctx, layer) {
  for (const e of alive()) if (e.marked) vfxFrame(ctx, 'sky-mark', layer, Math.floor(cb.g * VFX['sky-mark'].fps / 1000), null, Math.round(e.x), Math.round(Math.max(14, e.y - stHigh(e) - 9)));
}
// whoever is pinned: his arrow stands in their shadow
function stPins(e, ms) { e.pinnedUntil = e.stunUntil = cb.g + ms; e.kb = null; cbVfx('sky-nail', e.x, e.y, { until: cb.g + ms, while: () => !e.dead }); cb.shake = { from: cb.real, ms: 120, amp: 2 }; }
// Starburst: the Mark bursts, and three splinters of it fly to whoever is nearest
function stBursts(e) {
  const [bx, by] = body(e); cbVfx('sky-burst', bx, by + 14);
  const near = alive().filter(o => o !== e && dist(o, e) < T(5)).sort((p, q) => dist(p, e) - dist(q, e)).slice(0, 3);
  cbAt(cb.g + 90, () => near.forEach((o, i) => {
    if (o.dead) return; const [x, y] = body(o, e), deg = Math.atan2(y - by, x - bx) * 180 / Math.PI;
    cbShot({ name: 'star-shard', x: bx, y: by, deg, range: Math.max(8, Math.hypot(x - bx, y - by) - 4), ghost: true, onEnd: sh => { if (o.dead) return; cbStruck('sky-hit', sh.x, sh.y, deg); cbHit(o, { what: 'Star shard', dmg: 60, tier: 'light', el: 'star', src: [bx, by + 14], quiet: i > 0 }); } });
  }));
}

// ---- Venom Bloom: the nightshade that grows where his arrow went into the ground. It breathes every beat ms, and whoever stands on its field has it in them
class StBloom {
  constructor(x, y, rx, beat, lasts, breathes) { Object.assign(this, { x: Math.round(x), y: Math.round(y), rx, beat, breathes, g0: cb.g, next: cb.g + 300, wilts: cb.g + lasts, until: cb.g + lasts + 480, ground: true }); cb.objs.push(this); }
  get now() { const t = cb.g - this.g0, w = cb.g - this.wilts; return t < 300 ? ['venom-seed', t] : w < 0 ? ['venom-field', t - 300] : ['venom-wither', w]; }
  k([name, t]) { return Math.floor(t * VFX[name].fps / 1000); }
  update() {
    if (cb.g < this.next || cb.g >= this.wilts) return; this.next += this.beat; cbVfx('venom-breath', this.x, this.y);
    const rx = this.rx, ry = rx * 0.62; this.breathes(alive().filter(e => { const q = nearOn(e, this), r = e.boss ? 0 : e.r || 0; return ((q.x - this.x) / (rx + r)) ** 2 + ((q.y - this.y) / (ry + r)) ** 2 <= 1; }));
  }
  draw(ctx) { const n = this.now; vfxFrame(ctx, n[0], 'back', this.k(n), null, this.x, this.y); }
  stands(ctx) { const n = this.now; vfxFrame(ctx, n[0], 'front', this.k(n), null, this.x, this.y); }
  lights() { const n = this.now; return [[n[0], this.k(n), this.x, this.y]]; }
}
// its flower stands on the field, before or behind whoever is there
const stStands = list => { for (const o of cb.objs) if (o instanceof StBloom) list.push({ y: o.y, draw: c => o.stands(c) }); };
