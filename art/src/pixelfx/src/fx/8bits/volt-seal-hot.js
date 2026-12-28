// Storm Rune: half a second before it goes off. All of it is white, and it strikes up out of its rim.
import { circle, crackle, fit, TAU, VOLT } from "./_volt.js";
const N = 8, FPS = 16, r = 33;
export const meta = { name: "Storm Rune, about to go off", desc: "White-hot, with lightning all round its rim.", tags: ["ground", "loop", "lightning", "8bits"], size: [92, 100], origin: [46, 66], duration: N / FPS, loop: true, fps: 30, exportFps: FPS, bg: "ground", cues: {}, options: { palette: VOLT, seed: 9 } };
const up = (p, t, o, half) => { const C = fit(o.palette, 7), k = Math.floor(t * FPS + 0.01) % N; crackle(p, o.seed + (half > 0 ? 3 : 0), k, 5, (R) => { const a = (half > 0 ? 0 : Math.PI) + R.range(0.1, Math.PI - 0.1), x = Math.cos(a) * r, y = Math.sin(a) * r * 0.6; return [x, y, x + R.range(-5, 5), y - R.range(12, 30)]; }, C, 2.1); };
export function drawBack(p, t, o) { const u = t / meta.duration; circle(p, r, fit(o.palette, 7), { turn: (u * TAU) / 11, spin: (-u * TAU) / 7, heat: 5.6 + 0.4 * Math.cos(u * TAU * 2), signs: 11, points: 7, skip: 3, seed: 9, bold: 2, light: 0.34 }); up(p, t, o, -1); }
export function draw(p, t, o) { up(p, t, o, 1); }
