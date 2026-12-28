import { quake } from "./_quake.js";
const Q = quake({ name: "Frost quake, surged", rays: 12, seed: 47 });
export const meta = Q.meta, create = Q.create;
