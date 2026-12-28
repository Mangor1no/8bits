// Keeper of the Light preview page: Shadowed Pip's moves: the games of a child who can't sleep. The same moves as in the game, with its
// times and measures (game/scripts/actors/shadowed_pip.gd, bedtime.gd; pictures: art/src/handdrawn/pip/things.py).
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const BD_SHAPES = ['claps', 'puppets', 'grabs', 'hides', 'boo', 'breath', 'guardian'];
const BD_PIC = Object.fromEntries(['candle', 'hand', 'big', 'heap', 'boo', 'eyes'].map(k => [k, `enemies/pip-${k}.png`]));
// his states: ms in the first and the second half of the fight, the action, and which of its drawings are up over that time (null: it loops)
const BD_OWN = {
  breathe: [668, 500, 'blow_windup', [0, 1, 2, 3]], blow: [664, 581, 'blow', [0, 1, 2, 3, 3, 4, 5, 5]],
  apart: [560, 440, 'pat_windup', [0, 1, 2, 3]], again: [400, 320, 'pat_windup', [1, 2, 3]], pat: [498, 415, 'pat', [0, 1, 2, 3, 4, 5]],
  lamp: [501, 420, 'puppet_windup', [0, 1, 2]], gape: [600, 470, 'puppet_windup', [3]], snap: [332, 332, 'puppet', [2, 3, 4, 5]],
  flutter: [700, 540, 'puppet_windup', [3]], flies: [0, 0, 'puppet', [2, 3, 4, 5, 5, 5, 5, 5]], snuff: [166, 166, 'puppet_windup', [1, 0]],
  kneel: [501, 420, 'reach_windup', [0, 1, 2, 3]], reach: [1e9, 1e9, 'reach', null], pull: [166, 166, 'reach_windup', [1, 0]],
  duck: [249, 249, 'hide', [1, 2, 3]], squash: [664, 560, 'boo', [0]], spring: [249, 249, 'boo', [1]], roar: [415, 332, 'boo', [2, 3, 2, 3]], settle: [249, 166, 'boo', [4, 5]],
  flits: [498, 415, 'boo', [0, 1, 1, 1, 1, 4]], hush: [415, 332, 'hide', [0, 0, 1, 2, 3]], shuffle: [1260, 1260, 'hide', null], hidden: [4600, 4000, 'hide', null], found: [1670, 1500, 'daze', null],
  hoist: [501, 420, 'toy_windup', [0, 1, 2]], looms: [640, 560, 'toy_windup', [3]], strikes: [415, 332, 'toy', [2, 3, 4, 5, 5]], lower: [166, 166, 'toy_windup', [1, 0]],
};
const BD_STEP = 83, BD_HITS = 249, BD_FALLS = 83, BD_BLOWS = 166;      // ms: a drawing; into a clap; into a bite or a stroke; into his breath
// how big his games are, in px: a clap's band (half as broad, half as long, up and down the picture), the wolf's bite (at its own size), half of the bird's way, a hand's
// grasp, BOO!, the guard's thrust and sole (half as broad, half as long); and how many of each in the first and the second half
const BD_PAT = { broad: 26, long: 58, tall: 46 }, BD_BITE = 28, BD_WING = 30, BD_GRASP = 30, BD_LOUD = 48, BD_THRUST = 27, BD_SOLE = [28, 52];
const BD_MANY = { claps: [5, 7], bites: [3, 4], flights: [2, 3], grabs: [7, 11], blankets: [4, 6], boos: [2, 3] };
const BD_FLAT = 0.62, BD_LEAN = 0.86;                  // the ground of the markers, and that of the shadows on it
const BD_COMES = 0.3;                                  // px each ms: the night, and the day
const BD_CANDLES = [[-61, 186], [198, 112], [77, 244], [312, 238], [46, 122]], BD_POOL = 38, BD_COLD = 2400;       // where mother left them, how far their light reaches, how long a wick smokes
const BD_HIDES = [[-40, 96], [44, 84], [94, 98], [146, 82], [214, 88], [274, 100], [-46, 148], [30, 152], [80, 158], [124, 148], [170, 160], [226, 148], [282, 158], [-44, 226], [34, 214], [128, 206], [186, 216], [288, 204], [-10, 272], [42, 276], [134, 272], [196, 276], [240, 284], [-98, 112], [-104, 184], [-92, 254], [-54, 284], [336, 106], [344, 176], [334, 246], [296, 276]];
const BD_CORNERS = [[-76, 64], [10, 46], [88, 44], [171, 46], [237, 58], [318, 72], [-138, 120], [-126, 206], [-140, 268], [378, 110], [366, 190], [380, 262], [-89, 128], [329, 150], [-41, 296], [67, 294], [180, 290], [283, 292], [51, 108], [200, 190]];
const BD_MOUTH = 107, BD_GUARD = 118, BD_FLIES = 0.34, BD_BEAM = 250;      // px: the middle of the wolf's jaws, and of the guard's blade, from where the shadow begins; the bird, each ms; how far his candle shines
const BD_DARK = '#140c24', BD_RIM = '#8a4cbe', BD_SMEAR = '#4e3276', BD_PALE = '#d6ceec', BD_FIRE = ['#fff6ce', '#ffd66e', '#ff7a30', '#7e262e'];
const bdOf = () => cb.bed ??= { began: null, at: [0, 0], ended: null, dawn: [0, 0], deep: 0, beam: { far: 0, x: 0, y: 0, way: [1, 0], spread: 0.46 }, candles: [], rings: [], eyes: null,
  puppet: { on: false, what: 'wolf', x: 0, y: 0, way: [1, 0], out: 0, grow: 1, turns: {}, thin: {}, smear: null }, boot: { on: false, what: 'boot', x: 0, y: 0, way: [1, 0], out: 0, grow: 1, turns: {}, thin: {} },
  hands: [], heaps: [], basks: 0, spared: -1, bird: false, upright: true, side: 1 };
const bdLong = (e, st) => st === 'flies' ? e.act.flight : BD_OWN[st][e.phase > 1 ? 1 : 0];
const bdUnit = (x, y) => { const d = Math.hypot(x, y) || 1; return [x / d, y / d]; };
const bdHeld = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
const bdOnFloor = (x, y) => [Math.round(bdHeld(x, CB.L + 11, CB.R - 11)), Math.round(bdHeld(y, 41, 300))];
const bdBeats = ms => Math.floor(ms / BD_STEP) * BD_STEP;            // so far, a drawing at a time
const bdAhead = (h, ms) => { const [x, y] = h.moving ? cb.move : [0, 0]; return [h.x + x * 64 * ms / 1000, h.y + y * 64 * ms / 1000]; };

// ---- what is red on the ground, and who stands in it. fill: how much of its time is over; hit: it lands
const BD_RED = ['#e0503a', 'rgba(224,80,58,0.3)'], BD_WHITE = ['#fff6dc', 'rgba(255,246,220,0.55)'], BD_BREATH = [BD_PALE, 'rgba(214,206,236,0.28)'];
function bdPaint(ctx, path, fill, hit, tones = BD_RED) {
  ctx.save(); [ctx.strokeStyle, ctx.fillStyle] = hit ? BD_WHITE : tones; ctx.lineWidth = 1; path(ctx, 1); ctx.stroke(); path(ctx, hit ? 1 : bdHeld(Math.ceil(fill * 4) / 4, 0, 1)); ctx.fill(); ctx.restore();
}
const bdRing = (x, y, r) => ({ x, y, inside: (px, py) => Math.hypot(px - x, (py - y) / BD_FLAT) <= r,
  draw: (ctx, f, hit) => bdPaint(ctx, (c, k) => { c.beginPath(); c.ellipse(x, y, r * k, r * k * BD_FLAT, 0, 0, Math.PI * 2); }, f, hit) });
