"""The square of Wickhaven, as he dreams it, and as it is: 800 x 400 (lib/wide.py), one below the other. In the dream the houses lean in and look (they have two windows and a door, and that is a face), and
light and shadow are painted on the cobbles in wedges, as on the sets of Dr. Caligari. Of the hero's statue one sees the legs only: it is too big to be seen whole, by him. Before it stands a table laid for a
birthday, with five chairs that nobody sits on. Places are given in the fight's measures; X0, Y0 is where the picture begins."""
import math
import random

from PIL import Image, ImageDraw

from lib.wide import HIGH, WIDE, X0, Y0, into_night

BACK, NEAR, FAR_ = 54, 82, 66                       # where the houses at the back stand, the ones beside the table, and those further out
MIDDLE = 120, 44                                    # what the cobbles go round
CHAIRS = 72, 96, 120, 144, 168                      # behind the table
# the windows that will open: where their middles are, and which way they lean
EYES = [(17, 33, -1), (39, 36, -1), (64, 38, -1), (176, 38, 1), (201, 36, 1), (223, 33, 1), (-54, 18, -1), (-28, 20, -1), (268, 20, 1), (294, 18, 1)]

DREAM = dict(joint=(27, 25, 51), stone=[(32, 30, 58), (38, 36, 68), (46, 43, 79), (56, 52, 93), (69, 64, 111), (86, 80, 131)], shade=(17, 15, 34), wall=[(30, 27, 57), (43, 39, 76), (56, 51, 96), (72, 66, 118)], beam=[(13, 11, 27), (20, 17, 37)],
             roof=[(17, 14, 33), (34, 26, 54), (48, 36, 70), (62, 47, 84)], pane=[(9, 8, 20), (15, 14, 32)], bar=(74, 68, 114), door=[(12, 10, 24), (24, 19, 39)], plinth=[(28, 27, 53), (43, 41, 73), (59, 57, 94), (79, 77, 118), (106, 104, 148)], brass=(112, 102, 132),
             wood=[(22, 18, 36), (38, 30, 52), (56, 45, 70)], step=[(30, 28, 54), (48, 45, 78)], rope=(70, 64, 104), flag=[(74, 40, 66), (52, 56, 98), (88, 76, 104), (46, 72, 88)], ink=(196, 190, 220), iron=[(12, 10, 24), (38, 34, 64)], lamp=[(30, 28, 54), (52, 48, 84)])
DAWN = dict(joint=(62, 50, 70), stone=[(82, 66, 84), (94, 76, 92), (108, 88, 102), (124, 102, 112), (144, 120, 124), (170, 144, 138)], shade=(46, 36, 58), wall=[(112, 82, 84), (156, 118, 104), (194, 154, 124), (222, 186, 146)], beam=[(66, 42, 48), (98, 62, 56)],
            roof=[(82, 40, 52), (120, 58, 58), (156, 80, 66), (188, 108, 78)], pane=[(236, 160, 78), (255, 216, 128)], bar=(120, 72, 58), door=[(78, 48, 50), (124, 78, 62)], plinth=[(82, 74, 92), (112, 102, 114), (142, 130, 136), (174, 160, 156), (206, 192, 176)], brass=(232, 184, 96),
            wood=[(72, 44, 46), (112, 70, 58), (156, 104, 74)], step=[(96, 80, 94), (150, 128, 130)], rope=(122, 86, 76), flag=[(206, 72, 66), (84, 128, 186), (238, 190, 92), (92, 160, 132)], ink=(255, 250, 232), iron=[(52, 40, 54), (110, 88, 92)], lamp=[(236, 160, 78), (255, 216, 128)])
TAU = math.tau


def mess(*n):
    """A number from 0 to 1 that is always the same for the same place."""
    h = 2166136261
    for q in n:
        h = ((h ^ (int(q) & 0xffff)) * 16777619) & 0xffffffff
        h ^= h >> 13
    return (h % 9973) / 9973


