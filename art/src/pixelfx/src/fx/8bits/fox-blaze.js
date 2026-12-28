// Fox Step: the ground burns where the fox ran. (64 px; it stays where he set off)
import { trail } from "./_fox.js";
const W = trail({ name: "Fox Step", desc: "Four tiles of burning ground, and a wall of flames that stands up along them.", size: [212, 188], origin: [106, 110], far: 66, gone: 0.22, big: 1.3, dense: 2.2, duration: 0.8, seed: 71 });
export const meta = W.meta, create = W.create;