function bdBand(x, y, dx, dy, w) {                     // from there, along that, so far to either side
  const gy = dy / BD_FLAT, len = Math.hypot(dx, gy) || 1, [ux, uy] = [dx / len, gy / len], at = (l, s) => [x + ux * l - uy * s, y + (uy * l + ux * s) * BD_FLAT];
  return { inside: (px, py) => { const qx = px - x, qy = (py - y) / BD_FLAT, l = qx * ux + qy * uy; return l >= 0 && l <= len && Math.abs(qx * uy - qy * ux) <= w; },
    draw: (ctx, f, hit) => bdPaint(ctx, (c, k) => { c.beginPath(); for (const q of [at(0, -w), at(len * k, -w), at(len * k, w), at(0, w)]) c.lineTo(...q); c.closePath(); }, f, hit) };
}
function bdFan(x, y, r, way, half, lean, tones) {      // way: on that ground
  const m = Math.atan2(way[1], way[0]);
  return { inside: (px, py) => { const qx = px - x, qy = (py - y) / lean, d = Math.hypot(qx, qy); return d <= r && (d <= 9 || Math.abs(angDiff(Math.atan2(qy, qx) * 180 / Math.PI, m * 180 / Math.PI)) <= half * 180 / Math.PI); },
    draw: (ctx, f, hit) => bdPaint(ctx, (c, k) => { c.save(); c.translate(x, y); c.scale(1, lean); c.beginPath(); c.moveTo(0, 0); c.arc(0, 0, r * k, m - half, m + half); c.closePath(); c.restore(); }, f, hit, tones) };
}

// ---- the night, and the light in it
const bdNightAt = (x, y) => { const N = cb.bed; return !!N && N.began !== null && Math.hypot(x - N.at[0], (y - N.at[1]) / 0.72) <= (cb.g - N.began) * BD_COMES && !(N.ended !== null && Math.hypot(x - N.dawn[0], (y - N.dawn[1]) / 0.72) <= (cb.g - N.ended) * BD_COMES); };
const bdLight = (x, y) => cb.bed?.candles.find(c => c.lit && bdNightAt(c.x, c.y) && Math.hypot(x - c.x, (y - c.y) / BD_FLAT) <= BD_POOL);
const bdRound = (x, y, big, tone) => bdOf().rings.push({ x: Math.round(x), y: Math.round(y), g0: cb.g, big, tone });
// the dark bites. Who stands in the light of a candle is spared: that takes it for him, and goes out
function bdBites(by, inside, A) {                       // by: where from
  const N = bdOf(), h = cb.hero, was = h.hurtAt; if (cb.g < N.spared || !inside(h.x, h.y) && !cb.stepFrom) return false;
  const c = bdLight(h.x, h.y);
  if (c && inside(h.x, h.y) && cb.g - cb.lastStep > cbMoves().step.untouchable_ms) {
    N.spared = cb.g + 260; cbImpact('flare-hit', c.x, c.y - 22); bdRound(c.x, c.y, BD_POOL, BD_FIRE[1]); bdSparks(c.x, c.y, 12, 14, 26); cb.shake = { from: cb.real, ms: 120, amp: 2 }; bdOut(c);
    cbLog(`${A.name.padEnd(15)}  the candle takes it for Lio, and goes out`); return true;
  }
  if (!cbStrikeHero(cb.enemies.find(o => o.boss), inside, A.name, A.dmg)) return false;
  if (h.hurtAt === cb.g && was !== cb.g) cbHeroStruck(by, null, A.dmg);
  return true;
}
const bdOut = c => { if (c.lit) { c.lit = false; c.since = cb.g; } };
function bdBurns(c) { if (c.lit) return; c.lit = true; c.since = cb.g; cbImpact('flare-hit', c.x, c.y - 22); bdSparks(c.x, c.y, 9, 4, 22); }
function bdHurt(e, h, notes) {                         // a blow on him (cbHit): found, it counts twice; in the light the dark burns
  if (!cb.bed || BOSSES[e.boss]?.night !== true) return; const a = e.act;
  if (a?.kind === 'bed' && a.st === 'hidden') {
    h.dmg *= 2; notes.push('FOUND HIM'); bdLetGo(e); bdSparks(e.x, e.y, 18, 16, 40); cb.shake = { from: cb.real, ms: 260, amp: 4 }; bdEnter(e, a, 'found');
  } else if (bdLight(e.x, e.y)) { h.dmg = Math.round(h.dmg * 1.5); notes.push('BURNS in the candlelight'); bdSparks(e.x, e.y, 14, 16, 60); }
}

