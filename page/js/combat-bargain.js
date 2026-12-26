// Keeper of the Light preview page: the moves of Shadow Lio (Chapter 26). The Book makes Lio an offer: it ends all this, now, and the price is only he. What then runs off its pages is Lio as he would be if he had said
// yes: older, in the black of a Keeper, stronger than anybody, and alone. The one rule: he has done it all by himself, so there is nobody behind him. Behind Lio there are six, and each has brought a lamp. In their light
// he throws six shadows; two of the six have an arm raised, and theirs are long and dark, with an edge in the colour of that light. Whoever stands in it has him between himself and that one; and when Lio strikes from there,
// both do. His five moves are what the Book says. No More Waiting: he is there at once, and cuts, and cuts back, and swings the lantern once round himself. Your Friends Will Fall: black fire over one of the six, and over the
// next; that one holds, so the place is behind him. Just Like You: he does what Lio does, on the other side of the middle, so it is Lio who decides whom he runs into. I Can End This Now: nine percent, ninety-nine: the
// Book writes at his side, its pages turn black, and what it writes goes round him; then he throws all of it. The Offer: a button as wide as the floor, and a small one, and that is NO. At half his strength the Book asks the six. In the end there is no small button any more: then it takes a NO.
// The same moves as in the game, with its measures (shadow_lio.gd, bargain.gd; pictures: art/src/handdrawn/shadowlio/things.py). Lio walks here at 64 px a second, there at 76: so whatever he has to walk out of, or to,
// takes its time here, and what comes after him is slower, by as much. What it shares with other fights is in combat-bedtime.js, combat-mirrors.js, combat-caravan.js, combat-troll.js, combat-scorpion.js,
// combat-knight.js, combat-vanguard.js, combat-gate.js, combat-doubt.js, combat-herald.js and combat-council.js. Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const SL_SHAPES = ['nomorewaiting', 'yourfriendswillfall', 'justlikeyou', 'icanendthisnow', 'theoffer'];
const SL_PIC = Object.fromEntries(['plaza', 'dome', 'bird', 'button', 'tile', 'paint', 'crackle', 'chunk', 'number', 'writes', 'lines', 'end', 'flame', 'whirl', 'stream', 'blot', 'crack', 'flake', 'name', 'vision'].map(k => [k, `enemies/shadow-lio-${k}.png`]));
const SL_BOOK = 'npc/cleansed/the-book.png', SL_FRIENDS = ['kara', 'thorga', 'coralie', 'bramble', 'wren', 'ithiel'].map(k => `companions/${k}.png`);
const SL_LAMPS = [[20, 190], [220, 190], [70, 112], [70, 268], [170, 268], [170, 112]], SL_HOMES = [[17, 215], [223, 215], [51, 107], [49, 277], [191, 277], [189, 107]];                     // the six, and where each of them stands beside his lamp
const SL_ACROSS = [1, 0, 4, 5, 2, 3], SL_ROUND = [0, 2, 5, 1, 4, 3], SL_COLOURS = ['#ff7a30', '#78d0ff', '#5cecc8', '#ffb054', '#ffe06e', '#ecf2ff'];                                        // who stands across from whom; and one beside the other
const SL_FLAT = 0.62, SL_MID = [120, 190], SL_TOP = 88, SL_ROOM = [20, 96, 220, 290], SL_FROM = 4, SL_HALF = 10, SL_OPENS = 0.22;                                                         // the ground lies so flat; where his feet go; px: there a shadow of him begins, so far to either side, and with each px so much further
// what he does: ms in the first half and in the second, the action, and which of its drawings are up over that time (null: it loops, or has a way of its own: slPose)
const SL_OWN = {
  waits: [5900, 5900, 'form', null], stalk: [1069, 903, 'walk', null], gathers: [202, 178, 'cut_windup', [0]], dash: [250, 250, 'dash', [0, 1, 2]],
  cut_up: [712, 618, 'cut_windup', [0, 1, 2, 2]], cut: [415, 415, 'cut', [0, 1, 2, 3, 4]], back_up: [362, 303, 'back_windup', [0]], back: [415, 415, 'back', [0, 1, 2, 3, 4]], swing_up: [422, 339, 'swing', [0]], swing: [498, 498, 'swing', [0, 1, 2, 3, 4, 5]],
  pour_up: [974, 867, 'pour_windup', [0, 1, 2, 2]], pour: [500, 500, 'pour', [0, 1, 2, 3, 2, 3]],
  glides: [499, 451, 'dash', [0, 1, 1, 2]], mirrors: [760, 641, 'walk', null], mirror_up: [831, 760, 'cut_windup', [0, 1, 2, 2]], mirror_cut: [415, 415, 'cut', [0, 1, 2, 3, 4]],
  raise: [668, 560, 'raise', [0, 1, 2, 3]], counts: [2850, 2375, 'hold', null], full: [1069, 974, 'hold', null], fell: [498, 498, 'fell', [0, 1, 2, 3, 4, 5]], stuck: [903, 665, 'fell', [5]],
  sinks: [332, 332, 'form', [5, 3, 1, 0]], rises: [415, 415, 'form', [0, 1, 3, 5, 7]], offers: [668, 668, 'offer', [0, 1, 2, 3]], offered: [12000, 12000, 'offered', null], signed: [1300, 1300, 'offered', null], refused: [501, 501, 'refused', [0, 1, 2]],
  caught: [900, 900, 'idle', null], reels: [332, 332, 'reel', [0, 1, 2, 3]], dazed: [1781, 1603, 'dazed', null], asks: [5300, 5300, 'offered', null], last: [60000, 60000, 'offered', null], ends: [60000, 60000, 'kneel', null],
};
const SL_TURNS = [['waiting', 'fall', 'end', 'waiting', 'mirror', 'offer'], ['mirror', 'waiting', 'end', 'fall', 'waiting', 'offer']];
const SL_HARM = { cut: 41, back: 41, swing: 36, fire: 36, mirror: 43, fell: 77, paint: 34, accept: 72 }, SL_BLOWS = { cut: [54, 0], back: [60, 0], swing: [84, 0], fire: [48, 0], mirror: [54, 0], fell: [96, 0], paint: [30, 0], accept: [18, 0] };                    // how far it throws Lio
const SL_WHAT = { cut: 'His sword', back: 'His sword, back', swing: 'His lantern', fire: 'Black fire', mirror: 'A stroke of ink', fell: '9,999%', paint: 'A letter of your name', accept: 'ACCEPT' };
const SL_NAMES = { waiting: 'NO MORE WAITING.', fall: 'YOUR FRIENDS WILL FALL.', mirror: 'JUST LIKE YOU.', end: 'I CAN END THIS NOW.', offer: 'ONLY YOU.' };
const SL_BLOW = 83, SL_PACE = 0.0606, SL_LOOP = 6, SL_NEAR = 50, SL_HALT = 38, SL_LUNGE = 9, SL_CUT = [62, 70], SL_WIDE = 75, SL_RING = [27, 74];                                          // ms: there it comes down; px a ms; px: a drawing of his walk; so close he cuts, and so close he comes with his dash; a step he makes into it; so far his sword reaches, there and back, and degrees to either side; between these two the lantern goes round
const SL_POURS = [3, 4], SL_POUR = 30, SL_PAST = 32, SL_BURNS = 420, SL_CUTS = 3, SL_BAND = 18, SL_BEYOND = 26, SL_GLIDES = 0.139, SL_MEETS = 27, SL_TURNS_BY = 0.0021;                       // times; degrees; px beyond the lamp; ms; times; px; px past Lio; px a ms; so close to one of the six he runs into him; radians a ms, while it writes
const SL_EDGE = [[70, 20], [120, 26], [180, 34], [262, 43]], SL_NARROW = 17, SL_LIES = [560, 300], SL_NEXT = 46, SL_WORDS = [0, 1, 2, -1, 2, 3, 4];                                         // px over the ground, and to either side at its end: 9%, 99%, 999%, 9,999%; and where it leaves him; ms: so long all of it lies there, or a stroke; px: so far from him the Book writes; T, H, E, N, D
const SL_STAGE = [120, 105], SL_AT = [4, 86], SL_ALL = [232, 218], SL_SIZES = [[232, 218], [200, 188], [168, 158]], SL_SPOTS = [[56, 150], [184, 150], [56, 224], [184, 224], [120, 272]], SL_HOP = 104, SL_TILE = [44, 30];                              // the button, as wide as the floor; each time that somebody has signed it is a little smaller; and the small one
const SL_UNROLLS = 500, SL_ROLLS = 340, SL_WRITES = [903, 808], SL_BETWEEN = 273, SL_CLOSES = [1069, 974], SL_HOPS = 285, SL_TERMS = 3444, SL_PRESSED = 594, SL_ALONE = 6000, SL_BRUSH = 17, SL_STAGES = [5, 4, 6], SL_WET = 42;                             // ms: a letter is on its way, and then the next; so long he stands on the small one; whoever has signed has nobody
const SL_OPEN = 1.35, SL_SHARE = 0.026, SL_REFUSED = 0.024, SL_RECOVERS = [12469, 10094], SL_LULL = [4275, 3444], SL_LAST = 3919, SL_VISION = 1250;                                       // so much a blow does while he reels; so much of him goes when one of the six strikes him, and when Lio takes the small button; ms: then that one can again, and the next two raise their arms
const SL_ENDS_SO = [600, 1900, 3800, 6300, 8000, 9100, 10800, 12300, 14200];                                                // ms, at the end: he cracks; they will; they did; he crumbles; it flees; a book; no to one; the dome opens; it is over

const slOf = () => cb.bargain ??= { on: false, id: '', turn: 0, times: 0, lamps: [], mates: [], raised: [], rests: SL_LAMPS.map(() => -1000 - Math.random() * 500), ready: 0, useless: 0, inside: -1, from: [0, 0], goal: [0, 0], way: [0, 1], then: '', by: 0, walked: 0, still: true,
  poured: -1, round: 1, count: -1, mark: null, marks: [], edge: null, number: { row: 0, since: -1e9, until: -1, x: 120, y: 58, behind: 0 }, lines: { level: -1, pulled: null }, cracks: Array(6).fill(null), book: { came: null, flips: -1e9, x: 120, y: 87, beside: 0, gone: false, page: -1, since: 0, ms: 500 }, offer: null, strokes: [], closing: null, stands: null,
  hopped: false, grace: 0, deals: 0, asked: false, blows: 0, row: 0, again: 0, dome: null, told: {}, hit: 0, sees: null, bot: {}, up: '', words: null };
const slIt = () => cb.enemies.find(o => o.boss && BOSSES[o.boss].bargain);
const slAct = e => e?.act?.kind === 'bargain' ? e.act : null;
const slMove = id => gbAbility(BOSSES[slIt().boss], id);
const slAll = kind => cb.objs.filter(o => o.bargain === kind && o.until > cb.g);
const slHalf = () => slOf().asked ? 1 : 0;
const slFor = st => SL_OWN[st][slHalf()];                                                                                   // ms: so long that takes him now
const slFirst = what => { const T = slOf().told, first = !T[what]; T[what] = true; return first; };
const slLeast = e => slOf().asked ? 1 : Math.round(e.max / 2);
const slSheets = () => [...Object.values(SL_PIC), SL_BOOK, ...SL_FRIENDS, HV_PIC.lamp, HV_PIC.glow, HV_PIC.spark, LD_PIC.word];                                                            // what has to be here before they begin (cbBoss)
const slSees = e => { e.aim = bkSees(e, cb.hero.x, cb.hero.y); };
const slHeSays = (e, text, holds = 800) => ldSays(e.x, e.y < 200 ? 26 : e.y - 98, text, holds);                             // (nobody can read it on white paper)
function slOurs(text, holds = 900) {                   // over Lio; or below him, if it would run across the other one's legs there
  const h = cb.hero, e = slIt(), y = h.y - 58, across = e && !e.away && y < e.y + 2 && y > e.y - 88 && Math.abs(h.x - e.x) < text.length * 3.2 + 18 && y < 206; ldSays(h.x, slOf().offer ? 26 : across ? h.y + 10 : y, text, holds, true);
}
const slHash = (x, y) => { const s = Math.sin(x * 12.9898 + y * 78.233) * 43758.5453; return s - Math.floor(s); };

