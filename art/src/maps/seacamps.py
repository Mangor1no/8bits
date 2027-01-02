"""The camps of the shadows on the Saltmere Coast, and the places of the small creatures round its two towns (see camps.py and meadowcamps.py, whose rules hold here too: open on every side, a few big things at the rim to run round, the
middle free). Near the harbour they live on the people's new fields, near the Court in what the merfolk once planted; between the two lies what both have given up: a wreck, a bell, salt pans, a marsh without water, and in all of it the fog
has moved in."""
import math

import numpy as np

from maps import campkit as C
from maps import flora as F
from maps import goods
from maps import meadowcamps as D
from maps import mosskit as K
from maps import pieces as P
from maps import seagoods as Sg
from maps import shore as Sh
from maps import stuff as T
from maps.camps import GLOOM, LOGS, WAR, Camp
from maps.kit import trim

CROW = ('#4a3a7a', '#2e2450', '#1c1634')
BLACK, WHITE, TEAR = [C.feather(i, CROW) for i in range(2)], [C.feather(i) for i in range(2)], [C.claws(i) for i in range(2)]
SHELLS, WEED = [Sh.shells(i) for i in range(6)], [Sg.weed(i) for i in range(4)]
SEA = [Sg.thrift(0), Sg.thrift(1), Sg.holly(0), Sg.thrift(2)]


def pinks(c, a, q, n=9, seed=0, wide=36, deep=16):
    """A patch of what flowers here."""
    x, y = c.p(a, q)
    for i in range(n):
        t, k = i * 2.4 + seed, math.sqrt((i + 0.5) / n)
        u, v = x + math.cos(t) * wide * k, y + math.sin(t) * deep * k
        if not c.open(u, v, 5):
            c.L.put(SEA[(i + seed) % 4], u, v, None)


# ---- round the two towns: small creatures, none of the Night's

def gulls(c):
    """Gull Meadow: somebody's boat lies there, bottom up, and has become a house for whoever lays eggs."""
    c.earth(0.6)
    for i, (a, q, col) in enumerate(((214, 0.88, 'blue'), (330, 0.90, 'yellow'))):
        c.put(Sg.upturned(col, i), a, q, (82, 18), form=12)
    for i, (a, q) in enumerate(((268, 0.88), (160, 0.88), (20, 0.90), (102, 0.90))):
        c.den('nest', a, q, i)
    D.pool(c, 60, 0.62, 60, 24, lilies=2, seed=4)
    c.dens.append(tuple(int(v) for v in c.p(60, 0.62)))
    c.strew(WHITE, 18, 0.2, 1.2)
    for i, (a, q) in enumerate(((240, 1.06), (300, 1.08), (186, 1.06), (44, 1.06), (130, 1.06))):
        pinks(c, a, q, 9, i)


def dikes(c):
    """The Potato Dikes: what the people planted on the merfolk's ground. It grows well, and sometimes it gets up and goes."""
    for i, (dx, dy, w, h) in enumerate(((-196, -118, 140, 50), (34, -124, 148, 50), (-176, 84, 130, 48), (50, 84, 136, 46))):
        c.L.field(c.x + dx, c.y + dy, w, h)
        for y in range(c.y + dy + 14, c.y + dy + h, 17):
            for x in range(c.x + dx + 9, c.x + dx + w - 5, 16):
                if c.rng.random() < 0.66:
                    c.L.put(Sg.potato(x % 3), x, y, None)
    c.earth(0.66)
    c.strew([K.clod(i) for i in range(3)], 14, 0.1, 1.0)
    c.put(P.SCARE, 264, 0.62, (10, 6))
    for i, (a, q) in enumerate(((204, 0.96), (336, 0.96), (150, 0.96), (34, 0.96))):
        c.den(('mound', 'hole')[i % 2], a, q, i + 1)
    for a, q in ((184, 0.88), (4, 0.90)):
        c.put(goods.sacks(1), a, q, (24, 10))


