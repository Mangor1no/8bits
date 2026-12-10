// Keeper of the Light preview page: the Light Arts tab.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

// ---------------------------------------------------------------- Light Arts tab: every class's four Arts and the Story Arts,
// cast live by the Combat tab's engine (its own field, log and canvas) on a loop
function artFind(id) {
  for (const [st, m] of Object.entries(ARTS.moves)) { const a = m.arts.find(q => q.id === id); if (a) return [st, a]; }
  const a = STORY_ARTS.find(q => q.id === id);
  return a ? ['any', a] : null;
}
function setupArts() {
  const list = $('artlist');
  list.innerHTML = '';
  const group = (title, st, arts) => {
    const h = document.createElement('h3'); h.textContent = title.toUpperCase(); list.appendChild(h);
    for (const a of arts) {
      const b = document.createElement('button');
      b.dataset.art = a.id;
      b.innerHTML = `${a.name}<small>${a.slot}</small>`;
      b.onclick = () => selectArt(a.id);
      list.appendChild(b);
    }
  };
  for (const [st, m] of Object.entries(ARTS.moves)) group(m.class, st, m.arts);
  group('Story Arts', 'any', STORY_ARTS);
  if (!artFind(state.art)) state.art = ARTS.moves.knight.arts[0].id;
  selectArt(state.art);
}
function selectArt(id) {
  state.art = id;
  const [st, a] = artFind(id);
  document.querySelectorAll('#artlist button').forEach(b => b.classList.toggle('on', b.dataset.art === id));
  const tags = [`hero: ${a.action}`, `cooldown ${a.cooldown_s} s`, ...(a.vfx || []).map(v => 'effect: ' + v),
    ...(a.projectiles || []).map(p => 'projectile: ' + p), ...(a.summon ? ['summon: ' + a.summon] : [])];
  const who = st === 'any' ? 'any weapon' : `${ARTS.moves[st].class} ${a.slot === 'Affinity' ? 'Affinity Art' : 'Art ' + a.slot}`;
  $('artcard').innerHTML = `<h2>${a.name}</h2><div class="from">${st === 'any' ? a.slot + ' &middot; ' : ''}${who}</div>` +
    `<p>${a.does[0].toUpperCase() + a.does.slice(1)}.</p><p><i>Surged:</i> ${a.surged}.</p><div class="tags">${tags.map(t => `<span>${t}</span>`).join('')}</div>`;
  const ws = CLASSES.filter(([, s2]) => st === 'any' || s2 === st).map(([l, , w]) => [l, w.map(x => [x, pretty(x)])]);
  const keep = $('artWeapon').value;
  fillSelect($('artWeapon'), ws, ws.some(([, w]) => w.some(([x]) => x === keep)) ? keep : st === 'any' ? 'broadsword' : STANCE_PICK[st]);
  artShow.key = '';
}
const artShow = { cb: null, key: '', next: 0, n: 0 };
let artCtx = null;
function setupArtCanvas() {
  const c = $('artCanvas'); c.width = CB.W; c.height = CB.H;
  const z = Math.max(2, +$('zoom').value);
  c.style.width = CB.W * z + 'px'; c.style.height = CB.H * z + 'px';
  artCtx = c.getContext('2d'); artCtx.imageSmoothingEnabled = false;
}
// a clean field: Lio in the middle, five foes in front of him, the next way round each cast (up, right, down, left)
function artShowCast(a) {
  const log = cb.log; cbReset(); cb.log = log; artShow.cb = cb;
  const h = cb.hero, deg = [-90, 0, 90, 180][artShow.n++ % 4], [ux, uy] = uv(deg), [px, py] = [-uy, ux];
  h.x = CB.W / 2; h.y = Math.round((CB.TOP + CB.H) / 2) + 6; h.aim = deg; h.face = dirOf8(deg);
  const spots = [[40, 0], [56, -24], [56, 24], [88, -12], [88, 14]];
  cb.enemies.forEach((e, k) => {
    let [f, sd] = spots[k];
    while (f > 24 && blocked(h.x + ux * f + px * sd, h.y + uy * f + py * sd, 6)) f -= 6;      // clear of the pillars and walls
    Object.assign(e, { x: h.x + ux * f + px * sd, y: h.y + uy * f + py * sd, hp: 1e6, max: 1e6, nextSwing: 1e12, face: [-ux, -uy] });
  });
  if ($('artSurge').checked) cb.gauge = 3;
  cbCastArt(a);
  if (a.recast) cbAt(cb.g + 1400, () => { if (cb.recast[a.id]) cbCastArt(a); });
  artShow.next = cb.g + (a.lasts_s ? Math.min(7000, a.lasts_s * 1000 + 1000) : 4200);
}
function artShowFrame(dt) {
  const [st0, a] = artFind(state.art), w = $('artWeapon').value, st = st0 === 'any' ? STANCE[w] : st0;
  const outer = [cb, cbCtx, cbEnv];
  cbEnv = { stance: st, weapon: w, foe: $('artFoe').value, log: 'artLog' }; cbCtx = artCtx;
  const key = `${state.art}|${w}|${cbEnv.foe}|${$('artSurge').checked}`;
  if (artShow.key !== key) { artShow.key = key; cb = null; cbReset(); artShow.cb = cb; artShow.next = 300; artShow.n = 0; cbLog(`—— ${a.name} ——`); }
  cb = artShow.cb;
  try {
    if (cb.g >= artShow.next) artShowCast(a);
    cbFrame(dt);
    cbDraw();
    $('artInfo').textContent = `${a.name}${$('artSurge').checked ? ' (Surged)' : ''} · cast ${artShow.n}`;
  } finally { [cb, cbCtx, cbEnv] = outer; }
}
