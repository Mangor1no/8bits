"""The class basics: combo, charge and Step, and the hit-feel tiers (docs/systems/combat.md §2).

Written into arts.json as `moves` and `hit_tiers`. Only the Mage has its set so far (the pilot);
the other classes keep their single attack until it is approved.
"""

# Hit feel: what the game does on a hit of each tier (combat.md: Hit feel)
HIT_TIERS = {
    'light': {'flash_frames': 1, 'knockback_px': 2, 'hitstop_ms': 0, 'shake_px': 0, 'shake_ms': 0,
              'screen_tint': None, 'number_scale': 1.0},
    'heavy': {'flash_frames': 2, 'knockback_px': 16, 'hitstop_ms': 60, 'shake_px': 2, 'shake_ms': 120,
              'screen_tint': None, 'number_scale': 1.2},
    'crushing': {'flash_frames': 2, 'knockback_px': 24, 'hitstop_ms': 100, 'shake_px': 4, 'shake_ms': 200,
                 'screen_tint': 'element', 'number_scale': 1.4},
}

# Each move: which hero action plays (from which frame, how fast), what it fires or plays, its tier
MOVES = {
    'staff': {
        'class': 'Mage',
        'combo': [
            {'name': 'Light bolt', 'action': 'attack', 'from_frame': 1, 'ms': 60, 'damage': 1.0,
             'tier': 'light', 'projectiles': ['light-bolt'], 'fan': [0]},
            {'name': 'Spray', 'action': 'attack', 'from_frame': 1, 'ms': 60, 'damage': 0.4,
             'tier': 'light', 'projectiles': ['spray-drop'], 'fan': [-15, 0, 15], 'range_tiles': 4,
             'applies': 'Soak'},
            {'name': 'Breaking Spout', 'action': 'cast', 'from_frame': 0, 'ms': 80, 'damage': 1.8,
             'tier': 'heavy', 'impact_on_target': 'breaking-spout', 'area_tiles': 1, 'applies': 'Soak',
             'gauge': 1, 'finisher': True,
             'notes': 'erupts under the target (or 3 tiles ahead) on the release frame; throws them back 1 tile'},
        ],
        'combo_window_ms': 450,
        'charge': {
            'action': 'cast', 'hold_frames': [0, 3], 'loop_frames': [2, 3], 'release_frame': 4,
            'effect': 'deep-charge',
            'half': {'at_ms': 300, 'damage': 1.5, 'tier': 'heavy', 'projectiles': ['light-bolt'],
                     'pierce': 1},
            'full': {'at_ms': 900, 'damage': 2.5, 'tier': 'crushing', 'projectiles': ['deep-lance'],
                     'applies': '2 Chill (Soaked: Freeze)', 'gauge': 1},
        },
        'step': {'name': 'Tide Step', 'tiles': 2.5, 'ms': 250, 'untouchable_ms': 200, 'charges': 2,
                 'recharge_ms': 1500, 'leave': 'tide-step', 'arrive': 'tide-step', 'puddle': 'tide-puddle',
                 'puddle_ms': 3000, 'perfect_window_ms': 150,
                 'primed': 'next finisher or charge comes out at once, at full'},
        'gauge': {'name': 'Swell', 'pips': 3, 'colour': '#5fd0c0',
                  'surge': 'the next Art is Surged (class-paths.md: Surged Arts)'},
        'reaction': {'name': 'Icebreak', 'trigger': 'Tide hit on a Frozen enemy', 'impact': 'icebreak',
                     'tier': 'crushing', 'damage_bonus': 1.2, 'splash_tiles': 1, 'splash_damage': 0.5},
    },
}
