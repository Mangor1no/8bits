// Keeper of the Light preview page: the Long Night's Vanguard's moves. Six peoples have just refused, one after another, and Aldric goes alone; and what he meets in the street is the
// very thing that he hasn't got: a crowd that stands shoulder to shoulder, each one's shield over the next, and over it one whom they carry. The one rule: nothing gets through where
// somebody stands beside you. Only the last in a row has nobody, and he is gold. Trip that one, and they go down like dominoes, all the way to the captain. The same moves as in the
// game, with its measures (game/scripts/actors/long_night_vanguard.gd, ranks.gd; pictures: art/src/handdrawn/vanguard/things.py). Lio walks here at 64 px a second, there at 76: so
// whatever he has to walk out of, or to, takes its time here, and what runs after him is slower, by as much. What it shares with other fights is in combat-bedtime.js, combat-troll.js
// and combat-scorpion.js. Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const VG_SHAPES = ['shoulders', 'closeranks', 'followbanner', 'gauntlet', 'makeroom', 'howmanywaves'];
const VG_PIC = Object.fromEntries(['street', 'dawn', 'window', 'pool', 'soldier', 'puddle', 'splash', 'crash', 'surge', 'swirl', 'spark', 'shard', 'glint', 'word'].map(k => [k, `enemies/vanguard-${k}.png`]));
// his states: ms, the action, and which of its drawings are up over that time (null: it loops)
const VG_OWN = {
  waits: [700, 'rise', [0]], rises: [1000, 'rise', [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9]], walks: [6200, 'walk', null], swings: [760, 'sweep_windup', [0, 1, 2]], sweeps: [415, 'sweep', [0, 1, 2, 3, 4]], more: [250, 'sweep_windup', [1, 2]],
  points: [600, 'point_windup', [0, 1, 2]], halts: [332, 'point', [0, 1, 2, 3]], wheels: [14300, 'points', null], lifts: [249, 'raise_windup', [0, 1, 2]], closes: [9000, 'raise', null],
  gathers: [1000, 'charge_windup', [0, 1, 1, 2, 2]], runs: [6000, 'charge', null], stops: [1500, 'idle', null], invites: [10700, 'points', null],
  sinks: [830, 'rise', [9, 8, 7, 6, 5, 4, 3, 2, 1, 0]], waves: [48000, 'rise', [0]], comes: [830, 'rise', [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]], leads: [24000, 'walk', null],
  topples: [664, 'topple', [0, 1, 2, 3, 4, 5, 6, 7]], dazed: [2300, 'dazed', null], again: [415, 'again', [0, 1, 2, 3, 4]],
};
const VG_BELOW = ['waits', 'rises', 'sinks', 'waves', 'comes'];                                                            // nobody can strike him then
const VG_TURNS = [['wheel', 'ring', 'train', 'lane'], ['waves', 'wheel', 'train', 'ring', 'lane']];                        // in turn; in his second half
const VG_SOFT = { topples: 1.5, dazed: 1.5, again: 1.5 }, VG_HURT = { one: 0.004, falls: 0.03 };                           // so much a blow does then; and of his HP: each of them who goes down, and he himself
const VG_STEP = 83, VG_RED = '#e4304c', VG_LETTERS = 'WEI?.CLANG', VG_IRON = [0, 0, 1], VG_BRONZE = [2], VG_GOLD = [3];    // ms: a drawing; splinters: of a shield, of the captain's, and of one who has nobody beside him
const VG_HUB = [120, 132], VG_BOARD = [26, 14], VG_STREET = [CB.L + 14, 46, CB.R - 14, 296], VG_ROOM = [CB.L + 32, 74, CB.R - 32, 286];              // the drain in the middle of the street; so far from the middle of his shield a blow meets him; where one of them can stand, and he
const VG_WALKS = 0.12, VG_RUNS = 0.112, VG_BENDS = 0.175, VG_PASSES = 1500;                                               // px a ms, over the ground; as he runs, and so many degrees a ms he can turn then; ms: so long he runs on when he has run somebody down
const VG_ROOMS = [96, 132, 168], VG_CLOSE = 110, VG_PATIENT = 4600, VG_ENDS = [122, 262], VG_OPEN = 100;                   // px over the ground: so far his banner goes round, and then the black water that it sends out, and that once more (in his second half); who stands nearer than this is swept off, but not more often than this; the two ends of the Gauntlet, and from here one can get at him there
const VG_UP = 64, VG_SURGES = [64, 112, 132, 168];                                                                         // px over the ground: as he comes up out of the water; the rows of its picture
const VG_BESIDE = 16, VG_COMES = 60, VG_FALLS = [80, 66, 50, 420], VG_SINKS = 100, VG_PULLS = 190, VG_NEXT = 62;           // px from one to the next; ms: a drawing, as one of them comes up, falls, lies there, and goes under; so long his spear goes back; and as they fall, from one to the next
const VG_NEAR = 36, VG_WIDE = 15, VG_TURN = 22.5, VG_GOES = 180, VG_STANDS = [310, 265], VG_LINE = 15;                    // Shoulder to Shoulder. px: from him to the first of them, and so far ahead of it their spears are felt; degrees, and ms: a step, and a stand; so many of them it takes to the end of the street
const VG_LINES = [2, 3], VG_STEPS = 13, VG_ABOUT = 640;                                                                    // so many lines, and steps; ms: twice they turn about, and stand so long before that
const VG_GAP = 15, VG_TOUCH = 13, VG_RUNS_IN = 17, VG_FILE = 14, VG_FILES = [[-9, 9], [-17, 0, 17]], VG_BROAD = 32;        // Follow the Banner. px: from one to the next; so near they are felt, and so near he has run into them; so many in a file; px: the files, beside one another; so far to either side it is red
const VG_MEN = 20, VG_RINGS = [84, 66, 52], VG_SHUTS = 66, VG_HOLDS = [300, 360], VG_THRUSTS = 500, VG_IN = 58, VG_OUT = [44, 112], VG_BEATS = [2, 3], VG_AGAIN = [230, 720];                       // Close Ranks. px: it steps in twice; ms: from one to the next, before each step, and before they thrust; px: so far that is felt, and as they have turned about, from there to there; how often they thrust; ms: they stand, and have turned about
const VG_LANE = { wide: 36, gap: 13, near: 27, waits: 760, behind: 30, lead: 617, each: [172, 152], deep: 32, gates: [[2, 3], [5, 6]], beat: [1060, 900], opens: 480 };   // The Gauntlet. px: to either side, from pair to pair, from him to the first; ms till the first of them thrust; px behind Lio; ms: so long before it one sees where, and from pair to pair; px over the ground: so deep to either side; its two gates; ms: from one time that such a one shuts to the next, and so long before one sees it
const VG_WAVE = { every: 1800, beat: 460, goes: 215, step: 14, paces: 2, top: 54, wall: CB.L + 22, places: 32, gap: 2, edge: 3, rises: 110, leads: 244, last: 292 };          // How Many Waves? ms from one to the next, a pace of it; px: a pace, two of them at a time; where the first of them stands, at the end of the street; so many places there are, nobody stands in two of them, and to either side of those at least so many; there they lift him up, so far he comes with them, and no farther
const VG_AT = [[-51, 17], [7, 16], [64, 18], [176, 18], [234, 16], [292, 19]], VG_ORDER = [2, 3, 4, 5, 0, 1], VG_MORNING = 2600, VG_SLANT = 160;          // the windows: human, elf, dwarf; the gate; orc, merfolk, beastkin. They shut as they walked out; ms: so long the morning takes down the street; px: so much further it has got at the right
const VG_BLOWS = { wheel: [60, 0], ring: [60, 20], run: [60, 44], train: [36, 0], lane: [30, 0], sweep: [60, 44], wave: [60, 0] };            // how far, and how high, it throws Lio

