// He holds the attack: the circle turns under him, and lightning climbs out of it.
import { circle, crackle, fit, h01, TAU, VOLT } from "./_volt.js";
const FPS = 20, N = 16, r = 27, LIE = 0.6;
export const meta = { name: "Volt gather", desc: "The rune circle turns, small arcs climb out of its rim, light goes up.", tags: ["charge", "loop", "lightning", "8bits"], size: [100, 88], origin: [50, 56], duration: N / FPS, loop: true, fps: 30, exportFps: FPS, bg: "ground", cues: {}, options: { palette: VOLT, seed: 5 } };
const climbs = (p, t, o, half) => {
  const C = fit(o.palette, 7), k = Math.floor(t * FPS + 0.01) % N;
  crackle(p, o.seed + (half > 0 ? 7 : 0), k >> 1, 3, (R) => { const a = (half > 0 ? 0 : Math.PI) + R.range(0.25, Math.PI - 0.25), x = Math.cos(a) * r, y = Math.sin(a) * r * LIE; return [x, y, x + R.range(-4, 4), y - R.range(8, 19)]; }, C, 1.5 - (k % 2) * 0.5, k % 2);
  for (let i = 0; i < 16; i++) {                      // light that goes up out of it
    const a = h01(i + 3) * TAU, q = r * (0.35 + 0.65 * h01(i + 40)), u = (k / N + h01(i + 80)) % 1, y = Math.sin(a) * q * LIE, x = Math.cos(a) * q; if ((y < 0 ? -1 : 1) !== half || (Math.abs(x) < 12 && u > 0.25)) continue;
    const Y = y - u * 30; p.line(x, Y, x, Y + 2 + 3 * (1 - u), C[u < 0.4 ? 5 : u < 0.75 ? 4 : 3]); p.glow(x, Y, 4, C[3], 0.2 * (1 - u));
  }
};
export function drawBack(p, t, o) {
  const u = t / meta.duration; circle(p, r, fit(o.palette, 7), { turn: (u * TAU) / 9, spin: (-u * TAU) / 7, heat: 4.4 + 0.7 * Math.sin(u * TAU * 2), signs: 9, points: 7, skip: 3, seed: 2 }); climbs(p, t, o, -1);
}
export function draw(p, t, o) { climbs(p, t, o, 1); }
