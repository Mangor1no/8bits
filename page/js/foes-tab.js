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
let foeCtx = null, foePick = null;
const foeName = f => f.boss ? (BOSSES[f.id] ? BOSSES[f.id].name : f.id) : (f.id === 'elite-wolf' ? 'Elite gloom-wolf' : SHADOW_FIGHT[f.id].name.replace(/^./, c => c.toUpperCase()));
const foeTame = kind => SHADOW_FIGHT[kind]?.arch === 'Meadow';                          // no shadow: one of the small creatures that live in the meadows (art/src/handdrawn/meadow)
const foeHere = f => f.boss ? !!BOSSES[f.id] : !!SHADOWS[f.group[0][0]];
function setupFoes() {
  const arcOf = f => f.boss ? Math.ceil(BOSSES[f.id].chapter / 3) : f.arc || 1, groups = [];
  groups.push(['Creatures round the town', FOES.filter(f => foeTame(f.id)).map(f => [f.id, foeName(f), 'Creature'])]);
  for (const boss of [false, true]) for (let arc = 1; arc <= 9; arc++) {
    const fs = FOES.filter(f => !!f.boss === boss && foeHere(f) && arcOf(f) === arc && !foeTame(f.id));
    if (boss) fs.sort((p, q) => BOSSES[p.id].chapter - BOSSES[q.id].chapter);
    if (fs.length) groups.push([`${boss ? 'Bosses' : 'Shadows'}, arc ${arc}`,
      fs.map(f => [f.id, foeName(f), f.boss ? 'Ch ' + BOSSES[f.id].chapter : f.id === 'elite-wolf' ? 'Elite' : SHADOW_FIGHT[f.id].arch])]);
  }
  foePick = makePick('foelist', 'Foe', groups, selectFoe);
  $('foeClass').innerHTML = Object.entries(ARTS.moves).map(([st, m]) => `<option value="${st}">${m.class}</option>`).join('');
  const c = $('foeCanvas');
  c.width = STAGE.W; c.height = STAGE.H;
  foeCtx = c.getContext('2d'); foeCtx.imageSmoothingEnabled = false;
  selectFoe(FOES.some(f => f.id === state.foe && foeHere(f)) ? state.foe : FOES.find(foeHere).id);
}
function foeCard(f) {
  const F = f.boss ? BOSSES[f.id] : SHADOW_FIGHT[f.group[0][0]];
  const hp = f.boss ? F.hp : Math.round(F.hp * (f.group[0][1] ? ELITE.hp : 1));
  const tags = f.boss ? [`Chapter ${F.chapter}`, `${hp.toLocaleString('en')} HP`, `${(F.abilities || f.moves).length} abilities`, F.party ? 'Smaller with every friend who stays' : `New phase at ${F.phase2?.at ? Math.round(F.phase2.at * 100) + '%' : 'half'} HP`, 'Stunned for 0.4 s at most, then immune for 2.5 s']
    : [foeTame(f.id) ? 'No shadow: it lives here' : `${f.id === 'elite-wolf' ? 'Elite ' : ''}${F.arch}`, `${hp.toLocaleString('en')} HP`, `Speed ${F.speed}`, ...(F.fly ? ['Flies'] : []), ...(F.big ? ['Too big to throw'] : [])];
  return `<h2>${foeName(f)}</h2><div class="from">${f.where}</div><p>${about(foeName(f), f.look)}</p>` +
    `<div class="tags">${tags.map(t => `<span>${t}</span>`).join('')}</div>` +
    `<table class="moves"><thead><tr><th>Move</th><th>Tell</th><th>Hit</th><th>How to beat it</th></tr></thead><tbody>` +
    f.moves.map(([n, tell, hit, beat]) => `<tr><th scope="row">${n}</th><td data-is="Tell">${tell}</td><td data-is="Hit">${hit}</td><td data-is="Beat it">${beat}</td></tr>`).join('') + '</tbody></table>';
}
function fitFoes() {
  fitStage($('foeCanvas'));
  if (fitFoes.wide === innerWidth) return;
  fitFoes.wide = innerWidth;
  roomFor($('foecard'), FOES.filter(f => !f.boss && foeHere(f)).map(foeCard));       // the log under it keeps its place, whatever the shadow (a boss's card is far longer)
}
function selectFoe(id) {
  state.foe = id;
  foePick.set(id);
  $('foecard').innerHTML = foeCard(FOES.find(q => q.id === id));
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
    $('foeInfo').textContent = !dt ? 'Loading the pictures...' : `Now: ${foes.map(e => e.act ? (e.act.A && e.act.A.name) || e.act.kind : e.moving ? 'moving' : 'waiting').join(', ')}`;
  } finally { [cb, cbCtx, cbEnv] = outer; }
}
