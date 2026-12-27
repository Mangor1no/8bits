// Keeper of the Light preview page: the Shadows of Despair's moves. It is a memory of Aldric's: the square before Concord's shut doors, his lantern on the stones, and round it shadows
// shaped like everyone he loves, all with their backs to him. The one rule: a shadow falls away from the light, always. So she stands behind it wherever it goes, and a blow from behind
// goes through her as through smoke. The nearer she comes to it, the larger is her shadow. Either Lio gets before her, or he sends the lantern through her: she never sees it come, for she never looks at it. The same moves
// as in the game, with its measures (game/scripts/actors/shadows_of_despair.gd, lamplight.gd, shaders/lamplight.gdshader; pictures: art/src/handdrawn/despair/things.py). Lio walks here
// at 64 px a second, there at 76: so whatever he has to walk out of, or to, takes its time here, and what goes round or runs is slower, by as much. What it shares with other fights is in
// combat-bedtime.js, combat-troll.js, combat-scorpion.js and combat-vanguard.js. Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const DS_SHAPES = ['longshadow', 'comehere', 'roundandround', 'everyoneleaves', 'redscarf', 'alwaysalone'];
const DS_PIC = Object.fromEntries(['floor', 'folk', 'lantern', 'hand', 'moth', 'glow', 'puff', 'slash', 'page', 'word'].map(k => [k, `enemies/despair-${k}.png`])), DS_BOOK = 'npc/cleansed/the-book.png';
// her states: ms, the action, and which of its drawings are up over that time (null: it loops)
const DS_OWN = {
  waits: [900, 'rise', [0]], rises: [830, 'rise', [0, 0, 1, 2, 3, 4, 4, 4]], stirs: [950, 'call_windup', [0, 1, 2, 2]], again: [690, 'call_windup', [1, 2, 2]], wakes: [500, 'call', null], opens: [950, 'embrace_windup', [0, 1, 2, 3, 3]],
  closes: [332, 'embrace', [0, 1, 2, 3]], empty: [1500, 'empty', null], calls: [500, 'call_windup', [0, 1, 2]], calling: [14000, 'call', null], sinks: [415, 'fade', [0, 1, 2, 3, 4]],
  hangs: [690, 'fade', [4]], flies: [1100, 'dash', null], slips: [166, 'fade', [3, 4]], comes: [415, 'rise', [0, 1, 2, 3, 4]], breathes: [1200, 'empty', null], gathers: [415, 'fade', [0, 1, 2, 3, 4]],
  enters: [415, 'rise', [0, 1, 2, 3, 4]], alone: [14000, 'idle', null], burns: [332, 'burnt', [0, 1, 2, 3]], dazed: [2100, 'dazed', null],
  end_gust: [900, 'burnt', [0, 1, 2, 3, 3, 3, 3]], end_walks: [1900, 'walk', null], end_looks: [2700, 'death', [0, 1, 2, 3, 4, 5, 5, 5, 5, 6, 7, 6, 7, 6, 7, 8, 9, 10, 11, 12, 13, 14, 14]], end_kneels: [2300, 'death', [14]],
  end_book: [4500, 'death', [14]], end_yes: [1700, 'death', [14]], end_stands: [700, 'death', [14]], end_swings: [900, 'death', [14]], end_dawns: [2100, 'death', [14]], end_page: [2000, 'death', [14]], end_words: [2300, 'death', [14]],
};
const DS_GONE = ['waits', 'rises', 'hangs', 'slips', 'gathers', 'enters'], DS_HUNTS = ['sinks', 'hangs', 'flies', 'slips'], DS_CALM = ['calls', 'calling'];           // nobody can strike her then; the light is low, and there are no hands in the dark, for there is she; she keeps behind it
const DS_TURNS = [['shadow', 'round', 'shadow', 'scarf', 'shadow', 'leave'], ['alone', 'shadow', 'round', 'scarf', 'shadow', 'leave']];                                // in turn; in the second half
const DS_OPEN = { empty: 1.5, breathes: 1.5, burns: 1.5, dazed: 1.5 }, DS_ALL_ROUND = ['burns', 'dazed'], DS_SMOKE = 0.25, DS_HURT = { burns: 0.03, faced: 0.006 };  // so much a blow does then; then from everywhere; from behind; and of her HP: the light through her, and one of them looked in the face
const DS_STEP = 83, DS_MIDDLE = [120, 166], DS_ROOM = [CB.L + 36, 84, CB.R - 36, 262], DS_RINGS = [CB.L + 92, 102, CB.R - 92, 248], DS_FIELD = [CB.L + 20, 58, CB.R - 20, 290], DS_STONES = [CB.L + 8, 42, CB.R - 8, 298];   // ms: a drawing; the sun in the stones; so far from the walls that one gets before her; that there is room for all of them round the light; as far as she flies; where somebody can stand
const DS_NEAREST = 56, DS_FARTHEST = 110, DS_GLIDES = 0.056, DS_DRIFTS = 0.0169, DS_MOST = 265, DS_LEAST = 140, DS_LOW = 46, DS_EACH = 0.06, DS_EASES = 0.19;           // px over the ground: how near she keeps to the light, and how far; px a ms; degrees a ms, to where Lio isn't; so far the lantern shines at first, at last, and while she hunts; so much of it one of them takes along
const DS_STEPS_UP = 24, DS_SPREADS = 14, DS_TIMES = [2, 3], DS_LONG_STATES = ['stirs', 'again', 'wakes'], DS_HUNTS_ON = [4, 6], DS_WAVES = [2, 3];                    // px over the ground from the light: there she stands for the Long Shadow, and with her arms open she is so wide, to either side; so often it gets up; so often she comes for him; so many times eight of them leave
const DS_BODY = [9, 5], DS_ARMS = 84, DS_WIDE = 71.6, DS_LUNGE = 24, DS_PATIENT = 800, DS_LONELY = 5500, DS_FLIES = 0.42, DS_LANE = 30, DS_TOUCHES = 18, DS_AGAIN = 4500, DS_BREAKS = 0.05, DS_BITES = 740;   // she stands on so much ground; as far as she reaches, and so far to either side; ms he can stand before her, and from one embrace to the next; px a ms; half as wide as her way; so near the lantern is in it; ms the light does nothing to her then; of her HP: the ring breaks; ms he can stand in the night
const DS_LAMP = { sets: 0.205, slows: 0.0002, room: [CB.L + 26, 62, CB.R - 26, 284], aims: 24, near: 14 };                                                                       // px a ms, over the ground, and so much less each ms; so nearly at her is at her; so near its light goes through her
const DS_ROUND = { fast: 0.034, shuts: 0.029, warns: 1200, lasts: 8200, far: 40, out: 84, half: 9.5, shut: 46, gap: 20.6, beside: 19.5 };                             // degrees a ms, and the ten; ms; px: so far from the light they go round, and later six more, so wide; half as wide as what the ten leave open, and so far from its middle stands she
const DS_LEAVES = 0.04, DS_FROM = 32, DS_SETS_OFF = 1000, DS_NEXT = 1500, DS_WALKS_OVER = 14;                                                                        // px a ms; from there; ms they stand first, and to the next eight
const DS_LAST = [134, 192], DS_KNEES = [117, 191], DS_BESIDE_HIM = [119, 150];                                                                                      // where the lantern is at the end, where he is, and what comes to him then
const DS_BLOWS = { shadow: [60, 0], embrace: [60, 40], round: [60, 0], leave: [42, 0], scarf: [60, 40], ring: [36, 0], night: [48, 0] };                             // how far, and how high, it throws Lio
const DS_LIT = 0, DS_ASLEEP = 1, DS_WAKES = 2, DS_AWAKE = 3, DS_NIGHT = 4, DS_THEIRS = 0, DS_HIS = 1, DS_INK = 2;                                                    // what it is like where somebody stands; who says it: the shadows, he, or the Book
const DS_LETTERS = "ABCDEFGHIKLMNOPRSTUVWY.,?'", DS_LONG = [5, 4, 4, 5, 4, 4, 5, 5, 1, 4, 4, 5, 5, 5, 4, 4, 4, 5, 5, 5, 5, 5, 1, 2, 4, 1], DS_SCARF = ['#4e1220', '#8a1e2a', '#c43034', '#ee5a48'];

const dsOf = () => cb.square ??= { on: false, late: false, turn: 0, lamp: null, shades: [], hers: { x: 0, y: 0, half: 9, wakes: 0, move: 'shadow', at: 0 }, his: { x: 0, y: 0, half: 4, wakes: 0 }, wide: 220, stolen: 0, shines: 0, near: 0, hugged: -1e9, hugs: false,
  from: DS_MIDDLE, goal: DS_MIDDLE, hunts: 0, unburnt: 0, burnt: 0, ring: null, hp0: 0, glides: false, hit: 0, dark: -1, darkAt: 0, handsAt: 0, mark: null, long: null, stays: false, moths: [0, 72, 144, 216, 288], swarm: null, greys: null, dawns: null, book: null, lio: null, sees: null, plan: 'face' };
