// Keeper of the Light preview page: the Sandshade Scorpion's moves. It has swallowed the noon of the desert, and carries it in the glasses of its tail. Sand is its
// element: it runs below it, and it can stop on it. But its sting is so hot that sand melts, and glass is Lio's: glowing it burns him; cold it bears him, and nothing
// gets through it from below, and nothing can stop on it from above. So he chooses where the glass goes, by where he stands as it stings. The same moves as in the
// game, with its measures (game/scripts/actors/sandshade.gd, dunes.gd; pictures: art/src/handdrawn/scorpion/things.py). Lio walks here at 64 px a second, there at 76:
// so whatever he has to walk out of takes its time here, and what he has to outrun is slower, by as much. Plain scripts sharing one global scope, loaded in order by
// index.html (no server or bundler needed).
'use strict';

const SS_SHAPES = ['sting', 'pincers', 'scuttle', 'sanddive', 'sunlens', 'hourglass'];
const SS_PIC = Object.fromEntries(['glass', 'lake', 'splash', 'melt', 'gob', 'gust', 'clap', 'burst', 'puff', 'ridge', 'shade', 'hole', 'pit', 'wave', 'shard', 'spot', 'word', 'desert', 'sand', 'caps'].map(k => [k, `enemies/sandshade-scorpion-${k}.png`]));
// its states: ms in the first and the second half of the fight, the action, and which of its drawings are up over that time (null: it loops, or has a way of its own)
const SS_OWN = {
  hides: [1700, 1700, 'idle', null], walks: [2400, 2000, 'walk', null],
  lifts: [1000, 860, 'sting_windup', [0, 1, 2, 3, 3]], again: [680, 600, 'sting_windup', [1, 2, 3, 3]], stings: [498, 498, 'sting', [0, 1, 2, 3, 4, 5]],
  opens: [760, 660, 'snip_windup', [0, 1, 2]], snips: [996, 996, 'snip', [0, 1, 2, 3, 3, 3, 3, 3, 4, 5, 6, 7]], spreads: [900, 780, 'clap_windup', [0, 1, 1]], claps: [415, 415, 'clap', [0, 1, 2, 2, 3]],
  backs: [700, 620, 'run', null], scrabbles: [1000, 860, 'run', null], wheels: [820, 720, 'run', null], runs: [0, 0, 'run', null], skids: [249, 249, 'skid', [0, 1, 2]],
  slips: [0, 0, 'slip', null], tumbles: [249, 249, 'tumble', [0, 1, 2]], dazed: [2300, 2000, 'daze', null], rights: [332, 332, 'right', [0, 1, 2, 3]],
  dives: [498, 498, 'dive', [0, 1, 2, 4, 5, 7]], digs: [3600, 3200, 'idle', null], comes: [820, 720, 'idle', null], erupts: [581, 581, 'rise', [0, 1, 2, 3, 4, 5, 6]],
  stuck: [2200, 1900, 'stuck', null], frees: [581, 581, 'rise', [0, 1, 2, 3, 4, 5, 6]],
  aims: [664, 560, 'lens_windup', [0, 1, 2, 3]], burns: [4150, 4150, 'lens', [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]], spent: [1900, 1700, 'spent', [0, 1, 2, 2, 3, 3, 4, 5, 6, 7, 8, 9]],
  draws: [5000, 5000, 'funnel', [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]], turns: [581, 581, 'rise', [0, 1, 2, 3, 4, 5, 6]],
};
const SS_BELOW = ['hides', 'digs', 'comes'], SS_SUNK = ['stuck', 'draws'];                              // nobody can strike it then; and then there is little of it to be seen
const SS_SOFT = { dazed: 1.5, stuck: 1.25, spent: 1.25 }, SS_HURT = { bonk: 0.03, crash: 0.03, ray: 0.03 };            // so much a blow does then: its belly has no glass on it; and of its HP: what it does to itself
const SS_TURNS = [['sting', 'scuttle', 'lens', 'dive'], ['sting', 'hourglass', 'sting', 'scuttle', 'lens', 'dive']];     // in turn, in each half
const SS_STEP = 83, SS_QUICK = 1.35, SS_FLAT = 0.5, SS_RED = '#a8143c';                                                  // ms: a drawing; so much quicker its feet go than they were drawn for; the ground is this flat; (the red of the others would be lost on this sand)
const SS_ROOM = [CB.L + 40, 84, CB.R - 40, 278], SS_EDGE = [CB.L + 28, 62, CB.R - 28, 286], SS_TRACK = [CB.L + 20, 58, CB.R - 20, 288], SS_FIELD = [CB.L + 8, 44, CB.R - 8, 298], SS_LIT = [CB.L + 22, 56, CB.R - 22, 290];      // where it stands; as far as this it goes when it strikes, and when it runs; the floor; and as far as this the sun burns
const SS_SPOT = [120, 132], SS_MIDDLE = [120, 170];    // where it comes out; and where it digs itself in
const SS_WALKS = 0.07, SS_CLOSE = 140, SS_NEAR = 62;  // px a ms, as its feet are drawn to hold the ground; px over the ground: as near as this it comes to sting, and as near as this it snips
const SS_STING = 44, SS_STUNG = 74, SS_LUNGE = 96, SS_STINGS = [3, 4], SS_POOL = [CB.L + 52, 68, CB.R - 52, 276];        // px ahead of it: there its sting comes down; so wide; and so far it leaps for that; where there is room for the lake that this melts
const SS_SNIPS = 132, SS_CLAPS = 150, SS_SIDE = 35, SS_HALF = [55, 75];                                 // px: so far a pincer reaches, and both; degrees: so far to its side one of them sweeps, so wide, and so wide both
const SS_RUNS = 0.24, SS_SLIDES = 0.22, SS_BACKS = 0.24, SS_TIMES = [3, 4];                             // px a ms: at him, over glass, and backwards for its run-up
const SS_PAST = 84, SS_BRAKES = 34, SS_LEAST = 96, SS_SKIDS = 136, SS_LANE = 44, SS_HOLD = 34;          // px: so far beyond him it runs, and stops in this; (for less it isn't worth it); so far it goes on beyond the glass; so much to either side it strikes; so far before it it holds its pincers
const SS_DIGS = [0.105, 0.12], SS_DIVES = [2, 3], SS_BURST = 78, SS_BURIED = 84;                         // px a ms: the ridge; px: so far round it the sand flies up; and so far it covers glass
const SS_FOLLOWS = [0.0488, 0.0545], SS_SPOTS = [2, 3], SS_BURNT = 33, SS_APART = 84, SS_BEAD = 22, SS_SUN = [60, 11];   // px a ms: a burning spot; so many; so wide, and so far from one another they keep; px from one sheet of its ribbon to the next; where the sun stands
const SS_TIP = [[-31, -87], [-23, -99], [-1, -104], [22, -100], [31, -88], [23, -77], [0, -73], [-22, -76]];            // its sting, held up to that
const SS_DRAWS = [0.045, 0.034], SS_FLOATS = [0.0101, 0.0101], SS_SNAPS = 70, SS_PIT = [150, 300];   // px a ms: so fast the sand runs, at the middle and further out, and glass on it; px: there are its pincers; so far it slows down, and so far it runs, from everywhere on the floor
const SS_GOBS = [6, 500, 640, 760], SS_GOB = 42;       // what its tail flings out of the funnel: so many, the first after so long, one after the other, so long in the air; so wide
const SS_COOLS = 180, SS_BURIES = 170, SS_LASTS = [15000, 9000, 5000], SS_MOST = 120;                   // ms: a drawing of glass, five of them till it is cold; ...; then the wind has covered it: a sheet, a lake, a piece of the ribbon; so many pieces
const SS_WAVE = [14, 13.5, 22, 9], SS_AFTER = 900;                  // px over the ground: where it begins, and so much further with each drawing; so many, as far as the edges of the floor; its crest; ms: then comes another one
const SS_BLOWS = { sting: [36, 0], burn: [15, 0], snip: [27, 0], clap: [51, 14], burst: [66, 18], run: [66, 18], ray: [12, 0], snap: [111, 24], wave: [51, 14], gob: [40, 10] };            // how far, and how high, it throws Lio
const ssOf = () => cb.dunes ??= { on: false, roused: false, turn: 0, since: 0, walked: false, left: 0, way: [0, 1], from: SS_SPOT, goal: SS_SPOT, at: SS_SPOT, saw: null, laid: null, puffed: 0, turned: 0, spins: 1, post: false, pane: null, mark: null, burnt: 0, sees: null, knows: false,
  glass: [], beads: 0, seen: null, layers: null, ridge: { on: false, x: 0, y: 0, way: [1, 0], last: [0, 0] }, rays: [], tip: SS_SPOT, pit: null, waves: [], sand: bkSnow(SS_PIC.sand) };
