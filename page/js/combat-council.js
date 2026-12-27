// Keeper of the Light preview page: the moves of the Hollow Vanguard (Chapter 25). A road of black stone runs into the dark, and across it stand six shadows: the six leaders who said no at the Council, one of them
// a young elf with silver hair, who said nothing at all. One after the other has the floor, as they had it there: dwarf, orc, queen, chief, king, and the elf. The others sit beside the road, and hurl it: one from the left
// and one from the right, so that both come down at once. The one rule: where two NOs run into each other there is an ON in the middle, and they do that over him who has stood his ground. Whoever has the floor and
// is in that light is moved by it; and if somebody on the right sits in the light already he hurls an ON, and it is NOON on this road for a while. Each of them has a word of his own, the one with which he said no, and
// each of these can be turned round. Tunnels: whoever goes down his shaft meets him in the middle. Dwarves: he runs at everything, and there is light before the dwarf's chair. Marsh: what holds off the sea is a clump of
// reeds, if nobody cuts it. Treaty: a line that nobody may cross, and whoever stays close to it tempts him to do it himself. We Need No One: it comes down the road letter by letter, and has one letter too many. Who has been
// moved so far that he is on his knees is answered by one of ours, and sits down in his own colours. The last of them says nothing, and no blow reaches him: old Ithiel goes up to him, as long as somebody goes with him.
// The same moves as in the game, with its measures (hollow_vanguard.gd, council.gd; pictures: art/src/handdrawn/hollow/things.py). Lio walks here at 64 px a second, there at 76: so whatever he has to walk out of, or to,
// takes its time here, and what comes after him is slower, by as much. What it shares with other fights is in combat-bedtime.js, combat-mirrors.js, combat-caravan.js, combat-troll.js, combat-scorpion.js,
// combat-knight.js, combat-vanguard.js, combat-gate.js, combat-thornwall.js, combat-doubt.js and combat-herald.js. Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const HV_SHAPES = ['wesaidno', 'tunnels', 'dwarves', 'marsh', 'treaty', 'weneednoone'];
const HV_PIC = Object.fromEntries(['seat', 'road', 'dome', 'word', 'chip', 'wall', 'giant', 'shaft', 'mound', 'reed', 'wave', 'crest', 'foam', 'border', 'post', 'lamp', 'glow', 'lantern', 'light', 'spark'].map(k => [k, `enemies/hollow-vanguard-${k}.png`]));
const HV_SIX = ['dwarf', 'orc', 'queen', 'chief', 'king', 'elf'], HV_CHIEF = 3, HV_KING = 4, HV_ELF = 5;                      // as they spoke at the Council
const HV_WORDS = ['TUNNELS.', 'DWARVES.', 'MARSH.', 'TREATY.', 'WE NEED NO ONE.', '...'], HV_IDS = ['tunnels', 'dwarves', 'marsh', 'treaty', 'noone', 'no'];
const HV_ANSWERS = [['Thorga', 'SHARED.'], ['Kara', 'RIGHT HERE.'], ['Coralie', "IT'S BACK."], ['Wren', 'KEPT, THIS TIME.'], ['Bramble', 'EVERYONE DOES.'], ['Ithiel', 'YES.']];
// what he does: ms for the first three of them and for the others, the action, and which of its drawings are up over that time (null: it loops, or has a way of its own: hvPose)
const HV_OWN = {
  waits: [6450, 6450, 'idle', null], comes: [1, 1, 'walk', null], stalk: [4038, 3562, 'walk', null],
  staff_up: [784, 665, 'staff_windup', [0, 1, 2, 2]], staff: [415, 415, 'staff', [0, 1, 2, 3, 4]], no_up: [736, 618, 'no_windup', [0, 1, 2, 2]], no: [498, 498, 'no', [0, 1, 2, 3, 3, 3]],
  dazed: [1, 1, 'dazed', null], kneel: [332, 332, 'kneel', [0, 1, 2, 3]], kneels: [2400, 2400, 'kneel', [3]], rises: [760, 760, 'rise', [0, 1, 2, 2, 2]], gone: [520, 520, 'idle', null],
  dig: [498, 498, 'dig', [0, 1, 2, 3, 4, 4]], under: [2731, 2731, 'idle', null], knocks: [1045, 950, 'idle', null], out: [415, 415, 'out', [0, 1, 2, 3, 4]], looks: [736, 641, 'idle', null], meets: [460, 460, 'idle', null],
  horns: [1069, 950, 'horns', [0, 1, 2, 2, 2, 2]], charge: [1, 1, 'charge', null], skids: [594, 499, 'horns', [2, 1, 0]], goes_up: [4040, 4040, 'walk', null], tide: [8312, 8312, 'tide', null],
  hops: [500, 500, 'leap', [0, 1, 2, 2, 3, 4]], draws: [560, 560, 'no', [0, 1, 2, 3, 3, 3]], keeps: [7125, 7125, 'idle', null], howl: [903, 903, 'howl', [0, 1, 2, 2, 2]], crouch: [570, 523, 'leap', [0]], leap: [511, 475, 'leap', [1, 2, 2, 3]], lands: [415, 415, 'leap', [4]],
  decree: [840, 840, 'decree', [0, 1, 2, 3, 3]], stands: [10688, 10688, 'decree', [3]], still: [1, 1, 'still', null], stamp: [668, 668, 'stamp', [0, 1, 2, 3]], ends: [8700, 8700, 'still', null],
};
const HV_BELOW = ['under', 'knocks', 'meets'], HV_APART = ['waits', 'kneel', 'kneels', 'rises', 'gone'];                     // nobody sees him then; and no blow reaches him then, either
const HV_TURNS = [['staff', 'hurl', 'own', 'no', 'hurl', 'own'], ['hurl', 'staff', 'own', 'no', 'hurl', 'own'], ['no', 'hurl', 'staff', 'own', 'hurl', 'own'], ['hurl', 'staff', 'own', 'no', 'hurl', 'own'], ['no', 'hurl', 'staff', 'own', 'hurl', 'own']];          // each of them, in turn ("hurl": he only comes closer, and the others hurl it)
const HV_HARM = { no: 32, palm: 36, staff: 45, tunnel: 45, horns: 56, wave: 36, fire: 23, wolf: 32, leap: 50, wall: 41, giant: 54 }, HV_FROM = { tunnel: 'tunnels', horns: 'dwarves', wave: 'marsh', fire: 'treaty', wolf: 'treaty', leap: 'treaty', wall: 'noone' };
const HV_BLOWS = { no: [18, 0], palm: [102, 0], staff: [54, 0], tunnel: [60, 0], horns: [90, 0], wave: [66, 0], fire: [54, 0], wolf: [30, 0], leap: [48, 0], wall: [78, 0], giant: [18, 0] };                      // how far it throws Lio
const HV_OPEN = 1.35, HV_ON = 0.04, HV_NOON = 0.055, HV_OWN_WORD = 0.045, HV_LAST_LETTER = 0.065, HV_DAZE = [2731, 2494], HV_NOON_MS = 3444;                              // so much a blow does while he is moved; and so much of it costs him an ON, noon, his own word turned round, and the king's; ms
const HV_STEP = 83, HV_FLAT = 0.62, HV_GOLD = '#ffc84a', HV_WEST = 40, HV_EAST = 200, HV_END = 100;                          // ms: a drawing; the ground lies so flat; between these two kerbs the road runs, and from there on up it is dark
const HV_SEATS = [[220, 118], [20, 118], [20, 192], [220, 192], [20, 266], [220, 266]], HV_LAMPS = [[204, 154], [36, 154], [36, 228], [204, 228], [36, 302], [204, 302]];
const HV_ROOM = [52, 110, 188, 288], HV_TOP = [120, 114], HV_ROW = [184, 57, 82, 107, 132, 156], HV_ROW_Y = 118;               // where they walk; and how they stand at first, shoulder to shoulder; the elf has the gap before him
const HV_BANDS = [[40, 91], [91, 142], [168, 200]], HV_GAP = [142, 168], HV_FIVE = [53, 78, 104, 129, 184], HV_LANES = 1247, HV_FALLS = 0.1078;          // and there the first NOs come down the road; ms: so long one sees where; px a ms
const HV_PACE = 0.037, HV_STRIDE = 0.0505, HV_LOOP = 3.65, HV_NEAR = 50, HV_LUNGE = 15, HV_STAFF = [56, 66], HV_PALM = [66, 34];               // px a ms: he walks, and further off he makes haste; px: a drawing of it; so close he strikes; a step he makes into it; px and degrees to either side: so far his staff reaches, and his NO flies
const HV_BACK = 260, HV_OUT = 90, HV_AFTER = 320, HV_FIRST = 1484, HV_SECOND = 950, HV_ONE = 16, HV_FALL = 20, HV_MEET = 24;                   // ms: whoever hurls leans back, it is out, he looks after it; so long the first is in the air, and the second; px: so near to each other, and they are one; a NO comes down so wide; so high over the ground they meet
const HV_BURST = 40, HV_SHINES = 30, HV_COMES = 260, HV_LASTS = 6175, HV_GOES = 520, HV_GROWS = 430, HV_WANES = 560;           // an ON: px over the ground as it comes, and then; ms. And noon
const HV_DIGS = 3, HV_MOUND = 0.0876, HV_COMES_UP = 24, HV_IN = [17, 11], HV_CHARGES = 3, HV_FAST = 0.1785, HV_HORNS = 18, HV_POOL = [188, 128], HV_POOL_R = 25;
const HV_REEDS = [[72, 170], [162, 186], [96, 234], [150, 266]], HV_WAVES = [1069, 3147, 5225], HV_STILL_STAND = 3, HV_TIDE = 0.1044, HV_RISES = 855, HV_DEEP = 32, HV_LEE = 14, HV_ROWS = 13;                   // ms; so many clumps; px a ms; ms: a wave draws itself up; px: from its crest back; so far to either side of its middle a clump shelters; rows of it, 16 px each
const HV_ENDS = [118, 282], HV_CLOSE = 54, HV_LEAP = 27, HV_LINE = 17, HV_DRAWN = 618, HV_WOLF = 0.199, HV_WARNS = 903;       // of the road; px: whoever is as close to his line as this tempts him; ms: till it burns; and so long one sees where a wolf will run, and where the wall comes down
const HV_STANDS = { N: 5, O: 5, E: 2 }, HV_WALL = 0.0303;                                                                   // so many blows a letter takes (that E is loose); px a ms
const HV_COMPANY = 46, HV_YOUNG = [120, 126], HV_BEFORE = [120, 156], HV_STAMPS = 3147, HV_OLD = [0.0253, 0.0455], HV_X = [81, 157], HV_SLAB = { warns: 1615, drops: 190, lies: 820, goes: 270, a: 38, b: 23.56, s: 19 };          // there he stands who said nothing, and there he who says it now; the middle of the great N, and of the O; and how wide, how deep they are, and their strokes
const HV_ENDS_SO = [250, 1150, 1750, 2700, 3900, 5700, 6500, 8700];                                                          // ms, at the end: the last NO; YES; its letters turn round; he gets up; lanterns; goodbye; the dome opens; it is over

const hvOf = () => cb.veto ??= { on: false, who: 0, turn: 0, pairs: 0, id: '', said: false, open: 0, walked: 0, still: false, from: [0, 0], goal: [0, 0], way: [0, 1], seats: [], lamps: [], figures: [], arrives: [], marks: [], mark: null, lanes: null, turns: null, told: {}, hit: 0,
  flood: 0, noon: { x: 120, y: 200, from: -1e9 }, pool: false, dome: null, friend: null, answered: null, times: 0, shaft: null, mound: null, inside: null, waves: 0, border: null, side: 1, near: 0, howls: 0, wall: null, old: null, slab: null, stamps: null, nothing: null, sees: null, bot: {} };
