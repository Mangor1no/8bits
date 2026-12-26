// Keeper of the Light preview page: the Cinder Golem's moves. It makes, and never finishes: so Lio finishes. All that is hot glows, lights the floor, and glints; it
// takes one blow of his, TING!, and is done, and then it comes home. What has gone black is scrap. The same moves as in the game, with its measures
// (game/scripts/actors/cinder_golem.gd, smithy.gd; pictures: art/src/handdrawn/golem/things.py). Lio walks here at 64 px a second, there at 76: so whatever he has to
// walk out of, or to, takes its time here, and what he has to outrun is slower, by as much. What it shares with the Scorpion's fight is in combat-scorpion.js. Plain
// scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const CG_SHAPES = ['hammer', 'halfmade', 'skyanvil', 'strikers', 'bellows', 'greatsword'];
const CG_PIC = Object.fromEntries(['forge', 'hall', 'caps', 'hearth', 'crucible', 'anvil', 'shade', 'sword', 'spin', 'home', 'piece', 'flame', 'breath', 'puff', 'clang', 'crack', 'ting', 'glint',
  'gleam', 'shard', 'great', 'front', 'flaw', 'word'].map(k => [k, `enemies/cinder-golem-${k}.png`]));
// its states: ms in the first and the second half of the fight, the action, and which of its drawings are up over that time (null: it loops, or has a way of its own)
const CG_OWN = {
  works: [1992, 1992, 'forge', null], sees: [560, 560, 'idle', null], walks: [3000, 2550, 'walk', null], goes: [3000, 3000, 'walk', null],
  raises: [740, 620, 'klang_windup', [0, 1, 2, 3]], again: [490, 450, 'klang_windup', [2, 3, 3]], strikes: [498, 498, 'klang', [0, 1, 2, 3, 4, 5]],
  draws: [249, 249, 'draw', [0, 1, 2]], throws: [415, 415, 'throw', [0, 1, 2, 3, 4]],
  lifts: [830, 700, 'lift', [0, 0, 1, 2, 3, 4]], hurls: [332, 332, 'hurl', [0, 1, 2, 3]], hunts: [0, 0, 'walk', null],
  lays: [332, 332, 'draw', [0, 1, 2, 2]], forges: [1080, 980, 'forge', null], gapes: [1700, 1700, 'idle', null],
  bonked: [249, 249, 'bonk', [0, 1, 2]], stub: [2700, 2400, 'stub', null], pops: [332, 332, 'pop', [0, 1, 2, 3]], reels: [332, 332, 'reel', [0, 1, 2, 3]], dazed: [2500, 2200, 'daze', null], rises: [332, 332, 'rise', [0, 1, 2, 3]],
  breathes: [1600, 1370, 'breathe', null], blows: [415, 415, 'blow', [0, 1, 2, 2, 3]], chokes: [498, 498, 'choke', [0, 1, 2, 3, 4, 5]],
  beats: [664, 664, 'beat', [0, 1, 2, 3, 4, 4, 5, 5]], calls: [664, 664, 'beat', [0, 1, 2, 3, 4, 4, 5, 5]], hauls: [780, 780, 'haul', [0, 1, 2, 3]], pours: [1160, 1160, 'haul', [3, 2, 3, 2, 3]], shakes: [990, 990, 'shake', [0, 1, 2, 3, 4, 5]],
};
const CG_TURNS = [['swords', 'klang', 'anvil', 'bellows'], ['great', 'swords', 'klang', 'anvil', 'bellows']];             // in turn, in each half
const CG_SOFT = ['dazed', 'stub', 'reels', 'bonked', 'chokes'], CG_HURT = { sword: 0.02, forge: 0.055, bonk: 0.05, choke: 0.04, great: 0.11 };          // then a blow does half as much again; and of its HP: what its own works do to it
const CG_STEP = 83, CG_RED = '#e4304c', CG_LETTERS = 'KLANGTIBOCRF!', CG_NOWHERE = { x: -999, y: -999 };                                             // ms: a drawing; (its fire is orange, so what is red is a colder red)
const CG_BLACK = [0, 1], CG_HOT = [2, 3], CG_BRIGHT = [4];                                               // splinters: of scrap, of hot iron, and of what is finished
const CG_ROOM = [CB.L + 38, 86, CB.R - 38, 280], CG_FLOOR = [CB.L + 8, 44, CB.R - 8, 298], CG_SPOT = [120, 130];                 // where it stands; the floor; and where it works at first, 15 px behind its anvil
const CG_WALKS = [0.042, 0.049], CG_STRIDE = 3.8, CG_NEAR = 58, CG_CLOSE = 118, CG_HAMMERS = 78;                         // px a ms; px for a drawing of its walk; px over the ground: as near as this it gets the hammer, and as near as this it comes for its bellows, or, when it is its hammer's turn, for that
const CG_HITS = [[45, 4], [25, 15], [-9, 18], [-38, 10], [-45, -4], [-25, -15], [9, -18], [38, -10]];   // in each view: there its hammer comes down,
const CG_GRIPS = [[39, -8], [42, 5], [20, 16], [-13, 17], [-39, 8], [-42, -5], [-20, -16], [13, -17]], CG_LETS_GO = 50;                               // there its hand lets go, so high up,
const CG_MOUTH = [[17, -31], [12, -27], [0, -25], [-12, -27], [-17, -31], [-12, -36], [0, -38], [12, -36]];                                             // its grate,
const CG_STACK = [[-4, -90], [2, -90], [14, -87], [17, -82], [16, -80], [-2, -76], [-14, -79], [-17, -84]];                                             // and its chimney
const CG_KLANG = 30, CG_LUNGE = 40, CG_KLANGS = [1, 3], CG_BLOWN = [2, 3];                                                 // px: as wide as this its blow is, and so far it steps for that; so many of them if somebody comes too near, and when it has come for that
const CG_THROWS = [3, 5], CG_FLIES = 560, CG_HIGH = 26, CG_WIDE = 17, CG_MOST = 6;                      // half-made swords: ms in the air; px; so many of them at the most
const CG_HEATS = [330, 1000, 1850, 2550, 3200], CG_HOMEWARD = 0.4, CG_MELTS = 520;                      // ms: till then one is white, yellow, orange, red, dull, and then black; px a ms: home; ms: into the crucible
const CG_FOLLOWS = [0.047, 0.052], CG_OVER = [0.27, 500], CG_FOLLOWED = [1450, 1300], CG_LOCKED = 440;  // px a ms: the anvil's shadow, and so fast it comes over to him at first, so long; ms: then it stays where it is, so long
const CG_UNDER = 30, CG_BROAD = 46, CG_KEEPS = 62;                                                      // px: whoever is as near as this is under it; the golem's shoulders are broader; (it doesn't come nearer to him than this, meanwhile)
const CG_FACE = 17, CG_RISES = 240, CG_FALL = 170, CG_HOP = 300, CG_BOUND = 90, CG_CALLS = 110, CG_BESIDE = 56;                                        // the anvil: px over the floor; ms; px: so far it gets with one hop; and when it is further off than this it calls it, as near as this
const CG_STROKES = [3, 4], CG_TINGS = [2, 3], CG_RAY = 124, CG_BROADS = 18, CG_FIRE = [0.44, 15, 95];   // two at one anvil: its strokes, and his; px over the ground; px a ms, px from one flame to the next, px: so long the fire burns behind its front
const CG_REACH = 152, CG_FAN = 31.5, CG_OPENS = 0.56, CG_PULL = 0.022;                                  // its bellows: px; degrees to either side; of its breath: then its grate stands open; px a ms
const CG_HAUL = [160, 88], CG_STATION = [165, 4], CG_MELT = [120, 34];                                  // there it has its chain in its hand; here it stands beside the great sword, below a flaw; the mouth of the crucible
const CG_GREAT = { x: 68, y: 58, w: 104, h: 236, parts: [0, 110, 165, 236], flaws: [140, 196, 250], guard: [40, 52], blade: 20, arms: 50, grip: 8, runs: 0.226, heats: [1780, 3930, 7020, 10350], rises: 460 };          // the mould in the floor; ms: till then it is white, yellow, orange, red, and then black
const CG_SPLINTS = 0.21;                               // px a ms
const CG_BLOWS = { klang: [33, 12], sword: [21, 0], anvil: [33, 16], ray: [27, 0], blast: [39, 0], iron: [48, 0], splinter: [33, 10] };                 // how far, and how high, it throws Lio

