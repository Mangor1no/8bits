// Wickhaven Stand (Knight Affinity): one pane of the wall of light, a tall shield of gold light standing on the
// floor. The game sets seven in a row and marches them. A loop: the rim breathes, a glint sweeps up the face,
// motes of light lift off its top.
import { fit, clamp, cycle, rand, TAU, WHITE } from "../../core/index.js";
import { GOLD } from "./_pal.js";
export const meta = { name: "Dawn pane", desc: "A tall shield of gold light standing on the floor, its rim breathing, motes rising.",
  tags: ["holy", "shield", "8bits"], size: [44, 62], origin: [22, 54], duration: 1.2, loop: true, fps: 30, bg: "ground",
  options: { palette: GOLD, seed: 3 } };
// the shield's outline, x half-width by height above the floor (pointed at the foot, round at the top)
const HW = 11, TOP = 32;                // broad: a wall of them stands shoulder to shoulder
// a heater shield: a point at the foot, straight sides, the top corners just rounded
const half = (h) => (h < 10 ? HW * Math.sqrt(h / 10) : h > TOP - 2 ? HW - 1.5 : HW);
export function drawBack(p, t, o) {
  const C = fit(o.palette, 8), u = t / meta.duration;
  p.glow(0, -TOP / 2, 32, C[4], 0.35 + 0.08 * Math.sin(u * TAU));
  // the light it throws on the floor
  for (let x = -13; x <= 13; x++) p.blend(x, 1, C[5], 0.25 * (1 - Math.abs(x) / 14));
}
export function draw(p, t, o) {
  const C = fit(o.palette, 8), u = t / meta.duration, breathe = 0.5 + 0.5 * Math.sin(u * TAU);
  const glint = (u * 1.4) % 1.4;          // a glint sweeping up the face, then a rest
  for (let h = 0; h <= TOP; h++) {
    const w = half(h);
    for (let x = -Math.floor(w); x <= Math.floor(w); x++) {
      const edge = Math.abs(x) > w - 1.2, rim = edge || h > TOP - 1.2;
      const g = Math.abs((h + x * 1.2) / TOP - glint);    // a thin diagonal sweep
      if (rim) p.px(x, -h, h > TOP * 0.6 ? WHITE : breathe > 0.5 ? C[6] : C[5]);
      else {
        const inner = 1 - Math.abs(x) / w;
        p.blend(x, -h, g < 0.03 ? WHITE : Math.abs(x) <= 0.5 ? C[6] : C[5], g < 0.03 ? 0.8 : 0.22 + 0.2 * inner + 0.12 * (h / TOP));
      }
    }
  }
  // the crest: a sun in the shield's face
  p.px(0, -TOP * 0.62, WHITE); for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1], [2, 0], [-2, 0], [0, 2], [0, -2]]) p.px(dx, -TOP * 0.62 + dy, Math.abs(dx) + Math.abs(dy) > 1 ? C[5] : C[6]);
  p.glow(0, -TOP * 0.62, 7, WHITE, 0.5);
  // motes lifting off it, seamless
  for (let i = 0; i < 6; i++) {
    const k = (u + i / 6) % 1, x = (rand(i, 7) - 0.5) * HW * 1.6, y = -TOP + 4 - k * 18;
    p.dot(x + Math.sin((k + i) * TAU) * 1.5, y, k < 0.5 ? WHITE : C[6], 1 - k);
  }
  p.glowLine(0, 0, 0, -TOP, 13, C[5], 0.3 + 0.15 * breathe);
}
