"""Mossback Hills (chapters 4 to 6), the land of the beastkin: 6144 x 2880, like Wickhaven, and its neighbour in the west: the road that leaves Wickhaven there comes in here, at the same height (maps/world.py).

One comes in from the east, over a border that has been moved: first the line of holes where its posts stood by treaty, then, a hundred steps further in, the fence as it stands now. Behind it the road goes on into the
village in the south-east corner: some twenty-five houses of logs and fieldstone under moss, shakes and reed, along ways of flat stones that wind round the council fire; over it on its knoll the chief's hall; north of it
the foxes' warren, their doors in the cliff, south-west the bears' farm. What lives on this side of the river is small and harmless. Behind the river begin the shadows, and they grow stronger the further one goes (the rule
of Wickhaven, maps/wickhaven.py): along the road lies a hill that is no hill, by the lake in the far west live the tortoise-folk under shells. The land rises northwards: the ridge, and on it the highest hill of all with
the Hearth, which is cold; in the north-west, on a terrace of its own, the Shrine of Dawn with its pool. And in the north-east, on a height of its own, on the wrong side of two lines, Briarfield: doors shut, windows dark,
but for one candle.

How it is laid out, we looked up in the maps of Ridgeside Village and the Highlands (mods of Stardew Valley; looked at, nothing copied): the river as its backbone, many short ledges instead of few long
cliffs, paths that fork and widen. How the houses are built: maps/lodges.py."""
import functools
import math

import numpy as np
from scipy import ndimage

from maps import camps, mosscamps
from maps import carts as C
from maps import flora as F
from maps import goods
from maps import ground as G
from maps import houses as Q
from maps import lodges as Lo
from maps import mossgoods as M
from maps import mosskit as K
from maps import pieces as P
from maps import shops as S
from maps import stuff as T
from maps import world
from maps.kit import Land, bake, named, noise, trim, vendor
from maps.lay import (bed, BLOOM, BLOOMS, BROAD, BUSH, DARK_BUSH, DOOR, FERN, FIR, LANE, NIGHT, ROAD, ROSE, SHRUB, SLIM, STREET, TRAIL, TUFT, Room, beside, bridge, groves, hang, hill_starts, marks, meadows, one_window, pen,
                      people, pier, posts_, rail, undergrowth)

W, H = 6144, 2880

# hunting grounds: name, x, y, half its width, the level of those who live there, who, how many of them at once
GROUNDS = [
    # round the village: small creatures, none of the Night's
    ('The Old Line', 5680, 2622, 200, 8, ['hedgehog', 'radishling'], 18),
    ('The Weir', 3690, 2490, 220, 8, ['frog', 'dew-slime'], 20),
    ('The Honey Meadow', 5650, 1270, 224, 9, ['bumblebee', 'dew-slime'], 20),
    ('The Carrot Rows', 4370, 2690, 250, 9, ['radishling', 'hedgehog'], 22),
    ('The Crooked Fold', 4316, 1630, 198, 10, ['goose', 'toadling'], 18),
    ('The Berry Terraces', 5692, 1716, 190, 10, ['bumblebee', 'toadling'], 18),
    # over the river: the shadows
    ('The Felt Yard', 3440, 1450, 206, 11, ['gloomling', 'snuffer'], 18),
    ('Kite Hill', 4720, 724, 246, 11, ['shadow-crow', 'thorn-archer'], 20),
    ('The Root Cellars', 2690, 1086, 206, 12, ['silent-ghost', 'gloomling'], 18),
    ('The Peat Moor', 2830, 2640, 232, 12, ['murk-slime', 'drowned-lantern'], 20),
    ('Bramble Hollow', 2110, 1580, 226, 13, ['thorn-boar', 'bramble-snake'], 20),
    ('The Fallen Giant', 2190, 2630, 262, 13, ['bramble-snake', 'dusk-fox', 'shadow-crow'], 22),
    ('The Stolen Feast', 2640, 1480, 236, 14, ['gloomling', 'night-drummer', 'snuffer'], 22),
    ('The Straw King', 1560, 2640, 226, 14, ['shadow-scarecrow', 'shadow-crow'], 20),
    ('The Carved Shells', 420, 1796, 234, 15, ['silent-ghost', 'bramble-snake'], 20),
    ('The Kilns', 2200, 1250, 236, 16, ['cinder-slime', 'mine-shade', 'powder-imp'], 20),
    ('The Stag Wood', 950, 1110, 246, 17, ['rot-stag', 'rot-treant'], 18),
    ('The Moon Stones', 330, 1090, 232, 17, ['gloom-wolf', 'long-night-shade'], 20),
    ('Signal Hill', 4290, 236, 214, 18, ['thorn-archer', 'hollow-knight'], 18),
    ('The Cold Camp', 400, 336, 248, 19, ['frost-wolf', 'snow-shade'], 20),
    ('The Watch on the Ridge', 2400, 400, 266, 20, ['hollow-knight', 'night-drummer', 'thorn-archer', 'long-night-shade'], 24),
]
TAME = {g[0] for g in GROUNDS if g[4] < 11}                                     # no fire of the Night burns there, no grass turns violet
POSTS = [(6010, 1860), (5210, 2230), (4690, 1340), (4550, 2540), (4180, 1970), (3090, 1700), (1390, 1870), (1868, 1040), (1396, 560), (3280, 600), (5570, 700), (5240, 2800)]
CHESTS = [(6070, 1180), (6040, 60), (5330, 240), (5860, 2820), (4060, 2820), (4130, 90), (3660, 90), (2860, 120), (2100, 120), (1560, 110), (70, 640), (60, 1400), (1300, 1290), (700, 2190), (80, 2660), (1180, 2790), (1640, 2160), (3240, 2830), (3060, 1250), (4100, 1200)]
SIGNS = {'The Fallen Giant': 'crow', 'Kite Hill': 'crow', 'The Straw King': 'crow', 'The Moon Stones': 'claw', 'The Cold Camp': 'claw', 'Bramble Hollow': 'claw'}
LAIRS = [('bramblebeast', 780, 2710), ('mirror-knight', 1110, 540), ('pip', 5850, 330)]
FIRE, BRAMBLE, HEARTH, POOL, WELL = (5120, 2096), (2560, 1800), (3170, 250), (1110, 424), (5790, 400)

GREY = ['#2e2a34', '#4a4650', '#68646a', '#8a8684', '#aca89e']                        # Briarfield's roofs: weathered shingles
MOSSY = ['#2c3a2e', '#465a36', '#667a42', '#8a9850', '#b0b868']


def build():
    L = Land(W, H, 41)
    L.tones = {s: {'ROCK': rock, 'LIQUID': {**base['LIQUID'], **mosscamps.LIQUID}} for s, base, rock in (('summer', G.SUMMER, K.ROCK), ('winter', G.WINTER, G.WINTER['ROCK'] if 'ROCK' in G.WINTER and G.WINTER['ROCK'] != G.ROCK else K.ROCK))}
    before, F.CLIFF = F.CLIFF, K.ROCK                                               # its loose rocks are of the same stone as its cliffs
    try:
        plan(L, np.random.default_rng(8))
    finally:
        F.CLIFF = before


def plan(L, rng):
    L.flags = True                                                                  # its streets are of flat stones, laid in moss
    L.market = [(round(FIRE[0] + 236 * math.cos(i * math.tau / 12)), round(FIRE[1] + 102 * math.sin(i * math.tau / 12))) for i in range(12)]          # round the council fire one may sit: that is a place, not a road (Land.core)
    terraces(L)
    waters(L)
    ways(L)
    L.shore(-9, 20)
    mirror(L)
    the_fall(L)
    hill_starts(L)
    for n, x, y, r, lv, who, many in GROUNDS:                                       # (no wood right at a camp: one has to get out of it on every side)
        L.clear(x, y, r * 1.3, r * 0.68 * 1.4)
    for n, x, y in LAIRS:
        L.clear(x, y, 170, 120)
    L.homes, L.spots = [], []
    who = people(folk(), TALKERS)
    village(L, rng)
    warren(L)
    shells(L)
    farm(L, rng)
    border(L)
    briarfield(L, rng)
    shrine(L)
    hearth(L)
    bramble(L)
    crossings(L)
    camp = camps.build(L, GROUNDS, mosscamps.SCENES, mosscamps.HAVE, mosscamps.lairs)
    L.spots = [*(beside(L, x, y, 14, 8) for x, y in POSTS), *CHESTS]
    woods = groves(L, [*[(g[1], g[2], g[3] * 1.06, g[3] * 0.74) for g in GROUNDS], *[(x, y, 150, 96) for _, x, y in LAIRS], (5070, 2080, 740, 470), (5130, 1730, 420, 190), (4660, 1230, 430, 150), (5000, 2660, 470, 170), (4360, 2420, 300, 170),
                       (BRAMBLE[0], BRAMBLE[1], 240, 120), (1120, 1830, 420, 190), (5790, 360, 330, 250), (5880, 2010, 300, 120), (3170, 260, 330, 210), (1200, 440, 320, 170),
                       (5150, 1420, 340, 170), (3130, 1760, 260, 110), (2200, 1960, 300, 90), (1560, 1960, 240, 90), (4170, 1980, 220, 150)], most=112, fill=(0.66, 0.90), between=(-20, 84, 112, 140))
    world.woods(L, 'mossback')
    L.shown += [(x, y, 22, 34 if i < len(POSTS) else 20) for i, (x, y) in enumerate(L.spots)]
    wood = lambda X, Y: (X < 1380) & (Y > 860) & (Y < 1460) | (X > 2000) & (X < 4560) & (Y < 760)                        # blue-green where it is high or dark
    meadows(L, GROUNDS, LAIRS, wood, 0.545, tame=TAME)
    marks(L, camp, SIGNS, TAME)
    nature(L, rng, woods)
    n = len(POSTS)
    extra = {
        'region': 'mossback', 'chapters': [4, 5, 6], 'spawns': {'start': [6070, 1932], 'east': [6070, 1932], 'north': [1892, 70], 'south': [5162, 2800], 'village': [FIRE[0], FIRE[1] + 76], 'from_arena': [FIRE[0], FIRE[1] + 76], 'post': [FIRE[0], FIRE[1] + 76]},
        'posts': [list(p) for p in L.spots[:n]], 'people': who, 'beasts': beasts(),
        'grounds': [{'name': g[0], 'at': [g[1], g[2]], 'r': g[3], 'level': g[4], 'kinds': g[5], 'many': g[6], 'camp': c, **({'tame': True} if g[0] in TAME else {})} for g, c in zip(GROUNDS, camp)],
        'lairs': [{'boss': b, 'at': [x, y]} for b, x, y in LAIRS],
        'chests': [{'pos': [x, y]} for x, y in L.spots[n:]],
        'exits': world.exits('mossback', W, H)}
    bake('mossback', 'Mossback Hills', L, {'forecast': {'day': 'clear', 'afternoon': 'rain', 'night': 'fog'}}, extra)


