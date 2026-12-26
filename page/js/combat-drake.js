// Keeper of the Light preview page: the Magma Drake's moves. It is too heavy to fly. So Lio takes the weight off it; and the lighter it gets, the better it flies, and the
// more his own weight counts. The top of its rock is a raft of loose basalt columns in a lake of lava: where something comes down on one end, the other end comes up. The same
// moves as in the game, with its measures (game/scripts/actors/magma_drake.gd, crater.gd; pictures: art/src/handdrawn/drake/things.py). Lio walks here at 64 px a second,
// there at 76: so whatever he has to walk out of, or to, takes its time here, and what he has to outrun is slower, by as much. What it shares with the Scorpion's and the
// Golem's fights is in combat-scorpion.js and combat-golem.js. Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const MD_SHAPES = ['whump', 'lavabreath', 'tailclub', 'outofskin', 'drakeswoop', 'pffft'];
const MD_PIC = Object.fromEntries(['crater', 'lake', 'flood', 'beacon', 'coil', 'caps', 'key', 'stream', 'plunge', 'pool', 'spout', 'thud', 'whump', 'puff', 'rubble', 'lump', 'tail', 'shard',
  'glint', 'word', 'spew'].map(k => [k, `enemies/magma-drake-${k}.png`]));
// its states: ms in its coat and out of it, the action, and which of its drawings are up over that time (null: it loops, or has a way of its own)
const MD_OWN = {
  sleeps: [2000, 2000, 'idle', null], wakes: [835, 835, 'rise', [0, 1, 1, 2, 2]], walks: [3100, 2900, 'walk', null],
  crouches: [500, 500, 'flap_windup', [0, 1, 2]], hops: [83, 83, 'hop', [0]], hangs: [1550, 1550, 'hang', null], strains: [1230, 1230, 'hang', null], plunges: [83, 83, 'plunge', [0]],
  whumps: [249, 249, 'whump', [0, 1, 2]], gathers: [420, 420, 'rise', [0, 1, 2]], again: [330, 330, 'flap_windup', [0, 1, 2]], waits: [3000, 3000, 'whump', [1]], flattened: [2000, 2000, 'flat', null],
  inhales: [700, 700, 'breath_windup', [0, 1, 2, 2]], breathes: [4900, 4900, 'spew', null], coughs: [620, 960, 'idle', null],
  topples: [249, 249, 'topple', [0, 1, 2]], turtle: [2100, 2100, 'back', null], rolls: [249, 249, 'roll', [0, 1, 2]],
  turns: [900, 900, 'walk', null], winds: [860, 860, 'tail_windup', [0, 1, 2, 2]], clubs: [249, 249, 'tail', [0, 1, 2]], stuck: [1500, 1500, 'stuck', null], frees: [166, 166, 'free', [0, 1]],
  sheds: [2700, 2700, 'shed', null], lifts: [249, 249, 'takeoff', [0, 1, 2]], hovers: [780, 780, 'hover', null], swoops: [3600, 3600, 'swoop', null], skids: [249, 249, 'skid', [0, 1, 2]],
  pants: [2300, 2300, 'idle', null], flung: [780, 780, 'bonk', [0]], drops: [166, 166, 'bonk', [1, 2]], fills: [860, 860, 'puff', [0, 1, 2, 2]], jets: [3600, 3600, 'jet', null],
  bonks: [249, 249, 'bonk', [0, 1, 2]], dazed: [1900, 1900, 'dazed', null], flips: [166, 166, 'flip', [0, 1]],
};
const MD_TURNS = [['whump', 'breath', 'club'], ['swoop', 'puff']];                                        // in turn, in its coat and out of it
const MD_SOFT = ['waits', 'flattened', 'coughs', 'topples', 'turtle', 'stuck', 'pants', 'flung', 'drops', 'bonks', 'dazed'];                // then a blow does half as much again
const MD_HURT = { krak: 0.065, turtle: 0.05, bonk: 0.045, flung: 0.07 };                                   // of its HP: what weight does to it
const MD_STEP = 83, MD_RED = '#e4304c', MD_LETTERS = 'WHUMPKRABONFTLC!', MD_BLACK = [0, 1], MD_HOT = [2, 3];                                        // ms: a drawing; (its fire is orange, so what is red is a colder red); splinters: of basalt, and of what was still molten
const MD_ROOM = [CB.L + 48, 94, CB.R - 48, 258], MD_SKY = [CB.L + 38, 84, CB.R - 38, 266], MD_LIES = [CB.L + 52, 88, CB.R - 52, 262], MD_SPOT = [120, 90], MD_BEACON = [120, 62];                                          // where it stands; how far it flies; where it comes to lie; there it sleeps; and there the Beacon stands
const MD_WALKS = [0.032, 0.056], MD_STRIDE = [2.67, 4.67], MD_CLOSE = 112, MD_AFAR = 200;                  // px a ms; px for a drawing of its walk; px over the ground: it comes nearer than this for its lava, and its club; and is he further off than that, in its coat, it hops over to him
const MD_WHUMP = 80, MD_FLAPS = 2, MD_HANGS = 42, MD_FOLLOWS = 0.052, MD_OVER = [0.22, 380, 1250], MD_IN = 46;          // px: as wide as this it comes down, so often on end, from so high; px a ms: so fast it comes after him up there, and so fast over to him at first, so long, or till it is there; px: so far in the lava comes
const MD_SPOUT = { r: 28, tells: 840, after: [6, 3, 2, 3], every: 2600 };                                // px: where the lake finds a way up; ms: it shows; and so many of them after a WHUMP, a blow of its tail, a swoop; and once its coat has broken the rock, every so many ms
const MD_STONE = [92, 114], MD_BACK = 42;               // px over the ground: so far from it the golden stone is; px: so high its back is
const MD_SPIN = 0.042, MD_TOOMUCH = 126, MD_LEADS = 46;                                                  // degrees a ms: its lava goes round after him; with so much the one way it loses its balance; so far behind him it begins
const MD_SPEWS = [112, 206], MD_BROAD = 32, MD_POOL = 26, MD_THROWN = 460;                                // px over the ground: so far its lava goes, at the least and at the most; so broad; as wide as this it burns where it was; ms: from one gob that it throws off to the next
const MD_CLUB = 72, MD_SMASH = 66, MD_SHAFT = 30, MD_BACKS = 64, MD_CLUBS = 2;                            // px over the ground: so far behind it its club comes down, so wide, its tail so broad, and so far it steps back for that; and so often
const MD_FAST = 0.25, MD_WINGED = 34, MD_DRIFTS = 0.12, MD_HOVERS = 22, MD_SWOOPS = 4, MD_PUFFS = 3;     // px a ms: it swoops, so broad, and gets into line with him before
const MD_JET = 168, MD_FAN = 30, MD_BLOWING = 560, MD_THRUST = 0.195, MD_FLOATS = 7;                      // px over the ground, degrees to either side, ms: its breath; px a ms: and it goes the other way
const MD_PIECES = 18, MD_STAY = 6, MD_PIECE = 34, MD_BURST = 96, MD_HOPS = 40;                           // of its coat, and so many of them stay there; px: as wide as this one comes down, all of it bursts, and its old tail hits the floor
const MD_FLOODS = [[60, 12], [120, 30], [180, 43], [330, 46], [480, 45], [600, 0], [730, 0], [900, 0]];                               // ms: till then each drawing of the flood is up, px: and so far in it burns
const MD_MOUTH = [[58, -17], [40, 3], [0, 11], [-42, 2], [-58, -18], [-40, -39], [0, -47], [42, -38]];    // out of its coat, in each view
const MD_BLOWS = { whump: [66, 18], flood: [39, 0], lava: [27, 0], puddle: [10, 0], spout: [30, 16], gob: [24, 8], burst: [60, 14], club: [60, 16], lump: [30, 8], tail: [24, 6], swoop: [45, 12], jet: [36, 0], rump: [45, 12] };        // how far, and how high, it throws Lio
const MD_KEY = { low: -6, top: 16, runs: 0.27, jumps: 170, tips: [90, 430, 900], gold: 4, struck: 8, loose: 9 };                                       // the loose floor: px; px a ms: the rattle that goes out from a blow; ms: up; ms: the seesaw goes over, stays so, and comes back; and rows of its sheet

const mdOf = () => cb.lava ??= { on: false, roused: false, turn: 0, walked: false, left: 0, goal: MD_SPOT, from: MD_SPOT, at: MD_SPOT, post: null, way: 90, side: 6, wound: 0, dripped: 0, burnt: 0, cracked: 0, paced: 0, trod: 0,
  mark: null, lane: null, shore: null, glints: [], coil: 0, stream: { on: false, up: [0, 0], way: 0, reach: 60, thin: 3.5, thick: 7.5, falls: true, born: 0 }, flood: -9999, embers: [], sees: null, knows: false,
  flaps: 0, clubs: 0, thrown: 0, wells: 0, floor: mdColumns(), blows: [], dents: [], slab: [], gold: -1, tipped: null, back: false };
