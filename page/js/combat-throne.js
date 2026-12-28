// Keeper of the Light preview page: the moves of the Hollow Keeper, for the last time (Chapter 27). He sits on the black throne under a black sun, and an army of six peoples stands round his hall. He would carry all of it
// alone, and send everybody home; Lio has brought everyone, and they run behind him, one after the other: with his blows theirs come too. His six moves: Go Home: stroke after stroke, and off his blade fly black crescents, to the
// very edge. Stay Behind Me: his sword flies through the whole hall, from edge to edge, and he comes after it with his bare fists. At three quarters he tears the throne out and throws it, and it is dark. Enough Light: the lantern on
// its long chain, round and round him, further out with every turn, and down it comes. It's Late: black suns stream out of him, hang there, and are all called home. At two fifths his armour bursts. No More Mornings: he is gone,
// and stroke upon stroke lies in the air; he sheathes his sword, and all of them burst. I'll Carry It: he brings the black sun down, and it bounds after Lio. The last blow ends it.
// The same moves as in the game, with its measures (last_keeper.gd, throne.gd; pictures: art/src/handdrawn/aldric/things.py). Lio walks here at 64 px a second, there at 76: so whatever he has to walk out of takes its time here,
// and what comes after him is slower, by as much. What it shares with other fights is in combat-bedtime.js, combat-caravan.js, combat-troll.js, combat-scorpion.js, combat-knight.js, combat-vanguard.js, combat-thornwall.js,
// combat-doubt.js, combat-herald.js, combat-council.js and combat-bargain.js. Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const HT_SHAPES = ['gohome', 'staybehindme', 'enoughlight', 'itslate', 'nomoremornings', 'illcarryit'];
const HT_PIC = Object.fromEntries(['ground', 'sun', 'throne', 'thrown', 'shard', 'sword', 'lantern', 'halfsun', 'crescent', 'arc', 'eclipse', 'blacksun', 'frost', 'blast', 'quake', 'end'].map(k => [k, `enemies/hollow-keeper-${k}.png`]));
const HT_FLAT = 0.62, HT_TOP = 100, HT_SEAT = [120, 76], HT_SKY = [120, 28], HT_DOWN = [120, 124], HT_MID = [120, 192], HT_ROOM = [CB.L + 22, 112, CB.R - 22, 290];                         // the ground lies so flat; the hall's upper edge; where the throne stands, the sun, and he when he has come down; where his feet go
const HT_HOMES = [[-64, 236], [-26, 270], [40, 292], [200, 292], [266, 270], [304, 236]], HT_FAR = [[-110, 140], [350, 140], [-118, 276], [358, 276], [30, 150], [212, 292]];                         // the six: as they come in, and where the dark throws them
// what he does: ms in each third of the fight, the action, and which of its drawings are up over that time (null: it loops, or has a way of its own: htPose)
const HT_OWN = {
  sits: [[2760], 'idle', null], comes: [[1150], 'walk', null], runs: [[1200, 1150, 900], 'run', null],
  cut_up: [[620, 582, 522], 'cut_windup', [0, 1, 1]], cut: [[332], 'cut', [0, 1, 2, 3]], back_up: [[420, 356, 320], 'back_windup', [0]], back: [[332], 'back', [0, 1, 2, 3]],
  fall_up: [[570, 546, 500], 'fall_windup', [0, 1, 1]], fall: [[332], 'fall', [0, 1, 2, 3]], dawn_up: [[660, 582, 510], 'dawn_windup', [0, 1, 2, 2]], dawn: [[498], 'dawn', [0, 1, 2, 3, 4, 5]], stands: [[620, 520, 420], 'idle', null],
  throw_up: [[900], 'throw_windup', [0, 1, 2, 2]], throw: [[332], 'throw', [0, 1, 2, 3]], stalks: [[900], 'e_walk', null], punch_up: [[914], 'punch_windup', [0, 1, 1]], punch: [[332], 'punch', [0, 1, 2, 3]], waits: [[60000], 'catch', [0]], catches: [[334], 'catch', [0, 1]],
  climbs: [[1500], 'run', null], tears: [[668], 'tear', [0, 1, 2, 2]], heaves: [[620], 'heave', [0, 1, 2, 2]], hurls: [[332], 'hurl', [0, 1, 2, 3]], watches: [[760], 'hurl', [3]], draws: [[250], 'catch', [0, 1, 1]],
  centres: [[1200], 'run', null], whirl_up: [[620], 'whirl_windup', [0, 1, 2, 2]], whirls: [[60000], 'whirl', null], swings: [[974], 'whirl', null], slams: [[332], 'slam', [0, 1, 2, 2]], tugs: [[620], 'slam', [2, 2, 2, 3]],
  lights_up: [[620], 'lights_windup', [0, 1, 2]], lights: [[60000], 'lights', null], pulls: [[60000], 'home', null], bursts: [[640], 'lights', null],
  breaks: [[668], 'break', [0, 1, 2, 3]], bares: [[1100], 'idle', null],
  net_up: [[501, 501, 501], 'net_windup', [0, 1, 2]], gone: [[60000], 'net', null], sheathes: [[752], 'sheath', [0, 1, 2, 2, 3]], sheathed: [[700], 'sheath', [3]], unsheathes: [[166], 'back_windup', [0]],
  call_up: [[501], 'call_windup', [0, 1, 2]], calls: [[60000], 'call', null], brings: [[332], 'bring', [0, 1, 2, 3]], carried: [[450], 'bring', [3]], takes: [[166], 'cut_windup', [0]], ends: [[60000], 'reel', null],
};
const HT_TURNS = [['home', 'behind'], ['enough', 'home', 'late', 'home'], ['mornings', 'home', 'carry', 'home']], HT_CHAINS = [['cut', 'back', 'dawn'], ['cut', 'back', 'fall', 'dawn'], ['cut', 'back', 'fall', 'cut', 'dawn']], HT_LEAST = [0.75, 0.4, 0];
const HT_HARM = { cut: 28, back: 28, fall: 34, dawn: 34, crescent: 25, sword: 28, fist: 30, throne: 45, shard: 23, lantern: 28, slam: 38, light: 20, burst: 34, breaks: 25, gash: 32, sun: 36, spark: 20 };
const HT_BLOWS = { cut: [60, 0], back: [60, 0], fall: [84, 0], dawn: [90, 0], crescent: [42, 0], sword: [54, 0], fist: [60, 0], throne: [102, 0], shard: [24, 0], lantern: [48, 0], slam: [84, 0], light: [15, 0], burst: [78, 0], breaks: [48, 0], gash: [30, 0], sun: [90, 0], spark: [24, 0] };                         // how far it throws Lio
const HT_WHAT = { cut: 'His sword', back: 'His sword, back', fall: 'His sword, from above', dawn: 'His whole stroke', crescent: 'A black crescent', sword: 'His sword, spinning', fist: 'His cold fist', throne: 'The throne', shard: 'A piece of the throne', lantern: 'The black lantern', slam: 'The lantern, from above', light: 'A black sun', burst: 'All his suns at once', breaks: 'A piece of his armour', gash: 'A stroke nobody saw', sun: 'THE BLACK SUN', spark: 'A spark of the black sun' };
const HT_NAMES = { home: 'GO HOME.', behind: 'STAY BEHIND ME.', enough: 'ENOUGH LIGHT.', late: "IT'S LATE.", mornings: 'NO MORE MORNINGS.', carry: "I'LL CARRY IT." };
const HT_BLOW = 83, HT_AIMS = 0.28, HT_NEAR = 52, HT_AFAR = 74, HT_PACE = { walk: 0.066, run: 0.172 }, HT_STRIDE = { walk: 6.5, run: 17 }, HT_LOSES = 128;             // ms: there a stroke comes down; so much of the time that it is red it still follows Lio; px: so close he runs, and from there on; px a ms; px in one drawing; px: further off than that he goes after him in the middle of it all
const HT_BLADE = { cut: [84, 80, 10, [0]], back: [84, 80, 10, [0]], dawn: [92, 90, 8, [-28, 0, 28]] }, HT_FALL = [92, 40];                         // so far it reaches, degrees to either side, a step into it, and which ways crescents fly; round there, so far before him
const HT_WIDE = 38, HT_FLIES = 0.4;                                                                                                              // a crescent: px to either side; px a ms
const HT_SPINS = { half: 44, waits: 690, gap: 1627, legs: 6, pace: 0.56, apart: 297 }, HT_FIST = [78, 30];                                                              // his sword: px to either side; ms at the edge, and red; and longer if it would be back too soon: so long from one time past Lio to the next; so many times through the hall; px a ms; ms: so long after his fist it comes, or longer. The fist: px round, so far before him
const HT_THROWN = { r: 92, ms: 640, high: 104, bits: 14 }, HT_SPIRAL = { from: 15, grows: 70, half: 22, turn: 1060, turns: 3.4, shows: 900, burns: 480, apart: 19 }, HT_SLAM = 100;                      // the lantern: px; so much further out with each turn; to either side; ms once round; so many turns; ms: so long before it one sees where; so long it burns; px from one black sun to the next
const HT_LATE = { arms: 6, beats: 10, each: 200, turn: 13, swirl: 0.014, pace: 0.055, flies: 3300, hangs: 620, home: 0.205, r: 11, burst: 100, opens: 62, wakes: 160 };                  // so many at once, so often, ms, degrees further each time; and degrees a ms: so all of them turn round him; px a ms; ms till they hang, and so long; px a ms home; px round each; px: and all of them together; px: round his lantern, as the first of them burst out of it; ms: so old a sun has to be before it strikes
const HT_NET = { many: [12, 14], each: 62, half: 24, free: 23 }, HT_SUN = { r: 84, hops: 6, ms: [1164, 1104, 1057, 1010, 974, 1104], high: 118, bits: 6 };       // strokes; ms from one to the next; px to either side; px: so much is free somewhere. The black sun: px; times; ms; px; so many sparks
const HT_LINE = { first: 34, each: 23, pace: 0.16, near: 34 }, HT_SHARE = 0.004, HT_HELPS = [760, 2300], HT_LIGHT = [54, 11];                         // px behind him, and behind one another; px a ms; px: so near he has to come to whom he has lost. So much of him each of their lights takes; ms between two, and till the same one again; px of light round Lio, and so much more with each of them
const HT_ROUND = [[-66, 12], [-47, 39], [-9, 55], [43, 55], [81, 39], [100, 12]];          // and then they stand round the two of them
const HT_ENDS_SO = { sun: 900, hand: 1500, warm: 2350, mae: 4300, light: 6100, over: 8000 };                                                       // ms, at the end

const htOf = () => cb.throne ??= { on: false, phase: 0, id: '', turn: 0, n: 0, chain: [], times: 0, mark: null, marks: [], hit: 0, told: {}, state: 0, was: 0, turned: -1e9, sky: [0, 0], seat: ['sits', 0], from: [0, 0], goal: [0, 0], way: [0, 1], then: '', walked: 0, clock: 0,
  mates: [], slots: [], help: 0, light: 0, line: [], sword: null, lamp: null, spiral: null, lights: null, net: null, black: null, held: null, free: null, lio: null, round: null, before: 0, bot: {}, up: '', word: '' };
const htIt = () => cb.enemies.find(o => o.boss && BOSSES[o.boss].throne);
const htAct = e => e?.act?.kind === 'throne' ? e.act : null;
const htMove = id => gbAbility(BOSSES[htIt().boss], id);
const htFor = (st, p = htOf().phase) => { const all = HT_OWN[st][0]; return all[Math.min(p, all.length - 1)]; };                          // ms: so long that takes him now
const htFirst = what => { const T = htOf().told, first = !T[what]; T[what] = true; return first; };
const htLeast = e => Math.max(1, Math.round(e.max * HT_LEAST[htOf().phase]));
const htSheets = () => [...Object.values(HT_PIC), ...SL_FRIENDS, HV_PIC.spark, LD_PIC.word, TW_PIC.dust];                                    // what has to be here before they begin (cbBoss)
const htDeg = ([ux, uy]) => Math.atan2(uy, ux) * 180 / Math.PI;
const htSees = (e, x = cb.hero.x, y = cb.hero.y) => { e.aim = bkSees(e, x, y); };
const htKept = (x, y) => avKept(HT_ROOM, x, y).map(Math.round);
const htState = n => { const K = htOf(); if (K.state === n) return; K.was = K.state; K.state = n; K.turned = cb.g; }, htSky = row => { htOf().sky = [row, cb.g]; };
const htEdge = (x, y, [ux, uy], m = 14) => { const more = (14 - m) * HT_FLAT; let far = 9999; if (ux > 0.001) far = Math.min(far, (CB.R - m - x) / ux); if (ux < -0.001) far = Math.min(far, (CB.L + m - x) / ux); if (uy > 0.001) far = Math.min(far, (298 + more - y) / uy / HT_FLAT); if (uy < -0.001) far = Math.min(far, (HT_TOP + 12 - more - y) / uy / HT_FLAT); return Math.max(0, far); };          // px over the ground: so far it is that way to the hall's edge, less so much; or, below nothing, so much beyond it
function htSays({ x, y }, text, holds = 760) { const low = y - 122 < 54; ldSays(low ? x + (x <= 120 ? 104 : -104) : x, low ? Math.max(110, y - 30) : y - 122, text, holds, false, true); }          // over him; or beside him, where the sun would be behind it

