"""The dead field before the Hollow Gate (keeper-21-ground.png), as wide as every arena is (lib/wide.py) and in the fights' measures: x = 120 is the middle, and Lio walks from x -80 to 320.

The story: "A dead field. A black stone gate on the horizon. Lio walks toward it alone. Each stage he clears stays dark." So the sky lies low on it all round. Somebody ploughed it once, and nobody has
harvested it: beside the way there is still what stood there last. The fences have fallen in, the trees are bare, a scarecrow is left, and the lantern posts are out. One man's footprints lead to the
gate, and none back.
"""
import math
import random

from PIL import Image

from lib.pen import Canvas, Part, compose, curve, flat
from lib.trees import bare, mess
from lib.wide import HIGH, WIDE, X0, Y0, darker

from builders.windows import KEY

from .palette import PAL
from .skeleton import clamp, near

FAR, GATE = 44, 88                                  # the rows where the field begins, and where the gate stands on it
SIDES = -98, 338                                    # where the fences ran
NIGHT = PAL['n']
EARTH = {'0': (52, 46, 66), '1': (68, 61, 82), '2': (82, 75, 95), '3': (94, 86, 106), '4': (111, 102, 121), '5': (134, 124, 140), '6': (158, 148, 158)}
STONE = {'0': (14, 11, 23), '1': (25, 20, 38), '2': (39, 33, 56), '3': (58, 50, 80), '4': (86, 76, 112), '5': (124, 112, 154)}
WOOD = [(20, 16, 28), (36, 30, 44), (51, 43, 58), (70, 60, 74), (96, 84, 96), (126, 113, 122)]
RAGS = [(18, 15, 26), (42, 37, 60), (62, 56, 84), (88, 81, 112)]
AIR = [(24, 21, 35), (29, 25, 41), (34, 30, 46), (43, 38, 56), (54, 48, 68), (66, 59, 80), (79, 71, 91)]


def swell(x, y):
    return math.sin(x * .031 + y * .022 + 1) + .8 * math.sin(x * .017 - y * .051 + 2.2) + .5 * math.sin(x * .061 + y * .083)


def chance(*n):
    k = 7
    for q in n:
        k = (k * 1103515245 + int(q) * 12345 + 1013) & 0x7fffffff
    return (k >> 8) % 10007 / 10007


def split(x, y):
    """How near that place is to where the ground has cracked: 0 on the line."""
    gx, gy, best = x // 34, y // 17, []
    for a in range(-2, 3):
        for b in range(-2, 3):
            sx, sy = (gx + a + .5 * ((gy + b) % 2) + .9 * chance(gx + a, gy + b, 1)) * 34, (gy + b + .95 * chance(gx + a, gy + b, 2)) * 17
            best.append(math.hypot(x - sx, (y - sy) * 2))
    best.sort()
    return best[1] - best[0]


FOREST = [(18, 1.0, 1), (43, .7, 2), (196, .8, 3), (222, 1.15, 4), (61, .5, 5), (180, .46, 6),                                                      # far away, along the edge of the sky: where, how big, which
          (-266, .8, 11), (-238, .55, 12), (-207, 1.2, 13), (-171, .7, 14), (-126, 1.0, 15), (-103, .5, 16), (-61, .85, 17), (-24, .55, 18),
          (258, .6, 19), (290, .95, 20), (331, .6, 22), (356, 1.15, 23), (399, .75, 24), (434, .5, 25), (467, 1.2, 26), (501, .7, 27)]
BOOT = ['.111.', '11111', '11111', '11111', '.1111', '..44.', '.111.', '.111.', '..44.']
STEPS = [(120 + 9 * math.sin(m * .42) * min(1, m / 5), 98 + m * 12.4, m % 2) for m in range(21)]                                                    # his, on his way there: the left, the right
BARE = [(-168, 150, 88, 3), (-238, 236, 98, 7), (-142, 330, 84, 5), (456, 120, 80, 8), (432, 292, 92, 12), (506, 210, 92, 2)]                       # trees that stand near: where, how high, which
POSTS = [(-116, 206), (356, 108), (370, 340)]                                                                                                       # lanterns that nobody lights


