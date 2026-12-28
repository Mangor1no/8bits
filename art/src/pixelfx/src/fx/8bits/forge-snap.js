// The turret shoots (placed at the front of it).
import { shot } from "./_forge.js";
const W = shot({ name: "Turret, shot", desc: "A tongue of fire out of its front.", mouth: Object.fromEntries([0, 45, 90, 135, 180, 225, 270, 315].map((d) => [d, [0, 0]])), big: 0.8, heels: 0, seed: 16, duration: 0.3, size: [96, 96], origin: [48, 48] });
export const meta = W.meta, create = W.create;
