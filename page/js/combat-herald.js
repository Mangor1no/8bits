// Keeper of the Light preview page: the moves of the Night Herald (Chapter 24). The black army lies before Wickhaven, and over it hangs a herald: nobody, in somebody else's arms, with a cock's head and a horn
// that is taller than he is. The one rule: the army does what the horn says, and every order begins with FALL. Fall in; fall like rain; fall on him. Whoever strikes him while he blows breaks it off, and all that
// the army has heard is "fall", and it does: those behind the wall, those on it. He reels, and two whom Lio has helped climb up and hold that stretch of the wall: there is no ladder there any more, and no arrow
// comes down behind them. With every word a ring of sound runs out from him; one has to step through it. Now and then he blows from beyond the wall, over a stretch that nobody holds, where no blow reaches him.
// Between his orders he does something himself: three blasts, each with a hole in it; a portcullis; and in the second half a piece of the night. When all six stretches are held he is answered. No blow ends this
// fight: he says it once more, that it always falls, and it doesn't, and his horn bursts; and there was nobody in the robe. One order he doesn't blow: FALL BACK. He goes for Lio when he has come to himself again, and swings his horn like a club. The same moves as in the game, with its measures (night_herald.gd, rampart.gd;
// pictures: art/src/handdrawn/herald/things.py). Lio walks here at 64 px a second, there at 76: so whatever he has to walk out of, or to, takes its time here, and what comes after him is slower, by as much.
// What it shares with other fights is in combat-bedtime.js, combat-mirrors.js, combat-caravan.js, combat-wyrm.js, combat-troll.js, combat-scorpion.js, combat-knight.js, combat-vanguard.js, combat-gate.js and
// combat-doubt.js. Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const NH_SHAPES = ['fallin', 'falllikerain', 'fallonhim', 'thekeeperfalls', 'thegatefalls', 'nightfalls'];
const NH_PIC = Object.fromEntries(['sky', 'wall', 'army', 'soldier', 'ladder', 'arrow', 'mark', 'word', 'gate', 'crash', 'flag', 'night', 'bump', 'fire', 'pennant', 'shard', 'sound'].map(k => [k, `enemies/herald-${k}.png`]));
// what he does: ms in the first half and in the second, the action, and which of its drawings are up over that time (null: it loops, or has a way of its own: nhPose)
const NH_OWN = {
  waits: [3500, 3500, 'idle', null], glides: [1, 1, 'glide', null],
  breath: [665, 558, 'breath', [0, 1, 2, 3, 4, 5]], words: [974, 831, 'word', null], heard: [499, 428, 'word', [2, 3, 2, 3]], lowers: [166, 166, 'breath', [3, 1]],          // (words: each of them)
  broken: [498, 498, 'broken', [0, 1, 2, 3, 4, 5]], reel: [1, 1, 'reel', null],
  back_windup: [760, 641, 'back_windup', [0, 1, 2, 3, 3, 3]], back: [498, 498, 'back', [0, 1, 2, 3, 4, 5]],
  level: [903, 760, 'level', [0, 1, 2, 3, 3]], blasts: [784, 677, 'blast', null], spent: [1128, 1009, 'spent', null],                                                      // (and each of the blasts)
  hand_up: [1366, 1164, 'hand_up', [0, 1, 2, 3, 3, 3, 3]], hand_down: [332, 332, 'hand_down', [0, 1, 2, 3]], shut_in: [2969, 2613, 'spent', null],
  night_up: [1188, 1021, 'night_up', [0, 1, 2, 3, 3, 3]], night_down: [415, 415, 'night_down', [0, 1, 2, 3, 4]], ends: [10600, 10600, 'glide', null],
};
const NH_STEP = 83, NH_LETTERS = 'ACEFGHIKLMNOPRSTWXY?.B';                                                                   // ms: a drawing
const NH_ORDERS = { in: ['FALL', 'IN'], rain: ['FALL', 'LIKE', 'RAIN'], him: ['FALL', 'ON', 'HIM'], keeper: ['THE', 'KEEPER', 'FALLS'], gate: ['THE GATE', 'FALLS'], night: ['NIGHT', 'FALLS'], back: ['FALL', 'BACK'], last: ['IT', 'ALWAYS', 'FALLS'] };
const NH_TURNS = [['in!', 'him', 'keeper', 'in', 'rain!', 'him', 'gate'], ['night', 'rain', 'keeper', 'in!', 'him!', 'gate', 'in', 'keeper', 'rain', 'him']], NH_BEHIND = ['rain', 'in', 'him'];          // in turn, in the first half and in the second ("!": from beyond the wall); and what he blows behind the gate
const NH_HARM = { ring: 20, wave: 43, rain: 34, leap: 32, gate: 59, back: 47 }, NH_FROM = { wave: 'keeper', rain: 'rain', leap: 'him', gate: 'gate', back: 'in' };
const NH_BLOWS = { ring: [78, 0], wave: [60, 0], rain: [12, 0], leap: [24, 0], gate: [30, 0], back: [108, 0] }, NH_PUSH = 102;              // how far it throws Lio; and what only throws him back
const NH_OPEN = { broken: 1.35, reel: 1.35, spent: 1.25, shut_in: 1.35 }, NH_NOTES = { broken: 'HE REELS: +35%', reel: 'HE REELS: +35%', spent: 'OUT OF BREATH: +25%', shut_in: 'SHUT IN: +35%' };          // so much a blow does then
const NH_LEAST = 1, NH_BROKEN = 0.035, NH_REELS = [3444, 2494];                                                             // no blow takes the last of it; so much each order costs him that he can't finish; ms: broken off in the first word, or later
const NH_LADDERS = [2, 3], NH_CLIMB = [2, 3], NH_VOLLEYS = [[4, 784, 808], [5, 665, 677]], NH_LEAPERS = [4, 6], NH_MOST = 9;                                  // ladders at once; so many up each; volleys: how many, ms of warning, ms from one to the next; as many leap at the least; so many of them on the wall
const NH_SPOTS = [[56, 164], [120, 176], [184, 164], [40, 206], [92, 214], [148, 214], [200, 206], [64, 250], [120, 256], [176, 250]];                       // where they stand in rank
const NH_WIDE = 48, NH_HOLE = 13, NH_HOLES = [19, -23, 16], NH_GATE = 178, NH_TEETH = 24, NH_COVERED = 3900, NH_CUTS = 3;    // degrees: a blast, to either side, half of the hole in it, and so far beside Lio; where the teeth come down, and px to either side; ms under the night, and blows out of it
const NH_SWINGS = 66, NH_ROUND = 104, NH_BY = 42, NH_NEAR = [26, 120, 214, 276];                                             // px over the ground: so far his horn reaches, the cock's beak first; degrees: and so far round, to either side; so near he comes for that; and where he goes to strike
const NH_ROOM = [44, 138, 196, 230], NH_BEGINS = [98, 117], NH_BEYOND = 142, NH_OVERLOOKS = 118, NH_OVER = 88, NH_CROSSES = [1100, 950];        // where he hangs; behind the wall, in a gap of it; out there he calls, one sees his plumes, and all of his horn, and then he comes up and looks over the parapet; px: so high he goes over the wall; ms: and so long it takes
const NH_LOOKS_ON = { in: 2000, rain: 2700, him: 2200 }, NH_BESIDE = [18, -52], NH_ENDS = [650, 3350, 4250, 6750, 8450, 10600];                              // ms: he stays there, and watches them do it; there the words stand that he doesn't blow over the wall; at the end: he is there, he has said it, his horn has burst, he has asked, he has fallen, it is over
const NH_SILL = 60, NH_EDGE = 92, NH_DEEP = 0.35, NH_HALF = [58, 34], NH_MANY = 6;                                          // there one looks out; and here the floor begins; how deep a body is as it is drawn; the piece of night; stretches of the wall, 40 px each
const NH_PAIRS = [['Ithiel', 'Lady Sereth'], ['Wren', 'Henderson'], ['Coralie', 'Nerissa'], ['Thorga', 'Old Runner'], ['Bramble', 'Truffle'], ['Kara', 'Captain Dagny']];
const NH_THEY_SAY = ['THIS TIME, YES.', 'YOU GAVE US OUR DOG BACK. OUR TURN!', 'THE MOAT IS OURS.', 'NOBODY GETS PAST ME.', 'THE WHOLE BEARCLAN! AND TRUFFLE.', "WE DON'T FALL. WE'RE TOO SHORT."];
const NH_GREAT = [['Old Mother Oak', 30, 82, 0, 1], ['The Marshmother', 92, 76, 1, 2], ['Old Grumbles', 152, 86, 3, 4], ['The Forge Warden', 214, 92, 4, 5]];          // who, where, and behind which two stretches
const NH_FAST = 0.0556, NH_RUNS = 0.158, NH_CREEPS = 0.0286;                                                                // px a ms: one of the army; a friend; Lio under the night

