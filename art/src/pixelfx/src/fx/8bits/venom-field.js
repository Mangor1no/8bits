// Venom Bloom as it stands: the ground it holds, its flower in the middle, and spores all over it. It breathes out every 0.6 s, and light runs out along its vines.
import { VENOM, BREATH, onGround, flower, breathes, spores } from "./_nightshade.js";
const LONG = BREATH * 2;
export const meta = { name: "Venom Bloom", desc: "A nightshade: vines, leaves and small flowers over the ground, and one great star of a flower in the middle that breathes.", tags: ["venom", "ground", "loop", "8bits"], size: [124, 104], origin: [62, 66], duration: LONG, loop: true, fps: 30, exportFps: 15, bg: "ground", cues: {}, options: { palette: VENOM, seed: 1 } };
export function drawBack(p, t, o) { const b = (t % BREATH) / 0.34; onGround(p, 1, b < 1.1 ? b : null); spores(p, t / LONG, 34, true); }
export function draw(p, t, o) { flower(p, breathes(t)); spores(p, t / LONG, 34, false); }
