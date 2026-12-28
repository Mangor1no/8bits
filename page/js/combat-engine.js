// Keeper of the Light preview page: the combat engine: the arena, moves, hits, Step, Arts casting.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

// ---------------------------------------------------------------- Combat tab: an arena for every class's basics and Arts
// Driven by ARTS.flow and ARTS.moves (art/src/effects/moves.py; combo-brainstorm.md §0). Lio moves freely (WASD or
// arrows, or hold the mouse on the field), foes (orcs or dummies, the Foes picker) close in and swing (the red
// ring), the pillars (broken columns on temple ground) and the arena edge are walls. Attack J/Space (hold to charge), Step K/Shift, Arts 1-4. The demo plays a bot.
//
// The arena lies on its side, as the game's screen does, and its ground is all that the stage shows: from x = -150 to 390, with its middle at
// x = 120, and from y = 0 to 304. Lio can walk to both edges, and nothing stands there.
const STAGE = { X: -150, W: 540, H: 304 };          // 16:9, and always shown whole (ui.js: fitStage)
const CB = { H: STAGE.H, TOP: 22, MID: 120, L: STAGE.X, R: STAGE.X + STAGE.W, W: STAGE.W };
const cbWide = x => 120 + (x - 120) * STAGE.W / 400;          // places that were laid out for a ground of 400 px, spread over this one (stage.gd: wide)
const cbFill = ctx => ctx.fillRect(STAGE.X - 8, -8, STAGE.W + 16, STAGE.H + 16);          // all that is seen, a shake of it included
const cbPic = (ctx, path, i = 0, j = 0) => blit(ctx, path, i * 800, j * 400, 800, 400, -280, -48);          // an arena's picture, or one of several on a sheet (art/src/lib/wide.py)
const cbSheetOf = () => Object.assign(document.createElement('canvas'), { width: STAGE.W, height: STAGE.H }).getContext('2d');
const PILLARS = [];                                      // x, y (the foot), w, h
const cbPillars = () => { PILLARS.length = 0; PILLARS.push([-5, 108, 24, 14], [221, 196, 24, 14]); };          // (a boss may have others: the Drake's rubble, the Echo's hall; or none: the Vanguard's street, the square of the Shadows of Despair, the Thornwall's road, the library, and the field before the Hollow Gate)
const DIGITS = { 0: ['111', '101', '101', '101', '111'], 1: ['010', '110', '010', '010', '111'], 2: ['111', '001', '111', '100', '111'],
  3: ['111', '001', '111', '001', '111'], 4: ['101', '101', '111', '001', '001'], 5: ['111', '100', '111', '001', '111'],
  6: ['111', '100', '111', '101', '111'], 7: ['111', '001', '010', '010', '010'], 8: ['111', '101', '111', '101', '111'],
  9: ['111', '101', '111', '001', '111'] };
const OLD_TIERS = {                                 // v0.1: one small flash, a nudge, 40 ms stop on heavy hits only
  light: { flash_frames: 1, knockback_px: 2, hitstop_ms: 0, shake_px: 0, shake_ms: 0, screen_tint: null, number_scale: 1 },
  heavy: { flash_frames: 1, knockback_px: 3, hitstop_ms: 40, shake_px: 0, shake_ms: 0, screen_tint: null, number_scale: 1 },
  crushing: { flash_frames: 1, knockback_px: 4, hitstop_ms: 40, shake_px: 0, shake_ms: 0, screen_tint: null, number_scale: 1 } };
const ELEMENT = { light: '#fff6d8', arcane: '#c684ff', tide: '#5fd0c0', frost: '#a8ecff', gold: '#ffd45a', hearth: '#ff9a3a', star: '#c8e0ff',
  ember: '#ff9a2a', venom: '#b4d857', blood: '#ff5a5a' };
const CB_EL = { staff: 'arcane', knight: 'gold', heavy: 'frost', daggers: 'hearth', bow: 'star', crossbow: 'ember' };
const T = n => n * 16;
const uv = deg => [Math.cos(deg * Math.PI / 180), Math.sin(deg * Math.PI / 180)];
const apart = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
// a long beast is met anywhere along its body, not only at its middle: the point of it nearest to p (boss.gd: nearest)
function nearOn(e, p) {
  const B = e.boss && BOSSES[e.boss]; if (B?.mire) return bwOn(e, p.x, p.y); if (B?.winter) return avOn(e, p.x, p.y); if (B?.watch) return iwOn(e, p.x, p.y); if (B?.desert) return ssOn(e, p.x, p.y); if (B?.forge) return cgOn(e, p.x, p.y); if (B?.lava) return mdOn(e, p.x, p.y); if (B?.council) return lnOn(e, p.x, p.y); if (B?.crowd) return vgOn(e, p.x, p.y); if (B?.square) return dsOn(e, p.x, p.y); if (B?.wattle) return twOn(e, p.x, p.y); if (B?.library) return cdOn(e, p.x, p.y); if (B?.burden) return kgOn(e, p.x, p.y); if (B?.party) return ldOn(e, p.x, p.y); if (B?.thousand) return gcOn(e, p.x, p.y); if (!B || !B.shadowL) return e;
  const [ux, uy] = uv(DIR_DEG[B.dirs[e.view ?? 2]]), x = ux * B.shadowL, y = uy * B.shadowL * 0.35;
  const t = 2 * segDist(p, { x: e.x - x, y: e.y - y }, { x: e.x + x, y: e.y + y })[1] - 1;
  return { x: e.x + x * t, y: e.y + y * t };
}
const dist = (a, b) => apart(nearOn(a, b), nearOn(b, a));
const angTo = (a, b) => Math.atan2(b.y - a.y, b.x - a.x) * 180 / Math.PI;
const angDiff = (a, b) => ((a - b) % 360 + 540) % 360 - 180;
const dirOf8 = deg => ['right', 'down-right', 'down', 'down-left', 'left', 'up-left', 'up', 'up-right'][Math.round((((deg % 360) + 360) % 360) / 45) % 8];
const dirOf = deg => { const a = ((deg % 360) + 360) % 360; return a >= 315 || a < 45 ? 'right' : a < 135 ? 'down' : a < 225 ? 'left' : 'up'; };
const segDist = (p, a, b) => {                       // distance from p to the segment a-b, and how far along it is
  const dx = b.x - a.x, dy = b.y - a.y, L = dx * dx + dy * dy || 1;
  const t = Math.max(0, Math.min(1, ((p.x - a.x) * dx + (p.y - a.y) * dy) / L));
  return [Math.hypot(p.x - a.x - t * dx, p.y - a.y - t * dy), t];
};
let cb = null, cbCtx = null, cbOff = null, cbDemo = true;
const cbKeys = new Set();
let cbPointer = null;

// the engine runs the Combat tab, and the Light Arts tab's showcase (cbEnv set): what each one plays with
let cbEnv = null;
const cbStance = () => cbEnv ? cbEnv.stance : $('cbClass').value;
const cbMoves = () => ARTS.moves[cbStance()];
const cbWeapon = () => cbEnv ? cbEnv.weapon : $('cbWeapon').value;
const cbFoe = () => cbEnv ? cbEnv.foe : $('cbFoe').value;
const cbMelee = () => ['knight', 'heavy', 'daggers'].includes(cbStance());
const cbFlow = () => ARTS.flow;
const cbTiers = () => $('cbFeel').value === 'old' ? OLD_TIERS : ARTS.hit_tiers;
const cbCd = () => cbEnv || $('cbFast').checked ? 0.35 : 1;
const cbAt = (g, fn) => cb.events.push({ g, fn });
function cbLog(s) { cb.log.unshift(s); cb.log.length = Math.min(cb.log.length, 16); $(cbEnv ? cbEnv.log : 'cbLog').textContent = cb.log.join('\n'); }

