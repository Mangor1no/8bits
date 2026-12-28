// Storm Rune: it writes itself.
import { circle, fit, clamp, VOLT } from "./_volt.js";
export const meta = { name: "Storm Rune, written", desc: "A pen of light goes round, then the runes and the star.", tags: ["ground", "lightning", "8bits"], size: [90, 68], origin: [45, 34], duration: 0.42, loop: false, softEnd: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: VOLT } };
export function drawBack(p, t, o) { circle(p, 33, fit(o.palette, 7), { u: clamp((t + 0.03) / meta.duration), heat: 4.6, signs: 11, points: 7, skip: 3, seed: 9, bold: 1.4 }); }
export function draw() {}
