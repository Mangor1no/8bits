// Keeper of the Light preview page: the Black Knight's duel. He was a Keeper, and a teacher, and what is left of him still is one: he draws the fencing master's circle
// in the snow, and in it what he will strike, as it is in the journal, and with it the one place to stand: two footprints, the left one ahead. Whoever stands in them
// as the stroke falls has turned it, and it goes back to him in gold. "Good." What was missed he shows once more: "Again." The same moves as in the game, with its
// measures (game/scripts/actors/black_knight.gd, lesson.gd; pictures: art/src/handdrawn/blackknight/things.py). Lio walks here at 64 px a second, there at 76: so
// whatever he has to walk to takes its time here, and what he has to outrun is slower, by as much. Plain scripts sharing one global scope, loaded in order by
// index.html (no server or bundler needed).
'use strict';

const BK_SHAPES = ['chain', 'slashes', 'blackout', 'visit', 'sunrise'];
const BK_PIC = Object.fromEntries(['dial', 'feet', 'ring', 'flare', 'slash', 'wave', 'dawn', 'blaze', 'sun', 'flame', 'clang', 'page', 'word', 'glow', 'beacon', 'peak', 'snow', 'caps', 'guard'].map(k => [k, `enemies/black-knight-${k}.png`]));
const BK_FRIENDS = Object.fromEntries(['thorga', 'wren', 'coralie', 'bramble'].map(k => [k, `companions/${k}.png`]));
// his states: ms in the first and the second half of the duel, the action, and which of its drawings are up over that time (null: it loops, or has a way of its own)
const BK_OWN = {
  waits: [900, 900, 'idle', null], turns: [1300, 1300, 'idle', null], salutes: [664, 664, 'salute', [0, 1, 2, 3, 4]], traces: [1300, 1300, 'trace', null], comes: [1480, 1360, 'walk', null],
  stance: [400, 330, 'idle', null], cut_up: [560, 470, 'cut_windup', [0, 1, 2, 2]], cut: [332, 332, 'cut', [0, 1, 2, 4]], back_up: [500, 420, 'back_windup', [0, 1, 1]], back: [332, 332, 'back', [0, 1, 2, 4]],
  cut2_up: [500, 420, 'cut_windup', [0, 1, 2]], cut2: [332, 332, 'cut', [0, 1, 2, 4]], back2_up: [500, 420, 'back_windup', [0, 1, 1]], back2: [332, 332, 'back', [0, 1, 2, 4]], fall_up: [590, 500, 'fall_windup', [0, 1, 2, 2]], fall: [415, 415, 'fall', [0, 1, 2, 3, 4]],
  throw_up: [580, 500, 'cut_windup', [0, 1, 2, 2]], throws: [332, 332, 'cut', [0, 1, 2, 4]], throw2_up: [330, 260, 'back_windup', [0, 1, 1]], throws2: [332, 332, 'back', [0, 1, 2, 4]], throw3_up: [330, 260, 'fall_windup', [0, 1, 2]], throws3: [332, 332, 'fall', [0, 1, 2, 4]], watches: [7000, 7000, 'idle', null],
  lifts: [580, 500, 'dark_windup', [0, 1, 2, 3, 3]], shakes: [332, 332, 'dark', [0, 1, 2, 3]], stalks: [900, 750, 'walk', null], prowls: [560, 460, 'walk', null], aims: [760, 680, 'lunge_windup', [0, 1, 2, 2]], lunges: [332, 332, 'lunge', [0, 1, 2, 4]],
  dawn_up: [1150, 1000, 'dawn_windup', [0, 1, 2, 3, 3, 3]], dawn: [581, 581, 'dawn', [0, 1, 2, 3, 4, 5, 6]], reels: [332, 332, 'reel', [0, 1, 2, 3]], flung: [415, 415, 'reel', [0, 1, 1, 2, 3]], open: [2100, 1800, 'open', null],
  again: [430, 360, 'idle', null], corrects: [664, 664, 'tap', [0, 1, 2, 3, 4]],
  end_turns: [498, 498, 'back', [0, 1, 2, 3, 4, 4]], end_comes: [2400, 2400, 'walk', null], end_raises: [800, 800, 'fell', [0, 1, 1, 1]], end_falls: [1500, 1500, 'fell', [2, 3, 4, 3, 4, 3, 4, 3, 4, 3, 4, 3, 3, 3, 3, 3, 3, 3]],
  end_looks: [1900, 1900, 'looks', [0, 1, 2, 3]], end_taps: [835, 835, 'tap', [0, 1, 2, 3, 4]], end_waits: [1500, 1500, 'idle', null], end_goes: [3000, 3000, 'walk', null], end_gone: [1500, 1500, 'idle', null],
};
const BK_STROKES = [['cut', 'back', 'fall'], ['cut', 'back', 'cut2', 'back2', 'fall']], BK_THROWS = ['throws', 'throws2', 'throws3'];                 // of the chain, in the first half of the duel and in the second; and the strokes that send a cut on its way
const BK_WAY = { chain: null, flare: ['stance', 'throw_up', 'throws', 'throw2_up', 'throws2', 'throw3_up', 'throws3'], dawn: ['stance', 'dawn_up', 'dawn'], lantern: ['aims', 'lunges'], visit: ['aims', 'lunges'] };              // so each lesson goes on, up to its last stroke
const bkWay = (e, id) => BK_WAY[id] ?? ['stance', ...BK_STROKES[bkHalf(e)].flatMap(s => [s + '_up', s])];
const BK_TURNS = [['chain', 'flare', 'dawn', 'lantern'], ['flare', 'lantern', 'dawn', 'chain']];       // what he teaches, in turn, in the first half and in the second
const BK_PAGES = { chain: 0, flare: 1, lantern: 2, visit: 2, dawn: 3 };
const BK_STEP = 83, BK_FLAT = 0.62;                    // ms: a drawing; the ground lies so flat
const BK_WIDE = 168, BK_INNER = 64, BK_NEAR = 38, BK_ARC = 80.2;                                          // px: the circle, as wide as the road, so far goes what he strikes; by here go the lines of the star; and here one stands; degrees: so far to either side goes a cut
const BK_SPOT = [120, 112], BK_ROOM = [CB.L + 104, 112, CB.R - 104, 232], BK_MIDDLE = [120, 172], BK_FIELD = [CB.L + 22, 84, CB.R - 22, 286];       // before the Frost Beacon; there he takes his stance, and rather here than at the edge; and as far as this he comes
const BK_PLACES = [0, 1, 2, 3, 4];                     // where one can stand: to his right, and on round before him (behind his back one would not see them)
const BK_FEET = 13, BK_LEAD = 850, BK_LATE = 130;      // px: so exactly one has to stand; ms: so long the ring closes, and Lio may just have been there
const BK_CUTS = [2, 3], BK_LINES = 4;                  // so many cuts leave his blade, one after the other; and so many lines of the star each of them runs along
const BK_FAST = 0.35, BK_HOME = 0.3, BK_REPLY = 0.3, BK_BROAD = 32;                                       // px a ms: a cut that has left the blade; turned, on its way back; a stroke that goes back; px: its lane, to either side
const BK_WALKS = 0.067, BK_ROUND = 92, BK_BEYOND = 64, BK_LANE = 32, BK_LUNGES = [3, 4], BK_VISITS = 2;      // px a ms; px: so far from Lio he goes round in the dark, so far beyond him he lunges; to either side of it; so many times; and when he comes to him
const BK_BACK = 0.014, BK_OPEN = 1.25, BK_GUARD = 0.7; // of his HP: what a turned stroke does to him; and so much of a blow counts when he is open, and on his guard
const BK_BESIDE = 68, BK_REACHES = 55, BK_COLD = 9000; // px: so far from him Lio is on one knee, at the end, and so near he comes; ms: then a print has snowed over
const BK_BLOWS = { cut: [27, 0], back: [27, 0], fall: [36, 0], flare: [21, 0], lunge: [39, 0], dawn: [51, 24] };          // how far, and how high, it throws Lio
const BK_LETTERS = 'ABCDEFGHIKLNOPRSTUWY.,?', BK_LONG = [5, 4, 4, 5, 4, 4, 5, 5, 1, 4, 4, 5, 5, 4, 4, 4, 5, 5, 5, 5, 1, 2, 4];
const BK_STAND = [[0, 0], [-15, 1], [-8, 20], [25, -17], [29, 11], [4, -27], [-55, -2]];                  // at the end: where the five of them are, and he, seen from Lio (mirrored if Lio is on his left)
const bkOf = () => cb.duel ??= { on: false, roused: false, turn: 0, tries: 0, stroke: 0, good: 0, need: 1, places: [], feet: [], from: BK_SPOT, goal: BK_SPOT, way: [0, 1], angle: 0, swings: 0, side: 1, thrown: null, lio: null, friends: [], dial: null, page: null, mark: null, dark: [null, null], still: false, gone: 0, frost: [], snow: bkSnow(), flakes: [], many: 54, wind: -14 };
const bkIt = () => cb.enemies.find(o => o.boss && BOSSES[o.boss].duel);
const bkHalf = e => e.phase > 1 ? 1 : 0;
const bkAct = e => e?.act?.kind === 'duel' ? e.act : null;
const bkAll = k => cb.objs.filter(o => o.duel === k && o.until > cb.g);
const bkMove = id => gbAbility(BOSSES[bkIt().boss], id);
const bkToward = deg => { const [x, y] = uv(deg); return [x, y * BK_FLAT]; };
const bkPlace = (e, k, r = BK_NEAR) => { const [x, y] = bkToward(k * 45); return [e.x + x * r, e.y + y * r]; };
const bkSees = (e, x, y) => glDir(Math.atan2((y - e.y) / BK_FLAT, x - e.x) * 180 / Math.PI) * 45;
const bkLooks = e => { const h = cb.hero, to = Math.atan2((h.y - e.y) / BK_FLAT, h.x - e.x) * 180 / Math.PI; if (Math.abs(angDiff(to, e.aim)) > 28) e.aim = glDir(to) * 45; };
const bkStopped = e => cb.real < (e.stopUntil || 0) || cb.g < Math.max(e.frozenUntil, e.stunUntil, e.pinnedUntil, e.statueUntil);
function bkLeft(e, st, at = BK_STEP) {                 // ms from now to that stroke of the lesson (a blow that stops him stops it, too)
  const a = bkAct(e), way = a ? bkWay(e, a.A.id) ?? [] : [], i = way.indexOf(a?.st), j = way.indexOf(st); if (i < 0) return 0;
  let left = at - (cb.g - a.g0); for (let k = i; k < j; k++) left += BK_OWN[way[k]][bkHalf(e)]; return left;
}

