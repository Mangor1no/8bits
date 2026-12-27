// Keeper of the Light preview page: the boss engine: telegraphs and every ability shape.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

// ---- the generic boss: a boss written as data (BOSS_FIGHT[k].abilities). Each ability has a shape, its numbers, when it is
// used and the sheet animation it plays; this walks the boss, picks what it does, telegraphs it in red, strikes and draws it.
// Shapes: cone (in front of it), ring (round itself), circles (red circles under Lio one after another, or rained round
// him), lines (run along the ground from it), charge (along a red line; into a column it is dazed), leap (onto where Lio
// stood), missiles (a fan of bolts along red lines), wave (a ring that rolls outward: Step through it), pull (drags Lio in,
// then a ring), summon (shadows join the fight). Numbers given as [phase 1, phase 2] or one for both.
const GB_LOOK = {                                    // what bursts out of the ground: [outline, body, light, spark]
  thorns: ['#0e0a16', '#3a2d54', '#806eae', '#ffd27a'], ice: ['#16243a', '#5a86b8', '#d8f2ff', '#ffffff'],
  fire: ['#2a0e08', '#c8401c', '#ffb04a', '#fff0a0'], ink: ['#08060c', '#2a2238', '#8a7aa8', '#c8b8e8'],
  rock: ['#1a1410', '#5a4a3a', '#a89070', '#ffd27a'], sand: ['#2a1e10', '#a07a44', '#e8c888', '#fff0c0'],
  water: ['#0a1a2a', '#2a6a9a', '#9ad8f0', '#ffffff'], shadow: ['#0e0a16', '#2a1f3d', '#4a3866', '#ff8a3d'],
  gold: ['#2a1a08', '#b8862a', '#ffe08a', '#ffffff'] };
const GB_MOTE = { smoke: ['74,56,102', '42,31,61'], embers: ['255,138,61', '255,210,122'], snow: ['216,242,255', '168,200,232'],
  ink: ['42,34,56', '138,122,168'], water: ['154,216,240', '42,106,154'], sand: ['232,200,136', '160,122,68'], gold: ['255,224,138', '184,134,42'] };
