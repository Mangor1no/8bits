// Keeper of the Light preview page: the Hollow Keeper's moves at the Hollow Gate (Chapter 21). He is the knight of Chapter 12, nine chapters later. He went to that gate alone, and what waited there he
// took on his own shoulders: he carries the whole Night, and it breaks him. The one rule: what breaks off his load has two footprints under it. Whoever stands in them as it comes down has it on his
// own back, and with the next blow he has it back: under one he staggers, under two he goes down on his knee. What nobody catches is smashed, and leaves a pool. And all of it is one Night: in him, in
// the pieces, in the pools and in the gate are the same stars, and they stand still, whatever goes by in front of them. So what he does in one place he does in all of them. The same moves as in the
// game, with its measures (game/scripts/actors/hollow_keeper.gd, burden.gd; pictures: art/src/handdrawn/hollowkeeper/). Lio walks here at 64 px a second, there at 76: so whatever he has to walk out
// of, or to, takes its time here, and what comes after him is slower, by as much. The footprints, the rings and the black fire are those of his lessons (combat-knight.js); what it shares with other
// fights is in combat-bedtime.js, combat-mirrors.js, combat-troll.js, combat-scorpion.js and combat-vanguard.js. Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const KG_SHAPES = ['piecesofnight', 'blackflare', 'hollowgate', 'heavystep', 'carrythis'];
const KG_PIC = Object.fromEntries(['ground', 'stars', 'shard', 'smash', 'pool', 'blade', 'load', 'helm', 'page', 'word'].map(k => [k, `enemies/keeper-21-${k}.png`])), KG_LENT = ['feet', 'ring', 'flare', 'flame', 'clang'].map(k => BK_PIC[k]);
// his states: ms in the first and in the second half, the action, and which of its drawings are up over that time (null: it loops, or has a way of its own: kgPose)
const KG_OWN = {
  waits: [700, 700, 'idle', [0]], emerges: [1250, 1250, 'walk', null], answers: [1250, 1250, 'idle', null], walks: [1780, 1780, 'walk', null],
  shrug_up: [792, 689, 'shrug_windup', [0, 1, 2, 2]], shrugs: [415, 415, 'shrug', [0, 1, 2, 3, 4]], cut_up: [784, 665, 'cut_windup', [0, 1, 2, 2]], cuts: [415, 415, 'cut', [0, 1, 2, 3, 4]],
  stab_up: [1069, 855, 'stab_windup', [0, 1, 2, 2, 2]], stabs: [332, 332, 'stab', [0, 1, 2, 3]], pulls: [420, 340, 'stab', [3]], sticks: [1781, 1603, 'stab', [3, 3, 2, 3, 3, 2, 3, 3]],                    // (there was no dark to put it into)
  step_up: [641, 570, 'shrug_windup', [0, 1, 2]], steps: [420, 420, 'kneel', [0, 1, 1, 0]], reels: [831, 760, 'reel', [0, 1, 1, 2, 2, 3, 3]], gives_way: [334, 334, 'kneel', [0, 1]], kneels: [2731, 2613, 'kneel', null],
  splits: [913, 913, 'split', [0, 0, 1, 2, 3, 4, 5, 5, 6, 6, 7]], looks: [1500, 1500, 'idle', null], speaks: [1300, 1300, 'idle', null],
  goes: [3088, 3088, 'walk', null], lift_up: [793, 793, 'lift_windup', [0, 1, 2, 3]], lifts: [2078, 2078, 'lift', null], falls: [415, 415, 'fell', [0, 1, 2, 3, 4]], lies: [2731, 2731, 'kneel', null],
  end_goes: [3000, 3000, 'walk', null], end_breaks: [668, 668, 'burst', [0, 1, 2, 3]], end_waits: [9000, 9000, 'burst', null], end_floods: [1300, 1300, 'burst', null], end_lamp: [668, 668, 'lamp_windup', [0, 1, 2, 3]],
  end_swings: [1743, 1743, 'lamp', null], end_black: [2900, 2900, 'lamp', [3]], end_page: [2300, 2300, 'lamp', [3]], end_gate: [1500, 1500, 'lamp', [3]],
};
const KG_STEP = 83, KG_TREADS = 99, KG_FLAT = 0.5;                                                                          // ms: a drawing; and one of his walk, as slowly as he goes here; so flat lie the pools, and the blades over them (rings, footprints and cuts: BK_FLAT)
const KG_SCENES = ['waits', 'emerges', 'splits', 'looks', 'speaks'], KG_DOWN = ['gives_way', 'kneels', 'lies', 'falls'];     // (there he can't be hurt); there he is down already
const KG_TURNS = [['shrug', 'cut', 'shrug', 'stab'], ['lift', 'shrug', 'stab', 'shrug', 'cut']];                            // in turn; and in the second half
const KG_OPEN = { reels: 1.25, sticks: 1.5, gives_way: 1.6, kneels: 1.6, lies: 1.5, pulls: 1.25 }, KG_GIVES = [0.022, 0.055];           // so much a blow does then; of his HP: one piece, two
const KG_LEAST = [0.6, 0.25];                                                                                              // of his HP: and there is a face; and it is over
const KG_PIECES = { many: [2, 3], first: [1600, 1485], next: [855, 760], near: [15, 22], away: [38, 52], ring: 26, calls: 1305, seen: [380, 420], high: 250, last: 2256 };           // ms: so long the first of them takes to come down, and each of the others after it; px: so far from Lio the first one falls, over the ground (he is in its ring, but not in its footprints), and the others from each other; ms: so long before it falls the footprints call him; so long one sees it go, and come
const KG_FALLS = [16, 106, 224, 290], KG_ROOM = [30, 120, 210, 284], KG_MIDDLE = [120, 190], KG_GATE = [66, 94, 108, 60], KG_TOP = 54;           // where something can fall; where he stands; black stone, and how far one can go up
const KG_POOL = { lasts: 15440, most: 6, near: 20 }, KG_CUT = { r: 54, half: 60 }, KG_STICKS = { far: 26, r: 22 }, KG_STEPS = { r: 46, hugs: 34, after: 1425, apart: 6175 }, KG_CLOSE = 62, KG_FAR = 118;
const KG_BLADE = { reach: 84, half: 9, ms: [60, 83, 83, 260, 83] }, KG_WAVE = { fast: 0.194, half: 9, told: 499, turn: 499, from: 44 };           // its point, all of it, a little further, there it stands, back it goes; px a ms, over the ground; ms: so long its line lies there; from one pool to the next
const KG_WALKS = 0.0303, KG_BESIDE = 27, KG_HOLE = 15, KG_MOST = 2, KG_BACK = 140;                                          // px a ms, as his feet are drawn; px: beside him, and so wide is the one place; so much Lio can carry; ms: so long it flies home
const KG_UP = [[22, 25, 26, 25, 22, 18, 17, 18], [18, 19, 20, 19, 18, 17, 17, 17]];                                         // px over his feet, in each view, one or two: what is behind his back lies higher in the picture as he faces us
const KG_HARM = { piece: 36, cut: 45, wave: 32, blade: 45, stab: 41, step: 27, night: 59 }, KG_BLOWS = { piece: [36, 0], cut: [60, 0], wave: [42, 0], blade: [48, 0], stab: [48, 0], step: [78, 0], night: [0, 34] };          // how far, and how high, it throws Lio
const KG_SIX = [[-50, -46], [50, -46], [86, 0], [50, 46], [-50, 46], [-86, 0]];                                             // six pairs of footprints, round one light (and none of them behind his back: there nobody would see it)
const KG_LETTERS = "ACDEFGHIKLMNOPRSTUVWY.,?'-!", KG_LONG = [5, 4, 5, 4, 4, 5, 5, 1, 4, 4, 5, 5, 5, 4, 4, 4, 5, 5, 5, 5, 5, 1, 2, 4, 1, 2, 1];
const KG_SKY = { passes: 300, beats: 640, goes: 240 }, KG_DUSK = { takes: 900, most: 270, small: 44, none: -20 };           // ms: it goes by a px; ms: a drawing; and as the stars go out; px: how far one sees
const KG_FACES = ['right', 'down-right', 'down', 'down-left', 'left', 'up-left', 'up', 'up-right'], KG_CUTS = new Map(), KG_TILES = [];

