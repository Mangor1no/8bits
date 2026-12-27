// Keeper of the Light preview page: the Codex Guardian's moves. It is the ink of a book that lay on that pedestal for a thousand years, with what loose pages there were. The one rule: it has to
// read whatever is written, to the last word, and it can't help it (what its own quill has written it knows already). And its ink is wet: whoever steps into it writes, with his boots. So it
// comes, bends down, goes along his steps with its finger, and pays with a page for every two of them; and when it has none left it can't stand any more. WHOEVER READS, PAYS. Its dots it puts
// with its finger, right where he stands, and the full stop with the flat of its hand. It crosses out, stroke after stroke. The snails out of its margins roll at him like wheels, and whoever strikes
// one sends it back. And moths eat books: they come to Lio's light, all of them, and it claps its hands shut over them, and over him, again and again. The same moves as
// in the game, with its measures (game/scripts/actors/codex_guardian.gd, unwritten.gd; pictures: art/src/handdrawn/codex/things.py). Lio walks here at 64 px a second, there at 76: so whatever
// he has to walk out of, or to, takes its time here, and what comes after him is slower, by as much. What it shares with other fights is in combat-bedtime.js, combat-mirrors.js,
// combat-troll.js, combat-scorpion.js and combat-vanguard.js. Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const CD_SHAPES = ['dotdotdot', 'crossedout', 'betweenlines', 'inthemargin', 'papercut', 'turnthepage'];
const CD_PIC = Object.fromEntries(['ground', 'pedestal', 'quill', 'drop', 'blot', 'stroke', 'print', 'script', 'leaf', 'dart', 'snail', 'moth', 'hole', 'word', 'dust', 'splat'].map(k => [k, `enemies/codex-${k}.png`]));
// its states: ms, the action, and which of its drawings are up over that time (null: it loops)
const CD_OWN = {
  waits: [1600, 'rise', [0]], wells: [498, 'rise', [0, 1, 2, 3, 4, 5]], bids: [420, 'bid_windup', [0, 1, 2, 3]], nears: [900, 'glide', null], jabs: [9000, 'jab', null], slaps: [9000, 'slap', null], crosses: [9000, 'bid', null], leads: [12000, 'write', null], draws: [620, 'write', null],
  hunts: [900, 'glide', null], spreads: [9000, 'clap_windup', null], claps: [332, 'clap', [0, 1, 2, 3]], looks: [1080, 'clap', [3, 4, 4, 4, 4, 4, 5, 5]],
  breaks: [800, 'read_windup', [0, 0, 1, 1, 1]], hears: [420, 'read_windup', [0, 1, 2]], comes: [9000, 'glide', null], reads: [9000, 'read', null], melts: [415, 'melt', [0, 1, 2, 3, 4]], pool: [2100, 'pool', null], calls: [950, 'pool', null],
  rises: [498, 'rise', [0, 1, 2, 3, 4, 5]], goes: [9000, 'glide', null], grips: [1900, 'turn_windup', [0, 1, 2, 3, 2, 3, 2, 3]], turns: [830, 'turn', [0, 0, 1, 1, 2, 2, 2, 3, 4, 5]],
  ebbs: [415, 'melt', [0, 1, 2, 3, 4]], pours: [9000, 'pool', null], home: [498, 'rise', [0, 1, 2, 3, 4, 5]],
};
const CD_TURNS = [['dots', 'cross', 'snail', 'lines', 'moth'], ['turn', 'dots', 'cross', 'moth', 'snail', 'lines']];           // in turn; in the second half
const CD_OPEN = { reads: 1.5, melts: 1.5, pool: 1.5, calls: 1.5, looks: 1.5 }, CD_PAYS = 0.006, CD_BREAKS = 0.015, CD_KNOCKED = 0.025;             // so much a blow does then; and of its HP: a page, a sentence that breaks off, and its own snail in its side
const CD_STEP = 83, CD_HOME = [120, 128], CD_ROOM = [CB.L + 18, 108, CB.R - 18, 294], CD_STAND = [120, 100], CD_BEHIND = [120, 91], CD_FOOT = 88, CD_FIELD = [CB.L + 14, 106, CB.R - 14, 292], CD_DRIPS = [CB.L + 14, 100, CB.R - 14, 300], CD_BODY = [13, 5];          // ms: a drawing; where it stands, and can stand; the pedestal, and there it ends; the foot of the shelves; where a thing can lie; where a drop can fall (from there its ring reaches into every corner); so much ground it takes
const CD_GLIDES = { nears: 0.28, hunts: 0.3, comes: 0.24, reads: 0.2, home: 0.26, ends: 0.076 }, CD_PAGES = [14, 20], CD_EACH = 2, CD_ENOUGH = 9, CD_BUSY = 2, CD_A_WORD = 75;                                 // px a ms, over the ground; so many pages it has, one for so many steps, and so many make a line that it can't leave alone, after so many moves of its own; ms: a step
const CD_STANDS = ['bids', 'hears', 'crosses', 'leads', 'draws', 'looks', 'breaks'];                                          // in these it only stands there
const CD_CROSSES = [6, 9], CD_SNAILS = [2, 3], CD_CLAPS = [3, 5];                                                          // so many of them
// where the finger is with which it reads, in px from its feet, for each of its ways (art/src/handdrawn/codex/poses.py); where the same finger comes down, and the flat of its other hand
const CD_FINGER = [[39, 1], [30, 13], [-2, 18], [-34, 12], [-43, -1], [-26, -12], [2, -18], [29, -10]];
const CD_JAB = [[50, 2], [32, 16], [-5, 21], [-40, 13], [-51, -2], [-33, -16], [12, -21], [35, -13]], CD_PALM = [[50, -5], [39, 9], [16, 15], [-32, 12], [-51, -1], [-42, -18], [-6, -23], [31, -15]];
const CD_DOTS = { first: 640, each: [332, 249], ring: 42, apart: [52, 40], rounds: [1, 2] }, CD_SLAP = { takes: 760, ring: 86, spats: [6, 8] }, CD_SPAT = { takes: [560, 760], ring: 19, out: [72, 122], high: 44 };                     // ms: the first dot, and each after it; px over the ground, and on the picture from one to the next; and so much ink flies out from under its hand
const CD_CROSS = { takes: 860, races: 120, half: 26, each: [290, 255], beside: [119, 46] };                                  // ms; px over the ground; ms from one to the next; px on the picture from one stroke to the one beside it: slanting ones, straight ones
const CD_LINES = { top: 100, each: 24, floor: [88, 306], lead: [1060, 1000], writes: [500, 465], between: [100, 110], pause: 330, ways: [[[0, 2, 4, 6, 1, 3, 5, 7]], [[0, 2, 1, 3], [4, 6, 5, 7]]] };               // eight bands, as on the page that it writes on later (the first begins at the shelves, the last goes to the edge); ms; every other line, to and fro as an ox ploughs, and then between them; later with a quill for each half of the page
const CD_SAYS = [['a boy came down with a light,', 'and asked what was written here.'], ['his friends came down the stairs with him,', 'for nobody should read alone.'], ['they read what was written on the door,', 'and one of them read it twice.'], ['and then all of them went in together,', 'the smallest of them first.'], ['you would be faster on your own,', 'and you have always known it.'], ['they will only slow you down,', 'look how often you wait for them.'], ['he would have understood,', 'he went up there alone.'], ['whoever reads, pays,', 'and you have read all of it.']];          // over both columns of a page
const CD_BLOTS = [[13, 6.2], [20, 9.6], [28, 13.2], [42, 20], [62, 29.5]], CD_ENDS = [[112, 56], [112, -56], [124, 0]], CD_WET = 7600;               // px: a puddle; from the middle of a stroke to its end; ms: so long it stays wet
const CD_FRESH = [120, 48];                                                                                                 // px: where the quill has just been, and where it is going, on its line, a blow meets it, too: it goes by faster than one can strike
const CD_BOOTS = { full: 10, apart: 9, lasts: 11900, read: 900 }, CD_DRIES = 1200, CD_LASTS = 5600;                          // so many steps they write, px from one to the next, ms: so long they stay; ms: a line of its script
const CD_CLAP = { ring: 56, hands: 51, takes: [850, 560, 500], hunts: 330 };                                                // px over the ground: a ring so wide is under its hands, and so far ahead of it they meet; ms: from the red ring to there, the first time, and then, and later on; and so long it goes after him before the next
const CD_SNAIL = { each: 130, stands: 260, tucks: 640, fast: 0.3, half: 26, rolls: [3, 4], comes: 330, crawls: 0.03, kicked: 0.36, drips: 26 }, CD_LEAF = { falls: 950, fast: 0.387, half: 22 };                   // ms: a drawing of it, as it is drawn; it stands up, and draws itself in; px a ms; px over the ground; so often it rolls; ms: it comes out again; px a ms
const CD_PAGE = { grips: [1900, 1450], angles: [80, 70, 58, 45, 31, 18, 8], cuts: 450, hole: 19.5 };                                 // ms: so long it stands there, and the one after it; and so it falls, drawing by drawing; ms: so near it is that a blow goes through it; px over the ground
const CD_BLOWS = { dot: [40, 0], slap: [66, 22], spat: [18, 0], cross: [54, 0], line: [60, 0], stop: [66, 22], burst: [62, 20], snail: [60, 16], clap: [72, 0], dart: [18, 0], page: [12, 26] };          // how far, and how high, it throws Lio
const CD_HARM = { dot: ['dots', 'dmg'], slap: ['dots', 'slap'], spat: ['dots', 'spat'], cross: ['cross', 'dmg'], line: ['lines', 'dmg'], stop: ['cut', 'stop'], burst: ['cut', 'burst'], dart: ['cut', 'dmg'], snail: ['snail', 'dmg'], clap: ['snail', 'clap'], page: ['turn', 'dmg'] };          // which of its moves that is, and what it does
const CD_LETTERS = '.?ADEHORSWIKNPTY', CD_LONG = [1, 4, 5, 5, 4, 5, 5, 4, 4, 5, 1, 4, 5, 4, 5, 5];                          // what it says,
const CD_ORDER = "abcdefghijklmnopqrstuvwxyz.,'?", CD_WIDE = [4, 4, 3, 4, 4, 3, 4, 4, 1, 2, 4, 2, 5, 4, 4, 4, 4, 4, 4, 3, 4, 4, 5, 4, 4, 4, 1, 2, 1, 3];                       // and the hand it writes
const CD_MOTHS = [[-83, 66, -74, 44], [312, 72, 323, 30], [-7, 150, 47, 26], [263, 172, 196, 60], [123, 236, 90, 14], [-101, 246, -123, 72], [350, 266, 371, 58], [42, 62, -2, 60], [-112, 160, -140, 28], [204, 284, 247, 74]];                      // where each flies, and where it sits at the end
const CD_SHADE = 'rgba(12,21,41,0.35)', CD_EDGE = '#e8e2f0';