const vgOf = () => cb.crowd ??= { on: false, late: false, turn: 0, count: 0, ranks: [], drills: [], goal: VG_HUB, then: '', heading: 0, swept: -1e9, rang: null, rangAt: -1e9, tripped: -1, past: 0, hit: 0, times: 0, rooms: 0, mark: null, shut: VG_AT.map(() => null), dawn: null, sees: null, knows: false };
const vgIt = () => cb.enemies.find(o => o.boss && BOSSES[o.boss].crowd);
const vgAct = e => e?.act?.kind === 'crowd' ? e.act : null;
const vgMove = id => gbAbility(BOSSES[vgIt().boss], id);
const vgMen = () => cb.objs.filter(o => o.crowd === 'man' && o.until > cb.g);
const vgInStreet = (x, y) => x >= VG_STREET[0] && x < VG_STREET[2] && y >= VG_STREET[1] && y < VG_STREET[3];
const vgWay = (dx, dy) => Math.atan2(dy / SS_FLAT, dx) * 180 / Math.PI;                                                    // over the ground, as it lies
const vgRed = M => { M.red = VG_RED; return M; }, vgShakes = (amp, ms) => { cb.shake = { from: cb.real, ms, amp }; };
const vgEased = k => 1 - (1 - k) * (1 - k);
function vgOn(e, x, y) {                               // a blow meets him anywhere round the shield that he stands on (nearOn)
  const q = Math.hypot((x - e.x) / VG_BOARD[0], (y - e.y) / VG_BOARD[1]); return q <= 1 ? { x, y } : { x: e.x + (x - e.x) / q, y: e.y + (y - e.y) / q };
}
function vgHarms(move, id, share, inside, x, y) {      // x, y: where from
  const K = vgOf(), e = vgIt(), A = vgMove(id); if (cb.g < K.hit || cb.hero.held || ssAloft(cb.hero) || !e || e.dead) return false;
  const got = ssHarms(move, A.name, A[share], inside, x, y, e, VG_BLOWS); if (got) K.hit = cb.g + 600; return got;
}
function vgHurt(e, h, notes) {                         // a blow on him (cbHit). At the end of the Gauntlet nobody covers him: that throws him off his shield
  if (!cb.crowd || !BOSSES[e.boss]?.crowd || h.own) return; const st = vgAct(e)?.st, k = VG_SOFT[st]; if (k) { h.dmg = Math.round(h.dmg * k); notes.push('HE IS ALONE: +50%'); }
  if (st === 'invites' && vgOpen(e)) { notes.push('NOBODY COVERS HIM: down he goes'); cbAt(cb.g + 1, () => { if (!e.dead && vgAct(e)?.st === 'invites') vgTopples(e); }); }
}
const vgOpen = e => cb.crowd.drills.some(d => d.ready?.()) && ssFar(cb.hero.x, cb.hero.y, e.x, e.y) < VG_OPEN;
function vgLoses(how, x, y, worth = 1) {               // what he loses with them. (Under the water nobody dies)
  const e = vgIt(); if (!e || e.dead) return; const much = Math.min(Math.round(e.max * VG_HURT[how] * worth), VG_BELOW.includes(vgAct(e)?.st) ? e.hp - 1 : Infinity); if (much < 1) return;
  e.hp -= much; cb.nums.push({ v: much, x: x + Math.random() * 8 - 4, y: y - 12, g0: cb.g, el: 'gold', big: how === 'falls' }); if (e.hp <= 0) cbKill(e, {});
}

// ---- one of the crowd. Whoever strikes him strikes his neighbour's shield; unless he has no neighbour: then all of him is gold
class VgMan {
  constructor(x, y, dir, rank) {
    const K = vgOf(); Object.assign(this, { crowd: 'man', x, y, dir, rank, kind: K.count % 2, beat: K.count * 170, part: 'out', since: 0, bare: false, first: false, going: false, shines: 0, falls: 2, dead: false, white: 0, met: -1 }); K.count++;
    bdAdd(this); if (vgInStreet(x, y)) this.does('comes');
  }
  sortY() { return this.y; }
  does(what) { if (this.part === what) return; this.part = what; this.since = cb.g; if (what === 'comes') vgSplash(this.x, this.y + 1); else if (what === 'goes') this.dead = true; }
  there() { return !this.dead && this.part !== 'comes' && this.part !== 'out'; }                                             // he stands, and is in the way
  standsAt(x, y) { this.x = x; this.y = y; if (this.dead) return; if (!vgInStreet(x, y)) this.part = 'out'; else if (this.part === 'out') this.does('comes'); }           // the line takes him there, if there is a street
  faces(deg) { if (Math.abs(angDiff(deg, this.dir * 45)) > 28) this.dir = glDir(deg); }                                    // on the edge of two views he keeps to the one that he has
  bares(on) { this.bare = this.first = on; }
  trips(dx, dy) {                                      // he goes over, stiff as he is, that way: to his left, to his right, or on
    if (this.dead) return; const turn = angDiff(vgWay(dx, dy), this.dir * 45); this.falls = Math.abs(turn) < 48 ? 2 : turn > 0 ? 1 : 0; this.bares(false); this.does('falls'); this.dead = true;
  }
  struck() { if (this.dead || this.part === 'out') return; this.met = cb.g; if (this.bare) { this.white = cb.g + 66; this.rank.trips(this); } else vgRings(this.x, this.y - 14); }
  halts() { return this.met === cb.g; }                                                                                     // nothing gets through: a shot ends there (cbShotStep)
  aims() {                                             // one can get at him: a shot that sets off from Lio meets nobody else before him
    if (!this.bare || !this.there()) return false; const h = cb.hero, dx = this.x - h.x, dy = this.y - h.y, len = Math.hypot(dx, dy) || 1;
    return !vgMen().some(m => { if (m === this || !m.there()) return false; const x = m.x - h.x, y = m.y - h.y, on = (x * dx + y * dy) / len, off = Math.abs(x * dy - y * dx) / len; return on > 0 && off < 10 && on - Math.sqrt(100 - off * off) < len - 13; });
  }
  update() {
    const ms = cb.g - this.since; if (this.part === 'comes' && ms >= VG_COMES * 4) { this.part = 'stands'; this.since = cb.g; }
    if (this.part === 'goes' && ms >= VG_COMES * 4 || this.part === 'falls' && ms >= VG_FALLS.reduce((s, v) => s + v) + 2 * VG_SINKS) this.until = cb.g;
  }
  shown() {                                            // which of his drawings is up; and which of the ring's that he stands in
    const t = cb.g, b = t + this.beat, loop = Math.floor(t / 150 + this.beat) % 4; let ms = t - this.since;
    switch (this.part) {
      case 'comes': { const f = Math.min(3, Math.floor(ms / VG_COMES)); return [f, Math.min(2, f)]; }
      case 'goes': { const f = Math.min(3, Math.floor(ms / VG_COMES)); return [3 - f, 7 + Math.min(2, Math.floor(ms / 80))]; }
      case 'falls': { let f = 0; while (f < 4 && ms >= VG_FALLS[f]) ms -= VG_FALLS[f++]; if (f > 3) f = Math.min(5, 4 + Math.floor(ms / VG_SINKS)); return [this.falls * 6 + f, f > 3 ? 7 + Math.min(2, Math.floor(ms / 80)) : 3 + loop]; }
      case 'stands': return [4 + Math.floor(b / 420) % 2, 3 + loop];
      case 'levels': return [6 + (this.going ? Math.floor(b / 90) % 4 : Math.floor(b / 480) % 2 * 2), 3 + loop];
      case 'marches': return [10 + (this.going ? Math.floor(b / 80) % 4 : Math.floor(b / 480) % 2 * 2), 3 + loop];
      default: return [14 + (ms < VG_PULLS ? 0 : ms < VG_PULLS + VG_STEP ? 1 : 2), 3 + loop];                                // he thrusts
    }
  }
  floor(ctx) { if (this.part !== 'out') blit(ctx, VG_PIC.puddle, this.shown()[1] * 40, 0, 40, 22, Math.round(this.x) - 20, Math.round(this.y) - 11); }
  draw(ctx) {
    if (this.part === 'out') return; let [f] = this.shown(); const row = this.kind * 16 + this.dir + (this.part === 'falls' ? 8 : 0), x = Math.round(this.x) - 48, y = Math.round(this.y) - 57; if (this.bare && f >= 4 && f < 14) f += 13;
    if (cb.g < this.white) lcWhite(ctx, VG_PIC.soldier, f, row, 96, 80, x, y); else blit(ctx, VG_PIC.soldier, f * 96, row * 80, 96, 80, x, y);
  }
}

