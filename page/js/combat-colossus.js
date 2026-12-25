// Keeper of the Light preview page: the moves of the Gloom Colossus (Chapter 23). Noon, and the sun has gone out. A thousand small ones in hoods, so afraid of the dark that they stand on one another, and the
// black sun is their head; it never makes a sound. The one rule: all of it stands on those at its feet. There are five round each; for every few blows one of them lets go, and is a light. A foot that nobody
// holds any more: it totters, falls away from Lio, and there they all sit in the wheat. Whoever is struck now never comes back, and the wheat under each light is gold; and whoever stands in the light for
// a while isn't afraid any more, and goes by itself, those at its feet, too. No blow ends this fight: they let go of each other. The same moves as in the game, with its measures (gloom_colossus.gd,
// crowd.gd; pictures: art/src/handdrawn/colossus/things.py). Lio walks here at 64 px a second, there at 76: so whatever he has to walk out of, or to, takes its time here, and what comes after him, or runs
// home, is slower, by as much. What it shares with other fights is in combat-bedtime.js, combat-mirrors.js, combat-caravan.js, combat-troll.js, combat-scorpion.js, combat-knight.js, combat-vanguard.js and
// combat-doubt.js. Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const GC_SHAPES = ['initsstride', 'itshand', 'ahandful', 'likeatower', 'roomforonemore', 'notasound'];
const GC_PIC = Object.fromEntries(['field', 'small', 'sun', 'hand', 'mark', 'thud', 'print', 'sheaf', 'tuft', 'free', 'mote', 'bubble', 'glow', 'count', 'army'].map(k => [k, `enemies/colossus-${k}.png`]));
// what it does: ms in the first half and in the second, the action, and which of its drawings are up over that time (null: it loops, or has a way of its own: gcPose)
const GC_OWN = {
  waits: [3300, 3300, 'idle', null], strides: [1, 1, 'start', null],
  hand_up: [974, 808, 'reach_windup', [0, 1, 2, 3]], hand_out: [249, 249, 'reach', [0, 1, 1]], hand_lies: [1247, 1069, 'reach', null], hand_back: [249, 249, 'back', [0, 1, 2]],
  sow_up: [712, 570, 'sow_windup', [0, 1, 2]], sows: [415, 415, 'sow', [0, 1, 2, 3, 4]], sows_back: [415, 415, 'sow_back', [0, 1, 2, 3, 4]],
  tower_up: [1781, 1484, 'tower_windup', [0, 1, 2, 2, 3, 3, 4, 4]], tower_falls: [249, 249, 'tower', [0, 1, 2]], tips: [249, 249, 'tower', [2]],
  totters: [1188, 1009, 'totter', null], topples: [415, 415, 'topple', [0, 1, 2, 3, 4]], apart: [6650, 6175, 'idle', null], builds: [830, 830, 'build', [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]],
  clap_up: [831, 713, 'clap_windup', [0, 1, 2]], claps: [594, 523, 'clap', [0, 1]], clapped: [1188, 1069, 'clap', [2, 3, 3, 3, 3, 3]],
  rounds: [2494, 2316, 'idle', null], holds: [2900, 2900, 'full', null], spits: [415, 415, 'sow', [0, 1, 2, 3, 4]], ends: [9000, 9000, 'death', null],
};
const GC_STEP = 83, GC_BEAT = [99, 93], GC_LANDS = { start: 5, cross: 6 }, GC_STRIDES = [2, 4];                            // ms: a drawing; and one of its strides, as slowly as it goes here; the drawing in which the foot comes down; so many strides
const GC_TURNS = [['stride', 'sow', 'hand', 'stride', 'tower', 'hand'], ['round', 'stride', 'tower', 'clap', 'sow', 'hand']];                                   // in turn: in the first half, and in the second
const GC_HARM = { step: 45, hand: 52, sow: 27, tower: 72, round: 50, clap: 56 }, GC_FROM = { step: 'stride', hand: 'hand', sow: 'sow', tower: 'tower', round: 'round', clap: 'clap' };
const GC_BLOWS = { step: [60, 0], hand: [42, 0], sow: [24, 0], tower: [90, 0], round: [69, 26], clap: [36, 0] };           // how far, and how high, it throws Lio
const GC_OPEN = { totters: 1.25, apart: 1.2 }, GC_NOTES = { totters: 'IT TOTTERS: +25%', apart: 'IT LIES THERE: +20%' };    // so much a blow does then
const GC_LEAST = 1, GC_BASE = 5, GC_HOLD = 0.016, GC_ONE = 0.002, GC_HAND = { each: 0.0035, holds: 4 };                     // no blow takes the last of them; so many hold each foot; for so much of its HP one of them lets go; so much one is worth who is struck on its own; so much a blow on its hand, and after so many it falls apart
const GC_PLACES = [[8, 6], [16, -6], [24, 6], [32, -6], [40, 6], [48, -6], [56, 6], [64, -6], [70, 5], [78, -8], [82, 3], [88, 9], [93, -4], [98, -12], [102, 5], [108, 12], [112, -8], [56, 19], [68, -19], [80, 20], [92, -20], [104, 19], [120, 2], [128, -3]];           // who stands how high in it, and how far to the side
const GC_TALL = 135, GC_FALLS = 17, GC_FOOT = 17, GC_DEEP = 0.35, GC_AFAR = 112, GC_AGAIN = 8300;                          // px, over the ground: so far it falls, and half as broad; its foot; how deep a stride is as it is drawn; who is further away has it come first; ms: so long after it has lain there it doesn't let itself fall
const GC_SOWS = 7, GC_ROUND = { from: 54, to: 14, many: 11, needs: 7, after: 0.047, late: 617, out: 4 }, GC_CLAP = [84, 18];                                   // the round: px, as it begins and when it is closed; so many in it, and with fewer there is none; px a ms; ms; blows from in there
const GC_ROOM = [42, 150, 198, 240], GC_LANDS_IN = [18, 72, 222, 290], GC_LIES_IN = [40, 92, 200, 270], GC_BUILDS_IN = [74, 152, 166, 224], GC_ROLLS = 420, GC_FIELD = [14, 58, 226, 290];              // where it stands; where the black sun comes down, bounces to, and is carried to; where one of them lies
const GC_SHEAVES = [[20, 96], [221, 128], [17, 246], [224, 272]], GC_POOLS = [12, 19], GC_FLIES = 760, GC_MOST = 90, GC_WIND = 150;
const GC_DOES = { stand: [0, 2, 420], run: [2, 4, 99], daze: [6, 2, 260], ball: [8, 4, 83], push: [12, 2, 210], light: [15, 3, 83] };                           // the small ones' drawings: the first, how many, ms
const GC_RUNS = 0.066, GC_GOES = 0.091, GC_CLOSES = 0.126, GC_CARRY = 0.044, GC_NOTICES = 404, GC_AT_WORK = 3800;          // px a ms: home; to its feet; into the round; with the black sun; ms: so long they have to stand in the light, and with their hands full longer
const GC_PALM = 17, GC_FINGERS = [[-50, 53], [-17, 62], [17, 62], [50, 53]], GC_THUMB = [100, 37], GC_THICK = 5.5;         // px, over the ground: its hand, as it is drawn (between its fingers one is safe)

const gcOf = () => cb.thousand ??= { on: false, mask: new Uint8Array(240 * 304), pad: null, pools: [], motes: [], marks: [], trod: [], worn: [0, 0], bare: null, lit: null, turn: 0, strides: 0, steps: 0, by: 0, lands: null, from: [0, 0], way: [1, 0], lies: [0, 0], place: [0, 0], sun: { x: 0, y: 0, up: 0, struck: -1e9, shown: false }, hands: [], palm: [0, 0], handway: 2, blowsOnHand: 0, sown: 0, middle: [0, 0], evening: null, print: null, many: 0, blows: 0, inside: false, taken: null, glow: false, last: false, roused: false, fell: -1e9, had: 0, hit: 0, was: 0, tally: [0, 0, 0, 0], shown: 1000, dawn: null, comes: null, told: {}, sees: null, bot: {} };
const gcIt = () => cb.enemies.find(o => o.boss && BOSSES[o.boss].thousand);
const gcAct = e => e?.act?.kind === 'thousand' ? e.act : null;
const gcMove = id => gbAbility(BOSSES[gcIt().boss], id);
const gcAll = kind => cb.objs.filter(o => o.thousand === kind && o.until > cb.g);
const gcSmall = (...does) => gcAll('small').filter(s => !s.dead && does.includes(s.does));
const gcHalf = e => e.hp * 2 <= e.max ? 1 : 0;
const gcFor = (e, st) => GC_OWN[st][gcHalf(e)];                                                                             // ms: so long that takes it now
const gcElse = e => ['tips', 'apart'].includes(gcAct(e)?.st);                                                               // it isn't a giant just then (gbDraw)
const gcHere = e => !!e && !e.dead && !e.scripted && !!cb.thousand?.on && !['waits', 'tips'].includes(gcAct(e)?.st);
const gcFirst = what => { const T = gcOf().told, first = !T[what]; T[what] = true; return first; };
const gcMark = m => { gcOf().marks.push(m); return m; };
const gcPick = (n, k) => { const x = Math.sin(n * 12.9898 + k * 78.233) * 43758.5453; return x - Math.floor(x); };
const gcRand = (a, b) => a + Math.random() * (b - a);
const gcWay = (dx, dy) => { const to = Math.atan2(dy / BK_FLAT, dx); return [Math.cos(to), Math.sin(to)]; };                // over the ground
const gcDir = (dx, dy) => glDir(Math.atan2(dy / BK_FLAT, dx) * 180 / Math.PI);

