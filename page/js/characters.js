// Keeper of the Light preview page: the Characters tab: everyone in the game in one roster, each playing live from
// its own sheet. Pick one for every animation it has, from every side.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

// One description per character: its sheet (a path, or a function of the controls for the heroes), frame size and
// anchor (its feet), its directions in sheet-row order, its animations {name: [first row, frames, ms, other sheet?, first drawing in the row?]}
// (row = first row + the direction's index) and which direction looks at the viewer.
let ROSTER = [];                                     // [[group title, [entry]]]
let charC = null;                                    // the compass of the one that is picked (ui.js)
const charView = { e: null, cards: [], anim: 'idle', filter: 'all', find: '' };
const REGION_NAME = { wickhaven: 'Wickhaven', mossback: 'Mossback Hills', saltmere: 'Saltmere', frostpeak: 'Frostpeak',
                      embermines: 'The Ember Mines', sylvanreach: 'Sylvanreach', aldric: 'Aldric' };
// round the compass from the viewer, whatever the sheet calls its directions
const COMPASS = ['down', 'down-right', 'right', 'up-right', 'up', 'up-left', 'left', 'down-left'];
const COMPASS_ALIAS = { south: 'down', 'south-east': 'down-right', east: 'right', 'north-east': 'up-right', north: 'up',
                        'north-west': 'up-left', west: 'left', 'south-west': 'down-left' };
const compassOf = d => COMPASS.indexOf(COMPASS_ALIAS[d] || d);
const ONE_SHOT = /death|dissolve|knockdown|hurt|cleansed|break|crumble|build|rise|shake|drop|spent|burn|burst/;

const about = (name, text) => text.replace(name + ': ', '').replace(/^./, c => c.toUpperCase());      // its name is over it already
const brief = text => (text.match(/^.{40,}?[.!:;](?= |$)/) || [text])[0].replace(/[:;]$/, '.');        // the Foes tab tells the rest

