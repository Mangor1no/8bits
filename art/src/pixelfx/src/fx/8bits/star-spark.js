import * as base from "../impacts/hit-spark.js";
import { wrap } from "./_wrap.js";
import { STAR } from "./_pal.js";
const W = wrap(base, { dirs: 8, palette: STAR, name: "Star spark", duration: 0.5 });
export const meta = W.meta, create = W.create;
