// Keeper of the Light preview page: the Echo of the Last Night's moves. In the floor of drowned Concord's council hall lies an oval of brass, and an oval has two places where one
// hears everything: what is said at the one, the brass brings to the other, all of it, and all at once; and beyond the brass it runs on, to the end of the floor. At the one stands the table, and it leans on that; at the other lies the
// Listening Stone. So in this hall everything comes back, and it is Lio who answers. The same moves as in the game, with its measures (game/scripts/actors/last_night.gd,
// whispers.gd; pictures: art/src/handdrawn/echo/things.py). Lio walks here at 64 px a second, there at 76: so whatever he has to walk out of, or to, takes its time here, and
// what runs after him is slower, by as much. The hall lies on its side, the table at its left, the Stone at its right. What it shares with other fights is in combat-bedtime.js,
// combat-troll.js and combat-scorpion.js. Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const LN_SHAPES = ['fistontable', 'offtable', 'threebooms', 'everybody', 'pointbypoint', 'lastword'];
const LN_PIC = Object.fromEntries(['hall', 'stone', 'knot', 'burst', 'ghost', 'shout', 'balloon', 'lamp', 'column', 'fist', 'arc', 'bang', 'medal', 'shard', 'puff', 'word'].map(k => [k, `enemies/echo-${k}.png`]));
// its states: ms, the action, and which of its drawings are up over that time (null: it loops)
const LN_OWN = {
  waits: [1000, 'rise', [0]], rises: [1000, 'rise', [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9]], raises: [850, 'shout_windup', [0, 1, 2, 3]], shouts: [498, 'shout', [0, 1, 2, 3, 4, 5]], leans: [6800, 'idle', null],
  hears: [332, 'heard', [0, 1, 2, 3]], deaf: [2700, 'deaf', null], recovers: [249, 'recover', [0, 1, 2]], swings: [880, 'sweep_windup', [0, 1, 2]], sweeps: [415, 'sweep', [0, 1, 2, 3, 4]], echoes: [640, 'idle', null],
  aims: [820, 'reach_windup', [0, 1, 1, 2]], reaches: [332, 'reach', [0, 1, 2, 3]], lies: [1900, 'reach', [3]], beckons: [249, 'call_windup', [0, 1, 2]], calls: [10200, 'call', null],
  struck: [249, 'struck', [0, 1, 2]], dizzy: [2500, 'dizzy', null], counts: [1060, 'sweep_windup', [0, 1, 1, 2, 2]], flings: [415, 'sweep', [0, 1, 2, 3, 4]], once_more: [355, 'sweep_windup', [1, 2]],
  rears: [1200, 'both_windup', [0, 1, 2, 3, 3]], both: [498, 'both', [0, 1, 2, 3, 4, 5]], volleys: [332, 'volley', [0, 1, 2, 3]],
};
const LN_TURNS = [['shout', 'reach', 'call', 'shout', 'fling'], ['night', 'reach', 'call', 'night', 'fling']];            // in turn; in its second half
const LN_SOFT = { hears: 1.5, deaf: 1.5, recovers: 1.5, struck: 1.5, dizzy: 1.5, lies: 1.25 }, LN_HURT = { heard: 0.05, last: 0.1, medals: 0.065, seat: 0.04 };           // so much a blow does then; and of its HP: what an answer does to it
const LN_STEP = 83, LN_RED = '#e4304c', LN_LETTERS = 'BOMHEY!', LN_LOUD = [0], LN_SMOKE = [1], LN_GOLD = [2, 3];            // ms: a drawing; splinters: of a shout, of the Echo, and of an answer
const LN_MID = [120, 172], LN_HALF = 200, LN_LONG = 172, LN_TABLE = [18, 172], LN_STONE = [222, 172], LN_WHOLE = 400, LN_OUT = 470, LN_START = [120, 240], LN_ROOM = [62, 297];     // px over the ground: from the middle to the brass, across, and up and down; and from the table to the Stone by the brass, whichever way; so far it runs on beyond it; where Lio stands at first; and all of the floor, from the rail to the step
const LN_SEATS = [[-18, 98], [120, 76], [258, 98], [-27, 253], [120, 278], [267, 253]], LN_BESIDE = [-10, 10, 10, -10, -10, 10], LN_MEDAL = [0, 2, 4, 5, 3, 1];          // at the back human, dwarf, merfolk, before us beastkin, orc, elf; px: there stands each one's lamp; and whose medal is whose
const LN_POSTS = [[106, 115], [134, 223]], LN_COLUMN = 14;                                                                  // the columns' feet; px: half as broad as one
const LN_BOARD = [27, 14], LN_BANG = 92, LN_ARM = 132, LN_ROUND = 102, LN_BACK = [1, 2], LN_CLOSE = 118, LN_PATIENT = 6400;  // px over the ground: the table; so far its fist on it is felt; so far its arm goes round, and so many degrees to either side; so often that comes back; who stands nearer than this is swept off, but not more often than this
const LN_SPEAKS = 0.155, LN_WEAKLY = 0.14, LN_ANSWERS = 0.2, LN_QUICKER = 1.2, LN_LAST = 2;                             // px a ms, over the ground: its word, what goes home unanswered, and an answer; and so much quicker is each that comes after, and so often it answers back
const LN_ALL = 760;                                                                                                        // px over the ground: from either place to the end of all that is seen
const LN_HOLDS = 1080, LN_KNOT = 80, LN_HIGH = 20, LN_BAND = { shout: [16, 12], weak: [11, 6] }, LN_CALM = 24;             // ms: so long it stands on the Stone; px: so far it is felt, and so high it hangs; a ring is so broad to either side, and its middle so far behind its front; but not on the Stone
const LN_FISTS = [62, 54, 46, 38, 30], LN_FALLS = [880, 680, 600, 530, 470], LN_SOON = 560, LN_AFTER = 380, LN_HAUNTS = [1500, 2300], LN_BEYOND = 1140, LN_LISTENS = 600, LN_NEARBY = 31, LN_EACH = 2250, LN_LOUDER = 440;  // px: its fist, and that again and again; ms: so long each is on its way; so soon the second sets out, and so long after that the next; so often one comes by itself in its second half, as the hall waits for its word, and as they shout, and always on him who stands beyond the brass; so long he listens, and from where; so often they all shout; so much longer it holds its ears for each who has been heard
const LN_BALLOON = [20, 14], LN_FLIES = [0.088, 0.076], LN_MANY = [6, 10], LN_ALOFT = 18;                                            // px: a balloon, and each of the two that come back from the wall; px a ms; at least so many at a time; px: so high
const LN_FLING = 0.126, LN_HOME = 0.181, LN_SALVOS = [2, 3], LN_SALVO = 770, LN_PLOUGH = 20;                             // px a ms: the medals, and as they fly home golden; so often they fly, one half and the other; ms: from one time to the next; px: each ploughs through the air as broad as this, to either side
const LN_BLOWS = { boom: [60, 0], shout: [36, 0], weak: [18, 0], burst: [60, 26], sweep: [60, 44], swept: [42, 0], fist0: [60, 26], fist1: [60, 0], fist2: [48, 0], fist3: [42, 0], fist4: [36, 0], balloon0: [28, 0], balloon1: [18, 0], medal: [30, 0] };          // how far, and how high, it throws Lio

const lnOf = () => cb.council ??= { on: false, late: false, turn: 0, spoke: false, lasts: 0, quicker: 1, swept: -1e9, backs: 0, fists: 0, fistAt: 0, hand: null, beyond: 0, quiet: null, mark: null, ways: [], salvo: 0, home: 0, gold: -1, hit: 0, sees: null, knows: false,
  night: { comes: 0, goes: 0, word: null, answer: null, falling: false, lifting: false }, seats: LN_SEATS.map(([x, y], i) => ({ i, x, y, part: '', since: 0, heard: false, listened: 0, shouts: 0, flame: 0 })) };