const cdOf = () => cb.library ??= { on: false, late: false, turn: 0, n: 0, pages: 0, read: 0, shed: 0, readAt: 0, word: [0, 0], owes: 0, turned: 0, heard: false, hit: 0, stirs: 0, boots: 0, from: [0, 0], left: false, under: null, letter: -1, washes: null, stand: true, blots: [], prints: [], lines: [], quills: [], writes: [], page: null, side: 0, dots: [], ring: null, hatch: null, order: [0, 1, 2], swarm: null, sees: null, plan: 'face', wrote: null };
const cdIt = () => cb.enemies.find(o => o.boss && BOSSES[o.boss].library);
const cdAct = e => e?.act?.kind === 'library' ? e.act : null;
const cdMove = id => gbAbility(BOSSES[cdIt().boss], id);
const cdAll = kind => cb.objs.filter(o => o.library === kind && o.until > cb.g);
const cdHalf = () => cdOf().late ? 1 : 0;
const cdKept = (x, y, [x0, y0, x1, y1] = CD_FIELD) => [bdHeld(x, x0, x1), bdHeld(y, y0, y1)];
const cdRand = (a, b) => a + Math.random() * (b - a);
const cdCanvas = () => { const c = Object.assign(document.createElement('canvas'), { width: STAGE.W, height: STAGE.H }), p = c.getContext('2d'); p.imageSmoothingEnabled = false; p.setTransform(1, 0, 0, 1, -STAGE.X, 0); return p; };          // (as big as the stage, in the arena's measures)
const cdPaper = (p, n) => blit(p, CD_PIC.ground, 0, 400 + (n + 1) * 216, CB.W, 304 - CD_FOOT, CB.L, CD_FOOT);                      // the page that is turned
const cdRoom = (x, y, pad) => y - pad >= (pad ? CD_FOOT + 2 : 60);                                                           // (inArena) nobody gets into the shelves; what is shot does (it asks without a pad: cbShotStep)
const cdOn = (e, x, y) => ({ x: bdHeld(x, e.x - CD_BODY[0], e.x + CD_BODY[0]), y: bdHeld(y, e.y - CD_BODY[1], e.y + CD_BODY[1]) });          // where a blow meets it (nearOn)
const cdHigh = (y, most) => Math.min(most, Math.max(20, y - 62));                                                               // so high up a feather can hang there: the page's picture ends sooner than the game's
const cdUnread = () => cdOf().prints.filter(p => p.read === null);
const cdShoulder = (e, side) => { const [ux, uy] = uv((e.view ?? 2) * 45); return [e.x - uy * 34 * side - ux * 5, e.y + (ux * 34 * side - uy * 5) * SS_FLAT]; };          // there its quill hangs in the air
function cdHarms(move, inside, x, y) {                 // x, y: where from
  const K = cdOf(), e = cdIt(), h = cb.hero; if (cb.g < K.hit || h.held || ssAloft(h) || !e || e.dead || e.scripted) return false;
  const [id, which] = CD_HARM[move], A = cdMove(id), got = ssHarms(move, A.name, A[which], inside, x, y, e, CD_BLOWS); if (got) K.hit = cb.g + (got === 'hurt' ? 600 : 160); return got;
}
function cdHurt(e, h, notes) {                         // a blow on it (cbHit)
  if (!cb.library || !BOSSES[e.boss]?.library || h.own) return; const st = cdAct(e)?.st, k = CD_OPEN[st]; if (!k) return;
  h.dmg = Math.max(1, Math.round(h.dmg * k)); notes.push(st === 'reads' ? "IT CAN'T LOOK UP: +50%" : st === 'looks' ? 'EMPTY HANDS: +50%' : 'ONLY A PUDDLE: +50%');
}
function cdLoses(much, x, y) {                         // what it pays with
  const e = cdIt(), n = Math.min(Math.max(1, Math.round(e.max * much)), e.hp - 1); if (e.dead || e.scripted || n < 1) return;
  e.hp -= n; cb.nums.push({ v: n, x: x + cdRand(-4, 4), y: y - 14, g0: cb.g, el: 'gold', big: false }); if (e.hp <= 1) cbKill(e, {});
}

// ---- what lies on the floor
function cdBlot(x, y, kind, wet = CD_WET) { const b = { x: Math.round(x), y: Math.round(y), kind, born: cb.g, wet, drawn: 1, back: false }; cdOf().blots.push(b); return b; }          // kind: a round one (0 to 4, the largest last), or a stroke (5 to 7: down to the right, up to the right, straight)
const cdBlotShown = b => { let ms = cb.g - b.born; if (ms < b.wet) return Math.floor(ms / 420) % 2; ms -= b.wet; return ms < 900 ? 2 : ms < 1500 ? 3 : ms < 1900 ? 4 : -1; };
function cdBlotHolds(b, x, y) {
  if (b.kind < 5) return Math.hypot((x - b.x) / CD_BLOTS[b.kind][0], (y - b.y) / CD_BLOTS[b.kind][1]) <= 1;
  const [ex, ey] = CD_ENDS[b.kind - 5].map(v => b.back ? -v : v), y2 = v => v / SS_FLAT, a = { x: b.x - ex, y: y2(b.y - ey) }; return segDist({ x, y: y2(y) }, a, { x: a.x + 2 * ex * b.drawn, y: a.y + y2(2 * ey * b.drawn) })[0] <= 24;
}
const cdWetAt = (x, y) => cdOf().blots.some(b => cb.g - b.born < b.wet && cdBlotHolds(b, x, y));
const cdGone = (x, y) => { const w = cdOf().washes; return w !== null && Math.hypot(x - CD_STAND[0], (y - CD_STAND[1]) / 0.8) < (cb.g - w) * 0.25; };             // washed off, at the end
function cdBoots(h) {                                  // Lio writes, whether he wants to or not
  const K = cdOf(), { x, y } = h; if (ssAloft(h)) { K.from = [x, y]; return; } if (cdWetAt(x, y)) { K.boots = CD_BOOTS.full; K.from = [x, y]; return; } const [fx, fy] = K.from; if (K.boots <= 0 || Math.hypot(x - fx, (y - fy) * 1.5) < CD_BOOTS.apart) return;
  const [ux, uy] = bdUnit(x - fx, (y - fy) / SS_FLAT), side = (K.left = !K.left) ? 2.6 : -2.6; K.prints.push({ x: Math.round(x + uy * side), y: Math.round(y - ux * side * SS_FLAT), way: (Math.round(Math.atan2(uy, ux) * 8 / Math.PI) + 16) % 16, left: K.left, born: cb.g, read: null }); K.from = [x, y]; K.boots--;
}
function cdWriting(halves, y, back, letter = -1) {     // one line of its script, over both columns (a first line stands beside the great letter, if its column begins with one)
  const at = [], wide = c => c === ' ' ? 3 : CD_WIDE[CD_ORDER.indexOf(c)] + 1; halves.forEach((text, n) => { let x = (n === letter ? [3, 269] : [-13, 253])[n] - Math.floor([...text].reduce((w, c) => w + wide(c), 0) / 2); for (const c of text) { at.push(x); x += wide(c); } }); return { text: halves.join(''), y, back, at, upto: back ? CB.R : CB.L, done: null };
}

// ---- what writes
class CdQuill {                                        // a great feather with a nib of silver. Nobody holds it. hangs, goes, races, writes, falls
  constructor(e, hangs = 1) { Object.assign(this, { library: 'quill', e, hangs, x: e.x, y: e.y, up: 0, does: 'hangs', todo: [], from: [0, 0, 0, 0], back: false, shook: -1e9, fell: 0, side: 1, unseen: true }); bdAdd(this); }
  sortY() { return this.y; }
  then(x, y, up, by, how = 'goes') { if (this.does === 'falls') this.does = 'goes'; if (!this.todo.length) this.from = [this.x, this.y, this.up, cb.g]; this.todo.push([x, y, up, by, how]); }              // its next way: there, so high, by then
  writes(x, y, back) { this.todo = []; Object.assign(this, { does: 'writes', x, y, up: 0, back }); }
  rises(x, y, up) { this.todo = []; Object.assign(this, { does: 'goes', x, y, up, from: [x, y, up, cb.g] }); }                                      // between two lines
  leaves() { this.todo = []; this.does = 'hangs'; }                                                                         // back to its place
  aims() { return this.does === 'writes' && !this.e.scripted; }
  near(x) { const [was, goes] = CD_FRESH; return this.does === 'writes' ? { x: bdHeld(x, this.x - (this.back ? goes : was), this.x + (this.back ? was : goes)), y: this.y } : this; }
  struck() { if (!this.aims()) return; this.does = 'falls'; this.fell = cb.g; this.from = [this.x, this.y, 0, cb.g]; this.side = cb.hero.x > this.x ? -1 : 1; cdBreaksOff(this.e, this); }
  update(step) {
    const t = cb.g; if (this.does === 'falls') {
      const k = Math.min(1, (t - this.fell) / 420); this.up = 104 * k * (1 - k); [this.x, this.y] = cdKept(this.from[0] + this.side * 26 * k, this.from[1]); if (t - this.fell >= 1100) this.leaves();
    } else if (this.todo.length) {
      const [x, y, up, by, how] = this.todo[0], [fx, fy, fu, f0] = this.from, k = bdHeld((t - f0) / Math.max(1, by - f0), 0, 1), u = how === 'races' ? k : k * k * (3 - 2 * k); this.does = how; this.x = fx + (x - fx) * u; this.y = fy + (y - fy) * u; this.up = fu + (up - fu) * u + (how === 'goes' ? 56 * k * (1 - k) : 0);
      if (k >= 1) { this.from = [x, y, up, by]; this.todo.shift(); if (!this.todo.length) this.does = 'goes'; }
    } else if (this.does === 'goes' && t - this.from[3] > 250) this.leaves();                                                  // (with nothing more to do)
    else if (this.does === 'hangs') { const u = 1 - Math.exp(-step * 0.007), [x, y] = cdShoulder(this.e, this.hangs); this.x += (x - this.x) * u; this.y += (y - this.y) * u; this.up += (cdHigh(this.y, 54) + 3 * Math.sin(t / 420) - this.up) * u; }
  }
  draw(ctx) {
    if (this.unseen) return; const t = cb.g, right = !this.todo.length || this.todo[0][0] >= this.from[0], late = t - this.fell;
    const f = this.does === 'races' ? (right ? 4 : 8) + Math.floor(t / CD_STEP) % 2 : this.does === 'writes' ? (this.back ? 8 : 4) + Math.floor(t / 60) % 2 : this.does === 'falls' ? late < 940 ? 12 + Math.min(3, Math.floor(late / 105)) : 16 : t - this.shook < 200 ? 16 + Math.floor((t - this.shook) / 60) % 2 : Math.floor(t / 167) % 4;
    groundShadow(ctx, Math.round(this.x), Math.round(this.y), 5.5, 2.5); blit(ctx, CD_PIC.quill, f % 4 * 96, Math.floor(f / 4) * 72, 96, 72, Math.round(this.x) - 40, Math.round(this.y - this.up) - 58);
  }
}
function cdPlays(x, y, a, b, over = false) {           // a few drawings of its drop, and gone: 3 to 7 it bursts, 8 to 11 flecks
  const g0 = cb.g; x = Math.round(x); y = Math.round(y); bdAdd({ library: 'plays', x, y, over, sortY: over ? null : () => y, until: g0 + (b - a + 1) * CD_STEP, draw: ctx => blit(ctx, CD_PIC.drop, (a + Math.floor((cb.g - g0) / CD_STEP)) * 44, 0, 44, 40, x - 22, y - 30) });
}

