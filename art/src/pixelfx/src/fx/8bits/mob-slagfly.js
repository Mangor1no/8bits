// A glob of slag in the air: its crust turns over and over, and it burns behind.
import { fit, clamp, noise2, tongue, FORGE, SOOT } from "./_slag.js";
export const meta = { name: "Slag in the air", desc: "A glowing lump with scraps of crust on it, turning; flames stand up from it.", tags: ["fire", "8bits"], size: [28, 36], origin: [14, 22], duration: 0.5, loop: true, fps: 30, exportFps: 12, bg: "ground", cues: {}, options: { palette: FORGE, seed: 82 } };
export function create(o) {
  const C = fit(o.palette, 7); let t = 0;
  return { update(dt) { t += dt; }, draw(p) {
    const r = 5, u = t / 0.5, turn = u * 6.2832; for (const [x, h, w, k] of [[-3, 10, 5, 1], [3, 9, 5, 4], [0, 14, 6, 2.4]]) tongue(p, x, -1, h, w, u, k, C, 4.6);
    for (let y = -r - 1; y <= r + 1; y++) for (let x = -r - 1; x <= r + 1; x++) {
      const d = Math.hypot(x, y); if (d > r + 0.9) continue; if (d > r - 0.1) { p.px(x, y, C[1]); continue; }
      const z = Math.sqrt(Math.max(0, r * r - d * d)), a = Math.atan2(z, y) + turn, q = Math.hypot(z, y), n = noise2(x / 2.4 + 9, (Math.cos(a) * q) / 2.4 + 9, 3) + noise2((Math.sin(a) * q) / 2.4 + 4, x / 2.4 + 4, 7);
      p.px(x, y, n > 0.34 ? SOOT[n > 0.6 ? 0 : 1] : C[clamp(Math.round(5.6 - (d / r) * 2 + (-x - y) * 0.16), 2, 6)]);
    }
  } };
}
