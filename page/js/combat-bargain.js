// Keeper of the Light preview page: the moves of Shadow Lio (Chapter 26). Ink runs off the pages of a book, and stands up as Lio: older, in the black of a Keeper, stronger than anybody, for he has waited for nobody; and so there is
// nobody behind him. Behind Lio there are six, each with a lamp: whenever Lio strikes him, whoever of them stands behind him strikes too. In the light of six lamps he throws six shadows. His five moves: No More Waiting: he runs right
// through where Lio stands, and cuts, and cuts back, and swings the lantern once round himself. Your Friends Will Fall: black fire over the whole place. It eats light; only where he himself keeps the light out, in the long shadows of
// those who hold, it finds none. Just Like You: Lio's own shadow gets up and runs after him, in his own steps, while he cuts right across the place. I Can End This Now: four strokes, each longer and broader than the last; the Book
// writes at his side, and turns darker with each. I Am Enough: his six shadows get up and run through Lio, and last he himself comes down from above. Whenever his sword is stuck or his lantern is empty he is open.
// The same moves as in the game, with its measures (shadow_lio.gd, bargain.gd; pictures: art/src/handdrawn/shadowlio/things.py). Lio walks here at 64 px a second, there at 76: so whatever he has to walk out of, or to,
// takes its time here, and what comes after him is slower, by as much. What it shares with other fights is in combat-bedtime.js, combat-mirrors.js, combat-caravan.js, combat-troll.js, combat-scorpion.js,
// combat-knight.js, combat-vanguard.js, combat-codex.js, combat-gate.js, combat-doubt.js, combat-herald.js and combat-council.js. Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const SL_SHAPES = ['nomorewaiting', 'yourfriendswillfall', 'justlikeyou', 'icanendthisnow', 'iamenough'];
const SL_PIC = Object.fromEntries(['plaza', 'dome', 'bird', 'writes', 'lines', 'end', 'blaze', 'twin', 'whirl', 'stream', 'blot', 'crack', 'flake', 'name'].map(k => [k, `enemies/shadow-lio-${k}.png`]));
const SL_BOOK = 'npc/cleansed/the-book.png', SL_FRIENDS = ['kara', 'thorga', 'coralie', 'bramble', 'wren', 'ithiel'].map(k => `companions/${k}.png`);
const SL_LAMPS = [[-30, 190], [270, 190], [45, 112], [45, 268], [195, 268], [195, 112]], SL_HOMES = [[-33, 215], [273, 215], [26, 107], [24, 277], [216, 277], [214, 107]];             // the six, and where each of them stands beside his lamp
const SL_ROUND = [0, 2, 5, 1, 4, 3], SL_COLOURS = ['#ff7a30', '#78d0ff', '#5cecc8', '#ffb054', '#ffe06e', '#ecf2ff'];                                        // one beside the other
const SL_FLAT = 0.62, SL_MID = [120, 190], SL_TOP = 90, SL_ROOM = [CB.L + 20, 96, CB.R - 20, 290], SL_FROM = 4, SL_HALF = 10, SL_OPENS = 0.22;                                                         // the ground lies so flat; where his feet go; px: there a shadow of him begins, so far to either side, and with each px so much further
// what he does: ms in the first half and in the second, the action, and which of its drawings are up over that time (null: it loops, or has a way of its own: slPose)
const SL_OWN = {
  waits: [3300, 3300, 'form', null], stalk: [520, 380, 'walk', null], gathers: [690, 620, 'cut_windup', [0]], dash: [300, 300, 'dash', [0, 1, 2]],
  cut_up: [790, 680, 'cut_windup', [0, 1, 2, 2]], cut: [415, 415, 'cut', [0, 1, 2, 3, 4]], back_up: [380, 310, 'back_windup', [0]], back: [415, 415, 'back', [0, 1, 2, 3, 4]], swing_up: [420, 340, 'swing', [0]], swing: [498, 498, 'swing', [0, 1, 2, 3, 4, 5]],
  centres: [499, 451, 'dash', [0, 1, 1, 2]], pour_up: [1350, 1150, 'pour_windup', [0, 0, 1, 2, 2]], pour_next: [1050, 890, 'pour_windup', [1, 2, 2]], pour: [520, 520, 'pour', [0, 1, 2, 3, 2, 3]], empty: [900, 700, 'pour', [3]],
  glides: [499, 451, 'dash', [0, 1, 1, 2]], closes: [290, 250, 'dash', [0, 1, 1, 2]], mirrors: [600, 470, 'walk', null], mirror_up: [790, 690, 'cut_windup', [0, 1, 2, 2]], mirror_cut: [360, 330, 'cut', [0, 1, 2, 3, 4]],
  raise: [460, 380, 'raise', [0, 1, 2, 3]], counts: [740, 620, 'hold', null], full: [900, 780, 'hold', null], fell: [450, 415, 'fell', [0, 1, 2, 3, 4, 5]], stuck: [900, 720, 'fell', [5]],
  tears: [660, 560, 'split', [0, 0, 1, 2, 3, 3]], sinks: [249, 249, 'form', [5, 3, 1]], gone: [60000, 60000, 'form', [0]], plunges: [1060, 920, 'drop', null], crashes: [249, 249, 'drop', [2, 3, 4]], plunged: [950, 760, 'drop', [4]],
  rises: [415, 415, 'form', [0, 1, 3, 5, 7]], swells: [2350, 2350, 'split', null], reels: [332, 332, 'reel', [0, 1, 2, 3]], dazed: [1380, 1160, 'dazed', null], ends: [60000, 60000, 'kneel', null],
};
const SL_TURNS = [['waiting', 'fall', 'end', 'enough', 'waiting', 'mirror'], ['enough', 'waiting', 'end', 'mirror', 'waiting', 'fall']];
const SL_HARM = { rush: 34, cut: 36, back: 36, swing: 34, burst: 32, fire: 36, mirror: 36, thrown: 36, fell: 60, rain: 29, double: 27, twin: 31, plunge: 45, swell: 34 };
const SL_BLOWS = { rush: [48, 0], cut: [54, 0], back: [60, 0], swing: [84, 0], burst: [66, 0], fire: [48, 0], mirror: [54, 0], thrown: [54, 0], fell: [96, 0], rain: [24, 0], double: [30, 0], twin: [48, 0], plunge: [78, 0], swell: [66, 0] };                    // how far it throws Lio
const SL_WHAT = { rush: 'He runs through you', cut: 'His sword', back: 'His sword, back', swing: 'His lantern', burst: 'Ink out of his cracks', fire: 'Black fire', mirror: 'A stroke of ink', thrown: 'A stroke of the Book', fell: 'THE END', rain: 'What was flung up', double: 'Your own shadow', twin: 'One of his shadows', plunge: 'He himself, from above', swell: 'All its ink' };
const SL_NAMES = { waiting: 'NO MORE WAITING.', fall: 'YOUR FRIENDS WILL FALL.', mirror: 'JUST LIKE YOU.', end: 'I CAN END THIS NOW.', enough: 'I AM ENOUGH.' };
const SL_BLOW = 83, SL_PACE = 0.0606, SL_LOOP = 6, SL_NEAR = 62, SL_LUNGE = 9, SL_CUT = [108, 122], SL_WIDE = 80, SL_RING = [30, 138];                                                      // ms: there it comes down; px a ms; px: a drawing of his walk; so close he cuts; a step he makes into it; so far his sword reaches, there and back, and degrees to either side; between these two the lantern goes round
const SL_RUSH = 28, SL_PASSES = 66, SL_BURST = 84, SL_BOILS = [980, 840];                                                    // px to either side, as he runs; and so far past Lio; round him, as he gets up again, and ms: so long before that it boils in his cracks
const SL_HOLD = [3, 4], SL_WALKS = [92, 80], SL_RUNS = 1.5, SL_BURNS = 340;                                                                      // so many times the fire; px over the ground: whoever has further to go to the next shadow wouldn't be there in time; px a ms it runs out from him; ms: so long it burns in one place
const SL_CUTS = [4, 6], SL_BAND = 34, SL_GLIDES = 0.139;                                                     // times; px to either side; px a ms
const SL_EDGE = [[120, 38], [205, 56], [320, 76], [480, 98]], SL_NARROW = 26, SL_LIES = [460, 300], SL_NEXT = 46, SL_WORDS = [0, 1, 2, -1, 2, 3, 4];                                        // px over the ground, and to either side at its end, each of the four; and where it leaves him; ms: so long all of it lies there, or a stroke; px: so far from him the Book writes; T, H, E, N, D
const SL_DROP = 40, SL_FALLS = [980, 860], SL_RAINS = [[0, 0, 0, 2], [0, 1, 1, 3]], SL_MANY = [6, 7];                       // what was flung up: px, so wide each of them is; ms, so long before one sees where; so many showers after each stroke, and so many drops in one
const SL_DOUBLES = [[880], [880, 1700]], SL_STEPS = 17, SL_WETS = 620, SL_GETS_UP = 520;                                    // Lio's own shadow: ms, so far it is behind him; px to either side; ms: so long the ink lies there after it; and so long it takes to get up
const SL_AROUND = [120, 114], SL_TWIN = 27, SL_TELLS = [860, 740], SL_GAPS = [600, 520], SL_STAR = 1060, SL_SLIDES = 360, SL_FLIES = 300, SL_ON = 90;     // his six shadows: px, so far round Lio; px to either side, as they run; ms: red before that; from one pair to the next; before all six; along the floor to their places; to run; and px, so far past Lio
const SL_PLUNGE = 88, SL_FALLS_FOR = 200, SL_HIGH = 236, SL_FLUNG = [118, 36, 8];                                          // px round him, as he comes down; ms and px: so late and from so high one sees him; what flies up all round then: so far out, so wide each, so many
const SL_SWELLS = [[700, 0, 84, 1], [1100, 122, 38, 8], [1500, 200, 38, 13], [1900, 280, 38, 17]];                          // at half his strength: ms, and then so far round him, so wide each, so many
const SL_OPEN = 1.35, SL_SHARE = 0.005, SL_PART = 0.004, SL_HELPS = [2500, 2000], SL_RECOVERS = [9500, 8000], SL_GAPES = ['stuck', 'empty', 'plunged'];                                      // so much a blow does while he reels; so much of him goes when one of the six strikes him, and with each of his shadows that Lio strikes; ms: then the next of the six can come, and the same one again; then he is open
const SL_ENDS_SO = [450, 1650, 3500, 4300, 5700];                                                                          // ms, at the end: he cracks; he crumbles; the Book flees; the dome opens; it is over

const slOf = () => cb.bargain ??= { on: false, id: '', turn: 0, times: 0, lamps: [], mates: [], raised: [], rests: SL_LAMPS.map(() => -1e9), help: 0, clock: 0, inside: -1, from: [0, 0], goal: [0, 0], way: [0, 1], then: '', by: 0, walked: 0, still: true, slid: false,
  sea: null, round: 1, place: 0, reach: 0, count: 0, mark: null, marks: [], edge: null, lines: { level: -1, pulled: null }, cracks: Array(6).fill(null), book: { came: null, flips: -1e9, x: 120, y: 87, beside: 0, gone: false, page: -1, since: 0, ms: 500 },
  trail: null, falls: Infinity, again: false, second: false, dome: null, told: {}, hit: 0, sees: null, bot: {}, up: '' };
const slIt = () => cb.enemies.find(o => o.boss && BOSSES[o.boss].bargain);
const slAct = e => e?.act?.kind === 'bargain' ? e.act : null;
const slMove = id => gbAbility(BOSSES[slIt().boss], id);
const slAll = kind => cb.objs.filter(o => o.bargain === kind && o.until > cb.g);
const slHalf = () => slOf().second ? 1 : 0;
const slFor = st => SL_OWN[st][slHalf()];                                                                                   // ms: so long that takes him now
const slFirst = what => { const T = slOf().told, first = !T[what]; T[what] = true; return first; };
const slLeast = e => slOf().second ? 1 : Math.round(e.max / 2);
const slSheets = () => [...Object.values(SL_PIC), SL_BOOK, ...SL_FRIENDS, HV_PIC.lamp, HV_PIC.glow, HV_PIC.spark, LD_PIC.word, CD_PIC.splat, CD_PIC.drop];                                                            // what has to be here before they begin (cbBoss)
const slSees = e => { e.aim = bkSees(e, cb.hero.x, cb.hero.y); };
const slHeSays = (e, text, holds = 800) => ldSays(e.x, e.y < 200 ? 18 : e.y - 98, text, holds);
const slHash = (x, y) => { const s = Math.sin(x * 12.9898 + y * 78.233) * 43758.5453; return s - Math.floor(s); };
const SL_RAND = Float32Array.from({ length: 4096 }, (_, i) => slHash(i % 64 + 1, (i >> 6) + 1)), slRnd = (i, j) => SL_RAND[i * 29 + j * 1171 & 4095];                                      // the same for the same place; looked up, for there are many of them