class Sheet:
    """A picture that is drawn in the fight's measures."""

    def __init__(self, high=HIGH, fill=(0, 0, 0, 0)):
        self.im = Image.new('RGBA', (WIDE, high), fill)
        self.px, self.d = self.im.load(), ImageDraw.Draw(self.im)

    def put(self, x, y, c):
        if 0 <= x - X0 < self.im.width and 0 <= y - Y0 < self.im.height:
            self.px[x - X0, y - Y0] = (*c[:3], 255)

    def get(self, x, y):
        return self.px[x - X0, y - Y0]

    def polygon(self, pts, c):
        self.d.polygon([(round(x) - X0, round(y) - Y0) for x, y in pts], fill=(*c, 255))

    def line(self, pts, c, wide=1):
        self.d.line([(round(x) - X0, round(y) - Y0) for x, y in pts], fill=(*c, 255), width=wide)

    def box(self, x0, y0, x1, y1, c):
        self.d.rectangle([x0 - X0, y0 - Y0, x1 - X0, y1 - Y0], fill=(*c, 255))


# ---- the cobbles
WEDGES = [(-177, -169, 330), (-161, -150, 380), (-139, -131, 230), (-117, -101, 250), (-88, -82, 190), (-69, -51, 240), (-41, -34, 300), (-26, -13, 380), (-7, -1, 300)]                  # painted light: from which side to which, and how far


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


def lit(x, y, end):
    """How light a stone is that lies there, 0 to 5."""
    u, v = x - MIDDLE[0], (y - MIDDLE[1]) / .64
    r = math.hypot(u, v)
    edge = max(abs(x - 120) / 520, (y - 175) / 135 if y > 175 else 0)                          # (it goes on to both sides: only before us it grows darker)
    if end:
        return 2.2 + 1.5 * math.exp(-((x - 120) / 90) ** 2 - ((y - 104) / 46) ** 2) + sum(.9 * math.exp(-((x - q) / 24) ** 2 - ((y - 96) / 26) ** 2) for q in (-41, 28, 212, 281)) - 1.3 * max(0, min(1, edge) - .6) / .4
    return 1.6 + .5 * math.exp(-(r / 150) ** 2) - 1.5 * max(0, min(1, edge) - .55) / .45


def painted(x, y):
    """How much of the painted light lies on a place of the ground: its edges are ruled, and they don't care for the stones."""
    u, v = x + .5 - MIDDLE[0], (y + .5 - MIDDLE[1]) / .64
    r, a = math.hypot(u, v), -math.degrees(math.atan2(v, u))
    return next((1 + (r < .55 * far) for p, q, far in WEDGES if p + r * .008 < a < q - r * .004 and r < far + (a - p) * 2.2), 0)


def cobbles(s, C, end):
    known = {}
    for y in range(BACK - 6, Y0 + HIGH):
        for x in range(X0, X0 + WIDE):
            at, (mx, my), (d, e, deep, long) = stone_at(x, y)
            if at not in known:
                known[at] = max(0, min(5, round(lit(mx, my, end) + .95 * (mess(*at, 7) - .5))))
            k = known[at] if end else min(5, known[at] + painted(x, y))
            if d < 1.15 or e < 1.1:
                s.put(x, y, C['stone'][0] if not end and k > 2 else C['joint'] if k > 0 else C['shade'])
                continue
            if d > deep - 1.5 or e > long - 1.4:                                              # its lower edge lies in its own shadow, its upper one is worn
                k = max(0, k - 1)
            elif d < 2.6 and e < long * .62 and mess(*at, 3) > .35:
                k = min(5, k + 1)
            s.put(x, y, C['stone'][k])


# ---- the houses. A place on one: how far along its front (0 to 1), and how high (px)
class House:
    def __init__(self, x0, x1, foot, tall, lean, spread=.10, bow=0.0, kind='house', sill=33):
        self.x0, self.x1, self.foot, self.tall, self.lean, self.spread, self.bow, self.kind, self.sill = x0, x1, foot, tall, lean, spread, bow, kind, sill

    def at(self, u, v, warp):
        k = v / 60
        wide = self.x1 - self.x0
        return (self.x0 + wide * (u + warp * self.spread * k * (u - .5) * 2) + warp * self.lean * k ** 1.25 + warp * self.bow * math.sin(math.pi * min(1, k)), self.foot - v + warp * 5 * (u - .5) * k * (1 if self.lean > 0 else -1))

    def quad(self, s, u0, v0, u1, v1, warp, fill):
        s.polygon([self.at(u0, v0, warp), self.at(u1, v0, warp), self.at(u1, v1, warp), self.at(u0, v1, warp)], fill)

    def beam(self, s, u0, v0, u1, v1, warp, fill, wide=2):
        s.line([self.at(u0, v0, warp), self.at(u1, v1, warp)], fill, wide)


