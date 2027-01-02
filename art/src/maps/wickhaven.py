"""Wickhaven and its outskirts (chapters 1 to 3): 6144 x 2880, seventy-seven screens.

The town lies in the north-east corner, under the cliff that the river falls over: 2300 x 1440 px, some fifty houses of all sizes along winding streets, a market place, a mill on the river, a chapel on its
hill, a green, gardens, and those who live there going about their day. No wall runs round it, the land itself shuts it in: the cliff in the north, the wide mill brook in the east, Mae's hill and a knoll in the
west, and in the south shoulders of rock, between which the great gate stands (shut at night). In the west there are only two piers with lanterns, and a guard.

Danger grows with the distance from it (the user, 2027-01-01: "Put the town at the corner of the map. Low-level & friendly-looking mobs should be nearby the town, while shadow mobs & bosses should be further").
Round the town lie meadows, fields, Mae's orchard, ponds and the mere, and creatures live in them: geese, bees, hedgehogs, frogs, toadlings (levels 1 to 4). Then comes a river, the Wend, with one bridge: that
is the border. Beyond it the woods begin, and the shadows (5 to 9), and beyond the Lantern brook live the strongest of them (10 to 14). The three bosses wait there in the order of the chapters, each further off
than the one before: the Gloomhound in the first wood, the Thornmother deep in it, the Shade Sentinel in his tower in the far corner. Each camp on that side stands on its own kind of ground: the high ground
in the north with the quarry, the chapel and the standing stones, the Whispering Woods under it, the burnt fields and the marsh south of the road.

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
from maps import carts as C
from maps import goods
from maps import houses as Q
from maps import life
from maps import meadowcamps
from maps import shops as S
from maps import stuff as T
from maps import world
from maps.kit import Land, bake, named, noise, trim, vendor
from maps.lay import (BLOOM, BLOOMS, BROAD, BUSH, DARK_BUSH, DOOR, FERN, FIR, LANE, NIGHT, ROAD, ROSE, SHRUB, SLIM, STREET, TRAIL, TUFT, Room, bed, beside, bridge, hang, groves, hedge, hill_starts, house, marks, meadows,
                      patch, pen, people, pier, planter, posts_, rail, street_lamp)

W, H = 6144, 2880
GATE = (4950, 1820)                                                             # the great gate, in the south of the town
BOX = (3510, 0, 6140, 1960)                                                   # the town, with all that belongs to it: x0, y0, x1, y1
WEND, BROOK_ = (2778, 1796), (964, 2030)                                        # the two bridges on the western road, where it gets darker

GROUNDS = [                                                                     # where somebody lives: name, middle, half its width, the level of those who live there, who, how many
    # a camp is as big as the screen or bigger, for one stays: who lives there comes back out of its den as fast as it falls (game/scripts/levels/region.gd)
    # round the town: creatures that would rather be left alone
    ('The Goose Meadow', 4400, 2316, 290, 1, ['goose', 'dew-slime'], 22),
    ('The Cherry Hill', 4450, 184, 236, 1, ['bumblebee', 'dew-slime'], 18),
    ('The Washing Stones', 5310, 2214, 212, 2, ['dew-slime', 'frog'], 18),
    ('The Orchard', 3180, 560, 250, 2, ['bumblebee', 'hedgehog'], 20),
    ('The Miller\'s Field', 4240, 2694, 250, 2, ['hedgehog', 'goose'], 20),
    ('The Bean Field', 3660, 2652, 256, 3, ['bumblebee', 'toadling'], 20),
    ('The Turnip Field', 3040, 2618, 245, 3, ['radishling', 'hedgehog'], 20),
    ('The Mere Shore', 5150, 2672, 226, 4, ['frog', 'goose'], 20),
    ('The Heron Pond', 2920, 1000, 205, 4, ['frog', 'dew-slime'], 18),
    ('The Mushroom Ring', 3220, 1600, 276, 4, ['toadling', 'radishling'], 24),
    # over the Wend: the shadows
    ('The Birch Glade', 2100, 1330, 268, 5, ['gloom-wolf', 'gloomling'], 22),
    ('The Old Sawmill', 2190, 2600, 300, 6, ['thorn-boar', 'snuffer'], 24),
    ('The Boar Slope', 1590, 728, 236, 6, ['thorn-boar', 'dusk-hare'], 20),
    ('The Burnt Farm', 1610, 2344, 205, 7, ['shadow-scarecrow', 'snuffer'], 18),
    ('The South Wood', 1530, 2724, 212, 7, ['gloom-wolf', 'shadow-crow'], 18),
    ('The Fallen Chapel', 2105, 380, 262, 8, ['long-night-shade', 'silent-ghost'], 22),
    ('The Hollow Way', 1600, 1480, 276, 9, ['gloom-wolf', 'snuffer', 'murk-slime'], 24),
    # and over the Lantern brook
    ('The Old Quarry', 790, 580, 268, 10, ['mine-shade', 'thorn-boar'], 22),
    ('The High Stones', 1390, 222, 194, 11, ['hollow-knight', 'long-night-shade'], 16),
    ('The Drowned Graves', 540, 2540, 290, 12, ['long-night-shade', 'murk-slime', 'night-drummer', 'silent-ghost'], 24),
    ('The Lantern Grove', 880, 1380, 214, 13, ['rot-treant', 'rot-stag', 'gloom-wolf'], 18),
    ('The Last Clearing', 300, 1410, 238, 14, ['rot-treant', 'thorn-archer', 'hollow-knight'], 22),
]
TAME = {g[0] for g in GROUNDS if g[4] < 5}                                      # no fire of the Night burns there, no grass turns violet
SPOTS = [*[(5136, 1206), (5024, 1886), (3590, 2070), (3520, 1262), (4870, 2650), (5776, 1890), (2880, 1750), (2060, 2080), (1990, 760), (1070, 1990), (1100, 776), (420, 2090)],            # the lantern posts,
         *[(6040, 186), (3900, 490), (6024, 560), (5770, 2572), (6010, 1790), (3440, 70), (2800, 620), (2640, 60), (2800, 1480), (2770, 2800), (4480, 2850),                              # the chests: round the town,
           (2330, 260), (380, 404), (1360, 1120), (1900, 2850), (70, 1230), (1040, 2820), (60, 2846), (112, 2440)]]                                                                      # and on the other side
SIGNS = {'The South Wood': 'crow', 'The Old Sawmill': 'claw', 'The Boar Slope': 'claw', 'The Birch Glade': 'claw', 'The Hollow Way': 'claw', 'The Burnt Farm': 'crow', 'The Goose Meadow': 'goose'}      # what lies along the lanes there
LAIRS = [('gloomhound', 1890, 1800), ('thornmother', 640, 1866), ('sentinel', 240, 226)]

deep = lambda X, Y: (Y > 900) & (X < 1230) | (Y > 900) & (Y < 2000) & (X < 1900)          # where the wood is at its darkest (for numbers and for whole arrays)


def build():
    L = Land(W, H, 27)
    L.market = MARKET
    rng = np.random.default_rng(5)

    terraces(L)
    town_hills(L)
    waters(L)
    ways(L)
    grounds(L)
    L.shore(-9, 20)
    the_fall(L)
    L.starts = [q for q in L.starts if not (4700 < q[0] < 5660 and q[1] < 400)]                    # (people live there: no boulders before their stairs)
    hill_starts(L)
    for n, x, y, r, lv, who, many in GROUNDS:                                       # (no wood right at a camp: one has to get out of it on every side)
        L.clear(x, y, r * 1.3, r * 0.68 * 1.4)
    for n, x, y in LAIRS:
        L.clear(x, y, 170, 120)

    who = people(folk(), TALKERS)
    village(L, rng)
    mae(L)
    farms(L, rng)
    places(L, rng)
    camp = camps.build(L, GROUNDS, {**camps.SCENES, **meadowcamps.SCENES}, {**camps.HAVE, **meadowcamps.HAVE}, lambda L: camps.lairs(L, LAIRS))
    woods = groves(L, [*[(g[1], g[2], g[3] * 1.06, g[3] * 0.74) for g in GROUNDS], *[(x, y, 150, 96) for _, x, y in LAIRS],
                       (4950, 640, 1180, 300), (4950, 1120, 1240, 800), (5190, 170, 500, 210), (3886, 180, 290, 180), (3420, 1000, 230, 150), (3180, 300, 400, 170), (2880, 800, 230, 120),          # no wood in the town, among the sheep, on Mae's hill,
                       (3700, 2320, 620, 190), (3040, 2230, 330, 190), (4560, 2010, 300, 80), (5300, 1970, 400, 100), (5900, 2000, 220, 190), (5470, 2420, 150, 80)])   # round the fields and in the meadows before the gate
    L.shown += [(x, y, 22, 34 if i < 12 else 20) for i, (x, y) in enumerate(L.spots)]
    meadows(L, GROUNDS, LAIRS, deep, tame=TAME)
    marks(L, camp, SIGNS, TAME)
    nature(L, rng, woods)

    posts, chests = L.spots[:12], L.spots[12:]
    extra = {
        'region': 'wickhaven', 'chapters': [1, 2, 3], 'spawns': {'start': [4960, 1140], 'gate': [4950, 1880], 'village': [4960, 1140], 'from_arena': [4950, 1880], 'west': [70, 1930], 'south': [4770, 2796], 'east': [6070, 2176]},
        'posts': [list(p) for p in posts],
        'people': who, 'beasts': beasts(),
        'grounds': [{'name': g[0], 'at': [g[1], g[2]], 'r': g[3], 'level': g[4], 'kinds': g[5], 'many': g[6], 'camp': c, **({'tame': True} if g[0] in TAME else {})} for g, c in zip(GROUNDS, camp)],
        'lairs': [{'boss': n, 'at': [x, y]} for n, x, y in LAIRS],
        'chests': [{'pos': [x, y]} for x, y in chests],
        'exits': world.exits('wickhaven', W, H)}
    sky = {'forecast': {'day': 'clear', 'afternoon': 'rain', 'night': 'snow'}}
    bake('wickhaven', 'Wickhaven', L, sky, extra)


def terraces(L):
    """The high ground, the highest first. Nowhere does a cliff run straight for long; it is level only where a stair goes up."""
    L.hill([(1840, 130), (2060, 96), (2300, 150), (2396, 240), (2410, 420), (2350, 580), (1860, 580), (1790, 440), (1770, 270)], 64)                       # the chapel's hill
    L.hill([(-80, -80), (1660, -80), (1630, 160), (1670, 340), (1560, 470), (1250, 470), (1160, 380), (1100, 280), (940, 236), (740, 250), (560, 310), (480, 410), (380, 470), (170, 470), (60, 410), (-80, 430)], 84)           # in the west the tower, in the east the standing stones
    L.hill([(-80, -90), (2500, -90), (2450, 160), (2540, 430), (2494, 640), (2520, 820), (2440, 960), (2330, 1016), (2200, 930), (1990, 930), (1900, 980), (1810, 1000), (1650, 1000), (1560, 950), (1450, 906), (1330, 920), (1220, 880), (1110, 820), (900, 820),
            (800, 880), (700, 970), (540, 1020), (380, 990), (240, 900), (90, 880), (-80, 950)], 84)
    L.hill([(3540, -90), (6230, -90), (6230, 330), (5904, 330), (5844, 385), (5694, 385), (5624, 330), (5510, 330), (5430, 385), (5180, 385), (5100, 325), (4710, 325), (4630, 390), (4290, 390), (4210, 330), (3850, 330), (3770, 400), (3600, 400),
            (3540, 330)], 84)                                                       # the cliff behind the town: one can walk along its edge
    L.hill([(2710, -90), (3700, -90), (3690, 240), (3724, 520), (3744, 820), (3700, 1036), (3600, 1110), (3510, 1130), (3330, 1130), (3200, 1086), (3100, 1130), (3010, 1210), (2790, 1210), (2704, 1120), (2690, 900), (2694, 740), (2744, 480), (2660, 200)], 64)          # Mae's hill, with the orchard and the pond
    L.hill([(-80, 1180), (240, 1156), (480, 1190), (620, 1280), (664, 1420), (620, 1560), (540, 1640), (340, 1640), (190, 1600), (60, 1656), (-80, 1640)], 76)       # the last clearing


def waters(L):
    """The river, its fall into the town, the mere; the mill brook, which is the town's eastern edge; the Wend and the Lantern brook, which part the land and wind through it; the ponds and the marsh."""
    L.stream([(5700, -60), (5724, 120), (5750, 280), (5762, 410)], (96, 148))
    L.stream([(5762, 360), (5762, 490)], (146, 136))
    L.pool(5752, 518, 122, 56)
    L.stream([(5756, 500), (5718, 560), (5680, 610), (5614, 700), (5590, 860), (5590, 1100), (5648, 1240), (5654, 1350), (5600, 1460), (5590, 1580), (5600, 1700), (5600, 1840), (5626, 1950), (5590, 2080), (5630, 2210), (5710, 2310), (5700, 2420)], (74, 66))
    x, y = next(q[2:4] for q in homes() if q[0] == 'mill')                          # at the mill's low wing the bank bends in, and there its wheel hangs
    L.bay([(x + 50, y + 34, 40, 21), (x + 86, y + 40, 42, 28)])
    L.pool(6106, 470, 44, 26)                                                       # the mill brook comes out from under the cliff
    L.stream(BROOK, (62, 104))
    L.pool(5770, 2590, 400, 190)                                                    # the mere, and out of it over the map's edge
    L.pool(6010, 2460, 250, 170)
    L.pool(5930, 2780, 330, 150)
    L.stream([(5640, 2690), (5720, 2800), (5740, 2940)], (150, 140))
    L.island(5770, 2580, 130, 62)
    L.stream([(2600, -40), (2560, 180), (2646, 440), (2590, 680), (2604, 900), (2570, 1090), (2492, 1230), (2500, 1390), (2600, 1530), (2730, 1650), (2778, 1796), (2710, 1940), (2580, 2050), (2490, 2190), (2520, 2340), (2630, 2450), (2690, 2590), (2620, 2730),
              (2510, 2820), (2500, 2940)], (64, 90))
    L.pool(2484, 1310, 74, 62)                                                      # where it turns it is broad and still
    L.pool(2500, 2230, 76, 60)
    L.pool(2690, 2590, 70, 66)
    L.pool(2880, 786, 150, 82)                                                      # the herons'
    L.pool(2970, 830, 86, 46)
    L.pool(1210, 1120, 150, 62)                                                     # the Lantern pool, and its brook
    L.stream([(1210, 1150), (1170, 1260), (1180, 1390), (1244, 1510), (1236, 1650), (1150, 1760), (1020, 1850), (956, 1950), (968, 2080), (1076, 2190), (1200, 2290), (1250, 2430), (1190, 2570), (1110, 2700), (1160, 2930)], (44, 74))
    L.pool(1236, 2420, 60, 50)
    L.pool(862, 2716, 124, 62)                                                      # the marsh; between it and the brook one comes down to a chest
    L.pool(770, 2796, 180, 70)
    L.stream([(860, 2780), (890, 2850), (880, 2940)], (60, 70))
    L.pool(330, 2812, 150, 46)
    L.stream([(-40, 2340), (120, 2330), (210, 2440), (140, 2560), (-40, 2600)], (56, 56))