// ---- whoever stands in the light of six lamps throws six shadows
const slAway = (x, y, [lx, ly]) => { const dx = x - lx, dy = (y - ly) / SL_FLAT, d = Math.hypot(dx, dy); return d > 0.5 ? [dx / d, dy / d] : [0, 1]; };                                         // over the ground: the way his shadow lies in this light
const slShades = (x, y, lamp, px, py) => { const [ux, uy] = slAway(x, y, lamp), qx = px - x, qy = (py - y) / SL_FLAT, on = qx * ux + qy * uy; return on >= SL_FROM && Math.abs(qx * uy - qy * ux) <= SL_HALF + SL_OPENS * on; };
const slCasts = e => { const a = slAct(e); return slOf().on && !e.dead && !e.away && !['waits', 'sinks', 'plunges', 'ends'].includes(a?.st) && !(a?.st === 'rises' && cb.g - a.g0 < 250); };
function slShadowOf(e, x, y) { const K = slOf(); return K.raised.find(i => K.lamps[i].lit() && slShades(e.x, e.y, SL_LAMPS[i], x, y)) ?? -1; }                                              // in whose long shadow of him that is
function slRaises(i) { const K = slOf(); if (!K.raised.includes(i)) K.raised.push(i); K.mates[i].raises(); K.lamps[i].high = true; }
function slLowers(but = -1) { const K = slOf(); for (const i of [...K.raised]) if (i !== but) { K.raised.splice(K.raised.indexOf(i), 1); K.mates[i].lowers(); K.lamps[i].high = false; } }

// ---- blows
function slHarms(move, inside, x, y) {                 // x, y: where from
  const K = slOf(), e = slIt(), h = cb.hero; if (cb.g < K.hit || h.held || ssAloft(h) || !e || e.dead || e.scripted) return false;
  const got = ssHarms(move, SL_WHAT[move], SL_HARM[move], inside, x, y, e, SL_BLOWS); if (got) K.hit = cb.g + (got === 'hurt' ? 600 : 160); return got;
}
function slHurt(e, h, notes) {                         // a blow on him (cbHit)
  if (!cb.bargain || !BOSSES[e.boss]?.bargain) return; if (['reels', 'dazed'].includes(slAct(e)?.st)) { h.dmg = Math.max(1, Math.round(h.dmg * SL_OPEN)); notes.push('HE REELS: +35%'); }
}
function slHad(e, blow) { if (e.scripted) return; e.hp = Math.max(e.hp, slLeast(e)); if (blow) slHelps(e); }                 // and after it (or after anything else that takes HP from him). At half his strength it is enough for now, and no blow ends it
function slLoses(e, part, at = e) { const much = Math.min(Math.round(e.max * part), e.hp - slLeast(e)); if (much <= 0) return; e.hp -= much; cb.nums.push({ v: much, x: at.x, y: at.y - 74, g0: cb.g, el: 'gold', big: true }); }
function slHelps(e) {                                  // Lio has struck him: whoever of the six stands most nearly behind him comes in one flash of his light, and strikes as well
  const K = slOf(), h = cb.hero, a = slAct(e), t = cb.g; if (!slCasts(e) || e.outside || ['reels', 'dazed'].includes(a?.st) || t < K.help && !(SL_GAPES.includes(a?.st) && !a.helped)) return;
  const [wx, wy] = lcFar(e.x, e.y, h.x, h.y) > 2 ? nhToHim(e) : [0, 1], side = i => { const [ux, uy] = slAway(...SL_LAMPS[i], [e.x, e.y]); return ux * wx + uy * wy; }, can = SL_LAMPS.map((_, i) => i).filter(i => K.mates[i].does === 'stands' && t >= K.rests[i]).sort((i, j) => side(i) - side(j)); if (can.length) slComes(e, can[0], [-wx, -wy]);
}
function slComes(e, i, side) { const K = slOf(), a = slAct(e); K.help = cb.g + SL_HELPS[slHalf()]; K.rests[i] = cb.g + SL_RECOVERS[slHalf()]; if (a) a.helped = true; K.mates[i].comes(side); K.lamps[i].flares(); }
function slStruckBy(e, i) {                            // he keeps a crack, in the colour of that light. And while he is open it is too much for him
  const K = slOf(), a = slAct(e), M = K.mates[i]; if (e.dead || e.away || e.outside || e.scripted) return; K.cracks[i] = cb.g; vgShakes(3, 200); e.flashUntil = cb.g + 66; cbImpact('slash-hit', e.x, e.y - 34); hvSparks(e.x, e.y, 44, i, 12, 34); slFlakes(e.x, e.y, 5); slLoses(e, SL_SHARE);
  if (slFirst('both')) cbLog(`${['Kara', 'Thorga', 'Coralie', 'Bramble', 'Wren', 'Ithiel'][i]} strikes as well: he has nobody behind him, and Lio has six`); if (!SL_GAPES.includes(a?.st)) return;
  const [ux, uy] = slAway(e.x, e.y, [M.x, M.y]); K.from = [e.x, e.y]; K.goal = avKept(SL_ROOM, e.x + ux * 7, e.y + uy * SL_FLAT * 7); vgShakes(4, 260); slInto(e, 'reels');
}