const kgOf = () => cb.burden ??= { on: false, half: 0, bare: false, turn: 0, twice: false, way: 0, near: 0, stepped: -1e9, said: 0, load: 0, had: -1e9, hit: 0, gone: 1, out: null, empty: false, goal: KG_MIDDLE, ban: null, place: null, caught: false, marks: [], pools: [], halves: [], comes: [], flood: null, dusk: null, leaf: null, lio: null, sees: null, wants: 1 };
const kgIt = () => cb.enemies.find(o => o.boss && BOSSES[o.boss].burden);
const kgAct = e => e?.act?.kind === 'burden' ? e.act : null;
const kgMove = id => gbAbility(BOSSES[kgIt().boss], id);
const kgAll = kind => cb.objs.filter(o => o.burden === kind && o.until > cb.g);
const kgFor = st => KG_OWN[st][kgOf().half];                                                                               // ms: so long that takes him now
const kgKept = (x, y, [x0, y0, x1, y1] = KG_FALLS) => [Math.round(bdHeld(x, x0, x1)), Math.round(bdHeld(y, y0, y1))];
const kgHere = e => !e.dead && !e.scripted && !KG_SCENES.includes(kgAct(e)?.st);
const kgLeast = e => Math.round(e.max * KG_LEAST[kgOf().half]);
const kgRoom = (x, y, pad) => y - pad >= (pad ? KG_TOP : 40);                                                               // (inArena) nobody goes further than the gate; what is shot does (it asks without a pad: cbShotStep)
const kgOn = (e, x, y) => ({ x: bdHeld(x, e.x - 15, e.x + 15), y: bdHeld(y, e.y - 6, e.y + 6) });                          // where a blow meets him (nearOn)
const kgWay = (dx, dy, flat = BK_FLAT) => (Math.round(Math.atan2(dy / flat, dx) * 8 / Math.PI) + 16) % 16;                 // of sixteen, over the ground
const kgShoulders = e => { const [ux, uy] = uv((e.view ?? 2) * 45); return [e.x - ux * 10, e.y - 62 - uy * 5]; };
const kgMark = (m, piece = false) => { m.piece = piece; kgOf().marks.push(m); return m; };

// ---- one looks through him into the Night. A window has an alpha of one half in his sheets, and nothing else has
function kgCut(path, sx, sy, w, h) {                   // one drawing in two: what is solid, and its windows. (Drawn onto itself, a half is nothing after four times, or all of it)
  const key = path + sx + '.' + sy, had = KG_CUTS.get(key); if (had) { KG_CUTS.delete(key); KG_CUTS.set(key, had); return had; } if (!ready(img(path))) return null;
  const cut = how => { const q = Object.assign(document.createElement('canvas'), { width: w, height: h }).getContext('2d'); q.imageSmoothingEnabled = false; blit(q, path, sx, sy, w, h, 0, 0); q.globalCompositeOperation = how; for (let i = 0; i < 4; i++) q.drawImage(q.canvas, 0, 0); return q; };
  const solid = cut('destination-in').canvas, hole = cut('source-over'); hole.globalCompositeOperation = 'destination-out'; hole.drawImage(solid, 0, 0); const res = { solid, hole: hole.canvas }; KG_CUTS.set(key, res);
  if (KG_CUTS.size > 96) { const [old, q] = KG_CUTS.entries().next().value; KG_CUTS.delete(old); q.solid.width = q.hole.width = 0; } return res;                // (the one that nobody has asked for the longest)
}
function kgSky(p, x, y, w, h, t, out) {                // the stars as they stand there in the picture: they go by, very slowly, and at the end they go out
  const f = out === null ? Math.floor(t / KG_SKY.beats) % 2 : Math.min(5, 2 + Math.floor((t - out) / KG_SKY.goes)); if (!KG_TILES[f] && ready(img(KG_PIC.stars))) { const q = Object.assign(document.createElement('canvas'), { width: 256, height: 256 }).getContext('2d'); blit(q, KG_PIC.stars, f * 256, 0, 256, 256, 0, 0); KG_TILES[f] = q.createPattern(q.canvas, 'repeat'); }
  const dx = x + Math.floor(t / KG_SKY.passes) % 256; p.setTransform(1, 0, 0, 1, -dx, -y); p.fillStyle = KG_TILES[f] ?? '#0c091c'; p.fillRect(dx, y, w, h); p.setTransform(1, 0, 0, 1, 0, 0);
}
function kgSees(ctx, path, sx, sy, w, h, x, y, [ax, ay] = [x, y], t = cb.g, out = cb.burden?.out ?? null) {                 // (blit) ax, ay: where that is in the picture
  const c = kgCut(path, sx, sy, w, h); if (!c) return; const p = glPad(`kg${w}.${h}`, w, h); p.drawImage(c.hole, 0, 0); p.globalCompositeOperation = 'source-in'; kgSky(p, Math.round(ax), Math.round(ay), w, h, t, out); p.globalCompositeOperation = 'source-over'; p.drawImage(c.solid, 0, 0); ctx.drawImage(p.canvas, 0, 0, w, h, Math.round(x), Math.round(y), w, h);
}

// ---- blows
function kgHarms(move, inside, x, y) {                 // x, y: where from. Whoever is hit lets go of what he carries
  const K = kgOf(), e = kgIt(), h = cb.hero; if (cb.g < K.hit || h.held || ssAloft(h) || !e || !kgHere(e)) return false;
  const A = kgMove({ piece: 'shrug', cut: 'cut', wave: 'cut', blade: 'stab', stab: 'stab', step: 'step', night: 'lift' }[move]), got = ssHarms(move, A.name, KG_HARM[move], inside, x, y, e, KG_BLOWS); if (got) K.hit = cb.g + (got === 'hurt' ? 600 : 160); if (got === 'hurt') kgDrops(h); return got;
}
function kgHurt(e, h, notes) {                         // a blow on him (cbHit)
  if (!cb.burden || !BOSSES[e.boss]?.burden || h.own) return; const st = kgAct(e)?.st, k = KG_OPEN[st]; if (!k) return;
  h.dmg = Math.max(1, Math.round(h.dmg * k)); notes.push(KG_DOWN.includes(st) ? `ON HIS KNEE: +${Math.round(k * 100 - 100)}%` : st === 'sticks' ? 'HIS SWORD IS STUCK: +50%' : 'OPEN: +25%');
}
function kgHad(e, h) {                                 // and after it (or after anything else that takes HP from him): what Lio had on his back goes home; and he has two ends
  const K = kgOf(), least = kgLeast(e); e.hp = Math.max(e.hp, least); if (!K.on || e.scripted) return; if (h && !h.own && K.load > 0) kgHasItBack(e); if (e.hp > least || !kgHere(e)) return; if (K.half) kgEnds(e); else kgSplits(e);
}
function kgHasItBack(e) {
  const K = kgOf(), h = cb.hero, n = K.load, st = kgAct(e)?.st, much = Math.min(Math.round(e.max * KG_GIVES[n - 1]), e.hp - kgLeast(e)); K.load = 0; for (let i = 0; i < n; i++) kgHome(e, h.x, h.y - 20 - 8 * i, i, i * 70);
  if (much > 0) { e.hp -= much; cb.nums.push({ v: much, x: e.x + Math.random() * 8 - 4, y: e.y - 68, g0: cb.g, el: 'gold', big: true }); } vgShakes(2 + 2 * n, 160 + 100 * n); cbLog(n > 1 ? 'He has both of them back, and goes down on his knee' : 'He has it back'); if (KG_DOWN.includes(st)) return;
  if (n > 1) { kgBreaksOff(e); kgInto(e, 'gives_way'); } else if (!['lift_up', 'lifts', 'cuts', 'stabs', 'steps'].includes(st)) { kgBreaksOff(e); kgInto(e, 'reels'); }
}
function kgCarries(h) { const K = kgOf(); if (K.load >= KG_MOST) return false; K.load++; K.had = cb.g; h.inv = Math.max(h.inv, cb.g + 260); cbLog(K.load > 1 ? 'You have caught that, too: that is as much as one can carry' : 'You have caught it: it is on your back'); return true; }           // Lio stood where he should. For a third one there is no room
function kgDrops(h) { const K = kgOf(), n = K.load; K.load = 0; for (let i = 0; i < n; i++) { const x = h.x + (n > 1 ? -11 + 22 * i : 0), y = h.y + 5 * i; kgSmash(x, y); kgPool(x, y); } }

