// The Charged Bolt goes through.
import { shocked } from "./_volt.js";
const W = shocked({ name: "Charged Bolt hit", desc: "It goes in on one side and out on the other.", big: 1.5, through: 34, arcs: 6, reach: 23, star: 16, ring: 15, floor: 22, stays: 0.36, sparks: 16, seed: 9, duration: 0.46, size: [140, 128], origin: [70, 78] });
export const meta = W.meta, create = W.create;
