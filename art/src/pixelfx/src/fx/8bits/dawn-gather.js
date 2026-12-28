// While he holds his blow back: light comes to him from all around, along the ground and through the air.
import { fit, clamp, TAU, LIE, DAWN } from "./_lio.js";
export const meta = { name: "Dawn gather", desc: "Light streams in to him along the ground and through the air, and rings of it close round his feet, again and again.", tags: ["charge", "loop", "8bits"], size: [112, 104], origin: [56, 70], duration: 0.8, loop: true, fps: 30, exportFps: 20, bg: "ground",
  cues: {}, options: { palette: DAWN, seed: 1 } };
const h01 = (n) => { const x = Math.sin(n * 91.7 + 17.3) * 43758.5453; return x - Math.floor(x); };
function gather(p, t, o, back) {
  const C = fit(o.palette, 7), T = t / 0.8;
  for (const off of [0, 0.5]) {                    // two rings, one after the other: thin and dim far out, thick and white as they close
    const u = (T + off) % 1, r = 40 * Math.pow(1 - u, 1.3) + 7, n = Math.ceil(r * TAU * 1.5), heat = 1 + u * 5.4, th = u < 0.25 ? 1 : 2, gap = u < 0.12 ? 0.55 : u > 0.9 ? 0.4 : -0.55;
    for (let j = 0; j < n; j++) {
      const a = (j / n) * TAU;
      if ((Math.sin(a) < 0) !== back || Math.sin(a * 6 + u * 5) < gap) continue;
      for (let q = 0; q < th; q++) p.px(Math.cos(a) * (r + q), Math.sin(a) * (r + q) * LIE, C[clamp(Math.round(heat - q * 1.6), 1, 6)]);
      if (j % 9 === 0) p.glow(Math.cos(a) * r, Math.sin(a) * r * LIE, 8, C[3], 0.12 * u);
    }
  }
  for (let i = 0; i < 20; i++) {                   // and streaks of it, which grow longer and faster as they come
    const a = h01(i) * TAU, u = (h01(i + 50) + T) % 1, r = 46 * (1 - u * u) + 6, z = 7 + 24 * h01(i + 90) * u + 5 * u;
    if ((Math.sin(a) < 0) !== back || u < 0.08 || u > 0.94) continue;
    const x = Math.cos(a) * r, y = Math.sin(a) * r * LIE - z, l = 2 + 8 * u;
    p.line(x, y, x + Math.cos(a) * l, y + Math.sin(a) * l * LIE, (v) => C[clamp(Math.round(2.4 + u * 4 - v * 2.6), 1, 6)]);
    p.px(x, y, C[6]);
    p.glow(x, y, 5, C[3], 0.2 * u);
  }
  if (!back) p.glow(0, 0, 24, C[2], 0.16 + 0.06 * Math.sin(TAU * T));
}
export const drawBack = (p, t, o) => gather(p, t, o, true);
export const draw = (p, t, o) => gather(p, t, o, false);
