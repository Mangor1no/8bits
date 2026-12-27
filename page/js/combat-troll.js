// Keeper of the Light preview page: the Avalanche Troll's moves. All he does goes as an avalanche goes: it starts small, and grows as it rolls. So it is safest
// near him, and whoever runs away from him gets it at its biggest. The same moves as in the game, with its times and measures (game/scripts/actors/
// avalanche_troll.gd, drift.gd; pictures: art/src/handdrawn/troll/things.py). Lio walks here at 64 px a second, there at 76: what he has to outrun is slower here
// by as much. Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const AV_SHAPES = ['shovel', 'thump', 'tumble', 'angel', 'landslide', 'winks'];
const AV_PIC = Object.fromEntries(['ball', 'snowball', 'heap', 'burst', 'puff', 'angel', 'sleeper', 'cornice', 'snow', 'far', 'caps', 'clod', 'word'].map(k => [k, `enemies/avalanche-troll-${k}.png`]));
// his states: ms in the first and the second half of the fight, the action, and which of its drawings are up over that time (null: it loops, or has a way of its own)
const AV_OWN = {
  sleeps: [2300, 2300, 'idle', null], peeps: [900, 900, 'idle', null], stirs: [560, 560, 'idle', null], roars: [1660, 1494, 'roar', [0, 1, 2, 3, 4, 3, 4, 3, 4, 5]], walks: [1100, 850, 'walk', null],
  scoops: [900, 720, 'shovel_windup', [0, 1, 2, 3]], shovels: [498, 498, 'shovel', [0, 1, 2, 3, 4, 5]], backhands: [498, 498, 'backhand', [0, 1, 2, 3, 4, 5]],
  lifts: [860, 700, 'pound_windup', [0, 1, 2, 3]], again: [560, 480, 'pound_windup', [1, 2, 3, 3]], thumps: [498, 498, 'pound', [0, 1, 2, 3, 4, 5]],
  curls: [249, 249, 'curl', [0, 1, 2]], locks: [680, 560, 'idle', null], tumbles: [0, 0, 'idle', null], reels: [332, 332, 'death', [0, 1, 2, 3]], dazed: [0, 0, 'daze', null],
  crouches: [415, 332, 'leap', [0, 0, 1, 1, 1]], leaps: [332, 332, 'leap', [2, 3, 3, 3]], looms: [900, 760, 'idle', null], falls: [820, 700, 'idle', null], sweeps: [747, 747, 'idle', null], lies: [1100, 900, 'idle', null],
  calls: [860, 700, 'pound_windup', [0, 1, 2, 3]], brings: [498, 498, 'pound', [0, 1, 2, 3, 4, 5]], slides: [3700, 4700, 'roar', null], naps: [3000, 2600, 'nap', null], wakes: [332, 332, 'wake', [0, 1, 2, 3]],
};
const AV_UNDER = ['sleeps', 'peeps', 'stirs', 'leaps', 'looms', 'falls'], AV_ELSE = ['locks', 'tumbles', 'sweeps', 'lies'];            // nobody can strike him then; and then he has another picture
const AV_STEP = 83, AV_FLAT = 0.4;                     // ms: a drawing; he is drawn on ground as flat as this
const AV_ROOM = [CB.L + 46, 92, CB.R - 46, 276], AV_FLOP = [CB.L + 76, 100, CB.R - 76, 260], AV_SPOT = [120, 134];               // where he can stand, and where he can lie on his belly
const AV_TURNS = ['shovel', 'thump', 'tumble', 'shovel', 'angel', 'slide'], AV_HANGS = [0, 1, 2, 2, 3, 3];                // what he does, in turn, and how much snow hangs over the wall by then
const AV_WALKS = 0.03, AV_NEAR = 62;                   // px a ms, as his knuckles are drawn to hold the ground; px: so near he comes first
const AV_SCOOP = 84, AV_SWEEP = 62, AV_FAN = [-44, -22, 0, 22, 44], AV_HAND = [-33, -11, 11, 33];                         // px, degrees: so far his hand sweeps, and the snow that it throws up; how his snowballs fan out, and those from the back of his hand
const AV_FISTS = 37, AV_THUMP = 44, AV_THUMPS = [2, 3], AV_FLOPR = 84;                    // px ahead: there his fists come down, so wide, so often; and so wide all of him, flat on his belly
const AV_BALLS = [27, 37, 48], AV_ROLLS = 0.183, AV_LEGS = [4, 6], AV_SHEDS = [2, 3], AV_ROUND = [7, 9], AV_DIZZY = [1700, 2300];             // px from his middle, rolled up, each time a bit more; px a ms; so often he comes; so many small ones fall off him at a wall, and roll away from under his belly; ms it goes round after that, and after a column
const AV_LOOMS = 0.077, AV_FLOPS = [2, 3], AV_QUAKE = 1080, AV_BOWLED = 0.03, AV_BUMPED = 0.015;         // ...; ms from his fists to the first snow; of his HP: what his own snowball does to him, and a small one
const AV_THROWS = [0.066, 0.075], AV_FAST = 0.1, AV_SENT = 0.165, AV_GROWS = 0.095, AV_MOST = 31, AV_SMALL = 11, AV_CAUGHT = 25, AV_FULL = 24, AV_SIZES = [4, 6, 8, 11, 14, 17, 20, 25, 31];           // a snowball: px a ms; px for each px of its way over snow; up to so big a blow sends it back; so big it is with Lio in it; from there on no wall sends it back
const AV_WIDE = [13, 17, 21, 27], AV_HEAPS = 6;        // a heap; so many of them
const AV_PUFFS = 60, AV_LOW = 74, AV_BAND = 12, AV_RUNS = 0.112;     // the wave of a thump: nearer than this to his fists it is too low to hurt anybody
const AV_TOP = 34, AV_NARROW = 11, AV_BROAD = 50, AV_WAVES = [2, 3], AV_LEE = 64, AV_FLOW = 0.165, AV_LONG = 104;        // a tongue of the avalanche: where it breaks off, half as wide as it is there and down here; how many waves; so far down goes a quiet place; px a ms; so much of it runs at once
const AV_BLOWS = { ball: [12, 0], caught: [0, 0], wave: [27, 0], sweep: [30, 0], scoop: [39, 0], thump: [39, 0], wall: [45, 16], flop: [45, 16], roll: [69, 22], slide: [93, 30] };        // how far, and how high, it throws Lio
const avOf = () => cb.drift ??= { on: false, roused: false, turn: 0, walked: false, left: 0, leg: 0, way: [1, 0], goal: AV_SPOT, post: null, spin: 0, dizzy: 0, at: AV_SPOT, waves: 0, opened: null, shaken: null, mark: null, looks: -1, shade: null, prints: [], hangs: 0, off: false, cracked: null, caps: [true, true], flakes: [], many: 46, wind: -7, snow: avSnow() };
const avIt = () => cb.enemies.find(o => o.boss && BOSSES[o.boss].winter);
const avHalf = e => e.phase > 1 ? 1 : 0;
const avAct = e => e?.act?.kind === 'drift' ? e.act : null;
const avLong = (e, st) => st === 'locks' && avOf().leg > 0 ? 380 : st === 'dazed' ? avOf().dizzy : AV_OWN[st][avHalf(e)];
const avAll = k => cb.objs.filter(o => o.drift === k && o.until > cb.g);   // his balls, heaps, waves, slides
const avMove = id => gbAbility(BOSSES[avIt().boss], id);
const avHere = e => !e.dead && !e.away && !e.outside;                      // he stands, sits or lies there (or rolls)
const avElse = e => AV_ELSE.includes(avAct(e)?.st);
const avSize = () => AV_BALLS[Math.min(2, avOf().leg)];
const avCols = () => lcBoxes().map(([px, py, pw, ph]) => ({ x: px + pw / 2, y: py - ph / 2, x0: px, y0: py - ph, x1: px + pw, y1: py }));
const avPost = (x, y, dx, dy) => avCols().find(c => x > c.x0 - dx && x < c.x1 + dx && y > c.y0 - dy && y < c.y1 + dy);
const avFree = (x, y, wide = 30) => avCols().every(c => Math.hypot((x - c.x) / wide, (y - c.y) / (wide * 0.55)) >= 1);
const avAhead = (e, px) => { const [ux, uy] = uv(glDir(e.aim) * 45); return [e.x + ux * px, e.y + uy * px * AV_FLAT]; };
const avIn = ([x0, y0, x1, y1], x, y) => x >= x0 && x <= x1 && y >= y0 && y <= y1, avKept = ([x0, y0, x1, y1], x, y) => [bdHeld(x, x0, x1), bdHeld(y, y0, y1)];
function avStand(x, y, room = AV_ROOM, spot = AV_SPOT) {              // there, or as near to it as he has room to stand
  const p = avKept(room, x, y); if (avFree(...p)) return p.map(Math.round);
  let best = spot; for (const c of avCols()) for (let i = 0; i < 16; i++) { const [ux, uy] = uv(i * 22.5), q = [c.x + ux * 32, c.y + uy * 18]; if (avIn(room, ...q) && avFree(...q) && Math.hypot(q[0] - p[0], q[1] - p[1]) < Math.hypot(best[0] - p[0], best[1] - p[1])) best = q; }
  return best.map(Math.round);
}
function avOn(e, x, y) {                               // where a blow meets him: anywhere on what he stands on, or lies on (nearOn)
  const st = avAct(e)?.st, [w, d] = st === 'sweeps' || st === 'lies' ? [38, 30] : avElse(e) ? [avSize(), avSize() / 2] : [26, 12], q = Math.hypot((x - e.x) / w, (y - e.y) / d); return q <= 1 ? { x, y } : { x: e.x + (x - e.x) / q, y: e.y + (y - e.y) / q };
}
function avUnder(i, dx, dy) {                          // whether he lies on that place (from his middle) in this drawing of his flop: his body, or an arm
  const x = Math.abs(dx), arm = [[[28, -20], [60, -12], [66, 10]], [[28, -22], [68, -28]], [[28, -24], [52, -52]]][[0, 0, 1, 2, 1, 0, 0, 0][i]]; if (x <= 28 && dy >= -34 && dy <= 30) return true;
  return arm.some((p, k) => k > 0 && segDist({ x, y: dy }, { x: arm[k - 1][0], y: arm[k - 1][1] }, { x: p[0], y: p[1] })[0] <= 12);
}