// ---- the field
const pillarBox = p => p.lava || p.hall ? p : $('ground').value.startsWith('temple') ? [p[0] + p[2] / 2 - 6, p[1], 12, 6] : p;   // a column's foot, or the block
const inPillar = (x, y, pad = 0) => PILLARS.map(pillarBox).some(([px, py, pw, ph]) => x > px - pad && x < px + pw + pad && y > py - ph - pad && y < py + pad);
const inArena = (x, y, pad = 0) => x >= CB.L + 10 + pad && x <= CB.R - 10 - pad && y >= CB.TOP + 14 + pad && y <= CB.H - 6 - pad && (!cb?.lava?.on || mdRock(x, y, pad)) && (!cb?.council?.on || lnHall(x, y, pad)) && (!cb?.wattle?.on || twRoom(x, y, pad)) && (!cb?.library?.on || cdRoom(x, y, pad)) && (!cb?.burden?.on || kgRoom(x, y, pad));
const blocked = (x, y, pad = 0) => !inArena(x, y, pad) || inPillar(x, y, pad);
const noRoom = (e, x, y) => e.boss ? gbShut(e, x, y) : blocked(x, y, 2);     // where it can't be pushed: a boss needs room for its feet, or it can't walk away from there
const cbRooted = e => BOSSES[e.boss]?.move === 'rooted';                     // nothing pushes it: it has roots, or sits on a rock
const blockedFor = (e, x, y) => noRoom(e, x, y) || cb.objs.some(o => o.blocks && o.blocks(x, y, e));
function cbClampMove(o, nx, ny, test) {             // move with sliding along walls
  if (!test(nx, ny)) { o.x = nx; o.y = ny; return true; }
  if (!test(nx, o.y)) { o.x = nx; return false; }
  if (!test(o.x, ny)) { o.y = ny; return false; }
  return false;
}

// ---- reset
const SPOTS = [[120, 70], [20, 150], [236, 132], [70, 212], [186, 92]];
function cbEnemy(i) {
  const [x, y] = SPOTS[i % SPOTS.length];
  const big = i === 0;
  return { id: i, x, y, hp: big ? 2400 : 1100, max: big ? 2400 : 1100, big, face: [0, 1], kb: null, hits: [], hitDir: 'right',
    flashUntil: 0, static: 0, staticUntil: 0, chill: 0, frozenUntil: 0, freezeAt: 0, dazzleUntil: 0, rend: 0, marked: false, burn: 0, venom: 0,
    stunUntil: 0, pinnedUntil: 0, tauntTo: null, tauntUntil: 0, statueUntil: 0, dead: false, diedAt: 0, swing: null,
    nextSwing: 1800 + i * 700, slowUntil: 0, lift: null, yank: null, carried: null, lastVenomTick: 0 };
}
function cbReset() {
  const M = cbMoves(); cbPillars(); cbFetches(cbStance());
  cb = { g: 0, real: 0, stopUntil: 0, slowUntil: 0, shake: null, tint: null, flash: null, moment: null, timestopUntil: 0,
    dark: null, move: [0, 0],
    hero: { x: 120, y: 262, aim: -90, face: 'up', seq: null, t0: 0, busyUntil: 0, rootUntil: 0, slide: null, hidden: null,
      hurtAt: -1e9, inv: 0, mode: null, modeUntil: 0, ride: null, moving: false, spinDir: 0 },
    enemies: BOSSES[cbFoe()] ? [cbBoss(cbFoe())] : cbShadowGroup() ? cbShadowGroup().map(([k, el], i) => cbShadow(k, i, el)) : [0, 1, 2, 3, 4].map(cbEnemy),
    combo: 0, comboUntil: -1, gauge: 0, steps: M.step.charges, counter: false, down: null, charging: null, fullShown: false,
    queued: false, cds: {}, recast: {}, events: [], anims: [], shots: [], nums: [], objs: [], bolts: [], ghosts: [], spirits: [],
    redFox: null, foxFreeUntil: 0, lastStep: -1e9, lastMine: null, mines: [], turrets: [], botNext: 0, botArt: 0, botArtAt: 1500,
    botCharge: 0, log: cb ? cb.log : [] };
}

// What a class makes light with is fetched as soon as it is picked, six pictures at a time: a first blow whose picture is still on its way is a blow without its light
const CB_OWN = { knight: /^(dawn|light)/, heavy: /^(frost|ice|blizzard)/, daggers: /^(shade|fang|fox)/, bow: /^sky/, staff: /^volt/, crossbow: /^forge/ }, cbFetched = new Set();
function cbFetches(st) {
  if (cbFetched.has(st) || !CB_OWN[st]) return; cbFetched.add(st);
  const all = Object.entries(VFX).filter(([n]) => CB_OWN[st].test(n)).flatMap(([, v]) => Object.values(v.sheets)).filter(Boolean); if (st === 'crossbow') all.unshift(ARTS.titan.sheet);
  const next = () => { while (all.length) { const im = img(FX(all.shift())); if (!im.complete) { im.addEventListener('load', next, { once: true }); im.addEventListener('error', next, { once: true }); return; } } };
  for (let i = 0; i < 6; i++) next();
}

// ---- small helpers
const alive = () => cb.enemies.filter(e => !e.dead && !e.away && !e.outside);      // (away: under the floor, or in his mirrors; outside: still seen, but out in the fog)
const cbAtObj = (o, x, y) => o.near ? o.near(x, y) : o;               // where a thing is met: one as long as an arm, at its nearest
const body = (e, from = cb.hero) => { const q = nearOn(e, from); return [q.x, q.y - (e.boss ? 24 : 14) - (e.lift ? cbLiftH(e) : 0)]; };
function cbLiftH(e) { const k = (cb.g - e.lift.g0) / e.lift.ms; return k >= 1 ? 0 : Math.round(e.lift.h * 4 * k * (1 - k)); }
function cbNearest(from, range, not) {
  let best = null, bd = 1e9;
  for (const e of alive()) { const d = dist(from, e); if (d <= range && d < bd && !(not && not.has(e))) { bd = d; best = e; } }
  return best;
}
function cbMark(tiles, e) {                          // a thing that wants to be struck (aims: the Siren's notes, boats, her flag), if one is nearer than that enemy (first: even if it isn't, like what hangs over the Listening Stone)
  const h = cb.hero; let best = null, bd = Math.min(T(tiles), e ? dist(h, e) : 1e9);
  for (const o of cb.objs) if (o.aims && cb.g < o.until && o.aims()) { const d = apart(cbAtObj(o, h.x, h.y), h); if (d < (o.first ? T(tiles) : bd)) { bd = o.first ? -1 : d; best = o; } }
  return best;
}
function cbAim(tiles) {                              // auto-aim: the nearest enemy in range, or thing to strike, else his facing
  const h = cb.hero, e = cbNearest(h, T(tiles)), to = cbMark(tiles, e) ?? e, q = to && (to.x === undefined ? cbAtObj(to, h.x, h.y) : to);          // (the Wyrm's whole length and the Codex's page have no place of their own: there he aims at where he meets them)
  if (q && (q.x !== h.x || q.y !== h.y)) { h.aim = angTo(h, q); h.face = dirOf8(h.aim); }
  return e;
}
// the angle from the weapon (hx, hy) to the nearest enemy's body in range, else his aim: shots leave the hand, not his feet
function cbShotDeg(hx, hy, tiles) {
  const e = cbNearest(cb.hero, T(tiles)), o = cbMark(tiles, e);
  if (o) return Math.atan2(o.y - 14 - hy, o.x - hx) * 180 / Math.PI;
  if (!e) return cb.hero.aim;
  const [bx, by] = body(e), deg = Math.atan2(by - hy, bx - hx) * 180 / Math.PI; return Math.abs(angDiff(deg, cb.hero.aim)) > 40 ? cb.hero.aim : deg;          // (whoever stands closer than his weapon's point isn't behind him)
}
function cbHand() {                               // shots leave from just in front of him, at the middle of his body
  const h = cb.hero, [ux, uy] = uv(h.aim);
  if (['bow', 'staff', 'crossbow'].includes(cbStance())) {      // an arrow from where its point is on the string, a bolt from the head of his staff or off his crossbow; head over heels, from just before the middle of him
    const [act, , dir] = cbHeroPose(), all = SPAWN.weapons[cbWeapon()], p = act !== 'step' && (all[act] ?? all.attack)[dir];
    return p ? [h.x + p.x - AX, h.y + p.y - AY] : [h.x + ux * 21, h.y - 20 + uy * 15];
  }
  return [h.x + ux * 10, h.y - 14 + uy * 7];
}
// older impact names that a pixelfx effect now plays
const VFX_ALIAS = { 'shield-bash': 'dawn-hit', 'icebreak': 'ice-burst',
  'arcane-hit': 'volt-hit', 'flare-hit': 'dawn-hit' };
function cbImpact(name, x, y, delay = 0) {        // a pixelfx effect when one has the name (placed on the ground below the hit)
  const v = VFX[name] ? name : VFX[VFX_ALIAS[name]] ? VFX_ALIAS[name] : null;
  if (v) { cbVfx(v, x, y + 14, { delay, dir: VFX[v].dirs ? dir8(Math.atan2(y - (cb.hero.y - 14), x - cb.hero.x) * 180 / Math.PI) : null }); return; }
  if (PROJ.impacts[name]) cb.anims.push({ imp: true, name, x, y, g0: cb.g + delay }); }
