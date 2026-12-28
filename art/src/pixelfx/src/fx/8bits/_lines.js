// Thousand Cuts: the cuts themselves, on whoever he went by while time stood still. First they are only lines of light in the air; when time goes on they all open at once.
import { Particles, Lights, P, Rng, fit, sparkle, clamp, ease, TAU, WARM, scratch, loop, h01, RED, FOX } from "./_fox.js";

// [from, to]: pixels from the middle of the body, 14 px up it. Long and short ones, and no two alike
const CUTS = [[[-30, -13], [25, 12]], [[28, -17], [-23, 9]], [[-32, 3], [30, -4]], [[-14, -27], [17, 21]], [[19, -24], [-10, 22]], [[-26, 15], [21, -20]], [[-20, -4], [32, 7]], [[7, -28], [-4, 24]]];
const UP = 14, SIZE = { size: [128, 116], origin: [64, 72] };
const line = (p, a, b, run, c, rim) => {
  const n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1])), at = (q) => [Math.round(a[0] + (b[0] - a[0]) * q), Math.round(a[1] + (b[1] - a[1]) * q) - UP];
  for (let i = 0; i <= n * run; i++) { const q = i / n, [x, y] = at(q), mid = Math.sin(Math.PI * q); if (mid > 0.5) { p.px(x, y - 1, rim); p.px(x, y + 1, rim); } p.px(x, y, mid > 0.16 ? c : rim); }
};
export function hang() {
  const seconds = 0.4, meta = { name: "Thousand Cuts, hanging", desc: "Thin lines of light, one after the other, across whoever he went by. They stay until time goes on.", tags: ["fire", "slash", "8bits"], ...SIZE, duration: seconds, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: RED, deg: 0, seed: 91 } };
  return { meta, draw(p, t, o) {
    const C = fit(o.palette, 7);
    CUTS.forEach(([a, b], i) => {
      const v = t - i * 0.034; if (v < 0) return;
      const run = clamp((v + 0.03) / 0.06), fresh = v < 0.05;
      line(p, a, b, run, C[fresh ? 6 : 5], C[fresh ? 4 : 2]);
      if (fresh) { const q = run, x = a[0] + (b[0] - a[0]) * q, y = a[1] + (b[1] - a[1]) * q - UP; sparkle(p, x, y, 5, C[6], C[4], 0.7); }
    });
    p.glow(0, -UP, 24, C[4], 0.2);
  } };
}
export function open() {
  const seconds = 0.62, meta = { name: "Thousand Cuts", desc: "All the cuts open at once: claw marks of fire, a ring, a burst of embers.", tags: ["impact", "fire", "slash", "8bits"], ...SIZE, duration: seconds, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: { hit: 0 }, options: { palette: RED, deg: 0, seed: 92 } };
  function create(o) {
    const C = fit(o.palette, 7), F = fit(FOX, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 24, sparks: WARM }), lights = new Lights();
    lights.add(0, -UP, 46, C[4], 0.7, 0.24);
    for (let i = 0; i < 34; i++) { const a = R.range(0, TAU), v = R.range(90, 280); ps.spawn(P.SPARK, 0, -UP, Math.cos(a) * v, Math.sin(a) * v * 0.8 - R.range(0, 40), R.range(0.14, 0.36)); }
    for (let i = 0; i < 26; i++) { const a = R.range(0, TAU), v = R.range(20, 90); ps.spawn(P.EMBER, Math.cos(a) * 8, -UP + Math.sin(a) * 6, Math.cos(a) * v, Math.sin(a) * v * 0.7 - 20, R.range(0.3, 0.6), F[R.int(3, 5)]); }
    let t = 0;
    return {
      update(dt) { t += dt; ps.update(dt); lights.update(dt); },
      drawBack(p) { ps.draw(p, "back"); },
      draw(p) {
        const u = t / 0.3;
        if (u < 1) loop(p, (a, r) => [Math.cos(a) * r, -UP + Math.sin(a) * r * 0.86], 8 + 40 * ease.outExpo(u), Math.max(1, 5 * (1 - u)), C, 6 - u * 4, (a) => u < 0.3 || Math.sin(a * 5 + 0.6) > u * 3.2 - 1.9);
        CUTS.forEach(([a, b], i) => {
          const t0 = i * 0.012, v = t - t0, thin = clamp((v - 0.05) / 0.13), gone = clamp((v - 0.13) / 0.1) ** 1.4; if (gone >= 1) return;
          if (v < 0) { line(p, a, b, 1, C[5], C[2]); return; }
          const k = 1.16; scratch(p, a[0] * k, a[1] * k - UP, b[0] * k, b[1] * k - UP, 7 * (0.5 + 0.5 * ease.outBack(clamp(v / 0.04))) * (1 - 0.82 * thin), 4 * (i % 2 ? 1 : -1), 1, gone, C, 6 - thin * 1.6);          // (they close to hairs again as they cool, or they are a heap of sticks)
        });
        if (t < 0.14) { const k = t / 0.14; sparkle(p, 0, -UP, 20 * ease.outBack(clamp(t / 0.03)) * (1 - k), C[6], C[5], 0.8); }
        ps.draw(p, "front"); lights.draw(p);
      },
    };
  }
  return { meta, create };
}