// ---- what is red on the floor, in hard pixels: its edge, and a checker that fills it by and by
function avMark([x0, y0, x1, y1], holds, filled) {     // filled(x, y, k): of what it holds, whether this is red already when so much of its time is over
  const [from, to] = cb.narrow ? [CB.L, CB.R] : [STAGE.X, STAGE.X + STAGE.W]; x0 = Math.max(from, Math.floor(x0)); y0 = Math.max(0, Math.floor(y0)); x1 = Math.min(to - 1, Math.ceil(x1)); y1 = Math.min(CB.H - 1, Math.ceil(y1));          // (a ring goes on beside what is fought on: cut off there it isn't one)
  const w = x1 - x0 + 1, is = new Uint8Array(w * (y1 - y0 + 1)), at = (x, y) => x >= x0 && x <= x1 && y >= y0 && y <= y1 && is[(y - y0) * w + x - x0] === 1, parts = {}, M = { fill: 0, landed: null, holds };
  for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) is[(y - y0) * w + x - x0] = holds(x, y) ? 1 : 0;
  const scan = test => { const runs = []; for (let y = y0; y <= y1; y++) for (let x = x0, a = null; x <= x1 + 1; x++) { const q = at(x, y) && test(x, y); if (q && a === null) a = x; else if (!q && a !== null) { runs.push([a, y, x - a]); a = null; } } return runs; };
  const edge = scan((x, y) => !at(x - 2, y) || !at(x + 2, y) || !at(x, y - 1) || !at(x, y + 1));
  M.draw = ctx => {
    if (M.landed !== null && cb.g - M.landed >= 60) return; const tone = M.landed === null ? M.red ?? LC_RED : LC_WHITE, k = M.landed === null ? Math.ceil(bdHeld(M.fill, 0, 1) * 4) / 4 : 1;
    ctx.fillStyle = tone; for (const [x, y, n] of edge) ctx.fillRect(x, y, n, 1); ctx.fillStyle = lcChecker(ctx, tone); for (const [x, y, n] of parts[k] ??= scan((x, y) => filled(x, y, k))) ctx.fillRect(x, y, n, 1);
  };
  return M;
}
const avDisc = (x, y, r) => avMark([x - r, y - r * LC_LEAN, x + r, y + r * LC_LEAN], (px, py) => lcFar(x, y, px, py) <= r, (px, py, k) => lcFar(x, y, px, py) >= r * (1 - k));
function avFan(x, y, dx, dy) {                         // where his hand sweeps round; at his very feet nobody is safe
  const deg = Math.atan2(dy / LC_LEAN, dx) * 180 / Math.PI, r = AV_SCOOP; return avMark([x - r, y - r * LC_LEAN, x + r, y + r * LC_LEAN], (px, py) => { const d = lcFar(x, y, px, py); return d <= r && (d <= 9 || Math.abs(angDiff(Math.atan2((py - y) / LC_LEAN, px - x) * 180 / Math.PI, deg)) <= AV_SWEEP); }, (px, py, k) => lcFar(x, y, px, py) <= r * k);
}
function avLane(x, y, gx, gy, r) {                     // from there to there, so far to either side
  const dx = gx - x, dy = (gy - y) / LC_LEAN, len = Math.hypot(dx, dy) || 1, on = (px, py) => ((px - x) * dx + (py - y) / LC_LEAN * dy) / len, off = (px, py) => Math.abs((px - x) * dy - (py - y) / LC_LEAN * dx) / len;
  return avMark([Math.min(x, gx) - r, Math.min(y, gy) - r, Math.max(x, gx) + r, Math.max(y, gy) + r], (px, py) => { const s = on(px, py); return s >= 0 && s <= len && off(px, py) <= r; }, (px, py, k) => on(px, py) <= len * k);
}

