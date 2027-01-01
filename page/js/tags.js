// ---- what is written over the heads of creatures and people (art/src/builders/tags.py; in the game: ui/tags.gd)
// The level in gold, the name in white, and, once it has been hit, a slim bar of its health under it. Our own small letters, capitals 6 px high.
const TAG = { gap: 2, wide: 24, slim: 4, room: 11, edge: '#1c1622', empty: '#542030', lost: '#ffdcc4', full: ['#ff6a5a', '#d02c3c'], made: {} };
function tagWrite(level, name) {                     // "Lv.5 Slime" as a picture, made once; null until the letters are there
  const key = `${level} ${name}`, L = window.PAGE_DATA.letters, im = L && img(L.sheet);
  if (TAG.made[key] || !im || !ready(im)) return TAG.made[key] || null;
  const parts = [...(level ? [[`Lv.${level} `, 'gold']] : []), [name, 'white']], h = L.high + 2, c = document.createElement('canvas'), g = c.getContext('2d');
  c.width = parts.reduce((n, [t]) => n + [...t].reduce((m, k) => m + (L.at[k] ?? L.at['?'])[1] + 1, 0), 1); c.height = h;
  for (const line of [true, false]) {                // first the dark line round all of them
    let x = 0;
    for (const [text, colour] of parts) for (const k of text) {
      const [from, wide] = L.at[k] ?? L.at['?'];
      g.drawImage(im, from, (line ? 0 : L.rows.indexOf(colour)) * h, wide + 2, h, x, 0, wide + 2, h); x += wide + 1;
    }
  }
  return TAG.made[key] = c;
}
// where it stands over a head whose middle is x and whose top is y: [left, top, wide, high]
function tagBox(level, name, x, y, hit) {
  const c = tagWrite(level, name); if (!c) return null;
  const high = c.height + (hit ? TAG.slim - 1 : 0);
  return [Math.round(x - c.width / 2), Math.round(y - TAG.gap - high), c.width, high];
}
function tagDraw(g, level, name, box) { const c = tagWrite(level, name); if (c) g.drawImage(c, box[0], box[1]); }
function tagBar(g, x, y, full, was = full) {         // its middle at x, its upper edge at y; `was`: so full it still looks for a moment
  const long = TAG.wide - 2, left = Math.round(x - TAG.wide / 2), px = k => Math.ceil(long * Math.max(0, Math.min(1, k)));
  g.fillStyle = TAG.edge; g.fillRect(left + 1, y, long, TAG.slim); g.fillRect(left, y + 1, TAG.wide, TAG.slim - 2);
  g.fillStyle = TAG.empty; g.fillRect(left + 1, y + 1, long, 2);
  g.fillStyle = TAG.lost; g.fillRect(left + 1, y + 1, px(was), 2);
  TAG.full.forEach((c, i) => { g.fillStyle = c; g.fillRect(left + 1, y + 1 + i, px(full), 1); });
}