// ---- how he goes on
function bkStart(e, A) {
  const K = bkOf(), a = e.act = { kind: 'duel', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true }; if (!K.on) { bkBegins(e, a); return; }
  if (e.phase > 1 && !K.roused) { K.roused = true; K.turn = 0; K.many = 130; K.wind = -34; bkSpeaks(e, 'BETTER.'); bkLooks(e); bkEnter(e, a, 'salutes'); return; }
  const turns = BK_TURNS[bkHalf(e)]; a.A = bkMove(turns[K.turn++ % turns.length]); K.tries = 0; if (a.A.id === 'lantern') { bkLifts(e, a); return; }
  const h = cb.hero, to = [h.x + Math.sign(e.x - h.x) * 20, h.y - 26];              // so that Lio is before him, a few steps away, and all of the circle is on the snow: rather in the middle, but near enough to him
  for (const part of [0.6, 0.3, 0]) { K.goal = avKept(BK_ROOM, ...to.map((v, i) => v + (BK_MIDDLE[i] - v) * part)).map(Math.round); if (lcFar(...K.goal, h.x, h.y) < 96) break; } bkEnter(e, a, 'comes');
}
function bkEnter(e, a, st) { a.st = st; a.g0 = cb.g; a.did = false; e.since = cb.g; e.outside = st === 'waits' || st === 'turns'; }              // (nobody can strike him then)
function bkRests(e, a, ms) { const K = bkOf(); K.mark = null; K.still = false; a.end = cb.g; a.rest = ms; }
function bkBegins(e, a) {                              // he stands before the Frost Beacon, his lantern in his hand, and his back to Lio
  const K = bkOf(); K.on = true; e.away = false; [e.x, e.y] = BK_SPOT; e.aim = 270; e.view = e.want = glDir(270); K.flakes = Array.from({ length: avMany(K) }, () => [STAGE.X + Math.random() * STAGE.W, Math.random() * 300, Math.floor(Math.random() * 3), Math.random() * 6.283]);
  bdAdd({ duel: 'sky', over: true, update: step => { if (!K.still) avFlies(step, K); }, draw: ctx => avFlakes(ctx, K) });
  bdAdd({ duel: 'sky', over: true, draw: ctx => bkNight(ctx) });
  avCols().forEach((c, i) => bdAdd({ duel: 'sky', sortY: () => c.y1 + 0.1, draw: ctx => { if ($('ground').value.startsWith('temple')) blit(ctx, BK_PIC.caps, i * 19, 0, 19, 33, Math.round(c.x) - 9, c.y1 - 30); } }));
  bkEnter(e, a, 'waits');
}
function bkStep(e, step) {                             // one step of a move; at its end he rests (gbStep)
  const K = bkOf(), a = e.act, h = cb.hero, p = bkHalf(e), ms = cb.g - a.g0, all = BK_OWN[a.st][p], k = bdHeld(ms / all, 0, 1), over = ms >= all, next = st => bkEnter(e, a, st);
  if (!e.scripted && K.on && e.hp <= e.max * BOSSES[e.boss].script.at) { gbScripted(e); return; }
  if (!e.scripted) { bkTreads(h, 9, 3, 1); if (a.st !== 'stalks') bkTreads(e, 13, 5, 2); }
  switch (a.st) {
    case 'waits': if (over) { next('turns'); e.aim = 90; bkSpeaks(e, 'TURN BACK, CHILD.', 900); } break;
    case 'turns': if (over) next('salutes'); break;
    case 'salutes': if (over) { if (K.roused) bkRests(e, a, 120); else { K.dial = bkDial(e.x, e.y); K.stroke = 0; next('traces'); } } break;
    case 'traces': K.dial.traced = k; e.aim = (2 + Math.floor(k * 8)) % 8 * 45; if (Math.floor(k * 16) !== K.stroke) { K.stroke = Math.floor(k * 16); const [x, y] = bkToward(90 + 360 * k); bkFlame(e.x + x * BK_WIDE, e.y + y * BK_WIDE, false); }              // once round, and the circle comes behind the point of his sword
      if (over) { e.aim = 90; K.dial.opens(); a.A = bkMove(BK_TURNS[0][0]); K.turn = 1; bkStance(e, a); } break;
    case 'comes': {
      const d = Math.hypot(K.goal[0] - e.x, K.goal[1] - e.y), px = Math.min(d, BK_WALKS * step); if (d > 2) { e.aim = bkSees(e, ...K.goal); e.x += (K.goal[0] - e.x) / d * px; e.y += (K.goal[1] - e.y) / d * px; } if (!over && d - px > 2) break;
      if (a.A.id === 'dawn' || lcFar(h.x, h.y, e.x, e.y) <= 118) { bkStance(e, a); break; }
      K.turn--; a.A = bkMove('visit'); K.need = 1; K.good = 0; K.stroke = BK_LUNGES[p] - BK_VISITS; bkOpens(e, a); bkSets(e, a); break; }                  // he keeps away: then the knight comes to him
    case 'stance': if (over) { next({ chain: 'cut_up', flare: 'throw_up', dawn: 'dawn_up' }[a.A.id]); if (a.A.id !== 'flare') bkMeasures(e, a); } break;
    case 'cut_up': case 'back_up': case 'cut2_up': case 'back2_up': case 'fall_up': K.mark.fill = k; if (over) next(BK_STROKES[p][K.stroke]); break;
    case 'cut': case 'back': case 'cut2': case 'back2': case 'fall': if (!a.did && ms >= BK_STEP) bkStrikes(e, a);
      if (over) { K.stroke++; if (K.good < K.need && K.stroke < BK_STROKES[p].length) { e.aim = K.places[K.stroke] * 45; next(BK_STROKES[p][K.stroke] + '_up'); bkMeasures(e, a); } else bkJudges(e, a); } break;
    case 'throw_up': case 'throw2_up': case 'throw3_up': if (over) next(BK_THROWS[K.stroke]); break;
    case 'throws': case 'throws2': case 'throws3':     // one cut after the other leaves his blade
      if (!a.did && ms >= BK_STEP) { a.did = true; cb.shake = { from: cb.real, ms: 140, amp: 2 }; K.dial.strikes(); for (const f of bkAll('flare')) if (f.which === K.stroke) f.born = cb.g; }
      if (over) { if (++K.stroke < BK_CUTS[p]) { const f = bkAll('flare').find(o => o.which === K.stroke); if (f) e.aim = f.place * 45; next(['throw_up', 'throw2_up', 'throw3_up'][K.stroke]); } else next('watches'); } break;
    case 'watches': { const F = bkAll('flare'); if (over || !F.length || K.good >= K.need && !F.some(o => o.gold)) bkJudges(e, a); break; }
    case 'lifts': if (over) next('shakes'); break;
    case 'shakes': if (!a.did && ms >= BK_STEP) { a.did = true; cb.shake = { from: cb.real, ms: 260, amp: 3 }; K.dark = [cb.g, null]; K.page.goes(); } if (over) bkStalks(e, a); break;
    case 'stalks': case 'prowls': {                    // two eyes and a flame go round him
      const [ux, uy] = bkToward(K.angle + K.swings * k), to = avKept(BK_FIELD, h.x + ux * BK_ROUND, h.y + uy * BK_ROUND), d = Math.hypot(to[0] - e.x, to[1] - e.y), px = Math.min(d, 0.3 * step); if (d > 0) { e.x += (to[0] - e.x) / d * px; e.y += (to[1] - e.y) / d * px; }
      bkLooks(e); if (over) bkSets(e, a); break; }
    case 'aims': K.mark.fill = k; if (over) { K.from = [e.x, e.y]; next('lunges'); } break;
    case 'lunges': bkLunges(e, a, ms); if (over) { if (K.good > 0 || K.stroke + 1 >= BK_LUNGES[p]) bkJudges(e, a); else { K.stroke++; if (a.A.id === 'visit') bkSets(e, a); else bkStalks(e, a, 'prowls'); } } break;
    case 'dawn_up': K.mark.fill = k; K.still = true; if (over) next('dawn'); break;
    case 'dawn': if (!a.did && ms >= BK_STEP * 2) bkStrikes(e, a); if (over) bkJudges(e, a); break;
    case 'reels': if (over) next('open'); break;
    case 'flung': [e.x, e.y] = K.from.map((v, i) => Math.round(v + (K.goal[i] - v) * (1 - (1 - k) ** 3))); if (over) next('open'); break;
    case 'open': if (over) bkRests(e, a, 260); break;
    case 'again': bkLooks(e); if (over) { if (p === 0 && e.hp <= e.max * BOSSES[e.boss].phase2.at) bkRests(e, a, 0); else bkStance(e, a); } break;
    case 'corrects': if (!a.did && ms >= BK_STEP * 4) { a.did = true; if (lcFar(h.x, h.y, e.x, e.y) <= 84) { cb.shake = { from: cb.real, ms: 80, amp: 1 }; bkFeet(h.x, h.y, glDir(angTo(h, e))).ends(true, 760); } } if (over) bkRests(e, a, BOSSES[e.boss].rest[p]); break;           // with the flat of the blade, and it does him no harm
    default: bkEndsSo(e, a, step, ms, k, over);
  }
}
function bkPose(e, a, t = cb.g) {                      // which of his drawings is up: [action, drawing]
  const [, , act, seen] = BK_OWN[a.st], ms = Math.max(0, t - a.g0); if (!seen) { const [, n, d] = BOSSES[e.boss].anims[act]; return [act, Math.floor(ms * (a.st === 'comes' ? 1.3 : 1) / d) % n]; }
  return [act, seen[Math.min(seen.length - 1, Math.floor(ms / BK_OWN[a.st][bkHalf(e)] * seen.length))]];
}
function bkHarms(move, what, dmg, inside, x, y) {      // x, y: where from. 'hurt': it did; true: he has dodged it
  const h = cb.hero, was = h.hurtAt; if (bkIt().scripted || !inside(h.x, h.y) && !cb.stepFrom || !cbStrikeHero(bkIt(), inside, what, dmg)) return false; if (h.hurtAt !== cb.g || was === cb.g) return true;
  const [px, hgt] = BK_BLOWS[move]; cbHeroStruck({ x, y: Math.hypot(h.x - x, h.y - y) > 2 ? y : y - 4 }, null, dmg); h.knock.v = px * 1.5; if (hgt) { h.knock.ms = 480; h.knock.until = cb.g + 480; h.toss = { g0: cb.g, ms: 480, hgt }; } return 'hurt';
}
function bkHurt(e, h, notes) {                         // a blow on him (cbHit): on his guard he takes little of it
  const a = bkAct(e); if (!BOSSES[e.boss]?.duel || !cb.duel || h.own) return; const open = ['open', 'flung', 'reels'].includes(a?.st); h.dmg = Math.round(h.dmg * (open ? BK_OPEN : BK_GUARD)); if (open) notes.push('HE IS OPEN');
}