const dsIt = () => cb.enemies.find(o => o.boss && BOSSES[o.boss].square);
const dsAct = e => e?.act?.kind === 'square' ? e.act : null;
const dsMove = id => gbAbility(BOSSES[dsIt().boss], id);
const dsHere = e => !!e && !e.dead && !e.scripted && !DS_GONE.includes(dsAct(e)?.st);
const dsHunts = e => DS_HUNTS.includes(dsAct(e)?.st);
const dsFolk = () => cb.objs.filter(o => o.square === 'man' && o.until > cb.g && !o.dead);
const dsIn = ([x0, y0, x1, y1], x, y) => x >= x0 && x < x1 && y >= y0 && y < y1;
const dsKept = ([x0, y0, x1, y1], x, y) => [bdHeld(x, x0, x1), bdHeld(y, y0, y1)];
const dsGoes = (o, [gx, gy], px) => { const d = ssFar(o.x, o.y, gx, gy), k = d <= px ? 1 : px / d; o.x += (gx - o.x) * k; o.y += (gy - o.y) * k; return d <= px; };             // so many px over the ground nearer to it; true: it is there
const dsBefore = (e, x, y) => { const [ux, uy] = uv((e.view ?? 6) * 45), dx = x - e.x, dy = (y - e.y) / SS_FLAT; return (dx * ux + dy * uy) / (Math.hypot(dx, dy) || 1) > 0.12; };   // somebody there sees her face
function dsOn(e, x, y) { const q = Math.hypot((x - e.x) / DS_BODY[0], (y - e.y) / DS_BODY[1]); return q <= 1 ? { x, y } : { x: e.x + (x - e.x) / q, y: e.y + (y - e.y) / q }; }          // where a blow meets her (nearOn)
function dsHarms(move, what, dmg, inside, x, y) {      // x, y: where from
  const K = dsOf(), e = dsIt(); if (cb.g < K.hit || cb.hero.held || ssAloft(cb.hero) || !e || e.dead || e.scripted) return false;
  const got = ssHarms(move, what, dmg, inside, x, y, e, DS_BLOWS); if (got) K.hit = cb.g + (got === 'hurt' ? 600 : 160); return got;
}
function dsHurt(e, h, notes) {                         // a blow on her (cbHit): whoever sees her face can strike her
  if (!cb.square || !BOSSES[e.boss]?.square || h.own) return; const st = dsAct(e)?.st, [x, y] = h.src && ssFar(h.src[0], h.src[1], e.x, e.y) > 10 ? h.src : [cb.hero.x, cb.hero.y];
  if (!DS_ALL_ROUND.includes(st) && !dsBefore(e, x, y)) { h.dmg = Math.max(1, Math.round(h.dmg * DS_SMOKE)); notes.push('SMOKE: she has her back to you'); const [ux, uy] = bdUnit(x - e.x, y - e.y); dsPuff(e.x + ux * 5, e.y + uy * 5 - 34); }
  else if (DS_OPEN[st]) { h.dmg = Math.round(h.dmg * DS_OPEN[st]); notes.push(st === 'dazed' || st === 'burns' ? 'BURNT: +50%' : 'NOBODY IN HER ARMS: +50%'); }
}
function dsLoses(how, x, y) {                          // what the light takes from her. (It is over before she has nothing left: gbScripted)
  const e = dsIt(), least = Math.round(e.max * BOSSES[e.boss].script.at), much = Math.min(Math.round(e.max * DS_HURT[how]), e.hp - least); if (e.dead || e.scripted || much < 1) return;
  e.hp -= much; cb.nums.push({ v: much, x: x + Math.random() * 8 - 4, y: y - 12, g0: cb.g, el: 'gold', big: how === 'burns' });
}

// ---- The Long Shadow: she comes between him and his light. The nearer somebody stands to a light, the larger his shadow
function dsSleeps() { const K = dsOf(), S = K.long; if (S) { S.wakes = 0; K.shades = K.shades.filter(s => s !== S); K.long = null; } }
function dsStirs(e, a, st) {
  const K = dsOf(), L = K.lamp, [x, y] = bdAhead(cb.hero, 320); dsSleeps(); dsEnter(e, a, st); K.from = [vgWay(e.x - L.x, e.y - L.y), ssFar(e.x, e.y, L.x, L.y)]; K.stays = false;
  K.long = { x: e.x, y: e.y, half: DS_SPREADS, wakes: 0.01, move: 'shadow', at: 0, way: vgWay(x - L.x, y - L.y) }; K.shades = [...K.shades, K.long]; dsStepsUp(e, 0);
}
function dsStepsUp(e, k) {                             // round it, and up to it. Once it has been struck she stands where she is (she hasn't seen it), and what she throws falls elsewhere
  const K = dsOf(), L = K.lamp, S = K.long, u = k * k * (3 - 2 * k); if (L.fast > 0.03) K.stays = true; if (K.stays) { S.x = e.x; S.y = e.y; dsTurnsAway(e); return; }
  const [ux, uy] = ssToward(S.way), [vx, vy] = ssToward(K.from[0] + angDiff(S.way, K.from[0]) * u), r = K.from[1] + (DS_STEPS_UP - K.from[1]) * u; S.x = L.x + ux * DS_STEPS_UP; S.y = L.y + uy * DS_STEPS_UP; e.x = L.x + vx * r; e.y = L.y + vy * r; dsTurnsAway(e);
}