const nhOf = () => cb.rampart ??= { on: false, held: Array(NH_MANY).fill(false), pairs: [], turn: 0, behind: 0, order: null, word: -1, from: [0, 0], goal: [0, 0], then: '', long: 1, right: true, open: 0, broken: 0, gate: null, night: null, inside: null, covered: null, cuts: 0, cutAt: -1e9, leapers: [], way: [1, 0], told: {}, called: -1, beyond: true, out: true, crosses: false, mark: null, fell: Array(13).fill(-1e9), heard: Array(13).fill(-1e9), gone: false, rose: Array(4).fill(null), roused: false, last: false, hit: 0, draws: false, sees: null, bot: {} };
const nhIt = () => cb.enemies.find(o => o.boss && BOSSES[o.boss].rampart);
const nhAct = e => e?.act?.kind === 'rampart' ? e.act : null;
const nhMove = id => gbAbility(BOSSES[nhIt().boss], id);
const nhAll = kind => cb.objs.filter(o => o.rampart === kind && o.until > cb.g);
const nhHalf = e => e.hp * 2 <= e.max ? 1 : 0;
const nhFor = (e, st) => NH_OWN[st][nhHalf(e)];                                                                             // ms: so long that takes him now
const nhFirst = what => { const T = nhOf().told, first = !T[what]; T[what] = true; return first; };
const nhX = stretch => 20 + 40 * stretch, nhStretch = x => bdHeld(Math.floor(x / 40), 0, NH_MANY - 1);
const nhOpen = () => nhOf().held.flatMap((is, i) => is ? [] : [i]), nhAllHeld = () => !nhOf().held.includes(false);         // the stretches that nobody holds
const nhShuffled = list => list.map(v => [Math.random(), v]).sort((a, b) => a[0] - b[0]).map(q => q[1]);
const nhPick = (n, k) => { const x = Math.sin(n * 12.9898 + k * 78.233) * 43758.5453; return x - Math.floor(x); };          // from 0 to 1, always the same for these two
const nhWho = name => [...PAGE_DATA.cast.companions, ...PAGE_DATA.cast.people].find(p => p.name === name);
const nhSheets = () => [...Object.values(NH_PIC), LD_PIC.word, ...[...NH_PAIRS.flat(), ...NH_GREAT.map(g => g[0])].map(who => nhWho(who).sheet)];           // what has to be here before he begins (cbBoss)
const nhMen = (...does) => nhAll('soldier').filter(s => (does.length ? does : ['runs', 'stands']).includes(s.does));
const nhElse = () => { const K = cb.rampart; return !!K && K.beyond && !K.draws; };                                         // he is behind the parapet: nhFloor draws him there (gbDraw)
const nhHigh = e => { const K = cb.rampart; return !!K && (K.beyond || (e.gbLift || 0) >= 66); };                           // his shadow doesn't lie on the wall

// ---- where his beak is (bosses.json: rig; skeleton.py)
const nhRig = {}, nhRow = act => nhRig[act] ??= BOSSES[nhIt().boss].rig[act].split(' ').map(Number);
function nhBell(e, act, f) {
  const r = nhRow(act), i = bdHeld(f, 0, r.length / 6 - 1) * 6, a = -(e.view ?? 2) * Math.PI / 4, [fw, rt, up] = r.slice(i, i + 3); return [e.x + fw * Math.cos(a) + rt * Math.sin(a), e.y - (up + NH_DEEP * (fw * Math.sin(a) - rt * Math.cos(a)))];
}

// ---- blows
function nhHarms(move, inside, x, y) {                 // x, y: where from
  const K = nhOf(), e = nhIt(), h = cb.hero; if (cb.g < K.hit || ssAloft(h) || !e || e.dead || e.scripted) return false;
  const got = ssHarms(move, move === 'back' ? 'Fall Back' : nhMove(NH_FROM[move] ?? nhAct(e)?.id ?? 'in').name, NH_HARM[move], inside, x, y, e, NH_BLOWS); if (got) K.hit = cb.g + (got === 'hurt' ? 600 : 160); if (K.inside) h.knock = h.toss = null; return got;          // (under the night nothing throws him anywhere)
}
function nhThrows(x, y) {                              // it only throws him back
  const h = cb.hero; if (cb.g < h.inv || h.held || ssAloft(h)) return; h.knock = { ang: Math.atan2(h.y - y, h.x - x) * 180 / Math.PI, v: NH_PUSH, ms: 260, until: cb.g + 260 };
}
function nhHurt(e, h, notes) {                         // a blow on him (cbHit)
  if (!cb.rampart || !BOSSES[e.boss]?.rampart) return; const st = nhAct(e)?.st, k = NH_OPEN[st]; if (k) { h.dmg = Math.max(1, Math.round(h.dmg * k)); notes.push(NH_NOTES[st]); } if (st === 'words') notes.push('HE BREAKS OFF');
}
function nhHad(e, h) {                                 // and after it (or after anything else that takes HP from him): no blow takes the last of it
  e.hp = Math.max(e.hp, NH_LEAST); if (h && !e.scripted && nhAct(e)?.st === 'words') nhBreaksOff(e);
}
function nhLoses(e, part, x, y) { const much = Math.min(Math.round(e.max * part), e.hp - NH_LEAST); if (much > 0) { e.hp -= much; cb.nums.push({ v: much, x, y, g0: cb.g, el: 'gold', big: true }); } }

// ---- the army behind the wall
const nhHears = x => { const K = nhOf(); for (let i = 0; i < 13; i++) K.heard[i] = cb.g + Math.abs(i * 20 - x) * 1.6; };    // a word: up go the spears
const nhTopples = x => { const K = nhOf(); for (let i = 0; i < 13; i++) K.fell[i] = cb.g + Math.abs(i * 20 - x) * 3.4; };   // all that it has heard is "fall": from where he hangs, outwards
function nhShown(i) {
  const K = nhOf(), ms = cb.g - K.fell[i], down = 3 * NH_STEP; if (ms < 0 || !K.gone && ms >= down + 860) return (Math.floor(cb.g / 240) + i * 3) % 4;
  return ms < down ? 4 + Math.floor(ms / NH_STEP) : K.gone || ms < down + 640 ? 7 : 8 + Math.floor((ms - down - 640) / 110);
}
const nhRises = i => { const K = nhOf(); if (K.rose[i] === null) { K.rose[i] = cb.g; vgShakes(3, 700); } };                 // somebody great looks over the parapet