const lnIt = () => cb.enemies.find(o => o.boss && BOSSES[o.boss].council);
const lnAct = e => e?.act?.kind === 'council' ? e.act : null;
const lnMove = id => gbAbility(BOSSES[lnIt().boss], id);
const lnAll = k => cb.objs.filter(o => o.council === k && o.until > cb.g);
const lnBusy = () => cb.objs.some(o => ['sound', 'knot', 'medals'].includes(o.council) && o.until > cb.g && !o.last && !o.there);                                 // something of it is still under way, and will come back
const lnHeard = () => cb.council ? cb.council.seats.filter(s => s.heard).length : 0;
const lnShakes = (amp, ms) => { cb.shake = { from: cb.real, ms, amp }; };
const lnRim = (x, y) => Math.hypot((x - LN_MID[0]) / LN_HALF, (y - LN_MID[1]) / (LN_LONG * SS_FLAT));                      // how far out it is: 1 is the brass
const lnHall = (x, y, pad) => y >= LN_ROOM[0] + pad && y <= LN_ROOM[1] - pad;                                              // inArena
const lnOnFloor = (x, y) => avKept([CB.L + 12, LN_ROOM[0] + 8, CB.R - 12, LN_ROOM[1] - 6], x, y);
const lnWithin = (x, y, much = 0.92) => { const r = lnRim(x, y); return r <= much ? [x, y] : [LN_MID[0] + (x - LN_MID[0]) * much / r, LN_MID[1] + (y - LN_MID[1]) * much / r]; };
const lnOver = ([x, y]) => [x - LN_MID[0], (y - LN_MID[1]) / SS_FLAT], lnSeen = (x, y) => [LN_MID[0] + x, LN_MID[1] + y * SS_FLAT];                    // a place on the picture, over the ground, from the hall's middle; and back
const lnThere = s => lnWithin(s.x, s.y, 0.9);                                                                              // where one stands to listen to them
function lnOn(e, x, y) {                               // a blow meets it anywhere round the table, and on its fist, where that lies (nearOn)
  const edge = (cx, cy, w, d) => { const q = Math.hypot((x - cx) / w, (y - cy) / d); return q <= 1 ? { x, y } : { x: cx + (x - cx) / q, y: cy + (y - cy) / q }; }, a = edge(e.x, e.y, ...LN_BOARD), f = cb.council?.hand;
  if (!f?.lies()) return a; const b = edge(f.x, f.y, 18, 10); return Math.hypot(b.x - x, b.y - y) < Math.hypot(a.x - x, a.y - y) ? b : a;
}
const lnHarms = (move, what, dmg, inside, x, y) => cb.hero.held || ssAloft(cb.hero) || lnIt()?.dead ? false : ssHarms(move, what, dmg, inside, x, y, lnIt(), LN_BLOWS);
const lnHurts = (e, how, what, note, more = 0) => cbHit(e, { what, dmg: e.max * (LN_HURT[how] + more), tier: 'heavy', el: 'gold', src: [e.x, e.y + 6], note, own: true });
function lnHurt(e, h, notes) { const k = cb.council && BOSSES[e.boss]?.council && !h.own ? LN_SOFT[lnAct(e)?.st] : null; if (k) { h.dmg = Math.round(h.dmg * k); notes.push(k > 1.3 ? 'IT HEARS NOTHING: +50%' : 'ITS FIST: +25%'); } }          // a blow on it (cbHit)

// ---- what is red on the floor
const lnRed = M => { M.red = LN_RED; return M; }, lnDisc = (x, y, r) => lnRed(ssDisc(x, y, r));
const lnBang = r => { lnOf().mark = lnDisc(...LN_TABLE, r); };
function lnFan(e) { const K = lnOf(); if (K.mark?.fan === e.aim && K.mark.landed === null) return; K.mark = Object.assign(lnRed(ssFan(...LN_TABLE, LN_ARM, e.aim, LN_ROUND)), { fan: e.aim, fill: K.mark?.fan !== undefined && K.mark.landed === null ? K.mark.fill : 0 }); }

// ---- how it goes on
function lnStart(e, A) {
  const K = lnOf(), h = cb.hero, a = e.act = { kind: 'council', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true }; let id = 'sweep'; if (!K.on) { lnBegins(e, a); return; }
  if (!K.late && e.phase > 1 && !lnBusy()) { K.late = true; K.turn = 0; }
  if (ssFar(h.x, h.y, ...LN_TABLE) >= LN_CLOSE || cb.g - K.swept <= LN_PATIENT) {
    const turns = LN_TURNS[K.late ? 1 : 0]; id = turns[K.turn % turns.length]; if (id === 'call' && lnHeard() > 4) id = 'fling';                       // (hardly anybody is left who would shout)
    if (['shout', 'night', 'fling'].includes(id) && lnBusy()) id = 'reach'; else K.turn++;
  }
  a.A = lnMove(id); ssLooks(e);
  if (id === 'shout') { lnBang(LN_BANG); lnEnter(e, a, 'raises'); } else if (id === 'night') { lnBang(LN_BANG * 1.2); K.lasts = LN_LAST; lnEnter(e, a, 'rears'); }
  else if (id === 'sweep') { K.swept = cb.g; K.backs = LN_BACK[K.late ? 1 : 0]; lnFan(e); lnEnter(e, a, 'swings'); } else if (id === 'reach') { K.hand = lnFist(0, h.x, h.y, LN_FALLS[0], 300); K.fists = 1; K.fistAt = cb.g + LN_SOON; lnEnter(e, a, 'aims'); }
  else if (id === 'call') lnEnter(e, a, 'beckons'); else { K.salvo = 0; K.ways = [{ set: 0, g0: cb.g, ms: LN_OWN.counts[0], landed: null }]; lnEnter(e, a, 'counts'); }
}
function lnEnter(e, a, st) { a.st = st; a.g0 = cb.g; a.did = false; e.since = cb.g; }
function lnInto(e, st) {                               // whatever it was about to do
  const a = lnAct(e) ?? (e.act = { kind: 'council', A: lnMove('shout'), g0: cb.g, hit: Infinity, x: e.x, y: e.y, struck: true }); a.end = Infinity; a.rest = undefined; lnEnter(e, a, st);
}
function lnRests(a, ms) { lnOf().mark = null; a.end = cb.g; a.rest = ms; }
const lnLong = st => LN_OWN[st][0] + (st === 'deaf' ? LN_LOUDER * lnHeard() + (lnOf().quicker > 1.3 ? 1500 : 0) : 0);
function lnBegins(e, a) {                              // a table in an empty hall
  const K = lnOf(); K.on = true; e.away = false; e.outside = true; [e.x, e.y] = LN_TABLE; e.aim = 90; ssTurned(e); PILLARS.length = 0;
  for (const box of [[100, 118, 12, 6], [128, 226, 12, 6], [LN_TABLE[0] - 22, LN_TABLE[1] + 7, 44, 15]]) PILLARS.push(Object.assign(box, { hall: true })); if (blocked(cb.hero.x, cb.hero.y, 4)) [cb.hero.x, cb.hero.y] = LN_START;
  bdAdd({ council: 'air', over: true, update: step => lnLives(step), draw: lnAir }); for (const s of K.seats) bdAdd({ council: 'seat', sortY: () => s.y, draw: ctx => lnSeat(ctx, s) });
  LN_POSTS.forEach(([x, y], i) => bdAdd({ council: 'air', sortY: () => y + 3.1, draw: ctx => lnDark(ctx, x, y, q => blit(q, LN_PIC.column, i * 44, 0, 44, 68, x - 22, y - 53)) }));
  for (const near of [false, true]) bdAdd({ council: 'air', sortY: () => e.y + (near ? 0.2 : -0.2), draw: ctx => { if (!e.dead && lnAct(e)?.st === 'dizzy') ssRing(ctx, e.x, e.y - 64, near); } }); lnEnter(e, a, 'waits');
}
function lnStepOn(e, step) {                           // one step of a move; at its end it rests (gbStep)
  const K = lnOf(), a = e.act, st = a.st, ms = cb.g - a.g0, all = lnLong(st), k = bdHeld(ms / all, 0, 1), over = ms >= all, next = s => lnEnter(e, a, s), rest = BOSSES[e.boss].rest[K.late ? 1 : 0];
  switch (st) {
    case 'waits': if (over) next('rises'); break;
    case 'rises': if (!a.did && k > 0.6) { a.did = true; lnShakes(4, 500); for (const x of [-24, 0, 24]) lnPuff(LN_TABLE[0] + x, LN_TABLE[1] - 10, 2); } if (over) { e.outside = false; lnRests(a, 320); } break;
    case 'raises': case 'rears': if (k < 0.7) ssLooks(e); K.mark.fill = k; if (over) { ssTurned(e); next(st === 'raises' ? 'shouts' : 'both'); } break;
    case 'shouts': case 'both': if (!a.did && ms >= LN_STEP * 2) lnSpeaks(e, a, LN_SPEAKS); if (!over) break; if (st === 'shouts' && K.spoke) lnRests(a, rest); else { K.spoke = true; next('leans'); } break;           // it wants to hear what comes of it
    case 'leans': ssLooks(e); if (lnBusy()) lnHaunts(LN_HAUNTS[0]); if (over || !lnBusy()) lnRests(a, rest); break;
    case 'volleys': if (!a.did && ms >= LN_STEP) lnSpeaks(e, a, LN_SPEAKS * K.quicker); if (over) next('leans'); break;
    case 'hears': if (over) next('deaf'); break;
    case 'deaf': case 'dizzy': if (over) { K.quicker = 1; next('recovers'); } break;
    case 'recovers': if (over) lnRests(a, 180); break;
    case 'swings': if (k < 0.5) { ssLooks(e); lnFan(e); } K.mark.fill = k; if (over) { ssTurned(e); next('sweeps'); } break;
    case 'sweeps': if (!a.did && ms >= LN_STEP) lnSweeps(e, a, false); if (over) { K.mark = null; lnFan(e); next('echoes'); } break;
    case 'echoes': K.mark.fill = k; if (over) { lnSweeps(e, a, true); const M = K.mark; if (--K.backs > 0) { K.mark = null; lnFan(e); next('echoes'); } else { lnRests(a, rest); K.mark = M; } } break;          // and that comes back, too
    case 'aims': ssLooks(e); lnEchoes(e); if (over) { ssTurned(e); next('reaches'); } break;
    case 'reaches': lnEchoes(e); if (over) next('lies'); break;
    case 'lies':
      ssLooks(e); lnEchoes(e);
      if (over) { const [ux, uy] = uv(e.view * 45); lnLetsGo(); lnPuff(e.x + ux * 24, e.y + uy * 12 - 16, 1); lnRests(a, rest); } break;
    case 'beckons': if (over) lnCalls(e, a); break;
    case 'calls': ssLooks(e); lnHaunts(LN_HAUNTS[1]); lnGoesRound(e, step); if (a.st === 'calls' && over) { lnHush(); lnRests(a, rest); } break;
    case 'struck': if (over) next('dizzy'); break;
    case 'counts': if (k < 0.6) ssLooks(e); if (over) { ssTurned(e); next('flings'); } break;
    case 'flings':                                     // out they go; and as they fly the floor turns red between them
      if (!a.did && ms >= LN_STEP) { a.did = true; for (const w of K.ways) w.landed ??= cb.g; lnMedals(K.salvo++ % 2); if (K.salvo < LN_SALVOS[K.late ? 1 : 0]) K.ways.push({ set: K.salvo % 2, g0: cb.g, ms: LN_SALVO, landed: null }); }
      if (over) { if (K.salvo < LN_SALVOS[K.late ? 1 : 0]) next('once_more'); else lnRests(a, rest); } break;
    case 'once_more': if (over) next('flings'); break;
  }
}
function lnPose(e, a, t = cb.g) {                      // which of its drawings is up: [action, drawing]
  const [, act, seen] = LN_OWN[a.st], ms = Math.max(0, t - a.g0); if (!seen) { const [, n, d] = BOSSES[e.boss].anims[act]; return [act, Math.floor(ms / d) % n]; } return [act, seen[Math.min(seen.length - 1, Math.floor(ms / lnLong(a.st) * seen.length))]];
}
function lnLives(step) {                               // whatever it does: the night runs with its last word, and the day comes back with the answer; and beyond the brass nobody answers: there what it has said comes down on him, again and again
  const K = lnOf(), N = K.night, e = lnIt(), h = cb.hero; if (!e || e.dead || e.outside || lnRim(h.x, h.y) < 1.04) K.beyond = cb.g + LN_BEYOND / 2; else if (cb.g >= K.beyond) { K.beyond = cb.g + LN_BEYOND; lnFist(1, ...bdAhead(h, 240), LN_FALLS[1] + 120, 0, 360); }
  if (K.ways.length) K.ways = K.ways.filter(w => w.landed === null || cb.g - w.landed < 90);
  if (N.falling) { N.comes = N.word?.until > cb.g ? N.word.gone : N.comes + 0.143 * step; if (N.comes > LN_ALL) { N.comes = LN_ALL; N.falling = false; } }          // (either is gone before the whole hall is crossed)
  if (N.lifting) { N.goes = N.answer?.until > cb.g ? N.answer.gone : N.goes + LN_ANSWERS * step; if (N.goes > LN_ALL) lnDawns(); }
  for (const s of K.seats) s.flame = s.heard ? 2 : lnNightAt(s.x, s.y) ? 1 : 0;
}
const lnDawns = () => Object.assign(lnOf().night, { comes: 0, goes: 0, falling: false, lifting: false });
const lnNightAt = (x, y) => { const N = cb.council.night; return N.comes > 0 && ssFar(x, y, ...LN_TABLE) < N.comes && ssFar(x, y, ...LN_STONE) >= N.goes; };

