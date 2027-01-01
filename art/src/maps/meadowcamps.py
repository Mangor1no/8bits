"""Where the creatures round Wickhaven live (levels 1 to 4). Nothing of the Night is here: no violet fire, no stolen lanterns, no stakes, no rags. Each place shows who lives in it: nests and a goose house, skeps in
the blossom, toadstools in a ring, mounds in a turnip field, clear puddles with lilies. As in the shadows' camps (maps/camps.py) a few big things stand at the rim, far apart, and the middle is free to run."""
import math

from maps import campkit as C
from maps import camps
from maps import flora as F
from maps import goods
from maps import stuff as T
from maps import houses as Q
from maps import meadowkit as M
from maps import mosskit as K
from maps import pieces as P
from maps.lay import BLOOM, BUSH, ROSE

barrow, scare, LOGS = T.barrow, P.SCARE, camps.LOGS
crates, barrel = lambda i=0: T.boxes((1, 0, 5, 2, 8, 7, 3)[int(i) % 7]), lambda i=0: T.cask((1, 4, 0, 2, 5)[int(i) % 5])
REEDS = [F.reeds(i) for i in range(6)]
camps.DEN.update(nest=lambda i: (M.nest(i), (44, 16), 'round'), mound=lambda i: (M.mound(i), (54, 15), 14), toadstools=lambda i: (M.toadstools(i), (46, 14), 'round'), hive=lambda i: (M.hives(i), (66, 12), 12),
                 hole=lambda i: (K.burrow(i, True), (70, 18), 16))                  # (and suds and dew, that slimes and frogs come out of)
camps.WIDE.update(nest=50, mound=58, toadstools=60, hive=70, hole=72, suds=70, dew=70)
GOLD = '#ffd890'


def flowers(c, a, q, n=9, kinds=(0, 1, 3), wide=34, deep=15, seed=0):
    """A patch of them."""
    x, y = c.p(a, q)
    for i in range(n):
        t, k = i * 2.4 + seed, math.sqrt((i + 0.5) / n)
        u, v = x + math.cos(t) * wide * k, y + math.sin(t) * deep * k
        if not c.open(u, v, 5):
            c.L.put(BLOOM[kinds[i % len(kinds)]], u, v, None)


def pool(c, a, q, rx=46, ry=20, of='dew', lilies=3, reeds=2, seed=0):
    """Clear water, so shallow that one runs through it, with lily pads on it and reeds behind."""
    x, y = c.p(a, q)
    c.L.pour(of, x, y, rx, ry)
    for i in range(lilies):
        pad = F.lily(i * 3 + seed)
        t = i * 2.3 + seed * 1.7 + 0.6
        c.L.pads.append((pad, int(x + math.cos(t) * rx * 0.55 - pad.shape[1] / 2), int(y + math.sin(t) * ry * 0.5 - pad.shape[0] / 2)))
    for i in range(reeds):
        c.L.put(REEDS[(i + seed) % 6], x + (i - (reeds - 1) / 2) * 30 + rx * 0.3, y - ry * 0.95, None, form='flat')


def goose(c):
    """The Goose Meadow: the goose house at the gate. Since nobody comes to let them out they have been in charge of it."""
    c.earth(0.62)
    h = Q.hut(11, Q.STRAW, 66, 'planks')
    c.put(h['im'], 205, 0.88, (68, h['deep'] + 4), what='house').update(roof=True, box=(50, 0))
    hx, hy = c.p(205, 0.88)
    c.dens.append((int(hx), int(hy) + 12))
    for dx, dy in ((54, 4), (80, 10)):                                              # the eggs, beside its door
        c.L.put(goods.basket(0), hx + dx, hy + dy, (24, 10))
    for i, (a, q) in enumerate(((318, 0.86), (22, 0.90), (112, 0.88), (160, 0.80))):
        c.den('nest', a, q, i)
    pool(c, 62, 0.66, 62, 24, lilies=4, seed=1)
    c.dens.append(tuple(int(v) for v in c.p(62, 0.66)))
    c.stack(252, 0.94)                                                              # (not further east: the road runs close by there)
    c.strew([C.feather(i) for i in range(2)], 26, 0.2, 1.4)
    for i, (a, q) in enumerate(((180, 1.06), (342, 1.08), (134, 1.10), (248, 1.06), (82, 1.10))):
        flowers(c, a, q, 9, ((0, 3, 1), (3, 0, 5), (1, 3, 2))[i % 3], seed=i)