# from the back to the front
HOUSES = {'back left': House(46, 93, BACK, 60, 9, .12, -2, 'back'), 'back right': House(147, 194, BACK, 60, -8, .10, 3, 'back'),
          'left 4': House(-292, -219, FAR_, 78, 9, .06, 2), 'left 3': House(-214, -146, FAR_, 92, 12, .08, -3, 'shop'), 'left 2': House(-141, -78, FAR_, 74, 10, .09, 2), 'left 1': House(-73, -10, FAR_, 84, 13, .08, -2),
          'right 4': House(459, 532, FAR_, 88, -9, .06, -2), 'right 3': House(386, 454, FAR_, 76, -12, .08, 3), 'right 2': House(318, 381, FAR_, 90, -10, .09, -2, 'shop'), 'right 1': House(250, 313, FAR_, 84, -13, .08, 2),
          'left': House(-6, 55, NEAR, 88, 13, .08, -3), 'right': House(185, 246, NEAR, 88, -12, .08, 3)}


def house(s, name, C, warp):
    h = HOUSES[name]
    near = h.kind != 'back'
    wall, beam = C['wall'], C['beam']
    lefty = 'left' in name                          # the light comes from the upper left: the fronts on the right have it
    k = 1 if lefty else 2
    h.quad(s, 0, 0, 1, h.tall, warp, wall[k])
    inner = (.80, 1) if lefty else (0, .2)          # the edge that turns to the middle is darker
    h.quad(s, inner[0], 0, inner[1], h.tall, warp, wall[max(0, k - 1)])
    h.quad(s, 0, 0, 1, 5, warp, C['step'][0])                                                  # its plinth of field stones
    for u in (0, 1):
        h.beam(s, u, 0, u, h.tall, warp, beam[1], 3)
    floor = 40 if near else 33
    for v in (6, floor, floor + 4, h.tall - 6):
        h.beam(s, 0, v, 1, v, warp, beam[1 if v != floor + 4 else 0], 2)
    for u0, v0, u1, v1 in ((.02, 6, .20, floor), (.98, 6, .80, floor), (.02, floor + 4, .16, floor + 26), (.98, floor + 4, .84, floor + 26)):
        h.beam(s, u0, v0, u1, v1, warp, beam[1], 2)
    if near:                                        # a door between and under the two windows: it is a mouth
        u0, u1 = (.36, .64) if h.kind == 'house' else (.10, .34)
        h.quad(s, u0 - .05, 0, u1 + .05, 30, warp, beam[0])
        h.quad(s, u0, 0, u1, 27, warp, C['door'][1])
        h.quad(s, u0, 0, u0 + .09, 27, warp, C['door'][0])
        for v in (9, 18):
            h.beam(s, u0, v, u1, v, warp, C['door'][0], 1)
        q = h.at(u1 - .06, 12, warp)
        s.box(round(q[0]), round(q[1]), round(q[0]) + 1, round(q[1]) + 1, C['brass'])
        x0, x1 = (round(h.at(u, 0, warp)[0]) for u in (u0 - .08, u1 + .08))
        s.box(x0, h.foot, x1, h.foot + 2, C['step'][1])
        s.box(x0 + 1, h.foot + 3, x1 + 1, h.foot + 4, C['step'][0])
        if h.kind == 'shop':                        # a window with a cloth over it, in stripes
            h.quad(s, .44, 8, .92, 25, warp, beam[0])
            h.quad(s, .47, 10, .89, 24, warp, C['pane'][1])
            for u in (.61, .75):
                h.beam(s, u, 9, u, 24, warp, C['bar'], 1)
            for n in range(7):
                a, b = .41 + n * .078, .41 + (n + 1) * .078
                h.quad(s, a - .01, 21 + (n % 2), b - .01, 32, warp, C['flag'][0] if n % 2 else C['ink'] if not warp else C['rope'])
    lip = h.tall - 6                                # its roof, row by row, till the picture ends
    n = 0
    while lip + 5 * n < 150:
        narrow = .10 - .012 * n
        a, b = h.at(-narrow, lip + 5 * n, warp), h.at(1 + narrow, lip + 5 * n, warp)
        if min(a[1], b[1]) < Y0 - 8 or b[0] - a[0] < 4:
            break
        tone = C['roof'][min(3, (1 if lefty else 2) + (n == 0))]
        s.polygon([a, b, (b[0], b[1] - 6), (a[0], a[1] - 6)], tone)
        s.line([a, b], C['roof'][0], 1)
        wide = b[0] - a[0]
        for i in range(int(wide / 6) + 1):          # its tiles
            t = (i * 6 + 3 * (n % 2)) / max(1, wide)
            if t < 1 and mess(i, n, round(h.x0)) < .7:
                x, y = a[0] + wide * t, a[1] + (b[1] - a[1]) * t
                s.line([(x, y - 1), (x, y - 4)], C['roof'][0] if mess(i, n, 4) < .6 else C['roof'][min(3, C['roof'].index(tone) + 1)], 1)
        n += 1
    if near and h.kind == 'house' and name != 'left 1':                                       # a chimney
        u = .24 if lefty else .72
        x, y = h.at(u, lip + 16, warp)
        s.box(round(x) - 4, round(y) - 22, round(x) + 4, round(y), C['plinth'][1])
        s.box(round(x) - 4, round(y) - 22, round(x) - 3, round(y), C['plinth'][2])
        s.box(round(x) - 5, round(y) - 25, round(x) + 5, round(y) - 22, C['plinth'][2])


