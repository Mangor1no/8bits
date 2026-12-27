// Keeper of the Light preview page: the Bog Wyrm's moves. Its marsh was drained, and it wears the last of the mud: what is dark is wet, keep off; what is
// pale is dry, and one blow breaks it. The same moves as in the game, with its times and measures (game/scripts/actors/bog_wyrm.gd, mire.gd; pictures:
// art/src/handdrawn/bogwyrm/things.py, whole.py). Lio walks here at 64 px a second, there at 76: what he has to outrun is slower here by as much.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const BW_SHAPES = ['plunge', 'mudrain', 'husk', 'breach', 'seam', 'swallow'];
const BW_PIC = Object.fromEntries(['leap', 'loop', 'hole', 'heave', 'burst', 'gob', 'shard', 'maw', 'swirl', 'marsh', 'lily', 'word'].map(k => [k, `enemies/bog-wyrm-${k}.png`]));
// its states: ms in the first and the second half of the fight, the action, and which of its drawings are up over that time (null: it loops, or has a way of its own)
const BW_OWN = {
  cracks: [1200, 1200, 'idle', null], circles: [1700, 1700, 'idle', null], comes: [900, 780, 'idle', null], rises: [498, 498, 'rise', [0, 1, 2, 3, 4, 5]], roars: [1328, 996, 'rise', [2, 3, 2, 3, 2, 3, 2, 3, 2, 3, 2, 3, 4, 4, 5, 5]],
  rears: [760, 620, 'snap_windup', [0, 1, 2, 3]], snaps: [1235, 1015, 'snap', null], swells: [498, 415, 'shake_windup', [0, 1, 2]], shakes: [664, 664, 'shake', [0, 1, 2, 3, 4, 5, 6, 7]], dries: [1900, 1600, 'dry', null],
  breaks: [332, 332, 'burst', [0, 1, 2, 3]], dazed: [2200, 1900, 'daze', null], dives: [415, 415, 'dive', [0, 1, 2, 3, 4]], slips: [420, 300, 'idle', null], hunts: [1000, 800, 'idle', null], locks: [760, 640, 'idle', null], leaps: [996, 996, 'idle', null],
  threads: [900, 760, 'idle', null], sews: [0, 0, 'idle', null], holds: [2300, 1900, 'idle', null], pulls: [0, 0, 'idle', null], whirls: [3300, 3500, 'idle', null], shuts: [415, 415, 'idle', null],
  gulps: [498, 498, 'gulp', [0, 1, 2, 3, 4, 5]], chews: [1992, 1992, 'chew', null], spits: [498, 498, 'spit', [0, 1, 2, 3, 4, 5]],
};
const BW_UNDER = ['cracks', 'circles', 'comes', 'slips', 'hunts', 'locks', 'leaps', 'threads', 'sews', 'holds', 'pulls', 'whirls', 'shuts'];                // it is under the floor
const BW_STEP = 83, BW_FLAT = 0.5;                     // ms: a drawing; it is drawn on ground as flat as this
const BW_FLOOR = [CB.L + 14, 54, CB.R - 14, 290], BW_ROOM = [CB.L + 44, 96, CB.R - 44, 268], BW_POOL = [CB.L + 134, 136, CB.R - 134, 210], BW_SPOT = [120, 128];          // where its holes can be, where it can come up, where its mouth can open
const BW_TURNS = ['breach', 'stitch', 'gulp'], BW_JUMPS = [3, 4], BW_TIMES = [2, 3], BW_TUNNEL = [0.116, 0.135];                // what it does under the floor, in turn; how often it leaps, and strikes; px a ms
const BW_STRIKES = 52, BW_HEAD = 44, BW_NEAR = 92, BW_COMES = 42;          // px ahead: so far its head comes down, on a ring so wide; it strikes at who is as near as this; and it comes up on a ring so wide
const BW_LEAP = 44, BW_LEAPS = [-22, 6, 32, 54, 73, 92, 112, 137, 164, 191, 219, 246], BW_ARC = 141.4, BW_BODY = 122, BW_RINGS = [40, 36];                  // px from the middle of a leap to its holes; how far its nape has come in each drawing; that way; the wyrm
const BW_STITCH = 30, BW_GAP = 30, BW_BAND = 26, BW_SEWS = [250, 200], BW_TIGHT = 620, BW_SLAMS = [170, 130];              // px from the middle of a stitch to its holes, and between two; ms from one to the next, until the first comes down, and from that to the next
const BW_WIDE = 130, BW_DRAWS = [0.049, 0.02], BW_LIPS = 26;                // px: so wide its mud turns; px a ms: it draws him, close to its mouth and at its edge; there he goes down
const BW_GOBS = [18, 28], BW_FLUNG = [7, 9], BW_MUD = 22, BW_HUSK = [66, 26], BW_WHOLE = 0.05, BW_BLOWS = 3;           // px: a gob's ring; its old coat, as it lies: how long, and half as wide; of its HP: what it feels when its whole coat breaks; from inside
const BW_LILIES = [[-73, 104], [318, 92], [49, 88], [-72, 170], [-2, 214], [192, 262], [313, 232], [317, 146], [188, 84], [66, 280], [-83, 268], [223, 148], [84, 160], [-118, 220], [260, 276], [363, 122], [117, 230], [-128, 134], [-22, 130], [368, 204], [340, 274], [-30, 252], [262, 192]];
const bwOf = () => cb.marsh ??= { on: false, cracked: null, flooded: null, middle: BW_SPOT, turn: 0, left: 0, shaken: false, cries: true, roused: false, way: 0, heaved: [-99, -99], kind: 0, ring: null, landing: null, dashes: [], seams: [], sewn: 0, blows: 0, blowAt: 0, maw: null, hole: null };
const bwIt = () => cb.enemies.find(o => o.boss && BOSSES[o.boss].mire);
const bwHalf = e => e.phase > 1 ? 1 : 0;
const bwLong = (e, st) => { const p = bwHalf(e), n = bwOf().seams.length; return st === 'sews' ? n * BW_SEWS[p] + 4 * BW_STEP : st === 'pulls' ? BW_TIGHT + n * BW_SLAMS[p] + 4 * BW_STEP : BW_OWN[st][p]; };
const bwAll = k => cb.objs.filter(o => o[k] && o.until > cb.g);            // its loops, gobs, old coats
const bwMove = id => gbAbility(BOSSES[bwIt().boss], id);
const bwFar = (ax, ay, bx, by) => Math.hypot(bx - ax, (by - ay) / BW_FLAT);
const bwWay = k => [Math.cos(k * Math.PI / 8), Math.sin(k * Math.PI / 8) * BW_FLAT];                       // one of the sixteen ways it is drawn in, from the right clockwise
const bwDeg = (x, y) => Math.atan2(y / BW_FLAT, x) * 180 / Math.PI;        // so it has to turn, for that
const bwIn = ([x0, y0, x1, y1], x, y) => x >= x0 && x <= x1 && y >= y0 && y <= y1, bwKept = ([x0, y0, x1, y1], x, y) => [bdHeld(x, x0, x1), bdHeld(y, y0, y1)];
const bwPut = (e, f, r, z) => { const t = (e.view ?? 2) * Math.PI / 4; return [e.x + f * Math.cos(t) - r * Math.sin(t), e.y + (f * Math.sin(t) + r * Math.cos(t)) * BW_FLAT - z]; };        // a place on it: so far ahead of its hole, to its right, and up
const bwClear = (ax, ay, bx, by, pad) => !lcBoxes().some(c => sgCuts(c, pad, pad, ax, ay, bx, by));
const bwPale = a => a?.kind === 'mire' && (a.st === 'dries' || a.st === 'shakes' && cb.g - a.g0 >= 5 * BW_STEP);
function bwStand(x, y) {                               // there, or as near to it as it has room to come up: not in a column, and not in a wall
  const cols = lcBoxes().map(([px, py, pw, ph]) => [px + pw / 2, py - ph / 2]), clear = (qx, qy) => cols.every(([cx, cy]) => Math.hypot((qx - cx) / 46, (qy - cy) / 26) >= 1), [px, py] = bwKept(BW_ROOM, x, y); if (clear(px, py)) return [Math.round(px), Math.round(py)];
  let best = BW_SPOT; for (const [cx, cy] of cols) for (let i = 0; i < 16; i++) { const [ux, uy] = uv(i * 22.5), q = [cx + ux * 47, cy + uy * 27]; if (bwIn(BW_ROOM, ...q) && clear(...q) && Math.hypot(q[0] - px, q[1] - py) < Math.hypot(best[0] - px, best[1] - py)) best = q; }
  return best.map(Math.round);
}

