"""The camps of the shadows round Wickhaven: every hunting ground is a place where somebody lives, and shows who. What is burnt violet is theirs; what is warm they
stole. A ring of something (trunks, brambles, hay, stones) shuts each of them in and is open where a lane comes; in the middle there is room to fight."""
import math

import numpy as np
from scipy import ndimage

from maps import campkit as C
from maps import flora as F
from maps import houses as Q
from maps import life
from maps import pieces as P
from maps.kit import trim, vendor

THORNS = [F.bush(i, C.THORN, b) for i, b in ((21, 1.0), (22, 0.86), (23, 0.74))] + [F.shrub(24, C.THORN)]
BRIARS = [F.bush(i, C.BRIAR, b) for i, b in ((25, 1.0), (26, 0.88), (27, 0.76))] + [F.shrub(28, C.BRIAR)]
GLOOM = '#a878ff'                                                                   # the light of their fires


class Camp:
    """A camp round (x, y): places in it are given as an angle in degrees (0 east, 90 south) and how far out, 1 being its rim."""
    def __init__(self, L, g):
        self.L, (self.name, self.x, self.y, self.r) = L, g[:4]
        self.rx, self.ry = self.r, self.r * 0.68
        self.rng = np.random.default_rng(self.x + self.y * 7)
        self.beds, self.hearth, self.dry = [], None, None
        self.dens = []                                                              # where its shadows come out: the spot before each mouth
        self.first = len(L.props)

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
        return self.L.put(im, x, y, (max(8, int(t.width * 0.72)), 9) if block is None else block or None, **k)

    def stamp(self, im, a, q):
        x, y = self.p(a, q)
        self.L.stamp(im, int(x - im.width / 2), int(y - im.height / 2))

    def open(self, x, y, room=15):
        """Does a way go through here, or water?"""
        b = np.s_[max(0, int(y) - room):int(y) + room, max(0, int(x) - room):int(x) + room]
        return bool((self.L.water[b] | self.L.face[b] | self.L.solid[b] | self.L.soil[b] | self.way[b]).any())

    def rim(self, pitch, q=1.0, seed=0):
        """Points along its rim, `pitch` px apart, that no way crosses, in runs."""
        runs, run, a = [], [], 0.0
        while a < 360:
            k = q * (1 + 0.05 * math.sin(math.radians(a * 3 + seed * 50 + self.x)) + 0.04 * math.sin(math.radians(a * 5 + self.y)))
            x, y = self.p(a, k)
            if self.open(x, y):
                if run:
                    runs.append(run)
                run = []
            else:
                run.append((x, y, a))
            a += math.degrees(pitch / math.hypot(self.rx * math.sin(math.radians(a)), self.ry * math.cos(math.radians(a))) / k)
        return runs + ([run] if run else [])

    def palisade(self, q=1.0):
        for run in self.rim(6, q):
            group = []
            for i, (x, y, a) in enumerate(run):
                if group and (abs(y - group[0][1]) > 11 or len(group) == 7):
                    self._logs(group)
                    group = []
                group.append((x, y))
            if len(group) > 1:
                self._logs(group)

    def _logs(self, pts):
        im, x, base = C.palisade(pts, int(pts[0][0] + pts[0][1]))
        ys = [y for _, y in pts]
        self.L.put(im, x, base, (im.width, int(max(ys) - min(ys)) + 7), form='flat')

    def hedge(self, kinds, q=1.0, pitch=26):
        for run in self.rim(pitch, q, 1):
            for i, (x, y, a) in enumerate(run):
                im = kinds[int(self.rng.integers(len(kinds)))]
                self.L.put(im, x + self.rng.integers(-3, 4), y + self.rng.integers(-3, 4), (max(16, int(im.width * 0.8)), 10))

    def line(self, make, q=1.0, pitch=34, skip=0.0, block=None):
        """Something every `pitch` px along the rim: make(i, angle) gives the picture."""
        i = 0
        for run in self.rim(pitch, q, 2):
            for x, y, a in run:
                if self.rng.random() >= skip:
                    im = make(i, a)
                    self.L.put(im, x, y, block or (max(8, int(trim(im).width * 0.75)), 9))
                i += 1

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

    def doors(self, arch=True, wide=60):
        """At each way in an arch if it leads up or down the picture, or else a post on both its sides."""
        for i, (x, y, a) in enumerate(self.gates()):
            up = abs(math.sin(math.radians(a))) > 0.55
            if arch and up:
                self.L.put(C.gate(wide, i), x, y, None, form='flat')
                self.L.blocks += [[int(x - wide / 2 - 5), int(y - 6), 10, 6], [int(x + wide / 2 - 5), int(y - 6), 10, 6]]
                self.L.lamp(x + 7, y - 4, 54, '#ffc070', 34, 0.5)
            else:
                dx, dy = (28, 0) if up else (0, -20)                              # one post by the way, with a stolen lantern on it
                self.L.put(C.post(i * 2 + 1, True), x + dx, y + dy, (8, 5), lit=C.warm)
                self.L.lamp(x + dx + 7, y + dy, 46, '#ffc070', 30, 0.45)

    def fire(self, a=0, q=0, reach=122):
        """The Night's fire, with its light and a bare place round it."""
        x, y = self.p(a, q)
        self.L.spread(x, y, 40, 24)
        self.L.move('gloomfire', x, y + 6, block=(30, 12))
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
        im, block, form = DEN[kind](i)
        self.L.spread(x, y + 8, 38, 17, 'trod')
        if block:
            self.L.put(im, x, y, block, form=form, lit=C.pale if kind == 'tomb' else None)
        else:
            self.L.stamp(im, int(x - im.width / 2), int(y - im.height / 2))
        if kind == 'tomb':
            self.L.lamp(x - 6, y - 8, 60, GLOOM, 6, 0.6)
        self.dens.append((int(x), int(y + (12 if block else 2))))

    def clear_of(self, x, y, room):
        """Is there nothing within `room` px that one runs into, no way, no water, and nothing that stands before it?"""
        for p in self.L.props[self.first:]:
            (px, py), im = p['pos'], p['im']
            if p['base'] > y and px - 14 < x < px + im.width + 14 and py - 6 < y - 8:
                return False
        return not self.open(x, y, int(room * 0.7)) and all(max(a - x, x - a - w, 0) ** 2 + max(b - y, y - b - h, 0) ** 2 * 2 > room ** 2 for a, b, w, h in self.L.blocks if abs(a - x) < 160 and abs(b - y) < 120)

    def more(self, kinds):
        """The rest of its dens, where there is room along the rim, as far from each other and from the ways in as can be."""
        ways = [(x, y) for x, y, _ in self.gates()]
        for i in range(max(4, self.r // 46) - len(self.dens)):
            best = (0, 0, 0)
            for a in range(0, 360, 8):
                for q in (0.80, 0.90, 0.70):
                    x, y = self.p(a, q)
                    if math.hypot((x - self.x) / self.rx, (y - self.y) / self.ry) < 0.6 or not self.clear_of(x, y - 6, 30):
                        continue
                    if kinds[i % len(kinds)] == 'roost' and any(abs(p['pos'][0] + p['im'].width / 2 - x) < 48 + p['im'].width / 2 and y - 84 < p['base'] < y for p in self.L.props[self.first:]):
                        continue                                                    # (its crown would hide what is behind it)
                    k = min([math.hypot(x - u, (y - v) * 1.4) for u, v in self.dens] + [1.5 * math.hypot(x - u, (y - v) * 1.4) for u, v in ways] + [400])
                    best = max(best, (k, x, y))
            if best[0] < 70:
                break
            self._den(kinds[i % len(kinds)], best[1], best[2], i + self.x // 7)

    def clutter(self, makes, n):
        """What else they have standing about, two or three things together, off the middle, where one fights."""
        rng, done = np.random.default_rng(self.x * 3 + self.y), []
        for _ in range(400):
            if len(done) >= n:
                return
            x, y = self.p(rng.uniform(0, 360), rng.uniform(0.5, 1.0))
            if math.hypot((x - self.x) / self.rx, (y - self.y) / self.ry) < 0.45 or not self.clear_of(x, y, 34) or any(math.hypot(x - u, y - v) < 84 for u, v in done + self.dens):
                continue
            done.append((x, y))
            for k in range(1 + int(rng.integers(0, 3))):
                im = makes[int(rng.integers(len(makes)))]
                im = trim(im(int(rng.integers(20))) if callable(im) else im)
                self.L.put(im, x + (0, 25, -21)[k] + rng.integers(-3, 4), y + (0, 9, 11)[k], (max(8, int(im.width * 0.72)), 9))

    def heap(self, a, q, n=9, lit=1):
        self.put(C.heap(int(a), n, lit), a, q, lit=C.warm)
        x, y = self.p(a, q)
        self.L.lamp(x, y - 4, 44, '#ffc070', 0, 0.4)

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


ruin = lambda n: vendor('ruins', 'PNG', 'Assets', n + '.png')
wood = lambda n: P.muted(vendor('forest-objects', 'PNG', 'Assets_no_shadow', n + '.png'))
crates, barrel, cart, coal = P.GLASS(69, 163, 103, 202), P.GLASS(304, 173, 320, 197), P.GLASS(117, 163, 150, 195), P.GLASS(231, 173, 250, 197)
scare = P.HOME(4, 547, 56, 603)
LOGS = [trim(vendor('fields-tileset', '2 Objects', '7 Decor', f'Log{i}.png')) for i in (1, 2, 3)]
GRAVES = [trim(P.CHAPEL(*b)) for b in ((199, 164, 216, 186), (231, 164, 248, 185), (169, 165, 184, 186), (199, 228, 216, 250), (167, 228, 183, 250))]


DEN = {'burrow': lambda i: (C.burrow(i), (34, 12), 8), 'tent': lambda i: (C.tent(1 + i % 4), (44, 12), 16), 'roost': lambda i: (C.roost(3 + i % 5 * 3), (14, 8), 'round'),
       'tomb': lambda i: (C.tomb(i), (40, 20), 'flat'), 'thorns': lambda i: (C.thorns(i % 4), (60, 12), 14), 'straw': lambda i: (C.straw(i), (68, 14), 14),
       'ooze': lambda i: (C.puddle(32 + i % 3 * 5, 13 + i % 2 * 3, C.OOZE, i, 4), None, None)}
# what other dens a camp has, and what stands about in it
FARM = [C.sacks, C.basket, crates, barrel]
WILD = [lambda i: LOGS[i % 3], lambda i: F.stump(40 + i % 6), lambda i: F.boulder(150 + i % 8, 26, 22)]
WAR = [C.rack, crates, barrel, C.woodpile, lambda i: C.stake(i), C.sacks]
OLD = [lambda i: GRAVES[i % 5], lambda i: F.boulder(150 + i % 8, 26, 22), lambda i: ruin(f'Blue-gray_ruins{3 + i % 3}')]
HAVE = {'The Goose Meadow': (['straw', 'ooze', 'burrow'], FARM), 'The Orchard': (['roost', 'straw', 'roost', 'burrow'], [C.basket, crates, C.sacks]), 'Under the Wall': (['ooze', 'burrow'], [crates, barrel, *WILD[2:]]),
        'The Bean Field': (['straw', 'roost'], FARM), "The Miller's Field": (['roost', 'ooze', 'straw'], FARM), 'The Turnip Field': (['straw', 'tent', 'burrow'], [*FARM, cart]), 'The Heron Pond': (['ooze', 'burrow'], WILD),
        'The South Wood': (['burrow', 'roost'], WILD), 'The Burnt Farm': (['tent', 'straw'], WAR), 'The Boar Slope': (['burrow', 'thorns'], WILD), 'The Mere Shore': (['burrow', 'ooze'], [crates, barrel, *WILD]),
        'The Old Sawmill': (['tent', 'burrow'], [C.woodpile, *WILD[:2], crates]), 'The Birch Glade': (['burrow', 'thorns', 'tent'], WILD), 'The Old Quarry': (['burrow', 'tent'], [coal, crates, *WILD[2:], cart]),
        'The Fallen Chapel': (['tomb'], OLD), 'The Hollow Way': (['tent', 'burrow'], WAR), 'The Mushroom Ring': (['burrow', 'roost', 'thorns'], WILD), 'The Drowned Graves': (['tomb'], OLD),
        'The High Stones': (['tomb', 'tent'], [C.rack, *WILD[2:]]), 'The Lantern Grove': (['thorns', 'burrow'], WILD), 'The Last Clearing': (['tent', 'thorns'], WAR)}


# ---- one by one

def goose(c):
    """The Goose Meadow: gloomlings have moved into the goose house and live on eggs."""
    c.earth(0.8)
    c.put(Q.hut(11, Q.STRAW, 54, 'planks')['im'], 200, 0.86, (46, 26), form=14)
    c.dens.append((int(c.p(200, 0.86)[0]), int(c.p(200, 0.86)[1]) + 12))
    for i, (a, q) in enumerate(((168, 0.72), (176, 0.62), (228, 0.62), (150, 0.86), (300, 0.8))):
        c.put(C.basket(0), a, q, (20, 8))
    c.strew([C.feather(i) for i in range(2)], 26, 0.2, 1.5)
    c.line(lambda i, a: life.hay(), 1.02, 62, 0.45)
    c.fire(20, 0.25, 104)
    c.heap(330, 0.72, 5)
    c.bed(100, 0.66)
    c.bed(70, 0.7)
    c.stamp(C.puddle(30, 13, C.OOZE, 1, 3), 250, 0.55)
    c.doors(False)


def orchard(c):
    """The Orchard: crows in the trees, and the apples that they carried together."""
    for i, (a, q) in enumerate(((210, 0.42), (330, 0.45), (90, 0.55), (150, 0.62))):
        c.put(C.basket(1), a, q, (20, 8))
    c.put(C.roost(3), 268, 1.28, (14, 8))
    c.put(C.roost(6), 176, 1.5, (14, 8))
    c.fire(60, 0.12, 100)
    c.heap(180, 0.5, 6)
    c.strew([C.feather(i, ('#4a3a7a', '#2e2450', '#1c1634')) for i in range(2)], 20, 0.2, 1.4)


def drain(c):
    """Under the Wall: the town's drains come out here, and what lives in them comes with them."""
    c.earth(0.86)
    for i, (dx, dy, w, h) in enumerate(((-34, -4, 44, 40), (36, -2, 46, 40), (0, -26, 70, 44), (-60, 6, 28, 22), (62, 8, 26, 20))):
        c.L.put(F.boulder(180 + i, w, h), c.x - 96 + dx, c.y - 62 + dy, (int(w * 0.8), 12))
    c.L.put(C.drain(), c.x - 96, c.y - 58, (50, 14), form=10)
    c.dens.append((c.x - 96, c.y - 44))
    for i, (dx, dy, rx, ry) in enumerate(((-92, -40, 22, 13), (-70, -16, 40, 16), (-10, 22, 58, 22), (62, -18, 26, 12), (74, 44, 34, 13))):
        im = C.puddle(rx, ry, C.OOZE, i, 3 + i)
        c.L.stamp(im, c.x + dx - im.width // 2, c.y + dy - im.height // 2)
    c.put(crates, 160, 0.96)
    c.put(barrel, 148, 0.92, (12, 7))
    c.put(barrel, 143, 1.02, (12, 7))
    c.heap(330, 0.78, 7)
    c.light(C.cage(), 20, 0.9)
    c.line(lambda i, a: F.boulder(190 + i % 5, 24 + i % 3 * 6, 20 + i % 3 * 5), 1.0, 46, 0.35)
    c.doors(False)


def beans(c):
    """The Bean Field: scarecrows stand in a circle, as if they were talking."""
    c.earth(0.9)
    for i in range(9):
        c.put(scare, i * 40 + 8, 0.80 + 0.06 * (i % 2), (10, 6))
    c.fire(0, 0, 122)
    c.put(C.roost(9), 236, 1.24, (14, 8))
    c.put(C.sacks(), 300, 1.08)
    c.put(C.basket(1), 318, 1.02, (20, 8))
    c.heap(128, 0.52, 6)
    c.strew([C.feather(i, ('#4a3a7a', '#2e2450', '#1c1634')) for i in range(2)], 18, 0.2, 1.4)
    c.doors(False)


def turnips(c):
    """The Turnip Field: a wagon came through here at dusk. It got no further."""
    c.earth(0.86)
    c.put(C.wagon(), 166, 0.46, (64, 16), form=16)
    t = C.Pad(8, 9)
    C.turnip(t, 0, 0)
    c.strew([t.im], 22, 0.1, 1.2)
    c.line(lambda i, a: [C.spikes('D_2'), C.stake(i), crates, C.stake(i, -1)][i % 4], 1.0, 40, 0.16)
    c.fire(20, 0.3, 112)
    c.heap(60, 0.72, 7)
    c.put(scare, 318, 0.86, (10, 6))
    c.put(scare, 160, 0.92, (10, 6))
    c.bed(100, 0.62)
    c.doors(False)


def pond(c):
    """The Heron Pond: hares under the roots, slimes along the shore."""
    c.earth(0.72)
    for i, (a, q) in enumerate(((205, 0.86), (238, 0.72), (268, 0.9), (300, 0.7), (328, 0.92))):
        c.den('burrow', a, q, i)
    for i, (a, q) in enumerate(((120, 0.8), (90, 0.55), (60, 0.86))):
        c.stamp(C.puddle(26 + i * 5, 11 + i * 2, C.OOZE, i + 3, 4), a, q)
    c.hedge(BRIARS, 1.06, 40)
    c.light(C.cage(), 10, 0.62)
    c.heap(75, 0.34, 5)


def hay(c):
    """The Miller's Field: a fort of straw bales."""
    c.earth(0.9)
    for run in c.rim(37, 1.0):
        for i, (x, y, a) in enumerate(run):
            c.L.put(life.hay(), x, y, (34, 12), form=14)
            if i % 3 == 1 and len(run) > 3:
                c.L.put(life.hay(), x + 4, y + 1, None, high=17, sun=False)
    c.put(C.sacks(1), 200, 0.72)
    c.put(C.sacks(), 222, 0.8)
    c.put(C.roost(12), 300, 1.3, (14, 8))
    c.fire(10, 0.1, 110)
    c.heap(140, 0.62, 7)
    c.stamp(C.puddle(28, 12, C.OOZE, 5, 4), 40, 0.6)
    c.bed(70, 0.72)
    c.doors(False)


def sawmill(c):
    """The Old Sawmill: a wall of what was sawn there, and inside a snuffer's hoard."""
    c.earth(0.9, 'road')
    c.palisade(1.04)
    c.put(C.sawbench(), 262, 0.44, (66, 12), form=14)
    for a, q in ((205, 0.78), (222, 0.70), (338, 0.76)):
        c.put(C.woodpile(), a, q, (40, 14), form=12)
    for i, (a, q) in enumerate(((180, 0.62), (30, 0.72), (52, 0.8), (150, 0.8))):
        c.put(LOGS[i % 3], a, q, (int(LOGS[i % 3].width * 0.8), 8), form=8)
    for i in range(10):
        c.L.put(F.stump(60 + i), *c.p(i * 137.5, 1.2 + 0.3 * (i % 3)), (12, 6))
    c.heap(300, 0.66, 14, 2)
    c.light(C.cage(), 318, 0.88)
    c.fire(80, 0.28)
    c.stamp(C.puddle(34, 14, C.SLOP, 2, 3), 135, 0.5)
    c.bed(10, 0.52)
    c.doors()


def hunters(c):
    """The South Wood: hunters camped here. What they hunted came to them."""
    c.earth(0.8, 'road')
    for i, a, q in ((1, 212, 0.74), (4, 318, 0.78), (3, 150, 0.84)):
        c.put(C.tent(i, False), a, q, (44, 12), form=16)
    c.strew([C.claws(i) for i in range(2)], 9, 0.25, 1.2)
    c.put(trim(vendor('fields-tileset', '2 Objects', '8 Camp', '6.png')), 60, 0.1, (18, 8), form=4)
    c.put(C.rack(), 262, 0.7, (40, 8))
    for i, (a, q) in enumerate(((20, 0.7), (100, 0.72), (350, 0.95))):
        c.put(LOGS[i], a, q, (int(LOGS[i].width * 0.8), 8), form=8)
    c.put(C.roost(15), 286, 1.18, (14, 8))
    c.heap(70, 0.66, 5)
    c.light(C.post(2), 190, 0.98)
    c.light(C.post(5), 0, 1.02)


def burnt(c):
    """The Burnt Farm: one of the lanterns fell over. The snuffers came for the fire and stayed for the rest."""
    c.earth(1.0, 'road')
    c.put(C.charred(), 246, 0.62, (96, 18), lit=C.warm, form='flat')
    c.dens.append((int(c.p(246, 0.62)[0]), int(c.p(246, 0.62)[1]) + 14))
    c.L.lamp(*c.p(246, 0.5), 84, '#ff9a50', 8, 0.5)
    B = ['#2a1a2a', '#3a2a36', '#4a3a44', '#6a5860']
    for i, (a, q) in enumerate(((190, 1.0), (300, 1.04), (20, 1.0), (130, 0.96))):
        im = C.roost(20 + i) if i == 0 else C.ramped(C.roost(20 + i), B)          # (burnt but for one)
        c.put(im, a, q, (14, 8))
    c.heap(20, 0.55, 14, 3)
    c.heap(340, 0.72, 9, 1)
    c.light(C.cage(), 60, 0.72)
    c.light(C.cage(), 122, 0.6)
    c.put(scare, 160, 0.72, (10, 6))
    c.put(scare, 95, 0.86, (10, 6))
    c.put(cart, 200, 0.7)
    c.line(lambda i, a: C.stake(i, 1 if i % 2 else -1), 1.05, 52, 0.3)
    c.doors(False)


def wallow(c):
    """The Boar Slope: a wallow of mud inside a hedge of brambles that nobody else goes through."""
    c.earth(0.95)
    c.stamp(C.puddle(74, 34, C.SLOP, 4, 7), 0, 0.02)
    c.stamp(C.puddle(26, 12, C.SLOP, 9, 3), 215, 0.66)
    c.stamp(C.puddle(22, 10, C.SLOP, 6, 3), 40, 0.7)
    c.hedge(BRIARS, 1.0, 24)
    c.hedge([BRIARS[2], BRIARS[3]], 1.16, 46)
    for i, (a, q) in enumerate(((282, 0.72), (200, 0.74), (330, 0.7))):
        c.den('burrow', a, q, i + 5)
    c.strew([C.claws(i) for i in range(2)], 7, 0.5, 1.3)
    c.heap(118, 0.68, 6)


def wreck(c):
    """The Mere Shore: a boat that never came home, and the slimes that live in it."""
    c.earth(0.9, 'road')
    c.put(C.boat(), 225, 0.58, (84, 18), form=18)
    for i, (a, q) in enumerate(((128, 0.5), (300, 0.62), (30, 0.72))):
        c.stamp(C.puddle(24 + i * 5, 10 + i * 2, C.OOZE, i + 7, 4), a, q)
    c.put(crates, 178, 0.8)
    c.put(barrel, 170, 0.68, (12, 7))
    c.put(barrel, 318, 0.86, (12, 7))
    for i, (a, q) in enumerate(((350, 0.86), (60, 0.9))):
        c.put(LOGS[i], a, q, (int(LOGS[i].width * 0.8), 8), form=8)
    c.fire(20, 0.2, 110)
    c.heap(262, 0.9, 7)
    c.line(lambda i, a: F.boulder(200 + i % 6, 22 + i % 3 * 7, 18 + i % 3 * 6), 1.04, 48, 0.3)
    c.strew([C.claws(i) for i in range(2)], 5, 0.3, 1.1)
    c.doors(False)


def glade(c):
    """The Birch Glade: wolves sit round the old deer of wood that people prayed to; totems of the Night stand about it."""
    c.earth(0.8)
    for i in range(6):
        c.put(C.totem(i), i * 60 + 4, 0.88, (14, 7))
    c.L.stamp(C.rune(66, 40), c.x - 68, c.y - 42)
    c.fire(90, 0.36)
    for a, q in ((150, 0.5), (24, 0.56), (200, 0.62)):
        c.bed(a, q)
    c.strew([C.claws(i) for i in range(2)], 8, 0.4, 1.3)
    c.heap(330, 0.6, 7)
    c.L.move('banner-night', *c.p(180, 1.04), block=(6, 4))
    c.L.move('banner-night', *c.p(352, 1.04), block=(6, 4))
    c.hedge([THORNS[1], THORNS[2], THORNS[3]], 1.12, 44)


def quarry(c):
    """The Old Quarry: they dig where the miners stopped. What for, nobody has come back to tell."""
    L = c.L
    L.put(C.mine(), 700, 452, (100, 26), lit=C.warm, form=40)
    c.dens.append((700, 468))
    L.lamp(700, 456, 84, '#ffc070', 34, 0.7)
    for i in range(5):
        r = C.rails(30)
        L.stamp(r, 700 - 15 + int(5 * math.sin(i * 0.7)) + i * 3, 452 + i * 30)
    L.put(cart, 712, 574, (24, 10), form=12)
    L.put(coal, 742, 566, (14, 8))
    L.put(coal, 750, 578, (14, 8))
    for i, a, q in ((1, 128, 0.78), (3, 150, 0.86)):
        c.put(C.tent(i, False), a, q, (44, 12), form=16)
    c.den('tent', 338, 0.56, 2)
    c.den('tent', 316, 0.7, 1)
    c.fire(20, 0.2, 130)
    c.heap(350, 0.36, 14, 2)
    c.light(C.cage(), 300, 0.5)
    c.light(C.cage(), 180, 0.34)
    c.put(C.pot(), 40, 0.46, (20, 8))
    c.put(C.woodpile(2), 98, 0.6, (40, 14), form=12)
    c.bed(74, 0.5)
    c.bed(60, 0.62)
    c.stamp(C.puddle(32, 13, C.SLOP, 8, 3), 210, 0.52)
    c.den('burrow', 12, 0.80, 3)
    c.den('burrow', 190, 0.66, 6)


def chapel(c):
    """The Fallen Chapel: the long night's shades hold their service here."""
    c.put(C.altar(), 270, 0.36, (62, 12), lit=C.pale, form=16)
    c.L.lamp(*c.p(270, 0.3), 104, GLOOM, 26, 0.8)
    c.L.stamp(C.rune(54, 32), c.x - 56, c.y - 8)
    for i in range(12):
        s = -1 if i % 2 else 1
        c.L.put(C.candle(i), c.x + s * (44 + (i // 2) * 3), c.y + 4 + (i // 2) * 14, None, lit=C.pale)
        if i % 4 < 2:
            c.L.lamp(c.x + s * (44 + (i // 2) * 3), c.y + 4 + (i // 2) * 14, 36, GLOOM, 8, 0.4)
    c.L.move('banner-night', *c.p(237, 0.62), block=(6, 4))
    c.L.move('banner-night', *c.p(296, 0.62), block=(6, 4))
    c.heap(20, 0.58, 9)
    c.hearth = (c.x, int(c.y - c.ry * 0.36))


def toll(c):
    """The Hollow Way: whoever wants to go through the wood has to pass here, and pay in light."""
    c.earth(0.95, 'road')
    c.line(lambda i, a: [C.spikes('D_4'), C.spikes('D_2')][i % 2] if math.sin(math.radians(a)) > 0 else [C.spikes('U_4'), C.stake(i)][i % 2], 1.0, 34, 0.08)
    for i, a, q in ((2, 238, 0.66), (1, 300, 0.70), (4, 122, 0.74)):
        c.den('tent', a, q, i)
    c.fire(0, 0.06, 130)
    c.heap(200, 0.62, 14, 2)
    c.heap(222, 0.80, 7, 0)
    c.light(C.cage(), 336, 0.74)
    c.light(C.cage(), 40, 0.78)
    c.put(C.pot(), 26, 0.42, (20, 8))
    c.bed(95, 0.56)
    c.L.move('banner-night', *c.p(270, 0.88), block=(6, 4))
    c.doors()


def fairies(c):
    """The Mushroom Ring: whoever steps into it hears music. The hares have been dancing for three nights."""
    c.earth(0.9)
    c.L.stamp(C.rune(60, 38), c.x - 62, c.y - 40)
    ring = [trim(wood(n)) for n in ('White-red_mushroom1', 'White-red_mushroom2', 'White-red_mushroom3')]
    small = sorted(ring, key=lambda im: im.height)
    for i in range(16):
        front = 20 < i * 22.5 < 160
        if front and i % 2:
            continue
        c.put(small[0] if front else ring[(i * 5) % 3], i * 22.5, 1.0 + 0.05 * (i % 2), (10, 5))
    big = small[2]
    big = C.ramped(big, ['#3a1f6e', '#6a3cc0', '#9a64ee', '#cf9cff', '#f6e2ff'], C.RED)
    big = big.resize((big.width * 2, big.height * 2), 0)
    c.put(big, 270, 0.12, (20, 10), lit=C.bloom)
    c.L.lamp(c.x, c.y - 10, 128, GLOOM, int(big.height * 0.7), 0.85)
    c.hearth = (c.x, c.y)
    for i, (a, q) in enumerate(((210, 0.66), (330, 0.68), (120, 0.72))):
        c.den('burrow', a, q, i + 9)
    for i in range(6):
        c.light(C.candle(i), i * 60 + 12, 0.5, 34, GLOOM, 8, 0.4)
    c.heap(62, 0.74, 7)


def graves(c):
    """The Drowned Graves: the mere took the graveyard. At night there is drumming."""
    L = c.L
    for x, y, rx, ry in ((c.x - 90, c.y - 34, 58, 26), (c.x + 84, c.y + 30, 62, 28), (c.x + 60, c.y - 60, 44, 18), (c.x - 60, c.y + 62, 50, 20)):
        im = C.puddle(rx, ry, ['#35687c', '#47828f', '#5b97a3', '#a9d2cc'], int(x), 0)
        L.stamp(im, int(x - im.width / 2), int(y - im.height / 2))
    for i in range(24):
        a, q = i * 137.5, 0.46 + 0.62 * math.sqrt((i + 0.5) / 24)
        c.put(GRAVES[i % 5], a, q, (12, 5), form=5)
    for i, a in enumerate((205, 235, 305, 335)):
        c.put(C.drum(i), a, 0.42, (28, 10), form=12)
    c.put(C.altar(), 270, 0.56, (62, 12), lit=C.pale, form=16)
    L.lamp(*c.p(270, 0.5), 90, GLOOM, 26, 0.7)
    c.fire(90, 0.06)
    for i in range(8):
        c.light(C.candle(i), i * 45 + 20, 0.78, 34, GLOOM, 8, 0.4)
    L.move('banner-night', *c.p(180, 0.8), block=(6, 4))
    L.move('banner-night', *c.p(0, 0.84), block=(6, 4))
    c.heap(128, 0.5, 9)


def stones(c):
    """The High Stones: people set them up to count the days. The hollow knights count nights."""
    c.earth(0.9)
    c.L.stamp(C.rune(70, 44), c.x - 72, c.y - 46)
    c.fire(0, 0, 130)
    c.put(C.rack(), 214, 0.60, (40, 8))
    c.put(C.rack(1), 326, 0.60, (40, 8))
    for a in (180, 0):
        c.L.move('banner-night', *c.p(a, 0.55), block=(6, 4))
    c.den('tent', 250, 1.18, 3)
    c.den('tent', 292, 1.22, 2)
    c.heap(130, 0.6, 9)
    c.bed(60, 0.66)


def lanterns(c):
    """The Lantern Grove: the trees here gave light of their own. Now it hangs in cages."""
    c.hedge(THORNS, 1.04, 30)
    for i, (a, q) in enumerate(((200, 0.72), (232, 0.60), (264, 0.74), (296, 0.60), (328, 0.72), (150, 0.8), (30, 0.8))):
        c.light(C.cage(i), a, q)
    c.heap(180, 0.42, 14, 3)
    c.heap(0, 0.46, 9, 2)
    c.fire(90, 0.3)
    for a in (120, 60):
        c.put(C.totem(a), a, 0.78, (14, 7))


def fort(c):
    """The Last Clearing: the Night's own camp, with a wall, two towers, and guards who don't sleep."""
    c.earth(1.0, 'road')
    c.palisade(1.0)
    for a in (208, 332):
        c.put(C.watchtower(a), a, 0.84, (56, 14), form=24)
    for i, a, q in ((1, 246, 0.62), (3, 294, 0.64), (2, 180, 0.70), (4, 0, 0.72)):
        c.den('tent', a, q, i)
    c.fire(80, 0.10, 140)
    c.put(C.rack(), 270, 0.44, (40, 8))
    c.put(C.rack(2), 150, 0.70, (40, 8))
    c.heap(30, 0.62, 14, 2)
    c.light(C.cage(), 52, 0.74)
    c.light(C.cage(), 128, 0.74)
    c.put(C.pot(), 50, 0.42, (20, 8))
    c.bed(110, 0.56)
    for a, q in ((236, 0.9), (303, 0.82)):                                           # (beside the crystal tree, not behind it)
        c.L.move('banner-night', *c.p(a, q), block=(6, 4))
    c.line(lambda i, a: C.spikes('D_2') if math.sin(math.radians(a)) > 0 else C.stake(i), 1.2, 60, 0.3)
    c.doors(True, 64)


SCENES = {'The Goose Meadow': goose, 'The Orchard': orchard, 'Under the Wall': drain, 'The Bean Field': beans, 'The Turnip Field': turnips, 'The Heron Pond': pond, 'The Miller\'s Field': hay,
          'The Old Sawmill': sawmill, 'The South Wood': hunters, 'The Burnt Farm': burnt, 'The Boar Slope': wallow, 'The Mere Shore': wreck, 'The Birch Glade': glade, 'The Old Quarry': quarry,
          'The Fallen Chapel': chapel, 'The Hollow Way': toll, 'The Mushroom Ring': fairies, 'The Drowned Graves': graves, 'The High Stones': stones, 'The Lantern Grove': lanterns, 'The Last Clearing': fort}


def lairs(L):
    """Where a boss waits, one should see it from afar."""
    for x, y, r in ((4824, 1780, 116), (5444, 790, 150), (1400, 244, 130)):
        c = Camp(L, ('', x, y, r))
        c.way = L.road
        if x == 4824:                                                               # the Gloomhound: bones there are none, but nothing grows where he lies
            c.strew([C.claws(i) for i in range(2)], 12, 0.3, 1.2)
            for i in range(5):
                c.put(C.totem(i), i * 72 + 20, 0.98, (14, 7))
            c.hedge([THORNS[1], THORNS[3]], 1.16, 48)
        elif x == 5444:                                                             # the Thornmother: her brambles
            c.hedge(THORNS, 1.0, 26)
            c.hedge([THORNS[2], THORNS[3]], 1.2, 44)
        else:                                                                       # the Shade Sentinel
            for a in (200, 340):
                L.move('banner-night', *c.p(a, 0.7), block=(6, 4))
            for i in range(6):
                c.light(C.candle(i), i * 60 + 30, 0.44, 34, GLOOM, 8, 0.4)
            c.line(lambda i, a: F.boulder(210 + i % 6, 26 + i % 3 * 8, 22 + i % 3 * 7), 1.08, 52, 0.3)


FOLK = {'gloomling', 'snuffer', 'hollow-knight', 'long-night-shade', 'silent-ghost', 'thorn-archer', 'mine-shade', 'night-drummer', 'shadow-scarecrow'}


def company(c, kinds, many):
    """What each of a camp's shadows does as long as nobody disturbs it: guards at the ways in, a ring round the fire, and before every den some that belong there, one of them asleep,
    the others on their feet: a pack that wakes together. [{kind, do, den, at, face or to}]"""
    gates, beds, ring, got, packs = list(c.gates()), list(c.beds), 0, [], [0] * len(c.dens)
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
        elif beds and i % 2:
            q = {'do': 'sleep', 'at': beds.pop(0), 'face': 90}
        else:
            j = packs.index(min(packs))
            x, y = c.dens[j]
            m = packs[j]
            d = max(1.0, math.hypot(c.x - x, c.y - y))
            u, v = (c.x - x) / d, (c.y - y) / d
            out, side = 40 + 22 * (m % 3), (m % 3 - 1) * 34 + 12 * (m // 3)
            at = (x + u * out - v * side, y + v * out * 0.8 + u * side * 0.7)
            packs[j] += 1
            if k in FOLK and m % 3 == 1:
                q = {'do': 'walk', 'at': at, 'to': (x + u * (out + 50) + v * 60, y + v * (out + 50) * 0.8 - u * 44)}
            else:
                q = {'do': 'sleep' if m % 4 == 1 else 'roam', 'at': at, 'face': (i * 90 + 45) % 360}
        got.append({'kind': k, **q, 'den': near(*q['at'])})
    return got


def build(L, grounds):
    got = []
    way = L.road | L.trod | L.cobble                                                # the ways as they come here, before a camp treads its own earth
    for g in grounds:
        c = Camp(L, g)
        c.way = way
        SCENES[g[0]](c)
        c.more(HAVE[g[0]][0])
        c.clutter(HAVE[g[0]][1], 3 + g[3] // 70)
        got.append(c)
    lairs(L)
    return got