const gbv = (v, p) => Array.isArray(v) ? v[Math.min(p, v.length - 1)] : v;
const gbAbility = (B, id) => B.abilities.find(A => A.id === id);
// seen from the side a long beast's jaws come down far ahead of its middle: how much further than from the front (0 for the upright)
const gbNeck = (B, deg) => Math.abs(uv(deg)[0]) * (B.shadowL ?? 0);
const gbJaws = (e, deg, neck) => { const [ux, uy] = uv(deg); return { x: e.x + ux * neck, y: e.y - 6 + uy * neck * 0.5 }; };
// where its feet can't be: a wall, a column, or, for a boss with a room of its own, outside that (hound.gd: _pen)
const gbShut = (e, x, y, pad = 8) => { const R = e.boss && BOSSES[e.boss].room; return blocked(x, y, pad) || !!R && (x < R[0] || y < R[1] || x > R[2] || y > R[3]); };
const gbOwner = e => e.boss ? BOSSES[e.boss] : { name: cbShadowName(e) };   // a boss, or a mob using one ability
function gbStart(e, A, opt = {}) {
  if (e.gallops && !A.flank) gbBrake(e, DIR_DEG[BOSSES[e.boss].dirs[e.view]]);      // (it was running until now)
  const B = gbOwner(e), h = cb.hero, p = e.phase - 1, g = cb.g, tele = opt.tele ?? gbv(A.tele, p) ?? 800, ang = opt.ang ?? angTo(e, h);
  if (!opt.again) e.cd[A.id] = g + (gbv(A.every, p) ?? 0);
  if (!(e.gallops && A.flank)) e.since = g;
  e.moving = false; e.aim = ang; e.gbLift = 0;
  if (GL_SHAPES.includes(A.shape)) { glStart(e, A); return; }
  if (BD_SHAPES.includes(A.shape)) { bdStart(e, A); return; }
  if (LC_SHAPES.includes(A.shape)) { lcStart(e, A); return; }
  if (SG_SHAPES.includes(A.shape)) { sgStart(e, A); return; }
  if (BW_SHAPES.includes(A.shape)) { bwStart(e, A); return; }
  if (AV_SHAPES.includes(A.shape)) { avStart(e, A); return; }
  if (IW_SHAPES.includes(A.shape)) { iwStart(e, A); return; }
  if (BK_SHAPES.includes(A.shape)) { bkStart(e, A); return; }
  if (SS_SHAPES.includes(A.shape)) { ssStart(e, A); return; }
  if (CG_SHAPES.includes(A.shape)) { cgStart(e, A); return; }
  if (MD_SHAPES.includes(A.shape)) { mdStart(e, A); return; }
  if (LN_SHAPES.includes(A.shape)) { lnStart(e, A); return; }
  if (VG_SHAPES.includes(A.shape)) { vgStart(e, A); return; }
  if (DS_SHAPES.includes(A.shape)) { dsStart(e, A); return; }
  if (TW_SHAPES.includes(A.shape)) { twStart(e, A); return; }
  if (CD_SHAPES.includes(A.shape)) { cdStart(e, A); return; }
  if (KG_SHAPES.includes(A.shape)) { kgStart(e, A); return; }
  if (LD_SHAPES.includes(A.shape)) { ldStart(e, A); return; }
  if (GC_SHAPES.includes(A.shape)) { gcStart(e, A); return; }
  if (NH_SHAPES.includes(A.shape)) { nhStart(e, A); return; }
  if (HV_SHAPES.includes(A.shape)) { hvStart(e, A); return; }
  if (SL_SHAPES.includes(A.shape)) { slStart(e, A); return; }
  if (A.shape === 'cleaves') { seStart(e, A); return; }
  if (A.shape === 'quake') { sqStart(e, A); return; }
  const a = { kind: A.shape, A, g0: g, hit: g + tele, end: g + tele + (A.after ?? 450), ang, x: e.x, y: e.y, brakes: e.slid?.at === g };
  const neck = Math.min(gbNeck(B, ang), Math.max(0, apart(e, h) - 18));               // no safe spot under its chin
  if (A.shape === 'cone') { Object.assign(a, gbJaws(e, ang, neck), { neck, reach: A.reach, half: A.half, combo: gbv(A.combo, p) ?? 1, side: 1 }); }
  else if (A.shape === 'ring' || A.shape === 'pull') {
    const left = A.escalate ? opt.again ?? A.escalate - 1 : 0, k = A.escalate ? A.escalate - 1 - left : 0;   // escalate: each ring wider
    Object.assign(a, { r: A.r * (1 + 0.35 * k), r0: A.donut || 0, again: left });
    if (A.roam) a.end = a.hit + (gbv(A.ms, p) ?? 2400) + (A.after ?? 450);
  }
  else if (A.shape === 'guard') {
    const ms = gbv(A.ms, p); Object.assign(a, { hit: g + 250, end: g + ms, struck: true }); e.guardUntil = g + ms; e.guardBack = !!A.back;
    cbLog(`${B.name}: ${A.name} · ${A.back ? 'hit it from the front' : 'hit it from behind'}`);
    if (A.shock) cbAt(g + ms, () => { if (!e.dead) gbWave(e, { look: A.look, ...A.shock, name: A.name }); });
  }
  else if (['beam', 'wall', 'mark', 'orbit', 'safe', 'ripple', 'dark', 'tether', 'clones', 'spokes', 'half'].includes(A.shape)) {
    const n = gbv(A.n, p) ?? 3, busy = A.shape === 'beam' ? tele + A.ms * (A.double ? 2 : 1) + 200 : A.shape === 'orbit' || A.shape === 'spokes' ? tele + A.ms
      : A.shape === 'mark' || A.shape === 'dark' || A.shape === 'tether' ? 700 : A.shape === 'safe' || A.shape === 'half' ? tele
      : A.shape === 'clones' ? tele + (A.seq || 0) * n + (A.double || 0) : Math.min(tele, 700);
    Object.assign(a, { hit: g + Math.min(tele, 400), struck: true, end: g + busy });
    if (A.shape === 'beam') { gbBeam(e, A, p, ang); if (A.double) cbAt(g + tele + A.ms, () => { if (!e.dead) gbBeam(e, { ...A, double: 0 }, p, ang, 0); }); }
    else if (A.shape === 'wall') { gbWall(e, A, p); if (A.double) cbAt(g + A.double, () => { if (!e.dead) gbWall(e, { ...A, double: 0, cross: 0 }, p); }); if (A.cross) cbAt(g + (A.lag ?? 500), () => { if (!e.dead) gbWall(e, { ...A, dir: (A.dir ?? 'y') === 'y' ? 'x' : 'y' }, p); }); }
    else if (A.shape === 'mark') for (let i = 0; i < (A.seq ? gbv(A.n, p) ?? 2 : 1); i++) cbAt(g + i * (A.seq || 0), () => { if (!e.dead) gbMark(e, A, p); });
    else if (A.shape === 'orbit') { gbOrbit(e, A, p); if (A.double) cbAt(g + A.double, () => { if (!e.dead) gbOrbit(e, { ...A, double: 0, spin: -(A.spin ?? 0.25), tele: 0 }, p); }); }
    else if (A.shape === 'safe') { gbSafe(e, A, p); if (A.seq) cbAt(g + tele + A.seq, () => { if (!e.dead) gbSafe(e, { ...A, seq: 0, tele: A.tele2 ?? 1100 }, p); }); }
    else if (A.shape === 'dark') gbDark(e, A, p);
    else if (A.shape === 'tether') { if (A.double) { gbTether(e, A, p, -1); gbTether(e, A, p, 1); } else gbTether(e, A, p); }
    else if (A.shape === 'clones') gbClones(e, A, p);
    else if (A.shape === 'spokes') gbSpokes(e, A, p);
    else if (A.shape === 'half') gbHalf(e, A, p);
    else { gbRipple(e, A, p); if (A.double) cbAt(g + A.double, () => { if (!e.dead) gbRipple(e, { ...A, double: 0 }, p); }); }
  }
  else if (A.shape === 'charge' && A.loop) {       // a lap round Lio: the circle it will drive is drawn on the ground
    const R = Math.max(T(3), Math.min(T(4.5), dist(e, h)));
    Object.assign(a, { loop: true, cx: h.x, cy: h.y, R, a0: angTo(h, e), dir: Math.random() < 0.5 ? 1 : -1, w: A.w, len: 0, ms: gbv(A.ms, p), end: a.hit + gbv(A.ms, p) + (A.after ?? 400), again: 0 });
  }
  else if (A.shape === 'charge') {                   // to the first wall or column, past Lio
    gbChargeLen(e, a, A); Object.assign(a, { w: A.w, ms: gbRuns(a, A), end: a.hit + gbRuns(a, A) + (A.skid ?? 0) + (A.after ?? 400), again: opt.again ?? (gbv(A.bounces, p) ?? 0) });
    if (A.flank) {                                   // flank: runs round behind him first, from where it stands, on the side with room (then it locks its line: gbAct)
      const a0 = Math.atan2((e.y - h.y) / 0.8, e.x - h.x) * 180 / Math.PI, room = s => gbOpen(e, A, s);
      Object.assign(a, { flank: true, running: true, hit: Infinity, end: Infinity, turn: a0, left: 165 * ((Math.max(room(1), room(-1)) + 3) % 4 + 1) / 4, side: Math.sign(room(1) - room(-1) || Math.random() - 0.5) });
      if (!e.gallops) gbSetOff(e);
    }
  }
  else if (A.shape === 'current') { gbCurrent(e, A, p); Object.assign(a, { hit: g + 300, end: g + Math.min(tele, 700), struck: true }); } else if (A.shape === 'leap') {                   // onto where Lio stands now (or the nearest free spot short of it)
    let tx = h.x, ty = h.y; const [ux, uy] = uv(angTo(h, e));
    for (let i = 0; i < 20 && blocked(tx, ty, 8); i++) { tx += ux * 4; ty += uy * 4; }
    const paws = gbJaws({ x: 0, y: 6 }, ang, neck * 0.7), R = B.room || [CB.L, 0, CB.R, CB.H], held = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
    let lx = held(tx - paws.x, R[0], R[2]), ly = held(ty - paws.y, R[1], R[3]); if (gbShut(e, lx, ly)) { lx = tx; ly = ty; }   // its forepaws come down there
    for (let i = 0; i < 40 && gbShut(e, lx, ly); i++) { lx += (e.x - lx) * 0.1; ly += (e.y - ly) * 0.1; }
    Object.assign(a, { x: tx, y: ty, tx: lx, ty: ly, fx: e.x, fy: e.y, r: A.r, air: Math.min(A.air ?? 420, tele - 100), again: opt.again ?? ((gbv(A.hops, p) ?? 1) - 1) });
  } else if (A.shape === 'missiles') {
    Object.assign(a, { n: gbv(A.n, p) ?? 1, w: 4, len: Math.min(A.range ?? T(11), T(11)), y: e.y - 4, again: opt.again ?? (gbv(A.volleys, p) ?? 1) - 1 });
    if (A.spiral) a.end = a.hit + a.n * (A.spiralGap ?? 70) + (A.after ?? 300);
  }
  else if (A.shape === 'wave') Object.assign(a, { r: 16 });
  else {                                             // circles, lines, summon: the boss casts, the ground answers
    const cast = A.cast ?? 700; Object.assign(a, { hit: g + Math.round(cast * 0.6), end: g + cast, struck: true });
    gbGround(e, A, p);
  }
  e.act = a;
}
function gbOpen(e, A, side) {                       // how far round him it gets on that side, in quarters of the half circle (none: not even half of it), and, as much again, whether it can lunge at him from there
  const h = cb.hero, [near, far] = A.wide[e.phase - 1], R = Math.max(near, Math.min(far, apart(e, h))), a0 = Math.atan2((e.y - h.y) / 0.8, e.x - h.x) * 180 / Math.PI;
  const clear = (ax, ay, bx, by) => { const n = Math.ceil(Math.hypot(bx - ax, by - ay) / 4); for (let i = 1; i <= n; i++) if (gbShut(e, ax + (bx - ax) * i / n, ay + (by - ay) * i / n)) return false; return true; };
  let n = 0, x = e.x, y = e.y;
  for (const q of [41, 82, 124, 165]) { const [ux, uy] = uv(a0 + side * q), nx = h.x + ux * R, ny = h.y + uy * R * 0.8; if (!clear(x, y, nx, ny)) break; n++; x = nx; y = ny; }
  if (n < 2) return 0;
  const d = Math.hypot(h.x - x, h.y - y), k = Math.max(0, 1 - A.w / d); return n + (clear(x, y, x + (h.x - x) * k, y + (h.y - y) * k) ? 4 : 0);
}
const gbRuns = (a, A) => A.pace ? Math.max(200, Math.round(a.len / A.pace)) : A.ms;          // ms that a charge takes: as long as its way is (pace: px a ms), or always as long
function gbChargeLen(e, a, A) {                     // how far a charge runs from here: to the first wall or column
  const [ux, uy] = uv(a.ang); let len = 0;
  while (len < A.len && !gbShut(e, e.x + ux * (len + 4), e.y + uy * (len + 4), 6)) len += 4;
  a.len = len; a.x = e.x; a.y = e.y; const stop = [e.x + ux * (len + 4), e.y + uy * (len + 4), 6]; a.pillar = !!A.daze && len < A.len && inArena(...stop) && blocked(...stop);
}
const gbMid = () => ({ x: CB.MID, y: (CB.TOP + CB.H) / 2 + 8 });
function gbCurrent(e, A, p) {                         // the water runs one way across the whole arena, dragging Lio with it
  const g0 = cb.g, ms = gbv(A.ms, p) ?? 3000, side = e.currentSide = -(e.currentSide || -1), ang = side > 0 ? 0 : 180, v = (gbv(A.drift, p) ?? 30) / 1000;
  cb.current = { from: g0 + 500, until: g0 + 500 + ms, ang, v };
  const o = { ground: true, until: g0 + 500 + ms + 300 }, col = GB_LOOK[A.look || 'water'];
  o.draw = ctx => {
    const k = Math.min(1, (cb.g - g0) / 500) * Math.min(1, (o.until - cb.g) / 300), run = (cb.g - g0) * (cb.g < g0 + 500 ? 0.02 : v * 2.2);
    ctx.save(); ctx.fillStyle = col[1]; ctx.globalAlpha = 0.12 * k; ctx.fillRect(CB.L, CB.TOP, CB.W, CB.H - CB.TOP);   // the floor goes under water
    ctx.strokeStyle = col[2]; ctx.lineWidth = 2;
    for (let i = 0; i < 44; i++) {                    // streaks running with the current
      const y = CB.TOP + 10 + (i * 37) % (CB.H - CB.TOP - 16), x0 = ((i * 71 + run) % (CB.W + 40)) - 20, x = side > 0 ? CB.L + x0 : CB.R - x0;
      ctx.globalAlpha = 0.7 * k * (0.55 + 0.45 * Math.sin(i * 1.7 + cb.g / 300));
      ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - side * 14, y); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - side * 4, y - 3); ctx.stroke();
    }
    ctx.restore();
  };
  cb.objs.push(o);
  cbLog(`${gbOwner(e).name}: ${A.name} · the current runs ${side > 0 ? 'east' : 'west'}`);
}
function gbGulp(e, A) {                               // swallowed: gone inside it, chewed, then spat out across the arena
  const h = cb.hero, g = cb.g, hold = A.hold ?? 1100, B = gbOwner(e);
  h.hidden = { from: g, to: g + hold }; h.held = { by: e, until: g + hold }; h.knock = null;
  cbLog(`${B.name}: ${A.name} · SWALLOWS Lio`);
  for (let i = 1; i <= 2; i++) cbAt(g + i * hold / 3, () => {
    if (e.dead || !h.held) return;
    const v = A.chew ?? 12; cb.nums.push({ v, x: e.x, y: e.y - 40, g0: cb.g, el: 'hurt' }); cb.shake = { from: cb.real, ms: 120, amp: 2 }; cbLog(`${A.name.padEnd(15)}  chews Lio for ${v}`);
  });
  cbAt(g + hold, () => {
    h.held = null; h.hidden = null;
    const m = gbMid(), ang = angTo(e, m) + (Math.random() - 0.5) * 50;
    h.x = e.x; h.y = e.y + 3; h.inv = cb.g + 700;
    h.knock = { ang, v: 110, ms: 520, until: cb.g + 520 }; h.toss = { g0: cb.g, ms: 520, hgt: 24 };
    cbImpact('shadow-hit', h.x, h.y - 14); cb.shake = { from: cb.real, ms: 220, amp: 3 }; cbLog(`${B.name}: spits Lio out`);
  });
}
function gbGround(e, A, p) {
  const h = cb.hero, g = cb.g, tele = gbv(A.tele, p) ?? 900, look = A.look || 'thorns';
  if (A.shape === 'lines') {
    const fan = gbv(A.n, p) ?? 1, fx = e.x, fy = e.y - 4;
    const line = (ang, at = 0) => cbAt(g + at, () => {
      if (e.dead) return;
      const a2 = ang ?? angTo({ x: fx, y: fy }, cb.hero), [ux, uy] = uv(a2); let len = 0;
      while (len < (A.len ?? T(10)) && inArena(fx + ux * (len + 4), fy + uy * (len + 4), 0)) len += 4;
      cbThornGround(e, 'line', { x: fx + ux * 10, y: fy + uy * 10, ang: a2, len: Math.max(20, len - 10), w: A.w ?? 17, tele, what: A.name, dmg: A.dmg, look });
      if (A.linger) cbAt(cb.g + tele + 60, () => { if (!e.dead) for (let d = 16; d < len - 4; d += 17) gbPuddle(e, fx + ux * (10 + d), fy + uy * (10 + d), Math.max(7, (A.w ?? 17) * 0.6), A.linger, A.ldmg ?? 10, look, A.name); });
    });
    const ang = angTo({ x: fx, y: fy }, h);
    if (A.edge) for (let k = 0; k < (A.seq ? fan : 1); k++) cbAt(g + k * (A.seq || 0), () => {   // wall to wall through where Lio stands, across and down
      if (e.dead) return;
      const hx = cb.hero.x, hy = cb.hero.y, wd = A.w ?? 17;
      cbThornGround(e, 'line', { x: CB.L + 10, y: hy, ang: 0, len: CB.W - 20, w: wd, tele, what: A.name, dmg: A.dmg, look });
      if (!A.seq) cbThornGround(e, 'line', { x: hx, y: CB.TOP + 16, ang: 90, len: CB.H - CB.TOP - 24, w: wd, tele: tele + (A.lag ?? 300), what: A.name, dmg: A.dmg, look });
      if (A.cross) for (const d of [35, 145]) { const [ux, uy] = uv(d), L = T(14); cbThornGround(e, 'line', { x: hx - ux * L / 2, y: hy - uy * L / 2, ang: d, len: L, w: wd, tele: tele + 2 * (A.lag ?? 300), what: A.name, dmg: A.dmg, look }); }
    }); else if (A.cross) for (let k = 0; k < (A.seq ? fan : 1); k++) for (let i = 0; i < A.cross; i++) line(ang + i * 360 / A.cross + (gbv(A.twist, p) ?? 0) + k * (A.turn ?? 22), k * (A.seq || 0));
    else if (A.seq) for (let i = 0; i < fan; i++) line(null, i * A.seq);
    else for (let i = 0; i < fan; i++) line(ang + (i - (fan - 1) / 2) * (A.spread ?? 26));
  } else if (A.shape === 'circles' && A.at === 'creep') gbCreep(e, A, p);
  else if (A.shape === 'circles' && A.follow) gbFollow(e, A, p);
  else if (A.shape === 'circles' && A.grid) gbGrid(e, A, p);
  else if (A.shape === 'circles') {
    const n = gbv(A.n, p) ?? 1, gap = gbv(A.gap, p) ?? 450;
    for (let i = 0; i < n; i++) cbAt(g + 150 + i * gap, () => {
      if (e.dead || !e.boss) return;
      let x = cb.hero.x, y = cb.hero.y;
      if (A.at === 'rain') { const s = A.spread ?? T(3); x += (Math.random() - 0.5) * 2 * s; y += (Math.random() - 0.5) * 1.4 * s; }
      else if (A.at === 'around') { const an = Math.random() * Math.PI * 2, r = (A.near ?? 60) * (0.4 + 0.6 * Math.random()); x = e.x + Math.cos(an) * r; y = e.y + Math.sin(an) * r * 0.62; }
      else if (A.at === 'walk') { const [ux, uy] = uv(e.walkAng ?? 90), d = 22 + i * (A.r ?? 14) * 1.7; x = e.x + ux * d; y = e.y + uy * d; }
      x = Math.max(CB.L + 16, Math.min(CB.R - 16, x)); y = Math.max(CB.TOP + 20, Math.min(CB.H - 10, y));
      cbThornGround(e, 'circle', { x, y, r: A.r ?? 14, tele, what: A.name, dmg: A.dmg, look, linger: A.linger, ldmg: A.ldmg });
    });
    e.walkAng = angTo(e, h);
  } else if (A.shape === 'summon') {
    cbAt(g + Math.round((A.cast ?? 700) * 0.6), () => gbCall(e, A, p));
  }
}
// what it summons comes out close round it, or, with a long beast, to its left and right, where it is seen: not behind its body (hound.gd: _flank)
function gbCall(e, A, p) {
  if (e.dead) return;
  const kinds = (A.kinds || []).filter(k => SHADOWS[k] && SHADOW_FIGHT[k]); if (!kinds.length) return;
  const have = alive().filter(o => o.summoned).length, n = Math.min(gbv(A.n, p) ?? 2, (gbv(A.max, p) ?? 3) - have), L = e.boss && BOSSES[e.boss].shadowL;
  for (let i = 0; i < n; i++) {
    const c = cbShadow(kinds[i % kinds.length], 10 + cb.enemies.length, false), an = (i / Math.max(1, n)) * Math.PI * 2 + 0.6, side = i % 2 ? 1 : -1;
    const flies = A.trees && (A.trees === 'all' || SHADOW_FIGHT[c.shadow].fly), out = n > 4 ? 46 + 26 * (i % 2) : 26;       // (a whole flock comes out all round it, and what has wings from the trees at both sides)
    let x = flies ? side > 0 ? CB.R - 16 : CB.L + 16 : Math.max(CB.L + 20, Math.min(CB.R - 20, e.x + Math.cos(an) * out)), y = flies ? CB.TOP + 40 + (CB.H - CB.TOP - 70) * (i + 0.5) / n : Math.max(CB.TOP + 24, Math.min(CB.H - 20, e.y + Math.sin(an) * out * 0.62));
    const spots = L && !flies ? Array.from({ length: 26 }, (_, k) => uv(angTo(e, cb.hero) + side * (90 + (k % 2 ? -15 : 15) * (k >> 1)))).filter(([ux, uy]) => uy * 30 > 8 || Math.abs(ux) * 56 > 50).map(([ux, uy]) => ({ x: Math.round(e.x + ux * 56), y: Math.round(e.y + uy * 30) })) : [];
    const at = spots.find(q => !blocked(q.x, q.y, 10) && dist(q, cb.hero) > 30 && alive().every(o => !o.summoned || dist(q, o) > 24)); if (at) ({ x, y } = at);
    Object.assign(c, { x, y, summoned: true, nextSwing: cb.g + 1500 }); cb.enemies.push(c); if (L) cbImpact('shadow-hit', x, y - 10);
    if (A.herd) { Object.assign(c, { herd: true, hp: HERD.hp, max: HERD.hp }); cbHerd(c, side > 0 ? 180 : 0, i * 170); }          // they run right across at once
  }
  if (n > 0) { if (!L) cbImpact('shadow-hit', e.x, e.y - 10); cbLog(`${gbOwner(e).name}: ${A.say || A.name}`); }
}
// dust kicked up by a beast's hind paws (-1), or by its forepaws, ahead (1): at their height among the others (hound.gd: _dust)
function gbDust(e, deg, end) {
  const [ux, uy] = uv(deg), L = (BOSSES[e.boss].shadowL ?? 12) * 0.8 * end, x = e.x + ux * L, y = e.y + uy * L * 0.35, g0 = cb.g, I = PROJ.impacts['step-dust'];
  cb.objs.push({ until: g0 + I.frames * 1000 / I.fps, sortY: () => y, draw: c => impactFrame(c, 'step-dust', Math.floor((cb.g - g0) * I.fps / 1000), Math.round(x), Math.round(y)) });
}
// the drawing that is up has had its twelfth of a second: another action may begin, or the next view come (boss.gd: _stood)
const gbStood = e => { const up = cb.g - (e.upAt ?? -1e9); return up >= 75 || up >= 45 && e.upFor < 75; };          // (its feet can go so fast that no drawing is up for so long: the Scorpion and the Golem walked on for ever, then)
function gbSetOff(e) {                             // for one drawing it gathers itself, then it springs into its gallop, in the fourth of its drawings
  e.still = e.offAt = cb.g + 83; e.since = e.offAt - 3 * 83;
}
function gbBrake(e, deg) {                         // out of its gallop it comes down on its forepaws and skids: it is there at once, and only seen to skid there
  if (cb.g < (e.offAt ?? 0)) { e.since = cb.g; return; }          // (it had not set off yet)
  const [ux, uy] = uv(deg), x = e.x, y = e.y; cbClampMove(e, x + ux * 15, y + uy * 15, (px, py) => gbShut(e, px, py));
  const dx = e.x - x, dy = e.y - y, k = 1 - Math.min(1, 9 / (Math.hypot(dx, dy) || 1));       // the first 9 px are one stride
  e.slid = { x: dx * k, y: dy * k, at: cb.g }; e.still = cb.g + 166; e.since = cb.g; gbDust(e, deg, 0.9);
}
function gbAct(e, a, step) {                         // what an attack does once it lands
  const B = gbOwner(e), A = a.A, h = cb.hero, g = cb.g;
  if (a.kind === 'glass') { glStep(e); return; }
  if (a.kind === 'cleaves') { seOn(e, a); return; }
  if (a.kind === 'quake') { sqOn(e, a); return; }
  if (a.kind === 'bed') { bdStep(e); return; }
  if (a.kind === 'trek') { lcStep(e, step); return; }
  if (a.kind === 'song') { sgStep(e, step); return; }
  if (a.kind === 'mire') { bwStep(e, step); return; }
  if (a.kind === 'drift') { avStep(e, step); return; }
  if (a.kind === 'watch') { iwStep(e, step); return; }
  if (a.kind === 'duel') { bkStep(e, step); return; }
  if (a.kind === 'dunes') { ssStep(e, step); return; }
  if (a.kind === 'forge') { cgStep(e, step); return; }
  if (a.kind === 'lava') { mdStepOn(e, step); return; }
  if (a.kind === 'council') { lnStepOn(e, step); return; }
  if (a.kind === 'crowd') { vgStepOn(e, step); return; }
  if (a.kind === 'square') { dsStepOn(e, step); return; }
  if (a.kind === 'wattle') { twStepOn(e, step); return; }
  if (a.kind === 'library') { cdStepOn(e, step); return; }
  if (a.kind === 'burden') { kgStepOn(e, step); return; }
  if (a.kind === 'party') { ldStepOn(e, step); return; }
  if (a.kind === 'thousand') { gcStepOn(e, step); return; }
  if (a.kind === 'rampart') { nhStepOn(e); return; }
  if (a.kind === 'veto') { hvStepOn(e, step); return; }
  if (a.kind === 'bargain') { slStepOn(e, step); return; }
  if (a.kind === 'ring' && A.roam && g >= a.hit) {   // spinning, it walks him down: the ring goes with it
    if (g < a.hit + (gbv(A.ms, e.phase - 1) ?? 2400)) {
      const v = (A.roamSpeed ?? 38) / 1000 * step, [ux, uy] = uv(angTo(e, h));
      if (dist(e, h) > 20) cbClampMove(e, e.x + ux * v, e.y + uy * v, (x, y) => gbShut(e, x, y));
      a.x = e.x; a.y = e.y; e.moving = true;
      if (g >= (a.tick ?? 0)) { a.tick = g + (A.tick ?? 420); cbBossStrikes(e, a, A.name, A.dmg); }
    }
    return;
  }
  if (a.kind === 'charge' && a.flank && g < a.hit) { // runs a half circle round him at one pace, then turns and comes from behind
    if (a.running) {                                 // on from wherever it is now, however he moves (hound.gd: _circle)
      const within = (v, lo, hi) => Math.max(lo, Math.min(hi, v)), x = e.x - h.x, y = (e.y - h.y) / 0.8, r = Math.hypot(x, y) || 1, deg = (dy, dx) => Math.atan2(dy, dx) * 180 / Math.PI;
      const turn = deg(y, x), pull = within((within(r, ...A.wide[e.phase - 1]) - r) / 24, -0.7, 0.7);      // out, or in, to its circle
      a.left -= a.side * angDiff(turn, a.turn); a.turn = turn;
      const stops = (g - a.g0 > 1900 || a.left <= 0) && gbStood(e); if (stops) gbBrake(e, a.way ?? a.ang);
      a.ang = angTo(e, h); gbChargeLen(e, a, A);
      if (stops) {
        if (a.len + a.w < apart(e, h)) { gbStart(e, gbAbility(B, A.over)); return; }      // a column in the way: over it
        Object.assign(a, { running: false, brakes: e.slid?.at === g, hit: g + A.lockMs, end: g + A.lockMs + A.ms + A.skid + 200 });
      } else {
        const way = deg((a.side * x + y * pull) * 0.8, -a.side * y + x * pull), shut = d => { const [ux, uy] = uv(way + d); return [4, 8].some(q => gbShut(e, e.x + ux * q, e.y + uy * q)); };
        const past = [0, 20, -20, 40, -40, 60, -60, 80, -80, 100, -100].find(d => d * (a.past || 0) >= 0 && !shut(d));   // along a wall, past a column: as little off its way as it takes, on the side it began
        if (past === undefined) { a.left = 0; e.aim = a.ang; return; }           // it has run into a corner: from here, then
        a.past = past; a.way = way + past; e.moving = true;
        const back = Math.abs(angDiff(a.way, DIR_DEG[B.dirs[e.view]])), v = B.gallop / 1000 * step * (g < e.still || back > 112 ? 0 : back > 67 ? 0.5 : 1), [ux, uy] = uv(a.way);     // it turns into its run first
        cbClampMove(e, e.x + ux * v, e.y + uy * v, (px, py) => gbShut(e, px, py));
      }
    }
    e.aim = a.ang; return;
  }
  if (a.kind === 'charge' && a.loop) {               // the lap: rolls to the circle, drives once round it, a trail behind
    const pt = th => { const [c, s2] = uv(th); return [Math.max(CB.L + 14, Math.min(CB.R - 14, a.cx + c * a.R)), Math.max(CB.TOP + 26, Math.min(CB.H - 14, a.cy + s2 * a.R * 0.8))]; };
    if (g < a.hit) {
      const [tx, ty] = pt(a.a0), d = Math.hypot(tx - e.x, ty - e.y), v = 0.12 * step;
      if (d > 1) { e.x += (tx - e.x) / d * Math.min(d, v); e.y += (ty - e.y) / d * Math.min(d, v); e.moving = true; }
      return;
    }
    if (!a.stopped) {
      const k = Math.min(1, (g - a.hit) / a.ms), [x, y] = pt(a.a0 + a.dir * 360 * k);
      if (Math.hypot(x - e.x, y - e.y) > 0.5) a.ang = angTo(e, { x, y });
      e.x = x; e.y = y; e.moving = true;
      if (A.trail && (!a.lt || Math.hypot(e.x - a.lt[0], e.y - a.lt[1]) > 14)) { a.lt = [e.x, e.y]; gbPuddle(e, e.x, e.y, 10, A.trailMs ?? 3000, A.trailDmg ?? 12, A.trail, A.name); }
      if (!a.struck && dist(e, h) < a.w + 8) { a.struck = true; cbBossStrikes(e, { kind: 'ring', A, x: e.x, y: e.y, r: a.w + 18 }, A.name, A.dmg); }
      if (k >= 1) { a.stopped = true; a.end = g + (A.after ?? 300); }
    }
    return;
  }
  if (a.kind === 'cone' || a.kind === 'ring') {
    if (!a.struck && g >= a.hit) {
      a.struck = true;
      if (a.kind === 'cone' && A.lunge) {            // it steps in as it strikes
        const [ux, uy] = uv(a.ang), by = Math.min(A.lunge, Math.max(0, apart(e, h) - 14)); cbClampMove(e, e.x + ux * by, e.y + uy * by, (x, y) => gbShut(e, x, y)); Object.assign(a, gbJaws(e, a.ang, a.neck));      // (not past him)
      }
      if ((a.kind === 'ring' || a.kind === 'pull') && A.double) gbBand(e, e.x, e.y, a.r, a.r * 1.7, A.double, A);
      if ((a.kind === 'ring' || a.kind === 'pull') && A.shock) gbWave(e, { look: A.look, ...A.shock, name: A.name + ' shock' });
      const call = gbv(A.calls, e.phase - 1), P = call && gbAbility(B, call); if (P && (e.cd[P.id] ?? 0) <= g) { e.cd[P.id] = g + P.every; gbCall(e, P, e.phase - 1); }       // its howl is answered at once
      if (a.kind === 'cone' && A.double && (!a.combo || a.combo <= 1)) gbArc(e, a.x, a.y + 6, a.ang, a.half, a.reach, a.reach * 1.9, A.double, A);
      if (a.kind === 'cone' && A.linger) for (let i = 1; i <= 3; i++) for (const s2 of [-1, 0, 1]) {   // the ground in the cone keeps burning
        const [ux, uy] = uv(a.ang + s2 * a.half * 0.55), d = a.reach * i / 3.4;
        gbPuddle(e, a.x + ux * d, a.y + 6 + uy * d, 9, A.linger, A.ldmg ?? 12, A.look, A.name);
      }
      if (A.tears) gbTears(e, a.x, a.y + 6, a.ang, a.half, a.reach);
      if (a.kind === 'cone') cbImpact(A.fx || 'slash-hit', a.x + uv(a.ang)[0] * a.reach * 0.55, a.y + uv(a.ang)[1] * a.reach * 0.55 - 6);
      else { cbImpact(A.fx || 'shadow-hit', e.x, e.y - 12); cb.shake = { from: cb.real, ms: 260, amp: 3 }; if (B.briar) gbBriars(e, e.x, e.y, 10, a.r); else if (A.look) cbThornGround(e, 'circle', { x: e.x, y: e.y, r: a.r, r0: a.r0, tele: 0, what: A.name, dmg: 0, look: A.look }); }
      cbBossStrikes(e, a, A.name, A.dmg);
      if (a.kind === 'cone' && a.combo > 1) {          // the next swing of the combo, from the other side
        a.combo--; a.side = -a.side; a.was = a.ang; a.g0 = g; a.hit = g + (A.comboGap ?? 360); a.end = a.hit + (A.after ?? 450);
        a.ang = angTo(e, h) + a.side * (A.offset ?? 25); a.struck = false;
      }
    }
  } else if (a.kind === 'pull') {                    // the drag: walking away outruns it, Stepping is free
    if (A.push) {                                    // blown away: a wall or a column at his back hurts
      if (g >= a.hit && g < a.hit + (A.ms ?? 450) && !a.struck) {
        const v = A.push * step, [ux, uy] = uv(angTo(e, h));
        if (!cbClampMove(h, h.x + ux * v, h.y + uy * v, (x, y) => blocked(x, y, 4)) && blocked(h.x + ux * 3, h.y + uy * 3, 4)) {
          a.struck = true; cbImpact('smash-hit', h.x, h.y - 10); cbStrikeHero(e, () => true, A.name, A.dmg);
        }
      }
      return;
    }
    if (g < a.hit && g > a.g0 + 200 && g - cb.lastStep > cbMoves().step.untouchable_ms) {
      const v = (A.pull ?? 0.03) * step, [ux, uy] = uv(angTo(h, e));
      if (dist(h, e) > 18) cbClampMove(h, h.x + ux * v, h.y + uy * v, (x, y) => blocked(x, y, 4));
    }
    if (!a.struck && g >= a.hit && A.double) gbBand(e, e.x, e.y, a.r, a.r * 1.7, A.double, A);
    if (!a.struck && g >= a.hit && A.shock) gbWave(e, { look: A.look, ...A.shock, name: A.name + ' shock' });
    if (!a.struck && g >= a.hit) { a.struck = true; cbImpact(A.fx || 'shadow-hit', e.x, e.y - 12); cb.shake = { from: cb.real, ms: 260, amp: 3 }; if (cbBossStrikes(e, a, A.name, A.dmg) && A.grab) gbGulp(e, A); }
  } else if (a.kind === 'charge' && g >= a.hit && !a.stopped) {
    const run = Math.min(1, (g - a.hit) / a.ms), s = A.skid ? 0.14 : 0, b = s ? Math.max(0, Math.min(1, (g - a.hit - a.ms) / A.skid)) : 0;   // skid: it brakes over the last of the way
    const k = s ? b : run, at = run * (1 - s) + s * (1 - (1 - b) * (1 - b)), [ux, uy] = uv(a.ang);
    if (B.shadowL && !a.dust) { a.dust = 1; gbDust(e, a.ang, -1); }
    if (a.dust < 2 && b > 0) { a.dust = 2; gbDust(e, a.ang, 1); }
    e.x = a.x + ux * a.len * at; e.y = a.y + uy * a.len * at; e.moving = true;
    if (A.trail && (!a.lt || Math.hypot(e.x - a.lt[0], e.y - a.lt[1]) > 16)) { a.lt = [e.x, e.y]; gbPuddle(e, e.x, e.y, 10, A.trailMs ?? 3000, A.trailDmg ?? 12, A.trail, A.name); }
    const front = { x: e.x + ux * (e.r ?? 12) * 0.8, y: e.y + uy * (e.r ?? 12) * 0.5 };   // its head or shield, not its middle
    if (!a.struck && dist(front, h) < a.w * 0.6 + 8) { a.struck = true; cbBossStrikes(e, a, A.name, A.dmg); }
    if (k >= 1) {
      a.stopped = true;
      if (A.shock && !a.pillar) gbWave(e, { look: A.look, ...A.shock, name: A.name + ' shock' });
      if (a.pillar) { a.dazed = true; a.end = g + A.daze; cb.shake = { from: cb.real, ms: 260, amp: 4 }; cbImpact('smash-hit', e.x + ux * 10, e.y + uy * 6 - 14); cbLog(`${B.name}: crashes into the column · DAZED`); }
      else a.end = g + (A.after ?? 300);
    }
  } else if (a.kind === 'leap') {
    if (g >= a.hit - a.air && g < a.hit) {
      if (B.shadowL && !a.dust) { a.dust = 1; gbDust(e, angTo({ x: a.fx, y: a.fy }, a), -1); }
      const k = (g - (a.hit - a.air)) / a.air;
      e.x = a.fx + (a.tx - a.fx) * k; e.y = a.fy + (a.ty - a.fy) * k; e.gbLift = Math.round((A.height ?? 30) * 4 * k * (1 - k));
    }
    if (!a.struck && g >= a.hit) {
      a.struck = true; e.x = a.tx; e.y = a.ty; e.gbLift = 0; cb.shake = { from: cb.real, ms: 300, amp: 4 };
      cbImpact(A.fx || 'smash-hit', a.x, a.y - 6); if (A.look) cbThornGround(e, 'circle', { x: a.x, y: a.y, r: a.r, tele: 0, what: A.name, dmg: 0, look: A.look });
      if (B.shadowL) gbDust(e, angTo({ x: a.fx, y: a.fy }, a), 1);
      cbBossStrikes(e, a, A.name, A.dmg);
      if (A.shock) gbWave(e, { look: A.look, ...A.shock, name: A.name + ' shock' });
    }
  } else if (a.kind === 'missiles' && !a.struck && g >= a.hit) {
    a.struck = true;
    if (A.spiral) for (let i = 0; i < a.n; i++) cbAt(g + i * (A.spiralGap ?? 70), () => { if (!e.dead) for (let k = 0; k < (A.radial ? A.arms ?? 3 : 1); k++) gbShoots(e, A, e.x, e.y - 4, a.ang + i * (A.turn ?? 27) + k * 360 / (A.arms ?? 3)); });
    else for (let i = 0; i < a.n; i++) gbShoots(e, a.again ? { ...A, trail: 0 } : A, a.x, a.y, A.radial ? a.ang + i * 360 / a.n : a.ang + (i - (a.n - 1) / 2) * (A.spread ?? 18));
  } else if (a.kind === 'wave' && !a.struck && g >= a.hit) { a.struck = true; gbWave(e, A); }
  if ((a.kind !== 'charge' || g < a.hit) && a.kind !== 'leap') e.aim = a.ang ?? e.aim;
}
const GB_ABREAST = 11, gbBroad = A => A.sheaf ? GB_ABREAST * (A.sheaf - 1) / 2 + (A.r ?? 7) + 4 : (A.r ?? 7) + 4;           // px from one to the next, if several fly side by side; half as wide as the way of what is thrown
function gbShoots(e, A, x, y, ang) { for (let i = 0; i < (A.sheaf ?? 1); i++) gbBolt(e, A, x, y, ang, i); }
function gbBolt(e, A, x, y, ang, nth = 0) {          // a bolt: flies straight, breaks on walls and columns, hits Lio once
  const beside = GB_ABREAST * (nth - ((A.sheaf ?? 1) - 1) / 2);                                                              // (they spread as they leave)
  const col = GB_LOOK[A.look || 'shadow'], v = (A.speed ?? 150) / 1000, g0 = cb.g;
  const o = { gbBolt: true, x, y, ang, until: cb.g + 6000, gone: false, went: 0, bounces: A.bounce || 0, back: false, leg: 0, sown: 18 * nth };
  const pop = () => {
    o.gone = true; o.until = cb.g; cbImpact('shadow-hit', o.x, o.y - 10);
    if (A.split) for (let i = 0; i < A.split; i++) gbBolt(e, { ...A, split: 0, bounce: 0, home: 0, boomerang: 0, trail: 0, sheaf: 1, shows: null, r: 3, dmg: A.splitDmg ?? Math.round(A.dmg / 2), range: T(5) }, o.x, o.y, ang + 45 + i * 360 / A.split);
  };
  o.update = step => {
    if (o.gone || e.dead) { if (!o.gone) { o.gone = true; o.until = cb.g; } return; }
    if (A.home && cb.g - g0 < (A.homeMs ?? 1400)) ang += Math.max(-1, Math.min(1, angDiff(angTo(o, cb.hero), ang) / 30)) * A.home * step / 100;
    if (o.back) ang = angTo(o, e);
    o.ang = ang;
    const [ux, uy] = uv(ang), px = v * step, off = beside * (Math.min(1, (o.went + px) / 26) - Math.min(1, o.went / 26)); o.x += ux * px - uy * off; o.y += uy * px + ux * off; o.went += px;
    if (A.trail && o.went >= o.sown) { o.sown += 18 * (A.sheaf ?? 1); gbPuddle(e, o.x, o.y, 8, A.trailMs ?? 2500, A.trailDmg ?? 10, A.trail, A.name); }
    if (A.boomerang && !o.back && o.went >= (A.range ?? T(8))) { o.back = true; o.leg = 1; }
    if (o.back && dist(o, e) < 10) { o.gone = true; o.until = cb.g; return; }
    if (!o.back && o.went >= (A.range ?? 1e9)) { pop(); return; }
    if (!inArena(o.x, o.y, -4)) {
      if (o.bounces > 0) {                           // off the wall
        o.bounces--; if (o.x < CB.L + 6 || o.x > CB.R - 6) ang = 180 - ang; else ang = -ang;
        o.x = Math.max(CB.L + 7, Math.min(CB.R - 7, o.x)); o.y = Math.max(CB.TOP + 15, Math.min(CB.H - 7, o.y));
      } else if (!o.back) { pop(); return; }
    }
    if (!A.ghost && !o.back && inPillar(o.x, o.y, 0)) { pop(); return; }
    const spent = o.back ? o.hitBack : o.hitOut;     // a boomerang hits once each way
    if (!spent && cbStrikeHero(e, (hx, hy) => Math.hypot(hx - o.x, hy - o.y) <= (A.r ?? 7) + 4, A.name, A.dmg)) {
      if (!A.boomerang) { o.gone = true; o.until = cb.g; } else if (o.back) o.hitBack = true; else o.hitOut = true;
    }
  };
  o.drawList = () => o.gone ? [] : [{ y: o.y, draw: ctx => {
    const X = Math.round(o.x), Y = Math.round(o.y) - 12, r = A.r ?? 5, [ux, uy] = uv(o.ang ?? ang);
    if (BOSSES[e.boss]?.briar) {                     // (it comes down from his back)
      groundShadow(ctx, X, Math.round(o.y), 5.5, 1.5);
      blit(ctx, BRIAR.quill, Math.round((ang % 360 + 360) % 360 / 15) % 24 * 28, 0, 28, 28, X - 14, Math.round(o.y) - 14 - Math.round(34 - 25 * Math.min(1, o.went / 44))); return;
    }
    if (A.shows) { GB_THROWN[A.shows](ctx, o.x, o.y, ux, uy, col, cb.g - g0); return; }
    ctx.fillStyle = 'rgba(12,21,41,0.3)'; ctx.fillRect(X - r, Math.round(o.y), r * 2, 2);
    for (let i = 1; i <= 3; i++) { ctx.globalAlpha = 0.5 - i * 0.12; ctx.fillStyle = col[2]; ctx.fillRect(Math.round(X - ux * i * 4) - 1, Math.round(Y - uy * i * 4) - 1, 3, 3); }
    ctx.globalAlpha = 1; ctx.fillStyle = col[0]; ctx.fillRect(X - r, Y - r + 1, r * 2, r * 2 - 2); ctx.fillRect(X - r + 1, Y - r, r * 2 - 2, r * 2);
    ctx.fillStyle = col[1]; ctx.fillRect(X - r + 1, Y - r + 1, r * 2 - 2, r * 2 - 2);
    ctx.fillStyle = col[2]; ctx.fillRect(X - r + 2, Y - r + 2, Math.max(1, r - 1), Math.max(1, r - 1));
    ctx.fillStyle = col[3]; ctx.fillRect(X - r + 2, Y - r + 2, 1, 1);
  } }];
  cb.objs.push(o);
}
// what is thrown, if it is more than a spark: a blade that whirls, a crescent, an arrow
const GB_BLADE = 'enemies/sentinel-blade.png';
const GB_THROWN = {
  blade: (ctx, x, y, ux, uy, col, ms) => { groundShadow(ctx, Math.round(x), Math.round(y), 22, 9); blit(ctx, GB_BLADE, Math.floor(ms / 66) % 4 * 84, 0, 84, 60, Math.round(x) - 42, Math.round(y) - 42); },
  crescent: (ctx, x, y, ux, uy) => bkCrescent(ctx, x, y, [ux, uy * BK_FLAT], false),
  arrow: (ctx, x, y, ux, uy, col) => {
    const X = Math.round(x), Y = Math.round(y) - 12, dot = (s, q, c, n = 1) => { ctx.fillStyle = c; ctx.fillRect(Math.round(X + ux * s - uy * q), Math.round(Y + uy * s + ux * q), n, n); };
    groundShadow(ctx, X, Math.round(y), 6, 1.5); for (let s = -9; s <= 7; s++) dot(s - 0.5, 0, col[0], 3); for (const [s, q] of [[8, 0], [6, 2], [6, -2], [-8, 2], [-8, -2], [-6, 2], [-6, -2]]) dot(s, q, col[0], 3);
    for (let s = -8; s <= 7; s++) dot(s, 0, s > 4 ? col[3] : col[1]); for (const [s, q] of [[6, 1], [6, -1], [5, 2], [5, -2]]) dot(s, q, col[3]); for (const [s, q] of [[-8, 2], [-8, -2], [-7, 1], [-7, -1], [-5, 1], [-5, -1], [-6, 2], [-6, -2]]) dot(s, q, col[2]);
  },
};
function gbWave(e, A) {
  if (A.double) cbAt(cb.g + A.double, () => { if (!e.dead) gbWave(e, { ...A, double: 0 }); });                              // a ring rolling outward along the ground; it is hit-once, Step through it
  const col = GB_LOOK[A.look || 'shadow'], g0 = cb.g, o = { ground: true, x: e.x, y: e.y, until: g0 + A.ms, done: false };
  const gapAt = Math.random() * 360, k0 = () => (cb.g - g0) / A.ms;
  const R = () => A.inward ? A.r - k0() * (A.r - 14) : 16 + k0() * (A.r - 16);
  const inGap = (x, y) => A.gap && Math.abs(angDiff(Math.atan2((y - o.y) / 0.62, x - o.x) * 180 / Math.PI, gapAt)) < A.gap / 2;
  const on = (x, y) => Math.abs(Math.hypot(x - o.x, (y - o.y) / 0.62) - R()) <= (A.w ?? 7) && !inGap(x, y);
  o.update = () => { if (!o.done && !e.dead && on(cb.hero.x, cb.hero.y)) { o.done = cbStrikeHero(e, on, A.name, A.dmg);
    if (o.done && A.push && cb.g - cb.lastStep > cbMoves().step.untouchable_ms) { const h = cb.hero, [ux, uy] = uv(angTo(o, h) + (A.inward ? 180 : 0)); cbClampMove(h, h.x + ux * A.push, h.y + uy * A.push, (x, y) => blocked(x, y, 4)); } } };
  o.draw = ctx => {
    const r = R(), k = (cb.g - g0) / A.ms, w = A.w ?? 7;
    ctx.save(); ctx.globalAlpha = 0.75 * (1 - k * 0.6);
    const s0 = A.gap ? (gapAt + A.gap / 2) * Math.PI / 180 : 0, s1 = A.gap ? (gapAt + 360 - A.gap / 2) * Math.PI / 180 : Math.PI * 2;
    ctx.lineWidth = w; ctx.strokeStyle = col[1]; ctx.beginPath(); ctx.ellipse(o.x, o.y, r, r * 0.62, 0, s0, s1); ctx.stroke();
    ctx.lineWidth = 1; ctx.strokeStyle = col[2]; ctx.beginPath(); ctx.ellipse(o.x, o.y, r + w / 2, (r + w / 2) * 0.62, 0, s0, s1); ctx.stroke();
    ctx.strokeStyle = '#e0503a'; ctx.beginPath(); ctx.ellipse(o.x, o.y, Math.max(1, r - w / 2), Math.max(1, r - w / 2) * 0.62, 0, s0, s1); ctx.stroke();
    ctx.restore();
  };
  cb.objs.push(o); cb.shake = { from: cb.real, ms: 200, amp: 2 };
}
function gbStep(e, step) {
  const B = BOSSES[e.boss], h = cb.hero, a = e.act, p = e.phase - 1, g = cb.g;
  e.shownHp += (e.hp - e.shownHp) * Math.min(1, step / 260);
  const strode = e.moving; e.moving = false; e.cd = e.cd || {};
  if (e.scripted && !['duel', 'square', 'wattle', 'library', 'burden', 'party', 'thousand', 'rampart', 'veto', 'bargain'].includes(a?.kind)) { e.aim = angTo(e, h); return; }          // (the Black Knight's end is played out, and that of the Shadows of Despair, the Hollow Keeper's, that of Lio's Doubt, the Gloom Colossus's, the Night Herald's, the Hollow Vanguard's and Shadow Lio's, and the Thornwall and the Codex Guardian go home first: bkEndsSo, dsEndsSo, kgEndsSo, twEnds, cdEnds)
  if (a) {
    e.gallops = false; gbAct(e, a, step);
    if (g >= a.end) {
      e.act = null; e.gbLift = 0; e.moving = false; if (!e.up?.startsWith('idle')) e.since = g; e.nextMove = g + (a.rest ?? gbv(B.rest ?? [650, 420], p));
      if (a.again > 0 && !a.pillar) { gbStart(e, a.A, { again: a.again - 1, tele: gbv(a.A.rebound, p) ?? 450, ang: a.kind === 'missiles' ? a.ang + 180 / a.n : undefined }); return; }
      const then = gbv(a.A.then, p), T2 = then && gbAbility(B, then); if (T2 && !(T2.shape === 'summon' && alive().filter(o => o.summoned).length >= (gbv(T2.max, p) ?? 3))) gbStart(e, T2);
    }
    return;
  }
  if (B.opens && !e.opened) { e.opened = true; gbStart(e, gbAbility(B, B.opens)); return; }
  for (const [ph, at, P] of [[2, 0.5, B.phase2], [3, 0.25, B.phase3]]) if (P && e.phase === ph - 1 && e.hp <= e.max * (P.at ?? at)) {
    e.phase = ph; cbLog(`${B.name}: ${P.say}`);
    const A = gbAbility(B, P.open); if (A) { gbStart(e, A); return; }
  }
  const d = apart(e, h), neck = gbNeck(B, angTo(e, h));
  e.aim = B.dirs.length === 1 ? 90 : angTo(e, h);
  const free = g >= (e.still ?? 0) && gbStood(e);
  if (g >= e.nextMove && free && cbFoesSwing()) {
    const ok = B.abilities.filter(A => ((B.phaseOf && B.phaseOf[A.id]) ?? A.phase ?? 1) <= e.phase && (e.cd[A.id] ?? 0) <= g && (!A.flank || Math.max(gbOpen(e, A, 1), gbOpen(e, A, -1)) > 0) && d - (A.shape === 'cone' ? neck : 0) <= (A.near ?? 1e9) && d >= (A.far ?? 0)
      && !(A.shape === 'summon' && alive().filter(o => o.summoned).length >= (gbv(A.max, p) ?? 3)) && A.auto !== false);
    if (ok.length) {
      let r = Math.random() * ok.reduce((s, A) => s + (A.wt ?? 1), 0), pick = ok[0];
      for (const A of ok) { r -= A.wt ?? 1; if (r <= 0) { pick = A; break; } }
      gbStart(e, pick); return;
    }
  }
  if (free && B.gallop && !!e.gallops !== (e.gallops ? d > 50 && d - neck > (B.stop ?? 40) : d > 84)) {      // from afar; up close it stalks (boss.gd: FAR), and it doesn't stand still out of its gallop
    e.gallops = !e.gallops; if (e.gallops) gbSetOff(e); else gbBrake(e, DIR_DEG[B.dirs[e.view]]);
  }
  if (free && B.run && !!e.runs !== d > (e.runs ? 50 : 84)) { e.runs = !e.runs; e.since = g; }          // (one on two legs: without ado)
  if (g < (e.still ?? 0)) { e.moving = true; return; }     // it gathers itself, or brakes: on its spot
  if (!strode && (!free || g < e.stuckAt + 400)) return;
  const mv = B.move || 'chase', sp = (gbv(e.gallops ? B.gallop : e.runs ? B.run : B.speed, p) ?? 0) / 1000 * (g < e.slowUntil ? 0.5 : 1) * step, ang = angTo(e, h), [ux, uy] = uv(ang);
  const caught = gbShut(e, e.x, e.y), test = mv === 'float' ? (x, y) => !inArena(x, y, 8) : (x, y) => caught ? blocked(x, y, 2) : gbShut(e, x, y);     // (wherever it has got to, it can walk out)
  if (mv === 'rooted' || !sp) return;
  let dx = 0, dy = 0;
  if (mv === 'chase') { if (d - neck > (B.stop ?? 40) + (strode ? 0 : 8) || strode && !free) { [dx, dy] = gbWay(e, h); if (B.dirs.length > 1) e.aim = Math.atan2(dy, dx) * 180 / Math.PI; } }       // (8: not to and fro on the line)
  else {                                             // keep (and float): hold a band of distance, drifting round him
    const [lo, hi] = B.keep || [T(3), T(5)];
    if (d < lo) { dx = -ux; dy = -uy; } else if (d > hi) { dx = ux; dy = uy; }
    else { e.orbit = e.orbit || 1; dx = -uy * e.orbit * 0.6; dy = ux * e.orbit * 0.6; if (Math.random() < step / 3000) e.orbit = -e.orbit; }
  }
  if (dx || dy) { const before = [e.x, e.y]; cbClampMove(e, e.x + dx * sp, e.y + dy * sp, test); e.moving = e.x !== before[0] || e.y !== before[1]; if (!e.moving && mv !== 'chase') e.orbit = -(e.orbit || 1); }
  if (e.moving !== strode) { e.since = g; if ((dx || dy) && !e.moving) e.stuckAt = g; }          // (against a column it doesn't tread on and off)
}
// the way to him, or as near to him as it can come: straight, or, round a column, by the corner that makes it shortest (boss.gd: _way)
function gbWay(e, h) {
  const R = BOSSES[e.boss].room || [CB.L + 18, CB.TOP + 22, CB.R - 18, CB.H - 14], at = [e.x, e.y], goal = [Math.max(R[0], Math.min(R[2], h.x)), Math.max(R[1], Math.min(R[3], h.y))];
  const far = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]), to = p => { const d = far(at, p); return d > 2 ? [(p[0] - e.x) / d, (p[1] - e.y) / d] : uv(angTo(e, h)); };
  for (const [px, py, pw, ph] of PILLARS.map(pillarBox)) {
    const x0 = px - 8, y0 = py - ph - 8, x1 = px + pw + 8, y1 = py + 8, round = [[x0 - 2, y0 - 2], [x1 + 2, y0 - 2], [x1 + 2, y1 + 2], [x0 - 2, y1 + 2]];
    if (goal[0] > x0 - 2 && goal[0] < x1 + 2 && goal[1] > y0 - 2 && goal[1] < y1 + 2) goal[1] = goal[1] < (y0 + y1) / 2 ? y0 - 2 : y1 + 2;      // he stands beside it: then above or below it
    const cuts = (a, b) => {                           // the straight way from a to b leads through it, or brushes it (unless it stands against it already)
      const m = a[0] > x0 - 1 && a[0] < x1 + 1 && a[1] > y0 - 1 && a[1] < y1 + 1 ? -0.5 : 1, n = Math.ceil(far(a, b) / 2);
      for (let i = 0; i <= n; i++) { const x = a[0] + (b[0] - a[0]) * i / n, y = a[1] + (b[1] - a[1]) * i / n; if (x > x0 - m && x < x1 + m && y > y0 - m && y < y1 + m) return true; }
      return false;
    };
    if (!cuts(at, goal)) continue;
    let first = goal, least = Infinity;
    round.forEach((c, i) => {
      if (far(at, c) < 1 || gbShut(e, ...c) || cuts(at, c)) return;
      for (const by of [c, round[(i + 1) % 4], round[(i + 3) % 4]]) { const d = far(at, c) + far(c, by) + far(by, goal); if (d < least && !gbShut(e, ...by) && !cuts(by, goal)) { least = d; first = c; } }
    });
    return to(first);
  }
  return to(goal);
}
const gbOff = {};
const GB_STRIKES = ['attack', 'slash', 'gore', 'cleave', 'lash', 'snap', 'slam', 'strike', 'swing', 'stab'];
// a boss's rows can be on a later page of its sheet (their 4th entry: a big boss is split over several images), and
// can change with the fight: <anim>2 / <anim>3 in its phases, <anim>X once its script has played (the
// Hollow Keeper: cracked, flaking, flickering; the helmet split). The rows have the same frames as the plain ones.
const gbStage = (B, e) => B.lava ? mdHalf() ? '2' : '' : e.scripted && B.anims.idleX ? 'X' : e.phase > 1 && B.anims['idle' + e.phase] ? String(e.phase) : '';
const gbRows = (B, e, anim) => B.anims[anim + gbStage(B, e)] || B.anims[anim];
// the view of it that is drawn. A big body comes round through the views between, the short way, one every 83 ms, never in one
// jump; on the edge of two views it keeps the one it has (boss.gd: _face, _turn). spins: it whirls faster than that
function gbView(B, e, deg, spins) {
  const n = B.dirs.length, want = Math.max(0, B.dirs.indexOf(cbBossDeg(B, deg)));
  if (n < 8 || spins || e.view === undefined) return e.view = e.want = want;
  if (Math.abs(angDiff(deg, DIR_DEG[B.dirs[e.want]])) > 28) e.want = want;
  if (e.view !== e.want && gbStood(e) && cb.g - (e.turnedAt ?? -1e9) >= 83) { e.view = (e.view + ((e.want - e.view + n) % n > n / 2 ? n - 1 : 1)) % n; e.turnedAt = cb.g; }
  return e.view;
}
const gbStrikeAnim = B => B.strikeAnim !== undefined ? B.strikeAnim : (B.strikeAnim = GB_STRIKES.find(k => B.anims[k]) || null);
function gbDraw(ctx, e) {
  const B = BOSSES[e.boss], g = cb.g, a = e.act, c = B.cell, fixed = B.sea || B.mire || B.crowd || B.square || B.duel && cb.duel?.gone > 0.5 || B.desert && SS_SUNK.includes(a?.st) || B.rampart && nhHigh(e);          // (he who flies over a wall, she on her rock and the Wyrm in its hole, he whom they carry through black water, she who stands in smoke, he whom the blizzard has nearly taken, and it that is stuck in the sand: no shadow, no jolt, no glow)
  const off = gbOff[c] || (gbOff[c] = Object.assign(document.createElement('canvas'), { width: c, height: c }));
  const frozen = g < e.frozenUntil || g < e.statueUntil, t = frozen ? e.freezeAt : g;
  const hurtAt = e.hits.length ? e.hits[e.hits.length - 1] : -1e9;
  if (!a && hurtAt > e.hurtShownAt + 600) e.hurtShownAt = hurtAt;
  const MOVE = B.anims.walk ? 'walk' : B.anims.run ? 'run' : 'idle', DASH = B.anims.run ? 'run' : MOVE;
  // a strike's own wind-up drawings (<strike>_windup), where it has them, fill the telegraph up to the strike's first drawing
  // (as many of them as there is time for, each up for a twelfth of a second: up to the last)
  const windup = (strike, now, all) => {
    const w = B.anims[strike + '_windup']; if (!w) return false;
    const n = Math.max(1, Math.min(w[1], Math.floor(all / 75))), i = Math.max(0, Math.min(n - 1, Math.floor(now / Math.max(1, all) * n)));
    anim = strike + '_windup'; hold = true; f = w[1] - 1 - Math.floor((n - 1 - i) * w[1] / n); first = !i; return true;
  };
  const beat = k => Math.floor(Math.max(0, t - (e.since ?? 0)) / B.anims[k][2]);       // a rest, or a gait, begins with its first drawing
  let anim = 'idle', f = beat('idle'), push = 0, wob = 0, deg = e.aim, hold = false, first = false, spins = false;
  if (a && a.kind === 'glass') { [anim, f] = glPose(e, a, t); hold = true; }
  else if (a && a.kind === 'bed') { [anim, f] = bdPose(e, a, t); hold = true; }
  else if (a && a.kind === 'trek') { [anim, f] = lcPose(e, a, t); hold = true; }
  else if (a && a.kind === 'song') { [anim, f] = sgPose(e, a, t); hold = true; }
  else if (a && a.kind === 'mire') { [anim, f] = bwPose(e, a, t); hold = true; }
  else if (a && a.kind === 'drift') { [anim, f] = avPose(e, a, t); hold = true; }
  else if (a && a.kind === 'watch') { [anim, f] = iwPose(e, a, t); hold = true; }
  else if (a && a.kind === 'duel') { [anim, f] = bkPose(e, a, t); hold = true; }
  else if (a && a.kind === 'dunes') { [anim, f] = ssPose(e, a, t); hold = true; }
  else if (a && a.kind === 'forge') { [anim, f] = cgPose(e, a, t); hold = true; }
  else if (a && a.kind === 'lava') { [anim, f] = mdPose(e, a, t); hold = true; }
  else if (a && a.kind === 'council') { [anim, f] = lnPose(e, a, t); hold = true; }
  else if (a && a.kind === 'crowd') { [anim, f] = vgPose(e, a, t); hold = true; }
  else if (a && a.kind === 'square') { [anim, f] = dsPose(e, a, t); hold = true; }
  else if (a && a.kind === 'library') { [anim, f] = cdPose(e, a, t); hold = true; }
  else if (B.burden) { [anim, f] = kgPose(e, a, t); hold = true; }                    // (and as he rests, too: with his helm, or without it)
  else if (B.party) { [anim, f] = ldPose(e, a, t); hold = true; }                     // (and he as big as he is just then)
  else if (B.thousand) { [anim, f] = gcPose(e, a, t); hold = true; }
  else if (B.rampart) { [anim, f] = nhPose(e, a, t); hold = true; }
  else if (B.veto) { [anim, f] = hvPose(e, a, t); hold = true; }                      // (and whoever has the floor just then)
  else if (B.bargain) { [anim, f] = slPose(e, a, t); hold = true; }
  else if (a && a.kind === 'cleaves') { [anim, f] = sePose(e, a, t); hold = true; }
  else if (a && a.kind === 'quake') { [anim, f] = sqPose(a, t); hold = true; }
  else if (B.wattle) { [anim, f] = twPose(e, a, t); hold = true; }                    // (it walks to the side, too, and backwards, and as it rests)
  else if (a) {
    const A = a.A, name = A.anim && B.anims[A.anim] ? A.anim : ['cone', 'ring', 'pull'].includes(a.kind) && !A.push ? gbStrikeAnim(B) : null;
    const S = B.anims[gbStrikeAnim(B)], lands = a.kind === 'leap' ? a.hit : A.skid ? a.hit + A.ms : Infinity;
    if (B.bound && (t >= lands || a.kind === 'leap' && t >= a.hit - a.air)) {   // in its strike's drawings: up to the middle one in the air, the rest as it lands, or brakes
      anim = gbStrikeAnim(B); hold = true; deg = a.kind === 'leap' ? angTo({ x: a.fx, y: a.fy }, a) : a.ang;
      f = t < lands ? [0, 1, 1, 2][Math.floor((1 - (a.hit - t) / a.air) * 4)] : Math.min(S[1] - 1, Math.floor(S[1] / 2) + Math.floor((t - lands) / S[2]));
    }
    else if ((a.kind === 'charge' && (t >= a.hit && !a.stopped || a.running || a.loop && e.moving)) || (a.kind === 'leap' && t >= a.hit - a.air && t < a.hit)) {
      anim = DASH; f = B.bound || B.run ? beat(DASH) : Math.floor(t / 55);
      if (a.kind === 'charge' && B.anims[name + '_windup']) { anim = name; hold = true; f = Math.floor(A.skid ? (t - a.hit) / B.anims[name][2] : (t - a.hit) / a.ms * (B.anims[name][1] - 1)); }       // (in its last drawing it brakes)
      deg = a.kind === 'leap' ? angTo({ x: a.fx, y: a.fy }, a) : a.running ? a.way : a.ang;
      const k = a.kind === 'leap' ? 1 - (a.hit - t) / a.air : a.kind === 'charge' && !a.loop ? (t - a.hit) / a.ms : -1;
      if (B.bound && k >= 0) { hold = true; f = B.bound[Math.min(B.bound.length - 1, Math.floor(k * B.bound.length))]; if (f.length) [anim, f] = f; }
    }
    else if (a.dazed && B.anims.daze) { anim = 'daze'; f = Math.floor((t - a.hit - a.ms) / B.anims.daze[2]); deg = a.ang; }
    else if (a.dazed) { wob = Math.round(Math.sin(t / 70) * 2); f = 0; }
    else if (name) {                                 // wind up over the telegraph to its strike frame, then play out
      const n = B.anims[name][1], hf = Math.min(n - 1, A.hitFrame ?? Math.floor(n / 2)), ms = B.anims[name][2], own = B.anims[name + '_windup'], go = a.hit - hf * ms;
      anim = name; hold = true;
      // the next swing of a combo: the last one lands first, where it was aimed (two drawings), and only then does it wind up again
      const thru = a.was === undefined || !own ? 0 : go - a.g0 < 3 * ms ? go - a.g0 : 2 * ms;
      if (t < a.g0 + thru) { f = Math.min(n - 1, hf + Math.min(1, Math.floor((t - a.g0) / ms))); deg = a.was; }
      else if (a.kind === 'guard') { f = Math.floor((t - a.g0) / ms); if (f > 1) f = 2 + (f - 2) % (n - 2); }       // raised, it holds it, breathing
      else if (own && t < go) windup(name, t - a.g0 - thru, go - a.g0 - thru);
      else if (own) f = Math.min(n - 1, Math.floor((t - go) / ms));
      else f = t < a.hit ? Math.min(hf - 1, Math.floor((t - a.g0) / Math.max(1, (a.hit - a.g0) / Math.max(1, hf)))) : Math.min(n - 1, hf + Math.floor((t - a.hit) / ms));
      if (f < 0) f = 0;
    } else if (a.kind === 'leap' && t < a.hit && windup(gbStrikeAnim(B), t - a.g0, a.hit - a.air - a.g0)) { /* it crouches */ }
    else if (t < a.hit) { wob = Math.round(Math.sin(t / 30) * Math.min(1, (t - a.g0) / (a.hit - a.g0)) * 2); push = -3 * Math.min(1, (t - a.g0) / 300); }
    else push = Math.max(0, 6 - (t - a.hit) / 40);
    if (A.roam && t >= a.hit) {                      // round to its left, a view with each drawing; then it stands there, dizzy
      const over = t - a.end + (A.after ?? 450), i = Math.floor((t - a.hit) / B.anims[name][2]);
      spins = over < 0; hold = false; push = 0;
      if (spins) { anim = name; f = i; deg = (a.spun ??= DIR_DEG[B.dirs[e.view ?? 0]]) - 45 * i; if (A.flings && a.flung !== i) { a.flung = i; seCut(e, deg, false, 1); } }
      else { anim = 'daze'; f = Math.floor(over / B.anims.daze[2]); }
    }
    if (a.kind === 'charge' && t < a.hit && !a.running && !a.loop) {         // lowers itself, paws, leans back: then goes
      const from = a.flank ? a.hit - A.lockMs : a.g0, sa = gbStrikeAnim(B);         // (after its half circle: from where it stops)
      push = -4 * Math.max(0, Math.min(1, (t - from) / 300)); deg = a.ang;
      if (sa && !A.anim) {
        if (windup(sa, Math.max(0, t - from), Math.min(660, a.hit - from))) push = 0;                       // (it is drawn: its paws stay where they are)
        else { anim = sa; hold = true; f = Math.max(0, Math.min(1, Math.floor((t - from) / 260))); wob = t > a.hit - 300 ? Math.round(Math.sin(t / 25)) : 0; }
      } else if (B.anims[A.anim + '_windup']) push = 0;
    }
  } else {
    if (e.moving) { anim = e.gallops || e.runs ? DASH : MOVE; f = beat(anim); }
    if (t - e.hurtShownAt < 160 && !fixed && !B.council) push = -2 * (1 - (t - e.hurtShownAt) / 160);
  }
  // it gathers itself before its gallop as at the start of a threat; it brakes out of it as at the end of its bite, and goes on in
  // the next drawing of whatever it began with that (hound.gd: _frame)
  const since = g - (e.slid?.at ?? -1e9), brakes = a ? a.brakes && first && since < 400 : since < 166;
  if (g < (e.offAt ?? 0) && anim === DASH) { anim = gbStrikeAnim(B) + '_windup'; f = 0; hold = true; }
  else if (brakes) { f = a || since < 83 ? 4 : 5; anim = gbStrikeAnim(B); hold = true; }
  const bob = B.move === 'float' ? Math.round(Math.sin(t / 420) * 2) - (B.hover ?? 6) : (anim === 'idle' && B.anims.idle[1] === 1 && !a ? Math.floor(t / 650) % 2 : 0);
  const R = gbRows(B, e, anim), [row0, n] = R, d = gbView(B, e, deg, spins), col = hold ? Math.min(f, n - 1) : f % n;
  if (e.up !== anim + d + '.' + col) { e.up = anim + d + '.' + col; e.upFor = g - (e.upAt ?? -1e9); e.upAt = g; }
  const slide = brakes ? Math.max(0, 1 - since / 170) ** 2 : 0, led = brakes ? beastShadow(B, DIR_DEG[B.dirs[d]], anim, col).slice(2) : [0, 0];       // its body is where it is, its paws where they will be
  const back = brakes ? [Math.round(e.slid.x * slide) + led[0], Math.round(e.slid.y * slide) + led[1]] : [0, 0];
  const [pux, puy] = uv(deg), ox = Math.round(pux * push) + wob - back[0], oy = Math.round(puy * push * 0.6) + bob - (e.gbLift || 0) - back[1];
  if (e.away || avElse(e) || B.thousand && gcElse(e) || B.rampart && nhElse()) return;                   // (only his reflection is to be seen: glPool; or the Avalanche Troll, rolled up or on his belly: avHim, avFloor; or the Gloom Colossus lies there in a thousand pieces: gcSun; or the Night Herald is beyond the wall: nhFloor)
  const oc = off.getContext('2d');
  oc.clearRect(0, 0, c, c); oc.globalCompositeOperation = 'source-over';
  if (B.burden) { kgSees(oc, R[3] || B.sheet, col * c, (row0 + d) * c, c, c, 0, 0, [Math.round(e.x - B.ax) + ox, Math.round(e.y - B.ay) + oy]); bkFades(oc, c, kgOf().gone); }
  else blit(oc, R[3] || B.sheet, col * c, (anim === 'spew' ? cb.lava.side : row0 + d) * c, c, c, 0, 0);               // (while its lava goes round, the Drake is seen from 24 sides)
  const tint = g < e.flashUntil ? ['#ffffff', VFX_TONE.hitFlash] : B.mire || B.thousand ? null : g < e.statueUntil ? ['#d8f2ff', 0.75] : frozen ? ['#a8ecff', 0.6]
    : e.static && g < e.staticUntil ? ['#c684ff', e.static >= 5 && Math.floor(g / 80) % 2 ? 0.55 : 0.08 * e.static] : g < e.dazzleUntil ? ['#ffd45a', 0.3] : e.venom ? ['#70b434', Math.min(0.5, 0.1 * e.venom)]
    : e.burn ? ['#f05a1c', Math.min(0.5, 0.06 * e.burn)] : e.chill ? ['#a8ecff', 0.15 * e.chill] : null;           // (the Bog Wyrm's own colour says whether its mud is dry)
  if (tint) { oc.globalCompositeOperation = 'source-atop'; oc.globalAlpha = (B.watch || B.duel || B.desert || B.forge || B.lava || B.council || B.crowd || B.square || B.wattle || B.library || B.burden || B.party || B.rampart || B.veto || B.bargain) && tint[0] !== '#ffffff' ? Math.min(tint[1], B.duel || B.forge || B.lava || B.council || B.crowd || B.square || B.wattle || B.library || B.burden || B.party || B.rampart || B.veto || B.bargain ? 0.08 : 0.2) : tint[1]; oc.fillStyle = tint[0]; if (B.thousand) gcFlash(oc, B); else oc.fillRect(0, 0, c, c); oc.globalAlpha = 1; }          // (poison made the Ice Warden all green, and the Knight's own light the black armour brown, and the Golem's black iron)
  if (B.duel) bkFades(oc, c);
  const sw = B.shadowW ?? Math.round(c * 0.17), [sx, sy, dx = 0, dy = 0] = B.council ? [31, 13] : B.party ? LD_SHADE[cb.party?.size ?? 0] : B.lava ? mdShade(e, DIR_DEG[B.dirs[d]]) : B.shadowL ? beastShadow(B, DIR_DEG[B.dirs[d]], anim, col) : [sw, sw * 0.3];
  let vis = 1;
  if (a && a.A.burrow) {                             // Burrow: sinks out of sight, a ripple runs to the circle, bursts up there
    const sink = a.hit - a.air;
    vis = t < sink ? Math.max(0, Math.min(1, (sink - t) / 300)) : t < a.hit ? 0 : Math.min(1, (t - a.hit) / 160);
    if (t > sink - 300 && t < a.hit + 200) for (let i = 0; i < 6; i++) {
      const s2 = (t / 140 + i / 6) % 1, an = i * 1.05;
      ctx.fillStyle = `rgba(90,74,58,${(0.8 * (1 - s2)).toFixed(2)})`;
      ctx.fillRect(Math.round(e.x + Math.cos(an) * (6 + s2 * 14)), Math.round(e.y + Math.sin(an) * (3 + s2 * 6)), 3, 2);
    }
    if (!vis) return;
  }
  ctx.globalAlpha = vis;
  ctx.fillStyle = 'rgba(12,21,41,0.35)';
  const down = Math.round(e.gbDown || 0);             // so far he has sunk into the floor
  if (!down && !fixed) { ctx.beginPath(); ctx.ellipse(Math.round(e.x) - back[0] + dx, Math.round(e.y) + 1 - back[1] + dy, Math.max(4, sx - (e.gbLift || 0) / 3), Math.max(2, sy - (e.gbLift || 0) / 10), 0, 0, Math.PI * 2); ctx.fill(); }
  if (down) { const n = Math.max(1, B.ay + 1 - down); ctx.drawImage(off, 0, 0, c, n, Math.round(e.x - B.ax), Math.round(e.y - B.ay) + down, c, n); return; }
  ctx.drawImage(off, Math.round(e.x - B.ax) + ox, Math.round(e.y - B.ay) + oy);
  ctx.globalAlpha = 1;
  if (vis < 1) return;
  cbShows(ctx, off, Math.round(e.x - B.ax) + ox, Math.round(e.y - B.ay) + oy, B.winter || B.duel ? '#ffa030' : '#ffe9a8');       // (on all that snow, a deeper gold)
  if (!fixed && !B.winter && !B.watch && !B.duel && !B.desert && !B.forge && !B.lava && !B.council && !B.wattle && !B.library && !B.burden && !B.party && !B.thousand && !B.rampart && !B.veto && !B.bargain && (e.phase >= 2 || (a && !a.dazed && t < a.hit))) {     // its eyes and edges burn brighter as it winds up, and in phase 2
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = e.phase === 2 ? 0.18 + 0.1 * Math.sin(g / 90) : 0.12;
    ctx.drawImage(off, Math.round(e.x - B.ax) + ox, Math.round(e.y - B.ay) + oy); ctx.restore();
  }
  if (e.guardUntil > g && !B.anims.guard) {          // the guard, where it isn't drawn: a pale shield arc on the side it faces
    const c0 = e.aim * Math.PI / 180; ctx.save(); ctx.strokeStyle = '#d8f2ff'; ctx.globalAlpha = 0.5 + 0.3 * Math.sin(g / 80); ctx.lineWidth = 2;
    ctx.beginPath(); ctx.ellipse(e.x, e.y - 12, sw + 8, (sw + 8) * 0.7, 0, c0 - 1.2, c0 + 1.2); ctx.stroke(); ctx.restore();
  }
  if (a && a.dazed) for (let i = 0; i < 3; i++) {
    const s = t / 260 + i * 2.1, x = e.x + Math.cos(s) * 9, y = e.y - B.ay + (B.top ?? 20) + (anim === 'daze' ? 18 : 0) + Math.sin(s) * 3;
    ctx.fillStyle = '#ffd45a'; ctx.fillRect(Math.round(x), Math.round(y), 1, 1); ctx.fillRect(Math.round(x) - 1, Math.round(y), 3, 1); ctx.fillRect(Math.round(x), Math.round(y) - 1, 1, 3);
  }
  if (B.desert || B.forge || B.lava || B.council || B.crowd || B.square || B.wattle || B.library || B.burden || B.party || B.thousand || B.rampart || B.veto || B.bargain) return;      // (the wind does that: ssFloor; and the embers rise everywhere: cgAir)
  const mote = GB_MOTE[B.motes || 'smoke'], H = B.ay - (B.top ?? 20);
  for (let i = 0; i < (e.phase === 2 ? 10 : 5); i++) {     // its element drifting off it
    const s = (g / 1300 + i / 10) % 1, x = e.x + Math.sin(i * 2.7 + g / 450) * sw * 0.8, y = e.y - H * (0.3 + 0.6 * hash01(i)) - s * 18 + oy;
    ctx.fillStyle = `rgba(${mote[i % 2]},${(0.7 * (1 - s)).toFixed(2)})`; ctx.fillRect(Math.round(x), Math.round(y), 2, 2);
  }
}
// what the generic boss's attacks show before they land (the cone, line and ring shapes are drawn by cbBossTelegraph)
function gbTele(ctx, e, a, f) {
  if (a.running) {                                    // still running round him: its aim follows him, dotted
    const h = cb.hero, d = apart(e, h); ctx.fillStyle = '#e0503a';
    for (let i = 0; i < d; i++) if (i % 6 < 3) ctx.fillRect(Math.round(e.x + (h.x - e.x) * i / d), Math.round(e.y + (h.y - e.y) * i / d), 1, 1);
    return true;
  }
  if (a.kind === 'charge' && a.loop) {
    ctx.lineWidth = a.w * 2; ctx.globalAlpha = 0.25; ctx.beginPath(); ctx.ellipse(a.cx, a.cy, a.R, a.R * 0.8, 0, 0, Math.PI * 2); ctx.stroke();
    ctx.globalAlpha = 0.55; ctx.beginPath(); ctx.ellipse(a.cx, a.cy, a.R, a.R * 0.8, 0, a.a0 * Math.PI / 180, (a.a0 + a.dir * 360 * f) * Math.PI / 180, a.dir < 0); ctx.stroke();
    ctx.globalAlpha = 1; ctx.lineWidth = 1; return true;
  }
  if (a.kind === 'glass') { glTele(ctx, e, a); return true; }
  if (a.kind === 'cleaves') { seTele(ctx, e, a); return true; }
  if (a.kind === 'quake') { if (a.last?.landed != null && cb.g - a.last.landed < 60) a.last.draw(ctx); if (a.mark && a.mark !== a.last) a.mark.draw(ctx); return true; }
  if (a.kind === 'bed') { bdTele(ctx, e, a); return true; }
  if (['trek', 'song', 'mire', 'drift', 'watch', 'duel', 'dunes', 'forge', 'lava', 'council', 'crowd', 'square', 'wattle', 'library', 'burden', 'party', 'thousand', 'rampart', 'veto', 'bargain'].includes(a.kind)) return true;          // (its lanes are on the floor: lcFloor; her rings on the water: sgWater; the Wyrm's on the marsh: bwFloor; the Troll's on the snow: avFloor; the Warden's on the ice: iwFloor; the Black Knight's in his circle: bkFloor; the Scorpion's on the sand: ssFloor; the Golem's in its hall: cgFloor; the Drake's on its rock: mdFloor; the Echo's in the council hall: lnFloor; the Vanguard's in the street: vgFloor; those of the Shadows of Despair on the square: dsFloor; the Thornwall's on its road: twFloor; the Codex Guardian's in its library: cdFloor; and the Hollow Keeper's on his field: kgFloor)
  if (a.kind === 'missiles') {
    for (let i = 0; i < a.n; i++) {
      ctx.save(); ctx.translate(a.x, a.y); ctx.rotate((a.ang + (a.A.radial ? i * 360 / a.n : (i - (a.n - 1) / 2) * (a.A.spread ?? 18))) * Math.PI / 180);
      const w = gbBroad(a.A); if (w < 12) { ctx.globalAlpha = 0.4 + 0.6 * f; ctx.beginPath(); ctx.moveTo(8, 0.5); ctx.lineTo(8 + a.len * f, 0.5); ctx.stroke(); } else { ctx.globalAlpha = 0.75; ctx.strokeRect(8, 0.5 - w, a.len, 2 * w - 1); ctx.fillRect(8, -w, a.len * f, 2 * w); } ctx.restore();
    }
    return true;
  }
  if (a.kind === 'wave') {                           // it gathers: a ring pulsing round it, the wave about to roll
    const r = 10 + 8 * f; ctx.strokeStyle = '#e0503a'; ctx.beginPath(); ctx.ellipse(a.x, a.y, r, r * 0.62, 0, 0, Math.PI * 2); ctx.stroke();
    ctx.setLineDash([3, 3]); ctx.beginPath(); ctx.ellipse(a.x, a.y, a.A.r, a.A.r * 0.62, 0, 0, Math.PI * 2); ctx.stroke(); ctx.setLineDash([]);
    return true;
  }
  if (a.kind === 'ring' && a.r0) { gbBandTele(ctx, a.x, a.y, a.r0, a.r, f); return true; }
  return ['circles', 'lines', 'summon', 'beam', 'wall', 'mark', 'guard', 'orbit', 'safe', 'ripple'].includes(a.kind);
}
function gbBandTele(ctx, x, y, r0, r1, f) {
  ctx.strokeStyle = '#e0503a'; ctx.beginPath(); ctx.ellipse(x, y, r1, r1 * 0.62, 0, 0, Math.PI * 2); ctx.stroke();
  ctx.setLineDash([2, 2]); ctx.strokeStyle = '#fff6d8'; ctx.beginPath(); ctx.ellipse(x, y, r0, r0 * 0.62, 0, 0, Math.PI * 2); ctx.stroke(); ctx.setLineDash([]);
  const rr = r0 + (r1 - r0) * f; ctx.fillStyle = 'rgba(224,80,58,0.3)';
  ctx.beginPath(); ctx.ellipse(x, y, rr, rr * 0.62, 0, 0, Math.PI * 2); ctx.ellipse(x, y, r0, r0 * 0.62, 0, 0, Math.PI * 2, true); ctx.fill('evenodd');
}
// ---- the Shade Sentinel's cleaves: one after another, each a step nearer and from the other side, and the last comes straight down: the
// ground splits, and the shadow bursts out of it. Its whirlwind throws the same shadow all round it (sentinel.gd: the same measures)
const SE_PIC = { cut: 'enemies/sentinel-cut.png', rift: 'enemies/sentinel-rift.png' };
const SE_CHAIN = [['cleave', 'back', 'cleave', 'chop'], ['cleave', 'back', 'cleave', 'back', 'cleave', 'chop']];
const SE = { reach: 66, half: 75, due: [900, 700], next: [415, 332], step: 28, close: 22, lift: [900, 747], aims: 0.42, broad: 21, from: 24, far: 176, runs: 28, stuck: [800, 300], tooth: 20 };       // px over the ground, degrees, ms
const seFar = (x, y, x1, y1) => Math.hypot(x1 - x, (y1 - y) / LC_LEAN), seWay = deg => { const [x, y] = uv(deg); return [x, y * LC_LEAN]; };
const seSees = (e, h) => glDir(Math.atan2((h.y - e.y) / LC_LEAN, h.x - e.x) * 180 / Math.PI) * 45;
const seFan = (x, y, r, deg, half) => avMark([x - r, y - r * LC_LEAN, x + r, y + r * LC_LEAN], (px, py) => { const d = seFar(x, y, px, py); return d <= r && (d <= 12 || Math.abs(angDiff(Math.atan2((py - y) / LC_LEAN, px - x) * 180 / Math.PI, deg)) <= half); }, (px, py, k) => seFar(x, y, px, py) <= r * k);
const seOff = (x, y, ux, uy, px, py) => { const gx = px - x, gy = (py - y) / LC_LEAN, l = Math.hypot(ux, uy / LC_LEAN), cx = ux / l, cy = uy / LC_LEAN / l; return [gx * cx + gy * cy, Math.abs(gx * cy - gy * cx)]; };           // how far along that way, and how far beside it
function seStart(e, A) {
  const p = e.phase - 1; e.act = { kind: 'cleaves', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true, n: -1, swings: SE_CHAIN[p], way: null, st: 'swing' };
  seNext(e, e.act, SE.due[p]);
}
function seNext(e, a, due) {                          // the next one: he turns a little, at most, and will be a step nearer
  const h = cb.hero, to = seSees(e, h), p = e.phase - 1; a.n++; a.was = a.way ?? to; a.way = a.way === null ? to : (a.way + bdHeld(angDiff(to, a.way), -45, 45) + 360) % 360; a.g0 = cb.g; a.due = due; a.hit = a.g0 + due;
  a.start = [e.x, e.y]; a.goal = [e.x, e.y]; e.since = cb.g; if (a.swings[a.n] === 'chop') { a.st = 'lifts'; a.due = SE.lift[p]; a.hit = a.g0 + a.due; a.mark = null; return; }
  const [ux, uy] = seWay(a.way); for (let i = Math.min(SE.step, seFar(e.x, e.y, h.x, h.y) - SE.close); i > 0; i--) { const x = a.goal[0] + ux, y = a.goal[1] + uy; if (gbShut(e, x, y)) break; a.goal = [x, y]; }
  a.mark = seFan(a.goal[0], a.goal[1] - 2, SE.reach, a.way, SE.half);
}
function seOn(e, a) {                                 // one step of it (gbAct)
  const ms = cb.g - a.g0, p = e.phase - 1, h = cb.hero; a.hit = a.st === 'stuck' ? Infinity : a.g0 + a.due; e.aim = ms < 160 && a.n ? a.was : a.way;
  if (a.st === 'stuck') { if (ms >= SE.stuck[p]) { a.end = cb.g; a.rest = gbv(BOSSES[e.boss].rest, p); } return; }
  if (a.st === 'lifts') {                             // it follows him as the blade goes up, then stands
    if (!a.mark && ms >= a.due * SE.aims) {
      const to = Math.atan2((h.y - e.y) / LC_LEAN, h.x - e.x) * 180 / Math.PI; a.lane = to; a.way = glDir(to) * 45; const [ux, uy] = seWay(to); let far = SE.from; while (far < SE.far && inArena(e.x + ux * (far + 4), e.y + uy * (far + 4), -4)) far += 4; a.far = far;
      a.mark = avMark([e.x - far - 24, e.y - far - 24, e.x + far + 24, e.y + far + 24], (x, y) => { const [s, off] = seOff(e.x, e.y, ux, uy, x, y); return s >= 4 && s <= far && off <= SE.broad; }, (x, y, k) => seOff(e.x, e.y, ux, uy, x, y)[0] <= far * k);
      a.laid = ms;
    }
    if (a.mark) a.mark.fill = (ms - a.laid) / (a.due - a.laid);
    if (ms < a.due) return;
    a.mark.landed = cb.g; a.last = a.mark; seRift(e, a); a.st = 'stuck'; a.g0 = cb.g; e.since = cb.g; cb.shake = { from: cb.real, ms: 320, amp: 5 }; return;
  }
  const k = bdHeld((ms - a.due + 200) / 170, 0, 1); e.x = a.start[0] + (a.goal[0] - a.start[0]) * k; e.y = a.start[1] + (a.goal[1] - a.start[1]) * k; if (k > 0 && !a.trod) { a.trod = true; if (a.goal[0] !== a.start[0] || a.goal[1] !== a.start[1]) cbImpact('step-dust', e.x, e.y + 4); }
  a.mark.fill = ms / a.due; if (ms < a.due) return;
  a.trod = false; a.mark.landed = cb.g; a.last = a.mark; seCut(e, a.way, a.swings[a.n] === 'back'); cb.shake = { from: cb.real, ms: 130, amp: 2 };
  const holds = a.mark.holds; ssHarms('swing', a.A.name, a.A.dmg, holds, e.x, e.y, e, { swing: [16, 0] }); seNext(e, a, SE.next[p]);
}
function sePose(e, a, t) {
  const ms = Math.max(0, t - a.g0), on = q => Math.floor(q / 83);
  if (a.st === 'stuck') return ['chop', Math.min(5, 3 + on(ms))];
  if (!a.n) { const up = a.due - 249; return ms < up ? ['cleave_windup', Math.min(3, Math.floor(ms / up * 4))] : ['cleave', Math.min(2, on(ms - up))]; }
  if (ms < 166) return [a.swings[a.n - 1], 3 + on(ms)];
  if (a.st === 'lifts') { const up = a.due - 415; return ms < 166 + up ? ['chop_windup', Math.min(3, Math.floor((ms - 166) / up * 4))] : ['chop', Math.min(2, on(ms - 166 - up))]; }
  return [a.swings[a.n], Math.min(2, 5 - Math.round(a.due / 83) + on(ms - 166))];
}
function seTele(ctx, e, a) {
  if (a.last?.landed != null && cb.g - a.last.landed < 60) a.last.draw(ctx); if (a.mark && a.mark !== a.last) a.mark.draw(ctx);
  if (a.st === 'lifts' && !a.mark && cb.g - a.g0 > 166) { const h = cb.hero, d = Math.hypot(h.x - e.x, h.y - e.y) || 1; ctx.fillStyle = LC_RED; for (let i = 16; i < SE.far && inArena(e.x + (h.x - e.x) * i / d, e.y + (h.y - e.y) * i / d, -4); i++) if (i % 6 < 3) ctx.fillRect(Math.round(e.x + (h.x - e.x) * i / d), Math.round(e.y + (h.y - e.y) * i / d), 1, 1); }
}
function seCut(e, deg, back, first = 0) {             // the shadow that flies off his blade
  const g0 = cb.g, x = Math.round(e.x), y = Math.round(e.y), far = uv(deg)[1] < -0.3; bdAdd({ until: g0 + 72 * (4 - first), sortY: () => y + (far ? -1 : 30), draw: ctx => blit(ctx, SE_PIC.cut, Math.min(3, first + Math.floor((cb.g - g0) / 72)) * 152, ((back ? 8 : 0) + glDir(deg)) * 108, 152, 108, x - 76, y - 60) });
}
function seBurst(x, y, late, kind) {                  // the ground bursts, and his shadow comes up out of it
  const g0 = cb.g + late; bdAdd({ until: g0 + 7 * 83, sortY: () => y - 5, draw: ctx => { const f = Math.floor((cb.g - g0) / 83); if (f >= 0 && f < 7) blit(ctx, SE_PIC.rift, f * 72, kind * 76, 72, 76, Math.round(x) - 36, Math.round(y) - 58); } });
}
// his quake: the ground bursts at his feet, then ring after ring, each round the last
const SQ = { rings: [58, 96, 134, 172], n: [3, 4], due: [770, 640], next: [500, 428] };
function sqStart(e, A) { const p = e.phase - 1; e.act = { kind: 'quake', A, g0: cb.g, first: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true, n: 0 }; sqNext(e, e.act, SQ.due[p]); }
function sqNext(e, a, due) {
  const r1 = SQ.rings[a.n], r0 = a.n ? SQ.rings[a.n - 1] : 0, x = a.x, y = a.y; a.g0 = cb.g; a.due = due; a.hit = cb.g + due;
  a.mark = avMark([x - r1, y - r1 * LC_LEAN, x + r1, y + r1 * LC_LEAN], (px, py) => { const d = seFar(x, y, px, py); return d <= r1 && d >= r0; }, (px, py, k) => seFar(x, y, px, py) <= r0 + (r1 - r0) * k);
}
function sqOn(e, a) {
  const ms = cb.g - a.g0, p = e.phase - 1; a.hit = a.mark ? a.g0 + a.due : Infinity; if (!a.mark) { if (ms >= 300) a.end = cb.g; return; }
  a.mark.fill = ms / a.due; if (ms < a.due) return;
  a.mark.landed = cb.g; a.last = a.mark; cb.shake = { from: cb.real, ms: 260, amp: 4 };
  const r1 = SQ.rings[a.n], r = a.n ? (r1 + SQ.rings[a.n - 1]) / 2 : r1 * 0.72, n = Math.round(Math.PI * 2 * r * 0.8 / 34); for (let i = 0; i < n; i++) { const [ux, uy] = uv((i + a.n * 0.5) / n * 360); seBurst(a.x + ux * r, a.y + uy * r * LC_LEAN, Math.random() * 60, i % 3); }
  ssHarms('swing', a.A.name, a.A.dmg, a.mark.holds, a.x, a.y, e, { swing: [16, 0] }); if (++a.n >= SQ.n[p]) { a.mark = null; a.g0 = cb.g; } else sqNext(e, a, SQ.next[p]);
}
function sqPose(a, t) { const ms = t - a.g0; return a.n ? ['bash', a.n > 1 || ms >= 166 ? 5 : ms < 83 ? 3 : 4] : a.due - ms > 249 ? ['bash_windup', Math.min(3, Math.floor(ms / (a.due - 249) * 4))] : ['bash', Math.min(2, Math.floor((ms - a.due + 249) / 83))]; }
function seRift(e, a) {                               // the ground splits, away from him, piece by piece
  const [ux, uy] = seWay(a.lane), l = Math.hypot(ux, uy / LC_LEAN), g0 = cb.g, x0 = e.x, y0 = e.y; let done = false, i = 0;
  for (let s = SE.from; s < a.far; s += SE.tooth, i++) {
    const side = i % 2 ? 6 : -6, x = x0 + ux / l * s - uy / LC_LEAN / l * side, y = y0 + uy / l * s + ux / l * LC_LEAN * side, at = i * SE.runs, kind = i % 3, s0 = s; let up = false;
    const holds = (px, py) => { const [q, off] = seOff(x0, y0, ux, uy, px, py); return off <= SE.broad && q >= s0 - SE.tooth * (s0 === SE.from ? 1.5 : 0.75) && q <= s0 + SE.tooth * 0.75; };
    bdAdd({ until: g0 + at + 7 * 83, sortY: () => y - 5, update: () => {
      const ms = cb.g - g0 - at; if (done || ms < 0 || ms > 270) return; if (up && !holds(cb.hero.x, cb.hero.y)) return; up = true; if (ssHarms('rift', a.A.name, a.A.rift, holds, x, y, e, { rift: [30, 12] })) done = true;
    }, draw: ctx => { const f = Math.floor((cb.g - g0 - at) / 83); if (f >= 0 && f < 7) blit(ctx, SE_PIC.rift, f * 72, kind * 76, 72, 76, Math.round(x) - 36, Math.round(y) - 58); } });
  }
}

