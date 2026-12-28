"""The class basics and Arts: combo, charge, Step, gauge, reaction and the four Arts, plus the hit-feel
tiers (docs/systems/combat.md §2, docs/systems/combo-brainstorm.md §0).

Written into arts.json as `flow`, `moves` and `hit_tiers`, one set of moves per hero stance.

The direction (combo-brainstorm.md §0): aggressive, free-flowing play; positioning, hitting and dodging
first; nothing that roots him for long or asks for precise inputs. `FLOW` holds the rules every class
shares. Only the Breaker and the Assassin dash in their combos.

Every hit has a `kind`:
- shot: fires `projectiles` from the weapon's spawn point (`fan` = degrees off the aim, one each);
- melee: hits everything within `reach_tiles` in an `arc_deg` arc in front; `impact_on_target` plays on each;
- ground: `impact_on_target` erupts under the target (or `ahead_tiles` in front if there is none) and hits
  everything within `area_tiles` of it;
- dash: he moves `tiles` along the aim and hits everything he passes (`impact_on_target` on each);
  `through` = he ends past the first enemy (behind it); `carry` = what he hits moves with him.
The charge reuses `cast` (hold 0-3, loop 2-3, release on 4) and the combo reuses `attack` (`run_attack`
while he moves) for every class (combat.md: animation reuse); no new hero frames. The Knight, the Breaker,
the Assassin and the Archer have been drawn anew (handdrawn/lio): their second and third blow are `back` and `third`, each with a run_ of its own, they
walk with a blow held back (`hold`), and their Step is drawn (`step`).
`swing`: [the effect, the drawing it begins with]: the light his blow draws in the air, seen from his side and
going where he goes (`swing_ms`: so long after he lets go). `gather` plays round him while he charges, `ready` at the
point of what he holds as it is full, `trail` where his Step or his dash set off, the way he went (with -near and -far beside it where
there are such, for a short and a long way), `runs` is what he is for as long as his Step takes. `acts_on`: how many
drawings until a blow does what it does (otherwise 3, a finisher 4); `release_ms`: when an Art does (otherwise 200); `lands_ms`: the same for a blow that was held back,
`frames_ms`: how long its drawings stand; `faces`: the way he looks for an Art, whoever is there.

Each Art: `slot` (I, II, III, Affinity), `cooldown_s`, what it looks like (`effects`, `projectiles`,
`summon`), its numbers, `recast` (press again for its second act; it happens by itself after
`auto_ms`), `surged` (what 3 gauge pips add) and, for the Affinity Art, the `mentor` whose spirit shows.
The preview page's Combat tab plays every one; the behaviour is described in `does`.
"""

# The rules every class shares (combo-brainstorm.md §0)
FLOW = {
    'move_while_attacking': 0.7,      # run speed while a combo hit plays (run_attack frames)
    'move_while_charging': 0.5,       # run speed while charging
    'max_root_ms': 300,               # no Art stands him still for longer
    'step_cancels': True,             # the Step cancels any attack or charge at any time
    'combo_carries_ms': 400,          # a tap this soon after a Step carries the combo on
    'tap_or_hold_ms': 150,            # held longer than this, the attack starts charging
    'perfect_counter': 'his next tap comes out at once as his finisher (Mage and Archer: their full '
                       'charge) and crits',
    'art_moment_ms': 250,             # the Affinity Art's freeze: the field dims, he is outlined
    'surge_flash_ms': 100,
    'auto_aim_tiles': {'melee': 3, 'ranged': 7},
}

HIT_TIERS = {
    'light': {'flash_frames': 1, 'knockback_px': 2, 'hitstop_ms': 33, 'shake_px': 0, 'shake_ms': 0,
              'screen_tint': None, 'number_scale': 1.0},
    'heavy': {'flash_frames': 2, 'knockback_px': 10, 'hitstop_ms': 50, 'shake_px': 2, 'shake_ms': 120,
              'screen_tint': None, 'number_scale': 1.2},
    'crushing': {'flash_frames': 2, 'knockback_px': 16, 'hitstop_ms': 80, 'shake_px': 4, 'shake_ms': 200,
                 'screen_tint': 'element', 'number_scale': 1.4},
}

CHARGE = {'action': 'cast', 'hold_frames': [0, 3], 'loop_frames': [2, 3], 'release_frame': 4}
STEP = {'ms': 220, 'untouchable_ms': 200, 'charges': 2, 'recharge_ms': 1500, 'perfect_window_ms': 150}


def _melee(name, dmg, reach, arc, impact, **kw):
    return {'name': name, 'kind': 'melee', 'action': 'attack', 'from_frame': 1, 'ms': 55, 'damage': dmg,
            'tier': 'light', 'reach_tiles': reach, 'arc_deg': arc, 'impact_on_target': impact, **kw}


def _shot(name, dmg, projectile, **kw):
    return {'name': name, 'kind': 'shot', 'action': 'attack', 'from_frame': 1, 'ms': 55, 'damage': dmg,
            'tier': 'light', 'projectiles': [projectile], 'fan': [0], **kw}


