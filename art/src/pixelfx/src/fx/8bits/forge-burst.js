// The Scatter Charge leaves: it throws him off his feet.
import { shot, MOUTH } from "./_forge.js";
const W = shot({ name: "Scatter Charge, shot", desc: "Fire ahead and to all sides, a ring on the ground, dust.", mouth: MOUTH.low, big: 1.9, vents: 2, rings: 2, floor: 24, seed: 12, heels: 16, duration: 0.46, size: [200, 176], origin: [100, 108] });
export const meta = W.meta, create = W.create;
