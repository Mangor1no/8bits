// The Breaker's Blizzard: he goes round and round with the axe at full stretch, and the winter goes with him. On the ground the snow turns in
// two arms, as a storm looks from above, as far as it strikes; the light of the axe runs round at its height; over it wind and broken ice.
// One of its drawings is one eighth of his turn (the page's cbHeroPose), so the light stays at the axe. Nothing of it runs over his face.
import { fit, clamp, TAU, LIE, FROSTED, splinter } from "./_lio.js";
export const TURN = 8, FPS = 25;                    // so many drawings to a turn of his; two of them are the loop
const h01 = (n) => { const x = Math.sin(n * 91.7 + 17.3) * 43758.5453; return x - Math.floor(x); };
const LEAD = 1.05;                                  // how far the axe is ahead of where he looks
export function storm({ name, size, seed }) {
  const reach = size + 6, H = 58, k = size / 38;
  const meta = { name, desc: "He turns as a storm: two arms of snow on the ground, the light of the axe round him, wind and broken ice over it.", tags: ["ice", "loop", "8bits"], size: [2 * reach + 30, Math.ceil(2 * reach * LIE + H + 24)], origin: [reach + 15, Math.ceil(reach * LIE + H + 10)],
    duration: 2 * TURN / FPS, loop: true, fps: 30, exportFps: FPS, bg: "ground", cues: {}, options: { palette: FROSTED, seed } };
  const snow = (p, T, C) => {                       // the arms: driven snow in clumps, thick behind their front and thinner the further back
    for (let y = -Math.ceil(reach * LIE); y <= reach * LIE; y++) for (let x = -Math.ceil(reach); x <= reach; x++) {
      const r = Math.hypot(x, y / LIE);
      if (r < 9 || r > reach) continue;
      const a = Math.atan2(y / LIE, x) - TAU * T, q = r / reach, back = ((((q * 2.5 - a) / Math.PI) % 1) + 1) % 1;      // 0 at the front of an arm, 1 where the next one comes
      const clump = h01(Math.floor(r / 2.4) * 57 + Math.floor((((a % TAU) + TAU) % TAU) * Math.round(r / 3.2)) * 13 + seed), fine = h01(Math.round(r) * 7 + Math.floor((((a % TAU) + TAU) % TAU) * r) * 31), thick = (1 - back * 1.75) * (0.55 + 0.45 * q) * (q > 0.93 ? (1 - q) / 0.07 : 1);
      if (thick + (clump - 0.5) * 0.5 + (fine - 0.5) * 0.16 < 0.3) continue;
      p.px(x, y, C[back < 0.07 ? 6 : back < 0.16 ? 5 : thick + clump * 0.3 > 0.72 ? 5 : clump > 0.42 ? 4 : 3]);
    }
  };
  const paint = (p, t, o, half) => {
    const C = fit(o.palette, 7), T = t / meta.duration, face = (x, y) => half > 0 && Math.abs(x) < 11 && y > -34 && y < -9;
    if (half < 0) snow(p, T, C);
    const wind = (R, up, W, turns, at, span, heat) => {                 // a streak that lies round him: a hair at its end, broad and white where it runs
      const head = TAU * (T * turns) + at;
      for (let a = 0; a < span; a += 0.7 / R) {
        const v = 1 - a / span, w = W * Math.pow(v, 1.2) * (v > 0.94 ? (1 - v) / 0.06 : 1), b = head - a, s = Math.sin(b);
        if ((s < 0 ? -1 : 1) !== half || w < 0.7) continue;
        for (let z = 0; z <= w; z += 0.5) { const x = Math.cos(b) * (R - z), y = s * (R - z) * LIE - up; if (!face(x, y)) p.px(x, y, C[clamp(Math.round(heat * (0.5 + 0.5 * v) - (z / Math.max(1, w)) * 2.6 + 0.4), 1, 6)]); }
      }
    };
    wind(size * 0.96, 22, 5, 1, 0.9, 1.9, 6); wind(size * 0.86, 36, 4.4, 1, 4.1, 1.7, 5.6); wind(size * 0.72, 49, 3.6, 1, 2.2, 1.8, 5);
    if (size > 40) wind(size * 0.9, 30, 4, 1, 5.6, 1.4, 5.4);
    wind(38, 11, 14, 2, LEAD, 4.1, 6.6);            // the axe's own light
    const n = Math.round(8 * k + 2);
    for (let i = 0; i < n; i++) {                    // ice it has torn up
      const a = TAU * (T + (i + 0.6 * h01(i + seed)) / n), r = size * (0.7 + 0.36 * h01(i + 40)), up = 6 + 38 * h01(i + 77) + 3 * Math.sin(TAU * (T * 2 + h01(i + 5))), s = Math.sin(a), x = Math.cos(a) * r, y = s * r * LIE - up;
      if ((s < 0 ? -1 : 1) !== half || face(x - 4, y) || face(x + 4, y)) continue;
      splinter(p, x, y, 2.2 + 2.6 * h01(i + 12), a * 2 + i, C); p.glow(x, y, 6, C[4], 0.14);
    }
    for (let i = 0; i < 30 * k; i++) {               // and snow
      const a = TAU * (T * (i % 3 ? 1 : 2) + h01(i + 300)), r = size * (0.35 + 0.72 * h01(i + 340)), s = Math.sin(a), x = Math.cos(a) * r, y = s * r * LIE - 2 - 50 * h01(i + 390);
      if ((s < 0 ? -1 : 1) !== half || face(x, y)) continue;
      p.px(x, y, C[6]); if (i % 4 === 0) { p.px(x - 1, y, C[4]); p.px(x + 1, y, C[4]); p.px(x, y - 1, C[5]); p.px(x, y + 1, C[4]); }
    }
    if (half > 0) p.glow(0, -8, size * 0.9, C[3], 0.13);
  };
  return { meta, drawBack: (p, t, o) => paint(p, t, o, -1), draw: (p, t, o) => paint(p, t, o, 1) };
}
