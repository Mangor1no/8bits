// Keeper of the Light preview page: the Siren of Grey Water's moves: what she sings, the water does, and one blow turns back whatever her
// song carries. The last stroke of a refrain is no note: she swings her flag round her with both hands, and does it again whenever she
// comes to herself after a daze. The same moves as in the game, with its times and measures (game/scripts/actors/siren.gd, sung.gd; pictures:
// art/src/handdrawn/siren/things.py). Lio walks here at 64 px a second, there at 76: what he has to outrun is slower here by as much.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const SG_SHAPES = ['refrain', 'tail', 'lure', 'figure', 'undertow', 'voices'];
const SG_PIC = Object.fromEntries(['tide', 'rock', 'reef', 'note', 'spout', 'jet', 'splash', 'shade', 'fin', 'boat', 'wreck', 'choir', 'swell'].map(k => [k, `enemies/siren-${k}.png`]));
// her states: ms in the first and the second half of the fight, the action, and which of its drawings are up over that time (null: it loops)
const SG_OWN = {
  floods: [1150, 1150, 'idle', null], laps: [1500, 1500, 'idle', null], leaps: [664, 664, 'leap', [0, 1, 2, 3, 4, 5, 6, 7]], sings: [0, 0, 'beat', null],
  takes: [790, 640, 'sweep_windup', [0, 1, 2, 3]], sweeps: [498, 498, 'sweep', [0, 1, 2, 3, 4, 5]],
  coils: [664, 540, 'slap_windup', [0, 1, 2, 3]], slaps: [498, 498, 'slap', [0, 1, 2, 3, 4, 5]],
  draws: [664, 540, 'sing_windup', [0, 1, 2, 3]], beckons: [1080, 900, 'sing_windup', [0, 1, 2, 3]], lures: [9500, 9500, 'sing', null], holds: [0, 0, 'sing', null], calls: [1328, 1328, 'sing', null],
  dives: [498, 498, 'dive', [0, 1, 2, 3, 4, 5]], swims: [1500, 1100, 'idle', null], strikes: [760, 640, 'idle', null], bursts: [249, 249, 'leap', [0, 1, 2]], falls: [249, 249, 'dive', [3, 4, 5]],
  flies: [747, 747, 'leap', [2, 2, 3, 3, 4, 4, 5, 6, 7]], dazed: [2500, 2200, 'daze', null],
};
const SG_UNDER = ['floods', 'laps', 'swims', 'strikes'], SG_AWAY = [...SG_UNDER, 'leaps', 'dives', 'bursts', 'falls', 'flies'];      // she is under the water; and no blow finds her
const SG_EVERY = { slap: [2300, 1900], lure: [24000, 21000], hold: [19000, 16000], dive: [16000, 13000], choir: [15000, 15000] };
const SG_STEP = 83, SG_SPOTS = [[120, 104], [33, 200], [207, 246]];          // ms: a drawing; and where her rock comes up
const SG_BEAT = [415, 332], SG_LEAD = 380;             // ms; and from the flag's going up to its first stroke
const SG_TUNES = [[[0, 1, 2, 3], [0, 1, 3, 4], [0, 2, 3, 4], [0, 1, 2, 4]], [[0, 1, 2, 4, 5, 6], [0, 1, 3, 4, 6, 7], [0, 2, 3, 4, 5, 6], [0, 1, 2, 3, 4, 6]]];
const SG_CHORD = [3, 3], SG_APART = 48;                // so many notes with one stroke, side by side in a line; px from one to the next
const SG_OFF_KEY = [5, 8], SG_STINGS = 0.015, SG_CAUGHT = 0.03;          // so many of her notes come back, and she loses the tune; of her HP, each; and when he has her by the flag
const SG_HIGH = 27, SG_WIDE = 25, SG_STANDS = 17;      // px: a note over its ring; that ring; the water while it stands
const SG_TAIL = 44, SG_SLAP = 42, SG_PULL = 0.039, SG_REEF = 84, SG_CRASHES = 54;             // px: her tail comes down so far ahead, on a ring so wide; px a ms; so far from her rock the reef reaches; a boat's planks
const SG_TEETH = [[42, 6, 0.4], [70, 11, 0]];          // its rocks: px from hers, how many, and from where on they stand round it
const sgReef = () => SG_REEF + 10 * sgOf().lost;       // (each boat that is wrecked makes it wider)
const SG_ROUND = [58, 80], SG_SWELL = { first: 40, each: 19, step: 98, n: 9, half: 34, deep: 11, runs: 178 };                    // the last stroke of a refrain: her flag sweeps so wide round her, so many degrees to each side; and its wave: px over the ground, ms from one drawing to the next
const SG_SWIM = 0.128, SG_ORBIT = 60, SG_UPS = 40, SG_THROAT = 49;
const SG_FILLS = [900, 740], SG_LAST = [2350, 2050], SG_HOLE = 47, SG_LOUD = 0.15;            // ms from one leap of the water to the next as she holds a note, and to the last; px: there it is still then
const SG_DIVES = [1, 1, 0.8, 0.4, 0.1, 0], SG_DIES = [1, 1, 1, 0.9, 0.6, 0.2, 0, 0];         // how much of the rock there still is in each drawing as she dives, and as she falls
const SG_DEEP = [4, 6, 4];                             // px that he stands in the water: grey, dark, clear
const SG_ISLES = [[-71, 176, 36, 36], [-77, 280, 35, 35], [282, 194, 34, 36], [270, 308, 38, 30]];           // the grass in the temple's floor (as a column is given: x, its foot, how wide, how high): the water doesn't reach over it
const sgOnIsle = (x, y) => SG_ISLES.some(([ix, iy, w, h]) => x >= ix && x < ix + w && y > iy - h && y <= iy);
const SG_LINE = '#181632', SG_VOICE = '#74e8d4', SG_BRIGHT = '#dafff0', SG_FOAM = '#b8e6dc', SG_FAR = '#78a8b4';
const sgOf = () => cb.song ??= { on: false, again: {}, plain: true, count: 0, off: 0, lit: 0, lost: 0, way: 0, born: null, water: 0, next: 0, turned: null, middle: null, far: null, rings: [], stones: [], draws: 0, wants: 0,
  last: [-99, -99], step: null, rock: { x: 120, y: 104, up: 0 }, ring: null, figure: null, stave: null };
const sgHer = () => cb.enemies.find(o => o.boss && BOSSES[o.boss].sea);
const sgHalf = e => e.phase > 1 ? 1 : 0, sgLong = (e, st) => SG_OWN[st][sgHalf(e)];
const sgAll = k => cb.objs.filter(o => o[k] && o.until > cb.g);              // her notes, boats, voices
const sgMove = id => gbAbility(BOSSES[sgHer().boss], id);
const sgInside = (x, y) => lcInside(bdHeld(x, CB.L + 14, CB.R - 14), bdHeld(y, 50, 288));                 // there, or as near to it as one can walk
const sgNear = e => Math.hypot((cb.hero.x - e.x) / 76, (cb.hero.y - e.y) / 40);              // under 1: her tail gets as far
const sgBent = (a, b) => Math.atan2(Math.sin(b - a), Math.cos(b - a));      // from one way to another, the short way round
const sgStrong = () => { const K = sgOf(); return bdHeld(1 - 0.3 * K.lit + 0.12 * K.lost, 0.25, 1.3); };
const sgShown = a => a?.kind === 'song' && ['laps', 'swims', 'strikes'].includes(a.st);      // her shadow under the water, and her flag over it

