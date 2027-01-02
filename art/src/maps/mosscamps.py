"""The camps of the shadows in Mossback Hills, and the places of the small creatures round the village (see camps.py and meadowcamps.py, whose rules hold here too: open on every side, a few big things at the rim to run round, the middle free). Each of them sits in something that
the beastkin made or kept: their carrots, their sheepfold, their feast, their honey, the stones of their dead. What is warm there was stolen."""

from maps import campkit as C
from maps import flora as F
from maps import goods
from maps import lodges as Lo
from maps import meadowcamps as D
from maps import mossgoods as M
from maps import mosskit as K
from maps import pieces as P
from maps import stuff as T
from maps.camps import BRIARS, DEN, GLOOM, LOGS, THORNS, WAR, WIDE, WILD, Camp, wood
from maps.kit import named, trim, vendor

# what lies about in puddles here and nowhere else: honey, the dye of the felt-makers, ice (see ground.LIQUID for the order: its edge, under the far bank, its middle, deeper, the sky on it, a glint)
LIQUID = {'honey': ['#7c4316', '#a8661c', '#cc8a24', '#dc9c30', '#f6cc68', '#fff6cc'], 'dye': ['#1e3a44', '#28505c', '#356a74', '#42808a', '#7ab8b4', '#dcf6ea'], 'ice': ['#7c96c4', '#9db8de', '#bcd4ee', '#cde2f6', '#eaf6ff', '#ffffff']}

DEN.update(cellar=lambda i: (K.cellar(i), (82, 18), 14))
WIDE.update(cellar=92)
CROW = ('#4a3a7a', '#2e2450', '#1c1634')
WOOL = [C.feather(i) for i in range(2)]
BLACK = [C.feather(i, CROW) for i in range(2)]
TEAR = [C.claws(i) for i in range(2)]
CLOD = [K.clod(i) for i in range(3)]
ROOTS = [K.carrot(i) for i in range(3)]
IDOL = named('idol', P.muted(vendor('forest-objects', 'PNG', 'Assets_no_shadow', 'Tree_idol_wolf.png')))
BERRY = [K.berry_bush(61 + i, None, b, 24) for i, b in enumerate((1.0, 0.92, 0.84, 1.0))]


def line(c):
    """The Old Line: here the border ran, by treaty. The posts are gone, the holes are still there, and whoever likes a hole has moved in."""
    c.earth(0.6)
    for i, (a, q) in enumerate(((214, 0.92), (338, 0.94), (120, 0.96))):
        c.put(K.heaped_posts(i), a, q, (62, 18), form=10)
    c.strew([K.old_hole(i) for i in range(3)], 7, 0.25, 0.95)
    for i, (a, q) in enumerate(((270, 0.90), (26, 0.90))):
        c.den('hole', a, q, i + 3)
    for i, (a, q) in enumerate(((170, 0.90), (70, 0.92))):
        c.den('mound', a, q, i)
    for i, (a, q) in enumerate(((240, 1.06), (300, 1.08), (190, 1.06), (50, 1.08), (100, 1.06))):
        D.flowers(c, a, q, 8, ((0, 3, 1), (3, 0, 5), (1, 3, 2))[i % 3], seed=i)


