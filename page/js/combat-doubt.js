// Keeper of the Light preview page: the moves of Lio's Doubt (Chapter 22). It is the birthday that Lio never had, as he dreams it: a table laid for five, and nobody at it but a sixteen-year-old in an
// apron, with a broom, his mother's scarf and a burnt cake, twice as big as Lio, because that is how big a doubt gets. The one rule: whoever leaves makes him bigger, and whoever stays makes him smaller.
// After some blows the friends stand there with their backs to Lio, and go, each down another street; whoever is reached before it is out of the picture has been asked, and stays. And what he does is
// all fear, so the answer is each time the one he doesn't expect: eat the cake, stand still when he comes running, strike him from the side he thought of first. No blow ends this fight. The same moves
// as in the game, with its measures (game/scripts/actors/lios_doubt.gd, birthday.gd; pictures: art/src/handdrawn/doubt/). Lio walks here at 64 px a second, there at 76: so whatever he has to walk out
// of, or to, takes its time here, and what comes after him, or goes away from him, is slower, by as much. What it shares with other fights is in combat-bedtime.js, combat-mirrors.js, combat-troll.js,
// combat-scorpion.js, combat-knight.js, combat-despair.js and combat-gate.js. Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const LD_SHAPES = ['theyllleave', 'okayokayokay', 'theotherhalf', 'burntcake', 'dontgo', 'dontlook'];
const LD_PIC = Object.fromEntries(['ground', 'banner', 'table', 'statue', 'candle', 'shade', 'cake', 'soot', 'boom', 'drop', 'eye', 'look', 'ink', 'step', 'puff', 'hug', 'word'].map(k => [k, `enemies/doubt-${k}.png`]));
const LD_FRIENDS = ['wren', 'thorga', 'coralie', 'bramble', 'kara'].map(k => `companions/${k}.png`), LD_BOY = 'npc/cleansed/lio-at-sixteen.png';
const LD_THEY_SAY = ['OBVIOUSLY.', 'ALWAYS.', "I'VE BEEN WAITING FOR YOU TO ASK!", '...TOOK YOU LONG ENOUGH.', "ANVIL'S WARM."], LD_LIGHTS = ['#ffd966', '#9fd8f8', '#5fe0c8', '#f2a65a', '#f06848'];           // and the light each of them has
// his states: ms when he is big and when he is smaller, the action, and which of its drawings are up over that time (null: it loops, or has a way of its own: ldPose)
const LD_OWN = {
  waits: [900, 900, 'idle', [0]], alone: [2000, 2000, 'idle', null], turns: [2300, 2300, 'idle', null], answers: [1500, 1500, 'idle', null], walks: [2600, 2600, 'walk', null],
  jab_up: [700, 600, 'okay', [0, 1, 2, 2]], again_up: [440, 380, 'okay', [1, 2]], jabs: [332, 332, 'okay', [3, 4, 5, 6]], beat_up: [850, 740, 'beat', [0, 1, 1, 2, 2, 2]], beat_on: [440, 400, 'beat', [6, 1, 2, 2, 2]], beats: [498, 498, 'beat', [3, 4, 5, 6, 7, 7]],
  second_up: [900, 760, 'second', [0, 1, 2, 2, 2]], or: [620, 530, 'second', [3, 4, 4]], other_up: [523, 440, 'second', [5]], sweeps: [415, 415, 'second', [6, 7, 8, 9, 10]], gives_up: [1450, 1350, 'reel', null],
  toss_up: [475, 415, 'toss', [0, 1, 2, 2]], tosses: [249, 249, 'toss', [3, 4, 5]], empty: [415, 332, 'toss', [5, 6, 6, 7]],
  go_up: [499, 415, 'go', [0, 1, 2, 2]], goes: [4156, 4156, 'go', null], stops: [249, 249, 'go', [9, 10, 11]], stays: [2400, 2300, 'go', null],
  leap_up: [680, 580, 'go', [0, 1, 2, 2, 1, 2]], leaps: [415, 415, 'trip', [0, 1, 2, 3, 4]], sprawls: [332, 249, 'trip', [4]], lies: [1700, 1600, 'trip', null], rises: [332, 332, 'trip', [7, 8, 9, 10]],
  hides: [249, 249, 'hide', [0, 1, 2]], hidden: [5200, 4800, 'hide', null], peeps: [249, 249, 'hide', [5, 5, 6]],
  leave_up: [501, 501, 'leave', [0, 1, 2]], leaves: [12000, 12000, 'leave', null], swells: [332, 332, 'swell', [0, 1, 2, 3]], grows: [498, 498, 'grow', [0, 1, 2, 3, 4, 5]], proud: [1500, 1500, 'idle', null],
  shrinks: [498, 498, 'mid_shrink', [0, 1, 2, 3, 4, 5]], reels: [2100, 2000, 'reel', null], amazed: [2000, 1900, 'reel', null],
  end_shrinks: [498, 498, 'small_shrink', [0, 1, 2, 3, 4, 5]], end_stands: [2100, 2100, 'small_idle', null], end_offers: [6500, 6500, 'small_offer', null], end_comes: [12000, 12000, 'small_walk', null],
  end_meets: [3088, 3088, 'small_offer', null], end_hugs: [5400, 5400, 'small_idle', null],
};
const LD_STEP = 83, LD_TREADS = 99;                                                                                         // ms: a drawing; and one of his walk, and of his run, as slowly as he goes here
const LD_SCENES = ['waits', 'alone', 'turns', 'answers', 'swells', 'grows', 'shrinks'];                                    // (there he can't be hurt)
const LD_TURNS = [['jab', 'cake', 'go', 'second', 'hide', 'jab', 'second'], ['hide', 'go', 'jab', 'second', 'cake'], ['second', 'go', 'hide', 'jab', 'cake']];          // in turn: alone; with one friend; and smaller
const LD_CLOSE = { jab: 104, second: 84, cake: 235, go: 560, hide: 560 }, LD_AFAR = 235, LD_AGAIN = 8000;                    // px, over the ground: as near as this he comes first; who is further away than this is leaving, surely; ms: but he doesn't think so all the time
const LD_OPEN = { reels: 1.3, amazed: 1.5, gives_up: 1.25, stays: 1.5, lies: 1.35 }, LD_NOTES = { reels: 'BUT... WHY?: +30%', amazed: 'YOU ATE IT: +50%', gives_up: 'NEVER MIND: +25%', stays: 'YOU STAYED: +50%', lies: 'HE FELL OVER: +35%' };              // so much a blow does then
const LD_ROUND = 0.18, LD_STAYS = 0.07, LD_LEFT = 0.06, LD_LEAST = 0.1;                                                    // of his HP: after so many blows they leave; so much one who stays takes from him; so much it gives him when all are gone; nobody strikes him lower than this
const LD_SIZE = [1, 0.7, 0.37], LD_SHADE = [[13, 4], [10.5, 3.2], [8.5, 2.5]];                                              // big, smaller, as he is
const LD_JAB = { r: [136, 116], half: 30, step: 16, many: 5 }, LD_BEAT = [[60, 84, 112], [54, 78, 104]], LD_SWEEP = [128, 110], LD_HALVES = [3, 4];                    // px, over the ground: as far as what his broom sweeps up gets; with each quick one he comes nearer; and then he beats the ground, all round him, three times, each time further; so many halves he sweeps
const LD_LEAPS = [100, 90], LD_FALLS = [52, 48], LD_HOPS = 12, LD_TIMES = [2, 3];                                          // so far he leaps, and there he comes down; so high; and so often after one another
const LD_WALKS = [0.0539, 0.0488, 0.0202], LD_RUNS = [0.0876, 0.0741], LD_LIO = 0.064;                                     // px a ms, as his feet are drawn
const LD_HARM = { jab: 27, beat: 45, sweep: 41, cake: 45, leap: 41, look: 30, word: 32 }, LD_BLOWS = { jab: [36, 0], beat: [84, 0], sweep: [78, 0], cake: [84, 0], leap: [66, 0], look: [12, 0], word: [24, 0] };                     // how far, and how high, it throws Lio
const LD_FROM = { jab: 'jab', beat: 'jab', sweep: 'second', cake: 'cake', leap: 'go', look: 'hide', word: 'leave' };
const LD_CAKE = { many: [5, 7], flies: 560, burns: 2500, wide: 62, near: 12, eats: 220, high: 52, heals: 6, apart: 86 };   // (its candle is the fuse; and so far apart they lie that whoever eats one stands beside the rings of the others)
const LD_LOOK = { many: [6, 5, 5, 4, 4, 0], fast: 0.046, sees: 420, stares: 780, first: 1100, each: [900, 780], wide: 32, again: 600, lids: [66, 37] };              // so many of the windows' looks, with so many friends at the table; ms: who stays in one so long is stared at, so long, and that hurts; and one after another they stare where he is going, anyway; so big is each of them
const LD_STAY = { long: 850, falls: 3.6 };                                                                                  // ms: so long he stands there, and it has closed
const LD_GUEST = { fast: 0.0205, near: 15, waits: 1069, way: [140, 160, 160], rises: 480, says: 120, flies: 1250, flight: 460 }, LD_LEAVE = [[0, 1], [-1, 0], [1, 0], [0, -1]];           // px a ms; so near he has to come; ms: it stands there first; px: from there to where it is out of the picture; down, left, right, up
const LD_INK = [38, 23.5], LD_STICKS = 0.55, LD_WORD = { r: 40, warns: 950, falls: 415, each: 1000, first: 650, most: 7, many: [1, 2, 2] }; // px: so big are his words on the ground; so much of his pace they take; and how they come down
const LD_CHAIRS = [72, 96, 120, 144, 168], LD_SEAT = 67, LD_TABLE = [120, 86], LD_PLINTH = [120, 26];                       // they stand behind the table
const LD_EYES = [[17, 33, 0], [39, 36, 0], [64, 38, 0], [176, 38, 1], [201, 36, 1], [223, 33, 1], [-54, 18, 0], [-28, 20, 0], [268, 20, 1], [294, 18, 1], [-115, 17, 0], [-86, 19, 0], [326, 19, 1], [355, 17, 1]];           // the windows, and which way their house leans
const LD_HOUSES = [[CB.L, 34, -8 - CB.L, 34], [-8, 34, 64, 48], [184, 34, 64, 48], [248, 34, CB.R - 248, 34], [56, 34, 128, 52]], LD_ROOM = [CB.L + 34, 118, CB.R - 34, 280], LD_LAND = [CB.L + 20, 104, CB.R - 20, 292];                       // where nobody goes (the last is the table); where he stands; where a cake lands
const LD_HUG = [21, 1], LD_DAWN = { takes: 3400, most: 650, lean: 0.8 }, LD_STATUE = 420;                                   // px: from Lio to him; ms and px: so long, and so far, it gets light; ms: the statue, a drawing
const LD_LETTERS = "ABCDEFGHIKLMNOPRSTUVWY.,?'-!J", LD_LONG = [5, 4, 4, 5, 4, 4, 5, 5, 1, 4, 4, 5, 5, 5, 4, 4, 4, 5, 5, 5, 5, 5, 1, 2, 4, 1, 2, 1, 4];

