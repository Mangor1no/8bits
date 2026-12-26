// Keeper of the Light preview page: what the tabs share: how big a canvas is shown, the compass, the lists to pick from.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

// ---------------------------------------------------------------- sizes (the widths are style.css's)
const PHONE = matchMedia('(max-width: 599.98px), (max-height: 500px) and (pointer: coarse)'), WIDE = matchMedia('(min-width: 900px)'),
  ROOMY = matchMedia('(min-width: 1100px)');

// How big art is shown: a whole number of screen pixels to each of its own (or it blurs), as big as fits, at most the Zoom.
// A phone has no Zoom: there it is as big as fits.
const wanted = () => PHONE.matches ? Infinity : +$('zoom').value;
function scaleFor(w, h, roomW, roomH = Infinity, most = wanted()) {
  const dpr = window.devicePixelRatio || 1;
  return Math.max(1, Math.floor(Math.min(most, roomW / w, roomH / h) * dpr + 0.01)) / dpr;
}
const showZoom = z => { $('zoomv').textContent = +z.toFixed(2) + 'x'; };      // what it came to, not what was asked for
function sizeCanvas(c, z) { c.style.width = c.width * z + 'px'; c.style.height = c.height * z + 'px'; }
// a canvas in a .stage: its .live says how wide it may get, and how much to leave for what stands beside it (--beside); on a phone on its side, the window how high. `least`: so much of its width has to be
// seen. With no room for more, both its sides are cut, by whole pixels (style.css: object-fit)
function fitStage(c, least = c.width) {
  const live = c.closest('.live'), room = live.clientWidth;
  if (!room) return;                                 // its tab is not open
  const beside = parseFloat(getComputedStyle(live).getPropertyValue('--beside')) || 0, box = getComputedStyle(c.parentElement);
  const frame = 2 * (parseFloat(box.paddingLeft) + parseFloat(box.borderLeftWidth)), low = PHONE.matches && innerHeight <= 500;
  const free = room - beside - frame, z = scaleFor(least, c.height, free, low ? innerHeight - 8 : Infinity);
  sizeCanvas(c, z); showZoom(z);
  if (c.width > least) c.style.width = (c.width - 2 * Math.max(0, Math.ceil((c.width - free / z) / 2 - 0.01))) * z + 'px';
}
// makes a box as high as the longest text it may get, so that what stands under it never moves; gives that height
function roomFor(el, texts) {
  const now = el.innerHTML;
  let h = 0;
  el.style.minHeight = '';
  for (const t of texts) { el.innerHTML = t; h = Math.max(h, el.getBoundingClientRect().height); }
  el.innerHTML = now;
  el.style.minHeight = Math.ceil(h) + 'px';
  return Math.ceil(h);
}