const hvIt = () => cb.enemies.find(o => o.boss && BOSSES[o.boss].veto);
const hvAct = e => e?.act?.kind === 'veto' ? e.act : null;
const hvMove = id => gbAbility(BOSSES[hvIt().boss], id);
const hvAll = kind => cb.objs.filter(o => o.veto === kind && o.until > cb.g);
const hvHalf = () => hvOf().who >= HV_CHIEF ? 1 : 0;
const hvFor = st => HV_OWN[st][hvHalf()];                                                                                   // ms: so long that takes him now
const hvFirst = what => { const T = hvOf().told, first = !T[what]; T[what] = true; return first; };
const hvNamed = (act, who = hvOf().who) => who === HV_KING ? act : `${HV_SIX[who]}_${act}`;
const hvSorted = anims => { const whose = a => HV_SIX.findIndex(n => a.startsWith(n + '_')); return Object.fromEntries(Object.entries(anims).sort(([a], [b]) => whose(a) - whose(b))); };          // six in one: figure by figure (characters.js)
const hvLeast = (e, who = hvOf().who) => Math.round(e.max * (5 - who) / 6);                                                  // so much is left when he has been moved
const hvOnRoad = (x, y, edge = 8) => avKept([HV_WEST + edge, 106, HV_EAST - edge, 296], x, y);
const hvUp = e => !!e && !e.dead && !e.scripted && !e.outside && !e.away && hvOf().who !== HV_ELF && hvAct(e)?.st !== 'comes';                                     // he has the floor, and stands on it
const hvDay = () => { const ms = cb.g - hvOf().noon.from; return ms < HV_NOON_MS ? bdHeld(ms / HV_GROWS, 0, 1) : Math.max(0, 1 - (ms - HV_NOON_MS) / HV_WANES); };          // so much of noon is there
const hvSheets = () => [...Object.values(HV_PIC), TW_PIC.dust, LD_PIC.word, SHADOWS['gloom-wolf'].sheet, ...HV_ANSWERS.map(a => nhWho(a[0]).sheet)];                    // what has to be here before they begin (cbBoss)
const hvMark = m => { hvOf().marks.push(m); return m; }, hvStrip = (box, filled) => avMark(box, (x, y) => avIn(box, x, y), filled), hvSpot = (x, y, r, more = {}) => Object.assign(avDisc(x, y, r), { x, y }, more);
const hvSees = e => { e.aim = bkSees(e, cb.hero.x, cb.hero.y); };
const hvHeSays = (e, holds = 800, dy = -94) => ldSays(e.x, e.y + dy, HV_WORDS[hvOf().who], holds);

// ---- blows
function hvHarms(move, inside, x, y) {                 // x, y: where from
  const K = hvOf(), e = hvIt(), h = cb.hero; if (cb.g < K.hit || K.inside || h.held || ssAloft(h) || !e || e.dead || e.scripted) return false;
  const got = ssHarms(move, { palm: 'NO, to his face', staff: 'His staff', giant: 'NO' }[move] ?? hvMove(HV_FROM[move] ?? 'no').name, HV_HARM[move], inside, x, y, e, HV_BLOWS); if (got) K.hit = cb.g + (got === 'hurt' ? 600 : 160); return got;
}
function hvHurt(e, h, notes) {                         // a blow on him (cbHit)
  if (!cb.veto || !BOSSES[e.boss]?.veto) return; if (hvAct(e)?.st === 'dazed') { h.dmg = Math.max(1, Math.round(h.dmg * HV_OPEN)); notes.push('MOVED: +35%'); }
}
function hvHad(e) {                                    // and after it (or after anything else that takes HP from him). Each of them has a sixth of it, and the last of that stays with him till he has said his word
  const K = hvOf(); if (e.scripted) return; if (K.who === HV_ELF) { e.hp = Math.max(1, e.hp); return; } const least = hvLeast(e); e.hp = Math.max(e.hp, least + (K.said ? 0 : 1)); if (e.hp <= least) hvSinks(e);
}
function hvLoses(e, part) { const much = Math.min(Math.round(e.max * part), e.hp - hvLeast(e) - (hvOf().said ? 0 : 1)); if (much > 0) e.hp -= much; if (much > e.max / 300) cb.nums.push({ v: much, x: e.x, y: e.y - 70, g0: cb.g, el: 'gold', big: true }); if (e.hp <= hvLeast(e)) hvSinks(e); }
function hvMoved(e, part, ms = 0) {                    // light has got to him
  if (!hvUp(e)) return; const K = hvOf(), st = hvAct(e)?.st; if (['staff_up', 'no_up'].includes(st) || st === 'stalk' && K.id !== 'hurl') K.turn--; if (K.id === 'own') K.said = true;                                    // (that blow he still owes him)
  hvOff(); K.open = cb.g + (ms || HV_DAZE[hvHalf()]); hvSparks(e.x, e.y, 40, K.who, 12, 34); vgShakes(4, 240); hvInto(e, 'dazed'); hvLoses(e, part);
}
function hvAtNoon(e, x, y, part) {                     // N-O-O-N. For as long as it lasts there is no darkness on this road
  hvOf().noon = { x, y, from: cb.g }; vgShakes(6, 340); for (const kind of ['tide', 'wolf']) for (const o of hvAll(kind)) o.callsOff(); hvMoved(e, part, HV_NOON_MS);
}

// ---- of stone, of light
function hvLetter(ctx, ch, lean, light, x, y) { blit(ctx, HV_PIC.word, ('NOE'.indexOf(ch) * 3 + lean) * 26, light ? 28 : 0, 26, 28, Math.round(x - 13), Math.round(y - 12)); }                // its middle is there; it leans to the left (0), stands (1), leans to the right (2)
function hvChips(x, y, high, many, far = 26) { for (let i = 0; i < many; i++) new HvChip(x, y, high, 360 * (i + Math.random()) / many, far * (0.5 + Math.random() * 0.65)); }
class HvChip {                                         // a bit of a word. It flies, hops once, and lies there
  constructor(x, y, high, deg, far) { const [ux, uy] = bkToward(deg); Object.assign(this, { veto: 'chip', over: true, x: x + Math.random() * 16 - 8, y, out: [ux * far, uy * far], top: high, kind: Math.floor(Math.random() * 4), long: 330 + Math.random() * 190, born: cb.g }); bdAdd(this); this.until = cb.g + this.long + 1300; }
  update() { if (this.over && cb.g - this.born >= this.long) { this.over = false; this.ground = true; } }
  draw(ctx) {
    const ms = cb.g - this.born, k = bdHeld(ms / this.long, 0, 1), b = bdHeld((ms - this.long) / 150, 0, 1); if (ms > this.long + 900 && Math.floor(ms / 60) % 2) return;
    blit(ctx, HV_PIC.chip, (this.kind * 4 + (k < 1 ? Math.floor(ms / 60) % 4 : this.kind)) * 12, 0, 12, 12, Math.round(this.x + this.out[0] * (k + 0.16 * b)) - 6, Math.round(this.y + this.out[1] * (k + 0.16 * b) - this.top * (1 - k * k) - 40 * k * (1 - k) - 14 * b * (1 - b)) - 6);
  }
}
function hvSparks(x, y, high, row, many, far = 26) {   // they go up and out
  for (let i = 0; i < many; i++) {
    const [ux, uy] = uv(360 * (i + Math.random() * 0.7) / many), r = far * (0.5 + Math.random() * 0.7), up = 6 + Math.random() * 20, long = 380 + Math.random() * 300, g0 = cb.g;
    bdAdd({ veto: 'spark', over: true, until: g0 + long, draw: ctx => { const k = (cb.g - g0) / long, q = k * (2 - k); blit(ctx, HV_PIC.spark, Math.min(2, Math.floor(k * 3)) * 11, row * 11, 11, 11, Math.round(x + ux * r * q) - 5, Math.round(y - high + uy * r * q - up * k * k) - 5); } });
  }
}
function hvStand(text, x, y, high) {                   // letters of light, which go up, and are gone
  const g0 = cb.g, n = text.length; x = Math.round(x); y = Math.round(y); cbAt(g0 + 1500, () => cb.veto?.on && hvSparks(x, y, high + 26, 4, 12));
  bdAdd({ veto: 'stand', over: true, until: g0 + 1500, draw: ctx => { const k = bdHeld((cb.g - g0) / 1500, 0, 1), wide = 13 + 3 * Math.min(1, k * 4); for (let i = 0; i < n; i++) hvLetter(ctx, text[i], 1, true, x + (i - (n - 1) / 2) * wide, y - high - 26 * k * (2 - k)); } });
}
function hvFlight(from, to, row) {                     // he is all light, and flies to his chair
  const g0 = cb.g, long = 820, many = 15; bdAdd({ veto: 'flight', over: true, until: g0 + long, draw: ctx => { const ms = cb.g - g0; for (let i = 0; i < many; i++) {
    const k = bdHeld((ms - i * 24) / (long - many * 24), 0, 1); if (k <= 0 && i > 8 || k >= 1) continue; const q = k * k * (3 - 2 * k), x = from[0] + (to[0] - from[0]) * q + 6 * Math.sin(i * 2.1 + ms * 0.012), y = from[1] + (to[1] - from[1]) * q - 42 - 120 * k * (1 - k) + (24 - i * 3.4) * (1 - q) + 4 * Math.cos(i * 1.7 + ms * 0.01);
    blit(ctx, HV_PIC.spark, (i < 5 ? 0 : i < 10 ? 1 : 2) * 11, row * 11, 11, 11, Math.round(x) - 5, Math.round(y) - 5);
  } } });
}
function hvLantern(x0, y0, row, late = 0) {            // let go of, as they do on the last evening of the year. Up it goes, and gets small
  const g0 = cb.g + late, long = 4600; bdAdd({ veto: 'lantern', over: true, until: g0 + long, draw: ctx => {
    const ms = cb.g - g0, k = ms / long; if (ms < 0) return; blit(ctx, HV_PIC.lantern, ((k < 0.45 ? 0 : k < 0.75 ? 2 : 4) + Math.floor(ms / 210) % 2) * 22, row * 28, 22, 28, Math.round(x0 + (120 - x0) * 0.45 * k + 5 * Math.sin(ms * 0.0016 + row)) - 11, Math.round(y0 - (y0 + 30) * k * (0.35 + 0.65 * k)) - 14);          // they come nearer to each other
  } });
}