const cgOf = () => cb.forge ??= { on: false, roused: false, turn: 0, since: 0, walked: false, move: '', left: 0, stroke: 0, from: CG_SPOT, goal: CG_SPOT, at: CG_SPOT, then: null, face: 90, straight: false, paced: 0, stays: 0, smoked: 0, burnt: 0, ended: false,
  mark: null, rays: [], mould: null, anvil: null, crucible: { how: 'hangs', since: 0 }, cracks: null, great: { began: null, rose: null, fell: false, done: [false, false, false] }, embers: [], draught: [], sees: null, knows: false, soot: bkSnow(CG_PIC.hall) };
const cgIt = () => cb.enemies.find(o => o.boss && BOSSES[o.boss].forge);
const cgHalf = e => e.phase > 1 ? 1 : 0;
const cgAct = e => e?.act?.kind === 'forge' ? e.act : null;
const cgLong = (e, st) => st === 'stub' ? cgOf().stays : CG_OWN[st][cgHalf(e)];
const cgMove = id => gbAbility(BOSSES[cgIt().boss], id);
const cgAll = k => cb.objs.filter(o => o.forge === k && o.until > cb.g);
const cgShakes = (amp, ms) => { cb.shake = { from: cb.real, ms, amp }; };
const cgPlace = (x, y) => { const [px, py] = avStand(x, y - 15, CG_ROOM, CG_SPOT); return [px, py + 15]; };                                             // where the anvil can stay: there is room for the golem behind it
function cgOn(e, x, y) { const q = Math.hypot((x - e.x) / 30, (y - e.y) / 13); return q <= 1 ? { x, y } : { x: e.x + (x - e.x) / q, y: e.y + (y - e.y) / q }; }          // a blow meets it anywhere on what it stands on (nearOn)
const cgHarms = (move, what, dmg, inside, x, y) => ssHarms(move, what, dmg, inside, x, y, cgIt(), CG_BLOWS);
const cgHurts = (e, how, what, note) => cbHit(e, { what, dmg: e.max * CG_HURT[how], tier: 'heavy', el: 'gold', src: [e.x, e.y + 6], note, own: true });
function cgHurt(e, h, notes) {                         // a blow on it (cbHit). One into its open grate slams it shut
  if (!cb.forge || !BOSSES[e.boss]?.forge || h.own) return; const st = cgAct(e)?.st, [x, y] = h.src || [cb.hero.x, cb.hero.y]; if (CG_SOFT.includes(st)) { h.dmg = Math.round(h.dmg * 1.5); notes.push('OPEN: +50%'); }
  if (cgGapes(e) && Math.abs(angDiff(Math.atan2((y - e.y) / SS_FLAT, x - e.x) * 180 / Math.PI, e.aim)) < 66) cbAt(cb.g, () => { if (cgGapes(e)) cgSlams(e); });
}
function cgTakes(how, x, y) {                          // something that Lio has finished comes home
  const e = cgIt(); if (!e || e.dead) return; const a = how === 'sword' ? null : cgAct(e) ?? (e.act = cgActs(cgMove('swords'), e)); if (how === 'great') { cgOf().stays = 3600; cgBonks(e, a, how); return; }
  cgOnce('ting', 72, 72, 36, 36, 6, 50, e.x, e.y - 38); cgShards(e.x + (x - e.x) * 0.4, e.y + (y - e.y) * 0.4, 5, CG_BRIGHT, 34); cgShakes(how === 'sword' ? 3 : 5, 200);
  if (how === 'forge') cgEnter(e, a, 'reels'); cgHurts(e, how, how === 'sword' ? 'It comes home' : 'The first thing done', how === 'sword' ? '' : 'DAZED: strike');
}

// ---- what is red on the floor
const cgRed = M => { M.red = CG_RED; return M; };
const cgDisc = (x, y, r) => cgRed(ssDisc(x, y, r)), cgLane = (x, y, gx, gy, r) => cgRed(ssPath(x, y, gx, gy, r));
const cgIron = (x, y) => { const G = CG_GREAT, r = y - G.y; return r >= 0 && r <= G.h && Math.abs(x - 120) <= (r < G.guard[0] ? G.grip : r < G.guard[1] ? G.arms : Math.min(G.blade, (G.h - r) * 0.6)); };        // the shape of the mould
const cgMould = () => cgRed(avMark([68, 58, 172, 294], cgIron, (x, y, k) => y <= CG_GREAT.y + CG_GREAT.h * k));

