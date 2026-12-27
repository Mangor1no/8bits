// Keeper of the Light preview page: the Ice Warden's moves. All he does goes as ice goes: it waits. Whatever he strikes stays in the air where it was; and when he
// stamps his spear on the road, and calls, it all goes on at once. One blow breaks what hangs there, and if nothing is left of it, nobody answers him. The same
// moves as in the game, with its times and measures (game/scripts/actors/ice_warden.gd, winters.gd; pictures: art/src/handdrawn/warden/things.py). Lio walks here
// at 64 px a second, there at 76: what he has to outrun is slower here by as much. Plain scripts sharing one global scope, loaded in order by index.html (no
// server or bundler needed).
'use strict';

const IW_SHAPES = ['hold', 'road', 'winters', 'halt', 'call', 'twice'];
const IW_PIC = Object.fromEntries(['lance', 'shard', 'icicle', 'shatter', 'chip', 'statue', 'spike', 'crag', 'plinth', 'block', 'word', 'gate', 'frost', 'rime'].map(k => [k, `enemies/ice-warden-${k}.png`]));
// his states: ms in the first and the second half of the fight, the action, and which of its drawings are up over that time (null: it loops, or has a way of its own)
const IW_OWN = {
  stands: [1100, 1100, 'wake', [0]], opens: [668, 668, 'wake', [1, 1, 2, 3]], raises: [500, 500, 'stamp_windup', [0, 1, 2, 3]], knocks: [498, 498, 'stamp', [0, 1, 2, 3, 4, 5]], gathers: [700, 700, 'idle', null],
  aims: [900, 760, 'thrust_windup', [0, 1, 2, 3]], again: [700, 610, 'thrust_windup', [1, 2, 3, 3]], thrusts: [415, 332, 'thrust', [0, 1, 2, 3, 4, 5]], swings: [1000, 840, 'sweep_windup', [0, 1, 2, 3]], sweeps: [498, 498, 'sweep', [0, 1, 2, 3, 4, 5]],
  counts: [1300, 1080, 'wake', [3, 2, 1, 1, 1, 1, 1, 1, 2, 3]], bars: [560, 460, 'halt', [0]], halts: [1300, 1560, 'halt', [1, 2, 3, 3, 3, 3]],
  lifts: [1150, 980, 'stamp_windup', [0, 1, 2, 3, 2, 3, 2, 3]], stamps: [498, 498, 'stamp', [0, 1, 2, 3, 4, 5]], waits: [1100, 1100, 'idle', null], relifts: [780, 700, 'stamp_windup', [1, 2, 3, 2, 3]], listens: [2600, 2300, 'daze', null],
  bursts: [498, 498, 'free', [0, 1, 2, 3, 4, 5]], sets: [760, 700, 'free', [4, 5, 5, 5, 5]], runs: [0, 0, 'run', null], skids: [332, 332, 'skid', [0, 1, 2, 3]],
};
const IW_TURNS = [['hold', 'road', 'call', 'halt', 'winters', 'hold', 'call'], ['twice', 'hold', 'call', 'halt', 'winters', 'road', 'call']];                // what he does, in turn, in the first half and in the second
const IW_STEP = 83, IW_FLAT = 0.5;                     // ms: a drawing; he is drawn on ground as flat as this
const IW_SPOT = [114, 104], IW_ROOM = [CB.L + 30, 66, CB.R - 30, 284], IW_FLOOR = [CB.L + 4, 38, CB.R - 4, 298];                  // before the gate; as far as he runs; as far as anything flies
const IW_SPEAR = [88, 58], IW_FREEZES = [84, 58], IW_LANE = 34, IW_THRUSTS = [3, 5];                     // px: so far his spear goes (but the road freezes before it, to the edge of it), and there its light stops, in the air; so far to either side of it the road stands up
const IW_CUT = 136, IW_LEAN = 0.56, IW_WIDE = 71.6, IW_FENCE = 11, IW_CHAIN = 46;                        // px: the wide cut; as flat as this it is drawn; degrees to either side; splinters all along it; as near as this one takes the next one with it
const IW_WINTERS = [30, 43], IW_ROUND = 88, IW_CALL = 0.5;               // icicles; px: too near to the butt of his spear; px a ms: his call runs out over the road
const IW_RUN = 0.2, IW_BROAD = 32, IW_EVERY = 52, IW_SLIDES = 42;                                      // px a ms; ...; from one of him to the next; at the end of the road he slides round, and comes home another way
const IW_OUT = 90;                                     // ms: from his spear to where it freezes
const IW_KINDS = {
  lance: { w: 104, h: 104, ax: 52, ay: 52, ways: 16, up: 22, v: 0.225, wide: 32, front: 20, back: 22, size: 1, chips: 6, of: 'hold', says: 'A lance of ice' },
  shard: { w: 60, h: 60, ax: 30, ay: 30, ways: 16, up: 20, v: 0.2, wide: 26, front: 10, back: 9, size: 0, chips: 3, of: 'road', says: 'A splinter' },
  statue: { w: 160, h: 120, ax: 80, ay: 100, ways: 8, up: 0, v: 0.185, wide: 32, front: 8, back: 8, size: 2, chips: 9, of: 'twice', says: 'He himself, in ice' },
};
const IW_UP = 26, IW_POINT = 27, IW_FALLS = 200;       // an icicle: px from its point to the floor; so near it hurts; ms
const IW_RING = { v: 0.132, from: 24, most: 330, every: 20, many: 44, band: 14, rings: [2, 3], apart: 470 };             // the frost that runs out from his feet: px a ms; px; px from one row of crags to the next; how many of them; half as broad as this; so many rings, ms one after another
const IW_HOLDS = 1100, IW_TAKES = 370;                 // Lio in the ice: ms; and what a blow from inside takes off that
const IW_BLOWS = { thrust: [24, 0], sweep: [33, 0], stamp: [39, 0], caught: [45, 0], lance: [24, 0], shard: [12, 0], icicle: [9, 0], run: [66, 22], statue: [39, 13] };             // how far, and how high, it throws Lio
const iwOf = () => cb.watch ??= { on: false, roused: false, turn: 0, left: 0, way: [0, 1], goal: IW_SPOT, ends: IW_SPOT, ran: 0, calling: 0, answered: 0, block: null, mark: null, plinth: true, froze: null, thaws: null, cracked: null, rime: false, flakes: [], many: 26, wind: -4 };
const iwIt = () => cb.enemies.find(o => o.boss && BOSSES[o.boss].watch);
const iwHalf = e => e.phase > 1 ? 1 : 0;
const iwAct = e => e?.act?.kind === 'watch' ? e.act : null;
const iwAll = k => cb.objs.filter(o => o.watch === k && !o.done && o.until > cb.g);
const iwWaiting = () => cb.objs.filter(o => (o.watch === 'hung' || o.watch === 'icicle') && !o.done && o.called === null);      // what waits for his call
const iwMove = id => gbAbility(BOSSES[iwIt().boss], id);
const iwOut = ([ux, uy], [a, b]) => 1 / Math.hypot(ux / a, uy / b);        // from the middle of an ellipse to its edge, this way
const iwOver = ([x0, y0, x1, y1], x, y, less = 0) => x >= x0 + less && x < x1 - less && y >= y0 + less && y < y1 - less;
const iwLooks = e => { const h = cb.hero, to = Math.atan2((h.y - e.y) / IW_FLAT, h.x - e.x) * 180 / Math.PI; if (Math.abs(angDiff(to, e.aim)) > 28) e.aim = glDir(to) * 45; };
function iwEnds(x, y, [ux, uy], most = 500) {          // so far it gets: to a wall, or to a column
  const feet = avCols(); for (let i = 0; i < most / 2; i++) { const qx = x + ux * 2, qy = y + uy * 2; if (!iwOver(IW_FLOOR, qx, qy) || feet.some(c => qx > c.x0 - 4 && qx < c.x1 + 4 && qy > c.y0 - 3 && qy < c.y1 + 3)) break; x = qx; y = qy; } return [x, y];
}
function iwOn(e, x, y) {                               // where a blow meets him: anywhere on the ice that he stands in (nearOn)
  const [w, d] = cb.watch && !cb.watch.plinth ? [16, 8] : [26, 13], q = Math.hypot((x - e.x) / w, (y - e.y) / d); return q <= 1 ? { x, y } : { x: e.x + (x - e.x) / q, y: e.y + (y - e.y) / q };
}
function iwFan(e) {                                    // the wide cut: what is red is what is hit (at his very feet nobody is safe)
  const x = e.x, y = e.y, deg = e.aim, r = IW_CUT; return avMark([x - r, y - r * IW_LEAN, x + r, y + r * IW_LEAN], (px, py) => { const dx = px - x, dy = (py - y) / IW_LEAN, d = Math.hypot(dx, dy); return d <= r && (d <= 9 || Math.abs(angDiff(Math.atan2(dy, dx) * 180 / Math.PI, deg)) <= IW_WIDE); }, (px, py, k) => Math.hypot(px - x, (py - y) / IW_LEAN) <= r * k);
}