function cbVfx(name, x, y, o = {}) {           // a pixelfx effect at (x, y) on the ground; returns its anim
  const v = VFX[name]; if (!v) return null;
  const a = { vfx: true, name, x, y, foot: o.foot ?? y, g0: cb.g + (o.delay || 0), dir: o.dir || null, follow: !!o.follow, hold: !!o.hold, under: !!o.under, his: !!o.his || /^(sky|volt|forge)-/.test(name), while: o.while,
    until: o.until ?? cb.g + (o.delay || 0) + (v.loop ? 1e9 : v.frames * 1000 / v.fps) };
  cb.anims.push(a); return a;
}
const cbTrail = (name, len) => { const n = name + (len < 30 ? '-near' : len > 44 ? '-far' : ''); return VFX[n] ? n : name; };          // the one that is as long as the way he goes
const cbVfxK = a => { const v = VFX[a.name], k = Math.floor((cb.g - a.g0) * v.fps / 1000); return a.hold && !v.loop ? Math.min(k, v.frames - 1) : k; };
function cbDim(ms, amt = 0.5) {                      // one that takes over from another goes on from where that one is, or the field would light up between the two
  const d = cb.dim, now = d && cb.g < d.until ? d.amt * Math.max(0, Math.min(1, (cb.g - d.from) / 200, (d.until - cb.g) / 300)) : 0;
  cb.dim = { from: cb.g - 200 * Math.min(1, now / amt), until: cb.g + ms, amt };
}
function cbEffect(name, x, y, o = {}) {
  const e = ARTS.effects[name]; if (!e) return null;
  const a = { name, x, y, g0: cb.g + (o.delay || 0), fps: o.fps || e.fps, from: o.from || 0, to: o.to ?? e.frames - 1,
    loop: !!o.loop, until: o.until, row: o.row || 0, ground: !!o.ground, follow: !!o.follow, hold: !!o.hold, layer: o.layer || 'both' };
  cb.anims.push(a); return a;
}
function cbPlay(action, from, to, ms) {
  const seq = [];                                    // ms: how long each stands, or a list of it
  for (let i = from; i <= to; i++) seq.push([action, i, ms[i - from] ?? ms]);
  cb.hero.seq = seq; cb.hero.t0 = cb.g; cb.charging = null;
}
// the light a blow draws in the air: it begins with the drawing in which the blade comes down, and goes where he goes. from, ms: which drawing he begins with, and how long each stands
function cbSwing(m, from, ms) {
  if (!m.swing) return; const h = cb.hero, [name, at] = m.swing;
  const a = cbVfx(name, h.x, h.y, { his: true, follow: true, delay: m.swing_ms ?? Math.max(0, at - from) * ms, dir: dir8(h.aim) }), lets = VFX[name]?.cues?.loose;
  if (a && lets != null) cbAt(a.g0 + lets * 1000, () => Object.assign(a, { follow: false, x: h.x, y: h.y, foot: h.y }));          // (what he has let go stays where it was)
}
// Dawn Wheel: he draws back, goes round once with the blade at full stretch (from his right, over his left, and on: as its light does), and stands where he faced. [action, drawing, ms, eighths he is turned by]
function cbWheel(ms) {
  cb.hero.seq = [['back', 6, ms, 0], ['attack', 2, ms, 1], ...[2, 1, 0, -1, -2, -3, -4, -5, -6, -7].map(k => ['attack', 3, 28, k]), ['attack', 5, 60, 0], ['attack', 6, 60, 0], ['attack', 7, 60, 0]];
  cb.hero.t0 = cb.g; cb.charging = null;
}
function cbSlide(tx, ty, ms, o = {}) {
  const h = cb.hero; cbSettle();
  h.slide = { g0: cb.g, fx: h.x, fy: h.y, tx, ty, ms, ...o };
}
function cbSettle() {
  const h = cb.hero; if (!h.slide) return;
  const s = h.slide, k = Math.min(1, (cb.g - s.g0) / s.ms), e = s.ease === false ? k : 1 - (1 - k) ** 2;
  const nx = s.fx + (s.tx - s.fx) * e, ny = s.fy + (s.ty - s.fy) * e;
  if (blocked(nx, ny, 4)) { h.slide = null; if (s.onEnd) s.onEnd(); return; }
  h.x = nx; h.y = ny;
  if (k >= 1) { h.slide = null; if (s.onEnd) s.onEnd(); }
}

