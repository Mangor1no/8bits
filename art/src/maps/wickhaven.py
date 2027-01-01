"""Wickhaven and its outskirts (chapters 1 to 3): 6144 x 2880, seventy-seven screens.

The town lies in the middle, under the cliff that the river falls over: 2260 x 1390 px, some fifty houses of all sizes along winding streets, a market place, a mill on the river, a chapel on its hill, a green, gardens,
and those who live there going about their day. No wall runs round it, the land itself shuts it in: Mae's hill and a knoll in the west, the mill brook in the east, and in the south shoulders of rock, between
which the great gate stands (shut at night). Where the road from west to east comes in and goes out there are only two piers with lanterns, and a guard. The land rises northwards in terraces, with stairs between them: Mae's meadow in the west, over it the quarry, the ruined
tower and the high stones; the fallen chapel on its own hill; and the Whispering Woods, which begin east of the river and climb to the last clearing. South-west
lie the fields, south-east the mere with its island. The further from the gate, the stronger the shadows.

What we learnt from Stardew Valley's maps (measured, not copied): no more than half of a map is grass; earth is a quarter of it; every place is shut in by a
cliff, a fence, water or bushes and is about something; open grass is light, the grass under trees dark."""
import functools
import math

import numpy as np
from PIL import Image
from scipy import ndimage

from maps import flora as F
from maps import pieces as P
from maps import camps
from maps import houses as Q
from maps import life
from maps.kit import Land, bake, named, noise, ramped, rgb, tiled, trim, vendor

W, H = 6144, 2880
GATE = (3000, 2420)                                                             # the great gate, in the south
# how wide what one walks on is: the roads from town to town, the paved streets, the lanes of the town, what feet have trodden to the camps, the path to a door. (Lio is 20 px broad)
ROAD, STREET, LANE, TRAIL, DOOR = 100, 92, 58, 50, 32

# hunting grounds: name, x, y, radius, the shadows' level, who, how many of them at once
GROUNDS = [                                                                         # where the shadows camp: name, middle, half its width, the level of those who live there, who, how many
    # a camp is as big as the screen or bigger, for one stays: its shadows come back out of their dens as fast as they fall (game/scripts/levels/region.gd)
    ('The Goose Meadow', 2250, 2630, 290, 1, ['gloomling', 'murk-slime'], 22),
    ('The Orchard', 1240, 1190, 250, 2, ['gloomling', 'shadow-crow'], 20),
    ('The Washing Stones', 4384, 1462, 212, 2, ['murk-slime', 'gloomling'], 18),
    ('The Bean Field', 1550, 2620, 260, 3, ['shadow-crow', 'shadow-scarecrow'], 20),
    ('The Miller\'s Field', 3350, 2650, 280, 3, ['shadow-crow', 'murk-slime'], 22),
    ('The Turnip Field', 800, 2600, 245, 4, ['shadow-scarecrow', 'gloomling'], 20),
    ('The Heron Pond', 620, 1592, 205, 4, ['murk-slime', 'dusk-hare'], 18),
    ('The South Wood', 3880, 2712, 212, 5, ['gloom-wolf', 'shadow-crow'], 18),
    ('The Burnt Farm', 270, 2716, 205, 6, ['shadow-scarecrow', 'snuffer'], 18),
    ('The Boar Slope', 1590, 728, 236, 6, ['thorn-boar', 'dusk-hare'], 20),
    ('The Mere Shore', 4560, 2190, 226, 6, ['murk-slime', 'gloom-wolf'], 20),
    ('The Old Sawmill', 3050, 590, 300, 7, ['thorn-boar', 'snuffer'], 24),
    ('The Birch Glade', 4330, 500, 268, 7, ['gloom-wolf', 'gloomling'], 22),
    ('The Old Quarry', 790, 580, 268, 8, ['mine-shade', 'thorn-boar'], 22),
    ('The Fallen Chapel', 2105, 380, 262, 8, ['long-night-shade', 'silent-ghost'], 22),
    ('The Hollow Way', 4900, 1330, 276, 9, ['gloom-wolf', 'snuffer'], 24),
    ('The Mushroom Ring', 4920, 640, 276, 10, ['shadow-crow', 'dusk-hare', 'rot-stag'], 24),
    ('The Drowned Graves', 5776, 2230, 290, 11, ['long-night-shade', 'night-drummer', 'silent-ghost'], 24),
    ('The High Stones', 240, 215, 194, 12, ['hollow-knight', 'long-night-shade'], 16),
    ('The Lantern Grove', 5860, 1590, 214, 12, ['rot-treant', 'rot-stag', 'gloom-wolf'], 18),
    ('The Last Clearing', 5800, 190, 238, 14, ['rot-treant', 'thorn-archer', 'hollow-knight'], 22),
]
SPOTS = [*[(2946, 1690), (3074, 2486), (2640, 730), (1590, 1980), (1290, 2210), (1100, 776), (2190, 640), (4270, 2106), (4354, 760), (5264, 1480), (5430, 2170), (5494, 640)],           # the lantern posts,
         *[(4010, 700), (2330, 260), (380, 400), (600, 396), (6090, 330), (6054, 1740), (5014, 2516), (4504, 2560), (60, 2846), (260, 1180), (2470, 250), (4310, 2690), (4090, 1120), (1950, 1090), (5984, 2600), (4844, 880),
           (5070, 96), (3950, 2412), (112, 2440)]]                              # the chests; the last three wait where a footbridge leads: beyond the brook, under the town's hill, on the western isle
LAIRS = [('gloomhound', 4824, 1780), ('thornmother', 5444, 780), ('sentinel', 1400, 230)]


def build():
    L = Land(W, H, 27)
    rng = np.random.default_rng(5)

    terraces(L)
    town_hills(L)
    waters(L)
    ways(L)
    grounds(L)
    L.shore(-9, 20)
    the_fall(L)
    hill_starts(L)
    for n, x, y, r, lv, who, many in GROUNDS:                                       # (no wood right at a camp: one has to get out of it on every side)
        L.clear(x, y, r * 1.3, r * 0.68 * 1.4)
    for n, x, y in LAIRS:
        L.clear(x, y, 170, 120)

    who = people(sheets())
    village(L, rng)
    mae(L)
    farms(L, rng)
    places(L, rng)
    camp = camps.build(L, GROUNDS)
    L.light(46, [*[(g[1], g[2], g[3] * 1.12, g[3] * 0.78) for g in GROUNDS], (3000, 1240, 1180, 300), (3000, 1720, 1240, 800), (1470, 1600, 230, 150), (2260, 2640, 260, 130), (3380, 2620, 260, 130), (3000, 600, 260, 150), (2620, 320, 230, 110), (4274, 1580, 170, 130), (4464, 700, 200, 130), (1420, 760, 230, 120), (2100, 380, 250, 170), (1130, 1640, 220, 110), (4584, 2230, 200, 110),
                 (780, 1300, 200, 130), (5884, 210, 230, 130), (5744, 1290, 200, 100), (250, 240, 210, 140), (4034, 1450, 90, 330), (1400, 240, 230, 150), (4324, 2340, 200, 100), (1640, 1260, 130, 280), (620, 1640, 260, 90), (2240, 2700, 170, 100), (3784, 2360, 150, 100), (4154, 1240, 90, 160), (5104, 300, 230, 110),
                 (4674, 1600, 170, 90), (4024, 2740, 240, 90), (700, 900, 200, 60), (3524, 760, 130, 120), (4584, 250, 150, 110), (5084, 2200, 170, 90), (5964, 1000, 170, 90), (5984, 2180, 130, 120), (200, 1000, 170, 70),
                 (1250, 1300, 120, 90), (140, 2180, 120, 60), (5024, 1160, 160, 60)])
    L.shown += [(x, y, 22, 34 if i < 12 else 20) for i, (x, y) in enumerate(L.spots)]
    meadows(L)
    marks(L, camp)
    nature(L, rng)

    posts, chests = L.spots[:12], L.spots[12:]
    extra = {
        'region': 'wickhaven', 'chapters': [1, 2, 3], 'spawns': {'start': [3010, 1740], 'gate': [3000, 2480], 'village': [3010, 1740], 'from_arena': [3000, 2480]},
        'posts': [list(p) for p in posts],
        'people': who, 'beasts': beasts(),
        'grounds': [{'name': g[0], 'at': [g[1], g[2]], 'r': g[3], 'level': g[4], 'kinds': g[5], 'many': g[6], 'camp': c} for g, c in zip(GROUNDS, camp)],
        'lairs': [{'boss': n, 'at': [x, y]} for n, x, y in LAIRS],
        'chests': [{'pos': [x, y]} for x, y in chests],
        'exits': [{'to': 'mossback', 'spawn': 'start', 'rect': [0, 1990, 10, 110]}, {'to': 'sylvanreach', 'spawn': 'start', 'rect': [6134, 1330, 10, 120]},
                  {'to': 'saltmere', 'spawn': 'start', 'rect': [2920, 2870, 140, 10]}]}
    sky = {'forecast': {'day': 'clear', 'afternoon': 'rain', 'night': 'snow'}}
    bake('wickhaven', 'Wickhaven', L, sky, extra)


def terraces(L):
    """The high ground, the highest first."""
    L.hill([(5324, -80), (5324, 260), (5404, 340), (5664, 340), (5744, 420), (6224, 420), (6224, -80)], 76)                       # the last clearing
    L.hill([(1780, 170), (2360, 170), (2430, 240), (2430, 490), (2340, 580), (1880, 580), (1780, 480)], 64)                        # the chapel's hill
    L.hill([(-80, -80), (1640, -80), (1640, 390), (1560, 470), (1210, 470), (1130, 390), (1130, 290), (440, 290), (440, 390), (360, 470), (-80, 470)], 84)
    L.hill([(-80, -90), (6224, -90), (6224, 960), (5584, 960), (5494, 1040), (5124, 1040), (5024, 940), (4664, 940), (4584, 1020), (4284, 1020), (4194, 930),
            (3954, 930), (3894, 985), (3744, 985), (3674, 930), (3560, 930), (3480, 985), (3230, 985), (3150, 925), (2760, 925), (2680, 990), (2340, 990), (2260, 930), (1900, 930), (1820, 1000), (1640, 1000), (1540, 900), (1300, 900), (1220, 820), (640, 820), (560, 900), (160, 900), (80, 970), (-80, 970)], 84)
    L.hill([(-80, 700), (1700, 700), (1760, 1100), (1760, 1650), (1680, 1730), (1140, 1730), (1060, 1810), (520, 1810), (440, 1750), (-80, 1750)], 64)   # Mae's meadow
    L.hill([(5584, 1520), (6224, 1520), (6224, 1850), (5844, 1850), (5764, 1780), (5584, 1780), (5504, 1700), (5504, 1600)], 60)


def waters(L):
    """The tarn, the river, its fall into the village, the mere; Heron Pond; the brook from the Lantern Pool; the mill brook, which is the town's eastern edge."""
    L.stream([(3924, -40), (3844, 160), (3744, 330)], (70, 100))
    L.pool(3744, 470, 210, 120)
    L.stream([(3744, 540), (3724, 700), (3800, 880), (3812, 1010)], (92, 148))
    L.stream([(3812, 960), (3812, 1090)], (146, 136))
    L.pool(3802, 1118, 122, 56)
    L.stream([(3806, 1100), (3768, 1160), (3730, 1210), (3664, 1300), (3640, 1460), (3640, 1700), (3698, 1840), (3704, 1950), (3650, 2060), (3640, 2180), (3650, 2300), (3650, 2440)], (74, 62))
    L.stream([(3650, 2400), (3710, 2490), (3900, 2510), (4180, 2450), (4460, 2450), (4724, 2500)], (62, 130))
    L.pool(4146, 1070, 34, 20)                                                      # the mill brook comes out from under the cliff
    L.stream(BROOK, (30, 54))
    L.pool(2620, 300, 150, 70)
    L.pool(4944, 2530, 500, 220)
    L.pool(5304, 2440, 230, 150)
    L.stream([(5284, 2600), (5424, 2740), (5484, 2920)], (150, 130))
    L.island(4964, 2520, 130, 62)
    L.pool(470, 1290, 230, 130)
    L.pool(610, 1370, 120, 66)
    L.pool(5714, 1170, 150, 70)
    L.stream([(5664, 1190), (5544, 1280), (5454, 1400), (5424, 1560), (5394, 1800), (5354, 2000), (5324, 2330)], (44, 62))

    L.pool(5104, 250, 130, 64)
    L.stream([(5104, 290), (5004, 380), (4884, 330), (4724, 200), (4664, -40)], (40, 60))
    L.pool(4674, 1600, 96, 48)
    L.pool(4210, 2770, 130, 52)
    L.stream([(300, 1340), (180, 1450), (90, 1560), (-40, 1580)], (46, 60))
    L.stream([(-40, 2340), (120, 2330), (210, 2440), (140, 2560), (-40, 2600)], (56, 56))


