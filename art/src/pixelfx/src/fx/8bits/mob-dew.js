// A dew slime comes down, or comes up out of the wet grass.
import { splash } from "./_meadow.js";
const W = splash({ name: "Dew", desc: "A slime lands: a crown of dew stands up, a ring runs out, drops fly.", r: 20, n: 12, up: 130, grass: 5, seed: 41, size: [84, 76], origin: [42, 50] });
export const meta = W.meta, create = W.create;
