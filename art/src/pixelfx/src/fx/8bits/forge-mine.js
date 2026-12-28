// A mine goes off under whoever has walked into it.
import { blast } from "./_forge.js";
const W = blast({ name: "Mine", desc: "It goes up more than out.", r: 16, tower: 34, high: 1.1, n: 9, reach: 34, floor: 30, iron: 8, seed: 17, size: [136, 148], origin: [68, 104] });
export const meta = W.meta, create = W.create;