// ---- her moves
function sgNext(e) {                                   // by turns: a refrain, then something else; and her tail for who comes close
  const K = sgOf(), ready = k => cb.g >= (K.again[k] ?? 0); if (sgNear(e) < 1 && ready('slap')) return 'slap';
  const may = ['lure', 'hold', 'dive', 'choir'].filter(k => ready(k) && (k !== 'choir' || sgHalf(e) && !sgAll('voice').length)).sort((p, q) => K.again[p] - K.again[q]);
  return may.length && K.plain ? may[0] : 'refrain';
}
function sgStart(e, A) {
  const K = sgOf(), a = e.act = { kind: 'song', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true };
  if (!K.on) { sgBegins(e, a); return; }
  if (sgHalf(e) && K.next < 1) sgTurns(1, e.x, e.y);   // the tide is high, and she isn't alone in it
  sgTakes(e, a, A.id === 'refrain' ? sgNext(e) : A.id);
}
function sgTakes(e, a, id) {
  const K = sgOf(), p = sgHalf(e); a.A = sgMove(id); K.ring = null; K.plain = id === 'refrain' || id === 'slap' && K.plain; if (SG_EVERY[id]) K.again[id] = cb.g + SG_EVERY[id][p];
  if (id === 'refrain') sgRefrain(e, a);
  else if (id === 'slap') {
    const h = cb.hero, d = glDir(Math.atan2((h.y - e.y) / LC_FLAT, h.x - e.x) * 180 / Math.PI), t = d * Math.PI / 4; e.aim = d * 45; sgEnter(e, a, 'coils'); K.ring = lcDisc(Math.round(e.x + Math.cos(t) * SG_TAIL), Math.round(e.y + Math.sin(t) * LC_FLAT * SG_TAIL), SG_SLAP);
  } else if (id === 'dive') { a.passes = p ? 3 : 2; a.spin = Math.random() < 0.5 ? -1 : 1; a.had = false; sgEnter(e, a, 'dives'); }
  else if (id === 'lure') { K.lit = K.lost = 0; K.ring = lcDisc(Math.round(e.x), Math.round(e.y), SG_REEF); sgTeeth(e); sgEnter(e, a, 'beckons'); }
  else sgEnter(e, a, id === 'choir' ? 'calls' : 'draws');
}
function sgBegins(e, a) {                              // grey water runs in over the floor, and something swims in it
  const K = sgOf(), g = cb.g; K.on = true; K.born = g; K.again = { slap: 0, lure: g + 6000, hold: g + 15000, dive: g + 25000, choir: 0 };           // one after another
  for (const [px, py, pw, ph] of lcBoxes()) K.stones.push([Math.round(px + pw / 2), Math.round(py - ph / 2) + 1, 13]);
  e.view = e.want = 2; e.aim = 90; K.step = cb.lastStep; sgEnter(e, a, 'floods');
  bdAdd({ y: 0, draw: () => {}, update: step => {
    const h = cb.hero; K.draws = K.draws < K.wants ? Math.min(K.wants, K.draws + 0.0016 * step) : Math.max(K.wants, K.draws - 0.0016 * step);
    if (sgDeep() && Math.hypot(h.x - K.last[0], h.y - K.last[1]) > 12) { K.last = [h.x, h.y]; sgRipple(h.x, h.y); }          // a ring for every step
    if (cb.lastStep !== K.step) { K.step = cb.lastStep; if (sgDeep()) sgRipple(h.x, h.y, 18); }
    if (!e.dead) return;
    const f = Math.floor(Math.max(0, cb.g - e.diedAt) / SG_STEP); K.rock.up = SG_DIES[Math.min(7, f)]; if (f >= 4 && !K.fell) { K.fell = true; sgSplash(e.x, e.y + 2); }
    if (f >= 8 && K.next < 2) { sgTurns(2, e.x, e.y); K.stones.push([Math.round(e.x), Math.round(e.y) + 2, 24]); }            // clear water, from where she lies outward
  } });
  bdAdd({ sortY: () => K.rock.y - 0.5, draw: ctx => { const f = Math.round(K.rock.up * 8); if (f) blit(ctx, SG_PIC.rock, (f < 8 ? f - 1 : 8 + Math.floor(cb.g / 166) % 4) * 76, 0, 76, 56, Math.round(K.rock.x) - 38, Math.round(K.rock.y) - 40); } });
  const fin = bdAdd({ aims: () => sgShown(e.act), near: () => sgShown(e.act) ? fin : { x: -999, y: -999 }, struck: () => sgCaught(e),          // the white flag. Who strikes it has her
    update: () => { fin.x = Math.round(e.x + Math.cos(K.way) * 16); fin.y = Math.round(e.y + Math.sin(K.way) * LC_LEAN * 16); },
    draw: ctx => { if (sgShown(e.act)) blit(ctx, SG_PIC.fin, Math.floor(cb.g / SG_STEP) % 4 * 40, glDir(K.way * 180 / Math.PI) * 44, 40, 44, fin.x - 20, fin.y - 34); } });
  fin.update();
}
function sgEnter(e, a, st) { a.st = st; a.g0 = cb.g; a.did = false; a.dazed = st === 'dazed'; e.since = cb.g; e.away = SG_UNDER.includes(st); e.outside = SG_AWAY.includes(st); }
function sgRests(e, a, ms) { sgQuiet(); e.away = e.outside = false; a.end = cb.g; a.rest = ms; }
function sgQuiet() { const K = sgOf(); K.ring = K.fan = null; K.wants = 0; K.stave = null; for (const o of sgAll('tooth')) o.goes(); }
function sgStep(e, step) {                             // one step of a move; at its end she rests (gbStep)
  const K = sgOf(), a = e.act, h = cb.hero, p = sgHalf(e), ms = cb.g - a.g0, all = sgLong(e, a.st), k = all ? Math.min(1, ms / all) : 1, over = ms >= all, next = st => sgEnter(e, a, st);
  const rest = BOSSES[e.boss].rest[p], looks = () => { e.aim = angTo(e, h); }, faces = () => { e.aim = 90; e.view = e.want = 2; };
  switch (a.st) {
    case 'floods': if (over) { e.x = -54; e.y = 66; K.way = 0.6; a.spin = 1; next('laps'); } break;
    case 'laps': sgSwims(e, a, 120, 176, 140, 0.26, step); if (over) { [e.x, e.y] = SG_SPOTS[0]; faces(); next('leaps'); sgSplash(e.x, e.y + 2); } break;
    case 'leaps': K.rock.up = [0, 0.25, 0.7, 1, 1, 1, 1, 1][Math.min(7, Math.floor(k * 8))]; if (over) sgRests(e, a, 500); break;
    case 'sings': looks(); sgSings(e, a, ms); break;
    case 'takes': K.fan.fill = k; if (over) next('sweeps'); break;
    case 'sweeps': if (!a.did && ms >= SG_STEP) { a.did = true; sgSweeps(e, a); } if (over) sgRests(e, a, rest); break;
    case 'coils': K.ring.fill = k; if (over) next('slaps'); break;
    case 'slaps': if (!a.did && ms >= SG_STEP) { a.did = true; sgSlaps(e, a); } if (!over) break; if (a.sang && sgAll('note').length) { const at = a.sang; a.A = sgMove('refrain'); next('sings'); a.g0 = at; K.ring = null; } else sgRests(e, a, rest / 2); a.sang = null; break;          // (and she takes up her song where it is by now)
    case 'draws': looks(); if (over) { K.figure = { x: e.x, y: e.y, beats: sgShapes(e), i: 0, at: cb.g, landed: null, did: false }; next('holds'); } break;
    case 'beckons': looks(); K.ring.fill = 0.5 * k; if (over) sgLures(e, a); break;
    case 'lures': looks(); sgPulls(e, a, ms, step, rest); break;
    case 'holds': sgHeld(e, a); break;
    case 'calls': looks(); if (!a.did && k > 0.3) { a.did = true; sgCalls(e); } if (over) sgRests(e, a, rest); break;
    case 'dives': K.rock.up = SG_DIVES[Math.min(5, Math.floor(k * 6))]; if (!a.did && ms >= 2 * SG_STEP) { a.did = true; sgSplash(e.x, e.y + 2); } if (over) { K.rock.up = 0; K.way = Math.random() * 6.283; next('swims'); } break;
    case 'swims':
      sgSwims(e, a, h.x, h.y, SG_ORBIT, SG_SWIM, step);
      if (over) { a.from = [e.x, e.y]; a.goal = sgInside(...bdAhead(h, 250)); next('strikes'); K.ring = lcDisc(...a.goal.map(Math.round), SG_UPS); } break;
    case 'strikes':
      K.way += sgBent(K.way, Math.atan2((a.goal[1] - a.from[1]) / LC_LEAN, a.goal[0] - a.from[0])) * Math.min(1, step * 0.009); K.ring.fill = k; [e.x, e.y] = [0, 1].map(i => a.from[i] + (a.goal[i] - a.from[i]) * k * k);
      if (over) {
        faces(); next('bursts'); K.ring.landed = cb.g; cb.shake = { from: cb.real, ms: 240, amp: 4 }; sgSplash(e.x, e.y + 2); sgCrown(e.x, e.y, SG_UPS - 9, 9);
        const [gx, gy] = a.goal; if (sgHarms(a.A.name, (x, y) => lcFar(gx, gy, x, y) <= SG_UPS, a.A.dmg, gx, gy + (Math.hypot(h.x - gx, h.y - gy) > 2 ? 1 : -4)) === 'hurt') h.toss = { g0: cb.g, ms: 520, hgt: 34 };       // up he goes
      } break;
    case 'bursts': if (over) { if (--a.passes <= 0) sgFlies(e, a); else { next('falls'); sgSplash(e.x, e.y + 2); } } break;
    case 'falls': if (over) next('swims'); break;
    case 'flies': {
      const up = Math.min(1, k * 9 / 4); [e.x, e.y] = [0, 1].map(i => a.from[i] + (a.goal[i] - a.from[i]) * up); e.gbLift = Math.round(120 * up * (1 - up)); K.rock.up = up;
      if (up >= 1 && !a.did) { a.did = true; cb.shake = { from: cb.real, ms: 160, amp: 2 }; sgRipple(...a.goal, 40); }
      if (over) { if (a.had) next('dazed'); else sgRests(e, a, rest); }
    } break;
    case 'dazed': if (over) sgTurnsHer(e, a); break;                      // she comes to herself again, and the first thing she does is swing that flag
  }
  if (K.rock.up > 0) [K.rock.x, K.rock.y] = a.st === 'flies' ? a.goal : [e.x, e.y];
}
function sgPose(e, a, t = cb.g) {                      // which of her drawings is up: [action, drawing]
  const [, , act, seen] = SG_OWN[a.st], ms = Math.max(0, t - a.g0); if (a.st === 'sings') return [act, sgBeats(a, ms)];
  if (!seen) { const [, n, d] = BOSSES[e.boss].anims[act]; return [act, Math.floor(ms / d) % n]; }
  return [act, seen[Math.min(seen.length - 1, Math.floor(ms / sgLong(e, a.st) * seen.length))]];
}
function sgHarms(what, inside, dmg, x, y, px = 26) {   // x, y: where from; px: so far it throws him
  const h = cb.hero, was = h.hurtAt; if (!inside(h.x, h.y) && !cb.stepFrom) return false; if (!cbStrikeHero(sgHer(), inside, what, dmg)) return false;
  if (h.hurtAt === cb.g && was !== cb.g) { cbHeroStruck({ x, y }, null, dmg); h.knock.v = px; return 'hurt'; } return true;
}