def ways(L):
    """The roads. Before the gate they all meet. How wide: see ROAD (what one walks on has to look like it, 3 to 7 tiles; at half of that they were threads)."""
    way = L.way
    way([(3000, 2400), (3000, 2480)], ROAD)
    L.spread(3000, 2506, 190, 66)
    way([(1960, 2040), (1840, 2066), (1740, 2074), (1560, 2040), (1180, 2090), (760, 2030), (380, 2080), (-40, 2040)], ROAD, rough=9)      # west
    way([(4120, 2050), (4190, 2054), (4260, 2048), (4374, 2010), (4644, 1950), (4924, 1934)], ROAD, rough=8)                 # east, over the river
    way([(4924, 1934), (5144, 1780), (5224, 1560), (5444, 1440), (5824, 1430), (6184, 1390)], ROAD - 14, rough=8)                               # through the woods
    way([(3000, 2480), (2960, 2580), (3020, 2740), (2990, 2920)], ROAD, rough=8)                                             # south
    way([(1560, 2050), (1480, 1900), (1470, 1700)], ROAD - 24)                                                                                  # to Mae's
    # where carts go now and then there are two ruts: to the farms, the quarry and the old sawmill
    L.ruts([(1180, 2090), (1230, 2240), (1200, 2400), (1380, 2500), (1540, 2580)])
    L.ruts([(1200, 2400), (1040, 2420), (900, 2400)])
    L.ruts([(960, 1440), (1060, 1200), (1010, 980), (1000, 860)])
    L.ruts([(2100, 690), (2500, 740), (2760, 670), (2900, 620)])
    # nobody has made a way to the camps of the shadows. What leads there are lanes trodden through the tall grass: they wind, part, end at some find, and where one
    # loses itself, the wind in the grass goes on (the grass: meadows)
    lane = L.lane
    lane([(1480, 1690), (1390, 1640), (1330, 1470), (1160, 1480), (1040, 1420), (900, 1400), (800, 1340)])                               # Mae's meadow, the pond
    lane([(1160, 1480), (1190, 1400), (1240, 1300)], TRAIL - 6)                                                                                 # the orchard
    lane([(900, 1400), (760, 1490), (640, 1460), (420, 1500), (260, 1300), (260, 1190)], TRAIL - 10)                                             # round the pond, to a find
    lane([(1000, 870), (940, 760), (880, 640)])                                                                                          # the quarry
    lane([(640, 640), (480, 690), (330, 660), (280, 580), (280, 440), (250, 260)])                                                       # up to the high stones
    lane([(1000, 860), (1150, 800), (1260, 850), (1400, 770), (1560, 830), (1700, 780), (1860, 830), (2010, 760), (2100, 690), (2100, 420)])   # boar slope, the chapel
    lane([(1400, 770), (1440, 660), (1400, 570), (1400, 440), (1400, 260)])                                                              # the ruined tower
    lane([(900, 2400), (850, 2480), (800, 2560)], TRAIL)                                                                                    # the farms
    lane([(800, 2600), (660, 2690), (540, 2630), (430, 2660), (300, 2700)], TRAIL - 6)
    lane([(4600, 1960), (4530, 2060), (4560, 2180)])                                                                       # down to the mere
    lane([(4354, 2014), (4390, 1920), (4300, 1830), (4330, 1720), (4290, 1610), (4390, 1470), (4414, 1340), (4380, 1230), (4424, 1160), (4424, 980), (4380, 860), (4330, 700), (4330, 540)])   # into the woods
    lane([(4330, 540), (4520, 600), (4640, 520), (4760, 600), (4920, 640), (5120, 640), (5200, 740), (5320, 700), (5444, 780)])
    lane([(5444, 780), (5560, 740), (5640, 620), (5584, 500), (5584, 330), (5700, 250), (5884, 210)])
    lane([(4330, 540), (4200, 600), (4080, 560), (3984, 480)], TRAIL - 6)
    lane([(5224, 1560), (5120, 1500), (5060, 1400), (4960, 1450), (4864, 1390), (4720, 1300), (4584, 1360), (4414, 1340)])
    lane([(5060, 1400), (5160, 1300), (5300, 1260), (5324, 1180), (5324, 1000), (5380, 900), (5444, 780)], TRAIL - 6)
    lane([(5504, 1440), (5600, 1420), (5640, 1340), (5744, 1300)], TRAIL - 6)
    lane([(4924, 1934), (5020, 2050), (5144, 2060), (5230, 2100), (5354, 2090), (5470, 2140), (5564, 2130), (5650, 2210), (5776, 2240)])
    lane([(5824, 1430), (5880, 1540), (5830, 1640), (5924, 1720)], TRAIL - 10)
    lane([(2990, 2560), (3120, 2560), (3210, 2640), (3380, 2640), (3500, 2700), (3640, 2650), (3780, 2720), (3920, 2700)])
    lane([(2980, 2540), (2820, 2590), (2700, 2540), (2560, 2620), (2430, 2600), (2260, 2640), (2100, 2660), (1960, 2590), (1800, 2620), (1690, 2560), (1540, 2580)])
    lane([(2900, 620), (3120, 640), (3320, 660), (3460, 600), (3600, 650), (3732, 640), (3880, 620), (3984, 560), (4060, 560)])
    lane([(4824, 1940), (4860, 1870), (4824, 1780)], TRAIL - 6)
    lane([(4640, 520), (4590, 400), (4612, 250), (4576, 140), (4650, 112), (4750, 112), (4860, 96), (4960, 130)], TRAIL - 10)                    # over the brook, up to a meadow with a tarn
    lane([(4440, 2196), (4340, 2206), (4250, 2196), (4130, 2196), (4070, 2260)], TRAIL - 10)                                                 # to the bank under the town's hill
    lane([(300, 2090), (210, 2170), (90, 2220), (60, 2300), (60, 2380), (96, 2420)], TRAIL - 10)                                              # to the isle in the west
    for x, y0, y1, wide in ((5584, 330, 424, 76), (2100, 570, 652, 84), (1956, 566, 652, 70), (2246, 566, 652, 70), (280, 460, 562, 72), (1400, 460, 560, 76), (1008, 810, 912, 84), (1470, 1720, 1800, 84), (4424, 1010, 1112, 80), (5324, 1030, 1130, 76)):
        L.stair(x, y0, y1, wide)


def grounds(L):
    """The places' own ground (the camps bring theirs: maps/camps.py)."""
    for x, y, rx, ry in ((1470, 1690, 170, 44), (780, 570, 290, 160), (2100, 420, 190, 110), (3984, 450, 80, 60)):
        L.spread(x, y, rx, ry)
    for x, y, rx, ry in ((1400, 240, 150, 86), (4824, 1780, 120, 70), (5444, 780, 150, 80), (250, 240, 140, 84)):
        L.spread(x, y, rx, ry, 'trod')


def sheets():
    import json, os
    from maps.kit import SPRITES
    c = json.load(open(os.path.join(SPRITES, 'npc', 'cast.json')))
    return {p['sheet'] for p in c['companions'] + c['people']}


# ---- the town