// ---- how it goes on
const cgActs = (A, e) => ({ kind: 'forge', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true });
function cgStart(e, A) {
  const K = cgOf(), h = cb.hero, p = cgHalf(e), a = e.act = cgActs(A, e); if (!K.on) { cgBegins(e, a); return; }
  if (e.phase > 1 && !K.roused) { K.roused = true; K.turn = K.since = K.left = 0; K.walked = false; e.aim = 90; cgEnter(e, a, 'beats'); return; }           // its seams burst
  const turns = CG_TURNS[p], id = turns[K.turn % turns.length], to = ssFar(h.x, h.y, e.x, e.y); if (to < CG_NEAR && K.since >= 1) { K.since = 0; a.A = cgMove('klang'); K.left = CG_KLANGS[p]; K.move = 'klang'; K.mark = null; cgAims(e); cgEnter(e, a, 'raises'); return; }
  a.A = cgMove(id); if (to > ({ bellows: CG_CLOSE, klang: CG_HAMMERS }[id] ?? Infinity) && !K.walked) { K.walked = true; cgEnter(e, a, 'walks'); return; } cgTurn(e, a);
}
function cgEnter(e, a, st) { a.st = st; a.g0 = cb.g; a.did = false; e.since = cb.g; e.gbLift = 0; }
function cgRests(e, a, ms) { const K = cgOf(); K.mark = K.mould = null; K.rays = []; a.end = cb.g; a.rest = ms; }
function cgBegins(e, a) {                              // it stands at its empty anvil, below its crucible. KLANG. KLANG. KLANG.
  const K = cgOf(); K.on = true; e.away = e.outside = false; [e.x, e.y] = CG_SPOT; e.aim = 90; ssTurned(e); K.left = 3; K.anvil = cgAnvil(CG_SPOT[0], CG_SPOT[1] + 15);
  for (let i = 0; i < 38; i++) K.embers.push(cgEmber(Math.random() * 3000)); bdAdd({ forge: 'air', over: true, update: step => cgLives(e, step), draw: ctx => cgAir(ctx, e) });
  for (const near of [false, true]) bdAdd({ forge: 'air', sortY: () => e.y + (near ? 0.2 : -0.2), draw: ctx => { const st = cgAct(e)?.st; if (!e.dead && (st === 'dazed' || st === 'stub')) ssRing(ctx, e.x, e.y - (st === 'stub' ? 74 : 58), near); } });
  avCols().forEach((c, i) => bdAdd({ forge: 'air', sortY: () => c.y1 + 0.1, draw: ctx => { if ($('ground').value.startsWith('temple')) blit(ctx, CG_PIC.caps, i * 25, 0, 25, 41, Math.round(c.x) - 12, c.y1 - 35); } })); cgEnter(e, a, 'works');
}
function cgTurn(e, a) {
  const K = cgOf(), p = cgHalf(e), move = a.A.id; K.walked = false; K.since++; K.turn++; ssLooks(e);
  if (move === 'klang') { K.since = 0; K.left = CG_BLOWN[p]; K.move = 'klang'; K.mark = null; cgAims(e); cgEnter(e, a, 'raises'); }          // it goes after him with its hammer
  else if (move === 'swords') { K.left = CG_THROWS[p]; cgDraws(e, a); } else if (move === 'anvil') { if (Math.hypot(K.anvil.x - e.x, K.anvil.y - 15 - e.y) > CG_CALLS) { K.left = 0; e.aim = 90; cgEnter(e, a, 'calls'); } else cgFetch(e, a, K.anvil.x, K.anvil.y); }
  else if (move === 'bellows') { K.mark = null; cgFans(e); cgEnter(e, a, 'breathes'); } else { let late = 0; for (const o of cgAll('sword')) if (o.done === null) { o.into(late); late += 110; } cgGoes(e, a, CG_HAUL, () => cgHauls(e, a), 270); }
}
const cgFetch = (e, a, x, y) => cgGoes(e, a, [x, y - 15], () => { const A = cgOf().anvil; if (A.coming || A.how === 'hops') return; A.held(); cgEnter(e, a, 'lifts'); });               // (when it is there)
function cgGoes(e, a, goal, then, face = 90, straight = false) { Object.assign(cgOf(), { goal, then, face, straight }); cgEnter(e, a, 'goes'); }
function cgStep(e, step) {                             // one step of a move; at its end it rests (gbStep)
  const K = cgOf(), a = e.act, h = cb.hero, p = cgHalf(e), ms = cb.g - a.g0, all = cgLong(e, a.st), k = bdHeld(ms / Math.max(1, all), 0, 1), over = ms >= all, next = st => cgEnter(e, a, st), rest = BOSSES[e.boss].rest[p];
  const walks = (to, up = 0.76) => { const way = gbWay(e, to), was = [e.x, e.y], v = CG_WALKS[p] * step; cbClampMove(e, e.x + way[0] * v, e.y + way[1] * v * up, (x, y) => gbShut(e, x, y)); K.paced += Math.hypot(e.x - was[0], e.y - was[1]); };
  switch (a.st) {
    case 'works': if (K.left > 0 && ms >= (3 - K.left) * 664 + CG_STEP * 4) { K.left--; cgKlangs(K.anvil.x, K.anvil.y, CG_FACE); cgShakes(2, 130); } if (over) { ssLooks(e); next('sees'); } break;
    case 'sees': if (over) { K.left = 1; cgDraws(e, a); } break;
    case 'walks': ssLooks(e); walks(h); if ((over || ssFar(h.x, h.y, e.x, e.y) < (a.A.id === 'klang' ? CG_HAMMERS - 8 : CG_CLOSE - 12)) && gbStood(e)) cgTurn(e, a); break;
    case 'goes': {                                     // (straight, where there is no wall, or nothing else helps; and to its chain it hurries)
      const dx = K.goal[0] - e.x, dy = K.goal[1] - e.y; if (Math.hypot(dx, dy) > 1.5) { e.aim = ssSees(dx, dy); if (K.straight || over) { const x = e.x, y = e.y; ssGoes(e, K.goal, CG_WALKS[p] * step * (Math.abs(dx) > Math.abs(dy) || K.goal === CG_HAUL ? 1 : 0.86)); K.paced += Math.hypot(e.x - x, e.y - y); } else walks({ x: K.goal[0], y: K.goal[1] }, K.goal === CG_HAUL ? 1 : 0.76); }
      else { [e.x, e.y] = K.goal; e.aim = K.face; if (e.view === glDir(e.aim) && gbStood(e)) K.then(); } break;
    }
    case 'raises': case 'again': if (K.move === 'klang' && k < (a.st === 'raises' ? 0.55 : 0.4)) cgAims(e); if (K.mark) K.mark.fill = k; for (const m of K.rays) m.fill = K.move === 'smash' ? 0.5 + 0.5 * k : k; if (over) { ssTurned(e); K.from = [e.x, e.y]; next('strikes'); } break;
    case 'strikes': if (K.move === 'klang') { const u = bdHeld(ms / 100, 0, 1); e.x = Math.round(K.from[0] + (K.goal[0] - K.from[0]) * u); e.y = Math.round(K.from[1] + (K.goal[1] - K.from[1]) * u); } if (!a.did && ms >= CG_STEP) cgStrikes(e, a);
      if (over) { if (K.move === 'klang' && --K.left > 0) { cgAims(e); next('again'); } else if (K.move === 'great') cgStation(e, a); else cgRests(e, a, rest); } break;
    case 'draws': ssLooks(e); cgRings(); K.mark.fill = k * 0.3; if (over) { ssTurned(e); next('throws'); } break;
    case 'throws': if (!a.did) { if (ms < CG_STEP) cgRings(); else { const [gx, gy] = CG_GRIPS[e.view]; a.did = true; K.mark = null; cgSword(e.x + gx, e.y + gy, CG_LETS_GO, K.at); } } if (over) { if (--K.left > 0) cgDraws(e, a); else cgRests(e, a, rest); } break;
    case 'lifts': if (over) next('hurls'); break;
    case 'hurls': if (!a.did && ms >= CG_STEP) { a.did = true; K.anvil.rises(e.x, e.y + 2, 87); cgShakes(2, 160); } if (over) next('hunts'); break;
    case 'hunts': cgHunts(e, a, ms, step, walks); break;
    case 'lays': if (!a.did && k > 0.7) { a.did = true; K.anvil.lies(CG_TINGS[p]); } if (over) { K.stroke = 0; cgForges(e, a); } break;
    case 'forges': { const hit = all - CG_STEP * 4, A = K.anvil; for (const m of K.rays) if (m.landed === null) m.fill = bdHeld(ms / hit, 0, 1);
      if (!a.did && ms >= hit) { a.did = true; cgFires(cgMove('strikers')); cgKlangs(A.x, A.y, CG_FACE); cgShakes(4, 220); A.open = cb.g; }
      if (over) { if (++K.stroke < CG_STROKES[p]) cgForges(e, a); else { A.bar = -1; K.left = 1; K.rays = []; a.A = cgMove('swords'); cgDraws(e, a); } } break; }                             // not good enough. Away with it
    case 'gapes': if (over) cgRests(e, a, rest); break;
    case 'bonked': if (over) next('stub'); break;
    case 'stub': if (over) next('pops'); break;
    case 'reels': if (over) next('dazed'); break;
    case 'dazed': if (over) next('rises'); break;
    case 'pops': case 'rises': if (over) cgRests(e, a, 240); break;
    case 'breathes': if (k < 0.5) { ssLooks(e); cgFans(e); } K.mark.fill = k; if (ssFar(h.x, h.y, e.x, e.y) > 44 && !h.held && !ssAloft(h)) { const [ux, uy] = bdUnit(e.x - h.x, e.y - h.y); cbClampMove(h, h.x + ux * CG_PULL * step, h.y + uy * CG_PULL * step, (x, y) => blocked(x, y, 4)); } if (over) { ssTurned(e); next('blows'); } break;
    case 'blows': if (!a.did && ms >= CG_STEP) { a.did = true; cgBlows(e); } if (a.did && ms < CG_STEP + 300 && cb.g >= K.burnt && cgHarms('blast', a.A.name, a.A.dmg, K.mark.holds, e.x, e.y)) K.burnt = cb.g + 600; if (over) cgRests(e, a, rest); break;
    case 'chokes': while (K.left < Math.floor(ms / 90)) { const [x, y] = CG_MOUTH[e.view]; if (++K.left === 4) cgSays(e.x, e.y - 78, 'COFF!'); cgPuff(e.x + x + Math.random() * 18 - 9, e.y + y + Math.random() * 8 - 4, 1 + Math.floor(Math.random() * 3)); } if (over) next('dazed'); break;
    case 'beats': if (K.left < 2 && ms >= CG_STEP * (1 + 2 * K.left)) { cgShakes(3 + K.left++, 200); cgKlangs(e.x, e.y + 2, 40); } if (over) cgRests(e, a, 120); break;
    case 'calls': if (K.left < 2 && ms >= CG_STEP * (1 + 2 * K.left)) { cgShakes(3 + K.left, 200); cgKlangs(e.x, e.y + 2, 40);
        if (!K.left++) { const A = K.anvil, dx = A.x - e.x, dy = A.y - 15 - e.y, u = Math.min(1, CG_BESIDE / Math.hypot(dx, dy)); A.comes(...cgPlace(e.x + dx * u, e.y + 15 + dy * u)); } } if (over) cgFetch(e, a, ...K.anvil.whither); break;           // and its anvil comes to it
    case 'hauls': K.mould.fill = k; if (!a.did && k > 0.45) { a.did = true; cgTips('tips'); cgShakes(2, 200); const A = K.anvil; if (Math.abs(A.x - 120) < 44) A.hops(...cgPlace(A.x > 120 ? 192 : 48, A.y)); } if (over) next('pours'); break;             // (out of the way)
    case 'pours': if (!a.did && ms >= 40) { a.did = true; cgTips('pours'); cgRuns(); } if (over) { K.mould = null; cgTips('rights'); cgStation(e, a); } break;
    case 'shakes': for (const m of K.rays) m.fill = 0.5 * k; if (over) next('raises'); break;
  }
}
const cgGapes = e => { const a = cgAct(e); return !!a && !e.dead && a.st === 'breathes' && (cb.g - a.g0) / cgLong(e, 'breathes') >= CG_OPENS; };                    // its grate stands open
function cgPose(e, a, t = cb.g) {                      // which of its drawings is up: [action, drawing]
  const [, , act, seen] = CG_OWN[a.st], ms = Math.max(0, t - a.g0), all = cgLong(e, a.st), n = Math.floor(ms / CG_STEP); if (act === 'walk') return [act, Math.floor(cgOf().paced / CG_STRIDE) % 8];
  if (a.st === 'forges') { const hit = all - CG_STEP * 4; return [act, ms < hit ? Math.min(3, n) : 4 + Math.min(3, Math.floor((ms - hit) / CG_STEP))]; }              // up, and held there; then down, and what follows
  if (a.st === 'breathes') return [act, ms / all >= CG_OPENS ? 3 : Math.floor(ms / all / CG_OPENS * 3)]; if (!seen) { const [, all_, d] = BOSSES[e.boss].anims[act]; return [act, Math.floor(ms / d) % all_]; }
  return [act, seen[Math.min(seen.length - 1, Math.floor(ms / all * seen.length))]];
}
function cgLives(e, step) {                            // whatever it does: the iron in the floor, the smoke, the embers, what it breathes in; and what comes after its end
  const K = cgOf(), h = cb.hero, st = cgAct(e)?.st, A = cgMove('great');
  if (!e.dead && cb.g >= K.burnt && !ssAloft(h) && cgBurns(h.x, h.y) && cgHarms('iron', 'Running iron', A.iron, cgBurns, h.x >= 120 ? Math.min(117, h.x - 3) : 123, h.y)) K.burnt = cb.g + 500;
  if (!e.dead && cb.g - K.smoked > (cgHalf(e) ? 320 : 620) && !['dazed', 'stub', 'bonked', 'pops', 'chokes', 'hauls', 'pours'].includes(st)) { const [x, y] = CG_STACK[e.view ?? 2]; K.smoked = cb.g; cgPuff(e.x + x, e.y + y - 4, Math.floor(Math.random() * 2)); }
  K.embers.forEach((b, i) => { b.x += 0.006 * Math.sin(cb.g * 0.0016 + b.sway) * step; b.y -= b.v * step; b.left -= step; if (b.left <= 0 || b.y < 20) K.embers[i] = cgEmber(1600 + Math.random() * 2400); });
  K.draught = K.draught.filter(b => cb.g - b.g0 < 460); if (!e.dead && st === 'breathes' && K.draught.length < 26) { const [x, y] = ssToward(e.aim + Math.random() * 70 - 35), far = 60 + Math.random() * 90; K.draught.push({ x: x * far, y: y * far + 14, g0: cb.g, tone: Math.floor(Math.random() * 3) }); }
  if (e.dead && e.freed && !K.ended) { K.ended = true; if (K.anvil.how !== 'held') cgOnce('ting', 72, 72, 36, 36, 6, 50, K.anvil.x, K.anvil.y - 12); K.anvil.until = cb.g; for (const o of cgAll('sword')) o.finishes(); K.cracks = cb.g + 3100; }                 // all that it never finished is done
  if (K.cracks !== null && cb.g >= K.cracks) { K.cracks = null; cgTips('cracks'); cgShakes(5, 420); cgSays(120, 70, 'CRACK!'); cgShards(120, 62, 8, CG_BLACK, 26); }
}

