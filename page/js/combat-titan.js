// Keeper of the Light preview page: the Forge Titan, the Artificer's Affinity Art: a stove on two legs that falls out of the sky over Lio, and that he drives for ten seconds: its hammer, its fist, both of them through the floor; its breath; and a hop on two jets.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

// Its drawings are on one sheet, each cut out (art/src/handdrawn/titan.py). ARTS.titan says of each where it is, what of it is behind Lio and what before him, which of his ten drawings at its levers
// goes with it (-1: he isn't in it), where he stands in it, and where its two chimneys are. The numbers of what it does are in its Art (art/src/effects/moves.py).
const TT_GO = 5.5;                                   // px that it goes in one drawing of its walk: so a foot stays where it stands
const TT_LIE = 0.68;                                 // what it strikes is that much shorter up and down the picture, as its fire is drawn
const TT_LEVERS = 7;                                 // where he stands at them on the crossbow's sheets (handdrawn/lio/sheets.py: drive)
const TT_LASTS = { lands: 415, punch: 444, left: 444, slam: 500, shuts: 167, hops: 460 }, TT_HOP = [40, 127, 213, 300, 390, 1e9], TT_AIR = [0, 9, 17, 9, 0, 0];
// By the way it faces (DIR8): where its hammer and its fist strike, and the middle of its grate, from its feet
const TT_FACE = { punch: [[62, -11], [38, 3], [-8, 8], [-49, -1], [-62, -17], [-38, -31], [28, -51], [49, -27]], left: [[60, -17], [48, -1], [8, 7], [-37, 2], [-60, -12], [-48, -27], [-28, -50], [37, -31]] };
const TT_GRATE = [[20, -21], [14, -16], [0, -14], [-14, -16], [-20, -21], [-14, -26], [0, -28], [14, -26]];
const TT_BREATH = { long: 104, wide: 0.4, deep: 0.8, lie: 0.56, high: 21, draws: 167, opens: 375 };          // how its breath lies on the ground (pixelfx: _titan.js), how long it draws it, and how long until all of it is out

const ttFps = name => ARTS.titan.actions[name].fps, ttAt = (name, i, view) => ARTS.titan.actions[name].at[DIR8[view]][i];
// one drawing of it, with him in it. view: which of the eight ways it faces
function ttPaints(ctx, name, i, view, x, y) {
  const q = ttAt(name, i, view), f = ARTS.titan.actions[name].drives[i], part = k => { if (q[k + 2]) blit(ctx, FX(ARTS.titan.sheet), q[k], q[k + 1], q[k + 2], q[k + 3], x + q[k + 4], y + q[k + 5]); };
  part(0);
  if (f >= 0) {
    const L = look(), at = [f * W, (TT_LEVERS * HERO_DIRS.length + HERO_DIRS.indexOf(DIR8[view])) * H, W, H, x + q[12] - AX, y + q[13] - AY];
    blit(ctx, `hero/crossbow/base/${L.face}-${L.rank}.png`, ...at); if (L.hair !== 'none') blit(ctx, heroHair('crossbow', L), ...at);
  }
  part(6);
}
// whoever stands in there has it, and whatever can be struck. inside(x, y, r): r is how big they are; from: where the blow comes from
function ttStrikes(hit, inside, from = cb.hero, things = true) {
  let n = 0; const { x, y } = from;
  for (const e of alive()) { const q = nearOn(e, from); if (inside(q.x, q.y, e.r || 0)) cbHit(e, { el: 'ember', src: [x, y], ...hit, gauge: !!hit.gauge && !n++ }); }
  if (things) for (const o of [...cb.objs]) if (o.struck) { const q = cbAtObj(o, x, y); if (inside(q.x, q.y, 0)) o.struck(); }
}
const ttRound = (x, y, r) => (px, py, big) => Math.hypot(px - x, (py - y) / TT_LIE) < r + big;
// all that is before its hammer: as far as the fire of the blow is drawn, and as broad
function ttLane(x, y, view) {
  const [c, s] = uv(view * 45), long = 104 * Math.hypot(c, s * 0.72);
  return (px, py, big) => { const dx = px - x, dy = py - y, d = dx * c + dy * s; return d > -8 - big && d < long + big && Math.abs(dy * c - dx * s) < 26 + 0.12 * Math.max(0, d) + big; };
}

