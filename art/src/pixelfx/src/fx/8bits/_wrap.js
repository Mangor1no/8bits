// One library effect, recoloured and retimed for the game: wrap(base, { name, desc, palette, duration, opts, ... }).
import { chain } from "../../core/index.js";

export function wrap(base, w) {
  const m = base.meta;
  const meta = {
    ...m, name: w.name ?? m.name, desc: w.desc ?? m.desc, tags: [...(m.tags ?? []), "8bits"],
    size: w.size ?? m.size, origin: w.origin ?? m.origin, duration: w.duration ?? m.duration, loop: w.loop ?? m.loop,
    dirs: w.dirs, cues: w.cues ?? {}, export: w.export, actor: undefined, options: { seed: m.options?.seed ?? 1 },
  };
  const inner = chain([{ fx: base, t: 0, ...(w.palette ? { palette: w.palette } : {}), ...(w.opts ?? {}) }]);
  // skip: start that many seconds into the base (a geyser at its peak, a shatter without its block)
  const create = (o) => {
    const c = inner(o);
    let pre = w.skip ?? 0;
    return {
      update(dt) {
        if (pre) { c.update(0); for (let i = 0; i < Math.ceil(pre * 60); i++) c.update(pre / Math.ceil(pre * 60)); pre = 0; }
        c.update(dt);
      },
      drawBack: c.drawBack, draw: c.draw,
    };
  };
  // a loop is drawn by the base itself (chain plays it on), so its time stays seamless
  return { meta, create };
}
