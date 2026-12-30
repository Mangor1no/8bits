// The Long Night's drummer beats, and the ground is the drum's skin: a ring runs out from him, and whatever lies there jumps, as sand does on a drum.
import { rung, GROUND } from "./_hush.js";
import { flash, broken, clods, throwsUp, fumes, ringOf, crack, fit, clamp, smooth, ease, Particles, Lights, P, Rng, TAU, DUSK, SMOKE, SPARKS } from "./_book.js";
export const GRIT = ["#1c1430", "#37284e", "#5a4672", "#8a7298", "#c4aec2"];                     // what lies about on the ground, in the last of the day
/** One beat, R px wide on the ground. hard: the one that he lays all of himself in. */
export function beat(w) {
  const { R: far, hard = 0 } = w, wide = Math.ceil((far + 22) * 2), LONG = 0.6 + hard * 0.1;
  const meta = { name: w.name, desc: w.desc, tags: ["ground", "impact", "8bits"], size: [wide, Math.ceil(wide * 0.76)], origin: [wide / 2, Math.ceil(wide * 0.44)], duration: LONG, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: DUSK, seed: w.seed } };
  const create = (o) => {
    const C = fit(o.palette, 7), S = fit(GRIT, 5), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 40, sparks: SPARKS }), lights = new Lights();
    lights.add(0, -4, far * 0.9, C[3], 0.6 + hard * 0.2, 0.24);
    const speed = 0.17, when = (d) => speed * (d / far) ** 1.5;                                     // s: the ring is there
    const grit = Array.from({ length: Math.round(far * 1.15) }, (_, i) => { const d = far * Math.sqrt((i + 0.5) / (far * 1.15)) * R.range(0.94, 1.02), a = i * 2.39996 + R.range(-0.2, 0.2); return { x: Math.cos(a) * d, y: Math.sin(a) * d * GROUND, t0: when(d), v: R.range(62, 108) * (1 + hard * 0.35) * (1 - d / far * 0.3), s: 0.7 + 1.5 * R.range(0, 1) ** 2 }; });
    const lines = hard ? Array.from({ length: 7 }, (_, i) => { const a = ((i + 0.5) / 7) * TAU + R.range(-0.2, 0.2); return crack(R, Math.cos(a) * 11, Math.sin(a) * 7, Math.cos(a), Math.sin(a) * GROUND, R.range(19, 33), 6, 0.6); }) : [], low = ringOf(R, 14 + hard * 6, far * 0.62, far * 0.24, { t0: 0.1, big: 0.8 + hard * 0.2 });
    for (let i = 0; i < 16 + hard * 12; i++) { const a = R.range(0, TAU), v = R.range(90, 200) * (1 + hard * 0.2); ps.spawn(P.SPARK, Math.cos(a) * 9, Math.sin(a) * 5 - 2, Math.cos(a) * v, Math.sin(a) * v * 0.55 - R.range(10, 70), R.range(0.12, 0.3)); }
    let t = 0;
    const jumps = (p, half) => { for (const g of grit) { if ((g.y < 0 ? -1 : 1) !== half) continue; const u = t - g.t0; if (u <= 0) continue; const air = g.v * 2 / 700, z = u < air ? g.v * u - 350 * u * u : 0, gone = u - air; if (gone > 0.1) continue; const s = g.s * (gone > 0 ? 1 - gone / 0.1 : 1); if (s < 0.5) continue;
      const hot = u < 0.07; for (let j = -Math.round(s); j <= Math.round(s); j++) for (let i = -Math.round(s); i <= Math.round(s); i++) if ((i * i + j * j * 1.5) <= s * s * 1.1) p.px(g.x + i, g.y - z + j, hot ? C[j < 0 ? 5 : 4] : S[clamp(Math.round(2.6 - j * 1.2 - i * 0.6), 0, 4)]); if (z > 4) p.px(g.x, g.y, S[0]); } };
    return {
      update(dt) { t += dt; ps.update(dt); lights.update(dt); },
      drawBack(p) {
        fumes(p, low, t, C, { S: SMOKE, seed: 8, hot: 0.001 });
        const run = ease.outExpo(clamp(t / 0.08)), gone = smooth(0.34, 0.64, t), hot = 1 - smooth(0.05, 0.36, t);
        for (const pts of lines) for (let i = 1, n = pts.length - 1; i <= n; i++) { const q = i / n; if (q > run + 0.02 || q < gone * 1.05) continue; const [a, b] = pts[i - 1], [c, d] = pts[i]; p.line(a, b, c, d, S[0]); p.line(a, b - 1, c, d - 1, C[clamp(Math.round(5.6 * hot + 1.2 - q * 1.6), 1, 6)]); if (q < 0.4) p.line(a, b + 1, c, d + 1, S[0]); }
        for (const [late, th, heat] of [[0, 6 + hard * 2, 6.6], [0.07, 3, 5], [0.14, 1.6, 3.8]]) { const u = (t - late) / 0.3; if (u <= 0 || u >= 1) continue; const r = Math.min(far - 1, 10 + (far - 11) * clamp((t - late) / speed) ** (1 / 1.5)) - late * 60; rung(p, r, Math.max(1, th * (1 - u * 0.9)), C, heat - u * 4.2, broken(u, 7 + late * 40, 0.55)); }
        jumps(p, -1); ps.draw(p, "back");
      },
      draw(p) { const u = t / 0.1; if (u < 1) flash(p, 0, -1, (17 + hard * 9) * (1 - u * 0.5), 9, C, 3, 6 - u * 2, 0.5); jumps(p, 1); ps.draw(p, "front"); lights.draw(p); },
    };
  };
  return { meta, create };
}
export { rung, GROUND, broken, clods, throwsUp, fit, clamp, smooth, ease, Particles, Lights, P, Rng, TAU, DUSK, SPARKS };