const mdIt = () => cb.enemies.find(o => o.boss && BOSSES[o.boss].lava);
const mdHalf = () => cb.lava?.roused ? 1 : 0;
const mdAct = e => e?.act?.kind === 'lava' ? e.act : null;
const mdLong = st => MD_OWN[st][mdHalf()];
const mdMove = id => gbAbility(BOSSES[mdIt().boss], id);
const mdAll = k => cb.objs.filter(o => o.lava === k && o.until > cb.g), mdRings = () => cb.objs.filter(o => o.lava && o.ring && o.until > cb.g && o.shows()).map(o => o.ring);          // (all that is red, but for its own mark and lane)
const mdShakes = (amp, ms) => { cb.shake = { from: cb.real, ms, amp }; };
const mdRim = (x, y) => Math.min(x - CB.L - 13, CB.R - 13 - x, y - 41, 290 - y);                                      // how far in from the rock's edge that is
const mdRock = (x, y, pad) => x >= CB.L + 15 + pad && x <= CB.R - 15 - pad && y >= 45 + pad && y <= 292 - pad;        // nobody walks on lava (inArena)
const mdFree = (x, y, wide) => avCols().every(c => Math.hypot((x - c.x) / wide, (y - c.y) / (wide * 0.6)) >= 1);
const mdSky = (x, y) => avKept(MD_SKY, x, y), mdOut = (x, y) => { const [sx, sy] = mdSky(x, y); return Math.hypot(x - sx, y - sy); };
const mdIn = (c, x, y, l = 14, t = 8, r = 14, b = 10) => x > c.x0 - l && x < c.x1 + r && y > c.y0 - t && y < c.y1 + b;
const mdShade = (e, deg) => beastShadow(mdHalf() ? { shadowL: 35, shadowW: 22 } : { shadowL: 45, shadowW: 30 }, deg).slice(0, 2);          // its shadow, in its coat and out of it
function mdStand(x, y, whole = true, room = MD_ROOM, wide = 34) {                                         // there, or as near to it as it has room to stand
  const p = avKept(room, x, y); if (mdFree(...p, wide)) return whole ? p.map(Math.round) : p;
  let best = [120, 170]; for (const c of avCols()) for (let i = 0; i < 16; i++) { const [ux, uy] = uv(i * 22.5), q = [c.x + ux * (wide + 2), c.y + uy * (wide * 0.6 + 2)]; if (avIn(room, ...q) && mdFree(...q, wide) && Math.hypot(q[0] - p[0], q[1] - p[1]) < Math.hypot(best[0] - p[0], best[1] - p[1])) best = q; }
  return best.map(Math.round);
}
function mdUntil(x, y, [ux, uy]) {                     // so far it flies that way: where to, and what is in its way there
  const all = avCols().filter(c => !mdIn(c, x, y)); let q = [x, y];
  for (let i = 0; i < 100; i++) { const n = [q[0] + ux * 4, q[1] + uy * 4], post = all.find(c => mdIn(c, ...n)); if (post) return [q, post]; if (mdOut(...n) > 0.5 && mdOut(...n) >= mdOut(...q)) break; q = n; }
  return [q, null];
}
function mdSeen(x, y, ax, ay) {                        // there, or as near to it as it lies where nothing stands before it and hides it; that way, rather than another
  const [px, py] = avKept(MD_LIES, x, y), to = Math.atan2(ay, ax) * 180 / Math.PI, clear = (qx, qy) => avIn(MD_LIES, qx, qy) && avCols().every(c => !mdIn(c, qx, qy) && (Math.abs(c.x - qx) > 31 || c.y1 < qy || c.y1 - qy > 44));
  for (let r = 0; r < 90; r += 4) for (let i = 0; i < (r ? 24 : 1); i++) { const [ux, uy] = uv(to + Math.floor((i + 1) / 2) * 15 * (i % 2 ? 1 : -1)), q = [Math.round(px + ux * r), Math.round(py + uy * r)]; if (clear(...q)) return q; } return [px, py];
}
function mdOn(e, x, y) {                               // a blow meets it anywhere on what it stands on (nearOn)
  const [ux, uy] = uv(glDir(e.view === undefined ? e.aim : e.view * 45) * 45).map(Math.abs), k = mdHalf() ? 0.76 : 1, q = Math.hypot((x - e.x) / ((22 + 15 * ux) * k), (y - e.y) / ((13 + 7 * uy) * k)); return q <= 1 ? { x, y } : { x: e.x + (x - e.x) / q, y: e.y + (y - e.y) / q };
}
const mdHarms = (move, what, dmg, inside, x, y) => cb.hero.held || ssAloft(cb.hero) ? false : ssHarms(move, what, dmg, inside, x, y, mdIt(), MD_BLOWS);
const mdHurts = (e, how, what, note) => cbHit(e, { what, dmg: e.max * MD_HURT[how], tier: 'heavy', el: 'gold', src: [e.x, e.y + 6], note, own: true });
function mdHurt(e, h, notes) { if (cb.lava && BOSSES[e.boss]?.lava && !h.own && MD_SOFT.includes(mdAct(e)?.st)) { h.dmg = Math.round(h.dmg * 1.5); notes.push('OPEN: +50%'); } }          // a blow on it (cbHit)

// ---- what is red on the floor
const mdDisc = (x, y, r) => cgDisc(x, y, r), mdPath = (x, y, gx, gy, r) => cgLane(x, y, gx, gy, r);          // (nothing of it lies on the crater's wall: cgRed)
function mdMarks(x, y, r) { const K = mdOf(), M = K.mark; x = Math.round(x); y = Math.round(y); if (M && M.landed === null && M.r === r && M.x === x && M.y === y) return; K.mark = Object.assign(mdDisc(x, y, r), { r, x, y, fill: M?.landed === null && M.r === r ? M.fill : 0 }); }
function mdLane(x, y, gx, gy, r, aims = false) {       // (aims: that way it only flies; then it is a dotted line)
  const K = mdOf(), at = [x, y, gx, gy].map(Math.round), L = K.lane; if (L && L.landed === null && L.r === r && L.aims === aims && at.every((v, i) => v === L.line[i])) return; const fill = L?.landed === null ? L.fill : 0;
  K.lane = Object.assign(aims ? { holds: () => false, landed: null, draw: ctx => { const [x0, y0, x1, y1] = at, n = Math.hypot(x1 - x0, y1 - y0); ctx.fillStyle = MD_RED; for (let i = 0; i < n; i++) if (i % 6 < 3) ctx.fillRect(Math.round(x0 + (x1 - x0) * i / n), Math.round(y0 + (y1 - y0) * i / n), 1, 1); } } : mdPath(...at, r), { r, aims, line: at, fill });
}
function mdFan(e) { const K = mdOf(), M = K.mark, at = [e.x, e.y].map(Math.round); if (M && M.fan === e.aim && M.x === at[0] && M.y === at[1] && M.landed === null) return; K.mark = Object.assign(cgFan(...at, MD_JET, e.aim, MD_FAN), { fan: e.aim, x: at[0], y: at[1], fill: M?.landed === null ? M.fill : 0 }); }
function mdShore(ctx, S) {                             // so far the lava will come: a line all round, and the red fills up toward it
  if (!S || S.landed !== null && cb.g - S.landed > 90) return; const tone = S.landed === null ? MD_RED : '#ffffff';
  const band = (x, y, w, h, d) => { if (d <= 0) return; ctx.fillRect(x, y, w, d); ctx.fillRect(x, y + h - d, w, d); ctx.fillRect(x, y + d, d, h - 2 * d); ctx.fillRect(x + w - d, y + d, d, h - 2 * d); };
  ctx.fillStyle = lcChecker(ctx, tone); band(CB.L + 13, 41, 374, 249, Math.round(Math.ceil(bdHeld(S.fill, 0, 1) * 4) * MD_IN / 4)); ctx.fillStyle = tone; band(CB.L + 11 + MD_IN, 39 + MD_IN, 378 - 2 * MD_IN, 253 - 2 * MD_IN, 2);
}
const mdFlooded = () => { const ms = cb.g - mdOf().flood, i = MD_FLOODS.findIndex(q => ms < q[0]); return i; };                                      // which drawing of the flood is up

