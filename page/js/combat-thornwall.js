// Keeper of the Light preview page: the Thornwall Sentinel's moves. It was the gate of Sylvanreach, and for seventy years it has kept everything out, and everything in. The one rule: it
// pulls at everything, with all its weight, and it can't let go. But what it puts into the ground is rotten there: a blow, and the cane flies back at it; and if there is nothing left to
// pull at, it falls on its back. The same moves as in the game, with its measures (game/scripts/actors/thornwall_sentinel.gd, wattle.gd; pictures: art/src/handdrawn/thornwall/things.py).
// Lio walks here at 64 px a second, there at 76: so whatever he has to walk out of, or to, takes its time here, and what follows him, or pulls at him, is slower, by as much. What it shares
// with other fights is in combat-bedtime.js, combat-troll.js, combat-scorpion.js and combat-vanguard.js. Plain scripts sharing one global scope, loaded in order by index.html (no server or
// bundler needed).
'use strict';

const TW_SHAPES = ['knocks', 'noneenter', 'waitabit', 'overunder', 'noneleave', 'wallwalks'];
const TW_PIC = Object.fromEntries(['ground', 'wall', 'cane', 'foot', 'hook', 'knot', 'hole', 'bit', 'dust', 'guard', 'arrow', 'petal', 'bird', 'word', 'brier', 'crack'].map(k => [k, `enemies/thornwall-${k}.png`]));
// its states: ms, the action, and which of its drawings are up over that time (null: it loops)
const TW_OWN = {
  waits: [800, 'idle', [0]], tears: [830, 'shut', [5, 5, 5, 4, 3, 1, 0, 0]], enters: [9000, 'walk', null], raises: [620, 'slam_windup', [0, 1, 1, 2, 2]], knocks: [332, 'slam', [0, 0, 1, 2]], more: [290, 'slam_windup', [1, 2]], knocked: [498, 'slam', [0, 0, 1, 2, 2, 3]],          // (one hand, and then the other: twSide)
  rears: [720, 'plant_windup', [0, 1, 1, 2, 2]], crashes: [415, 'plant', [0, 1, 2, 2, 3]], leaps: [400, 'plant_windup', [0, 1, 1, 2]], strains: [950, 'heave', [0, 1, 2, 3, 2, 3, 2, 3, 3, 3]], pulls: [415, 'heave', [5, 0, 3, 3, 2]], hauls: [900, 'heave', [0, 1, 2, 3, 2, 3, 2, 3, 3]],
  opens: [1050, 'shut_windup', [0, 1, 2, 3, 3]], again: [660, 'shut_windup', [1, 2, 3, 3]], shuts: [332, 'shut', [0, 1, 2, 3]],
  holds: [1600, 'shut', [4, 5, 4, 5, 4]], squeezes: [249, 'shut', [1, 2, 3]], aims: [800, 'cast_windup', [0, 1, 2, 3, 3]], flings: [415, 'cast', [0, 1, 2, 3, 4]], reels: [9000, 'heave', null], tugs: [9000, 'heave', null],
  lifts: [600, 'plant_windup', [0, 1, 2]], plants: [332, 'plant', [0, 1, 2, 3]], weaves: [2300, 'dig', null], sews: [430, 'dig', null], falls: [415, 'fall', [0, 1, 2, 3, 4]], bare: [3000, 'bare', null], mends: [415, 'mend', [0, 1, 2, 3, 4]],
  goes: [9000, 'walk', null], stands: [420, 'shut_windup', [0, 1, 2]], gate: [9000, 'shut', null], presses: [1050, 'shut', null], withdraws: [9000, 'shut', null], returns: [9000, 'walk', null], goes_home: [9000, 'walk', null], home: [420, 'idle', null],
};
const TW_TURNS = [['root', 'hook', 'net', 'stitch', 'root'], ['wall', 'root', 'stitch', 'hook', 'net', 'root']];           // in turn; in the second half
const TW_OPEN = { falls: 1.5, bare: 1.5, gate: 0.35, presses: 0.35, withdraws: 0.35, stands: 0.35 }, TW_SHIELD = 0.35, TW_HURT = { snap: 0.018, net: 0.03, wall: 0.04 };       // so much a blow does then; and from outside, when its wings are shut; and of its HP: a cane that flies back, the net, the wall
const TW_LIES = { root: 2100, hook: 1600, stitch: 1600, net: 2100, wall: 2500 }, TW_WAKES = 760, TW_WALKS = ['enters', 'returns', 'goes', 'goes_home'], TW_SHUT = ['gate', 'presses', 'withdraws'];         // ms: so long it lies there then, and so long before it is up again one sees it; when it walks; when it is a gate
const TW_STEP = 83, TW_LINE = 128, TW_ROOM = [CB.L + 72, CB.R - 72], TW_GAP = 120, TW_FIELD = [CB.L + 18, 112, CB.R - 18, 292], TW_BODY = [40, 5], TW_SHADE = 'rgba(12,21,41,0.35)';                      // ms: a drawing; there it stands in the way, as far as this to either side; here it belongs; where a cane can take root; it stands on so much ground
const TW_FOLLOWS = 0.05, TW_ENTERS = 0.05, TW_BACK = 0.09, TW_HOMEWARD = 0.1, TW_STRODE = 2.84;                       // px a ms; px over the ground: a drawing of its step
const TW_KNOCK = { pairs: [2, 3], ring: 52, both: 92, plant: 60, hop: 64, arm: 44, front: 26, lands: 166, crash: 83, stands: [CB.L + 40, 112, CB.R - 40, 284] };          // so often it knocks, always twice; px over the ground: as far round as the one hand is felt, and both, and both as it digs in; so far it hops, so far its hand comes down before it, and both; ms: when they do; there it can stand
const TW_REACH = 128, TW_NEARS = 74, TW_INSIDE = 30, TW_SWEEP = 80, TW_SHUTS = [1, 2], TW_PATIENT = 900, TW_AGAIN = 8000, TW_NOTICES = 700;                 // px over the ground: as far as what shoots up before its wings gets, so near he has to stand, and so near it they don't get; degrees to either side; how often; ms he can stand near it, and from one time to the next; and so long till it notices him at its breast
const TW_STITCHES = [9, 14], TW_TEARS = [4, 5], TW_HAULS = [2, 3], TW_RINGS = { over: [36, 620], under: [36, 620] }, TW_FLIES_BACK = 250;                             // so many stitches (later in two threads), knots (with each blow one), and so often it hauls at the net; px over the ground: so near it one is hit as it comes, and ms till then; ms: a cut one is on its way back
const TW_UP = 34, TW_PRONGS = [[0, -34, 34], [0, -34, 34, -68, 68]], TW_HOOK = { fast: 0.438, lane: 26, up: 15, reels: 0.046, waits: 700, slack: 16, pricks: 535, sticks: 560, tears: 1240, catches: 36 };       // px over the ground, to either side: as broad as that the earth comes up with a cane; degrees: its hooks, all at once; px a ms; half as wide as their ways; px over the ground, up; px a ms: so fast it takes him in, and after so many ms ever faster; px: so much nearer than it holds him he is free; ms: how often they prick; from when on one sees that it tears them out, and when it does; px: so near he is there
const TW_NET = { rows: [150, 184, 218, 252, 286, 320, 354], top: 104, hole: 34, haul: 34, slides: 200 }, TW_HOME = 88, TW_NEAR = 9, TW_THROUGH = 13, TW_SECTIONS = [-126, -84, -42, 0, 42, 156, 198, 240, 282, 324].map(x => [x, x + 42]), TW_WALK = 200;        // its knots (it is longer than the road); its upper edge; px over the ground: a hole; px, ms: so much of it comes in each time. The wall's foot, at home; so near it he can stand; px to either side of its middle: so wide it is open; its pieces; px: it is rotten no farther from him than that
const TW_WALL = { each: 1080, slides: 180, stride: 26, strides: 6, back: 420, half: 24 }, TW_ROTTEN = 1, TW_OPENED = 4, TW_MISSING = 5, TW_FLOWERS = 6, TW_FALLS = 7;                              // ms, ms, px: its steps; px from him: where canes shoot out from under it, and half as broad as that is; rows of its sheet
const TW_BLOWS = { root: [66, 14], plant: [66, 14], both: [84, 26], tears: [36, 0], spear: [48, 12], heave: [60, 0], shut: [66, 0], squeeze: [84, 14], hook: [0, 0], thorn: [0, 0], stitch: [36, 0], step: [12, 0], pressed: [6, 12], thrown: [117, 44], net: [63, 26], seam: [66, 30] };          // how far, and how high, it throws Lio
const TW_LETTERS = 'ABCDEGHILMNORSTUVWY.,K', TW_LONG = [5, 4, 4, 5, 4, 5, 5, 1, 4, 5, 5, 5, 4, 4, 5, 5, 5, 5, 5, 1, 2, 5], TW_ITS = 0, TW_THE_WOODS = 1;                                  // who says it: the Sentinel, or the forest behind it
// where its hand is, or the middle of both, in px from its feet: x and y for each drawing, for each of its ways (art/src/handdrawn/thornwall/poses.py)
const TW_HANDS = {
  cast: [[17, -63, 37, -37, 38, -28, 34, -33, 33, -32], [-7, -62, 14, -29, 18, -19, 12, -26, 11, -25], [-27, -67, -17, -29, -13, -18, -17, -26, -18, -26], [-31, -77, -38, -38, -36, -26, -36, -35, -36, -35], [-17, -85, -37, -51, -38, -38, -34, -47, -33, -46], [7, -86, -14, -59, -18, -47, -12, -54, -11, -53], [27, -81, 17, -59, 13, -48, 17, -54, 18, -52], [31, -71, 38, -50, 36, -40, 36, -45, 36, -43]],
  heave: [[19, -32, 13, -33, 10, -34, 9, -34, 12, -34, 16, -33], [13, -29, 9, -31, 7, -33, 6, -33, 9, -32, 12, -30], [0, -26, 0, -29, 0, -31, 0, -32, 0, -30, 0, -28], [-13, -29, -10, -31, -6, -32, -7, -33, -8, -31, -11, -30], [-17, -34, -12, -34, -8, -35, -8, -35, -10, -34, -14, -34], [-13, -39, -9, -39, -7, -38, -6, -38, -9, -38, -12, -39], [0, -41, 0, -40, 0, -39, 0, -39, 0, -40, 0, -41], [13, -39, 10, -38, 6, -38, 7, -38, 8, -38, 11, -39]],
  jolt: [[5, -45, 11, -39, 17, -34], [4, -43, 6, -34, 12, -29], [-2, -42, -6, -34, -1, -28], [-8, -44, -14, -37, -14, -30], [-10, -47, -13, -42, -15, -36], [-4, -49, -6, -46, -12, -41], [2, -49, 6, -46, 1, -43], [8, -47, 14, -43, 14, -40]],
  dig: [[29, -6], [21, 4], [0, 8], [-21, 4], [-29, -6], [-21, -12], [0, -16], [21, -12]],
  plant_windup: [[16, -22, 16, -56, 11, -70], [12, -18, 11, -52, 8, -67], [0, -16, 0, -50, 0, -66], [-12, -18, -11, -52, -8, -67], [-16, -22, -16, -56, -11, -70], [-12, -26, -11, -60, -8, -73], [0, -28, 0, -62, 0, -74], [12, -26, 11, -60, 8, -73]],
  plant: [[31, -44, 30, -7, 30, -3, 29, -6], [22, -35, 21, 2, 22, 6, 22, 4], [0, -32, 0, 6, 0, 9, 0, 7], [-22, -35, -21, 2, -22, 6, -22, 4], [-31, -44, -30, -7, -30, -3, -29, -6], [-22, -53, -21, -14, -22, -12, -22, -14], [0, -56, 0, -18, 0, -15, 0, -17], [22, -53, 21, -14, 22, -12, 22, -14]],
};
// and where both are as it knocks: its right one and its left one, four numbers for each drawing (with its left hand it is the same, the other way round)
const TW_ARMS = {
  slam_windup: [[-4, -13, 19, -34, -8, -67, 21, -36, -7, -79, 24, -37], [-29, -19, 32, -26, -29, -73, 32, -27, -24, -83, 33, -28], [-37, -30, 26, -16, -33, -83, 24, -18, -27, -92, 23, -18], [-23, -40, 5, -11, -18, -92, 2, -13, -14, -99, -1, -15], [4, -43, -19, -14, 8, -93, -21, -16, 7, -101, -22, -20], [29, -37, -32, -22, 29, -87, -32, -25, 24, -94, -33, -28], [37, -26, -26, -32, 33, -77, -24, -34, 27, -86, -23, -38], [23, -16, -5, -37, 18, -68, -2, -39, 14, -79, 1, -41]],
  slam: [[28, -67, -2, -45, 45, -6, -1, -41, 46, -4, -1, -44, 43, -7, 0, -38], [4, -62, 24, -41, 24, 6, 23, -36, 25, 8, 21, -41, 21, 4, 24, -33], [-22, -65, 36, -31, -11, 8, 38, -26, -10, 10, 37, -32, -13, 5, 37, -23], [-35, -74, 27, -20, -40, 0, 31, -15, -40, 2, 32, -20, -40, -4, 28, -12], [-28, -85, 2, -16, -45, -14, 6, -9, -46, -12, 9, -13, -43, -17, 3, -7], [-4, -90, -24, -19, -24, -26, -23, -12, -25, -24, -21, -16, -21, -28, -24, -11], [22, -87, -36, -29, 11, -28, -38, -22, 10, -26, -37, -25, 13, -29, -37, -21], [35, -78, -27, -40, 40, -20, -31, -33, 40, -18, -32, -37, 40, -20, -28, -32]],
};