const ldOf = () => cb.party ??= { on: false, size: 0, there: [], leavesAt: 0, rounds: 0, moves: 0, asked: 0, turn: 0, jab: 0, side: 0, seen: 0, sided: 0, swept: 0, beaten: 0, stareAt: Infinity, tossed: 0, had: [], leapt: 0, wordAt: Infinity, worded: 0, ranAt: -1e9, stay: null, trips: false, ending: false, told: {}, marks: [], lit: [true, true, true, true, true], looks: null, shut: null, left: null, trod: 0, dawn: null, lio: null, hug: null, at: null, hit: 0, sees: null, bot: {} };
const ldIt = () => cb.enemies.find(o => o.boss && BOSSES[o.boss].party);
const ldAct = e => e?.act?.kind === 'party' ? e.act : null;
const ldMove = id => gbAbility(BOSSES[ldIt().boss], id);
const ldAll = kind => cb.objs.filter(o => o.party === kind && o.until > cb.g);
const ldFor = st => LD_OWN[st][ldOf().size ? 1 : 0];                                                                       // ms: so long that takes him now
const ldTall = () => LD_SIZE[ldOf().size];
const ldNear = id => LD_CLOSE[id] * (0.4 + 0.6 * ldTall());
const ldHere = e => !!e && !e.dead && !e.scripted && !LD_SCENES.includes(ldAct(e)?.st);
const ldLeast = e => Math.round(e.max * LD_LEAST);
const ldOn = (e, x, y) => { const w = 9 * ldTall(); return { x: bdHeld(x, e.x - w, e.x + w), y: bdHeld(y, e.y - 4, e.y + 4) }; };                         // where a blow meets him (nearOn)
const ldMark = m => { ldOf().marks.push(m); return m; };
const ldFirst = what => { const T = ldOf().told, first = !T[what]; T[what] = true; return first; };                         // he hasn't said this yet
const ldSees = e => { e.aim = bkSees(e, cb.hero.x, cb.hero.y); };

// ---- blows
function ldHarms(move, inside, x, y) {                 // x, y: where from
  const K = ldOf(), e = ldIt(), h = cb.hero; if (cb.g < K.hit || h.held || ssAloft(h) || !ldHere(e)) return false;
  const got = ssHarms(move, ldMove(LD_FROM[move]).name, LD_HARM[move], inside, x, y, e, LD_BLOWS); if (got) K.hit = cb.g + (got === 'hurt' ? 600 : 160); return got;
}
function ldHurt(e, h, notes) {                         // a blow on him (cbHit)
  if (!cb.party || !BOSSES[e.boss]?.party || h.own) return; const st = ldAct(e)?.st, k = LD_OPEN[st]; if (k) { h.dmg = Math.max(1, Math.round(h.dmg * k)); notes.push(LD_NOTES[st]); }
}
function ldHad(e, h) {                                 // and after it (or after anything else that takes HP from him): nobody strikes him down. And if somebody is there, where he first thought, he can't make up his mind, and now he doesn't have to
  const K = ldOf(); e.hp = Math.max(e.hp, ldLeast(e)); if (!K.on || e.scripted || !h || h.own || ldAct(e)?.st !== 'or' || !ldInHalf(e, 0, cb.hero.x, cb.hero.y)) return;
  ldBreaksOff(); ldInto(e, 'gives_up'); ldHeSays(e, 'NEVER MIND.', 700); cbLog('You stand where he first thought: he gives it up');
}
function ldLoses(e, part) {
  const much = Math.min(Math.round(e.max * part), e.hp - ldLeast(e)); if (much > 0) { e.hp -= much; cb.nums.push({ v: much, x: e.x, y: e.y - 84 * ldTall(), g0: cb.g, el: 'gold', big: true }); } e.flashUntil = cb.g + 66;
}

// ---- what is said: letter by letter. theirs: that is not him; there: at just this height
function ldSays(x, y, text, holds = 1000, theirs = false, there = false) {
  for (const o of ldAll('words')) o.until = cb.g; let w = 0; const at = [...text].map(c => { const q = w; w += c === ' ' ? 4 : LD_LONG[LD_LETTERS.indexOf(c)] + 2; return q; }), g0 = cb.g, n = text.length;
  const free = q => Math.round(bdHeld(q, CB.L + 6, Math.max(CB.L + 6, CB.R - 6 - w))), y0 = Math.round(!there && y > 43 && y < 88 ? y > 77 ? 88 : 43 : Math.max(16, y)); let x0 = free(x - w / 2);             // (on the white cloth nobody could read it)
  if (y0 === 43) { const sit = (cb.party?.there ?? []).map(i => LD_CHAIRS[i]), over = q => sit.some(c => q < c + 11 && q + w > c - 11); if (over(x0)) x0 = sit.flatMap(c => [c + 11, c - 11 - w]).map(free).filter(q => !over(q)).sort((p, q) => Math.abs(p - x0) - Math.abs(q - x0))[0] ?? x0; }                    // and not in the face of whoever sits there
  bdAdd({ party: 'words', text, over: true, until: g0 + n * 90 + holds, draw: ctx => { for (let i = 0; i < n; i++) { const ms = cb.g - g0 - i * 45; if (ms >= 0 && ms <= holds + n * 45 && text[i] !== ' ') blit(ctx, LD_PIC.word, LD_LETTERS.indexOf(text[i]) * 12, theirs ? 14 : 0, 12, 14, x0 + at[i] - 2, y0 + (ms < 60 ? 2 : 0)); } } });
}
const ldHeSays = (e, text, holds) => ldSays(e.x, e.y - 20 - 82 * ldTall(), text, holds), ldLioSays = (text, holds) => ldSays(cb.hero.x, cb.hero.y - 58, text, holds, true);