// ---- its word, and Lio's
function lnSpeaks(e, a, v) {
  const K = lnOf(), A = lnMove(a.st === 'shouts' ? 'shout' : 'night'), night = a.st !== 'shouts', M = K.mark, [x, y] = LN_TABLE; a.did = true;
  if (M) { M.fill = 1; M.landed = cb.g; lnHarms('boom', A.name, A.dmg, (px, py) => M.holds(Math.round(px), Math.round(py)), x, y); }
  lnShakes(night ? 7 : 5, 380); lnBooms(x, y, a.st === 'both' ? 0 : 1); lnShards(x, y, 16, [...LN_LOUD, ...LN_SMOKE], 18, 44); lnSays(x, y - 66, 'BOOM!');
  const s = lnSound('shout', LN_TABLE, v); if (night) K.fistAt = cb.g + 900; if (night) Object.assign(K.night, { word: s, falling: true, lifting: false, comes: 0, goes: 0 }); cbLog(`${A.name.padEnd(15)}  it runs out, and it will come back: to the Listening Stone`);
}
function lnArrives(o) {                                // something has got to where it was going
  const K = lnOf(), e = lnIt(); if (!e || e.dead) return;
  if (o.council === 'medals') { if (!o.back) { K.home |= 1 << o.set; const k = lnAll('knot')[0]; if (k) { k.more(); lnShards(...LN_STONE, 6, LN_LOUD, 12 + LN_HIGH, 10); } else { K.home = 1 << o.set; lnKnot('medals', LN_HOLDS + LN_SALVO * (LN_SALVOS[K.late ? 1 : 0] - 1)); } } else if (o.gold && !lnAll('medals').some(q => q.gold)) { lnLetsGo(); lnHush(); lnShards(...LN_TABLE, 18, LN_GOLD, 30, 18); lnInto(e, 'struck'); lnHurts(e, 'medals', 'Six points', 'they are home: DIZZY'); } return; }          // there it has its six points back
  if (o.kind === 'shout') { lnKnot('shout'); return; } if (o.kind !== 'answer') return;
  if (K.lasts > 0) { K.lasts--; K.quicker *= LN_QUICKER; lnLetsGo(); lnBang(LN_BANG); lnInto(e, 'volleys'); cbLog('  It has to have the last word'); return; }
  lnLetsGo(); lnHush(); lnShards(...LN_TABLE, 16, LN_GOLD, 30, 18); lnSays(LN_TABLE[0], LN_TABLE[1] - 70, 'HEY!', 2); lnShakes(5, 300); lnInto(e, 'hears');                       // somebody has answered. It has never happened before
  const last = K.quicker > 1.3; lnHurts(e, last ? 'last' : 'heard', 'An answer', last ? 'it has nothing left to say: STRIKE' : 'it holds its ears: STRIKE', 0.006 * lnHeard());
}
function lnAnswered(knot) {
  const K = lnOf(), h = cb.hero; K.gold = cb.g + 1200; lnSays(h.x, h.y - 44, 'HEY!', 2); lnShakes(3, 200); cbLog(`HEY!            ${knot.what === 'medals' ? 'they fly home, golden' : 'and that runs back to it'}`);
  for (const s of K.seats) if (s.heard && s.part === '') lnDoes(s, 'heard');                                               // and all who have been heard say it with him
  if (knot.what === 'medals') { for (const o of lnAll('medals')) o.back = o.gold = true; for (const set of [0, 1]) if (K.home >> set & 1) lnMedals(set, true, true); return; } const s = lnSound('answer', LN_STONE, LN_ANSWERS * K.quicker); if (K.night.comes > 0) Object.assign(K.night, { answer: s, lifting: true });
}
function lnUnanswered(knot) { const K = lnOf(); K.lasts = 0; K.quicker = 1; if (knot.what === 'medals') [0, 1].filter(set => K.home >> set & 1).forEach((set, n) => cbAt(cb.g + n * LN_SALVO, () => { if (!lnIt()?.dead) lnMedals(set, true); })); else lnSound('weak', LN_STONE, LN_WEAKLY); }