const ssIt = () => cb.enemies.find(o => o.boss && BOSSES[o.boss].desert);
const ssHalf = e => e.phase > 1 ? 1 : 0;
const ssAct = e => e?.act?.kind === 'dunes' ? e.act : null;
const ssLong = (e, st) => SS_OWN[st][ssHalf(e)];
const ssMove = id => gbAbility(BOSSES[ssIt().boss], id);
const ssFar = (x, y, x1, y1) => Math.hypot(x1 - x, (y1 - y) / SS_FLAT);                                 // over the ground, as it lies
const ssToward = deg => { const [x, y] = uv(deg); return [x, y * SS_FLAT]; };
const ssAhead = (e, px, deg = e.aim) => { const [x, y] = ssToward(deg); return [e.x + x * px, e.y + y * px]; };
const ssSees = (dx, dy) => glDir(Math.atan2(dy / SS_FLAT, dx) * 180 / Math.PI) * 45;
const ssLooks = e => { e.aim = ssSees(cb.hero.x - e.x, cb.hero.y - e.y); }, ssTurned = e => { e.view = e.want = glDir(e.aim); };
const ssStand = (x, y, room = SS_ROOM) => avStand(x, y, room, SS_SPOT);
const ssGoes = (e, [gx, gy], px) => { const d = Math.hypot(gx - e.x, gy - e.y); if (d <= px) { e.x = gx; e.y = gy; return 0; } e.x += (gx - e.x) / d * px; e.y += (gy - e.y) / d * px; return d - px; };             // toward there; how far it is still
const ssAloft = h => !!h.toss && cb.g - h.toss.g0 < h.toss.ms;
function ssOn(e, x, y) {                               // where a blow meets it: anywhere on what it stands on, or lies on (nearOn)
  const [w, d] = SS_SUNK.includes(ssAct(e)?.st) ? [26, 13] : [36, 18], q = Math.hypot((x - e.x) / w, (y - e.y) / d); return q <= 1 ? { x, y } : { x: e.x + (x - e.x) / q, y: e.y + (y - e.y) / q };
}
function ssHarms(move, what, dmg, inside, x, y, by = ssIt(), blows = SS_BLOWS) {              // x, y: where from. 'hurt': it did; true: he has dodged it
  const h = cb.hero, was = h.hurtAt; if (!inside(h.x, h.y) && !cb.stepFrom || !cbStrikeHero(by, inside, what, dmg)) return false; if (h.hurtAt !== cb.g || was === cb.g) return true;
  const [px, hgt] = blows[move]; cbHeroStruck({ x, y: Math.hypot(h.x - x, h.y - y) > 2 ? y : y - 4 }, null, dmg); h.knock.v = px; if (hgt) { h.knock.ms = 480; h.knock.until = cb.g + 480; h.toss = { g0: cb.g, ms: 480, hgt }; } return 'hurt';
}
function ssHurt(e, h, notes) {                         // a blow on it (cbHit): on its back, stuck, or with its tail empty it is soft
  const k = cb.dunes && BOSSES[e.boss]?.desert && !h.own ? SS_SOFT[ssAct(e)?.st] : null; if (k) { h.dmg = Math.round(h.dmg * k); notes.push(k > 1.3 ? 'ITS BELLY: +50%' : 'SOFT: +25%'); }
}
const ssHurts = (e, how, what, note) => cbHit(e, { what, dmg: e.max * SS_HURT[how], tier: 'heavy', el: 'gold', src: [e.x, e.y + 6], note, own: true });           // what it does to itself

// ---- what is red on the floor
const ssRed = M => { M.red = SS_RED; return M; };
const ssDisc = (x, y, r) => ssRed(avMark([x - r, y - r * SS_FLAT, x + r, y + r * SS_FLAT], (px, py) => ssFar(x, y, px, py) <= r, (px, py, k) => ssFar(x, y, px, py) >= r * (1 - k)));
const ssFan = (x, y, r, deg, half) => ssRed(avMark([x - r, y - r * SS_FLAT, x + r, y + r * SS_FLAT], (px, py) => { const d = ssFar(x, y, px, py); return d <= r && (d <= 9 || Math.abs(angDiff(Math.atan2((py - y) / SS_FLAT, px - x) * 180 / Math.PI, deg)) <= half); }, (px, py, k) => ssFar(x, y, px, py) <= r * k));
function ssPath(x, y, gx, gy, r) {                     // from there to there, so far to either side
  const dx = gx - x, dy = (gy - y) / SS_FLAT, len = Math.hypot(dx, dy) || 1, on = (px, py) => ((px - x) * dx + (py - y) / SS_FLAT * dy) / len, off = (px, py) => Math.abs((px - x) * dy - (py - y) / SS_FLAT * dx) / len;
  return ssRed(avMark([Math.min(x, gx) - r, Math.min(y, gy) - r, Math.max(x, gx) + r, Math.max(y, gy) + r], (px, py) => { const s = on(px, py); return s >= 0 && s <= len && off(px, py) <= r; }, (px, py, k) => on(px, py) <= len * k));
}