// ---- the Refrain: each stroke of her flag sends out a note; a bar later the water leaps up under them, in the same order and to the same beat
function sgRefrain(e, a) {
  const K = sgOf(), p = sgHalf(e), beat = SG_BEAT[p], tune = a.tune = SG_TUNES[p][Math.floor(Math.random() * SG_TUNES[p].length)]; a.bar = tune.at(-1) + 2; a.out = 0; a.turn = Math.floor(Math.random() * 4) * Math.PI / 4; K.off = 0;
  a.strokes = [...tune.map(n => SG_LEAD + n * beat), ...tune.map(n => SG_LEAD + (n + a.bar) * beat)]; sgEnter(e, a, 'sings');
  sgAll('voice').forEach((v, i) => { v.sings = tune.filter((_, j) => j >= i && (j - i) % 2 === 0).map(n => { const at = cb.g + SG_LEAD + (n + a.bar) * beat; return [at, at + 4 * beat]; }); });         // they sing it after her, by turns, as the water answers her
}
function sgSings(e, a, ms) {
  const K = sgOf(), n = a.tune.length; while (a.out < n && ms >= a.strokes[a.out]) { a.out++; sgChord(e, a.out > 1, a.turn + a.out * Math.PI / 4).forEach((q, i) => sgNote(e, ...lcPut(e, 9, -24, 0), 46 + 7 * i, cb.g + a.bar * SG_BEAT[sgHalf(e)], q)); sgRipple(e.x, e.y, 30); }
  if (a.out < n) return;
  if (ms >= a.strokes.at(-1) + 260 && !sgAll('note').length) sgTurnsHer(e, a);
  else if (ms >= a.strokes[n - 1] + 300 && sgNear(e) < 0.9 && cb.g >= K.again.slap) { a.sang = a.g0; sgTakes(e, a, 'slap'); }          // her song goes on without her
}
function sgTurnsHer(e, a) {                            // its last stroke is no note: she takes the flag in both hands, and swings it back
  const K = sgOf(), h = cb.hero; a.way = glDir(Math.atan2((h.y - e.y) / LC_LEAN, h.x - e.x) * 180 / Math.PI) * 45; e.aim = a.way; sgEnter(e, a, 'takes'); K.ring = null; K.fan = kgFan(e.x, e.y, SG_SWELL.runs, a.way, SG_SWELL.half);
}
const sgRound = (x0, y0, x, y, deg) => Math.abs(angDiff(Math.atan2((y - y0) / LC_LEAN, x - x0) * 180 / Math.PI, deg));
function sgSweeps(e, a) {                              // round it comes, low over the water, and a broad wave runs out before it
  const [r, half] = SG_ROUND, A = sgMove('refrain'), x0 = Math.round(e.x), y0 = Math.round(e.y); sgOf().fan.landed = cb.g; cb.shake = { from: cb.real, ms: 220, amp: 3 }; sgRipple(x0, y0, 60);
  new SgSwell(e, x0, y0, a.way); sgHarms(A.name, (x, y) => lcFar(x0, y0, x, y) < r && sgRound(x0, y0, x, y, a.way) < half, A.dmg, x0, y0, 36);
}
class SgSwell {                                        // a bow of it runs out from her rock, and thins out. Behind a column it breaks
  constructor(e, x0, y0, way) { Object.assign(this, { swell: true, sung: true, e, x0, y0, way, g0: cb.g, had: false, until: Infinity }); this.update(); bdAdd(this); }
  goes() { this.until = cb.g; }
  sortY() { return this.y; }
  crest() { return SG_SWELL.first + SG_SWELL.each * (cb.g - this.g0) / SG_SWELL.step; }
  holds(x, y) { return Math.abs(lcFar(this.x0, this.y0, x, y) - this.crest()) <= SG_SWELL.deep && sgRound(this.x0, this.y0, x, y, this.way) <= SG_SWELL.half && !lcBoxes().some(c => sgCuts(c, 2, 3, this.x0, this.y0, x, y)); }
  update() {
    const f = this.f = Math.floor((cb.g - this.g0) / SG_SWELL.step), t = this.way * Math.PI / 180, r = SG_SWELL.first + SG_SWELL.each * f; if (f >= SG_SWELL.n) return this.goes();
    this.x = Math.round(this.x0 + Math.cos(t) * r); this.y = Math.round(this.y0 + Math.sin(t) * r * LC_LEAN); if (!this.had && !this.e.dead && f < SG_SWELL.n - 1) this.had = !!sgHarms(sgMove('refrain').name, (x, y) => this.holds(x, y), sgMove('refrain').dmg, this.x0, this.y0, 36);
  }
  draw(ctx) { ctx.save(); ctx.beginPath(); ctx.rect(CB.L, 36, CB.W, 268); ctx.clip(); blit(ctx, SG_PIC.swell, this.f * 236, this.way / 45 * 176, 236, 176, this.x - 118, this.y - 92); ctx.restore(); }                    // (not over the wall)
}
function sgBeats(a, ms) {                              // the flag goes up, and down, and back, however long the beat is
  const last = a.strokes.filter(s => s <= ms).at(-1) ?? -9999, next = a.strokes.find(s => s > ms) ?? 9999;
  return next - ms <= SG_STEP ? 2 : ms - last < SG_STEP ? 3 : next - ms <= 2 * SG_STEP ? 1 : ms - last < 2 * SG_STEP ? 4 : next < 9999 ? 0 : 5;
}
function sgSpot(e, ahead, taken = []) {                            // where he is, or is about to be, or beside that: not where another one hangs
  const h = cb.hero, [hx, hy] = ahead ? bdAhead(h, 400) : [h.x, h.y]; let best = sgInside(Math.round(hx), Math.round(hy)), room = -1e9;
  for (let i = 0; i < 22; i++) {
    const t = Math.random() * 6.283, d = i ? 24 + Math.random() * (6 + 5 * i) : 0, q = sgInside(Math.round(hx + Math.cos(t) * d), Math.round(hy + Math.sin(t) * d * LC_LEAN));
    const least = Math.min(lcFar(...q, e.x, e.y) - 14, ...sgAll('note').map(o => lcFar(...q, ...o.goal)), ...taken.map(g => lcFar(...q, ...g))); if (least >= SG_APART) return q; if (least > room) { room = least; best = q; }
  }
  return best;
}
function sgChord(e, ahead, turn) {                     // three of them with one stroke, side by side in a line, and the next stroke's line lies another way
  const res = [sgSpot(e, ahead)], [x, y] = res[0], hung = sgAll('note').map(o => o.goal), n = SG_CHORD[sgHalf(e)];
  for (let j = 0; j < 4 && res.length < n; j++) for (const s of [1, -1, 2, -2]) {
    const t = turn + j * Math.PI / 4, q = [Math.round(x + Math.cos(t) * s * SG_APART), Math.round(y + Math.sin(t) * s * SG_APART * LC_LEAN)], [ix, iy] = sgInside(...q); if (res.length >= n || Math.hypot(ix - q[0], iy - q[1]) > 3) continue;
    if (lcFar(...q, e.x, e.y) > 40 && [...hung, ...res].every(g => lcFar(...q, ...g) > SG_APART - 3)) res.push(q);
  }
  while (res.length < n) res.push(sgSpot(e, ahead, res));         // (no room for a line there: wherever there is some)
  return res;
}
function sgNote(e, x0, y0, high, due, goal) {          // it hangs over its ring; then the water leaps up there, unless a blow has sent it back to her
  if (e.dead) return; const K = sgOf(), g0 = cb.g, o = { note: true, sung: true, goal, due, kind: K.count++ % 3, x: x0, y: y0, up: high, gold: null, turned: false, white: -1, ring: lcDisc(...goal, SG_WIDE) };
  let from = goal, was = high; o.goes = () => { o.until = cb.g; }; o.aims = () => o.gold === null && !o.risen && cb.g - g0 > 180; o.near = () => o.aims() ? o : { x: -999, y: -999 };
  o.update = () => {
    const g = cb.g;
    if (o.gold !== null) {                             // the wrong way round: back it goes
      const k = Math.min(1, (g - o.gold) / 380), s = k * k; o.x = from[0] + (e.x - from[0]) * s; o.y = from[1] + (e.y + 1 - from[1]) * s; o.up = was + (SG_THROAT - was) * s + 16 * Math.sin(Math.PI * k);
      if (k >= 1) { o.goes(); sgStung(e); } return;
    }
    const k = Math.min(1, (g - g0) / 300), s = 1 - (1 - k) * (1 - k); o.x = x0 + (goal[0] - x0) * s; o.y = y0 + (goal[1] - y0) * s; o.up = high + (SG_HIGH - high) * k + 18 * Math.sin(Math.PI * k) + (k >= 1 ? 1.5 * Math.sin((g - g0) / 160) : 0);
    if (!o.landed) o.ring.fill = bdHeld((g - g0) / (due - g0), 0, 1);
    if (g >= due - SG_STEP && !o.risen) { o.risen = true; sgOnce('spout', 52, 88, 26, 74, ...goal); sgCrown(...goal, SG_WIDE - 9, 6); }                     // the water swells,
    if (g >= due && !o.landed) { o.landed = true; o.ring.landed = g; sgRipple(...goal, 26); cb.shake = { from: cb.real, ms: 90, amp: 1 }; }          // and leaps
    if (o.landed && !o.did && g < due + 2 * SG_STEP) { const r = o.first ? SG_STANDS : SG_WIDE; o.first = true; const A = sgMove('refrain'); o.did = !!sgHarms(A.name, (x, y) => lcFar(...goal, x, y) <= r, A.dmg, ...goal, 12); }
    if (g >= due + 3 * SG_STEP) o.goes();
  };
  o.struck = () => { if (!o.aims()) return; o.gold = cb.g; o.white = cb.g + 50; from = [o.x, o.y]; was = o.up; o.ring.shown = false; o.turned = cb.hero.x > o.x; bdSparks(o.x, o.y - o.up, 7, 6, 6); cb.shake = { from: cb.real, ms: 80, amp: 1 }; };
  o.draw = ctx => {
    if (o.risen) return; const f = o.gold === null ? Math.floor((cb.g - g0) / 130) % 2 : 2 + Math.floor((cb.g - o.gold) / 66) % 2, x = Math.round(o.x) - 13, y = Math.round(o.y - o.up) - 15; groundShadow(ctx, o.x, o.y, 6.5, 2.5);
    if (cb.g < o.white) lcWhite(ctx, SG_PIC.note, f, o.kind, 26, 28, x, y); else if (!o.turned) blit(ctx, SG_PIC.note, f * 26, o.kind * 28, 26, 28, x, y);
    else { ctx.save(); ctx.translate(x + 26, y); ctx.scale(-1, 1); blit(ctx, SG_PIC.note, f * 26, o.kind * 28, 26, 28, 0, 0); ctx.restore(); }              // (it swings about as it is struck)
  };
  return bdAdd(o);
}
function sgFlare(x, y) { cbImpact('flare-hit', x - 3, y + 12); }   // (its light lies so far above the place it is given)
function sgStung(e) {                                  // one of her notes comes back
  if (e.dead || e.outside) return; const K = sgOf(); K.off++; sgFlare(e.x, e.y - SG_THROAT); cbHit(e, { what: 'Her own note', dmg: e.max * SG_STINGS, tier: 'light', el: CB_EL[cbStance()], src: [e.x, e.y + 6] });
  if (!e.dead && K.off >= SG_OFF_KEY[sgHalf(e)] && (!e.act || e.act.st === 'sings')) sgBreaks(e);
}
function sgBreaks(e) {                                 // she has lost the tune
  const K = sgOf(); K.off = 0; for (const o of sgAll('note')) if (o.gold === null) o.goes(); for (const o of sgAll('boat')) if (o.lit === null) o.goes(); sgQuiet(); cb.shake = { from: cb.real, ms: 220, amp: 3 }; sgRipple(e.x, e.y, 90);
  e.act ??= { kind: 'song', A: sgMove('refrain'), hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true }; cbLog(`${BOSSES[e.boss].name}: off-key · DAZED`); sgEnter(e, e.act, 'dazed');
}