// ---- the light, and what is in it
const dsShines = e => { const K = dsOf(); return e.scripted ? K.shines : dsHunts(e) ? DS_LOW : (DS_LEAST + (DS_MOST - DS_LEAST) * bdHeld((e.hp / e.max - BOSSES[e.boss].script.at) / (1 - BOSSES[e.boss].script.at), 0, 1)) * (1 - K.stolen); };
function dsHolds(s, x, y) {                            // a shadow is a band, away from the light, as wide as he is who throws it, and wider and wider
  const L = dsOf().lamp, bx = s.x - L.x, by = (s.y - L.y) / SS_FLAT, far = Math.max(1, Math.hypot(bx, by)), qx = x - L.x, qy = (y - L.y) / SS_FLAT, on = (qx * bx + qy * by) / far; return on > far && Math.abs(qx * by - qy * bx) < s.half * on;
}
function dsLook(x, y) {
  const K = dsOf(); let res = DS_LIT; for (const s of K.shades) if (dsHolds(s, x, y)) res = Math.max(res, s.wakes >= 1 ? DS_AWAKE : s.wakes > 0 ? DS_WAKES : DS_ASLEEP); return res < DS_AWAKE && ssFar(x, y, K.lamp.x, K.lamp.y) > K.wide + 4 ? DS_NIGHT : res;
}
function dsLantern([x, y]) {                           // his lantern. A blow sends it sliding over the stones, and it burns on; and through her, if she is where it goes
  const o = { square: 'lamp', x, y, way: [0, 1], fast: 0, atHer: false, low: false, grey: false, shut: false, white: 0 };
  o.aims = () => { const e = dsIt(), h = cb.hero; return dsHere(e) && !o.shut && o.fast <= 0 && cb.g >= dsOf().unburnt && !DS_ALL_ROUND.includes(dsAct(e)?.st) && Math.abs(angDiff(vgWay(o.x - h.x, o.y - h.y), vgWay(e.x - o.x, e.y - o.y))) < DS_LAMP.aims; };          // it wants to be struck when it would go at her
  o.struck = () => { if (o.shut || dsIt()?.scripted) return; const h = cb.hero; o.white = cb.g + 50; o.slides(ssFar(h.x, h.y, o.x, o.y) > 3 ? vgWay(o.x - h.x, o.y - h.y) : h.aim); };
  o.slides = (deg, hard = 1) => { const e = dsIt(), to = vgWay(e.x - o.x, e.y - o.y); o.atHer = dsHere(e) && Math.abs(angDiff(deg, to)) < DS_LAMP.aims; o.way = uv(o.atHer ? to : deg); o.fast = DS_LAMP.sets * hard; for (let i = 0; i < 4; i++) dsBit(o.x, o.y - 8, null, (o.atHer ? to : deg) + Math.random() * 100 - 50, 0.04 + Math.random() * 0.05); };
  o.update = step => {
    if (o.fast <= 0) return; const e = dsIt(), [x0, y0, x1, y1] = DS_LAMP.room; o.x += o.way[0] * o.fast * step; o.y += o.way[1] * SS_FLAT * o.fast * step;
    if (o.x < x0 || o.x > x1) { o.x = bdHeld(o.x, x0, x1); o.way[0] *= -1; o.fast *= 0.7; o.atHer = false; } if (o.y < y0 || o.y > y1) { o.y = bdHeld(o.y, y0, y1); o.way[1] *= -1; o.fast *= 0.7; o.atHer = false; }          // a wall gives it back
    const dx = e.x - o.x, dy = (e.y - o.y) / SS_FLAT; if (dsHere(e) && Math.hypot(dx, dy) < DS_LAMP.near) { o.atHer = false; dsBurns(e); } else if (o.atHer && dx * o.way[0] + dy * o.way[1] < 0) o.atHer = false; o.fast = Math.max(o.atHer ? 0.09 : 0, o.fast - DS_LAMP.slows * step);
  };
  o.draw = ctx => {
    const t = cb.g, f = o.grey ? (o.low ? 15 + Math.floor(t / 150) % 2 : 11 + Math.floor(t / 120) % 4) : o.low ? 8 + Math.floor(t / 170) % 2 : o.fast > 0.03 ? 4 + Math.floor(t / 70) % 4 : Math.floor(t / 120) % 4, px = Math.round(o.x), py = Math.round(o.y);
    groundShadow(ctx, px, py, 5.5, 2.5); if (t < o.white) lcWhite(ctx, DS_PIC.lantern, f, 0, 24, 28, px - 12, py - 23); else blit(ctx, DS_PIC.lantern, f * 24, 0, 24, 28, px - 12, py - 23);
  };
  return bdAdd(o);
}
function dsBurns(e) {                                  // the lantern has come through her
  const K = dsOf(), st = dsAct(e)?.st; if (!dsHere(e) || cb.g < K.unburnt || DS_ALL_ROUND.includes(st)) return; K.burnt++; dsClears(); dsInto(e, 'burns'); cb.shake = { from: cb.real, ms: 260, amp: 4 };
  for (let i = 0; i < 6; i++) dsBit(e.x, e.y - 20 - i * 6, null, 60 * i, 0.07, -0.02); cbLog('Its light goes through her. She never saw it come: strike'); dsLoses('burns', e.x, e.y - 34);
}
function dsBit(x, y, to, deg, v, up = 0, gives = null) {               // a little light: struck off the lantern it flies, and is gone; given back, it finds its way there
  const g0 = cb.g, [ux, uy] = ssToward(deg), o = { square: 'bit', over: true, x, y, vx: ux * v, vy: uy * v + up, until: g0 + (to ? 2400 : 340) };
  o.update = step => { if (to) { const dx = to.x - o.x, dy = to.y - 9 - o.y, d = Math.hypot(dx, dy) || 1, k = Math.min(1, step * 0.005); o.vx += (dx / d * 0.24 - o.vx) * k; o.vy += (dy / d * 0.24 - o.vy) * k; if (d < 8 || cb.g - g0 > 2200) { o.until = cb.g; gives?.(); return; } } o.x += o.vx * step; o.y += o.vy * step; };
  o.draw = ctx => blit(ctx, DS_PIC.glow, (to ? Math.floor((cb.g - g0) / 60) % 4 : Math.min(3, Math.floor((cb.g - g0) / 90))) * 9, 0, 9, 9, o.x - 4, o.y - 4); return bdAdd(o);
}
function dsHand(x, y, shade = null, along = 0, aside = 0, late = 0) {                  // it comes up where all is black, feels about, and closes on nothing. In somebody's shadow it goes with that
  const row = Math.floor(Math.random() * 3), o = { square: 'hand', x: Math.round(x), y: Math.round(y), born: cb.g + late, f: -1, seen: true };
  o.update = () => {
    let ms = cb.g - o.born; if (ms < 0) return; if (shade && shade.wakes < 1 && ms < 500) { o.born -= 500 - ms; ms = 500; } o.f = ms < 120 ? Math.floor(ms / 60) : ms < 500 ? 2 + (Math.floor(ms / 95) + row) % 3 : 5 + Math.floor((ms - 500) / 60); if (o.f > 6) { o.until = cb.g; return; }
    if (shade) { const L = dsOf().lamp, bx = shade.x - L.x, by = (shade.y - L.y) / SS_FLAT, far = Math.max(1, Math.hypot(bx, by)), ux = bx / far, uy = by / far, d = far + along, s = aside * shade.half * d / far; o.x = Math.round(L.x + ux * d - uy * s); o.y = Math.round(L.y + (uy * d + ux * s) * SS_FLAT); o.seen = dsIn(DS_STONES, o.x, o.y); }
  };
  o.draw = ctx => { if (o.f >= 0 && o.seen) blit(ctx, DS_PIC.hand, o.f * 26, row * 40, 26, 40, o.x - 13, o.y - 35); }; return bdAdd(o);
}
const dsPuff = (x, y) => { const o = ssOnce('puff', 32, 26, 16, 13, 5, 0, 66, x, y, false, DS_PIC.puff); o.over = true; o.sortY = null; };                          // a blow goes through her as through smoke
function dsSays(x, y, text, who = DS_THEIRS, holds = 1100) {            // it comes letter by letter, stands there, and goes as it came
  for (const o of cb.objs) if (o.square === 'words') o.until = cb.g; let w = 0; const at = [...text].map(c => { const q = w; w += c === ' ' ? 4 : DS_LONG[DS_LETTERS.indexOf(c)] + 2; return q; }), g0 = cb.g, n = text.length, x0 = Math.round(bdHeld(x - w / 2, CB.L + 6, CB.R - 6 - w)), y0 = Math.round(Math.max(16, y));
  bdAdd({ square: 'words', text, over: true, until: g0 + n * 90 + holds, draw: ctx => { for (let i = 0; i < n; i++) { const ms = cb.g - g0 - i * 45; if (ms >= 0 && ms <= holds + n * 45 && text[i] !== ' ') blit(ctx, DS_PIC.word, DS_LETTERS.indexOf(text[i]) * 12, who * 14, 12, 14, x0 + at[i] - 2, y0 + (ms < 60 ? 2 : 0)); } } });
}

// ---- one of those whom he knows: a baker, a farmer, a neighbour, somebody's grandmother, a boy. He who gets before one of them and strikes finds that it was only smoke
class DsMan {
  constructor(x, y, kind, dir, late = 0) { Object.assign(this, { square: 'man', x, y, kind: kind % 5, dir, part: 'comes', since: cb.g + late, stood: 0, steps: false, leaves: false, harmless: false, dead: false, shade: { x, y, half: 6.5, wakes: 0, move: 'round', at: 0 } }); bdAdd(this); }
  sortY() { return this.y; }
  there() { return this.part === 'stands'; }
  faces(deg) { if (Math.abs(angDiff(deg, this.dir * 45)) > 28) this.dir = glDir(deg); }                                    // on the edge of two views he keeps to the one that he has
  inFace() { const h = cb.hero, [ux, uy] = uv(this.dir * 45), dx = h.x - this.x, dy = (h.y - this.y) / SS_FLAT; return (dx * ux + dy * uy) / (Math.hypot(dx, dy) || 1) > 0.1; }
  aims() { return this.there() && !dsIt().scripted && this.inFace(); }
  struck() {
    if (!this.there() || dsIt().scripted) return; if (!this.inFace()) { dsPuff(this.x, this.y - 26); return; } const K = dsOf(); dsLoses('faced', this.x, this.y - 20); this.goes();
    if (this.leaves) dsBit(this.x, this.y - 22, K.lamp, 0, 0, -0.04, () => { K.stolen = Math.max(0, K.stolen - DS_EACH); });
  }
  goes() { if (this.part === 'goes') return; const K = dsOf(); this.part = 'goes'; this.since = Math.max(this.since, cb.g); this.dead = true; K.shades = K.shades.filter(s => s !== this.shade); this.shade.wakes = 0; }
  update(step) {
    const K = dsOf(), L = K.lamp, ms = cb.g - this.since; this.shade.x = this.x; this.shade.y = this.y; if (this.part === 'comes' && ms >= DS_STEP * 3) { this.part = 'stands'; K.shades.push(this.shade); } if (this.part === 'goes' && ms >= DS_STEP * 4) this.until = cb.g;
    if (!this.there() || !this.leaves) return; if (!this.harmless) { this.stood += step; this.shade.move = 'leave'; this.shade.wakes = this.stood < DS_SETS_OFF ? Math.max(0.01, this.stood / DS_SETS_OFF * 0.999) : 1; if (this.stood < DS_SETS_OFF) return; }          // it wakes before him, and then he sets off
    const dx = this.x - L.x, dy = (this.y - L.y) / SS_FLAT, far = Math.hypot(dx, dy) || 1; this.x += dx / far * DS_LEAVES * step; this.y += dy / far * SS_FLAT * DS_LEAVES * step; this.faces(Math.atan2(dy, dx) * 180 / Math.PI); this.steps = true;
    const out = !dsIn(DS_STONES, this.x, this.y); if (this.harmless) { if (far > K.wide + 6 || out) this.goes(); return; } const A = dsMove('leave'); dsHarms('leave', A.name, A.dmg, (x, y) => ssFar(x, y, this.x, this.y) < DS_WALKS_OVER, this.x, this.y); if (far > K.wide || out) { K.stolen = Math.min(0.6, K.stolen + DS_EACH); this.goes(); }
  }
  draw(ctx) {
    const ms = cb.g - this.since; if (ms < 0) return; const f = this.part === 'comes' ? Math.min(2, Math.floor(ms / DS_STEP)) : this.part === 'goes' ? 9 + Math.min(3, Math.floor(ms / DS_STEP)) : this.steps ? 5 + (Math.floor(ms / 110) + this.kind) % 4 : 3 + (Math.floor(ms / 420) + this.kind) % 2;
    blit(ctx, DS_PIC.folk, f * 48, (this.kind * 8 + this.dir) * 72, 48, 72, Math.round(this.x) - 24, Math.round(this.y) - 60);
  }
}
class DsRound {                                        // they go round the light, and their shadows go with them like the spokes of a wheel. Six leave room between them; ten don't: only where the smallest stands does it get out
  constructor(from, way, ten = false, more = false) {  // (more: six others, further out, and they go the other way)
    const K = dsOf(), R = DS_ROUND, wide = (360 - 2 * R.gap) / 10; Object.assign(this, { x: K.lamp.x, y: K.lamp.y, way, ten, from, angle: from, backs: 0, born: cb.g, ended: false, men: [], at: [] }); K.ring = this;
    for (let i = 0; i < (ten ? 10 : more ? 12 : 6); i++) { this.at.push(ten ? R.gap + wide * (i + 0.5) : 60 * (i % 6 + 0.5)); const m = new DsMan(...this.place(i), i * 3 + Math.floor(Math.abs(from) / 8), glDir(from + this.at[i]), (i * 3 % 10) * 45); m.shade.half = ten ? 14.1 : R.half; if (ten) m.shade.move = 'ring'; this.men.push(m); }
  }
  out(i) { return !this.ten && i > 5; }
  goesAt(i) { return (this.out(i) ? 2 * this.from - this.angle : this.angle) + this.at[i]; }
  place(i) { const [ux, uy] = ssToward(this.goesAt(i)), R = DS_ROUND, r = this.ten ? R.shut : this.out(i) ? R.out : R.far; return [this.x + ux * r, this.y + uy * r]; }
  hers() { const [ux, uy] = ssToward(this.angle - DS_ROUND.beside); return [this.x + ux * DS_ROUND.shut, this.y + uy * DS_ROUND.shut]; }
  ends() { if (this.ended) return; this.ended = true; for (const m of this.men) m.goes(); }
  update(step) {
    const K = dsOf(), R = DS_ROUND, ms = cb.g - this.born; if (this.ended) return; if (ms > R.lasts || ssFar(K.lamp.x, K.lamp.y, this.x, this.y) > R.far - 2) { this.ends(); return; }                 // (it has got out: they have lost the light)
    const n = this.ten ? 3 : 2; if (this.backs < n - 1 && ms > R.warns + (R.lasts - R.warns) / n * (this.backs + 1)) { this.backs++; this.way *= -1; } this.angle += this.way * (this.ten ? R.shuts : R.fast) * step * bdHeld((ms - 300) / 900, 0, 1); if (this.men.every(m => m.dead)) { this.ends(); return; }
    this.men.forEach((m, i) => { if (m.dead) return; [m.x, m.y] = this.place(i); m.shade.x = m.x; m.shade.y = m.y; m.steps = ms > 400; m.faces(this.goesAt(i) + (this.ten ? 0 : this.way * (this.out(i) ? -90 : 90))); m.shade.wakes = bdHeld((ms - 300) / (R.warns - 300), 0, 1); });
  }
}
function dsClears() { const K = dsOf(); K.mark = K.scarf = null; dsSleeps(); K.ring?.ends(); for (const m of dsFolk()) m.goes(); K.lamp.shut = false; }                           // all of them go

