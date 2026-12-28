// Hawk Eye: he stepped out of a blow at the last moment, and for a blink he sees everything. The eye of a hawk opens over the one who struck.
import { STARS, four, Particles, Lights, P, Rng, fit, sparkle, clamp, smooth, ease, TAU, GILT } from "./_stars.js";
const GOLD = ["#5a2c08", "#a8620e", "#eaa21e", "#ffd45a", "#fff0b0"], W = 25;
export const meta = { name: "Hawk Eye", desc: "Four points close in, an eye opens, its golden iris narrows on them, and it is gone.", tags: ["star", "8bits"], size: [116, 96], origin: [58, 48], duration: 0.66, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: { sees: 0.12 }, options: { palette: STARS, seed: 41 } };
export function create(o) {
  const C = fit(o.palette, 7), G = fit(GOLD, 5), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 60, sparks: GILT }), lights = new Lights();
  let t = 0, seen = false;
  return {
    update(dt) {
      t += dt; ps.update(dt); lights.update(dt);
      if (!seen && t > 0.12) { seen = true; lights.add(0, 0, 36, C[3], 0.6, 0.3); for (let i = 0; i < 14; i++) { const s = i % 2 ? 1 : -1, v = R.range(60, 210); ps.spawn(P.SPARK, s * W, 0, s * v, R.range(-26, 26), R.range(0.12, 0.3)); } }
    },
    draw(p) {
      const open = ease.outBack(clamp((t - 0.03) / 0.09)) * (1 - ease.inCubic(clamp((t - 0.42) / 0.1))), gone = clamp((t - 0.5) / 0.14), H = 11 * open;
      const near = ease.outCubic(clamp(t / 0.16)), q = 58 - 26 * near;      // the four points that close in
      if (gone < 1) for (const [sx, sy] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) { const x = sx * q * 0.82, y = sy * q * 0.56, l = 7 * (1 - gone); for (let k = 0; k < l; k++) { p.px(x + sx * k, y, C[k < 3 ? 6 : 4]); p.px(x, y + sy * k * 0.7, C[k < 3 ? 6 : 4]); } p.px(x + sx, y + sy, C[3]); }
      if (H < 0.6) { const w = W * (1 - gone); if (t > 0.02 && gone < 1) { for (let x = -w; x <= w; x++) p.px(x, 0, C[Math.abs(x) < w * 0.5 ? 6 : 4]); p.glow(0, 0, 18, C[3], 0.4 * (1 - gone)); } ps.draw(p); lights.draw(p); return; }
      const lid = (x, up) => { const k = x / W, s = up ? 1 : 0.78; return H * s * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(k + (up ? 0.1 : -0.12) * (1 - k * k)), 1.9)), 0.86); };          // the upper lid is higher, and its corner drawn down as a hawk's is
      const iris = 8.6 - 1.9 * ease.outBack(clamp((t - 0.14) / 0.1)), ix = 0;
      for (let x = -W; x <= W; x++) for (let y = -Math.ceil(H) - 2; y <= Math.ceil(H) + 1; y++) {
        const top = -lid(x, true), low = lid(x, false), X = x + 0.01, Y = y + 0.01;
        if (Y < top - 1.7 || Y > low + 1.1) continue;
        if (Y < top) { p.px(x, y, C[Y < top - 0.8 ? 6 : 5]); continue; } if (Y > low) { p.px(x, y, C[4]); continue; }
        const d = Math.hypot(X - ix, Y); let c = C[Y < top + 2.2 ? 0 : 1];
        if (d < iris) { const ray = Math.sin(Math.atan2(Y, X - ix) * 9) * 0.5; c = d > iris - 1.2 ? G[0] : G[d > iris * 0.72 ? 1 : d > iris * 0.5 + ray ? 2 : 3]; if (Y < top + 2.2) c = G[1]; if (d < iris * 0.42) c = C[0]; }
        p.px(x, y, c);
      }
      four(p, ix, 0, 11 * Math.max(0, 1 - Math.abs(t - 0.19) / 0.07), C, 6, 0, 1.1); if (H > 7) for (const [x, y] of [[2, -3], [3, -3], [2, -2]]) p.px(ix + x, y, C[6]);          // (a hawk's pupil is round and black, with one glint)
      p.glow(0, 0, 30, C[3], 0.26 * open); p.glow(ix, 0, 12, G[2], 0.34 * open);
      ps.draw(p); lights.draw(p);
    },
  };
}
