// Keeper of the Light preview page: constants, sprite loading and the drawing helpers every tab uses.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

// Browsers may keep index.html for 10 minutes after a release, too. If it is older than these scripts, open it at an address that no
// cache has seen. Raise the number here and in <html data-page> when a release changes what the scripts find in index.html.
const PAGE = '50', FRESH = '?page=' + PAGE;
const STALE = document.documentElement.dataset.page !== PAGE && location.search !== FRESH;
if (STALE) location.replace(location.pathname + FRESH + location.hash);
else if (location.search === FRESH) history.replaceState(null, '', location.pathname + location.hash);

const A = 'art/sprites/';
const W = 64, H = 56, AX = 32, AY = 46;
const DIRS = ['down', 'left', 'right', 'up'];
// the hero's sheets have eight: the four, then the diagonals (rows in this order in every action's block)
const HERO_DIRS = ['down', 'left', 'right', 'up', 'down-left', 'down-right', 'up-left', 'up-right'];
const VEC = { down: [0, 1], left: [-1, 0], right: [1, 0], up: [0, -1] };
const R2 = Math.SQRT1_2;
Object.assign(VEC, { 'down-right': [R2, R2], 'down-left': [-R2, R2], 'up-right': [R2, -R2], 'up-left': [-R2, -R2] });
const DEG = { right: 0, down: 90, left: 180, up: 270 };
Object.assign(DEG, { 'down-right': 45, 'down-left': 135, 'up-left': 225, 'up-right': 315 });
// what he does: its drawings, ms to each, where it stands on his sheet [its block of eight rows, the first drawing in them], what a button says, and what
// a stance shows instead that isn't drawn anew yet (art/src/handdrawn/lio): the older sheets have only the first drawings of each block
const DRAWN = new Set(['knight', 'heavy', 'daggers']);
const ACTIONS = [['idle', 10, 140, [0, 0], 'Idle'], ['run', 8, 90, [1, 0], 'Run'], ['step', 5, 60, [0, 10], 'Step', 'run'],
  ['attack', 8, 80, [2, 0], 'Attack 1'], ['back', 8, 80, [1, 10], 'Attack 2', 'attack'], ['third', 8, 80, [2, 10], 'Attack 3', 'attack'],
  ['run_attack', 8, 80, [3, 0], 'Running attack 1'], ['run_back', 8, 80, [3, 10], 'Running attack 2', 'run_attack'], ['run_third', 8, 80, [4, 10], 'Running attack 3', 'run_attack'],
  ['cast', 8, 90, [6, 0], 'Charge'], ['hold', 8, 90, [5, 10], 'Charge, walking', 'cast'], ['run_cast', 8, 90, [6, 10], 'Charge, on the move', 'cast'],
  ['hurt', 5, 100, [4, 0], 'Hurt'], ['death', 7, 140, [5, 0], 'Fall']];
const ACT = Object.fromEntries(ACTIONS.map(([a, n, ms, at, title, like]) => [a, { n, ms, at, title, like }]));
const actOf = (st, action) => DRAWN.has(st) ? action : ACT[action].like || action;
const heroCell = (st, action, dir, f) => { const [block, first] = ACT[actOf(st, action)].at; return [(first + f) * W, (block * HERO_DIRS.length + Math.max(0, HERO_DIRS.indexOf(dir))) * H]; };
const heroHair = (st, L) => `hero/${st}/hair/${L.hair}${DRAWN.has(st) ? '' : '-' + L.rank}.png`;
const RANKS = ['Wick', 'Spark', 'Flame', 'Blaze', 'Torch', 'Flickering', 'Beacon', 'Keeper'];
const AURA = ['Blaze', 'Torch', 'Flickering', 'Beacon', 'Keeper'];
const HAIRS = ['short', 'long', 'bob', 'buzz', 'ponytail', 'spiky'];
const CLASSES = [
  ['No class', 'sword', ['plain-sword']],
  ['Knight', 'knight', ['arming-sword', 'broadsword', 'longsword']],
  ['Breaker', 'heavy', ['woodsmans-axe', 'bearded-axe', 'great-axe', 'mallet', 'warhammer', 'great-maul']],
  ['Assassin', 'daggers', ['twin-knives', 'fang-daggers', 'kris-pair']],
  ['Archer', 'bow', ['shortbow', 'recurve-bow', 'longbow']],
  ['Mage', 'staff', ['walking-staff', 'crook-staff', 'orb-staff']],
  ['Artificer', 'crossbow', ['hand-crossbow', 'windlass-crossbow', 'arbalest']],
];
const STANCE = {}; CLASSES.forEach(([, st, ws]) => ws.forEach(w => STANCE[w] = st));
const GAP = { melee: 30, far: 86 };            // how far the Hero tab's dummy stands