// ---- how he goes on
function avStart(e, A) {
  const K = avOf(), h = cb.hero, a = e.act = { kind: 'drift', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true };
  if (!K.on) { avBegins(e, a); return; }
  if (e.phase > 1 && !K.roused) { K.roused = true; K.turn = AV_TURNS.indexOf('slide'); K.walked = false; K.many = 110; K.wind = -34; K.snow.hard = true; avRoars(e, a); return; }        // the nightcap slips: now he is properly awake
  if (!K.walked && Math.hypot(h.x - e.x, h.y - e.y) > AV_NEAR) { K.walked = true; avEnter(e, a, 'walks'); return; }
  K.walked = false; avTurn(e, a);
}
function avEnter(e, a, st) { a.st = st; a.g0 = cb.g; a.did = false; e.since = cb.g; e.gbLift = 0; e.outside = AV_UNDER.includes(st); e.away = e.outside && st !== 'leaps'; }
function avRests(e, a, ms) { e.away = e.outside = false; e.gbLift = 0; avOf().mark = null; a.end = cb.g; a.rest = ms; }
const avLooks = e => { e.aim = glDir(angTo(e, cb.hero)) * 45; }, avTurned = e => { e.view = e.want = glDir(e.aim); };
function avBegins(e, a) {                              // it snows; and there is a heap of snow that wears a nightcap
  const K = avOf(); K.on = true; K.snow.began = cb.g; [e.x, e.y] = AV_SPOT; e.aim = 90; avTurned(e); K.flakes = Array.from({ length: avMany(K) }, () => [STAGE.X + Math.random() * STAGE.W, Math.random() * 300, Math.floor(Math.random() * 3), Math.random() * 6.283]);
  bdAdd({ over: true, update: step => { avSnows(); avFlies(step); }, draw: avFlakes }); bdAdd({ sortY: () => e.y, draw: ctx => avHim(ctx, e) }); for (const near of [false, true]) bdAdd({ sortY: () => e.y + (near ? 0.2 : -0.2), draw: ctx => avStars(ctx, e, near) });
  avCols().forEach((c, i) => bdAdd({ sortY: () => c.y1 + 0.1, draw: ctx => { if (K.caps[i] && K.snow.stage() >= 3 && $('ground').value.startsWith('temple')) blit(ctx, AV_PIC.caps, i * 19, 0, 19, 33, Math.round(c.x) - 9, c.y1 - 30); } }));
  avEnter(e, a, 'sleeps');
}
function avTurn(e, a) {
  const K = avOf(), h = cb.hero, i = K.turn++ % AV_TURNS.length, move = AV_TURNS[i], p = avHalf(e); a.A = avMove(move); if (K.cracked === null) { K.hangs = AV_HANGS[i]; K.off = false; } avLooks(e);
  if (move === 'shovel') { avEnter(e, a, 'scoops'); K.looks = -1; K.mark = avFan(e.x, e.y, h.x - e.x, h.y - e.y); }
  else if (move === 'thump') { K.left = AV_THUMPS[p]; avEnter(e, a, 'lifts'); K.mark = avDisc(...avAhead(e, AV_FISTS), AV_THUMP); }
  else if (move === 'tumble') { K.left = AV_LEGS[p]; K.leg = 0; avEnter(e, a, 'curls'); }
  else if (move === 'angel') { K.left = AV_FLOPS[p]; avEnter(e, a, 'crouches'); }
  else { avEnter(e, a, 'calls'); K.mark = avDisc(...avAhead(e, AV_FISTS), AV_THUMP); }
}
function avStep(e, step) {                             // one step of a move; at its end he rests (gbStep)
  const K = avOf(), a = e.act, h = cb.hero, p = avHalf(e), ms = cb.g - a.g0, all = avLong(e, a.st), k = bdHeld(ms / Math.max(1, all), 0, 1), over = ms >= all, next = st => avEnter(e, a, st), rest = BOSSES[e.boss].rest[p];
  switch (a.st) {
    case 'sleeps': while (K.left < 3 && ms >= 350 + K.left * 420) { avSays(e.x + 20 + K.left * 9, e.y - 42 - K.left * 7, 'Z', true); K.left++; } if (over) { K.opened = cb.g; next('peeps'); } break;
    case 'peeps': if (over) { K.shaken = cb.g; cb.shake = { from: cb.real, ms: 560, amp: 2 }; next('stirs'); } break;
    case 'stirs': if (over) { avBurst(e.x, e.y + 1, true); avClods(e.x, e.y, 20, 34, 44); avLooks(e); avTurned(e); avRoars(e, a); } break;
    case 'roars': if (over) avRests(e, a, 300); break;
    case 'walks': avWalks(e, a, step); if ((over || Math.hypot(h.x - e.x, h.y - e.y) < AV_NEAR - 8) && gbStood(e)) avTurn(e, a); break;
    case 'scoops': if (k < 0.3) { avLooks(e); if (K.looks !== e.aim) { K.looks = e.aim; K.mark = avFan(e.x, e.y, ...uv(e.aim)); } } K.mark.fill = k; if (over) next('shovels'); break;
    case 'shovels': case 'backhands': {                // (the back of his hand is red as soon as the first stroke has landed: it is that one's way back)
      const back = a.st === 'backhands', warns = all; if (!a.did && ms >= AV_STEP * (back ? 2 : 1)) avThrows(e, a, back);
      if (!back && p && a.did && ms >= 2 * AV_STEP && K.mark?.landed !== null) { K.back = glDir(angTo(e, h)) * 45; K.mark = avFan(e.x, e.y, ...uv(K.back)); } if (K.mark?.landed === null) K.mark.fill = ((back ? warns : 0) + ms - 2 * AV_STEP) / warns;
      if (over) { if (!back && p) { e.aim = K.back; next('backhands'); } else avRests(e, a, rest); } break; }
    case 'lifts': case 'again': case 'calls': K.mark.fill = k; if (over) next(a.st === 'calls' ? 'brings' : 'thumps'); break;
    case 'thumps': case 'brings': if (!a.did && ms >= AV_STEP) avThumps(e, a); if (over) { if (a.st === 'brings') avSlides(e, a); else if (K.left > 0) { avLooks(e); K.mark = avDisc(...avAhead(e, AV_FISTS), AV_THUMP); next('again'); } else avRests(e, a, rest); } break;
    case 'curls': avLooks(e); if (over) { avPuffs(e, 5, 22); avAims(e, a); } break;
    case 'locks': K.mark.fill = k; if (over) { K.mark = null; next('tumbles'); } break;
    case 'tumbles': avTumbles(e, a, step); break;
    case 'reels': if (over) avDazes(e, a, AV_DIZZY[1]); break;
    case 'dazed': if (over) next('wakes'); break;
    case 'crouches': if (over) { avBurst(e.x, e.y + 1); cb.shake = { from: cb.real, ms: 160, amp: 2 }; next('leaps'); } break;
    case 'leaps': e.gbLift = Math.round(300 * k * k); if (over) avLoomsUp(e, a); break;
    case 'looms': { const [tx, ty] = avKept(AV_FLOP, ...bdAhead(h, 200)), d = Math.hypot(tx - K.at[0], ty - K.at[1]), v = Math.min(d, AV_LOOMS * step); if (d > 0.1) K.at = [K.at[0] + (tx - K.at[0]) / d * v, K.at[1] + (ty - K.at[1]) / d * v]; [K.shade.x, K.shade.y] = K.at.map(Math.round); if (over) { K.shade.locked = cb.g; K.mark = avDisc(K.shade.x, K.shade.y, AV_FLOPR); next('falls'); } break; }
    case 'falls': K.mark.fill = k; if (over) avFlops(e, a); break;
    case 'sweeps': { const i = avFlat(e, a), A = avMove('angel'); if (i > 0 && cb.g >= (a.missed ?? 0) && avHarms(A.name, 'sweep', (x, y) => avUnder(i, x - e.x, y - e.y), A.sweep, e.x, e.y)) a.missed = cb.g + 500; if (over) next('lies'); break; }
    case 'lies': if (over || K.left > 0 && ms >= 420) avGetsUp(e, a); break;
    case 'slides': if (K.waves < AV_WAVES[p] && ms >= 1000 * K.waves) { K.waves++; avWave(e, K.waves === 2); } if (over) next('naps'); break;
    case 'naps': if (over) next('wakes'); break;
    case 'wakes': if (over) avRests(e, a, 300); break;
  }
}
function avPose(e, a, t = cb.g) {                      // which of his drawings is up: [action, drawing]
  const [, , act, seen] = AV_OWN[a.st], ms = Math.max(0, t - a.g0), all = avLong(e, a.st);
  if (a.st === 'slides') return [act, ms < 332 ? Math.floor(ms / 166) : ms > all - 166 ? 5 : 3 + Math.floor(ms / 166) % 2];             // he roars all the while
  if (!seen) { const [, n, d] = BOSSES[e.boss].anims[act]; return [act, Math.floor(ms / d) % n]; }
  return [act, seen[Math.min(seen.length - 1, Math.floor(ms / all * seen.length))]];
}
const avFlat = (e, a) => { const ms = cb.g - a.g0; return a.st === 'lies' ? 6 + Math.floor(ms / 250) % 2 : ms < AV_STEP ? 0 : 1 + Math.floor((ms - AV_STEP) * 10 / (AV_OWN.sweeps[0] - AV_STEP)) % 5; };             // which drawing of him on his belly: up and down go his arms and legs
function avHarms(what, move, inside, dmg, x, y) {      // x, y: where from. 'hurt': it did; true: he has dodged it
  const h = cb.hero, was = h.hurtAt, [px, hgt] = AV_BLOWS[move]; if (h.held || !inside(h.x, h.y) && !cb.stepFrom || !cbStrikeHero(avIt(), inside, what, dmg)) return false; if (h.hurtAt !== cb.g || was === cb.g) return true;
  cbHeroStruck({ x, y: Math.hypot(h.x - x, h.y - y) > 2 ? y : y - 4 }, null, dmg); h.knock.v = px; if (hgt) { h.knock.ms = 480; h.knock.until = cb.g + 480; h.toss = { g0: cb.g, ms: 480, hgt }; } return 'hurt';
}
function avHurt(e) { if (cb.drift && BOSSES[e.boss]?.winter) avClods(e.x, e.y, 3, 18, 40, 10); }         // each blow on him knocks some snow off (cbHit)
function avRoars(e, a) { avEnter(e, a, 'roars'); cb.shake = { from: cb.real, ms: 900, amp: 3 }; avSays(e.x, e.y - 66, 'GRRRUMBLE!'); }
function avPuffs(e, n, wide) { for (let i = 0; i < n; i++) { const [ux, uy] = uv(360 * i / n); avPuff(e.x + ux * wide, e.y + uy * wide * AV_FLAT, 2 + i % 2); } }
function avWalks(e, a, step) {                         // on his knuckles, straight at Lio, and no heap stops him
  const [dx, dy] = gbWay(e, cb.hero), v = AV_WALKS * step; e.aim = Math.atan2(dy, dx) * 180 / Math.PI; cbClampMove(e, e.x + dx * v, e.y + dy * v, (x, y) => gbShut(e, x, y)); avTreads(e, 11, 24, 5, 2); for (const o of avAll('heap')) if (o.holds(e.x, e.y, 12)) o.breaks();
}