// ---- what is there: ink, and black fire
function slBlot(x, y, long = 2600) {                   // a spot of ink. It stays for a while
  const g0 = cb.g, ms = long + Math.random() * 500, f = Math.floor(Math.random() * 4); x = Math.round(x) - 14; y = Math.round(y) - 8;
  bdAdd({ bargain: 'blot', ground: true, until: g0 + ms, draw: ctx => { const t = cb.g - g0; if (t < ms - 500 || Math.floor(t / 83) % 2 === 0) blit(ctx, SL_PIC.blot, f * 28, 0, 28, 16, x, y); } });
}
function slFlakes(x, y, many, wide = 14, high = 60) {  // dried ink. It falls upwards, as his always does
  for (let i = 0; i < many; i++) {
    const g0 = cb.g, long = 620 + Math.random() * 580, kind = Math.floor(Math.random() * 2), sway = Math.random() * 6.28, fx = x + (Math.random() * 2 - 1) * wide, fy = y - Math.random() * high;
    bdAdd({ bargain: 'flake', over: true, until: g0 + long, draw: ctx => { const ms = cb.g - g0, k = ms / long; blit(ctx, SL_PIC.flake, (kind * 4 + Math.floor(ms / 90) % 4) * 9, 0, 9, 9, Math.round(fx + 6 * Math.sin(sway + ms * 0.006)) - 4, Math.round(fy - 58 * k * k - 8 * k) - 4); } });
  }
}
const slHalfAt = (t, long, wide) => { const end = Math.min(26, long * 0.3), past = Math.max(0, (t * long - long + end) / end); return (SL_NARROW + (wide - SL_NARROW) * t) * Math.sqrt(Math.max(0, 1 - past * past)); };                    // half as wide as it is there, from him (0) to its end (1): broader all the way, and round at its end
function slOn(x, y, [ux, uy], long) {                  // of any place: how far it is along that line over the ground (0 to 1), and how far beside it
  return (px, py) => { const qx = px - x, qy = (py - y) / SL_FLAT; return [(qx * ux + qy * uy) / long, qx * uy - qy * ux]; };
}
const slBox = (x, y, [ux, uy], long, r) => { const gx = x + ux * long, gy = y + uy * long * SL_FLAT; return [Math.max(STAGE.X, Math.min(x, gx) - r), Math.max(SL_TOP + 3, Math.min(y, gy) - r), Math.min(STAGE.X + STAGE.W - 1, Math.max(x, gx) + r), Math.min(CB.H - 1, Math.max(y, gy) + r)]; };
function slEdge(x, y, way, n) {                        // so far and so broad this stroke will run
  const [long, wide] = SL_EDGE[n], at = slOn(x, y, way, long); return Object.assign(avMark(slBox(x, y, way, long, wide), (px, py) => { const [t, off] = at(px, py); return t >= 0 && t <= 1 && Math.abs(off) <= slHalfAt(t, long, wide); }, (px, py, k) => at(px, py)[0] <= k), { x, y, way, n, deg: Math.atan2(way[1], way[0]) * 180 / Math.PI, g0: cb.g, still: false });
}
const slInks = () => slInks.all ??= { ink: 0xff1a0e0e, rim: lcHue(0.808, 0.667, 0.988), rim2: lcHue(0.384, 0.235, 0.714), rim3: lcHue(0.196, 0.118, 0.384), streak: lcHue(0.329, 0.259, 0.525), hair: lcHue(0.282, 0.165, 0.549), light: lcHue(0.573, 0.376, 0.902), dull: lcHue(0.121, 0.075, 0.21) };
class SlInk {                                          // as it lies there: a stroke of the Book's, with all its ink; or one with his sword, or where one of them has run. Then it dries, in flakes, from him on (ink.gdshader)
  constructor(x, y, way, long, wide, brush, ends = false) {
    Object.assign(this, { bargain: 'ink', ground: true, x: Math.round(x), y: Math.round(y), way, long, wide, brush, ends, born: cb.g, lies: SL_LIES[+brush], until: cb.g + SL_LIES[+brush] + 400, seen: '' }); bdAdd(this);
    const [x0, y0, x1, y1] = this.box = slBox(this.x, this.y, way, long, wide + 2).map(Math.round), w = this.w = Math.max(1, x1 - x0 + 1), h = this.h = Math.max(1, y1 - y0 + 1), T = this.T = new Float32Array(w * h), O = this.O = new Float32Array(w * h), Q = new Int32Array(w * h), [ux, uy] = way; let n = 0;
    for (let j = 0, q = 0; j < h; j++) { const v = (y0 + j - this.y) / SL_FLAT; for (let i = 0; i < w; i++, q++) { const u = x0 + i - this.x, t = (u * ux + v * uy) / long, off = u * uy - v * ux; if (t >= 0 && t <= 1 && Math.abs(off) <= wide) { T[q] = t; O[q] = off; Q[n++] = q; } } } this.Q = Q.subarray(0, n);
  }
  draw(ctx) {
    const ms = cb.g - this.born, fill = Math.min(1, Math.ceil(ms / 28 + 0.5) / 4), dried = Math.floor(bdHeld((ms - this.lies) / 400, 0, 1) * 5) / 5;
    if (this.seen !== fill + '/' + dried) { this.seen = fill + '/' + dried; this.c ??= Object.assign(document.createElement('canvas'), { width: this.w, height: this.h }); this.paints(this.c.getContext('2d'), fill, dried); } ctx.drawImage(this.c, this.box[0], this.box[1]); if (!this.ends) return;
    const [ux, uy] = this.way, flat = Math.abs(ux) > 0.8; SL_WORDS.forEach((which, k) => {                                                       // whichever way it runs, one can read them: along it, or one word below the other
      const q = ms - k * 22, d = flat ? 60 + 34 * (ux < 0 ? 6 - k : k) : (uy < 0) === (k < 3) ? 138 : 98, x = this.x + ux * d + (flat ? 0 : (k % 4 - 1) * 23), y = this.y + uy * SL_FLAT * d; if (which >= 0 && q >= 0 && ms < this.lies + 200) blit(ctx, SL_PIC.end, which * 22, (q < 50 ? 0 : q < 170 ? 1 : q < this.lies ? 2 : 3) * 22, 22, 22, Math.round(x) - 11, Math.round(y) - 11); });
  }
  paints(p, fill, dried) {
    const { w, h, T, O, Q, long, wide: broad, brush } = this, im = p.createImageData(w, h), px = new Uint32Array(im.data.buffer), C = slInks(), fl = Math.floor;
    for (let n = 0; n < Q.length; n++) {
      const q = Q[n], i = q % w, j = (q - i) / w, t = T[q], off = O[q], along = t * long, lit = off < 0, wide = brush ? broad : slHalfAt(t, long, broad), u = 11 * off / wide, s = fl(u); let in_ = wide - Math.abs(off);
      if (brush) { const rag = 2.4 * slRnd(fl(along / 3), lit ? 0 : 1); if (in_ < rag || t > fill - 0.05 * slRnd(fl(off / 2), 3) || t > 0.62 && slRnd(fl(off / 1.6), 7) < (t - 0.62) * 1.9) continue; in_ -= rag; }                                              // the hairs of the brush run dry
      else { in_ = Math.min(in_ - 2.6 * slRnd(fl(along / 5), lit ? 0 : 1) * Math.min(1, t * 10), (fill - t) * long - 9 * slRnd(fl(u * 8 / 11), 3) + (fill < 1 ? 0 : 9)); if (in_ < 0) continue; }                 // its edge is ragged, and so is its front as it runs
      if (0.45 * slRnd(i >> 1, j >> 1) + 0.55 * t < dried * 1.02) continue; let c = C.ink;
      if (!brush && in_ < 1.6) c = lit || t > 0.93 ? C.rim : C.rim2; else if (!brush && in_ < 3.4) c = lit || t > 0.93 ? C.rim2 : C.rim3;
      else if (!brush && u - s < 0.42 && slRnd(s, 11) > 0.52 && slRnd(fl(along / 23 + 7 * slRnd(s, 2)), s) > 0.55) c = lit ? C.streak : C.rim3; else if (brush && slRnd(fl(off / 1.5), 11) > 0.78 && slRnd(fl(along / 38 + off), 5) > 0.3) c = C.hair;                              // it runs out in streaks; the hairs of the brush
      else if (slRnd(fl(off / 2.3), fl(along / 31 + 5 * slRnd(fl(off / 2.3), 17))) > 0.7) c = C.dull; if (brush && in_ < 2.4) c = lit ? C.light : C.hair; px[q] = c;
    }
    p.putImageData(im, 0, 0);
  }
}
class SlSwipe {                                        // the way of his sword: a stroke of the same ink, in a bow before him; there from his right to his left, and then back. Its hairs run dry as well (swipe.gdshader)
  constructor(x, y, deg, r, back) {
    const [ux, uy] = uv(deg), x0 = Math.max(STAGE.X, Math.floor(x - r)), x1 = Math.min(STAGE.X + STAGE.W, Math.ceil(x + r) + 1), y0 = Math.max(SL_TOP + 3, Math.floor(y - r * SL_FLAT)), y1 = Math.min(CB.H, Math.ceil(y + r * SL_FLAT) + 1), w = Math.max(1, x1 - x0), h = Math.max(1, y1 - y0), T = new Float32Array(w * h).fill(-1), D = new Float32Array(w * h);
    for (let j = 0, q = 0; j < h; j++) { const v = (y0 + j - y) / SL_FLAT; for (let i = 0; i < w; i++, q++) { const u = x0 + i - x, d = Math.sqrt(u * u + v * v); if (d > r || d < 16) continue; const turn = Math.atan2(v * ux - u * uy, u * ux + v * uy) * 180 / Math.PI; if (Math.abs(turn) <= SL_WIDE) { T[q] = (back ? SL_WIDE + turn : SL_WIDE - turn) / (2 * SL_WIDE); D[q] = d; } } }
    Object.assign(this, { bargain: 'swipe', ground: true, x0, y0, w, h, r, T, D, born: cb.g, until: cb.g + 640, seen: '' }); bdAdd(this);
  }
  draw(ctx) {
    const ms = cb.g - this.born, fill = Math.min(1, Math.ceil(ms / 25 + 0.5) / 5), dried = Math.floor(bdHeld((ms - 300) / 340, 0, 1) * 5) / 5;
    if (this.seen !== fill + '/' + dried) { this.seen = fill + '/' + dried; this.c ??= Object.assign(document.createElement('canvas'), { width: this.w, height: this.h }); this.paints(this.c.getContext('2d'), fill, dried); } ctx.drawImage(this.c, this.x0, this.y0);
  }
  paints(p, fill, dried) {
    const { w, h, r, T, D } = this, im = p.createImageData(w, h), px = new Uint32Array(im.data.buffer), C = slInks(), fl = Math.floor;
    for (let q = 0, i = -1, j = 0; q < w * h; q++) {
      if (++i === w) { i = 0; j++; } const t = T[q]; if (t < 0) continue; const d = D[q], hair = fl(d / 1.7), m = d / r, rag = 2.6 * slRnd(fl(t * r * 0.9), 4), in_ = r - d - rag; if (in_ < 0 || t > fill - 0.07 * slRnd(hair, 3) * (fill < 1 ? 1 : 0)) continue;
      const thin = 0.30 + 0.34 * (2 * t - 1) ** 2; if (m < thin && slRnd(hair, 5) > 0.24 + 0.9 * m / thin - 0.42 * t || t > 0.7 && slRnd(hair, 9) < (t - 0.7) * 2.2 || t < 0.05 && slRnd(hair, 6) < 0.5 - t * 8) continue;                                                      // broadest in the middle of its way; nearer to him only single hairs of it
      if (0.45 * slRnd(i >> 1, j >> 1) + 0.55 * t < dried * 1.02) continue;
      px[q] = in_ < 1.7 ? C.rim : in_ < 3.6 ? C.light : in_ < 6 ? C.hair : slRnd(hair, 12) > 0.8 && slRnd(fl(t * 9 + hair * 0.37), 5) > 0.3 ? C.hair : slRnd(hair >> 1, fl(t * 7 + 5 * slRnd(hair >> 1, 17))) > 0.7 ? C.dull : C.ink;
    }
    p.putImageData(im, 0, 0);
  }
}
class SlSea {                                          // black fire, and it runs over all there is. It eats light: where he himself keeps that out, in the long shadows of those who hold, it finds none
  constructor(x, y, who) {
    Object.assign(this, { x: Math.round(x), y: Math.round(y), who, fill: 0, landed: null, seen: '' }); this.ways = who.map(i => slAway(this.x, this.y, SL_LAMPS[i]));
    this.rows = Array.from({ length: CB.H - SL_TOP - 3 }, (_, j) => this.ways.map(w => slRow(w, (SL_TOP + 3 + j - this.y) / SL_FLAT)).filter(q => q).map(([a, b]) => [Math.max(CB.L, Math.ceil(this.x + a)), Math.min(CB.R, Math.floor(this.x + b) + 1)]).filter(([a, b]) => b > a));                                 // of each row of the ground: from where to where it is free
  }
  free(x, y) { return this.who.some(i => slShades(this.x, this.y, SL_LAMPS[i], x, y)); }
  holds(x, y) { return !this.free(x, y); }
  burns(x, y) { const ms = cb.g - this.landed - lcFar(this.x, this.y, x, y) / SL_RUNS; return this.landed !== null && ms >= 0 && ms <= SL_BURNS && this.holds(x, y); }
  draw(ctx) {                                          // red, from him outwards; and what is still to come in dots
    if (this.landed !== null && cb.g - this.landed >= 60) return; const k = this.landed !== null ? 5 : bdHeld(Math.ceil(this.fill * 5), 1, 5), as = this.landed !== null ? 'white' : k; if (this.seen !== as) { this.seen = as; this.paints(k, this.landed !== null ? LC_WHITE : LC_RED); } ctx.drawImage(this.c, CB.L, SL_TOP + 3);
  }
  paints(k, tone) {
    const c = this.c ??= Object.assign(document.createElement('canvas'), { width: CB.W, height: this.rows.length }), p = c.getContext('2d'), far = 66 * k; p.setTransform(1, 0, 0, 1, 0, 0); p.clearRect(0, 0, c.width, c.height); p.setTransform(1, 0, 0, 1, -CB.L, -SL_TOP - 3);
    if (k < 5) { p.fillStyle = tone; for (let y = SL_TOP + 3; y < CB.H; y += 3) for (let x = CB.L + (y % 6 ? 3 : 0); x < CB.R; x += 6) p.fillRect(x, y, 1, 1); } p.fillStyle = lcChecker(p, tone);
    for (let y = SL_TOP + 3; y < CB.H; y++) { const v = (y - this.y) / SL_FLAT, q = k < 5 ? Math.sqrt(Math.max(0, far * far - v * v)) : 999; if (q > 0) { const a = Math.max(CB.L, Math.round(this.x - q)), b = Math.min(CB.R, Math.round(this.x + q)); p.fillRect(a, y, b - a, 1); } }
    p.fillStyle = tone; this.rows.forEach((row, j) => { for (const [a, b] of row) p.fillRect(a - 2, j + SL_TOP + 3, b - a + 4, 1); for (const n of [j - 1, j + 1]) for (const [a, b] of this.rows[n] ?? []) p.fillRect(a, j + SL_TOP + 3, b - a, 1); }); this.rows.forEach((row, j) => { for (const [a, b] of row) p.clearRect(a, j + SL_TOP + 3, b - a, 1); });
  }
  lands() {                                            // and there it burns, tongue beside tongue: it runs up, it stands, it sinks away. Right before Lio it stays low, or one couldn't see him
    this.landed = cb.g; for (let y = SL_TOP + 14, r = 0; y < CB.H + 14; y += 14, r++) {
      const those = []; for (let x = CB.L - 4 + r % 2 * 9, n = r * 3; x < CB.R + 8; n++) { const kind = [0, 1, 2, 3, 0, 2, 1, 3][n % 8], half = [9, 7, 10, 6][kind], px = Math.round(x + Math.random() * 4 - 2), py = Math.round(y + Math.random() * 5 - 2.5), far = lcFar(this.x, this.y, px, py); x += [17, 14, 18, 13][kind]; if (far > 17 && ![[-half, 0], [half, 0], [0, 3], [0, -3]].some(([a, b]) => this.free(px + a, py + b))) those.push([px, py, far / SL_RUNS + Math.random() * 30, kind, Math.floor(Math.random() * 6)]); }
      if (those.length) bdAdd({ bargain: 'flame', y, sortY: () => y, until: cb.g + SL_BURNS + 330, draw: ctx => { const t = cb.g - this.landed, h = cb.hero; for (const [x, fy, late, kind, beat] of those) { const ms = t - late; if (ms >= 0 && ms < SL_BURNS + 60) blit(ctx, SL_PIC.blaze, (kind * 6 + (beat + Math.floor(ms / 75)) % 6) * 40, (ms < 60 || fy > h.y && fy - h.y < 50 && Math.abs(x - h.x) < 24 ? 0 : ms < SL_BURNS - 40 ? 1 : 2) * 68, 40, 68, x - 20, fy - 60); } } });
    }
  }
}
function slRow([ux, uy], v) {                          // of one row of the ground, so far below him: from where to where it lies in that long shadow
  let lo = -9999, hi = 9999; const under = (n, m) => { if (Math.abs(n) < 1e-6) { if (m < 0) hi = -Infinity; } else if (n > 0) hi = Math.min(hi, m / n); else lo = Math.max(lo, m / n); };                                // n·u ≤ m
  under(-ux, v * uy - SL_FROM); under(uy - SL_OPENS * ux, SL_HALF + v * (ux + SL_OPENS * uy)); under(-uy - SL_OPENS * ux, SL_HALF + v * (SL_OPENS * uy - ux)); return hi >= lo ? [lo, hi] : null;
}
class SlRain {                                         // ink that comes down in many places at once, or bursts up in them; each of them red before that
  constructor(where, late, { r = SL_DROP, takes = SL_FALLS[slHalf()], move = 'rain', falls = true } = {}) { Object.assign(this, { bargain: 'rain', over: true, where, r, takes, move, falls, g0: cb.g + late, at: [], mark: null, done: null }); bdAdd(this); }
  update() {
    const ms = cb.g - this.g0, M = this.mark, h = cb.hero; if (ms < 0) return; if (!M) { this.at = this.where().filter(([x, y]) => x > CB.L - 12 && x < CB.R + 12 && y > SL_TOP + this.r * SL_FLAT - 4 && y < CB.H + 8).map(q => q.map(Math.round)); if (this.at.length) this.mark = new NhReds(this.at, this.r); else this.until = cb.g; return; }
    if (this.done !== null) { if (cb.g - this.done > 80) this.until = cb.g; return; } M.fill = ms / this.takes; if (ms < this.takes) return;
    this.done = M.landed = cb.g; vgShakes(this.falls ? 3 : 4, 200); for (const [x, y] of this.at) { cdSplat(x, y, this.r > 60 ? 1 : 0); if (Math.random() < 0.4) slBlot(x, y, 900); } const [x, y] = this.at.reduce((a, b) => lcFar(...a, h.x, h.y) <= lcFar(...b, h.x, h.y) ? a : b); slHarms(this.move, (px, py) => M.holds(Math.round(px), Math.round(py)), x, y);
  }
  draw(ctx) { const left = this.takes - (cb.g - this.g0); if (!this.falls || this.done !== null || left > 300 || !this.mark) return; for (const [x, y] of this.at) blit(ctx, CD_PIC.drop, Math.floor(cb.g / 60) % 3 * 44, 0, 44, 40, x - 22, Math.round(y - left * 0.8) - 30); }
}
const slShower = many => () => {                       // one where Lio is on his way to, some close about him, and the others anywhere
  const h = cb.hero, at = [[...bdAhead(h, 130)]]; for (let n = 0; n < 240 && at.length < many; n++) { const near = n < 60 && at.length < 4, q = near ? (() => { const [ux, uy] = uv(Math.random() * 360), r = 84 + Math.random() * 46; return [h.x + ux * r, h.y + uy * r * SL_FLAT]; })() : [CB.L + 24 + Math.random() * (CB.W - 48), SL_TOP + 24 + Math.random() * (CB.H - SL_TOP - 38)]; if (q[0] > CB.L + 10 && q[0] < CB.R - 10 && q[1] > SL_TOP + 20 && q[1] < 296 && at.every(p => lcFar(...p, ...q) > 78)) at.push(q); } return at;
};
const slAround = (x, y, far, many, turn = Math.random() * 360) => () => Array.from({ length: many }, (_, i) => { const [ux, uy] = uv(turn + 360 * i / many); return [x + ux * far, y + uy * far * SL_FLAT]; });

