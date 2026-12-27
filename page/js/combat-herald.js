// Keeper of the Light preview page: the moves of the Night Herald (Chapter 24). The black army lies before Wickhaven, and over it hangs a herald: nobody, in somebody else's arms, with a cock's head and a horn
// that is taller than he is. The one rule: the army does what the horn says, and every order begins with FALL. Fall in: ladders all along the wall; fall to: all who stand in rank swing their spears round at once;
// fall on him: eight at a time come down, one on Lio and seven round him; fall like rain. Whoever strikes him while he blows breaks it off, and all that the army has heard is "fall", and it does: those behind the
// wall, those on it. He reels, and two whom Lio has helped come: one of them holds that stretch of the wall, with a fire and a flag, and throws burning brands over it, and there is no ladder there any more, and no
// arrow; the other fights at Lio's side: he fells whoever stands in rank, pushes ladders off, goes for the Herald as long as he is open, and behind him it is quiet, for a sound breaks at him. With every word a ring
// of sound runs out; one has to step through it. Now and then he blows from beyond the wall, where no blow reaches him. Between his orders he does something himself: five blasts, each with a hole in it; a
// portcullis, again and again; his horn, swung like a club, there and back; and in the second half three pieces of the night. When all six stretches are held he is answered. No blow ends this fight: he says it
// once more, that it always falls, and it doesn't, and his horn bursts; and there was nobody in the robe. The same moves as in the game, with its measures (night_herald.gd, rampart.gd; pictures:
// art/src/handdrawn/herald/things.py). Lio walks here at 64 px a second, there at 76: so whatever he has to walk out of, or to, takes its time here, and what comes after him is slower, by as much.
// What it shares with other fights is in combat-bedtime.js, combat-mirrors.js, combat-caravan.js, combat-wyrm.js, combat-troll.js, combat-scorpion.js, combat-knight.js, combat-vanguard.js, combat-gate.js and
// combat-doubt.js. Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const NH_SHAPES = ['fallin', 'falllikerain', 'fallonhim', 'thekeeperfalls', 'thegatefalls', 'nightfalls'];
const NH_PIC = Object.fromEntries(['sky', 'wall', 'army', 'soldier', 'whirl', 'stomp', 'halo', 'brand', 'ladder', 'arrow', 'mark', 'word', 'gate', 'crash', 'flag', 'night', 'bump', 'fire', 'pennant', 'shard', 'sound'].map(k => [k, `enemies/herald-${k}.png`]));
// what he does: ms in the first half and in the second, the action, and which of its drawings are up over that time (null: it loops, or has a way of its own: nhPose)
const NH_OWN = {
  waits: [2600, 2600, 'idle', null], glides: [1, 1, 'glide', null],
  breath: [480, 400, 'breath', [0, 1, 2, 3, 4, 5]], words: [620, 520, 'word', null], heard: [332, 290, 'word', [2, 3, 2, 3]], lowers: [166, 166, 'breath', [3, 1]],           // (words: each of them)
  broken: [498, 498, 'broken', [0, 1, 2, 3, 4, 5]], reel: [1, 1, 'reel', null],
  back_windup: [780, 680, 'back_windup', [0, 1, 2, 3, 3, 3]], again_windup: [560, 500, 'back_windup', [1, 2, 3, 3]], back: [498, 498, 'back', [0, 1, 2, 3, 4, 5]], round_windup: [880, 800, 'back_windup', [0, 1, 2, 3, 3, 3, 3]], round: [830, 830, 'back', null],
  level: [760, 640, 'level', [0, 1, 2, 3, 3]], blasts: [560, 480, 'blast', null], spent: [900, 800, 'spent', null],                                                           // (and each of the blasts)
  hand_up: [950, 820, 'hand_up', [0, 1, 2, 3, 3, 3, 3]], hand_again: [780, 700, 'hand_up', [1, 2, 3, 3, 3]], hand_down: [332, 332, 'hand_down', [0, 1, 2, 3]], shut_in: [2600, 2300, 'spent', null],
  night_up: [1000, 860, 'night_up', [0, 1, 2, 3, 3, 3]], night_again: [700, 700, 'night_up', [1, 2, 3, 3]], night_down: [415, 415, 'night_down', [0, 1, 2, 3, 4]], ends: [10600, 10600, 'glide', null],
};
const NH_STEP = 83, NH_LETTERS = 'ACEFGHIKLMNOPRSTWXY?.B';                                                                   // ms: a drawing
const NH_ORDERS = { in: ['FALL', 'IN'], to: ['FALL', 'TO'], rain: ['FALL', 'LIKE', 'RAIN'], him: ['FALL', 'ON', 'HIM'], keeper: ['THE', 'KEEPER', 'FALLS'], gate: ['THE GATE', 'FALLS'], night: ['NIGHT', 'FALLS'], back: ['FALL', 'BACK'], last: ['IT', 'ALWAYS', 'FALLS'] };
const NH_TURNS = [['in!', 'to', 'gate', 'him', 'in', 'keeper', 'rain!', 'to', 'back', 'in', 'him'], ['night', 'in!', 'to', 'rain', 'gate', 'him', 'keeper', 'in', 'to!', 'back', 'rain', 'night', 'him', 'keeper']], NH_BEHIND = ['rain', 'to', 'him'];          // in turn, in the first half and in the second ("!": from beyond the wall); and what he blows behind the gate
const NH_HARM = { ring: 20, wave: 34, rain: 30, leap: 28, spear: 28, gate: 50, back: 38, round: 44 }, NH_FROM = { wave: 'keeper', rain: 'rain', leap: 'him', gate: 'gate' }, NH_ITS_OWN = { back: 'Fall Back', round: 'Fall Back', spear: 'Fall To' };
const NH_BLOWS = { ring: [78, 0], wave: [60, 0], rain: [12, 0], leap: [24, 0], spear: [34, 0], gate: [30, 0], back: [108, 0], round: [120, 0] }, NH_PUSH = 102;              // how far it throws Lio; and what only throws him back
const NH_OPEN = { broken: 1.35, reel: 1.35, spent: 1.25, shut_in: 1.35 }, NH_NOTES = { broken: 'HE REELS: +35%', reel: 'HE REELS: +35%', spent: 'OUT OF BREATH: +25%', shut_in: 'SHUT IN: +35%' };          // so much a blow does then
const NH_LEAST = 1, NH_BROKEN = 0.035, NH_REELS = [2400, 1800], NH_THEIR = 0.0035;                                          // no blow takes the last of it; so much each order costs him that he can't finish; ms: broken off in the first word, or later; and so much a blow of one of the six
const NH_LADDERS = [5, 7], NH_CLIMB = [4, 5], NH_FIRST = 560, NH_NEXT = 300, NH_MOST = [28, 40];                             // ladders at once; so many up each; ms: the first of them, and from one to the next; so many on the wall
const NH_VOLLEYS = [[5, 712, 720], [8, 580, 590]], NH_ROWS = [113, 154, 195, 236, 277], NH_HAIL = [37, 19];                  // volleys: how many, ms of warning, ms from one to the next; the squares' rows, and half a square: so wide and so deep
const NH_WAVES = [[3, 950, 620], [4, 800, 520]], NH_LEAP = 26, NH_ABOUT = 66;                                                // Fall On Him: how many times eight, ms of warning, ms from one to the next; px over the ground: round each of them, and so far round Lio the seven
const NH_SPEARS = [[2, 760], [3, 640]], NH_SPEAR = 34, NH_STEPS = 18;                                                        // Fall To: how many times, and ms of warning; px over the ground: a spear goes round so far out, after a step
const NH_BLASTS = [5, 7], NH_WIDE = 75, NH_GATE = 178, NH_GATES = [2, 3], NH_TEETH = 30, NH_COVERED = 3900, NH_CUTS = 3, NH_PIECES = 3;          // how many; degrees: a blast, to either side; where the last gate comes down, and how many before it with it, and px to either side of its teeth; ms under the night, and blows out of it; and so many pieces of it
const NH_SWINGS = 104, NH_ROUND = [96, 80], NH_BY = 42;                                                                      // px over the ground: so far his horn reaches, the cock's beak first; degrees: and so far round, to either side, there and back; so near he comes for that
const NH_NEAR = [CB.L + 26, 120, CB.R - 26, 276], NH_ROOM = [CB.L + 40, 138, CB.R - 40, 230], NH_ON = [CB.L + 8, 98, CB.R - 8, 300], NH_BEGINS = [98, 117];                                      // where he goes to strike; where he hangs; the wall-walk; and there he is at the beginning
const NH_BEYOND = 142, NH_OVERLOOKS = 118, NH_OVER = 88, NH_CROSSES = [900, 780];                                            // behind the wall, in a gap of it; out there he calls, one sees his plumes, and all of his horn, and then he comes up and looks over the parapet; px: so high he goes over the wall; ms: and so long it takes
const NH_LOOKS_ON = { in: 1000, to: 700, rain: 1300, him: 700 }, NH_BESIDE = [18, -52], NH_ENDS = [650, 3350, 4250, 6750, 8450, 10600];                      // ms: he stays there, and watches them do it; there the words stand that he doesn't blow over the wall; at the end: he is there, he has said it, his horn has burst, he has asked, he has fallen, it is over
const NH_SILL = 60, NH_EDGE = 92, NH_POST = 86, NH_DEEP = 0.35, NH_HALF = [84, 50], NH_MANY = 6, NH_BAY = 80;                              // there one looks out; and here the floor begins; and there stands who holds the wall; how deep a body is as it is drawn; a piece of night; stretches of the wall, so wide each
const NH_PAIRS = [['Ithiel', 'Lady Sereth'], ['Wren', 'Henderson'], ['Coralie', 'Nerissa'], ['Thorga', 'Old Runner'], ['Bramble', 'Truffle'], ['Kara', 'Captain Dagny']];                         // who fights, and who holds the wall
const NH_THEY_SAY = ['THIS TIME, YES.', 'YOU GAVE US OUR DOG BACK. OUR TURN!', 'THE MOAT IS OURS.', 'NOBODY GETS PAST ME.', 'THE WHOLE BEARCLAN! AND TRUFFLE.', "WE DON'T FALL. WE'RE TOO SHORT."];
const NH_GREAT = [['Old Mother Oak', -40, 82, 0, 1], ['The Marshmother', 40, 76, 1, 2], ['Old Grumbles', 200, 86, 3, 4], ['The Forge Warden', 280, 92, 4, 5]];          // who, where, and behind which two stretches
const NH_FAST = 0.09, NH_RUNS = 0.158, NH_HURRIES = 0.085, NH_CREEPS = 0.0286;                                               // px a ms: one of the army; a friend; one of the six in the fight; Lio under the night
const NH_BLOCKS = Math.ceil(STAGE.W / 20) + 2, nhBlock = i => STAGE.X - 10 + 20 * i;                                         // the army behind the wall: twenty px of it at a time
const NH_FILE = [262, 228, 194, 160, 126], nhFile = x => NH_FILE.map((y, n) => [x + (n % 2 ? 7 : -7), y]);                   // before each ladder they stand one behind the other, the first of them furthest out; and between the files there is room to walk

const nhOf = () => cb.rampart ??= { on: false, held: Array(NH_MANY).fill(false), pairs: [], turn: 0, behind: 0, order: null, word: -1, from: [0, 0], goal: [0, 0], then: '', long: 1, right: true, open: 0, broken: 0, gate: null, gates: [], inside: null, cuts: 0, cutAt: -1e9, due: [], way: [1, 0], at: [0, 0], turns: 0, eighth: 0, night: null, told: {}, called: -1, beyond: true, out: true, crosses: false, mark: null, n: 0, side: 1, fell: Array(NH_BLOCKS).fill(-1e9), heard: Array(NH_BLOCKS).fill(-1e9), gone: false, rose: Array(4).fill(null), treads: Array(4).fill(0), roused: false, last: false, hit: 0, draws: false, sees: null, bot: {} };
const nhIt = () => cb.enemies.find(o => o.boss && BOSSES[o.boss].rampart);
const nhAct = e => e?.act?.kind === 'rampart' ? e.act : null;
const nhMove = id => gbAbility(BOSSES[nhIt().boss], id);
const nhAll = kind => cb.objs.filter(o => o.rampart === kind && o.until > cb.g);
const nhHalf = e => e.hp * 2 <= e.max ? 1 : 0;
const nhFor = (e, st) => NH_OWN[st][nhHalf(e)];                                                                             // ms: so long that takes him now
const nhFirst = what => { const T = nhOf().told, first = !T[what]; T[what] = true; return first; };
const nhX = stretch => -80 + NH_BAY * stretch, nhStretch = x => bdHeld(Math.floor((x + 120) / NH_BAY), 0, NH_MANY - 1);     // (what lies beyond the six in the middle belongs to the last of them)
const nhOpen = () => nhOf().held.flatMap((is, i) => is ? [] : [i]), nhAllHeld = () => !nhOf().held.includes(false);         // the stretches that nobody holds
const nhShuffled = list => list.map(v => [Math.random(), v]).sort((a, b) => a[0] - b[0]).map(q => q[1]);
const nhPick = (n, k) => { const x = Math.sin(n * 12.9898 + k * 78.233) * 43758.5453; return x - Math.floor(x); };          // from 0 to 1, always the same for these two
const nhWho = name => [...PAGE_DATA.cast.companions, ...PAGE_DATA.cast.people].find(p => p.name === name);
const nhSheets = () => [...Object.values(NH_PIC), LD_PIC.word, ...[...NH_PAIRS.flat(), ...NH_GREAT.map(g => g[0])].map(who => nhWho(who).sheet)];           // what has to be here before he begins (cbBoss)
const NH_READY = ['runs', 'stands', 'steps', 'draws', 'swings'], nhMen = (...does) => nhAll('soldier').filter(s => (does.length ? does : NH_READY).includes(s.does));
const nhElse = () => { const K = cb.rampart; return !!K && K.beyond && !K.draws; };                                         // he is behind the parapet: nhFloor draws him there (gbDraw)
const nhHigh = e => { const K = cb.rampart; return !!K && (K.beyond || (e.gbLift || 0) >= 66); };                           // his shadow doesn't lie on the wall