// ---- those who sit, and what they hurl
function hvDraws(ctx, act, view, f, x, y) { const B = BOSSES[hvIt().boss], c = B.cell, [row, , , sheet] = B.anims[act]; blit(ctx, sheet || B.sheet, f * c, (row + view) * c, c, c, Math.round(x) - B.ax, Math.round(y) - B.ay); }
class HvFigure {                                       // one of the six while somebody else has the floor: he stands there, turns round to us, and goes to his chair
  constructor(who, x) { Object.assign(this, { veto: 'figure', who, x, y: HV_ROW_Y, view: 6, turns: null, goes: null }); bdAdd(this); }
  sortY() { return this.y; }
  update(step) {
    const t = cb.g; if (this.goes === null) { if (this.turns !== null && t >= this.turns) this.view = [6, 7, 0, 1, 2][Math.min(4, Math.floor((t - this.turns) / HV_STEP))]; return; }
    const [sx, sy] = HV_SEATS[this.who], dx = (sx < 120 ? HV_WEST + 5 : HV_EAST - 5) - this.x, dy = sy + 5 - this.y, d = Math.hypot(dx, dy); if (d < 2) { hvOf().seats[this.who].sits(); this.until = t; return; }
    const px = Math.min(d, 0.066 * step); this.x += dx / d * px; this.y += dy / d * px; this.view = glDir(Math.atan2(dy, dx) * 180 / Math.PI);
  }
  draw(ctx) { const walks = this.goes !== null; groundShadow(ctx, Math.round(this.x), Math.round(this.y), 14, 4); hvDraws(ctx, hvNamed(walks ? 'walk' : 'idle', this.who), this.view, walks ? Math.floor(cb.g / 75) % 8 : Math.floor(cb.g / 167) % 6, this.x, this.y); }
}
class HvSeat {                                         // a chair. Empty, or he sits on it, dark, or in his own colours; and hurls a word from it
  constructor(who) { const [x, y] = HV_SEATS[who]; Object.assign(this, { veto: 'seat', who, x, y: y + 4, does: 'empty', lit: false, since: 0 }); bdAdd(this); }
  sortY() { return this.y; }
  sits(lit = false) { this.does = 'sits'; this.lit = lit; this.since = cb.g; twDust(this.x + (this.x > 120 ? -10 : 10), this.y + 2); }
  hurls() { this.does = 'hurls'; this.since = cb.g; }
  mouth() { return [this.x + (this.x > 120 ? -16 : 16), this.y - 2]; }                                                      // on the ground, from where it flies
  update() { if (this.does === 'hurls' && cb.g - this.since > HV_BACK + HV_OUT + HV_AFTER) this.does = 'sits'; }
  draw(ctx) { const ms = cb.g - this.since, i = this.does === 'empty' ? 0 : (this.does === 'sits' ? 1 + (Math.floor(cb.g / 1000) + this.who) % 2 : ms < HV_BACK ? 3 : ms < HV_BACK + HV_OUT ? 4 : 5) + (this.lit ? 5 : 0); blit(ctx, HV_PIC.seat, i * 72, this.who * 104, 72, 104, this.x - 30, this.y - 96); }
}
class HvLamp {                                         // beside his chair, and its light on the road
  constructor(who) { const [x, y] = HV_LAMPS[who]; Object.assign(this, { veto: 'lamp', who, x, y, lit: null }); bdAdd(this); }
  sortY() { return this.y; }
  kindles() { this.lit = cb.g; hvSparks(this.x, this.y, 20, this.who, 7); }
  floor(ctx) { if (this.lit !== null && hvDay() < 0.4) blit(ctx, HV_PIC.glow, 0, this.who * 38, 60, 38, this.x + (this.x > 120 ? -9 : 9) - 30, this.y + 2 - 19); }          // (at noon nobody sees a lamp)
  draw(ctx) { blit(ctx, HV_PIC.lamp, (this.lit === null ? 0 : 1 + (Math.floor(cb.g / 130) + this.who) % 3) * 16, this.who * 30, 16, 30, this.x - 8, this.y - 27); }
}
class HvWord {                                         // two letters that somebody hurls, of stone (NO) or of light (ON): from there to here, so high over the ground
  constructor(text, from, to, long, more = {}) { Object.assign(this, { veto: 'word', text, light: text === 'ON', from, to, long, born: cb.g, high0: 48, high1: 9, arc: 24, x: from[0], y: from[1], high: 48, once: null }, more); bdAdd(this); }
  sortY() { return this.y; }
  update() { const k = bdHeld((cb.g - this.born) / this.long, 0, 1); [this.x, this.y] = [0, 1].map(i => Math.round(this.from[i] + (this.to[i] - this.from[i]) * k)); this.high = this.high0 + (this.high1 - this.high0) * k + this.arc * 4 * k * (1 - k); if (k >= 1 && this.once !== null) this.breaks(this.once); }          // (once: alone, and there it breaks)
  breaks(out = 26) { if (this.until <= cb.g) return; this.until = cb.g; if (this.light) hvSparks(this.x, this.y, this.high, 4, 6); else { hvChips(this.x, this.y, this.high, 7, out); twDust(this.x, this.y); } }          // of stone it is in pieces, of light it goes out
  draw(ctx) { const t = Math.floor(cb.g / HV_STEP); if (!this.light) groundShadow(ctx, this.x, this.y, 13, 3); for (let i = 0; i < 2; i++) hvLetter(ctx, this.text[i], [0, 1, 2, 1][(t + i) % 4], this.light, this.x + (i - 0.5) * 13, this.y - this.high - (i + t) % 2); }
}
class HvPair {                                         // one on the left and one on the right hurl a word at him, and both come down at once, each where he stood as it left. Two red marks; but if he hasn't moved there is one, and it is gold: they run into each other over his head. (One alone, in the light, throws him a lamp)
  constructor(seats) { Object.assign(this, { veto: 'pair', ground: true, seats, words: [], marks: [], born: cb.g, one: false, second: false, landed: false }); bdAdd(this); seats[0].hurls(); }
  leaves(i) { return HV_BACK + (i ? HV_FIRST - HV_SECOND : 0); }                                                            // ms: then his is out
  callsOff() { if (this.landed) return; this.landed = true; for (const w of this.words) w?.breaks(14); for (const m of this.marks) if (m) m.off = true; this.until = cb.g; }
  update() {
    const ms = cb.g - this.born; if (this.landed) return; if (this.seats[1] && !this.second && ms >= this.leaves(1) - HV_BACK) { this.second = true; this.seats[1].hurls(); }
    this.seats.forEach((s, i) => { if (ms >= this.leaves(i) && !this.words[i]) this.out(i, ms); if (this.marks[i]) this.marks[i].fill = bdHeld((ms - HV_BACK) / HV_FIRST, 0, 1); }); if (ms >= HV_BACK + HV_FIRST) { this.landed = true; this.until = cb.g + 200; this.lands(); }
  }
  out(i, ms) {
    const s = this.seats[i], M = this.marks[0]; let [x, y] = hvOnRoad(cb.hero.x, cb.hero.y).map(Math.round); this.words[i] = new HvWord(s.lit ? 'ON' : 'NO', s.mouth(), [x, y], (i ? HV_SECOND : HV_FIRST) + this.leaves(i) - ms);
    if (!i || Math.hypot(x - M.x, y - M.y) > HV_ONE) { this.marks[i] = hvMark(hvSpot(x, y, HV_FALL, s.lit ? { red: HV_GOLD } : {})); return; }
    this.one = true; x = Math.round((x + M.x) / 2); y = Math.round((y + M.y) / 2); const left = this.seats[0].x < 120 ? 0 : 1; this.words.forEach((w, n) => { w.to = [x + (n === left ? -13 : 13), y]; w.high1 = HV_MEET; }); M.off = true; this.marks[1] = hvMark(hvSpot(x, y, HV_BURST, { red: HV_GOLD }));          // beside each other: N-O N-O
  }
  lands() {
    const e = hvIt(); if (this.one) {
      const M = this.marks[1], { x, y } = M; M.landed = cb.g; for (const w of this.words) w.until = cb.g; vgShakes(4, 240);
      if (this.words[0].light !== this.words[1].light) { hvAtNoon(e, x, y, HV_NOON); hvStand('NOON', x, y, HV_MEET); if (hvFirst('noon')) cbLog('A NO and an ON: it is NOON on this road'); return; }
      for (const d of [-1.5, 1.5]) hvChips(x + d * 13, y, HV_MEET, 5, 20); new HvLight(x, y); if (hvFirst('on')) cbLog('NO and NO: there is an ON in the middle. Whoever has the floor and steps into its light is moved by it'); return;                                        // the first and the last of them fall
    }
    this.words.forEach((w, i) => { const M = this.marks[i]; M.landed = cb.g; if (w.light) { new HvLight(M.x, M.y); w.until = cb.g; return; } w.breaks(); vgShakes(2, 130); hvHarms('no', (x, y) => M.holds(Math.round(x), Math.round(y)), M.x, M.y); });
  }
}
class HvLight {                                        // an ON that stands on the road, and a circle of light round it. Whoever is of the dark and steps into it is moved by it; then it is used up
  constructor(x, y) { Object.assign(this, { veto: 'light', x: Math.round(x), y: Math.round(y), born: cb.g, used: null }); bdAdd(this); hvSparks(x, y, 20, 4, 9); }
  sortY() { return this.y; }
  holds(x, y) { return this.used === null && lcFar(this.x, this.y, x, y) <= (cb.g - this.born < HV_COMES ? HV_BURST : HV_SHINES); }
  goes() { if (this.used === null) { this.used = cb.g; hvSparks(this.x, this.y, 24, 4, 10); } }
  update() { if (this.used === null) { if (cb.g - this.born > HV_LASTS) this.goes(); } else if (cb.g - this.used > HV_GOES) this.until = cb.g; }
  seen() { const ms = cb.g - this.born, since = cb.g - this.used; return this.used === null ? ms < HV_LASTS - 900 || Math.floor(ms / 90) % 2 === 0 : since < HV_GOES - 160 || Math.floor(since / 40) % 2 === 0; }
  floor(ctx) { const ms = cb.g - this.born, since = cb.g - this.used; if (this.seen() && (this.used === null || since < 270 || ms < HV_COMES)) blit(ctx, HV_PIC.light, (ms < HV_COMES ? Math.min(3, Math.floor(ms / 66)) : this.used === null ? 4 + Math.floor(ms / 300) % 2 : Math.min(3, 1 + Math.floor(since / 90))) * 96, 0, 96, 64, this.x - 48, this.y - 32); }
  draw(ctx) { if (!this.seen()) return; const ms = cb.g - this.born, up = 24 - Math.min(8, ms / 40) + Math.round(1.4 * Math.sin(ms * 0.004)) + (this.used === null ? 0 : (cb.g - this.used) / 16); for (let i = 0; i < 2; i++) hvLetter(ctx, 'ON'[i], 1, true, this.x + (i - 0.5) * 13, this.y - up); }
}
const hvSitting = (left, lit) => hvOf().seats.filter(s => s.does === 'sits' && s.lit === lit && s.who !== HV_ELF && s.x < 120 === left), hvOneOf = list => list[Math.floor(Math.random() * list.length)];
function hvHurl() {
  const K = hvOf(), two = []; K.pairs++; const left = hvSitting(true, false); if (!left.length) { const those = hvSitting(K.pairs % 2 === 0, true); if (those.length) two.push(hvOneOf(those)); }                              // nobody says no any more, only the king himself: they throw Lio a lamp
  else { const no = hvSitting(false, false), on = hvSitting(false, true), right = !no.length || K.pairs % 2 === 0 && on.length ? on : no; if (!right.length) return; two.push(hvOneOf(left), hvOneOf(right)); if (K.pairs % 4 > 1) two.reverse(); }
  if (!two.length) return; new HvPair(two); if (K.pairs === 2 && (K.who === 0 || K.who === 2) && !ldAll('words').length) ldSays(HV_SEATS[HV_ELF][0] - 14, HV_SEATS[HV_ELF][1] - 74, HV_WORDS[HV_ELF], 700);                       // (he only sits there)
}