// ---- those who are nothing but ink
function slStamp(r) {                                  // a round spot on the ground, with hard edges: ink with light along its edge, and only the ink
  const all = slStamp.all ??= {}; return all[r] ??= ['#6a3fc0', '#0d0918'].map((tone, n) => { const q = r - n * 1.6, c = Object.assign(document.createElement('canvas'), { width: 2 * r + 2, height: 2 * r + 2 }), p = c.getContext('2d'); p.fillStyle = tone; for (let y = -r; y <= r; y++) { const v = (y + 0.5) / SL_FLAT, w = q * q - v * v; if (w > 0) { const b = Math.round(Math.sqrt(w)); p.fillRect(r + 1 - b, r + 1 + y, 2 * b, 1); } } return c; });
}
function slWet(ctx, pts, r) { if (pts.length) for (const c of slStamp(r)) for (const [x, y] of pts) ctx.drawImage(c, Math.round(x) - r - 1, Math.round(y) - r - 1); }                                   // all of them as one spot
function slInky(ctx, [action, f, dir], x, y, up = 1) {  // Lio, in nothing but ink. Up to now so much of him has come out of the floor
  const pad = (k, shifts, tone) => { const p = glPad(k, W, H); for (const [dx, dy] of shifts) p.drawImage(o.canvas, dx, dy); p.globalCompositeOperation = 'source-in'; p.fillStyle = tone; p.fillRect(0, 0, W, H); p.globalCompositeOperation = 'source-over'; return p; }, o = glPad('slLio', W, H); drawHero(o, cbWeapon(), action, dir, f, AX, AY, { aura: false, power: false, noShadow: true });
  o.globalCompositeOperation = 'source-atop'; o.globalAlpha = 0.86; o.fillStyle = '#0d0918'; o.fillRect(0, 0, W, H); const p = pad('slRim', [[1, 0], [0, 1]], '#7a4cc8'), lit = pad('slLit', [[-1, 0], [0, -1]], '#ceaafc'); p.drawImage(lit.canvas, 0, 0); p.globalAlpha = 1; p.drawImage(o.canvas, 0, 0);
  const under = Math.round((1 - up) * 40), high = AY + 2 - under; if (up >= 1) ctx.drawImage(p.canvas, Math.round(x) - AX, Math.round(y) - AY); else if (high > 0) ctx.drawImage(p.canvas, 0, 0, W, high, Math.round(x) - AX, Math.round(y) - AY + under, W, high);
}
function slWas(t) { const all = slOf().trail; let i = all.length - 1; while (i > 0 && all[i][0] > t) i--; return all[i]; }                                                                                                   // where Lio was then, and how he stood
function slPath(from, to) {                            // and all the way that he went between those two moments
  const out = []; let last = null; for (const q of slOf().trail) { if (q[0] < from) continue; if (q[0] > to) break; if (!last || Math.hypot(q[1] - last[0], (q[2] - last[1]) / SL_FLAT) >= 4) out.push(last = [q[1], q[2]]); } return out;
}
class SlDouble {                                       // Lio's own shadow. It gets up where he stands, and runs after him, in his own steps; what lies before it is red, and behind it the ink is still wet. One blow, and it is only a spot on the floor. But it gets up again
  constructor(late, wait) { Object.assign(this, { bargain: 'double', late, x: -999, y: -999, born: null, starts: slOf().clock + wait, red: null, key: '', wet: [], leaves: null }); bdAdd(this); }
  sortY() { return this.y; }
  up() { return this.born !== null && slOf().clock - this.born >= SL_GETS_UP && this.leaves === null; }
  near() { return this.up() ? this : { x: -999, y: -999 }; }
  aims() { return this.up(); }
  struck() { if (!this.up()) return; const K = slOf(); slFlakes(this.x, this.y, 5, 8, 34); for (let i = 0; i < 3; i++) slBlot(this.x + Math.random() * 24 - 12, this.y + Math.random() * 12 - 6, 700); cbImpact('slash-hit', this.x, this.y - 16); this.born = null; this.red = null; this.wet = []; this.starts = K.clock + 1300; }
  goes() { if (this.leaves !== null) return; this.leaves = cb.g; this.red = null; this.until = cb.g + 260; if (this.born === null) this.until = cb.g; }
  update() {
    const K = slOf(), t = K.clock, h = cb.hero; if (this.leaves !== null || !K.trail?.length) return; if (this.born === null) { if (t < this.starts) return; this.born = t; }
    const at = Math.max(this.born, t - this.late), was = this.was = slWas(at); [this.x, this.y] = [was[1], was[2]]; const way = slPath(at, t - 240), key = [this.x, this.y, ...(way[way.length - 1] ?? [])].map(v => Math.round(v / 2)).join(); if (key !== this.key) { this.key = key; const all = [[this.x, this.y], ...way]; if (this.red) this.red.has(all); else this.red = new NhReds(all, SL_STEPS); this.red.fill = 1; }
    this.wet = this.up() ? [...slPath(Math.max(this.born, at - SL_WETS), at), [this.x, this.y]] : []; if (this.up()) slHarms('double', (x, y) => this.holds(x, y), this.x, this.y);
  }
  holds(x, y) { return this.wet.some(q => lcFar(...q, x, y) <= SL_STEPS); }
  floor(ctx) { this.red?.draw(ctx); if (this.born !== null) slWet(ctx, this.up() ? this.wet : [[this.x, this.y]], SL_STEPS); }
  draw(ctx) { if (this.born === null || !this.was) return; const up = this.leaves !== null ? 1 - (cb.g - this.leaves) / 260 : (slOf().clock - this.born) / SL_GETS_UP; slInky(ctx, this.was.slice(3), this.x, this.y, bdHeld(Math.ceil(up * 6) / 6, 0, 1)); }
}
function slSix(x, y) {                                 // six places round there. Where the ground ends one of them stands on the other side, further out
  const turn = Math.random() * 60, far = SL_AROUND[slHalf()]; return Array.from({ length: 6 }, (_, i) => { const w = uv(turn + 60 * i), all = slReach({ x, y }, w), back = slReach({ x, y }, [-w[0], -w[1]]), r = all >= 64 ? Math.min(all, far) : -Math.min(back, far + 34); return [Math.round(x + w[0] * r), Math.round(y + w[1] * r * SL_FLAT)]; });
}
class SlTwin {                                         // one of his six shadows. It runs along the floor to its place, and lies there; it gets up, with his sword, and runs right through where Lio stands. It falls to one blow
  constructor([x, y], from) { Object.assign(this, { bargain: 'twin', x, y, at: [x, y], from, st: 'slides', g0: cb.g, view: 2, way: [0, 1], reach: 0 }); bdAdd(this); }
  sortY() { return ['slides', 'lies'].includes(this.st) ? this.y - 14 : this.y; }
  does(st) { this.st = st; this.g0 = cb.g; }
  up() { return this.st === 'stands' && cb.g - this.g0 > 170; }
  near() { return this.up() ? this : { x: -999, y: -999 }; }
  aims() { return this.up(); }
  looks() { this.view = glDir(Math.atan2(this.way[1], this.way[0]) * 180 / Math.PI); }
  struck() { if (!this.up()) return; const e = slIt(); this.until = cb.g; slFlakes(this.x, this.y, 9, 12, 60); for (let i = 0; i < 4; i++) slBlot(this.x + Math.random() * 40 - 20, this.y + Math.random() * 20 - 10, 900); cbImpact('slash-hit', this.x, this.y - 30); if (e && !e.dead) slLoses(e, SL_PART, this); }
  update() { const ms = cb.g - this.g0; if (this.st === 'slides' && ms >= SL_SLIDES) this.does('lies'); else if (this.st === 'brakes' && ms >= 330) this.until = cb.g; }
  draw(ctx) {
    const ms = cb.g - this.g0, [x, y] = this.at; if (this.st === 'slides') { const k = ms / SL_SLIDES; for (let i = 0; i < 4; i++) { const q = bdHeld(k - i * 0.07, 0, 1), e = q * q * (3 - 2 * q); blit(ctx, SL_PIC.blot, (i + Math.floor(ms / 60)) % 4 * 28, 0, 28, 16, Math.round(this.from[0] + (x - this.from[0]) * e) - 14, Math.round(this.from[1] + (y - this.from[1]) * e) - 8); } return; }
    const f = { lies: () => 0, stands: () => ms < 415 ? [1, 2, 3, 4, 4][Math.floor(ms / 83)] : 5, runs: () => 6, brakes: () => ms < 110 ? 7 : [3, 2, 1, 0][Math.min(3, Math.floor((ms - 110) / 55))] }[this.st](); if (f > 2) groundShadow(ctx, Math.round(this.x), Math.round(this.y)); blit(ctx, SL_PIC.twin, f * 140, this.view * 126, 140, 126, Math.round(this.x) - 70, Math.round(this.y) - 100);
  }
}
function slLanes(those) {                              // the ways of all of them, as one red area
  const on = those.map(o => [o.x, o.y, ...o.way, o.reach + 14]), boxes = on.map(([x, y, ux, uy, long]) => slBox(x, y, [ux, uy], long, SL_TWIN + 2)), box = [0, 1, 2, 3].map(i => Math.round(boxes.reduce((v, b) => i < 2 ? Math.min(v, b[i]) : Math.max(v, b[i]), i < 2 ? 1e9 : -1e9)));
  return avMark(box, (px, py) => { for (const [x, y, ux, uy, long] of on) { const dx = px - x, dy = (py - y) / SL_FLAT, t = dx * ux + dy * uy, off = dx * uy - dy * ux; if (t >= 0 && t <= long && off <= SL_TWIN && off >= -SL_TWIN) return true; } return false; }, (px, py, k) => { for (const [x, y, ux, uy, long] of on) { const dx = px - x, dy = (py - y) / SL_FLAT, t = dx * ux + dy * uy, off = dx * uy - dy * ux; if (t >= 0 && t <= long * k && off <= SL_TWIN && off >= -SL_TWIN) return true; } return false; });
}
class SlVolley {                                       // those who run at once
  constructor(those, late, takes, follows = 0.35) { Object.assign(this, { bargain: 'volley', ground: true, those, g0: cb.g + late, takes, follows, mark: null, key: '', stand: false, ran: null }); bdAdd(this); }
  update() {
    const ms = cb.g - this.g0, h = cb.hero; if (ms < 0) return; const live = this.those.filter(o => o.until > cb.g); if (!live.length) { this.mark = null; this.ran ??= cb.g; this.until = cb.g; return; }
    if (!this.stand) { this.stand = true; for (const o of live) o.does('stands'); }
    if (this.ran === null) {
      const k = ms / this.takes, X = Math.round(h.x), Y = Math.round(h.y); if (k < this.follows && (!this.to || Math.hypot(X - this.to[0], Y - this.to[1]) >= 3)) { this.to = [X, Y]; for (const o of live) { const far = lcFar(...o.at, X, Y); o.way = far > 2 ? slAway(X, Y, o.at) : [0, 1]; o.reach = Math.round(Math.min(slReach(o, o.way), far + SL_ON)); o.looks(); } this.key = ''; }
      const key = this.to.join() + live.length; if (key !== this.key) { this.key = key; this.mark = slLanes(live); } this.mark.fill = k; if (ms < this.takes) return;
      this.ran = cb.g; this.mark.landed = cb.g; slOf().marks.push(this.mark); vgShakes(3, 220); for (const o of live) { o.does('runs'); if (!live.some(q => q.inked && Math.abs(q.way[0] * o.way[1] - q.way[1] * o.way[0]) < 0.05)) { o.inked = true; new SlInk(...o.at, o.way, o.reach + 14, SL_TWIN, true); } }                                                                 // (two who come from both ends of one line leave one)
    }
    const run = (cb.g - this.ran) / SL_FLIES, q = 1 - (1 - Math.min(1, run)) ** 1.8; for (const o of live) { o.x = Math.round(o.at[0] + o.way[0] * o.reach * q); o.y = Math.round(o.at[1] + o.way[1] * o.reach * q * SL_FLAT); const in_ = (x, y) => { const dx = x - o.at[0], dy = (y - o.at[1]) / SL_FLAT, t = dx * o.way[0] + dy * o.way[1]; return t >= 0 && t <= Math.min(o.reach + 14, o.reach * q + 34) && Math.abs(dx * o.way[1] - dy * o.way[0]) <= SL_TWIN; }; if (run < 1.1) slHarms('twin', in_, h.x - o.way[0] * 9, h.y - o.way[1] * 5); }
    if (run >= 1.1) { for (const o of live) o.does('brakes'); this.mark = null; this.until = cb.g; }
  }
}

