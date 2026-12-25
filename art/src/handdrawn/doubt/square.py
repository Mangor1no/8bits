"""The square of Wickhaven, as he dreams it, and as it is: 240 x 304, one below the other. In the dream the houses lean in and look (they have two windows and a door, and that is a face), and light and
shadow are painted on the cobbles in wedges, as on the sets of Dr. Caligari. Of the hero's statue one sees the boots only: it is too big to be seen whole, by him. Before it stands a table laid for a
birthday, with five chairs that nobody sits on."""
import math
import random

from PIL import Image, ImageDraw

W, H = 240, 304                                     # the arena
BACK, NEAR = 54, 82                                 # where the houses at the back and the ones at the sides stand
MIDDLE = 120, 44                                    # what the cobbles go round
CHAIRS = 72, 96, 120, 144, 168                      # behind the table
EYES = [(17, 33, -1), (39, 36, -1), (176, 38, 1), (201, 36, 1), (223, 33, 1)]                  # the windows that will open: where their middles are, and which way they lean

DREAM = dict(joint=(27, 25, 51), stone=[(32, 30, 58), (38, 36, 68), (46, 43, 79), (56, 52, 93), (69, 64, 111), (86, 80, 131)], shade=(17, 15, 34), wall=[(30, 27, 57), (43, 39, 76), (56, 51, 96), (72, 66, 118)], beam=[(13, 11, 27), (20, 17, 37)],
             roof=[(17, 14, 33), (34, 26, 54), (48, 36, 70), (62, 47, 84)], pane=[(9, 8, 20), (15, 14, 32)], bar=(74, 68, 114), door=[(12, 10, 24), (24, 19, 39)], plinth=[(28, 27, 53), (43, 41, 73), (59, 57, 94), (79, 77, 118), (106, 104, 148)], brass=(112, 102, 132),
             wood=[(22, 18, 36), (38, 30, 52), (56, 45, 70)], step=[(30, 28, 54), (48, 45, 78)], rope=(70, 64, 104), flag=[(74, 40, 66), (52, 56, 98), (88, 76, 104), (46, 72, 88)], ink=(196, 190, 220))
DAWN = dict(joint=(62, 50, 70), stone=[(82, 66, 84), (94, 76, 92), (108, 88, 102), (124, 102, 112), (144, 120, 124), (170, 144, 138)], shade=(46, 36, 58), wall=[(112, 82, 84), (156, 118, 104), (194, 154, 124), (222, 186, 146)], beam=[(66, 42, 48), (98, 62, 56)],
            roof=[(82, 40, 52), (120, 58, 58), (156, 80, 66), (188, 108, 78)], pane=[(236, 160, 78), (255, 216, 128)], bar=(120, 72, 58), door=[(78, 48, 50), (124, 78, 62)], plinth=[(82, 74, 92), (112, 102, 114), (142, 130, 136), (174, 160, 156), (206, 192, 176)], brass=(232, 184, 96),
            wood=[(72, 44, 46), (112, 70, 58), (156, 104, 74)], step=[(96, 80, 94), (150, 128, 130)], rope=(122, 86, 76), flag=[(206, 72, 66), (84, 128, 186), (238, 190, 92), (92, 160, 132)], ink=(255, 250, 232))


def mess(*n):
    """A number from 0 to 1 that is always the same for the same place."""
    h = 2166136261
    for q in n:
        h = ((h ^ (int(q) & 0xffff)) * 16777619) & 0xffffffff
        h ^= h >> 13
    return (h % 9973) / 9973


# ---- the cobbles
WEDGES = [(-172, -158, 190), (-146, -139, 150), (-121, -104, 230), (-90, -84, 170), (-71, -52, 210), (-37, -31, 140), (-22, -6, 200)]                  # painted light: from which side to which, and how far


