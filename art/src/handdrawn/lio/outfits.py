"""What he wears at each rank (docs/characters/main-cast.md): each is a whole outfit from those who taught him, with a shape and a colour of its own. Under it all is the same boy, with the same red scarf, hooded
capelet and lantern. A rank is a shape (what drawing.py lays) and a table of colours; two of them share a shape: Flickering is Torch gone violet, and the Keeper's coat is the Beacon's with trim in six colours."""
from .palette import PAL, ramp

SHAPE = {'wick': 'wick', 'spark': 'spark', 'flame': 'flame', 'blaze': 'blaze', 'torch': 'torch', 'flickering': 'torch', 'beacon': 'coat', 'keeper': 'coat'}
GOLD6 = dict(zip('ÒÓÔÕÖØ', [(255, 212, 90)] * 6))
COLOURS = {
    'wick': {},
    # hearth orange, from the Beastkin
    'spark': {**ramp('abcde', '#6A2618', '#A8421E', '#D8652A', '#F39246', '#FFC47E'), **ramp('ÀÁÂÃ', '#B4906A', '#E0C8A2', '#F8EAD0', '#FFFFFF'), **ramp('7890', '#33231F', '#54392C', '#7A563C', '#A47C54'),
              **ramp('56', '#A87C52', '#F4E4C8'), **ramp('yzAB', '#35211F', '#5A3A2A', '#845A38', '#B08250')},
    # sea teal and white, from the Merfolk
    'flame': {**ramp('abcde', '#123E4A', '#1B6A72', '#2A9A96', '#54CAB8', '#B4F2DE'), **ramp('ÀÁÂÃ', '#8CA4B8', '#C2D6E0', '#EEF7F7', '#FFFFFF'), **ramp('7890', '#7C8CA6', '#B2C0D0', '#E2EAEE', '#FFFFFF'),
              **ramp('ÌÍÎÏ', '#2C5634', '#4C8A46', '#8CC060', '#FFD0C0'), **ramp('yzAB', '#5A3626', '#8A5A34', '#B88448', '#E0B070')},
    # ice blue and wolf fur, from the Orcs
    'blaze': {**ramp('abcde', '#23406E', '#3A6AA8', '#66A0D8', '#A4D2F4', '#E6F6FF'), **ramp('ÀÁÂÃ', '#8E96B8', '#C8D0E4', '#F2F5FB', '#FFFFFF'), **ramp('7890', '#2A3148', '#434E6C', '#65749A', '#94A4C4'),
              **ramp('yzAB', '#4A3226', '#76503A', '#A67A54', '#D2AA7C')},
    # ember red, leather and iron, from the Dwarves
    'torch': {**ramp('abcde', '#4E161C', '#8A2624', '#C0422E', '#E8703E', '#FFB070'), **ramp('CDEF', '#3E2620', '#6E4630', '#9E6C42', '#CE9E62'), **ramp('7890', '#2A2026', '#46343A', '#6A5048', '#907060'),
              **ramp('yzAB', '#2E1E1E', '#54382C', '#805636', '#AE7E4E')},
    # the same, touched by the shadow: violet, and embers glow in its cracks
    'flickering': {**ramp('abcde', '#2A1A4E', '#452E7E', '#6A4AB0', '#9470DC', '#CDB4FF'), **ramp('CDEF', '#1E1632', '#382A56', '#5A4688', '#826CB8'), **ramp('7890', '#1E1832', '#302850', '#4A3E74', '#6E60A0'),
                   **ramp('yzAB', '#1A142C', '#2E2448', '#4A3C70', '#7260A0'), **ramp('GHIJK', '#170F2A', '#281A48', '#432C70', '#684A9E', '#9A78CE'), **ramp('fgh', '#9A3A1E', '#F07A30', '#FFBE68'),
                   **ramp('ÈÉÊË', '#2C2148', '#54487E', '#9288C4', '#E4DAFF'), **ramp('MN', '#9A6AE0', '#F2E4FF'), **ramp('ÌÍÎÏ', '#1E1632', '#382A56', '#5A4688', '#FF8A3D'), 'Ù': (255, 138, 61), 'L': (20, 12, 40)},
    # white and gold: the Keeper's coat
    'beacon': {**ramp('abcde', '#8C86A4', '#BDB6C8', '#E4DFE6', '#FBF8F0', '#FFFFFF'), **ramp('fgh', '#A06A1C', '#E6AE3C', '#FFE288'), **ramp('7890', '#5C6A88', '#8696B0', '#B4C2D4', '#DEE8F0'),
               **ramp('yzAB', '#6E4416', '#A8741E', '#DCA83C', '#FFE08A'), **ramp('GHIJK', '#7C769A', '#ABA5C0', '#D8D4E2', '#F8F5F0', '#FFFFFF'), 'L': (84, 78, 122), **ramp('ÌÍÎÏ', '#A06A1C', '#E6AE3C', '#FFE288', '#FFF6D0'), **GOLD6},
}
COLOURS['keeper'] = {**COLOURS['beacon'], **ramp('ÒÓÔÕÖØ', '#FFD45A', '#E8803C', '#3FB0A4', '#7FC8F0', '#E0583A', '#B4A0E8')}
RANKS = list(COLOURS)


def palette(rank):
    return {**PAL, **COLOURS[rank]}


SKIRTS = {                                          # (up, front, back, side), from the hem up
    'wick': ((-2.5, 4.2, 4.0, 4.7), (-1.2, 3.8, 3.6, 4.2), (.9, 3.3, 3.1, 3.8)),
    'spark': ((-3.4, 5.0, 5.0, 6.0), (-1.0, 4.7, 4.8, 6.0), (2.0, 4.4, 4.6, 5.8), (5.0, 3.8, 4.2, 5.0)),
    'blaze': ((-3.9, 4.9, 4.8, 5.4), (-2.4, 4.6, 4.4, 5.1), (.9, 3.5, 3.3, 4.0)),
    'coat': ((-5.0, 5.0, 5.4, 5.7), (-3.0, 4.5, 4.7, 5.1), (-1.0, 3.9, 3.8, 4.4), (.9, 3.4, 3.2, 3.9)),
}