// ---- a row of them, from the captain outwards. Whoever is at its end has nobody beside him, unless he stands against something (held); loose: its beginning is an end, too; worth: what each of them costs him: the longer the row, the less
class VgRank {
  constructor(to = {}) { Object.assign(this, { men: [], worth: 1, held: false, loose: false, toHim: true, falling: 0, at: 0, next: 0, fell: 0, over: false }, to); vgOf().ranks.push(this); }
  joins(x, y, dir) { const m = new VgMan(x, y, dir, this); this.men.push(m); return m; }
  end() { return this.men.filter(m => m.there()).at(-1); }
  stood() { return !this.over && this.falling === 0; }
  trips(who = this.end()) {                            // one at its end has been struck
    if (!this.stood() || !who) return; this.at = this.men.indexOf(who); this.falling = this.loose && who !== this.end() ? 1 : -1; this.next = cb.g; vgSpark(who.x, who.y - 14, 1); ssShards(who.x, who.y, 5, 6, 8, VG_PIC.shard, VG_GOLD, 12); vgShakes(2, 120);
    cbLog('He has nobody    down they go, one after another'); vgTripped();
  }
  givesWay() { if (this.stood()) Object.assign(this, { at: 0, falling: 1, next: cb.g }); }                                  // the one whom they lean on isn't there any more
  goes() { for (const m of this.men) if (!m.dead) m.does('goes'); this.over = true; }
  update() {
    const men = this.men, last = this.end(), first = this.loose ? men.find(m => m.there()) : null, e = vgIt(), stood = this.falling === 0;
    for (const m of men) if (!m.dead) { m.bares(stood && !this.held && (m === last || m === first)); if (m.bare && cb.g >= m.shines) { m.shines = cb.g + 760; vgGlint(m.x + 5, m.y - 27); } }
    if (stood || cb.g < this.next) return; while (men[this.at] && (men[this.at].dead || men[this.at].part === 'out')) this.at += this.falling;
    const m = men[this.at], to = men[this.at + this.falling], from = men[this.at - 1]; if (!m) { if (this.falling < 0 && this.toHim) vgFallsWith(this); this.goes(); return; }
    m.trips(...(to ? [to.x - m.x, to.y - m.y] : this.falling > 0 ? from ? [m.x - from.x, m.y - from.y] : [m.x - e.x, m.y - e.y] : [e.x - m.x, e.y - m.y]));
    if (++this.fell % 3 === 1) vgShakes(1.5, 90); ssShards(m.x, m.y, 2, 6, 8, VG_PIC.shard, VG_IRON, 10); vgLoses('one', m.x, m.y - 12, this.worth); this.at += this.falling; this.next = cb.g + VG_NEXT;
  }
}

