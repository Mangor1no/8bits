import * as base from "../explosions/small-explosion.js";
import { wrap } from "./_wrap.js";
import { EMBER } from "./_pal.js";
const W = wrap(base, { palette: EMBER, name: "Overheat", duration: 1.1, opts: { size: 0.75, stone: "#6a5048" } });
export const meta = W.meta, create = W.create;
