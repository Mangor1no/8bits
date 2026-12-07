# Potions and Quest Items

> Status: draft v0.1. Numbers are placeholders for the balance pass.
> Related: [`items.md`](items.md) (gear), [`pets.md`](pets.md) (pets and pet items), [`overworld.md`](overworld.md#7-cooking) (cooking and meals).

## Buffs at a glance

Fights are real time and the player's hands are busy ([`combat.md`](combat.md)), so consumables need **at most one button in battle**: meals and tonics are taken before, and belt potions drink themselves by rule (or with the potion button).

| Kind | Used | Lasts | How many at once | In the Vigil? |
|---|---|---|---|---|
| **Meal** (cooking) | Eaten before going out | A number of battles | 1 (+1 packed lunch for the Vigil) | Packed lunch only |
| **Tonic** | Drunk from the bag | **10 battles** | **2** (different tonics) | No |
| **Belt potion** | **Drinks itself** in battle when its rule triggers, or with the **potion button** | One use | **3 belt slots**, each once per battle | No |
| **Overworld brew** | Drunk from the bag | In-game hours | 1 of each | No |

The Vigil never uses up potions, so playing offline never drains the bag.

---

## 1. Potions

### Brewing
- **Bramble teaches Lio to brew** in Arc 2 (*"Slowly. Slower. You're still rushing."*). Brewing happens where cooking does: Mae's kitchen and campfires (Mae: *"Not in my good pot."*).
- A brew is **2 herbs + 1 extra** (a race material, Shadow Ash, honey...). Recipes are learned from NPCs, found, or discovered by experimenting, like meals.
- **"Cloudy" potions:** like Lio's cooking, a brew can come out cloudy (cooking and brewing share **one kitchen skill**: the chance falls as Lio does either, and *Grandma's Kitchen* halves both): 70% strength and a murky bottle sprite (*"Cloudy Healing Draught. Probably fine."*). Bramble's own potions (sold at the Shrine of Dawn) are never cloudy.
- Potions are also sold by traders and found in chests and nests.

### Grades
Every potion comes in four grades. The grade sets the numbers; a higher grade needs that region's herbs.

| Grade | Brewable from | Strength (Healing Draught as example) |
|---|---|---|
| Minor | Arc 1 | Heal 20% HP |
| Plain | Arc 4 | Heal 30% |
| Greater | Arc 7 | Heal 40% |
| Grand | Post-game | Heal 50% |

### Herbs
| Region | Herbs |
|---|---|
| Wickhaven | Chamomile, Mint |
| Mossback Hills | Bitterroot, Mossberry |
| Saltmere | Saltwort, Sea Fennel |
| Frostpeak | Frostcap, Ice Moss |
| Cinder Desert, Ember Mines | Fire Bloom, Cinderleaf |
| Sylvanreach | Moonpetal, Silverleaf |
| Everywhere (nests) | **Shadow Ash**: makes a potion one grade stronger |

Bramble's **Grow** field ability makes picked herb spots regrow the next morning.

### Belt potions (auto-use in battle)

The belt has 1 slot in Arc 1, 2 in Arc 3 and 3 in Arc 5. Each slot holds a stack of one potion and **a rule** for when to drink it. The **potion button** in the combat controls drinks the first slot by hand; any slot still drinks at most once per battle either way. Flick sets sensible defaults; players can change the rule.

**Rules:** HP below 25 / 40 / 60% · battle start · **boss battle start** · each new wave · when an ailment hits Lio · when Resolve triggers · when a construct is destroyed · after 10 / 20 s. Every slot also has a **Bosses only** switch to save stock.

