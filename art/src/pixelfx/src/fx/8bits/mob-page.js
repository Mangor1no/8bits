// A page that flies: it spins as a knife does, and one corner of it flashes.
import { sheet, PAPER, fit, clamp, TAU, VIOLET } from "./_page.js";
export const meta = { name: "Page, thrown", desc: "A written page that spins flat through the air with a violet edge.", tags: ["8bits"], size: [36, 28], origin: [18, 14], duration: 8 / 24, softEnd: false, loop: true, fps: 24, exportFps: 24, bg: "ground", cues: {}, options: { palette: VIOLET, seed: 97 } };
export function create(o) {
  const C = fit(o.palette, 7), S = fit(PAPER, 5); let t = 0;
  return { update(dt) { t += dt; }, draw(p) {
    const k = Math.round(t * 24), a = (k / 8) * TAU + 0.35;
    for (const h of [0, Math.PI]) for (let i = 0; i < 16; i++) { const q = i / 16, b = a + h - 0.3 - q * 1.5; for (let j = 0; j < (q < 0.4 ? 2 : 1); j++) p.px(Math.cos(b) * (11 - j), Math.sin(b) * (11 - j) * 0.6, C[clamp(Math.round(6 - q * 4), 2, 6)]); }
    sheet(p, 0, 0, a, S, { lit: k % 4 === 0 ? 1 : 0 }); p.glow(0, 0, 12, C[3], 0.26);
  } };
}
