// Keeper of the Light preview page: the clock, saving where you were, tabs and start-up.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

function tick(now) {
  const dt = now - state.last; state.last = now;
  if (!$('paused').checked) state.clock += dt * +$('speed').value;
  const t = state.clock - state.t0;
  if (state.tab === 'hero') for (const s of heroSt) s.info.textContent = heroScene(s.ctx, s.dir, t);
  if (state.tab === 'chars') charsFrame(t);
  if (state.tab === 'maps') mapsFrame(state.clock);
  if (state.tab === 'foes' && foeCtx && !$('paused').checked) foeShowFrame(Math.min(dt, 50) * +$('speed').value);
  if (state.tab === 'arts' && artCtx && !$('paused').checked) artShowFrame(Math.min(dt, 50) * +$('speed').value);
  if (state.tab === 'combat' && cb) {
    if (!$('paused').checked) cbFrame(Math.min(dt, 50) * +$('speed').value);
    cbDraw();
  }
  requestAnimationFrame(tick);
}

// ---------------------------------------------------------------- remember where you were (tab, controls, scroll) across reloads
const SAVE_KEY = 'kotl-preview';
const SAVED_IDS = ['face', 'hair', 'rank', 'zoom', 'speed', 'ground', 'weapon', 'aura', 'power', 'shots', 'dummyOn',
                   'artWeapon', 'artFoe', 'artSurge', 'cbClass', 'cbWeapon', 'cbFeel', 'cbFoe', 'cbSwings', 'cbFast',
                   'mapTime', 'mapPeople', 'mapFoes', 'mapNames', 'mapDark', 'mapWeather', 'mapBlocks'];
const TABS = ['chars', 'maps', 'hero', 'arts', 'combat', 'foes', 'gallery'];
let saved = {};
try { saved = JSON.parse(localStorage.getItem(SAVE_KEY)) || {}; } catch (e) { saved = {}; }
saved.controls = saved.controls || {}; saved.scroll = saved.scroll || {};
function save() {
  for (const id of SAVED_IDS) { const el = $(id); if (el) saved.controls[id] = el.type === 'checkbox' ? el.checked : el.value; }
  Object.assign(saved, { tab: state.tab, action: state.action, art: state.art, foe: state.foe, char: state.char, map: state.map });
  saved.scroll[state.tab] = window.scrollY;
  try { localStorage.setItem(SAVE_KEY, JSON.stringify(saved)); } catch (e) { /* private mode: just don't remember */ }
}
function restore(id) {                                   // put a saved value back if the control still offers it
  const el = $(id), v = saved.controls[id];
  if (!el || v === undefined) return;
  if (el.type === 'checkbox') el.checked = v;
  else if (el.tagName !== 'SELECT' || [...el.options].some(o => o.value === v)) el.value = v;
}
function showTab(tab) {
  if (showTab.done && state.tab !== tab) saved.scroll[state.tab] = window.scrollY;
  showTab.done = true;
  state.tab = tab;
  document.querySelectorAll('nav button').forEach(x => x.classList.toggle('on', x.dataset.tab === tab));
  document.querySelectorAll('.tab').forEach(x => x.classList.toggle('on', x.id === 'tab-' + tab));
  $('common').style.display = tab === 'gallery' ? 'none' : 'flex';
  document.querySelectorAll('#common [data-not]').forEach(l => { l.style.visibility = l.dataset.not.split(' ').includes(tab) ? 'hidden' : ''; });   // hidden in place: nothing slides
  state.t0 = state.clock;
  history.replaceState(null, '', '#' + tab);
  window.scrollTo(0, saved.scroll[tab] || 0);
  save();
}

