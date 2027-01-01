// Keeper of the Light preview page: the tall grass of the huge regions (art/src/maps/grass.py), the same as in the game (levels/meadow.gd): it sways, gusts run
// through it towards the nearest camp, and it parts for whoever walks in it, and for the mouse.
// Plain scripts sharing one global scope, loaded in order by index.html (no server or bundler needed).
'use strict';

const GRASS = { got: {}, steps: [], drift: [0, 0], last: 0 };
const GUST = { clear: 1, rain: 1.15, storm: 1.7, snow: 0.8, fog: 0.4 };   // how hard it blows
// the map's three numbers for each cell of 12 x 8 px: which clump, how far to the nearest camp, which way it bends. Null until they are unpacked
function meadow(d) {
  if (!d.tall) return null;
  const M = GRASS.got[d.id];
  if (M) return M.v ? M : null;
  const n = d.tall.cols * d.tall.rows, zipped = Uint8Array.from(atob(d.tall.data), c => c.charCodeAt(0));
  GRASS.got[d.id] = { };
  if (typeof DecompressionStream === 'undefined') return null;
  new Response(new Blob([zipped]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer().then(b => {
    const a = new Uint8Array(b);
    GRASS.got[d.id] = { v: a.subarray(0, n), phase: a.subarray(n, 2 * n), way: a.subarray(2 * n), cols: d.tall.cols, rows: d.tall.rows };
  });
  return null;
}
// which way the wind blows there: to the nearest camp
function windAt(M, x, y) {
  const c = Math.max(5, Math.min(M.cols - 6, Math.floor(x / 12))), r = Math.max(7, Math.min(M.rows - 8, Math.floor(y / 8))), p = (i, j) => M.phase[(r + j) * M.cols + c + i];
  const turn = v => ((v + 384) & 255) - 128, dx = turn(p(-4, 0) - p(4, 0)), dy = turn(p(0, -6) - p(0, 6)), n = Math.hypot(dx, dy);
  return n < 1 ? [0.8, 0] : [dx / n, dy / n];
}
// somebody left it so many s ago: it springs back, past where it stood, and settles. And how it lies where he stood: 2 flat, 1 half up again, 0 it stands
const springs = a => Math.exp(-3.6 * a) * Math.cos(16.3 * a), lies = a => a < 0.2 ? 2 : a < 0.45 ? 1 : 0;
// who stands or stood in it: [x, y, how far it still leans from him, how it lies there]
function grassSteps(t, walkers) {
  const m = cam.mouse;
  if (m && !cam.drag) { const x = m[0] + cam.x, y = m[1] + cam.y, l = GRASS.steps[0]; if (!l || Math.hypot(l[0] - x, l[1] - y) > 5) GRASS.steps.unshift([x, y, t]); else l[2] = t; }
  while (GRASS.steps.length > 18 || (GRASS.steps.length && t - GRASS.steps[GRASS.steps.length - 1][2] > 1200)) GRASS.steps.pop();
  return [...walkers.map(o => [o.x, o.y, 1, 2]), ...GRASS.steps.map(([x, y, at]) => [x, y, springs((t - at) / 1000), lies((t - at) / 1000)])];
}
// how far a flower there leans by now, and how low it is trodden (as Meadow._bends does in the game)
function bends(x, y) {
  let lean = 0, low = 0;
  for (const [sx, sy, on, how] of GRASS.near || []) {
    const dx = x - sx, dy = y - sy; if (Math.abs(dx) >= 21 || dy <= -10 || dy >= 14) continue;
    lean += (dx > 0 ? 6 : -6) * (1 - Math.abs(dx) / 25) * on; if (Math.abs(dx) < 9 && dy > -6 && dy < 5) low = Math.max(low, how);
  }
  return [Math.round(Math.max(-6, Math.min(6, lean))), low];
}
// one row of it, from the left to the right of the view
function grassRow(g, d, M, r, t, snow, blow, steps) {
  const F = d.tall, im = img(F.sheet); if (!ready(im)) return;
  const [cx, cy] = camAt(), [w, h] = F.size, T0 = t / 1000, base = r * 8 + 8, near = steps.filter(s => Math.abs(s[1] - base + 2) < 12), half = im.naturalHeight / 2, all = M.cols;
  for (let c = Math.max(0, Math.floor((cx - 24) / 12)), end = Math.min(all, Math.ceil((cx + VW + 24) / 12)); c < end; c++) {
    const i = r * all + c, v = M.v[i]; if (!v) continue;
    const k = (Math.imul(c, 73856093) ^ Math.imul(r, 19349663)) & 0x7fffffff, x = c * 12 + 6 + (r & 1) * 6 + k % 7 - 3, y = base + (k >> 3) % 5 - 2;
    const T = Math.floor(T0 * 12 + (k % 7) / 7) / 12, p = M.phase[i] / 256 + T * 0.215, n = Math.floor(p);
    let e = Math.max(0, 1 - Math.abs(p - n - 0.5) / 0.17); e = e * e * (3 - 2 * e) * (0.55 + 0.45 * Math.sin(x * 0.012 + y * 0.017 + n * 2.4));
    let lean = (Math.sin(T * 1.7 + x * 0.045 + y * 0.03) + 0.5 * Math.sin(T * 2.9 + x * 0.11) + e * 5.4 * (M.way[i] - 128) / 127) * blow, down = 0;
    for (const [sx, sy, on, how] of near) {
      const dx = x - sx, dy = y - sy;
      if (Math.abs(dx) < 7 && dy > -5 && dy < 4) down = Math.max(down, how);
      else if (Math.abs(dx) < 10 && dy > -7 && dy < 8) down = Math.max(down, Math.min(1, how));
      if (Math.abs(dx) < 19 && dy > -9 && dy < 11) lean += (dx > 0 ? 5 : -5) * (1 - Math.abs(dx) / 23) * on;
    }
    const pose = down > 1 ? F.flat : down ? F.half : F.rest + Math.max(-F.most, Math.min(F.most, Math.round(lean)));
    g.drawImage(im, pose * w, ((v - 1) * F.cuts + (k >> 6) % F.cuts) * h + (snow ? half : 0), w, h, x - w / 2 - cx, y - h + 1 - cy, w, h);
  }
}
// all rows that can be seen, each on its base line, for the picture's order
function grassRows(d, t, sky, walkers) {
  const M = meadow(d); if (!M) return [];
  const cy = camAt()[1], steps = GRASS.near = grassSteps(t, walkers), got = [];
  for (let r = Math.max(0, Math.floor((cy - 8) / 8)); r < Math.min(M.rows, (cy + VH + 24) / 8); r++) got.push([r * 8 + 8, { grass: g => grassRow(g, d, M, r, t, sky === 'snow', GUST[sky] || 1, steps) }]);
  return got;
}
// what floats in the air goes with the wind: how far it has been carried by now
function drift(d, t) {
  const M = meadow(d), dt = Math.min(50, t - GRASS.last) / 1000, w = GRASS.wind || (GRASS.wind = [0.8, -0.3]), to = M ? windAt(M, cam.x + VW / 2, cam.y + VH / 2) : w;
  GRASS.last = t;
  for (const i of [0, 1]) { w[i] += (to[i] - w[i]) * Math.min(1, dt * 1.5); GRASS.drift[i] += w[i] * 21 * dt; }
  return GRASS.drift;
}