function cdSplat(x, y, k) {                            // and ink as wide as that: 0 from under its finger, 1 from under its hand
  const g0 = cb.g, [ax, ay] = [[56, 65], [100, 87]][k]; x = Math.round(x); y = Math.round(y); bdAdd({ library: 'plays', x, y, sortY: () => y, until: g0 + 6 * CD_STEP, draw: ctx => blit(ctx, CD_PIC.splat, Math.floor((cb.g - g0) / CD_STEP) * 200, k * 144, 200, 144, x - ax, y - ay) });
}
class CdRing {                                         // where its finger comes down (dot), the flat of its hand (slap, stop), both of its hands (clap), or it itself comes up again (burst)
  constructor(x, y, r, takes, move, lands) { Object.assign(this, { library: 'marked', x: Math.round(x), y: Math.round(y), takes, move, lands, g0: cb.g, ground: true }); this.mark = vgRed(ssDisc(this.x, this.y, r)); bdAdd(this); }
  ms() { return cb.g - this.g0; }
  update() { const M = this.mark; if (M.landed !== null) { if (cb.g - M.landed > 120) this.until = cb.g; return; } M.fill = this.ms() / this.takes; if (this.ms() < this.takes) return; M.fill = 1; M.landed = cb.g; this.lands(this); cdHarms(this.move, (x, y) => M.holds(Math.round(x), Math.round(y)), this.x, this.y); }
  draw() {}
}
class CdDrop {                                         // a drop that flies out from under its hand
  constructor(x, y, gx, gy, takes) { Object.assign(this, { library: 'marked', x, y, up: 0, from: [x, y], to: [Math.round(gx), Math.round(gy)], takes, g0: cb.g, landed: false }); this.mark = vgRed(ssDisc(...this.to, CD_SPAT.ring)); bdAdd(this); }
  sortY() { return this.y; }
  update() {
    const ms = cb.g - this.g0, M = this.mark, k = Math.min(1, ms / this.takes); if (this.landed) { if (ms >= this.takes + 5 * CD_STEP) this.until = cb.g; return; } M.fill = k; this.x = this.from[0] + (this.to[0] - this.from[0]) * k; this.y = this.from[1] + (this.to[1] - this.from[1]) * k; this.up = 4 * CD_SPAT.high * k * (1 - k); if (k < 1) return;
    this.landed = true; M.landed = cb.g; cdBlot(...this.to, 1); cdHarms('spat', (x, y) => M.holds(Math.round(x), Math.round(y)), ...this.to);
  }
  draw(ctx) { const ms = cb.g - this.g0, f = this.landed ? Math.min(7, 3 + Math.floor((ms - this.takes) / CD_STEP)) : Math.floor(ms / CD_STEP) % 3; if (!this.landed) groundShadow(ctx, Math.round(this.x), Math.round(this.y), 4.5, 2); blit(ctx, CD_PIC.drop, f * 44, 0, 44, 40, Math.round(this.x) - 22, Math.round(this.y - this.up) - 30); }
}
function cdSpats(x, y) { const n = CD_SLAP.spats[cdHalf()], turn = Math.random() * 360; for (let i = 0; i < n; i++) { const [ux, uy] = uv(turn + 360 / n * i + cdRand(-14, 14)), r = cdRand(...CD_SPAT.out); new CdDrop(x, y, ...cdKept(x + ux * r, y + uy * r * SS_FLAT, CD_DRIPS), cdRand(...CD_SPAT.takes)); } }
class CdCross {                                        // one stroke of the many with which it crosses him out
  static middle(x, y, kind, far = 1) {                 // where its middle has to be, so that all of it is on the floor. Near a wall it is moved along its own line: that still goes through him (or, a stroke beside him, through there); and right beside one a part of it goes under the shelves. null: that can't be
    const [ex, ey] = CD_ENDS[kind]; for (const [x0, y0, x1, y1] of kind < 2 ? [[CB.L + 116, 152, CB.R - 116, 244], [CB.L + 40, 118, CB.R - 40, 278]] : [[CB.L + 130, 103, CB.R - 130, 289], [CB.L + 60, 103, CB.R - 60, 289]]) for (let i = 0; i <= 36 * far; i++) { const k = Math.ceil(i / 2) * (i % 2 ? 1 : -1) / 20, px = x + ex * k, py = y + ey * k; if (px >= x0 && px <= x1 && py >= y0 && py <= y1) return [px, py]; } return null;
  }
  constructor(x, y, kind, back, q) {
    const [ex, ey] = CD_ENDS[kind].map(v => back ? -v : v), g0 = cb.g, { takes, races, half } = CD_CROSS; [x, y] = [Math.round(x), Math.round(y)]; const at = k => [x - ex + 2 * ex * k, y - ey + 2 * ey * k], on = Array.from({ length: 101 }, (_, i) => i / 100).filter(k => { const [px, py] = at(k); return px >= CB.L - 1 && px <= CB.R + 1 && py >= 89 && py <= 305; }), ends = [on[0], on[on.length - 1]];          // (as much of it as is on the floor)
    Object.assign(this, { library: 'marked', x, y, kind, back, g0, line: null, ends, a: at(ends[0]), b: at(ends[1]), ground: true }); this.mark = vgRed(ssPath(...this.a, ...this.b, half));
    q.then(...this.a, 26, g0 + takes - 50); q.then(...this.a, 0, g0 + takes, 'races'); q.then(...this.b, 0, g0 + takes + races, 'races'); bdAdd(this);
  }
  update() {
    const ms = cb.g - this.g0, { takes, races } = CD_CROSS, M = this.mark, h = cb.hero; M.fill = ms / takes; if (ms < takes) return;
    if (!this.line) { M.fill = 1; M.landed = cb.g; this.line = cdBlot(this.x, this.y, 5 + this.kind); this.line.back = this.back; vgShakes(3, 130); cdHarms('cross', (x, y) => M.holds(Math.round(x), Math.round(y)), h.x - 6, h.y); }
    const [k0, k1] = this.ends; this.line.drawn = k0 + (k1 - k0) * bdHeld((ms - takes) / races, 0, 1); if (ms >= takes + races) { this.line.drawn = 1; cdPlays(...this.b, 8, 11); this.until = cb.g; }
  }
}
function cdHatches(i) {                                // as one hatches: three beside each other, one of them through him; then three across, and then three straight ones
  const K = cdOf(), h = cb.hero, j = i % 3, n = Math.floor(i / 3), q = K.quills[i % K.quills.length]; if (!j) {
    const [x, y] = cdKept(...bdAhead(h, 260), [CB.L + 6, 92, CB.R - 6, 300]); if (!n) K.order = CdCross.middle(x, y, 0) || !CdCross.middle(x, y, 1) ? [0, 1, 2] : [1, 0, 2]; K.hatch = { x, y, kind: K.order[n], side: Math.random() < 0.5 ? 1 : -1 }; if (n < 2) cdSays(h.x, h.y - 66, n ? 'NOR THIS...' : 'NOT THIS...', 500);
  }
  const { x, y, kind, side } = K.hatch, apart = CD_CROSS.beside[kind === 2 ? 1 : 0], at = k => { const p = kind === 2 ? [x, y + apart * k] : [x + apart * k, y]; return CdCross.middle(...p, kind, j ? 3 : 1); }, spot = j === 0 ? at(0) ?? cdKept(x, y, kind === 2 ? [CB.L + 130, 103, CB.R - 130, 289] : [CB.L + 116, 152, CB.R - 116, 244]) : j === 1 ? at(side) ?? at(-2 * side) : at(-side) ?? at(2 * side);
  if (spot) new CdCross(...spot, kind, i % 2 === 1, q);
}
class CdLines {                                        // line after line, over the whole floor; and when it has come to the end it goes back, and writes between the lines. Where the quill goes by nobody can stand. Struck as it goes by, it breaks off
  constructor(q, bands, second, late) {
    const Q = CD_LINES; Object.assign(this, { library: 'marked', q, g0: cb.g, over: false, ground: true, was: 0, jobs: [] }); let at = Q.lead[late];
    bands.forEach((band, i) => { if (i === bands.length / 2) at += Q.pause; const back = i % 2 === 1 !== second, y = Q.top + Q.each * (band + 1), y0 = band ? y - Q.each : Q.floor[0], y1 = band < 7 ? y : Q.floor[1]; this.jobs.push({ at, till: at + Q.writes[late], back, mid: (y0 + y1) / 2, half: (y1 - y0) / 2, y: y - 3, words: cdWriting(CD_SAYS[band % 2 ? 4 + (band - 1) / 2 : band / 2], y - 1, back, band ? -1 : cdOf().letter), mark: null, had: false }); at += Q.writes[late] + Q.between[late]; });
    q.then(this.jobs[0].back ? CB.R - 6 : CB.L + 6, this.jobs[0].y, 24, cb.g + Q.lead[late]); this.lead = Q.lead[late]; bdAdd(this);
  }
  shows(j) { const ms = cb.g - this.g0; return !this.over && ms >= j.at - this.lead && ms < j.till; }
  front(j) { const k = bdHeld((cb.g - this.g0 - j.at) / (j.till - j.at), 0, 1); return j.back ? CB.R - CB.W * k : CB.L + CB.W * k; }
  holds(x, y) { return this.jobs.some(j => this.shows(j) && Math.abs(y - j.mid) < j.half && (j.back ? x <= this.front(j) : x >= this.front(j))); }              // (what is not written yet)
  update() {
    if (this.over) return; const ms = cb.g - this.g0, K = cdOf(), q = this.q, h = cb.hero, J = this.jobs;
    J.forEach((j, i) => {
      if (ms >= j.till) {
        if (j.words.done === null) { j.words.done = cb.g; j.words.upto = j.back ? CB.L : CB.R; if (i === J.length - 1) { this.over = true; this.until = cb.g; q.leaves(); return; } }
        const n = J[i + 1]; if (n && ms < n.at) { const k = bdHeld((ms - j.till) / (n.at - j.till), 0, 1), x0 = j.back ? CB.L : CB.R, x1 = n.back ? CB.R : CB.L; q.rises(x0 + (x1 - x0) * k, j.y + (n.y - j.y) * k, 104 * k * (1 - k)); } return;
      }
      if (ms < j.at) return; const x = this.front(j); if (!K.lines.includes(j.words)) { K.lines.push(j.words); this.was = x; } j.words.upto = x; q.writes(x, j.y, j.back);
      if (!j.had && Math.abs(h.y - j.mid) <= j.half && h.x >= Math.min(x, this.was) - 7 && h.x <= Math.max(x, this.was) + 7) { const got = cdHarms('line', (px, py) => Math.abs(py - j.mid) <= j.half, h.x + (j.back ? 8 : -8), h.y); if (got) j.had = true; } this.was = x;
    });
  }
  breaks() { this.over = true; this.until = cb.g; for (const j of this.jobs) j.words.done ??= cb.g; }
  marks(ctx) {
    for (const j of this.jobs) {
      if (!this.shows(j)) continue; const half = j.half - 1, M = j.mark ??= vgRed(avMark([CB.L, j.mid - half, CB.R - 1, j.mid + half - 1], (x, y) => y >= j.mid - half && y < j.mid + half, (x, y, k) => j.back ? x >= CB.R - 1 - (CB.W - 1) * k : x <= CB.L + (CB.W - 1) * k)); M.fill = (cb.g - this.g0 - j.at + this.lead) / this.lead;
      const x = Math.round(this.front(j)), [a, b] = j.back ? [CB.L, x] : [x, CB.R]; ctx.save(); ctx.beginPath(); ctx.rect(a, j.mid - half, b - a, half * 2); ctx.clip(); M.draw(ctx); ctx.fillStyle = VG_RED; ctx.fillRect(j.back ? b - 1 : a, j.mid - half, 1, half * 2); ctx.restore();
    }
  }
}