def ways(L):
    """The roads. They wind round hills, water and fields, part like the arms of a river and widen where they part; only on a bridge does one run straight for a while. (The user, 2027-01-01: "The roads
    layout are too rectangle. I don't like it".) How wide: see ROAD (what one walks on has to look like it, 3 to 7 tiles; at half of that they were threads)."""
    way = L.way
    way([(4950, 1800), (4950, 1880)], ROAD)
    L.spread(4950, 1910, 190, 70)
    way([(4950, 1890), (4924, 1990), (4810, 2084), (4640, 2104), (4460, 2030), (4290, 1950), (4110, 1950), (3940, 2030), (3790, 2140), (3610, 2184), (3430, 2130), (3280, 2016), (3130, 1920), (2960, 1846), (2778, 1796)], ROAD, rough=9)      # west, to the Wend,
    way([(2778, 1796), (2630, 1838), (2480, 1950), (2320, 2090), (2120, 2150), (1930, 2104), (1780, 1990), (1600, 1920), (1430, 1960), (1290, 2060), (1130, 2066), (964, 2030)], ROAD, rough=9)                                                   # from there to the Lantern brook
    way([(964, 2030), (820, 2040), (690, 2126), (530, 2180), (360, 2130), (220, 2010), (90, 1936), (-40, 1926)], ROAD, rough=9)                                                                                                                   # and to the hills
    way([(4900, 2030), (4960, 2150), (4920, 2280), (4796, 2390), (4744, 2530), (4800, 2640), *world.over('wickhaven', 'south', W, H, 130)[::-1]], ROAD, rough=6)             # south, to the sea
    way([(4960, 1930), (5100, 1900), (5270, 1908), (5440, 1954), (5626, 1950), (5760, 1926), (5890, 1960), (5970, 2070), (6050, 2166), (6184, 2190)], ROAD - 10, rough=8)                    # east, over the river
    way([(3910, 1440), (3790, 1470), (3680, 1540), (3620, 1660), (3680, 1790), (3660, 1920), (3580, 2040), (3470, 2140)], ROAD - 8, rough=8)         # out of the town's western side
    way([(3710, 1520), (3590, 1450), (3480, 1380), (3400, 1290), (3430, 1190), (3420, 1100)], ROAD - 24)                                            # to Mae's
    for x, y, rx, ry in ((4900, 2050, 130, 62), (3540, 2130, 130, 54), (3690, 1530, 100, 52), (2890, 1826, 90, 46), (2640, 1840, 84, 44), (2300, 2100, 110, 52), (1900, 2090, 100, 50), (860, 2040, 100, 48), (470, 2160, 100, 50), (5350, 1910, 100, 46), (5880, 1970, 90, 50)):
        L.spread(x, y, rx, ry)                                                      # where they part
    # where carts go now and then there are two ruts: to the farms, to the old sawmill, and up to the quarry
    L.ruts([(3600, 2190), (3650, 2310), (3600, 2420), (3640, 2500)])
    L.ruts([(3290, 2040), (3390, 2170), (3380, 2310), (3290, 2420), (3190, 2490)])
    L.ruts([(3640, 2290), (3790, 2420), (3950, 2460), (4090, 2570)])
    L.ruts([(2290, 2110), (2340, 2230), (2260, 2340), (2240, 2420)])
    L.ruts([(1150, 780), (1290, 840), (1440, 830), (1600, 880), (1760, 850), (1890, 880), (2030, 810)])
    lane = L.lane
    # round the town: short ways, one is never far from the next place
    lane([(4480, 2050), (4520, 2110), (4470, 2180)])                                                                                                  # the goose meadow
    lane([(5290, 1910), (5350, 2000), (5320, 2080)])                                                                                                  # the washing stones
    lane([(4830, 2370), (4940, 2400), (5010, 2480), (5050, 2570)])                                                                                    # the mere,
    lane([(5330, 2340), (5380, 2410), (5500, 2420)], TRAIL - 10)
    lane([(5900, 1980), (5950, 2090), (5900, 2200), (5800, 2290), (5790, 2380)], TRAIL - 8)                                                           # and to its island
    lane([(4750, 2560), (4640, 2620), (4510, 2650)])                                                                                                  # the miller's field
    lane([(4010, 2690), (3960, 2630), (3900, 2660)])                                                                                                  # from field to field
    lane([(3410, 2660), (3340, 2600), (3280, 2630)])
    lane([(3130, 1920), (3210, 1860), (3190, 1780)])                                                                                                  # the mushroom ring, from the road
    lane([(3620, 1650), (3550, 1590), (3480, 1630)])                                                                                                  # and from the town
    lane([(2960, 1570), (2870, 1620), (2780, 1530), (2790, 1410), (2870, 1340), (2860, 1270)])                                                        # along the Wend, up to the herons
    lane([(2860, 1210), (2870, 1160), (2900, 1100)])
    lane([(3420, 1100), (3330, 1010), (3200, 1040), (3090, 1000)])
    lane([(3340, 1000), (3250, 880), (3310, 780), (3240, 700)])                                                                                       # the orchard
    lane([(3430, 560), (3540, 520), (3640, 560), (3655, 480), (3655, 380), (3700, 296), (3800, 238), (3930, 236), (4060, 262), (4166, 306), (4290, 346), (4450, 352), (4600, 338), (4700, 284)])                     # up on the cliff, past the sheep and the cherry trees
    lane([(4168, 360), (4166, 300)])                                                                                                                  # (from the chapel)
    lane([(2930, 1850), (2890, 1970), (2770, 2070), (2700, 2210), (2760, 2340), (2870, 2450), (2900, 2520)], TRAIL - 8)                               # down the Wend, to the turnips
    # Nobody has made a way to the camps of the shadows. What leads there are lanes trodden through the tall grass: they wind, part, end at some find, and where one
    # loses itself, the wind in the grass goes on (the grass: meadows)
    lane([(2490, 1940), (2410, 1830), (2450, 1710), (2360, 1600), (2250, 1560), (2220, 1470)])                                                         # the first wood: the birch glade,
    lane([(2410, 1830), (2260, 1870), (2130, 1800), (1980, 1820)])                                                                                    # and the hound
    lane([(1930, 2100), (1990, 1990), (1910, 1870)], TRAIL - 6)
    lane([(2060, 1180), (2010, 1110), (2080, 1020), (2080, 880), (2020, 800), (2110, 700), (2100, 420)])                                               # up to the chapel
    lane([(2030, 800), (1900, 820), (1780, 740), (1690, 760)])                                                                                        # the boars
    lane([(1480, 660), (1400, 610), (1400, 440), (1400, 300)])                                                                                        # the standing stones
    lane([(1640, 1300), (1690, 1200), (1730, 1110), (1730, 980), (1680, 880)])                                                                        # the same from the hollow way,
    lane([(1640, 1930), (1720, 1830), (1650, 1740), (1660, 1650)])                                                                                    # and that from the road
    lane([(1890, 1800), (1790, 1750), (1710, 1810)], TRAIL - 6)
    lane([(1900, 2110), (1920, 2220), (1830, 2300), (1760, 2320)])                                                                                    # the burnt farm,
    lane([(1640, 2460), (1710, 2540), (1620, 2610)])                                                                                                  # the south wood,
    lane([(1930, 2640), (1840, 2720), (1710, 2730)])                                                                                                  # and from the sawmill
    lane([(1640, 2780), (1780, 2826), (1890, 2836)], TRAIL - 10)
    lane([(700, 2110), (770, 2020), (720, 1920)])                                                                                                     # over the brook: the thornmother,
    lane([(850, 2030), (870, 1920), (950, 1800), (1000, 1680), (940, 1590), (910, 1500)])                                                              # the lantern grove,
    lane([(950, 1260), (930, 1150), (1008, 1050), (1008, 860), (930, 770), (880, 660)])                                                              # the quarry,
    lane([(640, 640), (490, 700), (340, 680), (260, 590), (280, 510), (280, 440), (250, 290)])                                                        # and the far corner
    lane([(1160, 620), (1260, 700), (1380, 720)])
    lane([(340, 2110), (270, 1990), (340, 1880), (430, 1790), (440, 1600), (380, 1500)])                                                              # the last clearing
    lane([(700, 1410), (740, 1550), (680, 1680), (560, 1750), (440, 1790)], TRAIL - 8)
    lane([(560, 2180), (640, 2270), (590, 2370)])                                                                                                     # the graves
    lane([(330, 2130), (210, 2170), (110, 2240), (60, 2300), (60, 2380), (96, 2420)], TRAIL - 10)                                                     # the isle in the west
    lane([(850, 2060), (890, 2190), (1010, 2300), (1080, 2430), (1030, 2560), (960, 2640)], TRAIL - 10)
    for x, y0, y1, wide in ((2100, 570, 652, 84), (1956, 566, 652, 70), (2246, 566, 652, 70), (280, 460, 562, 72), (1400, 460, 560, 76), (1008, 810, 912, 84), (1730, 990, 1092, 78), (2080, 920, 1022, 80),
                            (3420, 1120, 1200, 84), (2860, 1200, 1282, 78), (3655, 392, 490, 72), (440, 1630, 1726, 80),
                            (4168, 334, 414, 76), (4992, 330, 410, 84), (5556, 336, 416, 76)):                # the last three go up from the town to the land on the cliff: "cannot be reached", the user said of it, for there was only the one in the west
        L.stair(x, y0, y1, wide)


