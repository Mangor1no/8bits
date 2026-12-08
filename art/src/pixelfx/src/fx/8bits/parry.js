import * as base from "../impacts/parry.js";
import { wrap } from "./_wrap.js";
import { GOLD } from "./_pal.js";
const W = wrap(base, { palette: GOLD, name: "Parry", duration: 1.0 });
export const meta = W.meta, create = W.create;