// ---- how it goes on
function ssStart(e, A) {
  const K = ssOf(), h = cb.hero, a = e.act = { kind: 'dunes', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true }; if (!K.on) { ssBegins(e, a); return; }
  if (e.phase > 1 && !K.roused) { K.roused = true; K.turn = K.since = 0; K.walked = false; a.A = ssMove('snip'); ssSpreads(e, a); return; }                // with both of them, now
  const turns = SS_TURNS[ssHalf(e)], to = ssFar(h.x, h.y, e.x, e.y); if (to < SS_NEAR && K.since >= 1) { K.since = 0; a.A = ssMove('snip'); ssOpens(e, a); return; }
  a.A = ssMove(turns[K.turn % turns.length]); if (a.A.id === 'sting' && to > SS_CLOSE && !K.walked) { K.walked = true; ssEnter(e, a, 'walks'); return; } ssTurn(e, a);
}
function ssEnter(e, a, st) { a.st = st; a.g0 = cb.g; a.did = false; e.since = cb.g; e.gbLift = 0; e.outside = e.away = SS_BELOW.includes(st); }
function ssRests(e, a, ms) { const K = ssOf(); K.mark = null; K.rays = []; e.outside = e.away = false; a.end = cb.g; a.rest = ms; }
const ssRound = k => { const t = (-2.7 + 5.4 * k) * 180 / Math.PI, [x, y] = uv(t), r = 1 - k * k; return avKept([CB.L + 20, 60, CB.R - 20, 280], SS_SPOT[0] + x * 140 * r, SS_SPOT[1] + y * 50 * r); };                // as it runs round, at the beginning
function ssBegins(e, a) {                              // nobody. But something runs round below the sand
  const K = ssOf(); K.on = true; [e.x, e.y] = ssRound(0); e.aim = 90; ssTurned(e); ssRidge(e.x, e.y, [1, 0]);
  bdAdd({ dunes: 'air', over: true, update: () => ssLives(e), draw: ssLight }); for (const near of [false, true]) bdAdd({ dunes: 'air', sortY: () => e.y + (near ? 0.2 : -0.2), draw: ctx => ssStars(ctx, e, near) });
  avCols().forEach((c, i) => bdAdd({ dunes: 'air', sortY: () => c.y1 + 0.1, draw: ctx => { if ($('ground').value.startsWith('temple')) blit(ctx, SS_PIC.caps, i * 19, 0, 19, 33, Math.round(c.x) - 9, c.y1 - 30); } }));
  ssEnter(e, a, 'hides');
}
function ssTurn(e, a) {
  const K = ssOf(), p = ssHalf(e), move = a.A.id; K.mark = null; K.walked = false; K.since++; K.turn++; ssLooks(e);
  if (move === 'sting') { K.left = SS_STINGS[p]; ssAims(e); ssEnter(e, a, 'lifts'); } else if (move === 'scuttle') { K.left = SS_TIMES[p]; ssBacks(e, a); }
  else if (move === 'lens') ssEnter(e, a, 'aims'); else { K.left = move === 'dive' ? SS_DIVES[p] : 0; ssEnter(e, a, 'dives'); }
}
function ssStep(e, step) {                             // one step of a move; at its end it rests (gbStep)
  const K = ssOf(), a = e.act, h = cb.hero, p = ssHalf(e), ms = cb.g - a.g0, all = ssLong(e, a.st), k = bdHeld(ms / Math.max(1, all), 0, 1), over = ms >= all, next = st => ssEnter(e, a, st), rest = BOSSES[e.boss].rest[p];
  const between = u => { e.x = Math.round(K.from[0] + (K.goal[0] - K.from[0]) * u); e.y = Math.round(K.from[1] + (K.goal[1] - K.from[1]) * u); };
  switch (a.st) {
    case 'hides': [e.x, e.y] = ssRound(k); ssRidge(e.x, e.y); if (over) ssErupts(e, a, false); break;
    case 'walks': { ssLooks(e); const [dx, dy] = gbWay(e, h), v = SS_WALKS * step; cbClampMove(e, e.x + dx * v, e.y + dy * v, (x, y) => gbShut(e, x, y)); if ((over || ssFar(h.x, h.y, e.x, e.y) < SS_CLOSE - 12) && gbStood(e)) ssTurn(e, a); break; }
    case 'lifts': case 'again': if (k < (a.st === 'lifts' ? 0.3 : 0.12)) ssAims(e); K.mark.fill = k; if (over) { ssTurned(e); K.from = [e.x, e.y]; next('stings'); } break;
    case 'stings': between(bdHeld(ms / 100, 0, 1)); if (!a.did && ms >= SS_STEP) ssStings(e, a); if (over) { if (--K.left > 0) { ssAims(e); next('again'); } else ssRests(e, a, rest); } break;
    case 'opens': if (k < 0.35) { const was = e.aim; ssLooks(e); if (e.aim !== was) ssOne(e, 1); } K.mark.fill = k; if (over) { ssTurned(e); K.left = 3; next('snips'); } break;
    case 'snips': if (K.left === 3 && ms >= SS_STEP) ssShuts(e, 1); else if (K.left === 2 && ms >= SS_STEP * 2) { K.left = 1; ssOne(e, -1); } else if (K.left === 1) { K.mark.fill = bdHeld((ms - SS_STEP * 2) / (SS_STEP * 7), 0, 1); if (ms >= SS_STEP * 9) ssShuts(e, -1); }
      if (over) { if (p) ssSpreads(e, a); else ssRests(e, a, rest); } break;
    case 'spreads': if (k < 0.25) { const was = e.aim; ssLooks(e); if (e.aim !== was) ssBoth(e); } K.mark.fill = k; if (over) { ssTurned(e); next('claps'); } break;
    case 'claps': if (!a.did && ms >= SS_STEP) { const A = ssMove('snip'); a.did = true; K.mark.landed = cb.g; cb.shake = { from: cb.real, ms: 340, amp: 6 }; const [x, y] = ssAhead(e, 46); ssGust(e, 'clap', glDir(e.aim)); ssSays(x, y - 50, 'CLACK!'); ssHarms('clap', 'CLACK', A.clap, K.mark.holds, e.x, e.y); } if (over) ssRests(e, a, rest); break;
    case 'backs': { ssLooks(e); const d = ssGoes(e, K.goal, SS_BACKS * step); ssDust(e, 110); if (d < 1 || over) ssScrabbles(e, a); break; }
    case 'scrabbles': case 'wheels': if (k < 0.25) ssLane(e); K.mark.fill = k; ssDust(e, 110); if (over) { K.mark = null; ssTurned(e); next('runs'); } break;
    case 'runs': { const d = ssGoes(e, K.goal, SS_RUNS * step); ssDust(e, 90); ssFlies(e, a); ssBumps(e, a); if (ssHolds(e.x, e.y)) ssSlips(e, a); else if (d <= SS_BRAKES) { K.from = [e.x, e.y]; for (let i = -1; i < 2; i++) ssPuff(e.x + K.way[0] * 40 + i * 14, e.y + K.way[1] * 24 + (i ? 0 : 5), 2); next('skids'); } break; }
    case 'skids': between(1 - (1 - k) * (1 - k)); ssBumps(e, a); if (k < 0.7 && ssHolds(e.x, e.y)) ssSlips(e, a); else if (over) { if (--K.left > 0) ssAbout(e, a); else ssRests(e, a, rest); } break;
    case 'slips': { if (cb.g - K.turned >= SS_STEP) { K.turned = cb.g; e.aim = (e.aim + K.spins * 45 + 360) % 360; ssTurned(e); } const d = ssGoes(e, K.goal, SS_SLIDES * step); ssCracks(e); ssBumps(e, a); if (d < 1) { if (!K.post && ssHolds(e.x, e.y)) ssOnward(e, 60); else ssCrashes(e, a); } break; }              // (here is more of it)
    case 'tumbles': between(k); if (over) { ssPuff(e.x - 20, e.y + 4, 2); ssPuff(e.x + 20, e.y + 4, 2); cb.shake = { from: cb.real, ms: 160, amp: 2 }; ssShatters(); next('dazed'); } break;
    case 'dazed': if (over) next('rights'); break;
    case 'rights': if (over) ssRests(e, a, 260); break;
    case 'dives': if (!a.did && ms >= SS_STEP * 3) { a.did = true; ssBurst(...ssAhead(e, 20)); ssHole(...ssAhead(e, 18)); cb.shake = { from: cb.real, ms: 200, amp: 2 }; } if (over) { ssRidge(e.x, e.y, [h.x - e.x, (h.y - e.y) / SS_FLAT]); next('digs'); } break;
    case 'digs': { const deep = a.A.id === 'hourglass', to = deep ? SS_MIDDLE : [h.x, h.y], d = ssGoes(e, to, (deep ? 0.15 : SS_DIGS[p]) * step); ssRidge(e.x, e.y); if (d >= 6 && !over) break; if (deep) ssDigsIn(e, a); else { [e.x, e.y] = avKept([CB.L + 16, 52, CB.R - 16, 292], ...to).map(Math.round); K.mark = ssDisc(e.x, e.y, SS_BURST); next('comes'); } break; }
    case 'comes': K.mark.fill = k; if (over) { if (ssHolds(e.x, e.y)) ssBonk(e, a); else ssErupts(e, a, true); } break;
    case 'erupts': case 'frees': case 'turns': between(bdHeld((ms - 166) / 166, 0, 1)); if (!a.did && ms >= SS_STEP * 4) { a.did = true; cb.shake = { from: cb.real, ms: 160, amp: 2 }; ssPuff(e.x - 26, e.y + 6, 2); ssPuff(e.x + 26, e.y + 6, 2); }
      if (over) { if (a.st === 'turns') next('spent'); else if (a.st === 'erupts' && K.left > 0) { ssLooks(e); next('dives'); } else ssRests(e, a, rest); } break;
    case 'stuck': if (over) { K.from = [e.x, e.y]; K.goal = ssStand(e.x, e.y); ssBurst(e.x, e.y); ssBreaks(K.pane); next('frees'); } break;
    case 'aims': if (k < 0.5) ssLooks(e); if (over) { ssTurned(e); K.rays = ssFocus(e, SS_SPOTS[p]); next('burns'); } break;
    case 'burns': ssBurning(e, a, ms, step); if (over && a.st === 'burns') { K.rays = []; next('spent'); } break;
    case 'spent': if (over) ssRests(e, a, 260); break;
    case 'draws': if (a.flung < SS_GOBS[0] && ms >= SS_GOBS[1] + SS_GOBS[2] * a.flung) ssFlings(e, a); ssRunsDown(e, step); if (over) ssTurnsIt(e, a); break;
  }
}
function ssPose(e, a, t = cb.g) {                      // which of its drawings is up: [action, drawing]
  const [, , act, seen] = SS_OWN[a.st], ms = Math.max(0, t - a.g0); if (!seen) { const [, n, d] = BOSSES[e.boss].anims[act], f = Math.floor(ms * (act === 'walk' || act === 'run' ? SS_QUICK : 1) / d) % n; return [act, a.st === 'backs' ? n - 1 - f : f]; }
  return [act, seen[Math.min(seen.length - 1, Math.floor(ms / ssLong(e, a.st) * seen.length))]];
}
function ssLives(e) {                                  // whatever it does: what one treads on, and what burns
  const K = ssOf(), h = cb.hero, st = ssAct(e)?.st; if (!h.held && !ssAloft(h)) bkTreads(h, 9, 3, 1, K.sand); if (['walks', 'backs', 'runs'].includes(st)) bkTreads(e, 7, 23, 2, K.sand);
  if (!e.dead && !ssAloft(h) && cb.g >= K.burnt && ssBurns(h.x, h.y)) { const q = ssBurns(h.x, h.y), A = ssMove('sting'); if (ssHarms('burn', 'Hot glass', A.burn, (x, y) => !!ssBurns(x, y), q.x, q.y)) K.burnt = cb.g + 550; }
}

// ---- Sting: it strikes over its head at him, and there is a sheet of glass
function ssAims(e) {                                   // it leaps so that its sting comes down right on him, or as near to him as it gets
  const K = ssOf(), h = cb.hero; ssLooks(e); const [ox, oy] = ssToward(e.aim).map(v => v * SS_STING), [lx, ly] = avKept(SS_POOL, h.x, h.y), [tx, ty] = ssStand(lx - ox, ly - oy, SS_EDGE), d = Math.hypot(tx - e.x, ty - e.y) || 1, k = Math.min(1, SS_LUNGE / d);
  K.goal = [Math.round(e.x + (tx - e.x) * k), Math.round(e.y + (ty - e.y) * k)]; const at = [K.goal[0] + ox, K.goal[1] + oy]; if (!K.mark || K.mark.landed !== null || Math.hypot(at[0] - K.at[0], at[1] - K.at[1]) >= 2) { const fill = K.mark?.landed === null ? K.mark.fill : 0; K.at = at; K.mark = ssDisc(...at, SS_STUNG); K.mark.fill = fill; }
}
function ssStings(e, a) {
  const K = ssOf(), A = ssMove('sting'), [x, y] = K.at; a.did = true; [e.x, e.y] = K.goal; K.mark.landed = cb.g; ssOnce('melt', 208, 168, 104, 118, 8, 0, 66, x, y + 1); const q = ssLies(x, y); q.over = ssLies(x, y, 0, 1); cb.shake = { from: cb.real, ms: 300, amp: 5 }; ssHarms('sting', A.name, A.dmg, K.mark.holds, x, y);
}                                                     // (all that was red melts, to a lake; and when the wind has covered that, there is a sheet in its middle still)