// ---- how it goes on
function mdStart(e, A) {
  const K = mdOf(), h = cb.hero, a = e.act = { kind: 'lava', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true }; if (!K.on) { mdBegins(e, a); return; }
  if (e.phase > 1 && !K.roused) { K.mark = K.lane = null; K.cracked = 0; if ([45, 135].includes(glDir(e.aim) * 45)) e.aim = 90; a.A = mdMove('skin'); mdEnter(e, a, 'sheds'); return; }          // it goes dark
  const turns = MD_TURNS[mdHalf()], id = turns[K.turn % turns.length]; a.A = mdMove(id); const off = ssFar(h.x, h.y, e.x, e.y); if (['breath', 'club', 'puff'].includes(id) && off > MD_CLOSE && !K.walked) { if (off > MD_AFAR && !K.roused) { K.turn--; a.A = mdMove('whump'); mdTurn(e, a); } else mdEnter(e, a, 'walks'); K.walked = true; return; } mdTurn(e, a);          // (on foot it would never get there)
}
function mdEnter(e, a, st) { a.st = st; a.g0 = cb.g; a.did = false; e.since = cb.g; }
function mdRests(e, a, ms) { const K = mdOf(); K.mark = K.lane = null; K.glints = []; K.stream.on = false; e.gbLift = 0; e.outside = false; a.end = cb.g; a.rest = ms; }
function mdBegins(e, a) {                              // it sleeps, coiled round the Beacon
  const K = mdOf(), B = BOSSES[e.boss]; B.anims.spew ??= [0, 4, MD_STEP, MD_PIC.spew]; K.on = true; K.coil = 1; e.away = true; e.outside = true; [e.x, e.y] = MD_SPOT; e.aim = 0; ssTurned(e); cbPillars(); PILLARS.push(Object.assign([104, 62, 32, 12], { lava: true }));
  for (let i = 0; i < 30; i++) K.embers.push(cgEmber(Math.random() * 3000)); bdAdd({ lava: 'air', over: true, update: step => mdLives(e, step), draw: ctx => mdAir(ctx) });
  bdAdd({ lava: 'air', sortY: () => K.coil ? 90 : 62, draw: ctx => { if (K.coil) blit(ctx, MD_PIC.coil, (K.coil === 1 ? Math.floor(cb.g / 330) % 4 : K.coil + 2) * 176, 0, 176, 116, 32, -16); else blit(ctx, MD_PIC.beacon, 0, 0, 56, 84, 92, -8); } });
  bdAdd({ lava: 'air', sortY: () => e.y + (uv(K.stream.way)[1] < -0.3 ? -0.3 : 0.3), draw: ctx => mdSpat(ctx, e) });
  for (const near of [false, true]) bdAdd({ lava: 'air', sortY: () => e.y + (near ? 0.2 : -0.2), draw: ctx => { const up = { flattened: 62, turtle: 66, dazed: 42 }[mdAct(e)?.st]; if (up && !e.dead) ssRing(ctx, e.x, e.y - up, near); } });
  avCols().slice(0, 2).forEach((c, i) => bdAdd({ lava: 'air', sortY: () => c.y1 + 0.1, draw: ctx => { if ($('ground').value.startsWith('temple')) blit(ctx, MD_PIC.caps, i * 44, 0, 44, 68, Math.round(c.x) - 22, c.y1 - 56); } })); mdEnter(e, a, 'sleeps');
}
function mdTurn(e, a) {
  const K = mdOf(), move = a.A.id; K.walked = false; K.turn++; ssLooks(e); K.mark = K.lane = null;
  if (move === 'whump') { K.left = 0; K.flaps = MD_FLAPS; mdEnter(e, a, 'crouches'); } else if (move === 'breath') { mdAhead(e); mdEnter(e, a, 'inhales'); } else if (move === 'club') { K.clubs = MD_CLUBS; K.from = [e.x, e.y]; mdAims(e); mdEnter(e, a, 'turns'); }
  else if (move === 'swoop') { K.left = MD_SWOOPS; mdEnter(e, a, 'lifts'); } else { K.left = MD_PUFFS; mdPoints(e, 0); mdEnter(e, a, 'fills'); }
}
function mdStepOn(e, step) {                           // one step of a move; at its end it rests (gbStep)
  const K = mdOf(), a = e.act, h = cb.hero, ms = cb.g - a.g0, all = mdLong(a.st), k = bdHeld(ms / Math.max(1, all), 0, 1), over = ms >= all, next = st => mdEnter(e, a, st), rest = BOSSES[e.boss].rest[mdHalf()];
  const puffs = (dx, dy, size) => mdPuff(e.x + dx, e.y + dy, size);
  switch (a.st) {
    case 'sleeps': K.coil = ms > 1650 ? 3 : ms > 1250 ? 2 : 1; if (over) { K.coil = 0; e.away = e.outside = false; e.aim = 0; ssTurned(e); puffs(-40, -4, 2); next('wakes'); } break;
    case 'wakes': if (over) { a.A = mdMove('whump'); mdTurn(e, a); } break;
    case 'walks': {
      ssLooks(e); const way = gbWay(e, h), was = [e.x, e.y], v = MD_WALKS[mdHalf()] * step; cbClampMove(e, e.x + way[0] * v, e.y + way[1] * v * 0.76, (x, y) => gbShut(e, x, y)); K.paced += Math.hypot(e.x - was[0], e.y - was[1]);
      const n = Math.floor(K.paced / MD_STRIDE[0] / 4); if (!K.roused && n !== K.trod) { K.trod = n; mdShakes(1, 90); mdRattles(e.x, e.y, 2, 62); }                                    // the whole rock feels each step
      if ((over || ssFar(h.x, h.y, e.x, e.y) < MD_CLOSE - 14) && gbStood(e)) mdTurn(e, a); break;
    }
    case 'crouches': case 'again': if (k < 0.5) ssLooks(e); if (over) { ssTurned(e); K.left = 0; K.at = [e.x, e.y]; for (const dx of [-26, 0, 26]) puffs(dx, 4, 2); mdRattles(e.x, e.y, 3, 60); mdSays(e.x - 26, e.y - 96, 'FLAP!'); next('hops'); } break;
    case 'hops': e.gbLift = 12 * k; if (over) next('hangs'); break;
    case 'hangs': case 'strains': mdHangs(e, a, ms, step, k, over); break;
    case 'plunges': e.gbLift = MD_HANGS * (1 - k * k); e.outside = e.gbLift > 30; if (over) mdLands(e, a); break;
    case 'whumps': if (over) next(mdAll('throw').length ? 'waits' : 'gathers'); break;
    case 'waits': if (over) next('gathers'); break;
    case 'gathers': if (over && a.A.id === 'whump' && --K.flaps > 0) next('again'); else if (over) mdRests(e, a, 220); break;                                     // it believes it can fly: so once more
    case 'frees': if (over && K.clubs > 0) { K.from = [e.x, e.y]; mdAims(e); next('turns'); break; }
    case 'flips': case 'rolls': if (over) mdRests(e, a, rest); break;
    case 'flattened': if (over) next('gathers'); break;
    case 'inhales': if (k < 0.6) { ssLooks(e); mdAhead(e); } K.lane.fill = k; if (over) mdBreathes(e, a); break;
    case 'breathes': mdRound(e, a, ms, step); if (a.st === 'breathes' && over) mdCoughs(e, a); break;
    case 'coughs': if (Math.floor(ms / 130) > K.left && K.left < 6) { const [x, y] = K.roused ? MD_MOUTH[e.view] : mdMouth(K.way); if (++K.left === 1) mdSays(e.x, e.y - (K.roused ? 56 : 92), 'COFF!'); puffs(x + Math.random() * 14 - 7, y + Math.random() * 10 - 8, 1 + Math.floor(Math.random() * 2)); } if (over) mdRests(e, a, rest); break;
    case 'topples': if (!a.did && k > 0.7) { a.did = true; mdShakes(6, 340); mdRattles(e.x, e.y, 6, 110); mdWhumps(e.x, e.y, 'WHUMP!', -92); mdHurts(e, 'turtle', 'Its own mountain', 'on its back: STRIKE'); } if (over) next('turtle'); break;
    case 'turtle': if (over) next('rolls'); break;
    case 'turns': mdAims(e); K.paced += MD_WALKS[0] * step; if ((e.view === glDir(e.aim) || over) && gbStood(e)) { ssTurned(e); K.from = [e.x, e.y]; next('winds'); } break;
    case 'winds': { if (k < 0.5) mdAims(e); const u = bdHeld(k / 0.62, 0, 1), s = u * u * (3 - 2 * u); e.x = Math.round(K.from[0] + (K.goal[0] - K.from[0]) * s); e.y = Math.round(K.from[1] + (K.goal[1] - K.from[1]) * s); K.mark.fill = K.lane.fill = k; if (over) { ssTurned(e); next('clubs'); } break; }
    case 'clubs': if (!a.did && ms >= MD_STEP) mdClubs(e, a); if (over) { K.clubs--; next(K.clubs > 0 ? 'frees' : 'stuck'); } break;                                // the last time it is stuck
    case 'stuck': if (Math.floor(ms / 420) > K.left) { K.left++; mdRattles(...K.at, 2.5, 40); } if (over) { mdShards(...K.at, 7, MD_BLACK, 0, 6); mdPuff(...K.at, 2); next('frees'); } break;                             // it tugs
    case 'sheds': mdSheds(e, a, ms); if (over) mdRests(e, a, 240); break;
    default: mdFlies(e, a, ms, k, over, step, next, rest);
  }
}
function mdFlies(e, a, ms, k, over, step, next, rest) {                                                  // what it does without its coat
  const K = mdOf(), h = cb.hero, dusts = how => { const n = Math.floor(ms / 60); if (n > K.cracked) { K.cracked = n; how(); } };
  switch (a.st) {
    case 'lifts': e.gbLift = MD_HOVERS * Math.max(0, k - 0.5) * 2; if (over) next('hovers'); break;
    case 'hovers': e.gbLift = MD_HOVERS + 2 * Math.sin(ms * 0.012); if (k < 0.62 || !K.lane) mdLines(e, step); K.lane.fill = k; if (over) { ssTurned(e); K.from = [e.x, e.y]; K.glints = []; K.cracked = 0; next('swoops'); } break;
    case 'swoops': {
      const left = ssGoes(e, K.goal, MD_FAST * step), u = bdHeld(1 - left / Math.max(1, Math.hypot(K.goal[0] - K.from[0], K.goal[1] - K.from[1])), 0, 1), low = 9; e.gbLift = u < 0.75 ? MD_HOVERS + (low - MD_HOVERS) * Math.min(1, u * 2.5) : low + ((K.left > 1 && !K.post ? MD_HOVERS : low) - low) * (u - 0.75) * 4;
      const [ux, uy] = bdUnit(K.goal[0] - K.from[0], K.goal[1] - K.from[1]); if (!a.did) a.did = !!mdHarms('swoop', a.A.name, a.A.dmg, (x, y) => ssFar(x, y, e.x, e.y) < MD_WINGED + 6, e.x - ux * 20, e.y - uy * 20); dusts(() => mdShards(e.x, e.y, 1, MD_HOT, 10)); K.paced += MD_FAST * step; if (K.paced > 42 && mdRim(e.x, e.y) > 10) { K.paced = 0; mdPuddle(e.x - ux * 14 + Math.random() * 6 - 3, e.y - uy * 14); }          // (it is red-hot: what it flies over burns)
      if (left > 1 && !over) break; K.lane = null; if (K.post) { mdBonks(e, a); break; } mdSpouts(e, MD_SPOUT.after[2]); if (--K.left > 0) next('hovers'); else mdSkids(e, a, 11); break;
    }
    case 'skids': mdSlides(e, k); dusts(() => mdPuff(e.x + Math.random() * 28 - 14, e.y + 2, 1)); if (over) mdSits(e, a); break;
    case 'pants': ssLooks(e); if (mdStoneOn(h)) mdFlung(e, a); else if (over) { mdParts(); mdRests(e, a, rest - 160); } break;
    case 'flung': e.gbLift = 4 * 74 * k * (1 - k); e.outside = e.gbLift > 30; if (over) { mdFalls(e, 'flung', 'It comes down again', 'WHUMP!'); next('drops'); } break;
    case 'fills': if (K.left === 1) e.gbLift = MD_FLOATS * bdHeld((k - 0.1) / 0.5, 0, 1); if (k < 0.6) mdPoints(e, step); K.mark.fill = K.lane.fill = k; if (over) { ssTurned(e); mdLetsGo(e, a); } break;
    case 'jets': { const left = mdJets(e, a, ms, step); if (!(left < 1 && (ms >= MD_BLOWING || K.post)) && !over) break; K.stream.on = false; K.lane = null; if (K.post) { mdBonks(e, a); break; } K.left--; mdSkids(e, a, -9); break; }
    case 'bonks': e.gbLift = 9 * (1 - k) + 32 * k * (1 - k); mdSlides(e, k); if (over) { e.gbLift = 0; next('dazed'); } break;
    case 'drops': if (over) next('dazed'); break;
    case 'dazed': if (over) next('flips'); break;
  }
}
function mdPose(e, a, t = cb.g) {                      // which of its drawings is up: [action, drawing]
  const [, , act, seen] = MD_OWN[a.st], ms = Math.max(0, t - a.g0), all = mdLong(a.st); if (act === 'walk') return [act, Math.floor(mdOf().paced / MD_STRIDE[mdHalf()]) % 8];
  if (a.st === 'sheds') return [act, ms < 900 ? 0 : ms < 1150 ? 1 : ms < 1400 ? 2 : ms < 1700 ? 3 : ms < 1960 ? 4 : 5];                                                     // dark, and nothing moves; then it cracks
  if (!seen) { const [, n, d] = gbRows(BOSSES[e.boss], e, act); return [act, Math.floor(ms / d) % n]; } return [act, seen[Math.min(seen.length - 1, Math.floor(ms / all * seen.length))]];
}
function mdLives(e, step) {                            // whatever it does: what burns him, the embers, and what lies on the floor
  if (e.dead && cb.lava.fall) { const k = bdHeld((cb.g - cb.lava.fall.g0) / 260, 0, 1); mdSlides(e, k); e.gbLift = cb.lava.fall.lift * (1 - k); } const K = mdOf(), h = cb.hero, i = mdFlooded(), into = i < 0 ? 0 : MD_FLOODS[i][1]; if (!e.dead && !K.roused && e.hp < e.max * 0.3) e.hp = Math.round(e.max * 0.3);                                          // in its coat it can't die
  if (!e.dead && into && cb.g >= K.burnt && mdHarms('flood', 'The lake', mdMove('whump').flood, (x, y) => mdRim(x, y) < into - 2, h.x + (h.x < 120 ? -8 : 8), h.y + (h.y < 170 ? -8 : 8))) K.burnt = cb.g + 700;
  K.embers.forEach((b, n) => { b.x += 0.006 * Math.sin(cb.g * 0.0016 + b.sway) * step; b.y -= b.v * step; b.left -= step; if (b.left <= 0 || b.y < 20) K.embers[n] = cgEmber(1600 + Math.random() * 2400); });
  const down = MD_SOFT.includes(mdAct(e)?.st) || e.act?.st === 'sheds'; if (down) K.wells = cb.g; else if (K.roused && !e.dead && cb.g - K.wells > MD_SPOUT.every) { K.wells = cb.g; mdSpouts(e, MD_SPOUT.after[3]); }
  K.blows = K.blows.filter(b => cb.g - b.g0 < b.wide / MD_KEY.runs + MD_KEY.jumps * 2); K.dents = K.dents.filter(d => cb.g - d.g0 < 1300); if (K.tipped !== null && cb.g - K.tipped > MD_KEY.tips[2]) mdParts();
}