def clover(c):
    """The Clover Dike: bees from the harbourmaster's own hives. He counts them, as he counts everything."""
    c.earth(0.54)
    for i, (a, q) in enumerate(((212, 0.92), (322, 0.92), (150, 0.92), (30, 0.92))):
        c.den('hive', a, q, i + 1)
    c.stack(268, 0.90, 2)
    for i in range(9):
        D.flowers(c, i * 41 + 8, 1.08 + 0.05 * (i % 2), 10, ((2, 3, 1), (2, 0, 2), (3, 2, 5))[i % 3], 38, 16, i)


def poppies(c):
    """The Poppy Bank: red as far as one sees, and under it somebody who doesn't want to be woken."""
    c.earth(0.56)
    for i, (a, q) in enumerate(((206, 0.92), (334, 0.92), (92, 0.92))):
        c.den('toadstools', a, q, i)
    c.put(P.SCARE, 270, 0.84, (10, 6))
    c.put(T.cart(6), 164, 0.90, (60, 18, -14))
    for i in range(11):
        D.flowers(c, i * 33 + 4, 0.98 + 0.14 * (i % 2), 11, ((0, 0, 2), (0, 3, 0), (0, 0, 5))[i % 3], 42, 17, i)


def pearls(c):
    """The Pearl Shallows: nobody has dived here since the quarrel, and the clams have grown careless. All of it lies under water as deep as an ankle, and here, too, the corals stand in it and nowhere else."""
    for i, (a, q) in enumerate(((212, 0.90), (270, 0.92), (330, 0.90), (30, 0.94), (150, 0.94))):
        x, y = next((x, y) for x, y in (c.p(a, q - k * 0.04) for k in range(16)) if c.L.lagoon[int(y) - 22:int(y) + 8, int(x) - 34:int(x) + 34].all())         # (all of it in the water)
        c.L.put(Sh.clam(i, i % 2 == 0), x, y, (44, 12), what='shell', sun=False)['wet'] = True
        c.dens.append((int(x), int(y + 10)))
    for i, (a, q, kind, col) in enumerate(((240, 1.02, 'horn', 'red'), (300, 1.04, 'brain', 'amber'), (186, 1.04, 'tube', 'cream'), (356, 1.04, 'table', 'rose'), (60, 1.06, 'brain', 'teal'), (118, 1.04, 'horn', 'amber'))):
        x, y = c.p(a, q)
        for im, u, v in ((Sh.reef(kind, i, col), x, y), (Sh.kelp(i, 24), x + 34, y + 9)):
            if c.L.lagoon[int(v) - 12:int(v) + 6, int(u) - 20:int(u) + 20].all():
                c.L.put(im, u, v, None, what='coral', sun=False)['wet'] = True


def garden(c):
    """The Shell Garden: a merfolk gardener laid it out on dry land, to show that it can be done: agaves and prickly pears, each in its ring of shells. What they wanted to plant there first didn't last a day out of the water."""
    c.earth(0.56, 'sand')
    for i, (a, q) in enumerate(((208, 0.92), (244, 0.96), (296, 0.96), (332, 0.92), (150, 0.96), (30, 0.96), (90, 0.98))):
        c.put(Sh.nest(i), a, q, (40, 12), form=10)
    for i, (a, q) in enumerate(((270, 0.90), (176, 0.92), (4, 0.92))):
        c.den('toadstools', a, q, i + 1)
    for i, (a, q) in enumerate(((226, 1.16), (314, 1.16), (60, 1.14), (122, 1.14))):
        pinks(c, a, q, 7, i)


