// Keeper of the Light preview page: the Maps tab: every area drawn live the way the game builds it (overworld.gd):
// the ground, water from its distance map and lava by colour cycling (the game's shaders, done per pixel here), props
// sorted on their base lines, tufts, the lantern post, chests, critters, the townsfolk and the shadows, darkness lit
// in hard bands, snow and fireflies. Hover to name things; click a person or a shadow to open them.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

let MAPS = null;
const mapView = { id: null, ctx: null, things: [], water: null, lava: null, dark: null, hover: null };
const hexRGB = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const mix = (a, b, f) => a.map((v, i) => Math.round(v + (b[i] - v) * f));
const rgb = c => `rgb(${c[0]},${c[1]},${c[2]})`;
// a person on a map may give only a sheet, place and facing: the rest (name, frame, animations) comes from the cast, as in the game
function mapPerson(p) {
  const c = window.PAGE_DATA.cast, all = c ? [...c.companions, ...c.people] : [];
  return { ...(all.find(q => q.sheet === p.sheet) || { name: titled(p.sheet.split('/').pop().replace('.png', '')), frame: [W, H], anchor: [AX, AY], dirs: DIRS,
    anims: { idle: [0, 10, 140] } }), ...p };
}

function setupMaps() {
  MAPS = window.PAGE_DATA.maps;
  const list = $('maplist');
  if (!MAPS) { list.innerHTML = '<p class="note">No maps in page-data.js: rebuild the art (build.py regions, then arts).</p>'; return; }
  const c = $('mapCanvas');
  mapView.ctx = c.getContext('2d');
  c.onmousemove = ev => { mapView.hover = mapHit(ev); c.style.cursor = mapView.hover && mapView.hover.go ? 'pointer' : 'default'; };
  c.onmouseleave = () => { mapView.hover = null; };
  c.onclick = ev => { const h = mapHit(ev); if (h && h.go) h.go(); };
  list.innerHTML = '<h3>AREAS</h3>' + MAPS.areas.filter(a => MAPS.data[a.id]).map(a =>
    `<button data-map="${a.id}">${a.name}<small>${REGION_NAME[a.region] || titled(a.region)}</small></button>`).join('');
  list.onclick = ev => { const b = ev.target.closest('[data-map]'); if (b) selectMap(b.dataset.map); };
  for (const id of ['mapPeople', 'mapFoes', 'mapNames', 'mapDark', 'mapWeather', 'mapBlocks']) restore(id);
  $('mapTime').onchange = () => { mapView.dark = null; };
  $('mapDark').onchange = () => { mapView.dark = null; };
  selectMap(MAPS.data[state.map] ? state.map : MAPS.areas[0].id);
}
function mapGo(tab, fn) { return () => { showTab(tab); fn(); }; }
function selectMap(id) {
  state.map = id;
  const d = MAPS.data[id], a = MAPS.areas.find(q => q.id === id);
  document.querySelectorAll('#maplist button').forEach(b => b.classList.toggle('on', b.dataset.map === id));
  const T = d.times;
  $('mapTimeL').style.visibility = T ? '' : 'hidden';      // kept in place, so the checkboxes beside it don't slide
  if (T) { $('mapTime').innerHTML = T.rows.map((r, i) => `<option value="${i}">${r}</option>`).join(''); restore('mapTime'); }
  const c = $('mapCanvas'), z = Math.max(1, Math.min(2, +$('zoom').value));
  c.width = d.size[0]; c.height = d.size[1]; c.style.width = d.size[0] * z + 'px'; c.style.height = d.size[1] * z + 'px';
  mapView.ctx.imageSmoothingEnabled = false;
  mapView.id = id; mapView.water = mapView.lava = mapView.dark = null;
  // the people and shadows, by name, for the card
  const people = (d.people || []).map(mapPerson), kinds = {};
  for (const f of d.foes || []) kinds[f.kind] = (kinds[f.kind] || 0) + 1;
  const chip = (go, label) => `<button class="chip" data-go="${go}">${label}</button>`;
  const bosses = (a.bosses || []).filter(k => window.PAGE_DATA.bosses && window.PAGE_DATA.bosses[k]);
  $('mapcard').innerHTML = `<h2>${a.name}</h2><div class="from">${REGION_NAME[a.region] || titled(a.region)} · ${d.size[0]}×${d.size[1]} px` +
    `${d.fixed_time ? ` · always ${d.fixed_time}` : ''}${d.dark ? ' · dark' : ''}${d.weather ? ` · ${d.weather}` : ''}</div>` +
    `<div class="maprow"><i>People</i>${people.map(p => chip('char:npc-' + slug(p.name), p.name)).join('') || '<span class="note">no one</span>'}</div>` +
    `<div class="maprow"><i>Shadows</i>${Object.entries(kinds).map(([k, n]) => chip(FOES.some(f => f.id === k) ? 'foe:' + k : 'char:shadow-' + k, `${titled(k)}${n > 1 ? ' ×' + n : ''}`)).join('') || '<span class="note">none</span>'}</div>` +
    `<div class="maprow"><i>Bosses</i>${bosses.map(k => chip(BOSSES[k] ? 'foe:' + k : 'char:boss-' + k, `${window.PAGE_DATA.bosses[k].name} (Ch ${window.PAGE_DATA.bosses[k].chapter})`)).join('') || '<span class="note">none</span>'}</div>` +
    (d.source ? `<p>${d.source}</p>` : '');
  $('mapcard').onclick = ev => {
    const g = ev.target.dataset.go;
    if (!g) return;
    const [kind, k] = [g.slice(0, g.indexOf(':')), g.slice(g.indexOf(':') + 1)];
    if (kind === 'foe') mapGo('foes', () => selectFoe(k))(); else mapGo('chars', () => selectChar(k))();
  };
  $('mapCap').textContent = a.name;
  buildThings(d);
  save();
}
// everything that stands on the ground, sorted on the line it stands on
function buildThings(d) {
  const R = MAPS.react || {}, things = [];
  for (const p of d.props) {
    if (p.post) continue;                             // drawn with the lantern
    things.push({ y: p.base, kind: 'prop', p });
  }
  if (d.tufts) for (const t of d.tufts.at) things.push({ y: t[1], kind: 'tuft', r: d.tufts.sprites[t[2]], x: t[0], ty: t[1] });
  if (d.post && R.post) things.push({ y: d.post[1], kind: 'post', x: d.post[0], ty: d.post[1], name: 'Lantern post: travel from here',
    box: [d.post[0] - 10, d.post[1] - 35, 20, 35] });
  for (const c of d.chests || []) things.push({ y: c.pos[1], kind: 'chest', x: c.pos[0], ty: c.pos[1], name: c.loot ? 'A chest (loot inside)' : 'A chest',
    box: [c.pos[0] - 12, c.pos[1] - 22, 24, 22] });
  for (const c of d.critters || []) if (R[c.kind]) things.push({ y: c.pos[1], kind: 'critter', c, name: titled(c.kind), phase: hash01(c.pos[0]) * 900,
    box: [c.pos[0] - 8, c.pos[1] - 16, 16, 16], go: mapGo('chars', () => selectChar('critter-' + c.kind)) });
  for (const p of (d.people || []).map(mapPerson)) things.push({ y: p.pos[1], kind: 'person', p, name: p.name, phase: hash01(p.pos[0] + p.pos[1]) * 2000,
    box: [p.pos[0] - 9, p.pos[1] - 30, 18, 32], go: mapGo('chars', () => selectChar('npc-' + slug(p.name))) });
  for (const f of d.foes || []) {
    const S = SHADOWS[f.kind];
    if (!S) continue;
    things.push({ y: f.pos[1], kind: 'foe', f, S, name: titled(f.kind), phase: hash01(f.pos[0] * 3 + f.pos[1]) * 2000,
      box: [f.pos[0] - 12, f.pos[1] - 24, 24, 26],
      go: FOES.some(q => q.id === f.kind) ? mapGo('foes', () => selectFoe(f.kind)) : mapGo('chars', () => selectChar('shadow-' + f.kind)) });
  }
  things.sort((p, q) => p.y - q.y);
  mapView.things = things;
}
function mapHit(ev) {
  const c = $('mapCanvas'), r = c.getBoundingClientRect();
  const x = (ev.clientX - r.left) * c.width / r.width, y = (ev.clientY - r.top) * c.height / r.height;
  let best = null;
  for (const t of mapView.things) {
    if (!t.box || (t.kind === 'person' && !$('mapPeople').checked) || (t.kind === 'foe' && !$('mapFoes').checked)) continue;
    const [bx, by, bw, bh] = t.box;
    if (x >= bx && x < bx + bw && y >= by && y < by + bh) best = t;      // the front-most wins
  }
  return best;
}
function mapSheets(d) {
  const T = d.times, i = T ? +$('mapTime').value || 0 : 0;
  return { ground: T ? T.ground[i] : d.ground, props: T ? T.props[i] : d.props_sheet, time: T ? T.rows[i] : d.fixed_time || 'day' };
}
// The ground and props have their own palette for each time of day; the game recolours the actors too (flash shader,
// OKLab rows). Here they are multiplied by the hour's light instead: close, and they no longer glow in the dark.
const TIME_TINT = { dusk: '#f0c8a8', blue: '#a4b0e0', night: '#8590c4', dawn: '#f4d6c6' };
const tintCv = document.createElement('canvas');
function withTint(ctx, tint, box, draw) {
  if (!tint) { draw(ctx); return; }
  const [bx, by, bw, bh] = box.map(Math.round);
  tintCv.width = bw; tintCv.height = bh;
  const g = tintCv.getContext('2d');
  g.imageSmoothingEnabled = false;
  g.save(); g.translate(-bx, -by); draw(g); g.restore();
  g.globalCompositeOperation = 'multiply'; g.fillStyle = tint; g.fillRect(0, 0, bw, bh);
  g.globalCompositeOperation = 'destination-in'; g.save(); g.translate(-bx, -by); draw(g); g.restore();
  ctx.drawImage(tintCv, bx, by);
}

