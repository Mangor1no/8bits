// Sanctuary Bell (Knight): a great bell made of light standing on the floor. A loop: light runs round the
// band of runes at its lip, a highlight breathes down its shoulder, the clapper glows, motes lift off the crown.
// The game drops it from the sky and shakes it when it rings.
import { fit, rand, TAU, WHITE } from "../../core/index.js";
import { GOLD } from "./_pal.js";
export const meta = { name: "Dawn bell", desc: "A great bell of gold light standing on the floor, runes running round its lip.",
  tags: ["holy", "8bits"], size: [76, 78], origin: [38, 70], duration: 1.6, loop: true, fps: 30, bg: "ground",
  options: { palette: GOLD, seed: 4 } };
const H = 42, LIP = 21;                 // a big, heavy bell: as wide at the lip as it is tall to the crown
// half-width at a height above the lip's floor: a flared lip, near-straight sides, a round crown
function half(h) {
  if (h < 2) return LIP - h * 0.8;
  if (h < 8) return 19.4 - 3.6 * Math.sin(((h - 2) / 6) * Math.PI / 2);
  if (h < 28) return 15.8 - (h - 8) * 0.07;
  return 14.4 * Math.sqrt(Math.max(0, 1 - ((h - 28) / 14) ** 2));
}
export function drawBack(p, t, o) {
  const C = fit(o.palette, 8), u = t / meta.duration;
  p.glow(0, -H / 2, 50, C[4], 0.4 + 0.08 * Math.sin(u * TAU));
}
export function draw(p, t, o) {
  const C = fit(o.palette, 8), u = t / meta.duration;
  const breathe = 0.5 + 0.5 * Math.sin(u * TAU);
  // the hanging loop on the crown
  for (const [x, y] of [[-2, 0], [-2, 1], [-1, 2], [0, 2], [1, 2], [2, 1], [2, 0], [-1, -1], [0, -1], [1, -1]]) p.px(x, -H - 2 - y, C[6]);
  for (let h = 0; h <= H; h++) {
    const w = half(h);
    if (w <= 0) continue;
    for (let x = -Math.floor(w); x <= Math.floor(w); x++) {
      const k = x / w, rim = Math.abs(x) > w - 1.2 || h >= H - 0.5 || h === 0;
      if (rim) { p.px(x, -h, h > H * 0.5 || k < -0.3 ? WHITE : C[6]); continue; }
      // lit from the upper left: a bright shoulder, a band of light down the left, darker right
      const shine = Math.abs(k + 0.45) < 0.12 ? 0.85 : 0;
      const tone = k < -0.2 ? C[6] : k < 0.35 ? C[5] : C[4];
      p.blend(x, -h, shine ? WHITE : tone, shine ? 0.55 + 0.3 * breathe : 0.3 + 0.25 * (1 - Math.abs(k)) + 0.1 * (h / H));
    }
  }
  // the band of runes above the lip: light running round it
  for (let x = -LIP + 3; x <= LIP - 3; x++) {
    const run = ((x + LIP) / (2 * LIP) - u + 2) % 1;
    p.px(x, -5, run < 0.15 ? WHITE : x % 3 ? C[5] : C[6]);
    if (x % 3 === 0) p.px(x, -6, run < 0.25 ? WHITE : C[5]);
  }
  // the clapper, glowing under the lip
  for (let x = -2; x <= 2; x++) p.px(x, -1, Math.abs(x) < 2 ? WHITE : C[6]); for (let x = -1; x <= 1; x++) p.px(x, -2, C[6]);
  p.glow(0, -2, 10, WHITE, 0.4 + 0.3 * breathe);
  // motes lifting off the crown, seamless
  for (let i = 0; i < 7; i++) {
    const k = (u * 2 + i / 7) % 1, x = (rand(i, 3) - 0.5) * 24, y = -H - k * 22;
    p.dot(x + Math.sin((k + i) * TAU) * 2, y, k < 0.5 ? WHITE : C[6], 1 - k);
  }
  p.glowLine(0, -2, 0, -H, 22, C[5], 0.25 + 0.15 * breathe);
}