// ---- his moves
function bdStart(e, A) {
  const N = bdOf(), p = e.phase > 1 ? 1 : 0, a = e.act = { kind: 'bed', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true, lead: 0, done: true, mark: null };
  if (!N.candles.length) bdBegins(e);
  bdLetGo(e);
  if (A.shape === 'claps') { a.more = BD_MANY.claps[p]; bdClaps(e, a, 'apart'); }
  else if (A.shape === 'puppets') { a.more = BD_MANY.bites[p]; bdMakesRoom(e, a, 'lamp'); }
  else if (A.shape === 'grabs') { a.more = BD_MANY.grabs[p]; bdEnter(e, a, 'kneel'); }
  else if (A.shape === 'hides') { e.aim = 90; bdEnter(e, a, 'hush'); }
  else if (A.shape === 'boo') { a.more = BD_MANY.boos[p]; bdEnter(e, a, 'duck'); }
  else if (A.shape === 'guardian') { a.strokes = bdStrokes(); bdMakesRoom(e, a, 'hoist'); }
  else { a.what = N.began === null ? 'night' : p && !N.deep ? 'dark' : 'blow'; bdEnter(e, a, 'breathe'); bdTell(a, null, bdLong(e, 'breathe') + BD_BLOWS); }
}
function bdMakesRoom(e, a, then) {                     // his shadows need a floor to lie on: if Lio stands at his side, off he leaps first
  const h = cb.hero, R = BOSSES[e.boss].room; let best = 0; a.then = then; a.to = null;
  if (apart(h, e) < 100) for (let i = 0; i < 48; i++) {                    // to 150 px from him, but no farther round him than it needs
    const t = i / 12 * Math.PI, far = i < 24 ? 150 : 125, x = h.x + Math.cos(t) * far, y = h.y + Math.sin(t) * far, good = far - 0.2 * Math.hypot(x - e.x, y - e.y);
    if (good > best && x > R[0] && x < R[2] && y > R[1] && y < R[3] && !gbShut(e, x, y)) { best = good; a.to = [x, y]; }
  }
  a.from = [e.x, e.y]; bdEnter(e, a, a.to ? 'flits' : then);
}
function bdStrokes() {                                 // of the guard: each once, in any order, and two more, none twice running
  const all = ['sweep', 'thrust', 'stomp'], mix = () => [...all].sort(() => Math.random() - 0.5), one = mix(), two = mix().filter(s => s !== one[2]); return [...one, ...two.slice(0, 2)];
}
function bdBegins(e) {                                 // mother's candles, and what goes on by itself
  const N = bdOf(), later = { puppets: 4000, grabs: 9000, boo: 2500, hides: 15000, fwooo: 12000 };
  for (const [k, ms] of Object.entries(later)) e.cd[k] = cb.g + ms;     // one after another
  N.candles = BD_CANDLES.map(([x, y]) => bdCandle(x, y));
  N.eyes = BD_CORNERS.map(([x, y], i) => ({ x, y, sort: [1, 0, 2][i % 3], since: null, until: 0, shut: Infinity }));
  bdAdd({ y: 0, draw: () => {}, update: step => {
    N.basks = bdHeld(N.basks + (bdLight(cb.hero.x, cb.hero.y) ? step : -step * 0.7), 0, 6000);
    if (N.basks < 1600 && N.candles.some(c => !c.lit) || N.basks < 2400 && Math.random() < 0.02) e.cd.fwooo = Math.max(e.cd.fwooo, cb.g + 60);       // (he blows when all is bright, or Lio stays in it)
    for (const q of N.eyes) {
      const shy = N.ended !== null || !!bdLight(q.x, q.y) || Math.hypot(cb.hero.x - q.x, cb.hero.y - q.y) < 30;
      if (q.since === null) { if (!shy && cb.g >= q.shut) { q.since = cb.g; q.until = cb.g + 1800 + Math.random() * 3400; } } else if (shy || cb.g >= q.until) { q.since = null; q.shut = cb.g + (shy ? 900 : 130); }
    }
  } });
}
function bdEnter(e, a, st) { a.lead += cb.g - a.g0; a.st = st; a.g0 = cb.g; e.since = cb.g; }
function bdTell(a, mark, ms) { a.lead = 0; a.tells = ms; a.mark = mark; a.done = false; a.landed = null; }
function bdLetGo(e) {                                  // all that he plays with is gone
  const N = bdOf(); N.puppet.on = N.boot.on = false; N.beam.far = 0; for (const o of N.heaps) o.goes(); N.heaps = []; e.away = false; e.gbLift = 0; if (e.act) e.act.mark = null;
}
function bdStep(e) {                                   // one step of a move; at its end he rests (gbStep)
  const N = bdOf(), P = N.puppet, a = e.act, A = a.A, h = cb.hero, p = e.phase > 1 ? 1 : 0, ms = cb.g - a.g0, all = bdLong(e, a.st), k = Math.min(1, ms / all), over = ms >= all, soon = !a.done;
  const next = st => bdEnter(e, a, st), lands = amp => { a.done = true; a.landed = cb.g; if (amp) cb.shake = { from: cb.real, ms: 180, amp }; }, looks = () => { e.aim = glDir(angTo(e, h)) * 45; };
  switch (a.st) {
    case 'breathe':
      if (a.what === 'blow' && k < 0.6) { looks(); const [ux, uy] = uv(e.aim); a.mark = bdFan(e.x, e.y, 210, bdUnit(ux, uy / BD_FLAT), 52 * Math.PI / 180, BD_FLAT, BD_BREATH); }
      if (over) next('blow'); break;
    case 'blow': if (soon && ms >= BD_BLOWS) { lands(0); bdFwooo(e, a); } if (over) bdRests(e, a); break;
    case 'apart': case 'again': if (over) next('pat'); break;
    case 'pat':
      if (soon && ms >= BD_HITS) { lands(3); for (const [x, y] of a.pats) cb.anims.push({ imp: true, name: 'smash-hit', x, y: y - 46, g0: cb.g }); bdBites({ x: a.x, y: a.y + (N.upright ? -2 : 2) }, a.mark.inside, A); }
      if (a.more > 0 && ms >= BD_HITS + BD_STEP) bdClaps(e, a, 'again'); else if (over) bdRests(e, a); break;
    case 'lamp':
      looks(); bdShines(e, h.x, h.y, 0.46); N.beam.far = Math.floor(k * 4) / 4 * BD_BEAM;
      if (over) { Object.assign(P, { way: N.beam.way, out: -40, turns: {}, thin: {}, smear: null }); if (N.bird) { a.more = BD_MANY.flights[p]; bdFlutters(e, a, e.x, e.y); } else bdGapes(e, a); } break;
    case 'gape': {
      const j = bdBeats(ms), open = bdHeld(j / (all * 0.75), 0, 1), shiver = open >= 1 && j / BD_STEP % 2 ? 2 : 0;
      bdTurns(e, a, j / 250); P.turns = { skull: 22 * open - shiver, jaw: -34 * open + shiver }; P.out -= 12 * open; if (over) next('snap'); break;
    }
    case 'snap': {
      const late = ms >= BD_FALLS; P.turns = { skull: late ? -2 : 8, jaw: late ? 2 : -12 }; P.out = a.out1 + (late ? 3 : 8);
      if (soon && late) { lands(3); cbImpact('shadow-hit', a.x, a.y - 8); bdBites(e, a.mark.inside, A); }
      if (over) { if (a.more > 0) bdGapes(e, a); else if (p) { a.more = 2; bdFlutters(e, a, e.x, e.y); } else { N.bird = true; next('snuff'); } } break;
    }
    case 'flutter': { const s = Math.min(1, ms / 330); P.way = bdBetween(a.way0, a.way1, s); bdFlaps(P); if (a.from[0] === e.x) bdShines(e, h.x, h.y, 0.46); if (over) next('flies'); break; }
    case 'flies': {
      const [fx, fy] = a.from, [ux, uy] = bdUnit(a.x - fx, a.y - fy), far = (Math.hypot(a.x - fx, a.y - fy) + 24) * k * (k + (1 - k) * 0.7), his = (h.x - fx) * ux + (h.y - fy) * uy;
      P.x = fx + ux * far; P.y = fy + uy * far; bdFlaps(P);
      if (soon && a.mark.inside(h.x, h.y) && Math.abs(his - far) < 20) { a.done = true; bdBites({ x: h.x - ux * 10, y: h.y - uy * 10 }, a.mark.inside, A); }
      if (over) { a.mark = null; if (--a.more > 0) bdFlutters(e, a, a.x, a.y); else { N.bird = false; P.on = false; next('snuff'); } } break;
    }
    case 'snuff': case 'lower': P.on = N.boot.on = false; N.beam.far = BD_BEAM * (1 - Math.ceil(k * 2) / 2); if (over) bdRests(e, a); break;
    case 'flits':
      e.x = a.from[0] + (a.to[0] - a.from[0]) * k; e.y = a.from[1] + (a.to[1] - a.from[1]) * k; e.gbLift = 40 * Math.max(0, Math.sin(Math.PI * k)); looks();
      if (over) { e.gbLift = 0; bdPuff('step-dust', e.x, e.y); next(a.then); } break;
    case 'kneel': looks(); if (over) { cb.shake = { from: cb.real, ms: 200, amp: 1 }; a.next = cb.g; next('reach'); } break;
    case 'reach':
      if (a.more > 0 && cb.g >= a.next) {
        a.more--; a.next = cb.g + (p ? 320 : 400); bdGrab(e, ...bdOnFloor(...bdAhead(h, p && a.more % 2 ? 260 : 0)), p ? 600 : 640, A);
      } else if (a.more <= 0 && cb.g >= a.next + 700) next('pull'); break;
    case 'duck': if (over) bdSquashes(e, a); break;
    case 'squash':
      if (k < 0.45) { a.x = Math.round(h.x); a.y = Math.round(h.y); a.mark = bdRing(a.x, a.y, BD_LOUD); }           // it follows him, then it stands
      if (over) { a.from = [e.x, e.y]; a.to = bdRightThere(e, a.x, a.y); if (Math.hypot(a.to[0] - e.x, a.to[1] - e.y) > 4) e.aim = Math.atan2(a.to[1] - e.y, a.to[0] - e.x) * 180 / Math.PI; next('spring'); } break;
    case 'spring':
      e.x = a.from[0] + (a.to[0] - a.from[0]) * k; e.y = a.from[1] + (a.to[1] - a.from[1]) * k; e.gbLift = 38 * Math.max(0, Math.sin(Math.PI * Math.min(1, k + 0.08)));
      if (over) { e.gbLift = 0; lands(0); bdShout(e.x, e.y); bdFingers(a.x, a.y); bdPuff('step-dust', e.x, e.y); looks(); bdBites(e, a.mark.inside, bdAbility(e, 'boo')); next('roar'); } break;
    case 'roar': if (over) { if (a.more > 0) bdSquashes(e, a); else next('settle'); } break;
    case 'hush': if (over) bdRunsAbout(e, a); break;
    case 'shuffle':
      N.heaps.forEach((o, i) => { [o.x, o.y] = bdRunAt(a.legs, i, k); });
      if (over) { const his = N.heaps.shift(); e.x = his.x; e.y = his.y; e.away = false; e.aim = 90; e.view = 2; his.until = cb.g; for (const o of N.heaps) o.lies = true; a.next = cb.g + 200; a.tired = cb.g + 1500; next('hidden'); } break;
    case 'hidden':
      if (cb.g >= a.next) { a.next = cb.g + 760; bdRound(e.x, e.y + 2, 17, '#ceecff'); }          // somebody sobs
      if (cb.g >= a.tired) { a.tired = cb.g + (p ? 620 : 850); N.heaps.find(o => o.jumped === null)?.struck(); }       // and the others can't lie still for long
      if (over) { for (const o of N.heaps) o.goes(); N.heaps = []; a.more = 1; bdSquashes(e, a); } break;
    case 'hoist':
      looks(); bdShines(e, h.x, h.y, 0.6); N.beam.far = Math.floor(k * 4) / 4 * (BD_BEAM + 20);
      Object.assign(P, { on: k > 0.3, what: 'guard', least: 0, x: e.x, y: e.y, way: N.beam.way, out: 0, thin: {}, turns: {}, smear: null, grow: 0.2 + 0.7 * Math.floor(k * 6) / 6 }); if (over) bdLooms(e, a); break;
    case 'looms': bdGuards(e, a, ms); if (over) next('strikes'); break;
    case 'strikes':
      bdGuards(e, a, ms);
      if (soon && ms >= BD_FALLS) {
        lands(a.stroke === 'stomp' ? 5 : 3); if (a.stroke === 'stomp') { bdRound(a.x, a.y, 66, BD_PALE); for (const [x, y] of [[-40, 8], [40, 8], [-22, -14], [22, -14]]) bdPuff('step-dust', a.x + x, a.y + y); }
        const [x, y] = a.stroke === 'stomp' ? [a.x, a.y] : bdOn(P, 'sword', 0, 0); bdBites({ x, y }, a.mark.inside, A);
      }
      if (over) { N.boot.on = false; P.smear = null; if (a.strokes.length) bdLooms(e, a); else next('lower'); } break;
    default: if (over) bdRests(e, a);                  // pull, settle, found
  }
}
function bdRests(e, a) { bdLetGo(e); a.end = cb.g; }
const bdAbility = (e, id) => gbAbility(BOSSES[e.boss], id);
function bdPose(e, a, t = cb.g) {                      // which of his drawings is up: [action, drawing]
  const [, , act, seen] = BD_OWN[a.st], ms = Math.max(0, t - a.g0);
  if (a.st === 'shuffle' || a.st === 'hidden') return ['hide', 4 + Math.floor(ms / BD_STEP) % 4];
  if (!seen) { const [, n, d] = BOSSES[e.boss].anims[act]; return [act, Math.floor(ms / d) % n]; }
  return [act, seen[Math.min(seen.length - 1, Math.floor(ms / bdLong(e, a.st) * seen.length))]];
}
// ---- Pat-a-cake: two hands three times as big as Lio's whole head and shoulders, from the left and the right, then from above and below; later two more beside him, the other way round
function bdClaps(e, a, tell) {
  const N = bdOf(), h = cb.hero, p = e.phase > 1 ? 1 : 0; a.more--; N.upright = !N.upright;
  let [x, y] = bdAhead(h, p ? 140 : 0); x = Math.round(bdHeld(x, CB.L + 26, CB.R - 26)); y = Math.round(bdHeld(y, 50, 296)); a.x = x; a.y = y; e.aim = glDir(angTo(e, a)) * 45;
  bdEnter(e, a, tell); const ms = bdLong(e, tell) + BD_HITS, { broad, long, tall } = BD_PAT; a.pats = [[x, y, N.upright]];
  if (p) {
    const at = [[1, 0], [-1, 0], [0, 1], [0, -1]].map(([i, j]) => [x + i * (broad + long + 4), y + j * (tall + 18), !N.upright]).filter(q => q[0] > CB.L + 40 && q[0] < CB.R - 40 && q[1] > 66 && q[1] < 286);
    if (at.length) a.pats.push(at[Math.floor(Math.random() * at.length)]);
  }
  const red = a.pats.map(([px, py, up]) => up ? bdBand(px, py - tall, 0, tall * 2, broad) : bdBand(px - long, py, long * 2, 0, broad));
  bdTell(a, { inside: (u, v) => red.some(m => m.inside(u, v)), draw: (...q) => red.forEach(m => m.draw(...q)) }, ms);
  for (const [px, py, up] of a.pats) for (const s of [-1, 1]) {
    let plan = [[0, 0], [83, 1], [166, 2], [ms - 166, 3], [ms - 83, 4], [ms, 5], [ms + 180, 2], [ms + 245, 1], [ms + 310, 0], [ms + 370, -1]], off = up ? [0, -40] : [s * 54, 0];
    if (up && s > 0) { off = [0, 58]; plan = [[0, 0], [ms - 166, 1], ...plan.slice(4)]; }      // the one before him only shows its fingers, or he would be hidden behind it
    N.hands.push(bdHand(px + off[0], py + off[1], up ? (s < 0 ? 2 : 3) : s < 0 ? 0 : 1, plan, up ? [px, py + s * 12] : [px + s * 13, py], [ms - 83, ms]));
  }
}
function bdFingers(x, y) {                             // BOO!: all round him they snatch out of the floor
  for (let i = 0; i < 9; i++) { const t = (i + 0.5) / 9 * Math.PI * 2, late = i % 3 * 28; bdHand(x + Math.cos(t) * BD_LOUD * 0.8, y + Math.sin(t) * BD_LOUD * 0.8 * BD_FLAT, 4, [[0, -1], [late, 0], [late + 60, 1], [late + 230, 0], [late + 320, -1]], null, null, true); }
}
function bdHand(x0, y0, row, plan, goal, slides, small) {      // out of the floor. plan: from when on it shows which drawing (-1: none); the last one is its end
  const o = { x: x0, y: y0, g0: cb.g, plan };
  o.update = () => { const ms = cb.g - o.g0; if (goal) { const k = bdHeld((ms - slides[0]) / (slides[1] - slides[0]), 0, 1) ** 2; o.x = x0 + (goal[0] - x0) * k; o.y = y0 + (goal[1] - y0) * k; } if (ms >= o.plan.at(-1)[0]) o.until = cb.g; };
  o.draw = ctx => { let f = -1; for (const [at, d] of o.plan) if (cb.g - o.g0 >= at) f = d; if (f < 0) return; const X = Math.round(o.x), Y = Math.round(o.y);
    if (small) blit(ctx, BD_PIC.hand, f * 56, row * 72, 56, 72, X - 28, Y - 67); else blit(ctx, BD_PIC.big, f * 84, row * 108, 84, 108, X - 42, Y - 101);
  };
  o.goes = () => { const ms = cb.g - o.g0; o.plan = [[0, 1], [ms + 60, 0], [ms + 120, -1]]; o.gone = true; }; return bdAdd(o);
}
// ---- Under the Bed: a ring closes where Lio stands, fingers come up behind him, and then the hand is out before him, and shut
function bdGrab(e, x, y, tells, A) {
  const o = bdHand(x, y, 4, [[0, -1], [tells * 0.4, 0], [tells - 60, 1], [tells, 4], [tells + 83, 2], [tells + 166, 5], [tells + 380, 1], [tells + 440, 0], [tells + 500, -1]]), g0 = cb.g, was = o.update; let struck = false;
  o.ring = bdRing(x, y, BD_GRASP); o.left = () => tells - (cb.g - g0); o.sortY = () => y + (struck ? 6 : -8);
  o.update = () => { was(); if (!struck && !o.gone && o.left() <= 0) { struck = true; for (const s of [-1, 1]) bdPuff('step-dust', x + s * 17, y + 2); bdBites({ x, y: y + 1 }, o.ring.inside, A); } };
  bdAdd({ ground: true, until: g0 + tells + 60, draw: ctx => { if (!o.gone) o.ring.draw(ctx, 1 - o.left() / tells, struck); } }); bdOf().hands.push(o);
}
// ---- Hide-and-Seek: blankets too many. They run about, and lie still. Under his one there are toes, and somebody sobs. The others can't wait: one after another jumps up
const BD_LEAPS = 498;                                  // ms from a blow, or from when it can't wait any longer
function bdRunsAbout(e, a) {
  const N = bdOf(), h = cb.hero; let at = []; const left = [...BD_HIDES].sort(() => Math.random() - 0.5), want = BD_MANY.blankets[e.phase > 1 ? 1 : 0];
  for (const [near, by] of [[62, 56], [44, 42], [44, 34]]) for (const q of left) { const d = Math.hypot(q[0] - h.x, q[1] - h.y); if (at.length < want && d > near && d < 170 && !gbShut(e, ...q) && at.every(r => Math.hypot(r[0] - q[0], r[1] - q[1]) > by)) at.push(q); }
  a.legs = [at.map(() => [e.x, e.y])];
  for (let i = 0; i < 3; i++) { at = [...at.slice(1), at[0]]; if (i === 1) at.reverse(); a.legs.push(at); }
  N.heaps = at.map((_, i) => bdHeap(e, i === 0, a.A)); e.away = true; bdEnter(e, a, 'shuffle');
}
function bdRunAt(legs, i, k) {                         // where that one is, as they run
  const l = Math.min(2, Math.floor(k * 3)), v = k * 3 - l, u = v * v * (3 - 2 * v), [ax, ay] = legs[l][i], [bx, by] = legs[l + 1][i], d = Math.hypot(bx - ax, by - ay) || 1, off = Math.sin(Math.PI * u) * Math.min(18, d * 0.2);
  return [Math.round(ax + (bx - ax) * u + (by - ay) / d * off), Math.round(ay + (by - ay) * u - (bx - ax) / d * off * 0.7)];
}
function bdHeap(e, his, A) {                           // a blanket with nobody under it: who strikes it is told off (his own is his sheet's, while it runs)
  const B = BOSSES[e.boss], o = { x: e.x, y: e.y, lies: false, jumped: null }, ring = () => bdRing(o.x, o.y, BD_LOUD); let struck = false;
  o.struck = () => { if (!o.lies || o.jumped !== null) return; o.jumped = cb.g; cb.shake = { from: cb.real, ms: 80, amp: 1 }; bdAdd({ ground: true, until: cb.g + BD_LEAPS + 60, draw: ctx => ring().draw(ctx, (cb.g - o.jumped) / BD_LEAPS, struck) }); };
  o.update = () => {
    if (o.jumped === null) return; const ms = cb.g - o.jumped;
    if (!struck && ms >= BD_LEAPS) { struck = true; bdShout(o.x, o.y); bdFingers(o.x, o.y); bdBites(o, ring().inside, A); }
    if (ms >= BD_LEAPS + 415) o.goes();
  };
  o.draw = ctx => {
    ctx.fillStyle = 'rgba(12,21,41,0.35)'; ctx.beginPath(); ctx.ellipse(o.x, o.y + 1, 18, 4, 0, 0, Math.PI * 2); ctx.fill();
    if (his) { blit(ctx, B.anims.hide[3] || B.sheet, (4 + Math.floor((cb.g - e.act.g0) / BD_STEP) % 4) * B.cell, (B.anims.hide[0] + 2) * B.cell, B.cell, B.cell, o.x - B.ax, o.y - B.ay); return; }
    const ms = o.jumped === null ? -1 : cb.g - o.jumped, f = ms < 0 ? (Math.floor(cb.g / 125 + o.x) % 4 + 4) % 4 : ms < BD_LEAPS - BD_STEP ? 0 : ms < BD_LEAPS ? 1 : 2 + Math.floor((ms - BD_LEAPS) / BD_STEP) % 2;
    blit(ctx, BD_PIC.heap, f * 100, ms < 0 ? 0 : 100, 100, 100, o.x - 50, o.y - 89);
  };
  o.goes = () => { if (o.until <= cb.g) return; o.until = cb.g; if (!his) bdPuff('smoke-hop', o.x, o.y - 16); const N = bdOf(); N.heaps = N.heaps.filter(q => q !== o); };
  return bdAdd(o);
}
// ---- Boo!: down he goes, and up again right beside Lio
function bdSquashes(e, a) { a.more--; bdEnter(e, a, 'squash'); a.x = cb.hero.x; a.y = cb.hero.y; bdTell(a, bdRing(a.x, a.y, BD_LOUD), bdLong(e, 'squash') + bdLong(e, 'spring')); }
function bdRightThere(e, x, y) {                       // right behind him, so that one sees both their faces, or at his side
  const s = e.x > x ? 1 : -1, R = BOSSES[e.boss].room;
  for (const [dx, dy] of [[s * 9, -11], [s * -9, -11], [s * 17, 2], [s * -17, 2]]) if (!gbShut(e, x + dx, y + dy)) return [x + dx, y + dy];
  const at = [bdHeld(x, R[0], R[2]), bdHeld(y, R[1], R[3])]; return gbShut(e, ...at) ? [e.x, e.y] : at;
}
function bdShout(x, y) {
  const g0 = cb.g, X = Math.round(bdHeld(x, CB.L + 46, CB.R - 46)), Y = Math.round(Math.max(y - 74, 26)); cb.shake = { from: cb.real, ms: 200, amp: 3 };
  bdAdd({ over: true, until: g0 + 620, draw: ctx => { const ms = cb.g - g0; if (ms < 490 || Math.floor(ms / 33) % 2 === 0) blit(ctx, BD_PIC.boo, (ms < 34 ? 0 : ms < 117 ? 1 : 2 + Math.floor(ms / 100) % 2) * 88, 0, 88, 44, X - 44, Y - 22); } });
}
// ---- Fwooo: at first out goes the day, at half his HP every light, else the candles before him, and Lio is blown off
function bdFwooo(e, a) {
  const N = bdOf(), h = cb.hero;
  if (a.what === 'night') {
    N.at = [e.x, e.y]; N.began = cb.g; bdWind(e.x, e.y, 0, Math.PI, 240); for (const c of N.candles) c.low = cb.g + 300 + apart(c, e) / BD_COMES;           // they all but go out
    cbLog('Fwooo: he blows out the day · only the candles are left'); return;
  }
  if (a.what === 'dark') { bdWind(e.x, e.y, 0, Math.PI, 290); N.candles.forEach(bdOut); N.deep = 1; N.eyes.forEach((q, i) => { q.shut = cb.g + 260 + i * 140; }); cb.shake = { from: cb.real, ms: 420, amp: 5 }; return; }
  bdWind(e.x, e.y, e.aim, 52 * Math.PI / 180, 210); for (const c of N.candles) if (a.mark.inside(c.x, c.y)) bdOut(c);
  if (a.mark.inside(h.x, h.y) && cb.g - cb.lastStep > cbMoves().step.untouchable_ms) { h.knock = { ang: angTo(e, h), v: 46, ms: 320, until: cb.g + 320 }; cbLog('Fwooo           blows Lio away'); }
}
function bdWind(x, y, deg, half, far) {                // his breath, in streaks that curl at their ends
  const g0 = cb.g, m = deg * Math.PI / 180, r = (a, b) => a + Math.random() * (b - a), streaks = Array.from({ length: half > 2 ? 44 : 20 }, () => [m + r(-half, half) * 0.92, r(0, 0.45), r(0.7, 1), r(-8, 8), Math.random() < 0.5 ? 1 : -1]);
  bdAdd({ over: true, until: g0 + 560, draw: ctx => {
    const k = (cb.g - g0) / 560;
    for (const [t, late, most, off, curl] of streaks) for (let i = 0; i < 26; i++) {
      const end = far * most, d = (k * 1.5 - late) * end - i; if (d < 8 || d > end) continue;
      const u = Math.max(0, (d - end + 26) / 26), l = d - 9 * u * u; ctx.fillStyle = i < 10 ? BD_PALE : i < 18 ? 'rgba(214,206,236,0.55)' : 'rgba(138,76,190,0.55)';
      ctx.fillRect(Math.round(x + Math.cos(t) * l), Math.round(y - 16 + (Math.sin(t) * l + off - 9 * u * curl * Math.sin(u * 2.6)) * 0.7), 1, 1);
    }
  } });
}
// ---- Shadow Puppets, and the Guard's Shadow: hands, or the toy, before a candle
const bdTo = (x0, y0, x, y) => [x - x0, (y - y0) / BD_LEAN];           // the way there, on the shadows' ground
const bdBetween = (a, b, k) => { const p = Math.atan2(a[1], a[0]), t = p + angDiff(Math.atan2(b[1], b[0]) * 180 / Math.PI, p * 180 / Math.PI) * Math.PI / 180 * k; return [Math.cos(t), Math.sin(t)]; };
function bdShines(e, x, y, spread) { Object.assign(bdOf().beam, { x: e.x, y: e.y, way: bdUnit(...bdTo(e.x, e.y, x, y)), spread }); }
function bdTurns(e, a, k) { const P = bdOf().puppet, s = 1 - (1 - bdHeld(k, 0, 1)) ** 2; P.x = e.x; P.y = e.y; P.way = bdBetween(a.way0, bdUnit(...bdTo(e.x, e.y, a.x, a.y)), s); P.out = a.out0 + (a.out1 - a.out0) * s; bdShines(e, a.x, a.y, 0.46); }
function bdGapes(e, a) {                               // the wolf opens its jaws round where Lio is
  const P = bdOf().puppet; a.more--; [a.x, a.y] = bdOnFloor(...bdAhead(cb.hero, e.phase > 1 ? 160 : 0));
  const far = Math.max(30, Math.hypot(...bdTo(e.x, e.y, a.x, a.y))); Object.assign(P, { on: true, what: 'wolf', least: 0, grow: bdHeld(far * 1.25 / BD_MOUTH, 0.85, 1.7), thin: {} });
  Object.assign(a, { way0: P.way, out0: P.out, out1: far - BD_MOUTH * P.grow }); bdTurns(e, a, 0); e.aim = glDir(angTo(e, a)) * 45; bdEnter(e, a, 'gape'); bdTell(a, bdRing(a.x, a.y, BD_BITE * P.grow), bdLong(e, 'gape') + BD_FALLS);
}
function bdFlutters(e, a, x, y) {                      // the bird, from there through where he is, as far as the floor goes
  const P = bdOf().puppet, h = cb.hero, d = Math.hypot(h.x - x, h.y - y), [ux, uy] = d > 4 ? bdUnit(h.x - x, h.y - y) : [0, 1]; let far = 0;
  while (far < d || x + ux * (far + 4) > CB.L + 4 && x + ux * (far + 4) < CB.R - 4 && y + uy * (far + 4) > 38 && y + uy * (far + 4) < 302) far += 4;
  Object.assign(P, { on: true, what: 'bird', least: undefined, grow: 1.2, out: 0, x, y: y + 2 }); bdFlaps(P);
  Object.assign(a, { from: [x, y], x: x + ux * far, y: y + uy * far, flight: Math.max(332, (far + 24) / BD_FLIES), way0: P.way, way1: bdUnit(ux, uy / BD_LEAN) });
  e.aim = glDir(angTo(e, h)) * 45; bdEnter(e, a, 'flutter'); bdTell(a, bdBand(x, y, a.x - x, a.y - y, BD_WING), bdLong(e, 'flutter'));
}
function bdFlaps(P) { const f = Math.floor(cb.g / BD_STEP) % 4, t = [-26, 0, 16, 0][f], q = [0.6, 1, 0.86, 1][f]; P.turns = { left: t, right: -t }; P.thin = { left: q, right: q }; }
function bdLooms(e, a) {                               // her next stroke: a sweep all round her, a thrust along a line, or her boot
  const N = bdOf(), P = N.puppet; a.stroke = a.strokes.shift(); N.side = -N.side; [a.x, a.y] = bdOnFloor(...bdAhead(cb.hero, 140));
  const to = bdTo(e.x, e.y, a.x, a.y), far = Math.hypot(...to), grow = bdHeld(far * 1.25 / BD_GUARD, 0.95, 1.6);
  Object.assign(P, { on: true, x: e.x, y: e.y, way: bdUnit(...to), grow, out: bdHeld(far - BD_GUARD * grow, -72, 150), turns: {}, smear: null });
  let arm = bdOn(P, 'sword', 0, 0); const mid = bdPut(P, 67, 0); P.x -= Math.round(arm[0] - mid[0]); P.y -= Math.round(arm[1] - mid[1]); arm = bdOn(P, 'sword', 0, 0);       // her sword arm is in line with him
  const on = [P.way[0], P.way[1] * BD_LEAN], tip = bdOn(P, 'sword', 96 + 34 / grow, 0); a.out0 = P.out; e.aim = glDir(angTo(e, a)) * 45; bdShines(e, a.x, a.y, 0.6);
  bdEnter(e, a, 'looms');
  bdTell(a, a.stroke === 'sweep' ? bdFan(...arm, 97 * grow, P.way, 72 * Math.PI / 180, BD_LEAN) : a.stroke === 'thrust' ? bdBand(...arm, tip[0] - arm[0], tip[1] - arm[1], BD_THRUST) : bdBand(a.x - on[0] * BD_SOLE[1], a.y - on[1] * BD_SOLE[1], on[0] * BD_SOLE[1] * 2, on[1] * BD_SOLE[1] * 2, BD_SOLE[0]), bdLong(e, 'looms') + BD_FALLS);
  Object.assign(N.boot, { x: a.x, y: a.y, way: P.way });
}
function bdGuards(e, a, ms) {                          // how she moves, a drawing at a time
  const N = bdOf(), P = N.puppet, s = N.side, tell = a.st === 'looms', late = ms >= BD_FALLS, k = tell ? 1 - (1 - bdHeld(bdBeats(ms) / (bdLong(e, 'looms') * 0.7), 0, 1)) ** 2 : 1; P.smear = null;
  if (a.stroke === 'sweep') {
    if (tell) P.turns = { sword: 86 * s * k, tail: 8 * s * k, head: 6 * s * k };
    else { P.turns = { sword: (late ? -78 : -20) * s, tail: -14 * s, head: -5 * s }; if (ms < BD_FALLS * 3) P.smear = [(late ? 60 : 86) * s, (late ? -78 : -20) * s]; }
  } else if (a.stroke === 'thrust') { P.turns = { sword: 0, tail: tell ? 10 * k : -16, hang: tell ? 0 : 24 }; P.out = a.out0 + (tell ? -16 * k : late ? 34 : 18); }
  else { P.turns = { sword: 40 * s, tail: 14 }; P.out = a.out0 - 14; P.on = tell && ms < 166; N.boot.on = !P.on; N.boot.grow = tell ? 0.46 + 0.96 * k : 1.66; }      // she leaps: only the shadow of her sole is left, over his head
}
const bdPut = (P, u, w) => {
  const k = PIP_SHADOWS[P.what].size * P.grow, x = Math.max(u * k + P.out, P.least ?? -1e9), y = w * k * (P.way[0] >= -0.001 ? -1 : 1);
  return [P.x + P.way[0] * x - P.way[1] * y, P.y + (P.way[1] * x + P.way[0] * y) * BD_LEAN];
};
const bdOn = (P, part, u, w, turn = P.turns[part] || 0) => {           // a place on one of its parts
  const [u0, w0] = PIP_SHADOWS[P.what].parts[part].at, t = turn * Math.PI / 180, q = w * (P.thin[part] ?? 1); return bdPut(P, u0 + Math.cos(t) * u - Math.sin(t) * q, w0 + Math.sin(t) * u + Math.cos(t) * q);
};
function bdFill(ctx, pts) {                            // in hard pixels: a canvas path has soft edges
  const ys = pts.map(q => q[1]), n = pts.length;
  for (let y = Math.max(0, Math.floor(Math.min(...ys))); y <= Math.min(CB.H - 1, Math.ceil(Math.max(...ys))); y++) {
    const xs = []; for (let i = 0; i < n; i++) { const [ax, ay] = pts[i], [bx, by] = pts[(i + 1) % n]; if (ay <= y + 0.5 !== by <= y + 0.5) xs.push(ax + (y + 0.5 - ay) / (by - ay) * (bx - ax)); }
    xs.sort((p, q) => p - q); for (let i = 0; i + 1 < xs.length; i += 2) { const l = Math.round(xs[i]), r = Math.round(xs[i + 1]); if (r > l) ctx.fillRect(l, y, r - l, 1); }
  }
}
function bdPuppet(ctx, P) {
  if (!P.on) return; const S = PIP_SHADOWS[P.what], p = glStage('puppet'); p.fillStyle = BD_DARK;
  for (const [n, q] of Object.entries(S.parts)) bdFill(p, q.points.map(([u, w]) => bdOn(P, n, u, w)));
  if (P.smear) { const [from, to] = P.smear, arc = Array.from({ length: 9 }, (_, i) => from + (to - from) * i / 8); ctx.fillStyle = BD_SMEAR; bdFill(ctx, [...arc.map(t => bdOn(P, 'sword', 94, 0, t)), ...arc.map((t, i) => bdOn(P, 'sword', 94 - 8 * i, 0, t)).reverse()]); }
  const rim = glPad('rim', STAGE.W, STAGE.H); rim.drawImage(p.canvas, 0, 0); rim.globalCompositeOperation = 'source-in'; rim.fillStyle = BD_RIM; rim.fillRect(0, 0, STAGE.W, STAGE.H);
  for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) glLay(ctx, rim, dx, dy); glLay(ctx, p); ctx.fillStyle = BD_PALE;
  for (const q of S.eyes) { const [x, y] = bdOn(P, q.part, ...q.at), r = Math.max(1, q.r * S.size * P.grow); for (let j = -Math.floor(r); j <= r; j++) { const w = Math.round(Math.sqrt(Math.max(0, r * r - j * j))); ctx.fillRect(Math.round(x) - w, Math.round(y) + j, w * 2 + 1, 1); } }
}