// ---- how it goes on
function dsStart(e, A) {
  const K = dsOf(), a = e.act = { kind: 'square', A, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true }; if (!K.on) { dsBegins(e, a); return; }
  if (!K.late && e.phase > 1) { K.late = true; K.turn = 0; } if (dsHugs(e, DS_PATIENT / 2)) return; const turns = DS_TURNS[K.late ? 1 : 0], id = turns[K.turn++ % turns.length]; a.A = dsMove(id); if (id === 'scarf') K.hunts = 0;
  if (id === 'shadow') dsStirs(e, a, 'stirs'); else dsEnter(e, a, { round: 'calls', leave: 'calls', scarf: 'sinks', alone: 'gathers' }[id]);
}
function dsEnter(e, a, st) { a.st = st; a.g0 = cb.g; a.did = false; e.since = cb.g; e.outside = DS_GONE.includes(st); e.away = false; if (!DS_LONG_STATES.includes(st)) dsSleeps(); }
function dsInto(e, st, id = 'shadow') { const a = dsAct(e) ?? (e.act = { kind: 'square', A: dsMove(id), g0: cb.g, hit: Infinity, x: e.x, y: e.y, struck: true }); a.end = Infinity; a.rest = undefined; dsEnter(e, a, st); }          // whatever she was about to do
function dsRests(e, a, ms = BOSSES[e.boss].rest[dsOf().late ? 1 : 0]) { const K = dsOf(); K.mark = K.scarf = null; dsSleeps(); a.end = cb.g; a.rest = ms; }
function dsBegins(e, a) {                              // an empty square, and a lantern in the middle of it. (A square has no columns)
  const K = dsOf(); K.on = true; e.x = DS_MIDDLE[0]; e.y = DS_MIDDLE[1] - 42; e.aim = 270; ssTurned(e); PILLARS.length = 0; K.lamp = dsLantern(DS_MIDDLE); bdAdd({ square: 'air', ground: true, update: step => dsLives(e, step) }); bdAdd({ square: 'moths', over: true, update: dsMoths, draw: dsDrawMoths }); dsEnter(e, a, 'waits');
}
const dsTurnsAway = e => { const L = dsOf().lamp; e.aim = ssSees(e.x - L.x, e.y - L.y); };                               // she turns to nobody. She has her back to the light, and that is all
function dsHugs(e, ms) {                               // he has been standing before her for so long
  const K = dsOf(), h = cb.hero; if (!dsBefore(e, h.x, h.y) || ssFar(h.x, h.y, e.x, e.y) > DS_ARMS) { K.near = cb.g; return false; } if (cb.g - K.near < ms || cb.g - K.hugged < DS_LONELY) return false;
  K.hugged = cb.g; e.aim = e.view * 45; dsInto(e, 'opens', 'embrace'); e.act.A = dsMove('embrace'); K.mark = vgRed(ssFan(e.x, e.y, DS_ARMS, e.aim, DS_WIDE)); return true;
}
function dsStepOn(e, step) {                           // one step of a move; at its end she rests (gbStep)
  const K = dsOf(), a = e.act, h = cb.hero, st = a.st, ms = cb.g - a.g0, all = DS_OWN[st][0], k = bdHeld(ms / all, 0, 1), over = ms >= all, next = s => dsEnter(e, a, s); if (e.scripted) { dsEndsSo(e, a, step, ms, over); return; }
  switch (st) {
    case 'waits': if (over) next('rises'); break;
    case 'rises': if (over) { e.outside = false; dsRests(e, a, 300); } break;
    case 'stirs': case 'again': dsStepsUp(e, k); K.long.wakes = Math.max(0.01, k * 0.999); if (over) { next('wakes'); a.times = (a.times ?? 0) + 1; K.long.wakes = 1; cb.shake = { from: cb.real, ms: 260, amp: 4 }; } break;
    case 'wakes': dsTurnsAway(e); K.long.x = e.x; K.long.y = e.y; if (!over) break; if (a.times < DS_TIMES[K.late ? 1 : 0]) dsStirs(e, a, 'again'); else dsRests(e, a); break;
    case 'opens': K.mark.fill = k; if (over) { const [ux, uy] = ssToward(e.view * 45); K.from = [e.x, e.y]; K.goal = [e.x + ux * DS_LUNGE, e.y + uy * DS_LUNGE]; K.hugs = false; next('closes'); } break;
    case 'closes': {
      const u = bdHeld(ms / 200, 0, 1), v = 1 - (1 - u) * (1 - u), M = K.mark; [e.x, e.y] = dsKept(DS_FIELD, K.from[0] + (K.goal[0] - K.from[0]) * v, K.from[1] + (K.goal[1] - K.from[1]) * v);
      if (!a.did && ms >= DS_STEP) { a.did = true; M.fill = 1; M.landed = cb.g; cb.shake = { from: cb.real, ms: 200, amp: 4 }; dsGrasps(M, ...K.from, DS_ARMS, 30); K.hugs = dsHarms('embrace', a.A.name, a.A.dmg, (x, y) => M.holds(Math.round(x), Math.round(y)), e.x, e.y) === 'hurt'; } if (over) if (K.hugs) dsRests(e, a); else { next('empty'); K.mark = null; } break;
    }
    case 'empty': case 'breathes': if (over) dsRests(e, a, 200); break;
    case 'calls': dsTurnsAway(e); dsHandsIn(step); if (over) { next('calling'); a.waves = 0; if (a.A.id === 'round') new DsRound(Math.random() * 360, Math.random() < 0.5 ? 1 : -1, false, K.late); } break;
    case 'calling': { const waits = a.A.id === 'leave' && a.waves < DS_WAVES[K.late ? 1 : 0]; dsTurnsAway(e); if (waits && ms >= a.waves * DS_NEXT) dsLeave(h, a); if (ms > 700 && !waits && !dsFolk().length || over) { dsClears(); dsRests(e, a); } break; }
    case 'sinks': if (over) dsHangs(e, a); break;
    case 'hangs': if (k < 0.5) dsLine(h, true); else if (K.mark.aims) dsLine(h, false); K.mark.fill = k; K.scarf = [...K.from, ...K.goal, Math.min(1, k * 1.5)]; if (over) { K.mark.fill = 1; K.mark.landed = cb.g; [e.x, e.y] = K.from; e.aim = glDir(vgWay(K.goal[0] - e.x, K.goal[1] - e.y)) * 45; ssTurned(e); next('flies'); } break;
    case 'flies': dsFlies(e, a, ms); break;
    case 'slips': if (over) { K.hunts++; if (K.hunts < DS_HUNTS_ON[K.late ? 1 : 0]) dsHangs(e, a); else dsComesUp(e, a); } break;
    case 'comes': if (over) next('breathes'); break;
    case 'gathers': dsHandsIn(step); if (over) dsShutsIn(e, a); break;
    case 'enters': case 'alone': dsInRing(e, a, step); if (a.st === 'enters' && over) next('alone'); break;
    case 'burns': dsTurnsAway(e); if (over) next('dazed'); break;
    case 'dazed': dsTurnsAway(e); if (over) { K.unburnt = cb.g + DS_AGAIN; dsRests(e, a, 160); } break;
  }
}
function dsPose(e, a, t = cb.g) {                      // which of her drawings is up: [action, drawing]
  const [all, act, seen] = DS_OWN[a.st], ms = Math.max(0, t - a.g0); if (!seen) { const [, n, d] = BOSSES[e.boss].anims[act]; return [act, Math.floor(ms / d) % n]; } return [act, seen[Math.min(seen.length - 1, Math.floor(ms / all * seen.length))]];
}
function dsLives(e, step) {                            // whatever she does: the light, and what lies in it
  const K = dsOf(), h = cb.hero, L = K.lamp, t = cb.g; K.hers.x = e.x; K.hers.y = e.y; if (dsHere(e) !== K.shades.includes(K.hers)) K.shades = dsHere(e) ? [...K.shades, K.hers] : K.shades.filter(s => s !== K.hers);
  const want = dsShines(e); K.wide += bdHeld(want - K.wide, -DS_EASES * step, DS_EASES * step); K.ring?.update(step); if (K.ring?.ended) K.ring = null; if (e.dead || e.scripted) return; if (e.hp <= e.max * BOSSES[e.boss].script.at) { gbScripted(e); return; }
  for (const s of K.shades) if (s.wakes >= 1 && dsHolds(s, h.x, h.y)) { const A = dsMove(s.move === 'ring' ? 'alone' : s.move), d = Math.hypot(s.x - h.x, s.y - h.y) || 1; dsHarms(s.move, A.name, A.dmg, (x, y) => dsHolds(s, x, y), h.x + (s.x - h.x) / d * 6, h.y + (s.y - h.y) / d * 6); break; }
  if (!dsHunts(e) && ssFar(h.x, h.y, L.x, L.y) > K.wide + 4) {        // where it doesn't get, somebody takes hold of him (and throws him back to the light)
    if (K.dark < 0) K.dark = t; else if (t - K.dark >= DS_BITES) { const [ux, uy] = bdUnit(h.x - L.x, h.y - L.y); if (dsHarms('night', 'The dark', 16, (x, y) => ssFar(x, y, L.x, L.y) > K.wide + 4, h.x + ux * 6, h.y + uy * 6)) K.dark = t; }
  } else K.dark = -1;
  dsHands(e, h, t); const calm = !e.act || DS_CALM.includes(dsAct(e)?.st); if (K.stolen > 0 && dsAct(e)?.st !== 'calling') K.stolen = Math.max(0, K.stolen - step * 0.00013); if (calm) dsGlides(e, h, step); if (!e.act) dsHugs(e, DS_PATIENT);
}
function dsHands(e, h, t) {
  const K = dsOf(), L = K.lamp; for (const s of K.shades) {
    if (s.wakes < 1 || t < s.at) continue; const wide = s === K.long; if (t - s.at > 400) for (let i = 0; i < (wide ? 44 : 14); i++) dsHand(0, 0, s, wide ? 10 + i * 6 : 16 + i * 19, wide ? Math.sin(i * 2.4) * 0.92 : [-0.5, 0.5, 0][i % 3], i * (wide ? 5 : 15));          // it has just got up: they come up along it, one after another
    else for (let i = 0; i < (wide ? 5 : 1); i++) dsHand(0, 0, s, 14 + Math.random() * 250, Math.random() * 1.6 - 0.8); s.at = t + 105;
  }
  if (dsHunts(e) || t < K.darkAt) return; K.darkAt = t + 60; const [ux, uy] = ssToward(Math.random() * 360), r = 13 + Math.random() * 21, x = h.x + ux * r, y = h.y + uy * r; if (ssFar(x, y, L.x, L.y) > K.wide + 9 && dsIn(DS_STONES, x, y)) dsHand(x, y);
}
function dsGrasps(M, x, y, far, n) {                   // and with her arms all of theirs close: the ground is full of hands
  for (let i = 0, got = 0; i < 300 && got < n; i++) { const [ux, uy] = ssToward(Math.random() * 360), d = far * Math.sqrt(Math.random()), px = x + ux * d, py = y + uy * d; if (d > 18 && M.holds(Math.round(px), Math.round(py)) && dsIn(DS_STONES, px, py)) { dsHand(px, py, null, 0, 0, d * 1.2); got++; } }
}
function dsGlides(e, h, step) {                        // she keeps behind the light, as a shadow does: never near, never far, and rather where Lio isn't. (While it slides she doesn't: she hasn't seen it)
  const K = dsOf(), L = K.lamp; if (L.fast > 0.04) return; const is = vgWay(e.x - L.x, e.y - L.y), a = is + bdHeld(angDiff(vgWay(L.x - h.x, L.y - h.y), is), -DS_DRIFTS * step, DS_DRIFTS * step), to = dsRoomed(e, a, bdHeld(ssFar(e.x, e.y, L.x, L.y), DS_NEAREST, DS_FARTHEST));
  K.glides = ssFar(...to, e.x, e.y) > (K.glides ? 0.4 : 3); if (K.glides) dsGoes(e, to, DS_GLIDES * step); if (!e.act) e.moving = K.glides; dsTurnsAway(e);
}
function dsRoomed(e, deg, d) {                         // so far from the lantern, that way or as nearly that way as there is room for her, and for Lio before her
  const L = dsOf().lamp; for (let i = 0; i < 13; i++) for (const turn of [i, -i]) for (const r of [d, DS_NEAREST]) { const [ux, uy] = ssToward(deg + turn * 15), x = L.x + ux * r, y = L.y + uy * r; if (dsIn(DS_ROOM, x, y)) return [x, y]; } return [e.x, e.y];
}
function dsHandsIn(step) {                             // beside a wall there is no room round the light: hands take it and push it out into the square
  const K = dsOf(), L = K.lamp, to = dsKept(DS_RINGS, L.x, L.y); if (to[0] === L.x && to[1] === L.y) return; L.fast = 0; const [ux, uy] = bdUnit(L.x - to[0], L.y - to[1]); dsGoes(L, to, 0.26 * step); if (cb.g >= K.handsAt) { K.handsAt = cb.g + 45; dsHand(L.x + ux * 9 + Math.random() * 14 - 7, L.y + uy * 9 + Math.random() * 6 - 3); }
}
function dsLeave(h, a) {                               // eight of them, and then eight more where those have left room
  const L = dsOf().lamp; a.to ??= vgWay(h.x - L.x, h.y - L.y); for (let i = 0; i < 8; i++) { const deg = a.to + 45 * (i + (a.waves % 2 ? 0 : 0.5)), [ux, uy] = ssToward(deg); new DsMan(L.x + ux * DS_FROM, L.y + uy * DS_FROM, i * 2 + 1 + a.waves, glDir(deg)).leaves = true; } a.waves++;
}