function buildRoster(D) {
  const G = [], add = (title, list) => { if (list.length) G.push([title, list]); };
  const heroAnims = Object.fromEntries(ACTIONS.map(([a, n, ms, [block, first]]) => [a, [block * HERO_DIRS.length, n, ms, null, first]])), heroTitles = Object.fromEntries(ACTIONS.map(([a, , , , title]) => [a, title]));
  add('Heroes', [['Lio', 'male'], ['Lia', 'female']].map(([name, face]) => ({
    key: 'hero-' + face, name, sub: 'The Keeper of the Light', fw: W, fh: H, ax: AX, ay: AY, dirs: HERO_DIRS, front: 'down',
    sheet: () => `hero/full/${face}-${$('rank').value.toLowerCase()}.png`, anims: heroAnims, titles: heroTitles,
    info: 'A Knight, at the rank picked above. The Hero tab has him with any weapon, hair and rank power.' })));
  const cast = D.cast || { companions: [], people: [] };
  const shades = p => { const c = Object.values(BOSSES).find(B => B.cleansed?.sheet === p.sheet)?.cleansed; return c?.dry ?? c?.feet ?? (p.frame[0] > 64 ? [[0, 0, p.frame[0] * 5 / 16, 4]] : null); };      // (as in cbDrawFall)
  const person = (p, sub, info) => ({ key: 'npc-' + slug(p.name), name: p.name, sub, sheet: p.sheet, fw: p.frame[0], fh: p.frame[1],
    ax: p.anchor[0], ay: p.anchor[1], dirs: p.dirs, front: 'down', anims: p.anims, info, feet: shades(p) });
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
    return { key: 'shadow-' + k, name: F && F.name ? titled(F.name) : titled(k), sub: foeTame(k) ? 'Creature' : F ? F.arch : 'Shadow', tame: foeTame(k), sheet: S.sheet, fw: S.cell, fh: S.cell,
      ax: S.anchor[0], ay: S.anchor[1], dirs: S.dirs, front: 'down', anims: S.anims, foe: card ? k : null,
      info: card ? `${brief(card.look)} <i>Found in ${card.where}.</i>` : '' };
  });
  add('Creatures round the town', shadows.filter(s => s.tame));
  add('Shadows', shadows.filter(s => !s.tame));
  add('Practice foes', [['orc', 'Practice Orc'], ['orc-big', 'Big Orc']].map(([s, name]) => ({
    key: 'npc-' + s, name, sub: 'The temple arena', sheet: `enemies/${s}.png`, fw: ORC.cell, fh: ORC.cell, ax: ORC.ax, ay: ORC.ay,
    dirs: ORC.dirs, front: 'down', anims: Object.fromEntries(Object.entries(ORC.anims).map(([a, [b, n, ms]]) => [a, [b * 8, n, ms]])),
    info: 'The orcs of the Combat tab\'s temple arena.' })));
  add('Bosses', Object.entries(D.bosses || {}).sort((p, q) => p[1].chapter - q[1].chapter).map(([k, b]) => {
    const B = BOSSES[k];
    return { key: 'boss-' + k, name: b.name, sub: `Chapter ${b.chapter}`, sheet: b.sheet, fw: b.cell, fh: b.cell, ax: b.anchor[0], ay: b.anchor[1],
      dirs: b.dirs, front: 'south', anims: B && B.veto ? hvSorted(b.anims) : b.anims, foe: B ? k : null, top: b.top, shadowL: b.shadowL, shadowW: b.shadowW, low: B && B.low, ahead: B && B.ahead, under: B && B.under, seat: B && B.sea && SG_PIC.rock, night: B && B.burden, hole: B && B.mire, feet: B && (B.winter || B.watch || B.duel || B.desert || B.forge || B.lava || B.council || B.crowd || B.square || B.wattle || B.library || B.burden || B.party || B.thousand || B.rampart || B.veto || B.bargain || B.throne) && [[0, 0, b.shadowW, b.shadowW * 0.3]], info: B && B.look ? `${brief(about(b.name, B.look))}${B.where ? ` <i>${B.where}.</i>` : ''}` : '' };
  }));
  add('Summons', [ttCard(), ...Object.entries(ARTS.summons || {}).map(([k, s]) => ({
    key: 'summon-' + k, name: s.title || titled(k), sub: 'Summoned by a Light Art', sheet: FX(s.sheet), fw: s.frame[0], fh: s.frame[1],
    ax: s.anchor[0], ay: s.anchor[1], dirs: s.directions, front: 'down',
    anims: Object.fromEntries(s.actions.map(a => [a.action, [a.first_row, a.frames, 110]])), info: '' }))]);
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

const charCol = ([, n, ms], anim, t) => ONE_SHOT.test(anim) ? Math.min(n - 1, Math.floor((t % (n * ms + 700)) / ms)) : Math.floor(t / ms) % n;
const charShadow = (ctx, e, anim, dir, t, x, y) => e.feet ? e.feet.forEach(([ox, oy, ...r]) => groundShadow(ctx, x, y, ...r, ox, oy)) : groundShadow(ctx, x, y, ...(e.shadowL ? beastShadow(e, 90 - 45 * compassOf(dir), anim, charCol(e.anims[anim] || e.anims.idle, anim, t)) : []));
// one frame of a character: its feet at (x, y)
function drawChar(ctx, e, anim, dir, t, x, y) {
  const A = e.anims[anim] || e.anims.idle || Object.values(e.anims)[0];
  const [r0, , , other, c0 = 0] = A, col = c0 + charCol(A, anim, t);
  if (e.paints) { e.paints(ctx, anim, dir, col, x, y); return; }             // (its drawings are not in rows)
  const path = other || (typeof e.sheet === 'function' ? e.sheet() : e.sheet), im = img(path);
  if (!ready(im)) return;
  let row = r0 + Math.max(0, e.dirs.indexOf(dir));
  if ((row + 1) * e.fh > im.naturalHeight) row = r0;            // a one-direction animation (the baked deaths)
  if (e.night) { kgSees(ctx, path, col * e.fw, row * e.fh, e.fw, e.fh, x - e.ax, y - e.ay, undefined, t, null); return; }             // (one looks through him, into the Night)
  ctx.drawImage(im, col * e.fw, row * e.fh, e.fw, e.fh, Math.round(x - e.ax), Math.round(y - e.ay), e.fw, e.fh);
}
// the part of a frame worth showing: a boss's cell is drawn big for its attacks, but its figure (from `top` to its feet, up to
// 17 px under its anchor, or `under`) is often much smaller: show that, with a margin for swings, so it isn't lost in empty space.
// `least`: its size without that margin, for a small view
function charView_(e) {
  if (e.top == null) return { x: 0, y: 0, w: e.fw, h: e.fh, least: [e.fw, e.fh] };
  const tall = e.ay - e.top, y = Math.max(0, e.top - 14), y1 = Math.min(e.fh, e.ay + (e.under ?? 17));
  const half = Math.min(e.fw / 2, Math.max(30, Math.round(tall * 0.9))), x = Math.max(0, Math.round(e.ax - half)), w = Math.min(e.fw - x, Math.round(half * 2));
  return { x, y, w, h: y1 - y, least: [w / 1.2, y1 - e.top] };
}

