# 8bits

**Keeper of the Light** (working title): a pixel-art RPG for iOS. Explore a top-down world, fight
in real time right on the map, and follow a 9-arc story about uniting divided races. An idle layer
keeps earning while the app is closed. Fully offline.

```
docs/        the design: overview, story and script, characters and art direction, game systems
art/         the pixel art (drawn by hand and by code): game-ready sprites, review previews, and the source
game/        the game, in Godot 4.7.2 (run headless in Docker by scripts/godot)
play/        the game's web build (gh-pages serves it at /play/)
index.html   the preview page (its code in page/): every character, map, Light Art and fight, from the sprites
```

- **The game:** `scripts/play` builds it if needed and opens it in the browser. `scripts/art <parts>` runs
  the art build in Docker (with numpy and scipy) for the parts the Mac's Python can't.
  [`game/README.md`](game/README.md) has the rest: `scripts/godot test` plays the slice headless, `scripts/fights` plays every boss of the preview page with every class at several frame rates,
  `scripts/godot shots` renders screenshots, `scripts/godot web` rebuilds `play/`.
- **Design docs:** start with the [project overview](docs/overview.md); everything else is listed in
  [`docs/README.md`](docs/README.md).
- **Art:** [`art/README.md`](art/README.md) explains the folders and how to rebuild;
  [`art/sprites/README.md`](art/sprites/README.md) gives the sheet formats the game loads. To see
  the art, look in [`art/previews/`](art/previews/).
- **Preview page:** [`index.html`](index.html) shows the whole game's art live, straight from `art/sprites/`, on a phone, a
  tablet or a desktop: **Characters** (everyone in one roster: heroes, companions, townsfolk, the cleansed, every shadow
  and boss, the summons; the one you pick is seen from all eight sides at once, in every animation), **Hero** (any face,
  hair, rank, weapon and action), **Light Arts**, **Combat** (the arena sim), **Foes** (the bestiary, fought live),
  **Maps** (each area built as the game builds it, water and lava running the game's shaders, its people and shadows
  standing in it) and **Gallery** (every preview picture). Its styles are `page/style.css` (what changes with the width comes
  last) and its code plain scripts in `page/js/` sharing one scope, loaded in order by `index.html` (`core.js` first, `main.js`
  last). `ui.js` sizes every canvas to whole pixels and keeps room for the longest text, so picking something moves nothing.
  When a release changes what the scripts find in `index.html`, raise the number in `<html data-page>` and in `core.js`:
  an older `index.html` from a browser's cache is then replaced. Browsers may keep GitHub's files for 10 minutes, so
  every address carries the time of the last release (`RELEASE`), and the game's loader asks each time (`html/head_include`
  in `game/export_presets.cfg`): a new release shows at once. It is all static files: open it from disk in a browser, or publish the branch with
  GitHub Pages (root folder; `.nojekyll` is there so the files are served as they are). Its data
  is `art/previews/page-data.js`, written by the art build.