// ---- what it is made of
function ldOnce(name, w, h, ax, ay, n, ms, x, y) { const g0 = cb.g; x = Math.round(x); y = Math.round(y); bdAdd({ party: 'once', x, y, over: true, until: g0 + n * ms, draw: ctx => blit(ctx, LD_PIC[name], Math.min(n - 1, Math.floor((cb.g - g0) / ms)) * w, 0, w, h, x - ax, y - ay) }); }
const ldPuff = (x, y) => ldOnce('puff', 44, 44, 22, 26, 7, 66, x, y);
class LdSoot {                                         // what his broom sweeps up: many small clouds that are one, for first all their edges are laid, and then all their insides. Those behind Lio lie behind him. hot: fire, and then the smoke of it; lines: how it goes over the stones
  constructor(balls, lines = [], hot = false) { Object.assign(this, { party: 'soot', over: true, balls, lines, hot, born: cb.g, until: cb.g + Math.max(...balls.map(b => b.late + b.lasts), ...lines.map(() => 620)) }); bdAdd(this); }
  callsOff() {}
  shows(ctx, before) {
    const t = cb.g - this.born, up = []; for (const b of this.balls) { const ms = t - b.late; if (ms < 0 || ms >= b.lasts || (b.y1 >= cb.hero.y) !== before) continue; const q = 1 - (1 - Math.min(1, ms / b.goes)) ** 2, k = ms / b.lasts; up.push([b.row, Math.floor(k * 7), Math.round(b.x0 + (b.x1 - b.x0) * q) - 18, Math.round(b.y0 + (b.y1 - b.y0) * q), Math.round(b.high * 4 * k * (1 - k)) + 23]); }
    up.sort((p, q) => p[3] - q[3]); const path = LD_PIC[this.hot ? 'boom' : 'soot']; for (const side of [0, 7]) for (const [row, i, x, y, z] of up) blit(ctx, path, (side + i) * 36, row * 36, 36, 36, x, y - z);
  }
  paint(ctx) {
    const t = cb.g - this.born; ctx.fillStyle = '#8c84c4'; this.lines.forEach(({ x, y, a0, r0, a1, r1, late = 0 }, n) => { const k0 = bdHeld((t - late - 150) / 330, 0, 1), k1 = bdHeld((t - late) / 170, 0, 1), many = Math.ceil(Math.max(Math.abs(r1 - r0), Math.abs(a1 - a0) * Math.PI / 180 * Math.max(r0, r1))); for (let i = Math.ceil(k0 * many); i < k1 * many; i++) { const k = i / many; if (hash01(n * 31 + Math.floor(i / 4)) < 0.3 + 0.5 * k0) continue; const [ux, uy] = bkToward(a0 + (a1 - a0) * k), r = r0 + (r1 - r0) * k; ctx.fillRect(Math.round(x + ux * r), Math.round(y + uy * r), 1, 1); } }); this.shows(ctx, false);
  }
  draw(ctx) { this.shows(ctx, true); }
}
// many of them, spread evenly from r0 to r1 and from one side to the other: at(how far out 0..1, how far across 0..1) says where one goes, and from where: [[degrees, px], [degrees, px], ms later]
function ldSpreads(x, y, n, r0, r1, at, { goes = 190, lasts = 400, high = 6, hot = false, lines = [] } = {}) {
  return new LdSoot(Array.from({ length: n }, (_, i) => { const k = (i + 0.5) / n, w = (i * 0.618 + 0.31) % 1, [[a, r], [b, q], late] = at(k, w, Math.sqrt(r0 * r0 + (r1 * r1 - r0 * r0) * k)), [ux, uy] = bkToward(a), [vx, vy] = bkToward(b); return { x0: x + vx * q, y0: y + vy * q, x1: x + ux * r, y1: y + uy * r, late, goes, lasts: lasts * (0.85 + 0.4 * hash01(i * 3 + n)), high: high * (0.6 + 0.8 * hash01(i * 7 + n)), row: (hash01(i * 5 + 1) < 0.62 ? 0 : hash01(i * 11) < 0.7 ? 2 : 4) + i % 2 }; }), lines, hot);
}
const ldThrust = (x, y, r, deg, half) => ldSpreads(x, y, Math.round(r / 5), 40, r - 11, (k, w, q) => { const a = deg + (2 * w - 1) * Math.max(0, half - Math.asin(Math.min(1, 11 / q)) * 57.3); return [[a, q], [deg + (a - deg) * 0.3, 24], 46 * k]; }, { lines: Array.from({ length: 7 }, (_, i) => { const a = deg + (i - 3) / 3.3 * half; return { x, y, a0: a, a1: a, r0: 30, r1: r - 3 - 9 * hash01(i + 3), late: 18 * (i % 3) }; }) });          // a poke: it comes off the twigs, and shoots out
const ldSwung = (x, y, r, deg, way) => ldSpreads(x, y, Math.round(r * 0.42), 26, r - 11, (k, w, q) => { const a = deg + way * (180 * w - 90) * (1 - 11 / q / 1.6); return [[a, q], [a - way * 34, q * 0.8], 150 * w]; }, { goes: 170, lasts: 380, lines: Array.from({ length: 9 }, (_, i) => ({ x, y, a0: deg - way * (88 - 9 * hash01(i)), a1: deg + way * (88 - 14 * hash01(i + 9)), r0: 26 + i * (r - 30) / 8.4, r1: 27 + i * (r - 30) / 8.4, late: 10 * (i % 3) })) });          // and here it goes round
const ldAllRound = (x, y, r) => { vgShakes(r > 60 ? 5 : 4, 240); return ldSpreads(x, y, Math.round(r * (0.36 + r / 900)), r * 0.2, r - 11, (k, w, q) => [[360 * w, q], [360 * w, q * 0.25], 40 * k], { goes: 220, lasts: 420, high: 9, lines: Array.from({ length: 16 }, (_, i) => ({ x, y, a0: i * 22.5 + 8, a1: i * 22.5 + 8, r0: 18, r1: r - 3 - 10 * hash01(i), late: 16 * (i % 2) })) }); };
function ldFwoomp(x, y) {                              // and that was a cake: a ball of fire, and crumbs
  const r = LD_CAKE.wide, g0 = cb.g; ldSpreads(x, y, 32, 0, r - 12, (k, w, q) => [[360 * w, q], [360 * w, q * 0.2], 70 * k], { goes: 210, lasts: 520, high: 13, hot: true });
  bdAdd({ party: 'crumbs', over: true, until: g0 + 700, draw: ctx => { const t = cb.g - g0; for (let i = 0; i < 18; i++) { const [ux, uy] = bkToward(i * 137.5), v = 0.05 + 0.075 * hash01(i + x), z = (0.13 + 0.09 * hash01(i + 5)) * t - 0.00036 * t * t, X = Math.round(x + ux * v * t), Y = Math.round(y + uy * v * t - Math.max(0, z)); if (z < 0 && t > 620) continue; ctx.fillStyle = ['#2c1a1b', '#482a22', '#6a402c', '#ec6822'][i % 4]; ctx.fillRect(X, Y, i % 3 ? 2 : 3, i % 3 === 1 ? 1 : 2); } } });
}
class LdGuest {                                        // one of them. It has its back to Lio and goes; whoever gets to it before it is out of the picture has asked, and it stays
  constructor(who, x, y, way, does) { Object.assign(this, { party: 'guest', who, x: Math.round(x), y: Math.round(y), way, does, since: cb.g, stays: false, told: false, cheers: false }); bdAdd(this); }
  sortY() { return this.y; }
  leaves() { return this.does === 'stands' || this.does === 'goes'; }
  now(what) { this.does = what; this.since = cb.g; }
  callsOff() { if (this.leaves()) this.until = cb.g; }
  time() { return Math.max(0, this.way === 1 ? this.x - CB.L + 10 : this.way === 2 ? CB.R + 10 - this.x : 314 - this.y) / LD_GUEST.fast + (this.does === 'stands' ? LD_GUEST.waits - cb.g + this.since : 0); }                 // ms: till it is gone
  update(step) {
    const ms = cb.g - this.since, h = cb.hero, Q = LD_GUEST, [ux, uy] = LD_LEAVE[this.way], goes = v => { this.x += ux * v * step; this.y += uy * v * step; };
    switch (this.does) {
      case 'slips': goes(0.046); if (ms > 900) this.until = cb.g; break;                                                   // from its place at the table, along the houses, into the dark
      case 'stands': case 'goes':
        if (this.does === 'stands') { if (ms >= Q.waits) this.now('goes'); } else goes(Q.fast);
        if (!h.held && lcFar(h.x, h.y, this.x, this.y) <= Q.near) this.asked(h); else if (this.x < CB.L - 10 || this.x > CB.R + 10 || this.y > 314) { this.until = cb.g; cbLog('And one more is gone'); } break;
      case 'turns': if (!this.told && ms >= Q.says) { this.told = true; ldSays(this.x, this.y - 56, LD_THEY_SAY[this.who], 900, true); } if (ms >= Q.flies) { this.now('flies'); ldFlies(this); } break;
      case 'flies': if (ms >= Q.flight) { this.x = LD_CHAIRS[this.who]; this.y = LD_SEAT; this.now('sits'); const K = ldOf(); K.there.push(this.who); K.lit[this.who] = true; } break;
    }
  }
  asked(h) {
    const K = ldOf(), e = ldIt(); this.stays = true; this.x = Math.round(this.x); this.y = Math.round(this.y); this.now('turns'); const dx = h.x - this.x, dy = h.y - this.y; this.way = Math.abs(dx) > Math.abs(dy) ? dx < 0 ? 1 : 2 : 0;          // (never its back)
    K.asked++; ldLoses(e, LD_STAYS); vgShakes(2, 160); cbLog('You have asked. Somebody stays');
  }
  ring(ctx) { const ms = cb.g - this.since; if (this.leaves() || this.does === 'turns' && ms < 420) blit(ctx, LD_PIC.step, (this.leaves() ? 1 + Math.floor(cb.g / 260) % 2 : ms < 120 ? 3 : 4) * 36, 0, 36, 22, Math.round(this.x) - 18, Math.round(this.y) - 11); }
  draw(ctx) {
    const t = cb.g, ms = t - this.since, x = Math.round(this.x) - 32, y = Math.round(this.y) - 46, does = this.does; if (does === 'flies') return; if (does !== 'sits') groundShadow(ctx, this.x, this.y);
    const cut = does === 'sits' ? 40 : 56, h = does === 'turns' ? 7 * bdHeld(Math.floor(ms * 8 / LD_GUEST.rises), 0, 8) : this.stays ? 56 : 0, col = does === 'goes' ? 1 + Math.floor(ms / 98) % 8 : does === 'slips' ? 1 + Math.floor(ms / 100) % 8 : 0, p = glPad('ld-guest', 64, 56);           // so many rows of it have their colours back; and behind the table its feet aren't seen
    const part = (path, c, row, from, n, up = 0) => { if (n > 0) blit(p, path, c * 64, row * 56 + from, 64, n, 0, from + up); };
    if (does === 'sits' && h) part(LD_FRIENDS[this.who], (Math.floor(t / 140) + this.who * 3) % 10, 0, 0, cut, this.cheers ? -Math.abs(Math.round(3 * Math.sin(t / 130 + this.who * 1.3))) : 0);
    else { part(LD_PIC.shade, col, this.who * 4 + this.way, 0, Math.min(cut, 56 - h)); part(LD_FRIENDS[this.who], Math.floor(t / 140) % 10, this.way, 56 - h, h); }
    if (does === 'slips') bkFades(p, 64, ms / 900); if (does === 'sits' && h && ms < 83) { p.globalCompositeOperation = 'source-atop'; p.fillStyle = '#fff5cc'; p.fillRect(0, 0, 64, 56); p.globalCompositeOperation = 'source-over'; } ctx.drawImage(p.canvas, 0, 0, 64, 56, x, y, 64, 56);
  }
}
function ldFlies(g) {                                  // a light, on its way to its candle
  const g0 = cb.g, x0 = g.x, y0 = g.y - 18, x1 = LD_CHAIRS[g.who], y1 = LD_SEAT - 14, tone = LD_LIGHTS[g.who]; bdAdd({ party: 'light', over: true, until: g0 + LD_GUEST.flight + 160, draw: ctx => {
    for (let i = 5; i >= 0; i--) { const k = bdHeld((cb.g - g0 - i * 34) / 440, 0, 1), x = Math.round(x0 + (x1 - x0) * k), y = Math.round(y0 + (y1 - y0) * k - 136 * k * (1 - k)); ctx.fillStyle = tone; if (i) { ctx.fillRect(x, y, i < 4 ? 2 : 1, i < 4 ? 2 : 1); continue; } ctx.fillRect(x - 2, y, 5, 1); ctx.fillRect(x, y - 2, 1, 5); ctx.fillStyle = '#fffae2'; ctx.fillRect(x - 1, y - 1, 3, 3); }
  } });
}
class LdBlot {                                         // what he says to himself comes down on Lio, and lies in the way. One gets stuck in it (ldLives); who dashes through it, or strikes it, breaks it. late: ms till it is there; falls: it falls from the sky, or it runs out by itself
  constructor(x, y, row, late, falls = false) {
    Object.assign(this, { party: 'blot', ground: true, x: Math.round(x), y: Math.round(y), row, born: cb.g + late, late, falls, broke: null, mark: null }); bdAdd(this); if (!falls) return; this.mark = ldMark(Object.assign(avDisc(this.x, this.y, LD_WORD.r), { word: true }));
    bdAdd({ party: 'drop', over: true, until: Infinity, drawList: false, draw: ctx => { const k = 1 - (this.born - cb.g) / LD_WORD.falls; if (k > 0 && k < 1 && this.broke === null) blit(ctx, LD_PIC.drop, Math.floor(cb.g / 70) % 3 * 24, 0, 24, 44, this.x - 12, Math.round(this.y - 40 - 210 * (1 - k * k))); }, update() {}, blot: this });
  }
  holds(x, y) { return this.broke === null && cb.g - this.born > 2 * LD_STEP && Math.hypot((x - this.x) / LD_INK[0], (y - this.y) / LD_INK[1]) < 1; }
  near(x, y) { const q = Math.hypot((x - this.x) / LD_INK[0], (y - this.y) / LD_INK[1]); return q <= 1 ? { x, y } : { x: this.x + (x - this.x) / q, y: this.y + (y - this.y) / q }; }                 // where a blow meets it (cbAtObj)
  update() { const m = this.mark; if (!m || this.broke !== null) return; m.fill = bdHeld(1 - (this.born - cb.g) / this.late, 0, 1); if (cb.g >= this.born) { m.landed = cb.g; this.mark = null; vgShakes(3, 160); ldHarms('word', (x, y) => m.holds(Math.round(x), Math.round(y)), this.x, this.y); } }
  aims() { const h = cb.hero, q = this.near(h.x, h.y); return this.broke === null && cb.g >= this.born && Math.hypot(q.x - h.x, q.y - h.y) < 14 && ldAll('guest').some(g => g.leaves()); }                   // it is in his way
  struck() { if (cb.g >= this.born) this.callsOff(); }
  callsOff() { if (this.mark) this.mark.off = true; if (this.broke === null) { this.broke = cb.g; this.until = cb.g < this.born ? cb.g : cb.g + 4 * LD_STEP; } }
  paint(ctx) { const ms = cb.g - (this.broke ?? this.born); if (this.falls && cb.g < this.born) { const k = 1 - (this.born - cb.g) / LD_WORD.falls; if (k > 0) groundShadow(ctx, this.x, this.y, 4 + 9 * k, 1.6 + 3.4 * k); return; } if (ms >= 0) blit(ctx, LD_PIC.ink, (this.broke !== null ? 7 + Math.min(3, Math.floor(ms / LD_STEP)) : ms < 3 * LD_STEP ? Math.floor(ms / LD_STEP) : 3 + Math.floor(ms / 170) % 4) * 112, this.row * 68, 112, 68, this.x - 56, this.y - 34); }
}
class LdCake {                                         // it flies, turning over; it lies there, and its candle burns down; FWOOMP. Unless somebody eats it
  constructor(x0, y0, [x, y]) { Object.assign(this, { party: 'cake', x, y, from: [x0 - x, y0 - y], born: cb.g, by: 0, eaten: null }); this.mark = ldMark(Object.assign(avDisc(x, y, LD_CAKE.wide), { cake: this })); bdAdd(this); }
  sortY() { return this.y; }
  lies() { return cb.g - this.born - LD_CAKE.flies; }
  callsOff() { if (this.eaten === null) { this.until = cb.g; this.mark.off = true; ldPuff(this.x, this.y - 4); } }                                       // (she burns out)
  update(step) {
    const h = cb.hero, Q = LD_CAKE, ms = this.lies(); if (this.eaten !== null || ms < 0) return; this.mark.fill = bdHeld(ms / Q.burns, 0, 1);
    if (!h.held && lcFar(h.x, h.y, this.x, this.y) <= Q.near) { this.by += step; if (this.by >= Q.eats) { this.eaten = cb.g; this.until = cb.g + 13 * 130; this.mark.off = true; ldIsEaten(this); return; } } else this.by = 0;
    if (ms >= Q.burns) { this.until = cb.g; this.mark.landed = cb.g; ldFwoomp(this.x, this.y); vgShakes(4, 260); ldHarms('cake', (x, y) => this.mark.holds(Math.round(x), Math.round(y)), this.x, this.y); }
  }
  draw(ctx) {
    const t = cb.g - this.born, Q = LD_CAKE, ms = t - Q.flies, shows = (f, dx, dy) => blit(ctx, LD_PIC.cake, f * 28, 0, 28, 40, this.x + Math.round(dx) - 14, this.y + Math.round(dy) - 27);
    if (this.eaten !== null) { groundShadow(ctx, this.x, this.y, 8.5, 3); shows(14 + Math.min(2, Math.floor((cb.g - this.eaten) / 130)), 0, 0); return; }
    if (ms < 0) { const k = bdHeld(t / Q.flies, 0, 1); groundShadow(ctx, this.x + this.from[0] * (1 - k), this.y, 8.5, 3); shows(Math.floor(t / LD_STEP) % 4, this.from[0] * (1 - k), this.from[1] * (1 - k) - 6 * k - Q.high * 4 * k * (1 - k)); return; }
    groundShadow(ctx, this.x, this.y, 8.5, 3); shows(4 + Math.min(4, Math.floor(ms * 5 / Q.burns)) * 2 + Math.floor(ms / 110) % 2, 0, ms < 60 ? -2 : 0);
  }
}
class LdLook {                                         // what the windows see. It comes after him; if he stays in it, it has seen him
  constructor(x, y, late, ends) { Object.assign(this, { party: 'look', ground: true, x, y, since: cb.g + late, does: 'opens', had: 0, ends }); bdAdd(this); }
  holds(x, y) { return lcFar(x, y, this.x, this.y) <= LD_LOOK.wide; }
  over(l) { const [w, d] = LD_LOOK.lids, u = Math.abs(this.x - l.x) / 2, v = Math.abs(this.y - l.y) / 2; return u >= w ? 0 : Math.max(0, d * (1 - (u / w) ** 1.75) - v) * 2; }                             // so far one eye reaches into another (their lids: art, look())
  now(what) { this.does = what; this.since = cb.g; }
  callsOff() { if (this.mark?.landed === null) this.mark.off = true; if (this.does !== 'shuts') { this.now('shuts'); this.ends = 0; } }
  stares() { this.x = Math.round(this.x); this.y = Math.round(this.y); this.now('stares'); const { x, y } = this, [w, d] = LD_LOOK.lids, lid = (px, py) => { const u = Math.abs(px - x) / w; return u >= 1 ? 9 : Math.abs(py - y) / d / (1 - u ** 1.75); }; this.mark = ldMark(avMark([x - w, y - d, x + w, y + d], (px, py) => lid(px, py) <= 1, (px, py, k) => lcFar(px, py, x, y) <= 78 * k)); }
  update(step) {
    const ms = cb.g - this.since, h = cb.hero, Q = LD_LOOK; if (ms < 0) return;
    switch (this.does) {
      case 'opens': if (ms >= 2 * LD_STEP) this.now('looks'); break;
      case 'looks': {
        const all = ldAll('look'), far = (l, i) => lcFar(l.x, l.y, h.x, h.y) + i * 1e-3, mine = far(this, all.indexOf(this)), first = all.filter((l, i) => l !== this && l.does !== 'shuts' && far(l, i) < mine); kgGoes(this, [h.x, h.y], Q.fast * step);
        for (const l of first) { const gap = this.over(l); if (gap > 0) { const [ux, uy] = bdUnit(this.x - l.x || 0.01, (this.y - l.y) / BK_FLAT), px = Math.min(gap, 2.2 * Q.fast * step); this.x += ux * px; this.y += uy * px * BK_FLAT; } } this.x = bdHeld(this.x, CB.L + 24, CB.R - 24); this.y = bdHeld(this.y, 104, 288);                    // one has him, and the others wait round it: no eye lies on another
        this.had = this.holds(h.x, h.y) && !h.held ? this.had + step : Math.max(0, this.had - 1.6 * step); if (cb.g >= this.ends) this.now('shuts'); else if (this.had >= Q.sees) this.stares(); break;
      }
      case 'stares': this.mark.fill = bdHeld(ms / Q.stares, 0, 1); if (ms >= Q.stares) { this.mark.landed = cb.g; this.had = 0; vgShakes(3, 140); ldGlares(this.x, this.y); ldHarms('look', (x, y) => this.mark.holds(Math.round(x), Math.round(y)), this.x, this.y); this.now('sees'); } break;
      case 'sees': if (ms >= 240) this.now('shuts'); break;
      case 'shuts': if (ms >= 2 * LD_STEP && cb.g >= this.ends) this.until = cb.g; else if (ms >= Q.again) { [this.x, this.y] = ldRound(104, Math.random() * 360); this.had = 0; this.now('opens'); } break;                  // then it blinks
    }
  }
  paint(ctx) {
    const ms = cb.g - this.since; if (ms < 0 || this.does === 'shuts' && ms >= 2 * LD_STEP) return; const f = this.does === 'opens' ? bdHeld(Math.floor(ms / LD_STEP), 0, 1) : this.does === 'looks' ? 2 + bdHeld(Math.floor(this.had * 3 / LD_LOOK.sees), 0, 2) : this.does === 'sees' || this.does === 'stares' ? 5 + Math.floor(ms / 110) % 2 : Math.max(0, 1 - Math.floor(ms / LD_STEP));
    blit(ctx, LD_PIC.look, f * 136, 0, 136, 88, Math.round(this.x) - 68, Math.round(this.y) - 44);
  }
}
function ldGlares(x, y) {                              // and that is what a look does: it burns, from the middle out
  const g0 = cb.g; bdAdd({ party: 'glare', over: true, until: g0 + 330, draw: ctx => { const k = (cb.g - g0) / 330; for (let i = 0; i < 26; i++) { const [ux, uy] = uv(i * 360 / 26 + 5), far = 1 / ((Math.abs(ux)) ** 1.2 + Math.abs(uy) ** 1.2) ** (1 / 1.2), r0 = far * bdHeld(k * 1.5 - 0.35, 0, 1), r1 = far * bdHeld(0.3 + k * 1.6 - 0.25 * hash01(i), 0, 0.98); for (let r = r0; r < r1; r += 0.02) { ctx.fillStyle = r > r1 - 0.12 ? '#c8d8ff' : '#ffffff'; ctx.fillRect(Math.round(x + ux * 66 * r), Math.round(y + uy * 37 * r), hash01(i + 40) < 0.4 ? 2 : 1, 1); } } } });
}
const ldRound = (px, deg) => { const [ux, uy] = bkToward(deg), h = cb.hero; return [Math.round(bdHeld(h.x + ux * px, CB.L + 40, CB.R - 40)), Math.round(bdHeld(h.y + uy * px, 118, 282))]; };          // round Lio, not on him
function ldStay(on = null) {                           // where Lio stands: it closes while he does. Or it is under somebody else, and calls him
  const o = { party: 'stay', ground: true, x: 0, y: 0, stood: 0, done: null, full: () => o.stood >= LD_STAY.long, callsOff: () => { if (o.done === null) o.until = cb.g; }, holdsOn: () => { o.done = cb.g; o.until = cb.g + 420; } };
  o.update = step => { const h = cb.hero, w = on ?? h; o.x = Math.round(w.x); o.y = Math.round(w.y); if (on || o.done !== null) return; o.stood = !h.moving && !h.slide && !(h.knock && cb.g < h.knock.until) && !ssAloft(h) && cb.g - h.hurtAt > 300 && cb.g - cb.lastStep > 200 ? Math.min(LD_STAY.long, o.stood + step) : Math.max(0, o.stood - LD_STAY.falls * step); };
  o.paint = ctx => blit(ctx, LD_PIC.step, (on ? 1 + Math.floor(cb.g / 260) % 2 : o.done !== null ? 4 : o.stood < 90 ? 0 : o.full() ? 3 : o.stood < LD_STAY.long * 0.55 ? 1 : 2) * 36, 0, 36, 22, o.x - 18, o.y - 11); o.update(0); return bdAdd(o);
}
function ldHug(x, y) {                                 // somebody stays. It is his left side that one sees, and Lio stands to the left of him
  const g0 = cb.g; return bdAdd({ party: 'hug', x, y, sortY: () => cb.hero.y + 0.2, draw: ctx => { const ms = cb.g - g0, f = ms < 220 ? Math.floor(ms / 110) : ms < 2200 ? Math.min(7, 2 + Math.floor((ms - 220) / 330)) : 8 + Math.floor((ms - 2200) / 260) % 4; blit(ctx, LD_PIC.hug, f * 48, 0, 48, 52, x - 24, y - 44); } });
}
function ldBoy(x, y) {                                 // and there he is: sixteen, and it is only a cake
  const g0 = cb.g; bdAdd({ party: 'boy', x, y, draw: ctx => { const ms = cb.g - g0, shakes = ms < 26 * 150; groundShadow(ctx, x, y); blit(ctx, LD_BOY, (shakes ? Math.floor(ms / 150) : Math.floor((ms - 26 * 150) / 167) % 16) * 64, shakes ? 56 : 0, 64, 56, x - 32, y - 46); } });
}

