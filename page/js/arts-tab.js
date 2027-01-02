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
// its button in the game (art/sprites/extras/art-icons.png, drawn by builders/art_icons.py: a row for each class, its four Arts side by side, 24 px each, one px between them)
function artIcon(id) {
  const row = ['knight', 'heavy', 'daggers', 'bow', 'staff', 'crossbow'].findIndex(st => ARTS.moves[st] && ARTS.moves[st].arts.some(a => a.id === id));
  if (row < 0) return '';
  const i = ARTS.moves[artFind(id)[0]].arts.findIndex(a => a.id === id);
  return i < 4 ? `<i class="art-icon" style="background-position:${-25 * i}px ${-25 * row}px"></i>` : '';
}
let artPick = null;
function setupArts() {
  const slot = a => /^I+$/.test(a.slot) ? 'Art ' + a.slot : a.slot;
  artPick = makePick('artlist', 'Light Art', [...Object.values(ARTS.moves).map(m => [m.class, m.arts]), ['Story Arts', STORY_ARTS]]
    .map(([title, arts]) => [title, arts.map(a => [a.id, a.name, slot(a), artIcon(a.id)])]), selectArt);
  const c = $('artCanvas');
  c.width = STAGE.W; c.height = STAGE.H;
  artCtx = c.getContext('2d'); artCtx.imageSmoothingEnabled = false;
  selectArt(artFind(state.art) ? state.art : ARTS.moves.knight.arts[0].id);
}
function artCard(id) {
  const [st, a] = artFind(id);
  const tags = [`Cooldown ${a.cooldown_s} s`, `Action: ${titled(a.action)}`, ...(a.vfx || []).map(v => 'Effect: ' + v),
    ...(a.projectiles || []).map(p => 'Projectile: ' + p), ...(a.summon ? ['Summon: ' + a.summon] : [])];
  const who = st === 'any' ? 'any weapon' : `${ARTS.moves[st].class} ${a.slot === 'Affinity' ? 'Affinity Art' : 'Art ' + a.slot}`;
  return `<h2>${artIcon(id)}${a.name}</h2><div class="from">${st === 'any' ? a.slot + ' &middot; ' : ''}${who}</div>` +
    `<p>${a.does[0].toUpperCase() + a.does.slice(1)}.</p><p><i>Surged:</i> ${a.surged}.</p><div class="tags">${tags.map(t => `<span>${t}</span>`).join('')}</div>`;
}
function fitArts() {
  fitStage($('artCanvas'));
  if (fitArts.wide === innerWidth) return;
  fitArts.wide = innerWidth;
  roomFor($('artcard'), [...Object.values(ARTS.moves).flatMap(m => m.arts), ...STORY_ARTS].map(a => artCard(a.id)));       // the log under it keeps its place, whatever the Art
}
function selectArt(id) {
  state.art = id;
  const [st] = artFind(id);
  artPick.set(id);
  $('artcard').innerHTML = artCard(id);
  const ws = CLASSES.filter(([, s2]) => st === 'any' || s2 === st).map(([l, , w]) => [l, w.map(x => [x, titled(x)])]);
  const keep = $('artWeapon').value;
  fillSelect($('artWeapon'), ws, ws.some(([, w]) => w.some(([x]) => x === keep)) ? keep : st === 'any' ? 'broadsword' : STANCE_PICK[st]);
  artShow.key = '';
}
const artShow = { cb: null, key: '', next: 0, n: 0 };
let artCtx = null;
// a clean field: Lio in the middle, five foes in front of him, the next way round each cast (up, right, down, left)
function artShowCast(a) {
  const log = cb.log; cbReset(); cb.log = log; artShow.cb = cb;
  const h = cb.hero, deg = [-90, 0, 90, 180][artShow.n++ % 4], [ux, uy] = uv(deg), [px, py] = [-uy, ux];
  h.x = CB.MID; h.y = Math.round((CB.TOP + CB.H) / 2) + 6; h.aim = deg; h.face = dirOf8(deg);
  const spots = [[40, 0], [56, -24], [56, 24], [88, -12], [88, 14]];
  cb.enemies.forEach((e, k) => {
    let [f, sd] = spots[k];
    while (f > 24 && blocked(h.x + ux * f + px * sd, h.y + uy * f + py * sd, 6)) f -= 6;      // clear of the pillars and walls
    Object.assign(e, { x: h.x + ux * f + px * sd, y: h.y + uy * f + py * sd, hp: 1e6, max: 1e6, nextSwing: 1e12, face: [-ux, -uy] });
  });
  if ($('artSurge').checked) cb.gauge = 3;
  cbCastArt(a); if (a.id === 'forge-titan') ttShows();
  if (a.recast) cbAt(cb.g + 1400, () => { if (cb.recast[a.id]) cbCastArt(a); });
  artShow.next = cb.g + (a.whole ? a.lasts_s * ($('artSurge').checked ? 1500 : 1000) + 1500 : a.lasts_s ? Math.min(7000, a.lasts_s * 1000 + 1000) : 4200);          // (whole: its end is worth seeing, too)
}
function artShowFrame(dt) {
  const [st0, a] = artFind(state.art), w = $('artWeapon').value, st = st0 === 'any' ? STANCE[w] : st0;
  const outer = [cb, cbCtx, cbEnv];
  cbEnv = { stance: st, weapon: w, foe: $('artFoe').value, log: 'artLog' }; cbCtx = artCtx;
  const key = `${state.art}|${w}|${cbEnv.foe}|${$('artSurge').checked}`;
  if (artShow.key !== key) { artShow.key = key; cb = null; cbReset(); if (st0 === 'any') cbFetches('story'); artShow.cb = cb; artShow.next = 300; artShow.n = 0; cbLog(`—— ${a.name} ——`); }
  cb = artShow.cb;
  try {
    if (cb.g >= artShow.next) artShowCast(a);
    cbFrame(dt);
    cbDraw();
    $('artInfo').textContent = `Cast ${artShow.n}, facing ${cb.hero.face.replace('-', ' ')}. The foes never fall here.`;
  } finally { [cb, cbCtx, cbEnv] = outer; }
}