// ---- blows
function htHarms(move, inside, x, y) {                 // x, y: where from
  const K = htOf(), e = htIt(), h = cb.hero; if (cb.g < K.hit || h.held || ssAloft(h) || !e || e.dead || e.scripted) return false;
  const got = ssHarms(move, HT_WHAT[move], HT_HARM[move], inside, x, y, e, HT_BLOWS); if (got) K.hit = cb.g + (got === 'hurt' ? 600 : 160); return got;
}
function htScatters(inside, x, y) { for (const m of htOf().mates) if (['runs', 'gives'].includes(m.st) && inside(Math.round(m.x), Math.round(m.y))) m.flies(x, y); }                         // whoever of them stands in it is thrown back as well
function htHad(e, blow) { if (e.scripted) return; e.hp = Math.max(e.hp, htLeast(e)); if (blow) htHelps(e); }                  // after a blow (or after anything else that takes HP from him). Each part of his strength holds till he has changed
function htLoses(e, part) { const much = Math.min(Math.round(e.max * part), e.hp - htLeast(e)); if (much <= 0) return; e.hp -= much; cb.nums.push({ v: much, x: e.x + Math.random() * 24 - 12, y: Math.max(26, e.y - 88), g0: cb.g, el: 'gold', big: true }); }
function htHelps(e) {                                  // Lio has struck him: whoever of them is behind Lio sends his light after it. And at last Lio's own strokes throw light
  const K = htOf(), t = cb.g; if (e.dead || e.away || e.outside) return; if (K.phase === 2) new HtArc(cb.hero, e);
  if (t < K.help) return; const who = K.mates.find(m => m.st === 'runs' && t >= m.rests); if (!who) return; K.help = t + HT_HELPS[0]; who.gives(e);
}

// ---- what is red
function htStroke(x, y, deg, what) {                   // as far as his blade reaches; and the ways of what flies off it, to the very edge
  const [r, half, , lanes] = HT_BLADE[what], [ux, uy] = uv(deg), least = Math.cos(half * Math.PI / 180), ways = lanes.map(d => uv(deg + d)), xs = [x - 9, x + 9], ys = [y - 6, y + 6]; let L = 0;
  for (let i = -8; i <= 8; i++) { const [cx, cy] = uv(deg + half * i / 8); xs.push(x + cx * r); ys.push(y + cy * r * HT_FLAT); }
  for (const [wx, wy] of ways) { const far = htEdge(x, y, [wx, wy], -40) + 40; L = Math.max(L, far); for (const s of [-1, 1]) { xs.push(x + wx * far - wy * HT_WIDE * s); ys.push(y + (wy * far + wx * HT_WIDE * s) * HT_FLAT); } }
  const fan = (px, py) => { const dx = px - x, dy = (py - y) / HT_FLAT, d = Math.sqrt(dx * dx + dy * dy); return d <= r && (d <= 9 || dx * ux + dy * uy >= least * d); };
  const lane = (px, py) => { const dx = px - x, dy = (py - y) / HT_FLAT; for (const [wx, wy] of ways) { if (dx * wx + dy * wy > 0) { const off = dx * wy - dy * wx; if (off <= HT_WIDE && off >= -HT_WIDE) return true; } } return false; };
  return Object.assign(avMark([Math.min(...xs) - 1, Math.max(HT_TOP + 3, Math.min(...ys) - 1), Math.max(...xs) + 1, Math.max(...ys) + 1], (px, py) => fan(px, py) || lane(px, py), (px, py, k) => lcFar(x, y, px, py) <= r * k + Math.max(0, k - 0.5) * 2 * L), { fan });
}
const htDisc = (x, y, r) => { [x, y] = [Math.round(x), Math.round(y)]; return Object.assign(avMark([x - r, Math.max(HT_TOP + 3, y - Math.floor(r * HT_FLAT)), x + r, y + Math.floor(r * HT_FLAT)], (px, py) => lcFar(x, y, px, py) <= r, (px, py, k) => lcFar(x, y, px, py) <= r * k), { at: [x, y], r }); };
function htLane(x, y, way, long, half, round = false) {          // from there on so far, and so far to either side. (round: and all round there as well)
  const [ux, uy] = way, back = round ? -half : 0, xs = [], ys = []; for (const s of [-1, 1]) for (const d of [back, long]) { xs.push(x + ux * d - uy * half * s); ys.push(y + (uy * d + ux * half * s) * HT_FLAT); }
  return avMark([Math.min(...xs) - 1, Math.max(HT_TOP + 3, Math.min(...ys) - 1), Math.max(...xs) + 1, Math.max(...ys) + 1], (px, py) => { const dx = px - x, dy = (py - y) / HT_FLAT, on = dx * ux + dy * uy, off = dx * uy - dy * ux; return on >= back && on <= long && off <= half && off >= -half && (on >= 0 || on * on + off * off <= half * half); }, (px, py, k) => (px - x) * ux + (py - y) / HT_FLAT * uy <= long * k);
}
function htLands(move, M, x, y, more = 3, inside = M.holds) { M.fill = 1; M.landed = cb.g; htOf().marks.push(M); vgShakes(more, 160 + 40 * more); const in_ = (px, py) => inside(Math.round(px), Math.round(py)); htScatters(in_, x, y); return htHarms(move, in_, x, y); }

// ---- what is there
function htOnce(name, w, h, ax, ay, n, ms, x, y, { row = 0, high = h, broad = w, holds = 0, ground = true, late = 0, over = false } = {}) {          // a row of drawings, one after another, and gone. (high, broad: of one cell on its sheet; holds: ms, so long its last one stays)
  let t = -late; x = Math.round(x) - ax; y = Math.round(y); const o = { throne: 'once', ground: ground && !over, over, y, until: Infinity, update: step => { t += step; if (t >= n * ms + holds) o.until = cb.g; }, draw: ctx => { if (t < 0) return; const up = ground ? Math.max(0, HT_TOP - 8 - (y - ay)) : 0; if (up < h) blit(ctx, HT_PIC[name], Math.min(n - 1, Math.floor(t / ms)) * broad, row * high + up, w, h - up, x, y - ay + up); } }; if (!ground && !over) o.sortY = () => y; return bdAdd(o);
}
const htBlast = (x, y, row = 0, late = 0) => { const [w, h, ax, ay] = [[264, 168, 132, 84], [172, 112, 86, 56], [224, 142, 112, 71]][row]; return htOnce('blast', w, h, ax, ay, 7, 75, x, y, { row, high: 168, broad: 264, late }); };          // an eclipse that lies on the floor: 100, 62 or 84 px round
const htQuake = (x, y) => { vgShakes(6, 340); for (let i = 0; i < 6; i++) { const [ux, uy] = bkToward(60 * i + 20); twDust(x + ux * 66, y + uy * 66, 25 * i); } return htOnce('quake', 256, 176, 128, 112, 8, 75, x, y, { holds: 700 }); };          // the flagstones leap, 92 px round
const htFrost = (x, y) => htOnce('frost', 188, 128, 94, 72, 7, 90, x, y, { ground: false });
const htGrid = () => { const y0 = HT_TOP + 3; return { x0: CB.L, y0, w: CB.W, h: CB.H - y0 }; };                             // the hall's floor, pixel by pixel
class HtCrescent {                                     // off his blade, along the ground, and out over the edge
  constructor(x, y, deg) { this.way = uv(deg); Object.assign(this, { throne: 'crescent', from: [x, y], row: (Math.round(deg / 11.25) % 32 + 32) % 32, at: 44, ms: 0, end: htEdge(x, y, this.way, -70) }); this.goes(0); bdAdd(this); }
  goes(step) { this.ms += step; this.at += HT_FLIES * step; this.x = this.from[0] + this.way[0] * this.at; this.y = this.from[1] + this.way[1] * this.at * HT_FLAT; }
  sortY() { return this.y; }
  holds(px, py) { const [ux, uy] = this.way, dx = px - this.from[0], dy = (py - this.from[1]) / HT_FLAT, on = dx * ux + dy * uy - this.at; return on >= -20 && on <= 15 && Math.abs(dx * uy - dy * ux) <= HT_WIDE; }
  update(step) { this.goes(step); if (this.at > this.end) { this.until = cb.g; return; } const in_ = (x, y) => this.holds(x, y), x = cb.hero.x - this.way[0] * 9, y = cb.hero.y - this.way[1] * 6; htScatters(in_, this.x - this.way[0] * 30, this.y - this.way[1] * 18); htHarms('crescent', in_, x, y); }
  draw(ctx) { if (this.y > HT_TOP - 6) blit(ctx, HT_PIC.crescent, Math.floor(this.ms / 70) % 3 * 132, this.row * 100, 132, 100, this.x - 66, this.y - 54); }
}
class HtArc {                                          // and off Lio's, at last: gold, and right through him
  constructor(h, e) { const d = lcFar(h.x, h.y, e.x, e.y), deg = d > 2 ? htDeg([e.x - h.x, (e.y - h.y) / HT_FLAT]) : -90; this.way = uv(deg); Object.assign(this, { throne: 'arc', over: true, from: [e.x, e.y], row: (Math.round(deg / 22.5) % 16 + 16) % 16, ms: 0, at: -14 }); bdAdd(this); hvSparks(e.x, e.y, 34, 4, 5, 24); }
  update(step) { this.ms += step; this.at += 0.36 * step; if (this.ms > 260) this.until = cb.g; }
  draw(ctx) { blit(ctx, HT_PIC.arc, Math.floor(this.ms / 66) % 2 * 76, this.row * 60, 76, 60, this.from[0] + this.way[0] * this.at - 38, this.from[1] - 22 + this.way[1] * this.at * HT_FLAT - 32); }
}
class HtBits {                                         // what breaks off flies out, turning, and each piece says where it comes down
  constructor([x, y, high], at, takes, move, { r = 24, kinds = [0, 1, 2], black = false, late = 0 } = {}) {
    this.at = at.map(q => q.map(Math.round)).filter(([px, py]) => px > CB.L - 14 && px < CB.R + 14 && py > HT_TOP + 10 && py < CB.H + 6); Object.assign(this, { throne: 'bits', from: [x, y, high], takes, move, kinds, black, ms: -late, over: true, mark: null }); if (this.at.length) { this.mark = new NhReds(this.at, r); bdAdd(this); }
  }
  update(step) {
    this.ms += step; const M = this.mark; if (this.ms < 0) return; if (M.landed !== null) { this.until = cb.g; return; } M.fill = this.ms / this.takes; if (this.ms < this.takes) return; M.landed = cb.g; this.over = false; vgShakes(3, 200); const h = cb.hero, [x, y] = this.at.reduce((a, b) => lcFar(...a, h.x, h.y) <= lcFar(...b, h.x, h.y) ? a : b);
    for (const [px, py] of this.at) { if (this.black) htBursts(px, py - 6); else twDust(px, py); } const in_ = (px, py) => M.holds(Math.round(px), Math.round(py)); htOf().marks.push(M); htScatters(in_, x, y); htHarms(this.move, in_, x, y);
  }
  draw(ctx) {
    if (this.ms < 0 || this.mark.landed !== null) return; const k = this.ms / this.takes, [x, y, high] = this.from; this.at.forEach(([px, py], i) => { const u = x + (px - x) * k, v = y + (py - y) * k, z = high * (1 - k) + (150 + 40 * (i % 3)) * k * (1 - k), f = Math.floor(this.ms / 62) + i * 3;
      if (this.black) blit(ctx, HT_PIC.eclipse, f % 4 * 40, 40, 40, 40, u - 20, v - z - 6 - 20); else blit(ctx, HT_PIC.shard, f % 8 * 28, this.kinds[i % this.kinds.length] * 28, 28, 28, u - 14, v - z - 5 - 14); });
  }
}
const htBursts = (x, y) => { let t = 0; const o = { throne: 'pop', over: true, until: Infinity, update: step => { t += step; if (t >= 330) o.until = cb.g; }, draw: ctx => blit(ctx, HT_PIC.eclipse, Math.min(4, Math.floor(t / 66)) * 40, 80, 40, 40, x - 20, y - 20) }; return bdAdd(o); };
const htRound = (x, y, r, many, turn = Math.random() * 360) => Array.from({ length: many }, (_, i) => { const [ux, uy] = uv(turn + 360 * i / many); return [x + ux * r, y + uy * r * HT_FLAT]; });