// ---- how it goes on
function ldStart(e, A) {
  const K = ldOf(), h = cb.hero, a = e.act = { kind: 'party', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true }; if (!K.on) { ldBegins(e, a); return; } if (e.hp <= K.leavesAt && K.moves >= 2) { ldTheyLeave(e, a); return; }
  const far = lcFar(h.x, h.y, e.x, e.y), turns = LD_TURNS[K.there.length ? K.size ? 2 : 1 : 0], runs = far > LD_AFAR && cb.g - K.ranAt > LD_AGAIN, id = a.id = runs ? 'go' : turns[K.turn % turns.length]; a.A = ldMove(id);           // he is leaving, surely
  if (!runs) K.turn++; if (far > ldNear(id)) ldEnter(e, a, 'walks'); else ldGoesOn(e, a);
}
function ldEnter(e, a, st) { ldOf().seen = ldOf().side; a.st = st; a.g0 = cb.g; a.did = false; e.since = cb.g; e.outside = LD_SCENES.includes(st); e.away = st === 'end_hugs'; }
function ldInto(e, st) { const a = ldAct(e) ?? (e.act = { kind: 'party', A: ldMove('jab'), g0: cb.g, hit: Infinity, x: e.x, y: e.y, struck: true }); a.end = Infinity; a.rest = undefined; a.mark = null; ldEnter(e, a, st); }          // whatever he was about to do
function ldRests(e, a, ms = BOSSES[e.boss].rest[ldOf().size ? 1 : 0]) { if (a.mark && a.mark.landed === null) a.mark.off = true; e.outside = false; e.gbLift = 0; a.end = cb.g; a.rest = ms; }
function ldBreaksOff() {                               // what he was about to do is off
  const K = ldOf(), e = ldIt(); for (const m of K.marks) if (!m.cake && m.landed === null) m.off = true; if (K.looks !== null && K.shut === null) K.shut = cb.g; for (const l of ldAll('look')) l.callsOff(); K.stay?.callsOff(); K.stay = null; K.wordAt = K.stareAt = Infinity; if (e) e.gbLift = 0;
}
function ldClears() { ldBreaksOff(); for (const kind of ['cake', 'blot', 'guest']) for (const o of ldAll(kind)) o.callsOff(); }
function ldBegins(e, a) {                              // the square of Wickhaven, as he dreams it: the houses look, and the statue is too big. (There are no broken columns)
  const K = ldOf(); K.on = true; K.leavesAt = Math.round(e.max * (1 - LD_ROUND)); [e.x, e.y] = [120, 150]; e.aim = 270; ssTurned(e); PILLARS.length = 0; for (const [x, y, w, h] of LD_HOUSES) PILLARS.push(Object.assign([x, y + h, w, h], { hall: true }));
  bdAdd({ party: 'air', ground: true, update: step => ldLives(e, step) }); bdAdd({ party: 'table', sortY: () => LD_TABLE[1], draw: ldTable }); LD_FRIENDS.forEach((_, i) => new LdGuest(i, LD_CHAIRS[i], LD_SEAT, 0, 'sits')); ldEnter(e, a, 'waits');
}
function ldLives(e, step) {                            // whatever he does
  const K = ldOf(), h = cb.hero, t = cb.g; K.marks = K.marks.filter(m => !m.off && (m.landed === null || t - m.landed < 60)); if (K.shut !== null && t - K.shut > 4 * LD_STEP) K.looks = K.shut = null; if (!e.dead && !e.scripted) ldHad(e, null);
  if (K.left !== null) { const i = Math.floor((t - K.left) / LD_STATUE); if (i > K.trod && (i === 4 || i === 7)) vgShakes(i === 4 ? 5 : 7, 340); K.trod = i; if (ldBright(...LD_PLINTH)) K.left = null; }                       // his foot comes down
  const on = !h.held && ldAll('blot').find(b => b.holds(h.x, h.y)); if (on) { if (cb.g - cb.lastStep < 260) on.callsOff(); else if (K.at && h.moving && !h.slide) cbClampMove(h, h.x - (h.x - K.at[0]) * LD_STICKS, h.y - (h.y - K.at[1]) * LD_STICKS, (x, y) => blocked(x, y, 4)); } K.at = [h.x, h.y]; for (const o of ldAll('drop')) if (cb.g >= o.blot.born || o.blot.broke !== null) o.until = cb.g; if (cb.g >= K.wordAt) ldWords(e); void step;
}
function ldGoesOn(e, a) {
  const K = ldOf(), id = a.id; K.moves++; [e.x, e.y] = [Math.round(e.x), Math.round(e.y)]; ldSees(e);
  if (id === 'jab') { K.jab = 0; ldJabs(e, a, 'jab_up'); }
  else if (id === 'second') { K.side = K.sided++ % 2; K.swept = 0; ldEnter(e, a, 'second_up'); ldHalves(e, a, 0); }
  else if (id === 'cake') { K.tossed = 0; K.had = []; ldEnter(e, a, 'toss_up'); ldHeSays(e, ldFirst('cake') ? 'HAVE SOME CAKE.' : K.size ? "IT'S SUPPOSED TO LOOK LIKE THAT." : "IT'S FINE.", 700); }
  else if (id === 'go') { K.ranAt = cb.g; K.leapt = 0; ldDrops(e); ldEnter(e, a, 'go_up'); ldHeSays(e, "DON'T GO!", 600); K.stay = ldStay(); }
  else { ldDrops(e); ldEnter(e, a, 'hides'); ldHeSays(e, ldFirst('look') ? "DON'T LOOK." : "DON'T LOOK AT ME.", 900); }
}
function ldDrops(e) { const [ux, uy] = bkToward((e.view ?? 2) * 45 + 90), k = ldTall(); for (const s of [-1, 1]) ldPuff(e.x + ux * s * 15 * k, e.y + uy * s * 15 * k + (s > 0 ? -8 : -34) * k); }                                       // broom and cake: they are nothing but soot
function ldJabs(e, a, how) {                           // Okay, Okay, Okay: with each of them he comes a step nearer
  const K = ldOf(); ldSees(e); a.from = [e.x, e.y]; a.goal = [e.x, e.y]; if (K.jab > 0) { ssTurned(e); const [ux, uy] = bkToward(e.aim); a.goal = avKept(LD_ROOM, e.x + ux * LD_JAB.step, e.y + uy * LD_JAB.step); }                          // (these are too quick to turn first)
  ldEnter(e, a, how); a.mark = ldMark(kgFan(...a.goal, ldBig(LD_JAB.r), e.aim, LD_JAB.half)); ldHeSays(e, ["IT'S FINE.", 'OKAY.', 'OKAY.', 'OKAY?', 'OKAY!'][K.jab], 260);
}
const ldBig = q => q[ldOf().size ? 1 : 0];                                                                                 // as he is now
function ldBeats(e, a) { const K = ldOf(); a.mark = ldMark(avDisc(e.x, e.y, ldBig(LD_BEAT)[K.beaten])); a.shown = cb.g; ldHeSays(e, ["IT'S", 'NOT', 'OKAY!'][K.beaten], 420); }                                        // and then he comes down on the stones, boots, broom and all, and again, and again
const ldHalf = (e, which) => e.aim + ((ldOf().side === 0) === (which === 0) ? 90 : -90);                                    // to the middle of it: first the one he thinks of, then the other
const ldInHalf = (e, which, x, y) => { const [ux, uy] = uv(ldHalf(e, which)); return (x - e.x) * ux + (y - e.y) / BK_FLAT * uy > 0; };
function ldHalves(e, a, which) { ssTurned(e); a.mark = ldMark(kgFan(e.x, e.y, ldBig(LD_SWEEP), ldHalf(e, which), 90)); }
function ldTosses(e) {                                 // the first a step from where Lio is going: he is in its ring, and it isn't in his mouth. The others round it, each beside the rings of all the others
  const K = ldOf(), h = cb.hero, first = K.tossed === 0, at = first ? bdAhead(h, 400) : K.had[0], [a, b] = first ? [18, 24] : [LD_CAKE.apart, 150]; let best = at, most = -Infinity; for (let i = 0; i < 240; i++) {
    const [ux, uy] = bkToward(Math.random() * 360), r = a + Math.random() * (b - a), p = [at[0] + ux * r, at[1] + uy * r], q = avKept(LD_LAND, ...p), good = -2 * Math.hypot(p[0] - q[0], p[1] - q[1]) - 3 * Math.max(0, 40 - lcFar(...q, e.x, e.y)) - K.had.reduce((s, o) => s + 4 * Math.max(0, LD_CAKE.apart - lcFar(...q, ...o)), 0) - (first ? 6 * Math.max(0, 17 - lcFar(...q, h.x, h.y)) : 0.2 * lcFar(...q, h.x, h.y));
    if (good > most) { most = good; best = q; }
  }
  best = best.map(Math.round); K.had.push(best); K.tossed++; const [ux, uy] = bkToward((e.view ?? 2) * 45); new LdCake(e.x + ux * 14, e.y + uy * 14 - 44 * ldTall(), best);
}
function ldIsEaten(cake) {                             // nobody has ever done that
  const K = ldOf(), e = ldIt(), st = ldAct(e)?.st ?? 'rest'; cb.nums.push({ v: LD_CAKE.heals, x: cake.x, y: cake.y - 34, g0: cb.g, el: 'venom' }); if (!ldHere(e) || !['rest', 'walks', 'jab_up', 'again_up', 'second_up', 'or', 'other_up', 'toss_up', 'tosses', 'empty', 'amazed'].includes(st)) { ldLioSays("IT'S RUSTIC.", 500); cbLog("Lio eats the cake. It's rustic"); return; }
  ldBreaksOff(); ldInto(e, 'amazed'); ldHeSays(e, ldFirst('ate') ? 'YOU ATE IT?' : 'AGAIN?', 900); cbLog('Lio eats the cake, and he forgets whatever he was about to do');
}
function ldLeaps(e, a, far) {                          // whom he can't stop he leaps after, and after that again; and where nobody is he falls over his own scarf
  const K = ldOf(), h = cb.hero, L = ldBig(LD_LEAPS); K.trips = far > L; K.leapt++; if (K.trips) { K.stay?.callsOff(); K.stay = null; } const dx = h.x - e.x, dy = (h.y - e.y) / BK_FLAT, d = Math.hypot(dx, dy) || 1, k = Math.min(1, (K.trips ? 20 : L) / d), [x0, y0, x1, y1] = LD_ROOM;
  a.goal = avKept([x0 - 8, y0 - 6, x1 + 8, y1 + 8], e.x + dx * k, e.y + dy * k * BK_FLAT).map(Math.round); e.aim = bkSees(e, h.x, h.y); ldEnter(e, a, 'leap_up'); a.mark = K.trips ? null : ldMark(avDisc(...a.goal, ldBig(LD_FALLS))); if (!K.trips) ldHeSays(e, ['WAIT!', 'PLEASE!', "DON'T LEAVE!"][Math.min(2, K.leapt - 1)], 500);
}

