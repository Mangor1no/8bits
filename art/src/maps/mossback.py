"""Mossback Hills (chapters 4 to 6), the land of the beastkin: 6144 x 2880, like Wickhaven.

One comes in from the east, over a border that has been moved: first the line of holes where its posts stood by treaty, then, fifty steps further in, the fence as it stands now. Behind it the
land is theirs. The river runs through all of it, from the tarn on the ridge over its fall, round the tribes' camp and down to the lake in the south-west. Mossback camp lies in its bend, the chief's hall on
a knoll over the fire. Beside it sleeps a hill that is no hill. North-east is the foxes' warren, their doors in the cliff; south the bears' farm; by the lake, under shells, live the tortoise-folk.
The land rises northwards: the ridge, and on it the highest hill of all with the Hearth, which is cold; in the north-west, on a terrace of its own, the Shrine of Dawn with its pool. And this side of
the border, in the south-east, Briarfield: doors shut, windows dark, but for one candle.

How it is laid out, we looked up in the maps of Ridgeside Village and the Highlands (mods of Stardew Valley; looked at, nothing copied): the river as its backbone, many short ledges instead of few long
cliffs, paths that fork and widen."""
import functools
import math

import numpy as np
from scipy import ndimage

from maps import camps, mosscamps
from maps import flora as F
from maps import goods
from maps import ground as G
from maps import houses as Q
from maps import mosskit as K
from maps import pieces as P
from maps.kit import Land, bake, named, trim, vendor
from maps.lay import (BLOOMS, BROAD, BUSH, DARK_BUSH, DOOR, FERN, FIR, LANE, NIGHT, ROAD, SLIM, STREET, TRAIL, TUFT, Room, beside, bridge, grow, hang, hill_starts, marks, meadows, one_window, pen, people, pier,
                      posts_, rail)

W, H = 6144, 2880

# hunting grounds: name, x, y, half its width, the shadows' level, who, how many of them at once
GROUNDS = [
    ('The Stolen Strip', 5410, 1440, 250, 8, ['dusk-hare', 'gloomling'], 20),
    ('The Carrot Rows', 4230, 2566, 262, 8, ['dusk-hare', 'thorn-boar'], 22),
    ('The Crooked Fold', 4800, 1676, 248, 9, ['gloom-wolf', 'dusk-fox'], 20),
    ('The Felt Yard', 2590, 1480, 206, 9, ['gloomling', 'snuffer'], 18),
    ('The Root Cellars', 2690, 1086, 206, 10, ['silent-ghost', 'gloomling'], 18),
    ('The Peat Moor', 5020, 2656, 232, 10, ['murk-slime', 'drowned-lantern'], 20),
    ('Bramble Hollow', 4740, 2270, 226, 11, ['thorn-boar', 'bramble-snake'], 20),
    ('The Fallen Giant', 2480, 2640, 262, 11, ['bramble-snake', 'dusk-fox', 'shadow-crow'], 22),
    ('Kite Hill', 4720, 724, 246, 12, ['shadow-crow', 'thorn-archer'], 20),
    ('The Stolen Feast', 2130, 1650, 246, 12, ['gloomling', 'night-drummer', 'snuffer'], 22),
    ('The Straw King', 5530, 2690, 226, 12, ['shadow-scarecrow', 'shadow-crow'], 20),
    ('The Berry Terraces', 2200, 1262, 246, 13, ['dusk-fox', 'bramble-snake'], 20),
    ('The Honey Meadow', 1330, 2640, 262, 13, ['murk-slime', 'shadow-crow'], 22),
    ('The Weir', 1930, 2570, 236, 13, ['murk-slime', 'dusk-fox'], 20),
    ('The Carved Shells', 420, 1796, 234, 14, ['silent-ghost', 'bramble-snake'], 20),
    ('The Kilns', 5800, 480, 250, 15, ['cinder-slime', 'mine-shade', 'powder-imp'], 22),
    ('The Stag Wood', 950, 1110, 246, 16, ['rot-stag', 'rot-treant'], 18),
    ('The Moon Stones', 330, 1090, 232, 16, ['gloom-wolf', 'long-night-shade'], 20),
    ('Signal Hill', 4290, 236, 214, 17, ['thorn-archer', 'hollow-knight'], 18),
    ('The Cold Camp', 400, 336, 248, 18, ['frost-wolf', 'snow-shade'], 20),
    ('The Watch on the Ridge', 2400, 400, 266, 20, ['hollow-knight', 'night-drummer', 'thorn-archer', 'long-night-shade'], 24),
]
POSTS = [(5976, 1930), (5190, 1926), (4408, 1306), (3560, 1610), (2760, 1790), (3560, 2392), (1390, 1870), (1868, 1040), (1396, 560), (3280, 600), (5560, 700), (5900, 2290)]
CHESTS = [(6060, 1180), (6040, 120), (5500, 300), (5180, 2160), (4600, 2760), (4130, 90), (3660, 90), (2860, 120), (2100, 120), (1560, 110), (70, 640), (60, 1400), (1300, 1290), (700, 2190), (80, 2660), (880, 2770), (1640, 2160), (2960, 2830), (3060, 1250), (4960, 1290)]
SIGNS = {'The Stolen Strip': 'claw', 'The Crooked Fold': 'claw', 'The Fallen Giant': 'crow', 'Kite Hill': 'crow', 'The Straw King': 'crow', 'The Honey Meadow': 'crow', 'The Moon Stones': 'claw', 'The Cold Camp': 'claw', 'Bramble Hollow': 'claw'}
LAIRS = [('bramblebeast', 3060, 2476), ('mirror-knight', 1110, 540), ('pip', 5790, 2456)]
FIRE, BRAMBLE, HEARTH, POOL, WELL = (3440, 1664), (2600, 1776), (3170, 250), (1110, 424), (5790, 2410)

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
    hub(L, rng)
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
    L.light(46, [*[(g[1], g[2], g[3] * 1.12, g[3] * 0.78) for g in GROUNDS], *[(x, y, 180, 130) for _, x, y in LAIRS], (3400, 1680, 620, 420), (2600, 1760, 260, 130), (4640, 1210, 420, 120), (3600, 2480, 430, 260), (1120, 1800, 420, 190),
                 (5820, 2420, 330, 260), (3170, 260, 330, 210), (1200, 440, 320, 170), (5420, 2030, 260, 120), (5410, 1760, 130, 200), (5440, 2270, 130, 170), (1800, 1300, 110, 380), (1860, 300, 110, 300), (4200, 2130, 300, 130), (2960, 2330, 260, 90),
                 (4980, 1900, 220, 120), (3500, 2620, 240, 130), (700, 2560, 300, 90), (5760, 1180, 300, 130), (3600, 620, 320, 120), (5000, 260, 260, 130), (4200, 1180, 180, 170), (2300, 2060, 260, 110), (1500, 2130, 230, 80)])
    L.spots = [*(beside(L, x, y, 14, 8) for x, y in POSTS), *CHESTS]
    L.shown += [(x, y, 22, 34 if i < len(POSTS) else 20) for i, (x, y) in enumerate(L.spots)]
    wood = lambda X, Y: (X < 1380) & (Y > 860) & (Y < 1460) | (X > 2000) & (X < 4560) & (Y < 760)                        # blue-green where it is high or dark
    meadows(L, GROUNDS, LAIRS, wood, 0.545)
    marks(L, camp, SIGNS)
    nature(L, rng)
    n = len(POSTS)
    extra = {
        'region': 'mossback', 'chapters': [4, 5, 6], 'spawns': {'start': [6050, 2000], 'east': [6050, 2000], 'north': [1880, 70], 'south': [3696, 2790], 'village': [3440, 1740], 'from_arena': [3440, 1740]},
        'posts': [list(p) for p in L.spots[:n]], 'people': who, 'beasts': beasts(),
        'grounds': [{'name': g[0], 'at': [g[1], g[2]], 'r': g[3], 'level': g[4], 'kinds': g[5], 'many': g[6], 'camp': c} for g, c in zip(GROUNDS, camp)],
        'lairs': [{'boss': b, 'at': [x, y]} for b, x, y in LAIRS],
        'chests': [{'pos': [x, y]} for x, y in L.spots[n:]],
        'exits': [{'to': 'wickhaven', 'spawn': 'west', 'rect': [6134, 1945, 10, 110]}, {'to': 'frostpeak', 'spawn': 'start', 'rect': [1815, 0, 130, 10]}, {'to': 'saltmere', 'spawn': 'start', 'rect': [3630, 2870, 140, 10]}]}
    bake('mossback', 'Mossback Hills', L, {'forecast': {'day': 'clear', 'afternoon': 'rain', 'night': 'fog'}}, extra)


