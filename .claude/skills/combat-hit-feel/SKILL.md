---
name: combat-hit-feel
description: How a hit should feel in Keeper of the Light. Covers hit stop that freezes only the two fighters, a pure-white flash, eased knockback, decaying screen shake, impact spark, hit particles, damage numbers, kill slow-mo, and invincibility frames. Use when tuning hit_tiers in arts.json, cbHit or anything in the preview page (page/js) that runs when a hit lands or the hero is hurt.
---

# Hit feel and i-frames

**Spec:** the copy prompts in https://www.spritecook.ai/blog/hit-stop-hit-flash-knockback-screen-shake
and https://www.spritecook.ai/blog/invincibility-frames-2d-blink-flash. Follow `pixel-perfect`,
including its repo facts. These notes override the prompts.

## Where it lives
- **Game (Godot):** `game/scripts/actors/actor.gd` already does per-fighter hit stop (`stop_until`),
  a 2-frame pure-white flash (`shaders/flash.gdshader`), knockback eased after the freeze, and the
  decaying, rounded shake (`Game.shake_offset`). `update_hit_reactions()` must run before the freeze check: the flash is
  shorter than the freeze, and it never showed until 2026-12-22. Kills freeze 150 ms. `hero.gd` has 800 ms i-frames
  (look 4: a red tint with the outline kept). Damage numbers are in `fx.gd`. Bosses (`boss.gd`) take
  no knockback, telegraph every strike with a ground marker filling in 4 hard steps, and land 80 ms of
  hit stop and a 3 px shake on Lio.
- **The marker is a shader** (`shaders/marker.gdshader`, `Boss.Marker`): a ring, or a band for a lunge, dotted while it only
  aims, white for 60 ms as it lands. Drawn pixel by pixel from script it cost 6 to 15 ms each time it filled a step, which is a
  dropped frame in a browser; now 0.04 ms. **What it shows is what it hits**: every strike asks `Marker.holds`, never a
  distance of its own (the lunge had hit 15 px beside a band 7 px wide). Check both sides: from 400 random places, who stands
  still is always hit, who walks off the red hardly ever.
- **A shader first drawn in the middle of a fight halts it** while the browser compiles it (the marker 133 ms, Lio's outline
  behind a boss 167 ms). Draw it once, showing nothing, while the screen is still closed (`Boss._ready`). A second run hides
  this, the compiled shader is cached: to see what a new player sees, change a constant in each shader first.
- **A body is never solid to Lio** (since 2026-12-22, as on the page): only walls and columns stop him, a foe's body slows him
  and eases him out again (`Hero._eased_out`). Solid boxes wedged him for good between the Gloomhound and a wall, where even
  the Step could not free him. Foes stay solid to each other. The layers are `WALLS`, `LIO`, `FOES` in `actor.gd`; whatever
  looks for Lio (an `Area2D`) needs `collision_mask = Actor.LIO`.
- Stills don't find such faults: let a scripted Lio run, step and strike for ten minutes headless (`--fixed-fps 60`) and log
  what never moves again.
- **Preview page:** `art/sprites/fx/arts.json` → `hit_tiers` {light, heavy, crushing}: `flash_frames`,
  `knockback_px`, `hitstop_ms`, `shake_px`, `shake_ms`, `screen_tint`, `number_scale`. The page
  reads them as `T0` where a hit lands (`cbHit` in `page/js/combat-engine.js`). The Arts' bespoke moments also
  set `cb.stopUntil`, `cb.shake`, `cb.slowUntil` and `cb.tint` directly.
- The hero's hurt timing is `hurtAt`. Invulnerability is `h.inv` (game ms).

## The preview page (2026-12-10)
- A tier hit freezes only the struck enemy and Lio (`e.stopUntil`, `h.stopUntil`); Arts' moments still
  freeze the stage on purpose. Knockback waits out the freeze. The flash is pure white
  (`VFX_TONE.hitFlash: 1`, `source-atop`, alpha kept). Light hits stop 33 ms (2 ticks: fast multi-hit
  attacks get fewer freeze ticks), heavy 50, crushing 80; kills 150 in the game.

## Our choices
- Scale: the prompt's fighters are 50–70 px. Halve the distances for normal fighters (knockback
  about 6 px, sparks about 3–5 px rays). Use the full values for bosses. Screen shake stays 2–3
  screen px.
- Fast multi-hit Arts get 2–3 ticks of hit stop, not 5 (the prompt says to ask which attacks are
  which; the Arts list is in `arts.json`).
- The combat direction is aggressive and free-flowing: i-frames start at **0.7–1.0 s**, not the
  article's 1.5 s. Hero looks: the red flash with the outline kept, or the outline ring. Never swap
  animation frames.