// ---- a lesson
function bkOpens(e, a) {                               // what he does is in the journal
  const K = bkOf(); K.page?.goes(); K.page = bkPage(bdHeld(e.x + (cb.hero.x >= e.x ? -48 : 48), CB.L + 24, CB.R - 24), Math.max(44, e.y - 62), BK_PAGES[a.A.id]);
}
function bkStance(e, a) {                              // the circle opens round him, and in it lies what comes
  const K = bkOf(), h = cb.hero, move = a.A.id, p = bkHalf(e); e.x = Math.round(e.x); e.y = Math.round(e.y); K.good = K.stroke = 0; K.need = move === 'chain' ? 3 : 1; K.places = []; K.feet = [];               // (three of the chain, and it is understood)
  if (K.dial && (K.dial.x !== e.x || K.dial.y !== e.y)) K.dial.goes(); if (!K.dial || K.dial.gone !== null) { K.dial = bkDial(e.x, e.y); K.dial.opens(); }
  bkOpens(e, a); bkEnter(e, a, 'stance'); const first = BK_PLACES.map(k => [k, lcFar(...bkPlace(e, k), h.x, h.y)]).sort((q, r) => q[1] - r[1])[0][0]; e.aim = first * 45;
  if (move === 'flare') { const turn = first <= 2 ? 1 : -1; K.need = 1 + p; [[first, turn], [(first + 2 * turn + 8) % 8, -turn], [first, -turn]].slice(0, BK_CUTS[p]).forEach(([k, way], i) => bkFlare(e, k, way, i)); return; }
  K.places.push(first); if (move === 'chain') for (let i = 1; i < BK_STROKES[p].length; i++) K.places.push(bkAfter(e, K.places.at(-1), K.places, p));
  K.places.forEach((k, i) => { K.feet.push(bkFeet(...bkPlace(e, k), (k + 4) % 8)); if (i === 0) K.feet[0].left = move === 'chain' ? () => bkLeft(e, 'cut') : () => bkLeft(e, 'dawn', BK_STEP * 2); }); if (move === 'dawn') bkSpeaks(e, 'STEP IN.');
}
function bkAfter(e, k, had, p) {                       // the next place: two away from it, on either side; in the second half of the duel it may be three. Rather one that is new
  const may = (p ? [2, -2, 3, -3] : [2, -2]).map(d => k + d).filter(q => BK_PLACES.includes(q) && !avPost(...bkPlace(e, q), 7, 7)), fresh = may.filter(q => !had.includes(q)), all = [...may, ...fresh];
  return all.length ? all[Math.floor(Math.random() * all.length)] : k;
}
function bkMeasures(e, a) {                            // the wide cut: what is red is what is hit (at his very feet nobody is safe)
  const x = e.x, y = e.y, deg = bkOf().places[bkOf().stroke] * 45, r = BK_WIDE;
  bkOf().mark = avMark([x - r, y - r * BK_FLAT, x + r, y + r * BK_FLAT], (px, py) => { const dx = px - x, dy = (py - y) / BK_FLAT, d = Math.hypot(dx, dy); return d <= r && (d <= 9 || Math.abs(angDiff(Math.atan2(dy, dx) * 180 / Math.PI, deg)) <= BK_ARC); }, (px, py, k) => Math.hypot(px - x, (py - y) / BK_FLAT) <= r * k);
}
function bkStrikes(e, a) {
  const K = bkOf(), h = cb.hero, A = a.A, dawn = a.st === 'dawn', feet = K.feet[K.stroke], took = feet.took(), deg = K.places[K.stroke] * 45, [ux, uy] = bkToward(deg); a.did = true; K.mark.landed = cb.g; K.dial.strikes(); cb.shake = { from: cb.real, ms: dawn ? 260 : 140, amp: dawn ? 4 : 2 };
  if (dawn) { K.still = false; bkOnce('sun', 280, 168, 140, 150, 8, took ? 1 : 0, 75, e.x + ux * 74, e.y + uy * 74 + 6); }
  bkWave(e, K.places[K.stroke], took); for (const [r, n, tall, late] of [[100, 7, false, 130], [BK_WIDE - 4, 12, true, 200]]) for (let i = 0; i < n; i++) { const [x, y] = bkToward(deg + ((i + 0.5) / n - 0.5) * 2 * (BK_ARC - 4) * (K.stroke % 2 ? -1 : 1)); bkBurns(e.x + x * r, e.y + y * r, took, tall, late + i * 14); }             // it goes out as far as the circle, and where it went it burns
  if (took) bkParried(e, `${A.name}${dawn ? '' : ` ${K.good + 1}/${K.need}`}`); else if (K.mark.holds(h.x, h.y) || cb.stepFrom) bkHarms(a.st.replace('2', ''), A.name, a.st === 'fall' ? A.last : A.dmg, K.mark.holds, e.x, e.y);
  feet.ends(took); const then = K.feet[K.stroke + 1]; if (then) { const st = BK_STROKES[bkHalf(e)][K.stroke + 1]; then.left = () => bkLeft(e, st); }
}
function bkParried(e, what, answers = true) {          // Lio stood where he should: he has turned a stroke of his, and it goes back
  const K = bkOf(), h = cb.hero; K.good++; bkClang((h.x + e.x) / 2, (h.y + e.y) / 2 - 20); cb.shake = { from: cb.real, ms: 200, amp: 4 }; e.stopUntil = Math.max(e.stopUntil || 0, cb.real + 120); h.stopUntil = Math.max(h.stopUntil || 0, cb.real + 120); h.inv = Math.max(h.inv, cb.g + 520);
  h.aim = angTo(h, e); h.face = dirOf8(h.aim); cbLog(`TURNED          ${what}, and it goes back to him`); if (cb.gauge < 3) cb.gauge++; if (!cb.charging && !h.mode) { h.seq = null; h.slide = null; h.busyUntil = cb.g; cb.queued = false; cbTap(); }           // his own blade comes round
  if (answers) { const o = { duel: 'answer', x: h.x, y: h.y, update: step => { if (bkStopped(e)) return; const d = Math.hypot(e.x - o.x, e.y - o.y), px = Math.min(d, BK_REPLY * step); if (d - px < 10) { o.until = cb.g; bkAnswered(e, o.x, o.y); return; } o.x += (e.x - o.x) / d * px; o.y += (e.y - o.y) / d * px; }, draw: ctx => bkCrescent(ctx, o.x, o.y, [e.x - o.x, e.y - o.y], true) }; bdAdd(o); }
}
function bkAnswered(e, x, y) { if (!e.dead && !e.scripted) cbHit(e, { what: 'His own stroke', dmg: e.max * BK_BACK, tier: 'heavy', el: 'gold', src: [x, y], own: true }); }            // in gold
function bkJudges(e, a) {                              // "Good." Or: "Again." And if it was wrong again, he shows him how to stand
  const K = bkOf(), h = cb.hero, move = a.A.id, rest = BOSSES[e.boss].rest[bkHalf(e)]; K.mark = null; bkLight(); for (const o of [...bkAll('flare'), ...bkAll('feet')]) if (o.gone === null) o.goes();
  if (K.good >= K.need) {
    if (!K.page || K.page.gone !== null) { bkOpens(e, a); K.page.born -= 2000; } K.page.understood(); bkSpeaks(e, 'GOOD.'); cbLog(`${BOSSES[e.boss].name}: "Good." · HE IS OPEN`); const [ux, uy] = bdUnit(e.x - h.x, e.y - h.y), px = move === 'dawn' ? 44 : 0; K.from = [e.x, e.y]; K.goal = px ? avKept([BK_ROOM[0] - 14, BK_ROOM[1] - 8, BK_ROOM[2] + 14, BK_ROOM[3] + 8], e.x + ux * px, e.y + uy * px).map(Math.round) : K.from; bkEnter(e, a, px ? 'flung' : 'reels');
  } else if (K.tries === 0 && ['chain', 'flare', 'dawn'].includes(move)) { K.tries = 1; K.page.goes(); bkSpeaks(e, 'AGAIN.', 700); bkEnter(e, a, 'again'); }
  else { K.page.goes(); if (move === 'lantern' || move === 'visit') { bkRests(e, a, rest); return; } bkSpeaks(e, 'LEFT FOOT FORWARD.'); bkLooks(e); bkEnter(e, a, 'corrects'); }
}

