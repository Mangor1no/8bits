// Keeper of the Light preview page: the Lost Caravan's moves: a wagon in the fog that wants all there is. The same moves as in the game, with
// its times and measures (game/scripts/actors/lost_caravan.gd, fogbound.gd; pictures: art/src/handdrawn/caravan/things.py).
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const LC_SHAPES = ['arms', 'load', 'gather', 'crossing', 'wagons'];
const LC_PIC = Object.fromEntries(['hand', 'sleeve', 'cargo', 'crash', 'wheel', 'cart', 'light', 'mine'].map(k => [k, `enemies/caravan-${k}.png`]));
// its states: ms in the first and the second half of the fight, the action, and which of its drawings are up over that time (null: it loops)
const LC_OWN = {
  lurks: [950, 760, 'run', null], across: [0, 0, 'run', null], skids: [332, 332, 'skid', [0, 1, 2, 3]], swerves: [581, 581, 'skid', [0, 1, 0, 1, 1, 2, 3]], dazed: [3000, 2600, 'daze', null],
  bulges: [668, 520, 'reach_windup', [0, 1, 2, 3]], grabs: [0, 0, 'reach', null], folds: [166, 166, 'reach', [4, 5]],
  rummages: [668, 540, 'throw_windup', [0, 1, 2, 3]], throws: [498, 498, 'throw', [0, 1, 2, 3, 4, 5]],
  digs: [668, 520, 'dig', [0, 1, 2, 3]], drives: [0, 0, 'run', null],
  rears: [668, 500, 'call_windup', [0, 1, 2, 3]], calls: [830, 664, 'call', [0, 1, 2, 3, 4, 3, 4, 5]], circles: [3500, 3300, 'run', null], closes: [760, 640, 'reach_windup', [1, 2, 3, 3]], knots: [0, 0, 'reach', null],
};
const LC_STEP = 83, LC_FLAT = 0.35, LC_LEAN = 0.62;    // ms: a drawing; the ground under bodies, and under the lanes
const LC_RUN = 0.216;                                  // px each ms: its hands are drawn to hold the ground at this
const LC_OUT = 92, LC_LANE = 17, LC_ARM = 17;          // px: so far beyond the edge nothing is seen of it; half as wide as its way, and as an arm's
const LC_BODY = [-27, 46];                             // from its hind wheels to its hands
const LC_CARGO = [3, 4], LC_TRAIN = [4, 5], LC_TAIL = 3, LC_FIRST = 62, LC_APART = 44;       // pieces it throws; carts that follow it round, and through the fog; how far behind it, and from one to the next
const LC_RING = [88, 54], LC_GRAB = 31, LC_LOAD = 5;   // how far off it goes round him; round the middle, there all of them reach; lights that show
const LC_SLEWS = [1, 1, 2, 2, 2, 2, 1, 1];             // without that wheel it slides round to this side, and the gap is seen
const LC_LINE = '#1a112a', LC_CLOTH = ['#4b6a94', '#2c406a', '#1c284a', '#7a9cc2'], LC_PALE = '#b2b4e0', LC_MIST = '#8888bc', LC_RED = '#e0503a', LC_WHITE = '#fff6dc';
const lcOf = () => cb.trek ??= { on: false, roused: false, reach: -20, low: 0, lamps: [], eyes: 0, dawn: [0, 0], ended: null, ruts: [], road: null, ring: null, arms: [], carts: [], wheel: null, loot: [], trail: [], bend: 1, side: -1, plain: true };
const lcHim = () => cb.enemies.find(o => o.boss && BOSSES[o.boss].fog);
const lcLong = (e, st) => LC_OWN[st][e.phase > 1 ? 1 : 0];
const lcWay = e => (e.view ?? 0) * Math.PI / 4;        // the way it is drawn
const lcPut = (e, f, r, z) => { const t = lcWay(e); return [e.x + f * Math.cos(t) - r * Math.sin(t), e.y + (f * Math.sin(t) + r * Math.cos(t)) * LC_FLAT - z]; };     // a place on it: so far ahead of its middle, to its right, and up
const lcHere = e => e.x > CB.L + 6 && e.x < CB.R - 6;              // it is on the floor, not out in the fog
const lcFar = (ax, ay, bx, by) => Math.hypot(bx - ax, (by - ay) / LC_LEAN);
const lcBoxes = () => PILLARS.map(pillarBox);
function lcInside(x, y) {                              // there, or as near to it as one can walk
  x = bdHeld(x, CB.L + 12, CB.R - 12); y = bdHeld(y, 46, 292);
  for (const [px, py, pw, ph] of lcBoxes()) if (x > px - 8 && x < px + pw + 8 && y > py - ph - 4 && y < py + 8) y = y < py - ph / 2 ? py - ph - 4 : py + 8;
  return [x, y];
}
function lcOn(e, x, y) {                               // the point of it that is nearest to there
  const c = Math.cos(lcWay(e)), s = Math.sin(lcWay(e)) * LC_FLAT, a = { x: e.x + c * LC_BODY[0], y: e.y + s * LC_BODY[0] }, b = { x: e.x + c * LC_BODY[1], y: e.y + s * LC_BODY[1] }, t = segDist({ x, y }, a, b)[1];
  return [a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t];
}

