// A bank of storm cloud as one hangs over the top of the picture: great and small heaps, each lit from below by the lightning in it, dark at the top.
import { clamp, fit, h01, VOLT } from "./_volt.js";
export const W = 270, H = 62;
/** lobes: [x, y of its middle, how wide it is, how high], the last ones in front; tones: from the dark of its top to the light along its lower edge; base: how far down it is one mass. */
export function bank({ name, lobes, tones, base, seed }) {
  const meta = { name, desc: "It goes on where it ends.", tags: ["sky", "loop", "8bits"], size: [W, H], origin: [0, 0], duration: 0.1, loop: true, fps: 30, exportFps: 10, bg: "night", cues: {}, options: { palette: VOLT } };
  const T = fit(tones, tones.length), at = (x, y) => {
    let v = y < base ? 0.2 + (0.5 * y) / base : -1;
    for (const [cx, cy, rx, ry] of lobes) {
      let dx = (((x - cx) % W) + W) % W; if (dx > W / 2) dx -= W;
      const a = Math.atan2(y - cy, dx), puffs = Math.max(3, Math.round(rx / 3.4)), wob = 0.86 + 0.15 * Math.abs(Math.sin((a * puffs) / 2 + cx)) + 0.05 * Math.sin(a * 2 + cy + seed), q = Math.hypot(dx / rx, (y - cy) / ry) / wob; if (q > 1) continue;          // (its edge is a row of puffs)
      const low = (y - cy) / ry - 0.32 * (dx / rx); v = clamp(0.24 + 0.012 * (cy - 14) + 0.36 * low + 0.46 * q ** 6 * clamp(low + 0.35) + 0.07 * (h01(Math.floor(x / 3) * 3.1 + Math.floor(y / 2) * 7.7 + seed) - 0.5));
    }
    return v;
  };
  return { meta, draw() {}, drawBack(p) { for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const v = at(x, y); if (v >= 0) p.px(x, y, T[Math.min(T.length - 1, Math.floor(v * T.length))]); } } };
}