| Potion | Default rule | Effect (Plain grade) | Main herbs | Best for |
|---|---|---|---|---|
| **Healing Draught** | HP below 40% | Heal 30% HP | Chamomile, Mint | Anyone |
| **Mending Brew** | HP below 60% | Heal 25% over 6 s | Mossberry, Mint | Anyone |
| **Clearwater** | Ailment on Lio | Cleanse ailments; immune for 5 s | Sea Fennel, Chamomile | Anyone |
| **Ironbark Draught** | HP below 50% | +40% Defense for 8 s | Bitterroot, Ice Moss | Knight, Breaker |
| **Wick Draught** (rare) | Resolve triggers | +1 Resolve for this battle | Moonpetal, Shadow Ash | Anyone |
| **Fury Draught** | Boss battle start | +30% damage for 15 s | Fire Bloom, Bitterroot | Breaker, Assassin |
| **Quickwater** | Boss battle start | Light Arts come off cooldown at once | Saltwort, Moonpetal | Mage |
| **Steady-Eye Drops** | Boss battle start | +20% crit chance for 12 s | Silverleaf, Mint | Archer, Assassin |
| **Oil Can** | Construct destroyed | Rebuild it at 50% HP | Cinderleaf, Ember Ore | Artificer |
| **Rally Brew** | HP below 40% | Aura Arts +50% effect for 10 s | Chamomile, Mossberry | Knight, Mage |
| **Smoke Flask** (thrown) | HP below 25% | Dazzle every enemy for 3 s | Bitterroot, Shadow Ash | Anyone |
| **Ember Flask** (thrown) | Each new wave | 200% area Ember damage, 3 Burn | Fire Bloom, Cinderleaf | Anyone |
| **Frost Flask** (thrown) | Each new wave | 3 Chill to every enemy | Frostcap, Ice Moss | Breaker, Mage |
| **Tide Flask** (thrown) | Each new wave | Soak every enemy | Saltwort, Sea Fennel | Mage, Artificer |

Throwing flasks into each wave is how a non-Mage sets up reactions without a second class.

### Tonics (10 battles)
Drink up to **two different tonics**; they run alongside the meal.

| Tonic | Effect (Plain grade) | Main herbs |
|---|---|---|
| **Light / Wild / Tide / Frost / Ember / Star Ward** (6) | −30% damage taken from that element | One herb from that race's region + Chamomile |
| **Keen-Eye Tonic** | +8% crit chance | Silverleaf, Mint |
| **Swiftness Tonic** | +10% attack speed | Saltwort, Mossberry |
| **Giant's Tonic** | +12% max HP | Bitterroot, Frostcap |
| **Spellwater** | +15% Spell Art damage | Moonpetal, Sea Fennel |
| **Construct Oil** | +20% construct damage and HP | Cinderleaf, Fire Bloom |
| **Courage Tonic** | +15% Aura Art effect | Chamomile, Silverleaf |
| **Hunter's Tonic** | +20% ailment effect | Bitterroot, Fire Bloom |
| **Lucky Tonic** | +15% gold and item rarity | Mossberry, Moonpetal |

The **Ward** tonics pair with the boss weakness/resistance display: when a boss shows its element, the player knows which Ward to drink.

### Overworld brews (in-game hours)
| Brew | Lasts | Effect |
|---|---|---|
| **Fleetfoot** | 2 h | +30% walking speed |
| **Owl's Eye** | 3 h, night | Hidden items and dig spots shine at night |
| **Quiet Incense** | 2 h | Stray shadows keep away |
| **Lure Incense** | 2 h | Stray shadows come looking for you (for farming materials and pet eggs) |
| **Pet Tonic** | 2 h | Your lead pet's field talent works at double range ([`pets.md`](pets.md)) |

### Belt UI sketch
```
┌──────────────────────────────────┐
│ POTION BELT                      │
├──────────────────────────────────┤
│ 1 ▣ Healing Draught ×14          │
│   when HP below [40% ▾]          │
│ 2 ▣ Fury Draught ×3   ☑ Bosses   │
│   at [boss battle start ▾]       │
│ 3 ▣ Tide Flask ×9                │
│   on [each new wave ▾]           │
├──────────────────────────────────┤
│ Tonics: Frost Ward 7/10 ·        │
│         Keen-Eye 3/10            │
│ Meal: Silverleaf Cake 12/20      │
│ [Flick's Picks] [Brew]           │
└──────────────────────────────────┘
```

---

## 2. Quest items