def grounds(L):
    """The places' own ground (the camps bring theirs: maps/camps.py)."""
    for x, y, rx, ry in ((3420, 1090, 170, 44), (780, 570, 290, 160), (2100, 420, 190, 110)):
        L.spread(x, y, rx, ry)
    for x, y, rx, ry in ((240, 236, 150, 86), (1890, 1800, 120, 70), (640, 1866, 150, 80), (1400, 243, 140, 84)):
        L.spread(x, y, rx, ry, 'trod')


# ---- the town


WET = ['#1c1a2c', '#33293a', '#524242', '#735743', '#94724a', '#b89458', '#dcc084']                              # the cliff's stone, wet


def the_fall(L):
    """The river comes down into the town, between the stones of the cliff itself: nothing stands in its lip ("These rocks should not be here"), and no loose boulders lie on the wall beside it ("the
    rocks are not matched with the rock wall"). Two lie in the pool below."""
    top, foot, left, right = L.fall(5762)
    for i, (x, y, w, h) in enumerate(((5698, foot + 48, 28, 21), (5822, foot + 42, 23, 17))):           # each on a little island of its own: so the water has a white line round it
        L.island(x, y - h * 0.24, w * 0.46, h * 0.30)
        L.put(F.boulder(83 + i, w, h, WET, wet=True), x, y, (int(w * 0.8), 10))
    for i, (x, y) in enumerate(((right + 62, top - 8), (left - 66, foot + 44), (right + 96, foot + 34), (left - 34, top - 10))):
        L.put((BUSH + DARK_BUSH)[i + 1], x, y, (34, 13))                          # (none at the stair, which begins 30 px to the left of the rocks)
    L.clear(5756, foot + 40, 186, 92)
    L.clear(5762, top - 70, 170, 60)
    L.clear(5604, foot + 100, 62, 44)                                              # one can sit there for a while
    L.put(T.bench(0, 'up'), 5610, foot + 116, (36, 8), form=8)                     # (one looks up at the falls from there)


RED, STRAW, TEAL, BROWN, SLATE, MOSS, PLUM = Q.RED, Q.STRAW, Q.TEAL, Q.BROWN, P.SLATE, P.MOSS, P.PLUM


@functools.lru_cache(None)
def homes():
    """[name, house, x, foot, sign]. No rows: they stand as the streets wind, some back, some right on the cobbles, big by small, and no two are alike. None hides another's door, none stands so that a street
    runs hidden behind it, and between any two one sees grass (`lay.crowded`: "2 houses are stuck together", the user, 2027-01-01)."""
    return [
        # round the place before the hall and the market, which goes down to the river
        ('hall', Q.hall(), 4928, 900, None), ('shop', S.bakery(), 5232, 934, None), ('needle', S.tailor(), 5382, 980, None), ('inn', Q.inn(), 4498, 955, 'mug'),
        ('mill', Q.mill(), 5467, 774, None),
        # whoever comes in through the gate passes between these two
        ('smithy', S.smithy(), 4752, 1542, None), ('potions', S.apothecary(), 5152, 1524, None),
        ('flower', S.florist(), 5368, 1506, None),
        # the high street, down to the western gate
        ('narrow1', Q.narrow(1, TEAL, 74, 'cream', 2, 'cobble'), 4276, 960, None), ('paw', S.pet_shop(), 3950, 950, None), ('wing1', Q.wing(1, RED, 158, 'cobble'), 3964, 1178, None), ('hut4', Q.hut(4, SLATE, 66, 'planks'), 3908, 1350, None),
        ('cott1', Q.wing(12, PLUM, 164, 'cobble', 'rose'), 4244, 1290, None), ('long1', Q.long(1, MOSS, 206, 'stone', 34, 2), 4200, 1440, None),
        # south of the green, and along the rocks
        ('wing3', Q.wing(3, STRAW, 130, 'cobble', 'sage', -1), 4530, 1507, None),
        ('hut3', Q.hut(3, MOSS, 62, 'grey'), 4128, 1628, None), ('cot5', Q.cot(5, STRAW, 118, 'rose', fire=-1), 4256, 1661, None), ('wing4', Q.wing(4, PLUM, 180, 'brick', 'cream', 1, False, SLATE), 4444, 1722, None),
        ('cot3', Q.cot(3, RED, 108, 'cobble', False), 4640, 1746, None),
        ('cot10', Q.cot(10, RED, 96, 'cream'), 5264, 1728, None), ('cot7', Q.cot(7, MOSS, 112, 'ochre'), 5408, 1732, None),
        # the upper town, under the cliff
        ('timber1', Q.wing(13, PLUM, 150, 'planks', 'cream', 1, True), 4366, 640, None), ('long3', Q.long(3, SLATE, 200, 'cobble', 34, 2, True), 4580, 590, None), ('school', Q.wing(9, STRAW, 186, 'brick', 'cream', -1, True), 4822, 570, 'book'),
        ('wing5', Q.wing(5, MOSS, 150, 'stone', 'rose'), 5112, 585, None), ('timber2', Q.long(5, BROWN, 180, 'planks', 34, 2, True), 5312, 540, None),
        # over the river
        ('letter', Q.narrow(3, RED, 74, 'rose', 3), 5686, 976, 'letter'), ('wing7', Q.wing(7, TEAL, 146, 'cobble', 'cream'), 5894, 992, None), ('narrow12', Q.narrow(12, PLUM, 74, 'ochre', 2, 'cobble'), 5984, 1276, None),
        ('cot12', Q.cot(12, BROWN, 114, 'sage', fire=-1), 5764, 1364, None), ('hut7', Q.hut(7, RED, 66), 5718, 1494, None), ('cott3', Q.wing(14, SLATE, 144, 'cobble', 'cream', -1), 5936, 1592, None),
        # on the cliff: the shepherd's barn and his hut, a row of cottages that have the best view of all, and the windmill between them
        ('barn2', Q.barn(2, STRAW, 130, 'grey'), 3846, 198, None), ('hut1', Q.hut(1), 4012, 172, None), ('cott2', Q.wing(11, RED, 160, 'stone', 'cream', -1), 4838, 170, None), ('cot8', Q.cot(8, TEAL, 108, 'cobble', False), 5126, 178, None),
        ('windmill', Q.windmill(), 5276, 238, None), ('wing6', Q.wing(6, SLATE, 160, 'brick', 'cream', -1), 5447, 171, None), ('round2', Q.round_house(2, TEAL, 43, 100), 5966, 206, None),
        # and the chapel on its hill
        ('church', Q.church(2), 4030, 660, None)]


# whoever sells something has a house that no neighbour has (maps/shops.py), and beside its door stand his wares: [what, how far from the house's middle, how far before its foot]
WARES = {'smithy': ((C.arms, -131, 2), (C.suit, 130, 2)), 'needle': ((C.dummy, -70, 2), (functools.partial(C.dummy, S.ROSY, 0), 66, 2)), 'potions': ((C.cauldron, 2, 8), (C.vials, -116, -4)),
         'shop': ((C.breads, -68, 54),), 'flower': ((C.flower_steps, 84, 6),), 'paw': ((C.kennel, 98, 0),)}


def front(name, dx=0, dy=17):
    """The place before somebody's door."""
    h, x, base = next((h, x, base) for n, h, x, base, _ in homes() if n == name)
    return int(x + (h['doors'] or [0])[0] + dx), base + dy


# ---- the edge of the town. No wall runs round it: it lies in a hollow in the corner of the map, and the land shuts it in. At its back the cliff with the falls; in the west Mae's hill and a knoll at its foot; in
# the south shoulders of rock, and the road goes down between them through the great gate, the one thing here that is built; the river; in the east the mill brook, too wide to cross
KNOLL = [(3600, 990), (3800, 1050), (3840, 1150), (3830, 1270), (3750, 1324), (3650, 1312), (3586, 1240), (3566, 1120)]
SHOULDERS = [([(4030, 1550), (3954, 1590), (3920, 1640), (3942, 1680), (4020, 1704), (4140, 1716), (4212, 1754), (4300, 1786), (4390, 1794), (4470, 1808), (4640, 1808), (4710, 1776), (4830, 1762), (4838, 1712), (4818, 1676), (4824, 1638)], 50),
             ([(5082, 1640), (5064, 1690), (5077, 1764), (5180, 1796), (5270, 1816), (5370, 1814), (5456, 1778), (5506, 1722), (5516, 1638)], 50),
             ([(5704, 1610), (5712, 1654), (5770, 1696), (5880, 1696), (5976, 1656), (6032, 1596), (6040, 1530)], 44)]