// ---- Klang: whoever comes too near gets the hammer. With it it strikes the great sword, too, and smashes it
function cgAims(e) {                                   // it steps so that its hammer comes down right on him, or as near to him as it gets
  const K = cgOf(), h = cb.hero; ssLooks(e); const [hx, hy] = CG_HITS[glDir(e.aim)], [tx, ty] = avStand(h.x - hx, h.y - hy, CG_ROOM, CG_SPOT), d = Math.hypot(tx - e.x, ty - e.y) || 1, u = Math.min(1, CG_LUNGE / d);
  K.goal = [Math.round(e.x + (tx - e.x) * u), Math.round(e.y + (ty - e.y) * u)]; cgMarks(K.goal[0] + hx, K.goal[1] + hy, CG_KLANG);
}
function cgMarks(x, y, r) { const K = cgOf(), M = K.mark; if (M && M.landed === null && M.r === r && K.at[0] === x && K.at[1] === y) return; K.at = [x, y]; K.mark = Object.assign(cgDisc(x, y, r), { r, fill: M?.landed === null && M.r === r ? M.fill : 0 }); }
function cgStrikes(e, a) {
  const K = cgOf(), [x, y] = K.at; a.did = true; cgShakes(5, 260); cgKlangs(x, y); if (K.mark) K.mark.landed = cb.g;
  if (K.move === 'klang') { [e.x, e.y] = K.goal; cgSoots(x, y, 16); cgHarms('klang', 'KLANG', a.A.dmg, K.mark.holds, x, y); } else if (K.move === 'great') cgFires(a.A, 16);          // on the flaw, and the fire goes to both sides
  else { K.great.done.forEach((done, i) => { if (!done) cgShards(120, CG_GREAT.flaws[i], 9, CG_BLACK, 6, 26); }); for (const m of K.rays) { m.landed = cb.g; cgSplinter(m.line, a.A); } cgGone(); }
}

// ---- Half-made Swords: it tears them out of its belly before they are done, and throws them away
const cgRings = () => cgMarks(cb.hero.x, cb.hero.y, CG_WIDE);
function cgDraws(e, a) { cgOf().mark = null; cgRings(); cgEnter(e, a, 'draws'); }
function cgSword(x, y, up, to, made = 'sword') {       // it flies there, turning, and sticks, and glows; one blow of Lio's, and it flies home. Off the anvil (forge) it does that at once
  const K = cgOf(), e = cgIt(), A = cgMove('swords'), from = [x, y], goal = avKept(CG_FLOOR, ...to).map(Math.round), lean = Math.floor(Math.random() * 3), shift = Math.random() * 900, ring = made === 'sword' ? cgDisc(...goal, CG_WIDE) : null; let high = up, black = false;
  const o = bdAdd({ forge: 'sword', x, y, ring, born: cb.g, stuck: ring ? null : cb.g, done: ring ? null : cb.g, home: !ring, melts: null });
  o.heat = () => { const f = o.stuck === null ? 0 : CG_HEATS.findIndex(ms => cb.g - o.stuck < ms); return f < 0 ? 5 : f; }; const there = () => o.stuck !== null && o.done === null && o.melts === null;
  o.hot = () => there() && o.heat() < 5; o.scrap = () => there() && o.heat() === 5; o.aims = o.hot; o.near = () => o.hot() ? o : CG_NOWHERE; o.finishes = () => { o.done = cb.g; o.home = false; }; o.heats = () => { if (there()) { o.stuck = cb.g; black = false; } };
  o.into = late => { o.melts = cb.g + late; from.splice(0, 2, o.x, o.y); }; o.crumbles = () => { cgShards(o.x, o.y, 5, CG_BLACK, 8); o.until = cb.g; };
  o.struck = () => { if (!o.hot()) return; o.finishes(); cgTings(o.x, o.y - 20); cgShakes(1, 80); cbLog('TING!            one blow of yours, and it is done: it flies home'); };
  o.update = step => {
    if (o.melts !== null) { const u = (cb.g - o.melts) / CG_MELTS; if (u < 0) return; o.x = Math.round(from[0] + (CG_MELT[0] - from[0]) * u); o.y = Math.round(from[1] + (CG_MELT[1] - from[1]) * u); high = 120 * u * (1 - u); if (u >= 1) { cgPuff(...CG_MELT, 1); o.until = cb.g; } return; }
    if (o.stuck === null) { const u = bdHeld((cb.g - o.born) / CG_FLIES, 0, 1); o.x = Math.round(from[0] + (goal[0] - from[0]) * u); o.y = Math.round(from[1] + (goal[1] - from[1]) * u); high = up * (1 - u) + 4 * CG_HIGH * u * (1 - u); ring.fill = u; if (u >= 1) sticks(); return; }
    if (o.home) { high += bdHeld(40 - high, -0.15 * step, 0.15 * step); if (ssGoes(o, [e.x, e.y + 2], CG_HOMEWARD * Math.min(1, 0.3 + (cb.g - o.done) / 260) * step) < 12 || e.dead) { o.until = cb.g; cgTakes(made, o.x, o.y); } return; }
    if (o.done !== null) { if (cb.g - o.done >= 230 && !e.dead) { o.home = true; o.done = cb.g; } return; } if (o.scrap() && !black) { black = true; cgPuff(o.x, o.y - 18, 1); }
  };
  const sticks = () => { o.stuck = cb.g; high = 0; ring.landed = cb.g; cgShakes(2, 110); cgShards(o.x, o.y, 4, CG_HOT); cgHarms('sword', A.name, A.dmg, ring.holds, o.x, o.y); const old = cgAll('sword').filter(q => q.scrap() || q.hot()).sort((p, q) => p.stuck - q.stuck); for (const q of old.slice(0, Math.max(0, old.length - CG_MOST))) if (q.scrap()) q.crumbles(); };
  o.draw = ctx => {
    const y1 = o.y - Math.round(high), f = Math.floor((cb.g - o.born) / 42) % 12; if (o.melts !== null && cb.g >= o.melts) { blit(ctx, CG_PIC.spin, f * 56, 56, 56, 56, o.x - 28, y1 - 28); return; } groundShadow(ctx, o.x, o.y, 8.5, 2.5);
    if (o.stuck === null) blit(ctx, CG_PIC.spin, f * 56, 0, 56, 56, o.x - 28, y1 - 28); else if (o.home) blit(ctx, CG_PIC.home, ((Math.round(Math.atan2(e.y + 2 - o.y, e.x - o.x) / Math.PI * 8) % 16) + 16) % 16 * 72, Math.floor((cb.g - o.done) / 50) % 2 * 56, 72, 56, Math.round(o.x) - 36, Math.round(o.y - high) - 28);
    else blit(ctx, CG_PIC.sword, (o.done !== null ? 6 + Math.floor((cb.g - o.done) / CG_STEP) % 2 : o.heat()) * 48, lean * 56, 48, 56, o.x - 24, o.y - 46); if (o.hot()) cgGlint(ctx, o.x - 3, o.y - 22, shift);
  };
  return o;
}