// ---- what it is made of
function kgFeet(x, y, way) {                           // where to stand. A ring closes round them as it comes (left: ms to it)
  const o = { burden: 'feet', x: Math.round(x), y: Math.round(y), left: null, stood: -1e9, gone: null, holds: (px, py) => lcFar(o.x, o.y, px, py) <= BK_FEET, took: () => cb.g - o.stood <= BK_LATE };
  o.ends = good => { if (o.gone === null) { o.gone = cb.g; o.until = good ? cb.g + 260 : cb.g; } }; o.update = () => { if (o.gone === null && !cb.hero.held && o.holds(cb.hero.x, cb.hero.y)) o.stood = cb.g; };
  o.paint = ctx => {
    const ms = o.left?.() ?? -1; if (o.gone === null && ms > 0 && ms < BK_LEAD) blit(ctx, BK_PIC.ring, bdHeld(7 - Math.floor(ms * 8 / BK_LEAD), 0, 7) * 64, 0, 64, 44, o.x - 32, o.y - 22);
    blit(ctx, BK_PIC.feet, (o.gone !== null || o.left && cb.g - o.stood < 40 ? 3 : o.left ? 1 + Math.floor(cb.g / 150) % 2 : 0) * 40, way * 28, 40, 28, o.x - 20, o.y - 14);
  }; return bdAdd(o);
}
class KgPiece {                                        // up it goes, out of the picture, and down again; and there it says where it will fall, and where one has to stand
  constructor(e, x, y, kind, ms) { [x, y] = [Math.round(x), Math.round(y)]; const [fx, fy] = kgShoulders(e); Object.assign(this, { burden: 'piece', x, y, kind, from: [fx - x, fy - y], born: cb.g, due: cb.g + ms }); this.mark = kgMark(avDisc(x, y, KG_PIECES.ring), true); this.feet = kgFeet(x, y, glDir(angTo(this, e))); bdAdd(this); }
  sortY() { return this.y; }
  goes() { this.until = cb.g; this.mark.off = true; this.feet.ends(false); kgSmash(this.x, this.y, true); }                 // (he can't be hurt by it any more)
  update() {
    const t = cb.g, h = cb.hero; if (t >= this.due - KG_PIECES.calls) this.feet.left ??= () => this.due - cb.g; this.mark.fill = bdHeld((t - this.born) / (this.due - this.born), 0, 1); if (t < this.due) return;
    const took = !h.held && this.feet.took() && kgCarries(h); this.until = t; this.mark.landed = t; this.feet.ends(took); if (took) { bkClang(h.x, h.y - 26); vgShakes(3, 180); return; }
    kgSmash(this.x, this.y); vgShakes(3, 200); kgPool(this.x, this.y); kgHarms('piece', (x, y) => this.mark.holds(Math.round(x), Math.round(y)), this.x, this.y);
  }
  draw(ctx) {
    const Q = KG_PIECES, on = cb.g - this.born, left = this.due - cb.g, goes = on < Q.seen[0], k = goes ? on / Q.seen[0] : bdHeld(1 - left / Q.seen[1], 0, 1); if (left < 900) groundShadow(ctx, this.x, this.y, ...[[4.5, 2.5], [9.5, 4.5], [14.5, 6.5]][bdHeld(2 - Math.floor(left / 300), 0, 2)]); if (!goes && left >= Q.seen[1]) return;
    const x = goes ? this.from[0] * (1 - 0.4 * k) : 10 * (1 - k), y = goes ? this.from[1] - Q.high * k * k : -8 - Q.high * (1 - k * k); kgSees(ctx, KG_PIC.shard, Math.floor(on / KG_STEP) % 8 * 52, this.kind * 48, 52, 48, this.x + x - 26, this.y + y - 26);
  }
}
function kgSmash(x, y, small = false, over = false) { const g0 = cb.g - (small ? 4 * 66 : 0); x = Math.round(x); y = Math.round(y); bdAdd({ burden: 'smash', y, over, until: g0 + 8 * 66, draw: ctx => kgSees(ctx, KG_PIC.smash, Math.min(7, Math.floor((cb.g - g0) / 66)) * 112, 0, 112, 72, x - 56, y - 46) }); }          // nobody was there. (small: only its splinters)
function kgPool(x, y, own = 0) {                       // a hole in the ground, with the sky in it. own: he puts his sword into that one, and nothing comes out of it
  const K = kgOf(), Q = KG_POOL; if (own) { K.pools.push({ x: Math.round(x), y: Math.round(y), row: 0, own: true, born: cb.g, ends: cb.g + own }); return; } [x, y] = kgKept(x, y); const there = kgPools(), q = there.find(q => ssFar(x, y, q.x, q.y) < Q.near); if (q) { q.ends = cb.g + Q.lasts; return; }
  if (there.length >= Q.most) there[0].ends = cb.g; K.pools.push({ x, y, row: there.length % 2, born: cb.g, ends: cb.g + Q.lasts });
}
const kgPools = () => kgOf().pools.filter(p => !p.own && p.ends > cb.g);                                                    // those that are open, the oldest first
const kgPoolShown = p => { const ms = cb.g - p.born, late = cb.g - p.ends; return late >= 0 ? 8 + Math.floor(late / 100) : ms < 4 * KG_STEP ? Math.floor(ms / KG_STEP) : 4 + Math.floor((ms - 4 * KG_STEP) / 190) % 4; };
class KgBlade {                                        // one stroke, and it comes out of every one of them
  constructor(p, x, y, ms) { const Q = KG_BLADE, way = kgWay(x - p.x, y - p.y, KG_FLAT), [ux, uy] = ssToward(way * 22.5); Object.assign(this, { burden: 'blade', x: p.x, y: p.y, way, told: cb.g, due: cb.g + ms, f: -1, done: false }); this.mark = kgMark(Object.assign(ssPath(p.x, p.y, p.x + ux * Q.reach, p.y + uy * Q.reach, Q.half), { red: null })); bdAdd(this); }
  sortY() { return this.y; }
  callsOff() { if (cb.g < this.due) { this.until = cb.g; this.mark.off = true; } }
  update() {
    let ms = cb.g - this.due, f = 0; const M = this.mark, Q = KG_BLADE.ms; if (ms < 0) { M.fill = 1 + ms / (this.due - this.told); return; } while (f < Q.length && ms >= Q[f]) ms -= Q[f++]; if (f >= Q.length) { this.until = cb.g; return; }
    this.f = f; if (f >= 1 && !this.done) { this.done = true; M.landed = cb.g; kgHarms('blade', (x, y) => M.holds(Math.round(x), Math.round(y)), this.x, this.y); }
  }
  draw(ctx) { if (this.f >= 0) kgSees(ctx, KG_PIC.blade, this.way * 216, this.f * 140, 216, 140, this.x - 108, this.y - 74); }
}
class KgWave {                                         // the Flare Slash. It isn't gold any more. (Lio's is, once)
  constructor(x, y, tx, ty, ms, gold = false) {
    const way = kgWay(tx - x, ty - y), [ux, uy] = bkToward(way * 22.5); Object.assign(this, { burden: 'wave', x, y, way, ux, uy, born: cb.g + ms, told: cb.g, gold, harmless: gold, mark: null });
    if (!gold) { const far = Math.min(...[[ux, x, 0, 240], [uy, y, 44, 304]].map(([u, at, lo, hi]) => Math.abs(u) > 0.001 ? Math.max(0, ((u > 0 ? hi : lo) - at) / u) : 400)); this.mark = kgMark(kgDotted(x, y, x + ux * far, y + uy * far)); } bdAdd(this);
  }
  sortY() { return this.y; }
  callsOff() { if (cb.g < this.born) { this.until = cb.g; if (this.mark) this.mark.off = true; } }
  update(step) {
    if (cb.g < this.born) return; if (this.mark && this.mark.landed === null) this.mark.landed = cb.g; const px = KG_WAVE.fast * (this.gold ? 1.5 : 1) * step, near = (x, y) => lcFar(x, y, this.x, this.y) < 11; this.x += this.ux * px; this.y += this.uy * px;
    if (!this.harmless && near(cb.hero.x, cb.hero.y)) this.harmless = !!kgHarms('wave', near, this.x - this.ux * 8, this.y - this.uy * 8); if (this.x < -26 || this.x > 266 || this.y < 18 || this.y > 330) this.until = cb.g;
  }
  draw(ctx) { if (cb.g >= this.born) bkCrescent(ctx, this.x, this.y, [this.ux, this.uy], this.gold); }
}
function kgDotted(x0, y0, x1, y1, half = KG_WAVE.half) {                                                                    // the way that it will take
  const n = Math.hypot(x1 - x0, y1 - y0), dx = x1 - x0, dy = (y1 - y0) / BK_FLAT, long = Math.hypot(dx, dy) || 1, M = { fill: 0, landed: null, holds: (x, y) => { const px = x - x0, py = (y - y0) / BK_FLAT, s = (px * dx + py * dy) / long; return s >= 0 && s <= long && Math.abs(px * dy - py * dx) / long <= half; } };
  M.draw = ctx => { ctx.fillStyle = M.landed === null ? LC_RED : LC_WHITE; for (let i = 0; i < n; i++) if (i % 6 < 3) ctx.fillRect(Math.round(x0 + (x1 - x0) * i / n), Math.round(y0 + (y1 - y0) * i / n), 1, 1); }; return M;
}
function kgFan(x, y, r, deg, half) {                   // his blade's sweep, over the ground as it lies here (at his very feet nobody is safe)
  return avMark([x - r, y - r * BK_FLAT, x + r, y + r * BK_FLAT], (px, py) => { const d = lcFar(x, y, px, py); return d <= r && (d <= 9 || Math.abs(angDiff(Math.atan2((py - y) / BK_FLAT, px - x) * 180 / Math.PI, deg)) <= half); }, (px, py, k) => lcFar(x, y, px, py) <= r * k);
}
function kgBan(x, y) {                                 // all of the field, but for one place: from the edges in. The sky and the gate stay as they are
  let shown = -1, pad = null; const top = 46, tall = 258, M = { fill: 0, landed: null, holds: (px, py) => lcFar(x, y, px, py) > KG_HOLE };
  M.draw = ctx => {
    if (M.landed !== null) return; const k = Math.ceil(bdHeld(M.fill, 0, 1) * 5) / 5, p = glPad('kg-ban', 240, tall);
    if (k !== shown) {
      shown = k; pad ??= p.createImageData(240, tall); const px = new Uint32Array(pad.data.buffer), red = lcHue(224 / 255, 80 / 255, 58 / 255), line = KG_HOLE + 2.6, front = KG_HOLE + (1 - k) * 240;
      for (let j = 0, i = 0; j < tall; j++) for (let q = 0; q < 240; q++, i++) { const gy = j + top, far = lcFar(x, y, q, gy), stone = q >= 69 && q <= 173 && gy <= 93; px[i] = !stone && far >= KG_HOLE && (far < line || far > front && (q + gy) % 2 === 0 && (far < front + 9 || gy % 2 === 0)) ? red : 0; }
    }
    p.putImageData(pad, 0, 0); ctx.drawImage(p.canvas, 0, 0, 240, tall, 0, top, 240, tall);
  }; return M;
}
function kgHome(e, x, y, kind, late) {                 // it goes back to him whose it is, and it is gold
  const g0 = cb.g + late, o = { burden: 'home', over: true, until: g0 + KG_BACK + 200, lit: -1, there: false }, at = k => [x + (e.x - x) * k, y + (e.y - 52 - y) * k];
  o.update = () => { const ms = cb.g - g0, k = bdHeld(ms / KG_BACK, 0, 1); if (ms < 0) return; const [px, py] = at(k), n = Math.floor(ms / 26); if (n > o.lit && k < 1) { o.lit = n; bkOnce('flame', 20, 32, 10, 28, 6, 1, 75, px, py + 8, 0, true); } if (k >= 1 && !o.there) { o.there = true; bkClang(e.x, e.y - 52); kgSmash(e.x, e.y - 44, true, true); } };
  o.draw = ctx => { const ms = cb.g - g0; if (ms < 0 || o.there) return; const [px, py] = at(bdHeld(ms / KG_BACK, 0, 1)); kgSees(ctx, KG_PIC.shard, Math.floor(ms / 40) % 8 * 52, kind * 48, 52, 48, px - 26, py - 26); }; bdAdd(o);
}
function kgLoad(ctx) {                                 // what Lio has on his back: one, or two
  const K = kgOf(), h = cb.hero; if (!K.load || h.hidden && cb.g >= h.hidden.from && cb.g < h.hidden.to) return; const ms = cb.g - K.had, d = Math.max(0, KG_FACES.indexOf(h.face)), dy = (ms < 70 ? 4 : ms < 140 ? 2 : 0) + (h.moving ? Math.floor(cb.g / 180) % 2 : 0) - KG_UP[K.load - 1][d];
  kgSees(ctx, KG_PIC.load, d * 56, (K.load - 1) * 44, 56, 44, h.x - 28, h.y + dy - 30);
}
function kgSays(x, y, text, holds = 1000, theirs = false) {                                                                // letter by letter; theirs: that is not him
  for (const o of kgAll('words')) o.until = cb.g; let w = 0; const at = [...text].map(c => { const q = w; w += c === ' ' ? 4 : KG_LONG[KG_LETTERS.indexOf(c)] + 2; return q; }), g0 = cb.g, n = text.length, x0 = Math.round(bdHeld(x - w / 2, 6, Math.max(6, 234 - w))), y0 = Math.round(Math.max(16, y));
  bdAdd({ burden: 'words', text, over: true, until: g0 + n * 90 + holds, draw: ctx => { for (let i = 0; i < n; i++) { const ms = cb.g - g0 - i * 45; if (ms >= 0 && ms <= holds + n * 45 && text[i] !== ' ') blit(ctx, KG_PIC.word, KG_LETTERS.indexOf(text[i]) * 12, theirs ? 14 : 0, 12, 14, x0 + at[i] - 2, y0 + (ms < 60 ? 2 : 0)); } } });
}
const kgHeSays = (e, text, holds) => kgSays(e.x, e.y - 122, text, holds), kgLioSays = (text, holds) => kgSays(cb.hero.x, cb.hero.y - 58, text, holds, true);

