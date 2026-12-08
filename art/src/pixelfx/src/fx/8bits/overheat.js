import * as base from "../explosions/small-explosion.js";
import { wrap } from "./_wrap.js";
import { EMBER } from "./_pal.js";
const W = wrap(base, { palette: EMBER, name: "Overheat", duration: 1.4, opts: { size: 1.1, stone: "#6a5048" } });
export const meta = W.meta, create = W.create;
