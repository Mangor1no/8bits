// The Archer's bow is full.
import { star } from "./_lio.js";
import { STARS, GILT } from "./_stars.js";
const W = star({ name: "Sky ready", desc: "A star bursts at the point of his arrow.", palette: STARS, sparks: GILT, seed: 6, wide: 5, long: 13 });
export const meta = W.meta, create = W.create;
