// The Assassin's shadow: he falls into it, and comes up out of it somewhere else.
import { Particles, Lights, P, PF, Rng, fit, clamp, smooth, ease, TAU, LIE, WARM, flame, scratch, loop, h01, SHADE, RED } from "./_fox.js";

/** in: it closes over him, and leaves three quick cuts for whoever stood too near; out: it opens, and throws its fire off. */
export function shade(w) {
  const meta = { name: w.name, desc: w.desc, tags: ["fire", "shadow", "8bits"], size: [112, 96], origin: [56, 66], duration: w.duration ?? 0.42, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: SHADE, deg: 0, seed: w.seed ?? 1 } };
  function create(o) {
    const C = fit(o.palette, 7), B = fit(RED, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 30, sparks: WARM }), lights = new Lights(), out = !!w.out, dur = meta.duration;
    lights.add(0, -12, 26, C[5], 0.42, 0.24);
    const n = 9, fires = Array.from({ length: n }, (_, i) => { const a = (i / n) * TAU + 0.35, r = 10 + 4 * h01(i + 2); return { a, x: Math.cos(a) * r, y: Math.sin(a) * r * LIE, h: (17 + 10 * h01(i + 11)) * (out ? 0.8 : 1), w: 3.2 + 1.4 * h01(i + 21), t0: 0.03 * h01(i + 31), life: 0.2 + 0.1 * h01(i + 41), i }; }).sort((p, q) => p.y - q.y);
    for (let i = 0; i < 16; i++) { const a = R.range(0, TAU), v = R.range(20, 80), r = out ? 4 : R.range(10, 20); ps.spawn(P.EMBER, Math.cos(a) * r, -R.range(4, 22) + Math.sin(a) * 4, Math.cos(a) * v * (out ? 1 : -0.4), Math.sin(a) * v * 0.5 - R.range(12, 50), R.range(0.2, 0.42), C[R.int(4, 6)]); }
    for (let i = 0; i < 9; i++) { const a = R.range(0, TAU), v = R.range(10, 46); ps.spawn(P.MOTE, Math.cos(a) * 8, -R.range(4, 20), Math.cos(a) * v, -R.range(6, 34), R.range(0.24, 0.42), C[R.int(1, 3)]); }
    const cuts = [[[-19, 5], [17, -9], 4.4, 0.03], [[18, 7], [-16, -11], 4.4, 0.065], [[-13, -13], [16, 11], 3.8, 0.1]];
    let t = 0;
    return {
      update(dt) { t += dt; ps.update(dt); lights.update(dt); },
      drawBack(p) {
        const u = clamp(t / dur), r = 17 * (out ? ease.outExpo(clamp(t / 0.1)) : ease.outExpo(clamp(t / 0.05))) * (1 - smooth(out ? 0.3 : 0.35, out ? 0.8 : 0.9, u));       // the hole that his shadow is
        if (r > 1) {
          for (let y = -Math.ceil(r * LIE); y <= Math.ceil(r * LIE); y++) for (let x = -Math.ceil(r); x <= Math.ceil(r); x++) {
            const d = Math.hypot(x / r, y / (r * LIE)); if (d <= 1.03) p.px(x, y, C[d > 0.9 ? 5 : d > 0.72 ? 3 : d > 0.45 ? 1 : 0]);
          }
          p.glow(0, 0, r + 8, C[5], 0.3 * (1 - u));
        }
        for (const q of fires) if (q.y < 0) burn(p, q);
        ps.draw(p, "back");
      },
      draw(p) {
        for (const q of fires) if (q.y >= 0) burn(p, q);
        if (!out) for (const [a, b, wide, t0] of cuts) { const v = t - t0, gone = clamp((v - 0.06) / 0.1) ** 1.5; if (v > 0 && gone < 1) scratch(p, a[0], a[1] - 13, b[0], b[1] - 13, wide, wide * 0.5, ease.outExpo(clamp(v / 0.035)), gone, B, 6 - clamp((v - 0.05) / 0.1) * 2.6); }
        else { const u = t / 0.24; if (u < 1) loop(p, (a, r) => [Math.cos(a) * r, Math.sin(a) * r * LIE], 8 + 18 * ease.outExpo(u), Math.max(1, 3 * (1 - u)), C, 6 - u * 4, (a) => u < 0.35 || Math.sin(a * 5 + 1) > u * 3 - 1.8); }
        ps.draw(p, "front"); lights.draw(p);
      },
    };
    function burn(p, q) {
      const u = (t - q.t0) / q.life; if (u <= 0 || u >= 0.84) return;
      const k = out ? 1 + 0.9 * ease.outExpo(u) : 1 - 0.55 * smooth(0.2, 1, u), lean = (out ? 9 : -10) * Math.cos(q.a) * (0.3 + u);      // it leans over him, or away from him
      flame(p, q.x * k, q.y * k, q.h * ease.outBack(clamp(u / 0.22)) * (1 - smooth(0.4, 1, u) * 0.9), q.w * (1 - u * 0.6), t, C, 5.6 - u * 2.2, q.i, lean);
      p.glow(q.x * k, q.y * k - 5, 9, C[5], 0.16 * (1 - u));
    }
  }
  return { meta, create };
}
