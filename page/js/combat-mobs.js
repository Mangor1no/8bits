// Keeper of the Light preview page: the shadow folk, the people whom the Night has taken: how they move and strike.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

// All of them are drawn by hand and smaller than Lio (art/src/handdrawn/shades), and each kind fights in its own way: `fight` in shadows.json, written with its drawings, so that the page and the game (shade.gd) read the
// same numbers. A move is a row of beats. A beat first tells: its wind-up is drawn (wind), and red on the floor shows what will be hit. Then it does it (does), with its drawings (play):
//   strike  whoever is in the red is hit; it goes so many px on with it (go)      run     it runs along a lane and hits whom it meets
//   throws  something flies and lands, and may burn on there (stays)              leap    it comes down there itself
//   dive    it melts into the ground and comes up under him                       shoots  n of them fly at him in a fan
//   rain    n fall round him, one after the other                                 walks   n burst out of the ground in a row, towards him
//   ring    a ring runs out over the ground                                       guard   it comes at him behind its shield
//   drum    all near it are quicker for a while                                   boom    it blows itself up, and whoever is near
const MB_RISES = 620;                                // ms: it comes up out of the ground
const MB_FLINCH = { most: 2, within: 1300, braced: 1500, rest: 380 };       // a blow breaks what it is about to do; two of them in so many ms, and it is braced against the next ones for so long
const mbFolk = kind => !!SHADOW_FIGHT[kind]?.folk;
const mbQuick = e => (e.fastUntil ?? 0) > cb.g ? 1.35 : 1;                   // (who hears the drum)
const mbTurn = (e, h) => { e.aim = angTo(e, h); e.face = uv(e.aim); };
function mbLearn() {                                 // what shadows.json says of them (main)
  for (const [k, S] of Object.entries(SHADOWS)) if (S.fight) SHADOW_FIGHT[k] = { ...S.fight, arch: S.fight.role, folk: true };
}

// ---- what is red on the floor
function mbFan(x, y, aim, r, half) {
  const [ux, uy] = uv(aim), deg = Math.atan2(uy / LC_LEAN, ux) * 180 / Math.PI;
  return avMark([x - r, y - r * LC_LEAN, x + r, y + r * LC_LEAN], (px, py) => { const d = lcFar(x, y, px, py); return d <= r && (d <= 9 || Math.abs(angDiff(Math.atan2((py - y) / LC_LEAN, px - x) * 180 / Math.PI, deg)) <= half); }, (px, py, k) => lcFar(x, y, px, py) <= r * k);
}
function mbWay(e, ang, px) {                         // so far it can go that way before something is in it
  const [ux, uy] = uv(ang); let d = 0;
  while (d < px && !blocked(e.x + ux * (d + 2), e.y + uy * (d + 2), 2)) d += 2;
  return Math.min(d, px);
}
function mbSpot(x, y) { return [bdHeld(x, CB.L + 14, CB.R - 14), bdHeld(y, CB.TOP + 18, CB.H - 10)]; }
function mbMarks(e, a) {                             // where this beat will strike, as it stands and looks now
  const b = a.b, h = cb.hero, [ux, uy] = uv(a.ang), go = mbWay(e, a.ang, Math.min(b.go ?? 0, Math.max(0, dist(e, h) - 15))), x = e.x + ux * go, y = e.y + uy * go; let m = null;
  a.to = [x, y];
  if (b.shape === 'fan') m = mbFan(x, y, a.ang, b.r, b.half);
  else if (b.shape === 'disc') {
    a.spot = b.at === 'lio' ? mbSpot(h.x, h.y) : mbSpot(x + ux * (b.at ?? 0), y + uy * (b.at ?? 0) * 0.8);
    m = avDisc(...a.spot, b.r);
  } else if (b.shape === 'lane') { const n = mbWay(e, a.ang, b.len); a.to = [e.x + ux * n, e.y + uy * n]; m = avLane(e.x, e.y, ...a.to, b.w); }
  if (m) m.fill = a.mark?.fill ?? 0;
  a.mark = m; a.looked = [e.x, e.y, a.ang, h.x, h.y];
}