// ---- The Anvil: it throws it up out of the picture, and its shadow follows him. And where it has come down it forges: Two at One Anvil
function cgAnvil(x, y) {                               // it stands where it came down last. It gives way like a body, and a blow on it does nothing, but for when a bar lies there and has just been struck
  const o = bdAdd({ forge: 'anvil', x, y, how: 'stands', since: -9999, bar: -1, need: 2, open: null }); let from = [x, y], to = [x, y], up = 0; const turns = how => { o.how = how; o.since = cb.g; };
  o.held = () => { o.bar = -1; o.coming = false; turns('held'); }; o.rises = (px, py, high) => { o.x = Math.round(px); o.y = Math.round(py); up = high; turns('up'); }; o.falls = () => { o.x = Math.round(o.x); o.y = Math.round(o.y); up = 260; turns('falls'); };          // (held: it is in the golem's drawings)
  o.lands = () => { turns('stands'); cgKlangs(o.x, o.y); }; o.hops = (px, py, high = 0) => { from = [o.x, o.y]; o.whither = to = [Math.round(px), Math.round(py)]; o.coming = false; up = high; turns('hops'); };
  o.comes = (px, py) => { o.hops(px, py); const dx = to[0] - o.x, dy = to[1] - o.y, d = Math.hypot(dx, dy); if (d > CG_BOUND) { o.coming = true; to = [Math.round(o.x + dx / d * CG_BOUND), Math.round(o.y + dy / d * CG_BOUND)]; } };              // hop by hop, over all that lies between
  o.lies = need => Object.assign(o, { bar: 0, need, open: null });
  o.takes = () => o.how === 'stands' && o.bar >= 0 && o.open !== null; o.aims = o.takes; o.near = (px, py) => o.takes() ? { x: bdHeld(px, o.x - 21, o.x + 21), y: bdHeld(py, o.y - 5, o.y + 5) } : CG_NOWHERE;
  o.struck = () => {
    if (!o.takes()) return; const e = cgIt(), a = cgAct(e); o.open = null; o.bar++; cgTings(o.x - 4, o.y - CG_FACE - 6); cgShakes(1, 80); if (o.bar < o.need) { cbLog(`TING!            ${o.bar} of ${o.need}: once more after its next blow`); return; }
    o.bar = -1; cgSword(o.x, o.y + 1, CG_FACE, [o.x, o.y], 'forge'); cgOf().rays = []; if (a) cgEnter(e, a, 'gapes'); cbLog('TING!            it is done. The first thing that ever was, here');
  };
  o.update = () => { if (o.coming && o.how === 'stands' && cb.g - o.since >= CG_STEP) o.comes(...o.whither); if (o.how !== 'hops') return; const u = bdHeld((cb.g - o.since) / CG_HOP, 0, 1); o.x = Math.round(from[0] + (to[0] - from[0]) * u); o.y = Math.round(from[1] + (to[1] - from[1]) * u); if (u >= 1) { turns('stands'); cgShakes(2, 140); cgPuff(o.x - 20, o.y, 1, null); cgPuff(o.x + 20, o.y, 1, null); } };
  o.shade = () => o.how === 'up' ? Math.min(2, Math.floor((cb.g - o.since) / 450)) : o.how === 'falls' ? 3 + (cb.g - o.since > CG_FALL / 2 ? 1 : 0) : -1;
  o.hue = () => o.bar < 0 || o.how !== 'stands' ? 9 : o.open !== null ? Math.min(2, Math.floor((cb.g - o.open) / 260)) : 2 + (Math.floor(cb.g / 260) % 3 ? 0 : 1);
  o.draw = ctx => {
    const ms = cb.g - o.since, how = o.how; let f = 3, h = 0; if (how === 'held') return; if (how === 'stands') f = ms < 70 ? 1 : ms < 150 ? 2 : 0; else if (how === 'up') { if (ms >= CG_RISES) return; h = up + 260 * ms / CG_RISES; } else if (how === 'falls') h = up * Math.max(0, 1 - (ms / CG_FALL) ** 2); else { const u = Math.min(1, ms / CG_HOP); h = up * (1 - u) + 80 * u * (1 - u); }
    if (how === 'stands' || how === 'hops') groundShadow(ctx, o.x, o.y, 23.5, 6.5); blit(ctx, CG_PIC.anvil, f * 56, 0, 56, 52, o.x - 28, o.y - 40 - Math.round(h)); if (o.hue() > 5) return; blit(ctx, CG_PIC.piece, o.hue() * 56, Math.min(2, o.bar) * 52, 56, 52, o.x - 28, o.y - 40 + (ms < 70 ? 1 : 0)); if (o.takes()) cgGlint(ctx, o.x - 6, o.y - CG_FACE - 3, 0);
  };
  return o;
}
const cgWalled = (x, y) => { const A = cb.forge?.anvil; return !!A && A.how === 'stands' && A.until > cb.g && Math.abs(x - A.x) < 24 && Math.abs(y - A.y) < 7; };             // Lio doesn't walk through it
function cgHunts(e, a, ms, step, walks) {              // the shadow is with him at once, and stays with him. The golem comes, too, but not so near; when the shadow stands still, it stands and looks up
  const K = cgOf(), h = cb.hero, p = cgHalf(e), on = CG_FOLLOWED[p], A = K.anvil; if (ms < on) { if (ssFar(h.x, h.y, e.x, e.y) > CG_KEEPS) { ssLooks(e); walks(h); } ssGoes(A, [h.x, h.y], (ms < CG_OVER[1] ? CG_OVER[0] : CG_FOLLOWS[p]) * step); }
  cgMarks(Math.round(A.x), Math.round(A.y), CG_UNDER); K.mark.fill = bdHeld(ms / (on + CG_LOCKED), 0, 1); if (ms >= on + CG_LOCKED - CG_FALL && A.how === 'up') A.falls(); if (ms < on + CG_LOCKED) return;
  K.mark.landed = cb.g; cgShakes(6, 340); cgHarms('anvil', a.A.name, a.A.dmg, K.mark.holds, A.x, A.y);
  if (ssFar(A.x, A.y, e.x, e.y) < CG_BROAD) { K.stays = CG_OWN.stub[p]; A.hops(...cgPlace(e.x + (A.x > e.x || e.x < CB.L + 80 ? 34 : -34), e.y + 18), 80); cgBonks(e, a, 'bonk'); return; }
  A.lands(); cgSoots(A.x, A.y, 22); const to = cgPlace(A.x, A.y); if (Math.hypot(to[0] - A.x, to[1] - A.y) > 2) A.hops(...to); cgGoes(e, a, [to[0], to[1] - 15], () => { a.A = cgMove('strikers'); cgEnter(e, a, 'lays'); });
}
function cgBonks(e, a, how) {                          // on its own head
  const K = cgOf(); K.mark = null; K.rays = []; cgKlangs(e.x, e.y + 2, 84, false); cgSays(e.x, e.y - 112, how === 'bonk' ? 'BONK!' : 'KLANG!'); cgShards(e.x, e.y + 2, 6, CG_HOT, 76, 12); cgShakes(7, 420);
  e.aim = [0, 1, 2, 3, 4, 3, 2, 1][glDir(e.aim)] * 45; ssTurned(e); cgEnter(e, a, 'bonked'); cgHurts(e, how, how === 'bonk' ? 'BONK' : 'The Great Sword', 'its head is in its shoulders: STUCK');            // (with its face to us)
}
function cgForges(e, a) {                              // a cross of fire: straight, or aslant
  const K = cgOf(), { x, y } = K.anvil; K.rays = [0, 90, 180, 270].map(deg => { const [ux, uy] = ssToward(deg + (K.stroke % 2 ? 45 : 0)), line = [x, y, x + ux * CG_RAY, y + uy * CG_RAY]; return Object.assign(cgLane(...line, CG_BROADS), { line }); }); cgEnter(e, a, 'forges');
}
function cgFires(A, wide = CG_BROADS) {                // it runs out along what was shown, and burns whoever stands there as it comes by
  const K = cgOf(), g0 = cb.g, [fast, each, tail] = CG_FIRE, lines = K.rays.map(m => { m.landed = cb.g; return m.line; }); let lit = 0;
  const burns = ([x, y, gx, gy], far, side) => { const long = ssFar(x, y, gx, gy), u = far / long; if (u > 1) return; const px = x + (gx - x) * u - (gy - y) / SS_FLAT / long * side + Math.random() * 4 - 2, py = y + (gy - y) * u + (gx - x) / long * side * SS_FLAT + Math.random() * 4 - 2;         // (by turns left and right: as broad as it was red)
    if (!avIn([CB.L + 2, 38, CB.R - 2, 304], px, py)) return;
    cgOnce('flame', 44, 60, 22, 54, 7, 52, px, py, u < 0.28 ? 2 : u < 0.65 ? 1 : 0, null); for (let i = 0; i < 3; i++) K.soot.turns(px + Math.random() * 18 - 9, py + Math.random() * 8 - 4, 1.5 + Math.random() * 2.5); };
  const o = bdAdd({ forge: 'fire', y: 0, lines, wide, update: () => {
    const front = fast * (cb.g - g0); for (; lit * each <= front; lit++) for (const l of lines) burns(l, lit * each + 6, (lit % 2 ? 0.45 : -0.45) * wide);
    const on = (px, py) => lines.some(([x, y, gx, gy]) => { const dx = gx - x, dy = (gy - y) / SS_FLAT, long = Math.hypot(dx, dy), s = ((px - x) * dx + (py - y) / SS_FLAT * dy) / long; return s >= Math.max(0, front - tail) && s <= Math.min(front, long) && Math.abs((px - x) * dy - (py - y) / SS_FLAT * dx) / long <= wide; });
    if (cb.g >= K.burnt && !ssAloft(cb.hero) && cgHarms('ray', 'Fire', A.ray ?? A.dmg, on, lines[0][0], lines[0][1])) K.burnt = cb.g + 600; if (front - tail > Math.max(...lines.map(l => ssFar(...l)))) o.until = cb.g;
  } });
}