const twOf = () => cb.wattle ??= { on: false, late: false, turn: 0, knocked: 0, hop: null, goal: [0, 0], shuts: 0, pulls: 0, sewn: 0, threads: [[], []], hooks: [], goals: [], strip: null, spear: null, spears: [], speared: -1, steps: 0, why: 'root', lies: 3000, strode: 0, gait: null, fast: false, jolted: -1e9, near: 0, shut: -1e9, stirs: 0, inIt: false, hit: 0, net: null, mark: null, band: null, marks: '', spreads: null, guard: null, sees: null, plan: 'cut',
  wall: { y: TW_HOME, from: TW_HOME, to: TW_HOME, ms: 0, takes: 0, whole: true, parts: TW_SECTIONS.map(() => 5), rotten: -1, walks: false, grown: -1e9, flowers: null, shakes: -1e9 } };
const twIt = () => cb.enemies.find(o => o.boss && BOSSES[o.boss].wattle);
const twAct = e => e?.act?.kind === 'wattle' ? e.act : null;
const twMove = id => gbAbility(BOSSES[twIt().boss], id);
const twFeet = () => cb.objs.filter(o => o instanceof TwFoot && o.until > cb.g);
const twRooted = () => twFeet().filter(f => f.way === 'holds');
const twStill = e => cb.real < (e.stopUntil || 0) || cb.g < Math.max(e.frozenUntil, e.stunUntil, e.pinnedUntil, e.statueUntil);         // it has stopped, and with it whatever is in its hands
const twKept = (x, y, [x0, y0, x1, y1] = TW_FIELD) => [bdHeld(x, x0, x1), bdHeld(y, y0, y1)];
const twMiddle = i => (TW_SECTIONS[i][0] + TW_SECTIONS[i][1]) / 2;
const twSomewhere = x => { const near = TW_SECTIONS.map((_, i) => i).filter(i => Math.abs(twMiddle(i) - x) <= TW_WALK); return near[Math.floor(Math.random() * near.length)]; };          // a section that he can walk to from there while the wall comes on
const twOpened = x => { const W = cb.wattle.wall; return W.rotten >= 0 && W.parts[W.rotten] === TW_OPENED && Math.abs(x - twMiddle(W.rotten)) <= TW_THROUGH; };
const twRoom = (x, y, pad) => { const y0 = cb.wattle.wall.y; return y - pad >= y0 + (pad ? TW_NEAR - 4 : -14) || twOpened(x) && y > y0 - 44; };          // (inArena) nobody gets into the wall; what is shot at it does (it asks without a pad: cbShotStep)
const twOn = (e, x, y) => ({ x: bdHeld(x, e.x - TW_BODY[0], e.x + TW_BODY[0]), y: bdHeld(y, e.y - TW_BODY[1], e.y + TW_BODY[1]) });          // where a blow meets it (nearOn)
function twHarms(move, inside, x, y) {                 // x, y: where from
  const K = twOf(), e = twIt(), h = cb.hero; if (cb.g < K.hit || h.held || ssAloft(h) || !e || e.dead || e.scripted) return false;
  const [id, dmg] = { root: ['root'], both: ['root', 'both'], plant: [twAct(e)?.A.id === 'net' ? 'net' : 'stitch', 'slams'], tears: ['hook', 'tears'], spear: ['wall', 'spears'], heave: ['root', 'pulls'], shut: ['enter'], squeeze: ['enter', 'squeezes'], hook: ['hook'], thorn: ['hook', 'pricks'], thrown: ['hook', 'throws'], net: ['net'], stitch: ['stitch'], seam: ['stitch', 'tight'], step: ['wall'], pressed: ['wall', 'presses'] }[move], A = twMove(id);
  const got = ssHarms(move, A.name, A[dmg ?? 'dmg'], inside, x, y, e, TW_BLOWS); if (got) K.hit = cb.g + (got === 'hurt' ? 600 : 160); return got;
}
function twHurt(e, h, notes) {                         // a blow on it (cbHit). With its wings shut it is a gate; but he can be in there with it
  if (!cb.wattle || !BOSSES[e.boss]?.wattle || h.own) return; const st = twAct(e)?.st, [x, y] = h.src && ssFar(h.src[0], h.src[1], e.x, e.y) > 10 ? h.src : [cb.hero.x, cb.hero.y];
  const k = ['holds', 'squeezes'].includes(st) ? ssFar(x, y, e.x, e.y) < TW_INSIDE + 12 ? 1.5 : TW_SHIELD : TW_OPEN[st] ?? 1; if (k === 1) return;
  h.dmg = Math.max(1, Math.round(h.dmg * k)); notes.push(k > 1 ? st === 'holds' || st === 'squeezes' ? 'AT ITS BREAST: +50%' : 'ON ITS BACK: +50%' : 'A SHUT GATE: a third');
}
function twLoses(how, x, y) {                          // what it does to itself
  const e = twIt(), much = Math.min(Math.round(e.max * TW_HURT[how]), e.hp - 1); if (e.dead || e.scripted || much < 1) return;
  e.hp -= much; cb.nums.push({ v: much, x: x + Math.random() * 8 - 4, y: y - 12, g0: cb.g, el: 'gold', big: how !== 'snap' }); if (e.hp <= 1) cbKill(e, {});
}

