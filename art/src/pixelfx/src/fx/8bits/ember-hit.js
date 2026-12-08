import * as base from "../impacts/hit-spark.js";
import { wrap } from "./_wrap.js";
import { EMBER } from "./_pal.js";
const W = wrap(base, { dirs: 8, palette: EMBER, name: "Ember hit", duration: 0.5 });
export const meta = W.meta, create = W.create;