// ---- what is red on the floor, in hard pixels: a ring that fills inward, or a band that fills along itself
function bwMark([x0, y0, x1, y1], inside, rest) {      // inside(x, y, less): with a narrower edge; rest(x, y, k): not filled yet when so much of its time is over
  const scan = is => { const rows = {}; for (let y = Math.max(0, Math.floor(y0)); y <= Math.min(CB.H - 1, Math.ceil(y1)); y++) { let a = null, b = 0; for (let x = Math.floor(x0); x <= Math.ceil(x1); x++) if (is(x, y)) { a ??= x; b = x; } if (a !== null) rows[y] = [[a, b]]; } return rows; };
  const whole = scan((x, y) => inside(x, y, 0)), edge = lcEdge(whole, scan((x, y) => inside(x, y, 1.7))), parts = {}, M = { fill: 0, landed: null, shown: true, holds: (x, y) => inside(x, y, 0) };
  M.draw = ctx => {
    if (!M.shown) return; if (M.landed !== null && cb.g - M.landed >= 60) { M.shown = false; return; }
    const tone = M.landed === null ? LC_RED : LC_WHITE, k = Math.ceil(bdHeld(M.fill, 0, 1) * 4) / 4; ctx.fillStyle = tone; for (const [x, y, w] of edge) ctx.fillRect(x, y, w, 1);
    ctx.fillStyle = lcChecker(ctx, tone); for (const [x, y, w] of parts[k] ??= lcEdge(whole, k < 1 ? scan((x, y) => inside(x, y, 0) && rest(x, y, k)) : {})) ctx.fillRect(x, y, w, 1);
  };
  return M;
}
const bwDisc = (x, y, r) => Object.assign(bwMark([x - r, y - r * BW_FLAT, x + r, y + r * BW_FLAT], (px, py, less) => bwFar(x, y, px, py) <= r - less, (px, py, k) => bwFar(x, y, px, py) <= r * (1 - k)), { x, y, r });
function bwBand(x, y, dx, dy, w) {                     // from there, along that, so far to either side
  const gy = dy / BW_FLAT, len = Math.hypot(dx, gy), ux = dx / len, uy = gy / len, at = (px, py) => { const qx = px - x, qy = (py - y) / BW_FLAT; return [qx * ux + qy * uy, qx * uy - qy * ux]; }, wx = Math.abs(uy * w) + 1, wy = Math.abs(ux * w) * BW_FLAT + 1;
  return Object.assign(bwMark([Math.min(x, x + dx) - wx, Math.min(y, y + dy) - wy, Math.max(x, x + dx) + wx, Math.max(y, y + dy) + wy], (px, py, less) => { const [on, off] = at(px, py); return on >= less && on <= len - less && Math.abs(off) <= w - less; }, (px, py, k) => at(px, py)[0] > len * k), { x: x + dx / 2, y: y + dy / 2, r: w, out: [-uy, ux * BW_FLAT] });
}
const bwRed = () => { const K = cb.marsh; return !K ? [] : [K.ring, K.landing, ...K.dashes, ...bwAll('gob').map(o => o.ring), ...bwAll('husk').map(o => o.ring), ...bwAll('loop').map(o => o.taut)].filter(M => M?.shown && M.landed === null); };

