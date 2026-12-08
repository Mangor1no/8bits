// Sanctuary Bell (Knight): the sun drawn on the floor under the bell while it stands, turning slowly: a ring of
// light and rays lying flat on the ground (top-down), a pool of light in the middle. A seamless loop.
import { fit, band, TAU, WHITE } from "../../core/index.js";
import { GOLD } from "./_pal.js";
export const meta = { name: "Dawn ground", desc: "A turning sun of light drawn flat on the floor under the bell.",
  tags: ["holy", "8bits"], size: [110, 60], origin: [55, 30], duration: 3, loop: true, fps: 30, bg: "ground",
  options: { palette: GOLD, reach: 44, tilt: 0.45, rays: 12, seed: 2 } };
export function drawBack(p, t, o) {
  const C = fit(o.palette, 8), R = o.reach, SY = o.tilt, N = o.rays, u = t / meta.duration;
  const spin = (u * TAU) / N;               // one ray's step per loop: seamless
  const pulse = 0.85 + 0.15 * Math.sin(u * TAU * 2);
  band(p, 0, 0, R, SY, 1.5, 0.9 * pulse, C, () => true, false);
  band(p, 0, 0, R * 0.62, SY, 1, 0.7, C, () => true, false);
  for (let i = 0; i < N; i++) {
    const a = spin + (i * TAU) / N, ca = Math.cos(a), sa = Math.sin(a), long = i % 2 ? 0.92 : 0.72;
    for (let d = R * 0.3; d <= R * long; d += 0.5) {
      const k = (d - R * 0.3) / (R * (long - 0.3));
      p.dot(ca * d, sa * d * SY, k < 0.3 ? WHITE : k < 0.7 ? C[6] : C[5], (1 - k * 0.7) * pulse);
    }
  }
  // the runes between the rings: short ticks turning the other way
  for (let i = 0; i < 24; i++) {
    const a = -spin * 2 + (i * TAU) / 24;
    p.dot(Math.cos(a) * R * 0.8, Math.sin(a) * R * 0.8 * SY, i % 3 ? C[5] : WHITE, 0.8);
  }
  for (let y = -Math.ceil(R * 0.3 * SY); y <= R * 0.3 * SY; y++)
    for (let x = -Math.ceil(R * 0.3); x <= R * 0.3; x++)
      if ((x / (R * 0.3)) ** 2 + (y / (R * 0.3 * SY)) ** 2 <= 1) p.blend(x, y, C[6], 0.35 * pulse);
}
export function draw(p, t, o) {
  const C = fit(o.palette, 8), u = t / meta.duration;
  p.glow(0, 0, o.reach * 1.1, C[4], 0.3 + 0.08 * Math.sin(u * TAU * 2));
}