BROOK = [(6106, 470), (6122, 560), (6100, 690), (6122, 830), (6100, 970), (6116, 1120), (6140, 1280), (6128, 1450), (6150, 1590), (6130, 1720), (6170, 1850), (6270, 1970)]
TOWN = [(3750, 390), (3756, 800), (3760, 1100), (3860, 1140), (3866, 1340), (3830, 1410), (3836, 1510), (3910, 1560), (3930, 1680), (4180, 1738), (4430, 1808), (4670, 1810), (4850, 1804), (4950, 1830), (5050, 1800), (5350, 1800),
        (5510, 1730), (5600, 1750), (5730, 1710), (5910, 1710), (6020, 1610), (6080, 1500), (6100, 1280), (6054, 1120), (6034, 970), (6066, 830), (6040, 690), (6070, 560), (6060, 390)]
HIGH = [(4712, 4), (5652, 4), (5650, 300), (5628, 326), (5510, 326), (5430, 378), (5190, 378), (5104, 318), (4712, 318)]                      # the upper quarter, on the cliff
# two places in one: before the hall Aldric stands by himself, and by the river is the market, with its stalls round the fountain ("too crowded, need to rearrange the props and extend the section")
MARKET = [(4672, 1014), (4712, 954), (4800, 928), (4920, 921), (5040, 923), (5120, 944), (5200, 972), (5330, 992), (5440, 996), (5524, 1002), (5530, 1090), (5548, 1170), (5582, 1250), (5590, 1326), (5556, 1386), (5460, 1402), (5414, 1350),
          (5330, 1342), (5240, 1312), (5180, 1240), (5104, 1210), (5046, 1250), (4966, 1272), (4890, 1246), (4816, 1190), (4716, 1140), (4672, 1080)]
CHAPEL_HILL = [(3780, 280), (3802, 680), (3870, 748), (4140, 748), (4212, 680), (4250, 560), (4246, 280)]


def town_hills(L):
    L.hill(CHAPEL_HILL, 54)
    L.hill(KNOLL, 56)
    for points, face in SHOULDERS:
        L.hill(points, face)


def gates(L):
    """The great gate stands between the shoulders of rock. In the west there is none: two piers with a lantern, and somebody who looks who comes."""
    gx, gy = GATE
    towers = [(s * 80, r, None, lo, hi) for s in (-1, 1) for r, lo, hi in ((33, 0, 138), (26, 138, 160), (17, 160, 182), (8, 182, 200))]
    L.put(P.great_gate(False), gx, gy + 2, None, lit=P.PANES, form=(15, (*towers, (0, 54, 46, 74, 138))))          # two round towers, and the room over the arch between them
    L.blocks += [[gx - 113, gy - 30, 66, 32], [gx + 47, gy - 30, 66, 32]]
    L.door(P.great_gate(), gx, gy + 2, ['night'], [gx - 50, gy - 28, 100, 16], P.PANES)
    L.free[gy - 40:gy + 96, gx - 170:gx + 170] = True                              # no tree before it
    for x in (gx - 78, gx + 78):
        L.move('flag', x, gy - 15, foot=gy + 4)
    for x, y in ((3824, 1404), (3834, 1530)):
        L.put(goods.pillar(P.lantern()), x, y, (27, 12), lit=P.LAMP_GLASS, form=12)
        L.lamp(x, y - 2, 92, up=52)


# ---- its streets: (the points they wind through, how wide). All of them are paved, down to the way up to each door, and all with the same stone ("Need more stone paths within the town"; "use only 1 type of
# stone path for the whole town", the user, 2027-01-01)
RING = STREET - 26
PAVED = [([(4720, 1062), (4550, 1042), (4390, 1008), (4250, 1042), (4136, 1134), (4066, 1260), (3990, 1386), (3880, 1456), (3790, 1466)], STREET),
         ([(5500, 1044), (5592, 1044)], STREET - 6), ([(4966, 1230), (5012, 1330), (4992, 1440), (4948, 1550), (4944, 1680), (4950, 1750), (4950, 1840)], STREET),
         ([(5592, 1044), (5730, 1068), (5826, 1160), (5874, 1284), (5904, 1380), (5862, 1456)], STREET - 6),
         ([(4700, 1000), (4710, 880), (4700, 790), (4676, 712), (4722, 646), (4850, 612), (5034, 662), (5122, 792), (5122, 930)], RING),                                               # round behind the hall
         ([(3960, 1412), (4046, 1478), (4130, 1497), (4240, 1501), (4340, 1511), (4510, 1562), (4710, 1592), (4910, 1586), (5110, 1596), (5220, 1570), (5300, 1560), (5440, 1570), (5592, 1564)], RING), ([(5592, 1564), (5740, 1546), (5850, 1466)], RING)]     # and from the western gate to the lower bridge
LANES = [[(4400, 1010), (4442, 1140), (4390, 1280), (4352, 1500)], [(5290, 1310), (5274, 1420), (5284, 1550)], [(4672, 728), (4520, 716), (4370, 736), (4230, 796), (4104, 866), (4054, 850), (4024, 814)], [(4104, 866), (4182, 948), (4232, 1040)],
         [(5122, 800), (5250, 722), (5332, 648), (5384, 604), (5436, 566), (5490, 526), (5532, 482), (5554, 430)], [(4992, 418), (4986, 500), (4998, 570), (5016, 650)],                           # (to both stairs up the cliff)
         [(5486, 1004), (5473, 920), (5449, 862), (5433, 814)], [(5740, 1064), (5769, 1000), (5772, 900), (5834, 806), (5900, 732)], [(5834, 806), (5990, 860), (6014, 1000), (5938, 1104), (5828, 1170)], [(4024, 810), (4024, 700)],
         [(4690, 288), (4760, 226), (4838, 214), (4990, 236), (5126, 222), (5200, 260), (5278, 283), (5360, 257), (5456, 217), (5560, 198), (5640, 134)], [(4992, 340), (4990, 236)], [(5556, 346), (5564, 270), (5558, 198)],
         [(5808, 132), (5838, 158), (5862, 220), (5916, 250), (5966, 253), (6052, 246)]]         # up there, and over the bridge to the last house, from where one sees the town


# to the houses whose doors look away from the street: behind them, along the rocks
YARDS = [[(4050, 1480), (4050, 1548), (4062, 1632), (4130, 1665), (4236, 1700), (4304, 1720), (4352, 1754), (4480, 1768), (4604, 1777)], [(5176, 1584), (5168, 1650), (5170, 1716), (5216, 1762), (5300, 1770), (5372, 1766)],
         [(5756, 1540), (5776, 1606), (5846, 1638), (5932, 1624)], [(3930, 982), (4010, 988), (4100, 968), (4180, 950)],
         [(4022, 700), (3940, 698), (3890, 660), (3885, 570), (3886, 498)], [(4024, 700), (4117, 704), (4166, 672), (4179, 590), (4179, 500), (4168, 430)]]                 # and round the chapel, to the graves and a chest, and to the stair up to the sheep


def streets(L):
    """The market place and the streets that wind out of it."""
    L.pave_in(MARKET)
    for points, wide in PAVED:
        L.pave_way(points, wide)
    here = np.s_[1300:1960, 3650:6144]                                             # it ends at the piers in the west, and under the great gate
    Y, X = np.mgrid[here]
    rag = L.wobble[here] * 9 + L.ripple[here] * 3
    L.cobble[here] &= (X > 3834 + rag) & (Y < GATE[1] + 5 + rag * 0.3)
    for points in LANES:
        L.pave_way(points, LANE - 8, rough=5)
    for points in YARDS:
        L.pave_way(points, DOOR + 6, rough=3)
    L.pave_way(WALK, LANE - 6, rough=5)
    L.spread(5900, 728, 84, 26, 'cobble')
    L.spread(6060, 236, 40, 24, 'cobble')
    L.spread(4024, 704, 88, 20, 'cobble')
    L.stair(4024, 740, 806, 72)
    L.pool(4540, 1340, 56, 28)                                                     # the pond on the green
    L.spread(4544, 1338, 88, 46)
    x0, y0, x1, y1 = BOX                                                           # no street ends at a rock and goes on behind it, as the lower one did on both sides of the gate
    rock = ndimage.binary_dilation((L.face & ~L.stairs)[y0:y1, x0:x1], iterations=14)
    bad = [(int(x), int(y)) for points in [q for q, _ in PAVED] + LANES + YARDS for x, y in L._curve(points) if rock[int(y) - y0, int(x) - x0]]
    if bad:
        raise SystemExit(f'a street runs into rock: {bad[:8]}')
    L.streets = L.cobble.copy()                                                    # (`Land.crowded`: no house stands on one)


# the walk over the green, and what one finds along it ("I want some flowers here, along with a few carts (different variants of market) selling other stuff", the user, 2027-01-01): carts on its upper side, each another shape
# and with other wares, far enough apart for a dozen people, and beds below it. Two more stand on the market among the stalls, and one over the river, where the letters are
WALK = [(4436, 1164), (4496, 1196), (4584, 1216), (4676, 1210), (4762, 1198), (4836, 1206)]
CARTS = {'flowers': (C.flower_cart, 4580, 1182), 'gems': (C.gem_wagon, 4732, 1178), 'toys': (C.toy_cart, 4864, 1202), 'cabbages': (C.cabbage_cart, 5222, 1248), 'pans': (C.pan_cart, 5458, 1378), 'books': (C.book_cart, 5882, 1102)}
BEDS = [(4494, 1142, 36, 16, ((C.daisies, S.ROSY), (C.bells, S.SKY), (C.daisies, S.CREAM)), 4),
        (4524, 1258, 50, 18, ((C.tulips, S.RUBY), (C.tulips, S.AMBER), (C.daisies, S.CREAM)), 1), (4646, 1263, 56, 21, ((C.roses, S.ROSY), (C.daisies, S.CREAM), (C.bells, S.SKY)), 2),
        (4762, 1248, 42, 16, ((C.daisies, S.AMBER), (C.tulips, S.ROSY)), 3),
        (5484, 1445, 50, 17, ((C.tulips, S.ROSY), (C.daisies, S.CREAM), (C.tulips, S.RUBY)), 5, (C.sunflowers, S.AMBER)), (5512, 1496, 28, 16, ((C.bells, S.SKY), (C.roses, S.RUBY)), 6)]      # (the last two: Dora's own garden, beside her shop)

TURNED = ('pans', 'books')                                                       # their shafts point the other way: nobody parks like his neighbour


