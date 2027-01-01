"""The camps of the shadows round Wickhaven: every hunting ground is a place where somebody lives, and shows who. What is burnt violet is theirs; what is warm they
stole. Nothing shuts a camp in (the user: "don't enclose the mob camps, it's hard for player to juke around the mobs"): one runs in and out on every side. Trodden earth shows where it is. A few big
things stand at its rim, far apart, to run round: tents, huts of straw, trees, a stack of bales. All else that lies about there stops nobody (kit.HITBOX), and the middle, where one fights, is free."""
import math

import numpy as np
from scipy import ndimage

from maps import campkit as C
from maps import flora as F
from maps import houses as Q
from maps import goods
from maps import mosskit as K
from maps import pieces as P
from maps.kit import RED, named, trim, vendor

THORNS = [F.bush(i, C.THORN, b) for i, b in ((21, 1.0), (22, 0.86), (23, 0.74))]
BRIARS = [F.bush(i, C.BRIAR, b) for i, b in ((25, 1.0), (26, 0.88), (27, 0.76))]
GLOOM = '#a878ff'                                                                   # the light of their fires


class Camp:
    """A camp round (x, y): places in it are given as an angle in degrees (0 east, 90 south) and how far out, 1 being its rim."""
    def __init__(self, L, g):
        self.L, (self.name, self.x, self.y, self.r) = L, g[:4]
        self.rx, self.ry = self.r, self.r * 0.68
        self.rng = np.random.default_rng(self.x + self.y * 7)
        self.beds, self.hearth, self.dry = [], None, None
        self.dens = []                                                              # where its shadows come out: the spot before each mouth
        self.old = [p for p in L.props if abs(p['pos'][0] - self.x) < self.r * 1.4 + 120 and abs(p['base'] - self.y) < self.r + 160]
        self.first, self.last = len(L.props), None                                  # its own things among all that stands on the map
        self.about, self.taken = None, []

    def p(self, a, q):
        """Where that is; the nearest dry and level place, if it lies in water or on a cliff."""
        a = math.radians(a)
        x, y = self.x + math.cos(a) * self.rx * q, self.y + math.sin(a) * self.ry * q
        if self.dry is None:
            m = int(self.r * 1.7)
            self.x0, self.y0 = max(0, self.x - m), max(0, self.y - m)
            b = np.s_[self.y0:self.y + m, self.x0:self.x + m]
            bad = ndimage.binary_dilation(self.L.water[b] | self.L.face[b] | self.L.solid[b] | self.L.stairs[b], iterations=20)
            self.bad, self.dry = bad, ndimage.distance_transform_edt(bad, return_distances=False, return_indices=True)
        i, j = int(y) - self.y0, int(x) - self.x0
        if 0 <= i < self.bad.shape[0] and 0 <= j < self.bad.shape[1] and self.bad[i, j]:
            return float(self.dry[1][i, j] + self.x0), float(self.dry[0][i, j] + self.y0)
        return x, y

    def put(self, im, a, q, block=None, **k):
        x, y = self.p(a, q)
        t = trim(im)
        return self.L.put(im, x, y, (int(t.width * 0.84), 12) if block is None else block or None, **k)

    def roost(self, seed, a, q):
        self.put(C.roost(seed), a, q, (20, 10))['nest'] = True

    def stamp(self, im, a, q):
        x, y = self.p(a, q)
        self.L.stamp(im, int(x - im.width / 2), int(y - im.height / 2))

    def pour(self, of, a, q, rx, ry):
        self.L.pour(of, *self.p(a, q), rx, ry)

    def open(self, x, y, room=15):
        """Does a way go through here, or water?"""
        b = np.s_[max(0, int(y) - room):int(y) + room, max(0, int(x) - room):int(x) + room]
        return bool((self.L.water[b] | self.L.face[b] | self.L.solid[b] | self.L.soil[b] | self.way[b]).any())

    def stack(self, a, q, n=3):
        """Straw bales piled up two high, as big as a hut."""
        x, y = self.p(a, q)
        for i in range(2 * n - 1):                                                  # the lower row, and one on every joint
            up = i >= n
            self.L.put(goods.hay(i + int(a)), x + (i % n - (n - 1 - up) / 2) * 37, y + up, None, high=17 * up, sun=not up, form=14)
        self.L.footing('haystack', x, y, n * 37 - 2, 18)

    def cover(self, kinds):
        """A bush behind every burrow."""
        for i, (x, y) in enumerate(self.dens):
            self.L.put(kinds[i % len(kinds)], x + (12, -10)[i % 2], y - 28, (34, 14))

    def flank(self, make, apart=36):
        """One on each side of every way in. Only a wall has a foot."""
        for i, (x, y, a) in enumerate(self.gates()):
            up = abs(math.sin(math.radians(a))) > 0.55
            for s in (-1, 1):
                im = make(i * 2 + (s > 0))
                self.L.put(im, x + (s * apart if up else 0), y + (0 if up else s * apart), (im.width - 4, 8) if im.what == 'wall' else None)

    def gates(self):
        """[(x, y, angle)] in the middle of each way in."""
        got, run = [], []
        for a in range(0, 721, 3):
            x, y = self.p(a, 1.02)
            b = np.s_[max(0, int(y) - 4):int(y) + 4, max(0, int(x) - 4):int(x) + 4]
            if self.way[b].any() and not self.L.water[b].any():
                run.append(a)
            elif run:
                m = run[len(run) // 2]
                if run[0] > 0 and m < 360 or m >= 360 and run[0] < 360:
                    got.append((*self.p(m, 1.02), m % 360))
                run = []
        return got

    def doors(self):
        """At each way in a post, with a stolen lantern on it."""
        for i, (x, y, a) in enumerate(self.gates()):
            dx, dy = (28, 0) if abs(math.sin(math.radians(a))) > 0.55 else (0, -20)
            self.L.put(C.post(i * 2 + 1, True), x + dx, y + dy, (8, 5), lit=C.warm)
            self.L.lamp(x + dx + 7, y + dy, 46, '#ffc070', 30, 0.45)

    def fire(self, a=0, q=0, reach=122):
        """The Night's fire, with its light and a bare place round it."""
        x, y = self.p(a, q)
        self.L.spread(x, y, 40, 24)
        self.L.move('gloomfire', x, y + 11, block=(36, 16))
        self.L.lamp(x, y, reach, GLOOM, 14, 0.85)
        self.hearth = (int(x), int(y))

    def bed(self, a, q):
        x, y = self.p(a, q)
        self.L.stamp(C.bed(int(a)), int(x - 20), int(y - 14))
        self.beds.append((int(x), int(y)))

    def den(self, kind, a, q, i=0):
        """A place that shadows come out of, again and again."""
        self._den(kind, *self.p(a, q), i)

    def _den(self, kind, x, y, i):
        im, block, form = DEN[kind](i) if kind in DEN else (None, None, None)
        self.L.spread(x, y + 8, 38, 17, 'trod')
        if kind == 'ooze':
            self.L.pour('ooze', x, y, 34 + i % 3 * 5, 15 + i % 2 * 3)
        elif block:
            if kind == 'burrow':                                                    # what was dug out of it
                self.L.stamp(K.spill(i), x - 42, y - 4)
            self.L.put(im, x, y, block, form=form, lit=C.pale if kind == 'tomb' else None)['nest'] = kind == 'roost'
        if kind == 'tomb':
            self.L.lamp(x - 6, y - 8, 60, GLOOM, 6, 0.6)
        self.dens.append((int(x), int(y + (12 if block else 2))))
        self.L.shown.append((x, y + 2, 44, 34 if block else 12))                    # nothing may stand before it

    def clear_of(self, x, y, room):
        """Is there nothing within `room` px that stops one, nothing loose either right there, no way, no water, and nothing that stands before it?"""
        for p in self.old + self.L.props[self.first:]:
            (px, py), im = p['pos'], p['im']
            if p['base'] > y and px - 22 < x < px + im.width + 22 and py < y + 10:
                return False
        free = lambda feet, room: all(max(a - x, x - a - w, 0) ** 2 + max(b - y, y - b - h, 0) ** 2 * 2 > room ** 2 for a, b, w, h in feet if abs(a - x) < 200 and abs(b - y) < 140)
        return not self.open(x, y, 21) and free(self.L.blocks, room) and free(self.L.thin, 30)

    def hidden(self, x, y, wide=18, high=24, foot=None):
        """How much of a figure whose feet are at (x, y) is hidden by what stands before it: 0 to 1. `foot`: it is drawn as if it stood there."""
        if self.about is None:                                                      # everything that stands in and round the camp by now, trees too
            m = self.r * 1.5 + 90
            self.about = self.L.standing(self.x, self.y, m, m)
            self.about += [(a, b, e - 6, np.ones((e - b, c - a), bool)) for a, b, c, e in self.L.hung if abs(a - self.x) < m and abs(e - self.y) < m]
        return self.L.hidden(self.about, x, y, wide, high, foot)

    def spot(self, p, at):
        """The nearest place to p where one can stand (`at` says that) and be seen: they used to sleep behind sacks and trees."""
        for far in range(0, 130, 8):
            for k in range(1 if not far else 8 + far // 8):
                a = k * math.tau / (8 + far // 8) + far
                q = at((p[0] + math.cos(a) * far, p[1] + math.sin(a) * far * 0.7))
                if self.hidden(*q) < 0.04 and all(math.hypot(q[0] - u, q[1] - v) > 15 for u, v in self.taken):
                    self.taken.append(q)
                    return q
        return at(p)

    def perches(self, at):
        """Where a crow can sit: in a nest, on a branch, a sack, a bale. [(x, y, so far beside, so high over it, is it a nest?)]: x, y is a place on the ground before the thing."""
        got = []
        for p in self.L.props[self.first:self.last]:
            a = np.array(p['im'])[..., 3] > 0
            h, w = a.shape
            if h < 16 or w < 14 or p.get('tree'):
                continue
            top = np.where(a.any(0), a.argmax(0), h)
            where = [(u, top[u] + (4 if (top[u - 4:u + 5] - top[u]).max() < 3 else 1), False) for u in range(5, w - 5)
                     if top[u] == top[max(0, u - 8):u + 9].min() and (top[u - 1:u + 2] - top[u]).max() < 7]
            if p.get('nest'):
                where = [(w // 2 + 8, h - 43, True)] + where
            for u, v, nest in where:
                x, y = p['pos'][0] + int(u), p['pos'][1] + int(v)
                gx, gy = at((x, p['base'] + 8))
                if gy > p['base'] and abs(gx - x) < 26 and gy - y < 116 and self.hidden(x, y, 14, 12, gy) < 0.04 and all(abs(x - b[0] - b[2]) > 15 or abs(y - b[1] + b[3]) > 13 for b in got):
                    got.append((gx, gy, x - gx, gy - y, nest))
        return got

    def more(self, kinds):
        """The rest of its dens, where there is room along the rim, as far from each other and from the ways in as can be."""
        ways = [(x, y) for x, y, _ in self.gates()]
        for i in range(max(4, self.r // 46) - len(self.dens)):
            best, half = (0, 0, 0), WIDE.get(kinds[i % len(kinds)], 20) / 2
            for q, half in [(q, w) for w in (half, 0) for q in (0.88, 0.80, 0.94, 0.72, 0.64)]:         # (further in, or closer to something else, only where the rim is full)
                if q in (0.72, 0.88) and best[0] >= 70:
                    break
                for a in range(0, 360, 8):
                    x, y = self.p(a, q)
                    if math.hypot((x - self.x) / self.rx, (y - self.y) / self.ry) < 0.6 or not self.clear_of(x, y - 6, 34 + half):
                        continue
                    if kinds[i % len(kinds)] == 'roost' and any(abs(p['pos'][0] + p['im'].width / 2 - x) < 48 + p['im'].width / 2 and y - 84 < p['base'] < y for p in self.L.props[self.first:]):
                        continue                                                    # (its crown would hide what is behind it)
                    k = min([math.hypot(x - u, (y - v) * 1.4) for u, v in self.dens] + [1.5 * math.hypot(x - u, (y - v) * 1.4) for u, v in ways] + [400])
                    best = max(best, (k, x, y))
            if best[0] < 70:
                break
            self._den(kinds[i % len(kinds)], best[1], best[2], i + self.x // 7)

    def clutter(self, makes, n):
        """What else they have standing about: two or three things close together at the rim, never where one fights."""
        rng, done = np.random.default_rng(self.x * 3 + self.y), []
        for _ in range(400):
            if len(done) >= n:
                return
            x, y = self.p(rng.uniform(0, 360), rng.uniform(0.86, 1.0))
            if math.hypot((x - self.x) / self.rx, (y - self.y) / self.ry) < 0.72 or not self.clear_of(x, y, 34) or any(math.hypot(x - u, y - v) < 84 for u, v in done + self.dens):
                continue
            done.append((x, y))
            for k in range(1 + int(rng.integers(0, 3))):
                im = makes[int(rng.integers(len(makes)))]
                im = trim(im(int(rng.integers(20))) if callable(im) else im)
                u, v = x + (0, 25, -21)[k] + rng.integers(-3, 4), y + (0, 9, 11)[k]
                if not self.L.hides(im, u, v):
                    self.L.put(im, u, v, (int(im.width * 0.84), 12))

    def light(self, im, a, q, reach=52, colour='#ffd890', up=30, strong=0.55, block=(7, 5)):
        """Something that gives light at night."""
        self.put(im, a, q, block, lit=C.warm if colour != GLOOM else C.pale)
        x, y = self.p(a, q)
        self.L.lamp(x + (6 if up else 0), y - 2, reach, colour, up, strong)

    def strew(self, ims, n, q0=0.35, q1=1.3, flat=True):
        """Small things all over it."""
        for i in range(n):
            a, q = i * 137.5 + self.x, q0 + (q1 - q0) * math.sqrt((i + 0.5) / n)
            self.stamp(ims[i % len(ims)], a, q) if flat else self.put(ims[i % len(ims)], a, q)

    def earth(self, q=0.6, of='trod'):
        self.L.spread(self.x, self.y, self.rx * q, self.ry * q, of)


wood = lambda n: named('mushroom' if n[-1] == '3' else 'tree', P.muted(vendor('forest-objects', 'PNG', 'Assets_no_shadow', n + '.png')))         # (two of the three have a trunk and boughs)
crates, barrel, barrow, coal, scare, GRAVES = goods.crates, goods.barrel, goods.barrow, goods.coal, P.SCARE, goods.GRAVES
LOGS = [goods.log(i) for i in range(3)]


DEN = {'burrow': lambda i: (K.burrow(i), (70, 18), 16), 'tent': lambda i: (goods.tent(1 + i % 4), (56, 15), 15), 'roost': lambda i: (C.roost(3 + i % 5 * 3), (20, 10), 'round'),
       'tomb': lambda i: (goods.tomb(i), (50, 32), 'flat'), 'thorns': lambda i: (C.thorns(i % 4), (92, 16), 18), 'straw': lambda i: (goods.straw(i), (94, 20), 20)}     # (and ooze, that slimes well up from)
WIDE = {'thorns': 92, 'straw': 94, 'ooze': 70, 'tent': 56, 'burrow': 72, 'tomb': 50}        # px
# what other dens a camp has, and what stands about in it
FARM = [goods.sacks, goods.basket, crates, barrel]
WILD = [lambda i: LOGS[i % 3], lambda i: F.stump(40 + i % 6), lambda i: F.stone(150 + i % 8, 26, 22)]
WAR = [goods.rack, crates, barrel, lambda i: C.stake(i), goods.sacks]
OLD = [lambda i: GRAVES[i % 5], lambda i: F.stone(150 + i % 8, 26, 22)]
HAVE = {'The Goose Meadow': (['straw', 'ooze', 'burrow'], FARM), 'The Orchard': (['roost', 'straw', 'roost', 'burrow'], [goods.basket, crates, goods.sacks]), 'The Washing Stones': (['ooze', 'burrow'], [goods.tub, goods.basket, *WILD[2:]]),
        'The Bean Field': (['straw', 'roost'], FARM), "The Miller's Field": (['roost', 'ooze', 'straw'], FARM), 'The Turnip Field': (['straw', 'tent', 'burrow'], [*FARM, barrow]), 'The Heron Pond': (['ooze', 'burrow'], WILD),
        'The South Wood': (['burrow', 'roost'], WILD), 'The Burnt Farm': (['tent', 'straw'], WAR), 'The Boar Slope': (['burrow', 'thorns'], WILD), 'The Mere Shore': (['burrow', 'ooze'], [crates, barrel, *WILD]),
        'The Old Sawmill': (['tent', 'burrow'], [*WILD[:2], crates]), 'The Birch Glade': (['burrow', 'thorns', 'tent'], WILD), 'The Old Quarry': (['burrow', 'tent'], [coal, crates, *WILD[2:], barrow]),
        'The Fallen Chapel': (['tomb'], OLD), 'The Hollow Way': (['tent', 'burrow'], WAR), 'The Mushroom Ring': (['burrow', 'roost', 'thorns'], WILD), 'The Drowned Graves': (['tomb'], OLD),
        'The High Stones': (['tomb', 'tent'], [goods.rack, *WILD[2:]]), 'The Lantern Grove': (['thorns', 'burrow'], WILD), 'The Last Clearing': (['tent', 'thorns'], WAR)}


# ---- one by one

def goose(c):
    """The Goose Meadow: gloomlings have moved into the goose house and live on eggs."""
    c.earth(0.8)
    h = Q.hut(11, Q.STRAW, 66, 'planks')
    c.put(h['im'], 200, 0.86, (68, h['deep'] + 4), what='house').update(roof=True, box=(50, 0))
    c.dens.append((int(c.p(200, 0.86)[0]), int(c.p(200, 0.86)[1]) + 12))
    hx, hy = c.p(200, 0.86)
    for dx, dy in ((54, 4), (80, 10), (-54, 6)):                                    # the eggs, beside its door
        c.L.put(goods.basket(0), hx + dx, hy + dy, (24, 10))
    c.strew([C.feather(i) for i in range(2)], 26, 0.2, 1.5)
    c.stack(322, 0.98)
    c.stack(138, 1.0)
    c.fire(20, 0.25, 104)
    c.bed(100, 0.66)
    c.bed(70, 0.7)
    c.pour('ooze', 250, 0.80, 38, 17)
    c.doors()


def orchard(c):
    """The Orchard: crows in the trees, and the apples that they carried together."""
    for a, dx, dy in ((212, 0, 0), (212, 27, 5), (212, -26, 7), (334, 0, 0), (334, -27, 6)):
        x, y = c.p(a, 0.84)
        c.L.put(goods.basket(1), x + dx, y + dy, (24, 10))
    c.roost(3, 268, 1.28)
    c.roost(6, 176, 1.5)
    c.fire(60, 0.12, 100)
    c.strew([C.feather(i, ('#4a3a7a', '#2e2450', '#1c1634')) for i in range(2)], 20, 0.2, 1.4)


def washing(c):
    """The Washing Stones: here, at the mill brook, the town did its washing. It still hangs on its lines; since the Night came nobody has dared to fetch it."""
    c.earth(0.86)
    for i, (dx, dy, w, h) in enumerate(((-168, -52, 46, 20), (-184, -16, 52, 22), (-172, 24, 44, 19))):         # flat stones where the water is, a tub on each
        c.L.put(F.stone(180 + i, w, h), c.x + dx, c.y + dy, (int(w * 0.88), 12), form=6)
    for i, (dx, dy) in enumerate(((-134, -70), (-142, 4), (-120, 46))):
        c.L.put(goods.tub(i), c.x + dx, c.y + dy, (31, 14))
    for kind, a, q in (('washing', 250, 0.88), ('washing-2', 292, 0.90), ('washing-2', 338, 0.94), ('washing', 62, 1.14)):
        x, y = (int(v) for v in c.p(a, q))
        c.L.move(kind, x, y)
        c.L.hung.append((x - 50, y - 46, x + 50, y + 6))
        c.L.footing('washing', x, y, 92, 6)
    for dx, dy in ((-134, -70), (-142, 4), (-120, 46)):                            # from each tub the suds run back to the brook,
        for i in range(4):
            c.L.pour('suds', c.x + dx + 4 - i * 21, c.y + dy + 8 + i * 4, 21 - i * 2, 9 - i * 0.6)
    c.L.pour('ooze', c.x + 24, c.y + 74, 46, 19)                                    # and what crept out of it lies here
    c.L.pour('ooze', c.x + 74, c.y + 62, 30, 13)
    c.put(goods.basket(1), 268, 0.86, (24, 10))
    c.put(goods.basket(2), 316, 0.90, (24, 10))
    c.put(barrel(), 148, 0.94, (15, 8))
    c.light(C.cage(), 200, 0.96)
    c.doors()


def beans(c):
    """The Bean Field: scarecrows stand in a circle, as if they were talking."""
    c.earth(0.9)
    for i in range(9):
        if i % 4:                                                                  # (on both sides there is a gap: there the straw stands that they come out of)
            c.put(scare, i * 40 + 8, 0.80 + 0.06 * (i % 2), (10, 6))
    c.den('straw', 172, 0.88, 1)
    c.den('straw', 4, 0.88, 2)
    c.fire(0, 0, 122)
    c.roost(9, 236, 1.24)
    c.put(goods.sacks(), 300, 1.04)
    c.put(goods.basket(1), 311, 1.03, (24, 10))
    c.strew([C.feather(i, ('#4a3a7a', '#2e2450', '#1c1634')) for i in range(2)], 18, 0.2, 1.4)
    c.doors()


def turnips(c):
    """The Turnip Field: a wagon came through here at dusk. It got no further."""
    c.earth(0.86)
    c.put(goods.wagon(), 166, 0.46, (78, 24, -16), form=24)
    x, y = c.p(166, 0.46)
    there = []                                                                      # its load lies where it rolled: thick behind the wagon, then fewer and fewer
    while len(there) < 19:
        t = c.rng.random() ** 1.7
        q = x + 50 + t * 130, y + 2 + t * 26 + c.rng.uniform(-1, 1) * (9 + 26 * t)
        if all(math.hypot(q[0] - u, (q[1] - v) * 1.5) > 12 for u, v in there):
            there.append(q)
            im = C.turnip(len(there))
            c.L.stamp(im, q[0] - im.width / 2, q[1] - im.height / 2)
    c.flank(lambda i: C.stake(i, 1 if i % 2 else -1), 44)
    c.fire(20, 0.3, 112)
    c.put(scare, 318, 0.86, (10, 6))
    c.put(scare, 160, 0.92, (10, 6))
    c.bed(100, 0.62)
    c.doors()


def pond(c):
    """The Heron Pond: hares under the roots, slimes along the shore."""
    c.earth(0.72)
    for i, (a, q) in enumerate(((205, 0.86), (238, 0.72), (268, 0.9), (300, 0.7), (328, 0.92))):
        c.den('burrow', a, q, i)
    for a, rx, ry in ((122, 40, 17), (98, 48, 20), (72, 44, 18), (52, 34, 14)):    # one long pool of it along the near side
        c.pour('ooze', a, 0.80, rx, ry)
    c.cover(BRIARS)
    c.light(C.cage(), 10, 0.62)


def hay(c):
    """The Miller's Field: straw, piled as high as huts."""
    c.earth(0.9)
    for a, q, n in ((226, 0.94, 3), (330, 1.0, 3), (104, 1.04, 4)):
        c.stack(a, q, n)
    c.put(goods.sacks(1), 200, 0.86)
    c.put(goods.sacks(), 214, 0.88)
    c.roost(12, 300, 1.3)
    c.fire(10, 0.1, 110)
    c.pour('ooze', 40, 0.78, 38, 16)
    c.bed(70, 0.72)
    c.doors()


def sawmill(c):
    """The Old Sawmill: what was sawn there still lies in stacks. The snuffers keep their hoard between them."""
    c.earth(0.9, 'road')
    c.put(goods.sawbench(), 262, 0.46, (94, 28), form=28)
    for a, q, n in ((214, 0.88, 3), (328, 0.88, 2), (128, 0.92, 2)):                # three stacks, far apart
        x, y = c.p(a, q)
        for i in range(n):
            c.L.put(goods.woodpile(i + a), x + (i - (n - 1) / 2) * 57, y + i % 2 * 3, (57, 21), form=20)
    for i, (a, q) in enumerate(((30, 0.86), (46, 0.88), (166, 0.87))):
        c.put(LOGS[i % 3], a, q, (int(LOGS[i % 3].width * 0.9), 12), form=10)
    c.light(C.cage(), 296, 0.88)
    c.fire(80, 0.28)
    c.pour('mud', 172, 0.66, 46, 20)                                               # where the boars lie
    c.pour('mud', 160, 0.74, 34, 15)
    c.bed(10, 0.52)
    c.doors()


def hunters(c):
    """The South Wood: hunters camped here. What they hunted came to them."""
    c.earth(0.8, 'road')
    for i, a, q in ((1, 212, 0.74), (4, 318, 0.78), (3, 150, 0.84)):
        c.put(goods.tent(i, False), a, q, (56, 15), form=15)
    c.strew([C.claws(i) for i in range(2)], 9, 0.25, 1.2)
    c.put(goods.ashes(), 60, 0.1, (34, 16), form='flat')
    c.put(goods.rack(), 278, 0.84, (52, 12), form=12)
    for i, (a, q) in enumerate(((22, 0.88), (100, 0.86), (346, 0.92))):
        c.put(LOGS[i], a, q, (int(LOGS[i].width * 0.9), 12), form=10)
    c.roost(15, 286, 1.18)
    c.light(C.post(2), 190, 0.98)
    c.light(C.post(5), 0, 1.02)


def burnt(c):
    """The Burnt Farm: one of the lanterns fell over. The snuffers came for the fire and stayed for the rest."""
    c.earth(1.0, 'road')
    c.put(goods.charred(), 246, 0.62, (122, 56), lit=C.warm, form='flat')
    c.dens.append((int(c.p(246, 0.62)[0]), int(c.p(246, 0.62)[1]) + 14))
    c.L.lamp(*c.p(246, 0.5), 84, '#ff9a50', 8, 0.5)
    B = ['#2a1a2a', '#3a2a36', '#4a3a44', '#6a5860']
    for i, (a, q) in enumerate(((190, 1.0), (300, 1.04), (20, 1.0), (130, 0.96))):
        im = C.roost(20 + i) if i == 0 else named('tree', C.ramped(C.roost(20 + i), B))       # (burnt but for one)
        c.put(im, a, q, (20, 10))
    c.light(C.cage(), 60, 0.72)
    c.light(C.cage(), 122, 0.6)
    c.put(scare, 160, 0.72, (10, 6))
    c.put(scare, 95, 0.86, (10, 6))
    c.put(barrow(3), 200, 0.86)
    c.flank(lambda i: C.stake(i, 1 if i % 2 else -1), 44)
    c.doors()


def wallow(c):
    """The Boar Slope: a wallow of mud, and burrows under the brambles."""
    c.earth(0.95)
    for a, q, rx, ry in ((0, 0.02, 78, 36), (200, 0.34, 50, 24), (24, 0.40, 46, 21)):
        c.pour('mud', a, q, rx, ry)
    for i, (a, q) in enumerate(((282, 0.84), (205, 0.86), (335, 0.84))):
        c.den('burrow', a, q, i + 5)
    c.cover(BRIARS)
    c.strew([C.claws(i) for i in range(2)], 7, 0.5, 1.3)


def wreck(c):
    """The Mere Shore: a boat that never came home, and the slimes that live in it."""
    c.earth(0.9, 'road')
    c.put(goods.boat(), 225, 0.58, (96, 22), form=22)
    for a, q, rx, ry in ((132, 0.60, 48, 20), (104, 0.66, 42, 17)):                 # it seeps out of her
        c.pour('ooze', a, q, rx, ry)
    x, y = c.p(178, 0.9)                                                            # her cargo, in one place
    for im, dx, dy, w in ((crates(1), 0, 0, 36), (barrel(), 32, 4, 16), (barrel(1), -32, 6, 16)):
        c.L.put(im, x + dx, y + dy, (w, 9), form='round' if w == 16 else 9)
    for i, (a, q) in enumerate(((350, 0.9), (60, 0.92))):                          # driftwood
        c.put(LOGS[i], a, q, (int(LOGS[i].width * 0.9), 12), form=10)
    c.fire(20, 0.2, 110)
    c.strew([C.claws(i) for i in range(2)], 5, 0.3, 1.1)
    c.doors()


def glade(c):
    """The Birch Glade: wolves sit round the old deer of wood that people prayed to; totems of the Night stand about it."""
    c.earth(0.8)
    c.flank(goods.totem)
    c.fire(90, 0.36)
    for a, q in ((150, 0.5), (24, 0.56), (200, 0.62)):
        c.bed(a, q)
    c.strew([C.claws(i) for i in range(2)], 8, 0.4, 1.3)


def quarry(c):
    """The Old Quarry: they dig where the miners stopped. What for, nobody has come back to tell."""
    L = c.L
    L.put(goods.mine(), 700, 452, (100, 26), lit=C.warm, form=40)
    c.dens.append((700, 468))
    L.lamp(700, 456, 84, '#ffc070', 34, 0.7)
    for i in range(5):
        r = C.rails(30)
        L.stamp(r, 700 - 15 + int(5 * math.sin(i * 0.7)) + i * 3, 452 + i * 30)
    L.put(goods.tram(), 712, 574, (30, 12), form=14)
    L.put(coal(), 746, 564, (22, 10), form=10)
    L.put(coal(1), 756, 580, (22, 10), form=10)
    for i, a, q in ((1, 128, 0.78), (3, 150, 0.86)):
        c.put(goods.tent(i, False), a, q, (56, 15), form=15)
    c.den('tent', 340, 0.80, 2)
    c.den('tent', 318, 0.84, 1)
    c.fire(20, 0.2, 130)
    c.light(C.cage(), 300, 0.5)
    c.light(C.cage(), 180, 0.34)
    c.put(goods.pot(), 40, 0.82, (26, 10))
    c.put(goods.woodpile(2), 98, 0.86, (57, 21), form=20)
    c.bed(74, 0.66)
    c.bed(58, 0.70)
    c.den('burrow', 12, 0.84, 3)
    c.den('burrow', 190, 0.82, 6)


def chapel(c):
    """The Fallen Chapel: the long night's shades hold their service here."""
    c.put(goods.altar(), 270, 0.36, (72, 18), lit=C.pale, form=18)
    c.L.lamp(*c.p(270, 0.3), 104, GLOOM, 26, 0.8)
    for i in range(12):
        s = -1 if i % 2 else 1
        c.L.put(C.candle(i), c.x + s * (44 + (i // 2) * 3), c.y + 4 + (i // 2) * 14, None, lit=C.pale)
        if i % 4 < 2:
            c.L.lamp(c.x + s * (44 + (i // 2) * 3), c.y + 4 + (i // 2) * 14, 36, GLOOM, 8, 0.4)
    c.L.move('banner-night', *c.p(237, 0.62), block=(6, 4))
    c.L.move('banner-night', *c.p(296, 0.62), block=(6, 4))
    c.hearth = (c.x, int(c.y - c.ry * 0.36))


def toll(c):
    """The Hollow Way: whoever wants to go through the wood has to pass here, and pay in light."""
    c.earth(0.95, 'road')
    c.flank(lambda i: C.barricade() if i % 2 else C.spikes('D_2'), 54)
    for i, a, q in ((2, 238, 0.80), (1, 300, 0.82), (4, 116, 0.70)):
        c.den('tent', a, q, i)
    c.fire(0, 0.06, 130)
    c.light(C.cage(), 336, 0.74)
    c.light(C.cage(), 40, 0.78)
    c.put(goods.pot(), 26, 0.84, (26, 10))
    c.bed(95, 0.64)
    c.L.move('banner-night', *c.p(270, 0.88), block=(6, 4))
    c.doors()


def fairies(c):
    """The Mushroom Ring: whoever steps into it hears music. The hares have been dancing for three nights."""
    c.earth(0.9)
    ring = [trim(wood(n)) for n in ('White-red_mushroom1', 'White-red_mushroom2', 'White-red_mushroom3')]
    small = sorted(ring, key=lambda im: im.height)
    for i in range(16):
        front = 20 < i * 22.5 < 160
        if front and i % 2 or i == 12:                                              # (at the back stands the thorns' den)
            continue
        im = small[0] if front else ring[(i * 5) % 3]
        c.put(im, i * 22.5, 1.0 + 0.05 * (i % 2), (18, 11) if im.what == 'tree' else (10, 5))
    big = small[2]
    big = C.ramped(big, ['#3a1f6e', '#6a3cc0', '#9a64ee', '#cf9cff', '#f6e2ff'], RED)
    big = named('tree', big.resize((big.width * 2, big.height * 2), 0))               # (as high as one)
    c.put(big, 270, 0.12, (24, 12, -6), lit=C.bloom)
    c.L.lamp(c.x, c.y - 10, 128, GLOOM, int(big.height * 0.7), 0.85)
    c.hearth = (c.x, c.y)
    for i, (a, q) in enumerate(((210, 0.84), (330, 0.84), (120, 0.84))):
        c.den('burrow', a, q, i + 9)
    for i in range(6):
        c.light(C.candle(i), i * 60 + 12, 0.5, 34, GLOOM, 8, 0.4)


def graves(c):
    """The Drowned Graves: the mere took the graveyard. At night there is drumming."""
    L = c.L
    for dx, dy, rx, ry in ((-164, 26, 66, 30), (-92, 78, 74, 32), (0, 98, 80, 32), (96, 80, 74, 31), (166, 34, 60, 28)):       # the water stands in a bow before it all
        L.pour('flood', c.x + dx, c.y + dy, rx, ry)
    for s in (-1, 1):                                                               # the graves lie in rows on both sides, and between them one looks up to the altar
        for j, (dy, n) in enumerate(((-96, 4), (-38, 5), (20, 4))):
            for i in range(n):
                L.put(GRAVES[(i * 2 + j + (s > 0)) % 5], c.x + s * (138 + i * 25 + j % 2 * 9), c.y + dy + (i * 7 + j) % 5, (17, 9), form=5)
    for i, a in enumerate((238, 253, 287, 302)):
        c.put(goods.drum(i), a, 0.66, (36, 16))
    c.put(goods.altar(), 270, 0.56, (72, 18), lit=C.pale, form=18)
    L.lamp(*c.p(270, 0.5), 90, GLOOM, 26, 0.7)
    c.fire(90, 0.06)
    for i in range(8):
        c.light(C.candle(i), i * 45 + 20, 0.78, 34, GLOOM, 8, 0.4)
    L.move('banner-night', *c.p(180, 0.8), block=(6, 4))
    L.move('banner-night', *c.p(0, 0.84), block=(6, 4))


def stones(c):
    """The High Stones: people set them up to count the days. The hollow knights count nights."""
    c.earth(0.9)
    c.fire(0, 0, 130)
    c.put(goods.rack(), 214, 0.82, (52, 12), form=12)
    c.put(goods.rack(1), 326, 0.82, (52, 12), form=12)
    for a in (180, 0):
        c.L.move('banner-night', *c.p(a, 0.55), block=(6, 4))
    c.den('tent', 250, 1.18, 3)
    c.den('tent', 292, 1.22, 2)
    c.bed(60, 0.66)


def lanterns(c):
    """The Lantern Grove: the trees here gave light of their own. Now it hangs in cages."""
    for i, (a, q) in enumerate(((200, 0.72), (232, 0.60), (264, 0.74), (296, 0.60), (328, 0.72), (150, 0.8), (30, 0.8))):
        c.light(C.cage(i), a, q)
    c.fire(90, 0.3)
    c.flank(goods.totem)


def fort(c):
    """The Last Clearing: the Night's own camp between two towers, with guards who don't sleep."""
    c.earth(1.0, 'road')
    for a in (208, 332):
        c.put(goods.watchtower(a), a, 0.84, (78, 20), form=32)
    for i, a, q in ((1, 244, 0.78), (3, 296, 0.78), (2, 180, 0.80), (4, 0, 0.80)):
        c.den('tent', a, q, i)
    c.fire(80, 0.10, 140)
    c.put(goods.rack(), 270, 0.84, (52, 12), form=12)
    c.put(goods.rack(2), 150, 0.86, (52, 12), form=12)
    c.light(C.cage(), 52, 0.74)
    c.light(C.cage(), 128, 0.74)
    c.put(goods.pot(), 50, 0.86, (26, 10))
    c.bed(110, 0.64)
    for a, q in ((236, 0.9), (303, 0.82)):                                           # (beside the crystal tree, not behind it)
        c.L.move('banner-night', *c.p(a, q), block=(6, 4))
    c.flank(lambda i: C.spikes('D_2'), 54)
    c.doors()


SCENES = {'The Goose Meadow': goose, 'The Orchard': orchard, 'The Washing Stones': washing, 'The Bean Field': beans, 'The Turnip Field': turnips, 'The Heron Pond': pond, 'The Miller\'s Field': hay,
          'The Old Sawmill': sawmill, 'The South Wood': hunters, 'The Burnt Farm': burnt, 'The Boar Slope': wallow, 'The Mere Shore': wreck, 'The Birch Glade': glade, 'The Old Quarry': quarry,
          'The Fallen Chapel': chapel, 'The Hollow Way': toll, 'The Mushroom Ring': fairies, 'The Drowned Graves': graves, 'The High Stones': stones, 'The Lantern Grove': lanterns, 'The Last Clearing': fort}


def lairs(L):
    """Where a boss waits, one should see it from afar."""
    for x, y, r in ((4824, 1780, 116), (5444, 790, 150), (1400, 244, 130)):
        c = Camp(L, ('', x, y, r))
        c.way = L.road
        if x == 4824:                                                               # the Gloomhound: bones there are none, but nothing grows where he lies
            c.strew([C.claws(i) for i in range(2)], 12, 0.3, 1.2)
            c.flank(goods.totem)
        elif x == 5444:                                                             # the Thornmother: her brambles
            for a in (196, 236, 304, 344):
                u, v = c.p(a, 1.04)
                for i, (dx, dy) in enumerate(((-22, 0), (20, 3), (0, 12))):
                    L.put(THORNS[(i + a) % 3], u + dx, v + dy, (34, 14))
        else:                                                                       # the Shade Sentinel
            for a in (200, 340):
                L.move('banner-night', *c.p(a, 0.7), block=(6, 4))
            for i in range(6):
                c.light(C.candle(i), i * 60 + 30, 0.44, 34, GLOOM, 8, 0.4)


PERCH = {'shadow-crow'}                                                               # who has drawings for sitting
FOLK = {'gloomling', 'snuffer', 'hollow-knight', 'long-night-shade', 'silent-ghost', 'thorn-archer', 'mine-shade', 'night-drummer', 'shadow-scarecrow'}


def company(c, kinds, many, at):
    """What each of a camp's shadows does as long as nobody disturbs it: guards at the ways in, a ring round the fire, and before every den some that belong there, one of them asleep,
    the others on their feet: a pack that wakes together; crows sit on what stands there. Nobody stands or sleeps behind anything.
    `at(p)`: the nearest place where one can stand. [{kind, do, den, at, face or to, and for who sits on something `up`, how high, and `off`, how far beside}]"""
    gates, beds, ring, got, packs, perches = list(c.gates()), list(c.beds), 0, [], [0] * len(c.dens), c.perches(at) if PERCH & set(kinds) else []
    guards = min(3, len(gates))
    x0, y0 = c.hearth or (c.x, c.y)
    near = lambda x, y: min(range(len(c.dens)), key=lambda j: math.hypot(c.dens[j][0] - x, c.dens[j][1] - y))
    for i in range(many):
        k = kinds[i % len(kinds)]
        if k in FOLK and guards:
            guards -= 1
            x, y, g = gates.pop(0 if len(gates) % 2 else -1)
            up = abs(math.sin(math.radians(g))) > 0.55
            x, y = c.x + (x - c.x) * 1.08 + (16 if up else 0), c.y + (y - c.y) * 1.08 + (0 if up else 14)
            q = {'do': 'guard', 'at': (x, y), 'face': int(g)}
        elif k in FOLK and ring < 4:
            ring += 1
            t = ring * 90 + 20
            x, y = x0 + math.cos(math.radians(t)) * 42, y0 + 4 + math.sin(math.radians(t)) * 28
            q = {'do': 'fire', 'at': (x, y), 'face': int(math.degrees(math.atan2(y0 - y, x0 - x))) % 360}
        elif beds and i % 2 and k not in PERCH:
            q = {'do': 'sleep', 'at': beds.pop(0), 'face': 90}
        else:
            j = packs.index(min(packs))
            x, y = c.dens[j]
            m = packs[j]
            d = max(1.0, math.hypot(c.x - x, c.y - y))
            u, v = (c.x - x) / d, (c.y - y) / d
            out, side = 40 + 22 * (m % 3), (m % 3 - 1) * 34 + 12 * (m // 3)
            there = (x + u * out - v * side, y + v * out * 0.8 + u * side * 0.7)
            packs[j] += 1
            if k in PERCH and m % 4 and perches:                                    # one of four flies about, one sleeps, in a nest if there is one, and two look on
                b = min(perches, key=lambda b: math.hypot(b[0] - x, b[1] - y) - (400 if b[4] == (m % 4 == 1) else 0))
                perches.remove(b)
                c.taken.append(b[:2])
                got.append({'kind': k, 'do': 'sleep' if m % 4 == 1 else 'sit', 'at': b[:2], 'off': b[2], 'up': b[3], 'face': 0 if b[0] + b[2] < c.x else 180, 'den': near(*b[:2])})
                continue
            if k in FOLK and m % 3 == 1:
                q = {'do': 'walk', 'at': there, 'to': c.spot((x + u * (out + 50) + v * 60, y + v * (out + 50) * 0.8 - u * 44), at)}
            else:
                q = {'do': 'sleep' if m % 4 == 1 else 'roam', 'at': there, 'face': (i * 90 + 45) % 360}
        if q['do'] != 'sleep' or q['at'] not in c.beds:                             # (a bed is where it is)
            q['at'] = c.spot(q['at'], at)
        got.append({'kind': k, **q, 'den': near(*q['at'])})
    return got


def build(L, grounds, scenes=None, have=None, lairs=lairs):
    """Every camp as its own scene draws it ({name: function}), then the rest of its dens and what stands about in it ({name: (dens, things)}); and where the bosses wait."""
    got, scenes, have = [], scenes or SCENES, have or HAVE
    way = L.road | L.trod | L.cobble                                                # the ways as they come here, before a camp treads its own earth
    for g in grounds:
        c = Camp(L, g)
        c.way = way
        scenes[g[0]](c)
        c.more(have[g[0]][0])
        c.clutter(have[g[0]][1], 2 + g[3] // 90)
        c.last = len(L.props)
        got.append(c)
    lairs(L)
    for m in L.liquids.values():                                                    # each puddle lies in bare earth
        L.road |= ndimage.binary_dilation(m, np.hypot(*np.mgrid[-5:6, -7:8] / np.array([5.4, 7.4])[:, None, None]) < 1)
    return got