// ---- his own words: what they are made of
class HvShaft {                                        // where he has broken through the road. It stays open; and as long as he is below there is light in it, and a ladder: that is, one can go in
  constructor(x, y) { Object.assign(this, { veto: 'shaft', ground: true, x: Math.round(x), y: Math.round(y), born: cb.g, lit: false, shuts: null }); bdAdd(this); hvChips(x, y, 4, 6, 22); twDust(x, y); }
  holds(x, y) { return this.shuts === null && Math.hypot((x - this.x) / HV_IN[0], (y - this.y) / HV_IN[1]) <= 1; }
  goes() { this.shuts ??= cb.g; }
  update() { if (this.shuts !== null && cb.g - this.shuts > 240) this.until = cb.g; }
  floor(ctx) { const ms = cb.g - this.born, i = this.shuts !== null ? 2 - Math.min(2, Math.floor((cb.g - this.shuts) / 80)) : ms < 210 ? Math.min(2, Math.floor(ms / 70)) : this.lit ? 4 + Math.floor(ms / 150) % 2 : 3; blit(ctx, HV_PIC.shaft, i * 48, 0, 48, 34, this.x - 24, this.y - 17); }
}
class HvMound {                                        // he is under it
  constructor(x, y) { Object.assign(this, { veto: 'mound', x, y }); bdAdd(this); }
  sortY() { return this.y; }
  draw(ctx) { blit(ctx, HV_PIC.mound, Math.floor(cb.g / 75) % 3 * 30, 0, 30, 22, Math.round(this.x) - 15, Math.round(this.y) - 16); }
}
class HvReed {                                         // a clump of it. A wave that meets it breaks there; and Lio can cut it himself, by mistake
  constructor(x, y) { Object.assign(this, { veto: 'reed', x, y, born: cb.g, cut: false, bent: 0, ebbs: null }); bdAdd(this); }
  sortY() { return this.y; }
  struck() { if (this.cut || this.ebbs !== null || cb.g - this.born < 300) return; this.cut = true; hvSparks(this.x, this.y, 14, 2, 5, 16); if (hvFirst('cut')) cbLog('That was a clump of reeds. It would have held off the sea'); }
  goes() { this.ebbs ??= cb.g; }
  update() { if (this.ebbs !== null && cb.g - this.ebbs >= 420) this.until = cb.g; }
  draw(ctx) {
    const ms = cb.g - this.born, up = this.ebbs === null ? bdHeld(ms / 420, 0, 1) : 1 - bdHeld((cb.g - this.ebbs) / 420, 0, 1), down = Math.round(36 * (1 - up)), i = this.cut ? 4 : cb.g < this.bent ? 3 : [0, 1, 2, 1][((Math.floor(ms / 190) + this.x) % 4 + 4) % 4];          // out of the water, and back into it
    blit(ctx, HV_PIC.reed, i * 48, 0, 48, down ? 39 - down : 42, this.x - 20, this.y - 38 + down);
  }
}
class HvTide {                                         // a wave, from one kerb to the other. It breaks where it meets a clump of reeds, and behind that the water is still
  constructor(way) { Object.assign(this, { veto: 'tide', ground: true, way, x: way > 0 ? HV_WEST - 4 : HV_EAST + 4, y: 200, born: cb.g, runs: Array(HV_ROWS).fill(true), met: [], mark: hvMark(hvStrip(way > 0 ? [HV_WEST, HV_END, HV_WEST + 34, 303] : [HV_EAST - 34, HV_END, HV_EAST, 303], (x, y, k) => y <= HV_END + 204 * k)) }); bdAdd(this); }
  holds(x, y) { const i = Math.floor((y - HV_END) / 16), back = (this.x - x) * this.way; return i >= 0 && i < HV_ROWS && this.runs[i] && back >= -3 && back <= HV_DEEP; }
  callsOff() { this.mark.off = true; this.until = cb.g; }
  update(step) {
    const ms = cb.g - this.born, h = cb.hero; this.mark.fill = bdHeld(ms / HV_RISES, 0, 1); if (ms < HV_RISES) return; this.mark.landed ??= cb.g; this.x += HV_TIDE * this.way * step;
    for (const r of hvAll('reed')) if (!this.met.includes(r) && r.ebbs === null && (this.x - r.x) * this.way >= -4) { this.met.push(r); if (r.cut) continue; r.bent = cb.g + 380; const g0 = cb.g, x = r.x - 8 * this.way, y = r.y + 2; bdAdd({ veto: 'foam', x, y, until: g0 + 375, draw: ctx => blit(ctx, HV_PIC.foam, Math.floor((cb.g - g0) / 75) * 32, 0, 32, 30, x - 16, y - 24) }); this.runs.forEach((_, i) => { if (Math.abs(HV_END + 16 * i + 8 - r.y) < HV_LEE + 1) this.runs[i] = false; }); }
    if (this.holds(h.x, h.y)) hvHarms('wave', (x, y) => this.holds(x, y), h.x - this.way * 8, h.y); if (this.way > 0 ? this.x > HV_EAST + 40 : this.x < HV_WEST - 40) this.until = cb.g;
  }
  floor(ctx) {
    const ms = cb.g - this.born, up = bdHeld(ms / HV_RISES, 0, 1), f = Math.floor(ms / HV_STEP) % 4, row = this.way > 0 ? 0 : 1, left = Math.round(this.x) - (row ? 14 : 34) - Math.round((1 - up) * 26) * this.way;             // it draws itself up at the kerb
    const cuts = (pic, y, col, top) => { const a = Math.max(left, HV_WEST), b = Math.min(left + 48, HV_EAST); if (b > a) blit(ctx, pic, col * 48 + a - left, top, b - a, 16, a, y); };                                    // only what is on the road
    this.runs.forEach((runs, i) => { if (!runs) return; const y = HV_END + 16 * i; cuts(HV_PIC.wave, y, f, row * 48 + i * 16 % 48); if (i && !this.runs[i - 1]) cuts(HV_PIC.crest, y - 16, f, row * 16); if (i < HV_ROWS - 1 && !this.runs[i + 1]) cuts(HV_PIC.crest, y + 16, 4 + f, row * 16); });
  }
}
class HvBorder {                                       // a line across the road that nobody may cross. It burns; and whoever crosses it all the same has broken the treaty
  constructor(y) {
    Object.assign(this, { veto: 'border', ground: true, x: 120, y, born: cb.g, went: null, broken: false, mark: hvMark(hvStrip([HV_WEST, y - HV_LINE, HV_EAST, y + HV_LINE], (x, _, k) => x <= HV_WEST + 160 * k)) }); bdAdd(this);
    for (const i of [0, 1]) { bdAdd({ veto: 'flames', of: this, y: y + (i ? 10 : -7), draw: ctx => this.flames(ctx, y + (i ? 10 : -7), i * 9), update() { if (this.of.until <= cb.g) this.until = cb.g; } }); const x = i ? HV_EAST + 3 : HV_WEST - 3; bdAdd({ veto: 'post', of: this, x, y: y + 4, draw: ctx => blit(ctx, HV_PIC.post, this.broken ? 18 : 0, 0, 18, 42, x - 9, y + 4 - 39), update() { if (this.of.until <= cb.g) this.until = cb.g; } }); }
  }
  burns() { return this.went === null && cb.g - this.born >= HV_DRAWN; }
  holds(x, y) { return Math.abs(y - this.y) <= HV_LINE; }
  goes(broken = false) { if (this.went !== null) return; this.went = cb.g; if (this.mark.landed === null) this.mark.off = true; if (broken) { this.broken = true; for (const x of [HV_WEST - 3, HV_EAST + 3]) twDust(x, this.y + 4); } }
  update() { const ms = cb.g - this.born; this.mark.fill = bdHeld(ms / HV_DRAWN, 0, 1); if (ms >= HV_DRAWN) this.mark.landed ??= cb.g; if (this.went !== null && cb.g - this.went > 960) this.until = cb.g; }
  flames(ctx, y, shift) {                              // a row of them, from the middle to the kerbs
    const ms = cb.g - this.born; for (let x = HV_WEST + 9 + shift, i = 0; x < HV_EAST - 4; x += 18, i++) { const n = Math.round(32 * (this.went === null ? bdHeld((ms - 60 - Math.abs(x - 120) * 3.4) / 160, 0, 1) : 1 - bdHeld((cb.g - this.went) / 260, 0, 1))); if (n > 4) blit(ctx, HV_PIC.border, (Math.floor(cb.g / 95) + i * 3) % 4 * 18, 0, 18, n, x - 9, y + 4 - n); }
  }
}
class HvWolf {                                         // one of the pack. It runs across the road along its mark, and bites
  constructor(y, way, late) { Object.assign(this, { veto: 'wolf', x: way > 0 ? HV_WEST - 8 : HV_EAST + 8, y: Math.round(y), way, born: cb.g + late, mark: null, bitten: false }); bdAdd(this); }
  sortY() { return this.y; }
  callsOff() { if (this.mark) this.mark.off = true; this.until = cb.g; }
  update(step) {
    const ms = cb.g - this.born, h = cb.hero; if (ms < 0) return; this.mark ??= hvMark(this.way > 0 ? avLane(HV_WEST, this.y, HV_EAST, this.y, HV_LINE) : avLane(HV_EAST, this.y, HV_WEST, this.y, HV_LINE)); this.mark.fill = bdHeld(ms / HV_WARNS, 0, 1); if (ms < HV_WARNS) return;
    this.mark.landed ??= cb.g; this.x += HV_WOLF * this.way * step; const at = (x, y) => Math.abs(x - this.x) <= 18 && Math.abs(y - this.y) <= HV_LINE * HV_FLAT; if (!this.bitten && at(h.x, h.y) && hvHarms('wolf', at, this.x, this.y) === 'hurt') this.bitten = true; if (this.x < HV_WEST - 24 || this.x > HV_EAST + 24) this.until = cb.g;
  }
  draw(ctx) { const ms = cb.g - this.born; if (ms < 0) return; const S = SHADOWS['gloom-wolf'], c = S.cell, [row, n, d] = S.anims.run; groundShadow(ctx, Math.round(this.x), this.y, 13, 3); blit(ctx, S.sheet, (ms >= HV_WARNS ? Math.floor(ms / d) % n : 0) * c, (row + (this.way > 0 ? 0 : 4)) * c, c, c, Math.round(this.x) - S.anchor[0], this.y - S.anchor[1]); }
}
class HvBlock {                                        // a letter of it. It breaks, blow by blow
  constructor(wall, ch, x) { Object.assign(this, { veto: 'block', wall, ch, x, y: wall.y, left: HV_STANDS[ch], golden: false, gone: null, flash: 0, cutAt: -1e9 }); bdAdd(this); }
  sortY() { return this.gone !== null ? this.y - 20 : this.wall.down ? this.y : this.y + 40; }
  stands() { return this.wall.down && this.left > 0 && !this.golden; }
  near(x) { return this.stands() ? { x: bdHeld(x, this.x - 14, this.x + 14), y: this.y } : { x: -999, y: -999 }; }
  aims() { return this.stands(); }
  halts() { return this.stands(); }                    // (nothing gets through it)
  struck() {
    const h = cb.hero, far = o => Math.hypot(bdHeld(h.x, o.x - 14, o.x + 14) - h.x, o.y - h.y); if (!this.stands() || cb.g - this.cutAt < 90 || cbMelee() && this.wall.whole().some(o => far(o) < far(this) - 0.5)) return;                                          // (a sword strikes one letter, the nearest)
    this.cutAt = cb.g; this.left -= cbStance() === 'heavy' ? 2 : 1; this.flash = cb.g + 66; vgShakes(1, 100); hvChips(this.x, this.y, 20, 2, 16); if (this.left <= 0) { this.falls(); this.wall.lost(this); }
  }
  falls() { this.left = 0; this.gone = cb.g; hvChips(this.x, this.y, 24, 8); twDust(this.x, this.y); }
  update() { if (this.gone !== null && cb.g - this.gone > 1300) this.until = cb.g; }
  draw(ctx) {
    const W = this.wall, up = W.high(); if (up === null && this.gone === null) return; const since = cb.g - this.gone; if (this.gone !== null && since >= 900 && Math.floor(cb.g / 60) % 2) return;
    const i = this.golden ? 4 : this.left <= 0 ? 3 : this.left <= 1 ? 2 : this.left < HV_STANDS[this.ch] || this.ch === 'E' ? 1 : 0, row = 'NOE'.indexOf(this.ch), y = Math.round(this.y) - 46 - (up ?? 0); if (cb.g < this.flash) bwLit(ctx, HV_PIC.wall, i, row, 36, 50, this.x - 18, y); else blit(ctx, HV_PIC.wall, i * 36, row * 50, 36, 50, this.x - 18, y);
  }
}
class HvWall {                                         // NO ONE, from kerb to kerb, and it comes down the road. Every letter of it can be broken, and there is a gap; but whoever strikes off only the last one has changed what it says
  constructor(e, y) { Object.assign(this, { veto: 'wall', ground: true, e, x: 120, y, born: cb.g, down: false, noon: null, over: false, grinds: 0, mark: hvMark(avLane(HV_WEST, y - 3, HV_EAST, y - 3, HV_LINE)) }); bdAdd(this); this.blocks = [...'NOONE'].map((ch, i) => new HvBlock(this, ch, HV_WEST + 16 + 32 * i)); }
  whole() { return this.blocks.filter(b => b.left > 0); }
  high() { const ms = cb.g - this.born; return this.down ? 0 : ms < HV_WARNS - 170 ? null : Math.round(110 * (1 - bdHeld((ms - HV_WARNS + 170) / 170, 0, 1))); }          // over its place, as it comes down
  lost(b) { if (b.ch !== 'E' || this.whole().length !== 4) return; this.noon = cb.g; for (const o of this.whole()) o.golden = true; hvAtNoon(this.e, 104, this.y, HV_LAST_LETTER); cbLog('NO ONE without its last letter: N-O-O-N'); }
  callsOff() { if (this.noon !== null || this.over) return; this.over = true; if (this.mark.landed === null) this.mark.off = true; for (const b of this.whole()) if (this.down) b.falls(); else b.until = cb.g; this.until = cb.g; }                                                      // (it stands there a moment longer, all of light)
  update(step) {
    const ms = cb.g - this.born, h = cb.hero; this.mark.fill = bdHeld(ms / HV_WARNS, 0, 1); if (ms < HV_WARNS) return;
    if (!this.down) { this.down = true; this.mark.landed = cb.g; vgShakes(5, 260); for (const b of this.blocks) twDust(b.x, b.y); hvHarms('wall', (x, y) => this.mark.holds(Math.round(x), Math.round(y)), h.x, h.y - 6); return; }
    if (this.noon !== null) { if (cb.g - this.noon > 900) { for (const b of this.whole()) { hvSparks(b.x, b.y, 24, 4, 6); b.until = cb.g; } this.over = true; this.until = cb.g; } return; } if (ms < HV_WARNS + 350) return;
    this.y += HV_WALL * step; for (const b of this.whole()) b.y = Math.round(this.y); const at = (x, y) => Math.abs(y - this.y) < 9 && this.whole().some(b => Math.abs(x - b.x) <= 17); if (at(h.x, h.y)) hvHarms('wall', at, h.x, h.y - 6);
    if (cb.g - this.grinds > 260) { this.grinds = cb.g; for (const b of this.whole()) if (Math.random() < 0.4) twDust(b.x + Math.random() * 24 - 12, b.y + 2); } if (this.y > 298 || !this.whole().length) this.callsOff();
  }
}
class HvFriend {                                       // one of ours. She comes, says it, and goes back to the others; or it is Ithiel, seventy years later, and he walks up the road
  constructor(name, x, y, goal, fast, more = {}) { Object.assign(this, { veto: 'friend', who: nhWho(name), x, y, goal, fast, faces: 'up', waits: false, walked: 0, there: false, leaves: null }, more); bdAdd(this); }
  sortY() { return this.y; }
  goes() { this.goal = [this.x, 330]; this.leaves = cb.g + 1900; }
  update(step) { const dx = this.goal[0] - this.x, dy = this.goal[1] - this.y, d = Math.hypot(dx, dy), px = this.fast * step; this.there = d <= px; if (this.there) [this.x, this.y] = this.goal; else { this.x += dx / d * px; this.y += dy / d * px; this.walked += px; this.way = Math.abs(dx) > Math.abs(dy) * 1.5 ? dx < 0 ? 'left' : 'right' : dy < 0 ? 'up' : 'down'; } if (this.leaves !== null && cb.g > this.leaves) this.until = cb.g; }
  draw(ctx) {
    const P = this.who, A = P.anims, a = this.there ? A.idle : A.run ?? A.walk, [w, h] = P.frame, x = Math.round(this.x), y = Math.round(this.y), f = this.there ? Math.floor(cb.g / a[2]) : Math.floor(this.walked / (this.fast > 0.1 ? 13 : 7)); groundShadow(ctx, x, y);
    blit(ctx, P.sheet, f % a[1] * w, (a[0] + Math.max(0, P.dirs.indexOf(!this.there ? this.way : this.waits ? 'down' : this.faces))) * h, w, h, x - P.anchor[0], y - P.anchor[1]);                                                                                   // (waits: he looks round for him who goes with him)
  }
}
function hvOnIt(i, u, v) {                             // whether that place, seen from the letter's middle, is on it: on the great N (0), or on the O. Between their strokes one can stand
  const { a, b, s } = HV_SLAB; v = -v; if (Math.abs(u) > a || Math.abs(v) > b) return false; if (!i) return Math.abs(u) > a - s || Math.abs(u + (a - s / 2) * v / b) < 0.66 * s; return (Math.abs(u) / a) ** 2.6 + (Math.abs(v) / b) ** 2.6 <= 1 && (Math.abs(u) / (a - s)) ** 2.3 + (Math.abs(v) / (b - s * HV_FLAT)) ** 2.3 > 1;
}
class HvSlab {                                         // a NO as wide as the road. It shows where it will lie
  constructor(y, more = {}) { Object.assign(this, { veto: 'slab', over: true, x: 120, y: Math.round(y), born: cb.g, landed: false, stays: false, turns: null }, more); bdAdd(this); }
  holds(x, y) { return HV_X.some((mid, i) => hvOnIt(i, x - mid, y - this.y)); }
  there() { return cb.g - this.born < HV_SLAB.warns + 260; }                                                                // one has to look out for it still
  callsOff() { this.until = cb.g; }
  update() {
    const ms = cb.g - this.born, S = HV_SLAB, h = cb.hero; if (ms < S.warns) return; if (!this.landed) { this.landed = true; for (const x of HV_X) [[-34, -16], [34, -14], [-30, 20], [30, 18]].forEach(([dx, dy]) => twDust(x + dx, this.y + dy)); vgShakes(6, 300); hvHarms('giant', (x, y) => this.holds(Math.round(x), Math.round(y)), h.x, h.y - 6); } if (ms > S.warns + S.lies + S.goes && !this.stays) this.until = cb.g;
  }
  shows(ctx, i, f, dx = 0, dy = 0) { blit(ctx, HV_PIC.giant, f * 88, i * 66, 88, 66, Math.round(HV_X[i] + dx) - 44, Math.round(this.y + dy) - 28); }
  floor(ctx) {                                         // where it will lie, and as it lies there
    const ms = cb.g - this.born, S = HV_SLAB, on = ms - S.warns, t = this.turns === null ? -1 : cb.g - this.turns; for (const i of [0, 1]) if (t >= 900) this.shows(ctx, i, 9, HV_X[1 - i] - HV_X[i]); else if (t < 0 && on < -S.drops) this.shows(ctx, i, Math.min(3, Math.floor(ms * 4 / S.warns))); else if (t < 0 && on >= 0) this.shows(ctx, i, on < 60 ? 4 : on < S.lies || this.stays ? 5 : Math.min(8, 6 + Math.floor((on - S.lies) / 90)));
  }
  draw(ctx) {                                          // as it comes down; and as its letters get up, go round each other, and lie down again, of light: NO, ON
    const down = HV_SLAB.warns - (cb.g - this.born), t = this.turns === null ? -1 : cb.g - this.turns; if (down > 0 && down < HV_SLAB.drops) for (const i of [0, 1]) this.shows(ctx, i, 5, 0, -Math.round(150 * down / HV_SLAB.drops));
    if (t >= 0 && t < 900) { const k = t / 900, q = k * k * (3 - 2 * k); for (const i of [1, 0]) this.shows(ctx, i, t < 260 ? 5 : 9, (HV_X[1 - i] - HV_X[i]) * q, -Math.round(Math.sin(q * Math.PI) * (i ? 18 : 44))); }
  }
}