// ---- where its feet, its hands and the black sun are (bosses.json: rig; skeleton.py)
const gcRig = {}, gcRow = act => gcRig[act] ??= BOSSES[gcIt().boss].rig[act].split(' ').map(Number);
function gcPart(e, which, act, f) {                    // in its own frame (forward, to its right, up): 0 its right foot, 1 its left one, 2 its right wrist, 3 its left one, 4 the black sun
  const up = act ? [act, f] : gcPose(e, e.act), row = gcRow(up[0]), i = bdHeld(up[1], 0, row.length / 15 - 1) * 15 + which * 3; return row.slice(i, i + 3);
}
const gcSeen = ([f, r, z], d) => { const a = -d * Math.PI / 4; return [f * Math.cos(a) + r * Math.sin(a), -(z + GC_DEEP * (f * Math.sin(a) - r * Math.cos(a)))]; };                                // and in the picture, from where it stands
const gcDown = ([f, r]) => [f, r, 0];
const gcView = e => e.view ?? 2;
const gcAt = (e, p, d = gcView(e)) => { const [x, y] = gcSeen(p, d); return [e.x + x, e.y + y]; };
const gcFoot = (e, side) => gcAct(e)?.st === 'strides' && gcOf().lands ? gcOf().lands[side] : gcAt(e, gcDown(gcPart(e, side)));
const gcHead = e => gcAt(e, gcPart(e, 4)), gcHeart = e => gcAt(e, [12, 0, 92]);
const gcAhead = d => { const [x, y] = uv(d * 45); return [x, y * GC_DEEP]; };
const gcNearFoot = (e, x, y) => { const [a, b] = [gcFoot(e, 0), gcFoot(e, 1)]; return Math.hypot(a[0] - x, a[1] - y) < Math.hypot(b[0] - x, b[1] - y) ? 0 : 1; };
function gcOn(e, x, y) {                               // where a blow meets it: the foot that is nearer; or what lies there (nearOn)
  if (!cb.thousand?.on || gcElse(e) || e.dead) return { x: e.x, y: e.y }; const [fx, fy] = gcFoot(e, gcNearFoot(e, x, y)); return { x: fx, y: fy };
}

// ---- the wheat, in the dark and in the light
const gcLit = (x, y) => { const K = gcOf(), D = K.dawn; x = Math.floor(x); y = Math.floor(y); return x >= 0 && x < 240 && y >= 0 && y < 304 && K.mask[y * 240 + x] === 1 || !!D && Math.hypot(x - D.x, (y - D.y) / 0.8) < gcWide() - 9; };
const gcWide = () => { const D = gcOf().dawn; return D ? 400 * bdHeld((cb.g - D.at) / 2600, 0, 1) : -20; };
function gcWarms(x, y, r) { gcOf().pools.push({ x: Math.round(x), y: Math.round(y), r, at: cb.g, n: Math.floor(Math.random() * 3) * 37, k: 0 }); }
function gcGrows() {                                   // a pool of light, in four steps
  const K = gcOf(); let any = false;
  for (const q of K.pools) {
    const k = Math.min(1, Math.ceil((cb.g - q.at) / 420 * 4) / 4); if (k <= q.k) continue; q.k = k; any = true; const r = q.r * k, w = Math.round(q.r * 1.3) + 2, h = Math.round(q.r * 0.8) + 2;
    for (let y = Math.max(25, q.y - h); y <= Math.min(303, q.y + h); y++) for (let x = Math.max(0, q.x - w); x <= Math.min(239, q.x + w); x++) {
      const dx = x - q.x, dy = (y - q.y) / BK_FLAT, a = Math.atan2(dy, dx), d = Math.hypot(dx, dy) / (r * (1 + 0.16 * Math.sin(3 * a + q.n) + 0.1 * Math.sin(5 * a + q.n * 2))); if (d < 0.84 || d < 1 && (x + y) % 2 === 0) K.mask[y * 240 + x] = 1;
    }
  }
  K.pools = K.pools.filter(q => q.k < 1); if (any) K.pad = null;
}
function gcDarkest(x, y, most = 96) {                  // a place not far from there where it is still dark
  let best = [x, y], least = Infinity; for (let i = 0; i < 14; i++) {
    const [ux, uy] = bkToward(Math.random() * 360), r = Math.sqrt(Math.random()) * most, p = [bdHeld(x + ux * r, 8, 232), bdHeld(y + uy * r, 34, 290)]; let good = Math.hypot(p[0] - x, p[1] - y) * 0.012;
    for (const [dx, dy] of [[0, 0], [10, 0], [-10, 0], [0, 6], [0, -6]]) good += gcLit(p[0] + dx, p[1] + dy) ? 1 : 0; for (const q of gcOf().pools) good += lcFar(...p, q.x, q.y) < q.r ? 2 : 0; if (good < least) { least = good; best = p; }
  }
  return best.map(Math.round);
}
function gcGoes(x, y, wide, to = null, late = 0) { const K = gcOf(); K.motes.push({ from: [Math.round(x), Math.round(y)], to: to ?? gcDarkest(x, y), at: cb.g + late, wide, n: Math.floor(Math.random() * 1000) }); if (K.motes.length > GC_MOST) K.motes.splice(0, K.motes.length - GC_MOST); }                 // whoever isn't afraid any more hangs over the field
function gcMotes(ctx) {
  for (const m of gcOf().motes) {
    const ms = cb.g - m.at; if (ms < 0) continue; const k = bdHeld(ms / GC_FLIES, 0, 1), e = k * k * (3 - 2 * k), hy = m.to[1] - 16 - 8 * gcPick(m.n, 1) + 1.6 * Math.sin(cb.g / 420 + m.n);
    const x = m.from[0] + (m.to[0] - m.from[0]) * e + 7 * Math.sin(k * 7 + m.n) * (1 - k), y = m.from[1] + (hy - m.from[1]) * e - 62.4 * e * (1 - e), i = ms < GC_FLIES ? 2 : [0, 1, 0, 2, 1, 0, 0, 0][(Math.floor(ms / 190) + m.n) % 8]; blit(ctx, GC_PIC.mote, i * 11, 0, 11, 11, Math.round(x) - 5, Math.round(y) - 5);
  }
}

// ---- blows
function gcHarms(move, inside, x, y) {                 // x, y: where from
  const K = gcOf(), e = gcIt(), h = cb.hero; if (cb.g < K.hit || h.held || ssAloft(h) || !e || e.dead || e.scripted) return false;
  const got = ssHarms(move, gcMove(GC_FROM[move]).name, GC_HARM[move], inside, x, y, e, GC_BLOWS); if (got) K.hit = cb.g + (got === 'hurt' ? 600 : 160); return got;
}
function gcHurt(e, h, notes) {                         // a blow on it (cbHit)
  const K = cb.thousand; if (!K || !BOSSES[e.boss]?.thousand) return; const st = gcAct(e)?.st, k = GC_OPEN[st]; K.was = e.hp; if (K.last) { h.dmg = 0; h.quiet = true; return; } if (k) { h.dmg = Math.max(1, Math.round(h.dmg * k)); notes.push(GC_NOTES[st]); }
}
function gcHad(e, h) {                                 // and after it (or after anything else that takes HP from it): no blow takes the last of them
  const K = gcOf(); e.hp = Math.max(e.hp, GC_LEAST); if (e.scripted) return; if (!h) { gcLeast(e); return; }
  const [sx, sy] = h.src ?? [cb.hero.x, cb.hero.y], side = gcNearFoot(e, sx, sy), [fx, fy] = gcFoot(e, side); K.lit = [Math.round(fx - e.x), Math.round(fy - e.y) - 12]; for (const s of gcHolding(side)) s.flash = cb.g + 66;
  if (gcAct(e)?.st === 'apart' || K.last) K.sun.struck = cb.g; if (K.last) { cb.nums.pop(); return; }                      // (there is nobody more to lose: it only wants to stand)
  gcLoosens(e, (K.was - e.hp) / e.max, side); gcLeast(e);
}
const gcHolding = side => gcSmall('holds').filter(s => s.side === side);
function gcLoosens(e, much, side) {                    // for so many blows one of those at its foot lets go, and is a light
  const K = gcOf(), h = cb.hero, apart = gcAct(e)?.st === 'apart'; K.worn[side] += much;
  while (K.worn[side] >= GC_HOLD) {
    K.worn[side] -= GC_HOLD; const those = apart ? [] : gcHolding(side).sort((a, b) => Math.hypot(a.x - h.x, a.y - h.y) - Math.hypot(b.x - h.x, b.y - h.y));
    if (!those.length) { if (apart) gcGoes(e.x + gcRand(-9, 9), e.y - 8, 19); else gcGoes(e.x + gcRand(-10, 10), e.y - 30 - Math.random() * 70, 19); continue; } those[0].freesIt(19); if (those.length === 1) K.bare = side;
  }
}
function gcLetsGo(s, struck = true) {                  // one that was on its own is a light, and it is one fewer for good
  const K = gcOf(), e = gcIt(); if (!e || e.dead || e.scripted || s.dead) return; s.freesIt(12); gcLoses(e, GC_ONE, s.x, s.y - 8, struck); if (s.inRing && gcAct(e)?.st === 'rounds') gcClosesUp(e, e.act); if (s.held && !gcHolding(s.side).length && K.bare === null) K.bare = s.side;
}
function gcLoses(e, part, x, y, shown = true) { const K = gcOf(), much = Math.min(Math.round(e.max * part), e.hp - GC_LEAST); if (much > 0) { e.hp -= much; if (shown) { K.tally[0] += much; K.tally[1]++; K.tally[2] += x; K.tally[3] += y; } } gcLeast(e); }
function gcLeast(e) { const K = gcOf(); if (e.hp <= GC_LEAST && !K.last) { K.last = true; cbLog('There are too few of them. It stands up once more'); } }
function gcHandStruck(o) {                             // its hand, too, is made of them
  const K = gcOf(), e = gcIt(); if (!gcHere(e) || K.last) return; o.flash = cb.g + 66; const much = Math.min(Math.round(e.max * GC_HAND.each), e.hp - GC_LEAST); e.hp -= Math.max(0, much); if (much > 0) cb.nums.push({ v: much, x: o.x, y: o.y - 24, g0: cb.g, el: CB_EL[cbStance()] });
  K.worn[0] += much / e.max; if (K.worn[0] >= GC_HOLD) { K.worn[0] -= GC_HOLD; gcGoes(o.x, o.y - 8, 19); } gcLeast(e); if (++K.blowsOnHand >= GC_HAND.holds && ['hand_lies', 'clapped'].includes(gcAct(e)?.st)) { o.fallsApart(); cbLog('Its hand falls apart'); }
}
function gcFlash(oc, B) {                              // only those flash who stand near the foot that the blow has met: whole heads of them, as they stand in rows (flash.gdshader)
  const [lx, ly] = cb.thousand?.lit ?? [0, -12]; oc.fillStyle = '#ffffff';
  for (let row = Math.floor((ly - 22) / 7); row <= Math.ceil((ly + 22) / 7); row++) {
    const side = row % 2 ? 4 : 0, hy = (row + 0.5) * 7; for (let i = Math.floor((lx - 22 + side) / 8); i <= Math.ceil((lx + 22 + side) / 8); i++) {
      const hx = (i + 0.5) * 8 - side; if (Math.hypot(hx - lx, hy - ly) > 17 * (0.7 + 0.5 * gcPick(hx, hy))) continue;
      for (let y = row * 7; y < row * 7 + 7; y++) { const w = 5 - Math.abs(y + 0.5 - hy), x0 = Math.max(hx - 4, Math.ceil(hx - w - 0.5)), x1 = Math.min(hx + 3, Math.floor(hx + w - 0.5)); if (x1 >= x0) oc.fillRect(B.ax + x0, B.ay + y, x1 - x0 + 1, 1); }
    }
  }
}