// ---- the one rule: whoever stands in the light of six lamps throws six shadows
const slAway = (x, y, [lx, ly]) => { const dx = x - lx, dy = (y - ly) / SL_FLAT, d = Math.hypot(dx, dy); return d > 0.5 ? [dx / d, dy / d] : [0, 1]; };                                         // over the ground: the way his shadow lies in this light
const slShades = (x, y, lamp, px, py) => { const [ux, uy] = slAway(x, y, lamp), qx = px - x, qy = (py - y) / SL_FLAT, on = qx * ux + qy * uy; return on >= SL_FROM && Math.abs(qx * uy - qy * ux) <= SL_HALF + SL_OPENS * on; };
const slApart = (i, j) => { const d = Math.abs(SL_ROUND.indexOf(i) - SL_ROUND.indexOf(j)); return Math.min(d, 6 - d); };      // so many places round the ring from one to the other
const slUseful = (e, i) => { const [ux, uy] = slAway(e.x, e.y, SL_LAMPS[i]), x = e.x + ux * 27, y = e.y + uy * SL_FLAT * 27; return x > 16 && x < 224 && y > 94 && y < 292; };                  // Lio can get into that shadow
const slCasts = e => { const a = slAct(e); return slOf().on && !e.dead && !['waits', 'sinks', 'last', 'ends'].includes(a?.st) && !(a?.st === 'rises' && cb.g - a.g0 < 250); };
function slShadowOf(e, x, y) { const K = slOf(); return K.raised.find(i => K.lamps[i].lit() && slShades(e.x, e.y, SL_LAMPS[i], x, y)) ?? -1; }                                              // in whose shadow of him that is, if that one has his arm raised
function slTwo(e) {                                    // who has rested longest; and one who doesn't stand next to him, so that the way round isn't far
  const K = slOf(), can = SL_LAMPS.map((_, i) => i).filter(i => K.lamps[i].lit() && cb.g >= K.rests[i] && K.mates[i].does === 'stands' && slUseful(e, i)).sort((a, b) => K.rests[a] - K.rests[b]); if (!can.length) return [];
  const j = can.find(q => slApart(can[0], q) >= 2); return j === undefined ? can.slice(0, 2) : [can[0], j];
}
function slRaises(i) { const K = slOf(); if (!K.raised.includes(i)) K.raised.push(i); K.mates[i].raises(); K.lamps[i].high = true; }
function slLowers(but = -1) { const K = slOf(); for (const i of [...K.raised]) if (i !== but) { K.raised.splice(K.raised.indexOf(i), 1); K.mates[i].lowers(); K.lamps[i].high = false; } }
function slReady(e) {                                  // two of the six have an arm raised
  const K = slOf(), h = cb.hero, t = cb.g, st = slAct(e)?.st, was = K.inside; K.inside = -1; if (!slCasts(e) || ['caught', 'reels', 'dazed', 'asks', 'refused', 'signed'].includes(st)) return;
  for (const i of [...K.raised]) if (!K.lamps[i].lit()) { K.raised.splice(K.raised.indexOf(i), 1); K.mates[i].lowers(); K.lamps[i].high = false; }
  if (!K.raised.length) { if (t >= K.ready) { for (const i of slTwo(e)) slRaises(i); K.useless = t; } } else if (K.raised.some(i => slUseful(e, i)) || ['pour_up', 'pour'].includes(st)) K.useless = t; else if (t - K.useless > 600) slLowers();                     // (he has gone where they are no use: two others)
  K.inside = slShadowOf(e, h.x, h.y); if (K.inside >= 0 && K.inside !== was) K.lamps[K.inside].flares(); if (!K.raised.length) return;
  if (slFirst('nobody')) { K.words = t; slOurs("HE'S GOT NOBODY BEHIND HIM, KID."); cbLog('He has done it all by himself: there is nobody behind him. Behind Lio there are six. Into a long shadow, and strike'); }
  if (K.words !== null && t - K.words > 3300 && slFirst('you')) slOurs('YOU DO.');
}

// ---- blows
function slHarms(move, inside, x, y) {                 // x, y: where from
  const K = slOf(), e = slIt(), h = cb.hero; if (cb.g < K.hit || h.held || ssAloft(h) || !e || e.dead || e.scripted) return false;
  const got = ssHarms(move, SL_WHAT[move], SL_HARM[move], inside, x, y, e, SL_BLOWS); if (got) K.hit = cb.g + (got === 'hurt' ? 600 : 160); return got;
}
function slHurt(e, h, notes) {                         // a blow on him (cbHit)
  if (!cb.bargain || !BOSSES[e.boss]?.bargain) return; if (['reels', 'dazed'].includes(slAct(e)?.st)) { h.dmg = Math.max(1, Math.round(h.dmg * SL_OPEN)); notes.push('HE REELS: +35%'); }
}
function slHad(e, blow) {                              // and after it (or after anything else that takes HP from him). At half his strength it is enough for now, and no blow ends it
  if (e.scripted) return; e.hp = Math.max(e.hp, slLeast(e)); if (!blow || !slCasts(e)) return; const i = slShadowOf(e, cb.hero.x, cb.hero.y); if (i >= 0) slCaught(e, i);
}
function slLoses(e, part) { const much = Math.min(Math.round(e.max * part), e.hp - slLeast(e)); if (much <= 0) return; e.hp -= much; cb.nums.push({ v: much, x: e.x, y: e.y - 74, g0: cb.g, el: 'gold', big: true }); }
function slCaught(e, i) {                              // Lio before him, and one of the six behind him. He has seen only one of the two
  const K = slOf(), st = slAct(e)?.st; if (['caught', 'reels', 'dazed', 'waits', 'asks', 'last', 'ends', 'sinks'].includes(st)) return;
  if (['raise', 'counts', 'full'].includes(st)) { slCounts(4, 1000); for (let n = 0; n < 5; n++) slBlot(e.x + Math.random() * 52 - 26, e.y + Math.random() * 28 - 14); slFlakes(e.x, e.y - 60, 10, 10, 50); if (slFirst('zero')) cbLog('0%'); }
  K.pose = slPose(e, slAct(e)); slOff(); slLowers(i); slRaises(i); K.by = i; slInto(e, 'caught'); K.mates[i].comes(e);
}
function slStruckBy(e, i) {
  const K = slOf(); if (e.dead || slAct(e)?.st !== 'caught') return; slLowers(); K.mates[i].does = 'strikes'; K.rests[i] = cb.g + SL_RECOVERS[slHalf()]; K.cracks[i] = cb.g; vgShakes(4, 260); e.flashUntil = cb.g + 66; cbImpact('slash-hit', e.x, e.y - 34);
  hvSparks(e.x, e.y, 44, i, 14, 36); slFlakes(e.x, e.y, 6); const [ux, uy] = slAway(e.x, e.y, SL_LAMPS[i]); K.from = [e.x, e.y]; K.goal = avKept(SL_ROOM, e.x + ux * 7, e.y + uy * SL_FLAT * 7); slInto(e, 'reels'); slLoses(e, SL_SHARE);
  if (slFirst('both')) cbLog(`${['Kara', 'Thorga', 'Coralie', 'Bramble', 'Wren', 'Ithiel'][i]} was behind him. He keeps a crack, in the colour of that light`);
}

