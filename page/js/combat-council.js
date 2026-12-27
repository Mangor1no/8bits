// Keeper of the Light preview page: the moves of the Hollow Vanguard (Chapter 25). A road of black stone runs into the dark, and across it stand six shadows: the six leaders who said no at the Council, one of them
// a young elf with silver hair, who said nothing at all. One after the other has the floor, as they had it there: dwarf, orc, queen, chief, king, and the elf. The others sit at the end of the land, three on either side of
// the road, and hurl it: one from the left and one from the right at Lio, and more of them all round him. The one rule: where two NOs run into each other there is an ON in the middle, and they do that over him who has stood
// his ground. Whoever has the floor and is in that light is moved by it; and if somebody on the right sits in the light already he hurls an ON, and it is NOON over this land for a while. Each of them has a word of his own, the
// one with which he said no, and each of these can be turned round. Tunnels: whoever goes down his shaft meets him in the middle. Dwarves: he runs at everything, and there is light before the dwarf's chair. Marsh: the sea
// comes from both sides at once, and where two waves run into each other nothing is left of them; and what holds it off is a clump of reeds, if nobody cuts it. Treaty: a line that nobody may cross. He draws it again and again,
// each time closer; and whoever stays close to it tempts him to cross it himself. We Need No One: it comes down the land letter by letter, and has one letter too many. Who has been moved so far that he is on his knees is answered
// by one of ours, and sits down in his own colours. The last of them says nothing, and no blow reaches him: old Ithiel goes up to him, as long as somebody goes with him.
// The same moves as in the game, with its measures (hollow_vanguard.gd, council.gd; pictures: art/src/handdrawn/hollow/things.py). Lio walks here at 64 px a second, there at 76: so whatever he has to walk out of, or to,
// takes its time here, and what comes after him is slower, by as much. What it shares with other fights is in combat-bedtime.js, combat-mirrors.js, combat-caravan.js, combat-troll.js, combat-scorpion.js,
// combat-knight.js, combat-vanguard.js, combat-thornwall.js, combat-doubt.js and combat-herald.js. Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const HV_SHAPES = ['wesaidno', 'tunnels', 'dwarves', 'marsh', 'treaty', 'weneednoone'];
const HV_PIC = Object.fromEntries(['seat', 'road', 'dome', 'word', 'chip', 'wall', 'giant', 'shaft', 'mound', 'reed', 'wave', 'crest', 'foam', 'border', 'post', 'lamp', 'glow', 'lantern', 'light', 'spark', 'rock', 'crash', 'quake'].map(k => [k, `enemies/hollow-vanguard-${k}.png`]));
const HV_SIX = ['dwarf', 'orc', 'queen', 'chief', 'king', 'elf'], HV_CHIEF = 3, HV_KING = 4, HV_ELF = 5;                      // as they spoke at the Council
const HV_WORDS = ['TUNNELS.', 'DWARVES.', 'MARSH.', 'TREATY.', 'WE NEED NO ONE.', '...'], HV_IDS = ['tunnels', 'dwarves', 'marsh', 'treaty', 'noone', 'no'];
const HV_ANSWERS = [['Thorga', 'SHARED.'], ['Kara', 'RIGHT HERE.'], ['Coralie', "IT'S BACK."], ['Wren', 'KEPT, THIS TIME.'], ['Bramble', 'EVERYONE DOES.'], ['Ithiel', 'YES.']];
// what he does: ms for the first three of them and for the others, the action, and which of its drawings are up over that time (null: it loops, or has a way of its own: hvPose; [action, drawing]: borrowed from another)
const HV_OWN = {
  waits: [6300, 6300, 'idle', null], comes: [1, 1, 'walk', null], stalk: [2000, 1700, 'walk', null],
  staff_up: [780, 690, 'staff_windup', [0, 1, 2, 2]], staff: [332, 332, 'staff', [0, 1, 2, 3]], back_up: [640, 570, 'staff', [3]], back: [332, 332, 'staff', [2, 1, 0, ['staff_windup', 2]]], ram_up: [720, 640, 'staff_windup', [2, 1, 1, 1]], ram: [415, 415, 'staff', [4]],
  no_up: [760, 660, 'no_windup', [0, 1, 2, 2]], no_more: [600, 520, 'no_windup', [1, 2, 2]], no: [332, 332, 'no', [0, 1, 2, 3]],
  dazed: [1, 1, 'dazed', null], kneel: [332, 332, 'kneel', [0, 1, 2, 3]], kneels: [2400, 2400, 'kneel', [3]], rises: [640, 640, 'rise', [0, 1, 2, 2, 2]], gone: [440, 440, 'idle', null],
  dig: [415, 415, 'dig', [0, 1, 2, 3, 4]], under: [2400, 2400, 'idle', null], knocks: [880, 780, 'idle', null], out: [415, 415, 'out', [0, 1, 2, 3, 4]], looks: [270, 220, 'idle', null], meets: [460, 460, 'idle', null],
  horns: [980, 880, 'horns', [0, 1, 2, 2, 2, 2]], again: [780, 700, 'horns', [1, 2, 2, 2]], charge: [1, 1, 'charge', null], skids: [300, 249, 'horns', [2, 1, 0]], goes_up: [3000, 3000, 'walk', null], tide: [24000, 24000, 'tide', null],
  hops: [480, 480, 'leap', [0, 1, 2, 2, 3, 4]], draws: [480, 480, 'no', [0, 1, 2, 3, 3, 3]], keeps: [7125, 7125, 'idle', null], howl: [760, 760, 'howl', [0, 1, 2, 2, 2]], crouch: [700, 640, 'leap', [0]], leap: [500, 460, 'leap', [1, 2, 2, 3]], lands: [415, 415, 'leap', [4]],
  decree: [760, 760, 'decree', [0, 1, 2, 3, 3]], stands: [20000, 20000, 'decree', [3]], still: [1, 1, 'still', null], stamp: [500, 500, 'stamp', [0, 1, 2, 3]], ends: [8700, 8700, 'still', null],
};
const HV_BELOW = ['under', 'knocks', 'meets'], HV_APART = ['waits', 'kneel', 'kneels', 'rises', 'gone'];                     // nobody sees him then; and no blow reaches him then, either
const HV_TURNS = [['staff', 'hurl', 'own', 'no', 'hurl', 'own'], ['hurl', 'staff', 'own', 'no', 'hurl', 'own'], ['no', 'hurl', 'staff', 'own', 'hurl', 'own'], ['hurl', 'staff', 'own', 'no', 'hurl', 'own'], ['no', 'hurl', 'staff', 'own', 'hurl', 'own']];          // each of them, in turn ("hurl": he only comes closer, and the others hurl it)
const HV_HARM = { no: 26, palm: 32, staff: 38, ram: 40, tunnel: 42, stone: 24, horns: 48, wave: 34, fire: 23, wolf: 26, leap: 46, wall: 38, giant: 50 }, HV_FROM = { tunnel: 'tunnels', stone: 'tunnels', horns: 'dwarves', wave: 'marsh', fire: 'treaty', wolf: 'treaty', leap: 'treaty', wall: 'noone' };
const HV_BLOWS = { no: [24, 0], palm: [102, 0], staff: [60, 0], ram: [72, 0], tunnel: [66, 0], stone: [18, 0], horns: [96, 0], wave: [66, 0], fire: [54, 0], wolf: [30, 0], leap: [66, 0], wall: [78, 0], giant: [18, 0] };                      // how far it throws Lio
const HV_OPEN = 1.35, HV_ON = 0.03, HV_NOON = 0.05, HV_OWN_WORD = 0.045, HV_LAST_LETTER = 0.065, HV_DAZE = [1950, 1750], HV_NOON_MS = 3000;                              // so much a blow does while he is moved; and so much of it costs him an ON, noon, his own word turned round, and the king's; ms
const HV_STEP = 83, HV_FLAT = 0.62, HV_GOLD = '#ffc84a', HV_END = 104, HV_LAND = [CB.L, CB.R];                                // ms: a drawing; the ground lies so flat; there the step begins on which they sit, and from there on up it is dark; and so far the land goes: to both edges of the screen
const HV_SEATS = [[260, 97], [-124, 97], [-72, 97], [312, 97], [-20, 97], [364, 97]], HV_LAMPS = HV_SEATS.map(([x, y]) => [x + (x < 120 ? 26 : -30), y]);
const HV_ROOM = [CB.L + 14, 114, CB.R - 14, 288], HV_TOP = 116, HV_ROW = [260, -20, 36, 148, 92, 204], HV_ROW_Y = 124;       // where they walk; and how they stand at first, across the road and beyond it; the elf has the gap before him
const HV_GAP = [178, 230], HV_EACH = 27, HV_TIMES = 3, HV_EVERY = 330, HV_LANES = 1140, HV_FALLS = 0.15;          // and there the first NOs come down, three rows of them; px from one to the next; ms: so long one sees where; px a ms
const HV_PACE = 0.046, HV_STRIDE = 0.061, HV_LOOP = 4.5, HV_NEAR = 62;                                                      // px a ms: he walks, and further off he makes haste; px: a drawing of it; so close he strikes
const HV_FANS = { staff_up: [104, 80, 20, 0.34], back_up: [104, 80, 20, 0.3], no_up: [196, 29, 0, 0.32], no_more: [196, 29, 0, 0.32] }, HV_RAM = 74, HV_SHOUTS = [2, 3];          // his staff, there and back, and his NO: px, degrees to either side, a step he makes into it, and for so much of its time it turns with Lio; and with its butt he strikes the ground; so many times he says it on end
const HV_BACK = 260, HV_OUT = 90, HV_AFTER = 320, HV_FIRST = [1320, 1180], HV_SECOND = [840, 750], HV_ONE = 18, HV_FALL = 38, HV_MEET = 24, HV_ROUND = 5, HV_MORE = [10, 13], HV_BESIDE = 92, HV_VOLLEYS = [2, 3], HV_HEEL = [1300, 1100];          // ms: whoever hurls leans back, it is out, he looks after it; so long the first is in the air, and the second; px: so near to each other, and they are one; a NO comes down so wide; so high over the ground they meet; so many more round him, and with those all over the land; px: from one of these to the next; so often, one after another; ms: and meanwhile, two by two, at his heels
const HV_BURST = 62, HV_SHINES = 43, HV_COMES = 260, HV_LASTS = 6175, HV_GOES = 520, HV_GROWS = 520, HV_WANES = 620;           // an ON: px over the ground as it comes, and then; ms. And noon
const HV_QUAKE = 74, HV_STONE = 26, HV_FLIES = 860, HV_STONES = [7, 9];                                                     // px: so far the ground breaks up where one of them comes up, or down; and where a stone of it comes down; ms: it flies; so many of them
const HV_DIGS = [4, 5], HV_CAVE = 0.42, HV_MOUND = 0.126, HV_IN = [19, 12], HV_CHARGES = [4, 5], HV_FAST = 0.278, HV_HORNS = 34, HV_HITS = 62, HV_FLYING = 5, HV_POOL = [256, 142], HV_POOL_R = 43;                      // (the first time, and from then on)
const HV_REEDS = [[-104, 162], [-46, 238], [14, 142], [60, 276], [150, 190], [204, 268], [262, 156], [324, 230]], HV_SURGES = [3, 4], HV_STILL_STAND = 6, HV_TIDE = 0.15, HV_RISES = 855, HV_DEEP = 56, HV_LEE = 14, HV_LONG = [84, 106], HV_ROWS = 13, HV_BETWEEN = 20;                   // so many times it comes from both sides; so many clumps; px a ms; ms: a wave draws itself up; px: from its crest back; so far to either side of its middle a clump shelters, and so far behind it (then the two rows of it close again); rows of it, 16 px each; and so far to either side of where they meet one can stand
const HV_ENDS = [120, 284], HV_CLOSE = 56, HV_LEAP = 74, HV_LINE = 24, HV_FIRE = { below: 174, above: 230 }, HV_CLOSER = 24, HV_PACKS = [2, 3], HV_DRAWN = 580, HV_WOLF = 0.27, HV_WARNS = 860, HV_STRIP = 16;       // of the land; px: whoever is as close to his line as this tempts him; that is where he draws it, and each time so much closer; so often he howls; ms: till it burns; and so long one sees where the wolves will run, and where the wall comes down; px: so far up and down they run
const HV_STANDS = { N: 4, O: 4, E: 2 }, HV_BROAD = 108, HV_WALLS = [2, 3], HV_WALL = 0.047, HV_NEXT = 212, HV_LETTER = 90, HV_ALONE = 700;    // so many blows a letter takes (that E is loose); px from one to the next: five of them reach from edge to edge; so many walls, one after another; px a ms; as soon as one is that far the next one comes down; ms from letter to letter
const HV_COMPANY = 48, HV_YOUNG = [120, 126], HV_BEFORE = [120, 156], HV_STAMPS = 2160, HV_OLD = [0.044, 0.062], HV_X = [82, 158], HV_LETTERS = [[-146, 1], [-70, 0], [6, 1], [82, 0], [158, 1], [234, 0], [310, 1], [386, 0]], HV_SLAB = { warns: 1180, drops: 170, lies: 620, goes: 240, a: 38, b: 23.56, s: 19 };          // there he stands who said nothing, and there he who says it now; the middle of the great N on the road, and of the O; all of them, from edge to edge; and how wide, how deep they are, and their strokes
const HV_ENDS_SO = [250, 1150, 1750, 2700, 3900, 5700, 6500, 8700];                                                          // ms, at the end: the last NO; YES; its letters turn round; he gets up; lanterns; goodbye; the dome opens; it is over

const hvOf = () => cb.veto ??= { on: false, who: 0, turn: 0, pairs: 0, id: '', said: false, open: 0, walked: 0, still: false, from: [0, 0], goal: [0, 0], way: [0, 1], seats: [], lamps: [], figures: [], arrives: [], marks: [], mark: null, turns: null, told: {}, hit: 0,
  flood: 0, noon: { x: 120, y: 200, from: -1e9 }, pool: false, dome: null, friend: null, answered: null, times: 0, again: 0, volleys: 0, heckles: 0, trail: 0, shaft: null, mound: null, cave: null, inside: null, waves: 0, surges: 0, surge: null, border: null, side: 1, near: 0, howls: 0, broken: false, called: false, then: 0, walls: [], fallen: 0, ordered: 0, old: null, slabs: [], stamped: 0, stamps: null, nothing: null, sees: null, bot: {} };