// ---- the black lantern: he shakes it, and it is dark but for the light that Lio carries. Two eyes go round in it, and then he comes
function bkLifts(e, a) { const K = bkOf(); K.good = K.stroke = 0; K.need = 1; K.dial?.goes(); bkOpens(e, a); bkLooks(e); bkEnter(e, a, 'lifts'); }
function bkStalks(e, a, st = 'stalks') {               // to one side of Lio, or behind him: from before him he would hide him, and where a wall is there is no room for him
  const K = bkOf(), h = cb.hero; bkEnter(e, a, st); K.angle = Math.atan2((e.y - h.y) / BK_FLAT, e.x - h.x) * 180 / Math.PI; let best = -Infinity;
  for (let i = 0; i < 12; i++) { const way = (80 + Math.random() * 70) * (i % 2 ? 1 : -1), [ux, uy] = bkToward(K.angle + way), x = h.x + ux * BK_ROUND, y = h.y + uy * BK_ROUND, [kx, ky] = avKept(BK_FIELD, x, y), good = -Math.max(0, uy / BK_FLAT - 0.25) * 60 - Math.hypot(x - kx, y - ky); if (good > best) { best = good; K.swings = way; } }
}
function bkSets(e, a) {                                // a line, right through Lio; and on it, a step towards him, the place to stand
  const K = bkOf(), h = cb.hero, off = Math.hypot(h.x - e.x, h.y - e.y); bkEnter(e, a, 'aims'); K.way = off > 1 ? [(h.x - e.x) / off, (h.y - e.y) / off] : [0, 1]; const [ux, uy] = K.way; e.aim = glDir(Math.atan2(uy / BK_FLAT, ux) * 180 / Math.PI) * 45;
  K.goal = [e.x + ux * (off + BK_BEYOND), e.y + uy * (off + BK_BEYOND)]; K.mark = avLane(e.x, e.y, ...K.goal, BK_LANE); const px = Math.max(off - 19, 24); K.feet = [bkFeet(e.x + ux * px, e.y + uy * px, glDir(Math.atan2(-uy / BK_FLAT, -ux) * 180 / Math.PI))]; K.feet[0].left = () => bkLeft(e, 'lunges');
}
function bkLunges(e, a, ms) {
  const K = bkOf(), h = cb.hero, k = bdHeld((ms - 30) / 210, 0, 1), u = 1 - (1 - k) * (1 - k); if (a.did && K.good > 0) return;               // (it has been turned: there he stands)
  const put = (x, y) => { [e.x, e.y] = avKept(BK_FIELD, x, y).map(Math.round); };
  if (!a.did && ms >= BK_STEP) {
    a.did = true; K.mark.landed = cb.g; cb.shake = { from: cb.real, ms: 180, amp: 3 }; const took = K.feet[0].took(); K.feet[0].ends(took);
    if (took) { put(h.x - K.way[0] * 34, h.y - K.way[1] * 34); bkLight(); bkParried(e, a.A.name); return; } bkHarms('lunge', a.A.name, a.A.dmg, K.mark.holds, ...K.from);
    const long = Math.hypot(K.goal[0] - K.from[0], K.goal[1] - K.from[1]), [sx, sy] = iwBeside(K.way, BK_LANE); for (let s = 14, i = 0; s < long; s += 17, i++) for (const side of [-1, 1]) { const f = side * (i % 2 === (side > 0 ? 0 : 1) ? 0.78 : 0.4); bkBurns(K.from[0] + K.way[0] * s + sx * f, K.from[1] + K.way[1] * s + sy * f, false, (i + (side > 0 ? 1 : 0)) % 2 === 0, s * 0.7); }               // black fire, to either side of his way
  }
  put(K.from[0] + (K.goal[0] - K.from[0]) * u, K.from[1] + (K.goal[1] - K.from[1]) * u);
}
const bkDark = () => { const [from, to] = bkOf().dark; return from !== null && (to === null || cb.g - to < 340); };
function bkLight() { const D = bkOf().dark; if (D[0] !== null && D[1] === null) D[1] = cb.g; }                  // it opens again
function bkShuts(ctx, mx, my, wide) {                  // all is dark but for so many px round there, in hard steps with a checker between them (dark.gdshader)
  const t = cb.g / 1000, left = STAGE.X - 8, right = STAGE.X + STAGE.W + 8, rows = { deep: [], dusk: [], some: [] };
  for (let y = -8; y < CB.H + 8; y++) for (const s of [-1, 1]) {
    const dy = (y - my) / 0.8, a = Math.atan2(dy, s * Math.sqrt(Math.max(1, wide * wide - dy * dy))), r = wide - 2 * Math.sin(a * 5 + t * 2) - 1.2 * Math.sin(a * 11 - t * 3.1), at = q => { const d = (r + q) * (r + q) - dy * dy; return r + q > 0 && d > 0 ? Math.round(Math.sqrt(d)) : 0; }, [a0, a1, a2, a3] = [at(0), at(5), at(11), at(16)], edge = s > 0 ? right - mx : mx - left;
    for (const [k, p, q] of [['deep', a2, edge], ['some', a2, a3], ['dusk', a1, a2], ['some', a0, a1]]) { const lo = Math.min(p, edge), n = Math.min(q, edge) - lo; if (n > 0) rows[k].push([s > 0 ? mx + lo : mx - lo - n, y, n]); }
  }
  for (const [k, tone] of [['deep', '#090712'], ['dusk', '#1b1432'], ['some', null]]) { ctx.fillStyle = tone ?? lcChecker(ctx, '#1b1432'); ctx.beginPath(); for (const [x, y, n] of rows[k]) ctx.rect(x, y, n, 1); ctx.fill(); }
}
function bkNight(ctx) {                                // all but the light that Lio carries; and over it two eyes and a flame, and what is red
  const K = cb.duel, h = cb.hero, e = bkIt(); if (!K || !e || !bkDark()) return; const [from, to] = K.dark; bkShuts(ctx, Math.round(h.x), Math.round(h.y) - 12, 47 + 373 * (to !== null ? bdHeld((cb.g - to) / 340, 0, 1) ** 2 : (1 - bdHeld((cb.g - from) / 620, 0, 1)) ** 2));
  const a = bkAct(e); if (a && !e.dead) { const [act, f] = bkPose(e, a), col = act === 'lunge_windup' ? 8 + Math.min(2, f) : act === 'walk' ? f % 8 : act === 'idle' || act === 'dark' ? 0 : -1; if (col >= 0) blit(ctx, BK_PIC.glow, col * 128, (e.view ?? 0) * 128, 128, 128, Math.round(e.x) - 64, Math.round(e.y) - 104); }
  K.mark?.draw(ctx); for (const o of bkAll('feet')) o.paint(ctx);
}

