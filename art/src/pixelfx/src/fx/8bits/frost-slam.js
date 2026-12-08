import * as base from "../impacts/ground-slam.js";
import { wrap } from "./_wrap.js";
import { ICE } from "./_pal.js";
const W = wrap(base, { palette: ICE, name: "Frost slam", duration: 1.4, opts: { reach: 44, stone: "#7a9ac0" } });
export const meta = W.meta, create = W.create;