// ---- how it goes on
function kgStart(e, A) {
  const K = kgOf(), h = cb.hero, a = e.act = { kind: 'burden', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true }; if (!K.on) { kgBegins(e, a); return; } const turns = KG_TURNS[K.half], id = turns[K.turn % turns.length], far = lcFar(h.x, h.y, e.x, e.y), Q = KG_STEPS;
  if (K.near > Q.after && cb.g - K.stepped > Q.apart && id !== 'lift') { K.near = 0; K.stepped = cb.g; a.A = kgMove('step'); kgEnter(e, a, 'step_up'); a.mark = kgMark(avDisc(e.x, e.y, Q.r)); return; }                     // he has been too near to him for so long
  a.A = kgMove(id); if (id !== 'lift' && far > (id === 'cut' ? KG_CLOSE : KG_FAR)) kgEnter(e, a, 'walks'); else kgGoesOn(e, a);
}
function kgEnter(e, a, st) { a.st = st; a.g0 = cb.g; a.did = false; e.since = cb.g; e.outside = KG_SCENES.includes(st); e.away = ['waits', 'end_page', 'end_gate'].includes(st); }
function kgInto(e, st) { const a = kgAct(e) ?? (e.act = { kind: 'burden', A: kgMove('shrug'), g0: cb.g, hit: Infinity, x: e.x, y: e.y, struck: true }); a.end = Infinity; a.rest = undefined; a.mark = null; kgEnter(e, a, st); }          // whatever he was about to do
function kgRests(e, a, ms = BOSSES[e.boss].rest[kgOf().half]) { e.outside = e.away = false; a.end = cb.g; a.rest = ms; }
function kgBreaksOff() {                               // what he was about to do is off
  const K = kgOf(); K.comes.length = 0; K.twice = false; K.place?.ends(false); K.ban = K.place = null; for (const m of K.marks) if (!m.piece && m.landed === null) m.off = true; for (const o of [...kgAll('blade'), ...kgAll('wave')]) o.callsOff();
}
function kgClears() { kgBreaksOff(); for (const p of kgAll('piece')) p.goes(); for (const w of kgAll('wave')) w.harmless = true; }
function kgBegins(e, a) {                              // a dead field, and a gate in it that leads nowhere. It is full of the Night, and he comes out of it. (There are no broken columns)
  const K = kgOf(), h = cb.hero; K.on = true; [e.x, e.y] = [120, 98]; e.aim = 90; ssTurned(e); PILLARS.length = 0; PILLARS.push(Object.assign([...KG_GATE], { hall: true })); bdAdd({ burden: 'air', ground: true, update: step => kgLives(e, step) });
  bdAdd({ burden: 'load', sortY: () => h.y + (['up-left', 'up', 'up-right'].includes(h.face) ? 0.1 : -0.1), draw: kgLoad }); kgEnter(e, a, 'waits');
}
function kgLives(e, step) {                            // whatever he does
  const K = kgOf(), h = cb.hero, t = cb.g; K.pools = K.pools.filter(p => kgPoolShown(p) < 12); K.marks = K.marks.filter(m => !m.off && (m.landed === null || t - m.landed < 60)); if (e.dead || e.scripted) return; kgHad(e, null);
  K.near = kgHere(e) && lcFar(h.x, h.y, e.x, e.y) < KG_STEPS.hugs ? K.near + step : Math.max(0, K.near - 1.5 * step); while (K.comes.length && t >= K.comes[0][0]) { const p = K.comes.shift()[1]; if (p.ends > t) new KgWave(p.x, p.y, h.x, h.y, KG_WAVE.told); }                // out of the next pool
}
function kgGoes(e, [x, y], px) { const d = Math.hypot(x - e.x, y - e.y); if (d <= px) { e.x = x; e.y = y; return true; } e.x += (x - e.x) / d * px; e.y += (y - e.y) / d * px; return false; }
function kgGoesOn(e, a) {
  const K = kgOf(), h = cb.hero, id = a.A.id; K.turn++; if (id === 'shrug') kgEnter(e, a, 'shrug_up'); else if (id === 'stab') { bkLooks(e); K.twice = K.half > 0; kgAims(e, a); }
  else if (id === 'lift') { K.goal = [Math.round(KG_MIDDLE[0] + bdHeld(h.x - KG_MIDDLE[0], -20, 20)), KG_MIDDLE[1]]; if (Math.hypot(K.goal[0] - e.x, K.goal[1] - e.y) > 36) kgEnter(e, a, 'goes'); else kgOffers(e, a); }
  else { kgEnter(e, a, 'cut_up'); K.way = kgWay(h.x - e.x, h.y - e.y); const [ux, uy] = bkToward(K.way * 22.5), q = KG_WAVE.from; e.aim = Math.round(K.way / 2) % 8 * 45; a.mark = kgMark(kgFan(e.x, e.y, KG_CUT.r, K.way * 22.5, KG_CUT.half)); new KgWave(e.x + ux * q, e.y + uy * q, e.x + ux * 90, e.y + uy * 90, kgFor('cut_up') + KG_STEP); }
}
function kgThrowsOff(e) {                              // the first a step from where Lio is going, so in its ring he has to do something; the others as far from it as he can go in time
  const K = kgOf(), h = cb.hero, Q = KG_PIECES, had = []; for (let i = 0; i < Q.many[K.half]; i++) { const at = kgSpot(e, ...(i ? had[i - 1] : bdAhead(h, 400)), had); had.push(at); new KgPiece(e, ...at, i, Q.first[K.half] + i * Q.next[K.half]); }
}
function kgSpot(e, x, y, had) {                        // not under him, not in the gate, not on another one
  const [a, b] = had.length ? KG_PIECES.away : KG_PIECES.near, flat = had.length ? 1 : BK_FLAT; let best = kgKept(x, y), most = -Infinity; for (let i = 0; i < 28; i++) {
    const far = a + Math.random() * (b - a), [ux, uy] = uv(Math.random() * 360), p = [x + ux * far, y + uy * far * flat], q = kgKept(...p), good = -2 * Math.hypot(p[0] - q[0], p[1] - q[1]) - 3 * Math.max(0, 40 - lcFar(...q, e.x, e.y)) - had.reduce((s, h) => s + 4 * Math.max(0, 36 - Math.hypot(q[0] - h[0], q[1] - h[1])), 0); if (good > most) { most = good; best = q; }
  } return best;
}
function kgAims(e, a) {                                // his sword goes into the dark at his feet, and comes out of theirs. If there is none, only into the ground
  const K = kgOf(), h = cb.hero, there = kgPools(); kgEnter(e, a, 'stab_up'); a.mark = null; for (const p of there) new KgBlade(p, ...bdAhead(h, 250), kgFor('stab_up') + KG_STEP); if (there.length) return; const [ux, uy] = bkToward(e.aim), Q = KG_STICKS; K.twice = false; a.at = [e.x + ux * Q.far, e.y + uy * Q.far]; a.mark = kgMark(avDisc(...a.at, Q.r));
}
const kgLeft = e => { const st = kgAct(e)?.st, ms = cb.g - (e.act?.g0 ?? 0); return st === 'lift_up' ? kgFor('lift_up') - ms + kgFor('lifts') + KG_STEP : st === 'lifts' ? kgFor('lifts') - ms + KG_STEP : st === 'falls' ? KG_STEP - ms : -1; };          // ms till all of it comes down (a blow that stops him stops it, too)
function kgOffers(e, a) {                              // all of it, over his head; and one place beside him (behind his back one would not see it)
  const K = kgOf(), h = cb.hero; [e.x, e.y] = [Math.round(e.x), Math.round(e.y)]; const at = i => { const [ux, uy] = bkToward(i * 45); return [Math.round(e.x + ux * KG_BESIDE), Math.round(e.y + uy * KG_BESIDE)]; }, way = [0, 1, 2, 3, 4].sort((p, q) => lcFar(...at(p), h.x, h.y) - lcFar(...at(q), h.x, h.y))[0];
  e.aim = way * 45; kgEnter(e, a, 'lift_up'); K.place = kgFeet(...at(way), (way + 4) % 8); K.place.left = () => kgLeft(e); K.ban = kgMark(kgBan(...at(way))); kgHeSays(e, K.said ? 'CARRY THIS.' : "YOU CAN'T CARRY THIS ALONE.", 1100); K.said++;
}
function kgComesDown(e) {
  const K = kgOf(), h = cb.hero, a0 = Math.random() * 34 + 23, n = K.caught = !!K.place?.took() && !h.held; if (K.ban) K.ban.landed = cb.g; K.place?.ends(n); K.ban = K.place = null; vgShakes(8, 520); kgSmash(e.x, e.y + 3);          // (all of the field, white for a moment, would be too much)
  if (n) { kgCarries(h); bkClang(h.x, h.y - 26); kgHeSays(e, 'LIGHTER...', 900); } else kgHarms('night', () => true, e.x, e.y); for (let i = 0; i < (n ? 1 : 3); i++) { const [ux, uy] = bkToward(a0 + i * 120), [x, y] = kgKept(e.x + ux * 66, e.y + uy * 66); kgSmash(x, y); kgPool(x, y); }
}
function kgSplits(e) {                                 // Lio's blow is gold against black, and there is a face
  const K = kgOf(), h = cb.hero, [ux, uy] = bdUnit(e.x - h.x, e.y - h.y); K.half = 1; e.phase = 2; kgClears(); new KgWave(h.x + ux * 6, h.y + 2 + uy * 6, e.x, e.y + 2, 0, true); bkClang(e.x, e.y - 58); vgShakes(7, 460); kgInto(e, 'splits'); e.aim = bkSees(e, h.x, h.y); e.stopUntil = h.stopUntil = cb.real + 280; cbLog('Flare Slash, gold against black: his helm goes in two');
}
function kgDropsHisHelm(e) {
  const K = kgOf(), d = (e.view ?? 2) * 45, [rx, ry] = bkToward(d + 90), [ax, ay] = bkToward(d); for (const s of [1, -1]) { const x = e.x + rx * s * 13 + ax * 12, y = e.y + ry * s * 13 + ay * 12; K.halves.push({ row: s > 0 ? 0 : 1, from: [x, y], to: kgKept(x + rx * s * 20 + ax * 10, y + ry * s * 20 + ay * 10), born: cb.g }); }
}
function kgStepOn(e, step) {                           // one step of a move; at its end he rests (gbStep)
  const a = e.act, K = kgOf(), h = cb.hero, ms = cb.g - a.g0, all = kgFor(a.st), over = ms >= all, k = bdHeld(ms / all, 0, 1), rest = BOSSES[e.boss].rest[K.half], next = st => kgEnter(e, a, st), once = (at, fn) => { if (!a.did && ms >= at) { a.did = true; fn(); } }, holds = (x, y) => a.mark.holds(Math.round(x), Math.round(y));
  switch (a.st) {
    case 'waits': if (over) { next('emerges'); kgHeSays(e, 'YOU CAME ALONE.', 800); } break;
    case 'emerges': K.gone = bdHeld(1 - ms / 620, 0, 1); e.y = 98 + 0.036 * ms; if (over) { K.gone = 0; e.y = Math.round(e.y); next('answers'); kgLioSays('LIKE YOU DID.', 700); } break;                       // out of the Night
    case 'answers': bkLooks(e); if (over) { kgHeSays(e, '...YES. LOOK WHERE IT GOT ME.', 900); kgRests(e, a, 500); } break;
    case 'walks': { bkLooks(e); const at = [e.x, e.y]; kgGoes(e, [h.x, h.y], KG_WALKS * step); [e.x, e.y] = avKept(KG_ROOM, e.x, e.y); if (over || lcFar(h.x, h.y, e.x, e.y) <= KG_CLOSE || Math.hypot(e.x - at[0], e.y - at[1]) < 0.01) { [e.x, e.y] = [Math.round(e.x), Math.round(e.y)]; kgGoesOn(e, a); } break; }
    case 'shrug_up': bkLooks(e); if (over) next('shrugs'); break;
    case 'shrugs': once(KG_STEP, () => { vgShakes(3, 220); kgThrowsOff(e); }); if (over) kgRests(e, a); break;
    case 'cut_up': a.mark.fill = k; if (over) next('cuts'); break;
    case 'cuts': once(KG_STEP, () => { a.mark.landed = cb.g; vgShakes(2, 140); kgHarms('cut', holds, e.x, e.y); K.comes = kgPools().map((p, i) => [cb.g + (i + 1) * KG_WAVE.turn - KG_WAVE.told + 260, p]); }); if (over) kgRests(e, a); break;                                             // and out of each of them
    case 'stab_up': if (a.mark) a.mark.fill = k; if (over) next('stabs'); break;
    case 'stabs':
      once(KG_STEP, () => { vgShakes(4, 240); if (a.mark) { a.mark.landed = cb.g; kgHarms('stab', holds, ...a.at); bkClang(...a.at); } else { const [ux, uy] = bkToward((e.view ?? 2) * 45); kgPool(e.x + ux * KG_STICKS.far, e.y + uy * KG_STICKS.far, 830); } });
      if (over) { if (a.mark) cbLog('There is no dark to put it into: his sword sticks in the ground'); next(a.mark ? 'sticks' : 'pulls'); } break;
    case 'pulls': if (over) { if (K.twice) { K.twice = false; bkLooks(e); kgAims(e, a); } else { for (const p of kgPools()) p.ends = cb.g; kgRests(e, a); } } break;                                            // and they close behind it
    case 'sticks': case 'steps': case 'reels': if (over) kgRests(e, a, rest / 2); break;
    case 'step_up': a.mark.fill = k; if (over) { next('steps'); a.mark.landed = cb.g; vgShakes(4, 260); for (let i = 0; i < 8; i++) { const [ux, uy] = bkToward(i * 45); bkFlame(e.x + ux * KG_STEPS.r * 0.8, e.y + uy * KG_STEPS.r * 0.8, false, i * 14); } kgHarms('step', holds, e.x, e.y); } break;
    case 'gives_way': once(167, () => vgShakes(5, 300)); if (over) next('kneels'); break;
    case 'kneels': if (over) kgRests(e, a, 300); break;
    case 'lies': if (ms >= (K.caught ? all : all - 1544)) kgRests(e, a, 300); break;                                       // (if nobody has helped him he is up again sooner)
    case 'splits': once(5 * KG_STEP, () => kgDropsHisHelm(e)); if (over) { K.bare = true; K.turn = K.near = 0; next('looks'); kgLioSays('...GREAT-GRANDPA.', 900); cbLog('"...Great-grandpa."'); } break;
    case 'looks': bkLooks(e); if (over) { next('speaks'); kgHeSays(e, 'GO HOME, KID.', 700); cbLog('"Go home, kid."'); } break;
    case 'speaks': bkLooks(e); if (over) kgRests(e, a, 0); break;
    case 'goes': { const [x, y] = K.goal; if (Math.hypot(x - e.x, y - e.y) > 3) e.aim = bkSees(e, x, y); if (kgGoes(e, K.goal, KG_WALKS * 1.2 * step) || over) kgOffers(e, a); break; }
    case 'lift_up': case 'lifts': if (K.ban) K.ban.fill = 1 - kgLeft(e) / (kgFor('lift_up') + kgFor('lifts') + KG_STEP); if (over) next(a.st === 'lift_up' ? 'lifts' : 'falls'); break;
    case 'falls': once(KG_STEP, () => kgComesDown(e)); if (over) next('lies'); break;
    default: kgEndsSo(e, a, step, ms, over, next, once);
  }
}
function kgPose(e, a, t = cb.g) {                      // which of his drawings is up: [action, drawing]. Once his helm is off every action is another one
  const K = kgOf(), A = BOSSES[e.boss].anims, his = act => K.bare && A['bare_' + act] ? 'bare_' + act : act, loops = (act, ms, each) => { const [, n, d] = A[his(act)]; return [his(act), Math.floor(ms / (each ?? d)) % n]; }; if (!a) return loops('idle', Math.max(0, t - (e.since ?? 0)));
  const [, , act, seen] = KG_OWN[a.st], ms = Math.max(0, t - a.g0); if (a.st === 'kneels' || a.st === 'lies') return [his('kneel'), 2 + Math.floor(ms / 167) % 4]; if (a.st === 'lifts') return ['lift', ms < 2 * KG_STEP ? Math.floor(ms / KG_STEP) : 2 + Math.floor(ms / KG_STEP) % 2];
  if (a.st === 'end_waits' || a.st === 'end_floods') return ['burst', 2 + Math.floor(ms / 333) % 2]; if (a.st === 'end_swings') return ['lamp', Math.min(3, Math.floor(ms / KG_STEP))]; if (!seen) return loops(act, ms, ['walks', 'goes'].includes(a.st) ? KG_TREADS : undefined);
  return [his(act), seen[bdHeld(Math.floor(ms / kgFor(a.st) * seen.length), 0, seen.length - 1)]];
}

