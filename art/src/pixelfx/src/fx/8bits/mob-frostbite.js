// The frost wolf's teeth are ice, and its breath is snow.
import { jaws, COLD, FLAKES } from "./_beast.js";
const W = jaws({ name: "Frostbite", desc: "Two rows of icicles snap shut, and powder jumps out between them.", wide: 28, palette: COLD, sparks: FLAKES, ice: true, seed: 112 });
export const meta = W.meta, create = W.create;