class Field:
    """All of it but the gate, as it is painted: a colour at each place, and it can be asked for one."""
    def __init__(self):
        self.im = Image.new('RGBA', (WIDE, HIGH))
        self.px = self.im.load()
        for j in range(HIGH):
            for i in range(WIDE):
                self.px[i, j] = (*self.bottom(i + X0, j + Y0), 255)
        for x, big, seed in FOREST:
            self.far_tree(x, big, seed)
        self.far_fence()
        for x, y, left in STEPS:                    # one man went there
            for b, line in enumerate(BOOT):
                for a, ch in enumerate(line[::-1] if left else line):
                    if ch in EARTH:
                        self.p(near(x + (-7 if left else 3)) + a, near(y) + b, EARTH[ch])
        self.grass(8, 64, 6, 234, 302)              # what is left of it, where they fight
        self.stones(18, 26, 4, 234, 300)
        self.grass(41, 210, X0, X0 + WIDE, Y0 + HIGH, beside=True)
        self.stones(43, 70, X0, X0 + WIDE, Y0 + HIGH, beside=True)
        stands = [(y, self.tree, (x, y, high, seed)) for x, y, high, seed in BARE] + [(y, self.post, (x, y)) for x, y in POSTS] + [(188, self.scarecrow, (394, 188))]
        for n, x in enumerate(SIDES):
            stands += [(y, self.rail, (x, y, n)) for y in range(66, 372, 26)]
        for _, what, at in sorted(stands, key=lambda s: s[0]):
            what(*at)

    def p(self, x, y, c):
        i, j = x - X0, y - Y0
        if 0 <= i < WIDE and 0 <= j < HIGH:
            self.px[i, j] = (*c, 255)

    def dims(self, x, y, by=.72):
        i, j = x - X0, y - Y0
        if 0 <= i < WIDE and 0 <= j < HIGH:
            self.px[i, j] = tuple(near(v * by) for v in self.px[i, j][:3]) + (255,)

    # ---- what lies under everything
    def bottom(self, x, y):
        lip = FAR + near(1.2 * math.sin(x * .06 + 1) + .7 * math.sin(x * .17))
        if y < lip:
            hill = FAR - 9 - 4 * math.sin(x * .024 + .6) - 2 * math.sin(x * .071)
            behind = FAR - 15 - 6 * math.sin(x * .013 + 2.4) - 2.5 * math.sin(x * .034 + 1)
            if y >= hill:
                return (47, 42, 60) if y > hill + 1 else (60, 53, 74)
            if y >= behind and abs(x - 120) > 90:   # (another line of hills, and the gate has the sky to itself)
                return (57, 51, 70) if y > behind + 1 else (68, 61, 82)
            j = (y + 20) / 54 * 6.4 + .7 * math.sin(x * .021 + y * .06) + .3 * math.sin(x * .05 + 2)
            return AIR[clamp(int(j), 0, 6)]
        s, rows = swell(x, y), self.ploughed(x, y)
        ch = '3' if s > .75 else '2' if s > -1.05 else '1'
        if y < lip + 2:
            ch = '4' if y == lip else '3'
        elif rows is not None:                      # furrow beside furrow, and the light lies on their near edges
            ch = '1' if rows < .3 else '0' if rows < .42 and s < .3 else '4' if .5 < rows < .66 and s > -.6 else '3' if s > -.4 else '2'
        elif math.sin(x * .043 + 2) + math.sin(y * .067 + x * .02) + .4 * s > -.1:                                                                  # it has dried up, and cracked
            d = split(x, y)
            if d < 1.5:
                ch = '0' if d < .7 and s < .2 else '1'
            elif split(x, y - 1) < 1.5 and y > lip + 3:
                ch = {'1': '2', '2': '3', '3': '4'}[ch]
        return EARTH[ch]

    @staticmethod
    def ploughed(x, y):
        """Where it was ploughed, and between two furrows: 0 to 1. They come nearer to each other the further away they are."""
        out = max(SIDES[0] - 6 - x, x - SIDES[1] - 6)
        if out < 7 * math.sin(y * .09) + 5 * math.sin(y * .23 + 1) or y < FAR + 5:
            return None
        far = (y + 2.2 * math.sin(x * .021) + 1.1 * math.sin(x * .067 + 2) - FAR) / 308
        return (15.5 * math.log(1 + 5.6 * max(0, far))) % 1

    # ---- what grew there, and what has fallen
    def far_tree(self, x, big, seed):
        rnd = random.Random(seed)

        def grow(x, y, a, long, thick):
            for m in range(int(long)):
                for t in range(thick):
                    self.p(near(x + m * math.cos(a)) + t, near(y - m * math.sin(a)), (36, 31, 48))
            if long > 3:
                for s in (-1, 1):
                    grow(x + long * math.cos(a), y - long * math.sin(a), a + s * rnd.uniform(.3, .8), long * rnd.uniform(.55, .75), 1)
        grow(x, FAR + 1, math.pi / 2 + rnd.uniform(-.12, .12), 9 * big, 2 if big > .8 else 1)

    def far_fence(self):
        last = None
        for n, x in enumerate(range(X0 + 3, X0 + WIDE, 13)):
            y = FAR + 7 + near(1.4 * math.sin(x * .03))
            if 40 < x < 202 or mess(n, 3) < .24:
                last = None
                continue
            lean = near((mess(n, 7) - .5) * 3)
            for h in range(7):
                self.p(x + near(lean * h / 6), y - h, WOOD[1])
                self.p(x + near(lean * h / 6) + 1, y - h, WOOD[0])
            if last and mess(n, 5) > .3:
                for h, there in ((5, mess(n, 11) > .25), (3, True)):
                    for m in range(x - last[0]):
                        if there:
                            self.p(last[0] + m, near(last[1] - h + (y - last[1]) * m / (x - last[0])), WOOD[1])
            last = x, y

    def grass(self, seed, many, left, right, foot, beside=False):
        rnd = random.Random(seed)
        for n in range(many):
            x, y = rnd.randrange(left, right), rnd.randrange(FAR + 8, foot)
            if beside and -2 < x < 242 or abs(x - 120) < 62 and y < GATE + 8 or any(abs(x - a) < 11 and abs(y - b) < 8 for a, b, _ in STEPS):
                continue
            tall = beside and self.ploughed(x, y) is not None                                                                                       # (that was corn)
            for m in range(rnd.choice((3, 4, 5, 6) if tall else (2, 3, 4, 5))):
                lean, high = rnd.uniform(-.7, .7), rnd.randrange(6, 12) if tall else rnd.randrange(3, 7)
                for h in range(high):
                    self.p(near(x + m * (2.4 if tall else 1.6) - 3 + lean * h * h / high), y - h, EARTH['6' if h > high - 2 else '5' if h else '1'])
                if tall and rnd.random() < .5:      # it is broken, and its head hangs
                    q = near(x + m * 2.4 - 3 + lean * high)
                    for a, b in ((1, 0), (2, 1), (2, 2)):
                        self.p(q + (a if lean > 0 else -a), y - high + b, EARTH['5'])

    def stones(self, seed, many, left, right, foot, beside=False):
        rnd = random.Random(seed)
        for n in range(many):
            x, y, r = rnd.randrange(left, right), rnd.randrange(FAR + 14, foot), rnd.choice((1.6, 2.2, 3, 4.6) if beside else (1.6, 2.2, 3))
            if beside and -4 < x < 244 or abs(x - 120) < 56 and y < GATE + 6 or any(abs(x - a) < 11 and abs(y - b) < 8 for a, b, _ in STEPS):
                continue
            for a in range(-7, 8):
                for b in range(-5, 6):
                    if math.hypot(a / 1.4, b) < r:
                        self.p(x + a, y + b, EARTH['5' if a + b < -r * .7 else '4' if a + b < r * .4 else '1'])

    # ---- what stands beside the field
    def shade(self, x, foot, half, deep=4):
        for b in range(-deep, deep + 1):
            for a in range(-half, half + 1):
                if math.hypot(a / half, b / deep) < 1:
                    self.dims(x + a, foot + b)

    def tree(self, cx, foot, high, seed):
        self.shade(cx + 6, foot + 1, 25, 6)
        bare(lambda x, y, t: self.p(x, y, WOOD[t]), cx, foot, high, seed)

    def rail(self, x, y, n):
        """A post of the fence, and what is still left between it and the last one, further off."""
        k = (y - 66) // 26
        x += near((mess(k, n, 2) - .5) * 5)
        gone, lean = mess(k, n, 6) < .2, (mess(k, n, 9) - .5) * (9 if mess(k, n, 13) < .4 else 2)
        if mess(k, n, 21) > .34 and k:              # the bars to the last one, seen along them: one has come off at one end and lies there
            for b, off in enumerate((-1, 2)):
                falls = b == 1 and mess(k, n, 23) < .5
                for m in range(26):
                    a = near(off + (0 if not falls else (13 if n else -13) * m / 25))
                    h = 11 - 5 * b if not falls else near((11 - 5 * b) * (1 - m / 25))
                    for w in range(2):
                        self.p(x + a + w, y - 26 + m - h, WOOD[4 - w - (falls and 1)])
        high = 5 if gone else 17
        self.shade(x + 3, y, 7, 2)
        for h in range(high):
            q = x + near(lean * h / 17)
            for w in range(-3, 4):
                if abs(w) < 3 or 0 < h < high - 1:
                    c = 0 if abs(w) == 3 or h == high - 1 and (w + h) % 2 and gone else 4 if w == -2 else 3 if w < 1 else 2 if w < 2 else 1
                    self.p(q + w, y - h, WOOD[c])
        if not gone:
            for w in range(-2, 3):
                self.p(x + near(lean) + w, y - high, WOOD[5 if w < 1 else 4])

    def post(self, x, foot):
        """Nobody lights it: a pole, an arm, and a lantern that hangs from it."""
        self.shade(x + 4, foot, 10, 3)
        for h in range(47):
            for w in range(-2, 3):
                self.p(x + w, foot - h, WOOD[0 if abs(w) == 2 else 4 if w == -1 else 3 if w == 0 else 2])
        for m in range(-4, 15):
            for h in range(4):
                self.p(x + m, foot - 43 - h, WOOD[0 if h in (0, 3) or m in (-4, 14) else 4 if h == 2 else 2])
        for m in range(8):                          # the brace under the arm
            for w in range(2):
                self.p(x + 2 + m, foot - 34 - m - w, WOOD[2 - w])
        glass = ['..000..', '.03320.', '0333220', '0100010', '0111110', '0141110', '0111110', '0100010', '0332220', '.00000.']
        for h in range(3):
            self.p(x + 11, foot - 42 + h, WOOD[3])
        for b, line in enumerate(glass):
            for a, ch in enumerate(line):
                if ch != '.':
                    self.p(x + 8 + a, foot - 39 + b, {'0': WOOD[0], '1': STONE['1'], '4': STONE['4']}.get(ch, WOOD[int(ch)]))

    def scarecrow(self, x, foot):
        """It still stands there with its arms out. Its head has sunk on its breast."""
        self.shade(x + 4, foot, 13, 3)

        def box(x0, x1, y0, y1, tone):
            for b in range(y0, y1 + 1):
                for a in range(x0, x1 + 1):
                    self.p(x + a, foot - b, tone(a, b))
        box(-2, 2, 0, 17, lambda a, b: WOOD[0 if abs(a) == 2 else 4 if a == -1 else 3 if a == 0 else 2])
        box(-21, 21, 31, 34, lambda a, b: WOOD[0 if b in (31, 34) or abs(a) == 21 else 4 if b == 33 else 2])
        for b in range(8, 37):                      # an old coat, torn below
            half = 7.5 + (36 - b) * .16 + (.8 if b < 14 else 0)
            for a in range(-12, 13):
                torn = b < 8 + near(5 * mess(a // 3, 4))
                if abs(a) <= half and not torn:
                    self.p(x + a, foot - b, RAGS[0 if abs(a) > half - 1 or b == 36 else 0 if a == 1 and b < 30 else 3 if a < -3 and b > 12 else 2 if a < 2 else 1])
        for side in (-1, 1):                        # its sleeves hang from the bar
            for m in range(8, 19):
                deep = near(6 + 3 * mess(m // 2, side + 2, 5)) - (m > 15)
                for b in range(deep + 1):
                    self.p(x + side * m, foot - 35 + b, RAGS[0 if b in (0, deep) or m == 18 else 3 if b < 3 else 2 if side < 0 else 1])
            for m, b in ((19, 1), (20, 2), (19, 3), (21, 4)):
                self.p(x + side * m, foot - 35 + b, EARTH['5'])                                                                                     # straw
        for b in range(-1, 11):                     # a sack for a head, bowed, and a hat over it
            half = 5.2 * math.sqrt(max(0, 1 - ((b - 4.5) / 6) ** 2))
            for a in range(-6, 7):
                if abs(a - .6) <= half:
                    self.p(x + a + 2, foot - 35 - b, EARTH['0' if abs(a - .6) > half - 1 else '5' if a < -1 and b > 3 else '4' if a < 2 else '2'])
        for a, b in ((-1, 2), (0, 2), (3, 1), (4, 1)):
            self.p(x + a + 2, foot - 35 - b, WOOD[0])
        for b, (l, r) in enumerate(((-9, 10), (-10, 11), (-6, 7), (-5, 6), (-5, 5), (-4, 4), (-2, 3))):
            for a in range(l, r + 1):
                self.p(x + a + 2, foot - 41 - b, WOOD[0 if a in (l, r) or b == 6 or b == 2 else 4 if a < -1 else 3 if a < 2 else 2])


def ground(k):
    """0: the gate is full of the Night, and what light there is comes out of it. 1: at the end, with nothing in it."""
    im = Field().im
    px = im.load()
    if k == 0:
        for y in range(GATE - 3, GATE + 40):
            for x in range(50, 190):
                d = math.hypot((x - 120) / (24 + (y - GATE) * .8), (y - GATE) / 36) + .07 * math.sin(x * .19 + y * .1) + .05 * math.sin(x * .43 - y * .3)
                if d < 1:
                    r, g, b, _ = px[x - X0, y - Y0]
                    much = 1 if d < .45 else .62 if d < .74 else .3
                    px[x - X0, y - Y0] = (near(r * (1 - .1 * much)), near(g * (1 - .13 * much)), min(255, near(b * (1 + .17 * much))), 255)
    for j in range(HIGH):
        for i in range(WIDE):
            x, y = i + X0, j + Y0
            px[i, j] = darker(px[i, j], x, y, side=205, over=68 if y < FAR else 58, first=0)
    im.alpha_composite(gate(k), (-X0, -Y0 - UP))
    for j in range(HIGH):                           # (the Night is a window: whoever shows this puts the stars there)
        for i in range(WIDE):
            if px[i, j][:3] == NIGHT and -20 < i + X0 < 260:
                px[i, j] = (*NIGHT, KEY)
    return im


UP, W, H = 20, 240, 344                             # so far above row 0 the gate's own canvas begins


def gate(k):
    """Black stone, older than the field: two that stand, one that lies on them. It has a sun on it, and that has gone down."""
    cv = Canvas(W, H, 0, H)
    ink = {**{a: STONE[b] for a, b in zip('abcdef', '012345')}, 'n': NIGHT, 'l': PAL['l'], 'm': PAL['m'], 'o': (9, 7, 16), 'P': PAL['P'], 'Q': PAL['Q']}

    def z(pts):
        return [(x, H - UP - y) for x, y in pts]
    parts = []
    if k == 0:
        p = Part(cv, 'mouth', edge='l', crease=False)
        p.fill(z([(94, 90), (92, 60), (95, 34), (97, 18), (143, 18), (146, 36), (148, 62), (146, 90)]), 'n')
        parts.append(p)
        p = Part(cv, 'spill', edge='l', crease=False)
        p.fill(curve(z([(90, 88), (102, 84), (138, 84), (151, 88), (146, 93), (132, 95), (124, 98), (112, 95), (98, 94)]), n=4), 'n')
        parts.append(p)

    def stone(name, whole, lights):
        p = Part(cv, name, edge='o')
        p.fill(z(whole), 'c')
        for ch, pts in lights:
            p.tone(z(pts), ch)
        parts.append(p)
        return p
    left = stone('left', [(69, 92), (72, 64), (70, 40), (76, 14), (95, 13), (98, 38), (95, 62), (98, 92)],
                 [('d', [(66, 94), (70, 62), (67, 40), (74, 10), (84, 10), (80, 40), (83, 62), (79, 94)]), ('e', [(66, 60), (69, 40), (73, 10), (77, 10), (73, 40), (75, 58), (70, 64)]), ('b', [(92, 10), (89, 40), (92, 64), (90, 94), (101, 94), (101, 10)]),
                  ('b', [(79, 94), (83, 80), (91, 76), (91, 94)])])
    right = stone('right', [(143, 92), (146, 62), (142, 38), (145, 13), (164, 14), (170, 42), (167, 66), (172, 92)],
                  [('d', [(140, 94), (143, 62), (139, 38), (142, 10), (150, 10), (148, 38), (152, 64), (149, 94)]), ('e', [(140, 38), (143, 12), (146, 12), (144, 38), (147, 62), (143, 62)]), ('b', [(160, 10), (161, 42), (158, 66), (162, 94), (176, 94), (176, 10)]),
                   ('a', [(166, 40), (163, 66), (168, 94), (176, 94), (176, 40)])])
    for p, lines in ((left, [[(80, 30), (86, 36), (83, 46), (90, 52)], [(74, 70), (81, 74), (80, 84)]]), (right, [[(156, 24), (152, 34), (158, 42)], [(150, 70), (157, 72), (161, 80), (156, 88)]])):
        for ln in lines:
            p.line(z(ln), 'a')
    top = stone('lintel', [(60, 20), (57, 9), (64, 2), (92, 3), (112, -1), (150, 1), (176, 4), (184, 11), (180, 21), (150, 19), (122, 22), (90, 19)],
                [('d', [(54, 12), (56, -4), (190, -4), (188, 8), (150, 7), (112, 6), (90, 10), (66, 9)]), ('e', [(54, 6), (56, -6), (170, -6), (168, 3), (112, 2), (92, 6), (66, 5)]), ('b', [(56, 22), (90, 15), (122, 18), (150, 15), (184, 16), (184, 26), (56, 26)])])
    for ln in ([(134, 0), (131, 7), (136, 12), (132, 21)], [(76, 3), (79, 10), (75, 19)]):
        top.line(z(ln), 'a')
    for m in range(26):                                 # the sun on it is carved, and it hangs down
        a = math.pi * m / 25
        top.dot(108 + 7 * math.cos(a), H - UP - (8 + 5 * math.sin(a)), 'b')
        top.dot(108 + 7 * math.cos(a), H - UP - (9 + 5 * math.sin(a)), 'e')
    for a in (0, .52, 1.05, 1.57, 2.09, 2.62, 3.14):
        for r in (9, 10):
            top.dot(108 + r * math.cos(a), H - UP - (8 + .72 * r * math.sin(a)), 'b')
    for x, y, r in ((64, 92, 5), (76, 95, 3.4), (175, 93, 4.6), (166, 96, 3), (182, 95, 2.6), (99, 94, 2.6)):                                            # what has come off it
        p = Part(cv, 'rubble', edge='o')
        p.fill(z([(x - r * 1.2, y + r * .5), (x - r * .9, y - r * .6), (x + r * .1, y - r), (x + r * 1.1, y - r * .2), (x + r, y + r * .6)]), 'c')
        p.tone(z([(x - r * 1.4, y - r * .1), (x - r * .9, y - r), (x + r * .2, y - r * 1.4), (x + r * .3, y - r * .4), (x - r * .3, y)]), 'e')
        parts.append(p)
    return flat(compose(parts, {**{a: b for a, b in zip('bcdef', 'aabcd')}, 'a': 'o', 'n': 'n', 'l': 'l'}, least=()), ink)
