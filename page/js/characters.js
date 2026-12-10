// Keeper of the Light preview page: the Characters tab: everyone in the game in one roster, each playing live from
// its own sheet. Click one for every animation it has, in every direction it faces.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

// One description per character: its sheet (a path, or a function of the controls for the heroes), frame size and
// anchor (its feet), its directions in sheet-row order, its animations {name: [first row, frames, ms, other sheet?]}
// (row = first row + the direction's index) and which direction looks at the viewer.
let ROSTER = [];                                     // [[group title, [entry]]]
const charView = { key: null, cards: [], stages: [], anim: 'idle', filter: 'all', find: '' };
const REGION_NAME = { wickhaven: 'Wickhaven', mossback: 'Mossback Hills', saltmere: 'Saltmere', frostpeak: 'Frostpeak',
                      embermines: 'The Ember Mines', sylvanreach: 'Sylvanreach', aldric: 'Aldric' };
// round the compass from the viewer, whatever the sheet calls its directions
const COMPASS = ['down', 'down-right', 'right', 'up-right', 'up', 'up-left', 'left', 'down-left'];
const COMPASS_ALIAS = { south: 'down', 'south-east': 'down-right', east: 'right', 'north-east': 'up-right', north: 'up',
                        'north-west': 'up-left', west: 'left', 'south-west': 'down-left' };
const compassOf = d => COMPASS.indexOf(COMPASS_ALIAS[d] || d);
const ONE_SHOT = /death|dissolve|knockdown|hurt|cleansed|break|crumble|build|rise/;
const slug = s => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const titled = s => s.replace(/[-_]/g, ' ').replace(/^./, c => c.toUpperCase());