// ---- how he goes on
function iwStart(e, A) {
  const K = iwOf(), a = e.act = { kind: 'watch', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true };
  if (!K.on) { iwBegins(e, a); return; }
  if (e.phase > 1 && !K.roused) { K.roused = true; K.turn = 0; K.many = 70; K.wind = -22; iwEnter(e, a, 'bursts'); return; }           // nobody came. So he goes himself, once more
  iwTurn(e, a);
}
function iwEnter(e, a, st) { a.st = st; a.g0 = cb.g; a.did = false; e.since = cb.g; iwOf().calling = 0; e.outside = ['stands', 'opens', 'runs'].includes(st); }             // (nobody can strike him then)
function iwRests(e, a, ms) { const K = iwOf(); e.outside = false; K.mark = null; K.calling = 0; a.end = cb.g; a.rest = ms; }
function iwBegins(e, a) {                              // there he stands, as he has for seventy winters
  const K = iwOf(); K.on = true; e.away = false; [e.x, e.y] = IW_SPOT; e.aim = 90; e.view = e.want = glDir(90); K.flakes = Array.from({ length: avMany(K) }, () => [STAGE.X + Math.random() * STAGE.W, Math.random() * 300, Math.floor(Math.random() * 3), Math.random() * 6.283]);
  bdAdd({ over: true, update: step => avFlies(step, K), draw: ctx => avFlakes(ctx, K) });
  for (const near of [0, 1]) bdAdd({ sortY: () => e.y + near * 0.4 - 0.2, draw: ctx => { if (K.plinth) blit(ctx, IW_PIC.plinth, (e.hp > e.max * 0.8 ? 0 : e.hp > e.max * 0.62 ? 1 : 2) * 88, near * 56, 88, 56, Math.round(e.x) - 44, Math.round(e.y) - 40); } });            // the ice that holds him: what is behind him, and what is before him
  avCols().forEach((c, i) => bdAdd({ sortY: () => c.y1 + 0.1, draw: ctx => { if (K.rime && $('ground').value.startsWith('temple')) blit(ctx, IW_PIC.rime, i * 19, 0, 19, 33, Math.round(c.x) - 9, c.y1 - 33); } }));
  iwEnter(e, a, 'stands');
}
function iwTurn(e, a) {
  const K = iwOf(), p = iwHalf(e), turns = IW_TURNS[p], move = turns[K.turn++ % turns.length]; a.A = iwMove(move); iwLooks(e);
  if (move === 'hold') { K.left = IW_THRUSTS[p]; iwEnter(e, a, 'aims'); iwAims(e); }
  else if (move === 'road') { iwEnter(e, a, 'swings'); K.mark = iwFan(e); K.looks = e.aim; }
  else if (move === 'winters') { iwEnter(e, a, 'counts'); iwCounts(e); }
  else if (move === 'halt') { iwEnter(e, a, 'bars'); iwSays(e.x, e.y - 74, 'HALT!'); }
  else if (move === 'call') { K.left = p; iwEnter(e, a, 'lifts'); K.mark = avDisc(e.x, e.y, IW_ROUND); }
  else { K.left = 2; iwSets(e, a); }
}
function iwStep(e, step) {                             // one step of a move; at its end he rests (gbStep)
  const K = iwOf(), a = e.act, p = iwHalf(e), ms = cb.g - a.g0, all = IW_OWN[a.st][p], k = bdHeld(ms / Math.max(1, all), 0, 1), over = ms >= all, next = st => iwEnter(e, a, st), rest = BOSSES[e.boss].rest[p];
  switch (a.st) {
    case 'stands': if (over) next('opens'); break;
    case 'opens': if (over) next('raises'); break;
    case 'raises': if (over) next('knocks'); break;
    case 'knocks': if (!a.did && ms >= IW_STEP) { a.did = true; K.froze = cb.g; cb.shake = { from: cb.real, ms: 260, amp: 3 }; iwSpikes(e, 20, 9); } if (ms > 330) K.rime = true; if (over) next('gathers'); break;                // and the whole road freezes
    case 'gathers': if (over) iwRests(e, a, 260); break;
    case 'aims': case 'again': if (k < 0.3) { iwLooks(e); iwAims(e); } K.mark.fill = k; if (over) next('thrusts'); break;               // the line follows him, and then it stays
    case 'thrusts': if (!a.did && ms >= IW_STEP) iwThrusts(e, a); if (over) { if (K.left > 0) { iwLooks(e); next('again'); iwAims(e); } else iwRests(e, a, rest); } break;
    case 'swings': if (k < 0.3) { iwLooks(e); if (K.looks !== e.aim) { K.looks = e.aim; K.mark = iwFan(e); } } K.mark.fill = k; if (over) next('sweeps'); break;
    case 'sweeps': if (!a.did && ms >= IW_STEP * 2) iwSweeps(e, a); if (over) iwRests(e, a, rest); break;
    case 'counts': if (over) iwRests(e, a, rest / 2); break;
    case 'bars': iwLooks(e); if (over) next('halts'); break;
    case 'halts': if (!a.did) { a.did = true; a.rings = 0; } if (a.rings < IW_RING.rings[p] && ms >= a.rings * IW_RING.apart && !K.block) { a.rings++; cb.shake = { from: cb.real, ms: 200, amp: 2 }; iwHalt(e); } if (K.block && ms >= IW_STEP * 4) { K.left = 1; iwLooks(e); next('aims'); iwAims(e); } else if (over) iwRests(e, a, rest); break;           // and he who moved is thrust at
    case 'lifts': case 'relifts': K.calling = Math.max(0.01, k); K.mark.fill = k; if (over) next('stamps'); break;
    case 'stamps': if (!a.did && ms >= IW_STEP) iwCalls(e, a); if (over) { if (!K.answered) { next('listens'); iwSays(e.x - 42, e.y - 44, '...', 1500, 12); cbLog(`${BOSSES[e.boss].name}: nobody answers him · DAZED`); } else if (K.left > 0) next('waits'); else iwRests(e, a, rest); } break;
    case 'waits': if (over || !iwAll('hung').some(o => o.flies())) { K.left = 0; if (!iwWaiting().length) iwRests(e, a, rest); else { next('relifts'); K.mark = avDisc(e.x, e.y, IW_ROUND); } } break;                  // until all of it has got where it was going
    case 'listens': if (over) iwRests(e, a, 200); break;
    case 'bursts': if (!a.did && ms >= IW_STEP * 2) iwBursts(e, a); if (over) iwRests(e, a, 120); break;
    case 'sets': K.mark.fill = k; if (over && e.view === e.want) { K.mark = null; K.ran = 0; next('runs'); } break;
    case 'runs': iwRuns(e, a, step); break;
    case 'skids': if (K.left > 0) { const u = 1 - (1 - k) * (1 - k); e.x = Math.round(K.goal[0] + (K.ends[0] - K.goal[0]) * u); e.y = Math.round(K.goal[1] + (K.ends[1] - K.goal[1]) * u); } if (over) { if (K.left > 0) iwSets(e, a); else iwRests(e, a, rest / 2); } break;
  }
}
function iwPose(e, a, t = cb.g) {                      // which of his drawings is up: [action, drawing]
  const [, , act, seen] = IW_OWN[a.st], ms = Math.max(0, t - a.g0), all = IW_OWN[a.st][iwHalf(e)];
  if (a.st === 'listens') return [act, ms < 334 ? Math.floor(ms / 167) : ms > all - 200 ? 7 : 2 + Math.floor((ms - 334) / 230) % 5];             // his spear sinks; he looks at the tube; and he looks up again
  if (!seen) { const [, n, d] = BOSSES[e.boss].anims[act]; return [act, Math.floor(ms / d) % n]; }
  return [act, seen[Math.min(seen.length - 1, Math.floor(ms / all * seen.length))]];
}
function iwHarms(what, move, inside, dmg, x, y) {      // x, y: where from. 'hurt': it did; true: he has dodged it
  const h = cb.hero, K = iwOf(), held = K.block; if (held ? !inside(h.x, h.y) : !inside(h.x, h.y) && !cb.stepFrom) return false; if (held) { held.breaks(); h.inv = 0; if (move === 'thrust') { move = 'caught'; dmg = iwMove('halt').dmg; what = 'HALT!'; } }          // (it breaks, with him in it)
  const was = h.hurtAt; if (!cbStrikeHero(iwIt(), inside, what, dmg)) return false; if (h.hurtAt !== cb.g || was === cb.g) return true;
  const [px, hgt] = IW_BLOWS[move]; cbHeroStruck({ x, y: Math.hypot(h.x - x, h.y - y) > 2 ? y : y - 4 }, null, dmg); h.knock.v = px; if (hgt) { h.knock.ms = 480; h.knock.until = cb.g + 480; h.toss = { g0: cb.g, ms: 480, hgt }; } return 'hurt';
}
function iwHurt(e) { if (cb.watch && BOSSES[e.boss]?.watch) iwChips(e.x, e.y, 3, 14, 40, 10); }          // each blow on him knocks some ice off (cbHit)