// ---- its moves
function lcStart(e, A) {
  const K = lcOf(), p = e.phase > 1 ? 1 : 0, a = e.act = { kind: 'trek', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true, what: A.id };
  lcLetGo(e); K.roused = !!p; K.plain = A.shape === 'arms';
  if (!K.on) { lcBegins(e, a); return; }
  if (A.shape === 'arms') lcWindup(e, a);
  else if (A.shape === 'load' || A.shape === 'gather' && !lcCargo().length) { a.what = 'cargo'; lcEnter(e, a, 'rummages'); }       // (nothing lies about: then it throws some)
  else if (A.shape === 'gather') { lcMaps(e, a); lcEnter(e, a, 'digs'); }
  else if (A.shape === 'crossing') { a.more = p ? 3 : 2; lcLeaves(e, a); lcEnter(e, a, 'digs'); }
  else lcEnter(e, a, 'rears');
}
function lcBegins(e, a) {                              // fog, and two lights in it
  const K = lcOf(), later = { cargo: 4500, gather: 7000, across: 14000, circle: 22000 }; K.on = true; K.side = -1; a.what = 'comes'; e.outside = true;
  for (const [k, ms] of Object.entries(later)) e.cd[k] = cb.g + ms;     // one after another
  Object.assign(e, { x: CB.L - LC_OUT, y: 132, view: 0, want: 0, aim: 0 }); K.road = lcLane([[e.x, e.y], [104, 132]], LC_LANE); K.road.shown = false; lcEnter(e, a, 'lurks');
  bdAdd({ y: 0, draw: () => {}, update: step => {
    const goes = (v, to, by) => v < to ? Math.min(to, v + by) : Math.max(to, v - by), lies = lcCargo().length;
    K.reach = goes(K.reach, K.roused ? 22 : 14, 0.07 * step); K.low = goes(K.low, K.roused ? 1 : 0.62, 0.0007 * step); while (K.ruts.length && cb.g - K.ruts[0][2] > 2400) K.ruts.shift();
    const waits = k => { e.cd[k] = Math.max(e.cd[k] ?? 0, cb.g + 40); }, near = Math.hypot((cb.hero.x - e.x) / 116, (cb.hero.y - e.y) / 88) <= 1; if (lies < 2) waits('gather'); if (lies > 2) waits('cargo');
    const others = Object.keys(later).filter(k => e.cd[k] <= cb.g); if (others.length && (K.plain || !near)) waits('mine'); else others.forEach(waits);         // by turns: a grab, then something else
  } });
  bdAdd({ sortY: () => e.y + 0.1, draw: ctx => { if (!e.dead) K.loot.forEach((_, i) => lcGlow(ctx, ...lcPut(e, ...[[-9, 0, 38], [7, 7, 33], [-1, -6, 41], [12, -1, 38], [-15, 5, 31]][i]), i)); } });
}
function lcEnter(e, a, st) { a.st = st; a.g0 = cb.g; a.dazed = st === 'dazed'; e.since = cb.g; }
function lcRests(e, a, ms) { lcLetGo(e); a.end = cb.g; a.rest = ms; }
function lcLetGo(e) {                                  // all its hands are home, its train is fog
  const K = lcOf(); for (const o of K.arms) o.until = cb.g; K.arms = []; lcNoTrain(true); if (K.road) K.road.shown = false; K.ring = null; if (K.wheel) { K.wheel.goes(); K.wheel = null; }
}
function lcStep(e, step) {                             // one step of a move; at its end it rests (gbStep)
  const K = lcOf(), a = e.act, h = cb.hero, p = e.phase > 1 ? 1 : 0, ms = cb.g - a.g0, all = lcLong(e, a.st), k = all ? Math.min(1, ms / all) : 1, over = ms >= all, next = st => lcEnter(e, a, st);
  const looks = () => { e.aim = glDir(angTo(e, h)) * 45; }, eased = 1 - (1 - k) * (1 - k), slides = () => lcRolls(e, a, a.from[0] + (a.goal[0] - a.from[0]) * eased, a.from[1] + (a.goal[1] - a.from[1]) * eased, k < 0.4);
  switch (a.st) {
    case 'lurks':
      if (a.what !== 'comes' && k < 0.45) lcAims(e, a);
      K.road.fill = k;
      if (over) { lcSetsOff(e, a); if (a.what !== 'comes' && p) lcFollow(e, LC_TAIL); next('across'); } break;
    case 'across': case 'drives':
      a.on += LC_RUN * step * (a.st === 'drives' || a.what === 'across' && a.more > 0 && !lcHere(e) && ms < 200 ? Math.min(1, 0.35 + ms / 260) : 1);
      lcRolls(e, a, ...lcAt(K.road, a.on), true);
      if (a.st === 'drives') for (const f of a.fetches) if (!f.had && f.o.lies() && a.on + 24 >= f.s) { f.o.taken(); f.had = true; }
      if (a.what !== 'comes' && lcSnag(e, a)) lcSwerves(e, a);
      else if (a.on >= K.road.total) {
        if (a.st === 'drives' && a.fetches.length && !a.fetches.at(-1).had) lcSwerves(e, a);         // it isn't there any more
        else if (a.what === 'across' && a.more > 0) { lcNoTrain(true); lcLurks(e, a); }
        else { a.from = [e.x, e.y]; a.goal = [e.x + a.heading[0] * 26, e.y + a.heading[1] * 26]; lcDust(...lcPut(e, 30, 0, 0)); lcNoTrain(false); next('skids'); }
      } break;
    case 'skids': slides(); if (over) { if (a.what === 'comes') { looks(); next('rears'); } else lcRests(e, a); } break;
    case 'swerves': slides(); e.aim = LC_SLEWS[glDir(e.aim)] * 45; if (over) next('dazed'); break;
    case 'dazed':
      if (over && !K.arms.length && K.wheel && !a.mends) { a.mends = true; lcMends(e, a); }
      else if (over && lcAllHome()) { if (K.wheel) { K.wheel.until = cb.g; K.wheel = null; } cb.shake = { from: cb.real, ms: 100, amp: 1 }; lcRests(e, a, 200); } break;
    case 'bulges':
      if (ms < all * 0.42) { looks(); for (const o of K.arms) o.lays(lcRoute(e, h.x, h.y, o.bend)); }                        // its lanes follow him, and then they stay
      if (over) next('grabs'); break;
    case 'grabs': if (lcAllHome()) next('folds'); break;
    case 'rummages': looks(); if (over) next('throws'); break;
    case 'throws': if (!a.threw && ms >= LC_STEP) { a.threw = true; lcThrows(e, a); } if (over) lcRests(e, a); break;
    case 'digs':
      K.road.fill = k;
      if (over) { lcSetsOff(e, a); if (a.what === 'across') a.more++; next(a.what === 'gather' ? 'drives' : 'across'); } break;                // (that one is only its way out)
    case 'rears':
      if (a.what === 'circle') { if (k < 0.6 || !a.mid) lcMiddle(e, a); K.road.fill = k * 0.45; }
      looks(); if (over) { next('calls'); lcShout(e.x, e.y - 92); cb.shake = { from: cb.real, ms: 300, amp: 2 }; } break;
    case 'calls':
      if (a.what === 'circle') K.road.fill = 0.45 + 0.55 * k;
      if (over) { if (a.what === 'comes') lcRests(e, a, 450); else { K.road.landed = cb.g; K.trail = [[e.x, e.y]]; lcFollow(e, LC_TRAIN[p]); next('circles'); } } break;
    case 'circles': lcRound(e, a, ms, step); if (over) lcCloses(e, a); break;
    case 'closes':
      e.aim = glDir(angTo(e, a.mid)) * 45; K.ring.fill = k;
      if (over) {
        K.ring.landed = cb.g; cb.shake = { from: cb.real, ms: 220, amp: 3 }; cbImpact('smash-hit', a.mid.x, a.mid.y - 10);
        const his = K.arms.at(-1), had = lcTakes(e, (x, y) => lcFar(a.mid.x, a.mid.y, x, y) <= LC_GRAB, a.mid.x, a.mid.y); if (had) { for (const o of K.arms) o.stays = 420; if (his) his.has = had; }
        next('knots');
      } break;
    case 'knots': if (lcAllHome()) { lcNoTrain(false); next('folds'); } break;
    default: if (over) lcRests(e, a);                  // folds
  }
}
function lcPose(e, a, t = cb.g) {                      // which of its drawings is up: [action, drawing]
  const [, , act, seen] = LC_OWN[a.st], ms = Math.max(0, t - a.g0);
  if (a.st === 'grabs' || a.st === 'knots') return ['reach', ms < 2 * LC_STEP ? Math.floor(ms / LC_STEP) : 2 + Math.floor(ms / LC_STEP) % 2];
  if (!seen) { const [, n, d] = BOSSES[e.boss].anims[act]; return [act, Math.floor(ms / d) % n]; }
  return [act, seen[Math.min(seen.length - 1, Math.floor(ms / lcLong(e, a.st) * seen.length))]];
}

// ---- what it does to him, and he to it
function lcHarms(what, inside, dmg, x, y) {            // x, y: where from
  const h = cb.hero, was = h.hurtAt, e = lcHim(); if (!inside(h.x, h.y) && !cb.stepFrom) return false;
  if (!cbStrikeHero(e, inside, what, dmg)) return false;
  if (h.hurtAt === cb.g && was !== cb.g) { cbHeroStruck({ x, y }, null, dmg); return 'hurt'; }
  return true;
}
function lcTakes(e, inside, x, y) {                    // a hand has got him: it has a light of his
  const h = cb.hero, A = gbAbility(BOSSES[e.boss], 'mine'), v = Math.round(A.dmg * 0.6); if (lcHarms(A.name, inside, A.dmg, 2 * h.x - x, 2 * h.y - y) !== 'hurt') return 0;
  lcShout(h.x, h.y - 54); bdSparks(h.x, h.y, 8, 7, 22); cbLog('Mine!            it has a light of his: strike it!'); return v;
}
function lcLoads(v) { const L = lcOf().loot; L.push(v); if (L.length > LC_LOAD) L[0] += L.pop(); }
function lcSpills(e, x, y) {                           // one falls out, at the feet of who struck it
  const K = lcOf(); if (!K.loot.length) return; const [bx, by] = lcOn(e, x, y), [ux, uy] = bdUnit(x - e.x, y - e.y), t = Math.random() - 0.5;
  lcLight(e.x, e.y - 34, ...lcInside(bx + (ux * Math.cos(t) - uy * Math.sin(t)) * 30, by + (ux * Math.sin(t) + uy * Math.cos(t)) * 30), K.loot.pop());
}
function lcHurt(e, h) { if (cb.trek && BOSSES[e.boss]?.fog) lcSpills(e, ...(h.src || [cb.hero.x, cb.hero.y])); }       // (cbHit)