def stone_at(x, y):
    """Which stone lies there: (its ring, its number in it), its middle, and how far that place is from its edges."""
    u, v = x + .5 - MIDDLE[0], (y + .5 - MIDDLE[1]) / .64
    r, a = math.hypot(u, v), math.atan2(v, u)
    ring = int(r / 9)
    n = max(6, int(TAU * (ring + .5) * 9 / 11.5))
    p = (a / TAU + .5) * n + .5 * (ring % 2) + .23 * math.sin(ring * 1.7)
    i = math.floor(p)
    mid = (i + .5 - .5 * (ring % 2) - .23 * math.sin(ring * 1.7)) / n - .5
    far = (ring + .5) * 9
    return (ring, i % n), (MIDDLE[0] + far * math.cos(TAU * mid), MIDDLE[1] + .64 * far * math.sin(TAU * mid)), (r - ring * 9, (p - i) * TAU * r / n, 9, TAU * r / n)


TAU = math.tau


def lit(x, y, end):
    """How light a stone is that lies there, 0 to 5."""
    u, v = x - MIDDLE[0], (y - MIDDLE[1]) / .64
    r, a = math.hypot(u, v), -math.degrees(math.atan2(v, u))
    edge = max(abs(x - 120) / 120, (y - 175) / 129 if y > 175 else 0)
    if end:
        return 2.2 + 1.5 * math.exp(-((x - 120) / 74) ** 2 - ((y - 104) / 46) ** 2) + sum(.9 * math.exp(-((x - q) / 24) ** 2 - ((y - 96) / 26) ** 2) for q in (28, 212)) - 1.5 * max(0, edge - .55) / .45
    return 1.6 + .5 * math.exp(-(r / 120) ** 2) - 2.0 * max(0, edge - .5) / .5


def painted(x, y):
    """How much of the painted light lies on a place of the ground: its edges are ruled, and they don't care for the stones."""
    u, v = x + .5 - MIDDLE[0], (y + .5 - MIDDLE[1]) / .64
    r, a = math.hypot(u, v), -math.degrees(math.atan2(v, u))
    return next((1 + (r < .55 * far) for p, q, far in WEDGES if p + r * .012 < a < q - r * .006 and r < far + (a - p) * 2.2), 0)


def cobbles(px, C, end):
    known = {}
    for y in range(BACK - 6, H):
        for x in range(W):
            at, (mx, my), (d, e, deep, long) = stone_at(x, y)
            if at not in known:
                known[at] = max(0, min(5, round(lit(mx, my, end) + .95 * (mess(*at, 7) - .5))))
            k = known[at] if end else min(5, known[at] + painted(x, y))
            if d < 1.15 or e < 1.1:
                px[x, y] = C['stone'][0] if not end and k > 2 else C['joint'] if k > 0 else C['shade']
                continue
            if d > deep - 1.5 or e > long - 1.4:                                              # its lower edge lies in its own shadow, its upper one is worn
                k = max(0, k - 1)
            elif d < 2.6 and e < long * .62 and mess(*at, 3) > .35:
                k = min(5, k + 1)
            px[x, y] = C['stone'][k]


# ---- the houses. A place on one: how far along its front (0 to 1), and how high (px)
class House:
    def __init__(self, x0, x1, foot, tall, lean, spread=.10, bow=0.0):
        self.x0, self.x1, self.foot, self.tall, self.lean, self.spread, self.bow = x0, x1, foot, tall, lean, spread, bow

    def at(self, u, v, warp):
        k = v / 60
        wide = self.x1 - self.x0
        return (self.x0 + wide * (u + warp * self.spread * k * (u - .5) * 2) + warp * self.lean * k ** 1.25 + warp * self.bow * math.sin(math.pi * min(1, k)), self.foot - v + warp * 5 * (u - .5) * k * (1 if self.lean > 0 else -1))

    def quad(self, d, u0, v0, u1, v1, warp, fill, skew=0.0):
        pts = [self.at(u0, v0, warp), self.at(u1, v0, warp), self.at(u1 + skew * warp, v1, warp), self.at(u0 + skew * warp, v1, warp)]
        d.polygon([(round(x), round(y)) for x, y in pts], fill=fill)
        return pts

    def beam(self, d, u0, v0, u1, v1, warp, fill, wide=2):
        d.line([tuple(map(round, self.at(u0, v0, warp))), tuple(map(round, self.at(u1, v1, warp)))], fill=fill, width=wide)