// ---- what it is made of
function nhOnce(name, w, h, ax, ay, n, ms, x, y, row = 0, over = false, late = 0) { const g0 = cb.g + late; x = Math.round(x); y = Math.round(y); bdAdd({ rampart: 'once', x, y, over, sortY: () => y, until: g0 + n * ms, draw: ctx => cb.g >= g0 && blit(ctx, NH_PIC[name], Math.min(n - 1, Math.floor((cb.g - g0) / ms)) * w, row * h, w, h, x - ax, y - ay) }); }
class NhOrder {                                        // what he blows. A word at a time it comes out of the beak, and stands there; whole, it goes over the wall to them; broken off, it falls on the floor, and lies there in pieces
  constructor(words, beak, right) {
    Object.assign(this, { rampart: 'order', over: true, words, from: beak, at: [], since: [], does: 'stands', when: 0, floor: 0, whispers: false, stays: 0 }); let x = 0;
    words.forEach((w, n) => { let i = 0; for (const c of w) { if (c !== ' ') this.at.push([NH_LETTERS.indexOf(c), x, n, i++]); x += c === ' ' ? 5 : 7; } x += 5; }); x -= 5; this.wide = x;
    this.x = Math.round(bdHeld(right ? beak[0] + 6 : beak[0] - 6 - x, 5, 233 - x)); this.y = Math.round(bdHeld(beak[1] + 5, 27, 270)); bdAdd(this);
  }
  says() { this.since.push(cb.g); }                    // the next word
  goes() { if (this.does === 'stands') { this.does = 'goes'; this.when = cb.g; } }
  falls(floor) { this.does = 'falls'; this.when = cb.g; this.floor = floor; }
  update() {
    const ms = cb.g - this.when; if (this.does === 'goes' && ms > 700 || this.does === 'falls' && ms > 3500 || this.does === 'stands' && this.stays && this.since.length && cb.g - this.since.at(-1) > this.stays) this.until = cb.g;
    if (this.does === 'falls' && ms > 760) { this.over = false; this.ground = true; }
  }
  draw(ctx) {
    const t = cb.g; this.at.forEach(([letter, lx, word, n], j) => {
      if (word >= this.since.length) return; const ms = t - this.since[word] - n * 24; if (ms < 0) return; let x = lx, y = 0, row = ms < 166 && !this.whispers ? 0 : 1;
      if (ms < 83 && !this.whispers) { x += (this.from[0] - this.x - x) * 0.45; y += (this.from[1] - this.y) * 0.45; } else if (ms < 166) y -= 2; else if (this.does === 'stands' && !this.whispers && word === this.since.length - 1 && ms < 560 && (Math.floor(ms / 60) + j) % 3 === 0) y -= 1;          // (as long as it sounds)
      if (this.does === 'goes') { const u = t - this.when - j * 16; if (u > 0) { y -= u * u * 0.0011; x += (120 - this.x - x) * Math.min(0.3, u * 0.0006); row = 0; } }
      else if (this.does === 'falls') {
        const u = Math.max(0, t - this.when - Math.floor(Math.abs(j * 29 % 7 - 3) * 22)), down = this.floor - this.y + 12 * nhPick(j, 1) - 4, lands = Math.sqrt(Math.max(1, down) / 0.00042), v = (nhPick(j, 2) - 0.5) * 34;
        if (u < lands) { y += 0.00042 * u * u; x += v * u / lands; } else { const b = bdHeld((u - lands) / 200, 0, 1); y += down - 24 * b * (1 - b); x += v + v * 0.2 * b; row = 2; }                                         // it hops once
        if (t - this.when > 2600 + j * 30 && Math.floor((t - this.when) / 60) % 2 === 0) return;
      }
      blit(ctx, NH_PIC.word, letter * 10, row * 12, 10, 12, Math.round(this.x + x), Math.round(this.y + y));
    });
  }
}
function nhTells(what, x, y, holds, side = 0) {        // without his horn: over that place, or to the left or to the right of it
  const o = new NhOrder([what], [-1000, 0], true), wide = Math.max(...o.at.map(l => l[1])) + 7; o.x = Math.round(bdHeld(x - wide * (side ? side < 0 ? 1 : 0 : 0.5), 5, 235 - wide)); o.y = Math.round(y); o.from = [o.x + wide / 2, o.y]; o.stays = holds; o.whispers = side !== 0; o.says();
}
class NhSound {                                        // it runs over the floor. Whoever is in its way is thrown back, unless he steps through it, or stands where it has a hole. A loud one bowls over his own men, too
  constructor(x, y, move, more = {}) { Object.assign(this, { rampart: 'sound', ground: true, x: Math.round(x), y: Math.round(y), move, way: [1, 0], wide: Math.PI, gap: 0, hole: 0, fast: 0.101, most: 74, loud: false, kind: false, born: cb.g, past: false }, more); bdAdd(this); }
  radius() { return 10 + (cb.g - this.born) * this.fast; }
  reaches(x, y) { const a = Math.atan2((y - this.y) / BK_FLAT, x - this.x) - Math.atan2(this.way[1], this.way[0]); return this.wide >= Math.PI || nhTurned(a) <= this.wide && !(this.hole && nhTurned(a - this.gap) < this.hole); }
  holds(x, y, thick = 6) { return Math.abs(lcFar(this.x, this.y, x, y) - this.radius()) <= thick && this.reaches(x, y); }
  update() {
    const h = cb.hero; if (this.radius() > this.most) { this.until = cb.g; return; }
    if (!this.past && !this.kind && this.holds(h.x, h.y)) { this.past = true; if (this.move === 'push' || nhIt()?.scripted) nhThrows(this.x, this.y); else nhHarms(this.move, () => true, this.x, this.y); }            // (through it, or thrown back by it: once)
    if (this.loud) for (const s of nhAll('soldier')) if (this.holds(s.x, s.y)) s.falls();
  }
}
const nhTurned = a => { const T = Math.PI * 2; a = (a + Math.PI) % T; return Math.abs((a < 0 ? a + T : a) - Math.PI); };
class NhSoldier {                                      // one of the black army, on the wall. One blow fells him. He stands in rank, and what he waits for is a word
  constructor(stretch, spot, late, more = {}) { Object.assign(this, { rampart: 'soldier', x: nhX(stretch), y: NH_SILL + 26, spot, late, does: 'waits', since: cb.g, from: [0, 0], to: [0, 0], long: 480, up: 0, dir: 2, ring: null, over_: false, fallsAt: 0, flash: 0 }, more); bdAdd(this); }
  sortY() { return this.y; }
  now(does) { this.does = does; this.since = cb.g; }
  ready() { return this.does === 'runs' || this.does === 'stands'; }                                                       // he is over the wall
  there() { return this.ready() || this.does === 'leaps'; }
  near() { return this.there() ? { x: this.x, y: this.y } : { x: -999, y: -999 }; }
  aims() { return this.ready() && nhFree(); }
  struck() {
    if (!this.there()) return; const h = cb.hero, [ux, uy] = bdUnit(this.x - h.x, this.y - h.y); [this.x, this.y] = avKept([8, 98, 232, 300], this.x + ux * 9, this.y + uy * 9 * BK_FLAT).map(Math.round); this.falls(); this.flash = cb.g + 66;
  }
  leaps([x, y], long) {
    this.from = [this.x, this.y]; this.to = avKept([8, 98, 232, 300], x, y).map(Math.round); this.long = long; this.dir = glDir(Math.atan2((this.to[1] - this.y) / BK_FLAT, this.to[0] - this.x) * 180 / Math.PI); this.now('leaps'); this.ring = avDisc(...this.to, 11);
  }
  falls(late = 0) {                                    // on his face. (Not he who is still behind the wall: with the ladder)
    if (this.does === 'fallen' || late && this.fallsAt) return; if (late) { this.fallsAt = cb.g + late; return; } this.ring = null; if (this.does === 'waits' || this.does === 'climbs') { this.until = cb.g; return; } this.now('fallen'); this.up = 0;
  }
  callsOff() { this.ring = null; this.until = cb.g; }
  update(step) {
    const h = cb.hero, t = cb.g; if (this.fallsAt && t >= this.fallsAt) { this.fallsAt = 0; this.falls(); if (this.until <= t) return; } const ms = t - this.since;
    switch (this.does) {
      case 'waits': if (ms >= this.late) this.now('climbs'); break;
      case 'climbs': {
        const k = bdHeld(ms / 475, 0, 1); this.y = Math.round(NH_SILL + 26 - 23 * k); if (k < 1) break; if (this.over_) { this.leaps(bdAhead(h, 284), this.long); return; } this.from = [this.x, this.y]; this.now('jumps'); break;
      }
      case 'jumps': { const k = bdHeld(ms / 392, 0, 1); this.y = Math.round(this.from[1] + (104 - this.from[1]) * k); this.up = Math.round(56 * k * (1 - k)); if (k >= 1) this.now('runs'); break; }
      case 'runs': {
        const dx = this.spot[0] - this.x, dy = this.spot[1] - this.y, d = Math.hypot(dx, dy); if (d < 2) { [this.x, this.y] = this.spot; this.now('stands'); break; }
        this.x += dx / d * NH_FAST * step; this.y += dy / d * 0.85 * NH_FAST * step; this.dir = glDir(Math.atan2(dy, dx) * 180 / Math.PI); break;
      }
      case 'stands': if (Math.floor(ms / 400) !== Math.floor((ms - step) / 400)) this.dir = glDir(Math.atan2((h.y - this.y) / BK_FLAT, h.x - this.x) * 180 / Math.PI); break;
      case 'leaps': {
        const k = bdHeld(ms / this.long, 0, 1); this.x = this.from[0] + (this.to[0] - this.from[0]) * k; this.y = this.from[1] + (this.to[1] - this.from[1]) * k; this.up = Math.round(88 * k * (1 - k)); if (this.ring) this.ring.fill = k; if (k < 1) break;
        const R = this.ring; if (R) { R.landed = t; nhOf().rings.push(R); nhHarms('leap', (x, y) => R.holds(Math.round(x), Math.round(y)), this.x, this.y); this.ring = null; } vgShakes(1, 90); this.falls(); break;
      }
      case 'fallen': if (ms >= 700 + 3 * NH_STEP) this.until = t; break;
    }
  }
  draw(ctx) { if (this.does !== 'waits' && this.does !== 'climbs') this.shown(ctx); }                                       // (or he is still behind the parapet: nhFloor)
  shown(ctx) {
    const ms = cb.g - this.since, x = Math.round(this.x), y = Math.round(this.y), i = this.does === 'stands' ? Math.floor((ms + this.spot[0] * 7) / 420) % 2 : this.does === 'jumps' ? 6 + Math.min(2, Math.floor(ms / 130)) : this.does === 'leaps' ? 6 + Math.min(2, Math.floor(ms * 3 / this.long)) : this.does === 'fallen' ? ms < 700 ? 9 + Math.min(2, Math.floor(ms / NH_STEP)) : Math.min(14, 12 + Math.floor((ms - 700) / NH_STEP)) : 2 + Math.floor(ms / NH_STEP) % 4;
    if (this.does !== 'climbs' && !(this.does === 'fallen' && ms >= 700)) groundShadow(ctx, x, y, 5.5, 2); if (cb.g < this.flash) bwLit(ctx, NH_PIC.soldier, i, this.dir, 38, 38, x - 19, y - 30 - this.up); else blit(ctx, NH_PIC.soldier, i * 38, this.dir * 38, 38, 38, x - 19, y - 30 - this.up);
  }
}
const nhFree = () => { const e = nhIt(), h = cb.hero; return !e || e.dead || e.outside || Math.hypot(e.x - h.x, e.y - h.y) > (cbMelee() ? 44 : 112); };          // (he himself comes first, if he is near enough)
class NhLadder {                                       // it comes up against the wall in one of the gaps, and so many climb up it; whoever strikes at the parapet there pushes it off, and those who are still on it with it
  constructor(stretch, spots) {
    Object.assign(this, { rampart: 'ladder', ground: true, stretch, x: nhX(stretch), y: NH_EDGE + 2, does: 'hits', since: cb.g, stays: 831 + 736 * spots.length + 356, flash: 0 }); bdAdd(this); this.men = spots.map((p, i) => new NhSoldier(stretch, p, 831 + 736 * i)); vgShakes(1, 100);
  }
  near(x) { return this.does === 'goes' ? { x: -999, y: -999 } : { x: bdHeld(x, this.x - 8, this.x + 8), y: this.y }; }     // (he reaches over the parapet)
  aims() { return this.does !== 'goes' && nhFree(); }
  struck() { if (this.does !== 'goes') { this.flash = cb.g + 66; this.goes(true); } }
  goes(pushed = false) { if (this.does === 'goes') return; this.does = 'goes'; this.since = cb.g; if (pushed) { vgShakes(2, 160); for (const s of this.men) if (s.does === 'waits' || s.does === 'climbs') s.callsOff(); } }
  callsOff() { this.goes(true); }
  update() { const ms = cb.g - this.since; if (this.does === 'hits' && ms >= 2 * NH_STEP) this.does = 'stands'; else if (this.does === 'stands' && ms >= this.stays) this.goes(); else if (this.does === 'goes' && ms >= 400) this.until = cb.g; }
  shown(ctx) { const ms = cb.g - this.since, i = this.does === 'hits' ? Math.floor(ms / NH_STEP) : this.does === 'stands' ? 2 : Math.min(6, 3 + Math.floor(ms / 100)); if (cb.g < this.flash) bwLit(ctx, NH_PIC.ladder, i, 0, 24, 44, this.x - 12, NH_SILL - 16); else blit(ctx, NH_PIC.ladder, i * 24, 0, 24, 44, this.x - 12, NH_SILL - 16); }
}
class NhRain {                                         // arrows, on every other square of the floor; the next time on the others. None where somebody of ours holds the wall
  constructor([volleys, warns, every]) { Object.assign(this, { rampart: 'rain', over: true, volleys, warns, every, born: cb.g, odd: Math.random() < 0.5 ? 1 : 0, down: {} }); bdAdd(this); }
  squares(v) { if (this.down[v]) return this.down[v]; const out = []; for (let c = 0; c < NH_MANY; c++) if (!nhOf().held[c]) for (let r = 0; r < 8; r++) if ((c + r + v + this.odd) % 2 === 0) out.push([nhX(c), 106 + r * 25]); return out; }
  callsOff() { this.until = cb.g; }
  warned() { const ms = cb.g - this.born, out = []; for (let v = 0; v < this.volleys; v++) if (!this.down[v] && ms >= v * this.every) out.push([bdHeld((ms - v * this.every) / this.warns, 0, 1), this.squares(v)]); return out; }          // what is still to come down: how soon, and where
  update() {
    const ms = cb.g - this.born; for (let v = 0; v < this.volleys; v++) if (!this.down[v] && ms >= v * this.every + this.warns) {
      const those = this.down[v] = this.squares(v), h = cb.hero; vgShakes(2, 110); nhHarms('rain', (x, y) => those.some(q => nhOnSquare(q, x, y)), h.x, h.y - 8); for (const s of nhMen()) if (those.some(q => nhOnSquare(q, s.x, s.y))) s.falls();                                        // (nobody has told them to step aside)
    }
    if (ms > this.every * (this.volleys - 1) + this.warns + 880) this.until = cb.g;
  }
  marks(ctx) { const ms = cb.g - this.born; for (let v = 0; v < this.volleys; v++) { const u = ms - v * this.every; if (u >= 0 && u <= this.warns + 70) { const i = u >= this.warns ? 4 : bdHeld(Math.floor(u * 4 / this.warns), 0, 3); for (const [x, y] of this.squares(v)) blit(ctx, NH_PIC.mark, i * 40, 0, 40, 26, x - 20, y - 13); } } }
  draw(ctx) {
    const ms = cb.g - this.born; for (let v = 0; v < this.volleys; v++) {
      const u = ms - v * this.every - this.warns; if (u < -150 || u > 787) continue; const col = u < 0 ? Math.floor(-u / 40) & 1 : u > 617 ? 3 + (u > 702 ? 1 : 0) : 2;
      for (const [x, y] of this.squares(v)) for (let n = 0; n < 3; n++) blit(ctx, NH_PIC.arrow, col * 10, 0, 10, 26, Math.round(x + [-9, 1, 9][n] + Math.round(4 * nhPick(x + n, y + v)) - 2) - 5, Math.round(y + [2, -4, 4][n] + (u < 0 ? u * 0.95 : 0)) - 23);
    }
  }
}
const nhOnSquare = ([sx, sy], x, y) => Math.hypot((x - sx) / 17.6, (y - sy) / 10.9) <= 1;                                   // what it shows is what is hit
class NhGate {                                         // a portcullis, as wide as the wall-walk. It comes down where its teeth have been marked, and nobody gets through it, not even he
  constructor() { Object.assign(this, { rampart: 'gate', x: 120, y: NH_GATE, down: false, gone: null, born: cb.g, bars: Object.assign([-20, NH_GATE, 280, 6], { hall: true }) }); bdAdd(this); }
  sortY() { return this.y; }
  lifts() { if (this.gone !== null) return; this.gone = cb.g; this.down = false; const i = PILLARS.indexOf(this.bars); if (i >= 0) PILLARS.splice(i, 1); }
  callsOff() { this.lifts(); }
  update() {
    if (this.gone !== null) { if (cb.g - this.gone >= 620) this.until = cb.g; return; } if (this.down || cb.g - this.born < 166) return;
    this.down = true; PILLARS.push(this.bars); vgShakes(7, 380); for (let i = 0; i < 6; i++) nhOnce('crash', 40, 26, 20, 22, 6, 70, 20 + 40 * i, this.y + 1);
    for (let i = 0; i < 16; i++) { const j = i >> 1; nhOnce('flag', 36, 48, 18, 38, 8, 62, 8 + 32 * j + i % 2 * 12 + Math.random() * 6 - 3, this.y + (i % 2 ? -15 : 16), (j + i) % 2, false, Math.random() * 60); }              // and to either side of it the flagstones fly out of their beds
    nhGateIsDown();
  }
  draw(ctx) { const k = this.gone === null ? 1 - bdHeld((cb.g - this.born) / 166, 0, 1) ** 2 : ((cb.g - this.gone) / 620) ** 2; blit(ctx, NH_PIC.gate, 0, 0, 240, 74, 0, this.y - 72 - Math.round(260 * k)); }
}
class NhNight {                                        // a piece of the night. It comes down like a sheet; who is under it is a bump with a light in it, and it is thin: three blows
  constructor(x, y) { Object.assign(this, { rampart: 'night', over: true, x: Math.round(x), y: Math.round(y), does: 'falls', since: cb.g }); bdAdd(this); }
  holds(x, y, part = 1) { return Math.hypot((x - this.x) / NH_HALF[0], (y - this.y) / NH_HALF[1]) <= part; }
  opens() { if (this.does === 'opens') return; this.does = 'opens'; this.since = cb.g; this.over = false; this.ground = true; }
  callsOff() { this.opens(); }
  update() { const ms = cb.g - this.since; if (this.does === 'falls' && ms >= 3 * NH_STEP) { this.does = 'lies'; this.since = cb.g; this.over = false; this.ground = true; } else if (this.does === 'opens' && ms >= 4 * NH_STEP) this.until = cb.g; }
  draw(ctx) { const ms = cb.g - this.since, i = this.does === 'falls' ? Math.min(2, Math.floor(ms / NH_STEP)) : this.does === 'lies' ? 3 + Math.floor(ms / 170) % 4 : Math.min(10, 7 + Math.floor(ms / NH_STEP)); blit(ctx, NH_PIC.night, i * 132, 0, 132, 116, this.x - 66, this.y - 74); }
}
class NhFriend {                                       // somebody whom he knows
  constructor(name, x, y, to) { Object.assign(this, { rampart: 'friend', who: nhWho(name), x, y, to, there: null }); bdAdd(this); }
  sortY() { return this.y; }
  update(step) {
    if (this.there !== null) return; const d = this.y - this.to; this.y -= Math.min(d, NH_RUNS * step); if (d <= NH_RUNS * step) { this.y = this.to; this.there = cb.g; }
    for (const s of nhMen()) if (Math.abs(s.x - this.x) < 13 && Math.abs(s.y - this.y) < 9) s.falls();                      // they don't go round anybody
  }
  draw(ctx) {
    const P = this.who, A = P.anims, a = this.there === null ? A.run ?? A.walk ?? A.idle : A.idle, [w, h] = P.frame, x = Math.round(this.x), y = Math.round(this.y); groundShadow(ctx, x, y); blit(ctx, P.sheet, Math.floor(cb.g / (this.there === null ? 60 : a[2])) % a[1] * w, (a[0] + Math.max(0, P.dirs.indexOf('up'))) * h, w, h, x - P.anchor[0], y - P.anchor[1]);
  }
}
class NhPair {                                         // two who have come. With them there is a fire in the gap and a flag on the parapet, and nothing gets over the wall there, and no arrow comes down behind them
  constructor(stretch) {
    const x = bdHeld(nhX(stretch), 25, 212); Object.assign(this, { rampart: 'pair', ground: true, stretch, x: nhX(stretch), up: null, flares: -1e9, two: NH_PAIRS[stretch].map((name, i) => new NhFriend(name, x - 9 + 18 * i, 322 + 26 * i, 85 + 3 * i)) }); bdAdd(this);
  }
  update() { if (this.up !== null || this.two.some(f => f.there === null)) return; this.up = cb.g; const e = nhIt(); if (e && !e.scripted && !e.dead) ldSays(this.x, 30, NH_THEY_SAY[this.stretch], 1100, true); nhHeldNow(this.stretch); }       // (at the end he has something to say himself)
  shown(ctx) {
    if (this.up === null) return; const t = cb.g, ms = t - this.up, i = ms < 120 ? 0 : ms < 370 ? Math.min(3, 1 + Math.floor((ms - 120) / NH_STEP)) : t - this.flares < 300 ? 3 : 4 + Math.floor(ms / 90) % 6;
    blit(ctx, NH_PIC.pennant, Math.floor(t / 130) % 4 * 22, this.stretch * 34, 22, 34, this.x + 12, NH_SILL - 43); blit(ctx, NH_PIC.fire, i * 26, 0, 26, 38, this.x - 13, NH_SILL - 35);
  }
}
class NhShard {                                        // of his horn
  constructor(x, y, floor, row, far = 34) { const [ux, uy] = bkToward(Math.random() * 360), r = far * (0.5 + Math.random() * 0.7); Object.assign(this, { rampart: 'shard', over: true, from: [x, floor], top: Math.max(0, floor - y), out: [ux * r, uy * r], long: 430 + Math.random() * 190, row, born: cb.g }); bdAdd(this); this.until = cb.g + this.long + 2100; }
  update() { if (this.over && cb.g - this.born >= this.long) { this.over = false; this.ground = true; } }
  draw(ctx) {
    const ms = cb.g - this.born, k = bdHeld(ms / this.long, 0, 1), b = bdHeld((ms - this.long) / 170, 0, 1); if (ms > this.long + 1700 && Math.floor(ms / 60) % 2) return;                                                              // it hops once
    blit(ctx, NH_PIC.shard, (k < 1 ? Math.floor(ms / 60) % 4 : this.row % 4) * 16, this.row * 16, 16, 16, Math.round(this.from[0] + this.out[0] * (k + 0.18 * b)) - 8, Math.round(this.from[1] + this.out[1] * (k + 0.18 * b) - this.top * (1 - k * k) - 48 * k * (1 - k) - 20 * b * (1 - b)) - 8);
  }
}