// ---- Hold the Gate: he thrusts at him, and each thrust leaves its light in the air
function iwAims(e) {
  const K = iwOf(), h = cb.hero, u = bdUnit(h.x - e.x, h.y - e.y); K.way = u[0] || u[1] ? u : [0, 1]; K.goal = iwEnds(e.x, e.y, K.way); if (K.goal[0] < CB.L + 10 || K.goal[0] > CB.R - 10) K.goal = K.goal.map((v, i) => v + K.way[i] * 20);          // (and over it, at the sides)
  K.mark = avLane(e.x, e.y, ...K.goal, IW_LANE);
}
function iwThrusts(e, a) {
  const K = iwOf(), A = iwMove('hold'), [ux, uy] = K.way, far = iwOut(K.way, IW_FREEZES), r = iwOut(K.way, IW_SPEAR) * 0.7; let x = e.x + ux * far, y = e.y + uy * far; a.did = true; K.left--; K.mark.landed = cb.g; cb.shake = { from: cb.real, ms: 140, amp: 2 };
  iwHarms(A.name, 'thrust', K.mark.holds, A.dmg, e.x, e.y);
  const long = lcFar(...K.goal, e.x, e.y), [cx, cy] = [(K.goal[0] - e.x) / long, (K.goal[1] - e.y) / LC_LEAN / long];                      // not only the point of his spear: the road freezes before it, to the edge of it, and stands up in spikes, from him outwards
  for (let s = 26, i = 0; s <= long; s += 17, i++) for (const side of i % 2 ? [-0.34, 0.34] : [-0.66, 0, 0.66]) {
    const px = e.x + cx * s - cy * side * IW_LANE, py = e.y + (cy * s + cx * side * IW_LANE) * LC_LEAN; if (iwOver(IW_FLOOR, px, py, 0) && !avPost(px, py, 6, 3)) iwCrag(px, py, i + Math.round(side * 3) + 3, s * 0.45);
  }
  if (Math.hypot(K.goal[0] - e.x, K.goal[1] - e.y) < far + 16 && avPost(K.goal[0] + ux * 6, K.goal[1] + uy * 6, 6, 5)) { iwShatter(...K.goal, 0, 10); iwChips(...K.goal, 5, 6, 12, 14, [-30 * ux, -30 * uy]); return; }                // (a column was in its way)
  while (iwAll('hung').some(o => Math.hypot(o.rests[0] - x, o.rests[1] - y) < 14)) { x += ux * 24; y += uy * 24; }             // (one behind the other)
  iwLeaves(e, 'lance', [e.x + ux * r, e.y + uy * r], [x, y], K.way);
}

