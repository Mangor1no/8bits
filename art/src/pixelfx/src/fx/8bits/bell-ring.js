// Sanctuary Bell's ring (Knight): a shockwave of light racing out over the floor (top-down), notes of light
// lifting off it.
import { Particles, Lights, P, Rng, fit, band, clamp, TAU, WHITE } from "../../core/index.js";
import { GOLD } from "./_pal.js";
export const meta = { name: "Bell ring", desc: "A ring of light racing out over the floor, motes lifting off it.",
  tags: ["holy", "8bits"], size: [150, 90], origin: [75, 50], duration: 0.8, loop: false, fps: 30, bg: "ground",
  options: { palette: GOLD, reach: 56, tilt: 0.45, seed: 2 } };
export function create(o) {
  const C = fit(o.palette, 8), R = new Rng(o.seed), RE = o.reach, SY = o.tilt;
  const ps = new Particles({ rng: R, ground: () => 999, sparks: [WHITE, C[6], C[5]] }), lights = new Lights();
  let t = 0, fired = false;
  const r = () => RE * (1 - Math.pow(1 - clamp(t / 0.5), 3));
  return {
    update(dt) {
      t += dt;
      if (!fired) { fired = true; lights.add(0, -6, 60, C[5], 0.7, 0.3); }
      if (t < 0.5) for (let i = 0; i < 3; i++) { const a = R.range(0, TAU), rr = r(); ps.spawn(P.STAR, Math.cos(a) * rr, Math.sin(a) * rr * SY - 2, 0, -R.range(10, 30), R.range(0.3, 0.6), R.chance(0.5) ? WHITE : C[6], R.range(0.8, 2)); }
      ps.update(dt); lights.update(dt);
    },
    drawBack(p) { const u = clamp(t / 0.6); if (u < 1) band(p, 0, 0, r(), SY, Math.max(1.5, 6 * (1 - u)), 1 - u * u, C, (g) => Math.sin(g) < 0, t < 0.08); },
    draw(p) {
      const u = clamp(t / 0.6);
      if (u < 1) { band(p, 0, 0, r(), SY, Math.max(1.5, 6 * (1 - u)), 1 - u * u, C, (g) => Math.sin(g) >= 0, t < 0.08); p.glowRing?.(0, 0, r(), 6, C[5], 0.3 * (1 - u)); }
      ps.draw(p, "front"); lights.draw(p);
    },
  };
}
