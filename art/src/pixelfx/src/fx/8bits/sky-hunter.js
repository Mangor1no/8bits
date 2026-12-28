// Starfall: the Hunter stands up in the sky, star by star, as Ithiel taught him to find it. It draws its bow and lets go, and then they fall. All of it is behind whoever is on the field.
import { STARS, GILT, four, streak, h01, Particles, P, Rng, fit, clamp, smooth, ease, TAU } from "./_stars.js";
export const meta = { name: "Starfall, the Hunter", desc: "A picture in the sky: an archer of stars and thin lines appears, draws its bow and lets a star go.", tags: ["star", "sky", "8bits"], size: [232, 172], origin: [116, 144], duration: 2.7, loop: false, fps: 30, exportFps: 12, bg: "ground", cues: { looses: 0.9 }, options: { palette: STARS, seed: 61 } };
const LOOSE = meta.cues.looses, END = meta.duration, AIM = [0.92, 0.39], UP = [-0.39, 0.92];
// its stars, in pixels from under its feet, y up: where, how big, when it lights up
const S = { heel: [-41, 3, 4], knee: [-25, 25, 2.6], hip: [-11, 47, 4.4], shin: [13, 28, 2.6], toe: [19, 3, 4], neck: [-6, 77, 2.8], brow: [-1, 91, 5], hand: [31, 91, 4.6], cloak: [-30, 60, 2.2], hem: [-47, 38, 3] };
const ORDER = ["heel", "knee", "hip", "shin", "toe", "neck", "brow", "hand", "cloak", "hem"], ROADS = [["heel", "knee"], ["knee", "hip"], ["hip", "shin"], ["shin", "toe"], ["hip", "neck"], ["neck", "brow"], ["neck", "hand"], ["neck", "cloak"], ["cloak", "hem"]];
const off = ([x, y], a, u) => [x + AIM[0] * a + UP[0] * u, y + AIM[1] * a + UP[1] * u], HAND = S.hand;
const limb = (bend) => [off(HAND, -7 - bend * 1.1, 39 - bend * 0.35), off(HAND, -0.5 - bend * 0.35, 21), HAND, off(HAND, -0.5 - bend * 0.35, -21), off(HAND, -7 - bend * 1.1, -39 + bend * 0.35)];
export function create(o) {
  const C = fit(o.palette, 7), R = new Rng(o.seed), ps = new Particles({ rng: R, ground: () => 60, sparks: GILT });
  const field = Array.from({ length: 64 }, (_, i) => { const x = -108 + 216 * h01(i + 3), k = x / 108; return [x, 62 + 26 * k + (h01(i + 70) - 0.5) * 78 * (1 - 0.3 * k * k), 0.6 + 1.5 * h01(i + 140) ** 3, h01(i + 210)]; });      // the stars that are always there: a band across the sky
  let t = 0, went = false;
  const line = (p, [x0, y0], [x1, y1], run, heat) => { const n = Math.ceil(Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0))); for (let i = 0; i <= n * run; i++) p.px(x0 + ((x1 - x0) * i) / n, -(y0 + ((y1 - y0) * i) / n), C[clamp(Math.round(heat + (run < 1 && i > n * run - 3 ? 2 : 0)), 1, 6)]); };
  return {
    update(dt) {
      t += dt; ps.update(dt);
      if (!went && t >= LOOSE) { went = true; const [x, y] = off(HAND, 8, 0); for (let i = 0; i < 26; i++) { const a = Math.atan2(-AIM[1], AIM[0]) + R.range(-0.5, 0.5), v = R.range(60, 260); ps.spawn(P.SPARK, x, -y, Math.cos(a) * v, Math.sin(a) * v, R.range(0.16, 0.4)); } }
    },
    drawBack(p) {
      const go = smooth(END - 0.55, END - 0.05, t), dawn = smooth(0, 0.3, t) * (1 - go), hot = 1.4 * Math.max(0, 1 - Math.abs(t - LOOSE - 0.04) / 0.2);
      if (dawn <= 0) return;
      p.glow(0, -58, 96, C[1], 0.34 * dawn); p.glow(8, -66, 54, C[2], 0.2 * dawn);
      for (const [x, y, l, k] of field) { const w = l * (0.7 + 0.5 * Math.sin(t * (3 + 4 * k) + k * 40)) * dawn; if (k > dawn) continue; if (w > 1.15) four(p, x, -y, w + 0.5, C, 5, 0, 1); else p.px(x, -y, C[k > 0.6 ? 4 : 3]); }
      const lit = (i) => 0.06 + 0.05 * i, heat = 3 + hot - 1.6 * go - 0.6 * smooth(LOOSE + 0.6, END - 0.6, t), when = Object.fromEntries(ORDER.map((n, i) => [n, lit(i)]));
      for (const [a, b] of ROADS) { const run = clamp((t - Math.max(when[a], when[b]) + 0.05) / 0.08) * (go < 0.7 ? 1 : 0); if (run > 0) line(p, S[a], S[b], run, heat); }
      // the bow, its string, and the hand that draws it
      const strung = clamp((t - 0.44) / 0.18), drawn = t < LOOSE ? ease.inOutCubic?.(clamp((t - 0.62) / 0.2)) ?? smooth(0.62, 0.82, t) : 0, shiver = t > LOOSE && t < LOOSE + 0.3 ? 3 * Math.sin((t - LOOSE) * 70) * (1 - (t - LOOSE) / 0.3) : 0;
      if (strung > 0 && go < 0.8) {
        const bend = 7 * drawn, pts = limb(bend), n = pts.length - 1, nock = off(HAND, -9 - 30 * drawn + shiver, 0), elbow = [-6 - 27 * drawn, 78 - 1 * drawn];
        for (let i = 0; i < n; i++) line(p, pts[i], pts[i + 1], clamp(strung * n - i), heat + 1);
        if (strung >= 1) { line(p, pts[0], nock, 1, heat); line(p, nock, pts[n], 1, heat); if (t < LOOSE + 0.12) { line(p, S.neck, elbow, 1, heat); line(p, elbow, nock, 1, heat); four(p, elbow[0], -elbow[1], 2.4, C); } }
        pts.forEach(([x, y], i) => { const l = [4.4, 2.2, 0, 2.2, 4.4][i] * clamp(strung * 5 - i) * (1 - go); if (l > 0.6) { four(p, x, -y, l + hot, C); p.glow(x, -y, 9, C[3], 0.3); } });
        if (strung >= 1 && t < LOOSE) { const tip = off(HAND, 11, 0); line(p, nock, tip, 1, 5); const k = clamp((t - 0.62) / 0.28), l = 2 + 7 * k * k; four(p, tip[0], -tip[1], l, C); p.glow(tip[0], -tip[1], 10 + 14 * k, C[3], 0.3 + 0.4 * k); }
      }
      ORDER.forEach((n, i) => { const [x, y, l] = S[n], v = t - lit(i); if (v < 0) return; const w = l * (v < 0.09 ? 1.7 - v * 7 : 0.88 + 0.16 * Math.sin(t * 5 + i * 2)) * (1 - clamp(go * 1.5 - i * 0.05)); if (w < 0.6) return; four(p, x, -y, w + hot, C); p.glow(x, -y, 6 + w * 2.4, C[3], 0.4 * (1 - go)); });
      const f = (t - LOOSE) / 0.34;                 // and the star it lets go
      if (f > 0 && f < 1) { const d = 12 + 118 * f, [x, y] = off(HAND, d, 0), [a, b] = off(HAND, Math.max(4, d - 60), 0); streak(p, a, -b, x, -y, 0.5, 5, C, 6); four(p, x, -y, 9, C); p.glow(x, -y, 22, C[3], 0.6); }
      ps.draw(p);
    },
    draw() {},
  };
}