// ---- They'll Leave
const ldStreet = (way, k) => way === 1 ? [CB.L - 10 + LD_GUEST.way[1], 112 + 150 * k] : way === 2 ? [CB.R + 10 - LD_GUEST.way[2], 112 + 150 * k] : [-60 + 360 * k, 314 - LD_GUEST.way[0]];                                       // where one stands who goes that way
function ldTheyLeave(e, a) {
  const K = ldOf(), h = cb.hero, r = Math.min(K.rounds, 2), missing = [0, 1, 2, 3, 4].filter(i => !K.there.includes(i)), n = Math.min(missing.length, r + 1), to = [], lie = []; ldClears(); K.asked = K.moves = 0; a.A = ldMove('leave'); a.id = 'leave'; ldEnter(e, a, 'leave_up');
  ldHeSays(e, ["THEY'LL LEAVE.", 'EVEN HE LEFT.', 'EVERYONE LEAVES.'][r], 900); cbLog(['One of them leaves: go after them', 'Two of them leave, and even the statue does', 'Whoever is still missing leaves'][r]); if (K.rounds >= 1 && K.left === null) { K.left = cb.g; K.trod = 0; } K.rounds++;
  const ways = [1, 2, 0].sort((p, q) => Math.hypot(ldStreet(q, 0.5)[0] - h.x, ldStreet(q, 0.5)[1] - h.y) - Math.hypot(ldStreet(p, 0.5)[0] - h.x, ldStreet(p, 0.5)[1] - h.y));                                                   // the streets, the one furthest from Lio first
  for (let i = 0; i < n; i++) {
    let best = null, most = -Infinity; for (let j = 0; j < 9; j++) { const p = ldStreet(ways[i], j / 8), good = Math.min(lcFar(...p, h.x, h.y), 150) - 2 * Math.max(0, 80 - lcFar(...p, e.x, e.y)) - to.reduce((s, q) => s + Math.max(0, 120 - lcFar(...p, ...q)), 0); if (good > most) { most = good; best = p; } }
    to.push(best); new LdGuest(missing[i], ...best, ways[i], 'stands'); ldPuff(best[0], best[1] - 8);
  }
  to.forEach(([x, y], i) => { const [ux, uy] = LD_LEAVE[ways[i]]; for (const p of [[h.x + (x - h.x) * 0.55, h.y + (y - h.y) * 0.55], [x + ux * 48, y + uy * 40]]) if (lie.length < 5 && lcFar(...p, h.x, h.y) > 52 && lcFar(...p, e.x, e.y) > 60 && lie.every(q => Math.abs(q[0] - p[0]) > 80 || Math.abs(q[1] - p[1]) > 50)) { new LdBlot(...p, (lie.length + K.rounds) % 5, 260 + lie.length * 160); lie.push(p); } }); K.wordAt = cb.g + LD_WORD.first; K.worded = 0;             // and what he says to himself lies in between, and behind them
}
function ldWords(e) {                                  // and more of it comes down, on Lio's way, for as long as somebody is still leaving
  const K = ldOf(), h = cb.hero, go = ldAll('guest').filter(g => g.leaves()); K.wordAt = go.length ? cb.g + LD_WORD.each : Infinity; if (!go.length || h.held) return;
  const near = go.sort((p, q) => lcFar(p.x, p.y, h.x, h.y) - lcFar(q.x, q.y, h.x, h.y))[0], d = lcFar(near.x, near.y, h.x, h.y); for (let j = 0; j < LD_WORD.many[Math.min(2, K.rounds - 1)]; j++) {
  const lie = ldAll('blot').filter(b => b.broke === null), q = 138 / d; if (j && q > 0.75) break; if (lie.length >= LD_WORD.most) lie[0].callsOff(); const at = j ? [h.x + (near.x - h.x) * q, h.y + (near.y - h.y) * q] : bdAhead(h, 130); let best = null, most = -Infinity;             // (at his heels: whoever runs on is out of it. The second one further on, on the way to whoever is nearest)
  for (let i = 0; i < 24; i++) { const [ux, uy] = bkToward(Math.random() * 360), r = (j ? 30 : 12) * Math.random(), p = avKept([CB.L + 34, 104, CB.R - 34, 290], at[0] + ux * r, at[1] + uy * r), good = -go.reduce((s, g) => s + 3 * Math.max(0, LD_WORD.r + 20 - lcFar(...p, g.x, g.y)), 0) - lie.reduce((s, b) => s + Math.max(0, 70 - lcFar(...p, b.x, b.y)), 0) - 0.4 * r; if (good > most) { most = good; best = p; } }
  new LdBlot(...best, (K.worded++ * 2 + K.rounds) % 5, LD_WORD.warns, true);
  }
}

