// The page wraith's own weapon is paper: pages as sharp as knives. And it strikes out what it doesn't like, as one does with a word.
import { hex } from "../../core/index.js";
import { mass, noise2, fit, clamp, smooth, ease, streak, spouts, throwsInk, flash, Particles, Lights, P, Rng, TAU, INK, VIOLET, VSPARK } from "./_book.js";
export const PAPER = ["#4a3a5c", "#a4937f", "#d6c7a4", "#f3e8cc", "#fffaea"];
const DARK = hex("#1d1230"), WROTE = hex("#6a4cc0");
/** A page that lies more or less flat in the air, turned by a (radians), flat: how much of its depth one sees. */
export function sheet(p, x, y, a, C, o = {}) {
  const { w = 5, h = 6.6, flat = 0.6, lit = 0 } = o, c = Math.cos(a), s = Math.sin(a), at = (px, py) => { const dx = px - x, dy = (py - y) / flat; return [dx * c + dy * s, -dx * s + dy * c]; }, r = h + 4;
  const on = (px, py, more = 0) => { const [u, v] = at(px, py); return Math.abs(u) <= w + more && Math.abs(v) <= h + more; };
  p.shade(x - r, y - r, x + r, y + r, (px, py) => {
    if (!on(px, py)) return on(px - 1, py) || on(px + 1, py) || on(px, py - 1) || on(px, py + 1) ? DARK : undefined;
    const [u, v] = at(px, py); if (Math.abs(Math.abs(v) - 2.2) < 0.75 && Math.abs(u) < w - 1.4) return WROTE;
    return C[clamp(Math.round(3 + lit - (py - y) * 0.16), 1, 4)];
  });
}
/** Two broad strokes of ink on the ground that cross, long px each way, wide px to either side; turn: degrees on the ground. */
export function struck(w) {
  const { long = 76, wide = 14, turn } = w, G = 0.62, LONG = 0.68;
  const meta = { name: w.name, desc: w.desc, tags: ["ground", "impact", "8bits"], size: w.size, origin: [w.size[0] / 2, Math.round(w.size[1] * 0.55)], duration: LONG, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: VIOLET, seed: w.seed } };
  const create = (o) => {
    const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 60, sparks: VSPARK }), lights = new Lights(), S = 0.062;
    const strokes = [0, 1].map((k) => { const a = ((turn + 90 * k) * Math.PI) / 180 + (k ? Math.PI : 0); return { c: Math.cos(a), s: Math.sin(a), t0: -0.012 + k * 0.042, seed: 5 + k * 9 }; });
    const wet = strokes.flatMap((k) => { const ends = spouts(R, 6, 0, { near: 20, far: 52, lo: 50, hi: 120, big: 0.8 }); for (const e of ends) { const q = R.range(0.7, 1) * long, d = R.range(-wide, wide) * 0.6; e.x = k.c * q - k.s * d; e.y = (k.s * q + k.c * d) * G; e.vx = e.vx * 0.5 + k.c * 60; e.vy = e.vy * 0.5 + k.s * 60 * G; e.t0 = k.t0 + S; e.back = e.y < 0; } return ends; });
    for (const k of strokes) { lights.add(k.c * 26, k.s * 26 * G, 34, C[3], 0.42, 0.26); lights.add(-k.c * 26, -k.s * 26 * G, 34, C[3], 0.42, 0.26); for (let i = 0; i < 9; i++) ps.spawn(P.SPARK, k.c * long * 0.9, k.s * long * 0.9 * G, k.c * R.range(60, 180) + R.range(-40, 40), k.s * R.range(60, 180) * G - R.range(0, 60), R.range(0.12, 0.3), undefined, undefined, Math.max(0, k.t0 + S * 0.8)); }
    let t = 0;
    const draw = (p, k) => {
      const u = t - k.t0; if (u <= 0) return; const head = -long + 2 * long * ease.outCubic(clamp(u / S)), hot = 1 - smooth(0.03, 0.3, u), dry = smooth(0.26, LONG - 0.02, u);
      const X = long + wide, Y = (long + wide) * G;
      p.shade(-X, -Y, X, Y, (px, py) => {
        const gx = px, gy = py / G, al = gx * k.c + gy * k.s, ac = gy * k.c - gx * k.s; if (al > head || al < -long || Math.abs(ac) > wide + 1) return;
        const q = (al + long) / (2 * long), hair = noise2(ac / 1.9, al / 34, k.seed), wet_ = noise2(al / 9, ac / 5, k.seed + 3);
        const w0 = wide * (0.62 + 0.38 * Math.sin(Math.PI * clamp(q * 0.86 + 0.16))) * (1 - dry * 0.45) * Math.sqrt(clamp(q / 0.07 + 0.1)) + hair * 1.6, d = Math.abs(ac) / w0; if (d > 1) return;
        if (q > 0.72 && hair > 0.62 - (q - 0.72) * 2.6) return;                                      // (the brush runs dry towards the end of the stroke)
        if (dry > 0 && wet_ * 0.5 + 0.5 < dry * 1.25 - (1 - d) * 0.22) return;
        const edge = 1 - d, rim = hot * 5.4 - edge * 9; if (rim > 0.6) return C[clamp(Math.round(1.6 + rim), 2, 6)];
        if (head - al < 9 && u < S * 1.4) return C[6]; return wet_ > 0.52 ? INK[3] : wet_ > 0.18 ? INK[2] : edge < 0.12 ? INK[3] : INK[edge > 0.5 ? 0 : 1];
      });
    };
    return {
      update(dt) { t += dt; ps.update(dt); lights.update(dt); },
      drawBack(p) { for (const k of strokes) draw(p, k); throwsInk(p, wet, t, C, -1); ps.draw(p, "back"); },
      draw(p) { throwsInk(p, wet, t, C, 1); const u = (t - 0.04) / 0.1; if (u > 0 && u < 1) flash(p, 0, 0, 19 * (1 - u * 0.5), 8, C, 4, 6 - u * 2, 0.56); ps.draw(p, "front"); lights.draw(p); },
    };
  };
  return { meta, create };
}
export { mass, noise2, fit, clamp, smooth, ease, streak, flash, Particles, Lights, P, Rng, TAU, VIOLET, VSPARK };
