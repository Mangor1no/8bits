"""The Saltmere Coast (chapters 7 to 9) as one huge region, 6144 x 2880 px: two places that quarrel, and the Night's fog between them. In the east, where the road from Wickhaven comes down, people have built a harbour round a
bay; in the west, where the one from Mossback ends, the merfolk's Coral Court stands in its lagoon. One road joins them, the Fogbound Road, and nobody walks it any more. Between the two lie the marsh that was drained for the
people's fields, the chalk head, the cape with the Tide Beacon on it that both would have to light, the wrecks and the nets on the reef.

Friendly creatures live round both places (levels 15 to 17); the further one is from either, the worse what lives there (18 to 28). What may not be forgotten of the user's words on the maps before stands in
docs/systems/overworld.md; the builder checks most of it."""
import functools
import math

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from maps import camps, world
from maps import coral as Co
from maps import flora as F
from maps import goods
from maps import ground as G
from maps import harbour as Hb
from maps import islands as Is
from maps import pieces as P
from maps import seacamps
from maps import seagoods as Sg
from maps import shore as Sh
from maps import stuff as T
from maps.kit import Land, bake, named, noise, trim
from maps.lay import (BLOOMS, BROAD, BUSH, DARK_BUSH, DOOR, FERN, FIR, LANE, NIGHT, ROAD, SHRUB, SLIM, STREET, TRAIL, TUFT, Room, bed, beside, bridge, groves, hang, hill_starts, marks, meadows, pen, people, pier, rail,
                      undergrowth)
from maps.mossback import home, winding

W, H = 6144, 2880

ROCKS = ['#4c3038', '#785048', '#9c725e', '#ba9072', '#d0ac88', '#e6cea8', '#f6ebd2']                     # the cliffs of this coast: red and brown, a mountain burnt here once
SHORE = dict(LIGHT=['#98914f', '#b0a765', '#bab171', '#d3ca91'], SHADE=['#857d4c', '#98905a', '#a19962', '#b5ad7a'], TROD=['#b5ab76', '#c0b680', '#cac08c', '#d9cf9f'],      # what grows here is dry, sweet and short
             EARTH=['#80563f', '#a27653', '#bb8f68', '#c9a079', '#d6b28b', '#efd8b6'], UNDER=['#b9a06c', '#9c8258'], GREEN=['#98914f', '#b0a765', '#d3ca91', '#e4dcae'], LIME='#e6dfb4',      # the roads are of the same red earth as the cliffs
             SAND=['#a58664', '#c6a87a', '#d8be8a', '#e6d19e', '#ecdaac', '#faf0d2'], CRACK=['#8c705c', '#b39a82', '#ccb89c', '#dccbb0', '#e9dcc4', '#fbf5e6'],                            # and the sand is pale; salt lies on what has dried
             NACRE=['#a89c94', '#c8bcae', '#dcd2c6', '#ebe4d9', '#f8f3ea', '#ffffff'],
             WHARF=['#5a5a6c', '#8a8a98', '#aaa8ac', '#c6c2ba', '#dcd6c8', '#f4f0e4'])
SEA = ['#1b3c68', '#22507f', '#2c669e', '#3a7eb4', '#62b0d0', '#8ed4d6', '#f4fcf6', '#c9e5c8', '#5c4c54', '#4a6a52', '#2f4f38', '#4f7440', '#7e9a50', '#e2b0b8', '#4c98c4', '#bdeae2', '#78c4d4']       # as blue as their doors, and over the sand like glass

SQUARE, PLAZA, BEACON = (5500, 1620), (470, 2096), (3122, 2456)                                         # the harbour's square, the Court's, and the spire on the cape


# hunting grounds: name, x, y, half its width, the level of those who live there, who, how many of them at once
GROUNDS = [
    # round the harbour and round the Court: small creatures, none of the Night's
    ('Gull Meadow', 5300, 490, 226, 15, ['goose', 'dew-slime'], 20),
    ('The Potato Dikes', 4196, 640, 214, 15, ['radishling', 'hedgehog'], 20),
    ('The Pearl Shallows', 1630, 2190, 206, 15, ['frog', 'dew-slime'], 20),
    ('The Clover Dike', 4270, 1030, 192, 16, ['bumblebee', 'goose'], 18),
    ('The Poppy Bank', 4760, 230, 222, 16, ['toadling', 'hedgehog'], 20),
    ('The Shell Garden', 330, 1372, 218, 16, ['toadling', 'bumblebee'], 20),
    ('The Reed Brook', 1256, 1676, 190, 17, ['frog', 'radishling'], 18),
    # between them: the shadows
    ('The Fog Flats', 622, 400, 224, 18, ['drowned-lantern', 'murk-slime'], 20),
    ('The Wreck of the Patience', 3646, 1772, 240, 19, ['net-wraith', 'fog-crab'], 22),
    ('The Toll House', 1470, 300, 184, 19, ['snuffer', 'hollow-knight'], 18),
    ('The Drowned Bell', 236, 900, 204, 20, ['silent-ghost', 'drowned-lantern'], 20),
    ('The Crooked Milestones', 1256, 1130, 206, 20, ['bramble-snake', 'gloomling'], 20),
    ('The Fog Bank', 1840, 1790, 236, 20, ['fog-crab', 'drowned-lantern', 'net-wraith'], 22),
    ("Smugglers' Cove", 2092, 2130, 194, 21, ['gloomling', 'net-wraith', 'snuffer'], 20),
    ('The Salt Pans', 3262, 960, 236, 21, ['silent-ghost', 'fog-crab'], 20),
    ('The Cracked Marsh', 1570, 820, 240, 22, ['murk-slime', 'bramble-snake'], 22),
    ('The Dry Channels', 2606, 900, 204, 22, ['drowned-lantern', 'murk-slime', 'net-wraith'], 20),
    ('The Cold Beacon', 3000, 250, 250, 24, ['hollow-knight', 'thorn-archer', 'night-drummer'], 22),
    ('The Black Cliff', 3050, 1606, 252, 26, ['hollow-knight', 'long-night-shade', 'night-drummer', 'thorn-archer'], 24),
]
TAME = {g[0] for g in GROUNDS if g[4] < 18}                                     # no fire of the Night burns there, no grass turns violet
POSTS = [(5770, 420), (5490, 1020), (4170, 1490), (3690, 1390), (3110, 1180), (2490, 1250), (1900, 1390), (1190, 1350), (660, 960), (300, 480), (3190, 2160), (760, 1500)]
CHESTS = [(6080, 900), (6070, 180), (5100, 110), (3960, 120), (3760, 110), (5060, 1180), (3360, 60), (2660, 60), (2420, 170), (1800, 150), (1130, 110), (60, 560), (50, 1240), (1440, 2350), (2270, 2050), (2990, 2440), (3470, 1900), (6110, 2330)]
SIGNS = {'The Crooked Milestones': 'claw', 'The Cold Beacon': 'crow', 'The Black Cliff': 'crow'}
LAIRS = [('caravan', 2044, 1318), ('siren', 3400, 2000), ('bog-wyrm', 1960, 1010)]

LOOK = False


def build():
    L = Land(W, H, 57)
    L.WATER = SEA
    L.plaka, L.shrubs = True, [F.bush(i, Sh.OLIVE, b) for i, b in ((4, 1.0), (5, 0.9), (6, 0.8))]
    wet = ['#b39468', *SEA[3:5], SEA[5], '#bdeae2', SEA[6]]
    L.tones = {'summer': {**SHORE, 'ROCK': ROCKS, 'LIQUID': {**G.LIQUID, 'flood': wet, 'dew': wet}}, 'winter': {'ROCK': G.WINTER['ROCK']}}
    before, F.CLIFF = F.CLIFF, ROCKS
    try:
        plan(L, np.random.default_rng(12))
    finally:
        F.CLIFF = before