// ---- The Road Is Closed: one wide cut, and a fence of splinters
function iwSweeps(e, a) {
  const K = iwOf(), A = iwMove('road'); a.did = true; K.mark.landed = cb.g; cb.shake = { from: cb.real, ms: 180, amp: 3 }; iwHarms(A.name, 'sweep', K.mark.holds, A.dmg, e.x, e.y);
  for (let r = 32, j = 0; r < IW_CUT; r += 25, j++) { const n = Math.round(2 * IW_WIDE * Math.PI / 180 * r / 27) + 1; for (let i = 0; i < n; i++) { const [ux, uy] = uv(e.aim + ((i + 0.5) / n - 0.5) * 2 * (IW_WIDE - 3)), px = e.x + ux * r, py = e.y + uy * r * IW_LEAN; if (iwOver(IW_FLOOR, px, py, 0) && !avPost(px, py, 6, 3)) iwCrag(px, py, i + j, j * 45 + (i % 2) * 20); } }              // and the road stands up, as far as the light of it went
  for (let i = 0; i < IW_FENCE; i++) { const u = uv(e.aim + (i - (IW_FENCE - 1) / 2) * 2 * (IW_WIDE - 5.7) / (IW_FENCE - 1)), way = [u[0], u[1] * IW_LEAN], at = k => [e.x + way[0] * IW_CUT * k, e.y + way[1] * IW_CUT * k]; iwLeaves(e, 'shard', at(0.5), at(0.97), way, (IW_FENCE - 1 - i) * 12); }
}
function iwLeaves(e, kind, from, there, way, late = 0) {               // it hangs there, unless there is a wall, or a column
  if (avPost(...there, 6, 5)) iwShatter(...there, 0, 10); else if (iwOver(IW_FLOOR, ...there, 6)) iwHung(e, kind, from, there, way, late);
}
// it comes out of his blow, and freezes in the air. It hangs there. When he calls it goes on, to the wall, or into whatever stands in its way. In the second half
// of the fight a lance or a splinter sticks in that wall, and at his next call it comes home, to him. Where it flies the road freezes: ice comes up to either
// side of it, and that hurts, too (wide, px over the ground)
function iwHung(e, kind, from, rests, way, late = 0, moment = 0) {
  const T_ = IW_KINDS[kind], still = kind === 'statue', o = { watch: 'hung', kind, x: from[0], y: from[1], way: bdUnit(...way), rests: rests.map(Math.round), born: cb.g + late, called: null, stuck: false, home: false, done: false, missed: 0, run: 0, pairs: 0 }; if (still) [o.x, o.y] = o.rests;
  const at = d => [o.x + o.way[0] * d, o.y + o.way[1] * d], row = () => { const n = T_.ways; return (Math.round(Math.atan2(o.way[1], o.way[0]) / 6.2832 * n) % n + n) % n; }, seen = () => !o.done && cb.g >= o.born;
  const pic = () => { const ms = cb.g - o.born; return still ? moment : o.stuck ? 4 : o.called !== null || ms < IW_OUT ? 3 : ms < IW_OUT + IW_STEP ? 0 : Math.floor(ms / 250) % 5 === 4 ? 2 : 1; };
  o.flies = () => !o.done && o.called !== null; o.aims = () => seen() && o.called === null; o.lane = () => o.stuck ? [[o.x, o.y], [e.x, e.y]] : [at(T_.front), iwEnds(...at(T_.front), o.way)];
  o.near = (x, y) => { if (!seen()) return { x: -999, y: -999 }; const [ax, ay] = at(-T_.back), [bx, by] = at(T_.front), t = segDist({ x, y }, { x: ax, y: ay }, { x: bx, y: by })[1]; return { x: ax + (bx - ax) * t, y: ay + (by - ay) * t }; };
  const chain = () => { if (kind === 'shard') for (const q of iwAll('hung')) if (q !== o && q.kind === 'shard' && q.called === null && !q.falls && Math.hypot(q.x - o.x, q.y - o.y) < IW_CHAIN) q.falls = cb.g + 55; };               // (a fence is one piece of ice: strike one splinter, and it takes the next one with it)
  o.struck = () => { if (!seen()) return; const h = cb.hero, u = bdUnit(o.x - h.x, o.y - h.y); cb.shake = { from: cb.real, ms: 70, amp: 1 }; chain(); o.breaks([u[0] * 60, u[1] * 60]); };
  o.calls = () => { if (o.stuck) { o.stuck = false; o.home = true; o.way = bdUnit(e.x - o.x, e.y - o.y); } o.called = cb.g; };
  o.breaks = (blown = [0, 0]) => { if (o.done) return; const flew = o.flies(); if (seen()) { iwShatter(o.x, o.y, T_.size, o.stuck || still ? 0 : 8); iwChips(o.x, o.y, T_.chips, 10, 16, o.stuck ? 0 : 12, flew ? [blown[0] + o.way[0] * 40, blown[1] + o.way[1] * 40] : blown); } o.done = true; o.until = cb.g; }; o.goes = () => o.breaks();
  o.update = step => {
    if (o.done) return; if (o.falls && cb.g >= o.falls && o.called === null) { chain(); o.breaks(); return; } if (o.called === null) { if (!o.stuck && !still) { const u = bdHeld((cb.g - o.born) / IW_OUT, 0, 1); o.x = Math.round(from[0] + (o.rests[0] - from[0]) * u); o.y = Math.round(from[1] + (o.rests[1] - from[1]) * u); } return; }
    const [ax, ay] = at(-T_.back / 2), px = T_.v * step; o.x += o.way[0] * px; o.y += o.way[1] * px; const tip = at(T_.front), flat = (x, y) => ({ x, y: y / LC_LEAN });
    if (cb.g >= o.missed) { const A = iwMove(T_.of), a = flat(ax, ay), b = flat(...tip), long = Math.hypot(b.x - a.x, b.y - a.y), u = bdUnit(b.x - a.x, b.y - a.y), was = iwHarms(T_.says, kind, (x, y) => { const p = flat(x, y), dx = p.x - a.x, dy = p.y - a.y, on = dx * u[0] + dy * u[1]; return on > -6 && on < long + 6 && Math.abs(dx * u[1] - dy * u[0]) < T_.wide; }, A.flies, ...at(-16));               // (ice comes up beside its way, not ahead of its point)
      if (was === 'hurt') { o.breaks(); return; } if (was) o.missed = cb.g + 600; }
    for (o.run += px; o.run >= 17; o.run -= 17) { const [sx, sy] = iwBeside(o.way, T_.wide); o.pairs++; for (const s of [-1, 1]) { const f = s * ((o.pairs % 2 === 0) === (s > 0) ? 0.7 : 0.3), qx = tip[0] + sx * f, qy = tip[1] + sy * f; if (iwOver(IW_FLOOR, qx, qy, 0) && !avPost(qx, qy, 6, 3)) iwCrag(qx, qy, o.pairs + s + 1); } }
    if (o.home && lcFar(o.x, o.y, e.x, e.y) < 22 || avPost(...tip, 4, 5)) o.breaks();
    else if (!o.home && !iwOver(IW_FLOOR, ...tip)) { if (!iwOf().roused || still) { o.breaks(); return; } o.stuck = true; o.called = null; [o.x, o.y] = avKept(IW_FLOOR, ...tip).map(Math.round); o.rests = [o.x, o.y]; cb.shake = { from: cb.real, ms: 60, amp: 1 }; iwChips(o.x, o.y, 2, 4, 6); }
  };
  o.draw = ctx => {
    if (!seen()) return; const f = pic(), r = row(), x = Math.round(o.x) - T_.ax + (iwOf().calling > 0 && !o.flies() ? Math.floor(cb.g / 42) % 2 : 0), y = Math.round(o.y) - T_.ay - (o.stuck ? 0 : T_.up); if (still) groundShadow(ctx, o.x, o.y, 15, 4);
    blit(ctx, IW_PIC[kind], f * T_.w, r * T_.h, T_.w, T_.h, x, y); if (still && cb.g - o.born < 66) bwLit(ctx, IW_PIC[kind], f, r, T_.w, T_.h, x, y);
    if (still && cb.hero.y < o.y) { const p = glPad('iw-statue', T_.w, T_.h); blit(p, IW_PIC[kind], f * T_.w, r * T_.h, T_.w, T_.h, 0, 0); cbShows(ctx, p.canvas, x, y, '#ffa030'); }          // (Lio's edge, behind it)
  };
  if (!still) o.floor = ctx => { if (seen() && !o.stuck) blit(ctx, IW_PIC[kind], 5 * T_.w, row() * T_.h, T_.w, T_.h, Math.round(o.x) - T_.ax, Math.round(o.y) - T_.ay); };
  return bdAdd(o);
}

