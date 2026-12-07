# Art

Pixel art for *Keeper of the Light*, drawn in code so every sheet can be rebuilt and tweaked.
Style, proportions and palettes: [`docs/characters/README.md`](../docs/characters/README.md).

```
art/
├── sprites/     game-ready sheets (1x, transparent): what the game loads. Formats: sprites/README.md
├── previews/    enlarged, labelled sheets and GIFs for review; never shipped
└── src/         the drawings, and build.py, which writes both folders above
```

## Rebuild

From `art/src` (needs Pillow):

```
python3 build.py                 # everything, a few minutes
python3 build.py hero weapons    # only some parts: hero, weapons, fx, props, cast, arts
```

Everything in `sprites/` and `previews/` comes out of the build, apart from one hand-kept file,
`previews/hero/style-options.png` (the early style test that locked the look). Don't edit
generated files by hand: change the drawing in `src/` and rebuild.

## Source map (`src/`)

| Folder | Module | What it draws |
|---|---|---|
| `lib/` | `px.py` | Pixel tools: sprites, palettes, labelled preview sheets, fonts |
| `hero/` | `outfits.py` | The hero facing down: the scarf and every rank's outfit |
| | `hair.py` | Bald heads in every view; the hair styles and colours drawn over them |
| | `figure.py` | The hero in 4 directions (front from `outfits.py`, side and back views), every action, the capelet and scarf; the shared skeleton, canvas and pose tools |
| | `armory.py` | The 21 class weapons and a stance per weapon type: poses, effects, where shots leave |
| | `aura.py` | The rank aura circles under his feet |
| | `power.py` | Rank power: each rank's light over the attacks, under the shots, on the hits |
| `effects/` | `projectiles.py` | Every projectile and its impact |
| | `arts.py` | The Light Arts: every Art's effects (swings, novas, auras, the wave...) and the list of what each Art plays |
| | `summons.py` | What the Arts summon: the Rally Banner, the Ballista Turret, the Clockwork Hound, the Forge Golem |
| `props/` | `dummy.py` | The training dummy |
| `cast/` | `companions.py` | The companions, on the hero's skeleton and actions |
| | `npc.py` | Townsfolk on the same skeleton (idle, walk, talk); Wickhaven's people |
| | `beasts.py` | Animals and riders: Flick, Biscuit, Truffle, Sal, Old Mother Oak |
| | `cleansed.py` | The cleansed creatures: Grumbles, the Marshmother, the Forge Warden, Ember |
| `cast/regions/` | `mossback.py`, `saltmere.py`, `frostpeak.py`, `embermines.py`, `sylvanreach.py`, `aldric.py` | Each region's people and rides |
| `builders/` | `hero_assets.py`, `weapon_assets.py`, `fx_assets.py`, `prop_assets.py`, `cast_assets.py`, `art_assets.py` | Turn the drawings into sheets and previews; `common.py` holds the shared grid and preview tools |

## Previews (`previews/`)

| Folder | What |
|---|---|
| `hero/` | `ranks.png` (every rank on its aura), `hair.png` (styles and colours), `aura.png`, `actions/<rank>.png` (every action, 4 directions), `anim/<action>.gif` (one action, every rank) |
| `weapons/` | `lineup.png` (every weapon in his hands), `<stance>.gif` (one stance, every action, shots flying) |
| `fx/` | `projectiles.png` and `.gif` (every projectile and its impact), `rank-power.png` and `.gif` (the same attacks at every rank) |
| `props/` | `training-dummy.png`, `dummy-attacks.gif` (every class hitting the dummy, at Wick and Keeper) |
| `arts/` | `<class>.gif` (each class's Light Arts used on the dummy: `knight`, `breaker`, `assassin`, `archer`, `mage`, `artificer`, `story`), `effects.png` (every Art effect), `summons.png` |
| `companions/` | `<name>.gif`: every action, 4 directions |
| `npc/` | `<region>.png` (everyone in the region), `<region>/<name>.gif` |