// ---- what is there: ink, paper, gold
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
class SlBit {                                          // gold and violet, all in pieces. It flies, and lies there
  constructor(x, y, high, i, many, far) { const [ux, uy] = bkToward(360 * (i + Math.random()) / many), r = far * (0.5 + Math.random() * 0.7); Object.assign(this, { bargain: 'bit', over: true, x: x + Math.random() * 18 - 9, y: y + Math.random() * 12 - 6, out: [ux * r, uy * r], top: high, kind: Math.floor(Math.random() * 3), long: 340 + Math.random() * 220, born: cb.g }); bdAdd(this); this.until = cb.g + this.long + 1000; }
  update() { if (this.over && cb.g - this.born >= this.long) { this.over = false; this.ground = true; } }
  draw(ctx) { const ms = cb.g - this.born, k = bdHeld(ms / this.long, 0, 1); if (ms > this.long + 700 && Math.floor(ms / 60) % 2) return; blit(ctx, SL_PIC.chunk, (this.kind * 4 + (k < 1 ? Math.floor(ms / 66) % 4 : this.kind)) * 16, 0, 16, 16, Math.round(this.x + this.out[0] * k) - 8, Math.round(this.y + this.out[1] * k - this.top * (1 - k * k) - 88 * k * (1 - k)) - 8); }
}
const slBits = (x, y, many, far = 26, high = 0) => { for (let i = 0; i < many; i++) new SlBit(x, y, high, i, many, far); };
function slFlame(x, y, long, late, small) {            // the fire of his lantern. It is black in the middle
  const g0 = cb.g + late, beat = Math.floor(Math.random() * 4); x = Math.round(x); y = Math.round(y);
  bdAdd({ bargain: 'flame', x, y, until: g0 + long, draw: ctx => { const ms = cb.g - g0; if (ms >= 0) blit(ctx, SL_PIC.flame, (Math.floor(ms / 75) + beat) % 4 * 24, small || ms < 60 || ms > long - 90 ? 36 : 0, 24, 36, x - 12, y - 32); } });
}
function slNo(x, y) {                                  // one of them says it, over his own head
  const g0 = cb.g; x = Math.round(x); y = Math.round(y);
  bdAdd({ bargain: 'no', over: true, until: g0 + 1300, draw: ctx => { let w = x - 8; const up = cb.g - g0 > 160 ? 0 : 3; for (const c of 'NO.') { blit(ctx, LD_PIC.word, LD_LETTERS.indexOf(c) * 12, 14, 12, 14, w - 2, y - up); w += LD_LONG[LD_LETTERS.indexOf(c)] + 2; } } });
}
function slVision() {                                  // what he would have had: the town is saved, in daylight, and there he stands, in bronze, alone; and in a window burns a candle for one who doesn't come home. Then it runs back
  const g0 = cb.g, [x, y, w, hgt] = [50, 96, 140, 100]; cbLog('He sees it: Wickhaven, saved, and a statue of him, alone');
  bdAdd({ bargain: 'vision', over: true, until: g0 + SL_VISION, draw: ctx => {
    ctx.save(); ctx.globalCompositeOperation = 'multiply'; ctx.fillStyle = '#564c84'; ctx.fillRect(-4, -4, CB.W + 8, CB.H + 8); ctx.restore();
    const ms = cb.g - g0, k = ms < SL_VISION - 260 ? bdHeld(ms / 170, 0, 1) : bdHeld((SL_VISION - ms) / 260, 0, 1), q = Math.round(hgt / 2 * Math.ceil(k * 5) / 5), top = y + hgt / 2 - q; if (q < 1) return;
    ctx.fillStyle = '#221226'; ctx.fillRect(x - 3, top - 3, w + 6, q * 2 + 6); ctx.fillStyle = '#c8883a'; ctx.fillRect(x - 2, top - 2, w + 4, q * 2 + 4); if (ms < SL_VISION - 260) { blit(ctx, SL_PIC.vision, 0, hgt / 2 - q, w, q * 2, x, top); return; }
    for (let r = 0; r < q * 2; r += 4) blit(ctx, SL_PIC.vision, ((Math.floor(9 * Math.sin(r * 1.7 + ms * 0.05)) % 12) + 12) % 12, hgt / 2 - q + r, w - 12, Math.min(4, q * 2 - r), x + 6, top + r);                                                                  // the lines slip
  } });
}
const slHalfAt = (t, long, wide) => { const end = Math.min(26, long * 0.3), past = Math.max(0, (t * long - long + end) / end); return (SL_NARROW + (wide - SL_NARROW) * t) * Math.sqrt(Math.max(0, 1 - past * past)); };                    // half as wide as it is there, from him (0) to its end (1): broader all the way, and round at its end
function slOn(x, y, [ux, uy], long) {                  // of any place: how far it is along that line over the ground (0 to 1), and how far beside it
  return (px, py) => { const qx = px - x, qy = (py - y) / SL_FLAT; return [(qx * ux + qy * uy) / long, qx * uy - qy * ux]; };
}
const slBox = (x, y, [ux, uy], long, r) => { const gx = x + ux * long, gy = y + uy * long * SL_FLAT; return [Math.max(0, Math.min(x, gx) - r), Math.max(0, Math.min(y, gy) - r), Math.min(CB.W - 1, Math.max(x, gx) + r), Math.min(CB.H - 1, Math.max(y, gy) + r)]; };
function slEdge(x, y, way, n) {                        // so far and so broad all of it will run
  const [long, wide] = SL_EDGE[n], at = slOn(x, y, way, long); return Object.assign(avMark(slBox(x, y, way, long, wide), (px, py) => { const [t, off] = at(px, py); return t >= 0 && t <= 1 && Math.abs(off) <= slHalfAt(t, long, wide); }, (px, py, k) => at(px, py)[0] <= k), { x, y, way, n, deg: Math.atan2(way[1], way[0]) * 180 / Math.PI });
}
class SlInk {                                          // as it lies there: all of it, and two words in it; or a stroke with his sword. Then it dries, in flakes, from him on (ink.gdshader)
  constructor(x, y, way, long, wide, brush) { Object.assign(this, { bargain: 'ink', ground: true, x: Math.round(x), y: Math.round(y), way, long, wide, brush, born: cb.g, lies: SL_LIES[+brush], until: cb.g + SL_LIES[+brush] + 400, seen: '' }); this.box = slBox(this.x, this.y, way, long, wide + 2).map(Math.round); bdAdd(this); }
  draw(ctx) {
    const ms = cb.g - this.born, fill = Math.min(1, Math.ceil(ms / 28 + 0.5) / 4), dried = Math.floor(bdHeld((ms - this.lies) / 400, 0, 1) * 5) / 5, [x0, y0, x1, y1] = this.box, w = x1 - x0 + 1, h = y1 - y0 + 1; if (w < 1 || h < 1) return;
    if (this.seen !== fill + '/' + dried) { this.seen = fill + '/' + dried; this.c ??= Object.assign(document.createElement('canvas'), { width: w, height: h }); this.paints(this.c.getContext('2d'), w, h, fill, dried); } ctx.drawImage(this.c, x0, y0); if (this.brush) return;
    const [ux, uy] = this.way, back = ux < -0.35 || Math.abs(ux) <= 0.35 && uy < 0; SL_WORDS.forEach((_, k) => {                                  // whichever way it runs, one can read them
      const which = SL_WORDS[back ? 6 - k : k], q = ms - k * 22, d = 42 + 31 * k; if (which >= 0 && q >= 0 && ms < this.lies + 200) blit(ctx, SL_PIC.end, which * 22, (q < 50 ? 0 : q < 170 ? 1 : q < this.lies ? 2 : 3) * 22, 22, 22, Math.round(this.x + ux * d) - 11, Math.round(this.y + uy * SL_FLAT * d) - 11); });
  }
  paints(p, w, h, fill, dried) {
    const im = p.createImageData(w, h), px = new Uint32Array(im.data.buffer), at = slOn(this.x, this.y, this.way, this.long), fl = Math.floor;
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
      const X = this.box[0] + i, Y = this.box[1] + j, [t, off] = at(X, Y); if (t < 0 || t > 1) continue; const along = t * this.long, lit = off < 0, broad = this.wide, wide = slHalfAt(t, this.long, broad), u = 11 * off / wide; let in_;
      if (this.brush) { const rag = 2.4 * slHash(fl(along / 3), lit ? 0 : 1); in_ = broad - Math.abs(off); if (in_ < rag || t > fill - 0.05 * slHash(fl(off / 2), 3) || t > 0.62 && slHash(fl(off / 1.6), 7) < (t - 0.62) * 1.9) continue; in_ -= rag; }          // the hairs of the brush run dry
      else { in_ = Math.min(wide - Math.abs(off) - 2.6 * slHash(fl(along / 5), lit ? 0 : 1) * Math.min(1, t * 10), (fill - t) * this.long - 9 * slHash(fl(u * 8 / 11), 3) + (fill < 1 ? 0 : 9)); if (in_ < 0) continue; }          // its edge is ragged, and so is its front as it runs
      if (0.45 * slHash(fl((X - this.x) / 2), fl((Y - this.y) / 2)) + 0.55 * t < dried * 1.02) continue; const s = fl(u); let c = 0xff1a0e0e;
      if (!this.brush && in_ < 1.6) c = lit || t > 0.93 ? lcHue(0.808, 0.667, 0.988) : lcHue(0.384, 0.235, 0.714); else if (!this.brush && in_ < 3.4) c = lit || t > 0.93 ? lcHue(0.384, 0.235, 0.714) : lcHue(0.196, 0.118, 0.384);
      else if (!this.brush && u - s < 0.42 && slHash(s, 11) > 0.52 && slHash(fl(along / 23 + 7 * slHash(s, 2)), s) > 0.55) c = lit ? lcHue(0.329, 0.259, 0.525) : lcHue(0.196, 0.118, 0.384); else if (this.brush && slHash(fl(off / 1.5), 11) > 0.78 && slHash(fl(along / 38 + off), 5) > 0.3) c = lcHue(0.282, 0.165, 0.549);          // it runs out in streaks; the hairs of the brush
      else if (slHash(fl(along / 7), fl(off / 5)) > 0.66) c = lcHue(0.121, 0.075, 0.21); if (this.brush && in_ < 2.4) c = lit ? lcHue(0.573, 0.376, 0.902) : lcHue(0.282, 0.165, 0.549); px[j * w + i] = c;
    }
    p.putImageData(im, 0, 0);
  }
}

// ---- the six
class SlLamp {                                         // one of the six lights. It burns high while he who brought it has his arm raised. With fire over it, it bends, and holds
  constructor(who) { const [x, y] = SL_LAMPS[who]; Object.assign(this, { bargain: 'lamp', who, x, y, since: null, high: false, bends: [0, 0], out: [0, 0], next: 0 }); bdAdd(this); }
  sortY() { return this.y; }
  kindles() { this.since = cb.g; this.flares(); }
  flares() { hvSparks(this.x, this.y, 20, this.who, 7); }
  bent() { return cb.g >= this.bends[0] && cb.g < this.bends[1]; }
  lit() { return this.since !== null && !(cb.g >= this.out[0] && cb.g < this.out[1]); }
  update() { if (this.high && this.lit() && cb.g >= this.next) { this.next = cb.g + 330; hvSparks(this.x, this.y, 24, this.who, 1, 9); } }
  floor(ctx) { if (this.lit() && (!this.bent() || Math.floor(cb.g / 83) % 2 === 0)) blit(ctx, HV_PIC.glow, 0, this.who * 38, 60, 38, this.x - 30, this.y + 2 - 19); }
  draw(ctx) { blit(ctx, HV_PIC.lamp, (!this.lit() ? 0 : this.bent() ? 1 : 1 + (Math.floor(cb.g / (this.high ? 84 : 150)) + this.who) % 3) * 16, this.who * 30, 16, 30, this.x - 8, this.y - 27); }
}
const slFacing = (x, y) => Math.abs(x) >= Math.abs(y) ? x < 0 ? 1 : 2 : y < 0 ? 3 : 0;                                     // of the four views that the companions have: down, left, right, up
class SlMate {                                         // who has brought the lamp. One who has his arm raised comes when Lio strikes from the other side
  constructor(who) { const [x, y] = SL_HOMES[who]; Object.assign(this, { bargain: 'mate', who, x, y, does: 'stands', since: 0, from: [x, y], to: [x, y], struckIt: false, late: 0 }); bdAdd(this); }
  sortY() { return this.y; }
  turns(next) { this.does = next; this.since = cb.g; }
  raises() { if (['stands', 'holds'].includes(this.does)) this.turns('raised'); }
  lowers() { if (['raised', 'holds'].includes(this.does)) this.turns('stands'); }
  holds() { if (['raised', 'stands'].includes(this.does)) this.turns('holds'); }
  comes(e) { const [ux, uy] = slAway(e.x, e.y, SL_LAMPS[this.who]); this.from = [this.x, this.y]; this.to = [Math.round(e.x - ux * 23), Math.round(e.y - uy * SL_FLAT * 23)]; this.struckIt = false; this.turns('comes'); }
  update(step) {
    const ms = cb.g - this.since, e = slIt(); if (this.does === 'comes') {
      const k = Math.min(1, ms / 250); [this.x, this.y] = [0, 1].map(i => Math.round(this.from[i] + (this.to[i] - this.from[i]) * k)); if (Math.floor(ms / 60) !== this.late) { this.late = Math.floor(ms / 60); hvSparks(this.x, this.y, 14, this.who, 2, 8); } if (k >= 1) this.turns('strikes');                                   // (so fast that he leaves light behind him)
    } else if (this.does === 'strikes') { const i = 2 + Math.floor(ms / 66); if (i >= 4 && !this.struckIt) { this.struckIt = true; if (e) slStruckBy(e, this.who); } if (i > 8) this.turns('goes'); }
    else if (this.does === 'goes') { const [gx, gy] = SL_HOMES[this.who], d = Math.hypot(gx - this.x, gy - this.y), px = 0.185 * step; if (d <= px) { [this.x, this.y] = [gx, gy]; this.turns('stands'); } else { this.x += (gx - this.x) / d * px; this.y += (gy - this.y) / d * px; } }
  }
  draw(ctx) {
    const e = slIt(), ms = cb.g - this.since, x = Math.round(this.x), y = Math.round(this.y), looks = e ? slFacing(e.x - this.x, e.y - this.y) : 0, [gx, gy] = this.does === 'comes' ? [this.to[0] - this.from[0], this.to[1] - this.from[1]] : [SL_HOMES[this.who][0] - this.x, SL_HOMES[this.who][1] - this.y]; let row = looks, f = Math.floor((cb.g + this.who * 130) / 140) % 10, dx = 0, dy = 0;
    if (this.does === 'raised') { row = 8 + looks; f = 2; dy = -(Math.floor(ms / 250) % 2); } else if (this.does === 'holds') { row = 8 + looks; f = 1; dx = slOf().lamps[this.who].bent() ? Math.floor(cb.g / 66) % 2 : 0; } else if (this.does === 'comes') { row = 4 + slFacing(gx, gy); f = Math.floor(ms / 50) % 8; }
    else if (this.does === 'strikes') { row = 8 + looks; f = Math.min(7, 2 + Math.floor(ms / 66)); } else if (this.does === 'goes') { row = 4 + slFacing(gx, gy); f = Math.floor(ms / 80) % 8; } groundShadow(ctx, x, y); blit(ctx, SL_FRIENDS[this.who], f * 64, row * 56, 64, 56, x - 32 + dx, y - 46 + dy);
  }
}

