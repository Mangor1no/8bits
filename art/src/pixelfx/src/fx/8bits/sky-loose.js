// An arrow leaves the Archer's bow.
import { loose, MOUTH } from "./_stars.js";
const W = loose({ name: "Arrow, loosed", desc: "A star flashes at the point of his arrow, which flies off through a ring of light.", mouth: MOUTH.shot, big: 0.8, seed: 3 });
export const meta = W.meta, create = W.create;