// ---- Tail Slap
function sgSlaps(e, a) {
  const { x, y } = sgOf().ring, h = cb.hero; sgOf().ring.landed = cb.g; cb.shake = { from: cb.real, ms: 200, amp: 3 }; sgSplash(x, y + 3); sgCrown(x, y, SG_SLAP - 10, 9); sgRipple(x, y, 70);
  if (!sgHarms(a.A.name, (px, py) => lcFar(x, y, px, py) <= SG_SLAP, a.A.dmg, e.x, e.y) && lcFar(x, y, h.x, h.y) < 78 && !h.slide) h.knock = { ang: angTo(e, h), v: 26, ms: 260, until: cb.g + 260 };          // the wave of it
}

// ---- Siren Song: it draws him to the reef, and three fishing boats with him, their lanterns dark
function sgCuts([px, py, pw, ph], wide, high, ax, ay, bx, by) {               // that way leads through a column, or so near by
  const n = Math.ceil(Math.hypot(bx - ax, by - ay) / 2); for (let i = 0; i <= n; i++) { const x = ax + (bx - ax) * i / n, y = ay + (by - ay) * i / n; if (x > px - wide && x < px + pw + wide && y > py - ph - high && y < py + high) return true; } return false;
}
function sgTeeth(e) {                                  // the reef: black rocks that come up round hers, the near ones first; as the song ends they sink again
  const boxes = [...lcBoxes(), ...SG_ISLES]; let k = 0;
  for (const [r, n, from] of SG_TEETH) for (let i = 0; i < n; i++, k++) {
    const t = from + (i + 0.5 * hash01(k * 5 + 1)) / n * 6.283, far = r + 7 * hash01(k * 3 + 2), x = Math.round(e.x + Math.cos(t) * far), y = Math.round(e.y + Math.sin(t) * far * LC_LEAN), row = (k * 3 + (k >> 2)) % 5, g0 = cb.g + r * 5 + 160 * hash01(k + 9);
    if (x < CB.L + 12 || x > CB.R - 12 || y < 48 || y > 294 || boxes.some(([px, py, pw, ph]) => x > px - 9 && x < px + pw + 9 && y > py - ph - 3 && y < py + 6)) continue;
    const o = { tooth: true, sung: true, x, y, gone: null, sortY: () => y, goes: () => { if (o.gone === null) o.gone = cb.g; }, update: () => { if (o.gone !== null && cb.g - o.gone >= 6 * SG_STEP) o.until = cb.g; },
      draw: ctx => { let f = Math.floor((cb.g - g0) / SG_STEP); if (f < 0) return; f = o.gone !== null ? Math.min(f, 5) - Math.floor((cb.g - o.gone) / SG_STEP) : f < 6 ? f : 6 + (Math.floor(cb.g / 166) + k) % 4; if (f >= 0) blit(ctx, SG_PIC.reef, f * 44, row * 48, 44, 48, x - 22, y - 38); } };
    bdAdd(o); sgRipple(x, y, 16);
  }
}
function sgLures(e, a) {
  const K = sgOf(), h = cb.hero; sgEnter(e, a, 'lures'); K.stave = { from: [e.x, e.y - SG_THROAT], to: [e.x, e.y - SG_THROAT], born: cb.g };
  const starts = [[-60, 80], [-58, 114], [-60, 208], [-22, 282], [60, 286], [180, 286], [250, 280], [302, 226], [302, 134], [302, 80], [30, 58], [210, 58]]               // out of the grey, along the walls, with nothing in their way
    .filter(([x, y]) => lcFar(x, y, e.x, e.y) > SG_REEF + 56 && Math.hypot(h.x - x, h.y - y) > 30 && ![...lcBoxes(), ...SG_ISLES].some(c => sgCuts(c, 11, 11, x, y, e.x, e.y))).map(q => [Math.random(), q]).sort((p, q) => p[0] - q[0]).map(q => q[1]), took = [];
  for (const q of starts) if (took.length < 3 && took.every(r => Math.hypot(q[0] - r[0], q[1] - r[1]) > 130)) took.push(q);                      // from three sides
  for (const q of starts) if (took.length < 3 && !took.includes(q)) took.push(q);
  took.forEach((q, i) => sgBoat(e, ...q, 250 + i * 700));
}
function sgHeard(e) {                                  // as far as her song gets on its way to him: a column stands in it
  const h = cb.hero; for (const c of lcBoxes()) if (sgCuts(c, 2, 3, e.x, e.y, h.x, h.y)) { const k = bdHeld(Math.hypot(c[0] + c[2] / 2 - e.x, c[1] - c[3] / 2 - e.y) / Math.hypot(h.x - e.x, h.y - e.y), 0, 1); return [e.x + (h.x - e.x) * k, e.y + (h.y - e.y) * k, false]; }
  return [h.x, h.y, true];
}
function sgPulls(e, a, ms, step, rest) {
  const K = sgOf(), h = cb.hero, [tx, ty, heard] = sgHeard(e), out = sgAll('boat'), dark = out.filter(o => o.lit === null); K.stave.to = [tx, ty - 16]; K.wants = sgStrong(); K.ring.fill = 0.5; K.ring.r = sgReef();
  if (heard && ms > 350 && !h.slide && !(h.toss && cb.g - h.toss.g0 < h.toss.ms)) {
    const [ux, uy] = bdUnit(e.x - h.x, e.y - h.y), v = SG_PULL * sgStrong() * step; cbClampMove(h, h.x + ux * v, h.y + uy * v, (x, y) => blocked(x, y, 4));
    if (sgHarms('The reef', (x, y) => lcFar(x, y, e.x, e.y) < sgReef(), 40, e.x, e.y, 46) === 'hurt') sgSplash(h.x, h.y + 2);
  }
  if (ms > 2600 && !dark.length || ms >= sgLong(e, 'lures')) { dark.forEach(o => o.goes()); sgRests(e, a, rest); }
}
function sgBoat(e, x, y, waits) {                      // it steers for her voice, and for the rock under it, until a blow lights its lantern
  const K = sgOf(), g0 = cb.g, home = [x, y], o = { boat: true, sung: true, x, y, lit: null, there: false, white: -1, way: Math.atan2((e.y - y) / LC_LEAN, e.x - x) }; let last = [-99, -99]; o.goes = () => { o.until = cb.g; };
  o.aims = () => o.there && o.lit === null; o.near = (px, py) => o.aims() ? { x: bdHeld(px, o.x - 11, o.x + 11), y: bdHeld(py, o.y - 4, o.y + 4) } : { x: -999, y: -999 };
  o.struck = () => {
    if (!o.aims()) return; o.lit = cb.g; o.white = cb.g + 50; cb.shake = { from: cb.real, ms: 110, amp: 2 }; bdSparks(o.x, o.y - 24, 12, 7, 8); sgFlare(o.x, o.y - 26); K.lit++;
    cbLog(`Its lantern is lit: the boat sails home (${K.lit}/3)`); if (e.act?.st === 'lures' && K.lit >= 3) sgBreaks(e);
  };
  o.update = step => {
    const g = cb.g; if (g - g0 < waits) return; if (!o.there) { o.there = true; sgMist(o.x, o.y - 10, 9); }
    const to = o.lit === null ? [e.x, e.y] : home, dx = to[0] - o.x, dy = (to[1] - o.y) / LC_LEAN, far = Math.hypot(dx, dy), most = 0.0024 * step * (o.lit === null ? 1 : 1.6), v = (o.lit === null ? [27, 32][sgHalf(e)] * sgStrong() : 20 + 54 * bdHeld((g - o.lit) / 900, 0, 1)) * step / 1000;
    o.way += bdHeld(sgBent(o.way, Math.atan2(dy, dx)), -most, most); o.x += Math.cos(o.way) * v; o.y += Math.sin(o.way) * LC_LEAN * v; if (Math.hypot(o.x - last[0], o.y - last[1]) > 15) { last = [o.x, o.y]; sgRipple(o.x - Math.cos(o.way) * 14, o.y - Math.sin(o.way) * LC_LEAN * 14, 9); }
    if (o.lit === null && far < sgReef() - 6) { o.goes(); K.lost++; sgOnce('wreck', 100, 80, 50, 56, o.x, o.y); sgCrown(o.x, o.y, SG_CRASHES - 12, 9); sgRipple(o.x, o.y, 60); cb.shake = { from: cb.real, ms: 220, amp: 3 }; sgHarms('The wreck', (px, py) => lcFar(px, py, o.x, o.y) < SG_CRASHES, 40, o.x, o.y); }
    else if (o.lit !== null && (far < 8 || g - o.lit > 3200)) { o.goes(); sgMist(o.x, o.y - 10, 7); bdSparks(o.x, o.y - 20, 8, 10, 8); }
  };
  o.draw = ctx => { if (!o.there) return; const f = Math.floor(cb.g / 332) % 2 + (o.lit === null ? 0 : 2), d = glDir(o.way * 180 / Math.PI); if (cb.g < o.white) lcWhite(ctx, SG_PIC.boat, f, d, 64, 60, o.x - 32, o.y - 40); else blit(ctx, SG_PIC.boat, f * 64, d * 60, 64, 60, Math.round(o.x) - 32, Math.round(o.y) - 40); };
  return bdAdd(o);
}
// her song on its way to him: five lines, and notes that run along them. It leaves her as a thread and opens, and gets thinner with every lantern
const SG_GLYPHS = [['...#..', '...##.', '...#.#', '...#.#', '...#..', '.###..', '####..', '.##...'], ['...#', '...#', '...#', '...#', '.###', '####', '.##.']];
function sgLine(ctx, x0, y0, x1, y1) { const n = Math.max(1, Math.round(Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)))); for (let i = 0; i <= n; i++) ctx.fillRect(Math.round(x0 + (x1 - x0) * i / n), Math.round(y0 + (y1 - y0) * i / n), 1, 1); }
function sgStave(ctx, S) {
  const [ax, ay] = S.from, [bx, by] = S.to, dx = bx - ax, dy = by - ay, long = Math.hypot(dx, dy), t = cb.g - S.born, strong = sgStrong(); if (long < 40) return;
  const soft = (lo, hi, v) => { v = bdHeld((v - lo) / (hi - lo), 0, 1); return v * v * (3 - 2 * v); }, bend = Math.sin(t / 760) * Math.min(34, long * 0.3), mx = ax + dx / 2 + dy / long * bend, my = ay + dy / 2 - dx / long * bend, got = Math.min(1, t / 480);
  const on = (k, l) => {                               // so far along it (0 to 1), on one of its lines
    const u = 1 - k, [ux, uy] = bdUnit((mx - ax) * u + (bx - mx) * k, (my - ay) * u + (by - my) * k), off = (l - 2) * 5.2 * soft(0.02, 0.5, k) * (0.55 + 0.45 * strong) + Math.sin(k * long * 0.062 - t / 125) * 6 * soft(0.05, 0.4, k);
    return [u * u * ax + 2 * u * k * mx + k * k * bx + uy * off, u * u * ay + 2 * u * k * my + k * k * by - ux * off];
  };
  for (let l = 0; l < 5; l++) {
    if (l % 4 === 0 && strong < 0.55 || l % 2 && strong < 0.35) continue; const pts = [], end = (long - [22, 15, 19, 13, 20][l]) * got; for (let s = [26, 17, 9, 17, 26][l]; s < end; s += 5) pts.push(on(s / long, l).map(Math.round)); if (pts.length < 2) continue;
    for (const [tone, down] of [[SG_LINE, 1], [SG_VOICE, 0]]) { ctx.fillStyle = tone; for (let i = 1; i < pts.length; i++) sgLine(ctx, pts[i - 1][0], pts[i - 1][1] + down, pts[i][0], pts[i][1] + down); }
    for (let i = 0; i < 3; i++) { const [x, y] = on(Math.min(1, (end + 3 + i * 3) / long), l); ctx.fillRect(Math.round(x), Math.round(y), 1, 1); }           // it frays out
  }
  for (let run = t * 0.085, i = Math.max(0, Math.ceil((run - long * got + 26) / 30)); i < Math.ceil(run / 30); i++) {
    const s = run - i * 30; if (s <= 34) continue; const rows = SG_GLYPHS[i % 2], [gx, gy] = on(s / long, (i * 2 + Math.floor(i / 3)) % 5), x = Math.round(gx) - 2, y = Math.round(gy) - rows.length + 2;
    for (const [tone, d, w] of [[SG_LINE, -1, 3], [SG_BRIGHT, 0, 1]]) { ctx.fillStyle = tone; rows.forEach((row, j) => { for (let c = 0; c < row.length; c++) if (row[c] === '#') ctx.fillRect(x + c + d, y + j + d, w, w); }); }
  }
}