# ---- the ground

def terraces(L):
    """The high ground, the highest first: the Hearth's hill, the ridge, the Shrine's terrace, the warren's hill, the eastern highlands, the lower terrace in the west; then the short ledges that step down
    from them through all of the land. Their backs are level with what lies behind them."""
    L.hill([(2740, -80), (2740, 300), (2820, 390), (3000, 390), (3060, 440), (3280, 440), (3340, 390), (3500, 390), (3580, 300), (3580, -80)], 84)
    L.hill([(2060, -90), (4560, -90), (4560, 400), (4480, 470), (4180, 470), (4100, 540), (4060, 760), (3990, 820), (3620, 820), (3540, 770), (3300, 770), (3220, 830), (2900, 830), (2820, 780), (2500, 780), (2420, 850), (2160, 850), (2060, 760)], 84)
    L.hill([(-80, -80), (1660, -80), (1660, 600), (1580, 690), (1260, 690), (1180, 620), (760, 620), (680, 700), (260, 700), (180, 640), (-80, 640)], 84)
    L.hill([(4140, 420), (5060, 420), (5160, 520), (5160, 900), (5080, 990), (4700, 990), (4620, 1050), (4260, 1050), (4180, 980), (4140, 900)], 84)
    L.hill([(5420, -80), (5420, 700), (5500, 790), (5760, 790), (5840, 860), (6224, 860), (6224, -80)], 84)
    L.hill([(-80, 560), (1300, 560), (1380, 900), (1380, 1360), (1300, 1450), (900, 1450), (820, 1520), (360, 1520), (280, 1460), (-80, 1460)], 64)
    for points, face in LEDGES:
        L.hill(points, face)


KNOLL = [(3190, 1190), (3690, 1190), (3740, 1260), (3740, 1380), (3670, 1440), (3210, 1440), (3140, 1380), (3140, 1260)]
LEDGES = [(KNOLL, 50),
          ([(1960, 880), (1960, 990), (2030, 1040), (2180, 1040), (2250, 1000), (2400, 1000), (2460, 950), (2460, 880)], 44),                     # over the berries
          ([(4520, 1250), (4520, 1390), (4590, 1440), (4800, 1440), (4870, 1400), (5060, 1400), (5120, 1350), (5120, 1250)], 42),                 # between the warren and the fold
          ([(3960, 2180), (3960, 2280), (4030, 2326), (4300, 2326), (4370, 2280), (4370, 2180)], 42),                                            # over the carrots
          ([(2760, 2600), (2760, 2710), (2830, 2760), (3120, 2760), (3190, 2710), (3190, 2600)], 44),
          ([(-80, 2540), (560, 2540), (640, 2600), (640, 2690), (560, 2750), (-80, 2750)], 50),
          ([(5600, 1120), (5600, 1230), (5680, 1280), (5900, 1280), (5980, 1230), (6224, 1230), (6224, 1120)], 44)]


def waters(L):
    """The tarn on the ridge, the river from there to the lake and out of it; the pools of the moor; a pond before the warren; a tarn in the highlands."""
    L.pool(3840, 250, 176, 104)
    L.stream([(3840, 320), (3862, 540), (3836, 700), (3840, 900)], (84, 112))
    L.stream([(3840, 840), (3840, 980)], (112, 118))
    L.pool(3842, 960, 128, 54)
    L.stream(RIVER, (88, 128))
    L.pool(760, 2236, 520, 220)
    L.pool(470, 2330, 320, 170)
    L.stream([(220, 2330), (70, 2390), (-40, 2400)], (100, 120))
    L.island(700, 2200, 116, 54)
    for x, y, rx, ry in ((4790, 2546, 52, 22), (5250, 2560, 50, 20), (4756, 2700, 46, 20), (5230, 2770, 60, 24), (4900, 2836, 70, 22), (4700, 1232, 78, 34), (6010, 300, 92, 46), (2960, 2370, 62, 26), (150, 880, 74, 34)):
        L.pool(x, y, rx, ry)


