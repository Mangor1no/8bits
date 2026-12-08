import * as base from "../melee/spin-slash.js";
import { wrap } from "./_wrap.js";
import { GOLD } from "./_pal.js";
const W = wrap(base, { palette: GOLD, name: "Dawn wheel", duration: 0.8, opts: { radius: 40 } });
export const meta = W.meta, create = W.create;
