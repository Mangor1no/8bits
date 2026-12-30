"""Wickhaven and its outskirts (chapters 1 to 3): 5120 x 2880, sixty-four screens.

The village lies in the middle, under the cliff that the river falls over; a wall shuts off its other three sides, and its gate looks south (open by day, shut at
night). Before the gate all roads meet. The land rises northwards in terraces, with stairs between them: Mae's meadow in the west, over it the quarry, the ruined
tower and the high stones; the fallen chapel on its own hill; and the Whispering Woods, which begin east of the river and climb to the last clearing. South-west
lie the fields, south-east the mere with its island. The further from the gate, the stronger the shadows.

What we learnt from Stardew Valley's maps (measured, not copied): no more than half of a map is grass; earth is a quarter of it; every place is shut in by a
cliff, a fence, water or bushes and is about something; open grass is light, the grass under trees dark."""
import math

import numpy as np

from maps import flora as F
from maps import pieces as P
from maps.kit import Land, bake, noise, ramped, rgb, tiled, trim, vendor

W, H = 5120, 2880
GATE = (2470, 1812)

# hunting grounds: name, x, y, radius, the shadows' level, who, how many of them at once
GROUNDS = [
    ('The Goose Meadow', 1960, 2230, 140, 1, ['gloomling', 'murk-slime'], 6),
    ('The Orchard', 1130, 1660, 150, 2, ['gloomling', 'shadow-crow'], 6),
    ('Under the Wall', 3250, 1580, 130, 2, ['murk-slime', 'gloomling'], 6),
    ('The Bean Field', 1540, 2580, 170, 3, ['shadow-crow', 'shadow-scarecrow'], 7),
    ('The Turnip Field', 760, 2440, 160, 4, ['shadow-scarecrow', 'gloomling'], 7),
    ('The Heron Pond', 760, 1330, 150, 4, ['murk-slime', 'dusk-hare'], 7),
    ('The South Wood', 2960, 2600, 160, 4, ['gloom-wolf', 'shadow-crow'], 7),
    ('The Burnt Farm', 330, 2640, 150, 6, ['shadow-scarecrow', 'snuffer'], 7),
    ('The Boar Slope', 1420, 760, 150, 6, ['thorn-boar', 'dusk-hare'], 7),
    ('The Mere Shore', 3560, 2230, 140, 6, ['murk-slime', 'gloom-wolf'], 7),
    ('The Birch Glade', 3440, 700, 150, 7, ['gloom-wolf', 'gloomling'], 8),
    ('The Old Quarry', 780, 570, 230, 8, ['mine-shade', 'thorn-boar'], 8),
    ('The Fallen Chapel', 2090, 380, 190, 8, ['long-night-shade', 'silent-ghost'], 8),
    ('The Hollow Way', 3840, 1390, 140, 9, ['gloom-wolf', 'snuffer'], 8),
    ('The Mushroom Ring', 3960, 560, 140, 10, ['shadow-crow', 'dusk-hare', 'rot-stag'], 8),
    ('The Drowned Graves', 4700, 2420, 170, 11, ['long-night-shade', 'night-drummer', 'silent-ghost'], 8),
    ('The High Stones', 250, 240, 150, 12, ['hollow-knight', 'long-night-shade'], 7),
    ('The Lantern Pool', 4720, 1290, 160, 12, ['rot-treant', 'rot-stag', 'gloom-wolf'], 8),
    ('The Last Clearing', 4860, 210, 150, 14, ['rot-treant', 'thorn-archer', 'hollow-knight'], 8),
]
LAIRS = [('gloomhound', 3800, 1780), ('thornmother', 4420, 780), ('sentinel', 1400, 230)]