// ---- his sword, let go of
class HtSword {                                        // it spins flat over the ground, from edge to edge, and each time through where Lio stands; and back to his hand
  constructor(e, way) { Object.assign(this, { throne: 'sword', x: e.x + way[0] * 14, y: e.y + way[1] * 14 * HT_FLAT, ms: 0, by: -1e9, legs: 0, st: '', red: null, seen: 0, home: false }); this.leaves(way); bdAdd(this); }
  leaves(way, long = htEdge(this.x, this.y, way)) { Object.assign(this, { st: 'flies', way, from: [this.x, this.y], long, at: 0, seen: 0, past: false }); vgShakes(2, 120); }
  sortY() { return this.y; }
  holds(px, py) { return lcFar(this.x, this.y, px, py) <= HT_SPINS.half && !(this.home && this.st === 'flies' && (px - this.from[0]) * this.way[0] + (py - this.from[1]) / HT_FLAT * this.way[1] > this.long); }          // (home, it goes as far as his hand, and strikes nobody behind him)
  backIn(px, py) {                                     // ms, till it goes past there
    const Q = HT_SPINS, [ux, uy] = this.way, [fx, fy] = this.from; if (this.st === 'spins') return this.waits - this.wait + lcFar(this.x, this.y, px, py) / Q.pace; if (!this.past) return ((px - fx) * ux + (py - fy) / HT_FLAT * uy - this.at) / Q.pace;
    return Math.max(this.by + Q.gap - this.ms, Q.waits + (this.long - this.at + lcFar(fx + ux * this.long, fy + uy * this.long * HT_FLAT, px, py)) / Q.pace);
  }
  update(step) {
    const Q = HT_SPINS, h = cb.hero, e = htIt(); this.ms += step; if (!e || e.dead) { this.until = cb.g; return; } if (this.st === 'flies') {
      this.at = Math.min(this.long, this.at + Q.pace * step); [this.x, this.y] = [this.from[0] + this.way[0] * this.at, this.from[1] + this.way[1] * this.at * HT_FLAT]; this.seen -= step; if (this.seen <= 0) { this.seen = 90; this.red = htLane(this.x, this.y, this.way, this.long - this.at + (this.home ? 0 : 46), Q.half, true); this.red.fill = 1; }
      const in_ = (x, y) => this.holds(x, y); htScatters(in_, this.x - this.way[0] * 30, this.y - this.way[1] * 18); htHarms('sword', in_, this.x - this.way[0] * 12, this.y - this.way[1] * 8);
      if (!this.past && (h.x - this.from[0]) * this.way[0] + (h.y - this.from[1]) / HT_FLAT * this.way[1] < this.at - Q.half) { this.past = true; this.by = this.ms; } if (this.at < this.long) return; if (this.home) { htOf().sword = null; this.until = cb.g; return; } this.legs++; this.st = 'spins'; this.wait = 0; this.red = null; this.waits = Math.max(Q.waits, this.by + Q.gap - this.ms - lcFar(this.x, this.y, h.x, h.y) / Q.pace); return;
    }
    this.wait += step; const k = this.wait / this.waits; this.home = this.legs >= Q.legs; const [gx, gy] = this.home ? [e.x, e.y] : [h.x, h.y]; if (k < 0.4 || !this.red) { const far = lcFar(this.x, this.y, gx, gy), way = far > 3 ? slAway(gx, gy, [this.x, this.y]) : [0, -1], deg = htDeg(way); if (!this.red || Math.abs(angDiff(deg, this.deg)) > 2.5 && cb.g - this.aimed > 50) { this.deg = deg; this.aimed = cb.g; this.goes = way; this.far = this.home ? far : htEdge(this.x, this.y, way); this.red = htLane(this.x, this.y, way, this.far + (this.home ? 0 : 46), Q.half, true); } }
    htHarms('sword', (x, y) => lcFar(this.x, this.y, x, y) <= Q.half - 8, this.x, this.y); this.red.fill = k; if (k >= 1) this.leaves(this.goes, this.far);
  }
  floor(ctx) { this.red?.draw(ctx); groundShadow(ctx, Math.round(this.x), Math.round(this.y), 36, 15); }
  draw(ctx) { blit(ctx, HT_PIC.sword, Math.floor(this.ms / 50) % 8 * 112, 0, 112, 80, this.x - 56, this.y - 12 - 40); }
}

// ---- the six who run behind Lio, one after the other, each with his light
function htSlots() {                                   // as beads on a string: each so far behind the one before him. Never on top of Lio, nor of him, nor of one another; and nobody stands right before Lio, or one couldn't see him
  const h = cb.hero, e = htIt(), out = [], { line, round } = htOf(); if (round) return line.map(m => round[m.who]); let [px, py] = [h.x, h.y]; line.forEach((m, n) => {
    let [x, y] = [m.x, m.y]; const Q = HT_LINE, long = n ? Q.each : Q.first, off = (ax, ay, r, flat = 0.7) => { const dx = x - ax, dy = (y - ay) / flat, d = Math.hypot(dx, dy); if (d >= r) return; const [ux, uy] = d > 1 ? [dx / d, dy / d] : uv(60 * n + 100); x = ax + ux * r; y = ay + uy * r * flat; };
    const dx = x - px, dy = (y - py) / 0.8, d = Math.hypot(dx, dy); if (d > long) { x = px + dx / d * long; y = py + dy / d * long * 0.8; } off(h.x, h.y + 8, 28, 1); if (e && !e.dead) off(e.x, e.y, 26); for (const [ax, ay] of out) off(ax, ay, 19); off(h.x, h.y + 8, 26, 1); [px, py] = avKept([CB.L + 12, HT_TOP + 14, CB.R - 12, 294], x, y); out.push([px, py]);
  }); return out;
}
class HtMate {
  constructor(who) { const [x, y] = HT_HOMES[who]; Object.assign(this, { throne: 'mate', who, x, y, z: 0, st: 'waits', ms: 0, rests: 0, joined: who, look: 3, vx: 0, vy: 0, goes: false, gave: false, lasts: 0 }); bdAdd(this); }
  sortY() { return this.y; }
  turns(st) { this.st = st; this.ms = 0; }
  off(to, st, lasts, high) { Object.assign(this, { from: [this.x, this.y], to: avKept([CB.L + 14, HT_TOP + 14, CB.R - 14, 294], ...to), high, lasts }); this.look = slFacing(this.from[0] - this.to[0] || 0.1, this.from[1] - this.to[1]); this.turns(st); }
  flies(x, y) { const [ux, uy] = lcFar(x, y, this.x, this.y) > 2 ? slAway(this.x, this.y, [x, y]) : uv(Math.random() * 360); this.rests = cb.g + 2500; hvSparks(this.x, this.y, 20, this.who, 5, 18); this.off([this.x + ux * 54, this.y + uy * 54 * HT_FLAT], 'thrown', 330, 20); }          // a stroke has caught him: he is back in a moment
  flung(late) { this.rests = cb.g + 1500; this.stays = this.who === 2 ? 3200 : 6500 + 4600 * late; this.off(HT_FAR[this.who], 'flung', 640, 90); }                                                 // the throne has: far out into the dark, and there he stands till Lio comes by, or till he finds the way himself
  found() { this.joined = htOf().clock; this.turns('runs'); hvSparks(this.x, this.y, 26, this.who, 12, 26); if (htFirst('found')) cbLog('He sees Lio\'s light, and runs behind him again: it is a little lighter with each of them'); }
  gives() { this.rests = cb.g + HT_HELPS[1]; this.gave = false; this.look = slFacing(htIt().x - this.x, htIt().y - this.y); this.turns('gives'); }
  update(step) {
    const K = htOf(), e = htIt(), h = cb.hero, was = [this.x, this.y]; this.ms += step;
    if (this.st === 'runs') { const to = K.slots[K.line.indexOf(this)] ?? HT_HOMES[this.who], d = Math.hypot(to[0] - this.x, to[1] - this.y), px = Math.min(d, (d > HT_LINE.each * 2 ? 1.7 : 1) * HT_LINE.pace * step); this.on = d > (this.on ? 0.6 : 3); if (this.on) { this.x += (to[0] - this.x) / d * px; this.y += (to[1] - this.y) / d * px; } }
    else if (this.st === 'gives') { if (this.ms >= 240 && !this.gave) { this.gave = true; new HtRay(this); } if (this.ms >= 520) this.turns('runs'); }
    else if (this.lasts) { const k = Math.min(1, this.ms / this.lasts), q = 1 - (1 - k) ** 1.6; this.x = this.from[0] + (this.to[0] - this.from[0]) * q; this.y = this.from[1] + (this.to[1] - this.from[1]) * q; this.z = 4 * this.high * k * (1 - k); if (k >= 1) { this.lasts = this.z = 0; this.turns(this.st === 'flung' ? 'lost' : 'runs'); } return; }
    else if (this.st === 'lost' && (this.ms > this.stays || this.ms > 250 && dist(this, h) < HT_LINE.near)) this.found();
    const q = Math.min(1, step / 70); this.vx += ((this.x - was[0]) / step - this.vx) * q; this.vy += ((this.y - was[1]) / step - this.vy) * q; const goes = Math.abs(this.vx) + Math.abs(this.vy) > 0.014; if (goes !== this.goes && (goes || this.st !== 'runs' || Math.abs(this.vx) + Math.abs(this.vy) < 0.006)) this.goes = goes;
    if (this.st === 'gives') return; const [ax, ay] = this.goes ? [this.vx, this.vy] : e && !e.dead ? [e.x - this.x, e.y - this.y] : [h.x - this.x, h.y - this.y], lean = this.look === 1 || this.look === 2 ? 1.3 : 0.77; if (this.goes || this.st !== 'waits') this.look = Math.abs(ax) * lean >= Math.abs(ay) ? ax < 0 ? 1 : 2 : ay < 0 ? 3 : 0;                    // (it doesn't dither between two views)
  }
  draw(ctx) {
    const x = Math.round(this.x), y = Math.round(this.y - this.z), t = cb.g + this.who * 130; let row = this.look, f = Math.floor(t / 140) % 10; groundShadow(ctx, x, Math.round(this.y));
    if (this.lasts) { row = 16 + this.look; f = this.ms < 90 ? 0 : 1; } else if (this.st === 'gives') { row = 8 + this.look; f = Math.min(7, Math.floor(this.ms / 65)); } else if (this.goes) { row = 4 + this.look; f = Math.floor(t / 90) % 8; } blit(ctx, SL_FRIENDS[this.who], f * 64, row * 56, 64, 56, x - 32, y - 46);
  }
}
class HtRay {                                          // his light goes after Lio's blow, and into him
  constructor(m) { Object.assign(this, { throne: 'ray', over: true, who: m.who, from: [m.x, m.y - 20], to: null, ms: 0 }); bdAdd(this); }
  update(step) { const e = htIt(); this.ms += step; if (!e || e.dead || e.scripted) { this.until = cb.g; return; } this.to = [e.x, e.y - 38]; if (this.ms < 240) return; this.until = cb.g; if (e.away || e.outside) return; e.flashUntil = cb.g + 50; hvSparks(e.x, e.y, 46, this.who, 10, 32); htLoses(e, HT_SHARE); }
  draw(ctx) { if (this.to) for (let i = 0; i < 7; i++) { const k = this.ms / 240 - i * 0.06; if (k > 0 && k < 1) blit(ctx, HV_PIC.spark, (i < 3 ? 0 : i < 5 ? 1 : 2) * 11, this.who * 11, 11, 11, Math.round(this.from[0] + (this.to[0] - this.from[0]) * k) - 5, Math.round(this.from[1] + (this.to[1] - this.from[1]) * k - 20 * Math.sin(k * Math.PI)) - 5); } }
}

