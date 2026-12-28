// Keeper of the Light preview page: the Mirror Knight's moves. All that he does, he does with mirrors. The same moves as in the game,
// with its times and measures (game/scripts/actors/mirror_knight.gd, mirrors.gd; pictures: art/src/handdrawn/mirrorknight/glass.py).
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const GL_SHAPES = ['twin', 'under', 'hall', 'ray', 'shield', 'echo'];
const GL_PIC = Object.fromEntries(['pool', 'cracks', 'mirror', 'shards', 'blow'].map(k => [k, `enemies/mirror-knight-${k}.png`]));
// his states: ms in the first and the second half of the fight, the action, and which of its drawings are up over that time (null: it loops)
const GL_OWN = {
  draw: [650, 480, 'slash_windup', [0, 1, 2, 3]], cut: [332, 332, 'slash', [0, 1, 2, 3]], through: [249, 249, 'slash', [4, 5, 5]],
  salute: [500, 340, 'blink_windup', [0, 1, 2, 3]], sink: [249, 249, 'blink_windup', [3]], under: [1350, 1050, 'run', null],
  lock: [420, 340, 'slash_windup', [0, 1, 2, 3]], burst: [415, 415, 'blink', [1, 1, 2, 2, 3]], stuck: [580, 249, 'blink', [4]], rise: [83, 83, 'blink', [5]],
  call: [420, 340, 'reflect_windup', [0, 1, 2, 3]], toll: [498, 498, 'reflect', [0, 1, 2, 3, 4, 5]], enter: [249, 249, 'blink_windup', [1, 2, 3]],
  inside: [1e9, 1e9, 'idle', null], lunge: [440, 440, 'lunge', [0, 1, 2, 3, 3]], halt: [332, 249, 'lunge', [4, 5, 5]],
  thrown: [1660, 1494, 'death', [1, 2, 3, ...Array(15).fill(4), 3, 2]], lift: [249, 166, 'guard', [0, 1]], gather: [980, 760, 'guard', null],
  ray: [415, 415, 'reflect', [3, 3, 4, 4, 5]], guard: [2000, 1800, 'guard', null], point: [660, 660, 'lunge_windup', [0, 1, 2, 3, 3, 3]] };
const GL_HITS = 249, GL_DEEP = 76, GL_BESIDE = 32, GL_SPOT = 22, GL_LAG = 1000, GL_FLAT = 0.62, GL_LUNGE = 17, GL_RAY = 16;                    // ...; half as wide as the way of a lunge, and as the light: as broad as the mirrors
const GL_PLACES = [[305, 104], [-82, 172], [322, 248], [-46, 264], [120, 74], [151, 270]];      // where mirrors rise; the first four, by turns right and left, are the light's
const GL_FAR = 420;                                    // px: from the middle of the floor to its furthest corner, and more
const GL_AIMS = [600, 500], GL_AFTER = [430, 330];     // in the hall: a line is on the ground for so long, and the next one comes so long after it
const GL_DIRS = ['right', 'down-right', 'down', 'down-left', 'left', 'up-left', 'up', 'up-right'];
const glDir = deg => ((Math.round(deg / 45) % 8) + 8) % 8;
const glFlip = d => (12 - d) % 8;                      // the view that, turned about left to right, faces that way
const glOf = () => cb.glass ??= { born: cb.g, cracked: null, healed: null, rings: [], last: new Map(), panes: [], aims: [], turns: [], twin: null, echo: null, ray: null };
const glLong = (e, st) => GL_OWN[st][e.phase > 1 ? 1 : 0];
const glRing = (x, y, big = 11) => glOf().rings.push({ x: Math.round(x), y: Math.round(y), g0: cb.g, big });