// a sound is a ring as it runs out. The brass throws each bit of it back, and because that is an oval, all of them get to the other place at the same moment; but it is loud, and beyond the brass it runs on. Behind a column it has gaps
const LN_RAYS = 240, LN_LOOK = { shout: [[28, '#30708e', 1], [21, '#30708e', 2], [14, '#70d4e2', 2], [7, '#70d4e2', 3], [0, '#f0feff', 2]], weak: [[14, '#48407a', 1], [7, '#665fa2', 2], [0, '#8ea4d0', 2]], answer: [[11, '#c67e2c', 2], [5.5, '#faca54', 2], [0, '#fff6d0', 2]] };
function lnSound(kind, from, v, last = false) {
  const home = lnOver(from), goal = lnOver(from === LN_STONE ? LN_TABLE : LN_STONE), c = Math.hypot(...home), base = Math.atan2(goal[1] - home[1], goal[0] - home[0]), feet = LN_POSTS.map(lnOver), rays = [];
  const meets = (x, y, ux, uy, most) => { let near = Infinity; for (const [qx, qy] of feet) { const along = (qx - x) * ux + (qy - y) * uy, off = Math.abs((qx - x) * uy - (qy - y) * ux); if (off < LN_COLUMN && along > 0 && along < most) near = Math.min(near, along - Math.sqrt(LN_COLUMN ** 2 - off * off)); } return near; };
  for (let i = 0; i < LN_RAYS; i++) {                  // of each bit of it: which way it goes, where the brass throws it back, after so many px, and after how many a column stops it (or none)
    const t = Math.PI + 2 * Math.PI * i / LN_RAYS, ux = Math.cos(base + t), uy = Math.sin(base + t), wall = (LN_HALF ** 2 - c * c) / (LN_HALF - c * Math.cos(t)), tx = home[0] + ux * wall, ty = home[1] + uy * wall, rest = LN_WHOLE - wall, bx = (goal[0] - tx) / rest, by = (goal[1] - ty) / rest;
    rays.push({ ux, uy, tx, ty, bx, by, wall, stop: Math.min(meets(home[0], home[1], ux, uy, wall), wall + meets(tx, ty, bx, by, rest)) });
  }
  const at = (r, s) => s <= r.wall ? [home[0] + r.ux * s, home[1] + r.uy * s] : [r.tx + r.bx * (s - r.wall), r.ty + r.by * (s - r.wall)];
  const on = (r, s) => [home[0] + r.ux * s, home[1] + r.uy * s], outside = r => { if (o.gone <= r.wall || r.stop <= r.wall) return false; const [x, y] = lnSeen(...on(r, o.gone)); return x > CB.L - 24 && x < CB.R + 24 && y >= LN_ROOM[0] && y <= LN_ROOM[1]; };          // and what of it runs on
  const o = bdAdd({ council: 'sound', ground: true, kind, last, there: false, gone: 6, x: from[0], y: from[1] }), [band, deep] = LN_BAND[kind] ?? [0, 0]; let runs = [], beyond = [], cut = -999;
  const ray = (x, y) => rays[(Math.round((Math.atan2(y - home[1], x - home[0]) - base - Math.PI) / (2 * Math.PI) * LN_RAYS) % LN_RAYS + LN_RAYS) % LN_RAYS];
  const meet = (x, y) => {                             // it comes by whoever stands there twice, as it runs out, and as it comes back from the brass (beyond it only once): which way, how near its middle is, and whether a column keeps it off
    const [gx, gy] = lnOver([x, y]), s = o.gone - deep, out = Math.hypot(gx - home[0], gy - home[1]) || 1; if (lnRim(x, y) > 1) { const r = ray(gx, gy); return [r.stop > r.wall ? Math.abs(out - s) : Infinity, (gx - home[0]) / out, (gy - home[1]) / out]; } if (o.there) return [Infinity, 0, 0];
    const back = Math.hypot(gx - goal[0], gy - goal[1]) || 1, ux = (gx - goal[0]) / back, uy = (gy - goal[1]) / back, far = (LN_HALF ** 2 - c * c) / (LN_HALF + c * (ux * Math.cos(base) + uy * Math.sin(base)));
    const both = [[out, ray(gx, gy), (gx - home[0]) / out, (gy - home[1]) / out], [LN_WHOLE - back, ray(goal[0] + ux * far, goal[1] + uy * far), -ux, -uy]].map(([q, r, wx, wy]) => [r.stop > q ? Math.abs(q - s) : Infinity, wx, wy]); return both[0][0] <= both[1][0] ? both[0] : both[1];
  };
  o.near = null; o.band = band; o.dist = (x, y) => meet(x, y)[0];
  o.way = (x, y) => { const [, wx, wy] = meet(x, y); return [wx, wy * SS_FLAT]; };                                      // which way it goes there
  o.update = step => {
    o.gone += v * step; const h = cb.hero, K = lnOf(); if (o.gone >= LN_WHOLE - 4 && !o.there) { o.there = true; if (last) K.gold = cb.g + 9000; else lnArrives(o); } if (o.gone >= LN_OUT) { o.until = cb.g; return; }
    if (kind === 'answer' || cb.g < K.hit) return; const [wx, wy] = o.way(h.x, h.y), A = lnMove('shout');
    if (lnHarms(kind, kind === 'shout' ? 'Its word' : 'What comes back', kind === 'shout' ? A.ring : A.home, (x, y) => ssFar(x, y, ...LN_STONE) > LN_CALM && o.dist(x, y) < band, h.x - wx * 8, h.y - wy * 8)) K.hit = cb.g + 600;
  };
  const cuts = (where, shows) => {                     // its teeth are cut anew with each drawing, as long as it grows
    const got = []; let run = [], side = 1, since = Infinity, was = where(rays[0], o.gone); const tooth = kind === 'answer' ? 4 : 7;
    for (let i = 0; i <= LN_RAYS; i++) {
      const r = rays[i % LN_RAYS], q = where(r, o.gone); since += Math.hypot(q[0] - was[0], (q[1] - was[1]) * SS_FLAT); was = q; if (!shows(r)) { if (run.length > 1) got.push(run); run = []; continue; }
      if (!run.length || since >= tooth || i === LN_RAYS || !shows(rays[(i + 1) % LN_RAYS])) { run.push([r, side]); side = -side; since = 0; }
    }
    if (run.length > 1) got.push(run); return got;
  };
  o.floor = ctx => {
    if (cb.g - cut >= LN_STEP) { cut = cb.g; runs = o.there ? [] : cuts(at, r => o.gone <= r.stop); beyond = cuts(on, outside); }
    for (const [back, tone, w] of LN_LOOK[kind]) { const s = o.gone - back; if (s < 5) continue; ctx.fillStyle = tone; for (const [all, where] of [[runs, at], [beyond, on]]) for (const run of all) { let was = null; for (const [r, side] of run) {
      let q = where(r, s); if (kind !== 'answer') { const [nx, ny] = where(r, s + 1); q = where(r, Math.max(1, s + side * (kind === 'shout' ? 3 : 2) / Math.max(0.4, Math.hypot(nx - q[0], (ny - q[1]) * SS_FLAT)))); }
      q = lnSeen(...q).map(Math.round); if (was) lnStroke(ctx, ...was, ...q, w); was = q; } } }
    ctx.fillStyle = LN_LOOK[kind].at(-1)[1]; rays.forEach((r, i) => { if (i % 2 === 0 && Math.abs(o.gone - r.wall) < 5 && o.gone < r.stop) { const [x, y] = lnSeen(r.tx, r.ty); ctx.fillRect(Math.round(x) + i % 5 - 2, Math.round(y) + i % 3 - 2, 2, 2); } });          // it strikes sparks from the brass
  };
  return o;
}
function lnStroke(ctx, x0, y0, x1, y1, w) {            // from there to there, pixel by pixel, in as few pieces as it takes
  const dx = x1 - x0, dy = y1 - y0, flat = Math.abs(dx) >= Math.abs(dy), n = Math.max(Math.abs(dx), Math.abs(dy)); if (!n) { ctx.fillRect(x0, y0, w, w); return; }
  let from = 0, was = flat ? y0 : x0; const s = Math.sign(flat ? dx : dy), o = flat ? x0 : y0;
  for (let i = 1; i <= n + 1; i++) { const q = i > n ? NaN : Math.round(flat ? y0 + dy * i / n : x0 + dx * i / n); if (q === was) continue; const a = Math.min(o + s * from, o + s * (i - 1)), long = i - from; if (flat) ctx.fillRect(a, was, long, w); else ctx.fillRect(was, a, w, long); from = i; was = q; }
}
function lnKnot(what, holds = LN_HOLDS) {              // all of it in one place, for a moment. It waits for an answer; without one it bursts, and goes home the way it came
  const g0 = cb.g, [x, y] = LN_STONE, ring = lnDisc(x, y, LN_KNOT), o = bdAdd({ council: 'knot', first: true, what, x, y, ring, sortY: () => y + 0.5 }); let done = false, more = -1e9; o.more = () => { more = cb.g; };
  const bursts = gold => { done = true; o.until = cb.g; const q = lnOnce('burst', 84, 84, 42, 60 + LN_HIGH, 4, 70, x, y, gold ? 1 : 0); q.over = true; q.sortY = null; lnShards(x, y, 18, gold ? LN_GOLD : LN_LOUD, 12 + LN_HIGH, gold ? 12 : 34); if (!gold) lnBooms(x, y, 2); };
  o.update = () => { const ms = cb.g - g0; ring.fill = ms / holds; if (ms < holds || done) return; ring.landed = cb.g; lnHarms('burst', 'It bursts', lnMove('shout').burst, (px, py) => ssFar(px, py, x, y) <= LN_KNOT, x, y); lnShakes(5, 260); bursts(false); lnUnanswered(o); };
  o.draw = ctx => { const ms = cb.g - g0; blit(ctx, LN_PIC.knot, Math.floor(ms / (ms < holds - 260 && cb.g - more > 260 ? 62 : 34)) % 6 * 84, 0, 84, 84, x - 42, y - 60 - LN_HIGH - Math.floor(ms / 170) % 2); };          // (over the Stone, or he hides it who stands before it)
  o.aims = () => !done; o.struck = () => { if (done) return; bursts(true); lnAnswered(o); }; return o;
}

