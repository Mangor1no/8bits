// Keeper of the Light preview page: the Maps tab's huge regions (art/src/maps, build.py maps), seen through a camera of 640 x 360,
// the size of the game's screen: the ground in pieces, water, puddles and falls, three times of the day, five weathers, the small map.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

let VW = 640, VH = 360;                                                // px: the view (narrower on an upright phone: setView)
const PAN = 420;                                                       // px a second: how fast the arrow keys carry it
const REGION_CLICK = "Drag the map. Click the small one, or a road's end to go on.";            // (one line on a phone)
const WEATHER_NAME = { clear: 'Clear', rain: 'Rain', snow: 'Snow', fog: 'Fog', storm: 'Storm' };
const cam = { x: 0, y: 0, last: 0, keys: new Set(), drag: null, moved: 0 };
const isRegion = id => !!(MAPS && MAPS.regions && MAPS.regions[id]);
const mapData = id => MAPS && (isRegion(id) ? MAPS.regions[id] : MAPS.data[id]);
function layerCv(w = VW, h = VH) { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d', { willReadFrequently: false }); g.imageSmoothingEnabled = false; return { c, g }; }
const RV = { depth: {}, at: '' };
function setView(w, h) {
  if (RV.px && w === VW && h === VH) return;
  const x = cam.x + VW / 2, y = cam.y + VH / 2;
  VW = w; VH = h;
  Object.assign(RV, { a: layerCv(), light: layerCv(), water: layerCv(), at: '' }); RV.px = RV.water.g.createImageData(VW, VH);
  const c = $('mapCanvas'); c.width = VW; c.height = VH;
  if (mapView.id) lookAt(x, y);
}

function lookAt(x, y) {                                                // the middle of the view, never past the map's edge
  const [w, h] = mapData(mapView.id).size;
  cam.x = Math.max(0, Math.min(w - VW, x - VW / 2)); cam.y = Math.max(0, Math.min(h - VH, y - VH / 2));
}
const camAt = () => [Math.round(cam.x), Math.round(cam.y)];

function setupCamera() {
  const c = $('mapCanvas'), m = $('mapSmall'), k = () => c.width / c.getBoundingClientRect().width;
  c.onpointerdown = ev => { if (ev.button) return; cam.drag = [ev.clientX, ev.clientY, cam.x, cam.y]; cam.moved = 0; c.setPointerCapture(ev.pointerId); };
  c.addEventListener('pointermove', ev => {
    const b = c.getBoundingClientRect(); cam.mouse = [(ev.clientX - b.left) * k(), (ev.clientY - b.top) * k()];        // (the grass parts there: grass.js)
    if (!cam.drag) return;
    const [x, y, cx, cy] = cam.drag, dx = (ev.clientX - x) * k(), dy = (ev.clientY - y) * k();
    cam.moved = Math.max(cam.moved, Math.abs(ev.clientX - x) + Math.abs(ev.clientY - y));
    if (cam.moved > 4) lookAt(cx - dx + VW / 2, cy - dy + VH / 2);
  });
  c.onpointerup = c.onpointercancel = () => { cam.drag = null; };
  c.addEventListener('pointerleave', () => { cam.mouse = null; });
  const KEY = { ArrowLeft: 'l', ArrowRight: 'r', ArrowUp: 'u', ArrowDown: 'd', a: 'l', d: 'r', w: 'u', s: 'd' };
  c.onkeydown = ev => { const q = KEY[ev.key]; if (!q || ev.metaKey || ev.ctrlKey || ev.altKey) return; cam.keys.add(q); ev.preventDefault(); };
  c.onkeyup = ev => { cam.keys.delete(KEY[ev.key]); };
  c.onblur = () => cam.keys.clear();
  const jump = ev => { const r = m.getBoundingClientRect(), [w, h] = mapData(mapView.id).size; lookAt((ev.clientX - r.left) / r.width * w, (ev.clientY - r.top) / r.height * h); };
  m.onpointerdown = ev => { m.setPointerCapture(ev.pointerId); jump(ev); };
  m.onpointermove = ev => { if (ev.buttons) jump(ev); };
}
function moveCamera(t) {
  const dt = Math.min(50, t - cam.last) / 1000; cam.last = t;
  if (!cam.keys.size) return;
  const q = cam.keys, dx = q.has('r') - q.has('l'), dy = q.has('d') - q.has('u'), f = PAN * dt / (dx && dy ? Math.SQRT2 : 1);
  lookAt(cam.x + dx * f + VW / 2, cam.y + dy * f + VH / 2);
}
// the small map: all of it, and where the view is
function smallMap(d, im) {
  const c = $('mapSmall'), g = c.getContext('2d'), s = c.width / d.size[0], [x, y] = camAt();
  g.imageSmoothingEnabled = false; g.fillStyle = '#1c1722'; g.fillRect(0, 0, c.width, c.height);
  if (ready(im)) g.drawImage(im, 0, 0, c.width, Math.round(d.size[1] * s));
  const dot = (p, col, r) => { g.fillStyle = '#1c1722'; g.fillRect(Math.round(p[0] * s) - r - 1, Math.round(p[1] * s) - r - 1, r * 2 + 3, r * 2 + 3); g.fillStyle = col; g.fillRect(Math.round(p[0] * s) - r, Math.round(p[1] * s) - r, r * 2 + 1, r * 2 + 1); };
  for (const q of d.grounds || []) dot(q.at, '#b08af0', 1);
  for (const q of d.lairs || []) dot(q.at, '#f06a6a', 2);
  for (const q of d.posts || []) dot(q, '#ffd46a', 1);
  g.strokeStyle = '#1c1722'; g.strokeRect(Math.round(x * s) - 0.5, Math.round(y * s) - 0.5, Math.round(VW * s) + 1, Math.round(VH * s) + 1);
  g.strokeStyle = '#fff'; g.strokeRect(Math.round(x * s) + 0.5, Math.round(y * s) + 0.5, Math.round(VW * s) - 1, Math.round(VH * s) - 1);
}

// ---------------------------------------------------------------- what lives there
// the shadows of a camp: guards at its ways in, some round the fire, one asleep, one on patrol; the others go a few steps to and fro
function buildRegion(d) {
  const live = [];
  for (const q of d.grounds || []) for (let i = 0; i < q.many; i++) {
    const kind = q.kinds[i % q.kinds.length], S = SHADOWS[kind], [x, y] = q.spots[i];
    if (!S) continue;
    live.push({ kind: 'foe', S, id: kind, x, y, role: (q.doing || [])[i] || { do: 'roam' }, way: Math.atan2(q.at[1] - y, q.at[0] - x) + (hash01(i + x) - 0.5) * 1.6, far: 16 + hash01(i + y) * 14, phase: hash01(q.at[1] * 3 + i) * 7000,
      name: S.name ? `${S.name}, level ${q.level}` : titled(kind), level: q.level, go: FOES.some(f => f.id === kind) ? mapGo('foes', () => selectFoe(kind)) : mapGo('chars', () => selectChar('shadow-' + kind)) });
  }
  for (const p of (d.people || []).map(mapPerson)) live.push({ kind: 'person', p, x: p.pos[0], y: p.pos[1], round: p.way && roundOf(p), phase: hash01(p.pos[0]) * 2000, name: p.name, when: p.when, dry: p.dry, go: mapGo('chars', () => selectChar('npc-' + slug(p.name))) });
  for (const c of d.chests || []) live.push({ kind: 'chest', x: c.pos[0], y: c.pos[1], name: 'A chest' });
  for (const c of d.posts || []) live.push({ kind: 'post', x: c[0], y: c[1], name: 'Lantern post: travel from here' });
  for (const q of d.falls || []) live.push({ kind: 'fall', q, x: q.pos[0] + q.size[0] / 2, y: q.pos[1] + q.size[1] / 2, foot: q.base });
  if (MAPS.life) {
    for (const q of d.beasts || []) live.push({ kind: 'beast', q, x: q.at[0], y: q.at[1], phase: hash01(q.at[0] * 7 + q.at[1]) * 9000, when: q.when, dry: q.dry });
    for (const q of d.moving || []) live.push({ kind: 'moving', q, x: q.at[0], y: q.at[1], foot: q.base, when: q.when, dry: q.dry });
  }
  mapView.things = live;
}
// somebody's round: each corner of his way with the time at which he is there; back at the first one it begins again
function roundOf(p) {
  const at = []; let ms = 0;
  p.way.forEach(([x, y, stay, dir], i) => {
    at.push({ x, y, from: ms, to: ms + stay, dir }); ms += stay;
    const n = p.way[(i + 1) % p.way.length]; ms += Math.hypot(n[0] - x, n[1] - y) / p.speed * 1000;
  });
  return { at, all: ms };
}
const way4 = (dx, dy) => Math.abs(dx) > Math.abs(dy) ? (dx < 0 ? 'left' : 'right') : dy < 0 ? 'up' : 'down';
function onRound(o, t) {
  const { at, all } = o.round, q = (t + o.phase * 40) % all; let i = at.length - 1;
  while (i > 0 && at[i].from > q) i--;
  const a = at[i], b = at[(i + 1) % at.length];
  if (q <= a.to) return { x: a.x, y: a.y, anim: 'idle', dir: a.dir || 'down' };
  const f = (q - a.to) / ((i + 1 < at.length ? b.from : all) - a.to);
  return { x: a.x + (b.x - a.x) * f, y: a.y + (b.y - a.y) * f, anim: 'walk', dir: way4(b.x - a.x, b.y - a.y) };
}
// the animals: from one spot to the next and a look round there; butterflies never sit down; now and then the doves fly up, all of a flock at once
const PACE = { hen: 17, rooster: 17, chick: 15, sheep: 10, duck: 9, dove: 11 };
function strays(o, t) {
  const { kind, r, at: [hx, hy] } = o.q, T = t + o.phase;
  if (kind.startsWith('butterfly')) return { k: kind, x: hx + Math.sin(T / 1700) * r + Math.sin(T / 410) * 7, y: hy + Math.cos(T / 2300) * r * 0.6, up: 13 + Math.sin(T / 300) * 5, left: Math.cos(T / 1700) < 0 };
  if (!r) return { k: kind, x: hx, y: hy, up: 0 };
  if (kind === 'crow') { const a = T / 2100; return { k: 'crow-fly', x: hx + Math.cos(a) * r, y: hy + Math.sin(a) * r * 0.45, up: 66 + Math.sin(T / 1100) * 9, left: Math.sin(a) > 0 }; }      // round and round over a camp
  if (kind === 'dove') {
    const f = ((t + hash01(Math.round(hx / 90)) * 26000) % 26000) - 22000 - hash01(hx) * 260;
    if (f > 0 && f < 3600) { const u = f / 3600, h = Math.sin(u * Math.PI); return { k: 'dove-fly', x: hx + Math.sin(u * Math.PI * 2) * 90, y: hy, up: h * 74, left: u > 0.25 && u < 0.75 }; }
  }
  const P = 5200 + hash01(hx) * 2600, n = Math.floor(T / P), spot = i => { const a = hash01(i * 3 + hx) * 6.283, d = Math.sqrt(hash01(i * 5 + hy)) * r; return [hx + Math.cos(a) * d, hy + Math.sin(a) * d * (kind === 'duck' ? 1 : 0.5)]; };
  const [ax, ay] = spot(n - 1), [bx, by] = spot(n), need = Math.hypot(bx - ax, by - ay) / PACE[kind] * 1000, f = Math.min(1, (T % P) / Math.max(1, need));
  return { k: f < 1 && MAPS.life[kind + '-walk'] ? kind + '-walk' : kind, x: ax + (bx - ax) * f, y: ay + (by - ay) * f, up: 0, left: bx < ax };
}
function drawPiece(g, k, x, y, t, left, cut) {                              // a picture of life.png, its foot at x, y
  const L = MAPS.life[k], im = img('overworld/life.png'); if (!ready(im)) return;
  const [w, h] = L.size, sx = L.at[0] + Math.floor(t / L.ms) % L.frames * w; x = Math.round(x); y = Math.round(y);
  if (!left) { const [a, n] = cut || [0, w]; g.drawImage(im, sx + a, L.at[1], n, h, x - L.foot[0] + a, y - L.foot[1], n, h); return; }        // (`cut`: one strip of it, kit.upright)
  g.save(); g.translate(x, 0); g.scale(-1, 1); g.drawImage(im, sx, L.at[1], w, h, -L.foot[0], y - L.foot[1], w, h); g.restore();
}
// no two animals keep time: each is a little quicker or slower than the next, and now and then it only stands there and looks (Life.Beast)
const STANDS = { hen: 0.46, rooster: 0.58, chick: 0.38, dove: 0.5, sheep: 0.44 };
function ownTime(k, t, phase) {
  if (!(k in STANDS)) return t;
  const L = MAPS.life[k], n = t * (0.8 + hash01(phase) * 0.44), turn = L.ms * L.frames;
  return hash01(Math.floor(n / turn) * 3.1 + phase) < STANDS[k] ? 0 : n;
}
// who goes through shallow water (the map's `wade`: a bit for each 8 x 8 px) has rings round his feet
const WADE = {};
function wades(d, x, y) {
  if (!d.wade) return false;
  const W = WADE[d.id];
  if (!W) {
    WADE[d.id] = {}; if (typeof DecompressionStream === 'undefined') return false;
    new Response(new Blob([Uint8Array.from(atob(d.wade.data), c => c.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer().then(b => { WADE[d.id] = { v: new Uint8Array(b) }; });
    return false;
  }
  const c = Math.floor(x / 8), r = Math.floor(y / 8), i = r * d.wade.cols + c;
  return !!W.v && c >= 0 && c < d.wade.cols && r >= 0 && r < d.wade.rows && !!(W.v[i >> 3] >> (7 - (i & 7)) & 1);
}
const wordRoom = () => $('mapTags').checked ? TAG.room : 1;              // (over the name, if it is there)
// Names and levels over the heads, those in the middle of the picture first: where two would lie over each other one sees only that of the nearer one (the game: ui/tags.gd)
function tagsOver(g, live, cx, cy) {
  const all = [], taken = [];
  for (const o of live) if (o.box && (o.kind === 'foe' || o.kind === 'person')) {
    const foe = o.kind === 'foe', name = foe ? o.S.name : o.name, tall = (foe ? o.S.tall : o.p.tall) ?? 24;
    if (name) all.push([Math.hypot(o.now.x - cx, o.now.y - cy) - (o.tagged ? 20 : 0), o, foe ? o.level : 0, name, o.now.x, o.now.y - (o.now.up || 0) - tall]);
  }
  all.sort((p, q) => p[0] - q[0]);
  for (const [, o, level, name, x, y] of all) {
    const b = tagBox(level, name, x, y); o.tagged = false;
    if (!b || taken.some(q => b[0] < q[0] + q[2] && q[0] < b[0] + b[2] && b[1] < q[1] + q[3] && q[1] < b[1] + b[3])) continue;
    o.tagged = true; taken.push(b); tagDraw(g, level, name, b);
  }
}
// what somebody has in mind, over the head for two seconds and a half; those in company oftener
const MIND = ['note', 'heart', 'dots', 'laugh', 'bread', 'sun'];
function mind(g, o, t) {
  const q = o.now, every = o.p.chats ? 7000 : 19000, T = t + o.phase * 9, n = Math.floor(T / every);
  if (!MAPS.life || q.anim === 'walk' || T % every > 2500 || !o.p.says) return;
  RV.words.push(['says-' + MIND[Math.floor(hash01(n * 7 + o.x) * MIND.length)], q.x + 6, q.y - (o.p.tall ?? 31) - wordRoom() - (T % every < 120 ? -2 : 0)]);          // (over everything, at the end: regionFrame)
}
const STROLL = [2600, 1300];                                          // ms: stands, walks
const LOOK = [0, 0, -45, 0, 0, 45];                                    // a guard looks about him
const FLIES = S => !S.anims.idle;
const LOOKS8 = ['right', 'down-right', 'down', 'down-left', 'left', 'up-left', 'up', 'up-right'];
function strolls(o, t) {
  const R = o.role, T = t + o.phase;
  if (R.up) return { x: o.x + (R.off || 0), y: o.y, up: R.up, anim: R.do === 'sleep' ? 'nap' : 'sit', dir: dir8(R.face) };                       // a crow in a nest, on a branch, on a sack
  if (R.do === 'guard') return { x: o.x, y: o.y, anim: 'idle', dir: dir8(R.face + LOOK[Math.floor(T / 1700) % 6]) };
  if (R.do === 'fire' || R.do === 'sleep') return { x: o.x, y: o.y, anim: 'idle', dir: dir8(R.face) };
  if (R.do === 'walk') {                                               // to and fro, with a halt at both ends
    const dx = R.to[0] - o.x, dy = R.to[1] - o.y, go = Math.hypot(dx, dy) / 24 * 1000, q = T % (2 * go + 3600), back = q > go + 1800, u = q - (back ? go + 1800 : 0), f = Math.min(1, u / go), k = back ? 1 - f : f;
    return { x: o.x + dx * k, y: o.y + dy * k, anim: u < go ? (o.S.anims.walk ? 'walk' : o.S.anims.run ? 'run' : 'idle') : 'idle', dir: dir8(Math.atan2(back ? -dy : dy, back ? -dx : dx) * 180 / Math.PI) };
  }
  const [stand, walk] = STROLL, all = (stand + walk) * 2, q = (t + o.phase) % all, back = q >= all / 2, w = q % (all / 2) - stand, f = w < 0 ? 0 : w / walk, k = back ? 1 - f : f;
  const step = o.S.anims.walk ? 'walk' : o.S.anims.run ? 'run' : 'idle', turn = back ? o.way + Math.PI : o.way;
  return { x: o.x + Math.cos(o.way) * o.far * k, y: o.y + Math.sin(o.way) * o.far * k * 0.6, anim: w < 0 ? 'idle' : step, dir: dir8((w < 0 && !back ? turn + Math.PI : turn) * 180 / Math.PI) };
}
function boxOf(o) { return o.kind === 'chest' ? [o.x - 12, o.y - 22, 24, 22] : o.kind === 'post' ? [o.x - 10, o.y - 35, 20, 35] : o.kind === 'person' ? [o.now.x - 9, o.now.y - 30, 18, 32] : [o.now.x - 12, o.now.y - (o.now.up || 0) - 24, 24, 26]; }
function drawLive(g, o, t) {
  const R = MAPS.react || {};
  if (o.kind === 'post') drawPost(g, R.post, o.x, o.y, t);
  else if (o.kind === 'chest') { groundShadow(g, o.x, o.y - 2, 11, 3); blit(g, R.chest.sheet, 0, 0, R.chest.cell, R.chest.cell, o.x - 16, o.y - 22); }
  else if (o.kind === 'person') {
    const p = o.p, q = o.now, talks = p.chats && q.anim === 'idle' && Math.floor((t + o.phase) / 3500) % 2 === 0;
    groundShadow(g, q.x, q.y); drawChar(g, { fw: p.frame[0], fh: p.frame[1], ax: p.anchor[0], ay: p.anchor[1], dirs: p.dirs, anims: p.anims, sheet: p.sheet }, talks && p.anims.talk ? 'talk' : q.anim, q.dir, t + o.phase, q.x, q.y);
    mind(g, o, t);
  } else if (o.kind === 'fall') {                                       // where the river comes down a cliff: a loop of pictures
    const q = o.q, im = img(q.sheet), i = Math.floor(t / q.ms) % q.frames, [w, h] = q.size;
    if (ready(im)) g.drawImage(im, i % q.cols * w, Math.floor(i / q.cols) * h, w, h, q.pos[0], q.pos[1], w, h);
  } else if (o.kind === 'moving') drawPiece(g, o.q.kind, o.x, o.y, t + o.q.phase, false, o.q.cut);
  else if (o.kind === 'beast') {
    const q = o.now, small = !o.q.kind.startsWith('sheep');
    if (o.q.kind !== 'duck') groundShadow(g, q.x, q.y, q.up ? 2.5 : small ? 4.5 : 9, q.up ? 1 : small ? 1.5 : 2.5);
    drawPiece(g, q.k, q.x, q.y - q.up, ownTime(q.k, t + o.phase, o.phase), q.left);
  } else {
    const S = o.S, up = o.now.up || 0, sits = up && !o.now.over;
    if (!sits) groundShadow(g, o.now.x, o.now.y, ...(S.fight?.shade ? mbShade(S.fight.shade, LOOKS8.indexOf(o.now.dir) * 45) : []));
    drawChar(g, { fw: S.cell, fh: S.cell, ax: S.anchor[0], ay: S.anchor[1], dirs: S.dirs, anims: S.anims, sheet: S.sheet }, o.now.anim, o.now.dir, o.role.do === 'sleep' && !up ? 0 : t + o.phase, o.now.x, o.now.y - up);
    const T = t + o.phase, says = o.role.do === 'sleep' ? T % 4200 < 2600 && 'zzz' : o.role.do === 'fire' && Math.floor(T / 2600) % 5 === 0 && ['dots', 'laugh'][Math.floor(T / 13000) % 2];
    if (says && MAPS.life['says-' + says]) RV.words.push(['says-' + says, o.now.x + 6, o.now.y - (sits ? up : 0) - (S.tall ?? 20) - wordRoom() - 1]);
  }
}

// ---------------------------------------------------------------- the layers
// every piece of a layer that lies in the view: fn(picture, where its corner is in the view, its key). False when one is still on its way
function pieces(d, layer, fn) {
  const [x, y] = camAt(), [pw, ph] = d.piece, have = d.layers[layer]; let all = true;
  for (let j = Math.floor(y / ph); j * ph < y + VH; j++) for (let i = Math.floor(x / pw); i * pw < x + VW; i++) {
    const key = i + '-' + j;
    if (!have.includes(key)) continue;
    const im = img(`overworld/${d.id}/${layer}-${key}.png`);
    if (ready(im)) fn(im, i * pw - x, j * ph - y, key); else all = false;
  }
  // the ones just outside are asked for in time
  for (const [px, py] of [[x - 320, y + 180], [x + VW + 320, y + 180], [x + VW / 2, y - 260], [x + VW / 2, y + VH + 260]]) {
    const key = Math.floor(px / pw) + '-' + Math.floor(py / ph);
    if (have.includes(key)) img(`overworld/${d.id}/${layer}-${key}.png`);
  }
  return all;
}
// a layer's shape, in one colour, laid over the view
const FOOT_SHADE = '#8c86ae';                                          // the shade right at the foot of things; further out, and more so under thin things, the pictures let light through
function stencil(g, draw, col, mode, alpha) {
  const { c, g: s } = RV.a;
  s.globalCompositeOperation = 'source-over'; s.clearRect(0, 0, VW, VH); draw(s);
  s.globalCompositeOperation = 'source-in'; s.fillStyle = col; s.fillRect(0, 0, VW, VH);
  g.save(); g.globalCompositeOperation = mode; g.globalAlpha = alpha; g.drawImage(c, 0, 0); g.restore();
}
function tiles(g, path, ox, oy) {                                      // a picture without a seam, over all of the view
  const im = img(path); if (!ready(im)) return;
  const w = im.naturalWidth, h = im.naturalHeight, x0 = -(((Math.round(ox) % w) + w) % w), y0 = -(((Math.round(oy) % h) + h) % h);
  for (let y = y0; y < VH; y += h) for (let x = x0; x < VW; x += w) g.drawImage(im, x, y);
}
// the water, ten times a second, in six layers: depth, the light of the sky, what it mirrors, the near shore, the far bank, drops. A pixel is the number of a tone, never a mixture.
// The pieces are a plan (art/src/maps/kit.py, water_map): red says how far the land is (up to 15 px) and, times 16, which way it runs; green, times ten, what one sees there;
// blue how far the bank's shade is. The game does the same in shaders/regionwater.gdshader
const WT_WAYS = [[1, 0], [1, 0], [0.7, 0.7], [0, 1], [-0.7, 0.7], [-1, 0], [-0.7, -0.7], [0, -1], [0.7, -0.7]], WT_MIRROR = [0, 0, 1, 8, 9], WT_RING = [[1, 0], [2, 1], [4, 2], [6, 3], [8, 4]];
const wtHash = n => { const m = ((n % 6151) + 6151) % 6151, v = Math.abs(Math.sin(m * 12.9898) * 4375.85453); return v - Math.floor(v); };
// the sea, `far` px from any land (game/shaders/regionwater.gdshader, waves): pale over the sand, deeper in steps, a slow swell far out; and two waves on their way in, whole at the beach, in pieces further out
function seaTone(wx, wy, far, T) {
  const open = far + Math.floor(2.2 * Math.sin(wx * 0.047 + 1.3 * Math.sin(wy * 0.021)) + 1.6 * Math.sin(wy * 0.061 + wx * 0.013) + 0.5);
  const lie = open + Math.min(1, far / 70) * (15 * Math.sin(wx * 0.0131 + 1.7 * Math.sin(wy * 0.0087)) + 10 * Math.sin(wy * 0.0173 - wx * 0.0061 + 1.1));       // (the ground under the deep water has hills of its own)
  let k = lie < 18 ? 5 : lie < 50 ? 4 : lie < 104 ? 14 : lie < 190 ? 3 : 2;
  if (open > 50) {                                                       // small crests far out, a few at a time, that come in as slowly as the swell does
    const v = wy - T * 4 + Math.floor(5 * Math.sin(wx * 0.033 + T * 0.25) + 3 * Math.sin(wx * 0.081 - T * 0.2)), row = Math.floor(v / 23), c = Math.floor((wx + row * 37) / 46), q = wtHash(c * 31 + row * 57);
    if (q < 0.42) {
      const x = wx + row * 37 - c * 46 - 4 - Math.floor(q * 12), n = 12 + Math.floor(q * 97 - 14 * Math.floor(q * 97 / 14));
      if (x >= 0 && x < n) {
        const e = Math.floor(v - row * 23 - Math.floor(1.6 * Math.sin(Math.PI * x / n) + 0.5));
        if (e === 9) k = k === 2 ? 14 : 4; else if (e === 10 && x > 1 && x < n - 2) k = k === 2 ? 1 : 2;
      }
    }
  }
  if (open < 92) {
    const along = wx + wy * 0.6;
    for (let i = 0; i < 2; i++) {
      const t = T / 6.4 + i * 0.5, n = Math.floor(t), q = t - n, at = 78 * (1 - q) ** 1.2 - 1, e = open - at;
      if (e < -2 || e > 12 || Math.sin(along * 0.083 + n * 2.7 + i) + 0.6 * Math.sin(along * 0.19 - n * 1.3) < -1 + 1.25 * at / 78) continue;
      if (e >= 0 && e < 2) k = 6;
      else if (e >= 2 && e < 3 + 9 * q && wtHash((wx >> 1) * 7 + wy * 3) > 0.30 + 0.075 * (e - 2)) k = q > 0.55 ? 6 : 5;
      else if (e < 0 && e >= -2 && k !== 6) k = k === 5 ? 4 : k === 4 ? 14 : 3;
    }
  }
  return far < 2 ? 6 : k;
}
// a lagoon, ankle deep and as clear as air (the shader's `shoals`): pale sand where it ends, turquoise further in, and over all of it the net of light that the small waves throw on the ground
function shoalTone(wx, wy, far, deep, T) {
  if (far < 2) return 6;
  const open = far + Math.floor(1.7 * Math.sin(wx * 0.061 + T * 0.5) + 1.3 * Math.sin(wy * 0.073 - wx * 0.02 + T * 0.35) + 0.5);
  const k = deep === 4 ? 14 : open < 6 || deep === 3 ? 7 : deep === 2 ? 4 : deep === 1 ? 16 : 5; if (open <= 9) return k;
  const here = Math.sin(wx * 0.029 + 1.4 * Math.sin(wy * 0.037 + T * 0.22)) + Math.sin(wy * 0.051 - wx * 0.017 - T * 0.3);                // (it comes and goes, in places)
  if (here < -0.9 || Math.abs(Math.sin(wx * 0.123 + 1.7 * Math.sin(wy * 0.097 + T * 0.6)) + Math.sin(wy * 0.207 + 1.6 * Math.sin(wx * 0.066 - T * 0.45))) >= 0.05 + 0.055 * here) return k;
  return k === 14 ? 4 : k === 4 ? 16 : k === 16 ? 5 : 15;
}
function regionWater(g, d, t, rains) {
  const [cx, cy] = camAt(), step = Math.floor(t / 100), at = [d.id, cx, cy, step, rains].join();
  let flat = false, some = false;
  if (RV.at === at) { g.drawImage(RV.water.c, 0, 0); return; }
  const o = RV.px.data, cols = d.water_colours.map(hexRGB), T = step / 10, beat = T * Math.PI * 2 / 2.5, laps = (T % 2.5) < 1.25 ? 2 : 3;
  if (!RV.tone) Object.assign(RV, { tone: new Uint8Array(VW * VH), plan: new Uint8Array(VW * VH * 3) });
  const K = RV.tone, P = RV.plan; K.fill(255); P.fill(0);
  const whole = pieces(d, 'water', (im, px, py, key) => {
    const id = d.id + key; let s = RV.depth[id];
    if (!s) {
      const q = layerCv(im.naturalWidth, im.naturalHeight); q.g.drawImage(im, 0, 0);
      const src = pixels(q.g, q.c.width, q.c.height);
      if (!src) { flat = true; return; }
      s = RV.depth[id] = { w: q.c.width, h: q.c.height, v: new Uint8Array(src.length / 4 * 3) };        // which way and how far, what one sees, how far the shade; no water: all of them 0
      for (let i = 0, j = 0; i < src.length; i += 4, j += 3) if (src[i + 3] > 127) { s.v[j] = src[i]; s.v[j + 1] = Math.round(src[i + 1] / 10); s.v[j + 2] = src[i + 2]; }
    }
    some = true;
    const x0 = Math.max(0, px), x1 = Math.min(VW, px + s.w), y0 = Math.max(0, py), y1 = Math.min(VH, py + s.h);
    for (let y = y0; y < y1; y++) P.set(s.v.subarray(((y - py) * s.w + x0 - px) * 3, ((y - py) * s.w + x1 - px) * 3), (y * VW + x0) * 3);
  });
  if (flat) { stencil(g, s => pieces(d, 'water', (im, x, y) => s.drawImage(im, x, y)), d.water_colours[3], 'source-over', 1); return; }        // opened from the disk: no pixels to be had
  if (!some && whole) return;
  const swell = RV.swell || (RV.swell = [new Float32Array(VW), new Float32Array(VW), new Float32Array(VW)]);
  for (let x = 0; x < VW; x++) {
    const wx = x + cx;
    swell[0][x] = Math.round(1.6 * Math.sin(wx * 0.11 + T * 0.8)); swell[1][x] = Math.sin(wx * 0.35 - beat) + 0.5 * Math.sin(wx * 0.13 + 1 - beat) > 0.6 ? 2 : 1;
  }
  const put = (x, y, k, least) => { if (x < 0 || y < 0 || x >= VW || y >= VH) return; const i = y * VW + x, j = i * 3; if ((P[j] & 15) >= least && P[j + 1] < 6 && (rains || P[j] >> 4 < 11)) K[i] = k; };
  for (let y = 0; y < VH; y++) {
    const wy = y + cy, sway = Math.sin(wy * 0.75 - beat), rag = 26 * wtHash(wy), a = 1.7 * Math.sin(wy * 0.031) + T * 0.21, b = wy * 0.061 - T * 0.17;
    for (let x = 0, i = y * VW, j = i * 3; x < VW; x++, i++, j += 3) {
      const r = P[j]; if (!r) continue;
      const near = r & 15, flow = r >> 4, code = P[j + 1], far = P[j + 2];
      if (code > 20) {                                                   // it falls: strands, each at a pace of its own
        const n = wtHash((x + cx) >> 1), q = wrap(wy * (0.8 + n * 0.5) - T * (70 + n * 40) + n * 97, 46);
        K[i] = q < 7 ? 6 : q < 18 ? 5 : q < 32 ? 4 : 3; continue;
      }
      if (code > 5) { K[i] = code + 4; continue; }                       // a lily pad
      let k;
      if (flow > 0 && flow < 9) k = near < 3 || near > 7 ? 3 : 2;
      else if (flow === 11) k = seaTone(x + cx, wy, far, T);
      else if (flow === 12) k = shoalTone(x + cx, wy, far, code, T);
      else {
        const open = far + swell[0][x];
        k = near < 3 ? 3 : open < 14 ? (near > 7 ? 1 : 2) : open < 28 || flow === 9 ? 3 : flow === 10 ? 14 : 4;
        if (k === 4 && far > 44) { const u = x + cx + rag; if (Math.sin(u * 0.023 + a) + Math.sin(b + u * 0.011) < -0.2) k = 14; }
      }
      const sh = far < 3 ? 0 : Math.round((far < 30 ? 1 : 2) * sway), X = x + sh, c = X < 0 || X >= VW ? code : P[j + sh * 3 + 1];       // what it mirrors wavers by whole pixels
      if (c > 0 && c < 5 && flow !== 12) k = WT_MIRROR[c];
      if (flow < 11 && far > 0 && far <= swell[1][x]) k = 0;
      if (code === 5) {                                                  // the near shore: shallow over mud, where it laps
        const s = x + cx + wy;
        if (near < 3) k = 7;
        if (near === laps && Math.sin(s * 0.55 - beat) + 0.6 * Math.sin(s * 0.23 + 1.3 - beat) > 0.55) k = 5;
      }
      K[i] = k;
    }
  }
  // short strokes that drift, with the stream or hardly at all: `way` of the water they lie on
  for (let way = 0; way < 9; way++) {
    const v = WT_WAYS[way], much = way ? 0.40 : 0.17, sx = Math.floor(v[0] * (way ? 26 : 2.5) * T), sy = Math.floor((way ? v[1] : 0) * 26 * T);
    for (let gy = Math.floor((cy - sy) / 9); gy * 9 < cy - sy + VH; gy++) for (let gx = Math.floor((cx - sx) / 26) - 1; gx * 26 < cx - sx + VW; gx++) {
      const q = wtHash(gx * 57 + gy * 131), f = T * 0.35 + q * 13;
      if (q >= much || f - Math.floor(f) >= 0.75) continue;
      const y = gy * 9 + Math.floor((q * 389) % 7) + sy - cy, x = gx * 26 + Math.floor((q * 37) % 9) + sx - cx, n = 4 + Math.floor((q * 977) % 6);
      if (y < 0 || y >= VH) continue;
      for (let e = Math.max(0, x); e < Math.min(VW, x + n); e++) {
        const i = y * VW + e, j = i * 3, flow = P[j] >> 4, c = P[j + 1];
        if ((P[j] & 15) < 4 || c > 0 || flow === 12 || (flow === 11 && K[i] > 4 && K[i] < 7) || (flow > 0 && flow < 9 ? flow : 0) !== way || K[i] === 0) continue;
        K[i] = q < much * 0.22 ? 5 : K[i] > 4 ? 4 : K[i] + 1;
      }
    }
  }
  for (const [w, h, every, share] of rains ? [[26, 18, 1.1, 0.9], [34, 22, 1.3, 0.8]] : [[74, 46, 3.4, 0.34]])       // the rings of a drop
    for (let gy = Math.floor(cy / h); gy * h < cy + VH; gy++) for (let gx = Math.floor(cx / w); gx * w < cx + VW; gx++) {
      const q = wtHash(gx * 31 + gy * 177 + w), e = T / every + q * 7, n = Math.floor(e), f = Math.floor((e - n) * every * 5);
      if (f > 4 || wtHash(q * 733 + n * 3) > share) continue;
      const X = gx * w + Math.floor(9 + wtHash(n * 17 + q * 911) * (w - 18)) - cx, Y = gy * h + Math.floor(5 + wtHash(n * 29 + q * 577) * (h - 10)) - cy, [ra, rb] = WT_RING[f];
      for (let v = -rb; v <= rb; v++) for (let u = -ra; u <= ra; u++) {
        const out = (u / (ra + 0.5)) ** 2 + (v / (rb + 0.5)) ** 2, into = (u / Math.max(0.3, ra - 0.5)) ** 2 + (v / Math.max(0.3, rb - 0.5)) ** 2;
        if (out <= 1 && (f === 0 || into > 1)) put(X + u, Y + v, f < 2 ? 6 : 5, 3);
      }
    }
  for (let i = 0, n = 0; i < K.length; i++, n += 4) { const k = K[i]; if (k === 255) o[n + 3] = 0; else { const c = cols[k]; o[n] = c[0]; o[n + 1] = c[1]; o[n + 2] = c[2]; o[n + 3] = 255; } }
  RV.water.g.putImageData(RV.px, 0, 0); RV.at = whole ? at : '';
  g.drawImage(RV.water.c, 0, 0);
}
// a round light that fades out to nothing: `f` says how strong it is so far out (0 the middle, 1 the rim)
function pool(g, x, y, r, flat, col, strong, f) {
  const L = hexRGB(col), G = g.createRadialGradient(0, 0, 0, 0, 0, r);
  for (let i = 0; i <= 8; i++) G.addColorStop(i / 8, `rgba(${L},${(strong * f(i / 8)).toFixed(3)})`);
  g.save(); g.translate(x, y); g.scale(1, flat); g.fillStyle = G; g.fillRect(-r, -r, r * 2, r * 2); g.restore();
}
const lampsOf = d => [...d.lamps, ...(d.posts || []).map(q => [q[0] + 6, q[1] - 4, 92, '#ffd88c', 17, 0.86])];      // [x, y, reach, colour, how high the flame is, how strong]
// what burns high up has a glow of its own there (the game: shaders/hour.gdshader)
function glows(g, d) {
  const [cx, cy] = camAt();
  g.save(); g.globalCompositeOperation = 'lighter';
  for (const [x, y, , col, up] of lampsOf(d)) if (up && Math.abs(x - cx - VW / 2) < VW / 2 + 30 && Math.abs(y - up - cy - VH / 2) < VH / 2 + 30) pool(g, x - cx, y - up - cy, 30, 1, col, 0.62, q => (1 - q) ** 2);
  g.restore();
}
// the light of the hour and the weather in one: what the picture is multiplied by, with the pools of the lamps at night
function lightOf(d, time, sky) {
  const A = d.sky.times[time], B = d.sky.weathers[sky], base = A.mul.map((v, i) => v * B.mul[i] * 255), g = RV.light.g, [cx, cy] = camAt();
  g.globalCompositeOperation = 'source-over'; g.fillStyle = rgb(base.map(Math.round)); g.fillRect(0, 0, VW, VH);
  if (time === 'night' && $('mapDark').checked) for (const [x, y, r, col, , strong] of lampsOf(d)) {        // soft pools, as flat as the ground they lie on
    const X = x - cx, Y = y - cy; if (X < -r || X > VW + r || Y < -r || Y > VH + r) continue;
    pool(g, X, Y, r, 1 / 1.55, col, strong, q => (1 - q * q) ** 2);
  }
  return { add: A.add.map((v, i) => Math.min(255, v + B.add[i])), grey: B.grey };
}
// ---------------------------------------------------------------- the weather: it hangs over the land, not on the glass, so it stays behind when the view moves
const wrap = (v, n) => ((v % n) + n) % n;
function falls(g, sky, time, t) {
  const [cx, cy] = camAt(), T = t / 1000, dim = time === 'night';
  if (sky === 'rain' || sky === 'storm') {
    const storm = sky === 'storm', slant = storm ? 0.62 : 0.28;
    for (const [n, fall, long, col] of storm ? [[180, 420, 9, '#7f9cc8'], [130, 560, 15, '#a9c4ea']] : [[150, 320, 7, '#7f9cc8'], [90, 430, 13, '#a9c4ea']]) {
      g.fillStyle = dim ? (long > 9 ? '#7288b8' : '#526692') : col;
      for (let i = 0; i < n; i++) {
        const y = wrap(hash01(i + long) * 400 + T * fall - cy, 400) - 20, x = wrap(hash01(i * 3 + long) * 700 - T * fall * slant - cx, 700) - 20;
        for (let k = 0; k < long; k += 3) g.fillRect(Math.round(x + k * slant), Math.round(y - k), 1, 3);
      }
    }
    for (let i = 0; i < (storm ? 110 : 70); i++) {                       // where a drop lands: a dot, two that leap off, a ring
      const beat = T * 3.4 + hash01(i) * 9, k = Math.floor(beat), f = Math.floor((beat - k) * 4), x = Math.round(wrap(hash01(i + k * 13) * VW - cx, VW)), y = Math.round(wrap(hash01(i * 5 + k * 7) * VH - cy, VH));
      if (f === 3) continue;
      g.fillStyle = dim ? '#8ea4d0' : '#d4e4fa';
      if (f === 0) g.fillRect(x, y, 1, 1); else if (f === 1) { g.fillRect(x - 2, y - 2, 1, 1); g.fillRect(x + 2, y - 2, 1, 1); g.fillRect(x, y, 1, 1); } else { g.fillRect(x - 2, y, 1, 1); g.fillRect(x + 2, y, 1, 1); g.fillRect(x - 1, y + 1, 3, 1); }
    }
    if (storm) for (let i = 0; i < 26; i++) {                            // leaves torn off
      const x = wrap(hash01(i) * 700 - T * (190 + hash01(i + 4) * 90) - cx, 700) - 20, y = wrap(hash01(i + 9) * 400 + T * 46 + Math.sin(T * 4 + i) * 14 - cy, 400) - 20, f = Math.floor(T * 11 + i) % 4;
      g.fillStyle = ['#4f8a3c', '#7aae3e', '#c08a3c'][i % 3]; g.fillRect(Math.round(x), Math.round(y), f % 2 ? 2 : 3, f % 2 ? 2 : 1);
    }
  } else if (sky === 'snow') {
    for (const [n, fall, big, col] of [[170, 26, 1, '#c6d4f0'], [130, 40, 1, '#ffffff'], [60, 58, 2, '#ffffff']]) {
      g.fillStyle = dim && big === 1 ? '#aebce4' : col;
      for (let i = 0; i < n; i++) g.fillRect(Math.round(wrap(hash01(i + fall) * 700 - T * fall * 0.35 + Math.sin(T * 1.2 + i) * 7 - cx, 700) - 20), Math.round(wrap(hash01(i * 3 + fall) * 400 + T * fall - cy, 400) - 20), big, big);
    }
  } else if (sky === 'fog') {
    stencil(g, s => tiles(s, 'overworld/sky/fog.png', cx * 0.9 + T * 11, cy * 0.9), dim ? '#56609a' : '#c9d2ea', 'source-over', 0.8);
    stencil(g, s => tiles(s, 'overworld/sky/fog.png', cx * 1.15 - T * 7 + 200, cy * 1.15 + 130), dim ? '#6a74b0' : '#dfe6f6', 'source-over', 0.7);
  } else if (dim) {                                                      // a clear night: fireflies
    for (let i = 0; i < 46; i++) {
      const on = Math.sin(T * 2.4 + i * 1.7), x = Math.round(wrap(hash01(i) * 700 + Math.sin(T * 0.8 + i * 2) * 16 - cx, 700) - 20), y = Math.round(wrap(hash01(i + 50) * 400 + Math.cos(T * 0.6 + i) * 12 - cy, 400) - 20);
      if (on < -0.2) continue;
      if (on > 0.5) { g.fillStyle = 'rgba(214,240,120,0.30)'; g.fillRect(x - 1, y - 2, 3, 5); g.fillRect(x - 2, y - 1, 5, 3); }
      g.fillStyle = on > 0.2 ? '#fff2a4' : '#b8c860'; g.fillRect(x, y, 1, 1);
    }
  } else for (let i = 0, [dx, dy] = drift(MAPS.regions[mapView.id], t); i < 34; i++) {        // a clear day: seeds in the air, and the wind takes them to the nearest camp
    g.fillStyle = i % 3 ? '#fff6cc' : '#ffffff';
    g.fillRect(Math.round(wrap(hash01(i) * 700 + dx * (0.8 + hash01(i + 60) * 0.5) + Math.sin(T + i) * 10 - cx, 700) - 20), Math.round(wrap(hash01(i + 30) * 400 + dy * (0.8 + hash01(i + 60) * 0.5) + Math.sin(T * 0.7 + i * 2) * 8 - cy, 400) - 20), i % 3 ? 1 : 2, 1);
  }
}

// ---------------------------------------------------------------- the picture
const regionTime = () => $('mapTime').value, regionSky = (d, time) => !$('mapWeather').checked ? 'clear' : $('mapSky').value || d.sky.forecast[time];
function skyMenu(d) {                                                    // "as forecast" says what that is at this hour
  const was = $('mapSky').value;
  $('mapSky').innerHTML = `<option value="">Forecast: ${WEATHER_NAME[d.sky.forecast[regionTime()]].toLowerCase()}</option>` + Object.keys(d.sky.weathers).map(w => `<option value="${w}">${WEATHER_NAME[w]}</option>`).join('');
  $('mapSky').value = was;
}
function regionFrame(t) {
  const g = mapView.ctx, d = MAPS.regions[mapView.id], time = regionTime(), sky = regionSky(d, time), say = $('mapInfo');
  const snow = sky === 'snow' && ready(img(d.props_snow));                          // the snow lies as soon as its pictures have come; until then it falls on the land as it was (the stalls were gone for seconds)
  moveCamera(t);
  const [cx, cy] = camAt(), small = img(d.small);
  g.setTransform(1, 0, 0, 1, 0, 0); g.imageSmoothingEnabled = false;
  if (ready(small)) g.drawImage(small, cx / 16, cy / 16, VW / 16, VH / 16, 0, 0, VW, VH);                      // until the real one is there
  const draw = (im, x, y) => g.drawImage(im, x, y), look = () => {};
  if (!snow || !pieces(d, 'snow', look)) pieces(d, 'ground', draw);
  if (snow) pieces(d, 'snow', draw);
  regionWater(g, d, t, sky === 'rain' || sky === 'storm');
  if (sky === 'rain' || sky === 'storm') {                               // puddles: a dark rim above, the sky in them
    stencil(g, s => pieces(d, 'wet', (im, x, y) => s.drawImage(im, x, y)), '#3c4a78', 'source-over', 0.55);
    stencil(g, s => pieces(d, 'wet', (im, x, y) => { s.drawImage(im, x, y); s.globalCompositeOperation = 'destination-in'; s.drawImage(im, x, y + 1); s.globalCompositeOperation = 'source-over'; }), '#7f9ccc', 'source-over', 0.6);
  }
  const late = time === 'afternoon' && pieces(d, 'shade-afternoon', look) ? 'shade-afternoon' : 'shade-day';
  stencil(g, s => pieces(d, late, (im, x, y) => s.drawImage(im, x, y)), FOOT_SHADE, 'multiply', sky === 'clear' && time !== 'night' ? 1 : snow ? 0.75 : 0.6);
  // all that stands there, on its base line
  const K = d.kinds, T = d.things, sheet = img(snow ? d.props_snow : d.props_sheet), live = mapView.things, now = [], soft = d.soft ||= new Set(d.sways || []);
  RV.words = [];
  for (const o of live) {
    if ((o.kind === 'person' && !$('mapPeople').checked) || (o.kind === 'foe' && !$('mapFoes').checked) || (o.when && !o.when.includes(time)) || (o.dry && (sky === 'rain' || sky === 'storm' || sky === 'snow'))) { o.box = null; continue; }
    if (o.round) { o.now = onRound(o, t); o.x = o.now.x; o.y = o.now.y; } else if (o.kind === 'person') o.now = { x: o.x, y: o.y, anim: 'idle', dir: o.p.dir || 'down' };
    if (Math.abs(o.x - cx - VW / 2) > VW / 2 + 120 || Math.abs(o.y - cy - VH / 2) > VH / 2 + 120) { o.box = null; continue; }
    if (o.kind === 'moving' || o.kind === 'fall') { now.push([o.foot, o]); continue; }
    if (o.kind === 'beast') { o.now = strays(o, t); now.push([o.now.y, o]); continue; }
    if (o.kind === 'foe') {
      o.now = strolls(o, t);
      if (FLIES(o.S) && !o.now.up) Object.assign(o.now, { up: Math.round(8 + 2 * Math.sin((t + o.phase) / 300)), over: true });                    // what flies is over all that stands about
    }
    o.box = boxOf(o); now.push([o.now?.over ? 1e6 : o.now ? o.now.y : o.y, o]);
  }
  for (const [, o] of [...now]) if ((o.kind === 'person' || o.kind === 'foe') && !o.now.up && wades(d, o.now.x, o.now.y)) now.push([o.now.y + 0.1, { grass: g => drawPiece(g, 'wade', o.now.x - cx, o.now.y - cy, t + o.phase) }]);
  for (const q of d.doors || []) if (q.when.includes(time)) now.push([q.thing[3], q.thing]);
  now.push(...grassRows(d, t, sky, now.filter(q => q[1].kind === 'foe' || q[1].kind === 'person').map(q => q[1].now)));
  now.sort((p, q) => p[0] - q[0]);
  const thing = q => {
    const r = K[q[0]], x = q[1] - cx, y = q[2] - cy; if (x >= VW || x + r[2] <= 0 || y >= VH || y + r[3] <= 0 || !ready(sheet)) return;
    const [lean, low] = soft.has(q[0]) ? bends(q[1] + r[2] / 2, q[3]) : [0, 0];
    if (!lean && !low) { g.drawImage(sheet, r[0], r[1], r[2], r[3], x, y, r[2], r[3]); return; }
    const h = r[3], high = h - [0, Math.floor(h / 9), Math.floor(h / 5)][low];          // a flower that somebody walks through: row by row, by whole pixels (Scenery.Plant)
    for (let i = 0; i < high; i++) g.drawImage(sheet, r[0], r[1] + Math.round(i * (h - 1) / (high - 1)), r[2], 1, x + Math.round(lean * (1 - i / (high - 1)) ** 1.5), y + h - high + i, r[2], 1);
  };
  const put = o => { if (o.grass) o.grass(g); else if (Array.isArray(o)) thing(o); else { g.save(); g.translate(-cx, -cy); drawLive(g, o, t); g.restore(); } };
  let lo = 0, hi = T.length, k = 0;
  d.below ??= Math.max(0, ...T.map(q => q[2] + K[q[0]][3] - q[3]));                    // (a pier lies on the line where it begins, and reaches far down from there)
  while (lo < hi) { const m = (lo + hi) >> 1; if (T[m][3] < cy - d.below) lo = m + 1; else hi = m; }
  for (let i = lo; i < T.length && T[i][3] < cy + VH + 220; i++) { while (k < now.length && now[k][0] <= T[i][3]) put(now[k++][1]); thing(T[i]); }
  while (k < now.length) put(now[k++][1]);
  // the light
  const L = lightOf(d, time, sky);
  if (L.grey) { g.save(); g.globalCompositeOperation = 'saturation'; g.globalAlpha = L.grey; g.fillStyle = '#808080'; g.fillRect(0, 0, VW, VH); g.restore(); }
  g.save(); g.globalCompositeOperation = 'multiply'; g.drawImage(RV.light.c, 0, 0); g.globalCompositeOperation = 'lighter'; g.fillStyle = rgb(L.add); g.fillRect(0, 0, VW, VH); g.restore();
  if (time === 'night') { pieces(d, 'lit', (im, x, y) => g.drawImage(im, x, y)); if ($('mapDark').checked) glows(g, d); }
  falls(g, sky, time, t);
  g.save(); g.translate(-cx, -cy);
  if ($('mapTags').checked) tagsOver(g, live, cx + VW / 2, cy + VH / 2);
  for (const [k, x, y] of RV.words) drawPiece(g, k, x, y, 0);
  if ($('mapBlocks').checked) {
    g.fillStyle = 'rgba(230,70,70,0.45)';
    d.rings ||= d.walls.map(r => { const xs = r.filter((_, i) => i % 2 === 0), ys = r.filter((_, i) => i % 2); return { r, x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys) }; });
    g.beginPath();
    for (const { r, x0, x1, y0, y1 } of d.rings) if (x0 < cx + VW && x1 > cx && y0 < cy + VH && y1 > cy) { g.moveTo(r[0], r[1]); for (let i = 2; i < r.length; i += 2) g.lineTo(r[i], r[i + 1]); g.closePath(); }
    g.fill('evenodd');                                                 // (a ring inside another one is a hole)
    g.fillStyle = 'rgba(232,176,75,0.5)'; for (const ex of d.exits || []) g.fillRect(...ex.rect);
  }
  const names = $('mapTags').checked, colour = o => o.kind === 'foe' ? '#d6a4ff' : '#f3ede0';
  if (names) {
    for (const o of live) if (o.box && (o.kind === 'chest' || o.kind === 'post') && o !== mapView.hover) continue; else if (o.box && o.kind !== 'foe' && o.kind !== 'person') label(g, o.name, o.box[0] + o.box[2] / 2, o.box[1] - 2, colour(o));
    for (const ex of d.exits || []) label(g, `to ${REGION_NAME[ex.to] || titled(ex.to)}`, Math.max(60, Math.min(d.size[0] - 60, ex.rect[0] + ex.rect[2] / 2)), Math.min(d.size[1] - 14, ex.rect[1] + ex.rect[3] / 2), '#e8b04b');
  }
  const h = mapView.hover;
  if (h && h.box) { g.strokeStyle = '#e8b04b'; g.lineWidth = 1; g.strokeRect(Math.round(h.box[0]) + 0.5, Math.round(h.box[1]) + 0.5, h.box[2] - 1, h.box[3] - 1); if (!names) label(g, h.name, h.box[0] + h.box[2] / 2, h.box[1] - 2, colour(h)); }
  g.restore();
  smallMap(d, small);
  // which place this is
  const mx = cx + VW / 2, my = cy + VH / 2, here = (d.grounds || []).find(q => Math.hypot(q.at[0] - mx, (q.at[1] - my) * 1.4) < q.r + 90), text = here ? `${here.name}: hunting ground, level ${here.level}, ${here.many} ${here.tame ? 'creatures' : 'shadows'}` : REGION_CLICK;
  if (say.textContent !== text) say.textContent = text;
}
