// Starfall: one of the Hunter's stars comes down on somebody.
import { STARS, GILT, four, streak, floorRing, broken, hanging, h01, Particles, Lights, P, Rng, fit, clamp, smooth, ease, TAU, LIE, dust } from "./_stars.js";
import { splinter } from "./_lio.js";
const HIT = 0.25, FROM = [62, -176];
export const meta = { name: "Starfall", desc: "A star with a long tail falls slanting out of the sky: a pillar of light, two rings over the ground, splinters of it fly up, and its shape stays burnt into the floor for a moment.", tags: ["impact", "star", "8bits"], size: [168, 220], origin: [84, 180], duration: 1.15, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: { hit: HIT }, options: { palette: STARS, seed: 63 } };
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: (x) => 3 + (h01(Math.round(x)) - 0.5) * 8, sparks: GILT }), lights = new Lights();
  const bits = Array.from({ length: 10 }, (_, i) => { const a = (i / 10) * TAU + 0.3 * h01(i), v = 34 + 52 * h01(i + 20); return { vx: Math.cos(a) * v, vy: Math.sin(a) * v * LIE, vz: 120 + 90 * h01(i + 40), s: 2.4 + 2.4 * h01(i + 60), w: (h01(i + 80) - 0.5) * 22, a: h01(i + 100) * TAU }; }), stars = [];
  let t = 0, down = false;
  return {
    update(dt) {
      t += dt; ps.update(dt); lights.update(dt);
      if (!down && t >= HIT) {
        down = true; lights.add(0, -10, 66, C[3], 0.95, 0.34);
        for (let i = 0; i < 44; i++) { const a = R.range(0, TAU), v = R.range(60, 270); ps.spawn(P.SPARK, 0, -4, Math.cos(a) * v, Math.sin(a) * v * 0.5 - R.range(20, 210), R.range(0.18, 0.5)); }
        for (let i = 0; i < 20; i++) { const a = R.range(0, TAU), v = R.range(10, 60); ps.spawn(P.MOTE, Math.cos(a) * 9, -6, Math.cos(a) * v, -R.range(20, 90), R.range(0.4, 0.8), C[R.int(3, 5)], R.range(0.8, 1.6)); }
        dust(R, ps, 16, 0, 1, 13, 0, 0, 4.4);
        for (let i = 0; i < 9; i++) { const a = R.range(0, TAU), r = R.range(16, 46); stars.push([Math.cos(a) * r, Math.sin(a) * r * LIE - R.range(4, 40), t + 0.06 + i * 0.03, R.range(0.3, 0.5), R.range(2, 4.4)]); }
      }
    },
    drawBack(p) {
      const v = t - HIT, k = clamp((t + 0.03) / HIT);
      if (v < 0) { floorRing(p, 0, 0, 30 - 20 * ease.outCubic(k), 1.4, C, 3 + 2 * k, (a) => Math.sin(a * 4 + t * 14) > -0.35); p.glow(0, 0, 18, C[3], 0.3 * k); return; }
      const cold = clamp((v - 0.12) / 0.6);         // its shape on the floor
      if (cold < 1) { four(p, 0, 0, 34 * ease.outExpo(clamp(v / 0.1 + 0.3)) * (1 - 0.35 * cold), C, 5 - cold * 4, 0, LIE); p.glow(0, 0, 34, C[3], 0.5 * (1 - cold)); }
      for (const [late, wide, th] of [[0, 48, 5.4], [0.07, 31, 3]]) { const u = (v - late + 0.02) / 0.36; if (u > 0 && u < 1) floorRing(p, 0, 0, 9 + wide * ease.outExpo(u), Math.max(1, th * (1 - u)), C, 6 - u * 4, broken(u, 5, 0.3, late * 20)); }
      ps.draw(p, "back");
    },
    draw(p) {
      const v = t - HIT;
      if (v < 0.03) {
        const k = clamp(t / HIT) ** 1.25, x = FROM[0] * (1 - k), y = -7 + (FROM[1] + 7) * (1 - k), L = Math.hypot(...FROM), ux = -FROM[0] / L, uy = -FROM[1] / L;
        for (const [s, l] of [[-3, 46], [3, 38]]) streak(p, x - ux * l - uy * s, y - uy * l + ux * s, x - ux * 5 - uy * s, y - uy * 5 + ux * s, 0.5, 1.6, C, 3.4);
        streak(p, x - ux * 82, y - uy * 82, x, y, 0.5, 8, C, 6.3); four(p, x, y, 12, C); p.glow(x, y, 26, C[3], 0.75); p.glow(x - ux * 26, y - uy * 26, 16, C[3], 0.35);
      } else {
        const w = 8.4 * (1 - clamp((v - 0.05) / 0.24)); // the pillar
        if (w > 0.5) { const far = 128; for (let y = -far; y <= 0; y++) { const q = -y / far, hw = (w / 2) * (1 - q * 0.5) * (y > -9 ? 1 + (9 + y) / 7 : 1); for (let x = -Math.ceil(hw); x <= Math.ceil(hw); x++) { const d = Math.abs(x) / Math.max(0.6, hw); if (d > 1) continue; if (q > 0.45 && h01(y * 3 + x * 17 + Math.floor(v * 24)) < (q - 0.45) * 1.8) continue; p.px(x, y, C[clamp(Math.round(6 - d * 2.2 - q * 1.6), 2, 6)]); } } p.glowLine(0, 0, 0, -86, 15, C[3], 0.5 * (w / 8.4)); }
        if (v < 0.2) { const l = 32 * ease.outBack(clamp((v + 0.02) / 0.05)) * (1 - v / 0.2); four(p, 0, -7, l * 0.68, C, 4, Math.PI / 4, 1); four(p, 0, -7, l, C); }
        for (const b of bits) { const z = 5 + b.vz * v - 330 * v * v; if (z < 0 || v > 0.8) continue; splinter(p, b.vx * v, b.vy * v - z, b.s * (1 - v), b.a + b.w * v, C); }
      }
      hanging(p, stars, t, C); ps.draw(p, "front"); lights.draw(p);
    },
  };
}