HOUSES = {'back left': House(46, 93, BACK, 60, 9, .12, -2), 'back right': House(147, 194, BACK, 60, -8, .10, 3), 'left': House(-6, 55, NEAR, 88, 13, .08, -3), 'right': House(185, 246, NEAR, 88, -12, .08, 3)}


def house(d, name, C, warp, eyes):
    h = HOUSES[name]
    near = name in ('left', 'right')
    wall, beam = C['wall'], C['beam']
    lefty = 'left' in name                          # the light comes from the upper left: the fronts on the right have it
    k = 1 if lefty else 2
    h.quad(d, 0, 0, 1, h.tall, warp, wall[k])
    inner = (.80, 1) if lefty else (0, .2)          # the edge that turns to the middle is darker
    h.quad(d, inner[0], 0, inner[1], h.tall, warp, wall[max(0, k - 1)])
    h.quad(d, 0, 0, 1, 5, warp, C['step'][0])                                                  # its plinth of field stones
    for u in (0, 1):
        h.beam(d, u, 0, u, h.tall, warp, beam[1], 3)
    floor = 40 if near else 33
    for v in (6, floor, floor + 4, h.tall - 6):
        h.beam(d, 0, v, 1, v, warp, beam[1 if v != floor + 4 else 0], 2)
    for u0, v0, u1, v1 in ((.02, 6, .20, floor), (.98, 6, .80, floor), (.02, floor + 4, .16, floor + 26), (.98, floor + 4, .84, floor + 26)):
        h.beam(d, u0, v0, u1, v1, warp, beam[1], 2)
    if near:                                        # a door between and under the two windows: it is a mouth
        u0, u1 = .36, .64
        h.quad(d, u0 - .05, 0, u1 + .05, 30, warp, beam[0])
        h.quad(d, u0, 0, u1, 27, warp, C['door'][1])
        h.quad(d, u0, 0, u0 + .09, 27, warp, C['door'][0])
        for v in (9, 18):
            h.beam(d, u0, v, u1, v, warp, C['door'][0], 1)
        q = h.at(u1 - .06, 12, warp)
        d.rectangle([round(q[0]), round(q[1]), round(q[0]) + 1, round(q[1]) + 1], fill=C['brass'])
        x0, x1 = (round(h.at(u, 0, warp)[0]) for u in (u0 - .08, u1 + .08))
        d.rectangle([x0, h.foot, x1, h.foot + 2], fill=C['step'][1])
        d.rectangle([x0 + 1, h.foot + 3, x1 + 1, h.foot + 4], fill=C['step'][0])
    # its roof hangs over the top of the picture's edge
    lip = h.tall - 6
    for i in range(3):
        a, b = (h.at(-.10, lip + 5 * i, warp), h.at(1.10, lip + 5 * i, warp))
        d.polygon([tuple(map(round, a)), tuple(map(round, b)), (round(b[0]), round(b[1]) - 6), (round(a[0]), round(a[1]) - 6)], fill=C['roof'][2 - min(1, i) + (0 if lefty else 1) * (i == 0)])
        d.line([tuple(map(round, a)), tuple(map(round, b))], fill=C['roof'][0], width=1)