// ---- a move, beat by beat
function mbBegin(e, m) { e.act = { kind: 'folk', A: null, m, i: 0, name: m.name }; e.cd[m.id] = cb.g + rnd(...m.every) * (e.elite ? 0.7 : 1); mbBeat(e, e.act); }
function mbBeat(e, a) {
  const b = a.b = a.m.beats[a.i];
  Object.assign(a, { g0: cb.g, hit: cb.g + b.tell / mbQuick(e) * (e.elite ? 0.85 : 1), end: Infinity, did: false, mark: null, struck: false, ang: angTo(e, cb.hero) });
  mbMarks(e, a);
}
function mbOver(e, a) {                              // on to the next beat, or it gets its breath
  if (a.i + 1 < a.m.beats.length) { a.i++; mbBeat(e, a); return; }
  e.act = null; e.mbUp = 0; e.nextSwing = cb.g + rnd(...mbF(e).rest) / mbQuick(e);
}
const mbF = e => SHADOW_FIGHT[e.shadow];
function mbAct(e, a, step) {
  const b = a.b, h = cb.hero;
  if (cb.g < a.hit) {                                // it draws back; until shortly before the blow it goes on turning to him
    const left = a.hit - cb.g, [x, y, ang, hx, hy] = a.looked;
    if (left > (b.lock ?? 170)) { const to = angTo(e, h); if (Math.abs(angDiff(to, ang)) > 4 || Math.hypot(e.x - x, e.y - y) > 2 || b.at === 'lio' && Math.hypot(h.x - hx, h.y - hy) > 2) { a.ang = to; mbMarks(e, a); } }
    e.aim = a.ang; e.face = uv(a.ang);
    if (a.mark) a.mark.fill = (cb.g - a.g0) / (a.hit - a.g0);
    return;
  }
  e.aim = a.ang; e.face = uv(a.ang);
  if (!a.did) { a.did = true; a.from = [e.x, e.y]; a.end = a.hit + b.ms; MB_DOES[b.does].begins?.(e, a, b); }
  MB_DOES[b.does].goes?.(e, a, b, step);
  if (cb.g >= a.end) mbOver(e, a);
}
// Lio in what it hits: a Step through it dodges; else he is thrown so far (push below 0: he is pulled)
function mbHits(e, holds, what, b, x = e.x, y = e.y) {
  const h = cb.hero; if (!cbStrikeHero(e, holds, what, b.dmg)) return false;
  if (h.hurtAt !== cb.g) return true;
  cbVfx('mob-hit', h.x, h.y - 13, { foot: h.y + 1 }); h.inv = Math.max(h.inv, cb.g + 260);
  cb.stopUntil = Math.max(cb.stopUntil, cb.real + 45);
  if (b.push && !cb.titan) { const ang = Math.atan2(h.y - y || 0.01, h.x - x || 0.01) * 180 / Math.PI + (b.push < 0 ? 180 : 0); h.knock = { ang, v: Math.abs(b.push) * 1.5, ms: 150, until: cb.g + 150 }; }
  return true;
}
const mbFx = (b, a, x, y, o = {}) => b.fx && cbVfx(b.fx, x, y, { dir: VFX[b.fx]?.dirs ? dir8(a.ang) : null, air: !!VFX[b.fx]?.dirs && !b.flat, ...o });
const mbShake = b => { if (b.shake) cb.shake = { from: cb.real, ms: 130 + b.shake * 30, amp: b.shake }; };
const MB_DOES = {
  strike: {
    begins(e, a, b) {
      const [x, y] = b.shape === 'disc' ? a.spot : a.to; if (a.mark) a.mark.landed = cb.g;
      mbFx(b, a, x, y); mbShake(b); mbHits(e, a.mark.holds, a.m.name, b, a.from[0], a.from[1]);
    },
    goes(e, a) { mbSlides(e, a, 100); },
  },
};
function mbSlides(e, a, ms) {                        // it goes on with its blow: fast, then braking
  const k = Math.min(1, (cb.g - a.hit) / ms), q = 1 - (1 - k) * (1 - k);
  if ((a.slid ?? -1) >= 1 && k >= 1) return; a.slid = k;
  cbClampMove(e, a.from[0] + (a.to[0] - a.from[0]) * q, a.from[1] + (a.to[1] - a.from[1]) * q, (x, y) => blockedFor(e, x, y));
}

