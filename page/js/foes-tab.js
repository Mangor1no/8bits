// Keeper of the Light preview page: the Foes tab: the bestiary, fought live.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

// ---------------------------------------------------------------- Foes tab: the bestiary. Each shadow and boss, what it does
// and how to beat it, fought live by the Combat tab's engine: Lio stands, Steps through each attack, or fights back
const FOES = [
  { id: 'gloom-wolf', group: [['gloom-wolf'], ['gloom-wolf']], where: 'Whispering Woods, Mossback Hills',
    look: 'A fox-sized wolf of violet-black smoke with ember eyes; the first shadow Lio meets in the woods.',
    moves: [['Bite', 'its ember eyes flare (0.4 s)', 'it lunges a short way and bites: 22', 'Step as the eyes flare, or keep moving: it has to stop to bite']] },
  { id: 'shadow-crow', group: [['shadow-crow'], ['shadow-crow'], ['shadow-crow'], ['shadow-crow']], where: 'Whispering Woods',
    look: 'Black grouse gone to smoke, flying in packs. They circle Lio and drop on him one at a time; they fly over the columns.',
    moves: [['Peck', 'none: they are weak', 'a dive and a peck: 7', 'kill them fast (240 HP); sweeping Arts take the whole pack']] },
  { id: 'thorn-boar', group: [['thorn-boar']], where: 'Mossback Hills',
    look: 'A boar wrapped in black brambles, slow and heavy. Too big to be thrown or carried.',
    moves: [['Slam', 'a red circle in front of it (0.9 s)', 'a heavy slam: 55', 'walk out of the circle, then punish it while it recovers']] },
  { id: 'murk-slime', group: [['murk-slime'], ['murk-slime']], where: 'Whispering Woods, Mossback Hills',
    look: 'A slime of murk that keeps its distance: 4-5 tiles off, backing away if Lio closes in.',
    moves: [['Shadow bolt', 'the bolt glows in its mouth (0.5 s)', 'a slow bolt at where Lio is: 18', 'side-step the bolt (it is slower than Lio runs), then chase the slime down']] },
  { id: 'cinder-slime', group: [['cinder-slime']], where: 'Whispering Woods (the old burning)',
    look: 'A slime still smouldering from the burning of the woods. It hangs back, sinks into the ground and bursts up under Lio.',
    moves: [['Cinder burst', 'it sinks; a red circle opens under Lio (1.0 s) with embers rising', 'it erupts out of the circle in flames: 35', 'leave the circle; it comes up next to you and is slow to crawl away']] },
  { id: 'elite-wolf', group: [['gloom-wolf', true]], where: 'Whispering Woods (one per nest)',
    look: 'An Elite: a gloom-wolf in a violet aura, with 2.5x the HP and one special on top of its Bite.',
    moves: [['Bite', 'its ember eyes flare (0.4 s)', 'a lunge and a bite: 22', 'as the gloom-wolf'],
      ['Charge', 'a red line (1.0 s)', 'it runs the line: 40', 'step off the line; Step through it for a Perfect']] },
];
const foeShow = { cb: null, key: '' };
let foeCtx = null;
const foeName = f => f.boss ? (BOSSES[f.id] ? BOSSES[f.id].name : f.id) : (f.id === 'elite-wolf' ? 'Elite gloom-wolf' : SHADOW_FIGHT[f.id].name.replace(/^./, c => c.toUpperCase()));
function setupFoes() {
  const list = $('foelist'), have = f => f.boss ? !!BOSSES[f.id] : !!SHADOWS[f.group[0][0]];
  list.innerHTML = '';
  const arcOf = f => f.boss ? Math.ceil(BOSSES[f.id].chapter / 3) : f.arc || 1;
  const groups = [];
  for (const boss of [false, true]) for (let arc = 1; arc <= 9; arc++) groups.push([`${boss ? 'Bosses' : 'Shadows'} · Arc ${arc}`, boss, arc]);
  for (const [title, boss, arc] of groups) {
    const fs = FOES.filter(q => !!q.boss === boss && have(q) && arcOf(q) === arc).sort((p, q) => boss ? BOSSES[p.id].chapter - BOSSES[q.id].chapter : 0);
    if (!fs.length) continue;
    const h = document.createElement('h3'); h.textContent = title.toUpperCase(); list.appendChild(h);
    for (const f of fs) {
      const b = document.createElement('button');
      b.dataset.foe = f.id;
      b.innerHTML = `${foeName(f)}<small>${f.boss ? 'Ch ' + BOSSES[f.id].chapter : f.id === 'elite-wolf' ? 'Elite' : SHADOW_FIGHT[f.id].arch}</small>`;
      b.onclick = () => selectFoe(f.id);
      list.appendChild(b);
    }
  }
  const c = $('foeCanvas'); c.width = CB.W; c.height = CB.H;
  const z = Math.max(2, +$('zoom').value);
  c.style.width = CB.W * z + 'px'; c.style.height = CB.H * z + 'px';
  foeCtx = c.getContext('2d'); foeCtx.imageSmoothingEnabled = false;
  selectFoe(FOES.some(f => f.id === state.foe && have(f)) ? state.foe : FOES.find(have).id);
}
function selectFoe(id) {
  state.foe = id;
  const f = FOES.find(q => q.id === id), F = f.boss ? BOSSES[id] : SHADOW_FIGHT[f.group[0][0]];
  document.querySelectorAll('#foelist button').forEach(b => b.classList.toggle('on', b.dataset.foe === id));
  const hp = f.boss ? F.hp : Math.round(F.hp * (f.group[0][1] ? ELITE.hp : 1));
  const tags = f.boss ? [`Chapter ${F.chapter}`, `${(F.abilities || f.moves).length} abilities`, `HP ${hp}`, 'phase change at 50%', 'control lasts 0.4 s, then 2.5 s immune', `size ${BOSSES[id].cell} px`]
    : [`${f.id === 'elite-wolf' ? 'Elite ' : ''}${F.arch}`, `HP ${hp}`, `speed ${F.speed}`, ...(F.fly ? ['flies'] : []), ...(F.big ? ['big: no throws'] : [])];
  $('foecard').innerHTML = `<h2>${foeName(f)}</h2><div class="from">${f.where}</div><p>${f.look}</p>` +
    `<div class="moves">${f.moves.map(([n, tell, hit, beat]) => `<div><b>${n}</b><span><i>Tell:</i> ${tell}</span><span><i>Hit:</i> ${hit}</span><span><i>Beat it:</i> ${beat}</span></div>`).join('')}</div>` +
    `<div class="tags">${tags.map(t => `<span>${t}</span>`).join('')}</div>`;
  foeShow.key = '';
}
function foeShowFrame(dt) {
  const f = FOES.find(q => q.id === state.foe), lio = $('foeLio').value;
  const outer = [cb, cbCtx, cbEnv];
  cbEnv = { stance: $('foeClass').value, weapon: STANCE_PICK[$('foeClass').value], foe: f.boss ? f.id : 'show:' + f.id, log: 'foeLog', live: true, lio };
  cbCtx = foeCtx;
  const key = `${f.id}|${cbEnv.stance}`;
  if (foeShow.key !== key) { foeShow.key = key; cb = null; cbReset(); foeShow.cb = cb; cb.hero.y = f.boss ? 220 : 196; cbLog(`—— ${foeName(f)} ——`); }
  cb = foeShow.cb;
  try {
    cbFrame(dt);
    cbDraw();
    const foes = cb.enemies.filter(e => !e.dead);
    $('foeInfo').textContent = foes.map(e => e.act ? e.act.kind : e.moving ? 'moving' : 'waiting').join(' · ');
  } finally { [cb, cbCtx, cbEnv] = outer; }
}