// ---- how it goes on
function bwStart(e, A) {
  const K = bwOf(), a = e.act = { kind: 'mire', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true };
  if (!K.on) { bwBegins(e, a); return; }
  if (e.phase > 1 && !K.roused) { K.roused = true; K.turn = 1; bwRoars(e, a); return; }       // now it is angry: two seams at once
  bwNext(e, a);
}
function bwNext(e, a) {
  const K = bwOf(), h = cb.hero; if (K.left > 0 && bwFar(e.x, e.y, h.x, h.y) < BW_NEAR) { K.left--; bwRears(e, a); } else if (!K.shaken) { a.A = bwMove('shake'); a.flung = 0; bwEnter(e, a, 'swells'); } else bwEnter(e, a, 'dives');
}
function bwEnter(e, a, st) { a.st = st; a.g0 = cb.g; a.did = false; a.dazed = st === 'dazed'; e.since = cb.g; e.away = e.outside = BW_UNDER.includes(st); }
function bwRests(e, a, ms) { e.away = e.outside = false; bwOf().ring = null; a.end = cb.g; a.rest = ms; }
function bwBegins(e, a) {                              // the floor cracks, and dries out; and something goes round him under it
  const K = bwOf(); K.on = true; K.cracked = cb.g; e.view = e.want = 2; e.aim = 90; cb.shake = { from: cb.real, ms: 900, amp: 2 }; bwEnter(e, a, 'cracks');
  const flies = () => e.act?.kind === 'mire' && e.act.st === 'leaps' && !e.dead, at = () => Math.min(11, Math.floor((cb.g - e.act.g0) / BW_STEP));
  const o = bdAdd({ aims: () => flies() && at() > 0 && at() < 10, near: (x, y) => { if (!o.aims()) return { x: -999, y: -999 }; const [p, q] = bwSpan(e), t = segDist({ x, y }, p, q)[1]; return { x: p.x + (q.x - p.x) * t, y: p.y + (q.y - p.y) * t }; },       // all of it, in the air
    sortY: () => e.y, struck: () => { if (o.aims() && cb.g - (o.had ?? -999) > 150) { o.had = cb.g; bwFeels(e, 'In the air', 90); } }, update: () => { o.x = e.x; o.y = e.y; },
    draw: ctx => { if (!flies()) return; const x = Math.round(e.x) - 78, y = Math.round(e.y) - 84, f = at(), k = e.act.way; blit(ctx, BW_PIC.leap, f * 156, k * 132, 156, 132, x, y); if (cb.g < e.flashUntil) bwLit(ctx, BW_PIC.leap, f, k, 156, 132, x, y); } });
}
function bwLit(ctx, path, f, row, w, h, x, y) { const p = glPad('mire-white', 160, 160); blit(p, path, f * w, row * h, w, h, 0, 0); p.globalCompositeOperation = 'source-atop'; p.fillStyle = '#ffffff'; p.fillRect(0, 0, w, h); ctx.drawImage(p.canvas, 0, 0, w, h, Math.round(x), Math.round(y), w, h); }        // struck, for a moment
function bwFeels(e, what, dmg, src = [cb.hero.x, cb.hero.y]) { const [away, outside] = [e.away, e.outside]; e.away = e.outside = false; cbHit(e, { what, dmg, tier: 'light', el: CB_EL[cbStance()], src }); if (!e.dead && e.act) { e.away = away; e.outside = outside; } }
function bwHurt(e, h, notes) {                         // a blow on it (cbHit). Its dry coat breaks; and from inside each one counts
  const K = cb.marsh, a = e.act; if (!K || a?.kind !== 'mire') return;
  if (bwPale(a)) { h.dmg += e.max * BW_WHOLE; notes.push('ITS COAT BREAKS'); bwBreaks(e, a); }
  else if (['gulps', 'chews'].includes(a.st) && cb.g >= K.blowAt) { K.blowAt = cb.g + 230; notes.push(`from inside ${++K.blows}/${BW_BLOWS}`); if (K.blows >= BW_BLOWS) bwHiccups(e, a); }
  else if (a.st === 'dazed') bwShards(...bwPut(e, 4, 0, 0), 3, 14, 44);
}
function bwStep(e, step) {                             // one step of a move; at its end it rests (gbStep)
  const K = bwOf(), a = e.act, h = cb.hero, p = bwHalf(e), ms = cb.g - a.g0, all = bwLong(e, a.st), k = Math.min(1, ms / all), over = ms >= all, next = st => bwEnter(e, a, st), rest = BOSSES[e.boss].rest[p], down = ['gulps', 'chews'].includes(a.st) || a.st === 'spits' && !a.did;
  if (h.held?.by === e) { if (down) h.hidden = { from: 0, to: Infinity }; else bwLetsGo(e, 26); }
  switch (a.st) {
    case 'cracks': if (over) { e.x = -50; e.y = 90; next('circles'); } break;
    case 'circles': { const t = -2.4 + ms * 0.0042, r = 98 - 0.026 * ms; bwTunnels(e, ...bwKept(BW_FLOOR, h.x + Math.cos(t) * r, h.y + Math.sin(t) * r * BW_FLAT), 1.7, step); if (over) bwComes(e, a, ...BW_SPOT); } break;           // round him, closer and closer
    case 'comes': bwTunnels(e, ...a.goal, 1.3, step); if (K.ring) K.ring.fill = k; if (over) bwComesUp(e, a, true); break;
    case 'rises': if (over) { if (K.cries) { K.cries = false; bwRoars(e, a); } else bwRests(e, a, rest / 2); } break;
    case 'roars': if (over) { if (K.roused && !K.shaken) { K.shaken = true; next('dives'); } else bwRests(e, a, 300); } break;
    case 'rears': K.ring.fill = k; if (over) next('snaps'); break;
    case 'snaps': if (!a.did && ms >= BW_STEP) { a.did = true; bwSnaps(e, a); } if (over) bwRests(e, a, rest / 2); break;
    case 'swells': e.aim = bwDeg(h.x - e.x, h.y - e.y); if (over) next('shakes'); break;
    case 'shakes': while (a.flung < BW_GOBS[p] && ms >= 60 + a.flung * 540 / BW_GOBS[p]) bwGob(e, a.flung++); if (over) { K.shaken = true; next('dries'); } break;
    case 'dries': if (over) { bwHusk(e); next('slips'); } break;                      // nobody broke it: out it slips, down through its hole, and leaves its coat there
    case 'breaks': if (over) next('dazed'); break;
    case 'dazed': if (over) next('dives'); break;
    case 'dives': if (over) { bwHole(e.x, e.y, true, true).closes(200); bwGoesOn(e, a); } break;
    case 'slips': if (over) bwGoesOn(e, a); break;
    case 'hunts': bwTunnels(e, ...bwKept(BW_FLOOR, ...bdAhead(h, 300)), 1, step); if (over || ms >= 500 && Math.hypot(h.x - e.x, h.y - e.y) < 26) bwLocks(e, a); break;
    case 'locks': bwTunnels(e, ...a.from, 1.6, step); K.ring.fill = K.landing.fill = k; if (over) { [e.x, e.y] = [0, 1].map(i => Math.round((a.from[i] + a.goal[i]) / 2)); e.aim = bwDeg(a.goal[0] - a.from[0], a.goal[1] - a.from[1]); e.view = e.want = glDir(e.aim); next('leaps'); a.out = a.in = false; K.hole = bwHole(...a.from); bwOnce('burst', 128, 96, 64, 70, a.from[0], a.from[1] + 1); } break;
    case 'leaps': bwLeaps(e, a, ms); if (over) bwLanded(e, a); break;
    case 'threads': K.dashes.forEach((M, i) => { M.fill = k * 1.9 - 0.9 * i / K.dashes.length; }); { const [x, y, w] = K.seams[0], [ux, uy] = bwWay(w); bwTunnels(e, x - ux * BW_STITCH, y - uy * BW_STITCH, 1.6, step); } if (over) { K.sewn = 0; next('sews'); } break;         // dash by dash
    case 'sews': bwSews(e, a, ms, p); if (over) { K.dashes = []; next('holds'); for (const o of bwAll('loop')) if (K.seams[o.i][3]) o.dries = cb.g + 150; } break;
    case 'holds': if (over) { next('pulls'); for (const o of bwAll('loop')) o.tautens(); } break;                       // nobody cut it: it pulls the thread tight
    case 'pulls': for (const o of bwAll('loop')) { const at = BW_TIGHT + (K.seams.length - 1 - o.i) * BW_SLAMS[p]; if (o.taut.landed === null) o.taut.fill = ms / at; if (o.pulled === null && ms >= at - BW_STEP) o.pulled = cb.g; } if (over) bwSurfaces(e, a); break;
    case 'whirls': bwWhirls(e, a, ms, step); if (over && a.st === 'whirls') { K.maw.shuts(); next('shuts'); } break;
    case 'shuts': if (over) { K.shaken = false; K.left = 0; [e.x, e.y] = bwStand(e.x, e.y); bwComesUp(e, a, false); } break;           // nothing but mud: it has to come up
    case 'gulps': if (over) next('chews'); break;
    case 'chews': if (a.chewed < 3 && ms >= (a.chewed * 8 + 4) * BW_STEP) { a.chewed++; const v = bwMove('gulp').chew; cb.nums.push({ v, x: e.x, y: e.y - 44, g0: cb.g, el: 'hurt' }); h.hurtAt = cb.g; cb.shake = { from: cb.real, ms: 120, amp: 2 }; cbLog(`${'Gulp'.padEnd(15)}  chews Lio for ${v}`); } if (all - ms < 5 * BW_STEP && !a.turns) { a.turns = true; e.aim = bwRoomiest(e) * 45; } if (over) next('spits'); break;         // (it turns to there while it chews for the last time)
    case 'spits': if (!a.did && ms >= 2 * BW_STEP) { a.did = true; bwSpits(e, a); } if (over) bwRests(e, a, rest); break;
  }
}
function bwPose(e, a, t = cb.g) {                      // which of its drawings is up: [action, drawing]
  const [, , act, seen] = BW_OWN[a.st], ms = Math.max(0, t - a.g0), all = bwLong(e, a.st);
  if (a.st === 'snaps') { const free = all - 2 * BW_STEP; return [act, ms < 3 * BW_STEP ? Math.floor(ms / BW_STEP) : ms >= free ? 6 + Math.min(1, Math.floor((ms - free) / BW_STEP)) : 3 + Math.floor(ms / 125) % 3]; }       // out, flat, stuck; and with both hands it gets free
  if (!seen) { const [, n, d] = BOSSES[e.boss].anims[act]; return [act, Math.floor(ms / d) % n]; }
  return [act, seen[Math.min(seen.length - 1, Math.floor(ms / all * seen.length))]];
}
function bwHarms(what, inside, dmg, x, y, px = 26) {   // x, y: where from; px: so far it throws him
  const h = cb.hero, was = h.hurtAt; if (!inside(h.x, h.y) && !cb.stepFrom) return false; if (!cbStrikeHero(bwIt(), inside, what, dmg)) return false;
  if (h.hurtAt === cb.g && was !== cb.g) { cbHeroStruck({ x, y: Math.hypot(h.x - x, h.y - y) > 2 ? y : y - 4 }, null, dmg); h.knock.v = px; return 'hurt'; } return true;
}
const bwUp = hgt => { cb.hero.toss = { g0: cb.g, ms: 520, hgt }; };
function bwBreaks(e, a) { bwShards(e.x, e.y, 22, 18, 62); cb.shake = { from: cb.real, ms: 260, amp: 4 }; bwEnter(e, a, 'breaks'); }          // its whole coat comes off
function bwRoars(e, a) { bwEnter(e, a, 'roars'); cb.shake = { from: cb.real, ms: 700, amp: 3 }; bwSays(e.x, e.y - 58, bwOf().roused ? 'GLRRBL!' : 'GLRRRRBBBLLL'); }