def rows(c):
    """The Carrot Rows: what the bear farmer planted in spring. Radishes came up between the carrots that nobody had sown, and they don't stay where they are. Hedgehogs clear away the rest."""
    for i, (dx, dy, w, h) in enumerate(((-226, -126, 168, 50), (52, -136, 164, 52), (-196, 92, 150, 48), (70, 96, 150, 46))):       # four pieces of field round the trodden middle
        c.L.field(c.x + dx, c.y + dy, w, h)
        for y in range(c.y + dy + 14, c.y + dy + h, 17):
            for x in range(c.x + dx + 9, c.x + dx + w - 5, 15):
                if c.rng.random() < 0.34:
                    c.L.put(K.carrot_top(x % 5), x, y, None)
                elif c.rng.random() < 0.22:
                    im = ROOTS[x % 3]
                    c.L.stamp(im, x - im.width // 2, y - im.height // 2)
    c.earth(0.7)
    c.strew(CLOD, 16, 0.1, 1.0)
    c.strew(ROOTS, 15, 0.15, 0.9)
    for a, q in ((180, 0.94), (2, 0.96)):
        c.put(K.carrot_crate(a), a, q, (28, 10))
    c.put(P.SCARE, 262, 0.60, (10, 6))
    for i, (a, q) in enumerate(((212, 0.98), (328, 0.98))):
        c.den('mound', a, q, i + 2)
    for i, (a, q) in enumerate(((148, 0.98), (34, 0.98))):
        c.den('hole', a, q, i + 1)


def fold(c):
    """The Crooked Fold: a sheepfold that nobody has mended for three winters. The sheep left over the wall. Then the geese moved in, and now it is theirs."""
    c.earth(0.56)
    for i, (a, q) in enumerate(((206, 0.92), (246, 0.98), (318, 0.96), (128, 0.98))):       # what still stands of it: four pieces, and between them one runs in and out
        im = K.dry_wall(i, 3 - i % 2)
        c.put(im, a, q, (im.width - 6, 11), form='flat')
    c.strew(WOOL, 24, 0.1, 1.2)
    for i, (a, q) in enumerate(((282, 0.84), (20, 0.90))):
        c.den('nest', a, q, i)
    for i, (a, q) in enumerate(((176, 0.90), (84, 0.92))):
        c.den('toadstools', a, q, i)
    c.stack(46, 1.0, 2)
    for i, (a, q) in enumerate(((228, 1.08), (300, 1.10), (150, 1.08))):
        D.flowers(c, a, q, 9, ((0, 3, 1), (3, 0, 5), (1, 3, 2))[i % 3], seed=i + 4)


def yard(c):
    """The Felt Yard: Nettle's tubs and frames. The gloomlings like the colours; they have been through all of them."""
    c.earth(0.9, 'road')
    for i, (a, q) in enumerate(((196, 0.80), (218, 0.90), (344, 0.86))):
        c.put(K.vat(i), a, q, (30, 12))
    for i, (a, q) in enumerate(((244, 0.94), (270, 0.90), (298, 0.94))):
        c.put(K.felt(i), a, q, (54, 8), form='flat')
    for a, q, rx, ry in ((200, 0.52, 40, 17), (164, 0.66, 30, 13)):                 # one tub has run out
        c.pour('flood', a, q, rx, ry)                                               # (rinsing water: it moves, as all water does)
    c.fire(40, 0.16, 108)
    c.light(C.cage(), 20, 0.84)
    c.put(T.basket(7), 320, 0.86, (26, 12))
    c.bed(80, 0.7)
    c.doors()


def cellars(c):
    """The Root Cellars: the camp's winter store, under the grass. Somebody in there counts the turnips aloud, and gets to nine."""
    c.earth(0.8)
    for i, (a, q) in enumerate(((228, 0.86), (312, 0.88), (168, 0.84), (14, 0.82))):
        c.den('cellar', a, q, i)
    for i, (a, q) in enumerate(((256, 0.9), (284, 0.94), (146, 0.90), (36, 0.92))):
        c.put((T.cask(1), T.boxes(8), goods.sacks(1), K.carrot_crate(2))[i], a, q)
    c.strew([C.turnip(i) for i in range(3)], 11, 0.2, 0.9)
    for i in range(6):
        c.light(C.candle(i), i * 60 + 30, 0.42, 34, GLOOM, 8, 0.4)
    c.hearth = (c.x, c.y)


def moor(c):
    """The Peat Moor: bricks of it stand there to dry, and will not. Lanterns go about at night that nobody carries."""
    c.earth(0.72)
    for i, (a, q, n) in enumerate(((208, 0.66, 5), (338, 0.60, 4), (148, 0.72, 4), (24, 0.66, 5))):           # in two pairs, by the water it was cut from
        im = M.peat(i, n, 3 - i % 2)
        c.put(im, a, q, (im.width - 8, 15), form=16)
    for i, (a, q) in enumerate(((190, 0.80), (52, 0.80))):
        c.put((T.barrow(0), T.barrow(4))[i], a, q, (26, 9))
    c.light(C.cage(), 232, 0.66)
    c.light(C.cage(1), 62, 0.60)
    for i, (a, q) in enumerate(((186, 1.20), (8, 1.24), (96, 1.06))):
        c.put(named('tree', C.ramped(C.roost(40 + i), ['#2c2430', '#4a4046', '#6a5e5a', '#8a7e6e'])), a, q, (20, 10))


def hollow(c):
    """Bramble Hollow: the boars broke their way in, and the snakes came after them."""
    c.earth(0.86)
    for a, q, rx, ry in ((10, 0.1, 66, 30), (190, 0.34, 46, 21)):
        c.pour('mud', a, q, rx, ry)
    for i, (a, q) in enumerate(((204, 0.96), (236, 1.0), (306, 1.0), (338, 0.96), (128, 1.0), (52, 1.0))):
        x, y = c.p(a, q)
        for k, (dx, dy) in enumerate(((-16, 0), (18, 4))[:2 - (a == 52)]):
            c.L.put((BRIARS + THORNS[1:])[(i + k) % 5], x + dx, y + dy, (34, 14))
    c.strew(TEAR, 9, 0.4, 1.2)


def giant(c):
    """The Fallen Giant: an oak as old as the hills. The storm that took it is long over, and what moved into it has not moved out."""
    c.earth(0.86)
    x, y = c.p(214, 0.50)
    for im, dx, dy, below in M.giant():                                             # (it lies slantwise: each strip of it stands on its own line of the ground)
        q = c.L.put(im, x + dx, y + dy + below, None, form=30)
        q['base'], q['feet'] = int(y + dy), c.L.footing('trunk', x + dx, y + dy, im.width + 2, 30)
    c.dens.append((int(x + 30), int(y + 26)))
    for i, (a, q) in enumerate(((340, 0.92), (150, 0.94), (44, 0.96))):
        c.put(LOGS[i], a, q, (int(LOGS[i].width * 0.9), 12), form=10)
    for i, (a, q) in enumerate(((200, 0.86), (130, 0.84), (64, 0.86))):
        c.put(trim(wood(f'White-red_mushroom{i % 2 + 2}')), a, q, (12, 6))
    c.roost(21, 318, 1.16)
    c.roost(24, 216, 1.2)
    c.strew(BLACK, 16, 0.2, 1.2)
    c.fire(70, 0.34, 108)


def kites(c):
    """Kite Hill: the kits of the warren flew their kites here. The crows said no, and the kites fly on without them."""
    c.earth(0.84)
    for i, (a, q) in enumerate(((214, 0.96), (246, 0.84), (292, 0.88), (330, 0.96), (184, 0.9))):
        x, y = (int(v) for v in c.p(a, q))
        c.L.move('kite-blue' if i % 2 else 'kite', x + 30, y + 4)
    c.roost(27, 268, 1.2)
    c.put(goods.rack(2), 20, 0.88, (44, 10))
    c.put(T.basket(6), 150, 0.9, (26, 12))
    c.fire(60, 0.12, 112)
    c.strew(BLACK, 18, 0.2, 1.3)
    c.doors()


def feast(c):
    """The Stolen Feast: Juniper's long table, with all that was on it. They drum on it, they sing, they have not washed a plate."""
    c.earth(0.94, 'road')
    x, y = c.p(270, 0.34)
    c.L.put(K.feast(), x, y, (142, 20), form=20, what='feast')['with'] = 'feast'
    for s in (-1, 1):
        c.L.put(T.bench(0), x + s * 42, y + 20, (32, 8), form=6)['with'] = 'feast'          # (they stand at the table: that is no bug)
    for i, a in enumerate((212, 328)):
        c.put(goods.drum(i), a, 0.82, (32, 14), form=12)
    c.put(K.honey_pot(), 240, 0.88, (18, 8))
    c.put(T.cask(3), 254, 0.92, (26, 9))
    c.put(goods.pot(), 300, 0.86, (26, 12))
    for i, (a, q) in enumerate(((180, 0.9), (2, 0.92))):
        c.L.move('banner-night', *c.p(a, q), block=(6, 4))
    c.fire(90, 0.36, 128)
    c.bed(130, 0.72)
    c.bed(46, 0.74)
    c.doors()


def king(c):
    """The Straw King: he was the last of the harvest, and wore the farmer's coat. Now all the others come and bow."""
    c.earth(0.94)
    x, y = c.p(270, 0.42)
    c.L.put(K.straw_king(), x, y, (26, 12), lit=K.EMBERS, form='round')
    c.L.lamp(x, y - 4, 124, '#ffb060', 96, 0.75)
    c.hearth = (int(x), int(y + 40))
    for i, a in enumerate((196, 168, 140, 112, 68, 40, 12, 344)):                   # his court, in a bow before him
        c.put(P.SCARE, a, 0.86 + 0.05 * (i % 2), (10, 6))
    c.den('straw', 222, 0.92, 1)
    c.den('straw', 318, 0.92, 3)
    c.stack(90, 1.02, 2)
    c.strew(BLACK, 16, 0.2, 1.3)


def berries(c):
    """The Berry Terraces: mossberries, one bush for everybody who comes by. The bumblebees were here first, and say so."""
    c.earth(0.56)
    for i, (a, q) in enumerate(((200, 0.98), (228, 0.98), (288, 1.0), (316, 0.98), (134, 0.98), (52, 0.98))):       # one by one, and wide gaps between them
        c.put(BERRY[i % 4], a, q, (34, 13))
    for i, (a, q) in enumerate(((258, 0.92), (4, 0.94))):
        c.den('hive', a, q, i + 2)
    for i, (a, q) in enumerate(((168, 0.92), (92, 0.92))):
        c.den('toadstools', a, q, i + 2)
    for a, q in ((214, 0.84), (330, 0.86)):
        c.put(T.basket(1), a, q, (26, 12))
    for i, (a, q) in enumerate(((240, 1.08), (346, 1.06), (116, 1.08))):
        D.flowers(c, a, q, 9, ((3, 0, 2), (0, 3, 1), (2, 0, 3))[i % 3], seed=i + 9)


def honey(c):
    """The Honey Meadow: Burr's hives, flowers as far as one sees, and somebody who spilled half of the harvest. It was the slimes."""
    c.earth(0.52)
    for i, (a, q) in enumerate(((222, 0.94), (318, 0.94))):
        c.put(M.skeps(i), a, q, (86, 16), form=18)
    for i, (a, q) in enumerate(((270, 0.90), (150, 0.92), (30, 0.92))):
        c.den('hive', a, q, i)
    D.pool(c, 92, 0.72, 58, 22, lilies=4, seed=2)
    c.dens.append(tuple(int(v) for v in c.p(92, 0.72)))
    for a, q, rx, ry in ((228, 0.60, 34, 14), (312, 0.62, 36, 15)):
        c.pour('honey', a, q, rx, ry)
    for a, q in ((196, 0.90), (350, 0.90)):
        c.put(K.honey_pot(a), a, q, (18, 8))
    for i in range(9):
        D.flowers(c, i * 41 + 14, 1.10 + 0.05 * (i % 2), 11, ((0, 3, 1), (3, 0, 5), (2, 0, 3))[i % 3], 38, 16, i)


def weir(c):
    """The Weir: Fennel's racks stand there, and his boat, and none of his fish. The frogs say they know nothing."""
    c.earth(0.6)
    for i, (a, q) in enumerate(((212, 0.90), (322, 0.92))):
        c.put(K.fish_rack(i), a, q, (66, 10), form='flat')
    c.put(goods.boat(), 352, 0.80, (84, 18), form=18)
    for i, (a, q, rx, ry) in enumerate(((268, 0.62, 62, 24), (150, 0.66, 54, 22), (60, 0.70, 58, 22))):
        D.pool(c, a, q, rx, ry, lilies=4, seed=i + 3)
        c.dens.append(tuple(int(v) for v in c.p(a, q)))
    c.den('nest', 184, 0.92, 3)
    c.put(T.basket(3), 196, 0.96, (26, 12))
    c.put(T.cask(5), 30, 0.96, (20, 8))
    for i, (a, q) in enumerate(((240, 1.06), (106, 1.06), (296, 1.08))):
        D.flowers(c, a, q, 8, ((0, 3, 1), (1, 3, 2), (3, 0, 5))[i % 3], seed=i + 12)


def shells(c):
    """The Carved Shells: here the tortoise-folk lay their elders. Each shell has a sign, and each sign is a name; at night one hears them called."""
    for i, (a, q) in enumerate(((196, 0.88), (226, 0.92), (256, 0.96), (286, 0.96), (316, 0.92), (346, 0.88))):
        c.put(K.stone_shell(i + 1, 70 - i % 3 * 7), a, q, (56, 20))
    for i in range(8):
        c.light(C.candle(i), i * 45 + 22, 0.56, 34, GLOOM, 8, 0.4)
    c.put(goods.altar(), 270, 0.34, (66, 18), lit=C.pale, form=16)
    c.L.lamp(*c.p(270, 0.28), 100, GLOOM, 26, 0.75)
    c.hearth = (c.x, int(c.y - 10))
    for i, (a, q) in enumerate(((150, 0.96), (30, 0.96))):
        c.put(F.menhir(90 + i, 28, 58, K.ROCK), a, q, (22, 12))


def kilns(c):
    """The Kilns: the charcoal burners left when the fire began to talk. It burns on, and nobody feeds it."""
    c.earth(1.0, 'road')
    for i, (a, q) in enumerate(((212, 0.82), (270, 0.78), (328, 0.82))):
        c.put(K.kiln(i), a, q, (56, 24), lit=K.EMBERS)
        x, y = c.p(a, q)
        c.L.lamp(x, y + 6, 104, '#ff9a50', 8, 0.7)
        c.dens.append((int(x), int(y + 14)))
    for i, (a, q) in enumerate(((240, 0.94), (300, 0.94))):
        c.put(goods.woodpile(i + 2), a, q, (51, 22), form=18)
    for a, q in ((190, 0.8), (184, 0.9), (352, 0.84), (4, 0.9), (140, 0.94)):
        c.put(goods.coal(), a, q, (18, 12))
    c.put(T.barrow(2), 30, 0.9)
    c.fire(90, 0.20, 120)
    c.bed(120, 0.72)
    c.doors()


def stags(c):
    """The Stag Wood: the beastkin never felled a tree here. The old idol still looks after them, and no longer likes what it sees."""
    c.earth(0.8)
    c.put(IDOL, 270, 0.36, (30, 13, 4))
    c.L.lamp(*c.p(270, 0.30), 96, GLOOM, 30, 0.6)
    c.hearth = (c.x, int(c.y - c.ry * 0.2))
    for i, (a, q) in enumerate(((204, 0.92), (336, 0.92), (150, 0.96), (28, 0.96))):
        c.put(F.stump(40 + i), a, q)
    for i, (a, q) in enumerate(((228, 0.86), (312, 0.86), (128, 0.9), (60, 0.9), (176, 0.88), (4, 0.88))):
        c.put(trim(wood(f'White-red_mushroom{i % 2 + 2}')), a, q, (12, 6))
    c.strew(TEAR, 12, 0.3, 1.3)
    for a, q in ((190, 0.56), (350, 0.56)):
        c.bed(a, q)


def moon(c):
    """The Moon Stones: older than the tribes. The wolves come here to howl, and since the Night came it is never the moon that answers."""
    c.earth(0.8)
    for i, (a, q) in enumerate(((270, 0.80), (218, 0.88), (322, 0.88))):            # one walks through under them
        x, y = (int(v) for v in c.p(a, q))
        c.L.put(K.trilithon(i), x, y, None, form='flat')
        for s in (-1, 1):
            c.L.footing('menhir', x + s * 33, y, 22, 12)
    for i, (a, q) in enumerate(((178, 0.92), (2, 0.92), (142, 0.98), (40, 0.98))):
        c.put(F.menhir(70 + i, 30, 66 - i * 5, K.ROCK), a, q, (24, 12))
    c.fire(0, 0, 128)
    c.strew(TEAR, 10, 0.3, 1.3)
    for a, q in ((206, 0.56), (330, 0.58), (100, 0.62)):
        c.bed(a, q)


def signal(c):
    """Signal Hill: the fire that should have warned the ridge. Nobody lit it; the watch that stands beside it now takes care of that."""
    c.earth(0.9, 'road')
    x, y = c.p(270, 0.34)
    c.L.put(K.pyre(), x, y, (84, 26), form='round')
    c.put(goods.rack(), 212, 0.86, (44, 10))
    c.put(goods.rack(2), 330, 0.86, (44, 10))
    c.den('tent', 188, 0.84, 1)
    c.den('tent', 352, 0.84, 2)
    for a in (236, 304):
        c.L.move('banner-night', *c.p(a, 0.9), block=(6, 4))
    c.fire(90, 0.3, 124)
    c.bed(128, 0.72)
    c.light(C.cage(), 40, 0.86)
    c.doors()


def cold(c):
    """The Cold Camp: a tribe wintered here, and went to sleep by the fire. In the morning the frost had their tents. They got away; their kettle did not."""
    c.earth(0.84)
    for i, (a, q) in enumerate(((216, 0.86), (322, 0.88))):
        h = Lo.tent(7 + i, 46, (('rust', 'slate'), ('slate', 'ochre'))[i])
        x, y = c.p(a, q)
        c.L.put(h['im'], x, y, (h['im'].width - 16, 40), what='house')
        c.dens.append((int(x), int(y + 14)))
    for a, q, rx, ry in ((262, 0.66, 46, 19), (286, 0.70, 38, 16), (110, 0.66, 44, 18), (20, 0.60, 38, 16)):       # what was spilled has frozen
        c.pour('ice', a, q, rx, ry)
    c.put(named('campfire', trim(vendor('fields-tileset', '2 Objects', '8 Camp', '6.png'))), 180, 0.16, (18, 8), form=4)
    c.put(goods.pot(), 200, 0.28, (26, 12))
    c.put(goods.woodpile(1), 270, 0.96, (51, 22), form=18)
    c.put(K.felt(3), 180, 0.90, (54, 8), form='flat')
    c.light(C.cage(), 348, 0.74)
    c.light(C.cage(1), 150, 0.82)
    c.strew(TEAR, 7, 0.3, 1.2)
    c.bed(70, 0.62)


def watch(c):
    """The Watch on the Ridge: from up here the Night looks down on the whole land. Boots, not paws."""
    c.earth(1.0, 'road')
    for a in (204, 336):
        c.put(goods.watchtower(a), a, 0.86, (56, 14), form=24)
    for i, a, q in ((1, 236, 0.84), (3, 304, 0.84), (2, 176, 0.84), (4, 4, 0.84)):
        c.den('tent', a, q, i)
    c.fire(90, 0.06, 140)
    c.put(goods.rack(), 270, 0.86, (44, 10))
    c.put(goods.rack(1), 148, 0.9, (44, 10))
    for i, a in enumerate((120, 66)):
        c.put(goods.drum(i), a, 0.86, (32, 14), form=12)
    c.light(C.cage(), 132, 0.72)
    c.light(C.cage(1), 48, 0.72)
    for a, q in ((254, 0.84), (286, 0.84)):
        c.L.move('banner-night', *c.p(a, q), block=(6, 4))
    c.bed(100, 0.66)
    c.bed(80, 0.68)
    c.doors()


SCENES = {'The Old Line': line, 'The Carrot Rows': rows, 'The Crooked Fold': fold, 'The Felt Yard': yard, 'The Root Cellars': cellars, 'The Peat Moor': moor, 'Bramble Hollow': hollow, 'The Fallen Giant': giant, 'Kite Hill': kites,
          'The Stolen Feast': feast, 'The Straw King': king, 'The Berry Terraces': berries, 'The Honey Meadow': honey, 'The Weir': weir, 'The Carved Shells': shells, 'The Kilns': kilns, 'The Stag Wood': stags, 'The Moon Stones': moon,
          'Signal Hill': signal, 'The Cold Camp': cold, 'The Watch on the Ridge': watch}
crates, barrel = lambda i=0: T.boxes((1, 0, 5, 2, 8, 7, 3)[int(i) % 7]), lambda i=0: T.cask((1, 4, 0, 2, 5)[int(i) % 5])
FARM = [goods.sacks, T.basket, crates, barrel]
STONES = [lambda i: F.stone(150 + i % 8, 26, 22)]
FRIENDLY = [lambda i: F.stump(40 + i % 6), lambda i: F.stone(150 + i % 8, 26, 22)]
HAVE = {'The Old Line': (['hole', 'mound'], FRIENDLY), 'The Carrot Rows': (['mound', 'hole'], [T.basket, crates]), 'The Crooked Fold': (['nest', 'toadstools'], FRIENDLY[1:]), 'The Berry Terraces': (['toadstools', 'hive'], [T.basket]),
        'The Honey Meadow': (['hive'], FRIENDLY[:1]), 'The Weir': (['dew', 'nest'], [T.basket, barrel]),
        'The Felt Yard': (['tent', 'burrow'], [T.basket, barrel, crates]), 'The Root Cellars': (['cellar'], [goods.sacks, barrel]), 'The Peat Moor': (['burrow'], WILD), 'Bramble Hollow': (['burrow', 'thorns'], WILD),
        'The Fallen Giant': (['burrow', 'roost'], WILD), 'Kite Hill': (['tent', 'roost'], WAR), 'The Stolen Feast': (['tent', 'burrow'], [T.basket, crates, barrel, goods.sacks]), 'The Straw King': (['straw', 'roost'], FARM),
        'The Carved Shells': (['tomb'], STONES), 'The Kilns': (['tent', 'burrow'], [lambda i: goods.coal(), crates, goods.sacks]), 'The Stag Wood': (['thorns', 'burrow'], WILD), 'The Moon Stones': (['burrow', 'tomb'], STONES),
        'Signal Hill': (['tent'], WAR), 'The Cold Camp': (['burrow', 'tent'], [crates, *STONES]), 'The Watch on the Ridge': (['tent', 'straw'], WAR)}


def lairs(L):
    """Where a boss waits."""
    c = Camp(L, ('', 780, 2710, 150))                                               # the Bramblebeast: the third farm, or what it has left of it
    c.way = L.road
    c.strew(CLOD, 20, 0.2, 1.3)
    c.strew(ROOTS, 9, 0.3, 1.2)
    c.strew(TEAR, 10, 0.3, 1.3)
    for a, q in ((206, 1.1), (330, 1.12)):
        x, y = c.p(a, q)
        for i, (dx, dy) in enumerate(((-20, 0), (18, 4))):
            L.put(BRIARS[(i + a) % 3], x + dx, y + dy, (34, 14))
    c.put(P.SCARE, 268, 1.0, (10, 6))
    c = Camp(L, ('', 1110, 540, 110))                                               # the Mirror Knight, before the pool
    for i in range(6):
        c.light(C.candle(i), i * 36, 0.7, 34, GLOOM, 8, 0.4)
    c = Camp(L, ('', 5850, 330, 120))                                               # Pip, by the well, with what other children left there
    for i in range(6):
        c.light(C.candle(i), i * 36 + 4, 0.7, 34, GLOOM, 8, 0.4)