// ---- how it gets there
function mbApart(e, step) {                          // no two of them stand on one spot, nor on him
  let x = 0, y = 0; const v = 0.045 * step;
  for (const o of alive()) if (o !== e && o.shadow && !SHADOW_FIGHT[o.shadow].fly) { const dx = e.x - o.x, dy = (e.y - o.y) / LC_LEAN, d = Math.hypot(dx, dy) || 1, r = e.r + o.r + 2; if (d < r) { x += (dx || (e.id < o.id ? -1 : 1)) / d; y += dy / d; } }
  const h = cb.hero, d = lcFar(h.x, h.y, e.x, e.y); if (d < 12) { x += (e.x - h.x || 0.5) / (d || 1); y += (e.y - h.y) / LC_LEAN / (d || 1); }
  if (x || y) cbClampMove(e, e.x + x * v, e.y + y * v * LC_LEAN, (px, py) => blockedFor(e, px, py));
}
function mbStep(e, step) {
  const F = mbF(e), h = cb.hero, a = e.act;
  if (cb.g < e.rises) { mbTurn(e, h); return; }
  mbApart(e, step);
  const last = e.hits.length ? e.hits[e.hits.length - 1] : -1e9;
  if (a) {
    if (last > (a.felt ?? a.g0) && cb.g < a.hit && !F.big && !e.elite && !(e.braced > cb.g) && !a.b.steady) {        // a blow breaks it off
      a.felt = last; e.flinched = (e.flinched ?? []).filter(t => cb.g - t < MB_FLINCH.within).concat(cb.g);
      if (e.flinched.length > MB_FLINCH.most) { e.braced = cb.g + MB_FLINCH.braced; e.flinched = []; } else { e.act = null; e.nextSwing = cb.g + MB_FLINCH.rest; return; }
    }
    mbAct(e, a, step); return;
  }
  if (cb.g - last < 200 && !F.big) return;           // it reels
  const taunted = e.tauntTo && cb.g < e.tauntUntil && !(e.tauntTo.done || e.tauntTo.until <= cb.g), to = taunted ? e.tauntTo : h, d = lcFar(e.x, e.y, to.x, to.y), quick = mbQuick(e);
  if (cbFoesSwing() && !taunted && e.token && cb.g >= e.nextSwing) {
    const m = F.moves.find(m => cb.g >= (e.cd[m.id] ?? 0) && d <= m.far && d >= (m.near ?? 0) && !(m.when && !MB_WHEN[m.when](e)));
    if (m) { mbBegin(e, m); return; }
  }
  const v = F.speed * quick;
  if (F.keep) {                                      // who fights from afar keeps so far from him, and goes round him meanwhile
    const [near, far] = F.keep, away = angTo(to, e);
    if (d < near) { const [ux, uy] = uv(away + e.orbit * 30); cbShadowMove(e, e.x + ux * 20, e.y + uy * 20, v, step); }
    else if (d > far) cbShadowMove(e, to.x, to.y, v, step);
    else { const [ox, oy] = uv(away + e.orbit * 14), R = (near + far) / 2; if (blocked(to.x + ox * R, to.y + oy * R, 4)) e.orbit = -e.orbit; cbShadowMove(e, to.x + ox * R, to.y + oy * R, v * 0.6, step); }
    return;
  }
  if (!e.token && !taunted) {                        // not its turn: round him, at a distance
    const [ox, oy] = uv(angTo(to, e) + e.orbit * 22), R = T(3.2); cbShadowMove(e, to.x + ox * R, to.y + oy * R * 0.8, v * 0.65, step); return;
  }
  const reach = Math.max(12, Math.min(...F.moves.filter(m => !m.every[1] || !m.near).map(m => m.far)) - 7);
  if (d > reach) cbShadowMove(e, to.x, to.y, v, step); else mbTurn(e, to);
}
const MB_WHEN = {};

// ---- which of its drawings is up: [action, drawing, the way it looks, so far off the ground, so deep in it (0 to 1)]
function mbShow(e, t) {
  const A = SHADOWS[e.shadow].anims, a = e.act, n = k => A[k][1], at = (k, ms) => Math.max(0, Math.floor(ms / A[k][2]));
  if (e.dead) return ['death', Math.min(n('death') - 1, at('death', t - e.diedAt - 60)), e.aim, 0, 0];
  if (t < e.rises) return ['idle', 0, e.aim, 0, Math.max(0, Math.min(1, (e.rises - 120 - t) / (MB_RISES - 220)))];
  if (a) {
    const b = a.b, before = a.m.beats[a.i - 1];
    if (t < a.hit) return b.wind ? [b.wind, b.winds ? at(b.wind, t - a.g0) % n(b.wind) : Math.min(n(b.wind) - 1, at(b.wind, t - a.g0)), a.ang, 0, 0] : before ? [before.play, n(before.play) - 1, a.ang, 0, 0] : ['idle', at('idle', t) % n('idle'), a.ang, 0, 0];
    const f = at(b.play, t - a.hit); return [b.play, b.loop ? f % n(b.play) : Math.min(n(b.play) - 1, f), a.ang, e.mbUp ?? 0, a.deep ?? 0];
  }
  const hurt = e.hits.length ? t - e.hits[e.hits.length - 1] : 1e9;
  if (hurt < n('hurt') * A.hurt[2]) return ['hurt', at('hurt', hurt), e.aim, 0, 0];
  const k = e.moving ? 'walk' : 'idle'; return [k, at(k, t * (e.moving ? mbQuick(e) : 1) + e.seed) % n(k), e.aim, 0, 0];
}
const MB_LIES = 900, MB_BLINKS = 480;                // ms: what it was lies there; then it blinks out
function mbGone(e) { const A = SHADOWS[e.shadow].anims.death, k = cb.g - e.diedAt - 60 - A[1] * A[2] - MB_LIES; return k > MB_BLINKS || k > 0 && Math.floor(k / 60) % 2 === 0; }
function mbFalls(e) { cbVfx('mob-burn', e.x, e.y, {}); }                    // (cbKill)
function mbRises(e, late) { e.rises = cb.g + late + MB_RISES; e.born = cb.g + late; e.nextSwing = Math.max(e.nextSwing, e.rises + 300); cbVfx('mob-rise', e.x, e.y, { delay: late }); }