// ---- the things of it
function bkDial(x, y) {                                // the circle that a fencing master draws on the floor. It comes behind the point of his sword, or it opens round him at once
  const o = { duel: 'dial', x: Math.round(x), y: Math.round(y), traced: 0, opened: null, lit: -1, gone: null, layer: 0, opens: () => { o.opened = cb.g; }, strikes: () => { o.lit = cb.g + 130; }, goes: () => { if (o.gone === null) { o.gone = cb.g; o.until = cb.g + 330; } } };
  o.floor = ctx => { const f = o.gone !== null ? Math.min(15, 13 + Math.floor((cb.g - o.gone) / 110)) : o.opened === null ? bdHeld(Math.floor(o.traced * 8), 0, 7) : cb.g < o.lit ? 12 : Math.min(11, 8 + Math.floor((cb.g - o.opened) / 90)); bkOnSnow(ctx, BK_PIC.dial, f % 8 * 356, Math.floor(f / 8) * 226, 356, 226, o.x - 178, o.y - 113); }; return bdAdd(o);
}
function bkOnSnow(ctx, pic, sx, sy, w, h, x, y) {       // as far as the snow goes, and no further
  const x0 = Math.max(x, CB.L), y0 = Math.max(y, 40), x1 = Math.min(x + w, CB.R), y1 = Math.min(y + h, CB.H); if (x1 > x0 && y1 > y0) blit(ctx, pic, sx + x0 - x, sy + y0 - y, x1 - x0, y1 - y0, x0, y0);
}
function bkWave(e, k, gold) { const g0 = cb.g, x = Math.round(e.x) - 192, y = Math.round(e.y) - 127; bdAdd({ duel: 'wave', layer: 5, until: g0 + 6 * 58, floor: ctx => bkOnSnow(ctx, BK_PIC[gold ? 'dawn' : 'wave'], Math.floor((cb.g - g0) / 58) * 384, k * 254, 384, 254, x, y) }); }               // what goes out from his blade
function bkFeet(x, y, way) {                           // where to stand, and how. A ring closes round them as the stroke comes (left: ms to it)
  const o = { duel: 'feet', x: Math.round(x), y: Math.round(y), left: null, stood: -1e9, gone: null, layer: 4, holds: (px, py) => lcFar(o.x, o.y, px, py) <= BK_FEET, took: () => cb.g - o.stood <= BK_LATE };
  o.ends = (good, ms = 260) => { if (o.gone === null) { o.gone = cb.g; o.until = good ? cb.g + ms : cb.g; } }; o.goes = () => o.ends(false); o.update = () => { if (o.gone === null && o.holds(cb.hero.x, cb.hero.y)) o.stood = cb.g; };
  o.paint = ctx => {
    const ms = o.left?.() ?? -1; if (o.gone === null && ms > 0 && ms < BK_LEAD) blit(ctx, BK_PIC.ring, bdHeld(7 - Math.floor(ms * 8 / BK_LEAD), 0, 7) * 64, 0, 64, 44, o.x - 32, o.y - 22);
    blit(ctx, BK_PIC.feet, (o.gone !== null || o.left && cb.g - o.stood < 40 ? 3 : o.left ? 1 + Math.floor(cb.g / 150) % 2 : 0) * 40, way * 28, 40, 28, o.x - 20, o.y - 14);
  }; o.floor = ctx => { if (!bkDark()) o.paint(ctx); }; return bdAdd(o);
}
// a cut that has left the blade. It flies out to the circle, and then it runs along the lines of the star, from corner to corner. Each of them goes by a place to stand
function bkFlare(e, first, turn, which) {
  const [ex, ey] = [e.x, e.y], corner = (k, end) => { const [x, y] = bkToward((k + 1.5 * end * turn) * 45); return [ex + x * BK_WIDE, ey + y * BK_WIDE]; }, lies = k => BK_PLACES.includes(k) ? bkFeet(...bkPlace(e, k, BK_INNER), (k + 4) % 8) : null;
  const o = { duel: 'flare', x: ex, y: ey, which, born: null, gone: null, layer: 2, place: first, lines: BK_LINES, out: true, gold: false, passed: false, run: 0, long: 1, from: null, to: null, feet: null, after: null, lane: null, then: null };
  const ms = () => { const half = lcFar(...corner(o.place, -1), ...corner(o.place, 1)) / 2, way = o.out ? o.long - o.run + half : half - o.run; return way / BK_FAST + (o.born === null ? bkLeft(e, BK_THROWS[which]) : 0); };
  const takes = () => {                                // the line that it takes now, and the one after it
    const a = corner(o.place, -1), b = corner(o.place, 1), next = (o.place + 3 * turn + 8) % 8; o.passed = false; o.run = 0; const [ux, uy] = bkToward((o.place - 1.5 * turn) * 45); [o.from, o.to] = o.out ? [[ex + ux * 20, ey + uy * 20], a] : [a, b]; o.long = lcFar(...o.from, ...o.to); [o.x, o.y] = o.from;
    o.lane = avLane(...a, ...b, BK_BROAD); o.then = o.lines > 1 ? [corner(next, -1), corner(next, 1)] : null; o.feet = o.out ? lies(o.place) : o.after; o.after = o.lines > 1 ? lies(next) : null; if (o.feet) o.feet.left = ms;
  };
  o.goes = () => { if (o.gone !== null) return; o.gone = o.until = cb.g; if (o.born !== null) bkFlame(o.x, o.y, o.gold); for (const f of [o.feet, o.after]) if (f && f.gone === null) f.goes(); };
  o.update = step => {
    const h = cb.hero; if (o.gone !== null || o.born === null || cb.g < o.born || bkStopped(e)) return;
    if (o.gold) { const d = Math.hypot(e.x - o.x, e.y - o.y), px = Math.min(d, BK_HOME * step); if (d - px < 10) { bkAnswered(e, o.x, o.y); o.goes(); return; } o.x += (e.x - o.x) / d * px; o.y += (e.y - o.y) / d * px; return; }
    o.run += BK_FAST * step; const u = Math.min(1, o.run / o.long), A = bkMove('flare'); o.x = o.from[0] + (o.to[0] - o.from[0]) * u; o.y = o.from[1] + (o.to[1] - o.from[1]) * u;
    if (!o.out) {
      o.lane.fill = u;
      if (!o.passed && u >= 0.5) { o.passed = true; const f = o.feet; o.feet = null; if (f?.took()) { f.ends(true); o.gold = true; o.lane = o.then = null; o.after?.goes(); o.after = null; bkParried(e, A.name, false); return; } f?.goes(); }
    }
    if (lcFar(h.x, h.y, o.x, o.y) < BK_BROAD && !(o.feet && !o.passed && o.feet.took())) { const [ux, uy] = bdUnit(o.to[0] - o.from[0], o.to[1] - o.from[1]); bkHarms('flare', A.name, A.dmg, (x, y) => lcFar(x, y, o.x, o.y) < BK_BROAD, o.x - ux * 8, o.y - uy * 8); }
    if (u < 1) return; if (o.out) { o.out = false; o.run = 0; o.from = o.to; o.to = corner(o.place, 1); o.long = lcFar(...o.from, ...o.to); return; }
    if (--o.lines <= 0) { o.goes(); return; } o.place = (o.place + 3 * turn + 8) % 8; takes();
  };
  o.floor = ctx => { if (o.gone !== null || o.gold) return; if (o.then) iwDashes(ctx, ...o.then); o.lane?.draw(ctx); }; o.draw = ctx => { if (o.gone === null && o.born !== null && cb.g >= o.born) bkCrescent(ctx, o.x, o.y, o.gold ? [e.x - o.x, e.y - o.y] : [o.to[0] - o.from[0], o.to[1] - o.from[1]], o.gold, true); };
  takes(); return bdAdd(o);
}
function bkCrescent(ctx, x, y, [dx, dy], gold, big = false) { const k = (Math.round(Math.atan2(dy / BK_FLAT, dx) * 8 / Math.PI) + 16) % 16; if (big) blit(ctx, BK_PIC.slash, ((gold ? 3 : 0) + Math.floor(cb.g / 60) % 3) * 120, k * 120, 120, 120, Math.round(x) - 60, Math.round(y) - 70); else blit(ctx, BK_PIC.flare, ((gold ? 3 : 0) + Math.floor(cb.g / 60) % 3) * 72, k * 72, 72, 72, Math.round(x) - 36, Math.round(y) - 46); }
function bkPage(x, y, row) {                           // a leaf of the journal: it opens, and what he will do draws itself; gold, if it has been understood; then the wind has it
  const o = { duel: 'page', x: Math.round(x), y: Math.round(y), born: cb.g, gone: null, gold: false, layer: 1, understood: () => { o.gold = true; o.gone = cb.g; o.until = cb.g + 900; }, goes: () => { if (o.gone === null) { o.gone = cb.g; o.until = cb.g + 240; } } };
  o.floor = ctx => {
    const on = cb.g - o.born, late = o.gone === null ? -1 : cb.g - o.gone - (o.gold ? 620 : 0), f = o.gone !== null && late >= 0 ? 7 : o.gone !== null ? 6 : on < 166 ? Math.floor(on / 83) : on < 556 ? Math.min(4, 2 + Math.floor((on - 166) / 130)) : 4 + Math.floor(on / 240) % 2, s = Math.max(0, late) / 1000;
    blit(ctx, BK_PIC.page, f * 48, row * 60, 48, 60, o.x - 150 * s - 24, o.y - 40 * s - 30);
  }; return bdAdd(o);
}
function bkOnce(name, w, h, ax, ay, n, row, ms, x, y, late = 0, over = false) { const g0 = cb.g + late; x = Math.round(x); y = Math.round(y); bdAdd({ duel: 'once', y, over, until: g0 + n * ms, draw: ctx => { if (cb.g >= g0) blit(ctx, BK_PIC[name], Math.floor((cb.g - g0) / ms) * w, row * h, w, h, x - ax, y - ay); } }); }          // a row of drawings, one after another, and gone
const bkBurns = (x, y, gold, tall, late = 0) => { if (x < CB.L + 6 || x > CB.R - 6 || y < 50 || y > 299 || avPost(x, y, 5, 3)) return; if (tall) bkOnce('blaze', 40, 64, 20, 58, 6, gold ? 1 : 0, 75, x, y, late); else bkFlame(x, y, gold, late); };             // (on the snow, and nowhere else)
const bkFlame = (x, y, gold, late = 0) => bkOnce('flame', 20, 32, 10, 28, 6, gold ? 1 : 0, 75, x, y, late), bkClang = (x, y) => bkOnce('clang', 104, 88, 52, 48, 6, 0, 58, x, y, 0, true);
const bkSpeaks = (e, text, holds) => { bkSays(e.x, e.y - 98, text, holds); };
function bkSays(x, y, text, holds = 1100, theirs = false) {             // the few words that he says: they come letter by letter, stand there, and the wind has them
  for (const o of bkAll('word')) o.until = cb.g; const g0 = cb.g, at = []; let long = 0; for (const c of text) { at.push(long); long += c === ' ' ? 3 : BK_LONG[BK_LETTERS.indexOf(c)] + 2; } x = Math.round(bdHeld(x - long / 2, CB.L + 6, CB.R - 6 - long)); y = Math.round(Math.max(21, y));
  bdAdd({ duel: 'word', over: true, until: g0 + text.length * 90 + holds + 400, draw: ctx => { for (let i = 0; i < text.length; i++) {
    const ms = cb.g - g0 - i * 45, late = ms - holds - (text.length - i) * 12; if (ms < 0 || late > 320 || text[i] === ' ') continue; const dx = late > 0 ? -0.0009 * late * late : 0, dy = (ms < 60 ? 2 : 0) + (late > 0 ? -0.00025 * late * late + 2 * Math.sin(late * 0.02 + i) : 0); blit(ctx, BK_PIC.word, BK_LETTERS.indexOf(text[i]) * 12, theirs ? 14 : 0, 12, 14, x + at[i] - 2 + dx, y + dy); } } });
}

