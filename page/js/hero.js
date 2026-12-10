// Keeper of the Light preview page: the Hero tab: the hero layered as in the game, every action and direction.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

// ---------------------------------------------------------------- hero tab
function heroScene(ctx, dir, t) {
  ground(ctx);
  const w = $('weapon').value, action = state.action, a = ACT[action];
  const f = Math.floor(t / a.ms) % a.n;
  const loopT = t % (a.n * a.ms);
  const [hx, hy] = HERO, u = VEC[dir];
  const sp = SPAWN.weapons[w] && SPAWN.weapons[w][action] && SPAWN.weapons[w][action][dir];
  const showDummy = $('dummyOn').checked && (action === 'attack' || action === 'run_attack');
  const gap = sp ? GAP.far : GAP.melee;
  const tx = hx + u[0] * gap, ty = hy + u[1] * gap;
  const hits = [];
  let shot = null;
  if (sp && $('shots').checked) {
    const x0 = hx - AX + sp.x, y0 = hy - AY + sp.y, start = sp.frame * a.ms;
    const dist = Math.max(10, Math.abs((tx - x0) * u[0] + (ty - 18 - y0) * u[1]) - 4);
    const p = PROJ.projectiles[sp.shot];
    const travel = dist / (p.speed * 16 / 1000);
    shot = { x0, y0, start, dist, name: sp.shot };
    hits.push(start + travel);
  } else if (!sp && (action === 'attack' || action === 'run_attack')) hits.push(4 * a.ms);
  const draw = [];
  const dummyY = showDummy ? ty : null;
  const dummy = () => drawDummy(ctx, tx, ty, hits, loopT, dir.includes('-') ? dir.split('-')[1] : dir);   // its hit rows are four-way
  if (showDummy && ty < hy) dummy();
  drawHero(ctx, w, action, dir, f, hx, hy, { aura: $('aura').checked, power: $('power').checked });
  if (showDummy && ty >= hy) dummy();
  if (shot) {
    const q = flight(shot.name, shot.x0, shot.y0, DEG[dir], loopT - shot.start, shot.dist);
    if (q) shotFrame(ctx, shot.name, q.deg, q.k, q.x, q.y, q.d, q.ms);
    const p = PROJ.projectiles[shot.name];
    const ix = shot.x0 + u[0] * shot.dist, iy = shot.y0 + u[1] * shot.dist;
    impactFrame(ctx, p.impact, Math.floor((loopT - hits[0]) / (1000 / PROJ.impacts[p.impact].fps)), ix, iy);
  }
  return `${action} ${f + 1}/${a.n}`;
}