def brook(c):
    """The Reed Brook: fish traps that somebody set and somebody else opens every night. The frogs say they know nothing."""
    c.earth(0.56)
    for i, (a, q, rx, ry) in enumerate(((240, 0.62, 58, 23), (320, 0.66, 52, 22), (110, 0.66, 60, 23))):
        D.pool(c, a, q, rx, ry, of='flood', lilies=0, reeds=3, seed=i + 5)
        c.dens.append(tuple(int(v) for v in c.p(a, q)))
    for i, (a, q) in enumerate(((204, 0.94), (348, 0.94), (150, 0.94))):
        c.put((Sh.jars(1, 2), Sh.net(1), Sh.jars(3, 3))[i], a, q, (30, 9))
    for i, (a, q) in enumerate(((270, 1.06), (180, 1.06), (76, 1.06))):
        pinks(c, a, q, 8, i + 2)


# ---- between them: the shadows

def flats(c):
    """The Fog Flats: here the road goes into the fog, and not everybody's lantern has come out again."""
    c.earth(0.8)
    for a, q, rx, ry in ((230, 0.52, 62, 25), (20, 0.56, 54, 23), (130, 0.60, 50, 21)):
        c.pour('flood', a, q, rx, ry)
        c.dens.append(tuple(int(v) for v in c.p(a, q)))
    c.put(Sg.rowboat('wreck', 3), 206, 0.92, (70, 16), form=12)
    for i, (a, q) in enumerate(((316, 0.92), (160, 0.94), (40, 0.94))):
        c.light(C.cage(i), a, q)
    for i, (a, q) in enumerate(((262, 1.14), (338, 1.16))):
        c.roost(30 + i * 3, a, q)
    c.fire(270, 0.10, 116)
    c.doors()


def toll(c):
    """The Toll House: it still stands at the top of its stair, and somebody still takes toll. He doesn't want money."""
    c.earth(0.94)
    from maps import islands as Is
    h = Is.cube(1, 92, 74, 56, 'lime', 1, 'smoke', False)
    c.put(h['im'], 250, 0.72, (88, 30), what='house').update(roof=True, box=(46, 0))
    x, y = c.p(250, 0.72)
    c.dens.append((int(x - 16), int(y + 14)))
    c.put(goods.rack(1), 322, 0.86, (44, 10))
    for i, (a, q) in enumerate(((190, 0.90), (352, 0.90))):
        c.L.move('banner-night', *c.p(a, q), block=(6, 4))
    for i, (a, q) in enumerate(((150, 0.90), (24, 0.92))):
        c.den('tent', a, q, i + 1)
    c.fire(80, 0.20, 118)
    c.bed(60, 0.66)
    c.doors()


def patience(c):
    """The Wreck of the Patience: she was three days overdue when the fog let go of her. Her crew never left her."""
    c.earth(0.72, 'sand')
    x, y = c.p(262, 0.56)
    c.L.put(Sg.wreck(), x, y, (150, 30), form=24)
    c.dens.append((int(x - 30), int(y + 18)))
    c.dens.append((int(x + 52), int(y + 14)))
    for i, (a, q) in enumerate(((186, 0.90), (354, 0.90), (140, 0.94))):
        c.put((Sg.planks(0), Sh.driftwood(1), Sg.planks(1))[i], a, q, (44, 10))
    for i, (a, q) in enumerate(((206, 0.96), (336, 0.96))):
        c.put((T.cask(1), T.boxes(3))[i], a, q)
    c.light(C.cage(), 168, 0.76)
    c.light(C.cage(1), 16, 0.76)
    c.fire(84, 0.34, 124)
    c.bed(122, 0.68)
    c.doors()


