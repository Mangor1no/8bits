import * as base from "../melee/dagger-flurry.js";
import { wrap } from "./_wrap.js";
import { BLOOD } from "./_pal.js";
const W = wrap(base, { palette: BLOOD, name: "Blood cuts", duration: 0.95 });
export const meta = W.meta, create = W.create;