// ---- something that they do together (its marks: what is red). It is over when they have done it, or when somebody falls
class VgDrill {
  constructor(e, rank) { Object.assign(this, { e, rank, over: false, marks: [], next: 0, from: null }); vgOf().drills.push(this); }
  ends() { this.over = true; }
}
class VgWheel extends VgDrill {                        // Shoulder to Shoulder: lines, from him to the end of the street, go round him like the hands of a clock: a step, and a stand. And twice he points the other way: about turn
  constructor(e, angle, way, stands, about) { super(e, new VgRank({ worth: 0.23 })); Object.assign(this, { angle, way, stands, about, rests: stands, left: VG_STEPS, moving: false }); }
  place(i, a) { const [ux, uy] = ssToward(a), d = VG_NEAR + VG_BESIDE * i; return [this.e.x + ux * d, this.e.y + uy * d]; }
  out() { return VG_NEAR + VG_BESIDE * Math.max(0, this.rank.men.indexOf(this.rank.end())) + 11; }
  goes() { this.from = cb.g; this.shows(); }
  shows() { this.marks = [vgRed(ssFan(this.e.x, this.e.y, this.out(), this.angle + this.way * VG_TURN / 2, VG_TURN / 2))]; }
  turns() { this.way *= -1; this.rests = VG_ABOUT; for (const m of this.rank.men) m.dir = glDir(this.angle + this.way * 90); const a = vgAct(this.e); if (a) a.about = cb.g; }
  update() {
    const t = cb.g, R = this.rank, M = this.marks[0]; if (!R.stood()) { this.ends(); return; }
    if (R.men.length < VG_LINE && t >= this.next) { R.joins(...this.place(R.men.length, this.angle), glDir(this.angle + this.way * 90)); this.next = t + 50; }
    if (this.from === null) return; const ms = t - this.from;
    if (!this.moving) {
      M.fill = ms / this.rests; if (ms < this.rests) return; if (!this.left) { R.goes(); this.ends(); return; }
      this.moving = true; this.from = t; M.fill = 1; M.landed = t; const last = R.end(); if (this.left % 4 === 0 && last) vgSays(last.x, last.y - 34, 'WE.');
    } else {
      const k = Math.min(1, ms / VG_GOES), a = this.angle + this.way * VG_TURN * vgEased(k); R.men.forEach((m, i) => { m.standsAt(...this.place(i, a)); m.dir = glDir(a + this.way * 90); }); this.touches(a);
      if (k >= 1) { this.angle += this.way * VG_TURN; this.moving = false; this.from = t; this.left--; this.rests = this.stands; if (this.about.includes(this.left)) this.turns(); this.shows(); }
    }
    for (const m of R.men) { m.going = this.moving; if (m.part === 'stands') m.does('levels'); }
  }
  touches(a) {
    const { e, way } = this, out = this.out(), [ux, uy] = uv(a), h = cb.hero, [bx, by] = ssToward(a + way * 90);
    vgHarms('wheel', 'wheel', 'dmg', (x, y) => { const dx = x - e.x, dy = (y - e.y) / SS_FLAT, on = dx * ux + dy * uy, off = (dy * ux - dx * uy) * way; return on > 0 && on < out && off > -5 && off < VG_WIDE; }, h.x - bx * 12, h.y - by * 12);
  }
}
class VgTrain extends VgDrill {                        // Follow the Banner: they go where he went, two and three abreast, each in the steps of the one before him
  constructor(e, dx, dy, files) { super(e, null); Object.assign(this, { files: files.map(off => ({ off, rank: new VgRank({ worth: 0.4 }) })), runs: false, pts: vgWayBack(e.x, e.y, vgWay(dx, dy), VG_NEAR + VG_GAP * VG_FILE + 12, Math.max(...files)) }); }
  update() {
    const { e, pts, files } = this, fits = files[0].rank.men.length < VG_FILE && cb.g >= this.next; if (!files.every(f => f.rank.stood())) { this.ends(); return; }
    if (this.runs && ssFar(e.x, e.y, ...pts.at(-1)) > 0.8) pts.push([e.x, e.y]); if (fits) { for (const f of files) f.rank.joins(-100, -100, e.view); this.next = cb.g + 60; }
    this.places(); if (fits) for (const f of files) { const m = f.rank.men.at(-1); m.standsAt(m.x, m.y); } if (!this.runs) return; const men = files.flatMap(f => f.rank.men);
    for (const m of men) { if (m.part === 'stands') m.does('marches'); m.going = true; } const h = cb.hero, there = men.filter(m => m.there()), by = there.sort((p, q) => ssFar(h.x, h.y, p.x, p.y) - ssFar(h.x, h.y, q.x, q.y))[0];
    if (by) vgHarms('train', 'train', 'file', (x, y) => there.some(m => ssFar(x, y, m.x, m.y) < VG_TOUCH), by.x, by.y);
    if (files.some(f => f.rank.men.some((m, i) => i > 4 && m.there() && ssFar(e.x, e.y, m.x, m.y) < VG_RUNS_IN))) vgRunsInto(e);
  }
  places() {
    const P = this.pts, many = this.files[0].rank.men.length; let i = P.length - 1, gone = 0, k = 0;
    for (; i > 0 && k < many; i--) {
      const [x, y] = P[i], [x1, y1] = P[i - 1], l = ssFar(x, y, x1, y1), ux = (x - x1) / (l || 1), uy = (y - y1) / SS_FLAT / (l || 1);
      while (k < many && l > 0 && gone + l >= VG_NEAR + VG_GAP * k) {
        const q = (VG_NEAR + VG_GAP * k - gone) / l; for (const f of this.files) { const m = f.rank.men[k]; m.x = x + (x1 - x) * q - uy * f.off; m.y = y + (y1 - y) * q + ux * f.off * SS_FLAT; m.faces(vgWay(x - x1, y - y1)); } k++;
      } gone += l;
    }
    if (i > 60) P.splice(0, i - 8);
  }
}
function vgWayBack(x, y, a, long, wide) {              // where he would have come from: straight, and along the houses where those are in the way
  const x0 = VG_STREET[0] + 8 + wide, y0 = VG_STREET[1] + 8 + wide / 2, x1 = VG_STREET[2] - 8 - wide, y1 = VG_STREET[3] - 8 - wide / 2, pts = [[x, y]], pull = (v, lo, hi, wide) => Math.max(0, 1 - (v - lo) / wide) - Math.max(0, 1 - (hi - v) / wide);
  for (let i = 1; i < long / 4; i++) {
    const [ux, uy] = uv(a), want = Math.atan2(uy + pull(y, y0, y1, 20) * 1.7, ux + pull(x, x0, x1, 40) * 1.7) * 180 / Math.PI + 1.1; a += bdHeld(angDiff(want, a), -9.7, 9.7);
    const [vx, vy] = ssToward(a); x = bdHeld(x + vx * 4, x0, x1); y = bdHeld(y + vy * 4, y0, y1); pts.push([x, y]);
  }
  return pts.reverse();
}
class VgRing extends VgDrill {                         // Close Ranks: round Lio, one after another. As long as it isn't shut, the ones beside the gap have nobody. Then they thrust, inwards; and turn about, and outwards; and later inwards again
  constructor(e, x, y, beats) {
    super(e, new VgRank({ toHim: false, loose: true, worth: 0.75 })); const at = (i, r = VG_RINGS[0]) => { const [ux, uy] = ssToward(360 * i / VG_MEN); return [x + ux * r, y + uy * r]; }, inside = i => vgInStreet(...at(i));
    let first = Math.floor(Math.random() * VG_MEN); for (let i = 0; i < VG_MEN; i++) if (inside(i) && !inside(i - 1)) first = i;        // it begins at a wall, if there is one
    Object.assign(this, { x, y, at, beats, beat: 0, stage: -1, who: Array.from({ length: VG_MEN }, (_, i) => first + i).filter(inside) });
  }
  update() {                                           // stage -1: it isn't shut yet; 0, 1: before a step; 2: before a thrust; 3: after it
    const t = cb.g, R = this.rank, men = R.men, { x, y } = this; if (!R.stood()) { this.ends(); return; }
    if (this.stage < 0) {
      if (men.length < this.who.length) { if (t >= this.next) { const i = this.who[men.length]; R.joins(...this.at(i), glDir(360 * i / VG_MEN + 180)); this.next = t + VG_SHUTS; } return; }
      if (!men.at(-1).there()) return; R.held = true; this.stage = 0; this.from = t; this.marks = [vgRed(ssDisc(x, y, VG_IN))]; vgSays(x, y - 70, 'WE.'); for (const m of men) m.does('levels'); return;
    }
    const ms = t - this.from, M = this.marks[0], s = this.stage, all = this.beat ? VG_AGAIN[1] : VG_THRUSTS; if (s < 3) M.fill = this.beat ? ms / all : (ms + [0, VG_HOLDS[0], VG_HOLDS[0] + VG_HOLDS[1]][s]) / (VG_HOLDS[0] + VG_HOLDS[1] + VG_THRUSTS);
    if (s < 2) {
      const k = bdHeld((ms - VG_HOLDS[s]) / 190 + 1, 0, 1), r = VG_RINGS[s] + (VG_RINGS[s + 1] - VG_RINGS[s]) * vgEased(k); men.forEach((m, i) => { m.going = k > 0; [m.x, m.y] = this.at(this.who[i], r); }); if (ms >= VG_HOLDS[s]) { this.stage++; this.from = t; }
    } else if (s === 2) {
      for (const m of men) { m.going = false; if (ms >= all - VG_PULLS) m.does('thrusts'); } if (ms < all) return;
      this.stage = 3; this.from = t; M.fill = 1; M.landed = t; vgShakes(4, 220); if (this.beat % 2) vgSurge(x, y, 1); else vgSplash(x, y + 1, true); vgHarms('ring', 'ring', 'dmg', (px, py) => M.holds(Math.round(px), Math.round(py)), x, y);
    } else if (ms >= VG_AGAIN[0]) {                    // about turn
      if (++this.beat >= this.beats) { R.goes(); this.ends(); return; } this.stage = 2; this.from = t; for (const m of men) { m.does('levels'); m.dir = (m.dir + 4) % 8; }
      this.marks = [vgRed(this.beat % 2 ? vgBand(x, y, ...VG_OUT) : ssDisc(x, y, VG_IN))]; vgSays(x, y - 70, 'WE.');
    }
  }
}
class VgLane extends VgDrill {                         // The Gauntlet: two rows, and at the end of the way between them he waits. Their spears cross behind Lio, and then where he stood a moment ago; and further on two gates of spears open and shut
  constructor(e, half) {
    super(e, null); const h = cb.hero, L = VG_LANE, way = Math.sign(e.y - h.y) || -1; Object.assign(this, { each: L.each[half], beat: L.beat[half], way, bands: [], gates: [], formed: 0, thrust: 0, rows: [new VgRank({ held: true, worth: 0.8 }), new VgRank({ held: true, worth: 0.8 })], pairs: Math.floor((Math.abs(h.y - e.y) + L.behind - L.near) / L.gap) + 1 });
    while (this.pairs > 0 && !vgInStreet(120, this.y(this.pairs))) this.pairs--;
  }
  y(j) { return this.e.y - this.way * (VG_LANE.near + VG_LANE.gap * j); }                                                  // the j-th pair, from him; the last of them shuts it
  ready() { return !this.over && this.from !== null && cb.g - this.from > VG_LANE.waits - 200; }
  band(a, b) { const { x } = this.e, y = (this.y(a) + this.y(b)) / 2; return vgRed(ssPath(x - VG_LANE.wide, y, x + VG_LANE.wide, y, VG_LANE.deep)); }
  does(js, what) { for (const r of this.rows) for (const j of js) if (r.men[j].part !== 'comes') r.men[j].does(what); }
  update() {
    const t = cb.g, L = VG_LANE, { rows, pairs } = this, x = this.e.x; if (!rows.every(r => r.stood())) { this.ends(); return; }
    if (this.formed <= pairs) {
      if (t < this.next) return; const j = this.formed++; rows.forEach((r, i) => { const side = i ? 1 : -1; if (j < pairs) r.joins(x + side * L.wide, this.y(j), i ? 4 : 0); else r.joins(x + side * 9, this.y(j), this.way < 0 ? 6 : 2); });
      this.next = t + 40; if (this.formed > pairs) {
        this.from = t; vgSays(x, this.y(pairs) + 12, 'WE.'); const far = Math.abs(cb.hero.y - this.e.y) - 26; L.gates.forEach((js, i) => { if (Math.abs(this.y(js[1]) - this.e.y) < far) this.gates.push({ js, next: t + 520 + (1 - i) * this.beat / 2, mark: null, since: 0 }); });
      } return;
    }
    for (let n = this.thrust; n <= pairs; n += 2) {    // n: how many pairs from the end of it; two of them at a time
      const due = this.from + L.waits + n * this.each, j = pairs - n, js = j ? [j, j - 1] : [j]; if (t < due - L.lead) break; const M = this.bands[j] ??= this.band(js[0], js.at(-1));
      if (t >= due) { this.thrust = n + 2; this.strikes(M); continue; } M.fill = 1 - (due - t) / L.lead; this.does(js, t >= due - VG_PULLS ? 'thrusts' : 'levels');
    }
    const come = pairs - this.thrust - 4;              // (so far those behind Lio have got)
    for (const g of this.gates) {
      if (g.js[1] >= come && !g.mark) continue; if (g.mark && g.mark.landed !== null && t - g.since > 260) { g.mark = null; this.does(g.js, 'levels'); } if (!g.mark && t >= g.next - L.opens) g.mark = this.band(...g.js);
      if (g.mark && g.mark.landed === null) { g.mark.fill = 1 - (g.next - t) / L.opens; if (t >= g.next - VG_PULLS) this.does(g.js, 'thrusts'); if (t >= g.next) { g.since = t; g.next = t + this.beat; this.strikes(g.mark); } }
    }
    this.marks = [...this.bands, ...this.gates.map(g => g.mark)].filter(Boolean); if (t >= this.from + L.waits + pairs * this.each + 300) { for (const r of rows) r.goes(); this.ends(); }
  }
  strikes(M) { const h = cb.hero; M.fill = 1; M.landed = cb.g; vgHarms('lane', 'lane', 'dmg', (x, y) => M.holds(Math.round(x), Math.round(y)), h.x, h.y - this.way * 12); }
}
class VgWaves extends VgDrill {                        // How Many Waves? Row after row, from one end of the street to the other. In each there is a gap somewhere, and the two beside it have nobody; and he comes up out of the last
  constructor(e, most, x) { super(e, null); Object.assign(this, { most, came: 0, rows: [], gap: this.fits(Math.round((x - VG_WAVE.wall) / VG_BESIDE) + (Math.random() < 0.5 ? -5 : 3)) }); }          // (the first isn't far from Lio)
  fits(k) { return bdHeld(k, VG_WAVE.edge, VG_WAVE.places - VG_WAVE.gap - VG_WAVE.edge); }
  row() {                                              // either half of it comes down for itself
    const W = VG_WAVE, his = this.came === this.most - 1, line = (from, n, way) => Array.from({ length: n }, (_, i) => from + way * VG_BESIDE * i), last = W.wall + VG_BESIDE * (W.places - 1);
    const parts = his ? [[[104, 120, 136], line(88, 9, -1), line(152, 9, 1)].map((xs, i) => [new VgRank({ held: i === 0, toHim: i > 0, worth: 0.4 }), xs])]                                   // (from the middle outwards; the three in the middle will carry him)
      : [line(W.wall, this.gap, 1), line(last, W.places - this.gap - W.gap, -1)].map(xs => [[new VgRank({ toHim: false, worth: 0.3 }), xs]]);
    for (const ranks of parts) { for (const [r, xs] of ranks) for (const x of xs) r.joins(x, W.top, 2); this.rows.push({ ranks: ranks.map(q => q[0]), y: W.top, from: cb.g + 300, mark: null, goes: false, his }); }
    if (!his) this.gap = this.fits(this.gap + (3 + Math.floor(Math.random() * 3)) * (this.gap < 11 ? 1 : this.gap > 19 || Math.random() < 0.5 ? -1 : 1)); vgSays(120, W.top + 4, 'WE.'); this.came++;
  }
  update() {
    if (this.came < this.most && cb.g >= this.next) { this.next = cb.g + VG_WAVE.every; this.row(); }
    for (const w of [...this.rows]) { w.ranks = w.ranks.filter(r => r.stood()); if (!w.ranks.length || w.his && !['waves', 'comes', 'leads'].includes(vgAct(this.e)?.st)) this.rows.splice(this.rows.indexOf(w), 1); else this.marches(w); }
    this.marks = this.rows.map(w => w.mark).filter(Boolean); if (this.came >= this.most && !this.rows.length) this.ends();
  }
  men(w) { return w.ranks.flatMap(r => r.men).filter(m => !m.dead); }
  marches(w) {
    const t = cb.g, W = VG_WAVE, st = vgAct(this.e)?.st, n = w.y + W.step * W.paces <= W.last ? W.paces : 1, rests = (W.beat - W.goes) * W.paces; if (w.his && st === 'comes') { w.from = t; w.mark = null; return; }          // they wait for him
    const ms = t - w.from; if (!w.goes) {
      if (ms < 0) return; if (!w.mark || w.mark.landed !== null) { const xs = this.men(w).map(m => m.x), deep = W.step * n + (n > 1 ? 4 : 10), at = w.y + 2 + deep / 2; w.mark = vgRed(ssPath(Math.min(...xs) - 9, at, Math.max(...xs) + 9, at, deep)); }
      w.mark.fill = ms / rests; if (ms < rests) return; if (w.his && st === 'waves' && w.y >= W.rises) { w.ranks[0].goes(); vgComesUp(this.e, 120, w.y); return; }
      if (w.y >= (w.his ? W.leads : 284)) { for (const r of w.ranks) r.goes(); return; } w.goes = true; w.from = t; w.mark.fill = 1; w.mark.landed = t;
    } else {
      const k = Math.min(n, ms / W.goes), done = Math.min(n - 1, Math.floor(k)), at = w.y + W.step * (done + vgEased(k - done)); this.stand(w, at, true);
      vgHarms('wave', 'waves', 'dmg', (x, y) => y >= at - 3 && y <= at + (n > 1 ? 6 : 12) && this.men(w).some(m => m.there() && Math.abs(m.x - x) < 11), cb.hero.x, cb.hero.y - 12); if (k >= n) { w.y += W.step * n; w.goes = false; w.from = t; this.stand(w, w.y, false); }
    }
  }
  stand(w, at, going) { for (const m of this.men(w)) { m.y = at; m.going = going; if (m.part === 'stands') m.does('marches'); } if (w.his && vgAct(this.e)?.st === 'leads') { this.e.x = 120; this.e.y = at; } }
}