// ---- how it goes on
function nhStart(e, A) {
  const K = nhOf(), a = e.act = { kind: 'rampart', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true }; if (!K.on) { nhBegins(e, a); return; } if (nhHalf(e) && !K.roused) { K.roused = true; K.turn = 0; }                                // the second half begins with the night
  const turns = NH_TURNS[nhHalf(e)], id = turns[K.turn++ % turns.length]; nhGoesOn(e, a, id.replace('!', ''), id.endsWith('!') && !nhAllHeld());                                                                   // (when they are all held, there is no place for him out there)
}
function nhEnter(e, a, st) { const K = nhOf(); a.st = st; a.g0 = cb.g; a.did = false; e.since = cb.g; e.away = false; e.outside = K.beyond || K.crosses || st === 'waits' || st === 'ends'; }
function nhInto(e, st) { const a = nhAct(e) ?? (e.act = { kind: 'rampart', A: nhMove('in'), g0: cb.g, hit: Infinity, x: e.x, y: e.y, struck: true }); a.end = Infinity; a.rest = undefined; nhEnter(e, a, st); }                  // whatever he was about to do
function nhRests(e, a, ms = BOSSES[e.boss].rest[nhHalf(e)]) { e.outside = nhOf().beyond; a.end = cb.g; a.rest = ms; }
const nhFaces = e => { e.aim = bkSees(e, cb.hero.x, cb.hero.y); };
function nhBegins(e, a) {                              // the top of Wickhaven's wall. (There are no broken columns: only the parapet, and the step before it)
  const K = nhOf(); K.on = true; K.rings = []; [e.x, e.y] = NH_BEGINS; e.aim = 90; ssTurned(e); PILLARS.length = 0; PILLARS.push(Object.assign([-20, NH_EDGE, 280, 130], { hall: true })); a.id = 'in'; a.A = { id: 'begins', name: 'The Night Herald' };
  bdAdd({ rampart: 'air', ground: true, update: step => nhLives(e, step) }); bdAdd({ rampart: 'bump', sortY: () => cb.hero.y, draw: nhBump }); nhEnter(e, a, 'waits');
}
function nhLives(e, step) {                            // whatever he does
  const K = nhOf(); K.rings = K.rings.filter(r => cb.g - r.landed < 60); if (e.dead) return; if (!e.scripted) e.hp = Math.max(e.hp, NH_LEAST); if (K.beyond && !e.act) e.y = Math.max(NH_OVERLOOKS, e.y - 0.07 * step); nhUnder(e, step); nhLeaps(); if (!e.scripted && e.hp <= NH_LEAST && !K.inside) nhEnds(e);
}
function nhOff() {                                     // what he was about to do is off, and what they were about to do
  const K = nhOf(); K.mark = null; K.leapers = []; for (const kind of ['rain', 'gate', 'night']) for (const o of nhAll(kind)) o.callsOff(); for (const s of nhAll('sound')) s.until = cb.g; nhUncovers();
}
function nhGoesOn(e, a, id, out) {
  const K = nhOf(), h = cb.hero; a.id = id; a.A = nhMove(id); K.mark = null; K.order = null; K.word = -1;
  if (id === 'keeper') nhGoes(e, a, nhAway(e, 84), 'level'); else if (id === 'gate') nhGoes(e, a, [bdHeld(h.x + (h.x < 120 ? 46 : -46), 60, 180), 140], 'hand_up'); else if (id === 'night') nhGoes(e, a, nhAway(e, 70), 'night_up'); else nhGoes(e, a, nhPlace(e, out), 'breath', out);
  if (nhFirst(id)) cbLog({ in: 'He blows, and all of them wait for the word. Strike him while he does', rain: 'Fall like rain: none behind a stretch that is held', him: 'Fall on him: those who stand there first, and one after another', keeper: 'Three blasts, and there is a hole in each', gate: 'The gate falls. Be on his side of it', night: 'A piece of the night comes down' }[id]);
}
function nhPlace(e, out) {                             // over a stretch that nobody holds, not beside Lio, and not where he has just been
  const K = nhOf(), h = cb.hero; let best = 0, least = Infinity; for (const i of nhAllHeld() ? K.held.keys() : nhOpen()) { const bad = (out ? i === 0 || i === NH_MANY - 1 ? 60 : 0 : Math.abs(Math.abs(nhX(i) - h.x) - 112)) + Math.random() * 34 + (i === K.called ? 60 : 0); if (bad < least) { least = bad; best = i; } }
  K.called = best; return out ? [bdHeld(nhX(best), 28, 212), NH_BEYOND] : [nhX(best), 144 + Math.random() * 12];
}
function nhAway(e, far) {                              // he stays where he is if there is room between them
  const h = cb.hero, [x0, y0, x1, y1] = NH_ROOM; if (!nhOf().beyond && lcFar(e.x, e.y, h.x, h.y) >= far) return [e.x, e.y]; let best = [e.x, e.y], least = Infinity;
  for (let i = 0; i < 12; i++) { const p = [x0 + Math.random() * (x1 - x0), y0 + Math.random() * (y1 - y0)], bad = Math.abs(lcFar(...p, h.x, h.y) - far - 26) + Math.hypot(p[0] - e.x, p[1] - e.y) * 0.12 + (p[1] > h.y ? 40 : 0); if (bad < least) { least = bad; best = p; } } return best;                                          // (and not before him: one wouldn't see him)
}
function nhGoes(e, a, to, then, out = false) {
  const K = nhOf(); K.from = [e.x, e.y]; K.out = out; K.crosses = K.beyond !== out; K.goal = (out ? to : avKept(then === 'back_windup' ? NH_NEAR : NH_ROOM, ...to)).map(Math.round); K.then = then; K.right = K.goal[0] < 120; const d = Math.hypot(K.goal[0] - e.x, K.goal[1] - e.y); if (!K.crosses && d < 7) { nhArrives(e, a); return; }
  K.long = 300 + d * (nhHalf(e) ? 4.4 : 5.1); if (K.crosses) K.long = Math.max(K.long, NH_CROSSES[nhHalf(e)]); nhEnter(e, a, 'glides'); e.aim = glDir(Math.atan2(K.goal[1] - e.y, K.goal[0] - e.x) * 180 / Math.PI) * 45;
}
function nhFlies(e, a, ms) {
  const K = nhOf(), k = bdHeld(ms / K.long, 0, 1), q = k * k * (3 - 2 * k); [e.x, e.y] = [0, 1].map(i => Math.round(K.from[i] + (K.goal[i] - K.from[i]) * q)); if (K.crosses) { e.gbLift = Math.round(NH_OVER * 4 * k * (1 - k)); if (k >= 0.5) K.beyond = K.out; }                                       // over the wall: and as he is higher than it he is on its other side
  if (K.long - ms < 260) { if (K.then === 'breath') e.aim = K.right ? 315 : 225; else nhFaces(e); } if (k >= 1) nhArrives(e, a);                                                                                         // (he comes round before he is there)
}
function nhArrives(e, a) {
  const K = nhOf(); e.gbLift = 0; if (K.crosses) K.beyond = K.out; K.crosses = false; if (K.then === 'rest') { nhRests(e, a); return; } if (K.then === 'breath') e.aim = K.right ? 315 : 225; nhEnter(e, a, K.then); if (['hand_up', 'night_up', 'back_windup'].includes(K.then)) nhSpeaks(e, a);                                     // (to blow: his back to us, and his horn over the wall)
}
const nhBeside = e => [e.x + NH_BESIDE[0] * (nhOf().right ? 1 : -1), e.y + NH_BESIDE[1]];                                   // beside his chest, on bare stone
function nhSpeaks(e, a) { const K = nhOf(); K.order = new NhOrder(NH_ORDERS[a.id], nhBeside(e), K.right); K.order.says(); }          // what he does himself he says, too