// ---- how light it is
const HT_SIEVE = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5], HT_DAWNS = 760;                                     // ms, from one light to the next
function htSieve(ctx, n) {                             // so many sixteenths of all pixels
  const all = htSieve.all ??= []; if (!all[n]) { const c = Object.assign(document.createElement('canvas'), { width: 4, height: 4 }), p = c.getContext('2d'); p.fillStyle = '#fff'; HT_SIEVE.forEach((v, i) => { if (v < n) p.fillRect(i % 4, i >> 2, 1, 1); }); all[n] = c; } return ctx.createPattern(all[n], 'repeat');
}
function htStamp(r) {                                  // a round light on the floor. Towards its edge it thins out
  const all = htStamp.all ??= {}; if (all[r]) return all[r]; const hy = Math.ceil(r * HT_FLAT), c = all[r] = Object.assign(document.createElement('canvas'), { width: 2 * r + 1, height: 2 * hy + 1 }), p = c.getContext('2d'), im = p.createImageData(c.width, c.height), px = new Uint32Array(im.data.buffer);
  for (let y = -hy, q = 0; y <= hy; y++) for (let x = -r; x <= r; x++, q++) { const d = Math.hypot(x, y / HT_FLAT) / r; if (d < 1 && (1 - d) / 0.3 * 16 > HT_SIEVE[(y & 3) * 4 + (x & 3)]) px[q] = 0xffffffff; } p.putImageData(im, 0, 0); return c;
}
function htLays(ctx, state, f, mask) {                 // the hall in another light, only where the mask lets one see it
  const p = glPad('htLays', STAGE.W, CB.H); mask(p); p.globalCompositeOperation = 'source-in'; blit(p, HT_PIC.ground, f * 800 + STAGE.X + 280, state * 400 + 48, STAGE.W, CB.H, 0, 0); p.globalCompositeOperation = 'source-over'; ctx.drawImage(p.canvas, STAGE.X, 0);
}
function htHall(ctx, K) {
  const t = cb.g, f = Math.floor(t / 240) % 2, q = (t - K.turned) / HT_DAWNS, lit = K.state === 1 || q < 1 && K.was === 1; cbPic(ctx, HT_PIC.ground, f, q < 1 ? K.was : K.state); if (q < 1) htLays(ctx, K.state, f, p => { p.fillStyle = htSieve(p, bdHeld(Math.floor(q * 17), 0, 16)); p.fillRect(0, 0, STAGE.W, CB.H); });
  if (lit) htLays(ctx, 2, f, p => {                    // in the dark there is only Lio's light, and what each of them carries
    const h = cb.hero, beat = i => 2 * [0, 0, 1, 0, 1, 1][Math.floor(t / 130 + i * 1.7) % 6], those = [[h.x, h.y, 2 * Math.round(K.light / 2) + beat(0)], ...K.mates.filter(m => !K.line.includes(m)).map(m => [m.x, m.y, 26 + beat(m.who + 1)])]; for (const [x, y, r] of those) { const c = htStamp(r); p.drawImage(c, Math.round(x) - STAGE.X - r, Math.round(y) - (c.height >> 1)); } p.clearRect(0, 0, STAGE.W, HT_TOP - 8);
  });
}
function htSun(ctx, K) {                               // what stands in the sky
  const [how, since] = K.sky, ms = cb.g - since; let row = how, f = Math.floor(cb.g / 150) % 4; if (how === 'breaks') { row = ms < 880 ? 4 : 3; if (ms < 880) f = Math.floor(ms / 110); } else if (how === 'shuts') { row = ms < 640 ? 4 : 2; if (ms < 640) f = 7 - Math.floor(ms / 80); } blit(ctx, HT_PIC.sun, f * 256, row * 136, 256, 136, HT_SKY[0] - 128, HT_SKY[1] - 68);
}
function htSeat(ctx) {                                 // the throne: he sits in it, he looks up, he rises; it is empty; and what is left of it
  const [how, since] = htOf().seat, ms = cb.g - since, [row, f] = { sits: [0, Math.floor(ms / 167) % 8], looks: [1, Math.min(3, Math.floor(ms / 150))], rises: [2, Math.min(5, Math.floor(ms / 110))], empty: [3, 0], stump: [3, 1] }[how]; blit(ctx, HT_PIC.throne, f * 148, row * 122, 148, 122, HT_SEAT[0] - 74, HT_SEAT[1] - 98);
}

// ---- how it goes on
function htStart(e, A) {
  const K = htOf(), a = e.act = { kind: 'throne', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true }; if (!K.on) { htBegins(e, a); return; } if (e.hp <= htLeast(e)) { htTurns(e); return; }
  const turns = HT_TURNS[K.phase], id = K.id = turns[K.turn++ % turns.length]; K.times = 0; K.mark = null; K.before = 0; a.A = htMove(id); if (id !== 'home' || htFirst('home' + K.phase)) htSays(e, HT_NAMES[id]);
  if (id === 'home') { K.chain = HT_CHAINS[K.phase]; K.n = 0; htGoesOn(e, a); } else if (id === 'behind') htEnter(e, a, 'throw_up'); else if (id === 'mornings') { K.free = null; htEnter(e, a, 'net_up'); } else htEnter(e, a, 'centres');
}
const HT_BUSY = ['sits', 'comes', 'climbs', 'tears', 'heaves', 'hurls', 'watches', 'draws', 'breaks', 'bares', 'ends'];               // then nothing else begins with him
function htEnter(e, a, st) { a.st = st; a.g0 = cb.g; a.did = false; e.since = cb.g; e.gbLift = 0; e.away = st === 'sits'; e.outside = e.away || ['comes', 'climbs', 'tears', 'heaves', 'hurls', 'breaks', 'ends'].includes(st); }
function htInto(e, st) { const a = htAct(e) ?? (e.act = { kind: 'throne', A: htMove('home'), g0: cb.g, hit: Infinity, x: e.x, y: e.y, struck: true }); a.end = Infinity; a.rest = undefined; htEnter(e, a, st); }          // whatever he was about to do
function htRests(e, a, ms = BOSSES[e.boss].rest[Math.min(htOf().phase, 1)]) { const K = htOf(); K.mark = null; K.before = 0; e.outside = e.away = false; e.since = cb.g; a.end = cb.g; a.rest = ms; }
function htStep(e, [gx, gy], px) {                     // px over the ground
  const d = lcFar(e.x, e.y, gx, gy), k = Math.min(1, px / (d || 1)); e.x += (gx - e.x) * k; e.y += (gy - e.y) * k; htOf().walked += Math.min(px, d); return d <= px;
}
function htBegins(e, a) {                              // his hall, and he sits there under the black sun
  const K = htOf(); K.on = true; [e.x, e.y] = HT_SEAT; e.aim = 90; e.view = e.want = 2; PILLARS.length = 0; PILLARS.push(Object.assign([CB.L - 20, HT_TOP, CB.W + 40, 130], { hall: true })); a.A = { id: 'begins', name: 'The Hollow Keeper' }; K.light = HT_LIGHT[0]; K.sky = [0, cb.g]; K.seat = ['sits', cb.g];
  K.mates = SL_FRIENDS.map((_, i) => new HtMate(i)); bdAdd({ throne: 'air', ground: true, update: step => htLives(e, step) }); bdAdd({ throne: 'seat', sortY: () => HT_SEAT[1], draw: htSeat }); bdAdd({ throne: 'chain', sortY: () => K.lamp ? K.lamp.y : -99, draw: ctx => htChain(ctx, e) }); htEnter(e, a, 'sits');
}
function htLives(e, step) {                            // whatever he does
  const K = htOf(); K.clock += step; K.line = K.mates.filter(m => m.st === 'runs' || m.st === 'gives').sort((p, q) => p.joined - q.joined); K.slots = htSlots();
  K.marks = K.marks.filter(m => cb.g - m.landed < 60); K.light += bdHeld(HT_LIGHT[0] + HT_LIGHT[1] * K.line.length - K.light, -0.09 * step, 0.05 * step); if (e.dead || e.scripted) return; e.hp = Math.max(e.hp, htLeast(e)); if (e.hp <= htLeast(e) && !HT_BUSY.includes(htAct(e)?.st)) htTurns(e);
}
function htOff() {                                     // whatever is on its way comes to nothing
  const K = htOf(); K.mark = K.sword = K.lamp = K.spiral = K.lights = K.net = K.black = K.held = null; K.before = 0; for (const o of cb.objs) if (o.until > cb.g && ['crescent', 'bits', 'sword', 'spiral', 'lights', 'net', 'black', 'thrown'].includes(o.throne)) { if (o.throne === 'lights') for (const q of o.all) htBursts(o.at(q)[0], o.at(q)[1] - 14); o.until = cb.g; }
}
function htTurns(e) {                                  // one part of his strength is gone; or all of it
  const K = htOf(), down = K.black && [K.black.x, K.black.y, K.black.z]; htOff(); e.venom = e.burn = e.chill = e.static = e.rend = e.dazzleUntil = 0; e.marked = false; e.frozenUntil = e.stunUntil = e.pinnedUntil = e.statueUntil = 0; K.turn = 0;
  if (K.phase === 2) { e.scripted = true; e.hp = 0; htInto(e, 'ends'); e.act.A = { id: 'last', name: 'Warm hands' }; K.down = down; if (down) htOnce('blacksun', 212, 188, 106, 134, 6, 85, down[0], down[1] - down[2], { row: 2, over: true }); return; }
  if (K.phase === 0) { htSays({ x: 120, y: 108 }, 'ENOUGH.', 700); htInto(e, 'climbs'); } else htInto(e, 'breaks');
}

// ---- how it begins
function htSits(e, a, ms, over) {                      // he has sat there for fifty years
  const K = htOf(); if (ms >= 260 && htFirst('back')) { ldSays(120, 104, 'YOU CAME BACK.', 760); cbLog('"You came back."'); } if (ms >= 1150 && K.seat[0] === 'sits') K.seat = ['looks', cb.g]; if (ms >= 1420 && htFirst('everyone')) { ldSays(cb.hero.x, cb.hero.y - 54, 'I BROUGHT EVERYONE.', 900, true); cbLog('"I brought everyone."'); } if (ms >= 2080 && K.seat[0] === 'looks') { K.seat = ['rises', cb.g]; vgShakes(1, 200); }
  if (over) { K.seat = ['empty', cb.g]; for (const m of K.mates) m.turns('runs'); e.aim = 90; htEnter(e, a, 'comes'); }
}

// ---- Go Home: stroke after stroke
const htStrokes = ['cut', 'back', 'fall', 'dawn'];
function htGoesOn(e, a) {                              // the next one; and if Lio is too far off, after him first
  const K = htOf(), far = lcFar(e.x, e.y, cb.hero.x, cb.hero.y); if (K.n >= K.chain.length) { htEnter(e, a, 'stands'); return; } if (far > (K.n ? HT_LOSES : HT_AFAR)) { K.mark = null; K.before = 0; htEnter(e, a, 'runs'); } else htEnter(e, a, K.chain[K.n] + '_up');
}
function htAims(e, what, looks = true) {               // red: from where he will stand
  const K = htOf(), h = cb.hero, far = lcFar(e.x, e.y, h.x, h.y); if (far > 2) K.way = nhToHim(e); if (looks) htSees(e); const deg = htDeg(K.way), M = K.mark; if (M?.what === what && (cb.g - M.since < 70 || Math.abs(angDiff(deg, M.deg)) <= 4 && Math.abs(far - M.far) < 5)) return; K.from = [e.x, e.y];
  if (what === 'fall') { const q = bdHeld(far, 16, HT_FALL[1]); K.goal = htKept(e.x + K.way[0] * 8, e.y + K.way[1] * 8 * HT_FLAT); K.mark = Object.assign(htDisc(e.x + K.way[0] * q, e.y + K.way[1] * q * HT_FLAT, HT_FALL[0]), { what, deg, far, since: cb.g }); return; }
  const on = HT_BLADE[what][2]; K.goal = htKept(e.x + K.way[0] * on, e.y + K.way[1] * on * HT_FLAT); K.mark = Object.assign(htStroke(...K.goal, deg, what), { what, deg, far, since: cb.g });
}
function htStrikes(e, what) {
  const K = htOf(), M = K.mark, [x, y] = K.goal; K.mark = null; [e.x, e.y] = K.goal; if (what === 'fall') { htQuake(...M.at); htLands('fall', M, ...M.at, 6); return; } htLands(what, M, x, y, what === 'dawn' ? 5 : 3, M.fan); for (const d of HT_BLADE[what][3]) new HtCrescent(x, y, M.deg + d); if (htFirst('crescent')) cbLog('Black crescents fly off his blade, to the very edge');
}
function htStrokesOn(e, a, ms, k, over, step) {
  const K = htOf(), h = cb.hero, up = a.st.endsWith('_up'), what = up ? a.st.slice(0, -3) : a.st, chained = K.id !== 'behind';
  if (a.st === 'runs') { const w = nhToHim(e), there = htStep(e, htKept(h.x - w[0] * HT_NEAR, h.y - w[1] * HT_NEAR * HT_FLAT), HT_PACE.run * step); htSees(e); if (over || there || lcFar(e.x, e.y, h.x, h.y) <= HT_NEAR + 4) { [e.x, e.y] = [Math.round(e.x), Math.round(e.y)]; htEnter(e, a, K.chain[K.n] + '_up'); } return; }
  if (up) { const on = K.before + ms, all = K.before + htFor(a.st) + HT_BLOW; if (on / all < HT_AIMS || !K.mark) htAims(e, what); else htTurnsTo(e); K.mark.fill = on / all; if (over) { K.before = 0; htEnter(e, a, what); } return; }
  if (!a.did) { const q = Math.min(1, ms / HT_BLOW); [e.x, e.y] = [0, 1].map(i => Math.round(K.from[i] + (K.goal[i] - K.from[i]) * q)); if (ms >= HT_BLOW) { a.did = true; htStrikes(e, what); } }
  const next = chained && K.chain[K.n + 1], on = ms - HT_BLOW - 66; if (a.did && on >= 0 && next && (K.mark || lcFar(e.x, e.y, h.x, h.y) <= HT_LOSES)) { const all = htFor(a.st) - HT_BLOW - 66 + htFor(next + '_up') + HT_BLOW; if (on / all < HT_AIMS || !K.mark) htAims(e, next, false); K.mark.fill = on / all; K.before = on; }          // and where the next one goes is red before this one is over
  if (!over) return; if (!chained) { htEnter(e, a, 'stands'); return; } K.n++; if (K.mark) htEnter(e, a, next + '_up'); else htGoesOn(e, a);
}
const htTurnsTo = e => { e.aim = glDir(htDeg(htOf().way)) * 45; };