// ---- Seventy Winters: they grow out of the cold air, each over a spot of the floor, one of them over Lio. When he calls, down they come
function iwCounts(e) {
  const p = iwHalf(e), h = cb.hero, spots = [[bdHeld(h.x, CB.L + 16, CB.R - 16), bdHeld(h.y, 54, 290)]]; for (let i = 0; i < 1300 && spots.length < IW_WINTERS[p]; i++) { const x = CB.L + 18 + Math.random() * (CB.W - 36), y = 58 + Math.random() * 228; if (lcFar(x, y, e.x, e.y) >= 48 && !avPost(x, y, 14, 5) && spots.every(q => lcFar(x, y, ...q) >= (i < 900 ? 56 : 50))) spots.push([x, y]); }
  spots.forEach(([x, y], i) => iwIcicle(e, Math.round(x), Math.round(y), i % 3 * 60, IW_OWN.counts[p] - 100));
}
function iwIcicle(e, x, y, late, grows) {
  const born = cb.g + late, spot = avDisc(x, y, IW_POINT), o = { watch: 'icicle', x, y, called: null, done: false }, high = () => { if (o.called === null) return IW_UP; const k = Math.max(0, cb.g - o.called) / IW_FALLS; return Math.max(0, Math.round(IW_UP * (1 - k * k))); };
  o.aims = () => !o.done && o.called === null; o.near = (px, py) => o.done ? { x: -999, y: -999 } : { x, y }; o.struck = () => { if (o.done) return; const h = cb.hero, u = bdUnit(x - h.x, y - h.y); cb.shake = { from: cb.real, ms: 70, amp: 1 }; o.breaks([u[0] * 50, u[1] * 50]); };
  o.calls = () => { o.called = cb.g + lcFar(x, y, e.x, e.y) / IW_CALL; };                // his call runs out over the road, and where it comes by they fall
  o.breaks = (blown = [0, 0]) => { if (o.done) return; const up = high(); o.done = true; o.until = cb.g; iwShatter(x, y, up < 1 ? 1 : 0, up); iwChips(x, y, 6, 7, 26, up, blown); }; o.goes = () => o.breaks(); o.holds = spot.holds;
  o.update = () => { if (o.done || o.called === null || cb.g - o.called < IW_FALLS) return; const A = iwMove('winters'); iwHarms(A.name, 'icicle', spot.holds, A.dmg, x, y); cb.shake = { from: cb.real, ms: 120, amp: 2 }; o.breaks(); for (let i = 0; i < 5; i++) { const [ux, uy] = uv(72 * i + 18), px = x + ux * 16, py = y + uy * 16 * LC_LEAN; if (iwOver(IW_FLOOR, px, py, 0) && !avPost(px, py, 6, 3)) iwCrag(px, py, i, 20); } };
  o.draw = ctx => { const ms = cb.g - born, call = iwOf().calling > 0, f = o.called !== null && cb.g >= o.called ? 6 : ms < grows ? Math.max(0, Math.min(3, Math.floor(ms * 4 / grows))) : Math.floor(cb.g / 300) % 4 === 0 ? 5 : 4; groundShadow(ctx, x, y, 11, 4); blit(ctx, IW_PIC.icicle, f * 44, 0, 44, 96, x - 22 + (call || o.called !== null ? Math.floor(cb.g / 42) % 2 : 0), y - 91 - high()); };
  o.floor = ctx => { const c = iwOf().calling; if (c > 0 || o.called !== null) { spot.fill = o.called !== null ? 1 : c; spot.draw(ctx); } }; return bdAdd(o);
}

// ---- Someone Will Come: the butt of his spear comes down on the road. And all that has waited goes on
function iwCalls(e, a) {
  const K = iwOf(), A = iwMove('call'); a.did = true; K.calling = 0; K.mark.landed = cb.g; cb.shake = { from: cb.real, ms: 260, amp: 4 }; iwCrags(e, IW_ROUND * 0.3, 6); iwCrags(e, IW_ROUND * 0.58, 11, 40); iwCrags(e, IW_ROUND * 0.86, 17, 80); iwHarms(A.name, 'stamp', K.mark.holds, A.dmg, e.x, e.y);
  const all = iwWaiting(); K.answered = all.length; for (const o of all) o.calls();
}