// ---- what it is made of
function gcOnce(name, w, h, ax, ay, n, ms, x, y, over = false) { const g0 = cb.g; x = Math.round(x); y = Math.round(y); bdAdd({ thousand: 'once', x, y, over, sortY: () => y, until: g0 + n * ms, draw: ctx => blit(ctx, GC_PIC[name], Math.min(n - 1, Math.floor((cb.g - g0) / ms)) * w, 0, w, h, x - ax, y - ay) }); }
const gcThuds = (x, y, much) => { gcOnce('thud', 88, 64, 44, 42, 6, 66, x, y); if (much) vgShakes(much, 180); };
function gcBubble(x, y, holds) {                       // what it says
  const g0 = cb.g; x = Math.round(bdHeld(x, 12, 222)); y = Math.round(bdHeld(y, 24, 290)); bdAdd({ thousand: 'bubble', over: true, until: g0 + holds + 70, draw: ctx => { const ms = cb.g - g0; blit(ctx, GC_PIC.bubble, (ms < 70 ? 0 : ms > holds ? 3 : 1 + Math.floor(ms / 260) % 2) * 24, 0, 24, 20, x - 9, y - 18); } });
}
class GcSmall {                                        // one of the thousand. It holds a foot of the giant; it falls, and holds its head; and it runs home, for it is afraid alone. A blow lets it go; and so does the light, if it stands in it long enough to notice
  constructor(x, y, does, more = {}) {
    Object.assign(this, { thousand: 'small', who: gcOf().many++, x: Math.round(x), y: Math.round(y), does, since: cb.g, act: 'daze', dir: Math.floor(Math.random() * 8), side: 0, slot: 0, from: [x, y], top: 0, to: null, arc: 0, long: 400, tips: 0, mark: null, dazed: 1544, warm: 0, angle: 0, inRing: false, held: false, up: 0, dead: false, flash: 0 }, more); bdAdd(this);
  }
  static falls(x, y, top, to, long, more = {}) { return new GcSmall(x, y, 'falls', { act: 'ball', top, up: top, to: avKept(GC_FIELD, ...to).map(Math.round), long, ...more }); }
  sortY() { return this.y; }
  free() { return !this.dead && (this.does === 'dazed' || this.does === 'home' || this.does === 'round'); }                // it is on its own, down in the wheat
  near() { return this.free() ? { x: this.x, y: this.y } : { x: -999, y: -999 }; }
  aims() { return this.free() && this.does === 'round'; }
  struck() { if (this.free()) gcLetsGo(this); }
  now(does, act) { this.does = does; this.since = cb.g; this.act = act; }
  freesIt(wide) {                                       // it straightens up, its hood falls back, and it is a light
    this.now('light', 'light'); this.dead = true; if (this.mark) this.mark.off = true; this.flash = 0; gcGoes(this.x, this.y - 8 - this.up, wide, null, 200); gcOnce('free', 32, 32, 16, 22, 6, 55, this.x, this.y - this.up, true);
  }
  walks(x, y, fast, step) {                            // -> it is there
    const dx = x - this.x, dy = y - this.y, d = Math.hypot(dx, dy), px = fast * step, there = d <= px + 0.5; if (there) { this.x = x; this.y = y; } else { this.x += dx / d * px; this.y += dy / d * px * 0.8; } if (d > 2) this.dir = glDir(Math.atan2(dy, dx) * 180 / Math.PI); return there;
  }
  update(step) {
    const e = gcIt(), h = cb.hero, ms = cb.g - this.since, st = gcAct(e)?.st; if (!e) { this.until = cb.g; return; }
    switch (this.does) {
      case 'holds': { const [fx, fy] = gcFoot(e, this.side), [ux, uy] = uv((this.slot + 0.5) * 360 / GC_BASE), x = fx + ux * 14, y = fy + uy * 8; if (this.walks(x, y, GC_GOES, step)) { this.act = 'push'; this.dir = glDir(Math.atan2(fy - y, fx - x) * 180 / Math.PI); } else this.act = 'run'; break; }
      case 'falls': {
        const k = bdHeld(ms / this.long, 0, 1), [x0, y0] = this.from, [x1, y1] = this.to; let q = k;
        if (this.tips) { const a = 0.44 + (Math.PI / 2 - 0.44) * k * k; q = Math.sin(a); this.up = this.tips * Math.cos(a) + 4 * Math.sin(k * Math.PI) * gcPick(this.who, 3); } else this.up = this.top * (1 - k * k) + this.arc * 4 * k * (1 - k);          // (with the whole tower, faster and faster)
        this.x = x0 + (x1 - x0) * q; this.y = y0 + (y1 - y0) * q; if (this.mark) this.mark.fill = k;
        if (k >= 1) { this.up = 0; [this.x, this.y] = this.to; if (this.mark) { const M = this.mark; this.mark = null; M.landed = cb.g; gcHarms('sow', (x, y) => M.holds(Math.round(x), Math.round(y)), this.x, this.y); cbImpact('step-dust', this.x, this.y); } this.now('dazed', 'daze'); } break;
      }
      case 'dazed': if (ms >= this.dazed) this.now('home', 'run'); break;
      case 'home': if (this.walks(e.x, e.y + (gcElse(e) ? 2 : 0), GC_RUNS, step)) { this.until = cb.g; return; } break;
      case 'round':
        if (st !== 'rounds') { this.dazed = 594 + Math.random() * 594; this.now('dazed', 'daze'); }                        // there is nobody any more to hold on to
        else { const there = this.walks(...gcRingAt(e, this.angle), GC_CLOSES, step); this.act = there || gcCloses(e) ? 'push' : 'run'; if (this.act === 'push') this.dir = glDir(angTo(this, h)); } break;
      case 'light': if (ms >= 3 * GC_STEP) this.until = cb.g; return;
    }
    if (this.does === 'dazed' || this.does === 'home' || this.does === 'holds' && gcHere(e)) { this.warm = gcLit(this.x, this.y) ? this.warm + step : 0; if (this.warm >= (this.does === 'holds' ? GC_AT_WORK : GC_NOTICES)) gcLetsGo(this, false); }          // it is light here. It isn't afraid any more
  }
  draw(ctx) {
    if (cb.g < this.since && this.does === 'falls') return; const [i0, n, each] = GC_DOES[this.act], lit = this.act === 'light', i = Math.floor(Math.max(0, cb.g - this.since + (lit ? 0 : this.who * 97)) / each), col = i0 + (lit ? Math.min(i, n - 1) : i % n), row = this.who % 3 * 8 + this.dir, x = Math.round(this.x), y = Math.round(this.y);
    if (!lit) groundShadow(ctx, x, y, 4.5, 2); (cb.g < this.flash ? bwLit(ctx, GC_PIC.small, col, row, 18, 18, x - 9, y - 15 - Math.round(this.up)) : blit(ctx, GC_PIC.small, col * 18, row * 18, 18, 18, x - 9, y - 15 - Math.round(this.up)));
  }
}
const gcReaches = (way, which) => [...GC_FINGERS.map(([a, n]) => [way * 45 + a, n]), [way * 45 + GC_THUMB[0] * (which ? 1 : -1), GC_THUMB[1]]];                                      // its fingers: which way, how long
function gcHolds(px, py, x, y, way, which) {           // it is under the hand. (Between two fingers it isn't)
  const q = { x: px - x, y: (py - y) / BK_FLAT }; return Math.hypot(q.x, q.y) <= GC_PALM || gcReaches(way, which).some(([a, n]) => { const [ux, uy] = uv(a); return segDist(q, { x: 0, y: 0 }, { x: ux * (n - GC_THICK), y: uy * (n - GC_THICK) })[0] <= GC_THICK; });
}
class GcHand {                                         // its hand, made of whoever has climbed out along its arm. It is there to be struck, too. Then it falls apart, and all of them run home
  constructor(x, y, top, to, way, which, long) { Object.assign(this, { thousand: 'hand', ground: true, x, y, from: [x, y], top, up: top, to: to.map(Math.round), way, which, long, does: 'comes', since: cb.g, flash: 0, dead: false }); bdAdd(this); }
  lying() { return !this.dead && (this.does === 'lies' || this.does === 'slides'); }
  near(x, y) { if (!this.lying()) return { x: -999, y: -999 }; const d = lcFar(x, y, this.x, this.y), k = Math.min(1, GC_PALM / (d || 1)); return { x: this.x + (x - this.x) * k, y: this.y + (y - this.y) * k }; }
  aims() { return this.lying() && gcHere(gcIt()); }
  struck() { if (this.lying()) gcHandStruck(this); }
  lies() { this.does = 'lies'; this.since = cb.g; [this.x, this.y] = this.to; this.up = 0; }
  slides(to, long) { this.does = 'slides'; this.since = cb.g; this.from = [this.x, this.y]; this.to = to.map(Math.round); this.long = long; }
  fallsApart() {                                       // the ones it was made of sit there, and hold their heads
    if (this.dead) return; this.dead = true; this.until = cb.g; for (const [a, long] of gcReaches(this.way, this.which)) {
      const n = long > 60 ? 3 : 2, [ux, uy] = bkToward(a); for (let j = 0; j < n; j++) { const r = 20 + (long - 24) * j / (n - 1), x = this.x + ux * r, y = this.y + uy * r; GcSmall.falls(x, y, 5, [x + ux * 6, y + uy * 6], 200, { arc: 7, dazed: 831 + Math.random() * 831 }); }
    }
  }
  update() {
    const k = bdHeld((cb.g - this.since) / this.long, 0, 1), goes = q => { this.x = this.from[0] + (this.to[0] - this.from[0]) * q; this.y = this.from[1] + (this.to[1] - this.from[1]) * q; }; if (this.does === 'comes') { goes(k); this.up = this.top * (1 - k * k); } else if (this.does === 'slides') goes(k * k);
  }
  draw(ctx) {
    const col = this.does === 'comes' ? 0 : this.does === 'lies' && cb.g - this.since < 170 ? 1 : 2, row = this.way + 8 * this.which, x = Math.round(this.x) - 72, y = Math.round(this.y) - 56 - Math.round(this.up); if (cb.g < this.flash) bwLit(ctx, GC_PIC.hand, col, row, 144, 104, x, y); else blit(ctx, GC_PIC.hand, col * 144, row * 104, 144, 104, x, y);
  }
}
class GcArm {                                          // from its wrist to where its hand is, one behind the other: they climb out along it
  constructor(hand) { Object.assign(this, { thousand: 'arm', hand, which: hand.which, back: null, x: hand.x, y: hand.y, there: [hand.x, hand.y] }); bdAdd(this); }
  sortY() { return this.y; }
  update() { const o = this.hand; if (!o.dead) { this.there = [o.x, o.y - o.up - 6]; this.x = o.x; this.y = o.y - 5; } else this.back ??= cb.g; if (this.back !== null && cb.g - this.back > 240 || gcElse(gcIt())) this.until = cb.g; }
  draw(ctx) {
    const e = gcIt(), a = gcAt(e, gcPart(e, 2 + this.which)), b = this.there, k = this.back === null ? 1 : 1 - (cb.g - this.back) / 240, dx = b[0] - a[0], dy = b[1] - a[1], far = Math.hypot(dx, dy), n = Math.floor(far / 6.5), goes = this.back === null ? cb.g / 46 % 6.5 / 6.5 : 0;
    const one = (x, y, i) => blit(ctx, GC_PIC.small, 0, ((gcPick(i, 5) < 0.7 ? 6 : 2) + 8 * (i % 3)) * 18, 18, 14, Math.round(x) - 9, Math.round(y) - 9);
    for (let i = 0; i < n; i++) { const u = (i + goes) / Math.max(1, n); if (u > k) continue; const x = a[0] + dx * u, y = a[1] + dy * u - far * 0.64 * u * (1 - u), t = 5 - 4 * u; one(x, y, i); if (u < 0.55 && far) one(x - dy / far * t, y + dx / far * t, i + 40); }          // (it is thicker where it leaves its body)
  }
}