# ---- the ground

def winding(points, step=112, off=17):
    """A long edge between two corners doesn't run straight: it swings to one side and to the other ("Never make the hill edges flat like this")."""
    out, n = [], 0
    for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
        out.append((ax, ay))
        d = math.hypot(bx - ax, by - ay)
        k = int(d // step)
        for i in range(1, k + 1):
            n += 1
            q, s = i / (k + 1), off * (1 if n % 2 else -1) * (0.55 + 0.45 * (n * 37 % 10) / 9)
            out.append((round(ax + (bx - ax) * q - (by - ay) / d * s), round(ay + (by - ay) * q + (bx - ax) / d * s)))
    return out


def terraces(L):
    """The high ground, the highest first: the Hearth's hill, the ridge, the Shrine's terrace, the warren's hill, the eastern highlands, the lower terrace in the west; then the short ledges that step down
    from them through all of the land. Their backs are level with what lies behind them."""
    L.hill(winding([(2740, -80), (2740, 300), (2820, 390), (3000, 390), (3060, 440), (3280, 440), (3340, 390), (3500, 390), (3580, 300), (3580, -80)]), 84)
    L.hill(winding([(2060, -90), (4560, -90), (4560, 400), (4480, 470), (4180, 470), (4100, 540), (4060, 760), (3990, 820), (3620, 820), (3540, 770), (3300, 770), (3220, 830), (2900, 830), (2820, 780), (2500, 780), (2420, 850), (2160, 850), (2060, 760)]), 84)
    L.hill(winding([(-80, -80), (1660, -80), (1660, 600), (1580, 690), (1260, 690), (1180, 620), (760, 620), (680, 700), (260, 700), (180, 640), (-80, 640)]), 84)
    L.hill(winding([(4140, 420), (5060, 420), (5160, 520), (5160, 900), (5080, 990), (4700, 990), (4620, 1050), (4260, 1050), (4180, 980), (4140, 900)]), 84)
    L.hill(winding([(6088, -80), (6088, 330), (6120, 424), (6224, 424), (6224, -80)], 60, 8), 84)                     # (the three walls of rock on its eastern border are Wickhaven's: world.BORDERS)
    L.hill(winding([(5420, -80), (5420, 700), (5500, 790), (5740, 790), (5840, 880), (5960, 920), (6224, 920), (6224, -80)]), 84)
    L.hill(winding([(-80, 560), (1300, 560), (1380, 900), (1380, 1360), (1300, 1450), (900, 1450), (820, 1520), (360, 1520), (280, 1460), (-80, 1460)]), 64)
    for points, face in LEDGES:
        L.hill(winding(points), face)


KNOLL = [(4834, 1600), (5430, 1600), (5508, 1680), (5508, 1800), (5436, 1872), (4854, 1872), (4780, 1800), (4780, 1690)]
LEDGES = [(KNOLL, 50),
          ([(1960, 880), (1960, 990), (2030, 1040), (2180, 1040), (2250, 1000), (2400, 1000), (2460, 950), (2460, 880)], 44),                     # over the berries
          ([(3300, 1180), (3300, 1260), (3360, 1310), (3560, 1310), (3620, 1260), (3620, 1180)], 42),                                            # over the felt yard
          ([(-80, 2540), (560, 2540), (640, 2600), (640, 2690), (560, 2750), (-80, 2750)], 50),
          ([(5972, 1300), (5958, 1420), (5980, 1560), (6040, 1640), (6224, 1656), (6224, 1300)], 76)]


def waters(L):
    """The tarn on the ridge, the river from there round the village's land to the lake, and out of it; the pools of the moor; a pond at the weir, one before the warren, a tarn in the highlands."""
    L.pool(3840, 250, 176, 104)
    L.stream([(3840, 320), (3862, 540), (3836, 700), (3840, 900)], (84, 112))
    L.stream([(3840, 840), (3840, 980)], (112, 118))
    L.pool(3842, 960, 128, 54)
    L.stream(RIVER, (88, 128))
    L.pool(760, 2236, 520, 220)
    L.pool(470, 2330, 320, 170)
    L.stream([(220, 2330), (70, 2390), (-40, 2400)], (100, 120))
    L.island(700, 2200, 116, 54)
    L.pool(5764, 2330, 62, 27)                                                      # a spring; its brook runs over into Wickhaven, makes a bend there, comes back and goes south
    L.stream([(5764, 2330), (5870, 2352), (5980, 2322), (6070, 2334), (6230, 2334)], (40, 56))
    L.stream([(6230, 2596), (6060, 2596), (5990, 2650), (6020, 2750), (5980, 2830), (5990, 2960)], (52, 64))
    for x, y, rx, ry in ((4590, 1330, 66, 29), (3980, 2640, 74, 34), (150, 880, 74, 34)):
        L.pool(x, y, rx, ry)
    for spots in BOG:
        was = L.water.copy()
        L.bay(spots)
        new = L.water & ~was
        L.still |= new
        L.flow[new] = 0
    for x, y, rx, ry in TUSSOCKS:
        L.island(x, y, rx, ry)


# the moor: one bog, as the land lies, and not a row of ponds ("This section is weird", the user, on the pools of two colours that lay there side by side): a bend of it in the north and east, a smaller one in the south, and
# tussocks in it
BOG = [[(2600, 2556, 58, 34), (2670, 2508, 74, 34), (2770, 2484, 88, 34), (2880, 2486, 92, 34), (2990, 2500, 84, 36), (3076, 2552, 58, 44), (3106, 2634, 40, 48)], [(2560, 2740, 48, 32), (2620, 2796, 66, 28), (2716, 2822, 78, 24)]]
TUSSOCKS = [(2716, 2496, 20, 9), (2812, 2476, 14, 7), (2974, 2506, 24, 10), (3060, 2520, 15, 8), (3090, 2608, 16, 10), (2598, 2782, 17, 8), (2690, 2826, 20, 7)]
RIVER = [(3842, 960), (3900, 1100), (4010, 1260), (4030, 1440), (3980, 1620), (4036, 1790), (4040, 1950), (3960, 2100), (3790, 2210), (3560, 2250), (3330, 2214), (3120, 2160), (2930, 2210), (2760, 2310), (2540, 2330), (2330, 2250), (2110, 2262), (1900, 2344),
         (1640, 2352), (1420, 2292), (1220, 2250)]


def mirror(L):
    """The Shrine's pool: no pond, but a basin with a kerb, and so smooth that one sees oneself in it."""
    x, y = POOL
    box = np.s_[y - 80:y + 80, x - 140:x + 140]
    d = np.hypot((L.X[box] - x) / 95, (L.Y[box] - y) / 47)
    L.water[box], L.still[box] = d < 1, d < 1
    L.flow[box] = 0
    L.road[box] &= ~(d < 1)


def the_fall(L):
    """The river comes down from the ridge between the stones of the cliff itself: nothing stands in its lip, and no loose boulders lie on the wall beside it (the user on Wickhaven's: "These rocks should not be here", "the
    rocks are not matched with the rock wall"; I had put them here all the same). Two lie in the pool below."""
    top, foot, left, right = L.fall(3840)
    wet = ['#1a1c2a', '#2f3038', '#47463f', '#63604a', '#847f58', '#a8a26e', '#d0ca94']
    for i, (x, y, w, h) in enumerate(((3778, foot + 50, 28, 21), (3902, foot + 44, 23, 17))):           # each on a little island of its own: so the water has a white line round it
        L.island(x, y - h * 0.24, w * 0.46, h * 0.30)
        L.put(F.boulder(183 + i, w, h, wet, wet=True), x, y, (int(w * 0.8), 10))
    for i, (x, y) in enumerate(((left - 60, top - 10), (right + 58, top - 8), (left - 92, foot + 30), (right + 92, foot + 36))):
        L.put((BUSH + DARK_BUSH)[i], x, y, (34, 13))
    L.clear(3840, foot + 40, 180, 90)
    L.clear(3840, top - 70, 170, 60)


STAIRS = [(5120, 1862, 1930, 124), (6112, 420, 504, 46), (3170, 426, 542, 112), (3060, 816, 932, 92), (2290, 836, 950, 78), (2300, 986, 1062, 76), (4330, 456, 570, 80), (4980, 976, 1090, 78), (5640, 776, 890, 80), (1480, 676, 790, 92), (460, 686, 800, 78),
          (1100, 1436, 1530, 80), (600, 1506, 1600, 76)]


def ways(L):
    """The road from Wickhaven over the border into the village, and out of it west over the river, south to the sea, and up to Frostpeak. Nothing on this map runs straight."""
    way, lane = L.way, L.lane
    way([*world.over('mossback', 'east', W, H), (5960, 1946), (5870, 1992), (5780, 2062), (5690, 2112), (5610, 2136)], ROAD, rough=9)
    streets(L)
    way([(4350, 1996), (4250, 1940), (4150, 1900), (4030, 1880), (3900, 1880), (3740, 1836), (3540, 1830), (3340, 1770), (3130, 1740), (2960, 1776), (2800, 1870), (2600, 1930), (2380, 1926), (2180, 1950),
         (1980, 1926), (1720, 1966), (1480, 1960), (1320, 1930)], ROAD - 8, rough=9)
    way([(5166, 2776), *world.over('mossback', 'south', W, H, 110)[::-1]], STREET, rough=8)                            # to the sea
    way([(3130, 1740), (3030, 1600), (3060, 1450), (2980, 1310), (3040, 1180), (3110, 1060), (3060, 940)], STREET - 12, rough=8)                                            # up to the ridge, and to the Hearth
    way([(3060, 800), (3080, 690), (3170, 620), (3170, 550)], STREET - 8, rough=6)
    way([(3170, 420), (3170, 330)], STREET, rough=5)
    way([(1740, 1956), (1660, 1800), (1710, 1640), (1640, 1470), (1720, 1310), (1810, 1170), (1750, 1010), (1860, 860), (1910, 690), (1820, 520), (1850, 340), (1900, 200), *world.over('mossback', 'north', W, H)[::-1]], STREET - 8, rough=8)          # to Frostpeak
    way([(1770, 980), (1650, 930), (1530, 890), (1480, 800)], LANE + 8)
    way([(1480, 668), (1450, 560), (1330, 510), (1200, 524), (1110, 530)], STREET - 14, rough=6)
    way([(4410, 2080), (4400, 2170), (4366, 2240), (4300, 2246)], LANE - 14, rough=4)                                                                          # to the tent by the river
    way([(4590, 2464), (4480, 2490), (4350, 2494), (4240, 2486)], LANE - 10, rough=5)                                                                                # to the bears' farm
    way([(4980, 1160), (5130, 1176), (5290, 1110), (5440, 1076), (5570, 1000), (5640, 900)], LANE, rough=7)                                                    # under the cliff to Briarfield
    way([(5640, 770), (5680, 640), (5740, 520), (5790, 410)], LANE + 10, rough=6)
    way([(5790, 390), (5670, 372), (5560, 410)], LANE - 6)
    way([(5800, 394), (5910, 376), (6040, 372)], LANE - 6)
    L.spread(5790, 400, 110, 50)
    way([(1340, 1930), (1240, 1890), (1130, 1822), (990, 1806), (870, 1850), (830, 1900)], LANE, rough=7)                                                                  # the tortoise-folk
    way([(1130, 1820), (1180, 1930), (1160, 2000)], LANE - 8)
    way([(1116, 1800), (1130, 1660), (1100, 1534)], LANE - 6)
    # no road leads to a camp of the shadows ("We don't have to have paths lead to the mob camps"): the tall grass does, along lanes that feet have trodden
    lane([(3340, 1750), (3400, 1620), (3440, 1450)])                                                                                                          # the felt yard
    lane([(3060, 1170), (2940, 1150), (2830, 1100), (2690, 1086)], TRAIL - 4)                                                                                 # the cellars
    lane([(3030, 1560), (2900, 1540), (2780, 1500), (2640, 1480)], TRAIL - 4)                                                                                 # the feast
    lane([(2640, 1480), (2480, 1400), (2340, 1290), (2200, 1250)], TRAIL - 4)                                                                                 # the kilns
    lane([(2290, 950), (2300, 984)], TRAIL)
    lane([(2300, 1064), (2240, 1140), (2200, 1250)], TRAIL)
    lane([(1796, 1230), (1900, 1270), (2050, 1240), (2200, 1250)], TRAIL)
    lane([(2230, 1930), (2200, 1800), (2140, 1700), (2110, 1580)], TRAIL)                                                                                     # the hollow
    lane([(1746, 1600), (1860, 1620), (1980, 1580), (2110, 1580)], TRAIL - 6)
    lane([(2960, 1800), (3010, 1940), (2990, 2070)], TRAIL)                                                                                                   # over the river, to the moor
    lane([(2960, 2330), (2916, 2400), (2900, 2444)], TRAIL)
    lane([(2900, 2536), (2880, 2590), (2830, 2640)], TRAIL)
    lane([(2830, 2640), (2640, 2600), (2420, 2670), (2190, 2630)], TRAIL)                                                                                     # the giant
    lane([(2060, 1950), (2090, 2060), (2060, 2170)], TRAIL)
    lane([(2060, 2356), (2110, 2470), (2190, 2630)], TRAIL)
    lane([(2190, 2630), (2000, 2700), (1800, 2610), (1560, 2640)], TRAIL)                                                                                     # the king
    lane([(1560, 2640), (1340, 2700), (1100, 2640), (930, 2700), (800, 2700)], TRAIL - 4)                                                                     # and the beast behind him
    lane([(4980, 970), (4900, 860), (4720, 724)])                                                                                                             # up on the height: the kites
    lane([(4720, 724), (4560, 620), (4420, 620), (4330, 576)], TRAIL)
    lane([(4330, 452), (4290, 340), (4290, 236)], TRAIL)
    lane([(4260, 330), (4130, 400), (4020, 560), (3940, 640)], TRAIL - 4)
    lane([(3780, 640), (3640, 600), (3480, 570), (3320, 590), (3190, 620)], TRAIL - 2)
    lane([(3150, 620), (2960, 640), (2800, 560), (2640, 480), (2400, 400)], TRAIL)
    lane([(2400, 400), (2340, 600), (2290, 740), (2290, 834)], TRAIL)
    lane([(1100, 1430), (1040, 1330), (950, 1110)], TRAIL)
    lane([(950, 1110), (780, 1190), (640, 1130), (500, 1160), (330, 1090)], TRAIL)
    lane([(600, 1500), (560, 1380), (440, 1300), (330, 1090)], TRAIL)
    lane([(600, 1604), (560, 1690), (420, 1796)], TRAIL)
    lane([(850, 1900), (740, 1860), (620, 1800), (420, 1796)], TRAIL)
    lane([(330, 1090), (400, 980), (460, 900), (460, 804)], TRAIL - 4)
    lane([(460, 680), (430, 560), (400, 336)], TRAIL)
    lane([(400, 336), (600, 400), (760, 500), (900, 480), (1010, 540)], TRAIL - 4)
    # the small creatures' places
    lane([(5330, 1420), (5470, 1350), (5650, 1270)], TRAIL - 6)
    lane([(5640, 2110), (5650, 1990), (5600, 1860), (5692, 1716)], TRAIL - 8)
    lane([(5340, 1430), (5480, 1490), (5530, 1600), (5692, 1716)], TRAIL - 10)
    lane([(4716, 1560), (4560, 1590), (4316, 1630)], TRAIL - 8)
    lane([(5200, 2640), (5400, 2790), (5560, 2720), (5680, 2622)], TRAIL - 6)
    lane([(4160, 2560), (4010, 2500), (3860, 2530), (3690, 2490)], TRAIL - 6)
    for x, y0, y1, wide in STAIRS:
        L.stair(x, y0, y1, wide)


def crossings(L):
    """A bridge on the road, one up on the ridge; and planks where a way crosses the river from north to south."""
    bridge(L, 4034, 1882, 138, ROAD - 14)
    bridge(L, 3856, 640, 138, TRAIL + 6)
    pier(L, 2980, 2080, 2330, 58)
    pier(L, 2060, 2168, 2360, 58)
    pier(L, 6094, 2566, 2626, 50)                                                    # over the brook that comes back from Wickhaven
    pier(L, 2900, 2450, 2530, 54)                                                    # over the bog
    pier(L, 1160, 1990, 2110, 54)                                                    # and the tortoise-folk's, out on their lake
    pier(L, 700, 1980, 2160, 50)                                                     # which has an island


# ---- the village: its streets (through which points, how wide), all of them of flat stones in moss

PAVED = [([(5646, 2128), (5560, 2158), (5450, 2172), (5340, 2140), (5240, 2104), (5120, 2096)], STREET - 8),                          # from the gate in the east to the council fire,
         ([(5120, 2096), (5000, 2112), (4890, 2160), (4780, 2186), (4660, 2160), (4540, 2102), (4430, 2042), (4340, 1992)], STREET - 8),       # and on to the other one in the west
         ([(5120, 2030), (5120, 1940)], STREET),                                                                                        # up to the hall
         ([(4764, 2180), (4716, 2070), (4736, 1950), (4720, 1810), (4738, 1670), (4712, 1540), (4752, 1410), (4800, 1290), (4886, 1222), (4980, 1172), (4980, 1094)], LANE + 2),      # past it to the warren
         ([(4800, 1262), (4660, 1226), (4520, 1232), (4390, 1214), (4300, 1222)], LANE - 6),                                             # before the foxes' doors
         ([(4746, 1430), (4860, 1446), (5010, 1430), (5170, 1458), (5330, 1424)], LANE - 2),                                            # to the winter tents
         ([(5130, 2150), (5176, 2260), (5196, 2380), (5176, 2500), (5186, 2600), (5170, 2700), (5166, 2790)], LANE + 8),                                            # down to the lower quarter,
         ([(4664, 2166), (4636, 2290), (4600, 2400), (4660, 2500), (4800, 2532), (4950, 2510), (5080, 2516), (5180, 2498)], LANE - 2),           # round it on this side
         ([(5180, 2504), (5320, 2530), (5450, 2520), (5560, 2460), (5606, 2340), (5596, 2210), (5584, 2150)], LANE - 2)]                         # and on that
YARDS = [([(4790, 2772), (4900, 2784), (5000, 2778), (5100, 2758), (5176, 2730)], DOOR + 6), ([(5180, 2736), (5250, 2770), (5330, 2772)], DOOR + 6)]           # to the doors of the lowest row
GATES = {'east': (5646, 2128), 'west': (4340, 1992)}
VILLAGE = [(4330, 1900), (4470, 1800), (4480, 1540), (4610, 1430), (4830, 1290), (5000, 1262), (5400, 1262), (5440, 1420), (5540, 1580), (5560, 1800), (5660, 2010), (5670, 2260), (5620, 2420), (5480, 2600), (5480, 2800), (4660, 2800), (4560, 2560),
           (4540, 2290), (4370, 2150)]


def foot_of(L, x):
    """The foot of the lowest rock face above that one sees at column x, between the warren's hill and its yard."""
    ys = np.nonzero(L.face[900:1200, x - 20:x + 20].any(1))[0]
    return 900 + int(ys[-1]) + 1


def home(L, h, x, base, lit=P.PANES, lamp=True, garden=0, paved=True, rock=False, far=True, slack=16, drum=False):
    """One of their houses, with a light at its door, a path of flat stones to the nearest way and flowers under its windows. `slack`: so much narrower than its picture is its foot (its eaves stand out). `drum`: it is round."""
    im, deep = h['im'], h.get('deep', 44)
    L.put(im, x, base, (im.width - slack, deep), lit=lit, what='house').update(roof=True, rock=rock, **({} if drum else {'box': (min(deep, 50), 0)}))          # (rock: a door in the cliff itself; drum: it is round, and so is its shadow)
    L.free[base - im.height + 10:base + 16, max(0, x - im.width // 2 - 10):x + im.width // 2 + 10] = True
    if lit:
        for dx, up in h['fires']:
            L.move('smoke', x + dx, base - up, foot=base + 1)
    for dx in h['doors'][:1]:
        d = int(x + dx)
        L.homes.append((d, base))
        if lamp:
            L.lamp(d, base + 2, 80, '#ffcc8c', strong=0.62)
        y0, x0 = base + 2, d - 110
        ys, xs = np.nonzero((L.road | L.cobble)[y0:y0 + 150, x0:x0 + 220])
        if not far:                                                                # (a few stones before the door; the next way lies behind a roof)
            L.pave_way([(d, base + 2), (d, base + 20)], DOOR, rough=2)
        elif len(ys):
            i = np.argmin(np.hypot(xs - 110, (ys + 4) * 0.8))
            points = [(d, base + 2), (d + (xs[i] - 110) * 0.4, base + 6 + ys[i] * 0.5), (x0 + int(xs[i]), y0 + int(ys[i]) + 6)]
            if paved:
                L.pave_way(points, DOOR, rough=2)
            else:
                was = L.road.copy()
                L.way(points, DOOR, rough=4)
                L.paths |= L.road & ~was
        for s in (-1, 1) if garden else ():
            for i in range(garden):
                L.put(KINDS[(d // 7 + i + (s > 0)) % 4][i % 3], d + s * (38 + i * 11), base + 7 + i % 2 * 3, None)


KINDS = [BLOOMS[2], BLOOMS[3], BLOOMS[0], BLOOMS[1]]                                  # white, yellow, red, blue: nothing violet grows here, that is the shadows' colour


@functools.lru_cache(None)
def homes():
    """[name, house, x, foot, flowers beside its door]. No two are alike and none stands in a row: as the ways wind, some back, some near, each with its yard."""
    l = Lo
    return [
        ('hall', l.hall(), 5120, 1810, 0), ('guests', l.loft(2, l.MOSS, 104, 'wolf', 'field', 'tarred', 'rust'), 5382, 1818, 1), ('store', l.store(1), 4872, 1800, 0),
        # the two shops at the foot of its stair, and a third by the gate
        ('honey', l.honey(1), 4906, 2000, 0), ('healer', l.healer(2), 5328, 2000, 0), ('carver', l.carver(3), 5530, 2066, 0),
        # along the lane to the warren
        ('wolves', l.cabin(4, l.MOSS, 100, 'logs', 'boards', 'wolf', 1, 46, 'rust'), 4592, 2028, 2), ('nettle', l.cabin(3, l.HEATHER, 96, 'field', 'boards', 'fox', 1, 44, 'cream'), 4440, 1966, 2),
        ('porch', l.porched(1), 4586, 1858, 2), ('balcony', l.loft(1), 4598, 1664, 1),
        # the lower quarter
        ('row', l.turfrow(1), 4826, 2456, 2), ('round', l.rondel(1), 5048, 2452, 2), ('felt', l.tent(3, 60, ('ochre', 'teal'), shop=True), 5312, 2454, 0), ('kites', l.kites(5), 5462, 2446, 0),
        ('long', l.longhouse(2, l.CEDAR, 200, 'tarred', 'bear', 2, shut='ochre'), 4794, 2726, 2), ('stump', l.stump(1), 5012, 2722, 0), ('bears', l.porched(2, l.SHAKES, 176, 'field', 'wolf', l.MOSS, shut='rust'), 5330, 2728, 2),
        # those who came down from the hills for the winter
        ('tent', l.tent(1), 5040, 1380, 0), ('tent2', l.tent(2, 52, ('rust', 'ochre')), 5186, 1398, 0), ('tent3', l.tent(4, 46, ('slate', 'rust')), 5330, 1374, 0), ('river', l.tent(5, 48, ('teal', 'ochre')), 4296, 2208, 0),
        # the bears' farm
        ('farm', l.porched(6, l.CEDAR, 186, 'tarred', 'bear', l.HEATHER, shut='cream'), 4440, 2440, 3), ('barn', l.barn(1), 4232, 2448, 0),
        # the foxes, who found no room in the cliff
        ('stump2', l.stump(2, l.MOSS, 42, 80, 2), 4252, 1396, 0), ('foxes', l.cabin(8, l.CEDAR, 94, 'tarred', 'teal boards', 'fox', -1, 46, 'ochre'), 4894, 1390, 2)]


def front(name, dx=0, dy=17):
    """The place before somebody's door."""
    h, x, base = next((h, x, base) for n, h, x, base, _ in homes() if n == name)
    return int(x + h['doors'][0] + dx), base + dy


def streets(L):
    """The ways of the village: flat stones, whole ones only (ground._whole_flags)."""
    for points, wide in PAVED + YARDS:
        L.pave_way(points, wide, rough=6 if wide > DOOR + 10 else 3)
    L.spread(FIRE[0], FIRE[1] + 4, 218, 90, 'cobble')
    L.streets = L.cobble.copy()                                                     # (`Land.crowded`: no house stands on one)
    L.spread(5120, 1842, 78, 22, 'cobble')                                          # before the hall


def village(L, rng):
    """The fire in the middle and the chief's hall over it on its knoll; round them some twenty-five houses, and what people need who live in them."""
    from PIL import Image, ImageDraw
    im = Image.new('1', (L.w, L.h))
    ImageDraw.Draw(im).polygon(L._curve(VILLAGE + VILLAGE[:1]), fill=1)
    L.town = inside = np.array(im)
    L.free |= inside
    for name, h, x, base, flowers in homes():
        home(L, h, x, base, garden=flowers, lamp=name != 'barn', far=name not in ('store', 'guests'))
    put, move = L.put, L.move
    fx, fy = FIRE
    # the council fire in its ring of stones, and round it what one sits on
    ring = M.fire_ring()
    L.stamp(ring, fx - ring.width // 2, fy - ring.height // 2)
    move('campfire', fx, fy + 6, block=(40, 16))
    L.lamp(fx, fy, 200, '#ffc070', 14, 0.9)
    for i, (dx, dy, kind, way) in enumerate(((-118, 8, 3, 'right'), (118, 6, 3, 'left'), (-66, 56, 3, 'up'), (66, 56, 3, 'up'), (-74, -34, 3, 'down'), (74, -34, 3, 'down'))):
        im = T.bench(kind, way)
        put(im, fx + dx, fy + dy, (32, 8) if way in ('up', 'down') else (14, 26), form=8)
    # at the foot of the stair, and at both gates: who lives here
    for x, folk_, wings in ((5036, ('wolf', 'fox', 'bear'), True), (5204, ('owl', 'tortoise', 'bear'), True)):
        put(M.totem(*folk_, wings=wings), x, 1976, (20, 12))                        # (both in full view, beside the stair)
    for (x, y), pair in ((GATES['east'], (('wolf', 'bear'), ('bear', 'wolf'))), (GATES['west'], (('fox', 'owl'), ('owl', 'fox')))):
        at = beside(L, x + 4, y - 56, 20, 12)                                       # (a high one on the far side; before the road a low one, or it would stand over it)
        put(M.totem(*pair[0], seed=x, wings=True), *at, (20, 12))
        move('banner-paw', at[0] - 36, at[1] + 2, block=(6, 4))
        put(M.totem(pair[1][0], seed=x), *beside(L, x + 4, y + 92, 20, 12), (20, 12))
    for x in (4986, 5254):
        move('banner-paw', x, 1858, block=(6, 4))
    # the market: south of the fire, two by two, each another roof
    for kind, x, y in (('caps', 4784, 2322), ('berries', 4886, 2300), ('wool', 4984, 2284), ('roots', 5086, 2290), ('smoke', 5294, 2302)):
        put(M.stall(kind), x, y, (80, 24), form=20)
        L.lamp(x, y + 2, 74, '#ffcc8c', up=36, strong=0.8)
    # what each shop has before its door
    for im, name, dx, dy, b in ((K.honey_pot(1), 'honey', -44, 2, (18, 8)), (goods.pot(), 'healer', -52, 6, (26, 12)), (T.basket(5), 'healer', 44, 6, (22, 10)),
                                (M.totem('owl', seed=6), 'carver', -106, 4, (18, 12)), (M.blankets(1), 'felt', 96, 6, (74, 8))):
        x, y = front(name, dx, dy)
        put(im, *beside(L, x, y, *b), b, form='flat' if im.what in ('washing', 'rack') else 10)
    # gardens: beds in a ring of stones, as in Wickhaven, but of what grows in the hills
    for x, y, rx, ry, kinds, seed in ((4940, 1596, 52, 20, ((C.daisies, S.CREAM), (C.bells, S.SKY), (C.daisies, S.AMBER)), 1),
                                      (5320, 1596, 50, 19, ((C.roses, S.RUBY), (C.daisies, S.CREAM), (C.daisies, S.AMBER)), 2), (4700, 2290, 36, 16, ((C.tulips, S.AMBER), (C.bells, S.SKY)), 6), (5104, 2660, 34, 16, ((C.daisies, S.CREAM), (C.tulips, S.RUBY)), 7)):
        bed(L, x, y, rx, ry, kinds, seed)
    room = Room(L, (4180, 1180, 5700, 2840))

    def stand(im, x, y, block, **k):                                               # beside the way, not on it
        q = trim(im)
        at = room.near(x, y, *block, high=q.height, broad=q.width)
        return put(im, *at, block, **k) if at else None
    for im, x, y, b in ((T.well(1), 4836, 2074, (24, 12)), (T.well(0), 4700, 2420, (24, 12)), (M.runestone(1), 4690, 1976, (26, 12)), (M.runestone(4, 30, 44), 5452, 1900, (24, 12)), (M.runestone(2, 38, 60), 5000, 1560, (28, 12)),
                        (M.blankets(0), 5108, 1390, (74, 8)), (M.blankets(3), 4470, 2120, (74, 8)), (goods.pot(), 5262, 1400, (26, 12)), (goods.woodpile(1), 4500, 1870, (50, 16)), (goods.woodpile(3), 5212, 2724, (50, 16)),
                        (T.cart(3), 4566, 2256, (60, 18, -14)), (T.barrow(1), 4706, 2478, (26, 9)), (T.barrow(4), 4680, 1560, (26, 9)),
                        (T.boxes(8), 5440, 2290, (24, 8)),  (goods.sacks(1), 5334, 2282, (24, 10)), (K.carrot_crate(), 5228, 2270, (28, 10)),
                        (T.cask(5), 5120, 2300, (18, 7)), (T.cask(1), 4964, 2440, (12, 7)), (T.cask(2), 4650, 2720, (22, 8)), (T.basket(1), 4908, 2280, (22, 10)), (T.basket(6), 5530, 2280, (22, 10)), (T.table(0), 4870, 2270, (22, 10)),
                        (T.bench(3, 'right'), 4690, 1870, (14, 26)), (T.bench(0, 'left'), 5470, 1990, (14, 26)), (T.bench(3, 'down'), 4860, 1410, (32, 8)),
                        (T.bench(0, 'down'), 5230, 1600, (32, 8)), (T.signpost(2), 5600, 2090, (8, 6)), (T.signpost(1), 4700, 2120, (8, 6)), (T.luggage(1), 5270, 1470, (20, 8)) if hasattr(T, 'luggage') else (T.boxes(3), 5270, 1470, (20, 8))):
        stand(im, x, y, b, form='flat' if im.what in ('washing', 'rack') else 10)
    shore = 3700 + int(np.nonzero(L.water[2206, 3700:4300])[0].max())                 # a boat pulled up on the bank (it had lain in a meadow, a long way from the river)
    L.clear(shore + 44, 2196, 124, 84)
    put(goods.boat(1, False), shore + 44, 2212, (60, 16), form=10)
    burns = []
    for x, y in ((4870, 2110), (5370, 2090), (5010, 2190), (5240, 2190), (5480, 2110), (4680, 2110), (4540, 2050), (4690, 1780), (4690, 1900), (4700, 1630), (4690, 1480), (4800, 1470), (4960, 1390), (5260, 1420), 
                 (4590, 2330), (4760, 2490), (4980, 2470), (5140, 2400), (5240, 2540), (5400, 2480), (5570, 2370), (5230, 2640), (4900, 2760), (5110, 2780), (4880, 1290)):
        at = room.near(x, y, 8, 6, high=70, along=y > 1480)
        if at and all(math.dist(at, q) > 84 for q in burns):
            lamp(L, *at, left=at[0] > x + 6 or x in (5370, 5240, 5480, 5260, 5570))
            burns.append(at)
    for x, left in ((5030, False), (5210, True)):                                     # on both sides of the hall's yard
        lamp(L, x, 1850, left)
    pen(L, 4690, 2336, 4788, 2404, 4738, 50) if False else None
    for x, y, i in ((4480, 1780, 0), (5560, 1960, 1), (5440, 2560, 0), (4900, 2660, 1), (5060, 1480, 0)):
        hang(L, inside, 'washing' if i else 'washing-2', x, y, 92, 46)
    for q in folk():                                                                # nothing grows before those who live there
        L.shown += [(x, y + 2, 20, 34) for x, y, *_ in ([q['pos']] if 'pos' in q else q['stops'])]
    dress(L, inside, (4180, 1180, 5700, 2840))


def lamp(L, x, y, left=False):
    """Their lantern: a carved post with an arm, its end a head. At night its pool lies right under the light."""
    i = int(x) // 7 % 5
    L.put(M.lamp(i + 5 * left), x + (-8 if left else 8), y, (6, 4), lit=M.GLOWS)
    L.lamp(x + (-16 if left else 16), y - 2, 98, '#ffcc8c', up=42)


def dress(L, inside, box):
    """Trees, bushes and flowers wherever the village leaves room: never over a door, a way or anything that was put there by hand."""
    x0, y0, x1, y1 = box
    town = np.s_[y0:y1, x0:x1]
    full = L.water | L.solid | L.face | ~inside
    full[town] |= ndimage.binary_dilation((L.road | L.cobble)[town], iterations=13) | L.planted[town]
    for q in L.props:
        w, h = q['im'].size
        x, y = q['pos'][0] + w // 2, q['base']
        if inside[min(L.h - 1, max(0, y - 6)), min(L.w - 1, max(0, x))]:
            full[max(0, y - h):y + 10, max(0, x - w // 2 - 3):x + w // 2 + 3] = True
    for q in L.moving:
        x, y = q['at']
        full[max(0, y - 40):y + 8, max(0, x - 40):x + 40] = True
    for a, b, c, d in L.hung:
        full[b:d + 34, a - 6:c + 6] = True
    for x, y, w, h in L.blocks + L.thin:
        full[max(0, y - 4):y + h + 4, max(0, x - 4):x + w + 4] = True
    for x, base in L.homes:
        full[base:base + 40, x - 18:x + 18] = True

    def scatter(kinds, n, wide, high, block, seed, where=True):
        ys, xs = np.nonzero(~full & where)
        r, got = np.random.default_rng(seed), 0
        for i in r.integers(0, len(ys), 9000):
            x, y = int(xs[i]), int(ys[i])
            if got >= n:
                break
            if not full[max(0, y - high):y + 4, x - wide:x + wide].any() and not L.hides(kinds[got % len(kinds)], x, y):
                L.put(kinds[got % len(kinds)], x, y, block)
                full[max(0, y - high):y + 6, x - wide - 4:x + wide + 4] = True
                got += 1
    scatter([BIRCH[0], BROAD[0], RUSSET[0], BROAD[2], BIRCH[1], FIR[1], RUSSET[1]], 20, 19, 84, (18, 11), 5)
    at, by = np.zeros_like(full), np.zeros_like(full)
    for x, y, w, h in L.blocks:
        at[max(0, y):y + h, max(0, x):x + w] = True
    by[town] = ndimage.distance_transform_edt(~(at | L.face | L.solid)[town], (1.5, 1)) < 34
    scatter(BUSH + [GORSE[0]] + DARK_BUSH[:1], 30, 17, 20, (34, 13), 6, by)
    scatter([k[0] for k in KINDS], 150, 7, 10, None, 7)
    scatter(TUFT[:2] + FERN[2:], 110, 8, 10, None, 8)


def warren(L):
    """Where the foxes live: a row of small gables before the cliff, and behind each a door that leads into the hill."""
    for i, (x, side, c) in enumerate(((4322, 1, Lo.MOSS), (4462, 0, Lo.CEDAR), (4590, -1, Lo.HEATHER), (4748, 1, Lo.SHAKES), (4884, 0, Lo.MOSS))):
        home(L, Lo.den(i + 1, c, 'fox', ('boards', 'teal boards', 'ochre boards', 'boards', 'rust boards')[i], side), x, foot_of(L, x) + 6, rock=True, garden=1)
    for im, x, y, b in ((M.totem('fox', 'fox', seed=3, wings=True), 4528, 1196, (18, 12)), (T.cask(1), 4392, 1150, (12, 7)), (T.boxes(5), 4654, 1146, (20, 8)), (T.basket(6), 4520, 1150, (22, 10)), (goods.sacks(1), 4690, 1110, (24, 10)), (K.carrot_crate(), 4946, 1108, (28, 10)),
                        (T.bench(0, 'up'), 4660, 1290, (32, 8)), (M.blankets(2), 4256, 1216, (74, 8))):
        L.put(im, *beside(L, x, y, *b), b, form='flat' if im.what in ('washing', 'rack') else 10)
    L.move('kite-blue', 4590, 1342)
    for x, y in ((4400, 1186), (4700, 1196), (4950, 1160), (4330, 1420)):
        lamp(L, *beside(L, x, y, 8, 6))


def shells(L):
    """The tortoise-folk by their lake: they roof their houses with the shells of their dead, and are in no hurry."""
    l = Lo.shellhouse
    for q, x, y in ((l(31), 1268, 1776), (l(32, 42, 60, 46, 'logs'), 1012, 1712), (l(33, 50, 64, 54, 'field'), 1462, 1806), (l(34, 54, 66, 58, 'logs'), 826, 1796), (l(35, 40, 60, 44), 1400, 2156)):
        home(L, q, x, y, garden=2, paved=False)
    for im, x, y, b in ((K.fish_rack(), 1060, 1960, (60, 10)), (K.fish_rack(1), 960, 1960, (60, 10)), (T.basket(3), 1110, 1970, (22, 10)), (T.bench(3, 'left'), 1236, 1960, (14, 26)), (M.runestone(5, 36, 58), 1170, 1706, (26, 12)), (goods.barrel(), 1340, 1830, (12, 7)),
                        (goods.tub(1), 930, 1846, (32, 13)), (T.barrow(4), 1510, 1846, (26, 9)), (M.totem('tortoise', 'tortoise', seed=8), 1080, 1790, (20, 12)), (M.blankets(1), 1330, 1950, (74, 8))):
        L.put(im, *beside(L, x, y, *b), b, form='flat' if im.what == 'rack' else 10)
    for x, y in ((1180, 1870), (1040, 1830), (1290, 1900), (1206, 1986), (900, 1920)):
        lamp(L, *beside(L, x, y, 8, 6))
    L.put(K.stone_shell(7, 62), 716, 2200, (52, 18))                                # on the island lies the first of them
    for i, (n, x, y) in enumerate((('Willow1', 620, 2196), ('Willow2', 1560, 2056), ('Willow3', 1010, 1990), ('Willow1', 400, 2130))):
        L.put(named('tree', P.muted(vendor('forest-objects', 'PNG', 'Assets_no_shadow', n + '.png'))), x, y, {'Willow1': (22, 12, 4), 'Willow2': (20, 11), 'Willow3': (18, 10, -2)}[n])


def farm(L, rng):
    """The bears' farm, above the rows: its yard, bees, and what the rows gave."""
    for im, x, y, b in ((M.skeps(), 4566, 2692, (86, 16)), (T.barrow(4), 4340, 2472, (26, 9)), (K.carrot_crate(1), 4318, 2460, (28, 10)), (K.carrot_crate(2), 4530, 2540, (28, 10)), (T.cart(6), 4150, 2520, (60, 18, -14)),
                        (T.well(0), 4330, 2400, (24, 12)), (goods.sacks(2), 4140, 2470, (24, 10)), (T.long_table(0), 4480, 2566, (50, 10)), (goods.hay(2), 4290, 2540, (32, 12)), (goods.hay(1), 4170, 2560, (32, 12))):
        L.put(im, *beside(L, x, y, *b[:2]), b, form='round' if im.what in ('well', 'barrel') else 10)
    for x, y in ((4344, 2460), (4572, 2446)):                                       # one between barn and house, one at the corner to the village
        lamp(L, x, y)


FENCE, HOLES = 5904, 6050                                                       # where the border runs, and where it ran


def border(L):
    """The fence as it stands, and a hundred steps to the east of it the holes where it stood before. (Three of its posts stood in them again, one behind the other with a toadstool between: "Bugs".)"""
    line = lambda y: FENCE + 21 * math.sin(y * 0.0151) + 9 * math.sin(y * 0.034 + 1)                    # it winds, as the land lies
    for y0, y1 in ((1440, 1900), (2104, 2300), (2404, 2700), (2780, 2890)):
        for y in range(y0, y1, 40):
            x, back = round(line(y)), round(line(y - 40))
            if not (L.road | L.water | L.face | L.cobble)[y - 36:y + 6, min(x, back) - 10:max(x, back) + 10].any():
                L.put(M.paling(back - x, y // 40, y > y0), x, y, (12 + abs(back - x), 40, (back - x) // 2) if y > y0 else (12, 10), form='flat')
                L.clear(x, y + 14, 56, 74)                                          # (no tree grows into the fence)
    at = beside(L, FENCE, 1910, 20, 12)                                             # the way through: a high post on the far side, a low one before the road
    L.put(M.totem('wolf', 'wolf', wings=True), *at, (20, 12))
    L.move('banner-paw', at[0] - 36, at[1] - 2, block=(6, 4))
    L.put(M.totem('wolf', seed=1), *beside(L, FENCE, 2078, 20, 12), (20, 12))
    for i, y in enumerate(range(1430, 2870, 46)):
        x = HOLES + round(7 * math.sin(y * 0.021))
        here = np.s_[y - 10:y + 10, x - 14:x + 14]
        if not (L.road | L.water | L.face | L.soil | L.stairs)[here].any():
            L.stamp(K.old_hole(i), x - 12, y - 8)
            L.free[y - 14:y + 14, x - 20:x + 20] = True                                  # (nothing grows in them: one is to see what they are)
    for i, (x, y) in enumerate(((5976, 1860), (5990, 2110), (5980, 2460))):
        L.put(K.heaped_posts(i), *beside(L, x, y, 62, 18), (62, 18), form=10)
    L.put(T.barrow(0), *beside(L, 6090, 2060, 26, 9), (26, 9), form=10)
    L.put(T.signpost(0), *beside(L, 6084, 1870, 8, 6), (8, 6))
    for x, y in ((5850, 1950), (5960, 2030), (5740, 2030), (6060, 1870)):
        lamp(L, *beside(L, x, y, 8, 6))


def briarfield(L, rng):
    """The farm village on a height of its own, on the wrong side of two lines. Its doors are shut, its windows are dark. In one of them stands a candle."""
    dark = ((Q.cot(61, MOSSY, 118, 'grey'), 5636, 316), (Q.wing(62, GREY, 150, 'cobble', 'cream', -1), 6046, 648), (Q.hut(63, GREY, 66, 'planks'), 5530, 570), (Q.cot(64, GREY, 112, 'cobble', False), 5876, 548),
            (Q.barn(65, GREY, 138, 'grey'), 5946, 806))
    for h, x, y in dark:
        home(L, h, x, y, lit=None, lamp=False, paved=False)
    h = Q.long(66, MOSSY, 226, 'planks', 34, 3)                                      # Wren's people
    home(L, h, 5950, 316, lit=one_window, lamp=False, paved=False)
    L.lamp(5950, 320, 74, '#ffcc8c', strong=0.5)
    wx, wy = WELL
    L.put(T.well(1), wx, wy, (24, 12))
    for n, (x, y, w, h) in enumerate(((5560, 96, 176, 80), (5800, 84, 144, 80))):                                             # what stood there in the field nobody has brought in
        L.field(x, y, w, h)
        rail(L, x - 20, x + w + 12, y - 14)
        for j in range(y + 14, y + h + 1, 16):
            for i in range(x + 10, x + w - 6, 13):
                if rng.random() < 0.62:
                    L.put(WHEAT[i % 2], i + int(rng.integers(-2, 3)), j, None)
    for im, x, y, b in ((T.barrow(0), 5740, 300, (26, 9)), (goods.sacks(), 5730, 610, (24, 10)), (T.cask(1), 5890, 296, (12, 7)), (goods.hay(3), 5950, 630, (32, 12)), (goods.hay(1), 5774, 640, (32, 12)), (goods.crates(), 5620, 470, (20, 8)), (named('stump', P.HOME(165, 635, 202, 663)), 5930, 500, (24, 10)),
                        (T.bench(0), 5700, 390, (32, 8))):
        L.put(im, *beside(L, x, y, *b), b, form='round' if im.what in ('well', 'barrel') else 10)
    for i, (x, y) in enumerate(((5876, 190), (5770, 280), (5900, 390))):           # its lamps are out
        L.put(P.lamp_post(), *beside(L, x, y, 8, 6), (6, 4))


def shrine(L):
    """The Shrine of Dawn: stones along the way from the east, the gate with the sun in it, and before it the pool."""
    x, y = POOL
    steps = K.shrine_steps(188)
    L.stamp(steps, x - 94, y - 126)
    L.put(K.shrine(), x, y - 92, None, lit=K.SUN, form=16)
    for s in (-1, 1):
        L.footing('shrine', x + s * 54, y - 92, 30, 14)
    L.lamp(x, y - 80, 130, '#ffdc9a', 104, 0.6)
    rim = K.pool_rim(92, 44, 15)
    L.stamp(rim, x - rim.width // 2, y - rim.height // 2 + 1)
    for i, (dx, dy, w, h) in enumerate(((430, 236, 28, 62), (392, 100, 26, 54), (262, 48, 30, 66), (-170, 156, 28, 58), (-196, -10, 30, 62), (196, -20, 30, 64))):
        L.put(F.menhir(80 + i, w, h, K.ROCK, rune='#ffdc8c' if i % 3 == 0 else None), x + dx, y + dy, (22, 12))
    for i, (dx, dy) in enumerate(((-118, 20), (-104, 44), (116, 24), (100, 46))):
        L.put(K.candle(6 + i % 3), x + dx, y + dy, None, lit=K.SUN)
        L.lamp(x + dx, y + dy, 40, '#ffd890', 10, 0.5)
    for i, (dx, dy) in enumerate(((-240, 60), (-250, -60), (250, -90), (-130, -130), (140, -130))):
        L.put((BUSH[0], GORSE[0], GORSE[1], DARK_BUSH[0], BUSH[2])[i], x + dx, y + dy, (34, 13))
    L.clear(x, y, 330, 190)


def hearth(L):
    """The Hearth on the highest hill. Its wood is laid. All the light it has are the candles that people put on its steps."""
    x, y = HEARTH
    L.stamp(K.dais(), x - 150, y - 64)
    L.put(K.hearth(), x, y + 24, (122, 44), form='round')
    for i, (s, dx, dy, kind) in enumerate(((-1, 92, -30, 'bear'), (1, 92, -30, 'tortoise'), (-1, 130, 34, 'wolf'), (1, 130, 34, 'fox'))):
        L.put(K.standing_stone(34, 74, 60 + i, kind), x + s * dx, y + dy, (26, 12))
    for i, (dx, dy) in enumerate(((-52, 44), (-36, 52), (-14, 47), (30, 53), (50, 45), (62, 52), (-70, 50))):
        L.put(K.candle(6 + i * 3 % 4), x + dx, y + dy, None, lit=K.SUN)
    L.lamp(x - 30, y + 48, 92, '#ffd890', 10, 0.55)
    L.lamp(x + 46, y + 48, 92, '#ffd890', 10, 0.55)
    for i, (dx, dy) in enumerate(((-150, 80), (150, 84), (-170, -10), (170, -6))):
        L.move('banner-paw', x + dx, y + dy, block=(6, 4))
    for dx, dy in ((-206, 60), (210, 56)):
        L.put(goods.woodpile(dx % 5), x + dx, y + dy, (51, 20), form=18)
    L.clear(x, y, 290, 170)


def bramble(L):
    """What looks like a hill beside the road. Somebody has lit a fire there and drawn six circles in the dirt."""
    x, y = BRAMBLE
    L.move('bramble', x, y)
    L.footing('bramble', x + 8, y - 2, 142, 44)
    still = K.bramble(1)[0]
    L.casts.append({'im': still, 'pos': [x - still.width // 2, y - still.getbbox()[3]], 'base': y, 'sun': True,
                    'form': (30, tuple((14, round(66 * math.sqrt(max(0.05, 1 - (z / 112) ** 2))), None, z, z + 14) for z in range(0, 100, 14)) + ((-62, 20, None, 0, 24),))})          # his shell, and his head beside it
    L.spread(x - 90, y + 62, 92, 34)
    L.move('campfire', x - 96, y + 56, block=(18, 8))
    L.lamp(x - 96, y + 52, 128, '#ffc070', 12, 0.8)
    for i in range(6):
        im = K.circle(i == 2)
        L.stamp(im, x - 44 + (i % 3) * 27 + (i // 3) * 8, y + 40 + (i // 3) * 19)
    put = L.put
    put(goods.log(1), x - 150, y + 52, (38, 10), form=8)
    put(goods.log(0), x - 104, y + 92, (38, 10), form=8)
    L.shown.append((x, y + 2, 170, 100))
    L.clear(x, y, 200, 130)


# ---- what grows there

fo = lambda pack, *p: P.muted(vendor(pack, 'PNG', *p))
RUSSET = [named('tree', fo('trees', 'Assets_separately', 'Trees', f'Autumn_tree{i}.png')) for i in (1, 2, 3)]
MOSS = [named('tree', fo('trees', 'Assets_separately', 'Trees', f'Moss_tree{i}.png')) for i in (1, 2, 3)]
BIRCH = [F.slim(i, F.GOLD) for i in (14, 15)]
GORSE = [K.berry_bush(51, None, 1.0, 46, K.GORSE), K.berry_bush(52, None, 0.86, 38, K.GORSE), K.berry_bush(53, None, 0.72, 28, K.GORSE)]
WHEAT = [F.tuft(61, F.GOLD, 8, 13), F.tuft(62, F.GOLD, 7, 11)]


def nature(L, rng, group):
    """Firs and golden birches in the heights, oaks with russet among them in the valley, moss-hung old trees round the stags, willows by the lake, young birches by the village; gorse along the woods. The trees stand in
    groups (`group`, from lay.groves), close together, and between them lies open land to run on (maps/wickhaven.py, nature)."""
    near = noise((H // 8, W // 8), 9, 78 + L.seed)
    at = lambda n, x, y: n[min(H // 8 - 1, max(0, int(y) // 8)), min(W // 8 - 1, max(0, int(x) // 8))]
    dark = lambda x, y: L.grove[min(H - 1, max(0, int(y))), min(W - 1, max(0, int(x)))]
    grown = lambda x, y: L.tall[min(L.tall.shape[0] - 1, max(0, int(y) // 8)), min(L.tall.shape[1] - 1, max(0, int(x) // 12))] > 0      # (the tall grass)
    L.show_all()
    room, taken = L.room(), {}
    west = lambda x, y: x < 1400 and y < 1500
    high = lambda x, y: y < 880 and not west(x, y)
    lake = lambda x, y: x < 1660 and y > 1900
    east = lambda x, y: x > 4080 and y > 900
    rest = lambda x, y: not (west(x, y) or high(x, y) or lake(x, y) or east(x, y))

    def stand(where):                                                              # how likely a tree is: sure in the middle of a group, none far from it
        return lambda x, y: 0 if not dark(x, y) or not where(x, y) else 0.96 if at(group, x, y) > 0.63 else 0.012
    wood = lambda f, kinds, gap, s, **k: L.wood(f, kinds, gap, room, taken=taken, seed=s, **k)
    close = dict(off=20, stray=0.28)
    kinds = ((west, [(t, 3) for t in NIGHT] + [(t, 2.4) for t in MOSS] + [(FIR[0], 1.4), (BIRCH[1], 0.5)]), (high, [(t, 3) for t in FIR] + [(t, 1.7) for t in BIRCH] + [(SLIM[0], 0.8)]),
             (lake, [(t, 2.4) for t in BROAD] + [(t, 1.6) for t in MOSS] + [(SLIM[1], 1), (BIRCH[0], 0.5)]), (east, [(t, 2.6) for t in SLIM] + [(t, 1.6) for t in BIRCH] + [(BROAD[2], 1.4), (RUSSET[0], 0.5)]),
             (rest, [(t, 3) for t in BROAD] + [(t, 1.2) for t in SLIM] + [(t, 0.9) for t in RUSSET] + [(t, 0.8) for t in BIRCH] + [(MOSS[0], 0.5)]))
    trees = sum(wood(stand(f), k, 48, 1 + i, **close) for i, (f, k) in enumerate(kinds)) + wood(lambda x, y: 0.012 if not dark(x, y) else 0, kinds[3][1], 70, 9, off=30)
    fill = {}
    for q in L.props:                                                              # nothing small grows into a trunk
        if q.get('tree'):
            fill.setdefault((int(q['pos'][0] + q['im'].width / 2) // 32, q['base'] // 32), []).append((q['pos'][0] + q['im'].width / 2, q['base']))
    floor = [(FERN[0], 1), (FERN[1], 1), (F.twig(1), 0.6), (F.twig(2), 0.6), (F.stump(1), 0.25), (GORSE[2], 0.4), (named('mushroom', trim(P.HOME(69, 595, 93, 620))), 0.25)]
    print(f'  {trees} trees,', undergrowth(L, rng, group, near, fill, room, floor, blooms=[[q for q in k] for k in KINDS], much=lambda x, y: 0.82 if east(x, y) else 0.87,
                                            bare=[(POOL[0] - 120, POOL[1] - 70, POOL[0] + 120, POOL[1] + 70)]))          # (nothing grows in the Shrine's pool: one sees oneself in it)


# ---- those who live there

def beasts():
    """[kind, x, y, how far it strays]"""
    got = [dict(kind=k, at=[x, y], r=r) for k, x, y, r in (('sheep', 4900, 1540, 40), ('sheep', 5400, 1560, 40), ('sheep', 5560, 1880, 40), ('hen', 4560, 2260, 30), ('hen', 5230, 2560, 30), ('rooster', 4900, 2640, 30), ('chick', 5250, 2570, 20), ('cat-white', 5270, 2060, 0), ('cat-dark', 4690, 2540, 0),
                                                           ('hen', 5400, 2640, 30), ('chick', 5416, 2652, 20), ('chick', 5388, 2656, 20), ('cat-red', 4610, 1900, 0), ('cat-white', 4864, 1462, 0), ('sheep', 5080, 1590, 40))]
    got += [dict(kind=k, at=[x, y], r=r) for k, x, y, r in (('sheep', 4690, 1340, 40), ('sheep', 1660, 1880, 40), ('sheep', 1620, 1830, 40), ('rooster', 4360, 2560, 30), ('hen', 4400, 2580, 30), ('hen', 4300, 2590, 30), ('hen', 4480, 2570, 30), ('chick', 4380, 2590, 20),
                                                            ('chick', 4410, 2596, 20), ('cat-red', 1290, 1820, 0), ('cat-red', 5810, 470, 0))]
    for x, y, n in ((5180, 2160, 5), (4760, 2180, 4), (3170, 320, 4), (1110, 560, 5), (5000, 2210, 5), (5430, 2190, 4), (5130, 1452, 4), (4900, 2510, 4), (5120, 1850, 3)):
        got += [dict(kind='dove', at=[x + int(26 * math.sin(i * 2.4)), y + int(15 * math.cos(i * 2.4))], r=12) for i in range(n)]
    got += [dict(kind='duck', at=[x, y], r=r, swims=True) for x, y, r in ((4010, 1500, 20), (4040, 2000, 20), (3300, 2200, 20), (900, 2160, 60), (1000, 2280, 60), (560, 2300, 60), (480, 2200, 50), (3840, 220, 50), (4590, 1332, 16), (3980, 2642, 16))]
    got += [dict(kind='butterfly-' + c, at=[x, y], r=40) for c, x, y in (('gold', 5440, 2120), ('blue', 5020, 1850), ('gold', 2560, 1720), ('gold', 4240, 1330), ('blue', 1250, 1830), ('gold', 4640, 2480), ('blue', 1230, 470), ('blue', 5600, 1300), ('gold', 5680, 1720), ('gold', 4940, 1580), ('blue', 5320, 1580), ('gold', 5100, 2650), ('blue', 4700, 2280))]
    at = {g[0]: g for g in GROUNDS}                                                  # crows circle over a camp: one sees them from afar
    for n, many in (('The Straw King', 3), ('Kite Hill', 3), ('The Fallen Giant', 2)):
        got += [dict(kind='crow', at=[at[n][1] + i * 26 - 20, at[n][2] - 10 + i * 14], r=56 + i * 17) for i in range(many)]
    for q in got:                                                                    # who sleeps at night, who minds the rain
        if not q['kind'].startswith(('cat', 'duck', 'sheep')):
            q['when'] = ['day', 'afternoon']
        if q['kind'].startswith('butterfly'):
            q['dry'] = True
    return got


DAY, NOON, EVE = 'day', 'afternoon', 'night'


def folk():
    """Who does what, by the hours; and what they say to Lio. They are slow to trust a human, and dry about it."""
    p = lambda who, stops, says, when=None, speed=28, dry=False: dict(sheet=f'npc/mossback/{who}.png', stops=stops, says=says, speed=speed, **({'when': when} if when else {}), **({'dry': True} if dry else {}))

    def still(who, x, y, way, says, **k):
        q = p(who, None, says, **k)
        del q['stops'], q['speed']
        return {**q, 'pos': [x, y], 'dir': way}
    light = [DAY, NOON]
    return [
        # at the border
        still('ashfang', 5990, 1880, 'right', ['One post. Don\'t get excited.', 'Humans signed a treaty with us once. Then they moved the fence.'], when=light),
        p('garrow', [[5966, 1876, 9000, 'up'], [6030, 1830, 9000, 'right'], [5970, 2040, 7000, 'down']], ['Forty posts. I have done three.', 'The holes remember. I only bring the posts.'], light, 24),
        still('bracken', 5862, 1932, 'right', ['Human. Walk slowly. Hands where I can see them.', 'You may pass. Nobody said welcome.']),
        still('senna', 5862, 2072, 'right', ['Shadows took the strip between the lines.', 'Nobody\'s land, they thought. They were nearly right.']),
        still('rowan', 4312, 1964, 'left', ['Behind me, soup and songs. Before me, neither.', 'The drums on the ridge don\'t sleep. So I don\'t.']),     # at the western gate, day and night
        # the village
        still('ashfang', 5160, 2026, 'down', ['Sit. The fire asks nobody where he comes from.', 'The Hearth was warm when I was a pup.'], when=[EVE]),
        p('tarn', [[4976, 2082, 16000, 'right'], [4960, 2146, 9000, 'right']], ['I knew a Keeper. He was taller.', 'My bones say rain. My bones always say rain.'], light, 16),
        still('tarn', 4996, 2124, 'right', ['Listen. That is the river, and that is the wind.'], when=[EVE]),
        p('nettle', [[*front('nettle'), 12000, 'down'], [4560, 2110, 9000, 'up'], [*front('felt', 30, 24), 12000, 'down']], ['Felt keeps the rain out. And the questions.', 'They have my yard now. And my good blue.'], light, 24, True),
        still('fox-trader', 5142, 2300, 'down', ['All for sale! Except the hill.', 'Human coins? Pretty. What do they do?'], when=light),
        p('juniper', [[*front('healer'), 9000, 'down'], [5100, 2190, 6000, 'up'], [5220, 2290, 9000, 'down']], ['Somebody took my table. The whole table!', 'Bitterroot soup. It is better than it sounds.'], light, 30),
        p('wolf-villager', [[*front('carver'), 9000, 'down'], [5240, 2330, 7000, 'up'], [5400, 2190, 6000, 'down']], ['Mossberries. Take one. One.', 'You smell of bread and lamp oil.'], light),
        p('hazel', [[*front('honey'), 8000, 'down'], [4880, 2200, 6000, 'left'], [5030, 2310, 9000, 'right']], ['You are thin. Humans are all so thin.', 'Bumble! Not in the river!'], light, 24),
        p('bumble', [[5180, 2390, 2500, 'down'], [5060, 2200, 1500, 'up'], [5290, 2180, 2500, 'right'], [4900, 2180, 1500, 'left']], ['I\'m a boulder. You can\'t move me.', 'Grrr! Were you scared? Say yes.'], light, 56, True),
        p('hazel', [[*front('honey'), 30000, 'down'], [5070, 2156, 20000, 'up']], ['He only sleeps when he is told not to.'], [EVE], 20),
        still('juniper', 5206, 2084, 'left', ['Second helpings are for those who ask twice.'], when=[EVE]),
        # the market: whose stall it is stands before it
        still('thistle', 5094, 2306, 'down', ['Roots. Good for the eyes. Ask me how I saw you coming.', 'Pull your own? Then mind the ones that bite.'], when=light),
        still('orsa', 5006, 2302, 'down', ['Wool. It itches until you need it.', 'Red is for the Hearth. Blue is for nobody yet.'], when=light),
        still('willa', 4762, 2342, 'down', ['Ring a tree with these and it hears you.', 'No, not those. Those are for the healer.'], when=light),
        p('minnow', [[5266, 2314, 5000, 'right'], [4712, 2156, 900, 'left'], [4066, 2240, 9000, 'left']], ['Fish! Fresh! Mind, it is still looking at you!', 'Father catches. I run. That is the deal.'], light, 58),
        # the turf row and the houses in the south
        p('clover', [[*front('row'), 9000, 'down'], [4682, 2448, 7000, 'up'], [4704, 2808, 15000, 'up']], ['Five of mine, seven of hers. I wash for the whole hill.', 'If it rains on my sheets, I blame the human.'], light, 26),
        still('thistle', *front('row', 34), 'down', ['Shh. All five asleep. Do you know how rare that is?'], when=[EVE]),
        p('skip', [[4760, 2502, 900, 'left'], [4984, 2520, 1200, 'right'], [5190, 2440, 900, 'up'], [5184, 2610, 1400, 'down']], ['One ear is enough when you are this fast!', 'Bumble is a boulder. I can jump boulders.'], light, 70, True),
        p('tibb', [[5176, 2790, 9000, 'right'], [*front('long', 44), 8000, 'up'], [*front('bears', -40), 8000, 'up']], ['Bark side up. Bark side UP.', 'A cold winter is coming. They are all cold winters.'], light, 24),
        p('russet', [[*front('kites'), 12000, 'down'], [5604, 2366, 7000, 'up'], [5390, 2506, 7000, 'right']], ['A kite is a letter to the wind. Mine are mostly complaints.', 'The crows took the big one. I want it back.'], light, 26),
        # the street of the tents, and the gardens behind the hall
        p('brock', [[4950, 1462, 14000, 'down'], [5250, 1460, 14000, 'down'], [4708, 1604, 9000, 'right']], ['Step on the stone, not on the moss. The moss was first.', 'Your town glues its stones. Ours like each other.'], light, 20),
        p('lark', [[*front('tent2'), 10000, 'down'], [5050, 1456, 7000, 'left'], [5340, 1446, 8000, 'left']], ['I am learning a song. It has no end yet.', 'They sang the Hearth awake, once. Nobody knows the tune.'], light, 28),
        p('fern', [[4952, 1640, 5000, 'up'], [5010, 1640, 3000, 'right'], [5262, 1656, 5000, 'up'], [5120, 1566, 2500, 'down']], ['I counted the blue ones. There are many.', 'Do you have flowers in your town? Real ones?'], light, 40, True),
        still('basil', 5192, 1570, 'right', ['This bench and I have an agreement.', 'I was here before the hall. So was the bench.']),
        # the knoll
        p('ulric', [[*front('guests'), 11000, 'down'], [5206, 1858, 9000, 'down'], [5036, 1858, 7000, 'down']], ['The drums on the ridge are out of time. It hurts.', 'Tonight, at the fire. Bring your own ears.'], light, 24),
        p('maple', [[5120, 1880, 1500, 'down'], [5172, 2012, 1200, 'left'], [4984, 1852, 1600, 'right'], [5068, 2010, 1200, 'right']], ['I can go down the stairs in three jumps. Look!', 'Are you a hero? You are quite small for one.'], light, 54, True),
        # when the lamps are lit: a drum, a song, and somebody who watches over them all
        still('ulric', 5040, 2112, 'right', ['Sit. Clap if you must. Softly.'], when=[EVE]),
        still('lark', 5174, 2120, 'left', ['This one is about a river that turned round.', 'You may hum. Humans hum, I have heard.'], when=[EVE]),
        still('brock', 5122, 2168, 'up', ['Forty stones today. My back counted each one.'], when=[EVE]),
        p('vesper', [[5610, 2110, 6000, 'right'], [5232, 2490, 5000, 'down'], [4690, 2504, 5000, 'left'], [4660, 1700, 6000, 'up'], [5090, 1456, 6000, 'down']], ['All doors shut, all windows warm. Good.', 'I carry it low. The Night likes to look one in the eye.'], [EVE], 30),
        # by the river
        still('otto', 4030, 2122, 'left', ['Shh. You are scaring my supper.', 'The boat is not for hire. It is for sitting in.']),
        # the warren
        still('fox-kit', 4500, 1180, 'down', ['Is that the human who\'s gonna steal our hill?', 'He doesn\'t look like he could carry it.'], when=light),
        p('dart', [[4560, 1236, 900, 'left'], [4370, 1240, 800, 'up'], [4440, 1330, 900, 'right'], [4640, 1260, 1400, 'left']], ['You can\'t catch me! Nobody can!', 'I have six brothers and sisters. I lose them all the time.'], light, 72, True),
        p('wink', [[4580, 1250, 1000, 'left'], [4390, 1256, 900, 'up'], [4460, 1344, 900, 'right'], [4660, 1270, 1500, 'left']], ['...Okay, that\'s fine.', 'The kites up there are ours. The crows said no.'], light, 68, True),
        p('sorrel', [[4790, 1196, 9000, 'down'], [4650, 1206, 7000, 'left'], [4890, 1190, 8000, 'down']], ['Seven kits. You see two. That is the trouble.', 'Wipe your feet. We live here.'], light, 24),
        still('sorrel', 4620, 1196, 'down', ['Five... six... seven. All in. Good night, human.'], when=[EVE]),
        p('fox-scout', [[4330, 1440, 8000, 'down'], [4400, 1260, 6000, 'up'], [4760, 1470, 9000, 'right']], ['I saw you at the fence. I saw you before the fence.', 'Boots on the ridge. Not paws. Boots.'], None, 40),
        # the farm
        p('bear-farmer', [[*front('farm'), 9000, 'down'], [4250, 2530, 12000, 'down'], [4410, 2556, 9000, 'down']], ['That thing\'s eaten three farms.', 'Carrots don\'t grow back overnight. I checked.'], light, 22),
        still('burr', 4642, 2568, 'left', ['The bees are cross. So would I be.', 'Slimes in the honey. Slimes! In the honey!'], when=light),
        still('bear-farmer', *front('farm', 30), 'down', ['Shh. I am guarding the last row.'], when=[EVE]),
        # by the lake
        still('tortoise-elder', 1130, 1900, 'down', ['You run a lot, young one.', 'What is the hurry? The night is long. It says so itself.']),
        p('mallow', [[1264, 1796, 26000, 'down'], [1180, 1880, 30000, 'down']], ['We walked here from the sea. It took my mother\'s whole life.', 'Sit. The lake does the talking.'], light, 10),
        still('pebble', 1060, 1846, 'right', ['I\'m going to be three hundred.', 'Bramble blinked yesterday. I saw it. I waited all day.'], when=light),
        still('fennel', 1160, 2090, 'down', ['Nothing yet. Since spring.', 'The weir was mine. They eat well there now.'])]


TALKERS = {'fox-trader', 'bracken', 'senna', 'rowan', 'thistle', 'orsa', 'willa', 'lark', 'ulric', 'brock', 'juniper', 'ashfang', 'hazel'}