// ---- the ground: night, and snow. It is trodden down where they walk, and it snows into the prints
function bkSnow(path = BK_PIC.snow) {
  const p = Object.assign(document.createElement('canvas'), { width: CB.W, height: CB.H }).getContext('2d'), S = { laid: false, prints: [], steps: new Map() }, lay = ([x, y, w], half, deep = 1) => { for (let j = -deep; j <= deep; j++) { const r = deep > 1 ? Math.round(w * Math.sqrt(1 - (j / (deep + 0.4)) ** 2)) : w > 1 && j ? w - 1 : w; p.drawImage(img(path), half * 640 + x + 200 - r, y + j, 2 * r + 1, 1, x - CB.L - r, y + j, 2 * r + 1, 1); } };
  S.treads = (x, y, w) => { if (S.laid && x > CB.L + 4 && x < CB.R - 5 && y > 36 && y < CB.H - 2) { S.prints.push([x, y, w, cb.g]); lay(S.prints.at(-1), 1); } };
  S.turns = (x, y, r) => { if (S.laid && y > 36) lay([Math.round(x), Math.round(y), Math.round(r)], 1, Math.max(1, Math.floor(r * 0.6))); };             // (a round spot of the other half, for good)
  S.clears = there => { S.prints = S.prints.filter(q => { const goes = there(q[0], q[1]); if (goes) lay(q, 0); return !goes; }); };
  S.seen = () => { const im = img(path); if (!S.laid && ready(im)) { S.laid = true; p.drawImage(im, CB.L + 200, 0, CB.W, CB.H, 0, 0, CB.W, CB.H); } while (S.prints.length && cb.g - S.prints[0][3] > BK_COLD) lay(S.prints.shift(), 0); return S.laid ? p.canvas : null; }; return S;
}
function bkTreads(who, every, apart, wide, S = bkOf().snow) {           // one print after the other, left and right
  const last = S.steps.get(who) ?? [who.x, who.y, 1], dx = who.x - last[0], dy = who.y - last[1]; if (S.steps.has(who) && Math.hypot(dx, dy) < every) return; S.steps.set(who, [who.x, who.y, -last[2]]);
  const [ux, uy] = bdUnit(dx, dy); S.treads(Math.round(who.x + uy * apart * last[2]), Math.round(who.y - ux * apart * last[2] * 0.6), wide);
}
function bkFloor(ctx) {                                // over the floor, under everyone: the snow, the Frost Beacon, the circle, the journal, what is red, and where to stand
  const K = cb.duel; if (!K?.on) return; const snow = K.snow.seen(); cbPic(ctx, BK_PIC.peak); if (snow) ctx.drawImage(snow, CB.L, 0); blit(ctx, BK_PIC.beacon, Math.max(0, Math.floor(cb.g / 160) % 22 - 18) * 72, 0, 72, 72, 84, -12);
  for (const [x, y] of K.frost) { ctx.fillStyle = '#9ab8e4'; ctx.fillRect(x - 2, y - 1, 4, 2); ctx.fillStyle = '#eef8ff'; ctx.fillRect(x - 1, y - 1, 2, 1); }                    // what is left of him: frost, where he trod
  const things = cb.objs.filter(o => o.duel && o.floor && o.until > cb.g).sort((p, q) => p.layer - q.layer); for (const o of things) if (o.layer < 3) o.floor(ctx); if (!bkDark()) K.mark?.draw(ctx); for (const o of things) if (o.layer > 3) o.floor(ctx);
}
function bkFades(p, size, gone = cb.duel?.gone ?? 0) {  // the blizzard has him: pixel by pixel, in an even order
  if (gone <= 0) return; const D = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5], n = Math.ceil(gone * 16); p.globalCompositeOperation = 'destination-out'; p.fillStyle = bkFades[n] ??= (() => { const c = Object.assign(document.createElement('canvas'), { width: 4, height: 4 }), q = c.getContext('2d'); D.forEach((v, i) => { if (v < n) q.fillRect(i % 4, Math.floor(i / 4), 1, 1); }); return p.createPattern(c, 'repeat'); })(); p.fillRect(0, 0, size, size); p.globalCompositeOperation = 'source-over';
}