function ldAllGone(e, a) {                             // or they sit there
  const K = ldOf(), next = st => ldEnter(e, a, st); for (const b of ldAll('blot')) b.callsOff(); K.turn = 0; if (!K.asked) { e.hp = Math.min(e.max, e.hp + Math.round(e.max * LD_LEFT)); vgShakes(4, 400); next(K.size === 1 ? 'grows' : 'swells'); ldHeSays(e, 'SEE?', 900); cbLog('Nobody was asked. He grows'); }
  else if (K.there.length >= 5) { ldEnds(e); return; } else if (!K.size && K.there.length >= 2) { next('shrinks'); cbLog('Two of them are there: he shrinks'); } else { next('reels'); ldHeSays(e, 'BUT... WHY?', 900); } K.leavesAt = Math.max(ldLeast(e), e.hp - Math.round(e.max * LD_ROUND));
}

// ---- one step of a move; at its end he rests (gbStep)
function ldStepOn(e, step) {
  const a = e.act, K = ldOf(), h = cb.hero, ms = cb.g - a.g0, all = ldFor(a.st), over = ms >= all, k = bdHeld(ms / all, 0, 1), next = st => ldEnter(e, a, st), once = (at, fn) => { if (!a.did && ms >= at) { a.did = true; fn(); } }, holds = (x, y) => a.mark.holds(Math.round(x), Math.round(y)), goes = (x, y) => { [e.x, e.y] = avKept(LD_ROOM, x, y); };
  switch (a.st) {
    case 'waits': if (over) next('alone'); break;
    case 'alone':                                      // one after another
      for (const g of ldAll('guest')) if (g.does === 'sits' && ms > 120 + [2, 0, 4, 1, 3].indexOf(g.who) * 330) { g.way = g.who < 2 || g.who === 2 && Math.random() < 0.5 ? 1 : 2; g.now('slips'); K.lit[g.who] = false; } if (over) { next('turns'); ldHeSays(e, "THEY'LL LEAVE.", 400); cbLog('"They\'ll leave."'); } break;
    case 'turns': bkLooks(e); once(1200, () => ldHeSays(e, 'EVERYONE LEAVES.', 500)); if (over) { next('answers'); ldLioSays("THEN I'LL ASK THEM TO STAY.", 1000); cbLog('"Then I\'ll ask them to stay."'); } break;
    case 'answers': bkLooks(e); if (over) ldRests(e, a, 300); break;
    case 'walks': { bkLooks(e); const at = [e.x, e.y], [ux, uy] = bdUnit(h.x - e.x, h.y - e.y), v = LD_WALKS[K.size] * step; goes(e.x + ux * v, e.y + uy * v); if (over || lcFar(h.x, h.y, e.x, e.y) <= ldNear(a.id) || Math.hypot(e.x - at[0], e.y - at[1]) < 0.01) ldGoesOn(e, a); break; }
    case 'jab_up': case 'again_up': a.mark.fill = k; if (a.st === 'again_up') { const q = bdHeld(ms / 166, 0, 1); e.x = a.from[0] + (a.goal[0] - a.from[0]) * q; e.y = a.from[1] + (a.goal[1] - a.from[1]) * q; } if (over) next('jabs'); break;
    case 'jabs': once(LD_STEP, () => { a.mark.landed = cb.g; ldThrust(e.x, e.y, ldBig(LD_JAB.r), e.aim, LD_JAB.half); vgShakes(2, 90); ldHarms('jab', holds, e.x, e.y); }); if (ms >= 3 * LD_STEP) { if (++K.jab >= LD_JAB.many) { K.beaten = 0; next('beat_up'); ldBeats(e, a); } else ldJabs(e, a, 'again_up'); } break;
    case 'beat_up': a.mark.fill = k; if (over) next('beats'); break;
    case 'beat_on': a.mark.fill = bdHeld((cb.g - a.shown) / (2 * LD_STEP + all), 0, 1); if (over) next('beats'); break;
    case 'beats': once(LD_STEP, () => { a.mark.landed = cb.g; ldAllRound(e.x, e.y, ldBig(LD_BEAT)[K.beaten]); ldHarms('beat', holds, e.x, e.y); if (++K.beaten < 3) ldBeats(e, a); }); if (K.beaten < 3 ? ms >= 3 * LD_STEP : over) { if (K.beaten < 3) next('beat_on'); else ldRests(e, a, ldBig(BOSSES[e.boss].rest) + 300); } break;                       // (and then he is out of breath)
    case 'second_up': a.mark.fill = k * 0.75; if (over) { next('or'); ldHeSays(e, '...OR...', 200); } break;
    case 'or': a.mark.hides = Math.floor(ms / LD_STEP) % 2 === 1 || k >= 0.75; if (over) { a.mark.off = true; next('other_up'); ldHalves(e, a, 1); } break;
    case 'other_up': a.mark.fill = K.swept ? bdHeld((cb.g - a.shown) / (3 * LD_STEP + all), 0, 1) : k; if (over) next('sweeps'); break;
    case 'sweeps': {                                   // and the other half again, for the first one was better after all
      const more = () => K.swept < ldBig(LD_HALVES); once(LD_STEP, () => { a.mark.landed = cb.g; vgShakes(3, 160); ldSwung(e.x, e.y, ldBig(LD_SWEEP), ldHalf(e, 1), K.side ? -1 : 1); ldHarms('sweep', holds, e.x, e.y); K.swept++; if (more()) { K.side = 1 - K.side; ldHalves(e, a, 1); a.shown = cb.g; } }); if (more()) { if (a.shown) a.mark.fill = bdHeld((cb.g - a.shown) / (3 * LD_STEP + ldFor('other_up')), 0, 1); if (ms >= 4 * LD_STEP) { next('other_up'); ldHeSays(e, ['NO, WAIT!', 'OR NOT?', 'YES, NO!'][Math.min(2, K.swept - 1)], 260); } } else if (over) ldRests(e, a); break;
    }
    case 'gives_up': case 'reels': case 'amazed': if (over) ldRests(e, a, 300); break;
    case 'rises': if (!over) break; if (K.stay && !K.trips && K.leapt < ldBig(LD_TIMES)) next('goes'); else ldRests(e, a, 200); break;
    case 'toss_up': bkLooks(e); if (over) next('tosses'); break;
    case 'tosses': once(LD_STEP, () => ldTosses(e)); if (over) { bkLooks(e); next(K.tossed < ldBig(LD_CAKE.many) ? 'tosses' : 'empty'); } break;
    case 'empty': case 'peeps': if (over) ldRests(e, a, a.st === 'empty' ? undefined : 300); break;
    case 'go_up': bkLooks(e); if (over) next('goes'); break;
    case 'goes': {
      bkLooks(e); const near = 26 + 6 * ldTall(), far = lcFar(h.x, h.y, e.x, e.y), stands = K.stay.full(); if (stands && (far <= near || ms > 1663 && far <= near + 24)) { next('stops'); K.stay.holdsOn(); break; }
      if (over || !stands && ms > (K.leapt ? 250 : 499) && far <= ldBig(LD_LEAPS) - 8) { ldLeaps(e, a, far); break; } if (far > near - 4) { const [ux, uy] = bdUnit(h.x - e.x, h.y - e.y), v = LD_RUNS[K.size ? 1 : 0] * step, up = Math.abs(h.y - e.y) > Math.abs(h.x - e.x); goes(e.x + ux * v, e.y + uy * v * (up ? 0.8 : 1)); } break;
    }
    case 'stops': if (over) { next('stays'); ldHeSays(e, 'YOU STAYED?', 1000); cbLog('You stand still, and he stops'); } break;
    case 'stays': if (over) { ldDrops(e); ldRests(e, a, 300); } break;
    case 'leap_up': if (a.mark) a.mark.fill = k; if (K.stay?.full()) { if (a.mark) a.mark.off = true; next('stops'); K.stay.holdsOn(); break; } if (over) { a.from = [e.x, e.y]; next('leaps'); } break;                       // (even now)
    case 'leaps': {
      const q = bdHeld(ms / (2 * LD_STEP), 0, 1); e.x = a.from[0] + (a.goal[0] - a.from[0]) * q; e.y = a.from[1] + (a.goal[1] - a.from[1]) * q; e.gbLift = Math.round(LD_HOPS * 4 * q * (1 - q));
      once(2 * LD_STEP, () => { if (!a.mark) { vgShakes(4, 220); ldPuff(e.x, e.y - 2); return; } a.mark.landed = cb.g; ldAllRound(e.x, e.y, ldBig(LD_FALLS)); ldHarms('leap', holds, e.x, e.y); }); if (over) { if (K.stay && !K.trips && K.leapt < ldBig(LD_TIMES)) { next('sprawls'); break; } K.stay?.callsOff(); K.stay = null; next('lies'); ldHeSays(e, '...OW.', 700); cbLog('He has fallen over his own scarf'); } break;
    }
    case 'sprawls': if (over) next('rises'); break;                                                                         // up, and after him
    case 'lies': if (over) next('rises'); break;
    case 'hides': if (over) { next('hidden'); K.looks = cb.g; K.shut = null; const n = LD_LOOK.many[K.there.length]; for (let i = 0; i < n; i++) new LdLook(...ldRound(118, 360 * i / n + 34), 160 + i * 170, cb.g + ldFor('hidden') - 260); K.stareAt = cb.g + LD_LOOK.first; } break;
    case 'hidden':                                     // they stare, one after another, each where Lio is going
      if (over) { ldBreaksOff(); next('peeps'); break; } if (cb.g >= K.stareAt) { K.stareAt = cb.g + ldBig(LD_LOOK.each); const [x, y] = bdAhead(h, 520), l = ldAll('look').filter(o => o.does === 'looks' && cb.g + LD_LOOK.stares < o.ends + 200).sort((p, q) => lcFar(p.x, p.y, x, y) - lcFar(q.x, q.y, x, y))[0]; if (l && lcFar(l.x, l.y, x, y) < 90) l.stares(); } break;
    case 'leave_up': if (over) next('leaves'); break;
    case 'leaves': if (!ldAll('guest').some(g => g.does !== 'sits')) ldAllGone(e, a); break;
    case 'swells': case 'grows': if (over) { K.size = 0; next('proud'); } break;
    case 'proud': once(500, () => { ldLioSays("I DIDN'T ASK.", 800); cbLog('"I didn\'t ask."'); }); if (over) ldRests(e, a, 200); break;
    case 'shrinks': if (over) { K.size = 1; next(K.ending ? 'end_shrinks' : 'reels'); if (!K.ending) ldHeSays(e, 'BUT... WHY?', 900); } break;
    default: ldEndsSo(e, a, step, ms, over, next, once);
  }
}
function ldPose(e, a, t = cb.g) {                      // which of his drawings is up: [action, drawing]. At another size every action is another one
  const K = ldOf(), A = BOSSES[e.boss].anims, his = act => { if (act === 'second' && K.seen) act = 'other'; return K.size === 1 && A['mid_' + act] ? 'mid_' + act : act; }, loops = (act, ms, each) => { const [, n, d] = A[his(act)]; return [his(act), Math.floor(ms / (each ?? d)) % n]; };
  if (!a) return loops('idle', Math.max(0, t - (e.since ?? 0))); const [, , act, seen] = LD_OWN[a.st], ms = Math.max(0, t - a.g0);
  switch (a.st) {
    case 'goes': return [his('go'), 3 + Math.floor(ms / LD_TREADS) % 6]; case 'stays': return [his('go'), 12 + Math.floor(ms / 167) % 4]; case 'lies': return [his('trip'), 5 + Math.floor(ms / 333) % 2]; case 'hidden': return [his('hide'), 3 + Math.floor(ms / 250) % 2];
    case 'leaves': return [his('leave'), 3 + Math.floor(ms / 167) % 4]; case 'reels': case 'amazed': case 'gives_up': return [his('reel'), ms < 250 ? Math.floor(ms / 125) : 2 + Math.floor(ms / 167) % 4];
  }
  return seen ? [his(act), seen[bdHeld(Math.floor(ms / ldFor(a.st) * seen.length), 0, seen.length - 1)]] : loops(act, ms, ['walks', 'end_comes'].includes(a.st) ? LD_TREADS : undefined);
}