// ---- the loose floor: like the keys of a piano. And the seesaw in it, with its golden stone
function mdColumns() {                                 // of each: where it is, how high the rock is there, which stone
  const all = []; for (let r = 0; r < 20; r++) for (let c = 1; c < 24; c++) { const x = -72 + 16 * c, y = 50 + 12 * r + 6 * ((c + 1) % 2); if (y - 5 >= 41 && y + 5 <= 290) all.push([x, y, [0, 1, 0, 2, 1, 0, 0, 1, 2, 0, 1][(c * 5 + r * 3 + (c * c + r) % 7) % 11], [0, 0, 1, 0, 2, 0, 3, 1, 0][(c * 7 + r * 13 + (c * r) % 5) % 9]]); }
  return all.sort((p, q) => p[1] - q[1] || p[0] - q[0]);
}
const mdRattles = (x, y, high, wide) => { mdOf().blows.push({ x, y, g0: cb.g, high, wide }); };
function mdParts() { Object.assign(mdOf(), { slab: [], gold: -1, tipped: null }); }
const mdStoneAt = () => { const K = mdOf(); return K.gold < 0 ? null : K.floor[K.gold]; };
const mdStoneOn = h => { const q = mdStoneAt(); return !!q && mdOf().tipped === null && !h.held && !ssAloft(h) && ssFar(h.x, h.y, q[0], q[1]) <= 15; };
function mdSeesaw(x, y, his) {                         // between there and a stone that Lio can get to they hang together. his: it is his weight that counts, so it lies on his side
  const K = mdOf(), h = cb.hero; let best = -1, least = Infinity; mdParts();
  K.floor.forEach(([qx, qy], i) => {
    const d = ssFar(qx, qy, x, y); if (d < MD_STONE[0] || d > MD_STONE[1] || mdRim(qx, qy) < (his ? 24 : MD_IN + 10) || avCols().some(c => mdIn(c, qx, qy, 16, 10, 16, 14) || sgCuts([c.x0, c.y1, c.x1 - c.x0, c.y1 - c.y0], 4, 4, x, y, qx, qy))) return;
    const off = Math.hypot(qx - h.x, qy - h.y), cost = his ? off : Math.abs(off - 58) + Math.random() * 18; if (cost < least) { least = cost; best = i; }
  });
  if (best < 0) return; const [bx, by] = K.floor[best], dx = bx - x, dy = by - y, long = dx * dx + dy * dy; K.gold = best; K.glints = [[bx, by]];
  K.floor.forEach(([qx, qy], i) => { const u = bdHeld(((qx - x) * dx + (qy - y) * dy) / long, 0, 1); if (Math.hypot(qx - x - dx * u, qy - y - dy * u) <= 8) K.slab.push([i, u]); });
}
function mdKeys(ctx) {                                 // the columns that are up or down just now
  const K = mdOf(), M = MD_KEY, t = cb.g; if (!K.blows.length && !K.dents.length && !K.slab.length) return; const over = new Map(K.slab), ms = K.tipped === null ? 0 : t - K.tipped, [on, stays, back] = M.tips, tip = K.tipped === null ? 0 : ms < on ? ms / on : ms < stays ? 1 : 1 - (ms - stays) / (back - stays);
  K.floor.forEach(([x, y, high, kind], i) => {
    let h = 0, row = kind; for (const b of K.blows) { const d = ssFar(x, y, b.x, b.y), late = t - b.g0 - d / M.runs; if (d < b.wide && late > 0 && late < M.jumps * 2) h += b.high * (1 - d / b.wide) * Math.sin(Math.PI * late / M.jumps) * (late < M.jumps ? 1 : 0.45); }
    for (const d of K.dents) { const off = ssFar(x, y, d.x, d.y), late = t - d.g0; if (off < d.r) { h -= 6 * Math.min(1, (1300 - late) / 400); if (late < 760) row = M.struck; } else if (off < d.r + 24) h += 15 * (1 - Math.abs(off - d.r - 11) / 13) * Math.min(1, late / 70, Math.max(0, 760 - late) / 420); }          // what lies under it goes down, and all round it they stand on end
    const u = over.get(i); if (u !== undefined) { h += K.tipped === null ? 1 + Math.sin(t * 0.021 + u * 5) * 0.6 : tip * (K.back ? M.top + (M.low - M.top) * u : M.low + (M.top - M.low) * u); if (row !== M.struck) row = M.loose; if (i === K.gold) { row = M.gold + Math.min(3, Math.floor(t % 720 / 120)); if (K.tipped === null) h++; } }
    const f = bdHeld(Math.round(h), M.low, M.top); if (f || u !== undefined || row === M.struck) blit(ctx, MD_PIC.key, (f - M.low) * 24, row * 40, 24, 40, x - 12, y - high - 28);
  });
}