// ---- where his beak is (bosses.json: rig; skeleton.py)
const nhRig = {}, nhRow = act => nhRig[act] ??= BOSSES[nhIt().boss].rig[act].split(' ').map(Number);
function nhBell(e, act, f) {
  const r = nhRow(act), i = bdHeld(f, 0, r.length / 6 - 1) * 6, a = -(e.view ?? 2) * Math.PI / 4, [fw, rt, up] = r.slice(i, i + 3); return [e.x + fw * Math.cos(a) + rt * Math.sin(a), e.y - (up + NH_DEEP * (fw * Math.sin(a) - rt * Math.cos(a)))];
}

// ---- blows
function nhHarms(move, inside, x, y) {                 // x, y: where from. It strikes all: Lio, and those who fight beside him
  const K = nhOf(), e = nhIt(), h = cb.hero; if (!e || e.dead || e.scripted) return false; if (move !== 'ring' && move !== 'wave') for (const f of nhAll('friend')) if (f.fights && inside(f.x, f.y)) f.thrown(x, y);
  if (cb.g < K.hit || ssAloft(h)) return false; const got = ssHarms(move, NH_ITS_OWN[move] ?? (NH_FROM[move] ? nhMove(NH_FROM[move]).name : nhAct(e)?.A?.name ?? 'Fall In'), NH_HARM[move], inside, x, y, e, NH_BLOWS); if (got) K.hit = cb.g + (got === 'hurt' ? 600 : 160); if (K.inside) h.knock = h.toss = null; return got;          // (under the night nothing throws him anywhere)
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
function nhLoses(e, part, x, y) { const much = Math.min(Math.round(e.max * part), e.hp - NH_LEAST); if (much > 0) { e.hp -= much; e.flashUntil = cb.g + 50; cb.nums.push({ v: much, x, y, g0: cb.g, el: 'gold', big: part >= 0.02 }); } }

// ---- the army behind the wall
const nhHears = x => { const K = nhOf(); for (let i = 0; i < NH_BLOCKS; i++) K.heard[i] = cb.g + Math.abs(nhBlock(i) - x) * 1.6; };            // a word: up go the spears
const nhTopples = (x, far = 1e9) => { const K = nhOf(); for (let i = 0; i < NH_BLOCKS; i++) if (Math.abs(nhBlock(i) - x) <= far) K.fell[i] = cb.g + Math.abs(nhBlock(i) - x) * 3.4; };          // all that it has heard is "fall": from there outwards
function nhShown(i) {
  const K = nhOf(), ms = cb.g - K.fell[i], down = 3 * NH_STEP; if (ms < 0 || !K.gone && ms >= down + 860) return (Math.floor(cb.g / 240) + i * 3) % 4;
  return ms < down ? 4 + Math.floor(ms / NH_STEP) : K.gone || ms < down + 640 ? 7 : 8 + Math.floor((ms - down - 640) / 110);
}
const nhRises = i => { const K = nhOf(); if (K.rose[i] === null) { K.rose[i] = cb.g; K.treads[i] = cb.g + 1500; vgShakes(3, 700); } };          // somebody great looks over the parapet

// ---- what it is made of
function nhOnce(name, w, h, ax, ay, n, ms, x, y, row = 0, over = false, late = 0) { const g0 = cb.g + late; x = Math.round(x); y = Math.round(y); bdAdd({ rampart: 'once', x, y, over, sortY: () => y, until: g0 + n * ms, draw: ctx => cb.g >= g0 && blit(ctx, NH_PIC[name], Math.min(n - 1, Math.floor((cb.g - g0) / ms)) * w, row * h, w, h, x - ax, y - ay) }); }
const nhStomp = (x, y) => nhOnce('stomp', 64, 48, 32, 32, 6, 70, x, y);                                                    // one of them has come down
const NH_IS = new Uint8Array((STAGE.W + 8) * (CB.H + 8)), NH_HOT = new Uint8Array(NH_IS.length);
class NhReds {                                         // many rings at once, as one red area: where two of them meet it is no redder, and there is no line. (Its picture is made anew only when a quarter more of it is red)
  constructor(at, r) { Object.assign(this, { r, fill: 0, landed: null, shown: -1, c: null }); this.has(at); }
  has(at) {
    this.at = at.map(p => p.map(Math.round)); const xs = this.at.map(p => p[0]), ys = this.at.map(p => p[1]), r = this.r + 3; this.x0 = Math.max(STAGE.X - 4, Math.floor(Math.min(...xs) - r)); this.y0 = Math.max(-4, Math.floor(Math.min(...ys) - r * BK_FLAT)); this.w = Math.max(1, Math.min(STAGE.X + STAGE.W + 4, Math.ceil(Math.max(...xs) + r)) - this.x0); this.h = Math.max(1, Math.min(CB.H + 4, Math.ceil(Math.max(...ys) + r * BK_FLAT)) - this.y0); this.shown = -1;
  }
  without(p) { const i = this.at.findIndex(q => q[0] === Math.round(p[0]) && q[1] === Math.round(p[1])); if (i >= 0) { this.at.splice(i, 1); if (this.at.length) this.has(this.at); } }
  holds(x, y) { const R = this.r * this.r; return this.at.some(([sx, sy]) => { const dx = x - sx, dy = (y - sy) / BK_FLAT; return dx * dx + dy * dy <= R; }); }
  paints(k) {                                          // k: quarters of its time; 5: it has landed
    const { w, h, x0, y0, r } = this, hole = k >= 4 ? 0 : r * (1 - k / 4), is = NH_IS.fill(0, 0, w * h), hot = NH_HOT.fill(0, 0, w * h), px = new Uint32Array(w * h), tone = k === 5 ? lcHue(1, 0.96, 0.86) : lcHue(0.878, 0.314, 0.227);
    for (const [sx, sy] of this.at) for (let y = Math.max(0, Math.ceil(sy - r * BK_FLAT) - y0), end = Math.min(h - 1, Math.floor(sy + r * BK_FLAT) - y0); y <= end; y++) {
      const v = (y + y0 - sy) / BK_FLAT, out = Math.sqrt(Math.max(0, r * r - v * v)), ins = Math.abs(v) < hole ? Math.sqrt(hole * hole - v * v) : 0, row = y * w, a = Math.max(0, Math.ceil(sx - out) - x0), b = Math.min(w - 1, Math.floor(sx + out) - x0); if (b < a) continue; is.fill(1, row + a, row + b + 1);
      if (!ins) hot.fill(1, row + a, row + b + 1); else { const c = Math.min(b, Math.floor(sx - ins) - x0), d = Math.max(a, Math.ceil(sx + ins) - x0); if (c >= a) hot.fill(1, row + a, row + c + 1); if (d <= b) hot.fill(1, row + d, row + b + 1); }
    }
    for (let y = 1, i = w; y < h - 1; y++) for (let x = 0; x < w; x++, i++) if (is[i] && (hot[i] && (x + x0 + y + y0 & 1) === 0 || x > 1 && !is[i - 2] || x < w - 2 && !is[i + 2] || !is[i - w] || !is[i + w])) px[i] = tone;
    const c = this.c ??= document.createElement('canvas'); c.width = w; c.height = h; c.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(px.buffer), w, h), 0, 0);
  }
  draw(ctx) { if (!this.at.length || this.landed !== null && cb.g - this.landed >= 60) return; const k = this.landed !== null ? 5 : bdHeld(Math.ceil(this.fill * 4), 0, 4); if (k !== this.shown) { this.shown = k; this.paints(k); } ctx.drawImage(this.c, this.x0, this.y0); }
}
class NhOrder {                                        // what he blows. A word at a time it comes out of the beak, and stands there; whole, it goes over the wall to them; broken off, it falls on the floor, and lies there in pieces
  constructor(words, beak, right) {
    Object.assign(this, { rampart: 'order', over: true, words, from: beak, at: [], since: [], does: 'stands', when: 0, floor: 0, whispers: false, stays: 0 }); let x = 0;
    words.forEach((w, n) => { let i = 0; for (const c of w) { if (c !== ' ') this.at.push([NH_LETTERS.indexOf(c), x, n, i++]); x += c === ' ' ? 5 : 7; } x += 5; }); x -= 5; this.wide = x;
    this.x = Math.round(bdHeld(right ? beak[0] + 6 : beak[0] - 6 - x, CB.L + 5, CB.R - 7 - x)); this.y = Math.round(bdHeld(beak[1] + 5, 27, 270)); bdAdd(this);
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
  const o = new NhOrder([what], [-1000, 0], true), wide = Math.max(...o.at.map(l => l[1])) + 7; o.x = Math.round(bdHeld(x - wide * (side ? side < 0 ? 1 : 0 : 0.5), CB.L + 5, CB.R - 5 - wide)); o.y = Math.round(y); o.from = [o.x + wide / 2, o.y]; o.stays = holds; o.whispers = side !== 0; o.says();
}
class NhSound {                                        // it runs over the floor. Whoever is in its way is thrown back, unless he steps through it, or stands where it has a hole, or behind somebody at whom it breaks. A loud one bowls over his own men, too
  constructor(x, y, move, more = {}) { Object.assign(this, { rampart: 'sound', ground: true, x: Math.round(x), y: Math.round(y), move, way: [1, 0], wide: Math.PI, gap: 0, hole: 0, fast: 0.135, most: 118, loud: false, kind: false, born: cb.g, past: false, quiet: [] }, more); this.mid = Math.atan2(this.way[1], this.way[0]); bdAdd(this); }
  radius() { return 10 + (cb.g - this.born) * this.fast; }
  reaches(x, y) {
    const a = Math.atan2((y - this.y) / BK_FLAT, x - this.x), d = lcFar(this.x, this.y, x, y); if (this.wide < Math.PI && (nhTurned(a - this.mid) > this.wide || this.hole && nhTurned(a - this.mid - this.gap) < this.hole)) return false; return !this.quiet.some(([way, half, far]) => d > far && nhTurned(a - way) < half);
  }
  holds(x, y, thick = 6) { return Math.abs(lcFar(this.x, this.y, x, y) - this.radius()) <= thick && this.reaches(x, y); }
  update() {
    const h = cb.hero, R = this.radius(); if (R > this.most) { this.until = cb.g; return; }
    if (!this.kind) for (const f of nhAll('friend')) if (f.fights && !this.quiet.some(q => q[3] === f) && this.holds(f.x, f.y, 5)) { const d = lcFar(this.x, this.y, f.x, f.y); this.quiet.push([Math.atan2((f.y - this.y) / BK_FLAT, f.x - this.x), Math.atan(15 / Math.max(12, d)), d, f]); if (this.move === 'wave') f.thrown(this.x, this.y, 12); }
    if (!this.past && !this.kind && this.holds(h.x, h.y)) { this.past = true; if (this.move === 'push' || nhIt()?.scripted) nhThrows(this.x, this.y); else nhHarms(this.move, () => true, this.x, this.y); }            // (through it, or thrown back by it: once)
    if (this.loud) for (const s of nhAll('soldier')) if (this.holds(s.x, s.y)) s.falls();
  }
}
const nhTurned = a => { const T = Math.PI * 2; a = (a + Math.PI) % T; return Math.abs((a < 0 ? a + T : a) - Math.PI); };
class NhSoldier {                                      // one of the black army, on the wall. One blow fells him. He stands in rank, and what he waits for is a word
  constructor(x, spot, late, more = {}) { Object.assign(this, { rampart: 'soldier', x, y: NH_SILL + 26, spot, late, does: 'waits', since: cb.g, from: [0, 0], to: [0, 0], long: 480, high: 26, up: 0, dir: 2, fallsAt: 0, flash: 0 }, more); bdAdd(this); }
  sortY() { return this.y; }
  now(does) { this.does = does; this.since = cb.g; }
  ready() { return NH_READY.includes(this.does); }                                                                          // he is over the wall
  free() { return this.until > cb.g && !this.fallsAt && (this.does === 'runs' || this.does === 'stands'); }                 // and nobody has told him anything
  there() { return this.ready() || this.does === 'leaps' && this.up < 16; }
  near() { return this.there() ? { x: this.x, y: this.y } : { x: -999, y: -999 }; }
  aims() { return this.ready() && nhFree(); }
  halts(s) { return !s?.pierce; }                                                                                          // (an arrow goes no further; but one that goes through shields goes through him)
  struck(from = cb.hero) {
    if (!this.there()) return; const [ux, uy] = bdUnit(this.x - from.x, this.y - from.y); this.falls(); [this.x, this.y] = avKept(NH_ON, this.x + ux * 9, this.y + uy * 9 * BK_FLAT).map(Math.round); this.flash = cb.g + 66;
  }
  turnsTo(x, y) { this.dir = glDir(Math.atan2((y - this.y) / BK_FLAT, x - this.x) * 180 / Math.PI); }
  steps(to) { this.from = [this.x, this.y]; this.to = to; this.turnsTo(cb.hero.x, cb.hero.y); this.now('steps'); }
  leaps(to, long, high) { this.from = [this.x, this.y]; this.to = to; this.long = long; this.high = high; this.turnsTo(...to); this.now('leaps'); }
  falls(late = 0) {                                    // on his face. (Not he who is still behind the wall: with the ladder)
    if (this.does === 'fallen' || this.does === 'drops' || late && this.fallsAt) return; if (late) { this.fallsAt = cb.g + late; return; } if (this.does === 'waits' || this.does === 'climbs' || this.does === 'leaps' && this.behind()) { this.until = cb.g; return; }
    const spot = [this.x, this.y]; for (const r of nhAll('ranks')) r.loses(this, spot); this.now(this.up > 6 ? 'drops' : 'fallen'); if (this.does === 'fallen') this.up = 0;
  }
  behind() { return this.from[1] < NH_EDGE && (cb.g - this.since) / this.long < 0.16; }                                     // he comes flying, and is still beyond the parapet
  update(step) {
    const h = cb.hero, t = cb.g; if (this.fallsAt && t >= this.fallsAt) { this.fallsAt = 0; this.falls(); if (this.until <= t) return; } const ms = t - this.since;
    switch (this.does) {
      case 'waits': if (ms >= this.late) this.now('climbs'); break;
      case 'climbs': { const k = bdHeld(ms / 330, 0, 1); this.y = Math.round(NH_SILL + 26 - 23 * k); if (k < 1) break; this.from = [this.x, this.y]; this.now('jumps'); break; }
      case 'jumps': { const k = bdHeld(ms / 340, 0, 1); this.y = Math.round(this.from[1] + (104 - this.from[1]) * k); this.up = Math.round(56 * k * (1 - k)); if (k >= 1) { this.up = 0; this.now('runs'); } break; }
      case 'runs': {
        const dx = this.spot[0] - this.x, dy = this.spot[1] - this.y, d = Math.hypot(dx, dy); if (d < NH_FAST * step + 0.5) { [this.x, this.y] = this.spot; this.now('stands'); break; }
        this.x += dx / d * NH_FAST * step; this.y += dy / d * 0.85 * NH_FAST * step; this.dir = glDir(Math.atan2(dy, dx) * 180 / Math.PI); break;
      }
      case 'stands': if (Math.floor(ms / 400) !== Math.floor((ms - step) / 400)) this.turnsTo(h.x, h.y); break;
      case 'steps': { const k = bdHeld(ms / 220, 0, 1); [this.x, this.y] = [0, 1].map(i => this.from[i] + (this.to[i] - this.from[i]) * k); if (k >= 1) this.now('draws'); break; }
      case 'swings': if (ms >= 300) this.now('runs'); break;
      case 'leaps': {
        const k = bdHeld(ms / this.long, 0, 1); this.x = this.from[0] + (this.to[0] - this.from[0]) * k; this.y = this.from[1] + (this.to[1] - this.from[1]) * k; this.up = Math.round(4 * this.high * k * (1 - k)); if (k >= 1) { this.up = 0; this.now('fallen'); } break;
      }
      case 'drops': this.up = Math.max(0, this.up - 0.42 * step); if (!this.up) this.now('fallen'); break;
      case 'fallen': if (ms >= 700 + 3 * NH_STEP) this.until = t; break;
    }
  }
  draw(ctx) { if (this.does !== 'waits' && this.does !== 'climbs' && !(this.does === 'leaps' && this.behind())) this.shown(ctx); }                 // (or he is still behind the parapet: nhFloor)
  shown(ctx) {
    const ms = cb.g - this.since, x = Math.round(this.x), y = Math.round(this.y), up = Math.round(this.up); let i = 0, dir = this.dir;
    switch (this.does) {
      case 'stands': i = Math.floor((ms + Math.abs(this.spot[0]) * 7) / 420) % 2; break;
      case 'jumps': i = 6 + Math.min(2, Math.floor(ms / 113)); break; case 'leaps': i = 6 + Math.min(2, Math.floor(ms * 3 / this.long)); break; case 'drops': i = 8; break;
      case 'draws': i = ms < 110 ? 15 : 16; break; case 'swings': i = 17; dir = (dir + 2 * Math.min(3, Math.floor(ms / 75))) % 8; break;                                          // (round he goes with it)
      case 'fallen': i = ms < 700 ? 9 + Math.min(2, Math.floor(ms / NH_STEP)) : Math.min(14, 12 + Math.floor((ms - 700) / NH_STEP)); break;
      default: i = 2 + Math.floor(ms / NH_STEP) % 4;
    }
    if (this.does !== 'climbs' && !(this.does === 'fallen' && ms >= 700)) groundShadow(ctx, x, y, 5.5, 2); if (cb.g < this.flash) bwLit(ctx, NH_PIC.soldier, i, dir, 38, 38, x - 19, y - 30 - up); else blit(ctx, NH_PIC.soldier, i * 38, dir * 38, 38, 38, x - 19, y - 30 - up);
  }
}
const nhFree = () => { const e = nhIt(), h = cb.hero; return !e || e.dead || e.outside || Math.hypot(e.x - h.x, e.y - h.y) > (cbMelee() ? 44 : 112); };          // (he himself comes first, if he is near enough)
class NhLadder {                                       // it comes up against the wall in one of the gaps, and so many climb up it; whoever strikes at the parapet there pushes it off, and those who are still on it with it
  constructor(stretch, side, spots) {
    const x = nhX(stretch) + 20 * side; Object.assign(this, { rampart: 'ladder', ground: true, stretch, x, y: NH_EDGE + 2, does: 'hits', since: cb.g, stays: NH_FIRST + NH_NEXT * spots.length + 356, flash: 0 }); bdAdd(this); this.men = spots.map((p, i) => new NhSoldier(x, p, NH_FIRST + NH_NEXT * i));
  }
  near(x) { return this.does === 'goes' ? { x: -999, y: -999 } : { x: bdHeld(x, this.x - 8, this.x + 8), y: this.y }; }     // (he reaches over the parapet)
  aims() { return this.does !== 'goes' && nhFree(); }
  struck() { if (this.does !== 'goes') { this.flash = cb.g + 66; this.goes(true); } }
  goes(pushed = false) { if (this.does === 'goes') return; this.does = 'goes'; this.since = cb.g; if (pushed) { vgShakes(2, 160); for (const s of this.men) if (s.does === 'waits' || s.does === 'climbs') s.until = cb.g; } }
  callsOff() { this.goes(true); }
  update() { const ms = cb.g - this.since; if (this.does === 'hits' && ms >= 2 * NH_STEP) this.does = 'stands'; else if (this.does === 'stands' && ms >= this.stays) this.goes(); else if (this.does === 'goes' && ms >= 400) this.until = cb.g; }
  shown(ctx) { const ms = cb.g - this.since, i = this.does === 'hits' ? Math.floor(ms / NH_STEP) : this.does === 'stands' ? 2 : Math.min(6, 3 + Math.floor(ms / 100)); if (cb.g < this.flash) bwLit(ctx, NH_PIC.ladder, i, 0, 24, 44, this.x - 12, NH_SILL - 16); else blit(ctx, NH_PIC.ladder, i * 24, 0, 24, 44, this.x - 12, NH_SILL - 16); }
}
class NhRain {                                         // arrows, on every other square of the floor; the next time on the others. None where somebody of ours holds the wall
  constructor([volleys, warns, every]) { Object.assign(this, { rampart: 'rain', over: true, volleys, warns, every, born: cb.g, odd: Math.random() < 0.5 ? 1 : 0, down: {} }); bdAdd(this); }
  squares(v) { if (this.down[v]) return this.down[v]; const out = []; for (let c = -1; c <= NH_MANY; c++) if (!nhOf().held[bdHeld(c, 0, NH_MANY - 1)]) NH_ROWS.forEach((y, r) => { if ((c + r + v + this.odd + 8) % 2 === 0) out.push([nhX(c), y]); }); return out; }
  callsOff() { this.until = cb.g; }
  warned() { const ms = cb.g - this.born, out = []; for (let v = 0; v < this.volleys; v++) if (!this.down[v] && ms >= v * this.every) out.push([bdHeld((ms - v * this.every) / this.warns, 0, 1), this.squares(v)]); return out; }          // what is still to come down: how soon, and where
  update() {
    const ms = cb.g - this.born; for (let v = 0; v < this.volleys; v++) if (!this.down[v] && ms >= v * this.every + this.warns) {
      const those = this.down[v] = this.squares(v), h = cb.hero; vgShakes(2, 110); nhHarms('rain', (x, y) => those.some(q => nhOnSquare(q, x, y)), h.x, h.y - 8); for (const s of nhMen()) if (those.some(q => nhOnSquare(q, s.x, s.y))) s.falls();                                        // (nobody has told them to step aside)
    }
    if (ms > this.every * (this.volleys - 1) + this.warns + 880) this.until = cb.g;
  }
  marks(ctx) { const ms = cb.g - this.born; for (let v = 0; v < this.volleys; v++) { const u = ms - v * this.every; if (u >= 0 && u <= this.warns + 70) { const i = u >= this.warns ? 4 : bdHeld(Math.floor(u * 4 / this.warns), 0, 3); for (const [x, y] of this.squares(v)) blit(ctx, NH_PIC.mark, i * 76, 0, 76, 40, x - 38, y - 20); } } }
  draw(ctx) {
    const ms = cb.g - this.born; for (let v = 0; v < this.volleys; v++) {
      const u = ms - v * this.every - this.warns; if (u < -150 || u > 787) continue; const col = u < 0 ? Math.floor(-u / 40) & 1 : u > 617 ? 3 + (u > 702 ? 1 : 0) : 2;
      for (const [x, y] of this.squares(v)) for (let n = 0; n < 9; n++) blit(ctx, NH_PIC.arrow, col * 10, 0, 10, 26, Math.round(x + (n % 3 - 1) * 23 + 14 * nhPick(x + n, y + v) - 7) - 5, Math.round(y + (Math.floor(n / 3) - 1) * 12 + 8 * nhPick(y + n, x - v) - 4 + (u < 0 ? u * 0.95 : 0)) - 23);
    }
  }
}
const nhOnSquare = ([sx, sy], x, y) => (Math.abs(x - sx) / NH_HAIL[0]) ** 5 + (Math.abs(y - sy) / NH_HAIL[1]) ** 5 <= 1;   // what it shows is what is hit
class NhWave {                                         // eight of them come down in the same moment: one on Lio, and seven all round him. Whoever stands in rank near there leaps; the others come over the wall, from far out
  constructor([, warns]) {
    const h = cb.hero, at = avKept(NH_ON, ...bdAhead(h, 130)), spots = [at], a0 = Math.random() * 51, fits = p => avIn(NH_ON, ...p) && spots.every(q => lcFar(...p, ...q) >= 48); for (let i = 0; i < 7; i++) { const [ux, uy] = bkToward(a0 + i * 360 / 7), p = [at[0] + ux * NH_ABOUT, at[1] + uy * NH_ABOUT]; if (avIn(NH_ON, ...p)) spots.push(p); }
    for (let i = 0; i < 200 && spots.length < 8; i++) { const [ux, uy] = bkToward(Math.random() * 360), r = 60 + 140 * Math.random(), p = [at[0] + ux * r, at[1] + uy * r]; if (fits(p)) spots.push(p); }                                       // (at the edge of the wall there is less room round him: those come down further in)
    Object.assign(this, { rampart: 'wave', ground: true, spots: spots.map(p => p.map(Math.round)), born: cb.g, lands: cb.g + warns }); this.red = new NhReds(this.spots, NH_LEAP); const men = nhMen('runs', 'stands').filter(s => s.free() && !s.told);
    this.jobs = this.spots.map(to => { let best = null, least = 170; for (const s of men) { const d = lcFar(s.x, s.y, ...to); if (d < least && d > 30 && !s.told) { least = d; best = s; } } if (best) { best.told = true; return { to, s: best, goes: this.lands - bdHeld(400 + 2.3 * least, 475, 800) }; } return { to, s: null, goes: this.lands - Math.min(warns, 900) }; }); bdAdd(this);
  }
  draw(ctx) { this.red.draw(ctx); }
  callsOff() { this.until = cb.g; for (const j of this.jobs) if (j.s) j.s.told = false; }
  update() {
    const t = cb.g; if (this.red.landed !== null) { if (t - this.red.landed >= 60) this.until = t; return; } this.red.fill = (t - this.born) / (this.lands - this.born);
    for (const j of this.jobs) if (!j.gone && t >= j.goes) {
      j.gone = true; const long = this.lands - t; if (j.s && j.s.free()) { j.s.told = false; j.s.leaps(j.to, long, 24 + long / 40); continue; }                                                                       // (and if somebody has felled him, another one comes)
      const s = new NhSoldier(bdHeld(j.to[0] + (Math.random() - 0.5) * 120, CB.L + 6, CB.R - 6), j.to, 0, { y: 66 }); s.leaps(j.to, Math.max(420, long), 100 + 26 * Math.random());
    }
    if (t < this.lands) return; this.red.landed = t; vgShakes(4, 200); for (const [x, y] of this.spots) nhStomp(x, y); const h = cb.hero, by = [...this.spots].sort((p, q) => lcFar(...p, h.x, h.y) - lcFar(...q, h.x, h.y))[0]; nhHarms('leap', (x, y) => this.red.holds(x, y), ...by);
  }
}
class NhRanks {                                        // Fall To: all who stand in rank take a step towards him, draw back and swing their spears round, all at once; and again
  constructor([times, warns]) { Object.assign(this, { rampart: 'ranks', ground: true, times, warns, men: [], red: null, st: 'waits', since: cb.g }); bdAdd(this); this.steps(); }
  now(st) { this.st = st; this.since = cb.g; }
  steps() {
    const h = cb.hero, those = nhMen('runs', 'stands').filter(s => s.free() && !s.told), goals = those.map(s => { const d = lcFar(s.x, s.y, h.x, h.y), go = bdHeld(d - 22, 0, NH_STEPS), [ux, uy] = bdUnit(h.x - s.x, (h.y - s.y) / BK_FLAT); return avKept(NH_ON, s.x + ux * go, s.y + uy * go * BK_FLAT); }), spots = goals.slice(), out = new Set();
    if (!those.length) { this.until = cb.g; return; }
    const red = p => spots.filter((q, i) => !out.has(i) && lcFar(...p, ...q) <= NH_SPEAR + 6); let best = null, least = 1e9;                                                                                              // there is always a place, near him, where no spear goes round: whoever would close the last one hasn't heard
    for (const r of [0, 14, 24, 34, 44]) for (let i = 0; i < (r ? 16 : 1); i++) { const [ux, uy] = uv(i * 22.5), p = [h.x + ux * r, h.y + uy * r]; if (!avIn([CB.L + 12, 102, CB.R - 12, 294], ...p)) continue; const n = red(p).length * 100 + r; if (n < least) { least = n; best = p; } }
    if (best) spots.forEach((q, i) => { if (lcFar(...best, ...q) <= NH_SPEAR + 6) out.add(i); }); this.men = []; those.forEach((s, i) => { if (!out.has(i)) { s.steps(goals[i]); this.men.push(s); } }); if (!this.men.length) { this.until = cb.g; return; }
    this.red = new NhReds(this.men.map(s => s.to), NH_SPEAR); this.now('draws'); this.times--;
  }
  draw(ctx) { this.red?.draw(ctx); }
  loses(s) { if (this.st !== 'draws' || !this.men.includes(s)) return; this.men = this.men.filter(o => o !== s); this.red.without(s.to); }          // whoever is felled takes his ring with him
  callsOff() { this.until = cb.g; for (const s of this.men) if (s.does === 'steps' || s.does === 'draws') s.now('runs'); }
  update() {
    const ms = cb.g - this.since, whole = 220 + this.warns; if (this.st === 'draws') {
      this.red.fill = ms / whole; if (ms < whole) return; this.red.landed = cb.g; this.now('swings'); vgShakes(3, 180); for (const s of this.men) { s.now('swings'); nhOnce('whirl', 76, 56, 38, 40, 4, 75, s.x, s.y); }
      const h = cb.hero, by = [...this.men].sort((p, q) => lcFar(p.x, p.y, h.x, h.y) - lcFar(q.x, q.y, h.x, h.y))[0]; if (by) nhHarms('spear', (x, y) => this.red.holds(x, y), by.x, by.y); return;
    }
    if (ms < 330) return; if (this.times > 0) this.steps(); else this.until = cb.g;
  }
}
class NhGate {                                         // a portcullis, as wide as the wall-walk. It comes down where its teeth have been marked, and goes up again; but the last one stays, and nobody gets through it, not even he
  constructor(y, stays) { y = Math.round(y); Object.assign(this, { rampart: 'gate', x: 120, y, stays, fell: null, gone: null, born: cb.g, bars: Object.assign([CB.L - 20, y, CB.W + 40, 6], { hall: true }) }); bdAdd(this); }
  sortY() { return this.y; }
  shuts() { return this.stays && this.fell !== null && this.gone === null; }
  lifts() { if (this.gone !== null) return; this.gone = cb.g; const i = PILLARS.indexOf(this.bars); if (i >= 0) PILLARS.splice(i, 1); }
  callsOff() { if (this.fell === null) this.until = cb.g; else this.lifts(); }
  update() {
    const t = cb.g; if (this.gone !== null) { if (t - this.gone >= 560) this.until = t; return; } if (this.fell !== null) { if (!this.stays && t - this.fell >= 260) this.lifts(); return; } if (t - this.born < 166) return;
    this.fell = t; if (this.stays) PILLARS.push(this.bars); vgShakes(7, 380); for (let x = CB.L + 20; x < CB.R; x += 40) nhOnce('crash', 40, 26, 20, 22, 6, 70, x, this.y + 1);
    for (let i = 0, x = CB.L + 10; x < CB.R; i++, x += 20) nhOnce('flag', 36, 48, 18, 38, 8, 62, x + Math.random() * 10 - 5, this.y + (i % 2 ? -15 : 16), (i >> 1) % 2, false, Math.random() * 60);                                                      // and to either side of it the flagstones fly out of their beds
    nhGateIsDown(this);
  }
  draw(ctx) { const k = this.gone === null ? 1 - bdHeld((cb.g - this.born) / 166, 0, 1) ** 2 : ((cb.g - this.gone) / 560) ** 2; blit(ctx, NH_PIC.gate, CB.L + 200, 0, CB.W, 74, CB.L, this.y - 72 - Math.round((this.y + 56) * k)); }
}
class NhNight {                                        // a piece of the night. It comes down like a sheet; who is under it is a bump with a light in it, and it is thin: three blows
  constructor(x, y) { Object.assign(this, { rampart: 'night', over: true, x: Math.round(x), y: Math.round(y), does: 'falls', since: cb.g }); bdAdd(this); }
  holds(x, y, part = 1) { return Math.hypot((x - this.x) / NH_HALF[0], (y - this.y) / NH_HALF[1]) <= part; }
  opens() { if (this.does === 'opens') return; this.does = 'opens'; this.since = cb.g; this.over = false; this.ground = true; }
  callsOff() { this.opens(); }
  update() {
    const ms = cb.g - this.since; if (this.does === 'falls' && ms >= 3 * NH_STEP) { this.does = 'lies'; this.since = cb.g; this.over = false; this.ground = true; nhLies(this); } else if (this.does === 'lies' && ms > 900 && nhOf().night !== this) this.opens(); else if (this.does === 'opens' && ms >= 4 * NH_STEP) this.until = cb.g;
  }
  draw(ctx) { const ms = cb.g - this.since, i = this.does === 'falls' ? Math.min(2, Math.floor(ms / NH_STEP)) : this.does === 'lies' ? 3 + Math.floor(ms / 170) % 4 : Math.min(10, 7 + Math.floor(ms / NH_STEP)); blit(ctx, NH_PIC.night, i * 184, 0, 184, 152, this.x - 92, this.y - 92); }
}

// ---- who comes. Two at a time: one holds the wall, the other fights
const nhSide = (dx, dy) => Math.abs(dx) > Math.abs(dy) * 1.1 ? dx < 0 ? 'left' : 'right' : dy < 0 ? 'up' : 'down';
function nhShows(ctx, P, act, i, way, x, y) { const [row] = P.anims[act] ?? P.anims.idle, [w, h] = P.frame; x = Math.round(x); y = Math.round(y); groundShadow(ctx, x, y); blit(ctx, P.sheet, i * w, (row + Math.max(0, P.dirs.indexOf(way))) * h, w, h, x - P.anchor[0], y - P.anchor[1]); }
class NhFriend {                                       // up to the parapet, and there he stays, and throws burning brands over it
  constructor(name, x) { Object.assign(this, { rampart: 'friend', who: nhWho(name), x, y: 322, there: null, throws: 0 }); bdAdd(this); }
  sortY() { return this.y; }
  update(step) {
    const t = cb.g; if (this.there !== null) { if (t >= this.throws && !nhIt()?.scripted) { this.throws = t + 1900 + Math.random() * 700; new NhBrand(this.x + 5, this.y - 26); } return; }
    const d = this.y - NH_POST; this.y -= Math.min(d, NH_RUNS * step); if (d <= NH_RUNS * step) { this.y = NH_POST; this.there = t; this.throws = t + 700; } for (const s of nhMen()) if (Math.abs(s.x - this.x) < 13 && Math.abs(s.y - this.y) < 9) s.falls();                                             // he doesn't go round anybody
  }
  draw(ctx) { const A = this.who.anims, runs = this.there === null, act = runs ? A.run ? 'run' : A.walk ? 'walk' : 'idle' : 'idle', [, n, d] = A[act], left = this.throws - cb.g; nhShows(ctx, this.who, act, Math.floor(cb.g / (runs ? 60 : d)) % n, 'up', this.x, this.y - (!runs && (left > 1780 || left < 120) ? 2 : 0)); }
}
class NhBrand {                                        // over the wall it goes, and down among those who stand there with their ladders
  constructor(x, y) { Object.assign(this, { rampart: 'brand', over: true, x, y, from: [x, y], to: [bdHeld(x + (Math.random() - 0.5) * 110, CB.L + 6, CB.R - 6), 48 + Math.random() * 10], born: cb.g, long: 780, burns: null }); bdAdd(this); }
  update() { const t = cb.g; if (this.burns !== null) { if (t - this.burns >= 830) this.until = t; return; } if (t - this.born >= this.long) { this.burns = t; this.over = false; this.ground = true; nhTopples(this.to[0], 34); } }
  draw(ctx) { if (this.burns === null && cb.g - this.born < this.long * 0.52) this.shown(ctx); }                             // (after that it is behind the parapet: nhFloor)
  shown(ctx) {
    const ms = cb.g - this.born; if (this.burns !== null) { const u = Math.floor((cb.g - this.burns) / NH_STEP); blit(ctx, NH_PIC.fire, [1, 2, 3, 4, 5, 6, 7, 3, 2, 1][Math.min(9, u)] * 26, 0, 26, 38, Math.round(this.to[0]) - 13, Math.round(this.to[1]) - 30); return; }
    const k = bdHeld(ms / this.long, 0, 1); blit(ctx, NH_PIC.brand, Math.floor(ms / 60) % 8 * 14, 0, 14, 14, Math.round(this.from[0] + (this.to[0] - this.from[0]) * k) - 7, Math.round(this.from[1] + (this.to[1] - this.from[1]) * k - 176 * k * (1 - k)) - 7);
  }
}
class NhFighter {                                      // at Lio's side. He fells whoever stands in rank, pushes ladders off, and goes for the Herald as long as he is open. What strikes him only throws him back; and a sound breaks at him (NhSound)
  constructor(name, stretch) { Object.assign(this, { rampart: 'friend', fights: true, who: nhWho(name), stretch, x: nhX(stretch), y: 324, does: 'runs', since: cb.g, did: false, prey: null, looks: 0, way: 'up', aim: [0, -1], from: [0, 0], back: [0, 0], moves: true, flees: null, far: ['Ithiel', 'Coralie', 'Bramble'].includes(name) ? 30 : 21 }); bdAdd(this); }
  sortY() { return this.y; }
  now(does) { this.does = does; this.since = cb.g; this.did = false; }
  lets() { if (this.prey?.by === this) this.prey.by = null; this.prey = null; }
  thrown(x, y, much = 26) {
    if (this.does === 'thrown' && cb.g - this.since < 700 || nhIt()?.scripted) return; const [ux, uy] = bdUnit(this.x - x || 0.1, (this.y - y) / BK_FLAT); this.from = [this.x, this.y]; this.back = avKept(NH_ON, this.x + ux * much, this.y + uy * much * BK_FLAT); this.way = nhSide(-ux, -uy); this.lets(); this.now('thrown');
  }
  may(x, y) { const G = nhOf().gate; return !G?.shuts() || (y < G.y) === (this.y < G.y); }                                   // (or there is a gate between them)
  lives(P) { const e = nhIt(); return !!P && (P === e ? !e.dead && !e.outside && !e.scripted && !!NH_OPEN[nhAct(e)?.st] : P.until > cb.g && (P.ready ? P.ready() : P.does !== 'goes')); }
  picks() {                                            // whom he goes for: the Herald himself, if he is open; or whoever is nearest to him and to his stretch of the wall, and whom nobody else goes for
    const e = nhIt(); this.lets(); if (this.lives(e) && this.may(e.x, e.y)) { this.prey = e; return; } let best = null, least = 1e9;
    for (const o of [...nhMen(), ...nhAll('ladder')]) { if (!this.lives(o) || o.by && o.by !== this && o.by.prey === o || !this.may(o.x, o.y)) continue; const d = lcFar(this.x, this.y, o.x, o.y) + 0.3 * Math.abs(o.x - nhX(this.stretch)) + (o.rampart === 'ladder' ? 24 : 0); if (d < least) { least = d; best = o; } }
    if (best) { best.by = this; this.prey = best; }
  }
  update(step) {
    const t = cb.g, ms = t - this.since, e = nhIt(), h = cb.hero; this.moves = false; if (this.does === 'thrown') { const q = 1 - (1 - bdHeld(ms / 340, 0, 1)) ** 2; [this.x, this.y] = [0, 1].map(i => this.from[i] + (this.back[i] - this.from[i]) * q); if (ms >= 420) this.now('runs'); return; }
    if (this.does === 'strikes') { if (!this.did && ms >= 320) { this.did = true; this.lands(); } if (ms >= 560) this.now('runs'); return; }
    if (t >= this.looks || this.prey && !this.lives(this.prey)) { this.looks = t + 260; this.picks(); this.flees = !e?.scripted && nhRed(this.x, this.y) ? nhWayOut(this.x, this.y) : null; } else if (this.flees === null && !e?.scripted && Math.floor(t / 90) !== Math.floor((t - step) / 90) && nhRed(this.x, this.y)) this.flees = nhWayOut(this.x, this.y);
    const P = this.prey; let gx, gy, near = 5; if (e?.scripted) { const a = Math.PI * (1 - this.stretch / 5); gx = 120 + Math.cos(a) * 74; gy = 160 + Math.sin(a) * 74 * BK_FLAT; if (lcFar(gx, gy, h.x, h.y) < 30) gx = h.x + (gx < h.x ? -26 : 26); } else if (this.flees) [gx, gy] = this.flees; else if (P) { gx = P.x; gy = P.y; near = this.far + (P === e ? 6 : 0); } else { const [ux, uy] = bkToward(30 + 60 * this.stretch); gx = h.x + ux * 52; gy = h.y + uy * 52; }
    [gx, gy] = avKept(NH_ON, gx, gy); const d = lcFar(this.x, this.y, gx, gy); if (d <= near) { if (e?.scripted) this.way = nhSide(e.x - this.x, e.y - this.y); else if (P && !this.flees) this.strikes(P); else if (this.flees) this.flees = null; else this.way = nhSide(h.x - this.x, h.y - this.y); return; }
    const [ux, uy] = bdUnit(gx - this.x, gy - this.y), v = NH_HURRIES * (e?.scripted || this.flees ? 1.5 : 1) * step; let nx = this.x + ux * v, ny = this.y + uy * v; for (const f of nhAll('friend')) if (f !== this && f.fights) { const q = lcFar(nx, ny, f.x, f.y); if (q < 17 && q > 0.1) { nx += (nx - f.x) / q * 0.03 * step; ny += (ny - f.y) / q * 0.02 * step; } }          // (not two of them in one place)
    const G = nhOf().gate; if (G?.shuts() && (ny < G.y) !== (this.y < G.y)) ny = this.y; this.x = bdHeld(nx, NH_ON[0], NH_ON[2]); this.y = this.y > NH_ON[3] ? ny : bdHeld(ny, NH_ON[1], NH_ON[3]); this.moves = true; this.way = nhSide(ux, uy);
  }
  strikes(P) { this.aim = bdUnit(P.x - this.x, (P.y - this.y) / BK_FLAT); this.way = nhSide(P.x - this.x, P.y - this.y); this.now('strikes'); }
  lands() {                                            // it meets all who stand there
    const e = nhIt(), P = this.prey, x = this.x + this.aim[0] * this.far * 0.8, y = this.y + this.aim[1] * this.far * 0.8 * BK_FLAT; if (P === e && this.lives(e) && lcFar(e.x, e.y, this.x, this.y) < this.far + 26) nhLoses(e, NH_THEIR, e.x + (this.x - e.x) * 0.5, e.y - 34 - Math.random() * 24);
    for (const s of nhMen()) if (lcFar(s.x, s.y, x, y) <= 26) s.struck(this); for (const l of nhAll('ladder')) { const q = l.near(this.x); if (lcFar(q.x, q.y, x, y) <= 26) l.struck(); }
  }
  draw(ctx) {
    const P = this.who, t = cb.g, ms = t - this.since, act = this.does === 'thrown' ? 'hurt' : this.does === 'strikes' ? 'attack' : this.moves ? 'run' : 'idle', [, n, d] = P.anims[act] ?? P.anims.idle; nhShows(ctx, P, act, act === 'hurt' ? Math.floor(ms / 110) % 2 : act === 'attack' ? Math.min(n - 1, Math.floor(ms / d)) : Math.floor((t + this.stretch * 97) / (act === 'run' ? 75 : d)) % n, this.way, this.x, this.y);
  }
}
class NhPair {                                         // two who have come. With them there is a fire on the parapet and a flag, and nothing gets over the wall there, and no arrow comes down behind them
  constructor(stretch) { const x = nhX(stretch); Object.assign(this, { rampart: 'pair', ground: true, stretch, x, up: null, flares: -1e9, holds: new NhFriend(NH_PAIRS[stretch][1], x), fights: new NhFighter(NH_PAIRS[stretch][0], stretch) }); bdAdd(this); }
  update() { if (this.up !== null || this.holds.there === null) return; this.up = cb.g; const e = nhIt(); if (e && !e.scripted && !e.dead) ldSays(this.x, 30, NH_THEY_SAY[this.stretch], 1100, true); nhHeldNow(this.stretch); }                                                                     // (at the end he has something to say himself)
  shown(ctx) {
    if (this.up === null) return; const t = cb.g, ms = t - this.up, i = ms < 120 ? 0 : ms < 370 ? Math.min(3, 1 + Math.floor((ms - 120) / NH_STEP)) : t - this.flares < 300 ? 3 : 4 + Math.floor(ms / 90) % 6;
    blit(ctx, NH_PIC.pennant, Math.floor(t / 130) % 4 * 22, this.stretch * 34, 22, 34, this.x + 12, NH_SILL - 43); blit(ctx, NH_PIC.fire, i * 26, 0, 26, 38, this.x - 33, NH_SILL - 35);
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
function nhRed(x, y) {                                 // is it red there, and how much of its time is over? (0: it isn't)
  const K = nhOf(), M = K.mark; let k = 0; for (const r of nhAll('rain')) for (const [q, those] of r.warned()) if (q >= k && those.some(p => nhOnSquare(p, x, y))) k = Math.max(0.01, q); for (const o of [...nhAll('wave'), ...nhAll('ranks')]) if (o.red && o.red.landed === null && o.red.fill >= k && o.red.holds(x, y)) k = Math.max(0.01, o.red.fill);
  return M && M.landed === null && !M.shows && M.fill >= k && M.holds(Math.round(x), Math.round(y)) ? Math.max(0.01, M.fill) : k;
}
function nhWayOut(x, y, far = [10, 18, 27, 38, 50, 64, 80]) {                                                               // the nearest place where nothing comes down
  const G = nhOf().gate; let best = null, least = 1e9; for (const r of far) { if (r > least) break; for (let i = 0; i < 16; i++) { const [ux, uy] = uv(i * 22.5), p = [x + ux * r, y + uy * r]; if (r < least && avIn([CB.L + 11, 101, CB.R - 11, 296], ...p) && !(G?.shuts() && (Math.abs(p[1] - G.y) < 12 || (p[1] < G.y) !== (y < G.y))) && !nhRed(...p)) { least = r; best = p; } } } return best;
}

// ---- how it goes on
function nhStart(e, A) {
  const K = nhOf(), a = e.act = { kind: 'rampart', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true }; if (!K.on) { nhBegins(e, a); return; } const half = nhHalf(e); if (half && !K.roused) { K.roused = true; K.turn = 0; }                             // the second half begins with the night
  const turns = NH_TURNS[half], said = turns[K.turn++ % turns.length], id = said.replace('!', ''); nhGoesOn(e, a, nhCan(id, half), said.endsWith('!') && !nhAllHeld());                                                     // (when they are all held, there is no place for him out there)
}
function nhCan(id, half) {                             // whom should he tell to fall to, when nobody stands there? And where should they put their ladders, when there is no room, or it is all held?
  const men = nhMen().length; if (id === 'to' && men < 6) return nhOpen().length ? 'in' : 'him'; if (id === 'in' && (!nhOpen().length || men > NH_MOST[half] - 6)) return men < 6 ? 'him' : 'to'; return id;
}
function nhEnter(e, a, st) { const K = nhOf(); a.st = st; a.g0 = cb.g; a.did = false; e.since = cb.g; e.away = false; e.outside = K.beyond || K.crosses || st === 'waits' || st === 'ends'; }
function nhInto(e, st) { const a = nhAct(e) ?? (e.act = { kind: 'rampart', A: nhMove('in'), g0: cb.g, hit: Infinity, x: e.x, y: e.y, struck: true }); a.end = Infinity; a.rest = undefined; nhEnter(e, a, st); }                  // whatever he was about to do
function nhRests(e, a, ms = BOSSES[e.boss].rest[nhHalf(e)]) { e.outside = nhOf().beyond; a.end = cb.g; a.rest = ms; }
const nhFaces = e => { e.aim = bkSees(e, cb.hero.x, cb.hero.y); };
function nhBegins(e, a) {                              // the top of Wickhaven's wall. (There are no broken columns: only the parapet, and the step before it)
  const K = nhOf(); K.on = true; [e.x, e.y] = NH_BEGINS; e.aim = 90; ssTurned(e); PILLARS.length = 0; PILLARS.push(Object.assign([CB.L - 20, NH_EDGE, CB.W + 40, 130], { hall: true })); a.id = 'in'; a.A = { id: 'begins', name: 'The Night Herald' };
  bdAdd({ rampart: 'air', ground: true, update: step => nhLives(e, step) }); bdAdd({ rampart: 'bump', sortY: () => cb.hero.y, draw: nhBump }); nhEnter(e, a, 'waits');
}
function nhLives(e, step) {                            // whatever he does
  const K = nhOf(), t = cb.g; if (e.dead) return; for (const q of K.due.filter(d => t >= d[0])) { K.due.splice(K.due.indexOf(q), 1); q[1](); }                                                                           // what he has told them, a wave at a time
  if (!e.scripted) e.hp = Math.max(e.hp, NH_LEAST); if (K.beyond && !e.act) e.y = Math.max(NH_OVERLOOKS, e.y - 0.07 * step); nhUnder(e, step); NH_GREAT.forEach((g, i) => { if (K.rose[i] !== null && t >= K.treads[i]) { K.treads[i] = t + 2600 + 400 * i; nhTopples(g[1], 44); vgShakes(1, 140); } });          // (and those great ones trample about among the army)
  if (!e.scripted && e.hp <= NH_LEAST && !K.inside) nhEnds(e);
}
function nhOff() {                                     // what he was about to do is off, and what they were about to do
  const K = nhOf(); K.mark = null; K.due = []; for (const kind of ['rain', 'wave', 'ranks', 'gate', 'night']) for (const o of nhAll(kind)) o.callsOff(); for (const s of nhAll('sound')) s.until = cb.g; nhUncovers();
}
function nhGoesOn(e, a, id, out) {
  const K = nhOf(), h = cb.hero; a.id = id; a.A = id === 'to' ? { ...nhMove('in'), name: 'Fall To' } : nhMove(id === 'back' ? 'in' : id); K.mark = null; K.order = null; K.word = -1; K.n = 0; if (id === 'back') { nhFallsBack(e, a); return; }
  if (id === 'keeper') nhGoes(e, a, nhAway(e, 92), 'level'); else if (id === 'gate') nhGoes(e, a, [bdHeld(h.x + (h.x < 120 ? 46 : -46), CB.L + 60, CB.R - 60), 140], 'hand_up'); else if (id === 'night') nhGoes(e, a, nhAway(e, 78), 'night_up'); else nhGoes(e, a, nhPlace(e, out), 'breath', out);
  if (nhFirst(id)) cbLog({ in: 'He blows, and all of them wait for the word. Strike him while he does', to: 'Fall to: all who stand in rank swing their spears round at once', rain: 'Fall like rain: none behind a stretch that is held', him: 'Fall on him: eight at a time, one on Lio and seven round him', keeper: 'One blast after another, and there is a hole in each, now left, now right', gate: 'The gate falls, again and again, and the last time it stays. Be on his side of it', night: 'The night comes down, three pieces of it' }[id]);
}
function nhPlace(e, out) {                             // over a stretch that nobody holds, not beside Lio, and not where he has just been
  const K = nhOf(), h = cb.hero; let best = 0, least = Infinity; for (const i of nhAllHeld() ? K.held.keys() : nhOpen()) { const bad = Math.abs(Math.abs(nhX(i) - h.x) - (out ? 60 : 104)) + Math.random() * 30 + (i === K.called ? 50 : 0); if (bad < least) { least = bad; best = i; } }
  K.called = best; return out ? [bdHeld(nhX(best) + 20, CB.L + 34, CB.R - 34), NH_BEYOND] : [nhX(best), 142 + Math.random() * 14];
}
function nhAway(e, far) {                              // he stays where he is if there is room between them
  const h = cb.hero, [x0, y0, x1, y1] = NH_ROOM; if (!nhOf().beyond && lcFar(e.x, e.y, h.x, h.y) >= far && lcFar(e.x, e.y, h.x, h.y) < far + 60) return [e.x, e.y]; let best = [e.x, e.y], least = Infinity;
  for (let i = 0; i < 40; i++) { const p = [x0 + Math.random() * (x1 - x0), y0 + Math.random() * (y1 - y0)], bad = Math.abs(lcFar(...p, h.x, h.y) - far - 20) + Math.hypot(p[0] - e.x, p[1] - e.y) * 0.12 + (p[1] > h.y ? 40 : 0); if (bad < least) { least = bad; best = p; } } return best;                                          // (and not before him: one wouldn't see him)
}
function nhGoes(e, a, to, then, out = false) {
  const K = nhOf(), half = nhHalf(e); K.from = [e.x, e.y]; K.out = out; K.crosses = K.beyond !== out; K.goal = (out ? to : avKept(then === 'back_windup' ? NH_NEAR : NH_ROOM, ...to)).map(Math.round); K.then = then; K.right = K.goal[0] < cb.hero.x; const d = Math.hypot(K.goal[0] - e.x, K.goal[1] - e.y); if (!K.crosses && d < 7) { nhArrives(e, a); return; }
  K.long = 260 + d * (half ? 2.9 : 3.4); if (K.crosses) K.long = Math.max(K.long, NH_CROSSES[half]); nhEnter(e, a, 'glides'); e.aim = glDir(Math.atan2(K.goal[1] - e.y, K.goal[0] - e.x) * 180 / Math.PI) * 45;
}
function nhFlies(e, a, ms) {
  const K = nhOf(), k = bdHeld(ms / K.long, 0, 1), q = k * k * (3 - 2 * k); [e.x, e.y] = [0, 1].map(i => Math.round(K.from[i] + (K.goal[i] - K.from[i]) * q)); if (K.crosses) { e.gbLift = Math.round(NH_OVER * 4 * k * (1 - k)); if (k >= 0.5) K.beyond = K.out; }                                       // over the wall: and as he is higher than it he is on its other side
  if (K.long - ms < 260) { if (K.then === 'breath') e.aim = K.right ? 315 : 225; else nhFaces(e); } if (k >= 1) nhArrives(e, a);                                                                                         // (he comes round before he is there)
}
function nhArrives(e, a) {
  const K = nhOf(); e.gbLift = 0; if (K.crosses) K.beyond = K.out; K.crosses = false; if (K.then === 'rest') { nhRests(e, a); return; } if (K.then === 'breath') e.aim = K.right ? 315 : 225; K.at = [e.x, e.y]; nhEnter(e, a, K.then); if (['hand_up', 'night_up', 'back_windup'].includes(K.then)) nhSpeaks(e, a);                                     // (to blow: his back to us, and his horn over the wall)
}
const nhBeside = e => [e.x + NH_BESIDE[0] * (nhOf().right ? 1 : -1), e.y + NH_BESIDE[1]];                                   // beside his chest, on bare stone
function nhSpeaks(e, a, words = NH_ORDERS[a.id]) { const K = nhOf(); K.order = new NhOrder(words, nhBeside(e), K.right); K.order.says(); }          // what he does himself he says, too

// ---- his orders
function nhBlows(e, a, ms) {
  const K = nhOf(), words = NH_ORDERS[a.id], i = Math.floor(ms / nhFor(e, 'words')); if (K.word >= 0 && nhAllHeld() && ms >= 440) { nhBreaksOff(e); nhFlare(); cbLog('Six races blow back'); return; }                               // there are six of them, and they are louder
  if (i > K.word) { if (i >= words.length) { K.order?.goes(); nhEnter(e, a, 'heard'); nhCarriedOut(e, a); return; } K.word = i; nhWord(e, a); }
}
function nhWord(e, a) {                                // it stands there, and it runs over the floor
  const K = nhOf(); K.order ??= new NhOrder(NH_ORDERS[a.id], nhBell(e, 'word', 1), K.right); K.order.says(); nhHears(e.x); if (!K.beyond) new NhSound(e.x, e.y, 'ring'); nhOnce('sound', 30, 30, 15, 15, 3, 70, ...nhBell(e, 'word', 0), e.view ?? 2, true); vgShakes(1, 130);
}
function nhCarriedOut(e, a) {                          // they have heard all of it
  const K = nhOf(), half = nhHalf(e); if (a.id === 'in') nhFallIn(e); else if (a.id === 'to') new NhRanks(NH_SPEARS[half]); else if (a.id === 'rain') new NhRain(NH_VOLLEYS[half]); else nhOnHim(NH_WAVES[half]);
}
function nhOnHim(W, late = 0) { const K = nhOf(); for (let i = 0; i < W[0]; i++) K.due.push([cb.g + late + i * W[2], () => new NhWave(W)]); }
function nhFallIn(e) {                                 // ladders all along the wall, in every gap that nobody holds, and up they come
  const K = nhOf(), half = nhHalf(e), all = nhAll('soldier').filter(s => s.does !== 'fallen' && s.does !== 'leaps'), up = nhAll('ladder').filter(l => l.does !== 'goes'), file = x => nhFile(x).filter(p => all.every(s => Math.hypot(s.spot[0] - p[0], s.spot[1] - p[1]) > 8));
  const gaps = nhShuffled(nhOpen().flatMap(i => [-1, 1].map(side => [i, side, nhX(i) + 20 * side])).filter(([i, side, x]) => up.every(l => l.stretch !== i || l.side !== side) && !(K.beyond && Math.abs(x - e.x) < 26))).map(g => [...g, file(g[2])]).sort((p, q) => q[3].length - p[3].length);          // (not where he hangs himself, and first where nobody stands yet)
  let room = NH_MOST[half] - nhMen('waits', 'climbs', 'jumps', ...NH_READY).length;
  for (const [i, side, , free] of gaps.slice(0, NH_LADDERS[half])) { const n = Math.min(NH_CLIMB[half], room, free.length); if (n > 0) { new NhLadder(i, side, free.slice(0, n)); room -= n; } }
}
function nhBreaksOff(e) {                              // all that they have heard is "fall"
  const K = nhOf(), at = nhBell(e, 'word', 1); K.broken++; K.open = cb.g + NH_OWN.broken[0] + NH_REELS[K.word <= 0 ? 0 : 1]; K.order?.falls(e.y + 6); K.order = null; nhOff(); for (const l of nhAll('ladder')) l.callsOff(); for (const s of nhAll('soldier')) s.falls(1 + Math.hypot(s.x - e.x, s.y - e.y) * 2);
  nhTopples(e.x); for (const row of [5, 1, 2]) new NhShard(...at, e.y + 4, row); vgShakes(5, 300); nhLoses(e, NH_BROKEN, e.x, e.y - 66); nhInto(e, 'broken'); for (const i of nhOpen().sort((p, q) => Math.abs(nhX(p) - e.x) - Math.abs(nhX(q) - e.x)).slice(0, K.broken === 1 ? 2 : 1)) nhCome(i);
  if (K.broken === 1) { ldSays(120, 266, "I'M NOT HOLDING IT ALONE.", 1100, true); cbLog('All they have heard is "Fall…". And they do'); }
}
function nhCome(stretch) { const K = nhOf(); K.held[stretch] = true; K.pairs.push(new NhPair(stretch)); cbLog(`${NH_PAIRS[stretch][1]} holds the wall now, and ${NH_PAIRS[stretch][0]} fights at Lio's side (${K.pairs.length} of 6)`); }
function nhHeldNow(stretch) {                          // they are there. Behind two stretches that are held somebody great looks over the wall
  for (const l of nhAll('ladder')) if (l.stretch === stretch) l.goes(true); const up = nhOf().pairs.filter(p => p.up !== null).map(p => p.stretch); NH_GREAT.forEach((g, i) => { if (up.includes(g[3]) && up.includes(g[4])) nhRises(i); });
}
function nhFlare() { for (const p of nhOf().pairs) p.flares = cb.g; new NhSound(120, 96, 'push', { kind: true, fast: 0.4, most: 330 }); vgShakes(3, 260); }

// ---- Fall Back: his horn, there and back, and in the second half once more, all round
function nhFallsBack(e, a) {                           // he goes for Lio. (Not before him: one wouldn't see him)
  const h = cb.hero, K = nhOf(); a.id = 'back'; a.A = { ...nhMove('in'), name: 'Fall Back' }; K.mark = null; K.n = 0; let best = [e.x, e.y], least = Infinity;
  for (let i = 0; i < 12; i++) { const [ux, uy] = bkToward(i * 30), p = [h.x + ux * NH_BY, h.y + uy * NH_BY], q = avKept(NH_NEAR, ...p), bad = Math.hypot(q[0] - e.x, q[1] - e.y) + 3 * Math.hypot(p[0] - q[0], p[1] - q[1]) + (q[1] > h.y + 6 ? 50 : 0); if (bad < least) { least = bad; best = q; } }
  nhGoes(e, a, best, 'back_windup'); if (nhFirst('back')) cbLog('He is angry: he swings his horn like a club, there and back');
}
function nhNextTo(e) { const h = cb.hero, K = nhOf(), d = lcFar(e.x, e.y, h.x, h.y), go = bdHeld(d - NH_BY, 0, 62), [ux, uy] = bdUnit(h.x - e.x, (h.y - e.y) / BK_FLAT); K.from = [e.x, e.y]; K.at = avKept(NH_NEAR, e.x + ux * go, e.y + uy * go * BK_FLAT).map(Math.round); }          // after him, before the next stroke
function nhFollows2(e, k) { const K = nhOf(), q = 1 - (1 - bdHeld(k / 0.45, 0, 1)) ** 2; [e.x, e.y] = [0, 1].map(i => Math.round(K.from[i] + (K.at[i] - K.from[i]) * q)); }
function nhAimsIt(e, k, until, half) {                 // a red fan that goes round with him, and then it stays
  const K = nhOf(), h = cb.hero; if (k < until || !K.mark) { const d = Math.hypot(h.x - K.at[0], (h.y - K.at[1]) / BK_FLAT) || 1; K.way = [(h.x - K.at[0]) / d, (h.y - K.at[1]) / BK_FLAT / d]; nhFaces(e); const deg = Math.atan2(K.way[1], K.way[0]) * 180 / Math.PI; if (!K.mark || Math.abs(angDiff(deg, K.mark.deg)) > 4) K.mark = Object.assign(kgFan(...K.at, NH_SWINGS, deg, half), { deg, half }); } K.mark.fill = k;
}
function nhSwings(e) {                                 // it doesn't ask whom it meets
  const K = nhOf(), M = K.mark, holds = (x, y) => M.holds(Math.round(x), Math.round(y)); M.landed = cb.g; vgShakes(4, 220); nhHarms('back', holds, e.x, e.y); for (const s of nhMen()) if (holds(s.x, s.y)) s.falls(); nhRips(e, M.deg, M.half);
}
function nhRips(e, deg, half) {                        // the flagstones fly up all along its way, from his right to his left, and the air hums after it
  for (const r of [50, 88]) { const n = Math.max(1, Math.round(half * r / 900)); for (let i = -n; i <= n; i++) { const [ux, uy] = bkToward(deg - i * half / (n + 0.4)); nhOnce('crash', 40, 26, 20, 22, 6, 70, e.x + ux * r, e.y + uy * r, 0, false, 8 * (i + n)); } }
  new NhSound(e.x, e.y, 'push', { way: uv(deg), wide: half * Math.PI / 180, past: true, fast: 0.34, most: NH_SWINGS + 6 });
}
function nhRound(e, passed) {                          // and all round: red is what it hasn't passed yet
  const K = nhOf(), wide = 360 - passed; if (wide <= 0) { K.mark = null; return; } const fill = K.mark?.fill ?? 0, deg = K.turns - passed - wide / 2; K.mark = Object.assign(kgFan(...K.at, NH_SWINGS, deg, wide / 2), { deg, half: wide / 2, fill });
}
function nhGoesRound(e, ms) {                          // an eighth of the circle with every drawing
  const K = nhOf(), i = Math.min(8, Math.floor(ms / NH_STEP) + 1); while (K.eighth < i) {
    const mid = K.turns - 22.5 - 45 * K.eighth, at = K.at, holds = (x, y) => lcFar(...at, x, y) <= NH_SWINGS && Math.abs(angDiff(Math.atan2((y - at[1]) / BK_FLAT, x - at[0]) * 180 / Math.PI, mid)) <= 25; K.eighth++; e.aim = glDir(mid) * 45; ssTurned(e); vgShakes(3, 120); nhHarms('round', holds, e.x, e.y); for (const s of nhMen()) if (holds(s.x, s.y)) s.falls();
    const spots = [[50, 0], [88, -11], [88, 12]]; for (const [r, off] of spots) { const [ux, uy] = bkToward(mid - off); nhOnce('crash', 40, 26, 20, 22, 6, 70, e.x + ux * r, e.y + uy * r); } nhRound(e, 45 * K.eighth);
  }
}
function nhLeaves(e, a) {                              // and off he goes, to the side where there is more room
  const h = cb.hero, far = 112 + 38 * Math.random(), left = h.x - NH_ROOM[0] > NH_ROOM[2] - h.x; nhGoes(e, a, [h.x + (left ? -far : far), NH_ROOM[1] + Math.random() * 60], 'rest');
}

// ---- The Keeper Falls
const nhToHim = e => { const h = cb.hero, d = Math.hypot(h.x - e.x, (h.y - e.y) / BK_FLAT) || 1; return [(h.x - e.x) / d, (h.y - e.y) / BK_FLAT / d]; };
function nhLevels(e, k) {                              // it goes round to him, and then it stays
  const K = nhOf(); if (k < 0.8 || !K.mark) { K.way = nhToHim(e); nhFaces(e); const deg = Math.atan2(K.way[1], K.way[0]) * 180 / Math.PI; if (!K.mark || Math.abs(angDiff(deg, K.mark.deg)) > 4) K.mark = Object.assign(kgFan(e.x, e.y, 84, deg, NH_WIDE), { deg, shows: true }); } K.mark.fill = k;
}
function nhBlasts(e, a, ms) {
  const K = nhOf(), h = cb.hero, half = nhHalf(e), i = Math.floor(ms / nhFor(e, 'blasts')); if (i <= K.word) return; if (i >= NH_BLASTS[half]) { K.order?.goes(); nhEnter(e, a, 'spent'); return; } K.word = i; if (i > 0) { K.way = nhToHim(e); nhFaces(e); }
  K.order ??= new NhOrder(NH_ORDERS.keeper, nhBeside(e), K.right); if (i < 3) K.order.says(); const d = lcFar(e.x, e.y, h.x, h.y), off = Math.atan(30 / Math.max(50, d)), mid = Math.atan2(K.way[1], K.way[0]), clear = side => inArena(e.x + Math.cos(mid + side * off) * d, e.y + Math.sin(mid + side * off) * d * BK_FLAT, 4); let side = (i + K.turn) % 2 ? -1 : 1; if (!clear(side) && clear(-side)) side = -side;          // now left of him, now right (but not beyond the edge of the wall)
  new NhSound(e.x, e.y, 'wave', { way: K.way, wide: NH_WIDE * Math.PI / 180, gap: side * off, hole: Math.atan(21 / Math.max(60, d)), fast: half ? 0.17 : 0.15, most: 330, loud: true }); nhOnce('sound', 30, 30, 15, 15, 3, 70, ...nhBell(e, 'blast', 0), e.view ?? 2, true); vgShakes(3, 180);
}

// ---- The Gate Falls
function nhTeeth(e, k) {                               // where it comes down: over Lio, and the last time across the middle
  const K = nhOf(), last = K.n >= NH_GATES[nhHalf(e)] - 1; if (!K.mark || !last && k < 0.42) { const y = last ? NH_GATE : Math.round(bdHeld(bdAhead(cb.hero, 200)[1], 128, 270)); if (!K.mark || Math.abs(y - K.mark.y) > 2) { K.mark = Object.assign(avLane(CB.L, y, CB.R, y, NH_TEETH / LC_LEAN), { y }); } } K.mark.fill = k; nhFaces(e);
}
function nhGateIsDown(G) {
  const K = nhOf(), h = cb.hero, back = h.y <= G.y; if (K.mark) K.mark.landed = cb.g; for (const s of nhMen()) if (Math.abs(s.y - G.y) <= NH_TEETH) s.falls(); nhHarms('gate', (x, y) => Math.abs(y - G.y) <= NH_TEETH, h.x, G.y + (back ? 2 : -2)); if (G.stays && Math.abs(h.y - G.y) < 11) h.y = G.y + (back ? -11 : 5);          // to the side on which he is
}
function nhGateStands(e, a) {
  const K = nhOf(); if (cb.hero.y < NH_GATE) { nhEnter(e, a, 'shut_in'); if (nhFirst('shut_in')) cbLog('He has shut himself in with Lio'); return; }                                                                 // or not: and nobody disturbs him
  let id = NH_BEHIND[K.behind++ % 3]; if (id === 'to' && nhMen().length < 6) id = 'him'; a.id = id; a.A = id === 'to' ? { ...nhMove('in'), name: 'Fall To' } : nhMove(id); K.order = null; K.right = e.x < cb.hero.x; e.aim = K.right ? 315 : 225; nhEnter(e, a, 'breath');
}

// ---- Night Falls
const nhPiece = () => nhPiece.mark ??= avMark([120 - NH_HALF[0], 150 - NH_HALF[1], 120 + NH_HALF[0], 150 + NH_HALF[1]], (x, y) => Math.hypot((x - 120) / NH_HALF[0], (y - 150) / NH_HALF[1]) <= 1, (x, y, k) => Math.hypot((x - 120) / NH_HALF[0], (y - 150) / NH_HALF[1]) >= 1 - k);          // it follows him: so it is made once, and moved
function nhFollows([x, y]) { const M = nhPiece(); x = Math.round(x); y = Math.round(y); return { x, y, fill: 0, landed: null, holds: (px, py) => Math.hypot((px - x) / NH_HALF[0], (py - y) / NH_HALF[1]) <= 1, draw(ctx) { M.fill = this.fill; M.landed = this.landed; ctx.save(); ctx.translate(x - 120, y - 150); M.draw(ctx); ctx.restore(); } }; }
function nhLies(N) {                                   // it has come down, and whoever stands under it is gone
  const K = nhOf(), e = nhIt(), h = cb.hero; if (K.mark) K.mark.landed = cb.g; vgShakes(3, 220); for (const s of nhMen()) if (N.holds(s.x, s.y)) s.until = cb.g; for (const f of nhAll('friend')) if (f.fights && N.holds(f.x, f.y)) f.thrown(N.x, N.y, 40);
  if (e && !e.dead && !e.scripted && !K.inside && N.holds(h.x, h.y) && cb.g - cb.lastStep > cbMoves().step.untouchable_ms && !ssAloft(h) && !h.held) nhCovers(h, N);
}
function nhUnder(e, step) {                            // who is under it goes slowly, and cuts himself out
  const K = nhOf(), N = K.night, by = K.inside; if (!by || !N) return; const [mx, my] = cb.move; let dx = by.x + mx * NH_CREEPS * step - N.x, dy = by.y + 2 + my * NH_CREEPS * step - N.y; const far = Math.hypot(dx / NH_HALF[0], dy / NH_HALF[1]); if (far > 0.84) { dx *= 0.84 / far; dy *= 0.84 / far; }
  [by.x, by.y] = avKept([CB.L + 14, 98, CB.R - 14, 292], N.x + dx, N.y + dy); by.y -= 2; if (K.cuts >= NH_CUTS || cb.g - K.covered > NH_COVERED) { N.opens(); nhUncovers(); }
}
function nhCovers(h, N) {
  const K = nhOf(), by = { x: h.x, y: h.y - 2, cuts: () => { if (cb.g - K.cutAt < 120) return; K.cutAt = cb.g; K.cuts++; vgShakes(2, 110); cbImpact('slash-hit', h.x, h.y - 10); } }; K.inside = by; K.night = N; K.covered = K.cutAt = cb.g; K.cuts = 0;
  Object.assign(h, { held: { by, until: Infinity }, hidden: { from: 0, to: Infinity }, seq: null, slide: null, knock: null, toss: null, ride: null }); cb.charging = cb.down = null; cb.queued = false; cb.combo = 0; h.busyUntil = cb.g; nhOnHim([1, 1050, 0], 420); if (nhFirst('under')) cbLog('He is under it. It is thin: three blows');                                               // (he has a moment)
}
function nhUncovers() { const K = nhOf(), h = cb.hero; if (!K.inside) return; K.inside = K.night = null; h.held = h.hidden = h.knock = h.toss = null; h.inv = Math.max(h.inv, cb.g + 450); cb.stepFrom = null; }

// ---- one step of a move; at its end he rests (gbStep)
function nhStepOn(e) {
  const a = e.act, K = nhOf(), h = cb.hero, half = nhHalf(e), ms = cb.g - a.g0, over = ms >= nhFor(e, a.st), k = bdHeld(ms / nhFor(e, a.st), 0, 1), next = st => nhEnter(e, a, st);
  switch (a.st) {
    case 'waits':
      for (let i = 0; i < 3; i++) if (ms >= 200 + 780 * i && nhFirst('says' + i)) { nhTells(['THE KEEPER FALLS.', 'THE LIGHT FALLS.', 'IT ALWAYS FALLS.'][i], 120, 100, 720); nhHears(e.x); } if (over) { ldSays(120, 266, 'NOT THIS TIME.', 800, true); cbLog('"The Keeper falls. The light falls. It always falls."'); nhRests(e, a, 200); } break;
    case 'glides': nhFlies(e, a, ms); break;
    case 'breath': if (over) { K.word = -1; K.order = null; next('words'); } break;
    case 'words': nhBlows(e, a, ms); break;
    case 'heard': if (over) next('lowers'); break;
    case 'lowers': if (over) { K.gate?.lifts(); K.gate = null; nhRests(e, a, K.beyond ? NH_LOOKS_ON[a.id] : { to: 900, rain: 1500, him: 1000 }[a.id]); } break;
    case 'broken': if (over) next('reel'); break;
    case 'reel': if (cb.g >= K.open) nhFallsBack(e, a); break;
    case 'back_windup': nhAimsIt(e, k, 0.34, NH_ROUND[0]); if (over) { next('back'); K.order?.says(); } break;
    case 'again_windup': nhFollows2(e, k); nhAimsIt(e, k, 0.3, NH_ROUND[1]); if (over) next('back'); break;
    case 'round_windup': nhFollows2(e, k); if (!K.mark) { K.turns = 90 + 112.5; K.eighth = 0; nhRound(e, 0); } K.mark.fill = k; e.aim = 180; if (over) next('round'); break;                                                                      // (it begins on his left hand, as we see him, and goes over the front)
    case 'back': if (!a.did && ms >= NH_STEP) { a.did = true; nhSwings(e); } if (K.n < 1 + half ? ms >= 332 : over) { K.n++; if (K.n > 1 + half) { nhLeaves(e, a); break; } K.order?.goes(); K.order = null; nhNextTo(e); K.mark = null; next(K.n === 1 ? 'again_windup' : 'round_windup'); } break;
    case 'round': nhGoesRound(e, ms); if (over) nhLeaves(e, a); break;
    case 'level': nhLevels(e, k); if (over) { K.mark.landed = cb.g; K.word = -1; K.order = null; next('blasts'); } break;
    case 'blasts': nhBlasts(e, a, ms); break;
    case 'spent': if (over) nhRests(e, a); break;
    case 'hand_up': case 'hand_again': nhTeeth(e, k); if (over) { if (K.n) nhSpeaks(e, a, ['FALLS']); else K.order?.says(); next('hand_down'); } break;
    case 'hand_down': if (!a.did && ms >= NH_STEP) { a.did = true; K.gate = new NhGate(K.mark.y, K.n >= NH_GATES[half] - 1); } if (over && K.gate?.fell && cb.g - K.gate.fell >= 70) { K.order?.goes(); K.order = null; if (K.gate.stays) nhGateStands(e, a); else { K.n++; K.mark = null; next('hand_again'); } } break;
    case 'shut_in': nhFaces(e); if (over) { K.gate?.lifts(); K.gate = null; nhFallsBack(e, a); } break;
    case 'night_up': case 'night_again': if (ms < (K.n ? 100 : nhFor(e, a.st) - 600) || !K.mark) K.mark = nhFollows(avKept([CB.L + 40, 128, CB.R - 40, 276], ...bdAhead(h, 119))); K.mark.fill = k; nhFaces(e); if (over) { if (K.n) nhSpeaks(e, a, ['FALLS']); else K.order?.says(); next('night_down'); } break;                                              // it follows him, and then it doesn't
    case 'night_down': if (!a.did && ms >= NH_STEP) { a.did = true; new NhNight(K.mark.x, K.mark.y); } if (over) { K.order?.goes(); K.order = null; K.n++; if (K.n < NH_PIECES && !K.inside) { K.mark = null; next('night_again'); } else nhRests(e, a, K.inside ? 900 : undefined); } break;
    case 'ends': nhEndsSo(e, a, ms); break;
  }
}
const nhBlown = (ms, whole, more) => ms < NH_STEP * 2 ? Math.floor(ms / NH_STEP) : more && ms >= Math.floor(whole / NH_STEP - 1) * NH_STEP ? 4 : 2 + Math.floor(ms / NH_STEP) % 2;          // a word: past its mark, on it, and it trembles as long as it sounds; and a breath before the next
function nhPose(e, a, t = cb.g) {                      // which of his drawings is up: [action, drawing]
  const A = BOSSES[e.boss].anims, loops = (act, ms) => { const [, n, d] = A[act]; return [act, Math.floor(ms / d) % n]; }; if (!a?.st) return loops('idle', Math.max(0, t - (e.since ?? 0))); const [, , act, seen] = NH_OWN[a.st], ms = Math.max(0, t - a.g0), K = nhOf(), T = NH_ENDS;
  if (a.st === 'words') { const all = nhFor(e, 'words'); return ['word', nhBlown(ms % all, all, K.word + 1 < NH_ORDERS[a.id].length)]; } if (a.st === 'blasts') return ['blast', Math.min(3, Math.floor(ms % nhFor(e, 'blasts') / NH_STEP))]; if (a.st === 'round') return ['back', ms < 8 * NH_STEP ? 1 : ms < 9 * NH_STEP ? 4 : 5];
  if (a.st === 'ends') return ms < T[0] ? loops('glide', ms) : ms < T[1] ? ['last', nhBlown((ms - T[0]) % 900, 900, K.word < 2)] : ms < T[2] ? ['shatter', Math.min(4, Math.floor((ms - T[1]) / NH_STEP))] : ms < T[3] ? loops('ask', ms - T[2]) : ['death', Math.min(13, Math.floor((ms - T[3]) / NH_STEP))];
  return seen ? [act, seen[bdHeld(Math.floor(ms / nhFor(e, a.st) * seen.length), 0, seen.length - 1)]] : loops(act, ms);
}

// ---- the end: it doesn't fall
function nhEnds(e) {
  const K = nhOf(), a0 = nhAct(e); if (a0?.st === 'words') K.order?.falls(e.y + 6); else K.order?.goes(); K.last = true; nhOff(); K.gate = null; e.scripted = true; e.hp = 0; e.venom = e.burn = e.chill = e.static = e.dazzleUntil = 0; e.frozenUntil = e.stunUntil = e.pinnedUntil = e.statueUntil = 0;
  for (const l of nhAll('ladder')) l.goes(true); for (const s of nhAll('soldier')) s.falls(1 + Math.hypot(s.x - e.x, s.y - e.y) * 1.6); K.from = [e.x, e.y]; K.goal = [120, 156]; K.word = -1; K.order = null; K.crosses = false; K.beyond = false; e.gbLift = 0; nhInto(e, 'ends'); e.act.A = { id: 'last', name: 'It always falls' };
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
  const K = cb.rampart; if (!K?.on) return; const t = cb.g, e = nhIt(); blit(ctx, NH_PIC.sky, 0, 0, 800, 124, -280, -48);
  for (let i = 0; i < NH_BLOCKS; i++) { const ms = t - K.heard[i], f = nhShown(i), up = ms >= 0 && ms < 180 && f < 4 ? ms < 90 ? 3 : 1 : 0; blit(ctx, NH_PIC.army, f * 28, i * 5 % 6 * 36, 28, 36, nhBlock(i) - 14, NH_SILL - 32 - up); }
  NH_GREAT.forEach(([who, x, y], i) => { if (K.rose[i] === null) return; const P = nhWho(who), [w, h] = P.frame, k = bdHeld((t - K.rose[i]) / 900, 0, 1), trod = K.treads[i] - t > 2400 ? 2 : 0; blit(ctx, P.sheet, Math.floor(t / 167) % 8 * w, 0, w, h, x - P.anchor[0], Math.round(y + trod + 70 * (1 - k) ** 2 - 5 * Math.sin(k * Math.PI)) - P.anchor[1]); });
  for (const b of nhAll('brand')) if (b.burns !== null || t - b.born >= b.long * 0.52) b.shown(ctx); for (const l of nhAll('ladder')) l.shown(ctx); for (const s of nhMen('climbs')) s.shown(ctx); for (const s of nhMen('leaps')) if (s.behind()) s.shown(ctx); if (K.beyond && e && !e.dead) { K.draws = true; gbDraw(ctx, e); K.draws = false; }
  cbPic(ctx, NH_PIC.wall); for (const p of K.pairs) p.shown(ctx); for (const r of nhAll('rain')) r.marks(ctx); if (K.mark) K.mark.draw(ctx); nhSounds(ctx); for (const f of nhAll('friend')) if (f.fights) blit(ctx, NH_PIC.halo, Math.floor(t / 260) % 2 * 30, f.stretch * 16, 30, 16, Math.round(f.x) - 15, Math.round(f.y) - 8);
}
const NH_TONES = [[[0.98, 0.95, 0.88], [0.86, 0.72, 0.62], [0.55, 0.36, 0.5]], [[1, 0.93, 0.68], [0.96, 0.72, 0.32], [0.78, 0.46, 0.24]]].map(set => set.map(c => lcHue(...c)));          // what he blows; and what ours do: gold
const NH_WAYS = 1440, nhWay = i => (i + 0.5) / NH_WAYS * Math.PI * 2 - Math.PI, NH_TREMBLES = Array.from({ length: 6 }, (_, b) => Float32Array.from({ length: NH_WAYS }, (_, i) => 1.2 * Math.sin(nhWay(i) * 11 + b * 1.05) * Math.sin(nhWay(i) * 5 - b * 2.1 + 1)));          // by direction: how far a line trembles off its place, in six drawings
function nhRims(s) {                                   // by direction: how far it is from there to where nothing sounds (below 0: there)
  const n = s.quiet.length; if (s.rims && s.rimsOf === n) return s.rims; s.rimsOf = n; return s.rims = Float32Array.from({ length: NH_WAYS }, (_, i) => { const a = nhWay(i); let q = s.wide < Math.PI ? s.wide - nhTurned(a - s.mid) : 9; if (s.hole) q = Math.min(q, nhTurned(a - s.mid - s.gap) - s.hole); for (const [way, half] of s.quiet) q = Math.min(q, nhTurned(a - way) - half); return q; });
}
function nhSounds(ctx) {                               // pixel by pixel: three lines, one behind the other, the first the brightest; they tremble; and before it ends it comes apart (sound.gdshader). Along each row only the two stretches that lie on the ring
  const those = nhAll('sound'); if (!those.length) return; const W = STAGE.W, H = CB.H, X = STAGE.X, p = glPad('nh-sound', W, H), d = nhSounds.data ??= p.createImageData(W, H), px = new Uint32Array(d.data.buffer), beat = NH_TREMBLES[Math.floor(cb.g / 66) % 6], turn = NH_WAYS / (Math.PI * 2); px.fill(0);
  for (const s of those) {
    const R = s.radius(), left = 1 - R / s.most, rims = nhRims(s), tones = NH_TONES[s.kind ? 1 : 0], out = R + 3, ins = Math.max(0, R - 12.5), y0 = Math.max(s.kind ? 0 : NH_EDGE, Math.floor(s.y - out * BK_FLAT)), y1 = Math.min(H - 1, Math.ceil(s.y + out * BK_FLAT));          // (not up the wall; but ours goes out over all of them)
    for (let y = y0; y <= y1; y++) {
      const dy = (y + 0.5 - s.y) / BK_FLAT, q = dy * dy; if (q > out * out) continue; const far = Math.sqrt(out * out - q), near = q < ins * ins ? Math.sqrt(ins * ins - q) : 0;
      for (let side = 0; side < (near ? 2 : 1); side++) {
        const x0 = Math.max(0, Math.ceil((near ? side ? s.x + near : s.x - far : s.x - far) - X - 0.5)), x1 = Math.min(W - 1, Math.floor((near ? side ? s.x + far : s.x - near : s.x + far) - X - 0.5));
        for (let x = x0, i = y * W + x0; x <= x1; x++, i++) {
          if (left < 0.22 && (x + y & 1)) continue; const dx = x + 0.5 + X - s.x, r = Math.sqrt(dx * dx + q), ax = dx < 0 ? -dx : dx, ay = dy < 0 ? -dy : dy, m = ax > ay ? ay / ax : ax / ay, m2 = m * m; let a = ((-0.0464964749 * m2 + 0.15931422) * m2 - 0.327622764) * m2 * m + m; if (ay > ax) a = 1.57079637 - a; if (dx < 0) a = Math.PI - a; if (dy < 0) a = -a;          // (atan2, near enough)
          const at = Math.min(NH_WAYS - 1, (a + Math.PI) * turn | 0), rim = rims[at] * r; if (rim < 0) continue; const w = r + beat[at] - R; if (w < 1.7 && w > -1.7 || rim < 2 && r < R && r > R - 9) px[i] = tones[0]; else if (w > -6.2 && w < -3.8 && left > 0.12) px[i] = tones[1]; else if (w > -10.5 && w < -8.5 && left > 0.3) px[i] = tones[2];
        }
      }
    }
  }
  p.putImageData(d, 0, 0); ctx.drawImage(p.canvas, 0, 0, W, H, X, 0, W, H);
}
function nhBump(ctx) { const K = nhOf(), h = cb.hero; if (!K.inside) return; const i = Math.floor(cb.g / 140) % 4, x = Math.round(h.x) - 15, y = Math.round(h.y) - 22; if (K.cuts && cb.g - K.cutAt < 66) bwLit(ctx, NH_PIC.bump, i, 0, 30, 26, x, y); else blit(ctx, NH_PIC.bump, i * 30, 0, 30, 26, x, y); }          // a bump with a light in it

// ---- the demo's Lio: he goes for him as soon as he takes a breath (an order that nobody has seen carried out yet he mostly lets him blow), walks to the hole in what he blows or steps through it, pushes ladders off, fells who stands in his way, and is on his side of the gate
function nhBot(h) {
  const K = cb.rampart, e = K && nhIt(); if (!K?.on || !e || e.dead) return false; const B = K.bot, still = () => { cb.move = [0, 0]; return true; }, st = nhAct(e)?.st ?? 'rest', melee = cbMelee(), back = !!cbMoves().step.backwards, may = () => cb.steps > 0 && cb.g - cb.lastStep > 400;
  if (h.held) { if (cb.g >= cb.botNext) { cb.botNext = cb.g + 300; cbTap(); } return still(); } if (e.scripted || st === 'waits') return still(); if (st !== K.sees) { K.sees = st; if (st === 'breath') B.lets = Math.random() < (B.heard?.[nhAct(e).id] ? 0.36 : 0.72); if (st === 'heard') (B.heard ??= {})[nhAct(e).id] = true; if (st === 'hand_up') B.in = Math.random() < 0.75; }
  const dash = (x, y) => { if (back) { h.aim = Math.atan2(-y, -x) * 180 / Math.PI; h.face = dirOf8(h.aim); cb.move = [0, 0]; } else cb.move = bdUnit(x, y); cbStep(); return true; };                                                                    // that way (the bow's goes backwards)
  let hole = null; for (const s of nhAll('sound')) if (!s.kind && !s.past) {
    const d = lcFar(s.x, s.y, h.x, h.y) - s.radius(); if (d < 2) continue; if (s.reaches(h.x, h.y) && d < 14 && may()) return dash(s.x - h.x, s.y - h.y);                                                                                    // through it
    if (s.hole && d < 170 && (!hole || d < hole[0])) { const a = s.mid + s.gap, far = lcFar(s.x, s.y, h.x, h.y); hole = [d, s.x + Math.cos(a) * far, s.y + Math.sin(a) * far * BK_FLAT, s]; }
  }
  if (hole && nhTurned(Math.atan2((h.y - hole[3].y) / BK_FLAT, h.x - hole[3].x) - hole[3].mid - hole[3].gap) > hole[3].hole * 0.55) { const [ux, uy] = bdUnit(hole[1] - h.x, hole[2] - h.y); if (!nhRed(h.x + ux * 8, h.y + uy * 8)) { cb.move = [ux, uy]; return true; } }
  if ((st === 'hand_up' || st === 'hand_again') && K.n >= NH_GATES[nhHalf(e)] - 1) { const y = B.in ? NH_GATE - 38 : NH_GATE + 40; if (B.in ? h.y > y + 4 : h.y < y - 4) { cb.move = [0, B.in ? -1 : 1]; return true; } }
  const k = nhRed(h.x, h.y); if (k) { const p = nhWayOut(h.x, h.y); if (p) { cb.move = bdUnit(p[0] - h.x, p[1] - h.y); if (k > 0.78 && Math.hypot(p[0] - h.x, p[1] - h.y) > 11 && may()) return dash(p[0] - h.x, p[1] - h.y); return true; } }                                                 // the nearest place where nothing comes down
  const strikes = (o, reach) => { const dx = o.x - h.x, dy = o.y - h.y, d = Math.hypot(dx, dy); if (d > reach) { const [ux, uy] = bdUnit(dx, dy); cb.move = nhRed(h.x + ux * 9, h.y + uy * 9) ? [0, 0] : [ux, uy]; return true; } cb.move = [0, 0]; h.aim = Math.atan2(dy, dx) * 180 / Math.PI; h.face = dirOf8(h.aim); if (cb.g >= cb.botNext) { cb.botNext = cb.g + 230; cbTap(); } return true; };
  const blows = ['breath', 'words'].includes(st), far = o => Math.hypot(o.x - h.x, o.y - h.y); if (!e.outside && !(blows && B.lets)) { const [ux, uy] = bdUnit(e.x - h.x, e.y - h.y); if (melee && far(e) > 30 && nhRed(h.x + ux * 10, h.y + uy * 10)) return still(); return false; }                                     // (himself: cbBot)
  const l = nhAll('ladder').filter(o => o.does !== 'goes').map(o => o.near(h.x, h.y)).sort((p, q) => far(p) - far(q))[0], s = nhMen().sort((p, q) => far(p) - far(q))[0]; if (l && far(l) < 90) return strikes(l, melee ? 24 : 60); if (s && far(s) < 130) return strikes(s, melee ? 22 : 84);
  const gx = bdHeld(e.x, CB.L + 40, CB.R - 40), gy = 158; if (Math.hypot(gx - h.x, gy - h.y) < 12) return still(); const [ux, uy] = bdUnit(gx - h.x, gy - h.y); cb.move = nhRed(h.x + ux * 9, h.y + uy * 9) ? [0, 0] : [ux, uy]; return true;
}