def build():
    L = Land(W, H, 27)
    rng = np.random.default_rng(5)

    # ---- the terraces, the highest first
    L.hill([(4300, -80), (4300, 260), (4380, 340), (4640, 340), (4720, 420), (5200, 420), (5200, -80)], 76)                       # the last clearing
    L.hill([(1780, 170), (2360, 170), (2430, 240), (2430, 490), (2340, 580), (1880, 580), (1780, 480)], 64)                        # the chapel's hill
    L.hill([(-80, -80), (1640, -80), (1640, 390), (1560, 470), (1210, 470), (1130, 390), (1130, 290), (440, 290), (440, 390), (360, 470), (-80, 470)], 84)
    L.hill([(-80, -90), (5200, -90), (5200, 960), (4560, 960), (4470, 1040), (4100, 1040), (4000, 940), (3640, 940), (3560, 1020), (3260, 1020), (3170, 930),
            (2930, 930), (2870, 985), (2720, 985), (2650, 930), (1900, 930), (1820, 1000), (1640, 1000), (1540, 900), (1300, 900), (1220, 820), (640, 820), (560, 900), (160, 900), (80, 970), (-80, 970)], 84)
    L.hill([(-80, 700), (1700, 700), (1760, 1100), (1760, 1650), (1680, 1730), (1140, 1730), (1060, 1810), (520, 1810), (440, 1750), (-80, 1750)], 64)   # Mae's meadow
    L.hill([(4560, 1520), (5200, 1520), (5200, 1850), (4820, 1850), (4740, 1780), (4560, 1780), (4480, 1700), (4480, 1600)], 60)

    # ---- water: the tarn, the river, its fall into the village, the mere; Heron Pond; the brook from the Lantern Pool
    L.stream([(2900, -40), (2820, 160), (2720, 330)], (70, 100))
    L.pool(2720, 470, 210, 120)
    L.stream([(2720, 540), (2700, 700), (2790, 880), (2796, 1010)], (96, 74))
    L.stream([(2796, 960), (2800, 1160), (2784, 1420), (2800, 1640), (2796, 1840)], (74, 56))
    L.stream([(2796, 1810), (2850, 1920), (3060, 1950), (3176, 2030), (3190, 2180), (3280, 2320), (3460, 2430), (3700, 2500)], (60, 130))
    L.pool(3920, 2530, 500, 220)
    L.pool(4280, 2440, 230, 150)
    L.stream([(4260, 2600), (4400, 2740), (4460, 2920)], (150, 130))
    L.island(3940, 2520, 130, 62)
    L.pool(470, 1290, 230, 130)
    L.pool(610, 1370, 120, 66)
    L.pool(4690, 1170, 150, 70)
    L.stream([(4640, 1190), (4520, 1280), (4430, 1400), (4400, 1560), (4370, 1800), (4330, 2000), (4300, 2330)], (44, 62))

    L.pool(4080, 250, 130, 64)
    L.stream([(4080, 290), (3980, 380), (3860, 330), (3700, 200), (3640, -40)], (40, 60))
    L.pool(3650, 1600, 96, 48)
    L.pool(3080, 2750, 130, 52)
    L.stream([(300, 1340), (180, 1450), (90, 1560), (-40, 1580)], (46, 60))
    L.stream([(-40, 2340), (120, 2330), (210, 2440), (140, 2560), (-40, 2600)], (56, 56))

    # ---- the ways. Before the gate they all meet
    way = L.way
    way([(2470, 1790), (2470, 1900), (2478, 2010), (2470, 2080)], 66)
    L.spread(2470, 2092, 190, 84)
    way([(2470, 2086), (2180, 2050), (1900, 2090), (1560, 2040), (1180, 2090), (760, 2030), (380, 2080), (-40, 2040)], 62, rough=9)      # west
    way([(2470, 2086), (2740, 2150), (3040, 2110), (3190, 2104), (3330, 2060), (3620, 2020), (3900, 1960)], 60, rough=8)                 # east, over the river
    way([(3900, 1960), (4120, 1780), (4200, 1560), (4420, 1440), (4800, 1430), (5160, 1390)], 50, rough=8)                               # through the woods
    way([(2470, 2086), (2440, 2300), (2520, 2520), (2430, 2720), (2460, 2920)], 58, rough=8)                                             # south
    way([(1560, 2050), (1480, 1900), (1470, 1700)], 44)                                                                                  # to Mae's
    way([(1470, 1690), (1180, 1590), (960, 1440), (800, 1340)], 38, rough=6)                                                             # on to the pond
    way([(960, 1440), (1060, 1200), (1010, 980), (1000, 800), (900, 640)], 40, rough=6)                                                  # up to the quarry
    way([(640, 640), (400, 660), (290, 600), (280, 420), (250, 260)], 36)                                                                # the high stones
    way([(1000, 780), (1340, 770), (1660, 800), (2000, 780), (2100, 700), (2100, 420)], 40, rough=7)                                     # boar slope, the chapel
    way([(1340, 770), (1390, 640), (1400, 280)], 34)                                                                                     # the ruined tower
    way([(1180, 2090), (1230, 2240), (1200, 2400), (1540, 2580)], 40, rough=6)                                                           # the farm
    way([(1200, 2400), (900, 2400), (760, 2440), (520, 2560), (330, 2640)], 38, rough=6)
    way([(3620, 2010), (3560, 2110), (3560, 2230)], 40)
    way([(3330, 2060), (3280, 1840), (3250, 1600), (3390, 1340), (3400, 1200), (3400, 980), (3440, 700)], 42, rough=7)                   # up into the woods
    way([(3440, 700), (3700, 600), (3960, 560), (4200, 660), (4420, 780), (4560, 620), (4560, 330), (4860, 210)], 36, rough=6)
    way([(3440, 700), (3160, 580), (2960, 480)], 34)
    way([(4200, 1560), (4060, 1450), (3840, 1390), (3560, 1330), (3390, 1340)], 36, rough=6)
    way([(4060, 1450), (4280, 1280), (4300, 1120), (4300, 940), (4420, 780)], 36)
    way([(4480, 1440), (4620, 1360), (4720, 1300)], 36)
    way([(3900, 1960), (4120, 2070), (4330, 2090), (4540, 2150), (4700, 2420)], 40, rough=6)
    way([(4800, 1430), (4900, 1700)], 32)
    way([(2520, 2520), (2760, 2600), (2960, 2600)], 38)
    way([(3800, 1960), (3800, 1780)], 34)
    for x, y0, y1, wide in ((4560, 330, 424, 44), (2100, 570, 652, 52), (280, 460, 562, 44), (1400, 460, 560, 44), (1008, 810, 912, 48), (1470, 1720, 1800, 52), (3400, 1010, 1112, 48), (4300, 1030, 1130, 44)):
        L.stair(x, y0, y1, wide)

    # ---- the places' own ground
    for x, y, rx, ry in ((1960, 2230, 120, 60), (1470, 1690, 170, 44), (1130, 1640, 90, 40), (3250, 1580, 110, 74), (1540, 2580, 90, 50), (760, 2440, 80, 40), (800, 1330, 80, 60), (2960, 2600, 130, 76),
                         (330, 2640, 170, 96), (1420, 770, 130, 70), (3560, 2230, 120, 66), (3440, 700, 130, 80), (780, 570, 300, 170), (2100, 420, 190, 110), (3840, 1390, 120, 70), (3960, 560, 110, 60), (4700, 2420, 180, 90),
                         (250, 240, 150, 90), (4740, 1290, 130, 56), (4860, 210, 160, 90), (3800, 1780, 140, 80), (4420, 780, 170, 90), (1400, 240, 160, 90), (2960, 450, 90, 70)):
        L.spread(x, y, rx, ry)
    L.shore(10, 34)
    for n, x, y, r, lv, who, many in GROUNDS:
        L.clear(x, y, r, r * 0.68)
    for n, x, y in LAIRS:
        L.clear(x, y, 170, 120)

    village(L, rng)
    mae(L)
    farms(L, rng)
    places(L, rng)
    L.light(46, [(2470, 1430, 560, 330), (1470, 1600, 230, 150), (1960, 2230, 230, 120), (3250, 1580, 170, 130), (3440, 700, 200, 130), (1420, 760, 230, 120), (2100, 380, 250, 170), (1130, 1640, 220, 110), (3560, 2230, 200, 110),
                 (780, 1300, 200, 130), (4860, 210, 230, 130), (4720, 1290, 200, 100), (250, 240, 210, 140), (3010, 1450, 90, 330), (1400, 240, 230, 150), (3300, 2340, 200, 100), (1640, 1260, 130, 280), (2200, 2330, 170, 130), (620, 1640, 260, 90), (2240, 2700, 170, 100), (2760, 2360, 150, 100), (3130, 1240, 90, 160), (4080, 300, 230, 110),
                 (3650, 1600, 170, 90), (3000, 2740, 240, 90), (700, 900, 200, 60), (2500, 760, 130, 120), (3560, 250, 150, 110), (4060, 2200, 170, 90), (4940, 1000, 170, 90), (4960, 2180, 130, 120), (200, 1000, 170, 70),
                 (1250, 1300, 120, 90), (140, 2180, 120, 60), (4000, 1160, 160, 60)])
    nature(L, rng)

    posts = [(2560, 2040), (1590, 1980), (1290, 2210), (960, 620), (2190, 640), (3420, 2000), (3330, 760), (4240, 1480), (4560, 2330), (4470, 640)]
    people = [
        ('wickhaven/hollis', 2520, 1356), ('wickhaven/tom', 2700, 1352), ('wickhaven/hob', 2650, 1706), ('wickhaven/june', 2120, 1340),
        ('wickhaven/elise', 2560, 1470), ('wickhaven/marlo', 2350, 1440), ('wickhaven/henderson', 2100, 1640), ('wickhaven/rusk', 2430, 1712),
        ('wickhaven/mae', 1486, 1668), ('wickhaven/biscuit', 1518, 1676), ('wickhaven/sal', 2500, 1880)]
    chests = [(3060, 620), (2330, 260), (180, 330), (620, 440), (5000, 260), (5030, 1740), (3990, 2516), (3480, 2560), (160, 2760), (260, 1180), (2560, 560), (3240, 2700), (4960, 2600), (3820, 880)]
    cast = sheets()
    extra = {
        'region': 'wickhaven', 'chapters': [1, 2, 3], 'spawns': {'start': [2470, 1960], 'gate': [2470, 1900], 'village': [2470, 1620], 'from_arena': [2470, 1960]},
        'posts': [list(p) for p in posts],
        'people': [{'sheet': f'npc/{s}.png', 'pos': [x, y], 'dir': 'down', **({} if s.endswith(('rusk', 'biscuit')) else {'when': ['day', 'afternoon']})} for s, x, y in people if f'npc/{s}.png' in cast],
        'grounds': [{'name': n, 'at': [x, y], 'r': r, 'level': lv, 'kinds': who, 'many': many} for n, x, y, r, lv, who, many in GROUNDS],
        'lairs': [{'boss': n, 'at': [x, y]} for n, x, y in LAIRS],
        'chests': [{'pos': [x, y]} for x, y in chests],
        'exits': [{'to': 'mossback', 'spawn': 'start', 'rect': [0, 1990, 10, 110]}, {'to': 'sylvanreach', 'spawn': 'start', 'rect': [5110, 1330, 10, 120]},
                  {'to': 'saltmere', 'spawn': 'start', 'rect': [2390, 2870, 140, 10]}]}
    sky = {'forecast': {'day': 'clear', 'afternoon': 'rain', 'night': 'snow'}}
    bake('wickhaven', 'Wickhaven', L, sky, extra)


