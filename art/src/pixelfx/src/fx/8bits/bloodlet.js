import * as base from "../shadow/dark-explosion.js";
import { wrap } from "./_wrap.js";
import { BLOOD } from "./_pal.js";
const W = wrap(base, { palette: BLOOD, name: "Bloodlet", duration: 1.3, skip: 0.15 });
export const meta = W.meta, create = W.create;