def bell(c):
    """The Drowned Bell: it rang the tide for the Court, until the tide stayed away. At night it rings by itself, and nobody has liked the hour it strikes."""
    c.earth(0.8)
    x, y = c.p(270, 0.44)
    c.L.put(Sh.oldbell(), x, y, (88, 18), form=14, what='monument')
    c.hearth = (int(x), int(y + 30))
    for i, (a, q) in enumerate(((160, 0.96), (20, 0.96))):
        c.den('burrow', a, q, i)
    for i in range(8):
        c.light(C.candle(i), i * 45 + 20, 0.60, 34, GLOOM, 8, 0.4)
    for i, (a, q) in enumerate(((206, 0.96), (334, 0.96))):
        c.put(Sh.ruin(i), a, q, (46, 14))
    for a, q, rx, ry in ((190, 0.62, 44, 19), (352, 0.64, 46, 20), (90, 0.74, 48, 20)):
        c.pour('flood', a, q, rx, ry)
        c.dens.append(tuple(int(v) for v in c.p(a, q)))


def milestones(c):
    """The Crooked Milestones: once they said how far it is to the sea. Somebody has turned them, and now they say how far it isn't."""
    c.earth(0.82)
    for i, (a, q) in enumerate(((210, 0.90), (246, 0.94), (294, 0.94), (330, 0.90), (150, 0.94), (30, 0.94))):
        c.put(F.menhir(110 + i, 24, 46 - i % 3 * 5, ['#4a4c64', '#7f8cb0', '#aab6d0', '#ccd4e4', '#e6eaf2', '#f6f7f8', '#ffffff']), a, q, (20, 11))
    for i, (a, q) in enumerate(((184, 0.96), (4, 0.96), (90, 0.96))):
        c.den('thorns', a, q, i)
    c.fire(0, 0, 118)
    c.strew(TEAR, 9, 0.3, 1.2)
    for a, q in ((206, 0.56), (334, 0.58)):
        c.bed(a, q)


def fogbank(c):
    """The Fog Bank: a lantern stands here for everybody who went to look where the fog ends. They still burn."""
    c.earth(0.84, 'sand')
    for i in range(7):
        c.light(C.post(i * 2 + 1, True), i * 51 + 14, 0.82 + 0.10 * (i % 2), 50, '#ffd890', 30, 0.5)
    for a, q, rx, ry in ((214, 0.50, 60, 25), (330, 0.54, 52, 22), (96, 0.60, 62, 25)):
        c.pour('flood', a, q, rx, ry)
        c.dens.append(tuple(int(v) for v in c.p(a, q)))
    c.put(Sh.driftwood(3), 196, 1.02, (44, 10))
    c.roost(42, 250, 1.16)
    c.fire(270, 0.06, 108)


def cove(c):
    """Smugglers' Cove: salt, lamp oil and apples, on their way between two towns that don't talk to each other. Somebody was quicker than the customs."""
    c.earth(0.74, 'sand')
    c.put(Sg.rowboat('tar', 2), 210, 0.90, (70, 16), form=12)
    c.put(Sg.rowboat('wreck', 5, None, True), 336, 0.92, (70, 16), form=12)
    for i, (a, q) in enumerate(((250, 0.86), (292, 0.88), (150, 0.90))):
        c.den('tent', a, q, i + 2)
    for i, (a, q) in enumerate(((184, 0.84), (270, 0.92), (8, 0.86))):
        c.put((T.boxes(0), T.cask(5), T.boxes(12))[i], a, q)
    c.light(C.cage(), 226, 0.70)
    c.fire(80, 0.18, 124)
    c.bed(60, 0.66)
    c.bed(118, 0.64)
    c.doors()


def pans(c):
    """The Salt Pans: the sun did the work here, and three families lived on it. Since the sun comes late the pans are only water, and something rakes in them that is not looking for salt."""
    c.earth(0.9, 'sand')
    for i, (dx, dy, w, h) in enumerate(((-150, -92, 62, 24), (4, -100, 66, 24), (146, -84, 58, 23), (-160, 66, 60, 24), (120, 78, 64, 24))):
        c.L.pour('flood', c.x + dx, c.y + dy, w, h)
        c.dens.append((int(c.x + dx), int(c.y + dy)))
    for i, (a, q) in enumerate(((194, 1.02), (254, 1.02), (286, 1.02), (340, 1.02), (164, 1.04), (10, 0.98))):
        c.put(Sh.heap(i), a, q, (34, 14), form=12)
    c.put(T.barrow(2), 180, 0.84)
    c.fire(90, 0.16, 118)
    c.bed(72, 0.56)
    c.doors()