def plan(L, rng):
    heights(L)
    waters(L)
    L.wharf(QUAY)
    L.shore(-9, 20)
    lagoon(L)
    sands(L)
    marsh(L)
    ways(L)
    ring = lambda q, rx, ry: [(round(q[0] + rx * math.cos(i * math.tau / 12)), round(q[1] + ry * math.sin(i * math.tau / 12))) for i in range(12)]
    L.market = [QUAY, ring(SQUARE, 126, 64), ring(PLAZA, 174, 78)]                  # the quay, the square and the Court's plaza are places, no roads: there things may stand about
    hill_starts(L)
    for n, x, y, r, *_ in GROUNDS:                                                  # (no wood right at a camp: one has to get out of it on every side)
        L.clear(x, y, r * 1.3, r * 0.68 * 1.4)
    for n, x, y in LAIRS:
        L.clear(x, y, 170, 120)
    L.homes, L.spots, L.look = [], [], getattr(L, 'look', LOOK)
    who = people(folk(), TALKERS)
    for q in who:
        for k, n in (('caravan-driver', 'Driver'), ('caravan-merfolk', 'Crewmate')):
            if k in q['sheet']:
                q['name'] = n
    for q in folk():                                                                # nothing stands before those who live there
        L.shown += [(x, y + 2, 20, 34) for x, y, *_ in ([q['pos']] if 'pos' in q else q['stops'])]
    crossings(L)
    harbour(L)
    quay(L)
    slip(L)
    court(L)
    fields(L)
    coast(L)
    roadside(L)
    L.__dict__.pop('liquids', None)                                                # (what was poured so far has been looked at; the camps pour more)
    camp = camps.build(L, GROUNDS, seacamps.SCENES, seacamps.HAVE, seacamps.lairs)
    L.show_all()                                                                   # (no palm stands before anything)
    palms(L)
    L.spots = [*(beside(L, x, y, 14, 8) for x, y in POSTS), *CHESTS]
    woods = groves(L, [*[(g[1], g[2], g[3] * 1.06, g[3] * 0.74) for g in GROUNDS], *[(x, y, 160, 100) for _, x, y in LAIRS], (5000, 1500, 460, 330), (5860, 1900, 330, 620), (5840, 1260, 330, 150), (4200, 1860, 280, 150), (700, 2130, 760, 560),
                       (4680, 640, 420, 260), (5020, 1000, 480, 180), (BEACON[0], BEACON[1] - 80, 190, 240), (3280, 2040, 300, 90), (1880, 820, 420, 300), (2560, 920, 230, 260)], most=96, fill=(0.62, 0.86), between=(0, 110, 140, 170))
    world.woods(L, 'saltmere')
    L.shown += [(x, y, 22, 34 if i < len(POSTS) else 20) for i, (x, y) in enumerate(L.spots)]
    meadows(L, GROUNDS, LAIRS, lambda X, Y: (X > 2580) & (X < 3420) & (Y < 640), 0.30, tame=TAME)
    marks(L, camp, SIGNS, TAME)
    nature(L, rng, woods)
    if L.look:                                                                     # (only the land, for looking at)
        raise NotImplementedError
    n, sq = len(POSTS), [SQUARE[0], SQUARE[1] + 96]
    extra = {
        'region': 'saltmere', 'chapters': [7, 8, 9], 'spawns': {'start': [5836, 90], 'north': [5836, 90], 'mossback': [118, 90], 'harbour': sq, 'village': sq, 'court': [PLAZA[0], PLAZA[1] + 56], 'from_arena': sq, 'post': sq},
        'posts': [list(p) for p in L.spots[:n]], 'people': who, 'beasts': beasts(),
        'grounds': [{'name': g[0], 'at': [g[1], g[2]], 'r': g[3], 'level': g[4], 'kinds': g[5], 'many': g[6], 'camp': c, **({'tame': True} if g[0] in TAME else {})} for g, c in zip(GROUNDS, camp)],
        'lairs': [{'boss': b, 'at': [x, y]} for b, x, y in LAIRS],
        'chests': [{'pos': [x, y]} for x, y in L.spots[n:]],
        'exits': world.exits('saltmere', W, H)}
    bake('saltmere', 'The Saltmere Coast', L, {'forecast': {'day': 'clear', 'afternoon': 'rain', 'night': 'fog'}}, extra)


# ---- the ground

COAST = [(-30, 2590), (180, 2560), (420, 2610), (700, 2640), (1000, 2610), (1290, 2520), (1560, 2430), (1830, 2390), (2080, 2300), (2290, 2170), (2520, 2090), (2760, 2090), (2920, 2170), (2950, 2300), (2960, 2440),
         (3060, 2530), (3180, 2480), (3210, 2350), (3240, 2210), (3390, 2090), (3620, 2010), (3900, 1970), (4160, 1990), (4360, 2060), (4500, 2110), (4580, 2010), (4630, 1880), (4760, 1800), (4990, 1776), (5210, 1800), (5340, 1890),
         (5384, 2040), (5370, 2210), (5400, 2370), (5520, 2490), (5720, 2560), (5960, 2590), (6180, 2600), (6180, 2920), (-30, 2920)]
QUAY = [(4650, 1716), (4760, 1700), (4900, 1692), (5060, 1694), (5230, 1700), (5400, 1716), (5490, 1760), (5524, 1850), (5530, 1970), (5520, 2100), (5530, 2220), (5510, 2310), (5440, 2320), (5372, 2260),
        (5344, 2160), (5336, 2050), (5342, 1950), (5320, 1880), (5262, 1830), (5160, 1810), (5010, 1800), (4870, 1808), (4750, 1834), (4672, 1882), (4640, 1810)]


def heights(L):
    """The Downs in the north and the Black Cliff over the sea, both of red rock; a hill by itself in the west. And the town's two terraces, one over the other, with their white walls."""
    L.hill(winding([(2580, -80), (2580, 420), (2660, 560), (2900, 640), (3160, 620), (3330, 520), (3420, 380), (3420, -80)]), 84)
    L.hill(winding([(2700, 1420), (2700, 1700), (2800, 1830), (3020, 1880), (3240, 1850), (3380, 1740), (3400, 1560), (3300, 1420)]), 92)
    L.hill(winding([(1240, 120), (1240, 420), (1330, 520), (1560, 540), (1700, 440), (1700, 120)]), 64)
    L.terrace([(4640, 900), (4672, 1060), (4740, 1168), (4880, 1214), (5040, 1226), (5190, 1210), (5300, 1150), (5352, 1040), (5370, 900)], 54)
    L.terrace([(4540, 1270), (4590, 1392), (4680, 1470), (4840, 1500), (5040, 1506), (5240, 1498), (5440, 1488), (5620, 1500), (5800, 1516), (5980, 1510), (6224, 1524), (6224, 1060), (5420, 1060), (5300, 1110), (4740, 1190)], 58)


def waters(L):
    """The sea; the brook that comes over from Mossback and feeds the lagoon; the two arms of the Wend that once were the marsh's, led off in a cut now; and the mill river, which runs into the harbour."""
    L.coast(COAST)
    L.stream([(937, -40), (937, 60), (990, 300), (900, 640), (1010, 980), (930, 1320), (980, 1600), (962, 1730)], (70, 96))
    L.stream([(1988, -40), (1988, 60), (2040, 260), (2120, 420)], (66, 72))
    L.stream([(2244, -40), (2244, 60), (2190, 260), (2130, 420)], (74, 72))
    L.pool(2117, 206, 130, 204)                                                      # (between its arms the Wend is a lake: nobody gets on an island there)
    L.stream([(2124, 380), (2170, 700), (2290, 980), (2330, 1280), (2270, 1600), (2330, 1900), (2400, 2190)], (84, 110))
    L.stream([(3598, -40), (3598, 60), (3670, 300), (3590, 600), (3720, 880), (3930, 1100), (4210, 1270), (4410, 1470), (4500, 1700), (4570, 1960)], (88, 128))


# the Court stands in its lagoon, where the brook runs out into the sea: water as deep as an ankle, and all of it is their street
LAGOON = [(-60, 1830), (40, 1736), (230, 1690), (470, 1668), (690, 1700), (860, 1740), (1010, 1756), (1180, 1790), (1330, 1880), (1430, 2010), (1470, 2160), (1450, 2310), (1380, 2420), (1310, 2500), (1290, 2640), (700, 2700), (-60, 2690)]


def lagoon(L):
    L.lay_lagoon(LAGOON)
    for q in ((1640, 2194, 232, 146), (1790, 2330, 96, 44), (1480, 2110, 90, 60)):                        # and beside it pools that the tide leaves
        m = np.hypot((L.X - q[0]) / q[2], (L.Y - q[1]) / q[3]) < 1 + L.wobble * 0.2
        L.lagoon |= m & ~L.water & ~L.high & ~L.face
    L.lagoon = (ndimage.gaussian_filter(L.lagoon.astype(np.float32), 7) > 0.5) & ~L.water & ~L.high & ~L.face         # one shore, without crumbs and holes
    for what, least in ((~L.lagoon & ~L.water, 6000), (L.lagoon, 4000)):
        lab, _ = ndimage.label(what)
        few = what & (np.bincount(lab.ravel())[lab] < least)
        L.lagoon[few] ^= True
    L.nacre = (L.X < 1480) & (L.Y > 1600)


def sands(L):
    """This coast is sand, far into the land: from the sea up to where the hills begin, and in the hills, too, the wind has laid it down in the hollows. What is left in it are islands of dry grass."""
    X, Y = L.X.astype(np.float32), L.Y.astype(np.float32)
    line = 1000 + 130 * np.sin(X * 0.0021 + 0.6) + 80 * np.sin(X * 0.0057 + 2) + 46 * np.sin(X * 0.013 + 1.1)
    big, other = noise((H, W), 84, 41), noise((H, W), 62, 43)
    m = np.where(Y > line, other < 0.735, big > 0.60)
    m |= (X > 4480) & (Y > 1020) | (Y > 1700)                                        # (the town, and the whole of the shore)
    m = ndimage.gaussian_filter(m.astype(np.float32), 11) > 0.5
    for what in (m, ~m):                                                              # (a place of its own or none: no crumbs of grass, none of sand)
        lab, _ = ndimage.label(what)
        few = np.bincount(lab.ravel())[lab] < 7000
        m[few & what] = ~m[few & what]
    L.sand |= m & ~L.water & ~L.face & ~L.lagoon
    L.free |= L.sand
    L.road &= ~L.sand


MUD = [(1560, 820, 330, 210), (1840, 560, 190, 190), (1790, 1060, 250, 150), (2010, 860, 130, 260), (2470, 760, 190, 220), (2540, 1060, 200, 130)]


def marsh(L):
    """What was the merfolk's marsh, before the people led the Wend off in a cut and shut the dike: it has split in three dry summers, white with the salt that the water left, and in its lowest places stands what there still is of it."""
    for q in MUD:
        L.dry_out(*q)
    L.sand &= ~L.cracked
    for q in ((1500, 900, 60, 24), (1590, 930, 52, 22), (1880, 700, 46, 20), (1770, 1010, 56, 22), (2520, 860, 48, 20), (1380, 740, 40, 18)):
        L.pour('flood', *q)


STAIRS = [(5470, 1480, 1560, 124), (4850, 1490, 1570, 74), (5960, 1500, 1580, 84), (5020, 1216, 1290, 84), (3000, 632, 736, 84), (1470, 536, 612, 76)]