// ---- how it goes on
function hvStart(e, A) {
  const K = hvOf(), a = e.act = { kind: 'veto', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true }; if (!K.on) { hvBegins(e, a); return; } if (K.who === HV_ELF) { hvEnter(e, a, 'still'); return; }
  if (K.id === 'own') { K.said = true; if (e.hp <= hvLeast(e) + 1) { e.hp = hvLeast(e); hvSinks(e); return; } }                       // that was it
  const turns = HV_TURNS[K.who]; if (e.hp <= hvLeast(e) + 1) K.turn = turns.indexOf('own'); K.id = turns[K.turn++ % turns.length]; hvTurn(e, a);                                                                    // (there is nothing left of him but that)
}
function hvEnter(e, a, st) { const below = HV_BELOW.includes(st); a.st = st; a.g0 = cb.g; a.did = false; e.since = cb.g; e.gbLift = 0; e.away = below || st === 'gone'; e.outside = e.away || HV_APART.includes(st) || hvOf().who === HV_ELF; }
function hvInto(e, st) { const a = hvAct(e) ?? (e.act = { kind: 'veto', A: hvMove('no'), g0: cb.g, hit: Infinity, x: e.x, y: e.y, struck: true }); a.end = Infinity; a.rest = undefined; hvEnter(e, a, st); }                  // whatever he was about to do
function hvRests(e, a, ms = BOSSES[e.boss].rest[hvHalf()]) { hvOf().mark = null; e.gbLift = 0; e.outside = e.away = false; e.since = cb.g; a.end = cb.g; a.rest = ms; }
function hvBegins(e, a) {                              // a road into the dark, and nothing beside it but the chairs
  const K = hvOf(); K.on = true; [e.x, e.y] = [HV_ROW[0], HV_ROW_Y]; e.aim = 270; e.view = e.want = 6; PILLARS.length = 0; PILLARS.push(...[[-20, HV_END, 280, 130], [-20, 330, 20 + HV_WEST, 360], [HV_EAST, 330, 60, 360]].map(b => Object.assign(b, { hall: true }))); a.A = { id: 'begins', name: 'The Hollow Vanguard' };
  K.seats = HV_SIX.map((_, i) => new HvSeat(i)); K.lamps = HV_SIX.map((_, i) => new HvLamp(i)); K.figures = [1, 2, 3, 4, 5].map(i => new HvFigure(i, HV_ROW[i])); bdAdd({ veto: 'air', ground: true, update: step => hvLives(e, step) }); hvEnter(e, a, 'waits');
}
function hvLives(e, step) {                            // whatever he does
  const K = hvOf(), t = cb.g; K.marks = K.marks.filter(m => !m.off && (m.landed === null || t - m.landed < 60)); for (const q of K.arrives.filter(q => t >= q[0])) { K.arrives.splice(K.arrives.indexOf(q), 1); K.seats[q[1]].sits(true); K.lamps[q[1]].kindles(); }         // he sits down, and there is light beside him
  const st = hvAct(e)?.st; if (st !== 'tide' && K.flood > 0) K.flood = Math.max(0, K.flood - step / 950); if (e.dead || e.scripted) return; if (K.who === HV_ELF) { hvGoesWithHim(e); return; } hvHad(e);                                                                                         // the water goes back
  if (st !== 'dazed' && hvUp(e)) for (const l of hvAll('light')) if (l.holds(e.x, e.y)) { l.goes(); hvMoved(e, HV_ON); if (hvFirst('moved')) cbLog('That moves him. Now a blow does more'); break; }
}
function hvOff() {                                     // whatever is on its way comes to nothing
  const K = hvOf(); K.mark = null; for (const kind of ['pair', 'tide', 'wolf', 'wall']) for (const o of hvAll(kind)) o.callsOff(); for (const kind of ['shaft', 'reed', 'border']) for (const o of hvAll(kind)) o.goes(); if (K.mound) K.mound.until = cb.g; K.mound = K.wall = null; K.pool = false; hvComesOut();
}
function hvTurn(e, a) {
  const K = hvOf(), h = cb.hero; if (K.id !== 'own') { a.A = hvMove('no'); K.still = false; hvEnter(e, a, 'stalk'); if (K.id === 'hurl') hvHurl(); return; } a.A = hvMove(HV_IDS[K.who]); K.times = K.howls = 0;
  if (hvFirst('own' + K.who)) cbLog(['Tunnels: he comes up under Lio. As long as he is below, there is a ladder in his shafts', "Dwarves: he runs at Lio, three times. There is light before the dwarf's chair", 'Marsh: three waves. Behind a clump of reeds the water is still, as long as nobody cuts it', 'Treaty: a line that nobody may cross. Whoever stays close to it tempts him', 'We need no one. That has one letter too many'][K.who]);
  if (K.who === 0) { hvHeSays(e); hvEnter(e, a, 'dig'); } else if (K.who === 1) { hvHeSays(e); K.pool = true; hvEnter(e, a, 'horns'); } else if (K.who === HV_CHIEF) { hvHeSays(e); K.side = h.y < 200 ? -1 : 1; hvGoes(e, a, [bdHeld(h.x, 76, 164), HV_ENDS[h.y < 200 ? 1 : 0]], 'hops'); } else hvGoes(e, a, HV_TOP, 'goes_up');
}
function hvGoes(e, a, to, st) { const K = hvOf(); K.from = [e.x, e.y]; K.goal = to; hvEnter(e, a, st); if (Math.hypot(to[0] - e.x, to[1] - e.y) > 4) e.aim = bkSees(e, ...to); }
function hvWalks(e, [gx, gy], px) { const K = hvOf(), d = Math.hypot(gx - e.x, gy - e.y), k = Math.min(1, px / (d || 1)); e.x += (gx - e.x) * k; e.y += (gy - e.y) * k; K.walked += px; return Math.max(0, d - px); }                                                                          // toward there; how far it is still
function hvStalks(e, a, over, step) {
  const K = hvOf(), h = cb.hero, far = lcFar(e.x, e.y, h.x, h.y); K.still = far < 26 || K.still && far < 34; hvSees(e); if (!K.still) hvWalks(e, avKept(HV_ROOM, h.x, h.y), (far > 76 ? HV_STRIDE : HV_PACE) * step);
  if (K.id === 'hurl') { if (!hvAll('pair').length) hvRests(e, a, 190); } else if (far <= HV_NEAR) hvEnter(e, a, K.id === 'staff' ? 'staff_up' : 'no_up'); else if (over) hvRests(e, a, 142);          // (they are shouting: he only comes closer)
}
function hvAims(e, a, k) {                             // a red fan that goes round with him, and then it stays
  const K = hvOf(), h = cb.hero, staff = a.st === 'staff_up', [r, wide] = staff ? HV_STAFF : HV_PALM; if (k < 0.4 || !K.mark) {
    K.way = lcFar(e.x, e.y, h.x, h.y) > 2 ? nhToHim(e) : [0, 1]; hvSees(e); const deg = Math.atan2(K.way[1], K.way[0]) * 180 / Math.PI, on = staff ? HV_LUNGE : 0;
    if (!K.mark || Math.abs(angDiff(deg, K.mark.deg)) > 3) { const [x, y] = avKept(HV_ROOM, e.x + K.way[0] * on, e.y + K.way[1] * HV_FLAT * on).map(Math.round); K.mark = Object.assign(kgFan(x, y, r, deg, wide), { deg, x, y }); }
  } K.mark.fill = k;
}
function hvStrikes(e, a, ms, move) {
  if (a.did || ms < HV_STEP) return; a.did = true; const K = hvOf(), M = K.mark, [ux, uy] = [K.way[0], K.way[1] * HV_FLAT]; M.landed = cb.g; vgShakes(3, 180); hvHarms(move, (x, y) => M.holds(Math.round(x), Math.round(y)), e.x, e.y); if (move === 'palm') new HvWord('NO', [e.x + ux * 16, e.y + uy * 16], [e.x + ux * 60, e.y + uy * 60], 230, { high0: 44, high1: 16, arc: 0, once: 18 });                    // it is said to his face
}

