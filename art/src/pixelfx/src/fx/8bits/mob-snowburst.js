// The snow shade's ball comes down on somebody.
import { burst } from "./_snow.js";
const W = burst({ name: "Snowball lands", desc: "It bursts: a white flash, lumps of snow, powder that rolls out, a cold ring.", r: 30, lumps: 17, up: 190, big: 3.2, seed: 61, size: [104, 92], origin: [52, 60] });
export const meta = W.meta, create = W.create;