// ---- Undertow: into the water she goes, and rock and all are gone. The white flag circles him, and then she comes up under his feet
function sgSwims(e, a, x, y, wide, v, step) {          // round that place, or on her way there
  const K = sgOf(); let ox = e.x - x, oy = (e.y - y) / LC_LEAN; if (Math.hypot(ox, oy) < 4) { ox = Math.cos(K.way); oy = Math.sin(K.way); }
  const t = Math.atan2(oy, ox) + a.spin * 0.8, tx = bdHeld(x + Math.cos(t) * wide, CB.L + 22, CB.R - 22), ty = bdHeld(y + Math.sin(t) * wide * LC_LEAN, 58, 280); K.way += bdHeld(sgBent(K.way, Math.atan2((ty - e.y) / LC_LEAN, tx - e.x)), -0.006 * step, 0.006 * step);
  e.x = bdHeld(e.x + Math.cos(K.way) * v * step, CB.L + 14, CB.R - 14); e.y = bdHeld(e.y + Math.sin(K.way) * LC_LEAN * v * step, 50, 288);
}
function sgFlies(e, a) {                               // over the water, and onto her rock, which comes up somewhere else
  const K = sgOf(), h = cb.hero, far = ([x, y]) => Math.min(70, Math.hypot(h.x - x, h.y - y)), may = SG_SPOTS.filter(([x, y]) => Math.hypot(x - K.rock.x, y - K.rock.y) > 20).map(q => [far(q) + Math.random(), q]).sort((p, q) => q[0] - p[0]).map(q => q[1]);
  a.from = [e.x, e.y]; a.goal = may.find(([x, y]) => sgAll('voice').every(v => Math.hypot(v.x - x, v.y - y) > 40)) ?? may[0]; e.aim = 90; e.view = e.want = 2; sgEnter(e, a, 'flies'); sgSplash(e.x, e.y + 2);
}
function sgCaught(e) {                                 // he has her by the flag
  const a = e.act; if (!sgShown(a) || a.st === 'laps') return; const h = cb.hero; a.had = true; sgOf().ring = null; e.away = e.outside = false;
  cbHit(e, { what: 'Caught by the flag', dmg: 100 + e.max * SG_CAUGHT, tier: 'heavy', el: CB_EL[cbStance()], src: [h.x, h.y] }); if (!e.dead) { cbLog(`${BOSSES[e.boss].name}: DAZED`); sgFlies(e, a); }
}

