// The Firebrand Bolt sets the ground on fire along its way: it catches.
import { burning, fit, clamp, ease, FORGE } from "./_forge.js";
export const meta = { name: "Fire, caught", desc: "Tongues of fire shoot up.", tags: ["ground", "fire", "8bits"], size: [52, 60], origin: [26, 44], duration: 0.3, loop: false, softEnd: false, fps: 30, exportFps: 24, bg: "ground", cues: {}, options: { palette: FORGE, seed: 3 } };
const at = (t) => ({ grown: ease.outBack(clamp((t + 0.03) / 0.26), 2.4) * 1.0 });
export function drawBack(p, t, o) { burning(p, 17, 11, t / 0.66, fit(o.palette, 7), { ...at(t), seed: o.seed, half: -1 }); }
export function draw(p, t, o) { burning(p, 17, 11, t / 0.66, fit(o.palette, 7), { ...at(t), seed: o.seed, half: 1 }); }