// ---- The Red Scarf
function dsHangs(e, a) {                               // somewhere in the dark, not too near: and from there through him, and on
  const K = dsOf(), h = cb.hero, L = K.lamp; let from = null; for (let i = 0; i < 24 && !from; i++) { const [ux, uy] = ssToward(Math.random() * 360), r = 92 + Math.random() * 32, x = h.x + ux * r, y = h.y + uy * r; if (dsIn(DS_FIELD, x, y) && ssFar(x, y, L.x, L.y) > DS_LOW + 8) from = [x, y]; }
  if (!from) { const [ux, uy] = bdUnit(DS_MIDDLE[0] - h.x, DS_MIDDLE[1] - h.y); from = [h.x + ux * 70, h.y + uy * 70]; } K.from = from; [e.x, e.y] = from; dsLine(h, true); dsEnter(e, a, 'hangs');
}
function dsLine(h, aims) {                             // where she will come: dotted, as long as she only looks. As far as there is room, and no farther than well past him
  const K = dsOf(), [x0, y0] = K.from, dx = h.x - x0, dy = (h.y - y0) / SS_FLAT, d = Math.hypot(dx, dy) || 1; if (aims || !K.mark) for (let i = 0; i < 60; i++) { const x = x0 + dx / d * i * 4, y = y0 + dy / d * SS_FLAT * i * 4; if (!dsIn(DS_FIELD, x, y) || i * 4 > d + 78) break; K.goal = [x, y]; }
  const at = [x0, y0, ...K.goal].map(Math.round), fill = K.mark?.fill ?? 0; if (K.mark?.aims === aims && at.every((v, i) => v === K.mark.line[i])) return;
  K.mark = Object.assign(aims ? { holds: () => false, landed: null, draw: ctx => { const [ax, ay, bx, by] = at, n = Math.hypot(bx - ax, by - ay); ctx.fillStyle = VG_RED; for (let i = 0; i < n; i++) if (i % 6 < 3) ctx.fillRect(Math.round(ax + (bx - ax) * i / n), Math.round(ay + (by - ay) * i / n), 1, 1); } } : vgRed(ssPath(...at, DS_LANE)), { aims, line: at, fill });
}
function dsFlies(e, a, ms) {
  const K = dsOf(), L = K.lamp, long = ssFar(...K.from, ...K.goal), gone = Math.min(long, ms * DS_FLIES), [ux, uy] = ssToward(vgWay(K.goal[0] - K.from[0], K.goal[1] - K.from[1])); e.x = K.from[0] + ux * gone; e.y = K.from[1] + uy * gone; K.scarf = [e.x, e.y, ...K.goal, 1];
  if (cb.g >= K.handsAt) { K.handsAt = cb.g + 30; const [sx, sy] = [-uy / SS_FLAT, ux * SS_FLAT]; for (const q of [-1, 1]) { const w = q * (8 + Math.random() * 20); dsHand(e.x + sx * w, e.y + sy * w); } }          // and hands behind her, to either side
  if (ssFar(L.x, L.y, e.x, e.y) < DS_TOUCHES) { K.scarf = null; if (cb.g >= K.unburnt) { dsBurns(e); return; } }           // it stands in her way
  if (!a.did && dsHarms('scarf', a.A.name, a.A.dmg, (x, y) => ssFar(x, y, e.x, e.y) < DS_LANE && K.mark.holds(Math.round(x), Math.round(y)), ...K.from)) a.did = true; if (gone >= long) { K.scarf = null; dsEnter(e, a, 'slips'); }
}
function dsComesUp(e, a) { const L = dsOf().lamp, h = cb.hero; dsOf().mark = null; [e.x, e.y] = dsRoomed(e, vgWay(L.x - h.x, L.y - h.y), 84); dsTurnsAway(e); ssTurned(e); dsEnter(e, a, 'comes'); }

