import * as base from "../impacts/crit-hit.js";
import { wrap } from "./_wrap.js";
import { GOLD } from "./_pal.js";
const W = wrap(base, { dirs: 8, palette: GOLD, name: "Dawn hit", duration: 0.9 });
export const meta = W.meta, create = W.create;