// ---- what all this is made of, in cb.objs
function bdAdd(o) { o.until ??= Infinity; if (!o.ground && !o.over) o.sortY ??= () => o.y; cb.objs.push(o); return o; }
function bdCandle(x, y) {                              // it burns; a bite of the dark puts it out; when its wick has done smoking, a blow of Lio's lights it again
  const c = { x, y, lit: true, since: -1e9, low: -1 }, warm = () => !c.lit && cb.g - c.since >= BD_COLD;
  c.warm = warm; c.struck = () => { if (warm()) { bdBurns(c); cbLog('Lio lights the candle again'); } };
  c.glow = () => { const ms = cb.g - c.since; return !c.lit ? bdHeld(1 - ms / 130, 0, 1) : cb.g < c.low ? 0.45 : Math.min(1, ms / 200) + 0.16 * Math.sin(Math.PI * bdHeld(ms / 420, 0, 1)); };
  c.update = () => { const N = cb.bed; if (N.ended !== null && !bdNightAt(x, y)) bdBurns(c); };
  c.draw = ctx => {
    const ms = cb.g - c.since, t = Math.floor(cb.g), f = c.lit ? (cb.g < c.low ? 8 : ms < 249 ? 8 + Math.floor(ms / BD_STEP) : ((Math.floor(t / 125) + x) % 4 + 4) % 4) : ms < BD_COLD ? 5 + Math.floor(ms / 125) % 3 : 4;
    if (warm()) { if (Math.floor(t / 415) % 2 === 0) bdCircle(ctx, x, y, 13, BD_FIRE[1]); }          // a ring says where a blow lights it
    blit(ctx, BD_PIC.candle, f * 24, 0, 24, 40, x - 12, y - 36);
    if (warm()) { ctx.fillStyle = BD_FIRE[Math.floor(t / 166) % 2 ? 1 : 2]; ctx.fillRect(x - 1, y - 18, 1, 1); for (const i of [0, 1]) { const k = (t + i * 300) % 600 / 600; ctx.fillStyle = BD_FIRE[k < 0.5 ? 1 : 2]; ctx.fillRect(Math.round(x - 1 + 2 * Math.sin(k * 7 + i * 3)), Math.round(y - 20 - 9 * k), 1, 1); } }
  };
  return bdAdd(c);
}
function bdSparks(x, y, n, wide, high) {               // from fire: up, a little to and fro, white, gold, red, out
  const g0 = cb.g, r = (a, b) => a + Math.random() * (b - a), bits = Array.from({ length: n }, () => ({ x: x + r(-wide, wide), y: y - r(0, high), vx: r(-9, 9), vy: r(-42, -16), g: g0 + r(0, 90), ms: r(300, 620), t: r(0, 6.28) }));
  bdAdd({ over: true, until: g0 + 720, draw: ctx => { for (const b of bits) { const ms = cb.g - b.g, k = ms / b.ms; if (ms < 0 || k >= 1) continue; ctx.fillStyle = BD_FIRE[Math.floor(k * 4)]; const s = k < 0.3 ? 2 : 1; ctx.fillRect(Math.round(b.x + b.vx * ms / 1000 + 2 * Math.sin(k * 6 + b.t)), Math.round(b.y + b.vy * ms / 1000), s, s); } } });
}
function bdPuff(name, x, y) {                          // dust, or smoke, that was drawn for the day: here it has the colours of the night
  const g0 = cb.g, I = PROJ.impacts[name]; bdAdd({ y, until: g0 + I.frames * 1000 / I.fps, draw: ctx => bdTint(ctx, Math.round(x) - 40, Math.round(y) - 40, 80, 80, '#8e74d6', p => impactFrame(p, name, Math.floor((cb.g - g0) * I.fps / 1000), Math.round(x), Math.round(y))) });
}
function bdTint(ctx, x, y, w, h, tone, paint) {        // what paint draws there, in other light
  const p = glPad('tint', 160, 160), at = () => p.setTransform(1, 0, 0, 1, -x, -y); at(); paint(p); p.setTransform(1, 0, 0, 1, 0, 0);
  const shape = glPad('tinted', 160, 160); shape.drawImage(p.canvas, 0, 0); p.globalCompositeOperation = 'multiply'; p.fillStyle = tone; p.fillRect(0, 0, w, h); p.globalCompositeOperation = 'destination-in'; p.drawImage(shape.canvas, 0, 0); p.globalCompositeOperation = 'source-over';
  ctx.drawImage(p.canvas, 0, 0, w, h, x, y, w, h);
}
const bdInDark = (x, y) => !!cb.bed && bdNightAt(x, y) && !bdLight(x, y);
function bdDim(ctx, x, y, paint, wide = 60) { if (bdInDark(x, y)) bdTint(ctx, Math.round(x) - wide, Math.round(y) - 90, 2 * wide, 130, '#8f8cc6', paint); else paint(ctx); }      // Lio, and the columns, in the dark
function bdCircle(ctx, x, y, r, tone) {                // a ring on the floor, a pixel wide (mirrors.gd: ring)
  let last = Math.round(r); ctx.fillStyle = tone;
  for (let j = 0; j <= Math.floor(r * 0.5); j++) { const out = Math.round(Math.sqrt(Math.max(0, r * r - 4 * j * j))), w = Math.max(1, last - out); for (const up of j ? [1, -1] : [1]) { ctx.fillRect(x + out, y + j * up, w, 1); ctx.fillRect(x - out - Math.max(0, w - 1), y + j * up, w, 1); } last = out; }
}
function bdEnd(e) {                                    // beaten: the dark burns, and it gets day, from him outward
  const N = cb.bed; if (!N) return; const B = BOSSES[e.boss]; bdLetGo(e); for (const o of N.hands) if (o.until > cb.g) o.goes(); N.hands = [];
  cbAt(e.diedAt + 150 + B.anims.death[1] * B.anims.death[2] + CB_LIES, () => { N.dawn = [e.x, e.y]; N.ended = cb.g; });
}