# Before he has a class (stance `sword`, the plain sword): nobody has taught him yet. Three blows, a charge and his Step, and nothing else: no gauge, no Arts, no reaction. The Characters
# tab plays them (`untaught` in arts.json).
UNTAUGHT = {
    'class': 'No class',
    'combo': [
        _melee('Swing', 1.0, 1.5, 150, 'slash-hit', swing=['plain-cut', 3]),
        _melee('Round', 1.0, 1.7, 360, 'slash-hit', action='back', swing=['plain-whirl', 3], notes='the sword takes him once round himself, and he is dizzy after it'),
        _melee('Jump', 1.6, 1.5, 90, 'smash-hit', action='third', from_frame=0, ms=70, tier='heavy', swing=['plain-chop', 3], finisher=True,
               notes='with both feet, and the sword sticks in the ground: he has to pull it out'),
    ],
    'combo_window_ms': 450,
    'charge': {**CHARGE, 'effect': None, 'gather': 'plain-gather', 'ready': 'plain-ready',
               'full': {'name': 'Spilled Light', 'kind': 'melee', 'at_ms': 600, 'damage': 2.0, 'tier': 'heavy', 'swing': ['plain-spill', 4], 'lands_ms': 70, 'reach_tiles': 2.5, 'arc_deg': 150,
                        'impact_on_target': 'smash-hit', 'notes': 'light comes to the sword that he holds up, unasked, and falls out of it as he brings it down'}},
    'step': {**STEP, 'name': 'Hop', 'tiles': 2, 'trail': 'plain-hop'},
}