def cracked(c):
    """The Cracked Marsh: here one could have moored a boat. Somebody has; she has been waiting for the tide for three years."""
    c.put(Sg.rowboat('green', 7), 222, 0.84, (70, 16), form=12)
    for i, (a, q) in enumerate(((270, 0.98), (150, 1.0))):
        c.put(Sh.ruin(i + 1), a, q, (46, 14))
    c.put(Sh.driftwood(2), 30, 0.94, (44, 10))
    for a, q, rx, ry in ((250, 0.44, 52, 22), (40, 0.52, 56, 23), (140, 0.56, 46, 20)):
        c.pour('flood', a, q, rx, ry)
        c.dens.append(tuple(int(v) for v in c.p(a, q)))
    c.fire(0, 0, 112)
    c.strew(SHELLS, 12, 0.3, 1.1)


def channels(c):
    """The Dry Channels: the merfolk's streets, before the water was led away from them. The lamps are still up, and the columns of a way that nobody walks on."""
    for i, (a, q) in enumerate(((208, 0.90), (332, 0.90), (150, 0.92), (30, 0.92))):
        c.put(Sh.orb_lamp(i), a, q, (8, 5))
    for i, (a, q) in enumerate(((246, 0.96), (294, 0.96), (180, 0.98))):
        c.put(Sh.ruin(i), a, q, (46, 14))
    for a, q, rx, ry in ((224, 0.50, 46, 20), (20, 0.50, 50, 21)):
        c.pour('flood', a, q, rx, ry)
        c.dens.append(tuple(int(v) for v in c.p(a, q)))
    c.den('burrow', 120, 0.92, 2)
    c.fire(90, 0.14, 112)
    c.strew(WEED, 6, 0.3, 1.1)


def beacon(c):
    """The Cold Beacon: when the harbour was in danger a fire was to burn up here. It was laid, and it is still laid; those who stand round it see to that."""
    c.earth(0.92, 'road')
    x, y = c.p(270, 0.34)
    c.L.put(K.pyre(), x, y, (84, 26), form='round')
    c.put(goods.rack(), 212, 0.86, (44, 10))
    c.put(goods.rack(2), 330, 0.86, (44, 10))
    c.den('tent', 186, 0.84, 3)
    c.den('tent', 354, 0.84, 1)
    c.den('straw', 140, 0.94, 2)
    for a in (236, 304):
        c.L.move('banner-night', *c.p(a, 0.9), block=(6, 4))
    c.fire(90, 0.34, 124)
    c.bed(126, 0.70)
    c.light(C.cage(), 40, 0.88)
    c.doors()


def cliff(c):
    """The Black Cliff: from here one sees the harbour and the Court at the same time. Whoever wanted to keep them apart would stand exactly here."""
    c.earth(0.94, 'road')
    for i, (a, q) in enumerate(((206, 0.84), (258, 0.84), (310, 0.84))):
        c.den('tent', a, q, i)
    for i, a in enumerate((232, 284, 338, 180)):
        c.L.move('banner-night', *c.p(a, 0.92), block=(6, 4))
    for i, (a, q) in enumerate(((158, 0.90), (20, 0.90))):
        c.put(goods.rack(i), a, q, (44, 10))
    c.put(goods.drum(0), 128, 0.86, (32, 14), form=12)
    c.put(goods.drum(1), 52, 0.86, (32, 14), form=12)
    c.fire(90, 0.10, 132)
    c.bed(108, 0.60)
    c.bed(70, 0.62)
    c.light(C.cage(1), 4, 0.84)
    c.doors()