// ---- the field, and what lies on it
function kgFloor(ctx) {                                // over the floor, under everyone
  const K = cb.burden; if (!K?.on) return; const t = cb.g; kgSees(ctx, KG_PIC.ground, 0, K.empty ? 304 : 0, 240, 304, 0, 0);
  for (const p of K.pools) kgSees(ctx, KG_PIC.pool, Math.min(11, kgPoolShown(p)) * 52, p.row * 32, 52, 32, p.x - 26, p.y - 16); K.flood?.(ctx);
  for (const q of K.halves) { const ms = t - q.born, k = Math.min(1, ms / 430), up = k < 1 ? 34 * (1 - k * k) : 6 * Math.sin(Math.PI * bdHeld((ms - 430) / 190, 0, 1)); blit(ctx, KG_PIC.helm, (k < 1 ? Math.floor(ms / 80) % 4 : ms < 690 ? 4 : 5) * 44, q.row * 40, 44, 40, Math.round(q.from[0] + (q.to[0] - q.from[0]) * k) - 22, Math.round(q.from[1] + (q.to[1] - q.from[1]) * k) - 26 - Math.round(up)); }          // of his helm: it stays where it falls
  if (K.leaf) { const { x, y, born } = K.leaf, ms = t - born, k = Math.min(1, ms / 1500); blit(ctx, KG_PIC.page, (k < 1 ? 1 : Math.min(5, 2 + Math.floor((ms - 1500) / 200))) * 48, 0, 48, 60, x + Math.round(9 * Math.sin(k * 9) * (1 - k)) - 24, Math.round(y - 90 * (1 - k)) - 30); }
  for (const m of K.marks) if (!m.off && (m.landed === null || t - m.landed < 60)) m.draw(ctx); for (const o of kgAll('feet')) o.paint(ctx);
}
function kgFlood(from, x, y) {                         // six of them, and they run together, round the one place where Lio is
  const top = 46, n = 240 * 258, far = new Float32Array(n), free = new Float32Array(n), g0 = cb.g; for (let j = 0, i = 0; j < 258; j++) for (let q = 0; q < 240; q++, i++) { let d = 1000; from.forEach(([px, py], k) => { const dx = q + 0.5 - px, dy = 2 * (j + top + 0.5 - py), a = Math.atan2(dy, dx); d = Math.min(d, Math.hypot(dx, dy) * (1 + 0.07 * Math.sin(3 * a + k) + 0.04 * Math.sin(7 * a + 2 * k))); }); far[i] = d; free[i] = Math.hypot(q + 0.5 - x, 2 * (j + top + 0.5 - y)) - 26; }
  let sea = null, rim = null; return ctx => {
    const wide = 16 + (cb.g - g0) * 0.105, p = glPad('kg-rim', 240, 258), s = glPad('kg-sea', 240, 258); sea ??= s.createImageData(240, 258); rim ??= p.createImageData(240, 258); const a = new Uint32Array(sea.data.buffer), b = new Uint32Array(rim.data.buffer), pale = lcHue(138 / 255, 122 / 255, 168 / 255), deep = lcHue(30 / 255, 21 / 255, 62 / 255);
    for (let i = 0; i < n; i++) { const d = Math.min(wide - far[i], free[i]); a[i] = d >= 3.2 ? 0xffffffff : 0; b[i] = d < 0 || d >= 3.2 ? 0 : d < 1.6 ? pale : deep; }
    s.putImageData(sea, 0, 0); s.globalCompositeOperation = 'source-in'; kgSky(s, 0, top, 240, 258, cb.g, kgOf().out); s.globalCompositeOperation = 'source-over'; p.putImageData(rim, 0, 0); for (const q of [s, p]) ctx.drawImage(q.canvas, 0, 0, 240, 258, 0, top, 240, 258);
  };
}
function kgDusk(x, y) {                                // his lantern gives no light, it takes it: from the edges in, till there is none
  const Q = KG_DUSK, o = { burden: 'dusk', over: true, wide: Q.most, from: Q.most, goal: Q.none, began: cb.g, to(px) { this.from = this.wide; this.goal = px; this.began = cb.g; } };
  o.draw = ctx => { const k = bdHeld((cb.g - o.began) / Q.takes, 0, 1); o.wide = o.from + (o.goal - o.from) * (o.goal > o.from ? k * k : 1 - (1 - k) * (1 - k)); if (o.goal === Q.most && k >= 1) o.until = cb.g; else bkShuts(ctx, x, y, o.wide); }; return bdAdd(o);
}