def by_cart(name, side=-1):
    """Where whoever sells from it stands: beside it, never behind."""
    cart, x, y = CARTS[name]
    return x + side * (cart().width // 2 + 11), y + 7


def carts_and_beds(L):
    for name, (cart, x, y) in CARTS.items():
        im, k = cart(), -1 if name in TURNED else 1
        L.put(im if k > 0 else T.turned(im), x, y, (int(im.width * 0.74), 20, -k * int(im.width * 0.1)), lit=P.PANES, form=20)          # (its foot is under its body, not under its shafts)
        if name == 'gems':
            for dx, up in ((-9, 81), (-17, 38), (3, 38), (-12, 23)):                         # now and then the light catches one of his stones
                L.move('glint', x + dx, y - up, foot=y + 2, when=['day', 'afternoon'])
            for dx in (-48, 29):
                L.lamp(x + dx, y + 2, 84, up=42, strong=0.8)
        if name == 'toys':
            for dx in (-45, 24):
                L.move('pinwheel', x + dx, y - 47, foot=y + 2)
        if name == 'books':
            L.lamp(x, y + 2, 84, up=40, strong=0.8)
    for q in BEDS:
        bed(L, *q)


def village(L, rng):
    from PIL import ImageDraw
    inside = Image.new('1', (L.w, L.h))
    for points in (TOWN, HIGH):
        ImageDraw.Draw(inside).polygon(L._curve(points + points[:1]), fill=1)
    inside = L.town = np.array(inside)
    L.free |= inside
    streets(L)
    gates(L)

    for name, h, x, base, sign in homes():
        im = h['im']
        L.put(im, x, base, (im.width - 12, h['deep']), lit=h.get('lit', P.PANES), what='house').update(roof=True, box=(50, 0), wet='wheel' in h)
        for dx, up in h['fires']:
            L.move('smoke', x + dx, base - up, foot=base + 1)
        for dx in h['doors']:                                                      # a path from each door to the nearest street
            d = int(x + dx)
            L.lamp(d, base - 2, 80, '#ffcc8c', strong=0.6)
            y0, x0 = base + 2, d - 110
            ys, xs = np.nonzero((L.road | L.cobble)[y0:y0 + 130, x0:x0 + 220])
            if len(ys):
                i = np.argmin(np.hypot(xs - 110, (ys + 4) * 0.8))
                L.pave_way([(d, base + 2), (d + (xs[i] - 110) * 0.4, base + 6 + ys[i] * 0.5), (x0 + int(xs[i]), y0 + int(ys[i]) + 6)], DOOR, rough=2)
        if sign:
            L.put(life.sign(sign), x + im.width * 0.5 + 1, base + 1, None, high=54)            # over people's heads
        if 'wheel' in h:
            L.move('wheel', x + h['wheel'], base, foot=base + life.WHEEL_OFF)
            L.shown.append((x + h['wheel'], base + life.WHEEL_OFF, 84, 60))         # (no reeds before it)
        if 'hub' in h:
            L.move('sails', x, base - h['hub'], foot=base + 2)
    L.fillet(BOX)
    L.homes = [(x + int(d), base) for _, h, x, base, _ in homes() for d in h['doors']]
    L.road[(L.water | L.face)] = False
    L.put(Q.keepers_tower()['im'], 5900, 688, (100, 46), lit=lambda a: P.LAMP_ROOM(a) | P.PANES(a), what='house').update(roof=True, box=(40, 0))
    L.lamp(5900, 684, 140, '#ffdc9a', 196)
    L.pave_way([(5900, 690), (5900, 714)], DOOR + 8, rough=2)
    bridge(L, 5592, 1040, 106, STREET - 6)
    bridge(L, 5594, 1560, 106, LANE)

    put, room = L.put, Room(L, BOX)

    def stand(im, x, y, block, **k):                                               # beside the street, not on it
        p = room.near(x, y, *block, high=trim(im).height, broad=trim(im).width)
        return put(im, *p, block, **k) if p else None
    # before the hall: Aldric, twice as tall as a door, where the street from the gate looks straight up at him. He has the place to himself
    ax, ay = 4974, 1108
    put(goods.monument(), ax, ay, (116, 54), lit=lambda a: (a[..., 0] > 236) & (a[..., 1] > 160) & (a[..., 2] < 200) & (a[..., 0].astype(int) - a[..., 2] > 55),
        form=(29, ((0, 59, None, 0, 6), (0, 46, None, 6, 12), (0, 34, None, 12, 46), 46)))          # two steps, a drum, and he himself as he stands there
    L.lamp(ax - 33, ay - 8, 128, up=142)                                           # what he holds up lights the place, and himself
    L.lamp(ax - 26, ay - 125, 104, strong=0.72)
    L.move('dove', ax - 3, ay - 169, foot=ay + 2, when=['day', 'afternoon'], dry=True)                                 # there is always one on his head
    for i, x in enumerate((4886, 4982)):                                           # flowers on both sides of the hall's door
        put(planter(i), x, 912, (30, 13), form=10)
    put(goods.board(), 5066, 936, (40, 6), form='flat')
    # the market by the river: the fountain in the middle, and the stalls round it, at its edge, with room between any two for a dozen people
    L.move('fountain', 5388, 1188, block=(75, 35))
    L.move('sparks', 4752 + 83, 1542 - 23, foot=1543, when=['day', 'afternoon'])                             # Hob at his anvil
    blue, green = ['#2c3c66', '#46609a', '#6c8cc0', '#9cbade', '#dcecf6'], ['#2e4a34', '#4a6e42', '#74985a', '#a4c07c', '#dce6b0']
    red = ['#7a2430', '#a8383c', '#cc5a4c', '#e88a6a', '#f8c8a0']
    put(goods.stall(red, 750), 5252, 1132, (60, 24), form=24)                      # no two of them alike: fruit under a red cloth, fish by the river, cheese under straw, tea under shingles
    for im, x, y, r in ((T.kiosk(1), 5492, 1150, 74), (T.kiosk(4), 5546, 1276, 84), (T.kiosk(0), 5330, 1326, 92)):
        put(im, x, y, (66, 24), form=24)
        L.lamp(x, y + 2, r, up=36, strong=0.8)
    for im, x, y, b in ((T.kiosk(2), 5738, 1228, 'round'), (T.kiosk(3), 4160, 1106, 18)):                 # and two more by the streets: juice, pots
        stand(im, x, y, (44, 20) if b == 'round' else (62, 18), form=b)
    carts_and_beds(L)
    lines = []
    beside_ = {name: (x, base, h['im'].width) for name, h, x, base, _ in homes()}
    # what stands at a house says who lives there: barrels at the inn, flour at the mill, cases where the coach stops, logs at the carpenter's
    for im, name, side in ((T.cask(3), 'inn', 1), (T.handcart(2), 'mill', -1), (T.boxes(9), 'letter', 1), (T.boxes(2), 'long1', 1), (T.boxes(7), 'cot8', 1), (T.barrow(3), 'cott2', 1), (T.boxes(1), 'long3', -1),
                           (T.barrow(6), 'wing1', -1), (T.cask(4), 'wing3', 1), (T.boxes(4), 'cot10', -1), (T.cask(5), 'timber2', -1), (T.boxes(12), 'wing7', -1), (T.cask(1), 'cott1', -1),
                           (T.basket(1), 'hut3', 1), (T.handcart(1), 'cot5', -1), (T.boxes(6), 'wing4', 1), (T.boxes(11), 'cot12', -1), (T.cask(2), 'wing5', 1)):
        x, base, w = beside_[name]
        stand(im, x + side * (w // 2 + 12), base - 2, (int(trim(im).width * 0.8), 9), form=10)
    for name, wares in WARES.items():
        x, base, _ = beside_[name]
        for ware, dx, dy in wares:
            im = ware()
            put(im, x + dx, base + dy, (int(im.width * 0.8), 9), form='round' if im.width < 34 else 10)
    for im, x, y in ((T.boxes(8), 5302, 1128), (T.basket(6), 5502, 1274), (T.table(1), 5266, 1330)):          # and on the market, each beside its stall
        put(im, x, y, (int(trim(im).width * 0.8), 9), form=10)
    for i, (x, y) in enumerate(((4180, 900), (4290, 1116), (5900, 880), (4070, 196))):
        stand(T.well((0, 1, 2, 1)[i]), x, y, (44, 20))
    # (kind, where whoever sits there looks: at the fountain from three sides, over the river, at the pond, at the street, over the town from the cliff)
    for x, y, i, face in ((4844, 1264, 1, 'right'), (5300, 1198, 7, 'right'), (5464, 1198, 5, 'left'), (5394, 1242, 0, 'up'), (4634, 1374, 3, 'left'),
                          (4090, 700, 2, 'down'), (5840, 730, 5, 'right'), (4010, 1090, 0, 'up'), (5190, 710, 6, 'down'), (5552, 930, 0, 'right'), (4900, 296, 1, 'right'), (5080, 296, 5, 'down'), (5600, 268, 3, 'right')):
        im, side = T.bench(i, face), face in ('left', 'right')
        stand(im, x, y, (im.width - 4, T.LONG if side else 8), form=T.LONG if side else 8)
    stand(T.table(2), 4606, 1004, (22, 10), form=8)                                 # before the inn, on the green at its wall
    lamps = [(4700, 962), (4636, 1100), (4588, 1262), (4878, 1250), (5046, 1242), (5104, 938), (5196, 984), (5200, 1136), (5222, 1330), (5392, 1332), (5582, 1340), (5524, 1012), (4460, 1040), (4300, 990), (4186, 1100), (4120, 1190), (4080, 1310), (3940, 1390), (3890, 1430),
             (5430, 940), (5666, 1020), (5780, 1090), (5860, 1230), (5880, 1390), (5044, 1400), (4930, 1500), (4870, 1620), (4990, 1700), (4842, 1846), (5058, 1846), (4250, 1520), (4420, 1560), (4600, 1610), (5190, 1590), (5390, 1570), (5520, 1590), (5710, 1560),
             (4310, 790), (4130, 830), (4510, 720), (4620, 670), (4800, 590), (4946, 600), (5080, 690), (5220, 710), (5340, 650), (5500, 590), (5740, 940), (5810, 790), (5980, 930), (4420, 1200), (4360, 1380), (3980, 700), (4068, 700), (4640, 1560), (5300, 1470),
             (4740, 250), (4900, 246), (4946, 316), (5040, 316), (5190, 276), (5370, 262), (5510, 226), (5606, 180), (5600, 330)]
    burns = []
    for x, y in lamps:
        p = room.near(x, y, 8, 6, high=62, along=True)
        if p and all(math.dist(p, q) > 84 for q in burns):                         # (one is enough at each place)
            street_lamp(L, *p)
            burns.append(p)

    # between the houses: beds, washing, bees, hens, sheep, a green with a pond and a great tree; and up on the cliff the corn that the windmill grinds
    crop = [F.tuft(20, F.LEAF, 7, 12), trim(P.HOME(224, 225, 240, 239)), F.tuft(21, F.GOLD, 9, 15), F.shrub(24, F.LEAF)]
    for x, y, w, h, k in ((5196, 776, 96, 48, 2), (3880, 1060, 96, 32, 3), (5650, 700, 80, 48, 3), (4090, 1530, 64, 32, 1), (5110, 1690, 64, 48, 0),
                          (4760, 250, 112, 32, 1), (5192, 300, 96, 48, 2), (5338, 292, 96, 48, 2)):
        p = room.near(x + w // 2, y + h + 16, w + 16, h + 16)
        if not p:
            continue
        x, y = p[0] - w // 2, p[1] - h - 16
        L.field(x, y, w, h)
        for j in range(y + 14, y + h + 1, 16):
            for i in range(x + 10, x + w - 4, 17):
                put(crop[k], i + int(rng.integers(-1, 2)), j, (14, 9) if k == 3 else None)                     # (beans grow as high as Lio: they are bushes)
        rail(L, x - 8, x + w + 8, y + h + 16)
    pen(L, 4776, 1318, 4872, 1382, 4824, 56)                                        # sheep, in the middle of the town
    put(goods.hay(1), 4796, 1348, (37, 12), form=12)
    for x, y, i in ((4720, 1740, 2), (4756, 1746, 1), (3770, 226, 1), (3934, 214, 2)):
        stand(goods.hay(i), x, y, (37, 12), form=12)
    for i, x, y, k in ((1, 4716, 1730, 1), (4, 4040, 268, -1), (6, 5250, 322, 1)):       # hay at the gate, milk from the barn, pumpkins from the gardens up there; not all of them with their shafts to one side
        stand(T.cart(i) if k > 0 else T.turned(T.cart(i)), x, y, (60, 18, -14 * k), form=18)
    for x, y in ((4300, 696), (4320, 706), (5550, 650), (6010, 1120)):
        stand(goods.hive(), x, y, (28, 8))
    stand(P.muted(P.APPLE), 4434, 1396, (18, 11))
    patch(L, 4480, 1398, 8, 2, BLOOM, 18, 12)
    for i, (x, y) in enumerate(((3832, 552), (3855, 540), (3848, 590), (3824, 604), (3830, 640), (3855, 634), (3852, 498), (4212, 566), (4222, 606), (4204, 640))):
        put(goods.GRAVES[i % 4], x, y, (12, 5), form=5)
        put(BLOOM[(i * 2) % 6], x + 1, y + 9, None)
    for i, (x, y) in enumerate(((3826, 1110), (3964, 1652), (5112, 1342), (5984, 1352), (4700, 1404))):
        lines.append(('washing' if i % 2 else 'washing-2', x, y, 92, 46))
    for q in lines:
        hang(L, inside, *q)
    L.move('kite', 5602, 122)                                                       # somebody has pegged his kite down and gone home to eat
    against(L)
    for q in folk():                                                                # nobody's back garden grows before those who live there
        L.shown += [(x, y + 2, 20, 34) for x, y, *_ in ([q['pos']] if 'pos' in q else q['stops'])]
    dress(L, rng, inside)
    L.town = inside | (np.hypot((L.X - 3886) / 300, (L.Y - 176) / 190) < 1 + L.wobble * 0.1)        # where the sheep graze the grass is short


def against(L):
    """What stands at the houses' own walls: a bench under a window, barrels between two, a bush at the corner. (Out on the grass each of them was one more thing to run into.) The houses
    with a sign, the shops, the hall, the chapel, the mill and the barn have things of their own."""
    ways = L.road | L.cobble | L.water | L.solid | L.face
    for i, (name, h, x, base, sign) in enumerate(homes()):
        if sign or name in WARES or name in ('hall', 'church', 'mill', 'barn2'):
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
            any(at(T.bench((0, 4, 5, 3, 1, 2, 7)[i % 7]), u, (36, 8), 8) for u in sorted(h['sills'], key=far))
        if i % 4 in (1, 3):
            free = [u for u in range(-half + 14, half - 13) if all(abs(u - v) > 19 for v in h['sills'])]
            n = 0
            for u in sorted(free, key=far):
                n += at(T.cask((1, 0, 4, 1, 0)[(i + n) % 5]), u, (14, 9), 'round')
                if n > i % 2:
                    break
        if i % 4 in (0, 2):
            any(at(BUSH[i // 4 % 3], u, (24, 11), 'round') for u in sorted((-half - 6, half + 6), key=far))


def dress(L, rng, inside):
    """Trees, bushes and flowers wherever the town leaves room: never over a door, a street or anything that was put there by hand."""
    full = L.water | L.solid | L.face | ~inside
    town = np.s_[BOX[1]:BOX[3], BOX[0]:BOX[2]]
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
    full[1110:1400, 4440:4850] = True                                              # the green stays open for the children
    full[1310:1400, 4764:4886] = True                                              # the pen is for the sheep
    full[630:930, 3720:3850] = True                                                # and so does the way between the chapel's hill and Mae's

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
        ('rooster', 3960, 1040, 34), ('hen', 3930, 1030, 30), ('hen', 3980, 1050, 34), ('hen', 3900, 1040, 26), ('chick', 3940, 1042, 20), ('chick', 3950, 1050, 20), ('chick', 3966, 1036, 20), ('chick', 3990, 1040, 20),
        ('hen', 5336, 1700, 24), ('hen', 4170, 1640, 26), ('rooster', 5690, 774, 22), ('hen', 4690, 1530, 20), ('hen', 4900, 200, 26), ('rooster', 5160, 212, 24),
        ('sheep', 4802, 1372, 16), ('sheep', 4830, 1360, 16), ('sheep', 4848, 1374, 12), ('sheep', 3724, 150, 46), ('sheep', 3790, 268, 44), ('sheep', 3940, 120, 50), ('sheep', 4060, 286, 40), ('sheep', 3880, 300, 46), ('sheep', 4110, 130, 50), ('sheep', 3680, 220, 36), ('sheep', 3250, 1320, 50), ('sheep', 3180, 1340, 50), ('sheep', 3290, 1360, 40),
        ('cat-red', 4740, 900, 0), ('cat-dark', 5438, 1190, 0), ('cat-white', 4080, 696, 0), ('cat-dark', 5430, 974, 0), ('cat-red', 5506, 1716, 0), ('cat-white', 4936, 172, 0), ('cat-white', 4370, 964, 0), ('cat-red', 5940, 1216, 0))]
    for x, y, n in ((4890, 1146, 7), (5050, 1020, 5), (5440, 1254, 5), (4646, 1216, 5), (5770, 1110, 5), (4970, 1490, 5), (5300, 1040, 4), (4010, 630, 4)):
        got += [dict(kind='dove', at=[x + int(26 * math.sin(i * 2.4)), y + int(15 * math.cos(i * 2.4))], r=12) for i in range(n)]
    got += [dict(kind='duck', at=[x, y], r=r, swims=True) for x, y, r in ((4530, 1344, 30), (4570, 1350, 26), (5596, 1160, 20), (5654, 1300, 22), (5600, 1460, 20), (5594, 1660, 20), (5600, 2600, 60), (5880, 2690, 60), (5960, 2420, 50))]
    got += [dict(kind='butterfly-' + c, at=[x, y], r=40) for c, x, y in (('blue', 4510, 1250), ('gold', 4650, 1254), ('blue', 4770, 1240), ('gold', 4480, 1136), ('gold', 5480, 1436), ('gold', 5270, 1290), ('blue', 4996, 1050), ('gold', 4810, 720), ('blue', 3920, 610), ('gold', 3350, 1040), ('blue', 3080, 330), ('gold', 3330, 420), ('blue', 4800, 290), ('gold', 5420, 290), ('blue', 4390, 2120), ('gold', 4700, 2160), ('gold', 5100, 2060), ('blue', 3780, 2480), ('gold', 4060, 2540), ('blue', 5960, 1880))]
    camps_ = {g[0]: g for g in GROUNDS}                                          # crows circle over a camp: one sees them from afar
    for n, many in (('The South Wood', 3), ('The Burnt Farm', 3), ('The Hollow Way', 2), ('The Fallen Chapel', 2), ('The High Stones', 2), ('The Last Clearing', 2)):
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
        still('mae', 3436, 1068, 'down', ['Eat something before you go, dear.', 'Your boots are muddy. Good. That means you were out there.']),
        still('biscuit', 3468, 1076, 'down', ['Woof!']),
        still('sal', 5046, 1892, 'left', ['They won\'t let me in. They do buy my bread, though.', 'Soup bread! Still warm! Mostly dry!']),
        still('marlo', *by_cart('gems'), 'down', ['A little something for the road?', 'Best customers in the valley. Well. Customer.']),
        p('hollis', [[*front('hall'), 9000, 'down'], [4890, 1112, 6000, 'right'], [5060, 958, 7000, 'up']], ['It is only weather. Weather, I say!', 'No outsiders after dark. That is the rule.'], light, 22),
        p('tom', [[*front('shop'), 12000, 'down'], [*front('shop', -60, 24), 12000, 'down']], ['Keeper Buns! Small, a bit burnt, very brave!', 'You swept my floor well. You fight better.'], light),
        still('tom', *front('shop'), 'down', ['The dough rises at night. So do I.'], when=[EVE]),
        still('hob', *front('smithy', 100, 10), 'right', ['Good steel. Bring more.', 'Mind the sparks.'], when=light),
        p('june', [[*front('paw', 8, 24), 8000, 'up'], [3960, 1024, 9000, 'down'], [4180, 916, 6000, 'down']], ['That hen is called Dumpling. That one is Soup.', 'Shh. You\'ll scare the chicks.'], light, 36),
        p('henderson', [[*front('cott1'), 9000, 'down'], [*front('wing1', 30), 12000, 'down'], [3900, 262, 14000, 'up']], ['Corn is high this year. The hedgehogs know it too.', 'My father told me a story once. Wrong colours in it.'], light, 20),
        # the town guard: by the great gate never behind it, where nobody sees them ("The NPC here is blocked by the view"); and at every way in, at the hall, on the cliff, over the river, and one who goes round
        p('rusk', [[4908, 1560, 14000, 'down'], [4990, 1420, 5000, 'up'], [4992, 1562, 8000, 'down']], ['Stand up straight, Keeper.', 'Gate shuts at dark. No arguments.'], light, 26),
        still('rusk', 4908, 1566, 'down', ['Gate is shut. Go round by the western one. It is watched.'], when=[EVE]),
        still('garrick', 4884, 1850, 'down', ['Twenty years at this gate. It has never once opened itself.', 'Out there is yours, Keeper. In here is ours.']),
        still('hild', 5016, 1850, 'down', ['If you see my other glove out there: it is the left one.', 'Shut at dusk, open at dawn. I do like a plan.']),
        still('edda', 5012, 934, 'down', ['The hall is open. The Mayor is not in the mood.', 'I guard the door. The door guards the biscuits.']),
        p('bram', [[5322, 1092, 6000, 'down'], [5452, 1240, 5000, 'left'], [5026, 1216, 5000, 'down'], [4666, 1076, 7000, 'down'], [4300, 1036, 5000, 'right']], ['Round and round. Somebody has to.', 'Loud boots, quiet streets. That is how I like it.'], light, 30),
        p('bram', [[5026, 1216, 5000, 'down'], [4666, 1076, 4000, 'down'], [4140, 1132, 4000, 'left'], [4000, 1380, 5000, 'down'], [4340, 1506, 4000, 'right'], [4910, 1580, 4000, 'up'], [5300, 1560, 4000, 'up']], ['All lamps lit. I count them twice.', 'Off to bed with you, Keeper. Or is it breakfast?'], [EVE], 30),
        still('sunna', 5034, 306, 'down', ['From up here I see everybody. Wave, next time.', 'Two lights in the west last night. They were not ours.']),
        still('wystan', 5668, 1072, 'left', ['Good bridge, this. Bad river to fall in.', 'The lighthouse burns all night. I check.']),
        # the town
        p('nell', [[4152, 884, 9000, 'right'], [*front('cot5', -60, 22), 8000, 'up'], [4180, 916, 6000, 'up']], ['Sheets by morning, socks by noon.', 'If it rains again I shall scream.'], light, dry=True),
        still('dora', *by_cart('flowers'), 'down', ['Red ones for luck. You look like you need two.', 'Flowers grow where you have been, did you know?'], when=light, dry=True),
        p('dora', [[*front('flower'), 9000, 'down'], [5484, 1528, 9000, 'up']], ['They close at dusk. I don\'t, quite.'], [EVE], 20, True),
        p('bess', [[*front('inn', 34), 9000, 'down'], [4528, 1000, 5000, 'down'], [4478, 1052, 5000, 'down']], ['The Lantern Inn never puts its lantern out.', 'Sit down, Keeper. Soup is on.']),
        p('lina', [[*front('needle'), 9000, 'down'], [5450, 1396, 11000, 'up']], ['That cloak has more holes than cloak.', 'Hold still. No? Later, then.'], light),
        still('greta', 5322, 1174, 'right', ['I saw the last Long Night, child. I was so high.', 'Sit with me. The fountain is good company.'], when=light, dry=True),
        still('abel', 5323, 1203, 'right', ['She tells it differently every time.', 'In my day the doves were fatter.'], when=light, dry=True),
        p('ada', [[*front('church', 0, 24), 9000, 'down'], [3866, 572, 9000, 'right'], [4160, 670, 7000, 'up']], ['I ring for whoever is still on the road.', 'Every name on these stones had a lamp.'], light, 22),
        still('ada', *front('church', 0, 24), 'down', ['The chapel is open. It always is.'], when=[EVE]),
        p('wat', [[*front('cot10'), 7000, 'left'], [*front('wing3'), 10000, 'down'], [5448, 1452, 6000, 'up']], ['Roofs, fences, chairs. I do it all.', 'The old sawmill? Boars have it now.'], light),
        p('corin', [[*front('mill'), 12000, 'right'], [5276, 268, 9000, 'down'], [5440, 1130, 9000, 'down']], ['Hear that wheel? That is supper.', 'River\'s up. Good for flour.'], light, 20),
        still('fenn', 5604, 1350, 'right', ['Shh. There is a big one down there.', 'Caught a boot yesterday. Left foot. You?']),
        p('jory', [[5026, 1208, 5000, 'up'], [4920, 1600, 4000, 'down'], [*front('cott3'), 7000, 'down'], [5654, 1018, 5000, 'down']], ['Coming through! Heavy!', 'Uphill both ways, I tell you.'], light, 34),
        p('odo', [[*by_cart('cabbages'), 50000, 'down'], [4990, 1190, 5000, 'left'], [4650, 1040, 8000, 'left']], ['Cabbages! I have so many cabbages.', 'The fields are not safe. You could help with that.'], light),
        p('perrin', [[*front('letter'), 5000, 'down'], *([*front(n), 2500, 'up'] for n in ('narrow1', 'long3', 'wing5', 'cott2', 'wing6', 'wing7', 'cot7', 'cot5'))], ['Letter for you! No, wait. Not you.', 'Every door in town, twice a day.'], light, 44),
        # whoever sells stands beside what he sells
        still('yarrow', 5152 - 26, 1524 + 16, 'right', ['It is meant to bubble. It is not meant to hum.', 'Red for wounds. Green for everything else.'], when=light),
        still('yarrow', *front('potions'), 'down', ['Can\'t sleep? I have something for that.'], when=[EVE]),
        still('hanne', 5258, 1150, 'down', ['Apples! Old trees, new apples!', 'You squeeze it, you keep it, Keeper.'], when=light),
        still('tobin', *by_cart('pans', 1), 'down', ['Mended it twice. It will outlive us both.', 'Every dent is a story, friend.'], when=light),
        still('linnet', *by_cart('toys'), 'down', ['Wind him up and he walks. Mostly in circles.', 'The little horse has no price. He is still thinking about it.'], when=light, dry=True),
        still('tilda', *by_cart('books', 1), 'down', ['This one ends well. I looked.', 'The ones about the Long Night? I keep those at the bottom.']),
        # two and two they stand and talk
        still('ansel', 3890, 1436, 'down', ['West gate. All quiet. I hate quiet.', 'Farms are that way. Mind the hedgehogs. And over the bridge, mind everything.']),
        still('britt', 2868, 1752, 'left', ['This is the last bridge where anybody stands. Over there it is theirs.', 'The further you go, the worse they get. Come back before dark. Or after. Just come back.']),
        # the children play on the green
        p('tansy', [[4450, 1330, 900, 'right'], [4604, 1296, 700, 'left'], [4656, 1356, 900, 'up'], [4640, 1416, 700, 'right'], [4456, 1390, 1500, 'down']], ['You\'re it!', 'I\'m Aldric! Robin is the Night.'], light, 66, True),
        p('robin', [[4478, 1352, 900, 'right'], [4616, 1306, 700, 'left'], [4666, 1376, 900, 'up'], [4650, 1424, 700, 'right'], [4450, 1408, 1500, 'down']], ['Why am I always the Night?', 'Is Flick real fire?'], light, 64, True),
        p('milo', [[4822, 1214, 9000, 'up'], [4930, 1188, 2500, 'right'], [5396, 1214, 6000, 'up'], [5440, 1262, 1500, 'down'], [5050, 1024, 1500, 'down']], ['I almost touched a dove!', 'They always fly off. Always.'], light, 58, True),
        p('poppy', [[4446, 1420, 5000, 'left'], [4660, 1420, 5000, 'down'], [4602, 1206, 6000, 'up']], ['This one is for you. It\'s a weed.', 'I counted nine butterflies.'], light, 50, True),
        # the evening
        still('odo', 4510, 1046, 'right', ['One more and then home.', 'He says nine wolves. Yesterday it was four.'], when=[EVE]),
        still('wat', 4610, 1046, 'left', ['Nine wolves, I tell you!', 'Sit, sit. There is room.'], when=[EVE]),
        still('jory', 4540, 1066, 'up', ['My feet have the evening off.'], when=[EVE]),
        p('corin', [[4582, 1066, 20000, 'up'], [*front('mill'), 9000, 'down']], ['The wheel turns at night too. So do my thoughts.'], [EVE], 20),
        p('perrin', [[4480, 1078, 60000, 'right']], ['No letters at night. House rule.'], [EVE]),
        p('lina', [[5078, 316, 14000, 'down'], [4904, 314, 9000, 'down']], ['The lamps are pretty from up here.'], [EVE], 22),
        p('henderson', [[*front('cott1'), 20000, 'down'], [4116, 1200, 6000, 'right']], ['Biscuit is at Mae\'s again. Better stew.'], [EVE], 20)]


TALKERS = {'greta', 'abel', 'odo', 'wat', 'jory', 'tom', 'bess'}


def mae(L):
    """Grandma Mae's cottage on its hill, with its garden and its well; and her apple trees, in rows round the place where the bees live now."""
    house(L, Q.wing(21, RED, 160, 'stone', 'cream', -1), 3452, 1060)
    pen(L, 3280, 896, 3600, 1120, 3420, 70)
    for im, x, y, b in ((goods.well(), 3572, 1052, (44, 20)), (T.boxes(7), 3358, 1068, (26, 9)), (T.cask(1), 3528, 1068, (15, 8)), (T.barrow(6), 3390, 1092, (30, 9)), (P.SCARE, 3326, 1002, (10, 6)),
                        (named('stump', P.HOME(165, 635, 202, 663)), 3560, 1104, (24, 10)), (ROSE[0], 3568, 980, (18, 11)), (BUSH[0], 3340, 934, (20, 8)), (DARK_BUSH[2], 3302, 944, (20, 8))):
        L.put(im, x, y, b)
    L.field(3296, 1006, 64, 80)
    patch(L, 3306, 1024, 4, 5, BLOOM, 14, 15)
    street_lamp(L, 3490, 1122)
    apple = P.muted(P.APPLE)
    for j, y in enumerate((176, 250, 324)):                                         # the orchard
        for x in range(2850 + j % 2 * 34, 3500, 72):
            if y < 320 or not 3010 < x < 3350:
                L.put(apple, x, y, (18, 11))
    for x, y in ((3476, 410), (3496, 490), (3484, 640), (2850, 420), (2812, 500), (2846, 590)):
        L.put(apple, x, y, (18, 11))
    L.free[110:700, 2790:3560] = True                                               # (nothing wild among them)
    rail(L, 2830, 3530, 110, gap=((3140, 3230),))                                      # (fenced on two sides, as the fields are: one runs in and out between the trees)
    posts_(L, 2826, 110, 380)


def farms(L, rng):
    """The village's fields, south of the road and right before the town. What grows there stands in rows, and now and then something in it has eyes."""
    L.spread(3500, 2414, 130, 32)
    L.spread(3012, 2246, 112, 28)
    house(L, Q.long(31, MOSS, 180, 'planks', 34, 2, True), 3500, 2388)
    house(L, Q.wing(32, MOSS, 150, 'cobble', 'cream'), 3012, 2222)
    corn, cabbage = F.tuft(21, F.GOLD, 9, 15), F.tuft(22, F.LEAF, 9, 9)
    crop = {'corn': corn, 'cabbage': trim(P.HOME(224, 225, 240, 239)), 'berry': F.shrub(23, F.LEAF), 'red': BLOOM[0], 'gold': BLOOM[3], 'blue': BLOOM[1], 'beans': F.shrub(24, F.LEAF), 'green': cabbage}
    for n, (x, y, w, h, what, dx, dy) in enumerate(((3710, 2236, 272, 144, 'corn', 12, 16), (3750, 1890, 144, 80, 'cabbage', 24, 16), (3110, 2096, 176, 96, 'red', 14, 13), (3070, 2300, 208, 80, 'cabbage', 24, 16),
                                                    (2824, 2080, 96, 112, 'gold', 14, 13), (2852, 2310, 160, 80, 'green', 18, 16))):
        L.field(x, y, w, h)
        rail(L, x - 20, x + w + 12, y - 14)                                        # fenced on two sides: the fence leads one along, and one can still run across the field
        posts_(L, (x - 20, x + w + 12)[n % 2], y - 14, y + h + 24)
        for j in range(y + 14, y + h + 1, dy):
            for i in range(x + 10, x + w - 6, dx):
                if rng.random() < 0.93:
                    L.put(crop[what], i + int(rng.integers(-1, 2)), j, None)
    for x, y in ((3846, 2316), (3176, 2346)):                                       # (the places where somebody lives have their own)
        L.put(P.SCARE, x, y, (10, 6))
    for im, x, y in ((T.boxes(5), 3438, 2396), (T.cask(1), 3578, 2396), (T.turned(T.barrow(4)), 3470, 2440), (T.boxes(8), 3112, 2228), (T.cask(2), 2938, 2232), (T.barrow(2), 2944, 2262), (T.cart(6), 3320, 2420), (T.boxes(2), 3040, 2240),
                     (T.basket(1), 3500, 2400), (T.basket(7), 3160, 2232), (T.long_table(0), 3390, 2448)):          # (the long table for those who bring the harvest in)
        L.put(im, x, y, (int(im.width * 0.8), 8), form='round' if im.width < 24 else 10)
    L.put(T.turned(T.cart(3)), *beside(L, 3900, 2040, 66, 20), (60, 18, 14), form=18)                     # logs for the carpenter, left where the road is
    for x, y in ((3388, 2434), (3080, 2250), (3560, 2070), (3020, 1910), (3960, 2100), (4240, 2030), (4700, 2180), (5180, 1950), (5740, 2000), (4860, 2420),
                 (4106, 2262), (5150, 2104), (3262, 436), (4386, 2560), (3660, 2808), (2846, 2570), (4986, 2590)):                          # and one where people work in the fields: that is where it is friendly at night
        street_lamp(L, *beside(L, x, y, 8, 6))


def places(L, rng):
    """What there is to find out there."""
    ruin, put = P.RUIN, L.put
    bridge(L, 5727, 132, 170, LANE)                                                 # over the falls
    bridge(L, 5626, 1950, 106, ROAD - 14)                                           # the river,
    bridge(L, *WEND, 116, ROAD - 14)                                                # the border,
    bridge(L, *BROOK_, 106, ROAD - 14)                                              # and where it gets worse
    pier(L, 5790, 2376, 2546)                                                       # over to the island
    pier(L, 5490, 2430, 2530)
    pier(L, 60, 2296, 2376)
    for x, y in ((6082, 232),):                                         # the end of the walk on the cliff: from there one sees the town
        put(T.bench(3), x, y, (36, 8), form=8)
    street_lamp(L, 6020, 172)
    for x, y in ((3716, 250), (3958, 262), (4108, 322), (4570, 306)):
        street_lamp(L, *beside(L, x, y, 8, 6))
    # the fallen chapel on its hill
    for n, x, y in (('White_ruins1', 1960, 320), ('White_ruins2', 2230, 320), ('White_ruins3', 1870, 430), ('White_ruins4', 2300, 430), ('White_ruins5', 2280, 520), ('White_ruins4', 2100, 260)):
        im = ruin(n)
        put(im, x, y, (int(trim(im).width * 0.7), 14), form=14)
    for i in range(10):
        put(goods.GRAVES[i % 5], 1870 + (i % 5) * 30, 490 + (i // 5) * 36, (12, 5), form=5)
    # the high stones: they stood in a ring. Those on the near side have fallen
    for i in range(9):
        a = i / 9 * math.tau
        x, y = 1400 + 146 * math.cos(a), 243 + 92 * math.sin(a)
        put(F.menhir(50 + i, 30 - i % 3 * 3, 58 - i % 4 * 5, rune='#8fe0d8' if i % 2 else None) if math.sin(a) < 0.1 else F.stone(50 + i, 34, 24), x, y, (24, 12))
    # the ruined keeper's tower in the far corner (the Shade Sentinel stands in it)
    for n, x, y in (('Blue-gray_ruins1', 126, 192), ('Blue-gray_ruins2', 352, 192), ('Blue-gray_ruins3', 108, 312), ('Blue-gray_ruins4', 366, 322), ('Blue-gray_ruins5', 240, 130)):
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
    for n, x, y in (('Mega_tree1', 640, 1802), ('Mega_tree2', 170, 1830), ('Tree_idol_wolf', 1890, 1748), ('Tree_idol_deer', 2100, 1254), ('Tree_idol_human', 300, 1318), ('Living gazebo1', 1430, 1810), ('Curved_tree1', 800, 1770),
                    ('Curved_tree2', 486, 1846), ('Curved_tree3', 2020, 1690), ('Luminous_tree1', 1040, 1150), ('Luminous_tree2', 1392, 1060), ('Luminous_tree3', 1290, 1230), ('Luminous_tree1', 680, 1120), ('Light_balls_tree1', 1260, 1040),
                    ('Light_balls_tree2', 1100, 1060), ('Willow1', 5440, 2420), ('Willow2', 5330, 2480), ('Willow3', 5980, 2270), ('Willow1', 5720, 2572), ('Willow2', 2780, 1100), ('Willow3', 3060, 760), ('Willow1', 2830, 1690),
                    ('Willow2', 2410, 1560), ('Willow3', 2600, 2340), ('Luminous_tree2', 790, 2880), ('Curved_tree2', 330, 2330), ('Curved_tree3', 930, 2560)):
        im = named('tree', fo(n))
        x, y = beside(L, x, y, 34, 14)                                              # (never in the water, nor on a road)
        put(im, x, y, roots[n])
        if n.startswith(('Lum', 'Light')):
            L.lamp(x, y - 4, 104, '#d8f0a8', int(trim(im).height * 0.6), 0.6)
    # signposts where the roads part
    for i, (x, y) in enumerate(((4990, 2070), (4790, 1900), (3500, 2070), (3620, 1390), (2930, 1900), (2570, 1800), (2380, 2150), (1830, 2140), (1060, 2130), (840, 2100), (1930, 860), (4870, 2760))):
        put(T.signpost(i), *beside(L, x, y, 10, 6), (8, 5), form='flat')
    L.spots = [*(beside(L, x, y, 14, 8) for x, y in SPOTS[:12]), *SPOTS[12:]]          # (a lantern post stands beside the road)


def nature(L, rng, group):
    """What fills the rest, by rules. A wood is no carpet: its trees stand in groups (`group`, from lay.groves), close together, and between the groups lies open land, wide enough to run and to shake off whoever comes after one.
    A group stops one as a whole (kit.Land.stops), and bushes fill its gaps, so one sees that there is no way through. No bush grows out in the open, and round the camps no trees do.
    Blossoms before the town, young trees round the fields, firs in the hills, and the further west the darker the wood; flowers in patches, most of them where it is friendly."""
    near = noise((H // 8, W // 8), 9, 78)
    at = lambda n, x, y: n[min(H // 8 - 1, max(0, int(y) // 8)), min(W // 8 - 1, max(0, int(x) // 8))]
    at_all = lambda n: np.repeat(np.repeat(n, 8, 0), 8, 1)[:H, :W]
    dark = lambda x, y: L.grove[min(H - 1, max(0, int(y))), min(W - 1, max(0, int(x)))]
    grown = lambda x, y: L.tall[min(L.tall.shape[0] - 1, max(0, int(y) // 8)), min(L.tall.shape[1] - 1, max(0, int(x) // 12))] > 0      # (the tall grass)
    hills = lambda x, y: x < 2560 and y <= 900
    L.show_all()
    room, taken = L.room(), {}
    count = lambda *n: sum(n)
    broad = dict(foot=(0.86, 14))                                                  # a bush or a stone stops one all across

    def stand(where):                                                              # how likely a tree is: sure in the middle of a group, none far from it
        def f(x, y):
            if not dark(x, y) or not where(x, y):
                return 0
            return 0.96 if at(group, x, y) > 0.63 else 0.012
        return f
    wood = lambda f, kinds, gap, s, **k: L.wood(f, kinds, gap, room, taken=taken, seed=s, **k)
    leafy = [(t, 3) for t in BROAD] + [(t, 2) for t in SLIM] + [(ROSE[0], 0.3), (ROSE[1], 0.3)]
    bloom = [(t, 1.6) for t in ROSE] + [(t, 2) for t in SLIM] + [(BROAD[0], 1), (BROAD[2], 1)]                    # the blossom wood, before the gate
    young = [(t, 3) for t in SLIM] + [(t, 1) for t in BROAD] + [(FIR[1], 0.5)]                                   # round the fields
    firs = [(t, 3) for t in FIR] + [(SLIM[0], 0.8), (BROAD[2], 0.5)]
    old = [(t, 3) for t in NIGHT] + [(t, 2) for t in FIR] + [(BROAD[1], 0.8)]
    spring = lambda x, y: x >= 3860 and y > 1840 or x > 3700 and y < 340
    fields = lambda x, y: 2700 < x < 3860 and y > 2060
    stones_ = {}
    bare = lambda x, y: not any(grown(x + i, y + j) for i in (-18, 0, 18) for j in (-4, 10, 26))                                            # (in it one would only see crumbs of a stone)
    stones = L.wood(lambda x, y: 0.24 if bare(x, y) and dark(x, y) and hills(x, y) and at(group, x, y) > 0.55 else 0, [(F.stone(1, 34, 28), 1), (F.stone(5), 1), (F.boulder(2, 48, 40), 0.3)], 74, room, taken=stones_, seed=40, off=10, **broad)
    taken.update({k: list(v) for k, v in stones_.items()})
    close = dict(off=20, stray=0.28)                                               # (so close that a group is one thing, and nobody gets caught on single trunks in it)
    trees = count(wood(stand(deep), old, 48, 1, **close), wood(stand(lambda x, y: hills(x, y) and not deep(x, y)), firs, 48, 2, **close), wood(stand(lambda x, y: spring(x, y) and not deep(x, y)), bloom, 50, 5, **close),
                  wood(stand(fields), young, 48, 6, **close), wood(stand(lambda x, y: not (deep(x, y) or hills(x, y) or spring(x, y) or fields(x, y))), leafy, 49, 3, **close),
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
        flowers += small(lambda x, y, i=i: 0.80 if not among(x, y) and not grown(x, y) and drift(x + i * 640, y + i * 330) > (0.83 if x > 2700 else 0.87) else 0, [(q, 1) for q in b], 22, 20 + i, off=5, block=False)
    n = 0
    deepness = ndimage.distance_transform_edt(L.water)
    pads, calm = [F.lily(i) for i in range(8)], (L.flow == 0) & L.water & (at_all(near) > 0.60)
    for y, x in zip(*np.nonzero((deepness > 8) & (deepness < 34) & calm & (rng.random((H, W)) < 0.0024))):          # lilies, in some still bays, a few beside each other
        if all(abs(x - a) > 13 or abs(y - b) > 8 for _, a, b in L.pads):
            L.pads.append((pads[n % 8], int(x) - 6, int(y) - 4))
            n += 1
    reeds, k, stands = [F.reeds(i) for i in range(6)], 0, noise((H // 8, W // 8), 21, 79)
    for y, x in zip(*np.nonzero((deepness > 1) & (deepness < 5) & (at_all(stands) > 0.57) & (rng.random((H, W)) < 0.012))):      # and reeds where it is shallow, in stands
        here = np.s_[max(0, y - 26):y + 26, max(0, x - 26):x + 26]
        if L.hides(reeds[k % 6], x, y + 2) or L.free_way[here].any() or L.trod[here].any() or L.cobble[here].any() or L.face[here].any() or any(abs(x - a) < 11 and abs(y - b) < 7 for a, b in fill.get(('reed', x // 64, y // 64), [])):
            continue
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                fill.setdefault(('reed', x // 64 + i, y // 64 + j), []).append((x, y))
        L.put(reeds[k % 6], int(x), int(y) + 2, None, form='flat')
        k += 1
    print(f'  {trees} trees, {bushes} bushes, {under + grass} ferns and tufts, {flowers} flowers, {stones} stones, {n} lilies, {k} stands of reed')