// ---- his moves
function glStart(e, A) {
  const G = glOf(), a = e.act = { kind: 'glass', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true, lead: 0, done: true };
  glLetGo(e);
  a.more = A.shape === 'twin' ? (e.phase > 1 ? 3 : 2) : e.phase > 1 ? 2 : 1;
  if (A.shape === 'twin') { glAim(e, a); glEnter(e, a, 'draw'); glTell(a, glLong(e, 'draw') + GL_HITS); }
  else if (A.shape === 'shield') {
    glEnter(e, a, 'guard'); e.guardUntil = cb.g + glLong(e, 'guard'); e.guardBack = false;
    const d = glDir(e.aim), [ux, uy] = uv(d * 45), x = e.x - ux * 24, y = e.y - uy * 17;
    if (e.phase > 1 && !gbShut(e, x, y)) G.twin = glDouble(e, x, y, (d + 4) % 8);          // back to back
    cbLog(`${BOSSES[e.boss].name}: ${A.name} · hit it from behind`);
  } else { if (A.shape === 'echo' && G.cracked === null) { G.cracked = cb.g; cb.shake = { from: cb.real, ms: 300, amp: 4 }; } glEnter(e, a, A.shape === 'under' ? 'salute' : A.shape === 'echo' ? 'point' : 'call'); }
}
function glEnter(e, a, st) { a.lead += cb.g - a.g0; a.st = st; a.g0 = cb.g; e.since = cb.g; }
function glTell(a, ms) { a.lead = 0; a.tells = ms; }
function glStep(e) {                                   // one step of a move; at its end he rests (gbStep)
  const G = glOf(), a = e.act, A = a.A, h = cb.hero, ms = cb.g - a.g0, all = glLong(e, a.st), k = Math.min(1, ms / all), over = ms >= all;
  const rests = () => { glLetGo(e); glGoes(e, false); a.end = cb.g; };
  if (a.st === 'draw') { if (over) { a.more--; glEnter(e, a, 'cut'); } }
  else if (a.st === 'cut') {
    const s = Math.min(1, ms / 166); e.x = a.fx + (a.tx - a.fx) * s; e.y = a.ty * s + a.fy * (1 - s);
    if (!a.done && ms >= GL_HITS) {
      a.done = true;
      if (!glHits(e, glFan(e.x, e.y, a.dir), A.name, A.dmg) && G.twin) glHits(G.twin, glFan(G.twin.x, G.twin.y, G.twin.face), A.name, A.dmg);
    }
    if (over) { if (a.more) { glAim(e, a); glTell(a, glLong(e, 'through') + GL_HITS); } glEnter(e, a, 'through'); }
  } else if (a.st === 'through') {
    if (G.twin && a.more) { const s = 1 - (1 - Math.min(1, ms / 200)) ** 2; G.twin.x = Math.round(G.twin.fx + (G.twin.tx - G.twin.fx) * s); G.twin.y = Math.round(G.twin.fy + (G.twin.ty - G.twin.fy) * s); }
    if (over && a.more) { a.more--; a.back = !a.back; glEnter(e, a, 'cut'); } else if (over) rests();
  } else if (a.st === 'salute') { e.aim = angTo(e, h); if (over) glSinks(e, a); }
  else if (a.st === 'sink') {
    e.gbDown = Math.max(1, GL_DEEP * k * k);
    if (over) { glGoes(e, true); Object.assign(a, { fx: e.x, fy: e.y, done: false }); glEnter(e, a, 'under'); glTell(a, glLong(e, 'under') + glLong(e, 'lock') + 60); }
  } else if (a.st === 'under') {                       // over to Lio, under the floor; there he is where Lio's reflection was
    const s = Math.min(1, ms / 380), u = s * s * (3 - 2 * s); e.x = a.fx + (h.x - a.fx) * u; e.y = a.fy + (h.y - a.fy) * u; e.aim = s < 1 ? angTo({ x: a.fx, y: a.fy }, h) : h.aim; a.with = s >= 1; a.still = s >= 1 && !h.moving;
    a.rx = h.x; a.ry = h.y;
    if (over) { let x = h.x, y = h.y; for (let i = 0; i < 40 && gbShut(e, x, y); i++) { const m = gbMid(); x += (m.x - x) * 0.05; y += (m.y - y) * 0.05; } Object.assign(a, { tx: x, ty: y }); e.aim = h.moving ? h.aim : 90; glEnter(e, a, 'lock'); }
  } else if (a.st === 'lock') {
    if (over) { e.x = a.tx; e.y = a.ty; glGoes(e, false); glShatter(a.rx, a.ry, 26, 15, 10); glRing(a.rx, a.ry, 44); cb.shake = { from: cb.real, ms: 260, amp: 4 }; e.view = undefined; glEnter(e, a, 'burst'); }
  } else if (a.st === 'burst') {                       // up through the floor, over his own height, and down on his point
    if (!a.done && ms >= 60) { a.done = true; glHits(e, (x, y) => Math.hypot(x - a.rx, (y - a.ry) / GL_FLAT) <= GL_SPOT, A.name, A.dmg); }
    const u = Math.max(0, Math.min(1, (ms - 83) / 332)), up = ms < 83 ? -(GL_DEEP * 0.8) + (GL_DEEP * 0.8 + 10) * ms / 83 : 10 * (1 - u) + 26 * Math.sin(Math.PI * u);
    e.gbLift = Math.max(0, up); e.gbDown = Math.max(0, -up);
    if (over) { e.gbLift = e.gbDown = 0; gbDust(e, e.aim, 1); cb.shake = { from: cb.real, ms: 120, amp: 2 }; if (--a.more > 0) glSinks(e, a); else glEnter(e, a, 'stuck'); }
  } else if (a.st === 'stuck') { if (over) glEnter(e, a, 'rise'); }
  else if (a.st === 'call') { if (over) { a.done = false; glEnter(e, a, 'toll'); } }
  else if (a.st === 'toll') {
    if (!a.done && ms >= GL_HITS) { a.done = true; cb.shake = { from: cb.real, ms: 200, amp: 3 }; glRing(e.x, e.y, 60); glMirrors(e, A.shape === 'hall'); }
    if (over) glEnter(e, a, A.shape === 'hall' ? 'enter' : 'lift');
  } else if (a.st === 'enter') {
    if (over) {                                        // he is in all of them. In which one he is himself, its gold says
      cbImpact('flare-hit', e.x, e.y - 26); glGoes(e, true); G.turns = [...G.panes].sort(() => Math.random() - 0.5);
      for (const o of G.turns) o.holds = true;
      const his = G.turns.at(-1); if (his) { his.gold = cb.g; cbImpact('flare-hit', his.x, his.y - 56); e.x = his.x; e.y = his.y + 6; }
      a.next = cb.g + 280; glEnter(e, a, 'inside');
    }
  } else if (a.st === 'inside') glHall(e, a);
  else if (a.st === 'lunge') {
    glRides(e, a.run, e, A); if (over) { gbDust(e, e.aim, 1); a.run = null; glEnter(e, a, 'halt'); }
  } else if (a.st === 'lift') { if (over) { a.way = glPath(e, a); glEnter(e, a, 'gather'); } }
  else if (a.st === 'gather') {
    if (k < 0.45 || a.way.length - 2 !== G.panes.filter(glUp).length && k < 0.8) { a.way = glPath(e, a); e.aim = Math.atan2(a.way[1][1] - a.way[0][1], a.way[1][0] - a.way[0][0]) * 180 / Math.PI; }       // it follows him, then it stands
    if (over) { a.done = false; cb.shake = { from: cb.real, ms: 220, amp: 3 }; for (const o of G.panes) cbImpact('flare-hit', o.x, o.y - 20); glEnter(e, a, 'ray'); }
  } else if (a.st === 'ray') {
    if (!a.done && ms < 332 && glOnWay(a.way, h.x, h.y)) { const [p, q] = a.way.slice(-2); a.done = glHits(e, (x, y) => glOnWay(a.way, x, y), A.name, A.dmg, { x: p[0], y: p[1], ang: Math.atan2(q[1] - p[1], q[0] - p[0]) * 180 / Math.PI }); }
    if (over && --a.more > 0 && G.panes.length) { a.way = glPath(e, a); glEnter(e, a, 'gather'); } else if (over) rests();
  } else if (a.st === 'point') {
    e.aim = angTo(e, h); if (over) { G.echo ??= glEcho(e, A); rests(); }
  } else if (over) rests();                            // rise, halt, thrown, guard
  if (G.twin) { const [, , act, seen] = GL_OWN[a.st]; if (seen || act === 'guard') { [G.twin.act, G.twin.f] = glPose(e, a); } }
}
const glFan = (x0, y0, d) => (x, y) => { const r = Math.hypot(x - x0, y - y0 + 6); return r <= 10 || r <= 54 && Math.abs(angDiff(Math.atan2(y - y0 + 6, x - x0) * 180 / Math.PI, d * 45)) <= 62; };
function glHits(by, inside, what, dmg, line) {         // as cbBossStrikes; by: who strikes (he, or his reflection); line: it came along that
  const h = cb.hero, was = h.hurtAt; if (!cbStrikeHero(by, inside, what, dmg)) return false;
  if (h.hurtAt === cb.g && was !== cb.g) cbHeroStruck(by, line && { kind: 'charge', ...line }, dmg);
  return true;
}
function glAim(e, a) {                                 // towards him, and a step nearer, and his reflection beyond Lio (mirror_knight.gd: _aim_cut)
  const G = glOf(), h = cb.hero, ang = angTo(e, h), [ux, uy] = uv(ang); let by = Math.max(0, Math.min(14, apart(e, h) - GL_BESIDE));
  while (by > 0 && gbShut(e, e.x + ux * by, e.y + uy * by)) by = Math.max(0, by - 1);
  Object.assign(a, { dir: glDir(ang), fx: e.x, fy: e.y, tx: e.x + ux * by, ty: e.y + uy * by, done: false }); e.aim = a.dir * 45;
  const fx = h.x - a.tx, fy = (h.y - a.ty) / GL_FLAT, d = Math.hypot(fx, fy) || 1, r = Math.max(GL_BESIDE, Math.min(48, d)); let to = null;
  for (const q of G.echo ? [] : [0, 1, -1, 2, -2, 3, -3, 4, -4]) {      // (only one reflection at a time leaves the glass)
    const c = Math.cos(q * Math.PI / 9), s = Math.sin(q * Math.PI / 9), x = Math.round(h.x + (fx * c - fy * s) / d * r), y = Math.round(h.y + (fx * s + fy * c) / d * r * GL_FLAT);
    if (!gbShut(e, x, y)) { to = { x, y }; break; }
  }
  if (!to) { if (G.twin) glBreak(G.twin); a.begun = true; return; }
  if (!G.twin && a.begun) return;                      // it is broken: he goes on alone
  a.begun = true; G.twin ??= glDouble(e, to.x, to.y, 0);
  Object.assign(G.twin, { fx: G.twin.x, fy: G.twin.y, tx: to.x, ty: to.y, face: glDir(angTo(to, h)) });
}
function glSinks(e, a) { cbImpact('flare-hit', e.x, e.y - 20); glRing(e.x, e.y, 34); glEnter(e, a, 'sink'); }
function glGoes(e, off) { e.away = off; e.gbDown = e.gbLift = 0; }      // out of this world, or back into it. While he is away no blow finds him
function glLetGo(e) {                                  // all that stands there for a move goes to pieces
  const G = glOf(); if (G.twin) glBreak(G.twin); for (const o of [...G.panes]) glBreak(o); G.aims = []; G.turns = []; e.guardUntil = 0;
}
function glMirrors(e, round) {                         // the light's stand by turns right and left; the hall's round Lio, and none too near
  const G = glOf(), h = cb.hero, n = e.phase > 1 ? 4 : 3; let at = GL_PLACES.slice(0, n);
  if (round) {
    const left = GL_PLACES.filter(([x, y]) => Math.hypot(x - h.x, y - h.y) > 62), turn = ([x, y]) => Math.atan2(y - h.y, x - h.x) * 180 / Math.PI; at = [];
    while (at.length < n && left.length) { const worth = left.map(p => Math.min(180, ...at.map(q => Math.abs(angDiff(turn(p), turn(q))))) + Math.random() * 23), i = worth.indexOf(Math.max(...worth)); at.push(...left.splice(i, 1)); }
  }
  at.forEach(([x, y], i) => { G.panes.push(glPane(e, x, y, cb.g + i * 83)); glRing(x, y, 26); });
}
const glUp = o => cb.g - o.born >= 332;
// ---- Hall of Mirrors: a lunge along a red line, out of one after another; he himself comes last
function glLine(e, x, y) {
  const h = cb.hero, ang = Math.atan2(h.y - y, h.x - x) * 180 / Math.PI, [ux, uy] = uv(ang), most = Math.min(330, Math.hypot(h.x - x, h.y - y) + 34); let len = 0;
  while (len < most && !gbShut(e, x + ux * (len + 4), y + uy * (len + 4))) len += 4;
  return { x, y, ang, len, tip: Math.hypot(ux * 56, uy * 21), went: 0, g0: cb.g };
}
function glHall(e, a) {
  const G = glOf(), p = e.phase > 1 ? 1 : 0;
  while (G.turns.length && !G.panes.includes(G.turns[0])) G.turns.shift();
  if (G.turns.length && cb.g >= a.next) { const o = G.turns.shift(); o.act = 'lunge_windup'; o.actAt = cb.g; G.aims.push({ o, run: glLine(e, o.x, o.y + 5), g0: cb.g }); a.next = cb.g + GL_AFTER[p]; }
  for (const q of [...G.aims]) {
    if (!G.panes.includes(q.o)) { G.aims.splice(G.aims.indexOf(q), 1); continue; }
    if (cb.g - q.g0 < GL_AIMS[p]) continue;
    q.run.g0 = cb.g; glBreak(q.o, q.run.ang); G.aims.splice(G.aims.indexOf(q), 1);
    if (q.o.gold) { glGoes(e, false); e.x = q.run.x; e.y = q.run.y; e.aim = q.run.ang; e.view = undefined; a.run = q.run; glEnter(e, a, 'lunge'); return; }
    const o = glDouble(e, q.run.x, q.run.y, glDir(q.run.ang), false); o.act = 'lunge';
    o.update = () => { glRides(o, q.run, o, a.A); o.f = Math.floor((cb.g - q.run.g0) / 83); if (cb.g - q.run.g0 >= 480) glBreak(o, q.run.ang); };
  }
  if (!G.turns.length && !G.aims.length) { glGoes(e, false); a.end = cb.g; }
}
function glRides(o, run, e, A) {                       // off with a jerk, through in one stride, the last of it braking
  const ms = cb.g - run.g0, c = v => Math.max(0, Math.min(1, v)), at = run.len * (0.92 * c((ms - 40) / 240) + 0.08 * c((ms - 280) / 160)), [ux, uy] = uv(run.ang), h = cb.hero;
  o.x = run.x + ux * at; o.y = run.y + uy * at;
  const his = (h.x - run.x) * ux + (h.y - run.y) * uy, before = run.went; run.went = at + run.tip;
  const on = (x, y) => Math.abs((x - run.x) * -uy + (y - run.y) * ux) <= GL_LUNGE;
  if (!run.hit && his >= before - 4 && his <= run.went && on(h.x, h.y)) run.hit = glHits(e, on, A.name, A.dmg, run);
}
// ---- Mirror Ray: from his shield to the mirrors, the far one first, and from the last through where Lio is; a column stops it
function glPath(e, a) {
  const h = cb.hero, up = glOf().panes.filter(glUp).sort((m, n) => m.y - n.y); if (up.length && apart(up[0], e) < apart(up.at(-1), e)) up.reverse(); if (a.more === 1 && e.phase > 1) up.reverse();
  const way = [[e.x, e.y + 2], ...up.map(o => [o.x, o.y + 3])], [x, y] = way.at(-1), ang = Math.atan2(h.y - y, h.x - x), c = Math.cos(ang), s = Math.sin(ang); let d = 0;
  while (d < 620 && x + c * (d + 4) > CB.L + 8 && x + c * (d + 4) < CB.R - 8 && y + s * (d + 4) > 38 && y + s * (d + 4) < 298) d += 4;
  way.push([x + c * d, y + s * d]);
  for (let i = 0; i < way.length - 1; i++) {
    const [p, q] = [way[i], way[i + 1]], n = Math.floor(Math.hypot(q[0] - p[0], q[1] - p[1]) / 3);
    for (let j = 4; j < n; j++) { const at = [p[0] + (q[0] - p[0]) * j / n, p[1] + (q[1] - p[1]) * j / n]; if (inPillar(...at, 3)) return [...way.slice(0, i + 1), at]; }
  }
  return way;
}
const glOnWay = (way, x, y) => way.some((p, i) => i && segDist({ x, y: y / GL_FLAT }, { x: way[i - 1][0], y: way[i - 1][1] / GL_FLAT }, { x: p[0], y: p[1] / GL_FLAT })[0] <= GL_RAY);
function glTrace(ctx, way, upTo = 1) {                 // so much of its way
  let left = upTo * way.reduce((s, p, i) => s + (i ? Math.hypot(p[0] - way[i - 1][0], p[1] - way[i - 1][1]) : 0), 0);
  ctx.beginPath(); ctx.moveTo(way[0][0], way[0][1] / GL_FLAT);
  for (let i = 1; i < way.length && left > 0; i++) { const [x0, y0] = way[i - 1], [x1, y1] = way[i], d = Math.hypot(x1 - x0, y1 - y0), k = Math.min(1, left / (d || 1)); ctx.lineTo(x0 + (x1 - x0) * k, (y0 + (y1 - y0) * k) / GL_FLAT); left -= d; }
}
// ---- what all this is made of: in cb.objs, sorted with everyone who stands there; what can be broken has a struck()
function glAdd(e, o) { Object.assign(o, { until: Infinity, glass: true, sortY: () => o.y }); cb.objs.push(o); return o; }
function glBreak(o, ang) {
  const G = glOf(); if (o.until <= cb.g) return; o.until = cb.g; if (G.twin === o) G.twin = null; if (G.echo === o) G.echo = null; G.panes = G.panes.filter(q => q !== o);
  glShatter(o.x, o.y, o.pane ? 22 : o.lio ? 14 : 20, o.lio ? 7 : 12, o.lio ? 32 : 58, ang);
}
function glStruck(e, o) {                              // a blow on his reflection is a blow on him
  const his = o.gold && e.act?.st === 'inside', dmg = Math.round((cbMoves().combo[0].damage ?? 1) * 100) * (his ? 3 : 1), ang = angTo(cb.hero, o);
  glBreak(o, ang); e.hp -= dmg; e.flashUntil = cb.g + 66; cb.nums.push({ v: dmg, x: o.x, y: o.y - 40, g0: cb.g, el: CB_EL[cbStance()], big: his });
  cbLog(`${his ? 'The gold mirror' : 'His reflection'} breaks`.padEnd(25) + `${dmg}`);
  if (e.hp <= 0) { if (e.away) { e.x = o.x; e.y = o.y + 8; } glGoes(e, false); cbKill(e, {}); return; }
  if (his) { e.x = o.x; e.y = o.y + 8; glLetGo(e); glGoes(e, false); e.aim = angTo(e, cb.hero); e.view = undefined; cb.shake = { from: cb.real, ms: 260, amp: 4 }; glEnter(e, e.act, 'thrown'); }
}
function glDouble(e, x, y, face, rises = true) {       // he himself, all glass, the other way round
  const B = BOSSES[e.boss], c = B.cell, o = { x, y, face, act: 'slash_windup', f: 0, born: cb.g, w: c, h: c, ax: B.ax, ay: B.ay };
  o.paint = p => { p.setTransform(-1, 0, 0, 1, c, 0); glHim(p, B, o.act, glFlip(o.face), o.f); p.setTransform(1, 0, 0, 1, 0, 0); };
  o.draw = ctx => {
    const k = rises ? Math.min(1, (cb.g - o.born) / 200) : 1, down = Math.round(74 * (1 - k) ** 2), p = glPad('double', c, c); o.paint(p); glGlass(p, c, c, cb.g - o.born < 84);
    ctx.fillStyle = 'rgba(12,21,41,0.35)'; ctx.beginPath(); ctx.ellipse(Math.round(o.x), Math.round(o.y) + 1, 13 * k, 4 * k, 0, 0, Math.PI * 2); ctx.fill();
    glUpTo(ctx, p.canvas, o, down);
  };
  o.struck = () => glStruck(e, o); return glAdd(e, o);
}
const glHim = (p, B, act, view, f) => { const [row, n, , sheet] = B.anims[act]; blit(p, sheet || B.sheet, Math.min(f, n - 1) * B.cell, (row + view) * B.cell, B.cell, B.cell, 0, 0); };
function glFallen(p, e, B) {                           // his end, as cbDrawFall has it: then there is nobody left
  const [, n0, ms0] = B.anims.death, [, n1, ms1] = B.anims.dissolve, k = Math.max(0, cb.g - e.diedAt), i = Math.floor((k - n0 * ms0 - CB_LIES) / ms1);
  if (i < n1) glHim(p, B, i < 0 ? 'death' : 'dissolve', Math.max(0, e.view ?? 2), i < 0 ? Math.floor(k / ms0) : i);
}
const glUpTo = (ctx, cv, o, down) => { const n = down > 0 ? Math.max(1, o.ay + 1 - down) : o.h; ctx.drawImage(cv, 0, 0, o.w, n, Math.round(o.x) - o.ax, Math.round(o.y) - o.ay + down, o.w, n); };       // so far up out of the water
function glPane(e, x, y, born) {                       // a mirror: Lio is in it, or he, who looks out of it
  const B = BOSSES[e.boss], o = { pane: true, x, y, born, act: 'idle', actAt: born, w: 40, h: 72, ax: 20, ay: 70 }, cell = (p, i) => blit(p, GL_PIC.mirror, i * 40, 0, 40, 72, 0, 0);
  o.paint = p => {
    const h = cb.hero, dx = h.x - o.x, dy = h.y - o.y; cell(p, 2); p.globalCompositeOperation = 'source-atop';
    if (o.holds) { const d = glDir(angTo(o, h)), [, n, ms] = B.anims[o.act], f = Math.floor((cb.g - o.actAt) / ms); p.setTransform(-1, 0, 0, 1, o.ax - B.ax + B.cell, o.ay - B.ay + 13); glHim(p, B, o.act, glFlip(d > 4 ? 8 - d : d), o.act === 'idle' ? Math.max(0, f) % n : Math.max(0, f)); }
    else if (dy > 0 && !h.hidden) { p.setTransform(-1, 0, 0, 1, o.ax - AX + W + Math.round(dx * 0.4), o.ay - AY - 7 - Math.round(Math.min(dy, 110) * 0.16)); glLio(p, true); }
    p.setTransform(1, 0, 0, 1, 0, 0); p.globalAlpha = 0.26; p.fillStyle = '#282852'; p.fillRect(0, 0, 40, 72); p.globalAlpha = 1; cell(p, 3); p.globalCompositeOperation = 'source-over'; cell(p, o.gold && (cb.g - o.gold > 420 || (cb.g - o.gold) % 166 < 83) ? 1 : 0);       // (it flickers up, then it stays gold)
  };
  o.draw = ctx => { const k = Math.max(0, Math.min(1, (cb.g - born) / 332)); if (!k) return; const p = glPad('pane', 40, 72); o.paint(p); glUpTo(ctx, p.canvas, o, Math.round(76 * (1 - k) ** 2)); };
  o.struck = () => { if (glUp(o)) glStruck(e, o); }; return glAdd(e, o);
}
function glLio(p, turned) {                            // Lio, as he is; turned: seen from the other side, as a mirror has him
  if (cb.titan) { cb.titan.paints(p, AX, AY, turned); return; }
  const [action, f, dir] = cbHeroPose(), d = Math.max(0, GL_DIRS.indexOf(dir));
  drawHero(p, cbWeapon(), action, turned ? GL_DIRS[(d + 4) % 8] : dir, f, AX, AY, { aura: false, power: false, noShadow: true });
}
function glEcho(e, A) {                                // Lio, all glass: it goes where he went and strikes where he struck, a second later. Who is there then is hit
  const h = cb.hero, o = { lio: true, x: h.x, y: h.y, born: cb.g, path: [], blows: [], w: W, h: H, ax: AX, ay: AY };
  const now = () => o.path.push({ g: cb.g, x: h.x, y: h.y, pose: cbHeroPose(), hurt: cb.g - h.hurtAt < 300 }); now(); let at = o.path[0];
  o.paint = p => { const [action, f, dir] = at.pose, d = Math.max(0, GL_DIRS.indexOf(dir)); p.setTransform(-1, 0, 0, 1, W, 0); drawHero(p, cbWeapon(), action, GL_DIRS[glFlip(d)], f, AX, AY, { aura: false, power: false, noShadow: true }); p.setTransform(1, 0, 0, 1, 0, 0); };
  o.update = () => {
    if (e.dead || cb.g - o.born > 8000) { glBreak(o); return; }
    now(); const t = cb.g - GL_LAG, [x, y] = [o.x, o.y]; while (o.path.length > 1 && o.path[1].g <= t) o.path.shift(); at = o.path[0]; o.x = at.x; o.y = at.y;
    if (o.blows.length && o.blows[0].g <= t) {
      const b = o.blows.shift(), on = r => (px, py) => Math.hypot(px - b.x, py - b.y) <= b.reach + r && (b.arc >= 360 || Math.abs(angDiff(Math.atan2(py - b.y, px - b.x) * 180 / Math.PI, b.aim)) <= b.arc / 2 + 10);
      if (!e.away && !e.dead && on(e.r)(e.x, e.y)) { cbImpact('slash-hit', e.x, e.y - 14); cbHit(e, { what: 'Your own reflection', dmg: b.dmg, tier: b.tier, el: CB_EL[cbStance()], src: [b.x, b.y] }); }
      if (!o.until || cb.g < o.until) glHits(o, on(0), A.name, A.dmg);
    } else if ((o.x !== x || o.y !== y) && !at.hurt && cb.g >= (o.next ?? 0) && Math.hypot(h.x - o.x, (h.y - o.y) / 0.7) < 9) { o.next = cb.g + 700; glHits(o, () => true, A.name, A.dmg); }
  };
  o.draw = ctx => {
    const k = Math.min(1, (cb.g - o.born) / 420), p = glPad('echo', W, H); o.paint(p); glGlass(p, W, H, cb.g - o.born < 84); groundShadow(ctx, o.x, o.y); glUpTo(ctx, p.canvas, o, Math.round(36 * (1 - k)));
  };
  glRing(h.x, h.y, 30); return glAdd(e, o);
}
function glSwung(m) { const o = cb.glass?.echo, h = cb.hero; if (o) o.blows.push({ g: cb.g, x: h.x, y: h.y, aim: h.aim, reach: T(m.reach_tiles) + 8, arc: m.arc_deg, dmg: Math.round(m.damage * 100), tier: m.tier }); }
function glThrowBack(e) {                              // the shield catches the blow, holds it for a moment, and throws it back along the way it came
  const G = glOf(), h = cb.hero; if (cb.g - (G.threw ?? -1e9) < 220) return; G.threw = cb.g;
  const ang = angTo(e, h), [ux, uy] = uv(ang), g0 = cb.g, o = { x: e.x + ux * 17, y: e.y + uy * 11 }, row = ((Math.round(ang / 22.5) % 16) + 16) % 16; let gone = 0;
  o.update = step => { if (cb.g - g0 < 260) return; const v = 0.165 * step; o.x += ux * v; o.y += uy * v; gone += v;
    if (Math.hypot(h.x - o.x, (h.y - o.y) / 0.7) < 11 && glHits(o, () => true, e.act?.A.name ?? 'Mirror Shield', gbAbility(BOSSES[e.boss], 'bash').dmg)) { glShatter(o.x, o.y, 7, 4, 18, ang); o.until = cb.g; } else if (gone >= 130) o.until = cb.g; };
  o.draw = ctx => { const held = cb.g - g0; if (held < 260 ? Math.floor(held / 66) % 2 : gone > 106 && Math.floor(gone / 6) % 2) return; ctx.fillStyle = 'rgba(12,21,41,0.35)'; ctx.fillRect(Math.round(o.x) - 6, Math.round(o.y) - 1, 12, 3); blit(ctx, GL_PIC.blow, row * 30, 0, 30, 30, Math.round(o.x) - 15, Math.round(o.y) - 30); };
  glAdd(e, o);
}
function glShatter(x, y, n, wide, high, ang) {         // glass on its way through the air: it tumbles, falls, lies there a moment, and is gone
  const [ux, uy] = ang === undefined ? [0, 0] : uv(ang), r = (a, b) => a + Math.random() * (b - a), g0 = cb.g;
  const bits = Array.from({ length: n }, (_, i) => { const off = r(-wide, wide), v = r(20, 95); return { x: off, y: 0, up: r(4, high), vx: off / wide * 55 + r(-28, 28) + ux * v, vy: r(-30, 42) + uy * v, vu: r(20, 120), row: Math.floor(r(0, i % 3 ? 5 : 2)), turn: Math.floor(r(0, 4)), down: 0 }; });
  const o = { until: cb.g + 1500, sortY: () => y + 1, update: step => { const s = step / 1000; for (const b of bits) if (!b.down) { b.x += b.vx * s; b.y += b.vy * s; b.up += b.vu * s; b.vu -= 420 * s; if (b.up <= 0) { b.up = 0; b.down = cb.g; } } },
    draw: ctx => { for (const b of bits) { const since = b.down ? cb.g - b.down : -1; if (since >= 260 || since > 130 && Math.floor(since / 33) % 2) continue; blit(ctx, GL_PIC.shards, (b.turn + (b.down ? 0 : Math.floor((cb.g - g0) / 60))) % 4 * 15, b.row * 15, 15, 15, Math.round(x + b.x) - 7, Math.round(y + b.y - b.up) - 7); } } };
  cb.objs.push(o); cbImpact('flare-hit', x, y - high / 2); cb.shake = { from: cb.real, ms: 120, amp: 2 };
}
function glEnd(e) {                                    // beaten: all of it goes to pieces, and the pool is whole again
  const G = cb.glass; if (!G) return; glLetGo(e); if (G.echo) glBreak(G.echo); for (const o of cb.objs) if (o.glass) o.until = Math.min(o.until, cb.g); e.away = false; e.gbDown = e.gbLift = 0;
  cbAt(cb.g + 2400, () => { if (G.cracked !== null) G.healed = cb.g; });
}