// ---- Mine!: arms, each along its lane, straight out of its mouth or round from its side
function lcWindup(e, a) {
  const K = lcOf(), h = cb.hero, p = e.phase > 1 ? 1 : 0; K.bend = -K.bend; e.aim = glDir(angTo(e, h)) * 45; lcEnter(e, a, 'bulges');
  (p ? [0, K.bend, -K.bend] : [0, K.bend]).forEach((b, i) => lcArm(e, lcRoute(e, h.x, h.y, b), { bend: b, waits: lcLong(e, 'bulges') + i * 170, stays: 260, grabs: true, high: b ? 30 : 33, down: 9 }));
}
function lcRoute(e, x, y, round, past = 20) {          // over the floor to there
  x = bdHeld(x, CB.L + 8, CB.R - 8); y = bdHeld(y, 40, 300);
  if (!round) { const [ax, ay] = lcPut(e, 21, 0, 0), [ux, uy] = bdUnit(x - ax, y - ay); return [[ax, ay], [x + ux * past, y + uy * past]]; }
  const [ax, ay_] = lcPut(e, -3, -11 * round, 0), ay = ay_ / LC_LEAN, by = y / LC_LEAN, d = Math.hypot(x - ax, by - ay) || 1, far = bdHeld(d * 0.62, 44, 78), ox = (by - ay) / d * round, oy = -(x - ax) / d * round;
  const c1 = [ax + ox * far, ay + oy * far], c2 = [x + ox * far, by + oy * far], end = [x - ox * 3, by - oy * 3];
  return Array.from({ length: 14 }, (_, i) => { const t = i / 13, u = 1 - t, q = j => u * u * u * [ax, ay][j] + 3 * u * u * t * c1[j] + 3 * u * t * t * c2[j] + t * t * t * end[j]; return [q(0), q(1) * LC_LEAN]; });
}
const lcAllHome = () => { const K = lcOf(); K.arms = K.arms.filter(o => o.until > cb.g); return !K.arms.length; };
function lcArm(e, way, o) {                            // out (0.52 px each ms), round what is there, and home. A blow anywhere on it: it lets go, and the wagon is hurt
  const K = lcOf(); Object.assign(o, { lane: lcLane(way, LC_ARM), does: 'waits', ms: 0, far: 0, has: 0, x: way[0][0], y: way[0][1], hurt: null }); o.lane.shown = o.red !== false;
  const over = s => {                                  // so many px along it, in the air, and never quite still
    const L = o.lane, v = bdHeld(s / Math.max(1, L.total) / 0.75, 0, 1), up = o.high + (o.down - o.high) * v * v * (3 - 2 * v), sway = Math.sin(s / 15 - cb.g / (o.hurt !== null ? 45 : 110)) * (o.hurt !== null ? 3.4 : 1.8) * Math.sin(Math.PI * bdHeld(s / Math.max(1, o.far), 0, 1));
    const [x, y] = lcAt(L, s), [ux, uy] = lcAlong(L, s); return [x + uy * sway, y - ux * sway - up];
  };
  o.lays = pts => { const f = o.lane.fill; Object.assign(o.lane, lcLane(pts, LC_ARM), { fill: f }); };
  o.near = (x, y) => { let best = lcAt(o.lane, o.far), d = 1e9; if (o.does !== 'reaches' && o.does !== 'holds') return { x: -999, y: -999 }; for (let s = 0; s <= o.far; s += 6) { const q = lcAt(o.lane, s), r = Math.hypot(q[0] - x, q[1] - y); if (r < d) { d = r; best = q; } } return { x: best[0], y: best[1] }; };
  o.struck = () => {
    if (o.hurt !== null || o.does !== 'reaches' && o.does !== 'holds') return; const h = cb.hero, q = o.near(h.x, h.y); o.hurt = cb.g; o.does = 'home';
    if (o.has) { const [ux, uy] = bdUnit(h.x - q.x, h.y - q.y), v = o.has; o.has = 0; lcLight(...lcAt(o.lane, o.far), ...lcInside(q.x + ux * 16, q.y + uy * 16), v); }
    cbHit(e, { what: 'Its arm', dmg: 100, tier: 'heavy', el: CB_EL[cbStance()], src: [h.x, h.y] });
  };
  o.update = step => {
    const L = o.lane, h = cb.hero; o.ms += step;
    if (o.does === 'waits') { L.fill = Math.min(1, o.ms / o.waits); if (o.ms >= o.waits) { L.landed = cb.g; o.does = 'reaches'; o.ms = 0; } }
    else if (o.does === 'reaches') {
      o.far = Math.min(L.total, o.far + 0.52 * step); const q = lcAt(L, o.far);
      if (o.grabs && lcFar(...q, h.x, h.y) <= 13) { const from = lcAt(L, Math.max(0, o.far - 20)); if (cb.g >= (o.tries ?? 0)) { o.has = lcTakes(e, (x, y) => lcFar(...q, x, y) <= 13, ...from); o.tries = cb.g + 300; o.grabs = !o.has; } }
      if (o.has || o.far >= L.total) { o.does = 'holds'; o.ms = 0; }
    } else if (o.does === 'holds') { if (o.ms >= o.stays) o.does = 'home'; }
    else { o.far -= (o.hurt !== null ? 0.62 : 0.32) * step; if (o.far <= 0) { if (o.has) lcLoads(o.has); o.until = cb.g; } }
    if (o.brings && o.does === 'home') { [o.brings.x, o.brings.y] = lcAt(L, Math.max(0, o.far)); o.brings.lift = 0; }
  };
  o.sortY = () => way.at(-1)[1] + 3; o.shade = ctx => {      // its shadow
    if (o.does === 'waits' || o.far < 5) return; ctx.fillStyle = SHADOW_SHADE; const pts = []; for (let s = 0; s <= o.far; s += 5) pts.push(lcAt(o.lane, s)); if (pts.length > 1) lcStrip(ctx, pts, 0, 3);
  };
  o.draw = ctx => {
    if (o.does === 'waits' || o.far < 5) return; const n = Math.max(2, Math.floor(o.far / 3)), pts = Array.from({ length: n + 1 }, (_, i) => over(o.far * i / n)), white = o.hurt !== null && cb.g - o.hurt < 83;
    for (const [tone, off, half] of [[LC_LINE, 0, 5.2], [LC_CLOTH[0], 0, 4.2], [LC_CLOTH[1], -1.7, 2.5], [LC_CLOTH[2], -3, 1.2], [LC_CLOTH[3], 2.7, 0.9]]) { ctx.fillStyle = white ? '#ffffff' : tone; lcStrip(ctx, pts, off, half); }
    if (!white) for (let s = o.far - 24, i = 0; s > 8; s -= 17, i++) { const [x, y] = over(s); blit(ctx, LC_PIC.sleeve, (i % 3 === 1 ? 6 : 5) * 12, 0, 12, 12, x - 6, y - 6); }          // its seams, and a patch on every elbow
    const tip = over(o.far), was = over(Math.max(0, o.far - 9)), row = ((Math.round(Math.atan2(tip[1] - was[1], tip[0] - was[0]) / (Math.PI / 8)) % 16) + 16) % 16;
    const how = o.hurt !== null || o.does === 'reaches' && o.far < o.lane.total - 26 ? 0 : o.does === 'reaches' ? 1 : o.has ? 3 : 2; blit(ctx, LC_PIC.hand, how * 40, row * 40, 40, 40, tip[0] - 20, tip[1] - 20);
  };
  K.arms.push(o); return bdAdd(o);
}
function lcStrip(ctx, pts, off, half) {                // a band along a line, so far off it towards the light (from up there on the left), so wide; piece by piece, or it has holes where it bends
  let was = null; pts.forEach(([x, y], i) => {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], [ux, uy] = bdUnit(b[0] - a[0], b[1] - a[1]), c = off * (uy * -0.5 + ux * 0.87);
    const now = [[x + uy * (c + half), y - ux * (c + half)], [x + uy * (c - half), y - ux * (c - half)]]; if (was) bdFill(ctx, [was[0], now[0], now[1], was[1]]); was = now;
  });
}
function lcMends(e, a) {                               // a hand goes for the wheel
  const K = lcOf(), W = K.wheel; e.aim = LC_SLEWS[e.view ?? 0] * 45; lcArm(e, lcRoute(e, W.x, W.y - 2, 0, 0), { waits: 1, stays: 160, grabs: false, brings: W, red: false, high: 27, down: 5 });
}

// ---- Lost Cargo: a crate, a barrel, a sack. It goes to pieces where it comes down; a blow bats its wreck away, and into the wagon if that is the way it goes
const lcCargo = () => cb.objs.filter(o => o.cargo && o.lies());
function lcThrows(e, a) {
  const h = cb.hero, p = e.phase > 1 ? 1 : 0, lying = lcCargo(), n = LC_CARGO[p], goals = [], first = Math.random() * 6.28, [hx, hy] = bdAhead(h, 300), r = (lo, hi) => lo + Math.random() * (hi - lo);
  while (lying.length + n > 7) lying.shift().goes();
  for (let i = 0; i < n; i++) {
    let d = i ? r(38, 56) : 0, t = first + i * 6.283 / (n - 1), at = lcInside(Math.round(hx + Math.cos(t) * d), Math.round(hy + Math.sin(t) * d * 0.72));
    for (let j = 0; j < 8 && goals.some(q => Math.hypot(q[0] - at[0], q[1] - at[1]) <= 26); j++) { d = r(36, 74); at = lcInside(Math.round(h.x + Math.cos(first + j * 0.8) * d), Math.round(h.y + Math.sin(first + j * 0.8) * d * 0.72)); }
    goals.push(at); const [x, y] = lcPut(e, i ? 14 : 52, 0, 0); lcPiece(e, i % 3, [x, y], at, i ? 32 : 56, i * 130, p ? 640 : 740);
  }
}
function lcPiece(e, kind, from, goal, high, waits, takes) {
  const o = { cargo: true, x: from[0], y: from[1], does: 'comes', ms: 0, lift: high, f: 1, way: [0, 0], ring: lcDisc(...goal, 15), white: -1 }; o.ring.shown = false;
  const rests = (since = 2 * LC_STEP) => { o.does = 'lies'; o.ms = since; o.lift = 0; o.f = since ? 0 : 7; }, his = () => lcOn(e, o.x, o.y);
  o.lies = () => o.does === 'lies' && o.until > cb.g; o.left = () => o.does === 'comes' ? waits + takes - o.ms : 1e9;
  o.struck = () => {
    if (o.does !== 'lies') return; const h = cb.hero, [bx, by] = his(); o.does = 'flies'; o.ms = 0; o.white = cb.g + 66; o.way = bdUnit(o.x - h.x, o.y - h.y); o.from = [o.x, o.y]; cb.shake = { from: cb.real, ms: 120, amp: 2 };
    o.home = lcHere(e) && !e.dead && Math.abs(angDiff(Math.atan2(o.way[1], o.way[0]) * 180 / Math.PI, Math.atan2(by - o.y, bx - o.x) * 180 / Math.PI)) < 65;
  };
  o.update = step => {
    o.ms += step;
    if (o.does === 'comes') {
      const k = bdHeld((o.ms - waits) / takes, 0, 1); if (o.ms >= waits) o.ring.shown ||= o.ring.landed === null; o.ring.fill = k; o.x = from[0] + (goal[0] - from[0]) * k; o.y = from[1] + (goal[1] - from[1]) * k; o.lift = high * (1 - k) + 176 * k * (1 - k); o.f = 1 + Math.floor(o.ms / LC_STEP) % 6;
      if (k >= 1) { o.ring.landed = cb.g; rests(0); o.white = cb.g + 33; lcCrash(o.x, o.y, kind); cb.shake = { from: cb.real, ms: 130, amp: 2 }; const A = gbAbility(BOSSES[e.boss], 'cargo'); lcHarms(A.name, (x, y) => lcFar(...goal, x, y) <= 15, A.dmg, o.x, o.y - 1); }
    } else if (o.does === 'lies') o.f = o.ms < 2 * LC_STEP ? 7 + Math.floor(o.ms / LC_STEP) : 0;
    else if (o.does === 'flies') {
      const [bx, by] = his(), far = Math.hypot(bx - o.x, by - o.y); let [wx, wy] = o.way; if (e.dead || !lcHere(e)) o.home = false;
      if (o.home) { const [ux, uy] = bdUnit(bx - o.x, by - o.y), k = wx * ux + wy * uy > 0 ? Math.min(1, step * 0.014) : 1; [wx, wy] = o.way = bdUnit(wx + (ux - wx) * k, wy + (uy - wy) * k); }
      const left = o.home ? 1 : bdHeld(1 - Math.hypot(o.x - o.from[0], o.y - o.from[1]) / 74, 0, 1), v = 0.29 * Math.max(0.35, left) * step, stops = !cbClampMove(o, o.x + wx * v, o.y + wy * v, (x, y) => blocked(x, y, 5));
      o.lift = 11 * Math.abs(Math.sin(o.ms / 170)) * left; o.f = 9 + Math.floor(o.ms / LC_STEP) % 6;
      if (o.home && far < 17) { lcSpills(e, o.x, o.y); cbHit(e, { what: 'Its own cargo', dmg: 260, tier: 'crushing', el: CB_EL[cbStance()], src: [o.x, o.y] }); o.breaks(); }
      else if (!o.home && stops) o.breaks(); else if (!o.home && left <= 0) rests();
    } else if (o.does === 'taken') { const k = Math.min(1, o.ms / 120); o.x = o.from[0] + (e.x - o.from[0]) * k; o.y = o.from[1] + (e.y - o.from[1]) * k; o.lift = 30 * k; if (k >= 1) o.until = cb.g; }
  };
  o.taken = () => { o.does = 'taken'; o.ms = 0; o.from = [o.x, o.y]; };             // back into the load
  o.breaks = () => { cbImpact('smash-hit', o.x, o.y - 12); lcCrash(o.x, o.y, kind); o.until = cb.g; };
  o.goes = () => { if (o.ring.shown || o.does !== 'comes') lcWisps(o.x, o.y - 8); o.until = cb.g; };
  o.draw = ctx => {
    if (o.does === 'comes' && o.ms < waits) return; groundShadow(ctx, o.x, o.y, 9.5, 3);
    if (cb.g < o.white) lcWhite(ctx, LC_PIC.cargo, o.f, kind, 44, 40, o.x - 22, o.y - 30 - o.lift); else blit(ctx, LC_PIC.cargo, o.f * 44, kind * 40, 44, 40, Math.round(o.x) - 22, Math.round(o.y - o.lift) - 30);
  };
  return bdAdd(o);
}
function lcWhite(ctx, path, f, row, w, h, x, y) { const p = glPad('lc-white', 64, 64); blit(p, path, f * w, row * h, w, h, 0, 0); p.globalCompositeOperation = 'source-atop'; p.fillStyle = '#ffffff'; p.fillRect(0, 0, w, h); ctx.drawImage(p.canvas, 0, 0, w, h, Math.round(x), Math.round(y), w, h); }

