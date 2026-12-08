// Avalanche (Breaker Affinity): a wall of snow sweeping down the whole arena. The game moves it.
import { P, B } from "../../core/index.js";
import { front } from "./_front.js";
import { ICE } from "./_pal.js";
export const meta = { name: "Snow front", desc: "A wall of churning snow as wide as the arena, chunks of ice tumbling ahead of it.",
  tags: ["ice", "8bits"], size: [270, 110], origin: [135, 92], duration: 1.8, loop: false, fps: 30, bg: "ground",
  options: { palette: ICE, width: 250, dir: 1, seed: 4 } };
export const create = (o) => front({ ...o, duration: meta.duration }, { body: P.VAPOUR, spray: P.FLAKE, chunk: B.SHARD });