// ---- its hands, and what is in them
function twHand(e, side = 0) {                         // 1: its right one, -1: its left one, 0: between them
  const [act, f] = twPose(e, twAct(e)), v = e.view ?? 2, left = act.startsWith('knock'), arms = TW_ARMS[left ? 'slam' + act.slice(5) : act];
  if (arms) { const row = arms[left ? (12 - v) % 8 : v], s = left ? -1 : 1, at = q => { const i = 4 * bdHeld(f, 0, row.length / 4 - 1) + (q * s > 0 ? 0 : 2); return [e.x + row[i] * s, e.y + row[i + 1]]; }; if (side) return at(side); const [a, b] = [at(1), at(-1)]; return [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; }
  const row = (TW_HANDS[act] ?? TW_HANDS.heave)[v], i = TW_HANDS[act] ? bdHeld(f, 0, row.length / 2 - 1) : 0; return [e.x + row[i * 2], e.y + row[i * 2 + 1]];
}
const twSide = () => twOf().knocked % 2 ? -1 : 1;      // which hand it knocks with
function twArch([ax, ay], [bx, by], up, upto = 1) {    // from here to there, so many px higher in the middle than the straight way (less than none: it hangs), or only the first bit of that
  const n = 6 + Math.floor(Math.hypot(bx - ax, by - ay) / 9); return Array.from({ length: n + 1 }, (_, i) => { const k = i / n * upto; return [ax + (bx - ax) * k, ay + (by - ay) * k - 4 * up * k * (1 - k)]; });
}
function twWhips([ax, ay], [bx, by], k) {              // one that was cut, on its way back to the hand (k: 0 cut, 1 there), in waves
  const ex = bx + (ax - bx) * k * k, ey = by + (ay - by) * k * k, [ux, uy] = bdUnit(bx - ax, by - ay), n = 8 + Math.floor(Math.hypot(ex - ax, ey - ay) / 6);
  return Array.from({ length: n + 1 }, (_, i) => { const u = i / n, w = Math.sin(u * 7 + k * 9) * 11 * u * Math.sin(Math.PI * Math.min(1, k + 0.25)); return [ax + (ex - ax) * u + uy * w, ay + (ey - ay) * u - ux * w]; });
}
function twLays(ctx, path, sizes = [0, 1, 2], red = false) {            // a cane along this way, link by link: first the line round it, all along, then its thorns, then itself, so that no link has a line round it
  if (path.length < 2) return; const at = [path[0]]; let left = 5; for (let i = 1; i < path.length; i++) { let [x, y] = path[i - 1]; const [gx, gy] = path[i]; let d = Math.hypot(gx - x, gy - y); while (d >= left) { x += (gx - x) / d * left; y += (gy - y) / d * left; d -= left; left = 5; at.push([x, y]); } left -= d; }
  const n = at.length; if (n < 2) return; const turns = at.map((_, i) => { const a = at[Math.max(0, i - 1)], b = at[Math.min(n - 1, i + 1)]; return Math.round(Math.atan2(b[1] - a[1], b[0] - a[0]) * 12 / Math.PI); }), mod = (v, m) => (v % m + m) % m;
  const link = (i, col, row) => blit(ctx, TW_PIC.cane, col * 15, row * 15, 15, 15, Math.round(at[i][0]) - 7, Math.round(at[i][1]) - 7), size = i => sizes[Math.min(2, Math.floor(3 * i / n))];
  for (let i = 0; i < n; i++) link(i, mod(turns[i], 12), size(i)); for (let i = 2; i < n - 2; i++) if (i % 3 === 1) { const way = mod(turns[i] + (Math.floor(i / 3) % 2 ? 4 : -4), 24); link(i, way % 12, 9 + Math.floor(way / 12)); } for (let i = 0; i < n; i++) link(i, mod(turns[i], 12), size(i) + (red ? 6 : 3));
}
function twShade(ctx, [x0, y0], [x1, y1]) {            // its shadow on the ground
  const dx = x1 - x0, dy = y1 - y0, flat = Math.abs(dx) > Math.abs(dy), n = Math.round(Math.max(Math.abs(dx), Math.abs(dy))); ctx.fillStyle = TW_SHADE;
  for (let i = 0; i <= n; i++) { const x = Math.round(x0 + dx * i / (n || 1)), y = Math.round(y0 + dy * i / (n || 1)); if (flat) ctx.fillRect(x, y - 1, 1, 3); else ctx.fillRect(x - 2, y, 4, 1); }
}
function twSnaps(e, x, y) { twLoses('snap', x, y); twOf().jolted = cb.g; cbImpact('slash-hit', x, y); twBits(x, y, 5, 0); }              // back at the hand that pulled at it
function twCuts(e, what) {                             // Lio has cut one of them
  const K = twOf(); if (what instanceof TwHook) twFalls(e, 'hook'); else if (what instanceof TwKnot) { if (K.net && K.net.gone === null && K.net.holes.length >= TW_TEARS[K.late ? 1 : 0]) { K.net.goes(); twLoses('net', e.x, e.y - 40); twFalls(e, 'net'); } } else if (what.kind !== 'root') twFalls(e, 'stitch');          // (a seam is one cane)
}

class TwFoot {                                         // where one has taken root. root: its hand has knocked it in there. over, under: one that sews, up out of the ground and down into it again, from the last place to this. side: which hand holds it
  constructor(e, x, y, kind = 'root', before = null, side = 0) {
    const [ring, comes] = TW_RINGS[kind] ?? [0, 0]; Object.assign(this, { wattle: 'foot', e, x: Math.round(x), y: Math.round(y), kind, before, side, way: ring ? 'comes' : 'holds', ms: 0, comes, strain: 0, told: false }); this.mark = ring ? vgRed(ssDisc(this.x, this.y, ring)) : null; bdAdd(this);
  }
  get high() { if (this.kind !== 'root') return 24; const [ax, ay] = this.start(); return bdHeld(Math.hypot(ax - this.x, ay - this.y + 11) * 0.3, 4, 44); }
  sortY() { return this.y; }
  start() { const b = this.before; return this.kind === 'root' || !b ? twHand(this.e, this.side) : [b.x, b.y - 11]; }
  from() { const b = this.before; return this.kind === 'root' || !b ? [this.e.x, this.e.y] : [b.x, b.y]; }
  is(way) { this.way = way; this.ms = 0; }
  aims() { return this.way === 'holds' && !this.e.scripted; }
  struck() { if (this.way !== 'holds' || this.e.scripted) return; this.is('cut'); this.mark = null; twBits(this.x, this.y - 6, 6, 1); cbLog('It was rotten there: the cane flies back'); twCuts(this.e, this); }
  goes() { if (this.way === 'comes' || this.way === 'holds') { this.is('cut'); this.told = true; this.mark = null; } }           // its hand has let it go
  strains(k) { this.strain = k; }
  pulled() {                                           // up it comes, all along
    if (this.way !== 'holds') return; this.is('pulled'); this.mark = null; twDust(this.x, this.y); twBits(this.x, this.y, 5, 2);
    const [fx, fy] = this.from(), dx = this.x - fx, dy = (this.y - fy) / SS_FLAT, long = Math.hypot(dx, dy) || 1, n = bdHeld(Math.round(long / 22), 1, 9);              // (to the left of it, and to the right)
    for (let i = 0; i < n; i++) { const u = (i + 0.5) / n, s = (i % 2 ? 0.55 : -0.55) * TW_UP / long, px = fx + dx * u - dy * s, py = fy + (dy * u + dx * s) * SS_FLAT; twBrier(px, py, Math.round((1 - u) * 110)); if (i % 2) twDust(px, py, i * 20); else twBits(px, py, 2, 2); }
  }
  update(step) {
    if (twStill(this.e)) return; this.ms += step; const { ms, mark: M } = this;
    if (this.way === 'comes') {
      M.fill = ms / this.comes; if (ms < this.comes) return; this.is('holds'); M.fill = 1; M.landed = cb.g; twHarms('stitch', (x, y) => M.holds(Math.round(x), Math.round(y)), this.x, this.y);
      for (let i = 0; i < 6; i++) { const [ux, uy] = ssToward(60 * i + 30 * Math.random()); twBrier(this.x + ux * 24, this.y + uy * 24, 15 * i); } twDust(this.x, this.y); twBits(this.x, this.y, 5, 2); vgShakes(2, 120);
    } else if (this.way === 'cut') { if (ms >= TW_FLIES_BACK && !this.told) { this.told = true; twSnaps(this.e, ...this.start()); } if (ms >= 290 && this.told) this.until = cb.g; } else if (this.way === 'pulled' && ms >= 260) this.until = cb.g;
  }
  off() { const k = this.way === 'pulled' ? 0.8 * (this.ms / 260) ** 2 : 0; return [Math.round((this.e.x - this.x) * k), Math.round((this.e.y - this.y) * k)]; }
  path() {
    if (this.kind === 'under') return []; const { ms, high } = this, a = this.start(), b = [this.x, this.y - 11], [ox, oy] = this.off();
    if (this.way === 'comes') return twArch(a, b, high * 1.15, 1 - (1 - bdHeld(ms / this.comes, 0, 1)) ** 1.6); if (this.way === 'pulled') return twArch(a, [b[0] + ox, b[1] + oy], 0); if (this.way === 'cut') return ms < TW_FLIES_BACK ? twWhips(a, b, ms / TW_FLIES_BACK) : [];
    return twArch(a, b, high * (1 + 0.22 * Math.exp(-ms / 160) * Math.cos(ms / 48)) * (1 - 0.94 * Math.min(1, this.strain * 1.6)));          // (it swings as it stands still)
  }
  floor(ctx) {
    const [ax, ay] = this.from(), [ox, oy] = this.off(), k = this.way === 'comes' ? bdHeld(this.ms / this.comes, 0, 1) : 1;
    if (this.kind === 'under') {                       // where it goes along under the ground, that breaks open
      if (this.way === 'cut') return; const y0 = this.before ? ay : ay + 6, dx = this.x - ax, dy = this.y - y0, n = Math.floor(Math.hypot(dx, dy) / 9); for (let i = 1; i <= Math.floor(n * k); i++) blit(ctx, TW_PIC.hole, i % 2 * 20, 0, 20, 12, Math.round(ax + dx * i / n) + i * 5 % 3 - 11, Math.round(y0 + dy * i / n) + i * 7 % 3 - 7);
    } else if (this.way !== 'cut') twShade(ctx, [ax, ay], [ax + (this.x - ax) * k + ox, ay + (this.y - ay) * k + oy]);
  }
  draw(ctx) {
    const t = cb.g, { ms, way } = this, [ox, oy] = this.off(), f = way === 'comes' ? -1 : way === 'pulled' ? 5 : way === 'cut' ? Math.min(8, 6 + Math.floor(ms / TW_STEP)) : ms < 2 * TW_STEP ? Math.floor(ms / TW_STEP) : this.strain > 0 ? 4 + Math.floor(t / TW_STEP) % 2 : 2 + Math.floor(t / 420) % 2;
    if (f >= 0) blit(ctx, TW_PIC.foot, f * 44, 0, 44, 40, this.x - 22 + ox, this.y - 30 + oy); twLays(ctx, this.path(), this.kind === 'root' ? [0, 1, 2] : [1, 1, 1], way === 'holds' && this.strain > 0 && Math.floor(t / 90) % 2 === 0);
  }
}

class TwHook {                                         // its thorns point back. Whoever pulls away from it is held; whoever goes back a little is free
  constructor(e, from, to) { Object.assign(this, { wattle: 'hook', e, from, to, x: from[0], y: from[1], way: 'flies', ms: 0, line: 0, sags: 0, pricked: 0 }); bdAdd(this); }
  sortY() { return this.way === 'has' ? Math.max(this.y, cb.hero.y) + 0.3 : this.y; }
  is(way) { this.way = way; this.ms = 0; }
  aims() { return this.way === 'stuck' && !this.e.scripted; }
  struck() { if (this.way !== 'stuck' || this.e.scripted) return; this.is('cut'); twBits(this.x, this.y - 6, 6, 0); twCuts(this.e, this); }
  goes() { if (['flies', 'has', 'stuck'].includes(this.way)) this.is('back'); }
  tears() {                                            // out of the ground, and back along the way that it came
    if (this.way !== 'stuck') return; const [x0, y0] = this.from, n = Math.max(2, Math.round(ssFar(x0, y0, this.x, this.y) / 20)); this.is('back');
    for (let i = 1; i <= n; i++) { const u = i / n, x = x0 + (this.x - x0) * u, y = y0 + (this.y - y0) * u, s = i % 2 ? 12 : -12, d = ssFar(x0, y0, this.x, this.y) || 1; twBrier(x - (this.y - y0) / SS_FLAT / d * s, y + (this.x - x0) / d * s * SS_FLAT, Math.round((1 - u) * 170)); if (i % 2) twDust(x, y, Math.round((1 - u) * 170)); } twBits(this.x, this.y, 6, 2);
  }
  update(step) {
    if (twStill(this.e)) return; this.ms += step; const { e, from, to, ms } = this, h = cb.hero, H = TW_HOOK;
    if (this.way === 'flies') {
      const long = ssFar(...from, ...to), gone = Math.min(long, ms * H.fast), k = gone / Math.max(1, long); this.x = from[0] + (to[0] - from[0]) * k; this.y = from[1] + (to[1] - from[1]) * k;
      if (ssFar(h.x, h.y, this.x, this.y) < H.lane && twHarms('hook', (x, y) => ssFar(x, y, this.x, this.y) < H.lane, ...from) === 'hurt') {
        this.is('has'); this.line = ssFar(h.x, h.y, e.x, e.y); h.knock = null; this.pricked = cb.g; for (const o of twOf().hooks) if (o !== this) o.goes(); if (twAct(e)?.st === 'flings') { twEnter(e, e.act, 'reels'); vgShakes(2, 120); cbLog('Its thorns point back. Who pulls away is held; who goes back a little is free'); }
      } else if (gone >= long) { this.is('stuck'); twDust(this.x, this.y); twBits(this.x, this.y, 4, 2); vgShakes(2, 120); }
    } else if (this.way === 'has') this.holds(h, step); else if (this.way !== 'stuck' && ms >= TW_FLIES_BACK) { if (this.way === 'cut') twSnaps(e, ...twHand(e)); this.until = cb.g; }
  }
  holds(h, step) {
    const e = this.e, H = TW_HOOK, d = ssFar(h.x, h.y, e.x, e.y); this.line -= H.reels * bdHeld(1 + (this.ms - H.waits) / 350, 1, 3) * step; this.x = h.x; this.y = h.y; this.sags = Math.max(0, this.line - d);
    if (this.sags > H.slack || d < TW_BODY[0] && this.sags > 4) { this.goes(); twLoses('snap', ...twHand(e)); twFalls(e, 'hook'); cbLog('You are free, and it pulls at nobody'); return; }                 // he has gone back to it, a little: nothing holds him now, and nothing holds it
    if (d > this.line) {
      const [ux, uy] = [(e.x - h.x) / d, (e.y - h.y) / d], by = d - this.line; if (by > 3) h.slide = null; cbClampMove(h, h.x + ux * by, h.y + uy * by, (x, y) => blocked(x, y, 4));
      if (h.moving && cb.move[0] * ux + cb.move[1] * uy < -0.1 && cb.g - this.pricked >= H.pricks && twHarms('thorn', () => true, h.x - ux * 6, h.y - uy * 6)) this.pricked = cb.g;                       // they go in deeper
    }
    if (this.line <= H.catches) { this.goes(); twHarms('thrown', () => true, e.x, e.y); vgShakes(4, 220); if (twAct(e)?.st === 'reels') { twEnter(e, e.act, 'pulls'); e.act.did = true; } }
  }
  floor(ctx) { if (this.way !== 'cut' && this.way !== 'back') twShade(ctx, [this.e.x, this.e.y], [this.x, this.y]); }
  draw(ctx) {
    const { way, ms } = this, a = twHand(this.e), blinks = Math.floor(cb.g / 90) % 2 === 0; let deg = Math.atan2(this.to[1] - this.from[1], this.to[0] - this.from[0]), at = [this.x, this.y - TW_HOOK.up], path, red = false;
    if (way === 'flies') path = twArch(a, at, 5 * Math.sin(ms / 30)); else if (way === 'has') { at = [this.x, this.y - 16]; deg = Math.atan2(this.y - this.e.y, this.x - this.e.x); red = this.sags <= 0.5 && blinks; path = twArch(a, at, -Math.min(16, this.sags * 0.9)); }
    else if (way === 'stuck') { at = [this.x + Math.round(Math.sin(ms / 28)), this.y - 4]; red = blinks; path = twArch(a, at, 0); } else { const k = Math.min(1, ms / TW_FLIES_BACK); path = twWhips(a, [this.x, this.y], k); at = [this.x + (a[0] - this.x) * k * k, this.y + (a[1] - this.y) * k * k]; }
    twLays(ctx, path, [0, 1, 2], red); blit(ctx, TW_PIC.hook, (Math.round(deg * 8 / Math.PI) + 16) % 16 * 65, 0, 65, 65, Math.round(at[0]) - 32, Math.round(at[1]) - 32);
  }
}

class TwKnot {                                         // (y0: where it was tied; the net is hauled in, and it goes along)
  constructor(net, x, y0) { Object.assign(this, { wattle: 'knot', net, x, y0, y: y0, late: Math.round(ssFar(x, Math.min(y0, 290), net.e.x, net.e.y) * 1.55), ms: 0, cut: false, gone: false, seen: false }); bdAdd(this); }
  sortY() { return this.y; }
  aims() { return this.seen && !this.cut && !this.gone && this.y < CB.H - 6 && !this.net.e.scripted; }
  struck() { if (!this.aims() || this.net.cutAt === cb.g) return; this.net.cutAt = cb.g; this.cut = true; this.ms = 0; twBits(this.x, this.y - 4, 5, 1); this.net.holes.push([this.x, this.y0]); twCuts(this.net.e, this); }
  goes() { if (this.gone) return; this.gone = true; if (!this.cut) this.ms = 0; }
  update(step) {
    this.ms += step; this.y = Math.round(this.y0 - this.net.off); if (this.cut || this.gone) { if (this.gone && this.ms > 3 * TW_STEP) this.until = cb.g; } else if (this.y < TW_NET.top + 16) this.goes(); else if (!this.seen && this.ms >= this.late) { this.seen = true; if (this.y < CB.H) twBits(this.x, this.y, 2, 2); }          // (up there it is in its hands already)
  }
  draw(ctx) { const f = this.cut || this.gone ? 4 + Math.floor(this.ms / TW_STEP) : this.net.fill > 0 ? 2 + Math.floor(cb.g / TW_STEP) % 2 : Math.floor(cb.g / 380) % 2; if (this.seen && f <= 6 && this.y < CB.H + 20) blit(ctx, TW_PIC.knot, f * 32, 0, 32, 26, this.x - 16, this.y - 16); }
}
class TwNet {                                          // they go all over the ground. Where a knot is cut there is a hole in it, so wide; and with so many cut it tears. It is hauled in, and all that is in it goes along, the holes too
  constructor(e) {
    Object.assign(this, { wattle: 'net', e, knots: [], ways: [], top: [], holes: [], ms: 0, fill: 0, off: 0, slid: 0, gone: null, at: -1, key: '', ground: true }); bdAdd(this);
    TW_NET.rows.forEach((y, j) => { for (let i = 0; i < 12 - j % 2; i++) this.knots.push(new TwKnot(this, CB.L + 20 + 45 * i + 22 * (j % 2), y)); }); const Q = this.knots; for (let a = 0; a < Q.length; a++) for (let b = a + 1; b < Q.length; b++) if (Math.hypot(Q[a].x - Q[b].x, Q[a].y0 - Q[b].y0) < 50) this.ways.push([a, b]); this.held();
  }
  held() { const y = TW_NET.rows[Math.round(this.slid / TW_NET.haul)], near = this.knots.map((_, i) => i).filter(i => this.knots[i].y0 === y).sort((a, b) => Math.abs(this.knots[a].x - this.e.x) - Math.abs(this.knots[b].x - this.e.x)); this.top = near.slice(0, 3).map(i => [-1, i]); }          // (the three nearest go to its hand)
  holds(x, y) { return y >= TW_NET.top && !this.holes.some(([hx, hy]) => ssFar(x, y, hx, hy - this.off) <= TW_NET.hole); }
  slides() { this.slid += TW_NET.haul; this.fill = 0; this.held(); }
  goes() { if (this.gone !== null) return; this.gone = this.ms; for (const k of this.knots) k.goes(); }
  update(step) { if (twStill(this.e)) return; this.ms += step; this.off = Math.min(this.slid, this.off + TW_NET.haul * step / TW_NET.slides); if (this.gone !== null && this.ms - this.gone > 3 * TW_STEP) { this.until = cb.g; const K = twOf(); if (K.net === this) K.net = null; } }
  red(ctx) {                                           // what it takes along when it is pulled: all of the ground but its holes. It fills from above, where it is held
    if (this.fill <= 0 || this.gone !== null) return; const k = Math.ceil(this.fill * 4) / 4, key = [k, this.holes.length, Math.round(this.off)].join('.'), L = CB.L, p = glPad('tw-red', CB.W, 200);
    if (this.key !== key) {
      this.key = key; const W = CB.W, d = this.pad ??= p.createImageData(W, 200), px = this.px ??= new Uint32Array(d.data.buffer), red = lcHue(0.894, 0.188, 0.298); px.fill(0);
      for (let y = 0, i = 0; y < 200; y++) for (let x = 0; x < W; x++, i++) { let edge = 100; for (const [hx, hy] of this.holes) edge = Math.min(edge, ssFar(L + x + 0.5, y + TW_NET.top + 0.5, hx, hy - this.off) - TW_NET.hole); if (edge > 0 && (edge < 2.6 || y < 2 || y < 200 * k && (x + y) % 2 === 0)) px[i] = red; }
    }
    p.putImageData(this.pad, 0, 0); ctx.drawImage(p.canvas, L, TW_NET.top);
  }
  draw(ctx) {                                          // (all of its canes on a sheet of their own, laid anew fifteen times a second)
    if (this.gone !== null && this.ms - this.gone > 240) return; const t = Math.floor(this.ms / 66); if (this.at !== t) {
      this.at = t; const p = this.sheet = glStage('tw-net'), hand = twHand(this.e), Q = this.knots, u = this.gone === null ? 0 : ((this.ms - this.gone) / 240) ** 2, tight = this.fill > 0 && this.gone === null && Math.floor(cb.g / 90) % 2 === 0;
      if (u < 1) for (const [i, j] of [...this.ways, ...this.top]) {
        const a = i < 0 ? null : Q[i], b = Q[j], k = bdHeld((this.ms - b.late + 170) / 170, 0, 1); if (b.cut || a?.cut || k <= 0 || this.gone === null && (b.gone || a?.gone) || b.y > CB.H + 24 && (!a || a.y > CB.H)) continue; const drawn = ([x, y]) => [x + (hand[0] - x) * u, y + (hand[1] - y) * u];
        twLays(p, twArch(drawn(a ? [a.x, a.y - 4] : hand), drawn([b.x, b.y - 4]), (a ? 4 : 12) * (1 - this.fill), k), a ? [2, 2, 2] : [1, 1, 2], tight);
      }
    }
    glLay(ctx, this.sheet);
  }
}

// ---- the wall: trees, plaited into each other, taller than a castle; and on it an elf who has stood there for seventy years, and looked out
function twWalls(e, step) {                            // it comes on, or goes back, its gate with it; and nobody stands in it
  const K = twOf(), W = K.wall, h = cb.hero, slides = W.ms < W.takes; if (slides) { W.ms = Math.min(W.takes, W.ms + step); W.y = Math.round(W.from + (W.to - W.from) * vgEased(W.ms / W.takes)); } if (TW_SHUT.includes(twAct(e)?.st)) { e.x = TW_GAP; e.y = W.y + 4; }
  const by = W.y + TW_NEAR - h.y; if (by <= 0 || h.held) return; if (twOpened(h.x)) { if (by > TW_NEAR + 2 && W.walks) twThrough(e); return; } h.y += by; if (h.slide) h.slide = null; if (W.walks && slides && W.to > W.from) twHarms('step', () => true, h.x, h.y - 12);
}
function twComesOn(by, ms) { const W = twOf().wall; Object.assign(W, { from: W.y, to: Math.max(TW_HOME, W.y + by), ms: 0, takes: ms }); }
function twRots(i) { const W = twOf().wall; if (W.rotten >= 0) W.parts[W.rotten] = TW_MISSING; W.rotten = i; if (i >= 0) W.parts[i] = TW_ROTTEN; }
function twSpot() {                                    // where it is rotten. It is struck anywhere along its foot
  const W = twOf().wall, o = { wattle: 'spot', x: 0, y: 0, first: true, near: x => ({ x: bdHeld(x, o.x - 16, o.x + 16), y: W.y }), aims: () => W.rotten >= 0 && W.parts[W.rotten] < TW_OPENED && !twIt()?.scripted };
  o.update = () => { o.x = twMiddle(Math.max(0, W.rotten)); o.y = W.y; }; o.struck = () => { if (!o.aims()) return; W.parts[W.rotten]++; W.shakes = cb.g; twBits(bdHeld(cb.hero.x, o.x - 12, o.x + 12), W.y - 12, 8, 1); const open = W.parts[W.rotten] === TW_OPENED; vgShakes(open ? 3 : 2, open ? 220 : 120); if (open) cbLog('It is open: let it walk over you'); }; return bdAdd(o);
}
function twThrough(e) {                                // he has gone through where it was rotten: the wall is behind him, and falls
  const K = twOf(), W = K.wall; if (!['gate', 'presses'].includes(twAct(e)?.st)) return; K.hit = cb.g + 500; const y = W.y, g0 = cb.g; for (let i = 0; i < 20; i++) { twDust(CB.L + 14 + i * 26.5, y + 3 + i * 5 % 7); twBits(CB.L + 14 + i * 26.5, y - 24, 3, i % 3); }
  bdAdd({ wattle: 'heap', y, until: g0 + 1000, draw: ctx => { const f = Math.min(3, Math.floor((cb.g - g0) / 125)); if (f < 3 || Math.floor(cb.g / 70) % 2 === 0) blit(ctx, TW_PIC.wall, 0, (TW_FALLS + f) * 92, 800, 92, -280, y - 84); } });                 // to pieces, where it stands; and at home it grows again, from below
  const G = K.guard; G.from = [212, y - 50]; G.does('leaps'); W.walks = false; twRots(-1); Object.assign(W, { y: TW_HOME, from: TW_HOME, to: TW_HOME, ms: 0, takes: 0, grown: cb.g }); vgShakes(6, 520); cbLog('Through, and it falls behind you'); twLoses('wall', e.x, e.y - 40); twFalls(e, 'wall');
}
function twDrawsWall(ctx, e) {
  const W = twOf().wall, t = cb.g, jolt = t - W.shakes < 160 ? Math.floor(t / 40) % 3 - 1 : 0, piece = (row, x0, x1, off = 0) => blit(ctx, TW_PIC.wall, x0 + 280, row * 92, x1 - x0, 92, x0 + off, W.y - 84), grows = TW_FALLS + 3 - Math.floor((t - W.grown) / 130);
  if (W.whole) { piece(0, -280, 520, jolt); return; } if (grows >= TW_FALLS) { piece(grows, -280, 520); return; }          // (it goes on to both sides as far as one can see)
  if (W.flowers === null && !e.dead && !['stands', 'home', ...TW_SHUT].includes(twAct(e)?.st)) for (const [a, b] of [[[80, -26], [160, -7]], [[160, -29], [80, -6]]]) twLays(ctx, twArch([a[0], W.y + a[1]], [b[0], W.y + b[1]], -5), [1, 2, 1]);           // nobody gets through there, either: what is left of it has closed over the way
  for (const [x0, x1] of [[-280, TW_SECTIONS[0][0]], [84, 156], [TW_SECTIONS.at(-1)[1], 520]]) piece(TW_MISSING, x0, x1); TW_SECTIONS.forEach(([x0, x1], i) => piece(W.parts[i], x0, x1, i === W.rotten ? jolt : 0)); if (W.flowers !== null) for (let x = -151; x < 390; x += 3) if (Math.abs(x - 118.5) + (x + 280) * 7 % 23 < (t - W.flowers) * 0.24) piece(TW_FLOWERS, x, x + 3);          // and from its gate on it comes out in flower
}
function twGuard() {
  const W = twOf().wall, G = { wattle: 'guard', part: 'stands', since: 0, mark: [0, 0], from: [212, 38], x: 212, y: 38, sortY: () => W.y + 0.1 };
  G.does = what => { if (G.part !== what) { G.part = what; G.since = cb.g; } }; G.shoots = (x, y) => { G.mark = [x, y]; G.does('draws'); };
  G.draw = ctx => {
    const t = cb.g, ms = t - G.since; let f = Math.floor(t / 900) % 2; G.x = 212; G.y = W.y - 50;
    if (G.part === 'holds') f = 2 + Math.floor(t / 120) % 2; else if (G.part === 'draws') { f = ms < 160 ? 4 : 5; if (ms >= 460) { twArrow(G.x - 12, G.y - 14, ...G.mark); G.does('loosed'); } } else if (G.part === 'loosed') { f = 6; if (ms >= 400) G.does('holds'); } else if (G.part === 'bows') f = ms < 260 ? 7 : 8;
    else if (G.part === 'leaps') { const k = Math.min(1, ms / 460); f = 9; G.x = Math.round(G.from[0] + (G.x - G.from[0]) * k); G.y = Math.round(G.from[1] + (G.y - G.from[1]) * k - 110 * k * (1 - k)); if (k >= 1) G.does('stands'); } blit(ctx, TW_PIC.guard, f * 36, 0, 36, 44, G.x - 18, G.y - 38);
  }; return bdAdd(G);
}
function twArrow(x0, y0, x1, y1) {                     // silver. It sticks where the wall is rotten, and goes along with it
  const W = twOf().wall, g0 = cb.g, up = y1 - W.y, o = { wattle: 'arrow', x: x1, over: true, update: () => { if (W.rotten < 0 || W.parts[W.rotten] >= TW_OPENED) o.until = cb.g; } };
  o.draw = ctx => {
    const ms = cb.g - g0, k = ms / 260, y = W.y + up; if (k >= 1) { blit(ctx, TW_PIC.arrow, Math.min(2, Math.floor(ms / 110) % 9) * 18, 0, 18, 18, Math.round(x1) - 4, Math.round(y) - 14); return; }
    const [ux, uy] = bdUnit(x1 - x0, y - y0), x = x0 + (x1 - x0) * k, q = y0 + (y - y0) * k; for (let i = 0; i < 13; i++) { ctx.fillStyle = i < 5 ? '#faffff' : '#96cee8'; ctx.fillRect(Math.round(x - ux * i), Math.round(q - uy * i), 1, i < 5 ? 2 : 1); }
  }; return bdAdd(o);
}

// ---- small things
function twDust(x, y, late = 0) { if (late) cbAt(cb.g + late, () => twDust(x, y)); else ssOnce('dust', 44, 30, 22, 22, 5, 0, 75, x, y, false, TW_PIC.dust); }
function twBrier(x, y, late = 0) { if (late > 8) { cbAt(cb.g + late, () => twBrier(x, y)); return; } if (y < CB.H + 14) ssOnce('brier', 64, 60, 32, 48, 8, Math.floor(Math.random() * 3), 64, x, y, false, TW_PIC.brier); }          // thorns: up out of the ground, and down again
function twBriers(x, y, R, rows, holds = null) { for (const [q, n, late] of rows) for (let i = 0, turn = Math.random(); i < n; i++) { const [ux, uy] = ssToward(360 * (i + turn) / n), px = x + ux * R * q, py = y + uy * R * q; if (!holds || holds(Math.round(px), Math.round(py))) twBrier(px, py, late + Math.random() * 30); } }          // in rings round there: how far out, how many, ms later
function twSlams(e, M, x, y, R, move) {                // that is where the gate has come down
  const both = R > TW_KNOCK.plant; M.fill = 1; M.landed = cb.g; vgShakes(both ? 6 : 4, both ? 340 : 220); twHarms(move, (px, py) => M.holds(Math.round(px), Math.round(py)), x, y - 1); twBriers(x, y, R, both ? [[0.28, 5, 0], [0.56, 10, 30], [0.86, 15, 60]] : [[0.36, 5, 0], [0.82, 10, 30]]);
  ssOnce('crack', 208, 112, 104, 56, 4, both ? 1 : 0, 260, x, y, true, TW_PIC.crack); for (let i = 0; i < (both ? 8 : 5); i++) { const [ux, uy] = ssToward(360 * (i + 0.5) / (both ? 8 : 5)); twDust(x + ux * R * 0.7, y + uy * R * 0.7, i * 14); } twBits(x, y - 4, both ? 12 : 7, 2); twBits(x, y - 8, 5, 0);
}
function twBits(x, y, n, row) {                        // splinters of cane (0), rot (1), or earth (2)
  const g0 = cb.g, bits = Array.from({ length: n }, (_, i) => { const [ux, uy] = ssToward(360 * (i + Math.random()) / n), v = 16 + Math.random() * 30; return { vx: ux * v, vy: uy * v, up: 60 + Math.random() * 60, turn: Math.floor(Math.random() * 4) }; });
  bdAdd({ wattle: 'bits', over: true, until: g0 + 500, draw: ctx => { const s = (cb.g - g0) / 1000; for (const b of bits) { const z = b.up * s - 240 * s * s; if (z >= 0) blit(ctx, TW_PIC.bit, (b.turn + Math.floor(s * 12)) % 4 * 8, row * 8, 8, 8, Math.round(x + b.vx * s) - 4, Math.round(y + b.vy * s - z) - 4); } } });
}
const TW_SONG = [0, 0, 0, 0, 3, 1, 2, 1, 3, 1, 2, 1, 0, 0, 0, 0];
function twBird(x0, y0, x1, y1, beat) {                // a nightingale. For seventy years there was only the one in the gate; now the others come, sit down on it, and answer her. beat: where it is in its song
  const g0 = cb.g; bdAdd({ wattle: 'bird', sortY: () => 93, draw: ctx => {
    const ms = cb.g - g0, k = Math.min(1, ms / 900), u = 1 - (1 - k) ** 2, f = k < 1 ? Math.floor(ms / 60) % 4 : 4 + TW_SONG[(Math.floor(ms / 125) + beat) % TW_SONG.length];
    blit(ctx, TW_PIC.bird, f * 18, x1 < x0 ? 14 : 0, 18, 14, Math.round(x0 + (x1 - x0) * u) - 9, Math.round(y0 + (y1 - y0) * u + (k < 1 ? 3 * Math.sin(ms / 90) : 0)) - 12);
  } });
}
function twSays(x, y, text, who = TW_ITS, holds = 900) {                // it comes letter by letter, stands there, and goes as it came
  for (const o of cb.objs) if (o.wattle === 'words') o.until = cb.g; let w = 0; const at = [...text].map(c => { const q = w; w += c === ' ' ? 4 : TW_LONG[TW_LETTERS.indexOf(c)] + 2; return q; }), g0 = cb.g, n = text.length, x0 = Math.round(bdHeld(x - w / 2, CB.L + 6, CB.R - 6 - w)), y0 = Math.round(Math.max(16, y));
  bdAdd({ wattle: 'words', text, over: true, until: g0 + n * 90 + holds, draw: ctx => { for (let i = 0; i < n; i++) { const ms = cb.g - g0 - i * 45; if (ms >= 0 && ms <= holds + n * 45 && text[i] !== ' ') blit(ctx, TW_PIC.word, TW_LETTERS.indexOf(text[i]) * 12, who * 14, 12, 14, x0 + at[i] - 2, y0 + (ms < 60 ? 2 : 0)); } } });
}

// ---- how it goes on
function twStart(e, A) {
  const K = twOf(), a = e.act = { kind: 'wattle', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true }; if (!K.on) { twBegins(e, a); return; }
  if (!K.late && e.phase > 1) { K.late = true; K.turn = 0; } if (twShutsOut(e, TW_PATIENT / 2)) return; const turns = TW_TURNS[K.late ? 1 : 0], id = turns[K.turn++ % turns.length]; a.A = twMove(id);
  Object.assign(K, { knocked: 0, pulls: 0, sewn: 0, threads: [[], []], hooks: [], strip: null, hop: null, marks: '' }); twEnter(e, a, { root: 'raises', hook: 'aims', stitch: 'lifts', net: 'lifts', wall: 'goes' }[id]); if (id === 'root') twTells(e, TW_KNOCK.arm, TW_KNOCK.ring); else if (id === 'hook') twAims(true); else if (id !== 'wall') twDigsIn(e, id === 'net');
}
function twEnter(e, a, st) { a.st = st; a.g0 = cb.g; a.did = false; e.since = cb.g; e.outside = ['waits', 'tears'].includes(st); e.away = st === 'waits'; if (!TW_WALKS.includes(st)) twOf().gait = null; }
function twInto(e, st, id = 'root') { const a = twAct(e) ?? (e.act = { kind: 'wattle', A: twMove(id), g0: cb.g, hit: Infinity, x: e.x, y: e.y, struck: true }); a.end = Infinity; a.rest = undefined; twEnter(e, a, st); }         // whatever it was about to do
function twRests(e, a, ms = BOSSES[e.boss].rest[twOf().late ? 1 : 0]) { const K = twOf(); K.mark = K.band = K.spear = K.hop = null; K.marks = ''; K.inIt = false; e.before = 0; a.end = cb.g; a.rest = ms; }
function twClears(e) { const K = twOf(); K.mark = K.band = K.spear = K.hop = null; K.marks = ''; K.inIt = false; e.before = 0; for (const f of twFeet()) f.goes(); for (const o of K.hooks) o.goes(); K.net?.goes(); for (const o of cb.objs) if (o.wattle === 'arrow') o.until = cb.g; }          // it lets go of all it has
function twFalls(e, why) { const K = twOf(); if (e.dead || e.scripted) return; twClears(e); K.why = why; K.lies = TW_LIES[why]; K.near = cb.g; vgShakes(3, 200); twInto(e, 'falls'); cbLog({ root: 'Nothing left to pull at', hook: 'Nobody at the other end', stitch: 'It was one cane, all of it', net: 'The net tears', wall: 'The wall falls' }[why].padEnd(24) + ' · on its back: strike'); }
function twBegins(e, a) {                              // a wall, and a guard on top of it, and nobody in it. (A road has no columns)
  const K = twOf(); K.on = true; e.x = TW_GAP; e.y = TW_HOME + 4; e.aim = 90; ssTurned(e); PILLARS.length = 0; bdAdd({ wattle: 'wall', sortY: () => K.wall.y, draw: ctx => twDrawsWall(ctx, e) }); K.guard = twGuard(); twSpot(); bdAdd({ wattle: 'air', ground: true, update: step => twLives(e, step) }); twEnter(e, a, 'waits');
}
function twShutsOut(e, ms) {                           // he has been standing so near to it for so long
  const K = twOf(), h = cb.hero, t = cb.g; if (ssFar(h.x, h.y, e.x, e.y) > TW_NEARS || h.y < e.y - 6) { K.near = t; return false; } if (t - K.near < ms || t - K.shut < TW_AGAIN) return false; K.shut = t; K.shuts = 0; ssLooks(e); twInto(e, 'opens', 'enter'); e.act.A = twMove('enter');
  twOpens(e, e.x, e.y); twSays(e.x, e.y - 112, 'NONE ENTER...', TW_ITS, 700); return true;
}
function twOpens(e, x, y) {                            // all that is before it there, but not at its very feet
  const h = cb.hero, aim = e.aim = ssSees(h.x - x, h.y - y), R = TW_REACH, off = (px, py) => ssFar(x, y, px, py); twOf().mark = vgRed(avMark([x - R, y - R * SS_FLAT, x + R, y + R * SS_FLAT], (px, py) => { const d = off(px, py); return d > TW_INSIDE && d <= R && Math.abs(angDiff(vgWay(px - x, py - y), aim)) <= TW_SWEEP; }, (px, py, k) => off(px, py) <= TW_INSIDE + (R - TW_INSIDE) * k));
}
function twTells(e, arm, R, ahead = 200) {             // where the gate will come down: on him, as far as it gets; and its feet so far before that. One sees it at once
  const K = twOf(), Q = TW_KNOCK, [hx, hy] = bdAhead(cb.hero, ahead), d = ssFar(e.x, e.y, hx, hy), [ux, uy] = d > 1 ? [(hx - e.x) / d, (hy - e.y) / d] : [0, SS_FLAT], far = Math.min(d, Q.hop + arm) - arm, to = twKept(e.x + ux * far, e.y + uy * far, Q.stands);
  const [x, y] = K.goal = [Math.round(to[0] + ux * arm), Math.round(to[1] + uy * arm)]; K.hop = { from: [e.x, e.y], to }; if (K.mark) K.band = K.mark; K.mark = vgRed(ssDisc(x, y, R)); e.aim = ssSees(ux, uy);
}
function twDigsIn(e, home) {                           // both hands, before its feet; home: for that it jumps back to where it stands in the way
  const K = twOf(), h = cb.hero, to = home ? [bdHeld(e.x, ...TW_ROOM), TW_LINE] : [e.x, e.y]; e.aim = ssSees(h.x - to[0], Math.max(8, h.y - to[1])); const [ux, uy] = ssToward(e.aim), [x, y] = K.goal = [Math.round(to[0] + ux * TW_KNOCK.front), Math.round(to[1] + uy * TW_KNOCK.front)]; K.hop = { from: [e.x, e.y], to }; K.mark = vgRed(ssDisc(x, y, TW_KNOCK.plant));
}
function twHops(e, k) { const H = twOf().hop; if (!H) return; k = bdHeld(k, 0, 1); e.x = H.from[0] + (H.to[0] - H.from[0]) * k; e.y = H.from[1] + (H.to[1] - H.from[1]) * k; }
function twStrides(e, dx, dy) {                        // its steps go with its way: ahead, or to its side
  const K = twOf(), [ux, uy] = uv((e.view ?? 2) * 45), gy = dy / SS_FLAT, fore = dx * ux + gy * uy, aside = dx * uy - gy * ux, act = Math.abs(fore) >= Math.abs(aside) ? 'walk' : 'side'; if (K.gait !== act && (!K.gait || gbStood(e))) K.gait = act; K.strode += K.gait === 'walk' ? fore : aside;
}
function twGoes(e, x, y, px) {                         // so many px nearer to there. True: it is there
  const d = Math.hypot(x - e.x, y - e.y), k = d <= px ? 1 : px / d, dx = (x - e.x) * k, dy = (y - e.y) * k; e.x += dx; e.y += dy; twOf().fast = px > 0; if (d > 0.01) twStrides(e, dx, dy); return d <= px;
}
function twKeeps(e, h, step) {                         // it stands in the way. Wherever he goes, there it is, as a goalkeeper: to the side, or backwards, never with its back to him
  const K = twOf(), off = bdHeld(h.x, ...TW_ROOM) - e.x; e.y += bdHeld(TW_LINE - e.y, -TW_FOLLOWS * step, TW_FOLLOWS * step); if (Math.abs(off) > (K.gait ? 1 : 7)) { const dx = bdHeld(off, -TW_FOLLOWS * step, TW_FOLLOWS * step); e.x += dx; K.fast = false; twStrides(e, dx, 0); } else if (K.gait && gbStood(e)) { K.gait = null; e.since = cb.g; }
}
function twRoots(e) { const K = twOf(), [x, y] = twKept(...K.goal); new TwFoot(e, x, y, 'root', null, K.knocked % 2 ? -1 : 1); }          // there it has grown in
function twSews(e, a) {                                // up out of the ground, and down into it again, and always after him; with two threads the other one goes where he is going
  const K = twOf(), h = cb.hero, i = K.late ? K.sewn % 2 : 0, seam = K.threads[i], last = seam.at(-1) ?? null, { x, y } = last ?? e, [mx, my] = last ? [60, 40] : [180, 116], [hx, hy] = bdAhead(h, i ? 900 : 380); let tx = (hx - x) / mx, ty = (hy - y) / my, d = Math.hypot(tx, ty); if (d < 0.05) [tx, ty, d] = [i ? 1 : 0, i ? 0 : 1, 1]; const k = bdHeld(d, 0.6, 1) / d;
  twEnter(e, a, 'sews'); const f = new TwFoot(e, ...twKept(x + tx * k * mx, y + ty * k * my), seam.length % 2 ? 'over' : 'under', last, K.late ? i ? -1 : 1 : 0); if (!last) { f.comes = 700 + Math.max(0, Math.hypot(f.x - x, f.y - y) - 120) * 4.75; a.g0 += f.comes - TW_RINGS.over[1]; } K.sewn++; seam.push(f);                       // (it has a way to go)
}
function twAims(aims) {                                // through him, and to both sides of him, as far as there is room. Dotted, as long as it only looks
  const K = twOf(), e = twIt(), h = cb.hero, x0 = Math.round(e.x), y0 = Math.round(e.y + 2), fill = K.mark?.fill ?? 0;
  if (aims) {
    const deg = Math.round(vgWay(h.x - x0, h.y - y0) / 2) * 2, key = 'aims ' + deg; if (K.marks === key) return; K.marks = key; e.aim = glDir(deg) * 45;
    K.goals = TW_PRONGS[K.late ? 1 : 0].map(off => { const [ux, uy] = ssToward(deg + off); let to = null; for (let i = 1; i < 130; i++) { const x = x0 + ux * i * 4, y = y0 + uy * i * 4; if (x < CB.L + 12 || x > CB.R - 12 || y < 98 || y > 296) break; to = [Math.round(x), Math.round(y)]; } return to; }).filter(to => to && ssFar(x0, y0, ...to) > 60);
    K.mark = { aims: true, fill, landed: null, holds: () => false, draw: ctx => { ctx.fillStyle = VG_RED; for (const [bx, by] of K.goals) { const n = Math.hypot(bx - x0, by - y0); for (let i = 0; i < n; i++) if (i % 6 < 3) ctx.fillRect(Math.round(x0 + (bx - x0) * i / n), Math.round(y0 + (by - y0) * i / n), 1, 1); } } };
  } else { twBands(K.goals.map(to => [x0, y0, ...to]), TW_HOOK.lane, x0, y0); K.strip = K.mark; }
}
function twBands(ways, half, ox, oy) {                 // all of these strips, from where to where, as one red area. It goes red from there outward
  const K = twOf(), key = ways.map(q => q.map(Math.round)).join(';'); if (K.marks === key) return; K.marks = key; const X = STAGE.X, W = STAGE.W, H = CB.H, is = new Uint8Array(W * H); let [l, t, r, b, most] = [1e9, 1e9, -1e9, -1e9, 1];
  for (const [x, y, gx, gy] of ways) {
    const dx = gx - x, dy = (gy - y) / SS_FLAT, len2 = dx * dx + dy * dy || 1, x0 = Math.max(X, Math.floor(Math.min(x, gx) - half)), x1 = Math.min(X + W - 1, Math.ceil(Math.max(x, gx) + half)), y0 = Math.max(0, Math.floor(Math.min(y, gy) - half / 2)), y1 = Math.min(H - 1, Math.ceil(Math.max(y, gy) + half / 2)); [l, t, r, b] = [Math.min(l, x0), Math.min(t, y0), Math.max(r, x1), Math.max(b, y1)]; most = Math.max(most, ssFar(ox, oy, gx, gy) + half);
    for (let py = y0; py <= y1; py++) { const vy = (py - y) / SS_FLAT; for (let px = x0, i = py * W + x0 - X; px <= x1; px++, i++) { const vx = px - x, u = Math.min(1, Math.max(0, (vx * dx + vy * dy) / len2)), qx = vx - dx * u, qy = vy - dy * u; if (qx * qx + qy * qy <= half * half) is[i] = 1; } }
  }
  const fill = K.mark?.fill ?? 0; K.mark = ways.length ? Object.assign(vgRed(avMark([l, t, r, b], (x, y) => x >= X && x < X + W && y >= 0 && y < H && is[y * W + x - X] === 1, (x, y, k) => ssFar(ox, oy, x, y) <= most * k)), { fill }) : null;
}
function twSpears(i, y0) {                             // canes shoot out from under it, as far as there is ground: one at him, and one to either side of him; and the next time none at him
  const K = twOf(), W = K.wall, x = cb.hero.x, half = TW_WALL.half, open = W.rotten >= 0 && W.parts[W.rotten] === TW_OPENED ? twMiddle(W.rotten) : null, xs = K.spears = (i % 2 ? [-192, -96, 0, 96, 192] : [-240, -144, -48, 48, 144, 240]).map(d => Math.round(x + d)).filter(c => c > CB.L + 10 && c < CB.R - 10 && !(open !== null && Math.abs(c - open) < half + TW_THROUGH + 4));
  K.spear = xs.length ? vgRed(avMark([Math.max(CB.L, Math.min(...xs) - half), y0, Math.min(CB.R - 1, Math.max(...xs) + half), 303], (px, py) => py >= y0 && px >= CB.L && px < CB.R && xs.some(c => Math.abs(px - c) <= half), (px, py, q) => py <= y0 + (303 - y0) * q)) : null;
}
function twMarks(y0, y1, k) {                          // all that the wall is about to walk over; not where it is open
  const K = twOf(), W = K.wall, gap = W.rotten >= 0 && W.parts[W.rotten] === TW_OPENED ? twMiddle(W.rotten) : null, key = [y0, y1, gap].join(), band = (x0, x1) => vgRed(avMark([x0, y0, x1, y1], (x, y) => x >= x0 && x <= x1 && y >= y0 && y <= y1, (x, y, q) => x <= x0 + (x1 - x0) * q));
  if (K.marks !== key) { K.marks = key; K.mark = band(CB.L, gap === null ? CB.R - 1 : gap - TW_THROUGH - 1); K.band = gap === null ? null : band(gap + TW_THROUGH + 1, CB.R - 1); } K.mark.fill = k; if (K.band) K.band.fill = k;
}
const twLands = () => { const K = twOf(); for (const M of [K.mark, K.band, K.spear]) if (M) { M.fill = 1; M.landed = cb.g; } K.marks = ''; };
function twStepOn(e, step) {                           // one step of a move; at its end it rests (gbStep)
  const a = e.act, K = twOf(), h = cb.hero, W = K.wall, ms = cb.g - a.g0, all = a.st === 'bare' ? K.lies : TW_OWN[a.st][0], k = bdHeld(ms / all, 0, 1), over = ms >= all, next = st => twEnter(e, a, st), down = () => { e.aim = 90; return e.view === 2; };
  const lands = (at, fn) => { if (!a.did && ms >= at) { a.did = true; fn(); } }, before = px => { const [ux, uy] = ssToward((e.view ?? 2) * 45); return [e.x + ux * px, e.y + uy * px]; }, on = M => (x, y) => M.holds(Math.round(x), Math.round(y));
  switch (a.st) {
    case 'waits':                                      // something stirs in there
      if (ms > 350 && cb.g >= K.stirs) { K.stirs = cb.g + 130; W.shakes = cb.g; vgShakes(1, 100); twBits(TW_GAP + Math.random() * 60 - 30, TW_HOME - 12, 2, 1); } if (!over) break;
      W.whole = false; K.guard.does('holds'); for (let i = 0; i < 6; i++) { twDust(75 + i * 18, TW_HOME + 4 + i % 2 * 4); twBits(75 + i * 18, TW_HOME - 30, 4, i % 3); } vgShakes(5, 420); twSays(TW_GAP, 150, 'NONE ENTER...'); next('tears'); break;
    case 'tears': if (over) next('enters'); break;
    case 'enters': case 'returns': ssLooks(e); if (twGoes(e, bdHeld(e.x, ...TW_ROOM), TW_LINE, (a.st === 'enters' ? TW_ENTERS : TW_BACK) * step)) { K.guard.does('stands'); twRests(e, a, 420); } break;
    case 'raises': case 'more': {                      // up goes one wing of the gate, and it hops after him
      K.mark.fill = a.st === 'more' ? 0.35 + 0.35 * k : 0.7 * k; twHops(e, a.st === 'more' ? k * 0.6 : (k - 0.3) / 0.7 * 0.6); if (over) next(a.st === 'more' ? 'knocked' : 'knocks'); break;
    }
    case 'knocks': case 'knocked': {                   // and down
      const Q = TW_KNOCK, twice = a.st === 'knocked'; if (!a.did) { K.mark.fill = 0.7 + 0.3 * ms / Q.lands; twHops(e, 0.6 + 0.4 * ms / Q.lands); }
      lands(Q.lands, () => { const [x, y] = K.goal; twHops(e, 1); twSlams(e, K.mark, x, y, Q.ring, 'root'); twSays(x, y - 62, twice ? 'KNOCK.' : 'KNOCK,', TW_ITS, 240); if (twice) twRoots(e); else twTells(e, Q.arm, Q.ring, 260); });
      if (!twice && a.did) K.mark.fill = 0.35 * (ms - Q.lands) / Math.max(1, all - Q.lands); if (!over) break; K.knocked++; if (!twice) { next('more'); break; }
      if (K.knocked < 2 * Q.pairs[K.late ? 1 : 0]) { next('raises'); K.mark = null; twTells(e, Q.arm, Q.ring); } else { next('rears'); K.mark = null; twTells(e, Q.front, Q.both); } break;
    }
    case 'rears': K.mark.fill = 0.9 * k; twHops(e, (k - 0.3) / 0.7 * 0.85); if (over) next('crashes'); break;
    case 'crashes': if (!a.did) twHops(e, 0.85 + 0.15 * ms / TW_KNOCK.crash); lands(TW_KNOCK.crash, () => { const [x, y] = K.goal; twHops(e, 1); twSlams(e, K.mark, x, y, TW_KNOCK.both, 'both'); twSays(x, y - 74, 'NOBODY.', TW_ITS, 500); twRoots(e); }); if (over) { next('leaps'); K.mark = null; K.hop = { from: [e.x, e.y], to: [bdHeld(e.x, ...TW_ROOM), TW_LINE] }; } break;
    case 'leaps': ssLooks(e); twHops(e, (k - 0.15) / 0.85); if (!twRooted().length) twFalls(e, 'root'); else if (over) { twHops(e, 1); twDust(...before(6)); vgShakes(3, 160); next('strains'); } break;           // back to where it stands in the way, with all of them in its hands
    case 'strains': if (!twRooted().length) { twFalls(e, a.A.id === 'stitch' ? 'stitch' : 'root'); break; } for (const f of twRooted()) f.strains(k); twBands(twRooted().map(f => [...f.from(), f.x, f.y]), TW_UP, e.x, e.y); K.mark.fill = k; if (over) next('pulls'); break;          // it pulls with all its weight, and there is nothing
    case 'pulls':
      lands(2 * TW_STEP, () => {
        vgShakes(4, 220); const N = K.net, M = K.mark, [ux, uy] = bdUnit(h.x - e.x, h.y - e.y); if (N) { twHarms('net', (x, y) => N.holds(x, y), h.x + ux * 10, h.y + uy * 10); if (++K.pulls < TW_HAULS[K.late ? 1 : 0]) N.slides(); else N.goes(); return; }
        if (M) { M.fill = 1; M.landed = cb.g; twHarms(a.A.id === 'root' ? 'heave' : 'seam', on(M), h.x + ux * 12, h.y + uy * 12); } for (const f of twRooted()) f.pulled();           // (and they drag him along)
      }); if (over) if (K.net?.gone === null) next('hauls'); else twRests(e, a); break;
    case 'hauls': if (K.net) K.net.fill = bdHeld((ms - 150) / (all - 150), 0, 1); if (over) next('pulls'); break;          // hand over hand: so much of it comes in each time
    case 'opens': case 'again': K.mark.fill = k; if (a.st === 'again') twHops(e, (k - 0.2) / 0.6); if (over) next('shuts'); break;
    case 'shuts':
      lands(2 * TW_STEP, () => {
        const M = K.mark; M.fill = 1; M.landed = cb.g; vgShakes(5, 240); twDust(...before(46)); twBriers(e.x, e.y, TW_REACH, [[0.42, 14, 0], [0.66, 22, 40], [0.9, 30, 80]], M.holds); if (on(M)(h.x, h.y) || cb.stepFrom) twHarms('shut', on(M), e.x, e.y);
        if (!on(M)(h.x, h.y) && h.y > e.y && ssFar(h.x, h.y, e.x, e.y) <= TW_INSIDE + 2) { K.inIt = true; e.before = 40; cbLog('You are in there with it: strike'); }           // he is behind them
      }); if (over) if (K.inIt) { K.mark = null; next('holds'); } else if (++K.shuts < TW_SHUTS[K.late ? 1 : 0] && h.y > e.y - 6) { next('again'); const d = ssFar(e.x, e.y, h.x, h.y) || 1, q = bdHeld(d - 50, 0, 50) / d, to = twKept(e.x + (h.x - e.x) * q, e.y + (h.y - e.y) * q, TW_KNOCK.stands); K.hop = { from: [e.x, e.y], to }; twOpens(e, ...to); } else twRests(e, a); break;          // (one step after him, and once more)
    case 'holds':
      if (ssFar(h.x, h.y, e.x, e.y) > TW_INSIDE + 8) { twRests(e, a, 420); break; } if (ms >= TW_NOTICES) { K.mark ??= vgRed(ssDisc(e.x, e.y, TW_INSIDE + 6)); K.mark.fill = (ms - TW_NOTICES) / (all - TW_NOTICES); } if (over) next('squeezes'); break;           // he has slipped out; or it has noticed him
    case 'squeezes': lands(TW_STEP, () => { const M = K.mark; M.fill = 1; M.landed = cb.g; vgShakes(3, 160); twHarms('squeeze', on(M), e.x, e.y); }); if (over) twRests(e, a); break;
    case 'aims': twAims(k < 0.4); K.mark.fill = k; if (over) { twLands(); K.hooks = K.goals.map(to => new TwHook(e, [e.x, e.y + 2], to)); next('flings'); } break;
    case 'flings': if (ms > 100 && !K.hooks.some(o => o.way === 'flies')) if (K.hooks.some(o => o.way === 'stuck')) { K.mark = null; next('tugs'); } else twRests(e, a); break;
    case 'tugs': {                                     // they stick; and then it tears them out again
      const Q = TW_HOOK; if (!K.hooks.some(o => o.way === 'stuck')) { twRests(e, a); break; } if (ms < Q.sticks) break; K.mark ??= Object.assign(K.strip, { landed: null }); K.mark.fill = (ms - Q.sticks) / (Q.tears - Q.sticks); if (ms < Q.tears) break;
      twLands(); vgShakes(4, 220); twHarms('tears', on(K.mark), h.x + (h.x - e.x) * 0.1, h.y + (h.y - e.y) * 0.1); for (const o of K.hooks) o.tears(); next('pulls'); a.did = true; break;
    }
    case 'reels': ssLooks(e); if (!K.hooks.some(o => o.until > cb.g && o.way === 'has')) twRests(e, a); break;
    case 'lifts': K.mark.fill = 0.9 * k; twHops(e, (k - 0.2) / 0.8 * 0.9); if (over) next('plants'); break;
    case 'plants': if (!a.did) twHops(e, 0.9 + 0.1 * ms / TW_STEP); lands(TW_STEP, () => { const [x, y] = K.goal; twHops(e, 1); twSlams(e, K.mark, x, y, TW_KNOCK.plant, 'plant'); if (a.A.id === 'net') { K.net = new TwNet(e); twSays(e.x, e.y - 112, 'NONE LEAVE...'); } }); if (over) if (a.A.id === 'net') next('weaves'); else twSews(e, a); break;
    case 'weaves': if (K.net) K.net.fill = bdHeld((ms - 500) / (all - 500), 0, 1); if (over) next('pulls'); break;
    case 'sews': if (over) if (K.sewn < TW_STITCHES[K.late ? 1 : 0]) twSews(e, a); else { K.mark = null; K.marks = ''; next('strains'); } break;
    case 'falls': lands(2 * TW_STEP, () => { vgShakes(5, 260); twDust(e.x - 14, e.y + 4); twDust(e.x + 14, e.y + 4); twBits(e.x, e.y - 20, 9, 0); }); if (over) next('bare'); break;                                          // it sits down, hard
    case 'bare': if (ms >= all - TW_WAKES) { K.mark ??= vgRed(ssDisc(Math.round(e.x), Math.round(e.y + 4), TW_KNOCK.plant)); K.mark.fill = (ms - all + TW_WAKES) / TW_WAKES; } if (over) { twSlams(e, K.mark, Math.round(e.x), Math.round(e.y + 4), TW_KNOCK.plant, 'root'); next('mends'); } break;          // up it comes, and thorns all round it
    case 'mends': if (over) if (Math.abs(e.y - TW_LINE) > 1) next('returns'); else twRests(e, a, 420); break;
    case 'goes': if (twGoes(e, TW_GAP, TW_HOME + 4, TW_HOMEWARD * step) && down()) { next('stands'); K.guard.does('holds'); } else down(); break;
    case 'stands': if (over) { next('gate'); K.steps = 0; K.speared = 0; W.walks = true; twRots(twSomewhere(h.x)); vgShakes(4, 260); K.guard.shoots(twMiddle(W.rotten), W.y - 26); twSays(TW_GAP, W.y + 26, 'NONE LEAVE...'); } break;
    case 'gate': {
      const Q = TW_WALL, i = Math.floor(ms / Q.each), u = ms % Q.each / (Q.each - Q.slides); if (i < K.steps) break; if (i === K.steps && u < 1) { twMarks(W.y + 2, W.y + Q.stride + 5, u); if (K.speared !== i) { K.speared = i; twSpears(i, W.y + Q.stride + 6); } if (K.spear) K.spear.fill = u; break; }               // (blows that held it still may have swallowed the moment: then it takes the step now)
      if (K.spear && K.speared === K.steps) { const M = K.spear, y0 = W.y + Q.stride + 6; twHarms('spear', on(M), h.x, h.y - 12); for (const x of K.spears) for (let y = y0 + 8, n = 0; y < 306; y += 13, n++) twBrier(x + (n % 2 ? 11 : -11) + Math.random() * 6 - 3, y, (y - y0) * 1.1); }          // up they come, one after another
      K.steps++; twLands(); for (let j = 0; j < 19; j++) twDust(CB.L + 4 + j * 28 + Math.random() * 18 - 9, W.y + Q.stride + Math.random() * 9 - 4, 1 + Math.random() * 130); twComesOn(Q.stride, Q.slides); vgShakes(3, 180); if (K.steps >= Q.strides) next('presses'); break;
    }
    case 'presses': K.spear = null; if (ms >= TW_WALL.slides) twMarks(W.y + 2, 303, (ms - TW_WALL.slides) / (all - TW_WALL.slides)); if (over) { twLands(); vgShakes(6, 420); if (!twOpened(h.x)) twHarms('pressed', () => true, h.x, h.y - 8); next('withdraws'); K.steps = 0; } break;
    case 'withdraws': W.walks = false; if (W.rotten >= 0) twRots(-1); if (ms < K.steps * TW_WALL.back || W.ms < W.takes) break; if (W.y <= TW_HOME) { K.guard.does('stands'); next('returns'); } else { K.steps = Math.floor(ms / TW_WALL.back) + 1; twComesOn(-52, 380); } break;
    case 'goes_home': { const d = Math.hypot(TW_GAP - e.x, TW_HOME + 4 - e.y); if (twGoes(e, TW_GAP, TW_HOME + 4, Math.max(0.04, d / Math.max(200, 2200 - ms)) * step) && down()) next('home'); else down(); break; }
    case 'home': if (over) { cb.hero.held = null; cbKill(e, {}); } break;
  }
}
function twPose(e, a, t = cb.g) {                      // which of its drawings is up: [action, drawing]
  const K = twOf(), since = t - K.jolted; if (since < 3 * TW_STEP && (!a || ['strains', 'pulls', 'hauls', 'tugs'].includes(a.st))) return ['jolt', Math.floor(since / TW_STEP)];                      // what flew back has met it
  if (a ? TW_WALKS.includes(a.st) : K.gait) { let f = Math.floor(K.strode / TW_STRODE); if (K.fast) f -= (f % 2 + 2) % 2; return [K.gait ?? 'walk', (f % 8 + 8) % 8]; } if (!a) return ['idle', Math.floor(Math.max(0, t - (e.since ?? 0)) / 167) % 8];
  const [all, which, seen] = TW_OWN[a.st], act = which.startsWith('slam') && K.knocked % 2 ? 'knock' + which.slice(4) : which, ms = Math.max(0, t - a.g0); if (TW_SHUT.includes(a.st)) return [act, a.st === 'gate' && ms < 4 * TW_STEP ? Math.floor(ms / TW_STEP) : 4 + Math.floor(t / 420) % 2];
  if (!seen) { const [, n, d] = BOSSES[e.boss].anims[act]; return [act, Math.floor(ms / d) % n]; } return [act, seen[Math.min(seen.length - 1, Math.floor(ms / all * seen.length))]];
}
function twLives(e, step) {                            // whatever it does: the wall; and where it stands
  const h = cb.hero; twWalls(e, step); if (e.dead || e.scripted || e.act || twStill(e)) return; ssLooks(e); twKeeps(e, h, step); twShutsOut(e, TW_PATIENT);
}

// ---- the road, overgrown, and behind the wall the silver forest
function twFloor(ctx) {                                // over the floor, under everyone
  const K = cb.wattle; if (!K?.on) return; const wide = K.spreads === null ? 0 : (cb.g - K.spreads) * 0.25; cbPic(ctx, TW_PIC.ground, 0, wide > 400 ? 1 : 0); if (wide > 0 && wide <= 400) twAnew(ctx, wide);
  const feet = twFeet(); for (const f of feet) f.floor(ctx); for (const o of K.hooks) if (o.until > cb.g) o.floor(ctx); K.net?.red(ctx); for (const M of [K.spear, K.band, K.mark, ...feet.map(f => f.mark)]) M?.draw(ctx);
}
function twAnew(ctx, wide) {                           // at the end it comes up anew, all round the gate, with a checker for its edge
  const p = glStage('tw-anew'), W = STAGE.W, H = STAGE.H, d = p.createImageData(W, H), px = new Uint32Array(d.data.buffer), c = 120 - STAGE.X, half = (r, v) => r > Math.abs(v) ? Math.sqrt(r * r - v * v) : -1;
  for (let y = 0; y < H; y++) { const v = (y - TW_HOME) / 0.8, out = half(wide, v), full = half(wide - 14, v); if (out >= 0) for (let x = Math.max(0, Math.ceil(c - out)), end = Math.min(W - 1, c + out); x <= end; x++) if (Math.abs(x - c) < full || (x + y) % 2 === 0) px[y * W + x] = 0xffffffff; }
  p.putImageData(d, 0, 0); p.globalCompositeOperation = 'source-in'; cbPic(p, TW_PIC.ground, 0, 1); p.globalCompositeOperation = 'source-over'; glLay(ctx, p);
}

// ---- the end: it goes home. The rot burns away, the thorns come out in flower, and it is what it was: a gate, and open
function twEnds(e) {                                   // (cbKill: whatever took its last HP. It keeps one, and nobody can touch it now)
  twClears(e); e.scripted = true; e.hp = 1; e.outside = false; e.venom = e.burn = e.chill = e.static = 0; e.frozenUntil = e.stunUntil = e.pinnedUntil = e.statueUntil = 0; e.act = { kind: 'wattle', A: twMove('root'), g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true }; const W = twOf().wall; W.walks = false; if (W.rotten >= 0) twRots(-1); if (W.y > TW_HOME) twComesOn(-400, 900); twEnter(e, e.act, 'goes_home'); cbLog('It is over, and it goes home');
}
function twEnd(e) {
  const K = cb.wattle; if (!K || !BOSSES[e.boss].wattle) return; const B = BOSSES[e.boss], x = TW_GAP; e.away = e.outside = false; e.before = 0;
  cbAt(cb.g + 150 + B.anims.death[1] * B.anims.death[2] + CB_LIES + B.reveal * B.anims.dissolve[2], () => {
    if (cb.wattle !== K) return; const g = K.wall.flowers = K.spreads = cb.g; K.guard.does('bows'); cbAt(g + 1300, () => { if (cb.wattle === K) { twSays(x, 62, 'COME IN.', TW_THE_WOODS, 1500); cbLog('  "Come in."'); } });
    for (const [ms, ...way] of [[1000, -60, -84, 63, 62, 0], [1350, 300, -84, 177, 62, 6], [1700, -96, -72, 44, 15, 11]]) cbAt(g + ms, () => { if (cb.wattle === K) twBird(...way); });
    for (let i = 0; i < 44; i++) { const g1 = g + 300 + i * 70, x0 = CB.L - 60 + Math.random() * (CB.W + 120), y0 = 20 + Math.random() * 64; bdAdd({ wattle: 'petal', over: true, until: g1 + 3400, draw: ctx => { const s = (cb.g - g1) / 1000; if (s >= 0) blit(ctx, TW_PIC.petal, (Math.floor(s * 6) + i) % 4 * 5, 0, 5, 5, Math.round(x0 + 6 * Math.sin(s * 2.6 + x0)) - 2, Math.round(y0 + 26 * s) - 2); } }); }
  });
}

// ---- the demo's Lio: he strikes, leaves what is red, and mostly cuts what it has put into the ground
function twBot(h) {
  const K = cb.wattle, e = K && twIt(); if (!K?.on || !e || e.dead) return false; const still = () => { cb.move = [0, 0]; return true; }; if (e.scripted) return still(); const st = twAct(e)?.st ?? 'rest', melee = cbMelee(), W = K.wall, N = K.net?.gone === null ? K.net : null;
  if (st !== K.sees) { K.sees = st; if (['raises', 'lifts', 'aims', 'opens', 'goes'].includes(st) && !K.knocked) K.plan = Math.random() < 0.82 ? 'cut' : 'face'; } if (['waits', 'tears', 'enters'].includes(st)) return still();
  const marks = [K.mark, K.band, K.spear, ...twFeet().map(f => f.mark)].filter(m => m && m.landed === null && !m.aims), red = (x, y) => marks.some(m => m.holds(x, y)) || !!N && N.fill > 0.5 && N.holds(x, y), bad = (x, y) => [[0, 0], [5, 0], [-5, 0], [0, 3], [0, -3]].some(([dx, dy]) => red(Math.round(x + dx), Math.round(y + dy))), shut = (x, y) => blocked(x, y, 5);
  const to = (x, y) => {                               // straight there, or round what is bad
    if (Math.hypot(x - h.x, y - h.y) < 3) return still(); const [ux, uy] = bdUnit(x - h.x, y - h.y); if (!bad(h.x + ux * 12, h.y + uy * 12)) { cb.move = [ux, uy]; return true; }
    let best = [0, 0], most = -0.3; for (let i = 0; i < 16; i++) { const [vx, vy] = uv(i * 22.5), q = vx * ux + vy * uy; if (q > most && !bad(h.x + vx * 12, h.y + vy * 12) && !shut(h.x + vx * 12, h.y + vy * 12)) { most = q; best = [vx, vy]; } } cb.move = best; return true;
  };
  const tap = o => { h.aim = angTo(h, o); h.face = dirOf8(h.aim); if (cb.g >= cb.botNext) { cb.botNext = cb.g + 230; cbTap(); } return still(); }, near = (a, b) => Math.hypot(a.x - h.x, a.y - h.y) - Math.hypot(b.x - h.x, b.y - h.y), cuts = o => Math.hypot(o.x - h.x, o.y - h.y) < (melee ? 20 : 70) ? tap(o) : to(o.x, o.y);
  if (st === 'reels') return to(e.x, e.y + 8);         // (toward it, or he is held)
  if (['gate', 'presses'].includes(st)) {
    const x = twMiddle(Math.max(0, W.rotten)), open = twOpened(x); if (K.plan === 'cut' && W.rotten >= 0) { if (open) { cb.move = Math.abs(h.x - x) > 5 ? bdUnit(x - h.x, W.y + 13 - h.y) : [0, h.y > W.y + 12 ? -1 : -0.6]; return true; } const y = W.y + (melee ? 24 : 40); if (Math.abs(h.x - x) < 14 && h.y < y + 10) { tap({ x, y: W.y }); if (h.y < W.y + 15) cb.move = [0, 1]; return true; } cb.move = bdUnit(x - h.x, y - h.y); return true; }
    if (h.y < W.y + 44) { cb.move = [0, 1]; return true; } return false;
  }
  if (bad(h.x, h.y) && !(st === 'holds' && K.mark?.fill < 0.35) && !(N && K.plan === 'cut' && N.fill < 0.8)) {          // the nearest place where nothing is
    let best = null, least = 1e9; for (let i = 0; i < 24; i++) for (const r of [10, 18, 28, 40, 54, 70, 90]) { const [ux, uy] = uv(i * 15), x = h.x + ux * r, y = h.y + uy * r; if (r < least && !shut(x, y) && !bad(x, y)) { least = r; best = [x, y]; } }
    if (best) { cb.move = bdUnit(best[0] - h.x, best[1] - h.y); if (least > 12 && cb.steps > 0 && cb.g - cb.lastStep > 400 && marks.some(m => m.fill > 0.7 && m.holds(Math.round(h.x), Math.round(h.y)))) cbStep(); return true; }
  }
  if (['opens', 'shuts', 'holds'].includes(st) && K.plan === 'cut' && ssFar(h.x, h.y, e.x, e.y) < 60) { if (Math.hypot(h.x - e.x, h.y - e.y - 11) > 4) { cb.move = bdUnit(e.x - h.x, e.y + 11 - h.y); return true; } return tap(e); }                     // right to its breast
  if (K.plan === 'cut') {
    if (N) { const Q = N.knots.filter(k => k.aims()).sort(near), hole = N.holes.map(([x, y]) => ({ x, y: y - N.off })).filter(q => q.y > TW_NET.top + 20).sort(near)[0]; if (N.fill > 0.6 && hole) return Math.hypot(hole.x - h.x, hole.y - h.y) > 5 ? (cb.move = bdUnit(hole.x - h.x, hole.y - h.y), true) : still(); if (Q[0]) return cuts(Q[0]); }
    const F = [...K.hooks, ...twRooted()].filter(o => o.until > cb.g && o.aims()).sort(near)[0]; if (F && !bad(F.x, F.y + 8)) return cuts(F);
    if (st === 'sews') { const [ux, uy] = uv(cb.g / 30); return to(bdHeld(h.x + ux * 30, CB.L + 30, CB.R - 30), bdHeld(h.y + uy * 30, 160, 280)); }
  }
  const q = twOn(e, h.x, h.y); if (melee) return Math.hypot(q.x - h.x, q.y - h.y) < 24 ? tap(e) : to(q.x, q.y + 14); return ssFar(h.x, h.y, e.x, e.y) < 92 ? to(h.x, h.y + 20) : false;
}