function setupChars() {
  ROSTER = buildRoster(window.PAGE_DATA);
  charC = makeCompass('charStages', fitChars);
  const total = ROSTER.reduce((n, [, l]) => n + l.length, 0);
  $('charGroups').innerHTML = [['all', `Everyone (${total})`], ...ROSTER.map(([t, l]) => [t, `${t} (${l.length})`])].map(([v, l]) => chip(['g', v], l, v === charView.filter)).join('');
  $('charGroups').onclick = ev => { const b = ev.target.closest('[data-g]'); if (b) { charView.filter = b.dataset.g; drawRoster(); } };
  $('charSearch').oninput = () => { charView.find = $('charSearch').value.trim().toLowerCase(); drawRoster(); };
  $('roster').onclick = ev => {
    const b = ev.target.closest('[data-key]');
    if (!b) return;
    selectChar(b.dataset.key);
    if (getComputedStyle(document.querySelector('.detail')).position !== 'sticky')      // it is out of sight up there
      window.scrollTo({ top: 0, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  };
  $('charHead').onclick = ev => { const b = ev.target.closest('[data-foe]'); if (b) { showTab('foes'); selectFoe(b.dataset.foe); } };
  $('charAnims').onclick = ev => {
    const b = ev.target.closest('[data-a]');
    if (!b) return;
    charView.anim = b.dataset.a; state.t0 = state.clock;
    document.querySelectorAll('#charAnims button').forEach(q => q.classList.toggle('on', q === b));
  };
  drawRoster();
  selectChar(charFind(state.char) ? state.char : ROSTER[0][1][0].key);
}
function drawRoster() {
  document.querySelectorAll('#charGroups button').forEach(b => b.classList.toggle('on', b.dataset.g === charView.filter));
  const box = $('roster');
  box.innerHTML = ''; charView.cards = [];
  const seen = new IntersectionObserver(es => es.forEach(x => { x.target.card.visible = x.isIntersecting; }));
  for (const [title, list] of ROSTER) {
    if (charView.filter !== 'all' && charView.filter !== title) continue;
    const show = list.filter(e => !charView.find || (e.name + ' ' + e.sub + ' ' + title).toLowerCase().includes(charView.find));
    if (!show.length) continue;
    const tall = list.some(e => charView_(e).h > 80);                     // the bosses get larger cards
    box.insertAdjacentHTML('beforeend', `<h3>${title} (${show.length})</h3><div class="roster${tall ? ' tall' : ''}">` +
      show.map(e => `<button type="button" class="who${e === charView.e ? ' on' : ''}" data-key="${e.key}"><canvas></canvas><b>${e.name}</b><small>${e.sub}</small></button>`).join('') + '</div>');
    box.lastElementChild.querySelectorAll('canvas').forEach((c, i) => {
      const card = c.card = { e: show[i], c, ctx: c.getContext('2d'), high: tall ? 140 : 112, visible: false, phase: hash01(charView.cards.length) * 2000 };
      seen.observe(c);
      charView.cards.push(card);
    });
  }
  if (!charView.cards.length) box.innerHTML = '<p>No one by that name.</p>';
  fitRoster();
}
// who it is, over the views; what there is to say of them comes last, where its length moves nothing
const charHead = e => `<h2>${e.name}</h2><div class="from">${e.sub}</div>${e.foe ? chip(['foe', e.foe], e.key.startsWith('npc-') ? 'Fight the boss' : 'Fight') : ''}`;
const charAbout = e => `${e.info ? `<p>${e.info}</p>` : ''}<div class="tags"><span>${(typeof e.sheet === 'function' ? e.sheet() : e.sheet).replace('fx/../', '')}</span><span>${e.fw} x ${e.fh} px</span></div>`;
function selectChar(key) {
  const e = charFind(key);
  if (!e) return;
  state.char = key; charView.e = e;
  for (const [, , , sheet] of Object.values(e.anims)) if (sheet) img(sheet);   // now, or an animation starts on an empty stage
  document.querySelectorAll('#roster .who').forEach(b => b.classList.toggle('on', b.dataset.key === key));
  if (!e.anims[charView.anim]) charView.anim = e.anims.idle ? 'idle' : Object.keys(e.anims)[0];
  $('charHead').innerHTML = charHead(e); $('charAbout').innerHTML = charAbout(e);
  $('charAnims').innerHTML = Object.keys(e.anims).map(a => chip(['a', a], e.titles?.[a] ?? titled(a), a === charView.anim)).join('');
  $('charAnims').scrollLeft = 0;
  state.t0 = state.clock;
  fitCharViews();
  save();
}
// the same room for everyone, so picking another one moves nothing
function fitChars() {
  if (state.tab !== 'chars') return;
  if (fitChars.wide !== innerWidth) {
    const all = ROSTER.flatMap(([, l]) => l);
    fitChars.wide = innerWidth; fitChars.text = roomFor($('charHead'), all.map(charHead)) + roomFor($('charAbout'), all.map(charAbout));
  }
  fitCharViews(); fitRoster();
}
function fitCharViews() {
  if (state.tab !== 'chars') return;
  const e = charView.e, v = charView_(e);
  e.dirs.forEach(d => { charC.at[COMPASS[compassOf(d)]].dir = d; });       // what its sheet calls each view
  fitCompass(charC, rowRoom(fitChars.text + 162, 116), [v.w, v.h], v.least, e.dirs.map(d => COMPASS[compassOf(d)]));
}
function fitRoster() {
  if (state.tab !== 'chars') return;
  const wide = new Map();                                                  // a grid's cards are all as wide
  for (const card of charView.cards) {
    const grid = card.c.closest('.roster');
    if (!wide.has(grid)) wide.set(grid, grid.querySelector('.who').clientWidth - 10);
    const w = wide.get(grid), z = scaleFor(...charView_(card.e).least, w, card.high, 2);
    card.c.width = Math.ceil(w / z); card.c.height = Math.round(card.high / z);
    sizeCanvas(card.c, z); card.ctx.imageSmoothingEnabled = false;
  }
}
// one view: the floor, and the figure in the middle of it; where it has to be cut, over its head, never at its feet
function charScene(ctx, c, e, anim, dir, t, shadowT = t) {
  const v = charView_(e), x = Math.round((c.width - v.w) / 2) - v.x + e.ax, y = Math.min(Math.round((c.height - v.h) / 2), c.height - v.h) - v.y + e.ay;
  fillGround(ctx, c.width, c.height);
  if (e.seat) blit(ctx, e.seat, 7 * 76, 0, 76, 56, x - 38, y - 40); else if (!e.hole) charShadow(ctx, e, anim, dir, shadowT, x, y);        // (the Siren sits on her rock, the Bog Wyrm in its hole)
  drawChar(ctx, e, anim, dir, t, x, y);
}
function charsFrame(t) {
  const e = charView.e, A = e.anims[charView.anim];
  for (const V of compassViews(charC)) charScene(V.ctx, V.c, e, charView.anim, V.dir, t);
  $('charInfo').textContent = `${e.titles?.[charView.anim] ?? titled(charView.anim)}, drawing ${charCol(A, charView.anim, t) + 1} of ${A[1]}. ${charC.hint}`;
  for (const card of charView.cards) if (card.visible) charScene(card.ctx, card.c, card.e, 'idle', card.e.dirs.includes(card.e.front) ? card.e.front : card.e.dirs[0], state.clock + card.phase, 0);
}