// ---- Snip, Snap: its right one first, and then the left. Later both at once
function ssOpens(e, a) { ssLooks(e); ssOne(e, 1); ssEnter(e, a, 'opens'); }
function ssSpreads(e, a) { ssLooks(e); ssBoth(e); ssEnter(e, a, 'spreads'); }
const ssOne = (e, side) => { ssOf().mark = ssFan(e.x, e.y, SS_SNIPS, e.aim + side * SS_SIDE, SS_HALF[0]); }, ssBoth = e => { ssOf().mark = ssFan(e.x, e.y, SS_CLAPS, e.aim, SS_HALF[1]); };
function ssShuts(e, side) {
  const K = ssOf(), A = ssMove('snip'), [x, y] = ssAhead(e, 46), what = side > 0 ? 'SNIP' : 'SNAP'; K.left--; K.mark.landed = cb.g; cb.shake = { from: cb.real, ms: 180, amp: 3 }; ssGust(e, 'gust', glDir(e.aim) * 2 + (side > 0 ? 0 : 1)); ssSays(x, y - 46, what + '!'); ssHarms('snip', what, A.dmg, K.mark.holds, e.x, e.y);
}
function ssGust(e, name, row) {                         // the sand that its pincers throw, as far as they reach
  const g0 = cb.g, [w, h, ax, ay] = name === 'clap' ? [340, 196, 170, 104] : [300, 176, 150, 94], x = Math.round(e.x) - ax, y = Math.round(e.y) - ay; bdAdd({ dunes: 'gust', until: g0 + 6 * 58, floor: ctx => bkOnSnow(ctx, SS_PIC[name], Math.floor((cb.g - g0) / 58) * w, row * h, w, h, x, y) });
}

// ---- Scuttle: it runs him down, and stops in time, and turns about. Unless there is glass in its way
function ssBacks(e, a) {                               // its run-up: backwards, with its face to him, to where its way through him is long, and as it stands now there is no glass in it. (That is for him to see to)
  const K = ssOf(), h = cb.hero; let best = -1e9; K.goal = [e.x, e.y];
  for (let i = 0; i < 25; i++) {
    const [ux, uy] = i < 24 ? uv(i * 15) : [0, 0], [x, y] = ssStand(e.x + ux * 84, e.y + uy * 60), d = Math.hypot(h.x - x, h.y - y), way = bdUnit(h.x - x, h.y - y), end = ssUntil(x, y, way, d + SS_PAST), long = Math.hypot(end[0] - x, end[1] - y); let clear = 90;
    for (let n = 0; n < long; n += 10) if (ssHolds(x + way[0] * n, y + way[1] * n)) clear = 0; const worth = Math.min(240, long) + clear - 0.25 * Math.hypot(x - e.x, y - e.y) - 2 * Math.max(0, 90 - d); if (worth > best) { best = worth; K.goal = [x, y]; }
  }
  K.way = bdUnit(K.goal[0] - e.x, K.goal[1] - e.y); ssEnter(e, a, 'backs');
}
function ssAbout(e, a) {                               // there he is: about it turns, and at him again, from where it stands; if there is room for it, and no glass
  const K = ssOf(); K.saw = K.mark = null; ssLane(e); const long = Math.hypot(K.goal[0] - e.x, K.goal[1] - e.y); let clear = long >= SS_LEAST; for (let n = 0; n < long; n += 10) if (ssHolds(e.x + K.way[0] * n, e.y + K.way[1] * n)) clear = false;
  if (clear) { ssTurned(e); ssEnter(e, a, 'wheels'); } else { K.mark = null; ssBacks(e, a); }
}
function ssFlies(e, a) {                               // to both sides of it the sand flies up, along its whole lane
  const K = ssOf(); if (a.thrown && Math.hypot(e.x - a.thrown[0], e.y - a.thrown[1]) < 26) return; a.thrown = [e.x, e.y]; const [ux, uy] = bdUnit(K.way[0], K.way[1] / SS_FLAT);
  for (const side of [-1, 1]) { const x = e.x - uy * side * 32, y = e.y + ux * side * 32 * SS_FLAT; if (avIn(SS_FIELD, x, y) && !ssHolds(x, y)) ssBurst(x, y); }
}
function ssScrabbles(e, a) {
  const K = ssOf(); K.saw = K.mark = null; ssLane(e); if (Math.hypot(K.goal[0] - e.x, K.goal[1] - e.y) >= SS_LEAST) { ssEnter(e, a, 'scrabbles'); return; } K.mark = null; a.A = ssMove('dive'); K.left = 1; ssEnter(e, a, 'dives');              // (he has gone where there is no room for it)
}
const ssClaws = () => [ssOf().way[0] * SS_HOLD, ssOf().way[1] * 0.7 * SS_HOLD];
function ssLane(e) {                                   // through him, and a bit further; but never into a wall, or a column
  const K = ssOf(), h = cb.hero; if (K.mark && K.saw && Math.hypot(h.x - K.saw[0], h.y - K.saw[1]) < 2) return; const dx = h.x - e.x, dy = h.y - e.y, fill = K.saw && K.mark ? K.mark.fill : 0; K.saw = [h.x, h.y]; K.way = dx || dy ? bdUnit(dx, dy) : [0, 1]; e.aim = ssSees(...K.way);
  K.goal = ssUntil(e.x, e.y, K.way, Math.hypot(dx, dy) + SS_PAST); const [cx, cy] = ssClaws(); K.mark = ssPath(e.x, e.y, K.goal[0] + cx, K.goal[1] + cy, SS_LANE); K.mark.fill = fill;
}
function ssUntil(x, y, [ux, uy], most) {               // so far it comes from there
  for (let i = 0; i < Math.floor(most / 2); i++) { const nx = x + ux * 2, ny = y + uy * 2; if (!avIn(SS_TRACK, nx, ny) && (avIn(SS_TRACK, x, y) || i > 20) || !avFree(nx, ny, 26) && avFree(x, y, 26)) break; x = nx; y = ny; } return [x, y];
}
function ssBumps(e, a) {                               // its body, or what it holds out before it
  const [cx, cy] = a.st === 'slips' ? [0, 0] : ssClaws(), A = ssMove('scuttle'), holds = (x, y) => { const t = cx || cy ? segDist({ x, y }, e, { x: e.x + cx, y: e.y + cy })[1] : 0; return Math.hypot((x - e.x - cx * t) / SS_LANE, (y - e.y - cy * t) / SS_LANE / SS_FLAT) < 1; };
  if (cb.g >= (a.missed ?? 0) && ssHarms('run', A.name, A.dmg, holds, e.x, e.y)) a.missed = cb.g + 600;
}
function ssSlips(e, a) {                               // no hold for eight feet: it goes on and on, and round and round, until something is in its way
  const K = ssOf(); ssCracks(e); cb.shake = { from: cb.real, ms: 200, amp: 2 }; K.spins = Math.random() < 0.5 ? 1 : -1; K.turned = cb.g; ssOnward(e, SS_SKIDS); ssEnter(e, a, 'slips'); cbLog(`${BOSSES[e.boss].name}: glass! No hold for eight feet`);
}
const ssCracks = e => { for (const q of ssOf().glass) if (q.buried === null && ssFar(e.x, e.y, q.x, q.y) < ssWide(q)) q.cracked = true; };
function ssShatters() {                                // and whatever it has slid over breaks, one sheet after another: it bears nobody twice
  const K = ssOf(); K.glass.filter(q => q.cracked && q.buried === null).forEach((q, i) => cbAt(cb.g + 80 + 90 * i, () => { if (cb.dunes !== K || !K.glass.includes(q)) return; ssShards(q.x, q.y, q.kind > 1 ? 26 : 8, ssWide(q) * 0.8, 8); K.glass.splice(K.glass.indexOf(q), 1); }));
}
function ssOnward(e, far) { const K = ssOf(); K.goal = ssUntil(e.x, e.y, K.way, far); K.post = Math.hypot(K.goal[0] - e.x, K.goal[1] - e.y) < far - 4; K.mark = ssPath(e.x, e.y, ...K.goal, SS_LANE); K.mark.fill = 1; }
function ssCrashes(e, a) {                             // against a wall, or a column; or its feet catch in the sand again, and over it goes
  const K = ssOf(), [wx, wy] = K.way; K.mark = null; cb.shake = { from: cb.real, ms: 340, amp: K.post ? 5 : 3 }; if (K.post) ssSays(e.x, e.y - 52, 'BONK!'); else ssBurst(e.x + wx * 26, e.y + wy * 16);
  for (let i = 0; i < 5; i++) { const [x, y] = ssToward(72 * i); ssPuff(e.x + wx * 24 + x * 20, e.y + wy * 14 + y * 20, 2 + i % 2); } K.from = [e.x, e.y]; const back = K.post ? -26 : 22; K.goal = ssStand(e.x + wx * back, e.y + wy * back); ssEnter(e, a, 'tumbles'); ssHurts(e, 'crash', 'Over it goes', 'ON ITS BACK: hit its belly');
}