def pane(s, x, y, lean, C, warp, wide=9, high=13):
    """A window with four panes; it leans with its house."""
    for j in range(-1, high + 1):
        t = round(warp * lean * (high / 2 - j) * -.22)
        for i in range(-1, wide + 1):
            at = x - wide // 2 + i + t, y - high // 2 + j
            if i in (-1, wide) or j in (-1, high):
                s.put(*at, C['beam'][0])
            elif i == wide // 2 or j == high // 2 - 1:
                s.put(*at, C['bar'])
            else:
                s.put(*at, C['pane'][1 if (i + j < (wide + high) * .42) else 0])
    t = round(warp * lean * (high / 2 - high - 1) * -.22)
    for i in range(-2, wide + 2):                   # its sill
        s.put(x - wide // 2 + i + t, y - high // 2 + high + 1, C['step'][1])


# ---- the table's chairs, the plinth, the paper flags
CHAIR = ['.oo......oo.', 'obbo....obbo', 'obcoooooobco', 'obcccccccbco', 'obaaaaaaabao', 'obo......obo', 'obcoooooobco', 'obcccccccbco', 'obaaaaaaabao', 'obo......obo', 'obo......obo', 'obo......obo', 'obo......obo']


def chair(s, x, y, C, tilt=0):
    ink = {'o': C['shade'], 'a': C['wood'][0], 'b': C['wood'][1], 'c': C['wood'][2]}
    for j, row in enumerate(CHAIR):
        t = round(tilt * (len(CHAIR) - j) / 9)
        for i, ch in enumerate(row):
            if ch in ink:
                s.put(x - 6 + i + t, y - len(CHAIR) + j, ink[ch])


def plinth(s, C):
    """Two steps and a block, and the plate with his name on it."""
    p = C['plinth']
    s.polygon([(86, 56), (154, 56), (154, 61), (86, 61)], p[1])
    s.line([(86, 56), (154, 56)], p[3])
    s.polygon([(91, 47), (149, 47), (149, 56), (91, 56)], p[2])
    s.line([(91, 47), (149, 47)], p[4])
    s.box(140, 48, 149, 55, p[1])
    s.polygon([(96, 34), (144, 34), (144, 47), (96, 47)], p[2])
    s.box(135, 35, 144, 46, p[1])
    s.polygon([(99, 25), (141, 25), (144, 34), (96, 34)], p[3])
    s.line([(96, 34), (144, 34)], p[4])
    s.line([(99, 25), (141, 25)], p[2])
    for x, y in ((104, 28), (113, 31), (127, 27), (136, 30)):
        s.put(x, y, p[2])
    s.box(107, 37, 133, 44, C['brass'])
    s.box(108, 38, 132, 43, p[0])
    NAME = {'A': ['.#.', '#.#', '###', '#.#'], 'L': ['#..', '#..', '#..', '###'], 'D': ['##.', '#.#', '#.#', '##.'], 'R': ['##.', '#.#', '##.', '#.#'], 'I': ['#', '#', '#', '#'], 'C': ['.##', '#..', '#..', '.##']}
    x = 110
    for ch in 'ALDRIC':
        for j, row in enumerate(NAME[ch]):
            for i, c in enumerate(row):
                if c == '#':
                    s.put(x + i, 39 + j, C['brass'])
        x += len(NAME[ch][0]) + 1


def lantern(s, x, foot, C, lean):
    """A lamp between two houses: nobody has lit it, in the dream."""
    for y in range(foot - 58, foot + 1):
        t = round(lean * ((foot - y) / 58) ** 2 * 7)
        for i in range(2):
            s.put(x + i + t, y, C['iron'][1 - i])
        if y > foot - 4:
            for i in (-1, 2):
                s.put(x + i + t, y, C['iron'][0])
    x += round(lean * 7)
    top = foot - 58
    for j, row in enumerate(['....oo....', '...oooo...', '..oooooo..', '.oooooooo.', '..o1221o..', '..o1221o..', '..o1221o..', '..o1121o..', '...o11o...', '...oooo...', '....oo....']):
        for i, ch in enumerate(row):
            if ch != '.':
                s.put(x - 4 + i, top - 10 + j, C['iron'][0] if ch == 'o' else C['lamp'][int(ch) - 1])


SAYS = 'HAPPY 16TH, LIO!'
LETTERS = {'H': ['#..#', '#..#', '####', '#..#', '#..#'], 'A': ['.##.', '#..#', '####', '#..#', '#..#'], 'P': ['###.', '#..#', '###.', '#...', '#...'], 'Y': ['#..#', '#..#', '.##.', '.##.', '.##.'], '1': ['.#..', '##..', '.#..', '.#..', '###.'], '6': ['.##.', '#...', '###.', '#..#', '.##.'],
           'T': ['####', '.##.', '.##.', '.##.', '.##.'], 'L': ['#...', '#...', '#...', '#...', '####'], 'I': ['.##.', '.##.', '.##.', '.##.', '.##.'], 'O': ['.##.', '#..#', '#..#', '#..#', '.##.'], '!': ['.##.', '.##.', '.##.', '....', '.##.'], ',': ['....', '....', '.##.', '.##.', '.#..']}
ROPES = [(-150, -4, -60, -8, 13), (-60, -8, 28, 5, 12), (212, 5, 300, -9, 13), (300, -9, 392, -4, 12), (-236, -10, -150, -4, 12), (392, -4, 476, -12, 12)]                  # and more of them, from house to house: from where, to where, how far they sag


def flags(s, C, warp):
    """A letter on each, painted by himself: the second one is upside down. In the dream two of them have come off at a corner. And small ones to either side, all over the square."""
    line = lambda x: 5 + 15 * (1 - ((x - 120) / 84) ** 2) - warp * 3 * math.sin((x - 40) / 21)
    for x0, y0, x1, y1, sag in ROPES:
        at = lambda x: y0 + (y1 - y0) * (x - x0) / (x1 - x0) + sag * 4 * ((x - x0) / (x1 - x0)) * (1 - (x - x0) / (x1 - x0)) - warp * 2 * math.sin(x / 13)
        for x in range(x0, x1 + 1):
            s.put(x, round(at(x)), C['rope'])
        for n, x in enumerate(range(x0 + 6, x1 - 6, 11)):
            if warp and mess(n, x0, 5) < .22:       # (some have gone)
                continue
            c = C['flag'][(n + abs(x0)) % 4]
            for j in range(7):
                for i in range(7 - j if j else 7):
                    X = x - 3 + i + j // 2
                    s.put(X, round(at(x)) + 1 + j, tuple(round(v * .72) for v in c) if j == 0 or i == 6 - j else c)
    for x in range(28, 213):
        s.put(x, round(line(x)), C['rope'])
    for i, ch in enumerate(SAYS):
        x = 38 + i * 10.6
        if ch == ' ':
            continue
        y = round(line(x + 4)) + 1
        hang = warp and i in (4, 11)                # these hang by one corner
        paper = C['flag'][i % 4]
        dark = tuple(round(c * .72) for c in paper)
        glyph = LETTERS[ch][::-1] if i == 1 else LETTERS[ch]
        c, t = (.62, .78) if hang else (1, 0)
        for Y in range(y - 2, y + 16):
            for X in range(round(x) - 10, round(x) + 14):
                a, b = X + .5 - round(x), Y + .5 - y
                k, j = math.floor(a * c + b * t), math.floor(b * c - a * t)                    # (it hangs by its left corner)
                if not (0 <= k < 9 and 0 <= j < 11) or j > 7 and abs(k - 4) < j - 7:           # a notch in its lower edge
                    continue
                letter = 0 <= k - 2 < 4 and 0 <= j - 2 < 5 and glyph[j - 2][k - 2] == '#'
                s.put(X, Y, C['ink'] if letter else dark if k == 8 or j == 0 else paper)


def shadow(s, C, end):
    """What the houses and the plinth throw on the ground."""
    for y in range(BACK - 2, 120):
        for x in range(X0, X0 + WIDE):
            side = x < 56 or x > 184
            foot = (NEAR if -8 < x < 248 else FAR_) + 4 if side else 61 if 84 < x < 156 else BACK
            long = (9 if end else 15) + (0 if end else 7 * math.sin(x / 9.0) * (1 if side else .6))
            if foot <= y < foot + long:
                s.put(x, y, tuple(round(a * .62 + b * .38) for a, b in zip(s.get(x, y), C['shade'])))


def windows(s, C, warp):
    """All that will look, and those outside, that nobody sees open."""
    for x, y, lean in EYES:
        pane(s, x, y, lean, C, warp)
    for name, h in HOUSES.items():
        if any(h.x0 - 12 < x < h.x1 + 12 for x, _, _ in EYES):
            continue
        for u in (.3, .7):
            x, y = h.at(u, 48, warp)
            pane(s, round(x), round(y), -1 if 'left' in name else 1, C, warp)


def square(end):
    C, warp = (DAWN, 0.0) if end else (DREAM, 1.0)
    s = Sheet(fill=(*C['shade'], 255))
    cobbles(s, C, end)
    shadow(s, C, end)
    s.box(X0, Y0, X0 + WIDE - 1, BACK - 8, C['shade'])                                        # between the houses it is dark, and behind the statue
    s.box(84, 0, 156, BACK - 2, C['shade'])
    for name in HOUSES:
        house(s, name, C, warp)
    windows(s, C, warp)
    plinth(s, C)
    for i, x in enumerate(CHAIRS):
        chair(s, x, 70, C, 0 if end else (-1.5, .6, 0, 1.2, -1)[i])
    for x, lean in ((-216, 1), (-76, 1), (315, -1), (456, -1)):                               # between the houses, and nowhere else (lib/wide.py)
        lantern(s, x, 72, C, 0 if end else lean)
    if end:                                         # paper bits on the ground
        rnd = random.Random(16)
        for _ in range(170):
            x, y = rnd.randrange(-150, 390), rnd.randrange(100, 330)
            c = C['flag'][rnd.randrange(4)]
            for i in range(rnd.choice((1, 2, 2))):
                s.put(x + i, y, c)
    return into_night(s.im)


BANNER = 88                                         # px high


def banner(k):
    """It hangs before the statue, so it is a picture of its own: the uppermost 88 rows."""
    s = Sheet(BANNER)
    flags(s, DAWN if k else DREAM, 0.0 if k else 1.0)
    return into_night(s.im)


def ground():
    im = Image.new('RGBA', (WIDE, 2 * HIGH))
    for k in range(2):
        im.paste(square(bool(k)), (0, k * HIGH))
    return im