// ---- the square: as he dreams it; and from where somebody stays, as it is
const ldWide = () => { const D = ldOf().dawn; return D ? LD_DAWN.most * bdHeld((cb.g - D.at) / LD_DAWN.takes, 0, 1) : -10; };
const ldBright = (x, y) => { const D = ldOf().dawn; return !!D && Math.hypot(x - D.x, (y - D.y) / LD_DAWN.lean) < ldWide() - 5; };                                                                                              // the light has come as far as this
function ldTable(ctx) {                                // laid for five, and a candle for each
  const [x, y] = LD_TABLE, K = ldOf(); blit(ctx, LD_PIC.table, ldBright(x, y) ? 124 : 0, 0, 124, 30, x - 62, y - 29); LD_CHAIRS.forEach((q, i) => blit(ctx, LD_PIC.candle, (K.lit[i] ? 1 + (Math.floor(cb.g / 140) + i * 2) % 3 : 0) * 9, 0, 9, 16, q - 4, y - 32));
}
function ldFloor(ctx) {                                // over the floor, under everyone
  const K = cb.party; if (!K?.on) return; const t = cb.g, h = cb.hero, [sx, sy] = LD_PLINTH, left = K.left === null ? 0 : Math.floor((t - K.left) / LD_STATUE), day = ldBright(sx, sy); cbPic(ctx, LD_PIC.ground); if (K.dawn) ldDay(ctx, K.dawn, ldWide());
  if (day || left < 7) blit(ctx, LD_PIC.statue, (day ? 7 : left) * 76, 0, 76, 84, sx - 38, sy - 74);                                          // (even he goes)
  if (K.looks !== null) LD_EYES.forEach(([x, y, way], i) => { const ms = t - K.looks - i * 40, f = K.shut !== null ? 3 - Math.floor((t - K.shut) / LD_STEP) : Math.min(3, Math.floor(ms / LD_STEP)); if (ms < 0 || f < 0) return; blit(ctx, LD_PIC.eye, f * 13, way * 17, 13, 17, x - 6, y - 8); if (f === 3) { const [ux, uy] = bdUnit(h.x - x, h.y - y); blit(ctx, LD_PIC.eye, 52, way * 17, 13, 17, x - 6 + Math.round(ux * 2.4), y - 8 + Math.round(uy * 3.4)); } });
  blit(ctx, LD_PIC.banner, 0, ldBright(120, 20) ? 88 : 0, 800, 88, -280, -48); for (const o of ldAll('blot')) o.paint(ctx); for (const o of ldAll('look')) o.paint(ctx);
  for (const m of K.marks) if (!m.off && !m.hides && (m.landed === null || t - m.landed < 60)) m.draw(ctx); for (const o of ldAll('guest')) o.ring(ctx); for (const o of ldAll('stay')) o.paint(ctx); for (const o of ldAll('soot')) o.paint(ctx);
}
function ldDay(ctx, D, wide) {                         // so far, row by row, with a checker and a line of gold at its edge (dawn.gdshader)
  if (wide >= LD_DAWN.most) { cbPic(ctx, LD_PIC.ground, 0, 1); return; } const p = glStage('ld-day'), x0 = STAGE.X, x1 = STAGE.X + STAGE.W, rim = [];
  for (let y = 0; y < STAGE.H; y++) {
    const dy = (y - D.y) / LD_DAWN.lean, [a, b, c] = [wide - 9, wide - 5, wide].map(r => r > Math.abs(dy) ? Math.sqrt(r * r - dy * dy) : 0); if (!c) continue; const span = (from, to) => { const u = Math.max(x0, Math.ceil(from)), v = Math.min(x1, Math.floor(to) + 1); return v > u ? [u, v - u] : null; };
    p.fillStyle = '#fff'; const day = a && span(D.x - a, D.x + a); if (day) p.fillRect(day[0], y, day[1], 1); if (b) for (const [u, v] of [[D.x - b, D.x - a], [D.x + a, D.x + b]]) for (let x = Math.max(x0, Math.ceil(u)); x <= Math.min(x1 - 1, v); x++) if (((x + y) % 2 + 2) % 2) p.fillRect(x, y, 1, 1);
    for (const q of [span(D.x - c, D.x - b), span(D.x + b, D.x + c)]) if (q) rim.push([q[0], y, q[1]]);
  }
  p.globalCompositeOperation = 'source-in'; cbPic(p, LD_PIC.ground, 0, 1); p.globalCompositeOperation = 'source-over'; p.fillStyle = '#fff0b8'; for (const [x, y, w] of rim) p.fillRect(x, y, w, 1); glLay(ctx, p);
}
function ldPaper() {                                   // paper, in the four colours of the banner, once the light has come up to it
  let began = null; bdAdd({ party: 'paper', over: true, draw: ctx => { if (!ldBright(120, 20)) return; began ??= cb.g; const ms = cb.g - began; for (let i = 0; i < 99; i++) { const fall = (ms - i * 27) * (0.034 + 0.011 * (i % 5)); if (fall < 0) continue; const on = (Math.floor(ms / 120) + i) % 4; ctx.fillStyle = ['#ce4842', '#5480ba', '#eebe5c', '#5ca084'][i % 4]; ctx.fillRect(Math.round(STAGE.X + i * 61 % (STAGE.W - 4) + 5 * Math.sin(ms / 330 + i)), Math.round(fall % 320 - 8), on === 0 ? 1 : 2, on === 2 ? 2 : 1); } } });
}