function buildRoster(D) {
  const G = [], add = (title, list) => { if (list.length) G.push([title, list]); };
  const heroAnims = Object.fromEntries(ACTIONS.map(([a, n, ms], i) => [a, [i * HERO_DIRS.length, n, ms]]));
  add('Heroes', [['Lio', 'male'], ['Lia', 'female']].map(([name, face]) => ({
    key: 'hero-' + face, name, sub: 'The Keeper of the Light', fw: W, fh: H, ax: AX, ay: AY, dirs: HERO_DIRS, front: 'down',
    sheet: () => `hero/full/${face}-${$('rank').value.toLowerCase()}.png`, anims: heroAnims,
    info: 'Shown at the rank picked above. The Hero tab builds him layer by layer, with any weapon, aura and rank power.' })));
  const cast = D.cast || { companions: [], people: [] };
  const person = (p, sub, info) => ({ key: 'npc-' + slug(p.name), name: p.name, sub, sheet: p.sheet, fw: p.frame[0], fh: p.frame[1],
    ax: p.anchor[0], ay: p.anchor[1], dirs: p.dirs, front: 'down', anims: p.anims, info });
  add('Companions', cast.companions.map(p => person(p, 'Companion', 'Fights at Lio\'s side.')));
  const regions = [...Object.keys(REGION_NAME), ...new Set(cast.people.map(p => p.region).filter(r => r !== 'cleansed' && !REGION_NAME[r]))];
  for (const r of regions) {
    add(`Folk · ${REGION_NAME[r] || titled(r)}`, cast.people.filter(p => p.region === r).map(p => person(p, REGION_NAME[r] || titled(r), mapsWith(p.name))));
  }
  const cleansedFrom = {};                           // which boss each cleansed creature was
  for (const [k, B] of Object.entries(BOSSES)) if (B.cleansed && B.cleansed.sheet) cleansedFrom[B.cleansed.sheet] = k;
  add('Cleansed creatures', cast.people.filter(p => p.region === 'cleansed').map(p => {
    const k = cleansedFrom[p.sheet], e = person(p, k ? `Was ${BOSSES[k].name}` : 'Cleansed', k ? `What is left when ${BOSSES[k].name} (Chapter ${BOSSES[k].chapter}) is beaten: ${BOSSES[k].cleansed.who}.` : '');
    if (k) e.foe = k;
    return e;
  }));
  const shadows = Object.entries(SHADOWS).map(([k, S]) => {
    const F = SHADOW_FIGHT[k], card = FOES.find(f => f.id === k);
    return { key: 'shadow-' + k, name: F && F.name ? titled(F.name) : titled(k), sub: F ? F.arch : 'Shadow', sheet: S.sheet, fw: S.cell, fh: S.cell,
      ax: S.anchor[0], ay: S.anchor[1], dirs: S.dirs, front: 'down', anims: S.anims, foe: card ? k : null,
      info: card ? `${card.look} <i>Found in ${card.where}.</i>` : '' };
  });
  add('Shadows', shadows);
  add('Practice foes', [['orc', 'Practice Orc'], ['orc-big', 'Big Orc']].map(([s, name]) => ({
    key: 'npc-' + s, name, sub: 'The temple arena', sheet: `enemies/${s}.png`, fw: ORC.cell, fh: ORC.cell, ax: ORC.ax, ay: ORC.ay,
    dirs: ORC.dirs, front: 'down', anims: Object.fromEntries(Object.entries(ORC.anims).map(([a, [b, n, ms]]) => [a, [b * 8, n, ms]])),
    info: 'The orcs of the Combat tab\'s temple arena.' })));
  add('Bosses', Object.entries(D.bosses || {}).sort((p, q) => p[1].chapter - q[1].chapter).map(([k, b]) => {
    const B = BOSSES[k];
    return { key: 'boss-' + k, name: b.name, sub: `Chapter ${b.chapter}`, sheet: b.sheet, fw: b.cell, fh: b.cell, ax: b.anchor[0], ay: b.anchor[1],
      dirs: b.dirs, front: 'south', anims: b.anims, foe: B ? k : null, info: B && B.look ? `${B.look}${B.where ? ` <i>${B.where}.</i>` : ''}` : '' };
  }));
  add('Summons', Object.entries(ARTS.summons || {}).map(([k, s]) => ({
    key: 'summon-' + k, name: s.title || titled(k), sub: 'Summoned by a Light Art', sheet: FX(s.sheet), fw: s.frame[0], fh: s.frame[1],
    ax: s.anchor[0], ay: s.anchor[1], dirs: s.directions, front: 'down',
    anims: Object.fromEntries(s.actions.map(a => [a.action, [a.first_row, a.frames, 110]])), info: '' })));
  const R = D.maps && D.maps.react && D.maps.react.rooster;
  if (R) add('Critters', [{ key: 'critter-rooster', name: 'Rooster', sub: "Mae's yard", sheet: R.sheet, fw: R.cell, fh: R.cell, ax: R.cell / 2, ay: R.cell - 4,
    dirs: R.dirs, front: 'down', anims: { idle: [R.idle, 6, 160], walk: [R.walk, 6, 110] }, info: 'It runs from Lio when he comes close.' }]);
  return G;
}
// the maps a person stands in
function mapsWith(name) {
  const M = window.PAGE_DATA.maps;
  if (!M) return '';
  const where = M.areas.filter(a => M.data[a.id] && (M.data[a.id].people || []).some(p => p.name === name)).map(a => a.name);
  return where.length ? `Stands in ${where.join(', ')} (Maps tab).` : '';
}
const charFind = key => { for (const [, l] of ROSTER) { const e = l.find(q => q.key === key); if (e) return e; } return null; };