MOVES = {
    'knight': {
        'class': 'Knight',
        'combo': [
            _melee('Slash', 1.0, 1.5, 150, 'slash-hit', swing=['dawn-cut', 3]),
            _melee('Backslash', 1.0, 1.5, 150, 'slash-hit', action='back', swing=['dawn-cut-back', 3]),
            _melee('Shield Bash', 1.8, 1.5, 120, 'slash-hit', action='third', from_frame=0, ms=70, tier='heavy',
                   swing=['shield-burst', 4], knockback_tiles=1, stun_ms=500, applies='Dazzle', gauge=1, finisher=True,
                   crowd={'min_enemies': 3, 'name': 'Dawn Wheel', 'action': 'wheel', 'arc_deg': 360, 'reach_tiles': 1.9,
                          'damage': 1.5, 'swing': ['dawn-wheel', 2], 'impact_on_target': 'slash-hit',
                          'applies': 'Dazzle'},
                   notes='picks itself: Shield Bash on one enemy, Dawn Wheel (a full circle cut) with 3 or more '
                         'in reach'),
        ],
        'combo_window_ms': 450,
        'charge': {**CHARGE, 'effect': None, 'gather': 'dawn-gather', 'ready': 'dawn-ready',
                   'half': {'name': 'Dawn Cleave', 'kind': 'melee', 'at_ms': 250, 'damage': 1.5, 'tier': 'heavy',
                            'swing': ['dawn-cleave', 4], 'reach_tiles': 2.2, 'arc_deg': 90, 'impact_on_target': 'smash-hit'},
                   'full': {'name': 'Dawn Burst', 'kind': 'shot', 'at_ms': 600, 'damage': 2.4,
                            'tier': 'crushing', 'swing': ['dawn-cleave', 4], 'projectiles': ['dawn-thrust'], 'fan': [0], 'pierce': True,
                            'range_tiles': 5, 'width_px': 26, 'impact': 'light-hit', 'applies': 'Dazzle, taunt 3 s', 'gauge': 1,
                            'notes': 'the cleave throws a wave of morning light 5 tiles along the ground, more than 3 tiles '
                                     'wide, through everything: no lunge'}},
        'step': {**STEP, 'name': 'Guard Step', 'tiles': 2, 'trail': 'guard-step',
                 'attack': {'what': 'shield clip', 'damage': 0.4, 'applies': 'Dazzle', 'width_px': 14},
                 'perfect': 'Parry', 'perfect_effect': 'parry', 'stagger_ms': 1000},
        'position': 'crits on Dazzled enemies',
        'gauge': {'name': 'Vow', 'pips': 3, 'colour': '#ffd45a'},
        'reaction': {'name': 'Judgement', 'trigger': 'finisher or Dawn Burst on a Dazzled enemy',
                     'impact': 'judgement', 'tier': 'crushing', 'damage_bonus': 0.8, 'stun_ms': 1000},
        'arts': [
            {'id': 'chain-of-dawn', 'name': 'Chain of Dawn', 'slot': 'I', 'cooldown_s': 6, 'action': 'cast',
             'projectiles': ['dawn-hook'], 'vfx': ['dawn-hit', 'bell-ring'], 'range_tiles': 7,
             'damage': 0.8, 'slam_damage': 0.6, 'tier': 'heavy',
             'does': 'three chains of light, each locking onto an enemy in front of him, drag them into a pile at '
                     'his feet, Dazzled and taunted 3 s; they land in a shockwave of light (a big enemy pulls him '
                     'to it instead): the set-up for a Dawn Wheel',
             'surged': 'five chains'},
            {'id': 'dawn-shield', 'name': 'Dawn Shield', 'slot': 'II', 'cooldown_s': 8, 'action': 'third',
             'projectiles': ['dawn-shield'], 'vfx': ['dawn-disc', 'dawn-hit'], 'bounces': 5, 'damage': 1.2,
             'return_damage': 0.9, 'recast': True, 'auto_ms': 2000,
             'does': 'his shield flies as a spinning disc of sunlight, bouncing between 5 enemies (Dazzle, '
                     'taunt), then hangs where it stopped; recast (or 2 s later) it flies home through everything '
                     'on the way',
             'surged': 'it hangs for 4 s spinning like a saw, then comes home'},
            {'id': 'sanctuary-bell', 'name': 'Sanctuary Bell', 'slot': 'III', 'cooldown_s': 12, 'action': 'cast',
             'effects': ['sanctuary-bell'], 'vfx': ['dawn-bell', 'dawn-pillar', 'judgement', 'bell-ring', 'dawn-ground'],
             'at_tiles': 3, 'area_tiles': 3, 'crush_tiles': 1.5, 'crush_damage': 1.6, 'stun_ms': 600,
             'damage': 1.2, 'ring_damage': 0.6, 'lasts_s': 6, 'tier': 'heavy',
             'does': 'a bell of light crashes down on the nearest enemy in a pillar of light (crushing, stuns '
                     '0.6 s) and rings: taunts everything within 3 tiles to it while a sun turns on the floor under '
                     'it; every blow on it rings it again',
             'surged': 'it rings by itself every second, and each ring heals Lio 3%'},
            {'id': 'wickhaven-stand', 'name': 'Wickhaven Stand', 'slot': 'Affinity', 'cooldown_s': 20,
             'action': 'cast', 'effects': ['ghost-shield'], 'vfx': ['dawn-pane', 'dawn-smite', 'dawn-hit'],
             'mentor': 'companions/wren.png', 'shields': 7, 'hold_ms': 2500, 'march_tiles': 3, 'damage': 1.8,
             'tier': 'crushing',
             'does': "Art moment; Wren's spirit raises a wall of seven shields of light across his facing: "
                     'nothing gets through for 2.5 s, then the wall marches 3 tiles, pushing every enemy (into '
                     'walls: Crash), and pillars of light fall on it as it bursts',
             'surged': 'the wall marches twice'},
        ],
    },
    'heavy': {
        'class': 'Breaker',
        'combo': [
            _melee('Chop', 1.0, 1.7, 90, 'frost-hit', swing=['frost-chop', 3]),
            _melee('Sweep', 1.0, 1.9, 200, 'frost-hit', action='back', swing=['frost-sweep', 3], knockback_tiles=0.5),
            {'name': 'Shoulder Charge', 'kind': 'dash', 'action': 'third', 'from_frame': 0, 'ms': 50, 'acts_on': 2,
             'damage': 1.8, 'tier': 'heavy', 'tiles': 2, 'carry': True, 'impact_on_target': 'frost-hit',
             'trail': 'frost-ram', 'applies': '1 Chill', 'gauge': 1, 'finisher': True,
             'notes': 'dashes 2 tiles shoulder first, carrying what he hits; what he slams into a wall or '
                      'another enemy Crashes'},
        ],
        'combo_window_ms': 450,
        'charge': {**CHARGE, 'effect': None, 'unstoppable': True, 'gather': 'frost-gather', 'ready': 'frost-ready',
                   'half': {'name': 'Heavy chop', 'kind': 'melee', 'at_ms': 250, 'damage': 1.6, 'tier': 'heavy',
                            'action': 'attack', 'from_frame': 3, 'lands_ms': 55, 'swing': ['frost-cleave', 3],
                            'reach_tiles': 2.2, 'arc_deg': 90, 'impact_on_target': 'frost-hit',
                            'knockback_tiles': 1},
                   'full': {'name': 'Glacier Breaker', 'kind': 'ground', 'at_ms': 600, 'damage': 2.6,
                            'frames_ms': [150, 70, 90, 90], 'swing': ['frost-cleave', 4], 'swing_ms': 110,
                            'tier': 'crushing', 'leap_tiles': 1.5, 'impact_on_target': 'glacier-breaker',
                            'area_tiles': 2, 'knockback_tiles': 1.5, 'applies': '3 Chill (Chilled: Freeze)',
                            'gauge': 1}},
        'step': {**STEP, 'name': 'Shoulder Check', 'tiles': 2, 'trail': 'frost-check',
                 'attack': {'what': 'shoulder check', 'damage': 0.5, 'knock_aside_tiles': 0.75, 'width_px': 16},
                 'perfect': 'Brace', 'perfect_effect': 'frost-hit', 'counter': 'a free Heavy chop at once'},
        'position': 'anything carried or knocked into a wall or another enemy Crashes, and a Crash always crits',
        'gauge': {'name': 'Rime', 'pips': 3, 'colour': '#5cc8f0'},
        'reaction': {'name': 'Crash', 'trigger': 'an enemy he knocks back hits another enemy or a wall',
                     'impact': 'crash', 'tier': 'crushing', 'damage_again': 0.6, 'stun_ms': 500},
        'arts': [
            {'id': 'glacier-cleave', 'name': 'Glacier Cleave', 'slot': 'I', 'cooldown_s': 6, 'action': 'back', 'release_ms': 150,
             'vfx': ['glacier-cleave', 'frost-wall', 'ice-burst'], 'reach_tiles': 3.5, 'arc_deg': 180, 'damage': 1.6,
             'tier': 'heavy', 'pillars': 5, 'wall_s': 4, 'shatter_damage': 0.8,
             'does': 'a huge swing; its arc freezes into a wall of ice for 4 s that blocks enemies; hit a pillar '
                     'and it shatters outward in shards',
             'surged': 'the wall is a full half ring (9 pillars)'},
            {'id': 'frost-quake', 'name': 'Frost Quake', 'slot': 'II', 'cooldown_s': 8, 'action': 'cast', 'frames_ms': [50, 50, 50, 50, 180, 70, 90, 90],
             'vfx': ['frost-quake', 'frost-quake-12'], 'leap_tiles': 1.5, 'area_tiles': 3, 'damage': 1.4,
             'cracks': 6, 'crack_tiles': 4, 'erupt_ms': 500, 'erupt_damage': 1.0, 'tier': 'heavy',
             'does': 'he leaps and lands (3 tiles round him); cracks race out in a 6-point star, and 0.5 s later '
                     'spikes burst all along them (2 Chill)',
             'surged': 'twelve cracks'},
            {'id': 'blizzard', 'name': 'Blizzard', 'slot': 'III', 'cooldown_s': 12, 'action': 'back',
             'vfx': ['blizzard-1', 'blizzard-2', 'blizzard-3', 'glacier-breaker'], 'lasts_s': 4, 'tick_ms': 300, 'damage': 0.4, 'sizes_px': [28, 38, 48],
             'grow_every': 4, 'end_damage': 1.5, 'tier': 'heavy',
             'does': 'a transform: he spins as a storm that moves with him and pulls enemies in; it grows with '
                     'every few hits (3 sizes) and ends by hurling everything outward',
             'surged': 'starts at the biggest size'},
            {'id': 'avalanche', 'name': 'Avalanche', 'slot': 'Affinity', 'cooldown_s': 20, 'action': 'cast', 'release_ms': 240, 'frames_ms': [50, 50, 50, 50, 80, 70, 110, 110],
             'vfx': ['frost-cleave', 'snow-front', 'ice-burst'], 'mentor': 'companions/thorga.png', 'roll_ms': 1600,
             'damage': 2.0, 'statue_s': 4, 'shatter_damage': 1.5, 'tier': 'crushing',
             'does': "Art moment; Thorga's spirit roars at the top of the screen and a wall of snow rolls down "
                     'the whole field: everything it buries is a frozen statue that shatters when hit, '
                     'breaking its neighbours too',
             'surged': 'a second avalanche rolls back up'},
        ],
    },
    'daggers': {
        'class': 'Assassin',
        'combo': [
            _melee('Cut', 0.7, 1.4, 120, 'fang-hit', ms=45, swing=['fang-cut', 3]),
            _melee('Cut', 0.7, 1.4, 120, 'fang-hit-back', ms=45, action='back', swing=['fang-cut-back', 3]),
            {'name': 'Fang Dash', 'kind': 'dash', 'action': 'third', 'from_frame': 0, 'ms': 45, 'acts_on': 2,
             'damage': 1.6, 'tier': 'heavy', 'tiles': 2, 'through': True, 'trail': 'fang-dash', 'swing': ['fang-wings', 2],
             'impact_on_target': 'fang-x', 'applies': '2 Rend', 'gauge': 1, 'finisher': True,
             'notes': 'through the target to its back, cutting an X; hits from behind always crit'},
        ],
        'combo_window_ms': 450,
        'charge': {**CHARGE, 'effect': None, 'gather': 'fang-gather', 'ready': 'fang-ready',
                   'half': {'name': 'Lunge', 'kind': 'dash', 'at_ms': 250, 'damage': 1.4, 'tier': 'heavy',
                            'tiles': 1.5, 'trail': 'fang-dash', 'frames_ms': [110, 30, 80, 80], 'swing': ['fang-bite', 4],
                            'impact_on_target': 'fang-hit'},
                   'full': {'name': 'Pounce', 'kind': 'dash', 'at_ms': 600, 'damage': 2.4, 'tier': 'crushing',
                            'tiles': 3, 'through': True, 'trail': 'fang-dash', 'frames_ms': [170, 70, 90, 90],
                            'swing': ['fang-bite-far', 4], 'swing_ms': 60, 'impact_on_target': 'fang-maul', 'gauge': 1}},
        'step': {**STEP, 'name': 'Shadow Step', 'tiles': 3, 'charges': 3, 'leave': 'shade-puff',
                 'arrive': 'shade-out', 'runs': 'shade-leap', 'trail': 'shade-trail',
                 'attack': {'what': 'shadow puff', 'damage': 0.4, 'applies': '1 Rend', 'radius_px': 18},
                 'perfect': 'Ghost', 'perfect_effect': 'fang-x', 'counter': 'he reappears behind the attacker'},
        'position': 'hits from behind always crit',
        'gauge': {'name': 'Frenzy', 'pips': 3, 'colour': '#ff9a3a'},
        'reaction': {'name': 'Bloodlet', 'trigger': 'finisher or Pounce on an enemy with 5 Rend',
                     'impact': 'fang-rend', 'tier': 'crushing', 'damage': 'all remaining Rend at once, +50%'},
        'arts': [
            {'id': 'fox-step', 'name': 'Fox Step', 'slot': 'I', 'cooldown_s': 5, 'action': 'cast', 'release_ms': 120,
             'frames_ms': [40, 40, 40, 180, 40, 90, 80, 80], 'vfx': ['fox-comes', 'fox-leap', 'fox-blaze', 'fang-x'], 'tiles': 4, 'damage': 1.5, 'tier': 'heavy',
             'does': 'he turns into a fox of fire and runs 4 tiles through the line, clawing each; the ground burns behind him; '
                     'a kill resets it',
             'surged': 'no cooldown for 4 s'},
            {'id': 'thousand-cuts', 'name': 'Thousand Cuts', 'slot': 'II', 'cooldown_s': 10, 'action': 'attack',
             'vfx': ['fang-cut', 'fang-lines', 'fang-open'], 'reach_tiles': 3, 'stop_ms': 500, 'cuts': 3,
             'damage': 0.6, 'tier': 'crushing',
             'does': 'time stops (0.5 s, the field goes grey): he blinks between all enemies within 3 tiles, leaving red '
                     'after-images and lines of light that hang on them, then every cut opens at once (1 Rend each)',
             'surged': 'twice the cuts, and the after-images strike once more'},
            {'id': 'red-fox', 'name': 'Red Fox', 'slot': 'III', 'cooldown_s': 14, 'action': 'cast',
             'vfx': ['fox-comes', 'fox-run', 'fox-stand', 'fox-bite', 'fox-goes'], 'lasts_s': 6, 'echo': 0.6, 'kill_adds_s': 1,
             'does': 'a fox of fire runs beside him and leaps at whoever he hits (60% of the blow again); a kill adds '
                     '1 s',
             'surged': 'two foxes'},
            {'id': 'pack-hunt', 'name': 'Pack Hunt', 'slot': 'Affinity', 'cooldown_s': 20, 'action': 'cast',
             'vfx': ['red-moon', 'fox-comes', 'fox-run', 'fox-bite', 'fang-maul', 'fang-jaws'], 'mentor': 'npc/mossback/ashfang.png', 'foxes': 3, 'max_foxes': 8,
             'damage': 1.5, 'execute_below': 0.15, 'tier': 'crushing',
             'does': "Art moment; a red moon rises, Ashfang howls before it and foxes of fire run for the enemies; each "
                     'ends one under 15% HP between its jaws, with its own freeze, and every kill sends another fox',
             'surged': 'five foxes'},
        ],
    },
    'bow': {
        'class': 'Archer',
        'combo': [
            _shot('Arrow', 1.0, 'arrow', range_tiles=7, swing=['sky-loose', 3], impact='sky-hit'),
            _shot('Arrow', 1.0, 'arrow', range_tiles=7, action='back', swing=['sky-low', 3], impact='sky-hit'),
            _shot('Starshot', 1.7, 'starshot', action='third', from_frame=0, ms=70, tier='heavy', pierce=True, applies='Mark',
                  gauge=1, finisher=True, range_tiles=9, swing=['sky-star', 0], impact='sky-pierce'),
        ],
        'combo_window_ms': 450,
        'charge': {**CHARGE, 'effect': None, 'gather': 'sky-gather', 'ready': 'sky-ready',
                   'half': {'name': 'Drawn arrow', 'kind': 'shot', 'at_ms': 250, 'damage': 1.5, 'tier': 'heavy',
                            'projectiles': ['piercing-shot'], 'fan': [0], 'pierce': True, 'swing': ['sky-loose', 4], 'impact': 'sky-pierce'},
                   'full': {'name': 'Comet Draw', 'kind': 'shot', 'at_ms': 600, 'damage': 2.6, 'tier': 'crushing',
                            'projectiles': ['comet-draw'], 'fan': [0], 'pierce': True, 'range_tiles': 14,
                            'gauge': 1, 'swing': ['sky-comet', 4], 'frames_ms': [110, 80, 80, 80], 'impact': 'sky-crash'}},
        'step': {**STEP, 'name': 'Backflip', 'tiles': 2.5, 'backwards': True, 'trail': 'sky-flip', 'arrive': 'sky-land',
                 'attack': {'what': 'backflip arrow', 'damage': 0.5, 'projectile': 'arrow'},
                 'perfect': 'Hawk Eye', 'perfect_effect': 'sky-eye', 'counter': 'a Comet Draw at once'},
        'position': 'arrows fire at full power on the run; a piercing shot crits every enemy after the first; '
                    'Marked enemies crit',
        'gauge': {'name': 'Focus', 'pips': 3, 'colour': '#c8e0ff'},
        'reaction': {'name': 'Starburst', 'trigger': 'Comet Draw or Starshot on a Marked enemy',
                     'impact': 'sky-burst', 'tier': 'crushing', 'damage_bonus': 0.6, 'shards': 3,
                     'shard_damage': 0.6},
        'arts': [
            {'id': 'pinning-shot', 'name': 'Pinning Shot', 'slot': 'I', 'cooldown_s': 6, 'action': 'third',
             'projectiles': ['piercing-shot'], 'vfx': ['sky-loose', 'sky-pierce', 'sky-nail'], 'range_tiles': 9, 'damage': 1.6,
             'pin_ms': 1500, 'tier': 'heavy',
             'does': 'a heavy arrow pierces the line and carries the first enemy back until it hits a wall: '
                     'pinned by its shadow (stunned 1.5 s); hits on a pinned enemy count as a Crash',
             'surged': 'carries every enemy on the line'},
            {'id': 'split-arrow', 'name': 'Split Arrow', 'slot': 'II', 'cooldown_s': 7, 'action': 'attack', 'release_ms': 150,
             'projectiles': ['volley-arrow'], 'vfx': ['sky-loose', 'sky-split', 'sky-hit'], 'splits': 3, 'generations': 2, 'damage': 0.9, 'tier': 'light',
             'does': 'one arrow; on its first hit it splits into 3, and each of those splits again',
             'surged': 'one more generation'},
            {'id': 'venom-bloom', 'name': 'Venom Bloom', 'slot': 'III', 'cooldown_s': 10, 'action': 'back', 'release_ms': 150,
             'projectiles': ['venom-arrow'], 'vfx': ['sky-low', 'venom-seed', 'venom-field', 'venom-breath', 'venom-wither', 'venom-hit', 'venom-spread'], 'lasts_s': 5,
             'spit_ms': 600, 'reach_tiles': 3.25, 'damage': 0.3,
             'does': 'where the arrow goes into the ground a nightshade comes up, its vines 6.5 tiles wide: for 5 s it '
                     'breathes every 0.6 s, and everything on them takes Venom; an enemy that dies '
                     'Envenomed bursts, and its neighbours have it (contagion)',
             'surged': 'two flowers'},
            {'id': 'starfall', 'name': 'Starfall', 'slot': 'Affinity', 'cooldown_s': 20, 'action': 'cast', 'faces': 'up',
             'projectiles': ['comet-draw'], 'vfx': ['sky-comet', 'sky-hunter', 'sky-fall'], 'mentor': 'companions/ithiel.png',
             'delay_ms': 900, 'damage': 1.8, 'tier': 'crushing',
             'does': "Art moment; one arrow straight up out of the screen, Ithiel's spirit beside him; the Hunter stands "
                     'up in the sky, star by star, draws his bow, and a star falls on every enemy on screen (Marked '
                     'ones first, +60%); every crit sends another',
             'surged': 'a second wave'},
        ],
    },
    'staff': {
        'class': 'Mage',
        'combo': [
            _shot('Arcane bolt', 1.0, 'arcane-bolt', range_tiles=7, swing=['volt-loose', 3], impact='volt-hit'),
            _shot('Spark Fan', 0.4, 'arcane-spark', action='back', fan=[-15, 0, 15], range_tiles=4, applies='1 Static',
                  swing=['volt-fan', 3], impact='volt-spark'),
            # its rune writes itself under them while he lifts his staff (tells), and goes off as it comes down
            {'name': 'Rune Burst', 'kind': 'ground', 'action': 'third', 'from_frame': 0, 'ms': 70,
             'damage': 1.8, 'tier': 'heavy', 'swing': ['volt-stamp', 4], 'impact_on_target': 'volt-rise', 'tells': True,
             'under_target': True, 'area_tiles': 1.5, 'ahead_tiles': 3, 'applies': '2 Static', 'gauge': 1, 'finisher': True,
             'knockback_tiles': 1},
        ],
        'combo_window_ms': 450,
        'charge': {**CHARGE, 'effect': None, 'opens': 'volt-open', 'gather': 'volt-gather', 'ready': 'volt-ready',
                   'half': {'name': 'Charged bolt', 'kind': 'shot', 'at_ms': 250, 'damage': 1.5, 'tier': 'heavy',
                            'projectiles': ['arcane-bolt'], 'fan': [0], 'pierce': True, 'swing': ['volt-loose', 4], 'impact': 'volt-pierce'},
                   'full': {'name': 'Lightning Lance', 'kind': 'shot', 'at_ms': 600, 'damage': 2.5, 'tier': 'crushing',
                            'projectiles': ['lightning-lance'], 'fan': [0], 'pierce': True, 'range_tiles': 14,
                            'applies': '2 Static', 'gauge': 1, 'swing': ['volt-cast', 4], 'frames_ms': [110, 80, 80, 80],
                            'impact': 'volt-crash'}},
        'step': {**STEP, 'name': 'Blink', 'tiles': 2.5, 'leave': 'volt-out', 'arrive': 'volt-in',
                 'attack': {'what': 'rune', 'rune': 'volt-trap', 'rune_ms': 3000, 'applies': '1 Static, slow'},
                 'perfect': 'Primed', 'perfect_effect': 'volt-primed', 'counter': 'an instant Lightning Lance'},
        'position': 'reactions: 5 Static, then any Static hit is Overload',
        'gauge': {'name': 'Arcana', 'pips': 3, 'colour': '#c684ff'},
        'reaction': {'name': 'Overload', 'trigger': 'a Static hit on an enemy already at 5 Static',
                     'impact': 'volt-over', 'tier': 'crushing', 'damage_bonus': 1.2, 'arc_tiles': 2,
                     'arc_damage': 0.5, 'stun_ms': 500},
        'arts': [
            {'id': 'chain-lightning', 'name': 'Chain Lightning', 'slot': 'I', 'cooldown_s': 5, 'action': 'attack', 'release_ms': 150,
             'vfx': ['volt-cast', 'volt-pierce'], 'leaps': 3, 'reach_tiles': 7, 'leap_tiles': 4, 'leap_ms': 90,
             'damage': 1.3, 'grows': 0.3, 'tier': 'heavy',
             'does': 'a bolt from the staff strikes the nearest enemy and leaps on to the next, up to 3, growing '
                     '+30% each leap (1 Static each); cast at a Ball Lightning, it leaps to everything the ball holds',
             'surged': 'leaps 6 times'},
            {'id': 'storm-rune', 'name': 'Storm Rune', 'slot': 'II', 'cooldown_s': 8, 'action': 'third',
             'vfx': ['volt-stamp', 'volt-seal-open', 'volt-seal', 'volt-seal-hot', 'volt-boom'], 'area_tiles': 2,
             'arm_ms': 2500, 'tick_ms': 1000, 'tick_damage': 0.2, 'damage': 1.8, 'stun_ms': 1000, 'tier': 'crushing',
             'does': 'a rune circle writes itself on the floor under the target; for 2.5 s it slows what stands on '
                     'it and adds 1 Static a second, then it goes off and lightning falls into it: 180% to everything '
                     'on it, stunned 1 s (2 Static). Rune Burst or Lightning Lance landing on it sets it off at once; '
                     'going off under a Ball Lightning, it bursts the orb in a ring of lightning',
             'surged': 'three runes in a row, going off one after another'},
            {'id': 'ball-lightning', 'name': 'Ball Lightning', 'slot': 'III', 'cooldown_s': 12, 'action': 'back', 'release_ms': 150,
             'vfx': ['volt-fan', 'volt-ball', 'volt-ball-burst'], 'lasts_s': 4, 'pull_tiles': 2.5, 'tick_ms': 400,
             'zaps': 3, 'damage': 0.35, 'burst_damage': 1.5, 'tier': 'heavy',
             'does': 'a crackling orb drifts out and hangs in the air, pulling enemies in and zapping the three '
                     'nearest (1 Static); then it bursts',
             'surged': 'two orbs that pull toward each other, lightning arcing between them'},
            {'id': 'tempest', 'name': 'Tempest', 'slot': 'Affinity', 'cooldown_s': 20, 'action': 'cast', 'frames_ms': [60, 60, 340, 340, 80, 80, 80, 80],
             'vfx': ['volt-cloud-far', 'volt-cloud-near', 'volt-land'], 'mentor': 'npc/saltmere/maris.png', 'storm_ms': 1600, 'strikes': 12, 'area_tiles': 1.9,
             'damage': 1.5, 'stun_ms': 500, 'tier': 'crushing',
             'does': "Art moment; Maris's spirit raises both hands, a storm cloud comes in over the field and lightning "
                     'hammers it: a bolt on every enemy and more around them (3 Static, stunned 0.5 s)',
             'surged': 'a second storm'},
        ],
    },
    'crossbow': {
        'class': 'Artificer',
        'combo': [
            _shot('Bolt', 1.0, 'bolt', range_tiles=6, swing=['forge-loose', 3], impact='forge-hit'),
            _shot('Bolt', 1.0, 'bolt', action='back', range_tiles=6, swing=['forge-low', 3], impact='forge-hit'),
            # a charge on a burning fuse: it goes off on whoever it meets, or where it comes down (bursts)
            _shot('Scatter Charge', 1.7, 'scatter-charge', action='third', from_frame=0, ms=70, tier='heavy',
                  swing=['forge-burst', 4], impact='forge-scatter', bursts=True, area_tiles=2, applies='2 Burn', gauge=1,
                  finisher=True, range_tiles=6),
        ],
        'combo_window_ms': 450,
        'charge': {**CHARGE, 'effect': None, 'opens': 'forge-open', 'gather': 'forge-gather', 'ready': 'forge-ready',
                   'half': {'name': 'Cranked bolt', 'kind': 'shot', 'at_ms': 250, 'damage': 1.5, 'tier': 'heavy',
                            'projectiles': ['bolt'], 'fan': [0], 'pierce': True, 'swing': ['forge-loose', 4], 'impact': 'forge-pierce'},
                   'full': {'name': 'Firebrand Bolt', 'kind': 'shot', 'at_ms': 600, 'damage': 2.3,
                            'tier': 'crushing', 'projectiles': ['firebrand-bolt'], 'fan': [0], 'pierce': True,
                            'range_tiles': 8, 'swing': ['forge-cast', 4], 'frames_ms': [80, 90, 80, 80], 'impact': 'forge-crash',
                            'leave': 'forge-line', 'leave_ms': 3000,
                            'applies': '1 Burn, and 1 more every 0.5 s in the fire', 'gauge': 1}},
        'step': {**STEP, 'name': 'Smoke Hop', 'tiles': 2.5, 'leave': 'forge-hop', 'arrive': 'forge-land',
                 'attack': {'what': 'mine', 'drop': 'forge-mine', 'arm_ms': 400, 'damage': 1.2,
                            'applies': '2 Burn', 'area_tiles': 2, 'max': 3},
                 'perfect': 'Countermeasure', 'perfect_effect': 'forge-primed', 'counter': 'the mine blows at once'},
        'position': 'enemies that chase him walk into his mines and fire lines',
        'gauge': {'name': 'Heat', 'pips': 3, 'colour': '#f05a1c'},
        'reaction': {'name': 'Overheat', 'trigger': 'finisher or Firebrand Bolt on an enemy with 8+ Burn',
                     'impact': 'forge-over', 'tier': 'crushing', 'damage': 2.0, 'area_tiles': 3},
        'arts': [
            {'id': 'bouncing-bomb', 'name': 'Bouncing Bomb', 'slot': 'I', 'cooldown_s': 6, 'action': 'third',
             'summon': 'forge-bomb', 'vfx': ['forge-burst', 'forge-bounce', 'forge-boom'], 'bounces': 3,
             'hop_tiles': 1.5, 'damage': 0.6, 'final_damage': 1.5, 'blast_tiles': 2, 'final_blast_tiles': 3.5, 'tier': 'heavy',
             'does': 'the bomb bounces 3 times, hotter each time, a small blast on each bounce and a big one at the end; it '
                     'bounces off walls',
             'surged': 'it splits into 3 bombs at the last bounce'},
            {'id': 'ballista-turret', 'name': 'Ballista Turret', 'slot': 'II', 'cooldown_s': 6, 'action': 'cast', 'frames_ms': [50, 90, 110, 110], 'last_frame': 3,
             'summon': 'ballista-turret', 'projectiles': ['ballista-bolt'], 'vfx': ['forge-land', 'forge-snap', 'forge-hit'], 'lasts_s': 12, 'fire_ms': 800,
             'damage': 0.6, 'max': 2, 'beam_tick_ms': 300,
             'does': 'a turret builds itself and fires piercing bolts (1 Burn), 9 tiles; place two and a rope of fire joins '
                     'them, burning what crosses it',
             'surged': 'the rope pulses and burns twice as fast'},
            {'id': 'chain-mines', 'name': 'Chain Mines', 'slot': 'III', 'cooldown_s': 10, 'action': 'back', 'release_ms': 150,
             'summon': 'forge-mine', 'vfx': ['forge-low', 'forge-mine'], 'mines': 5,
             'damage': 1.5, 'chain_ms': 120, 'blast_tiles': 2, 'spread_tiles': 2.25, 'tier': 'heavy',
             'does': 'five mines in a cluster on the target (one on it, four round it); when one blows its fuses run '
                     'to the ones next to it: a chain of blasts rippling through the cluster',
             'surged': 'the chain runs back once more'},
            {'id': 'forge-titan', 'name': 'Forge Titan', 'slot': 'Affinity', 'cooldown_s': 24, 'action': 'cast',
             'mentor': 'companions/kara.png', 'lasts_s': 10,
             'vfx': ['forge-fall', 'forge-fist', 'forge-slam', 'forge-breath', 'forge-stomp', 'forge-ruin'],
             # what it does (page/js/combat-titan.js). An area is as wide to each side as it says, and about two thirds as deep: it lies on the ground
             'fall': {'name': 'Titan lands', 'ms': 230, 'damage': 2.0, 'tier': 'crushing', 'area_tiles': 4.25, 'applies': '2 Burn'},
             'blows': [{'name': 'Titan hammer', 'action': 'punch', 'acts_ms': 167, 'busy_ms': 350, 'damage': 2.0, 'tier': 'heavy', 'applies': '2 Burn'},
                       {'name': 'Titan fist', 'action': 'left', 'acts_ms': 167, 'busy_ms': 350, 'damage': 2.0, 'tier': 'heavy', 'applies': '2 Burn'},
                       {'name': 'Titan slam', 'action': 'slam', 'acts_ms': 250, 'busy_ms': 440, 'damage': 3.0, 'tier': 'crushing', 'area_tiles': 4, 'applies': '3 Burn', 'finisher': True}],
             'resets_ms': 700,
             'breath': {'name': 'Fire breath', 'tick_ms': 200, 'damage': 0.75, 'tier': 'light', 'applies': '1 Burn', 'leave_ms': 2600},
             'hop': {'name': 'Rocket hop', 'ms': 300, 'tiles': 3, 'damage': 1.5, 'tier': 'heavy', 'area_tiles': 2.75, 'applies': '1 Burn'},
             'bursts': {'name': 'Titan blows up', 'after_ms': 330, 'damage': 3.0, 'tier': 'crushing', 'area_tiles': 5.25, 'applies': '2 Burn'},
             'does': "Art moment; Kara's spirit whistles, and a stove on two legs falls out of the sky over him. He drives it for 10 s: tap for "
                     'its hammer, its fist, and both of them through the floor; hold, and it breathes fire for as long as he holds; his Step is a hop on two jets that lands on them',
             'surged': 'there is too much fire in it: he leaps out, and it blows up'},
        ],
    },
}