class ForgeTitan {
  constructor(a, surged) {                           // it is on its way down: its shadow is over him
    const h = cb.hero, lands = cb.g + a.fall.ms;
    Object.assign(this, { a, surged, view: DIR8.indexOf(h.face), turned: cb.g, trod: 0, been: [h.x, h.y], until: lands + a.lasts_s * 1000, blow: null, next: 0, struck: -1e9, flame: null, flues: [], side: 0, smokes: cb.g + 1400 });
    this.starts('falls'); h.inv = Math.max(h.inv, lands + 500); h.busyUntil = h.rootUntil = lands + 330; cbAt(lands, () => this.lands());
  }
  starts(act) { this.act = act; this.since = cb.g; }
  get behind() { return this.view > 4; }             // it is seen from behind: what it breathes and strikes lies further back than it stands
  get pace() { return ['falls', 'lands', 'hops', 'spent', 'bursts'].includes(this.act) && cb.g < cb.hero.busyUntil ? 0 : ['breathes', 'shuts'].includes(this.act) ? 0.32 : cb.g < cb.hero.busyUntil ? 0.36 : 0.8; }
  get now() {                                        // which of its drawings is up: [action, drawing]
    const t = Math.max(0, cb.g - this.since), at = (name, first = 0, last = 1e9) => [name, Math.min(last, first + Math.floor(t * ttFps(name) / 1000))];
    switch (this.act) {
      case 'falls': return ['drop', Math.floor(t / 70) % 2];
      case 'lands': return at('drop', 2, 6);
      case 'punch': case 'left': case 'slam': return at(this.act, 0, 7);
      case 'breathes': { const [, k] = at('breath'); return ['breath', k < 2 ? k : 2 + (k - 2) % 4]; }
      case 'shuts': return at('breath', 6, 7);
      case 'hops': return ['hop', TT_HOP.findIndex(ms => t < ms)];
      case 'spent': case 'bursts': return at(this.act, 0, 1);
    }
    return cb.hero.moving ? ['walk', Math.floor(this.trod / TT_GO) % 8] : ['idle', Math.floor(t * ttFps('idle') / 1000) % 6];
  }
  shakes(ms, amp) { cb.shake = { from: cb.real, ms, amp }; }
  lands() {                                          // on one fist; then it gets up, its fire takes, and he comes out of its top
    if (cb.titan !== this) return; const h = cb.hero, F = this.a.fall; this.starts('lands'); h.seq = null;
    cbVfx('forge-fall', h.x, h.y); ttStrikes({ what: F.name, dmg: F.damage * 100, tier: F.tier, m: F, kb: 1 }, ttRound(h.x, h.y, T(F.area_tiles))); this.shakes(320, 6);
    cbAt(cb.g + 250, () => { if (cb.titan === this) this.flares(0, 1); });
  }
  // ---- what he makes it do: a tap, held down, and his Step
  tap() {
    const h = cb.hero, { blows: B, resets_ms } = this.a; if (this.act === 'breathes' || this.over) return;
    if (cb.g < h.busyUntil) { if (!cb.queued) { cb.queued = true; cbAt(h.busyUntil, () => { cb.queued = false; cbTap(); }); } return; }
    if (cb.g > this.struck + resets_ms) this.next = 0;
    const crit = cb.counter, k = crit ? 2 : this.next, m = B[k], blow = this.blow = {}; cb.counter = false; this.next = (k + 1) % 3; if (crit) cbLog(`COUNTER         ${m.name}`);
    cbAim(7); this.starts(m.action); this.struck = h.busyUntil = cb.g + m.busy_ms; cbAt(cb.g + m.acts_ms, () => { if (this.blow === blow && cb.titan === this) this.hits(m, crit); });
  }
  hits(m, crit) {
    const h = cb.hero, v = this.view = DIR8.indexOf(h.face), [c, s] = uv(v * 45), hit = { what: m.name, dmg: m.damage * 100, tier: m.tier, m, crit, basic: true, finisher: !!m.finisher, gauge: !!m.finisher, kb: m.area_tiles ? 1 : 0 };
    if (m.area_tiles) {                              // both, through the floor
      const x = h.x + c * 26, y = h.y + s * 21; cbVfx('forge-slam', x, y); ttStrikes(hit, ttRound(x, y, T(m.area_tiles)), { x, y }); this.shakes(280, 5); this.flares(0, 1); return;
    }
    const [x, y] = TT_FACE[m.action][v]; cbVfx('forge-fist', h.x + x, h.y + y, { dir: DIR8[v], foot: h.y + y + 15 }); ttStrikes(hit, ttLane(h.x, h.y, v)); this.shakes(130, 3); this.flares(m.action === 'punch' ? 0 : 1);
  }
  breathes() {                                       // as long as he holds it
    const h = cb.hero; if (this.over || this.act === 'breathes') return; this.blow = null; cbAim(8); this.starts('breathes'); h.busyUntil = Infinity;
  }
  burns(t) {                                         // t: how long it has drawn breath and breathed
    const h = cb.hero, B = this.a.breath, { x, y } = h, foot = this.behind ? y - 30 : y + 1, dir = DIR8[this.view], ms = t - TT_BREATH.draws; if (ms < 0) return;
    const F = this.flame ??= { parts: [cbVfx('forge-breath-open', x, y, { until: cb.g + TT_BREATH.opens }), cbVfx('forge-breath', x, y, { delay: TT_BREATH.opens, until: Infinity })], next: cb.g + 50, n: 0, lit: new Map() };
    for (const a of F.parts) Object.assign(a, { x, y, foot, dir });
    const far = Math.min(1, 0.25 + ms / 260), inside = (px, py, big) => this.inBreath(px, py, big, far);
    if (cb.g >= F.next) { F.next += B.tick_ms; ttStrikes({ what: B.name, dmg: B.damage * 100, tier: B.tier, m: B, quiet: F.n % 5 > 0 }, inside, h, F.n++ % 2 > 0); if (Math.floor(ms / 420) !== Math.floor((ms - B.tick_ms) / 420)) this.flares(this.side ^= 1); }
    if (ms > 300 && !(cb.g - (F.lit.get(dir) ?? -1e9) < B.leave_ms)) {          // the ground under it catches fire
      F.lit.set(dir, cb.g); const [c, s] = uv(this.view * 45), [gx, gy] = TT_GRATE[this.view], line = new Map();
      for (let d = 18, i = 0; d < 100; d += 23 * Math.abs(c) + 13 * Math.abs(s) * (1 - Math.abs(c)), i++) { const fx = x + gx + d * c + (i % 2 ? 4 : -4) * s * s, fy = y + gy + TT_BREATH.high + d * s * TT_BREATH.deep; if (blocked(fx, fy)) break; cb.objs.push(new FgFire(fx, fy, B.leave_ms, i * 40, line)); }
    }
    if (ms > 260 && !alive().some(e => { const q = nearOn(e, h); return inside(q.x, q.y, e.r || 0); })) cbAim(8);          // nobody is left in it: on to the next
  }
  inBreath(px, py, big, far) {                       // on the ground, just where it is drawn (pixelfx: _titan.js, breath)
    const { long, wide, deep, lie, high } = TT_BREATH, [c, s] = uv(this.view * 45), [gx, gy] = TT_GRATE[this.view], X = px - cb.hero.x - gx, Y = py - cb.hero.y - gy - high, det = c * c * lie + s * s * deep;
    const d = (X * c * lie + Y * s) / det, v = (Y * c - X * s * deep) / det; return d > -10 - big && d < long * far + big && Math.abs(v) < 12 + wide * Math.max(0, d) + big;
  }
  shuts() { this.quenches(); this.starts('shuts'); cb.hero.busyUntil = cb.g + 120; }
  quenches() {                                       // what is under way of its breath burns out where it is
    const F = this.flame, { x, y } = cb.hero; if (!F) return; this.flame = null; for (const a of F.parts) a.until = Math.min(a.until, cb.g);
    cbVfx('forge-breath-out', x, y, { dir: DIR8[this.view], foot: this.behind ? y - 30 : y + 1 });
  }
  hop() {
    const h = cb.hero, S = cbMoves().step, H = this.a.hop; if (this.act === 'falls') return; if (this.over) { this.leaves(); return; }
    if (cb.steps <= 0) { cbLog(`${H.name}: no charges`); return; }
    cb.steps--; cbAt(cb.g + S.recharge_ms, () => { cb.steps = Math.min(S.charges, cb.steps + 1); });
    const [mx, my] = cb.move, deg = Math.hypot(mx, my) > 0.2 ? Math.atan2(my, mx) * 180 / Math.PI : h.aim, [ux, uy] = uv(deg), blow = this.blow = {}, on = fn => () => { if (this.blow === blow && cb.titan === this) fn(); };
    this.quenches(); this.starts('hops'); h.slide = null; h.aim = deg; h.face = dirOf8(deg); cb.down = null; cb.queued = false; cb.lastStep = cb.g; cb.stepFrom = { x: h.x, y: h.y }; h.inv = Math.max(h.inv, cb.g + H.ms); h.busyUntil = cb.g + H.ms + 60; this.struck = h.busyUntil;
    cbAt(cb.g + TT_HOP[0], on(() => { cbVfx('forge-lift', h.x, h.y); cbVfx('forge-boots', h.x, h.y, { follow: true, dir: DIR8[this.view] }); cbSlide(h.x + ux * T(H.tiles), h.y + uy * T(H.tiles), H.ms - TT_HOP[0], { ease: false }); }));
    cbAt(cb.g + H.ms, on(() => { cbVfx('forge-stomp', h.x, h.y); ttStrikes({ what: H.name, dmg: H.damage * 100, tier: H.tier, m: H, kb: 1 }, ttRound(h.x, h.y, T(H.area_tiles))); this.shakes(180, 4); }));
  }
  // ---- its chimneys: one at a time, as an engine puffs
  get drawn() { return ttAt(...this.now, this.view); }
  chimney(k) { const q = this.drawn, { x, y } = cb.hero; return { x: x + q[14 + 2 * k], y: y + q[15 + 2 * k], foot: this.behind ? y + 1 : y - 20 }; }
  clear(k) { const q = this.drawn, off = j => Math.abs(q[14 + 2 * j] - q[12]), j = off(k) >= 11 || off(k) >= off(1 - k) ? k : 1 - k; return off(j) >= 7 ? j : null; }          // the one asked for, or the other if his head is in the way (his hair would be on fire), or none
  flares(...those) { for (const k of new Set(those.map(k => this.clear(k)))) if (k !== null) { const { x, y, foot } = this.chimney(k); this.flues.push([cbVfx('forge-flue', x, y, { foot }), k]); } }
  puffs(k) { const j = this.clear(k); if (j !== null) { const { x, y } = this.chimney(j); cbVfx('forge-puff', x, y, { foot: cb.hero.y - 20 }); } }          // (behind him from all sides: it never lies on his hair)
  treads(k) {                                        // a foot comes down: dust out from under it, and a puff
    const h = cb.hero, [c, s] = uv(this.view * 45); cbVfx('forge-tread', h.x + 11 * c - 8 * k * s, h.y + (11 * s + 8 * k * c) * 0.35 + 1, { under: true }); this.puffs(k > 0 ? 0 : 1);
  }
  // ---- all the while
  steps(step) {
    const h = cb.hero, t = cb.g - this.since; if (h.held) { this.ends(); return; }          // (something has taken hold of him: it stays where it is)
    const off = ((DIR8.indexOf(h.face) - this.view) % 8 + 12) % 8 - 4;                      // it turns by eighths, and faster into a blow
    if (off && cb.g - this.turned >= (['punch', 'left', 'slam'].includes(this.act) ? 34 : 50)) { this.view = (this.view + Math.sign(off) + 8) % 8; this.turned = cb.g; }
    const went = Math.hypot(h.x - this.been[0], h.y - this.been[1]), up = Math.min(0, h.y - this.been[1]); this.been = [h.x, h.y];
    if (up) for (const a of cb.anims) if (a.name === 'forge-puff') { a.y += up; a.foot += up; }          // (going up the picture it would never get away from its own smoke)
    if (this.act in TT_LASTS && (t >= TT_LASTS[this.act] || h.moving && cb.g >= h.busyUntil)) this.starts('stands');          // (whoever wants to go on needn't see a blow to its end)
    if (this.act === 'stands' && h.moving) {
      const was = Math.floor(this.trod / TT_GO); this.trod += Math.max(went, step * 0.012); const now = Math.floor(this.trod / TT_GO); if (now !== was && now % 4 === 0) this.treads(now % 8 ? -1 : 1);
    } else this.trod = 2 * TT_GO;                    // (it sets off with a foot in the air)
    const left = this.until - cb.g; if (cb.g >= this.smokes && !h.moving && !this.over && this.act !== 'breathes') { this.puffs(this.side ^= 1); this.smokes = cb.g + (left < 1600 ? 300 : 1200); }
    if (this.act === 'breathes') { this.burns(t); if (left <= 0 || !cb.down && t > TT_BREATH.draws + 330) this.shuts(); }
    else if (left <= 0 && !this.over && this.act !== 'falls' && (cb.g >= h.busyUntil || left < -700)) this.ends();
    this.flues = this.flues.filter(([a]) => cb.g < a.until); for (const [a, k] of this.flues) { const { x, y, foot } = this.chimney(k); Object.assign(a, { x, y, foot }); }
  }
  get over() { return this.act === 'spent' || this.act === 'bursts'; }
  // ---- its end: its fire goes out, or, Surged, there is too much of it. He is out of it before that
  ends() {
    const h = cb.hero; this.quenches(); this.blow = null; h.busyUntil = cb.g; cbLog(this.surged ? '  too much fire in it: out!' : '  its fire goes out'); if (h.held) { this.leaves(); return; }
    this.starts(this.surged ? 'bursts' : 'spent'); h.busyUntil = h.rootUntil = cb.g + 166; cbAt(cb.g + 166, () => this.leaves());
  }
  leaves() {
    if (cb.titan !== this) return; const h = cb.hero, { x, y } = h, [mx, my] = cb.move, goes = Math.hypot(mx, my) > 0.2; cb.titan = h.mode = null; ttHusk(x, y, this.view, this.surged && this.a.bursts); if (h.held) return;
    const far = this.surged ? 66 : 42, first = goes ? Math.atan2(my, mx) * 180 / Math.PI : this.view * 45 + 180, deg = [0, 45, -45, 90, -90, 135, -135, 180].map(o => first + o).find(d => { const [ux, uy] = uv(d); return !blocked(x + ux * far, y + uy * far, 4); }) ?? first, [ux, uy] = uv(deg);
    h.face = goes ? dirOf8(deg) : DIR8[this.view]; h.rootUntil = 0; h.busyUntil = cb.g; h.inv = Math.max(h.inv, cb.g + 480); h.seq = [['step', 1, 80], ['step', 2, 90], ['step', 3, 80], ['step', 4, 60]]; h.t0 = cb.g;
    h.toss = { g0: cb.g, ms: 270, hgt: 12, low: 30 }; cbSlide(x + ux * far, y + uy * far, 270, { ease: false });          // out of its top, and down
  }
  // ---- how it looks
  comes(ctx, x, y) {                                 // still up there: it falls into the picture
    const k = Math.min(1, (cb.g - this.since) / this.a.fall.ms), up = Math.round(300 * (1 - k)), C = fgTones();
    for (let i = 0; i < 9; i++) { const lx = x - 34 + Math.round(68 * hash01(i * 3.7 + 1)), long = Math.round(26 + 60 * hash01(i * 5.3 + 2)); ctx.fillStyle = C[i % 3 ? 5 : 4]; ctx.fillRect(lx, y - up - 58 - long - Math.round(22 * hash01(i * 7.1)), i % 4 ? 1 : 2, long); }
    ttPaints(ctx, ...this.now, this.view, x, y - up);
  }
  shade(ctx, x, y) {                                 // its shadow: it grows as it comes down, and is smaller while it is in the air
    const k = this.act === 'falls' ? Math.min(1, (cb.g - this.since) / this.a.fall.ms) : 1, up = this.act === 'hops' ? TT_AIR[this.now[1]] : 0; groundShadow(ctx, x, y + 2, Math.round((8 + 19 * k) - up / 3), Math.round((2 + 6 * k) - up / 6));
  }
  paints(ctx, x, y, turned) { ttPaints(ctx, ...this.now, turned ? (this.view + 4) % 8 : this.view, x, y); }          // (turned: as a mirror has it)
  draws(ctx, x, y, alpha = 1, tint = null) {
    const hurt = cb.g - cb.hero.hurtAt, C = fgTones(), [gx, gy] = TT_GRATE[this.view]; if (!sgDeep() && !bwDeep()) this.shade(ctx, x, y);
    if (hurt < 70) tint ??= ['#ffffff', 0.75]; if (hurt < 220) x += Math.floor(hurt / 40) % 2 ? 1 : -1;          // struck: iron rings
    if (!tint && alpha === 1) this.paints(ctx, x, y);
    else {
      const p = glPad('titan', 176, 128); this.paints(p, 88, 98);
      if (tint) { p.globalCompositeOperation = 'source-atop'; p.globalAlpha = tint[1]; p.fillStyle = tint[0]; p.fillRect(0, 0, 176, 128); p.globalCompositeOperation = 'source-over'; p.globalAlpha = 1; }
      ctx.globalAlpha = alpha; ctx.drawImage(p.canvas, x - 88, y - 98); ctx.globalAlpha = 1;
    }
    if (!this.behind) stGlow(ctx, x + gx, y + gy, this.flame ? 26 : 15, C[3], (this.flame ? 0.4 : 0.2 + 0.05 * Math.sin(cb.g / 130)) * fgShine());          // (fire behind its bars)
  }
}
// What is left of it, with nobody in it. It burns away from the top down; Surged (B: how hard) it goes up all at once
function ttHusk(x, y, view, B) {
  const g0 = cb.g, name = B ? 'bursts' : 'spent', goes = g0 + (B ? B.after_ms : 420), all = B ? 0 : 500;
  cb.objs.push({ until: goes + all, sortY: () => y - 0.5, draw(ctx) {
    const t = cb.g - g0, k = Math.floor((cb.g - goes) * ttFps('burns') / 1000); if (k < 4) groundShadow(ctx, x, y + 2, 27, 8);
    if (k < 0) ttPaints(ctx, name, t < 83 ? 2 : B && Math.floor(t / 50) % 2 ? 2 : 3, view, x, y); else ttPaints(ctx, 'burns', Math.min(5, k), view, x, y);
  } });
  if (!B) { cbVfx('forge-husk', x, y, { delay: goes - g0 }); return; }
  cbAt(goes, () => { cbVfx('forge-ruin', x, y); ttStrikes({ what: B.name, dmg: B.damage * 100, tier: B.tier, m: B, finisher: true, kb: 1.5 }, ttRound(x, y, T(B.area_tiles)), { x, y }); cb.shake = { from: cb.real, ms: 380, amp: 7 }; });
}
// It in the Characters tab, with him in it
const ttCard = () => ({
  key: 'summon-forge-titan', name: ARTS.titan.title, sub: 'The Artificer\'s Affinity Art', sheet: FX(ARTS.titan.sheet), fw: 176, fh: 128, ax: 88, ay: 98, top: 23, dirs: DIR8, front: 'down', feet: [[0, 2, 27, 8]],
  anims: Object.fromEntries(Object.entries(ARTS.titan.actions).map(([a, A]) => [a, [0, A.drives.length, Math.round(1000 / A.fps)]])),
  titles: { drop: 'Comes down', punch: 'Hammer', left: 'Fist', slam: 'Through the Floor', breath: 'Fire Breath', hop: 'Rocket Hop', spent: 'Its fire goes out', bursts: 'Too much fire in it', burns: 'Burns away' },
  paints: (ctx, anim, dir, i, x, y) => ttPaints(ctx, anim, i, DIR8.indexOf(dir), x, y), info: 'A stove on two legs. It falls out of the sky over Lio, and he drives it for ten seconds: a tap is its hammer, its fist, then both through the floor; held down, it breathes fire; Step is a hop on two jets.' });
// The Light Arts tab shows all that it can do by itself, and its end
function ttShows() {
  const on = (ms, fn) => cbAt(cb.g + ms, () => { if (cb.titan) fn(); });
  for (const ms of [1000, 1100, 1500, 3700, 3800, 4200]) on(ms, cbTap); on(2100, cbDown); on(3100, cbUp); on(3350, cbStep); on(4900, () => { cb.titan.until = cb.g; });
}
