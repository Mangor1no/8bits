import * as base from "../holy/smite.js";
import { wrap } from "./_wrap.js";
import { STAR } from "./_pal.js";
const W = wrap(base, { palette: STAR, name: "Starburst", duration: 1.2, skip: 0.42, opts: { stone: "#8a8aa8" } });
export const meta = W.meta, create = W.create;
