import { quake } from "./_quake.js";
const Q = quake({ name: "Frost quake", rays: 6, seed: 31 });
export const meta = Q.meta, create = Q.create;
