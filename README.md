# 8bits

**Keeper of the Light** (working title): a pixel-art RPG for iOS. Explore a top-down world, fight
in real time right on the map, and follow a 9-arc story about uniting divided races. An idle layer
keeps earning while the app is closed. Fully offline.

```
docs/        the design: overview, story and script, characters and art direction, game systems
art/         the pixel art (PixelLab and code): game-ready sprites, review previews, and the source
game/        the game, in Godot 4.7.2 (run headless in Docker by scripts/godot)
play/        the game's web build (gh-pages serves it at /play/)
index.html   the preview page (its code in page/): every character, map, Light Art and fight, from the sprites
```

- **The game:** `scripts/play` builds it if needed and opens it in the browser. `scripts/art <parts>` runs
  the art build in Docker (with numpy and scipy) for the parts the Mac's Python can't.
  [`game/README.md`](game/README.md) has the rest: `scripts/godot test` plays the slice headless,
  `scripts/godot shots` renders screenshots, `scripts/godot web` rebuilds `play/`.
- **Design docs:** start with the [project overview](docs/overview.md); everything else is listed in
  [`docs/README.md`](docs/README.md).
- **Art:** [`art/README.md`](art/README.md) explains the folders and how to rebuild;
  [`art/sprites/README.md`](art/sprites/README.md) gives the sheet formats the game loads. To see
  the art, look in [`art/previews/`](art/previews/).
- **Preview page:** [`index.html`](index.html) shows the whole game's art live, straight from `art/sprites/`:
  **Characters** (everyone in one roster: heroes, companions, townsfolk, the cleansed, every shadow and boss, the
  summons; each in every animation and direction), **Maps** (each area built as the game builds it, water and lava
  running the game's shaders, its people and shadows standing in it), **Hero** (any face, hair, rank, weapon and
  action), **Light Arts**, **Combat** (the arena sim), **Foes** (the bestiary, fought live) and **Gallery** (every
  preview picture). Its code is plain scripts in `page/js/` sharing one scope, loaded in order by `index.html`
  (`core.js` first, `main.js` last), and its styles `page/style.css`. Browsers may keep GitHub's files for 10 minutes, so
  every address carries the time of the last release (`RELEASE`), and the game's loader asks each time (`html/head_include`
  in `game/export_presets.cfg`): a new release shows at once. It is all static files: open it from disk in a browser, or publish the branch with
  GitHub Pages (root folder; `.nojekyll` is there so the files are served as they are). Its data
  is `art/previews/page-data.js`, written by the art build.
