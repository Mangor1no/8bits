// He lands from his backflip, on one hand and both feet.
import { STARS, GILT, floorRing, broken, hanging, Particles, Lights, P, Rng, fit, ease, TAU, LIE, dust } from "./_stars.js";
export const meta = { name: "Backflip, landing", desc: "A ring runs out over the ground, dust to both sides, a few stars.", tags: ["star", "8bits"], size: [92, 72], origin: [46, 46], duration: 0.42, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: STARS, seed: 45 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 60, sparks: GILT }), stars = [];
  for (const s of [-1, 1]) dust(R, ps, 8, s * 8, 1, 3, s * 62, 0, 3.6);
  for (let i = 0; i < 6; i++) { const a = R.range(0, TAU), r = R.range(15, 27); stars.push([Math.cos(a) * r, Math.sin(a) * r * LIE - 3, 0.02 + i * 0.02, R.range(0.2, 0.34), R.range(1.8, 3)]); }
  let t = 0;
  return {
    update(dt) { t += dt; ps.update(dt); },
    drawBack(p) { const u = (t + 0.02) / 0.28; if (u < 1) floorRing(p, 0, 0, 6 + 22 * ease.outExpo(u), Math.max(1, 3 * (1 - u)), C, 6 - u * 4, broken(u)); hanging(p, stars.filter((s) => s[1] < -3), t, C); ps.draw(p); },
    draw(p) { hanging(p, stars.filter((s) => s[1] >= -3), t, C); },
  };
}