def cherries(c):
    """The Cherry Hill, on the cliff right over the town: cherry trees in bloom, each by itself, and under them the bees. Somebody came up here to eat in the sun, and left in a hurry."""
    c.earth(0.60)
    for i, (a, q) in enumerate(((200, 1.02), (247, 0.86), (297, 0.84), (342, 1.00), (158, 1.10), (24, 1.08))):
        x, y = c.p(a, q)
        c.L.put(ROSE[i % 2], x, y, (18, 11))['tree'] = True
        flowers(c, a, q, 7, ((0, 3, 0), (3, 0, 2), (2, 0, 3))[i % 3], 30, 12, i)
    for i, (a, q) in enumerate(((224, 0.84), (318, 0.82), (182, 0.66))):
        c.den('hive', a, q, i + 5)
    for i, (a, q, rx, ry) in enumerate(((92, 0.62, 50, 20), (8, 0.62, 44, 18), (146, 0.74, 42, 17))):                 # the dew that lies here till noon, and who lives in it
        pool(c, a, q, rx, ry, lilies=2, reeds=0, seed=i + 2)
        c.dens.append(tuple(int(v) for v in c.p(a, q)))
    x, y = c.p(268, 0.70)                                                            # a cloth on the grass, and what was on it
    c.L.stamp(M.cloth(), int(x - 43), int(y - 24))
    for im, dx, dy in ((goods.basket(1), -34, -14), (goods.basket(0), 58, 12)):
        c.L.put(im, x + dx, y + dy, (24, 10))


def washing(c):
    """The Washing Stones: here, at the river, the town does its washing. What lives in the suds has never been seen so clean."""
    c.earth(0.80)
    for i, (dx, dy) in enumerate(((196, -66), (212, -6), (150, 46))):                # flat stones on the way to the water, a tub beside each
        c.L.put(M.washstone(i), c.x + dx, c.y + dy, (44, 13), form=7)
    for i, (dx, dy) in enumerate(((136, -74), (150, -12), (90, 40))):
        c.L.put(goods.tub(i), c.x + dx, c.y + dy, (31, 14))
        for j in range(4):                                                          # from each tub the suds run back to the river
            c.L.pour('suds', c.x + dx - 4 + j * 21, c.y + dy + 8 + j * 4, 21 - j * 2, 9 - j * 0.6)
    for kind, a, q in (('washing', 290, 0.88), ('washing-2', 248, 0.90), ('washing-2', 202, 0.94), ('washing', 118, 1.14)):
        x, y = (int(v) for v in c.p(a, q))
        c.L.move(kind, x, y)
        c.L.hung.append((x - 50, y - 46, x + 50, y + 6))
        c.L.footing('washing', x, y, 92, 6)
    c.den('suds', 92, 0.80, 2)
    c.den('suds', 118, 0.84, 1)
    for i, (a, q) in enumerate(((162, 0.70), (40, 1.04))):
        pool(c, a, q, 40, 17, lilies=2, reeds=1, seed=i + 3)
        c.dens.append(tuple(int(v) for v in c.p(a, q)))
    c.put(goods.basket(0, linen=True), 270, 0.84, (24, 10))
    c.put(goods.basket(1, linen=True), 226, 0.90, (24, 10))
    c.put(goods.basket(2, linen=True), 100, 1.18, (24, 10))
    flowers(c, 180, 1.08, 9, (1, 2, 1))
    flowers(c, 318, 1.10, 8, (1, 0, 3), seed=2)


def orchard(c):
    """The Orchard: the trees stand in rows round it (wickhaven.mae). The bees are Mae's, more or less; what has curled up under the trees is nobody's."""
    c.earth(0.56)
    for i, (a, q) in enumerate(((222, 0.86), (316, 0.88), (172, 0.90))):
        c.den('hive', a, q, i)
    for i, (a, q) in enumerate(((36, 0.84), (128, 0.86))):
        c.den('hole', a, q, i + 2)
    c.cover(BUSH)
    for a, dx, dy in ((268, 0, 0), (268, 27, 5), (268, -26, 7), (350, 0, 0), (350, -27, 6)):                    # what Mae picked, and had to leave
        x, y = c.p(a, 0.86)
        c.L.put(goods.basket(1), x + dx, y + dy, (24, 10))
    for i, (a, q) in enumerate(((198, 1.04), (244, 1.04), (292, 1.06), (338, 1.06), (152, 1.06), (82, 0.98))):       # all that they fly to
        flowers(c, a, q, 11, ((3, 1, 0), (1, 5, 3), (2, 3, 1))[i % 3], 38, 15, i)