// ---- how it goes on
function gcStart(e, A) {
  const K = gcOf(), h = cb.hero, a = e.act = { kind: 'thousand', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true }; if (!K.on) { gcBegins(e, a); return; } if (K.last) { gcEnds(e); return; } if (e.phase > 1 && !K.roused) { K.roused = true; K.turn = 0; }                     // in the second half the first thing is to make room for him
  const turns = GC_TURNS[gcHalf(e)]; let id = turns[K.turn % turns.length]; if (id === 'tower' && cb.g - K.fell < GC_AGAIN) { K.turn++; id = turns[K.turn % turns.length]; }                                 // (it has only just lain there)
  if (id !== 'stride' && id !== 'sow' && lcFar(h.x, h.y, e.x, e.y) > GC_AFAR) id = 'stride'; else K.turn++; gcGoesOn(e, a, id);                                                                            // it comes nearer first
}
function gcEnter(e, a, st) { a.st = st; a.g0 = cb.g; a.did = false; e.since = cb.g; e.away = false; e.outside = ['waits', 'tips', 'holds', 'ends'].includes(st); }
function gcInto(e, st) { const a = gcAct(e) ?? (e.act = { kind: 'thousand', A: gcMove('stride'), g0: cb.g, hit: Infinity, x: e.x, y: e.y, struck: true }); a.end = Infinity; a.rest = undefined; gcEnter(e, a, st); }                  // whatever it was about to do
function gcRests(e, a, ms = BOSSES[e.boss].rest[gcHalf(e)]) { const K = gcOf(); K.lands = null; K.sun.shown = false; e.outside = false; a.end = cb.g; a.rest = ms; }
function gcOff() {                                     // what it was about to do is off
  const K = gcOf(); for (const m of K.marks) if (!m.small && m.landed === null) m.off = true; K.print = K.evening = null; K.hands = []; for (const kind of ['hand', 'arm']) for (const o of gcAll(kind)) { o.dead = true; o.until = cb.g; }
}
const gcFaces = e => { e.aim = bkSees(e, cb.hero.x, cb.hero.y); };
function gcBegins(e, a) {                              // the Eclipse Fields, at noon. (There are no broken columns, but sheaves)
  const K = gcOf(); K.on = true; [e.x, e.y] = [120, 158]; e.aim = 90; ssTurned(e); PILLARS.length = 0; for (const [x, y] of GC_SHEAVES) PILLARS.push(Object.assign([x - 12, y, 24, 7], { hall: true }));
  bdAdd({ thousand: 'air', ground: true, update: step => gcLives(e, step) }); for (const [i, [x, y]] of GC_SHEAVES.entries()) bdAdd({ thousand: 'sheaf', sortY: () => y, draw: ctx => blit(ctx, GC_PIC.sheaf, Math.floor((cb.g + i * 300) / 700) % 2 * 44, gcLit(x, y + 3) ? 48 : 0, 44, 48, x - 22, y - 43) });
  bdAdd({ thousand: 'tuft', sortY: () => cb.hero.y + 0.1, draw: gcTuft }); bdAdd({ thousand: 'sun', sortY: () => K.sun.y, draw: gcSun }); bdAdd({ thousand: 'sky', over: true, draw: ctx => { gcMotes(ctx); gcGlow(ctx, e); gcCount(ctx); } }); gcEnter(e, a, 'waits'); gcGathers(e);
}
function gcLives(e, step) {                            // whatever it does
  const K = gcOf(), t = cb.g; K.marks = K.marks.filter(m => !m.off && (m.landed === null || t - m.landed < 60)); if (!e.dead && !e.scripted) gcHad(e, null); for (const m of K.motes) if (m.wide && t - m.at >= GC_FLIES) { gcWarms(...m.to, m.wide); m.wide = 0; } gcGrows();
  K.trod = K.trod.filter(q => t - q.born < 5720); const left = e.scripted ? 0 : Math.ceil(1000 * e.hp / e.max), by = Math.max(30, Math.abs(K.shown - left) * 5) * step / 1000; K.shown = K.shown > left ? Math.max(left, K.shown - by) : Math.min(left, K.shown + by);
  if (K.tally[1]) { const [v, n, x, y] = K.tally; cb.nums.push({ v, x: x / n, y: y / n - 8, g0: t, el: 'gold', big: true }); K.tally = [0, 0, 0, 0]; } if (K.print?.landed !== null && t - K.print?.landed > 60) K.print = null; if (K.bare !== null && !e.act && gcHere(e)) gcTotters(e);           // (one number for all that a blow has let go)
}
function gcGathers(e) {                                // five go to each of its feet
  const K = gcOf(); K.bare = null; K.worn = [0, 0]; for (const side of [0, 1]) { const there = gcHolding(side).map(s => s.slot); for (let i = 0; i < GC_BASE; i++) if (!there.includes(i)) new GcSmall(e.x + gcRand(-14, 14), e.y + gcRand(-3, 5), 'holds', { side, slot: i, held: true, act: 'run' }); }
}
function gcGoesOn(e, a, id) {
  const K = gcOf(), h = cb.hero; [e.x, e.y] = [Math.round(e.x), Math.round(e.y)]; a.id = id; a.A = gcMove(id); gcFaces(e); const soon = ms => bdAhead(h, ms);
  if (id === 'stride') { K.steps = K.strides % 2 ? GC_STRIDES[gcHalf(e)] : 2; K.strides++; if (!gcStrides(e, a, 'start')) gcGoesOn(e, a, 'hand'); }                                                           // (it stands at the edge, and reaches out instead)
  else if (id === 'hand') { const at = avKept([10, 56, 230, 298], ...soon(190)), way = gcDir(at[0] - e.x, at[1] - e.y), [ux, uy] = bkToward(way * 45); e.aim = way * 45; K.palm = [at[0] - ux * 9, at[1] - uy * 9].map(Math.round); K.handway = way; K.print = { x: K.palm[0], y: K.palm[1], way, fill: 0, landed: null }; gcEnter(e, a, 'hand_up'); }
  else if (id === 'sow') gcEnter(e, a, 'sow_up');
  else if (id === 'tower') { K.way = uv(gcView(e) * 45); K.evening = { x: e.x, y: e.y, way: K.way }; a.mark = null; gcEnter(e, a, 'tower_up'); }
  else if (id === 'clap') { K.middle = avKept([30, 80, 210, 280], ...soon(140)).map(Math.round); K.handway = gcDir(K.middle[0] - e.x, K.middle[1] - e.y); e.aim = K.handway * 45; a.mark = gcMark(avLane(...gcHandsAt(1), ...gcHandsAt(0), GC_CLAP[1])); gcEnter(e, a, 'clap_up'); }
  else { K.middle = [h.x, h.y]; gcEnter(e, a, 'rounds'); for (let i = 0; i < GC_ROUND.many; i++) { const [x, y] = gcFoot(e, i % 2); new GcSmall(x + gcRand(-8, 8), y + gcRand(0, 6), 'round', { angle: 360 * i / GC_ROUND.many, inRing: true, act: 'run' }); } }
  if (id !== 'stride' && gcFirst(id)) cbLog({ hand: 'Its hand: between its fingers there is room', sow: 'It sows them over the field', tower: 'Its shadow is as long as it is tall', clap: 'It claps. One hears nothing', round: 'There is always room for one more' }[id]);
}

