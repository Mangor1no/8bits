// A bolt that meets a wall, and what the turret shoots.
import { struck } from "./_forge.js";
const W = struck({ name: "Bolt, spent", desc: "A small flash, a few sparks.", big: 0.55, r: 5.5, sparks: 7, iron: 2, long: 11, points: 7, seed: 4, duration: 0.33, size: [80, 80], origin: [40, 52] });
export const meta = W.meta, create = W.create;