// ---- Snow Shovel: five snowballs. They take along all the snow in their way
function avThrows(e, a, back) {
  const K = avOf(), h = cb.hero, A = avMove('shovel'); a.did = true; K.mark.landed = cb.g; cb.shake = { from: cb.real, ms: 140, amp: 2 }; avHarms(A.name, 'scoop', K.mark.holds, A.dmg, e.x, e.y);
  const [ux, uy] = bdUnit(h.x - e.x, h.y - e.y), fx = e.x + ux * 30, fy = e.y + uy * 18, [ax, ay] = bdAhead(h, 250), to = Math.atan2(ay - fy, ax - fx) * 180 / Math.PI; K.snow.turns(...avAhead(e, 34), 13, 0);               // (where he has dug)
  const [ox, oy] = uv(e.aim), at = Math.atan2(oy / LC_LEAN, ox) * 180 / Math.PI; for (const off of [-50, -25, 0, 25, 50]) { const [vx, vy] = uv(at + off); avBurst(e.x + vx * 64, e.y + vy * 64 * LC_LEAN + 4); }          // and all that snow comes with it
  for (const off of back ? AV_HAND : AV_FAN) { const way = uv(to + off); avBall(e, ...avKept([CB.L + 12, 48, CB.R - 12, 290], fx + way[0] * 4, fy + way[1] * 4), way); }
}
function avBall(e, x, y, way) {
  const K = avOf(), h = cb.hero, o = { drift: 'ball', x, y, way, r: 6, v: AV_THROWS[avHalf(e)], spin: 0, sent: false, walls: 0, puffed: 0, stop: 0, flash: 0, had: -999, missed: 0, held: false, done: false };
  const touches = (px, py, more = 0) => Math.hypot(px - o.x, (py - o.y) / 0.6) < o.r * 0.75 + more, size = () => { const i = AV_SIZES.findIndex(s => o.r <= s + 1.4); return i < 0 ? 8 : i; };
  o.aims = () => !o.done && !o.held && !o.sent; o.near = (px, py) => { if (!o.aims()) return { x: -999, y: -999 }; const q = Math.hypot((px - o.x) / o.r, (py - o.y) / (o.r * 0.6)); return q <= 1 ? { x: px, y: py } : { x: o.x + (px - o.x) / q, y: o.y + (py - o.y) / q }; };
  o.struck = () => {
    if (!o.aims() || cb.g - o.had < 150) return; o.had = cb.g; o.flash = cb.g + 66; o.stop = cb.g + 50; avClods(o.x, o.y, 4, o.r, o.r * 1.4);
    if (o.r > AV_SMALL) { o.r = Math.max(6, o.r - 5); o.v *= 0.5; cb.shake = { from: cb.real, ms: 80, amp: 1 }; cbLog('Snowball         too big: it only gets smaller'); return; }
    o.sent = true; o.v = 0.11; cb.shake = { from: cb.real, ms: 100, amp: 2 }; o.way = avHere(e) && Math.hypot(e.x - o.x, e.y - o.y) > 4 ? bdUnit(e.x - o.x, e.y - o.y) : bdUnit(o.x - h.x, o.y - h.y || -1); cbLog('Snowball         Lio sends it back');
  };
  o.lets = () => { if (!o.held) return; o.held = false; h.held = h.hidden = null; [h.x, h.y] = lcInside(o.x, o.y); };
  o.cuts = () => { if (cb.g - o.since < 150) return; o.lets(); h.inv = cb.g + 500; cbLog('Lio cuts himself out of the snowball'); o.bursts(false); };             // (cbTap, cbDown, cbCastArt: any blow of his)
  o.goes = () => o.bursts(false);
  o.bursts = leaves => {
    if (o.done) return; o.done = true; o.lets(); o.until = cb.g; const big = o.r >= 11; avBurst(o.x, o.y, big); avClods(o.x, o.y, 4 + Math.floor(o.r / 2), o.r * 0.7, o.r); if (big) cb.shake = { from: cb.real, ms: 140, amp: 2 };
    if (leaves && o.r > 9) avHeaps(e, o.x, o.y, o.r < 12 ? 0 : o.r < 17 ? 1 : o.r < 24 ? 2 : 3);
  };
  const strikes = (ox, oy) => {                        // a wall, or a column: that is the way off it
    if (o.way[0] * ox + o.way[1] * oy >= 0) return;
    if (o.held) { o.lets(); h.inv = 0; cb.shake = { from: cb.real, ms: 200, amp: 3 }; avHarms('Into the wall', 'wall', () => true, avMove('shovel').wall, h.x - ox * 8, h.y - oy * 8); o.bursts(true); }
    else if (o.sent || o.r >= AV_FULL || o.walls >= 2) o.bursts(true);
    else { o.walls++; o.way = ox ? [-o.way[0], o.way[1]] : [o.way[0], -o.way[1]]; o.v *= 0.8; avClods(o.x, o.y, 3, o.r, o.r); }
  };
  const meets = () => {
    for (const q of avAll('heap')) if (q.holds(o.x, o.y, o.r * 0.6)) { q.breaks(); if (!o.sent && o.r < 14) { o.bursts(false); return; } o.r = Math.min(AV_MOST, o.r + 2); }               // (it takes that along, too)
    if (o.sent) {
      for (const q of avAll('ball')) if (q !== o && !q.done && !q.held && touches(q.x, q.y, q.r * 0.75)) { q.bursts(false); o.r = Math.min(AV_MOST, o.r + 2); }
      if (avHere(e) && touches(e.x, e.y, 20)) { avBowled(e, o); o.bursts(false); return; }
    } else if (!o.held && !h.held && cb.g >= o.missed) {
      const A = avMove('shovel'), small = o.r <= AV_SMALL, was = avHarms('Snowball', small ? 'ball' : 'caught', (px, py) => touches(px, py, 5), small ? A.ball : A.caught, o.x, o.y);
      if (was === 'hurt' && small) { o.bursts(false); return; }
      if (was === 'hurt') {                            // over and over with him
        o.held = true; o.since = cb.g; o.r = AV_CAUGHT; o.v = 0.094; h.held = { by: o, until: Infinity }; h.hidden = { from: 0, to: Infinity }; h.knock = h.toss = h.slide = h.seq = null; cb.charging = cb.down = null; cb.shake = { from: cb.real, ms: 160, amp: 2 }; cbLog(`${BOSSES[e.boss].name}: a snowball ROLLS UP Lio! Strike`);
      } else if (was) o.missed = cb.g + 600;
    }
    if (!o.sent && (o.walls > 0 || avAct(e)?.st === 'tumbles') && avHere(e) && touches(e.x, e.y, 14)) { o.bursts(false); return; }           // (back off the wall: a mountain stands there. And as he rolls, he rolls over it)
    if (o.x < CB.L + 4 + o.r || o.x > CB.R - 4 - o.r) strikes(o.x < 120 ? 1 : -1, 0); else if (o.y < 40 || o.y > 300) strikes(0, o.y < 170 ? 1 : -1);
    else { const c = avPost(o.x, o.y, o.r * 0.8, o.r * 0.4); if (c) { const dx = (o.x - c.x) / (12 + o.r * 1.6), dy = (o.y - c.y) / (6 + o.r * 0.8); avShakes(c); Math.abs(dx) > Math.abs(dy) ? strikes(Math.sign(dx), 0) : strikes(0, Math.sign(dy) || 1); } }
  };
  o.update = step => {
    if (o.done || cb.g < o.stop) return; o.v = o.sent ? Math.min(AV_SENT, o.v + 0.00035 * step) : Math.min(AV_FAST, o.v + 0.000025 * step); const px = o.v * step; o.x += o.way[0] * px; o.y += o.way[1] * px; o.spin += px / o.r;
    o.r = Math.min(AV_MOST, o.r + px * AV_GROWS * (o.sent ? 2 : 1) * K.snow.share(o.x + o.way[0] * o.r * 0.5, o.y + o.way[1] * o.r * 0.5, o.r * 0.6, o.way)); K.snow.turns(o.x, o.y, o.r * 0.58, 0);
    o.puffed += px; if (o.puffed > 9 + o.r) { o.puffed = 0; avPuff(o.x - o.way[0] * o.r * 0.7, o.y - o.way[1] * o.r * 0.7 - 2, bdHeld(Math.floor(size() / 2), 0, 4), true); } meets();
  };
  o.draw = ctx => {
    const i = size(), s = AV_SIZES[i], f = glDir(Math.atan2(o.way[1], o.way[0]) * 180 / Math.PI) * 6 + (Math.floor(o.spin / 1.0472) % 6 + 6) % 6, row = o.held ? 9 : i, x = Math.round(o.x), y = Math.round(o.y); groundShadow(ctx, x, y, s, Math.max(1.5, s / 2));
    blit(ctx, AV_PIC.snowball, f * 76, row * 76, 76, 76, x - 38, y - 68); if (cb.g < o.flash) bwLit(ctx, AV_PIC.snowball, f, row, 76, 76, x - 38, y - 68);
  };
  return bdAdd(o);
}
function avSpreads(e, x, y, from, n, wide, turn, all = 360) {          // small ones, all round or half round: they roll away from there, and grow
  if (avAll('ball').length > 12) return; for (let i = 0; i < n; i++) { const way = uv(turn + (all === 360 ? i * 360 / n : n > 1 ? all * (i / (n - 1) - 0.5) : 0)), q = [x + way[0] * from, y + way[1] * from * wide]; if (avIn([CB.L + 14, 50, CB.R - 14, 288], ...q) && avFree(...q, 20)) avBall(e, ...q, way); }
}
function avBowled(e, o) {                              // his own snowball comes back
  const big = o.r >= AV_SMALL, a = avAct(e); cbHit(e, { what: 'His own snowball', dmg: e.max * (big ? AV_BOWLED : AV_BUMPED), tier: big ? 'heavy' : 'light', el: 'frost', src: [o.x, o.y], note: big ? 'it BOWLS HIM OVER' : 'still small' }); if (big) cb.shake = { from: cb.real, ms: 240, amp: 4 };
  if (!big || e.dead || a && !['walks', 'scoops', 'shovels', 'backhands', 'lifts', 'again', 'thumps', 'crouches'].includes(a.st)) return;
  const act = e.act ??= { kind: 'drift', A: avMove('shovel'), g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true }; avOf().mark = null; e.aim = glDir(angTo(e, o)) * 45; avTurned(e); avEnter(e, act, 'reels');
}
function avShakes(c) { const K = avOf(), i = avCols().findIndex(q => q.x === c.x && q.y === c.y); if (K.caps[i]) { K.caps[i] = false; avClods(c.x, c.y1, 9, 7, 30, 26); } }        // something big has struck that column: its snow comes down
function avHeaps(e, x, y, size) {                      // one more, where there is room for it; the oldest falls apart then
  [x, y] = avKept([CB.L + 24, 58, CB.R - 24, 286], x, y); const all = avAll('heap').filter(o => o.broke === null); if (!avFree(x, y, 22) || avHere(e) && Math.hypot(x - e.x, (y - e.y) / 0.6) < 46 || all.some(o => Math.hypot(o.x - x, o.y - y) < 28)) return;
  if (all.length >= AV_HEAPS) all[0].breaks(); avHeap(Math.round(x), Math.round(y), size);
}
function avHeap(x, y, size) {                          // what is left of a big one: nothing that rolls or runs down gets past it but what is bigger still. A blow, and it falls apart
  const g0 = cb.g, o = { drift: 'heap', x, y, size, broke: null }, f = () => o.broke !== null ? 3 + Math.floor((cb.g - o.broke) / AV_STEP) : Math.min(2, Math.floor((cb.g - g0) / AV_STEP));
  o.holds = (px, py, more = 0) => o.broke === null && Math.hypot(px - x, (py - y) / 0.6) < AV_WIDE[o.size] * 0.8 + more; o.wall = (px, py) => o.broke === null && Math.abs(px - x) < AV_WIDE[o.size] * 0.75 + 4 && Math.abs(py - y) < 8;
  o.near = (px, py) => { if (o.broke !== null) return { x: -999, y: -999 }; const w = AV_WIDE[o.size], q = Math.hypot((px - x) / w, (py - y) / (w * 0.45)); return q <= 1 ? { x: px, y: py } : { x: x + (px - x) / q, y: y + (py - y) / q }; };
  o.breaks = o.goes = () => { if (o.broke !== null) return; o.broke = cb.g; o.until = cb.g + 700; avClods(x, y, 6 + 3 * o.size, AV_WIDE[o.size] * 0.7, 12); }; o.struck = () => { if (o.broke === null) { cb.shake = { from: cb.real, ms: 80, amp: 1 }; o.breaks(); } };
  o.wears = () => { if (o.size === 0) o.breaks(); else if (o.broke === null) { o.size--; avClods(x, y, 4, 12, 12); } };             // the wave has broken on it
  o.draw = ctx => { if (f() < 5) { if (o.broke === null) groundShadow(ctx, x, y, AV_WIDE[o.size], AV_WIDE[o.size] * 0.35); blit(ctx, AV_PIC.heap, f() * 78, o.size * 64, 78, 64, x - 39, y - 42); } };
  o.floor = ctx => { if (f() >= 5) blit(ctx, AV_PIC.heap, Math.min(6, f()) * 78, o.size * 64, 78, 64, x - 39, y - 42); }; return bdAdd(o);
}
const avWalled = (x, y) => !!cb.drift && avAll('heap').some(o => o.wall(x, y));