// ---- the Book, and what it offers
class SlOffer {                                        // ACCEPT THE BOOK. +9,999% ATTACK. WIN INSTANTLY. There is no lovelier button, and it lies over the whole floor. The other one is small, and plain
  constructor(row) { Object.assign(this, { bargain: 'offer', ground: true, row, x: 120, y: 195, born: cb.g, signed: [], no: null, pressed: 0, cracked: false, breaks: [], gone: null, last: false, cutAt: -1e9 }); bdAdd(this); }
  rect() { const [w, h] = SL_SIZES[this.row], x = SL_AT[0] + (SL_ALL[0] - w) / 2, y = SL_AT[1] + (SL_ALL[1] - h) / 2; return [x, y, x + w, y + h]; }
  open() { return this.gone === null && cb.g - this.born >= SL_UNROLLS; }
  onNo(x, y) { return !!this.no && Math.abs(x - this.no[0]) <= SL_TILE[0] / 2 + 1 && Math.abs(y - this.no[1]) <= SL_TILE[1] / 2 + 1; }
  holds(x, y) { return avIn(this.rect(), x, y) && !this.onNo(x, y); }
  spots() { const [x0, y0, x1, y1] = this.rect(); return SL_SPOTS.filter(([x, y]) => x > x0 + 19 && x < x1 - 19 && y > y0 + 19 && y < y1 - 19); }
  farFrom(x, y) { const d = q => Math.hypot(q[0] - x, q[1] - y); return this.spots().reduce((a, b) => d(a) >= d(b) ? a : b); }
  hops(x, y) { const d = q => Math.abs(Math.hypot(q[0] - x, q[1] - y) - SL_HOP); this.no = this.spots().filter(q => q !== this.no).reduce((a, b) => d(a) <= d(b) ? a : b); }
  near(x, y) { const [x0, y0, x1, y1] = this.rect(); return this.last && this.open() ? { x: bdHeld(x, x0, x1), y: bdHeld(y, y0, y1) } : { x: -999, y: -999 }; }                                 // the last one: there is no small button any more, and wherever he strikes, he strikes it
  halts() { return this.last && this.open(); }
  struck() { if (this.last && this.open() && cb.g - this.cutAt >= 200) { this.cutAt = cb.g; slSaysNo(slIt()); } }
  bursts() { const [x0, y0, x1, y1] = this.rect(); for (let y = y0 + 20; y < y1; y += 40) for (let x = x0 + 18; x < x1; x += 40) slBits(x, y, 2, 30); this.rolls(true); }                       // it was only paint and gold
  rolls(now = false) { if (this.gone === null) { this.gone = cb.g - (now ? SL_ROLLS : 0); this.no = null; } }
  update() { if (this.gone !== null && cb.g - this.gone >= SL_ROLLS) this.until = cb.g; }
  floor(ctx) {
    if (cb.g < this.born) return; const k = this.gone === null ? bdHeld((cb.g - this.born) / SL_UNROLLS, 0, 1) : 1 - bdHeld((cb.g - this.gone) / SL_ROLLS, 0, 1), [w, h] = SL_SIZES[this.row], ix = (SL_ALL[0] - w) / 2, iy = (SL_ALL[1] - h) / 2, q = Math.round(iy + h * Math.ceil(k * 9) / 9), [ax, ay] = SL_AT; if (q <= 0) return;
    blit(ctx, SL_PIC.button, 0, this.row * SL_ALL[1], SL_ALL[0], q, ax, ay); if (k < 1) for (const [tone, x, y, ww, hh] of [['#221226', -2, -4, 4, 6], ['#c8883a', -1, -3, 2, 4], ['#ffe494', -1, -3, 2, 1]]) { ctx.fillStyle = tone; ctx.fillRect(ax + ix + x, ay + q + y, w + ww, hh); }                                                // it is a scroll, after all
    let first = 0; this.signed.forEach((t, i) => { blit(ctx, SL_PIC.paint, (first + Math.min(SL_STAGES[i] - 1, Math.floor((cb.g - t) / SL_WET))) * SL_ALL[0], 0, SL_ALL[0], q, ax, ay); first += SL_STAGES[i]; });
    for (const [x, y, t] of this.breaks) blit(ctx, SL_PIC.crackle, Math.min(2, Math.floor((cb.g - t) / 70)) * 120, 0, 120, 92, Math.round(x) - 60, Math.round(y) - 46);
  }
  small(ctx) { if (this.no) blit(ctx, SL_PIC.tile, (this.cracked ? 2 : this.pressed > 0 ? 1 : 0) * 44, 0, 44, 32, this.no[0] - 22, this.no[1] - 16); }
}
const SL_STROKES = [[[[50, 130], [50, 262], [102, 262]]], [[[128, 150], [128, 212]], [[128, 258], [128, 259]]], [Array.from({ length: 23 }, (_, i) => [188 + 24 * Math.sin(Math.PI * 2 * i / 22), 204 - 36 * Math.cos(Math.PI * 2 * i / 22)])]];                    // L, an i that stands on its head, O; as they lie on the button (things.py: STROKES)
function slStroke(way) {                               // where the brush will come down, as wide as it is: red, filling the way it is written
  let far = 0; const parts = way.slice(1).map((q, i) => { const p = way[i], len = Math.hypot(q[0] - p[0], q[1] - p[1]) || 0.001, s = { p, u: [(q[0] - p[0]) / len, (q[1] - p[1]) / len], len, at: far }; far += len; return s; });
  const to = (x, y) => { let best = 1e9, on = 0; for (const { p, u, len, at } of parts) { const s = bdHeld((x - p[0]) * u[0] + (y - p[1]) * u[1], 0, len), d = Math.hypot(x - p[0] - u[0] * s, y - p[1] - u[1] * s); if (d < best) { best = d; on = at + s; } } return [best, on]; };
  const xs = way.map(p => p[0]), ys = way.map(p => p[1]), r = SL_BRUSH; return avMark([Math.min(...xs) - r, Math.min(...ys) - r, Math.max(...xs) + r, Math.max(...ys) + r], (x, y) => to(x, y)[0] <= r, (x, y, k) => to(x, y)[1] <= far * k);
}
function slClosing(ctx) {                              // the name is under it: now it holds, all of it but the small one. Red, from its rim inwards
  const K = slOf(), C = K.closing, O = K.offer; if (!C || !O || O.gone !== null) return; const [x0, y0, x1, y1] = O.rect(), w = x1 - x0, h = y1 - y0, q = Math.round(Math.min(w, h) / 2 * Math.ceil(bdHeld(C.fill, 0, 1) * 5) / 5);
  ctx.fillStyle = lcChecker(ctx, LC_RED); for (const [x, y, ww, hh] of [[x0, y0, w, q], [x0, y1 - q, w, q], [x0, y0 + q, q, h - 2 * q], [x1 - q, y0 + q, q, h - 2 * q]]) if (ww > 0 && hh > 0) ctx.fillRect(x, y, ww, hh);
  const frame = (tone, x, y, ww, hh, b) => { ctx.fillStyle = tone; ctx.fillRect(x, y, ww, b); ctx.fillRect(x, y + hh - b, ww, b); ctx.fillRect(x, y, b, hh); ctx.fillRect(x + ww - b, y, b, hh); }; frame(LC_RED, x0, y0, w, h, 2);
  if (O.no) { O.small(ctx); frame(Math.floor(cb.g / 166) % 2 ? '#f0bc58' : '#fff6dc', O.no[0] - 26, O.no[1] - 19, 52, 38, 2); }                                                              // and there it doesn't
}
const slFlips = () => { slOf().book.flips = cb.g - 750; };
const slWrites = (page, ms = 500) => Object.assign(slOf().book, { page, ms, since: cb.g }), slBlanks = () => { const { page } = slOf().book; if (page >= 0 && page < 5) slWrites(5); };          // 0 to 3 a number, 4 its pages are black, 5 all the ink runs off them; and then it begins again
function slBook(ctx) {                                 // it comes down out of the dark, and turns its own pages
  const N = slOf().book, on = cb.g - N.since; if (N.came === null || N.gone) return; const ms = cb.g - N.came, k = bdHeld(ms / 1000, 0, 1), y = Math.round(N.y) - 72 - Math.round(110 * (1 - k) ** 2) - Math.round(1.5 * Math.sin(ms * 0.0026)); if (N.page === 5 && on >= 750) { N.page = -1; N.flips = cb.g - 1125; }
  if (N.page >= 0) { blit(ctx, SL_PIC.writes, (N.page === 4 ? Math.floor(on / 83) % 6 : Math.min(5, Math.floor(on * 6 / N.ms))) * 72, N.page * 80, 72, 80, Math.round(N.x) - 36, y); return; } const f = Math.floor((cb.g - N.flips) / 125); blit(ctx, SL_BOOK, (f < 18 ? f : Math.floor(ms / 167) % 16) * 72, f < 18 ? 80 : 0, 72, 80, Math.round(N.x) - 36, y);
}
function slFlees() {                                   // no more offers. It shuts, hangs there for a moment, and flutters off into the dark
  const N = slOf().book, g0 = cb.g, x0 = N.x, y0 = N.y; N.gone = true; bdAdd({ bargain: 'bird', over: true, until: g0 + 2400, draw: ctx => {
    const ms = cb.g - g0, k = (ms - 900) / 1500; if (k < 0) { blit(ctx, SL_PIC.bird, Math.min(1, Math.floor(ms / 100)) * 72, 0, 72, 80, Math.round(x0) - 36, y0 - 72 + (ms > 500 ? Math.round(2 * Math.sin(ms * 0.02)) : 0)); return; }
    blit(ctx, SL_PIC.bird, (2 + Math.floor(ms / 75) % 4) * 72, 0, 72, 80, Math.round(x0 - 34 * Math.sin(k * 9) * (1 - 0.4 * k) + 60 * k) - 36, Math.round(y0 - 110 * k * k - 8 * Math.abs(Math.sin(k * 20))) - 72);
  } });
}