// ---- how it goes on
function vgStart(e, A) {
  const K = vgOf(), h = cb.hero, a = e.act = { kind: 'crowd', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true }; if (!K.on) { vgBegins(e, a); return; }
  if (!K.late && e.phase > 1) { K.late = true; K.turn = 0; } ssLooks(e); if (ssFar(h.x, h.y, e.x, e.y) < VG_CLOSE && cb.g - K.swept > VG_PATIENT) { vgSwings(e, a); return; }
  const turns = VG_TURNS[K.late ? 1 : 0], id = turns[K.turn++ % turns.length]; a.A = vgMove(id);
  if (id === 'wheel') vgGoes(e, a, VG_HUB, 'points'); else if (id === 'lane') vgGoes(e, a, [bdHeld(h.x, CB.L + 60, CB.R - 60), h.y > (VG_ENDS[0] + VG_ENDS[1]) / 2 ? VG_ENDS[0] : VG_ENDS[1]], 'invites'); else vgEnter(e, a, { ring: 'lifts', train: 'gathers', waves: 'sinks' }[id]);
}
function vgEnter(e, a, st) { a.st = st; a.g0 = cb.g; a.did = false; e.since = cb.g; e.outside = VG_BELOW.includes(st); e.away = st === 'waves'; }
function vgInto(e, st) {                               // whatever he was about to do
  const a = vgAct(e) ?? (e.act = { kind: 'crowd', A: vgMove('wheel'), g0: cb.g, hit: Infinity, x: e.x, y: e.y, struck: true }); a.end = Infinity; a.rest = undefined; vgEnter(e, a, st);
}
function vgRests(e, a, ms = BOSSES[e.boss].rest[vgOf().late ? 1 : 0]) { vgOf().mark = null; a.end = cb.g; a.rest = ms; }
function vgGoes(e, a, to, then) { const K = vgOf(); K.goal = to; K.then = then; if (ssFar(...to, e.x, e.y) > 6) vgEnter(e, a, 'walks'); else vgThere(e, a); }
function vgThere(e, a) { if (vgOf().then === 'invites' && Math.abs(cb.hero.y - e.y) < 84) vgSwings(e, a); else vgEnter(e, a, vgOf().then); }                        // (Lio has come along with him)
function vgSwings(e, a) { const K = vgOf(); a.A = vgMove('sweep'); K.swept = cb.g; K.rooms = 0; K.mark = vgRed(ssDisc(e.x, e.y, VG_ROOMS[0])); vgEnter(e, a, 'swings'); }
function vgSweeps(e, a) {                              // Make Room! And, before one has got one's breath back, more
  const K = vgOf(), M = K.mark; M.fill = 1; M.landed = cb.g; vgOnce('swirl', 200, 128, 100, 74, 5, 72, e.x, e.y + 1, e.view, true); vgShakes(4 + K.rooms, 200); if (K.rooms) vgSurge(e.x, e.y, 1 + K.rooms);
  vgHarms('sweep', 'sweep', 'dmg', (x, y) => M.holds(Math.round(x), Math.round(y)), e.x, e.y); K.swept = cb.g; if (++K.rooms < (K.late ? 3 : 2)) { const all = VG_OWN.sweeps[0] + VG_OWN.more[0]; K.mark = vgRed(ssDisc(e.x, e.y, VG_ROOMS[K.rooms])); K.mark.was = M; K.mark.from = cb.g; K.mark.all = all; }
}
function vgBegins(e, a) {                              // an empty street, and black water in its drain. (A street has no columns)
  const K = vgOf(); K.on = true; [e.x, e.y] = VG_HUB; e.aim = 90; ssTurned(e); PILLARS.length = 0; bdAdd({ crowd: 'air', ground: true, update: () => vgLives(e) }); vgEnter(e, a, 'waits');
}
function vgStepOn(e, step) {                           // one step of a move; at its end he rests (gbStep)
  const K = vgOf(), a = e.act, h = cb.hero, st = a.st, ms = cb.g - a.g0, all = VG_OWN[st][0], k = bdHeld(ms / all, 0, 1), over = ms >= all, next = s => vgEnter(e, a, s), idle = !K.drills.length && (!K.ranks.length || over);
  switch (st) {
    case 'waits': if (over) next('rises'); break;
    case 'rises': case 'comes':
      if (!a.did && k > 0.35) { a.did = true; vgShakes(3, 400); vgSplash(e.x, e.y + 6, true); } if (st === 'comes' && K.mark) if (K.mark.landed === null && k >= 0.8) { const M = K.mark; M.fill = 1; M.landed = cb.g; vgSurge(e.x, e.y, 0); vgShakes(5, 260); vgHarms('run', 'waves', 'him', (x, y) => M.holds(Math.round(x), Math.round(y)), e.x, e.y); } else K.mark.fill = k / 0.8;
      if (over) if (st === 'rises') { e.outside = false; vgRests(e, a, 300); } else { K.mark = null; next('leads'); } break;
    case 'walks': {
      if (K.then === 'invites') K.goal = [bdHeld(h.x, CB.L + 60, CB.R - 60), K.goal[1]]; const dx = K.goal[0] - e.x, dy = (K.goal[1] - e.y) / SS_FLAT, d = Math.hypot(dx, dy), go = Math.min(1, VG_WALKS * step / (d || 1));
      if (d > 3) e.aim = glDir(Math.atan2(dy, dx) * 180 / Math.PI) * 45; e.x += dx * go; e.y += dy * go * SS_FLAT; if (d < 3 || over) vgThere(e, a); break;
    }
    case 'points': if (!a.did) { a.did = true; vgLinesUp(e); } if (over) { ssTurned(e); next('halts'); } break;
    case 'halts': if (over) { next('wheels'); for (const d of K.drills) d.goes(); } break;
    case 'wheels': if (K.drills[0]) e.aim = glDir(K.drills[0].angle) * 45; else if (idle) vgRests(e, a); break;
    case 'gathers':
      ssLooks(e); if (!a.did) { a.did = true; new VgTrain(e, e.x - h.x, e.y - h.y, VG_FILES[K.late ? 1 : 0]); } vgPath(e, h, k < 0.7); K.mark.fill = k;
      if (over) { K.mark.landed = cb.g; K.heading = vgWay(h.x - e.x, h.y - e.y); next('runs'); for (const d of K.drills) d.runs = true; vgSays(e.x, e.y - 70, 'WE.'); } break;
    case 'runs': vgRuns(e, ms, step); if (over) vgHalts(e, a); break;
    case 'stops': if (!K.ranks.length || over) vgRests(e, a); break;
    case 'lifts': ssLooks(e); if (over) { next('closes'); new VgRing(e, h.x, h.y, VG_BEATS[K.late ? 1 : 0]); } break;
    case 'closes': ssLooks(e); if (idle) vgRests(e, a); break;
    case 'invites': ssLooks(e); if (!a.did) { a.did = true; new VgLane(e, K.late ? 1 : 0); } else if (idle) if (ssFar(h.x, h.y, e.x, e.y) < VG_CLOSE) vgSwings(e, a); else vgRests(e, a); break;           // (too late)
    case 'swings': if (k < 0.6) ssLooks(e); K.mark.fill = k; if (over) { ssTurned(e); next('sweeps'); } break;
    case 'sweeps': case 'more':
      if (st === 'sweeps' && !a.did && ms >= VG_STEP) { a.did = true; vgSweeps(e, a); } if (K.mark?.all) K.mark.fill = (cb.g - K.mark.from) / K.mark.all;
      if (over) if (st === 'more') { ssLooks(e); ssTurned(e); next('sweeps'); } else if (K.mark?.landed === null) next('more'); else vgRests(e, a); break;
    case 'sinks': if (!a.did) { a.did = true; vgSplash(e.x, e.y + 6, true); } if (over) { next('waves'); K.times++; new VgWaves(e, 3 + K.times, h.x); } break;
    case 'waves': if (!K.drills.length && !K.ranks.length) vgComesUp(e, ...VG_HUB); break;                                  // all of them are down: he has to come alone
    case 'leads': vgHarms('run', 'waves', 'him', (x, y) => ssFar(x, y, e.x, e.y) < 32, e.x, e.y); if (!K.drills.length) vgRests(e, a); break;
    case 'topples': if (!a.did && ms >= VG_STEP * 4) { a.did = true; vgShakes(5, 320); vgSplash(e.x, e.y + 5, true); vgSurge(e.x, e.y, 0); ssShards(e.x, e.y, 14, 16, 8, VG_PIC.shard, [...VG_BRONZE, ...VG_IRON], 14); } if (over) next('dazed'); break;
    case 'dazed': if (!a.did && ms >= 420) { a.did = true; vgSays(e.x, e.y - 44, '..I?', 1); } if (over) next('again'); break;
    case 'again': if (!a.did) { a.did = true; vgSplash(e.x, e.y + 6, true); } if (over) vgRests(e, a, 160); break;
  }
}
function vgPose(e, a, t = cb.g) {                      // which of his drawings is up: [action, drawing]
  const [all, act, seen] = VG_OWN[a.st], ms = Math.max(0, t - a.g0), about = Math.floor((t - (a.about ?? -1e9)) / VG_STEP); if (a.st === 'wheels' && about >= 0 && about < 4) return ['point', about]; if (!seen) { const [, n, d] = BOSSES[e.boss].anims[act]; return [act, Math.floor(ms / d) % n]; } return [act, seen[Math.min(seen.length - 1, Math.floor(ms / all * seen.length))]];
}
function vgLives(e) {                                  // whatever he does: what they do; who falls; and the six windows shut, one after another, until half of it is over
  const K = vgOf(); for (const d of [...K.drills]) if (!d.over) d.update(); K.drills = K.drills.filter(d => !d.over); for (const r of [...K.ranks]) if (!r.over) r.update(); K.ranks = K.ranks.filter(r => !r.over);
  vgShuts(e.dead ? 0 : bdHeld(Math.ceil((e.hp / e.max - 0.5) * 12), 0, 6)); if (!K.rang) return; const [x, y, at] = K.rang; K.rang = null; if (K.tripped >= at) return;            // (one blow meets several of them; if one has nobody, that is what counts)
  vgSpark(x, y); if (at - K.rangAt > 900) { vgSays(x, y - 22, 'CLANG', 2); cbLog('CLANG!           somebody stands beside him'); } K.rangAt = at;
}
function vgRings(x, y) { const K = vgOf(); if (!K.rang && cb.g - K.rangAt >= 90) K.rang = [x, y, cb.g]; }                    // somebody else's shield is over that one
const vgLit = K => K.shut.filter(q => q === null).length;
function vgShuts(left) { const K = vgOf(); for (const k of VG_ORDER) { if (vgLit(K) <= left) return; K.shut[k] ??= cb.g; } }
function vgLinesUp(e) {                                // far enough from Lio that he sees what it is
  const K = vgOf(), h = cb.hero, half = K.late ? 1 : 0, n = VG_LINES[half], way = Math.random() < 0.5 ? -1 : 1, from = Math.round((vgWay(h.x - e.x, h.y - e.y) - way * 252 / n) / VG_TURN) * VG_TURN; e.aim = glDir(from) * 45;
  const about = [8 + Math.floor(Math.random() * 3), 3 + Math.floor(Math.random() * 3)]; for (let i = 0; i < n; i++) new VgWheel(e, from + 360 / n * i, way, VG_STANDS[half], about);          // (so many steps are left when they turn about)
}
function vgPath(e, h, aims) {                          // where he will run: dotted, as long as he only looks
  const K = vgOf(), at = [e.x, e.y, h.x, h.y].map(Math.round), M = K.mark; if (M?.line && M.aims === aims && at.every((v, i) => v === M.line[i])) return;
  K.mark = Object.assign(aims ? { holds: () => false, landed: null, draw: ctx => { const [x0, y0, x1, y1] = at, n = Math.hypot(x1 - x0, y1 - y0); ctx.fillStyle = VG_RED; for (let i = 0; i < n; i++) if (i % 6 < 3) ctx.fillRect(Math.round(x0 + (x1 - x0) * i / n), Math.round(y0 + (y1 - y0) * i / n), 1, 1); } } : vgRed(ssPath(...at, VG_BROAD)), { aims, line: at });
}
function vgRuns(e, ms, step) {
  const K = vgOf(), h = cb.hero, [gx, gy] = cb.g >= K.past ? [h.x, h.y] : [VG_HUB[0], VG_HUB[1] + 40]; K.heading += bdHeld(angDiff(vgWay(gx - e.x, gy - e.y), K.heading), -VG_BENDS * step, VG_BENDS * step);
  const [ux, uy] = ssToward(K.heading), v = VG_RUNS * Math.min(1, 0.3 + ms / 350) * step; e.x = bdHeld(e.x + ux * v, VG_ROOM[0], VG_ROOM[2]); e.y = bdHeld(e.y + uy * v, VG_ROOM[1], VG_ROOM[3]); e.aim = glDir(K.heading) * 45;
  if (vgHarms('run', 'train', 'dmg', (x, y) => [0, 24].some(q => ssFar(x, y, e.x + ux * q, e.y + uy * q) < 30), e.x, e.y) === 'hurt') K.past = cb.g + VG_PASSES;
  const beat = Math.floor(ms / 150); if (beat !== e.act.beat) { e.act.beat = beat; const s = beat % 2 ? 1 : -1; vgSplash(e.x - uy * 24 * s, e.y + ux * 24 * SS_FLAT * s); }          // (through the black water)
}
function vgHalts(e, a) { const K = vgOf(); for (const d of K.drills) d.ends(); for (const r of K.ranks) if (r.stood()) r.goes(); vgEnter(e, a, 'stops'); }