// ---- Sand Dive: it runs below at him, and up under his feet. Unless he stands on glass
function ssErupts(e, a, strikes) {                     // up, and all that lies there with it
  const K = ssOf(), h = cb.hero, A = ssMove('dive'), x = e.x, y = e.y; K.ridge.on = false; K.left--; K.from = [x, y]; K.goal = ssStand(x, y); ssHole(x, y); ssBurst(x, y, true); ssCrown(x, y, 50, 8); ssCovers(x, y, SS_BURIED); cb.shake = { from: cb.real, ms: 360, amp: 6 };
  if (strikes) { K.mark.landed = cb.g; ssHarms('burst', A.name, A.dmg, K.mark.holds, x, y); } else K.mark = null; const dx = h.x - K.goal[0], dy = h.y - K.goal[1]; e.aim = Math.hypot(dx, dy) > 12 ? ssSees(dx, dy) : 90; ssTurned(e); ssEnter(e, a, 'erupts');
}
function ssCrown(x, y, r, n) {                         // and all round it, too
  const from = Math.random() * 45; for (let i = 0; i < n; i++) { const [ux, uy] = ssToward(from + i * 360 / n), at = [x + ux * r, y + uy * r]; if (avIn(SS_FIELD, ...at)) cbAt(cb.g + 60 + i % 3 * 35, () => { if (cb.dunes) ssBurst(...at); }); }
}
function ssBonk(e, a) {                                // glass. Its head is through, and that is all of it. Whoever stood on the pane goes up in the air, and nothing worse
  const K = ssOf(), h = cb.hero, q = ssHolds(e.x, e.y); K.ridge.on = false; K.left = 0; K.mark = null; q.cracked = true; if (q.kind < 2) { e.x = q.x; e.y = q.y + 3; } K.pane = { x: e.x, y: e.y }; ssShards(e.x, e.y, 9, 14, 10); ssSays(e.x, e.y - 62, 'BONK!'); cb.shake = { from: cb.real, ms: 380, amp: 6 };
  e.aim = [0, 1, 2, 3, 4, 3, 2, 1][glDir(e.aim)] * 45; ssTurned(e);                                          // (with its face to us)
  if (ssFar(h.x, h.y, e.x, e.y) < 44) { const near = Math.hypot(h.x - e.x, h.y - e.y) < 5, ang = near ? (e.x < 120 ? 22 : 158) : angTo(e, h); h.knock = { ang, v: 66, ms: 480, until: cb.g + 480 }; h.toss = { g0: cb.g, ms: 480, hgt: 26 }; h.inv = Math.max(h.inv, cb.g + 680); }
  ssEnter(e, a, 'stuck'); ssHurts(e, 'bonk', 'BONK', 'against the pane from below: STUCK');
}

// ---- The Burning Glass: the sun, through its tail, in two spots, and later in three. They follow him, and each leaves a ribbon of glass
function ssFocus(e, n) {                               // one goes after him, one to where he will be, and one comes from the other side
  const h = cb.hero, first = ssFirst(e), deg = Math.atan2((first[1] - h.y) / SS_FLAT, first[0] - h.x) * 180 / Math.PI, side = Math.random() < 0.5 ? 1 : -1;
  return Array.from({ length: n }, (_, i) => { const [ux, uy] = ssToward(deg + [0, 115, -115][i] * side), at = avKept(SS_LIT, ...(i ? [h.x + ux * 104, h.y + uy * 104] : first)); return { at, laid: null, after: i }; });
}
function ssFirst(e) {                                  // where it begins to burn: between them, or, with him close by, out beyond him. So it has to be led under its own belly, round it
  const h = cb.hero, dx = h.x - e.x, dy = h.y - e.y; if (ssFar(h.x, h.y, e.x, e.y) > 80) { const k = Math.min(0.58, 100 / Math.hypot(dx, dy)); return [h.x - dx * k, h.y - dy * k]; } let best = [h.x, h.y]; const deg = Math.atan2(dy / SS_FLAT, dx) * 180 / Math.PI;
  for (const turn of [0, 40, -40, 80, -80]) { const [x, y] = ssToward(deg + turn), q = avKept(SS_FIELD, h.x + x * 62, h.y + y * 62); if (ssFar(...q, h.x, h.y) > ssFar(...best, h.x, h.y) + 8) best = q; } return best;
}
function ssBurning(e, a, ms, step) {
  const K = ssOf(), h = cb.hero, A = ssMove('lens'), [tx, ty] = SS_TIP[e.view ?? 2]; K.tip = [e.x + tx, e.y + ty];
  for (const R of K.rays) {
    const [gx, gy] = R.after === 1 ? bdAhead(h, 900) : R.after === 2 && ssFar(...R.at, h.x, h.y) > 90 ? [h.x * 1.5 - K.rays[0].at[0] * 0.5, h.y * 1.5 - K.rays[0].at[1] * 0.5] : [h.x, h.y], at = { x: R.at[0], y: R.at[1] }; ssGoes(at, avKept(SS_LIT, gx, gy), SS_FOLLOWS[ssHalf(e)] * step);
    for (const o of K.rays) if (o !== R && o.after < R.after && ssFar(...o.at, at.x, at.y) < SS_APART) { const [ux, uy] = bdUnit(at.x - o.at[0] || 0.1, (at.y - o.at[1]) / SS_FLAT); ssGoes(at, [o.at[0] + ux * SS_APART, o.at[1] + uy * SS_APART * SS_FLAT], SS_FOLLOWS[0] * 1.8 * step); }          // (never two of them in one place: it has to give way faster than it comes)
    R.at = avKept(SS_LIT, at.x, at.y); if (!R.laid || Math.hypot(R.at[0] - R.laid[0], (R.at[1] - R.laid[1]) / SS_FLAT) >= SS_BEAD) { R.laid = R.at; ssLies(...R.at, 0, 2); }
    if (cb.g >= (a.missed ?? 0) && ssHarms('ray', A.name, A.dmg, (x, y) => ssFar(x, y, ...R.at) < SS_BURNT, ...R.at)) a.missed = cb.g + 550;
  }
  if (ms > 1100 && K.rays.some(R => Math.hypot((R.at[0] - e.x) / 54, (R.at[1] - e.y) / 26) < 1)) { K.rays = []; ssPuff(e.x, e.y + 8, 3); ssEnter(e, a, 'spent'); ssHurts(e, 'ray', 'The burning glass', 'under its own belly'); }
}