// ---- the end: it takes six
function kgEnds(e) {
  const K = kgOf(); kgClears(); K.load = 0; e.scripted = true; e.hp = kgLeast(e); e.venom = e.burn = e.chill = e.static = e.dazzleUntil = 0; e.frozenUntil = e.stunUntil = e.pinnedUntil = e.statueUntil = 0; kgInto(e, 'end_goes'); e.act.A = { id: 'six', name: 'It takes six' }; kgHeSays(e, "I COULDN'T.", 1300); cbLog('"You can\'t carry this alone. I couldn\'t."');
}
function kgTakesHold(h) {                              // there is nothing that he could do now. (out: nor does his own light burn: cbDrawHero)
  const K = kgOf(); K.lio = { x: h.x, y: h.y - 2, cuts() {} }; Object.assign(h, { held: { by: K.lio, until: Infinity }, seq: null, slide: null, knock: null, toss: null, ride: null, hidden: null, mode: null, hurtAt: -1e9, busyUntil: cb.g }); cb.charging = cb.down = null; cb.queued = false; cb.combo = 0;
  for (const o of cb.objs) if (!o.burden && o.until > cb.g) o.until = cb.g; for (const o of cb.anims) if (o.loop || o.follow || o.until > cb.g + 300) o.until = cb.g + 200;                                            // (nor do his own things burn or spin there)
}
function kgOpen(e, h) {                                // where Lio is thrown to as they come down: whoever stands behind him isn't seen
  const x = h.x - e.x, y = h.y - e.y; return y < 3 && y > -92 && Math.abs(x) < 44 ? [e.x + (x < 0 ? -44 : 44), Math.round(h.y)] : [h.x, h.y];
}
function kgEndsSo(e, a, step, ms, over, next, once) {
  const K = kgOf(), h = cb.hero, him = Math.atan2(e.y - h.y, e.x - h.x) * 180 / Math.PI, down = () => dsHe('death', 2, him);
  switch (a.st) {
    case 'end_goes': { const [x, y] = KG_MIDDLE; if (Math.hypot(x - e.x, y - e.y) > 1) e.aim = bkSees(e, x, y); if (kgGoes(e, KG_MIDDLE, 0.045 * step) || over) { [e.x, e.y] = [Math.round(e.x), Math.round(e.y)]; e.aim = 90; next('end_breaks'); } break; }
    case 'end_breaks': once(334, () => { vgShakes(6, 420); kgSmash(e.x, e.y - 44, true, true); KG_SIX.forEach(([x, y], i) => new KgPiece(e, e.x + x, e.y + y, i % 3, KG_PIECES.last)); cbLog('Six pairs of footprints, and one Lio'); }); if (over) next('end_waits'); break;
    case 'end_waits':
      if (kgAll('piece').length) break; vgShakes(8, 700); kgTakesHold(h); K.thrown = [[h.x, h.y], kgOpen(e, h)]; K.flood = kgFlood(KG_SIX.map(([x, y]) => [e.x + x, e.y + y]).filter(([x, y]) => !K.load || Math.hypot(x - h.x, y - h.y) > 26), ...K.thrown[1]); next('end_floods'); break;
    case 'end_floods': { const [p, q] = K.thrown, u = 1 - (1 - bdHeld(ms / 200, 0, 1)) ** 2; K.lio.x = Math.round(p[0] + (q[0] - p[0]) * u); K.lio.y = Math.round(p[1] + (q[1] - p[1]) * u) - 2; } if (ms < 200) dsHe('hurt', 1, him); else down(); if (over) next('end_lamp'); break;         // and one is on his knee under it
    case 'end_lamp': down(); e.aim = 90; if (over) next('end_swings'); break;
    case 'end_swings': down(); once(KG_STEP, () => { vgShakes(5, 500); K.out = cb.g; K.lio.out = true; cbLog('The black lantern swings, and the stars go out'); }); if (ms >= 720) K.dusk ??= kgDusk(Math.round(h.x), Math.round(h.y - 8)); if (over) next('end_black'); break;           // (one sees them go)
    case 'end_black':                                  // nobody sees it
      if (ms >= 260) { e.away = true; dsHe('death', 6, 90); } else down(); once(260, () => { K.load = 0; K.flood = null; K.pools = []; K.empty = true; kgSays(120, 150, '...LIO...', 700, true); });
      if (ms >= 1700 && K.said < 100) { K.said = 100; kgSays(120, 150, 'LIO!', 900, true); vgShakes(2, 200); } if (over) { next('end_page'); K.dusk.to(KG_DUSK.small); K.leaf = { x: Math.round(h.x) + (h.x < 190 ? 36 : -36), y: Math.round(h.y) + 3, born: cb.g }; } break;
    case 'end_page': dsHe('death', 6, 90); if (over) { next('end_gate'); K.dusk.to(KG_DUSK.most); } break;
    case 'end_gate': dsHe('death', 6, 90); if (over && !a.did) { a.did = true; h.held = null; K.lio = null; h.seq = [['death', 6, 900], ['death', 5, 110], ['death', 4, 110], ['death', 3, 110], ['death', 2, 500]]; h.t0 = cb.g; cbKill(e, {}); } break;
  }
}

