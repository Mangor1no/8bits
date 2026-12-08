import * as base from "../water/splash.js";
import { wrap } from "./_wrap.js";
import { TIDE } from "./_pal.js";
const W = wrap(base, { palette: TIDE, name: "Tide hit", duration: 1.4 });
export const meta = W.meta, create = W.create;