// ---- The Hourglass: all of the sand runs down to it, and he with it; on a sheet of glass he comes slower, as on a raft. Then the glass is turned
function ssDigsIn(e, a) {
  const K = ssOf(); K.ridge.on = false; [e.x, e.y] = SS_MIDDLE; ssLooks(e); ssTurned(e); K.pit = { born: cb.g, ended: null, grains: Array.from({ length: 190 }, (_, i) => [Math.random() * 360, 14 + Math.random() * (SS_PIT[1] - 14), 0.8 + Math.random() * 0.45, i % 3]) }; ssBurst(e.x, e.y); cb.shake = { from: cb.real, ms: 500, amp: 3 }; a.flung = 0; K.mark = ssDisc(e.x, e.y, SS_SNAPS); K.mark.fill = 1; ssEnter(e, a, 'draws');
}
function ssFlings(e, a) {                              // its tail is out of the sand still, and full of molten glass: at him, and at where he runs to, in turn
  const h = cb.hero, [hx, hy] = a.flung % 2 ? bdAhead(h, 700) : [h.x, h.y], [tx, ty] = SS_TIP[e.view ?? 2]; a.flung++; ssGob(e.x + tx * 0.6, e.y, -ty * 0.7, ...avKept([CB.L + 18, 48, CB.R - 18, 283], hx, hy).map(Math.round), SS_GOBS[3]);
}
function ssGob(x0, y0, high, x, y, flies) {            // a gob of it: up, over, and down on its ring; and where it lies there is a sheet, a raft for whoever waits till it is cold
  const g0 = cb.g, ring = ssDisc(x, y, SS_GOB), o = { dunes: 'gob', x: x0, y: y0, ring, done: false, until: g0 + flies + 70 }; let up = high;
  o.update = () => {
    const k = bdHeld((cb.g - g0) / flies, 0, 1); o.x = x0 + (x - x0) * k; o.y = y0 + (y - y0) * k; up = high * (1 - k) + 200 * k * (1 - k); ring.fill = k; if (k < 1 || o.done) return;
    o.done = true; ring.landed = cb.g; ssOnce('splash', 96, 88, 48, 64, 7, 0, 66, x, y + 1); ssLies(x, y); cb.shake = { from: cb.real, ms: 160, amp: 2 }; if (!cb.hero.held) ssHarms('gob', 'Molten glass', ssMove('hourglass').gob, ring.holds, x, y);
  };
  o.sortY = () => o.y; o.draw = ctx => { if (o.done) return; groundShadow(ctx, o.x, o.y, 8, 3); blit(ctx, SS_PIC.gob, Math.floor((cb.g - g0) / 66) % 4 * 28, 0, 28, 28, Math.round(o.x) - 14, Math.round(o.y - up) - 14); }; return bdAdd(o);
}
const ssOpen = P => !P ? 0 : P.ended === null ? bdHeld((cb.g - P.born) / 500, 0, 1) : bdHeld(1 - (cb.g - P.ended) / 250, 0, 1);
function ssPull(x, y, [near, far]) {                   // so fast it takes along who stands there: down, and round
  const dx = SS_MIDDLE[0] - x, dy = (SS_MIDDLE[1] - y) / SS_FLAT, d = Math.hypot(dx, dy); if (d < 2) return [0, 0]; const ux = dx / d, uy = dy / d, v = (near + (far - near) * Math.min(1, d / SS_PIT[0])) * ssOpen(ssOf().pit); return [(ux - 0.4 * uy) * v, (uy + 0.4 * ux) * v * SS_FLAT];
}
function ssRunsDown(e, step) {
  const K = ssOf(), h = cb.hero, A = ssMove('hourglass'); ssLooks(e);
  for (const q of [...K.glass]) { const [vx, vy] = ssPull(q.x, q.y, SS_FLOATS); q.x += vx * step; q.y += vy * step; if (ssFar(q.x, q.y, ...SS_MIDDLE) < ssWide(q) - 4) { ssShards(q.x, q.y, q.kind > 1 ? 26 : 9, ssWide(q) * 0.8, 6); K.glass.splice(K.glass.indexOf(q), 1); } }               // what comes to the middle is crushed there
  if (ssAloft(h) || h.held || h.knock && cb.g < h.knock.until) return; if (cb.g >= h.inv && ssFar(h.x, h.y, e.x, e.y) < SS_SNAPS && ssHarms('snap', 'SNAP', A.snap, (x, y) => ssFar(x, y, e.x, e.y) < SS_SNAPS, e.x, e.y)) { ssSays(e.x, e.y - 54, 'SNAP!'); return; }
  const raft = ssHolds(h.x, h.y, 2), [vx, vy] = raft ? ssPull(raft.x, raft.y, SS_FLOATS) : ssPull(h.x, h.y, SS_DRAWS); cbClampMove(h, h.x + vx * step, h.y + vy * step, (x, y) => blocked(x, y, 4));
}
function ssTurnsIt(e, a) {                             // it has all run down. So the glass is turned
  const K = ssOf(), [x, y] = SS_MIDDLE; K.pit.ended = cb.g; K.mark = null; K.from = K.goal = SS_MIDDLE; ssHole(x, y); ssBurst(x, y, true); ssCrown(x, y, 50, 8); cb.shake = { from: cb.real, ms: 460, amp: 5 }; ssEnter(e, a, 'turns'); for (const late of [0, SS_AFTER]) ssWave(x, y, late);
}
function ssWave(x, y, late) {                          // one ring, and buries what lies there. Whoever stands on glass has it run through below him; and the next one finds no glass there any more
  const K = ssOf(), o = { dunes: 'wave', x, y, born: cb.g + late, met: false, wide: () => SS_WAVE[0] + SS_WAVE[1] * (cb.g - o.born) / SS_STEP }, A = ssMove('hourglass'); K.waves.push(o); o.goes = () => { o.until = cb.g; K.waves = K.waves.filter(w => w !== o); };
  o.update = () => {
    if (cb.g < o.born) return; if (!o.out) { o.out = true; if (late) { ssBurst(x, y, true); cb.shake = { from: cb.real, ms: 320, amp: 4 }; } } const r = o.wide(), h = cb.hero, last = cb.g - o.born >= SS_WAVE[2] * SS_STEP;               // (at last it is in the corners, too)
    if (!o.met && !ssAloft(h) && (last || ssFar(h.x, h.y, x, y) < r + SS_WAVE[3])) { o.met = true; if (ssHolds(h.x, h.y, 2)) cbLog(`${A.name.padEnd(15)}  runs through below the glass`); else ssHarms('wave', A.name, A.dmg, (px, py) => Math.abs(ssFar(px, py, x, y) - r) < 40, x, y); }
    if (last) { ssCovers(x, y, 999); o.goes(); return; } ssCovers(x, y, r - 40); K.sand.clears((px, py) => ssFar(x, y, px, py) < r - 10);
  }; bdAdd(Object.assign(o, { sortY: () => -1, draw() {} }));
}

// ---- glass
const ssWide = q => q.kind < 2 ? 26 : 69;
const ssShown = q => cb.g < q.born ? -1 : q.buried !== null ? 7 + Math.floor((cb.g - q.buried) / SS_BURIES) : q.cracked ? 6 : Math.min(5, Math.floor((cb.g - q.born) / SS_COOLS));             // (not yet there: -1); it glows and cools (0 to 4), it is cold (5), cracked (6), and the sand comes over it (7 to 9)
function ssLies(x, y, late = 0, how = 0) {              // a sheet (how: 0), a lake (1), or a piece of a ribbon (2); only every other one of those glints, or it is a rope
  const K = ssOf(), q = { x: Math.round(x), y: Math.round(y), kind: how === 1 ? 2 : Math.floor(Math.random() * 2), born: cb.g + late, lasts: SS_LASTS[how], cracked: false, buried: null, glints: how < 2 || ++K.beads % 2 === 0 }; K.glass.push(q); const whole = K.glass.filter(o => o.buried === null); if (whole.length > SS_MOST) whole[0].buried = cb.g; return q;
}
function ssHolds(x, y, more = 0) { const G = cb.dunes.glass; for (let i = G.length - 1; i >= 0; i--) { const q = G[i]; if (q.buried === null && ssFar(x, y, q.x, q.y) < ssWide(q) + more && ssShown(q) >= 5) return q; } return null; }                 // the cold piece that is there; it bears whoever stands on it
const ssBurns = (x, y) => cb.dunes.glass.find(q => q.buried === null && ssFar(x, y, q.x, q.y) < ssWide(q) - 3 && ssShown(q) >= 0 && ssShown(q) < 5);
const ssCovers = (x, y, wide) => { for (const q of cb.dunes.glass) if (q.buried === null && ssFar(x, y, q.x, q.y) < wide) q.buried = cb.g; };
function ssBreaks(at) { const K = ssOf(); for (const q of [...K.glass]) if (q.buried === null && ssFar(at.x, at.y, q.x, q.y) < ssWide(q) + 16) { ssShards(q.x, q.y, q.kind > 1 ? 26 : 9, ssWide(q) * 0.8, 6); K.glass.splice(K.glass.indexOf(q), 1); } cb.shake = { from: cb.real, ms: 220, amp: 3 }; }
const ssSheet = (p, q, n) => {                          // one of its layers: its rim, its inside within the bevel, what shines on it, all of its inside with the bevel (a lake never over the horizon)
  const f = ssShown(q), x = Math.round(q.x), y = Math.round(q.y); if (q.kind < 2) return p.drawImage(img(SS_PIC.glass), f * 72, (q.kind * 4 + n) * 48, 72, 48, x - 36, y - 24, 72, 48);
  const cut = Math.max(0, 90 - y); p.drawImage(img(SS_PIC.lake), f * 168, n * 104 + cut, 168, 104 - cut, x - 84, y - 52 + cut, 168, 104 - cut);
};
function ssPanes(ctx) {                                // its rims first, then all bevels, then all insides, then what shines on it: so pieces that lie over one another are one. And what is below it is seen through it, and only there; what still glows lies over all that
  const K = cb.dunes, W = STAGE.W, H = CB.H; if (!ready(img(SS_PIC.glass)) || !ready(img(SS_PIC.lake))) return; for (const q of [...K.glass]) { if (q.buried === null && cb.g - q.born > q.lasts) q.buried = cb.g; if (ssShown(q) > 9) K.glass.splice(K.glass.indexOf(q), 1); }
  K.layers ??= [0, 1, 2].map(() => Object.assign(document.createElement('canvas'), { width: W, height: H }).getContext('2d')); K.layers.forEach(p => p.setTransform(1, 0, 0, 1, -STAGE.X, 0)); const now = K.glass.map(q => `${ssShown(q)},${Math.round(q.x)},${Math.round(q.y)}`).join();
  if (now !== K.seen) {
    K.seen = now; K.layers.forEach(p => p.clearRect(STAGE.X, 0, W, H)); const [rims, insides, shine] = K.layers, all = K.glass.filter(q => ssShown(q) >= 0 && !(q.over?.buried === null && K.glass.includes(q.over))), cold = all.filter(q => ssShown(q) > 4), hot = all.filter(q => ssShown(q) < 5);         // (what lies under a lake isn't seen till that has gone)
    cold.forEach(q => ssSheet(rims, q, 0)); cold.forEach(q => ssSheet(insides, q, 3)); cold.forEach(q => ssSheet(insides, q, 1)); cold.forEach(q => { if (q.glints) ssSheet(shine, q, 2); }); hot.forEach(q => ssSheet(shine, q, 0)); hot.forEach(q => ssSheet(shine, q, 1));
  }
  if (!K.glass.length) return; const [rims, insides, shine] = K.layers.map(p => p.canvas), R = K.ridge; ctx.drawImage(rims, STAGE.X, 0);
  if (R.on) { const p = glPad('dunes', W, H); p.drawImage(insides, 0, 0); p.globalCompositeOperation = 'source-atop'; p.setTransform(1, 0, 0, 1, -STAGE.X, 0); blit(p, SS_PIC.shade, Math.floor(cb.g / 66) % 4 * 176, ssRow(R) * 136, 176, 136, Math.round(R.x) - 88, Math.round(R.y) + 8 - 92); ctx.drawImage(p.canvas, STAGE.X, 0); } else ctx.drawImage(insides, STAGE.X, 0); ctx.drawImage(shine, STAGE.X, 0);
}