// ---- the six
class SlLamp {                                         // one of the six lights. It burns high while whoever brought it holds it against the fire; and with that over it, it bends, and holds
  constructor(who) { const [x, y] = SL_LAMPS[who]; Object.assign(this, { bargain: 'lamp', who, x, y, since: null, high: false, bends: [0, 0], next: 0 }); bdAdd(this); }
  sortY() { return this.y; }
  kindles() { this.since = cb.g; this.flares(); }
  flares() { hvSparks(this.x, this.y, 20, this.who, 7); }
  bent() { return cb.g >= this.bends[0] && cb.g < this.bends[1]; }
  lit() { return this.since !== null; }
  update() { if (this.high && this.lit() && cb.g >= this.next) { this.next = cb.g + 330; hvSparks(this.x, this.y, 24, this.who, 1, 9); } }
  floor(ctx) { if (this.lit() && (!this.bent() || Math.floor(cb.g / 83) % 2 === 0)) blit(ctx, HV_PIC.glow, 0, this.who * 38, 60, 38, this.x - 30, this.y + 2 - 19); }
  draw(ctx) { blit(ctx, HV_PIC.lamp, (!this.lit() ? 0 : this.bent() ? 1 : 1 + (Math.floor(cb.g / (this.high ? 84 : 150)) + this.who) % 3) * 16, this.who * 30, 16, 30, this.x - 8, this.y - 27); }
}
const slFacing = (x, y) => Math.abs(x) >= Math.abs(y) ? x < 0 ? 1 : 2 : y < 0 ? 3 : 0;                                     // of the four views that the companions have: down, left, right, up
class SlMate {                                         // who has brought the lamp. When Lio strikes him, whoever stands behind him comes and strikes too
  constructor(who) { const [x, y] = SL_HOMES[who]; Object.assign(this, { bargain: 'mate', who, x, y, does: 'stands', since: 0, from: [x, y], to: [x, y], side: [0, 1], struckIt: false, late: 0 }); bdAdd(this); }
  sortY() { return this.y; }
  turns(next) { this.does = next; this.since = cb.g; }
  raises() { if (['stands', 'holds'].includes(this.does)) this.turns('raised'); }
  lowers() { if (['raised', 'holds'].includes(this.does)) this.turns('stands'); }
  holds() { if (['raised', 'stands'].includes(this.does)) this.turns('holds'); }
  comes(side) { this.side = side; this.from = [this.x, this.y]; this.struckIt = false; this.turns('comes'); }
  update(step) {
    const ms = cb.g - this.since, e = slIt(); if (['comes', 'strikes'].includes(this.does) && !this.struckIt) { if (!e || e.dead || e.away || e.outside) { this.turns('goes'); return; } this.to = [Math.round(e.x + this.side[0] * 24), Math.round(Math.max(SL_TOP + 5, e.y + this.side[1] * SL_FLAT * 24))]; }              // (wherever he goes meanwhile)
    if (this.does === 'comes') {
      const k = Math.min(1, ms / 230); [this.x, this.y] = [0, 1].map(i => Math.round(this.from[i] + (this.to[i] - this.from[i]) * k)); if (Math.floor(ms / 50) !== this.late) { this.late = Math.floor(ms / 50); hvSparks(this.x, this.y, 14, this.who, 2, 8); } if (k >= 1) this.turns('strikes');                                   // (so fast that he leaves light behind him)
    } else if (this.does === 'strikes') { const i = 2 + Math.floor(ms / 66); if (!this.struckIt) [this.x, this.y] = this.to; if (i >= 4 && !this.struckIt) { this.struckIt = true; slStruckBy(e, this.who); } if (i > 8) this.turns('goes'); }
    else if (this.does === 'goes') { const [gx, gy] = SL_HOMES[this.who], d = Math.hypot(gx - this.x, gy - this.y), px = 0.185 * step; if (d <= px) { [this.x, this.y] = [gx, gy]; this.turns('stands'); } else { this.x += (gx - this.x) / d * px; this.y += (gy - this.y) / d * px; } }
  }
  draw(ctx) {
    const e = slIt(), ms = cb.g - this.since, x = Math.round(this.x), y = Math.round(this.y), looks = e ? slFacing(e.x - this.x, e.y - this.y) : 0, [gx, gy] = this.does === 'comes' ? [this.to[0] - this.from[0], this.to[1] - this.from[1]] : [SL_HOMES[this.who][0] - this.x, SL_HOMES[this.who][1] - this.y]; let row = looks, f = Math.floor((cb.g + this.who * 130) / 140) % 10, dx = 0, dy = 0;
    if (this.does === 'raised') { row = 8 + looks; f = 2; dy = -(Math.floor(ms / 250) % 2); } else if (this.does === 'holds') { row = 8 + looks; f = 1; dx = slOf().lamps[this.who].bent() ? Math.floor(cb.g / 66) % 2 : 0; } else if (this.does === 'comes') { row = 4 + slFacing(gx, gy); f = Math.floor(ms / 50) % 8; }
    else if (this.does === 'strikes') { row = 8 + looks; f = Math.min(7, 2 + Math.floor(ms / 66)); } else if (this.does === 'goes') { row = 4 + slFacing(gx, gy); f = Math.floor(ms / 80) % 8; } groundShadow(ctx, x, y); blit(ctx, SL_FRIENDS[this.who], f * 64, row * 56, 64, 56, x - 32 + dx, y - 46 + dy);
  }
}

// ---- the Book
const slFlips = () => { slOf().book.flips = cb.g - 750; };
const slWrites = (page, ms = 500) => Object.assign(slOf().book, { page, ms, since: cb.g }), slBlanks = () => { const { page } = slOf().book; if (page >= 0 && page < 5) slWrites(5); };          // 0 to 3 it writes, 4 its pages are black, 5 all the ink runs off them; and then it begins again
function slBook(ctx) {                                 // it comes down out of the dark, and turns its own pages
  const N = slOf().book, on = cb.g - N.since; if (N.came === null || N.gone) return; const ms = cb.g - N.came, k = bdHeld(ms / 1000, 0, 1), y = Math.round(N.y) - 72 - Math.round(110 * (1 - k) ** 2) - Math.round(1.5 * Math.sin(ms * 0.0026)); if (N.page === 5 && on >= 750) { N.page = -1; N.flips = cb.g - 1125; }
  if (N.page >= 0) { blit(ctx, SL_PIC.writes, (N.page === 4 ? Math.floor(on / 83) % 6 : Math.min(5, Math.floor(on * 6 / N.ms))) * 72, N.page * 80, 72, 80, Math.round(N.x) - 36, y); return; } const f = Math.floor((cb.g - N.flips) / 125); blit(ctx, SL_BOOK, (f < 18 ? f : Math.floor(ms / 167) % 16) * 72, f < 18 ? 80 : 0, 72, 80, Math.round(N.x) - 36, y);
}
function slFlees() {                                   // it has nobody left to write with. It shuts, hangs there for a moment, and flutters off into the dark
  const N = slOf().book, g0 = cb.g, x0 = N.x, y0 = N.y; N.gone = true; bdAdd({ bargain: 'bird', over: true, until: g0 + 2400, draw: ctx => {
    const ms = cb.g - g0, k = (ms - 900) / 1500; if (k < 0) { blit(ctx, SL_PIC.bird, Math.min(1, Math.floor(ms / 100)) * 72, 0, 72, 80, Math.round(x0) - 36, y0 - 72 + (ms > 500 ? Math.round(2 * Math.sin(ms * 0.02)) : 0)); return; }
    blit(ctx, SL_PIC.bird, (2 + Math.floor(ms / 75) % 4) * 72, 0, 72, 80, Math.round(x0 - 34 * Math.sin(k * 9) * (1 - 0.4 * k) + 60 * k) - 36, Math.round(y0 - 110 * k * k - 8 * Math.abs(Math.sin(k * 20))) - 72);
  } });
}

// ---- how it goes on
function slStart(e, A) {
  const K = slOf(), a = e.act = { kind: 'bargain', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true }; if (!K.on) { slBegins(e, a); return; } if (e.hp <= slLeast(e)) { slTurns(e); return; }
  const turns = SL_TURNS[slHalf()]; K.id = turns[K.turn++ % turns.length]; K.times = 0; a.A = slMove(K.id);
  switch (K.id) {
    case 'waiting': if (slFirst('waiting' + slHalf())) slHeSays(e, SL_NAMES.waiting, 700); slEnter(e, a, 'stalk'); break;
    case 'fall': slHeSays(e, SL_NAMES.fall); K.from = [e.x, e.y]; K.goal = SL_MID; slEnter(e, a, 'centres'); break;
    case 'mirror': slHeSays(e, SL_NAMES.mirror); K.trail = []; SL_DOUBLES[slHalf()].forEach((late, i) => new SlDouble(late, 120 + 820 * i)); K.from = [e.x, e.y]; K.goal = slMirrored(cb.hero.x, cb.hero.y); slEnter(e, a, 'glides'); if (slFirst('double')) cbLog("Lio's own shadow gets up, and runs after him. Keep going, or strike it"); break;
    case 'end': slHeSays(e, SL_NAMES.end, 500); K.way = nhToHim(e); K.count = 0; slEnter(e, a, 'raise'); break;
    case 'enough': slHeSays(e, SL_NAMES.enough, 700); slSees(e); slEnter(e, a, 'tears'); if (slFirst('six')) cbLog('His six shadows tear loose, and get up. Each of them falls to one blow'); break;
  }
}
function slEnter(e, a, st) { const K = slOf(), turning = K.then === 'swells'; a.st = st; a.g0 = cb.g; a.did = a.helped = false; e.since = cb.g; e.gbLift = 0; e.away = ['waits', 'gone', 'plunges'].includes(st); e.outside = e.away || ['crashes', 'ends'].includes(st) || ['sinks', 'rises'].includes(st) && turning; }
function slInto(e, st) { const a = slAct(e) ?? (e.act = { kind: 'bargain', A: slMove('waiting'), g0: cb.g, hit: Infinity, x: e.x, y: e.y, struck: true }); a.end = Infinity; a.rest = undefined; slEnter(e, a, st); }          // whatever he was about to do
function slRests(e, a, ms = BOSSES[e.boss].rest[slHalf()]) { const K = slOf(); K.mark = null; slLowers(); for (const o of slAll('double')) o.goes(); K.trail = null; e.outside = e.away = false; e.since = cb.g; a.end = cb.g; a.rest = ms; }
function slBegins(e, a) {                              // a round place, with a dome of dark over it, and nothing on it but the six
  const K = slOf(); K.on = true; [e.x, e.y] = [120, 146]; e.aim = 90; e.view = e.want = 2; PILLARS.length = 0; PILLARS.push(Object.assign([CB.L - 20, SL_TOP, CB.W + 40, 130], { hall: true })); a.A = { id: 'begins', name: 'Shadow Lio' };
  K.lamps = SL_LAMPS.map((_, i) => new SlLamp(i)); K.mates = SL_LAMPS.map((_, i) => new SlMate(i)); bdAdd({ bargain: 'air', ground: true, update: step => slLives(e, step) }); bdAdd({ bargain: 'book', sortY: () => K.book.y - 46, draw: slBook }); bdAdd({ bargain: 'under', sortY: () => e.y - 0.2, draw: ctx => slLines(ctx, e, 0) }); bdAdd({ bargain: 'over', sortY: () => e.y + 0.2, draw: ctx => slOver(ctx, e) }); slEnter(e, a, 'waits');
}
const slSide = e => e.x <= 120 ? 1 : -1;               // where there is more room beside him
const SL_BUSY = ['sinks', 'rises', 'gone', 'plunges', 'crashes', 'swells'];                                                 // and then nothing else begins with him
function slLives(e, step) {                            // whatever he does
  const K = slOf(), t = cb.g, h = cb.hero, st = slAct(e)?.st, N = K.book; K.clock += step; if (K.trail) { K.trail.push([K.clock, h.x, h.y, ...cbHeroPose()]); while (K.trail[0][0] < K.clock - 2700) K.trail.shift(); } K.marks = K.marks.filter(m => t - m.landed < 60); if (e.dead) return; const [ax, ay] = SL_BUSY.includes(st) ? K.goal : [e.x, e.y];
  const near = !N.gone && (['raise', 'closes', 'counts', 'full'].includes(st) || N.page === 5 || st === 'fell' && !slAct(e).did); if (st === 'waits' || ay > 206 || Math.abs(ax - 120) > 62 || st === 'ends' && t - slAct(e).g0 > SL_ENDS_SO[2] - 200) N.beside = 0; else if (!N.beside) N.beside = ax >= 120 ? -50 : 50;                                                       // the Book is white, and he is black: it hovers beside him, not behind him. And to write for him it comes to where he is, till all has run off it
  { const [gx, gy] = near ? [e.x + slSide(e) * SL_NEXT, e.y] : [120 + N.beside, 87], d = Math.hypot(gx - N.x, gy - N.y), q = d ? Math.min(1, (Math.abs(gy - N.y) > 0.01 ? 0.36 : 0.081) * step / d) : 0; N.x += (gx - N.x) * q; N.y += (gy - N.y) * q; } if (K.sea) { const [hx, hy] = [Math.round(h.x), Math.round(h.y)]; if (t - K.sea.landed > SL_BURNS + 460) K.sea = null; else if (K.sea.burns(hx, hy)) slHarms('fire', (x, y) => K.sea.burns(Math.round(x), Math.round(y)), K.sea.x, K.sea.y); }                                             // (it goes on burning, whatever he does next)
  if (e.scripted || st === 'waits') return; e.hp = Math.max(e.hp, slLeast(e)); K.inside = K.raised.length && slCasts(e) ? slShadowOf(e, h.x, h.y) : -1; if (st && e.hp <= slLeast(e) && !SL_BUSY.includes(st)) { slTurns(e); return; }
  if (!e.away && !e.outside && t >= K.help && !['reels', 'dazed'].includes(st)) for (let i = 0; i < 6; i++) if (K.mates[i].does === 'stands' && t >= K.rests[i] && lcFar(e.x, e.y, K.mates[i].x, K.mates[i].y) < 44) { slComes(e, i, slAway(K.mates[i].x, K.mates[i].y, [e.x, e.y])); break; }                                   // whom he comes that near strikes by himself
}
function slOff() {                                     // whatever is on its way comes to nothing
  const K = slOf(); K.mark = null; K.sea = null; K.edge = null; K.lines.level = -1; K.trail = null; slBlanks(); for (const k of ['rain', 'volley', 'flame']) for (const o of slAll(k)) { o.mark = null; o.until = cb.g; } for (const o of slAll('twin')) { slFlakes(o.x, o.y, 4, 10, 50); o.until = cb.g; } for (const o of slAll('double')) o.goes(); slLowers();
}
function slTurns(e) {                                  // half his strength is gone; or all of it
  const K = slOf(); slOff(); e.venom = e.burn = e.chill = e.static = e.rend = e.dazzleUntil = 0; e.marked = false; e.frozenUntil = e.stunUntil = e.pinnedUntil = e.statueUntil = 0; if (K.second) { e.scripted = true; e.hp = 0; slInto(e, 'ends'); e.act.A = { id: 'no', name: 'No' }; for (const m of K.mates) m.raises(); return; }
  K.from = [e.x, e.y]; K.goal = SL_MID; K.then = 'swells'; slInto(e, 'sinks'); slBlot(e.x, e.y, 1400);                        // into his own ink, and out of it in the middle
}