def hay(c):
    """The Miller's Field: straw, piled as high as huts, and the last sacks of the harvest. Somebody always gets there before the miller."""
    c.earth(0.74)
    for a, q, n in ((222, 0.96, 3), (322, 1.0, 3), (98, 1.04, 4)):
        c.stack(a, q, n)
    c.put(goods.sacks(1), 196, 0.90)
    c.put(goods.sacks(), 207, 0.96)
    c.put(T.cart(6), 356, 0.92, (60, 18, -14), form=18)
    for i, (a, q) in enumerate(((268, 0.84), (60, 0.88))):
        c.den('nest', a, q, i + 1)
    for i, (a, q) in enumerate(((150, 0.86), (26, 0.80), (176, 0.72))):
        c.den('hole', a, q, i + 4)
    c.cover(BUSH)
    c.strew([C.feather(i) for i in range(2)], 10, 0.3, 1.2)
    flowers(c, 128, 1.08, 9, (3, 0, 3))
    flowers(c, 292, 1.08, 9, (0, 1, 0), seed=3)


def beans(c):
    """The Bean Field: beans on their frames on both sides, in bloom, and the whole air hums."""
    c.earth(0.84)
    for i, (dx, dy) in enumerate(((-214, -78), (-238, -14), (-206, 44), (-288, -48), (-302, 16), (-270, 74), (244, -96), (304, -58), (262, -24), (322, 12))):       # (one runs through between them)
        c.L.put(M.trellis(i), c.x + dx, c.y + dy, (50, 7), form='flat')
    for i, (a, q) in enumerate(((232, 0.90), (312, 0.94), (106, 0.92))):
        c.den('hive', a, q, i + 3)
    for i, (a, q) in enumerate(((150, 0.66), (40, 0.90))):
        c.den('toadstools', a, q, i)
    c.put(scare, 270, 0.84, (10, 6))
    c.put(goods.basket(1), 281, 0.92, (24, 10))
    c.put(goods.sacks(), 258, 0.94)
    flowers(c, 270, 1.10, 11, (1, 3, 5))
    flowers(c, 112, 1.10, 9, (3, 1, 0), seed=1)


def turnips(c):
    """The Turnip Field: a wagon came through here at dusk. It got no further, and what fell off it has taken root."""
    c.earth(0.86)
    c.put(goods.wagon(), 170, 0.50, (78, 24, -16), form=24)
    x, y = c.p(170, 0.50)
    there = []                                                                      # its load lies where it rolled: thick behind the wagon, then fewer and fewer
    while len(there) < 15:
        t = c.rng.random() ** 1.5
        q = x + 54 + t * 150, y + 2 + t * 24 + c.rng.uniform(-1, 1) * (11 + 30 * t)
        if all(math.hypot(q[0] - u, (q[1] - v) * 1.4) > 21 for u, v in there):
            there.append(q)
    for i, (u, v) in enumerate(sorted(there, key=lambda p: p[1])):
        c.L.put(M.turnip(i), u, v, None)
    for i, (a, q) in enumerate(((226, 0.84), (314, 0.84), (14, 0.86), (84, 0.86))):
        c.den('mound', a, q, i)
    for i, (a, q) in enumerate(((128, 0.88), (338, 0.72))):
        c.den('hole', a, q, i + 6)
    c.cover(BUSH)
    c.put(scare, 268, 0.90, (10, 6))
    c.put(goods.sacks(1), 196, 0.96)
    c.put(barrow(1), 52, 0.94)
    flowers(c, 290, 1.08, 9, (0, 3, 1))


def shore(c):
    """The Mere Shore: a boat that nobody has missed. Geese on deck, frogs in the bilge."""
    c.earth(0.84, 'road')
    c.put(goods.boat(sail=False), 228, 0.62, (96, 22), form=22)
    for i, (a, q) in enumerate(((140, 0.66), (20, 0.72), (300, 0.80))):
        pool(c, a, q, 50, 21, lilies=3, reeds=2, seed=i + 6)
        c.dens.append(tuple(int(v) for v in c.p(a, q)))
    for i, (a, q) in enumerate(((184, 0.86), (334, 0.90), (86, 0.90))):
        c.den('nest', a, q, i + 2)
    x, y = c.p(258, 0.92)                                                            # her cargo, in one place
    for im, dx, dy, w in ((crates(1), 0, 0, 36), (barrel(), 32, 4, 16)):
        c.L.put(im, x + dx, y + dy, (w, 9), form='round' if w == 16 else 9)
    for i, (a, q) in enumerate(((54, 0.94), (112, 0.96))):                          # driftwood
        c.put(LOGS[i], a, q, (int(LOGS[i].width * 0.9), 12), form=10)
    c.strew([C.feather(i) for i in range(2)], 12, 0.3, 1.2)