// ---- Off the Table
function lnSweeps(e, a, back) {
  const K = lnOf(), M = K.mark, A = lnMove('sweep'), [x, y] = LN_TABLE; a.did = true; M.fill = 1; M.landed = cb.g; const o = lnOnce('arc', 296, 148, 148, 82, 4, 72, x, y + 1, e.view + (back ? 8 : 0)); o.over = true; o.sortY = null; lnShakes(back ? 2 : 4, 200);
  lnHarms(back ? 'swept' : 'sweep', back ? 'Its arm\'s echo' : A.name, back ? A.back : A.dmg, (px, py) => M.holds(Math.round(px), Math.round(py)), x, y);
}

// ---- Boom, Boom, Boom: it comes down on him, and before that is over a smaller one where he is going, and a smaller one, five of them; and in its second half its other fist
function lnEchoes(e) {
  const K = lnOf(), all = LN_FISTS.length + (K.late ? 1 : 0); if (!K.fists || K.fists >= all || cb.g < K.fistAt) return; const size = K.fists % LN_FISTS.length, ms = LN_FALLS[size]; lnFist(size, ...bdAhead(cb.hero, ms * 0.4), ms, 0, size ? 480 : 800); K.fistAt = cb.g + LN_AFTER; K.fists++;
}
function lnHaunts(every) { const K = lnOf(); if (!K.late || cb.g < K.fistAt) return; K.fistAt = cb.g + every; lnFist(2, ...bdAhead(cb.hero, 240), LN_FALLS[2] + 120, 0, 460); }          // and what it has said before comes down on him by itself
function lnFist(size, x, y, inMs, follows = 0, stays = Infinity) {
  const g0 = cb.g, lands = g0 + inMs, h = cb.hero, r = LN_FISTS[size], at = (px, py) => lnOnFloor(px, py).map(Math.round), o = bdAdd({ council: 'fist', size, down: false, left: null }); [o.x, o.y] = at(x, y); o.ring = lnDisc(o.x, o.y, r); o.sortY = () => o.y + (o.left === null ? 0 : -0.5);
  o.lies = () => o.down && o.left === null && o.until > cb.g; o.goes = () => { if (o.left !== null) return; o.left = cb.g; o.until = o.down ? cb.g + 270 : cb.g; };                                                            // smoke again
  o.update = () => {
    if (o.left !== null) return; if (o.down) { if (cb.g - lands > stays) o.goes(); return; } if (cb.g - g0 < follows) { const p = at(h.x, h.y); if (p[0] !== o.x || p[1] !== o.y) { [o.x, o.y] = p; o.ring = lnDisc(...p, r); } } o.ring.fill = (cb.g - g0) / inMs; if (cb.g < lands) return;
    const A = lnMove('reach'); o.down = true; o.ring.fill = 1; o.ring.landed = cb.g; lnShakes([6, 5, 4, 3, 2][size], [260, 220, 200, 160, 140][size]); lnSays(o.x, o.y - [54, 48, 42, 36, 30][size], 'BOOM!', size ? 1 : 0); lnShards(o.x, o.y, 12 - 2 * size, [...LN_LOUD, ...LN_SMOKE], 3, r * 0.4); const q = lnBooms(o.x, o.y, 3 + size); q.over = false; q.sortY = () => o.y - 1;
    for (const s of [-1, 1]) lnPuff(o.x + s * r * 0.6, o.y, size < 2 ? 2 : 1); lnHarms('fist' + size, A.name, A.echoes[size], (px, py) => o.ring.holds(Math.round(px), Math.round(py)), o.x, o.y);
  };
  o.draw = ctx => {
    const fall = (lands - cb.g) / 110, f = o.left !== null ? 3 + Math.min(2, Math.floor((cb.g - o.left) / 90)) : !o.down ? 0 : cb.g - lands < 120 ? 1 : 2; if (!o.down && fall > 1) return;
    if (o.left === null) groundShadow(ctx, o.x, o.y, [19, 17, 14, 12, 10][size], [8, 7, 6, 5, 4][size]); blit(ctx, LN_PIC.fist, f * 104, size * 128, 104, 128, o.x - 52, o.y - 108 - (o.down ? 0 : Math.round(110 * Math.max(0, fall))));
  };
  return o;
}
function lnLetsGo() { const K = lnOf(); K.mark = null; K.ways = []; K.fists = 0; for (const o of lnAll('fist')) o.goes(); K.hand = null; }

