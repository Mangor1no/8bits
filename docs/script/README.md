# Keeper of the Light — Script

> Status: first draft v0.1. Story outline lives in [`../story-bible.md`](../story-bible.md).

## Files

| File | Content | Release |
|---|---|---|
| [`arc-1-the-spark.md`](arc-1-the-spark.md) | Ch 1–3 · Humans · Wickhaven | Launch |
| [`arc-2-the-apprentice.md`](arc-2-the-apprentice.md) | Ch 4–6 · Beastkin · Mossback Hills | Launch |
| [`arc-3-the-tide.md`](arc-3-the-tide.md) | Ch 7–9 · Merfolk · Saltmere Coast | Launch |
| [`arc-4-the-frost.md`](arc-4-the-frost.md) | Ch 10–12 · Orcs · Frostpeak | Launch |
| [`arc-5-the-ember.md`](arc-5-the-ember.md) | Ch 13–15 · Dwarves · Ember Mines | Launch |
| [`arc-6-echoes.md`](arc-6-echoes.md) | Ch 16–18 · Memories · Drowned City | Update 1 |
| [`arc-7-the-unwritten.md`](arc-7-the-unwritten.md) | Ch 19–21 · Elves · Sylvanreach | Update 1 |
| [`arc-8-the-gathering-light.md`](arc-8-the-gathering-light.md) | Ch 22–24 · All races · Wickhaven | Update 2 |
| [`arc-9-the-last-light.md`](arc-9-the-last-light.md) | Ch 25–27 · Heart of Night · Finale | Update 2 |
| [`journal-pages.md`](journal-pages.md) | Aldric's torn journal pages (collectibles) | Across all |
| [`notifications.md`](notifications.md) | Local push notifications (Flick and others) | Across all |

## Structure of each chapter

Each chapter is 10 stages. Story appears at fixed points so it never blocks idle play for long.

| Beat | When | Format | Length |
|---|---|---|---|
| **Opening** | Before stage 1 | Comic, 3–4 panels | ≤ 8 bubbles |
| **Mid-chapter bark** | Stage 5 | Speech bubbles over the battle (no pause) | 1–3 bubbles |
| **Boss intro** | Stage 10, before fight | Boss portrait + lines | 1–3 bubbles |
| **Boss cleansed** | After boss | Short scene | ≤ 6 bubbles |
| **Closing** | After cleansed scene | Comic, 2–4 panels | ≤ 8 bubbles |
| **Village** | After the arc | Townsfolk lines that change | 2–4 lines |

Rules:
- **Max two short lines per bubble.** Players are idling, not reading a novel.
- Every scene is **skippable** and replayable from the Story menu.
- Barks play over combat and never pause the game.
- **Arc finales** (Ch 15, 21, 24, 27) may run longer than the usual panel limits.
- Enemies are **cleansed**, never killed. Every cleansed boss shows who they were.

## Script format

```
**PANEL 1** — Visual description in present tense.
> **SPEAKER:** Line one.
> Line two (same bubble).
> *(SPEAKER, quietly)* Stage direction in italics.
```

- `[SYSTEM]` lines are UI moments (unlocks, rank-ups, Trust changes).
- `*BOOK:*` text is the Unwritten Book. It never speaks aloud; its words **write themselves** across the screen.

## Companions in the story vs. the system

Companions travel with Lio in the story as soon as they join the scene. Their **passive bonus** activates separately, when that race reaches **Friendly (40 Trust)**. See [`../systems/races-gear-trust.md`](../systems/races-gear-trust.md).

## Voice guide

| Character | Voice | Sample |
|---|---|---|
| **Lio** | Earnest, kind, a little awkward. Gets braver every arc. Never cruel, even when angry. | "I don't have to be him. I just have to be here." |
| **Flick** | Sarcastic, quick, secretly sentimental. Deflects with jokes when hurt. | "I'm not bored. I'm *very* bored." |
| **Wren** | Competitive, blunt, loyal. Admits she's wrong — eventually. | "I had it handled." *(She did not have it handled.)* |
| **Grandma Mae** | Warm, wry, carries old sadness. | "Eat first. Save the world after." |
| **Mayor Hollis** | Pompous, proud of Aldric, slowly softens. | "This town has one hero, and he's bronze." |
| **Sage Bramble** | Very slow, very dry. Long pauses (`……`). Wise in a sideways way. | "……You're shorter than he was." |
| **Coralie** | Dramatic, curious, delighted by everything on land. | "Is that a CART? Do the round things just *go around*?" |
| **Thorga** | Blunt, few words, dry humor, fiercely fair. | "Everyone knows. Nobody saw." |
| **Kara** | Gruff, talks in forge metaphors. | "Steel's only as strong as the fire that agrees to share the anvil." |
| **Ithiel** | Formal, gentle, heavy with lifelong regret. | "Elves outlive many things. Not regret." |
| **Aldric** (memories) | Warm, confident, stubborn. Carries everything himself. | "Then I'll do it myself." |
| **The Hollow Keeper** | Few words. Archaic, weary. Old habits of care leak through. | "Your stance is wrong. Left foot forward." |
| **The Unwritten Book** | Never speaks; writes. Polite, patient, reasonable. That's what makes it scary. | *Hello, Lio.* |

## Recurring motifs

- **"Left foot forward."** — Aldric's advice to children. The Hollow Keeper says it to Lio (Arc 4); Grandma Mae recognises it (Arc 5); Aldric says it in his own memory (Arc 6); Lio says it to Pip in the epilogue.
- **The empty speech-bubble slot** — in Arc 7 Ch 21 Flick's portrait slot is empty and no companion barks play. Silence is the point.
- **The statue's inscription** — *"Humanity's Savior"* → *"One Keeper among many."*
- **Lights coming on** — each stage starts dark and brightens; in Arc 8 the whole map lights up at once.
