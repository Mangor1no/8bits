import * as base from "../explosions/big-explosion.js";
import { wrap } from "./_wrap.js";
import { EMBER } from "./_pal.js";
const W = wrap(base, { palette: EMBER, name: "Titan drop", duration: 1.8 });
export const meta = W.meta, create = W.create;
