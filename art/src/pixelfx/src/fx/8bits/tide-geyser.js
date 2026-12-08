import * as base from "../water/geyser.js";
import { wrap } from "./_wrap.js";
import { TIDE } from "./_pal.js";
const W = wrap(base, { palette: TIDE, name: "Tide geyser", duration: 1.6, skip: 1.2, opts: { height: 70 } });
export const meta = W.meta, create = W.create;
