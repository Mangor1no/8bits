// The gloom wolf has hold of him: its teeth are the last one sees of the smoke that it is.
import { jaws, DUSK, SPARKS } from "./_beast.js";
const W = jaws({ name: "Bite", desc: "Two rows of teeth snap shut, red and then white, and smoke rolls off.", wide: 25, palette: DUSK, sparks: SPARKS, seed: 111 });
export const meta = W.meta, create = W.create;
