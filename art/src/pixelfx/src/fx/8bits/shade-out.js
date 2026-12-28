// The Shadow Step's other end: the shadow opens and throws him out.
import { shade } from "./_shade.js";
const W = shade({ name: "Shadow Step, back", desc: "The shadow opens; its flames are thrown aside.", out: true, duration: 0.38, seed: 82 });
export const meta = W.meta, create = W.create;
