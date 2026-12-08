import * as base from "../arcane/star-fall.js";
import { wrap } from "./_wrap.js";
import { STAR } from "./_pal.js";
const W = wrap(base, { palette: STAR, name: "Star rain", duration: 2.5 });
export const meta = W.meta, create = W.create;
