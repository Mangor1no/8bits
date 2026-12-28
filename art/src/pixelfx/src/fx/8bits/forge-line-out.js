// The Firebrand Bolt sets the ground on fire along its way: it burns down.
import { burning, fit, clamp, smooth, FORGE } from "./_forge.js";
export const meta = { name: "Fire, burnt down", desc: "The tongues sink, the black blows away.", tags: ["ground", "fire", "8bits"], size: [52, 60], origin: [26, 44], duration: 0.5, loop: false, softEnd: false, fps: 30, exportFps: 16, bg: "ground", cues: {}, options: { palette: FORGE, seed: 3 } };
const at = (t) => ({ grown: 1 - clamp(t / 0.3), gone: smooth(0.18, 0.5, t) });
export function drawBack(p, t, o) { burning(p, 17, 11, t / 0.66, fit(o.palette, 7), { ...at(t), seed: o.seed, half: -1 }); }
export function draw(p, t, o) { burning(p, 17, 11, t / 0.66, fit(o.palette, 7), { ...at(t), seed: o.seed, half: 1 }); }