// ---- down
function vgRunsInto(e) { if (vgAct(e)?.st !== 'runs') return; vgSays(e.x, e.y - 78, 'CLANG', 2); cbLog('CLANG!           he has run into his own file'); vgTopples(e); }
function vgTripped() {                                 // somebody has nobody any more. (If they were running after him, he looks round)
  const K = vgOf(), e = vgIt(); K.tripped = cb.g; if (e && !e.dead && vgAct(e)?.st === 'runs') { for (const d of K.drills) d.ends(); vgEnter(e, e.act, 'stops'); }
}
function vgFallsWith(r) {                              // the first of them has fallen against those who carry him
  const K = vgOf(), e = vgIt(), st = vgAct(e)?.st; if (!e || e.dead) return; if (st === 'waves') { for (const q of K.ranks) if (q !== r && (q.held || q.toHim)) q.givesWay(); return; }          // (they don't carry him yet)
  if (!VG_BELOW.includes(st) && !VG_SOFT[st]) vgTopples(e);
}
function vgTopples(e) {
  const K = vgOf(); K.mark = null; for (const d of K.drills) d.ends(); for (const r of K.ranks) r.givesWay(); vgInto(e, 'topples'); cbLog('  And he with them. He was only as tall as they carried him: strike'); vgLoses('falls', e.x, e.y - 20);
}
function vgComesUp(e, x, y) { e.x = x; e.y = y; e.aim = 90; ssTurned(e); vgInto(e, 'comes'); vgOf().mark = vgRed(ssDisc(x, y, VG_UP)); }