// ---- how it begins
function slWaits(e, a, ms, over) {                     // six lights; it comes down; hello, Lio
  const K = slOf(); K.lamps.forEach((l, i) => { if (l.since === null && ms >= 120 + 80 * i) l.kindles(); }); if (ms >= 420 && K.book.came === null) { K.book.came = K.book.flips = cb.g; cbLog('A book comes down out of the dark, and turns its own pages'); }
  if (ms >= 1000 && slFirst('hello')) { ldSays(96, 98, 'HELLO,', 700); const g0 = cb.g; bdAdd({ bargain: 'name', over: true, until: g0 + 1200, draw: ctx => blit(ctx, SL_PIC.name, Math.min(3, Math.floor((cb.g - g0) / 110)) * 52, 0, 52, 26, 119, 91) }); }
  if (ms >= 1500 && slFirst('ink')) {                  // the ink runs off its pages: it gets there first, and it runs out from above
    const g0 = cb.g, x = e.x - 12, y = e.y - 78; cbLog('Ink runs off its pages, and stands up: Lio, if he had said yes');
    bdAdd({ bargain: 'stream', y: e.y + 1, until: g0 + 1150, draw: ctx => { const q = cb.g - g0, hgt = Math.floor(84 * bdHeld(q / 200, 0, 1)), cut = Math.floor(78 * bdHeld((q - 890) / 260, 0, 1)); if (hgt > cut) blit(ctx, SL_PIC.stream, Math.floor(q / 83) % 4 * 24, cut, 24, hgt - cut, x, y + cut); } });
  }
  if (ms >= SL_FORMS) { e.away = false; if (cb.g >= (K.flaked ?? 0)) { K.flaked = cb.g + 200; slFlakes(e.x, e.y, 1, 16, 30); } } if (over) slRests(e, a, 60);
}
const SL_FORMS = 1700;                                 // ms: from there on it stands up

// ---- No More Waiting
const slStep = (e, [gx, gy], px) => { const d = Math.hypot(gx - e.x, gy - e.y), k = Math.min(1, px / (d || 1)); e.x += (gx - e.x) * k; e.y += (gy - e.y) * k; slOf().walked += Math.min(px, d); };
const slReach = (e, [ux, uy]) => { let far = 9999; const [x0, y0, x1, y1] = SL_ROOM; if (ux > 0.001) far = Math.min(far, (x1 - e.x) / ux); if (ux < -0.001) far = Math.min(far, (x0 - e.x) / ux); if (uy > 0.001) far = Math.min(far, (y1 - e.y) / uy / SL_FLAT); if (uy < -0.001) far = Math.min(far, (y0 - e.y) / uy / SL_FLAT); return Math.max(0, far); };          // px over the ground: so far he can go that way
function slAimsRush(e) {                               // red: the way he is about to run, right through where Lio stands, and on
  const K = slOf(), h = cb.hero, far = Math.max(1, lcFar(e.x, e.y, h.x, h.y)); K.way = far > 2 ? nhToHim(e) : [0, 1]; slSees(e); const all = slReach(e, K.way), to = Math.min(all, far + SL_PASSES); K.reach = Math.round(to < far + 36 ? Math.max(0, far - 44) : to);                                // (with a wall behind Lio he stops before him)
  const deg = Math.atan2(K.way[1], K.way[0]) * 180 / Math.PI, long = Math.max(K.reach + 12, far + 30); if (K.mark && Math.abs(angDiff(deg, K.mark.deg)) <= 3 && Math.abs(K.mark.long - long) < 5) return;
  K.from = [Math.round(e.x), Math.round(e.y)]; K.mark = Object.assign(avLane(...K.from, K.from[0] + K.way[0] * long, K.from[1] + K.way[1] * long * SL_FLAT, SL_RUSH), { deg, long, way: K.way });
}
function slAimsCut(e, r) {                             // a red fan, from where he will stand
  const K = slOf(), h = cb.hero; K.way = lcFar(e.x, e.y, h.x, h.y) > 2 ? nhToHim(e) : [0, 1]; slSees(e); const deg = Math.atan2(K.way[1], K.way[0]) * 180 / Math.PI; if (K.mark?.r === r && Math.abs(angDiff(deg, K.mark.deg)) <= 4 && lcFar(...K.from, e.x, e.y) < 1) return;
  K.from = [e.x, e.y]; K.goal = avKept(SL_ROOM, e.x + K.way[0] * SL_LUNGE, e.y + K.way[1] * SL_FLAT * SL_LUNGE).map(Math.round); K.mark = Object.assign(hvFan(...K.goal, r, deg, SL_WIDE), { r, deg });
}
function slLands(e, move, more = 2) { const K = slOf(), M = K.mark; M.landed = cb.g; K.marks.push(M); K.mark = null; vgShakes(more, 180); return slHarms(move, (x, y) => M.holds(Math.round(x), Math.round(y)), e.x, e.y); }
function slWaitsNoMore(e, a, ms, k, over, step) {
  const K = slOf(), h = cb.hero, next = st => slEnter(e, a, st), far = lcFar(e.x, e.y, h.x, h.y);
  switch (a.st) {
    case 'stalk': K.still = far <= SL_NEAR; if (!K.still) { slStep(e, avKept(SL_ROOM, h.x, h.y), SL_PACE * step); slSees(e); } if (over) next(far <= SL_NEAR ? 'cut_up' : 'gathers'); break;
    case 'gathers': if (k < 0.3 || !K.mark) slAimsRush(e); K.mark.fill = ms / (slFor('gathers') + 60); if (over) next('dash'); break;
    case 'dash': {
      const q = 1 - (1 - k) ** 2.2, M = K.mark ?? a.runs; if (!a.did) { a.did = true; a.runs = M; M.landed = cb.g; K.marks.push(M); K.mark = null; vgShakes(3, 200); new SlInk(...K.from, M.way, K.reach + 16, SL_RUSH, true); }                                                                    // and what he leaves behind him is ink
      e.x = Math.round(K.from[0] + M.way[0] * K.reach * q); e.y = Math.round(K.from[1] + M.way[1] * K.reach * q * SL_FLAT); if (Math.floor(ms / 66) !== Math.floor((ms - step) / 66)) slBlot(e.x, e.y, 900);
      const there = (x, y) => M.holds(Math.round(x), Math.round(y)) && (x - K.from[0]) * M.way[0] + (y - K.from[1]) / SL_FLAT * M.way[1] <= K.reach * q + 34; slHarms('rush', there, h.x - M.way[0] * 9, h.y - M.way[1] * 5); if (over) next('cut_up'); break;
    }
    case 'cut_up': if (k < 0.35 || !K.mark) slAimsCut(e, SL_CUT[0]); K.mark.fill = ms / (slFor('cut_up') + SL_BLOW); if (over) next('cut'); break;
    case 'cut': case 'back': {
      const first = a.st === 'cut'; if (!a.did) { const q = Math.min(1, ms / SL_BLOW); [e.x, e.y] = [0, 1].map(i => Math.round(K.from[i] + (K.goal[i] - K.from[i]) * q)); if (ms >= SL_BLOW) { a.did = true; const w = K.way, [gx, gy] = K.goal, { r, deg } = K.mark; slLands(e, first ? 'cut' : 'back', 3); new SlSwipe(gx, gy, deg, r, !first); for (const d of [-60, -20, 20, 60]) { const [ux, uy] = uv(Math.atan2(w[1], w[0]) * 180 / Math.PI + d), q2 = r * (0.62 + Math.random() * 0.4); if (gy + uy * q2 * SL_FLAT > SL_TOP + 8) slBlot(gx + ux * q2, gy + uy * q2 * SL_FLAT, 1400); } } }
      if (a.did && ms >= SL_BLOW + 66) { if (!K.mark) { if (first) slAimsCut(e, SL_CUT[1]); else K.mark = slRing(e); } K.mark.fill = (ms - SL_BLOW - 66) / (349 + slFor(first ? 'back_up' : 'swing_up')); }                                              // and back again, at where Lio is now; and then once round himself
      if (over) next(first ? 'back_up' : 'swing_up'); break;
    }
    case 'back_up': case 'swing_up': K.mark.fill = (266 + ms) / (349 + slFor(a.st)); if (over) next(a.st.slice(0, -3)); break;
    case 'swing': {
      if (!a.did && ms >= SL_BLOW) { a.did = true; slLands(e, 'swing', 4); const g0 = cb.g, x = Math.round(e.x) - 144, y = Math.round(e.y) - 92; bdAdd({ bargain: 'whirl', ground: true, until: g0 + 330, draw: ctx => { const up = Math.max(0, SL_TOP + 3 - y); blit(ctx, SL_PIC.whirl, Math.min(4, Math.floor((cb.g - g0) / 66)) * 288, up, 288, 184 - up, x, y + up); } }); } else if (K.mark) K.mark.fill = 1;
      if (over) { if (slHalf() && !K.times) { K.times = 1; next('gathers'); } else slRests(e, a); } break;                                                                                     // later on he is not done with that: all of it once more
    }
  }
}
function slRing(e) { const x = Math.round(e.x), y = Math.round(e.y), [r0, r1] = SL_RING, far = (px, py) => lcFar(x, y, px, py); return avMark([x - r1, Math.max(SL_TOP + 3, y - r1 * SL_FLAT), x + r1, y + r1 * SL_FLAT], (px, py) => { const d = far(px, py); return d <= r1 && d >= r0; }, (px, py, k) => far(px, py) <= r0 + (r1 - r0) * k); }          // at his very feet it goes over one's head

// ---- Your Friends Will Fall
const slPlace = (e, x, y) => ((Math.round((Math.atan2((y - e.y) / SL_FLAT, x - e.x) * 180 / Math.PI - 180) / 60) % 6) + 6) % 6;                                                                        // which of the six places round him that is, on as SL_ROUND goes. From there one sees him before the lamp across
const slToShade = (e, i, x, y) => { const [ux, uy] = slAway(e.x, e.y, SL_LAMPS[i]), dx = x - e.x, dy = (y - e.y) / SL_FLAT, along = dx * ux + dy * uy; return along < SL_FROM ? Math.hypot(dx, dy) : Math.max(0, (Math.abs(dx * uy - dy * ux) - SL_HALF - SL_OPENS * along) / Math.hypot(1, SL_OPENS)); };                                                                                                    // so far it is from there to the shadow he throws in that light, over the ground
function slPours(e, a) {                               // three hold, and then two, and then one: and never those in whose shadow Lio stands just now, but the ones next to it; unless he is so far off that he couldn't get there
  const K = slOf(), h = cb.hero, n = K.times, at = slPlace(e, h.x, h.y); if (n === 1) K.round = (at - K.place + 9) % 6 >= 3 ? 1 : -1; if (n >= SL_HOLD[slHalf()]) { slLowers(); slEnter(e, a, 'empty'); return; }                                                         // on to the side to which he has gone; and at the very last back again
  const who = q => SL_ROUND[(at + q + 9) % 6]; let those = [[1, 3, 5], [K.round, -2 * K.round], [K.round], [-K.round]][n].map(who); if (those.every(i => slToShade(e, i, h.x, h.y) > SL_WALKS[slHalf()])) those = [[0, 2, 4], [0, 3], [0], [0]][n].map(who); K.place = at; K.times++; slLowers(); for (const i of those) { slRaises(i); K.mates[i].holds(); K.lamps[i].flares(); }
  e.aim = bkSees(e, h.x, h.y); slEnter(e, a, n ? 'pour_next' : 'pour_up'); K.mark = new SlSea(e.x, e.y, those); if (slFirst('eats')) cbLog('Black fire eats light. In the long shadows it finds none');
}
function slBurns(e, a, ms, k, over) {
  const K = slOf(); switch (a.st) {
    case 'centres': { const q = k * k * (3 - 2 * k); [e.x, e.y] = [0, 1].map(i => Math.round(K.from[i] + (K.goal[i] - K.from[i]) * q)); if (Math.hypot(e.x - K.goal[0], e.y - K.goal[1]) > 3) e.aim = bkSees(e, ...K.goal); if (over) slPours(e, a); break; }
    case 'pour_up': case 'pour_next': K.mark.fill = ms / (slFor(a.st) + SL_BLOW); if (over) slEnter(e, a, 'pour'); break;
    case 'pour':
      if (ms >= SL_BLOW && !a.did) { a.did = true; const M = K.sea = K.mark; K.mark = null; M.lands(); K.marks.push(M); vgShakes(5, 420); SL_LAMPS.forEach(([x, y], i) => { const late = lcFar(e.x, e.y, x, y) / SL_RUNS; K.lamps[i].bends = [cb.g + late, cb.g + late + SL_BURNS + 60]; }); }
      if (over) slPours(e, a); break;
    case 'empty': if (over) slRests(e, a, 120); break;
  }
}