// ---- HALT!: the frost runs out over the road from his feet, in a ring. Stand still, and it goes by. Whoever moves his feet as it does is frozen where he is
function iwHalt(e) {
  const g0 = cb.g, R = IW_RING, x = Math.round(e.x), y = Math.round(e.y), o = { watch: 'halt', x, y, done: false }; o.r = () => R.from + (cb.g - g0) * R.v; o.holds = (px, py, more = 0) => Math.abs(lcFar(px, py, x, y) - o.r()) < R.band + more; o.goes = () => { o.done = true; o.until = cb.g; };
  o.update = () => {
    const h = cb.hero, r = o.r(); if (r > R.most) { o.goes(); return; } if (o.asked || r < 34 || h.held || !o.holds(h.x, h.y)) return;
    if (!(h.toss && cb.g - h.toss.g0 < h.toss.ms) && !(h.knock && cb.g < h.knock.until) && (h.moving || h.slide)) { o.asked = true; iwBlock(e); }
  };
  o.drawList = () => {                                 // this ring, and what is left of the two before it
    const list = [], r = o.r(), n = Math.floor(r / R.every), late = r % R.every / R.every > 0.5 ? 1 : 0;
    for (let j = 0; j < 3; j++) { const at = (n - j) * R.every, many = Math.min(R.many, Math.round(at * 0.23)); if (at < R.from) continue; for (let i = 0; i < many; i++) { const [ux, uy] = uv(360 * (i + 0.5 * (n - j & 1)) / many), px = Math.round(x + ux * at), py = Math.round(y + uy * at * LC_LEAN); if (iwOver(IW_FLOOR, px, py, -2)) list.push({ y: py, draw: ctx => blit(ctx, IW_PIC.crag, (j < 2 ? j * 2 + late : 4) * 44, ((i + n - j) % 3 + 3) % 3 * 58, 44, 58, px - 22, py - 49) }); } } return list;
  };
  return bdAdd(o);
}
function iwBlock(e) {                                  // Lio, in ice. It holds for a second, and every blow from inside takes a third of that off it
  const K = iwOf(), h = cb.hero, born = cb.g, o = { watch: 'block', x: h.x, y: h.y - 2, done: false, left: IW_HOLDS, cracks: 0, had: -1000, still: cb.g }; K.block = o; h.held = { by: o, until: Infinity }; h.knock = h.toss = h.slide = h.seq = null; h.moving = false; cb.charging = cb.down = null; cb.move = [0, 0];
  cb.shake = { from: cb.real, ms: 140, amp: 2 }; cbLog(`${BOSSES[e.boss].name}: HALT! He moved, and is FROZEN. Strike`); o.sortY = () => h.y + 0.1;
  o.cuts = () => { o.left -= IW_TAKES; o.cracks++; o.had = cb.g; cb.shake = { from: cb.real, ms: 80, amp: 1 }; iwChips(h.x, h.y, 3, 12, 26, 6); }; o.goes = () => o.breaks();
  o.breaks = () => { if (o.done) return; o.done = true; o.until = cb.g; K.block = null; if (h.held?.by === o) h.held = null; h.inv = Math.max(h.inv, cb.g + 260); iwShatter(h.x, h.y, 1); iwChips(h.x, h.y, 9, 13, 34); }; o.update = step => { o.left -= step; if (!o.done && o.left <= 0) o.breaks(); };
  o.draw = ctx => { const ms = cb.g - born, f = ms < 132 ? Math.min(1, Math.floor(ms / 66)) : o.cracks ? Math.min(5, 3 + o.cracks) : 2 + (Math.floor(cb.g / 260) % 3 === 0 ? 1 : 0); blit(ctx, IW_PIC.block, f * 40, 0, 40, 56, Math.round(h.x) - 20 + (cb.g - o.had < 100 || o.left < 260 ? Math.floor(cb.g / 40) % 2 * 2 - 1 : 0), Math.round(h.y) - 48); };
  return bdAdd(o);
}

// ---- The Whole Way. Twice.: out of the ice that has held him, and right through Lio to the far end of the road, and home. And he leaves himself behind, all along it
function iwBursts(e, a) {
  const K = iwOf(); a.did = true; K.plinth = false; cb.shake = { from: cb.real, ms: 400, amp: 5 }; iwShatter(e.x, e.y + 1, 2); iwChips(e.x, e.y, 16, 26, 26);
  iwCrags(e, 30, 7); iwCrags(e, 56, 12, 50); for (let i = 0; i < 14; i++) { const u = uv(360 / 14 * (i + 0.5)), way = [u[0], u[1] * LC_LEAN]; iwLeaves(e, 'shard', [e.x + way[0] * 24, e.y + way[1] * 24], [e.x + way[0] * 72, e.y + way[1] * 72], way); }
}
function iwSets(e, a) {                                // down, like a runner
  const K = iwOf(), h = cb.hero; K.left--;
  if (K.left > 0) {
    let u = bdUnit(h.x - e.x, h.y - e.y), x = e.x, y = e.y; if (!u[0] && !u[1]) u = [0, 1]; for (let i = 0; i < 260; i++) { const qx = x + u[0] * 2, qy = y + u[1] * 2; if (!iwOver(IW_ROOM, qx, qy) || avPost(qx, qy, 14, 5)) break; x = qx; y = qy; }
    if (Math.hypot(x - e.x, y - e.y) < 60) { u = [0, 1]; x = e.x; y = IW_ROOM[3]; } K.way = u; K.goal = [x, y];                  // (there is no way there: down the road, then)
  } else { K.goal = IW_SPOT; K.way = bdUnit(IW_SPOT[0] - e.x, IW_SPOT[1] - e.y); }
  e.aim = glDir(Math.atan2(K.way[1], K.way[0]) * 180 / Math.PI) * 45; iwEnter(e, a, 'sets'); K.mark = avLane(e.x, e.y, ...K.goal, IW_BROAD);
}
function iwRuns(e, a, step) {
  const K = iwOf(), A = iwMove('twice'), d = Math.hypot(K.goal[0] - e.x, K.goal[1] - e.y), px = Math.min(d, IW_RUN * step), left = d - px; if (d > 0) { e.x += (K.goal[0] - e.x) / d * px; e.y += (K.goal[1] - e.y) / d * px; } K.ran += px;
  if (K.ran >= IW_EVERY && left > (K.left > 0 ? 14 : 40)) { K.ran -= IW_EVERY; const at = [e.x - K.way[0] * 6, e.y - K.way[1] * 6]; iwHung(e, 'statue', at, at, K.way, 0, Math.floor(iwPose(e, a)[1] / 2) % 4); }
  for (a.frost = (a.frost ?? 0) + px; a.frost >= 17; a.frost -= 17) { const [sx, sy] = iwBeside(K.way, IW_BROAD); a.pairs = (a.pairs ?? 0) + 1; for (const s of [-1, 1]) { const f = s * ((a.pairs % 2 === 0) === (s > 0) ? 0.72 : 0.36), qx = e.x + sx * f, qy = e.y + sy * f; if (iwOver(IW_FLOOR, qx, qy, 0) && !avPost(qx, qy, 6, 3)) iwCrag(qx, qy, a.pairs + s + 1); } }               // the road stands up beside him
  if (Math.random() < step / 100) iwChips(e.x - K.way[0] * 8, e.y - K.way[1] * 8, 1, 4, 3); if (cb.g >= (a.missed ?? 0) && iwHarms(A.name, 'run', (x, y) => lcFar(x, y, e.x, e.y) < IW_BROAD + 2, A.dmg, e.x - K.way[0] * 6, e.y - K.way[1] * 6)) a.missed = cb.g + 600; if (left > 1) return;
  [e.x, e.y] = K.goal.map(Math.round); cb.shake = { from: cb.real, ms: 160, amp: 2 }; iwChips(e.x, e.y, 7, 10, 4, 0, [K.way[0] * 70, K.way[1] * 70]); K.goal = [e.x, e.y]; K.ends = K.goal; const mid = q => Math.hypot(q[0] - 120, q[1] - 175);
  for (const s of [1, -1]) { const q = avKept(IW_ROOM, e.x - K.way[1] * IW_SLIDES * s, e.y + K.way[0] * IW_SLIDES * s); if (!avPost(...q, 14, 5) && mid(q) < mid(K.ends) || K.ends === K.goal) K.ends = q; } iwEnter(e, a, 'skids');             // to the side where there is more of the floor
}