// ---- small things
const vgOnce = (name, w, h, ax, ay, n, ms, x, y, row = 0, over = false) => { const o = ssOnce(name, w, h, ax, ay, n, row, ms, x, y, false, VG_PIC[name]); if (over) { o.over = true; o.sortY = null; } return o; };
const vgSplash = (x, y, big = false) => big ? vgOnce('crash', 112, 96, 56, 70, 6, VG_STEP, x, y) : vgOnce('splash', 56, 48, 28, 36, 6, 66, x, y);
const vgSurge = (x, y, k) => vgOnce('surge', 400, 228, 200, 130, 6, 62, x, y + 1, k);                                     // the black water runs out, so far (VG_SURGES)
const vgBand = (x, y, r0, r1) => avMark([x - r1, y - r1 * SS_FLAT, x + r1, y + r1 * SS_FLAT], (px, py) => { const d = ssFar(x, y, px, py); return d >= r0 && d <= r1; }, (px, py, k) => ssFar(x, y, px, py) <= r0 + (r1 - r0) * k);
const vgSpark = (x, y, gold = 0) => vgOnce('spark', 28, 28, 14, 14, 4, 50, x, y, gold, true), vgGlint = (x, y) => vgOnce('glint', 16, 16, 8, 8, 5, 66, x, y, 0, true);
const vgSays = (x, y, text, who = 0) => ssSays(x, y, text, VG_PIC.word, VG_LETTERS, who);                                  // who: the crowd, their captain, or iron