const $ = id => document.getElementById(id);
const imgs = {};
function img(path) {                                  // one that didn't arrive is asked for again, four times: given up at once, it was missing for the whole visit
  if (!imgs[path]) {
    const im = imgs[path] = new Image(); let again = 0;
    im.onload = () => { im.bad = false; };
    im.onerror = () => { im.bad = true; if (RELEASE && again < 4) setTimeout(() => { im.src = A + path + RELEASE + '&again=' + again; }, 500 << again++); };
    im.src = A + path + RELEASE;
  }
  return imgs[path];
}
const ready = im => im && im.complete && !im.bad && im.naturalWidth > 0;

let ARTS = null, PROJ = null, SPAWN = null, POINTS = null, VFX = {};      // (the catalogues: main.js)
const state = { tab: 'hero', action: 'attack', art: 'chain-of-dawn', t0: performance.now(), clock: 0, last: performance.now() };

// ---------------------------------------------------------------- drawing helpers
const FX = p => 'fx/' + p;             // the JSON files give sheet paths relative to sprites/fx/
function blit(ctx, path, sx, sy, sw, sh, dx, dy) {
  const im = img(path);
  if (!ready(im)) return;
  ctx.drawImage(im, sx, sy, sw, sh, Math.round(dx), Math.round(dy), sw, sh);
}
// The ground shadow under a character: no longer baked into the sheets, drawn here as a multiply by one shade
// (skill sprite-shadows), a pixel ellipse 19 x 5 on the feet like the one the sheets used to carry.
const SHADOW_SHADE = '#9088b0';
const shadowMasks = {};
function groundShadow(ctx, x, y, rx = 9.5, ry = 2.6, ox = 0, oy = 0) {
  const key = rx + ',' + ry;
  if (!shadowMasks[key]) {
    const w = Math.ceil(rx) * 2 + 1, h = Math.ceil(ry) * 2 + 1, c = document.createElement('canvas');
    c.width = w; c.height = h;
    const g = c.getContext('2d'); g.fillStyle = SHADOW_SHADE;
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
      const dx = i - (w - 1) / 2, dy = j - (h - 1) / 2;
      if ((dx / rx) ** 2 + (dy / ry) ** 2 <= 1) g.fillRect(i, j, 1, 1);
    }
    shadowMasks[key] = c;
  }
  const m = shadowMasks[key];
  ctx.save(); ctx.globalCompositeOperation = 'multiply';
  ctx.drawImage(m, Math.round(x) + ox - (m.width - 1) / 2, Math.round(y) + oy - (m.height - 1) / 2);
  ctx.restore();
}
// the half width and height of the shadow of a boss on four legs (bosses.json shadowL), and how far it is off its feet: it lies
// along the body, facing `deg`. In drawing `f` of an action in which it sits or lies it is shorter and broader (boss-data.js:
// low), and in its bite it goes ahead with the body (ahead)
const beastShadow = (B, deg, anim, f) => {
  const low = B.low && B.low[anim], down = low && f >= low[0] && f <= low[1], L = B.shadowL * (down ? 0.9 : 1), W = B.shadowW * (down ? 1.45 : 1);
  const c = Math.cos(deg * Math.PI / 180), s = Math.sin(deg * Math.PI / 180);
  const on = B.ahead && anim === 'attack' ? B.ahead[f] : 0;
  return [Math.round(Math.hypot(L * c, W * s)), Math.round(0.35 * Math.hypot(L * s, W * c)), Math.round(on * c), Math.round(on * 0.35 * s)];
};
// the floor that the Ground control picks, w x h pixels of it
function fillGround(ctx, w, h) {
  const g = $('ground').value, im = g.startsWith('temple') ? img(`arena/${g}.png`) : null;
  ctx.fillStyle = g === 'grass' ? '#627c54' : g === 'light' ? '#c8d0c4' : '#2c2436';
  ctx.fillRect(0, 0, w, h);
  for (let y = 0; y < h; y += 96) for (let x = 0; x < w; x += 96) {
    if (ready(im)) ctx.drawImage(im, 344, 160, 96, 96, x, y, 96, 96);      // a patch of the temple arena's paving, repeated
    if (g !== 'grass') continue;
    ctx.fillStyle = '#6e8a5e';
    for (let k = 0; k < 12; k++) { const tx = x + (k * 41) % 93, ty = y + (k * 67 + (k * k) % 37) % 94; ctx.fillRect(tx, ty, 1, 2); ctx.fillRect(tx + 2, ty + 1, 1, 1); }
  }
}
function look() {
  return { face: $('face').value, hair: $('hair').value, rank: $('rank').value.toLowerCase() };
}
// the hero: aura, weapon back, body, hair, weapon front, rank power
function heroSheets(weapon) {                          // what drawHero can't do without
  const L = look(), st = STANCE[weapon]; return [`hero/weapons/${weapon}-back.png`, `hero/${st}/base/${L.face}-${L.rank}.png`, ...(L.hair === 'none' ? [] : [heroHair(st, L)]), `hero/weapons/${weapon}-front.png`];
}
function drawHero(ctx, weapon, action, dir, f, x, y, opts, between) {
  const L = look(), st = STANCE[weapon], [sx, sy] = heroCell(st, action, dir, f), dx = x - AX, dy = y - AY;
  const rank = $('rank').value;
  if (!opts.noShadow) groundShadow(ctx, x, y);
  if (opts.aura && AURA.includes(rank)) blit(ctx, `hero/aura/${L.rank}.png`, (Math.floor(state.clock / 140) % 3) * W, 0, W, H, dx, dy);
  if (between) between('under');
  blit(ctx, `hero/weapons/${weapon}-back.png`, sx, sy, W, H, dx, dy);
  blit(ctx, `hero/${st}/base/${L.face}-${L.rank}.png`, sx, sy, W, H, dx, dy);
  if (L.hair !== 'none') blit(ctx, heroHair(st, L), sx, sy, W, H, dx, dy);
  blit(ctx, `hero/weapons/${weapon}-front.png`, sx, sy, W, H, dx, dy);
  if (opts.power && rank !== 'Wick' && !DRAWN.has(st)) blit(ctx, `hero/power/${weapon}/${L.rank}.png`, sx, sy, W, H, dx, dy);
}
function drawDummy(ctx, x, y, hitAt, t, dir) {
  // rows: idle 4, hit-right, hit-left, hit-up, hit-down (6 each)
  const rows = { right: 1, left: 2, up: 3, down: 4 };
  let row = 0, f = Math.floor(t / 160) % 4;
  for (const h of hitAt) if (t >= h && t - h < 480) { row = rows[dir]; f = Math.min(5, Math.floor((t - h) / 80)); }
  blit(ctx, 'props/training-dummy.png', f * W, row * H, W, H, x - AX, y - AY);
}
function projFrame(ctx, name, deg, k, cx, cy) {
  const p = PROJ.projectiles[name];
  const [s] = p.frame;
  const r = p.rows === 1 ? 0 : Math.round(((deg % 360) + 360) % 360 / 22.5) % 16;
  blit(ctx, FX(p.sheet), (k % p.frames) * s, r * s, s, s, cx - s / 2, cy - s / 2);
}
// Special shots fly as a small head with a code-drawn tail instead of their long sprites: the tail grows out of the hand
// instead of a long sprite sliding through Lio, it tapers and fades, and the shots shed sparks, embers, drips or speed
// lines that stay where they were dropped, so the flight has life without the shape going stiff. The head is the plain
// arrow or bolt (they read well at this size), the arcane orb, or a shard drawn pixel by pixel at the exact angle.
const LANCE_SHARD = { len: 12, w: 2.4, mid: 0.3, out: '#2b1252', hi: '#ffffff', mid2: '#ecc8ff', lo: '#9a48ec' };
const SHOT_FX = {
  'starshot':      { len: 24, w: 2, core: [255, 255, 255], glow: [150, 205, 255], spark: [225, 245, 255], flare: 3, sparks: true },
  'piercing-shot': { len: 30, w: 1, core: [255, 250, 230], glow: [230, 200, 120], spark: [255, 240, 190], flare: 2, lines: true },
  'comet-draw':    { len: 60, w: 4, core: [255, 255, 255], glow: [100, 170, 255], spark: [215, 238, 255], flare: 5, sparks: true },
  'venom-arrow':   { len: 12, w: 1, core: [215, 255, 150], glow: [110, 190, 60], spark: [150, 225, 90], flare: 1, drips: true },
  'volley-arrow':  { len: 10, w: 1, core: [255, 255, 255], glow: [200, 215, 230] },
  // the other weapons' shots, Arts and charges
  'arcane-bolt':    { head: 'arcane-bolt', back: 5, len: 14, w: 1, core: [250, 235, 255], glow: [154, 72, 236], spark: [214, 164, 255], sparks: true },
  'arcane-spark':   { head: 'arcane-spark', back: 4, len: 10, w: 1, zig: 1.5, core: [255, 240, 255], glow: [154, 72, 236], spark: [214, 164, 255], sparks: true },
  'lightning-lance': { head: LANCE_SHARD, len: 56, w: 2, zig: 3.5, core: [255, 255, 255], glow: [154, 72, 236], spark: [236, 200, 255], flare: 3, sparks: true, flicker: true },
  'flare-arrow':    { head: 'flare-arrow', len: 30, w: 2, core: [255, 252, 225], glow: [255, 190, 70], spark: [255, 232, 150], flare: 2, sparks: true },
  'flare-bolt':     { head: 'flare-bolt', back: 6, len: 24, w: 2, glowA: 1.4, core: [255, 244, 200], glow: [250, 140, 40], spark: [255, 200, 90], embers: true },
  'ballista-bolt':  { head: 'ballista-bolt', back: 10, len: 40, w: 2, glowA: 1.3, core: [255, 236, 200], glow: [235, 120, 40], spark: [255, 180, 80], embers: true, lines: true },
  'spirit-fox':     { head: 'spirit-fox', side: true, ghosts: 3, back: 10, len: 26, w: 2, core: [255, 245, 225], glow: [255, 170, 90], spark: [255, 225, 170], sparks: true },
  'firebrand-bolt': { head: 'bolt', blaze: 3.6, glowA: 1.9, len: 38, w: 4, core: [255, 244, 190], glow: [250, 110, 30], spark: [255, 190, 70], flare: 2, embers: true, flicker: true },
  'charged-bolt':   { head: 'arcane-bolt', back: 4, len: 22, w: 2, zig: 1.2, core: [255, 240, 255], glow: [154, 72, 236], spark: [236, 200, 255], sparks: true, flicker: true },
  'cranked-bolt':   { head: 'bolt', len: 20, w: 1, core: [255, 250, 230], glow: [210, 190, 150], spark: [255, 235, 190], flare: 1, lines: true },
};
// the charged shots that share a projectile with the combo fly with their own look
const SHOT_LOOK = { 'Charged bolt': 'charged-bolt', 'Cranked bolt': 'cranked-bolt' };
const hash01 = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
// a kite-shaped shard with its tip at (x, y) pointing along u: outlined, lit from above, a bright ridge down its middle
function shardHead(ctx, x, y, u, s) {
  const n = [-u[1], u[0]], R = Math.ceil(s.len + s.w + 2);
  for (let py = Math.floor(y - R); py <= y + R; py++) for (let px = Math.floor(x - R); px <= x + R; px++) {
    const dx = px + 0.5 - x, dy = py + 0.5 - y, a = -(dx * u[0] + dy * u[1]), b = dx * n[0] + dy * n[1];
    const t = a / s.len;
    if (t < -0.02 || t > 1.02) continue;
    const hw = t < s.mid ? s.w * Math.max(0, t) / s.mid + 0.5 : s.w * (1 - t) / (1 - s.mid) + 0.5;
    if (Math.abs(b) > hw) continue;
    const up = b * n[1] < 0 || (Math.abs(n[1]) < 0.2 && b * n[0] > 0);   // the side facing up the screen catches the light
    ctx.fillStyle = hw - Math.abs(b) < 1 || t > 0.96 ? s.out : Math.abs(b) < 0.6 ? s.hi : up ? s.mid2 : s.lo;
    ctx.fillRect(px, py, 1, 1);
  }
}
// a flickering ball of fire around (x, y), drawn out behind along -u: dark rim, orange, yellow, a white heart
function blazeHead(ctx, x, y, u, r, ms) {
  const n = [-u[1], u[0]], R = Math.ceil(r * 2.2) + 1;
  for (let py = Math.floor(y - R); py <= y + R; py++) for (let px = Math.floor(x - R); px <= x + R; px++) {
    const dx = px + 0.5 - x, dy = py + 0.5 - y, a = -(dx * u[0] + dy * u[1]), b = dx * n[0] + dy * n[1];
    const ang = Math.atan2(b, a), rr = r * (1 + 0.18 * Math.sin(ang * 3 + ms / 35) + 0.1 * Math.sin(ang * 5 - ms / 23));
    const q = Math.hypot(a / (a > 0 ? rr * 2.6 : rr), b / (rr * (a > 0 ? 1 : 0.85)));
    if (q > 1) continue;
    ctx.fillStyle = q > 0.82 ? '#8a2c12' : q > 0.6 ? '#ef7424' : q > 0.32 ? '#ffc846' : '#fff6d8';
    ctx.fillRect(px, py, 1, 1);
  }
}
// a shot by its tip (x, y): `d` is how far it has flown, `ms` how long; `fade` (1 to 0) once it has stopped
// a shot that runs along the ground, as wide as it is drawn: the far half of it under who stands there, the near one over him
function waveFrame(ctx, p, layers, deg, x, y, ms, fade = 1) {
  const v = VFX[p.vfx], dir = dir8(deg), k = Math.max(0, Math.floor(ms * v.fps / 1000));
  for (const l of layers) vfxFrame(ctx, p.vfx, l, k, dir, x, y + 14, { his: true, fade });
}
function shotFrame(ctx, name, deg, k, x, y, d, ms, look, fade = 1) {
  const p = PROJ.projectiles[name], fx = SHOT_FX[look || name];
  if (p.vfx) { waveFrame(ctx, p, ['front', 'light'], deg, x, y, ms, fade); return; }
  const u = [Math.cos(deg * Math.PI / 180), Math.sin(deg * Math.PI / 180)];
  if (!fx) { projFrame(ctx, name, deg, k, x - u[0] * p.lead, y - u[1] * p.lead); return; }
  const n = [-u[1], u[0]], L = Math.min(fx.len, d) * fade, v = p.speed * 16 / 1000;
  const dot = (px, py, c, a, sz = 1) => { ctx.fillStyle = `rgba(${c[0]},${c[1]},${c[2]},${a})`; ctx.fillRect(Math.round(px), Math.round(py), sz, sz); };
  ctx.save();
  for (let i = 2 + (fx.back || 0); i < L; i++) {    // the tail: glow, then the core, both tapering and fading
    let wv = fx.wave ? Math.sin(i * 0.35 - ms / 35) * fx.wave * Math.min(1, i / 12) : 0;   // a tail that ripples
    if (fx.zig) {                                   // lightning: a zigzag re-struck every 50 ms, pinned at the head
      const q = i / 5, a0 = Math.floor(q), z = n0 => (hash01(n0 * 7.31 + Math.floor(ms / 50) * 13.7 + deg) - 0.5) * 2;
      wv += (z(a0) + (z(a0 + 1) - z(a0)) * (q - a0)) * fx.zig * Math.min(1, i / 6);
    }
    const f = (1 - i / fx.len) * fade, bx = x - u[0] * i + n[0] * wv, by = y - u[1] * i + n[1] * wv;
    const w = Math.max(0, fx.w * (1 - i / fx.len) * (fx.flicker ? 0.75 + 0.4 * Math.sin(ms / 45 + i * 0.6) : 1));
    for (let j = -Math.ceil(w) - 1; j <= Math.ceil(w) + 1; j++) {
      const a = Math.abs(j) <= w * 0.5 ? 0.9 * f : Math.abs(j) <= w + 1 ? 0.45 * f : 0;
      if (a <= 0.04) continue;
      const core = Math.abs(j) <= w * 0.5;          // the glow keeps its colour on pale ground; only the core adds light
      ctx.globalCompositeOperation = core ? 'lighter' : 'source-over';
      dot(bx + n[0] * j, by + n[1] * j, core ? fx.core : fx.glow, core ? a : Math.min(1, a * 0.8 * (fx.glowA || 1)));
    }
  }
  ctx.globalCompositeOperation = 'lighter';
  if (fx.sparks || fx.drips || fx.embers) {         // dropped every 5 px of flight; each lives 300 ms where it fell
    for (let a = Math.floor(d / 5) * 5; a > 0; a -= 5) {
      const age = ms - a / v, life = 1 - age / 300, h = hash01(a + deg);
      if (life <= 0) break;
      if (age < 0) continue;
      const side = (h - 0.5) * 2 * (fx.w + 2), bx = x - u[0] * (d - a) + n[0] * side, by = y - u[1] * (d - a) + n[1] * side;
      if (fx.drips) dot(bx, by + age * age * 0.00007, fx.spark, 0.9 * life, h > 0.6 ? 2 : 1);
      else if (fx.embers) dot(bx + Math.sin(age / 40 + h * 6) * 1.2, by - age * 0.03, h > 0.6 ? fx.core : fx.spark, life, h > 0.8 ? 2 : 1);
      else dot(bx + n[0] * side * age / 300, by + n[1] * side * age / 300, h > 0.7 ? fx.core : fx.spark, life, h > 0.85 ? 2 : 1);
    }
  }
  if (fx.lines && d > 12 && fade === 1) for (const j of [-3, 3]) {  // two speed lines beside the shaft
    const off = (Math.floor(ms / 40) + (j > 0 ? 2 : 0)) % 4;
    for (let i = 8 + off; i < Math.min(L, 22 + off); i++) dot(x - u[0] * i + n[0] * j, y - u[1] * i + n[1] * j, fx.glow, 0.5 * (1 - i / 24));
  }
  ctx.restore();
  if (fade < 1) return;                             // stopped: only the tail is left, drawing in to the tip
  const head = fx.head || 'arrow';
  if (fx.blaze) blazeHead(ctx, x - u[0] * 9, y - u[1] * 9, u, fx.blaze, ms);
  if (typeof head === 'object') shardHead(ctx, x, y, u, head);
  else {
    const hp = PROJ.projectiles[head];
    // a running animal keeps to its sideways rows (tilted at most a step) instead of turning on its nose
    const hd = fx.side ? (u[0] >= 0 ? Math.max(-22.5, Math.min(22.5, deg)) : 180 + Math.max(-22.5, Math.min(22.5, angDiff(deg, 180)))) : deg;
    for (let gi = fx.ghosts || 0; gi > 0; gi--) {   // its after-images, fading behind it
      ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = 0.32 / gi;   // spirit light, not a smear
      projFrame(ctx, head, hd, k + gi, x - u[0] * (hp.lead + gi * 9), y - u[1] * (hp.lead + gi * 9));
      ctx.restore();
    }
    projFrame(ctx, head, hd, k, x - u[0] * hp.lead, y - u[1] * hp.lead);
  }
  if (fx.flare) {                                   // a twinkle on the head
    const r = fx.flare + (Math.floor(ms / 60) % 2), hx = x - u[0], hy = y - u[1];
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    for (let i = -r; i <= r; i++) { const a = 1 - Math.abs(i) / (r + 1); dot(hx + i, hy, fx.core, a); if (i) dot(hx, hy + i, fx.core, a); }
    dot(hx - 1, hy - 1, fx.glow, 0.6, 3);
    ctx.restore();
  }
}
function impactFrame(ctx, name, k, x, y) {
  const im = PROJ.impacts[name];
  if (!im || k < 0 || k >= im.frames) return;
  const [s] = im.frame;
  blit(ctx, FX(im.sheet), k * s, 0, s, s, x - s / 2, y - s / 2);
}
function effectFrame(ctx, name, layer, i, row, x, y) {
  const e = ARTS.effects[name];
  const [w, h] = e.frame, [ax, ay] = e.anchor;
  const sheet = e.sheets.length === 2 ? e.sheets[layer === 'back' ? 0 : 1] : (layer === 'front' ? e.sheets[0] : null);
  if (!sheet) return;
  blit(ctx, FX(sheet), i * w, row * h, w, h, x - ax, y - ay);
}
// an effect drawn with pixelfx (sprites/fx/vfx.json): layer back (behind characters), front (over them) or light
// (added on top of the finished scene). k = frame; dir = one of its eight directions when it has them.
const DIR8 = ['right', 'down-right', 'down', 'down-left', 'left', 'up-left', 'up', 'up-right'];
// how strong the pixelfx effects read: their added light, the field dimming under Arts, the hit flashes
const VFX_TONE = { light: 0.55, dim: 0.7, flash: 0.3, shake: 0.5, shakeMax: 2, hitFlash: 1 };
const dir8 = deg => DIR8[Math.round((((deg % 360) + 360) % 360) / 45) % 8];
// His blows carry the light of his rank (docs/systems/combat.md): how much of it, and which tone has the place of the gold. A Wick's have none yet.
const RANK_LIGHT = { Wick: [0, '#c6d2e6'], Spark: [0.3], Flame: [0.5], Blaze: [0.75], Torch: [1], Flickering: [1, '#a060ff'], Beacon: [1.3], Keeper: [1.5, '#fff6e4'] };
const ICE_TONE = { Wick: '#86c2ee', Keeper: '#dcf3ff' };       // the Breaker strikes ice out of the ground, and ice is blue before he has any light: only its shine comes with his rank
const FIRE_TONE = { Flickering: '#a060ff', Keeper: '#ffd488' }, FIRE_LIFT = { Keeper: '#c07818' };    // the Assassin's fire is red before he has any light, too; a Keeper's is gold down to its darkest (dark gold is mud)
function rankLight(name = '') {
  const rank = $('power').checked ? $('rank').value : 'Wick', [much, own] = RANK_LIGHT[rank], tone = name.startsWith('frost') ? ICE_TONE[rank] ?? own : /^(fang|fox)-/.test(name) ? FIRE_TONE[rank] : name.startsWith('shade') ? (rank === 'Flickering' ? own : null) : own;      // (what he leaves behind is a shadow, a Keeper's too)
  return [rank === 'Flickering' && hash01(Math.floor(state.clock / 70)) < 0.3 ? 0.15 : much, tone, tone && tone === FIRE_TONE[rank] ? FIRE_LIFT[rank] : null];      // (it keeps failing)
}
// a drawing in another tone, as light and as dark as it was
function inTone(im, sx, sy, w, h, tone, lift) {
  const p = glPad('tone', 256, 256);
  p.drawImage(im, sx, sy, w, h, 0, 0, w, h); p.globalCompositeOperation = 'color'; p.fillStyle = tone; p.fillRect(0, 0, w, h);
  if (lift) { p.globalCompositeOperation = 'screen'; p.fillStyle = lift; p.fillRect(0, 0, w, h); }
  p.globalCompositeOperation = 'destination-in'; p.drawImage(im, sx, sy, w, h, 0, 0, w, h);
  return p.canvas;
}
// opts.his: one of his own blows, in the light of his rank; opts.fade: how much is left of it
function vfxFrame(ctx, name, layer, k, dir, x, y, opts) {
  const v = VFX[name];
  if (!v || k < 0) return;
  if (v.loop) k %= v.frames; else if (k >= v.frames) return;
  const sheet = v.sheets[layer];
  if (!sheet) return;
  const im = img(FX(sheet));
  if (!ready(im)) return;
  const d = v.dirs ? Math.max(0, v.dirs.indexOf(dir)) : 0, s = layer === 'light' ? v.light_scale : 1;
  const w = Math.ceil(v.frame[0] / s), h = Math.ceil(v.frame[1] / s);
  let sx = (k % v.cols) * w, sy = (d * v.rows_per_dir + Math.floor(k / v.cols)) * h, from = im;
  const dx = Math.round(x - v.anchor[0]), dy = Math.round(y - v.anchor[1]), [much, tone, lift] = opts?.his ? rankLight(name) : [1];
  const fade = (opts?.fade ?? 1) * (v.loop || v.soft_end === false ? 1 : Math.min(1, (v.frames - k) / 4));     // cut one-shots end softly (not those a loop takes over from)
  if (layer === 'light' && !much) return;
  if (tone) { from = inTone(im, sx, sy, w, h, tone, layer === 'light' ? null : lift); sx = sy = 0; }
  if (layer !== 'light') { ctx.globalAlpha = fade; ctx.drawImage(from, sx, sy, w, h, dx, dy, w, h); ctx.globalAlpha = 1; return; }
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.imageSmoothingEnabled = true; ctx.globalAlpha = Math.min(1, fade * VFX_TONE.light * much);
  ctx.drawImage(from, sx, sy, w, h, dx, dy, w * s, h * s);
  ctx.restore();
}
function summonFrame(ctx, name, action, i, dir, x, y) {
  const s = ARTS.summons[name];
  const a = s.actions.find(q => q.action === action);
  const [w, h] = s.frame, [ax, ay] = s.anchor;
  const row = a.first_row + (s.directions.length > 1 ? s.directions.indexOf(dir) : 0);
  blit(ctx, FX(s.sheet), (i % a.frames) * w, row * h, w, h, x - ax, y - ay);
}

// a projectile flying from (x, y) along deg at its speed; returns where it is at time dt, or null
function flight(name, x, y, deg, dt, maxDist, lobTo) {
  const p = PROJ.projectiles[name];
  const v = p.speed * 16 / 1000, d = v * dt;
  if (dt < 0) return null;
  const u = [Math.cos(deg * Math.PI / 180), Math.sin(deg * Math.PI / 180)];
  if (d > maxDist) return null;
  let hx = x + u[0] * d, hy = y + u[1] * d;
  if (p.lob_height_tiles) { const f = d / maxDist; hy -= 4 * p.lob_height_tiles * 16 * f * (1 - f); }
  const fd = p.rows === 1 ? (p.fixed_dir ?? 0) : deg;
  const fu = [Math.cos(fd * Math.PI / 180), Math.sin(fd * Math.PI / 180)];
  return { cx: hx - fu[0] * p.lead, cy: hy - fu[1] * p.lead, deg: fd, k: Math.floor(dt / (1000 / p.fps)), x: hx, y: hy, d, ms: dt };
}