// ---- Just Like You
function slMirrored(x, y) {                            // on the other side of the middle, as far from it; but never on top of him
  let qx = x - SL_MID[0], qy = (y - SL_MID[1]) / SL_FLAT; const d = Math.hypot(qx, qy); if (d < 27) [qx, qy] = d > 1 ? [qx / d * 27, qy / d * 27] : [0, 27]; return avKept(SL_ROOM, SL_MID[0] - qx, SL_MID[1] - qy * SL_FLAT);
}
function slDoesAsHe(e, a, ms, k, over, step) {
  const K = slOf(), h = cb.hero, next = st => slEnter(e, a, st);
  switch (a.st) {
    case 'glides': { const q = k * k * (3 - 2 * k); [e.x, e.y] = [0, 1].map(i => Math.round(K.from[i] + (K.goal[i] - K.from[i]) * q)); e.aim = bkSees(e, ...K.goal); if (over) next('mirrors'); break; }
    case 'mirrors': {
      const [gx, gy] = slMirrored(h.x, h.y), x = e.x, y = e.y; slStep(e, [gx, gy], SL_GLIDES * step); K.still = Math.hypot(e.x - x, e.y - y) < 0.022 * step; e.aim = (glDir(h.aim) * 45 + 180) % 360;
      if (over) { [e.x, e.y] = [Math.round(e.x), Math.round(e.y)]; K.way = nhToHim(e); const d = Math.max(lcFar(e.x, e.y, h.x, h.y) + 40, slReach(e, K.way) + 34); K.from = [e.x, e.y]; K.goal = [e.x + K.way[0] * d, e.y + K.way[1] * d * SL_FLAT]; K.reach = d; K.mark = avLane(e.x, e.y, ...K.goal, SL_BAND); next('mirror_up'); } break;                       // (right on to the edge of the place)
    }
    case 'mirror_up': e.aim = bkSees(e, ...K.goal); K.mark.fill = ms / (slFor('mirror_up') + SL_BLOW); if (over) next('mirror_cut'); break;
    case 'mirror_cut': if (ms >= SL_BLOW && !a.did) { a.did = true; K.times++; const M = K.mark; M.landed = cb.g; K.marks.push(M); K.mark = null; vgShakes(3, 200); new SlInk(e.x, e.y, K.way, K.reach, SL_BAND, true); slHarms('mirror', (x, y) => M.holds(Math.round(x), Math.round(y)), h.x - K.way[0] * 10, h.y - K.way[1] * 6); }
      if (over) { if (K.times < SL_CUTS[slHalf()]) next('mirrors'); else slRests(e, a); } break;
  }
}

// ---- I Can End This Now
function slCloses(e) {                                 // is Lio too far off for this stroke? Then he is with him first
  const K = slOf(), h = cb.hero, far = lcFar(e.x, e.y, h.x, h.y); if (K.count > 2 || far <= 86) return false; const [ux, uy] = nhToHim(e), q = Math.min(165, far - 60); K.from = [e.x, e.y]; K.goal = avKept(SL_ROOM, e.x + ux * q, e.y + uy * q * SL_FLAT).map(Math.round); return true;
}
function slCanEndIt(e, a, ms, k, over) {
  const K = slOf(), h = cb.hero, next = st => slEnter(e, a, st), n = K.count, goes = () => next(slCloses(e) ? 'closes' : 'counts');
  switch (a.st) {
    case 'raise': K.way = nhToHim(e); slSees(e); if (over) goes(); break;
    case 'closes': { const q = k * k * (3 - 2 * k); [e.x, e.y] = [0, 1].map(i => Math.round(K.from[i] + (K.goal[i] - K.from[i]) * q)); if (over) next('counts'); break; }
    case 'counts': {                                   // it writes, and he strikes; it writes more, and he strikes further. While it writes it turns with Lio
      if (!a.did) { a.did = true; slWrites(n, slFor('counts') * 0.8); K.lines = { level: n, pulled: null }; slFlakes(e.x, e.y, 3 + 2 * n, 18, 30); vgShakes(1 + (n >> 1), 120); K.edge = null; }
      const last = n === 3, free = last ? 0.92 : 0.45; if (k < free || !K.edge) { K.way = lcFar(e.x, e.y, h.x, h.y) > 2 ? nhToHim(e) : K.way; slSees(e); const deg = Math.atan2(K.way[1], K.way[0]) * 180 / Math.PI; if (!K.edge || cb.g - K.edge.g0 > 75 && Math.abs(angDiff(deg, K.edge.deg)) > 3) K.edge = slEdge(Math.round(e.x), Math.round(e.y), K.way, n); }
      else if (!K.edge.still) { K.edge = slEdge(Math.round(e.x), Math.round(e.y), K.way, n); K.edge.still = true; } K.edge.fill = last ? 0 : ms / (slFor('counts') + SL_BLOW * 2); if (!over) break; if (last) { slWrites(4); next('full'); } else { K.lines.pulled = cb.g; next('fell'); } break;
    }
    case 'full': K.edge.fill = ms / (slFor('full') + SL_BLOW * 2); if (cb.g >= (K.flaked ?? 0)) { K.flaked = cb.g + 110; slFlakes(e.x, e.y, 1, 22, 70); } if (over) { K.lines.pulled = cb.g; next('fell'); } break;
    case 'fell':
      if (!a.did && ms >= SL_BLOW * 2) {
        a.did = true; const M = K.edge, [long, wide] = SL_EDGE[n], last = n === 3; K.edge = null; M.landed = cb.g; K.marks.push(M); slBlanks(); vgShakes(3 + n, 240 + 60 * n); slHarms(last ? 'fell' : 'thrown', (x, y) => M.holds(Math.round(x), Math.round(y)), h.x - M.way[0] * 10, h.y - M.way[1] * 6); new SlInk(M.x, M.y, M.way, long, wide, false, last);
        for (let i = 0; i < 4 + n; i++) { const q = 34 + (long - 40) * i / (3 + n), o = Math.random() * 52 - 26, x = M.x + M.way[0] * q - M.way[1] * o, y = M.y + (M.way[1] * q + M.way[0] * o) * SL_FLAT; if (y > SL_TOP + 8) slBlot(x, y, 1500); } for (let i = 0; i < SL_RAINS[slHalf()][n]; i++) new SlRain(slShower(SL_MANY[slHalf()]), 260 + 520 * i);                  // and part of it flies up, and has to come down again
      }
      if (over) { if (n < 3) { K.count++; goes(); } else next('stuck'); } break;
    case 'stuck': if (over) slRests(e, a); break;
  }
}

// ---- I Am Enough
const slDisc = (x, y, r) => { [x, y] = [Math.round(x), Math.round(y)]; return avMark([x - r, Math.max(SL_TOP + 3, y - Math.floor(r * SL_FLAT)), x + r, y + Math.floor(r * SL_FLAT)], (px, py) => lcFar(x, y, px, py) <= r, (px, py, k) => lcFar(x, y, px, py) <= r * k); };
function slIsEnough(e, a, ms, k, over) {
  const K = slOf(), h = cb.hero, half = slHalf(), next = st => slEnter(e, a, st), six = (from, takes) => { const those = slSix(h.x, h.y).map(q => new SlTwin(q, from)); if (takes) new SlVolley(those, SL_SLIDES, takes, 0.2); else for (const i of [0, 1, 2]) new SlVolley(those.slice(2 * i, 2 * i + 2), SL_SLIDES + i * SL_GAPS[half], SL_TELLS[half], 0.28); };
  switch (a.st) {
    case 'tears': if (ms >= slFor('tears') / 2 && !a.did) { a.did = true; vgShakes(4, 260); slFlakes(e.x, e.y, 8, 26, 60); six([e.x, e.y], 0); } if (over) { K.goal = [e.x, e.y]; K.then = 'gone'; next('sinks'); } break;                                    // all that he throws, in the light of six lamps
    case 'gone':                                       // two of them at once, and two, and two; and later on all six once more
      if (slAll('volley').some(v => v.ran === null)) break; if (half && !K.times) { K.times = 1; six(K.goal, SL_STAR); break; } next('plunges'); break;
    case 'plunges': {                                  // and last he himself, from above
      if ((k < 0.2 || !K.mark) && (!K.mark || Math.hypot(h.x - K.goal[0], h.y - K.goal[1]) >= 3)) { K.goal = avKept(SL_ROOM, h.x, h.y).map(Math.round); K.mark = slDisc(...K.goal, SL_PLUNGE); } const left = slFor('plunges') - ms; K.mark.fill = k; if (left > SL_FALLS_FOR) break;
      e.away = false; [e.x, e.y] = K.goal; if (!a.did) { a.did = true; slSees(e); ssTurned(e); } e.gbLift = Math.round(SL_HIGH * bdHeld(left / SL_FALLS_FOR, 0, 1) ** 0.85); if (over) next('crashes'); break;
    }
    case 'crashes':
      if (!a.did) { a.did = true; slLands(e, 'plunge', 7); cdSplat(e.x, e.y, 1); slFlakes(e.x, e.y, 10, 30, 50); for (let i = 0; i < 7; i++) { const [ux, uy] = uv(51 * i + 11), q = 40 + Math.random() * 44, y = e.y + uy * q * SL_FLAT; if (y > SL_TOP + 8) slBlot(e.x + ux * q, y, 1600); } if (half) { const [far, r, many] = SL_FLUNG; new SlRain(slAround(e.x, e.y, far, many), 0, { r, takes: 600, move: 'swell', falls: false }); } new SlRain(slShower(SL_MANY[half]), half ? 420 : 160); }
      if (over) next('plunged'); break;
    case 'plunged': if (over) slRests(e, a); break;
  }
}

// ---- at half his strength: no more asking
function slSwells(e, a, ms, over) {
  const K = slOf(); if (!a.did) { a.did = true; K.second = true; K.turn = 0; K.then = ''; slHeSays(e, 'NO MORE ASKING.', 1100); slFlips(); cbLog('Half his strength is gone, and all his ink comes out of him'); SL_SWELLS.forEach(([lands, far, r, many], i) => { const late = Math.max(0, lands - 820); new SlRain(slAround(e.x, e.y, far, many, 17 * i), late, { r, takes: lands - late, move: 'swell', falls: false }); }); }
  if (cb.g >= (K.flaked ?? 0)) { K.flaked = cb.g + 80; slFlakes(e.x, e.y, 1, 24, 60); } if (over) slRests(e, a, 90);
}

// ---- the end
function slEndsSo(e, a, ms) {
  const K = slOf(), T = SL_ENDS_SO; for (let i = 0; i < 6; i++) if (ms >= T[0] + 130 * i && slFirst('crack' + i)) { K.cracks[i] = cb.g; hvSparks(e.x, e.y, 34, i, 6, 22); vgShakes(1, 100); }                                                          // one light after the other, from within
  if (ms >= T[1]) {                                    // like dried ink
    if (slFirst('crumbles')) { cbLog('He cracks, and crumbles like dried ink'); for (let i = 0; i < 6; i++) { K.mates[i].lowers(); cbAt(cb.g + 300 + 110 * i, () => cb.bargain?.on && hvFlight([e.x, e.y + 8], [SL_LAMPS[i][0], SL_LAMPS[i][1] + 18], i)); } }
    if (ms < T[1] + 1700 && cb.g >= (K.flaked ?? 0)) { K.flaked = cb.g + 130; slFlakes(e.x, e.y, 3, 16, 50); } if (ms > T[1] + 1670) e.away = true;
  }
  if (ms >= T[2] && slFirst('flees')) { slFlees(); cbLog('The Book snaps shut, and flutters off into the dark'); }
  if (ms >= T[3] && K.dome === null) { K.dome = cb.g; vgShakes(3, 700); cbLog('The dome opens. On the black throne sits a man without a helm'); } if (ms >= T[4]) cbKill(e, {});
}