const hvIt = () => cb.enemies.find(o => o.boss && BOSSES[o.boss].veto);
const hvAct = e => e?.act?.kind === 'veto' ? e.act : null;
const hvMove = id => gbAbility(BOSSES[hvIt().boss], id);
const hvAll = kind => cb.objs.filter(o => o.veto === kind && o.until > cb.g);
const hvHalf = () => hvOf().who >= HV_CHIEF ? 1 : 0;
const hvFor = st => HV_OWN[st][hvHalf()];                                                                                   // ms: so long that takes him now
const hvOften = list => list[Math.min(list.length, hvOf().again) - 1] ?? list[0];                                           // the first time he says his own word, and from then on
const hvFirst = what => { const T = hvOf().told, first = !T[what]; T[what] = true; return first; };
const hvNamed = (act, who = hvOf().who) => who === HV_KING ? act : `${HV_SIX[who]}_${act}`;
const hvSorted = anims => { const whose = a => HV_SIX.findIndex(n => a.startsWith(n + '_')); return Object.fromEntries(Object.entries(anims).sort(([a], [b]) => whose(a) - whose(b))); };          // six in one: figure by figure (characters.js)
const hvLeast = (e, who = hvOf().who) => Math.round(e.max * (5 - who) / 6);                                                  // so much is left when he has been moved
const hvOnRoad = (x, y, edge = 12) => avKept([HV_LAND[0] + edge, 110, HV_LAND[1] - edge, 296], x, y);
const hvIn = (x, y, edge = 8) => x >= HV_LAND[0] + edge && x <= HV_LAND[1] - edge && y >= HV_END + 8 && y <= 300;
const hvUp = e => !!e && !e.dead && !e.scripted && !e.outside && !e.away && hvOf().who !== HV_ELF && hvAct(e)?.st !== 'comes';                                     // he has the floor, and stands on it
const hvDay = () => { const ms = cb.g - hvOf().noon.from; return ms < HV_NOON_MS ? bdHeld(ms / HV_GROWS, 0, 1) : Math.max(0, 1 - (ms - HV_NOON_MS) / HV_WANES); };          // so much of noon is there
const hvSheets = () => [...Object.values(HV_PIC), TW_PIC.dust, LD_PIC.word, SHADOWS['gloom-wolf'].sheet, ...HV_ANSWERS.map(a => nhWho(a[0]).sheet)];                    // what has to be here before they begin (cbBoss)
const hvMark = m => { hvOf().marks.push(m); return m; }, hvStrip = (box, filled) => avMark(box, (x, y) => avIn(box, x, y), filled), hvSpot = (x, y, r, more = {}) => Object.assign(avMark([x - r, Math.max(HV_END, y - r * HV_FLAT), x + r, y + r * HV_FLAT], (px, py) => lcFar(x, y, px, py) <= r, (px, py, k) => lcFar(x, y, px, py) >= r * (1 - k)), { x, y }, more);          // (on the ground: not up the step)
const hvSees = e => { e.aim = bkSees(e, cb.hero.x, cb.hero.y); };
const hvHeSays = (e, holds = 800, dy = -94) => ldSays(e.x, e.y + dy, HV_WORDS[hvOf().who], holds);
function hvFan(x, y, r, deg, half) {                   // before him, over the ground as it lies here. (At his very feet nobody is safe)
  const [ux, uy] = uv(deg), least = Math.cos(half * Math.PI / 180), xs = [x - 9, x + 9], ys = [y - 6, y + 6]; for (let i = -8; i <= 8; i++) { const [cx, cy] = uv(deg + half * i / 8); xs.push(x + cx * r); ys.push(y + cy * r * HV_FLAT); }
  return avMark([Math.min(...xs) - 1, Math.min(...ys) - 1, Math.max(...xs) + 1, Math.max(...ys) + 1], (px, py) => { const dx = px - x, dy = (py - y) / HV_FLAT, d = Math.sqrt(dx * dx + dy * dy); return d <= r && (d <= 9 || dx * ux + dy * uy >= least * d); }, (px, py, k) => lcFar(x, y, px, py) <= r * k);
}

// ---- blows
function hvHarms(move, inside, x, y) {                 // x, y: where from
  const K = hvOf(), e = hvIt(), h = cb.hero; if (cb.g < K.hit || K.inside || h.held || ssAloft(h) || !e || e.dead || e.scripted) return false;
  const got = ssHarms(move, { palm: 'NO, to his face', staff: 'His staff', ram: 'His staff', giant: 'NO' }[move] ?? hvMove(HV_FROM[move] ?? 'no').name, HV_HARM[move], inside, x, y, e, HV_BLOWS); if (got) K.hit = cb.g + (got === 'hurt' ? 600 : 160); return got;
}
function hvHurt(e, h, notes) {                         // a blow on him (cbHit)
  if (!cb.veto || !BOSSES[e.boss]?.veto) return; if (hvAct(e)?.st === 'dazed') { h.dmg = Math.max(1, Math.round(h.dmg * HV_OPEN)); notes.push('MOVED: +35%'); }
}
function hvHad(e) {                                    // and after it (or after anything else that takes HP from him). Each of them has a sixth of it, and the last of that stays with him till he has said his word
  const K = hvOf(); if (e.scripted) return; if (K.who === HV_ELF) { e.hp = Math.max(1, e.hp); return; } const least = hvLeast(e); e.hp = Math.max(e.hp, least + (K.said ? 0 : 1)); if (e.hp <= least) hvSinks(e);
}
function hvLoses(e, part) { const much = Math.min(Math.round(e.max * part), e.hp - hvLeast(e) - (hvOf().said ? 0 : 1)); if (much > 0) e.hp -= much; if (much > e.max / 300) cb.nums.push({ v: much, x: e.x, y: e.y - 70, g0: cb.g, el: 'gold', big: true }); if (e.hp <= hvLeast(e)) hvSinks(e); }
function hvMoved(e, part, ms = 0) {                    // light has got to him
  if (!hvUp(e)) return; const K = hvOf(), st = hvAct(e)?.st; if (K.id !== 'own' && ['staff_up', 'no_up'].includes(st) || st === 'stalk' && K.id !== 'hurl') K.turn--; if (K.id === 'own') K.said = true;                                    // (that blow he still owes him)
  hvOff(); K.open = cb.g + (ms || HV_DAZE[hvHalf()]); hvSparks(e.x, e.y, 40, K.who, 12, 34); vgShakes(4, 240); hvInto(e, 'dazed'); hvLoses(e, part);
}
function hvAtNoon(e, x, y, part) {                     // N-O-O-N. For as long as it lasts there is no darkness on this land
  hvOf().noon = { x, y, from: cb.g }; vgShakes(6, 340); for (const kind of ['tide', 'surge', 'pack', 'heckle']) for (const o of hvAll(kind)) o.callsOff(); hvMoved(e, part, HV_NOON_MS);
}