// ---- You Were Always Alone
function dsShutsIn(e, a) { const K = dsOf(), L = K.lamp, h = cb.hero; L.shut = true; L.fast = 0; K.hp0 = e.hp; new DsRound(vgWay(h.x - L.x, h.y - L.y), Math.random() < 0.5 ? 1 : -1, true); dsEnter(e, a, 'enters'); dsSays(L.x, L.y - 84, 'YOU WERE ALWAYS ALONE.'); dsInRing(e, a, 0); ssTurned(e); }
function dsInRing(e, a, step) {
  const K = dsOf(), R = K.ring, h = cb.hero; if (!R || R.ended) { K.lamp.shut = false; dsRests(e, a); return; } [e.x, e.y] = R.hers(); dsTurnsAway(e); const dx = h.x - R.x, dy = (h.y - R.y) / SS_FLAT, d = Math.hypot(dx, dy) || 1;
  if (d < DS_ROUND.shut + 14 && !h.held) cbClampMove(h, h.x + dx / d * 0.11 * step, h.y + dy / d * SS_FLAT * 0.11 * step, (x, y) => blocked(x, y, 4));                     // nobody stays inside: they press him out, and that is all
  if (K.hp0 - e.hp >= e.max * DS_BREAKS) { dsClears(); cb.shake = { from: cb.real, ms: 260, amp: 4 }; dsEnter(e, a, 'dazed'); cbLog('The ring breaks, and there is the light: strike'); }
}

// ---- small things
function dsMoths(step) { const K = dsOf(), L = K.lamp; K.swarm ??= [L.x, L.y]; const k = Math.min(1, step * 0.003); K.swarm[0] += (L.x - K.swarm[0]) * k; K.swarm[1] += (L.y - K.swarm[1]) * k; K.moths = K.moths.map((a, i) => a + (0.0974 + 0.02 * i) * step * (i % 2 ? 1 : -1)); }
function dsDrawMoths(ctx) {                            // they keep their backs to the light, and so they fly round and round it
  const K = dsOf(), t = cb.g; if (!K.swarm || dsIt()?.scripted) return; K.moths.forEach((a, i) => { const r = 15 + 3.5 * i + 5 * Math.sin(t / 430 + i * 2.1), [ux, uy] = ssToward(a); blit(ctx, DS_PIC.moth, (Math.floor(t / 60) + i) % 2 * 11, glDir(a + (i % 2 ? 90 : -90)) * 11, 11, 11, Math.round(K.swarm[0] + ux * r) - 5, Math.round(K.swarm[1] + uy * r - 12 - 3 * i - 4 * Math.sin(t / 310 + i)) - 5); });
}
function dsOver(ctx) {                                 // over everyone: her scarf. It is all that one sees of her in the dark, and it lies where she will come
  const S = cb.square?.scarf; if (!S) return; const [x0, y0, x1, y1, shown] = S, dx = x1 - x0, dy = y1 - y0, whole = Math.hypot(dx, dy), long = whole * shown; if (long < 4) return; const ux = dx / whole, uy = dy / whole, up = Math.abs(ux) > Math.abs(uy), t = cb.g; let last = null;
  for (let i = 0; i < long; i++) {                     // put down column by column, or row by row
    const wave = (3.4 * Math.sin(i / 13 - t / 85) + 1.6 * Math.sin(i / 6.1 - t / 60)) * bdHeld(i / 26, 0.3, 1), x = Math.round(x0 + ux * i - uy * wave), y = Math.round(y0 + uy * i + ux * wave - 5), on = up ? x : y; if (on === last) continue; last = on;
    const bar = Math.floor(i / 7) % 3, bit = (w0, n, tone) => { ctx.fillStyle = DS_SCARF[tone]; if (up) ctx.fillRect(x, y + w0, 1, n); else ctx.fillRect(x + w0, y, n, 1); };
    if (i > long - 5) { for (const w of [-2, 0, 2]) bit(w, 1, 2); continue; } bit(-3, 7, 0); if (i < 2) continue; bit(-2, 5, bar ? 2 : 1); bit(2, 1, 1); if (bar === 1) bit(-1, 1, 3);            // its fringe; its stripes
  }
}