// ---- how it goes on
function slStart(e, A) {
  const K = slOf(), a = e.act = { kind: 'bargain', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true }; if (!K.on) { slBegins(e, a); return; } if (e.hp <= slLeast(e)) { slAsksOrEnds(e); return; }
  const turns = SL_TURNS[slHalf()]; K.id = turns[K.turn++ % turns.length]; K.times = 0; if (K.id === 'fall' && !K.lamps.some(l => l.lit())) K.id = 'waiting'; a.A = slMove(K.id); if (!K.raised.length && K.id !== 'waiting') K.ready = Math.min(K.ready, cb.g);          // (the greater the move, the more it takes to have nobody)
  switch (K.id) {
    case 'waiting': if (slFirst('waiting' + slHalf())) slHeSays(e, SL_NAMES.waiting, 700); slEnter(e, a, 'stalk'); break;
    case 'fall': slHeSays(e, SL_NAMES.fall); slPours(e, a); break;
    case 'mirror': slHeSays(e, SL_NAMES.mirror); K.from = [e.x, e.y]; K.goal = slMirrored(cb.hero.x, cb.hero.y); slEnter(e, a, 'glides'); break;
    case 'end': slHeSays(e, SL_NAMES.end, 500); K.way = nhToHim(e); K.count = -1; slEnter(e, a, 'raise'); break;
    case 'offer': slSinksTo(e, SL_STAGE, 'offers'); break;
  }
}
function slEnter(e, a, st) { const K = slOf(); a.st = st; a.g0 = cb.g; a.did = false; e.since = cb.g; e.gbLift = 0; e.away = st === 'waits'; e.outside = ['waits', 'asks', 'last', 'ends'].includes(st) || ['sinks', 'rises'].includes(st) && ['asks', 'last'].includes(K.then); }
function slInto(e, st) { const a = slAct(e) ?? (e.act = { kind: 'bargain', A: slMove('waiting'), g0: cb.g, hit: Infinity, x: e.x, y: e.y, struck: true }); a.end = Infinity; a.rest = undefined; slEnter(e, a, st); }          // whatever he was about to do
function slRests(e, a, ms = BOSSES[e.boss].rest[slHalf()]) { slOf().mark = null; e.outside = e.away = false; e.since = cb.g; a.end = cb.g; a.rest = ms; }
function slBegins(e, a) {                              // a round place, with a dome of dark over it, and nothing on it but the six
  const K = slOf(); K.on = true; [e.x, e.y] = [120, 146]; e.aim = 90; e.view = e.want = 2; PILLARS.length = 0; PILLARS.push(Object.assign([-20, SL_TOP, 280, 130], { hall: true })); a.A = { id: 'begins', name: 'Shadow Lio' };
  K.lamps = SL_LAMPS.map((_, i) => new SlLamp(i)); K.mates = SL_LAMPS.map((_, i) => new SlMate(i)); bdAdd({ bargain: 'air', ground: true, update: step => slLives(e, step) }); bdAdd({ bargain: 'book', sortY: () => K.book.y - 46, draw: slBook }); bdAdd({ bargain: 'under', sortY: () => e.y - 0.2, draw: ctx => slLines(ctx, e, 0) }); bdAdd({ bargain: 'over', sortY: () => e.y + 0.2, draw: ctx => slOver(ctx, e) }); bdAdd({ bargain: 'number', sortY: () => K.number.behind, draw: slNumber }); slEnter(e, a, 'waits');
}
const slSide = e => e.x <= 120 ? 1 : -1;               // where there is more room beside him
function slLives(e, step) {                            // whatever he does
  const K = slOf(), t = cb.g, st = slAct(e)?.st, N = K.book; K.marks = K.marks.filter(m => t - m.landed < 60); if (e.dead) return; const [ax, ay] = ['sinks', 'rises'].includes(st) ? K.goal : [e.x, e.y];
  const near = !N.gone && (['raise', 'counts', 'full'].includes(st) || N.page === 5 || st === 'fell' && !slAct(e).did); if (st === 'waits' || ay > 206 || Math.abs(ax - 120) > 62 || st === 'ends' && t - slAct(e).g0 > SL_ENDS_SO[3] + 1300) N.beside = 0; else if (!N.beside) N.beside = ax >= 120 ? -50 : 50;                                                       // the Book is white, and he is black: it hovers beside him, not behind him. And to write for him it comes to where he is, till all has run off it
  { const [gx, gy] = near ? [e.x + slSide(e) * SL_NEXT, e.y] : [120 + N.beside, 87], d = Math.hypot(gx - N.x, gy - N.y), q = d ? Math.min(1, (Math.abs(gy - N.y) > 0.01 ? 0.27 : 0.081) * step / d) : 0; N.x += (gx - N.x) * q; N.y += (gy - N.y) * q; } if (e.scripted) return; e.hp = Math.max(e.hp, slLeast(e)); if (st && st !== 'waits' && e.hp <= slLeast(e) && !['caught', 'reels', 'sinks', 'rises', 'asks'].includes(st)) { slAsksOrEnds(e); return; } slReady(e);
}
function slOff() {                                     // whatever is on its way comes to nothing
  const K = slOf(); K.mark = null; K.edge = null; K.lines.level = -1; slBlanks(); if (K.number.until < 0) K.number.on = false; for (const f of slAll('flame')) f.until = cb.g; K.strokes = []; K.closing = null; K.offer?.rolls(); K.offer = null; K.stands = null; K.poured = -1; for (const m of K.mates) if (m.does === 'holds') m.turns('stands');
}
function slAsksOrEnds(e) { const K = slOf(); slOff(); slLowers(); e.venom = e.burn = e.chill = e.static = e.rend = e.dazzleUntil = 0; e.marked = false; e.frozenUntil = e.stunUntil = e.pinnedUntil = e.statueUntil = 0; if (K.asked) { e.scripted = true; slSinksTo(e, SL_STAGE, 'last'); } else slSinksTo(e, SL_MID, 'asks'); }
function slSinksTo(e, to, then) { const K = slOf(); K.from = [e.x, e.y]; K.goal = to; K.then = then; slInto(e, 'sinks'); if (K.id && then === 'offers') e.act.A = slMove('offer'); slBlot(e.x, e.y, 1400); }                          // into his own ink, and out of it somewhere else

// ---- how it begins
function slWaits(e, a, ms, over) {                     // six lights; it comes down; hello, Lio; only you; no
  const K = slOf(), h = cb.hero; K.lamps.forEach((l, i) => { if (l.since === null && ms >= 250 + 150 * i) l.kindles(); }); if (ms >= 1150 && K.book.came === null) { K.book.came = K.book.flips = cb.g; cbLog('A book comes down out of the dark, and turns its own pages'); }
  if (ms >= 1950 && slFirst('hello')) { ldSays(96, 98, 'HELLO,', 700); const g0 = cb.g; bdAdd({ bargain: 'name', over: true, until: g0 + 1500, draw: ctx => blit(ctx, SL_PIC.name, Math.min(3, Math.floor((cb.g - g0) / 130)) * 52, 0, 52, 26, 119, 91) }); }
  if (ms >= 3150 && slFirst('price')) ldSays(120, 98, 'ONLY YOU.', 650); if (ms >= 4050 && slFirst('no')) slOurs('NO.', 700);
  if (ms >= 4350 && slFirst('ink')) {                  // the ink runs off its pages: it gets there first, and it runs out from above
    const g0 = cb.g, x = e.x - 12, y = e.y - 78; cbLog('Ink runs off its pages, and stands up: Lio, if he had said yes');
    bdAdd({ bargain: 'stream', y: e.y + 1, until: g0 + 1250, draw: ctx => { const q = cb.g - g0, hgt = Math.floor(84 * bdHeld(q / 200, 0, 1)), cut = Math.floor(78 * bdHeld((q - 990) / 260, 0, 1)); if (hgt > cut) blit(ctx, SL_PIC.stream, Math.floor(q / 83) % 4 * 24, cut, 24, hgt - cut, x, y + cut); } });
  }
  if (ms >= 4560) { e.away = false; if (cb.g >= (K.flaked ?? 0)) { K.flaked = cb.g + 200; slFlakes(e.x, e.y, 1, 16, 30); } } if (over) { K.ready = cb.g + 2850; slRests(e, a, 178); }
}

// ---- No More Waiting
const slStep = (e, [gx, gy], px) => { const d = Math.hypot(gx - e.x, gy - e.y), k = Math.min(1, px / (d || 1)); e.x += (gx - e.x) * k; e.y += (gy - e.y) * k; slOf().walked += Math.min(px, d); };
function slAimsCut(e, r) {                             // a red fan, from where he will stand
  const K = slOf(), h = cb.hero; K.way = lcFar(e.x, e.y, h.x, h.y) > 2 ? nhToHim(e) : [0, 1]; slSees(e); const deg = Math.atan2(K.way[1], K.way[0]) * 180 / Math.PI; if (K.mark?.r === r && Math.abs(angDiff(deg, K.mark.deg)) <= 3 && lcFar(...K.from, e.x, e.y) < 1) return;
  K.from = [e.x, e.y]; K.goal = avKept(SL_ROOM, e.x + K.way[0] * SL_LUNGE, e.y + K.way[1] * SL_FLAT * SL_LUNGE).map(Math.round); K.mark = Object.assign(kgFan(...K.goal, r, deg, SL_WIDE), { r, deg });
}
function slLands(e, move, more = 2) { const K = slOf(), M = K.mark; M.landed = cb.g; K.marks.push(M); K.mark = null; vgShakes(more, 180); return slHarms(move, (x, y) => M.holds(Math.round(x), Math.round(y)), e.x, e.y); }
function slWaitsNoMore(e, a, ms, k, over, step) {
  const K = slOf(), h = cb.hero, next = st => slEnter(e, a, st), far = lcFar(e.x, e.y, h.x, h.y);
  switch (a.st) {
    case 'stalk': K.still = far <= SL_NEAR; if (!K.still) { slStep(e, avKept(SL_ROOM, h.x, h.y), SL_PACE * step); slSees(e); } if (far <= SL_NEAR) next('cut_up'); else if (over) next('gathers'); break;
    case 'gathers': slSees(e); if (over) { K.way = nhToHim(e); K.from = [e.x, e.y]; K.goal = avKept(SL_ROOM, h.x - K.way[0] * SL_HALT, h.y - K.way[1] * SL_FLAT * SL_HALT); next('dash'); } break;
    case 'dash': { const q = 1 - (1 - k) ** 2.2; [e.x, e.y] = [0, 1].map(i => Math.round(K.from[i] + (K.goal[i] - K.from[i]) * q)); if (Math.floor(ms / 66) !== Math.floor((ms - step) / 66)) slBlot(e.x, e.y, 900); if (over) next('cut_up'); break; }
    case 'cut_up': if (k < 0.35 || !K.mark) slAimsCut(e, SL_CUT[0]); K.mark.fill = ms / (slFor('cut_up') + SL_BLOW); if (over) next('cut'); break;
    case 'cut': case 'back': {
      const first = a.st === 'cut'; if (!a.did) { const q = Math.min(1, ms / SL_BLOW); [e.x, e.y] = [0, 1].map(i => Math.round(K.from[i] + (K.goal[i] - K.from[i]) * q)); if (ms >= SL_BLOW) { a.did = true; const w = K.way, [gx, gy] = K.goal; slLands(e, first ? 'cut' : 'back'); for (const d of [-55, 0, 55]) { const [ux, uy] = uv(Math.atan2(w[1], w[0]) * 180 / Math.PI + d), r = 34 + Math.random() * 20; slBlot(gx + ux * r, gy + uy * r * SL_FLAT); } } }
      if (a.did && ms >= SL_BLOW + 66 && !(first && K.times === 1)) { if (!K.mark) { if (first) slAimsCut(e, SL_CUT[1]); else K.mark = slRing(e); } K.mark.fill = (ms - SL_BLOW - 66) / (349 + slFor(first ? 'back_up' : 'swing_up')); }                                           // and back again, at where Lio is now; and then once round himself
      if (over) { if (first && K.times === 1) slRests(e, a); else next(first ? 'back_up' : 'swing_up'); } break;
    }
    case 'back_up': case 'swing_up': K.mark.fill = (266 + ms) / (349 + slFor(a.st)); if (over) next(a.st.slice(0, -3)); break;
    case 'swing': {
      if (!a.did && ms >= SL_BLOW) { a.did = true; slLands(e, 'swing', 3); const g0 = cb.g, x = Math.round(e.x) - 84, y = Math.round(e.y) - 56; bdAdd({ bargain: 'whirl', ground: true, until: g0 + 330, draw: ctx => blit(ctx, SL_PIC.whirl, Math.min(4, Math.floor((cb.g - g0) / 66)) * 168, 0, 168, 112, x, y) }); } else if (K.mark) K.mark.fill = 1;
      if (over) { if (slHalf() && !K.times) { K.times = 1; next('gathers'); } else slRests(e, a); } break;                                                                                     // later on he is not done with that
    }
  }
}
function slRing(e) { const x = Math.round(e.x), y = Math.round(e.y), [r0, r1] = SL_RING, far = (px, py) => lcFar(x, y, px, py); return avMark([x - r1, y - r1 * SL_FLAT, x + r1, y + r1 * SL_FLAT], (px, py) => far(px, py) <= r1 && far(px, py) >= r0, (px, py, k) => far(px, py) <= r0 + (r1 - r0) * k); }          // at his very feet it goes over one's head