// ---- Everybody Shouting: the six stand at their seats, and shout, all of them at once, again and again; and what they shout comes back from the hall's end in two. One of them is quiet, and would like to say something: go and listen
const lnDoes = (s, part) => { s.part = part; s.since = cb.g; };
function lnCalls(e, a) {
  const K = lnOf(), h = cb.hero, far = s => ssFar(s.x, s.y, h.x, h.y); let n = 0; K.fistAt = cb.g + 1900; lnEnter(e, a, 'calls'); K.quiet = K.seats.filter(s => !s.heard).sort((p, q) => far(q) - far(p))[0] ?? null;                                    // the one who is furthest from him
  for (const s of K.seats) { s.listened = 0; lnDoes(s, 'comes'); if (!s.heard && s !== K.quiet) s.shouts = cb.g + 640 + n++ * 70; }
}
function lnGoesRound(e, step) {
  const K = lnOf(), h = cb.hero, q = K.quiet, many = Math.ceil(LN_MANY[K.late ? 1 : 0] / Math.max(1, K.seats.filter(s => !s.heard && s !== q).length));
  for (const s of K.seats) if (s.part === 'comes' && cb.g - s.since >= 332) lnDoes(s, s === q ? 'quiet' : s.heard ? 'looks' : 'shouts'); else if (s.part === 'shouts' && cb.g >= s.shouts) { s.shouts = cb.g + LN_EACH; const at = lnWithin(s.x, s.y, 0.96), [ax, ay] = lnOver(at), [bx, by] = lnOver([h.x, h.y]), deg = Math.atan2(by - ay, bx - ax) * 180 / Math.PI; for (let i = 0; i < many; i++) lnBalloon(...at, deg + (i - (many - 1) / 2) * 17); }
  if (q?.part !== 'quiet') return; const by = ssFar(h.x, h.y, ...lnThere(q)) < LN_NEARBY && !ssAloft(h); q.listened = Math.max(0, q.listened + (by ? 1 : -0.6) * step); if (q.listened < LN_LISTENS) return;
  q.heard = true; lnDoes(q, 'heard'); lnShards(q.x, q.y, 12, LN_GOLD, 24, 10); lnHush(q); cbLog('  Somebody listens to them. Their lamp burns again'); lnInto(e, 'struck'); lnHurts(e, 'seat', 'Somebody listens', 'DIZZY: strike');
}
function lnHush(but = null) { const K = lnOf(); for (const o of lnAll('balloon')) o.pops(); for (const s of K.seats) if (s !== but && ['comes', 'shouts', 'quiet', 'looks'].includes(s.part)) lnDoes(s, 'goes'); K.quiet = null; }
function lnBalloon(x, y, deg, size = 0) {              // it comes back from the end of the hall, in two. Whatever it says, nobody could tell
  let [gx, gy] = lnOver([x, y]), spent = 0; const g0 = cb.g, [ux, uy] = uv(deg), o = bdAdd({ council: 'balloon', x, y, sortY: () => o.y });
  o.pops = () => { if (o.until <= cb.g) return; o.until = cb.g; const q = lnOnce('shout', 76, 60, 38, 30 + LN_ALOFT, 3, 62, o.x, o.y, 2 + size); q.over = true; q.sortY = null; };
  o.wide = () => LN_BALLOON[size] + 3; o.soon = ms => lnSeen(gx + ux * LN_FLIES[size] * ms, gy + uy * LN_FLIES[size] * ms); o.update = step => {
    gx += ux * LN_FLIES[size] * step; gy += uy * LN_FLIES[size] * step; [o.x, o.y] = lnSeen(gx, gy);
    const at = avKept([CB.L + 6, LN_ROOM[0] + 3, CB.R - 6, LN_ROOM[1] - 3], o.x, o.y); if (at[0] !== o.x || at[1] !== o.y) { const [nx, ny] = at[0] !== o.x ? [Math.sign(o.x - at[0]), 0] : [0, Math.sign(o.y - at[1])], into = ux * nx + uy * ny; if (into > 0) { o.pops(); lnShards(...at, 4, LN_LOUD, LN_ALOFT, 4); const back = Math.atan2(uy - 2 * into * ny, ux - 2 * into * nx) * 180 / Math.PI; if (!size) for (const s of [-19, 19]) lnBalloon(...at, back + s, 1); return; } }
    if (LN_POSTS.some(q => ssFar(...q, o.x, o.y) < LN_COLUMN + LN_BALLOON[size] * 0.5)) { o.pops(); return; } if (cb.g < spent) return;
    const A = lnMove('call'), got = lnHarms('balloon' + size, 'A shout', [A.dmg, A.again][size], (px, py) => ssFar(px, py, o.x, o.y) < o.wide(), o.x - ux * 6, o.y - uy * 3); if (got === 'hurt') o.pops(); else if (got) spent = cb.g + 500;
  };
  o.draw = ctx => { const px = Math.round(o.x), py = Math.round(o.y); groundShadow(ctx, px, py, [17, 12][size], [5, 4][size]); blit(ctx, LN_PIC.shout, Math.floor((cb.g - g0) / 90) % 3 * 76, size * 60, 76, 60, px - 38, py - 30 - LN_ALOFT); }; return o;
}
function lnSeat(ctx, s) {                              // one of the six: whoever sat there, as the hall remembers them, and their lamp
  const ms = cb.g - s.since, f = { comes: () => 14 + Math.min(3, Math.floor(ms / LN_STEP)), shouts: () => Math.floor(ms / 92) % 6, quiet: () => 6 + Math.floor(ms / 260) % 4, looks: () => 6 + Math.floor(ms / 260) % 4, heard: () => 10 + Math.floor(ms / 130) % 4, goes: () => 17 - Math.min(3, Math.floor(ms / LN_STEP)) }[s.part];
  if (f) blit(ctx, LN_PIC.ghost, f() * 48, s.i * 48, 48, 48, s.x - 24, s.y - 42); if (s.part === 'goes' && ms >= 332) lnDoes(s, '');
  const lamp = [Math.floor(cb.g / 110 + s.i) % 4, 4 + Math.floor(cb.g / 150 + s.i) % 3, 7 + Math.floor(cb.g / 110 + s.i) % 4][s.flame], x = s.x + LN_BESIDE[s.i], y = s.y + 3, draws = q => blit(q, LN_PIC.lamp, lamp * 24, 0, 24, 56, x - 12, y - 51); if (s.flame === 1) lnDark(ctx, x, y, draws); else draws(ctx);
}
function lnBubble(ctx, s) {                            // there is something they would like to say; and there they have said it: their people's sign
  const ms = cb.g - s.since, shows = (row, f, up) => blit(ctx, LN_PIC.balloon, f * 44, row * 36, 44, 36, s.x - 22, s.y - 66 - Math.round(up));
  if (s.part === 'quiet') shows(0, s.listened > 0 ? Math.min(2, Math.floor(s.listened / LN_LISTENS * 3)) : Math.floor(ms / 330) % 3, Math.floor(ms / 330) % 2); else if (s.part === 'heard' && ms < 1500) shows(1 + s.i, Math.floor(ms / 110) % 3, Math.min(4, ms / 40));
}

// ---- Point by Point: the six medals off its chain fly along the brass in the floor, each to its own people's seat, off the brass there, and to the Stone, all at once; then six more between
// them; and in its second half six along the brass once more
const LN_WAYS = [...LN_SEATS.map(p => lnWithin(...p, 1)), ...[-109, -70, 25, 109, 71, -25].map(d => [LN_MID[0] + LN_HALF * Math.cos(d * Math.PI / 180), LN_MID[1] + LN_LONG * SS_FLAT * Math.sin(d * Math.PI / 180)])].map(p => { const w = lnOver(p), t = lnOver(LN_TABLE); return [w, Math.hypot(w[0] - t[0], w[1] - t[1])]; });          // of each: where its way turns, and how long it is till there
function lnWay(i, s) { const [w, one] = LN_WAYS[i], from = lnOver(LN_TABLE), to = lnOver(LN_STONE), mix = (p, q, k) => lnSeen(p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k); return s < one ? mix(from, w, s / one) : mix(w, to, (s - one) / (LN_WHOLE - one)); }          // the brass line by that seat, so far along
function lnMedals(set, back = false, gold = false) {   // set: along the brass (0), or between (1)
  const o = bdAdd({ council: 'medals', over: true, set, back, gold, gone: back ? LN_WHOLE - 8 : 24 }), way = (i, s) => lnWay(set * 6 + i, s), v = () => o.back ? -(o.gold ? LN_HOME : LN_FLING) : LN_FLING; let side = 1;
  o.update = step => {
    side = Math.sign(v()); o.gone += v() * step; const h = cb.hero, K = lnOf(); if (o.gone < 20 || o.gone > LN_WHOLE - 6) { o.until = cb.g; lnArrives(o); return; } if (o.gold || cb.g < K.hit || ssFar(h.x, h.y, ...LN_STONE) <= LN_CALM) return;
    for (let i = 0; i < 6; i++) if (lnHarms('medal', lnMove('fling').name, lnMove('fling').dmg, (x, y) => ssFar(x, y, ...way(i, o.gone)) < LN_PLOUGH, ...way(i, o.gone - side * 8))) { K.hit = cb.g + 600; break; }
  };
  o.shades = ctx => { for (let i = 0; i < 6; i++) groundShadow(ctx, ...way(i, o.gone).map(Math.round), 5.5, 2.5); };
  const bows = (ctx, i) => {                           // it ploughs through the air: a wave to either side of it
    const [x, y] = way(i, o.gone), [ax, ay] = way(i, bdHeld(o.gone + side * 4, 20, LN_WHOLE)), [ux, uy] = bdUnit(ax - x, (ay - y) / SS_FLAT);
    const at = (on, off) => [Math.round(x + ux * on - uy * off), Math.round(y - 11 + (uy * on + ux * off) * SS_FLAT)], tones = o.gold ? ['#c67e2c', '#faca54', '#fff6d0'] : ['#30708e', '#70d4e2', '#f0feff'];
    for (const s of [-1, 1]) for (const [p, q, tone, w] of [[[-6, 4], [-26, 15], 0, 2], [[-4, 11], [-22, LN_PLOUGH], 1, 2], [[9, 4], [-6, 12], 2, 3]]) { ctx.fillStyle = tones[tone]; lnStroke(ctx, ...at(p[0], p[1] * s), ...at(q[0], q[1] * s), w); }          // (as broad as it is felt)
  };
  o.draw = ctx => { for (let i = 0; i < 6; i++) bows(ctx, i); for (let i = 0; i < 6; i++) for (const far of [14, 7, 0]) {                                             // (and behind each what it was a moment ago)
    const [x, y] = way(i, bdHeld(o.gone - side * far, 20, LN_WHOLE)).map(Math.round); if (!far) { blit(ctx, LN_PIC.medal, (Math.floor(cb.g / 60) + i) % 4 * 18, (LN_MEDAL[i] + (o.gold ? 6 : 0)) * 18, 18, 18, x - 9, y - 20); continue; } ctx.fillStyle = o.gold ? '#faca54' : '#70d4e2'; const n = far < 10 ? 3 : 2; ctx.fillRect(x - 1, y - 12, n, n);
  } }; return o;
}