// ---- up, and down
function bwTunnels(e, x, y, quick, step) {             // under the floor, and the floor heaves
  const K = bwOf(), d = Math.hypot(x - e.x, y - e.y), v = Math.min(d, BW_TUNNEL[bwHalf(e)] * quick * step); if (d > 1) { K.way = bwDeg(x - e.x, y - e.y); e.x += (x - e.x) / d * v; e.y += (y - e.y) / d * v; }
  if (Math.hypot(e.x - K.heaved[0], e.y - K.heaved[1]) >= 13) { K.heaved = [e.x, e.y]; const g0 = cb.g, row = K.kind++ % 3, hx = Math.round(e.x) - 28, hy = Math.round(e.y) - 28; bdAdd({ ground: true, until: g0 + 7 * BW_STEP, floor: ctx => blit(ctx, BW_PIC.heave, Math.floor((cb.g - g0) / BW_STEP) * 56, row * 44, 56, 44, hx, hy) }); }
}
function bwComes(e, a, x, y) { a.goal = bwStand(x, y); bwOf().ring = bwDisc(...a.goal, BW_COMES); bwEnter(e, a, 'comes'); }
function bwSurfaces(e, a) {                            // it comes up beside him, near enough to strike, and so that he is right before it: on the side where there is most room
  const K = bwOf(), h = cb.hero; let best = null, least = 1e9; for (let i = 0; i < 16; i += 2) { const [ux, uy] = bwWay(i), q = bwStand(h.x + ux * 66, h.y + uy * 66), off = Math.abs(bwFar(...q, h.x, h.y) - 66) + (q[1] > h.y + 4 ? 24 : 0) + Math.random() * 14; if (off < least) { least = off; best = q; } }
  K.shaken = false; K.left = BW_TIMES[bwHalf(e)]; bwComes(e, a, ...best);
}
function bwComesUp(e, a, hits) {
  const K = bwOf(), h = cb.hero; if (hits) { [e.x, e.y] = a.goal; K.ring.landed = cb.g; bwCrown(e.x, e.y, BW_COMES - 14, 7); if (bwHarms('It comes up', K.ring.holds, 30, e.x, e.y) === 'hurt') bwUp(28); }
  cb.shake = { from: cb.real, ms: 220, amp: 3 }; e.aim = bwDeg(h.x - e.x, h.y - e.y); e.view = e.want = glDir(e.aim); bwOnce('burst', 128, 96, 64, 70, e.x, e.y + 1); bwEnter(e, a, 'rises');
}
function bwGoesOn(e, a) {                              // under the floor, it is the next one's turn
  const K = bwOf(), move = BW_TURNS[K.turn++ % BW_TURNS.length]; a.A = bwMove(move); K.heaved = [-99, -99];
  if (move === 'breach') { K.left = BW_JUMPS[bwHalf(e)]; bwEnter(e, a, 'hunts'); } else if (move === 'stitch') bwThreads(e, a); else bwOpens(e, a);
}
function bwOnce(name, w, h, ax, ay, x, y, from = 0, late = 0) { const g0 = cb.g + late - from * BW_STEP, n = { burst: 8, gob: 12 }[name]; bdAdd({ y, until: g0 + n * BW_STEP, draw: ctx => { const f = Math.floor((cb.g - g0) / BW_STEP); if (f >= from) blit(ctx, BW_PIC[name], f * w, 0, w, h, Math.round(x) - ax, Math.round(y) - ay); } }); }           // a row of drawings, one after another, and gone
const bwSplash = (x, y, late = 0) => bwOnce('gob', 80, 64, 40, 44, x, y, 4, late);          // mud, as it lands
function bwCrown(x, y, r, n) { const from = Math.random() * 6.283; for (let i = 0; i < n; i++) { const t = from + i / n * 6.283; bwSplash(x + Math.cos(t) * r, y + Math.sin(t) * r * BW_FLAT, (i * 47) % 100); } }          // a ring of it round there, so that it lands wherever it was red
function bwAlong([x, y], k, w) { const [ux, uy] = bwWay(k), [ox, oy] = bwWay(k + 4); for (const [s, t] of [[-0.6, 1], [0.6, 1], [-0.6, -1], [0.6, -1]]) bwSplash(x + ux * s * BW_STITCH + ox * t * w, y + uy * s * BW_STITCH + oy * t * w, Math.random() * 90); }          // and to both sides of a stitch
function bwHole(x, y, big = false, open = false) {     // it opens as it breaks through, and afterwards it closes, and dries
  const g0 = cb.g - (open ? 220 : 0), o = { ground: true, shuts: null, closes: ms => { o.shuts ??= cb.g + ms; } }, at = () => o.shuts === null || cb.g < o.shuts ? Math.min(3, Math.floor((cb.g - g0) / 55)) : 4 + Math.floor((cb.g - o.shuts) / 260); x = Math.round(x) - 38; y = Math.round(y) - 24;
  o.goes = () => o.closes(0); o.update = () => { if (at() > 8) o.until = cb.g; }; o.floor = ctx => { if (at() <= 8) blit(ctx, BW_PIC.hole, at() * 76, big ? 48 : 0, 76, 48, x, y); }; return bdAdd(o);
}

// ---- Head First: it strikes, and is stuck to its eyes
function bwRears(e, a) {
  const K = bwOf(), h = cb.hero; a.A = bwMove('snap'); e.aim = glDir(bwDeg(h.x - e.x, h.y - e.y)) * 45; const [ux, uy] = bwWay(glDir(e.aim) * 2); K.ring = bwDisc(Math.round(e.x + ux * BW_STRIKES), Math.round(e.y + uy * BW_STRIKES), BW_HEAD); bwEnter(e, a, 'rears');
}
function bwSnaps(e, a) {
  const K = bwOf(), [ux, uy] = bwWay(glDir(e.aim) * 2); K.ring.landed = cb.g; cb.shake = { from: cb.real, ms: 240, amp: 5 }; bwSplash(e.x + ux * BW_STRIKES, e.y + uy * BW_STRIKES + 3); bwCrown(e.x + ux * BW_STRIKES, e.y + uy * BW_STRIKES, BW_HEAD - 15, 8); bwFlung(e, Math.round(e.x + ux * BW_STRIKES), Math.round(e.y + uy * BW_STRIKES), 82); bwHarms(a.A.name, K.ring.holds, a.A.dmg, e.x, e.y, 24);        // mud, up to its eyes
}
function bwOn(e, x, y) {                               // where a blow meets it: anywhere on its hole's edge, and along its neck as it lies there stuck (nearOn)
  if (e.act?.kind === 'mire' && e.act.st === 'snaps') { const [ux, uy] = bwWay((e.view ?? 2) * 2), b = { x: e.x + ux * BW_STRIKES, y: e.y + uy * BW_STRIKES }, t = segDist({ x, y }, e, b)[1]; return { x: e.x + (b.x - e.x) * t, y: e.y + (b.y - e.y) * t }; }
  const d = Math.hypot((x - e.x) / 27, (y - e.y) / 12); return d <= 1 ? { x, y } : { x: e.x + (x - e.x) / d, y: e.y + (y - e.y) / d };
}