// ---- his orders
function nhBlows(e, a, ms) {
  const K = nhOf(), words = NH_ORDERS[a.id], i = Math.floor(ms / nhFor(e, 'words'));
  if (i > K.word) { if (i >= words.length) { K.order?.goes(); nhEnter(e, a, 'heard'); nhCarriedOut(e, a); return; } K.word = i; nhWord(e, a); } if (K.word === 0 && nhAllHeld() && ms >= 511) { nhBreaksOff(e); nhFlare(); cbLog('Six races blow back'); }                                                                       // there are six of them, and they are louder
}
function nhWord(e, a) {                                // it stands there, and it runs over the floor
  const K = nhOf(); K.order ??= new NhOrder(NH_ORDERS[a.id], nhBell(e, 'word', 1), K.right); K.order.says(); nhHears(e.x); if (!K.beyond) new NhSound(e.x, e.y, 'ring'); nhOnce('sound', 30, 30, 15, 15, 3, 70, ...nhBell(e, 'word', 0), e.view ?? 2, true); vgShakes(1, 130);
}
function nhCarriedOut(e, a) { if (a.id === 'in') nhFallIn(e); else if (a.id === 'rain') new NhRain(NH_VOLLEYS[nhHalf(e)]); else nhOnHim(NH_LEAPERS[nhHalf(e)]); }                                                           // they have heard all of it
function nhFallIn(e) {
  const K = nhOf(), all = nhAll('soldier'), free = NH_SPOTS.filter(p => all.every(s => s.does === 'fallen' || Math.hypot(s.spot[0] - p[0], s.spot[1] - p[1]) > 8)); let gaps = nhShuffled(nhOpen().filter(i => nhAll('ladder').every(l => l.stretch !== i))), room = NH_MOST - nhMen('waits', 'climbs', 'jumps', 'runs', 'stands').length;
  if (K.beyond && gaps.length > 2) gaps = gaps.filter(i => i !== nhStretch(e.x));                                           // not where he hangs
  for (const i of gaps.slice(0, NH_LADDERS[nhHalf(e)])) { const near = p => Math.hypot(p[0] - nhX(i), p[1] - 100); free.sort((p, q) => near(p) - near(q)); const n = Math.min(NH_CLIMB[nhHalf(e)], room, free.length); if (n > 0) { new NhLadder(i, free.splice(0, n)); room -= n; } }
}
function nhOnHim(least, late = 0) {                    // those who stand there, the nearest first; and if they are too few, more of them come over the wall
  const K = nhOf(), h = cb.hero, half = nhHalf(nhIt()), every = half ? 321 : 392, far = s => Math.hypot(s.x - h.x, s.y - h.y); let n = 0; for (const s of nhMen().sort((p, q) => far(p) - far(q)).slice(0, 7)) K.leapers.push([s, cb.g + 309 + late + every * n++]);
  const gaps = nhShuffled(nhOpen()); for (; n < least && gaps.length; n++) new NhSoldier(gaps[n % gaps.length], [h.x, h.y], Math.max(0, every * n - 166), { over_: true, long: half ? 665 : 736 });
}
function nhLeaps() { const K = nhOf(), h = cb.hero; for (const q of K.leapers.filter(l => cb.g >= l[1])) { K.leapers.splice(K.leapers.indexOf(q), 1); const s = q[0]; if (s.ready() && s.until > cb.g) s.leaps(bdAhead(h, 261), bdHeld(392 + 2.26 * Math.hypot(s.x - h.x, s.y - h.y), 475, 808)); } }
function nhBreaksOff(e) {                              // all that they have heard is "fall"
  const K = nhOf(), at = nhBell(e, 'word', 1); K.broken++; K.open = cb.g + NH_OWN.broken[0] + NH_REELS[K.word <= 0 ? 0 : 1]; K.order?.falls(e.y + 6); K.order = null; nhOff(); for (const l of nhAll('ladder')) l.callsOff(); for (const s of nhAll('soldier')) s.falls(1 + Math.hypot(s.x - e.x, s.y - e.y) * 2.2);
  nhTopples(e.x); for (const row of [5, 1, 2]) new NhShard(...at, e.y + 4, row); vgShakes(5, 300); nhLoses(e, NH_BROKEN, e.x, e.y - 66); nhInto(e, 'broken'); const near = nhOpen().sort((p, q) => Math.abs(nhX(p) - e.x) - Math.abs(nhX(q) - e.x))[0]; if (near !== undefined) nhCome(near);
  if (K.broken === 1) { ldSays(120, 266, "I'M NOT HOLDING IT ALONE.", 1100, true); cbLog('All they have heard is "Fall…". And they do'); }
}
function nhCome(stretch) { const K = nhOf(); K.held[stretch] = true; K.pairs.push(new NhPair(stretch)); cbLog(`${NH_PAIRS[stretch].join(' and ')} hold the wall now (${K.pairs.length} of 6)`); }
function nhHeldNow(stretch) {                          // they are there. Behind two stretches that are held somebody great looks over the wall
  for (const l of nhAll('ladder')) if (l.stretch === stretch) l.goes(true); const up = nhOf().pairs.filter(p => p.up !== null).map(p => p.stretch); NH_GREAT.forEach((g, i) => { if (up.includes(g[3]) && up.includes(g[4])) nhRises(i); });
}
function nhFlare() { for (const p of nhOf().pairs) p.flares = cb.g; new NhSound(120, 96, 'push', { kind: true, fast: 0.278, most: 190 }); vgShakes(3, 260); }
function nhFallsBack(e, a) {                           // he has come to himself again, and goes for Lio. (Not before him: one wouldn't see him)
  const h = cb.hero, K = nhOf(); a.id = 'back'; a.A = { ...nhMove('in'), name: 'Fall Back' }; K.mark = null; let best = [e.x, e.y], least = Infinity;
  for (let i = 0; i < 12; i++) { const [ux, uy] = bkToward(i * 30), p = [h.x + ux * NH_BY, h.y + uy * NH_BY], q = avKept(NH_NEAR, ...p), bad = Math.hypot(q[0] - e.x, q[1] - e.y) + 3 * Math.hypot(p[0] - q[0], p[1] - q[1]) + (q[1] > h.y + 6 ? 50 : 0); if (bad < least) { least = bad; best = q; } }
  nhGoes(e, a, best, 'back_windup'); if (nhFirst('back')) cbLog('His horn is free now, and he is angry: he swings it like a club');
}
function nhAimsIt(e, k) {                              // a red fan that goes round with him, and then it stays
  const K = nhOf(); if (k < 0.55 || !K.mark) { K.way = nhToHim(e); nhFaces(e); const deg = Math.atan2(K.way[1], K.way[0]) * 180 / Math.PI; if (!K.mark || Math.abs(angDiff(deg, K.mark.deg)) > 3) K.mark = Object.assign(kgFan(e.x, e.y, NH_SWINGS, deg, NH_ROUND), { deg }); } K.mark.fill = k;
}
function nhSwings(e) {                                 // it doesn't ask whom it meets
  const K = nhOf(), M = K.mark, holds = (x, y) => M.holds(Math.round(x), Math.round(y)); M.landed = cb.g; vgShakes(3, 200); nhHarms('back', holds, e.x, e.y); for (const s of nhMen()) if (holds(s.x, s.y)) s.falls();
  const deg = Math.atan2(K.way[1], K.way[0]) * 180 / Math.PI; for (let i = 0; i < 6; i++) { const [ux, uy] = bkToward(deg + 80 - 32 * i); nhOnce('crash', 40, 26, 20, 22, 6, 70, e.x + ux * 54, e.y + uy * 54, 0, false, 14 * i); }                               // from his right to his left
}
function nhLeaves(e, a) { nhGoes(e, a, [cb.hero.x < 120 ? NH_ROOM[2] : NH_ROOM[0], NH_ROOM[1] + Math.random() * 60], 'rest'); }             // and off he goes, to the other side

