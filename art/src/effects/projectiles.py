"""What flies, and the small hits that lie on sheets of their own: their numbers, for sprites/fx/projectiles.json (`python3 build.py page` writes it).

Most of what Lio shoots has no sheet: the page draws his arrows, his lightning and his bolts as they fly (page/js/combat-stars.js, combat-volt.js,
combat-forge.js), and what runs along the ground as wide as it is drawn is an effect of vfx.json (`vfx`). A projectile with a sheet
(sprites/fx/projectiles/<name>.png) has one row per direction and one column per drawing: 16 steps of 22.5 degrees, from right (east), clockwise on
screen. The middle of a cell is where the projectile is, its head `lead` px ahead of that.

A hit (sprites/fx/impacts/<name>.png) is one row, played once, its middle on the point that was hit. The page has a pixelfx effect for most of
them by the same name and plays that; the game plays these.
"""


def _flies(title, by, speed, sheet=None, size=0, frames=0, fps=0, lead=0, notes=None, **more):
    """speed: tiles a second (a tile is 16 px). more: pierce, vfx, gold (the same light in every rank), impact"""
    cells = {'frame': [size, size], 'frames': frames, 'fps': fps, 'rows': 16, 'lead': lead} if sheet else {}
    return {'title': title, 'used_by': by, 'speed': speed, **({'sheet': sheet} if sheet else {}), **cells, **more, **({'notes': notes} if notes else {})}


PROJECTILES = {
    'arrow': _flies('Arrow', 'Archer: the first two shots', 18),
    'starshot': _flies('Starshot', 'Archer: combo finisher', 21, pierce=True, notes='Marks each enemy it passes'),
    'comet-draw': _flies('Comet Draw', 'Archer: full charge', 26, pierce=True, notes='across the whole screen'),
    'piercing-shot': _flies('Piercing Shot', 'Archer: half charge and Art I', 22, pierce=True),
    'volley-arrow': _flies('Volley arrow', 'Archer Art II', 18, notes='on its first hit it splits into three, 30 degrees apart, and each of those again'),
    'venom-arrow': _flies('Venom Arrow', 'Archer Art III', 17, notes='where it goes into the ground, a nightshade comes up'),
    'star-shard': _flies('Star splinter', 'Archer: Starburst throws three', 20),
    'arcane-bolt': _flies('Arcane bolt', 'Mage: the first shot and half charge', 20),
    'arcane-spark': _flies('Spark Fan', 'Mage: the second shot', 18, notes='three in a 30 degree fan, 4 tiles; 1 Static each'),
    'lightning-lance': _flies('Lightning Lance', 'Mage: full charge', 34, pierce=True, notes='14 tiles, through everything; 2 Static on each'),
    'bolt': _flies('Crossbow bolt', 'Artificer: the first two shots and half charge', 20),
    'scatter-charge': _flies('Scatter Charge', 'Artificer: combo finisher', 15, notes='it turns over on a burning fuse, and goes off on whoever it meets or where it comes down'),
    'firebrand-bolt': _flies('Firebrand Bolt', 'Artificer: full charge', 20, pierce=True, notes='8 tiles, through everything; the ground catches fire under it and burns for 3 s'),
    'ballista-bolt': _flies('Ballista bolt', 'Artificer Art II (the turret fires it)', 20, pierce=True),
    'dawn-thrust': _flies('Dawn Wave', 'Knight: full charge', 12, pierce=True, vfx='dawn-wave', impact='light-hit',
                          notes='a wave of morning light, more than 3 tiles wide, 5 tiles along the ground; Dazzles and taunts what it passes'),
    'dawn-hook': _flies('Chain of Dawn', 'Knight Art I', 20, 'projectiles/dawn-hook.png', 32, 4, 15, 12,
                        'the barbed head of a chain of light; the page draws the links back to his shield hand'),
    'flare-shot': _flies('Flare', 'Story Art Flare Slash, with the bow, the staff or the crossbow', 16, pierce=True, vfx='flare-shot', gold=True,
                         notes='a slice of the sun, 7 tiles through everything'),
    'shadow-bolt': _flies('Shadow bolt', 'Shadows: the Shooter archetype', 4.5, 'projectiles/shadow-bolt.png', 32, 8, 12, 4,
                          'slower than Lio runs, so it can be walked out of', impact='shadow-hit'),
}

# name: how many drawings, the side of a cell, pictures a second
IMPACTS = {'light-hit': (8, 32, 16), 'shadow-hit': (8, 32, 16), 'flare-hit': (8, 40, 16), 'slash-hit': (7, 32, 16), 'smash-hit': (8, 40, 16),
           'crash': (8, 80, 20), 'step-dust': (8, 64, 14), 'smoke-hop': (7, 72, 16)}


def catalogue():
    return {'directions': 'rows: 16 steps of 22.5 degrees from right (east), clockwise on screen',
            'anchor': 'the middle of a cell is where the projectile is; its head is `lead` px ahead of it',
            'speed_units': 'tiles per second (a tile is 16 px)', 'projectiles': PROJECTILES,
            'impacts': {n: {'sheet': f'impacts/{n}.png', 'frame': [size, size], 'frames': frames, 'fps': fps} for n, (frames, size, fps) in IMPACTS.items()}}
