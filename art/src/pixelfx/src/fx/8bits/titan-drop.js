// Forge Titan (Artificer Affinity): the mech lands, and its blowing up when Surged.
import * as base from "../explosions/small-explosion.js";
import { wrap } from "./_wrap.js";
import { EMBER } from "./_pal.js";
const W = wrap(base, { palette: EMBER, name: "Titan drop", duration: 1.3, opts: { size: 1.1, stone: "#6a5048" } });
export const meta = W.meta, create = W.create;