// ---- Stay Behind Me: his sword flies, and he comes with his bare fists
function htComesAfter(e, a, ms, k, over, step) {
  const K = htOf(), h = cb.hero, next = st => htEnter(e, a, st), far = lcFar(e.x, e.y, h.x, h.y);
  switch (a.st) {
    case 'throw_up': { if (k < 0.2 || !K.mark) { if (far > 2) K.way = nhToHim(e); htSees(e); const deg = htDeg(K.way); if (!K.mark || cb.g - K.mark.since > 70 && Math.abs(angDiff(deg, K.mark.deg)) > 2.5) K.mark = Object.assign(htLane(e.x, e.y, K.way, htEdge(e.x, e.y, K.way) + 46, HT_SPINS.half), { deg, since: cb.g }); } K.mark.fill = ms / (htFor('throw_up') + HT_BLOW); if (over) next('throw'); break; }
    case 'throw': if (ms >= HT_BLOW && !a.did) { a.did = true; K.mark = null; K.sword = new HtSword(e, K.way); if (htFirst('sword')) cbLog('His sword flies from edge to edge, and each time through where Lio stands; and he comes after it with his bare fists'); } if (over) next('stalks'); break;
    case 'stalks': if (!K.sword) { next('catches'); break; } if (K.sword.home) { next('waits'); break; } htSees(e); if (far > 44) htStep(e, htKept(h.x, h.y), HT_PACE.walk * step); else K.walked += 0.03 * step; if (far <= 58 && ms > 190 && K.sword.backIn(h.x, h.y) > htFor('punch_up') + HT_BLOW + HT_SPINS.apart) next('punch_up'); break;          // first the sword goes by, then his fist comes down: never both at once
    case 'punch_up': if (k < HT_AIMS || !K.mark) { if (far > 2) K.way = nhToHim(e); htSees(e); const q = bdHeld(far, 12, HT_FIST[1]), x = e.x + K.way[0] * q, y = e.y + K.way[1] * q * HT_FLAT; if (!K.mark || Math.hypot(x - K.mark.at[0], y - K.mark.at[1]) > 3) K.mark = htDisc(x, y, HT_FIST[0]); } K.mark.fill = ms / (htFor('punch_up') + HT_BLOW); if (over) next('punch'); break;
    case 'punch': if (ms >= HT_BLOW && !a.did) { a.did = true; const M = K.mark; K.mark = null; htFrost(...M.at); htLands('fist', M, ...M.at, 4); if (htFirst('frost')) cbLog('Where his fist comes down everything is white with frost'); } if (over) next('stalks'); break;
    case 'waits': if (!K.sword) next('catches'); else htSees(e); break;
    case 'catches': { htSees(e); const on = ms - 142; if (on >= 0 && (K.mark || far <= HT_LOSES)) { const all = htFor('catches') - 142 + htFor('fall_up') + HT_BLOW; if (on / all < HT_AIMS || !K.mark) htAims(e, 'fall'); K.mark.fill = on / all; K.before = on; } if (over) next(K.mark ? 'fall_up' : 'stands'); break; }          // and while he still draws his arm back it is red where he strikes with it
  }
}

// ---- at three quarters: the throne
class HtThrone {                                       // he has torn it out, and holds it over his head; and then he throws it
  constructor(e) { Object.assign(this, { throne: 'thrown', e, ms: 0, from: null, x: HT_SEAT[0], y: e.y, z: 20 }); htOf().held = this; bdAdd(this); }
  sortY() { return this.from ? 900 : this.e.y - 1; }
  leaves(goal) { this.from = [this.x, this.y, this.z]; this.goal = goal; this.ms = 0; }
  update(step) {
    this.ms += step; const Q = HT_THROWN; if (!this.from) { const k = bdHeld(this.ms / 400, 0, 1), q = k * k * (3 - 2 * k); this.x = HT_SEAT[0] + (this.e.x - HT_SEAT[0]) * q; this.z = 20 + 92 * q; return; }
    const k = Math.min(1, this.ms / Q.ms); this.x = this.from[0] + (this.goal[0] - this.from[0]) * k; this.y = this.from[1] + (this.goal[1] - this.from[1]) * k; this.z = this.from[2] * (1 - k) + 26 * k + 4 * Q.high * k * (1 - k) * 0.5; if (k >= 1) this.crashes();
  }
  crashes() {
    const K = htOf(), Q = HT_THROWN, [x, y] = this.goal, M = K.mark; this.until = cb.g; K.held = K.mark = null; K.phase = 1; K.turn = 0; htQuake(x, y); if (M) htLands('throne', M, x, y, 9); htState(1); htSky(1); K.told.found = false;
    const at = [...htRound(x, y, 122, 6), ...htRound(x, y, 178, Q.bits - 6)]; new HtBits([x, y, 24], at, 760, 'shard', { r: 26, kinds: [0, 1, 0, 2] }); let i = 0; for (const m of K.mates.slice().sort(() => Math.random() - 0.5)) { m.flung(i++); } cbLog('He has thrown his throne, and put out the sun. Lio\'s friends are somewhere in the dark: run past them');
  }
  draw(ctx) { const f = this.from ? Math.floor(this.ms / 72) % 8 : 0; if (this.from) groundShadow(ctx, Math.round(this.x), Math.round(this.y), 34, 15); blit(ctx, HT_PIC.thrown, f * 124, 0, 124, 116, Math.round(this.x) - 62, Math.round(this.y - this.z) - 58); }
}
function htThrowsIt(e, a, ms, k, over, step) {
  const K = htOf(), h = cb.hero, next = st => htEnter(e, a, st);
  switch (a.st) {
    case 'climbs': { const there = htStep(e, [120, 108], HT_PACE.run * 1.25 * step); if (!there) e.aim = bkSees(e, 120, 108); if (over || there) { [e.x, e.y] = [120, 108]; e.aim = 270; next('tears'); } break; }
    case 'tears': e.aim = 270; if (ms > 170 && cb.g >= (K.dusts ?? 0)) { K.dusts = cb.g + 90; vgShakes(2, 120); twDust(120 + Math.random() * 90 - 45, 84 + Math.random() * 14); } if (over) { K.seat = ['stump', cb.g]; new HtThrone(e); vgShakes(5, 300); next('heaves'); } break;
    case 'heaves': htSees(e); if (ms > 90 && (k < 0.32 || !K.mark)) { const at = htKept(...bdAhead(h, 160)); if (!K.mark || Math.hypot(at[0] - K.mark.at[0], at[1] - K.mark.at[1]) > 3) K.mark = htDisc(...at, HT_THROWN.r); } if (K.mark) K.mark.fill = (ms - 90) / (htFor('heaves') - 90 + HT_BLOW + HT_THROWN.ms); if (over) next('hurls'); break;
    case 'hurls': if (ms >= HT_BLOW && !a.did) { a.did = true; K.held?.leaves(K.mark.at); } if (K.mark) K.mark.fill = (htFor('heaves') - 90 + ms) / (htFor('heaves') - 90 + HT_BLOW + HT_THROWN.ms); if (over) next('watches'); break;
    case 'watches': if (K.mark) K.mark.fill = (htFor('heaves') - 90 + htFor('hurls') + ms) / (htFor('heaves') - 90 + HT_BLOW + HT_THROWN.ms); if (over && !K.held) next('draws'); break;
    case 'draws': htSees(e); if (over) htRests(e, a, 60); break;                                  // his sword, out of the floor
  }
}