// ---- how it begins
function hvWaits(e, a, ms, over) {
  const K = hvOf(), h = cb.hero; if (ms >= 300 && hvFirst('look')) ldSays(h.x, h.y - 58, 'LOOK BEHIND YOU, KID.', 700, true); if (ms >= 1700 && hvFirst('lot')) ldSays(h.x, h.y - 58, "...THAT'S A LOT OF PEOPLE.", 700, true);
  if (ms >= 3150) {                                    // one after the other they turn round, all but one
    if (hvFirst('no')) { ldSays(120, 26, 'WE SAID NO...', 700); for (const f of K.figures) if (f.who !== HV_ELF) f.turns = cb.g + [330, 0, 90, 250, 170][f.who]; K.turns = cb.g + 420; cbLog('"We said no… we said no… we said no…" One of them says nothing, and before him there is a gap'); } if (cb.g >= K.turns) e.aim = 90; hvFirstNo(ms - 3150);
  }
  if (over) { for (const f of K.figures) f.goes ??= cb.g; hvRests(e, a, 237); }
}
function hvFirstNo(ms) {                               // five times, down the road
  const K = hvOf(), h = cb.hero; K.lanes ??= HV_BANDS.map(([x0, x1]) => hvMark(hvStrip([x0, HV_ROW_Y, x1, 303], (x, y, k) => y <= HV_ROW_Y + 186 * k))); for (const m of K.lanes) m.fill = bdHeld(ms / HV_LANES, 0, 1); if (ms < HV_LANES) return;
  if (hvFirst('falls')) { vgShakes(3, 200); for (const m of K.lanes) m.landed = cb.g; for (const x of HV_FIVE) new HvWord('NO', [x, 126], [x, 298], 172 / HV_FALLS, { high0: 40, arc: 0, once: 26 }); }
  const line = 126 + (ms - HV_LANES) * HV_FALLS, at = (x, y) => Math.abs(y - line) < 9 && !(x > HV_GAP[0] && x < HV_GAP[1]); if (line < 306 && at(h.x, h.y)) hvHarms('no', at, h.x, h.y - 6);
}

// ---- how one of them goes, and the next one comes
function hvSinks(e) {                                  // on his knees
  const K = hvOf(); if (['kneel', 'kneels', 'rises', 'gone'].includes(hvAct(e)?.st)) return; hvOff(); for (const l of hvAll('light')) l.goes(); hvWell(e); [e.x, e.y] = avKept(HV_ROOM, e.x, e.y).map(Math.round); K.answered = null; hvInto(e, 'kneel');
}
const hvWell = e => { e.venom = e.burn = e.chill = e.static = e.rend = e.dazzleUntil = 0; e.marked = false; e.frozenUntil = e.stunUntil = e.pinnedUntil = e.statueUntil = 0; };                   // whatever Lio has laid on him is gone with him
function hvIsAnswered(e) {
  const K = hvOf(), side = e.x < 120 ? 1 : -1, there = hvOnRoad(e.x + 27 * side, e.y + 9, 12); hvHeSays(e, 700, -70); K.friend = new HvFriend(HV_ANSWERS[K.who][0], bdHeld(there[0] + 14 * side, 60, 180), 324, there, 0.19, { faces: side > 0 ? 'left' : 'right' });
}
function hvKneels(e, a, ms) {
  const K = hvOf(); if (K.answered === null) { if (ms >= 620 && (K.friend.there || ms > 1700)) { K.answered = cb.g; ldSays(e.x, e.y - 70, HV_ANSWERS[K.who][1], 1000, true); cbLog(`${HV_ANSWERS[K.who][0]}: "${['Shared.', 'Right here.', "It's back.", 'Kept, this time.', 'Everyone does.'][K.who]}"`); } }          // (where he has said his)
  else if (cb.g - K.answered >= 620) { hvSparks(e.x, e.y, 34, K.who, 14, 36); hvEnter(e, a, 'rises'); }
}
function hvGoesHome(e, a) {                            // in his own colours; and then he is nothing but light. And off she goes, back to the others
  const K = hvOf(), [x, y] = HV_SEATS[K.who]; hvSparks(e.x, e.y, 40, K.who, 16, 30); hvFlight([e.x, e.y], [x, y + 10], K.who); K.arrives.push([cb.g + 820, K.who]); K.friend?.goes(); hvEnter(e, a, 'gone');
}
function hvTakesTheFloor(e, a, who) {
  const K = hvOf(), s = K.seats[who], left = s.x < 120; Object.assign(K, { who, said: false, id: '', turn: 0, pairs: 0, walked: 0 }); s.does = 'empty'; twDust(s.x, s.y); if (who === HV_ELF) { hvSaysNothing(e, a); return; }
  [e.x, e.y] = [left ? HV_WEST + 13 : HV_EAST - 13, s.y - 2]; e.aim = left ? 0 : 180; ssTurned(e); K.goal = [left ? 86 : 154, bdHeld(e.y, 124, 256)]; hvEnter(e, a, 'comes');
}

// ---- Tunnels
const hvLit = on => { for (const s of hvAll('shaft')) s.lit = on && s.shuts === null; };
function hvTunnels(e, a, ms, k, over, step) {
  const K = hvOf(), h = cb.hero, m = K.mound, next = st => hvEnter(e, a, st);
  switch (a.st) {
    case 'dig': if (!a.did && ms >= 190) { a.did = true; if (!K.times) K.shaft = new HvShaft(e.x, e.y); } if (over) { if (!K.times) K.shaft.goes(); K.times++; K.mound = new HvMound(e.x, e.y); next('under'); } break;                                              // (that one he pulls shut behind him)
    case 'under': {
      hvLit(ms > 260); if (hvGoesIn(e, a)) return; const dx = h.x - m.x, dy = h.y - m.y, d = Math.hypot(dx, dy); if (d > 4) { const px = Math.min(d, HV_MOUND * step); m.x += dx / d * px; m.y += dy / d * px; } if (Math.floor(ms / 130) !== Math.floor((ms - step) / 130)) twDust(m.x, m.y + 2);
      if (ms > 420 && d < 7 || over) { [m.x, m.y] = hvOnRoad(m.x, m.y, 14).map(Math.round); K.mark = hvSpot(m.x, m.y, HV_COMES_UP); next('knocks'); } break;
    }
    case 'knocks': hvLit(true); if (hvGoesIn(e, a)) return; m.x = K.mark.x + (Math.floor(ms / 60) % 2 ? -1 : 1); K.mark.fill = k; if (over) { hvLit(false); [e.x, e.y] = [K.mark.x, K.mark.y]; m.until = cb.g; K.mound = null; hvSees(e); ssTurned(e); next('out'); } break;
    case 'out': if (!a.did) { a.did = true; const M = K.mark; M.landed = cb.g; vgShakes(4, 240); K.shaft = new HvShaft(e.x, e.y - 2); hvChips(e.x, e.y, 8, 8, 34); hvHarms('tunnel', (x, y) => M.holds(Math.round(x), Math.round(y)), e.x, e.y); } if (over) { K.mark = null; next('looks'); } break;
    case 'looks': hvSees(e); if (over) { if (K.times >= HV_DIGS) { for (const s of hvAll('shaft')) s.goes(); hvRests(e, a); } else next('dig'); } break;
    case 'meets': {                                    // one hears them, down there
      const s = K.shaft; if (ms < 300 && Math.floor(ms / 100) !== Math.floor((ms - step) / 100)) { twDust(s.x + Math.random() * 40 - 20, s.y + Math.random() * 16 - 6); vgShakes(2, 100); } if (!over) break; const side = s.x < 120 ? 1 : -1;
      e.away = e.outside = false; [e.x, e.y] = hvOnRoad(s.x + 30 * side, s.y + 2, 14).map(Math.round); e.aim = side > 0 ? 180 : 0; ssTurned(e); hvComesOut(); [h.x, h.y] = hvOnRoad(s.x - 16 * side, s.y + 8, 9); h.y = Math.min(h.y, 292); h.aim = side > 0 ? 0 : 180; h.face = dirOf8(h.aim);
      hvChips(s.x, s.y, 6, 9, 34); ldSays(h.x, h.y - 58, 'ROOM FOR TWO.', 900, true); cbLog('They meet in the middle'); hvMoved(e, HV_OWN_WORD); break;
    }
  }
}
function hvGoesIn(e, a) {                              // there is light in it, and a ladder
  const K = hvOf(), h = cb.hero, s = !h.held && !ssAloft(h) && hvAll('shaft').find(o => o.lit && o.holds(h.x, h.y)); if (!s) return false; K.shaft = s; K.inside = { x: s.x, y: s.y - 2 };
  Object.assign(h, { held: { by: K.inside, until: Infinity }, hidden: { from: 0, to: Infinity }, seq: null, slide: null, knock: null, toss: null, ride: null }); cb.charging = cb.down = null; cb.queued = false; cb.combo = 0; h.busyUntil = cb.g; K.mark = null; if (K.mound) K.mound.until = cb.g; K.mound = null; hvLit(false); hvEnter(e, a, 'meets'); return true;
}
function hvComesOut() { const K = hvOf(), h = cb.hero; if (!K.inside) return; K.inside = null; h.held = h.hidden = h.knock = h.toss = null; h.inv = Math.max(h.inv, cb.g + 700); cb.stepFrom = null; }

// ---- Dwarves
function hvThrough(x, y, ux, uy) {                     // from there on that way (in the picture), as far as the road goes
  const [x0, y0, x1, y1] = HV_ROOM; let far = 1e9; for (const [u, lo, hi] of [[ux, x0 - x, x1 - x], [uy, y0 - y, y1 - y]]) if (Math.abs(u) > 0.001) far = Math.min(far, Math.max(0, (u > 0 ? hi : lo) / u)); return [x + ux * far, y + uy * far];
}
function hvDwarves(e, a, ms, k, over) {
  const K = hvOf(), h = cb.hero, next = st => hvEnter(e, a, st);
  switch (a.st) {
    case 'horns':
      K.pool = K.times > 0 || Math.floor(ms / 110) % 2 === 0 || k > 0.6; if (!a.did) { a.did = true; if (!K.times) ldSays(190, 43, 'OVER HERE!', 900, true); }
      if (k < 0.34 || !K.mark) {                       // it follows him, and then it doesn't
        const [ux, uy] = Math.hypot(h.x - e.x, h.y - e.y) < 3 ? [0, 1] : bdUnit(h.x - e.x, h.y - e.y); hvSees(e); K.from = [e.x, e.y]; let to = hvThrough(e.x, e.y, ux, uy); if (Math.hypot(to[0] - e.x, to[1] - e.y) < 40) to = hvThrough(e.x, e.y, ...bdUnit(h.x - e.x, h.y + 1 - e.y));                                 // (with his back to the kerb: then back across the road)
        if (!K.mark || Math.hypot(to[0] - K.goal[0], to[1] - K.goal[1]) > 3) { K.goal = to; K.mark = avLane(e.x, e.y, ...to, HV_HORNS); }
      } K.mark.fill = k; if (over) { K.mark.landed = cb.g; K.times++; next('charge'); } break;
    case 'charge': {
      const [fx, fy] = K.from, [gx, gy] = K.goal, far = Math.hypot(gx - fx, gy - fy), on = Math.min(far, HV_FAST * ms), q = far > 0.5 ? on / far : 0, [ux, uy] = bdUnit(gx - fx, (gy - fy) / HV_FLAT); [e.x, e.y] = [Math.round(fx + (gx - fx) * q), Math.round(fy + (gy - fy) * q)];
      const at = (x, y) => { const dx = x - e.x, dy = (y - e.y) / HV_FLAT; return Math.abs(dx * ux + dy * uy - 4) <= 16 && Math.abs(dx * uy - dy * ux) <= HV_HORNS; }; if (!a.did && at(h.x, h.y) && hvHarms('horns', at, e.x - ux * 6, e.y - uy * HV_FLAT * 6) === 'hurt') a.did = true;
      if (K.seats[0].lit && lcFar(e.x, e.y, ...HV_POOL) <= HV_POOL_R && lcFar(fx, fy, ...HV_POOL) > HV_POOL_R) { hvStand('ON', e.x, e.y, 60); ldSays(190, 43, "THAT WASN'T SO HARD.", 1100, true); cbLog('Dwarves? There sits one, in the light'); hvMoved(e, HV_OWN_WORD); return; }                                              // (he has to run into it)
      if (on >= far) { K.mark = null; twDust(e.x, e.y); vgShakes(3, 180); next('skids'); } break;
    }
    case 'skids': hvSees(e); if (over) { if (K.times >= HV_CHARGES) { K.pool = false; hvRests(e, a); } else next('horns'); } break;
  }
}

