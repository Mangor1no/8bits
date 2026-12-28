// Keeper of the Light preview page: the Hero tab: the hero layered as in the game, every action from every side.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

let heroC = null;                                    // his compass (ui.js)
const heroSpawn = dir => { const w = SPAWN.weapons[$('weapon').value], a = w && w[state.action]; return a && a[dir]; };   // where his shot leaves from
const HERO_BLOWS = ['attack', 'back', 'third'];
const heroStrikes = () => HERO_BLOWS.includes(state.action.replace('run_', ''));
const heroHolds = () => ['cast', 'run_cast'].includes(state.action);
const heroFar = () => (heroStrikes() || heroHolds()) && !!heroSpawn('right');                      // he shoots: the dummy stands further off

function setupHero() {
  heroC = makeCompass('heroStages', fitHero);
  $('actions').innerHTML = ACTIONS.map(([a, , , , title]) => chip(['a', a], title, a === state.action)).join('');
  $('actions').onclick = e => {
    const b = e.target.closest('[data-a]');
    if (!b) return;
    state.action = b.dataset.a; state.t0 = state.clock;
    heroChips(); fitHero();
  };
  $('weapon').onchange = $('dummyOn').onchange = () => { state.t0 = state.clock; heroChips(); fitHero(); };
  heroChips();
}
// what this weapon's hero can do: the ones that aren't drawn anew yet have fewer actions
function heroChips() {
  const st = STANCE[$('weapon').value]; state.action = actOf(st, state.action);
  document.querySelectorAll('#actions button').forEach(b => { b.disabled = actOf(st, b.dataset.a) !== b.dataset.a; b.classList.toggle('on', b.dataset.a === state.action); });
}
// One round of an action, as the fight plays it. seq: [[action, drawing, ms], …]; fx: the light that goes with it [effect, from, until, whether it stays where he set off ('there': it is under the dummy)]; at: when it lands; go: how far he goes on [px, ms, from when, whether all at one speed]; wave: when one flies
const few = n => Array.from({ length: n }, (_, i) => i);
function heroRound(st, action) {
  const a = ACT[action], run = action.startsWith('run_'), blow = HERO_BLOWS.indexOf(action.replace('run_', '')), whole = few(a.n).map(i => [action, i, a.ms]);
  if (!DRAWN.has(st)) return { seq: whole, fx: [], at: blow >= 0 ? 4 * a.ms : null };
  const M = ARTS.moves[st], C = M.charge, rest = run ? few(8).map(i => ['run', i, 90]) : few(5).map(i => ['idle', i, 140]);
  if (blow >= 0) {
    const m = M.combo[blow], at = (m.acts_on ?? (m.finisher ? 4 : 3)) * m.ms, seq = [...few(8).slice(m.from_frame).map(i => [action, i, m.ms]), ...rest];
    if (m.kind === 'dash') { const D = heroDash(m, at); return { ...D, seq, fx: [...D.fx, ...(m.swing ? [[m.swing[0], (m.swing[1] - m.from_frame) * m.ms]] : [])] }; }
    return { seq, fx: [[m.swing[0], (m.swing[1] - m.from_frame) * m.ms], ...(m.tells ? [['volt-trap-open', 0, at, 'there'], [m.impact_on_target, at, 1e9, 'there']] : [])], at, stands: m.tells, shot: m.kind === 'shot' ? heroLooses(m, at) : null };
  }
  if (action === 'cast' || action === 'run_cast') {
    const held = run ? few(9).map(i => ['hold', i % 8, 90]) : [['cast', 0, 90], ['cast', 1, 90], ...few(4).map(i => ['cast', 2 + i % 2, 160])], t = held.reduce((n, [, , ms]) => n + ms, 0);
    const F = C.full, leap = F.leap_tiles && [T(F.leap_tiles), 160, t], wait = C.opens ? VFX[C.opens].frames * 1000 / VFX[C.opens].fps : 0, fx = [...(C.opens ? [[C.opens, 0, wait]] : []), [C.gather, wait, t], [C.ready, F.at_ms], [F.swing[0], t + (F.swing_ms ?? 0)]];      // (as cbLetsGo and cbDo)
    const lets = [...held, ...few(4).map(i => [action, 4 + i, F.frames_ms?.[i] ?? 70]), ...rest];
    if (F.kind === 'dash') { const D = heroDash(F, t); return { ...D, seq: lets, fx: [...fx, ...D.fx] }; }
    return { seq: lets, fx: leap ? [...fx, [F.impact_on_target, t + 160]] : fx, at: leap ? t + 160 : t, go: leap, ...(['bow', 'staff', 'crossbow'].includes(st) ? { shot: heroLooses(F, t), holds: st === 'bow' ? 0 : t } : { wave: F.projectiles ? t : null }) };
  }
  if (action === 'hold') return { seq: whole, fx: [[C.gather, 0, 1e9]], holds: ['staff', 'crossbow'].includes(st) ? 1e9 : 0 };
  if (action === 'step') { const S = M.step, out = S.ms - 5; return { seq: [...[40, 70, 70, 60, 60].map((ms, i) => ['step', i, ms]), ...rest], go: [T(S.tiles) * (S.backwards ? -1 : 1), S.ms], hides: S.runs || st === 'staff' ? out : 0,
    fx: [...(S.trail ? [[S.trail, 0, 1e9, true]] : []), ...(st === 'staff' ? [[S.leave, 0, 1e9, true], ['volt-trap-open', 0, 300, true]] : st === 'crossbow' ? [[S.leave, 0, 1e9, true]] : []), ...(S.runs ? [[S.leave, 0, 1e9, true], [S.runs, 0, out]] : []), ...(S.arrive ? [[S.arrive, out]] : [])], shot: S.backwards ? ['arrow', 120, T(8)] : null, mine: st === 'crossbow' }; }
  return { seq: action === 'death' ? [...whole.slice(0, -1), [action, a.n - 1, 1200]] : action === 'hurt' ? [...whole, ...rest] : whole, fx: [] };
}
// what his blow looses, from time t on: [what, when, how far at the most, what it does to the dummy, how far to the side each of them goes]
const heroLooses = (m, t) => [m.projectiles[0], t, T(m.range_tiles ?? (m.pierce ? 12 : 7)), m.impact, m.fan];
// a dash from time t on, as cbDash plays it: up to who stands there, or on through him
function heroDash(m, t) { const far = m.through ? Math.max(T(m.tiles), GAP.melee + 18) : T(m.tiles); return { fx: [[cbTrail(m.trail, far), t, 1e9, true]], at: t + (m.through ? 20 + (far - 18) * 3 : 90), go: [far, 30 + far * 3, t, true], through: m.through }; }
function fitHero() {
  if (state.tab === 'hero') fitCompass(heroC, rowRoom(56, 164), heroFar() ? [132, 136] : state.action !== 'step' && heroRound(STANCE[$('weapon').value], state.action).go ? [124, 108] : [88, 82]);
}
function heroFrame(t) {
  const R = heroRound(STANCE[$('weapon').value], state.action), long = R.seq.reduce((n, [, , ms]) => n + ms, 0);
  R.t = t % long; let left = R.t;
  R.now = R.seq.find(([, , ms]) => (left -= ms) < 0) ?? R.seq[0];
  const [action, f] = R.now, a = ACT[action];
  $('heroInfo').textContent = `${a.title}, drawing ${f + 1} of ${a.n}. ${heroC.hint}`;
  for (const V of compassViews(heroC)) heroScene(V.ctx, V.c.width, V.c.height, V.at, t, R);
}
// one view, w x h pixels of floor: he strikes the dummy in front of him, or shoots at it, with both in the picture
function heroScene(ctx, w, h, dir, t, R) {
  fillGround(ctx, w, h);
  const weapon = $('weapon').value, [action, f] = R.now, a = ACT[state.action], u = VEC[dir], loopT = R.t;
  const sp = heroSpawn(dir), showDummy = $('dummyOn').checked && (heroStrikes() || heroHolds() && DRAWN.has(STANCE[weapon]));
  const [far, goMs, goFrom = 0, level] = R.go ?? [0, 1], gap = R.shot || sp && !R.stands ? GAP.far : R.stands ? GAP.melee + 14 : R.through ? far - 18 : GAP.melee + far, ahead = (showDummy && !R.through ? gap : far) / 2;
  const x0 = Math.round(w / 2 - u[0] * ahead), y0 = Math.round(h / 2 + 18 - u[1] * ahead), tx = x0 + u[0] * gap, ty = y0 + u[1] * gap;
  const gone = Math.max(0, Math.min(1, (loopT - goFrom) / goMs)), on = far * (level ? gone : 1 - (1 - gone) ** 2), hx = Math.round(x0 + u[0] * on), hy = Math.round(y0 + u[1] * on);      // the Step takes him along, and so does a charge
  const light = (layer, behind) => { if (!$('shots').checked) return;                 // (what goes off further back than he stands is drawn before he is: cbDraw)
    for (const [name, from, until = 1e9, stays] of R.fx) if (loopT >= from && loopT < until) { const at = name === ARTS.moves[STANCE[weapon]].charge.ready ? POINTS[weapon][dir] : [0, 0], [x, y] = stays === 'there' ? [tx, ty] : stays ? [x0, y0] : [hx, hy]; if (layer === 'front' && behind !== ((name === 'forge-hop' ? fgHopFoot(y, u[1]) : y + at[1]) < hy - 6)) continue; vfxFrame(ctx, name, layer, Math.floor((loopT - from) * VFX[name].fps / 1000), dir, x + at[0], y + at[1], { his: true }); }
  };
  const wave = layers => { const m = ARTS.moves[STANCE[weapon]].charge.full, p = PROJ.projectiles[m.projectiles[0]], ms = loopT - R.wave, d = ms * p.speed * 16 / 1000, far = T(m.range_tiles);
    if (ms >= 0 && d < far + 20 && $('shots').checked) waveFrame(ctx, p, layers, DEG[dir], x0 + u[0] * (10 + d), y0 - 14 + u[1] * (7 + d), ms, Math.min(1, (far + 20 - d) / 20)); };
  const hits = [];
  let shot = null;
  const flies = R.shot && $('shots').checked && (() => {           // an arrow of the bow's: from its point on the string, or from just before the middle of him as he turns over; through the dummy, or as far as it goes. (Or a bolt off the head of his staff, or off his crossbow.)
    const [name, from, reach, does, fan = [0]] = R.shot, flown = shotDraws(name), S = PROJ.projectiles[name], at = sp ? [sp.x - AX, sp.y - AY] : [u[0] * (21 + far * 0.8), -20 + u[1] * (15 + far * 0.8)], ms = loopT - from, v = S.speed * 16 / 1000;
    const deg = showDummy ? Math.atan2(ty - 14 - y0 - at[1], tx - x0 - at[0]) * 180 / Math.PI : DEG[dir], way = Math.hypot(tx - x0 - at[0], ty - 14 - y0 - at[1]), ends = showDummy && !S.pierce ? way : reach, met = from + way / v;
    if (showDummy) hits.push(met);
    return { draw() { if (ms < 0) return; for (const by of fan) { const end = by ? reach : ends, d = Math.min(end, ms * v), a = (deg + by) * Math.PI / 180, x = x0 + at[0] + Math.cos(a) * d, y = y0 + at[1] + Math.sin(a) * d; flown(ctx, name, deg + by, x, y, d, ms, v, ms * v > end ? ms - end / v : null, sp ? 0 : 10); } },
      light(layer) { if (showDummy && does && loopT >= met) vfxFrame(ctx, does, layer, Math.floor((loopT - met) * VFX[does].fps / 1000), dir, tx, ty, { his: true }); } };
  })();
  if (sp && !R.shot && !R.stands && $('shots').checked) {
    const sx = hx - AX + sp.x, sy = hy - AY + sp.y, start = sp.frame * a.ms;
    const dist = Math.max(10, Math.abs((tx - sx) * u[0] + (ty - 18 - sy) * u[1]) - 4);
    const travel = dist / (PROJ.projectiles[sp.shot].speed * 16 / 1000);
    shot = { x0: sx, y0: sy, start, dist, name: sp.shot };
    hits.push(start + travel);
  } else if ((!sp || R.stands) && !R.shot && R.at != null) hits.push(R.at);
  const dummy = () => drawDummy(ctx, tx, ty, hits, loopT, dir.includes('-') ? dir.split('-')[1] : dir);   // its hit rows are four-way
  light('back'); if (flies) flies.light('back'); if (R.wave != null) wave(['back']);
  if (showDummy && ty < hy) dummy();
  const left = () => { groundShadow(ctx, x0, y0, 9, 3); fgShows(ctx, 'forge-mine', loopT < 214 ? 'land' : 'idle', loopT < 214 ? loopT : loopT - 214, x0, y0); }; if (R.mine && hy >= y0) left();          // (what he leaves behind)
  light('front', true);
  if (loopT >= (R.hides ?? 0)) drawHero(ctx, weapon, action, dir, f, hx, hy, { aura: $('aura').checked, power: $('power').checked });          // (in his Step the Assassin is a fox of shadow)
  if (showDummy && ty >= hy) dummy(); if (R.mine && hy < y0) left();
  if (R.holds && loopT < R.holds && $('shots').checked && POINTS[weapon]?.[dir]) (STANCE[weapon] === 'staff' ? vtCharge : fgCharge)(ctx, hx, hy, POINTS[weapon][dir], action === 'hold' && R.holds > 1e8 ? 700 : loopT, state.clock, dir);
  if (flies) flies.draw(); light('front', false); light('light'); if (R.wave != null) wave(['front', 'light']); if (flies) { flies.light('front'); flies.light('light'); }
  if (shot) {
    const q = flight(shot.name, shot.x0, shot.y0, DEG[dir], loopT - shot.start, shot.dist);
    if (q) shotFrame(ctx, shot.name, q.deg, q.k, q.x, q.y, q.d, q.ms);
    const p = PROJ.projectiles[shot.name], ix = shot.x0 + u[0] * shot.dist, iy = shot.y0 + u[1] * shot.dist;
    impactFrame(ctx, p.impact, Math.floor((loopT - hits[0]) / (1000 / PROJ.impacts[p.impact].fps)), ix, iy);
  }
}