// ---- small things
const lnOnce = (name, w, h, ax, ay, n, ms, x, y, row = 0) => ssOnce(name, w, h, ax, ay, n, row, ms, x, y, false, LN_PIC[name]);
const lnBooms = (x, y, row) => { const o = lnOnce('bang', 256, 164, 128, 96, 6, 66, x, y + 1, row); o.over = true; o.sortY = null; return o; };          // as far as it is felt: both fists (0) or one (1) on the table, the star (2), its fists (3 to 7)
const lnPuff = (x, y, size) => { const o = lnOnce('puff', 36, 36, 18, 18, 6, 90, x, y, size); o.over = true; o.sortY = null; return o; }, lnShards = (x, y, n, kinds, up = 0, wide = 8) => ssShards(x, y, n, wide, 8, LN_PIC.shard, kinds, up);
const lnSays = (x, y, text, who = 0) => ssSays(x, y, text, LN_PIC.word, LN_LETTERS, who);                                  // who: the Echo, its echo, or Lio
const lnDark = (ctx, x, y, paint) => { if (lnNightAt(x, y)) bdTint(ctx, Math.round(x) - 60, Math.round(y) - 90, 120, 130, '#706bad', paint); else paint(ctx); };          // what stands about in the night

// ---- drawing
function lnFloor(ctx) {                                // over the floor, under everyone: the hall, the sea round it, the Stone, where one listens, the brass, the night, the light of the lamps, what runs over it, and what is red
  const K = cb.council; if (!K?.on) return; const t = cb.g, red = [K.mark, ...lnAll('fist').map(o => o.ring), ...lnAll('knot').map(o => o.ring)]; const f = Math.floor(t / 200) % 6; cbPic(ctx, LN_PIC.hall, f % 2, f >> 1);
  for (let i = 0; i < 26; i++) { const s = (t + i * 977) % (7000 + 430 * (i % 5)) / 1000, x = Math.round(CB.L - 20 + i * 197 % (CB.W + 40) + 2 * Math.sin(s * 2.4 + i)), y = Math.round(58 - s * 14); ctx.fillStyle = i % 2 ? '#74b4c6' : '#447c98'; ctx.fillRect(x, y, 1 + i % 2, 1 + i % 2); }
  const hums = lnAll('knot').length || cb.objs.some(o => o.until > t && (o.council === 'sound' && o.kind === 'shout' && !o.there || o.council === 'medals' && !o.back)); blit(ctx, LN_PIC.stone, (t < K.gold ? 4 + Math.floor(t / 90) % 3 : hums ? 1 + Math.floor(t / 100) % 3 : 0) * 72, 0, 72, 44, LN_STONE[0] - 36, LN_STONE[1] - 22);
  if (K.quiet?.part === 'quiet') { const [x, y] = lnThere(K.quiet), on = Math.round(bdHeld(K.quiet.listened / LN_LISTENS, 0, 1) * 18); for (let i = 0; i < 18; i++) { const a = 2 * Math.PI * (i + 0.5) / 18 - Math.PI / 2 + (on ? 0 : t / 4320), px = x + LN_NEARBY * Math.cos(a), py = y + LN_NEARBY * SS_FLAT * Math.sin(a), n = i < on ? 3 : 2; ctx.fillStyle = i < on ? '#fff6d0' : '#faca54'; ctx.fillRect(Math.round(px) - 1, Math.round(py) - 1, n, n); } }
  for (const w of K.ways) for (let i = 0; i < 6; i++) for (let s = 34; s < LN_WHOLE - 22; s += 5) { const lit = s <= LN_WHOLE * (t - w.g0) / w.ms; if (!lit && Math.floor(s / 5) % 3) continue; const [x, y] = lnWay(w.set * 6 + i, s); ctx.fillStyle = w.landed !== null ? '#ffffff' : lit ? LN_RED : '#941f31'; ctx.fillRect(Math.round(x) - 1, Math.round(y) - 1, 2, 2); }
  lnNight(ctx); lnShine(ctx); for (const o of lnAll('medals')) o.shades(ctx); for (const o of lnAll('sound')) o.floor(ctx); for (const M of red) M?.draw(ctx);
}
function lnAir(ctx) { for (const s of lnOf().seats) lnBubble(ctx, s); }
// the night (gloom.gdshader): a multiply, pixel by pixel, in hard steps with a checker between them. In it lie the pools of light: his own, and those of the lamps of all who have been heard
const LN_TONES = [[1, 1, 1], [0.72, 0.74, 0.9], [0.5, 0.5, 0.72], [0.29, 0.28, 0.5], [0.52, 0.46, 0.6], [0.84, 0.7, 0.64], [1, 0.92, 0.78]], LN_BOTH = LN_TONES.flatMap(a => LN_TONES.map(b => bdHue(a.map((v, i) => Math.max(v, b[i])))));          // day, front, dusk, night; edge, warm, bright; and what two of them make
const lnFlick = (r, i) => r * (1 + 0.03 * Math.sin(cb.g * 0.007 + i * 2.1) + 0.02 * Math.sin(cb.g * 0.017 + i));
let lnSheet = null; const lnPools = {};
function lnNight(ctx) {
  const K = lnOf(), N = K.night, h = cb.hero, W_ = STAGE.W, H_ = STAGE.H, X_ = STAGE.X; if (N.comes <= 0) return; lnSheet ??= (() => { const c = Object.assign(document.createElement('canvas'), { width: W_, height: H_ }), p = c.getContext('2d'), d = p.createImageData(W_, H_); return { c, p, d, px: new Uint32Array(d.data.buffer), is: new Uint8Array(W_ * H_) }; })();
  const { c, p, d, px, is } = lnSheet, tx = LN_TABLE[0] - X_, ty = LN_TABLE[1], sx = LN_STONE[0] - X_, sy = LN_STONE[1]; is.fill(3); const pools = [[h.x - X_, h.y, 44], ...K.seats.filter(s => s.heard).map(s => [s.x + LN_BESIDE[s.i] - X_, s.y, 66])]; if (cb.g < K.gold) pools.push([sx, sy, 60]);
  px.fill(LN_BOTH[3 * 7 + 3]);
  pools.forEach(([x0, y0, r], i) => { const R = lnFlick(r, i), D = R * SS_FLAT; for (let y = Math.max(0, Math.floor(y0 - D)); y <= Math.min(H_ - 1, y0 + D); y++) for (let x = Math.max(0, Math.floor(x0 - R)); x <= Math.min(W_ - 1, x0 + R); x++) {
    const k = Math.hypot(x - x0, (y - y0) / SS_FLAT) / R, even = (x + y) % 2 === 0, t = k < 0.4 ? 6 : k < 0.47 ? (even ? 6 : 5) : k < 0.72 ? 5 : k < 0.8 ? (even ? 5 : 4) : k < 0.93 ? 4 : k < 1 && even ? 4 : 3, j = y * W_ + x; if (t > is[j]) { is[j] = t; px[j] = LN_BOTH[3 * 7 + t]; }
  } });
  // it comes, or it goes. Row by row: whole stretches are day or night, and only its edge goes pixel by pixel
  const chord = (r, d) => r > Math.abs(d) ? Math.sqrt(r * r - d * d) : 0;
  if (N.comes < LN_ALL || N.goes > 0) for (let y = 0; y < H_; y++) {
    const j = y * W_, fy = (y - ty) / SS_FLAT, gy = (y - sy) / SS_FLAT, all = chord(N.comes, fy), deep = chord(N.comes - 42, fy), out = chord(N.goes, gy), bright = chord(N.goes - 30, gy);
    const edge = x => { const into = N.comes - Math.hypot(x - tx, fy), even = (x + y) % 2 === 0; if (into <= 0) { px[j + x] = LN_BOTH[0]; return; } if (into >= 42) return; const b = into < 12 ? 1 : into < 18 ? (even ? 1 : 2) : into < 34 ? 2 : even ? 2 : 3; if (b !== 3) px[j + x] = LN_BOTH[b * 7 + (is[j + x] === 3 ? b : is[j + x])]; };
    const l0 = bdHeld(Math.floor(tx - all), 0, W_), l1 = bdHeld(Math.ceil(tx - deep) + 1, 0, W_), r1 = bdHeld(Math.floor(tx + deep), l1, W_), r0 = bdHeld(Math.ceil(tx + all) + 1, r1, W_); px.fill(LN_BOTH[0], j, j + l0); px.fill(LN_BOTH[0], j + r0, j + W_); for (let x = l0; x < l1; x++) edge(x); for (let x = r1; x < r0; x++) edge(x);
    const x0 = bdHeld(Math.floor(sx - bright), 0, W_), x1 = bdHeld(Math.ceil(sx + bright), x0, W_), dawns = x => { const day = N.goes - Math.hypot(x - sx, gy); if (day <= 0 || Math.abs(x - tx) >= all) return; px[j + x] = LN_BOTH[day > 30 ? 0 : 3 * 7 + (day > 14 ? 6 : Math.max(5, is[j + x]))]; };
    if (out > 0) { if (bright > 0) px.fill(LN_BOTH[0], j + x0, j + x1); for (let x = bdHeld(Math.floor(sx - out), 0, W_); x < (bright > 0 ? x0 : bdHeld(Math.ceil(sx + out) + 1, 0, W_)); x++) dawns(x); if (bright > 0) for (let x = x1; x < bdHeld(Math.ceil(sx + out) + 1, 0, W_); x++) dawns(x); }
  }
  p.putImageData(d, 0, 0); ctx.save(); ctx.globalCompositeOperation = 'multiply'; ctx.drawImage(c, X_, 0); ctx.restore();
}
function lnPool(r) {                                   // a pool of light, so wide (shine.gdshader)
  return lnPools[r] ??= (() => { const w = 2 * r + 1, h = 2 * Math.floor(r / 2) + 1, c = Object.assign(document.createElement('canvas'), { width: w, height: h }), p = c.getContext('2d'), tones = ['#66400d', '#422608', '#211205'];
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const k = Math.hypot(x - r, (y - (h - 1) / 2) / SS_FLAT) / r, even = (x + y) % 2 === 0, i = k < 0.34 ? 0 : k < 0.42 ? (even ? 0 : 1) : k < 0.62 ? 1 : k < 0.72 ? (even ? 1 : 2) : k < 0.9 || k < 1 && even ? 2 : 3; if (i < 3) { p.fillStyle = tones[i]; p.fillRect(x, y, 1, 1); } } return c; })();
}
function lnShine(ctx) {                                // the light of the lamps that burn again, where one listens, and in the night his own
  const K = lnOf(), pools = K.seats.filter(s => s.heard).map(s => [s.x + LN_BESIDE[s.i] / 2, s.y + 2, 48]); if (K.quiet?.part === 'quiet') pools.push([...lnThere(K.quiet), LN_NEARBY]); if (K.night.comes > 0) pools.push([cb.hero.x, cb.hero.y, 30]); if (!pools.length) return;
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; pools.forEach(([x, y, r], i) => { const c = lnPool(Math.round(lnFlick(r, i))); ctx.drawImage(c, Math.round(x - c.width / 2), Math.round(y - c.height / 2)); }); ctx.restore();
}

