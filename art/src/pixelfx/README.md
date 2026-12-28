# pixelfx, vendored

[pixelfx](https://github.com/patch-gg/pixelfx) (MIT; `LICENSE`, `NOTICE.md`) at commit
`5294518`: `src/core` (the engine), `src/fx` (its 244-effect library, which ours build on), and the
renderer in `tools/lib`. How an effect is written: [`AUTHORING.md`](AUTHORING.md).

Ours:

- `src/fx/8bits/*.js`: the game's effects. A file starting with `_` is a helper; an effect with
  `export: false` is only a part of others.
  - `_pal.js`: each class's element ramp (GOLD Knight, ICE Breaker, BLOOD Assassin, STAR Archer, TIDE
    and ICE Mage, EMBER Artificer, STEEL plain hits).
  - `_wrap.js`: `wrap(base, { palette, duration, skip, opts, dirs, cues })` plays a library effect
    recoloured, cut to `duration`, started `skip` seconds in.
  - `_lio.js`: what Lio's own blows are made of since 2026-12-28 (crescents of light drawn for each of the eight ways he
    faces, teeth of ice, splinters, cracks, frozen ground, dust): the `dawn-*` of the Knight, the `frost-*`, `glacier-*`
    and `blizzard-*` of the Breaker, the `fang-*` of the Assassin. `_ram.js`, `_storm.js`, `_quake.js`, `_call.js`, `_lines.js` and
    `_shade.js` (what the Assassin leaves behind as he steps) are built on it.
  - `_fox.js`: the Assassin's fire and claws. `_foxes.js`: the fox of fire (`fox-run`, `fox-stand`, `fox-leap`, `fox-bite`) and the fox of
    shadow (`shade-leap`), out of `_fox-drawings.js`: drawings placed by hand in `art/src/handdrawn/fox.py`, which writes that file
    (`python3 -m handdrawn.fox` from `art/src`). `red-moon`: Ashfang howls before the moon.
  - `_stars.js`: the Archer's starlight (four-pointed stars, joined by lines like a picture in the sky, the blast of a string let go,
    rings seen on their edge): the `sky-*`. `_nightshade.js`: his venom (vines, leaves and flowers flat on the ground, its breath, spores):
    the `venom-*`.
  - `_volt.js`: the Mage's lightning (`bolt`: a way between two points that no two times is the same, `strike`: painted along it, `circle`: a rune
    circle that writes itself, and `fling`, `shocked`, `risen`: it leaves his staff, meets somebody, stands up out of the ground): the `volt-*`.
    `_cloud.js`: the storm cloud over the Tempest.
  - `_forge.js`: the Artificer's fire (`ball`: a ball of fire that boils, cools and leaves curls of dark smoke with a lit rim, `tongue`: a flame with a point,
    `flash`: the star at a muzzle, only forward, `nails`: iron that flies off red-hot, `scorch`: ground that glows and goes black, `cog`: a wheel of light that
    clicks round notch by notch), and `shot`, `struck`, `blast`, which make whole effects of them: the `forge-*`. `mass` lets lobes of fire, smoke or dust
    melt into one body with one light on it. `_titan.js`: what the Forge Titan does with that fire (`weight`: all its weight comes down on the ground,
    `rolls` and `dusty`: the dust it drives out, and its breath): `forge-fall`, `-stomp`, `-slam`, `-fist`, `-breath*`, `-lift`, `-boots`, `-flue`, `-puff`,
    `-tread`, `-husk`, `-ruin`. `relief` says how strongly a mass is lit (2.7; less for flying earth, or its lumps are potatoes).
  - `_plain.js`: what Lio does with the plain sword, before anybody has taught him: pale steel, dust and grass, and a light in the blade that he didn't
    know of. The `plain-*`. `apart: n` in `cut` (`_lio.js`) keeps a glint that many pixels away from the middle of him, so that none lies on his hair.
  - Drawn for the top-down camera:
    `_front` (a front as wide as the arena: `snow-front`, `wave-front`), `bell-ring`.
- `tools/export.mjs`: renders every effect in `src/fx/8bits` into the game's sheets
  (`art/sprites/fx/vfx/`, `vfx.json`). Run through `python3 build.py vfx` from `art/src`.
- `tools/render.mjs` (upstream): `node tools/render.mjs 8bits/<name> --zoom 2` writes a contact sheet
  to `records/` (ignored) to look at while drawing.