// ---- hits, statuses and the class reactions
const has = (m, s) => (m && m.applies || '').includes(s);
function cbFreeze(e, ms) { e.frozenUntil = cb.g + ms; e.freezeAt = cb.g; e.chill = 0; }
const REACT = {
  staff(h, e, n) {                                   // Static builds to 5 (Charged); the next Static hit Overloads
    const add = has(h.m, '3 Static') ? 3 : has(h.m, '2 Static') ? 2 : has(h.m, '1 Static') ? 1 : 0;
    if (!add) return;
    if (cb.g > e.staticUntil) e.static = 0;
    if (e.static >= 5) {
      const R = cbMoves().reaction;
      h.tier = 'crushing'; h.dmg = Math.round(h.dmg * (1 + R.damage_bonus)); e.static = 0; e.stunUntil = Math.max(e.stunUntil, cb.g + R.stun_ms);
      cbVfx(R.impact, e.x, e.y); cb.shake = { from: cb.real, ms: 180, amp: 4 }; n.push(`OVERLOAD +${Math.round(R.damage_bonus * 100)}% · stun 0.5 s`);
      const dmg = h.dmg * R.arc_damage;
      cbAt(cb.g + 60, () => { for (const o of alive()) if (o !== e && dist(o, e) < T(R.arc_tiles)) {
        const [x, y] = body(o, e); cbBolt(e.x, e.y - 16, x, y, 420, { w: 4.6 }); cbVfx('volt-hit', x, y + 14); cbHit(o, { what: 'Overload arc', dmg, tier: 'heavy', src: [e.x, e.y], quiet: true }); } });
      return;
    }
    e.static = Math.min(5, e.static + add); e.staticUntil = cb.g + 5000;
    n.push(e.static >= 5 ? 'Static 5: CHARGED' : `Static ${e.static}`);
  },
  knight(h, e, n) {
    const dazzled = cb.g < e.dazzleUntil;
    if (dazzled && !h.crit && !h.echo) { h.dmg *= 2; n.push('CRIT (Dazzled)'); }
    if ((h.finisher || h.full) && dazzled) {
      h.tier = 'crushing'; h.dmg = Math.round(h.dmg * 1.8); e.dazzleUntil = 0; e.stunUntil = cb.g + 1000;
      cbImpact('judgement', e.x, e.y + 2); n.push('JUDGEMENT +80% · stun 1 s');
    } else if (has(h.m, 'Dazzle')) { e.dazzleUntil = cb.g + 3000; n.push('Dazzled'); }
    if (has(h.m, 'taunt')) { e.tauntTo = cb.hero; e.tauntUntil = cb.g + 3000; }
  },
  heavy(h, e, n) {
    const c = has(h.m, '3 Chill') ? 3 : has(h.m, '2 Chill') ? 2 : has(h.m, '1 Chill') ? 1 : 0;
    if (c) {
      const freeze = e.chill > 0 && has(h.m, 'Chilled: Freeze') || e.chill + c >= 5;
      if (freeze) { cbFreeze(e, 1500); h.tier = 'crushing'; n.push('FROZEN'); }
      else { e.chill += c; n.push(`Chill ${e.chill}`); }
    }
  },
  daggers(h, e, n) {
    const behind = h.src && (e.face[0] * (h.src[0] - e.x) + e.face[1] * (h.src[1] - e.y)) < -0.3 * Math.hypot(h.src[0] - e.x, h.src[1] - e.y);
    if ((h.finisher || h.full) && e.rend >= 5) {
      h.tier = 'crushing'; h.dmg = Math.round(h.dmg + e.rend * 30 * 1.5); e.rend = 0;
      const q = nearOn(e, cb.hero); cbImpact('fang-rend', q.x, q.y - 14); n.push('BLOODLET: every Rend at once +50%');
    }
    const r = has(h.m, '2 Rend') ? 2 : has(h.m, '1 Rend') ? 1 : 0;
    if (r) { e.rend = Math.min(9, e.rend + r); n.push(`Rend ${e.rend}`); }
    if (behind && !h.crit) { h.dmg *= 2; n.push('CRIT (behind)'); }
  },
  bow(h, e, n) {
    if ((h.what === 'Starshot' || h.what === 'Comet Draw') && e.marked) {
      h.tier = 'crushing'; h.dmg = Math.round(h.dmg * 1.6); e.marked = false;
      stBursts(e); n.push('STARBURST +60% · 3 shards');
    } else if (has(h.m, 'Mark')) { e.marked = true; n.push('Marked'); }
    if (!h.crit && (h.pierceIdx > 0 || (e.marked && h.what !== 'Starshot'))) { h.dmg *= 2; n.push(h.pierceIdx > 0 ? 'CRIT (through the line)' : 'CRIT (Marked)'); }
  },
  crossbow(h, e, n) {
    if ((h.finisher || h.full) && e.burn >= 8) {     // all of it comes out of them at once, and half of it leaps to whoever is near
      const R = cbMoves().reaction, half = Math.ceil(e.burn / 2); h.tier = 'crushing'; h.dmg += R.damage * 100; e.burn = 0;
      cbVfx(R.impact, e.x, e.y); cb.shake = { from: cb.real, ms: 200, amp: 4 }; n.push(`OVERHEAT ${R.damage * 100}% · ${half} Burn leaps over`);
      for (const o of alive()) if (o !== e && dist(o, e) < T(R.area_tiles)) fgLeaps(e, o, () => { if (o.dead) return; fgBurns(o, half); cbHit(o, { what: 'Overheat', dmg: R.damage * 100, tier: 'heavy', src: [e.x, e.y], quiet: true }); });
      return;
    }
    const add = has(h.m, '3 Burn') ? 3 : has(h.m, '2 Burn') ? 2 : has(h.m, '1 Burn') ? 1 : 0; if (add) { fgBurns(e, add); n.push(`Burn ${e.burn}`); }
  },
};
// one hit on one enemy. h: { what, dmg (in % of a weapon hit), tier, el, m (for `applies`), src [x, y], kb (tiles),
// crash (a knockback that can Crash), finisher, full, crit, gauge, pierceIdx, quiet (no log), echo }
function cbHit(e, h) {
  if (!e || e.dead || e.scripted || e.away || e.outside) return;     // a scripted end: he cannot be touched now
  const T0 = cbTiers(), M = cbMoves(), notes = [];
  h = { ...h };
  h.el = h.el || CB_EL[cbStance()];
  if (cb.g < (cb.beaconUntil || 0)) h.dmg *= 1.1;     // Beacon
  h.dmg = Math.round(h.dmg);
  if (e.guardUntil > cb.g) {                         // a boss's Guard: from the front only a tenth gets through
    const src = h.src ? { x: h.src[0], y: h.src[1] } : cb.hero;
    const front = Math.abs(angDiff(angTo(e, src), e.aim)) < 75;
    if (front !== !!e.guardBack) { h.dmg = Math.round(h.dmg * 0.1); notes.push(e.guardBack ? 'NOTHING: face it' : 'BLOCKED: get behind it'); if (e.act?.st === 'guard') glThrowBack(e); }
  }
  bdHurt(e, h, notes); lcHurt(e, h); bwHurt(e, h, notes); avHurt(e); iwHurt(e); bkHurt(e, h, notes); ssHurt(e, h, notes); cgHurt(e, h, notes); mdHurt(e, h, notes); lnHurt(e, h, notes); vgHurt(e, h, notes); dsHurt(e, h, notes); twHurt(e, h, notes); cdHurt(e, h, notes); kgHurt(e, h, notes); ldHurt(e, h, notes); gcHurt(e, h, notes); nhHurt(e, h, notes); hvHurt(e, h, notes); slHurt(e, h, notes);
  if (h.note) notes.push(h.note);
  if (h.crit) { h.dmg *= 2; notes.push('CRIT (counter)'); }
  if (cb.g < e.statueUntil) {                        // Avalanche statues shatter, and break their neighbours
    e.statueUntil = 0; e.frozenUntil = 0; h.tier = 'crushing'; h.dmg += 150;
    cbImpact('icebreak', e.x, e.y - 14); notes.push('SHATTER');
    cbAt(cb.g + 90, () => { for (const o of alive()) if (o !== e && dist(o, e) < 34) cbHit(o, { what: 'Shatter', dmg: 150, tier: 'heavy', el: 'frost', src: [e.x, e.y] }); });
  }
  if (h.basic && (h.finisher || h.full)) for (const o of cb.objs) if (o.rune && !o.done && o.inside(e)) o.fire('set off by ' + h.what);
  if (cb.g < e.pinnedUntil && !h.crit) { h.dmg *= 2; notes.push('CRIT (pinned: Crash)'); }
  REACT[cbStance()](h, e, notes);
  if (h.gauge && cb.gauge < 3) { cb.gauge++; notes.push(`${M.gauge.name} ${cb.gauge}/3${cb.gauge === 3 ? ': next Art Surges' : ''}`); }
  const t = T0[h.tier] || T0.light;
  e.flashUntil = cb.g + t.flash_frames * 50;
  const src = h.src || [cb.hero.x, cb.hero.y];
  const ang = Math.atan2(e.y - src[1], e.x - src[0]) * 180 / Math.PI;
  e.hitDir = dirOf(ang); e.hits.push(cb.g);
  const px = (h.kb ? T(h.kb) : 0) + t.knockback_px;
  const frozen = cb.g < e.frozenUntil || cb.g < e.pinnedUntil;
  if (px > 1 && !e.big && !frozen && !e.carried) { const [ux, uy] = uv(ang); e.kb = { vx: ux * px * 6, vy: uy * px * 6, until: cb.g + 170 + (t.hitstop_ms || 0), crash: h.crash || (cbStance() === 'heavy' && px >= 16), from: h }; }
  if (h.stun) e.stunUntil = Math.max(e.stunUntil, cb.g + h.stun);
  if (t.hitstop_ms) {                                // hit stop freezes only the two fighters; effects run on (combat-hit-feel)
    e.stopUntil = Math.max(e.stopUntil || 0, cb.real + t.hitstop_ms);
    cb.hero.stopUntil = Math.max(cb.hero.stopUntil || 0, cb.real + t.hitstop_ms);
  }
  if (t.shake_px) cb.shake = { from: cb.real, ms: t.shake_ms, amp: t.shake_px };
  if (t.screen_tint && cb.real > (cb.tint?.until ?? -1e9) + 650) cb.tint = { until: cb.real + 50, colour: ELEMENT[h.el] || '#ffffff' };          // (a storm of heavy blows must not make the whole field flicker)
  e.hp -= h.dmg;
  const [bx, by] = body(e);
  cb.nums.push({ v: h.dmg, x: bx + (Math.random() * 8 - 4), y: by - 20, g0: cb.g, el: h.el, big: t.number_scale > 1.1 });
  if (!h.quiet) cbLog(`${h.what.padEnd(15)} ${h.tier.padEnd(8)} ${String(h.dmg).padStart(4)}${notes.length ? '  · ' + notes.join(' · ') : ''}`);
  if (cb.redFox && cb.g < cb.redFox.until && h.basic && !h.echo) {      // the shadow fox repeats it
    foxEchoes(e, h);
  }
  if (e.boss && BOSSES[e.boss].burden) { kgHad(e, h); return; }                        // (he has two ends, and what Lio carries goes home)
  if (e.boss && BOSSES[e.boss].party) { ldHad(e, h); return; }                         // (nobody strikes him down)
  if (e.boss && BOSSES[e.boss].thousand) { gcHad(e, h); return; }                      // (nor all of them)
  if (e.boss && BOSSES[e.boss].rampart) { nhHad(e, h); return; }                       // (nor him: he says it once more)
  if (e.boss && BOSSES[e.boss].veto) { hvHad(e); return; }                             // (nor them: they are answered)
  if (e.boss && BOSSES[e.boss].bargain) { slHad(e, h); return; }                       // (nor him: slEndsSo)
  if (e.boss && BOSSES[e.boss].throne) { htHad(e, h); return; }                        // (each third of his strength ends in a scene of its own: htTurns)
  if (e.boss && BOSSES[e.boss].script && !e.scripted && e.hp <= e.max * BOSSES[e.boss].script.at) gbScripted(e);
  if (e.hp <= 0) cbKill(e, h);
}
function gbScripted(e) {                             // the fight the story says he can't win: he stops, speaks, and goes
  if (BOSSES[e.boss].duel) { bkEnds(e); return; } if (BOSSES[e.boss].square) { dsEnds(e); return; }
  const S = BOSSES[e.boss].script; e.scripted = true; e.hp = Math.max(1, Math.round(e.max * S.at)); e.act = null;
  cbDim(1600, 0.45); cb.slowUntil = cb.real + 900;
  S.lines.forEach((l, i) => cbAt(cb.g + i * 900, () => cbLog(`  ${l}`)));
  if (S.kind === 'loss') cbAt(cb.g + 500, () => { cbImpact('smash-hit', cb.hero.x, cb.hero.y - 10); cb.hero.hurtAt = cb.g; cb.shake = { from: cb.real, ms: 400, amp: 5 }; cbLog('  Lio is thrown down. He does not get up in time.'); });
  cbAt(cb.g + S.lines.length * 900 + 400, () => { if (!e.dead) cbKill(e, {}); });
}
function cbKill(e, h) {
  if (e.boss && BOSSES[e.boss].wattle && !e.scripted) { twEnds(e); return; }          // it goes home first, and falls there
  if (e.boss && BOSSES[e.boss].library && !e.scripted) { cdEnds(e); return; }         // and so does this one
  if (e.boss && BOSSES[e.boss].burden && !e.scripted) { kgHad(e, null); return; }
  if (e.boss && BOSSES[e.boss].party && !e.scripted) { ldHad(e, null); return; }
  if (e.boss && BOSSES[e.boss].thousand && !e.scripted) { gcHad(e, null); return; }
  if (e.boss && BOSSES[e.boss].rampart && !e.scripted) { nhHad(e, null); return; }
  if (e.boss && BOSSES[e.boss].veto && !e.scripted) { hvHad(e); return; }
  if (e.boss && BOSSES[e.boss].bargain && !e.scripted) { slHad(e, null); return; }
  if (e.boss && BOSSES[e.boss].throne && !e.scripted) { htHad(e, null); return; }
  e.dead = true; e.diedAt = cb.g; e.swing = null; e.carried = null;
  if (e.shadow) e.act = null;
  if (e.boss) {                                      // a boss isn't killed: the shadow burns off and what it was is left
    glEnd(e); bdEnd(e); lcEnd(e); sgEnd(e); bwEnd(e); avEnd(e); iwEnd(e); ssEnd(e); cgEnd(e); mdEnd(e); lnEnd(e); vgEnd(e); twEnd(e); cdEnd(e);
    const B = BOSSES[e.boss]; e.act = null;
    if (!B.duel && !B.square && !B.burden && !B.party && !B.thousand && !B.rampart && !B.veto && !B.bargain && !B.throne) { cb.shake = { from: cb.real, ms: 400, amp: 4 }; cbDim(1400, 0.5); }
    if (B.was || B.cleansed.shatters) {              // its fall is drawn: the blow holds, then it goes at its own pace, and lands
      e.diedAt += 150; e.freed = null; cb.dim.until += 700;
      cbAt(e.diedAt + CB_CRASH * B.anims.death[2], () => { cb.shake = { from: cb.real, ms: 200, amp: 3 }; });
    } else if (!B.duel && !B.square && !B.burden && !B.party && !B.thousand && !B.rampart && !B.veto && !B.bargain && !B.throne) cb.slowUntil = cb.real + 700;
    cbLog(B.script ? `  ✦ ${B.cleansed.who}` : `  ✦ ${B.name} is cleansed: under the ${B.cleansed.under || 'smoke'}, ${B.cleansed.who}`);
  } else cbLog(`  ✕ ${e.shadow ? cbShadowName(e) : (e.big ? 'big ' : '') + (cbFoe() === 'orc' ? 'orc' : 'dummy')} down`);
  cb.killsSince = (cb.killsSince || 0) + 1;
  if (cb.redFox && cb.g < cb.redFox.until) cb.redFox.until += 1000;
  if (e.venom > 0) {                                 // Venom Bloom contagion
    cbVfx('venom-spread', e.x, e.y);                 // as wide as the contagion's reach
    cbAt(cb.g + 150, () => { for (const o of alive()) if (dist(o, e) < 30) { o.venom += 3; cbHit(o, { what: 'Contagion', dmg: 60, tier: 'light', el: 'venom', src: [e.x, e.y] }); } });
  }
  if (cb.onKill) cb.onKill(e);
  if (e.boss) {                                      // her summons burn off with her; the fight starts again after a while
    for (const o of alive()) if (o.summoned) cbKill(o, h);
    cbAt(cb.g + 7000, () => { if (e.dead) { Object.assign(e, cbBoss(e.boss), { opened: false, outside: false, scripted: false }); cb.glass = cb.bed = cb.trek = cb.song = cb.marsh = cb.drift = cb.watch = cb.duel = cb.dunes = cb.forge = cb.lava = cb.council = cb.crowd = cb.square = cb.wattle = cb.library = cb.burden = cb.party = cb.thousand = cb.rampart = cb.veto = cb.bargain = cb.throne = null; cbPillars(); cb.objs = []; } cb.enemies = cb.enemies.filter(o => !o.summoned); });
    return;
  }
  if (e.summoned) return;
  cbAt(cb.g + 2600, () => {                          // a new dummy walks in from the top
    Object.assign(e, e.shadow ? cbShadow(e.shadow, e.id, e.elite) : cbEnemy(e.id), { x: CB.L + 40 + Math.random() * (CB.W - 80), y: CB.TOP + 24, nextSwing: cb.g + 2000 });
  });
}
function cbCrash(e, other, h) {
  e.kb = null;
  cbImpact('crash', e.x, e.y - 14);
  const dmg = Math.round(((h && h.dmg) || 100) * 0.6);
  const crit = cbStance() === 'heavy';
  cbHit(e, { what: 'Crash', dmg: crit ? dmg * 2 : dmg, tier: 'crushing', el: CB_EL[cbStance()], stun: 500,
    note: other ? `into another enemy${crit ? ' · CRIT' : ''}` : `into the wall${crit ? ' · CRIT' : ''}` });
  if (other && !other.dead) cbHit(other, { what: 'Crash', dmg, tier: 'heavy', stun: 500, src: [e.x, e.y], quiet: true });
}