// ---- the demo's Lio: he goes where the footprints are, takes one of them on his back, or two, and gives them back to him; and he leaves what is red
function kgBot(h) {
  const K = cb.burden, e = K && kgIt(); if (!K?.on || !e || e.dead) return false; const still = () => { cb.move = [0, 0]; return true; }, st = kgAct(e)?.st ?? 'rest', melee = cbMelee(); if (h.held || KG_SCENES.includes(st) || st === 'answers' || st === 'end_goes') return still();
  if (st !== K.sees) { K.sees = st; const r = Math.random(); if (st === 'shrug_up') K.wants = r < 0.42 ? 2 : r < 0.84 ? 1 : 0; else if (st === 'lift_up') K.wants = r < 0.8 ? 1 : 0; else if (st === 'end_breaks') K.wants = 2; }
  const way = (x, y) => Math.hypot(x - h.x, y - h.y), mine = K.load < K.wants ? kgAll('piece').filter(p => way(p.x, p.y) / 0.064 < p.due - cb.g + 60).sort((p, q) => e.scripted ? way(p.x, p.y) - way(q.x, q.y) : p.due - q.due)[0] : null, goal = K.ban && K.place && K.wants && K.load < KG_MOST ? K.place : mine;
  const marks = K.marks.filter(m => m.landed === null && !m.off && m !== mine?.mark && !(m === K.ban && (!goal || K.ban.fill < 0.5))), flying = kgAll('wave').filter(w => !w.harmless && cb.g >= w.born);
  const red = (x, y) => marks.some(m => m.holds(x, y)) || flying.some(w => { const dx = x - w.x, dy = (y - w.y) / BK_FLAT, s = dx * w.ux + dy * w.uy / BK_FLAT; return s > -6 && s < 70 && Math.abs(dx * w.uy / BK_FLAT - dy * w.ux) < 15; }), bad = (x, y) => [[0, 0], [4, 0], [-4, 0], [0, 3], [0, -3]].some(([dx, dy]) => red(Math.round(x + dx), Math.round(y + dy))), shut = (x, y) => blocked(x, y, 5);
  const to = (x, y) => {                               // straight there, or round what is bad
    if (way(x, y) < 3) return still(); const [ux, uy] = bdUnit(x - h.x, y - h.y); if (!bad(h.x + ux * 10, h.y + uy * 10) && !shut(h.x + ux * 9, h.y + uy * 9)) { cb.move = [ux, uy]; return true; }
    let best = [0, 0], most = -0.4; for (let i = 0; i < 16; i++) { const [vx, vy] = uv(i * 22.5), k = vx * ux + vy * uy; if (k > most && !bad(h.x + vx * 10, h.y + vy * 10) && !shut(h.x + vx * 10, h.y + vy * 10)) { most = k; best = [vx, vy]; } } cb.move = best; return true;
  };
  if (goal) { if (goal.holds?.(h.x, h.y) && way(goal.x, goal.y) < 5 || way(goal.x, goal.y) < 4) return still(); cb.move = bdUnit(goal.x - h.x, goal.y - h.y); if (shut(h.x + cb.move[0] * 9, h.y + cb.move[1] * 9)) return to(goal.x, goal.y); return true; } if (e.scripted) return still();
  if (bad(h.x, h.y)) {                                 // the nearest place where nothing is
    let best = null, least = 1e9; for (let i = 0; i < 24; i++) for (const r of [8, 14, 20, 28, 40, 54, 70]) { const [ux, uy] = uv(i * 15), x = h.x + ux * r, y = h.y + uy * r; if (r < least && !shut(x, y) && !bad(x, y)) { least = r; best = [x, y]; } }
    if (best) { cb.move = bdUnit(best[0] - h.x, best[1] - h.y); if (least > 12 && cb.steps > 0 && cb.g - cb.lastStep > 400 && (flying.length || marks.some(m => m.fill > 0.8 && m.holds(Math.round(h.x), Math.round(h.y))))) cbStep(); return true; }
  }
  const o = kgOn(e, h.x, h.y); if (dist(h, e) < (melee ? 26 : 92)) return false; return to(o.x, o.y + (h.y < e.y ? -14 : 14));
}
