// Great Wave (Mage Affinity): a breaking wave as wide as the arena rolling up it. The game moves it.
import { P, B } from "../../core/index.js";
import { front } from "./_front.js";
import { TIDE } from "./_pal.js";
export const meta = { name: "Wave front", desc: "A breaking wave as wide as the arena: a translucent wall of water, foam on its crest, spray thrown ahead.",
  tags: ["water", "8bits"], size: [270, 110], origin: [135, 92], duration: 1.8, loop: false, fps: 30, bg: "ground",
  options: { palette: TIDE, width: 250, dir: -1, seed: 6 } };
export const create = (o) => front({ ...o, duration: meta.duration }, { body: P.VAPOUR, spray: P.SPARK, chunk: B.DRIP });