// ---- projectiles: fly from (x, y) along deg; hit enemies (and the Arts' objects) on the way
const SHOT_FADE_MS = 140;
function cbShot(o) {
  const p = PROJ.projectiles[o.name];
  const s = { pierce: false, range: T(7), hits: new Set(), t0: cb.g, ...o, x0: o.x, y0: o.y, travelled: 0,
    v: (o.speed || p.speed) * 16 / 1000, idx: 0 };
  cb.shots.push(s); return s;
}
// does it meet what stands there? A wave (wide: half its width) does all along its front, which lies on the ground as it is drawn
const WAVE_LIE = 0.56;
function cbMeets(s, x, y, r) {
  const dx = x - s.x, dy = y - s.y; if (!s.wide) return Math.hypot(dx, dy) < r;
  const [ux, uy] = uv(s.deg); return Math.abs(dx * ux + dy * uy) < r + 2 && Math.abs(dy * ux - dx * uy) < s.wide * Math.hypot(uy, WAVE_LIE * ux) + r - 8;
}
function cbShotStep(s, dt) {
  const [ux, uy] = uv(s.deg);
  let left = s.v * dt;
  while (left > 0 && !s.done) {
    const d = Math.min(3, left); left -= d;
    s.x += ux * d; s.y += uy * d; s.travelled += d;
    if (s.carry) for (const e of s.carry) { e.x = s.x - ux * 6; e.y = s.y + 16 - uy * 6; }
    if (s.travelled >= s.range) { s.done = true; if (s.onEnd) s.onEnd(s, false); break; }
    if (!s.ghost && blocked(s.x, s.y + 16, 0)) { s.done = true; if (s.onEnd) s.onEnd(s, true); else if (FG_SHOTS[s.look || s.name]) cbStruck('forge-spark', s.x, s.y, s.deg); else cbImpact(VT_SHOTS[s.look || s.name] ? 'volt-spark' : 'arrow-hit', s.x, s.y); break; }
    for (const ob of cb.objs) if (ob.struck && !s.hits.has(ob)) { const q = cbAtObj(ob, s.x, s.y + 14); if (cbMeets(s, q.x, q.y - 14, 10)) { s.hits.add(ob); ob.struck(); if (s.onHit && ob.halts?.(s)) s.done = true; } }          // (halts: nothing gets through one of the Vanguard's shields)
    if (s.done && s.onEnd) s.onEnd(s, true);
    if (!s.onHit || s.done) continue;                // a shot that only lands where it is aimed flies over bodies
    for (const e of alive()) {
      if (s.hits.has(e) || s.carry && s.carry.includes(e)) continue;
      const [bx, by] = body(e, s);
      if (cbMeets(s, bx, by, (s.radius || 11) + (e.r || 0))) {
        s.hits.add(e);
        if (s.onHit) s.onHit(e, s, s.idx++);
        if (s.pierce === false || (typeof s.pierce === 'number' && s.idx > s.pierce)) { s.done = true; break; }
      }
    }
  }
}