// ---- Shake, and what comes of it: it rains mud, and its own coat is dry. Nobody breaks it? Then that is left standing, and comes down on him
function bwGob(e, i) {
  const h = cb.hero; let [x, y] = i < 2 ? i ? bdAhead(h, 500) : [h.x, h.y] : [h.x, h.y];
  if (i > 1) for (let t = 0; t < 12; t++) { const w = Math.random() * 6.283, d = 34 + Math.random() * 136; x = h.x + Math.cos(w) * d; y = h.y + Math.sin(w) * d * LC_LEAN; if (bwIn(BW_FLOOR, x, y) && bwAll('gob').every(o => o.done || lcFar(o.ring.x, o.ring.y, x, y) > 2 * BW_MUD - 1)) break; }
  bwMud(e.x, e.y + 2, 50, ...bwKept(BW_FLOOR, x, y).map(Math.round), 740 + i * 26);
}
function bwFlung(e, x, y, r) {                         // and wherever it comes down hard, mud flies all round
  const n = BW_FLUNG[bwHalf(e)], from = Math.random() * 6.283; for (let i = 0; i < n; i++) { const t = from + i / n * 6.283, d = r * (0.9 + 0.5 * Math.random()), to = [x + Math.cos(t) * d, y + Math.sin(t) * d * LC_LEAN].map(Math.round); if (bwIn(BW_FLOOR, ...to)) bwMud(x, y, 12, ...to, 640 + (i * 3 % n) * 45); }
}
function bwMud(x0, y0, high, x, y, flies) {            // a gob of it: up, over, and down on its ring, where it lies and dries
  const g0 = cb.g, o = { gob: true, x: x0, y: y0, done: false, ring: lcDisc(x, y, BW_MUD) }, A = bwMove('shake'); let up = high, lies = false;
  o.goes = () => { if (!o.done) o.until = cb.g; }; o.sortY = () => lies ? -1 : o.y; const f = () => { const ms = cb.g - g0 - flies, k = Math.floor(ms / BW_STEP); return ms < 0 ? Math.floor((cb.g - g0) / 66) % 4 : 4 + (k < 4 ? k : 4 + Math.min(3, Math.floor((ms - 4 * BW_STEP) / 420))); };
  o.update = () => {
    const ms = cb.g - g0, k = Math.min(1, ms / flies); o.x = x0 + (x - x0) * k; o.y = y0 + (y - y0) * k; up = high * (1 - k) + 136 * k * (1 - k); o.ring.fill = k; if (k < 1) return;
    if (!o.done) { o.done = true; o.ring.landed = cb.g; cb.shake = { from: cb.real, ms: 80, amp: 1 }; if (!cb.hero.held) bwHarms(A.name, (px, py) => lcFar(x, y, px, py) <= BW_MUD, A.dmg, x, y, 8); } lies = ms - flies > 4 * BW_STEP; if (ms - flies > 4 * BW_STEP + 1680) o.until = cb.g;
  };
  o.floor = ctx => { if (lies) blit(ctx, BW_PIC.gob, f() * 80, 0, 80, 64, x - 40, y - 44); }; o.draw = ctx => { if (lies) return; if (!o.done) groundShadow(ctx, o.x, o.y, 7.5, 3.5); blit(ctx, BW_PIC.gob, f() * 80, 0, 80, 64, Math.round(o.x) - 40, Math.round(o.y - up) - 44); }; return bdAdd(o);
}
function bwHusk(e) {
  const B = BOSSES[e.boss], h = cb.hero, g0 = cb.g, d = glDir(bwDeg(h.x - e.x, h.y - e.y)), [ux, uy] = bwWay(d * 2), [row, , , sheet] = B.anims.husk, stands = 820, A = bwMove('husk'), o = { husk: true, x: e.x, y: e.y, ring: bwBand(e.x + ux * 10, e.y + uy * 10, ux * BW_HUSK[0], uy * BW_HUSK[0], BW_HUSK[1]) }, hole = bwHole(e.x, e.y, true, true); hole.closes(700);
  o.aims = () => o.ring.landed === null; o.near = (x, y) => { if (!o.aims()) return { x: -999, y: -999 }; const q = Math.hypot((x - o.x) / 20, (y - o.y) / 9); return q <= 1 ? { x, y } : { x: o.x + (x - o.x) / q, y: o.y + (y - o.y) / q }; };
  o.goes = () => { o.until = cb.g; }; o.struck = () => { if (!o.aims()) return; cb.shake = { from: cb.real, ms: 120, amp: 2 }; bwShards(o.x, o.y, 16, 16, 56); cbLog('Its old coat is only crumbs'); o.goes(); };
  const at = () => { const ms = cb.g - g0; return ms < stands ? Math.floor(ms / 166) % 2 : 2 + Math.floor((ms - stands) / BW_STEP); };
  o.update = () => {
    const f = at(); o.ring.fill = (cb.g - g0) / (stands + 2 * BW_STEP); if (f >= 5) { o.goes(); return; } if (f < 4 || o.ring.landed !== null) return;
    o.ring.landed = cb.g; cb.shake = { from: cb.real, ms: 200, amp: 3 }; bwHarms(A.name, o.ring.holds, A.dmg, o.x, o.y); const [vx, vy] = bwWay(d * 2 + 4); for (let k = 0; k < 6; k++) { const s = 16 + 11 * k, t = k % 2 ? 13 : -13; bwShards(o.x + ux * s + vx * t, o.y + uy * s + vy * t, 5, 14, 14); }        // it is down, and to pieces
  };
  o.draw = ctx => blit(ctx, sheet || B.sheet, Math.min(4, at()) * B.cell, (row + d) * B.cell, B.cell, B.cell, Math.round(o.x - B.ax), Math.round(o.y - B.ay)); return bdAdd(o);
}

// ---- Breach: out at one ring, right over him, and in at another. In the air it can be struck, and he can run through under it
function bwLocks(e, a) {
  const K = bwOf(), h = cb.hero, [x0, y0, x1, y1] = BW_FLOOR, from = bwKept([x0 + 8, y0 + 8, x1 - 8, y1 - 8], ...bdAhead(h, 200)).map(Math.round), far = Math.hypot(from[0] - e.x, from[1] - e.y) > 3, ahead = far ? bwDeg(from[0] - e.x, from[1] - e.y) : K.way; let best = 0, least = 1e9;
  for (let i = 0; i < 16; i++) { const [ux, uy] = bwWay(i), to = [from[0] + ux * 2 * BW_LEAP, from[1] + uy * 2 * BW_LEAP]; let turn = Math.abs(angDiff(i * 22.5, ahead)) / 57.3; if (!bwIn(BW_FLOOR, ...to)) turn += 10 + Math.hypot(to[0] - bdHeld(to[0], x0, x1), to[1] - bdHeld(to[1], y0, y1)) * 0.1; else if (!bwClear(...from, ...to, 9)) turn += 5; if (turn < least) { least = turn; best = i; } }
  const [ux, uy] = bwWay(best); a.way = best; a.from = from; a.goal = [Math.round(from[0] + ux * 2 * BW_LEAP), Math.round(from[1] + uy * 2 * BW_LEAP)]; K.ring = bwDisc(...from, BW_RINGS[0]); K.landing = bwDisc(...a.goal, BW_RINGS[1]); bwEnter(e, a, 'locks');
}
function bwSpan(e) {                                   // the two ends of what is over the ground of it, in the air: from its tail's end to its head
  const a = e.act, s = BW_LEAPS[Math.min(11, Math.max(0, Math.floor((cb.g - a.g0) / BW_STEP)))], [ux, uy] = bwWay(a.way); return [s - BW_BODY, s + 10].map(v => { const x = -Math.cos(Math.PI * bdHeld(v, 0, BW_ARC) / BW_ARC) * BW_LEAP; return { x: e.x + ux * x, y: e.y + uy * x }; });
}
function bwLeaps(e, a, ms) {
  const K = bwOf(), i = Math.min(11, Math.floor(ms / BW_STEP)), A = a.A;
  if (i >= 1 && !a.out) { a.out = true; K.ring.landed = cb.g; cb.shake = { from: cb.real, ms: 220, amp: 4 }; bwCrown(...a.from, BW_RINGS[0] - 13, 7); if (bwHalf(e)) bwFlung(e, ...a.from, 80); if (bwHarms(A.name, K.ring.holds, A.dmg, ...a.from) === 'hurt') bwUp(34); }
  if (i >= 5 && !a.opened) { a.opened = true; K.hole.closes(5 * BW_STEP); K.hole = bwHole(...a.goal); }
  if (i >= 6 && !a.in) { a.in = true; K.landing.landed = cb.g; cb.shake = { from: cb.real, ms: 220, amp: 4 }; bwSplash(a.goal[0], a.goal[1] + 6); bwCrown(...a.goal, BW_RINGS[1] - 13, 7); bwFlung(e, ...a.goal, 72); bwHarms(A.name, K.landing.holds, 40, ...a.goal); }
}
function bwLanded(e, a) { const K = bwOf(); K.hole.closes(160); [e.x, e.y] = a.goal; K.heaved = a.goal; a.opened = false; if (--K.left > 0) bwEnter(e, a, 'hunts'); else bwSurfaces(e, a); }