// ---- In Its Stride
function gcStrides(e, a, act) {                        // the foot that is behind comes, and comes down as near to him as a step brings it that way, or half a turn to either side of it. -> false: there is no room for that, or it would only go past him
  const K = gcOf(), h = cb.hero, foot = act === 'cross_l' ? 1 : 0, kind = act === 'start' ? 'start' : 'cross', go = BOSSES[e.boss].go[kind], at = GC_LANDS[kind], stands = gcFoot(e, 1 - foot), goal = bdAhead(h, 260); let best = null, least = Infinity;
  for (const turn of [0, 1, -1]) {
    const d = (Math.round(e.aim / 45) + turn + 16) % 8, [sx, sy] = gcSeen(gcDown(gcPart(e, 1 - foot, act, 0)), d), [ux, uy] = gcAhead(d), x = stands[0] - sx, y = stands[1] - sy, bx = x + ux * (go.at(-1) + 10), by = y + uy * (go.at(-1) + 10), [lx, ly] = gcSeen(gcDown(gcPart(e, foot, act, at)), d), land = [x + ux * go[at] + lx, y + uy * go[at] + ly], [kx, ky] = avKept(GC_ROOM, bx, by);
    if (Math.hypot(bx - kx, by - ky) > 6) continue; let good = lcFar(...land, ...goal) + Math.abs(turn) * 5 + (gcLit(...land) ? 16 : 0); if (by > h.y - 8 && Math.abs(bx - h.x) < 34) good += 26; if (good < least) { least = good; best = { d, from: [x, y], land }; }          // (it would stand before him, and one wouldn't see him)
  }
  if (!best || lcFar(...best.land, ...goal) > Math.max(34, lcFar(...stands, ...goal))) return false; K.by = foot; gcEnter(e, a, 'strides'); a.anim = act; e.aim = best.d * 45; ssTurned(e); K.from = best.from; K.lands = [];
  K.lands[1 - foot] = stands; K.lands[foot] = best.land; a.mark = gcMark(avDisc(...best.land.map(Math.round), GC_FOOT)); return true;
}
function gcStrideOn(e, a, ms) {
  const K = gcOf(), kind = a.anim === 'start' ? 'start' : a.anim === 'stop' ? 'stop' : 'cross', go = BOSSES[e.boss].go[kind], beat = GC_BEAT[gcHalf(e)], i = Math.min(go.length - 1, Math.floor(ms / beat)), [ux, uy] = gcAhead(gcView(e)); [e.x, e.y] = [Math.round(K.from[0] + ux * go[i]), Math.round(K.from[1] + uy * go[i])];
  if (kind !== 'stop') { a.mark.fill = bdHeld(ms / (beat * GC_LANDS[kind]), 0, 1); if (!a.did && i >= GC_LANDS[kind]) { a.did = true; gcTreads(e, a); } } if (ms < go.length * beat) return; if (kind === 'stop') { gcRests(e, a); return; }
  if (--K.steps > 0 && gcStrides(e, a, a.anim !== 'cross_l' ? 'cross_l' : 'cross_r')) return; K.from = [e.x, e.y]; gcEnter(e, a, 'strides'); a.anim = 'stop'; const [fx, fy] = gcSeen(gcDown(gcPart(e, 0, 'stop', 3)), gcView(e)), last = BOSSES[e.boss].go.stop.at(-1); K.lands[0] = [e.x + ux * last + fx, e.y + uy * last + fy];           // and the other one comes after
}
function gcTreads(e, a) {
  const K = gcOf(), [x, y] = K.lands[K.by]; a.mark.landed = cb.g; gcHarms('step', (px, py) => a.mark.holds(Math.round(px), Math.round(py)), x, y); gcThuds(x, y, 3); if (K.trod.length >= 9) K.trod.shift(); K.trod.push({ x: Math.round(x), y: Math.round(y), born: cb.g });
  for (let i = 0; i <= gcHalf(e); i++) { const [ux, uy] = bkToward(Math.random() * 360), r = gcRand(28, 44); GcSmall.falls(x + gcRand(-4, 4), y, gcRand(34, 60), [x + ux * r, y + uy * r], 420, { dazed: 1781 }); }                                                                              // and somebody loses his hold
}

// ---- The Hand, and Not a Sound
function gcFlings(e, which, to, way, long, act) { const K = gcOf(), p = gcPart(e, 2 + which, act, 1), [x, y] = gcAt(e, gcDown(p)), o = new GcHand(x, y, p[2], to, way, which, long); K.hands.push(o); new GcArm(o); K.blowsOnHand = 0; }
const gcHandsAt = which => { const K = gcOf(), [ux, uy] = bkToward(K.handway * 45 + (which ? -90 : 90)); return [K.middle[0] + ux * GC_CLAP[0], K.middle[1] + uy * GC_CLAP[0]]; };         // where that hand lies before it claps: to its own side of him
const gcGone = () => gcOf().hands.every(o => o.dead);
function gcFallApart() { const K = gcOf(); for (const o of K.hands) o.fallsApart(); K.hands = []; }

// ---- A Handful
function gcSows(e, a, i) {                             // over the whole field, as its arm swings, and one of them where he will be
  const h = cb.hero, back = a.st === 'sows_back', p = gcPart(e, 2, back ? 'sow_back' : 'sow', 1 + Math.min(2, Math.floor(i / 3))), [hx, hy] = bdAhead(h, 590), dx = hx - e.x, dy = (hy - e.y) / BK_FLAT, u = i / (GC_SOWS - 1), turn = -1 + 2 * (back ? 1 - u : u), far = bdHeld(Math.hypot(dx, dy), 44, 150) * [0.62, 1.12, 0.82, 1, 1.05, 0.7, 1.2][i];
  const [ux, uy] = bkToward(Math.atan2(dy, dx) * 180 / Math.PI + turn * 54.4), long = gcHalf(e) ? 665 + 40 * i : 760 + 48 * i, [x, y] = gcAt(e, gcDown(p)), s = GcSmall.falls(x, y, p[2], [e.x + ux * far, e.y + uy * far], long, { arc: 20, dazed: 1544 }); s.mark = gcMark(Object.assign(avDisc(...s.to, 11), { small: true }));
}