// ---- one move (combo hit, half or full charge) on its release frame
function cbDo(m, opt = {}) {
  const h = cb.hero, st = cbStance();
  const el = CB_EL[st];
  const base = { what: m.name, tier: opt.tier || m.tier, dmg: m.damage * 100, el, m, gauge: !!m.gauge, full: !!opt.full,
    finisher: !!m.finisher, crit: opt.crit, basic: true, kb: m.knockback_tiles || 0, stun: m.stun_ms };
  cbSettle();
  if (m.kind === 'shot') {
    const tgt = cbAim(m.range_tiles || 7);
    const range = T(m.range_tiles || (m.pierce ? 12 : 7));
    (m.fan || [0]).forEach((off, k) => {
      const [hx, hy] = cbHand(), loose = { bow: cbLoose, staff: vtLoose, crossbow: fgLoose }[st], drawn = !!loose, deg = cbShotDeg(hx, hy, m.range_tiles || 7) + off;
      const s0 = (loose ?? cbShot)({ name: (m.projectiles || ['arrow'])[k] || m.projectiles[0], look: SHOT_LOOK[m.name], x: hx, y: hy, deg, range,
        pierce: m.pierce ? true : false, wide: m.width_px,
        onEnd: m.bursts ? s => {                      // a charge on a burning fuse goes off wherever it comes down
          cbStruck(m.impact, s.x, s.y, s.deg); const at = { x: s.x, y: s.y + 14 }; for (const o of alive()) if (apart(nearOn(o, at), at) <= T(m.area_tiles) + (o.r || 0)) cbHit(o, { ...base, what: m.name + ' blast', gauge: false, src: [at.x, at.y], quiet: true });
        } : undefined,
        onHit: (e, s, idx) => {
          if (drawn) cbStruck(m.impact, s.x, s.y, s.deg); else cbImpact(m.impact || PROJ.projectiles[s.name].impact, ...(s.wide ? body(e, s) : [s.x, s.y]));
          if (m.area_tiles) for (const o of alive()) if (o !== e && dist(o, e) <= T(m.area_tiles)) cbHit(o, { ...base, what: m.name + ' blast', gauge: false, src: [e.x, e.y], quiet: true });
          cbHit(e, { ...base, src: [h.x, h.y], pierceIdx: idx, gauge: base.gauge && idx === 0 });
        } });
      if (m.leave) { const [ux, uy] = uv(deg), line = new Map(); for (let d = 12, i = 0; d <= range; d += 23 * Math.abs(ux) + 13 * Math.abs(uy) * (1 - Math.abs(ux)), i++) { const x = hx + ux * d, y = hy + 14 + uy * d; if (blocked(x, y)) break; cb.objs.push(new FgFire(x + (i % 2 ? 4 : -4) * uy ** 2, y, m.leave_ms, d / s0.v, line)); } }          // (Firebrand: the ground catches fire under it as it goes by)
    });
    if (opt.twice) cbAt(cb.g + 160, () => cbDo(m, { ...opt, twice: false }));
    void tgt;
  } else if (m.kind === 'melee') {
    cbAim(3);
    const reach = T(m.reach_tiles) + 8, arc = m.arc_deg;
    if (m.effect && VFX[m.effect]) cbVfx(m.effect, h.x, h.y, { follow: true }); else if (m.effect) cbEffect(m.effect, h.x, h.y, { follow: true, fps: 24, to: 5 });
    let n = 0;
    for (const e of alive()) {
      const d = dist(h, e);
      if (d <= reach + (e.r || 0) && (arc >= 360 || Math.abs(angDiff(angTo(h, e), h.aim)) <= arc / 2 + 10)) {
        const q = nearOn(e, h); cbImpact(m.impact_on_target, q.x, q.y - 14);
        cbHit(e, { ...base, src: [h.x, h.y], gauge: base.gauge && n === 0 }); n++;
      }
    }
    for (const o of cb.objs) if (o.struck && dist(h, cbAtObj(o, h.x, h.y)) <= reach) o.struck();
    glSwung(m);
    if (!n && !opt.quiet) cbLog(`${m.name.padEnd(15)} (nothing in reach)`);
  } else if (m.kind === 'ground') {
    const told = m.tells && cb.told; if (told) cb.told = null;
    const tgt = told?.foe && !told.foe.dead ? told.foe : m.under_target ? cbAim(7) : cbAim(3);          // (told: his rune is on the ground under them already)
    let x, y;
    const [ux, uy] = uv(h.aim);
    if (m.leap_tiles) {
      const d = tgt ? Math.max(0, Math.min(T(m.leap_tiles), dist(h, tgt) - 14)) : T(m.leap_tiles);
      cbSlide(h.x + ux * d, h.y + uy * d, 160);
    }
    const go = () => {
      if (m.leap_tiles) { x = h.x; y = h.y; } else if (tgt && m.under_target) { x = tgt.x; y = tgt.y; } else { x = h.x + ux * T(m.ahead_tiles || 1.5); y = h.y + uy * T(m.ahead_tiles || 1.5); }
      if (m.tells) cbVfx(m.impact_on_target, x, y); else cbImpact(m.impact_on_target, x, y - 10);
      let n = 0;
      for (const e of alive()) if (Math.hypot(e.x - x, e.y - y) <= T(m.area_tiles || 1) + 6) { cbHit(e, { ...base, src: [x, y], gauge: base.gauge && n === 0 }); n++; }
      for (const o of cb.objs) if (o.struck && apart(cbAtObj(o, x, y), { x, y }) <= T(m.area_tiles || 1) + 6) o.struck();
      if (!n) cbLog(`${m.name.padEnd(15)} (nothing there)`);
    };
    if (m.leap_tiles) cbAt(cb.g + 160, go); else go();
  } else if (m.kind === 'dash') cbDash(m, base);
}
// a dash along the aim: hits what he passes; `through` ends past the first enemy, `carry` takes them along
function cbDash(m, base) {
  const h = cb.hero, tgt = cbAim(m.tiles + 1.5);
  let len = T(m.tiles);
  if (m.through && tgt) len = Math.max(len, dist(h, tgt) + 18);
  const [ux, uy] = uv(h.aim), a = { x: h.x, y: h.y }, b = { x: h.x + ux * len, y: h.y + uy * len };
  const ms = 30 + len * 3;
  const hit = new Set(), carried = [];
  if (m.leave) cbImpact(m.leave, h.x, h.y - 6);
  if (VFX[m.trail]) cbVfx(cbTrail(m.trail, len), h.x, h.y, { his: true, dir: dir8(h.aim) });
  else if (m.trail) cbEffect(m.trail, h.x, h.y, { follow: true, loop: true, until: cb.g + ms + 40, row: Math.round(((h.aim % 360) + 360) % 360 / 22.5) % 16, ground: true });
  h.inv = Math.max(h.inv, cb.g + ms);
  cbSlide(b.x, b.y, ms, { ease: false, onEnd: () => {
    for (const e of carried) { e.carried = null; if (!e.dead) { e.kb = { vx: ux * 90, vy: uy * 90, until: cb.g + 170, crash: true, from: base }; } }
  } });
  cb.dashTick = () => {                              // checked every frame while he slides
    for (const e of alive()) {
      if (hit.has(e)) continue;
      const q = nearOn(e, h), [d] = segDist(q, a, { x: h.x, y: h.y });
      if (d < 13) {
        hit.add(e);
        cbImpact(m.impact_on_target, q.x, q.y - 14);
        cbHit(e, { ...base, src: [h.x - ux * 8, h.y - uy * 8], kb: 0, gauge: base.gauge && hit.size === 1 });
        if (m.carry && !e.big && !e.dead) { e.carried = { ux, uy, n: carried.length }; carried.push(e); }
      }
    }
    for (const o of cb.objs) if (o.struck && apart(cbAtObj(o, h.x, h.y), h) < 14) o.struck();
    for (const e of carried) {                       // what he carries Crashes into walls and other enemies
      if (e.dead || !e.carried) continue;
      const nx = h.x + ux * (14 + 6 * e.carried.n), ny = h.y + uy * (14 + 6 * e.carried.n);
      const other = alive().find(o => o !== e && !carried.includes(o) && Math.hypot(o.x - nx, o.y - ny) < 12);
      if (blocked(nx, ny, 2) || other) { e.carried = null; cbCrash(e, other, base); }
      else { e.x = nx; e.y = ny; }
    }
  };
  return ms;
}