// ---- Your Friends Will Fall
const slTurn = (e, [ax, ay], [bx, by]) => angDiff(Math.atan2((by - e.y) / SL_FLAT, bx - e.x) * 180 / Math.PI, Math.atan2((ay - e.y) / SL_FLAT, ax - e.x) * 180 / Math.PI);                       // as he sees it: from one place to the other, round him
function slPours(e, a) {                               // over whom Lio is nearest to, as he sees it; and then over the next, always on round the ring: first to the side to which Lio has gone
  const K = slOf(), h = [cb.hero.x, cb.hero.y]; let best = -1; if (K.poured < 0) SL_LAMPS.forEach((l, i) => { if (K.lamps[i].lit() && (best < 0 || Math.abs(slTurn(e, h, l)) < Math.abs(slTurn(e, h, SL_LAMPS[best])))) best = i; });
  else { if (K.times === 1) K.round = slTurn(e, SL_LAMPS[K.poured], h) >= 0 ? 1 : -1; best = SL_ROUND[(SL_ROUND.indexOf(K.poured) + K.round + 6) % 6]; } if (best < 0 || !K.lamps[best].lit()) { K.poured = -1; slRests(e, a); return; }                                              // (nobody has a light)
  K.poured = best; K.times++; const [lx, ly] = SL_LAMPS[best], d = lcFar(e.x, e.y, lx, ly) || 1; K.way = [(lx - e.x) / d, (ly - e.y) / SL_FLAT / d]; e.aim = bkSees(e, lx, ly); slLowers(best); slRaises(best); K.mates[best].holds(); slEnter(e, a, 'pour_up');
  K.mark = kgFan(Math.round(e.x), Math.round(e.y), Math.max(84, d + SL_PAST), Math.atan2(K.way[1], K.way[0]) * 180 / Math.PI, SL_POUR); K.reach = Math.max(84, d + SL_PAST);
}
function slBurns(e, a, ms, over) {
  const K = slOf(), h = cb.hero; if (a.st === 'pour_up') { K.mark.fill = ms / (slFor('pour_up') + SL_BLOW); if (over) slEnter(e, a, 'pour'); return; }
  if (ms >= SL_BLOW && !a.did) {
    a.did = true; const M = a.burns = K.mark, deg = Math.atan2(K.way[1], K.way[0]) * 180 / Math.PI; M.landed = cb.g; K.marks.push(M); K.mark = null; vgShakes(3, 220); K.lamps[K.poured].bends = [cb.g, cb.g + SL_BURNS + 60]; let many = 0;
    for (let r = 24; r < K.reach - 4; r += 17) { const n = Math.max(1, Math.ceil(2 * SL_POUR * Math.PI / 180 * r / 20)); for (let j = 0; j < n; j++) { const [ux, uy] = uv(deg + SL_POUR * (2 * (j + 0.5 + Math.random() * 0.4 - 0.2) / n - 1)); slFlame(e.x + ux * r, e.y + uy * r * SL_FLAT, SL_BURNS - r / 2, r / 2, many++ % 3 === 2); } }
  }
  if (a.did && ms < SL_BLOW + SL_BURNS && a.burns.holds(Math.round(h.x), Math.round(h.y))) slHarms('fire', (x, y) => a.burns.holds(Math.round(x), Math.round(y)), e.x, e.y); if (!over) return; K.mates[K.poured].turns('raised'); if (K.times < SL_POURS[slHalf()]) slPours(e, a); else { K.poured = -1; slRests(e, a); }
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
      const [gx, gy] = slMirrored(h.x, h.y), x = e.x, y = e.y; slStep(e, [gx, gy], SL_GLIDES * step); K.still = Math.hypot(e.x - x, e.y - y) < 0.022 * step; e.aim = (glDir(h.aim) * 45 + 180) % 360; if (K.times === 1 && slFirst('all')) slOurs('HE DOES WHAT YOU DO!');
      if (over) { [e.x, e.y] = [Math.round(e.x), Math.round(e.y)]; K.way = nhToHim(e); const d = lcFar(e.x, e.y, h.x, h.y) + SL_BEYOND; K.from = [e.x, e.y]; K.goal = [e.x + K.way[0] * d, e.y + K.way[1] * d * SL_FLAT]; K.reach = d; K.mark = avLane(e.x, e.y, ...K.goal, SL_BAND); next('mirror_up'); } break;
    }
    case 'mirror_up': e.aim = bkSees(e, ...K.goal); K.mark.fill = ms / (slFor('mirror_up') + SL_BLOW); if (over) next('mirror_cut'); break;
    case 'mirror_cut': if (ms >= SL_BLOW && !a.did) { a.did = true; K.times++; const M = K.mark; M.landed = cb.g; K.marks.push(M); K.mark = null; vgShakes(3, 200); new SlInk(e.x, e.y, K.way, K.reach, SL_BAND, true); slHarms('mirror', (x, y) => M.holds(Math.round(x), Math.round(y)), h.x - K.way[0] * 10, h.y - K.way[1] * 6); }
      if (over) { if (K.times < SL_CUTS) next('mirrors'); else slRests(e, a); } break;
  }
  if (!['mirrors', 'mirror_up'].includes(a.st)) return;                                                                     // whoever only does as Lio does runs into whom Lio wants him to
  for (let j = 0; j < 6; j++) if (K.lamps[j].lit() && ['stands', 'raised', 'holds'].includes(K.mates[j].does)) {
    const d = lcFar(e.x, e.y, ...SL_LAMPS[j]); if (d <= SL_MEETS) { if (slFirst('sent')) cbLog('Lio has gone to one lamp, and so he ran into whoever stands across from it'); slCaught(e, j); return; } if (d <= 66 && K.mates[j].does === 'stands') K.mates[j].raises(); else if (d > 66 && K.mates[j].does === 'raised' && !K.raised.includes(j)) K.mates[j].lowers();
  }
}

// ---- I Can End This Now
function slCounts(row, ms = 0) { Object.assign(slOf().number, { row, on: true, since: cb.g, until: ms ? cb.g + ms : -1 }); }
function slCanEndIt(e, a, ms, k, over, step) {
  const K = slOf(), h = cb.hero, next = st => slEnter(e, a, st);
  switch (a.st) {
    case 'raise': K.way = nhToHim(e); slSees(e); if (over) next('counts'); break;
    case 'counts': {
      const n = Math.min(3, Math.floor(k * 4)); if (n !== K.count) { K.count = n; slCounts(n); slWrites(n, slFor('counts') / 4); K.lines = { level: n, pulled: null }; slFlakes(e.x, e.y, 3, 18, 20); vgShakes(1 + (n >> 1), 120); } const to = nhToHim(e), was = Math.atan2(K.way[1], K.way[0]), turn = angDiff(Math.atan2(to[1], to[0]) * 180 / Math.PI, was * 180 / Math.PI) * Math.PI / 180, now = was + bdHeld(turn, -SL_TURNS_BY * step, SL_TURNS_BY * step);
      K.way = [Math.cos(now), Math.sin(now)]; slSees(e); if (!K.edge || K.edge.n !== n || Math.abs(angDiff(now * 180 / Math.PI, K.edge.deg)) > 3 || over) K.edge = slEdge(Math.round(e.x), Math.round(e.y), K.way, n); K.edge.fill = 0; if (over) { slWrites(4); next('full'); } break;
    }
    case 'full': K.edge.fill = ms / (slFor('full') + SL_BLOW * 2); if (cb.g >= (K.flaked ?? 0)) { K.flaked = cb.g + 190; slFlakes(e.x, e.y, 1, 20, 60); } if (over) { K.lines.pulled = cb.g; next('fell'); } break;
    case 'fell':
      if (!a.did && ms >= SL_BLOW * 2) { a.did = true; const M = K.edge; K.edge = null; slCounts(3, 260); slBlanks(); vgShakes(6, 420); slHarms('fell', (x, y) => M.holds(Math.round(x), Math.round(y)), h.x - M.way[0] * 10, h.y - M.way[1] * 6); new SlInk(M.x, M.y, M.way, ...SL_EDGE[3], false); for (let i = 0; i < 7; i++) { const s = 34 + 30 * i, o = Math.random() * 52 - 26; slBlot(M.x + M.way[0] * s - M.way[1] * o, M.y + (M.way[1] * s + M.way[0] * o) * SL_FLAT); } }
      if (over) next('stuck'); break;
    case 'stuck': if (over) slRests(e, a); break;
  }
  if (['counts', 'full'].includes(a.st)) { const N = K.number, half = [34, 56, 80, 110, 34][N.row] / 2; N.x = Math.round(bdHeld(e.x + (slMark(e, 7)?.[0] ?? -8) + slSide(e) * (18 + half), half + 2, 238 - half)); N.y = e.y >= 206 ? Math.round(e.y - 88) : 58; N.behind = e.y - 90; }                    // over the Book, beside his sword, clear of those who stand at the back; and nobody is hidden by it
}

// ---- The Offer
function slOffers(e, a, ms) {
  const K = slOf(), h = cb.hero, t = cb.g, O = K.offer, half = slHalf(), writes = SL_WRITES[half], S = [Math.round(h.x), Math.round(h.y)]; e.aim = 90;
  for (let s = 0; s < 3; s++) {
    const starts = 178 + s * (writes + SL_BETWEEN); if (O.signed.length !== s || ms < starts) continue; if (!K.strokes.length) { K.strokes = SL_STROKES[s].map(slStroke); slFlips(); } for (const q of K.strokes) q.fill = (ms - starts) / writes; if (ms < starts + writes) continue;
    O.signed.push(t); vgShakes(2, 160); const those = K.strokes; K.strokes = []; for (const q of those) { q.landed = t; K.marks.push(q); } if (!O.onNo(...S)) slHarms('paint', (x, y) => !O.onNo(x, y) && those.some(q => q.holds(Math.round(x), Math.round(y))), h.x, h.y - 6);
  }
  const closes = 178 + 3 * (writes + SL_BETWEEN) + K.grace; if (ms >= closes) { K.closing ??= {}; K.closing.fill = (ms - closes) / SL_CLOSES[half]; } if (O.onNo(h.x, h.y)) K.stands ??= t; else K.stands = null; O.pressed = K.stands === null ? 0 : t - K.stands;
  if (half && !K.hopped && O.pressed >= SL_HOPS) { K.hopped = true; K.stands = null; slBits(...O.no, 4, 16); O.hops(h.x, h.y); K.grace = Math.max(0, ms + SL_TERMS - closes - SL_CLOSES[half]); slHeSays(e, 'SORRY. TERMS CHANGED.'); cbLog('Sorry. Terms changed'); }                       // later on it hops off, once; and one has the time to get there
  else if (O.pressed >= SL_PRESSED) { slRefused(e, a); return; } if (ms < closes + SL_CLOSES[half]) return; vgShakes(5, 340); if (O.holds(h.x, h.y)) slSigned(e, a); else { slOff(); slRests(e, a); }                                                                                        // (he stands beside it: nothing is agreed)
}
function slRefused(e, a) {                             // NO.
  const K = slOf(), O = K.offer; O.cracked = true; for (const [x, y] of [O.no, [76, 196], [166, 172], [122, 250]]) O.breaks.push([x, y, cb.g]); slOurs('NO.', 700); K.strokes = []; K.closing = null; K.stands = null; slLowers(); slEnter(e, a, 'refused'); slLoses(e, SL_REFUSED); if (slFirst('refused')) cbLog('NO. It was only paint and gold');
}
function slSigned(e, a) {
  const K = slOf(); slHarms('accept', () => true, e.x, e.y); slVision(); K.deals = Math.min(2, K.deals + 1); slOff(); slLowers(); SL_ROUND.forEach((i, n) => { K.lamps[i].out = [cb.g + 120 * n, cb.g + SL_ALONE + 90 * n]; }); K.ready = cb.g + SL_ALONE + 700; slEnter(e, a, 'signed'); cbLog('Lio has signed. For a while nobody is with him');
}