// ---- Like a Tower, and when it totters
function gcAims(e, a, k, step) {
  const K = gcOf(), h = cb.hero; if (k < 0.55) {       // its shadow goes round to him
    const [wx, wy] = gcWay(h.x - e.x, h.y - e.y), now = Math.atan2(K.way[1], K.way[0]) * 180 / Math.PI, d = angDiff(Math.atan2(wy, wx) * 180 / Math.PI, now), most = 0.164 * step; K.way = uv(now + bdHeld(d, -most, most)); e.aim = glDir(Math.atan2(K.way[1], K.way[0]) * 180 / Math.PI) * 45;
  } else a.mark ??= gcMark(avLane(e.x, e.y, e.x + K.way[0] * GC_TALL, e.y + K.way[1] * BK_FLAT * GC_TALL, GC_FALLS)); if (K.evening) K.evening.way = K.way; if (a.mark) a.mark.fill = bdHeld((k - 0.55) / 0.45, 0, 1);
}
const gcFits = (x, y, [ux, uy]) => { let n = GC_TALL; while (n > 40 && !avIn(GC_LANDS_IN, x + ux * n, y + uy * BK_FLAT * n)) n -= 3; return n; };                                        // so far its head gets that way: it comes down where one can see it
function gcComesDown(e, a, onHim) {                    // it comes apart as it falls, and each of them falls where it stood
  const K = gcOf(), S = K.sun; a.harms = onHim; if (!onHim) K.way = uv(gcView(e) * 45 + 180); const [ux, uy] = K.way, n = gcFits(e.x, e.y, K.way); K.from = [e.x, e.y]; K.lies = [Math.round(e.x + ux * n), Math.round(e.y + uy * BK_FLAT * n)]; gcEnter(e, a, 'tips'); K.fell = cb.g; K.lands = null; S.shown = true;
  for (const [high, off] of GC_PLACES) { const far = high * GC_TALL / 140, o = off * gcRand(0.9, 2.3), x = e.x - uy * off * 0.6, y = e.y + ux * off * 0.6 * BK_FLAT; GcSmall.falls(x, y, 0, [e.x + ux * far - uy * o, e.y + (uy * far + ux * o) * BK_FLAT], gcFor(e, 'tips') + Math.random() * 60, { tips: high, dazed: 1366 + Math.random() * 1069 }); }
  for (const s of gcSmall('holds')) { s.dazed = 1069 + Math.random() * 831; s.now('dazed', 'daze'); } gcTips(e, a, 0);                                                                      // and those at its feet have nothing to hold any more
}
function gcTips(e, a, ms) {
  const K = gcOf(), S = K.sun, k = bdHeld(ms / gcFor(e, 'tips'), 0, 1), q = 0.44 + (Math.PI / 2 - 0.44) * k * k; [S.x, S.y] = [0, 1].map(i => Math.round(K.from[i] + (K.lies[i] - K.from[i]) * Math.sin(q))); S.up = 146 * Math.cos(q); if (k < 1) return;
  S.up = 0; vgShakes(7, 420); for (let i = 0; i < 3; i++) gcThuds(K.from[0] + (K.lies[0] - K.from[0]) * (0.3 + 0.35 * i), K.from[1] + (K.lies[1] - K.from[1]) * (0.3 + 0.35 * i), 0); if (a.harms && a.mark) { a.mark.landed = cb.g; gcHarms('tower', (x, y) => a.mark.holds(Math.round(x), Math.round(y)), ...K.from); }
  K.evening = null; K.from = K.lies; K.lies = avKept(GC_LIES_IN, ...K.lies); [e.x, e.y] = K.lies; K.place = avKept(GC_BUILDS_IN, ...K.lies); K.bare = null; gcEnter(e, a, 'apart'); if (gcFirst('apart')) cbLog('The black sun lies in the wheat, and all of them sit there. Strike it, and them');
}
function gcApart(e, a, ms, step) {                     // the black sun lies in the wheat, and whoever gets up runs to it. They carry it to where they will stand
  const K = gcOf(), S = K.sun, h = cb.hero; if (ms > 900) K.place = avKept(GC_BUILDS_IN, K.lies[0], Math.min(K.lies[1], h.y - 14)); const d = Math.hypot(K.place[0] - e.x, K.place[1] - e.y);                                                                                                              // (behind him, as we see it)
  if (ms > 1100 && d > 1) { const px = Math.min(d, GC_CARRY * step); e.x += (K.place[0] - e.x) / d * px; e.y += (K.place[1] - e.y) / d * px; } const k = K.from[0] === K.lies[0] && K.from[1] === K.lies[1] ? 1 : bdHeld(ms / GC_ROLLS, 0, 1);
  [S.x, S.y] = k >= 1 ? [Math.round(e.x), Math.round(e.y)] : [0, 1].map(i => Math.round(K.from[i] + (K.lies[i] - K.from[i]) * k)); S.up = 80 * k * (1 - k); if (ms < gcFor(e, 'apart') && !(ms > 1800 && gcSmall('dazed', 'home', 'falls').length <= 2 && d <= 1)) return;
  [e.x, e.y] = K.place.map(Math.round); S.shown = false; e.aim = glDir(angTo(e, h)) * 45; ssTurned(e); gcEnter(e, a, 'builds');
}
function gcTotters(e) {                                // nobody holds this foot any more. It goes over, away from Lio, where there is room for it
  const h = cb.hero, K = gcOf(); gcOff(); let best = 0, least = Infinity; for (let d = 0; d < 8; d++) { const w = uv(d * 45), [tx, ty] = gcWay(h.x - e.x, h.y - e.y), bad = (GC_TALL - gcFits(e.x, e.y, w)) * 0.8 + 60 * (1 + w[0] * tx + w[1] * ty); if (bad < least) { least = bad; best = d; } }
  K.way = uv(best * 45); e.aim = (best + 4) % 8 * 45; K.bare = null; K.lands = null; gcInto(e, 'totters'); e.act.mark = null; cbLog('Nobody holds that foot any more: it totters');
}

// ---- Room for One More
const gcCloses = e => gcAct(e)?.st === 'rounds' && cb.g - e.act.g0 > GC_ROUND.late;
const gcShuts = e => bdHeld((cb.g - e.act.g0 - GC_ROUND.late) / (gcFor(e, 'rounds') - GC_ROUND.late), 0, 1);
const gcRingAt = (e, angle) => { const K = gcOf(), k = gcShuts(e), [ux, uy] = bkToward(angle + k * 51.6), r = GC_ROUND.from + (GC_ROUND.to - GC_ROUND.from) * k; return [K.middle[0] + ux * r, K.middle[1] + uy * r]; };
function gcClosesUp(e, a) {                            // one of them is a light. The others close the gap, until there are too few of them for that
  const left = gcSmall('round').sort((p, q) => p.angle - q.angle); if (left.length < GC_ROUND.needs) { gcRests(e, a, BOSSES[e.boss].rest[1] + 356); cbLog('There are too few of them for a round'); return; } left.forEach((s, i) => { s.angle = left[0].angle + 360 * i / left.length; });
}
function gcTakes(e, a, h) {                            // there is always room for one more: he is in it
  const K = gcOf(); K.inside = true; K.taken = [h.x, h.y - 14]; K.blows = 0; K.had = cb.g; e.aim = (e.x < 80 ? 1 : e.x > 160 ? 3 : 2) * 45;                                                  // (one sees where he comes out)
  const by = { x: e.x, y: e.y + 1, cuts: () => gcFromIn(e, by) }; Object.assign(h, { held: { by, until: Infinity }, hidden: { from: 0, to: Infinity }, seq: null, slide: null, knock: null, toss: null, ride: null }); cb.charging = cb.down = null; cb.queued = false; cb.combo = 0; h.busyUntil = cb.g;
  for (const s of gcSmall('round')) s.now('home', 'run'); gcEnter(e, a, 'holds'); K.glow = true; vgShakes(3, 200); cbLog('He is in it. Strike!');
}
function gcFromIn(e) {
  const K = gcOf(), a = gcAct(e); if (!K.inside || a?.st !== 'holds' || cb.g - a.g0 < 300 || cb.g - K.had < 110) return; K.had = cb.g; K.blows++; const [x, y] = gcHeart(e); K.lit = [Math.round(x - e.x), Math.round(y - e.y)]; e.flashUntil = cb.g + 66; vgShakes(3, 140); gcGoes(x, y, 19); gcLoses(e, GC_HOLD, x, y);
  if (K.blows < GC_ROUND.out) return; gcLetsOut(e, false); gcTotters(e); e.act.g0 -= gcFor(e, 'totters') - 200; cbLog('One of them in there has had enough of the dark');                       // so it comes down from in there, too
}
function gcLetsOut(e, thrown) {
  const K = gcOf(), h = cb.hero; if (!K.inside) return; K.inside = K.glow = false; h.held = h.hidden = null; const [ux, uy] = bkToward(gcView(e) * 45); [h.x, h.y] = avKept([20, 66, 220, 288], e.x + ux * 22, e.y + uy * 22).map(Math.round); h.inv = 0; cb.stepFrom = null;
  if (thrown) { gcHarms('round', () => true, e.x, e.y); return; } const ang = Math.atan2(uy, ux) * 180 / Math.PI; h.knock = { ang, v: 36, ms: 480, until: cb.g + 480 }; h.toss = { g0: cb.g, ms: 480, hgt: 24 }; h.inv = cb.g + 980; h.aim = ang; h.face = dirOf8(ang);
}