def ways(L):
    """The road from Wickhaven down into the harbour, the one from Mossback to the Court, and the one that joins them, which nobody walks any more. Nothing on this map runs straight."""
    way, lane = L.way, L.lane
    way([*world.over('saltmere', 'north', W, H, 130, 'wickhaven'), (5800, 300), (5690, 520), (5730, 760), (5560, 960), (5466, 1090), (5456, 1240)], ROAD, rough=9)
    way([*world.over('saltmere', 'north', W, H, 130, 'mossback'), (190, 330), (340, 600), (560, 860), (740, 1160), (1040, 1380), (1360, 1470), (1700, 1430), (2050, 1510), (2330, 1440), (2600, 1310), (2900, 1260), (3220, 1290), (3520, 1400),
         (3820, 1520), (4120, 1600), (4380, 1596)], ROAD - 8, rough=9)
    for points, wide in PAVED:
        L.pave_way(points, wide, rough=5 if wide > DOOR + 10 else 3)
    L.pave_in([(round(SQUARE[0] + 128 * math.cos(i * math.tau / 12)), round(SQUARE[1] + 66 * math.sin(i * math.tau / 12))) for i in range(12)])
    for x, y in ((5450, 1400), (4836, 1452), (5540, 1830), (5540, 2110), (5540, 2310), (5900, 2110), (5890, 1850), (5900, 2390), (5020, 1330), (5420, 1680), (5560, 1680)):
        L.fillet((x - 70, y - 60, x + 70, y + 60), 11)
    L.streets = L.cobble.copy()
    for x, y, rx, ry in [(*PLAZA, 196, 86)] + [(x, base + (6 if name == 'school' else 3), h['im'].width / 2 + 20, 44 if name == 'palace' else 37) for name, h, x, base in shells()]:
        L.plinth([(round(x + rx * math.cos(i * math.tau / 12)), round(y + ry * math.sin(i * math.tau / 12))) for i in range(12)])
    for x, y in STALLS:
        L.plinth([(round(x + 56 * math.cos(i * math.tau / 12)), round(y - 4 + 28 * math.sin(i * math.tau / 12))) for i in range(12)])
    for points, wide in CAUSEWAYS:
        L.causeway(points, wide)
    way([(1010, 1366), (900, 1450), (826, 1540), (800, 1650), (800, 1730)], STREET - 12, rough=7)                                        # down to the Court
    way([(4352, 1604), (4320, 1690), (4336, 1800), (4300, 1900), (4320, 1990)], LANE, rough=5)                              # to the slip
    way([(5436, 1090), (5440, 960), (5300, 842), (5060, 800), (4860, 850), (4640, 880), (4470, 860)], LANE - 6, rough=6)                    # over the town, out to the fields
    way([(4470, 870), (4480, 680), (4440, 500)], LANE - 10, rough=5)
    way([(4440, 510), (4420, 300), (4300, 200)], LANE - 12, rough=5)
    way([(3430, 1366), (3452, 1520), (3470, 1740), (3450, 1880), (3360, 1990), (3240, 2040), (3110, 2110), (3060, 2240), (3044, 2400)], LANE, rough=7)                       # down to the beach, and out on the cape
    way([(3010, 1276), (2960, 1120), (3000, 950), (2960, 830), (3000, 740)], LANE - 6, rough=7)                              # up to the stair of the Downs
    # no road leads to a camp of the shadows: the tall grass does, along lanes that feet have trodden
    for points, wide in LANES:
        lane(points, wide)
    for x, y0, y1, wide in STAIRS:
        L.stair(x, y0, y1, wide)


# the harbour's streets
PAVED = [([(5456, 1190), (5450, 1290), (5456, 1400), (5470, 1486)], STREET + 10),                                             # in from Wickhaven, and down the great stair
         ([(5470, 1560), (5490, 1620), (5470, 1690), (5440, 1780)], STREET + 10),                                             # over the square to the quay
         ([(5440, 1420), (5290, 1428), (5130, 1422), (4980, 1420), (4840, 1428), (4740, 1420)], LANE),                        # Net Street, on the lower terrace,
         ([(4850, 1430), (4850, 1496)], DOOR + 30), ([(4850, 1566), (4852, 1640), (4850, 1720)], DOOR + 22),                  # with a stair of its own down to the quay,
         ([(5020, 1290), (5020, 1420)], DOOR + 26), ([(5020, 1197), (5020, 1224)], DOOR + 40),                                # and one up to the church
         ([(4530, 1598), (4586, 1640), (4630, 1700), (4690, 1764)], LANE),                                                    # from the bridge
         ([(5510, 1812), (5600, 1846), (5740, 1856), (5870, 1838), (5950, 1756), (5960, 1570)], LANE),                         # the eastern quarter: past the inn and up the stair,
         ([(5518, 2104), (5640, 2128), (5780, 2116), (5906, 2128)], LANE - 6),
         ([(5512, 2296), (5570, 2374), (5690, 2400), (5810, 2386), (5900, 2402), (5950, 2444)], LANE - 6),                   # and out to the light
         ([(5880, 1840), (5936, 1950), (5904, 2124), (5936, 2260), (5906, 2400)], LANE - 4),
         ([(5470, 1440), (5600, 1434), (5760, 1444), (5900, 1426), (5960, 1506)], LANE - 4),                                  # Captains' Row
         ([(5500, 1226), (5640, 1228), (5766, 1224), (5846, 1246), (5870, 1310), (5870, 1424)], LANE - 12)]                                  # and the lane behind it

# the Court's ways over the water
STALLS = [(892, 1838), (862, 1962)]
CAUSEWAYS = [([(800, 1826), (880, 1834)], LANE - 22), ([(750, 1944), (850, 1958)], LANE - 22), ([(800, 1726), (790, 1830), (742, 1930), (660, 2020), (600, 2070)], STREET - 16), ([(470, 1980), (470, 2040)], STREET - 10), ([(300, 2066), (246, 2026), (232, 1970), (216, 1938)], LANE - 20), ([(290, 2120), (230, 2136), (160, 2116)], LANE - 22),
             ([(376, 2160), (388, 2240), (374, 2300), (346, 2316)], LANE - 20), ([(520, 2166), (566, 2246), (562, 2324), (530, 2354)], LANE - 20), ([(600, 2136), (640, 2180), (680, 2214)], LANE - 20), ([(780, 2240), (806, 2350), (796, 2450), (756, 2488)], LANE - 22),
             ([(790, 2236), (860, 2300), (880, 2350), (910, 2370)], LANE - 22), ([(780, 2214), (880, 2180), (968, 2114)], LANE - 20), ([(1050, 2112), (1140, 2130), (1230, 2104)], LANE - 22), ([(1310, 2108), (1324, 2200), (1300, 2290), (1256, 2314)], LANE - 22)]
LANES = [([(360, 580), (450, 510), (540, 440), (622, 400)], TRAIL), ([(590, 900), (460, 930), (340, 890), (236, 900)], TRAIL), ([(1290, 1440), (1300, 1310), (1256, 1130)], TRAIL),
         ([(1256, 1130), (1330, 930), (1400, 760), (1470, 620)], TRAIL - 4), ([(1470, 530), (1460, 420), (1470, 300)], TRAIL), ([(1690, 1420), (1650, 1260), (1610, 1060), (1570, 820)], TRAIL),
         ([(1570, 820), (1740, 890), (1960, 1010)], TRAIL - 4), ([(1990, 1480), (2044, 1318)], TRAIL), ([(1960, 1010), (2030, 1160), (2044, 1318)], TRAIL - 6), ([(2620, 1300), (2650, 1160), (2590, 1030), (2606, 900)], TRAIL),
         ([(3000, 960), (3120, 990), (3262, 960)], TRAIL), ([(3000, 626), (2970, 480), (3000, 250)], TRAIL), ([(3060, 1290), (3090, 1420), (3050, 1606)], TRAIL), ([(3660, 1440), (3690, 1600), (3646, 1772)], TRAIL),
         ([(1740, 1440), (1790, 1600), (1840, 1790)], TRAIL), ([(1840, 1790), (1920, 1960), (2092, 2130)], TRAIL - 4),
         # the small creatures' places
         ([(5680, 540), (5560, 560), (5430, 510), (5300, 490)], TRAIL - 6), ([(4440, 640), (4320, 660), (4196, 640)], TRAIL - 8), ([(4470, 860), (4400, 960), (4270, 1030)], TRAIL - 8),
         ([(4430, 240), (4570, 270), (4760, 230)], TRAIL - 6), ([(860, 1480), (700, 1450), (530, 1400), (330, 1372)], TRAIL - 6), ([(1230, 1470), (1270, 1570), (1256, 1676)], TRAIL - 8)]


def crossings(L):
    """Bridges on the roads; planks wherever a way goes over water from north to south; and the piers of the harbour."""
    bridge(L, 4458, 1594, 150, ROAD - 14)                                            # the harbour's western gate
    bridge(L, 2322, 1444, 146, ROAD - 14)                                            # over the cut
    bridge(L, 936, 1336, 128, ROAD - 14)                                             # over the brook
    pier(L, 4790, 1822, 2040, 54)
    pier(L, 5060, 1806, 2120, 58)
    pier(L, 5074, 2062, 2160, 134)                                                   # (its head is broad, and somebody lives on it)
    pier(L, 5290, 1834, 1990, 50)
    for q in L.props:                                                                # (what stands on a pier belongs to it)
        if q['what'] in ('pier', 'post'):
            q['with'] = 'pier'


# ---- the harbour

TOWN = [(4560, 1330), (4600, 1000), (4700, 930), (5000, 900), (5300, 920), (5420, 1060), (5600, 1060), (5900, 1080), (6160, 1120), (6160, 2500), (6040, 2560), (5800, 2530), (5600, 2470), (5480, 2340), (5330, 2290), (5320, 1900), (4980, 2160),
        (4740, 2070), (4640, 1900), (4560, 1700), (4540, 1480)]