// ---- drawing
function vgFloor(ctx) {                                // over the floor, under everyone: the street, and black water in its gutters; the windows, and their light on the stones; the water that they stand in; and what is red
  const K = cb.crowd; if (!K?.on) return; const t = cb.g, shut = k => K.shut[k] === null ? 0 : 1 + Math.min(3, Math.floor((t - K.shut[k]) / 110)), i = Math.floor(t / 160) % 6; cbPic(ctx, VG_PIC.street, i % 2, i >> 1); if (K.dawn !== null) vgDawn(ctx, (t - K.dawn) / VG_MORNING);
  VG_AT.forEach(([x], k) => { const f = shut(k); if (f < 3) blit(ctx, VG_PIC.pool, f * 72, k * 64, 72, 64, x - 36, 37); });
  VG_AT.forEach(([x, y], k) => { const f = shut(k); blit(ctx, VG_PIC.window, (f ? Math.min(4, f + 1) : (Math.floor(t / 90) + k * 37) % 23 < 2 ? 1 : 0) * 24, k * 26, 24, 26, x - 12, y - 13); });
  for (const m of vgMen()) m.floor(ctx); for (const M of [K.mark, ...K.drills.flatMap(d => d.marks)]) M?.draw(ctx);
}
function vgDawn(ctx, k) {                              // the sun comes over the roofs, and its light goes down the street; its edge lies aslant, as the roofs do
  const y = bdHeld(k, 0, 1) * (400 + VG_SLANT); if (k >= 1) { cbPic(ctx, VG_PIC.dawn); return; }
  for (let i = 0; i < VG_SLANT; i++) { const x = i * 800 / VG_SLANT, w = 800 / VG_SLANT, down = Math.min(400, Math.round(y - VG_SLANT + 1 + i)); if (down > 0) blit(ctx, VG_PIC.dawn, x, 0, w, down, x - 280, -48); }
}

// ---- his end: the armour is empty, and they go down, one after another. He has won; and the windows stay shut
function vgEnd(e) {
  const K = cb.crowd; if (!K || !BOSSES[e.boss].crowd) return; const B = BOSSES[e.boss]; K.mark = null; e.away = e.outside = false; for (const d of K.drills) d.ends(); for (const r of K.ranks) r.givesWay(); vgShuts(0);
  cbAt(cb.g + 150 + B.anims.death[1] * B.anims.death[2] + CB_LIES + B.reveal * B.anims.dissolve[2] + 900, () => { if (cb.crowd === K) K.dawn = cb.g; });
}

// ---- the demo's Lio: at the one who has nobody beside him, from where it isn't red; and through the Gauntlet to its end
function vgBot(h) {
  const K = cb.crowd, e = K && vgIt(); if (!K?.on || !e || e.dead) return false; const st = vgAct(e)?.st, melee = cbMelee(), men = vgMen().filter(m => m.there()), may = () => cb.steps > 0 && cb.g - cb.lastStep > 400;
  const to = (x, y) => { cb.move = Math.hypot(x - h.x, y - h.y) < 3 ? [0, 0] : bdUnit(x - h.x, y - h.y); return true; }, still = () => to(h.x, h.y), tap = o => { h.aim = angTo(h, o); h.face = dirOf8(h.aim); if (cb.g >= cb.botNext) { cb.botNext = cb.g + 230; cbTap(); } return still(); };
  if (st !== K.sees) { if (['points', 'gathers', 'lifts', 'sinks', 'walks'].includes(st)) K.knows = Math.random() < 0.85; K.sees = st; }
  const marks = [K.mark, ...K.drills.flatMap(d => d.marks)].filter(m => m && m.landed === null), red = marks.map(m => m.holds), waves = K.drills.find(d => d instanceof VgWaves);
  if (st === 'runs') { const [ux, uy] = ssToward(K.heading); red.push((x, y) => [0, 18, 36, 54, 72].some(q => ssFar(x, y, e.x + ux * q, e.y + uy * q) < 37) || men.some(m => ssFar(x, y, m.x, m.y) < 20)); }
  if (waves) red.push((x, y) => men.some(m => Math.abs(m.x - x) < 14 && y > m.y - 5 && y < m.y + 34) || st === 'leads' && ssFar(x, y, e.x, e.y + 8) < 52);
  const near = (x, y) => [[0, 0], [5, 0], [-5, 0], [0, 4], [0, -4]].some(([dx, dy]) => red.some(is => is(Math.round(x + dx), Math.round(y + dy)))), shut = (x, y) => blocked(x, y, 5);
  const gold = K.knows ? men.filter(m => m.bare).sort((p, q) => apart(p, h) - apart(q, h))[0] : null, late = marks.some(m => m.fill > 0.75 && m.holds(Math.round(h.x), Math.round(h.y)));
  if (gold && !late && (melee ? apart(gold, h) < 27 : apart(gold, h) < 100 && gold.aims())) return tap(gold);
  if (late && may() && !(st === 'invites' && h.y !== e.y)) { let best = null, least = 1e9; for (let i = 0; i < 16; i++) { const [ux, uy] = uv(i * 22.5), x = h.x + ux * 44, y = h.y + uy * 44, q = (near(x, y) ? 100 : 0) + (shut(x, y) ? 200 : 0) + Math.hypot(x - 120, y - 180) * 0.1; if (q < least) { least = q; best = [ux, uy]; } } cb.move = best; cbStep(); return true; }
  if (st === 'invites' && K.drills.length) {           // to the end of it, and there he stands
    const d = K.drills[0], y = e.y - d.way * 34; if (d.ready?.() && ssFar(h.x, h.y, e.x, e.y) < VG_OPEN - 16) return tap(e); if (K.knows || !d.ready?.()) return Math.abs(h.x - e.x) > 9 ? to(e.x, y) : !near(h.x, h.y) && near(h.x, h.y + d.way * 13) ? still() : to(h.x, y);          // (it waits till that gate has shut)
  }
  if (waves && gold && melee && !late) { const R = gold.rank, by = R.men.find(m => m !== gold && m.there()), x = bdHeld(gold.x + (by && by.x > gold.x ? -19 : 19), CB.L + 15, CB.R - 15), y = gold.y + 4; return to(x, Math.abs(h.x - x) > 9 && h.y < y + 24 && h.y > y - 12 ? h.y + 6 : y); }          // to its side: there no spear is
  if (near(h.x, h.y)) {                                // the nearest place that is not red
    let best = null, least = 1e9; for (let i = 0; i < 24; i++) for (const r of [10, 18, 28, 40, 54, 70]) { const [ux, uy] = uv(i * 15), x = h.x + ux * r, y = h.y + uy * r, q = r + (gold ? Math.hypot(gold.x - x, gold.y - y) * 0.15 : 0); if (q < least && !shut(x, y) && !near(x, y)) { least = q; best = [x, y]; } }
    if (best) return to(...best); if (!waves) return still();
  }
  if (gold) {                                          // to where one can get at him (and he who shoots shoots at the captain meanwhile)
    if (!melee && !e.away && !e.outside && cb.g >= cb.botNext) { cb.botNext = cb.g + 330; h.aim = angTo(h, e); h.face = dirOf8(h.aim); cbTap(); }
    const r = melee ? 20 : 62; let best = null, least = 1e9; for (let i = 0; i < 16; i++) { const [ux, uy] = uv(i * 22.5), x = gold.x + ux * r, y = gold.y + uy * r, q = Math.hypot(x - h.x, y - h.y); if (q < least && !shut(x, y) && !near(x, y)) { least = q; best = [x, y]; } }
    if (best) { const [ux, uy] = bdUnit(best[0] - h.x, best[1] - h.y); return least > 12 && near(h.x + ux * 12, h.y + uy * 12) && st !== 'runs' ? still() : to(...best); }
  }
  if (waves) return to(VG_WAVE.wall + VG_BESIDE * (waves.gap + 0.5), bdHeld(h.y, 170, 250)); if (e.outside || e.away) return still();
  const q = vgOn(e, h.x, h.y), [ux, uy] = bdUnit(q.x - h.x, q.y - h.y); if (melee && Math.hypot(q.x - h.x, q.y - h.y) > 16 && near(h.x + ux * 14, h.y + uy * 14)) return still(); return false;
}