// ---- at half his strength: it asks the six
function slAsks(e, a, ms, over) {
  const K = slOf(); e.aim = 90; if (slFirst('fail')) { slHeSays(e, "THEY'LL FAIL YOU.", 900); slFlips(); }
  SL_ROUND.forEach((i, n) => {                         // the dark leans on the ring; it bends, and it holds
    if (ms >= 1100 + 150 * n && slFirst('bends' + n)) { K.lamps[i].bends = [cb.g, cb.g + 1150]; K.mates[i].holds(); vgShakes(1, 120); }
    if (ms >= 2550 + 190 * n && slFirst('no' + n)) { slNo(SL_HOMES[i][0], SL_HOMES[i][1] - 58); K.lamps[i].flares(); K.mates[i].turns('raised'); K.lamps[i].high = true; K.raised.push(i); }
  });
  if (ms >= 3900 && slFirst('reels')) { vgShakes(4, 260); slFlakes(e.x, e.y, 9); slOurs("I'M JUST NOT AGREEING."); cbLog("Six times NO. \"I'm listening. I'm just not agreeing.\""); }
  if (over) { K.asked = true; K.turn = 0; for (const i of K.raised) { K.mates[i].lowers(); K.lamps[i].high = false; } K.raised = []; K.ready = cb.g + 1069; slRests(e, a, 237); }
}

// ---- the end: there is no small button any more
function slOffersAgain(at = cb.g) { const K = slOf(); K.offer = new SlOffer(K.row); K.offer.born = at; K.offer.last = true; K.closing = null; K.again = at; }
function slLast(e) {
  const K = slOf(), ms = cb.g - K.again; e.aim = 90; if (!K.offer || ms < SL_UNROLLS + 300) return; K.closing ??= {}; K.closing.fill = (ms - SL_UNROLLS - 300) / SL_LAST; if (ms < SL_UNROLLS + 300 + SL_LAST) return;
  slVision(); K.offer.rolls(); if (++K.row > 2) { slShatters(e); return; } slOffersAgain(cb.g + SL_VISION);                    // nobody has said it: so he sees it, and it runs back, and there is less of it
}
function slSaysNo(e) {                                 // a blow of his, wherever it falls: NO
  const K = slOf(), h = cb.hero; if (slAct(e)?.st !== 'last' || !K.offer) return; K.blows++; const [ux, uy] = bkToward(h.aim), x = h.x + ux * 18, y = h.y + uy * 18; K.offer.breaks.push([x, y, cb.g]); slBits(x, y, 5, 26); vgShakes(2 + K.blows, 200); ldSays(h.x, 26, 'NO.', 500, true); if (K.blows >= 3) slShatters(e);
}
function slShatters(e) { const K = slOf(); K.offer?.bursts(); K.offer = null; K.closing = null; vgShakes(6, 500); for (let i = 0; i < 6; i++) { K.lamps[i].flares(); K.mates[i].raises(); } e.hp = 0; slInto(e, 'ends'); e.act.A = { id: 'no', name: 'No' }; cbLog('NO. The great button goes to pieces'); }
function slEndsSo(e, a, ms) {
  const K = slOf(), T = SL_ENDS_SO; e.aim = 90; for (let i = 0; i < 6; i++) if (ms >= T[0] + 200 * i && slFirst('crack' + i)) { K.cracks[i] = cb.g; hvSparks(e.x, e.y, 34, i, 6, 22); vgShakes(1, 100); }                                                          // one light after the other, from within
  if (ms >= T[1] && slFirst('will')) slHeSays(e, 'THEY WILL FAIL YOU.'); if (ms >= T[2] && slFirst('carried')) slOurs('THEY CARRIED ME DOWN A MOUNTAIN.');
  if (ms >= T[3]) {                                    // like dried ink
    if (slFirst('crumbles')) { cbLog('He cracks, and crumbles like dried ink'); for (let i = 0; i < 6; i++) { K.mates[i].lowers(); cbAt(cb.g + 300 + 110 * i, () => cb.bargain?.on && hvFlight([e.x, e.y + 8], [SL_LAMPS[i][0], SL_LAMPS[i][1] + 18], i)); } }
    if (ms < T[3] + 1700 && cb.g >= (K.flaked ?? 0)) { K.flaked = cb.g + 130; slFlakes(e.x, e.y, 3, 16, 50); } if (ms > T[3] + 1670) e.away = true;
  }
  if (ms >= T[4] && slFirst('flees')) { slFlees(); cbLog('The Book snaps shut, and flutters off into the dark'); } if (ms >= T[5] && slFirst('book')) slOurs('DID WE BEAT A BOOK?', 700); if (ms >= T[6] && slFirst('one')) slOurs('WE SAID NO TO ONE.', 700);
  if (ms >= T[7] && K.dome === null) { K.dome = cb.g; vgShakes(3, 700); cbLog('The dome opens. On the black throne sits a man without a helm'); } if (ms >= T[8]) cbKill(e, {});
}

// ---- one step of a move; at its end he rests (gbStep)
function slStepOn(e, step) {
  const a = e.act, K = slOf(); if (!a.st) return; const ms = cb.g - a.g0, all = slFor(a.st), over = ms >= all, k = bdHeld(ms / all, 0, 1), next = st => slEnter(e, a, st);
  switch (a.st) {
    case 'waits': slWaits(e, a, ms, over); break;
    case 'stalk': case 'gathers': case 'dash': case 'cut_up': case 'cut': case 'back_up': case 'back': case 'swing_up': case 'swing': slWaitsNoMore(e, a, ms, k, over, step); break;
    case 'pour_up': case 'pour': slBurns(e, a, ms, over); break;
    case 'glides': case 'mirrors': case 'mirror_up': case 'mirror_cut': slDoesAsHe(e, a, ms, k, over, step); break;
    case 'raise': case 'counts': case 'full': case 'fell': case 'stuck': slCanEndIt(e, a, ms, k, over, step); break;
    case 'sinks': if (over) { [e.x, e.y] = K.goal; e.aim = 90; ssTurned(e); next('rises'); slBlot(e.x, e.y, 1400); } break;
    case 'rises': if (over) { next(K.then); if (K.then === 'offers') { slFlips(); K.offer = new SlOffer(K.deals); slHeSays(e, SL_NAMES.offer, 900); K.hopped = false; K.grace = 0; } else if (K.then === 'last') { slOffersAgain(); ldSays(120, 26, 'YOU. ALONE.', 1200); cbLog('One last offer, and there is no small button any more. Strike'); } } break;
    case 'offers': e.aim = 90; if (over) { next('offered'); K.offer.no = K.offer.farFrom(cb.hero.x, cb.hero.y); if (slFirst('other')) slOurs('THE OTHER ONE, KID!'); } break;
    case 'offered': slOffers(e, a, ms); break;
    case 'signed': if (over) slRests(e, a); break;
    case 'refused': if (ms >= 250 && K.offer) { vgShakes(4, 300); K.offer.bursts(); K.offer = null; } if (over) next('dazed'); break;
    case 'caught': if (over) slStruckBy(e, K.by); break;                                                                    // (he has not come: the way was barred)
    case 'reels': { const q = Math.min(1, k * 1.6); [e.x, e.y] = [0, 1].map(i => Math.round(K.from[i] + (K.goal[i] - K.from[i]) * q)); if (over) next('dazed'); break; }
    case 'dazed': if (over) { K.ready = cb.g + SL_LULL[slHalf()]; slRests(e, a); } break;
    case 'asks': slAsks(e, a, ms, over); break;
    case 'last': slLast(e); break;
    case 'ends': slEndsSo(e, a, ms); break;
  }
}
function slPose(e, a, t = cb.g) {                      // which drawing of him is up: [action, drawing]
  const A = BOSSES[e.boss].anims, K = slOf(), loops = (act, ms) => { const [, n, d] = A[act]; return [act, Math.floor(Math.max(0, ms) / d) % n]; }, once = (act, ms) => { const [, n, d] = A[act]; return [act, bdHeld(Math.floor(ms / d), 0, n - 1)]; }; if (!a?.st) return loops('idle', t - (e.since ?? 0));
  const [, , act, seen] = SL_OWN[a.st], ms = Math.max(0, t - a.g0); if (a.st === 'waits') return ['form', bdHeld(Math.floor((ms - 4560) / 167), 0, 7)]; if (a.st === 'caught') return K.pose ?? loops('idle', ms); if (['stalk', 'mirrors'].includes(a.st)) return K.still ? loops('idle', t) : ['walk', Math.floor(K.walked / SL_LOOP) % 8];
  if (a.st === 'asks') return ms >= 3900 ? once('refused', ms - 3900) : loops('offered', ms); if (a.st === 'ends') return ms >= SL_ENDS_SO[3] ? once('crumble', ms - SL_ENDS_SO[3]) : once('kneel', ms); return seen ? [act, seen[bdHeld(Math.floor(ms / slFor(a.st) * seen.length), 0, seen.length - 1)]] : loops(act, ms);
}