def sheets():
    import json, os
    from maps.kit import SPRITES
    c = json.load(open(os.path.join(SPRITES, 'npc', 'cast.json')))
    return {p['sheet'] for p in c['companions'] + c['people']}


# ---- the village

def houses():
    cottage = tiled('main-characters-home', ['House_wall', 'windows1', 'windows2', 'House_roof'])
    cottage = trim(cottage.crop((0, 12, cottage.width, cottage.height)))        # (without the painted smoke)
    timber = tiled('glassblowers-workshop', ['Walls', 'Windows_top', 'Roof', 'stovepipe', 'Roof_detail'])
    flip = lambda im: im.transpose(0)
    return {'cottage': cottage, 'cottage-slate': ramped(cottage, P.SLATE, P.RED), 'cottage-moss': flip(ramped(cottage, P.MOSS, P.RED)), 'cottage-plum': flip(ramped(cottage, P.PLUM, P.RED)),
            'timber': timber, 'timber-slate': ramped(timber, P.SLATE, P.RED), 'timber-moss': ramped(timber, P.MOSS, P.RED),
            'hall': P.town_hall(), 'chapel': trim(P.CHAPEL(129, 0, 256, 159))}


def house(L, im, x, base, lamp=True):
    L.put(im, x, base, (int(im.width * 0.78), 34), shadow=False, lit=P.PANES)['roof'] = True
    if lamp:
        L.lamp(x, base - 6, 64, '#ffc878')
    L.free[base - im.height + 10:base + 14, max(0, x - im.width // 2 - 10):x + im.width // 2 + 10] = True


def wall_row(L, x0, x1, top, face, foot=True):
    """A run of the wall from x0 to x1: its walk, and the face under it. What is behind it, is behind it."""
    from PIL import Image
    walk, fl = 34, P.flags()
    im = Image.new('RGBA', (x1 - x0, walk + face))
    for x in range(0, x1 - x0, 48):
        for y in range(0, walk, 48):
            im.paste(fl, (x, y))
    im.paste(P.wall(x1 - x0, 7).crop((0, 0, x1 - x0, 6)), (0, 0))
    im.alpha_composite(P.wall(x1 - x0, face), (0, walk))
    for a in range(x0, x1, 256):                                                 # in pieces, so that no picture is too wide for the sheet
        b = min(x1, a + 256)
        L.put(im.crop((a - x0, 0, b - x0, walk + face)), (a + b) / 2, top + walk + face, None, shadow=False, sun=False)
    L.blocks.append([x0, top + walk + face - 30, x1 - x0, 30])
    L.solid[top:top + walk + face, x0:x1] = True


def grate(L, x, base):
    """Where the river goes through the wall: an arch with bars."""
    from PIL import Image
    im = Image.new('RGBA', (56, 34))
    px = im.load()
    for y in range(34):
        for i in range(56):
            u, v = (i - 27.5) / 28, (y - 22) / 22
            if y < 22 and u * u + v * v > 1:
                continue
            ring = (y < 22 and u * u + v * v > 0.74) or i < 4 or i > 51
            c = rgb('#7d95b2') if ring else rgb('#141828') if i % 7 else rgb('#4d607e')
            px[i, y] = (*c, 255)
    L.put(im, x, base, None, shadow=False, sun=False)


def bridge(L, x, y, long):
    """A bridge over the river from west to east, its middle at x, y: the deck lies on the ground, the near rail stands before whoever crosses."""
    far, near = P.bridge(long)
    L.stamp(far, x - long // 2, y - 26)
    L.put(near, x, y + 19, None, shadow=False, sun=False)
    L.water[y - 14:y + 11, x - long // 2 + 4:x + long // 2 - 4] = False
    L.free_way[y - 16:y + 13, x - long // 2:x + long // 2] = True
    L.road[y - 14:y + 11, x - long // 2 + 2:x + long // 2 - 2] = True
    L.solid[y - 26:y + 19, x - long // 2:x + long // 2] |= False
    L.blocks += [[x - long // 2 + 4, y - 22, long - 8, 6], [x - long // 2 + 4, y + 12, long - 8, 6]]


BLOOM = [F.blossoms(i, c, 5 + i % 2) for i, c in enumerate((['#e85a5a', '#ffa08c'], ['#5a74e0', '#a4c0ff'], ['#f0f0ff', '#ffffff'], ['#f0a030', '#ffd060'], ['#b45ad0', '#e4a0f4'], ['#f49ac0', '#ffd6ea']))]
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


def rail(L, x0, x1, y, gap=()):
    """A fence from west to east, with gaps where a way goes through."""
    piece = P.HOME(208, 16, 240, 32)
    for x in range(x0, x1, 32):
        if not any(a < x + 16 < b for a, b in gap):
            L.put(piece, x + 16, y, (32, 5), shadow=False)


def posts_(L, x, y0, y1, gap=()):
    """And one from north to south."""
    piece = P.HOME(169, 24, 176, 56)
    for y in range(y0, y1, 32):
        if not any(a < y + 16 < b for a, b in gap):
            L.put(piece, x, y + 32, (7, 32), shadow=False)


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


def pier(L, x, y0, y1, wide=38):
    """Planks out over the water."""
    from PIL import Image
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
            L.put(post, x + s * wide / 2, min(y1 + 6, y), None, shadow=False)


def village(L, rng):
    from PIL import Image
    x0, x1, y0, y1 = 1890, 3090, 1030, 1812
    gx, gy = GATE
    strip = P.STREET(186, 128, 214, 176)
    for sx in (x0, x1 - 28):                                                       # the two long sides: only the walk is seen from above
        im = Image.new('RGBA', (28, y1 - y0 - 40))
        for y in range(0, im.height, 48):
            im.paste(strip, (0, y))
        L.stamp(im, sx, y0 + 30)
        L.solid[y0 + 30:y1 - 10, sx:sx + 28] = True
        L.blocks.append([sx, y0 + 30, 28, y1 - y0 - 40])
    wall_row(L, x0, gx - 52, y1 - 84, 50)
    wall_row(L, gx + 52, x1, y1 - 84, 50)
    L.put(P.gatehouse(False), gx, y1 + 2, None, shadow=False)
    L.blocks += [[gx - 52, y1 - 84, 36, 84], [gx + 16, y1 - 84, 36, 84]]
    L.door(P.gatehouse(), gx, y1 + 2, ['night'], [gx - 52, y1 - 26, 104, 26])
    tower = trim(P.STREET(176, 6, 208, 80))
    for tx in (x0 + 14, x1 - 14, x0 + 290, x1 - 180):
        L.put(tower, tx, y1 + 4, (28, 12), shadow=False)
    for tx in (x0 + 14, x1 - 14):
        L.put(tower, tx, y0 + 70, (28, 12), shadow=False)
    grate(L, 2797, y1)
    L.free[y0:y1, x0:x1] = True                                                    # no wild wood grows in here

    # the square, the paved streets, the lanes of earth
    L.pave(2280, 1330, 2660, 1560)
    L.pave(2440, 1540, 2502, 1816)
    L.pave(2640, 1382, 2760, 1430)
    L.pave(2820, 1382, 2900, 1430)
    L.pave(2180, 1410, 2300, 1456)
    way = L.way
    way([(2200, 1434), (2060, 1440), (1990, 1400), (1980, 1240), (2060, 1130), (2300, 1110)], 38, rough=6)
    way([(2060, 1440), (2030, 1560), (2060, 1690), (2260, 1700), (2470, 1690)], 38, rough=6)
    way([(2470, 1700), (2640, 1716), (2700, 1690)], 40)
    way([(2640, 1300), (2560, 1180), (2620, 1110), (2720, 1120)], 34)
    way([(2890, 1406), (2960, 1330), (2960, 1290)], 44)
    way([(2890, 1420), (2960, 1520), (2960, 1690)], 40)
    L.spread(2960, 1306, 80, 30)
    L.spread(2960, 1680, 76, 26)
    L.spread(2660, 1716, 90, 26)

    B = houses()
    house(L, B['hall'], 2470, 1330)                                               # the town hall looks down the main street
    house(L, B['timber'], 2668, 1336)                                             # Tom's bakery
    house(L, B['cottage-slate'], 2650, 1690)                                      # Hob's smithy, by the gate
    house(L, B['timber-moss'], 2120, 1320)                                        # June
    house(L, B['cottage-plum'], 2120, 1620)                                       # Henderson
    house(L, B['cottage'], 2270, 1680)
    house(L, B['timber-slate'], 2280, 1250)
    L.put(P.keepers_tower(), 2960, 1284, (74, 30), shadow=False, lit=P.LAMP_ROOM)
    L.lamp(2960, 1276, 80, '#ffd884')
    L.lamp(2960, 1154, 130, '#ffe29a')
    house(L, B['chapel'], 2960, 1670)
    bridge(L, 2790, 1406, 104)

    # the square: Aldric in his bed of flowers, the market, lamps
    L.bed(2414, 1428, 112, 58)
    L.put(P.plinth(P.statue()), 2470, 1474, (54, 18), shadow=False, lit=lambda a: (a[..., 0] > 240) & (a[..., 1] > 190) & (a[..., 2] < 140))
    L.lamp(2486, 1424, 56, '#ffd884')
    for i, (x, y) in enumerate(((2428, 1450), (2428, 1464), (2428, 1478), (2512, 1450), (2512, 1464), (2512, 1478), (2446, 1481), (2494, 1481))):
        L.put(BLOOM[i % 6], x, y, None)
    for x, y in ((2292, 1350), (2648, 1350), (2292, 1556), (2648, 1556), (2432, 1600), (2510, 1600), (2432, 1700), (2510, 1700), (2750, 1376), (2836, 1440), (2910, 1300), (2010, 1460), (2170, 1462),
                 (2380, 1110), (2030, 1700), (2910, 1676), (3012, 1676), (2430, 1846), (2510, 1846), (2380, 2060), (2570, 2120)):
        L.put(P.lamp_post(), x, y, (6, 4))
        L.lamp(x, y - 4, 58)
    red, blue, green = ['#7a2430', '#a8383c', '#cc5a4c', '#e88a6a', '#f8c8a0'], ['#2c3c66', '#46609a', '#6c8cc0', '#9cbade', '#dcecf6'], ['#2e4a34', '#4a6e42', '#74985a', '#a4c07c', '#dce6b0']
    for x, y, c in ((2336, 1430, red), (2344, 1520, green), (2600, 1520, blue)):
        L.put(P.stall(c), x, y, (44, 12))
    barrel, crates, cart, coal = P.GLASS(304, 173, 320, 197), P.GLASS(69, 163, 103, 202), P.GLASS(117, 163, 150, 195), P.GLASS(231, 173, 250, 197)
    for im, x, y in ((barrel, 2752, 1346), (barrel, 2764, 1338), (crates, 2618, 1342), (cart, 2740, 1712), (coal, 2584, 1698), (coal, 2600, 1704), (barrel, 2726, 1690), (crates, 2196, 1330), (barrel, 2380, 1520),
                     (crates, 2570, 1546), (barrel, 2360, 1262), (crates, 2030, 1622), (barrel, 2350, 1690)):
        L.put(im, x, y, (int(trim(im).width * 0.8), 8))
    L.put(P.HOME(1, 498, 36, 539), 2616, 1400, (24, 12))                           # the well
    # every house its own yard: a fence, beds, a tree
    pen(L, 1936, 1140, 1968, 1380)
    rail(L, 2010, 2362, 1100)
    pen(L, 2060, 1476, 2220, 1504)
    patch(L, 2076, 1496, 8, 2, BLOOM, 17, 12)
    patch(L, 2036, 1348, 9, 2, [BLOOM[0], BLOOM[5], BLOOM[2]])
    patch(L, 2056, 1652, 5, 2, [BLOOM[3], BLOOM[1]])
    L.field(2060, 1130 + 24, 128, 48)
    patch(L, 2070, 1172, 8, 2, [F.tuft(20, F.LEAF, 7, 12)], 15, 16)
    rail(L, 2520, 2680, 1100)
    rail(L, 1930, 2060, 1730)
    grave = [trim(P.CHAPEL(*b)) for b in ((199, 164, 216, 186), (231, 164, 248, 185), (169, 165, 184, 186), (199, 228, 216, 250))]
    for i, (x, y) in enumerate(((3034, 1540), (3034, 1576), (3034, 1612), (3040, 1650), (2880, 1540), (2880, 1576), (2880, 1612))):
        L.put(grave[i % 4], x, y, (12, 5))
        L.put(BLOOM[(i * 2) % 6], x + 1, y + 9, None)
    trees = [(BROAD[0], 2000, 1180), (SLIM[0], 2190, 1230), (ROSE[0], 2400, 1230), (BROAD[1], 2560, 1290), (SLIM[1], 2740, 1220), (BROAD[2], 2600, 1130), (ROSE[1], 1960, 1500), (BROAD[0], 1960, 1640), (SLIM[0], 2200, 1560),
             (BROAD[1], 2330, 1640), (SLIM[1], 2400, 1640), (ROSE[0], 2570, 1650), (SLIM[0], 2740, 1560), (BROAD[2], 2730, 1640), (BROAD[0], 2880, 1200), (FIR[0], 3030, 1190), (FIR[1], 3040, 1330), (ROSE[1], 3030, 1450), (BROAD[1], 2880, 1500),
             (SLIM[1], 2880, 1720), (SLIM[0], 3040, 1720), (FIR[2], 2880, 1120), (FIR[1], 1950, 1120), (SLIM[1], 2200, 1090), (BROAD[1], 2350, 1190), (SLIM[0], 1950, 1720), (FIR[0], 2990, 1110), (SLIM[0], 2690, 1130)]
    for im, x, y in trees:
        L.put(im, x, y, (12, 7))
    for i, (x, y) in enumerate(((2040, 1080), (2110, 1078), (2260, 1080), (2440, 1100), (2500, 1130), (2560, 1090), (2660, 1084), (2360, 1310), (2580, 1320), (1940, 1420), (1936, 1560), (2090, 1552), (2170, 1552), (2200, 1650), (2400, 1580), (2540, 1590),
                                (2600, 1600), (2700, 1600), (2550, 1720), (2390, 1720), (2310, 1720), (2140, 1720), (2740, 1500), (2850, 1330), (2860, 1470), (3050, 1250), (3050, 1400), (3050, 1500), (2850, 1560), (2850, 1660), (2930, 1100), (3060, 1140), (1940, 1260))):
        L.put((BUSH + DARK_BUSH)[i * 5 % 6], x, y, (20, 8))


def mae(L):
    """Grandma Mae's cottage on its meadow, with its garden, its well, and the orchard beside it."""
    B = houses()
    house(L, B['cottage'], 1470, 1660)
    pen(L, 1330, 1500, 1650, 1720, 1470, 70)
    for im, x, y, b in ((P.HOME(1, 498, 36, 539), 1580, 1650, (24, 12)), (P.HOME(119, 464, 144, 501), 1392, 1662, (20, 8)), (P.HOME(91, 464, 107, 488), 1552, 1662, (12, 7)), (P.HOME(4, 547, 56, 603), 1376, 1600, (10, 6)),
                        (P.HOME(165, 635, 202, 663), 1610, 1704, (24, 10)), (ROSE[0], 1600, 1590, (12, 7)), (BUSH[0], 1396, 1530, (20, 8)), (BUSH[1], 1556, 1530, (20, 8)), (DARK_BUSH[0], 1500, 1526, (20, 8)), (DARK_BUSH[2], 1348, 1540, (20, 8))):
        L.put(im, x, y, b)
    L.field(1346, 1606, 64, 80)
    patch(L, 1356, 1624, 4, 5, BLOOM, 14, 15)
    L.put(P.lamp_post(), 1512, 1716, (6, 4))
    L.lamp(1512, 1712, 60)
    apple = P.HOME(135, 336, 186, 400)
    for j in range(3):                                                              # the orchard
        for i in range(5):
            if (i, j) not in ((2, 1), (2, 2)):
                L.put(apple, 1000 + i * 66, 1580 + j * 62, (14, 7))
    pen(L, 960, 1500, 1312, 1730 - 12, 1180, 90)


def farms(L, rng):
    """The village's fields, south-west. What grows there stands in rows; crows and scarecrows have moved in."""
    B = houses()
    house(L, B['timber-moss'], 1070, 2320)
    house(L, B['cottage-moss'], 560, 2250)
    L.spread(1080, 2334, 110, 34)
    L.spread(560, 2262, 100, 28)
    corn, cabbage = F.tuft(21, F.GOLD, 9, 15), F.tuft(22, F.LEAF, 9, 9)
    crop = {'corn': corn, 'cabbage': trim(P.HOME(224, 225, 240, 239)), 'berry': F.shrub(23, F.LEAF), 'red': BLOOM[0], 'gold': BLOOM[3], 'blue': BLOOM[1], 'beans': F.shrub(24, F.LEAF), 'green': cabbage}
    for x, y, w, h, what, dx, dy in ((1340, 2180, 288, 176, 'corn', 12, 16), (1660, 2350, 224, 144, 'cabbage', 24, 16), (1660, 2540, 256, 176, 'beans', 24, 24), (1330, 2680, 288, 112, 'corn', 12, 16),
                                     (860, 2160, 160, 96, 'red', 14, 13), (640, 2290, 192, 96, 'cabbage', 24, 16), (860, 2480, 256, 176, 'green', 18, 16), (520, 2640, 288, 144, 'corn', 12, 16), (300, 2180, 160, 112, 'gold', 14, 13),
                                     (860, 2700, 256, 112, 'blue', 14, 13)):
        L.field(x, y, w, h)
        pen(L, x - 20, y - 14, x + w + 12, y + h + 24, x + w // 2)
        for j in range(y + 14, y + h + 1, dy):
            for i in range(x + 10, x + w - 6, dx):
                if rng.random() < 0.93:
                    L.put(crop[what], i + int(rng.integers(-1, 2)), j, None)
    scare = P.HOME(4, 547, 56, 603)
    for x, y in ((1484, 2280), (980, 2580), (740, 2350), (1790, 2640), (1470, 2750), (660, 2720)):
        L.put(scare, x, y, (10, 6))
    barrel, crates, cart = P.GLASS(304, 173, 320, 197), P.GLASS(69, 163, 103, 202), P.GLASS(117, 163, 150, 195)
    for im, x, y in ((cart, 1160, 2340), (crates, 990, 2332), (barrel, 1146, 2320), (crates, 640, 2256), (barrel, 486, 2256), (cart, 470, 2280)):
        L.put(im, x, y, (int(trim(im).width * 0.8), 8))
    for x, y in ((1130, 2350), (620, 2276), (1530, 2080), (760, 2070)):
        L.put(P.lamp_post(), x, y, (6, 4))
        L.lamp(x, y - 4, 60)


def places(L, rng):
    """What there is to find out there."""
    ruin = lambda n: vendor('ruins', 'PNG', 'Assets', n + '.png')
    put = L.put
    bridge(L, 3184, 2106, 128)                                                     # the east road over the river
    bridge(L, 4422, 1440, 96)
    bridge(L, 4322, 2090, 96)
    pier(L, 470, 1130, 1250)
    pier(L, 3700, 2280, 2420)
    # the fallen chapel on its hill
    for n, x, y in (('White_ruins1', 1960, 320), ('White_ruins2', 2230, 320), ('White_ruins3', 1870, 430), ('White_ruins4', 2300, 430), ('White_ruins5', 2280, 520), ('White_ruins4', 2100, 260)):
        im = ruin(n)
        put(im, x, y, (int(trim(im).width * 0.7), 14))
    graves = [trim(P.CHAPEL(*b)) for b in ((199, 164, 216, 186), (231, 164, 248, 185), (169, 165, 184, 186), (199, 228, 216, 250), (167, 228, 183, 250))]
    for i in range(10):
        put(graves[i % 5], 1870 + (i % 5) * 30, 490 + (i // 5) * 36, (12, 5))
    # the drowned graves by the mere
    for i in range(22):
        a, r = i * 2.4, 50 + (i % 5) * 26
        put(graves[i % 5], 4700 + r * 1.35 * math.cos(a), 2420 + r * 0.66 * math.sin(a), (12, 5))
    # the high stones: a ring
    for i in range(9):
        a = i / 9 * math.tau
        put(F.boulder(50 + i, 34, 58, ['#241f36', '#454766', '#67708e', '#8e9ab2', '#b8c6d2', '#e2ece8']), 250 + 128 * math.cos(a), 240 + 78 * math.sin(a), (26, 12))
    # the ruined keeper's tower (the Shade Sentinel stands in it)
    for n, x, y in (('Blue-gray_ruins1', 1290, 200), ('Blue-gray_ruins2', 1510, 200), ('Blue-gray_ruins3', 1270, 320), ('Blue-gray_ruins4', 1530, 330), ('Blue-gray_ruins5', 1400, 140)):
        im = ruin(n)
        put(im, x, y, (int(trim(im).width * 0.7), 14))
    # the quarry: its blocks, a camp of the workers who left
    big, big2, mid, mid2 = F.boulder(31, 58, 50), F.boulder(32, 52, 44), F.boulder(33, 40, 34), F.boulder(34, 36, 28)
    cart, coal, crates = P.GLASS(117, 163, 150, 195), P.GLASS(231, 173, 250, 197), P.GLASS(69, 163, 103, 202)
    for im, x, y in ((cart, 860, 560), (cart, 690, 610), (coal, 900, 420), (coal, 916, 428), (crates, 960, 640), (coal, 610, 560), (cart, 1010, 560), (crates, 820, 440)):
        put(im, x, y, (int(trim(im).width * 0.8), 8))
    for i in range(26):
        a = i * 2.399
        put(F.boulder(40 + i % 5, 14 + i % 3 * 5, 11 + i % 3 * 4), 790 + 250 * math.sqrt(i / 26) * math.cos(a), 560 + 130 * math.sqrt(i / 26) * math.sin(a), (12, 6))
    for im, x, y in ((big, 540, 460), (big2, 600, 430), (mid, 520, 520), (big, 1040, 460), (mid2, 1080, 510), (big2, 990, 430), (mid, 520, 660), (mid2, 640, 720), (big, 1100, 640), (big2, 700, 420), (mid, 880, 420)):
        put(im, x, y, (int(trim(im).width * 0.74), 14))
    tent = [trim(vendor('fields-tileset', '2 Objects', '8 Camp', f'{i}.png')) for i in (1, 2, 3, 4)]
    fire = trim(vendor('fields-tileset', '2 Objects', '8 Camp', '5.png'))
    for t, x, y in ((0, 820, 700), (2, 740, 690), (1, 3040, 2540), (0, 2880, 2560), (3, 3900, 1340), (1, 3620, 2190), (2, 3500, 2180)):
        put(tent[t], x, y, (int(tent[t].width * 0.7), 10))
    for x, y in ((780, 640), (2960, 2600), (3840, 1390), (3560, 2230)):
        put(fire, x, y, (18, 8), lit=lambda a: (a[..., 0] > 190) & (a[..., 2] < 120))
        L.lamp(x, y - 4, 84, '#ffb060')
    # the woods: what is oldest stands furthest in
    fo = lambda n: vendor('forest-objects', 'PNG', 'Assets_no_shadow', n + '.png')
    for n, x, y in (('Mega_tree1', 4420, 720), ('Mega_tree2', 4960, 780), ('Tree_idol_wolf', 3800, 1730), ('Tree_idol_deer', 3440, 660), ('Tree_idol_human', 4860, 170), ('Living gazebo1', 4860, 1290), ('Curved_tree1', 4280, 760),
                    ('Curved_tree2', 4620, 800), ('Curved_tree3', 3680, 1760), ('Luminous_tree1', 4520, 1160), ('Luminous_tree2', 4880, 1130), ('Luminous_tree3', 4600, 1330), ('Luminous_tree1', 4960, 1220), ('Light_balls_tree1', 4760, 1100),
                    ('Light_balls_tree2', 4640, 1110), ('Willow1', 3820, 2300), ('Willow2', 4060, 2290), ('Willow3', 3500, 2640), ('Willow1', 4120, 2260), ('Willow2', 3420, 2600), ('Willow1', 260, 1160), ('Willow3', 700, 1240), ('Willow2', 3890, 2510)):
        im = fo(n)
        put(im, x, y, (max(12, int(trim(im).width * 0.24)), 9))
        if n.startswith(('Lum', 'Light')):
            L.lamp(x, y - trim(im).height * 0.4, 88, '#d8f0a0')
    ring = [trim(fo(n)) for n in ('White-red_mushroom1', 'White-red_mushroom2', 'White-red_mushroom3')]
    for i in range(14):
        a = i / 14 * math.tau
        put(ring[(i * 5) % 3], 3960 + 136 * math.cos(a), 560 + 86 * math.sin(a), (10, 5))
    # signposts where the roads part
    sign = [trim(vendor('fields-tileset', '2 Objects', '3 Pointer', f'{i}.png')) for i in (1, 4)]
    for i, (x, y) in enumerate(((2372, 2140), (1520, 2000), (1150, 2140), (3370, 2110), (3870, 2020), (930, 1480), (4150, 1610), (2570, 2560))):
        put(sign[i % 2], x, y, (8, 5))


def nature(L, rng):
    """What fills the rest, by rules: under the dark grass trees stand close, with bushes, shrubs and ferns in every gap between them; the light grass keeps tufts,
    flowers in patches and single trees. Firs in the hills, broad trees in the south, the dark kinds deep in the east."""
    near = noise((H // 8, W // 8), 9, 78)
    at = lambda n, x, y: n[min(H // 8 - 1, max(0, int(y) // 8)), min(W // 8 - 1, max(0, int(x) // 8))]
    dark = lambda x, y: L.grove[min(H - 1, max(0, int(y))), min(W - 1, max(0, int(x)))]
    deep = lambda x, y: x > 3520 and y < 1960 or x > 4300
    hills = lambda x, y: x < 3520 and y < 900
    room, taken = L.room(), {}
    count = lambda *n: sum(n)
    wood = lambda f, kinds, gap, s, **k: L.wood(f, kinds, gap, room, taken=taken, seed=s, **k)
    leafy = [(t, 3) for t in BROAD] + [(t, 2) for t in SLIM] + [(ROSE[0], 0.3), (ROSE[1], 0.3)]
    bloom = [(t, 1.6) for t in ROSE] + [(t, 2) for t in SLIM] + [(BROAD[0], 1), (BROAD[2], 1)]                    # the blossom wood, south of the gate
    young = [(t, 3) for t in SLIM] + [(t, 1) for t in BROAD] + [(FIR[1], 0.5)]                                   # round the fields
    firs = [(t, 3) for t in FIR] + [(SLIM[0], 0.8), (BROAD[2], 0.5)]
    old = [(t, 3) for t in NIGHT] + [(t, 2) for t in FIR] + [(BROAD[1], 0.8)]
    spring = lambda x, y: 1880 < x < 3420 and y > 2100
    fields = lambda x, y: x <= 1880 and y > 2060
    stones_ = {}
    stones = L.wood(lambda x, y: 0.34 if hills(x, y) and not dark(x, y) else 0.05 if not dark(x, y) else 0, [(F.boulder(1), 1), (F.boulder(5, 22, 18), 2), (F.boulder(2, 48, 40), 0.4)], 74, room, taken=stones_, seed=40, off=10)
    taken.update({k: list(v) for k, v in stones_.items()})
    trees = count(wood(lambda x, y: 0.92 if dark(x, y) and deep(x, y) else 0, old, 60, 1, off=20), wood(lambda x, y: 0.92 if dark(x, y) and hills(x, y) else 0, firs, 60, 2, off=20),
                  wood(lambda x, y: 0.86 if dark(x, y) and spring(x, y) else 0, bloom, 64, 5, off=20), wood(lambda x, y: 0.86 if dark(x, y) and fields(x, y) else 0, young, 54, 6, off=20),
                  wood(lambda x, y: 0.86 if dark(x, y) and not (deep(x, y) or hills(x, y) or spring(x, y) or fields(x, y)) else 0, leafy, 64, 3, off=20),
                  wood(lambda x, y: 0.10 if not dark(x, y) else 0, leafy, 70, 4, off=30))
    fill = {k: list(v) for k, v in stones_.items()}
    small = lambda f, kinds, gap, s, **k: L.wood(f, kinds, gap, room, taken=fill, seed=s, **k)
    for q in L.props:                                                              # nothing small grows into a trunk
        if q.get('tree'):
            fill.setdefault((int(q['pos'][0] + q['im'].width / 2) // 32, q['base'] // 32), []).append((q['pos'][0] + q['im'].width / 2, q['base']))
    bushes = count(small(lambda x, y: 0.62 if dark(x, y) else 0.035, [(b, 1) for b in DARK_BUSH] + [(b, 0.8) for b in BUSH], 44, 11, off=12),
                   small(lambda x, y: 0.55 if dark(x, y) else 0, [(b, 1) for b in SHRUB], 30, 12, off=9, block=False))
    floor = [(FERN[0], 1), (FERN[1], 1), (TUFT[2], 2), (TUFT[3], 2), (F.twig(1), 0.6), (F.twig(2), 0.6), (F.stump(1), 0.25), (trim(P.HOME(69, 595, 93, 620)), 0.25)]
    under = small(lambda x, y: 0.60 if dark(x, y) else 0, floor, 24, 13, off=6, block=False)
    drift = lambda x, y: at(near, x, y)
    grass = small(lambda x, y: 0.34 if not dark(x, y) else 0, [(TUFT[0], 2), (TUFT[1], 2), (FERN[2], 0.4)], 26, 14, off=5, block=False)
    flowers = 0
    for i, b in enumerate(BLOOM):                                                  # each kind has patches of its own
        flowers += small(lambda x, y, i=i: 0.85 if not dark(x, y) and drift(x + i * 640, y + i * 330) > 0.72 else 0, [(b, 1)], 20, 20 + i, off=5, block=False)
    n = 0
    from scipy import ndimage
    deepness = ndimage.distance_transform_edt(L.water)
    for y, x in zip(*np.nonzero((deepness > 9) & (deepness < 26) & (rng.random((H, W)) < 0.0011))):       # lilies along the shores
        if not 960 < y < 1080 and not L.free_way[max(0, y - 20):y + 20, max(0, x - 20):x + 20].any():
            L.stamp([F.lily(1), F.lily(2)][n % 2], int(x) - 6, int(y) - 4)
            n += 1
    print(f'  {trees} trees, {bushes} bushes, {under + grass} ferns and tufts, {flowers} flowers, {stones} stones, {n} lilies')
