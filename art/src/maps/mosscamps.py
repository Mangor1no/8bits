"""The camps of the shadows in Mossback Hills (see camps.py, whose rules hold here too: open on every side, a few big things at the rim to run round, the middle free). Each of them sits in something that
the beastkin made or kept: their carrots, their sheepfold, their feast, their honey, the stones of their dead. What is warm there was stolen."""

from maps import campkit as C
from maps import flora as F
from maps import goods
from maps import mosskit as K
from maps import pieces as P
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


def strip(c):
    """The Stolen Strip: between the two lines lies land that is nobody's. Whoever pulled the posts out left some of them here, and gloomlings take toll from the hares."""
    c.earth(0.82)
    for i, (a, q) in enumerate(((214, 0.88), (332, 0.90), (126, 0.94))):
        c.put(K.heaped_posts(i), a, q, (62, 18), form=10)
    c.put(goods.barrow(), 300, 0.9)
    c.strew(CLOD, 14, 0.2, 1.2)
    c.strew([K.old_hole(i) for i in range(3)], 4, 0.3, 0.8)
    c.fire(150, 0.24, 116)
    c.bed(50, 0.6)
    c.doors()


def rows(c):
    """The Carrot Rows: what the bear farmer planted in spring. The hares and the boars take turns, and neither closes the gate."""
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
    c.put(P.SCARE, 270, 0.98, (10, 6))
    c.fire(80, 0.1, 104)


def fold(c):
    """The Crooked Fold: a sheepfold, with the wolves inside. The sheep left over the wall, and most of the wall went with them."""
    c.earth(0.84)
    for i, (a, q) in enumerate(((206, 0.92), (246, 0.98), (318, 0.96), (128, 0.98))):       # what still stands of it: four pieces, and between them one runs in and out
        im = K.dry_wall(i, 3 - i % 2)
        c.put(im, a, q, (im.width - 6, 11), form='flat')
    c.strew(WOOL, 30, 0.1, 1.2)
    c.strew(TEAR, 8, 0.3, 1.2)
    c.stack(40, 0.98, 2)
    for a, q in ((200, 0.5), (20, 0.5), (96, 0.56)):
        c.bed(a, q)
    c.fire(270, 0.1, 110)


def yard(c):
    """The Felt Yard: Nettle's tubs and frames. The gloomlings like the colours; they have been through all of them."""
    c.earth(0.9, 'road')
    for i, (a, q) in enumerate(((196, 0.80), (218, 0.90), (344, 0.86))):
        c.put(K.vat(i), a, q, (30, 12))
    for i, (a, q) in enumerate(((244, 0.94), (270, 0.90), (298, 0.94))):
        c.put(K.felt(i), a, q, (54, 8), form='flat')
    for a, q, rx, ry in ((200, 0.52, 40, 17), (164, 0.66, 30, 13)):                 # one tub has run out
        c.pour('dye', a, q, rx, ry)
    c.fire(40, 0.16, 108)
    c.light(C.cage(), 20, 0.84)
    c.put(goods.basket(2), 320, 0.86, (26, 12))
    c.bed(80, 0.7)
    c.doors()


def cellars(c):
    """The Root Cellars: the camp's winter store, under the grass. Somebody in there counts the turnips aloud, and gets to nine."""
    c.earth(0.8)
    for i, (a, q) in enumerate(((228, 0.86), (312, 0.88), (168, 0.84), (14, 0.82))):
        c.den('cellar', a, q, i)
    for i, (a, q) in enumerate(((256, 0.9), (284, 0.94), (146, 0.90), (36, 0.92))):
        c.put((goods.barrel(), goods.crates(), goods.sacks(1), K.carrot_crate(2))[i], a, q)
    c.strew([C.turnip(i) for i in range(3)], 11, 0.2, 0.9)
    for i in range(6):
        c.light(C.candle(i), i * 60 + 30, 0.42, 34, GLOOM, 8, 0.4)
    c.hearth = (c.x, c.y)


def moor(c):
    """The Peat Moor: bricks of it stand there to dry, and will not. Lanterns go about at night that nobody carries."""
    c.earth(0.72)
    for i, (a, q) in enumerate(((212, 0.90), (330, 0.92), (140, 0.94))):
        c.put(K.peat(i), a, q, (56, 15), form=16)
    for a, rx, ry in ((254, 44, 18), (284, 40, 16), (100, 46, 19), (70, 38, 16)):
        c.pour('flood', a, 0.74, rx, ry)
    c.pour('ooze', 10, 0.62, 36, 15)
    c.light(C.cage(), 186, 0.84)
    c.light(C.cage(1), 44, 0.88)
    for i, (a, q) in enumerate(((300, 1.14), (226, 1.16))):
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
    x, y = c.p(262, 0.44)
    c.L.put(K.giant(), x, y, (196, 26), form=30)
    c.dens.append((int(x - 92), int(y + 14)))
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
    c.put(goods.basket(1), 150, 0.9, (26, 12))
    c.fire(60, 0.12, 112)
    c.strew(BLACK, 18, 0.2, 1.3)
    c.doors()