### Rules
| Rule | |
|---|---|
| **Own tab** | Quest items sit in the **Quest** tab, with no space limit. |
| **Never lost** | They can't be salvaged, sold or given away by mistake. |
| **Who it's for** | The tooltip says who it's for (*"For: Bramble"*), and the map marks them. |
| **Delivering** | Talk to the NPC: a **Give** button appears when you carry something for them. |
| **No failing** | No timers, no fail states. "Fragile" items change how a scene plays, never whether it works. |
| **Keepsakes** | Many deliveries leave a **keepsake** behind (a thank-you, a memento). Keepsakes can go on the **shelf in Lio's room**. |

### Kinds
| Kind | What | Example |
|---|---|---|
| **Delivery** | Carry something to someone | Mae's tin of dandelion cakes, for Bramble |
| **Key item** | Opens, unlocks or changes the world | The Silver Seed; the gate key |
| **Letter or note** | Readable; often shows, doesn't tell | Aldric's letters |
| **Trade chain** | Swap along a line of NPCs | Pip's Big Trade |
| **Collectible** | Counted sets | Torn journal pages (16), each a Mastery point |
| **Keepsake** | Left after a quest; no stats | The empty cake tin |

### "Fragile" deliveries (show, don't tell)
Some deliveries change on the way:
- **Mae's dandelion cakes** (Ch 3 → Ch 4): the tin holds 6 cakes. Each battle on the way, one goes missing (the tooltip count drops; Flick has crumbs on him). Bramble's line changes with how many arrive. Even zero works: *"Ah. An empty tin. Just like Aldric used to bring."*
- **Coralie's bucket of seawater** (Arc 3): the water level drops with walking time; it's always enough.

### Story and race quest items
| Item | Kind | Got | For / used | Leaves keepsake |
|---|---|---|---|---|
| **Silver Seed** | Key | Old Mother Oak, Ch 2 | Planted at Sylvanreach, Ch 19 | — (the sapling stays in the world) |
| **Tin of dandelion cakes** | Delivery | Mae, Ch 3 | Bramble, Ch 4 | Empty cake tin |
| **Aldric's journal** | Key | Shade Sentinel, Ch 3 | Holds the torn pages | — |
| **Torn journal pages** (16) | Collectible | Hidden in the overworld, rare monster drops | Read in the journal; +1 Mastery point each | — |
| **Wooden toy guard** | Delivery | Shadowed Pip, Ch 6 | Pip | Pip's thank-you drawing |
| **Gate key** | Key | Mayor Hollis (Human quest) | Reopens Wickhaven's trade gate | Brass gate tag |
| **The Coral Court's pearls** | Delivery | Fogbound Road (Merfolk quest) | Queen Nerissa | A single pearl |
| **The Frost Banner** | Delivery | Recovered (Orc quest) | Elder Varka | Banner thread |
| **Ore in a plain sack** | Delivery | Frostpeak (Dwarf quest) | Kara, without telling her it's orc ore | The sack. Its tooltip changes later: *"She knew."* |
| **Aldric's letters** | Letter | Elise's chest, Arc 6 | Readable | — |
| **Burned seed** | Delivery | Sylvanreach (Elf quest) | The Great Tree | A silver leaf |
| **Ithiel's unfinished letter** | Letter | Ithiel (Elf quest) | Finished with Lio's help, left at the statue | A copy |

### Pip's Big Trade (trade chain, Arc 2 → Arc 5)
Pip wants to trade up. Each step is a one-line scene with that NPC.

| Step | Give | To | Get |
|---|---|---|---|
| 1 | A shiny button (from Mae's sewing tin) | Pip | A painted pebble |
| 2 | Painted pebble | Sal (Saltmere) | A spiral shell |
| 3 | Spiral shell | An orc child (Frostpeak) | A frost-iron nail |
| 4 | Frost-iron nail | Kara (Ember Mines) | A brass spring |
| 5 | Brass spring | Pip | Pip's painted-pebble keepsake for the shelf, a pouch of gold, and the button back |

### The shelf in Lio's room
Keepsakes can be placed on a shelf in Lio's bedroom (up to 24 visible). NPCs who visit comment on what's there. Mae notices the empty cake tin: *"He ate them, didn't he."*

---

## Decisions
- **Belt potions in the Vigil: no.** The Vigil never uses potions, so playing offline never drains the bag.
- **Brewing skill: shared with cooking.** One kitchen skill covers both "rustic" meals and "cloudy" potions, so there's one number to grow, not two.