// ---- Flap, Flap, WHUMP: up there it paddles, and its wings do what they can
function mdHangs(e, a, ms, step, k, over) {
  const K = mdOf(), h = cb.hero, hangs = a.st === 'hangs', up = hangs ? ms : ms + mdLong('hangs'); if (hangs && !a.did && ms > 330) { a.did = true; mdSays(e.x + 30, e.y - 100 - e.gbLift, 'FLAP!'); }
  if (hangs) { const at = { x: K.at[0], y: K.at[1] }; if (!K.left && ms > MD_OVER[1] && (ms > MD_OVER[2] || Math.hypot(at.x - mdStand(h.x, h.y, false)[0], at.y - mdStand(h.x, h.y, false)[1]) < 8)) K.left = 1; ssGoes(at, [h.x, h.y], (K.left ? MD_FOLLOWS : MD_OVER[0]) * step); K.at = mdStand(at.x, at.y, false); if (Math.hypot(K.at[0] - e.x, K.at[1] - e.y) > 12) e.aim = ssSees(K.at[0] - e.x, K.at[1] - e.y); }
  ssGoes(e, K.at, 0.13 * step); e.gbLift = 12 + (MD_HANGS - 12) * (1 - (1 - Math.min(1, up / 520)) ** 2) + 2.5 * Math.sin(up * 0.019); e.outside = e.gbLift > 30; mdMarks(...K.at, MD_WHUMP); K.mark.fill = hangs ? k * 0.5 : 0.5 + 0.5 * k; if (K.shore) K.shore.fill = k;
  if (!over) return; if (hangs) { K.at = K.at.map(Math.round); mdSeesaw(...K.at, false); K.shore = { fill: 0, landed: null }; mdEnter(e, a, 'strains'); } else { [e.x, e.y] = K.at; ssTurned(e); mdEnter(e, a, 'plunges'); }          // the ring stands still; one of the stones round it is loose; and there the lava will come
}
function mdLands(e, a) {
  const K = mdOf(), h = cb.hero, he = mdStoneOn(h), stone = mdStoneAt(); e.gbLift = 0; e.outside = false; K.mark.landed = cb.g; if (K.shore) K.shore.landed = cb.g; mdShakes(7, 420); mdWhumps(e.x, e.y); mdRift(e.x, e.y, 1); mdRattles(e.x, e.y, 9, 190); K.dents.push({ x: e.x, y: e.y, g0: cb.g, r: 58 }); K.flood = cb.g; K.glints = []; mdSpouts(e, MD_SPOUT.after[0]);
  if (!he) mdHarms('whump', a.A.name, a.A.dmg, K.mark.holds, e.x, e.y); if (stone) { K.from = [stone[0], stone[1]]; K.tipped = cb.g; K.back = false; } mdEnter(e, a, 'whumps');
  if (he) { h.aim = angTo(h, e); h.face = dirOf8(h.aim); mdThrows([e.x, e.y + 1], 820, 78, 0, MD_BACK, true, () => mdKrak(e)); cbLog('The golden stone  up he goes: down on its back!'); }
}
function mdKrak(e) {                                   // all of his weight, on top of all of its own
  const K = mdOf(), a = mdAct(e); K.flaps = 0; mdSays(e.x, e.y - 92, 'KRAK!', 1); mdShards(e.x, e.y + 2, 16, [...MD_BLACK, ...MD_HOT], 44, 14); mdShakes(6, 360); mdRattles(e.x, e.y, 5, 110); mdThrows(mdBeside(e, K.from), 460, 22, MD_BACK, 0); if (e.dead || !a) return; mdEnter(e, a, 'flattened'); mdHurts(e, 'krak', 'KRAK', 'flat on its belly: STRIKE');
}
function mdBeside(e, [x, y]) {                         // a place for Lio, off its back again, on that side
  const d = Math.hypot(x - e.x, y - e.y), to = d > 4 ? Math.atan2(y - e.y, x - e.x) * 180 / Math.PI : 90; for (let i = 0; i < 12; i++) { const [ux, uy] = uv(to + Math.floor((i + 1) / 2) * 30 * (i % 2 ? 1 : -1)), q = [Math.round(e.x + ux * 50), Math.round(e.y + uy * 34)]; if (mdRim(...q) > 12 && !blocked(...q, 6)) return q; } return [e.x, e.y + 30];
}
function mdThrows(to, ms, high, low, up, strikes = false, then = null) {                                 // Lio goes up, and comes down: on something. low, up: so high he sets off, and arrives
  const h = cb.hero, from = [h.x, h.y], g0 = cb.g, by = { x: h.x, y: h.y - 2, cuts: () => {} }; Object.assign(h, { held: { by, until: Infinity }, knock: null, slide: null, hidden: null, seq: strikes ? [['attack', 0, ms * 0.25], ['attack', 1, ms * 0.3], ['attack', 2, ms * 0.31], ['attack', 3, ms * 0.2]] : null, t0: g0, toss: { g0, ms, hgt: high, low, up } }); h.inv = cb.g + ms + 420; cb.charging = cb.down = null;
  const o = bdAdd({ lava: 'throw', y: 0, update: () => { const k = bdHeld((cb.g - g0) / ms, 0, 1); by.x = from[0] + (to[0] - from[0]) * k; by.y = from[1] + (to[1] - from[1]) * k - 2; h.x = by.x; h.y = by.y + 2; if (k < 1) return; o.until = cb.g; h.held = null; [h.x, h.y] = to; if (!up) mdPuff(h.x, h.y - 2, 0); if (then) cbAt(cb.g, then); } });
}

// ---- Lava Breath: all that weight goes round with its head
const mdMouth = deg => { const [x, y] = uv(deg); return [65 * x, 32.5 * y - 17.5]; };
function mdAhead(e) { const h = cb.hero, [ux, uy] = ssToward(e.aim), far = bdHeld(ssFar(h.x, h.y, e.x, e.y) + 12, ...MD_SPEWS); mdLane(e.x + ux * 24, e.y + uy * 24, e.x + ux * far, e.y + uy * far, MD_BROAD); }
function mdBreathes(e, a) {
  const K = mdOf(), h = cb.hero, to = Math.atan2((h.y - e.y) / SS_FLAT, h.x - e.x) * 180 / Math.PI, off = angDiff(to, e.aim); K.lane = null; K.way = Math.abs(off) > MD_LEADS * 0.6 ? e.aim : to - (Math.sign(off) || 1) * MD_LEADS; K.wound = 0; K.cracked = 0; K.left = 0;          // he has left already: it comes after him
  Object.assign(K.stream, { on: true, born: cb.g, up: mdMouth(K.way), way: K.way, reach: MD_SPEWS[0], thin: 4.4, thick: 11, falls: true }); mdSide(e); mdEnter(e, a, 'breathes');
}
const mdSide = e => { const K = mdOf(); K.way = angDiff(K.way, 0); K.side = ((Math.round(K.way / 15) % 24) + 24) % 24; e.aim = glDir(K.way) * 45; };          // it is seen from 24 sides then
function mdRound(e, a, ms, step) {
  const K = mdOf(), S = K.stream, h = cb.hero, to = Math.atan2((h.y - e.y) / SS_FLAT, h.x - e.x) * 180 / Math.PI, off = angDiff(to, K.way), by = ms < 120 ? 0 : bdHeld(off, -MD_SPIN * step, MD_SPIN * step);
  K.way += by; if (Math.abs(off) > 2.3) K.wound = Math.sign(by) === Math.sign(K.wound) || !K.wound ? K.wound + by : by; mdSide(e); S.way = K.way; S.up = mdMouth(K.way);                                          // the one way, and on, and on
  S.reach = mdStops(e, S.reach + bdHeld(bdHeld(ssFar(h.x, h.y, e.x, e.y) + 8, ...MD_SPEWS) - S.reach, -0.11 * step, 0.11 * step)); const [ux, uy] = ssToward(K.way), end = [e.x + ux * S.reach, e.y + uy * S.reach];
  if (ms > 200 && cb.g - K.dripped > 210 && mdRim(...end) > 4) { K.dripped = cb.g; mdPuddle(end[0] + Math.random() * 12 - 6, end[1] + Math.random() * 8 - 4); }
  if (ms > 500 && cb.g - K.thrown > MD_THROWN) { K.thrown = cb.g; const [cx, cy] = ssToward(K.way + (Math.random() * 100 - 50)), more = 46 + Math.random() * 70, to = avKept([CB.L + 24, 56, CB.R - 24, 280], end[0] + cx * more, end[1] + cy * more); mdGob([end[0], end[1]], to); }          // as fast as that it doesn't keep all of it
  if (ms > 160 && cb.g >= K.burnt) { const [cx, cy] = uv(K.way), on = (x, y) => { const dx = x - e.x, dy = (y - e.y) / SS_FLAT, along = dx * cx + dy * cy; return along > 18 && along < S.reach + 10 && Math.abs(dx * cy - dy * cx) < MD_BROAD || ssFar(x, y, ...end) < MD_BROAD; }, back = Math.max(0, ssFar(h.x, h.y, e.x, e.y) - 12); if (mdHarms('lava', a.A.name, a.A.dmg, on, e.x + ux * back, e.y + uy * back)) K.burnt = cb.g + 620; }
  const lean = Math.abs(K.wound) / MD_TOOMUCH, n = Math.floor(ms / 150); if (lean > 0.55 && n !== K.cracked) { K.cracked = n; mdShards(e.x + Math.random() * 40 - 20, e.y + 4, 1, MD_BLACK, 0, 20); mdShakes(1, 80); } if (lean >= 1) { S.on = false; mdPuff(e.x + S.up[0], e.y + S.up[1], 2); mdEnter(e, a, 'topples'); }         // it slips; and over it goes
}
function mdStops(e, reach) { const [ux, uy] = ssToward(mdOf().way), all = avCols(); for (let far = 32; far < reach; far += 4) if (all.some(c => mdIn(c, e.x + ux * far, e.y + uy * far, 3, 3, 3, 3))) return far - 4; return reach; }          // a column stops it
function mdCoughs(e, a) { const K = mdOf(); K.stream.on = false; K.left = 0; mdEnter(e, a, 'coughs'); }
function mdPuddle(x, y) {                              // what stays of it: it burns, gets a skin, goes black, and crumbles
  const old = mdAll('puddle'); if (old.length > 44) old[0].until = cb.g; const born = cb.g, kind = Math.floor(Math.random() * 3), cools = [1150, 1650, 2150, 2700, 3900, 4400]; x = Math.round(x); y = Math.round(y);
  const o = bdAdd({ lava: 'puddle', x, y, until: born + 4400, hot: () => cb.g - born < 2150, floor: ctx => { const ms = cb.g - born, i = cools.findIndex(c => ms < c); if (i >= 0) blit(ctx, MD_PIC.pool, (i ? i + 1 : Math.floor(ms / 160) % 2) * 88, kind * 48, 88, 48, x - 44, y - 24); } });
  o.update = () => { const K = mdOf(); if (o.hot() && cb.g - born > 120 && cb.g >= K.burnt && !mdIt()?.dead && mdHarms('puddle', 'Lava', mdMove('breath').puddle, (px, py) => ssFar(px, py, x, y) < MD_POOL, x, y)) K.burnt = cb.g + 620; };
}
function mdSpat(ctx, e) {                              // what comes out of its mouth: round bits, each a little bigger than the one before; their edges first, then what is hot, then what is white
  const S = mdOf().stream; if (!S.on || e.dead) return; const t = cb.g - S.born, [ux, uy] = ssToward(S.way), to = [ux * S.reach, uy * S.reach], n = Math.max(3, Math.floor(Math.hypot(to[0] - S.up[0], to[1] - S.up[1]) / 6)), out = Math.min(n, Math.floor(t / (S.falls ? 14 : 5))), gone = S.falls ? 0 : (t - 330) / 8, y0 = e.y - (S.falls ? 0 : e.gbLift || 0);
  for (let layer = 0; layer < 3; layer++) for (let i = 0; i < out; i++) {
    const u = i / n; let x = S.up[0] + (to[0] - S.up[0]) * u, y = S.up[1] + (to[1] - S.up[1]) * u, r = S.thin + (S.thick - S.thin) * u + 0.9 * Math.sin(t * 0.03 - i * 1.1); if (S.falls) y -= 13 * Math.sin(Math.PI * u); else { r *= 1 - 0.5 * Math.max(0, u - 0.7) / 0.3; y += 1.6 * Math.sin(t * 0.024 - i * 0.7) * u; }
    for (const side of S.falls ? [-1, 1, 0] : [-2, 2, -1, 1, 0]) {                                       // (lava comes in three strands, one round the other; a breath of fire in five, each a way of its own, and as long as it likes, and then it has left its mouth)
      if (!S.falls && (side && (u < 0.12 || i < gone) || u > 1 - 0.2 * Math.abs(Math.sin(t * 0.017 + side * 2.1)))) continue; const w = S.falls ? side * u * (17 + 3 * Math.sin(t * 0.012 - i * 0.4)) : side * u * S.reach * 0.23, on = S.falls ? 0 : -Math.abs(side) * u * S.reach * 0.05;
      blit(ctx, MD_PIC.stream, bdHeld(Math.round(r) - 2, 0, 11) * 32, layer * 32, 32, 32, Math.round(e.x + x - uy / SS_FLAT * w + ux * on) - 16, Math.round(y0 + y + ux * SS_FLAT * w + uy * on) - 16);
    }
  }
  if (S.falls && out >= n) blit(ctx, MD_PIC.plunge, Math.floor(t / 66) % 4 * 144, 0, 144, 104, Math.round(e.x + to[0]) - 72, Math.round(e.y + to[1]) - 68);
}