def house(L, h, x, base):
    """A house out in the country, with a light over its door."""
    im = h['im']
    L.put(im, x, base, (im.width - 14, 54), lit=P.PANES, what='house').update(roof=True, box=(50, 0))
    for dx, up in h['fires']:
        L.move('smoke', x + dx, base - up, foot=base + 1)
    for dx in h['doors'][:1]:
        L.lamp(x + dx, base - 2, 78, '#ffcc8c', strong=0.6)
    L.free[base - im.height + 10:base + 14, max(0, x - im.width // 2 - 10):x + im.width // 2 + 10] = True


WET = ['#1c1a2c', '#33293a', '#524242', '#735743', '#94724a', '#b89458', '#dcc084']                              # the cliff's stone, wet


def the_fall(L):
    """The river comes down into the town: boulders stand in its lip, hold it on both sides and lie in the pool below."""
    top, foot, left, right = L.fall(3812, rocks=((3786, 15), (3851, 10)))
    for i, (x, y, w, h, wet) in enumerate(((3786, top + 9, 34, 28, True), (3851, top + 7, 22, 18, True),
                                           (left - 4, top + 16, 44, 40, False), (left - 34, top + 4, 34, 28, False), (left - 58, top - 4, 22, 18, False), (right + 6, top + 18, 48, 42, False), (right + 40, top + 6, 34, 30, False),
                                           (left - 2, top + 54, 32, 30, True), (right + 6, top + 58, 30, 28, True),
                                           (left - 12, foot + 12, 54, 46, False), (left - 50, foot + 24, 40, 32, False), (left - 78, foot + 38, 26, 20, False), (right + 14, foot + 14, 56, 48, False), (right + 52, foot + 26, 38, 30, False), (right + 80, foot + 42, 24, 20, False),
                                           (3748, foot + 48, 28, 21, True), (3872, foot + 42, 23, 17, True), (3728, foot + 66, 17, 13, True))):
        if i > 14:                                                                 # it stands in the pool: a little island, and so the water has a white line round it
            L.island(x, y - h * 0.24, w * 0.46, h * 0.30)
        L.put(F.boulder(70 + i, w, h, WET if wet else None, wet=wet), x, y, (int(w * 0.8), 10))
    for i, (x, y) in enumerate(((left - 66, top - 8), (right + 62, top - 6), (left - 92, foot + 30), (right + 96, foot + 34), (left - 22, top - 14))):
        L.put((BUSH + DARK_BUSH)[i], x, y, (34, 13))
    L.clear(3806, foot + 40, 186, 92)
    L.clear(3812, top - 70, 170, 60)
    L.clear(3654, foot + 100, 62, 44)                                              # one can sit there for a while
    L.put(life.bench(), 3650, foot + 116, (32, 8), form=7)


def hill_starts(L):
    """Where the rock of a hill's side begins, a boulder and a bush stand: it doesn't rise out of the grass as a line."""
    for i, (x, y, side) in enumerate(L.starts):
        L.put(F.boulder(90 + i, 38, 32), x, y + 14, (30, 10))
        L.put(F.stone(96 + i, 22, 18), x + side * 22, y + 24, (16, 8))
        L.put(DARK_BUSH[i % 3], x - side * 24, y + 6, (34, 13))


def street_lamp(L, x, y):
    """It burns at night: its glass is alight, a glow is round its head, and its pool lies on the ground right under it."""
    L.put(P.lamp_post(), x, y, (6, 4), lit=P.LAMP_GLASS)
    L.lamp(x, y - 2, 94, up=51)


def bridge(L, x, y, long, wide):
    """A bridge from west to east, its middle at x, y, as wide as the way that runs over it: the deck lies on the ground, the near rail stands before whoever crosses."""
    far, near, deck = P.bridge(long, wide)
    more, x0, x1 = deck - 25, x - long // 2, x - long // 2 + long
    top = y - 26 - more // 2
    foot = top + more + 40
    L.stamp(far, x0, top)
    L.put(near, x, foot, None, sun=False)
    L.water[top + 12:foot - 3, x0 + 4:x1 - 4] = False
    L.free_way[top + 10:foot - 1, x0:x1] = True
    L.road[top + 12:foot - 3, x0 + 2:x1 - 2] = True
    L.blocks += [[x0 + 4, top + 4, long - 8, 6], [x0 + 4, foot - 2, long - 8, 6]]


def planter(i):
    """A round tub of stone, full of flowers."""
    tub = P.drum(26, 8, 10, ('#c3d0de', '#54342c', '#46292a'))
    im = Image.new('RGBA', (34, 34))
    im.alpha_composite(tub, (4, 34 - tub.height))
    for j, (x, y) in enumerate(((11, 19), (22, 19), (16, 22))):
        b = BLOOMS[(i * 2 + j) % 6][j % 3]
        im.alpha_composite(b, (max(0, x - b.width // 2 + 1), y + 3 - b.height))
    return named('planter', im)


class Room:
    """What stands in the town was put there by hand, but not on the streets: whoever would stand on one goes to the nearest place beside it."""
    def __init__(self, L, box=(1560, 860, 4420, 2560)):
        self.L, self.box = L, box
        self.look()

    def look(self):
        L, (x0, y0, x1, y1) = self.L, self.box
        full = (L.road | L.cobble | L.water | L.solid | L.face)[y0:y1, x0:x1]
        self.sum = np.pad(full.astype(np.int64).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        self.away = ndimage.distance_transform_edt(~(L.road | L.cobble)[y0:y1, x0:x1])
        from PIL import ImageDraw
        market = Image.new('1', (x1 - x0, y1 - y0))
        ImageDraw.Draw(market).polygon([(x - x0, y - y0) for x, y in L._curve(MARKET + MARKET[:1])], fill=1)
        self.market = np.array(market)                                             # (the market place is there to be stood on)

    def near(self, x, y, wide, deep, gap=3, far=200, high=0, along=False, broad=0):
        """The place for a foot `wide` and `deep`, its middle at x and its lower edge at y, where no house stands before it, nor it before a house (`high` and `broad`: its picture). `along`: at the edge of a way."""
        if self.market[y - deep // 2 - self.box[1], x - self.box[0]]:
            return x, y
        dy, dx = np.mgrid[-far:far + 1:2, -far:far + 1:2]
        x0, y0, x1, y1 = self.box
        X, Y = np.clip(x + dx, x0 + wide + gap, x1 - wide - gap), np.clip(y + dy, y0 + deep + 2 * gap, y1 - gap - 1)
        dx, dy = X - x, Y - y
        x0, y0, bx, by = X - wide // 2 - gap - x0, Y - deep - gap - y0, wide + 2 * gap, deep + 2 * gap
        s = self.sum
        bad = s[y0 + by, x0 + bx] - s[y0, x0 + bx] - s[y0 + by, x0] + s[y0, x0] > 0
        for a, b, w, h in self.L.blocks + self.L.thin:
            if abs(a + w / 2 - x) < far + 120 and abs(b + h / 2 - y) < far + 120:
                bad |= (X - wide // 2 - gap < a + w) & (X + wide // 2 + gap > a) & (Y - deep - gap < b + h) & (Y + gap > b)
        for p in self.L.props:
            if p.get('roof'):
                half = max(wide, broad) // 2
                bad |= (X + half > p['pos'][0] - 3) & (X - half < p['pos'][0] + p['im'].width + 3) & (Y > p['pos'][1] + 6) & (Y - high < p['base'] - 4)
        if along:
            bad |= self.away[Y - self.box[1], X - self.box[0]] > 14
        d = np.hypot(dx, dy * 1.2) + bad * 1e6
        i = np.unravel_index(d.argmin(), d.shape)
        if d[i] > 1e5:
            print(f'    no room beside the street for what stands at ({x},{y})')
            return None
        return int(X[i]), int(Y[i])


BLOOMS = [[F.blossoms(i + 10 * j, c, (5, 3, 4)[j] + i % 2) for j in range(3)] for i, c in enumerate((['#cc5f58', '#ec9a84'], ['#5e72bc', '#9cb2e2'], ['#dadae6', '#f6f4ee'], ['#d6963c', '#efc866'], ['#9c62b4', '#cf9edc'], ['#d892b0', '#f2ccda']))]
BLOOM = [b[0] for b in BLOOMS]
BUSH = [F.bush(i, big=b) for i, b in ((1, 1.0), (2, 0.86), (3, 1.0))]
DARK_BUSH = [F.bush(i, F.DEEP, b) for i, b in ((4, 1.0), (5, 0.9), (6, 0.8))]
SHRUB = [F.shrub(i) for i in (1, 2, 3)]
BROAD = [F.broad(i, big=b) for i, b in ((1, 1.0), (2, 1.0), (3, 0.88))]
SLIM = [F.slim(i) for i in (4, 5)]
ROSE = [F.broad(7, F.ROSE), F.broad(8, F.ROSE, 0.9)]
FIR = [F.fir(9), F.fir(10, tall=0.88), F.fir(11, tall=0.96)]
NIGHT = [F.broad(12, F.DEEP), F.broad(13, F.DEEP, 0.92)]                       # the broad trees of the deep wood
TUFT = [F.tuft(1), F.tuft(2), F.tuft(3, F.DEEP), F.tuft(4, F.DEEP)]
FERN = [F.fern(1), F.fern(2), F.fern(3, F.LEAF)]


def fence(*box):
    """A piece of the pack's fence, its iron rail made of wood."""
    a = np.array(trim(P.HOME(*box)))
    iron = (a[..., 2] > a[..., 0]) & (a[..., 3] > 200)
    light = a[..., :3].sum(-1)
    for lo, hi, c in ((0, 250, '#5c3626'), (250, 420, '#9a6438'), (420, 999, '#d49a58')):
        a[iron & (light >= lo) & (light < hi), :3] = rgb(c)
    return named('fence', Image.fromarray(a, 'RGBA'))


def hang(L, inside, kind, x, y, w, h, ways=False):
    """A line between two poles, as near to (x, y) as there is room for all of it: it hides no door, and nothing stands before it. `ways`: it may cross a street."""
    no = ~inside | L.water | L.solid | L.face | (np.zeros_like(L.road) if ways else L.road | L.cobble)
    boxes = [(p['pos'][0], p['pos'][1], p['pos'][0] + p['im'].width, p['pos'][1] + p['im'].height) for p in L.props] + L.hung
    best = None
    for dy in range(-240, 241, 6):
        for dx in range(-260, 261, 6):
            far = math.hypot(dx, dy)
            if best and far >= best[0]:
                continue
            a, b, c, e = x + dx - w // 2 - 4, y + dy - h - 4, x + dx + w // 2 + 4, y + dy + 6
            if not no[b:e, a:c].any() and not any(p < c and r > a and q < e and t > b for p, q, r, t in boxes) and not any(abs(door - x - dx) < w // 2 + 12 and base - 6 < y + dy < base + 74 for door, base in L.homes):
                best = far, x + dx, y + dy
    if best is None:
        print(f'    no room for {kind} at {x}, {y}')
        return
    far, x, y = best
    if far > 40:
        print(f'    {kind} moved {far:.0f} px, to {x}, {y}')
    L.move(kind, x, y, dry=kind.startswith('washing'))
    L.hung.append((x - w // 2 - 4, y - h - 4, x + w // 2 + 4, y + 6))
    L.footing(kind, x, y, w, 4)                                                       # (one walks through under it)


def rail(L, x0, x1, y, gap=()):
    """A fence from west to east, with gaps where a way goes through."""
    piece = fence(208, 16, 240, 32)
    for x in range(x0, x1, 32):
        if not any(a < x + 16 < b for a, b in gap):
            L.put(piece, x + 16, y, (32, 5), form='flat')


def posts_(L, x, y0, y1, gap=()):
    """And one from north to south."""
    piece = fence(169, 24, 176, 56)
    for y in range(y0, y1, 32):
        if not any(a < y + 16 < b for a, b in gap):
            L.put(piece, x, y + 32, (7, 32))['box'] = (32, piece.height - 26)


def pen(L, x0, y0, x1, y1, gate=None, wide=56):
    """A yard with a fence all round; `gate`: the middle of the gap in its southern side."""
    rail(L, x0, x1, y0)
    rail(L, x0, x1, y1, [(gate - wide / 2, gate + wide / 2)] if gate else ())
    posts_(L, x0, y0, y1)
    posts_(L, x1, y0, y1)


def patch(L, x, y, cols, rows, kinds, dx=17, dy=15):
    for j in range(rows):
        for i in range(cols):
            L.put(kinds[(i + j * 2) % len(kinds)], x + i * dx + (j % 2) * 4, y + j * dy, None)


def pier(L, x, y0, y1, wide=54):
    """Planks out over the water."""
    im = Image.new('RGBA', (wide, y1 - y0))
    c = [rgb(q) for q in ('#3c2430', '#6a4028', '#94602f', '#bc843e', '#dfae5c')]
    for y in range(im.height):
        for i in range(wide):
            q = y % 9
            k = 4 if q == 0 else 0 if q == 8 else 3 if (i * 7 + y // 9 * 5) % 19 else 2
            im.putpixel((i, y), (*c[0 if i in (0, wide - 1) else k], 255))
    L.stamp(im, x - wide // 2, y0)
    L.free_way[y0:y1, x - wide // 2 + 3:x + wide // 2 - 3] = True
    L.solid[y0:y1, x - wide // 2:x + wide // 2] = True
    L.water[y0:y1, x - wide // 2:x + wide // 2] = False
    post = trim(P.HOME(208, 16, 216, 32))
    for y in range(y0 + 20, y1 + 8, 44):
        for s in (-1, 1):
            L.put(post, x + s * wide / 2, min(y1 + 6, y), None)


RED, STRAW, TEAL, BROWN, SLATE, MOSS, PLUM = Q.RED, Q.STRAW, Q.TEAL, Q.BROWN, P.SLATE, P.MOSS, P.PLUM


@functools.lru_cache(None)
def homes():
    """[name, house, x, foot, sign]. No rows: they stand as the streets wind, some back, some right on the cobbles, big by small, and no two are alike. None hides another's door, and none
    stands so that a street runs hidden behind it."""
    return [
        # round the market place and along the street to the river
        ('hall', Q.hall(), 2984, 1494, None), ('shop', Q.shop(1, RED, 'ochre', 128, RED), 3282, 1528, 'bread'), ('needle', Q.narrow(4, SLATE, 74, 'rose', 3), 3410, 1570, 'needle'), ('inn', Q.inn(), 2548, 1559, 'mug'),
        ('mill', Q.mill(), 3556, 1572, None), ('smithy', Q.smithy(), 2788, 1928, 'anvil'), ('letter', Q.row_of(1, (64, 3, 'rose', RED, True), (66, 2, 'cream', MOSS, False)), 3188, 1941, 'letter'),
        ('flower', Q.narrow(6, STRAW, 70, 'sage', 2, 'brick'), 3332, 1864, 'flower'), ('wing2', Q.wing(2, TEAL, 170, 'stone', 'ochre', -1, True), 3182, 2122, None), ('hut5', Q.hut(5, BROWN, 66, 'planks'), 3420, 2108, None),
        # the high street, down to the western gate
        ('narrow1', Q.narrow(1, TEAL, 74, 'cream', 3, 'cobble'), 2346, 1566, None), ('paw', Q.cot(1), 2028, 1554, 'paw'), ('wing1', Q.wing(1, RED, 158, 'cobble'), 2018, 1778, None), ('hut4', Q.hut(4, SLATE, 66, 'planks'), 1958, 1950, None),
        ('cott1', Q.wing(12, PLUM, 164, 'cobble', 'rose'), 2292, 1892, None), ('long1', Q.long(1, MOSS, 206, 'stone', 56, 2), 2244, 2030, None),
        # about the green
        ('narrow3', Q.narrow(3, STRAW, 76, 'ochre', 2), 2554, 1894, None), ('row5', Q.row_of(5, (68, 2, 'sage', STRAW, False), (62, 3, 'cream', TEAL, True)), 2644, 1838, None), ('hut1', Q.hut(1), 2474, 2104, None),
        ('wing3', Q.wing(3, STRAW, 146, 'cobble', 'sage', -1), 2606, 2160, None), ('narrow2', Q.narrow(2, SLATE, 72, 'cream', 2), 2744, 2150, None),
        # along the rocks in the south
        ('hut3', Q.hut(3, MOSS, 62, 'grey'), 2176, 2194, None), ('cot5', Q.cot(5, STRAW, 118, 'rose', fire=-1), 2290, 2240, None), ('wing4', Q.wing(4, PLUM, 180, 'brick', 'cream', 1, True, SLATE), 2459, 2324, None),
        ('cot3', Q.cot(3, RED, 108, 'cobble', False), 2634, 2334, None), ('barn2', Q.barn(2, STRAW, 130, 'grey'), 3534, 2122, None), ('round1', Q.round_house(1, SLATE, 72, 100), 3194, 2312, None),
        ('row9', Q.row_of(9, (64, 2, 'cream', RED, True), (70, 2, 'rose', SLATE, False)), 3352, 2312, None), ('cot7', Q.cot(7, MOSS, 120, 'ochre'), 3481, 2306, None),
        # by the river
        ('cott2', Q.wing(11, RED, 160, 'stone', 'cream', -1), 3539, 1824, None), ('cot8', Q.cot(8, TEAL, 108, 'cobble', False), 3518, 1962, None),
        # the upper town, under the cliff
        ('timber1', Q.wing(13, PLUM, 150, 'planks', 'cream', 1, True), 2410, 1244, None), ('long3', Q.long(3, SLATE, 200, 'cobble', 54, 2, True), 2580, 1190, None), ('school', Q.wing(9, STRAW, 186, 'brick', 'cream', -1, True), 2802, 1170, 'book'),
        ('round2', Q.round_house(2, TEAL, 74, 104), 2958, 1160, None), ('wing5', Q.wing(5, MOSS, 150, 'stone', 'rose'), 3098, 1194, None), ('narrow8', Q.narrow(8, PLUM, 72, 'sky', 2), 3228, 1264, None),
        ('timber2', Q.long(5, BROWN, 180, 'planks', 56, 2, True), 3372, 1185, None), ('cot10', Q.cot(10, RED, 112, 'cream'), 3542, 1148, None), ('wing6', Q.wing(6, SLATE, 160, 'brick', 'cream', -1), 3518, 1366, None),
        # over the river
        ('narrow9', Q.narrow(9, MOSS, 74, 'ochre', 2, 'cobble'), 3725, 1572, None), ('wing7', Q.wing(7, TEAL, 146, 'cobble', 'cream'), 3912, 1590, None), ('row12', Q.row_of(12, (62, 2, 'rose', PLUM, True), (70, 3, 'cream', RED, False)), 4016, 1864, None),
        ('cot12', Q.cot(12, BROWN, 114, 'sage', fire=-1), 3816, 1986, None), ('hut7', Q.hut(7, RED, 66), 3810, 2084, None), ('cott3', Q.wing(14, SLATE, 156, 'cobble', 'cream', -1), 3974, 2196, None),
        # and the chapel on its hill
        ('church', Q.church(2), 2072, 1266, None)]


def front(name, dx=0, dy=17):
    """The place before somebody's door."""
    h, x, base = next((h, x, base) for n, h, x, base, _ in homes() if n == name)
    return int(x + (h['doors'] or [0])[0] + dx), base + dy


# ---- the edge of the town. No wall runs round it: it lies in a hollow, and the land shuts it in. At its back the cliff with the falls; in the west Mae's hill and a knoll at its foot; in the south
# shoulders of rock, and the road goes down between them through the great gate, the one thing here that is built; the river; in the east the mill brook, with a bridge where the road goes over
KNOLL = [(1650, 1590), (1850, 1650), (1890, 1750), (1880, 1870), (1800, 1924), (1700, 1912), (1636, 1840), (1616, 1720)]
SHOULDERS = [([(2080, 2150), (2004, 2190), (1970, 2240), (1992, 2280), (2070, 2302), (2190, 2302), (2262, 2348), (2350, 2372), (2440, 2374), (2520, 2398), (2690, 2396), (2760, 2362), (2880, 2358), (2888, 2308), (2864, 2256), (2872, 2184), (2872, 2133)], 50),
             ([(3141, 2134), (3119, 2185), (3136, 2247), (3116, 2295), (3127, 2356), (3240, 2360), (3320, 2392), (3420, 2392), (3490, 2340), (3540, 2310), (3548, 2170)], 50),
             ([(3752, 2130), (3756, 2250), (3820, 2296), (3930, 2296), (4010, 2250), (4056, 2190), (4060, 2126)], 44)]
BROOK = [(4146, 1066), (4158, 1160), (4122, 1290), (4150, 1430), (4116, 1570), (4138, 1720), (4182, 1880), (4162, 2050), (4190, 2190), (4150, 2320), (4184, 2450)]
TOWN = [(1800, 990), (1806, 1400), (1810, 1700), (1910, 1740), (1916, 1940), (1880, 2010), (1886, 2110), (1960, 2160), (1980, 2280), (2230, 2330), (2480, 2400), (2720, 2400), (2900, 2400), (3000, 2430), (3100, 2400), (3400, 2400),
        (3560, 2330), (3650, 2350), (3780, 2310), (3960, 2310), (4070, 2210), (4130, 2100), (4150, 1880), (4104, 1720), (4084, 1570), (4116, 1430), (4090, 1290), (4120, 1160), (4110, 990)]
MARKET = [(2745, 1600), (2800, 1522), (2960, 1500), (3130, 1506), (3270, 1560), (3304, 1646), (3240, 1740), (3120, 1786), (3064, 1860), (2960, 1850), (2880, 1776), (2770, 1724)]
CHAPEL_HILL = [(1830, 880), (1852, 1280), (1920, 1348), (2190, 1348), (2262, 1280), (2300, 1160), (2296, 880)]


def town_hills(L):
    L.hill(CHAPEL_HILL, 54)
    L.hill(KNOLL, 56)
    for points, face in SHOULDERS:
        L.hill(points, face)


def gates(L):
    """The great gate stands between the shoulders of rock. In the west and in the east there is none: two piers with a lantern, and somebody who looks who comes."""
    gx, gy = GATE
    L.put(P.great_gate(False), gx, gy + 2, None, lit=P.PANES, form=28)
    L.blocks += [[gx - 108, gy - 34, 62, 36], [gx + 46, gy - 34, 62, 36]]
    L.door(P.great_gate(), gx, gy + 2, ['night'], [gx - 50, gy - 26, 100, 26], P.PANES)
    L.free[gy - 40:gy + 96, gx - 170:gx + 170] = True                              # no tree before it
    for x in (gx - 78, gx + 78):
        L.move('flag', x, gy - 15, foot=gy + 4)
    for x, y in ((1874, 2004), (1884, 2130), (4096, 1996), (4092, 2118)):
        L.put(P.pier(), x, y, (22, 12), lit=P.LAMP_GLASS, form=12)
        L.lamp(x, y - 2, 92, up=52)


# ---- its streets: (the points they wind through, how wide). The first ones are paved, the lanes are earth
PAVED = [([(2770, 1662), (2600, 1642), (2440, 1608), (2300, 1642), (2186, 1734), (2116, 1860), (2040, 1986), (1930, 2056), (1840, 2066)], STREET),
         ([(3270, 1652), (3430, 1626), (3560, 1642), (3642, 1644)], STREET - 6), ([(3010, 1830), (3056, 1930), (3010, 2040), (2960, 2150), (2986, 2280), (3000, 2350), (3000, 2440)], STREET),
         ([(3642, 1644), (3780, 1668), (3866, 1768), (3900, 1884), (3962, 1996), (4070, 2046), (4190, 2054)], STREET - 6)]
LANES = [[(2040, 1990), (2180, 2084), (2380, 2118), (2560, 2192), (2760, 2216), (2960, 2190), (3160, 2216), (3330, 2164), (3490, 2176), (3642, 2164)], [(3642, 2164), (3790, 2140), (3900, 2080), (3970, 2010)],
         [(2450, 1610), (2492, 1740), (2440, 1880), (2402, 2100)], [(3424, 1612), (3392, 1740), (3432, 1880), (3372, 2010), (3334, 2150)],
         [(2742, 1600), (2738, 1470), (2690, 1380), (2600, 1340), (2420, 1356), (2280, 1404), (2130, 1480), (2076, 1420)], [(2130, 1480), (2240, 1552), (2290, 1640)],
         [(2620, 1340), (2720, 1250), (2900, 1210), (3084, 1264), (3172, 1392), (3172, 1520)], [(3172, 1400), (3300, 1322), (3430, 1226), (3570, 1180)],
         [(3790, 1664), (3812, 1510), (3880, 1402), (3950, 1318)], [(3880, 1402), (4012, 1472), (4004, 1622), (3862, 1764)], [(2074, 1410), (2074, 1300)]]


# to the houses whose doors look away from the street: behind them, along the rocks
YARDS = [[(2112, 2044), (2122, 2130), (2136, 2200), (2190, 2222), (2290, 2266), (2336, 2320), (2394, 2348), (2540, 2356), (2604, 2354)], [(3260, 2196), (3260, 2310), (3238, 2334), (3194, 2334)], [(3260, 2310), (3330, 2336), (3450, 2330)],
         [(3800, 2140), (3818, 2200), (3880, 2234), (3951, 2216)], [(1990, 1574), (2060, 1584), (2150, 1566), (2236, 1550)],
         [(2072, 1288), (1992, 1286), (1954, 1252), (1950, 1170), (1948, 1098)], [(2074, 1288), (2160, 1290), (2196, 1266)]]                  # and round the chapel, to the graves and a chest


def streets(L):
    """The market place and the streets that wind out of it."""
    L.pave_in(MARKET)
    for points, wide in PAVED:
        L.pave_way(points, wide)
    Y, X = np.mgrid[1900:2560, 1700:4300]                                          # it ends at the piers in the west, under the bridge in the east, and under the great gate
    here = np.s_[1900:2560, 1700:4300]
    rag = L.wobble[here] * 9 + L.ripple[here] * 3
    L.cobble[here] &= (X > 1884 + rag) & (X < 4168) & (Y < GATE[1] + 5 + rag * 0.3)
    for points in LANES:
        L.way(points, LANE, rough=7)
    for points in YARDS:
        L.way(points, DOOR + 6, rough=4)
    L.spread(3950, 1306, 84, 32)
    L.spread(2074, 1296, 90, 26)
    L.stair(2074, 1340, 1406, 72)
    L.pool(2590, 1956, 56, 30)                                                     # the pond on the green
    L.spread(2594, 1954, 88, 50)
    L.spread(2852, 2114, 40, 15)                                                   # before the sheep's gate


def beside(L, x, y, wide, deep):
    """The nearest place off the road, anywhere on the map."""
    return Room(L, (max(0, x - 260), max(0, y - 240), min(L.w - 1, x + 260), min(L.h - 1, y + 240))).near(x, y, wide, deep, 2, min(110, x - 12, y - 12)) or (x, y)


def village(L, rng):
    from PIL import ImageDraw
    inside = Image.new('1', (L.w, L.h))
    ImageDraw.Draw(inside).polygon(L._curve(TOWN + TOWN[:1]), fill=1)
    inside = L.town = np.array(inside)
    L.free |= inside
    way = L.way
    streets(L)
    gates(L)

    feet, wrong = [], []
    for name, h, x, base, sign in homes():
        w, high = h['im'].size
        foot = [x - w // 2 + 8, base - 40, w - 16, 40]
        for q in feet:
            if foot[0] < q[0] + q[2] and q[0] < foot[0] + foot[2] and foot[1] < q[1] + q[3] and q[1] < foot[1] + foot[3]:
                wrong.append(f'{name} ({x},{base}) stands in ({q[0] + q[2] // 2},{q[1] + 40})')
        here = np.s_[foot[1]:foot[1] + 40, foot[0]:foot[0] + foot[2]]
        for n, m in (('a street', L.cobble), ('a lane', L.road), ('the water', L.water), ('the wall', L.solid), ('a cliff', L.face)):
            if m[here].mean() > (0.10 if n == 'a lane' else 0.02):
                wrong.append(f'({x},{base}) stands on {n}: {m[here].mean():.0%}')
        feet.append(foot)
    for (name, h, x, base, sign), foot in zip(homes(), feet):
        im = h['im']
        deep = 44                                                                  # it stops one as far back as it stands, but for a street behind it
        while deep < 72 and not (L.road | L.cobble)[base - deep - 4:base - deep, foot[0]:foot[0] + foot[2]].any():
            deep += 2
        L.put(im, x, base, (foot[2] + 4, deep), lit=h.get('lit', P.PANES), what='house').update(roof=True, box=(50, 0))
        for dx, up in h['fires']:
            L.move('smoke', x + dx, base - up, foot=base + 1)
        for dx in h['doors']:                                                      # a path from each door to the nearest street
            d = int(x + dx)
            L.lamp(d, base - 2, 80, '#ffcc8c', strong=0.6)
            y0, x0 = base + 2, d - 110
            ys, xs = np.nonzero((L.road | L.cobble)[y0:y0 + 130, x0:x0 + 220])
            if len(ys):
                i = np.argmin(np.hypot(xs - 110, (ys + 4) * 0.8))
                way([(d, base + 2), (d + (xs[i] - 110) * 0.4, base + 6 + ys[i] * 0.5), (x0 + int(xs[i]), y0 + int(ys[i]) + 6)], DOOR, rough=4)
        if sign:
            L.put(life.sign(sign), x + im.width * 0.5 + 1, base + 1, None, high=54)            # over people's heads
    print('  the town:', len(feet), 'houses', *wrong, sep='\n    ')
    L.homes = [(x + int(d), base) for _, h, x, base, _ in homes() for d in h['doors']]
    L.road[(L.water | L.face)] = False
    L.put(Q.keepers_tower()['im'], 3950, 1288, (100, 46), lit=lambda a: P.LAMP_ROOM(a) | P.PANES(a), what='house').update(roof=True, box=(40, 0))
    L.lamp(3950, 1284, 140, '#ffdc9a', 196)
    L.move('wheel', 3632, 1580, foot=1573)
    bridge(L, 3642, 1640, 106, STREET - 6)
    bridge(L, 3644, 2160, 106, LANE)
    bridge(L, 4168, 2052, 106, STREET - 6)                                          # over the mill brook

    put, room = L.put, Room(L)

    def stand(im, x, y, block, **k):                                               # beside the street, not on it
        p = room.near(x, y, *block, high=trim(im).height, broad=trim(im).width)
        return put(im, *p, block, **k) if p else None
    # the market: Aldric, twice as tall as a door, in the middle of it, where the street from the gate looks straight up at him; the fountain, stalls as they came, bunting
    ax, ay = 3024, 1712
    put(P.monument(), ax, ay, (112, 38), lit=lambda a: (a[..., 0] > 236) & (a[..., 1] > 160) & (a[..., 2] < 200) & (a[..., 0].astype(int) - a[..., 2] > 55), form=60)
    L.lamp(ax - 33, ay + 2, 128, up=130)                                           # what he holds up lights the place, and himself
    L.lamp(ax - 26, ay - 104, 104, strong=0.72)
    L.move('dove', ax - 3, ay - 148, foot=ay + 2, when=['day', 'afternoon'], dry=True)                                 # there is always one on his head
    for i, (dx, dy) in enumerate(((-84, 6), (84, 6), (-84, -44), (84, -44))):
        put(planter(i), ax + dx, ay + dy, (24, 9), form=6)
    L.move('fountain', 2876, 1690, block=(76, 28))
    blue, green = ['#2c3c66', '#46609a', '#6c8cc0', '#9cbade', '#dcecf6'], ['#2e4a34', '#4a6e42', '#74985a', '#a4c07c', '#dce6b0']
    red = ['#7a2430', '#a8383c', '#cc5a4c', '#e88a6a', '#f8c8a0']
    for x, y, c in ((3150, 1590, red), (3214, 1608, STRAW), (3258, 1660, blue), (3222, 1738, green), (3158, 1772, red), (2846, 1580, TEAL), (2934, 1802, PLUM), (3010, 1824, blue), (2790, 1606, green)):
        put(P.stall(c), x, y, (44, 12), form=20)
    lines = []
    for x, y in ((2981, 1892), (3358, 1690), (2436, 1636), (2998, 2196)):   # each string between two poles of its own, nothing before it
        lines.append(('bunting', x, y, 142, 62, True))
    put(life.board(), 3130, 1540, (40, 8), form='flat')
    crates, cart, coal = P.CRATES, P.CART, P.COAL
    beside_ = {name: (x, base, h['im'].width) for name, h, x, base, _ in homes()}
    for im, name, side in ((crates, 'inn', 1), (crates, 'shop', 1), (cart, 'mill', -1), (coal, 'smithy', 1), (crates, 'letter', 1), (crates, 'long1', 1), (crates, 'cot8', 1), (cart, 'cott2', 1),
                           (crates, 'wing7', -1), (crates, 'long3', -1), (crates, 'narrow9', -1), (cart, 'wing1', -1)):
        x, base, w = beside_[name]
        stand(im, x + side * (w // 2 + 12), base - 2, (int(trim(im).width * 0.8), 9), form=10)
    for im, x, y in ((cart, 2912, 1950), (cart, 3076, 1790), (crates, 3136, 1730)):   # and on the market
        put(im, x, y, (int(trim(im).width * 0.8), 9), form=10)
    for x, y in ((2230, 1500), (2340, 1716), (3300, 1980), (3950, 1480), (2700, 1310)):
        stand(P.WELL, x, y, (24, 12))
    for x, y in ((2800, 1690), (2930, 1780), (2868, 1748), (2680, 1990), (3600, 1720), (3620, 1990), (3770, 1800), (2140, 1300), (3890, 1330), (2060, 1690), (3240, 1310), (3560, 1330)):
        stand(life.bench(), x, y, (32, 8), form=7)
    for x, y in ((2548, 1614), (2670, 1618), (2572, 1668)):                        # before the inn
        stand(life.table(), x, y, (32, 12))
    lamps = [(2782, 1540), (2752, 1690), (2890, 1800), (3086, 1860), (3256, 1750), (3310, 1610), (3150, 1536), (2510, 1640), (2350, 1590), (2236, 1700), (2170, 1790), (2130, 1910), (1990, 1990), (1940, 2030), (3480, 1640), (3600, 1610), (3716, 1620), (3830, 1690),
             (3910, 1830), (3930, 1990), (4056, 2030), (3090, 2000), (2960, 2090), (2920, 2200), (3030, 2300), (2892, 2446), (3108, 2446), (2300, 2120), (2470, 2170), (2640, 2220), (3220, 2220), (3400, 2180), (3560, 2190), (3760, 2160),
             (2360, 1390), (2180, 1430), (2560, 1320), (2670, 1270), (2850, 1190), (2990, 1210), (3130, 1290), (3270, 1310), (3410, 1210), (3530, 1200), (3790, 1540), (3860, 1390), (4030, 1530), (2470, 1800), (2410, 1980), (3410, 1810), (3380, 1960), (2030, 1300), (2118, 1300), (2690, 1900)]
    burns = []
    for x, y in lamps:
        p = room.near(x, y, 8, 6, high=62, along=True)
        if p and all(math.dist(p, q) > 84 for q in burns):                         # (one is enough at each place)
            street_lamp(L, *p)
            burns.append(p)

    # between the houses: beds, washing, bees, hens, sheep, a green with a pond and a great tree
    crop = [F.tuft(20, F.LEAF, 7, 12), trim(P.HOME(224, 225, 240, 239)), F.tuft(21, F.GOLD, 9, 15), F.shrub(24, F.LEAF)]
    for x, y, w, h, k in ((2160, 1330, 0, 0, 1), (2820, 1290, 112, 48, 0), (3230, 1390, 96, 48, 2), (2330, 1430, 128, 48, 1), (1930, 1660, 96, 32, 3), (3400, 1990, 0, 0, 1), (4030, 1660, 64, 48, 2), (3700, 1450, 80, 48, 3), (2420, 2020, 0, 0, 0),
                          (3590, 1980, 0, 0, 0), (2140, 2130, 64, 32, 1)):
        if not w:
            continue
        p = room.near(x + w // 2, y + h + 16, w + 16, h + 16)
        if not p:
            continue
        x, y = p[0] - w // 2, p[1] - h - 16
        L.field(x, y, w, h)
        for j in range(y + 14, y + h + 1, 16):
            for i in range(x + 10, x + w - 4, 17):
                put(crop[k], i + int(rng.integers(-1, 2)), j, (14, 9) if k == 3 else None)                     # (beans grow as high as Lio: they are bushes)
        rail(L, x - 8, x + w + 8, y + h + 16)
    pen(L, 2804, 2032, 2900, 2096, 2852, 56)                                        # sheep, in the middle of the town
    put(life.hay(1), 2824, 2062, (32, 12), form=14)
    for x, y, i in ((2770, 2340, 2), (2806, 2346, 1), (3480, 2136, 2)):
        stand(life.hay(i), x, y, (32, 12), form=14)
    stand(P.CART, 2740, 2330, (26, 9), form=10)
    for x, y in ((2350, 1296), (2370, 1306), (3600, 1250), (4060, 1720)):
        stand(life.hive(), x, y, (16, 8))
    stand(P.muted(P.APPLE), 2484, 1996, (18, 11))
    patch(L, 2530, 1998, 8, 2, BLOOM, 18, 12)
    patch(L, 3292, 1878, 5, 2, [BLOOM[0], BLOOM[5], BLOOM[2], BLOOM[3]], 15, 12)    # Dora's flowers
    for i, (x, y) in enumerate(((1884, 1150), (1916, 1142), (1898, 1190), (1874, 1204), (1880, 1240), (1914, 1236), (1908, 1098), (2208, 1236), (2240, 1230), (2220, 1196))):
        put(P.GRAVES[i % 4], x, y, (12, 5), form=5)
        put(BLOOM[(i * 2) % 6], x + 1, y + 9, None)
    for i, (x, y) in enumerate(((2230, 1420), (2290, 2150), (3130, 2006), (3560, 2030), (3370, 1420), (2590, 1200), (4030, 1828), (1950, 1960), (2660, 2100))):
        lines.append(('washing' if i % 2 else 'washing-2', x, y, 92, 46))
    for q in lines:
        hang(L, inside, *q)
    against(L)
    for q in folk():                                                                # nobody's back garden grows before those who live there
        L.shown += [(x, y + 2, 20, 34) for x, y, *_ in ([q['pos']] if 'pos' in q else q['stops'])]
    dress(L, rng, inside)


def against(L):
    """What stands at the houses' own walls: a bench under a window, barrels between two, a bush at the corner. (Out on the grass each of them was one more thing to run into.) The houses
    with a sign, the hall, the chapel, the mill and the barn have things of their own."""
    barrel, ways = P.BARREL, L.road | L.cobble | L.water | L.solid | L.face
    for i, (name, h, x, base, sign) in enumerate(homes()):
        if sign or name in ('hall', 'church', 'mill', 'barn2'):
            continue
        half, busy = h['im'].width // 2, [(d - 25, d + 25) for d in h['doors']]

        def at(im, u, block, form):                                                # at the wall, u from its middle
            wide = trim(im).width // 2
            if any(u + wide > p and u - wide < q for p, q in busy) or ways[base + 2:base + 10, x + int(u) - wide:x + int(u) + wide].any():
                return False
            if any(x + u + wide > p and x + u - wide < p + w and base + 8 > q and base < q + d for p, q, w, d in L.blocks):
                return False
            busy.append((u - wide, u + wide))
            L.put(im, int(x + u), base + 8, block, form=form)
            return True
        far = lambda u: -min(abs(u - d) for d in h['doors'] or [0])                  # the further from a door the better
        if i % 4 in (0, 3):
            any(at(life.bench(), u, (32, 8), 7) for u in sorted(h['sills'], key=far))
        if i % 4 in (1, 3):
            free = [u for u in range(-half + 14, half - 13) if all(abs(u - v) > 19 for v in h['sills'])]
            n = 0
            for u in sorted(free, key=far):
                n += at(barrel, u, (14, 9), 'round')
                if n > i % 2:
                    break
        if i % 4 in (0, 2):
            any(at(BUSH[i // 4 % 3], u, (24, 11), 'round') for u in sorted((-half - 6, half + 6), key=far))


def dress(L, rng, inside):
    """Trees, bushes and flowers wherever the town leaves room: never over a door, a street or anything that was put there by hand."""
    full = L.water | L.solid | L.face | ~inside
    town = np.s_[860:2560, 1560:4420]
    full[town] |= ndimage.binary_dilation((L.road | L.cobble)[town], iterations=7)       # nor right at the edge of a way
    for q in L.props:
        w, h = q['im'].size
        x, y = q['pos'][0] + w // 2, q['base']
        if inside[min(L.h - 1, max(0, y - 6)), min(L.w - 1, max(0, x))]:
            full[max(0, y - h):y + 10, max(0, x - w // 2 - 3):x + w // 2 + 3] = True
    for q in L.moving:
        x, y = q['at']
        full[y - 40:y + 8, x - 40:x + 40] = True
    for x0, y0, x1, y1 in L.hung:                                                  # nothing before the washing and the flags
        full[y0:y1 + 34, x0 - 6:x1 + 6] = True
    for x, y, w, h in L.blocks + L.thin:
        full[max(0, y - 4):y + h + 4, max(0, x - 4):x + w + 4] = True
    for x, base in L.homes:                                                        # the way to every door
        full[base:base + 40, x - 18:x + 18] = True
    full[1800:2000, 2480:2720] = True                                              # the green stays open for the children

    def scatter(kinds, n, wide, high, block, seed, where=True):
        ys, xs = np.nonzero(~full & where)
        r = np.random.default_rng(seed)
        got = 0
        for i in r.integers(0, len(ys), 12000):
            x, y = int(xs[i]), int(ys[i])
            if got >= n:
                break
            if not full[y - high:y + 4, x - wide:x + wide].any() and not L.hides(kinds[got % len(kinds)], x, y):
                L.put(kinds[got % len(kinds)], x, y, block)
                full[y - high:y + 6, x - wide - 4:x + wide + 4] = True
                got += 1
    scatter([BROAD[0], SLIM[0], ROSE[0], BROAD[1], FIR[0], SLIM[1], BROAD[2], ROSE[1], FIR[1]], 56, 19, 84, (18, 11), 5)
    at = np.zeros_like(full)
    for x, y, w, h in L.blocks:
        at[max(0, y):y + h, max(0, x):x + w] = True
    by = np.zeros_like(full)
    by[town] = ndimage.distance_transform_edt(~(at | L.face | L.solid)[town], (1.5, 1)) < 34
    scatter(BUSH + DARK_BUSH, 56, 17, 20, (34, 13), 6, by)                           # a bush grows at a wall or a tree, never out in the open by itself
    scatter(BLOOM, 300, 7, 10, None, 7)
    scatter(TUFT[:2] + FERN[2:], 180, 8, 10, None, 8)


# ---- those who live there

def beasts():
    """[kind, x, y, how far it strays]"""
    got = [dict(kind=k, at=[x, y], r=r) for k, x, y, r in (
        ('rooster', 2010, 1640, 34), ('hen', 1980, 1630, 30), ('hen', 2030, 1650, 34), ('hen', 1950, 1640, 26), ('chick', 1990, 1642, 20), ('chick', 2000, 1650, 20), ('chick', 2016, 1636, 20), ('chick', 2040, 1640, 20),
        ('hen', 3440, 2060, 34), ('hen', 2250, 2220, 30), ('rooster', 3740, 1480, 26), ('hen', 2760, 2170, 30),
        ('sheep', 2830, 2086, 16), ('sheep', 2858, 2074, 16), ('sheep', 2876, 2088, 12), ('sheep', 1590, 1860, 50), ('sheep', 1660, 1890, 50), ('sheep', 1700, 1850, 40),
        ('cat-red', 2790, 1500, 0), ('cat-dark', 2920, 1700, 0), ('cat-white', 2130, 1296, 0), ('cat-dark', 3530, 1590, 0), ('cat-red', 3380, 2284, 0), ('cat-white', 2420, 1564, 0), ('cat-red', 3990, 1816, 0))]
    for x, y, n in ((2940, 1746, 7), (3100, 1620, 5), (2620, 1850, 5), (3820, 1710, 5), (3020, 2090, 5), (3350, 1640, 4), (2060, 1230, 4)):
        got += [dict(kind='dove', at=[x + int(26 * math.sin(i * 2.4)), y + int(15 * math.cos(i * 2.4))], r=12) for i in range(n)]
    got += [dict(kind='duck', at=[x, y], r=r, swims=True) for x, y, r in ((2580, 1944, 30), (2620, 1950, 26), (3646, 1760, 20), (3704, 1900, 22), (3650, 2060, 20), (3644, 2260, 20), (4900, 2500, 60), (4960, 2440, 60))]
    got += [dict(kind='butterfly-' + c, at=[x, y], r=40) for c, x, y in (('blue', 2560, 2000), ('gold', 2640, 1990), ('gold', 3320, 1890), ('blue', 3046, 1650), ('gold', 2860, 1320), ('blue', 1970, 1210), ('gold', 1400, 1640))]
    camps_ = {g[0]: g for g in GROUNDS}                                          # crows circle over a camp: one sees them from afar
    for n, many in (('The Orchard', 3), ('The Bean Field', 3), ("The Miller's Field", 2), ('The South Wood', 2), ('The Burnt Farm', 3), ('The Mushroom Ring', 2)):
        got += [dict(kind='crow', at=[camps_[n][1] + i * 26 - 20, camps_[n][2] - 10 + i * 14], r=56 + i * 17) for i in range(many)]
    for q in got:                                                                # who sleeps at night, who minds the rain
        if not q['kind'].startswith(('cat', 'duck', 'sheep')):
            q['when'] = ['day', 'afternoon']
        if q['kind'].startswith('butterfly'):
            q['dry'] = True
    return got


DAY, NOON, EVE = 'day', 'afternoon', 'night'


def folk():
    """Who does what: rounds from stop to stop ([x, y, how long, which way, 'talk' if with somebody]), by the hours; and what they say to Lio."""
    p = lambda who, stops, says, when=None, speed=28, dry=False: dict(sheet=f'npc/wickhaven/{who}.png', stops=stops, says=says, speed=speed, **({'when': when} if when else {}), **({'dry': True} if dry else {}))
    def still(who, x, y, way, says, **k):
        q = p(who, None, says, **k)
        del q['stops'], q['speed']
        return {**q, 'pos': [x, y], 'dir': way}
    light = [DAY, NOON]
    return [
        # those whom Lio knows
        still('mae', 1486, 1668, 'down', ['Eat something before you go, dear.', 'Your boots are muddy. Good. That means you were out there.']),
        still('biscuit', 1518, 1676, 'down', ['Woof!']),
        still('sal', 3096, 2492, 'left', ['They won\'t let me in. They do buy my bread, though.', 'Soup bread! Still warm! Mostly dry!']),
        still('marlo', 3150, 1608, 'down', ['A little something for the road?', 'Best customers in the valley. Well. Customer.']),
        p('hollis', [[*front('hall'), 9000, 'down'], [2970, 1700, 6000, 'right'], [3124, 1562, 7000, 'up']], ['It is only weather. Weather, I say!', 'No outsiders after dark. That is the rule.'], light, 22),
        p('tom', [[*front('shop'), 12000, 'down'], [*front('shop', -60, 24), 12000, 'down']], ['Keeper Buns! Small, a bit burnt, very brave!', 'You swept my floor well. You fight better.'], light),
        still('tom', *front('shop'), 'down', ['The dough rises at night. So do I.'], when=[EVE]),
        still('hob', *front('smithy', 100, 10), 'down', ['Good steel. Bring more.', 'Mind the sparks.'], when=light),
        p('june', [[*front('paw', 8, 24), 8000, 'up'], [2010, 1624, 9000, 'down'], [2230, 1516, 6000, 'down']], ['That hen is called Dumpling. That one is Soup.', 'Shh. You\'ll scare the chicks.'], light, 36),
        p('henderson', [[*front('cott1'), 9000, 'down'], [*front('wing1', 30), 12000, 'down']], ['Corn is high this year. Crows know it too.', 'My father told me a story once. Wrong colours in it.'], light, 20),
        p('rusk', [[2964, 2330, 14000, 'down'], [3000, 2070, 5000, 'up'], [3112, 2334, 8000, 'down']], ['Stand up straight, Keeper.', 'Gate shuts at dark. No arguments.'], light, 26),
        still('rusk', 3000, 2316, 'up', ['Gate is shut. The side gates are watched.'], when=[EVE]),
        # the town
        p('nell', [[2230, 1438, 9000, 'up'], [*front('cot5', -60, 22), 8000, 'up'], [2230, 1516, 6000, 'up']], ['Sheets by morning, socks by noon.', 'If it rains again I shall scream.'], light, dry=True),
        p('dora', [[*front('flower', 0, 40), 8000, 'down'], [3214, 1626, 9000, 'up'], [*front('flower'), 9000, 'down']], ['Red ones for luck. You look like you need two.', 'Flowers grow where you have been, did you know?'], light, dry=True),
        p('bess', [[*front('inn', 34), 9000, 'down'], [2548, 1634, 5000, 'up'], [2540, 1712, 5000, 'up']], ['The Lantern Inn never puts its lantern out.', 'Sit down, Keeper. Soup is on.']),
        p('lina', [[*front('needle'), 9000, 'down'], [3258, 1678, 11000, 'down']], ['That cloak has more holes than cloak.', 'Hold still. No? Later, then.'], light),
        still('greta', 2788, 1708, 'right', ['I saw the last Long Night, child. I was so high.', 'Sit with me. The fountain is good company.'], when=light, dry=True),
        still('abel', 2813, 1710, 'left', ['She tells it differently every time.', 'In my day the doves were fatter.'], when=light, dry=True),
        p('ada', [[*front('church', 0, 24), 9000, 'down'], [1916, 1172, 9000, 'right'], [2210, 1270, 7000, 'up']], ['I ring for whoever is still on the road.', 'Every name on these stones had a lamp.'], light, 22),
        still('ada', *front('church', 0, 24), 'down', ['The chapel is open. It always is.'], when=[EVE]),
        p('wat', [[*front('narrow2'), 7000, 'left'], [*front('wing3'), 10000, 'down'], [3560, 2050, 6000, 'up']], ['Roofs, fences, chairs. I do it all.', 'The old sawmill? Boars have it now.'], light),
        p('corin', [[*front('mill'), 12000, 'right'], [3706, 1618, 8000, 'up'], [3170, 1742, 9000, 'down']], ['Hear that wheel? That is supper.', 'River\'s up. Good for flour.'], light, 20),
        still('fenn', 3654, 1950, 'right', ['Shh. There is a big one down there.', 'Caught a boot yesterday. Left foot. You?']),
        p('jory', [[3076, 1808, 5000, 'up'], [2970, 2200, 4000, 'down'], [*front('cott3'), 7000, 'down'], [3704, 1618, 5000, 'down']], ['Coming through! Heavy!', 'Uphill both ways, I tell you.'], light, 34),
        p('odo', [[2200, 1740, 5000, 'right'], [3108, 1764, 9000, 'down'], [2700, 1640, 8000, 'left']], ['Cabbages! I have so many cabbages.', 'The fields are not safe. You could help with that.'], light),
        p('perrin', [[*front('letter'), 5000, 'down'], *([*front(n), 2500, 'up'] for n in ('narrow1', 'long3', 'wing5', 'wing7', 'cot7', 'cot5'))], ['Letter for you! No, wait. Not you.', 'Every door in town, twice a day.'], light, 44),
        # two and two they stand and talk
        still('ansel', 1940, 2036, 'down', ['West gate. All quiet. I hate quiet.', 'Farms are that way. Shadows too.']),
        still('britt', 4066, 2036, 'down', ['East gate. The woods get worse the further you go.', 'Come back before dark. Or after. Just come back.']),
        # the children play on the green
        p('tansy', [[2500, 1930, 900, 'right'], [2654, 1884, 700, 'left'], [2706, 1956, 900, 'up'], [2690, 2016, 700, 'right'], [2506, 1990, 1500, 'down']], ['You\'re it!', 'I\'m Aldric! Robin is the Night.'], light, 66, True),
        p('robin', [[2490, 1950, 900, 'right'], [2662, 1896, 700, 'left'], [2716, 1976, 900, 'up'], [2700, 2024, 700, 'right'], [2500, 2008, 1500, 'down']], ['Why am I always the Night?', 'Is Flick real fire?'], light, 64, True),
        p('milo', [[2848, 1712, 6000, 'up'], [2940, 1752, 1500, 'down'], [3100, 1624, 1500, 'down'], [2820, 1724, 2500, 'right']], ['I almost touched a dove!', 'They always fly off. Always.'], light, 58, True),
        p('poppy', [[2496, 2020, 5000, 'left'], [2710, 2020, 5000, 'down'], [*front('flower', -30, 40), 4000, 'up']], ['This one is for you. It\'s a weed.', 'I counted nine butterflies.'], light, 50, True),
        # the evening
        still('odo', 2506, 1698, 'right', ['One more and then home.', 'He says nine wolves. Yesterday it was four.'], when=[EVE]),
        still('wat', 2566, 1700, 'left', ['Nine wolves, I tell you!', 'Sit, sit. There is room.'], when=[EVE]),
        still('jory', 2602, 1674, 'left', ['My feet have the evening off.'], when=[EVE]),
        p('corin', [[2542, 1668, 20000, 'right'], [*front('mill'), 9000, 'down']], ['The wheel turns at night too. So do my thoughts.'], [EVE], 20),
        p('perrin', [[2536, 1714, 60000, 'up']], ['No letters at night. House rule.'], [EVE]),
        p('lina', [[3190, 1330, 12000, 'down'], [2940, 1212, 8000, 'down']], ['The lamps are pretty from up here.'], [EVE], 22),
        p('henderson', [[*front('cott1'), 20000, 'down'], [2166, 1800, 6000, 'right']], ['Biscuit is at Mae\'s again. Better stew.'], [EVE], 20)]


TALKERS = {'greta', 'abel', 'odo', 'wat', 'jory', 'tom', 'bess'}


def people(cast):
    got = []
    for c in folk():
        who = c['sheet'].split('/')[-1][:-4]
        assert c['sheet'] in cast, who
        if who in TALKERS:                                                         # with company they talk, not only when Lio comes by
            c['chats'] = True
        got.append(c)
    return got


def mae(L):
    """Grandma Mae's cottage on its meadow, with its garden, its well, and the orchard beside it."""
    house(L, Q.wing(21, RED, 160, 'stone', 'cream', -1), 1502, 1660)
    pen(L, 1330, 1496, 1650, 1720, 1470, 70)
    for im, x, y, b in ((P.WELL, 1622, 1652, (24, 12)), (P.CRATES, 1422, 1668, (20, 8)), (P.BARREL, 1574, 1668, (12, 7)), (P.SCARE, 1376, 1602, (10, 6)),
                        (named('stump', P.HOME(165, 635, 202, 663)), 1610, 1704, (24, 10)), (ROSE[0], 1618, 1580, (18, 11)), (BUSH[0], 1390, 1534, (20, 8)), (DARK_BUSH[2], 1352, 1544, (20, 8))):
        L.put(im, x, y, b)
    L.field(1346, 1606, 64, 80)
    patch(L, 1356, 1624, 4, 5, BLOOM, 14, 15)
    street_lamp(L, 1540, 1722)
    apple = P.muted(P.APPLE)
    for j in range(3):                                                              # the orchard
        for i in range(5):
            if (i, j) not in ((2, 1), (2, 2)):
                L.put(apple, 1000 + i * 66, 1580 + j * 62, (18, 11))
    L.free[1490:1735, 950:1320] = True                                             # (nothing wild among them)
    rail(L, 960, 1312, 1500)                                                       # (fenced on two sides, as the fields are: one runs in and out between the trees)
    posts_(L, 960, 1500, 1718)


def farms(L, rng):
    """The village's fields, south-west. What grows there stands in rows; crows and scarecrows have moved in."""
    house(L, Q.long(31, MOSS, 180, 'planks', 56, 2, True), 1140, 2320)
    house(L, Q.wing(32, MOSS, 150, 'cobble', 'cream'), 560, 2250)
    L.spread(1140, 2336, 130, 34)
    L.spread(560, 2264, 112, 28)
    corn, cabbage = F.tuft(21, F.GOLD, 9, 15), F.tuft(22, F.LEAF, 9, 9)
    crop = {'corn': corn, 'cabbage': trim(P.HOME(224, 225, 240, 239)), 'berry': F.shrub(23, F.LEAF), 'red': BLOOM[0], 'gold': BLOOM[3], 'blue': BLOOM[1], 'beans': F.shrub(24, F.LEAF), 'green': cabbage}
    for n, (x, y, w, h, what, dx, dy) in enumerate(((1340, 2180, 288, 176, 'corn', 12, 16), (1690, 2210, 200, 128, 'cabbage', 24, 16),
                                     (860, 2160, 160, 96, 'red', 14, 13), (640, 2290, 192, 96, 'cabbage', 24, 16), (300, 2180, 160, 112, 'gold', 14, 13), (300, 2370, 176, 112, 'green', 18, 16), (1040, 2420, 176, 96, 'blue', 14, 13))):
        L.field(x, y, w, h)
        rail(L, x - 20, x + w + 12, y - 14)                                        # fenced on two sides: the fence leads one along, and one can still run across the field
        posts_(L, (x - 20, x + w + 12)[n % 2], y - 14, y + h + 24)
        for j in range(y + 14, y + h + 1, dy):
            for i in range(x + 10, x + w - 6, dx):
                if rng.random() < 0.93:
                    L.put(crop[what], i + int(rng.integers(-1, 2)), j, None)
    for x, y in ((1484, 2280), (740, 2350)):                                        # (the camps have their own)
        L.put(P.SCARE, x, y, (10, 6))
    barrel, crates, cart = P.BARREL, P.CRATES, P.CART
    for im, x, y in ((cart, 1262, 2330), (crates, 1026, 2326), (barrel, 1222, 2328), (crates, 662, 2254), (barrel, 488, 2258), (cart, 456, 2276)):
        L.put(im, x, y, (int(trim(im).width * 0.8), 8), form='round' if im is barrel else 10)
    for x, y in ((1038, 2374), (502, 2314), (1530, 2080), (760, 2070)):
        street_lamp(L, x, y)


def places(L, rng):
    """What there is to find out there."""
    ruin, put = P.RUIN, L.put
    bridge(L, 3734, 640, 170, ROAD - 14)
    bridge(L, 5446, 1440, 106, ROAD - 14)
    bridge(L, 5346, 2090, 106, LANE)
    bridge(L, 4702, 112, 106, LANE)                                                 # three small ones, to land that nobody could get to
    bridge(L, 4188, 2196, 106, LANE)
    pier(L, 60, 2296, 2376)
    pier(L, 470, 1130, 1250)
    pier(L, 4724, 2280, 2420)
    pier(L, 4990, 2286, 2478)                                                        # over to the island
    # the fallen chapel on its hill
    for n, x, y in (('White_ruins1', 1960, 320), ('White_ruins2', 2230, 320), ('White_ruins3', 1870, 430), ('White_ruins4', 2300, 430), ('White_ruins5', 2280, 520), ('White_ruins4', 2100, 260)):
        im = ruin(n)
        put(im, x, y, (int(trim(im).width * 0.7), 14), form=14)
    for i in range(10):
        put(P.GRAVES[i % 5], 1870 + (i % 5) * 30, 490 + (i // 5) * 36, (12, 5), form=5)
    # the high stones: they stood in a ring. Those on the near side have fallen
    for i in range(9):
        a = i / 9 * math.tau
        x, y = 250 + 146 * math.cos(a), 236 + 92 * math.sin(a)
        put(F.menhir(50 + i, 30 - i % 3 * 3, 58 - i % 4 * 5, rune='#8fe0d8' if i % 2 else None) if math.sin(a) < 0.1 else F.stone(50 + i, 34, 24), x, y, (24, 12))
    # the ruined keeper's tower (the Shade Sentinel stands in it)
    for n, x, y in (('Blue-gray_ruins1', 1290, 200), ('Blue-gray_ruins2', 1510, 200), ('Blue-gray_ruins3', 1270, 320), ('Blue-gray_ruins4', 1530, 330), ('Blue-gray_ruins5', 1400, 140)):
        im = ruin(n)
        put(im, x, y, (int(trim(im).width * 0.7), 14), form=14)
    # the quarry's blocks
    big, big2, mid, mid2 = F.boulder(31, 58, 50), F.boulder(32, 52, 44), F.stone(33, 36, 30), F.stone(34, 30, 24)       # along its walls: the middle is free
    for im, x, y in ((big, 540, 460), (big2, 600, 430), (mid, 520, 520), (big, 1040, 460), (mid2, 1080, 510), (big2, 990, 430), (mid, 520, 660), (mid2, 640, 720), (big, 1100, 640), (mid, 880, 420)):
        put(im, x, y, (int(trim(im).width * 0.88), 18))
    # the woods: what is oldest stands furthest in
    fo = lambda n: P.muted(vendor('forest-objects', 'PNG', 'Assets_no_shadow', n + '.png'))
    roots = {'Mega_tree1': (54, 18, -14), 'Mega_tree2': (54, 20, -2), 'Tree_idol_wolf': (30, 13, 4), 'Tree_idol_deer': (42, 16, 8), 'Tree_idol_human': (88, 30, 5), 'Living gazebo1': (62, 16, 2),
             'Curved_tree1': (42, 16, -5), 'Curved_tree2': (33, 14, 6), 'Curved_tree3': (28, 12, -9), 'Luminous_tree1': (32, 13, -1), 'Luminous_tree2': (26, 12, 2), 'Luminous_tree3': (20, 11, 1),
             'Light_balls_tree1': (24, 12), 'Light_balls_tree2': (22, 11, 2), 'Willow1': (22, 12, 4), 'Willow2': (20, 11), 'Willow3': (18, 10, -2)}             # (no two stand alike, and none in the middle of its crown)
    for n, x, y in (('Mega_tree1', 5444, 720), ('Mega_tree2', 5984, 780), ('Tree_idol_wolf', 4824, 1730), ('Tree_idol_deer', 4330, 420), ('Tree_idol_human', 5800, 90), ('Living gazebo1', 5884, 1290), ('Curved_tree1', 5304, 760),
                    ('Curved_tree2', 5644, 800), ('Curved_tree3', 4704, 1760), ('Luminous_tree1', 5544, 1160), ('Luminous_tree2', 5904, 1130), ('Luminous_tree3', 5624, 1330), ('Luminous_tree1', 5984, 1220), ('Light_balls_tree1', 5784, 1100),
                    ('Light_balls_tree2', 5664, 1110), ('Willow1', 4844, 2300), ('Willow2', 5084, 2290), ('Willow3', 4524, 2640), ('Willow1', 5144, 2260), ('Willow2', 4444, 2600), ('Willow1', 260, 1160), ('Willow3', 700, 1240), ('Willow2', 4914, 2510)):
        im = named('tree', fo(n))
        put(im, x, y, roots[n])
        if n.startswith(('Lum', 'Light')):
            L.lamp(x, y - 4, 104, '#d8f0a8', int(trim(im).height * 0.6), 0.6)
    # signposts where the roads part
    sign = [named('sign', trim(vendor('fields-tileset', '2 Objects', '3 Pointer', f'{i}.png'))) for i in (1, 4)]
    for i, (x, y) in enumerate(((2920, 2540), (1840, 2120), (4264, 2120), (1520, 2000), (1150, 2140), (4430, 2040), (4880, 1980), (5174, 1610), (2160, 730), (3080, 2590))):
        put(sign[i % 2], *beside(L, x, y, 10, 6), (8, 5), form='flat')
    L.spots = [*(beside(L, x, y, 14, 8) for x, y in SPOTS[:12]), *SPOTS[12:]]          # (a lantern post stands beside the road)


def meadows(L):
    """The tall grass, on its grid. It stands in patches, closed and with round lobes, on open ground: more of them round the camps and along the lanes, so that they lead the way.
    Each patch is of one kind: green, now and then one that bears seeds, blue-green in the deep wood; and near the shadows it has turned violet."""
    from maps import grass
    (cw, ch), (rows, cols) = grass.CELL, L.tall.shape
    at = lambda a: a[ch // 2:rows * ch:ch, cw // 2:cols * cw:cw]
    no = L.road | L.cobble | L.water | L.face | L.solid | L.soil | L.stairs | L.lawn | L.town
    for x, y, w, h in L.blocks + L.thin:
        no[max(0, y - 2):y + h + 6, max(0, x - 4):x + w + 4] = True
    clear, lane = at(ndimage.distance_transform_edt(~no)), at(ndimage.distance_transform_edt(~L.trod))
    X, Y = np.meshgrid(np.arange(cols) * cw + cw / 2, np.arange(rows) * ch + ch / 2)
    big, rag, dry = noise((rows, cols), 7, 91), noise((rows, cols), 2, 92), noise((rows, cols), 24, 93)
    want = big * 0.86 + rag * 0.14 + 0.05 * np.exp(-((lane - 40) / 46) ** 2)
    near, inner = np.full((rows, cols), 9.0), np.zeros((rows, cols), bool)
    for x, y, r in [(g[1], g[2], g[3]) for g in GROUNDS] + [(x, y, 130) for _, x, y in LAIRS]:
        e = np.hypot((X - x) / r, (Y - y) / (r * 0.68))
        inner |= e < 1.08
        want += 0.13 * np.exp(-((e - 1.30) / 0.22) ** 2)
        near = np.minimum(near, e)
    for x, y in L.spots:                                                           # nothing stands before what one should find
        inner |= np.hypot(X - x, (Y - y) * 1.3) < 30
    round_ = np.hypot(*np.mgrid[-2:3, -2:3]) < 2.6
    m = ndimage.binary_opening((want > 0.625) & (clear > 7) & (lane > 4) & ~inner, round_)
    m = ndimage.binary_closing(np.pad(m, 4), round_)[4:-4, 4:-4] & (clear > 7) & (lane > 4) & ~inner
    lab, n = ndimage.label(m)
    m &= np.bincount(lab.ravel())[lab] > 34                                        # no crumbs of it
    lab, n = ndimage.label(m)
    ids = np.arange(1, n + 1)
    mean = lambda a: np.concatenate([[0], ndimage.mean(a, lab, ids)])[lab]
    deep = ndimage.distance_transform_edt(np.pad(m, 1), (ch, cw))[1:-1, 1:-1]
    high = np.where(deep < 9, 0, np.where(rag < 0.52, 1, 2))
    kind = np.where(mean(((X > 4544) & (Y < 1960) | (X > 5324)).astype(float)) > 0.5, 2, np.where(mean(dry) > 0.585, 1, 0))
    own = np.concatenate([[0], np.random.default_rng(94).random(n)])[lab]
    kind = np.where((mean(near) < 1.5) & (own < 0.42), 3, kind)                     # (some of what stands round a camp)
    L.tall = np.where(m, 1 + kind * 3 + high, 0).astype(np.uint8)
    print(f'  tall grass on {m.mean():.1%} of the map: {n} patches, {m.sum()} clumps, ' + ', '.join(f'{((L.tall[m] - 1) // 3 == k).sum()} {q}' for k, q in enumerate(grass.KINDS)))


def marks(L, camp):
    """What one finds along the lanes: feathers, or the marks of claws, say who lives ahead before he is seen. And at the lane's edge stand the shadows' posts, each in sight of the last, with a
    lantern that burns at night: they lead from one to the next up to the camp."""
    from maps import campkit as C
    dark = ('#4a3a7a', '#2e2450', '#1c1634')
    goose, crow, claw = [C.feather(0), C.feather(1)], [C.feather(0, dark), C.feather(1, dark)], [C.claws()]
    who = {'The Goose Meadow': goose, 'The Orchard': crow, 'The Bean Field': crow, 'The Miller\'s Field': crow, 'The South Wood': claw, 'The Old Sawmill': claw, 'The Boar Slope': claw, 'The Birch Glade': claw}
    count = 0
    for line in L.lanes:
        run = 0.0
        for (ax, ay), (bx, by) in zip(line, line[1:]):
            run += math.hypot(bx - ax, by - ay)
            c = min(camp, key=lambda c: math.hypot((bx - c.x) / c.rx, (by - c.y) / c.ry))
            e = math.hypot((bx - c.x) / c.rx, (by - c.y) / c.ry)
            if run < (40 if e < 1.8 else 54) or not 1.15 < e < 3.4:
                continue
            run, count = 0.0, count + 1
            side = 1 if count % 2 else -1
            nx, ny = -(by - ay), bx - ax
            n = max(1, math.hypot(nx, ny))
            ims = who.get(c.name)
            if ims:
                im = ims[count // 2 % len(ims)]
                x, y = bx + nx / n * side * 15, by + ny / n * side * 12
                here = np.s_[max(0, int(y) - 6):int(y) + 6, max(0, int(x) - 8):int(x) + 8]
                if not (L.water[here] | L.face[here] | L.solid[here] | L.stairs[here] | L.free_way[here]).any():         # (nor on a bridge)
                    L.stamp(im, int(x - im.width / 2), int(y - im.height / 2))
            if count % 3 == 0:
                x, y = bx + nx / n * side * 37, by + ny / n * side * 33
                here = np.s_[max(0, int(y) - 12):int(y) + 8, max(0, int(x) - 14):int(x) + 14]
                if not (L.water[here] | L.face[here] | L.solid[here] | L.stairs[here] | L.road[here] | L.cobble[here]).any():
                    L.put(C.post(count, True), x, y, (8, 5), lit=C.warm)
                    L.lamp(x + 7, y, 46, '#ffc070', 30, 0.45)


def hedge(L, taken):
    """Bushes in the gaps that a wood is closed at: what one can't go through has to look like it."""
    shut = L.stops() & ~(L.water | L.face | L.solid | L.free | L.road | L.trod | L.cobble)
    for q in L.props:                                                              # what stands there fills its own place
        if q['pos'][1] + q['im'].height > q['base'] - 2:
            half = 15 if q.get('tree') else q['im'].width // 2
            x = q['pos'][0] + q['im'].width // 2
            shut[max(0, q['base'] - 14):q['base'] + 3, max(0, x - half):x + half] = False
    ys, xs = np.nonzero(ndimage.distance_transform_edt(shut, (1.4, 1)) > 6)
    rng, n = np.random.default_rng(L.seed + 113), 0
    for i in rng.permutation(len(ys)):
        x, y = int(xs[i]), int(ys[i]) + 5
        cx, cy = x // 32, y // 32
        if any(abs(x - a) < 27 and abs(y - b) < 17 for j in (-1, 0, 1) for k in (-1, 0, 1) for a, b in taken.get((cx + j, cy + k), ())):
            continue
        im = (DARK_BUSH + BUSH)[int(rng.integers(6))]
        if L.hides(im, x, y):
            continue
        taken.setdefault((cx, cy), []).append((x, y))
        L.put(im, x, y, (int(im.width * 0.86), 14))
        n += 1
    return n


def nature(L, rng):
    """What fills the rest, by rules. A wood is no carpet: its trees stand in groups, close together, and between the groups lies open land, wide enough to run and to shake off whoever comes after one.
    A group stops one as a whole (kit.Land.stops), and bushes fill its gaps, so one sees that there is no way through. No bush grows out in the open, and round the camps no trees do.
    Firs in the hills, broad trees in the south, the dark kinds deep in the east; flowers in patches everywhere else."""
    near = noise((H // 8, W // 8), 9, 78)
    group = noise((H // 8, W // 8), 21, 79)                                        # where the groups are: some 170 px from one to the next
    at = lambda n, x, y: n[min(H // 8 - 1, max(0, int(y) // 8)), min(W // 8 - 1, max(0, int(x) // 8))]
    at_all = lambda n: np.repeat(np.repeat(n, 8, 0), 8, 1)[:H, :W]
    dark = lambda x, y: L.grove[min(H - 1, max(0, int(y))), min(W - 1, max(0, int(x)))]
    grown = lambda x, y: L.tall[min(L.tall.shape[0] - 1, max(0, int(y) // 8)), min(L.tall.shape[1] - 1, max(0, int(x) // 12))] > 0      # (the tall grass)
    deep = lambda x, y: x > 4544 and y < 1960 or x > 5324
    hills = lambda x, y: x < 4544 and y < 900
    room, taken = L.room(), {}
    ways = ndimage.distance_transform_edt(~(L.road | L.trod | L.cobble)).astype(np.float32)
    count = lambda *n: sum(n)
    broad = dict(foot=(0.86, 14))                                                  # a bush or a stone stops one all across

    def stand(where):                                                              # how likely a tree is: sure in the middle of a group, none far from it
        def f(x, y):
            if not dark(x, y) or not where(x, y):
                return 0
            d = ways[min(H - 1, max(0, int(y))), min(W - 1, max(0, int(x)))]
            g = at(group, x, y) + 0.05 * math.exp(-((d - 84) / 32) ** 2)
            return 0.96 if g > 0.63 else 0.012
        return f
    wood = lambda f, kinds, gap, s, **k: L.wood(f, kinds, gap, room, taken=taken, seed=s, **k)
    leafy = [(t, 3) for t in BROAD] + [(t, 2) for t in SLIM] + [(ROSE[0], 0.3), (ROSE[1], 0.3)]
    bloom = [(t, 1.6) for t in ROSE] + [(t, 2) for t in SLIM] + [(BROAD[0], 1), (BROAD[2], 1)]                    # the blossom wood, south of the gate
    young = [(t, 3) for t in SLIM] + [(t, 1) for t in BROAD] + [(FIR[1], 0.5)]                                   # round the fields
    firs = [(t, 3) for t in FIR] + [(SLIM[0], 0.8), (BROAD[2], 0.5)]
    old = [(t, 3) for t in NIGHT] + [(t, 2) for t in FIR] + [(BROAD[1], 0.8)]
    spring = lambda x, y: 1880 < x < 4500 and y > 2100
    fields = lambda x, y: x <= 1880 and y > 2060
    stones_ = {}
    bare = lambda x, y: not any(grown(x + i, y + j) for i in (-18, 0, 18) for j in (-4, 10, 26))                                            # (in it one would only see crumbs of a stone)
    stones = L.wood(lambda x, y: 0.24 if bare(x, y) and dark(x, y) and hills(x, y) and at(group, x, y) > 0.55 else 0, [(F.stone(1, 34, 28), 1), (F.stone(5), 1), (F.boulder(2, 48, 40), 0.3)], 74, room, taken=stones_, seed=40, off=10, **broad)
    taken.update({k: list(v) for k, v in stones_.items()})
    trees = count(wood(stand(deep), old, 58, 1, off=20), wood(stand(lambda x, y: hills(x, y) and not deep(x, y)), firs, 56, 2, off=20), wood(stand(lambda x, y: spring(x, y) and not deep(x, y)), bloom, 60, 5, off=20),
                  wood(stand(fields), young, 54, 6, off=20), wood(stand(lambda x, y: not (deep(x, y) or hills(x, y) or spring(x, y) or fields(x, y))), leafy, 60, 3, off=20),
                  wood(lambda x, y: 0.012 if not dark(x, y) else 0, leafy, 70, 4, off=30))
    fill = {k: list(v) for k, v in stones_.items()}
    small = lambda f, kinds, gap, s, **k: L.wood(f, kinds, gap, room, taken=fill, seed=s, **k)
    for q in L.props:                                                              # nothing small grows into a trunk
        if q.get('tree'):
            fill.setdefault((int(q['pos'][0] + q['im'].width / 2) // 32, q['base'] // 32), []).append((q['pos'][0] + q['im'].width / 2, q['base']))
    among = lambda x, y: dark(x, y) and at(group, x, y) > 0.52
    bushes = hedge(L, fill)
    shut = ndimage.distance_transform_edt(~(L.stops() & ~(L.water | L.face | L.solid | L.free)), (1.4, 1))        # a shrub is a bush too, and stops one: it grows only where a wood is closed anyway
    bushes += small(lambda x, y: 0.5 if among(x, y) and shut[min(H - 1, int(y)), int(x)] < 6 else 0, [(b, 1) for b in SHRUB], 30, 12, off=9, foot=(0.86, 8))
    floor = [(FERN[0], 1), (FERN[1], 1), (F.twig(1), 0.6), (F.twig(2), 0.6), (F.stump(1), 0.25), (named('mushroom', trim(P.HOME(69, 595, 93, 620))), 0.25)]
    under = small(lambda x, y: 0.30 if among(x, y) and not grown(x, y) else 0, floor, 24, 13, off=6, block=False)
    drift = lambda x, y: at(near, x, y)
    grass = small(lambda x, y: 0.16 if not among(x, y) and not grown(x, y) else 0, [(TUFT[0], 2), (TUFT[1], 2), (FERN[2], 0.4)], 30, 14, off=5, block=False)
    flowers = 0
    for i, b in enumerate(BLOOMS):                                                 # each kind has patches of its own
        flowers += small(lambda x, y, i=i: 0.80 if not among(x, y) and not grown(x, y) and drift(x + i * 640, y + i * 330) > 0.86 else 0, [(q, 1) for q in b], 22, 20 + i, off=5, block=False)
    n = 0
    deepness = ndimage.distance_transform_edt(L.water)
    pads, calm = [F.lily(i) for i in range(8)], (L.flow == 0) & L.water & (at_all(near) > 0.60)
    for y, x in zip(*np.nonzero((deepness > 8) & (deepness < 34) & calm & (rng.random((H, W)) < 0.0024))):          # lilies, in some still bays, a few beside each other
        if all(abs(x - a) > 13 or abs(y - b) > 8 for _, a, b in L.pads):
            L.pads.append((pads[n % 8], int(x) - 6, int(y) - 4))
            n += 1
    reeds, k = [F.reeds(i) for i in range(6)], 0
    for y, x in zip(*np.nonzero((deepness > 1) & (deepness < 5) & (at_all(group) > 0.57) & (rng.random((H, W)) < 0.012))):      # and reeds where it is shallow, in stands
        here = np.s_[max(0, y - 26):y + 26, max(0, x - 26):x + 26]
        if L.free_way[here].any() or L.trod[here].any() or L.cobble[here].any() or L.face[here].any() or any(abs(x - a) < 11 and abs(y - b) < 7 for a, b in fill.get(('reed', x // 64, y // 64), [])):
            continue
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                fill.setdefault(('reed', x // 64 + i, y // 64 + j), []).append((x, y))
        L.put(reeds[k % 6], int(x), int(y) + 2, None, form='flat')
        k += 1
    print(f'  {trees} trees, {bushes} bushes, {under + grass} ferns and tufts, {flowers} flowers, {stones} stones, {n} lilies, {k} stands of reed')