// ---- The Keeper Falls
const nhToHim = e => { const h = cb.hero, d = Math.hypot(h.x - e.x, (h.y - e.y) / BK_FLAT) || 1; return [(h.x - e.x) / d, (h.y - e.y) / BK_FLAT / d]; };
function nhLevels(e, k) {                              // it goes round to him, and then it stays
  const K = nhOf(); if (k < 0.8 || !K.mark) { K.way = nhToHim(e); nhFaces(e); const deg = Math.atan2(K.way[1], K.way[0]) * 180 / Math.PI; if (!K.mark || Math.abs(angDiff(deg, K.mark.deg)) > 3) K.mark = Object.assign(kgFan(e.x, e.y, 74, deg, NH_WIDE), { deg }); } K.mark.fill = k;
}
function nhBlasts(e, a, ms) {
  const K = nhOf(), i = Math.floor(ms / nhFor(e, 'blasts')); if (i <= K.word) return; if (i >= 3) { K.order?.goes(); nhEnter(e, a, 'spent'); return; } K.word = i; if (i > 0) { K.way = nhToHim(e); nhFaces(e); }
  K.order ??= new NhOrder(NH_ORDERS.keeper, nhBeside(e), K.right); K.order.says(); const rad = Math.PI / 180; new NhSound(e.x, e.y, 'wave', { way: K.way, wide: NH_WIDE * rad, gap: NH_HOLES[i] * rad * (K.turn % 2 ? -1 : 1), hole: NH_HOLE * rad, fast: nhHalf(e) ? 0.141 : 0.126, most: 250, loud: true });
  nhOnce('sound', 30, 30, 15, 15, 3, 70, ...nhBell(e, 'blast', 0), e.view ?? 2, true); vgShakes(3, 180);
}

// ---- The Gate Falls
function nhGateIsDown() {
  const K = nhOf(), h = cb.hero; if (K.mark) K.mark.landed = cb.g; K.order?.goes(); for (const s of nhMen()) if (Math.abs(s.y - NH_GATE) <= NH_TEETH) s.falls(); const back = h.y <= NH_GATE; nhHarms('gate', (x, y) => Math.abs(y - NH_GATE) <= NH_TEETH, h.x, NH_GATE + (back ? 2 : -2)); if (Math.abs(h.y - NH_GATE) < 11) h.y = NH_GATE + (back ? -11 : 5);          // to the side on which he is
}
function nhGateStands(e, a) {
  const K = nhOf(); if (cb.hero.y < NH_GATE) { nhEnter(e, a, 'shut_in'); if (nhFirst('shut_in')) cbLog('He has shut himself in with Lio'); return; }                                                                 // or not: and nobody disturbs him
  a.id = NH_BEHIND[K.behind++ % 3]; K.order = null; K.right = e.x < 120; e.aim = K.right ? 315 : 225; nhEnter(e, a, 'breath');
}

// ---- Night Falls
const nhPiece = () => nhPiece.mark ??= avMark([120 - NH_HALF[0], 150 - NH_HALF[1], 120 + NH_HALF[0], 150 + NH_HALF[1]], (x, y) => Math.hypot((x - 120) / NH_HALF[0], (y - 150) / NH_HALF[1]) <= 1, (x, y, k) => Math.hypot((x - 120) / NH_HALF[0], (y - 150) / NH_HALF[1]) >= 1 - k);          // it follows him: so it is made once, and moved
function nhFollows([x, y]) { const M = nhPiece(); x = Math.round(x); y = Math.round(y); return { x, y, fill: 0, landed: null, holds: (px, py) => Math.hypot((px - x) / NH_HALF[0], (py - y) / NH_HALF[1]) <= 1, draw(ctx) { M.fill = this.fill; M.landed = this.landed; ctx.save(); ctx.translate(x - 120, y - 150); M.draw(ctx); ctx.restore(); } }; }
function nhUnder(e, step) {                            // it has come down. Who is under it goes slowly, and cuts himself out
  const K = nhOf(), N = K.night, h = cb.hero; if (!N || N.until <= cb.g) return;
  if (N.does === 'lies' && K.covered === null) {
    K.covered = cb.g; if (K.mark) K.mark.landed = cb.g; vgShakes(3, 220); for (const s of nhMen()) if (N.holds(s.x, s.y)) s.callsOff(); if (N.holds(h.x, h.y) && cb.g - cb.lastStep > cbMoves().step.untouchable_ms && !e.scripted && !ssAloft(h) && !h.held) nhCovers(h);
  }
  if (!K.inside) { if (K.covered !== null && cb.g - K.covered > 900) N.opens(); return; } const by = K.inside, [mx, my] = cb.move; let dx = by.x + mx * NH_CREEPS * step - N.x, dy = by.y + 2 + my * NH_CREEPS * step - N.y; const far = Math.hypot(dx / NH_HALF[0], dy / NH_HALF[1]); if (far > 0.84) { dx *= 0.84 / far; dy *= 0.84 / far; }
  [by.x, by.y] = avKept([14, 98, 226, 292], N.x + dx, N.y + dy); by.y -= 2; if (K.cuts >= NH_CUTS || cb.g - K.covered > NH_COVERED) { N.opens(); nhUncovers(); }
}
function nhCovers(h) {
  const K = nhOf(), by = { x: h.x, y: h.y - 2, cuts: () => { if (cb.g - K.cutAt < 120) return; K.cutAt = cb.g; K.cuts++; vgShakes(2, 110); cbImpact('slash-hit', h.x, h.y - 10); } }; K.inside = by; K.cuts = 0; K.cutAt = cb.g;
  Object.assign(h, { held: { by, until: Infinity }, hidden: { from: 0, to: Infinity }, seq: null, slide: null, knock: null, toss: null, ride: null }); cb.charging = cb.down = null; cb.queued = false; cb.combo = 0; h.busyUntil = cb.g; nhOnHim(3, 500); if (nhFirst('under')) cbLog('He is under it. It is thin: three blows');                                               // (he has a moment)
}
function nhUncovers() { const K = nhOf(), h = cb.hero; if (!K.inside) return; K.inside = null; h.held = h.hidden = h.knock = h.toss = null; h.inv = Math.max(h.inv, cb.g + 450); cb.stepFrom = null; }