// ---- the night on the floor (night.gdshader): a multiply, pixel by pixel, in hard steps with a checker between them
const bdHue = ([r, g, b]) => (255 << 24 | Math.round(b * 255) << 16 | Math.round(g * 255) << 8 | Math.round(r * 255)) >>> 0;
const BD_HUES = Object.fromEntries(Object.entries({ day: [1, 1, 1], front: [0.8, 0.62, 0.74], dusk: [0.55, 0.42, 0.66], night: [0.37, 0.3, 0.58], deep: [0.25, 0.2, 0.45], edge: [0.7, 0.48, 0.54], warm: [1, 0.79, 0.55], bright: [1, 0.95, 0.78], pale: [0.74, 0.7, 0.95], white: [0.92, 0.89, 1] }).map(([k, v]) => [k, bdHue(v)]));
const BD_ALL = 640;                                    // px: so far from anywhere to the farthest corner, and its ragged edge
let bdSheet = null;
function bdMap(N) {
  const X = STAGE.X, W_ = STAGE.W;                     // all that the stage shows, the trees beside the floor too
  bdSheet ??= (() => { const c = Object.assign(document.createElement('canvas'), { width: W_, height: CB.H }), p = c.getContext('2d'), d = p.createImageData(W_, CB.H); return { c, p, d, px: new Uint32Array(d.data.buffer) }; })();
  const { p, d, px } = bdSheet, H = BD_HUES, dark = N.deep ? H.deep : H.night, out = (cb.g - N.began) * BD_COMES, back = N.ended === null ? -1 : (cb.g - N.ended) * BD_COMES, t = cb.g / 1000;
  const ragged = (x, y, s) => { const a = Math.atan2(y, x); return Math.hypot(x, y) + 6 * Math.sin(a * 6 + s) + 3 * Math.sin(a * 15 - s * 1.7); };
  px.fill(dark);
  const B = N.beam;
  if (B.far > 0) { const [wx, wy] = B.way, tan = Math.tan(B.spread), l = Math.max(X, Math.floor(B.x - B.far)), r1 = Math.min(X + W_, Math.ceil(B.x + B.far)); for (let y = CB.TOP; y < CB.H; y++) for (let x = l, i = y * W_ + l - X; x < r1; x++, i++) {
    const qx = x - B.x, qy = (y - B.y) / BD_LEAN, along = qx * wx + qy * wy, r = Math.hypot(qx, qy), off = Math.abs(qx * wy - qy * wx) - 5 - along * tan; if (along <= 0 || r >= B.far || off >= 0) continue;
    const rim = Math.min(-off, B.far - r), even = (x + y) % 2 === 0; px[i] = rim < 2 ? (even ? H.pale : dark) : rim < 9 ? H.pale : rim < 11 ? (even ? H.pale : H.white) : H.white;
  } }
  N.candles.forEach((c, n) => {
    const R = BD_POOL * c.glow() * (1 + 0.03 * Math.sin(t * 7 + n * 2.1) + 0.02 * Math.sin(t * 17 + n)); if (R <= 1) return;
    for (let y = Math.max(0, Math.floor(c.y - R * BD_FLAT)); y <= Math.min(CB.H - 1, c.y + R * BD_FLAT); y++) for (let x = Math.floor(c.x - R); x <= c.x + R; x++) {
      const k = Math.hypot(x - c.x, (y - c.y) / BD_FLAT) / R, even = (x + y) % 2 === 0; if (k < 1) px[y * W_ + x - X] = k < 0.46 ? H.bright : k < 0.52 ? (even ? H.bright : H.warm) : k < 0.8 ? H.warm : k < 0.86 ? (even ? H.warm : H.edge) : H.edge;
    }
  });
  if (out < BD_ALL || back >= 0) for (let y = 0, i = 0; y < CB.H; y++) for (let x = X; x < X + W_; x++, i++) {      // it comes, or it goes (reckoned exactly only near its edge)
    const even = (x + y) % 2 === 0, near = (r, a, b, s) => Math.abs(r - Math.hypot(a, b) - 14) > 24 ? r - Math.hypot(a, b) : r - ragged(a, b, s);
    if (out < BD_ALL) { const k = near(out, x - N.at[0], (y - N.at[1]) / 0.72, t * 2); if (k <= 0) { px[i] = H.day; continue; } if (k < 28) { px[i] = k < 9 ? H.front : k < 13 ? (even ? H.front : H.dusk) : k < 24 ? H.dusk : even ? H.dusk : px[i]; } }
    if (back >= 0) { const k = near(back, x - N.dawn[0], (y - N.dawn[1]) / 0.72, t); if (k > 26) px[i] = H.day; else if (k > 14) px[i] = H.warm; else if (k > 0 && px[i] === dark) px[i] = H.edge; }
  }
  p.putImageData(d, 0, 0); return bdSheet.c;
}
function bdNight(ctx) {                                // over the floor, under everyone: the night, the rings on it, the shadows that he throws, and the eyes
  const N = cb.bed; if (!N) return;
  if (N.began !== null && !(N.ended !== null && (cb.g - N.ended) * BD_COMES > BD_ALL)) { ctx.save(); ctx.globalCompositeOperation = 'multiply'; ctx.drawImage(bdMap(N), STAGE.X, 0); ctx.restore(); }
  N.rings = N.rings.filter(r => cb.g - r.g0 < 620); for (const r of N.rings) { const k = (cb.g - r.g0) / 620; if (k < 0.75 || Math.floor(k * 40) % 2) bdCircle(ctx, r.x, r.y, 4 + r.big * Math.sqrt(k), r.tone); }
  bdPuppet(ctx, N.boot);
  for (const q of N.eyes ?? []) if (q.since !== null) { let f = Math.min(2, Math.floor((cb.g - q.since) / 66)); if (f === 2 && Math.abs(cb.hero.x - q.x) > 26) f = cb.hero.x > q.x ? 3 : 4; blit(ctx, BD_PIC.eyes, f * 15, q.sort * 9, 15, 9, q.x - 7, q.y - 5); }
}
function bdTele(ctx, e, a) {                           // what is red lies under his shadows, or they pale just as they strike; only the sole of a boot hides its own
  if (a.mark && (!a.done || a.landed !== null && cb.g - a.landed < 60)) a.mark.draw(ctx, (a.lead + cb.g - a.g0) / (a.tells || 1), a.done);
  bdPuppet(ctx, bdOf().puppet);
}

