import * as base from "../melee/heavy-cleave.js";
import { wrap } from "./_wrap.js";
import { ICE } from "./_pal.js";
const W = wrap(base, { palette: ICE, name: "Glacier cleave", dirs: 8, duration: 1.2, opts: { stone: "#7a9ac0" } });
export const meta = W.meta, create = W.create;