def pane(px, x, y, lean, C, warp, wide=9, high=13):
    """A window with four panes; it leans with its house."""
    for j in range(-1, high + 1):
        s = round(warp * lean * (high / 2 - j) * -.22)
        for i in range(-1, wide + 1):
            X, Y = x - wide // 2 + i + s, y - high // 2 + j
            if not (0 <= X < W and 0 <= Y < H):
                continue
            if i in (-1, wide) or j in (-1, high):
                px[X, Y] = C['beam'][0]
            elif i == wide // 2 or j == high // 2 - 1:
                px[X, Y] = C['bar']
            else:
                px[X, Y] = C['pane'][1 if (i + j < (wide + high) * .42) else 0]
    s = round(warp * lean * (high / 2 - high - 1) * -.22)
    for i in range(-2, wide + 2):                   # its sill
        X, Y = x - wide // 2 + i + s, y - high // 2 + high + 1
        if 0 <= X < W and 0 <= Y < H:
            px[X, Y] = C['step'][1]


# ---- the table's chairs, the plinth, the paper flags
CHAIR = ['.oo......oo.', 'obbo....obbo', 'obcoooooobco', 'obcccccccbco', 'obaaaaaaabao', 'obo......obo', 'obcoooooobco', 'obcccccccbco', 'obaaaaaaabao', 'obo......obo', 'obo......obo', 'obo......obo', 'obo......obo']


def chair(px, x, y, C, tilt=0):
    ink = {'o': C['shade'], 'a': C['wood'][0], 'b': C['wood'][1], 'c': C['wood'][2]}
    for j, row in enumerate(CHAIR):
        s = round(tilt * (len(CHAIR) - j) / 9)
        for i, ch in enumerate(row):
            if ch in ink and 0 <= y - len(CHAIR) + j < H:
                px[x - 6 + i + s, y - len(CHAIR) + j] = ink[ch]


def plinth(d, px, C, warp):
    """Two steps and a block, and the plate with his name on it."""
    p = C['plinth']
    d.polygon([(86, 56), (154, 56), (154, 61), (86, 61)], fill=p[1])
    d.line([(86, 56), (154, 56)], fill=p[3])
    d.polygon([(91, 47), (149, 47), (149, 56), (91, 56)], fill=p[2])
    d.line([(91, 47), (149, 47)], fill=p[4])
    d.rectangle([140, 48, 149, 55], fill=p[1])
    d.polygon([(96, 34), (144, 34), (144, 47), (96, 47)], fill=p[2])
    d.rectangle([135, 35, 144, 46], fill=p[1])
    d.polygon([(99, 25), (141, 25), (144, 34), (96, 34)], fill=p[3])
    d.line([(96, 34), (144, 34)], fill=p[4])
    d.line([(99, 25), (141, 25)], fill=p[2])
    for x, y in ((104, 28), (113, 31), (127, 27), (136, 30)):
        px[x, y] = p[2]
    d.rectangle([107, 37, 133, 44], fill=C['brass'])
    d.rectangle([108, 38, 132, 43], fill=p[0])
    NAME = {'A': ['.#.', '#.#', '###', '#.#'], 'L': ['#..', '#..', '#..', '###'], 'D': ['##.', '#.#', '#.#', '##.'], 'R': ['##.', '#.#', '##.', '#.#'], 'I': ['#', '#', '#', '#'], 'C': ['.##', '#..', '#..', '.##']}
    x = 110
    for ch in 'ALDRIC':
        for j, row in enumerate(NAME[ch]):
            for i, c in enumerate(row):
                if c == '#':
                    px[x + i, 39 + j] = C['brass']
        x += len(NAME[ch][0]) + 1


SAYS = 'HAPPY 16TH, LIO!'
LETTERS = {'H': ['#..#', '#..#', '####', '#..#', '#..#'], 'A': ['.##.', '#..#', '####', '#..#', '#..#'], 'P': ['###.', '#..#', '###.', '#...', '#...'], 'Y': ['#..#', '#..#', '.##.', '.##.', '.##.'], '1': ['.#..', '##..', '.#..', '.#..', '###.'], '6': ['.##.', '#...', '###.', '#..#', '.##.'],
           'T': ['####', '.##.', '.##.', '.##.', '.##.'], 'L': ['#...', '#...', '#...', '#...', '####'], 'I': ['.##.', '.##.', '.##.', '.##.', '.##.'], 'O': ['.##.', '#..#', '#..#', '#..#', '.##.'], '!': ['.##.', '.##.', '.##.', '....', '.##.'], ',': ['....', '....', '.##.', '.##.', '.#..']}