// ---- the end: somebody stays
function ldEnds(e) {
  const K = ldOf(); ldClears(); K.ending = true; e.scripted = true; e.hp = ldLeast(e); e.venom = e.burn = e.chill = e.static = e.dazzleUntil = 0; e.frozenUntil = e.stunUntil = e.pinnedUntil = e.statueUntil = 0; ldInto(e, K.size ? 'end_shrinks' : 'shrinks'); e.act.A = { id: 'asked', name: 'All five are there' }; cbLog('All five are there. He is sixteen, and nobody strikes him now');
}
function ldShows(e, dx, dy) { const [x, y] = dy >= -4 ? [dx, dy] : Math.abs(dx) > 14 ? [dx, 0] : [0, 1], to = Math.atan2(y / BK_FLAT, x) * 180 / Math.PI; if (Math.abs(angDiff(to, e.aim)) > 28) e.aim = glDir(to) * 45; }                                    // he looks at Lio, but one sees who he is
function ldTakesHold(h) {                              // Lio goes to him, and round him
  const K = ldOf(); K.lio = { x: h.x, y: h.y - 2, out: true, cuts() {} }; Object.assign(h, { held: { by: K.lio, until: Infinity }, seq: null, slide: null, knock: null, toss: null, ride: null, hidden: null, mode: null, hurtAt: -1e9, busyUntil: cb.g }); cb.charging = cb.down = cb.redFox = null; cb.queued = false; cb.combo = 0;
  for (const o of cb.objs) if (!o.party && o.until > cb.g) o.until = cb.g; for (const o of cb.anims) if (o.loop || o.follow || o.until > cb.g + 300) o.until = cb.g + 200;                                            // (nor do his own things burn or spin there)
}
function ldEndsSo(e, a, step, ms, over, next, once) {
  const K = ldOf(), h = cb.hero;
  switch (a.st) {
    case 'end_shrinks': if (over) { K.size = 2; next('end_stands'); ldHeSays(e, "YOU'LL LEAVE, TOO.", 900); cbLog('"You\'ll leave, too."'); } break;
    case 'end_stands': ldShows(e, h.x - e.x, h.y - e.y); if (over) { next('end_offers'); K.stay = ldStay(e); cbLog('He holds out his cake. Go to him'); } break;
    case 'end_offers': case 'end_comes': {             // and if nobody comes, he does
      ldShows(e, h.x - e.x, h.y - e.y); if (a.st === 'end_comes') { const [ux, uy] = bdUnit(h.x - e.x, h.y - e.y), v = LD_WALKS[2] * step; e.x += ux * v; e.y += uy * v; }
      if (lcFar(h.x, h.y, e.x, e.y) <= 30 && !h.slide && !ssAloft(h) && !(h.knock && cb.g < h.knock.until)) { K.stay?.callsOff(); ldTakesHold(h); [e.x, e.y] = avKept([CB.L + 50, 112, CB.R - 26, 286], e.x, e.y).map(Math.round); a.met = [e.x - LD_HUG[0], e.y - LD_HUG[1]]; next('end_meets'); } else if (over && a.st === 'end_offers') next('end_comes'); break;
    }
    case 'end_meets': {
      const L = K.lio, x = L.x, y = L.y + 2, [mx, my] = a.met, left = Math.hypot(mx - x, my - y), [gx, gy] = x < e.x - 12 || left < 6 ? [mx, my] : [e.x - 14, e.y + 13], d = Math.hypot(gx - x, gy - y), px = Math.min(d, LD_LIO * step); if (d > 0) { L.x += (gx - x) / d * px; L.y += (gy - y) / d * px; }
      dsHe('run', Math.floor(ms / 90) % 8, left > 4 ? glDir(Math.atan2(gy - y, gx - x) * 180 / Math.PI) * 45 : 0); ldShows(e, L.x - e.x, L.y + 2 - e.y); if (left < 1 || over) { L.x = mx; L.y = my - 2; next('end_hugs'); e.hp = 0; dsHe('idle', 8, 0); K.hug = ldHug(mx + LD_HUG[0], my + LD_HUG[1]); cbLog('And Lio hugs him'); } break;
    }
    case 'end_hugs':
      dsHe('idle', 8, 0); once(1500, () => { K.dawn = { at: cb.g, x: e.x - 10, y: e.y - 14 }; ldPaper(); for (const g of ldAll('guest')) g.cheers = true; }); if (ms >= 3300 && ldFirst('birthday')) { ldSays(120, 96, 'HAPPY BIRTHDAY, LIO!', 1700, true); cbLog('"Happy birthday, Lio!"'); }
      if (over && !K.hug.done) { K.hug.done = true; K.hug.until = cb.g; ldBoy(a.met[0] + LD_HUG[0] + 5, a.met[1] + LD_HUG[1]); h.held = null; h.seq = null; h.aim = 0; h.face = 'right'; K.lio = null; cbKill(e, {}); } break;
  }
}

// ---- the demo's Lio: he goes after whoever leaves, eats a cake, stands still when he comes running, and strikes from where he first thought. Not each time
function ldBot(h) {
  const K = cb.party, e = K && ldIt(); if (!K?.on || !e || e.dead) return false; const still = () => { cb.move = [0, 0]; return true; }, st = ldAct(e)?.st ?? 'rest', melee = cbMelee(), B = K.bot, back = !!cbMoves().step.backwards, dashes = () => { if (!back && cb.steps > 0 && cb.g - cb.lastStep > 400) cbStep(); };
  if (h.held || ['waits', 'alone', 'turns', 'answers', 'shrinks', 'end_shrinks', 'end_stands'].includes(st)) return still(); if (st !== K.sees) { K.sees = st; const r = Math.random(); if (st === 'go_up') B.stands = r < 0.75; else if (st === 'second_up') B.strikes = r < 0.7; else if (st === 'toss_up') B.eats = r < 0.75; }
  const way = (x, y) => Math.hypot(x - h.x, y - h.y), looks = ldAll('look').filter(l => l.does === 'looks'), ink = (x, y) => ldAll('blot').some(b => b.holds(x, y)), meal = B.eats && ldAll('cake').filter(c => c.eaten === null && c.lies() > -300 && way(c.x, c.y) / LD_LIO < LD_CAKE.burns - c.lies() - 260).sort((p, q) => way(p.x, p.y) - way(q.x, q.y))[0];
  const red = (x, y) => K.marks.some(m => m.landed === null && !m.off && m.holds(Math.round(x), Math.round(y)) && (m.cake ? m.cake !== meal && m.fill > 0.3 : st !== 'or')) || looks.some(l => lcFar(x, y, l.x, l.y) < LD_LOOK.wide + 5), bad = (x, y) => [[0, 0], [4, 0], [-4, 0], [0, 3], [0, -3]].some(([dx, dy]) => red(x + dx, y + dy)), shut = (x, y) => blocked(x, y, 5);
  const to = (x, y) => {                               // straight there, or round what is bad; and through his words with a dash (whose dash goes backwards strikes them)
    if (way(x, y) < 3) return still(); const [ux, uy] = bdUnit(x - h.x, y - h.y); if (!bad(h.x + ux * 10, h.y + uy * 10) && !shut(h.x + ux * 9, h.y + uy * 9)) cb.move = [ux, uy];
    else { let best = [0, 0], most = -0.4; for (let i = 0; i < 16; i++) { const [vx, vy] = uv(i * 22.5), k = vx * ux + vy * uy; if (k > most && !bad(h.x + vx * 10, h.y + vy * 10) && !shut(h.x + vx * 10, h.y + vy * 10)) { most = k; best = [vx, vy]; } } cb.move = best; } if (ink(h.x + cb.move[0] * 10, h.y + cb.move[1] * 10)) { if (back) cbTap(); else dashes(); } return true;
  };
  if (e.scripted) return st === 'end_offers' || st === 'end_comes' ? to(e.x + (h.x < e.x ? -22 : 22), e.y) : still();
  if (['go_up', 'goes', 'leap_up'].includes(st) && !(st === 'leap_up' && bad(h.x, h.y))) { if (B.stands) return still(); const [ux, uy] = bdUnit(h.x - e.x, h.y - e.y); return to(bdHeld(h.x + ux * 40, CB.L + 20, CB.R - 20), bdHeld(h.y + uy * 40 + (h.x < CB.L + 40 || h.x > CB.R - 40 ? 30 * Math.sign(200 - h.y) : 0), 100, 288)); }
  const goes = ldAll('guest').filter(g => g.leaves() && way(g.x, g.y) - LD_GUEST.near < LD_LIO * g.time() + 40).sort((p, q) => way(p.x, p.y) + p.time() / 60 - way(q.x, q.y) - q.time() / 60)[0], [ox, oy] = goes ? bdUnit(goes.x - h.x, goes.y - h.y) : [0, 0];
  if (bad(h.x, h.y)) {                                 // the nearest place where nothing is, and rather onwards than back
    let best = null, least = 1e9; for (let i = 0; i < 24; i++) for (const r of [8, 14, 20, 28, 40, 54, 70, 88, 110]) { const [ux, uy] = uv(i * 15), x = h.x + ux * r, y = h.y + uy * r, much = r * (1 - 0.6 * (ux * ox + uy * oy)); if (much < least && !shut(x, y) && !bad(x, y)) { least = much; best = [x, y]; } }
    if (best) { cb.move = bdUnit(best[0] - h.x, best[1] - h.y); if (least > 10 && K.marks.some(m => m.landed === null && !m.off && m.fill > 0.8 && m.holds(Math.round(h.x), Math.round(h.y)))) dashes(); return true; }
  }
  if (goes) { if (way(goes.x, goes.y) - LD_GUEST.near > LD_LIO * goes.time() * 0.8) dashes(); return to(goes.x, goes.y); }
  if (meal) return way(meal.x, meal.y) < 5 ? still() : to(meal.x, meal.y);
  if (st === 'or' && B.strikes && !ldInHalf(e, 0, h.x, h.y)) { const [ux, uy] = bkToward(ldHalf(e, 0)), r = melee ? 24 : 40; return to(e.x + ux * r, e.y + uy * r); }
  if (dist(h, e) < (melee ? 28 : 96)) return false; const o = ldOn(e, h.x, h.y); return to(o.x, o.y + (h.y < e.y ? -14 : 14));
}
