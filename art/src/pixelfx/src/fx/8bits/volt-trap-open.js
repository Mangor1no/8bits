// The rune that he leaves behind as he blinks: it writes itself.
import { circle, fit, clamp, VOLT } from "./_volt.js";
export const meta = { name: "The rune that he leaves behind as he blinks, written", desc: "A pen of light goes round, then the runes and the star.", tags: ["ground", "lightning", "8bits"], size: [68, 54], origin: [34, 27], duration: 0.3, loop: false, softEnd: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: VOLT } };
export function drawBack(p, t, o) { circle(p, 22, fit(o.palette, 7), { u: clamp((t + 0.03) / meta.duration), heat: 4.6, signs: 7, points: 5, skip: 2, seed: 4, bold: 0.6 }); }
export function draw() {}