// ---- Hold the Note: the water takes the note's shape, as sand does on a plate that sings, and leaps wherever it is loud; the next time, wherever it was still
function sgLoud(b, dx, dy) {                           // how loud it is so far from her (over 0: too loud)
  dy /= LC_LEAN; const r = Math.hypot(dx, dy); if (b.hole) return (r - b.hole) / 180; const v = Math.cos(6.2831853 * (r - b.first) / b.wave); return (b.ways ? v * Math.cos(b.ways * Math.atan2(dy, dx) + b.turn) : v) - SG_LOUD;
}
function sgShapes(e) {
  const p = sgHalf(e), dx = cb.hero.x - e.x, dy = (cb.hero.y - e.y) / LC_LEAN, beats = [], kinds = [[4, 72], [0, 64], [6, 80], [3, 68]].map(q => [Math.random(), q]).sort((a, b) => a[0] - b[0]).map(q => q[1]);
  for (let i = 0; i < p + 1; i++) {
    const [ways, wave] = kinds[i], b = { ways, wave, first: Math.hypot(dx, dy) + (Math.random() - 0.5) * 0.2 * wave, turn: (Math.random() - 0.5) * 0.8 - ways * Math.atan2(dy, dx), hole: 0, ms: SG_FILLS[p] + (i ? 0 : 260) };      // (where he stands it is loud)
    beats.push(b, { ...b, first: b.first + wave / 2, ms: SG_FILLS[p] });
  }
  return [...beats, { wave: 70, first: 0, ways: 0, turn: 0, hole: SG_HOLE, ms: SG_LAST[p] }];                                // the last one is loud everywhere but at her rock
}
function sgHeld(e, a) {
  const F = sgOf().figure, b = F.beats[F.i], h = cb.hero, g = cb.g;
  if (F.landed === null && g - F.at >= b.ms) { F.landed = g; cb.shake = { from: cb.real, ms: 200, amp: 3 }; sgJets(b, F.x, F.y); sgRipple(F.x, F.y, 170); }
  if (F.landed === null) return;
  if (!F.did && g - F.landed < 166) F.did = !!sgHarms(a.A.name, (x, y) => sgLoud(b, Math.round(x) - F.x, Math.round(y) - F.y) > 0.03, a.A.dmg, ...(b.hole ? [h.x * 2 - F.x, h.y * 2 - F.y] : [h.x, h.y + 4]), 8);
  if (g - F.landed >= 330) { F.i++; F.at = g; F.landed = null; F.did = false; if (F.i >= F.beats.length) { sgOf().figure = null; cbLog(`${BOSSES[e.boss].name}: out of breath · DAZED`); sgEnter(e, a, 'dazed'); } }
}
function sgJets(b, mx, my) {                           // the water leaps, all over the floor: a row of it at a time, so who stands before it isn't hidden
  const g0 = cb.g; for (let y = 44; y < 304; y += 12) {
    const row = []; for (let x = CB.L + 6; x < CB.R - 4; x += 17) { const sx = Math.round(x + Math.random() * 8 - 4), sy = Math.round(y + Math.random() * 6 - 3); if (sgLoud(b, sx - mx, sy - my) > 0.05) row.push([sx, sy, Math.random() * 60]); }
    if (row.length) bdAdd({ y, until: g0 + 60 + 6 * SG_STEP, draw: ctx => { for (const [x, sy, late] of row) { const f = Math.floor((cb.g - g0 - late + 40) / SG_STEP); if (f >= 0 && f < 6) blit(ctx, SG_PIC.jet, f * 24, 0, 24, 40, x - 12, sy - 32); } } });
  }
}
const sgPads = {};
const sgPad = k => sgPads[k] ??= (() => { const c = Object.assign(document.createElement('canvas'), { width: CB.W, height: CB.H }), p = c.getContext('2d'), d = p.createImageData(CB.W, CB.H); return { c, p, d, px: new Uint32Array(d.data.buffer) }; })();
const SG_TONES = { red: lcHue(224 / 255, 80 / 255, 58 / 255), white: lcHue(1, 246 / 255, 220 / 255), foam: lcHue(0.78, 0.95, 0.9), edge: lcHue(0.894, 0.98, 0.941) };
function sgFigure(ctx, F) {                            // as figure.gdshader: outlined, and filled in a checker from the loudest place outward; foam lies where it is still
  const b = F.beats[F.i]; if (!b || F.landed !== null && cb.g - F.landed >= 60) return; const P = sgPad('figure'), W_ = CB.W, H_ = CB.H, wide = W_ + 2;
  if (P.of !== b) {
    P.of = b; P.drawn = null; P.v ??= new Float32Array(wide * (H_ + 2)); P.edge ??= new Uint8Array(W_ * H_); const v = P.v; for (let y = 33, i = 33 * wide + wide; y <= H_; y++) for (let x = -1; x <= W_; x++) v[i++] = sgLoud(b, x + CB.L - F.x, y - F.y);
    for (let y = 34; y < H_; y++) for (let x = 0, i = y * W_, j = (y + 1) * wide + 1; x < W_; x++, i++, j++) P.edge[i] = v[j] < 0 ? !b.hole && v[j] <= -0.72 && LC_DICE[(y * 61 + (x >> 1)) & 4095] < 0.1 ? 2 : 0 : v[j - 1] < 0 || v[j + 1] < 0 || v[j - wide] < 0 || v[j + wide] < 0 ? 1 : 0;
  }
  const fill = Math.ceil(bdHeld((cb.g - F.at) / b.ms, 0, 1) * 4) / 4, drawn = fill + (F.landed === null ? '' : 'w');
  if (P.drawn !== drawn) {
    P.drawn = drawn; const tone = F.landed === null ? SG_TONES.red : SG_TONES.white, from = b.hole ? 1 - fill * 1.02 : 0.85 - fill * 0.86, { px, v, edge } = P;
    for (let y = 34; y < H_; y++) for (let x = 0, i = y * W_, j = (y + 1) * wide + 1; x < W_; x++, i++, j++) px[i] = edge[i] === 2 ? SG_TONES.foam : v[j] >= 0 && (edge[i] === 1 || v[j] > from && !((x + y) & 1)) ? tone : 0;
    P.p.putImageData(P.d, 0, 0);
  }
  ctx.drawImage(P.c, CB.L, 0);
}