// ---- Thump: the floor jumps, and the snow on it: no higher than a boot round his fists, and higher and higher the further it runs
function avThumps(e, a) {
  const K = avOf(), A = avMove('thump'), [x, y] = avAhead(e, AV_FISTS).map(Math.round); a.did = true; K.mark.landed = cb.g; cb.shake = { from: cb.real, ms: 260, amp: 5 }; avBurst(x, y); avCrown(x, y, AV_THUMP - 14, 6); K.snow.turns(x, y, 34, 1);
  avHarms(A.name, 'thump', K.mark.holds, A.dmg, x, y); if (a.st === 'brings') return; K.left--; avRing(x, y);            // (with those that bring down the slide there comes no wave)
}
function avCrown(x, y, r, n) { for (let i = 0; i < n; i++) { const [ux, uy] = uv(360 * i / n + 30); avBurst(x + ux * r, y + uy * r * LC_LEAN + 2); } }          // snow thrown up in a ring, so that it comes down wherever it was red
function avRing(x, y) {
  const g0 = cb.g, there = new Array(AV_PUFFS).fill(true), broken = new Set(), o = { drift: 'wave', x, y, hit: false }, stops = i => { for (const k of [-1, 0, 1]) there[(i + k + AV_PUFFS) % AV_PUFFS] = false; };
  o.r = () => 16 + (cb.g - g0) * AV_RUNS; const at = i => { const [ux, uy] = uv(i * 360 / AV_PUFFS), r = o.r(); return [Math.round(x + ux * r), Math.round(y + uy * r * 0.66)]; };
  o.holds = (px, py, more = 0) => { const dx = px - x, dy = (py - y) / 0.66; return Math.abs(Math.hypot(dx, dy) - o.r()) < AV_BAND + more && there[(Math.round(Math.atan2(dy, dx) / 6.2832 * AV_PUFFS) + AV_PUFFS) % AV_PUFFS]; }; o.goes = () => { o.until = cb.g; };
  o.update = () => {
    const r = o.r(); if (r > 330) { o.goes(); return; }
    for (let i = 0; i < AV_PUFFS; i++) if (there[i]) {
      const [px, py] = at(i); if (px < CB.L + 2 || px > CB.R - 2 || py < 38 || py > 302) { there[i] = false; continue; } if (r <= 24) continue;
      if (avPost(px, py, 4, 4)) { stops(i); continue; } const q = avAll('heap').find(p => p.holds(px, py)); if (q) { if (!broken.has(q)) { broken.add(q); q.wears(); } stops(i); }             // nothing gets past a column, or a heap
    }
    if (!o.hit && r >= AV_LOW) { const A = avMove('thump'); o.hit = !!avHarms(A.name, 'wave', o.holds, A.wave, x, y); }
  };
  o.drawList = () => {
    const r = o.r(), k = r < 26 ? 0 : r < AV_LOW ? 1 : r < 98 ? 2 : r < 134 ? 3 : 4, up = [2, 3, 5, 7, 9][k], beat = Math.floor(cb.g / 66), list = [];
    for (let i = 0; i < AV_PUFFS; i++) if (there[i]) { const [px, py] = at(i); list.push({ y: py, draw: ctx => blit(ctx, AV_PIC.puff, (beat + i) % 6 * 36, k * 36, 36, 36, px - 18, py - 18 - up) }); } return list;
  };
  return bdAdd(o);
}

// ---- Tumble: he curls up, and comes himself, and every time he has crossed the floor he is bigger
function avAims(e, a) {                                // right at him, and as far as the floor goes; if a column stands in the way, that is as far as he gets
  const K = avOf(), h = cb.hero, r = avSize(), room = [CB.L + r - 2, 46 + r * 0.4, CB.R + 2 - r, 296]; let [ux, uy] = bdUnit(h.x - e.x, h.y - e.y), [gx, gy] = avKept(room, e.x, e.y); if (!ux && !uy) uy = 1; K.post = null;
  for (let i = 0; i < 340 && !K.post; i++) {
    const x = gx + ux * 2, y = gy + uy * 2;
    if (!avIn(room, x, y)) { if (i >= 8) break; const q = avKept(room, gx + Math.sign(120 - gx) * 2 * Math.abs(uy), gy + Math.sign(170 - gy) * 2 * Math.abs(ux)); [ux, uy] = q[0] !== gx || q[1] !== gy ? bdUnit(q[0] - gx, q[1] - gy) : [-ux, -uy]; continue; }             // (he lies right at that wall: along it, then)
    gx = x; gy = y; if (i > 4) K.post = avPost(x, y, r * 0.75, r * 0.4) ?? null;
  }
  K.way = [ux, uy]; K.goal = [gx, gy]; e.aim = glDir(Math.atan2(uy, ux) * 180 / Math.PI) * 45; avTurned(e); K.mark = avLane(Math.round(e.x), Math.round(e.y), gx, gy, r * 0.8); avEnter(e, a, 'locks');
}
function avTumbles(e, a, step) {
  const K = avOf(), r = avSize(), A = avMove('tumble'), bx = e.x, by = e.y, d = Math.hypot(K.goal[0] - bx, K.goal[1] - by), v = Math.min(d, AV_ROLLS * step); if (d > 0) { e.x += (K.goal[0] - bx) / d * v; e.y += (K.goal[1] - by) / d * v; } K.spin += v / r;
  for (let i = 0; i < 3; i++) K.snow.turns(bx + (e.x - bx) * i / 2, by + (e.y - by) * i / 2, r * 0.58, 0); if (Math.random() < step / 83) avPuff(e.x - K.way[0] * r * 0.8, e.y - K.way[1] * r * 0.8, 2 + Math.min(K.leg, 1), true); for (const o of avAll('heap')) if (o.holds(e.x, e.y, r * 0.7)) o.breaks();
  if (cb.g >= (a.missed ?? 0) && avHarms(A.name, 'roll', (x, y) => Math.hypot(x - e.x, (y - e.y) / 0.6) < r * 0.78 + 5, A.dmg, e.x, e.y)) a.missed = cb.g + 600; if (d - v > 1) return;
  K.left--; cb.shake = { from: cb.real, ms: 260, amp: K.post ? 4 : 3 }; if (K.post) { avShakes(K.post); cbLog(`${BOSSES[e.boss].name}: BONK, into the column · DAZED`); avOut(e, a); } else if (K.left <= 0) avOut(e, a); else { K.leg++; avPuffs(e, 6, r); avSpreads(e, e.x, e.y, r + 14, AV_SHEDS[avHalf(e)], 0.7, Math.atan2(170 - e.y, 120 - e.x) * 180 / Math.PI, 110); avAims(e, a); }
}
function avOut(e, a) {                                 // out of all that snow; and it all goes round
  const K = avOf(), x = e.x, y = e.y; avBurst(x, y + 1, true); avClods(x, y, 18, 30, 40); [e.x, e.y] = avStand(x, y); K.spin = 0; avDazes(e, a, AV_DIZZY[K.post ? 1 : 0]);
  for (let i = 0, t = Math.random() * 360; i < 3; i++) { const [ux, uy] = uv(t + i * 120); avHeaps(e, x + ux * 58, y + uy * 40, [3, 2, 1][i]); }
}
function avDazes(e, a, ms) { avOf().dizzy = ms; e.aim = [0, 1, 2, 3, 4, 3, 2, 1][glDir(e.aim)] * 45; avTurned(e); avEnter(e, a, 'dazed'); }           // he sits down with his face to us: how it all goes round in his eyes is to be seen