// ---- one step of a move; at its end it rests (gbStep)
function gcStepOn(e, step) {
  const a = e.act, K = gcOf(), h = cb.hero, ms = cb.g - a.g0, all = gcFor(e, a.st), over = ms >= all, k = bdHeld(ms / all, 0, 1), next = st => gcEnter(e, a, st), once = (at, fn) => { if (!a.did && ms >= at) { a.did = true; fn(); } };
  if (K.bare !== null && ['hand_up', 'hand_lies', 'hand_back', 'sow_up', 'sows', 'sows_back', 'tower_up', 'clap_up', 'clapped'].includes(a.st)) { gcTotters(e); return; }
  switch (a.st) {
    case 'waits':
      if (ms >= 500 && gcFirst('bubble')) { const [x, y] = gcHead(e); gcBubble(x + 14, y - 6, 1000); } if (ms >= 1500 && gcFirst('talk')) { ldSays(120, 266, "IT DOESN'T EVEN TALK.", 500, true); cbLog('Coralie: "It doesn\'t even talk."'); }
      if (over) { ldSays(120, 266, "THAT'S WORSE.", 700, true); cbLog('"That\'s worse."'); gcRests(e, a, 240); } break;
    case 'strides': gcStrideOn(e, a, ms); break;
    case 'hand_up': if (K.print) K.print.fill = k; if (over) next('hand_out'); break;
    case 'hand_out':
      once(GC_STEP, () => gcFlings(e, 0, K.palm, K.handway, 166, 'reach')); if (!over) break;
      K.hands[0].lies(); if (K.print) K.print.landed = cb.g; gcHarms('hand', (x, y) => gcHolds(x, y, ...K.palm, K.handway, 0), ...K.palm); gcThuds(...K.palm, 4); next('hand_lies'); break;
    case 'hand_lies': if (over || gcGone()) { gcFallApart(); next('hand_back'); } break;
    case 'hand_back': if (over) gcRests(e, a); break;
    case 'sow_up': gcFaces(e); if (over) { K.sown = 0; next('sows'); } break;
    case 'sows': case 'sows_back':
      while (K.sown < GC_SOWS && ms >= GC_STEP * (1 + 2.6 * K.sown / GC_SOWS)) gcSows(e, a, K.sown++); if (!over) break; if (a.st === 'sows' && gcHalf(e)) { K.sown = 0; next('sows_back'); } else gcRests(e, a); break;
    case 'tower_up': gcAims(e, a, k, step); if (over) next('tower_falls'); break;
    case 'tower_falls': if (over) gcComesDown(e, a, true); break;
    case 'tips': gcTips(e, a, ms); break;
    case 'totters': if (over) next('topples'); break;
    case 'topples': if (over) gcComesDown(e, a, false); break;
    case 'apart': gcApart(e, a, ms, step); break;
    case 'builds': if (over) { gcGathers(e); if (K.last) gcEnds(e); else gcRests(e, a, BOSSES[e.boss].rest[gcHalf(e)] / 2); } break;
    case 'clap_up': a.mark.fill = k; if (over) { next('claps'); for (const w of [0, 1]) gcFlings(e, w, gcHandsAt(w), K.handway, 166, 'clap'); } break;
    case 'claps':
      for (const o of K.hands) if (o.does === 'comes' && ms >= 166) { o.lies(); gcThuds(o.x, o.y, 2); } if (over) { next('clapped'); for (const o of K.hands) { const [x, y] = gcHandsAt(o.which), [ux, uy] = bdUnit(x - K.middle[0], y - K.middle[1]); o.slides([K.middle[0] + ux * 21, K.middle[1] + uy * 21], 166); } } break;
    case 'clapped':
      once(166, () => { a.mark.landed = cb.g; gcHarms('clap', (x, y) => a.mark.holds(Math.round(x), Math.round(y)), ...K.middle); for (const o of K.hands) if (!o.dead) o.lies(); gcThuds(...K.middle, 5); gcBubble(K.middle[0], K.middle[1] - 14, 500); }); if (over || a.did && gcGone()) { gcFallApart(); next('hand_back'); } break;
    case 'rounds': {
      const dx = h.x - K.middle[0], dy = h.y - K.middle[1], d = Math.hypot(dx, dy), px = Math.min(d, GC_ROUND.after * step); if (d) { K.middle[0] += dx / d * px; K.middle[1] += dy / d * px; } gcFaces(e); if (!over) break;
      if (lcFar(h.x, h.y, ...K.middle) <= GC_ROUND.to + 6 && cb.g - cb.lastStep > 300 && !h.slide && !h.held && !ssAloft(h)) gcTakes(e, a, h); else gcRests(e, a); break;
    }
    case 'holds': if (h.held) { h.held.by.x = e.x; h.held.by.y = e.y + 1; } if (over) { next('spits'); K.glow = false; } break;
    case 'spits': once(GC_STEP, () => { gcLetsOut(e, true); cbLog('It has had enough of him, and spits him out'); }); if (over) gcRests(e, a); break;
    default: gcEndsSo(e, a, ms, over);
  }
}
function gcPose(e, a, t = cb.g) {                      // which of its drawings is up: [action, drawing]
  const A = BOSSES[e.boss].anims, loops = (act, ms) => { const [, n, d] = A[act]; return [act, Math.floor(ms / d) % n]; }; if (!a?.st) return loops('idle', Math.max(0, t - (e.since ?? 0))); const [, , act, seen] = GC_OWN[a.st], ms = Math.max(0, t - a.g0);
  if (a.st === 'strides') return [a.anim, Math.min(A[a.anim][1] - 1, Math.floor(ms / GC_BEAT[gcHalf(e)]))]; if (a.st === 'hand_lies') return ['reach', 2 + Math.floor(ms / 250) % 2]; if (a.st === 'ends') return ['death', ms < 1620 ? Math.floor(ms / 270) : Math.min(15, 6 + Math.floor((ms - 1620) / 125))];
  return seen ? [act, seen[bdHeld(Math.floor(ms / gcFor(e, a.st) * seen.length), 0, seen.length - 1)]] : loops(act, ms);
}

// ---- the end: they let go of each other
function gcEnds(e) {
  const K = gcOf(), h = cb.hero; gcOff(); gcLetsOut(e, false); e.scripted = true; e.hp = 0; e.venom = e.burn = e.chill = e.static = e.dazzleUntil = 0; e.frozenUntil = e.stunUntil = e.pinnedUntil = e.statueUntil = 0; for (const m of K.marks) m.off = true; for (const s of gcSmall('falls')) s.mark = null;
  e.aim = (Math.abs(h.x - e.x) < 40 ? 2 : h.x > e.x ? 1 : 3) * 45; ssTurned(e); gcInto(e, 'ends'); e.act.A = { id: 'lights', name: 'A thousand lights' }; cbLog('It looks at the sky. And they let go of each other');
}
function gcEndsSo(e, a, ms, over) {
  const K = gcOf(), i = gcPose(e, a)[1]; if (i >= 3 && gcFirst('light')) vgShakes(2, 500);
  if (i >= 5 && !K.dawn) { K.dawn = { at: cb.g, x: Math.round(e.x), y: Math.round(e.y) }; for (const s of gcAll('small')) if (!s.dead) s.freesIt(0); }
  if (i >= 6 && !e.away) for (let j = 6; j <= i; j++) if (gcFirst('up' + j)) { const high = [128, 112, 94, 76, 58, 42, 28, 16, 8, 3][j - 6]; for (let q = 0; q < 7; q++) gcGoes(e.x + gcRand(-17, 17), e.y - high + gcRand(-6, 8), 0, [Math.round(gcRand(14, 226)), Math.round(gcRand(46, 284))], q * 14); }
  if (ms > 2870) e.away = true; if (ms > 4300 && K.comes === null) { K.comes = cb.g; vgShakes(2, 1400); }                  // and on the horizon
  if (ms > 5200 && gcFirst('wave')) { ldSays(120, 43, "THAT'S NOT A WAVE.", 700, true); cbLog('Thorga: "That\'s not a wave."'); } if (ms > 7100 && gcFirst('all')) { ldSays(120, 43, "THAT'S EVERYTHING.", 1100, true); cbLog('"That\'s everything."'); } if (over) cbKill(e, {});
}

