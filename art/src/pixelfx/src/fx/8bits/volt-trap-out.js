// The rune that he left behind goes out.
import { circle, fit, clamp, VOLT } from "./_volt.js";
export const meta = { name: "The rune goes out", desc: "It breaks up, piece by piece.", tags: ["ground", "lightning", "8bits"], size: [68, 54], origin: [34, 27], duration: 0.33, loop: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: VOLT } };
export function drawBack(p, t, o) { circle(p, 22, fit(o.palette, 7), { heat: 4 - t * 5, wear: clamp((t + 0.04) / 0.36), signs: 7, points: 5, skip: 2, seed: 4, bold: 0.6 }); }
export function draw() {}
