import * as base from "../explosions/small-explosion.js";
import { wrap } from "./_wrap.js";
import { EMBER } from "./_pal.js";
const W = wrap(base, { palette: EMBER, name: "Bomb pop", duration: 1.0, opts: { size: 0.8, stone: "#6a5048" } });
export const meta = W.meta, create = W.create;