// ---- the stones, and the light on them (lamplight.gdshader). The sheet holds the square six times: in the tones of the night, of the light's rim, of the light, of right beside the lantern, of the other light, and of the
// morning. Every pixel is taken from the one whose light falls there, by masks that are only laid over the pictures: so it works from a file, too, where a page may not look at a picture's pixels
const DS_WALL = 34, DS_GRAIN = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5].map(v => (v + 0.5) / 16 - 0.5), DS_WHITE = 0xffffffff;
const DS_TONES = { edge: lcHue(0.894, 0.188, 0.298), wakes: lcHue(0.894, 0.188, 0.298, 0.1), fills: lcHue(0.894, 0.188, 0.298, 0.3), last: lcHue(0.554, 0.117, 0.185), awake: lcHue(0.092, 0, 0.053, 0.38) };
let dsSheet = null;
const dsPad = () => { const c = Object.assign(document.createElement('canvas'), { width: STAGE.W, height: CB.H }), p = c.getContext('2d'), d = p.createImageData(STAGE.W, CB.H); return { c, p, d, px: new Uint32Array(d.data.buffer) }; };
function dsPart(ctx, k) { ctx.drawImage(img(DS_PIC.floor), k % 2 * 800 + STAGE.X + 280, (k >> 1) * 400 + 48, STAGE.W, CB.H, 0, 0, STAGE.W, CB.H); }                   // the stage's part of one of its six pictures
function dsLays(K, wide, grey, dawn) {                 // (here x = 0 is the stage's left edge)
  const S = dsSheet ??= { out: dsPad(), rows: [1, 2, 3, 4, 5].map(dsPad), red: dsPad(), shade: new Uint8Array(STAGE.W * CB.H), key: '', at: -1e9 }, W_ = STAGE.W, H_ = CB.H, h = cb.hero, L = K.lamp, lx = Math.round(L.x) - STAGE.X, ly = Math.round(L.y), im = img(DS_PIC.floor); K.his.x = h.x; K.his.y = h.y;
  const folk = [...K.shades, ...(Math.hypot(h.x - L.x, h.y - L.y) > 5 ? [K.his] : [])], key = [ready(im), lx, ly, Math.round(wide), Math.floor(grey), dawn === null ? '' : Math.floor(dawn), ...folk.flatMap(s => [Math.round(s.x * 2), Math.round(s.y * 2), s.half, Math.ceil(s.wakes * 4), s.wakes >= 1])].join();
  if (key === S.key && S.of === K || cb.real - S.at < 30 && S.of === K) return S.out.c; S.key = key; S.of = K; S.at = cb.real; const shade = S.shade; shade.fill(0);
  for (const s of folk) {                              // row by row: from where to where it reaches. 1: it sleeps; 2, and 3 as far as it is full: it wakes; 4: it is awake
    const bx = s.x - STAGE.X - lx, by = (s.y - ly) / SS_FLAT, far = Math.max(1, Math.hypot(bx, by)), ux = bx / far, uy = by / far, to = Math.ceil(s.wakes * 4) / 4 * 540, v = s.wakes >= 1 ? 4 : s.wakes > 0 ? 2 : 1;
    for (let y = 0; y < H_; y++) {
      const Y = (Math.max(y, DS_WALL) - ly) / SS_FLAT; let lo = -1e9, hi = 1e9; for (const [A, C] of [[ux, Y * uy - far], [s.half * ux - far * uy, Y * (s.half * uy + far * ux)], [s.half * ux + far * uy, Y * (s.half * uy - far * ux)]]) if (Math.abs(A) < 1e-9) { if (C <= 0) hi = -1e9; } else if (A > 0) lo = Math.max(lo, -C / A); else hi = Math.min(hi, -C / A);
      const x0 = Math.max(0, Math.floor(lx + lo) + 1), x1 = Math.min(W_ - 1, Math.ceil(lx + hi) - 1); for (let x = x0, i = y * W_ + x0; x <= x1; x++, i++) { const q = v === 2 && (x - lx) * ux + Y * uy - far < to ? 3 : v; if (shade[i] < q) shade[i] = q; }
    }
  }
  const M = S.rows.map(r => r.px), red = S.red.px, on = [false, false, false, false, false]; for (const m of M) m.fill(0); red.fill(0); let reds = false;
  const from = [wide * 0.27, wide * 0.74, wide], most = Math.max(wide, grey) + 8, edges = wide + 8;
  for (let y = 0; y < H_; y++) {                       // what the light doesn't reach stays as it is: only the shadows in it are looked at
    const Y = (Math.max(y, DS_WALL) - ly) / SS_FLAT, wall = Math.max(0, DS_WALL - y) * 0.8, YY = Y * Y, line = y * W_, reach = most - wall, half = reach > Math.abs(Y) ? Math.sqrt(reach * reach - YY) : -1, x0 = Math.max(0, Math.floor(lx - half)), x1 = Math.min(W_ - 1, Math.ceil(lx + half)), g = (y & 3) * 4;
    for (let x = 0, i = line; x < W_; x++, i++) {
      if (dawn !== null && y + (x + STAGE.X) * 0.28 + DS_GRAIN[g + (x & 3)] * 18 < dawn) { M[4][i] = DS_WHITE; on[4] = true; continue; } const s = shade[i], near = half >= 0 && x >= x0 && x <= x1; if (!near && s < 2) continue;
      let row = 0, far = 1e9; if (near) { const X = x - lx; far = Math.sqrt(X * X + YY) + wall; const d = far + DS_GRAIN[g + (x & 3)] * 15; if (grey > 0 && d < grey) { M[3][i] = DS_WHITE; on[3] = true; continue; } row = d < from[0] ? 3 : d < from[1] ? 2 : d < from[2] ? 1 : 0; }
      if (s) {
        row = s > 2 ? 0 : row > 1 ? 1 : row; if (s > 1) { const edge = far < edges && ((x < W_ - 1 ? shade[i + 1] : s) < 2 || (x ? shade[i - 1] : s) < 2 || (y < H_ - 1 ? shade[i + W_] : s) < 2 || (y ? shade[i - W_] : s) < 2); red[i] = s > 3 ? edge ? DS_TONES.last : DS_TONES.awake : edge ? DS_TONES.edge : s > 2 ? DS_TONES.fills : DS_TONES.wakes; reds = true; }
      }
      if (row) { M[row - 1][i] = DS_WHITE; on[row - 1] = true; }
    }
  }
  const p = S.out.p; p.clearRect(0, 0, W_, H_); if (ready(im)) dsPart(p, 0);
  S.rows.forEach((r, k) => { if (!on[k] || !ready(im)) return; r.p.globalCompositeOperation = 'source-over'; r.p.putImageData(r.d, 0, 0); r.p.globalCompositeOperation = 'source-in'; dsPart(r.p, k + 1); p.drawImage(r.c, 0, 0); });
  if (reds) { S.red.p.putImageData(S.red.d, 0, 0); p.drawImage(S.red.c, 0, 0); } return S.out.c;
}
function dsFloor(ctx) {                                // over the floor, under everyone
  const K = cb.square; if (!K?.on) return; const t = cb.g, grey = K.greys === null ? 0 : Math.min(680, (t - K.greys) * 0.92), dawn = K.dawns === null ? null : -45 + (t - K.dawns) * 0.24, wide = Math.max(0, K.wide + [0, 2, -1, 3, 1, -2][Math.floor(t / 110) % 6] * Math.min(1, K.wide / 60));
  ctx.drawImage(dsLays(K, wide, grey, dawn), STAGE.X, 0); if (!grey) dsEyes(ctx, K, wide, t); K.mark?.draw(ctx); if (K.book) dsBook(ctx, K.book);
}
function dsEyes(ctx, K, wide, t) {                     // somebody looks at him out of the dark
  const h = cb.hero, L = K.lamp; for (let j = 0, i = 0; j < 9; j++) for (let k = 0; k < 17; k++) {       // (all over the square)
    if ((k * 5 + j) % 3 === 0) continue; const x = -150 + k * 33 + j % 2 * 14 + (k * 7 + j * 5) % 9, y = 50 + j * 28 + (k * 11 + j * 3) % 13, beat = (Math.floor(t / 90) + i++ * 37) % 61; if (beat < 3 || !(ssFar(x, y, L.x, L.y) > wide + 12 || K.shades.some(s => s.wakes >= 1 && dsHolds(s, x, y)))) continue;
    const [ux, uy] = bdUnit(h.x - x, h.y - y); ctx.fillStyle = beat < 6 ? '#8a3422' : '#e87a30'; for (const q of [-2, 2]) ctx.fillRect(x + Math.round(ux) + q, y + Math.round(uy), 1, 1);
  }
}