// Opened straight from disk (file://) the browser won't let a script read image pixels: the water and lava are then
// filled flat in one of their colours instead of running their shaders.
function flatLayer(im, col) {
  const c = document.createElement('canvas'); c.width = im.naturalWidth; c.height = im.naturalHeight;
  const g = c.getContext('2d'); g.drawImage(im, 0, 0); g.globalCompositeOperation = 'source-in'; g.fillStyle = col; g.fillRect(0, 0, c.width, c.height);
  $('mapInfo').textContent = 'water and lava flat: open the page through a server to run their shaders';
  return { c, flat: true };
}
function pixels(g, w, h) { try { return g.getImageData(0, 0, w, h).data; } catch (e) { return null; } }
// the water shader (water.gdshader), per pixel: R = distance to land / 32, A = water, G = a reflection's tone
function waterLayer(w, t) {
  const im = img(w.map);
  if (!ready(im)) return null;
  let s = mapView.water;
  if (!s) {
    const c = document.createElement('canvas'); c.width = im.naturalWidth; c.height = im.naturalHeight;
    const g = c.getContext('2d'); g.drawImage(im, 0, 0);
    const src = pixels(g, c.width, c.height), idx = [];
    if (!src) return (mapView.water = flatLayer(im, w.colours[1])).c;
    for (let i = 0; i < src.length; i += 4) if (src[i + 3] >= 128) idx.push(i);
    s = mapView.water = { c, g, src, idx: Int32Array.from(idx), out: g.createImageData(c.width, c.height), cols: w.colours.map(hexRGB), at: -1 };
  }
  if (s.flat) return s.c;
  const step = Math.floor(t / 100);                   // ten times a second, like the game's whole-pixel steps
  if (s.at === step) return s.c;
  s.at = step;
  const T = t / 1000, W_ = s.c.width, o = s.out.data, src = s.src, [deep, mid, shallow, shoal, wave, foam] = s.cols;
  for (const i of s.idx) {
    const px = (i >> 2) % W_, py = ((i >> 2) - px) / W_, d = src[i] / 255 * 32;
    let band = d < 5 ? 3 : d < 13 ? 2 : d < 26 ? 1 : 0;
    const amp = d < 3 ? 0 : d < 12 ? 1 : 2;
    const dx = Math.round(amp * Math.sin(0.75 * py - T * 2 * 6.2832 / 5));
    const sx = Math.min(W_ - 1, Math.max(0, px + dx)), refl = Math.round(src[(py * W_ + sx) * 4 + 1] / 60);
    if (refl > 0) band = Math.min(band, refl - 1);
    let c = band === 0 ? deep : band === 1 ? mid : band === 2 ? shallow : shoal;
    if (refl === 0 && d > 4 && d < 20 && ((d + T * 4.4) % 11) < 1.6) c = wave;
    if (d < 2.2 + 1.1 * Math.sin(2.5 * T)) c = foam;
    o[i] = c[0]; o[i + 1] = c[1]; o[i + 2] = c[2]; o[i + 3] = 255;
  }
  s.g.putImageData(s.out, 0, 0);
  return s.c;
}
// the lava shader (lava.gdshader): each pixel holds a start in a ring of colours (R), the ring's row (G) and length (B)
function lavaLayer(l, t) {
  const im = img(l.index), rp = img(l.ramp);
  if (!ready(im) || !ready(rp)) return null;
  let s = mapView.lava;
  if (!s) {
    const c = document.createElement('canvas'); c.width = im.naturalWidth; c.height = im.naturalHeight;
    const g = c.getContext('2d'); g.drawImage(im, 0, 0);
    const src = pixels(g, c.width, c.height), idx = [];
    if (!src) return (mapView.lava = flatLayer(im, '#ff8a2a')).c;
    for (let i = 0; i < src.length; i += 4) if (src[i + 3] >= 128) idx.push(i);
    const rc = document.createElement('canvas'); rc.width = rp.naturalWidth; rc.height = rp.naturalHeight;
    const rg = rc.getContext('2d'); rg.drawImage(rp, 0, 0);
    s = mapView.lava = { c, g, src, idx: Int32Array.from(idx), out: g.createImageData(c.width, c.height), ramp: rg.getImageData(0, 0, rc.width, rc.height), at: -1 };
  }
  if (s.flat) return s.c;
  const step = Math.floor(t / 1000 * (l.steps_per_s || 12));
  if (s.at === step) return s.c;
  s.at = step;
  const o = s.out.data, src = s.src, R = s.ramp;
  for (const i of s.idx) {
    const ring = Math.max(1, src[i + 2]), k = (src[i] + ring - (step % ring)) % ring, j = (src[i + 1] * R.width + k) * 4;
    o[i] = R.data[j]; o[i + 1] = R.data[j + 1]; o[i + 2] = R.data[j + 2]; o[i + 3] = 255;
  }
  s.g.putImageData(s.out, 0, 0);
  return s.c;
}
// a dark area: a multiply layer of its dark colour, lit round each light in three hard bands (pixel-lighting skill)
function darkLayer(d) {
  if (mapView.dark) return mapView.dark;
  const c = document.createElement('canvas'); c.width = d.size[0]; c.height = d.size[1];
  const g = c.getContext('2d'), dark = hexRGB(d.dark), base = d.fog ? mix(dark, [0, 0, 0], 0.45) : dark;
  g.fillStyle = rgb(base); g.fillRect(0, 0, c.width, c.height);
  const disc = (x, y, r, col) => {
    g.fillStyle = rgb(col);
    for (let dy = -Math.floor(r); dy <= r; dy++) { const hw = Math.floor(Math.sqrt(r * r - dy * dy)); g.fillRect(Math.round(x) - hw, Math.round(y) + dy, hw * 2 + 1, 1); }
  };
  for (const [x, y, r, col] of d.lights || []) {
    const L = hexRGB(col), white = [255, 255, 255];
    disc(x, y, r, mix(dark, L, 0.5));                // warm steps, not grey: the light's own colour on the dark
    disc(x, y, r * 0.68, mix(dark, L, 0.8));
    disc(x, y, r * 0.38, mix(L, white, 0.6));
  }
  if (d.lava) {                                      // lava gives its own light: cut out of the dark (white = untouched)
    const li = img(d.lava.index);
    if (!ready(li)) return c;                        // try again next frame, once the lava map has loaded
    const m = document.createElement('canvas'); m.width = c.width; m.height = c.height;
    const mg = m.getContext('2d'); mg.drawImage(li, 0, 0); mg.globalCompositeOperation = 'source-in'; mg.fillStyle = '#fff'; mg.fillRect(0, 0, m.width, m.height);
    g.drawImage(m, 0, 0);
  }
  return (mapView.dark = c);
}
function drawThing(ctx, th, t, props, tint) {
  const R = MAPS.react || {};
  if (th.kind === 'prop') {
    const p = th.p, r = p.rect, [x, y] = p.pos;
    if (p.shadow > 0) groundShadow(ctx, x + r[2] / 2, p.base - 1, p.shadow / 2, Math.max(3, p.shadow / 4) / 2);
    if (p.anim) { const f = Math.floor(t / (p.anim.ms || 120)) % (p.anim.frames || 1); blit(ctx, p.anim.sheet, f * r[2], 0, r[2], r[3], x, y); }
    else blit(ctx, props, r[0], r[1], r[2], r[3], x, y);
  } else if (th.kind === 'tuft') blit(ctx, props, th.r[0], th.r[1], th.r[2], th.r[3], th.x - Math.floor(th.r[2] / 2), th.ty - th.r[3]);
  else if (th.kind === 'post') {
    const P = R.post, [w, h] = P.size;
    blit(ctx, P.sheet, 0, 0, w, h, th.x - w / 2, th.ty - h);
    const f = Math.floor(t / 400) % 2;              // the lantern head, swaying a step
    blit(ctx, P.swing, 0, 0, P.cell, P.cell, th.x - w / 2 + P.hook[0] - 12 + f, th.ty - h + P.hook[1] - 3);
  } else if (th.kind === 'chest') {
    groundShadow(ctx, th.x, th.ty, 9, 2.5);
    withTint(ctx, tint, [th.x - 16, th.ty - 28, 32, 32], g => blit(g, R.chest.sheet, 0, 0, R.chest.cell, R.chest.cell, th.x - 16, th.ty - 28));
  }
  else if (th.kind === 'critter') {
    const C = R[th.c.kind], f = Math.floor((t + th.phase) / 160) % 6;
    groundShadow(ctx, th.c.pos[0], th.c.pos[1], 5, 1.6);
    const x0 = th.c.pos[0] - C.cell / 2, y0 = th.c.pos[1] - C.cell + 4;
    withTint(ctx, tint, [x0, y0, C.cell, C.cell], g => blit(g, C.sheet, f * C.cell, (C.idle + C.dirs.indexOf('down')) * C.cell, C.cell, C.cell, x0, y0));
  } else if (th.kind === 'person') {
    if (!$('mapPeople').checked) return;
    const p = th.p, e = { fw: p.frame[0], fh: p.frame[1], ax: p.anchor[0], ay: p.anchor[1], dirs: p.dirs, anims: p.anims, sheet: p.sheet };
    groundShadow(ctx, p.pos[0], p.pos[1]);
    withTint(ctx, tint, [p.pos[0] - e.ax, p.pos[1] - e.ay, e.fw, e.fh], g => drawChar(g, e, 'idle', p.dir || 'down', t + th.phase, p.pos[0], p.pos[1]));
  } else if (th.kind === 'foe') {
    if (!$('mapFoes').checked) return;
    const S = th.S, e = { fw: S.cell, fh: S.cell, ax: S.anchor[0], ay: S.anchor[1], dirs: S.dirs, anims: S.anims, sheet: S.sheet };
    groundShadow(ctx, th.f.pos[0], th.f.pos[1]);
    withTint(ctx, tint, [th.f.pos[0] - e.ax, th.f.pos[1] - e.ay, e.fw, e.fh], g => drawChar(g, e, 'idle', 'down', t + th.phase, th.f.pos[0], th.f.pos[1]));
  }
}
function weather(ctx, d, t) {
  const [w, h] = d.size;
  if (d.weather === 'snow') {
    for (let i = 0; i < 160; i++) {
      const sp = 14 + hash01(i) * 22, x = (hash01(i + 7) * w + Math.sin(t / 900 + i) * 6 + t / 1000 * 4) % w, y = (hash01(i + 3) * h + t / 1000 * sp) % h;
      ctx.fillStyle = i % 5 ? 'rgba(244,248,255,0.9)' : '#ffffff'; ctx.fillRect(Math.round(x), Math.round(y), i % 7 ? 1 : 2, i % 7 ? 1 : 2);
    }
  } else if (d.weather === 'fireflies') {
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 40; i++) {
      const x = hash01(i) * w + Math.sin(t / 1300 + i * 2) * 14, y = hash01(i + 50) * h + Math.cos(t / 1700 + i) * 10;
      const on = (Math.sin(t / 380 + i * 1.7) + 1) / 2;
      if (on < 0.35) continue;
      ctx.fillStyle = `rgba(255,236,140,${on.toFixed(2)})`; ctx.fillRect(Math.round(x), Math.round(y), 1, 1);
      ctx.fillStyle = `rgba(210,255,120,${(on * 0.35).toFixed(2)})`; ctx.fillRect(Math.round(x) - 1, Math.round(y) - 1, 3, 3);
    }
    ctx.restore();
  }
}
function label(ctx, text, x, y, col = '#f3ede0') {
  ctx.font = '8px system-ui, sans-serif'; ctx.textAlign = 'center';
  ctx.fillStyle = 'rgba(28,23,34,0.85)';
  const w = ctx.measureText(text).width;
  ctx.fillRect(Math.round(x - w / 2 - 2), Math.round(y - 8), Math.ceil(w + 4), 10);
  ctx.fillStyle = col; ctx.fillText(text, Math.round(x), Math.round(y));
}
function mapsFrame(t) {
  const ctx = mapView.ctx, d = mapView.id && MAPS && MAPS.data[mapView.id];
  if (!d) return;
  const S = mapSheets(d);
  ctx.clearRect(0, 0, d.size[0], d.size[1]);
  const gim = img(S.ground);
  if (ready(gim)) ctx.drawImage(gim, 0, 0);
  if (d.water) { const w = waterLayer(d.water, t); if (w) ctx.drawImage(w, 0, 0); }
  if (d.lava) { const l = lavaLayer(d.lava, t); if (l) ctx.drawImage(l, 0, 0); }
  for (const th of mapView.things) drawThing(ctx, th, t, S.props, d.dark ? null : TIME_TINT[S.time]);
  if (d.dark && $('mapDark').checked) {
    ctx.save(); ctx.globalCompositeOperation = 'multiply'; ctx.drawImage(darkLayer(d), 0, 0); ctx.restore();
    ctx.save(); ctx.globalCompositeOperation = 'lighter';           // the lights' own glow on top
    for (const [x, y, r, col] of d.lights || []) { const L = hexRGB(col); ctx.fillStyle = `rgba(${L[0]},${L[1]},${L[2]},0.10)`;
      ctx.beginPath(); ctx.arc(x, y, r * 0.38, 0, Math.PI * 2); ctx.fill(); }
    ctx.restore();
  }
  if (d.weather && $('mapWeather').checked) weather(ctx, d, t);
  if ($('mapBlocks').checked) {
    ctx.fillStyle = 'rgba(230,70,70,0.45)';
    for (const [x, y, w, h] of d.blocks || []) ctx.fillRect(x, y, w, h);
    ctx.fillStyle = 'rgba(232,176,75,0.5)';
    for (const ex of d.exits || []) ctx.fillRect(...ex.rect);
  }
  if ($('mapNames').checked) {
    for (const th of mapView.things) if (th.name && th.box && !(th.kind === 'person' && !$('mapPeople').checked) && !(th.kind === 'foe' && !$('mapFoes').checked))
      label(ctx, th.name, th.box[0] + th.box[2] / 2, th.box[1] - 2, th.kind === 'foe' ? '#d6a4ff' : '#f3ede0');
    for (const ex of d.exits || []) label(ctx, `to the ${ex.to}`, ex.rect[0] - 14, ex.rect[1] + ex.rect[3] / 2, '#e8b04b');
  }
  const h = mapView.hover;
  if (h && h.box) {
    ctx.strokeStyle = '#e8b04b'; ctx.lineWidth = 1; ctx.strokeRect(h.box[0] + 0.5, h.box[1] + 0.5, h.box[2] - 1, h.box[3] - 1);
    if (!$('mapNames').checked) label(ctx, h.name, h.box[0] + h.box[2] / 2, h.box[1] - 2, h.kind === 'foe' ? '#d6a4ff' : '#f3ede0');
  }
  if (!(mapView.water && mapView.water.flat) && !(mapView.lava && mapView.lava.flat)) $('mapInfo').textContent = `${(d.people || []).length} people · ${(d.foes || []).length} shadows · ${d.props.length} props`;
}