// ---- how it is seen
function gcFloor(ctx) {                                // over the floor, under everyone
  const K = cb.thousand; if (!K?.on) return; const t = cb.g, wind = Math.floor(t / GC_WIND) % 6 * 304; blit(ctx, GC_PIC.field, 0, wind, 240, 304, 0, 0);
  const p = glPad('gc-gold', 240, 304); if (K.dawn && gcWide() >= 400) blit(ctx, GC_PIC.field, 240, wind, 240, 304, 0, 0); else { p.drawImage(gcGold(K), 0, 0); p.globalCompositeOperation = 'source-in'; blit(p, GC_PIC.field, 240, wind, 240, 304, 0, 0); ctx.drawImage(p.canvas, 0, 0, 240, 304, 0, 0, 240, 304); if (K.dawn) ctx.drawImage(K.rim, 0, 0); }
  if (K.comes !== null) blit(ctx, GC_PIC.army, Math.min(3, Math.floor((t - K.comes) / 420)) * 240, 0, 240, 26, 0, 0);
  for (const q of K.trod) { const ms = t - q.born - 5200; blit(ctx, GC_PIC.print, (ms < 0 ? 0 : Math.min(2, 1 + Math.floor(ms / 260))) * 56, gcLit(q.x, q.y) ? 36 : 0, 56, 36, q.x - 28, q.y - 18); } if (K.evening) gcEvening(ctx, K.evening);
  for (const m of K.marks) if (!m.off && (m.landed === null || t - m.landed < 60)) m.draw(ctx); const P = K.print; if (P) blit(ctx, GC_PIC.mark, (P.landed !== null ? 4 : bdHeld(Math.ceil(P.fill * 4) - 1, 0, 3)) * 144, P.way * 104, 144, 104, P.x - 72, P.y - 56);
  const e = gcIt(); if (gcCloses(e) && Math.floor((t - e.act.g0) / 166) % 2 === 0) { const r = GC_ROUND.from + (GC_ROUND.to - GC_ROUND.from) * gcShuts(e) + 5, n = Math.ceil(r * 7); ctx.fillStyle = LC_RED; for (let i = 0; i < n; i++) { const [ux, uy] = bkToward(360 * i / n); ctx.fillRect(Math.round(K.middle[0] + ux * r), Math.round(K.middle[1] + uy * r), 1, 1); } }
}
function gcGold(K) {                                   // where it is light, as a mask (and in the end the light goes out over all of it, with a line of white at its edge: wheat.gdshader)
  if (K.pad && !K.dawn) return K.pad; const c = gcGold.canvas ??= Object.assign(document.createElement('canvas'), { width: 240, height: 304 }), q = c.getContext('2d'), d = gcGold.data ??= q.createImageData(240, 304), px = new Uint32Array(d.data.buffer), n = 240 * 304;
  if (!K.dawn) for (let i = 0; i < n; i++) px[i] = K.mask[i] ? 0xffffffff : 0;
  else {
    const D = K.dawn, wide = gcWide(), r = gcGold.rim ??= Object.assign(document.createElement('canvas'), { width: 240, height: 304 }), rq = r.getContext('2d'), rd = gcGold.edge ??= rq.createImageData(240, 304), rx = new Uint32Array(rd.data.buffer), line = lcHue(1, 246 / 255, 214 / 255); D.far ??= Float32Array.from({ length: n }, (_, i) => Math.hypot(i % 240 - D.x, (Math.floor(i / 240) - D.y) / 0.8));
    for (let i = 0; i < n; i++) { const f = D.far[i], y = Math.floor(i / 240); px[i] = y >= 25 && (K.mask[i] || f < wide - 9 || f < wide - 4 && (i % 240 + y) % 2 === 0) ? 0xffffffff : 0; rx[i] = y >= 25 && f >= wide - 4 && f < wide ? line : 0; } rq.putImageData(rd, 0, 0); K.rim = r;
  }
  q.putImageData(d, 0, 0); return K.pad = c;
}
function gcEvening(ctx, E) {                           // its shadow, as long as it is tall: that of a man in the evening, pixel by pixel, along any way over the ground (evening.gdshader)
  const key = E.way.map(v => v.toFixed(3)).join(), W0 = 160, H0 = 105, p = glPad('gc-evening', 320, 210); if (E.key !== key) {
    E.key = key; const d = gcEvening.data ??= p.createImageData(320, 210), px = new Uint32Array(d.data.buffer), [wx, wy] = E.way, shade = lcHue(0.42, 0.4, 0.6); px.fill(0);
    for (let j = 0, i = 0; j < 210; j++) for (let q = 0; q < 320; q++, i++) {
      const x = q - W0, y = (j - H0) / BK_FLAT, u = (x * wx + y * wy) / GC_TALL, r = Math.abs(x * wy - y * wx); if (u <= 0 || r > 20) continue;
      if (u < 0.47 ? r > 2 && r < 8 + 2 * u : u < 0.77 ? r < 9 + 14 * (u - 0.47) || u > 0.5 && r > 15 && r < 20 : u < 0.82 ? r < 20 - 180 * (u - 0.77) : Math.hypot((u - 0.91) * GC_TALL, r) < 12.4) px[i] = shade;
    }
  }
  p.putImageData(gcEvening.data, 0, 0); ctx.save(); ctx.globalCompositeOperation = 'multiply'; ctx.drawImage(p.canvas, 0, 0, 320, 210, Math.round(E.x) - W0, Math.round(E.y) - H0, 320, 210); ctx.restore();
}
function gcSun(ctx) {                                  // what it has for a head
  const K = gcOf(), S = K.sun, ms = cb.g - S.struck; if (!S.shown) return; groundShadow(ctx, S.x, S.y, 12.5, 4.5); blit(ctx, GC_PIC.sun, (S.up > 2 ? Math.floor(cb.g / 125) % 6 : ms < 3 * GC_STEP ? 10 + Math.floor(ms / GC_STEP) : 6 + Math.floor(cb.g / 167) % 4) * 72, 0, 72, 64, S.x - 36, S.y - 46 - Math.round(S.up));
}
function gcGlow(ctx, e) {                              // somebody in there has a light. (They hand him up)
  const K = gcOf(), a = gcAct(e); if (!K.glow || !a) return; const k = Math.min(1, (cb.g - a.g0) / 300), [x, y] = gcHeart(e); blit(ctx, GC_PIC.glow, Math.floor(cb.g / 110) % 4 * 32, 0, 32, 36, Math.round(K.taken[0] + (x - K.taken[0]) * k) - 16, Math.round(K.taken[1] + (y - K.taken[1]) * k - 56 * k * (1 - k)) - 18);
}
function gcCount(ctx) {                                // how many of them are still in it (to the left of the buttons)
  const K = gcOf(); if (K.comes !== null) return; blit(ctx, GC_PIC.count, 100, 0, 10, 11, 128, 4); [...String(Math.ceil(K.shown))].forEach((c, i) => blit(ctx, GC_PIC.count, Number(c) * 10, 0, 10, 11, 138 + i * 6, 4));
}
function gcTuft(ctx) {                                 // wheat before his feet (but not on the track: fields.py)
  const h = cb.hero; if (h.y <= 32 || h.held || h.hidden || ssAloft(h) || Math.abs(h.x - 118 - 13 * Math.sin((h.y - 20) / 62) + 5 * Math.sin(h.y / 27)) <= 9 + (h.y - 25) * 0.034) return; blit(ctx, GC_PIC.tuft, Math.abs((Math.floor(cb.g / 260) + Math.floor(h.x / 9)) % 4 - 1) % 3 * 16, gcLit(h.x, h.y) ? 8 : 0, 16, 8, Math.round(h.x) - 8, Math.round(h.y) - 6);
}

// ---- the demo's Lio: he gets out of what is red, between two fingers if that is nearer, strikes a foot, or its hand, or whoever lies there; and sometimes he lets them close round him
function gcBot(h) {
  const K = cb.thousand, e = K && gcIt(); if (!K?.on || !e || e.dead) return false; const still = () => { cb.move = [0, 0]; return true; }, st = gcAct(e)?.st ?? 'rest', melee = cbMelee(), B = K.bot, back = !!cbMoves().step.backwards, dashes = () => { if (!back && cb.steps > 0 && cb.g - cb.lastStep > 400) cbStep(); };
  if (h.held) { if (cb.g >= cb.botNext) { cb.botNext = cb.g + 230; cbTap(); } return still(); } if (e.scripted || st === 'waits') return still(); if (st !== K.sees) { K.sees = st; if (st === 'rounds') B.lets = Math.random() < 0.45; }
  const P = K.print, red = (x, y) => K.marks.some(m => m.landed === null && !m.off && (!m.small || m.fill > 0.25) && m.holds(Math.round(x), Math.round(y))) || P && P.landed === null && gcHolds(x, y, P.x, P.y, P.way, 0), bad = (x, y) => [[0, 0], [4, 0], [-4, 0], [0, 3], [0, -3]].some(([dx, dy]) => red(x + dx, y + dy)), shut = (x, y) => blocked(x, y, 5);
  if (bad(h.x, h.y)) {                                 // the nearest place where nothing comes down
    let best = null, least = 1e9; for (let i = 0; i < 24; i++) for (const r of [7, 11, 15, 20, 27, 36, 48, 62]) { const [ux, uy] = uv(i * 15), x = h.x + ux * r, y = h.y + uy * r; if (r < least && !shut(x, y) && !bad(x, y)) { least = r; best = [x, y]; } }
    if (best) { cb.move = bdUnit(best[0] - h.x, best[1] - h.y); if (least > 10 && (K.marks.some(m => m.landed === null && !m.off && m.fill > 0.75 && m.holds(Math.round(h.x), Math.round(h.y))) || P?.fill > 0.8)) dashes(); return true; }
  }
  const strikes = o => { const d = Math.hypot(o.x - h.x, o.y - h.y); if (d > (melee ? 22 : 90)) { const [ux, uy] = bdUnit(o.x - h.x, o.y - h.y); cb.move = bad(h.x + ux * 9, h.y + uy * 9) ? [0, 0] : [ux, uy]; return true; } cb.move = [0, 0]; if (cb.g >= cb.botNext) { cb.botNext = cb.g + 230; cbTap(); } return true; };
  if (st === 'rounds') { if (B.lets) return gcCloses(e) ? still() : false; const near = gcSmall('round').sort((p, q) => Math.hypot(p.x - h.x, p.y - h.y) - Math.hypot(q.x - h.x, q.y - h.y))[0]; if (near && gcCloses(e)) return strikes(near); }
  const hand = K.hands.find(o => o.lying() && lcFar(h.x, h.y, o.x, o.y) < (melee ? 70 : 100)); if (hand && ['hand_lies', 'clapped'].includes(st)) return strikes(hand.near(h.x, h.y)); return false;                                                                                              // (its feet, or the black sun: cbBot)
}