// ---- it runs below: a ridge of sand, its sting sticks out like a shark's fin, and behind it the sand falls in again
const ssRow = R => glDir(Math.atan2(R.way[1], R.way[0]) * 180 / Math.PI);
function ssRidge(x, y, way) {
  const R = ssOf().ridge; if (way) Object.assign(R, { on: true, way, last: [x, y] }); else if (Math.hypot(x - R.x, y - R.y) > 0.05) R.way = [x - R.x, (y - R.y) / SS_FLAT]; R.x = x; R.y = y;
  if (Math.hypot(x - R.last[0], y - R.last[1]) > 13) { R.last = [x, y]; if (!ssHolds(x, y)) { const [ux, uy] = bdUnit(...R.way); ssPuff(x - ux * 16 + Math.random() * 12 - 6, y - uy * 8, Math.floor(Math.random() * 2), true); } }
}

// ---- drawing
const SS_GRAINS = ['#cda792', '#e3c4a7', '#a17775'], SS_WISPS = ['#d4ae98', '#e3c4a7'], SS_LIGHT = ['#fffce8', '#ffe89e', '#ffb84e'];
function ssFloor(ctx) {                                // over the floor, under everyone: the sand, where it went in, the funnel, the ridge, the glass, the burning spot, the wave, the wind, and what is red
  const K = cb.dunes; if (!K?.on) return; const sand = K.sand.seen(); cbPic(ctx, SS_PIC.desert); if (sand) ctx.drawImage(sand, CB.L, 0); for (const o of cb.objs) if (o.dunes === 'hole' && o.until > cb.g) o.floor(ctx); ssFunnel(ctx, K.pit);
  const R = K.ridge; if (R.on) blit(ctx, SS_PIC.ridge, Math.floor(cb.g / 66) % 4 * 104, ssRow(R) * 80, 104, 80, Math.round(R.x) - 52, Math.round(R.y) - 46); ssPanes(ctx); K.rays.forEach((q, i) => bkOnSnow(ctx, SS_PIC.spot, (Math.floor(cb.g / 66) + i) % 4 * 104, 0, 104, 64, Math.round(q.at[0]) - 52, Math.round(q.at[1]) - 34));
  for (const W of K.waves) if (cb.g >= W.born) { const f = Math.min(SS_WAVE[2] - 1, Math.floor((cb.g - W.born) / SS_STEP)); blit(ctx, SS_PIC.wave, f % 6 * 640, Math.floor(f / 6) * 271, 640, 271, W.x - 320, W.y - 137); }
  for (let i = 0; i < 16; i++) {                       // wisps of sand, low over the floor
    const way = hash01(i) * 470 + cb.g * (0.046 + 0.042 * hash01(i + 9)), n = Math.floor(way / 470), x = Math.round(CB.R + 30 - way % 470), y = Math.round(48 + 250 * hash01(i * 7 + n) + 4 * Math.sin(cb.g * 0.0016 + i)); ctx.fillStyle = SS_WISPS[i % 2]; ctx.fillRect(x, y, 7, 1); ctx.fillRect(x + 9, y + 1, 4, 1); ctx.fillRect(x + 15, y, 2, 1);
  } for (const o of cb.objs) if (o.dunes === 'gust' && o.until > cb.g) o.floor(ctx); K.mark?.draw(ctx); for (const o of cb.objs) if (o.dunes === 'gob') o.ring.draw(ctx);
}
function ssFunnel(ctx, P) {                            // all the sand runs round and down to the middle: short streaks, along the way it runs
  const k = ssOpen(P), [mx, my] = SS_MIDDLE; if (k <= 0) return; const f = k < 1 ? Math.floor(k * 2.99) : 3 + Math.floor(cb.g / 83) % 6, step = Math.min(50, cb.g - (P.at ?? cb.g)) / 1000; P.at = cb.g; blit(ctx, SS_PIC.pit, f % 3 * 208, Math.floor(f / 3) * 116, 208, 116, mx - 104, my - 56);
  for (const q of P.grains) {
    const v = (54 + 2600 / (q[1] + 12)) * q[2]; q[0] += v * 0.62 / Math.max(12, q[1]) * step * 57.3; q[1] -= v * step; if (q[1] < 12) { q[1] = 105 + Math.random() * (SS_PIT[1] - 105); q[0] = Math.random() * 360; } if (q[1] > SS_PIT[1] * k) continue; ctx.fillStyle = SS_GRAINS[q[3]];
    for (let i = 0; i < 3; i++) { const [ux, uy] = ssToward(q[0] - i * 137.5 / Math.max(14, q[1])), r = q[1] + i * 1.8, x = Math.round(mx + ux * r), y = Math.round(my + uy * r); if (x > CB.L + 2 && x < CB.R - 2 && y > 38 && y < 303) ctx.fillRect(x, y, 1, 1); }
  }
}
function ssLight(ctx) {                                // lines of light, in whole pixels: a thin one from the sun, and from its tail to each of the spots one that opens to the ground. They shimmer
  const K = cb.dunes; if (!K?.rays.length) return; const beat = Math.floor(cb.g / 66);
  for (const [[ax, ay], [bx, by], thin] of [[SS_SUN, K.tip, true], ...K.rays.map(q => [K.tip, q.at, false])]) {
    const dx = bx - ax, dy = by - ay, n = Math.floor(Math.max(Math.abs(dx), Math.abs(dy))), flat = Math.abs(dx) > Math.abs(dy);
    for (let i = 0; i < n; i++) {
      const x = Math.round(ax + dx * i / n), y = Math.round(ay + dy * i / n), at = (tone, from, long) => { ctx.fillStyle = SS_LIGHT[tone]; if (flat) ctx.fillRect(x, y + from, 1, long); else ctx.fillRect(x + from, y, long, 1); }; if (thin) { if ((i + beat * 3) % 10 < 5) at(1, 0, 1); continue; }
      const w = 1 + Math.round(5 * i / n); if ((i + beat * 5) % 7 < 5) { at(2, -w - 1, 1); at(2, w + 1, 1); } if ((i + beat * 3) % 2) { at(1, -w, w * 2 + 1); } at((i + beat * 5) % 11 < 7 ? 0 : 1, -(w >> 1), (w >> 1) * 2 + 1);
    }
  }
}
function ssStars(ctx, e, near) {                       // round and round over its head, while it all goes round in it
  const st = ssAct(e)?.st; if (e.dead || st !== 'dazed' && st !== 'stuck') return; const [ox, oy] = ssAhead(e, st === 'stuck' ? 18 : 22); ssRing(ctx, ox, oy - (st === 'stuck' ? 40 : 30), near);
}
function ssRing(ctx, ox, oy, near) {
  for (let i = 0; i < 4; i++) { const t = cb.g * 0.0052 + i * Math.PI / 2; if (Math.sin(t) >= 0 !== near) continue; const x = Math.round(ox + 24 * Math.cos(t)) - 2, y = Math.round(oy + 6 * Math.sin(t) + 2 * Math.sin(cb.g * 0.004 + i)) - 2; for (let j = 0; j < 5; j++) for (let k = 0; k < 5; k++) if (AV_STAR[j][k] === '#') { ctx.fillStyle = Math.abs(j - 2) + Math.abs(k - 2) > 1 ? '#ffa644' : '#ffe89e'; ctx.fillRect(x + k, y + j, 1, 1); } }
}