// ---- Stitch: a seam, dash by dash, right through him, and it sews itself along it. Between two of its loops nobody is hurt
function bwThreads(e, a) {
  const K = bwOf(), h = cb.hero, of = all => all[Math.floor(Math.random() * all.length)]; K.seams = [];
  bwSeam(h.x, h.y, bwHalf(e) ? of([2, 3]) : of([2, 3, 5, 6, 4])); if (bwHalf(e)) bwSeam(h.x, h.y, of([5, 6])); if (!K.seams.length) { K.left = 1; a.A = bwMove('breach'); bwEnter(e, a, 'hunts'); return; }          // (he stands where there is no room for one)
  K.dashes = K.seams.map(([x, y, k]) => { const [ux, uy] = bwWay(k); return bwBand(x - ux * BW_STITCH, y - uy * BW_STITCH, ux * 2 * BW_STITCH, uy * 2 * BW_STITCH, BW_BAND); }); bwEnter(e, a, 'threads');
}
function bwSeam(x, y, k) {                             // as many stitches as there is room for, and he stands in the middle of one
  const [ux, uy] = bwWay(k), got = []; for (let n = -4; n < 5; n++) { const s = n * (2 * BW_STITCH + BW_GAP), qx = Math.round(x + ux * s), qy = Math.round(y + uy * s), p = [qx - ux * BW_STITCH, qy - uy * BW_STITCH], q = [qx + ux * BW_STITCH, qy + uy * BW_STITCH]; if (bwIn(BW_FLOOR, ...p) && bwIn(BW_FLOOR, ...q) && bwClear(...p, ...q, 5)) got.push([qx, qy, k, false]); }
  if (got.length > 1 && Math.random() < 0.5) { got.reverse(); for (const s of got) s[2] = k + 8; } if (got.length) got[0][3] = true; bwOf().seams.push(...got);              // (or from the other end; and the first one dries)
}
function bwSews(e, a, ms, p) {
  const K = bwOf(); while (K.sewn < K.seams.length && ms >= K.sewn * BW_SEWS[p]) {
    const i = K.sewn++, [x, y, k] = K.seams[i], [ux, uy] = bwWay(k); bwLoop(e, i, x, y, k); [e.x, e.y] = [x, y]; K.dashes[i].landed = cb.g; cb.shake = { from: cb.real, ms: 90, amp: 2 }; bwAlong([x, y], k, 15); bwHarms(a.A.name, K.dashes[i].holds, a.A.dmg, x - ux * BW_STITCH, y - uy * BW_STITCH, 18);
  }
}
function bwLoop(e, i, x, y, k) {                       // it stands there, an arch he can walk under
  const g0 = cb.g, [ux, uy] = bwWay(k), ends = [[x - ux * BW_STITCH, y - uy * BW_STITCH], [x + ux * BW_STITCH, y + uy * BW_STITCH]], holes = [bwHole(...ends[0]), bwHole(...ends[1])], o = { loop: true, i, x, y, dries: null, pulled: null, taut: null, slammed: false };
  o.pale = () => o.dries !== null && o.pulled === null && cb.g >= o.dries + 250; o.aims = o.pale; o.near = (px, py) => { if (!o.pale()) return { x: -999, y: -999 }; const t = segDist({ x: px, y: py }, { x: ends[0][0], y: ends[0][1] }, { x: ends[1][0], y: ends[1][1] })[1]; return { x: ends[0][0] + 2 * BW_STITCH * ux * t, y: ends[0][1] + 2 * BW_STITCH * uy * t }; };
  o.goes = () => { holes.forEach(q => q.closes(120)); o.until = cb.g; }; o.breaks = () => { bwShards(x, y, 12, 26, 26, k * Math.PI / 8); o.goes(); }; o.struck = () => { if (o.pale()) bwCut(e, o); };
  o.tautens = () => { o.taut = bwBand(ends[0][0], ends[0][1], 2 * BW_STITCH * ux, 2 * BW_STITCH * uy, BW_BAND); };
  const at = () => o.pulled !== null ? 8 + Math.floor((cb.g - o.pulled) / BW_STEP) : o.dries !== null && cb.g >= o.dries ? o.pale() ? 7 : 6 : cb.g - g0 < 4 * BW_STEP ? Math.floor((cb.g - g0) / BW_STEP) : 4 + Math.floor((cb.g - g0) / 332) % 2;
  o.update = () => { const f = at(); if (f >= 9 && !o.slammed) { o.slammed = true; o.taut.landed = cb.g; cb.shake = { from: cb.real, ms: 120, amp: 2 }; bwAlong([x, y], k, 15); const A = bwMove('stitch'); bwHarms(A.name, o.taut.holds, 45, x, y, 16); } if (f > 11) o.goes(); };
  o.floor = ctx => bwShade(ctx, x, y, k, [6, 14, 24, 34, 36, 36, 36, 36, 38, 0, 0, 0][Math.min(11, at())], 10);
  o.draw = ctx => { blit(ctx, BW_PIC.loop, Math.min(11, at()) * 116, k * 96, 116, 96, x - 58 + (o.taut && o.pulled === null ? Math.floor(cb.g / BW_STEP) % 2 : 0), y - 62); o.taut?.draw(ctx); }; return bdAdd(o);               // (it is taut, and here it comes down)
}
function bwCut(e, one) {                               // the thread is cut, and all of the seam is only dry mud
  const K = bwOf(), a = e.act, h = cb.hero; if (!['sews', 'holds', 'pulls'].includes(a?.st)) return; [e.x, e.y] = bwStand(one.x, one.y); for (const o of bwAll('loop')) o.breaks(); K.dashes = []; K.shaken = true; K.left = 0; e.aim = bwDeg(h.x - e.x, h.y - e.y); e.view = e.want = glDir(e.aim);
  bwOnce('burst', 128, 96, 64, 70, e.x, e.y + 1); bwBreaks(e, a); cbLog(`${BOSSES[e.boss].name}: the thread is cut · DAZED`); cbHit(e, { what: 'Cut the thread', dmg: 100 + e.max * BW_WHOLE, tier: 'heavy', el: CB_EL[cbStance()], src: [h.x, h.y] });
}