// ---- over the floor, under everyone: the frost, the gate, what is red, and the shadows of what hangs there
function iwFloor(ctx) {
  const K = cb.watch; if (!K?.on) return; const e = iwIt();
  if (K.froze !== null) { const n = Math.min(5, Math.floor((cb.g - K.froze) / 130)), f = K.thaws === null ? n : Math.min(n, 5 - Math.floor((cb.g - K.thaws) / 190)); if (f >= 0) cbPic(ctx, IW_PIC.frost, f % 3, Math.floor(f / 3)); }
  if ($('ground').value.startsWith('temple')) blit(ctx, IW_PIC.gate, 0, (K.cracked === null ? 0 : cb.g - K.cracked < 900 ? 1 : 2) * 72, 800, 72, -280, -16);
  for (const o of cb.objs) if (o.floor && o.until > cb.g) o.floor(ctx); K.mark?.draw(ctx); if (K.calling > 0 && e && !e.dead) for (const o of iwAll('hung')) if (o.called === null) iwLanes(ctx, o);
}
function iwBeside([ux, uy], half) { const q = Math.hypot(ux, uy / LC_LEAN) || 1; return [-uy / LC_LEAN / q * half, ux / q * half * LC_LEAN]; }                    // so far to one side of that way, over the ground
function iwLanes(ctx, o) {                             // where it will go, and how broad: dashes along either side of its way
  const [a, b] = o.lane(), [sx, sy] = iwBeside([b[0] - a[0], b[1] - a[1]], IW_KINDS[o.kind].wide); for (const s of [-1, 1]) iwDashes(ctx, [a[0] + sx * s, a[1] + sy * s], [b[0] + sx * s, b[1] + sy * s]);
}
function iwDashes(ctx, [ax, ay], [bx, by]) {           // a red dash runs along that line, over the floor, 7 px long and 6 px apart
  const long = Math.hypot(bx - ax, by - ay), [ux, uy] = bdUnit(bx - ax, by - ay), on = cb.g * 0.07 % 13; ctx.fillStyle = LC_RED; for (let d = 0; d < long; d++) if (((d - on) % 13 + 13) % 13 < 7) ctx.fillRect(Math.round(ax + ux * d), Math.round(ay + uy * d), 2, 2);
}

// ---- small things
function iwOnce(name, w, h, ax, ay, n, row, x, y, up = 0, late = 0) { const g0 = cb.g + late; x = Math.round(x); y = Math.round(y); bdAdd({ y, until: g0 + n * 66, draw: ctx => { if (cb.g >= g0) blit(ctx, IW_PIC[name], Math.floor((cb.g - g0) / 66) * w, row * h, w, h, x - ax, y - ay - Math.round(up)); } }); }           // a row of drawings, one after another, and gone
const iwShatter = (x, y, size, up = 0) => iwOnce('shatter', 112, 88, 56, 62, 7, size, x, y, up);
function iwSpikes(e, r, n) { for (let i = 0; i < n; i++) { const [ux, uy] = uv(360 * (i + 0.5) / n); iwOnce('spike', 16, 26, 8, 22, 5, i % 3, e.x + ux * r, e.y + uy * r * LC_LEAN, 0, i % 3 * 16); } }              // ice shoots up out of the road, all round him
const iwCrag = (x, y, kind, late = 0) => iwOnce('crag', 44, 58, 22, 49, 5, (kind % 3 + 3) % 3, x, y, 0, late);
function iwCrags(e, r, n, late = 0) { for (let i = 0; i < n; i++) { const [ux, uy] = uv(360 * (i + 0.5) / n), px = e.x + ux * r, py = e.y + uy * r * LC_LEAN; if (iwOver(IW_FLOOR, px, py, 0) && !avPost(px, py, 6, 3)) iwCrag(px, py, i, late + i % 3 * 16); } }              // the road stands up, all round him
function iwChips(x, y, n, wide, high, up = 0, blown = [0, 0]) {         // splinters, from all over a thing so wide and so high (and so far up): they fly, they turn, and they lie there for a while
  const g0 = cb.g, r = (a, b) => a + Math.random() * (b - a), bits = Array.from({ length: n }, (_, i) => { const t = 6.2832 * (i + Math.random()) / n, q = wide * Math.random(), v = r(24, 84), u = Math.random(), z = up + Math.random() * high, vz = r(30, 120); return { px: Math.cos(t) * q, py: Math.sin(t) * q * 0.5, vx: Math.cos(t) * v + blown[0] * u, vy: Math.sin(t) * v * 0.5 + blown[1] * u, z, vz, kind: Math.floor(Math.random() * 4), ms: (vz + Math.sqrt(vz * vz + 700 * z)) / 350 * 1000 }; });
  bdAdd({ over: true, until: g0 + Math.max(0, ...bits.map(b => b.ms)) + 520, draw: ctx => bits.forEach((b, i) => { const ms = Math.min(cb.g - g0, b.ms), t = ms / 1000, late = cb.g - g0 - b.ms; if (late >= 520) return; const f = late < 0 ? (Math.floor(cb.g / 50) + i) % 4 : late < 346 ? 4 : 5; blit(ctx, IW_PIC.chip, f * 14, b.kind * 14, 14, 14, Math.round(x + b.px + b.vx * t) - 7, Math.round(y + b.py + b.vy * t - Math.max(0, b.z + b.vz * t - 175 * t * t)) - 7); }) });
}
function iwSays(x, y, text, holds = 900, wide = 19) {  // in letters of ice: they slam down one after another, and stand there, and break off
  const g0 = cb.g, n = text.length; x = Math.round(x); y = Math.round(y); bdAdd({ over: true, watch: 'word', goes() { this.until = cb.g; }, until: g0 + n * 140 + holds + 400, draw: ctx => { for (let i = 0; i < n; i++) {
    const ms = cb.g - g0 - i * 70, late = ms - holds - i * 70; if (ms < 0 || late > 300) continue; const dy = (ms < 80 ? -22 * (1 - ms / 80) : 0) + (late > 0 ? 0.0005 * late * late : 0); blit(ctx, IW_PIC.word, ('HALT!.'.indexOf(text[i]) * 2 + (ms >= 80 && ms < 170 ? 1 : 0)) * 24, 0, 24, 32, x + Math.round((i - (n - 1) / 2) * wide) - 12, Math.round(y + dy) - 24); } } });
}

