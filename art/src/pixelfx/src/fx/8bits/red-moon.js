// Pack Hunt: a red moon comes up, and against it Ashfang lifts his head and howls; the foxes come at his call. (One of his ears is torn.) It all stands behind whoever is on the field.
import { Particles, P, Rng, fit, clamp, smooth, ease, TAU, flame, h01, loop, WARM, FOX, RED } from "./_fox.js";

export const meta = { name: "Pack Hunt, the red moon", desc: "A red moon rises; before it a wolf throws back his head and howls.", tags: ["fire", "moon", "8bits"], size: [176, 132], origin: [88, 104], duration: 3.5, loop: false, fps: 30, exportFps: 12, bg: "ground", cues: { howl: 0.42 }, options: { palette: FOX, deg: 0, seed: 97 } };
const R0 = 29, UP = 46;                             // the moon's radius, and how high its middle stands
// his outline, point by point, in pixels from the middle of his neck's foot, y up: he looks, he lifts it, he howls
const LOOKS = [[20, 22.5], [19.4, 24.6], [13, 26.4], [9, 28.6], [6.5, 31], [5, 32], [4.4, 39.4], [2.6, 36.6], [1.4, 37], [0.8, 34.4], [-0.6, 33.6], [-3.6, 38.4], [-4.8, 31], [-7, 28], [-11.6, 25.8], [-9.4, 23.4], [-15, 19.6], [-12, 18.2], [-18, 12.6], [-14.6, 11.8], [-20.6, 5], [-17, 4.4], [-22, -3], [14, -3], [16, 2], [12.6, 5], [15.6, 8], [11.4, 11], [13.4, 14], [9.4, 16], [8.6, 18.4], [11, 19.2], [17, 19], [19.6, 20.4]];
const LIFTS = [[20, 33.6], [18.6, 36], [12, 33.8], [8.4, 33.8], [5, 34.4], [3.2, 34.4], [-4.8, 40.6], [-3.2, 37], [-4.6, 36.6], [-1.8, 31.6], [-5.6, 28.6], [-11.2, 27], [-8.8, 24.4], [-14.4, 20.6], [-11.2, 18.8], [-17.2, 14], [-13.4, 12.6], [-19.8, 6], [-15.8, 5.6], [-21.6, -3], [14, -3], [16, 3], [12.6, 6], [15.6, 9], [11.8, 12], [13.8, 15], [10, 17.4], [10.8, 20.4], [9, 23], [12, 25.4], [17.6, 29.4], [18.8, 31.2], [13.6, 29.8]];
const HOWLS = [[16, 45.4], [13.2, 45.8], [9.2, 39.4], [6.2, 34.6], [3.4, 33.4], [0.4, 32.4], [-1, 32.6], [-9.6, 37], [-6.4, 34], [-7.6, 33], [-4.4, 29], [-6.4, 27.2], [-11.8, 26.2], [-8.8, 23.6], [-14.6, 20.8], [-11.2, 18.4], [-17.4, 14.4], [-13.4, 12.6], [-20, 7], [-15.6, 6], [-22, -3], [14, -3], [16, 3], [12.6, 6], [16, 9.4], [12, 12.4], [14.6, 15.6], [10.4, 17.6], [12, 20.8], [8.8, 22.6], [9.2, 25.2], [11, 27.6], [14.6, 31.4], [18, 36.2], [19, 39.4], [17, 39], [13.6, 35], [11.8, 33.8], [13.6, 38.2], [16.8, 43.4]];
const EYE = [[9.4, 27.4], [8.2, 32], [5.2, 32]], TUFTS = [[-3, 24, -9, 18], [1, 21, -5, 13], [-7, 15, -12, 8], [4, 17, 1, 8], [-1, 11, -6, 3], [8, 13, 7, 5], [-10, 7, -14, 0]];
// how far (x, y) is from the outline, and whether it lies in it
function within(pts, x, y) {
  let inside = false, near = 1e9;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const [x1, y1] = pts[i], [x0, y0] = pts[j];
    if (y1 > y !== y0 > y && x < ((x0 - x1) * (y - y1)) / (y0 - y1) + x1) inside = !inside;
    const dx = x1 - x0, dy = y1 - y0, q = clamp(((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy || 1)), d = Math.hypot(x - x0 - q * dx, y - y0 - q * dy);
    if (d < near) near = d;
  }
  return [inside, near];
}
const CRATERS = [[-11, 9, 6.4, 5], [9, 14, 4.2, 3.2], [15, 0, 5, 4.4], [-18, -6, 4, 4.6], [-3, 20, 3, 2.2], [3, 2, 3.4, 2.8], [-9, -13, 4.6, 3.4]];
const TONES = ["#1a0a18", "#4e0a1a", "#76121e", "#a01c26", "#c62c2c", "#e2483a", "#fa7a58"], FUR = ["#0e0612", "#1e0d24", "#3a1a34", "#ff8f5a", "#a8323a", "#ffffff", "#ffd890"];
export function create(o) {
  const SKY = fit(TONES, 7), [line, body, fur, edge, side, white, warm] = fit(FUR, 7), WOLF = { line, body, fur, edge, side }, C = fit(o.palette, 7), rng = new Rng(o.seed), ps = new Particles({ rng, ground: () => 60, sparks: WARM }), HOWL = meta.cues.howl, END = meta.duration;
  let t = 0, shed = 0;
  return {
    update(dt) {
      t += dt; shed += dt;
      while (shed > 0.05 && t < END - 0.7) { shed -= 0.05; ps.spawn(P.EMBER, rng.range(-30, 30), rng.range(-6, 2), rng.range(-8, 8), -rng.range(20, 60), rng.range(0.5, 1), C[rng.int(3, 5)]); }
      ps.update(dt);
    },
    drawBack(p) {
      const come = ease.outBack(clamp(t / 0.36)), go = smooth(END - 0.5, END - 0.05, t), cy = -UP + 26 * (1 - come) + 20 * go, r = R0 * (0.7 + 0.3 * come) * (1 - go);
      if (r > 2) {                                  // the moon: lit from the upper left, with its craters
        for (let y = -Math.ceil(r); y <= r; y++) for (let x = -Math.ceil(r); x <= r; x++) {
          const d = Math.hypot(x, y) / r; if (d > 1.01) continue;
          const lit = (-0.62 * x - 0.72 * y) / r + 0.72 * Math.sqrt(Math.max(0, 1 - d * d)); let k = d > 0.955 ? 1 : lit > 1.0 ? 6 : lit > 0.66 ? 5 : lit > 0.2 ? 4 : lit > -0.24 ? 3 : 2;
          for (const [a, b, m, n] of CRATERS) { const q = Math.hypot((x - a) / m, (y + b) / n); if (q < 1) k = Math.max(1, k - (Math.hypot((x - a - 1) / m, (y + b - 1) / n) < 0.86 ? 1 : 2)); else if (q < 1.26 && x - a + (y + b) > 0 && d < 0.93) k = Math.min(6, k + 1); }
          p.px(x, cy + y, SKY[k]);
        }
        p.glow(0, cy, r + 26, SKY[4], 0.34 * (1 - go)); p.glow(0, cy, r + 8, SKY[5], 0.16 * (1 - go));
      }
      const rise = ease.outCubic(clamp((t - 0.12) / 0.2)) * (1 - go);          // and he before it
      if (rise > 0) {
        const who = t < HOWL - 0.09 ? 0 : t < HOWL ? 1 : t < HOWL + 1.5 ? 2 : t < HOWL + 1.6 ? 1 : 0, pts = [LOOKS, LIFTS, HOWLS][who], dy = -4 + 46 * (1 - rise) - (who === 2 ? Math.round(1.4 * Math.abs(Math.sin((t - HOWL) * 5))) : 0);
        for (let y = -3; y <= 48; y++) for (let x = -24; x <= 22; x++) {
          const Y = dy - y; if (Y > 3) continue;
          const [inside, d] = within(pts, x + 0.01, y + 0.01); if (!inside) { if (d < 0.75) p.px(x, Y, WOLF.line); continue; }
          const up = !within(pts, x - 0.7, y + 1.9)[0];          // the moon and the fire light his upper edge
          p.px(x, Y, d < 1.25 ? (up ? WOLF.edge : y < 14 ? WOLF.side : WOLF.body) : d < 2.2 && up ? WOLF.side : WOLF.body);
        }
        for (const [x0, y0, x1, y1] of TUFTS) for (let q = 0; q <= 1; q += 0.12) { const x = x0 + (x1 - x0) * q + (who - 1) * -1.2 * (y0 / 24), y = y0 + (y1 - y0) * q; if (dy - y < 3) p.px(x, dy - y, WOLF.fur); }
        const [ex, ey] = EYE[who]; if (who < 2) { p.px(ex, dy - ey, white); p.px(ex + 1, dy - ey, warm); p.glow(ex, dy - ey, 6, C[4], 0.5); } else { p.px(ex, dy - ey, WOLF.edge); p.px(ex + 1, dy - ey - 1, WOLF.edge); }
      }
      // the howl itself goes out from his mouth in rings
      for (let i = 0; i < 4; i++) { const u = (t - HOWL - i * 0.2) / 0.62; if (u <= 0 || u >= 1) continue; const [mx, my] = [17, -49]; loop(p, (a, r) => [mx + Math.cos(a) * r, my + Math.sin(a) * r * 0.9], 5 + 52 * ease.outCubic(u), Math.max(1, 3 * (1 - u)), fit(RED, 7), 6 - u * 4.4, (a) => { const w = Math.cos(a + 1.05); return w > 0.1 + u * 0.35; }); }
      // and fire stands round the foot of him
      for (let i = 0; i < 11; i++) { const x = -27 + 5.2 * i, h = (15 + 8 * h01(i + 3) - Math.abs(i - 5) * 0.9) * rise * (0.85 + 0.15 * Math.sin(t * 9 + i * 2)); flame(p, x, 3 + (i % 2) * 2, h, 4.6, t, C, 6, i); if (i % 2) p.glow(x, -4, 14, C[3], 0.2 * rise); }
      ps.draw(p);
    },
    draw() {},
  };
}
