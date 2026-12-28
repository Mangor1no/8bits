// The Firebrand Bolt sets the ground on fire along its way: it burns.
import { burning, fit, FORGE } from "./_forge.js";
export const meta = { name: "Burning ground", desc: "Tongues of fire lick up out of scorched earth, sparks rise.", tags: ["ground", "fire", "loop", "8bits"], size: [52, 60], origin: [26, 44], duration: 8 / 12, loop: true, fps: 30, exportFps: 12, bg: "ground", cues: {}, options: { palette: FORGE, seed: 3 } };
export function drawBack(p, t, o) { burning(p, 17, 11, t / meta.duration, fit(o.palette, 7), { seed: o.seed, half: -1 }); }
export function draw(p, t, o) { burning(p, 17, 11, t / meta.duration, fit(o.palette, 7), { seed: o.seed, half: 1 }); }