def pond(c):
    """The Heron Pond: the heron has gone. Those whom it ate have noticed."""
    c.earth(0.66)
    for i, (a, q, rx, ry) in enumerate(((212, 0.72, 46, 19), (318, 0.74, 50, 20), (96, 0.70, 60, 22), (22, 0.80, 42, 17))):
        pool(c, a, q, rx, ry, lilies=3, reeds=2, seed=i)
        c.dens.append(tuple(int(v) for v in c.p(a, q)))
    for i, (a, q) in enumerate(((150, 0.88), (52, 0.92))):
        c.put(LOGS[i], a, q, (int(LOGS[i].width * 0.9), 12), form=10)
    for i, (a, q) in enumerate(((180, 1.04), (128, 1.06), (74, 1.08))):
        flowers(c, a, q, 8, ((1, 2, 1), (2, 1, 3), (1, 3, 1))[i], seed=i)


def fairies(c):
    """The Mushroom Ring: whoever steps into it hears music. They dance in it, and don't like to be watched."""
    c.earth(0.84)
    for i in range(18):
        a = i * 20 + 6
        front = 22 < a < 158
        if i % 3 == 1 or front and i % 2:                                           # (wide gaps: one runs in and out everywhere)
            continue
        r = (8, 11, 13)[i % 3] if front else (12, 15, 10)[i % 3]
        im = M.toadstool(r, r + 3, i)
        c.put(im, a, 1.0 + 0.05 * (i % 2), None, what='mushroom')
    for i, (a, q) in enumerate(((232, 0.80), (306, 0.80), (178, 0.82), (2, 0.82))):
        c.den('toadstools', a, q, i)
    for i, (a, q) in enumerate(((68, 0.86), (122, 0.86))):
        c.den('mound', a, q, i + 1)
    c.hearth = (c.x, c.y)
    for i in range(5):                                                              # the small ones give a little light at night
        x, y = c.p(i * 72 + 34, 0.52)
        c.L.put(M.toadstool(6, 7, i, M.GLOW), x, y, None, lit=C.warm, what='mushroom')
        c.L.lamp(x, y - 4, 40, GOLD, 8, 0.45)
    flowers(c, 270, 0.96, 11, (2, 5, 1))
    flowers(c, 204, 1.08, 8, (1, 2, 5), seed=2)
    flowers(c, 336, 1.08, 8, (5, 1, 2), seed=4)


SCENES = {'The Goose Meadow': goose, 'The Cherry Hill': cherries, 'The Orchard': orchard, 'The Washing Stones': washing, 'The Bean Field': beans, 'The Turnip Field': turnips, 'The Heron Pond': pond, 'The Miller\'s Field': hay, 'The Mere Shore': shore,
          'The Mushroom Ring': fairies}
FARM, WILD = [goods.sacks, T.basket, crates, barrel], [lambda i: LOGS[i % 3], lambda i: F.stump(40 + i % 6), lambda i: F.stone(150 + i % 8, 26, 22)]
# what other dens a place has if there is room, and what stands about in it
HAVE = {'The Cherry Hill': (['hive', 'dew'], [lambda i: goods.basket(1)]), 'The Goose Meadow': (['nest'], [lambda i: goods.basket(0), goods.sacks, barrel]), 'The Orchard': (['hive', 'hole'], [lambda i: goods.basket(1), crates, lambda i: goods.barrow(1)]), 'The Washing Stones': (['suds'], [goods.tub, lambda i: goods.basket(i, linen=True)]),
        'The Bean Field': (['hive', 'toadstools'], FARM), "The Miller's Field": (['hole', 'nest'], FARM), 'The Turnip Field': (['mound', 'hole'], [*FARM, barrow]), 'The Heron Pond': (['dew'], WILD), 'The Mere Shore': (['nest', 'dew'], [crates, barrel, WILD[0]]),
        'The Mushroom Ring': (['mound', 'toadstools'], WILD)}