// ---- the demo's Lio: out of the rings, to the one with toes (now and then to a wrong one first), and he lights the candles again
function bdBot(h) {
  const N = cb.bed, e = N && cb.enemies.find(o => o.boss && !o.dead && BOSSES[o.boss].night); if (!e) return false;
  const a = e.act?.kind === 'bed' ? e.act : null, to = (x, y, away) => { const [ux, uy] = bdUnit(x - h.x, y - h.y), s = away ? -1 : 1; cb.move = [ux * s, uy * s]; return true; };
  const tap = o => { cb.move = [0, 0]; h.aim = angTo(h, o); h.face = dirOf8(h.aim); if (cb.g >= cb.botNext) { cb.botNext = cb.g + 230; cbTap(); } return true; };
  const left = a?.mark && !a.done ? a.tells - (a.lead + cb.g - a.g0) : 1e9;
  if (left < 110 && a.mark.inside(h.x, h.y) && !bdLight(h.x, h.y) && cb.steps > 0 && cb.g - cb.lastStep > 400) { cb.move = [0, 0]; cbStep(); return true; }
  const grab = N.hands.find(o => o.ring && !o.gone && o.left() > 0 && o.ring.inside(h.x, h.y)); if (grab) return to(grab.ring.x + (h.x === grab.ring.x ? 1 : 0), grab.ring.y, true);
  if (a?.st === 'hidden') { a.guess ??= Math.random() < 0.35 && N.heaps.length ? N.heaps[0] : e; const o = a.guess.jumped ? e : a.guess; if (apart(h, o) > 24) return to(o.x, o.y + 12); return tap(o); }
  if (a?.st === 'shuffle') { cb.move = [0, 0]; return true; }
  if (a && left < 1e8) return false;
  const c = N.candles.filter(q => q.warm() && apart(q, h) < 90).sort((p, q) => apart(p, h) - apart(q, h))[0]; if (!c) return false;
  return apart(c, h) > 20 ? to(c.x, c.y + 8) : tap(c);
}
