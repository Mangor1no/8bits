// He holds the attack: a rune circle writes itself on the ground round him.
import { circle, fit, clamp, VOLT } from "./_volt.js";
export const meta = { name: "Circle, written", desc: "Ring, runes, star: as fast as he can think of them.", tags: ["charge", "lightning", "8bits"], size: [92, 64], origin: [46, 34], duration: 0.3, loop: false, softEnd: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: VOLT } };
export function drawBack(p, t, o) { circle(p, 27, fit(o.palette, 7), { u: clamp((t + 0.03) / 0.3), heat: 4.4, signs: 9, points: 7, skip: 3, seed: 2 }); }
export function draw() {}