// one frame of a character: its feet at (x, y)
function drawChar(ctx, e, anim, dir, t, x, y) {
  const A = e.anims[anim] || e.anims.idle || Object.values(e.anims)[0];
  const [r0, n, ms, other] = A;
  const im = img(other || (typeof e.sheet === 'function' ? e.sheet() : e.sheet));
  if (!ready(im)) return;
  let row = r0 + Math.max(0, e.dirs.indexOf(dir));
  if ((row + 1) * e.fh > im.naturalHeight) row = r0;            // a one-direction animation (the baked deaths)
  const f = ONE_SHOT.test(anim) ? Math.min(n - 1, Math.floor((t % (n * ms + 700)) / ms)) : Math.floor(t / ms) % n;
  ctx.drawImage(im, f * e.fw, row * e.fh, e.fw, e.fh, Math.round(x - e.ax), Math.round(y - e.ay), e.fw, e.fh);
}
// the backdrop the Ground control picks, for a canvas of any size
function fillGround(ctx, w, h) {
  const g = $('ground').value;
  if (g.startsWith('temple')) {
    const im = img(`arena/${g === 'temple' ? 'temple' : 'temple-dusk'}.png`);
    if (ready(im)) { for (let y = 0; y < h; y += 96) for (let x = 0; x < w; x += 96) ctx.drawImage(im, 64, 112, 96, 96, x, y, 96, 96); return; }
  }
  ctx.fillStyle = g === 'grass' ? '#627c54' : g === 'dark' ? '#2c2436' : '#c8d0c4';
  ctx.fillRect(0, 0, w, h);
}
const cardZoom = e => e.fh <= 72 ? 2 : 1;