// ---- how it is seen
function slMark(e, k) {                                // where one of the six cracks is in the drawing that is up (0 to 5), or the flame of his lantern (6), or the point of his sword (7), seen from his feet; null if one can't see it (art/handdrawn/shadow-lio-marks.json)
  const K = slOf(); if (!e.up) return null; if (K.up !== e.up) { K.up = e.up; const [, act, d, f] = /^(\D+)(\d)\.(\d+)$/.exec(e.up), those = BOSSES[e.boss].marks[act][d].split(' '); K.word = those[Math.min(+f, those.length - 1)]; }
  const w = K.word.slice(k * 4, k * 4 + 4); return w[0] === '.' ? null : [+w.slice(0, 2) - 50, -w.slice(2)];
}
function slOver(ctx, e) {                              // his cracks: where one of them has struck him it stays open, and it glows in that one's light. And what the Book writes, before him
  const K = slOf(), a = slAct(e), x = Math.round(e.x), y = Math.round(e.y); if (e.away || e.dead) return;
  if (!(a?.st === 'ends' && cb.g - a.g0 > SL_ENDS_SO[3] + 420)) K.cracks.forEach((t, i) => { const m = t !== null && slMark(e, i); if (m) blit(ctx, SL_PIC.crack, (cb.g - t < 170 ? 0 : 1 + (Math.floor((cb.g - t) / 230) + i) % 2) * 13, i * 13, 13, 13, x + m[0] - 6, y + m[1] - 6); });
  slLines(ctx, e, 1);
}
function slLines(ctx, e, front) {                      // what it writes goes round him, once more with each number; and when he strikes, all of it runs up his sword
  const N = slOf().lines, q = N.pulled === null ? -1 : Math.floor((cb.g - N.pulled) / 83); if (N.level < 0 || q > 1 || e.away || e.dead) return; blit(ctx, SL_PIC.lines, (q < 0 ? Math.floor(cb.g / 83) % 16 : 16 + q) * 64, (N.level * 2 + front) * 124, 64, 124, Math.round(e.x) - 32, Math.round(e.y) - 114);
}
function slPoly(ctx, pts) {                            // a flat shape, row by row: its edges stay hard
  const ys = pts.map(p => p[1]), y1 = Math.min(CB.H - 1, Math.ceil(Math.max(...ys))); for (let y = Math.max(0, Math.floor(Math.min(...ys))); y <= y1; y++) {
    const c = y + 0.5; let a = 1e9, b = -1e9; for (let i = 0; i < pts.length; i++) { const p = pts[i], q = pts[(i + 1) % pts.length]; if (p[1] <= c === q[1] <= c) continue; const x = p[0] + (c - p[1]) * (q[0] - p[0]) / (q[1] - p[1]); a = Math.min(a, x); b = Math.max(b, x); }
    a = Math.round(Math.max(a, -2)); b = Math.round(Math.min(b, CB.W + 2)); if (b > a) ctx.fillRect(a, y, b - a, 1);
  }
}
function slLine(ctx, [ax, ay], [bx, by], w) { const n = Math.ceil(Math.max(Math.abs(bx - ax), Math.abs(by - ay), 1)); for (let i = 0; i <= n; i++) { const x = Math.round(ax + (bx - ax) * i / n), y = Math.round(ay + (by - ay) * i / n); if (x > -3 && x < CB.W + 2 && y > -3 && y < CB.H + 2) ctx.fillRect(x, y, w, w); } }
function slShadows(ctx, e) {                           // his shadows. Those in the light of the two who have their arms raised are long and dark, and their edge has the colour of that light
  const K = slOf(), x = Math.round(e.x), y = Math.round(e.y), at = ([ux, uy], on, off) => [x + ux * on - uy * off, y + (uy * on + ux * off) * SL_FLAT], wide = s => SL_HALF + SL_OPENS * s, all = SL_LAMPS.map((l, i) => K.lamps[i].lit() ? slAway(x, y, l) : null); ctx.save(); ctx.globalCompositeOperation = 'multiply';
  all.forEach((w, i) => { if (!w) return; if (K.raised.includes(i)) { ctx.fillStyle = '#6e60a6'; slPoly(ctx, [at(w, SL_FROM, wide(SL_FROM)), at(w, 300, wide(300)), at(w, 300, -wide(300)), at(w, SL_FROM, -wide(SL_FROM))]); } else { ctx.fillStyle = '#b2aad4'; slPoly(ctx, [at(w, 0, 6), at(w, 30, 9), at(w, 47, 5), at(w, 47, -5), at(w, 30, -9), at(w, 0, -6)]); } }); ctx.restore();
  for (const i of K.raised) {                          // the edges of the two long ones run out from him; once Lio stands between them they are whole
    if (!all[i]) continue; const inside = K.inside === i, run = Math.floor(cb.g / 60) % 14; ctx.fillStyle = SL_COLOURS[i]; for (const side of [-1, 1]) for (let s = SL_FROM + (inside ? 0 : run - 14); s < 230; s += 14) { const p = Math.max(SL_FROM, s), q = s + (inside ? 14 : 8); if (q > p) slLine(ctx, at(all[i], p, side * wide(p)), at(all[i], q, side * wide(q)), inside ? 2 : 1); }
  }
}
function slFloor(ctx) {                                // the place, and what is on it: under everyone
  const K = cb.bargain, e = K && slIt(); if (!K?.on || !e) return; blit(ctx, SL_PIC.plaza, Math.floor(cb.g / 240) % 2 * 240, 0, 240, 304, 0, 0); if (K.dome !== null) blit(ctx, SL_PIC.dome, 0, Math.min(4, Math.floor((cb.g - K.dome) / 230)) * 100, 240, 100, 0, 0);
  for (const o of slAll('offer')) o.floor(ctx); for (const l of K.lamps) l.floor(ctx); if (slCasts(e)) slShadows(ctx, e); for (const m of K.marks) m.draw(ctx); for (const m of K.strokes) m.draw(ctx); for (const o of slAll('offer')) o.small(ctx); slClosing(ctx); if (K.mark) K.mark.draw(ctx); if (K.edge) K.edge.draw(ctx);
  if (slAct(e)?.st === 'mirrors') { const h = cb.hero, d = Math.hypot(h.x - e.x, h.y - e.y), [ux, uy] = bdUnit(h.x - e.x, h.y - e.y); ctx.fillStyle = LC_RED; for (let s = 14 + Math.floor(cb.g / 50) % 8; s < d - 10; s += 8) ctx.fillRect(Math.round(e.x + ux * s) - 1, Math.round(e.y + uy * s) - 1, 2, 2); }                           // (he has him in his eye)
}
function slNumber(ctx) { const N = cb.bargain?.number; if (!N?.on) return; if (N.until >= 0 && cb.g >= N.until) { N.on = false; return; } const ms = cb.g - N.since; blit(ctx, SL_PIC.number, 0, N.row * 40, 116, 40, N.x - 58, N.y - 18 - (ms < 83 ? 5 : ms < 166 ? 2 : 0)); }                 // 9%. 99%. 999%. 9,999%

// ---- the demo's Lio: he mostly goes into one of the two long shadows, and strikes from there; sends him into one of the six; and stands on NO
function slBot(h) {
  const K = cb.bargain, e = K && slIt(); if (!K?.on || !e || e.dead) return false; const B = K.bot, a = slAct(e), st = a?.st ?? 'rest', ms = cb.g - (a?.g0 ?? cb.g), melee = cbMelee(), back = !!cbMoves().step.backwards, still = () => { cb.move = [0, 0]; return true; }, may = () => cb.steps > 0 && cb.g - cb.lastStep > 300;
  if (st !== K.sees) { K.sees = st; if (['stalk', 'gathers', 'pour_up', 'glides', 'raise', 'offers'].includes(st)) B.good = Math.random() < 0.75; } const O = K.offer, all = K.closing && st === 'offered', shut = (x, y) => blocked(x, y, 4) || x < 15 || x > 225 || y > 292;
  const reds = [K.mark, K.edge, ...K.strokes].filter(m => m && m.landed === null), red = (x, y) => { const X = Math.round(x), Y = Math.round(y); return reds.some(m => m.holds(X, Y)) || !!a?.burns && ms < SL_BLOW + SL_BURNS && st === 'pour' && a.burns.holds(X, Y) || !!all && O?.holds(x, y); };
  const dash = (x, y) => { if (back) { h.aim = Math.atan2(-y, -x) * 180 / Math.PI; h.face = dirOf8(h.aim); cb.move = [0, 0]; } else cb.move = bdUnit(x, y); cbStep(); return true; };          // that way
  const flees = late => {                              // the nearest place where nothing comes down (and there he goes, and doesn't dither)
    let best = null, least = 1e9; if (B.goal && cb.g < B.goal[2] && !shut(B.goal[0], B.goal[1]) && !red(B.goal[0], B.goal[1])) { best = B.goal; least = Math.hypot(best[0] - h.x, best[1] - h.y); }
    for (let r = 4; r <= 108 && !best; r += 4) for (let i = 0; i < 24; i++) { const [ux, uy] = uv(i * 15), x = h.x + ux * r, y = h.y + uy * r; if (shut(x, y) || red(x, y)) continue; const d = r + (Math.abs(x - e.x) < 14 && Math.abs(y - e.y) < 9 ? 12 : 0); if (d < least) { least = d; best = [x, y, cb.g + 700]; } }
    if (!best) return still(); B.goal = best; cb.move = bdUnit(best[0] - h.x, best[1] - h.y); return late && least > 11 && may() ? dash(best[0] - h.x, best[1] - h.y) : true;
  };
  const to = (x, y, near = 3) => { if (Math.hypot(x - h.x, y - h.y) < near) return still(); const [ux, uy] = bdUnit(x - h.x, y - h.y); if (red(h.x + ux * 9, h.y + uy * 9) && !red(h.x, h.y)) return still(); cb.move = [ux, uy]; return true; };
  const taps = () => { if (!e.outside && !e.away && dist(h, e) <= (melee ? 34 : 112) + (e.r || 0) && cb.g >= cb.botNext) { cb.botNext = cb.g + 230; cbTap(); } return still(); };
  const round = (x, y) => {                            // round him, not through him
    const ax = h.x - e.x, ay = (h.y - e.y) / SL_FLAT, r = Math.hypot(ax, ay), turn = angDiff(Math.atan2((y - e.y) / SL_FLAT, x - e.x) * 180 / Math.PI, Math.atan2(ay, ax) * 180 / Math.PI); if (r > 70 || r < 1 || Math.abs(turn) < 26) return to(x, y);
    const [ux, uy] = uv(Math.atan2(ay, ax) * 180 / Math.PI + 26 * Math.sign(turn)), q = Math.max(27, r); return to(bdHeld(e.x + ux * q, 16, 224), bdHeld(e.y + uy * q * SL_FLAT, 95, 291));
  };
  if (['waits', 'sinks', 'rises', 'asks', 'offers', 'ends'].includes(st)) return still(); if (st === 'last') { if (O?.open() && cb.g >= cb.botNext && cb.g - O.born > 1100) { cb.botNext = cb.g + 420; cbTap(); } return still(); }
  if (st === 'offered' && O?.no && B.good) { if (O.onNo(h.x, h.y)) return still(); if (red(h.x, h.y) && !all && reds.some(m => m.fill > 0.72)) return flees(true); const d = Math.hypot(O.no[0] - h.x, O.no[1] - h.y); return all && d > 40 && may() ? dash(O.no[0] - h.x, O.no[1] - h.y) : ((cb.move = d > 3 ? bdUnit(O.no[0] - h.x, O.no[1] - h.y) : [0, 0]), true); }
  if (red(h.x, h.y)) { if (K.inside >= 0 && B.good && !['pour'].includes(st) && reds.every(m => m.fill < 0.55)) return taps(); return flees(reds.some(m => m.fill > 0.72 && m.holds(Math.round(h.x), Math.round(h.y))) || st === 'pour'); } if (st === 'offered') return still();
  if (['mirrors', 'mirror_up', 'glides'].includes(st)) { if (!B.good) return still(); let best = 1e9, at = null; SL_LAMPS.forEach(([x, y], i) => { const d = Math.hypot(x - h.x, y - h.y); if (K.lamps[SL_ACROSS[i]].lit() && d < best) { best = d; at = [x, y]; } }); return at ? to(...at) : still(); }
  if (K.raised.length && B.good) {                     // into one of the two long shadows, the nearer one
    let best = null, least = 1e9; for (const i of K.raised) for (const r of melee ? [27, 21] : [76, 60, 44, 28]) { const [ux, uy] = slAway(e.x, e.y, SL_LAMPS[i]), x = e.x + ux * r, y = e.y + uy * r * SL_FLAT; if (shut(x, y) || red(x, y)) continue; const d = Math.hypot(x - h.x, y - h.y); if (d < least) { least = d; best = [x, y]; } break; }
    if (best) return K.inside >= 0 && dist(h, e) <= (melee ? 32 : 108) + (e.r || 0) ? taps() : round(...best);
  }
  return false;
}