// ---- Enough Light: the lantern on its long chain
const HT_TURN = 2 * Math.PI;
class HtSpiral {                                       // a chain's length further out each time, or further in; and wherever it has been a black sun goes down. For each place on the floor: when it comes there
  constructor(e, dir, lead, back) {                    // (its way leads right through where Lio stands now)
    const Q = HT_SPIRAL, h = cb.hero, G = htGrid(), far = lcFar(e.x, e.y, h.x, h.y), on = (((far - Q.from) / Q.grows) % 1 + 1) % 1; Object.assign(this, { throne: 'spiral', ground: true, x: e.x, y: e.y, G, dir, back, end: Q.turn * Q.turns, start: Math.atan2((h.y - e.y) / HT_FLAT, h.x - e.x) - dir * HT_TURN * on, ms: -lead, row: 0, T: new Float32Array(G.w * G.h).fill(-1), E: new Uint8Array(G.w * G.h), painted: -1e9, left: 0, hits: 0 }); bdAdd(this);
  }
  reads() {                                            // (forty rows of it at a time)
    const Q = HT_SPIRAL, { G, T, E, dir, start } = this, most = Q.from + Q.grows * Q.turns + Q.half; for (let n = 0; n < 40 && this.row < G.h; n++, this.row++) {
      const v = (G.y0 + this.row - this.y) / HT_FLAT; for (let i = 0, q = this.row * G.w; i < G.w; i++, q++) { const u = G.x0 + i - this.x, r = Math.sqrt(u * u + v * v); if (r > most) continue; let p = (Math.atan2(v, u) - start) * dir / HT_TURN; p -= Math.floor(p); const m = Math.max(0, Math.round((r - Q.from) / Q.grows - p)); if (m + p > Q.turns) continue; const off = Math.abs(r - Q.from - Q.grows * (m + p)); if (off <= Q.half) { const t = (m + p) * Q.turn; T[q] = this.back ? this.end - t : t; E[q] = off > Q.half - 1.7 ? 1 : 0; } }
    }
  }
  spot(ms) { const Q = HT_SPIRAL, n = bdHeld(this.back ? this.end - ms : ms, 0, this.end) / Q.turn, r = Q.from + Q.grows * n, a = this.start + this.dir * HT_TURN * n; return [this.x + Math.cos(a) * r, this.y + Math.sin(a) * r * HT_FLAT, a, r]; }
  when(x, y) { const { G } = this, i = Math.round(x) - G.x0, j = Math.round(y) - G.y0; return i >= 0 && j >= 0 && i < G.w && j < G.h ? this.T[j * G.w + i] : -1; }
  burns(x, y) { const q = this.when(x, y), d = this.ms - q; return q >= 0 && d >= -30 && d <= HT_SPIRAL.burns; }
  comes(x, y, within = HT_SPIRAL.shows) { const q = this.when(x, y); return q >= 0 && q - this.ms > -HT_SPIRAL.burns && q - this.ms < within; }
  update(step) {
    const Q = HT_SPIRAL, h = cb.hero; if (this.row < this.G.h) this.reads(); const was = this.ms, end = this.end; this.ms += step; if (this.ms > end + Q.burns + 60) { this.until = cb.g; return; } if (this.ms < 0) return;
    let [px, py] = this.spot(Math.max(0, was)); for (let t = Math.max(0, was); t < Math.min(this.ms, end); t += 5) { const [x, y] = this.spot(t); this.left -= lcFar(px, py, x, y); [px, py] = [x, y]; if (this.left <= 0) { this.left += Q.apart; if (y > HT_TOP + 5 && y < CB.H + 12 && x > CB.L - 24 && x < CB.R + 24) htHalf(x, y); } }
    if (this.burns(h.x, h.y)) htHarms('lantern', (x, y) => this.burns(x, y), this.x, this.y); if ((this.hits -= step) <= 0) { this.hits = 120; htScatters((x, y) => this.burns(x, y), this.x, this.y); }
  }
  draw(ctx) {                                          // red: where it comes to next
    const Q = HT_SPIRAL, { G, T, E } = this, now = this.ms; if (this.row < G.h) return; if (this.c === undefined || cb.g - this.painted > 42) {
      this.painted = cb.g; const c = this.c ??= Object.assign(document.createElement('canvas'), { width: G.w, height: G.h }), p = this.p ??= c.getContext('2d'), im = this.im ??= p.createImageData(G.w, G.h), px = this.px ??= new Uint32Array(im.data.buffer), red = lcHue(0.878, 0.314, 0.227);
      for (let j = 0, q = 0; j < G.h; j++) for (let i = 0; i < G.w; i++, q++) { const at = T[q], d = at - now; px[q] = at >= 0 && d > 0 && d < Q.shows && (E[q] || (i + j & 1) === 0 && (d < Q.shows - 200 || (i & 1) === 0)) ? red : 0; } p.putImageData(im, 0, 0);
    } ctx.drawImage(this.c, G.x0, G.y0);
  }
}
function htHalf(x, y) {                                // a black sun, half in the ground. Right before Lio it stays low, or one couldn't see him
  let t = 0; x = Math.round(x); y = Math.round(y); const o = { throne: 'half', y, until: Infinity, sortY: () => y, update: step => { t += step; if (t >= 540) o.until = cb.g; }, draw: ctx => { const h = cb.hero, low = y > h.y && y - h.y < 40 && Math.abs(x - h.x) < 30, f = t < 60 ? 0 : t < 120 ? 1 : t < 420 ? 2 + Math.floor(t / 75) % 4 : t < 480 ? 6 : 7; blit(ctx, HT_PIC.halfsun, (low ? t < 480 ? 1 : 7 : f) * 56, 0, 56, 44, x - 28, y - 34); } }; return bdAdd(o);
}
function htChain(ctx, e) {                             // from his fist to the lantern, link by link
  const K = htOf(), L = K.lamp; if (!L || e.away || e.dead) return; const m = htMark(e, 1) ?? [0, -50], ax = Math.round(e.x) + m[0], ay = Math.round(e.y) + m[1], bx = Math.round(L.x), by = Math.round(L.y - L.z) - 8, d = Math.hypot(bx - ax, by - ay), n = Math.max(1, Math.round(d / 4)), sag = L.sag ?? 6;
  for (let i = 0; i <= n; i++) { const k = i / n, x = Math.round(ax + (bx - ax) * k), y = Math.round(ay + (by - ay) * k + sag * 4 * k * (1 - k)); ctx.fillStyle = '#120d1c'; ctx.fillRect(x - 1, y - 1, 3, 3); ctx.fillStyle = i % 2 ? '#a49cc4' : '#5d5580'; ctx.fillRect(x, y, i % 2 ? 1 : 2, 1); }
  if (L.z < 60) groundShadow(ctx, bx, Math.round(L.y), 11, 5); blit(ctx, HT_PIC.lantern, (Math.round((L.way ?? 90) / 22.5) % 16 + 16) % 16 * 44, Math.floor(cb.g / 100) % 2 * 40, 44, 40, bx - 22, Math.round(L.y - L.z) - 20);
}
function htHasEnough(e, a, ms, k, over, step) {
  const K = htOf(), h = cb.hero, next = st => htEnter(e, a, st), Q = HT_SPIRAL, S = K.spiral, deg = a => a * 180 / Math.PI;
  switch (a.st) {
    case 'whirl_up': {                                 // round his head first
      if (!a.did) { a.did = true; K.spiral = new HtSpiral(e, K.times ? -1 : 1, htFor('whirl_up'), K.times > 0); if (htFirst('chain')) cbLog('The black lantern on its long chain: out from his feet, and then in again. Between two of its rounds there is room for one'); } htSees(e); if (ms < 334) break;
      const [, , w, r] = K.spiral.spot(0), q = Math.min(1, (ms - 334) / (htFor('whirl_up') - 334)), v = w - K.spiral.dir * (K.spiral.back ? -1 : 1) * HT_TURN * 0.6 * (1 - q), far = 13 + (r - 13) * q * q; K.lamp = { x: e.x + Math.cos(v) * far, y: e.y + Math.sin(v) * far * HT_FLAT, z: 50 - 38 * q, way: deg(v), sag: 2 }; if (over) next('whirls'); break;
    }
    case 'whirls': { htSees(e); const [x, y, w] = S.spot(S.ms); K.lamp = { x, y, z: 12, way: deg(w) + 70 * S.dir * (S.back ? -1 : 1), w, sag: 4 }; if (S.ms >= S.end) next('swings'); break; }
    case 'swings': {                                   // it comes in again, and goes round over his head, ever faster; and there it will come down
      htSees(e); const q = Math.min(1, ms / 340), turns = S.dir * (S.back ? -1 : 1), [, , w0, r0] = S.spot(S.end), w = w0 + turns * HT_TURN * (ms * (0.9 + 0.7 * k) / 520), r = 44 + (r0 - 44) * (1 - q) ** 2; K.lamp = { x: e.x + Math.cos(w) * r, y: e.y + Math.sin(w) * r * HT_FLAT, z: 12 + 52 * q, way: deg(w) + 70 * turns, w, sag: 2 };
      if (k < 0.3 || !K.mark) { const at = [bdHeld(h.x, CB.L + 14, CB.R - 14), bdHeld(h.y, HT_TOP + 16, 292)]; if (!K.mark || Math.hypot(at[0] - K.mark.at[0], at[1] - K.mark.at[1]) > 3) K.mark = htDisc(...at, HT_SLAM); } K.mark.fill = ms / (htFor('swings') + 166); if (over) { K.from = [K.lamp.x, K.lamp.y, K.lamp.z]; e.aim = bkSees(e, ...K.mark.at); next('slams'); } break;
    }
    case 'slams': {
      const M = K.mark, q = Math.min(1, ms / 166); if (M) { const [gx, gy] = M.at, [fx, fy, fz] = K.from; K.goal = M.at; K.lamp = { x: fx + (gx - fx) * q, y: fy + (gy - fy) * q, z: fz * (1 - q * q) + 90 * q * (1 - q), way: htDeg([gx - fx || 0.1, gy - fy]), sag: 2 }; M.fill = (htFor('swings') + ms) / (htFor('swings') + 166); if (q >= 1) { K.mark = null; htBlast(gx, gy, 0); htLands('slam', M, gx, gy, 7); } } if (over) next('tugs'); break;
    }
    case 'tugs': {                                     // it is stuck there: he is open
      const back = bdHeld((ms - htFor('tugs') * 0.55) / 120, 0, 1), m = [e.x, e.y]; if (back >= 1) K.lamp = null; else K.lamp = { x: K.goal[0] + (m[0] - K.goal[0]) * back, y: K.goal[1] + (m[1] - K.goal[1]) * back, z: 4 + 26 * back, way: 90, sag: ms % 160 < 80 && !back ? 9 : 5 }; if (!over) break; K.spiral = null; K.lamp = null; if (K.times++ < 1) next('whirl_up'); else htRests(e, a); break;
    }
  }
}

// ---- It's Late: all his small suns, and he calls them home
class HtLights {                                       // six at a time stream out of his lantern, and each time a little further round; there they hang, and all of them turn round him; and all at once they fly back. A blow puts them out
  constructor(e) { Object.assign(this, { throne: 'lights', x: Math.round(e.x), y: Math.round(e.y), all: [], ms: 0, beat: 0, st: 'streams', since: 0, turn: Math.random() * 60, last: null, red: null }); bdAdd(this); }
  sortY() { return this.y + 40; }
  at(q) { return [this.x + q.way[0] * q.r, this.y + q.way[1] * q.r * HT_FLAT]; }
  near(x, y) { let best = null, least = 1e9; for (const q of this.all) { if (q.ms < 200) continue; const [px, py] = this.at(q), d = Math.hypot(px - x, py - y); if (d < least) { least = d; best = [px, py]; } } this.last = best; return best ? { x: best[0], y: best[1], r: 8 } : { x: -999, y: -999 }; }
  struck() { if (!this.last) return; const [x, y] = this.last; this.puts(q => { const [px, py] = this.at(q); return Math.hypot(px - x, py - y) < 27; }); cbImpact('slash-hit', x, y - 14); }
  puts(which) { this.all = this.all.filter(q => { if (!which(q)) return true; const [x, y] = this.at(q); htBursts(x, y - 14); return false; }); }
  now(st) { this.st = st; this.since = this.ms; }
  update(step) {
    const Q = HT_LATE, h = cb.hero, on = () => this.ms - this.since; this.ms += step; if (this.st === 'streams') { while (this.beat < Q.beats && this.ms >= this.beat * Q.each) { for (let i = 0; i < Q.arms; i++) this.all.push({ deg: this.turn + 360 / Q.arms * i + Q.turn * this.beat, way: [1, 0], r: 24, ms: 0 }); this.beat++; } if (this.ms >= Q.flies) this.now('hangs'); }
    for (const q of this.all) { q.ms += step; q.deg += Q.swirl * step; q.way = uv(q.deg); if (this.st === 'streams') q.r += Q.pace * step; else if (this.st === 'home') q.r -= Q.home * step; }
    if (this.st === 'hangs') { this.red ??= htDisc(this.x, this.y, Q.burst); this.red.fill = on() / (Q.hangs + 900); if (on() >= Q.hangs) this.now('home'); } if (this.st === 'home') { this.red.fill = Math.min(1, (Q.hangs + on()) / (Q.hangs + 900)); this.all = this.all.filter(q => q.r > 14); if (on() >= 900) { this.st = 'burst'; this.until = cb.g; htBlast(this.x, this.y, 0); htLands('burst', this.red, this.x, this.y, 8); return; } }
    const mine = this.all.find(q => { const [x, y] = this.at(q); return q.ms > Q.wakes && lcFar(x, y, h.x, h.y) <= Q.r; }); if (mine) { const [x, y] = this.at(mine), was = h.hurtAt; if (htHarms('light', (px, py) => lcFar(x, y, px, py) <= Q.r, x - mine.way[0] * (this.st === 'home' ? -9 : 9), y - mine.way[1] * (this.st === 'home' ? -6 : 6)) && h.hurtAt !== was) { this.puts(q => q === mine); } }
  }
  floor(ctx) { this.red?.draw(ctx); for (const q of this.all) { const [x, y] = this.at(q); if (y > HT_TOP - 6) groundShadow(ctx, Math.round(x), Math.round(y), 7, 3); } }
  draw(ctx) { const home = this.st === 'home', trembles = this.st === 'hangs'; for (const q of this.all.slice().sort((p, r) => this.at(p)[1] - this.at(r)[1])) { const [x, y] = this.at(q); if (y < HT_TOP - 20) continue; const f = Math.floor((q.ms + q.way[0] * 90) / 90); blit(ctx, HT_PIC.eclipse, (q.ms < 220 ? Math.floor(q.ms / 55) : f % 4) * 40, q.ms < 220 ? 0 : 40, 40, 40, Math.round(x) - 20 + (trembles ? f % 2 : 0), Math.round(y) - 14 - 20 + (home ? 0 : Math.round(Math.sin(q.ms * 0.006 + q.way[0] * 5)))); } }
}
function htIsLate(e, a, ms, k, over) {
  const K = htOf(), Q = HT_LATE, next = st => htEnter(e, a, st), all = htFor('lights_up') + Q.wakes; e.aim = a.st === 'lights_up' ? 90 : e.aim;
  switch (a.st) {
    case 'lights_up': K.mark ??= htDisc(e.x, e.y, Q.opens); K.mark.fill = ms / all; if (over) { K.lights = new HtLights(e); if (htFirst('lights')) cbLog('Small black suns stream out of his lantern. A blow puts them out; and when he calls them home, get away from him'); next('lights'); } break;
    case 'lights': if (K.mark) { K.mark.fill = Math.min(1, (all - Q.wakes + ms) / all); if (ms >= Q.wakes) { const M = K.mark; K.mark = null; htBlast(...M.at, 1); htLands('light', M, ...M.at, 4); } } if (K.lights.st === 'home') next('pulls'); break;
    case 'pulls': if (K.lights.st === 'burst') { K.lights = null; next('bursts'); } break;
    case 'bursts': if (over) htRests(e, a); break;
  }
}

// ---- at two fifths his armour bursts, and it grows light: they all send Lio theirs
function htBreaks(e, a, ms, k, over) {
  const K = htOf(), h = cb.hero; if (a.st === 'breaks') {
    e.aim = 90; if (ms >= 330 && !a.did) { a.did = true; vgShakes(8, 560); const x = e.x, y = e.y; new HtBits([x, y, 44], htRound(x, y, 62, 7), 640, 'breaks', { r: 30, kinds: [0, 2, 1, 3] }); new HtBits([x, y, 44], htRound(x, y, 124, 11), 1040, 'breaks', { r: 32, kinds: [2, 0, 1, 0] }); new HtBits([x, y, 44], htRound(x, y, 192, 16), 1440, 'breaks', { r: 32, kinds: [0, 3, 2, 1] }); cbLog('His armour bursts. And from all round the hall the Six Peoples send their light'); }
    if (over) { K.phase = 2; htEnter(e, a, 'bares'); } return;
  }
  if (!a.did && ms >= 180) { a.did = true; for (let i = 0; i < 6; i++) cbAt(cb.g + 110 * i, () => cb.throne?.on && hvFlight([i % 2 ? CB.R + 14 : CB.L - 14, 170 + 44 * (i >> 1)], [cb.hero.x, cb.hero.y + 24], i)); cbAt(cb.g + 760, () => { if (cb.throne?.on) { htState(2); htSky(2); ldSays(cb.hero.x, cb.hero.y - 54, 'NOW, LIO!', 900, true); hvSparks(cb.hero.x, cb.hero.y, 20, 4, 18, 40); } }); for (const m of K.mates) if (m.st === 'lost') m.found(); } if (over) htRests(e, a, 60);
}