function setupChars() {
  ROSTER = buildRoster(window.PAGE_DATA);
  const total = ROSTER.reduce((n, [, l]) => n + l.length, 0);
  $('charGroups').innerHTML = [['all', `Everyone (${total})`], ...ROSTER.map(([t, l]) => [t, `${t} (${l.length})`])]
    .map(([v, l]) => `<button class="chip${v === charView.filter ? ' on' : ''}" data-g="${v}">${l}</button>`).join('');
  $('charGroups').onclick = ev => { const g = ev.target.dataset.g; if (!g) return; charView.filter = g; drawRoster(); };
  $('charSearch').oninput = () => { charView.find = $('charSearch').value.trim().toLowerCase(); drawRoster(); };
  drawRoster();
  selectChar(charFind(state.char) ? state.char : ROSTER[0][1][0].key, false);
}
function drawRoster() {
  document.querySelectorAll('#charGroups .chip').forEach(b => b.classList.toggle('on', b.dataset.g === charView.filter));
  const box = $('roster'); box.innerHTML = ''; charView.cards = [];
  const seen = new IntersectionObserver(es => es.forEach(x => { x.target.card.visible = x.isIntersecting; }));
  for (const [title, list] of ROSTER) {
    if (charView.filter !== 'all' && charView.filter !== title) continue;
    const show = list.filter(e => !charView.find || (e.name + ' ' + e.sub + ' ' + title).toLowerCase().includes(charView.find));
    if (!show.length) continue;
    const h = document.createElement('h3'); h.textContent = `${title} · ${show.length}`; box.appendChild(h);
    const grid = document.createElement('div'); grid.className = 'roster'; box.appendChild(grid);
    for (const e of show) {
      const b = document.createElement('button'), cv = document.createElement('canvas'), z = cardZoom(e);
      b.className = 'who' + (e.key === charView.key ? ' on' : ''); b.dataset.key = e.key;
      cv.width = e.fw; cv.height = e.fh; cv.style.width = e.fw * z + 'px'; cv.style.height = e.fh * z + 'px';
      b.appendChild(cv);
      b.insertAdjacentHTML('beforeend', `<b>${e.name}</b><small>${e.sub}</small>`);
      b.onclick = () => { selectChar(e.key); window.scrollTo({ top: 0, behavior: 'smooth' }); };
      grid.appendChild(b);
      const card = { e, ctx: cv.getContext('2d'), visible: false, phase: hash01(charView.cards.length) * 2000 };
      card.ctx.imageSmoothingEnabled = false; cv.card = card; seen.observe(cv);
      charView.cards.push(card);
    }
  }
  if (!charView.cards.length) box.innerHTML = '<p class="note">No one by that name.</p>';
}
function selectChar(key, toTop = true) {
  const e = charFind(key);
  if (!e) return;
  state.char = key; charView.key = key;
  document.querySelectorAll('#roster .who').forEach(b => b.classList.toggle('on', b.dataset.key === key));
  if (!e.anims[charView.anim]) charView.anim = e.anims.idle ? 'idle' : Object.keys(e.anims)[0];
  const group = ROSTER.find(([, l]) => l.includes(e))[0];
  const foeLabel = e.foe && BOSSES[e.foe] && !e.key.startsWith('boss-') ? `Fight ${BOSSES[e.foe].name}, what it was (Foes tab)` : 'Fight it (Foes tab)';
  const links = [e.foe ? `<button class="chip" data-go="foe:${e.foe}">${foeLabel}</button>` : ''];
  $('charCard').innerHTML = `<h2>${e.name}</h2><div class="from">${group} · ${e.sub}</div>${e.info ? `<p>${e.info}</p>` : ''}` +
    `<div class="tags"><span>${e.fw}×${e.fh} frames</span><span>${e.dirs.length} direction${e.dirs.length > 1 ? 's' : ''}</span><span>${Object.keys(e.anims).length} animations</span>` +
    `<span>${typeof e.sheet === 'function' ? 'hero/full/…' : e.sheet}</span></div>` + (links.join('') ? `<div class="bar" style="margin:8px 0 0">${links.join('')}</div>` : '');
  $('charCard').onclick = ev => { const g = ev.target.dataset.go; if (g && g.startsWith('foe:')) { showTab('foes'); selectFoe(g.slice(4)); } };
  $('charAnims').innerHTML = Object.keys(e.anims).map(a => `<button class="chip${a === charView.anim ? ' on' : ''}" data-a="${a}">${titled(a)} <small>${e.anims[a][1]}</small></button>`).join('');
  $('charAnims').onclick = ev => { const a = ev.target.closest('[data-a]'); if (!a) return; charView.anim = a.dataset.a; state.t0 = state.clock;
    document.querySelectorAll('#charAnims .chip').forEach(b => b.classList.toggle('on', b.dataset.a === charView.anim)); };
  const z = Math.max(1, Math.min(+$('zoom').value, Math.floor(320 / e.fh)));
  const dirs = [...e.dirs].sort((p, q) => compassOf(p) - compassOf(q));
  $('charStages').innerHTML = ''; charView.stages = [];
  for (const d of dirs) {
    const st = document.createElement('div'), cv = document.createElement('canvas');
    st.className = 'stage';
    st.innerHTML = `<div class="cap"><span>${COMPASS_ALIAS[d] || d}</span><span></span></div>`;
    cv.width = e.fw; cv.height = e.fh; cv.style.width = e.fw * z + 'px'; cv.style.height = e.fh * z + 'px';
    st.appendChild(cv); $('charStages').appendChild(st);
    const ctx = cv.getContext('2d'); ctx.imageSmoothingEnabled = false;
    charView.stages.push({ ctx, dir: d, info: st.querySelector('.cap span:last-child') });
  }
  state.t0 = state.clock;
  if (toTop) save();
}
function charsFrame(t) {
  const e = charFind(charView.key);
  if (e) for (const s of charView.stages) {
    s.ctx.clearRect(0, 0, e.fw, e.fh); fillGround(s.ctx, e.fw, e.fh);
    groundShadow(s.ctx, e.ax, e.ay);
    drawChar(s.ctx, e, charView.anim, s.dir, t, e.ax, e.ay);
    const A = e.anims[charView.anim] || e.anims.idle;
    s.info.textContent = `${Math.floor(t / A[2]) % A[1] + 1}/${A[1]}`;
  }
  for (const c of charView.cards) {
    if (!c.visible) continue;
    const e = c.e;
    c.ctx.clearRect(0, 0, e.fw, e.fh); fillGround(c.ctx, e.fw, e.fh);
    groundShadow(c.ctx, e.ax, e.ay);
    drawChar(c.ctx, e, 'idle', e.dirs.includes(e.front) ? e.front : e.dirs[0], state.clock + c.phase, e.ax, e.ay);
  }
}