// ---- one step of a move; at its end he rests (gbStep)
function nhStepOn(e) {
  const a = e.act, K = nhOf(), h = cb.hero, ms = cb.g - a.g0, over = ms >= nhFor(e, a.st), k = bdHeld(ms / nhFor(e, a.st), 0, 1), next = st => nhEnter(e, a, st);
  switch (a.st) {
    case 'waits':
      for (let i = 0; i < 3; i++) if (ms >= 250 + 1050 * i && nhFirst('says' + i)) { nhTells(['THE KEEPER FALLS.', 'THE LIGHT FALLS.', 'IT ALWAYS FALLS.'][i], 120, 100, 980); nhHears(e.x); } if (over) { ldSays(120, 266, 'NOT THIS TIME.', 800, true); cbLog('"The Keeper falls. The light falls. It always falls."'); nhRests(e, a, 260); } break;
    case 'glides': nhFlies(e, a, ms); break;
    case 'breath': if (over) { K.word = -1; K.order = null; next('words'); } break;
    case 'words': nhBlows(e, a, ms); break;
    case 'heard': if (over) next('lowers'); break;
    case 'lowers': if (over) { K.gate?.lifts(); nhRests(e, a, K.beyond ? NH_LOOKS_ON[a.id] : undefined); } break;
    case 'broken': if (over) next('reel'); break;
    case 'reel': if (cb.g >= K.open) nhFallsBack(e, a); break;
    case 'back_windup': nhAimsIt(e, k); if (over) { next('back'); K.order?.says(); } break;
    case 'back': if (!a.did && ms >= NH_STEP) { a.did = true; nhSwings(e); } if (over) { K.order?.goes(); nhLeaves(e, a); } break;
    case 'level': nhLevels(e, k); if (over) { K.mark.landed = cb.g; K.word = -1; K.order = null; next('blasts'); } break;
    case 'blasts': nhBlasts(e, a, ms); break;
    case 'spent': if (over) nhRests(e, a); break;
    case 'hand_up': K.mark ??= avLane(0, NH_GATE, 240, NH_GATE, NH_TEETH / LC_LEAN); K.mark.fill = k; if (over) { next('hand_down'); K.order?.says(); } break;
    case 'hand_down': if (!a.did && ms >= NH_STEP) { a.did = true; K.gate = new NhGate(); } if (over && K.gate?.down) nhGateStands(e, a); break;
    case 'shut_in': nhFaces(e); if (over) { K.gate?.lifts(); nhFallsBack(e, a); } break;
    case 'night_up': if (k < 0.74 || !K.mark) K.mark = nhFollows(avKept([40, 128, 200, 276], ...bdAhead(h, 119))); K.mark.fill = k; nhFaces(e); if (over) { next('night_down'); K.order?.says(); } break;                                              // it follows him, and then it doesn't
    case 'night_down': if (!a.did && ms >= NH_STEP) { a.did = true; K.night = new NhNight(K.mark.x, K.mark.y); K.covered = null; } if (over) { K.order?.goes(); nhRests(e, a); } break;
    case 'ends': nhEndsSo(e, a, ms); break;
  }
}
const nhBlown = (ms, whole, more) => ms < NH_STEP * 2 ? Math.floor(ms / NH_STEP) : more && ms >= whole - 100 ? 4 : 2 + Math.floor(ms / NH_STEP) % 2;          // a word: past its mark, on it, and it trembles as long as it sounds; and a breath before the next
function nhPose(e, a, t = cb.g) {                      // which of his drawings is up: [action, drawing]
  const A = BOSSES[e.boss].anims, loops = (act, ms) => { const [, n, d] = A[act]; return [act, Math.floor(ms / d) % n]; }; if (!a?.st) return loops('idle', Math.max(0, t - (e.since ?? 0))); const [, , act, seen] = NH_OWN[a.st], ms = Math.max(0, t - a.g0), K = nhOf(), T = NH_ENDS;
  if (a.st === 'words') { const all = nhFor(e, 'words'); return ['word', nhBlown(ms % all, all, K.word + 1 < NH_ORDERS[a.id].length)]; } if (a.st === 'blasts') return ['blast', Math.min(3, Math.floor(ms % nhFor(e, 'blasts') / NH_STEP))];
  if (a.st === 'ends') return ms < T[0] ? loops('glide', ms) : ms < T[1] ? ['last', nhBlown((ms - T[0]) % 900, 900, K.word < 2)] : ms < T[2] ? ['shatter', Math.min(4, Math.floor((ms - T[1]) / NH_STEP))] : ms < T[3] ? loops('ask', ms - T[2]) : ['death', Math.min(13, Math.floor((ms - T[3]) / NH_STEP))];
  return seen ? [act, seen[bdHeld(Math.floor(ms / nhFor(e, a.st) * seen.length), 0, seen.length - 1)]] : loops(act, ms);
}

// ---- the end: it doesn't fall
function nhEnds(e) {
  const K = nhOf(), a0 = nhAct(e); if (a0?.st === 'words') K.order?.falls(e.y + 6); else K.order?.goes(); K.last = true; nhOff(); e.scripted = true; e.hp = 0; e.venom = e.burn = e.chill = e.static = e.dazzleUntil = 0; e.frozenUntil = e.stunUntil = e.pinnedUntil = e.statueUntil = 0;
  for (const l of nhAll('ladder')) l.goes(true); for (const s of nhAll('soldier')) s.falls(1 + Math.hypot(s.x - e.x, s.y - e.y) * 2); K.from = [e.x, e.y]; K.goal = [120, 156]; K.word = -1; K.order = null; K.crosses = false; K.beyond = false; e.gbLift = 0; nhInto(e, 'ends'); e.act.A = { id: 'last', name: 'It always falls' };
  e.aim = Math.hypot(e.x - 120, e.y - 156) > 4 ? glDir(Math.atan2(156 - e.y, 120 - e.x) * 180 / Math.PI) * 45 : 90; cbLog('He says it once more');
}
function nhEndsSo(e, a, ms) {
  const K = nhOf(), T = NH_ENDS, h = cb.hero; if (ms < T[0]) { const k = bdHeld(ms / T[0], 0, 1), q = k * k * (3 - 2 * k); [e.x, e.y] = [0, 1].map(i => Math.round(K.from[i] + (K.goal[i] - K.from[i]) * q)); if (ms > T[0] - 260) e.aim = 90; return; } [e.x, e.y] = K.goal; e.aim = 90;
  if (ms < T[1]) {                                     // it always falls
    const i = Math.floor((ms - T[0]) / 900); if (i <= K.word || i > 2) return; K.word = i; K.order ??= new NhOrder(NH_ORDERS.last, [e.x + NH_BESIDE[0], e.y + NH_BESIDE[1]], true); K.order.says(); new NhSound(e.x, e.y, 'push', { past: true }); vgShakes(1, 130);
    const those = nhOpen(); for (let n = 0; n < Math.ceil(those.length / (3 - i)); n++) nhCome(those[n]); return;                                                                                                     // and with every word somebody comes
  }
  if (ms < T[2]) { if (nhFirst('bursts')) { nhFlare(); K.order?.falls(e.y + 8); for (let i = 0; i < 15; i++) new NhShard(e.x - 4 + Math.random() * 18, e.y - 60 - Math.random() * 40, e.y + 4, i % 6, 62); nhTopples(e.x); vgShakes(8, 520); cbLog('And his horn bursts'); } return; }
  if (ms < T[3]) { if (ms >= T[2] + 150 && nhFirst('six')) nhTells('SIX RACES...', e.x - 24, e.y - 56, 2300, -1); if (ms >= T[2] + 1250 && nhFirst('together')) nhTells('...TOGETHER?', e.x + 24, e.y - 56, 1200, 1); return; }
  if (ms >= T[3] + 5 * NH_STEP && nhFirst('heap')) vgShakes(3, 220); if (ms >= T[4] - 260 && nhFirst('flick')) { nhTopples(e.x); K.gone = true; nhFlare(); ldSays(h.x, h.y - 58, 'GET USED TO IT.', 1500, true); cbLog('Flick: "Get used to it."'); } if (ms >= T[5]) cbKill(e, {});
}
function nhHeap(ctx, e) { const B = BOSSES[e.boss], c = B.cell, [row, n, , sheet] = B.anims.death; groundShadow(ctx, e.x, e.y, 13, 4); blit(ctx, sheet || B.sheet, (n - 1) * c, (row + (e.view ?? 2)) * c, c, c, Math.round(e.x - B.ax), Math.round(e.y - B.ay)); }                                              // there was nobody in it (cbDrawCleanse)