// ---- the three verbs
const cbCuts = h => { if (!h.held?.by.cuts) return false; h.held.by.cuts(); return true; };      // rolled up in a snowball, or frozen in a block of ice: a blow gets him out of it
function cbTap() {
  const h = cb.hero, M = cbMoves(); if (cbCuts(h)) return;
  if (cb.titan) { cb.titan.tap(); return; }
  if (h.mode === 'blizzard') return;
  if (cb.g < h.busyUntil) { if (!cb.queued) { cb.queued = true; cbAt(h.busyUntil, () => { cb.queued = false; cbTap(); }); } return; }
  if (cb.counter) { cb.counter = false; cbCounter(); return; }
  if (cb.g > cb.comboUntil) cb.combo = 0;
  const k = cb.combo; cb.combo = (k + 1) % 3;
  let m = M.combo[k];
  if (m.crowd && alive().filter(e => dist(h, e) <= T(m.crowd.reach_tiles) + 8).length >= m.crowd.min_enemies) m = { ...m, ...m.crowd };
  const pre = (m.acts_on ?? (m.finisher ? 4 : 3)) * m.ms;
  if (m.kind !== 'shot') cbAim(m.kind === 'dash' ? m.tiles + 1.5 : 3); else cbAim(m.range_tiles || 7);
  if (m.tells) vtTells(m, pre);
  if (m.action === 'wheel') cbWheel(m.ms); else cbPlay(m.action, m.from_frame, 7, m.ms);
  cbSwing(m, m.from_frame, m.ms);
  const rel = cb.g + pre;
  h.busyUntil = rel + 40;
  cb.comboUntil = m.finisher ? -1 : rel + M.combo_window_ms;
  cbAt(rel, () => cbDo(m));
}
function cbCounter() {                               // after a Perfect Step: at once, and it crits
  const M = cbMoves(), st = cbStance(), h = cb.hero;
  const m = st === 'staff' || st === 'bow' ? M.charge.full : M.combo[2];
  cbLog(`COUNTER         ${m.name}`);
  cbAim(m.kind === 'shot' ? m.range_tiles || 7 : 3); cbPlay(m.action || 'attack', m.acts_on ?? 3, 7, 50); cbSwing(m, 4, 50); h.busyUntil = cb.g + 120; cb.combo = 0; cb.comboUntil = -1;
  cbDo(m, { crit: true, full: m === M.charge.full });
}
function cbDown() {
  if (cb.down || cbCuts(cb.hero)) return;
  cb.down = { g: cb.g }; cb.fullShown = false;
  const start = () => {
    if (!cb.down || cb.charging) return;
    if (cb.g < cb.hero.busyUntil) { cbAt(cb.hero.busyUntil, start); return; }
    if (cb.titan) { cb.titan.breathes(); return; }
    const c = cb.charging = { t0: cb.g, from: cb.down.g }, { gather: G, opens: O } = cbMoves().charge, first = O ? VFX[O].frames * 1000 / VFX[O].fps : 0; cb.hero.seq = null;
    if (G) for (const [n, delay, until] of [...(O ? [[O, 0, cb.g + first]] : []), [G, first, 1e9 + cb.g]]) cbVfx(n, cb.hero.x, cb.hero.y, { his: true, follow: true, delay, until, while: () => cb.charging === c });          // (opens: what writes itself first)
  };
  cbAt(cb.g + cbFlow().tap_or_hold_ms, start);
}
function cbUp() {
  if (!cb.down) return;
  const held = cb.g - cb.down.g; cb.down = null;
  const h = cb.hero, C = cbMoves().charge;
  if (!cb.charging || held < C.half.at_ms) { cb.charging = null; cbTap(); return; }
  cb.charging = null;
  if (C.half.swing) cbAim(C.full.range_tiles || 3);           // (where he looks as he lets go: the light goes that way)
  h.busyUntil = cb.g + 120; cb.comboUntil = -1; cb.combo = 0; cbLetsGo(held >= C.full.at_ms ? C.full : C.half, { full: held >= C.full.at_ms });
}
function cbLetsGo(m, opt) {                          // a blow that he held back
  const C = cbMoves().charge, from = m.from_frame ?? C.release_frame, go = () => cbDo(m, opt);
  cbPlay(m.action || C.action, from, 7, m.frames_ms ?? 70); cbSwing(m, from, 70); if (m.lands_ms) cbAt(cb.g + m.lands_ms, go); else go();
}
function cbStep() {
  const h = cb.hero, M = cbMoves(), S = M.step, st = cbStance(); if (h.held) return;       // (no room for it in there)
  if (cb.titan) { cb.titan.hop(); return; }
  if (cb.steps <= 0) { cbLog(`${S.name}: no charges`); return; }
  cb.steps--; cbAt(cb.g + S.recharge_ms, () => { cb.steps = Math.min(S.charges, cb.steps + 1); });
  const mv = cb.move, moving = Math.hypot(mv[0], mv[1]) > 0.2; if (S.backwards) cbAim(8);          // (the Archer throws himself back from whoever is nearest, with his eyes on them)
  const deg = S.backwards || !moving ? h.aim + 180 : Math.atan2(mv[1], mv[0]) * 180 / Math.PI;
  const [ux, uy] = uv(deg), from = { x: h.x, y: h.y };
  h.seq = null; cb.charging = null; cb.down = null; h.busyUntil = cb.g; cb.queued = false;
  if (cb.combo > 0) cb.comboUntil = cb.g + S.ms + cbFlow().combo_carries_ms;     // the combo carries on
  cb.lastStep = cb.g; cb.stepFrom = from; h.inv = Math.max(h.inv, cb.g + S.untouchable_ms);
  if (st === 'staff') { h.hidden = { from: cb.g, to: cb.g + S.ms - 5 }; vtBlinks(from, S.ms - 5); if (moving) h.face = dirOf8(deg); }          // (he is lightning as long as he is under way)
  const lift = n => ({ 'shade-puff': 14, 'shade-out': 14, 'smoke-hop': 14, 'volt-out': 14, 'volt-in': 14, 'sky-land': 14, 'forge-land': 14 })[n] || 0;
  if (S.leave) { if (st === 'crossbow') cbVfx(S.leave, from.x, from.y, { foot: fgHopFoot(from.y, uy) }); else cbImpact(S.leave, from.x, from.y - lift(S.leave)); }
  if (S.runs) {                                      // he is that, as long as he is under way: the Assassin's shadow has the shape of a fox
    h.hidden = { from: cb.g, to: cb.g + S.ms - 5 }; cbVfx(S.runs, h.x, h.y, { follow: true, dir: dir8(deg), until: cb.g + S.ms - 5 }); if (moving) h.face = dirOf8(deg);
    cbVfx(S.trail, from.x, from.y, { his: true, dir: dir8(deg) });
  } else if (S.backwards) { cbVfx(S.trail, from.x, from.y, { his: true, dir: dir8(h.aim) }); h.face = dirOf8(h.aim);
  } else if (S.trail) { const back = !moving, k = back ? T(S.tiles) : 0; cbVfx(S.trail, from.x + ux * k, from.y + uy * k, { his: true, dir: dir8(back ? h.aim : deg) }); if (!back) h.face = dirOf8(deg); }          // (back, without a look: his shield stays before him)
  cbSlide(from.x + ux * T(S.tiles), from.y + uy * T(S.tiles), S.ms, { onEnd: () => { if (S.arrive) cbImpact(S.arrive, h.x, h.y - lift(S.arrive)); } });
  const A = S.attack || {};
  if (st === 'knight' || st === 'heavy') {          // the shield edge / the shoulder hits what he passes
    const hit = new Set();
    cb.dashTick = () => {
      for (const e of alive()) if (!hit.has(e) && segDist(nearOn(e, h), from, h)[0] < A.width_px) {
        hit.add(e);
        if (st === 'heavy' && !cbRooted(e)) { const [px, py] = uv(deg + 90), sgn = (e.x - h.x) * px + (e.y - h.y) * py >= 0 ? 1 : -1;
          e.kb = { vx: px * sgn * 70, vy: py * sgn * 70, until: cb.g + 170, crash: true, from: { dmg: 50 } }; }
        cbImpact(st === 'knight' ? 'light-hit' : 'frost-hit', e.x, e.y - 14);
        cbHit(e, { what: S.name, dmg: A.damage * 100, tier: 'light', m: { applies: A.applies }, src: [h.x, h.y], kb: 0 });
      }
    };
  } else if (st === 'daggers') {
    cbAt(cb.g + 60, () => { for (const e of alive()) if (dist(e, from) < A.radius_px) cbHit(e, { what: 'Shadow puff', dmg: A.damage * 100, tier: 'light', m: { applies: A.applies }, src: [from.x, from.y] }); });
  } else if (st === 'bow') {
    cbAt(cb.g + 120, () => { cbAim(8); const [hx, hy] = cbHand();
      cbLoose({ name: 'arrow', x: hx, y: hy, deg: cbShotDeg(hx, hy, 8), range: T(8), flash: 10, onHit: (e2, s) => { cbStruck('sky-hit', s.x, s.y, s.deg); cbHit(e2, { what: 'Backflip arrow', dmg: A.damage * 100, tier: 'light', src: [h.x, h.y] }); } }); });
  } else if (st === 'staff') {
    cb.objs.push(cbRune(from.x, from.y, A.rune_ms));
  } else if (st === 'crossbow') {
    if (moving) h.face = dirOf8(deg); const mine = cbMine(from.x, from.y, A); cb.objs.push(mine); cb.lastMine = mine;
    cb.mines.push(mine); while (cb.mines.filter(q => !q.done).length > A.max) { const q = cb.mines.find(q => !q.done); q.done = true; q.until = 0; }
  }
}
// the dummies wind up a hit on where Lio (or what taunted them) stands
function cbSwingLands(e) {
  const s = e.swing; e.swing = null; e.swungAt = cb.g;
  e.nextSwing = cb.g + 1900 + Math.random() * 900;
  if (e.dead) return;
  if (s.bell && !s.bell.done) { s.bell.ring('struck'); return; }
  const h = cb.hero, M = cbMoves(), S = M.step;
  const near = Math.hypot(h.x - s.x, h.y - s.y) < 16;
  const since = cb.g - cb.lastStep;
  if (since <= S.untouchable_ms && cb.stepFrom && Math.hypot(s.x - cb.stepFrom.x, s.y - cb.stepFrom.y) < 22) {
    if (since <= S.perfect_window_ms) cbPerfect(e, s);
    else cbLog(`${S.name.padEnd(15)}  dodged`);
  } else if (!near || cb.g < h.inv) { if (!near) return; cbLog('Swing            missed (untouchable)'); }
  else {
    h.hurtAt = cb.g;
    cb.nums.push({ v: 35, x: h.x, y: h.y - 34, g0: cb.g, el: 'hurt', big: false });
    cbLog('Swing            hit Lio for 35');
  }
}
function cbPerfect(e, s) {
  const M = cbMoves(), S = M.step, st = cbStance(), h = cb.hero;
  cb.slowUntil = cb.real + 400;
  if (st === 'bow') cbVfx(S.perfect_effect, e.x, Math.max(26, e.y - stHigh(e) - 6)); else if (st === 'staff') { const [x, y] = body(e); cbVfx(S.perfect_effect, x, y + 14); cbBolt(x, y, h.x, h.y - 16, 380, { w: 4 }); } else if (st === 'crossbow') { const [x, y] = body(e); cbVfx(S.perfect_effect, x, y + 14); } else cbImpact(S.perfect_effect || 'light-hit', s.x, h.y - 16);          // (the hawk's eye opens over whoever struck at him)
  if (cb.gauge < 3) cb.gauge++;
  cbLog(`PERFECT: ${S.perfect.padEnd(14)} slow-mo · counter ready · ${M.gauge.name} ${cb.gauge}/3`);
  cb.counter = true;
  if (st === 'knight') e.stunUntil = cb.g + S.stagger_ms;
  if (st === 'heavy') { cb.counter = false; cbAt(cb.g + 90, () => { cbAim(3); cbLetsGo(M.charge.half, { crit: true }); }); }
  if (st === 'daggers') cbAt(cb.g + 80, () => {     // Ghost: he is behind the attacker
    const [fx, fy] = Array.isArray(e.face) ? e.face : uv(angTo(e, h)), x = e.x - fx * 16, y = e.y - fy * 16;      // (one of the Mirror Knight's mirrors has no face)
    if (!blocked(x, y, 4)) { cbImpact('shade-puff', h.x, h.y - 14); h.slide = null; h.x = x; h.y = y; h.aim = angTo(h, e); h.face = dirOf8(h.aim); cbImpact('shade-out', x, y - 14); }
  });
  if (st === 'crossbow' && cb.lastMine && !cb.lastMine.done) { const m = cb.lastMine; m.springs(); cbAt(cb.g + 80, () => m.blow()); }
}

