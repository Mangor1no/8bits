// Where the glob burst the ground burns on, till its crust has closed.
import { fit, clamp, smooth, ease, tongue, crusted, h01, LIE, FORGE } from "./_slag.js";
const LONG = 2.5;
export const meta = { name: "Slag on the ground", desc: "Plates of crust with fire in the seams, and small flames on it; it cools, and is gone.", tags: ["ground", "fire", "8bits"], size: [60, 52], origin: [30, 34], duration: LONG, loop: false, fps: 24, exportFps: 12, bg: "ground", softEnd: false, cues: {}, options: { palette: FORGE, seed: 84 } };
export function create(o) {
  const C = fit(o.palette, 7), at = Array.from({ length: 8 }, (_, i) => { const a = i * 2.39996 + 0.8, d = 19 * Math.sqrt((i + 0.6) / 8); return [Math.cos(a) * d, Math.sin(a) * d * LIE, 8 + 6 * h01(i * 5.1), 4 + 2 * h01(i * 2.3), i]; }).sort((a, b) => a[1] - b[1]); let t = 0;
  return {
    update(dt) { t += dt; },
    drawBack(p) { crusted(p, 24 * ease.outBack(clamp(t / 0.14), 1.2), t, 1 - smooth(LONG * 0.5, LONG - 0.25, t) * 0.95, C, 5, smooth(LONG - 0.42, LONG + 0.02, t)); },
    draw(p) { const up = smooth(0, 0.16, t) * (1 - smooth(LONG * 0.62, LONG - 0.35, t)); if (up > 0.12) for (const [x, y, h, w, k] of at) tongue(p, x, y, h * up, w * (0.5 + 0.5 * up), t * 1.5 + k * 0.17, k * 2.1, C, 5.2); },
  };
}
