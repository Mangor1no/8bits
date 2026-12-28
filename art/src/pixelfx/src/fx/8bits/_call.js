// How a fox of fox-fire comes, and how it goes out again.
import { Particles, Lights, P, Rng, fit, clamp, smooth, ease, TAU, LIE, WARM, flame, loop, h01, FOX } from "./_fox.js";

/** big: how far its fire reaches; goes: it only goes out. */
export function call(w) {
  const { big = 1, goes = false } = w, meta = { name: w.name, desc: w.desc, tags: ["fire", "fox", "8bits"], size: w.size ?? [120, 112], origin: w.origin ?? [60, 80], duration: w.duration ?? 0.7, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: FOX, deg: 0, seed: w.seed ?? 1 } };
  function create(o) {
    const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 40, sparks: WARM }), lights = new Lights(), n = goes ? 5 : Math.round(11 * big);
    lights.add(0, -10, (goes ? 18 : 40) * big, C[4], goes ? 0.3 : 0.55, goes ? 0.3 : 0.4);
    const fires = Array.from({ length: n }, (_, i) => { const a = (i / n) * TAU + 0.3, r = (goes ? 7 : 17) * big; return { a, x: Math.cos(a) * r, y: Math.sin(a) * r * LIE, h: (goes ? 11 : 24 + 10 * h01(i + 4)) * big, w: (goes ? 2.6 : 4.6 + 1.4 * h01(i + 14)) * Math.sqrt(big), t0: 0.05 * h01(i + 24), life: (goes ? 0.28 : 0.42) + 0.12 * h01(i + 34), i }; }).sort((p, q) => p.y - q.y);
    for (let i = 0; i < (goes ? 24 : 34); i++) { const a = R.range(0, TAU), r = R.range(2, goes ? 12 : 16) * big, v = R.range(8, goes ? 26 : 70); ps.spawn(i % 3 ? P.EMBER : P.SPARK, Math.cos(a) * r, Math.sin(a) * r * LIE - R.range(2, goes ? 16 : 10), Math.cos(a) * v, -R.range(26, goes ? 70 : 130), R.range(0.25, goes ? 0.5 : 0.62), C[R.int(3, 6)]); }
    let t = 0;
    const burn = (p, q) => { const u = (t - q.t0) / q.life; if (u <= 0 || u >= 0.86) return; const k = goes ? 1 : 0.6 + 0.5 * ease.outExpo(clamp(u / 0.4)); flame(p, q.x * k, q.y * k, q.h * ease.outBack(clamp(u / 0.2)) * (1 - smooth(0.35, 1, u) * 0.9), q.w * (1 - u * 0.55), t, C, 6.6 - u * 3.6, q.i, Math.cos(q.a) * 4); p.glow(q.x * k, q.y * k - 6, 13, C[3], 0.2 * (1 - u)); };
    return {
      update(dt) { t += dt; ps.update(dt); lights.update(dt); },
      drawBack(p) { for (const q of fires) if (q.y < 0) burn(p, q); ps.draw(p, "back"); },
      draw(p) {
        const u = t / 0.34;
        if (!goes && u < 1) loop(p, (a, r) => [Math.cos(a) * r, Math.sin(a) * r * LIE], 6 + 30 * big * ease.outExpo(u), Math.max(1, 4 * (1 - u)), C, 6 - u * 4, (a) => u < 0.35 || Math.sin(a * 5 + 1) > u * 3 - 1.8);
        for (const q of fires) if (q.y >= 0) burn(p, q);
        ps.draw(p, "front"); lights.draw(p);
      },
    };
  }
  return { meta, create };
}
