# pixelfx, vendored

[pixelfx](https://github.com/patch-gg/pixelfx) (MIT; `LICENSE`, `NOTICE.md`) at commit
`5294518`: `src/core` (the engine), `src/fx` (its 244-effect library, which ours build on), and the
renderer in `tools/lib`. How an effect is written: [`AUTHORING.md`](AUTHORING.md).

Ours:

- `src/fx/8bits/*.js`: the game's effects. A file starting with `_` is a helper; an effect with
  `export: false` is only a part of others (`frost-area`).
  - `_pal.js`: each class's element ramp (GOLD Knight, ICE Breaker, BLOOD Assassin, STAR Archer, TIDE
    and ICE Mage, EMBER Artificer, STEEL plain hits).
  - `_wrap.js`: `wrap(base, { palette, duration, skip, opts, dirs, cues })` plays a library effect
    recoloured, cut to `duration`, started `skip` seconds in.
  - Drawn for the top-down camera: `frost-area` (a landing that freezes an ellipse of floor),
    `_front` (a front as wide as the arena: `snow-front`, `wave-front`), `fox-dash`, `bell-ring`.
- `tools/export.mjs`: renders every effect in `src/fx/8bits` into the game's sheets
  (`art/sprites/fx/vfx/`, `vfx.json`). Run through `python3 build.py vfx` from `art/src`.
- `tools/render.mjs` (upstream): `node tools/render.mjs 8bits/<name> --zoom 2` writes a contact sheet
  to `records/` (ignored) to look at while drawing.