// ---- generic boss: variants. Every ability has a mechanical signature (its shape and the variants it uses: gbSig), and no two
// abilities in the game share one (gbCheckSigs). The variants:
//   cone      combo (n swings, alternating sides), lunge (steps in as it strikes), thrust (long and narrow)
//   ring      donut (safe close in), double (a wider ring after it)
//   missiles  bounce (off the walls), boomerang (out and back), split (bursts at the end), home (turns after Lio),
//             radial (all round it), spiral (a stream turning round it), trail (leaves puddles)
//   lines     cross (four from it), seq (one after another, each at Lio), edge (wall to wall through Lio, both ways)
//   circles   at: lio | rain | around | walk (a chain from it to Lio), follow (one circle tracks Lio, then lands),
//             grid (a checkerboard over the arena, then its other half), linger (the burst leaves a puddle)
//   charge    daze (into a column), bounces (charges again at Lio), trail
//   leap      hops (leaps again), shock (a wave when it lands), burrow (under the ground)
//   wave      gap (a slice of the ring is safe), inward (closes in from the walls)
//   pull      push (blows Lio away; a wall or column hurts)
//   new shapes: beam (a line that sweeps an arc), wall (a wall crossing the arena with a gap in it), mark (a ring rides on
//   Lio, then bursts: Step at the end), guard (its shield up: hits from the front do 10%), the Mirror Knight's six (combat-mirrors.js), and Shadowed Pip's seven (combat-bedtime.js)
const GB_MODS = ['combo', 'lunge', 'thrust', 'donut', 'double', 'bounce', 'boomerang', 'split', 'home', 'radial', 'spiral', 'trail',
  'cross', 'seq', 'edge', 'follow', 'grid', 'linger', 'daze', 'bounces', 'hops', 'shock', 'burrow', 'gap', 'inward', 'push', 'back', 'vert',
  'flank', 'roam', 'launch', 'escalate', 'loop', 'grab'];