// ---- Bellows: it breathes in, its grate stands open, and one blow then slams it shut. Else there comes out what was in there
function cgFans(e) { const K = cgOf(), M = K.mark; if (M && M.fan === e.aim && M.landed === null) return; K.mark = Object.assign(cgRed(ssFan(e.x, e.y, CG_REACH, e.aim, CG_FAN)), { fan: e.aim, fill: M?.landed === null ? M.fill : 0 }); }
function cgBlows(e) {
  const K = cgOf(), [mx, my] = CG_MOUTH[e.view], g0 = cb.g, bits = Array.from({ length: 34 }, (_, i) => { const [x, y] = ssToward(e.aim + CG_FAN * (Math.random() * 2 - 1)), far = CG_REACH * (0.55 + 0.45 * Math.random()), low = 0.5 + 0.4 * Math.random(); return { x: x * far - mx * low, y: y * far - (my - 2) * low, late: i * 8, size: 1 + Math.floor(Math.random() * 3) }; });
  K.mark.landed = cb.g; cgShakes(4, 320); const x0 = e.x + mx, y0 = e.y + my, back = uv(e.aim)[1] < -0.4, draw = ctx => { for (const b of bits) { const u = (cb.g - g0 - b.late) / 380; if (u < 0 || u >= 1) continue; const w = 1 - (1 - u) * (1 - u); blit(ctx, CG_PIC.breath, Math.floor(u * 7) * 40, Math.min(b.size, Math.floor(u * 6)) * 40, 40, 40, x0 + b.x * w - 20, y0 + b.y * w - 20); } };
  bdAdd({ forge: 'blast', until: g0 + 380 + 34 * 8, draw, ...(back ? { sortY: () => e.y - 0.3 } : { over: true }) });
  for (let i = 0; i < 26; i++) { const [x, y] = ssToward(e.aim + CG_FAN * (Math.random() * 2 - 1)), far = CG_REACH * Math.sqrt(0.06 + 0.89 * Math.random()), q = [e.x + x * far, e.y + y * far]; if (avIn(CG_FLOOR, ...q)) K.soot.turns(...q, 6 + Math.random() * 7); }
  for (const o of cgAll('sword')) if (K.mark.holds(Math.round(o.x), Math.round(o.y))) o.heats();
}
function cgSlams(e) {                                  // shut, with all that was to come out
  const K = cgOf(), a = cgAct(e), [x, y] = CG_MOUTH[e.view]; K.mark = null; K.left = 0; cgTings(e.x + x, e.y + y); cgShakes(5, 300); cgEnter(e, a, 'chokes'); cgHurts(e, 'choke', 'Its grate, shut', 'it chokes: DAZED');
}

// ---- The Great Sword: it empties its crucible into the mould of the floor, and hammers where Lio is. Three flaws, while it is hot. Or it smashes it, as it does with all
const cgThere = G => G.began !== null && G.rose === null, cgRows = G => G.began === null ? 0 : Math.min(CG_GREAT.h, CG_GREAT.runs * (cb.g - G.began)), cgHeat = G => { const f = CG_GREAT.heats.findIndex(ms => cb.g - G.began < ms); return f < 0 ? 4 : f; };
function cgBurns(x, y) { const G = cgOf().great, r = y - CG_GREAT.y; return cgThere(G) && r <= cgRows(G) && cgHeat(G) < 4 && cgIron(x, y) && !G.done.some((done, i) => done && r >= CG_GREAT.parts[i] && r < CG_GREAT.parts[i + 1]); }
function cgTips(how) { const C = cgOf().crucible; C.how = how; C.since = cb.g; }
function cgHauls(e, a) { const K = cgOf(); K.mark = null; K.mould = cgMould(); cgEnter(e, a, 'hauls'); }                                               // the shape of it is there before the iron is
function cgRuns() {
  const G = cgOf().great; Object.assign(G, { began: cb.g, rose: null, fell: false, done: [false, false, false] });
  CG_GREAT.flaws.forEach((y, i) => { const o = bdAdd({ forge: 'flaw', i, x: 120, y, ground: true }); o.aims = () => cgThere(G) && !G.done[i] && cgHeat(G) < 4 && cgRows(G) > y - CG_GREAT.y + 12; o.near = (px, py) => o.aims() ? { x: bdHeld(px, 104, 136), y: bdHeld(py, y - 9, y + 9) } : CG_NOWHERE;               // (its blade is broad: he needn't lean over it)
    o.update = () => { if (G.began === null) o.until = cb.g; }; o.struck = () => { if (o.aims()) cgSound(i); }; o.draw = ctx => { if (!o.aims()) return; blit(ctx, CG_PIC.flaw, Math.floor(cb.g / 110) % 4 * 48, 0, 48, 28, 96, y - 14); cgGlint(ctx, 120, y, i * 250); }; });
}
function cgSound(i) {                                  // that part of it is steel now, and bears him; and when all of it is, it goes up...
  const K = cgOf(), G = K.great, e = cgIt(), a = cgAct(e); G.done[i] = true; cgTings(120, CG_GREAT.flaws[i] - 8); cgShakes(1, 80); if (G.done.includes(false)) { cbLog('TING!            a flaw less: that part of it is steel, and bears you'); return; }
  G.rose = cb.g; K.mark = null; K.rays = []; cgShakes(4, 500); if (a) cgEnter(e, a, 'gapes'); cbLog('TING!            it is done: the Great Sword');
}
function cgGone() { Object.assign(cgOf().great, { began: null, rose: null }); }
function cgStation(e, a) {                             // to the flaw that is nearest to him; and when it has gone black, that was that
  const K = cgOf(), G = K.great; K.mark = null; K.rays = []; if (cgHeat(G) >= 4) { cgShakesHead(e, a); return; } const y = CG_GREAT.flaws.filter((_, i) => !G.done[i]).sort((p, q) => Math.abs(p - cb.hero.y) - Math.abs(q - cb.hero.y))[0];
  cgGoes(e, a, [CG_STATION[0], y + CG_STATION[1]], () => {
    K.move = 'great'; if (cgHeat(G) >= 4) { cgShakesHead(e, a); return; } K.mark = null; cgMarks(120, y, 22); K.rays = [-1, 1].map(side => { const line = [120 + side * 20, y, 120 + side * 196, y]; return Object.assign(cgLane(...line, 16), { line }); }); cgEnter(e, a, 'raises');
  }, 180, true);
}
function cgShakesHead(e, a) {                          // not good enough. As always
  const K = cgOf(), h = cb.hero; K.move = 'smash'; K.mark = null; K.at = [e.x + CG_HITS[4][0], e.y + CG_HITS[4][1]]; e.aim = 180; K.rays = [];
  CG_GREAT.flaws.forEach((y, i) => { if (K.great.done[i]) return; const [ux, uy] = bdUnit(h.x - 120, h.y - y); for (const side of [1, -1]) { let gx = 120, gy = y; for (let n = 0; n < 80 && avIn([CB.L - 3, 33, CB.R + 3, 309], gx + ux * side * 4, gy + uy * 4); n++) { gx += ux * side * 4; gy += uy * 4; } const line = [120, y, gx, gy]; K.rays.push(Object.assign(cgLane(...line, 16), { line })); } }); cgEnter(e, a, 'shakes');
}
function cgSplinter([x, y, gx, gy], A) {               // a piece of it: it flies along its line, into the wall's foot
  const o = bdAdd({ forge: 'splinter', x, y }); o.update = step => { const left = ssGoes(o, [gx, gy], CG_SPLINTS * step); if (left < 1 || cgHarms('splinter', 'A splinter', A.splinter, (px, py) => ssFar(px, py, o.x, o.y) < 16, o.x - (gx - x) * 0.1, o.y - (gy - y) * 0.1)) { cgShards(o.x, o.y, 6, CG_BLACK, 8); cgPuff(o.x, o.y - 6, 1, null); o.until = cb.g; } };
  o.draw = ctx => { groundShadow(ctx, o.x, o.y, 8.5, 2.5); blit(ctx, CG_PIC.spin, Math.floor(cb.g / 42) % 12 * 56, 56, 56, 56, o.x - 28, o.y - 38); };
}