// ---- the end: nobody wins. He turns Lio's blow away, and Lio is on one knee; and what stops the next one is Thorga's shield
function bkEnds(e) {                                   // (gbScripted)
  const K = bkOf(), h = cb.hero, a = e.act = { kind: 'duel', A: { id: 'draw', name: 'nobody wins' }, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true }; e.scripted = true; e.hp = Math.round(e.max * BOSSES[e.boss].script.at); K.mark = null; K.still = false; bkLight(); K.page?.goes(); K.dial?.goes();
  for (const o of cb.objs) if (o.until > cb.g && !['sky', 'once', 'dial', 'page'].includes(o.duel)) { if (o.duel && o.goes) o.goes(); o.until = cb.g; } for (const o of cb.anims) if (o.loop || o.follow || o.until > cb.g + 300) o.until = cb.g + 200;           // (of Lio's own things, too: nothing burns or spins between the two of them now)
  K.side = h.x >= e.x ? 1 : -1; const [x, y] = avKept(K.side > 0 ? [CB.L + 76, 108, CB.R - 90, 236] : [CB.L + 90, 108, CB.R - 76, 236], e.x, e.y); K.goal = bkClear(x + BK_BESIDE * K.side, y + 2).map(Math.round); K.thrown = [h.x, h.y]; K.lio = { x: h.x, y: h.y - 2, cuts() {} };
  Object.assign(h, { held: { by: K.lio, until: Infinity }, seq: null, slide: null, knock: null, toss: null, ride: null, hidden: null, mode: null, hurtAt: -1e9, busyUntil: cb.g }); cb.charging = cb.down = null; cb.queued = false; cb.combo = 0; e.aim = K.side > 0 ? 0 : 180; e.stopUntil = 0; e.venom = e.burn = e.chill = e.static = e.dazzleUntil = 0; bkEnter(e, a, 'end_turns');
}
function bkClear(x, y) {                               // so near to there that none of them stands behind a column
  const s = bkOf().side, hides = (px, py) => avCols().some(c => Math.abs(px - c.x) < 17 && py < c.y1 + 1 && py > c.y1 - 32);
  for (const dy of [0, -14, 14, -28, 28, -42, 42, -56, 56]) if (y + dy >= 108 && y + dy <= 238 && !BK_STAND.some(([ox, oy]) => hides(x + ox * s, y + dy + oy))) return [x, y + dy]; return [x, y];
}
function bkKneels(act, f) { const h = cb.hero; h.aim = bkOf().side > 0 ? 180 : 0; h.face = dirOf8(h.aim); h.seq = act ? [[act, f, 1e9]] : null; h.t0 = cb.g; }
function bkFriend(name, off, ms = 0) {                 // out of the blizzard they run to where they are needed, and stand there
  const K = bkOf(), s = K.side, goal = avKept([CB.L + 12, 50, CB.R - 12, 296], K.goal[0] + off[0] * s, K.goal[1] + off[1]).map(Math.round), x0 = bdHeld(goal[0] + 140 * s, CB.L - 40, CB.R + 40), g0 = cb.g, o = { duel: 'friend', x: x0, y: goal[1], goal, fast: ms ? Math.abs(goal[0] - x0) / ms : 0.17, braced: false, held: false, runs: true };
  o.update = step => { const d = Math.hypot(o.goal[0] - o.x, o.goal[1] - o.y); o.runs = d > 0.5; if (!o.runs) { [o.x, o.y] = o.goal; return; } const px = Math.min(d, o.fast * step); o.wx = o.goal[0] - o.x; o.wy = o.goal[1] - o.y; o.x += o.wx / d * px; o.y += o.wy / d * px; };
  o.draw = ctx => {
    const px = Math.round(o.x), py = Math.round(o.y), row = !o.runs ? (s > 0 ? 1 : 2) : Math.abs(o.wx) >= Math.abs(o.wy) ? (o.wx < 0 ? 5 : 6) : o.wy < 0 ? 7 : 4; groundShadow(ctx, px, py);
    if (cb.g - g0 < 260) { const p = glPad('comes', 64, 56); blit(p, BK_FRIENDS[name], Math.floor(cb.g / 80) % 8 * 64, row * 56, 64, 56, 0, 0); bkFades(p, 64, 1 - (cb.g - g0) / 260); ctx.drawImage(p.canvas, px - 32, py - 46); return; }
    if (o.braced) blit(ctx, BK_PIC.guard, (o.held ? 1 : 0) * 64, (s > 0 ? 0 : 1) * 56, 64, 56, px - 32, py - 46); else blit(ctx, BK_FRIENDS[name], (o.runs ? Math.floor(cb.g / 80) % 8 : Math.floor(cb.g / 140) % 10) * 64, row * 56, 64, 56, px - 32, py - 46);
  }; K.friends.push(o); return bdAdd(o);
}
function bkEndsSo(e, a, step, ms, k, over) {
  const K = bkOf(), s = K.side, [gx, gy] = K.goal, next = st => bkEnter(e, a, st), lio = (x, y) => { K.lio.x = Math.round(x); K.lio.y = Math.round(y) - 2; }, him = gx - BK_REACHES * s, [thorga] = K.friends;
  switch (a.st) {
    case 'end_turns':                                  // he turns the blow away, and Lio with it
      if (!a.did && ms >= BK_STEP) { a.did = true; bkClang((e.x + K.thrown[0]) / 2, (e.y + K.thrown[1]) / 2 - 20); cb.shake = { from: cb.real, ms: 260, amp: 4 }; cbLog('He turns the blow away. Lio is on one knee'); }
      if (a.did) { const u = bdHeld((ms - BK_STEP) / 340, 0, 1), v = 1 - (1 - u) * (1 - u); lio(K.thrown[0] + (gx - K.thrown[0]) * v, K.thrown[1] + (gy - K.thrown[1]) * v); bkKneels(u < 1 ? 'hurt' : 'death', u < 1 ? 1 : 2); } if (over) { lio(gx, gy); next('end_comes'); } break;
    case 'end_comes': { bkKneels('death', 2); const d = Math.hypot(him - e.x, gy - 2 - e.y), px = Math.min(d, 0.06 * step); if (d > 1.5) { e.aim = Math.abs(him - e.x) > 12 || Math.abs(gy - 2 - e.y) > 12 ? bkSees(e, him, gy - 2) : s > 0 ? 0 : 180; e.x += (him - e.x) / d * px; e.y += (gy - 2 - e.y) / d * px; } if (over || d <= 1.5) { [e.x, e.y] = [him, gy - 2]; e.aim = s > 0 ? 0 : 180; next('end_raises'); } break; }
    case 'end_raises': if (!a.did && ms >= 400) { a.did = true; bkFriend('thorga', [-15, 1], BK_OWN.end_raises[0] - 400 + BK_STEP / 2); } if (over) { next('end_falls'); [thorga.x, thorga.y] = thorga.goal; thorga.runs = false; thorga.braced = true; } break;               // somebody comes running
    case 'end_falls':
      if (!a.did && ms >= BK_STEP / 2) { a.did = true; thorga.held = true; bkClang(thorga.x, thorga.y - 38); cb.shake = { from: cb.real, ms: 420, amp: 6 }; for (let i = 0; i < 8; i++) { const [x, y] = bkToward(45 * i); bkFlame(thorga.x + x * 26, thorga.y + y * 26, false, i * 20); } cbLog("...and Thorga's shield stops the next one"); }
      if (ms >= 700) e.x = Math.round(him - 12 * s * Math.min(1, (ms - 700) / 260));                       // and it throws him back a step
      if (ms >= 420 && K.friends.length === 1) { bkSays(thorga.x + 24 * s, thorga.y - 74, 'NOT TODAY.', 1000, true); bkFriend('wren', [25, -17]); bkFriend('coralie', [29, 11]); bkFriend('bramble', [4, -27]); }
      if (over) { thorga.braced = false; thorga.goal = [gx - 8 * s, gy + 20]; thorga.fast = 0.06; next('end_looks'); } break;
    case 'end_looks': if (over) next('end_taps'); break;                                                  // at the five of them, for a long moment
    case 'end_taps': e.x = Math.round(him + (-12 + 18 * bdHeld(ms / 400, 0, 1)) * s); if (!a.did && ms >= BK_STEP * 5) { a.did = true; cb.shake = { from: cb.real, ms: 80, amp: 1 }; bkFeet(gx, gy, s > 0 ? 4 : 0).ends(true, 2860); bkSpeaks(e, 'LEFT FOOT FORWARD.', 1700); bkKneels(null); cbLog(`${BOSSES[e.boss].name}: "Left foot forward."`); } if (over) next('end_waits'); break;              // and he puts it right
    case 'end_waits': if (over) { e.aim = 270; K.many = 190; K.wind = -84; next('end_goes'); } break;
    case 'end_goes':                                   // and back into the blizzard
      if (ms > 420) { const was = Math.floor(e.y / 9); e.y -= 0.04 * step; if (Math.floor(e.y / 9) !== was) K.frost.push([Math.round(e.x) + (was % 2 ? 4 : -4), Math.round(e.y)]); } K.gone = bdHeld((ms - 1100) / 1500, 0, 1);
      if (over) { K.many = 60; K.wind = -17; e.away = true; const g0 = cb.g, x = Math.round(him), y = Math.round(gy - 14); bdAdd({ duel: 'leaf', layer: 1, x, y, floor: ctx => { const u = bdHeld((cb.g - g0) / 1500, 0, 1); blit(ctx, BK_PIC.page, 6 * 48, 3 * 60, 48, 60, x - 24 + Math.round(9 * Math.sin(u * 9) * (1 - u)), y - 30 - 90 * (1 - u)); } }); next('end_gone'); } break;               // and where he stood something comes down out of the snow: page 8
    case 'end_gone': if (over && !a.did) { a.did = true; cb.hero.held = null; K.lio = null; cbKill(e, {}); } break;
  }
}