// ---- out of the margin
class CdSnail {                                        // monks drew them, seven hundred years ago, and knights who fight them. drawn, stands, tucks, rolls, comes, kicked, bursts
  constructor(e, x, y, q) {
    x = Math.round(x); y = Math.round(y); Object.assign(this, { library: 'snail', e, x, y, does: 'drawn', since: cb.g, left: x > cb.hero.x, n: 0, had: -1e9, gone: 0, wet: 0, way: [0, 0], to: null, mark: null, hit: false }); bdAdd(this); if (!q) return;                                                     // (that one comes by itself)
    for (let i = 0; i < 5; i++) q.then(x - 16 + 8 * i, y - (i % 2 ? 9 : 0), i ? 0 : 4, cb.g + (i + 1) * CD_SNAIL.each - 30, i ? 'races' : 'goes');          // and the quill draws it
  }
  sortY() { return this.y; }
  is(does) { this.does = does; this.since = cb.g; if (does !== 'tucks' && does !== 'rolls') this.mark = null; }
  aims() { return ['stands', 'tucks', 'rolls', 'comes'].includes(this.does) && !this.e.scripted; }
  near(x, y) { return { x: bdHeld(x, this.x - 11, this.x + 11), y: bdHeld(y, this.y - 5, this.y + 3) }; }
  bursts(big = 3) { if (this.does === 'bursts') return; this.is('bursts'); cdBlot(this.x, this.y, big); }
  aimsAt() {                                           // through him, and on to where the floor ends
    const h = cb.hero, [gx, gy] = cdKept(...bdAhead(h, 200)), [x0, y0, x1, y1] = CD_FIELD, [ux, uy] = bdUnit(gx - this.x || 1, gy - this.y), far = (v, u, lo, hi) => u > 0.001 ? (hi - v) / u : u < -0.001 ? (lo - v) / u : 1e9, all = Math.min(far(this.x, ux, x0, x1), far(this.y, uy, y0, y1)), len = all > 70 ? all : 160;                 // (right beside the shelves: along them)
    this.from = [this.x, this.y]; this.to = cdKept(this.x + ux * len, this.y + uy * len).map(Math.round); this.way = bdUnit(this.to[0] - this.x, (this.to[1] - this.y) / SS_FLAT); if (Math.abs(ux) > 0.05) this.left = ux < 0; this.len = Math.max(1, ssFar(...this.from, ...this.to)); this.mark = vgRed(ssPath(...this.from, ...this.to, CD_SNAIL.half)); this.hit = false; this.gone = this.wet = 0; this.is('tucks');
  }
  struck() {                                           // drawn into its shell it rolls away as it is struck; and if that is about where the Guardian is, right into it
    if (!this.aims() || cb.g - this.had < 150) return; this.had = cb.g; const h = cb.hero, e = this.e, a = bdUnit(this.x - h.x || 1, (this.y - h.y) / SS_FLAT), b = bdUnit(e.x - this.x, (e.y - this.y) / SS_FLAT); this.is('kicked'); this.way = !e.outside && a[0] * b[0] + a[1] * b[1] > 0.55 ? b : a; if (Math.abs(this.way[0]) > 0.1) this.left = this.way[0] < 0; vgShakes(2, 130); cdPlays(this.x, this.y - 8, 8, 11, true);
  }
  leaks(px) { if ((this.wet += px) < CD_SNAIL.drips) return; this.wet = 0; cdBlot(this.x, this.y, Math.floor(this.gone / CD_SNAIL.drips) % 2, 4300); }
  update(step) {
    const t = cb.g, ms = t - this.since, h = cb.hero, Q = CD_SNAIL, over = this.e.scripted || this.e.dead; if (over && this.does !== 'bursts') { this.bursts(2); return; }
    if (this.does === 'drawn') { if (ms >= 4 * Q.each) this.is('stands'); } else if (this.does === 'stands') { if (ms >= Q.stands) this.aimsAt(); }
    else if (this.does === 'tucks') { this.mark.fill = ms / Q.tucks; if (ms >= Q.tucks) { this.does = 'rolls'; this.since = t; this.mark.fill = 1; } }
    else if (this.does === 'rolls') {
      const was = this.gone; this.gone = Math.min(this.len, this.gone + Q.fast * step); const k = this.gone / this.len; this.x = this.from[0] + (this.to[0] - this.from[0]) * k; this.y = this.from[1] + (this.to[1] - this.from[1]) * k; this.leaks(this.gone - was);
      const on = (x, y) => { const s = (x - this.from[0]) * this.way[0] + (y - this.from[1]) / SS_FLAT * this.way[1]; return this.mark?.holds(Math.round(x), Math.round(y)) && s >= was - 15 && s <= this.gone + 15; }; if (!this.hit && on(h.x, h.y)) this.hit = !!cdHarms('snail', on, h.x - this.way[0] * 8, h.y - this.way[1] * 4);
      if (k >= 1) { vgShakes(1, 80); if (++this.n >= Q.rolls[cdHalf()]) this.bursts(); else this.is('comes'); }
    } else if (this.does === 'comes') { const [ux, uy] = bdUnit(h.x - this.x, h.y - this.y); if (Math.abs(h.x - this.x) > 3) this.left = h.x < this.x; this.x += ux * Q.crawls * step; this.y += uy * Q.crawls * step; if (ms >= Q.comes) this.aimsAt(); }
    else if (this.does === 'kicked') {
      const px = Q.kicked * step, x = this.x + this.way[0] * px, y = this.y + this.way[1] * px * SS_FLAT, [kx, ky] = cdKept(x, y, [CB.L + 8, 98, CB.R - 8, 300]); this.x = kx; this.y = ky; this.gone += px; this.leaks(px); const e = this.e, other = cdAll('snail').find(o => o !== this && o.does !== 'bursts' && ssFar(o.x, o.y, kx, ky) < 32);
      if (!e.dead && !e.outside && !e.away && ssFar(e.x, e.y, kx, ky) < 26) { this.bursts(); cdKnocks(e, kx, ky); } else if (other) { cdSplat((kx + other.x) / 2, (ky + other.y) / 2, 0); other.bursts(); this.bursts(); vgShakes(3, 160); cbLog('Two of them run into each other: it was only ink'); } else if (kx !== x || ky !== y || ms > 1400) { cdSplat(kx, ky, 0); this.bursts(); }
    } else if (ms >= 4 * CD_STEP) this.until = t;
  }
  marks(ctx) {                                         // where it will roll; and then what of it is still ahead
    if (!this.mark) return; if (this.does === 'tucks') { this.mark.draw(ctx); return; } const [ux, uy] = this.way, wide = Math.abs(ux) > Math.abs(uy) * SS_FLAT, x = Math.round(this.x), y = Math.round(this.y); ctx.save(); ctx.beginPath(); if (wide) ctx.rect(ux > 0 ? x : STAGE.X, 0, ux > 0 ? STAGE.X + STAGE.W - x : x - STAGE.X, 304); else ctx.rect(STAGE.X, uy > 0 ? y : 0, STAGE.W, uy > 0 ? 304 - y : y); ctx.clip(); this.mark.draw(ctx); ctx.restore();
  }
  draw(ctx) {
    const ms = cb.g - this.since, Q = CD_SNAIL, n = Math.floor(ms / 75), moves = this.does === 'rolls' || this.does === 'kicked', end = moves && Math.abs(this.way[1]) > Math.abs(this.way[0]) * 2.2;                   // (rolling away from us, or at us)
    const f = end ? this.way[1] < 0 ? n % 6 : 5 - n % 6 : this.does === 'drawn' ? Math.min(3, Math.floor(ms / Q.each)) : this.does === 'stands' ? Math.min(5, 4 + Math.floor(ms / 130)) : this.does === 'tucks' ? ms < 166 ? 12 + Math.floor(ms / CD_STEP) : 22 + Math.floor(ms / 90) % 3 : moves ? 14 + n % 8 : this.does === 'comes' ? 6 + Math.floor(ms / 110) % 6 : Math.min(28, 25 + Math.floor(ms / CD_STEP));
    if (this.does !== 'bursts') groundShadow(ctx, Math.round(this.x), Math.round(this.y), 17, 5); blit(ctx, CD_PIC.snail, f * 88, end ? 120 : this.left ? 60 : 0, 88, 60, Math.round(this.x) - 44, Math.round(this.y) - 50);
  }
}
function cdKnocks(e, x, y) {                           // its own snail, right in its side
  const K = cdOf(), a = cdAct(e), st = a?.st; vgShakes(6, 300); cdSplat(x, y, 0); for (let i = 0; i < 3; i++) cdSheds(e); cdLoses(CD_KNOCKED, x, y); cbLog('Its own snail runs into it: three pages, and it reels'); if (e.dead || e.scripted) return; if (!a) { e.nextMove = Math.max(e.nextMove, cb.g + 700); return; }
  if (['melts', 'pool', 'calls', 'rises', 'grips', 'turns', 'leads', 'breaks'].includes(st)) return; for (const o of cdAll('marked')) if (!(o instanceof CdDrop)) o.until = cb.g; for (const q of K.quills) q.leaves(); if (K.pages <= 0) cdPaid(e, a); else cdEnter(e, a, 'breaks');
}