const gbSig = A => A.shape === 'summon' ? 'summon:' + (A.kinds || []).join(',') : [A.shape, A.shape === 'circles' ? A.at || 'lio' : '', ...GB_MODS.filter(m => A[m] && (m !== 'gap' || A.shape === 'wave'))].filter(Boolean).join('+');
const GB_RESERVED = {};                              // (Arc 1's bosses were hand-made; now they are data like the rest)
function gbCheckSigs() {
  const seen = { ...GB_RESERVED }, dupes = [];
  const own = new Set();
  for (const [k, F] of Object.entries(BOSS_FIGHT)) for (const A of F.abilities || []) {
    if (own.has(A)) continue; own.add(A);
    const s = gbSig(A), who = `${k} ${A.name}`;
    if (seen[s]) dupes.push(`${who} = ${seen[s]} (${s})`); else seen[s] = who;
  }
  for (const [k, F] of Object.entries(SHADOW_FIGHT)) if (F.ability) {
    const s = 'mob:' + gbSig(F.ability), who = `${k} ${F.ability.name}`;
    if (seen[s]) dupes.push(`${who} = ${seen[s]} (${s})`); else seen[s] = who;
  }
  window.GB_DUPES = dupes; if (dupes.length) console.warn('abilities sharing a mechanic:\n' + dupes.join('\n'));
  return dupes;
}
// the Bramblebeast's own: brambles that shoot up, stand and wither, and one of his thorns in flight (bramblebeast.gd: Thorns, Quill)
const BRIAR = { patch: 'enemies/bramblebeast-thorns.png', quill: 'enemies/bramblebeast-quill.png' };
function gbBriar(e, x, y, ms) {
  const g0 = cb.g, X = Math.round(x), Y = Math.round(y), kind = Math.floor(Math.random() * 3), o = { until: g0 + ms + 166 };
  o.drawList = () => {
    const age = cb.g - g0, left = (e.dead ? Math.min(ms, e.diedAt - g0) : ms) - age, col = left > 0 ? Math.min(2, Math.floor(age / 83)) : left > -83 ? 3 : 4;
    return left < -166 ? [] : [{ y: Y, draw: ctx => blit(ctx, BRIAR.patch, col * 30, kind * 26, 30, 26, X - 15, Y - 19) }];
  };
  cb.objs.push(o);
}
function gbBriars(e, x, y, r0, r1) {                   // all of a circle, or of a ring
  for (let r = r0 + 10, k = 0; r <= r1 - 4; r += 18, k++) { const n = Math.round(Math.PI * 2 * r * 0.82 / 21); for (let i = 0; i < n; i++) { const [ux, uy] = uv((i + k * 0.5) * 360 / n); cbAt(cb.g + (r - r0) * 1.1, () => gbBriar(e, x + ux * r, y + uy * r * 0.62, 400)); } }
}
function gbTears(e, x, y, ang, half, reach) {         // his tusks tear up the ground, all over the fan before him, and brambles with it
  for (let r = 22, k = 0; r <= reach - 5; r += 17, k++) { const n = Math.max(2, Math.round(r * half * Math.PI / 90 / 20)); for (let i = 0; i < n; i++) { const [ux, uy] = uv(ang + half * 0.92 * ((i + (k % 2) * 0.5) / Math.max(1, n - 0.5) * 2 - 1)); cbAt(cb.g + (r - 22) * 1.6, () => { gbBriar(e, x + ux * r, y + uy * r, 420); if ((i + k) % 3 === 0) cbImpact('step-dust', x + ux * r, y + uy * r); }); } }
}
function gbPuddle(e, x, y, r, ms, dmg, look, what) {  // a lingering hazard: it hurts on the way in, then every 0.7 s inside
  const col = GB_LOOK[look || 'shadow'], g0 = cb.g, o = { ground: true, x, y, until: g0 + ms, next: 0 };
  const inA = (hx, hy) => ((hx - x) / r) ** 2 + ((hy - y) / (r * 0.62)) ** 2 <= 1;
  o.update = () => { if (!e.dead && cb.g >= o.next && inA(cb.hero.x, cb.hero.y)) { o.next = cb.g + 700; cbStrikeHero(e, inA, what, dmg); } };
  if (look === 'thorns' && (BOSSES[e.boss]?.briar || BOSSES[e.boss]?.hedges)) gbBriar(e, x, y, ms);
  else o.draw = ctx => {
    const k = Math.min(1, (cb.g - g0) / 150) * Math.min(1, (o.until - cb.g) / 300);
    ctx.save(); ctx.globalAlpha = 0.55 * k; ctx.fillStyle = col[1]; ctx.beginPath(); ctx.ellipse(x, y, r, r * 0.62, 0, 0, Math.PI * 2); ctx.fill();
    ctx.globalAlpha = 0.8 * k; ctx.fillStyle = col[2];
    for (let i = 0; i < 5; i++) { const an = hash01(i + x) * 6.28 + cb.g / 900, rr = r * 0.6 * hash01(i + y); ctx.fillRect(Math.round(x + Math.cos(an) * rr), Math.round(y + Math.sin(an) * rr * 0.62), 2, 1); }
    ctx.restore();
  };
  cb.objs.push(o);
}
// Creeping Roots: thick roots grow through the ground from her foot after Lio, each bending toward where he is now, but only so far with every piece; the
// earth lifts over them, and piece by piece it bursts open (thornmother.gd: Root)
const GB_BENDS = 36, GB_ROOT = { grows: 38, lump: 5 };
function gbCreep(e, A, p) {
  const n = gbv(A.n, p), gap = gbv(A.gap, p), many = gbv(A.roots, p), tele = gbv(A.tele, p), g0 = cb.g + 300, deg = (dy, dx) => Math.atan2(dy / 0.62, dx) * 180 / Math.PI;
  for (let r = 0; r < many; r++) {
    let way = deg(cb.hero.y - e.y, cb.hero.x - e.x) + (r - (many - 1) / 2) * A.apart; const ways = [[e.x, e.y]], at = g0 + r * 90, o = { ground: true, until: at + n * gap + tele + 900, k: 0 };
    o.update = () => {
      while (o.k < n && cb.g >= at + o.k * gap && !e.dead) {
        const [x0, y0] = ways[ways.length - 1]; if (o.k) way += Math.max(-GB_BENDS, Math.min(GB_BENDS, angDiff(deg(cb.hero.y - y0, cb.hero.x - x0), way)));
        const [ux, uy] = uv(way), x = Math.max(CB.L + 14, Math.min(CB.R - 14, x0 + ux * GB_ROOT.grows)), y = Math.max(CB.TOP + 22, Math.min(CB.H - 10, y0 + uy * GB_ROOT.grows * 0.62)); ways.push([x, y]); o.k++;
        cbThornGround(e, 'circle', { x, y, r: A.r, tele, what: A.name, dmg: A.dmg, look: A.look });
      }
    };
    o.draw = ctx => {                                  // the ridge that it throws up, as far as it has grown; behind it, it sinks
      for (let i = 0; i < ways.length - 1; i++) {
        const [ax, ay] = ways[i], [bx, by] = ways[i + 1], from = at + i * gap, N = 9;
        for (let q = 0; q < N; q++) {
          const age = cb.g - from - q / N * gap; if (age < 0) return; const up = Math.min(1, age / 90, Math.max(0, (tele + 420 - age) / 260)); if (up <= 0) continue;
          const k = q / N, x = Math.round(ax + (bx - ax) * k + Math.sin((i * N + q) * 1.3) * 1.5), y = Math.round(ay + (by - ay) * k), w = Math.round((GB_ROOT.lump + (q % 3)) * up), h = Math.round(4 * up);
          ctx.fillStyle = '#0e0a16'; ctx.fillRect(x - w, y - h, w * 2 + 1, h + 2); ctx.fillStyle = '#2f2548'; ctx.fillRect(x - w + 1, y - h + 1, w * 2 - 1, h); ctx.fillStyle = q % 2 ? '#5a4a86' : '#4a3d6c'; ctx.fillRect(x - w + 2, y - h, w * 2 - 4, 1);
          if (q === 4 && up === 1) { ctx.fillStyle = '#0e0a16'; ctx.fillRect(x - 1, y - h - 4, 3, 4); ctx.fillStyle = '#806eae'; ctx.fillRect(x, y - h - 4, 1, 3); }
        }
      }
    };
    cb.objs.push(o);
  }
}
function gbFollow(e, A, p) {                         // one red circle rides on Lio, then stops and lands
  const g0 = cb.g, track = gbv(A.follow, p), lock = A.lock ?? 450, o = { ground: true, x: cb.hero.x, y: cb.hero.y, until: g0 + track + lock + 500, done: false };
  const inA = (hx, hy) => ((hx - o.x) / A.r) ** 2 + ((hy - o.y) / (A.r * 0.62)) ** 2 <= 1;
  o.update = step => {
    if (o.done || e.dead) return;
    if (cb.g < g0 + track) { const k = Math.min(1, step / 120); o.x += (cb.hero.x - o.x) * k; o.y += (cb.hero.y - o.y) * k; }
    else if (cb.g >= g0 + track + lock) {
      o.done = true; cbImpact(A.fx || 'smash-hit', o.x, o.y - 6); cb.shake = { from: cb.real, ms: 220, amp: 3 };
      cbThornGround(e, 'circle', { x: o.x, y: o.y, r: A.r, tele: 0, what: A.name, dmg: 0, look: A.look });
      cbStrikeHero(e, inA, A.name, A.dmg);
      if (A.linger) gbPuddle(e, o.x, o.y, A.r * 0.8, A.linger, A.ldmg ?? 15, A.look, A.name);
    }
  };
  o.thorn = true; o.inArea = inA;
  o.draw = ctx => {
    if (o.done) return;
    const locked = cb.g >= g0 + track, f = locked ? Math.min(1, (cb.g - g0 - track) / lock) : 0.25;
    ctx.save(); ctx.strokeStyle = '#e0503a'; ctx.fillStyle = 'rgba(224,80,58,0.3)';
    if (!locked) ctx.setLineDash([3, 2]);
    ctx.beginPath(); ctx.ellipse(o.x, o.y, A.r, A.r * 0.62, 0, 0, Math.PI * 2); ctx.stroke(); ctx.setLineDash([]);
    ctx.beginPath(); ctx.ellipse(o.x, o.y, A.r * f, A.r * 0.62 * f, 0, 0, Math.PI * 2); ctx.fill(); ctx.restore();
  };
  cb.objs.push(o);
}
function gbGrid(e, A, p) {                           // a checkerboard of red squares; the other half after it
  const S = A.cell ?? T(2), tele = gbv(A.tele, p) ?? 1000;
  const half = (par, at) => {
    const g0 = cb.g + at, o = { ground: true, until: g0 + tele + 500, done: false, thorn: true };
    const sq = (x, y) => y >= CB.TOP + 14 && (Math.floor((x - CB.L) / S) + Math.floor((y - CB.TOP) / S)) % 2 === par;
    o.inArea = sq;
    o.update = () => { if (!o.done && cb.g >= g0 + tele && !e.dead) { o.done = true; cb.shake = { from: cb.real, ms: 160, amp: 2 }; cbStrikeHero(e, sq, A.name, A.dmg);
      if (A.linger && par === 0) for (let i = 0; i < (A.pools ?? 5); i++) {     // some squares keep burning
        const gx = Math.floor(Math.random() * CB.W / S), gy = Math.floor(Math.random() * (CB.H - CB.TOP - 14) / S); const cx = CB.L + gx * S + S / 2, cy = CB.TOP + 14 + gy * S + S / 2;
        if (sq(cx, cy)) gbPuddle(e, cx, cy, S * 0.45, A.linger, A.ldmg ?? 12, A.look, A.name);
      } } };
    o.draw = ctx => {
      if (cb.g < g0 || e.dead) return;
      const f = Math.min(1, (cb.g - g0) / tele), col = GB_LOOK[A.look || 'shadow'];
      for (let y = CB.TOP + 14; y < CB.H; y += S) for (let x = CB.L; x < CB.R; x += S) {
        if (!sq(x + 1, y + 1)) continue;
        if (!o.done) { ctx.strokeStyle = '#e0503a'; ctx.strokeRect(x + 1.5, y + 1.5, S - 3, S - 3); ctx.fillStyle = 'rgba(224,80,58,0.3)'; const w = (S - 4) * f; ctx.fillRect(x + 2 + (S - 4 - w) / 2, y + 2 + (S - 4 - w) / 2, w, w); }
        else if (cb.g < o.until) { ctx.globalAlpha = 1 - (cb.g - g0 - tele) / 500; ctx.fillStyle = col[1]; ctx.fillRect(x + 2, y + 2, S - 4, S - 4); ctx.globalAlpha = 1; }
      }
    };
    cb.objs.push(o);
  };
  half(0, 0); half(1, tele + (A.gridGap ?? 200));
}
const GB_WALL = 16;                                  // px: half as thick as a wall that comes
function gbWall(e, A, p) {                           // a wall sweeping across the arena; walk into its gap, or Step through
  const g0 = cb.g + (gbv(A.tele, p) ?? 900), horiz = (A.dir ?? 'y') === 'y', col = GB_LOOK[A.look || 'shadow'];
  const len = horiz ? CB.W : CB.H - CB.TOP, gw = A.gapW ?? 28, gap = 20 + Math.random() * (len - 40 - gw), L = horiz ? CB.L : CB.TOP;
  const from = horiz ? (e.y < CB.H / 2 ? CB.TOP + 16 : CB.H - 8) : (e.x < CB.MID ? CB.L + 8 : CB.R - 8);
  const to = horiz ? (from < CB.H / 2 ? CB.H - 8 : CB.TOP + 16) : (from < CB.MID ? CB.R - 8 : CB.L + 8);
  const o = { ground: true, until: g0 + A.ms + 100, done: false };
  const pos = () => from + (to - from) * Math.max(0, Math.min(1, (cb.g - g0) / A.ms));
  const inGap = (hx, hy) => { const s = (horiz ? hx : hy) - L; return s > gap && s < gap + gw; };
  const on = (hx, hy) => Math.abs((horiz ? hy : hx) - pos()) < GB_WALL && !inGap(hx, hy);
  o.update = () => { if (!o.done && cb.g >= g0 && !e.dead && on(cb.hero.x, cb.hero.y)) o.done = cbStrikeHero(e, on, A.name, A.dmg); };
  o.draw = ctx => {
    if (e.dead) return;
    ctx.save();
    if (cb.g < g0) {                                   // the warning: where it starts, and the gap marked
      ctx.strokeStyle = '#e0503a'; ctx.globalAlpha = 0.5 + 0.5 * Math.sin(cb.g / 60);
      if (horiz) { ctx.beginPath(); ctx.moveTo(L, from); ctx.lineTo(L + gap, from); ctx.moveTo(L + gap + gw, from); ctx.lineTo(CB.R, from); ctx.stroke(); }
      else { ctx.beginPath(); ctx.moveTo(from, CB.TOP); ctx.lineTo(from, CB.TOP + gap); ctx.moveTo(from, CB.TOP + gap + gw); ctx.lineTo(from, CB.H); ctx.stroke(); }
    } else {
      const v = Math.round(pos()), on = Math.sign(to - from), W = GB_WALL, all = horiz ? CB.W : CB.H - CB.TOP, put = (s, d, ls, ld, c) => { ctx.fillStyle = c; if (horiz) ctx.fillRect(L + s, v + d, ls, ld); else ctx.fillRect(v + d, L + s, ld, ls); };
      for (const [s0, s1] of [[0, gap], [gap + gw, all]]) {              // it rolls: high in front, thin at the back
        put(s0, -W, s1 - s0, 2 * W, col[1]); put(s0, on > 0 ? W - 5 : -W, s1 - s0, 5, col[2]); put(s0, on > 0 ? W - 1 : -W, s1 - s0, 1, col[3]); put(s0, on > 0 ? -W : W - 7, s1 - s0, 7, col[0]);
        for (let i = 0; i < (s1 - s0) / 9; i++) { const s = s0 + (hash01(i + s0) * (s1 - s0) + cb.g * 0.02 * (i % 2 ? 1 : -1) + 9999 * (s1 - s0)) % (s1 - s0 - 7), d = ((hash01(i * 7 + 3) * 2 - 1) * W * 0.6 - on * (cb.g * 0.03 + i * 5) % 12); put(Math.round(s), Math.round(bdHeld(d, 2 - W, W - 4)), 7, 2, col[i % 3 ? 2 : 0]); }
      }
    }
    ctx.restore();
  };
  cb.objs.push(o);
}
function gbMark(e, A, p) {                           // a ring rides on Lio and bursts: only a Step at the end saves him
  const g0 = cb.g, ms = gbv(A.tele, p) ?? 1600, o = { ground: true, until: g0 + ms + 200, done: false, x: 0, y: 0 };
  const inA = (hx, hy) => Math.hypot(hx - o.x, (hy - o.y) / 0.62) <= A.r;
  o.update = () => {
    if (o.done || e.dead) return;
    o.x = cb.hero.x; o.y = cb.hero.y;
    if (cb.g >= g0 + ms) { o.done = true; cbImpact(A.fx || 'shadow-hit', o.x, o.y - 8); cbStrikeHero(e, (hx, hy) => Math.hypot(hx - o.x, hy - o.y) < 6 || inA(hx, hy), A.name, A.dmg); }
  };
  o.draw = ctx => {
    if (o.done || e.dead) return;
    const f = (cb.g - g0) / ms;
    ctx.save(); ctx.strokeStyle = '#e0503a'; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.ellipse(cb.hero.x, cb.hero.y, A.r, A.r * 0.62, 0, -Math.PI / 2, -Math.PI / 2 + f * Math.PI * 2); ctx.stroke();
    ctx.globalAlpha = 0.25 + 0.25 * Math.sin(cb.g / 50); ctx.beginPath(); ctx.ellipse(cb.hero.x, cb.hero.y, A.r, A.r * 0.62, 0, 0, Math.PI * 2); ctx.stroke();
    ctx.restore();
  };
  cb.objs.push(o);
}
function gbBeam(e, A, p, ang, tele) {                // a line from it sweeping an arc across Lio
  const g0 = cb.g + (tele ?? gbv(A.tele, p) ?? 900), arc = A.arc ?? 90, dir = (e.beamDir = tele === 0 ? -(e.beamDir || 1) : Math.random() < 0.5 ? 1 : -1), a0 = ang - dir * arc / 2;
  const o = { ground: true, until: g0 + A.ms + 150, done: false };
  const now = () => a0 + dir * arc * Math.max(0, Math.min(1, (cb.g - g0) / A.ms));
  const on = (hx, hy) => { const [ux, uy] = uv(now()); return segDist({ x: hx, y: hy }, e, { x: e.x + ux * A.len, y: e.y + uy * A.len })[0] <= (A.w ?? 5); };
  o.update = () => { if (!o.done && cb.g >= g0 && !e.dead && on(cb.hero.x, cb.hero.y)) o.done = cbStrikeHero(e, on, A.name, A.dmg); };
  o.draw = ctx => {
    if (e.dead) return;
    const col = GB_LOOK[A.look || 'shadow'];
    ctx.save();
    if (cb.g < g0) {                                   // the arc it will sweep, outlined; the start line brightening
      ctx.strokeStyle = '#e0503a'; ctx.globalAlpha = 0.6;
      ctx.beginPath(); ctx.moveTo(e.x, e.y); ctx.arc(e.x, e.y, A.len, Math.min(a0, a0 + dir * arc) * Math.PI / 180, Math.max(a0, a0 + dir * arc) * Math.PI / 180); ctx.closePath(); ctx.stroke();
      const [ux, uy] = uv(a0); ctx.globalAlpha = 1; ctx.beginPath(); ctx.moveTo(e.x, e.y); ctx.lineTo(e.x + ux * A.len, e.y + uy * A.len); ctx.stroke();
    } else if (cb.g < g0 + A.ms) {
      const [ux, uy] = uv(now()); ctx.lineCap = 'round';
      ctx.strokeStyle = col[1]; ctx.lineWidth = (A.w ?? 5) * 2; ctx.beginPath(); ctx.moveTo(e.x, e.y - 10); ctx.lineTo(e.x + ux * A.len, e.y - 10 + uy * A.len); ctx.stroke();
      ctx.strokeStyle = col[2]; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(e.x, e.y - 10); ctx.lineTo(e.x + ux * A.len, e.y - 10 + uy * A.len); ctx.stroke();
    }
    ctx.restore();
  };
  cb.objs.push(o);
}
function gbBand(e, x, y, r0, r1, ms, A) {           // a red band between two rings, filling, then it strikes
  const g0 = cb.g, o = { ground: true, until: g0 + ms + 400, done: false, thorn: true };
  const inA = (hx, hy) => { const d = Math.hypot((hx - x), (hy - y) / 0.62); return d >= r0 && d <= r1; };
  o.inArea = inA;
  o.update = () => { if (!o.done && cb.g >= g0 + ms && !e.dead) { o.done = true; cb.shake = { from: cb.real, ms: 200, amp: 3 }; if (BOSSES[e.boss]?.briar) gbBriars(e, x, y, r0, r1); cbStrikeHero(e, inA, A.name, A.dmg); } };
  o.draw = ctx => {
    if (e.dead || o.done && BOSSES[e.boss]?.briar) return;
    const f = Math.min(1, (cb.g - g0) / ms), col = GB_LOOK[A.look || 'shadow'];
    ctx.save();
    if (!o.done) {
      ctx.strokeStyle = '#e0503a'; ctx.beginPath(); ctx.ellipse(x, y, r1, r1 * 0.62, 0, 0, Math.PI * 2); ctx.stroke();
      ctx.beginPath(); ctx.ellipse(x, y, r0, r0 * 0.62, 0, 0, Math.PI * 2); ctx.stroke();
      const rr = r0 + (r1 - r0) * f; ctx.fillStyle = 'rgba(224,80,58,0.3)';
      ctx.beginPath(); ctx.ellipse(x, y, rr, rr * 0.62, 0, 0, Math.PI * 2); ctx.ellipse(x, y, r0, r0 * 0.62, 0, 0, Math.PI * 2, true); ctx.fill('evenodd');
    } else { ctx.globalAlpha = 1 - (cb.g - g0 - ms) / 400; ctx.strokeStyle = col[2]; ctx.lineWidth = 3; ctx.beginPath(); ctx.ellipse(x, y, (r0 + r1) / 2, (r0 + r1) / 2 * 0.62, 0, 0, Math.PI * 2); ctx.stroke(); }
    ctx.restore();
  };
  cb.objs.push(o);
}
function gbOrbit(e, A, p) {                          // blades circling it, the ring widening: stay out, or slip in between
  const g0 = cb.g + (gbv(A.tele, p) ?? 700), n = gbv(A.n, p) ?? 3, col = GB_LOOK[A.look || 'shadow'], o = { until: g0 + A.ms, last: {} };
  const at = i => { const k = Math.max(0, Math.min(1, (cb.g - g0) / A.ms)), r = A.inward ? A.r - (A.r - 12) * k : 14 + (A.r - 14) * Math.min(1, k * 2.2), an = (i / n) * 360 + (cb.g - g0) * (A.spin ?? 0.25);
    const [ux, uy] = uv(an); return [e.x + ux * r, e.y + uy * r * 0.62]; };
  o.update = () => {
    if (cb.g < g0 || e.dead) return;
    for (let i = 0; i < n; i++) {
      const [x, y] = at(i);
      if ((o.last[i] ?? -1e9) + 700 < cb.g && Math.hypot(cb.hero.x - x, cb.hero.y - y) < 9) { o.last[i] = cb.g; cbStrikeHero(e, (hx, hy) => Math.hypot(hx - x, hy - y) < 11, A.name, A.dmg); }
    }
  };
  o.drawList = () => cb.g < g0 - 300 || e.dead ? [] : Array.from({ length: n }, (_, i) => { const [x, y] = at(i); return { y, draw: ctx => {
    if (cb.g < g0) { ctx.strokeStyle = '#e0503a'; ctx.beginPath(); ctx.ellipse(e.x, e.y, A.r, A.r * 0.62, 0, 0, Math.PI * 2); ctx.stroke(); return; }
    const X = Math.round(x), Y = Math.round(y) - 10; ctx.save(); ctx.translate(X, Y); ctx.rotate(cb.g / 60);
    ctx.fillStyle = col[0]; ctx.fillRect(-6, -2, 12, 4); ctx.fillStyle = col[1]; ctx.fillRect(-5, -1, 10, 2); ctx.fillStyle = col[2]; ctx.fillRect(-4, -1, 6, 1); ctx.restore();
    ctx.fillStyle = 'rgba(12,21,41,0.3)'; ctx.fillRect(X - 4, Math.round(y), 8, 2);
  } }; });
  cb.objs.push(o);
}
function gbSafe(e, A, p) {                           // everything goes dark but one lit circle: get in it
  const tele = gbv(A.tele, p) ?? 1600, g0 = cb.g, h = cb.hero; let x, y;
  for (let i = 0; i < 30; i++) { x = CB.L + 30 + Math.random() * (CB.W - 60); y = CB.TOP + 40 + Math.random() * (CB.H - CB.TOP - 70); if (Math.hypot(x - h.x, y - h.y) > (A.away ?? T(4)) && !inPillar(x, y, 10)) break; }
  const r = A.r ?? 22, out = (hx, hy) => ((hx - x) / r) ** 2 + ((hy - y) / (r * 0.62)) ** 2 > 1;
  const o = { ground: true, until: g0 + tele + 500, done: false, thorn: true, inArea: out };
  o.update = () => { if (!o.done && cb.g >= g0 + tele && !e.dead) { o.done = true; cb.shake = { from: cb.real, ms: 300, amp: 4 }; cb.dark = { from: cb.g, until: cb.g + 300 }; cbStrikeHero(e, out, A.name, A.dmg); } };
  o.draw = ctx => {
    if (e.dead) return;
    const f = Math.min(1, (cb.g - g0) / tele), col = GB_LOOK[A.look || 'gold'];
    ctx.save();
    if (!o.done) {
      ctx.fillStyle = `rgba(224,80,58,${(0.08 + 0.22 * f).toFixed(2)})`; ctx.beginPath(); ctx.rect(CB.L, CB.TOP + 14, CB.W, CB.H); ctx.ellipse(x, y, r, r * 0.62, 0, 0, Math.PI * 2, true); ctx.fill('evenodd');
      ctx.strokeStyle = col[2]; ctx.lineWidth = 2; ctx.beginPath(); ctx.ellipse(x, y, r, r * 0.62, 0, 0, Math.PI * 2); ctx.stroke();
      ctx.fillStyle = col[3]; for (let i = 0; i < 6; i++) { const an = i * 1.05 + cb.g / 400; ctx.fillRect(Math.round(x + Math.cos(an) * r * 0.5), Math.round(y - 4 + Math.sin(an) * r * 0.3 - (cb.g / 30 + i * 5) % 10), 1, 1); }
    } else { ctx.globalAlpha = Math.max(0, 1 - (cb.g - g0 - tele) / 500); ctx.fillStyle = 'rgba(14,10,22,0.5)'; ctx.beginPath(); ctx.rect(CB.L, CB.TOP + 14, CB.W, CB.H); ctx.ellipse(x, y, r, r * 0.62, 0, 0, Math.PI * 2, true); ctx.fill('evenodd'); }
    ctx.restore();
  };
  cb.objs.push(o);
}
function gbRipple(e, A, p) {                         // bands bursting outward one after another: wait in a gap between them
  const n = gbv(A.n, p) ?? 3, w = A.w ?? 16, gap = A.gap2 ?? 14, tele = gbv(A.tele, p) ?? 900, x = e.x, y = e.y;
  for (let i = 0; i < n; i++) { const r0 = 10 + (A.inward ? n - 1 - i : i) * (w + gap); cbAt(cb.g + i * (A.every2 ?? 260), () => { if (!e.dead) gbBand(e, x, y, r0, r0 + w, tele, A); }); }
}
const gbSight = (a, b) => { const n = Math.ceil(Math.hypot(b.x - a.x, b.y - a.y) / 4);   // false if a column is in the way
  for (let i = 1; i < n; i++) if (inPillar(a.x + (b.x - a.x) * i / n, a.y + (b.y - a.y) * i / n, 0)) return false; return true; };