SCENES = {'Gull Meadow': gulls, 'The Potato Dikes': dikes, 'The Clover Dike': clover, 'The Poppy Bank': poppies, 'The Pearl Shallows': pearls, 'The Shell Garden': garden, 'The Reed Brook': brook, 'The Fog Flats': flats, 'The Toll House': toll,
          'The Wreck of the Patience': patience, 'The Drowned Bell': bell, 'The Crooked Milestones': milestones, 'The Fog Bank': fogbank, "Smugglers' Cove": cove, 'The Salt Pans': pans, 'The Cracked Marsh': cracked, 'The Dry Channels': channels,
          'The Cold Beacon': beacon, 'The Black Cliff': cliff}
crates, barrel = lambda i=0: T.boxes((1, 0, 5, 2, 8, 7, 3)[int(i) % 7]), lambda i=0: T.cask((1, 4, 0, 2, 5)[int(i) % 5])
STONES = [lambda i: F.stone(150 + i % 8, 26, 22)]
DRIFT = [lambda i: Sh.driftwood(int(i) % 5), *STONES]
HAVE = {'Gull Meadow': (['nest'], [crates, *STONES]), 'The Potato Dikes': (['mound', 'hole'], [T.basket, goods.sacks]), 'The Clover Dike': (['hive'], STONES), 'The Poppy Bank': (['toadstools', 'hole'], STONES),
        'The Pearl Shallows': (['dew'], DRIFT[:1]), 'The Shell Garden': (['toadstools'], DRIFT[:1]), 'The Reed Brook': (['dew', 'nest'], [T.basket, barrel]),
        'The Fog Flats': (['burrow'], DRIFT), 'The Toll House': (['tent'], WAR), 'The Wreck of the Patience': (['tent'], [crates, barrel, *DRIFT[:2]]), 'The Drowned Bell': (['burrow'], STONES), 'The Crooked Milestones': (['burrow', 'thorns'], STONES),
        'The Fog Bank': (['burrow'], DRIFT), "Smugglers' Cove": (['tent', 'burrow'], [crates, barrel, goods.sacks]), 'The Salt Pans': (['burrow'], [goods.sacks, barrel]), 'The Cracked Marsh': (['burrow'], DRIFT),
        'The Dry Channels': (['burrow'], DRIFT), 'The Cold Beacon': (['tent', 'straw'], WAR), 'The Black Cliff': (['tent'], WAR)}


def lairs(L):
    """Where a boss waits."""
    from maps.saltmere import LAIRS
    at = {k: (x, y) for k, x, y in LAIRS}
    c = Camp(L, ('', *at['caravan'], 150))                                                  # the Lost Caravan: what fell off it on the way here
    c.way = L.road
    for i, (a, q) in enumerate(((204, 1.06), (330, 1.08), (20, 1.06), (150, 1.08))):
        c.put((T.boxes(12), T.boxes(3), T.cask(3), T.boxes(6))[i], a, q)
    for i in range(6):
        c.light(C.candle(i), i * 60 + 20, 0.86, 34, GLOOM, 8, 0.4)
    c = Camp(L, ('', *at['siren'], 130))                                                    # the Siren: everything that somebody has ever thrown to her
    c.way = L.road
    c.strew(SHELLS, 9, 0.3, 1.3)
    for i in range(6):
        c.light(C.candle(i), i * 60 + 10, 0.9, 34, GLOOM, 8, 0.4)
    c = Camp(L, ('', *at['bog-wyrm'], 150))                                                 # the Bog Wyrm, in the last of its water
    c.way = L.road
    for a, q, rx, ry in ((206, 0.9, 58, 24), (336, 0.94, 52, 22), (90, 0.9, 60, 24)):
        c.pour('flood', a, q, rx, ry)
    for i, (a, q) in enumerate(((240, 1.14), (160, 1.10))):
        c.put(Sh.ruin(i), a, q, (46, 14))