// ---- of stone, of light
function hvLetter(ctx, ch, lean, light, x, y) { blit(ctx, HV_PIC.word, ('NOE'.indexOf(ch) * 3 + lean) * 26, light ? 28 : 0, 26, 28, Math.round(x - 13), Math.round(y - 12)); }                // its middle is there; it leans to the left (0), stands (1), leans to the right (2)
function hvChips(x, y, high, many, far = 26, wide = 8) { for (let i = 0; i < many; i++) new HvChip(x, y, high, 360 * (i + Math.random()) / many, far * (0.5 + Math.random() * 0.65), wide); }
class HvChip {                                         // a bit of a word. It flies, hops once, and lies there
  constructor(x, y, high, deg, far, wide) { const [ux, uy] = bkToward(deg); Object.assign(this, { veto: 'chip', over: true, x: x + (Math.random() * 2 - 1) * wide, y, out: [ux * far, uy * far], top: high, kind: Math.floor(Math.random() * 4), long: 330 + Math.random() * 190, born: cb.g }); bdAdd(this); this.until = cb.g + this.long + 1300; }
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
function hvOnce(name, w, h, ax, ay, n, ms, x, y, more = {}) {          // a row of drawings, one after another, on the ground. (first: with that one it begins; late: ms)
  const { first = 0, late = 0, ground = true } = more, g0 = cb.g + late; x = Math.round(x); y = Math.round(y); if (y < HV_END + 2 || y > CB.H + 26) return; bdAdd({ veto: 'once', ground, y, ...ground ? {} : { sortY: () => y }, until: g0 + n * ms, draw: ctx => { if (cb.g >= g0) blit(ctx, HV_PIC[name], (first + Math.min(n - 1, Math.floor((cb.g - g0) / ms))) * w, 0, w, h, x - ax, y - ay); } });
}
const hvCrash = (x, y, late = 0) => hvOnce('crash', 76, 62, 38, 40, 10, 66, x, y, { late }), hvCracks = (x, y) => hvOnce('crash', 76, 62, 38, 40, 4, 190, x, y, { first: 6 });                    // a stone of it has come down there; and there he has gone through under it
function hvQuake(x, y, stones = 0) {                   // the ground breaks up, stone by stone, and some of them fly out and come down
  vgShakes(6, 340); hvOnce('quake', 188, 138, 94, 88, 10, 74, x, y); for (let i = 0; i < 5; i++) { const [ux, uy] = bkToward(72 * i + 20); twDust(x + ux * 58, y + uy * 58, 30 * i); } if (stones) new HvStones(x, y, stones);
}
class HvStones {                                       // each of them has its red ring, and breaks up the ground where it comes down
  constructor(x, y, many, near = 104, far = 158) {
    const spots = [], turn = Math.random() * 360; for (let i = 0; i < many; i++) for (let t = 0; t < 12; t++) { const [ux, uy] = bkToward(turn + 360 * (i + Math.random() * 0.6) / many), r = near + Math.random() * (far - near), p = [x + ux * r, y + uy * r].map(Math.round); if (hvIn(...p) && spots.every(q => lcFar(...p, ...q) > 58)) { spots.push(p); break; } }
    Object.assign(this, { veto: 'stones', over: true, from: [x, y], spots, high: spots.map(() => 62 + Math.random() * 34), reds: hvMark(new NhReds(spots, HV_STONE)), born: cb.g }); bdAdd(this);
  }
  callsOff() { this.reds.off = true; this.until = cb.g; for (const [x, y] of this.spots) hvChips(x, y, 30, 1, 10); }
  update() {
    const k = bdHeld((cb.g - this.born) / HV_FLIES, 0, 1), R = this.reds, h = cb.hero; R.fill = k; if (k < 1) return; R.landed = cb.g; this.until = cb.g; vgShakes(3, 180); for (const [x, y] of this.spots) hvCrash(x, y);
    const p = this.spots.find(q => lcFar(...q, h.x, h.y) <= HV_STONE) ?? this.spots[0]; if (p) hvHarms('stone', (x, y) => R.holds(Math.round(x), Math.round(y)), ...p);
  }
  draw(ctx) { const ms = cb.g - this.born, k = bdHeld(ms / HV_FLIES, 0, 1); this.spots.forEach(([x, y], i) => blit(ctx, HV_PIC.rock, (i % 3 * 4 + Math.floor(ms / 66 + i) % 4) * 22, 0, 22, 22, Math.round(this.from[0] + (x - this.from[0]) * k) - 11, Math.round(this.from[1] + (y - this.from[1]) * k - this.high[i] * 4 * k * (1 - k)) - 11)); }
}
function hvSprouts(x, y, late = 0) {                   // a NO of stone shoots up out of the ground, and crumbles
  const g0 = cb.g + late; x = Math.round(x); y = Math.round(y); if (!hvIn(x, y, -8)) return; cbAt(g0 + 300, () => cb.veto?.on && hvChips(x, y, 9, 2, 16));
  bdAdd({ veto: 'sprout', x, y, until: g0 + 300, draw: ctx => { const ms = cb.g - g0; if (ms < 0) return; const n = ms < 34 ? 11 : ms < 68 ? 19 : 23, up = ms < 68 || ms > 130 ? 0 : 3; for (const i of [0, 1]) blit(ctx, HV_PIC.word, (i * 3 + i * 2) * 26, 0, 26, n, x + (i ? 7 : -7) - 13, y - n - up); } });
}

// ---- those who sit, and what they hurl
function hvDraws(ctx, act, view, f, x, y) { const B = BOSSES[hvIt().boss], c = B.cell, [row, , , sheet] = B.anims[act]; blit(ctx, sheet || B.sheet, f * c, (row + view) * c, c, c, Math.round(x) - B.ax, Math.round(y) - B.ay); }
class HvFigure {                                       // one of the six while somebody else has the floor: he stands there, turns round to us, and goes to his chair
  constructor(who, x) { Object.assign(this, { veto: 'figure', who, x, y: HV_ROW_Y, view: 6, turns: null, goes: null }); bdAdd(this); }
  sortY() { return this.y; }
  update(step) {
    const t = cb.g; if (this.goes === null) { if (this.turns !== null && t >= this.turns) this.view = [6, 7, 0, 1, 2][Math.min(4, Math.floor((t - this.turns) / HV_STEP))]; return; }
    const [sx, sy] = HV_SEATS[this.who], dx = sx - this.x, dy = sy + 7 - this.y, d = Math.hypot(dx, dy); if (d < 2) { hvOf().seats[this.who].sits(); this.until = t; return; }
    const px = Math.min(d, 0.105 * step); this.x += dx / d * px; this.y += dy / d * px; this.view = glDir(Math.atan2(dy, dx) * 180 / Math.PI);
  }
  draw(ctx) { const walks = this.goes !== null; groundShadow(ctx, Math.round(this.x), Math.round(this.y), 14, 4); hvDraws(ctx, hvNamed(walks ? 'walk' : 'idle', this.who), this.view, walks ? Math.floor(cb.g / 75) % 8 : Math.floor(cb.g / 167) % 6, this.x, this.y); }
}
class HvSeat {                                         // a chair. Empty, or he sits on it, dark, or in his own colours; and hurls a word from it
  constructor(who) { const [x, y] = HV_SEATS[who]; Object.assign(this, { veto: 'seat', who, x, y, does: 'empty', lit: false, since: 0 }); bdAdd(this); }
  sortY() { return this.y; }
  sits(lit = false) { this.does = 'sits'; this.lit = lit; this.since = cb.g; twDust(this.x + (this.x > 120 ? -10 : 10), this.y + 2); }
  hurls() { if (this.does !== 'empty') { this.does = 'hurls'; this.since = cb.g; } }
  mouth() { return [this.x + (this.x > 120 ? -16 : 16), this.y - 2]; }                                                      // over that place it sets off
  update() { if (this.does === 'hurls' && cb.g - this.since > HV_BACK + HV_OUT + HV_AFTER) this.does = 'sits'; }
  draw(ctx) { const ms = cb.g - this.since, i = this.does === 'empty' ? 0 : (this.does === 'sits' ? 1 + (Math.floor(cb.g / 1000) + this.who) % 2 : ms < HV_BACK ? 3 : ms < HV_BACK + HV_OUT ? 4 : 5) + (this.lit ? 5 : 0); blit(ctx, HV_PIC.seat, i * 72, this.who * 104, 72, 104, this.x - 30, this.y - 96); }
}
class HvLamp {                                         // beside his chair, and its light on the ground before it
  constructor(who) { const [x, y] = HV_LAMPS[who]; Object.assign(this, { veto: 'lamp', who, x, y, lit: null }); bdAdd(this); }
  sortY() { return this.y; }
  kindles() { this.lit = cb.g; hvSparks(this.x, this.y, 20, this.who, 7); }
  floor(ctx) { if (this.lit !== null && hvDay() < 0.4) blit(ctx, HV_PIC.glow, 0, this.who * 38, 60, 38, this.x - 30, HV_END - 3); }                                                    // (at noon nobody sees a lamp)
  draw(ctx) { blit(ctx, HV_PIC.lamp, (this.lit === null ? 0 : 1 + (Math.floor(cb.g / 130) + this.who) % 3) * 16, this.who * 30, 16, 30, this.x - 8, this.y - 27); }
}
class HvWord {                                         // two letters that somebody hurls, of stone (NO) or of light (ON): from there to here, so high over the ground
  constructor(text, from, to, long, more = {}) { Object.assign(this, { veto: 'word', text, light: text === 'ON', from, to, long, born: cb.g, high0: 48, high1: 9, arc: 24, bits: 7, x: from[0], y: from[1], high: 48, once: null }, more); bdAdd(this); }
  sortY() { return this.y; }
  update() { const k = bdHeld((cb.g - this.born) / this.long, 0, 1); [this.x, this.y] = [0, 1].map(i => Math.round(this.from[i] + (this.to[i] - this.from[i]) * k)); this.high = this.high0 + (this.high1 - this.high0) * k + this.arc * 4 * k * (1 - k); if (k >= 1 && this.once !== null) this.breaks(this.once); }          // (once: alone, and there it breaks)
  breaks(out = 26) { if (this.until <= cb.g) return; this.until = cb.g; if (this.light) hvSparks(this.x, this.y, this.high, 4, 6); else { hvChips(this.x, this.y, this.high, this.bits, out); if (this.bits > 3) twDust(this.x, this.y); } }          // of stone it is in pieces, of light it goes out
  draw(ctx) { if (cb.g < this.born) return; const t = Math.floor(cb.g / HV_STEP); if (!this.light) groundShadow(ctx, this.x, this.y, 13, 3); for (let i = 0; i < 2; i++) hvLetter(ctx, this.text[i], [0, 1, 2, 1][(t + i) % 4], this.light, this.x + (i - 0.5) * 13, this.y - this.high - (i + t) % 2); }
}
class HvPair {                                         // one on the left and one on the right hurl a word at him, each where he stands as it leaves, and all who say no hurl more of them round him. They come down all at once. But if he hasn't moved, those two run into each other over his head, and there it is gold. (One alone, in the light, throws him a lamp)
  constructor(seats, rest) { Object.assign(this, { veto: 'pair', ground: true, seats, from: rest, words: [], round: [], at: null, reds: null, gold: null, long: HV_FIRST[hvHalf()], born: cb.g, one: false, second: false, landed: false }); bdAdd(this); seats[0].hurls(); for (const s of rest) if (s !== seats[1]) s.hurls?.(); }
  leaves(i) { return HV_BACK + (i ? this.long - HV_SECOND[hvHalf()] : 0); }                                                // ms: then his is out
  callsOff() { if (this.landed) return; this.landed = true; for (const w of [...this.words, ...this.round]) w?.breaks(14); for (const m of [this.reds, this.gold]) if (m) m.off = true; this.until = cb.g; }
  update() {
    const ms = cb.g - this.born; if (this.landed) return; if (this.seats[1] && !this.second && ms >= this.leaves(1) - HV_BACK) { this.second = true; this.seats[1].hurls(); }
    this.seats.forEach((_, i) => { if (ms >= this.leaves(i) && !this.words[i]) this.out(i, HV_BACK + this.long - ms); }); const k = bdHeld((ms - HV_BACK) / this.long, 0, 1); for (const m of [this.reds, this.gold]) if (m) m.fill = k; if (k >= 1) { this.landed = true; this.until = cb.g + 180; this.lands(); }
  }
  red(p) { if (this.reds) this.reds.has([...this.reds.at, p]); else this.reds = hvMark(new NhReds([p], HV_FALL)); }
  out(i, long) {
    const s = this.seats[i], p = hvOnRoad(cb.hero.x, cb.hero.y).map(Math.round), A = this.at; this.words[i] = new HvWord(s.lit ? 'ON' : 'NO', s.mouth(), p, long);
    if (i && Math.hypot(p[0] - A[0], p[1] - A[1]) <= HV_ONE) {                                                              // beside each other: N-O N-O
      this.one = true; const [x, y] = [0, 1].map(n => Math.round((A[n] + p[n]) / 2)), left = this.seats[0].x < 120 ? 0 : 1; this.words.forEach((w, n) => { w.to = [x + (n === left ? -13 : 13), y]; w.high1 = HV_MEET; }); this.reds?.without(A); if (this.gold) this.gold.off = true; this.gold = hvMark(hvSpot(x, y, HV_BURST, { red: HV_GOLD })); return;
    }
    if (s.lit) this.gold = hvMark(hvSpot(...p, HV_BURST, { red: HV_GOLD })); else this.red(p); if (!i) { this.at = p; this.others(long); }
  }
  others(long) {                                       // round him, wherever he may run to, and all over the land; and there is a way between any two of them
    if (!this.from.length) return; const [x, y] = this.at, turn = Math.random() * 72, all = [this.at], puts = p => { const i = this.round.length, s = this.from[i % this.from.length]; all.push(p); this.round.push(new HvWord('NO', s.mouth ? s.mouth() : [s.x, s.y], p, long, { high0: s.mouth ? 48 : 62, arc: 18 + 8 * (i % 5), bits: 3 })); };
    for (let i = 0; i < HV_ROUND; i++) { const [ux, uy] = bkToward(turn + 72 * i), r = 90 + Math.random() * 12, p = [x + ux * r, y + uy * r].map(Math.round); if (hvIn(...p)) puts(p); }
    for (let t = 0; t < 160 && this.round.length < HV_MORE[hvHalf()]; t++) { const p = [HV_LAND[0] + 16 + Math.random() * (HV_LAND[1] - HV_LAND[0] - 32), HV_END + 24 + Math.random() * 164].map(Math.round); if (all.every(q => lcFar(...p, ...q) >= HV_BESIDE)) puts(p); } all.shift(); if (this.reds) this.reds.has([...this.reds.at, ...all]); else this.reds = hvMark(new NhReds(all, HV_FALL));
  }
  lands() {
    const e = hvIt(), R = this.reds, h = cb.hero; for (const w of this.round) w.breaks(); vgShakes(this.round.length ? 4 : 2, 200); if (R) { R.landed = cb.g; const p = R.at.find(q => lcFar(...q, h.x, h.y) <= HV_FALL) ?? R.at[0]; if (p) hvHarms('no', (x, y) => R.holds(Math.round(x), Math.round(y)), ...p); }
    if (!this.one) { for (const w of this.words) { if (w.light) { hvShines(this.gold.x, this.gold.y); w.until = cb.g; } else w.breaks(); } if (this.gold) this.gold.landed = cb.g; return; }
    const M = this.gold, { x, y } = M; M.landed = cb.g; for (const w of this.words) w.until = cb.g;
    if (this.words[0].light !== this.words[1].light) { hvAtNoon(e, x, y, HV_NOON); hvStand('NOON', x, y, HV_MEET); if (hvFirst('noon')) cbLog('A NO and an ON: it is NOON over the road'); return; }
    for (const d of [-1.5, 1.5]) hvChips(x + d * 13, y, HV_MEET, 5, 20); hvShines(x, y); if (hvFirst('on')) cbLog('NO and NO: there is an ON in the middle. Whoever has the floor and steps into its light is moved by it');                                         // the first and the last of them fall
  }
}
class HvHeckle {                                       // while one of them does what he has said, the others go on: a NO at Lio's heels, and another one beside him
  constructor(s, beside = null) { Object.assign(this, { veto: 'heckle', ground: true, from: s, beside, p: null, word: null, mark: null, born: cb.g }); bdAdd(this); s.hurls(); }
  callsOff() { this.word?.breaks(14); if (this.mark) this.mark.off = true; this.until = cb.g; }
  update() {
    const ms = cb.g - this.born, long = HV_SECOND[hvHalf()]; if (ms < HV_BACK) return; if (!this.word) { const [x, y] = bdAhead(cb.hero, 140), [ux, uy] = this.beside === null ? [0, 0] : bkToward(this.beside); this.p = hvOnRoad(x + ux * 84, y + uy * 84).map(Math.round); this.word = new HvWord('NO', this.from.mouth(), this.p, long, { bits: 5 }); this.mark = hvMark(hvSpot(...this.p, HV_FALL)); }
    const k = bdHeld((ms - HV_BACK) / long, 0, 1), M = this.mark; M.fill = k; if (k < 1) return; M.landed = cb.g; this.until = cb.g; this.word.breaks(); vgShakes(2, 130); hvHarms('no', (x, y) => M.holds(Math.round(x), Math.round(y)), ...this.p);
  }
}
const hvShines = (x, y) => { for (const l of hvAll('light')) if (lcFar(l.x, l.y, x, y) < HV_SHINES) l.until = cb.g; return new HvLight(x, y); };                         // (two of them in one place are one)
class HvLight {                                        // an ON that stands there, and a circle of light round it. Whoever is of the dark and steps into it is moved by it; then it is used up
  constructor(x, y) { Object.assign(this, { veto: 'light', x: Math.round(x), y: Math.round(y), born: cb.g, used: null }); bdAdd(this); hvSparks(x, y, 20, 4, 9); }
  sortY() { return this.y; }
  holds(x, y) { return this.used === null && lcFar(this.x, this.y, x, y) <= (cb.g - this.born < HV_COMES ? HV_BURST : HV_SHINES); }
  goes() { if (this.used === null) { this.used = cb.g; hvSparks(this.x, this.y, 24, 4, 10); } }
  update() { if (this.used === null) { if (cb.g - this.born > HV_LASTS) this.goes(); } else if (cb.g - this.used > HV_GOES) this.until = cb.g; }
  seen() { const ms = cb.g - this.born, since = cb.g - this.used; return this.used === null ? ms < HV_LASTS - 900 || Math.floor(ms / 90) % 2 === 0 : since < HV_GOES - 160 || Math.floor(since / 40) % 2 === 0; }
  floor(ctx) { const ms = cb.g - this.born, since = cb.g - this.used; if (this.seen() && (this.used === null || since < 270 || ms < HV_COMES)) blit(ctx, HV_PIC.light, (ms < HV_COMES ? Math.min(3, Math.floor(ms / 66)) : this.used === null ? 4 + Math.floor(ms / 300) % 2 : Math.min(3, 1 + Math.floor(since / 90))) * 128, 0, 128, 84, this.x - 64, this.y - 42); }
  draw(ctx) { if (!this.seen()) return; const ms = cb.g - this.born, up = 24 - Math.min(8, ms / 40) + Math.round(1.4 * Math.sin(ms * 0.004)) + (this.used === null ? 0 : (cb.g - this.used) / 16); for (let i = 0; i < 2; i++) hvLetter(ctx, 'ON'[i], 1, true, this.x + (i - 0.5) * 13, this.y - up); }
}
const hvSitting = (left, lit) => hvOf().seats.filter(s => s.does !== 'empty' && s.lit === lit && s.who !== HV_ELF && s.x < 120 === left), hvSayNo = () => hvOf().seats.filter(s => s.does !== 'empty' && !s.lit && s.who !== HV_ELF), hvOneOf = list => list[Math.floor(Math.random() * list.length)];
function hvHurl() {
  const K = hvOf(), e = hvIt(), two = [], those = hvSayNo(); K.pairs++; const left = hvSitting(true, false); if (!left.length) { const lit = hvSitting(K.pairs % 2 === 0, true); if (lit.length) two.push(hvOneOf(lit)); }                              // nobody says no any more, only the king himself: they throw Lio a lamp
  else { const no = hvSitting(false, false), on = hvSitting(false, true), right = !no.length || K.pairs % 2 === 0 && on.length ? on : no; if (!right.length) return; two.push(hvOneOf(left), hvOneOf(right)); if (K.pairs % 4 > 1) two.reverse(); }
  if (!two.length) return; new HvPair(two, those.length ? those : [e]); if (K.pairs === 2 && (K.who === 0 || K.who === 2) && !ldAll('words').length) ldSays(HV_SEATS[HV_ELF][0] - 14, HV_SEATS[HV_ELF][1] - 74, HV_WORDS[HV_ELF], 700);                       // (he only sits there)
}
function hvHeckles(late = 1) { const K = hvOf(), those = hvSayNo(); if (cb.g < K.heckles || !those.length || hvAll('rows').length) return; K.heckles = cb.g + HV_HEEL[hvHalf()] * late; const one = hvOneOf(those), rest = those.filter(s => s !== one); new HvHeckle(one); if (rest.length) new HvHeckle(hvOneOf(rest), Math.random() * 360); }

// ---- his own words: what they are made of
class HvShaft {                                        // where he has broken through. It stays open; and as long as he is below there is light in it, and a ladder: that is, one can go in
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
const hvFoam = (x, y) => { const g0 = cb.g; bdAdd({ veto: 'foam', x, y, until: g0 + 375, draw: ctx => blit(ctx, HV_PIC.foam, Math.floor((cb.g - g0) / 75) * 32, 0, 32, 30, x - 16, y - 24) }); };
class HvTide {                                         // a wave, from one edge of the land or from the other. It breaks where it meets a clump of reeds, and right behind that the water is still; further on it closes again
  constructor(way, late) {
    const [x0, x1] = HV_LAND; Object.assign(this, { veto: 'tide', ground: true, way, x: way > 0 ? x0 - 10 : x1 + 10, y: 200, born: cb.g + late, runs: Array(HV_ROWS).fill(true), shut: Array(HV_ROWS).fill(-Infinity), met: [], mark: null }); bdAdd(this);
  }
  holds(x, y) { const i = Math.floor((y - HV_END) / 16), back = (this.x - x) * this.way; return i >= 0 && i < HV_ROWS && this.runs[i] && back >= -6 && back <= HV_DEEP && x * this.way >= this.shut[i]; }
  callsOff() { if (this.mark) this.mark.off = true; this.until = cb.g; }
  update(step) {
    const ms = cb.g - this.born, h = cb.hero, [x0, x1] = HV_LAND; if (ms < 0) return; this.mark ??= hvMark(hvStrip(this.way > 0 ? [x0, HV_END, x0 + 40, 303] : [x1 - 40, HV_END, x1, 303], (x, y, k) => y <= HV_END + 200 * k)); this.mark.fill = bdHeld(ms / HV_RISES, 0, 1); if (ms < HV_RISES) return; this.mark.landed ??= cb.g; this.x += HV_TIDE * this.way * step;
    for (const r of hvAll('reed')) if (!this.met.includes(r) && r.ebbs === null && (this.x - r.x) * this.way >= -4) { this.met.push(r); if (r.cut) continue; r.bent = cb.g + 380; hvFoam(r.x - 8 * this.way, r.y + 2); this.runs.forEach((_, i) => { const off = Math.abs(HV_END + 16 * i + 8 - r.y); if (off < HV_LEE + 1) { this.runs[i] = false; this.shut[i] = r.x * this.way + HV_LONG[off < 8 ? 1 : 0]; } }); }
    this.runs.forEach((runs, i) => { if (runs || this.x * this.way < this.shut[i]) return; this.runs[i] = true; hvFoam(this.shut[i] * this.way, HV_END + 16 * i + 14); });
    hvHarms('wave', (x, y) => this.holds(x, y), h.x - this.way * 8, h.y); if (this.way > 0 ? this.x > x1 + 90 : this.x < x0 - 90) this.until = cb.g;
  }
  floor(ctx) {
    const ms = cb.g - this.born; if (ms < 0) return; const up = bdHeld(ms / HV_RISES, 0, 1), f = Math.floor(ms / HV_STEP) % 4, row = this.way > 0 ? 0 : 1, left = Math.round(this.x) - (row ? 25 : 70) - Math.round((1 - up) * 18) * this.way;             // it draws itself up at the edge
    this.runs.forEach((runs, i) => { if (!runs) return; const y = HV_END + 16 * i, off = Math.round(bdHeld(this.shut[i] - (row ? -left - 96 : left), 0, 95)), on = row ? 0 : off; blit(ctx, HV_PIC.wave, f * 96 + on, row * 48 + i * 16 % 48, 96 - off, 16, left + on, y); if (i && !this.runs[i - 1]) blit(ctx, HV_PIC.crest, f * 96, row * 16, 96, 16, left, y - 16); if (i < HV_ROWS - 1 && !this.runs[i + 1]) blit(ctx, HV_PIC.crest, (4 + f) * 96, row * 16, 96, 16, left, y + 16); });
  }
}
class HvSurge {                                        // the sea, from both sides. There they run into each other, and nothing is left of them; and if somebody has stood his ground there, there is an ON
  constructor(meet) {
    const [x0, x1] = HV_LAND, a = (meet - x0) / HV_TIDE, b = (x1 - meet) / HV_TIDE, long = Math.max(a, b); Object.assign(this, { veto: 'surge', ground: true, meet, born: cb.g, comes: cb.g + HV_RISES + long, two: [new HvTide(1, long - a), new HvTide(-1, long - b)], gold: hvMark(hvStrip([meet - HV_BETWEEN, HV_END, meet + HV_BETWEEN, 303], (x, _, k) => Math.abs(x - meet) >= HV_BETWEEN * (1 - k))) }); this.gold.red = HV_GOLD; bdAdd(this);
  }
  callsOff() { this.gold.off = true; for (const w of this.two) w.callsOff(); this.until = cb.g; }
  update() {
    const [a, b] = this.two, h = cb.hero; this.gold.fill = bdHeld((cb.g - this.born) / (this.comes - this.born), 0, 1); if (b.x - a.x > 2 * HV_BETWEEN + 14) return; this.gold.landed = cb.g; this.until = a.until = b.until = cb.g; vgShakes(5, 280);
    for (let i = 0; i < HV_ROWS; i++) if (a.runs[i] || b.runs[i]) { const y = HV_END + 16 * i + 12; hvFoam(this.meet - 18 + i % 2 * 9, y); hvFoam(this.meet + 12 + i % 2 * 9, y); } if (Math.abs(h.x - this.meet) <= HV_BETWEEN && !h.held) { hvShines(this.meet, h.y); if (hvFirst('sea')) cbLog('Two waves, and nothing is left of them; and in the middle there is an ON'); }
  }
}
class HvBorder {                                       // a line from edge to edge that nobody may cross. It burns; and whoever crosses it all the same has broken the treaty
  constructor(y) {
    const [x0, x1] = HV_LAND; Object.assign(this, { veto: 'border', ground: true, x: 120, y, born: cb.g, went: null, broken: false, mark: hvMark(hvStrip([x0, y - HV_LINE, x1, y + HV_LINE], (x, _, k) => Math.abs(x - 120) <= 272 * k)) }); bdAdd(this);
    for (const [i, dy] of [-17, -5, 7, 19].entries()) bdAdd({ veto: 'flames', of: this, y: y + dy, draw: ctx => this.flames(ctx, y + dy, i * 7 % 18, i), update() { if (this.of.until <= cb.g) this.until = cb.g; } }); for (const x of [-116, 4, 236, 356]) bdAdd({ veto: 'post', of: this, x, y: y + 8, draw: ctx => blit(ctx, HV_PIC.post, this.broken ? 18 : 0, 0, 18, 42, x - 9, y + 8 - 39), update() { if (this.of.until <= cb.g) this.until = cb.g; } });
  }
  burns() { return this.went === null && cb.g - this.born >= HV_DRAWN; }
  holds(x, y) { return Math.abs(y - this.y) <= HV_LINE; }
  goes(broken = false) { if (this.went !== null) return; this.went = cb.g; if (this.mark.landed === null) this.mark.off = true; if (broken) { this.broken = true; for (const x of [4, 236]) twDust(x, this.y + 8); } }
  update() { const ms = cb.g - this.born; this.mark.fill = bdHeld(ms / HV_DRAWN, 0, 1); if (ms >= HV_DRAWN) this.mark.landed ??= cb.g; if (this.went !== null && cb.g - this.went > (this.broken ? 960 : 300)) this.until = cb.g; }
  flames(ctx, y, shift, row) {                         // a row of them, from the middle to the edges
    const ms = cb.g - this.born, [x0, x1] = HV_LAND; for (let x = x0 + 2 + shift, i = 0; x < x1 + 6; x += 18, i++) { const n = Math.round(32 * (this.went === null ? bdHeld((ms - 40 - Math.abs(x - 120) * 1.5) / 140, 0, 1) : 1 - bdHeld((cb.g - this.went) / 260, 0, 1))); if (n > 4) blit(ctx, HV_PIC.border, (Math.floor(cb.g / 95) + i * 3 + row) % 4 * 18, 0, 18, n, x - 9, y + 4 - n); }
  }
}
class HvPack {                                         // some of his wolves, close together. They run right across the land along their mark, and bite
  constructor(y, way, late) { const [x0, x1] = HV_LAND; Object.assign(this, { veto: 'pack', x: way > 0 ? x0 - 20 : x1 + 20, y: Math.round(y), way, born: cb.g + late, mark: null, bitten: false }); bdAdd(this); for (const [back, dy] of [[0, -7], [22, 8], [50, -3], [74, 9]]) bdAdd({ veto: 'wolf', of: this, y: this.y + dy, update() { if (this.of.until <= cb.g) this.until = cb.g; }, draw: ctx => this.wolf(ctx, this.x - back * way, this.y + dy, back) }); }
  sortY() { return this.y - 12; }
  holds(x, y) { const back = (this.x - x) * this.way; return back >= -18 && back <= 92 && Math.abs(y - this.y) <= HV_STRIP; }
  callsOff() { if (this.mark) this.mark.off = true; this.until = cb.g; }
  update(step) {
    const ms = cb.g - this.born, h = cb.hero, [x0, x1] = HV_LAND; if (ms < 0) return; this.mark ??= hvMark(hvStrip([x0, this.y - HV_STRIP, x1, this.y + HV_STRIP], (x, _, k) => (this.way > 0 ? x - x0 : x1 - x) <= (x1 - x0) * k)); this.mark.fill = bdHeld(ms / HV_WARNS, 0, 1); if (ms < HV_WARNS) return;
    this.mark.landed ??= cb.g; this.x += HV_WOLF * this.way * step; if (!this.bitten && hvHarms('wolf', (x, y) => this.holds(x, y), h.x - this.way * 10, this.y) === 'hurt') this.bitten = true; if (this.way > 0 ? this.x > x1 + 110 : this.x < x0 - 110) this.until = cb.g;
  }
  draw() {}
  wolf(ctx, x, y, shift) { const ms = cb.g - this.born; if (ms < 0) return; const S = SHADOWS['gloom-wolf'], c = S.cell, [row, n, d] = S.anims.run; groundShadow(ctx, Math.round(x), y, 13, 3); blit(ctx, S.sheet, (ms >= HV_WARNS ? Math.floor((ms + shift * 5) / d) % n : 0) * c, (row + (this.way > 0 ? 0 : 4)) * c, c, c, Math.round(x) - S.anchor[0], y - S.anchor[1]); }
}
class HvBlock {                                        // a letter of it, as broad as a house. It breaks, blow by blow
  constructor(wall, ch, x, i) { Object.assign(this, { veto: 'block', wall, ch, x, y: wall.y, i, left: HV_STANDS[ch], golden: false, gone: null, down: false, flash: 0, cutAt: -1e9 }); bdAdd(this); }
  sortY() { return this.gone !== null ? this.y - 20 : this.down ? this.y : this.y + 40; }
  stands() { return this.down && this.left > 0 && !this.golden; }
  near(x) { return this.stands() ? { x: bdHeld(x, this.x - 48, this.x + 48), y: this.y } : { x: -999, y: -999 }; }
  aims() { return this.stands(); }
  halts() { return this.stands(); }                    // (nothing gets through it)
  struck() {
    const h = cb.hero, far = o => { const q = o.near(h.x); return Math.hypot(q.x - h.x, q.y - h.y); }; if (!this.stands() || cb.g - this.cutAt < 90 || cbMelee() && hvAll('block').some(o => o.stands() && far(o) < far(this) - 0.5)) return;                                          // (a sword strikes one letter, the nearest)
    this.cutAt = cb.g; this.left -= cbStance() === 'heavy' ? 2 : 1; this.flash = cb.g + 66; vgShakes(1, 100); hvChips(bdHeld(h.x, this.x - 44, this.x + 44), this.y, 26, 3, 18); if (this.left <= 0) { this.falls(); this.wall.lost(this); }
  }
  falls() { this.left = 0; this.gone = cb.g; for (const d of [-40, -14, 14, 40]) { hvChips(this.x + d, this.y, 34, 4, 28); twDust(this.x + d, this.y); } }
  update() { if (this.gone !== null && cb.g - this.gone > 1300) this.until = cb.g; }
  draw(ctx) {
    const up = this.wall.high(this.i); if (up === null && this.gone === null) return; const since = cb.g - this.gone; if (this.gone !== null && since >= 900 && Math.floor(cb.g / 60) % 2) return;
    const i = this.golden ? 4 : this.left <= 0 ? 3 : this.left <= 1 ? 2 : this.left < HV_STANDS[this.ch] || this.ch === 'E' ? 1 : 0, row = 'NOE'.indexOf(this.ch), y = Math.round(this.y) - 80 - (up ?? 0); if (cb.g < this.flash) bwLit(ctx, HV_PIC.wall, i, row, 132, 86, this.x - 66, y); else blit(ctx, HV_PIC.wall, i * 132, row * 86, 132, 86, this.x - 66, y);
  }
}
class HvWall {                                         // NO ONE, from edge to edge, and it comes down the land. Every letter of it can be broken, and there is a gap; but whoever strikes off only the last one has changed what it says
  constructor(e, y) { const [x0, x1] = HV_LAND; Object.assign(this, { veto: 'wall', ground: true, e, x: 120, y, born: cb.g, down: false, noon: null, over: false, grinds: 0, mark: hvMark(hvStrip([x0, y - 20, x1, y + 14], (x, _, k) => x <= x0 + (x1 - x0) * k)) }); bdAdd(this); this.blocks = [...'NOONE'].map((ch, i) => new HvBlock(this, ch, x0 + HV_BROAD * (i + 0.5), i)); }
  whole() { return this.blocks.filter(b => b.left > 0); }
  high(i) { const ms = cb.g - this.born - HV_WARNS - HV_LETTER * i; return this.blocks[i].down ? 0 : ms < -170 ? null : Math.round(230 * (1 - bdHeld((ms + 170) / 170, 0, 1))); }          // over its place, as it comes down
  lost(b) { if (b.ch !== 'E' || this.whole().length !== 4) return; this.noon = cb.g; for (const o of this.whole()) o.golden = true; hvAtNoon(this.e, 120, this.y, HV_LAST_LETTER); cbLog('NO ONE without its last letter: N-O-O-N'); }
  callsOff() { if (this.noon !== null || this.over) return; this.over = true; if (this.mark.landed === null) this.mark.off = true; for (const b of this.whole()) if (b.down) b.falls(); else b.until = cb.g; this.until = cb.g; }                                                      // (it stands there a moment longer, all of light)
  update(step) {
    const ms = cb.g - this.born, h = cb.hero, on = ms - HV_WARNS; this.mark.fill = bdHeld(ms / HV_WARNS, 0, 1); if (on < 0) return; this.mark.landed ??= cb.g;
    for (const b of this.blocks) if (!b.down && on >= HV_LETTER * b.i) { b.down = true; vgShakes(5, 200); for (const d of [-44, -16, 16, 44]) twDust(b.x + d, b.y + 2); hvHarms('wall', (x, y) => Math.abs(x - b.x) <= HV_BROAD / 2 && y >= this.y - 20 && y <= this.y + 14, h.x, this.y - 8); }
    this.down = this.blocks[4].down; if (!this.down) return; if (this.noon !== null) { if (cb.g - this.noon > 1100) { for (const b of this.whole()) { for (const d of [-36, 0, 36]) hvSparks(b.x + d, b.y, 30, 4, 5); b.until = cb.g; } this.over = true; this.until = cb.g; } return; } if (on < HV_LETTER * 4 + 240) return;
    this.y += HV_WALL * step; for (const b of this.whole()) b.y = Math.round(this.y); const at = (x, y) => Math.abs(y - this.y) < 12 && this.whole().some(b => Math.abs(x - b.x) <= HV_BROAD / 2 - 1); hvHarms('wall', at, h.x, this.y - 8);
    if (cb.g - this.grinds > 200) { this.grinds = cb.g; for (const b of this.whole()) if (Math.random() < 0.6) twDust(b.x + Math.random() * 90 - 45, b.y + 3); } if (this.y > 306 || !this.whole().length) this.callsOff();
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
const hvRound = (x, S) => (S.letters ?? HV_LETTERS).filter(l => l[1]).map(l => l[0]).sort((p, q) => Math.abs(p - x) - Math.abs(q - x))[0];                                          // the O that is nearest to him: its middle
class HvSlab {                                         // NO, NO, NO, from edge to edge. It shows where it will lie. (letters: at the end only those on the road)
  constructor(y, more = {}) { Object.assign(this, { veto: 'slab', over: true, x: 120, y: Math.round(y), born: cb.g, landed: false, stays: false, turns: null, letters: HV_LETTERS }, more); bdAdd(this); }
  holds(x, y) { return this.letters.some(([mid, i]) => hvOnIt(i, x - mid, y - this.y)); }
  there() { return cb.g - this.born < HV_SLAB.warns + 220; }                                                                // one has to look out for it still
  callsOff() { this.until = cb.g; }
  update() {
    const ms = cb.g - this.born, S = HV_SLAB, h = cb.hero; if (ms < S.warns) return; if (!this.landed) { this.landed = true; for (const [x] of this.letters) [[-34, -16], [30, 18]].forEach(([dx, dy]) => twDust(x + dx, this.y + dy)); vgShakes(6, 300); hvHarms('giant', (x, y) => this.holds(Math.round(x), Math.round(y)), h.x, h.y - 6); } if (ms > S.warns + S.lies + S.goes && !this.stays) this.until = cb.g;
  }
  shows(ctx, i, f, x, dy = 0) { blit(ctx, HV_PIC.giant, f * 88, i * 66, 88, 66, Math.round(x) - 44, Math.round(this.y + dy) - 28); }
  floor(ctx) {                                         // where it will lie, and as it lies there
    const ms = cb.g - this.born, S = HV_SLAB, on = ms - S.warns, t = this.turns === null ? -1 : cb.g - this.turns; if (t >= 0) { if (t >= 900) for (const i of [0, 1]) this.shows(ctx, i, 9, HV_X[1 - i]); return; }
    const f = on < -S.drops ? Math.min(3, Math.floor(ms * 4 / S.warns)) : on < 0 ? null : on < 60 ? 4 : on < S.lies || this.stays ? 5 : Math.min(8, 6 + Math.floor((on - S.lies) / 80)); if (f !== null) for (const [x, i] of this.letters) this.shows(ctx, i, f, x);
  }
  draw(ctx) {                                          // as it comes down; and as its letters get up, go round each other, and lie down again, of light: NO, ON
    const down = HV_SLAB.warns - (cb.g - this.born), t = this.turns === null ? -1 : cb.g - this.turns; if (down > 0 && down < HV_SLAB.drops) for (const [x, i] of this.letters) this.shows(ctx, i, 5, x, -Math.round(150 * down / HV_SLAB.drops));
    if (t >= 0 && t < 900) { const k = t / 900, q = k * k * (3 - 2 * k); for (const i of [1, 0]) this.shows(ctx, i, t < 260 ? 5 : 9, HV_X[i] + (HV_X[1 - i] - HV_X[i]) * q, -Math.round(Math.sin(q * Math.PI) * (i ? 18 : 44))); }
  }
}

// ---- how it goes on
function hvStart(e, A) {
  const K = hvOf(), a = e.act = { kind: 'veto', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true }; if (!K.on) { hvBegins(e, a); return; } if (K.who === HV_ELF) { hvEnter(e, a, 'still'); return; }
  if (K.id === 'own') { K.said = true; if (e.hp <= hvLeast(e) + 1) { e.hp = hvLeast(e); hvSinks(e); return; } }                       // that was it
  const turns = HV_TURNS[K.who]; if (e.hp <= hvLeast(e) + 1) K.turn = turns.indexOf('own'); K.id = turns[K.turn++ % turns.length]; hvTurn(e, a);                                                                    // (there is nothing left of him but that)
}
function hvEnter(e, a, st) { const below = HV_BELOW.includes(st); if (HV_FANS[st] || st === 'ram_up' || st === 'crouch') hvOf().mark = null; a.st = st; a.g0 = cb.g; a.did = false; e.since = cb.g; e.gbLift = 0; e.away = below || st === 'gone'; e.outside = e.away || HV_APART.includes(st) || hvOf().who === HV_ELF; }
function hvInto(e, st) { const a = hvAct(e) ?? (e.act = { kind: 'veto', A: hvMove('no'), g0: cb.g, hit: Infinity, x: e.x, y: e.y, struck: true }); a.end = Infinity; a.rest = undefined; hvEnter(e, a, st); }                  // whatever he was about to do
function hvRests(e, a, ms = BOSSES[e.boss].rest[hvHalf()]) { hvOf().mark = null; e.gbLift = 0; e.outside = e.away = false; e.since = cb.g; a.end = cb.g; a.rest = ms; }
function hvBegins(e, a) {                              // a road into the dark, the land on both sides of it, and six chairs at the end of it
  const K = hvOf(), [x0, x1] = HV_LAND; K.on = true; [e.x, e.y] = [HV_ROW[0], HV_ROW_Y]; e.aim = 270; e.view = e.want = 6; PILLARS.length = 0; PILLARS.push(Object.assign([x0 - 20, HV_END, x1 - x0 + 40, 130], { hall: true })); a.A = { id: 'begins', name: 'The Hollow Vanguard' };
  K.seats = HV_SIX.map((_, i) => new HvSeat(i)); K.lamps = HV_SIX.map((_, i) => new HvLamp(i)); K.figures = [1, 2, 3, 4, 5].map(i => new HvFigure(i, HV_ROW[i])); bdAdd({ veto: 'air', ground: true, update: step => hvLives(e, step) }); hvEnter(e, a, 'waits');
}
function hvLives(e, step) {                            // whatever he does
  const K = hvOf(), t = cb.g; K.marks = K.marks.filter(m => !m.off && (m.landed === null || t - m.landed < 60)); for (const q of K.arrives.filter(q => t >= q[0])) { K.arrives.splice(K.arrives.indexOf(q), 1); K.seats[q[1]].sits(true); K.lamps[q[1]].kindles(); }         // he sits down, and there is light beside him
  const st = hvAct(e)?.st; if (st !== 'tide' && K.flood > 0) K.flood = Math.max(0, K.flood - step / 950); if (e.dead || e.scripted) return; if (K.who === HV_ELF) { hvGoesWithHim(e); return; } hvHad(e);                                                                                         // the water goes back
  if (st !== 'dazed' && hvUp(e)) for (const l of hvAll('light')) if (l.holds(e.x, e.y)) { l.goes(); hvMoved(e, HV_ON); if (hvFirst('moved')) cbLog('That moves him. Now a blow does more'); break; }
}
function hvOff() {                                     // whatever is on its way comes to nothing
  const K = hvOf(); K.mark = null; K.volleys = 0; for (const kind of ['rows', 'pair', 'heckle', 'tide', 'surge', 'pack', 'wall', 'stones', 'cave']) for (const o of hvAll(kind)) o.callsOff(); for (const kind of ['shaft', 'reed', 'border']) for (const o of hvAll(kind)) o.goes(); if (K.mound) K.mound.until = cb.g; K.mound = null; K.walls = []; K.pool = false; hvComesOut();
}
function hvTurn(e, a) {
  const K = hvOf(), h = cb.hero; K.mark = null; K.times = K.howls = 0; K.heckles = cb.g + 700; if (K.id !== 'own') { a.A = hvMove('no'); K.still = false; hvEnter(e, a, 'stalk'); if (K.id === 'hurl') { K.volleys = HV_VOLLEYS[hvHalf()] - 1; hvHurl(); } return; } a.A = hvMove(HV_IDS[K.who]); K.again++;
  if (hvFirst('own' + K.who)) cbLog(['Tunnels: he comes up under Lio, and stones fly. As long as he is below, there is a ladder in his shafts', "Dwarves: he runs at Lio, again and again. There is light before the dwarf's chair", 'Marsh: the sea comes from both sides. Where two waves meet, nothing is left of them; and behind a clump of reeds the water is still', 'Treaty: a line that nobody may cross, and each time he draws it closer. Whoever stays close to it tempts him', 'We need no one. That has one letter too many'][K.who]);
  if (K.who === 0) { hvHeSays(e); hvEnter(e, a, 'dig'); } else if (K.who === 1) { hvHeSays(e); K.pool = true; hvEnter(e, a, 'horns'); } else if (K.who === HV_CHIEF) { hvHeSays(e); K.side = h.y < 200 ? -1 : 1; hvGoes(e, a, [bdHeld(h.x, HV_ROOM[0] + 20, HV_ROOM[2] - 20), HV_ENDS[h.y < 200 ? 1 : 0]], 'hops'); } else { hvGoes(e, a, [bdHeld(e.x, 60, 180), HV_TOP], 'goes_up'); hvHurl(); }
}
function hvGoes(e, a, to, st) { const K = hvOf(); K.from = [e.x, e.y]; K.goal = to; hvEnter(e, a, st); if (Math.hypot(to[0] - e.x, to[1] - e.y) > 4) e.aim = bkSees(e, ...to); }
function hvWalks(e, [gx, gy], px) { const K = hvOf(), d = Math.hypot(gx - e.x, gy - e.y), k = Math.min(1, px / (d || 1)); e.x += (gx - e.x) * k; e.y += (gy - e.y) * k; K.walked += px; return Math.max(0, d - px); }                                                                          // toward there; how far it is still
function hvStalks(e, a, over, step) {
  const K = hvOf(), h = cb.hero, far = lcFar(e.x, e.y, h.x, h.y); K.still = far < 26 || K.still && far < 34; hvSees(e); if (!K.still) hvWalks(e, avKept(HV_ROOM, h.x, h.y), (far > 76 ? HV_STRIDE : HV_PACE) * step);
  if (K.id === 'hurl') { if (hvAll('pair').length) return; if (K.volleys > 0) { K.volleys--; hvHurl(); } else hvRests(e, a, 160); return; }                                                            // (they are shouting: he only comes closer)
  hvHeckles(); if (K.id === 'staff' && far <= HV_NEAR) hvEnter(e, a, 'staff_up'); else if (K.id === 'no' && far <= 118 || over) hvEnter(e, a, 'no_up');
}
function hvAims(e, a, k) {                             // a red fan that goes round with him, and then it stays
  const K = hvOf(), h = cb.hero, [r, wide, on, till] = HV_FANS[a.st]; if (k < till || !K.mark) {
    K.way = lcFar(e.x, e.y, h.x, h.y) > 2 ? nhToHim(e) : [0, 1]; hvSees(e); const deg = Math.atan2(K.way[1], K.way[0]) * 180 / Math.PI;
    if (!K.mark || Math.abs(angDiff(deg, K.mark.deg)) > 4) { const [x, y] = avKept(HV_ROOM, e.x + K.way[0] * on, e.y + K.way[1] * HV_FLAT * on).map(Math.round); K.mark = Object.assign(hvFan(x, y, r, deg, wide), { deg, x, y }); }
  } K.mark.fill = k;
}
function hvStrikes(e, a, ms, move) {
  if (a.did || ms < HV_STEP) return; a.did = true; const M = hvOf().mark, wide = HV_FANS.staff_up[1]; M.landed = cb.g; vgShakes(4, 200); hvHarms(move, (x, y) => M.holds(Math.round(x), Math.round(y)), e.x, e.y);
  if (move === 'staff') { for (const [r, n] of [[40, 3], [69, 5], [96, 7]]) for (let i = 0; i < n; i++) { const q = (i + 0.5) / n, [ux, uy] = bkToward(M.deg + wide * (2 * q - 1) * 0.95); hvSprouts(M.x + ux * r, M.y + uy * r, 110 * (a.st === 'back' ? 1 - q : q)); } return; }                                                              // wherever his staff goes by, it says NO
  for (const [r, n] of [[24, 1], [62, 2], [100, 3], [138, 4], [172, 5]]) for (let i = 0; i < n; i++) { const [ux, uy] = bkToward(M.deg + (n > 1 ? HV_FANS.no_up[1] * 0.84 * (2 * i / (n - 1) - 1) : 0)), to = [M.x + ux * (r + 24), M.y + uy * (r + 24)]; if (hvIn(...to, -6)) new HvWord('NO', [M.x + ux * r, M.y + uy * r], to, 190 + r * 0.4, { high0: 32, high1: 10, arc: 0, once: 14, bits: 2 }); }                    // it is said to his face
}
function hvRams(e, a, ms, k) {                         // and with its butt he strikes the ground
  const K = hvOf(); if (a.st === 'ram_up') { K.mark ??= hvSpot(Math.round(e.x), Math.round(e.y), HV_RAM); K.mark.fill = k; return; } if (a.did) return; a.did = true; const M = K.mark; M.landed = cb.g; hvQuake(M.x, M.y); hvHarms('ram', (x, y) => M.holds(Math.round(x), Math.round(y)), e.x, e.y);
}

// ---- how it begins
function hvWaits(e, a, ms, over) {
  const K = hvOf(), h = cb.hero; if (ms >= 300 && hvFirst('look')) ldSays(h.x, h.y - 58, 'LOOK BEHIND YOU, KID.', 700, true); if (ms >= 1700 && hvFirst('lot')) ldSays(h.x, h.y - 58, "...THAT'S A LOT OF PEOPLE.", 700, true);
  if (ms >= 3150) {                                    // one after the other they turn round, all but one
    if (hvFirst('no')) { ldSays(120, 26, 'WE SAID NO...', 700); for (const f of K.figures) if (f.who !== HV_ELF) f.turns = cb.g + [330, 0, 90, 250, 170][f.who]; K.turns = cb.g + 420; cbLog('"We said no… we said no… we said no…" One of them says nothing, and before him there is a gap'); new HvRows(HV_GAP, HV_TIMES); } if (cb.g >= K.turns) e.aim = 90;
  }
  if (over) { for (const f of K.figures) f.goes ??= cb.g; hvRests(e, a, 237); }
}
class HvRows {                                         // WE SAID NO: from edge to edge, row after row of it, down the land; and there is one gap in it, before him who says nothing, or wherever somebody has just got up and gone
  constructor(gap, many) { Object.assign(this, { veto: 'rows', ground: true, gap, many, born: cb.g, out: 0, words: [], bands: [[HV_LAND[0], gap[0]], [gap[1], HV_LAND[1]]] }); this.marks = this.bands.map(([x0, x1]) => hvMark(hvStrip([x0, HV_ROW_Y, x1, 303], (x, y, k) => y <= HV_ROW_Y + 180 * k))); bdAdd(this); }
  goesBy() { return cb.g - this.born > HV_LANES + HV_EVERY * (this.many - 1) + 760; }                                      // (there is little left of the land for the last of them)
  callsOff() { for (const m of this.marks) if (m.landed === null) m.off = true; for (const w of this.words) w.breaks(14); this.until = cb.g; }
  update() {
    const ms = cb.g - this.born, h = cb.hero; for (const m of this.marks) m.fill = bdHeld(ms / HV_LANES, 0, 1); if (ms < HV_LANES) return; for (const m of this.marks) m.landed ??= cb.g;
    for (let i = 0; i < this.many; i++) {
      const on = ms - HV_LANES - HV_EVERY * i, line = 130 + on * HV_FALLS; if (on < 0) break; if (this.out === i) { this.out++; vgShakes(4, 220); for (const [x0, x1] of this.bands) { const n = Math.max(1, Math.round((x1 - x0) / HV_EACH) - i % 2); for (let k = 0; k < n; k++) { const x = x0 + (k + 0.5) * (x1 - x0) / n; this.words.push(new HvWord('NO', [x, 130], [x, 298], 168 / HV_FALLS, { high0: 40, arc: 0, once: 26, bits: 2 })); } } }
      if (line < 306) hvHarms('no', (x, y) => Math.abs(y - line) < 10 && !(x > this.gap[0] && x < this.gap[1]), h.x, h.y - 6);
    } if (ms > HV_LANES + HV_EVERY * this.many + 1200) this.until = cb.g;
  }
}
function hvAllSayNo() {                                // somebody has got up and gone to the light: and those who are left say it all together
  const h = cb.hero, d = (Math.random() < 0.5 ? -1 : 1) * (36 + Math.random() * 44), x = Math.round(h.x + d < HV_LAND[0] + 40 || h.x + d > HV_LAND[1] - 40 ? h.x - d : h.x + d); ldSays(120, 26, 'WE SAID NO...', 600); new HvRows([x - 26, x + 26], Math.min(3, hvSayNo().length + 1));
}

// ---- how one of them goes, and the next one comes
function hvSinks(e) {                                  // on his knees
  const K = hvOf(); if (['kneel', 'kneels', 'rises', 'gone'].includes(hvAct(e)?.st)) return; hvOff(); for (const l of hvAll('light')) l.goes(); hvWell(e); [e.x, e.y] = avKept(HV_ROOM, e.x, e.y).map(Math.round); K.answered = null; hvInto(e, 'kneel');
}
const hvWell = e => { e.venom = e.burn = e.chill = e.static = e.rend = e.dazzleUntil = 0; e.marked = false; e.frozenUntil = e.stunUntil = e.pinnedUntil = e.statueUntil = 0; };                   // whatever Lio has laid on him is gone with him
function hvIsAnswered(e) {
  const K = hvOf(), side = e.x < 120 ? 1 : -1, there = hvOnRoad(e.x + 27 * side, e.y + 9, 16); hvHeSays(e, 700, -70); K.friend = new HvFriend(HV_ANSWERS[K.who][0], there[0] + 14 * side, 324, there, 0.29, { faces: side > 0 ? 'left' : 'right' });
}
function hvKneels(e, a, ms) {
  const K = hvOf(); if (K.answered === null) { if (ms >= 420 && (K.friend.there || ms > 1200)) { K.answered = cb.g; ldSays(e.x, e.y - 70, HV_ANSWERS[K.who][1], 1000, true); cbLog(`${HV_ANSWERS[K.who][0]}: "${['Shared.', 'Right here.', "It's back.", 'Kept, this time.', 'Everyone does.'][K.who]}"`); } }          // (where he has said his)
  else if (cb.g - K.answered >= 440) { hvSparks(e.x, e.y, 34, K.who, 14, 36); hvEnter(e, a, 'rises'); }
}
function hvGoesHome(e, a) {                            // in his own colours; and then he is nothing but light. And off she goes, back to the others
  const K = hvOf(), [x, y] = HV_SEATS[K.who]; hvSparks(e.x, e.y, 40, K.who, 16, 30); hvFlight([e.x, e.y], [x, y + 10], K.who); K.arrives.push([cb.g + 820, K.who]); K.friend?.goes(); hvEnter(e, a, 'gone');
}
function hvTakesTheFloor(e, a, who) {
  const K = hvOf(), s = K.seats[who], left = s.x < 120; Object.assign(K, { who, said: false, id: '', turn: 0, pairs: 0, walked: 0, again: 0 }); s.does = 'empty'; twDust(s.x, s.y); if (who === HV_ELF) { hvSaysNothing(e, a); return; }
  [e.x, e.y] = [s.x, HV_ROOM[1] - 4]; e.aim = left ? 0 : 180; ssTurned(e); K.goal = [s.x + (120 - s.x) * 0.24, 138]; hvEnter(e, a, 'comes'); hvAllSayNo();
}

// ---- Tunnels
class HvCave {                                         // his tunnel: wherever he has been the ground is red, and it falls in, from there to here, before he comes up
  constructor() { Object.assign(this, { veto: 'cave', ground: true, spots: [], last: null, reds: null, born: cb.g, falls: null, fell: 0 }); bdAdd(this); }
  goes(x, y) { const h = cb.hero, p = [Math.round(x), Math.round(y)]; if (this.last && lcFar(...p, ...this.last) < 24) return; this.last = p; if (lcFar(...p, h.x, h.y) < 46 || hvAll('shaft').some(s => s.shuts === null && lcFar(...p, s.x, s.y) < 44)) return; this.spots.push(p); if (this.reds) this.reds.has(this.spots); else this.reds = hvMark(new NhReds(this.spots, HV_STONE)); }          // (not where one climbs down to him, and not where Lio stands)
  callsOff() { if (this.reds && this.reds.landed === null) this.reds.off = true; this.until = cb.g; }
  update() {
    const R = this.reds, h = cb.hero; if (!R) { if (this.falls !== null) this.until = cb.g; return; } if (R.landed === null) { R.fill = this.falls === null ? Math.min(0.7, (cb.g - this.born) / 1200) : 0.7 + 0.3 * bdHeld(1 - (this.falls - cb.g) / 300, 0, 1); if (this.falls === null || cb.g < this.falls) return; R.landed = cb.g; vgShakes(4, 260); hvHarms('stone', (x, y) => R.holds(Math.round(x), Math.round(y)), h.x, h.y - 6); }
    for (; this.fell < this.spots.length && cb.g >= this.falls + 26 * this.fell; this.fell++) hvCrash(...this.spots[this.fell]); if (this.fell >= this.spots.length) this.until = cb.g;
  }
}
const hvLit = on => { for (const s of hvAll('shaft')) s.lit = on && s.shuts === null; };
function hvTunnels(e, a, ms, k, over, step) {
  const K = hvOf(), h = cb.hero, m = K.mound, next = st => hvEnter(e, a, st); if (a.st !== 'meets') hvHeckles();
  switch (a.st) {
    case 'dig': if (!a.did && ms >= 160) { a.did = true; if (!K.times) K.shaft = new HvShaft(e.x, e.y); } if (over) { if (!K.times) K.shaft.goes(); K.times++; K.mound = new HvMound(e.x, e.y); K.cave = new HvCave(); next('under'); } break;                                              // (that one he pulls shut behind him)
    case 'under': {
      hvLit(ms > 200); if (hvGoesIn(e, a)) return; const dx = h.x - m.x, dy = h.y - m.y, d = Math.hypot(dx, dy); if (d > 4) { const px = Math.min(d, HV_MOUND * step); m.x += dx / d * px; m.y += dy / d * px; } K.cave.goes(m.x, m.y); if (Math.floor(ms / 105) !== Math.floor((ms - step) / 105)) { twDust(m.x, m.y + 2); hvChips(m.x, m.y, 4, 1, 22); hvCracks(m.x, m.y); }          // the ground is broken wherever he has been
      if (ms > 380 && d < 8 || over) { [m.x, m.y] = hvOnRoad(m.x, m.y, 18).map(Math.round); K.mark = hvSpot(m.x, m.y, HV_QUAKE); K.cave.falls = cb.g + HV_CAVE * hvFor('knocks'); next('knocks'); } break;
    }
    case 'knocks': hvLit(true); if (hvGoesIn(e, a)) return; m.x = K.mark.x + (Math.floor(ms / 60) % 2 ? -1 : 1); K.mark.fill = k; if (over) { hvLit(false); [e.x, e.y] = [K.mark.x, K.mark.y]; m.until = cb.g; K.mound = null; hvSees(e); ssTurned(e); next('out'); } break;
    case 'out': if (!a.did) { a.did = true; const M = K.mark; M.landed = cb.g; K.shaft = new HvShaft(e.x, e.y - 2); hvQuake(e.x, e.y, hvOften(HV_STONES)); hvHarms('tunnel', (x, y) => M.holds(Math.round(x), Math.round(y)), e.x, e.y); } if (over) { K.mark = null; next('looks'); } break;
    case 'looks': hvSees(e); if (over) { if (K.times >= hvOften(HV_DIGS)) { for (const s of hvAll('shaft')) s.goes(); hvRests(e, a); } else next('dig'); } break;
    case 'meets': {                                    // one hears them, down there
      const s = K.shaft; if (ms < 300 && Math.floor(ms / 100) !== Math.floor((ms - step) / 100)) { twDust(s.x + Math.random() * 40 - 20, s.y + Math.random() * 16 - 6); vgShakes(2, 100); } if (!over) break; const side = s.x < 120 ? 1 : -1;
      e.away = e.outside = false; [e.x, e.y] = hvOnRoad(s.x + 30 * side, s.y + 2, 18).map(Math.round); e.aim = side > 0 ? 180 : 0; ssTurned(e); hvComesOut(); [h.x, h.y] = hvOnRoad(s.x - 16 * side, s.y + 8, 14); h.y = Math.min(h.y, 292); h.aim = side > 0 ? 0 : 180; h.face = dirOf8(h.aim);
      hvChips(s.x, s.y, 6, 9, 34); ldSays(h.x, h.y - 58, 'ROOM FOR TWO.', 900, true); cbLog('They meet in the middle'); hvMoved(e, HV_OWN_WORD); break;
    }
  }
}
function hvGoesIn(e, a) {                              // there is light in it, and a ladder
  const K = hvOf(), h = cb.hero, s = !h.held && !ssAloft(h) && hvAll('shaft').find(o => o.lit && o.holds(h.x, h.y)); if (!s) return false; K.shaft = s; K.inside = { x: s.x, y: s.y - 2 }; for (const o of [...hvAll('heckle'), ...hvAll('cave')]) o.callsOff();
  Object.assign(h, { held: { by: K.inside, until: Infinity }, hidden: { from: 0, to: Infinity }, seq: null, slide: null, knock: null, toss: null, ride: null }); cb.charging = cb.down = null; cb.queued = false; cb.combo = 0; h.busyUntil = cb.g; K.mark = null; if (K.mound) K.mound.until = cb.g; K.mound = null; hvLit(false); hvEnter(e, a, 'meets'); return true;
}
function hvComesOut() { const K = hvOf(), h = cb.hero; if (!K.inside) return; K.inside = null; h.held = h.hidden = h.knock = h.toss = null; h.inv = Math.max(h.inv, cb.g + 700); cb.stepFrom = null; }

// ---- Dwarves
function hvThrough(x, y, ux, uy) {                     // from there on that way (in the picture), as far as the land goes
  const [x0, y0, x1, y1] = HV_ROOM; let far = 1e9; for (const [u, lo, hi] of [[ux, x0 - x, x1 - x], [uy, y0 - y, y1 - y]]) if (Math.abs(u) > 0.001) far = Math.min(far, Math.max(0, (u > 0 ? hi : lo) / u)); return [x + ux * far, y + uy * far];
}
function hvWay(x, y, gx, gy) {                         // red: from there to there, and where he ends the ground breaks up all round
  const L = avLane(x, y, gx, gy, HV_HORNS), r = HV_HITS, dx = gx - x, dy = (gy - y) / HV_FLAT, far = Math.hypot(dx, dy) || 1, on = (px, py) => ((px - x) * dx + (py - y) / HV_FLAT * dy) / far;
  return avMark([Math.min(x, gx) - r, Math.max(HV_END, Math.min(y, gy) - r * HV_FLAT), Math.max(x, gx) + r, Math.max(y, gy) + r * HV_FLAT], (px, py) => L.holds(px, py) || lcFar(gx, gy, px, py) <= r, (px, py, k) => on(px, py) <= far * k * 1.02 && (L.holds(px, py) || k > 0.7) || k >= 1);
}
function hvRun(x, y, hx, hy) {                         // through Lio, to the edge of the land. With the edge right behind Lio he runs along it; and if that is the short way, then back across the land
  const [ux, uy] = Math.hypot(hx - x, hy - y) < 3 ? [0, 1] : bdUnit(hx - x, hy - y), side = ux < 0 ? -1 : 1, down = uy < 0 ? -1 : 1, ways = [[ux, uy], ...Math.abs(ux) > Math.abs(uy) ? [[0, down], [0, -down], [-side, 0]] : [[side, 0], [-side, 0], [0, -down]]].map(w => hvThrough(x, y, ...w));
  return ways.find(w => Math.hypot(w[0] - x, w[1] - y) >= 70) ?? ways[0];
}
function hvDwarves(e, a, ms, k, over) {
  const K = hvOf(), h = cb.hero, next = st => hvEnter(e, a, st), [sx] = HV_SEATS[0];
  switch (a.st) {
    case 'horns': case 'again':
      K.pool = K.times > 0 || Math.floor(ms / 110) % 2 === 0 || k > 0.6; if (!a.did) { a.did = true; K.mark = null; if (!K.times) ldSays(sx, 26, 'OVER HERE!', 900, true); }
      if (k < 0.32 || !K.mark) {                       // it follows him, and then it doesn't
        const to = hvRun(e.x, e.y, h.x, h.y); hvSees(e); K.from = [e.x, e.y];
        if (!K.mark || Math.hypot(to[0] - K.goal[0], to[1] - K.goal[1]) > 5) { K.goal = to; K.mark = hvWay(e.x, e.y, ...to); }
      } K.mark.fill = k; if (over) { K.mark.landed = cb.g; K.times++; K.trail = 0; next('charge'); } break;
    case 'charge': {
      const [fx, fy] = K.from, [gx, gy] = K.goal, far = Math.hypot(gx - fx, gy - fy), on = Math.min(far, HV_FAST * ms), q = far > 0.5 ? on / far : 0, [ux, uy] = bdUnit(gx - fx, (gy - fy) / HV_FLAT); [e.x, e.y] = [Math.round(fx + (gx - fx) * q), Math.round(fy + (gy - fy) * q)];
      for (; K.trail + 24 <= on; K.trail += 24) { const s = (K.trail + 24) / far, side = Math.round(K.trail / 24) % 2 ? 15 : -15; hvCrash(fx + (gx - fx) * s - uy * side, fy + (gy - fy) * s + ux * side * HV_FLAT); }                                                                                                                  // to both sides of him it is torn up
      const at = (x, y) => { const dx = x - e.x, dy = (y - e.y) / HV_FLAT; return Math.abs(dx * ux + dy * uy - 4) <= 18 && Math.abs(dx * uy - dy * ux) <= HV_HORNS; }; if (!a.did && hvHarms('horns', at, e.x - ux * 6, e.y - uy * HV_FLAT * 6) === 'hurt') a.did = true;
      if (K.seats[0].lit && lcFar(e.x, e.y, ...HV_POOL) <= HV_POOL_R && lcFar(fx, fy, ...HV_POOL) > HV_POOL_R) { hvStand('ON', e.x, e.y, 90); ldSays(sx, 26, "THAT WASN'T SO HARD.", 1100, true); cbLog('Dwarves? There sits one, in the light'); hvMoved(e, HV_OWN_WORD); return; }                                              // (he has to run into it)
      if (on >= far) { K.mark = null; hvQuake(e.x, e.y, HV_FLYING); if (!a.did) hvHarms('horns', (x, y) => lcFar(gx, gy, x, y) <= HV_HITS, e.x, e.y); next('skids'); } break;                                                                    // there he runs against the edge of it, and the ground breaks up
    }
    case 'skids': hvSees(e); if (over) { if (K.times >= hvOften(HV_CHARGES)) { K.pool = false; hvRests(e, a); } else next('again'); } break;
  }
}

// ---- Marsh
const hvStanding = () => hvAll('reed').filter(r => !r.cut && r.ebbs === null);
function hvMarsh(e, a, ms, over) {
  const K = hvOf(), all = hvOften(HV_SURGES), U = K.surge, [x0, x1] = HV_LAND; e.aim = 90; K.flood = bdHeld(ms / 831, 0, 1); if (ms >= 451 && !a.did) { a.did = true; K.surges = 0; K.surge = null; for (const p of HV_REEDS) new HvReed(...p); return; } if (!a.did) return;
  if (K.surges < all && ms > 760 && (!U || U.until <= cb.g || cb.g >= U.comes - 650)) { K.surges++; const h = cb.hero, d = (Math.random() < 0.5 ? -1 : 1) * (34 + Math.random() * 54), lo = x0 + 130, hi = x1 - 130, x = h.x + d < lo || h.x + d > hi ? h.x - d : h.x + d; K.surge = new HvSurge(Math.round(bdHeld(x, lo, hi))); return; }          // a few steps from him
  if (!over && (K.surges < all || U.until > cb.g)) return; const those = hvStanding(); if (those.length >= HV_STILL_STAND) { for (const r of those) hvSparks(r.x, r.y, 22, 2, 7); cbLog('The marsh is still there. She has seen it'); hvMoved(e, HV_OWN_WORD); } else { hvOff(); hvRests(e, a); }
}

// ---- Treaty
function hvJumps(e, k, top) { const K = hvOf(); [e.x, e.y] = [0, 1].map(i => Math.round(K.from[i] + (K.goal[i] - K.from[i]) * k)); e.gbLift = Math.round(top * 4 * k * (1 - k)); }
const hvAcross = () => (cb.hero.y - hvOf().border.y) * hvOf().side < 0;
function hvBurns() {                                   // has Lio crossed it, or is he on it?
  const B = hvOf().border, h = cb.hero; if (!B?.burns()) return false; hvHarms('fire', (x, y) => B.holds(x, y), h.x, B.y + (h.y < B.y ? 4 : -4)); return hvAcross() && !B.holds(h.x, h.y);
}
function hvDrawsIt(e, a, y) { const K = hvOf(); K.border?.goes(); K.border = new HvBorder(y); K.near = 0; K.called = false; hvEnter(e, a, 'draws'); }                                                                 // that is as far as you go
const hvZone = () => { const B = hvOf().border; return hvOf().side > 0 ? [B.y + HV_LINE, 300] : [HV_END + 4, B.y - HV_LINE]; };                                                                      // so much of the land is Lio's
function hvPacks(way) {                                // they run at him, and beside him; and there is a place left where none of them runs
  const [lo, hi] = hvZone(), h = cb.hero, y = Math.round(bdHeld(h.y, lo + HV_STRIP, hi - HV_STRIP)); new HvPack(y, way, 0); if (hi - lo < 92) return;
  const free = q => { const [a, b] = [Math.min(y, q), Math.max(y, q)]; return Math.max(a - HV_STRIP - lo, b - a - 2 * HV_STRIP, hi - b - HV_STRIP); }; let best = null; for (let q = lo + HV_STRIP; q <= hi - HV_STRIP; q += 3) if (Math.abs(q - y) >= 2 * HV_STRIP && (best === null || free(q) > free(best))) best = q; if (best !== null && free(best) >= 20) new HvPack(best, -way, 90);
}
function hvTreaty(e, a, ms, k, over, step) {
  const K = hvOf(), h = cb.hero, next = st => hvEnter(e, a, st), packs = hvOften(HV_PACKS);
  switch (a.st) {
    case 'hops': hvJumps(e, bdHeld((k - 0.16) / 0.68, 0, 1), 34); if (over) { hvSees(e); twDust(e.x, e.y); K.border = null; K.broken = false; hvDrawsIt(e, a, K.side > 0 ? HV_FIRE.below : HV_FIRE.above); } break;
    case 'draws': hvBurns(); hvSees(e); if (over) { K.then = cb.g + 700; next('keeps'); } break;
    case 'keeps': {                                    // on his side of it he walks to and fro, as Lio does on the other
      const broken = hvBurns(), x = bdHeld(h.x, HV_ROOM[0] + 6, HV_ROOM[2] - 6) - e.x, close = Math.abs(h.y - K.border.y) < HV_CLOSE; K.still = Math.abs(x) < 5 || K.still && Math.abs(x) < 13; if (!K.still) { hvWalks(e, [e.x + Math.sign(x) * 20, e.y], HV_STRIDE * step); e.aim = x < 0 ? 180 : 0; } else hvSees(e); hvHeckles();
      K.near = close ? K.near + step : 0; if (broken || K.near > 534 && ms > 300) next('crouch'); else if (cb.g >= K.then) { if (K.called) { K.called = false; if (K.howls >= packs) { K.border.goes(); K.broken = true; next('crouch'); } else hvDrawsIt(e, a, K.border.y + HV_CLOSER * K.side); } else next('howl'); } break;                 // nobody has tempted him: then he comes all the same
    }
    case 'howl': hvBurns(); if (!a.did && ms >= 330) { a.did = true; K.howls++; const way = Math.random() < 0.5 ? -1 : 1, no = K.howls, on = K.border; hvPacks(way); cbAt(cb.g + 1080, () => { if (cb.veto === K && K.howls === no && K.border === on && on.burns()) new HvPack(bdHeld(cb.hero.y, hvZone()[0] + HV_STRIP, hvZone()[1] - HV_STRIP), way, 0); }); } if (over) { K.near = 0; K.called = true; K.then = cb.g + 1850; next('keeps'); } break;
    case 'crouch': if (!K.broken) hvBurns(); if (k < 0.4 || !K.mark) { const [x, y] = hvOnRoad(h.x, h.y, 18).map(Math.round); if (!K.mark || Math.hypot(x - K.mark.x, y - K.mark.y) > 2) K.mark = hvSpot(x, y, HV_LEAP); K.goal = [K.mark.x, K.mark.y]; hvSees(e); } K.mark.fill = k * 0.5; if (over) { K.from = [e.x, e.y]; next('leap'); } break;
    case 'leap': if (!K.broken) hvBurns(); K.mark.fill = 0.5 + k * 0.5; hvJumps(e, k, 46); if (over) { e.gbLift = 0; hvLands(e, a); } break;
    case 'lands': if (over) hvRests(e, a); break;
  }
}
function hvLands(e, a) {
  const K = hvOf(), M = K.mark, broken = !K.broken && !hvAcross(); M.landed = cb.g; hvMark(M); K.mark = null; const hit = hvHarms('leap', (x, y) => M.holds(Math.round(x), Math.round(y)), e.x, e.y) === 'hurt', moved = broken && !hit; hvQuake(e.x, e.y, moved ? 0 : hvOften(HV_STONES)); K.border.goes(true);                                              // (he has come over to Lio: he has crossed it himself)
  if (moved) { cbLog('He has crossed it himself'); hvMoved(e, HV_OWN_WORD); } else hvEnter(e, a, 'lands');
}

// ---- We Need No One
function hvNoOne(e, a, ms, over) {
  const K = hvOf(), all = hvOften(HV_WALLS), W = K.walls[K.walls.length - 1]; e.aim = 90; if (a.st === 'decree') { if (over) { K.walls = []; K.fallen = 0; hvEnter(e, a, 'stands'); } return; } if (ms > 1200 && hvFirst('letter')) ldSays(120, 262, 'ONE LETTER TOO MANY, KID.', 1300, true);
  const there = K.walls.filter(w => !w.over); if (ms > HV_ALONE && there.length && there.every(w => w.down && cb.hero.y < w.y - 6)) { K.times = HV_SHOUTS[hvHalf()] - 1; hvEnter(e, a, 'no_up'); return; }             // he needs no one: whoever is still with him behind his walls gets his hand
  if (K.fallen < all && (!W || W.over || W.down && W.y >= HV_NEXT)) { K.fallen++; K.ordered = cb.g; K.walls.push(new HvWall(e, 142)); return; } if (K.walls.every(w => w.over) || over) { for (const w of K.walls) w.callsOff(); K.walls = []; hvRests(e, a); }
}

// ---- ...
function hvSaysNothing(e, a) {                         // he is there all at once, at the end of the road
  const K = hvOf(); [e.x, e.y] = HV_YOUNG; e.aim = 90; ssTurned(e); twDust(...HV_YOUNG); hvWell(e); hvEnter(e, a, 'still'); K.old = new HvFriend('Ithiel', 150, 326, [150, 288], 0.1); K.stamps = null; K.stamped = 0; cbLog('The last of them says nothing. No blow reaches him');
}
function hvGoesWithHim(e) {                            // old Ithiel goes up the road as long as somebody goes with him. He has been here every night for seventy years: he knows where it comes down, and where one can stand
  const K = hvOf(), O = K.old, h = cb.hero, t = cb.g; if (!O) return; if (K.stamps === null) { if (!O.there) return; K.stamps = t + 1000; K.nothing = t + 1200; ldSays(O.x, O.y - 58, "IT'S SHORTER WITH COMPANY.", 1200, true); cbLog('Ithiel goes up to him, as long as somebody goes with him. In the O one can stand'); }
  const S = K.slabs.find(s => s.until > t && s.there()), near = lcFar(O.x, O.y, h.x, h.y) <= HV_COMPANY; if (S) { O.goal = [HV_X[1], S.y]; O.fast = HV_OLD[1]; } else if (near) { O.goal = O.y > HV_BEFORE[1] + 24 ? [148, Math.max(HV_BEFORE[1] + 22, O.y - 30)] : HV_BEFORE; O.fast = HV_OLD[0]; } else O.goal = [O.x, O.y];
  O.waits = !near && !S; if (t >= K.stamps && O.y > HV_BEFORE[1] + 26) { K.stamps = t + HV_STAMPS; K.stamped++; hvInto(e, 'stamp'); const y = Math.round(bdHeld(O.y - (near ? 14 : 0), 178, 268)); K.slabs = [new HvSlab(y)]; if (K.stamped > 1) K.slabs.push(new HvSlab(y > 214 ? y - 60 : y + 60)); }                                                          // (alone he gets no further)
  if (K.nothing !== null && t >= K.nothing) { K.nothing = null; ldSays(e.x, e.y - 84, HV_WORDS[HV_ELF], 900); } const left = Math.max(1, Math.round(e.max / 6 * (1 - Math.floor(bdHeld((288 - O.y) / (288 - HV_BEFORE[1]), 0, 1) * 3 + 0.02) / 3)));                       // with every third of the way a third of what is left
  if (left < e.hp) { e.hp = left; hvSparks(O.x, O.y, 24, HV_ELF, 9); } if (O.x === HV_BEFORE[0] && O.y === HV_BEFORE[1] && !S) hvEnds(e);
}

// ---- one step of a move; at its end he rests (gbStep)
function hvStepOn(e, step) {
  const a = e.act, K = hvOf(), ms = cb.g - a.g0, all = hvFor(a.st), over = ms >= all, k = bdHeld(ms / all, 0, 1), next = st => hvEnter(e, a, st), goes = () => { const q = Math.min(1, ms / HV_STEP), M = K.mark; [e.x, e.y] = [Math.round(K.from[0] + (M.x - K.from[0]) * q), Math.round(K.from[1] + (M.y - K.from[1]) * q)]; };
  switch (a.st) {
    case 'waits': hvWaits(e, a, ms, over); break;
    case 'comes': if ((hvWalks(e, K.goal, HV_STRIDE * step) < 1 || ms > 1900) && hvAll('rows').every(r => r.goesBy())) hvRests(e, a, 120); break;
    case 'stalk': hvStalks(e, a, over, step); break;
    case 'staff_up': case 'back_up': case 'no_up': case 'no_more': hvHeckles(1.3); hvAims(e, a, k); if (over) { K.from = [e.x, e.y]; next({ staff_up: 'staff', back_up: 'back' }[a.st] ?? 'no'); } break;
    case 'staff': goes(); hvStrikes(e, a, ms, 'staff'); if (over) next('back_up'); break;                                   // there, and back
    case 'back': goes(); hvStrikes(e, a, ms, 'staff'); if (over) next('ram_up'); break;
    case 'ram_up': hvHeckles(1.3); hvRams(e, a, ms, k); if (over) next('ram'); break;
    case 'ram': hvRams(e, a, ms, k); if (over) hvRests(e, a); break;
    case 'no': hvStrikes(e, a, ms, 'palm'); if (over) { if (++K.times < HV_SHOUTS[hvHalf()]) next('no_more'); else if (K.id === 'own') next('stands'); else hvRests(e, a); } break;
    case 'dazed': if (cb.g >= K.open) hvRests(e, a, 220); break;
    case 'kneel': if (over) { next('kneels'); hvIsAnswered(e); } break;
    case 'kneels': hvKneels(e, a, ms); break;
    case 'rises': if (over) hvGoesHome(e, a); break;
    case 'gone': if (over) hvTakesTheFloor(e, a, K.who + 1); break;
    case 'dig': case 'under': case 'knocks': case 'out': case 'looks': case 'meets': hvTunnels(e, a, ms, k, over, step); break;
    case 'horns': case 'again': case 'charge': case 'skids': hvDwarves(e, a, ms, k, over); break;
    case 'goes_up': if ((hvWalks(e, K.goal, HV_STRIDE * step) < 1 || over) && !hvAll('pair').length) { e.aim = 90; hvHeSays(e, 1000); next(K.who === 2 ? 'tide' : 'decree'); } break;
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
  if (a.st === 'comes' || a.st === 'goes_up' && Math.hypot(K.goal[0] - e.x, K.goal[1] - e.y) > 1 || ['stalk', 'keeps'].includes(a.st) && !K.still) return [hvNamed('walk'), Math.floor(K.walked / HV_LOOP) % 8]; if (['stalk', 'keeps', 'goes_up'].includes(a.st)) return loops('idle', t); if (a.st === 'charge') return [id, Math.floor(ms / 76) % 6];
  if (a.st === 'tide') { const w = K.surge ? t - K.surge.born : 1e9; return [id, ms < 160 ? 0 : ms < 320 ? 1 : w < 560 ? 2 + Math.floor(ms / 170) % 2 : w < 720 ? 4 : w < 1500 ? 5 : 1 + Math.floor(ms / 250) % 2]; } if (a.st === 'stands') return [id, Math.min(3, Math.floor((t - (K.ordered ?? 0)) / 120))];                                                                        // with every one of them she lifts it, and lets it go; and with every wall he points anew
  if (a.st === 'ends') { const T = HV_ENDS_SO; return ms >= T[0] && ms < T[0] + 668 ? ['elf_stamp', Math.min(3, Math.floor((ms - T[0]) / 167))] : ms < T[3] - 340 ? loops('still', ms) : ms < T[3] ? ['elf_kneel', Math.min(3, Math.floor((ms - T[3] + 340) / 85))] : ['elf_rise', Math.min(2, Math.floor((ms - T[3]) / 167))]; }          // he gets up, in his own colours
  if (!seen) return loops(act, ms); const f = seen[bdHeld(Math.floor(ms / hvFor(a.st) * seen.length), 0, seen.length - 1)]; return Array.isArray(f) ? [hvNamed(f[0]), f[1]] : [id, f];
}

// ---- the end: yes
function hvEnds(e) { const K = hvOf(); hvOff(); e.scripted = true; e.hp = 0; hvWell(e); K.old.waits = false; K.old.faces = 'up'; hvInto(e, 'ends'); e.act.A = { id: 'yes', name: 'Yes' }; }
function hvEndsSo(e, a, ms) {
  const K = hvOf(), T = HV_ENDS_SO, O = K.old; e.aim = 90; if (ms >= T[0] && hvFirst('last')) K.slabs = [new HvSlab(214, { stays: true, letters: [[HV_X[0], 0], [HV_X[1], 1]], born: cb.g - HV_SLAB.warns + 620 })]; if (ms >= T[1] && hvFirst('yes')) { ldSays(O.x + 26, O.y - 54, HV_ANSWERS[HV_ELF][1], 1500, true); cbLog('Ithiel says it now: "Yes."'); } if (ms >= T[2] && hvFirst('turns')) K.slabs[0].turns = cb.g;
  if (ms >= T[3] && hvFirst('light')) { vgShakes(3, 260); K.lamps[HV_ELF].kindles(); for (const x of HV_X) hvSparks(x, 214, 6, 4, 14, 44); hvSparks(e.x, e.y, 40, HV_ELF, 14, 34); }
  if (ms >= T[4]) { if (hvFirst('lanterns')) { for (let i = 0; i < 5; i++) hvLantern(K.seats[i].x, K.seats[i].y - 46, i, 190 * i); e.away = true; hvSparks(e.x, e.y, 40, HV_ELF, 16, 30); hvLantern(e.x, e.y - 40, HV_ELF); cbLog('Six lanterns, let go of'); } for (let i = 0; i < 5; i++) if (ms >= T[4] + 190 * i && K.seats[i].does !== 'empty') { K.seats[i].does = 'empty'; hvSparks(K.seats[i].x, K.seats[i].y, 40, i, 9); } }          // six of them
  if (ms >= T[5] && hvFirst('bye')) ldSays(O.x, O.y - 58, '...GOODBYE.', 1500, true); if (ms >= T[6] && hvFirst('dome')) { K.dome = cb.g; vgShakes(4, 700); cbLog('At the end of the road the dark opens. There is a throne in it'); } if (ms >= T[7]) cbKill(e, {});
}

// ---- how it is seen
function hvRoad(ctx) {                                 // night on it; or it is under water, from the edges of the screen inwards; and for a moment it is noon
  const K = hvOf(), day = hvDay(), X = STAGE.X, W = STAGE.W, H = CB.H, half = W / 2, part = (k, x, y, w, h) => blit(ctx, HV_PIC.road, 800 * k + x + 280, y + 48, w, h, x, y), dot = (x, y, h, tone) => { ctx.fillStyle = tone; ctx.fillRect(x, y, 2, h); }; if (day >= 1) { part(2, X, 0, W, H); return; } part(K.flood >= 1 ? 1 : 0, X, 0, W, H);
  if (K.flood > 0 && K.flood < 1) for (let y = 0; y < H; y += 4) { const w = bdHeld(Math.round(K.flood * (half + 12) - 6 + 4 * Math.sin(y * 0.21) + 3 * Math.sin(y * 0.083 + 1)), 0, half); if (w <= 0) continue; part(1, X, y, w, 4); part(1, X + W - w, y, w, 4); if (w < half - 1) { dot(X + w - 2, y, 4, '#8cdcd2'); dot(X + W - w, y, 4, '#8cdcd2'); } }          // its edge
  if (day > 0) { const r = day * day * (3 - 2 * day) * 760, N = K.noon; for (let y = 0; y < H; y += 2) { const up = (y + 1 - N.y) / HV_FLAT; if (Math.abs(up) >= r) continue; const out = Math.sqrt(r * r - up * up), a = bdHeld(Math.round(N.x - out), X, X + W), b = bdHeld(Math.round(N.x + out), X, X + W); if (b > a) part(2, a, y, b - a, 2); for (const x of [a, b - 2]) if (x > X && x < X + W - 2) dot(x, y, 2, '#fff4c8'); } }          // a circle of it, over the ground
}
function hvFloor(ctx) {                                // the road and the land, and what is on it: under everyone
  const K = cb.veto; if (!K?.on) return; hvRoad(ctx); if (K.dome !== null) blit(ctx, HV_PIC.dome, 0, Math.min(4, Math.floor((cb.g - K.dome) / 230)) * 100, 240, 100, 0, 0); if (K.pool) blit(ctx, HV_PIC.light, (4 + Math.floor(cb.g / 260) % 2) * 128, 0, 128, 84, HV_POOL[0] - 64, HV_POOL[1] - 42);
  for (const kind of ['lamp', 'shaft', 'light', 'slab', 'tide']) for (const o of hvAll(kind)) o.floor(ctx); for (const m of K.marks) m.draw(ctx); if (K.mark) K.mark.draw(ctx);
}

// ---- the demo's Lio: he mostly stands his ground when they hurl it, and turns their words round when he can; and he goes with Ithiel
function hvBot(h) {
  const K = cb.veto, e = K && hvIt(); if (!K?.on || !e || e.dead) return false; const B = K.bot, st = hvAct(e)?.st ?? 'rest', ms = cb.g - (hvAct(e)?.g0 ?? cb.g), melee = cbMelee(), back = !!cbMoves().step.backwards, still = () => { cb.move = [0, 0]; return true; }, may = () => cb.steps > 0 && cb.g - cb.lastStep > 400; if (h.held || e.scripted) return still();
  if (st !== K.sees) { K.sees = st; const r = Math.random(); if (st === 'dig' && !K.times) B.goes = r < 0.7; if (st === 'horns' && !K.times) B.lures = r < 0.75; if (st === 'hops') B.tempts = r < 0.7; if (st === 'tide') B.meets = r < 0.75; } const P = hvAll('pair').find(p => !p.landed); if (P && P !== B.pair) { B.pair = P; B.stands = Math.random() < 0.72; }
  const dash = (x, y) => { if (back) { h.aim = Math.atan2(-y, -x) * 180 / Math.PI; h.face = dirOf8(h.aim); cb.move = [0, 0]; } else cb.move = bdUnit(x, y); cbStep(); return true; };                                                                    // that way (the bow's goes backwards)
  const holds = !!P && B.stands && (!P.at || P.one || Math.hypot(h.x - P.at[0], h.y - P.at[1]) <= HV_ONE - 4), S = K.slabs.find(s => s.until > cb.g && s.there() && Math.abs(s.y - h.y) < 40), reds = [...K.marks, K.mark].filter(m => m && m.landed === null && !m.off && m.red !== HV_GOLD && !(holds && m === P.reds)), packs = hvAll('pack').filter(w => w.mark?.landed != null), shut = (x, y) => blocked(x, y, 5), walls = K.walls.filter(w => w.down && w.noon === null && !w.over);
  const red = (x, y) => reds.some(m => m.holds(Math.round(x), Math.round(y))) || packs.some(w => Math.abs(y - w.y) < HV_STRIP + 3 && (x - w.x) * w.way > -100 && (x - w.x) * w.way < 150) || !!S && S.holds(x, y) || !!K.border?.burns() && K.border.holds(x, y) || walls.some(w => Math.abs(y - w.y - 5) < 17 && w.whole().some(b => Math.abs(x - b.x) < HV_BROAD / 2 + 3));
  const flees = late => {                              // the nearest place where nothing comes down (and there he goes, and doesn't dither)
    let best = null, least = 1e9; if (B.goal && cb.g < B.goal[2] && !shut(B.goal[0], B.goal[1]) && !red(B.goal[0], B.goal[1])) { best = B.goal; least = Math.hypot(best[0] - h.x, best[1] - h.y); } for (let r = 4; r <= 110 && !best; r += 5) for (let i = 0; i < 24; i++) { const [ux, uy] = uv(i * 15), x = h.x + ux * r, y = h.y + uy * r; if (!shut(x, y) && !red(x, y)) { least = r; best = B.goal = [x, y, cb.g + 700]; break; } } if (!best) return still();
    cb.move = bdUnit(best[0] - h.x, best[1] - h.y); return late && least > 11 && may() ? dash(best[0] - h.x, best[1] - h.y) : true;
  };
  const to = (x, y, near = 3) => { if (Math.hypot(x - h.x, y - h.y) < near) return still(); const [ux, uy] = bdUnit(x - h.x, y - h.y); if (red(h.x + ux * 9, h.y + uy * 9) && !red(h.x, h.y)) return still(); cb.move = [ux, uy]; return true; };
  const strikes = (o, reach) => { const q = cbAtObj(o, h.x, h.y), dx = q.x - h.x, dy = q.y - h.y, d = Math.hypot(dx, dy); if (d > reach) return to(q.x - dx / d * (reach - 3), q.y - dy / d * (reach - 3)); cb.move = [0, 0]; h.aim = Math.atan2(dy, dx) * 180 / Math.PI; h.face = dirOf8(h.aim); if (cb.g >= cb.botNext) { cb.botNext = cb.g + 230; cbTap(); } return true; };
  const taps = () => { if (!e.outside && !e.away && dist(h, e) <= (melee ? 34 : 112) + (e.r || 0) && cb.g >= cb.botNext) { cb.botNext = cb.g + 230; cbTap(); } return still(); };
  if (st === 'crouch' && ms < 0.4 * hvFor('crouch')) return still(); if (red(h.x, h.y)) return flees(reds.some(m => m.fill > 0.7 && m.holds(Math.round(h.x), Math.round(h.y))) || packs.length > 0 || walls.length > 0 || !!S && cb.g - S.born > HV_SLAB.warns - 260 || !!K.border?.holds(h.x, h.y));
  if (K.who === HV_ELF) { const O = K.old; return !O ? still() : S ? to(hvRound(h.x, S) + 6, S.y + 3) : to(O.x + (O.x > 140 ? -16 : 16), Math.min(290, O.y + 6)); }                                                                               // he goes with him; and where it comes down he stands in the O
  if (HV_APART.includes(st)) return still(); if (holds) return taps();
  if (HV_BELOW.includes(st)) { const s = B.goes && hvAll('shaft').filter(o => o.lit).sort((p, q) => Math.hypot(p.x - h.x, p.y - h.y) - Math.hypot(q.x - h.x, q.y - h.y))[0]; if (s) { const dx = s.x - h.x, dy = s.y - h.y; if (Math.hypot(dx, dy) > 26 && may() && st === 'knocks') return dash(dx, dy); cb.move = bdUnit(dx, dy); return true; } if (st === 'under') { const m = K.mound; return m ? to(bdHeld(h.x + (h.x < 120 ? 90 : -90), -60, 300), m.y < 200 ? 262 : 140) : still(); } return still(); }          // down the ladder; or away from it
  if (['horns', 'again', 'skids'].includes(st) && B.lures && !K.mark?.landed) { if (st !== 'skids' && ms > 0.32 * hvFor(st)) return taps(); const [ux, uy] = bdUnit(HV_POOL[0] - e.x, HV_POOL[1] - e.y); return to(HV_POOL[0] + ux * 8, Math.max(114, HV_POOL[1] + uy * 8)); }                                      // so that the light is on his way
  if (st === 'tide') { const U = hvAll('surge')[0]; if (U && B.meets) return to(U.meet, h.y); const way = !U || h.x < U.meet ? 1 : -1, r = hvStanding().sort((p, q) => Math.hypot(p.x - h.x, p.y - h.y) - Math.hypot(q.x - h.x, q.y - h.y))[0]; return r ? to(r.x + way * 13, r.y - 6) : taps(); }          // where they meet; or behind a clump of reeds, and he cuts nothing
  if (['draws', 'keeps', 'howl', 'hops'].includes(st)) { const y = K.border?.y ?? 200; return st === 'hops' ? still() : to(bdHeld(h.x + 30 * Math.sin(cb.g * 0.002), -60, 300), bdHeld(y + K.side * (B.tempts ? 42 : 84), 112, 292)); }
  if (st === 'stands' || st === 'decree') { const W = walls.filter(w => w.y < h.y + 4).sort((p, q) => q.y - p.y)[0], E = W?.blocks[4], at = W && W.whole().sort((p, q) => Math.abs(p.x - h.x) - Math.abs(q.x - h.x))[0]; if (!W) return to(310, 214); return E.stands() && (W.y < h.y - 34 || Math.abs(h.x - E.x) < 60) ? strikes(E, melee ? 24 : 58) : at?.stands() ? strikes(at, melee ? 24 : 58) : still(); }
  const L = hvAll('light').find(l => l.used === null && !l.holds(e.x, e.y)); if (L && ['rest', 'stalk'].includes(st) && Math.hypot(L.x - h.x, L.y - h.y) < 90) { const [ux, uy] = bdUnit(L.x - e.x, L.y - e.y), x = L.x + ux * 14, y = L.y + uy * 9; if (!shut(x, y) && Math.hypot(x - h.x, y - h.y) > 8) return to(x, y); return taps(); }                       // the light between him and Lio
  return false;
}