// ---- Gulp: its mouth opens in the floor, and the mud turns round it and draws him in
function bwOpens(e, a) {
  const h = cb.hero, [x0, y0, x1, y1] = BW_POOL; let best = null, least = 1e9; for (let i = 0; i < 24; i++) { const q = [x0 + Math.random() * (x1 - x0), y0 + Math.random() * (y1 - y0)], off = Math.abs(bwFar(...q, h.x, h.y) - 82); if (off < least) { least = off; best = q; } }          // near him, but not under him
  [e.x, e.y] = best.map(Math.round); bwOf().maw = bwMaw(e.x, e.y); a.coughs = 0; cb.shake = { from: cb.real, ms: 600, amp: 2 }; bwEnter(e, a, 'whirls');
}
const bwEdge = () => bwEdge.at ??= Float32Array.from({ length: 272 * 178 }, (_, m) => { const u = m % 272 - 136, v = (Math.floor(m / 272) - 89) / LC_LEAN, t = Math.atan2(v, u); return Math.hypot(u, v) / (1 + 0.06 * Math.sin(t * 5) + 0.04 * Math.sin(t * 8 + 1)); });         // from which width on each pixel of it is there
function bwMaw(x, y) {
  const g0 = cb.g, o = { ground: true, maw: true, x, y, shut: null }; o.shuts = o.goes = () => { o.shut ??= cb.g; }; o.update = () => { if (o.shut !== null && cb.g - o.shut > 540) o.until = cb.g; };
  o.wide = () => { let k = bdHeld((cb.g - g0) / 700, 0, 1); if (o.shut !== null) k *= bdHeld(1 - (cb.g - o.shut) / 520, 0, 1); return BW_WIDE * k * (2 - k); };
  o.floor = ctx => {
    const im = img(BW_PIC.swirl), r = o.wide(), sx = Math.floor((cb.g - g0) / BW_STEP) % 8 * 272; if (!ready(im)) return;               // so wide as it is yet, its edge uneven (swirl.gdshader)
    if (r >= BW_WIDE - 0.5) ctx.drawImage(im, sx, 0, 272, 178, x - 136, y - 89, 272, 178);
    else { const at = bwEdge(); for (let j = 0; j < 178; j++) { let p = -1, q = -1; for (let i = 0, m = j * 272; i < 272; i++, m++) if (at[m] <= r) { if (p < 0) p = i; q = i; } if (p >= 0) ctx.drawImage(im, sx + p, j, q - p + 1, 1, x - 136 + p, y - 89 + j, q - p + 1, 1); } }
    const f = o.shut !== null ? 12 + Math.floor((cb.g - o.shut) / BW_STEP) : Math.floor((cb.g - g0 - 160) / BW_STEP); if (f >= 0 && f < (o.shut !== null ? 16 : Infinity)) blit(ctx, BW_PIC.maw, (o.shut !== null ? f : f < 4 ? f : 4 + (f - 4) % 8) * 128, 0, 128, 84, x - 64, y - 42);
  };
  return bdAdd(o);
}
function bwCoughs(e, a, ms) {                           // and it coughs up mud while it pulls: one gob for him, the others round about
  const h = cb.hero, p = bwHalf(e); if (ms < 760 + a.coughs * [560, 420][p] || ms > BW_OWN.whirls[p] - 400) return; a.coughs++;
  const from = Math.random() * 6.283, n = [4, 6][p]; for (let i = 0; i < n; i++) { const t = from + i / n * 6.283, d = 62 + Math.random() * 78, to = i ? [e.x + Math.cos(t) * d, e.y + Math.sin(t) * d * LC_LEAN] : bdAhead(h, 520); bwMud(e.x, e.y + 2, 6, ...bwKept(BW_FLOOR, ...to).map(Math.round), 720 + i * 40); }
}
function bwWhirls(e, a, ms, step) {
  bwCoughs(e, a, ms);
  const h = cb.hero, wide = bwOf().maw.wide(), ox = e.x - h.x, oy = (e.y - h.y) / LC_LEAN, d = Math.hypot(ox, oy); if (ms < 420 || d > wide + 8 || h.slide || h.toss && cb.g - h.toss.g0 < h.toss.ms) return;
  const k = bdHeld(d / BW_WIDE, 0, 1), v = (BW_DRAWS[0] + (BW_DRAWS[1] - BW_DRAWS[0]) * k) * (bwHalf(e) ? 1.1 : 1) * step, [ux, uy] = bdUnit(ox, oy); cbClampMove(h, h.x + (ux + uy * 0.35) * v, h.y + (uy - ux * 0.35) * LC_LEAN * v, (x, y) => blocked(x, y, 4));            // and round with it
  if (d < BW_LIPS && cb.g >= h.inv && cb.g - cb.lastStep > cbMoves().step.untouchable_ms) bwSwallows(e, a);
}
function bwSwallows(e, a) {
  const K = bwOf(), h = cb.hero; K.blows = 0; K.blowAt = cb.g + 200; a.chewed = 0; a.turns = false; h.knock = null; h.toss = null; h.slide = null; K.maw.shuts(); [e.x, e.y] = bwStand(e.x, e.y); e.aim = 90; e.view = e.want = 2; h.held = { by: e, until: Infinity }; h.hidden = { from: 0, to: Infinity };
  cb.shake = { from: cb.real, ms: 220, amp: 3 }; bwOnce('burst', 128, 96, 64, 70, e.x, e.y + 1); cbLog(`${BOSSES[e.boss].name}: SWALLOWS Lio! Strike it from inside`); bwEnter(e, a, 'gulps');
}
function bwLetsGo(e, f) { const h = cb.hero; h.held = null; h.hidden = null; [h.x, h.y] = lcInside(...bwPut(e, f, 0, 0)); }
function bwHiccups(e, a) {                             // out, high, and on his feet
  const K = bwOf(), h = cb.hero; bwLetsGo(e, 26); h.inv = cb.g + 900; h.knock = { ang: angTo(e, h), v: 34, ms: 520, until: cb.g + 520 }; bwUp(34); bwSays(e.x, e.y - 60, 'HIC!', 22, 12); bdSparks(e.x, e.y - 44, 16, 8, 10); K.shaken = true; K.left = 0; cbLog(`${BOSSES[e.boss].name}: HIC! · DAZED`); bwBreaks(e, a);
}
function bwRoomiest(e) {                               // to where there is most room, and no column in the way
  const free = (x, y) => bwIn(BW_FLOOR, x, y) && !lcBoxes().some(c => sgCuts(c, 9, 9, e.x, e.y, x, y));
  let best = 2, most = -1; for (let i = 0; i < 8; i++) { const [ux, uy] = uv(i * 45); let r = 0; while (r < 170 && free(e.x + ux * (r + 8), e.y + uy * LC_LEAN * (r + 8))) r += 8; if (r > most) { most = r; best = i; } } return best;
}
function bwSpits(e, a) {
  const h = cb.hero; if (h.held?.by !== e) return; const d = glDir(e.aim); e.view = e.want = d; bwLetsGo(e, 30); h.inv = 0; cb.shake = { from: cb.real, ms: 200, amp: 3 }; bwHarms(a.A.name, () => true, a.A.dmg, e.x, e.y); const [ux, uy] = uv(d * 45); h.knock = { ang: Math.atan2(uy * LC_LEAN, ux) * 180 / Math.PI, v: 104, ms: 520, until: cb.g + 520 }; bwUp(30); h.inv = cb.g + 900; cbLog(`${BOSSES[e.boss].name}: spits Lio out`);
}

// ---- small things
function bwShade(ctx, x, y, k, along, across) {        // under what is in the air: an ellipse along its way, a multiply as every shadow is
  if (along < 3) return; const c = Math.cos(k * Math.PI / 8), s = Math.sin(k * Math.PI / 8), A = along * along, C = across * across, a = c * c / A + s * s / C; ctx.save(); ctx.globalCompositeOperation = 'multiply'; ctx.fillStyle = SHADOW_SHADE;
  for (let j = -Math.floor(along * BW_FLAT) - 1; j <= along * BW_FLAT + 1; j++) { const v = j / BW_FLAT, b = v * c * s * (1 / A - 1 / C), d = b * b - a * (v * v * (s * s / A + c * c / C) - 1); if (d > 0) { const x0 = Math.round((-b - Math.sqrt(d)) / a), x1 = Math.round((-b + Math.sqrt(d)) / a); ctx.fillRect(Math.round(x) + x0, Math.round(y) + j, x1 - x0 + 1, 1); } } ctx.restore();
}
function bwShards(x, y, n, wide, high, along = null) { // pieces of what was dry: they fly, they turn, and where they come down they crumble
  const g0 = cb.g, r = (a, b) => a + Math.random() * (b - a), bits = Array.from({ length: n }, (_, i) => {
    const t = 6.283 * (i + Math.random()) / n, q = Math.random() * wide * 0.7, s = r(-wide, wide), [px, py] = along === null ? [Math.cos(t) * q, Math.sin(t) * q * BW_FLAT] : [Math.cos(along) * s, Math.sin(along) * s * BW_FLAT], z = Math.random() * high, v = r(18, 62), up = r(40, 120);
    return { px, py, z, vx: Math.cos(t) * v, vy: Math.sin(t) * v * BW_FLAT, up, kind: Math.floor(Math.random() * 6), ms: (up + Math.sqrt(up * up + 660 * z)) / 330 * 1000 }; });
  bdAdd({ over: true, until: g0 + Math.max(...bits.map(b => b.ms)) + 420, draw: ctx => bits.forEach((b, i) => {
    const ms = Math.min(cb.g - g0, b.ms), t = ms / 1000, late = cb.g - g0 - b.ms; if (late >= 420) return; const f = late < 0 ? (Math.floor(cb.g / 66) + i) % 4 : late < 210 ? 4 : 5; blit(ctx, BW_PIC.shard, f * 20, b.kind * 20, 20, 20, Math.round(x + b.px + b.vx * t) - 10, Math.round(y + b.py + b.vy * t - Math.max(0, b.z + b.up * t - 165 * t * t)) - 10); }) });
}
function bwSays(x, y, text, up = 26, wide = 11) {      // letter by letter, thick with mud: out of its mouth, in a bow over its head, and down again
  const g0 = cb.g, n = text.length; bdAdd({ over: true, until: g0 + n * 120 + 1400, draw: ctx => { for (let i = 0; i < n; i++) {
    const ms = cb.g - g0 - i * 60, late = ms - 900 - i * 60; if (ms < 0 || late > 380) continue; const k = Math.min(1, ms / 240), s = 1 - (1 - k) * (1 - k), tx = (i - (n - 1) / 2) * wide, ty = -up - 7 * Math.sin(Math.PI * i / Math.max(1, n - 1)), py = ty * s - 9 * Math.sin(Math.PI * k) + (k >= 1 ? Math.round(1.2 * Math.sin(ms / 130 + i)) : 0) + (late > 0 ? 0.00026 * late * late : 0);
    blit(ctx, BW_PIC.word, ('GLRBHIC!'.indexOf(text[i]) * 2 + (k >= 1 && ms < 330 || late > 0 ? 1 : 0)) * 22, 0, 22, 26, Math.round(x + tx * s) - 11, Math.round(Math.max(4, y + py)) - 18); } } });
}