// ---- the end: the fight cannot be won. Everyone leaves, he is on his knees, and in the black a book floats open
function dsEnds(e) {                                   // (gbScripted)
  const K = dsOf(), h = cb.hero, L = K.lamp, st = dsAct(e)?.st, gone = !dsHere(e) || dsHunts(e); dsClears(); e.act = { kind: 'square', A: { id: 'end', name: 'Everyone Leaves' }, g0: cb.g, hit: Infinity, end: Infinity, x: e.x, y: e.y, struck: true }; if (gone && st) dsComesUp(e, e.act); e.scripted = true; e.hp = Math.round(e.max * BOSSES[e.boss].script.at); e.outside = false;
  for (const o of cb.objs) if (o.until > cb.g && !['lamp', 'air', 'moths', 'man'].includes(o.square)) o.until = cb.g; for (const o of cb.anims) if (o.loop || o.follow || o.until > cb.g + 300) o.until = cb.g + 200;           // (of Lio's own things, too: nothing burns or spins there now)
  L.fast = 0; K.shines = Math.min(K.wide, 130); K.lio = { x: h.x, y: h.y - 2, cuts() {} }; Object.assign(h, { held: { by: K.lio, until: Infinity }, seq: null, slide: null, knock: null, toss: null, ride: null, hidden: null, mode: null, hurtAt: -1e9, busyUntil: cb.g }); cb.charging = cb.down = null; cb.queued = false; cb.combo = 0; e.stopUntil = 0; e.venom = e.burn = e.chill = e.static = e.dazzleUntil = 0; dsEnter(e, e.act, 'end_gust');
}
function dsHe(act, f, deg = 270) { const h = cb.hero; h.aim = deg; h.face = dirOf8(deg); h.seq = [[act, f, 1e9]]; h.t0 = cb.g; }
function dsHeGoes(ms) {                                // to his lantern. True when he is there
  const o = dsOf().lio, x = o.x, y = o.y + 2, dx = DS_KNEES[0] - x, dy = DS_KNEES[1] - y, d = Math.hypot(dx, dy); if (d < 1.5) { o.x = DS_KNEES[0]; o.y = DS_KNEES[1] - 2; return true; } const k = Math.min(1, 0.062 * ms / d); o.x += dx * k; o.y += dy * k; dsHe('run', Math.floor(cb.g / 90) % 8, Math.atan2(dy, dx) * 180 / Math.PI); return false;
}
function dsEndsSo(e, a, step, ms, over) {
  const K = dsOf(), L = K.lamp, h = cb.hero, next = s => dsEnter(e, a, s), once = (at, fn) => { if (!a.did && ms >= at) { a.did = true; fn(); } }, looks = () => dsHe('idle', 0, Math.atan2(e.y - h.y, e.x - h.x) * 180 / Math.PI), shakes = (amp, long) => { cb.shake = { from: cb.real, ms: long, amp }; };
  switch (a.st) {
    case 'end_gust':                                   // all of it goes out of her, and the lantern is blown along the stones
      looks(); dsGoes(L, DS_LAST, 0.19 * step); once(0, () => { shakes(5, 420); cbLog('This fight cannot be won'); }); if (!over) break; next('end_walks'); dsSays(120, 78, "YOU'RE ALONE.", DS_THEIRS, 1200); cbLog('  "You\'re alone."');
      for (let i = 0; i < 8; i++) { const d = 45 * (i + 0.5), [ux, uy] = ssToward(d), m = new DsMan(L.x + ux * 34, L.y + uy * 34, i * 2 + 1, glDir(d), (i * 3 % 8) * 60); m.leaves = m.harmless = true; } break;
    case 'end_walks': {                                // everyone leaves
      dsGoes(L, DS_LAST, 0.19 * step); K.shines = 104; dsTurnsAway(e); const [ux, uy] = ssToward(vgWay(e.x - L.x, e.y - L.y)); [e.x, e.y] = dsKept([CB.L + 30, 74, CB.R - 30, 280], e.x + ux * 0.015 * step, e.y + uy * 0.015 * step); if (dsHeGoes(step)) looks(); if (over) { next('end_looks'); dsSays(120, 78, 'YOU WERE ALWAYS ALONE.', DS_THEIRS, 900); cbLog('  "You were always alone."'); } break; }
    case 'end_looks': K.shines = 82; if (dsHeGoes(step)) looks(); if (over) next('end_kneels'); break;                      // she looks round, once, and Mae waves
    case 'end_kneels':
      e.away = true; K.shines = 26; if (dsHeGoes(step * 1.6)) dsHe(ms < 260 ? 'hurt' : 'death', ms < 260 ? 1 : 2); else a.g0 = cb.g; L.low = ms > 300; once(800, () => { dsSays(h.x, h.y - 58, 'I KNOW.', DS_HIS, 900); cbLog('  "...I know."'); }); if (over) { next('end_book'); e.away = true; K.book = { at: DS_BESIDE_HIM, born: cb.g, gone: 0 }; } break;
    case 'end_book': e.away = true; dsHe('death', 2); once(1750, () => { dsSays(DS_BESIDE_HIM[0], DS_BESIDE_HIM[1] - 92, 'DO YOU WANT TO SAVE THEM?', DS_INK, 1500); cbLog('In the black, a book floats open. DO YOU WANT TO SAVE THEM?'); }); if (over) { next('end_yes'); e.away = true; dsSays(h.x, h.y - 58, 'YES.', DS_HIS, 700); cbLog('  "Yes."'); } break;           // in the black, a soft glow
    case 'end_yes':                                    // his hand touches the page
      e.away = true; if (ms < 420) dsHe('death', 2); else dsHe('cast', Math.min(4, 1 + Math.floor((ms - 420) / 90))); once(760, () => { K.greys = cb.g; L.low = false; L.grey = true; K.shines = 0; shakes(3, 700); for (let i = 0; i < 11; i++) new DsMan(120 + (i - 5) * 34, 84 + (i - 5) * (i - 5) * 1.6, i, 6, i * 24); });
      if (K.book) K.book.gone = bdHeld((ms - 900) / 600, 0, 1); if (over) { K.book = null; next('end_stands'); e.away = true; } break;
    case 'end_stands': e.away = true; dsHe('idle', 0); if (over) { next('end_swings'); e.away = true; } break;
    case 'end_swings':                                 // one swing
      e.away = true; dsHe('attack', Math.min(7, Math.floor(ms / 80))); once(200, () => { shakes(7, 420); dsSwing(120, DS_KNEES[1] - 4); }); if (a.did) for (const m of dsFolk()) if (CB.L + (ms - 200) / 330 * CB.W > m.x) m.goes(); if (over) { K.dawns = cb.g; next('end_dawns'); e.away = true; } break;
    case 'end_dawns': e.away = true; dsHe('idle', 0, 90); if (over) { next('end_page'); e.away = true; dsLeaf(DS_KNEES[0] - 22, DS_KNEES[1] + 12); } break;
    case 'end_page': e.away = true; dsHe('idle', Math.floor(ms / 140) % 10, 90); once(500, () => dsSays(h.x, h.y - 62, 'FORGIVE ME.', DS_HIS, 700)); if (over) { next('end_words'); e.away = true; dsSays(h.x, h.y - 62, 'I HAD NO OTHER WAY.', DS_HIS, 900); } break;
    case 'end_words': e.away = true; dsHe('idle', Math.floor(ms / 140) % 10, 90); if (over && !a.did) { a.did = true; h.held = null; h.seq = null; K.lio = null; cbKill(e, {}); } break;
  }
}
function dsBook(ctx, B) {                              // it comes out of the black, opens, and writes; and goes, pixel by pixel, in an even order
  const P = PAGE_DATA.cast.people.find(p => p.name === 'The Book'), S = P.anims.shake, I = P.anims.idle, f = Math.floor((cb.g - B.born) / S[2]), [a, col] = f < S[1] ? [S, f] : [I, Math.floor((cb.g - B.born - S[1] * S[2]) / I[2]) % I[1]], [w, h] = P.frame, p = glPad('ds-book', w, h); groundShadow(ctx, ...B.at, 14, 4); blit(p, P.sheet, col * w, a[0] * h, w, h, 0, 0);
  if (B.gone > 0) { p.globalCompositeOperation = 'destination-out'; p.fillStyle = '#000000'; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (DS_GRAIN[(y & 3) * 4 + (x & 3)] + 0.5 < B.gone) p.fillRect(x, y, 1, 1); } ctx.drawImage(p.canvas, 0, 0, w, h, B.at[0] - P.anchor[0], B.at[1] - P.anchor[1], w, h);
}
function dsSwing(x, y) { const g0 = cb.g; bdAdd({ square: 'swing', over: true, until: g0 + 375, draw: ctx => { ctx.save(); ctx.translate(0, y + 14); ctx.scale(1, -1); blit(ctx, DS_PIC.slash, 0, (1 + Math.min(4, Math.floor((cb.g - g0) / 75))) * 168, 400, 168, x - 200, 0); ctx.restore(); } }); }          // a half-moon over the whole square, away from us
function dsLeaf(x, y) { const g0 = cb.g; bdAdd({ square: 'leaf', x, y, sortY: () => cb.g - g0 < 1500 ? 999 : y - 40, draw: ctx => { const ms = cb.g - g0, k = Math.min(1, ms / 1500); blit(ctx, DS_PIC.page, (k >= 1 ? 4 : Math.floor(ms / 130) % 4) * 14, 0, 14, 12, x - 7 + Math.round(10 * Math.sin(k * 9) * (1 - k)), y - 8 - Math.round(70 * (1 - k))); } }); }          // a torn page comes down, and lies there

// ---- the demo's Lio: out of what is red or black; and either he sends the lantern through her, or he goes round to her face
function dsBot(h) {
  const K = cb.square, e = K && dsIt(); if (!K?.on || !e || e.dead) return false; const still = () => { cb.move = [0, 0]; return true; }; if (e.scripted) return still(); const st = dsAct(e)?.st ?? 'rest', melee = cbMelee(), L = K.lamp, hunted = dsHunts(e);
  if (st !== K.sees) { K.sees = st; if (['rest', 'stirs', 'calling', 'alone', 'dazed'].includes(st)) { const r = Math.random(); K.plan = r < 0.55 ? 'lamp' : r < 0.96 ? 'face' : 'back'; } }
  const M = K.mark?.landed === null ? K.mark : null, bad = (x, y) => [[0, 0], [5, 0], [-5, 0], [0, 3], [0, -3]].some(([dx, dy]) => { const q = dsLook(x + dx, y + dy); return q === DS_WAKES || q === DS_AWAKE || q === DS_NIGHT && !hunted || !!M && M.holds(Math.round(x + dx), Math.round(y + dy)); }), shut = (x, y) => blocked(x, y, 5);
  const to = (x, y) => {                               // straight there, or round what is bad
    if (Math.hypot(x - h.x, y - h.y) < 3) return still(); const [ux, uy] = bdUnit(x - h.x, y - h.y); if (!bad(h.x + ux * 12, h.y + uy * 12)) { cb.move = [ux, uy]; return true; }
    let best = [0, 0], most = -0.3; for (let i = 0; i < 16; i++) { const [vx, vy] = uv(i * 22.5), q = vx * ux + vy * uy; if (q > most && !bad(h.x + vx * 12, h.y + vy * 12) && !shut(h.x + vx * 12, h.y + vy * 12)) { most = q; best = [vx, vy]; } } cb.move = best; return true;
  };
  if (hunted && st !== 'sinks' && K.mark && K.mark.landed === null && !M?.aims || bad(h.x, h.y)) {        // the nearest place where nothing is
    let best = null, least = 1e9; for (let i = 0; i < 24; i++) for (const r of [10, 18, 28, 40, 54, 70, 90]) { const [ux, uy] = uv(i * 15), x = h.x + ux * r, y = h.y + uy * r; if (r < least && !shut(x, y) && !bad(x, y)) { least = r; best = [x, y]; } }
    if (best) { cb.move = bdUnit(best[0] - h.x, best[1] - h.y); if (least > 10 && cb.steps > 0 && cb.g - cb.lastStep > 400 && (dsLook(h.x, h.y) === DS_AWAKE || M && M.fill > 0.8)) cbStep(); return true; }
  }
  if (!dsHere(e) || st === 'flies' || st === 'sinks') return ssFar(h.x, h.y, L.x, L.y) > 70 && !hunted ? to(L.x, L.y) : still(); if (L.fast > 0.03) return still(); const [ox, oy] = ssToward(vgWay(e.x - L.x, e.y - L.y)), open = ['empty', 'breathes', 'opens', 'closes'].includes(st);
  if (K.plan === 'lamp' && !L.shut && cb.g >= K.unburnt && !open && !DS_ALL_ROUND.includes(st)) {
    const r = melee ? 21 : 46, x = L.x - ox * r, y = L.y - oy * r, d = Math.hypot(x - h.x, y - h.y); if (d > 6 && !(melee ? ssFar(h.x, h.y, L.x, L.y) < 26 && L.aims() : L.aims() && ssFar(h.x, h.y, L.x, L.y) < 80)) return to(x, y); h.aim = angTo(h, L); h.face = dirOf8(h.aim); if (cb.g >= cb.botNext) { cb.botNext = cb.g + 260; cbTap(); } return still();
  }
  if (DS_ALL_ROUND.includes(st) || K.plan === 'back') return false; const [fx, fy] = ssToward(e.view * 45), r = melee ? 28 : 58; if (dsBefore(e, h.x, h.y) && dist(h, e) < (melee ? 24 : 90)) return false; return to(e.x + fx * r, e.y + fy * r);
}