// ---- the Choir: from half her HP the water is dark and high, and two drowned voices sing after her
function sgCalls(e) {
  const h = cb.hero, far = (p, [x, y]) => Math.hypot(p[0] - x, p[1] - y), took = [];
  for (const [, q] of [[-20, 156], [263, 112], [-16, 262], [276, 240], [263, 66], [120, 282], [-40, 90]].map(v => [Math.random(), v]).sort((a, b) => a[0] - b[0]))
    if (took.length < 2 && far(q, [e.x, e.y]) > 66 && far(q, [h.x, h.y]) > 34 && took.every(r => far(q, r) > 90) && SG_SPOTS.every(r => far(q, r) > 40)) took.push(q);
  for (const q of took) sgVoice(e, ...q);
}
function sgVoice(e, x, y) {                            // one whom the grey water has taken. One blow, and it is still
  const o = { voice: true, sung: true, x, y, act: 0, at: cb.g, sings: [], white: -1 }, does = k => { o.act = k; o.at = cb.g; }; sgRipple(x, y, 20);      // it rises, hums, sings, bursts
  o.aims = () => o.act === 1 || o.act === 2; o.near = () => o.aims() ? o : { x: -999, y: -999 }; o.goes = () => { if (o.act === 3) return; does(3); o.voice = false; sgRipple(x, y, 26); };
  o.struck = () => { if (!o.aims()) return; o.white = cb.g + 50; cb.shake = { from: cb.real, ms: 110, amp: 2 }; o.goes(); };
  o.update = () => {
    const f = Math.floor((cb.g - o.at) / SG_STEP), soon = o.sings.length && cb.g >= o.sings[0][0] - 2 * SG_STEP;
    if (o.act === 0 && f >= 4) does(1); else if (o.act === 1 && soon) does(2); else if (o.act === 3 && f >= 4) o.until = cb.g;
    else if (o.act === 2) { if (o.sings.length && cb.g >= o.sings[0][0]) { const [, due] = o.sings.shift(); sgNote(e, x, y, 24, due, sgSpot(e, true)); sgRipple(x, y, 14); } if (f >= 4 && (soon || !o.sings.length)) does(1); }
  };
  o.draw = ctx => { let f = Math.floor((cb.g - o.at) / SG_STEP); if (o.act === 1) f = Math.floor(f / 2) % 4; f = Math.min(3, f); if (cb.g < o.white) lcWhite(ctx, SG_PIC.choir, f, o.act, 40, 48, x - 20, y - 40); else blit(ctx, SG_PIC.choir, f * 40, o.act * 48, 40, 48, x - 20, y - 40); };
  return bdAdd(o);
}

// ---- the end: Coralie sings back, bright, wobbly and a little off-key; and the water is clear
function sgEnd(e) {
  const K = cb.song; if (!K) return; sgQuiet(); K.figure = null; e.away = e.outside = false; e.gbLift = 0; for (const o of cb.objs) if (o.sung && o.until > cb.g) o.goes();
  for (let i = 0; i < 3; i++) {
    const g0 = cb.g + 60 + i * 190, x0 = 400, y0 = 150 + i * 34, tx = e.x, ty = e.y - SG_THROAT * 0.7, o = bdAdd({ over: true, x: x0, y: y0,
      update: () => { const k = (cb.g - g0) / 640; if (k >= 1) { o.until = cb.g; bdSparks(tx, ty, 10, 8, 8); sgFlare(tx, ty); } else if (k > 0) { o.x = x0 + (tx - x0) * k; o.y = y0 + (ty - y0) * k + 13 * Math.sin(k * 9 + i) * (1 - k) - 22 * Math.sin(Math.PI * k); } },
      draw: ctx => { if (cb.g >= g0) blit(ctx, SG_PIC.note, (2 + Math.floor((cb.g - g0) / SG_STEP) % 2) * 26, i * 28, 26, 28, Math.round(o.x) - 13, Math.round(o.y) - 15); } });
  }
}

// ---- the water. It runs in over the floor, wave after wave, and lies there; at half her strength it is high, and dark; once she is free it is clear
const sgFront = K => { if (K.born === null) return -20; const k = (cb.g - K.born) / 1500; return 30 + 296 * Math.min(1, k + 0.07 * Math.sin(Math.min(k, 1) * 18.85)); };         // three waves, and between them it draws back a little
const sgWetAt = (x, y) => { const K = cb.song; return !!K && y < sgFront(K) - 6 && !sgOnIsle(x, y); };
function sgDeep(ride = 0) { const h = cb.hero; return ride || !sgWetAt(h.x, h.y) || h.toss && cb.g - h.toss.g0 < h.toss.ms ? 0 : SG_DEEP[cb.song.water]; }                               // px that he stands in it
function sgTurns(to, x, y) {                           // from there outward it is the next water
  const K = sgOf(), far = K.far ??= new Float32Array(CB.W * CB.H); K.next = to; K.turned = cb.g; K.middle = [x, y];
  for (let j = 0, i = 0; j < CB.H; j++) for (let k = 0; k < CB.W; k++, i++) { const u = k + CB.L - x, v = (j - y) / LC_LEAN, t = Math.atan2(v, u); far[i] = Math.hypot(u, v) + 4 * Math.sin(t * 7) + 2.5 * Math.sin(t * 17 + 1); }
}
function sgRipple(x, y, big = 11) { sgOf().rings.push([Math.round(x), Math.round(y), cb.g, big]); }
function sgOnce(name, w, h, ax, ay, x, y) { const g0 = cb.g; bdAdd({ y, until: g0 + 8 * SG_STEP, draw: ctx => blit(ctx, SG_PIC[name], Math.floor((cb.g - g0) / SG_STEP) * w, 0, w, h, Math.round(x) - ax, Math.round(y) - ay) }); }        // a row of drawings, one after another, and gone
function sgCrown(x, y, r, n) {                          // a ring of small ones round it, so that it leaps wherever it was red
  const from = Math.random() * 6.283; for (let i = 0; i < n; i++) { const t = from + i / n * 6.283, qx = Math.round(x + Math.cos(t) * r), qy = Math.round(y + Math.sin(t) * r * LC_LEAN), g0 = cb.g + (i * 53) % 90; bdAdd({ y: qy, until: g0 + 6 * SG_STEP, draw: ctx => { const f = Math.floor((cb.g - g0) / SG_STEP); if (f >= 0) blit(ctx, SG_PIC.jet, f * 24, 0, 24, 40, qx - 12, qy - 32); } }); }
}
function sgSplash(x, y) { sgOnce('splash', 100, 76, 50, 54, x, y); sgRipple(x, y, 34); }
function sgMist(x, y, n) { lcWisps(x, y, n); const o = cb.objs.at(-1), draws = o.draw; o.draw = ctx => bdTint(ctx, Math.round(x) - 50, Math.round(y) - 50, 100, 100, '#c2faf0', draws); }
function sgWater(ctx) {                                // over the floor, under everyone: the water, what swims in it, and what is red
  const K = cb.song, im = img(SG_PIC.tide); if (!K || K.born === null || !ready(im)) return; const W_ = CB.W, H_ = CB.H, sx = Math.floor(cb.g / 166) % 8 * W_, e = sgHer(), h = cb.hero, front = sgFront(K);
  if (K.turned !== null && cb.g - K.turned > 2200) { K.water = K.next; K.turned = null; }
  if (front >= 325.9) ctx.drawImage(im, sx, K.water * H_, W_, H_, CB.L, 0, W_, H_);
  else {                                               // its foremost edge is foam (tide.gdshader)
    const { c, p } = sgPad('front'); p.clearRect(0, 0, W_, H_); p.fillStyle = '#e4faf0';
    for (let x = 0; x < W_; x++) {
      const w = x + CB.L, n = Math.min(H_, Math.floor(front + 5 * Math.sin(w * 0.06 + 1) + 3 * Math.sin(w * 0.17 + front * 0.03) + 1.5 * Math.sin(w * 0.41)) + 1); if (n <= 0) continue; p.globalCompositeOperation = 'source-over'; p.drawImage(im, sx + x, K.water * H_, 1, n, x, 0, 1, n);
      p.globalCompositeOperation = 'source-atop'; p.fillRect(x, n - 3, 1, 3); for (let y = n - 16; y < n - 3; y++) if (Math.sin(w * 0.55 + 2 * Math.sin(y * 0.4)) * Math.sin(y * 0.8 + w * 0.2) > (n - y) / 16) p.fillRect(x, y, 1, 1);
    }
    ctx.drawImage(c, CB.L, 0);
  }
  if (K.turned !== null) {                             // round the middle it is the next water already, and foam where the two meet
    const r = (cb.g - K.turned) * 0.21, A = sgPad('turn'), B = sgPad('rim'), far = K.far; for (let i = 0; i < far.length; i++) { const on = far[i] < r; A.px[i] = on ? 0xffffffff : 0; B.px[i] = on && far[i] > r - 2.5 ? SG_TONES.edge : 0; }
    A.p.globalCompositeOperation = 'source-over'; A.p.putImageData(A.d, 0, 0); B.p.putImageData(B.d, 0, 0); A.p.globalCompositeOperation = 'source-in'; A.p.drawImage(im, sx, K.next * H_, W_, H_, 0, 0, W_, H_); A.p.globalCompositeOperation = 'source-atop'; A.p.drawImage(B.c, 0, 0); ctx.drawImage(A.c, CB.L, 0);
  }
  ctx.save(); ctx.beginPath(); ctx.rect(CB.L + 9, 36, CB.W - 18, 261); for (const [x, y, w, hh] of SG_ISLES) ctx.rect(x, y - hh, w, hh); ctx.clip('evenodd');                 // (only where the water gets to)
  K.rings = K.rings.filter(([, , g, big]) => cb.g - g < 720 * Math.max(1, big / 60)); for (const [x, y, g, big] of K.rings) { const k = (cb.g - g) / (720 * Math.max(1, big / 60)); if (k < 0.7 || Math.floor(k * 40) % 2) bdCircle(ctx, x, y, 4 + big * Math.sqrt(k), SG_FOAM); }
  if (K.draws > 0) for (let i = 0; i < Math.floor(72 * Math.min(1, K.draws)); i++) {                    // foam on it, from all sides in to her rock, quicker and quicker
    const k = (i * 0.377 + cb.g / 2300) % 1, r = 330 - 300 * k * Math.sqrt(k), t = i * 2.39996 + 0.5 * (1 - k), l = 4 + 13 * k, u = t + 0.5 * l / 300, q = [K.rock.x + Math.cos(t) * r, K.rock.y + Math.sin(t) * r * LC_LEAN, K.rock.x + Math.cos(u) * (r + l), K.rock.y + Math.sin(u) * (r + l) * LC_LEAN];
    ctx.fillStyle = k > 0.45 ? SG_FOAM : SG_FAR; sgLine(ctx, ...q.map(Math.round));
  }
  ctx.restore();
  const breath = Math.floor(cb.g / 250) % 2; for (const [x, y, r] of K.stones) if (sgWetAt(x, y)) bdCircle(ctx, x, y, r + breath, SG_FOAM); if (sgDeep()) bdCircle(ctx, Math.round(h.x), Math.round(h.y) - 1, 7 + breath, SG_FOAM);            // round the columns, and round his legs
  if (e && !e.dead && sgShown(e.act)) blit(ctx, SG_PIC.shade, Math.floor(cb.g / SG_STEP) % 6 * 96, ((Math.round(K.way / (Math.PI / 8)) % 16) + 16) % 16 * 72, 96, 72, Math.round(e.x) - 48, Math.round(e.y) - 36);            // she herself, long and dark
  if (K.figure) sgFigure(ctx, K.figure); lcDrawDisc(ctx, K.ring); K.fan?.draw(ctx); for (const o of sgAll('note')) lcDrawDisc(ctx, o.ring);
}
function sgOver(ctx) { const K = cb.song; if (K?.stave) sgStave(ctx, K.stave); }              // over everyone