// ---- its pages
function cdPlace(e, i) { const a = cb.g / 620 + 2 * Math.PI * i / Math.max(1, CD_PAGES[cdHalf()]), s = Math.sin(a); return [Math.cos(a) * 37 + 5 * uv((e.view ?? 2) * 45)[0], -47 + s * 12 + 7 * Math.sin(a * 2 + i), s > 0]; }          // where that one flies round its shoulders, from its feet; and whether that is before it
function cdWhirls(ctx, e, front) {
  const K = cdOf(); if (e.dead || e.away || K.pages <= 0) return; for (let i = 0; i < K.pages; i++) { const [x, y, before] = cdPlace(e, i); if (before === front) blit(ctx, CD_PIC.leaf, (Math.floor(cb.g / CD_STEP) + i * 3) % 8 * 22, 0, 22, 18, Math.round(e.x + x) - 11, Math.round(e.y + y) - 9); }
}
class CdLeaf {                                         // one that it has paid with. It flutters down, and lies there; and later it stands up on its edge, and flies back. falls, lies, edge, flies, home
  constructor(e, i, x, y, up, gx, gy, tame = false) { [gx, gy] = cdKept(gx, gy).map(Math.round); Object.assign(this, { library: 'leaf', e, i, does: 'falls', since: cb.g, from: [x, y, up], to: [gx, gy], x, y, up, late: 0, hit: false, tame, mark: null }); bdAdd(this); }             // (tame: it only comes)
  sortY() { return this.does === 'lies' ? 0 : this.y + 0.1; }
  is(does, late = 0) { this.does = does; this.since = cb.g; this.late = late; }
  hops() { if (this.does !== 'lies') return; this.from = [this.x, this.y, 0]; this.to = cdKept(this.x + cdRand(-26, 26), this.y + cdRand(-12, 12)).map(Math.round); this.is('falls'); }            // the floor has been turned under it
  edge(late) { this.is('edge', late); this.from = [...this.to, 0]; [this.x, this.y] = this.to; this.up = 0; this.goal = [this.e.x, this.e.y]; if (!this.tame) this.mark = vgRed(ssPath(...this.to, ...this.goal, CD_LEAF.half)); }
  home(x, y, late) { this.mark = null; this.from = [this.x, this.y, this.up]; this.to = [x, y]; this.is('home', late); }
  update() {
    const ms = cb.g - this.since, e = this.e, [fx, fy, fu] = this.from, [gx, gy] = this.to, h = cb.hero;
    if (this.does === 'falls') { const k = Math.min(1, ms / CD_LEAF.falls); this.up = fu * (1 - k) + (fu < 1 ? 34 : 14) * 4 * k * (1 - k); this.x = fx + (gx - fx) * k + Math.sin(k * 9 + this.i) * 9 * (1 - k); this.y = fy + (gy - fy) * k; if (k >= 1) this.is('lies'); }
    else if (this.does === 'edge') { if (this.mark) this.mark.fill = ms / this.late; if (ms >= this.late) { if (this.mark) this.mark.landed = cb.g; this.is('flies'); } }
    else if (this.does === 'flies') {
      const [ex, ey] = this.goal, k = Math.min(1, ms * CD_LEAF.fast / Math.max(1, ssFar(fx, fy, ex, ey))); this.x = fx + (ex - fx) * k; this.y = fy + (ey - fy) * k; this.up = 7 + 33 * k * k; const near = (x, y) => ssFar(x, y, this.x, this.y) < CD_LEAF.half;
      if (!this.hit && !this.tame && near(h.x, h.y)) this.hit = !!cdHarms('dart', near, this.x, this.y); if (k >= 1) { const K = cdOf(); if (!this.tame) K.pages = Math.min(CD_PAGES[cdHalf()], K.pages + 1); this.until = cb.g; }
    } else if (this.does === 'home' && ms >= this.late) { const k = Math.min(1, (ms - this.late) / 1100), u = k * k * (3 - 2 * k); this.x = fx + (gx - fx) * u + Math.sin(k * 8 + this.i) * 10 * (1 - k); this.y = fy + (91 - fy) * u; this.up = fu + (91 - gy - fu) * u + 40 * k * (1 - k); if (k >= 1) this.until = cb.g; }
  }
  draw(ctx) {
    const x = Math.round(this.x), y = Math.round(this.y - this.up), t = cb.g; if (this.does === 'flies') {                       // (on edge it is five strips of paper, side by side)
      const [fx, fy] = this.from, [ex, ey] = this.goal, [ux, uy] = bdUnit(ex - fx, (ey - fy) / SS_FLAT), f = (Math.round(Math.atan2(ey - fy - 33, ex - fx) * 8 / Math.PI) + 16) % 16, much = this.tame ? 0.35 : 1;
      for (const s of this.tame ? [-1, 1, 0] : [-2, 2, -1, 1, 0]) blit(ctx, CD_PIC.dart, f * 23, 0, 23, 23, x - 11 + Math.round((-uy * s * 9 - Math.abs(s) * ux * 6) * much), y - 11 + Math.round((ux * s * 9 - Math.abs(s) * uy * 6) * SS_FLAT * much)); return;
    }
    blit(ctx, CD_PIC.leaf, (this.does === 'lies' ? 8 + this.i % 4 : this.does === 'edge' ? Math.min(13, 12 + Math.floor((t - this.since) / CD_STEP)) : (Math.floor(t / CD_STEP) + this.i * 3) % 8) * 22, 0, 22, 18, x - 11, y - 9);
  }
}
class CdPage {                                         // the next page, as wide and as deep as the room. It is bound at its right side, stands up, and comes down on everybody. Where moths have eaten a hole into it there is none, and one can cut one
  constructor(e, which, n, again) { Object.assign(this, { library: 'marked', first: true, e, g0: cb.g, which, grips: CD_PAGE.grips[again], again, holes: [], key: '', next: cdCanvas() }); cdPaper(this.next, which); this.eaten(n); bdAdd(this); }
  sortY() { return 900; }
  ms() { return cb.g - this.g0; }
  lands() { return this.grips + CD_PAGE.angles.length * CD_STEP; }
  holds(x, y) { return this.holes.every(([hx, hy]) => ssFar(x, y, hx, hy) > CD_PAGE.hole); }
  near(x, y) { return this.aims() ? { x, y } : { x: -999, y: -999 }; }                                                      // (it is over all of the floor: whatever he does now goes through it)
  aims() { const left = this.lands() - this.ms(), h = cb.hero; return left > 0 && left <= CD_PAGE.cuts && this.holds(h.x, h.y) && !this.e.scripted; }
  struck() { if (!this.aims()) return; const { x, y } = cb.hero; this.hole(x, y, 3); cdPlays(x, y - 10, 8, 11, true); vgShakes(2, 120); cbLog('You cut a hole of your own'); }
  hole(x, y, kind) { x = Math.round(x); y = Math.round(y); this.holes.push([x, y]); const p = this.next; p.globalCompositeOperation = 'destination-out'; blit(p, CD_PIC.hole, kind * 52, 32, 52, 32, x - 26, y - 16); p.globalCompositeOperation = 'source-over'; blit(p, CD_PIC.hole, kind * 52, 0, 52, 32, x - 26, y - 16); }
  eaten(n) {                                           // one of them not far from him, but not where he is
    const h = cb.hero; for (let i = 0; i < n; i++) for (let j = 0; j < 60; j++) { const x = cdRand(CB.L + 36, CB.R - 36), y = cdRand(124, 280), d = Math.hypot(x - h.x, y - h.y); if (i === 0 && (d < 38 || d > (this.again ? 74 : 92)) || d < 30 && j < 40 || this.holes.some(q => Math.hypot(q[0] - x, q[1] - y) <= 58)) continue; this.hole(x, y, i % 3); break; }
    cdAll('moth').forEach(m => { if (m.i < this.holes.length * 2) m.over = this.holes[m.i % this.holes.length]; });
  }
  update() {
    if (this.ms() < this.lands()) return; const K = cdOf(), h = cb.hero; this.until = cb.g; K.page = null; K.letter = this.which - 1; cdTurnsTo(this.next); vgShakes(5, 320); cdHarms('page', (x, y) => this.holds(x, y), h.x + 10, h.y); for (const l of cdAll('leaf')) l.hops(); for (const s of cdAll('snail')) s.bursts(); for (const m of cdAll('moth')) m.over = null;
    K.blots.length = K.prints.length = K.lines.length = K.boots = 0;                                                       // what was written is under it
  }
  angle() { const t = this.ms(), Q = CD_PAGE; if (t < this.grips) { const k = Math.min(1, t / 830); return (90 - 6.4 * k * (2 - k) - 1.1 * Math.sin(t / 70) * k) * Math.PI / 180; } return Q.angles[Math.min(Q.angles.length - 1, Math.floor((t - this.grips) / CD_STEP))] * Math.PI / 180; }              // it begins to stand up, and trembles
  floor(ctx) {                                         // where it will come down: the whole floor but for its holes. It fills from the right, where it is bound. And its shadow
    const k = Math.ceil(bdHeld(this.ms() / (this.lands() - 200), 0, 1) * 4) / 4, key = k + '.' + this.holes.length, tall = 304 - CD_FOOT, L = CB.L, W = CB.W, p = glPad('cd-red', W, tall);
    if (this.key !== key) {
      this.key = key; const d = this.pad ??= p.createImageData(W, tall), px = this.px ??= new Uint32Array(d.data.buffer), red = lcHue(0.894, 0.188, 0.298); px.fill(0);
      for (let y = 0; y < tall; y++) for (let x = Math.floor(W * (1 - k)) + 1; x < W; x++) if ((x + y) % 2 === 0) px[y * W + x] = red;
      for (const [r, ink] of [[CD_PAGE.hole + 2.6, red], [CD_PAGE.hole, 0]]) for (const [hx, hy] of this.holes) for (let y = Math.max(0, Math.floor(hy - CD_FOOT - r / 2)), y1 = Math.min(tall - 1, hy - CD_FOOT + r / 2); y <= y1; y++) for (let x = Math.max(0, Math.floor(hx - L - r)), x1 = Math.min(W - 1, hx - L + r); x <= x1; x++) if (ssFar(L + x + 0.5, y + CD_FOOT + 0.5, hx, hy) < r) px[y * W + x] = ink;
    }
    p.putImageData(this.pad, 0, 0); ctx.drawImage(p.canvas, L, CD_FOOT); const wide = Math.round(W * Math.cos(this.angle())); ctx.fillStyle = CD_SHADE; ctx.fillRect(CB.R - wide, CD_FOOT, wide, tall);
  }
  draw(ctx) {                                          // column by column: the further from where it is bound, the higher up
    const a = this.angle(), c = Math.cos(a), s = Math.sin(a), R = CB.R, W = CB.W, off = STAGE.X, x0 = R - Math.round(W * c), tall = 304 - CD_FOOT, p = glStage('cd-turn');
    for (let x = x0; x < R; x++) { const d = Math.min(W - 0.5, (R - x - 0.5) / c), y = Math.round(CD_FOOT - d * s), cut = Math.max(0, -y); if (cut < tall) p.drawImage(this.next.canvas, Math.floor(R - d) - off, CD_FOOT + cut, 1, tall - cut, x, y + cut, 1, tall - cut); }
    p.globalCompositeOperation = 'source-atop'; p.fillStyle = `rgba(0,0,0,${0.36 * s})`; p.fillRect(CB.L, 0, W, 304); p.globalCompositeOperation = 'source-over'; const top = Math.max(0, Math.round(CD_FOOT - W * s)); p.fillStyle = CD_EDGE; p.fillRect(x0 - 1, top, 1, Math.max(0, CD_FOOT + tall - W * s - top)); glLay(ctx, p);
  }
}
function cdTurnsTo(next) { const K = cdOf(); if (!K.under) { K.under = cdCanvas(); cbPic(K.under, CD_PIC.ground, 0, 0); } K.under.drawImage(next.canvas, STAGE.X, 0); }

// ---- who lives there, and what is said
function cdMoth([x0, y0, sx, sy], i) {                 // by their light one reads here. They live on paper. And they come to his light, all of them, when it is their turn; and scatter when it claps its hands
  bdAdd({ library: 'moth', i, x: x0, y: y0, over: null, flees: null, sits: false, sortY: () => 950, update(step) {
    const K = cdOf(), t = cb.g / 1000 + i * 1.7, off = this.flees && cb.g < this.flees[2] ? this.flees : null, over = this.over ?? K.swarm, a = t * (3.4 + i % 3) + i * 2.5, r = 13 + i % 3 * 6;
    const [gx, gy] = this.sits ? [sx, sy] : off ?? (over ? [over[0] + Math.cos(a) * r, over[1] + Math.sin(a) * r * 0.5 - 9] : [x0 + 24 * Math.sin(t * 0.7) + 7 * Math.sin(t * 2.9), y0 + 13 * Math.sin(t * 1.1) + 5 * Math.sin(t * 3.7)]), u = 1 - Math.exp(-step / 1000 * (off ? 11 : over ? 6 : 1.6));
    this.x += (gx - this.x) * u; this.y += (gy - this.y) * u; this.f = this.sits && Math.hypot(gx - this.x, gy - this.y) < 2 ? 4 + Math.floor(t * 0.8) % 2 : Math.floor(t * 12) % 4;
  }, draw(ctx) { blit(ctx, CD_PIC.moth, (this.f ?? 0) * 11, 0, 11, 7, Math.round(this.x) - 5, Math.round(this.y) - 3); } });
}
function cdSays(x, y, text, holds = 900, more = false) {             // it comes letter by letter, stands there, and goes as it came
  if (!more) for (const o of cdAll('words')) o.until = cb.g; let w = 0; const at = [...text].map(c => { const q = w; w += c === ' ' ? 4 : CD_LONG[CD_LETTERS.indexOf(c)] + 2; return q; }), g0 = cb.g, n = text.length, x0 = Math.round(bdHeld(x - w / 2, CB.L + 6, CB.R - 6 - w)), y0 = Math.round(Math.max(16, y));
  bdAdd({ library: 'words', text, over: true, until: g0 + n * 90 + holds, draw: ctx => { for (let i = 0; i < n; i++) { const ms = cb.g - g0 - i * 45; if (ms >= 0 && ms <= holds + n * 45 && text[i] !== ' ') blit(ctx, CD_PIC.word, CD_LETTERS.indexOf(text[i]) * 12, 0, 12, 14, x0 + at[i] - 2, y0 + (ms < 60 ? 2 : 0)); } } });
}