// ---- The Tail: it turns its back on him, and steps so that its club comes down on him, or as near to that as it gets
function mdAims(e) {
  const K = mdOf(), h = cb.hero; e.aim = ssSees(e.x - h.x, e.y - h.y); const [ux, uy] = ssToward(e.aim), cx = -ux * MD_CLUB, cy = -uy * MD_CLUB, here = mdAct(e)?.st === 'winds' ? K.from : [e.x, e.y], at = { x: here[0], y: here[1] }; ssGoes(at, [h.x - cx, h.y - cy], MD_BACKS); K.goal = mdStand(at.x, at.y);
  K.at = [Math.round(K.goal[0] + cx), Math.round(K.goal[1] + cy)]; mdMarks(...K.at, MD_SMASH); mdLane(K.goal[0] + cx * 0.4, K.goal[1] + cy * 0.4, K.goal[0] + cx * 0.8, K.goal[1] + cy * 0.8, MD_SHAFT);
}
function mdClubs(e, a) {
  const K = mdOf(), [x, y] = K.at, was = [K.mark, K.lane]; a.did = true; K.left = 0; for (const m of was) m.landed = cb.g; mdShakes(6, 320); mdRift(x, y, 0); mdWhumps(x, y, 'THUMP!', -44); mdShards(x, y, 8, MD_BLACK, 0, 30);
  mdRattles(x, y, 6, 130); K.dents.push({ x, y, g0: cb.g, r: 46 }); mdSpouts(e, MD_SPOUT.after[1]); mdHarms('club', a.A.name, a.A.dmg, (px, py) => was.some(m => m.holds(px, py)), e.x, e.y);
}

// ---- Out of Its Skin: it cracks: once, twice, and again; and out!
function mdSheds(e, a, ms) {
  const K = mdOf(); if (!a.did && ms > 260) { mdMarks(e.x, e.y, MD_BURST); K.mark.fill = (ms - 260) / 1440; } [900, 1150, 1400].forEach((at, i) => { if (K.cracked === i && ms >= at) { K.cracked++; mdShakes(1 + i, 120); mdShards(e.x, e.y, 3 + 2 * i, MD_HOT, 18, 30); } }); if (a.did || ms < 1700) return;
  a.did = true; K.roused = true; K.turn = 0; K.walked = false; mdShakes(8, 520); if (K.mark) K.mark.landed = cb.g; mdHarms('burst', a.A.name, a.A.burst, (x, y) => ssFar(x, y, e.x, e.y) <= MD_BURST, e.x, e.y); mdRift(e.x, e.y, 1); mdWhumps(e.x, e.y, 'KRAAAK!', -96); for (let i = 0; i < 8; i++) { const [cx, cy] = ssToward(i * 45 + 22); mdThud(e.x + cx * 66, e.y + cy * 66, 40); } mdShards(e.x, e.y, 20, [...MD_BLACK, ...MD_HOT], 22, 40); mdRattles(e.x, e.y, 7, 150); mdPlaces(e).forEach((q, i) => mdLump(e, q, i < MD_STAY ? i % 4 : -1)); const [ux, uy] = ssToward(e.aim); mdOldTail(e.x - ux * 30, e.y - uy * 30);
}
function mdPlaces(e) {                                 // where the pieces come down: those that stay, with room between them; one where Lio is; and the others wherever
  const out = [], all = [[-28, 150], [43, 172], [114, 206], [168, 142], [76, 240], [-14, 236], [176, 250], [262, 236], [268, 150], [-40, 196], [218, 122]].map(q => [Math.random(), q]).sort((p, q) => p[0] - q[0]).map(q => q[1]), r = (lo, hi) => lo + Math.random() * (hi - lo);
  for (const q of all) if (out.length < MD_STAY && ssFar(...q, e.x, e.y) > 46 && mdFree(...q, 30) && out.every(p => ssFar(...p, ...q) > 60)) out.push(q); for (let n = 0; out.length < MD_STAY && n < 200; n++) { const q = [r(CB.L + 40, CB.R - 40), r(120, 262)]; if (ssFar(...q, e.x, e.y) > 40 && mdFree(...q, 24)) out.push(q); }
  out.push([cb.hero.x, cb.hero.y]); while (out.length < MD_PIECES) out.push([r(CB.L + 26, CB.R - 26), r(70, 276)]); return out;
}
function mdLump(e, to, stays, up = 40) {               // a piece of its coat: it flies, turns over and over, and comes down: some of it stays there
  const from = [e.x, e.y], g0 = cb.g, ms = 960, kind = Math.floor(Math.random() * 3), [gx, gy] = to.map(Math.round), ring = mdDisc(gx, gy, MD_PIECE), A = mdMove('skin'), o = bdAdd({ lava: 'lump', x: e.x, y: e.y, ring, shows: () => true, stays, high: up });
  o.update = () => {
    const k = Math.min(1, (cb.g - g0) / ms); ring.fill = k; o.x = Math.round(from[0] + (gx - from[0]) * k); o.y = Math.round(from[1] + (gy - from[1]) * k); o.high = up * (1 - k) + 6 * k + 4 * 74 * k * (1 - k); if (k < 1) return;
    o.until = cb.g; ring.landed = cb.g; mdFlashes(ring); mdShards(gx, gy, 8, [...MD_HOT, ...MD_BLACK], 0, 16); mdThud(gx, gy); mdShakes(3, 160); mdRattles(gx, gy, 5, 80); if (!mdIt()?.dead) mdHarms('lump', 'Its coat', A.dmg, (x, y) => ssFar(x, y, gx, gy) <= MD_PIECE, gx, gy); if (o.stays >= 0) mdRubble(gx, gy, o.stays);
  };
  o.draw = ctx => { groundShadow(ctx, o.x, o.y, 9.5, 3); blit(ctx, MD_PIC.lump, Math.floor((cb.g - g0) / 70) % 4 * 36, kind * 36, 36, 36, o.x - 18, o.y - 18 - Math.round(o.high)); };
}
function mdRubble(x, y, kind) {                        // a piece of the mountain it wore. It is in everybody's way
  const h = cb.hero, box = Object.assign([x - 14, y + 4, 28, 11], { lava: true }); let broke = null; PILLARS.push(box); if (h.x > x - 19 && h.x < x + 19 && h.y > y - 12 && h.y < y + 9 && !h.held) h.y = y + 13;                                          // (nobody is walled in)
  const o = bdAdd({ lava: 'rubble', x, y, box }); o.breaks = () => { if (broke !== null) return; broke = cb.g; o.lava = 'gone'; const i = PILLARS.indexOf(box); if (i >= 0) PILLARS.splice(i, 1); mdShards(x, y, 14, [...MD_HOT, ...MD_BLACK], 16, 14); for (let n = 0; n < 3; n++) mdPuff(x - 12 + 12 * n, y - 8 - 6 * (n % 2), 2); o.until = cb.g + 1500; };
  o.draw = ctx => { if (broke === null) groundShadow(ctx, x, y, 19.5, 6.5); else if (cb.g - broke > 1100 && Math.floor(cb.g / 66) % 2) return; blit(ctx, MD_PIC.rubble, broke === null ? 0 : 60, kind * 68, 60, 68, x - 30, y - 54); };
}
function mdOldTail(x, y) {                             // it was only its coat. It hops after Lio all the same, for a while; one blow, and it has noticed, too
  const h = cb.hero, born = cb.g, A = mdMove('skin'), o = bdAdd({ lava: 'tail', x, y, ring: null, shows: () => !!o.ring }); let n = -1, way = [0, 1], row = 2; const HOP = 498;
  o.falls = () => { if (o.until <= cb.g) return; o.until = cb.g; o.ring = null; mdShards(o.x, o.y, 12, [...MD_HOT, ...MD_BLACK], 16); mdPuff(o.x, o.y - 6, 2); }; o.aims = () => cb.g - born > 300; o.near = (px, py) => { const q = Math.hypot((px - o.x) / 17, (py - o.y) / 10); return q <= 1 ? { x: px, y: py } : { x: o.x + (px - o.x) / q, y: o.y + (py - o.y) / q }; }; o.struck = () => { cbLog('Its old tail     one blow, and it has noticed'); o.falls(); };
  o.update = step => {
    const ms = cb.g - born, i = Math.floor(ms / HOP), f = Math.floor(ms % HOP / MD_STEP); if (i !== n) { n = i; way = bdUnit(h.x - o.x, h.y - o.y); row = glDir(Math.atan2(way[1] / SS_FLAT, way[0]) * 180 / Math.PI); if (i) { if (o.ring) { o.ring.landed = cb.g; mdFlashes(o.ring); } mdThud(o.x, o.y); mdRattles(o.x, o.y, 4, 64); if (!mdIt()?.dead) mdHarms('tail', 'Its old tail', A.tail, (px, py) => ssFar(px, py, o.x, o.y) < MD_HOPS, o.x, o.y); } const at = { x: o.x, y: o.y }; for (let q = 0; q < 6; q++) cbClampMove(at, at.x + way[0] * 3.8, at.y + way[1] * 3.8, (px, py) => blocked(px, py, 6)); o.ring = mdDisc(Math.round(at.x), Math.round(at.y), MD_HOPS); }                     // (there it comes down next)
    if (o.ring) o.ring.fill = (ms % HOP) / HOP;
    if (ms > 6500) { o.falls(); return; } if (f >= 1 && f <= 4) cbClampMove(o, o.x + way[0] * 0.068 * step, o.y + way[1] * 0.068 * step, (px, py) => blocked(px, py, 6));
  };
  o.draw = ctx => { const f = Math.min(5, Math.floor((cb.g - born) % HOP / MD_STEP)); groundShadow(ctx, Math.round(o.x), Math.round(o.y), 20, 6.5); blit(ctx, MD_PIC.tail, f * 72, row * 56, 72, 56, Math.round(o.x) - 36, Math.round(o.y) - 38); };
}

