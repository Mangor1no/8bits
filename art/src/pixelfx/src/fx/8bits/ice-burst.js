import * as base from "../ice/ice-shatter.js";
import { wrap } from "./_wrap.js";
import { ICE } from "./_pal.js";
const W = wrap(base, { palette: ICE, name: "Ice burst", duration: 1.3, skip: 0.55 });
export const meta = W.meta, create = W.create;