// ---- one step of a move; at its end he rests (gbStep)
function slStepOn(e, step) {
  const a = e.act, K = slOf(); if (!a.st) return; const ms = cb.g - a.g0, all = slFor(a.st), over = ms >= all, k = bdHeld(ms / all, 0, 1), next = st => slEnter(e, a, st);
  switch (a.st) {
    case 'waits': slWaits(e, a, ms, over); break;
    case 'stalk': case 'gathers': case 'dash': case 'cut_up': case 'cut': case 'back_up': case 'back': case 'swing_up': case 'swing': slWaitsNoMore(e, a, ms, k, over, step); break;
    case 'centres': case 'pour_up': case 'pour_next': case 'pour': case 'empty': slBurns(e, a, ms, k, over); break;
    case 'glides': case 'mirrors': case 'mirror_up': case 'mirror_cut': slDoesAsHe(e, a, ms, k, over, step); break;
    case 'raise': case 'closes': case 'counts': case 'full': case 'fell': case 'stuck': slCanEndIt(e, a, ms, k, over); break;
    case 'tears': case 'gone': case 'plunges': case 'crashes': case 'plunged': slIsEnough(e, a, ms, k, over); break;
    case 'sinks': if (!over) break; if (K.then === 'gone') { next('gone'); break; } [e.x, e.y] = K.goal; e.aim = 90; ssTurned(e); next('rises'); slBlot(e.x, e.y, 1400); break;
    case 'rises': if (over) next('swells'); break;
    case 'swells': slSwells(e, a, ms, over); break;
    case 'reels': { const q = Math.min(1, k * 1.6); [e.x, e.y] = [0, 1].map(i => Math.round(K.from[i] + (K.goal[i] - K.from[i]) * q)); if (over) next('dazed'); break; }
    case 'dazed': {                                    // and as he gets up again it boils over, out of every crack that he has
      const left = all - ms, boils = SL_BOILS[slHalf()]; if (left <= boils) { if (!K.mark) K.mark = avMark([e.x - SL_BURST, Math.max(SL_TOP + 3, e.y - SL_BURST * SL_FLAT), e.x + SL_BURST, e.y + SL_BURST * SL_FLAT], (x, y) => lcFar(Math.round(e.x), Math.round(e.y), x, y) <= SL_BURST, (x, y, q) => lcFar(Math.round(e.x), Math.round(e.y), x, y) <= SL_BURST * q); K.mark.fill = 1 - left / boils; if (cb.g >= (K.flaked ?? 0)) { K.flaked = cb.g + 90; slFlakes(e.x, e.y, 1, 14, 50); } }
      if (over) { if (K.mark) { slLands(e, 'burst', 5); cdSplat(e.x, e.y, 1); for (let i = 0; i < 5; i++) { const [ux, uy] = uv(72 * i + 20); if (e.y + uy * 66 * SL_FLAT > SL_TOP + 8) slBlot(e.x + ux * 66, e.y + uy * 66 * SL_FLAT, 1500); } } slRests(e, a, 90); } break;
    }
    case 'ends': slEndsSo(e, a, ms); break;
  }
}
function slPose(e, a, t = cb.g) {                      // which drawing of him is up: [action, drawing]
  const A = BOSSES[e.boss].anims, K = slOf(), loops = (act, ms) => { const [, n, d] = A[act]; return [act, Math.floor(Math.max(0, ms) / d) % n]; }, once = (act, ms) => { const [, n, d] = A[act]; return [act, bdHeld(Math.floor(ms / d), 0, n - 1)]; }; if (!a?.st) return loops('idle', t - (e.since ?? 0));
  const [, , act, seen] = SL_OWN[a.st], ms = Math.max(0, t - a.g0); if (a.st === 'counts' && K.count && ms < 240) return ['raise', Math.floor(ms / 60)]; if (a.st === 'waits') return ['form', bdHeld(Math.floor((ms - SL_FORMS) / 167), 0, 7)]; if (['stalk', 'mirrors'].includes(a.st)) return K.still ? loops('idle', t) : ['walk', Math.floor(K.walked / SL_LOOP) % 8];
  if (a.st === 'swells') return ['split', ms < 500 ? 0 : ms < 660 ? 1 : 2 + Math.floor(ms / 167) % 2]; if (a.st === 'plunges') return ['drop', slFor('plunges') - ms > SL_FALLS_FOR / 2 ? 0 : 1]; if (a.st === 'ends') return ms >= SL_ENDS_SO[1] ? once('crumble', ms - SL_ENDS_SO[1]) : once('kneel', ms); return seen ? [act, seen[bdHeld(Math.floor(ms / slFor(a.st) * seen.length), 0, seen.length - 1)]] : loops(act, ms);
}

// ---- how it is seen
function slMark(e, k) {                                // where one of the six cracks is in the drawing that is up (0 to 5), or the flame of his lantern (6), or the point of his sword (7), seen from his feet; null if one can't see it (art/handdrawn/shadow-lio-marks.json)
  const K = slOf(); if (!e.up) return null; if (K.up !== e.up) { K.up = e.up; const [, act, d, f] = /^(\D+)(\d)\.(\d+)$/.exec(e.up), those = BOSSES[e.boss].marks[act][d].split(' '); K.word = those[Math.min(+f, those.length - 1)]; }
  const w = K.word.slice(k * 4, k * 4 + 4); return w[0] === '.' ? null : [+w.slice(0, 2) - 50, -w.slice(2)];
}
function slOver(ctx, e) {                              // his cracks: where one of them has struck him it stays open, and it glows in that one's light. And what the Book writes, before him
  const K = slOf(), a = slAct(e), x = Math.round(e.x), y = Math.round(e.y); if (e.away || e.dead) return;
  if (!(a?.st === 'ends' && cb.g - a.g0 > SL_ENDS_SO[1] + 420)) K.cracks.forEach((t, i) => { const m = t !== null && slMark(e, i); if (m) blit(ctx, SL_PIC.crack, (cb.g - t < 170 ? 0 : 1 + (Math.floor((cb.g - t) / 230) + i) % 2) * 13, i * 13, 13, 13, x + m[0] - 6, y + m[1] - 6); });
  slLines(ctx, e, 1);
}
function slLines(ctx, e, front) {                      // what it writes goes round him, once more with each stroke; and when he strikes, all of it runs up his sword
  const N = slOf().lines, q = N.pulled === null ? -1 : Math.floor((cb.g - N.pulled) / 83); if (N.level < 0 || q > 1 || e.away || e.dead) return; blit(ctx, SL_PIC.lines, (q < 0 ? Math.floor(cb.g / 83) % 16 : 16 + q) * 64, (N.level * 2 + front) * 124, 64, 124, Math.round(e.x) - 32, Math.round(e.y) - 114);
}
function slPoly(ctx, pts) {                            // a flat shape, row by row: its edges stay hard
  const ys = pts.map(p => p[1]), L = STAGE.X, R = STAGE.X + STAGE.W, y1 = Math.min(CB.H - 1, Math.ceil(Math.max(...ys))); for (let y = Math.max(SL_TOP + 2, Math.floor(Math.min(...ys))); y <= y1; y++) {
    const c = y + 0.5; let a = 1e9, b = -1e9; for (let i = 0; i < pts.length; i++) { const p = pts[i], q = pts[(i + 1) % pts.length]; if (p[1] <= c === q[1] <= c) continue; const x = p[0] + (c - p[1]) * (q[0] - p[0]) / (q[1] - p[1]); a = Math.min(a, x); b = Math.max(b, x); }
    a = Math.round(Math.max(a, L - 2)); b = Math.round(Math.min(b, R + 2)); if (b > a) ctx.fillRect(a, y, b - a, 1);
  }
}
function slLine(ctx, [ax, ay], [bx, by], w) { const n = Math.ceil(Math.max(Math.abs(bx - ax), Math.abs(by - ay), 1)); for (let i = 0; i <= n; i++) { const x = Math.round(ax + (bx - ax) * i / n), y = Math.round(ay + (by - ay) * i / n); if (x > STAGE.X - 3 && x < STAGE.X + STAGE.W + 2 && y > SL_TOP + 1 && y < CB.H + 2) ctx.fillRect(x, y, w, w); } }
function slShadows(ctx, e) {                           // his shadows. While the fire comes those in the light of whoever holds are long and dark, and their edge has the colour of that light
  const K = slOf(), x = Math.round(e.x), y = Math.round(e.y), at = ([ux, uy], on, off) => [x + ux * on - uy * off, y + (uy * on + ux * off) * SL_FLAT], wide = s => SL_HALF + SL_OPENS * s, all = SL_LAMPS.map((l, i) => K.lamps[i].lit() ? slAway(x, y, l) : null); ctx.save(); ctx.globalCompositeOperation = 'multiply';
  all.forEach((w, i) => { if (!w) return; if (K.raised.includes(i)) { ctx.fillStyle = '#6e60a6'; slPoly(ctx, [at(w, SL_FROM, wide(SL_FROM)), at(w, 640, wide(640)), at(w, 640, -wide(640)), at(w, SL_FROM, -wide(SL_FROM))]); } else { ctx.fillStyle = '#b2aad4'; slPoly(ctx, [at(w, 0, 6), at(w, 30, 9), at(w, 47, 5), at(w, 47, -5), at(w, 30, -9), at(w, 0, -6)]); } }); ctx.restore();
  for (const i of K.raised) {                          // the edges of the long ones run out from him; once Lio stands between them they are whole
    if (!all[i]) continue; const inside = K.inside === i, run = Math.floor(cb.g / 60) % 14; ctx.fillStyle = SL_COLOURS[i]; for (const side of [-1, 1]) for (let s = SL_FROM + (inside ? 0 : run - 14); s < 460; s += 14) { const p = Math.max(SL_FROM, s), q = s + (inside ? 14 : 8), [px, py] = at(all[i], p, side * wide(p)); if (px < CB.L - 8 || px > CB.R + 8 || py < SL_TOP - 8 || py > CB.H + 8) break; if (q > p) slLine(ctx, at(all[i], p, side * wide(p)), at(all[i], q, side * wide(q)), inside ? 2 : 1); }
  }
}
function slFloor(ctx) {                                // the place, and what is on it: under everyone
  const K = cb.bargain, e = K && slIt(); if (!K?.on || !e) return; cbPic(ctx, SL_PIC.plaza, Math.floor(cb.g / 240) % 2, 0); if (K.dome !== null) blit(ctx, SL_PIC.dome, 0, Math.min(4, Math.floor((cb.g - K.dome) / 230)) * 140, 320, 140, -40, -48);
  for (const l of K.lamps) l.floor(ctx); if (slCasts(e)) slShadows(ctx, e); for (const o of slAll('double')) o.floor(ctx); for (const m of K.marks) m.draw(ctx); if (K.mark) K.mark.draw(ctx); if (K.edge) K.edge.draw(ctx); for (const o of slAll('volley')) if (o.ran === null) o.mark?.draw(ctx); for (const o of slAll('rain')) o.mark?.draw(ctx);
  if (slAct(e)?.st === 'mirrors') { const h = cb.hero, d = Math.hypot(h.x - e.x, h.y - e.y), [ux, uy] = bdUnit(h.x - e.x, h.y - e.y); ctx.fillStyle = LC_RED; for (let s = 14 + Math.floor(cb.g / 50) % 8; s < d - 10; s += 8) ctx.fillRect(Math.round(e.x + ux * s) - 1, Math.round(e.y + uy * s) - 1, 2, 2); }                           // (he has him in his eye)
}

// ---- the demo's Lio: out of whatever is red, and the rest of the time at him; and whoever of his shadows stands within reach is struck first
function slBot(h) {
  const K = cb.bargain, e = K && slIt(); if (!K?.on || !e || e.dead) return false; const B = K.bot, st = slAct(e)?.st ?? 'rest', melee = cbMelee(), back = !!cbMoves().step.backwards, still = () => { cb.move = [0, 0]; return true; }, may = () => cb.steps > 0 && cb.g - cb.lastStep > 300, shut = (x, y) => blocked(x, y, 4) || x < CB.L + 13 || x > CB.R - 13 || y > 294, doubles = slAll('double');
  const reds = [K.mark, K.edge, ...slAll('rain').map(o => o.mark), ...slAll('volley').map(o => o.ran === null ? o.mark : null)].filter(m => m && m.landed === null), chased = (x, y) => doubles.some(o => o.red?.holds(x, y) || o.holds(x, y)), red = (x, y) => { const X = Math.round(x), Y = Math.round(y); return reds.some(m => m.holds(X, Y)) || !!K.sea?.holds(X, Y) || chased(X, Y); };
  const dash = (x, y) => { if (back) { h.aim = Math.atan2(-y, -x) * 180 / Math.PI; h.face = dirOf8(h.aim); cb.move = [0, 0]; } else cb.move = bdUnit(x, y); cbStep(); return true; };          // that way
  const flees = late => {                              // the nearest place where nothing comes down (and there he goes, and doesn't dither)
    let best = null, least = 1e9; if (B.goal && cb.g < B.goal[2] && !shut(B.goal[0], B.goal[1]) && !red(B.goal[0], B.goal[1])) { best = B.goal; least = Math.hypot(best[0] - h.x, best[1] - h.y); }
    for (let r = 4; r <= 204 && !best; r += r < 60 ? 4 : 8) for (let i = 0; i < 24; i++) { const [ux, uy] = uv(i * 15), x = h.x + ux * r, y = h.y + uy * r; if (shut(x, y) || red(x, y)) continue; const d = r + (Math.abs(x - e.x) < 14 && Math.abs(y - e.y) < 9 ? 12 : 0) + (doubles.length ? 8 * (1 - (ux * (B.way?.[0] ?? 0) + uy * (B.way?.[1] ?? 0))) : 0); if (d < least) { least = d; best = [x, y, cb.g + 600]; } }
    if (!best) return still(); B.goal = best; B.way = bdUnit(best[0] - h.x, best[1] - h.y); cb.move = B.way; return late && least > 11 && may() ? dash(best[0] - h.x, best[1] - h.y) : true;                                                                                                               // (with his own shadow at his heels he goes onwards, not back)
  };
  const within = o => dist(h, o) <= (melee ? 34 : 112) + (o.r || 0), taps = () => { if (cb.g >= cb.botNext) { cb.botNext = cb.g + 230; cbTap(); } return still(); };
  if (['waits', 'ends'].includes(st)) return still(); if (red(h.x, h.y)) return flees(st === 'pour' || reds.some(m => m.fill > (['pour_up', 'pour_next'].includes(st) ? 0.4 : 0.62) && m.holds(Math.round(h.x), Math.round(h.y)))); if ([...slAll('twin'), ...doubles].some(o => o.aims() && within(o))) return taps();
  if (e.away || e.outside) return still(); if (within(e)) return false; const [ux, uy] = bdUnit(e.x - h.x, e.y - h.y); return red(h.x + ux * 9, h.y + uy * 9) ? still() : false;
}