// ---- Snow Angel: up he goes, down he comes flat on his belly
function avLoomsUp(e, a) {
  const K = avOf(), [ax, ay] = avKept(AV_FLOP, e.x, e.y), [bx, by] = avKept(AV_FLOP, cb.hero.x, cb.hero.y); K.at = [(ax + bx) / 2, (ay + by) / 2]; K.shade = { x: Math.round(K.at[0]), y: Math.round(K.at[1]), born: cb.g, grows: avLong(e, 'looms'), locked: null, printed: false }; avEnter(e, a, 'looms');
}
function avFlops(e, a) {
  const K = avOf(), h = cb.hero, A = avMove('angel'); K.left--; e.x = K.shade.x; e.y = K.shade.y; e.aim = 90; avTurned(e); K.shade.locked = null; K.shade.born = -1e9; a.missed = 0; avEnter(e, a, 'sweeps'); cb.shake = { from: cb.real, ms: 360, amp: 6 }; K.snow.turns(e.x, e.y - 4, 52, 1); K.mark.landed = cb.g; avCrown(e.x, e.y, AV_FLOPR - 14, 12);
  for (let i = 0; i < 7; i++) avPuff(e.x - 72 + i * 24, e.y + 26 - 6 * Math.abs(i - 3), 3); avClods(e.x, e.y, 16, 74, 6); for (const o of avAll('heap')) if (K.mark.holds(o.x, o.y)) o.breaks();
  avSpreads(e, e.x, e.y - 4, 44, AV_ROUND[avHalf(e)], LC_LEAN, Math.random() * 360);
  if (avHarms(A.name, 'flop', K.mark.holds, A.dmg, e.x, e.y + (h.y < e.y ? 10 : -10))) a.missed = cb.g + 500;
}
function avGetsUp(e, a) {
  const K = avOf(); if (K.shade) { K.prints = K.prints.filter(q => Math.hypot(q.x - e.x, q.y - e.y) >= 90); K.shade.printed = true; K.prints.push(K.shade); K.shade = null; } if (K.left > 0) { avLooks(e); avTurned(e); avEnter(e, a, 'crouches'); } else avEnter(e, a, 'wakes');
}

// ---- The Slide: all winter's snow has gathered over the back wall, and he pounds on the floor until it breaks off
function avSlides(e, a) {
  const K = avOf(); K.mark = null; K.waves = 1; K.hangs = 3; K.off = false; K.cracked = cb.g; cb.shake = { from: cb.real, ms: AV_QUAKE, amp: 2 }; avSays(e.x, e.y - 66, 'RRRUMBLE!'); avEnter(e, a, 'slides'); avWave(e, false);
  cbAt(cb.g + AV_QUAKE, () => { if (cb.drift !== K) return; K.cracked = null; K.off = true; cb.shake = { from: cb.real, ms: 900, amp: 4 }; });
}
function avWave(e, gaps) {                             // three tongues or four, one of them at him. The second wave runs where the first did not
  const x = bdHeld(cb.hero.x, CB.L + 44, CB.R - 44), was = avAll('slide').map(o => o.x1), ends = [];
  if (gaps) { for (let q = CB.L + 30; q <= CB.R - 30; q += 5) if (was.every(w => Math.abs(w - q) > 54) && ends.every(w => Math.abs(w - q) > 90)) ends.push(q); } else for (let i = -5; i < 6; i++) ends.push(x + i * 112);
  for (const q of ends) if (q >= CB.L + 30 && q <= CB.R - 30) avSlide(e, q);
}
function avSlide(e, x1) {                              // where it breaks off it is as narrow as a crack in the wall, and down here as broad as a street. It parts at what stands in its way, and behind that there is a quiet place
  const g0 = cb.g, x0 = bdHeld(x1 - 30 + Math.random() * 60, CB.L + 20, CB.R - 20), long = CB.H - AV_TOP, o = { drift: 'slide', x1, missed: 0 }, k = y => (y - AV_TOP) / long, middle = y => x0 + (x1 - x0) * k(y), half = y => AV_NARROW + (AV_BROAD - AV_NARROW) * k(y); let lees = [], key = null, laid = AV_TOP, flung = 0;
  const quiet = (x, y) => lees.some(([lx, ly, lw]) => { const down = y - ly; if (down <= -2 || down >= AV_LEE) return false; const w = lw * (1 - 0.75 * Math.max(0, down) / AV_LEE), side = x > lx ? 1 : -1, edge = middle(y) + side * half(y) - lx; return Math.abs(x - lx) < w || Math.abs(edge) < w + 7 && edge * side > 0; });
  const holds = (x, y) => y >= AV_TOP && Math.abs(x - middle(y)) <= half(y) && !quiet(x, y); o.comes = () => AV_TOP + (cb.g - g0 - AV_QUAKE) * AV_FLOW; o.holds = (x, y) => holds(x, y) && y > o.comes() - AV_LONG; o.goes = () => { o.until = cb.g; };
  o.update = () => {
    const ms = cb.g - g0;
    if (ms < AV_QUAKE) {                               // it is still to come
      const now = [...avCols().map(c => [c.x, c.y0, 13]), ...avAll('heap').filter(q => q.broke === null).map(q => [q.x, q.y - 4, 6 + AV_WIDE[q.size] * 0.7]), ...(avHere(e) ? [[Math.round(e.x), Math.round(e.y) - 8, 27]] : [])]; if (now.join() !== key) { key = now.join(); lees = now; o.mark = avMark([Math.min(x0 - AV_NARROW, x1 - AV_BROAD), AV_TOP, Math.max(x0 + AV_NARROW, x1 + AV_BROAD), CB.H - 1], holds, (x, y, f) => k(y) <= f); } o.mark.fill = ms / AV_QUAKE; return;
    }
    o.mark = null; const y = o.comes(); if (y - AV_LONG > CB.H + 8) { o.goes(); return; } const K = avOf(); while (laid < Math.min(Math.floor(y) - 40, CB.H)) { K.snow.row(laid, middle(laid) - half(laid), middle(laid) + half(laid), 2); laid++; }              // and new snow lies there
    if (y > flung + 22 && y < CB.H) { flung = y; avClods(middle(y), y, 5, half(y) * 1.1, 10, 6); } K.prints = K.prints.filter(q => !(y > q.y && holds(q.x, q.y)));
    if (cb.g >= o.missed) { const A = avMove('slide'), h = cb.hero; if (avHarms(A.name, 'slide', (px, py) => py < y + 4 && py > y - AV_LONG && holds(px, py), A.dmg, h.x, h.y - 12)) o.missed = cb.g + 700; }
  };
  o.floor = ctx => o.mark?.draw(ctx); o.drawList = () => {              // cloud upon cloud of it: the highest at its front, and the last of it only crumbs
    if (cb.g - g0 < AV_QUAKE) return []; const y = o.comes(), beat = Math.floor(cb.g / 66), list = [];
    for (let row = 0; row < 9; row++) {
      const back = y - row * AV_LONG / 9; if (back <= AV_TOP + 2 || back >= CB.H + 8) continue; const n = bdHeld(Math.round(half(back) / 7), 1, 7), s = bdHeld(Math.floor(half(back) / 9) + 1 - (row > 2) - (row > 4) - (row > 6), 0, 4);
      for (let c = 0; c < n; c++) { const i = row * 6 + c, u = n === 1 ? 0 : bdHeld((2 * c + row % 2 * 0.8 - 0.4) / (n - 1) - 1, -1, 1), px = Math.round(middle(back) + u * half(back)), py = Math.round(back - 6 * u * u + 3 * Math.sin(i * 2.4 + beat * 0.3)); if (!quiet(px, py)) list.push({ y: py, draw: ctx => blit(ctx, AV_PIC.puff, (beat + i * 2 + row) % 6 * 36, s * 36, 36, 36, px - 18, py - 27) }); }
    } return list;
  };
  return bdAdd(o);
}