def feast(c):
    """The Stolen Feast: Juniper's long table, with all that was on it. They drum on it, they sing, they have not washed a plate."""
    c.earth(0.94, 'road')
    x, y = c.p(270, 0.34)
    c.L.put(K.feast(), x, y, (142, 20), form=20, what='feast')
    for s in (-1, 1):
        c.L.put(goods.bench(), x + s * 42, y + 20, (32, 8), form=6)
    for i, a in enumerate((212, 328)):
        c.put(goods.drum(i), a, 0.82, (32, 14), form=12)
    c.put(K.honey_pot(), 240, 0.88, (18, 8))
    c.put(goods.barrel(), 254, 0.92, (12, 7))
    c.put(goods.barrel(), 262, 0.96, (12, 7))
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
    """The Berry Terraces: mossberries, as far as the foxes and the snakes have left any. They take the ripe ones, and your ankles."""
    c.earth(0.8)
    for i, (a, q) in enumerate(((200, 0.94), (228, 0.96), (258, 0.98), (288, 0.98), (316, 0.96), (346, 0.94), (134, 0.98), (52, 0.98))):       # one by one, and wide gaps between them
        c.put(BERRY[i % 4], a, q, (34, 13))
    for a, q in ((214, 0.80), (330, 0.80)):
        c.put(goods.basket(1), a, q, (26, 12))
    c.fire(30, 0.14, 104)
    c.bed(150, 0.6)


def honey(c):
    """The Honey Meadow: Burr's hives. The slimes found them, and since then they are golden, and slower, and no better tempered."""
    c.earth(0.78)
    for i, (a, q) in enumerate(((222, 0.92), (270, 0.90), (318, 0.92))):
        c.put(K.skeps(i), a, q, (84, 16), form=18)
    for a, q, rx, ry in ((226, 0.60, 46, 19), (262, 0.58, 42, 17), (316, 0.62, 48, 19), (120, 0.66, 40, 17), (30, 0.72, 34, 15)):
        c.pour('honey', a, q, rx, ry)
    for a, q in ((196, 0.86), (350, 0.88), (146, 0.92)):
        c.put(K.honey_pot(a), a, q, (18, 8))
    c.roost(30, 294, 1.2)
    c.strew(BLACK, 10, 0.3, 1.2)


def weir(c):
    """The Weir: Fennel's racks stand there, and his boat, and none of his fish."""
    c.earth(0.86, 'road')
    for i, (a, q) in enumerate(((212, 0.88), (236, 0.96), (316, 0.90))):
        c.put(K.fish_rack(i), a, q, (66, 10), form='flat')
    c.put(goods.boat(), 344, 0.66, (84, 18), form=18)
    for a, q, rx, ry in ((100, 0.62, 44, 18), (76, 0.66, 40, 16), (200, 0.5, 34, 14)):
        c.pour('ooze', a, q, rx, ry)
    c.put(goods.basket(2), 192, 0.90, (26, 12))
    c.put(goods.barrel(), 180, 0.92, (12, 7))
    c.fire(20, 0.16, 110)
    c.bed(140, 0.7)
    c.doors()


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
    c.put(goods.barrow(), 30, 0.9)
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
    c.L.put(K.pyre(), x, y, (84, 26), form=30)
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
        h = K.yurt(7 + i, 104, band=i, leaf=0)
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


SCENES = {'The Stolen Strip': strip, 'The Carrot Rows': rows, 'The Crooked Fold': fold, 'The Felt Yard': yard, 'The Root Cellars': cellars, 'The Peat Moor': moor, 'Bramble Hollow': hollow, 'The Fallen Giant': giant, 'Kite Hill': kites,
          'The Stolen Feast': feast, 'The Straw King': king, 'The Berry Terraces': berries, 'The Honey Meadow': honey, 'The Weir': weir, 'The Carved Shells': shells, 'The Kilns': kilns, 'The Stag Wood': stags, 'The Moon Stones': moon,
          'Signal Hill': signal, 'The Cold Camp': cold, 'The Watch on the Ridge': watch}
FARM = [goods.sacks, goods.basket, goods.crates(), goods.barrel()]
STONES = [lambda i: F.stone(150 + i % 8, 26, 22)]
HAVE = {'The Stolen Strip': (['burrow', 'tent'], [goods.crates(), goods.sacks, *STONES]), 'The Carrot Rows': (['burrow'], FARM), 'The Crooked Fold': (['burrow', 'thorns'], [goods.sacks, *WILD[2:]]), 'The Felt Yard': (['tent', 'burrow'], [goods.basket, goods.barrel(), goods.crates()]),
        'The Root Cellars': (['cellar'], [goods.sacks, goods.barrel()]), 'The Peat Moor': (['ooze', 'burrow'], WILD), 'Bramble Hollow': (['burrow', 'thorns'], WILD), 'The Fallen Giant': (['burrow', 'roost'], WILD), 'Kite Hill': (['tent', 'roost'], WAR),
        'The Stolen Feast': (['tent', 'burrow'], [goods.basket, goods.crates(), goods.barrel(), goods.sacks]), 'The Straw King': (['straw', 'roost'], FARM), 'The Berry Terraces': (['burrow', 'thorns'], [goods.basket, *WILD[1:]]), 'The Honey Meadow': (['ooze', 'roost'], [*WILD, goods.basket]),
        'The Weir': (['ooze', 'burrow'], [goods.crates(), goods.barrel(), goods.basket]), 'The Carved Shells': (['tomb'], STONES), 'The Kilns': (['tent', 'burrow'], [goods.coal(), goods.crates(), goods.sacks]), 'The Stag Wood': (['thorns', 'burrow'], WILD),
        'The Moon Stones': (['burrow', 'tomb'], STONES), 'Signal Hill': (['tent'], WAR), 'The Cold Camp': (['burrow', 'tent'], [goods.crates(), *STONES]), 'The Watch on the Ridge': (['tent', 'straw'], WAR)}


def lairs(L):
    """Where a boss waits."""
    c = Camp(L, ('', 3060, 2476, 150))                                              # the Bramblebeast: the third farm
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
    c = Camp(L, ('', 5790, 2456, 120))                                              # Pip, by the well, with what other children left there
    for i in range(6):
        c.light(C.candle(i), i * 36 + 4, 0.7, 34, GLOOM, 8, 0.4)
