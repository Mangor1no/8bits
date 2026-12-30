// Keeper of the Light preview page: the clock, saving where you were, the tabs and the start.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

// a fight that trips over itself is reported in the console and starts over. It must never stop the page: once an error in one stood here for good, the clock with it
function trips(x) {
  (window.reportError ?? console.error)(x);
  if (performance.now() - (trips.at ?? -1e9) < 1000) return;
  trips.at = performance.now();
  if (state.tab === 'foes') foeShow.key = ''; else if (state.tab === 'arts') artShow.key = ''; else if (state.tab === 'combat') cbReset();
}
function tick(now) {
  requestAnimationFrame(tick);                         // asked for first: whatever happens below, the next picture comes
  const dt = now - state.last, speed = +$('speed').value, run = !$('paused').checked, step = run ? Math.min(dt, 50) * speed : 1;
  state.last = now;
  if (run) state.clock += dt * speed;
  const t = state.clock - state.t0;
  try { tabFrame(t, run, step); } catch (x) { trips(x); }
}
function tabFrame(t, run, step) {
  if (state.tab === 'chars') charsFrame(t);
  if (state.tab === 'hero') heroFrame(t);
  if (state.tab === 'maps') mapsFrame(state.clock);
  if (state.tab === 'foes' && (run || !foeShow.key)) foeShowFrame(cbWaits(foeShow.cb, STANCE_PICK[$('foeClass').value]) ? 0 : step);      // paused, a newly picked one still shows
  if (state.tab === 'arts' && (run || !artShow.key)) artShowFrame(step);
  if (state.tab === 'combat') { if (run) cbFrame(cbWaits(cb, cbWeapon()) ? 0 : step); cbDraw(); }
}

// ---------------------------------------------------------------- remember where you were (tab, controls, scroll) across reloads
const SAVE_KEY = 'kotl-preview';
const SAVED_IDS = ['face', 'hair', 'rank', 'zoom', 'speed', 'ground', 'weapon', 'aura', 'power', 'shots', 'dummyOn',
                   'artWeapon', 'artFoe', 'artSurge', 'foeLio', 'foeClass', 'cbClass', 'cbWeapon', 'cbFeel', 'cbFoe', 'cbSwings', 'cbFast',
                   'mapTime', 'mapSky', 'mapPeople', 'mapFoes', 'mapNames', 'mapDark', 'mapWeather', 'mapBlocks'];
const TABS = ['chars', 'hero', 'arts', 'combat', 'foes', 'maps', 'gallery'];
let saved = {};
try { saved = JSON.parse(localStorage.getItem(SAVE_KEY)) || {}; } catch (e) { saved = {}; }
saved.controls = saved.controls || {}; saved.scroll = saved.scroll || {};
if (saved.controls.hair === 'none') saved.controls.hair = 'bald';      // (its name until it was a drawing of its own)
function save() {
  if (!showTab.done) return;                             // still starting: what was saved is yet to be read
  for (const id of SAVED_IDS) { const el = $(id); if (el) saved.controls[id] = el.type === 'checkbox' ? el.checked : el.value; }
  Object.assign(saved, { tab: state.tab, action: state.action, art: state.art, foe: state.foe, char: state.char, map: state.map, pictures: state.pictures });
  saved.scroll[state.tab] = window.scrollY;
  try { localStorage.setItem(SAVE_KEY, JSON.stringify(saved)); } catch (e) { /* private mode: just don't remember */ }
}
function restore(id) {                                   // put a saved value back if the control still offers it
  const el = $(id), v = saved.controls[id];
  if (!el || v === undefined) return;
  if (el.type === 'checkbox') el.checked = v;
  else if (el.tagName !== 'SELECT' || [...el.options].some(o => o.value === v)) el.value = v;
}
// what sizes the canvases of the tab that is open: when it opens, when the Zoom changes and when the window does
const FIT = { chars: fitChars, hero: fitHero, arts: fitArts, combat: fitCombat, foes: fitFoes, maps: fitMap };
const fitTab = () => { if (FIT[state.tab]) FIT[state.tab](); };
function showTab(tab) {
  const first = !showTab.done;
  if (!first && state.tab !== tab) saved.scroll[state.tab] = window.scrollY;
  showTab.done = true;
  state.tab = tab; state.t0 = state.clock;
  document.querySelectorAll('.tab').forEach(s => s.classList.toggle('on', s.id === 'tab-' + tab));
  document.querySelectorAll('[data-not]').forEach(el => { el.hidden = el.dataset.not.split(' ').includes(tab); });
  document.querySelectorAll('.tabs a').forEach(a => {
    if (a.dataset.tab !== tab) { a.removeAttribute('aria-current'); return; }
    a.setAttribute('aria-current', 'page');
    a.parentElement.scrollLeft = a.offsetLeft - a.parentElement.offsetLeft - 40;       // where the strip is too long for the screen
  });
  if (location.hash.slice(1) !== tab) history[first ? 'replaceState' : 'pushState'](null, '', '#' + tab);
  fitTab();
  if (tab === 'foes') foePick.show();
  if (tab === 'arts') artPick.show();
  window.scrollTo(0, saved.scroll[tab] || 0);
  save();
}