// ---- the demo's Lio: out of the rings, or he strikes the note first; to the boats, one after another; at her flag; and where the water is still
function sgBot(h) {
  const K = cb.song, e = K && sgHer(); if (!e || e.dead) return false;
  const a = e.act?.kind === 'song' ? e.act : null, all = a ? sgLong(e, a.st) - (cb.g - a.g0) : 0, still = () => { cb.move = [0, 0]; return true; }, to = (x, y, away) => { const [ux, uy] = bdUnit(x - h.x, y - h.y), s = away ? -1 : 1; cb.move = [ux * s, uy * s]; return true; };
  const tap = o => { cb.move = [0, 0]; h.aim = angTo(h, o); h.face = dirOf8(h.aim); if (cb.g >= cb.botNext) { cb.botNext = cb.g + 230; cbTap(); } return true; }, reach = cbMelee() ? 19 : 100;
  const out = (x, y, r) => { const [ux, uy] = Math.hypot(h.x - x, h.y - y) > 1 ? bdUnit(h.x - x, (h.y - y) / LC_LEAN) : [0, 1]; let best = null, least = 1e9; for (let i = -6; i <= 6; i++) { const t = Math.atan2(uy, ux) + i * 0.5, qx = x + Math.cos(t) * r, qy = y + Math.sin(t) * r * LC_LEAN, d = Math.hypot(qx - h.x, qy - h.y) + (sgAll('note').some(o => o.gold === null && lcFar(...o.goal, qx, qy) < SG_WIDE + 2) ? 30 : 0); if (!blocked(qx, qy, 5) && d < least) { least = d; best = [qx, qy]; } } return best ? to(...best) : to(x, y, true); };
  if (K.figure) {                                      // the nearest place where it is still
    const F = K.figure, b = F.beats[F.landed === null ? F.i : F.i + 1]; if (!b) return still(); const ok = (x, y) => sgLoud(b, x - F.x, y - F.y) < (b.hole ? -0.05 : -0.2) && !blocked(x, y, 5);
    if (ok(h.x, h.y) && F.landed === null) return b.hole && cbMelee() && dist(h, e) < 40 ? tap(e) : still(); if (F.landed !== null && cb.g - F.landed < 166) return still(); let best = null, least = 1e9;
    for (let x = -72; x <= 72; x += 6) for (let y = -60; y <= 60; y += 5) { const d = Math.hypot(x, y); if (d < least && ok(h.x + x, h.y + y)) { least = d; best = [h.x + x, h.y + y]; } } if (b.hole && !best) return to(e.x, e.y + 14); if (best) return to(...best);
  }
  const notes = sgAll('note').filter(o => o.gold === null && !o.risen).sort((p, q) => p.due - q.due), here = notes.find(o => lcFar(...o.goal, h.x, h.y) < SG_WIDE + 4), mine = notes.find(o => o.aims() && o.due - cb.g > 260 + Math.max(0, apart(h, o) - reach) / 0.064 && apart(h, o) < 76);
  if (mine && (!here || here === mine || here.due - cb.g > 500)) return apart(h, mine) > reach ? to(mine.x, mine.y) : tap(mine);
  if (here) { if (here.due - cb.g < 110 && cb.steps > 0 && cb.g - cb.lastStep > 400) { still(); cbStep(); return true; } return out(...here.goal, SG_WIDE + 6); }
  if (a && K.ring?.shown && K.ring.landed === null && (a.st === 'coils' || a.st === 'strikes') && lcFar(K.ring.x, K.ring.y, h.x, h.y) < K.ring.r + 5) {
    if (a.st === 'strikes' && dist(h, sgFin(e)) < reach + 4) return tap(sgFin(e)); if (all < 110 && cb.steps > 0 && cb.g - cb.lastStep > 400) { still(); cbStep(); return true; } return out(K.ring.x, K.ring.y, K.ring.r + 8);
  }
  const wave = sgAll('swell')[0], fan = a?.st === 'takes' && K.fan; if (wave && !wave.had && sgRound(wave.x0, wave.y0, h.x, h.y, wave.way) <= SG_SWELL.half) { const gap = lcFar(wave.x0, wave.y0, h.x, h.y) - wave.crest(); if (gap > 0 && gap < 24 && cb.steps > 0 && cb.g - cb.lastStep > 400) { h.aim = angTo(h, e); still(); cbStep(); return true; } }
  if (fan && fan.landed === null && fan.holds(h.x, h.y) && lcFar(h.x, h.y, e.x, e.y) > 30) {                 // out of it, to the side that is nearer
    const r = Math.max(34, lcFar(h.x, h.y, e.x, e.y)), ends = [-1, 1].map(s => { const t = (a.way + s * (SG_SWELL.half + 9)) * Math.PI / 180; return [e.x + Math.cos(t) * r, e.y + Math.sin(t) * r * LC_LEAN]; }).filter(q => !blocked(...q, 5)).sort((p, q) => Math.hypot(p[0] - h.x, p[1] - h.y) - Math.hypot(q[0] - h.x, q[1] - h.y)); if (ends.length) return to(...ends[0]);
  }
  if (a && ['swims', 'strikes'].includes(a.st)) { const f = sgFin(e); return dist(h, f) < reach ? tap(f) : to(f.x, f.y); }
  if (a?.st === 'beckons' && lcFar(h.x, h.y, e.x, e.y) < SG_REEF + 12) return to(e.x, e.y, true);
  if (a?.st === 'lures') {                             // clear of the reef first; then the boats that are clear of it, too
    const gap = o => apart(o.near(h.x, h.y), h), boat = lcFar(h.x, h.y, e.x, e.y) > sgReef() + 13 && sgAll('boat').filter(o => o.aims() && (gap(o) <= reach || lcFar(o.x, o.y, e.x, e.y) > sgReef() + 12)).sort((p, q) => gap(p) - gap(q))[0];
    return boat ? gap(boat) > reach ? to(boat.x, boat.y) : tap(boat) : to(e.x, e.y, true);
  }
  const voice = sgAll('voice').filter(o => o.aims()).sort((p, q) => apart(p, h) - apart(q, h))[0]; if (voice && (!a || a.st === 'sings')) return apart(voice, h) > reach ? to(voice.x, voice.y) : tap(voice);
  if (e.outside || e.away) return Math.hypot(h.x - 120, h.y - 190) > 12 ? to(120, 190) : still(); return false;
}
const sgFin = e => { const K = cb.song; return { x: e.x + Math.cos(K.way) * 16, y: e.y + Math.sin(K.way) * LC_LEAN * 16 }; };