// ---- how it goes on
function cdStart(e, A) {
  const K = cdOf(), a = e.act = { kind: 'library', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true }; if (!K.on) { cdBegins(e, a); return; }
  if (!K.late && e.phase > 1) { K.late = true; K.turn = 0; K.pages += CD_PAGES[1] - CD_PAGES[0]; const q = new CdQuill(e, -1); q.unseen = false; K.quills.push(q); }                          // (and one more quill)
  if (K.owes >= CD_BUSY && cdUnread().length >= CD_ENOUGH) { a.A = cdMove('cut'); K.owes = 0; cdSays(e.x, e.y - 112, K.heard ? 'WHO...?' : 'WHO... WROTE... THIS?', 700); if (!K.heard) cbLog("Your steps: it has to read them, and it can't help it"); K.heard = true; cdEnter(e, a, 'hears'); return; }               // something is written there!
  K.owes++; K.n = 0; const turns = CD_TURNS[cdHalf()], id = turns[K.turn++ % turns.length]; a.A = cdMove(id === 'moth' ? 'snail' : id); if (id === 'moth') { cdSays(e.x, e.y - 112, 'SHH...', 600); K.swarm = [cb.hero.x, cb.hero.y - 16]; } cdEnter(e, a, { turn: 'goes', moth: 'hunts', dots: 'nears' }[id] ?? 'bids');
}
function cdEnter(e, a, st) { a.st = st; a.g0 = cb.g; a.did = false; e.since = cb.g; e.outside = ['waits', 'wells'].includes(st); e.away = st === 'waits'; }
function cdRests(e, a, ms = BOSSES[e.boss].rest[cdHalf()]) { cdOf().swarm = null; for (const q of cdOf().quills) if (!q.todo.length) q.leaves(); e.before = 0; e.outside = e.away = false; a.end = cb.g; a.rest = ms; }
function cdClears(e) {                                 // all that is on its way is gone
  const K = cdOf(); e.before = 0; for (const o of cdAll('marked')) o.until = cb.g; for (const l of cdAll('leaf')) if (['edge', 'flies'].includes(l.does)) l.until = cb.g; for (const s of cdAll('snail')) s.bursts(); for (const m of cdAll('moth')) m.over = null; K.writes = []; K.page = K.swarm = null; for (const q of K.quills) q.leaves();
}
function cdBreaksOff(e, q) {                           // Lio has struck a quill, in the middle of a sentence
  const K = cdOf(), a = cdAct(e), { x, y } = q; for (const w of K.writes) if (w.q === q) w.breaks(); cdBlot(x, y, 1); cdPlays(x, y, 8, 11); vgShakes(3, 180); cbLog('The sentence breaks off'); cdLoses(CD_BREAKS, x, y); if (a?.st === 'leads' && !e.scripted && K.writes.every(w => w.over)) { K.writes = []; cdEnter(e, a, 'breaks'); }
}
function cdBegins(e, a) {                              // an empty pedestal, ink before it, and loose pages. (A library has no broken columns)
  const K = cdOf(); K.on = true; [e.x, e.y] = CD_HOME; e.aim = 90; ssTurned(e); PILLARS.length = 0; PILLARS.push(Object.assign([98, 101, 44, 9], { hall: true })); K.from = [cb.hero.x, cb.hero.y]; K.quills = [new CdQuill(e)];
  bdAdd({ library: 'air', ground: true, update: step => { cdLives(e); cdShowsHim(e, step); } }); for (const front of [false, true]) bdAdd({ library: 'whirl', sortY: () => e.y + (e.before || 0) + (front ? 0.2 : -0.2), draw: ctx => cdWhirls(ctx, e, front) });
  bdAdd({ library: 'stand', sortY: () => CD_STAND[1], draw: ctx => { if (K.stand) blit(ctx, CD_PIC.pedestal, Math.floor(cb.g / 420) % 2 * 64, 0, 64, 60, CD_STAND[0] - 32, CD_STAND[1] - 50); } }); CD_MOTHS.forEach(cdMoth);
  cdBlot(...CD_HOME, 2, 3000); for (let i = 0; i < CD_PAGES[0]; i++) { const [ux, uy] = uv(360 * i / CD_PAGES[0] + 17), x = CD_HOME[0] + ux * 112, y = CD_HOME[1] + uy * 30 + 24; new CdLeaf(e, i, x + 8, y - 4, 6, x, y, true); } cdEnter(e, a, 'waits');
}
function cdGoesOn(e, a) {
  const K = cdOf(), h = cb.hero, id = a.A.id, late = cdHalf(); K.n = 0; if (id === 'cross') { cdEnter(e, a, 'crosses'); return; } if (id === 'lines') { cdEnter(e, a, 'leads'); K.writes = CD_LINES.ways[late].map((bands, i) => new CdLines(K.quills[i], bands, i === 1, late)); return; }
  cdEnter(e, a, 'draws'); const y = (x, d) => Math.abs(x - h.x) < 80 ? h.y > 205 ? 122 : 288 : bdHeld(h.y + d, 128, 284), at = [[CB.L + 24, y(CB.L + 24, -24)], [CB.R - 24, y(CB.R - 24, 24)]].sort((p, q) => Math.abs(q[0] - h.x) - Math.abs(p[0] - h.x));                 // (never right beside him)
   at.push([bdHeld(h.x < CB.MID ? h.x + 110 : h.x - 110, CB.L + 40, CB.R - 40), h.y > 200 ? 122 : 288]); at.slice(0, CD_SNAILS[late]).forEach(([x, y], i) => new CdSnail(e, x, y, K.quills[i]));
}
function cdGlides(e, x, y, px, room = CD_ROOM) {       // so many px over the ground nearer to there. True: it is there
  [x, y] = cdKept(x, y, room); const d = ssFar(x, y, e.x, e.y); if (d <= px) { e.x = x; e.y = y; return true; } e.x += (x - e.x) / d * px; e.y += (y - e.y) / d * px; return false;
}
function cdBeside(e, ps) {                             // it stands beside the line, on the far side of it if it can, and looks down at it
  const a = ps[0], b = ps[Math.min(4, ps.length - 1)]; let ux = b.x - a.x, uy = (b.y - a.y) / SS_FLAT; if (Math.hypot(ux, uy) < 8) [ux, uy] = [1, 0]; let [nx, ny] = bdUnit(uy, -ux); const room = k => { const x = a.x + nx * k, y = a.y + ny * k; return x >= CD_ROOM[0] && x <= CD_ROOM[2] && y >= CD_ROOM[1] && y <= CD_ROOM[3]; };
  if (Math.abs(ny) > 0.35) { if (ny < 0) [nx, ny] = [-nx, -ny]; } else if ((e.x - a.x) * nx > 0 && room(44) || !room(-44)) [nx, ny] = [-nx, -ny]; e.aim = glDir(Math.atan2(ny * SS_FLAT, nx) * 180 / Math.PI) * 45; return CD_FINGER[glDir(e.aim)];                                  // (or on the side where it is)
}
function cdStands(e, x, y, at, then = null) {          // which way it has to face so that its hand comes down there: from behind him, or from beside him; from the near side it would hide him. (then: and there, a little later)
  const was = cdOf().side; let best = 1e9, side = 0; for (let d = 0; d < 8; d++) { const [dx, dy] = at[d], off = ([px, py]) => ssFar(...cdKept(px - dx, py - dy, CD_ROOM), px - dx, py - dy), costs = ssFar(...cdKept(x - dx, y - dy, CD_ROOM), e.x, e.y) + 6 * off([x, y]) + (then ? 4 * off(then) : 0) + (d < 5 ? 0 : 140) - (d === was ? 30 : 0); if (costs < best) { best = costs; side = d; } } return side;
}
function cdHands(e, x, y, at, px) {                    // it goes to where its hand is over that place. True: there it is
  const K = cdOf(), [dx, dy] = at[K.side], there = cdGlides(e, x - dx, y - dy, px); e.aim = ssFar(...cdKept(x - dx, y - dy, CD_ROOM), e.x, e.y) < 40 ? K.side * 45 : angTo(e, cb.hero); return there && e.view === K.side;
}
function cdJabs(e, a) {                                // an ellipsis: one on him, and two more that way he is going
  const K = cdOf(), h = cb.hero, Q = CD_DOTS, [x, y] = cdKept(h.x, h.y); let [ux, uy] = h.moving ? bdUnit(...cb.move) : [h.x < e.x ? -1 : 1, 0]; const turns = (v, u, lo, hi) => v + u < lo || v + u > hi ? -1 : 1; ux *= turns(x, ux * Q.apart[0] * 2, CD_FIELD[0], CD_FIELD[2]); uy *= turns(y, uy * Q.apart[1] * 2, CD_FIELD[1], CD_FIELD[3]);
  const at = i => cdKept(x + ux * Q.apart[0] * i, y + uy * Q.apart[1] * i); K.side = cdStands(e, x, y, CD_JAB, at(2)); cdEnter(e, a, 'jabs'); K.dots = [0, 1, 2].map(i => new CdRing(...at(i), Q.ring, Q.first + Q.each[cdHalf()] * i, 'dot', r => { vgShakes(2, 110); cdSplat(r.x, r.y, 0); cdBlot(r.x, r.y, 2); cdSays(r.x, r.y - 46, 'DOT.', 240, true); }));
}
function cdSlaps(e, a, x, y, move = 'slap') {          // and the flat of its other hand. That is a full stop
  const K = cdOf(); [x, y] = cdKept(x, y); K.side = cdStands(e, x, y, CD_PALM); cdEnter(e, a, 'slaps'); K.ring = new CdRing(x, y, CD_SLAP.ring, CD_SLAP.takes, move, r => { vgShakes(6, 300); cdSplat(r.x, r.y, 1); cdBlot(r.x, r.y, 4); cdSays(r.x, r.y - 72, 'STOP.', 420); cdSpats(r.x, r.y); });
}
function cdHunts(e, a, step) {                         // they eat books! It goes where they are, and he is, and stands beside him, or behind him. True: there it is
  const h = cb.hero, n = CD_CLAP.hands, at = Array.from({ length: 8 }, (_, d) => uv(d * 45).map((v, i) => v * n * (i ? SS_FLAT : 1))), K = cdOf(); K.side = cdStands(e, h.x, h.y, at); return cdHands(e, h.x, h.y, at, CD_GLIDES.hunts * step);
}
function cdSpreads(e, a) {                             // it spreads its hands, and claps them shut over the moths, and over him
  const h = cb.hero, K = cdOf(), d = e.view === K.side ? K.side : glDir(Math.atan2((h.y - e.y) / SS_FLAT, h.x - e.x) * 180 / Math.PI), [ux, uy] = uv(d * 45); K.side = d; e.aim = d * 45; let x = e.x + ux * CD_CLAP.hands, y = e.y + uy * CD_CLAP.hands * SS_FLAT; if (ssFar(x, y, h.x, h.y) < 46) [x, y] = [h.x, h.y]; cdEnter(e, a, 'spreads');
  K.ring = new CdRing(...cdKept(x, y, CD_DRIPS), CD_CLAP.ring, CD_CLAP.takes[K.n ? 1 + cdHalf() : 0], 'clap', r => {
    vgShakes(4, 220); cdBlot(r.x, r.y, 1); const g0 = cb.g; bdAdd({ library: 'plays', x: r.x, y: r.y, sortY: () => r.y + 9, until: g0 + 7 * CD_STEP, draw: ctx => blit(ctx, CD_PIC.dust, Math.floor((cb.g - g0) / CD_STEP) * 160, 0, 160, 100, r.x - 80, r.y - 62) });          // its hands are wet, too
    for (const m of cdAll('moth')) { const [vx, vy] = uv(m.i * 36 + cdRand(-20, 20)); m.flees = [r.x + vx * 74, r.y - 26 + vy * 40, cb.g + 380]; } cdSheds(e);                       // (they have got away, all of them. And the wind of its own hands takes a page with it)
  });
}
function cdComes(e, a, step) {
  const K = cdOf(), ps = cdUnread(); if (!ps.length) { cdRests(e, a); return; } const [fx, fy] = cdBeside(e, ps), p = ps[0]; if (cdGlides(e, p.x - fx, p.y - fy, CD_GLIDES.comes * step) && e.view === glDir(e.aim)) { K.word = [p.x, p.y]; K.readAt = cb.g; cdEnter(e, a, 'reads'); }
}
function cdReads(e, a, step) {                         // step by step, with its finger; and for every second one it pays
  const K = cdOf(), ps = cdUnread(), p = ps[0], t = cb.g; if (!p) {
    if (t - K.readAt > 180) cdSlaps(e, a, ...K.word, 'stop'); return;              // and a full stop
  }
  if (Math.hypot(p.x - K.word[0], p.y - K.word[1]) > 32) { cdEnter(e, a, 'comes'); return; } const [fx, fy] = cdBeside(e, ps); cdGlides(e, p.x - fx, p.y - fy, CD_GLIDES.reads * step);                // (it goes on somewhere else)
  const [vx, vy] = CD_FINGER[e.view ?? 2]; if (t - K.readAt < CD_A_WORD || Math.hypot(e.x + vx - p.x, e.y + vy - p.y) > 14 && t - K.readAt < 500) return; p.read = K.readAt = t; K.word = [p.x, p.y]; if (++K.read % CD_EACH) return;
  cdSheds(e); cdLoses(CD_PAYS, p.x, p.y); if (K.pages <= 0 && !e.scripted && !e.dead) cdPaid(e, a);
}
function cdSheds(e) {                                  // one of its pages less
  const K = cdOf(); if (K.pages <= 0) return; K.pages--; const [x, y] = cdPlace(e, K.pages), [ux, uy] = uv(++K.shed * 137.5); new CdLeaf(e, K.shed, e.x + x, e.y, -y, e.x + ux * cdRand(30, 92), e.y + uy * cdRand(14, 44));
}
function cdPaid(e, a) { cdSays(e.x, e.y - 100, '...PAID...'); vgShakes(4, 260); cbLog('It has paid with its last page, and can\'t stand any more: strike'); cdEnter(e, a, 'melts'); }
function cdStepOn(e, step) {                           // one step of a move; at its end it rests (gbStep)
  const a = e.act, K = cdOf(), h = cb.hero, late = cdHalf(), ms = cb.g - a.g0, all = CD_OWN[a.st][0], over = ms >= all, next = st => cdEnter(e, a, st), down = () => { e.aim = 90; return e.view === 2; };
  switch (a.st) {
    case 'waits':                                      // it drips, upwards
      if (ms > 300 && cb.g >= K.stirs) { K.stirs = cb.g + 170; cdPlays(CD_HOME[0] + cdRand(-20, 20), CD_HOME[1] + cdRand(-8, 4), 8, 11); } if (ms > 950 && !a.did) { a.did = true; for (const l of cdAll('leaf')) l.edge(200 + l.i * 40); } if (!over) break;
      K.quills[0].unseen = false; cdPlays(CD_HOME[0], CD_HOME[1] + 3, 3, 7, true); vgShakes(4, 320); cdSays(CD_HOME[0], 16, 'WHO... READS...?'); next('wells'); break;
    case 'wells': if (over) { K.pages = CD_PAGES[0]; cdRests(e, a, 800); } break;
    case 'bids': ssLooks(e); if (over) cdGoesOn(e, a); break;
    case 'nears': K.side = cdStands(e, h.x, h.y, CD_JAB); if (cdHands(e, h.x, h.y, CD_JAB, CD_GLIDES.nears * step) && ms > 60 || over) cdJabs(e, a); break;
    case 'jabs': { const R = K.dots, r = R.find(o => o.ms() < o.takes + 50) ?? R[2]; cdHands(e, r.x, r.y, CD_JAB, CD_GLIDES.nears * step); if (R[2].ms() >= R[2].takes + 70) cdSlaps(e, a, h.x, h.y); break; }
    case 'slaps': { const r = K.ring, t = r.ms(); if (t < r.takes) cdHands(e, r.x, r.y, CD_PALM, CD_GLIDES.nears * step); if (t >= r.takes + 440) if (a.A.id === 'dots' && ++K.n < CD_DOTS.rounds[late]) next('nears'); else cdRests(e, a); break; }
    case 'crosses': { ssLooks(e); const n = CD_CROSSES[late], each = CD_CROSS.each[late]; if (K.n < n && ms >= K.n * each) cdHatches(K.n++); if (ms >= (n - 1) * each + CD_CROSS.takes + CD_CROSS.races + 200) cdRests(e, a); break; }
    case 'draws': ssLooks(e); if (over) cdRests(e, a); break;
    case 'hunts': K.swarm = [h.x, h.y - 16]; if (ms > 60 && cdHunts(e, a, step) || ms >= (K.n ? CD_CLAP.hunts : all)) cdSpreads(e, a); break;
    case 'spreads': { const r = K.ring, [ux, uy] = uv(K.side * 45); if (r.ms() < r.takes * 0.6) K.swarm = [r.x, r.y - 14]; cdGlides(e, r.x - ux * CD_CLAP.hands, r.y - uy * CD_CLAP.hands * SS_FLAT, CD_GLIDES.hunts * step); if (r.ms() >= r.takes - CD_STEP) next('claps'); break; }
    case 'claps': if (over) if (K.pages <= 0) cdPaid(e, a); else if (++K.n < CD_CLAPS[late]) next('hunts'); else { K.swarm = null; next('looks'); } break;
    case 'looks': if (over) cdRests(e, a); break;
    case 'leads': ssLooks(e); if (K.writes.every(w => w.over)) { K.writes = []; cdRests(e, a); } break;
    case 'breaks': case 'rises': if (over) cdRests(e, a); break;
    case 'hears': { const p = cdUnread()[0]; if (p) e.aim = angTo(e, p); if (over) next('comes'); break; }
    case 'comes': cdComes(e, a, step); break;
    case 'reads': cdReads(e, a, step); break;
    case 'melts': if (over) next('pool'); break;
    case 'pool': if (over) { next('calls'); K.ring = null; cdAll('leaf').forEach((l, j) => l.edge(CD_OWN.calls[0] + 45 * j)); } break;                                              // then they all fly back to it; and it wells up, and ink bursts out all round
    case 'calls': if (!K.ring && ms >= CD_OWN.calls[0] - CD_SLAP.takes) K.ring = new CdRing(e.x, e.y, CD_SLAP.ring, CD_SLAP.takes, 'burst', r => { vgShakes(5, 280); cdSplat(r.x, r.y, 1); cdBlot(r.x, r.y, 4); }); if (over) next('rises'); break;
    case 'goes':
      if (ms > 60 && cdGlides(e, ...CD_HOME, CD_GLIDES.home * step)) { if (down()) { next('grips'); K.n = 1; cdTurnsPage(e, 0); } } else if (Math.hypot(CD_HOME[0] - e.x, CD_HOME[1] - e.y) > 6) e.aim = Math.atan2(CD_HOME[1] - e.y, CD_HOME[0] - e.x) * 180 / Math.PI; break;
    case 'grips': if (!K.page) cdRests(e, a); else if (K.page.ms() >= K.page.grips) { e.before = 1000; next('turns'); } break;             // (it throws the page: that doesn't fall on it)
    case 'turns': if (over) if (K.n++ < 2) { e.before = 0; next('grips'); cdTurnsPage(e, 1); } else cdRests(e, a); break;                    // and one more
    case 'ebbs': if (over) next('pours'); break;
    case 'pours': { const [x, y] = CD_BEHIND, d = ssFar(x, y, e.x, e.y), there = cdGlides(e, x, y, Math.max(CD_GLIDES.ends, d / Math.max(150, 1300 - ms)) * step, [CB.L, 0, CB.R, 304]); if (down() && there) next('home'); break; }
    case 'home': if (over) cbKill(e, {}); break;
  }
}
function cdTurnsPage(e, again) { const K = cdOf(); K.page = new CdPage(e, 1 + K.turned % 2, again || K.turned ? 3 : 4, again); K.turned++; cdSays(CD_HOME[0], CD_HOME[1] - 112, again ? 'AND ON...' : 'READ ON...'); }
function cdPose(e, a, t = cb.g) {                      // which of its drawings is up: [action, drawing]
  if (!a) return ['idle', Math.floor(Math.max(0, t - (e.since ?? 0)) / 167) % 8]; const [all, act, seen] = CD_OWN[a.st], K = cdOf(); let ms = Math.max(0, t - a.g0), long = all; if (K.page && a.st === 'grips') { ms = K.page.ms(); long = K.page.grips; } else if (K.page && a.st === 'turns') ms = K.page.ms() - K.page.grips;
  if (a.st === 'jabs') { const R = K.dots, u = t - R[0].g0, i = R.findIndex(r => u < r.takes + 2 * CD_STEP), q = u - R[i < 0 ? 2 : i].takes; return q < -CD_STEP ? ['jab_windup', !i && u < 200 ? 0 : 1] : ['jab', Math.min(2, Math.floor(q / CD_STEP) + 1)]; }          // up, and down, and up
  if (a.st === 'slaps') { const q = t - K.ring.g0 - K.ring.takes; return q < -CD_STEP ? ['slap_windup', bdHeld(Math.floor((q + K.ring.takes) / 210), 0, 2)] : ['slap', Math.min(4, Math.floor(q / CD_STEP) + 1)]; }
  if (a.st === 'spreads') return ['clap_windup', bdHeld(Math.floor((t - K.ring.g0) / (K.ring.takes - CD_STEP) * 4), 0, 3)];
  if (a.st === 'crosses') { let f = -1; const each = CD_CROSS.each[cdHalf()]; for (let j = 0; j < CD_CROSSES[cdHalf()]; j++) { const q = ms - j * each - CD_CROSS.takes + CD_STEP; if (q >= 0) f = Math.min(4, Math.floor(q / CD_STEP)); } return f < 0 ? ['bid_windup', 3] : ['bid', f]; }                     // up, and down with every stroke
  if (!seen) { const [, n, d] = BOSSES[e.boss].anims[act]; return [act, Math.floor(ms / d) % n]; } return [act, seen[bdHeld(Math.floor(ms / long * seen.length), 0, seen.length - 1)]];
}
function cdLives(e) {                                  // whatever it does: the floor, and his boots
  const K = cdOf(), t = cb.g; K.blots = K.blots.filter(b => cdBlotShown(b) >= 0 && !cdGone(b.x, b.y)); K.prints = K.prints.filter(p => (p.read === null ? t - p.born < CD_BOOTS.lasts : t - p.read < CD_BOOTS.read) && !cdGone(p.x, p.y)); K.lines = K.lines.filter(w => w.done === null || t - w.done < CD_LASTS + 1200); if (!e.dead && !e.scripted) cdBoots(cb.hero);
}