RIVER = [(3842, 960), (3900, 1080), (3960, 1240), (3934, 1420), (3962, 1600), (3934, 1790), (3900, 1950), (3800, 2090), (3640, 2172), (3440, 2184), (3200, 2160), (3000, 2200), (2800, 2290), (2560, 2304), (2340, 2240), (2120, 2262), (1900, 2344),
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
    """The river comes down from the ridge."""
    top, foot, left, right = L.fall(3840, rocks=((3818, 13), (3874, 10)))
    wet = ['#1a1c2a', '#2f3038', '#47463f', '#63604a', '#847f58', '#a8a26e', '#d0ca94']
    for i, (x, y, w, h, w_) in enumerate(((3818, top + 9, 30, 25, True), (3874, top + 7, 22, 18, True),
                                          (left - 6, top + 16, 42, 38, False), (left - 36, top + 4, 32, 27, False), (right + 8, top + 18, 46, 40, False), (right + 42, top + 6, 34, 29, False),
                                          (left - 4, top + 56, 30, 28, True), (right + 6, top + 60, 28, 26, True),
                                          (left - 14, foot + 12, 52, 44, False), (left - 52, foot + 26, 36, 29, False), (right + 16, foot + 14, 54, 46, False), (right + 54, foot + 28, 34, 27, False),
                                          (3784, foot + 48, 26, 20, True), (3896, foot + 44, 22, 17, True))):
        if i > 11:                                                                 # it stands in the pool: a little island, and so the water has a white line round it
            L.island(x, y - h * 0.24, w * 0.46, h * 0.30)
        L.put(F.boulder(170 + i, w, h, wet if w_ else None, wet=w_), x, y, (int(w * 0.8), 10))
    for i, (x, y) in enumerate(((left - 66, top - 8), (right + 64, top - 6), (left - 92, foot + 30), (right + 92, foot + 36))):
        L.put((BUSH + DARK_BUSH)[i], x, y, (34, 13))
    L.clear(3840, foot + 40, 180, 90)
    L.clear(3840, top - 70, 170, 60)


STAIRS = [(3440, 1426, 1504, 124), (3170, 426, 542, 112), (3060, 816, 932, 92), (2290, 836, 950, 78), (2300, 986, 1062, 76), (4330, 456, 570, 80), (4980, 976, 1090, 78), (5640, 776, 890, 80), (1480, 676, 790, 92), (460, 686, 800, 78),
          (1100, 1436, 1530, 80), (600, 1506, 1600, 76), (4130, 2316, 2376, 70), (4760, 1430, 1490, 70)]


def ways(L):
    """The road from Wickhaven over the border into the camp, and out of it west, south and north."""
    way, lane = L.way, L.lane
    way([(6190, 2000), (5860, 2018), (5540, 1990), (5300, 2000), (5040, 1986), (4760, 2026), (4480, 1990), (4220, 1890), (4060, 1810), (3990, 1795)], ROAD, rough=9)
    way([(3880, 1795), (3720, 1760), (3580, 1700), (3440, 1670)], ROAD, rough=8)
    L.spread(*FIRE, 216, 92)
    way([(3400, 1690), (3200, 1730), (2980, 1796), (2760, 1868), (2500, 1910), (2240, 1936), (1980, 1926), (1720, 1966), (1480, 1960), (1320, 1930)], ROAD - 8, rough=9)
    way([(3460, 1690), (3490, 1850), (3512, 2000), (3512, 2100)], STREET, rough=7)
    way([(3512, 2256), (3520, 2340), (3620, 2480), (3700, 2640), (3690, 2780), (3700, 2920)], STREET, rough=8)
    way([(3130, 1740), (3040, 1560), (3010, 1380), (3056, 1210), (3080, 1060), (3060, 940)], STREET - 12, rough=7)
    way([(3060, 800), (3080, 690), (3170, 620), (3170, 550)], STREET - 8, rough=6)
    way([(3170, 420), (3170, 330)], STREET, rough=5)
    way([(1740, 1956), (1700, 1760), (1752, 1560), (1800, 1340), (1776, 1120), (1840, 900), (1884, 640), (1850, 380), (1884, 160), (1880, -40)], STREET - 8, rough=8)
    way([(1800, 980), (1660, 920), (1520, 880), (1480, 800)], LANE + 8)
    way([(1480, 668), (1450, 560), (1330, 510), (1200, 524), (1110, 530)], STREET - 14, rough=6)
    way([(4440, 1976), (4370, 1800), (4330, 1600), (4380, 1400), (4440, 1230), (4580, 1186), (4800, 1160), (4980, 1136), (4980, 1094)], LANE + 6, rough=7)
    way([(5860, 2018), (5850, 2160), (5800, 2300), (5790, 2440)], LANE + 10, rough=6)
    way([(5790, 2420), (5650, 2400), (5560, 2440)], LANE - 6)
    way([(5800, 2430), (5920, 2480), (5960, 2600), (6050, 2740)], LANE - 6)
    way([(5800, 2400), (5960, 2390), (6060, 2330)], LANE - 6)
    L.spread(5790, 2430, 110, 52)
    way([(3590, 2440), (3470, 2480), (3390, 2474)], LANE)
    way([(3660, 2560), (3780, 2510), (3900, 2486)], LANE)
    L.ruts([(3900, 2486), (4010, 2520), (4130, 2560)])
    way([(1340, 1930), (1240, 1900), (1130, 1820), (980, 1800), (850, 1900)], LANE, rough=7)
    way([(1130, 1820), (1180, 1930), (1160, 2000)], LANE - 8)
    way([(1116, 1800), (1130, 1660), (1100, 1534)], LANE - 6)
    # what leads to the camps of the shadows are lanes trodden through the tall grass
    lane([(5430, 1950), (5460, 1840), (5390, 1720), (5420, 1600), (5410, 1440)])
    lane([(5410, 1440), (5500, 1250), (5500, 1080), (5600, 980), (5640, 896)])
    lane([(5640, 770), (5700, 640), (5800, 480)])
    lane([(5500, 1080), (5700, 1040), (5880, 1060), (6040, 1160)], TRAIL - 10)
    lane([(4760, 2040), (4700, 2130), (4740, 2270)])
    lane([(4740, 2270), (4900, 2400), (4940, 2520), (5020, 2656)])
    lane([(5020, 2656), (5200, 2700), (5330, 2670), (5530, 2690)], TRAIL - 6)
    lane([(4700, 2000), (4730, 1900), (4760, 1800), (4800, 1676)])
    lane([(4760, 1500), (4800, 1676)], TRAIL - 6)
    lane([(4760, 1420), (4720, 1330), (4600, 1290), (4520, 1210)], TRAIL - 8)
    lane([(4740, 2270), (4560, 2390), (4420, 2440), (4230, 2566)])
    lane([(4130, 2380), (4170, 2460), (4230, 2566)], TRAIL - 6)
    lane([(4130, 2310), (4100, 2220), (4160, 2090), (4240, 1920)], TRAIL - 6)
    lane([(4980, 970), (4900, 860), (4720, 724)])
    lane([(4720, 724), (4560, 620), (4420, 620), (4330, 576)], TRAIL)
    lane([(4330, 452), (4290, 340), (4290, 236)], TRAIL)
    lane([(4260, 330), (4130, 400), (4020, 560), (3940, 640)], TRAIL - 4)
    lane([(3780, 640), (3640, 600), (3480, 570), (3320, 590), (3190, 620)], TRAIL - 2)
    lane([(3150, 620), (2960, 640), (2800, 560), (2640, 480), (2400, 400)], TRAIL)
    lane([(2400, 400), (2340, 600), (2290, 740), (2290, 834)], TRAIL)
    lane([(2290, 950), (2300, 984)], TRAIL)
    lane([(2300, 1064), (2240, 1140), (2200, 1262)], TRAIL)
    lane([(1796, 1200), (1900, 1250), (2050, 1230), (2200, 1262)], TRAIL)
    lane([(3030, 1540), (2930, 1566), (2800, 1540), (2590, 1480)], TRAIL - 4)
    lane([(3060, 1170), (2940, 1150), (2830, 1100), (2690, 1086)], TRAIL - 4)
    lane([(2380, 1920), (2330, 1820), (2240, 1740), (2130, 1650)], TRAIL)
    lane([(1746, 1600), (1880, 1670), (2000, 1640), (2130, 1650)], TRAIL - 6)
    lane([(2060, 1930), (2090, 2040), (2060, 2170)], TRAIL)
    lane([(2060, 2356), (2010, 2450), (1930, 2570)], TRAIL)
    lane([(1930, 2570), (1760, 2630), (1620, 2580), (1480, 2650), (1330, 2640)], TRAIL)
    lane([(1930, 2570), (2080, 2670), (2220, 2620), (2350, 2680), (2480, 2640)], TRAIL)
    lane([(2480, 2640), (2640, 2540), (2780, 2560), (2920, 2490), (3060, 2476)], TRAIL)
    lane([(3340, 2490), (3190, 2440), (3060, 2476)], TRAIL - 4)
    lane([(1100, 1430), (1040, 1330), (950, 1110)], TRAIL)
    lane([(950, 1110), (780, 1190), (640, 1130), (500, 1160), (330, 1090)], TRAIL)
    lane([(600, 1500), (560, 1380), (440, 1300), (330, 1090)], TRAIL)
    lane([(600, 1604), (560, 1690), (420, 1796)], TRAIL)
    lane([(850, 1900), (740, 1860), (620, 1800), (420, 1796)], TRAIL)
    lane([(330, 1090), (400, 980), (460, 900), (460, 804)], TRAIL - 4)
    lane([(460, 680), (430, 560), (400, 336)], TRAIL)
    lane([(400, 336), (600, 400), (760, 500), (900, 480), (1010, 540)], TRAIL - 4)
    lane([(5790, 2470), (5680, 2560), (5530, 2690)], TRAIL)
    lane([(1330, 2640), (1150, 2720), (980, 2700), (880, 2740)], TRAIL - 10)
    for x, y0, y1, wide in STAIRS:
        L.stair(x, y0, y1, wide)


def crossings(L):
    """Two bridges on the road, one up on the ridge; and planks where a way crosses the river from north to south."""
    bridge(L, 3936, 1795, 138, ROAD - 14)
    bridge(L, 3856, 640, 138, TRAIL + 6)
    pier(L, 3512, 2092, 2262, 78)
    pier(L, 2060, 2168, 2360, 58)
    pier(L, 1160, 1990, 2110, 54)                                                    # and the tortoise-folk's, out on their lake
    pier(L, 700, 1980, 2160, 50)                                                     # which has an island


# ---- houses

def foot_of(L, x):
    """The foot of the lowest rock face above that one sees at column x, between the warren's hill and its yard."""
    ys = np.nonzero(L.face[900:1200, x - 20:x + 20].any(1))[0]
    return 900 + int(ys[-1]) + 1


def home(L, h, x, base, lit=P.PANES, deep=44, lamp=True, garden=0):
    """One of their houses, with a light at its door, a path to the nearest way and flowers under its windows."""
    im = h['im']
    L.put(im, x, base, (im.width - 14, deep), lit=lit, what='house').update(roof=True, box=(deep, 0))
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
        ys, xs = np.nonzero(L.road[y0:y0 + 150, x0:x0 + 220])
        if len(ys):
            i = np.argmin(np.hypot(xs - 110, (ys + 4) * 0.8))
            L.way([(d, base + 2), (d + (xs[i] - 110) * 0.4, base + 6 + ys[i] * 0.5), (x0 + int(xs[i]), y0 + int(ys[i]) + 6)], DOOR, rough=4)
        for s in (-1, 1) if garden else ():
            for i in range(garden):
                L.put(KINDS[(d // 7 + i + (s > 0)) % 4][i % 3], d + s * (33 + i * 11), base + 7 + i % 2 * 3, None)


KINDS = [BLOOMS[2], BLOOMS[3], BLOOMS[0], BLOOMS[1]]                                  # white, yellow, red, blue: nothing violet grows here, that is the shadows' colour
S = K.STONEWORK


@functools.lru_cache(None)
def hub_homes():
    """[house, x, foot, flowers]: under turf most of them, no two of a size, standing as the ways wind; the felt tents are those who came down from the hills for the winter."""
    h = K.hill_house
    return [(K.hall(), 3440, 1398, 0),
            (h(1, 176, 96, 128, 'cream', 2, (-43, 43), (-54, 'brick')), 3762, 1642, 3), (h(2, 138, 80, 84, 'cobble', 1, (), (28, 'stack')), 3806, 1478, 2), (h(3, 146, 84, 92, 'planks', 3, (), (-34, 'pot')), 3050 - 158, 1496, 2),
            (h(4, 130, 76, 80, 'stone', 4, (), (26, 'stack')), 2892, 1342, 2), (h(5, 134, 78, 82, 'rose', 0, (), (-28, 'brick')), 2892, 1700, 2), (h(6, 166, 92, 120, 'ochre', 4, (42,), (46, 'stack'), (-1, 92, 58, True), dx=-14), 3130, 1936, 2),
            (h(7, 142, 82, 88, 'cobble', 3, (), (-32, 'pot'), (1, 86, 54, True)), 3300, 2068, 2), (h(8, 170, 94, 122, 'sage', 1, (-41, 41), (52, 'brick')), 3668, 1936, 3), (h(9, 126, 74, 78, 'planks', 2, (), (24, 'stack')), 3646, 2072, 2),
            (h(10, 140, 80, 86, 'white', 3, (), (-30, 'pot')), 2830, 2040, 2), (h(11, 128, 74, 78, 'cobble', 0, (), (26, 'pot')), 3800, 1310, 2),
            (K.yurt(1), 3226, 1596, 0), (K.yurt(2, 102, band=1, leaf=1), 3622, 1576, 0), (K.yurt(3, 134, 48, 42, band=2, leaf=2), 2962, 1948, 0), (K.yurt(4, 108, band=0, leaf=3), 3420, 2034, 0), (K.yurt(5, 98, band=1, leaf=0), 2960, 1236, 0)]


def hub(L, rng):
    """Mossback camp: the fire in the middle, the chief's hall over it on its knoll, and round them some fifteen houses and tents."""
    inside = np.hypot((L.X - 3390) / 590, (L.Y - 1660) / 500) < 1 + L.wobble * 0.08
    inside[:1170] = False
    inside |= (L.X > 3120) & (L.X < 3760) & (L.Y > 1180) & (L.Y < 1460)
    inside &= ~(L.X > 3900)
    L.town = inside
    L.free |= inside
    wrong, feet = [], []
    for h, x, base, _ in hub_homes():
        w = h['im'].width
        foot = [x - w // 2 + 8, base - 40, w - 16, 40]
        wrong += [f'{x},{base} stands in {q[0] + q[2] // 2},{q[1] + 40}' for q in feet if foot[0] < q[0] + q[2] and q[0] < foot[0] + foot[2] and foot[1] < q[1] + q[3] and q[1] < foot[1] + foot[3]]
        here = np.s_[foot[1]:foot[1] + 40, foot[0]:foot[0] + foot[2]]
        wrong += [f'{x},{base} stands on {n}: {m[here].mean():.0%}' for n, m in (('a way', L.road), ('the water', L.water), ('a cliff', L.face)) if m[here].mean() > 0.06]
        feet.append(foot)
    print('  Mossback camp:', len(feet), 'houses', *wrong, sep='\n    ')
    for h, x, base, flowers in hub_homes():
        home(L, h, x, base, garden=flowers)
    put, lines = L.put, []
    fx, fy = FIRE
    L.move('campfire', fx, fy + 6, block=(30, 12))                                   # the council fire, and round it what one sits on
    L.lamp(fx, fy, 190, '#ffc070', 14, 0.9)
    for i in range(7):
        a = math.radians(20 + i * 53)
        put(goods.log(i % 2), fx + 104 * math.cos(a), fy + 8 + 46 * math.sin(a), (34, 10), form=8)
    for x, kind in ((3340, ('wolf', 'fox', 'bear')), (3540, ('tortoise', 'bear', 'wolf'))):                                                                       # at the foot of the stair
        put(K.totem(*kind, seed=x), x, 1536, (18, 12))
    for x in (3290, 3590):
        L.move('banner-paw', x, 1420, block=(6, 4))
    room = Room(L, (2700, 1150, 4010, 2200))

    def stand(im, x, y, block, **k):                                               # beside the way, not on it
        t = trim(im)
        p = room.near(x, y, *block, high=t.height, broad=t.width)
        return put(im, *p, block, **k) if p else None
    for x, y, c in ((3330, 1796, K.HEARTH), (3396, 1812, MOSSY), (3570, 1800, ['#1e3a44', '#2c5660', '#3f7a80', '#5f9e9c', '#92c6ba'])):                        # the fox traders' stalls
        stand(goods.stall(c), x, y, (44, 12), form=20)
    for im, x, y, b in ((goods.barrow(), 3270, 1800, (26, 9)), (goods.crates(), 3300, 1830, (20, 8)), (goods.sacks(1), 3430, 1822, (24, 10)), (K.carrot_crate(), 3360, 1830, (28, 10)), (goods.barrel(), 3610, 1806, (12, 7)), (goods.basket(1), 3250, 1822, (22, 10)),
                        (K.fish_rack(), 3800, 1950, (60, 10)), (K.felt(0), 2990, 1660, (50, 8)), (K.felt(1), 2810, 1640, (50, 8)), (K.vat(0), 2830, 1716, (30, 12)), (goods.well(), 3330, 1626, (24, 12)),
                        (goods.woodpile(1), 3560, 1420, (50, 16)), (goods.woodpile(3), 2980, 1346, (50, 16)), (goods.table(), 3520, 1900, (32, 12)), (goods.bench(), 3380, 1906, (32, 8)), (goods.bench(), 3710, 1690, (32, 8)), (goods.bench(), 2960, 1700, (32, 8)),
                        (K.honey_pot(), 3590, 1822, (18, 8)), (goods.pot(), 3090, 1630, (26, 12)), (K.peat(), 3060, 2010, (54, 14)), (goods.crates(), 3750, 1706, (20, 8)), (goods.barrel(), 2966, 1500, (12, 7)), (goods.sacks(), 3240, 1960, (24, 10))):
        stand(im, x, y, b, form='flat' if im.what in ('washing', 'rack') else 10)
    burns = []
    for x, y in ((3260, 1680), (3620, 1670), (3350, 1740), (3540, 1760), (3430, 1560), (3120, 1770), (2950, 1830), (3060, 1600), (3000, 1420), (3060, 1260), (3800, 1740), (3540, 1890), (3470, 1990), (3250, 1420), (3640, 1420), (2770, 1810), (3340, 1300), (3560, 1300)):
        p = room.near(x, y, 8, 6, high=62, along=y > 1480)
        if p and all(math.dist(p, q) > 76 for q in burns):
            lamp(L, *p)
            burns.append(p)
    pen(L, 3084, 2016, 3180, 2084, 3132, 50)                                         # a few sheep
    put(goods.hay(1), 3104, 2048, (32, 12), form=14)
    for x, y, i in ((3300, 1620, 0), (2920, 1590, 1), (3720, 1800, 0), (3200, 1990, 1), (3000, 1300, 0)):
        lines.append(('washing' if i else 'washing-2', x, y, 92, 46))
    for x, y in ((3300, 1690), (3640, 1750), (3100, 1700)):
        lines.append(('bunting', x, y, 142, 62, True))
    for q in lines:
        hang(L, inside, *q)
    for q in folk():                                                                # nothing grows before those who live there
        L.shown += [(x, y + 2, 20, 34) for x, y, *_ in ([q['pos']] if 'pos' in q else q['stops'])]
    dress(L, inside, (2700, 1150, 4010, 2200))


def lamp(L, x, y):
    """The tribes' lamp: a bent branch and a lantern of hide. At night its pool lies right under it."""
    L.put(K.lamp(int(x) // 7), x, y, (6, 4), lit=K.GLOWS)
    L.lamp(x + 8, y - 2, 96, '#ffcc8c', up=42)


def dress(L, inside, box):
    """Trees, bushes and flowers wherever the camp leaves room: never over a door, a way or anything that was put there by hand."""
    x0, y0, x1, y1 = box
    town = np.s_[y0:y1, x0:x1]
    full = L.water | L.solid | L.face | ~inside
    full[town] |= ndimage.binary_dilation(L.road[town], iterations=7)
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
    scatter([BIRCH[0], BROAD[0], RUSSET[0], BROAD[2], BIRCH[1], FIR[1], RUSSET[1]], 17, 19, 84, (18, 11), 5)
    at, by = np.zeros_like(full), np.zeros_like(full)
    for x, y, w, h in L.blocks:
        at[max(0, y):y + h, max(0, x):x + w] = True
    by[town] = ndimage.distance_transform_edt(~(at | L.face | L.solid)[town], (1.5, 1)) < 34
    scatter(BUSH + [GORSE[0]] + DARK_BUSH[:1], 26, 17, 20, (34, 13), 6, by)
    scatter([k[0] for k in KINDS], 150, 7, 10, None, 7)
    scatter(TUFT[:2] + FERN[2:], 110, 8, 10, None, 8)


def warren(L):
    """Where the foxes live: their doors stand in the cliff itself, and two houses before it for those who found no room."""
    for i, (x, r, side) in enumerate(((4318, 21, 1), (4452, 22, 0), (4576, 21, -1), (4762, 21, 1), (4880, 21, 0))):
        im, base = K.cliff_door(i + 1, r, side), foot_of(L, x) + 4
        h = {'im': im, 'fires': [], 'doors': [(-side * 15) if side else 0]}
        home(L, h, x, base, deep=14)
    h = K.hill_house
    home(L, h(21, 128, 74, 78, 'planks', 1, (), (-26, 'pot')), 4220, 1310, garden=2)
    home(L, h(22, 140, 80, 86, 'ochre', 3, (), (30, 'brick')), 4900, 1324, garden=2)
    for im, x, y, b in ((K.totem('fox', 'fox', seed=3), 4508, 1190, (18, 12)), (goods.barrel(), 4378, 1150, (12, 7)), (goods.crates(), 4520, 1146, (20, 8)), (goods.basket(1), 4640, 1150, (22, 10)), (goods.sacks(1), 4690, 1100, (24, 10)), (K.carrot_crate(), 4940, 1098, (28, 10)),
                        (goods.bench(), 4650, 1262, (32, 8)), (K.felt(3), 4270, 1204, (50, 8))):
        L.put(im, *beside(L, x, y, *b), b, form='flat' if im.what == 'washing' else 10)
    L.move('kite-blue', 4560, 1330)
    for x, y in ((4400, 1180), (4700, 1196), (4950, 1160), (4340, 1420)):
        lamp(L, *beside(L, x, y, 8, 6))


def shells(L):
    """The tortoise-folk by their lake: they roof their houses with the shells of their dead, and are in no hurry."""
    h = lambda i, *a, **k: K.hill_house(i, *a, skin='shell', flowers=0, rim=S, **k)
    for i, (q, x, y) in enumerate(((h(31, 150, 84, 90, 'stone', 1, (), None), 1254, 1792), (h(32, 128, 74, 78, 'cobble', 4, (), None), 1010, 1726), (h(33, 138, 78, 84, 'planks', 0, (), (28, 'pot')), 1440, 1826), (h(34, 160, 90, 96, 'cobble', 2, (), None), 860, 1830),
                                   (h(35, 122, 70, 74, 'stone', 3, (), None), 1330, 2030))):
        home(L, q, x, y, garden=2)
    for im, x, y, b in ((K.fish_rack(), 1060, 1960, (60, 10)), (K.fish_rack(1), 960, 1960, (60, 10)), (goods.basket(2), 1110, 1970, (22, 10)), (goods.bench(), 1220, 1990, (32, 8)), (K.standing_stone(30, 62, 61, 'tortoise'), 1170, 1706, (24, 12)), (goods.barrel(), 1340, 1830, (12, 7)),
                        (goods.tub(1), 930, 1846, (32, 13)), (goods.barrow(), 1510, 1846, (26, 9))):
        L.put(im, *beside(L, x, y, *b), b, form='flat' if im.what == 'rack' else 10)
    for x, y in ((1180, 1870), (1040, 1830), (1290, 1900), (1206, 1986), (900, 1920)):
        lamp(L, *beside(L, x, y, 8, 6))
    L.put(K.stone_shell(7, 62), 716, 2200, (52, 18))                                # on the island lies the first of them
    for i, (n, x, y) in enumerate((('Willow1', 620, 2196), ('Willow2', 1560, 2056), ('Willow3', 1010, 1990), ('Willow1', 400, 2130))):
        L.put(named('tree', P.muted(vendor('forest-objects', 'PNG', 'Assets_no_shadow', n + '.png'))), x, y, {'Willow1': (22, 12, 4), 'Willow2': (20, 11), 'Willow3': (18, 10, -2)}[n])


def farm(L, rng):
    """The bears' farm: a round barn, a big house, bees, and rows of carrots, as far as there are any left."""
    home(L, K.hill_house(41, 198, 104, 140, 'planks', 1, (-47, 47), (-62, 'stack'), r=24), 3852, 2452, garden=3)
    barn = Q.House(71).round_wall(0, 124, 74, 'red').cone(0, 124, 68, 92, Q.STRAW).barn_door(0, 60, 52).done()
    home(L, barn, 3370, 2448, lamp=False)
    for n, (x, y, w, h) in enumerate(((3290, 2540, 224, 128), (3780, 2590, 160, 144))):
        L.field(x, y, w, h)
        rail(L, x - 20, x + w + 12, y - 14)
        posts_(L, (x - 20, x + w + 12)[n], y - 14, y + h + 24)
        for j in range(y + 16, y + h + 1, 18):
            for i in range(x + 10, x + w - 6, 15):
                if rng.random() < 0.9:
                    L.put(K.carrot_top(i % 5), i + int(rng.integers(-1, 2)), j, None)
    for im, x, y, b in ((K.skeps(), 3960, 2452, (74, 16)), (goods.barrow(), 3470, 2452, (26, 9)), (K.carrot_crate(1), 3440, 2460, (28, 10)), (K.carrot_crate(2), 3760, 2462, (28, 10)), (goods.hay(1), 3290, 2460, (32, 12)), (goods.hay(2), 3262, 2468, (32, 12)), (P.SCARE, 3400, 2606, (10, 6)),
                        (goods.barrel(), 3740, 2448, (12, 7)), (goods.well(), 3590, 2390, (24, 12)), (goods.sacks(2), 3490, 2470, (24, 10))):
        L.put(im, *(beside(L, x, y, *b) if im is not P.SCARE else (x, y)), b, form='round' if im.what in ('well', 'barrel') else 10)
    for x, y in ((3570, 2420), (3440, 2490), (3720, 2530), (3650, 2700)):
        lamp(L, *beside(L, x, y, 8, 6))


def border(L):
    """The fence as it stands, and fifty steps to the east of it the holes where it stood before. In places somebody has already begun to put it back."""
    for y0, y1 in ((960, 1240), (1660, 1930), (2084, 2210), (2330, 2540), (2846, 2880)):
        for y in range(y0, y1, 30):
            L.put(K.border_post(y // 30, y > y0 and not L.water[y - 30:y, 5290:5310].any()), 5300, y + 20, (12, 30) if y > y0 else (12, 10), form='flat')
    for i, y in enumerate((1936, 2074)):                                            # the way through: two thick posts
        L.put(K.totem('wolf', seed=i), 5300, y + 8, (18, 12))
        L.move('banner-paw', 5276, y + 4, block=(6, 4))
    for i, y in enumerate(range(930, 2870, 46)):
        x = 5530 + round(7 * math.sin(y * 0.021))
        here = np.s_[y - 10:y + 10, x - 14:x + 14]
        if not (L.road | L.water | L.face | L.soil | L.stairs)[here].any() and not 2560 < y < 2830:
            if i in (19, 20, 27):                                                    # these are back where they belong
                L.stamp(K.old_hole(i), x - 12, y - 8)
                L.put(K.border_post(i, False), x, y + 1, (12, 10))
            else:
                L.stamp(K.old_hole(i), x - 12, y - 8)
    for i, (x, y) in enumerate(((5430, 1890), (5390, 2110), (5440, 2400))):
        L.put(K.heaped_posts(i), *beside(L, x, y, 62, 18), (62, 18), form=10)
    L.put(goods.barrow(), *beside(L, 5470, 2096, 26, 9), (26, 9), form=10)
    for x, y in ((5260, 1930), (5340, 2070), (5580, 1940), (5860, 1950), (6060, 2070), (5010, 1930), (4560, 2050), (4300, 1860)):
        lamp(L, *beside(L, x, y, 8, 6)) if x < 5300 else L.put(P.lamp_post(), *(p := beside(L, x, y, 8, 6)), (6, 4), lit=P.LAMP_GLASS) and L.lamp(p[0], p[1] - 2, 94, up=51)


def briarfield(L, rng):
    """The farm village on the border, on the wrong side of two lines. Its doors are shut, its windows are dark. In one of them stands a candle."""
    dark = ((Q.cot(61, MOSSY, 118, 'grey'), 5650, 2340), (Q.wing(62, GREY, 150, 'cobble', 'cream', -1), 5968, 2336), (Q.hut(63, GREY, 66, 'planks'), 5560, 2510), (Q.cot(64, GREY, 112, 'cobble', False), 6070, 2470),
            (Q.barn(65, GREY, 138, 'grey'), 5860, 2660))
    for h, x, y in dark:
        home(L, h, x, y, lit=None, lamp=False)
    h = Q.long(66, MOSSY, 190, 'planks', 56, 2, True)                                # Wren's people
    home(L, h, 6030, 2640, lit=one_window, lamp=False)
    L.lamp(6030, 2644, 74, '#ffcc8c', strong=0.5)
    wx, wy = WELL
    L.put(goods.well(), wx, wy, (24, 12))
    for n, (x, y, w, h) in enumerate(((5610, 2150, 176, 80), (5960, 2150, 144, 80))):                                             # what stood there in the field nobody has brought in
        L.field(x, y, w, h)
        rail(L, x - 20, x + w + 12, y - 14)
        for j in range(y + 14, y + h + 1, 16):
            for i in range(x + 10, x + w - 6, 13):
                if rng.random() < 0.62:
                    L.put(WHEAT[i % 2], i + int(rng.integers(-2, 3)), j, None)
    for im, x, y, b in ((goods.barrow(), 5740, 2350, (26, 9)), (goods.sacks(), 5730, 2660, (24, 10)), (goods.barrel(), 5890, 2346, (12, 7)), (goods.hay(3), 5950, 2680, (32, 12)), (goods.hay(1), 5774, 2690, (32, 12)), (goods.crates(), 5620, 2520, (20, 8)), (named('stump', P.HOME(165, 635, 202, 663)), 5930, 2550, (24, 10)),
                        (goods.bench(), 5700, 2440, (32, 8))):
        L.put(im, *beside(L, x, y, *b), b, form='round' if im.what in ('well', 'barrel') else 10)
    for i, (x, y) in enumerate(((5876, 2240), (5770, 2330), (5900, 2440))):           # its lamps are out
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
    for i, (dx, dy, w, h) in enumerate(((430, 236, 28, 62), (300, 200, 30, 58), (392, 100, 26, 54), (262, 48, 30, 66), (168, 156, 26, 52), (-170, 156, 28, 58), (-196, -10, 30, 62), (196, -20, 30, 64))):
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
    for i, (s, dx, dy, kind) in enumerate(((-1, 96, -24, 'bear'), (1, 96, -24, 'tortoise'), (-1, 108, 38, 'wolf'), (1, 108, 38, 'fox'))):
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
    L.footing('bramble', x + 8, y - 2, 142, 26)
    L.casts.append({'im': K.bramble(1)[0], 'pos': [x - 84, y - 105], 'base': y, 'sun': True, 'form': 26})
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


def nature(L, rng):
    """Firs and golden birches in the heights, oaks with russet among them in the valley, moss-hung old trees round the stags, willows by the lake, young birches on the border. Gorse along the woods."""
    high = lambda x, y: y < 860 and not 1660 < x < 2060
    west = lambda x, y: x < 1400 and y < 1500
    lake = lambda x, y: x < 1660 and y > 1900
    east = lambda x, y: x > 5130
    woods = [(west, [(t, 3) for t in NIGHT] + [(t, 2.4) for t in MOSS] + [(FIR[0], 1.4), (BIRCH[1], 0.5)], 58), (high, [(t, 3) for t in FIR] + [(t, 1.7) for t in BIRCH] + [(SLIM[0], 0.8)], 56),
             (lake, [(t, 2.4) for t in BROAD] + [(t, 1.6) for t in MOSS] + [(SLIM[1], 1), (BIRCH[0], 0.5)], 60), (east, [(t, 2.6) for t in SLIM] + [(t, 1.3) for t in BIRCH] + [(BROAD[2], 1.4)], 56),
             (lambda x, y: True, [(t, 3) for t in BROAD] + [(t, 1.2) for t in SLIM] + [(t, 0.9) for t in RUSSET] + [(t, 0.8) for t in BIRCH] + [(MOSS[0], 0.5)], 60)]
    grow(L, rng, woods, lambda x, y: 0.26 if y < 900 or x < 1400 and y < 1500 else 0.07, blooms=KINDS, under=[(g, 1.1) for g in GORSE[1:]])


# ---- those who live there

def beasts():
    """[kind, x, y, how far it strays]"""
    got = [dict(kind=k, at=[x, y], r=r) for k, x, y, r in (
        ('sheep', 3120, 2070, 16), ('sheep', 3150, 2060, 14), ('sheep', 3010, 1250, 40), ('sheep', 3090, 1290, 40), ('sheep', 3680, 1270, 40), ('sheep', 4650, 1330, 40), ('sheep', 1660, 1880, 40), ('sheep', 1620, 1830, 40),
        ('rooster', 3430, 2480, 30), ('hen', 3460, 2500, 30), ('hen', 3400, 2490, 30), ('hen', 3500, 2490, 30), ('chick', 3450, 2510, 20), ('chick', 3470, 2514, 20), ('hen', 3700, 1700, 30), ('hen', 3760, 1690, 30), ('cat-white', 3540, 1830, 0), ('cat-red', 1290, 1820, 0),
        ('cat-dark', 5810, 2520, 0))]
    for x, y, n in ((3440, 1750, 5), (3170, 320, 4), (1110, 560, 5)):
        got += [dict(kind='dove', at=[x + int(26 * math.sin(i * 2.4)), y + int(15 * math.cos(i * 2.4))], r=12) for i in range(n)]
    got += [dict(kind='duck', at=[x, y], r=r, swims=True) for x, y, r in ((3950, 1500, 20), (3930, 1900, 20), (3300, 2170, 20), (900, 2160, 60), (1000, 2280, 60), (560, 2300, 60), (480, 2200, 50), (3840, 220, 50), (4700, 1232, 20))]
    got += [dict(kind='butterfly-' + c, at=[x, y], r=40) for c, x, y in (('gold', 3760, 1690), ('blue', 3340, 1420), ('gold', 2600, 1700), ('gold', 4240, 1330), ('blue', 1250, 1830), ('gold', 3850, 2490), ('blue', 1230, 470))]
    at = {g[0]: g for g in GROUNDS}                                                  # crows circle over a camp: one sees them from afar
    for n, many in (('The Straw King', 3), ('Kite Hill', 3), ('The Honey Meadow', 2), ('The Fallen Giant', 2)):
        got += [dict(kind='crow', at=[at[n][1] + i * 26 - 20, at[n][2] - 10 + i * 14], r=56 + i * 17) for i in range(many)]
    for q in got:                                                                    # who sleeps at night, who minds the rain
        if not q['kind'].startswith(('cat', 'duck', 'sheep')):
            q['when'] = ['day', 'afternoon']
        if q['kind'].startswith('butterfly'):
            q['dry'] = True
    return got


DAY, NOON, EVE = 'day', 'afternoon', 'night'


def door(x, base, dx=0, dy=17):
    """Before the door of the house that stands there."""
    h = next(h for h, a, b, _ in hub_homes() if (a, b) == (x, base))
    return int(x + h['doors'][0] + dx), base + dy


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
        still('ashfang', 5506, 1900, 'right', ['One post. Don\'t get excited.', 'Humans signed a treaty with us once. Then they moved the fence.'], when=light),
        p('garrow', [[5450, 1930, 9000, 'up'], [5510, 1846, 9000, 'right'], [5420, 2110, 7000, 'down']], ['Forty posts. I have done three.', 'The holes remember. I only bring the posts.'], light, 24),
        still('bracken', 5262, 1966, 'right', ['Human. Walk slowly. Hands where I can see them.', 'You may pass. Nobody said welcome.']),
        still('senna', 5262, 2044, 'right', ['Shadows took the strip between the lines.', 'Nobody\'s land, they thought. They were nearly right.']),
        # the camp
        still('ashfang', 3470, 1552, 'down', ['Sit. The fire asks nobody where he comes from.', 'The Hearth was warm when I was a pup.'], when=[EVE]),
        p('tarn', [[3340, 1650, 16000, 'right'], [3300, 1700, 9000, 'right']], ['I knew a Keeper. He was taller.', 'My bones say rain. My bones always say rain.'], light, 16),
        still('tarn', 3376, 1700, 'right', ['Listen. That is the river, and that is the wind.'], when=[EVE]),
        p('nettle', [[2990, 1680, 12000, 'up'], [2850, 1656, 12000, 'up'], [2920, 1726, 6000, 'down']], ['Felt keeps the rain out. And the questions.', 'They have my yard now. And my good blue.'], light, 24, True),
        still('fox-trader', 3396, 1830, 'down', ['All for sale! Except the hill.', 'Human coins? Pretty. What do they do?'], when=light),
        p('juniper', [[3120, 1650, 9000, 'left'], [3420, 1740, 6000, 'up'], [3540, 1880, 9000, 'down']], ['Somebody took my table. The whole table!', 'Bitterroot soup. It is better than it sounds.'], light, 30),
        p('wolf-villager', [[*door(3762, 1642), 9000, 'down'], [3560, 1830, 7000, 'up'], [3710, 1716, 6000, 'down']], ['Mossberries. Take one. One.', 'You smell of bread and lamp oil.'], light),
        p('hazel', [[*door(3668, 1936), 8000, 'down'], [3520, 1960, 6000, 'left'], [3800, 1900, 9000, 'right']], ['You are thin. Humans are all so thin.', 'Bumble! Not in the river!'], light, 24),
        p('bumble', [[3600, 1970, 2500, 'down'], [3560, 1830, 1500, 'up'], [3740, 1830, 2500, 'right'], [3460, 1910, 1500, 'left']], ['I\'m a boulder. You can\'t move me.', 'Grrr! Were you scared? Say yes.'], light, 56, True),
        p('hazel', [[*door(3668, 1936), 30000, 'down'], [3500, 1716, 20000, 'up']], ['He only sleeps when he is told not to.'], [EVE], 20),
        still('juniper', 3500, 1640, 'left', ['Second helpings are for those who ask twice.'], when=[EVE]),
        # the warren
        still('fox-kit', 4470, 1170, 'down', ['Is that the human who\'s gonna steal our hill?', 'He doesn\'t look like he could carry it.'], when=light),
        p('dart', [[4540, 1210, 900, 'left'], [4360, 1230, 800, 'up'], [4420, 1310, 900, 'right'], [4620, 1240, 1400, 'left']], ['You can\'t catch me! Nobody can!', 'I have six brothers and sisters. I lose them all the time.'], light, 72, True),
        p('wink', [[4560, 1226, 1000, 'left'], [4380, 1246, 900, 'up'], [4440, 1324, 900, 'right'], [4640, 1250, 1500, 'left']], ['...Okay, that\'s fine.', 'The kites up there are ours. The crows said no.'], light, 68, True),
        p('sorrel', [[4740, 1140, 9000, 'down'], [4650, 1180, 7000, 'left'], [4880, 1140, 8000, 'down']], ['Seven kits. You see two. That is the trouble.', 'Wipe your feet. We live here.'], light, 24),
        still('sorrel', 4580, 1160, 'down', ['Five... six... seven. All in. Good night, human.'], when=[EVE]),
        p('fox-scout', [[4330, 1480, 8000, 'down'], [4400, 1260, 6000, 'up'], [4430, 1900, 9000, 'right']], ['I saw you at the fence. I saw you before the fence.', 'Boots on the ridge. Not paws. Boots.'], None, 40),
        # the farm
        p('bear-farmer', [[3620, 2540, 9000, 'left'], [3440, 2520, 12000, 'down'], [3760, 2560, 9000, 'down']], ['That thing\'s eaten three farms.', 'Carrots don\'t grow back overnight. I checked.'], light, 22),
        still('burr', 3916, 2474, 'up', ['The bees are cross. So would I be.', 'Slimes in the honey. Slimes! In the honey!'], when=light),
        still('bear-farmer', 3852, 2480, 'down', ['Shh. I am guarding the last row.'], when=[EVE]),
        # by the lake
        still('tortoise-elder', 1130, 1900, 'down', ['You run a lot, young one.', 'What is the hurry? The night is long. It says so itself.']),
        p('mallow', [[1254, 1812, 26000, 'down'], [1180, 1880, 30000, 'down']], ['We walked here from the sea. It took my mother\'s whole life.', 'Sit. The lake does the talking.'], light, 10),
        still('pebble', 1060, 1846, 'right', ['I\'m going to be three hundred.', 'Bramble blinked yesterday. I saw it. I waited all day.'], when=light),
        still('fennel', 1160, 2090, 'down', ['Nothing yet. Since spring.', 'The weir was mine. They eat well there now.'])]


TALKERS = {'fox-trader', 'bracken', 'senna', 'juniper', 'ashfang', 'hazel'}