// ---- things the moves and Arts leave on the field
function cbRune(x, y, ms) {                          // Blink's rune: Static and a slow on what stands on it
  const rx = 22, ry = 13; vtRune('volt-trap', x, y, ms); cbVfx('volt-trap-out', x, y, { delay: ms });          // (it writes itself, turns, and goes out when its time is up)
  const next = new Map();
  return { x, y, until: cb.g + ms, ground: true, update() {
    for (const e of alive()) if (((e.x - x) / rx) ** 2 + ((e.y - y) / ry) ** 2 <= 1) {
      e.slowUntil = cb.g + 200;
      if (cb.g >= (next.get(e) || 0)) { next.set(e, cb.g + 1000); cbImpact('volt-spark', e.x, e.y - 14); cbHit(e, { what: 'Blink rune', dmg: 20, tier: 'light', m: { applies: '1 Static' }, src: [x, y] }); }
    }
  } };
}
function cbMine(x, y, A) {                            // what he leaves behind as he hops
  return fgMine(x, y, { arm_ms: A.arm_ms, near: 14, trips: m => { m.springs(); cbAt(cb.g + 90, () => m.blow()); }, blows(m) {
    cbVfx('forge-mine', x, y); cb.shake = { from: cb.real, ms: 120, amp: 2 };
    for (const e of alive()) if (dist(e, m) < T(A.area_tiles) + (e.r || 0)) cbHit(e, { what: 'Mine', dmg: A.damage * 100, tier: 'heavy', m: { applies: A.applies }, src: [x, y] });
    for (const o of cb.objs) if (o.struck && apart(cbAtObj(o, x, y), m) <= T(A.area_tiles)) o.struck();
  } });
}

// ---- the Arts
function cbArt(i) { cbCastArt(cbMoves().arts[i]); }
function cbCastArt(a) {
  const h = cb.hero;
  if (!a || cbCuts(h)) return;
  if (cb.recast[a.id]) { const f = cb.recast[a.id]; delete cb.recast[a.id]; f(); return; }
  const free = a.id === 'fox-step' && cb.g < cb.foxFreeUntil;
  if (cb.g < (cb.cds[a.id] || 0) && !free) { cbLog(`${a.name}: ready in ${((cb.cds[a.id] - cb.g) / 1000).toFixed(1)} s`); return; }
  if (cb.titan && a.id !== 'forge-titan') { cbLog(`${a.name}: not out of the Titan`); return; }
  const surged = cb.gauge >= 3;
  if (surged) { cb.gauge = 0; cb.flash = { until: cb.real + cbFlow().surge_flash_ms }; }
  cb.cds[a.id] = cb.g + a.cooldown_s * 1000 * cbCd();
  h.seq = null; cb.charging = null; cb.down = null; cb.combo = 0; cb.comboUntil = -1;
  cbAim(a.range_tiles || a.reach_tiles || 7); if (a.faces) h.face = a.faces;
  const rel = a.release_ms ?? 200;
  cbPlay(a.action, 0, a.last_frame ?? 7, a.frames_ms ?? 50); h.busyUntil = cb.g + rel + 60; h.rootUntil = cb.g + Math.min(rel, cbFlow().max_root_ms);
  cbLog(`★ ${a.name}${surged ? ' (SURGED)' : ''}`);
  if (a.slot === 'Affinity') {                       // the Art moment, and the mentor's spirit
    cb.stopUntil = Math.max(cb.stopUntil, cb.real + cbFlow().art_moment_ms);
    cb.moment = { until: cb.real + cbFlow().art_moment_ms, name: a.name };
    cbAt(cb.g + 1, () => { cb.dim = { from: cb.g - 200, until: cb.g + rel + 400, amt: 0.6 }; });          // (it stays as dark as the moment was, until the Art itself has begun)
    const top = a.id === 'avalanche', drops = a.id === 'forge-titan'; if (drops) img(FX(ARTS.titan.sheet)).decode?.().catch(() => {});          // (the big sheet, unpacked while the moment stands still)
    if (a.id !== 'pack-hunt') cb.spirits.push({ path: a.mentor, x: top ? CB.MID : h.x + (drops ? (Math.cos(h.aim * Math.PI / 180) < 0 ? 50 : -50) : -14), y: top ? CB.TOP + 40 : h.y - 6, real0: cb.real, ms: drops ? 1500 : 2200 });          // (she stands behind the Titan, not on it)
  }
  cbAt(cb.g + rel, () => ART[a.id](a, surged));
}