// ---- small things
function cgOnce(name, w, h, ax, ay, n, ms, x, y, row = 0, how = 'over') { const o = ssOnce(name, w, h, ax, ay, n, row, ms, x, y, how === 'low', CG_PIC[name]); if (how === 'over') { o.over = true; o.sortY = null; } return o; }          // a row of drawings, one after another, and gone; how: over all, low on the floor, or (null) among them
const cgPuff = (x, y, size, how = 'over') => cgOnce('puff', 36, 36, 18, 18, 6, 90, x, y, size, how), cgShards = (x, y, n, kinds, up = 0, wide = 8) => ssShards(x, y, n, wide, 8, CG_PIC.shard, kinds, up);
const cgSays = (x, y, text, his = 0) => ssSays(x, y, text, CG_PIC.word, CG_LETTERS, his);
function cgKlangs(x, y, up = 0, says = true) { cgOnce('clang', 144, 100, 72, 72, 7, 50, x, y + 1 - up); if (!up) cgOnce('crack', 80, 44, 40, 22, 5, 380, x, y, 0, 'low'); if (says) cgSays(x, y - 44 - up, 'KLANG!'); }                       // its hammer: sparks, and what is left of that on the floor
function cgTings(x, y) { cgOnce('ting', 72, 72, 36, 36, 6, 50, x, y); cgShards(x, y + 14, 5, CG_BRIGHT, 14); cgSays(x, y - 20, 'TING!', 1); }        // and Lio's blow
function cgGlint(ctx, x, y, shift) { const f = Math.floor((cb.g + shift) % 760 / 70); if (f < 5) blit(ctx, CG_PIC.glint, f * 16, 0, 16, 16, x - 8, y - 8); }                    // this is for Lio
function cgSoots(x, y, wide) { for (let i = 0; i < 9; i++) { const [ux, uy] = ssToward(Math.random() * 360), r = wide * Math.random(); cgOf().soot.turns(x + ux * r, y + uy * r, 2 + Math.random() * 3); } }
const cgEmber = left => ({ x: CB.L - 60 + Math.random() * 520, y: 40 + Math.random() * 270, v: 0.009 + Math.random() * 0.014, sway: Math.random() * 6.28, left });

// ---- drawing
const CG_EMBERS = ['#ffd06a', '#ff8a36', '#c8442a'], CG_DRAUGHT = ['#e8dae6', '#b4a2b8', '#ffb058'];
const CG_CRUCIBLE = { hangs: [0, 200, 1], tips: [1, 150, 0], pours: [2, 90, 1], rights: [1, 110, 0], cracks: [3, 170, 0] };           // its row, ms for a drawing, and whether it goes round
function cgFloor(ctx) {                                // over the floor, under everyone: the hall, its hearth, the great sword, the crucible, the light of what is hot, shadows of what is up there, and what is red
  const K = cb.forge; if (!K?.on) return; const hall = K.soot.seen(), G = K.great, A = K.anvil, C = K.crucible, [row, d, round] = CG_CRUCIBLE[C.how], n = Math.floor((cb.g - C.since) / d); cbPic(ctx, CG_PIC.forge); if (hall) ctx.drawImage(hall, CB.L, 0); blit(ctx, CG_PIC.hearth, Math.floor(cb.g / 100) % 6 * 64, 0, 64, 30, 88, 4);
  if (cgThere(G)) { cgPours(ctx, G, 0, 0); const r = cgRows(G); if (r < CG_GREAT.h) blit(ctx, CG_PIC.front, Math.floor(cb.g / 70) % 3 * 56, 0, 56, 20, 92, CG_GREAT.y + r - 10); }
  if (C.how === 'rights' && n > 3) cgTips('hangs'); const f = round ? n % 4 : Math.min(3, n); blit(ctx, CG_PIC.crucible, (C.how === 'rights' ? 3 - f : f) * 96, row * 128, 96, 128, 72, -48);
  const gleam = (x, y, heat) => { if (heat < 5) blit(ctx, CG_PIC.gleam, heat * 72, 0, 72, 36, x - 36, y - 18); }; for (const o of cgAll('sword')) if (o.stuck !== null && o.done === null && o.melts === null) gleam(o.x, o.y, o.heat()); if (A.until > cb.g) { gleam(A.x, A.y, A.hue()); if (A.shade() >= 0) blit(ctx, CG_PIC.shade, A.shade() * 72, 0, 72, 32, A.x - 36, A.y - 16); }
  if (G.rose !== null && !G.fell && cb.g - G.rose > CG_GREAT.rises) { const e = cgIt(); blit(ctx, CG_PIC.shade, Math.min(4, Math.floor((cb.g - G.rose - CG_GREAT.rises) / 130)) * 72, 0, 72, 32, e.x - 36, e.y - 16); }
  for (const m of [K.mark, ...K.rays, ...cgAll('sword').map(o => o.ring)]) m?.draw(ctx); if (K.mould) { ctx.save(); ctx.beginPath(); ctx.rect(STAGE.X, CG_GREAT.y + Math.round(cgRows(G)), STAGE.W, CB.H); ctx.clip(); K.mould.draw(ctx); ctx.restore(); }                  // (what is red has still to come)
}
function cgPours(ctx, G, ox, oy) {                     // it fills from its pommel; its arms fill from the middle; and what Lio has finished is steel
  const S = CG_GREAT, r = Math.floor(cgRows(G)), heat = cgHeat(G); for (let i = 0; i < 3; i++) { const top = S.parts[i], end = Math.min(S.parts[i + 1], r), col = (G.done[i] ? 5 : heat) * S.w; if (end > top) blit(ctx, CG_PIC.great, col + 26, top, 52, end - top, S.x + 26 + ox, S.y + top + oy); if (!i && r > S.guard[0]) { const half = Math.min(52, Math.round((r - S.guard[0]) * 1.4)); blit(ctx, CG_PIC.great, col + 52 - half, S.guard[0] - 2, half * 2, 16, S.x + 52 - half + ox, S.y + S.guard[0] - 2 + oy); } }
}
function cgAir(ctx, e) {                               // over all of them: the great sword, on its way up, and down; the embers, what it breathes in, and the glint in its open grate
  const K = cgOf(), G = K.great, [mx, my] = CG_MOUTH[e.view ?? 2]; if (cgGapes(e)) cgGlint(ctx, e.x + mx, e.y + my, 0);
  if (G.rose !== null && G.began !== null) {           // up out of the picture, over the golem, and down, point first
    const ms = cb.g - G.rose, S = CG_GREAT; if (ms < S.rises) cgPours(ctx, G, 0, -Math.round(390 * Math.max(0, (ms - 120) / (S.rises - 120)) ** 2)); else { const u = bdHeld((ms - S.rises - 420) / 190, 0, 1); cgPours(ctx, G, Math.round(e.x) - 120, Math.round(e.y - 92 - S.y - 234 - 390 * (1 - u * u))); if (u >= 1 && !G.fell) { G.fell = true; cbAt(cb.g, () => cgTakes('great')); } }
    if (ms > S.rises + 870) { for (let i = 0; i < 5; i++) cgShards(e.x + Math.random() * 12 - 6, e.y + 4, 4, CG_BRIGHT, 90 + i * 42, 14); cgGone(); }
  }
  for (const b of K.embers) { ctx.fillStyle = CG_EMBERS[b.left > 1600 ? 0 : b.left > 600 ? 1 : 2]; ctx.fillRect(Math.round(b.x), Math.round(b.y), 1, 1); }
  for (const b of K.draught) { ctx.fillStyle = CG_DRAUGHT[b.tone]; for (let i = 0; i < 3; i++) { const u = Math.min(1, (cb.g - b.g0) / 460 + i * 0.02); ctx.fillRect(Math.round(e.x + mx + b.x * (1 - u * u)), Math.round(e.y + my + b.y * (1 - u * u)), 1, 1); } }           // (short streaks)
}

