// Keeper of the Light preview page: small UI helpers.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

// ---------------------------------------------------------------- UI
function stages(id, dirs = DIRS, crop = [0, 0, ...STAGE]) {
  const box = $(id);
  box.innerHTML = '';
  const z = +$('zoom').value, [cx, cy, w, h] = crop;
  return dirs.map(d => {
    const div = document.createElement('div');
    div.className = 'stage';
    div.innerHTML = `<div class="cap"><span>${d}</span><span class="info"></span></div>`;
    const c = document.createElement('canvas');
    c.width = w; c.height = h;
    c.style.width = w * z + 'px'; c.style.height = h * z + 'px';
    div.style.width = w * z + 14 + 'px';                     // the caption can't widen it
    div.appendChild(c); box.appendChild(div);
    const ctx = c.getContext('2d'); ctx.imageSmoothingEnabled = false;
    ctx.translate(-cx, -cy);
    return { dir: d, ctx, info: div.querySelector('.info') };
  });
}
let heroSt = [];
function rebuild() {
  heroSt = stages('heroStages', HERO_VIEW, HERO_CROP);
  $('zoomv').textContent = $('zoom').value + 'x';
}
function fillSelect(sel, groups, value) {
  sel.innerHTML = '';
  for (const [label, items] of groups) {
    const og = document.createElement('optgroup'); og.label = label;
    for (const [v, t] of items) { const o = document.createElement('option'); o.value = v; o.textContent = t; og.appendChild(o); }
    sel.appendChild(og);
  }
  if (value) sel.value = value;
}
const pretty = s => s.replace(/-/g, ' ');
