// He throws himself behind his shield: the air before it stands up as a wall.
import { cut, round, ECLIPSE, VIOLET } from "./_book.js";
const W = cut({ name: "Shield bash", desc: "A short bow of light right before the shield; sparks of its gold.", palette: VIOLET, sparks: ["#ffffff", "#ffe8a0", "#ffc862", "#e28e42"], seed: 44, area: true, size: [104, 92], origin: [52, 54], duration: 0.34, glint: 0, flicks: 0, shavings: 16,
  arcs: (deg) => [round(deg, { true: true, up: 9, ahead: 1, t0: -0.02, sweep: 0.03, hold: 0.04, trail: 0.14, even: true, lens: true, hot: 0.2, ramp: ECLIPSE, k: 0, from: -62, to: 62, R: 23, W: 13 }), round(deg, { true: true, up: 9, ahead: 3, t0: 0.0, sweep: 0.03, hold: 0.05, trail: 0.15, even: true, lens: true, hot: 0.3, ramp: ECLIPSE, k: 0, from: -56, to: 56, R: 32, W: 10 })] });
export const meta = W.meta, create = W.create;
