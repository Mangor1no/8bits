// The snow shade's ball in the air: it turns over and over, and loses a little powder.
import { Particles, P, Rng, fit, clamp, noise2, SNOW, COLD } from "./_snow.js";
export const meta = { name: "Snowball", desc: "A ball of packed snow that turns as it flies.", tags: ["8bits"], size: [28, 28], origin: [14, 14], duration: 0.5, loop: true, fps: 30, exportFps: 12, bg: "ground", cues: {}, options: { palette: COLD, seed: 63 } };
export function create(o) {
  const S = fit(["#160e22", ...SNOW], 6); let t = 0;
  return { update(dt) { t += dt; }, draw(p) {
    const r = 6, turn = (t / 0.5) * 6.2832;
    for (let y = -r - 1; y <= r + 1; y++) for (let x = -r - 1; x <= r + 1; x++) {
      const d = Math.hypot(x, y); if (d > r + 0.9) continue; if (d > r - 0.1) { p.px(x, y, S[0]); continue; }
      const z = Math.sqrt(Math.max(0, r * r - d * d)), a = Math.atan2(z, y) + turn, q = Math.hypot(z, y), n = noise2(x / 2.6 + 9, (Math.cos(a) * q) / 2.6 + 9, 3) + noise2((Math.sin(a) * q) / 2.6 + 4, x / 2.6 + 4, 7);
      p.px(x, y, S[clamp(Math.round(3.5 + (-x * 0.55 - y * 0.8 + z * 0.3) / 3.6 - (n > 0.42 ? 1.5 : 0)), 1, 5)]);
    }
    for (const [i, a] of [0.4, 2.3, 4.1].entries()) { const u = (t * 4 + i * 0.35) % 1; if (u < 0.7) p.px(Math.round(Math.cos(a) * (6 + u * 7)), Math.round(Math.sin(a) * (6 + u * 7) + u * 3), S[u < 0.35 ? 5 : 3]); }
  } };
}
