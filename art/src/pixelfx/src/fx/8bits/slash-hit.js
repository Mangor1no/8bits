import * as base from "../impacts/hit-spark.js";
import { wrap } from "./_wrap.js";
import { STEEL } from "./_pal.js";
const W = wrap(base, { dirs: 8, palette: STEEL, name: "Slash hit", duration: 0.5 });
export const meta = W.meta, create = W.create;