@functools.lru_cache(None)
def homes():
    """[name, house, x, foot]. It climbs up from its bay in two steps, and nobody stands in anybody's view: on the quay those who live by the sea, over their roofs Net Street, over that the great church between the mills."""
    i = Is
    return [
        # over it all
        ('church', i.church(), 5020, 1146),
        # Net Street, on the lower terrace, and Captains' Row
        ('step', i.stepped(1), 4672, 1376), ('lane', i.lane(1), 4862, 1378), ('steep', i.steep(1), 5163, 1378), ('seaglass', i.shop('glass', 3, 104), 5338, 1378),
        ('captain', i.stepped(2, 112, -1, 'lime', 'ochre'), 5630, 1386), ('dome', i.cube(3, 108, 78, 60, 'lime', 1, 'dome'), 5774, 1388), ('captain2', i.lane(2, -1), 6012, 1374),
        ('vault', i.vaulted(3, 78), 5640, 1186), ('sky', i.staired(2, 100, -1, 'sky'), 5776, 1188),
        # with their feet almost in the water
        ('boats', i.boathouses(0, 2), 4738, 1688), ('fish', i.shop('fish', 1), 4950, 1670), ('chandler', i.shop('rope', 2), 5090, 1672), ('master', i.master(), 5258, 1684),
        # the eastern quarter
        ('inn', i.keel_inn(), 5744, 1796), ('hill', i.cube(4, 92, 74, 58, 'lime', -1), 6068, 1790), ('ochre', i.cube(5, 96, 74, 60, 'ochre', 1, 'jars'), 5624, 2066), ('four', i.stepped(4, 116), 5780, 2068),
        ('rose', i.vaulted(4, 76, 72, 36, 'rose'), 6056, 2016), ('stair', i.staired(3), 6054, 2246), ('sail', i.shop('cloth', 4), 5654, 2332), ('dome2', i.cube(6, 112, 78, 60, 'lime', -1, 'dome'), 5808, 2334),
        ('light', i.light(), 6036, 2528),
        # over the river, by the slip
        ('smoke', i.vaulted(5, 76), 4092, 1800), ('boats2', i.boathouses(2, 2), 4198, 1940)]


def front(name, dx=0, dy=17):
    """The place before somebody's door."""
    h, x, base = next(q[1:4] for q in homes() + shells() if q[0] == name)
    return int(x + h['doors'][0] + dx), base + dy


def lamp(L, x, y, i=0):
    """The harbour's lantern: at night its pool lies right under it."""
    L.lamp(x, y - 2, 100, '#ffcc8c', up=44)
    return L.put(Sh.lamp(), x, y, (10, 7), lit=Sh.glows)