def flags(im, d, C, warp):
    """A letter on each, painted by himself: the second one is upside down. In the dream two of them have come off at a corner."""
    px = im.load()
    n = len(SAYS)
    line = lambda x: 5 + 15 * (1 - ((x - 120) / 84) ** 2) - warp * 3 * math.sin((x - 40) / 21)
    for x in range(28, 213):
        y = round(line(x))
        if 0 <= y < H:
            px[x, y] = (*C['rope'], 255)
    for i, ch in enumerate(SAYS):
        x = 38 + i * 10.6
        if ch == ' ':
            continue
        y = round(line(x + 4)) + 1
        hang = warp and i in (4, 11)                # these hang by one corner
        paper = C['flag'][i % 4]
        dark = tuple(round(c * .72) for c in paper)
        glyph = LETTERS[ch][::-1] if i == 1 else LETTERS[ch]
        c, s = (.62, .78) if hang else (1, 0)
        for Y in range(max(0, y - 2), min(im.height, y + 16)):
            for X in range(round(x) - 10, round(x) + 14):
                a, b = X + .5 - round(x), Y + .5 - y
                k, j = math.floor(a * c + b * s), math.floor(b * c - a * s)                    # (it hangs by its left corner)
                if not (0 <= k < 9 and 0 <= j < 11) or j > 7 and abs(k - 4) < j - 7:           # a notch in its lower edge
                    continue
                letter = 0 <= k - 2 < 4 and 0 <= j - 2 < 5 and glyph[j - 2][k - 2] == '#'
                px[X, Y] = (*(C['ink'] if letter else dark if k == 8 or j == 0 else paper), 255)


def shadow(px, C, end):
    """What the houses and the plinth throw on the ground."""
    for y in range(BACK - 2, 118):
        for x in range(W):
            side = x < 56 or x > 184
            foot = NEAR + 4 if side else 61 if 84 < x < 156 else BACK
            long = (9 if end else 15) + (0 if end else 7 * math.sin(x / 9.0) * (1 if side else .6))
            if foot <= y < foot + long:
                c = px[x, y]
                px[x, y] = tuple(round(a * .62 + b * .38) for a, b in zip(c, C['shade']))


def square(end):
    C, warp = (DAWN, 0.0) if end else (DREAM, 1.0)
    im = Image.new('RGB', (W, H), C['shade'])
    px, d = im.load(), ImageDraw.Draw(im)
    cobbles(px, C, end)
    shadow(px, C, end)
    d.rectangle([84, 0, 156, BACK - 2], fill=C['shade'])                                      # the lane behind the statue
    for name in ('back left', 'back right', 'left', 'right'):
        house(d, name, C, warp, EYES)
    for x, y, lean in EYES:
        pane(px, x, y, lean, C, warp)
    pane(px, 64, 38, -1, C, warp)
    plinth(d, px, C, warp)
    for i, x in enumerate(CHAIRS):
        chair(px, x, 70, C, 0 if end else (-1.5, .6, 0, 1.2, -1)[i])
    if end:                                         # paper bits on the ground
        rnd = random.Random(16)
        for _ in range(70):
            x, y = rnd.randrange(8, 232), rnd.randrange(100, 296)
            c = C['flag'][rnd.randrange(4)]
            for i in range(rnd.choice((1, 2, 2))):
                px[x + i, y] = c
    return im


def banner(k):
    """It hangs before the statue, so it is a picture of its own: the uppermost 40 rows."""
    im = Image.new('RGBA', (W, 40))
    flags(im, ImageDraw.Draw(im), DAWN if k else DREAM, 0.0 if k else 1.0)
    return im


def ground():
    im = Image.new('RGBA', (W, 2 * H))
    for k in range(2):
        im.paste(square(bool(k)).convert('RGBA'), (0, k * H))
    return im