async function main() {
  // the catalogues come in a static script (art/previews/page-data.js), so this page needs no server
  const D = window.PAGE_DATA;
  if (STALE) return new Promise(() => {});              // the new index.html is on its way (core.js)
  if (!D) throw new Error('art/previews/page-data.js is missing: rebuild it (python3 build.py page)');
  [ARTS, PROJ, SPAWN, POINTS] = [D.arts, D.projectiles, D.spawns, D.points];
  VFX = D.vfx ? D.vfx.effects : {};
  SHADOWS = D.shadows || {}; mbLearn();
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
      if (F.folk) return { id: k, group: [...Array.from({ length: F.card.group ?? 3 }, () => [k]), ...(F.card.beside ?? []).map(o => [o])], where: F.card.where, look: F.card.look, moves: F.moves.map(m => [m.name, ...m.says]) };
      const [n, tell, dmg, beat] = base(F), A = F.ability;
      return { id: k, group: k === 'dusk-hare' || F.fly ? [[k], [k], [k], [k]] : [[k], [k]], where: F.card.where, look: F.card.look,
        moves: [[n, tell, String(dmg), beat], [A.name, A.tell, A.hits, A.beat]] };
    });
    FOES.splice(FOES.findIndex(f => f.boss), 0, ...cards);
  }
  for (const [k, B] of Object.entries(BOSSES).sort((p, q) => p[1].chapter - q[1].chapter)) if (B.abilities) {    // the data bosses
    $('cbBosses').insertAdjacentHTML('beforeend', `<option value="${k}">${B.name} (Ch ${B.chapter})</option>`);
    FOES.push({ id: k, boss: true, where: B.where, look: B.look, moves: B.abilities.map(A => [A.name, A.tell, A.hits ?? String(A.dmg), A.beat]) });
  }
  fillSelect($('hair'), [['Hair', HAIRS.map(h => [h, titled(h)])]], 'short');
  fillSelect($('rank'), [['Rank', RANKS.map(r => [r, r])]], 'Torch');
  fillSelect($('weapon'), CLASSES.map(([l, , ws]) => [l, ws.map(w => [w, titled(w)])]), 'broadsword');
  for (const id of ['face', 'hair', 'rank', 'zoom', 'speed', 'ground', 'weapon', 'aura', 'power', 'shots', 'dummyOn', 'cbFeel', 'cbFoe', 'cbSwings', 'cbFast']) restore(id);
  if (ACTIONS.some(([a]) => a === saved.action)) state.action = saved.action;
  for (const k of ['art', 'foe', 'char', 'map', 'pictures']) if (saved[k]) state[k] = saved[k];
  $('face').onchange = () => { $('hair').value = $('face').value === 'male' ? 'short' : 'long'; };
  $('rank').onchange = () => { $('charAbout').innerHTML = charAbout(charView.e); };      // it names his sheet
  $('zoom').oninput = fitTab;
  setupHero();
  setupArts();
  for (const id of ['artWeapon', 'artFoe', 'artSurge']) restore(id);
  setupFoes();
  for (const id of ['foeLio', 'foeClass']) restore(id);
  setupChars();
  setupMaps();
  setupGallery();
  setupCombat();
  if (saved.controls.cbClass && saved.controls.cbClass !== $('cbClass').value && ARTS.moves[saved.controls.cbClass]) {
    $('cbClass').value = saved.controls.cbClass; cbClassChanged();
  }
  restore('cbWeapon');
  $('cbFoe').onchange = () => { cbReset(); cbLog(`—— ${BOSSES[cbFoe()] ? BOSSES[cbFoe()].name : $('cbFoe').selectedOptions[0].textContent} ——`); };
  // Lio's look and the ground: in the row where there is room, elsewhere a menu that a click beside it closes, or Escape
  const look = $('look'), unfold = () => { look.open = ROOMY.matches; }, shut = () => { if (!ROOMY.matches) look.open = false; };
  unfold(); ROOMY.addEventListener('change', unfold);
  document.addEventListener('click', e => { if (!look.contains(e.target)) shut(); });
  look.onkeydown = e => { if (e.key === 'Escape') { shut(); look.firstElementChild.focus(); } };
  // a phone's window changes its height whenever its address bar comes and goes: that changes nothing here
  let size = '', frame = 0;
  window.addEventListener('resize', () => {
    const now = [innerWidth, devicePixelRatio, WIDE.matches && innerHeight].join();
    if (now !== size) { size = now; cancelAnimationFrame(frame); frame = requestAnimationFrame(fitTab); }
  });
  // events that change a control, the action or the Art all end in a save; so do scrolling and leaving
  document.addEventListener('change', save); document.addEventListener('input', save);
  document.addEventListener('click', () => setTimeout(save));
  let scrollT = 0; window.addEventListener('scroll', () => { clearTimeout(scrollT); scrollT = setTimeout(save, 200); });
  window.addEventListener('pagehide', save);
  window.addEventListener('hashchange', () => { const h = location.hash.slice(1); if (TABS.includes(h) && h !== state.tab) showTab(h); });
  history.scrollRestoration = 'manual';
  await STYLED;                                         // measure with this release's styles
  const fromHash = location.hash.slice(1);
  showTab(TABS.includes(fromHash) ? fromHash : TABS.includes(saved.tab) ? saved.tab : 'chars');
  requestAnimationFrame(tick);
}
main().catch(e => { document.querySelector('main').insertAdjacentHTML('afterbegin', `<p class="card">The page could not start: ${e}</p>`); })
  .then(() => STYLED).then(() => { document.querySelector('main').classList.remove('loading'); });