// ---- Marsh
const hvStanding = () => hvAll('reed').filter(r => !r.cut && r.ebbs === null);
function hvMarsh(e, a, ms, over) {
  const K = hvOf(); e.aim = 90; K.flood = bdHeld(ms / 831, 0, 1); if (ms >= 451 && !a.did) { a.did = true; K.waves = 0; for (const p of HV_REEDS) new HvReed(...p); } if (a.did && K.waves < HV_WAVES.length && ms >= HV_WAVES[K.waves]) new HvTide(K.waves++ % 2 ? -1 : 1);
  if (!over) return; const those = hvStanding(); if (those.length >= HV_STILL_STAND) { for (const r of those) hvSparks(r.x, r.y, 22, 2, 7); cbLog('The marsh is still there. She has seen it'); hvMoved(e, HV_OWN_WORD); } else { hvOff(); hvRests(e, a); }
}

// ---- Treaty
function hvJumps(e, k, top) { const K = hvOf(); [e.x, e.y] = [0, 1].map(i => Math.round(K.from[i] + (K.goal[i] - K.from[i]) * k)); e.gbLift = Math.round(top * 4 * k * (1 - k)); }
const hvAcross = () => (cb.hero.y - hvOf().border.y) * hvOf().side < 0;
function hvBurns() {                                   // has Lio crossed it, or is he on it?
  const B = hvOf().border, h = cb.hero; if (!B?.burns()) return false; if (B.holds(h.x, h.y)) hvHarms('fire', (x, y) => B.holds(x, y), h.x, B.y + (h.y < B.y ? 4 : -4)); return hvAcross() && !B.holds(h.x, h.y);
}
function hvTreaty(e, a, ms, k, over, step) {
  const K = hvOf(), h = cb.hero, next = st => hvEnter(e, a, st);
  switch (a.st) {
    case 'hops':
      hvJumps(e, bdHeld((k - 0.16) / 0.68, 0, 1), 30); if (!over) break; hvSees(e); twDust(e.x, e.y); { let y = bdHeld(Math.round((e.y + h.y) / 2), 162, 240); if (Math.abs(h.y - y) < 4) y -= 22 * K.side; K.border = new HvBorder(y); } K.near = 0; next('draws'); break;
    case 'draws': hvBurns(); hvSees(e); if (over) next('keeps'); break;
    case 'keeps': {                                    // on his side of it he walks to and fro, as Lio does on the other
      const broken = hvBurns(), x = bdHeld(h.x, HV_ROOM[0] + 6, HV_ROOM[2] - 6) - e.x, close = Math.abs(h.y - K.border.y) < HV_CLOSE; K.still = Math.abs(x) < 5 || K.still && Math.abs(x) < 13; if (!K.still) { hvWalks(e, [e.x + Math.sign(x) * 20, e.y], HV_PACE * step); e.aim = x < 0 ? 180 : 0; } else hvSees(e);
      K.near = close ? K.near + step : 0; if (broken || K.near > 534 && ms > 356) next('crouch'); else if (ms > 1484 && !close && K.howls < 2) next('howl'); else if (ms > 1484 && !close || over) { K.border.goes(); hvRests(e, a); } break;
    }
    case 'howl': hvBurns(); if (!a.did && ms >= 392) { a.did = true; const y = bdHeld(h.y, 122, 286); for (let i = 0; i < 2 + hvHalf(); i++) new HvWolf(bdHeld(y + [0, -26, 26][i], 122, 290), (i + K.howls) % 2 ? -1 : 1, 428 * i); K.howls++; } if (over) { K.near = 0; next('keeps'); } break;
    case 'crouch': hvBurns(); if (k < 0.8 || !K.mark) { const [x, y] = hvOnRoad(h.x, h.y, 14).map(Math.round); if (!K.mark || x !== K.mark.x || y !== K.mark.y) K.mark = hvSpot(x, y, HV_LEAP); K.goal = [x, y]; hvSees(e); } K.mark.fill = k * 0.5; if (over) { K.from = [e.x, e.y]; next('leap'); } break;
    case 'leap': hvBurns(); K.mark.fill = 0.5 + k * 0.5; hvJumps(e, k, 40); if (over) { e.gbLift = 0; hvLands(e, a); } break;
    case 'lands': if (over) hvRests(e, a); break;
  }
}
function hvLands(e, a) {
  const K = hvOf(), M = K.mark, broken = !hvAcross(); M.landed = cb.g; hvMark(M); K.mark = null; vgShakes(5, 260); hvChips(e.x, e.y, 4, 6, 30); twDust(e.x, e.y); const hit = hvHarms('leap', (x, y) => M.holds(Math.round(x), Math.round(y)), e.x, e.y) === 'hurt'; K.border.goes(true);                                              // (he has come over to Lio: he has crossed it himself)
  if (broken && !hit) { cbLog('He has crossed it himself'); hvMoved(e, HV_OWN_WORD); } else hvEnter(e, a, 'lands');
}

// ---- We Need No One
function hvNoOne(e, a, ms, over) {
  const K = hvOf(); e.aim = 90; if (a.st === 'decree') { if (over) { K.wall = new HvWall(e, 138); hvEnter(e, a, 'stands'); } return; } if (ms > 1200 && hvFirst('letter')) ldSays(120, 256, 'ONE LETTER TOO MANY, KID.', 1300, true); if (!K.wall || K.wall.over || over) { K.wall?.callsOff(); K.wall = null; hvRests(e, a); }
}

// ---- ...
function hvSaysNothing(e, a) {                         // he is there all at once, at the end of the road
  const K = hvOf(); [e.x, e.y] = HV_YOUNG; e.aim = 90; ssTurned(e); twDust(...HV_YOUNG); hvWell(e); hvEnter(e, a, 'still'); K.old = new HvFriend('Ithiel', 150, 326, [150, 288], 0.1); K.stamps = null; cbLog('The last of them says nothing. No blow reaches him');
}
function hvGoesWithHim(e) {                            // old Ithiel goes up the road as long as somebody goes with him. He has been here every night for seventy years: he knows where it comes down, and where one can stand
  const K = hvOf(), O = K.old, h = cb.hero, t = cb.g; if (!O) return; if (K.stamps === null) { if (!O.there) return; K.stamps = t + 1306; K.nothing = t + 1500; ldSays(O.x, O.y - 58, "IT'S SHORTER WITH COMPANY.", 1200, true); cbLog('Ithiel goes up to him, as long as somebody goes with him. In the O one can stand'); }
  const S = K.slab, there = !!S && S.until > t && S.there(), near = lcFar(O.x, O.y, h.x, h.y) <= HV_COMPANY; if (there) { O.goal = [HV_X[1], S.y]; O.fast = HV_OLD[1]; } else if (near) { O.goal = O.y > HV_BEFORE[1] + 24 ? [148, Math.max(HV_BEFORE[1] + 22, O.y - 30)] : HV_BEFORE; O.fast = HV_OLD[0]; } else O.goal = [O.x, O.y];
  O.waits = !near && !there; if (t >= K.stamps && O.y > HV_BEFORE[1] + 26) { K.stamps = t + HV_STAMPS; hvInto(e, 'stamp'); K.slab = new HvSlab(bdHeld(O.y - (near ? 12 : 0), 178, 268)); }                                                          // (alone he gets no further)
  if (K.nothing !== null && t >= K.nothing) { K.nothing = null; ldSays(e.x, e.y - 84, HV_WORDS[HV_ELF], 900); } const left = Math.max(1, Math.round(e.max / 6 * (1 - Math.floor(bdHeld((288 - O.y) / (288 - HV_BEFORE[1]), 0, 1) * 3 + 0.02) / 3)));                       // with every third of the way a third of what is left
  if (left < e.hp) { e.hp = left; hvSparks(O.x, O.y, 24, HV_ELF, 9); } if (O.x === HV_BEFORE[0] && O.y === HV_BEFORE[1] && !there) hvEnds(e);
}

// ---- one step of a move; at its end he rests (gbStep)
function hvStepOn(e, step) {
  const a = e.act, K = hvOf(), ms = cb.g - a.g0, all = hvFor(a.st), over = ms >= all, k = bdHeld(ms / all, 0, 1), next = st => hvEnter(e, a, st);
  switch (a.st) {
    case 'waits': hvWaits(e, a, ms, over); break;
    case 'comes': if (hvWalks(e, K.goal, HV_STRIDE * step) < 1 || ms > 1900) hvRests(e, a, 237); break;
    case 'stalk': hvStalks(e, a, over, step); break;
    case 'staff_up': case 'no_up': hvAims(e, a, k); if (over) { K.from = [e.x, e.y]; next(a.st.slice(0, -3)); } break;
    case 'staff': { const q = Math.min(1, ms / HV_STEP), M = K.mark; [e.x, e.y] = [Math.round(K.from[0] + (M.x - K.from[0]) * q), Math.round(K.from[1] + (M.y - K.from[1]) * q)]; hvStrikes(e, a, ms, 'staff'); if (over) hvRests(e, a); break; }
    case 'no': hvStrikes(e, a, ms, 'palm'); if (over) hvRests(e, a); break;
    case 'dazed': if (cb.g >= K.open) hvRests(e, a, 309); break;
    case 'kneel': if (over) { next('kneels'); hvIsAnswered(e); } break;
    case 'kneels': hvKneels(e, a, ms); break;
    case 'rises': if (over) hvGoesHome(e, a); break;
    case 'gone': if (over) hvTakesTheFloor(e, a, K.who + 1); break;
    case 'dig': case 'under': case 'knocks': case 'out': case 'looks': case 'meets': hvTunnels(e, a, ms, k, over, step); break;
    case 'horns': case 'charge': case 'skids': hvDwarves(e, a, ms, k, over); break;
    case 'goes_up': if (hvWalks(e, K.goal, HV_STRIDE * step) < 1 || over) { e.aim = 90; hvHeSays(e, 1000); next(K.who === 2 ? 'tide' : 'decree'); } break;
    case 'tide': hvMarsh(e, a, ms, over); break;
    case 'hops': case 'draws': case 'keeps': case 'howl': case 'crouch': case 'leap': case 'lands': hvTreaty(e, a, ms, k, over, step); break;
    case 'decree': case 'stands': hvNoOne(e, a, ms, over); break;
    case 'still': e.aim = 90; break;
    case 'stamp': if (over) next('still'); break;
    case 'ends': hvEndsSo(e, a, ms); break;
  }
}
function hvPose(e, a, t = cb.g) {                      // which drawing of whoever has the floor is up: [action, drawing]
  const A = BOSSES[e.boss].anims, K = hvOf(), loops = (act, ms) => { const id = hvNamed(act), [, n, d] = A[id]; return [id, Math.floor(ms / d) % n]; }; if (!a?.st) return loops('idle', Math.max(0, t - (e.since ?? 0))); const [, , act, seen] = HV_OWN[a.st], ms = Math.max(0, t - a.g0), id = hvNamed(act);
  if (['comes', 'goes_up'].includes(a.st) || ['stalk', 'keeps'].includes(a.st) && !K.still) return [hvNamed('walk'), Math.floor(K.walked / HV_LOOP) % 8]; if (['stalk', 'keeps'].includes(a.st)) return loops('idle', t); if (a.st === 'charge') return [id, Math.floor(ms / 76) % 6];
  if (a.st === 'tide') { const w = (ms - HV_WAVES[0] + 2078) % 2078; return [id, ms < 160 ? 0 : ms < 320 ? 1 : w < 760 ? 2 + Math.floor(ms / 170) % 2 : w < 903 ? 4 : w < 1425 ? 5 : 1 + Math.floor(ms / 250) % 2]; }                                                                        // with every wave she lifts it, and lets it go
  if (a.st === 'ends') { const T = HV_ENDS_SO; return ms >= T[0] && ms < T[0] + 668 ? ['elf_stamp', Math.min(3, Math.floor((ms - T[0]) / 167))] : ms < T[3] - 340 ? loops('still', ms) : ms < T[3] ? ['elf_kneel', Math.min(3, Math.floor((ms - T[3] + 340) / 85))] : ['elf_rise', Math.min(2, Math.floor((ms - T[3]) / 167))]; }          // he gets up, in his own colours
  return seen ? [id, seen[bdHeld(Math.floor(ms / hvFor(a.st) * seen.length), 0, seen.length - 1)]] : loops(act, ms);
}