// ---- small things
function ssOnce(name, w, h, ax, ay, n, row, ms, x, y, low, pic = SS_PIC[name]) { const g0 = cb.g; x = Math.round(x); y = Math.round(y); return bdAdd({ dunes: name, y, ground: !!low, until: g0 + n * ms, draw: ctx => blit(ctx, pic, Math.floor((cb.g - g0) / ms) * w, row * h, w, h, x - ax, y - ay) }); }          // a row of drawings, one after another, and gone
const ssBurst = (x, y, big = false) => ssOnce('burst', 144, 120, 72, 90, 8, big ? 1 : 0, SS_STEP, x, y + 1), ssPuff = (x, y, size, low = false) => ssOnce('puff', 36, 36, 18, 18, 6, size, 75, x, y, low);
function ssHole(x, y) { const o = ssOnce('hole', 112, 64, 56, 30, 5, 0, 420, x, y, true); o.floor = o.draw; o.draw = null; }          // where it went in, or came out: the sand runs back into it
function ssDust(e, every) { const K = ssOf(); if (cb.g - K.puffed < every) return; K.puffed = cb.g; ssPuff(e.x - K.way[0] * 34 + Math.random() * 18 - 9, e.y - K.way[1] * 20 + Math.random() * 6 - 3, 1 + Math.floor(Math.random() * 2), true); }
function ssShards(x, y, n, wide, high, pic = SS_PIC.shard, kinds = [0, 1, 2, 3], up = 0) {          // splinters of glass: they fly, they turn, they lie there, and the sand has them; up: so high they set off
  const g0 = cb.g, r = (a, b) => a + Math.random() * (b - a), bits = Array.from({ length: n }, (_, i) => { const [ux, uy] = ssToward(360 * (i + Math.random()) / n), q = wide * Math.random(), v = r(24, 88), z = up + Math.random() * high, vz = r(50, 150); return { px: ux * q, py: uy * q, vx: ux * v, vy: uy * v, z, vz, kind: kinds[Math.floor(Math.random() * kinds.length)], ms: (vz + Math.sqrt(vz * vz + 660 * z)) / 330 * 1000 }; });
  bdAdd({ dunes: 'shard', over: true, until: g0 + Math.max(...bits.map(b => b.ms)) + 900, draw: ctx => bits.forEach((b, i) => {
    const ms = Math.min(cb.g - g0, b.ms), t = ms / 1000, late = cb.g - g0 - b.ms; if (late >= 900) return; const f = late < 0 ? (Math.floor(cb.g / 50) + i) % 4 : late < 450 ? 4 : 5; blit(ctx, pic, f * 14, b.kind * 14, 14, 14, Math.round(x + b.px + b.vx * t) - 7, Math.round(y + b.py + b.vy * t - Math.max(0, b.z + b.vz * t - 165 * t * t)) - 7); }) });
}
function ssSays(x, y, text, pic = SS_PIC.word, letters = 'BONKSIPACL!', row = 0) {               // what one hears: it jumps out, letter by letter, shakes, and drops
  const g0 = cb.g, n = text.length; x = Math.round(bdHeld(x, CB.L + 34, CB.R - 34)); y = Math.round(Math.max(44, y)); bdAdd({ dunes: 'word', over: true, until: g0 + n * 38 + 600, draw: ctx => { for (let i = 0; i < n; i++) {
    const ms = cb.g - g0 - i * 38, late = ms - 300; if (ms < 0 || late > 200) continue; const px = (i - (n - 1) / 2) * 13 + (ms > 130 && ms < 330 ? Math.floor(ms / 33) % 2 * 2 - 1 : 0), py = -12 * Math.sin(Math.PI / 2 * Math.min(1, ms / 130)) - 4 * Math.sin(Math.PI * i / Math.max(1, n - 1)) + (late > 0 ? 0.0007 * late * late : 0);
    blit(ctx, pic, (letters.indexOf(text[i]) * 2 + (ms > 90 && ms < 200 || late > 0 ? 1 : 0)) * 22, row * 26, 22, 26, Math.round(x + px) - 11, Math.round(y + py) - 20); } } });
}

// ---- its end: the noon goes out of its tail, glass by glass. And there is a small one: it snips at him, twice, and scuttles under a stone
function ssEnd(e) {
  const K = cb.dunes, st = ssAct(e)?.st; if (!K || !BOSSES[e.boss].desert) return; e.flips = ['tumbles', 'dazed', 'rights'].includes(st); if (SS_SUNK.includes(st) || ['dives', 'erupts', 'frees', 'turns'].includes(st)) ssBurst(e.x, e.y); K.mark = null; K.rays = []; K.ridge.on = false; e.away = e.outside = false; if (K.pit) K.pit.ended ??= cb.g; [...K.waves].forEach(w => w.goes()); for (const o of cb.objs) if (o.dunes === 'gob' && !o.done) o.until = cb.g;
}
function ssClear(e) {                                  // beside Lio, not behind him, and not in a wall (cbDrawFall)
  const dx = cb.hero.x - e.x, dy = cb.hero.y - e.y, x = bdHeld(0, CB.L + 38 - e.x, CB.R - 60 - e.x); return [x, dy > 0 && dy < 34 && Math.abs(dx - x - 11) < 52 ? Math.max(-Math.min(34 - dy, 22), 66 - e.y) : 0].map(Math.round);
}

// ---- the demo's Lio: out of what is red, and mostly onto the glass as it dives, and behind it as it runs
function ssBot(h) {
  const K = cb.dunes, e = K && ssIt(); if (!K?.on || !e || e.dead) return false; const a = ssAct(e), st = a?.st, still = () => { cb.move = [0, 0]; return true; }, to = (x, y) => { if (Math.hypot(x - h.x, y - h.y) < 3) return still(); cb.move = bdUnit(x - h.x, y - h.y); return true; }, may = () => cb.steps > 0 && cb.g - cb.lastStep > 400;
  if (st !== K.sees) { K.sees = st; if (['dives', 'backs', 'draws'].includes(st)) K.knows = Math.random() < 0.8; } const pane = far => K.glass.filter(q => q.buried === null && ssShown(q) >= 5 && Math.hypot(q.x - h.x, q.y - h.y) < far).sort((p, q) => Math.hypot(p.x - h.x, p.y - h.y) - Math.hypot(q.x - h.x, q.y - h.y))[0];
  const w = K.waves.find(o => !o.met); if (w) { if (ssHolds(h.x, h.y)) return still(); const q = pane(40); if (q) return to(q.x, q.y); if (cb.g >= w.born && ssFar(h.x, h.y, w.x, w.y) - w.wide() < 26 && may()) { to(w.x, w.y); cbStep(); return true; } return to(h.x * 2 - w.x, h.y * 2 - w.y); }
  if (K.knows && a?.A.id === 'dive' && ['dives', 'digs', 'comes'].includes(st)) { const q = pane(110); if (q) return to(q.x, q.y); }
  if (K.knows && ['backs', 'scrabbles', 'wheels'].includes(st)) { const q = pane(120); if (q) { const [ux, uy] = bdUnit(q.x - e.x, q.y - e.y), d = ssWide(q) + 16, [x, y] = avKept([CB.L + 18, 58, CB.R - 18, 288], q.x + ux * d, q.y + uy * d * 0.7); if (!blocked(x, y, 5)) return to(x, y); } }
    const red = [(x, y) => !!ssBurns(x, y)]; if (K.mark && K.mark.landed === null) red.push(K.mark.holds); for (const R of K.rays) red.push((x, y) => ssFar(x, y, ...R.at) < SS_BURNT + 16); for (const o of cb.objs) if (o.dunes === 'gob' && !o.done) red.push(o.ring.holds); const near = (x, y) => [[0, 0], [5, 0], [-5, 0], [0, 4], [0, -4]].some(([dx, dy]) => red.some(is => is(x + dx, y + dy)));
  if (near(h.x, h.y)) {                                // the nearest place that is not red
    let best = null, least = 1e9; for (let i = 0; i < 24; i++) for (const r of [10, 18, 28, 40, 54, 70, 90, 115, 145]) { const [ux, uy] = uv(i * 15), x = h.x + ux * r, y = h.y + uy * r; if (r < least && !blocked(x, y, 5) && !near(x, y)) { least = r; best = [x, y]; } }
    if (best && least > 24 && may()) { to(...best); cbStep(); return true; } return best ? to(...best) : still();
  }
  if (st === 'draws') { const q = K.knows && pane(70); return q ? to(q.x, q.y) : to(h.x * 2 - e.x, h.y * 2 - e.y); }
  return false;
}