// ---- No More Mornings: stroke upon stroke, and none of them has come down yet
class HtNet {                                          // for each place on the floor: how far it is from the middle of the nearest of them. Somewhere near Lio they leave a place free
  constructor(n, from) {
    const Q = HT_NET, G = htGrid(), h = cb.hero, [x, y] = from ?? [h.x, h.y]; let spot = null; for (let i = 0; i < 240 && !spot; i++) { const [ux, uy] = uv(Math.random() * 360), r = from ? 50 + Math.random() * 40 : 28 + Math.random() * 20, q = [x + ux * r, y + uy * r * HT_FLAT]; if (q[0] > CB.L + 34 && q[0] < CB.R - 34 && q[1] > HT_TOP + 50 && q[1] < 278 && lcFar(...q, h.x, h.y) < 96) spot = q; }
    this.spot = (spot ?? avKept([CB.L + 34, HT_TOP + 50, CB.R - 34, 278], x, y)).map(Math.round); const turn = Math.random() * 72, ways = Array.from({ length: Q.many[n] }, (_, i) => { const near = i < 5, [ux, uy] = uv(near ? turn + 72 * i : turn + 137.5 * i), off = Q.half + Q.free + (near ? Math.random() * 5 : 16 + (i - 5) * 0.618 % 1 * 180); return [this.spot[0] + ux * off, this.spot[1] + uy * off * HT_FLAT, ux, uy]; }); this.ways = ways.map((w, i) => ways[(i * 5 + 5) % ways.length] ?? w); if (new Set(this.ways).size < ways.length) this.ways = ways;
    Object.assign(this, { throne: 'net', ground: true, G, D: new Float32Array(G.w * G.h).fill(999), many: 0, fill: 0, landed: null, seen: '', ms: 0 }); bdAdd(this);
  }
  adds() { const w = this.ways[this.many++]; if (!w) return; const { G, D } = this, [px, py, nx, ny] = w; for (let j = 0, q = 0; j < G.h; j++) { const c = (G.y0 + j - py) / HT_FLAT * ny - px * nx; for (let i = 0; i < G.w; i++, q++) { const d = Math.abs((G.x0 + i) * nx + c); if (d < D[q]) D[q] = d; } } }
  holds(x, y) { const { G } = this, i = Math.round(x) - G.x0, j = Math.round(y) - G.y0; return i >= 0 && j >= 0 && i < G.w && j < G.h && this.D[j * G.w + i] <= HT_NET.half; }
  bursts() { this.landed = cb.g; this.ms = 0; }
  update(step) { this.ms += step; if (this.landed !== null && this.ms >= 380) this.until = cb.g; }
  draw(ctx) {
    const as = this.landed !== null ? 'b' + Math.min(5, Math.floor(this.ms / 64)) : `${this.many}/${Math.ceil(this.fill * 4)}`; if (as !== this.seen) { this.seen = as; this.paints(as); } if (this.c) ctx.drawImage(this.c, this.G.x0, this.G.y0);
  }
  paints(as) {
    const { G, D } = this, c = this.c ??= Object.assign(document.createElement('canvas'), { width: G.w, height: G.h }), p = this.p ??= c.getContext('2d'), im = this.im ??= p.createImageData(G.w, G.h), px = this.px ??= new Uint32Array(im.data.buffer), red = lcHue(0.878, 0.314, 0.227), hot = lcHue(0.965, 0.98, 1), pale = lcHue(0.745, 0.627, 0.98), violet = lcHue(0.44, 0.306, 0.8), deep = lcHue(0.24, 0.16, 0.48), black = lcHue(0.027, 0.02, 0.055), half = HT_NET.half;
    if (as[0] !== 'b') { const k = Math.ceil(this.fill * 4) / 4, in_ = half * k; for (let j = 0, q = 0; j < G.h; j++) for (let i = 0; i < G.w; i++, q++) { const d = D[q]; px[q] = d > half ? 0 : d < 0.8 ? hot : d < 1.9 ? violet : d > half - 1.5 || d < in_ && (i + j & 1) === 0 ? red : 0; } p.putImageData(im, 0, 0); return; }
    const n = +as[1], [core, rim, out] = [[0, half, half], [15, 18.5, half], [10.5, 13, 18], [6, 7.6, 11], [2.4, 3.4, 6], [0, 0.9, 2]][n], C = HT_CRUMBS; for (let j = 0, q = 0; j < G.h; j++) for (let i = 0; i < G.w; i++, q++) { let d = D[q]; if (d > half) { px[q] = 0; continue; } if (n) d += C[(j >> 1) * 61 + (i >> 1) & 1023] * 2.4 * n / 3; px[q] = d <= core ? black : d <= rim ? hot : d <= rim + 1.6 && n ? pale : d <= out ? n > 3 && (i + j & 1) ? 0 : d > out - 2 ? deep : violet : 0; } p.putImageData(im, 0, 0);
  }
}
const HT_CRUMBS = Float32Array.from({ length: 1024 }, (_, i) => slHash(i % 37 + 3, (i >> 3) + 5));
function htNoMornings(e, a, ms, k, over) {
  const K = htOf(), h = cb.hero, Q = HT_NET, next = st => htEnter(e, a, st), n = K.times, all = 120 + Q.many[n] * Q.each + 90;
  switch (a.st) {
    case 'net_up': htSees(e); if (over) next('gone'); break;
    case 'gone': {
      if (!a.did) { a.did = true; K.net = new HtNet(n, K.free); if (htFirst('net')) cbLog('He is gone, and stroke upon stroke lies in the air. When he sheathes his sword all of them burst: there is one place that they leave free'); } if (ms >= 166 && !e.away) { e.away = e.outside = true; htBursts(e.x, e.y - 34); } while (K.net.many < Q.many[n] && ms >= 120 + K.net.many * Q.each) { K.net.adds(); if (K.net.many % 3 === 1) vgShakes(1, 70); } K.net.fill = ms / (all + 602); if (ms < all) break;
      const [x, y] = K.net.spot, at = [-90, -60, -120, -30, -150, 0, 180, 45, 135, 90].map(d => { const [ux, uy] = uv(d); return [x + ux * 44, y + uy * 44 * HT_FLAT]; }).find(([px, py]) => px > HT_ROOM[0] && px < HT_ROOM[2] && py > HT_ROOM[1] && py < HT_ROOM[3]) ?? K.net.spot; [e.x, e.y] = at.map(Math.round); e.aim = bkSees(e, h.x, h.y); ssTurned(e); htBursts(e.x, e.y - 34); next('sheathes'); break;                                  // and there he stands, beside it
    }
    case 'sheathes': if (K.net && K.net.landed === null) K.net.fill = (all + ms) / (all + 602); if (ms >= 602 && !a.did) { a.did = true; const N = K.net; K.free = N.spot; N.bursts(); vgShakes(8, 460); const in_ = (x, y) => N.holds(x, y); htScatters(in_, ...N.spot); const [ux, uy] = lcFar(...N.spot, h.x, h.y) > 2 ? slAway(h.x, h.y, N.spot) : [0, 1]; htHarms('gash', in_, h.x - ux * 9, h.y - uy * 6); K.net = null; } if (over) next('sheathed'); break;
    case 'sheathed': if (over) next(++K.times < Q.many.length ? 'net_up' : 'unsheathes'); break;
  }
}

// ---- I'll Carry It: he brings the black sun down
class HtBlack {                                        // it comes nearer; and then it bounds after Lio, and each time sparks of it fly out
  constructor() { Object.assign(this, { throne: 'black', x: HT_SKY[0], y: HT_TOP + 6, z: 34, st: 'nears', ms: 0, n: 0, red: null, goal: null }); bdAdd(this); }
  sortY() { return this.y; }
  now(st) { this.st = st; this.ms = 0; }
  last() { return this.n >= HT_SUN.hops - 1; }
  sets() { const h = cb.hero, r = this.last() ? HT_SLAM : HT_SUN.r; this.from = [this.x, this.y, this.z]; const [x, y] = bdAhead(h, 170); this.goal = [Math.round(bdHeld(x, CB.L + 20, CB.R - 20)), Math.round(bdHeld(y, HT_TOP + 22, 290))]; this.red = htDisc(...this.goal, r); this.now('flies'); }
  left() { return HT_SUN.ms[this.n] - this.ms; }
  update(step) {
    const Q = HT_SUN; this.ms += step; if (this.st === 'nears') { if (this.ms >= 640) this.sets(); return; } if (this.st === 'lands') { if (this.ms >= 170) { this.n++; this.sets(); } return; } if (this.st !== 'flies') return; const k = Math.min(1, this.ms / Q.ms[this.n]), [x, y, z] = this.from; this.x = x + (this.goal[0] - x) * k; this.y = y + (this.goal[1] - y) * k; this.z = z * (1 - k) + 4 * Q.high * k * (1 - k); this.red.fill = k; if (k < 1) return;
    const M = this.red, last = this.last(), at = this.goal; this.red = null; this.z = 0; htBlast(...at, last ? 0 : 2); htLands('sun', M, ...at, last ? 10 : 6); new HtBits([...at, 20], htRound(...at, last ? 128 : 124, last ? 9 : Q.bits), 640, 'spark', { black: true }); if (last) { new HtBits([...at, 20], htRound(...at, 188, 14), 900, 'spark', { black: true }); htOnce('blacksun', 212, 188, 106, 134, 6, 85, ...at, { row: 2, ground: false }); this.until = cb.g; htOf().black = null; htSky('shuts'); htState(2); } else this.now('lands');
  }
  floor(ctx) { this.red?.draw(ctx); if (this.st !== 'nears') { const q = 1 - Math.min(1, this.z / 260); groundShadow(ctx, Math.round(this.x), Math.round(this.y), Math.round(46 * q), Math.round(20 * q)); } }
  draw(ctx) { const [f, row] = this.st === 'nears' ? [Math.min(3, Math.floor(this.ms / 160)), 3] : this.st === 'lands' ? [Math.min(2, Math.floor(this.ms / 57)), 1] : [Math.floor(this.ms / 80) % 4, 0], x = Math.round(this.x) - 106, y = Math.round(this.y - this.z) - 134, S = [HT_PIC.blacksun, f * 212, row * 188, 212, 188]; blit(ctx, ...S, x, y); if (cb.hero.y > this.y) return; const p = glPad('ht-sun', 212, 188); blit(p, ...S, 0, 0); cbShows(ctx, p.canvas, x, y, '#ffe9a8'); }          // (Lio's edge, behind it)
}
function htCarries(e, a, ms, k, over) {
  const K = htOf(), next = st => htEnter(e, a, st);
  switch (a.st) {
    case 'call_up': e.aim = 90; if (over) { K.black = new HtBlack(); htSky(3); htState(3); vgShakes(4, 500); if (htFirst('black')) cbLog('He brings the black sun down to carry it himself. It bounds after Lio; and where it stood it is morning'); next('calls'); } break;
    case 'calls': if (!K.black) next('carried'); else if (K.black.last() && K.black.st === 'flies' && K.black.left() <= 250) next('brings'); else htSees(e); break;
    case 'brings': if (over) next('carried'); break;
    case 'carried': if (over && !K.black) next('takes'); break;
  }
}