// ---- its end: the Forge Warden sits down by the anvil like a big, patient dog, and all that it never finished is done. Then, crack, the great crucible splits
function cgEnd(e) {
  const K = cb.forge; if (!K || !BOSSES[e.boss].forge) return; const A = K.anvil; K.mark = K.mould = null; K.rays = []; K.draught = []; A.bar = -1; if (A.how !== 'stands' && A.how !== 'hops') { [A.x, A.y] = cgPlace(e.x + 36, e.y + 16); A.hops(A.x, A.y, 90); } cgGone(); for (const o of [...cgAll('fire'), ...cgAll('splinter')]) o.until = cb.g;
}
function cgClear(e) {                                  // where the Warden sits: not in a wall, and never behind Lio (cbDrawFall)
  const x = bdHeld(0, CB.L + 62 - e.x, CB.R - 88 - e.x), dx = cb.hero.x - e.x, dy = cb.hero.y - e.y; return [x, dy > 0 && dy < 40 && Math.abs(dx - x - 10) < 76 ? Math.max(-Math.min(40 - dy, 24), 76 - e.y) : 0].map(Math.round);
}

// ---- the demo's Lio: out of what is red; and he finishes what is hot
function cgBot(h) {
  const K = cb.forge, e = K && cgIt(); if (!K?.on || !e || e.dead) return false; const a = cgAct(e), st = a?.st, G = K.great, A = K.anvil, melee = cbMelee(), reach = melee ? 21 : 84, still = () => { cb.move = [0, 0]; return true; }, may = () => cb.steps > 0 && cb.g - cb.lastStep > 400;
  const red = [cgBurns]; for (const m of [K.mark, ...K.rays, ...cgAll('sword').map(o => o.ring)]) if (m && m.landed === null) red.push(m.holds); if (K.mould) red.push((x, y) => cgIron(x, y)); for (const o of cgAll('splinter')) red.push((x, y) => ssFar(x, y, o.x, o.y) < 24);
  const fires = cgAll('fire'), on = (x, y) => fires.some(o => o.lines.some(([x0, y0, gx, gy]) => { const dx = gx - x0, dy = (gy - y0) / SS_FLAT, long = Math.hypot(dx, dy), s = ((x - x0) * dx + (y - y0) / SS_FLAT * dy) / long; return s > -4 && s < long && Math.abs((x - x0) * dy - (y - y0) / SS_FLAT * dx) / long < o.wide + 4; }));
  const near = (x, y) => [[0, 0], [5, 0], [-5, 0], [0, 4], [0, -4]].some(([dx, dy]) => red.some(is => is(Math.round(x + dx), Math.round(y + dy)))), shut = (x, y) => blocked(x, y, 5) || cgWalled(x, y);
  const to = (x, y) => { if (Math.hypot(x - h.x, y - h.y) < 3) return still(); const [ux, uy] = bdUnit(x - h.x, y - h.y), ok = (px, py) => [5, 11].every(r => { const qx = h.x + px * r, qy = h.y + py * r; return !shut(qx, qy) && !on(qx, qy) && !near(qx, qy); }); for (const deg of [0, 30, -30, 60, -60, 90, -90]) { const [cx, cy] = uv(deg), px = ux * cx - uy * cy, py = ux * cy + uy * cx; if (ok(px, py)) { cb.move = [px, py]; return true; } } return still(); };
  const tap = o => { cb.move = [0, 0]; h.aim = angTo(h, o); h.face = dirOf8(h.aim); if (cb.g >= cb.botNext) { cb.botNext = cb.g + 230; cbTap(); } return true; }, gap = o => { const q = o.near(h.x, h.y); return Math.hypot(q.x - h.x, q.y - h.y); };
  if (st !== K.sees) { if (['hunts', 'breathes', 'lays', 'pours'].includes(st)) K.knows = Math.random() < 0.85; K.sees = st; }
  if (K.knows && st === 'breathes') { const [ux, uy] = ssToward(e.aim), d = ssFar(h.x, h.y, e.x, e.y), ahead = Math.abs(angDiff(Math.atan2((h.y - e.y) / SS_FLAT, h.x - e.x) * 180 / Math.PI, e.aim)) < 30; if (cgGapes(e) && ahead && d < (melee ? 56 : 130)) return tap({ x: e.x, y: e.y }); if (cb.g - a.g0 < cgLong(e, st) - 340 || cgGapes(e) && ahead) { const r = melee ? 46 : 84, x = e.x + ux * r, y = e.y + uy * r; if (Math.hypot(x - h.x, y - h.y) < 4) return still(); cb.move = bdUnit(x - h.x, y - h.y); return true; } }
  if (K.knows && st === 'hunts' && cb.g - a.g0 < CG_FOLLOWED[cgHalf(e)]) { const [ux, uy] = Math.hypot(e.x - A.x, e.y - A.y) > 4 ? bdUnit(e.x - A.x, e.y - A.y) : [0, 1], x = e.x + ux * 26, y = e.y + uy * 16; if (Math.hypot(x - h.x, y - h.y) < 5) return still(); cb.move = bdUnit(x - h.x, y - h.y); return true; }        // the shadow over its own head
  if (near(h.x, h.y) || on(h.x, h.y)) {                // the nearest place that is not red
    let best = null, least = 1e9; for (let i = 0; i < 24; i++) for (const r of [10, 18, 28, 40, 54, 70]) { const [ux, uy] = uv(i * 15), x = h.x + ux * r, y = h.y + uy * r, d = r + (K.knows && st === 'forges' ? Math.hypot(x - A.x, y - A.y) * 0.5 : 0); if (d < least && !shut(x, y) && !near(x, y) && !on(x, y)) { least = d; best = [x, y]; } }
    const last = [K.mark, ...K.rays].some(m => m && m.landed === null && m.fill > 0.8 && m.holds(Math.round(h.x), Math.round(h.y))); if (best) cb.move = bdUnit(best[0] - h.x, best[1] - h.y); else still(); if (last && may()) cbStep(); return true;
  }
  if (cgThere(G) && cgRows(G) >= CG_GREAT.h - 2 && cgHeat(G) < 4 && K.knows) { const o = cgAll('flaw').filter(q => q.aims()).sort((p, q) => Math.abs(p.y - h.y) - Math.abs(q.y - h.y))[0]; if (o) return gap(o) <= (melee ? 18 : 34) ? tap({ x: 120, y: o.y }) : to(h.x < 120 ? 90 : 150, o.y); }
  if (cgThere(G) && cgHeat(G) < 4 && h.x < 120) return cbMelee() ? to(76, h.y) : tap(e);                                                               // (it is beyond the iron)
  if (K.knows && ['lays', 'forges'].includes(st)) { if (A.takes() && gap(A) <= reach) return tap(A); const aslant = (K.stroke + (a.did && st === 'forges' ? 1 : 0)) % 2, side = h.x < A.x ? -1 : 1; return to(A.x + (aslant ? 0 : side * 31), A.y + (aslant ? 27 : 15)); }
  const hot = cgAll('sword').filter(o => o.hot() && cb.g - o.stuck + Math.max(0, apart(o, h) - reach) / 0.06 < CG_HEATS[4] - 200).sort((p, q) => apart(p, h) - apart(q, h))[0]; if (hot && apart(hot, h) < 100) return apart(hot, h) <= reach - 2 ? tap(hot) : to(hot.x + (h.x < hot.x ? -14 : 14), hot.y + 3);
  if (melee && !st?.startsWith('d') && (cgAll('fire').length || K.rays.length)) return still(); return false;
}
