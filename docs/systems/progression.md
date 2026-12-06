# Progression: Level, XP and Attribute Growth

> Status: draft v0.1. Numbers come from a simple model and will be tuned in playtests.
> Related: [`hero-builds.md`](hero-builds.md) (attributes, skill tree), [`class-paths.md`](class-paths.md), [`overworld.md`](overworld.md) (the Vigil).

## Goals

| Goal | Target |
|---|---|
| Story length | About **44 active hours** for all 27 chapters (launch content, Ch 1–15: about 20 h) |
| Level at story end | **~80** |
| Level cap | **100**, reached in the post-game (~30 more active hours: Night+, Rifts, the Vigil) |
| Fast start | First 3 levels in the first 10 minutes |
| Steady middle | About **30–40 minutes per level** from Arc 2 to the end of the story |
| Skill-point timing | First class at Ch 5; Tier III of it around Ch 12; first Mastery around Ch 15; second Mastery at the story's end; everything complete at 100 |

"Active hours" include a typical player's offline Vigil: about **1 hour of play per day** plus the 8-hour offline cap.

---

## 1. Level targets by chapter

The story is tuned so a player who does the main path and some side content lands on these levels.

| Arc | Chapters | Level at arc end | Active hours (cumulative) | Avg. minutes per level |
|---|---|---|---|---|
| 1 | 1–3 | **8** | 2 | 17 (front-loaded: first levels take 2–3 min) |
| 2 | 4–6 | **14** | 5 | 30 |
| 3 | 7–9 | **21** | 9 | 34 |
| 4 | 10–12 | **28** | 14 | 43 |
| 5 | 13–15 | **37** | 20 | 40 |
| 6 | 16–18 | **44** | 24 | 34 |
| 7 | 19–21 | **53** | 29 | 33 |
| 8 | 22–24 | **65** | 36 | 35 |
| 9 | 25–27 | **80** | 44 | 32 |
| Post-game | — | **100** | ~74 | ~90 |

Hero **rank** (Wick → Keeper) stays story-driven and separate from level.

---

## 2. XP to next level

```
XP to next level (L) = 100 × L^1.5 × 1.045^L      (rounded to 10)
```

A polynomial part keeps early levels quick; the gentle exponential makes late levels feel weighty. XP **income** grows with the chapter (enemies and rewards scale), so **time per level** stays steady even as the numbers grow.

| Level | XP to next | Total XP to reach this level |
|---|---|---|
| 1 | 100 | 0 |
| 2 | 310 | 100 |
| 5 | 1,390 | 1,950 |
| 10 | 4,910 | 15,000 |
| 15 | 11,240 | 50,890 |
| 20 | 21,570 | 125,860 |
| 28 | 50,820 | 388,290 |
| 37 | 114,710 | 1,069,770 |
| 44 | 202,440 | 2,111,570 |
| 53 | 397,720 | 4,628,710 |
| 65 | 916,070 | 11,865,710 |
| 80 | 2,420,680 | 34,469,910 |
| 90 | 4,485,700 | 66,982,100 |
| 99 | 7,690,690 | 118,959,330 |
| **100** | — | **~126.7 M** |

Large numbers are shown short in the UI (*1.2M*).

### XP budget per arc

| Arc | Levels | XP needed | Active hours | XP per active hour |
|---|---|---|---|---|
| 1 | 1 → 8 | 7.8 K | 2 | ~3.9 K |
| 2 | 8 → 14 | 33 K | 3 | ~11 K |
| 3 | 14 → 21 | 106 K | 4 | ~27 K |
| 4 | 21 → 28 | 241 K | 5 | ~48 K |
| 5 | 28 → 37 | 681 K | 6 | ~114 K |
| 6 | 37 → 44 | 1.04 M | 4 | ~260 K |
| 7 | 44 → 53 | 2.52 M | 5 | ~503 K |
| 8 | 53 → 65 | 7.24 M | 7 | ~1.03 M |
| 9 | 65 → 80 | 22.6 M | 8 | ~2.83 M |
| Post | 80 → 100 | 92.2 M | ~30 | ~3.07 M |

Enemy XP per chapter is set from this table.

---

## 3. Where XP comes from

Share of each chapter's XP budget for a typical once-a-day player:

| Source | Share | Notes |
|---|---|---|
| **Shadow nests** (first clear) | 40% | 9 nests per chapter; cleared nests don't respawn |
| **Boss** (first clear) | 15% | One per chapter |
| **Quests** (story, race, NPC, mentor) | 15% | Trust quests count here |
| **The Vigil, while playing** | 15% | Runs in the background while exploring |
| **The Vigil, offline** | 15% | 30% of the online Vigil rate, up to 8 h (24 h with VIP) |
| Stray shadows at night | small | Optional, mostly for materials |

