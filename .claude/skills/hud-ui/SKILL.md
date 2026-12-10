---
name: hud-ui
description: HUD and menus in pixel art. Covers a health bar with damage trail, heal chunk, shake, colour bands, a low-HP pulse and the optional sliver trick; 9-slice windows that tile and never stretch; inventory and loot slots coloured by rarity; and the chest-open loot reveal. Use when building or changing HP bars (hero, companions, bosses), the inventory, shops, the loot window or any framed panel.
---

# HUD and UI

**Spec:** the copy prompts in https://www.spritecook.ai/blog/health-bar-ui-damage-trail-low-hp-warning
and https://www.spritecook.ai/blog/pixel-art-inventory-ui-loot-window. Follow `pixel-perfect`.
These notes override the prompts.

## Our choices
- The UI is drawn at base resolution (360 × 640) in the same pixel size as the world, with pixel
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