// ---- Swoop: now it does fly, and into whatever stands in its way
function mdLines(e, step) {                            // it looks at him along one of its eight ways, and drifts aside till he is on it
  const K = mdOf(), h = cb.hero; ssLooks(e); const w = bdUnit(...ssToward(e.aim)); mdAside(e, w, step); [K.goal, K.post] = mdUntil(e.x, e.y, w); mdLane(e.x, e.y, ...K.goal, MD_WINGED); K.glints = K.post ? [[K.post.x, K.post.y - 22]] : []; void h;
}
function mdAside(e, [ux, uy], step) { const h = cb.hero, dx = h.x - e.x, dy = h.y - e.y, on = dx * ux + dy * uy, ax = dx - ux * on, ay = dy - uy * on, d = Math.hypot(ax, ay) || 1, v = Math.min(d, MD_DRIFTS * step); [e.x, e.y] = mdSky(e.x + ax / d * v, e.y + ay / d * v); }
function mdSits(e, a) {                                // out of breath; or, if it was its own breath, it takes another
  const K = mdOf(); K.cracked = 0; if (a.A.id !== 'puff') { mdSeesaw(Math.round(e.x), Math.round(e.y), true); mdEnter(e, a, 'pants'); } else if (K.left > 0) { K.mark = K.lane = null; mdPoints(e, 0); mdEnter(e, a, 'fills'); } else mdCoughs(e, a);
}
function mdFlung(e, a) {                               // he steps on the stone; and it goes up like nothing
  const K = mdOf(), [x, y] = mdStoneAt(); K.tipped = cb.g; K.back = true; K.glints = []; mdRattles(x, y, 4, 80); mdPuff(x, y, 1); mdSays(x, y - 34, 'WHUMP!', 1); mdShakes(3, 200); mdEnter(e, a, 'flung'); cbLog('The golden stone  one step of yours, and up it goes');
}
function mdFalls(e, how, what, says) { e.gbLift = 0; e.outside = false; mdWhumps(e.x, e.y, says, -52); mdRattles(e.x, e.y, 5, 100); mdShakes(5, 300); mdHurts(e, how, what, 'DAZED: strike'); }
function mdSlides(e, k) { const K = mdOf(), s = 1 - (1 - k) ** 2; e.x = K.from[0] + (K.goal[0] - K.from[0]) * s; e.y = K.from[1] + (K.goal[1] - K.from[1]) * s; }
function mdSkids(e, a, far) { const K = mdOf(), [ux, uy] = ssToward(e.aim).map(v => v * far); K.from = [e.x, e.y]; K.goal = mdSeen(e.x + ux, e.y + uy, ux, uy); e.gbLift = 0; K.cracked = 0; mdEnter(e, a, 'skids'); }          // it comes down, and skids: so far on, the way it faces
function mdBonks(e, a) {                               // something stood in its way
  const K = mdOf(), c = K.post; K.stream.on = false; K.mark = K.lane = null; K.glints = []; K.cracked = 0; mdSays(e.x, e.y - 56, 'BONK!', 1); mdShards((e.x + c.x) / 2, (e.y + c.y) / 2, 12, [...MD_BLACK, ...MD_HOT], 26); mdShakes(6, 340); mdRattles(c.x, c.y, 5, 100);
  mdAll('rubble').find(o => Math.abs(o.x - c.x) < 2 && Math.abs(o.y - c.y) < 4)?.breaks(); const dx = e.x - c.x, dy = e.y - c.y, d = Math.hypot(dx, dy) || 1; K.from = [e.x, e.y]; K.goal = mdSeen(e.x + dx / d * 16, e.y + dy / d * 16, dx, dy); mdEnter(e, a, 'bonks'); mdHurts(e, 'bonk', 'BONK', 'DAZED: strike');
}

// ---- PFFFFT: its own breath drives it backwards, like a balloon that somebody has let go of. The second time it has understood that, and turns its back on him
function mdPoints(e, step) {                           // first its fire at him; then its rump, and, as it floats, right into line with him
  const K = mdOf(), h = cb.hero, rams = K.left === 1, s = rams ? -1 : 1; e.aim = ssSees((h.x - e.x) * s, (h.y - e.y) * s); const [ux, uy] = bdUnit(...ssToward(e.aim)), back = [-ux, -uy]; if (rams) mdAside(e, back, step);
  mdFan(e); [K.goal, K.post] = mdUntil(e.x, e.y, back); mdLane(e.x, e.y, ...K.goal, rams ? MD_WINGED : 9, !rams); K.glints = K.post ? [[K.post.x, K.post.y - 22]] : [];
}
function mdLetsGo(e, a) {
  const K = mdOf(); K.from = [e.x, e.y]; K.mark.landed = cb.g; K.glints = []; Object.assign(K.stream, { on: true, born: cb.g, up: MD_MOUTH[e.view], way: e.aim, reach: MD_JET, thin: 4, thick: 13, falls: false }); K.dripped = cb.g; mdShakes(3, 300); mdSays(e.x, e.y - 64, 'PFFFFT!'); a.lit = 0; mdEnter(e, a, 'jets');
}
function mdJets(e, a, ms, step) {                      // how far it is still (its breath burns where the fan was, however far it has flown from there)
  const K = mdOf(), S = K.stream, [fx, fy] = K.from, left = ssGoes(e, K.goal, MD_THRUST * Math.min(1, 0.35 + ms / 260) * step), [ux, uy] = ssToward(e.aim); e.gbLift = 7 * Math.min(1, ms / 120) + 2 * Math.sin(ms * 0.03);
  if (K.left === 1 && !a.did) a.did = !!mdHarms('rump', 'Its rump', a.A.rump, (x, y) => ssFar(x, y, e.x, e.y) < MD_WINGED + 6, e.x + ux * 40, e.y + uy * 40); if (ms >= MD_BLOWING) { S.reach = Math.max(66, S.reach - 0.24 * step); return left; }
  if (cb.g >= K.burnt && mdHarms('jet', a.A.name, a.A.dmg, (x, y) => { const d = ssFar(x, y, fx, fy); return d > 9 && d < MD_JET && Math.abs(angDiff(Math.atan2((y - fy) / SS_FLAT, x - fx) * 180 / Math.PI, e.aim)) < MD_FAN; }, fx, fy)) K.burnt = cb.g + 620;
  if (cb.g - K.dripped > 80) { K.dripped = cb.g; const [cx, cy] = ssToward(e.aim + Math.random() * 50 - 25), far = 40 + Math.random() * 104, at = [fx + cx * far, fy + cy * far]; if (mdRim(...at) > 6) mdPuddle(...at); }
  const n = Math.min(7, Math.floor(ms / 34)); while (K.left && a.lit < n) { a.lit++; for (const off of [-22, 0, 22].map(v => v + (a.lit % 2 ? 8 : -8))) { const [cx, cy] = ssToward(e.aim + off), far = 14 + 21 * a.lit; if (mdRim(fx + cx * far, fy + cy * far) > 4) cgOnce('blaze', 72, 64, 36, 54, 7, 58, fx + cx * far, fy + cy * far + 2, a.lit % 2, null); } }          // and where it goes the floor burns
  return left;
}

