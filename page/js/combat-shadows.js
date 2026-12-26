// Keeper of the Light preview page: the shadows: their fight data (SHADOW_FIGHT) and how they move and strike.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

// ---- the shadows (combat.md §5, villains-and-bosses.md §1): violet-black shadows with ember eyes, every one in 8
// directions (build.py mobs: shadows.json; the people from LPC layers, the creatures modelled in 3D). Each has one archetype. The gloom-wolf is a Rusher: it runs at Lio, its eyes
// flare (0.4 s) and it lunges and bites. The shadow crow is a Swarm: it flies in a pack, circles and dives for a weak peck
// with no warning. The thorn boar is a Brute: slow, it slams a red circle in front of it (0.9 s). An Elite (violet aura)
// adds a charge along a red line (1.0 s). The murk slime is a Shooter: it keeps 4-5 tiles off, backing away from Lio, and
// spits a slow shadow bolt that glows in its mouth first (0.5 s). The cinder slime is a Caster: from the back it sinks
// into the ground, a red circle opens under Lio (1.0 s) and it bursts up out of it in flames, then has to crawl away.
// Fair crowds: at most 3 attack at once (Shooters and Casters too); the others circle and wait their turn.
const SHADOW_FIGHT = {
  'gloom-wolf': { name: 'gloom-wolf', arch: 'Rusher', hp: 650, speed: 44, r: 7, top: 32,
    bite: { tele: 400, reach: 16, lunge: 12, area: 11, dmg: 22, rest: [1100, 1700] } },
  'shadow-crow': { name: 'shadow crow', arch: 'Swarm', hp: 240, speed: 62, r: 6, top: 14, fly: 13,
    peck: { dmg: 7, every: [1300, 2200], dive: 1.9 } },
  'thorn-boar': { name: 'thorn boar', arch: 'Brute', hp: 2400, speed: 13, r: 10, top: 25, big: true,
    slam: { tele: 900, rx: 22, ahead: 16, dmg: 55, rest: [1500, 2200] } },
  'murk-slime': { name: 'murk slime', arch: 'Shooter', hp: 520, speed: 24, r: 6, top: 18, keep: [T(4), T(5.5)],
    spit: { tele: 500, dmg: 18, rest: [1500, 2300] } },
  'cinder-slime': { name: 'cinder slime', arch: 'Caster', hp: 760, speed: 18, r: 6, top: 18, keep: [T(5), T(7)],
    burst: { tele: 1000, sink: 300, r: 20, dmg: 35, rest: [2800, 3800] } },
  // ---- the later regions' shadows: each keeps one of the five ways of fighting above and has ONE ability of its own
  // (the generic boss engine's shapes; no two kinds share one, gbCheckSigs). `card` is its Foes tab entry.
  'dusk-hare': { name: 'dusk hare', arch: 'Rusher', hp: 420, speed: 60, r: 5, top: 17,
    bite: { tele: 320, reach: 14, lunge: 10, area: 9, dmg: 14, rest: [900, 1400] },
    ability: { id: 'hop', name: 'Hop Hop Hop', shape: 'leap', hops: 3, rebound: 260, r: 12, height: 14, air: 240, tele: 600, dmg: 16, look: 'shadow', far: 30, every: 5200,
      tell: 'it crouches; a small red circle under you, three times', hits: 'it lands on each: 16', beat: 'keep walking; it is light, two hits kill it' },
    card: { where: 'Mossback Hills', look: 'A hare of violet smoke, quick and twitchy. Harmless alone; they come in fours.' } },
  'rot-stag': { name: 'rot stag', arch: 'Rusher', hp: 1700, speed: 40, r: 8, top: 28,
    bite: { tele: 450, reach: 18, lunge: 14, area: 12, dmg: 30, rest: [1200, 1800] },
    ability: { id: 'antlers', name: 'Antler Charge', shape: 'charge', len: T(7), w: 10, ms: 420, tele: 900, dmg: 40, far: 40, near: T(8), every: 6000,
      tell: 'it lowers its antlers; a red line (0.9 s)', hits: 'it charges the line: 40', beat: 'step off the line, then hit it while it turns' },
    card: { where: 'Sylvanreach', look: 'A stag of shadow with black rot in its antlers, from the forest round the Thornwall.' } },
  'frost-wolf': { name: 'frost wolf', arch: 'Rusher', hp: 1100, speed: 48, r: 7, top: 34,
    bite: { tele: 380, reach: 16, lunge: 12, area: 11, dmg: 28, rest: [1000, 1600] },
    ability: { id: 'howl', name: 'Frost Howl', shape: 'ring', r: 36, tele: 800, dmg: 30, look: 'ice', near: 34, every: 7000,
      tell: 'it throws its head back; a red ring round it (0.8 s)', hits: 'frost bursts round it: 30', beat: 'step out of the ring, then back in to punish' },
    card: { where: 'Frostpeak', look: 'A gloom-wolf of the high passes, frost in its smoke.' } },
  'ink-slime': { name: 'ink slime', arch: 'Shooter', hp: 1400, speed: 24, r: 6, top: 18, keep: [T(4), T(5.5)],
    spit: { tele: 500, dmg: 26, rest: [1500, 2300] },
    ability: { id: 'blot', name: 'Ink Blot', shape: 'circles', follow: 900, lock: 350, linger: 3000, ldmg: 10, r: 14, dmg: 28, look: 'ink', every: 6500,
      tell: 'a red circle follows you, then stops (0.35 s)', hits: 'ink drops there: 28, and the blot stays 3 s', beat: 'walk out when it stops' },
    card: { where: 'Sylvanreach archive, the Heart of Night', look: "A slime of the Book's ink that keeps its distance." } },
  'snow-shade': { name: 'snow shade', arch: 'Brute', hp: 2800, speed: 16, r: 9, top: 48, big: true,
    slam: { tele: 900, rx: 22, ahead: 16, dmg: 55, rest: [1500, 2200] },
    ability: { id: 'snowball', name: 'Snowball', shape: 'missiles', bounce: 2, n: 1, speed: 110, r: 6, look: 'ice', tele: 700, dmg: 30, far: T(3), every: 5000,
      tell: 'it scoops snow; a thin red line (0.7 s)', hits: 'a snowball that bounces off the walls twice: 30', beat: 'sidestep, and watch the bounce' },
    card: { where: 'Frostpeak, the Frozen Pass', look: 'An orc-shaped shadow of snow and smoke, slow and heavy, from the cairn road.' } },
  'mine-shade': { name: 'mine shade', arch: 'Brute', hp: 3000, speed: 15, r: 9, top: 44, big: true,
    slam: { tele: 900, rx: 22, ahead: 16, dmg: 60, rest: [1500, 2200] },
    ability: { id: 'cavein', name: 'Cave-in', shape: 'circles', at: 'walk', n: 4, gap: 200, r: 13, tele: 800, dmg: 35, look: 'rock', every: 6500, cast: 600,
      tell: 'it strikes the floor; red circles walk out toward you', hits: 'rocks fall one after another: 35', beat: 'step off their line' },
    card: { where: 'The Ember Mines', look: 'A miner-shaped shadow with a pick, from the deep tunnels.' } },
  'long-night-shade': { name: 'Long Night shade', arch: 'Rusher', hp: 1500, speed: 44, r: 6, top: 40,
    bite: { tele: 420, reach: 18, lunge: 10, area: 12, dmg: 30, rest: [1000, 1600] },
    ability: { id: 'twocuts', name: 'Two Cuts', shape: 'cone', combo: 2, comboGap: 320, offset: 25, reach: 30, half: 45, tele: 520, dmg: 28, near: 28, every: 5000,
      tell: 'it raises its sword; a red cone, then one from the other side', hits: 'two cuts: 28 each', beat: 'Step through the second' },
    card: { where: "Concord (the Long Night, in memory); Wickhaven's walls (Ch 24)", look: 'A soldier of the Long Night: a swordsman of smoke.' } },
  'hollow-knight': { name: 'hollow knight', arch: 'Brute', hp: 3400, speed: 22, r: 7, top: 41, big: true,
    slam: { tele: 800, rx: 20, ahead: 16, dmg: 55, rest: [1300, 2000] },
    ability: { id: 'shield', name: 'Shield Wall', shape: 'guard', ms: 2400, near: T(4), every: 7000,
      tell: 'it raises its shield (a pale arc on that side)', hits: 'hits from the front do a tenth for 2.4 s', beat: 'get behind it' },
    card: { where: 'The Heart of Night; Wickhaven (Ch 24)', look: "The Hollow Keeper's knights: armour with ink where the man should be." } },
  'net-wraith': { name: 'net wraith', arch: 'Caster', hp: 1000, speed: 20, r: 6, top: 42, keep: [T(5), T(7)],
    burst: { tele: 1000, sink: 300, r: 20, dmg: 32, rest: [2800, 3800] },
    ability: { id: 'net', name: 'Fishing Net', shape: 'tether', ms: 3000, dmg: 10, at: 18, look: 'water', far: T(2), every: 7000,
      tell: 'it casts a net: a chain of water to you', hits: '10 every 0.6 s while it holds', beat: 'put a column between you and it' },
    card: { where: 'Saltmere, the grey water', look: "A drowned fisher's shadow, still holding its net." } },
  'silent-ghost': { name: 'silent ghost', arch: 'Caster', hp: 1300, speed: 22, r: 6, top: 41, keep: [T(5), T(7)],
    burst: { tele: 1000, sink: 300, r: 20, dmg: 34, rest: [2800, 3800] },
    ability: { id: 'hush', name: 'Hush', shape: 'mark', r: 18, tele: 1400, dmg: 35, look: 'ink', far: T(2), every: 7000,
      tell: 'a pale ring settles round you and follows you, closing (1.4 s)', hits: 'it bursts: 35', beat: 'Step as it closes' },
    card: { where: 'Concord ruins (in memory)', look: 'A pale ghost of Concord, one of the six peoples; it never makes a sound.' } },
  'page-wraith': { name: 'page wraith', arch: 'Shooter', hp: 1500, speed: 24, r: 6, top: 41, keep: [T(4), T(6)],
    spit: { tele: 500, dmg: 28, rest: [1500, 2300] },
    ability: { id: 'lines', name: 'Written Lines', shape: 'lines', seq: 400, n: 3, len: T(8), w: 6, tele: 800, dmg: 30, look: 'ink', every: 6500, cast: 700,
      tell: 'a red line runs at you, then another at where you went', hits: 'ink writes along each line: 30', beat: 'keep sidestepping' },
    card: { where: 'Sylvanreach archive', look: 'A reader who stayed too long: a wraith of ink and torn pages.' } },
  'bramble-snake': { name: 'bramble-snake', arch: 'Rusher', hp: 480, speed: 40, r: 6, top: 20,
    bite: { tele: 380, reach: 15, lunge: 12, area: 10, dmg: 18, rest: [1100, 1700] },
    ability: { id: 'whip', name: 'Thorn Whip', shape: 'lines', n: 1, len: T(5), w: 16, tele: 850, dmg: 22, look: 'thorns', near: T(5), far: 24, every: 5500,
      tell: 'it rears back; one broad red strip at you (0.85 s)', hits: 'thorns burst up all over the strip: 22', beat: 'step off the strip, then it is open' },
    card: { where: 'Whispering Woods', look: 'A snake of black vines and thorns: the vines of the Woods, gone to shadow.' } },
  'dusk-fox': { name: 'dusk fox', arch: 'Rusher', hp: 700, speed: 52, r: 6, top: 32,
    bite: { tele: 360, reach: 15, lunge: 12, area: 10, dmg: 22, rest: [1000, 1500] },
    ability: { id: 'zigzag', name: 'Zigzag', shape: 'charge', bounces: 2, rebound: 260, len: T(5), w: 10, ms: 300, tele: 750, dmg: 26, far: 36, near: T(7), every: 6000,
      tell: 'it crouches low; a red line, and a new line at you after each run', hits: 'three quick dashes: 26 each', beat: 'side-step each line; it stops, dizzy, after the third' },
    card: { where: 'Mossback Hills', look: 'A fox of the hills at dusk: violet smoke lit rose-orange by the setting sun.' } },
  'shadow-scarecrow': { name: 'shadow scarecrow', arch: 'Caster', hp: 1100, speed: 18, r: 7, top: 29, keep: [T(4), T(6)],
    burst: { tele: 1000, sink: 300, r: 18, dmg: 26, rest: [2800, 3800] },
    ability: { id: 'straw', name: 'Straw Burst', shape: 'missiles', radial: true, n: 8, speed: 90, r: 4, look: 'gold', tele: 900, dmg: 18, every: 6500,
      tell: 'it shudders on its pole; straw bristles all over it (0.9 s)', hits: 'straw flies out every way: 18', beat: 'stand between two straws, or far off' },
    card: { where: 'Mossback Hills, the old farms', look: 'A scarecrow the shadows wear: rags and straw on a pole, hopping between the fields.' } },
  'fog-crab': { name: 'fog crab', arch: 'Brute', hp: 2200, speed: 18, r: 9, top: 13, big: true,
    slam: { tele: 850, rx: 20, ahead: 14, dmg: 45, rest: [1400, 2100] },
    ability: { id: 'surge', name: 'Fog Surge', shape: 'wave', r: 90, ms: 900, w: 7, tele: 800, dmg: 28, look: 'water', near: T(5), every: 6500,
      tell: 'it clacks its claws; fog swells round it (0.8 s)', hits: 'a ring of fog rolls out: 28', beat: 'Step through the ring as it reaches you' },
    card: { where: 'Saltmere Coast', look: 'A crab of grey sea-fog with ember eyes on stalks; it walks out of the mist on the beach.' } },
  'drowned-lantern': { name: 'drowned lantern', arch: 'Swarm', hp: 420, speed: 40, r: 6, top: 22, fly: 12,
    peck: { dmg: 9, every: [1500, 2400], dive: 1.6 },
    ability: { id: 'glare', name: 'Lantern Glare', shape: 'beam', arc: 90, len: T(6), w: 4, ms: 700, tele: 900, dmg: 22, look: 'water', near: T(6), every: 6000,
      tell: 'its flame flares blue; a red line sweeps from it', hits: 'a cold beam sweeps across: 22', beat: 'get under it, or past the end of the sweep' },
    card: { where: 'Saltmere Coast, the grey water', look: 'A ship\'s lantern lost at sea, still burning a cold blue, drifting in shadow.' } },
  'ice-bat': { name: 'ice bat', arch: 'Swarm', hp: 380, speed: 66, r: 6, top: 13, fly: 15,
    peck: { dmg: 10, every: [1200, 2000], dive: 2.0 },
    ability: { id: 'shards', name: 'Ice Shards', shape: 'missiles', n: 3, spread: 20, speed: 120, r: 4, look: 'ice', tele: 650, dmg: 16, far: T(2), every: 5000,
      tell: 'it hangs still; three thin red lines (0.65 s)', hits: 'three ice shards in a fan: 16', beat: 'step out of the fan sideways' },
    card: { where: 'Frostpeak, the ice caves', look: 'A bat of frost and shadow; they hang in the ice caves and drop in flocks.' } },
  'sand-scorpion': { name: 'sand scorpion', arch: 'Rusher', hp: 900, speed: 40, r: 7, top: 27,
    bite: { tele: 420, reach: 16, lunge: 10, area: 11, dmg: 26, rest: [1100, 1700] },
    ability: { id: 'dig', name: 'Burrow', shape: 'leap', r: 18, height: 0, air: 700, burrow: true, tele: 1100, dmg: 30, look: 'rock', far: 40, every: 6500,
      tell: 'it digs in; a red circle follows you, then stops', hits: 'it bursts up out of the sand: 30', beat: 'keep moving; it is slow to dig out' },
    card: { where: 'Cinder Desert', look: 'A small cousin of the Sandshade Scorpion, sand and shadow.' } },
  'slag-imp': { name: 'slag imp', arch: 'Shooter', hp: 1200, speed: 26, r: 7, top: 37, keep: [T(4), T(5.5)],
    spit: { tele: 500, dmg: 24, rest: [1500, 2300] },
    ability: { id: 'glob', name: 'Slag Glob', shape: 'missiles', trail: 'fire', trailMs: 2500, trailDmg: 10, n: 1, speed: 70, r: 6, look: 'fire', tele: 700, dmg: 26, every: 6000,
      tell: 'it scoops glowing slag; a red line (0.7 s)', hits: 'a slow glob that leaves burning slag behind it: 26, and 10 a tick in the slag', beat: 'step aside, and do not walk its trail' },
    card: { where: 'The Ember Mines, the slag heaps', look: 'An imp of black slag cracked with fire, with a scrap-iron blade.' } },
  'ink-moth': { name: 'ink moth', arch: 'Swarm', hp: 360, speed: 56, r: 6, top: 14, fly: 14,
    peck: { dmg: 9, every: [1300, 2200], dive: 1.8 },
    ability: { id: 'dust', name: 'Ink Dust', shape: 'ripple', n: 2, w: 10, gap2: 20, every2: 400, tele: 800, dmg: 18, look: 'ink', near: T(5), every: 6500,
      tell: 'its wings beat hard; dust swirls round it (0.8 s)', hits: 'two rings of ink dust ripple out: 18 each', beat: 'Step through a ring, or stay far off' },
    card: { where: 'Sylvanreach archive', look: 'Moths of ink with page-pattern wings; they gather where the Book has been read.' } },
  'rot-treant': { name: 'rot-treant', arch: 'Brute', hp: 3200, speed: 14, r: 9, top: 31, big: true,
    slam: { tele: 950, rx: 22, ahead: 16, dmg: 55, rest: [1500, 2200] },
    ability: { id: 'roots', name: 'Root Grab', shape: 'pull', r: 44, pull: 0.03, tele: 1100, dmg: 35, look: 'thorns', near: T(5), every: 7500,
      tell: 'its roots spread; a red ring round it, and Lio is dragged in (1.1 s)', hits: 'the roots snap shut: 35', beat: 'walk out against the drag, or Step out' },
    card: { where: 'Sylvanreach; the Thornwall', look: 'A small tree of black rot that pulled itself out of the forest round the Thornwall.' } },
  'ink-shade': { name: 'ink shade', arch: 'Rusher', hp: 1800, speed: 46, r: 6, top: 37,
    bite: { tele: 400, reach: 18, lunge: 12, area: 12, dmg: 32, rest: [1000, 1500] },
    ability: { id: 'inkstep', name: 'Ink Step', shape: 'charge', trail: 'ink', trailMs: 3000, trailDmg: 10, len: T(7), w: 10, ms: 380, tele: 800, dmg: 34, far: 40, near: T(8), every: 6000,
      tell: 'it melts into a puddle; a red line (0.8 s)', hits: 'it runs the line as ink: 34, and the ink stays 3 s', beat: 'step off the line, and off the ink' },
    card: { where: 'The Heart of Night', look: "The Book's own soldiers: shapes of near-black ink with a violet sheen." } },
};
const ELITE = { hp: 2.5, charge: { tele: 1000, len: T(5), w: 9, ms: 260, dmg: 40, every: [4500, 6500] } };
const SHADOW_GROUPS = {                              // [kind, elite]: the arena's waves by region
  woods: [['gloom-wolf', true], ['gloom-wolf'], ['shadow-crow'], ['shadow-crow'], ['shadow-crow'], ['murk-slime'], ['cinder-slime'], ['bramble-snake'], ['bramble-snake']],
  hills: [['thorn-boar'], ['dusk-fox'], ['dusk-fox'], ['shadow-scarecrow'], ['gloom-wolf'], ['murk-slime'], ['dusk-hare'], ['dusk-hare'], ['dusk-hare']],
  saltmere: [['fog-crab'], ['fog-crab'], ['net-wraith'], ['drowned-lantern'], ['drowned-lantern'], ['drowned-lantern'], ['murk-slime']],
  frostpeak: [['frost-wolf', true], ['frost-wolf'], ['frost-wolf'], ['snow-shade'], ['ice-bat'], ['ice-bat'], ['ice-bat']],
  desert: [['sand-scorpion'], ['sand-scorpion'], ['sand-scorpion'], ['slag-imp'], ['slag-imp'], ['cinder-slime']],
  mines: [['mine-shade'], ['mine-shade'], ['slag-imp'], ['cinder-slime'], ['cinder-slime'], ['gloom-wolf']],
  concord: [['long-night-shade'], ['long-night-shade'], ['long-night-shade'], ['silent-ghost'], ['silent-ghost']],
  sylvanreach: [['rot-treant'], ['rot-stag'], ['page-wraith'], ['ink-moth'], ['ink-moth'], ['ink-moth'], ['ink-slime']],
  siege: [['thorn-boar'], ['fog-crab'], ['snow-shade'], ['gloom-wolf', true], ['dusk-fox'], ['sand-scorpion'], ['long-night-shade'], ['murk-slime'], ['slag-imp'],
    ['silent-ghost'], ['shadow-crow'], ['ice-bat'], ['ink-moth']],
  heart: [['hollow-knight'], ['hollow-knight'], ['ink-shade'], ['ink-shade'], ['ink-slime'], ['page-wraith']],
};
let SHADOWS = {};                                    // shadows.json (main)
const rnd = (a, b) => a + Math.random() * (b - a);
const cbShadowGroup = () => !Object.keys(SHADOWS).length ? null : cbFoe().startsWith('show:') ? FOES.find(f => 'show:' + f.id === cbFoe()).group : SHADOW_GROUPS[cbFoe()];
const cbFoesSwing = () => cbEnv ? !!cbEnv.live : $('cbSwings').checked;
function cbShadow(kind, i, elite) {
  const F = SHADOW_FIGHT[kind], e = cbEnemy(i), hp = Math.round(F.hp * (elite ? ELITE.hp : 1));
  return Object.assign(e, { shadow: kind, elite: !!elite, hp, max: hp, big: !!F.big, r: F.r, act: null, aim: 90, moving: false, token: false, phase: 1, cd: {},
    nextAbility: 2500 + i * 600 + Math.random() * 2500,
    nextSwing: 1400 + i * 450 + Math.random() * 800, nextCharge: 3000 + Math.random() * 1500, orbit: Math.random() < 0.5 ? 1 : -1,
    orbAng: Math.random() * 360, seed: Math.floor(Math.random() * 1000) },
    i >= SPOTS.length ? { x: -20 + (i * 107) % 280, y: CB.TOP + 26 + (i % 2) * 14 } : {});
}
const cbShadowName = e => (e.elite ? 'elite ' : '') + SHADOW_FIGHT[e.shadow].name;
// Lio in what a shadow's attack covers: a Step through it dodges, a Perfect Step counters
function cbStrikeHero(e, inArea, what, dmg) {
  if (cbEnv?.live && cbEnv.lio === 'step' && e?.boss && cb.steps > 0 && cb.g - cb.lastStep > 400 && inArea(cb.hero.x, cb.hero.y)) { cb.move = [0, 0]; cbStep(); }          // (a Lio who only steps, and whom nothing has told of it: cbBot)
  const h = cb.hero, S = cbMoves().step, since = cb.g - cb.lastStep;
  const inside = inArea(h.x, h.y), from = since <= S.untouchable_ms && cb.stepFrom && inArea(cb.stepFrom.x, cb.stepFrom.y);
  if (!inside && !from) return false;
  if (since <= S.untouchable_ms) {
    if (since <= S.perfect_window_ms) cbPerfect(e, { x: h.x, y: h.y }); else cbLog(`${S.name.padEnd(15)}  dodged ${what}`);
    return true;
  }
  if (cb.g < h.inv) { cbLog(`${what.padEnd(15)}  missed (untouchable)`); return true; }
  h.hurtAt = cb.g;
  cb.nums.push({ v: dmg, x: h.x, y: h.y - 34, g0: cb.g, el: 'hurt', big: dmg >= 40 });
  if (dmg >= 40) cb.shake = { from: cb.real, ms: 150, amp: 2 };
  cbLog(`${what.padEnd(15)}  hit Lio for ${dmg}`);
  return true;
}
function cbShadowMove(e, tx, ty, v, step) {
  const F = SHADOW_FIGHT[e.shadow], d = Math.hypot(tx - e.x, ty - e.y);
  e.aim = Math.atan2(ty - e.y, tx - e.x) * 180 / Math.PI; e.face = uv(e.aim);
  if (d < 1) return;
  const s = Math.min(d, v / 1000 * (cb.g < e.slowUntil ? 0.5 : 1) * step);
  let nx = e.x + (tx - e.x) / d * s, ny = e.y + (ty - e.y) / d * s;
  for (const o of alive()) if (o !== e && !!o.shadow && !!SHADOW_FIGHT[o.shadow].fly === !!F.fly && Math.hypot(o.x - nx, o.y - ny) < e.r + (o.r || 6)) { nx -= (o.x - e.x) * 0.04; ny -= (o.y - e.y) * 0.04; }
  if (F.fly) { if (inArena(nx, ny, 2)) { e.x = nx; e.y = ny; } }        // crows fly over the columns
  else cbClampMove(e, nx, ny, (x, y) => blockedFor(e, x, y));
  e.moving = true;
}
// ---- the Bramblebeast's herd: each boar runs from wall to wall and through whoever stands in its way, gets its breath, and runs again (bramblebeast.gd: Boar)
const HERD = { tele: 760, v: 215, broad: 17, dmg: 28, rest: [700, 1900], hp: 900, most: 4 };       // ms, px a second, px over the ground to either side; so many run at a time
function cbHerd(e, ang, late = 0) {
  const [ux, uy] = uv(ang); let len = 0; while (len < 460 && !blocked(e.x + ux * (len + 4), e.y + uy * (len + 4), 6)) len += 4; if (len < 40) { e.nextSwing = cb.g + 300; return; }
  const mark = avLane(e.x, e.y, e.x + ux * len, e.y + uy * len, HERD.broad); e.aim = ang; e.face = [ux, uy];
  e.act = { kind: 'herd', g0: cb.g + late, hit: cb.g + late + HERD.tele, end: Infinity, ang, len, x: e.x, y: e.y, mark, inArea: mark.holds };
}
function cbHerdRuns(e, a, step) {
  const ms = cb.g - a.hit, h = cb.hero; if (ms < 0) { a.mark.fill = (cb.g - a.g0) / HERD.tele; return; }
  if (!a.dust) { a.dust = 1; a.mark.landed = cb.g; cbImpact('step-dust', e.x, e.y); }
  const k = Math.min(1, ms * HERD.v / 1000 / a.len), [ux, uy] = uv(a.ang); e.x = a.x + ux * a.len * k; e.y = a.y + uy * a.len * k; e.moving = true;
  if (ms > a.dust * 240) { a.dust++; cbImpact('step-dust', e.x - ux * 12, e.y - uy * 12); }
  const on = (x, y) => a.mark.holds(x, y) && Math.hypot(x - e.x - ux * 6, (y - e.y - uy * 6) / LC_LEAN) < HERD.broad; if (!a.struck && on(h.x, h.y)) a.struck = cbStrikeHero(e, on, 'The herd', HERD.dmg);
  if (k >= 1) { e.act = null; e.nextSwing = cb.g + rnd(...HERD.rest); }
}
function cbShadowStep(e, step) {
  const F = SHADOW_FIGHT[e.shadow], h = cb.hero, a = e.act;
  e.moving = false;
  if (a && a.kind === 'herd') { cbHerdRuns(e, a, step); return; }
  if (e.herd) { e.aim = angTo(e, h); e.face = uv(e.aim); if (cb.g >= e.nextSwing && cbFoesSwing() && alive().filter(o => o.act?.kind === 'herd').length < HERD.most) cbHerd(e, e.aim); return; }
  if (a && a.A) { gbAct(e, a, step); if (cb.g >= a.end) { e.act = null; e.nextSwing = cb.g + 700; } return; }   // its own ability
  if (a) { cbShadowAct(e, a, step); return; }
  const taunted = e.tauntTo && cb.g < e.tauntUntil && !(e.tauntTo.done || e.tauntTo.until <= cb.g);
  const target = taunted ? e.tauntTo : h, d = dist(e, target), swings = cbFoesSwing() && !taunted, AB = F.ability;
  if (AB && swings && e.token && cb.g >= e.nextAbility && d <= (AB.near ?? T(7)) && d >= (AB.far ?? 0)) {   // each kind's one ability (unique to it)
    gbStart(e, AB); e.nextAbility = cb.g + (gbv(AB.every, 0) ?? 6000) * (0.8 + Math.random() * 0.4); return;
  }
  if (F.fly) {                                       // the crows: a ring round Lio, close in for those whose turn it is, then a dive
    if (swings && e.token && cb.g >= e.nextSwing && d < T(4)) { e.act = { kind: 'dive', g0: cb.g, end: cb.g + 700 }; return; }
    const R = e.token ? T(1.8) : T(3.4);
    e.orbAng += e.orbit * (F.speed / R) * 57 * step / 1000;
    const [ox, oy] = uv(e.orbAng);
    cbShadowMove(e, target.x + ox * R, target.y - 8 + oy * R * 0.7, F.speed * 0.8, step);
    return;
  }
  if (F.keep) {                                      // Shooters and Casters: hold their distance, back off if Lio closes in
    const [near, far] = F.keep, away = angTo(target, e);
    if (swings && e.token && cb.g >= e.nextSwing && d < far + T(2)) {
      if (F.spit) e.act = { kind: 'spit', g0: cb.g, hit: cb.g + F.spit.tele, end: cb.g + F.spit.tele + 350, ang: angTo(e, target) };
      else e.act = { kind: 'burst', g0: cb.g, hit: cb.g + F.burst.tele, end: cb.g + F.burst.tele + 560, x: target.x, y: target.y, r: F.burst.r, from: { x: e.x, y: e.y },
        inArea(px, py) { return ((px - this.x) / this.r) ** 2 + ((py - this.y) / (this.r * 0.62)) ** 2 <= 1; } };
      return;
    }
    if (d < near) { const [ux, uy] = uv(away + e.orbit * 30); cbShadowMove(e, e.x + ux * 20, e.y + uy * 20, F.speed * 1.2, step); }
    else if (d > far) cbShadowMove(e, target.x, target.y, F.speed, step);
    else {                                           // in its band: drift round Lio, facing him
      e.orbAng = away + e.orbit * 14 * step / 1000;
      const [ox, oy] = uv(e.orbAng), R = (near + far) / 2;
      cbShadowMove(e, target.x + ox * R, target.y + oy * R, F.speed * 0.5, step);
      e.aim = angTo(e, target); e.face = uv(e.aim);
    }
    return;
  }
  const reach = F.slam ? F.slam.ahead + 6 : F.bite.reach;
  if (e.elite && swings && e.token && cb.g >= e.nextCharge && d > T(2) && d < T(6)) {      // the Elite's charge
    const C = ELITE.charge, ang = angTo(e, target);
    e.aim = ang; e.face = uv(ang);
    e.act = { kind: 'charge', g0: cb.g, hit: cb.g + C.tele, end: cb.g + C.tele + C.ms + 300, x: e.x, y: e.y, ang, len: C.len, w: C.w,
      inArea(x, y) { const [ux, uy] = uv(this.ang); return segDist({ x, y }, this, { x: this.x + ux * this.len, y: this.y + uy * this.len })[0] < this.w; } };
    return;
  }
  if (!e.token && !taunted) {                        // not its turn: circle at a distance
    e.orbAng = angTo(target, e) + e.orbit * 25 * step / 1000;
    const [ox, oy] = uv(e.orbAng), R = T(3.5);
    if (Math.abs(d - R) > 6 || Math.random() < 0.5) cbShadowMove(e, target.x + ox * R, target.y + oy * R, F.speed * 0.6, step);
    return;
  }
  if (d > reach) cbShadowMove(e, target.x, target.y, F.speed, step);
  else {
    e.aim = angTo(e, target); e.face = uv(e.aim);
    if (!swings || cb.g < e.nextSwing) return;
    const [ux, uy] = uv(e.aim);
    if (F.slam) {
      const S = F.slam, x = e.x + ux * S.ahead, y = e.y + uy * S.ahead;
      e.act = { kind: 'slam', g0: cb.g, hit: cb.g + S.tele, end: cb.g + S.tele + 500, ang: e.aim, x, y, r: S.rx,
        inArea: (px, py) => ((px - x) / S.rx) ** 2 + ((py - y) / (S.rx * 0.62)) ** 2 <= 1 };
    } else {
      const B = F.bite, x = e.x + ux * (B.lunge + 6), y = e.y + uy * (B.lunge + 6);
      e.act = { kind: 'bite', g0: cb.g, hit: cb.g + B.tele, end: cb.g + B.tele + 520, ang: e.aim, x0: e.x, y0: e.y,
        inArea: (px, py) => Math.hypot(px - x, py - y) < B.area };
    }
  }
}
function cbShadowAct(e, a, step) {
  const F = SHADOW_FIGHT[e.shadow], h = cb.hero, done = () => { e.act = null; };
  if (a.kind === 'bite') {
    const B = F.bite;
    if (cb.g >= a.hit) {
      const k = Math.min(1, (cb.g - a.hit) / 110), [ux, uy] = uv(a.ang);
      cbClampMove(e, a.x0 + ux * B.lunge * k, a.y0 + uy * B.lunge * k, (x, y) => blockedFor(e, x, y));
      if (!a.struck) { a.struck = true; if (cbStrikeHero(e, a.inArea, 'Bite', B.dmg)) cbImpact('shadow-hit', h.x, h.y - 14); }
    }
    if (cb.g >= a.end) { done(); e.nextSwing = cb.g + rnd(...B.rest); }
  } else if (a.kind === 'slam') {
    const S = F.slam;
    if (cb.g >= a.hit && !a.struck) {
      a.struck = true;
      cb.shake = { from: cb.real, ms: 200, amp: 3 };
      if (VFX['smash-hit']) cbVfx('smash-hit', a.x, a.y); else cbImpact('smash-hit', a.x, a.y - 10);
      cbStrikeHero(e, a.inArea, 'Slam', S.dmg);
    }
    if (cb.g >= a.end) { done(); e.nextSwing = cb.g + rnd(...S.rest); }
  } else if (a.kind === 'charge') {
    const C = ELITE.charge;
    if (cb.g >= a.hit && cb.g < a.hit + C.ms) {
      const k = (cb.g - a.hit) / C.ms, [ux, uy] = uv(a.ang);
      cbClampMove(e, a.x + ux * a.len * k, a.y + uy * a.len * k, (x, y) => blockedFor(e, x, y));
      e.moving = true;
      if (!a.struck && Math.hypot(h.x - e.x, h.y - e.y) < a.w + 6) { a.struck = true; cbStrikeHero(e, (x, y) => Math.hypot(x - e.x, y - e.y) < a.w + 8, 'Elite charge', C.dmg); }
    }
    if (cb.g >= a.end) { done(); e.nextCharge = cb.g + rnd(...C.every); e.nextSwing = cb.g + 600; }
  } else if (a.kind === 'spit') {                   // the bolt glows in its mouth, then flies where Lio is now
    if (!a.struck) a.ang = angTo(e, h);
    e.aim = a.ang; e.face = uv(a.ang);
    if (cb.g >= a.hit && !a.struck) { a.struck = true; cbShadowBolt(e, a.ang); }
    if (cb.g >= a.end) { done(); e.nextSwing = cb.g + rnd(...F.spit.rest); }
  } else if (a.kind === 'burst') {                   // it has sunk; at the hit it bursts up under the red circle
    if (cb.g >= a.hit && !a.struck) {
      a.struck = true; e.x = a.x; e.y = a.y;
      cb.shake = { from: cb.real, ms: 140, amp: 2 };
      cbStrikeHero(e, (x, y) => a.inArea(x, y), 'Cinder burst', F.burst.dmg);
    }
    if (cb.g >= a.end) { done(); e.nextSwing = cb.g + rnd(...F.burst.rest); }
  } else if (a.kind === 'dive') {                    // a crow drops on Lio, pecks once, and flies back up
    const P = F.peck;
    if (!a.struck) {
      cbShadowMove(e, h.x, h.y, F.speed * P.dive, step);
      if (dist(e, h) < 10) {
        a.struck = true; a.end = cb.g + 450; a.away = angTo(h, e) + rnd(-50, 50);
        cbStrikeHero(e, (x, y) => Math.hypot(x - e.x, y - e.y) < 12, 'Peck', P.dmg);
      }
    } else { const [ux, uy] = uv(a.away); cbShadowMove(e, e.x + ux * 20, e.y + uy * 20, F.speed, step); }
    if (cb.g >= a.end) { done(); e.nextSwing = cb.g + rnd(...P.every); }
  }
}
// a Shooter's shadow bolt: slower than Lio runs, so it can be walked out of; a Step through it dodges as ever
function cbShadowBolt(e, ang) {
  const P = PROJ.projectiles['shadow-bolt'], v = P.speed * 16 / 1000, [ux, uy] = uv(ang), g0 = cb.g;
  const b = { x: e.x + ux * 6, y: e.y - 8 + uy * 4, until: g0 + 4000, done: false,
    update(step) {
      if (this.done) return;
      this.x += ux * v * step; this.y += uy * v * step;
      if (blocked(this.x, this.y + 8, 0)) { this.done = true; this.until = cb.g; cbImpact(P.impact, this.x, this.y); return; }
      const hx = cb.hero.x, hy = cb.hero.y - 10;
      if (Math.hypot(this.x - hx, this.y - hy) < 7) {
        this.done = true; this.until = cb.g;
        if (cbStrikeHero(e, () => true, 'Shadow bolt', SHADOW_FIGHT[e.shadow].spit.dmg)) cbImpact(P.impact, this.x, this.y);
      }
    },
    sortY() { return this.y + 8; },
    draw(ctx) {
      groundShadow(ctx, this.x, this.y + 9, 3, 1.5);
      projFrame(ctx, 'shadow-bolt', ang, Math.floor((cb.g - g0) / (1000 / P.fps)), Math.round(this.x), Math.round(this.y));
    } };
  cb.objs.push(b);
}
function cbShadowTelegraph(ctx, e) {
  if (e.act && e.act.A) { cbBossTelegraph(ctx, e); return; }
  const a = e.act; if (a?.kind === 'herd' && !e.dead && cb.g >= a.g0) { a.mark.draw(ctx); return; }
  if (!a || e.dead || !a.hit || cb.g >= a.hit || a.kind === 'spit') return;
  const f = Math.max(0, Math.min(1, (cb.g - a.g0) / (a.hit - a.g0)));
  ctx.save(); ctx.strokeStyle = '#e0503a'; ctx.fillStyle = 'rgba(224,80,58,0.3)'; ctx.lineWidth = 1;
  if (a.kind === 'slam' || a.kind === 'burst') {
    ctx.beginPath(); ctx.ellipse(a.x, a.y, a.r, a.r * 0.62, 0, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(a.x, a.y, a.r * f, a.r * 0.62 * f, 0, 0, Math.PI * 2); ctx.fill();
  } else if (a.kind === 'charge') {
    ctx.translate(a.x, a.y); ctx.rotate(a.ang * Math.PI / 180);
    ctx.strokeRect(0, -a.w + 0.5, a.len + a.w, a.w * 2); ctx.fillRect(0, -a.w, (a.len + a.w) * f, a.w * 2);
  }
  ctx.restore();
}
// how high a shadow is off the ground (the crows fly; a dying crow falls)
function cbShadowLift(e) {
  const F = SHADOW_FIGHT[e.shadow]; if (!F.fly) return 0;
  if (e.dead) return Math.max(0, F.fly * (1 - (cb.g - e.diedAt) / 250));
  const bob = Math.round(Math.sin((cb.g + e.seed * 7) / 160) * 2);
  if (e.act && e.act.kind === 'dive') return e.act.struck ? 6 + bob : Math.max(4, F.fly - (cb.g - e.act.g0) / 40);
  return F.fly + bob;
}
const cbShadowCv = {};                              // offscreen canvases by cell size: [sprite, its glow]
function cbDrawShadow(ctx, e) {
  const S = SHADOWS[e.shadow], F = SHADOW_FIGHT[e.shadow], A = S.anims, g = cb.g, c = S.cell, a = e.act;
  if (!cbShadowCv[c]) cbShadowCv[c] = [0, 1].map(() => { const cv = document.createElement('canvas'); cv.width = cv.height = c; return cv; });
  const [cbShadowOff, cbShadowGlow] = cbShadowCv[c];
  let px0 = e.x, py0 = e.y, sink = 0, hide = false;      // where it is drawn, how far into the ground, or not at all
  const frozen = g < e.frozenUntil || g < e.statueUntil, t = frozen ? e.freezeAt : g;
  const hurtAt = e.hits.length ? e.hits[e.hits.length - 1] : -1e9, fly = !!F.fly;
  let anim = 'idle', f = 0, deg = e.aim;
  const loop = name => { anim = name; f = Math.floor((t + e.seed) / A[name][2]); };
  if (e.dead) { anim = 'death'; f = fly && g - e.diedAt < 250 ? 0 : Math.min(A.death[1] - 1, Math.floor((g - e.diedAt - (fly ? 250 : 0)) / A.death[2])); if (fly && g - e.diedAt < 250) anim = 'hurt'; }
  else if (a && a.A && A.attack && !['charge', 'leap'].includes(a.kind)) {   // its own ability: the attack, timed to land on the hit
    deg = a.ang; anim = 'attack'; f = Math.max(0, Math.floor((t - a.hit + Math.min(a.hit - a.g0, A.attack[1] * A.attack[2] * 0.5)) / A.attack[2]));
  }
  else if (a && a.kind === 'bite') { deg = a.ang; if (t < a.hit) { anim = 'idle'; f = 0; } else { anim = A.run ? 'run' : 'walk'; f = 3; } }
  else if (a && a.kind === 'slam') { deg = a.ang; anim = 'attack'; f = t < a.hit ? Math.min(1, Math.floor((t - a.g0) / 300)) : Math.min(4, 2 + Math.floor((t - a.hit) / 90)); }
  else if (a && (a.kind === 'charge' || a.kind === 'herd')) { deg = a.ang; if (t < a.hit) { anim = A.idle ? 'idle' : 'walk'; f = 0; } else loop(A.run ? 'run' : 'walk'); }
  else if (a && a.kind === 'spit' && t < a.hit + 180) { deg = a.ang; anim = 'attack'; f = t < a.hit ? (t - a.g0 < (a.hit - a.g0) / 2 ? 0 : 1) : 2 + Math.floor((t - a.hit) / 90); }
  else if (a && a.kind === 'burst') {                // sinks, is gone, sprouts under the circle and bursts up
    anim = 'attack'; deg = angTo(a.from, a);
    const sinkMs = F.burst.sink;
    if (t < a.g0 + sinkMs) { f = 1; sink = (t - a.g0) / sinkMs; }
    else if (t < a.hit - 160) hide = true;
    else if (t < a.hit) { f = t < a.hit - 80 ? 1 : 2; px0 = a.x; py0 = a.y; }
    else f = Math.min(A.attack[1] - 1, 3 + Math.floor((t - a.hit) / A.attack[2]));
  }
  else if (fly) loop('fly');
  else if (t - hurtAt < A.hurt[1] * A.hurt[2]) { anim = 'hurt'; f = Math.floor((t - hurtAt) / A.hurt[2]); }
  else if (e.moving) loop(A.run ? 'run' : 'walk');
  else loop('idle');
  const [row0, n] = A[anim], di = S.dirs.length > 4 ? S.dirs.indexOf(dir8(deg)) : S.dirs.indexOf(dirOf(deg)), fi = anim === 'death' || anim === 'attack' ? Math.min(f, n - 1) : f % n;
  if (hide) {                                        // under the ground: a dark hole where it went down, ember sparks at the circle
    groundShadow(ctx, a.from.x, a.from.y, 6, 2.5);
    const k = Math.max(0, (t - (a.hit - 600)) / 600);
    for (let i = 0; k > 0 && i < 6; i++) {
      const s2 = (g / 300 + i / 6) % 1, sx = a.x + Math.sin(i * 2.1 + g / 200) * 10 * k, sy = a.y + Math.cos(i * 1.7) * 3 - s2 * 8;
      ctx.fillStyle = `rgba(255,${i % 2 ? 138 : 210},${i % 2 ? 61 : 122},${(k * (1 - s2)).toFixed(2)})`; ctx.fillRect(Math.round(sx), Math.round(sy), 1, 1);
    }
    return;
  }
  const oc = cbShadowOff.getContext('2d');
  oc.clearRect(0, 0, c, c); oc.globalCompositeOperation = 'source-over';
  blit(oc, S.sheet, fi * c, (row0 + di) * c, c, c, 0, 0);
  const tint = g < e.flashUntil ? ['#ffffff', VFX_TONE.hitFlash] : g < e.statueUntil ? ['#d8f2ff', 0.75] : frozen ? ['#a8ecff', 0.6] : g < e.pinnedUntil ? ['#c8e0ff', 0.3]
    : e.static && g < e.staticUntil ? ['#c684ff', e.static >= 5 && Math.floor(g / 80) % 2 ? 0.55 : 0.08 * e.static] : g < e.dazzleUntil ? ['#ffd45a', 0.3] : e.venom ? ['#70b434', Math.min(0.5, 0.1 * e.venom)]
    : e.burn ? ['#f05a1c', Math.min(0.5, 0.06 * e.burn)] : e.rend ? ['#c02a2a', Math.min(0.45, 0.08 * e.rend)] : e.chill ? ['#a8ecff', 0.15 * e.chill] : null;
  if (tint) { oc.globalCompositeOperation = 'source-atop'; oc.globalAlpha = tint[1]; oc.fillStyle = tint[0]; oc.fillRect(0, 0, c, c); oc.globalAlpha = 1; }
  const lift = cbShadowLift(e) + (e.lift ? cbLiftH(e) : 0), [ax, ay] = S.anchor;
  const x = Math.round(px0 - ax), y = Math.round(py0 - ay - lift + sink * (F.top + 2));
  let fade = 1;
  if (e.dead) { const k = (g - e.diedAt) / 1100; if (k >= 1) return; fade = 1 - Math.max(0, (k - 0.55) / 0.45); }
  if (fade > 0.5) groundShadow(ctx, px0, py0 + 1, fly ? 5 : F.big ? 11 : 8, fly ? 2 : 3);   // its shadow on the ground (a multiply; gone as it fades)
  if (e.elite && !e.dead) {                          // an Elite: a violet aura round it, pulsing
    const p = 0.5 + 0.5 * Math.sin(g / 180);
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = `rgba(154,106,224,${(0.18 + 0.12 * p).toFixed(2)})`;
    ctx.beginPath(); ctx.ellipse(e.x, e.y, 13 + p * 2, 5 + p, 0, 0, Math.PI * 2); ctx.fill(); ctx.restore();
    const gc = cbShadowGlow.getContext('2d');
    gc.clearRect(0, 0, c, c); gc.globalCompositeOperation = 'source-over'; gc.drawImage(cbShadowOff, 0, 0);
    gc.globalCompositeOperation = 'source-atop'; gc.fillStyle = '#9a6ae0'; gc.fillRect(0, 0, c, c);
    ctx.globalAlpha = 0.55 + 0.35 * p;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) ctx.drawImage(cbShadowGlow, x + dx, y + dy);
    ctx.globalAlpha = 1;
  }
  ctx.globalAlpha = fade;
  if (sink) { const keep = Math.max(0, Math.round(py0 - y)); if (keep > 0) ctx.drawImage(cbShadowOff, 0, 0, c, keep, x, y, c, keep); }   // cut off at the ground
  else ctx.drawImage(cbShadowOff, x, y);
  ctx.globalAlpha = 1;
  if (a && a.kind === 'spit' && t < a.hit) {         // the bolt glows in its mouth
    const k = Math.max(0, (t - a.g0) / (a.hit - a.g0)), [ux, uy] = uv(a.ang), mx = Math.round(px0 + ux * 5), my = Math.round(py0 - 9 + uy * 3), r = 1 + k * 3;
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    ctx.fillStyle = `rgba(154,106,224,${(0.3 + 0.4 * k).toFixed(2)})`; ctx.beginPath(); ctx.arc(mx, my, r + 2, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = `rgba(236,200,255,${(0.5 + 0.5 * k).toFixed(2)})`; ctx.beginPath(); ctx.arc(mx, my, r * 0.6, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }
  // the ember eyes: a faint glow always, flaring as a Rusher winds up its bite
  const eyes = !e.dead && !frozen && S.eyes && S.eyes[anim] && S.eyes[anim][di] && S.eyes[anim][di][fi];
  if (eyes && eyes.length) {
    const flare = a && a.kind === 'bite' && t < a.hit ? Math.min(1, (t - a.g0) / (a.hit - a.g0)) : a && (a.kind === 'charge' || a.kind === 'herd') && t < a.hit ? 0.7 : 0;
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    for (const [px, py] of eyes) {
      ctx.fillStyle = `rgba(255,138,61,${(0.22 + 0.5 * flare).toFixed(2)})`; ctx.fillRect(x + px - 1, y + py - 1, 3, 3);
      if (flare > 0.2) { ctx.fillStyle = `rgba(255,210,122,${(0.35 * flare).toFixed(2)})`; ctx.fillRect(x + px - 2, y + py - 2, 5, 5); }
    }
    ctx.restore();
  }
  // smoke curling off it; when it falls, the smoke lifts away in a last puff
  const motes = e.dead ? 9 : F.big ? 5 : 3, life = e.dead ? 700 : 1000;
  for (let i = 0; i < motes; i++) {
    const s = e.dead ? Math.min(1, (g - e.diedAt) / life + i * 0.03) : ((g + e.seed * 13) / life + i / motes) % 1;
    if (e.dead && s >= 1) continue;
    const mx = px0 + Math.sin(i * 2.3 + e.seed + g / 380) * (F.big ? 9 : 6) * (1 - s * 0.3), my = py0 - lift - (F.top * 0.45) - s * (e.dead ? 22 : 14) - i % 2 * 3;
    ctx.fillStyle = `rgba(${i % 3 ? '74,56,102' : '42,31,61'},${((e.dead ? 0.8 : 0.55) * (1 - s)).toFixed(2)})`;
    ctx.fillRect(Math.round(mx), Math.round(my), i % 3 ? 1 : 2, i % 3 ? 1 : 2);
  }
  if (e.dead) return;
  const w = F.big || e.elite ? 20 : 14, bx = Math.round(e.x - w / 2), by = Math.round(e.y - F.top - 4 - lift);   // its HP
  ctx.fillStyle = '#0c1529'; ctx.fillRect(bx - 1, by - 1, w + 2, 4);
  ctx.fillStyle = e.elite ? '#b48aff' : '#e0503a'; ctx.fillRect(bx, by, Math.max(0, Math.round(w * e.hp / e.max)), 2);
  if (e.marked) { ctx.fillStyle = Math.floor(cb.real / 200) % 2 ? '#ffffff' : '#c8e0ff'; ctx.fillRect(e.x, by - 6, 1, 3); ctx.fillRect(e.x - 1, by - 5, 3, 1); }
  if (g < e.tauntUntil) { ctx.fillStyle = '#ffd45a'; ctx.fillRect(bx + w + 2, by - 3, 1, 3); ctx.fillRect(bx + w + 2, by + 1, 1, 1); }
}
// ---- thorns from the ground (the Thornmother's brambles and roots, and every boss's ground lines and circles): a red line
// or circle on the ground, and at the hit black spikes with violet edges and an amber tip burst up out of it.
const THORN_RUN = 1.1;                              // px per ms the thorns run along a Bramble line
const THORN_ROWS = [[-0.8, 0, 0.8], [-0.4, 0.4]], THORN_CRACKS = [-0.62, 0, 0.62];                          // a broad one is full of them: where they stand across it, by turns, and where the ground cracks
// the Thornmother's own thorns, drawn (thornmother-burst.png): where they stand so that a circle, or a ring round her, is full of them: [across, down, ms later]
const THORN_BURST = 'enemies/thornmother-burst.png';
function cbThicket(r0, r1) {
  const out = r0 ? [] : [[0, 0, 0]];
  for (let r = r0 ? r0 + 14 : Math.min(24, r1 * 0.62), k = 0; r <= r1 - 6; r += 25, k++) {
    const n = Math.max(4, Math.round(2 * Math.PI * r * 0.82 / 28));
    for (let i = 0; i < n; i++) { const a = (i + k * 0.5) / n * Math.PI * 2; out.push([Math.cos(a) * r, Math.sin(a) * r * 0.62, (r - r0) * 0.9 + hash01(i + k * 31) * 50]); }
  }
  return out;
}
function cbThornGround(e, shape, opt) {             // a red line or circle on the ground; at the hit, thorns burst up out of it
  const g0 = cb.g, hit = g0 + opt.tele, o = Object.assign({ thorn: true, ground: true, g0, hit, until: hit + 650, burst: false, shape, seed: Math.floor(Math.random() * 999) }, opt), broad = o.w >= 12;
  o.inArea = (x, y) => shape === 'line' ? segDist({ x, y }, o, { x: o.x + uv(o.ang)[0] * o.len, y: o.y + uv(o.ang)[1] * o.len })[0] <= o.w
    : ((x - o.x) / o.r) ** 2 + ((y - o.y) / (o.r * 0.62)) ** 2 <= 1;
  o.update = () => {
    if (o.burst || cb.g < o.hit || e.dead) return;
    if (shape === 'line') {                          // a line strikes Lio when its running thorns reach him
      const [, k] = segDist({ x: cb.hero.x, y: cb.hero.y }, o, { x: o.x + uv(o.ang)[0] * o.len, y: o.y + uv(o.ang)[1] * o.len });
      if (k * o.len > (cb.g - o.hit) * THORN_RUN + 6) return;
    }
    o.burst = true;
    if (shape === 'circle') cb.shake = { from: cb.real, ms: 120, amp: 2 };
    if (o.linger) gbPuddle(e, o.x, o.y, o.r * 0.85, o.linger, o.ldmg ?? 15, o.look, o.what);
    cbStrikeHero(e, o.inArea, o.what, o.dmg);
  };
  o.draw = ctx => {                                  // the telegraph, filling; then the ground cracked where they burst
    if (cb.g >= o.hit) {
      const fade = Math.max(0, 1 - (cb.g - o.hit) / 650);
      ctx.fillStyle = `rgba(14,10,22,${(0.5 * fade).toFixed(2)})`;
      if (shape === 'line') { const [ux, uy] = uv(o.ang); for (const q of broad ? THORN_CRACKS : [0]) for (let s2 = 4 + Math.abs(q) * 14; s2 < o.len - Math.abs(q) * 9; s2 += 2) ctx.fillRect(Math.round(o.x + ux * s2 - uy * q * o.w + Math.sin(s2 / 3 + o.seed + q * 5) * 1.5), Math.round(o.y + uy * s2 + ux * q * o.w), 2, 1); }
      else if (!o.r0) { ctx.beginPath(); ctx.ellipse(o.x, o.y, o.r * 0.8, o.r * 0.5, 0, 0, Math.PI * 2); ctx.fill(); }
      return;
    }
    if (e.dead) return;
    const f = Math.max(0, Math.min(1, (cb.g - g0) / (o.hit - g0)));
    ctx.save(); ctx.strokeStyle = '#e0503a'; ctx.fillStyle = 'rgba(224,80,58,0.3)'; ctx.lineWidth = 1;
    if (shape === 'line') {
      ctx.translate(o.x, o.y); ctx.rotate(o.ang * Math.PI / 180);
      ctx.strokeRect(0, -o.w + 0.5, o.len, o.w * 2); ctx.fillRect(0, -o.w, o.len * f, o.w * 2);
    } else {
      ctx.beginPath(); ctx.ellipse(o.x, o.y, o.r, o.r * 0.62, 0, 0, Math.PI * 2); ctx.stroke();
      ctx.beginPath(); ctx.ellipse(o.x, o.y, o.r * f, o.r * 0.62 * f, 0, 0, Math.PI * 2); ctx.fill();
    }
    ctx.restore();
  };
  o.drawList = () => {                               // the thorns: a line bursts from her end outward, a circle all at once
    if (cb.g < o.hit - 40) return [];
    if (shape === 'circle' && (o.look ?? 'thorns') === 'thorns' && BOSSES[e.boss]?.hedges)
      return (o.stand ??= cbThicket(o.r0 ?? 0, o.r)).map(([dx, dy, late]) => ({ y: o.y + dy, draw: ctx => { const f = Math.floor((cb.g - o.hit - late) / 83); if (f >= 0 && f < 6) blit(ctx, THORN_BURST, f * 60, 0, 60, 52, Math.round(o.x + dx) - 30, Math.round(o.y + dy) - 39); } }));
    const spots = [];
    if (shape === 'line') { const [ux, uy] = uv(o.ang), each = broad ? Math.max(9, o.len * 2.5 / 64) : 7; for (let s = 10, i = 0; s < o.len; s += each, i++) for (const q of broad ? THORN_ROWS[i % 2] : [0]) { const k = o.seed + s + q * 40; spots.push([o.x + ux * s - uy * q * o.w + (hash01(k) - 0.5) * 6, o.y + uy * s + ux * q * o.w + (hash01(k + 9) - 0.5) * 4, s / THORN_RUN]); } }
    else for (let i = 0; i < 7; i++) { const a = hash01(o.seed + i) * Math.PI * 2, r = (i ? 0.35 + 0.55 * hash01(o.seed + i + 20) : 0) * o.r; spots.push([o.x + Math.cos(a) * r, o.y + Math.sin(a) * r * 0.62, i * 15]); }
    return spots.map(([x, y, delay], i) => ({ y, draw: ctx => cbThornSpike(ctx, x, y, cb.g - o.hit - delay, 10 + hash01(o.seed + i * 3) * (shape === 'line' ? 6 : 8), i, GB_LOOK[o.look || 'thorns']) }));
  };
  cb.objs.push(o);
  return o;
}
function cbThornSpike(ctx, x, y, t, h, i, pal = GB_LOOK.thorns) {         // one thorn: shoots up, holds, sinks back
  if (t < 0 || t > 600) return;
  const k = t < 60 ? t / 60 : t < 380 ? 1 : 1 - (t - 380) / 220, H = Math.round(h * k), X = Math.round(x), Y = Math.round(y), lean = i % 3 - 1;
  if (H < 2) return;
  groundShadow(ctx, X, Y + 1, 4.5, 1);
  for (let r = 0; r < H; r++) {                      // widest at the root, a point at the top, leaning a little; lit from the left
    const w = Math.max(0, Math.round(3.5 * (1 - r / H))), cx = X + Math.round(lean * r / H * 3);
    ctx.fillStyle = pal[0]; ctx.fillRect(cx - w - 1, Y - r, w * 2 + 3, 1);
    ctx.fillStyle = pal[1]; ctx.fillRect(cx - w, Y - r, w * 2 + 1, 1);
    ctx.fillStyle = pal[2]; ctx.fillRect(cx - w, Y - r, 1, 1);
    if (w > 1) { ctx.fillStyle = pal[0]; ctx.globalAlpha = 0.6; ctx.fillRect(cx + w, Y - r, 1, 1); ctx.globalAlpha = 1; }
  }
  ctx.fillStyle = pal[0]; ctx.fillRect(X + lean * 3, Y - H - 1, 1, 1);
  if (i % 2 === 0) { ctx.fillStyle = pal[3]; ctx.fillRect(X + lean * 3, Y - H, 1, 1); ctx.fillStyle = pal[2]; ctx.fillRect(X + lean * 3, Y - H + 1, 1, 1); }
  if (t < 140 && i % 3 === 0) { ctx.fillStyle = `rgba(255,210,122,${(1 - t / 140).toFixed(2)})`; ctx.fillRect(X + lean * 3 + 2, Y - H - 2, 1, 1); }   // an amber spark flies off
}
