// Keeper of the Light preview page: the Hero tab: the hero layered as in the game, every action from every side.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

let heroC = null;                                    // his compass (ui.js)
const heroSpawn = dir => { const w = SPAWN.weapons[$('weapon').value], a = w && w[state.action]; return a && a[dir]; };   // where his shot leaves from
const heroStrikes = () => state.action === 'attack' || state.action === 'run_attack';
const heroFar = () => heroStrikes() && !!heroSpawn('right');                      // he shoots: the dummy stands further off

function setupHero() {
  heroC = makeCompass('heroStages', fitHero);
  $('actions').innerHTML = ACTIONS.map(([a]) => chip(['a', a], titled(a), a === state.action)).join('');
  $('actions').onclick = e => {
    const b = e.target.closest('[data-a]');
    if (!b) return;
    state.action = b.dataset.a; state.t0 = state.clock;
    document.querySelectorAll('#actions button').forEach(q => q.classList.toggle('on', q === b));
    fitHero();
  };
  $('weapon').onchange = $('dummyOn').onchange = () => { state.t0 = state.clock; fitHero(); };
}
function fitHero() {
  if (state.tab === 'hero') fitCompass(heroC, rowRoom(56, 164), heroFar() ? [132, 136] : [88, 82]);
}
function heroFrame(t) {
  const a = ACT[state.action];
  $('heroInfo').textContent = `${titled(state.action)}, drawing ${Math.floor(t / a.ms) % a.n + 1} of ${a.n}. ${heroC.hint}`;
  for (const V of compassViews(heroC)) heroScene(V.ctx, V.c.width, V.c.height, V.at, t);
}
// one view, w x h pixels of floor: he strikes the dummy in front of him, or shoots at it, with both in the picture
function heroScene(ctx, w, h, dir, t) {
  fillGround(ctx, w, h);
  const weapon = $('weapon').value, action = state.action, a = ACT[action], u = VEC[dir];
  const f = Math.floor(t / a.ms) % a.n, loopT = t % (a.n * a.ms);
  const sp = heroSpawn(dir), showDummy = $('dummyOn').checked && heroStrikes();
  const gap = sp ? GAP.far : GAP.melee, ahead = showDummy ? gap / 2 : 0;
  const hx = Math.round(w / 2 - u[0] * ahead), hy = Math.round(h / 2 + 18 - u[1] * ahead), tx = hx + u[0] * gap, ty = hy + u[1] * gap;
  const hits = [];
  let shot = null;
  if (sp && $('shots').checked) {
    const x0 = hx - AX + sp.x, y0 = hy - AY + sp.y, start = sp.frame * a.ms;
    const dist = Math.max(10, Math.abs((tx - x0) * u[0] + (ty - 18 - y0) * u[1]) - 4);
    const travel = dist / (PROJ.projectiles[sp.shot].speed * 16 / 1000);
    shot = { x0, y0, start, dist, name: sp.shot };
    hits.push(start + travel);
  } else if (!sp && heroStrikes()) hits.push(4 * a.ms);
  const dummy = () => drawDummy(ctx, tx, ty, hits, loopT, dir.includes('-') ? dir.split('-')[1] : dir);   // its hit rows are four-way
  if (showDummy && ty < hy) dummy();
  drawHero(ctx, weapon, action, dir, f, hx, hy, { aura: $('aura').checked, power: $('power').checked });
  if (showDummy && ty >= hy) dummy();
  if (shot) {
    const q = flight(shot.name, shot.x0, shot.y0, DEG[dir], loopT - shot.start, shot.dist);
    if (q) shotFrame(ctx, shot.name, q.deg, q.k, q.x, q.y, q.d, q.ms);
    const p = PROJ.projectiles[shot.name], ix = shot.x0 + u[0] * shot.dist, iy = shot.y0 + u[1] * shot.dist;
    impactFrame(ctx, p.impact, Math.floor((loopT - hits[0]) / (1000 / PROJ.impacts[p.impact].fps)), ix, iy);
  }
}
