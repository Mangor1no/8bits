---
name: hud-ui
description: HUD and menus in pixel art. Covers a health bar with damage trail, heal chunk, shake, colour bands, a low-HP pulse and the optional sliver trick; 9-slice windows that tile and never stretch; inventory and loot slots coloured by rarity; and the chest-open loot reveal. Use when building or changing HP bars (hero, companions, bosses), the inventory, shops, the loot window or any framed panel.
---

# HUD and UI

**Spec:** the copy prompts in https://www.spritecook.ai/blog/health-bar-ui-damage-trail-low-hp-warning
and https://www.spritecook.ai/blog/pixel-art-inventory-ui-loot-window. Follow `pixel-perfect`.
These notes override the prompts.

## In the game now (2027-01-02, page 78)
- **The HUD** is drawn by code in one palette of 24 colours (`scripts/art hud`: `art/src/builders/hud_art.py` -> `extras/hud.png`, `hud.json`), laid out for a phone: Lio's block upper left (portrait, level, HP with its
  damage trail, XP, steps, gold), small map and two buttons upper right, joystick and Attack under the thumbs. `hud.gd` holds the places, `hud_art.gd` draws the pieces, `hud_map.gd` the map.
- **A boss's name and bar stand on top**, between Lio's block and the right column (the user's wish); titles always appear below that place, so nothing jumps.
- **Four Art buttons** lie in an arc round Attack (with keys: tiles 1 to 4 at the lower right). A cooldown is a clock wipe in 24 steps, then a flash; the gauge is three jewels in Attack's ring, and when it is full light breaks out
  round every Art that is ready. A tap casts at the nearest foe, sliding off the button aims. 24 icons, six classes: `extras/art-icons.png`, `.json` (`art_icons.py`); the page's Arts tab uses them, too.
- **The Knight's four Arts work** (`game/scripts/actors/arts.gd`), damage and times as on the page. The other five classes have buttons only.
- **The bag** (`game/scripts/ui/bag.gd`, B or "Bag"): a nine-slice window (corners fixed, edges and middle tiled), 5 x 3 slots of 34 px in rarity colours with the notch, icons from `extras.py`. The cottage's chest opens it as the **loot reveal**: the window rises 6 px, items land 150 ms apart with the rarity's sparkles and rings, legendary flashes white. The sliver trick is not used (this bar shows its number).

## Our choices
- The UI is drawn at base resolution (640 × 360; every place is counted from the view's edges, `Game.view()`) in the same pixel size as the world, with pixel
  fonts at their native size. Bar shake is 2–3 px (the article's 28 px was on a 1160 px bar),
  rounded.
- Health-bar colour bands are **stepped** palette colours, not a live mix. The frame uses our plum
  outline `#2B2230`.
- The sliver trick (the last 40% of HP drawn as the last 10%): **ask first**, and never use it on a
  bar that shows numbers.
- Rarity colours: check them against `docs/systems/items.md` and `drops.md` before using the
  article's.
- Glows (legendary loot) are stepped rings or dithered, not smooth gradients.
- Windows are 9-slice with tiled edges, and they open by revealing or sliding, never by scaling.