function cdShowsHim(e, step) {                         // wherever it only stands it doesn't stand before him: it glides on, till he can be seen again
  const h = cb.hero, st = cdAct(e)?.st, dy = e.y - h.y; if (e.dead || e.scripted || e.outside || st && !CD_STANDS.includes(st) || cb.g < Math.max(e.frozenUntil, e.stunUntil, e.pinnedUntil, e.statueUntil) || Math.abs(e.x - h.x) > 30 || dy < -8 || dy > 70) return;
  if (h.y - 24 >= CD_ROOM[1]) cdGlides(e, e.x, h.y - 24, 0.26 * step); else cdGlides(e, h.x + (h.x > CB.R - 70 || e.x < h.x && h.x > CB.L + 70 ? -50 : 50), e.y, 0.26 * step);
}

// ---- the library of Sylvanreach, going down into the dark, and what is written on its floor
function cdFloor(ctx) {                                // over the floor, under everyone
  const K = cb.library; if (!K?.on) return; const t = cb.g; if (K.under) ctx.drawImage(K.under.canvas, STAGE.X, 0); else cbPic(ctx, CD_PIC.ground, 0, 0); if (K.washes !== null && K.under) cdWashes(ctx, (t - K.washes) * 0.25);
  ctx.save(); ctx.beginPath(); ctx.rect(CB.L, 90, CB.W, 214); ctx.clip();
  for (const w of K.lines) { const dry = w.done !== null && t - w.done > CD_DRIES, fades = w.done === null ? 0 : Math.floor((t - w.done - CD_LASTS) / 110); [...w.text].forEach((c, i) => { const x = w.at[i]; if (c !== ' ' && (w.back ? x >= w.upto : x <= w.upto - 4) && i * 7 % 11 >= fades && !cdGone(x, w.y)) blit(ctx, CD_PIC.script, CD_ORDER.indexOf(c) * 7, dry ? 11 : 0, 7, 11, x - 1, w.y - 8); }); }
  for (const b of K.blots) {
    const f = cdBlotShown(b); if (f < 0) continue; if (b.kind < 5) { blit(ctx, CD_PIC.blot, f * 144, b.kind * 76, 144, 76, b.x - 72, b.y - 38); continue; } const i = b.kind - 5, half = CD_ENDS[i][0], [mx, my] = i < 2 ? [124, 81] : [136, 20], w = b.drawn >= 1 ? mx * 2 : Math.round(mx - half + 2 * half * b.drawn), x = b.back ? mx * 2 - w : 0;                   // (as much of it as the quill has drawn, from the end where it began)
    if (w > 0) blit(ctx, CD_PIC.stroke, f * 272 + x, i * 162, w, my * 2, b.x - mx + x, b.y - my, w, my * 2);
  }
  for (const p of K.prints) blit(ctx, CD_PIC.print, p.way * 17, ((p.read !== null ? 4 : t - p.born < 1300 ? 0 : 2) + (p.left ? 0 : 1)) * 13, 17, 13, p.x - 8, p.y - 6);
  for (const o of cdAll('marked')) if (o instanceof CdLines) o.marks(ctx); else if (o instanceof CdPage) o.floor(ctx); else o.mark.draw(ctx); for (const l of cdAll('leaf')) l.mark?.draw(ctx); for (const o of cdAll('snail')) o.marks(ctx); ctx.restore();
}
function cdWashes(ctx, wide) {                         // at the end the ink runs off, and one sees the stones again, from the pedestal on, with a checker for its edge
  if (wide > 400) { cbPic(ctx, CD_PIC.ground, 0, 0); return; } const p = glStage('cd-stones'), W = STAGE.W, H = STAGE.H, d = p.createImageData(W, H), px = new Uint32Array(d.data.buffer), cx = CD_STAND[0] - STAGE.X, half = (r, v) => r > Math.abs(v) ? Math.sqrt(r * r - v * v) : -1;
  for (let y = 0; y < H; y++) { const v = (y - CD_STAND[1]) / 0.8, out = half(wide, v), full = half(wide - 14, v); if (out >= 0) for (let x = Math.max(0, Math.ceil(cx - out)), end = Math.min(W - 1, cx + out); x <= end; x++) if (Math.abs(x - cx) < full || (x + y) % 2 === 0) px[y * W + x] = 0xffffffff; }
  p.putImageData(d, 0, 0); p.globalCompositeOperation = 'source-in'; cbPic(p, CD_PIC.ground, 0, 0); p.globalCompositeOperation = 'source-over'; glLay(ctx, p);
}

