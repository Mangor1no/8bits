# Art

Pixel art for *Keeper of the Light*, drawn in code so it can be rebuilt and tweaked.
Style, sizes and rules: [`docs/characters/README.md`](../docs/characters/README.md).

| Folder | What |
|---|---|
| `src/` | The drawings. `px.py` (sprite and sheet tools), `hero3.py` (the hero's front: scarf, every rank outfit), `hair.py` (the hero's bald heads in every view and the hair styles and colours drawn over them), `rpg.py` (the hero in 4 directions: front from `hero3.py`, side and back views, every action; the hooded capelet and the long scarf end), `kits.py` (the hero's weapons: the 21 base weapons and a stance per weapon type, with their poses and effects), `aura.py` (rank aura circles), `crew.py` (the companions on the hero's skeleton: same frames, anchor and actions), `npc.py` (village people on the same skeleton: idle, walk, talk), `mossback.py` (the beastkin of Mossback Hills), `saltmere.py` (Saltmere: Dunn, the caravan, merfolk riding barrels and the shell carriage), `frostpeak.py` (the orcs; the old runner in his sled), `embermines.py` (the dwarves; Dagny on her beetle), `sylvanreach.py` (the elves), `aldric.py` (young and old Aldric), `giants.py` (the cleansed creatures: Grumbles, the Marshmother, the Forge Warden, Ember), `beasts.py` (Flick, Biscuit, Truffle, Sal in her barrel, Old Mother Oak), `build.py` (writes everything below) |
| `sprites/hero/` | Game-ready hero sheets, one per look and rank: `male-wick.png` … `female-keeper.png`. 64 × 56 frames. Each action is 4 rows (down, left, right, up): idle 10, run 8, attack 8, run attack 8, hurt 5, death 7, so 24 rows (no walk), frames left to right. These hold the plain sword and the starting hair. The game builds the hero from layers, the same frames: per stance (`sword`, `knight`, `heavy`, `daggers`, `bow`, `staff`, `crossbow`) a bald `<stance>/base/<look>-<rank>.png` and `<stance>/hair/<style>-<rank>.png`, and per weapon `weapons/<slug>-back.png` and `weapons/<slug>-front.png`. Draw weapon back → base → hair → weapon front; any weapon and style on either look. Weapon previews in `concepts/weapons/`. |
| `sprites/crew/` | Companion sheets (`wren.png`, `bramble.png`, `coralie.png`, `thorga.png`, `kara.png`, `ithiel.png`), laid out like the hero's. Preview GIFs with every action in `concepts/crew/`. |
| `sprites/npc/` | Village sprites (Wickhaven and Mossback Hills so far): one block of 4 rows (down, left, right, up) per action: idle 10, walk 8, talk 6. `old-mother-oak.png` is 96 × 80 frames, anchor (48, 74), one row each for idle 8 and talk 6. Previews in `concepts/npc/` (`lineup-<region>.png`, one GIF each). |
| `sprites/aura/` | Game-ready aura circles, Blaze to Keeper: 3 different frames of 64 × 56 in a row, looping. |
| `concepts/` | Preview sheets and animated GIFs for review (enlarged, labelled). Not for the game. |

**Anchor.** Hero and aura frames share one anchor: the ground under the hero at **(32, 46)**. Draw the aura, then the hero, at the same position.

**Rebuild.** From `art/src`: `python3 build.py` (needs Pillow).