// ---- small things
function mdOnce(name, w, h, ax, ay, n, ms, x, y, row = 0, how = 'over') { const o = ssOnce(name, w, h, ax, ay, n, row, ms, x, y, how === 'low', MD_PIC[name]); if (how === 'over') { o.over = true; o.sortY = null; } return o; }
const mdPuff = (x, y, size, how = 'over') => mdOnce('puff', 36, 36, 18, 18, 6, 90, x, y, size, how), mdShards = (x, y, n, kinds, up = 0, wide = 8) => ssShards(x, y, n, wide, 8, MD_PIC.shard, kinds, up), mdSays = (x, y, text, his = 0) => ssSays(x, y, text, MD_PIC.word, MD_LETTERS, his);
const mdFlashes = M => bdAdd({ lava: 'flash', ring: M, shows: () => true, until: cb.g + 100 });          // (white for a moment, as what was red has come)
const mdRift = (x, y, k) => cgOnce('rift', 208, 112, 104, 56, 5, 380, x, y, k, 'low');                   // the floor cracks: as wide as its club (0), or as itself (1)
function mdThud(x, y, late = 0) { if (late) cbAt(cb.g + late, () => mdThud(x, y)); else mdOnce('thud', 128, 88, 64, 60, 7, 62, x, y + 1, 0, null); }
function mdSpouts(e, n) {                              // what comes down on the rock presses the lake up through it: right by him, and elsewhere
  const h = cb.hero, box = [CB.L + 30, 66, CB.R - 30, 276], got = [avKept(box, ...bdAhead(h, 300))]; for (let i = 0; i < 90 && got.length < n; i++) { const q = [box[0] + Math.random() * (box[2] - box[0]), box[1] + Math.random() * (box[3] - box[1])]; if (ssFar(...q, e.x, e.y) > 50 && got.every(p => ssFar(...p, ...q) > 74)) got.push(q); }
  got.forEach((q, i) => mdSpout(q[0], q[1], 60 + i * 70));
}
function mdSpout(x, y, late) {
  x = Math.round(x); y = Math.round(y); const g0 = cb.g + late, A = mdMove('whump'), ring = mdDisc(x, y, MD_SPOUT.r), o = bdAdd({ lava: 'spout', x, y, ring, until: g0 + MD_SPOUT.tells + 1000, shows: () => cb.g >= g0 }); let up = false;
  o.update = () => { const k = (cb.g - g0) / MD_SPOUT.tells; ring.fill = bdHeld(k, 0, 1); if (up || k < 1) return; up = true; ring.landed = cb.g; mdOnce('spout', 104, 152, 52, 128, 9, 66, x, y, 0, null); mdRattles(x, y, 5, 52); mdPuddle(x, y); if (!mdIt()?.dead) mdHarms('spout', 'The lake below', A.spout, ring.holds, x, y); };
}
function mdGob(from, to) {                             // a gob of its lava flies off, and lies there, and burns
  const g0 = cb.g, ms = 800, [gx, gy] = to.map(Math.round), ring = mdDisc(gx, gy, MD_SPOUT.r), o = bdAdd({ lava: 'gob', y: from[1], ring, shows: () => true }); let x = from[0], y = from[1], up = 0;
  o.update = () => { const k = Math.min(1, (cb.g - g0) / ms); ring.fill = k; x = Math.round(from[0] + (gx - from[0]) * k); y = o.y = Math.round(from[1] + (gy - from[1]) * k); up = 6 + 4 * 58 * k * (1 - k); if (k < 1) return; o.until = cb.g; ring.landed = cb.g; mdFlashes(ring); mdThud(gx, gy); mdPuddle(gx, gy); if (!mdIt()?.dead) mdHarms('gob', 'What flies off', mdMove('breath').gob, ring.holds, gx, gy); };
  o.draw = ctx => { groundShadow(ctx, x, y, 8, 3); for (let layer = 0; layer < 3; layer++) for (const [r, dx, dy] of [[4, 0, 0], [7, 0, 0]].slice(layer ? 1 : 0)) blit(ctx, MD_PIC.stream, r * 32, layer * 32, 32, 32, x + dx - 16, y + dy - 16 - Math.round(up)); };
}
function mdWhumps(x, y, says = 'WHUMP!', up = -58) { mdOnce('whump', 208, 124, 104, 84, 7, 62, x, y + 1, 0, null); mdShards(x, y, 9, MD_HOT, 26, 6); mdSays(x, y + up, says); }          // what comes down, comes down hard

// ---- drawing
function mdFloor(ctx) {                                // over the floor, under everyone: the lake, the rock, what comes over its rim, the loose columns, what stays of its lava, and what is red
  const K = cb.lava; if (!K?.on) return; const f = Math.floor(cb.g / 190) % 6; cbPic(ctx, MD_PIC.lake, f % 2, f >> 1); cbPic(ctx, MD_PIC.crater); mdKeys(ctx); const i = mdFlooded(); if (i >= 0) blit(ctx, MD_PIC.flood, i % 4 * 440, (i >> 2) * 310, 440, 310, -100, 20);
  for (const o of mdAll('puddle')) o.floor(ctx); mdShore(ctx, K.shore); for (const m of [K.mark, K.lane, ...mdRings()]) m?.draw(ctx);
}
function mdAir(ctx) {                                  // over all of them: the embers, and what glints
  const K = mdOf(); for (const b of K.embers) { ctx.fillStyle = CG_EMBERS[b.left > 1600 ? 0 : b.left > 600 ? 1 : 2]; ctx.fillRect(Math.round(b.x), Math.round(b.y), 1, 1); }
  K.glints.forEach(([x, y], i) => { const t = cb.g + i * 260, f = Math.floor(t % 780 / 70), [dx, dy] = [[-5, 0], [5, -3], [1, 3]][Math.floor(t / 780) % 3]; if (f < 5) blit(ctx, MD_PIC.glint, f * 16, 0, 16, 16, x + dx - 8, y + dy - 8); });
}

// ---- its end: what was still in the air comes down, and its old tail falls over. Under the last of the lava a small red lizard wakes up
function mdEnd(e) {
  const K = cb.lava; if (!K || !BOSSES[e.boss].lava) return; K.mark = K.lane = K.shore = null; K.glints = []; K.stream.on = false; mdParts(); for (const o of mdAll('tail')) o.falls(); for (const o of mdAll('lump')) o.stays = -1; for (const o of mdAll('spout')) if (o.ring.landed === null) o.until = cb.g; K.fall = { g0: cb.g + 150, lift: e.gbLift }; K.from = [e.x, e.y]; K.goal = mdSeen(e.x, e.y, e.x - cb.hero.x, e.y - cb.hero.y);          // (cbKill: the blow holds for 150 ms)
}

// ---- the demo's Lio: out of what is red; and he uses what he weighs
function mdBot(h) {
  const K = cb.lava, e = K && mdIt(); if (!K?.on || !e || e.dead) return false; if (h.held) { cb.move = [0, 0]; return true; } const a = mdAct(e), st = a?.st, melee = cbMelee(), still = () => { cb.move = [0, 0]; return true; }, may = () => cb.steps > 0 && cb.g - cb.lastStep > 400;
  if (st !== K.sees) { if (['hangs', 'inhales', 'hovers', 'fills', 'skids'].includes(st)) K.knows = Math.random() < 0.82; K.sees = st; }
  const red = [], into = mdFlooded(), S = K.stream; for (const m of [K.mark, K.lane, ...mdRings()]) if (m && m.landed === null) red.push(m.holds); if (K.shore?.landed === null || into >= 0 && into < 5) red.push((x, y) => mdRim(x, y) < MD_IN + 2);
  for (const o of mdAll('puddle')) if (o.hot()) red.push((x, y) => ssFar(x, y, o.x, o.y) < MD_POOL + 2);
  if (S.on && S.falls) red.push((x, y) => ssFar(x, y, e.x, e.y) < S.reach + 14 && Math.abs(angDiff(Math.atan2((y - e.y) / SS_FLAT, x - e.x) * 180 / Math.PI, K.way)) < 34);
  const near = (x, y) => [[0, 0], [5, 0], [-5, 0], [0, 4], [0, -4]].some(([dx, dy]) => red.some(is => is(Math.round(x + dx), Math.round(y + dy)))), shut = (x, y) => blocked(x, y, 5);
  const go = (x, y) => { if (Math.hypot(x - h.x, y - h.y) < 3) return still(); cb.move = bdUnit(x - h.x, y - h.y); return true; };
  if (K.knows && K.gold >= 0 && K.tipped === null && (st === 'strains' || st === 'pants')) { const [x, y] = mdStoneAt(); return go(x, y); }                                   // there he goes up; or it
  if (K.knows && (st === 'inhales' || st === 'breathes')) { const far = ssFar(h.x, h.y, e.x, e.y), to = Math.atan2(h.y - e.y, h.x - e.x) * 180 / Math.PI, s = K.wound < 0 ? -1 : 1, [ux, uy] = uv(to + s * (90 + (far > 78 ? 22 : far < 58 ? -22 : 0))); if (!shut(h.x + ux * 9, h.y + uy * 9)) { cb.move = [ux, uy]; if (!melee && cb.g >= cb.botNext) { h.aim = angTo(h, e); cb.botNext = cb.g + 260; cbTap(); } return true; } }          // round it, and on, the one way
  const tail = mdAll('tail').find(o => o.aims() && apart(o, h) < (melee ? 34 : 90)); if (tail) { h.aim = angTo(h, tail); h.face = dirOf8(h.aim); cb.move = [0, 0]; if (cb.g >= cb.botNext) { cb.botNext = cb.g + 230; cbTap(); } return true; }
  if (K.knows && (st === 'hovers' || st === 'fills' && K.left === 1) && cb.g - a.g0 < 420) { const c = avCols().map(q => { const [ux, uy] = bdUnit(q.x - e.x, q.y - e.y); return [q.x - ux * 30, q.y - uy * 26]; }).filter(q => !shut(...q)).sort((p, q) => Math.hypot(p[0] - h.x, p[1] - h.y) - Math.hypot(q[0] - h.x, q[1] - h.y))[0]; if (c && Math.hypot(c[0] - h.x, c[1] - h.y) < 60) return go(...c); }            // a rock behind him
  if (near(h.x, h.y)) {                                // the nearest place that is not red
    let best = null, least = 1e9; for (let i = 0; i < 24; i++) for (const r of [10, 18, 28, 40, 54, 70, 88, 108]) { const [ux, uy] = uv(i * 15), x = h.x + ux * r, y = h.y + uy * r; if (r < least && !shut(x, y) && !near(x, y)) { least = r; best = [x, y]; } }
    const last = [K.mark, K.lane].some(m => m && m.landed === null && m.fill > 0.8 && m.holds(Math.round(h.x), Math.round(h.y))); if (best) cb.move = bdUnit(best[0] - h.x, best[1] - h.y); else still(); if (last && may()) cbStep(); return true;
  }
  if (e.outside) return still(); if (melee) { const q = mdOn(e, h.x, h.y), [ux, uy] = bdUnit(q.x - h.x, q.y - h.y); if (Math.hypot(q.x - h.x, q.y - h.y) > 16 && near(h.x + ux * 14, h.y + uy * 14)) return still(); } return false;
}