// ---- the end
function htLeads(e, step, to) {                        // Lio goes to him. True when he is there
  const o = htOf().lio, x = o.x, y = o.y + 2, dx = to[0] - x, dy = to[1] - y, d = Math.hypot(dx, dy); if (d < 1.5) { o.x = to[0]; o.y = to[1] - 2; return true; } const k = Math.min(1, 0.068 * step / d); o.x += dx * k; o.y += dy * k; dsHe('run', Math.floor(cb.g / 90) % 8, Math.atan2(dy, dx) * 180 / Math.PI); return false;
}
function htEndsSo(e, a, ms, step) {
  const K = htOf(), h = cb.hero, T = HT_ENDS_SO; if (!a.did) {
    a.did = true; cbLog('He goes down on his knee'); K.from = [e.x, e.y]; K.goal = avKept([CB.L + 80, 122, CB.R - 114, 238], e.x, e.y).map(Math.round); K.lio = { x: h.x, y: h.y - 2, cuts() {} }; Object.assign(h, { held: { by: K.lio, until: Infinity }, seq: null, slide: null, knock: null, toss: null, ride: null, hidden: null, mode: null, hurtAt: -1e9, busyUntil: cb.g }); cb.charging = cb.down = null; cb.queued = false; cb.combo = 0; e.stopUntil = 0;
    for (const m of K.mates) if (m.st === 'lost') m.found(); K.round = []; [...K.mates].sort((p, q) => p.x - q.x).forEach((m, i) => { K.round[m.who] = [K.goal[0] + HT_ROUND[i][0], K.goal[1] + HT_ROUND[i][1]]; });          // from the left to the right, or they would run through one another
    bdAdd({ throne: 'last', sortY: () => e.y, draw: ctx => htKneels(ctx, e, a) });
  }
  if (ms < 332) { const q = 1 - (1 - Math.min(1, ms / 300)) ** 2; [e.x, e.y] = [0, 1].map(i => Math.round(K.from[i] + (K.goal[i] - K.from[i]) * q)); e.aim = 90; } else e.away = true;
  if (ms >= T.sun && htFirst('sun')) { if (K.state !== 3 || K.sky[0] !== 3) htSky('breaks'); htState(3); vgShakes(3, 700); cbLog('And the black sun breaks'); } const by = K.lio.x < e.x + 16, there = ms > 500 && htLeads(e, step, by ? [e.x + 22, e.y + 17] : [e.x + 35, e.y + 3]) && !by; if (there) dsHe('idle', 0, 180); else if (ms > T.hand - 60) { a.g0 += step; return; }
  const says = (at, what, x, y, text, long, his = false) => { if (ms >= at && htFirst(what)) { ldSays(x, y, text, long, his, true); cbLog(`"${text[0] + text.slice(1).toLowerCase()}"`); } }; if (ms >= T.hand && htFirst('hand')) cbLog('He holds out his hand');
  says(T.warm, 'warm', e.x + 17, e.y - 82, 'YOUR HANDS ARE WARM.', 1000); says(T.warm + 1150, 'too', e.x + 17, e.y - 82, 'GRANDMA SAYS THAT TOO.', 900, true); says(T.mae, 'mae', e.x + 17, e.y - 82, "TELL MAE I'M SORRY.", 900); says(T.mae + 1050, 'home', e.x + 17, e.y - 82, "I'LL TELL HER YOU CAME HOME.", 900, true);
  if (ms >= T.light && cb.g >= (K.motes ?? 0) && ms < T.over - 500) { K.motes = cb.g + 190; hvFlight([e.x + Math.random() * 16 - 8, e.y + 22 - 40 * bdHeld((ms - T.light) / 1400, 0, 1)], [h.x, h.y + 24], 4); } if (ms >= T.light && htFirst('light')) { cbLog('From his feet up he turns to light'); hvSparks(e.x, e.y, 24, 4, 14, 26); } if (ms >= T.over) { h.held = h.seq = K.lio = null; cbKill(e, {}); }
}
function htKneels(ctx, e, a) {                         // from the front alone: down on his knee, he holds out his hand, it turns gold in him, and he is all light
  const ms = cb.g - a.g0, T = HT_ENDS_SO, at = (row, i) => blit(ctx, HT_PIC.end, i * 168, row * 128, 168, 128, Math.round(e.x) - 84, Math.round(e.y) - 108); if (ms < 332 || e.dead) return; groundShadow(ctx, Math.round(e.x), Math.round(e.y), 15, 5);
  if (ms < 332 + 6 * 105) at(0, Math.floor((ms - 332) / 105)); else if (ms < T.hand) at(1, Math.floor(ms / 200) % 4); else if (ms < T.hand + 6 * 110) at(2, Math.floor((ms - T.hand) / 110)); else if (ms < T.mae) at(2, 5); else if (ms < T.light) at(3, Math.floor(ms / 200) % 4); else if (ms < T.light + 1500) at(4, Math.floor((ms - T.light) / 150));
}

// ---- one step of a move; at its end he rests (gbStep)
const HT_WHO = {};                                     // which of them sees to a state
for (const [does, those] of [[htStrokesOn, ['runs', 'cut_up', 'cut', 'back_up', 'back', 'fall_up', 'fall', 'dawn_up', 'dawn']], [htComesAfter, ['throw_up', 'throw', 'stalks', 'punch_up', 'punch', 'waits', 'catches']], [htThrowsIt, ['climbs', 'tears', 'heaves', 'hurls', 'watches', 'draws']], [htHasEnough, ['whirl_up', 'whirls', 'swings', 'slams', 'tugs']], [htIsLate, ['lights_up', 'lights', 'pulls', 'bursts']], [htBreaks, ['breaks', 'bares']], [htNoMornings, ['net_up', 'gone', 'sheathes', 'sheathed']], [htCarries, ['call_up', 'calls', 'brings', 'carried']]]) for (const st of those) HT_WHO[st] = does;
function htStepOn(e, step) {
  const a = e.act, K = htOf(); if (!a.st) return; const ms = cb.g - a.g0, all = htFor(a.st), over = ms >= all, k = bdHeld(ms / all, 0, 1);
  switch (a.st) {
    case 'sits': htSits(e, a, ms, over); return;
    case 'unsheathes': case 'takes': if (over) htRests(e, a); return;                          // out of its sheath, or out of the floor: he has his sword in his hand again
    case 'comes': e.aim = 90; if (htStep(e, HT_DOWN, HT_PACE.walk * step) || over) { [e.x, e.y] = [e.x, e.y].map(Math.round); htRests(e, a, 60); } return;
    case 'centres': { const there = htStep(e, HT_MID, HT_PACE.run * step); if (!there) e.aim = bkSees(e, ...HT_MID); if (there || over) { [e.x, e.y] = [e.x, e.y].map(Math.round); htEnter(e, a, { enough: 'whirl_up', late: 'lights_up', carry: 'call_up' }[K.id]); } return; }
    case 'stands': htSees(e); if (over) htRests(e, a); return;
    case 'ends': htEndsSo(e, a, ms, step); return;
  }
  HT_WHO[a.st](e, a, ms, k, over, step);
}
function htPose(e, a, t = cb.g) {                      // which drawing of him is up: [action, drawing]
  const A = BOSSES[e.boss].anims, K = htOf(), bare = act => K.phase === 2 && A['b_' + act] ? 'b_' + act : act, loops = (act, ms) => { const q = bare(act), [, n, d] = A[q]; return [q, Math.floor(Math.max(0, ms) / d) % n]; }; if (!a?.st) return loops('idle', t - (e.since ?? 0)); const [, act, seen] = HT_OWN[a.st], ms = Math.max(0, t - a.g0);
  if (['comes', 'stalks'].includes(a.st)) return [bare(act), Math.floor(K.walked / HT_STRIDE.walk) % 8]; if (act === 'run') return [bare(act), Math.floor(K.walked / HT_STRIDE.run) % 6]; if (act === 'whirl') return ['whirl', ((Math.round(((K.lamp?.w ?? 0) * 180 / Math.PI - (e.view ?? 2) * 45) / 45) % 8) + 8) % 8];
  if (a.st === 'pulls') return ['home', Math.min(2, Math.floor(ms / 167))]; if (a.st === 'gone') return ['net', ms < 83 ? 0 : 1]; if (a.st === 'ends') return ['b_reel', Math.min(3, Math.floor(ms / 83))]; return seen ? [bare(act), seen[bdHeld(Math.floor(ms / htFor(a.st) * seen.length), 0, seen.length - 1)]] : loops(act, ms);
}

// ---- how it is seen
function htMark(e, k) {                                // in the drawing that is up: his left fist (0), the flame of his lantern, or the fist that holds its chain (1), his right fist (2), seen from his feet; null if one can't see it (art/handdrawn/hollow-keeper-marks.json)
  const K = htOf(); if (!e.up) return null; if (K.up !== e.up) { K.up = e.up; const [, act, d, f] = /^(\D+)(\d)\.(\d+)$/.exec(e.up), those = BOSSES[e.boss].marks[act][d].split(' '); K.word = those[Math.min(+f, those.length - 1)]; } const w = K.word.slice(k * 4, k * 4 + 4); return w[0] === '.' ? null : [+w.slice(0, 2) - 50, -w.slice(2)];
}
function htFloor(ctx) {                                // the hall, and what is on its floor: under everyone
  const K = cb.throne, e = K && htIt(); if (!K?.on || !e) return; htHall(ctx, K); htSun(ctx, K); for (const m of K.marks) m.draw(ctx); K.mark?.draw(ctx); for (const o of cb.objs) if (o.throne === 'bits' && o.mark.landed === null && o.ms >= 0) o.mark.draw(ctx); K.sword?.floor(ctx); K.lights?.floor(ctx); K.black?.floor(ctx);
}

// ---- the demo's Lio: out of whatever is red, and the rest of the time at him; and past whoever has been left in the dark
function htBot(h) {
  const K = cb.throne, e = K && htIt(); if (!K?.on || !e || e.dead) return false; const B = K.bot, st = htAct(e)?.st ?? 'rest', melee = cbMelee(), back = !!cbMoves().step.backwards, still = () => { cb.move = [0, 0]; return true; }, may = () => cb.steps > 0 && cb.g - cb.lastStep > 300, shut = (x, y) => blocked(x, y, 4) || x < CB.L + 13 || x > CB.R - 13 || y > 294 || y < HT_TOP + 9;
  const flying = cb.objs.filter(o => o.throne === 'crescent' && o.until > cb.g), reds = [K.mark, K.sword?.red, K.black?.red, K.net, K.lights?.red, ...cb.objs.filter(o => o.throne === 'bits' && o.ms >= 0 && o.until > cb.g).map(o => o.mark)].filter(m => m && m.landed === null), soon = (o, x, y) => { const dx = x - o.from[0], dy = (y - o.from[1]) / HT_FLAT, on = dx * o.way[0] + dy * o.way[1] - o.at; return on > -26 && on < 150 && Math.abs(dx * o.way[1] - dy * o.way[0]) <= HT_WIDE + 3; };
  const lit = (x, y) => !!K.lights?.all.some(q => { const [px, py] = K.lights.at(q), d = lcFar(px, py, x, y); return d < 19 || K.lights.st === 'home' && d < 60 && ((x - px) * -q.way[0] + (y - py) / HT_FLAT * -q.way[1]) > 0 && Math.abs((x - px) * q.way[1] - (y - py) / HT_FLAT * q.way[0]) < 14; }), red = (x, y) => reds.some(m => m.holds(Math.round(x), Math.round(y))) || flying.some(o => soon(o, x, y)) || !!K.spiral?.comes(x, y, 620) || lit(x, y);
  const dash = (x, y) => { if (back) { h.aim = Math.atan2(-y, -x) * 180 / Math.PI; h.face = dirOf8(h.aim); cb.move = [0, 0]; } else cb.move = bdUnit(x, y); cbStep(); return true; };
  const flees = late => {
    let best = null, least = 1e9; if (B.goal && cb.g < B.goal[2] && !shut(B.goal[0], B.goal[1]) && !red(B.goal[0], B.goal[1])) { best = B.goal; least = Math.hypot(best[0] - h.x, best[1] - h.y); }
    for (let r = 4; r <= 204 && !best; r += r < 60 ? 4 : 8) for (let i = 0; i < 24; i++) { const [ux, uy] = uv(i * 15), x = h.x + ux * r, y = h.y + uy * r; if (shut(x, y) || red(x, y)) continue; const d = r + (Math.abs(x - e.x) < 14 && Math.abs(y - e.y) < 9 ? 12 : 0); if (d < least) { least = d; best = [x, y, cb.g + 380]; } }
    if (!best) return still(); B.goal = best; cb.move = bdUnit(best[0] - h.x, best[1] - h.y); return late && least > 11 && may() ? dash(best[0] - h.x, best[1] - h.y) : true;
  };
  if (['sits', 'ends'].includes(st) || h.held) return still(); if (red(h.x, h.y)) return flees(flying.some(o => soon(o, h.x, h.y)) || lit(h.x, h.y) || !!K.spiral?.comes(h.x, h.y, 170) || reds.some(m => m.fill > 0.6 && m.holds(Math.round(h.x), Math.round(h.y)))); const to = (x, y) => { const [ux, uy] = bdUnit(x - h.x, y - h.y); if (red(h.x + ux * 9, h.y + uy * 9)) return still(); cb.move = [ux, uy]; return true; };
  const lost = K.mates.filter(m => m.st === 'lost').sort((p, q) => dist(p, h) - dist(q, h))[0]; if (lost && (e.away || e.outside || dist(lost, h) < 80 && K.line.length < 3)) return to(lost.x, lost.y); if (e.away || e.outside) return still(); if (dist(h, e) <= (melee ? 34 : 112) + (e.r || 0)) return false; const [ux, uy] = bdUnit(e.x - h.x, e.y - h.y); return red(h.x + ux * 9, h.y + uy * 9) ? still() : false;
}