// ---- the end: yes
function hvEnds(e) { const K = hvOf(); hvOff(); e.scripted = true; e.hp = 0; hvWell(e); K.old.waits = false; K.old.faces = 'up'; hvInto(e, 'ends'); e.act.A = { id: 'yes', name: 'Yes' }; }
function hvEndsSo(e, a, ms) {
  const K = hvOf(), T = HV_ENDS_SO, O = K.old; e.aim = 90; if (ms >= T[0] && hvFirst('last')) K.slab = new HvSlab(214, { stays: true, born: cb.g - HV_SLAB.warns + 620 }); if (ms >= T[1] && hvFirst('yes')) { ldSays(O.x + 26, O.y - 54, HV_ANSWERS[HV_ELF][1], 1500, true); cbLog('Ithiel says it now: "Yes."'); } if (ms >= T[2] && hvFirst('turns')) K.slab.turns = cb.g;
  if (ms >= T[3] && hvFirst('light')) { vgShakes(3, 260); K.lamps[HV_ELF].kindles(); for (const x of HV_X) hvSparks(x, 214, 6, 4, 14, 44); hvSparks(e.x, e.y, 40, HV_ELF, 14, 34); }
  if (ms >= T[4]) { if (hvFirst('lanterns')) { for (let i = 0; i < 5; i++) hvLantern(K.seats[i].x, K.seats[i].y - 46, i, 190 * i); e.away = true; hvSparks(e.x, e.y, 40, HV_ELF, 16, 30); hvLantern(e.x, e.y - 40, HV_ELF); cbLog('Six lanterns, let go of'); } for (let i = 0; i < 5; i++) if (ms >= T[4] + 190 * i && K.seats[i].does !== 'empty') { K.seats[i].does = 'empty'; hvSparks(K.seats[i].x, K.seats[i].y, 40, i, 9); } }          // six of them
  if (ms >= T[5] && hvFirst('bye')) ldSays(O.x, O.y - 58, '...GOODBYE.', 1500, true); if (ms >= T[6] && hvFirst('dome')) { K.dome = cb.g; vgShakes(4, 700); cbLog('At the end of the road the dark opens. There is a throne in it'); } if (ms >= T[7]) cbKill(e, {});
}

// ---- how it is seen
function hvRoad(ctx) {                                 // night on it; or it is under water, from the kerbs inwards; and for a moment it is noon
  const K = hvOf(), day = hvDay(), part = (k, x, y, w, h) => blit(ctx, HV_PIC.road, 240 * k + x, y, w, h, x, y), dot = (x, y, h, tone) => { ctx.fillStyle = tone; ctx.fillRect(x, y, 2, h); }; if (day >= 1) { part(2, 0, 0, 240, 304); return; } part(K.flood >= 1 ? 1 : 0, 0, 0, 240, 304);
  if (K.flood > 0 && K.flood < 1) for (let y = 0; y < 304; y += 4) { const w = bdHeld(Math.round(K.flood * 130 - 5 + 3 * Math.sin(y * 0.21) + 2 * Math.sin(y * 0.083 + 1)), 0, 120); if (w <= 0) continue; part(1, 0, y, w, 4); part(1, 240 - w, y, w, 4); if (w < 119) { dot(w - 2, y, 4, '#8cdcd2'); dot(240 - w, y, 4, '#8cdcd2'); } }          // its edge
  if (day > 0) { const r = day * day * (3 - 2 * day) * 560, N = K.noon; for (let y = 0; y < 304; y += 2) { const up = (y + 1 - N.y) / HV_FLAT; if (Math.abs(up) >= r) continue; const half = Math.sqrt(r * r - up * up), a = bdHeld(Math.round(N.x - half), 0, 240), b = bdHeld(Math.round(N.x + half), 0, 240); if (b > a) part(2, a, y, b - a, 2); for (const x of [a, b - 2]) if (x > 0 && x < 238) dot(x, y, 2, '#fff4c8'); } }          // a circle of it, over the ground
}
function hvFloor(ctx) {                                // the road, and what is on it: under everyone
  const K = cb.veto; if (!K?.on) return; hvRoad(ctx); if (K.dome !== null) blit(ctx, HV_PIC.dome, 0, Math.min(4, Math.floor((cb.g - K.dome) / 230)) * 100, 240, 100, 0, 0); if (K.pool) blit(ctx, HV_PIC.light, (4 + Math.floor(cb.g / 260) % 2) * 96, 0, 96, 64, HV_POOL[0] - 48, HV_POOL[1] - 32);
  for (const kind of ['lamp', 'shaft', 'light', 'slab', 'tide']) for (const o of hvAll(kind)) o.floor(ctx); for (const m of K.marks) m.draw(ctx); if (K.mark) K.mark.draw(ctx);
}

// ---- the demo's Lio: he mostly stands his ground when they hurl it, and turns their words round when he can; and he goes with Ithiel
function hvBot(h) {
  const K = cb.veto, e = K && hvIt(); if (!K?.on || !e || e.dead) return false; const B = K.bot, st = hvAct(e)?.st ?? 'rest', ms = cb.g - (hvAct(e)?.g0 ?? cb.g), melee = cbMelee(), back = !!cbMoves().step.backwards, still = () => { cb.move = [0, 0]; return true; }, may = () => cb.steps > 0 && cb.g - cb.lastStep > 400; if (h.held || e.scripted) return still();
  if (st !== K.sees) { K.sees = st; const r = Math.random(); if (st === 'dig' && !K.times) B.goes = r < 0.7; if (st === 'horns' && !K.times) B.lures = r < 0.75; if (st === 'hops') B.tempts = r < 0.75; } const P = hvAll('pair')[0]; if (P && P !== B.pair) { B.pair = P; B.stands = Math.random() < 0.72; }
  const dash = (x, y) => { if (back) { h.aim = Math.atan2(-y, -x) * 180 / Math.PI; h.face = dirOf8(h.aim); cb.move = [0, 0]; } else cb.move = bdUnit(x, y); cbStep(); return true; };                                                                    // that way (the bow's goes backwards)
  const S = K.slab && K.slab.until > cb.g && K.slab.there() ? K.slab : null, reds = [...K.marks, K.mark].filter(m => m && m.landed === null && !m.off && m.red !== HV_GOLD), lines = hvAll('wolf').filter(w => w.mark?.landed != null), shut = (x, y) => blocked(x, y, 5), W = K.wall?.down && K.wall.noon === null ? K.wall : null;
  const red = (x, y) => reds.some(m => m.holds(Math.round(x), Math.round(y))) || lines.some(w => Math.abs(y - w.y) < 13 && (x - w.x) * w.way > -20) || !!S && S.holds(x, y) || !!K.border?.burns() && K.border.holds(x, y) || !!W && Math.abs(y - W.y - 4) < 14;
  const flees = late => {                              // the nearest place where nothing comes down (and there he goes, and doesn't dither)
    let best = null, least = 1e9; if (B.goal && cb.g < B.goal[2] && !shut(B.goal[0], B.goal[1]) && !red(B.goal[0], B.goal[1])) { best = B.goal; least = Math.hypot(best[0] - h.x, best[1] - h.y); } for (let r = 4; r <= 72 && !best; r += 4) for (let i = 0; i < 24; i++) { const [ux, uy] = uv(i * 15), x = h.x + ux * r, y = h.y + uy * r; if (!shut(x, y) && !red(x, y)) { least = r; best = B.goal = [x, y, cb.g + 700]; break; } } if (!best) return still();
    cb.move = bdUnit(best[0] - h.x, best[1] - h.y); return late && least > 11 && may() ? dash(best[0] - h.x, best[1] - h.y) : true;
  };
  const to = (x, y, near = 3) => { if (Math.hypot(x - h.x, y - h.y) < near) return still(); const [ux, uy] = bdUnit(x - h.x, y - h.y); if (red(h.x + ux * 9, h.y + uy * 9) && !red(h.x, h.y)) return still(); cb.move = [ux, uy]; return true; };
  const strikes = (o, reach) => { const q = cbAtObj(o, h.x, h.y), dx = q.x - h.x, dy = q.y - h.y, d = Math.hypot(dx, dy); if (d > reach) return to(q.x - dx / d * (reach - 3), q.y - dy / d * (reach - 3)); cb.move = [0, 0]; h.aim = Math.atan2(dy, dx) * 180 / Math.PI; h.face = dirOf8(h.aim); if (cb.g >= cb.botNext) { cb.botNext = cb.g + 230; cbTap(); } return true; };
  const taps = () => { if (!e.outside && !e.away && dist(h, e) <= (melee ? 34 : 112) + (e.r || 0) && cb.g >= cb.botNext) { cb.botNext = cb.g + 230; cbTap(); } return still(); };
  if (st === 'crouch' && ms < 0.8 * hvFor('crouch')) return still(); if (red(h.x, h.y)) return flees(reds.some(m => m.fill > 0.72 && m.holds(Math.round(h.x), Math.round(h.y))) || lines.length > 0 || !!W || !!S && cb.g - S.born > HV_SLAB.warns - 260 || !!K.border?.holds(h.x, h.y));
  if (K.who === HV_ELF) { const O = K.old; return !O ? still() : S ? to(HV_X[1] + 8, S.y + 3) : to(O.x + (O.x > 140 ? -16 : 16), Math.min(290, O.y + 6)); }                                                                               // he goes with him; and where it comes down he stands in the O
  if (HV_APART.includes(st)) return still(); if (P && !P.landed && B.stands) return taps();
  if (HV_BELOW.includes(st)) { const s = B.goes && hvAll('shaft').filter(o => o.lit).sort((p, q) => Math.hypot(p.x - h.x, p.y - h.y) - Math.hypot(q.x - h.x, q.y - h.y))[0]; if (s) { const dx = s.x - h.x, dy = s.y - h.y; if (Math.hypot(dx, dy) > 26 && may() && st === 'knocks') return dash(dx, dy); cb.move = bdUnit(dx, dy); return true; } if (st === 'under') { const m = K.mound; return m ? to(h.x < 120 ? 170 : 70, m.y < 200 ? 262 : 140) : still(); } return still(); }          // down the ladder; or away from it
  if (['horns', 'skids'].includes(st) && B.lures && !K.mark?.landed) { if (st === 'horns' && ms > 0.34 * hvFor('horns')) return taps(); const [ux, uy] = bdUnit(HV_POOL[0] - e.x, HV_POOL[1] - e.y); return to(Math.min(191, HV_POOL[0] + ux * 6), Math.max(108, HV_POOL[1] + uy * 6)); }                                      // so that the light is on his way
  if (st === 'tide') { const T = hvAll('tide').find(o => cb.g - o.born < HV_RISES || o.holds(o.x, h.y)), way = T ? T.way : K.waves % 2 ? -1 : 1, r = hvStanding().sort((p, q) => Math.hypot(p.x - h.x, p.y - h.y) - Math.hypot(q.x - h.x, q.y - h.y))[0]; return r ? to(r.x + way * 13, r.y - 6) : taps(); }          // behind a clump of reeds, and he cuts nothing
  if (['draws', 'keeps', 'howl', 'hops'].includes(st)) { const y = K.border?.y ?? 200; return st === 'hops' ? still() : to(bdHeld(h.x, 70, 170), bdHeld(y + K.side * (B.tempts ? 40 : 66), 106, 290)); }
  if (st === 'stands' || st === 'decree') { const b = W?.blocks[4]; return b?.stands() ? strikes(b, melee ? 24 : 58) : to(184, 178); }
  const L = hvAll('light').find(l => l.used === null && !l.holds(e.x, e.y)); if (L && ['rest', 'stalk'].includes(st) && Math.hypot(L.x - h.x, L.y - h.y) < 70) { const [ux, uy] = bdUnit(L.x - e.x, L.y - e.y), x = L.x + ux * 14, y = L.y + uy * 9; if (!shut(x, y) && Math.hypot(x - h.x, y - h.y) > 8) return to(x, y); return taps(); }                       // the light between him and Lio
  return false;
}