// ---- the end: it runs back to where it lay, and lays the book down there. Then the ink rains down, and one can read what is on the pedestal
function cdEnds(e) {                                   // (cbKill: whatever took its last HP. It keeps one, and nobody can touch it now)
  const K = cdOf(), low = ['pool', 'calls'].includes(cdAct(e)?.st); cdClears(e); K.pages = 0; e.scripted = true; e.hp = 1; e.outside = false; e.venom = e.burn = e.chill = e.static = 0; e.frozenUntil = e.stunUntil = e.pinnedUntil = e.statueUntil = 0; e.act = { kind: 'library', A: cdMove('cut'), g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true };
  cdEnter(e, e.act, low ? 'pours' : 'ebbs'); cbLog('It is over: it runs back to where it lay');
}
function cdEnd(e) {
  const K = cb.library; if (!K || !BOSSES[e.boss].library) return; const B = BOSSES[e.boss], [sx, sy] = CD_BEHIND; e.away = e.outside = false; e.before = 0; cbAt(cb.g + 950, () => { if (cb.library === K) cdSays(sx, sy - 62, 'WHO... READS...?', 700); });
  cbAt(cb.g + 150 + B.anims.death[1] * B.anims.death[2] + CB_LIES + B.reveal * B.anims.dissolve[2], () => {
    if (cb.library !== K) return; K.stand = false; K.washes = cb.g; for (const q of K.quills) { q.unseen = true; cdPlays(q.x, q.y, 3, 7); } cdRains(); cbLog('Carved on it: WHOEVER READS, PAYS'); for (const m of cdAll('moth')) m.sits = true;
    for (let i = 0; i < 16; i++) { const l = new CdLeaf(e, i, sx + cdRand(-30, 30), sy + 4, cdRand(40, 100), sx, sy); l.home([-131, -72, -7, 50, 190, 244, 309, 371][i % 8] + cdRand(-5, 5), [24, 48, 70][i % 3], i * 70); }                       // its pages go back to where they belong
    for (const l of cdAll('leaf')) if (l.does === 'lies') l.home([-120, -77, -2, 58, 182, 236, 301, 360][l.i % 8], [30, 54, 74][l.i % 3], 300 + l.i % 12 * 60);
  });
}
function cdRains() {                                   // it has held on for a thousand years. Now it lets go
  const g0 = cb.g, at = Array.from({ length: 102 }, () => [cdRand(CB.L + 10, CB.R - 10), cdRand(100, 298), cdRand(0, 1500)]); bdAdd({ library: 'rain', over: true, until: g0 + 1760 + 4 * CD_STEP, draw: ctx => { for (const [x, y, late] of at) { const ms = cb.g - g0 - late; if (ms < 0 || ms >= 260 + 4 * CD_STEP) continue; const k = Math.min(1, ms / 260); blit(ctx, CD_PIC.drop, (ms < 260 ? Math.min(2, Math.floor(k * 3)) : 8 + Math.floor((ms - 260) / CD_STEP)) * 44, 0, 44, 40, x - 22, y - 30 - 120 * (1 - k * k)); } } });
}

// ---- the demo's Lio: he strikes, leaves what is red, and mostly walks through its ink, so that it has something to read
function cdBot(h) {
  const K = cb.library, e = K && cdIt(); if (!K?.on || !e || e.dead) return false; const still = () => { cb.move = [0, 0]; return true; }; if (e.scripted) return still(); const st = cdAct(e)?.st ?? 'rest', melee = cbMelee(), P = K.page;
  if (st !== K.sees) { K.sees = st; if (st === 'rest' || st === 'bids') { K.plan = Math.random() < 0.62 ? 'ink' : 'face'; K.wrote = null; } if (st === 'leads') K.plan = Math.random() < 0.6 ? 'quill' : 'face'; if (st === 'grips') K.plan = Math.random() < 0.3 ? 'cut' : 'hole'; } if (['waits', 'wells'].includes(st)) return still();
  const S = cdAll('snail').filter(s => s.aims() || s.does === 'drawn'), lanes = S.filter(s => s.mark).map(s => ({ landed: null, fill: s.mark.fill, holds: (x, y) => s.mark.holds(x, y) && (x - s.x) * s.way[0] + (y - s.y) / SS_FLAT * s.way[1] > -14 }));
  const marks = [...cdAll('marked').filter(o => o.mark), ...cdAll('leaf').filter(l => l.mark)].map(o => o.mark).filter(m => m.landed === null).concat(lanes), L = K.writes.filter(w => !w.over);
  const red = (x, y) => marks.some(m => m.holds(x, y)) || L.some(w => w.holds(x, y)) || S.some(s => ssFar(x, y, s.x, s.y) < 19), bad = (x, y) => [[0, 0], [5, 0], [-5, 0], [0, 3], [0, -3]].some(([dx, dy]) => red(Math.round(x + dx), Math.round(y + dy))), shut = (x, y) => blocked(x, y, 5), way = (x, y) => Math.hypot(x - h.x, y - h.y);
  const to = (x, y) => {                               // straight there, or round what is bad
    if (way(x, y) < 3) return still(); const [ux, uy] = bdUnit(x - h.x, y - h.y); if (!bad(h.x + ux * 12, h.y + uy * 12) && !shut(h.x + ux * 9, h.y + uy * 9)) { cb.move = [ux, uy]; return true; }
    let best = [0, 0], most = -0.4; for (let i = 0; i < 16; i++) { const [vx, vy] = uv(i * 22.5), k = vx * ux + vy * uy; if (k > most && !bad(h.x + vx * 12, h.y + vy * 12) && !shut(h.x + vx * 12, h.y + vy * 12)) { most = k; best = [vx, vy]; } } cb.move = best; return true;
  };
  const tap = o => { h.aim = angTo(h, o); h.face = dirOf8(h.aim); if (cb.g >= cb.botNext) { cb.botNext = cb.g + 230; cbTap(); } return still(); }, near = (a, b) => way(a.x, a.y) - way(b.x, b.y);
  if (P) {                                             // a page with holes in it
    if (K.plan === 'cut' && P.lands() - P.ms() < 700) { if (P.aims()) { h.aim = 0; if (cb.g >= cb.botNext) { cb.botNext = cb.g + 200; cbTap(); } } return still(); }
    if (K.plan !== 'cut') { const [x, y] = P.holes.slice().sort((a, b) => way(...a) - way(...b))[0]; if (way(x, y) < 4) return still(); cb.move = bdUnit(x - h.x, y - h.y); if (way(x, y) / 0.064 > P.lands() - P.ms() && cb.steps > 0 && cb.g - cb.lastStep > 400) cbStep(); return true; }
  }
  if (bad(h.x, h.y)) {                                 // the nearest place where nothing is
    let best = null, least = 1e9; for (let i = 0; i < 24; i++) for (const r of [10, 18, 28, 40, 54, 70, 90, 112]) { const [ux, uy] = uv(i * 15), x = h.x + ux * r, y = h.y + uy * r; if (r < least && !shut(x, y) && !bad(x, y)) { least = r; best = [x, y]; } }
    if (best) { cb.move = bdUnit(best[0] - h.x, best[1] - h.y); if (least > 12 && cb.steps > 0 && cb.g - cb.lastStep > 400 && marks.some(m => m.fill > 0.75 && m.holds(Math.round(h.x), Math.round(h.y)))) cbStep(); return true; }
  }
  const snail = S.filter(s => s.aims()).sort(near)[0]; if (snail && way(snail.x, snail.y) < (melee ? 34 : 90)) return tap(snail);
  if (L.length && K.plan === 'quill') for (const q of K.quills) if (q.aims() && way(q.x, q.y) < (melee ? 30 : 90)) return tap(q);
  if (K.plan === 'ink' && ['rest', 'bids', 'nears', 'jabs', 'slaps', 'crosses', 'draws', 'hunts', 'spreads', 'claps'].includes(st)) {
    const wet = K.blots.filter(b => cb.g - b.born < b.wet - 600).sort(near)[0]; if (K.boots <= 2 && wet && cdUnread().length < 6) { K.wrote = null; return to(wet.x, wet.y); }
    if (K.boots > 0) { if (!K.wrote || way(...K.wrote) < 8) for (let i = 0; i < 12; i++) { K.wrote = [cdRand(CB.L + 30, CB.R - 30), cdRand(120, 280)]; if (way(...K.wrote) > 70 && way(...K.wrote) < 200) break; } return to(...K.wrote); }
  }
  const o = cdOn(e, h.x, h.y); if (melee) return way(o.x, o.y) < 24 ? tap(e) : to(o.x, o.y + (h.y < e.y ? -12 : 12)); return ssFar(h.x, h.y, e.x, e.y) < 70 ? to(h.x + (h.x - e.x), h.y + 14) : false;
}