def orb(L, x, y, i=None):
    """And the Court's: a ball of glass in a shell, its light as cool as the water's."""
    L.put(Sh.orb_lamp(int(x) // 7 if i is None else i), x, y, (8, 5), lit=Sh.orbs)
    L.lamp(x, y - 2, 100, '#a8e4f4', up=46, strong=0.72)


def standing(L, box):
    """Whatever is put down in a town comes to stand beside the ways, not on them."""
    room = Room(L, box)

    def stand(im, x, y, block, **k):
        q = trim(im)
        at = room.near(x, y, *block[:2], high=q.height, broad=q.width)
        return L.put(im, *at, block, **k) if at else print(f'    no room for {getattr(im, "what", None)} at {x}, {y}')
    return stand, room


def mask(L, points):
    im = Image.new('1', (L.w, L.h))
    ImageDraw.Draw(im).polygon(L._curve(points + points[:1]), fill=1)
    return np.array(im)


def harbour(L):
    """Saltmere itself: white on its two terraces, the square with the ship of gold, the church over all of it."""
    inside = mask(L, TOWN)
    L.town |= inside
    L.free |= inside
    for name, h, x, base in homes():
        home(L, h, x, base, slack=2, drum=name == 'light', lamp=name not in ('boats', 'smoke', 'boats2'), paved=name not in ('smoke', 'boats2', 'light'), far=name not in ('boats', 'fish', 'chandler', 'master', 'church'))
    put, move = L.put, L.move
    x, y = SQUARE
    put(Sh.column(), x + 52, y + 36, (74, 30), what='monument')                                 # (beside the way from the stair to the water, not on it)
    for dx, dy, way, i in ((-112, 14, 'right', 1), (122, 10, 'left', 2), (74, -36, 'down', 0)):
        put(Sh.seat(i, way), x + dx, y + dy, (40, 9) if way == 'down' else (18, 16), form=8)
    put(Sh.gateway(), 5456, 1236, None, what='gate', form='flat')                              # one walks through under it
    for s in (-1, 1):
        L.footing('gate', 5456 + s * 66, 1236, 20, 10)
    for x, y, wheel in ((4718, 1056, 0), (4814, 1126, 3), (5276, 1110, 5)):                     # the mills on the edge of the upper terrace, where the wind is
        mill(L, x, y, wheel)
    stand, room = standing(L, (4560, 920, 6140, 2540))
    for im, x, y, b in ((Sh.well(), 5560, 1990, (40, 18)),
                        (Sh.jars(1, 2), 5610, 1690, (26, 8)),
                        (Sh.net(0), 5880, 2190, (60, 20)), (Sh.net(1), 5560, 2440, (60, 20)), (Sg.upturned('blue', 1), 5720, 2478, (80, 18)), (T.pump(), 5960, 2340, (16, 8)), (Sh.jars(2, 2), 5960, 2060, (26, 8)),
                        (T.signpost(2), 5560, 1770, (8, 6)), (T.cart(0), 5620, 1040, (60, 18, -14)), (Sh.driftwood(1), 5890, 2540, (46, 8)),
                        (Sh.parasol(1), 5830, 2510, (54, 14)), (Sh.jars(4, 1), 4902, 1204, (12, 7)), (Sh.jars(7, 1), 5138, 1204, (12, 7))):
        stand(im, x, y, b, form=10)
    for x, y, i in ((5392, 1250, 0), (5530, 1262, 1), (5400, 1480, 0), (5548, 1478, 0), (5962, 1950, 0), (5590, 1772, 1), (5890, 1470, 1), (5720, 2130, 0), (5600, 2370, 1), (4984, 1206, 1), (5066, 1300, 0)):
        stand(Sh.bougain(i, 0.9 if i else 1.0), x, y, (36, 12))
    for x, y, i in ((4890, 1100, 0), (4868, 1060, 1), (5152, 1120, 1), (5168, 1150, 0), (5556, 1120, 0), (5740, 1130, 1), (5960, 1140, 0)):                                                         # cypresses behind the church and over Captains' Row
        stand(Sh.cypress(i, 1.0 if i == 0 else 0.84), x, y, (14, 8))['tree'] = True
    for x, y, i in ((4960, 980, 0), (5060, 990, 1), (5290, 980, 2), (4840, 1010, 3), (5930, 1230, 1), (6090, 1220, 0), (5560, 1306, 3), (6090, 1560, 2), (5880, 1600, 0), (6110, 1900, 1)):
        q = stand(Sh.olive(i, 1.0 - i % 3 * 0.08), x, y, (18, 11))
        if q:
            q['tree'] = True
    for x, y, i in ((5990, 1660, 1), (5720, 2200, 2), (5980, 2130, 3), (5560, 2230, 4), (5900, 2300, 5), (5640, 2500, 1), (5780, 2532, 0), (5950, 2532, 2), (6100, 2420, 3), (4620, 1560, 4), (4880, 1590, 5)):
        q = stand(PALMS[i % 6], x, y, (12, 9, -16 if i % 2 == 0 else 16))
        if q:
            q['tree'] = True
    for i, x in enumerate((4990, 5120, 5284, 5600, 5740)):                                        # and seats at its edge, from which one sees the whole bay
        put(Sh.seat(i), x, int(np.nonzero(L.face[1400:, x])[0][0]) + 1397, (40, 9), form=8)
    for i, x in enumerate((4800, 5250, 4944, 5180, 5350, 5650, 5830, 6090)):                        # bougainvillea that hangs over the walls
        ys = np.nonzero(L.face[:, x] & L.limed[:, x])[0]
        top = ys[ys < 1300][0] if i < 2 else ys[ys > 1400][0]
        put(Sh.cascade(i, 40 + i % 3 * 5), x, int(top) + 42 + i % 3 * 5, None, sun=False)
    for x, y, i in ((5960, 2200, 1),):
        hang(L, inside, 'washing' if i else 'washing-2', x, y, 92, 46)
    lit = []
    for x, y in ((5396, 1390), (5396, 1180), (5516, 1180), (5526, 1390), (5330, 1464), (5020, 1464), (4740, 1464), (4908, 1620), (4960, 1180), (5080, 1180), (5600, 1470), (5830, 1470), (5400, 1660), (5610, 1620), (5560, 1880), (5840, 1890), (5990, 1740), (5900, 2010),
                 (5560, 2150), (5730, 2090), (5960, 2170), (5560, 2320), (5730, 2440), (5870, 2340), (5960, 2300), (5990, 1600)):
        at = room.near(x, y, 12, 8, high=60, along=True)
        if at and all(math.dist(at, q) > 92 for q in lit):
            lamp(L, *at)
            lit.append(at)


def mill(L, x, y, i=0):
    """A windmill, its wheel turning before it."""
    L.put(Is.windmill(i)['im'], x, y, (62, 28), lit=P.PANES, what='house').update(roof=False)
    L.move('jibs', x, y - Is.HUB, foot=y + 2)
    L.free[y - 150:y + 30, x - 70:x + 70] = True
    L.homes.append((x, y))


def quay(L):
    """Along the water: what a harbour lives by, and room to walk between it and the houses."""
    put = L.put
    put(Sg.crane().transpose(Image.FLIP_LEFT_RIGHT), 5372, 1996, (46, 20, 24), what='monument')
    for im, x, y, b in ((Sh.bollard(), 4716, 1842, (12, 6)), (Sh.bollard(), 4862, 1800, (12, 6)), (Sh.bollard(), 4946, 1794, (12, 6)), (Sh.bollard(), 5140, 1798, (12, 6)), (Sh.bollard(), 5226, 1812, (12, 6)), (Sh.bollard(), 5354, 1930, (12, 6)),
                        (Sh.bollard(), 5352, 2080, (12, 6)), (Sh.bollard(), 5364, 2200, (12, 6)), (Sh.crates(0), 4900, 1786, (52, 14)), (Sh.rope(), 4990, 1784, (26, 9)), (Sh.crates(1, 3), 5190, 1798, (52, 16)),
                        (Sh.stall('fish', 0), 5480, 1926, (80, 16)), (Sh.stall('fruit', 1), 5478, 2060, (80, 16)), (Sh.stall('sponge', 2), 5476, 2200, (80, 16)), (Sh.seat(0, 'up'), 5096, 1786, (40, 9)), (Sh.parasol(0), 5430, 2296, (54, 14)), (Sh.parasol(1), 5340, 1770, (54, 14)), (Sh.parasol(2), 4858, 1766, (54, 14))):
        put(im, x, y, b, form=10)
    for x, y in ((4806, 1784), (5030, 1776), (5148, 1776), (5512, 1990), (5364, 2050), (5512, 2150), (5376, 2250)):
        lamp(L, x, y)
    # on the piers, and alongside
    put(Is.cube(9, 62, 44, 50, 'lime', 1, 'none', False)['im'], 5098, 2126, (58, 20), lit=P.PANES, what='house').update({'roof': True, 'box': (40, 0), 'wet': True, 'with': 'pier'})
    L.homes.append((5083, 2126))
    for im, x, y in ((Sh.crates(2, 2), 5072, 1900), (Sh.rope(1), 4774, 2026), (Sh.crates(3, 2), 5284, 1960), (Sh.bollard(), 4810, 2030), (Sh.bollard(), 5012, 2130), (Sh.bollard(), 5310, 1980)):
        put(im, x, y, (18, 6), form=8)['with'] = 'pier'
    for x, y in ((4772, 1858), (5040, 1950), (5272, 1888)):
        lamp(L, x, y)['with'] = 'pier'
    for im, x, y in ((Sg.moored('red', 0), 4908, 1946), (Sg.moored('blue', 1, True), 4946, 2072), (Sg.moored('white', 2), 5190, 1990), (Sg.dinghy('yellow'), 4706, 1966), (Sg.dinghy('white', 1, True), 5198, 2090), (Sg.dinghy('blue', 2, True), 4700, 2070)):
        afloat(L, im, x, y)


def afloat(L, im, x, y):
    """What swims throws no shadow on the ground, and nobody can walk into it."""
    q = L.put(im, x, y, None, what='boat', sun=False)
    q['wet'] = True
    return q


def slip(L):
    """Over the river: where boats are hauled out on the sand, and fish is smoked, because nobody in the town wanted the smell."""
    for im, x, y, b in ((Sg.rowboat('red', 1, 'nets', True), 4394, 2012, (70, 16)), (Sg.rowboat('blue', 0), 4244, 2016, (70, 16)), (Sg.upturned('green'), 4076, 1956, (80, 18)), (Sh.net(0), 3970, 1880, (60, 20)), (Sh.net(2), 4410, 1880, (60, 20)),
                        (Sh.rack(), 3990, 1750, (84, 12)), (Sh.crates(0, 3), 4250, 1812, (52, 16)), (Sh.jars(5, 2), 4176, 1800, (26, 8)), (Sh.seat(2), 4390, 1712, (40, 9))):
        L.put(im, *beside(L, x, y, *b[:2]), b, form=10)
    L.move('campfire', 4326, 1972, block=(36, 14), when=['night'])                    # of driftwood, when the lamps are lit
    L.lamp(4326, 1968, 150, '#ffc070', 14, 0.85)
    for x, y in ((4370, 1680), (4280, 1850), (4290, 1560)):
        lamp(L, *beside(L, x, y, 12, 8))


# ---- the Court

@functools.lru_cache(None)
def shells():
    """The houses of the merfolk [name, house, x, foot], each on its platform in the lagoon."""
    c = Co
    return [
        ('palace', c.palace(), PLAZA[0], 1966), ('whelk', c.whelk(1), 170, 1930), ('limpet', c.limpet(1), 112, 2106), ('school', c.school(1), 232, 2312), ('scallop', c.scallop(1), 484, 2350), ('clam', c.clam(1), 736, 2220),
        ('nautilus', c.nautilus(1), 690, 2484), ('scallop2', c.scallop(2, c.TEAL, 31, 62, 8, 36), 944, 2366), ('whelk2', c.whelk(2, c.SCALE['coral'], 26, 84, 74, 4), 1010, 2106), ('scallop3', c.scallop(3, c.AMBER, 38, 68, 10, 46), 1268, 2096),
        ('limpet2', c.limpet(2, c.CORAL), 1216, 2310)]


COURT = [(20, 1860), (120, 1760), (260, 1710), (560, 1690), (700, 1650), (880, 1650), (1000, 1780), (1180, 1810), (1330, 1900), (1430, 2030), (1460, 2240), (1400, 2420), (1180, 2530), (980, 2580), (700, 2610), (420, 2580), (180, 2530), (40, 2480), (10, 2200)]


def court(L):
    """The Court: the palace over its plaza with the fountain, ten houses that were shells, and the lagoon for a street. Nothing stands on dry land here but those who have come to visit."""
    inside = mask(L, COURT)
    L.town |= inside
    L.free |= inside
    for name, h, x, base in shells():
        home(L, h, x, base, lit=Co.lit, lamp=True, far=False, drum=name not in ('palace', 'school', 'nautilus'))
    for dx in (-46, 46):                                                             # the orbs beside the palace's stair, and the pearl that the Court reads by
        L.lamp(PLAZA[0] + dx, 1972, 84, '#a8e4f4', up=24, strong=0.7)
    L.lamp(736, 2222, 170, '#f4f0dc', up=108, strong=0.8)
    put = L.put
    put(Sh.shellgate(), 800, 1716, None, what='gate', form='flat')
    for s in (-1, 1):
        L.footing('gate', 800 + s * 54, 1716, 15, 9)
    x, y = PLAZA
    L.move('fountain-shell', x, y + 22, block=(88, 38))
    for dx, dy, i, way in ((-146, 4, 0, 'right'), (146, 4, 1, 'left'), (-84, 66, 0, 'up'), (84, 66, 0, 'up')):
        put(Sh.seat(i, way), x + dx, y + dy, (40, 9) if way == 'up' else (18, 16), form=8)
    for im, x, y in ((Sh.shellstall('pearls'), *STALLS[0]), (Sh.shellstall('weed', 1), 330, 2052), (Sh.shellstall('glass', 2), *STALLS[1])):
        put(im, x, y, (72, 16), form=10)
    got = []
    for i, (x, y) in enumerate(((746, 1796), (838, 1760), (778, 1880), (610, 2010), (330, 2150), (610, 2150), (300, 2000), (400, 2290), (560, 2296), (640, 2200), (812, 2240), (700, 2350), (880, 2290), (930, 2140), (1130, 2130), (1200, 2160), (1268, 2240), (150, 2180), (760, 2500))):
        at = brink(L, x, y)
        if at and all(math.dist(at, q) > 70 for q in got) and not L.hides(Sh.orb_lamp(i), *at):
            orb(L, *at, i)
            got.append(at)
    gardens(L, inside)


def brink(L, x, y):
    """The nearest place in the water right beside a platform or a causeway: there the lamps stand."""
    box = np.s_[max(0, y - 70):y + 70, max(0, x - 80):x + 80]
    edge = ndimage.distance_transform_edt(~L.cobble[box])
    ys, xs = np.nonzero((edge > 11) & (edge < 17) & L.lagoon[box])
    if not len(ys):
        return None
    ys, xs = ys + max(0, y - 70), xs + max(0, x - 80)
    i = np.argmin(np.hypot(xs - x, ys - y))
    return int(xs[i]), int(ys[i])


REEFS = [('horn', 'red', 1.0), ('brain', 'amber', 1.0), ('table', 'rose', 1.0), ('tube', 'amber', 1.0), ('brain', 'teal', 0.8), ('horn', 'amber', 0.84), ('brain', 'rose', 0.9), ('tube', 'cream', 0.9), ('horn', 'rose', 0.9), ('table', 'teal', 0.84), ('brain', 'red', 1.1)]


def gardens(L, inside):
    """Coral grows in the sea ("Coral does not grow on grass, have some basic knowledge please", the user, 2027-01-02): in gardens on the floor of the lagoon, several kinds close together and then nothing for a while, and along the outer reef, where the
    waves break. Between them stands sea grass."""
    wet = L.lagoon
    deep = ndimage.distance_transform_edt(wet)                                         # (so far from any platform, causeway or shore)
    full = np.zeros((L.h, L.w), bool)
    for q in L.props:
        x, b, w, h = q['pos'][0], q['base'], *q['im'].size
        full[max(0, b - h):b + 16, max(0, x - 8):x + w + 8] = True
    for x, base in L.homes:
        full[base:base + 54, max(0, x - 40):x + 40] = True
    ok = (deep > 24) & ~full
    r, spots, n = np.random.default_rng(7), [], 0
    ys, xs = np.nonzero(ok & (deep > 40) & (L.Y < 2590))
    for i in r.permutation(len(ys)):
        x, y = int(xs[i]), int(ys[i])
        if len(spots) < 17 and all(math.hypot(x - a, (y - b) * 1.3) > 168 for a, b in spots):
            spots.append((x, y))
    taken = []

    def grow(im, x, y):
        nonlocal n
        here = np.s_[max(0, y - im.height + 4):y + 4, max(0, x - im.width // 2):x + im.width // 2]
        if 0 <= x < L.w and 0 <= y < L.h and ok[y, x] and wet[here].all() and not full[here].any() and all(abs(x - a) > (w + im.width) / 2 * 0.9 or abs(y - b) > 9 for a, b, w in taken) and not L.hides(im, x, y):
            L.put(im, x, y, None, what='coral', sun=False)['wet'] = True
            taken.append((x, y, im.width))
            n += 1
    for j, (x, y) in enumerate(spots):
        for k in range(int(r.integers(4, 8))):
            kind, c, big = REEFS[(j * 3 + k) % len(REEFS)]
            t, d = k * 2.4 + j, 30 * math.sqrt(k / 2)
            grow(Sh.reef(kind, j * 7 + k, c, big), int(x + d * math.cos(t) * 1.3), int(y + d * math.sin(t) * 0.7))
        for k in range(int(r.integers(2, 5))):
            t = k * 1.9 + j
            grow(Sh.kelp(k + j, 22 + k * 4), int(x + 62 * math.cos(t)), int(y + 34 * math.sin(t)))
    rim = wet & (ndimage.distance_transform_edt(~L.sea) < 46) & (ndimage.distance_transform_edt(~L.sea) > 16)            # the outer reef
    ys, xs = np.nonzero(rim & ok)
    last = []
    for i in r.permutation(len(ys)):
        x, y = int(xs[i]), int(ys[i])
        if all(math.hypot(x - a, y - b) > 62 for a, b in last):
            last.append((x, y))
            if len(last) % 3 == 0:
                grow(Sh.rock(len(last) % 5, 40 + len(last) % 4 * 9, 30 + len(last) % 3 * 6), x, y)
            else:
                kind, c, big = REEFS[len(last) % len(REEFS)]
                grow(Sh.reef(kind, 90 + len(last), c, big), x, y)
    print(f'  {n} corals, rocks and stands of sea grass in the lagoon')


# ---- between the two

def fields(L):
    """The people's new fields, on ground that the merfolk say is sea that is only asleep: grain, potatoes, and vines wound into nests on the sand. Three mills keep it dry."""
    put = L.put
    for i, (x, y) in enumerate(((4310, 430), (5026, 690), (4226, 930))):
        mill(L, *beside(L, x, y, 62, 28), i * 2 + 1)
    for x, y, w, h, k in ((4560, 510, 150, 100, 0), (4560, 660, 170, 96, 1)):
        L.field(x, y, w, h)
        for j in range(y + 14, y + h - 2, 16):
            for i in range(x + 10, x + w - 6, 15 if not k else 13):
                put(Sg.potato((i + j) % 3) if not k else WHEAT[(i + j) % 2], i + (j * 5) % 4, j, None)
    for x, y, cols, rows in ((4790, 520, 5, 4), (4790, 668, 4, 4)):
        L.spread(x + cols * 20, y + rows * 15, cols * 27, rows * 21, 'sand')
        L.planted[y - 34:y + rows * 30 + 8, x - 30:x + cols * 42 + 30] = True
        for j in range(rows):
            for i in range(cols):
                put(Sh.vine((i * 3 + j) % 4), x + i * 42 + j % 2 * 18, y + j * 30, None)
    home(L, Is.cube(8, 100, 74, 56, 'lime', 1, 'jars'), 5140, 762, paved=False, slack=2)
    for im, x, y, b in ((T.cart(3), 4560, 930, (60, 18, -14)), (Sh.jars(6, 3), 5226, 766, (38, 9)), (T.signpost(1), 5400, 1010, (8, 6))):
        put(im, *beside(L, x, y, *b[:2]), b, form=10)
    for x, y in ((4760, 890), (5120, 850)):
        lamp(L, *beside(L, x, y, 12, 8))


WHEAT = [F.tuft(61, F.GOLD, 8, 13), F.tuft(62, F.GOLD, 7, 11)]


def coast(L):
    """Out on the cape the Tide Beacon, dark; before the harbour's mouth the reef and the three boats that came back alone."""
    L.put(Sh.beacon(), *BEACON, (86, 38), what='monument')
    for i, (x, y, w, h) in enumerate(((4236, 2136, 58, 44), (4318, 2186, 70, 50), (4150, 2112, 44, 34), (4400, 2236, 52, 40), (4250, 2240, 62, 46), (3340, 2380, 92, 66), (3404, 2414, 50, 38), (2860, 2390, 46, 36), (1640, 2540, 60, 44), (2420, 2290, 54, 40))):
        q = L.put(Sh.rock(i, w, h), x, y, None, what='boulder', sun=False)
        q['wet'] = True
    for i, (x, y) in enumerate(((4470, 2190), (4590, 2150), (4560, 2270))):
        afloat(L, Sg.sunk(i, i == 1), x, y)


PALMS = [Sh.palm(i, b) for i, b in ((0, 1.0), (1, 1.0), (2, 0.9), (3, 1.06), (4, 0.94), (5, 0.86))]


def palms(L, seed=4):
    """Coconut palms along the whole beach, in twos and threes with air between the groups, and what has fallen from them ("beach should have coconut trees", the user, 2027-01-02)."""
    r = np.random.default_rng(seed)
    wet = ndimage.distance_transform_edt(~L.water)
    no = L.water | L.solid | L.face | L.road | L.cobble | L.stairs
    for m in L.liquids.values():
        no |= m
    for q in L.props:
        x, y = q['pos'][0] + q['im'].width // 2, q['base']
        w = q['im'].width // 2 + 20
        no[max(0, y - max(26, q['im'].height)):y + 92 * (q['what'] == 'house') + 14, max(0, x - w):x + w] = True
    for x, base in L.homes:
        no[base:base + 110, max(0, x - 60):x + 60] = True
    for name, x, y, rad, *_ in GROUNDS:                                                # (not in a camp, but at its edge)
        no |= np.hypot((L.X - x) / (rad * 1.04), (L.Y - y) / (rad * 0.74)) < 1
    for _, x, y in LAIRS:
        no |= np.hypot((L.X - x) / 170, (L.Y - y) / 110) < 1
    clear = ndimage.distance_transform_edt(~no)
    shore_ = np.minimum(ndimage.distance_transform_edt(~L.sea), ndimage.distance_transform_edt(~L.lagoon))
    ok = L.sand & (wet > 22) & (clear > 8) & (L.X > 60) & (L.X < W - 60) & (L.Y > 1100) & ~L.town
    like = noise((H, W), 60, 31) + 0.16 * np.exp(-((shore_ - 90) / 110) ** 2)              # where a group stands, and where the beach lies open: most of them not far from the water
    ys, xs = np.nonzero(ok & (like > 0.70))
    got, why = [], [0, 0]
    for i in r.permutation(len(ys)):
        x, y = int(xs[i]), int(ys[i])
        if len(got) >= 74:
            break
        if any(math.hypot(x - a, (y - b) * 0.8) < 50 for a, b in got) or sum(math.hypot(x - a, y - b) < 150 for a, b in got) > 3:      # (never more than three or four together, and no two at one place)
            continue
        k = len(got) % 6
        if L.hides(PALMS[k], x, y):
            why[0] += 1
            continue
        L.put(PALMS[k], x, y, (12, 9, -16 if k % 2 == 0 else 16))['tree'] = True
        got.append((x, y))
        if r.random() < 0.3:
            L.put(Sg.coconut(len(got)), x + int(r.integers(-26, 27)), y + int(r.integers(6, 18)), None)
    print(f'  {len(got)} coconut palms on the beach ({why[0]} places would have hidden something)')


def roadside(L):
    """Along the Fogbound Road the lamps are out. Both towns say that the other one should light them."""
    for i, (x, y) in enumerate(((240, 420), (420, 690), (640, 1020), (880, 1230), (1190, 1400), (1480, 1400), (1800, 1410), (2180, 1420), (2460, 1330), (2760, 1220), (3080, 1210), (3380, 1290), (3640, 1420), (3900, 1480), (4140, 1540))):
        L.put(P.lamp_post(), *beside(L, x, y, 8, 6), (6, 4))
    for im, x, y, b in ((T.signpost(0), 1060, 1300, (8, 6)), (T.signpost(3), 3560, 1360, (8, 6)), (T.signpost(1), 2880, 1210, (8, 6)), (goods.wagon(1), 2740, 1400, (80, 20)), (Sh.driftwood(1), 2460, 2140, (46, 8)), (Sg.planks(0), 2700, 2040, (46, 10)),
                        (Sh.driftwood(0), 1760, 2360, (46, 8)), (Sh.driftwood(2), 3960, 1940, (46, 8)), (Sg.rowboat('yellow', 4), 3560, 1950, (70, 16)), (Sg.rowboat('blue', 6, None, True), 2620, 2030, (70, 16))):
        L.put(im, *beside(L, x, y, *b[:2]), b, form=10)
    for i, x in enumerate((2038, 2072, 2106, 2142, 2178, 2200)):                         # the tip of land between the Wend's two arms: nobody gets there, so rocks lie on it
        L.put(F.boulder(330 + i, 42, 30), x, 24 - i % 2 * 5, (40, 22))
    r = np.random.default_rng(8)                                                        # and what the tide leaves, here and there along the beach
    d = ndimage.distance_transform_edt(~L.sea)
    ys, xs = np.nonzero(L.sand & (d > 20) & (d < 60) & ~L.town)
    for i in r.permutation(len(ys))[:44]:
        L.stamp(Sh.shells(int(r.integers(0, 6))), int(xs[i]) - 12, int(ys[i]) - 8)


PINES = [Sg.pine(i, b) for i, b in ((0, 1.0), (1, 0.88), (2, 1.0), (3, 0.78))]
OLIVES = [Sh.olive(i, b) for i, b in ((0, 1.0), (1, 0.9), (2, 1.0), (3, 0.82))]


def nature(L, rng, group):
    """Dry land by the sea: olives in the hills, stone pines over the coast, all of them in groups, and between the groups nothing but sand and short grass to run on. Here and there an agave or a prickly pear."""
    near = noise((H // 8, W // 8), 9, 78 + L.seed)
    at = lambda n, x, y: n[min(H // 8 - 1, max(0, int(y) // 8)), min(W // 8 - 1, max(0, int(x) // 8))]
    dark = lambda x, y: L.grove[min(H - 1, max(0, int(y))), min(W - 1, max(0, int(x)))]
    L.free |= L.sand
    L.show_all()
    room, taken = L.room(), {}
    low = lambda x, y: y > 900 or 2500 < x < 3500
    high = lambda x, y: not low(x, y)

    def stand(where):                                                              # how likely a tree is: sure in the middle of a group, none far from it
        return lambda x, y: 0 if not dark(x, y) or not where(x, y) else 0.94 if at(group, x, y) > 0.63 else 0.010
    wood = lambda f, kinds, gap, s, **k: L.wood(f, kinds, gap, room, taken=taken, seed=s, **k)
    close = dict(off=20, stray=0.28)
    trees = wood(stand(low), [(t, 3) for t in PINES] + [(OLIVES[1], 1)], 60, 1, **close) + wood(stand(high), [(t, 2.4) for t in OLIVES] + [(PINES[1], 0.7), (Sh.cypress(0), 0.5)], 58, 2, **close)
    fill = {}
    for q in L.props:                                                              # nothing small grows into a trunk
        if q.get('tree'):
            fill.setdefault((int(q['pos'][0] + q['im'].width / 2) // 32, q['base'] // 32), []).append((q['pos'][0] + q['im'].width / 2, q['base']))
    bushes = [(Sh.agave(0, 0.8), 1.0), (Sg.marram(0), 1.6), (F.twig(1), 0.4)]
    print(f'  {trees} trees,', undergrowth(L, rng, group, near, fill, room, bushes, grass=[(Sg.marram(1), 2), (Sg.marram(3), 1)], blooms=[[Sg.thrift(i) for i in range(3)], [Sg.holly(i) for i in range(3)]], much=lambda x, y: 0.90))
    dunes(L)


def dunes(L):
    """On the sand: marram in a few drifts, an agave, a prickly pear. Most of it is sand."""
    r = np.random.default_rng(21)
    d = ndimage.distance_transform_edt(~(L.water | L.lagoon))
    no = L.road | L.cobble | L.water | L.solid | L.face | L.town | L.trod | L.stairs
    for m in L.liquids.values():
        no |= m
    for x, y, w, h in L.blocks + L.thin:
        no[max(0, y - 6):y + h + 8, max(0, x - 6):x + w + 6] = True
    for x, y in L.spots:
        no[max(0, y - 30):y + 26, max(0, x - 26):x + 26] = True
    for name, x, y, rad, *_ in GROUNDS:
        no |= np.hypot((L.X - x) / rad, (L.Y - y) / (rad * 0.68)) < 1.02
    for _, x, y in LAIRS:
        no |= np.hypot((L.X - x) / 150, (L.Y - y) / 100) < 1
    tall = np.repeat(np.repeat(L.tall > 0, 8, 0), 12, 1)
    no[:tall.shape[0], :tall.shape[1]] |= tall[:H, :W]
    patch = noise((H, W), 30, 77)
    clear = ndimage.distance_transform_edt(~no)
    ys, xs = np.nonzero(L.sand & ~no & (d > 46) & (patch > 0.66))
    kinds, got, n = [Sg.marram(0), Sg.marram(1), Sg.marram(2), Sg.holly(1), Sg.marram(3), Sg.marram(4)], {}, 0
    for i in r.permutation(len(ys))[:6000]:
        x, y = int(xs[i]), int(ys[i])
        c = (x // 18, y // 14)
        if any((c[0] + a, c[1] + b) in got for a in (-1, 0, 1) for b in (-1, 0, 1)) and r.random() < 0.84 or c in got or n > 260:
            continue
        im = kinds[int(patch[y, x] * 90) % 6]
        if not L.hides(im, x, y):
            got[c] = 1
            L.put(im, x, y, None)
            n += 1
    big, ys, xs = [], *np.nonzero(L.sand & (clear > 26) & (d > 60) & (L.X > 60) & (L.X < W - 60) & (L.Y > 60))
    for i in r.permutation(len(ys)):
        x, y = int(xs[i]), int(ys[i])
        if len(big) >= 54:
            break
        if all(math.hypot(x - a, y - b) > 190 for a, b in big):
            k = len(big)
            im = Sh.prickly(k) if k % 3 == 0 else Sh.agave(k % 4, 1.0 - k % 3 * 0.12)
            if not L.hides(im, x, y):
                L.put(im, x, y, (int(im.width * 0.5), 9) if k % 3 == 0 else None)
                big.append((x, y))
    print(f'  {n} tufts on the sand, {len(big)} agaves and prickly pears')


# ---- those who live there

DAY, NOON, EVE = 'day', 'afternoon', 'night'


def beasts():
    """[kind, x, y, how far it strays]"""
    got = [dict(kind=k, at=[x, y], r=r) for k, x, y, r in (('cat-white', 4990, 1704, 0), ('cat-red', 5350, 1740, 0), ('cat-red', 4290, 1850, 0), ('cat-white', 5760, 1880, 0), ('cat-red', 5590, 1440, 0), ('sheep', 5880, 1126, 40), ('sheep', 5960, 1106, 40),
                                                           ('sheep', 4600, 930, 36), ('sheep', 4660, 960, 36), ('hen', 5090, 782, 24), ('hen', 5190, 786, 24), ('rooster', 5050, 760, 22), ('chick', 5100, 790, 16), ('chick', 5112, 786, 16), ('hen', 5990, 2070, 30), ('hen', 6090, 2310, 30),
                                                           ('sheep', 3880, 1080, 40), ('sheep', 5560, 300, 40), ('sheep', 5620, 340, 40))]
    for x, y, n in ((5470, 1700, 5), (4900, 1740, 4), (5150, 1752, 4), (5440, 2000, 5), (5960, 2460, 3), (4330, 1990, 4), (470, 2170, 4), (1290, 2150, 3)):
        got += [dict(kind='dove', at=[x + int(26 * math.sin(i * 2.4)), y + int(15 * math.cos(i * 2.4))], r=12) for i in range(n)]
    got += [dict(kind='duck', at=[x, y], r=r, swims=True) for x, y, r in ((960, 1600, 20), (936, 700, 16), (4420, 1480, 16), (3640, 200, 16), (4560, 1800, 20), (4760, 2110, 30), (5160, 2160, 40))]
    got += [dict(kind='butterfly-' + c, at=[x, y], r=40) for c, x, y in (('gold', 5140, 1330), ('blue', 5860, 1380), ('gold', 4640, 740), ('blue', 380, 2230), ('gold', 1240, 2010), ('blue', 840, 2560), ('gold', 5700, 2190), ('blue', 4870, 1390), ('gold', 250, 1970))]
    at = {g[0]: g for g in GROUNDS}                                                  # crows circle over a camp: one sees them from afar
    for n, many in (('The Black Cliff', 3), ('The Wreck of the Patience', 2), ('The Cold Beacon', 2)):
        got += [dict(kind='crow', at=[at[n][1] + i * 26 - 20, at[n][2] - 10 + i * 14], r=56 + i * 17) for i in range(many)]
    for q in got:                                                                    # who sleeps at night, who minds the rain
        if not q['kind'].startswith(('cat', 'duck', 'sheep')):
            q['when'] = ['day', 'afternoon']
        if q['kind'].startswith('butterfly'):
            q['dry'] = True
    return got


def folk():
    """Who does what, by the hours; and what they say to Lio. The harbour talks loudly about the Court and the Court quietly about the harbour, and each of them misses the other."""
    p = lambda who, stops, says, when=None, speed=28, dry=False: dict(sheet=f'npc/saltmere/{who}.png', stops=stops, says=says, speed=speed, **({'when': when} if when else {}), **({'dry': True} if dry else {}))

    def still(who, x, y, way, says, **k):
        q = p(who, None, says, **k)
        del q['stops'], q['speed']
        return {**q, 'pos': [x, y], 'dir': way}
    light = [DAY, NOON]
    return [
        # the harbour's watch: at both gates, by the light, and one on his round
        still('osk', 5512, 1398, 'left', ['Saltmere. Mind the nets.', 'Name? Trade? Never mind. You look honest. Or hungry.']),
        still('runa', 4366, 1566, 'left', ['The fog starts where my lamp ends.', 'The last one who took that road was a caravan. Was.']),
        still('ebba', 5866, 2450, 'down', ['If anything green looks out of the water, I ring.', 'I rang twice. Both times it was seaweed.']),
        p('torvin', [[5440, 1900, 6000, 'left'], [5560, 1858, 5000, 'right'], [5910, 2130, 5000, 'down'], [5540, 2310, 6000, 'left']], ['All quiet. I don\'t trust it.', 'The water is flat as a plate. Something is eating from it.']),
        # round the square and the quay
        p('dunn', [[*front('master'), 9000, 'down'], [5200, 1776, 9000, 'down'], [5420, 1716, 7000, 'right']], ['Eleven ships. Nine. I had eleven!', 'A letter under a white flag? I don\'t read letters under white flags.'], light, 30),
        p('pell', [[*front('chandler'), 12000, 'down'], [5016, 1764, 7000, 'down']], ['Rope, tar, biscuits, lamp oil. What the sea takes, I sell again.', 'A lantern like yours? They don\'t make those.'], light, 24),
        still('tove', 4906, 1706, 'down', ['Fresh! Fresh! It blinked at me this morning!', 'No merfolk pearls here. Ask elsewhere. Quietly.'], when=light),
        still('silke', 5462, 2230, 'down', ['Tea. With salt. Everything here is with salt.', 'I wash for three ships. Two of them still come home.'], when=light),
        p('tam', [[5400, 2010, 5000, 'left'], [5350, 1756, 3000, 'up'], [5600, 1856, 4000, 'up'], [4980, 1764, 4000, 'down']], ['Mind your toes!', 'The crane is stuck. So they have me.'], light, 40),
        p('merrin', [[4790, 2010, 16000, 'left'], [4806, 1880, 9000, 'right'], [4740, 1760, 7000, 'up']], ['I don\'t go out in that fog. My father did.', 'The nets on the reef aren\'t ours. I told Dunn. He shouted.'], light, 26),
        still('barnaby', 5030, 2122, 'left', ['Shh. This one and I have known each other for years.', 'Forty years on this pier. It used to be longer.']),
        still('corky', 5842, 1990, 'up', ['Over, under, through. Like that. For sixty years.', 'A net is only holes that hold hands.'], when=light),
        still('halvar', 5432, 1608, 'right', ['I read their names every morning. Somebody should.', 'Twice round the world, and I never saw the merfolk start it.'], when=light),
        p('ylva', [[*front('captain'), 12000, 'down'], [5770, 1470, 20000, 'down']], ['He says he looks at the anchor. He looks at the sea.', 'From here one sees both towns. Nobody comes up here any more.'], light, 20),
        p('nan', [[*front('seaglass'), 12000, 'down'], [5150, 1420, 6000, 'left']], ['The sea grinds it smooth. Give it time, it does that to people.', 'For a cough, green. For a broken heart, blue. Twice a day.'], light, 20),
        p('signe', [[*front('inn'), 14000, 'down'], [5640, 1870, 7000, 'down']], ['She sailed for thirty years. Now she keeps the rain off my soup.', 'The caravan crew had a table here. I still lay it.'], light, 26),
        p('marlys', [[*front('sail'), 12000, 'down'], [5740, 2130, 7000, 'up']], ['Red stripes, so that one is found. Or at least seen.', 'The best cloth came from the Court. I didn\'t say that.'], light, 24),
        still('caravan-driver', 5524, 1912, 'left', ['Half of my crew breathes water. Best crew I ever had.', 'They took the crates. They took the crew. I have the blue jacket.'], when=light),
        p('jem', [[5400, 1690, 1500, 'up'], [5480, 2070, 1200, 'down'], [5650, 1860, 1400, 'up'], [5130, 1740, 1200, 'left']], ['I can hold my breath for a hundred! Count! ...Forty.', 'Dot says there is a mermaid in the canal. I saw a hat.'], light, 66, True),
        p('dot', [[5440, 1560, 1300, 'down'], [5400, 2110, 1500, 'left'], [5620, 1850, 1200, 'right'], [5060, 1744, 1300, 'down']], ['It was not a hat.', 'I threw her an apple. She threw back a shell. Look!'], light, 68, True),
        p('bo', [[4870, 1744, 1500, 'down'], [4826, 1560, 1000, 'up'], [4740, 1470, 1200, 'left'], [5100, 1740, 1400, 'right']], ['When I am big I\'ll have a ship. And a beard.', 'Want to see my crab? He is not for sale.'], light, 62, True),
        # over the river
        p('edric', [[*front('smoke'), 14000, 'down'], [4270, 1830, 7000, 'right']], ['Apple wood. Slowly. Everybody is always in such a hurry.', 'You get used to the smell. The others don\'t.'], light, 22),
        # the light
        p('keld', [[*front('light', -40), 9000, 'down'], [5870, 2390, 9000, 'left'], [5960, 2240, 7000, 'up']], ['I light it, they come home. It is a simple trade.', 'There was a second light, out on the cape. Theirs. One could steer between the two.']),
        # the new fields
        still('otta', 5470, 2058, 'down', ['Cheese from the new fields. A bit salty. It is the ground.', 'We drained it fair and square. Somebody has to eat.'], when=light),
        p('garth', [[4372, 424, 14000, 'left'], [4460, 560, 8000, 'right'], [4472, 880, 12000, 'left']], ['If the mills stop, all this is a lake by Sunday.', 'Three mills, one oil can. I am popular.'], light, 26),
        # when the lamps are lit: a fire of driftwood on the slip
        still('corky', 4290, 1968, 'right', ['Driftwood burns green. That is the salt in it. Or the stories.'], when=[EVE]),
        still('merrin', 4362, 1962, 'left', ['My father sang the one about the two lights. I only know the first half.'], when=[EVE]),
        still('edric', 4330, 1920, 'down', ['Smoked eel. Don\'t ask. Eat.'], when=[EVE]),
        still('signe', *front('inn', 30), 'down', ['We close when the last one has gone. He sleeps in the hull.'], when=[EVE]),
        still('halvar', 5432, 1608, 'right', ['One more name and there is no room left on the stone.'], when=[EVE]),
        p('tam', [[5440, 1790, 9000, 'down'], [5420, 2200, 9000, 'left']], ['Who ties these knots? I tie them all again. Every night.'], [EVE], 26),

        # ---- the Court
        still('ondo', 738, 1722, 'down', ['Land boots. Wipe them. Or wet them.', 'You carry a light. Ours has gone out.']),
        still('tidor', 862, 1722, 'down', ['The Queen receives nobody from the harbour.', 'You are not from the harbour? That changes nothing. Go in.']),
        still('marea', 560, 1994, 'down', ['Speak slowly, speak softly, and don\'t say "drained".'], when=light),
        still('nerissa', 470, 1998, 'down', ['My windows looked out on a marsh once. Do you know what herons sound like?', 'They led the water away. Then they asked why we were angry.'], when=light),
        p('maris', [[*front('school'), 14000, 'down'], [356, 2170, 12000, 'right'], [470, 2178, 12000, 'up']], ['Young ones change to legs. At my age one changes to wheels.', 'I wrote eleven letters to Dunn. He has answered two. With one word.'], light, 20),
        still('caravan-merfolk', 900, 1706, 'left', ['We carried bread one way and pearls the other.', 'If you see a blue jacket in the fog, tell it the barrel is waiting.'], when=light),
        still('pearl', STALLS[0][0], STALLS[0][1] + 16, 'down', ['Each of them took seven years. Nobody asks the clam.', 'The harbour used to buy them. Now they buy bell rope.'], when=light),
        still('kelda', 330, 2070, 'down', ['Twelve sorts. This one is for soup, this one is for hair.', 'Chew it. Longer. Longer.'], when=light),
        still('vitri', STALLS[1][0], STALLS[1][1] + 16, 'down', ['Glass is sand that has seen something.', 'The great one on the cape I can\'t blow. That was my grandmother.'], when=light),
        p('lagu', [[330, 1940, 12000, 'left'], [620, 1976, 9000, 'right'], [1210, 2030, 14000, 'left']], ['One finger a year. Then somebody leans on it.', 'I talk to them. They are good listeners, corals.'], light, 20),
        p('mirel', [[540, 2170, 16000, 'left'], [420, 2176, 14000, 'right']], ['It has two voices, this song. I only have the one.', 'The other half they used to sing over there, at the quay.'], light, 18),
        p('undra', [[176, 1990, 20000, 'down'], [320, 2110, 20000, 'right']], ['I saw both lights burn. You should have seen the ships.', 'Young man, the sea is patient. I am not the sea.'], light, 12),
        still('ebbe', 842, 2090, 'right', ['I don\'t eat fish. We talk.', 'Shallow, isn\'t it? It was over your head once.']),
        p('nacre', [[400, 2040, 1300, 'right'], [700, 2000, 1400, 'left'], [520, 2250, 1200, 'up'], [320, 2070, 1200, 'down']], ['How do you sleep without water?', 'I have a friend with boots. It\'s a secret.'], light, 62, True),
        p('bubble', [[560, 2070, 1200, 'left'], [760, 1940, 1000, 'up'], [440, 2260, 1400, 'up'], [660, 2060, 1100, 'right']], ['Blub.', 'You have feet ALL the time? Poor you.'], light, 66, True),
        p('finnick', [[1180, 2010, 1300, 'down'], [1260, 2150, 1200, 'left'], [1320, 2290, 1500, 'up'], [1230, 2130, 1000, 'right']], ['I can see the harbour from the whelk! They wave. No, that is washing.', 'Race you to the nautilus. Through the water!'], light, 64, True),
        # and by night
        still('mirel', 526, 2172, 'left', ['At night one hears them sing at their fire. So I sing louder.'], when=[EVE]),
        still('pearl', 414, 2174, 'right', ['Shh. This is the verse about the heron.'], when=[EVE]),
        still('undra', 604, 2124, 'left', ['The lamps are lit, the children are in bed. Almost all of them.'], when=[EVE]),
        p('marea', [[560, 1994, 9000, 'down'], [750, 1960, 8000, 'up'], [330, 2180, 8000, 'down']], ['Somebody walks about on the cliff. They carry no light.'], [EVE], 26)]


TALKERS = {'mirel', 'pearl', 'undra', 'corky', 'merrin', 'edric', 'silke', 'tove', 'kelda', 'vitri', 'halvar', 'ondo', 'tidor'}