**Memory chapters (Arc 6):** the player controls Aldric, but **Lio receives the XP** from those battles (he's living the memory) and keeps earning from the Vigil.

**XP boosts available in play:** Hearth *Quick Study* (+15%), *Mae's Tea* meal (+10%), *Hollis's Chain of Office* (+60%, but no crits). XP boosts are **never sold**.

### Keeping players on pace

| Situation | Rule |
|---|---|
| **Behind** (3+ levels under the current chapter's target) | **+50% XP**: *"Lio's eager to catch up."* |
| **Far behind** (6+ levels under) | **+100% XP** |
| **Ahead** | Soft **level cap** = the current chapter's end target **+ 2**. XP past the cap is **banked** (up to 1 level) and paid out the moment the cap rises after the next boss, so level-ups pop right after a big fight. Anything past the bank turns into gold. |

This keeps skill points arriving on the story's schedule, so the class-choice moments (Ch 5 and Ch 12) land where they should.

---

## 4. What a level gives

| Per level | Amount |
|---|---|
| **Skill point** | 1 |
| **Attribute points** | 3 (free to allocate) |
| **Base stats** | Grow automatically (below) |
| Small heal | Full HP on level-up (in battle too, a small moment of relief) |

### Base stats (before attributes, gear and Training)

```
Base HP      = 100 × 1.05^(L − 1)
Base Attack  =  10 × 1.05^(L − 1)
Base Defense =   5 × 1.05^(L − 1)
```

| Level | 1 | 10 | 20 | 30 | 40 | 50 | 60 | 80 | 100 |
|---|---|---|---|---|---|---|---|---|---|
| HP | 100 | 155 | 253 | 412 | 670 | 1,092 | 1,779 | 4,720 | 12,524 |
| Attack | 10 | 16 | 25 | 41 | 67 | 109 | 178 | 472 | 1,252 |
| Defense | 5 | 8 | 13 | 21 | 34 | 55 | 89 | 236 | 626 |

Attributes, gear, Training and passives multiply on top of these. Enemy stats per chapter use the same growth rate at that chapter's target level, so a player on pace with average gear has the intended challenge.

---

## 5. Skill points on the story's schedule

Points = (level − 1) + 2 per Beacon lit + 1 per journal page found (assumes about one page every two chapters).

| Moment | Level | Points | Suggested spend | What it unlocks |
|---|---|---|---|---|
| Ch 5 (First Path) | ~11 | ~14 | Hearth 14 | Class choice; points start flowing into the first path |
| Ch 12 (Second Path) | 28 | ~41 | Hearth 14 · Path 1: 27 | First path's **Tier III** (25) is open |
| Ch 15 (launch end) | 37 | ~53 | Hearth 14 · Path 1: 39 | First **Mastery** (40) is one point away; lands in Ch 16 |
| Ch 21 | 53 | ~72 | Hearth 14 · Path 1: 50 · Path 2: 8 | First path complete |
| Ch 24 | 65 | ~88 | Hearth 14 · Path 1: 50 · Path 2: 24 | Second path Tier II |
| Ch 27 (story end) | 80 | ~105 | Hearth 15 · Path 1: 50 · Path 2: 40 | **Second Mastery** |
| Post-game | 100 | **127** | Hearth 27 · 50 · 50 | Everything |

Players can of course spend differently (e.g. split early between both paths after Ch 12).

---

## 6. Attribute growth

### Rules
- **3 free attribute points per level**, plus class path nodes (+15 primary, +10 secondary per path), gear affixes and meals (see [`hero-builds.md`](hero-builds.md#where-attribute-points-come-from)).
- Points are **pencilled until saved** at a lantern post, then permanent.
- **Before the First Path (Ch 5), every attribute and Hearth point stays movable.** Lio is still finding his way, so nothing a player does before choosing a class can make that class worse. When the class is chosen, Flick offers to re-spread them: *"Want me to tidy that up? I'm very organized. Legendary, even."*

### Gear's share
Gear attribute affixes scale with item level. A typical hero wears about **+0.65 × level** to the primary, **+0.4 × level** to the secondary and **+0.2 × level** to CON.

### Projected attributes (Flick's Picks: 55% primary · 25% secondary · 17% CON · 3% other)

| Level | Primary | Secondary | CON | Each other attribute |
|---|---|---|---|---|
| 1 | 10 | 10 | 10 | 10 |
| 11 (class chosen) | 48 | 22 | 17 | 10 |
| 20 | 68 | 42 | 24 | 11 |
| 28 | 86 | 51 | 29 | 11 |
| 37 | 107 | 62 | 36 | 12 |
| 53 | 143 | 80 | 47 | 12 |
| 65 | 170 | 94 | 56 | 13 |
| 80 | 205 | 111 | 66 | 13 |
| 100 | **~253** | **~134** | **~80** | ~14 |

*(The second path's own attribute nodes add +15/+10 wherever its attributes are, so a split pair has a few more points spread out.)*

### When milestones arrive

| Milestone | Primary | Secondary | CON |
|---|---|---|---|
| **50** | ~L12, right after picking a class | ~L27, around the Second Path | ~L58 |
| **100** | ~L33 | ~L71 | — (~L100 with CON gear) |
| **150** | ~L55 | — | — |
| **200** | ~L77, near the story's end | — | — |
| **250** | ~L99, the final reward | — | — |

So a focused player sees a **new primary milestone every arc or two**, and the last one arrives with the level cap.

### Weapon requirements on the same curve
Requirements are set so an on-pace hero can use a weapon **of their level at about 90% strength with the primary attribute alone**, and at 100% with a little gear help:

```
Requirement (item level L) ≈ 0.95 × projected primary at L
```

Second-class weapons use the second class's primary, so a split pair will run them at reduced strength until gear catches up. That is the intended cost of a split build.

---

## Open questions

- Is ~44 active hours the right story length, or should the curve be retuned for a shorter (~30 h) or longer (~60 h) campaign?
- Should overflow past the XP bank turn into gold, or into Lamp Oil?