// ---------------------------------------------------------------- the compass: someone seen from every side, each view where it
// faces, round the lantern. A click on a view shows it alone and big; another one brings the others back.
const ROUND = ['up-left', 'up', 'up-right', 'left', 'lantern', 'right', 'down-left', 'down', 'down-right'];
function makeCompass(id, fit) {
  const C = { box: $(id), at: {}, big: null };
  for (const at of ROUND) {
    const el = document.createElement(at === 'lantern' ? 'div' : 'button'), c = document.createElement('canvas');
    el.className = at === 'lantern' ? at : 'facing';
    el.appendChild(c);
    if (at !== 'lantern') {
      el.type = 'button';
      el.insertAdjacentHTML('beforeend', `<small>${at.replace('-', ' ')}</small>`);
      el.onclick = () => { C.big = C.big === at ? null : at; fit(); };
    }
    C.box.appendChild(el);
    C.at[at] = { at, el, c, ctx: c.getContext('2d') };
  }
  return C;
}
// how high a row of a compass may be: all three fit in the window, with `more` pixels for what stands over and under them, but a
// row is never lower than `least`, which shows a figure at 2x. An upright phone scrolls: there its width decides
function rowRoom(more, least) {
  if (PHONE.matches) return innerHeight > 500 ? Infinity : least;
  return Math.max(least, (innerHeight - document.querySelector('.tab.on').getBoundingClientRect().top - scrollY - more) / 3);
}
// `high`: how high one of its rows may be. `need`: the [w, h] of the art that has to be seen in the big view, `least` in a small one.
// `has`: the views there are
function fitCompass(C, high, need, least = need, has = ROUND) {
  const room = C.box.clientWidth;
  if (!room) return;                                 // its tab is not open
  const GAP_PX = 4, w = Math.floor((room - 2 * GAP_PX) / 3), h = Math.floor(Math.min(w, high));
  C.box.style.setProperty('--w', w + 'px'); C.box.style.setProperty('--h', h + 'px');
  const views = ROUND.filter(at => at !== 'lantern' && has.includes(at));
  const one = views.length === 1 ? views[0] : views.includes(C.big) ? C.big : null;    // seen from one side only: always big
  C.box.classList.toggle('one', !!one);
  C.hint = !one ? 'Pick a view to see it big.' : views.length > 1 ? 'Pick it again to see every side.' : '';
  for (const at of ROUND) {
    const V = C.at[at], big = at === one, vw = big ? 3 * w + 2 * GAP_PX : w, vh = big ? 3 * h + 2 * GAP_PX : h;
    V.on = one ? big : at === 'lantern' || views.includes(at);
    V.el.classList.toggle('big', big);
    if (at !== 'lantern') { V.el.disabled = !views.includes(at); V.el.setAttribute('aria-pressed', big); }
    if (!V.on) continue;
    const z = at === 'lantern' ? scaleFor(48, 48, w, h) : big ? scaleFor(...need, vw, vh, Infinity) : scaleFor(...least, vw, vh, wanted());
    V.c.width = Math.ceil(vw / z); V.c.height = Math.ceil(vh / z);                      // the floor fills the whole view
    sizeCanvas(V.c, z); V.ctx.imageSmoothingEnabled = false;
    if (at !== 'lantern') showZoom(z);
  }
}
// the views to draw this frame; the lantern is drawn here
function compassViews(C) {
  const L = C.at.lantern, P = window.PAGE_DATA.maps && window.PAGE_DATA.maps.react && window.PAGE_DATA.maps.react.post;
  if (L.on) {
    const { width: w, height: h } = L.c, x = Math.round(w / 2) - 3, y = Math.round(h / 2) + 18;
    fillGround(L.ctx, w, h);
    L.ctx.fillStyle = 'rgba(255, 206, 110, .13)';                                     // its light, in hard rings
    for (const r of [34, 25, 16]) for (let j = -r; j <= r; j++) { const half = Math.round(Math.sqrt(r * r - j * j)); L.ctx.fillRect(x + 6 - half, y - 20 + j, half * 2, 1); }
    if (P) drawPost(L.ctx, P, x, y, state.clock);
  }
  return ROUND.map(at => C.at[at]).filter(V => V.on && V !== L);
}

// ---------------------------------------------------------------- a list to pick from: the list itself where it has room, elsewhere
// a menu with a button each way (style.css shows one of them). groups: [[title, [[value, name, note]]]]
function makePick(id, what, groups, pick) {
  const box = $(id), all = groups.flatMap(([, items]) => items.map(([v]) => v));
  box.innerHTML = `<div class="step"><button type="button" aria-label="Previous">◀</button><select aria-label="${what}">` +
    groups.map(([t, items]) => `<optgroup label="${t}">${items.map(([v, n, note]) => `<option value="${v}">${n}${note ? ` (${note})` : ''}</option>`).join('')}</optgroup>`).join('') +
    `</select><button type="button" aria-label="Next">▶</button></div><div class="list">` +
    groups.map(([t, items]) => `<h3>${t}</h3>${items.map(([v, n, note]) => `<button type="button" data-v="${v}">${n}<small>${note || ''}</small></button>`).join('')}`).join('') + '</div>';
  const menu = box.querySelector('select'), [back, next] = box.querySelectorAll('.step button'), list = box.querySelector('.list');
  const step = n => pick(all[(all.indexOf(menu.value) + n + all.length) % all.length]);
  back.onclick = () => step(-1); next.onclick = () => step(1);
  menu.onchange = () => pick(menu.value);
  list.onclick = ev => { const b = ev.target.closest('[data-v]'); if (b) pick(b.dataset.v); };
  return {
    set(v) {
      menu.value = v;
      list.querySelectorAll('button').forEach(b => { b.classList.toggle('on', b.dataset.v === v); b.setAttribute('aria-pressed', b.dataset.v === v); });
      this.show();
    },
    show() {                                         // scrolls the list, and only the list, to the one that is picked
      const b = list.querySelector('.on'), r = b && b.getBoundingClientRect(), q = box.getBoundingClientRect();
      if (r && r.height && (r.top < q.top || r.bottom > q.bottom)) box.scrollTop += r.top - q.top - q.height / 3;
    },
  };
}

function fillSelect(sel, groups, value) {
  sel.innerHTML = groups.map(([label, items]) => `<optgroup label="${label}">${items.map(([v, t]) => `<option value="${v}">${t}</option>`).join('')}</optgroup>`).join('');
  if (value) sel.value = value;
}
const titled = s => s.replace(/[-_]/g, ' ').replace(/^./, c => c.toUpperCase());
const slug = s => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const chip = (data, label, on) => `<button type="button" data-${data[0]}="${data[1]}"${on ? ' class="on"' : ''}>${label}</button>`;
