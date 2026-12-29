// And what is left of it, one bounce further on.
import { burst } from "./_snow.js";
const W = burst({ name: "Snowball breaks", desc: "The last of it breaks: a smaller ring, powder and a few lumps.", r: 24, lumps: 11, up: 150, big: 2.6, seed: 62, size: [88, 76], origin: [44, 48] });
export const meta = W.meta, create = W.create;