// ---- drawing
const glCanvas = {};
function glPad(k, w, h) {
  const c = glCanvas[k] ??= Object.assign(document.createElement('canvas'), { width: w, height: h }), p = c.getContext('2d');
  p.setTransform(1, 0, 0, 1, 0, 0); p.globalCompositeOperation = 'source-over'; p.globalAlpha = 1; p.imageSmoothingEnabled = false; p.clearRect(0, 0, w, h); return p;
}
const glStage = k => { const p = glPad(k, STAGE.W, STAGE.H); p.setTransform(1, 0, 0, 1, -STAGE.X, 0); return p; };          // a sheet as big as the stage, in the arena's own measures
const glLay = (ctx, p, dx = 0, dy = 0) => ctx.drawImage(p.canvas, STAGE.X + dx, dy);
function glGlass(p, w, h, bright) {                    // what is painted there becomes glass: cold tones, as light as it was, and a bar of light runs over it
  const shape = glPad('shape', 128, 128); shape.drawImage(p.canvas, 0, 0);
  if (bright) { p.fillStyle = '#ffffff'; p.fillRect(0, 0, w, h); }
  else {
    p.globalCompositeOperation = 'color'; p.fillStyle = '#8ea6e0'; p.fillRect(0, 0, w, h); p.globalCompositeOperation = 'screen'; p.fillStyle = '#333c68'; p.fillRect(0, 0, w, h);
    p.globalCompositeOperation = 'source-over'; p.fillStyle = '#ffffff'; const v = Math.floor(cb.g * 0.06) % 110;
    for (let y = 0; y < h; y++) for (const x of [v, v + 110]) p.fillRect(x - Math.floor(0.8 * y), y, 2, 1);
  }
  p.globalCompositeOperation = 'destination-in'; p.drawImage(shape.canvas, 0, 0, w, h, 0, 0, w, h); p.globalCompositeOperation = 'source-over';
}
function glPose(e, a, t = cb.g) {                      // which of his drawings is up: [action, drawing]
  const [, , act, seen] = GL_OWN[a.st], ms = Math.max(0, t - a.g0), all = glLong(e, a.st), anims = BOSSES[e.boss].anims;
  if (act === 'guard') { const i = Math.floor(ms / 167) + (a.st === 'gather' ? 2 : 0); return seen ? [act, seen[Math.min(1, Math.floor(ms / all * 2))]] : [act, i < 2 ? i : 2 + (i - 2) % 4]; }
  if (!seen) { const loop = a.st === 'under' && a.still ? 'idle' : act, [, n, d] = anims[loop]; return [loop, Math.floor(ms / d) % n]; }
  return [a.back && act === 'slash' ? 'back' : act, seen[Math.min(seen.length - 1, Math.floor(ms / all * seen.length))]];
}
const glWave = y => Math.floor(Math.sin(y * 0.35 + cb.g * 0.0017) * 1.25 + 0.5);
function glBands(n, draw) { for (let y = 1, y0 = 0; y <= n; y++) if (y === n || glWave(y) !== glWave(y0)) { draw(y0, y - y0, glWave(y0)); y0 = y; } }      // rows that the ripples move alike, in one piece
function glEdge(ctx, x, y, r) {
  ctx.beginPath(); for (let i = 0; i < 120; i++) { const t = i * Math.PI / 60, R = Math.max(0, r - 5 * Math.sin(7 * t) - 3 * Math.sin(17 * t + 1)); ctx.lineTo(x + Math.cos(t) * R, y + Math.sin(t) * R * 0.72); } ctx.closePath();
}
function glWet(oc, o, near) {                          // someone upside down in the water; near: he is right under it, clear, light along his edge
  const p = glPad('wet' + o.w, o.w, o.h); o.paint(p);
  const put = (cv, dx, dy) => glBands(o.ay + 1, (k, n, s) => { const r = o.ay - k - n + 1; oc.setTransform(1, 0, 0, -1, Math.round(o.x) - STAGE.X - o.ax + s + dx, Math.round(o.y) + o.ay + 1 + (o.lift || 0) + dy); oc.drawImage(cv, 0, r, o.w, n, 0, r, o.w, n); });
  if (near) { const q = glPad('edge', o.w, o.h); q.drawImage(p.canvas, 0, 0); q.globalCompositeOperation = 'source-in'; q.fillStyle = '#d6e8fa'; q.fillRect(0, 0, o.w, o.h); for (const [dx, dy] of [[-1, 0], [1, 0], [0, 1]]) put(q.canvas, dx, dy); }
  oc.globalAlpha = near ? 1 : 0.55; put(p.canvas, 0, 0); oc.globalAlpha = 1; oc.setTransform(1, 0, 0, 1, -STAGE.X, 0);
}
function glPool(ctx) {                                 // still water over the whole floor, and all who stand on it upside down in it
  const e = cb.enemies.find(o => o.boss && BOSSES[o.boss].pool); if (!e) return;
  const G = glOf(), B = BOSSES[e.boss], h = cb.hero, a = e.act, im = img(GL_PIC.pool), out = GL_FAR * Math.min(1, (cb.g - G.born) / 1100); G.at ??= [e.x, e.y]; if (!ready(im)) { G.born = cb.g; return; }
  const oc = glStage('pool'), X = STAGE.X; glBands(CB.H, (y, n, s) => oc.drawImage(im, X + 280, y + 48, STAGE.W, n, X + s, y, STAGE.W, n)); oc.globalCompositeOperation = 'source-atop';
  const who = cb.objs.filter(o => o.glass && o.paint && cb.g < o.until && cb.g >= o.born), under = a?.kind === 'glass' && e.away && ['under', 'lock'].includes(a.st), his = a?.kind === 'glass' ? glPose(e, a) : null;
  if (!h.hidden && !G.echo && !(under && a.with)) who.push(cb.titan ? { x: h.x, y: h.y, w: 176, h: 116, ax: 88, ay: 96, paint: p => cb.titan.paints(p, 88, 96) } : { x: h.x, y: h.y, w: W, h: H, ax: AX, ay: AY, paint: p => glLio(p) });
  if (!e.away || under) who.push({ x: e.x, y: e.y, w: B.cell, h: B.cell, ax: B.ax, ay: B.ay, lift: e.gbLift || 0, him: true, paint: p => { if (e.dead) glFallen(p, e, B); else if (his) { const v = under ? glDir(e.aim) : e.view ?? 2; glHim(p, B, ...[his[0], v, his[1]]); } else if (gbOff[B.cell]) p.drawImage(gbOff[B.cell], 0, 0); } });
  for (const o of who) { const key = o.him ? e : o.paint === undefined ? o : o.pane || o.act || o.lio ? o : h, was = G.last.get(key); if (!was || Math.hypot(was[0] - o.x, was[1] - o.y) > 13) { G.last.set(key, [o.x, o.y]); glRing(o.x, o.y); } glWet(oc, o, under && o.him); }
  if (G.cracked !== null) { const k = Math.min(1, (cb.g - (G.healed ?? G.cracked)) / 420); oc.save(); glEdge(oc, 118, 160, GL_FAR * (G.healed === null ? k : 1 - k)); oc.clip(); cbPic(oc, GL_PIC.cracks); oc.restore(); }
  G.rings = G.rings.filter(r => cb.g - r.g0 < 620); oc.strokeStyle = '#c8a0c8'; oc.lineWidth = 1;
  for (const r of G.rings) { const k = (cb.g - r.g0) / 620, w = 4 + r.big * Math.sqrt(k); if (k < 0.75 || Math.floor(k * 40) % 2) { oc.beginPath(); oc.ellipse(r.x + 0.5, r.y + 0.5, w, w / 2, 0, 0, Math.PI * 2); oc.stroke(); } }
  ctx.save(); if (out < GL_FAR) { glEdge(ctx, G.at[0], G.at[1], out); ctx.clip(); } glLay(ctx, oc); ctx.restore();
  if (out < GL_FAR) { ctx.strokeStyle = '#f6faff'; ctx.lineWidth = 2; glEdge(ctx, G.at[0], G.at[1], out); ctx.stroke(); ctx.lineWidth = 1; }
}
function glTele(ctx, e, a) {                           // what is red on the ground
  const G = glOf(), f = Math.max(0, Math.min(1, (a.lead + cb.g - a.g0) / (a.tells || 1)));
  const fan = (x, y, d, reach = 54, half = 62, k = f) => { const m = d * Math.PI / 4, r = half * Math.PI / 180; for (const q of [1, k]) { ctx.beginPath(); ctx.moveTo(x, y - 6); ctx.arc(x, y - 6, reach * q, m - r, m + r); ctx.closePath(); if (q === 1) ctx.stroke(); if (q === k) ctx.fill(); } };
  if (['draw', 'cut', 'through'].includes(a.st) && !a.done) { fan(a.tx, a.ty, a.dir); if (G.twin) fan(G.twin.tx, G.twin.ty, G.twin.face); }
  if (a.st === 'under' || a.st === 'lock') { ctx.beginPath(); ctx.ellipse(a.rx ?? cb.hero.x, a.ry ?? cb.hero.y, GL_SPOT, GL_SPOT * GL_FLAT, 0, 0, Math.PI * 2); ctx.stroke(); ctx.beginPath(); ctx.ellipse(a.rx ?? cb.hero.x, a.ry ?? cb.hero.y, GL_SPOT * f, GL_SPOT * GL_FLAT * f, 0, 0, Math.PI * 2); ctx.fill(); }
  for (const q of G.aims) { const k = Math.min(1, (cb.g - q.g0) / GL_AIMS[e.phase > 1 ? 1 : 0]); ctx.save(); ctx.translate(q.run.x, q.run.y); ctx.rotate(q.run.ang * Math.PI / 180); ctx.strokeRect(0, 0.5 - GL_LUNGE, q.run.len + q.run.tip, 2 * GL_LUNGE); ctx.fillRect(0, -GL_LUNGE, (q.run.len + q.run.tip) * k, 2 * GL_LUNGE); ctx.restore(); }
  if (a.st === 'gather') {
    const k = Math.min(1, (cb.g - a.g0) / glLong(e, 'gather')); ctx.save(); ctx.scale(1, GL_FLAT); ctx.lineJoin = 'bevel';
    ctx.globalAlpha = 0.18; ctx.lineWidth = 2 * GL_RAY; glTrace(ctx, a.way, Math.min(1, k / 0.4)); ctx.stroke(); ctx.globalAlpha = 0.5; glTrace(ctx, a.way, Math.max(0, (k - 0.3) / 0.7)); ctx.stroke(); ctx.restore();
  }
}
function glOver(ctx) {                                 // over everyone: the light, on its way from mirror to mirror; and on the ground, where Lio's reflection will strike
  const e = cb.enemies.find(o => o.act?.kind === 'glass'), a = e?.act; if (!a || a.st !== 'ray') return;
  const k = (cb.g - a.g0) / 332, thick = k < 0.25 ? 1.12 : k < 0.7 ? 1 : 0.45; if (k >= 1) return;
  ctx.save(); ctx.translate(0, -15); ctx.scale(1, GL_FLAT); ctx.lineJoin = 'round'; for (const [col, w] of [['#cc904a', 2], ['#ffd45a', 1.7], ['#fff6dc', 0.84]]) { ctx.strokeStyle = col; ctx.lineWidth = GL_RAY * w * thick; glTrace(ctx, a.way); ctx.stroke(); }          // as broad as the mirrors
  ctx.lineCap = 'butt'; ctx.setLineDash([9, 37]); ctx.lineDashOffset = -cb.g * 0.42; ctx.strokeStyle = '#fff6dc'; ctx.lineWidth = GL_RAY * 1.7 * thick; glTrace(ctx, a.way); ctx.stroke(); ctx.restore();                              // and light runs along it
}
function glGround(ctx) {                               // where Lio's reflection will strike, shown as for every strike
  const b = cb.glass?.echo?.blows[0], left = b ? b.g + GL_LAG - cb.g : 1e9; if (left > 320 || left < 0) return;
  const m = b.aim * Math.PI / 180, r = Math.min(Math.PI, (b.arc / 2 + 10) * Math.PI / 180); ctx.save(); ctx.strokeStyle = '#e0503a'; ctx.fillStyle = 'rgba(224,80,58,0.3)';
  for (const q of [1, 1 - left / 320]) { ctx.beginPath(); ctx.moveTo(b.x, b.y - 6); ctx.arc(b.x, b.y - 6, b.reach * q, m - r, m + r); ctx.closePath(); if (q === 1) ctx.stroke(); else ctx.fill(); } ctx.restore();
}
// ---- the demo's Lio: out of the ring, off the lines, and to the gold mirror
function glBot(h) {
  const G = cb.glass, e = G && cb.enemies.find(o => o.act?.kind === 'glass' && !o.dead); if (!e) return false;
  const a = e.act, to = (x, y, away) => { const d = Math.hypot(x - h.x, y - h.y) || 1, s = away ? -1 : 1; cb.move = [(x - h.x) / d * s, (y - h.y) / d * s]; return true; }, ms = cb.g - a.g0;
  const soon = a.st === 'cut' && !a.done && GL_HITS - ms < 120 && (glFan(a.tx, a.ty, a.dir)(h.x, h.y) || G.twin && glFan(G.twin.x, G.twin.y, G.twin.face)(h.x, h.y)) || a.st === 'gather' && glLong(e, 'gather') - ms < 60 && glOnWay(a.way, h.x, h.y)
    || G.aims.some(q => cb.g - q.g0 > GL_AIMS[e.phase > 1 ? 1 : 0] - 40);
  if (soon && cb.steps > 0 && cb.g - cb.lastStep > 400) { cb.move = [0, 0]; cbStep(); return true; }
  if (a.st === 'under') return to(gbMid().x + Math.cos(cb.g / 700) * 70, gbMid().y + Math.sin(cb.g / 700) * 60);
  if (a.st === 'lock') return to(a.rx + (h.x === a.rx ? 1 : 0), a.ry, true);
  const gold = G.panes.find(o => o.gold); if (!gold) return false;
  if (apart(h, gold) > 26) return to(gold.x, gold.y + 6);
  cb.move = [0, 0]; h.aim = angTo(h, gold); h.face = dirOf8(h.aim); if (cb.g >= cb.botNext) { cb.botNext = cb.g + 230; cbTap(); } return true;
}