// ---- the demo's Lio: into the footprints, mostly; else out of what is red; and at him when he is open
function bkBot(h) {
  const K = cb.duel, e = K && bkIt(); if (!e) return false; const a = bkAct(e), st = a?.st, looks = () => { cb.move = [0, 0]; if (!h.seq) { h.aim = angTo(h, e); h.face = dirOf8(h.aim); } return true; }, to = (x, y) => { cb.move = bdUnit(x - h.x, y - h.y); return true; }, may = () => cb.steps > 0 && cb.g - cb.lastStep > 400;
  if (e.dead || e.scripted) { cb.move = [0, 0]; return true; } if (e.outside || ['salutes', 'traces', 'shakes', 'stalks', 'prowls'].includes(st) && !cb.shots.some(s => !s.done)) return looks();
  const o = bkAll('feet').filter(q => q.left && q.gone === null && Math.hypot(q.x - h.x, q.y - h.y) / 0.064 <= q.left() + (may() ? 330 : 90)).sort((p, q) => p.left() - q.left())[0]; if (o) o.knows ??= Math.random() < 0.84;
  if (o?.knows) {
    const d = Math.hypot(o.x - h.x, o.y - h.y), left = o.left(); if (d > 3) { if (d / 0.064 > left + 80 && may() && !cbMoves().step.backwards) { to(o.x, o.y); cbStep(); return true; } return to(o.x, o.y); }
    looks(); if (left > 760 && cb.g >= cb.botNext && !h.seq && (!cbMelee() || dist(h, e) < 26)) { cb.botNext = cb.g + 300; cbTap(); } return true;
  }
  const red = bkAll('flare').filter(q => !q.gold).flatMap(q => [q.lane?.holds, (x, y) => lcFar(x, y, q.x, q.y) < 20]).filter(Boolean); if (K.mark && K.mark.landed === null) red.push(K.mark.holds);
  const near = (x, y) => [[0, 0], [5, 0], [-5, 0], [0, 4], [0, -4]].some(([dx, dy]) => red.some(is => is(x + dx, y + dy)));
  if (red.length && near(h.x, h.y)) {                  // the nearest place that is not red
    let best = null, least = 1e9; for (let i = 0; i < 24; i++) for (const r of [10, 18, 28, 40, 54, 70, 90, 120, 150]) { const [ux, uy] = uv(i * 15), x = h.x + ux * r, y = h.y + uy * r; if (r < least && !blocked(x, y, 5) && !near(x, y)) { least = r; best = [x, y]; } } if (best && least > 24 && may()) { to(...best); cbStep(); return true; } return best ? to(...best) : looks();
  }
  return false;
}