// ---- how it is seen
function nhFloor(ctx) {                                // the wall, what is behind it, and what is on the floor: under everyone
  const K = cb.rampart; if (!K?.on) return; const t = cb.g, e = nhIt(); blit(ctx, NH_PIC.sky, 0, 0, 240, 76, 0, 0);
  for (let i = 0; i < 13; i++) { const ms = t - K.heard[i], f = nhShown(i), up = ms >= 0 && ms < 180 && f < 4 ? ms < 90 ? 3 : 1 : 0; blit(ctx, NH_PIC.army, f * 28, i * 5 % 6 * 36, 28, 36, i * 20 - 14, NH_SILL - 32 - up); }
  NH_GREAT.forEach(([who, x, y], i) => { if (K.rose[i] === null) return; const P = nhWho(who), [w, h] = P.frame, k = bdHeld((t - K.rose[i]) / 900, 0, 1); blit(ctx, P.sheet, Math.floor(t / 167) % 8 * w, 0, w, h, x - P.anchor[0], Math.round(y + 70 * (1 - k) ** 2 - 5 * Math.sin(k * Math.PI)) - P.anchor[1]); });
  for (const l of nhAll('ladder')) l.shown(ctx); for (const s of nhMen('climbs')) s.shown(ctx); if (K.beyond && e && !e.dead) { K.draws = true; gbDraw(ctx, e); K.draws = false; } blit(ctx, NH_PIC.wall, 0, 0, 240, 304, 0, 0); for (const p of K.pairs) p.shown(ctx);
  for (const r of nhAll('rain')) r.marks(ctx); if (K.mark) K.mark.draw(ctx); for (const s of nhMen('leaps')) s.ring?.draw(ctx); for (const r of K.rings) r.draw(ctx); nhSounds(ctx);
}
const NH_TONES = [[[0.98, 0.95, 0.88], [0.86, 0.72, 0.62], [0.55, 0.36, 0.5]], [[1, 0.93, 0.68], [0.96, 0.72, 0.32], [0.78, 0.46, 0.24]]].map(set => set.map(c => lcHue(...c)));          // what he blows; and what ours do: gold
function nhSounds(ctx) {                               // pixel by pixel: three lines, one behind the other, the first the brightest; they tremble; and before it ends it comes apart (sound.gdshader)
  const those = nhAll('sound'); if (!those.length) return; const p = glPad('nh-sound', 240, 304), d = nhSounds.data ??= p.createImageData(240, 304), px = new Uint32Array(d.data.buffer), beat = Math.floor(cb.g / 66) % 6 * 1.05; px.fill(0);
  for (const s of those) {
    const R = s.radius(), left = 1 - R / s.most, mid = Math.atan2(s.way[1], s.way[0]), tones = NH_TONES[s.kind ? 1 : 0], in2 = Math.max(0, R - 12.5) ** 2, out2 = (R + 3) ** 2, x0 = Math.max(0, Math.floor(s.x - R - 3)), x1 = Math.min(239, Math.ceil(s.x + R + 3)), y0 = Math.max(s.kind ? 0 : NH_EDGE, Math.floor(s.y - (R + 3) * BK_FLAT)), y1 = Math.min(303, Math.ceil(s.y + (R + 3) * BK_FLAT));          // (not up the wall; but ours goes out over all of them)
    for (let y = y0; y <= y1; y++) for (let x = x0, dy = (y + 0.5 - s.y) / BK_FLAT; x <= x1; x++) {
      const dx = x + 0.5 - s.x, q = dx * dx + dy * dy; if (q < in2 || q > out2 || left < 0.22 && (x + y) % 2) continue; const a = Math.atan2(dy, dx), r = Math.sqrt(q); if (s.wide < Math.PI && nhTurned(a - mid) > s.wide) continue; const rim = s.hole ? (nhTurned(a - mid - s.gap) - s.hole) * r : 100; if (rim < 0) continue;
      const w = r + 1.2 * Math.sin(a * 11 + beat) * Math.sin(a * 5 - beat * 2 + 1) - R; if (Math.abs(w) < 1.7 || rim < 2 && r < R && r > R - 9) px[y * 240 + x] = tones[0]; else if (Math.abs(w + 5) < 1.2 && left > 0.12) px[y * 240 + x] = tones[1]; else if (Math.abs(w + 9.5) < 1 && left > 0.3) px[y * 240 + x] = tones[2];
    }
  }
  p.putImageData(d, 0, 0); ctx.drawImage(p.canvas, 0, 0, 240, 304, 0, 0, 240, 304);
}
function nhBump(ctx) { const K = nhOf(), h = cb.hero; if (!K.inside) return; const i = Math.floor(cb.g / 140) % 4, x = Math.round(h.x) - 15, y = Math.round(h.y) - 22; if (K.cuts && cb.g - K.cutAt < 66) bwLit(ctx, NH_PIC.bump, i, 0, 30, 26, x, y); else blit(ctx, NH_PIC.bump, i * 30, 0, 30, 26, x, y); }          // a bump with a light in it

// ---- the demo's Lio: he goes for him as soon as he takes a breath (an order that nobody has seen carried out yet he mostly lets him blow), steps through what he blows, pushes ladders off, and is on his side of the gate
function nhBot(h) {
  const K = cb.rampart, e = K && nhIt(); if (!K?.on || !e || e.dead) return false; const B = K.bot, still = () => { cb.move = [0, 0]; return true; }, st = nhAct(e)?.st ?? 'rest', melee = cbMelee(), back = !!cbMoves().step.backwards, may = () => cb.steps > 0 && cb.g - cb.lastStep > 400;
  if (h.held) { if (cb.g >= cb.botNext) { cb.botNext = cb.g + 300; cbTap(); } return still(); } if (e.scripted || st === 'waits') return still(); if (st !== K.sees) { K.sees = st; if (st === 'breath') B.lets = Math.random() < (B.heard?.[nhAct(e).id] ? 0.34 : 0.65); if (st === 'heard') (B.heard ??= {})[nhAct(e).id] = true; if (st === 'hand_up') B.in = Math.random() < 0.75; }
  const dash = (x, y) => { if (back) { h.aim = Math.atan2(-y, -x) * 180 / Math.PI; h.face = dirOf8(h.aim); cb.move = [0, 0]; } else cb.move = bdUnit(x, y); cbStep(); return true; };                                                                    // that way (the bow's goes backwards)
  for (const s of nhAll('sound')) if (!s.kind && !s.past && s.reaches(h.x, h.y)) { const d = lcFar(s.x, s.y, h.x, h.y) - s.radius(); if (d > 2 && d < 15 && may()) return dash(s.x - h.x, s.y - h.y); }                                                          // through it
  const rains = nhAll('rain').flatMap(r => r.warned()), rings = nhMen('leaps').map(s => s.ring).filter(Boolean), M = K.mark && K.mark.landed === null && st !== 'level' ? K.mark : null, red = (x, y) => rains.some(([, those]) => those.some(q => Math.hypot((x - q[0]) / 21, (y - q[1]) / 14) < 1)) || rings.some(r => r.holds(Math.round(x), Math.round(y))) || !!M && M.holds(Math.round(x), Math.round(y)), shut = (x, y) => blocked(x, y, 5);
  if (st === 'hand_up') { const y = B.in ? 162 : 196; if (B.in ? h.y > 166 : h.y < 190) { cb.move = [0, B.in ? -1 : 1]; return true; } if (Math.abs(h.y - y) < 14 && !B.in) return still(); }
  if (red(h.x, h.y)) {                                 // the nearest place where nothing comes down
    let best = null, least = 1e9; for (let i = 0; i < 24; i++) for (const r of [7, 12, 18, 25, 34, 46, 60]) { const [ux, uy] = uv(i * 15), x = h.x + ux * r, y = h.y + uy * r; if (r < least && !shut(x, y) && !red(x, y)) { least = r; best = [x, y]; } }
    if (best) { cb.move = bdUnit(best[0] - h.x, best[1] - h.y); if (least > 11 && may() && (rains.some(([k]) => k > 0.76) || rings.some(r => r.fill > 0.7 && r.holds(Math.round(h.x), Math.round(h.y))) || M?.fill > 0.86)) return dash(best[0] - h.x, best[1] - h.y); return true; }
  }
  const strikes = (o, reach) => { const dx = o.x - h.x, dy = o.y - h.y, d = Math.hypot(dx, dy); if (d > reach) { const [ux, uy] = bdUnit(dx, dy); cb.move = red(h.x + ux * 9, h.y + uy * 9) ? [0, 0] : [ux, uy]; return true; } cb.move = [0, 0]; h.aim = Math.atan2(dy, dx) * 180 / Math.PI; h.face = dirOf8(h.aim); if (cb.g >= cb.botNext) { cb.botNext = cb.g + 230; cbTap(); } return true; };
  const blows = ['breath', 'words'].includes(st), far = o => Math.hypot(o.x - h.x, o.y - h.y); if (!e.outside && !(blows && B.lets)) { const [ux, uy] = bdUnit(e.x - h.x, e.y - h.y); if (melee && far(e) > 30 && red(h.x + ux * 10, h.y + uy * 10)) return still(); return false; }                                     // (himself: cbBot)
  const l = nhAll('ladder').filter(o => o.does !== 'goes').map(o => o.near(h.x, h.y)).sort((p, q) => far(p) - far(q))[0], s = nhMen().sort((p, q) => far(p) - far(q))[0]; if (l && far(l) < 90) return strikes(l, melee ? 24 : 60); if (s && far(s) < 120) return strikes(s, melee ? 22 : 84);
  const gx = bdHeld(e.x, 40, 200), gy = 158; if (Math.hypot(gx - h.x, gy - h.y) < 12) return still(); const [ux, uy] = bdUnit(gx - h.x, gy - h.y); cb.move = red(h.x + ux * 9, h.y + uy * 9) ? [0, 0] : [ux, uy]; return true;
}