// ---- its end: the smoke goes, and there stands a round stone table with six signs. All of them have been heard; and the last word is another one
function lnEnd(e) {
  const K = cb.council; if (!K || !BOSSES[e.boss].council) return; const B = BOSSES[e.boss]; lnLetsGo(); lnHush(); lnDawns(); for (const o of cb.objs) if (['sound', 'knot', 'medals'].includes(o.council)) o.until = cb.g;
  [0, 3, 1, 4, 2, 5].forEach((i, n) => cbAt(cb.g + 650 + 220 * n, () => { K.seats[i].heard = true; lnDoes(K.seats[i], 'heard'); }));
  cbAt(cb.g + 150 + B.anims.death[1] * B.anims.death[2] + CB_LIES + B.reveal * B.anims.dissolve[2] + 1700, () => { lnSound('answer', LN_TABLE, 0.18, true); });
}

// ---- the demo's Lio: out of what is red; to the Stone, when something is on its way there; and to the one who is quiet
function lnBot(h) {
  const K = cb.council, e = K && lnIt(); if (!K?.on || !e || e.dead) return false; const a = lnAct(e), st = a?.st, still = () => { cb.move = [0, 0]; return true; }, may = () => cb.steps > 0 && cb.g - cb.lastStep > 400;
  const inner = lnRim(h.x, h.y) <= 1, ring = lnAll('sound').find(o => o.kind !== 'answer' && !(o.there && inner)), knot = lnAll('knot')[0], flying = lnAll('medals').filter(o => !o.gold), medals = flying[0], go = (x, y) => { if (Math.hypot(x - h.x, y - h.y) < 3) return still(); cb.move = bdUnit(x - h.x, y - h.y); return true; };
  if (st !== K.sees) { if (['raises', 'rears', 'counts', 'beckons'].includes(st)) K.knows = Math.random() < 0.85; K.sees = st; }
  if (knot && apart(h, knot) < 40) { h.aim = angTo(h, knot); h.face = dirOf8(h.aim); cb.move = apart(h, knot) > 16 ? bdUnit(knot.x - h.x, knot.y - h.y) : [0, 0]; if (cb.g >= cb.botNext) { cb.botNext = cb.g + 200; cbTap(); } return true; }                                                     // HEY!
  const onStone = ssFar(h.x, h.y, ...LN_STONE) < LN_CALM - 4; if (ring && !onStone && cb.g >= K.hit) { const d = ring.dist(h.x, h.y), [wx, wy] = ring.way(h.x, h.y); if (d < ring.band + 14) { if (may()) { cb.move = bdUnit(-wx, -wy); cbStep(); return true; } } }                                         // through it
  const red = [K.mark, ...lnAll('fist').map(o => o.ring), ...(K.knows ? [] : lnAll('knot').map(o => o.ring))].filter(m => m && m.landed === null).map(m => m.holds); for (const o of lnAll('balloon')) { const way = (K.knows && K.quiet ? [0, 130, 260] : [0, 130, 260, 390, 520]).map(o.soon); red.push((x, y) => way.some(q => ssFar(x, y, ...q) < o.wide() + 6)); } for (const o of flying) for (let i = 0; i < 6; i++) red.push((x, y) => [0, 16, 32, 48].some(s => ssFar(x, y, ...lnWay(o.set * 6 + i, bdHeld(o.gone + (o.back ? -s : s), 20, LN_WHOLE))) < LN_PLOUGH));
  const near = (x, y) => [[0, 0], [5, 0], [-5, 0], [0, 4], [0, -4]].some(([dx, dy]) => red.some(is => is(Math.round(x + dx), Math.round(y + dy)))), shut = (x, y) => blocked(x, y, 5);
  if (near(h.x, h.y) && !(onStone && medals)) {        // the nearest place that is not red
    let best = null, least = 1e9; for (let i = 0; i < 24; i++) for (const r of [10, 18, 28, 40, 54, 70]) { const [ux, uy] = uv(i * 15), x = h.x + ux * r, y = h.y + uy * r, q = r + (K.knows && (ring || medals || st === 'raises' || st === 'rears') && ux < 0 ? 8 : 0); if (q < least && !shut(x, y) && !near(x, y)) { least = q; best = [x, y]; } }
    const last = [K.mark, ...lnAll('fist').map(o => o.ring)].some(m => m && m.landed === null && m.fill > 0.8 && m.holds(Math.round(h.x), Math.round(h.y))); if (best) cb.move = bdUnit(best[0] - h.x, best[1] - h.y); else still(); if (last && may()) cbStep(); return true;
  }
  if (K.knows && (ring?.kind === 'shout' && !ring.there || medals && !medals.back || knot || st === 'both' || st === 'shouts' || st === 'volleys')) {
    if (!cbMelee() && onStone && cb.g >= cb.botNext) { cb.botNext = cb.g + 380; h.aim = angTo(h, e); h.face = dirOf8(h.aim); cbTap(); } return go(LN_STONE[0], LN_STONE[1] + 7);          // (and shoots, while he waits for it)
  }
  if (K.knows && K.quiet && ['comes', 'quiet'].includes(K.quiet.part)) return go(...lnThere(K.quiet)); if (!inner) return go(...lnWithin(h.x, h.y, 0.92));
  if (e.outside) return still(); if (h.mode === 'blizzard' && apart(lnOn(e, h.x, h.y), h) > 12) { const q = lnOn(e, h.x, h.y); return go(q.x, q.y + 8); }          // (it won't come to him)
  if (cbMelee()) { const q = lnOn(e, h.x, h.y), [ux, uy] = bdUnit(q.x - h.x, q.y - h.y); if (Math.hypot(q.x - h.x, q.y - h.y) > 16 && near(h.x + ux * 14, h.y + uy * 14)) return still(); } return false;
}