// ---- the end: all that hung there shatters, the frost runs back, and the gate thaws. He has held it for seventy years
function iwEnd(e) {
  const K = cb.watch; if (!K || !BOSSES[e.boss].watch) return; e.outside = e.away = false; K.calling = 0; K.mark = null; [e.x, e.y] = avKept(IW_ROOM, e.x, e.y).map(Math.round); for (const o of cb.objs) if (o.watch && o.goes && o.until > cb.g) o.goes();
  if (K.plinth) { K.plinth = false; iwShatter(e.x, e.y + 1, 2); } iwChips(e.x, e.y, 14, 20, 40); K.thaws = K.cracked = cb.g; if (K.rime) { K.rime = false; for (const c of avCols()) iwChips(c.x, c.y1, 6, 8, 30, 16); } K.many = 14; K.wind = -3;
  bdAdd({ over: true, until: e.diedAt + 150 + CB_CRASH * BOSSES[e.boss].anims.death[2], update: step => { for (const [q, lo, hi] of [['x', 48, 192], ['y', 78, 272]]) e[q] += bdHeld(bdHeld(e[q], lo, hi) - e[q], -0.12 * step, 0.12 * step); } });               // (to where he has room to kneel)
}

// ---- the demo's Lio: out of what is red, still as the frost goes by, and with a blow for what hangs in his way
function iwBot(h) {
  const K = cb.watch, e = K && iwIt(); if (!e) return false;
  if (e.dead) { const dx = h.x - e.x, dy = h.y - e.y, [ux, uy] = bdUnit(dx || 1, Math.max(4, dy)); if (Math.hypot(dx, dy) < 52 && cb.g - e.diedAt < 3000 && !blocked(h.x + ux * 8, h.y + uy * 8, 4)) cb.move = [ux, uy]; else { cb.move = [0, 0]; h.aim = angTo(h, e); h.face = dirOf8(h.aim); } return true; }             // (he makes room for the old man, and looks at him)
  const a = iwAct(e), st = a?.st, still = () => { cb.move = [0, 0]; return true; }, to = (x, y) => { cb.move = bdUnit(x - h.x, y - h.y); return true; }, may = () => cb.steps > 0 && cb.g - cb.lastStep > 400;
  if (h.held) { if (cb.g >= cb.botNext && cb.g - h.held.by.still > 420) { cb.botNext = cb.g + 230; cbTap(); } return still(); }
  if (iwAll('halt').some(o => { const gap = lcFar(h.x, h.y, o.x, o.y) - o.r(); return gap > -12 && gap < 30; })) return still();
  const red = [], lane = (p, q, w) => red.push((x, y) => segDist({ x, y: y / LC_LEAN }, { x: p[0], y: p[1] / LC_LEAN }, { x: q[0], y: q[1] / LC_LEAN })[0] < w); if (K.mark && K.mark.landed === null) red.push(K.mark.holds); if (st === 'runs') lane([e.x, e.y], K.goal, IW_BROAD + 8);
  for (const o of iwAll('hung')) if (o.flies()) lane([o.x, o.y], [o.x + o.way[0] * 90, o.y + o.way[1] * 90], IW_KINDS[o.kind].wide + 2); else if (K.calling > 0) lane(...o.lane(), IW_KINDS[o.kind].wide + 2); for (const o of iwAll('icicle')) if (K.calling > 0 || o.called !== null) red.push(o.holds);
  const near = (x, y) => [[0, 0], [5, 0], [-5, 0], [0, 4], [0, -4]].some(([dx, dy]) => red.some(is => is(x + dx, y + dy)));
  if (red.length && near(h.x, h.y)) {                  // the nearest place that is not red
    let best = null, least = 1e9; for (let i = 0; i < 24; i++) for (const r of [10, 18, 28, 40, 54, 70, 92]) { const [ux, uy] = uv(i * 15), x = h.x + ux * r, y = h.y + uy * r; if (r < least && !blocked(x, y, 5) && !near(x, y)) { least = r; best = [x, y]; } }
    if (best && may() && (st === 'runs' || iwAll('hung').some(o => o.flies() && Math.hypot(o.x - h.x, o.y - h.y) < 40)) && red.some(is => is(h.x, h.y))) { to(...best); cbStep(); return true; } return best ? to(...best) : still();
  }
  if (e.outside || st === 'raises' || st === 'knocks' || st === 'bursts') return still();
  const some = iwWaiting(); if (some.length > 5 && !K.calling) { const o = some.map(q => [q, Math.hypot(q.near(h.x, h.y).x - h.x, q.near(h.x, h.y).y - h.y)]).sort((p, q) => p[1] - q[1])[0]; if (o[1] < 70) { if (o[1] > (cbMelee() ? 20 : 60)) return to(...Object.values(o[0].near(h.x, h.y))); cb.move = [0, 0]; if (cb.g >= cb.botNext) { cb.botNext = cb.g + 230; cbTap(); } return true; } }           // (too many of them: some have to go)
  return false;
}