function gbDark(e, A, p) {                           // the light goes out: only a circle round Lio is lit. inward: it closes on him
  const g0 = cb.g, ms = gbv(A.ms, p) ?? 4000, r0 = A.r ?? 44, o = { over: true, until: g0 + ms + 400, done: false };
  const R = () => A.inward ? Math.max(8, r0 * (1 - Math.min(1, (cb.g - g0) / ms))) : r0;
  o.update = () => {
    if (A.inward && !o.done && cb.g >= g0 + ms && !e.dead) { o.done = true; cbImpact('shadow-hit', cb.hero.x, cb.hero.y - 10); cbStrikeHero(e, () => true, A.name, A.dmg); }
    if (A.seq && !o.done && !A.inward) for (let i = 1; i <= 3; i++) if (!o['s' + i] && cb.g >= g0 + i * A.seq && cb.g < g0 + ms) {   // claws out of the dark at the edge of the light
      o['s' + i] = true; const an = Math.random() * 360, [ux, uy] = uv(an), r = R() + 6;
      cbThornGround(e, 'line', { x: cb.hero.x + ux * r, y: cb.hero.y + uy * r * 0.62, ang: an + 180, len: r * 1.7, w: 16, tele: 700, what: A.name, dmg: A.dmg, look: A.look || 'shadow' });
    }
  };
  o.draw = ctx => {
    if (e.dead && !o.done) o.until = cb.g;
    const k = Math.min(1, (cb.g - g0) / 400, (g0 + ms + 400 - cb.g) / 400), r = R(), h = cb.hero;
    ctx.save(); ctx.globalAlpha = 0.86 * Math.max(0, k); ctx.fillStyle = '#07050c';
    ctx.beginPath(); ctx.rect(STAGE.X - 8, -8, STAGE.W + 16, STAGE.H + 16); ctx.ellipse(h.x, h.y - 10, r, r * 0.8, 0, 0, Math.PI * 2, true); ctx.fill('evenodd');
    ctx.globalAlpha = 0.5 * Math.max(0, k); ctx.strokeStyle = A.inward ? '#e0503a' : '#4a3866'; ctx.beginPath(); ctx.ellipse(h.x, h.y - 10, r, r * 0.8, 0, 0, Math.PI * 2); ctx.stroke();
    ctx.restore();
  };
  cb.objs.push(o);
}
function gbTether(e, A, p, side = 0) {               // a chain from it to Lio: it hurts while it holds; a column between them breaks it
  const g0 = cb.g + 300, ms = gbv(A.ms, p) ?? 3000, col = GB_LOOK[A.look || 'shadow'], o = { over: true, until: g0 + ms, next: g0 + 600, broke: false };
  const from = () => ({ x: e.x + side * 14, y: e.y - (A.at ?? 14) });
  o.update = () => {
    if (o.broke || e.dead) return;
    const h = cb.hero, f = from();
    if (!gbSight(f, { x: h.x, y: h.y - 10 })) { o.broke = true; o.until = cb.g + 300; cbImpact('shadow-hit', h.x, h.y - 10); cbLog(`${A.name} broken by the column`); return; }
    if (cb.g >= o.next) { o.next = cb.g + 600; cbStrikeHero(e, () => true, A.name, A.dmg); }
    if (A.push && cb.g >= g0 + ms - 50) { o.broke = true; const [ux, uy] = uv(angTo(h, e)); cbClampMove(h, h.x + ux * A.push, h.y + uy * A.push, (x, y) => blocked(x, y, 4)); cbStrikeHero(e, () => true, A.name, A.dmg * 2); }
  };
  o.draw = ctx => {
    if (cb.g < g0 - 300) return;
    const h = cb.hero, f = from(), n = Math.floor(Math.hypot(h.x - f.x, h.y - 10 - f.y) / 4), sh = Math.floor(cb.g / 60);
    ctx.save(); ctx.globalAlpha = o.broke ? Math.max(0, (o.until - cb.g) / 300) : cb.g < g0 ? (cb.g - g0 + 300) / 300 : 1;
    for (let i = 0; i < n; i++) { const k = i / n; ctx.fillStyle = (i + sh) % 3 === 0 ? col[2] : i % 2 ? col[1] : col[0]; ctx.fillRect(Math.round(f.x + (h.x - f.x) * k) - 1, Math.round(f.y + (h.y - 10 - f.y) * k) - 1, 3, 2); }
    ctx.restore();
  };
  cb.objs.push(o);
}
function gbClones(e, A, p) {                         // shadow copies step out round Lio and each cuts toward where he stands
  const n = gbv(A.n, p) ?? 3, tele = gbv(A.tele, p) ?? 900, h = cb.hero, a0 = Math.random() * 360, col = GB_LOOK[A.look || 'shadow'];
  const wave = (rep) => {
    for (let i = 0; i < n; i++) {
      const at = A.seq ? i * A.seq : 0;
      cbAt(cb.g + at, () => {
        if (e.dead) return;
        const an = a0 + i * 360 / n + rep * 180 / n, [ux, uy] = uv(an), x = cb.hero.x + ux * 34, y = cb.hero.y + uy * 22, ang = angTo({ x, y }, cb.hero);
        const g0 = cb.g, o = { until: g0 + tele + 400, done: false, thorn: true, ground: true };
        const inA = (hx, hy) => { const d = Math.hypot(hx - x, hy - y); return d <= 46 && Math.abs(angDiff(Math.atan2(hy - y, hx - x) * 180 / Math.PI, ang)) <= 24; };
        o.inArea = inA;
        o.update = () => { if (!o.done && cb.g >= g0 + tele && !e.dead) { o.done = true; cbImpact('shadow-hit', x + uv(ang)[0] * 20, y - 8 + uv(ang)[1] * 20); cbStrikeHero(e, inA, A.name, A.dmg); } };
        o.draw = ctx => {
          if (e.dead) return;
          const f = Math.min(1, (cb.g - g0) / tele), a1 = (ang - 24) * Math.PI / 180, a2 = (ang + 24) * Math.PI / 180;
          if (!o.done) { ctx.strokeStyle = '#e0503a'; ctx.fillStyle = 'rgba(224,80,58,0.3)'; ctx.beginPath(); ctx.moveTo(x, y); ctx.arc(x, y, 46, a1, a2); ctx.closePath(); ctx.stroke();
            ctx.beginPath(); ctx.moveTo(x, y); ctx.arc(x, y, 46 * f, a1, a2); ctx.closePath(); ctx.fill(); }
          ctx.globalAlpha = o.done ? Math.max(0, 1 - (cb.g - g0 - tele) / 400) : Math.min(1, f * 2);   // the copy: a hooded smudge of smoke
          ctx.fillStyle = col[0]; ctx.fillRect(Math.round(x) - 4, Math.round(y) - 18, 8, 18); ctx.fillStyle = col[1]; ctx.fillRect(Math.round(x) - 3, Math.round(y) - 17, 6, 15);
          ctx.fillStyle = col[3]; ctx.fillRect(Math.round(x) - 2, Math.round(y) - 14, 1, 1); ctx.fillRect(Math.round(x) + 1, Math.round(y) - 14, 1, 1); ctx.globalAlpha = 1;
        };
        cb.objs.push(o);
      });
    }
  };
  wave(0); if (A.double) cbAt(cb.g + A.double, () => { if (!e.dead) wave(1); });
}
function gbSpokes(e, A, p) {                         // n beams out of it, turning together: walk round with the gaps
  const n = gbv(A.n, p) ?? 4, g0 = cb.g + (gbv(A.tele, p) ?? 900), ms = A.ms ?? 3000, len = A.len ?? T(9), col = GB_LOOK[A.look || 'shadow'], a0 = angTo(e, cb.hero) + 180 / n;
  const o = { ground: true, until: g0 + ms + 150, last: -1e9 };
  const turn = () => { const t = Math.max(0, cb.g - g0); return A.double && t > ms / 2 ? (A.spin ?? 0.03) * (ms - t) : (A.spin ?? 0.03) * t; };
  const on = (hx, hy) => { for (let i = 0; i < n; i++) { const [ux, uy] = uv(a0 + i * 360 / n + turn()); if (segDist({ x: hx, y: hy }, e, { x: e.x + ux * len, y: e.y + uy * len * 0.62 })[0] <= (A.w ?? 5)) return true; } return false; };
  o.update = () => { if (cb.g >= g0 && !e.dead && cb.g - o.last > 600 && cbStrikeHero(e, on, A.name, A.dmg)) o.last = cb.g; };
  o.draw = ctx => {
    if (e.dead) return;
    const pre = cb.g < g0;
    for (let i = 0; i < n; i++) {
      const [ux, uy] = uv(a0 + i * 360 / n + turn()), x2 = e.x + ux * len, y2 = e.y + uy * len * 0.62;
      ctx.save();
      if (pre) { ctx.strokeStyle = '#e0503a'; ctx.setLineDash([3, 3]); ctx.lineWidth = 1; }
      else { ctx.strokeStyle = col[1]; ctx.lineWidth = (A.w ?? 5) + 1; ctx.globalAlpha = 0.85; }
      ctx.beginPath(); ctx.moveTo(e.x, e.y - 6); ctx.lineTo(x2, y2 - 6); ctx.stroke();
      if (!pre) { ctx.strokeStyle = col[2]; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(e.x, e.y - 6); ctx.lineTo(x2, y2 - 6); ctx.stroke(); }
      ctx.restore();
    }
  };
  cb.objs.push(o);
}
function gbHalf(e, A, p, side) {                     // half the field (left, right, top or bottom) comes down at once
  const tele = gbv(A.tele, p) ?? 1300, g0 = cb.g, h = cb.hero, S = side ?? (A.vert ? (h.y < (CB.TOP + CB.H) / 2 ? 'top' : 'bottom') : (h.x < CB.MID ? 'left' : 'right'));
  const box = { left: [CB.L, CB.TOP + 14, CB.MID, CB.H], right: [CB.MID, CB.TOP + 14, CB.R, CB.H], top: [CB.L, CB.TOP + 14, CB.R, (CB.TOP + 14 + CB.H) / 2], bottom: [CB.L, (CB.TOP + 14 + CB.H) / 2, CB.R, CB.H] }[S];
  const inA = (x, y) => x >= box[0] && x < box[2] && y >= box[1] && y < box[3];
  const o = { ground: true, thorn: true, inArea: inA, until: g0 + tele + 500, done: false };
  o.update = () => { if (!o.done && cb.g >= g0 + tele && !e.dead) { o.done = true; cb.shake = { from: cb.real, ms: 360, amp: 5 }; cbStrikeHero(e, inA, A.name, A.dmg);
    if (A.linger) for (let i = 0; i < 4; i++) gbPuddle(e, box[0] + (box[2] - box[0]) * (0.2 + 0.6 * Math.random()), box[1] + (box[3] - box[1]) * (0.2 + 0.6 * Math.random()), 14, A.linger, A.ldmg ?? 12, A.look, A.name); } };
  o.draw = ctx => {
    if (e.dead) return;
    const f = Math.min(1, (cb.g - g0) / tele), col = GB_LOOK[A.look || 'shadow'];
    ctx.save();
    if (!o.done) { ctx.fillStyle = `rgba(224,80,58,${(0.1 + 0.25 * f).toFixed(2)})`; ctx.fillRect(box[0], box[1], box[2] - box[0], box[3] - box[1]); ctx.strokeStyle = '#e0503a'; ctx.strokeRect(box[0] + 1.5, box[1] + 1.5, box[2] - box[0] - 3, box[3] - box[1] - 3); }
    else { ctx.globalAlpha = Math.max(0, 1 - (cb.g - g0 - tele) / 500); ctx.fillStyle = col[1]; ctx.fillRect(box[0], box[1], box[2] - box[0], box[3] - box[1]); }
    ctx.restore();
  };
  cb.objs.push(o);
  if (A.seq && side === undefined) { const other = { left: 'right', right: 'left', top: 'bottom', bottom: 'top' }[S]; cbAt(g0 + tele + A.seq, () => { if (!e.dead) gbHalf(e, { ...A, seq: 0 }, p, other); }); }
}
function gbArc(e, x, y, ang, half, r0, r1, ms, A) {  // after a cut: the arc of fire flies on, a band further out
  const g0 = cb.g, inA = (hx, hy) => { const d = Math.hypot(hx - x, hy - y); return d >= r0 && d <= r1 && Math.abs(angDiff(Math.atan2(hy - y, hx - x) * 180 / Math.PI, ang)) <= half; };
  const o = { ground: true, thorn: true, inArea: inA, until: g0 + ms + 400, done: false };
  o.update = () => { if (!o.done && cb.g >= g0 + ms && !e.dead) { o.done = true; cbStrikeHero(e, inA, A.name, A.dmg); } };
  o.draw = ctx => {
    if (e.dead) return;
    const f = Math.min(1, (cb.g - g0) / ms), a1 = (ang - half) * Math.PI / 180, a2 = (ang + half) * Math.PI / 180, col = GB_LOOK[A.look || 'shadow'];
    ctx.save();
    if (!o.done) { ctx.strokeStyle = '#e0503a'; ctx.beginPath(); ctx.arc(x, y, r1, a1, a2); ctx.arc(x, y, r0, a2, a1, true); ctx.closePath(); ctx.stroke();
      ctx.fillStyle = 'rgba(224,80,58,0.3)'; ctx.beginPath(); ctx.arc(x, y, r0 + (r1 - r0) * f, a1, a2); ctx.arc(x, y, r0, a2, a1, true); ctx.closePath(); ctx.fill(); }
    else { ctx.globalAlpha = Math.max(0, 1 - (cb.g - g0 - ms) / 400); ctx.strokeStyle = col[2]; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(x, y, (r0 + r1) / 2, a1, a2); ctx.stroke(); }
    ctx.restore();
  };
  cb.objs.push(o);
}
// ---- bosses. Gloomhound Alpha (Ch 1): the smoke wolf that was Biscuit, the Hendersons' old sheepdog. Its sheet and frames
// come from bosses.json (build.py bosses: modelled in 3D, in 8 directions: idle, run, howl and its bite); the pounce and
// its flinch are those frames moved by the game: lunged on the run's stride, thrown in an arc.
// Its pattern: it runs Lio down and Bites (a red cone), Pounces along a red line, and at half HP Howls (a red ring) and
// goes faster, Pouncing twice. Everything it does is telegraphed and can be walked or Stepped out of. Beaten, it is cleansed.
// the Hollow Keeper's moves: Aldric's journal, Lio's own moves, done better. The same knight fights three times
// (Ch 12 a draw, Ch 21 a loss, Ch 27 the end), and each time shows more of them: one move list, not copies
const KEEPER_MOVES = [
  { id: 'journal', name: 'Journal Combo', shape: 'cone', combo: [3, 3], lunge: 14, comboGap: 300, offset: 22, reach: 46, half: 50, tele: [560, 460], dmg: 40, near: 44, anim: 'slash', hitFrame: 3, wt: 4,
    tell: 'left foot forward; a red cone, and the next one already turning', hits: "Lio's own three-cut combo, each cut a step closer: 40 each", beat: 'Step through the third cut: a Perfect Step counters' },
  { id: 'dash', name: 'Dawn Dash', shape: 'charge', shock: { r: 90, ms: 800, w: 6, dmg: 25 }, len: T(9), w: 18, ms: 380, tele: [750, 600], dmg: 45, far: 60, near: T(11), every: [4400, 3600], wt: 3,
    tell: 'he leans in; a red line (0.75 s)', hits: 'he dashes the line: 45, and the stop throws out a ring of shadow: 25', beat: 'step off the line, then Step through the ring' },
  { id: 'star', name: 'Falling Star', shape: 'leap', hops: [2, 2, 3], shock: { r: 80, ms: 700, w: 6, dmg: 20 }, rebound: 480, r: 22, height: 26, air: 360, tele: [900, 700], dmg: 40, look: 'shadow', far: 50, every: [6000, 5000], wt: 2,
    tell: 'he jumps; a red circle where you stand, then another', hits: 'he lands sword-first: 40, and a ring rolls out: 20 (twice)', beat: 'keep walking; Step the rings' },
  { id: 'flare', name: 'Black Flare', shape: 'missiles', home: 7, homeMs: 900, boomerang: true, range: T(8), n: 1, speed: 150, r: 14, shows: 'crescent', look: 'shadow', tele: [700, 560], dmg: 40, far: T(3), every: [3600, 3000], anim: 'slash', hitFrame: 3,
    tell: "a red line: he swings at the air, your own Flare Slash, in black", hits: 'a black crescent that bends after you, then comes back to his hand: 40 each way', beat: 'sidestep late, and again on its way back' },
  { id: 'lantern', name: 'Black Lantern', shape: 'ripple', inward: true, n: [3, 4], w: 14, gap2: 14, every2: 300, tele: 900, dmg: 40, look: 'shadow', every: [7000, 5600], wt: 2,
    tell: 'he lifts the black lantern; red bands round him, the outer one first', hits: 'the dark is drawn in, band after band: 40', beat: 'wait in a gap; each band goes in turn' },
  { id: 'cut', name: 'Dawnbreaker Cut', shape: 'cone', double: 450, reach: 50, half: 40, tele: [700, 560], dmg: 50, look: 'shadow', near: 48, anim: 'slash', hitFrame: 3, wt: 3,
    tell: 'the black greatsword goes back; a red cone, and a band of red beyond it', hits: 'the cut: 50, and its black arc of fire flies on through the band: 50', beat: 'Step to the side: backing off walks into the arc' },
  { id: 'swing', name: 'Lantern Swing', shape: 'dark', inward: true, ms: [2600, 2200], r: 60, dmg: 60, every: [9000, 7500], wt: 2,
    tell: 'he swings the black lantern: the dark closes in from the edges toward you', hits: 'when your light goes out: 60', beat: 'Step as the light closes' },
  { id: 'last', name: 'Last Charge', shape: 'charge', bounces: [2, 2, 3], shock: { r: 90, ms: 800, w: 6, dmg: 25 }, rebound: 380, len: T(10), w: 18, ms: 360, tele: [700, 560], dmg: 45, every: [6000, 5000], wt: 3,
    tell: 'he plants the sword and leans in; a red line', hits: 'he charges, turns at the wall and charges again (three times at the end), a ring at every stop: 45 and 25', beat: 'step off each line, Step each ring' },
];