// ---- on its wheels
function lcRolls(e, a, x, y, harms) {                  // on to there, over whoever is in the way
  const K = lcOf(), dx = x - e.x, dy = y - e.y, h = cb.hero; e.x = x; e.y = y; e.outside = !lcHere(e); if (Math.hypot(dx, dy) < 0.01) return;
  a.heading = bdUnit(dx, dy); e.aim = Math.atan2(dy, dx) * 180 / Math.PI; let [lx, ly] = K.trail.at(-1) ?? [x, y];
  for (let d = Math.hypot(x - lx, y - ly); d >= 2; d -= 2) { lx += (x - lx) / d * 2; ly += (y - ly) / d * 2; K.trail.push([lx, ly]); const t = lcWay(e), c = Math.cos(t), s = Math.sin(t); for (const r of [-14.4, 14.4]) K.ruts.push([Math.round(lx - 19 * c - r * s), Math.round(ly + (-19 * s + r * c) * LC_FLAT), cb.g]); }
  if (!harms || cb.g < (a.spares ?? 0)) return;
  const inside = (px, py) => lcFar(...lcOn(e, px, py), px, py) < LC_LANE, q = lcOn(e, h.x, h.y); if (!inside(h.x, h.y)) return;
  if (lcHarms(a.A.name, inside, a.A.runs ?? a.A.dmg, q[0] - a.heading[0] * 8, q[1] - a.heading[1] * 8)) a.spares = cb.g + 700;
}
function lcSetsOff(e, a) {                             // (it has a way it goes from the first: on a quick screen its first step is less than a pixel, and it has not moved yet)
  const K = lcOf(); K.road.landed = cb.g; a.on = 0; a.heading = lcAlong(K.road, 0); K.trail = [[e.x, e.y]]; if (lcHere(e)) lcDust(...lcPut(e, -24, 0, 0));
}
const lcBehind = (e, gap) => { const t = lcOf().trail; return t.length ? t[bdHeld(t.length - 1 - Math.round(gap / 2), 0, t.length - 1)] : [e.x, e.y]; };           // where it was, so many px ago
function lcMaps(e, a) {                                // All of It!: its road from piece to piece, the nearest one first
  const K = lcOf(), left = lcCargo(), stops = [], [x0, y0, x1, y1] = BOSSES[e.boss].room; let at = e;
  while (left.length && stops.length < 5) { left.sort((p, q) => apart(p, at) - apart(q, at)); at = left.shift(); stops.push(at); }
  const knots = [[e.x, e.y], ...stops.map(o => [o.x, o.y])], [qx, qy] = knots.at(-2), [zx, zy] = knots.at(-1), [ux, uy] = bdUnit(zx - qx, zy - qy); knots.push([bdHeld(zx + ux * 30, x0, x1), bdHeld(zy + uy * 30, y0, y1)]);
  const legs = knots.length - 1, per = Math.floor(22 / legs), way = [];
  for (let i = 0; i < legs; i++) { const p = knots[Math.max(0, i - 1)], b = knots[i], c = knots[i + 1], d = knots[Math.min(legs, i + 2)]; for (let j = 0; j < per; j++) { const t = j / per; way.push([0, 1].map(q => 0.5 * (2 * b[q] + (c[q] - p[q]) * t + (2 * p[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - p[q] - 3 * c[q] + d[q]) * t * t * t))); } }
  way.push(knots.at(-1)); K.road = lcLane(way, LC_LANE);
  a.fetches = stops.map(o => { let best = 0; K.road.fine.forEach((q, i) => { if (Math.hypot(q[0] - o.x, q[1] - o.y) < Math.hypot(K.road.fine[best][0] - o.x, K.road.fine[best][1] - o.y)) best = i; }); return { o, s: best * 2, had: false }; }).sort((p, q) => p.s - q.s);
  const to = lcAt(K.road, 24); e.aim = Math.atan2(to[1] - e.y, to[0] - e.x) * 180 / Math.PI;
}
function lcLeaves(e, a) {                              // Through the Fog: out, by the nearer edge
  const K = lcOf(); K.side = e.x < CB.MID ? -1 : 1; K.road = lcLane([[e.x, e.y], [K.side < 0 ? CB.L - LC_OUT : CB.R + LC_OUT, e.y]], LC_LANE); e.aim = K.side < 0 ? 180 : 0;
}
function lcLurks(e, a) { const K = lcOf(); if (Math.random() < 0.4) K.side = -K.side; a.more--; lcEnter(e, a, 'lurks'); lcAims(e, a); e.view = e.want = glDir(e.aim); }         // where it comes in again
function lcAims(e, a) {
  const K = lcOf(), S = K.side, p = e.phase > 1 ? 1 : 0; let y = bdHeld(Math.round(cb.hero.y), 64, 290);
  for (const [, py, , ph] of lcBoxes()) { const m = py - ph / 2, off = y - m; if (Math.abs(off) < 15) y = m + (off >= 0 ? 15 : -15); }                  // right beside a column, or well clear of it
  const ax = S < 0 ? CB.L - LC_OUT : CB.R + LC_OUT, bx = a.more === 0 ? CB.MID - S * 34 : ax - S * (CB.W + 2 * LC_OUT + (p ? LC_TAIL * LC_APART : 0)), f = K.road?.fill ?? 0;
  e.x = ax; e.y = y; e.outside = true; e.aim = S < 0 ? 0 : 180; K.road = lcLane([[ax, y], [bx, y]], LC_LANE); K.road.fill = a.st === 'lurks' ? f : 0;
}
function lcSnag(e, a) {                                // what catches its wheel: a column; or, in the fog, what it can't see, its own cargo
  if (!lcHere(e)) return false; const [hx, hy] = a.heading;
  for (const [px, py, pw, ph] of lcBoxes()) { const x = px + pw / 2, y = py - ph / 2; if (Math.abs(e.x + hx * 12 - x) < 12 && Math.abs(e.y + hy * 12 - y) < 17) { cbImpact('crash', x, y - 8); return true; } }
  if (a.what === 'across') for (const o of lcCargo()) if (Math.abs(e.x + hx * 16 - o.x) < 10 && Math.abs(e.y + hy * 16 - o.y) < 11) { o.breaks(); return true; }
  return false;
}
function lcSwerves(e, a) {                             // off comes a wheel, and it slides on without it
  const K = lcOf(), [x0, y0, x1, y1] = BOSSES[e.boss].room; K.road.shown = false; cb.shake = { from: cb.real, ms: 280, amp: 4 }; a.from = a.goal = [e.x, e.y];
  for (const far of [58, 72, 44, 88, 30, 104, 16]) { const x = bdHeld(e.x + a.heading[0] * far, x0, x1), y = bdHeld(e.y + a.heading[1] * far, y0, y1); if (!blocked(x, y, 8)) { a.goal = [x, y]; break; } }
  K.wheel = lcWheel(...lcPut(e, 16.5, 14.4, 0), ...lcInside(a.goal[0] - 38, a.goal[1] + 27)); lcDust(K.wheel.x, K.wheel.y); lcNoTrain(true); a.mends = false; cbLog(`${BOSSES[e.boss].name}: off comes a wheel · DAZED`); lcEnter(e, a, 'swerves');
}
function lcWheel(x0, y0, x1, y1) {                     // it rolls off, topples, and lies there until a hand comes for it
  const o = { x: x0, y: y0, lift: 0, f: 0 }, g0 = cb.g; let there = false;
  o.update = () => { const ms = cb.g - g0, k = ms / 700; if (k < 1) { const s = 1 - (1 - k) * (1 - k); o.x = x0 + (x1 - x0) * s; o.y = y0 + (y1 - y0) * s; o.lift = Math.abs(Math.sin(k * Math.PI * 3)) * 13 * (1 - k); const f = Math.floor(k * 13) % 3; o.f = x1 >= x0 ? f : 2 - f; } else { if (!there) { there = true; o.x = x1; o.y = y1; o.lift = 0; } o.f = Math.min(7, 3 + Math.floor((ms - 700) / LC_STEP)); } };
  o.draw = ctx => { groundShadow(ctx, o.x, o.y, 9.5, 2.6); blit(ctx, LC_PIC.wheel, o.f * 36, 0, 36, 36, Math.round(o.x) - 18, Math.round(o.y - o.lift) - 30); }; o.goes = () => { if (o.until > cb.g) { lcWisps(o.x, o.y - 4); o.until = cb.g; } }; return bdAdd(o);
}

// ---- Circle the Wagons: barrel carts out of the fog, and all of them drive round him, closer and closer
function lcFollow(e, n) { const K = lcOf(); K.carts = Array.from({ length: n }, (_, i) => lcCart(e, LC_FIRST + i * LC_APART)); }
function lcNoTrain(now) { const K = lcOf(); K.carts.forEach((o, i) => { if (now || !o.rides()) o.goes(); else o.fades = cb.g + i * 90; }); K.carts = []; }
function lcCart(e, gap) {                              // it follows in the wagon's ruts, so far behind it. One blow, and it is fog
  const o = { x: -999, y: -999, out: null, gone: null, dir: 0, rocks: 0, off: Math.random() * 6 };
  o.rides = () => o.out !== null && o.gone === null; o.struck = () => { if (o.rides()) { cb.shake = { from: cb.real, ms: 120, amp: 2 }; o.goes(); } };
  o.goes = () => { if (o.gone !== null) return; if (o.out === null) { o.until = cb.g; return; } o.gone = cb.g; o.until = cb.g + 4 * LC_STEP; lcWisps(o.x, o.y - 14, 9); };
  o.update = () => {
    if (o.gone !== null) return; if (o.fades && cb.g >= o.fades) { o.goes(); return; }
    const K = lcOf(); if (o.out === null) { if ((K.trail.length - 1) * 2 < gap) return; o.out = cb.g; const [x, y] = lcBehind(e, gap); lcWisps(x, y - 12); }
    const [x, y] = lcBehind(e, gap), [ax, ay] = lcBehind(e, gap + 8), [bx, by] = lcBehind(e, gap - 8), h = cb.hero; if (Math.hypot(bx - ax, by - ay) > 1) o.dir = glDir(Math.atan2(by - ay, bx - ax) * 180 / Math.PI);
    o.rocks = Math.hypot(x - o.x, y - o.y) < 0.2 && Math.sin(cb.g / 90 + o.off) > 0.4 ? 1 : 0; o.x = x; o.y = y;
    const inside = (px, py) => Math.abs(px - x) < 15 && Math.abs(py - y) < 11; if (e.act && ['across', 'drives', 'circles', 'swerves'].includes(e.act.st) && cb.g >= (o.again ?? 0) && inside(h.x, h.y) && lcHarms('A cart', inside, 30, x, y)) o.again = cb.g + 700;
  };
  o.draw = ctx => {
    if (o.out === null) return; const f = o.gone === null ? Math.floor((cb.g - o.out) / LC_STEP) % 4 : Math.min(3, Math.floor((cb.g - o.gone) / LC_STEP)), row = o.gone === null ? o.dir : [6, 7, 0, 1, 2].includes(o.dir) ? 8 : 9;
    if (o.gone === null || f < 2) groundShadow(ctx, o.x, o.y, 14.5, 4.4); if (o.gone !== null && cb.g - o.gone < 33) lcWhite(ctx, LC_PIC.cart, f, row, 56, 56, o.x - 28, o.y - 42); else blit(ctx, LC_PIC.cart, f * 56, row * 56, 56, 56, Math.round(o.x) - 28, Math.round(o.y) - 42 - o.rocks);
  };
  return bdAdd(o);
}
function lcMiddle(e, a) {                              // its way round him, from where it stands on
  const K = lcOf(), x = Math.round(bdHeld(cb.hero.x, CB.L + 92, CB.R - 92)), y = Math.round(bdHeld(cb.hero.y, 132, 232)), f = K.road?.fill ?? 0; a.mid = { x, y }; a.turn = Math.atan2((e.y - y) / LC_LEAN, e.x - x); a.spin = (e.x - x) * Math.sin(lcWay(e)) - (e.y - y) * Math.cos(lcWay(e)) >= 0 ? 1 : -1;
  K.road = lcLane(Array.from({ length: 24 }, (_, i) => { const t = a.turn + a.spin * 6.2832 * i / 23; return [x + Math.cos(t) * LC_RING[0], y + Math.sin(t) * LC_RING[0] * LC_LEAN]; }), LC_LANE); K.road.fill = f;
}
function lcRound(e, a, ms, step) {
  const u = Math.min(1, ms / lcLong(e, 'circles')), r = LC_RING[0] + (LC_RING[1] - LC_RING[0]) * u * u * (3 - 2 * u); a.turn += a.spin * LC_RUN * step / (r * Math.hypot(Math.sin(a.turn), LC_LEAN * Math.cos(a.turn)));       // as fast on the screen all the way round
  const x = a.mid.x + Math.cos(a.turn) * r, y = a.mid.y + Math.sin(a.turn) * r * LC_LEAN, d = Math.hypot(x - e.x, y - e.y), k = Math.min(1, LC_RUN * step * (ms < 420 ? 1.25 : 1.6) / (d || 1)); lcRolls(e, a, e.x + (x - e.x) * k, e.y + (y - e.y) * k, true);
}
function lcCloses(e, a) {                              // they stop, and every hand goes for the middle
  const K = lcOf(), { x, y } = a.mid; lcEnter(e, a, 'closes'); K.ring = lcDisc(x, y, LC_GRAB); e.aim = glDir(angTo(e, a.mid)) * 45;
  for (const c of [...K.carts.filter(o => o.rides()), e]) {
    const [ux, uy] = bdUnit(c.x - x, c.y - y), t = glDir(e.aim) * Math.PI / 4, from = c === e ? [c.x + 14 * Math.cos(t), c.y + 5 * Math.sin(t)] : [c.x, c.y], way = [from, [x + ux * 9, y + uy * 6]];
    lcArm(e, way, { waits: Math.max(1, lcLong(e, 'closes') - Math.hypot(way[1][0] - from[0], way[1][1] - from[1]) / 0.52), stays: 1500, grabs: false, red: false, high: c === e ? 26 : 17, down: 10 });
  }
}

// ---- what is red on the ground: a band along a line that may bend, and a ring; in whole pixels, filling in a checker, white as it lands
function lcLane(way, wide) {
  const fine = [way[0]]; let left = 2, total = 0, ground = 0;
  for (let i = 0; i + 1 < way.length; i++) { const [ax, ay] = way[i], [bx, by] = way[i + 1], far = Math.hypot(bx - ax, by - ay); let on = left; for (; on <= far; on += 2) fine.push([ax + (bx - ax) * on / far, ay + (by - ay) * on / far]); left = on - far; total += far; ground += lcFar(ax, ay, bx, by); }
  return { way, wide, fine, total, ground, fill: 0, landed: null, shown: true, drawn: {} };
}
const lcAt = (L, s) => L.fine[bdHeld(Math.round(s / 2), 0, L.fine.length - 1)];
const lcAlong = (L, s) => { const a = lcAt(L, s - 6), b = lcAt(L, s + 6); return bdUnit(b[0] - a[0], b[1] - a[1]); };
const lcOff = (L, x, y) => { let d = 1e9; for (let i = 0; i + 1 < L.way.length; i++) { const [ax, ay] = L.way[i], [bx, by] = L.way[i + 1]; d = Math.min(d, segDist({ x, y: y / LC_LEAN }, { x: ax, y: ay / LC_LEAN }, { x: bx, y: by / LC_LEAN })[0]); } return d; };       // how far off it that is, on the ground
function lcRows(way, r, most = Infinity) {             // the band along that line, as far as `most`: of each row of pixels, from where to where
  const rows = {}; let on = 0;
  for (let i = 0; i + 1 < way.length && on < most; i++) {
    const [ax, ay_] = way[i], ay = ay_ / LC_LEAN, cx = way[i + 1][0], cy = way[i + 1][1] / LC_LEAN, len = Math.hypot(cx - ax, cy - ay) || 0.001, k = Math.min(1, (most - on) / len), bx = ax + (cx - ax) * k, by = ay + (cy - ay) * k, nx = -(cy - ay) / len * r, ny = (cx - ax) / len * r; on += len;
    const box = [[ax + nx, ay + ny], [bx + nx, by + ny], [bx - nx, by - ny], [ax - nx, ay - ny]], ends = k < 1 ? [[ax, ay]] : [[ax, ay], [bx, by]];
    for (let y = Math.max(0, Math.floor((Math.min(ay, by) - r) * LC_LEAN)); y <= Math.min(CB.H - 1, Math.ceil((Math.max(ay, by) + r) * LC_LEAN)); y++) {
      const v = y / LC_LEAN; let lo = 1e9, hi = -1e9; const has = x => { lo = Math.min(lo, x); hi = Math.max(hi, x); };
      for (const [qx, qy] of ends) if (Math.abs(v - qy) <= r) { const s = Math.sqrt(r * r - (v - qy) ** 2); has(qx - s); has(qx + s); }
      box.forEach(([px, py], j) => { const [qx, qy] = box[(j + 1) % 4]; if (py <= v !== qy <= v) has(px + (v - py) / (qy - py) * (qx - px)); });
      if (lo <= hi) (rows[y] ??= []).push([Math.ceil(lo), Math.floor(hi)]);
    }
  }
  for (const y in rows) { const all = rows[y].sort((p, q) => p[0] - q[0]), res = [all[0]]; for (const [a, b] of all.slice(1)) if (a <= res.at(-1)[1] + 1) res.at(-1)[1] = Math.max(res.at(-1)[1], b); else res.push([a, b]); rows[y] = res; }
  return rows;
}
function lcEdge(out, inn) {                            // what of those rows isn't in these
  const res = []; for (const y in out) for (const [a, b] of out[y]) { let x = a; for (const [p, q] of inn[y] ?? []) { if (q < x || p > b) continue; if (p > x) res.push([x, +y, p - x]); x = q + 1; } if (x <= b) res.push([x, +y, b - x + 1]); } return res;
}
const lcCheck = {};
function lcChecker(ctx, tone) {                        // every other pixel
  return lcCheck[tone] ??= (() => { const c = Object.assign(document.createElement('canvas'), { width: 2, height: 2 }), p = c.getContext('2d'); p.fillStyle = tone; p.fillRect(0, 0, 1, 1); p.fillRect(1, 1, 1, 1); return ctx.createPattern(c, 'repeat'); })();
}
function lcDrawLane(ctx, L) {
  if (!L?.shown) return; if (L.landed !== null && cb.g - L.landed >= 60) { L.shown = false; return; }
  const tone = L.landed === null ? LC_RED : LC_WHITE, part = Math.ceil(L.fill * 6) / 6; L.drawn.edge ??= lcEdge(lcRows(L.way, L.wide), lcRows(L.way, L.wide - 1.7)); const band = L.drawn[part] ??= part > 0 ? lcEdge(lcRows(L.way, L.wide, part >= 1 ? Infinity : L.ground * part), {}) : [];
  ctx.fillStyle = tone; for (const [x, y, w] of L.drawn.edge) ctx.fillRect(x, y, w, 1); ctx.fillStyle = lcChecker(ctx, tone); for (const [x, y, w] of band) ctx.fillRect(x, y, w, 1);
}
const lcDisc = (x, y, r) => ({ x, y, r, fill: 0, landed: null, shown: true });
function lcDrawDisc(ctx, D) {                          // it fills inward
  if (!D?.shown) return; if (D.landed !== null && cb.g - D.landed >= 60) { D.shown = false; return; }
  const tone = D.landed === null ? LC_RED : LC_WHITE, rows = r => { const res = {}; if (r > 0) for (let j = -Math.floor(r * LC_LEAN); j <= r * LC_LEAN; j++) { const s = Math.sqrt(r * r - (j / LC_LEAN) ** 2); res[Math.round(D.y) + j] = [[Math.ceil(D.x - s), Math.floor(D.x + s)]]; } return res; }, out = rows(D.r);
  ctx.fillStyle = tone; for (const [x, y, w] of lcEdge(out, rows(D.r - 1.7))) ctx.fillRect(x, y, w, 1); ctx.fillStyle = lcChecker(ctx, tone); for (const [x, y, w] of lcEdge(out, rows(D.r * (1 - Math.ceil(D.fill * 4) / 4)))) ctx.fillRect(x, y, w, 1);
}

// ---- small things
function lcLight(x0, y0, x1, y1, worth, seeks) {       // it was Lio's, and is again if he comes for it in time
  const o = { x: x0, y: y0, light: true, up: 12, had: null }, g0 = cb.g; o.lies = () => o.had === null && !seeks && cb.g - g0 > 250;
  o.update = () => {
    const h = cb.hero, ms = cb.g - g0; if (o.had !== null) return; let k = Math.min(1, ms / 360); o.up = 6 + 1.6 * Math.sin(ms / 260);
    if (seeks) { k = Math.min(1, ms / 640); const s = Math.min(1, k * 2.2), x = x0 + (x1 - x0) * s, y = y0 + (y1 - y0) * s; o.x = x + (h.x - x) * k ** 3; o.y = y + (h.y - y) * k ** 3; o.up = 12 + 26 * Math.sin(Math.PI * k); }
    else { o.x = x0 + (x1 - x0) * k; o.y = y0 + (y1 - y0) * k; o.up += 24 * Math.sin(Math.PI * k) + 12 * (1 - k); }
    if (seeks ? k >= 1 : k > 0.6 && lcFar(o.x, o.y, h.x, h.y) < 13) { o.had = cb.g; o.until = cb.g + 230; bdSparks(h.x, h.y, 9, 8, 22); cb.nums.push({ v: worth, x: h.x, y: h.y - 34, g0: cb.g, el: 'gold' }); cbLog(`Lio has his light back  +${worth}`); }
    else if (!seeks && ms >= 4600) { o.had = cb.g; o.until = cb.g + 230; }                    // out it goes
  };
  o.draw = ctx => { const ms = cb.g - g0; if (o.had === null && !seeks && ms > 3300 && Math.floor(ms / 100) % 2) return; blit(ctx, LC_PIC.light, (o.had === null ? Math.floor(ms / LC_STEP) % 6 : Math.min(9, 6 + Math.floor((cb.g - o.had) / 60))) * 16, 0, 16, 16, Math.round(o.x) - 8, Math.round(o.y - o.up) - 8); };
  return bdAdd(o);
}
function lcGlow(ctx, x, y, i) {                        // one that shines through its canvas
  const big = (Math.floor(cb.g / 166) + i * 2) % 5 < 3 ? 3 : 2; x = Math.round(x); y = Math.round(y);
  for (let j = -3; j <= 3; j++) for (let k = -3; k <= 3; k++) { const d = Math.abs(j) + Math.abs(k); if (d > big || d > 1 && (j + k) % 2) continue; ctx.fillStyle = d === 0 ? '#fff8d6' : d === 1 ? '#ffe084' : '#c87a5e'; ctx.fillRect(x + k, y + j, 1, 1); }
}
function lcShout(x, y) {                               // MINE!
  const g0 = cb.g; x = Math.round(bdHeld(x, CB.L + 40, CB.R - 40)); y = Math.round(Math.max(30, y));
  bdAdd({ over: true, until: g0 + 720, draw: ctx => { const ms = cb.g - g0; if (ms < 560 || Math.floor(ms / 33) % 2 === 0) blit(ctx, LC_PIC.mine, (ms < 34 ? 0 : ms < 117 ? 1 : 2 + Math.floor(ms / 66) % 2) * 76, 0, 76, 34, x - 38, y - 17); } });
}
function lcDust(x, y) { const g0 = cb.g, I = PROJ.impacts['step-dust']; bdAdd({ y: y - 0.5, until: g0 + I.frames * 1000 / I.fps, draw: ctx => bdTint(ctx, Math.round(x) - 40, Math.round(y) - 40, 80, 80, '#c4c2ee', p => impactFrame(p, 'step-dust', Math.floor((cb.g - g0) * I.fps / 1000), Math.round(x), Math.round(y))) }); }
function lcWisps(x, y, n = 6) {                        // fog that something came out of, or has turned to
  const g0 = cb.g, r = (a, b) => a + Math.random() * (b - a), bits = Array.from({ length: n }, (_, i) => { const a = 6.283 * i / n + r(0, 0.7), d = r(0.3, 1); return [x + Math.cos(a) * 15 * d, y + Math.sin(a) * 9 * d, Math.cos(a) * 14, r(-20, -6), r(4, 7.5), r(0, 0.25)]; });
  bdAdd({ sortY: () => y + 20, until: g0 + 620, draw: ctx => { for (const [bx, by, dx, dy, big, late] of bits) {
    const k = ((cb.g - g0) / 620 - late) / 0.75; if (k <= 0 || k >= 1) continue; const q = big * (k < 0.2 ? k * 5 : 1 - 0.94 * (k - 0.2)), X = Math.round(bx + dx * k), Y = Math.round(by + dy * k);
    for (let j = -Math.floor(q * 0.7); j <= q * 0.7; j++) { if (k > 0.55 && (j + Y) % 2 || k > 0.8 && (j + Y) % 4) continue; const w = Math.round(Math.sqrt(Math.max(0, q * q - j * j * 2.04))); ctx.fillStyle = j < q * 0.1 ? LC_PALE : LC_MIST; ctx.fillRect(X - w, Y + j, 2 * w + 1, 1); }
  } } });
}
function lcCrash(x, y, kind) {                         // what comes off a piece as it breaks: one layer lies on the floor, the other flies over everyone
  const g0 = cb.g, layer = (ctx, i) => { const ms = cb.g - g0; if (ms < 2100 || Math.floor(ms / 66) % 2 === 0) blit(ctx, LC_PIC.crash, Math.min(5, Math.floor(ms / LC_STEP)) * 76, (kind * 2 + i) * 72, 76, 72, Math.round(x) - 38, Math.round(y) - 50); };
  bdAdd({ y, until: g0 + 2600, floor: ctx => layer(ctx, 0), draw: ctx => layer(ctx, 1) });
}
function lcEnd(e) {                                    // beaten: all that it took goes back to Lio, and the fog burns away from where it fell
  const K = cb.trek; if (!K) return; const B = BOSSES[e.boss]; lcLetGo(e); e.outside = false; for (const o of cb.objs) if (o.cargo && o.until > cb.g) o.goes();
  K.loot.forEach((v, i) => lcLight(e.x, e.y - 30, e.x + Math.cos(i * 1.3 - 2.4) * 34, e.y + Math.sin(i * 1.3 - 2.4) * 22, v, true)); K.loot = [];
  cbAt(e.diedAt + 150 + CB_CRASH * B.anims.death[2], () => {          // the gust of its fall throws him back
    const h = cb.hero, dx = h.x - e.x, dy = h.y - e.y, far = Math.hypot(dx / 76, dy / 40), [ux, uy] = Math.hypot(dx, dy) > 2 ? bdUnit(dx, dy) : [0, 1], d = (1 - far) / Math.hypot(ux / 76, uy / 40); lcDust(e.x - 30, e.y + 4); lcDust(e.x + 30, e.y + 4);
    if (far < 1) cbSlide(...lcInside(h.x + ux * d, h.y + uy * d), 220);
  });
  cbAt(e.diedAt + 150 + B.anims.death[1] * B.anims.death[2] + CB_LIES, () => { K.dawn = [e.x, e.y]; K.ended = cb.g; });
}
function lcClear(e) {                                  // three of them and the wagon: they need room, on the floor, beside the columns and off Lio's toes
  const tx = cb.hero.x - e.x, ty = cb.hero.y - e.y; let best = [0, 0], least = 1e9;
  for (let x = -66; x <= 66; x += 3) for (let y = -45; y <= 45; y += 3) {
    const X = e.x + x, Y = e.y + y, d = Math.hypot(x, y); if (d >= least || X < CB.L + 62 || X > CB.R - 62 || Y < 86 || Y > 282 || Math.abs(tx - x) < 62 && ty - y > -22 && ty - y < 20) continue;
    if (lcBoxes().some(([px, py, pw, ph]) => X + 58 > px && X - 58 < px + pw && Y + 12 > py - ph && Y - 14 < py)) continue; least = d; best = [x, y];
  }
  return best;
}

// ---- the fog (fog.gdshader), pixel by pixel, in hard steps with a checker between them: one of it lies on the floor, one hangs in over everyone
const lcHue = (r, g, b, a = 1) => (Math.round(a * 255) << 24 | Math.round(b * 255) << 16 | Math.round(g * 255) << 8 | Math.round(r * 255)) >>> 0;
const LC_FOG = { pale: [0.659, 0.671, 0.863], mist: [0.51, 0.51, 0.725], haze: [0.373, 0.361, 0.565], dusk: [0.243, 0.224, 0.4], night: [0.145, 0.125, 0.243], dark: [0.07, 0.06, 0.09], dim: [0.137, 0.106, 0.278], white: [1, 0.957, 0.788], gold: [1, 0.804, 0.482], ember: [0.804, 0.518, 0.471] };
const LC_WARM = [LC_FOG.white, LC_FOG.gold, LC_FOG.ember], LC_DICE = (() => { let s = 7; return Float32Array.from({ length: 4096 }, () => { s = Math.imul(s ^ s >>> 15, 1 | s) + 0x6d2b79f5 | 0; let t = Math.imul(s ^ s >>> 7, 61 | s); return ((t ^ t >>> 14) >>> 0) / 4294967296; }); })();
let lcSheet = null;
function lcCloud(out, wide, high, ox, oy, k) {         // soft noise, so wide and so high, added to what is there
  for (let y = 0, i = 0; y < CB.H; y++) {
    const v = y / high + oy, j = Math.floor(v), g = v - j, s = g * g * (3 - 2 * g), up = (j & 63) << 6, down = (j + 1 & 63) << 6; let was = -1e9, a = 0, b = 0;
    for (let x = 0; x < STAGE.W; x++, i++) { const u = x / wide + ox, n = Math.floor(u); if (n !== was) { was = n; const l = n & 63, r = n + 1 & 63; a = LC_DICE[up | l] + (LC_DICE[down | l] - LC_DICE[up | l]) * s; b = LC_DICE[up | r] + (LC_DICE[down | r] - LC_DICE[up | r]) * s; } const f = u - n; out[i] += k * (a + (b - a) * f * f * (3 - 2 * f)); }
  }
}
function lcFogs(K) {                                   // both sheets of it: what drifts, twelve times a second; the opening round Lio, the lamps and the day that comes, every other tick
  lcSheet ??= (() => { const n = STAGE.W * CB.H, one = () => { const c = Object.assign(document.createElement('canvas'), { width: STAGE.W, height: CB.H }), p = c.getContext('2d'), d = p.createImageData(STAGE.W, CB.H); return { c, p, d, px: new Uint32Array(d.data.buffer), was: new Uint32Array(n) }; }; return { low: one(), high: one(), drift: new Float32Array(n), bank: new Float32Array(n), tick: -1, at: -1, of: null }; })();
  const S = lcSheet, tick = Math.floor(cb.g / LC_STEP), now = Math.floor(cb.g / 30), W_ = STAGE.W, H_ = CB.H, X0 = STAGE.X, F = LC_FOG; if (S.at === now && S.of === K) return S; S.at = now;
  if (S.tick !== tick || S.of !== K) {
    S.tick = tick; S.of = K; const t = tick * 0.083, reach = Math.max(0, K.reach), short = Math.min(0, K.reach), dim = Math.floor(bdHeld(K.low * 1.7, 0, 1) * 6) / 6 * 0.46, mix = F.dim.map((v, i) => v + (F.haze[i] - v) * 0.6), low = S.low.was, high = S.high.was;
    S.drift.fill(0); S.bank.fill(0); lcCloud(S.drift, 38, 19, -t * 0.2 + 640, 0, 0.6); lcCloud(S.drift, 17, 9, t * 0.31, 40, 0.4); lcCloud(S.bank, 74, 47, -t * 0.05 + 640, 5, 0.66); lcCloud(S.bank, 27, 18, t * 0.09, 90, 0.34);
    const lie = [F.dim, mix, F.haze, F.mist].map(c => lcHue(...c, dim)), stand = [F.pale, F.mist, F.haze, F.dusk, F.night, F.dark].map(c => [0.32, 0.58, 0.84, 1].map(a => lcHue(...c, a)));
    const { drift: drifts, bank: banks } = S, left = CB.L - X0, right = CB.R - 1 - X0, thick = K.low * 0.42 - 0.7;          // (all of it out here: this runs for every pixel)
    for (let y = 0, i = 0; y < H_; y++) for (let x = 0, up = Math.min(y - 22, H_ - 1 - y); x < W_; x++, i++) {
      const even = (x + y) & 1, drift = drifts[i], side = Math.min(x - left, right - x), inside = side < up ? side : up, d = drift * 0.9 + thick + (inside < 58 ? 0.22 * Math.min(1, 1 - inside / 58) : 0) + even * 0.022, deep = reach * (1.7 * drift - 0.1) + short - inside + even * 1.6;
      low[i] = d < 0 ? lie[0] : d < 0.1 ? lie[1] : d < 0.21 ? lie[2] : lie[3]; if (deep <= 0) { high[i] = 0; continue; }
      const back = Math.max(0, -side) + 74 * (0.52 - banks[i]) + even * 1.6; high[i] = stand[back < 7 ? 0 : back < 24 ? 1 : back < 46 ? 2 : back < 74 ? 3 : back < 108 ? 4 : 5][deep < 5 ? 0 : deep < 11 ? 1 : deep < 18 ? 2 : 3];
    }
  }
  const low = S.low.px, high = S.high.px, hx = cb.hero.x - X0, hy = cb.hero.y - 12, t9 = 0.05 * Math.sin(tick * 0.747); low.set(S.low.was); high.set(S.high.was);
  for (let y = Math.max(0, Math.ceil(hy - 34)); y <= Math.min(H_ - 1, hy + 34); y++) for (let x = Math.max(0, Math.ceil(hx - 30)); x <= Math.min(W_ - 1, hx + 30); x++) {
    const i = y * W_ + x; if (!high[i]) continue; const near = Math.sqrt((x - hx) ** 2 + ((y - hy) / 1.15) ** 2) + ((x + y) & 1) * 2; if (near < 21) high[i] = 0; else if (near < 30 && high[i] >>> 24 > 87) high[i] = (high[i] & 0xffffff | 87 << 24) >>> 0;
  }
  K.lamps.forEach(([at, ly, r], n) => { const lx = at - X0; for (const [px, lean, up] of [[low, 0.62, false], [high, 0.9, true]]) for (let y = Math.max(0, Math.floor(ly - r * lean)); y <= Math.min(H_ - 1, ly + r * lean); y++) for (let x = Math.max(0, Math.floor(lx - r)); x <= Math.min(W_ - 1, lx + r); x++) {
    const i = y * W_ + x, far = Math.sqrt((x - lx) ** 2 + ((y - ly) / lean) ** 2) / Math.max(1, r) + ((x + y) & 1) * 0.05 + t9; if (far >= 1) continue; const warm = LC_WARM[far < 0.34 ? 0 : far < 0.66 ? 1 : 2], a = (px[i] >>> 24) / 255;
    if (!up) { if (n >= K.eyes) px[i] = lcHue(...warm, far < 0.66 ? 0.36 : 0.2); } else if (n < K.eyes) px[i] = lcHue(...warm, Math.max(a, far < 0.66 ? 1 : 0.62)); else if (a > 0 && far < 0.6) px[i] = lcHue(...(far < 0.3 ? F.gold : F.ember), a);
  } });
  if (K.ended !== null) {                              // a ring of fire, wider and wider, and within it there is day
    const goes = Math.max(0.1, (cb.g - K.ended) * LC_BURNS), hot = LC_WARM.map(c => lcHue(...c, 0)), X = K.dawn[0] - X0, burns = (v, q) => v && (v & 0xff000000 | q) >>> 0;
    for (let y = 0; y < H_; y++) {
      const v = (y - K.dawn[1]) / 0.8, out = goes + 24, inn = goes - 9, row = y * W_; if (Math.abs(v) >= out) continue;
      const far = Math.sqrt(out * out - v * v), gone = inn > Math.abs(v) ? Math.sqrt(inn * inn - v * v) : -1, a = Math.max(0, Math.ceil(X - gone)), b = Math.min(W_ - 1, Math.floor(X + gone)); if (gone >= 0) { low.fill(0, row + a, row + b + 1); high.fill(0, row + a, row + b + 1); }
      for (let x = Math.max(0, Math.ceil(X - far)); x <= Math.min(W_ - 1, X + far); x++) {
        if (gone >= 0 && x >= a && x <= b) { x = b; continue; } const i = row + x, day = goes - Math.sqrt((x - X) ** 2 + v * v) - 9 * S.drift[i] + ((x + y) & 1) * 2; if (day > 0) low[i] = high[i] = 0; else if (day > -22) { const q = hot[day > -7 ? 0 : day > -15 ? 1 : 2]; low[i] = burns(low[i], q); high[i] = burns(high[i], q); }
      }
    }
  }
  for (const q of [S.low, S.high]) q.p.putImageData(q.d, 0, 0); return S;
}
const LC_BURNS = 0.34;                                  // px each ms: from where the wagon falls, outward
const lcGone = K => K.ended !== null && (cb.g - K.ended) * LC_BURNS > 640;
function lcFloor(ctx) {                                // over the floor, under everyone: the fog that lies there, its ruts, what is red, and the shadows of its arms
  const K = cb.trek; if (!K) return; const e = lcHim(), a = e?.act; K.lamps = []; K.eyes = 0;
  if (e && !e.dead) {
    if (a?.kind === 'trek' && a.st === 'lurks') { const k = Math.min(1, (cb.g - a.g0) / lcLong(e, 'lurks')), edge = K.side < 0 ? CB.L : CB.R; for (const x of [7, 22]) K.lamps.push([edge - K.side * (x - 12 * (1 - k)), e.y - 24, 3 + 10 * Math.min(1, k * 1.6) + 1.2 * Math.sin(cb.g / 60 + x)]); K.eyes = 2; }         // two eyes in it
    else if (e.x > CB.L - 40 && e.x < CB.R + 40) K.lamps.push([...lcPut(e, 23, 0, 15), 27]);
  }
  if (!lcGone(K)) ctx.drawImage(lcFogs(K).low.c, STAGE.X, 0);
  ctx.save(); ctx.globalCompositeOperation = 'multiply'; for (const [x, y, g] of K.ruts) { const age = cb.g - g; if (age < 1800 || (x + y) % 2 === 0) { ctx.fillStyle = age < 1200 ? '#c8c0d8' : '#ddd8e8'; ctx.fillRect(x, y, 2, 1); } } ctx.restore(); for (const o of cb.objs) if (o.floor && o.until > cb.g) o.floor(ctx);
  lcDrawLane(ctx, K.road); for (const o of K.arms) if (o.until > cb.g) lcDrawLane(ctx, o.lane); lcDrawDisc(ctx, K.ring); for (const o of cb.objs) if (o.cargo) lcDrawDisc(ctx, o.ring);
  ctx.save(); ctx.globalCompositeOperation = 'multiply'; for (const o of K.arms) if (o.until > cb.g) o.shade(ctx); ctx.restore();
}
function lcOver(ctx) { const K = cb.trek; if (K && !lcGone(K)) ctx.drawImage(lcFogs(K).high.c, STAGE.X, 0); }                  // over everyone
function lcDim(ctx, x, y, paint) {                     // the columns have the colours of the evening in it
  const K = cb.trek; if (!K || K.low < 0.3 || K.ended !== null && Math.hypot(x - K.dawn[0], (y - K.dawn[1]) / 0.8) < (cb.g - K.ended) * LC_BURNS) paint(ctx); else bdTint(ctx, Math.round(x) - 60, Math.round(y) - 90, 120, 130, '#9a9ed2', paint);
}

// ---- the demo's Lio: off its lanes, out of the rings, after his lights; and he bats its cargo back into it
function lcBot(h) {
  const K = cb.trek, e = K && lcHim(); if (!e || e.dead) return false;
  const a = e.act?.kind === 'trek' ? e.act : null, to = (x, y, away) => { const [ux, uy] = bdUnit(x - h.x, y - h.y), s = away ? -1 : 1; cb.move = [ux * s, uy * s]; return true; }, all = a ? lcLong(e, a.st) - (cb.g - a.g0) : 0;
  const off = L => { let best = null, d = 1e9; for (let i = 0; i < L.fine.length; i += 2) { const q = L.fine[i], r = lcFar(...q, h.x, h.y); if (r < d) { d = r; best = i; } } const [ux, uy] = lcAlong(L, best * 2), s = (h.x - L.fine[best][0]) * -uy + (h.y - L.fine[best][1]) * ux >= 0 ? 1 : -1, ok = q => !blocked(h.x - uy * q * 16, h.y + ux * q * 16, 5); const v = ok(s) ? s : -s; cb.move = [-uy * v, ux * v]; return true; };
  const comes = [];                                    // [ms until it is here, is he in it, the way out of it]
  for (const o of K.arms) if (o.grabs && o.does !== 'home' && lcOff(o.lane, h.x, h.y) < 17) comes.push([o.does === 'waits' ? o.waits - o.ms + o.lane.total / 0.52 * 0.8 : Math.max(0, (Math.hypot(h.x - lcAt(o.lane, o.far)[0], h.y - lcAt(o.lane, o.far)[1]) - 14) / 0.52), () => off(o.lane)]);
  for (const o of cb.objs) if (o.cargo && o.does === 'comes' && lcFar(o.ring.x, o.ring.y, h.x, h.y) < 19) comes.push([o.left(), () => to(o.ring.x + (h.x === o.ring.x ? 1 : 0), o.ring.y, true)]);
  if (a && ['digs', 'lurks', 'across', 'drives'].includes(a.st) && lcOff(K.road, h.x, h.y) < 21) { const ahead = a.on === undefined ? 1e9 : (Math.hypot(h.x - e.x, h.y - e.y) - 40) / LC_RUN; comes.push([['digs', 'lurks'].includes(a.st) ? all + 500 : Math.max(0, ahead), () => off(K.road)]); }
  if (K.ring && a?.st === 'closes' && lcFar(K.ring.x, K.ring.y, h.x, h.y) < LC_GRAB + 4) { const gap = [0, 45, 90, 135, 180, 225, 270, 315].map(d => { const [ux, uy] = uv(d), x = K.ring.x + ux * 44, y = K.ring.y + uy * 30; return [x, y, Math.min(...[e, ...K.carts.filter(o => o.rides())].map(o => Math.hypot(o.x - x, o.y - y))) - Math.hypot(h.x - x, h.y - y) * 0.5]; }).sort((p, q) => q[2] - p[2])[0]; comes.push([all, () => to(gap[0], gap[1])]); }
  comes.sort((p, q) => p[0] - q[0]);
  if (comes.length) { if (comes[0][0] < 110 && cb.steps > 0 && cb.g - cb.lastStep > 400) { cb.move = [0, 0]; cbStep(); return true; } return comes[0][1](); }
  if (a && a.mid && ['rears', 'calls', 'circles'].includes(a.st)) { if (Math.hypot(h.x - a.mid.x, h.y - a.mid.y) > 6) return to(a.mid.x, a.mid.y); cb.move = [0, 0]; return true; }
  const tap = o => { cb.move = [0, 0]; h.aim = angTo(h, o); h.face = dirOf8(h.aim); if (cb.g >= cb.botNext) { cb.botNext = cb.g + 230; cbTap(); } return true; };
  const lit = cb.objs.filter(o => o.light && o.lies() && apart(o, h) < 110).sort((p, q) => apart(p, h) - apart(q, h))[0]; if (lit) return to(lit.x, lit.y);
  if (e.outside) { if (!inArena(h.x, h.y, 40)) return to(120, 170); cb.move = [0, 0]; return true; }
  const o = !a && lcCargo().filter(q => apart(q, h) < 70).sort((p, q) => apart(p, h) - apart(q, h))[0]; if (!o || !cbMelee()) return false;
  const [ux, uy] = bdUnit(o.x - e.x, o.y - e.y), x = o.x + ux * 13, y = o.y + uy * 13; if (blocked(x, y, 4)) return false;
  return Math.hypot(h.x - x, h.y - y) > 6 ? to(x, y) : tap(o);
}