// ---- the end: the mud falls off her, and the water comes back through the cracks
function bwEnd(e) {
  const K = cb.marsh; if (!K) return; const B = BOSSES[e.boss]; e.away = e.outside = false; K.ring = K.landing = null; K.dashes = []; if (cb.hero.held?.by === e) bwLetsGo(e, 28); if (e.act?.kind === 'mire' && BW_UNDER.includes(e.act.st)) [e.x, e.y] = bwStand(e.x, e.y);
  for (const o of cb.objs) if (o.until > cb.g) { if (o.loop) o.breaks(); else if (o.goes) o.goes(); } bwShards(e.x, e.y, 16, 18, 60);
  cbAt(e.diedAt + 150 + B.anims.death[1] * B.anims.death[2] + CB_LIES, () => { K.flooded = cb.g; K.middle = [Math.round(e.x), Math.round(e.y)]; for (const [x, y] of BW_LILIES) if (Math.hypot((x - e.x) / 76, (y - e.y) / 46) > 1) bwLily(x, y, 500 + Math.hypot(x - 120, y - 176) * 4 + Math.random() * 300); });
}
function bwLily(x, y, waits) { const g0 = cb.g + waits; bdAdd({ y, draw: ctx => { const ms = cb.g - g0; if (ms >= 0) blit(ctx, BW_PIC.lily, Math.min(3, Math.floor(ms / 190)) * 28, 0, 28, 24, x - 14, y - 16 + Math.floor((cb.g + x * 90) / 700 + 40) % 2); } }); }            // her leaf comes up, the bud, and it opens
const bwWetAt = (x, y) => { const K = cb.marsh; return !!K && K.flooded !== null && cb.g - K.flooded > 520 && y > 78; };
function bwDeep(ride = 0) { const h = cb.hero; return ride || !bwWetAt(h.x, h.y) || h.toss && cb.g - h.toss.g0 < h.toss.ms ? 0 : 3; }                // px that he stands in it
function bwFloor(ctx) {                                // over the floor, under everyone: the marsh, its holes, what lies on it, and what is red
  const K = cb.marsh, im = img(BW_PIC.marsh); if (!K || K.cracked === null || !ready(im)) return; const e = bwIt(), h = cb.hero, ms = K.flooded === null ? 0 : cb.g - K.flooded, f = K.flooded === null ? Math.min(4, Math.floor((cb.g - K.cracked) / 230)) : ms < 910 ? 5 + Math.floor(ms / 130) : 12 + Math.floor(ms / 250) % 4;
  ctx.drawImage(im, f % 4 * 800 + CB.L + 280, (f >> 2) * CB.H, CB.W, CB.H, CB.L, 0, CB.W, CB.H); for (const o of cb.objs) if (o.floor && o.until > cb.g) o.floor(ctx);
  if (e?.act?.kind === 'mire' && e.act.st === 'leaps') { const [p, q] = bwSpan(e); bwShade(ctx, (p.x + q.x) / 2, (p.y + q.y) / 2, e.act.way, Math.max(9, bwFar(p.x, p.y, q.x, q.y) / 2), 11); }
  for (const M of [K.ring, K.landing, ...K.dashes, ...bwAll('husk').map(o => o.ring)]) M?.draw(ctx); for (const o of bwAll('gob')) lcDrawDisc(ctx, o.ring);
  const breath = Math.floor(cb.g / 250) % 2; if (bwDeep()) bdCircle(ctx, Math.round(h.x), Math.round(h.y) - 1, 7 + breath, SG_FOAM); if (K.flooded !== null && ms > 520) bdCircle(ctx, K.middle[0] + 2, K.middle[1] - 4, 50 + breath, SG_FOAM);
}

// ---- the demo's Lio: off what is red; at whatever is pale; away from its mouth; and in there he strikes
function bwBot(h) {
  const K = cb.marsh, e = K && bwIt(); if (!e || e.dead) return false;
  const a = e.act?.kind === 'mire' ? e.act : null, all = a ? bwLong(e, a.st) - (cb.g - a.g0) : 0, still = () => { cb.move = [0, 0]; return true; }, to = (x, y, away) => { const [ux, uy] = bdUnit(x - h.x, y - h.y), s = away ? -1 : 1; cb.move = [ux * s, uy * s]; return true; }, reach = cbMelee() ? 19 : 100;
  const tap = o => { cb.move = [0, 0]; h.aim = angTo(h, o); h.face = dirOf8(h.aim); if (cb.g >= cb.botNext) { cb.botNext = cb.g + 230; cbTap(); } return true; };
  if (h.held) return tap({ x: e.x, y: e.y + 20 });
  const red = bwRed(), holds = M => M.holds ? (x, y) => [[0, 0], [4, 0], [-4, 0], [0, 3], [0, -3]].some(([dx, dy]) => M.holds(x + dx, y + dy)) : (x, y) => lcFar(M.x, M.y, x, y) < M.r + 4, here = red.filter(M => M !== K.ring || a?.st !== 'comes' || all < 700).filter(M => holds(M)(h.x, h.y));
  if (here.length) {                                   // the nearest place that is not red
    if (here.some(M => M.fill > 0.82) && cb.steps > 0 && cb.g - cb.lastStep > 400) { still(); cbStep(); return true; }
    let best = null, least = 1e9; for (let i = 0; i < 24; i++) for (const r of [14, 24, 34, 46, 60]) { const [ux, uy] = uv(i * 15), x = h.x + ux * r, y = h.y + uy * r; if (r < least && !blocked(x, y, 5) && !red.some(M => holds(M)(x, y))) { least = r; best = [x, y]; } } return best ? to(...best) : still();
  }
  if (a?.st === 'whirls') return bwFar(e.x, e.y, h.x, h.y) < BW_WIDE + 24 ? to(e.x, e.y, Math.hypot(h.x - e.x, h.y - e.y) > 2) : still();
  const pale = cb.objs.filter(o => (o.loop || o.husk) && o.until > cb.g && o.aims()).map(o => [apart(cbAtObj(o, h.x, h.y), h), o]).sort((p, q) => p[0] - q[0])[0]; if (pale) { const q = cbAtObj(pale[1], h.x, h.y); return pale[0] > reach ? to(q.x, q.y) : tap(q); }
  if (bwPale(a) || a?.st === 'dazed' || a?.st === 'snaps') { const q = bwOn(e, h.x, h.y), d = Math.hypot(q.x - h.x, q.y - h.y); return d > reach - 3 ? to(q.x, q.y) : tap({ x: e.x, y: e.y }); }
  if (e.away) return a && a.st === 'leaps' && cbMelee() && apart(bwMid(e), h) < 60 && all < 760 && all > 260 ? apart(bwMid(e), h) > 14 ? to(e.x, e.y) : tap(e) : Math.hypot(h.x - 120, h.y - 190) > 40 && a?.st !== 'sews' && a?.st !== 'holds' ? to(120, 190) : still();
  return false;
}
const bwMid = e => { const [p, q] = bwSpan(e), t = segDist(cb.hero, p, q)[1]; return { x: p.x + (q.x - p.x) * t, y: p.y + (q.y - p.y) * t }; };