// ---- the snow on the floor: white, trodden down, or gone. What rolls takes it along, what walks treads it down, and it snows again
function avSnow() {
  const W = CB.W, H = CB.H, pad = () => Object.assign(document.createElement('canvas'), { width: W, height: H }).getContext('2d'), S = { lies: new Uint8Array(W * H).fill(2), white: pad(), trod: pad(), seen: pad(), began: null, hard: false, stale: true, heals: 0, steps: new Map() }; S.white.fillRect(0, 0, W, H);
  S.stage = () => S.began === null ? -1 : Math.min(4, Math.floor((cb.g - S.began) / 300)); S.on = (x, y) => { x = Math.floor(x) - CB.L; y = Math.floor(y); return x >= 0 && x < W && y >= AV_TOP && y < H && S.lies[y * W + x] > 0; };
  S.row = (y, x0, x1, to) => { x0 = Math.max(0, Math.floor(x0) - CB.L); x1 = Math.min(W - 1, Math.floor(x1) - CB.L); if (y < AV_TOP || y >= H || x1 < x0) return; S.lies.fill(to, y * W + x0, y * W + x1 + 1); for (const [c, v] of [[S.white, 2], [S.trod, 1]]) c[to === v ? 'fillRect' : 'clearRect'](x0, y, x1 - x0 + 1, 1); S.stale = true; };            // 2: new snow; 1: trodden down; 0: the bare stones
  S.turns = (x, y, half, to) => { const deep = Math.max(1, half * 0.6); x = Math.floor(x); y = Math.floor(y); for (let j = -Math.floor(deep); j <= deep; j++) { const w = Math.floor(half * Math.sqrt(Math.max(0, 1 - j * j / (deep * deep))) + 0.5); S.row(y + j, x - w, x + w, to); } };            // a round spot of it, as flat as the ground
  S.share = (x, y, half, [ux, uy]) => { let n = 0; for (let i = -2; i <= 2; i++) if (S.on(x + uy * half * i / 2, y - ux * half * i / 2)) n++; return n / 5; }; return S;                   // how much of its way there is white, 0 to 1
}
function avTreads(who, every, apart, hx, hy) {          // one print after the other, left and right; where the stones are bare it leaves none
  const S = avOf().snow, last = S.steps.get(who) ?? [who.x, who.y, 1], dx = who.x - last[0], dy = who.y - last[1]; if (S.steps.has(who) && Math.hypot(dx, dy) < every) return; S.steps.set(who, [who.x, who.y, -last[2]]);
  const [ux, uy] = bdUnit(dx, dy), x = Math.round(who.x + uy * apart * last[2]), y = Math.round(who.y - ux * apart * last[2] * 0.6); for (let j = -hy; j <= hy; j++) for (let i = -hx; i <= hx; i++) if ((Math.abs(i) < hx || Math.abs(j) < hy || hx < 2) && S.on(x + i, y + j)) S.row(y + j, x + i, x + i, 1);
}
function avSnows() {
  const S = avOf().snow, h = cb.hero; if (!h.held && !(h.toss && cb.g - h.toss.g0 < h.toss.ms)) avTreads(h, 9, 3, 1, 1); if (S.stage() < 4 || cb.g < S.heals) return; S.heals = cb.g + (S.hard ? 18 : 40);
  for (let i = 0; i < 14; i++) { const x = CB.L + 2 + Math.random() * (CB.W - 4), y = AV_TOP + 4 + Math.random() * (CB.H - AV_TOP - 6); if (!S.on(x, y)) { S.turns(x, y, 2 + Math.random() * 3, 2); return; } }                // it snows into the tracks
}
function avSeen(S) {                                   // what of it is to be seen: laid together anew only when something has changed. The snow over a bare place throws a lip of shade on it
  const im = img(AV_PIC.snow), W = CB.W, H = CB.H; if (!S.stale || !ready(im)) return S.seen.canvas; S.stale = false; const p = S.seen, mode = m => { p.globalCompositeOperation = m; }, lay = (c, y = 0) => p.drawImage(c.canvas, 0, y), sheet = (c, f) => c.drawImage(im, f * 640 + CB.L + 200, 0, W, H, 0, 0, W, H);          // (its drawings are as wide as the game's field)
  mode('source-over'); p.clearRect(0, 0, W, H); for (const d of [1, 2]) { lay(S.white, d); lay(S.trod, d); } mode('destination-out'); lay(S.white); lay(S.trod); mode('source-in'); p.fillStyle = '#546094'; p.fillRect(0, 0, W, H); mode('destination-in'); sheet(p, 4); mode('source-over');
  for (const [mask, f] of [[S.white, 4], [S.trod, 5]]) { const q = glPad('winter', W, H); q.drawImage(mask.canvas, 0, 0); q.globalCompositeOperation = 'source-in'; sheet(q, f); p.drawImage(q.canvas, 0, 0); } return p.canvas;
}
function avFloor(ctx) {                                // over the floor, under everyone: the snow, what hangs over the wall, his prints, what is red, and he, when he lies on his belly
  const K = cb.drift, im = img(AV_PIC.snow); if (!K || K.snow.began === null || !ready(im)) return; const e = avIt(), a = avAct(e), n = K.snow.stage(); cbPic(ctx, AV_PIC.far, n, 0); if (n < 4) ctx.drawImage(im, n * 640 + CB.L + 200, 0, CB.W, CB.H, CB.L, 0, CB.W, CB.H); else ctx.drawImage(avSeen(K.snow), CB.L, 0);
  if (n >= 3 && !K.off) blit(ctx, AV_PIC.cornice, 0, (K.cracked === null ? K.hangs : 4 + Math.min(2, Math.floor((cb.g - K.cracked) / 180))) * 64, 800, 64, -280, -24);
  const flat = (f, x, y) => blit(ctx, AV_PIC.angel, f % 8 * 160, Math.floor(f / 8) * 120, 160, 120, x - 80, y - 64); for (const q of K.prints) flat(13, q.x, q.y); const s = K.shade; if (s) flat(8 + (s.locked === null ? Math.min(2, Math.floor(3 * (cb.g - s.born) / s.grows)) : 3 + Math.floor((cb.g - s.locked) / 66) % 2), s.x, s.y);
  for (const o of cb.objs) if (o.floor && o.until > cb.g) o.floor(ctx); K.mark?.draw(ctx);
  if (e && !e.dead && (a?.st === 'sweeps' || a?.st === 'lies')) { const f = avFlat(e, a), x = Math.round(e.x), y = Math.round(e.y); flat(f, x, y); if (cb.g < e.flashUntil) bwLit(ctx, AV_PIC.angel, f, 0, 160, 120, x - 80, y - 64); }
}
function avHim(ctx, e) {                               // asleep under his heap of snow, or rolled up
  const a = avAct(e), K = cb.drift, x = Math.round(e.x), y = Math.round(e.y); if (!a || !K || e.dead) return;
  if (['sleeps', 'peeps', 'stirs'].includes(a.st)) { const j = Math.floor(cb.g / 66) % 2, f = K.shaken !== null ? 6 + j : K.opened !== null ? Math.min(5, 4 + Math.floor((cb.g - K.opened) / 166)) : [0, 1, 2, 3, 3, 2, 1, 0][Math.floor(cb.g / 210) % 8]; blit(ctx, AV_PIC.sleeper, f * 112, 0, 112, 96, x - 56 + (K.shaken !== null ? 2 * j - 1 : 0), y - 72); }
  else if (a.st === 'locks' || a.st === 'tumbles') {
    const n = Math.min(2, K.leg), r = AV_BALLS[n], row = n * 8 + glDir(Math.atan2(K.way[1], K.way[0]) * 180 / Math.PI), f = (Math.floor(K.spin / 0.7854) % 8 + 8) % 8, j = a.st === 'locks' && cb.g - a.g0 > avLong(e, 'locks') / 2 ? Math.floor(cb.g / 50) % 2 : 0; groundShadow(ctx, x, y, r, r * 0.45);
    blit(ctx, AV_PIC.ball, f * 128, row * 128, 128, 128, x - 64 + j, y - 110); if (cb.g < e.flashUntil) bwLit(ctx, AV_PIC.ball, f, row, 128, 128, x - 64 + j, y - 110);
  }
}
const AV_STAR = ['..#..', '.###.', '#####', '.###.', '..#..'];
function avStars(ctx, e, near) {                       // round and round his head, while it all goes round in it
  if (avAct(e)?.st !== 'dazed' || e.dead) return; for (let i = 0; i < 4; i++) { const t = cb.g * 0.0052 + i * Math.PI / 2; if (Math.sin(t) >= 0 !== near) continue; const x = Math.round(e.x + 24 * Math.cos(t)) - 2, y = Math.round(e.y + 6 * Math.sin(t) - 60 + 2 * Math.sin(cb.g * 0.004 + i)) - 2; for (let j = 0; j < 5; j++) for (let k = 0; k < 5; k++) if (AV_STAR[j][k] === '#') { ctx.fillStyle = Math.abs(j - 2) + Math.abs(k - 2) > 1 ? '#ffa644' : '#ffe89e'; ctx.fillRect(x + k, y + j, 1, 1); } }
}

