import * as base from "../impacts/crit-hit.js";
import { wrap } from "./_wrap.js";
import { BLOOD } from "./_pal.js";
const W = wrap(base, { palette: BLOOD, name: "Blood hit", duration: 0.9 });
export const meta = W.meta, create = W.create;
