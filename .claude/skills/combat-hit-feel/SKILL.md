---
name: combat-hit-feel
description: How a hit should feel in Keeper of the Light. Covers hit stop that freezes only the two fighters, a pure-white flash, eased knockback, decaying screen shake, impact spark, hit particles, damage numbers, kill slow-mo, and invincibility frames. Use when tuning hit_tiers in arts.json, cbHit or anything in index.html that runs when a hit lands or the hero is hurt.
---

# Hit feel and i-frames

**Spec:** the copy prompts in https://www.spritecook.ai/blog/hit-stop-hit-flash-knockback-screen-shake
and https://www.spritecook.ai/blog/invincibility-frames-2d-blink-flash. Follow `pixel-perfect`,
including its repo facts. These notes override the prompts.

## Where it lives
- **Game (Godot):** `game/scripts/actors/actor.gd` already does per-fighter hit stop (`stop_until`),
  a 2-frame pure-white flash (`shaders/flash.gdshader`), knockback eased after the freeze, and the
  decaying, rounded shake (`Game.shake_offset`). Kills freeze 150 ms. `hero.gd` has 800 ms i-frames
  (look 4: a red tint with the outline kept). Damage numbers are in `fx.gd`. Bosses (`boss.gd`) take
  no knockback, telegraph every strike with a ground marker filling in 4 hard steps, and land 80 ms of
  hit stop and a 3 px shake on Lio.
- **Preview page:** `art/sprites/fx/arts.json` → `hit_tiers` {light, heavy, crushing}: `flash_frames`,
  `knockback_px`, `hitstop_ms`, `shake_px`, `shake_ms`, `screen_tint`, `number_scale`. The page
  reads them as `T0` where a hit lands (around `index.html:725-745`). The Arts' bespoke moments also
  set `cb.stopUntil`, `cb.shake`, `cb.slowUntil` and `cb.tint` directly.
- The hero's hurt timing is `hurtAt`. Invulnerability is `h.inv` (game ms).

## Known gaps in the preview page (2026-12-10)
- `cb.stopUntil` freezes the **whole stage**. The prompt's rule is to freeze only the attacker and
  target and keep effects running, so move to a `stopUntil` per fighter.
- The flash is a 60% tint (`VFX_TONE.hitFlash`). It should be 2 frames of pure white that keep the
  alpha. In Canvas, fill white with `source-atop` on an offscreen copy.
- Our values are far below the prompt's: hit stop 0 / 40 / 40 ms, knockback 2–4 px, no shake on
  tier hits. Knockback must start *after* the freeze.

## Our choices
- Scale: the prompt's fighters are 50–70 px. Halve the distances for normal fighters (knockback
  about 6 px, sparks about 3–5 px rays). Use the full values for bosses. Screen shake stays 2–3
  screen px.
- Fast multi-hit Arts get 2–3 ticks of hit stop, not 5 (the prompt says to ask which attacks are
  which; the Arts list is in `arts.json`).
- The combat direction is aggressive and free-flowing: i-frames start at **0.7–1.0 s**, not the
  article's 1.5 s. Hero looks: the red flash with the outline kept, or the outline ring. Never swap
  animation frames.