// ---- small things
function avOnce(name, w, h, ax, ay, n, row, ms, x, y, low) { const g0 = cb.g; x = Math.round(x); y = Math.round(y); bdAdd({ y, ground: !!low, until: g0 + n * ms, draw: ctx => blit(ctx, AV_PIC[name], Math.floor((cb.g - g0) / ms) * w, row * h, w, h, x - ax, y - ay) }); }          // a row of drawings, one after another, and gone
const avBurst = (x, y, big = false) => avOnce('burst', 128, 96, 64, 72, 8, big ? 1 : 0, AV_STEP, x, y), avPuff = (x, y, size, low = false) => avOnce('puff', 36, 36, 18, 18, 6, size, 66, x, y, low);
function avClods(x, y, n, wide, high, up = 0) {        // bits of snow, from all over a thing so wide and so high (and so far up): they fly, they turn, and they lie there for a while
  const g0 = cb.g, r = (a, b) => a + Math.random() * (b - a), bits = Array.from({ length: n }, (_, i) => { const t = 6.2832 * (i + Math.random()) / n, q = wide * Math.random(), v = r(20, 74), z = up + Math.random() * high, vz = r(30, 110); return { px: Math.cos(t) * q, py: Math.sin(t) * q * 0.5, vx: Math.cos(t) * v, vy: Math.sin(t) * v * 0.5, z, vz, kind: Math.floor(Math.random() * 4), ms: (vz + Math.sqrt(vz * vz + 660 * z)) / 330 * 1000 }; });
  bdAdd({ over: true, until: g0 + Math.max(...bits.map(b => b.ms)) + 460, draw: ctx => bits.forEach((b, i) => {
    const ms = Math.min(cb.g - g0, b.ms), t = ms / 1000, late = cb.g - g0 - b.ms; if (late >= 460) return; const f = late < 0 ? (Math.floor(cb.g / 66) + i) % 4 : late < 230 ? 4 : 5; blit(ctx, AV_PIC.clod, f * 14, b.kind * 14, 14, 14, Math.round(x + b.px + b.vx * t) - 7, Math.round(y + b.py + b.vy * t - Math.max(0, b.z + b.vz * t - 165 * t * t)) - 7); }) });
}
function avSays(x, y, text, rises = false) {           // letter by letter, snowed in: out of his mouth, in a bow over his head, and off, as snow off a roof. Or it rises, as a snore does
  const g0 = cb.g, n = text.length; x = Math.round(x); y = Math.round(y); bdAdd({ over: true, until: g0 + n * 110 + 1500, draw: ctx => { for (let i = 0; i < n; i++) {
    const ms = cb.g - g0 - i * 55; let px = 0, py = 0, f = 0; if (ms < 0) continue;
    if (rises) { if (ms > 1300) continue; px = 3 * Math.sin(ms / 170) + ms * 0.012; py = -ms * 0.028; f = Math.floor(ms / 332) % 2; }
    else { const k = Math.min(1, ms / 220), s = 1 - (1 - k) * (1 - k), late = ms - 900 - i * 55; if (late > 360) continue; px = (i - (n - 1) / 2) * 13 * s + (k >= 1 && ms < 760 ? Math.round(1.3 * Math.sin(ms / 23 + i * 2)) : 0); py = (-26 - 8 * Math.sin(Math.PI * i / Math.max(1, n - 1))) * s - 10 * Math.sin(Math.PI * k) + (late > 0 ? 0.0004 * late * late : 0); f = ms < 330 || late > 0 ? 1 : 0; }
    blit(ctx, AV_PIC.word, ('GRUMBLE!Z'.indexOf(text[i]) * 2 + f) * 22, 0, 22, 26, Math.round(x + px) - 11, Math.round(Math.max(20, y + py)) - 20); } } });
}
const avMany = K => Math.round(K.many * STAGE.W / 280);             // (it snows on all that is seen, and as thick as over a floor of 280 px)
function avFlies(step, K = avOf()) {                   // it snows: far ones, small and slow, and near ones
  const F = K.flakes, dt = step / 1000, all = avMany(K); if (F.length < all) F.push([STAGE.X + Math.random() * (STAGE.W + 20), Math.random() * -40, Math.floor(Math.random() * 3), Math.random() * 6.283]); else if (F.length > all) F.pop();
  for (const b of F) { b[0] += (K.wind * (0.6 + 0.4 * b[2]) + 7 * Math.sin(cb.g * 0.0012 + b[3])) * dt; b[1] += (26 + 17 * b[2] - 0.5 * K.wind) * dt; if (b[1] > 306) { b[0] = STAGE.X + Math.random() * (STAGE.W + 40); b[1] = -3; } }
}
function avFlakes(ctx, K = avOf()) { for (const [x, y, near] of K.flakes) { ctx.fillStyle = ['#9aaed6', '#c4d4f0', '#ffffff'][near]; const s = near < 2 ? 1 : 2; ctx.fillRect(Math.round(x), Math.round(y), s, s); } }

// ---- the end: the mountain sits down; he shakes it off, yawns, and sleeps across the path like a giant pillow. It snows softly
function avEnd(e) {
  const K = cb.drift, B = BOSSES[e.boss], a = avAct(e); if (!K || !B.winter) return; for (const o of avAll('ball')) o.lets(); if (a && ['looms', 'falls'].includes(a.st)) [e.x, e.y] = K.at; [e.x, e.y] = avStand(e.x, e.y); if (K.shade && ['sweeps', 'lies'].includes(a?.st)) K.prints.push(K.shade);
  e.away = e.outside = false; e.gbLift = 0; K.shade = K.mark = null; K.cracked = null; K.off = true; K.many = 30; K.wind = -4; K.snow.hard = false; for (const o of cb.objs) if (o.drift && o.until > cb.g) o.goes(); avClods(e.x, e.y, 14, 26, 50);
  bdAdd({ over: true, until: e.diedAt + 150 + CB_CRASH * B.anims.death[2], update: step => { const to = bdHeld(e.x, CB.L + 84, CB.R - 82); e.x += bdHeld(to - e.x, -0.12 * step, 0.12 * step); } });                // (he reels to where he has room to lie)
}

// ---- the demo's Lio: near him, off what is red, small snowballs back to him, out of the big ones' way, through the ring, and behind something when it all comes down
function avBot(h) {
  const K = cb.drift, e = K && avIt(); if (!e || e.dead) return false;
  const a = avAct(e), st = a?.st, still = () => { cb.move = [0, 0]; return true; }, to = (x, y, s = 1) => { const [ux, uy] = bdUnit(x - h.x, y - h.y); cb.move = [ux * s, uy * s]; return true; }, tap = o => { cb.move = [0, 0]; h.aim = angTo(h, o); h.face = dirOf8(h.aim); if (cb.g >= cb.botNext) { cb.botNext = cb.g + 230; cbTap(); } return true; }, may = () => cb.steps > 0 && cb.g - cb.lastStep > 400;
  if (h.held) { if (cb.g >= cb.botNext && cb.g - h.held.by.since > 420) { cb.botNext = cb.g + 230; cbTap(); } return still(); }
  const slides = avAll('slide'), red = []; if (K.mark && K.mark.landed === null) red.push(K.mark.holds); for (const o of slides) red.push(o.holds);
  if (st === 'looms') red.push((x, y) => lcFar(...K.at, x, y) < AV_FLOPR); if (st === 'sweeps') red.push((x, y) => [0, 1, 2, 3].some(i => avUnder(i, x - e.x, y - e.y)));
  if (st === 'tumbles') red.push((x, y) => segDist({ x, y }, e, { x: K.goal[0], y: K.goal[1] })[0] < avSize() + 9);
  const holds = (x, y) => red.some(is => is(x, y)), near = (x, y) => [[0, 0], [5, 0], [-5, 0], [0, 4], [0, -4]].some(([dx, dy]) => holds(x + dx, y + dy));
  for (const o of avAll('wave')) { const d = Math.hypot(h.x - o.x, (h.y - o.y) / 0.66), gap = d - o.r(); if (gap < -8 || gap > 70 || d < AV_LOW - 14) continue; if (d < AV_LOW + 24) return to(o.x, o.y); if (gap < 15 && o.holds(h.x, h.y, 8) && may()) { to(o.x, o.y); cbStep(); return true; } }
  if (near(h.x, h.y)) {                                // the nearest place that is not red
    let best = null, least = 1e9; for (let i = 0; i < 24; i++) for (const r of [12, 22, 32, 44, 58, 74, 92]) { const [ux, uy] = uv(i * 15), x = h.x + ux * r, y = h.y + uy * r; if (r < least && !blocked(x, y, 5) && !near(x, y)) { least = r; best = [x, y]; } }
    if (best && least > 20 && holds(h.x, h.y) && may() && (st === 'falls' || st === 'tumbles' && Math.hypot(h.x - e.x, h.y - e.y) < avSize() + 34 || slides.some(o => o.comes() > h.y - 26 && o.comes() < h.y + 10))) { to(...best); cbStep(); return true; } return best ? to(...best) : still();
  }
  const comes = avAll('ball').filter(o => !o.sent).map(o => { const dx = h.x - o.x, dy = h.y - o.y, on = dx * o.way[0] + dy * o.way[1], off = dy * o.way[0] - dx * o.way[1]; return { o, on, off, d: Math.hypot(dx, dy) }; }).filter(q => q.on > -4 && q.d < 84 && Math.abs(q.off) < q.o.r + 10).sort((p, q) => p.d - q.d)[0];
  if (comes) { const { o, off, d } = comes; if (o.r <= AV_SMALL) { if (d < (cbMelee() ? 26 : 64)) return tap(o); return still(); } const s = off >= 0 ? 1 : -1, x = h.x - o.way[1] * s * 14, y = h.y + o.way[0] * s * 14; if (blocked(x, y, 5)) return d < 30 ? tap(o) : to(h.x + o.way[1] * s * 14, h.y - o.way[0] * s * 14); return to(x, y); }
  if (slides.length || e.away || e.outside || st === 'roars') return still();
  if (!cb.move.some(Boolean) && avWalled(h.x, h.y - 10)) return to(h.x + 12, h.y);
  return false;
}