async function main() {
  // the catalogues come in a static script (art/previews/page-data.js), so this page needs no server
  const D = window.PAGE_DATA;
  if (!D) throw new Error('art/previews/page-data.js is missing: rebuild the art (python3 build.py arts)');
  [ARTS, PROJ, SPAWN] = [D.arts, D.projectiles, D.spawns];
  VFX = D.vfx ? D.vfx.effects : {};
  SHADOWS = D.shadows || {};
  if (!Object.keys(SHADOWS).length) for (const k of Object.keys(SHADOW_GROUPS)) $('cbFoe').querySelector(`[value=${k}]`).remove();
  for (const [k, b] of Object.entries(D.bosses || {})) if (BOSS_FIGHT[k]) BOSSES[k] = { ...b, ...BOSS_FIGHT[k], ax: b.anchor[0], ay: b.anchor[1] };
  for (const [k, F] of Object.entries(BOSS_FIGHT)) if (F.art && D.bosses && D.bosses[F.art]) {   // the same knight again: his sheet, this fight
    const b = D.bosses[F.art]; BOSSES[k] = { ...b, ...F, ax: b.anchor[0], ay: b.anchor[1] };
  }
  gbCheckSigs();
  {                                                  // the later regions' shadows carry their own Foes card
    const base = F => ({ Rusher: ['Bite', 'its eyes flare; a short lunge', F.bite && F.bite.dmg, 'Step as it lunges, or keep moving'],
      Brute: ['Slam', 'a red circle in front of it', F.slam && F.slam.dmg, 'walk out of the circle, then punish the recovery'],
      Shooter: ['Shadow bolt', 'the bolt glows in it (0.5 s)', F.spit && F.spit.dmg, 'side-step the bolt, then chase it down'],
      Caster: ['Burst', 'it sinks; a red circle under you', F.burst && F.burst.dmg, 'leave the circle'],
      Swarm: ['Dive', 'none: they are weak', F.peck && F.peck.dmg, 'kill them fast; sweeping Arts take the flock'] })[F.arch];
    const cards = Object.entries(SHADOW_FIGHT).filter(([k, F]) => F.card && SHADOWS[k]).map(([k, F]) => {
      const [n, tell, dmg, beat] = base(F), A = F.ability;
      return { id: k, group: k === 'dusk-hare' || F.fly ? [[k], [k], [k], [k]] : [[k], [k]], where: F.card.where, look: F.card.look,
        moves: [[n, tell, String(dmg), beat], [A.name, A.tell, A.hits, A.beat]] };
    });
    FOES.splice(FOES.findIndex(f => f.boss), 0, ...cards);
  }
  for (const [k, B] of Object.entries(BOSSES).sort((p, q) => p[1].chapter - q[1].chapter)) if (B.abilities) {    // the data bosses
    $('cbFoe').insertAdjacentHTML('beforeend', `<option value="${k}">boss: ${B.name} (Ch ${B.chapter})</option>`);
    FOES.push({ id: k, boss: true, where: B.where, look: B.look, moves: B.abilities.map(A => [A.name, A.tell, A.hits ?? String(A.dmg), A.beat]) });
  }
  fillSelect($('hair'), [['Hair', [...HAIRS.map(h => [h, h]), ['none', 'bald']]]], 'short');
  fillSelect($('rank'), [['Rank', RANKS.map(r => [r, r])]], 'Torch');
  fillSelect($('weapon'), CLASSES.map(([l, , ws]) => [l, ws.map(w => [w, pretty(w)])]), 'broadsword');
  for (const id of ['face', 'hair', 'rank', 'zoom', 'speed', 'ground', 'weapon', 'aura', 'power', 'shots', 'dummyOn', 'cbFeel', 'cbFoe', 'cbSwings', 'cbFast']) restore(id);
  if (ACTIONS.some(([a]) => a === saved.action)) state.action = saved.action;
  if (saved.art && artFind(saved.art)) state.art = saved.art;
  $('face').onchange = () => { $('hair').value = $('face').value === 'male' ? 'short' : 'long'; };
  $('actions').innerHTML = ACTIONS.map(([a]) => `<button class="chip${a === state.action ? ' on' : ''}" data-a="${a}">${a.replace('_', ' ')}</button>`).join('');
  $('actions').onclick = e => { const a = e.target.dataset.a; if (!a) return; state.action = a; state.t0 = state.clock;
    document.querySelectorAll('#actions .chip').forEach(b => b.classList.toggle('on', b.dataset.a === a)); };
  document.querySelectorAll('nav button').forEach(b => b.onclick = () => showTab(b.dataset.tab));
  $('zoom').oninput = () => { rebuild(); setupCombat(); setupArtCanvas(); setupFoes(); if (charView.key) selectChar(charView.key, false); if (mapView.id) selectMap(mapView.id); };
  $('weapon').onchange = () => { state.t0 = state.clock; };
  rebuild();
  setupArts();
  restore('artWeapon'); restore('artFoe'); restore('artSurge');
  setupArtCanvas();
  if (saved.foe) state.foe = saved.foe;
  setupFoes();
  restore('foeLio'); restore('foeClass');
  if (saved.char) state.char = saved.char;
  if (saved.map) state.map = saved.map;
  setupChars();
  setupMaps();
  setupGallery();
  setupCombat();
  if (saved.controls.cbClass && saved.controls.cbClass !== $('cbClass').value && ARTS.moves[saved.controls.cbClass]) {
    $('cbClass').value = saved.controls.cbClass; cbClassChanged();
  }
  restore('cbWeapon');
  $('cbFoe').onchange = () => { cbReset(); cbLog(`—— ${BOSSES[cbFoe()] ? BOSSES[cbFoe()].name : $('cbFoe').selectedOptions[0].textContent} ——`); };
  // events that change a control, the action or the Art all end in a save; so do scrolling and leaving
  document.addEventListener('change', save); document.addEventListener('input', save);
  document.addEventListener('click', () => setTimeout(save));
  let scrollT = 0; window.addEventListener('scroll', () => { clearTimeout(scrollT); scrollT = setTimeout(save, 200); });
  window.addEventListener('pagehide', save);
  window.addEventListener('hashchange', () => { const h = location.hash.slice(1); if (TABS.includes(h) && h !== state.tab) showTab(h); });
  history.scrollRestoration = 'manual';
  const fromHash = location.hash.slice(1);
  showTab(TABS.includes(fromHash) ? fromHash : TABS.includes(saved.tab) ? saved.tab : 'chars');
  requestAnimationFrame(tick);
}
main().catch(e => { document.querySelector('main').insertAdjacentHTML('afterbegin', `<p style="color:#f88">Could not start: ${e}</p>`); })
  .then(() => { document.querySelector('main').style.visibility = ''; });
