"""The deepest vault of the library of Sylvanreach, 800 x 400 px (lib/wide.py): the Great Tree has grown down through the rock, and between its roots stand the books, bay beside bay, each under an arch of
root; under the tallest one is the niche. On both sides of the floor cases stand free, one row behind the other, until it is too dark to see. In the middle of the floor the way down is inlaid, a spiral.
Below it on the sheet lie the two pages that it throws over that floor, 400 x 216 each: ruled in two columns, as in the big books that lay on a stand.
"""
import math

from PIL import Image

from handdrawn.blackknight.things import LETTERS
from lib.pen import Part, curve, ribbon
from lib.wide import FOOT as END
from lib.wide import HIGH, LEFT, RIGHT, WIDE, X0, Y0, darker

from .canvas import DIM, INK, cell, cloud, mess, room
from .drawing import TAU
from .skeleton import clamp, near

FOOT = 88                                           # the row where its back wall stands on the floor
MIDDLE = 120, 196                                   # of the floor
BACKS = ('NO', 'KL', 'PQ', '67', 'LM', 'VW', '56', 'NO', '78', 'KL', 'hj')                    # the books: a dark tone and a light one
COLUMNS = (-66, 110), (130, 306)                    # of a page
GREAT = -282, -190, -94, 2, 239, 335, 431, 523      # where the great roots come down along the wall; the bay in the middle is the niche's
CASES = (164, -92, 1), (244, -96, 2), (324, -90, 3), (164, 332, 4), (244, 336, 5), (324, 330, 6)                   # the free ones: where they stand, their near end, and which


class Picture:
    """A picture whose upper left corner is at (x0, y0), in the fights' measures."""
    def __init__(self, wide, high, x0, y0):
        self.im, self.x0, self.y0 = Image.new('RGBA', (wide, high)), x0, y0

    def put(self, x, y, ch):
        x, y = near(x) - self.x0, near(y) - self.y0
        if 0 <= x < self.im.width and 0 <= y < self.im.height:
            self.im.putpixel((x, y), (*INK[ch], 255))

    def stamp(self, lines, x, y, turn=None):
        for j, row in enumerate(lines):
            for i, ch in enumerate(row):
                if ch not in '. ':
                    self.put(near(x) + i, near(y) + j, (turn or {}).get(ch, ch))

    def dims(self, x, y, by=1):
        """That place in shade."""
        if not (0 <= x - self.x0 < self.im.width and 0 <= y - self.y0 < self.im.height):
            return
        px = self.im.getpixel((x - self.x0, y - self.y0))
        if px[3]:
            ch = next((c for c in '056789@$ohijkl' if INK[c] == px[:3]), 'o')
            for _ in range(by):
                ch = DIM.get(ch, 'o')
            self.put(x, y, ch)


# ---- the books
def shelf(pic, x0, x1, y0, y1, up='o'):
    """Books on a board. No two stand alike, here and there one leans, and one is missing."""
    seed = x0 * 7 + y0
    for y in range(y0, y1):
        for x in range(x0, x1):
            pic.put(x, y, up if y < y0 + 3 else '0')
    x, n = x0 + 1, 0
    while x < x1 - 2:
        n += 1
        q = mess(n, seed, 1)
        wide = 3 + int(4 * mess(n, seed, 2))
        tall = y1 - y0 - 2 - int(4.4 * mess(n, seed, 3) ** 1.6)
        if q < .1:                                  # it is out
            x += wide
            continue
        dark, light = BACKS[int(mess(n, seed, 4) * len(BACKS))]
        lean = q > .9 and x + wide + 4 < x1
        for j in range(tall):
            dx = near((tall - j) * .28) if lean else 0
            for i in range(wide):
                if x + i + dx >= x1:
                    continue
                pic.put(x + i + dx, y1 - tall + j, light if i == 0 or i == 1 and wide > 4 else 'o' if i == wide - 1 else dark)
            if not lean and j in (2, tall - 3) and wide > 3 and mess(n, seed, 5) > .35:              # the bands on its back
                for i in range(1, wide - 1):
                    pic.put(x + i, y1 - tall + j, 'W' if mess(n, seed, 6) > .7 else light)
        x += wide + (4 if lean else 0)
    for x in range(x0, x1):
        pic.put(x, y1, 'k' if mess(x // 5, y1) > .2 else 'l')
        pic.put(x, y1 + 1, 'j')
        pic.put(x, y1 + 2, 'h')


def lying(pic, x, y, n, seed):
    """So many big books one on the other, on the floor or on a case; (x, y): the left end of the lowest one's foot."""
    for k in range(n):
        dark, light = BACKS[int(mess(seed, k, 1) * len(BACKS))]
        wide, dx, high = 13 + int(8 * mess(seed, k, 2)) - k, int(5 * mess(seed, k, 3)) - 2 + k // 2, 4 + (mess(seed, k, 4) > .7)
        y -= high
        for i in range(wide):
            for j in range(high):
                ch = light if j == 0 else 'o' if j == high - 1 else dark                          # its back; and now and then it lies with its pages to us
                if mess(seed, k, 5) > .6 and 0 < j < high - 1:
                    ch = '@' if (i + j) % 5 else '9'
                if i in (0, wide - 1) and j in (0, high - 1):
                    continue
                pic.put(x + dx + i, y + j, ch)


def case(pic, foot, near_end, seed):
    """A case that stands free on the floor, seen from the front; it goes on outwards into the dark. At its near end a post, with a bud carved on it."""
    left = near_end < 120
    a, b = (X0, near_end) if left else (near_end, X0 + WIDE)
    top = foot - 58
    for x in range(a - 2 if left else a - 1, b + 2):                                                # the shade before it
        for y in range(foot, foot + 4 + int(4 * cloud(x, foot, 9, 51))):
            pic.dims(x, y, 2 if y < foot + 3 else 1)
    for y in range(top, foot):
        for x in range(a, b):
            pic.put(x, y, 'h' if y > foot - 3 else 'o')
    cuts, x = [], near_end                          # its uprights, from the near end on
    while X0 - 40 < x < X0 + WIDE + 40:
        cuts.append(x)
        x += (-1 if left else 1) * (39 + int(9 * mess(seed, len(cuts), 11)))
    for p, q in zip(cuts, cuts[1:]):
        lo, hi = min(p, q) + 4, max(p, q)
        for y0 in (top + 6, top + 23, top + 40):
            shelf(pic, lo, hi, y0, y0 + (12 if y0 > top + 30 else 14))
    for y in range(top, top + 6):                   # its top, seen from above
        for x in range(a, b):
            pic.put(x, y, 'l' if y == top else 'k' if y < top + 4 and mess(x // 7, y, seed) > .12 else 'j' if y < top + 5 else 'h')
    for n, x in enumerate(cuts):
        x0 = x - (4 if left and not n else 0)
        for y in range(top + 5 if n else top - 3, foot):
            for i, ch in enumerate('lkjh' if n else 'llkjih'):
                pic.put(x0 + i - (1 if not n and left else 0), y, ch)
        if not n:
            pic.stamp(['..kl..', '.kllj.', 'kllkji', 'kkkjii', '.jjii.', '..ih..'], x0 - (1 if left else 0), top - 9)
    for n in range(2):                              # what nobody has put back
        x = near_end + (-1 if left else 1) * (26 + 62 * n + int(18 * mess(seed, n, 12)))
        if mess(seed, n, 13) > .25:
            lying(pic, x - 8, top + 3, 1 + int(3 * mess(seed, n, 14)), seed * 9 + n)


def ladder(pic, x, foot, high=62, lean=9):
    for k in range(high):
        dx = near(lean * k / high)
        for s in (0, 11):
            pic.put(x + dx + s, foot - k, 'l')
            pic.put(x + dx + s + 1, foot - k, 'i')
        if k % 9 == 6:
            for i in range(2, 11):
                pic.put(x + dx + i, foot - k, 'k')
                pic.put(x + dx + i, foot - k + 1, 'h')


# ---- the wall
def arch(x):
    """The row at which the bay there ends above: a pointed arch from one great root to the next."""
    for a, b in zip(GREAT, GREAT[1:]):
        if a <= x < b:
            t = abs(x - (a + b) / 2) / ((b - a) / 2)
            return (-24 if b - a < 120 else -30) + 46 * t ** 2.1
    return FOOT


def root(cv, name, pts, thick, seed=0):
    """A root of the Great Tree, lit from the left."""
    p = Part(cv, name, edge='o')
    line = curve([(*q, False) for q in pts], closed=False)
    m = len(line)
    wide = [thick[0] + (thick[1] - thick[0]) * k / (m - 1) + .8 * math.sin(k * .5 + seed) for k in range(m)]
    p.fill(ribbon(line, wide), 'i')
    p.tone(ribbon([(x - w * .16, y + w * .1) for (x, y), w in zip(line, wide)], [w * .62 for w in wide]), 'j')
    p.tone(ribbon([(x - w * .28, y + w * .14) for (x, y), w in zip(line, wide)], [w * .24 for w in wide]), 'k')
    return p


def vault(pic):
    """The back wall: shelves in the rock, roots that have grown down through it, and in the middle the niche where it lay for a thousand years."""
    for y in range(Y0, FOOT):
        for x in range(X0, X0 + WIDE):
            pic.put(x, y, '0' if cloud(x, y, 7, 2) > .4 else 'o')
    cuts = [-282, -238, -190, -140, -94, -44, 6, 50, 88, 150, 186, 232, 284, 335, 382, 431, 476, 523]
    rows = [69, 53, 36, 19, 2, -15, -32]
    for a, b in zip(cuts, cuts[1:]):
        if a == 88:                                 # there is the niche
            continue
        for y0 in rows:
            shelf(pic, a + 4, b, y0, y0 + 14)
    for a in cuts:                                  # the uprights
        for y in range(Y0, FOOT - 1):
            for i, ch in enumerate('kjih' if a not in (6, 150) else 'hjki'):
                pic.put(a + i, y, ch)
    for x in range(X0, X0 + WIDE):                  # over the arches there is only rock
        for y in range(Y0, near(arch(x))):
            pic.put(x, y, '0' if cloud(x, y, 9, 4) > .52 else 'o')
        for y in range(near(arch(x)), near(arch(x)) + 9):
            pic.put(x, y, 'o')
    for y in range(4, FOOT):                        # the niche: its rim of cut stone, and deep dark
        for x in range(92, 150):
            u, v = (x + .5 - 121) / 25, (34 - y) / 27 if y < 34 else 0
            d = math.hypot(u, v)
            if d < 1:
                pic.put(x, y, 'o' if d < .9 - .1 * (y > 60) else '0')
            elif d < 1.17:
                up = -u * .6 + v * .8
                joint = (int(math.atan2(v, u) * 9) if v else y // 9) % 2 == 0 and abs((y % 9) if not v else (math.atan2(v, u) * 9) % 1) < (.9 if not v else .16)
                pic.put(x, y, '5' if joint else '8' if up > .7 else '7' if up > .1 else '6')
    cv = room(WIDE + 120, FOOT - Y0 + 120, 60 - X0, 60 + FOOT - Y0)                                 # (with room for what goes out of the picture)
    z = lambda y: FOOT - y                                                                          # (a canvas counts upwards)
    parts = []
    for n, x in enumerate((-262, -166, -66, 68, 173, 262, 306, 404, 498)):                          # thin ones, before the books
        s = 1 if n % 2 else -1
        parts.append(root(cv, f'thin{n}', [(x - 2 * s, -9), (x + 3 * s, 18), (x - 3 * s, 44), (x + 4 * s, 68), (x + 1 * s, 88), (x - 5 * s, 116)], (5, 3), n))
    for n, (a, b) in enumerate(zip(GREAT, GREAT[1:])):                                              # the arches
        m, top = (a + b) / 2, z(-24 if b - a < 120 else -30)
        for s, end in ((1, a), (-1, b)):
            w = (b - a) / 2
            parts.append(root(cv, f'arch{n}{"ab"[s < 0]}', [(end, z(26)), (end + s * w * .1, z(8)), (end + s * w * .38, z(-10)), (end + s * w * .72, top - 3), (m + s * 2, top + 4)], (9, 5), n + s))
    for n, x in enumerate(GREAT):                   # and the great ones, down to the floor
        s = 1 if n % 2 else -1
        w = (15, 13, 14, 15, 15, 14, 12, 15)[n]
        parts.append(root(cv, f'great{n}', [(x - 5 * s, -10), (x + 2 * s, 18), (x - 2 * s, 42), (x + 5 * s, 66), (x - 1 * s, 92), (x + 3 * s, 142)], (w, w - 4), n * 3 + 2))
        parts.append(root(cv, f'toe{n}', [(x + 1 * s, 14), (x + 8 * s, 4), (x + 15 * s, -4), (x + 23 * s, -6)], (7, 2), n))
    parts += [root(cv, 'over', [(84, -11), (92, 8), (89, 30), (94, 52), (86, 74), (92, 92), (104, 108), (119, 120), (122, 142)], (11, 9), 4),
              root(cv, 'over2', [(158, -11), (149, 6), (153, 28), (146, 48), (154, 72), (149, 90), (138, 106), (124, 118), (119, 142)], (11, 9), 6)]
    pic.im.alpha_composite(cell(cv, parts, cut=True).crop((60, 60, 60 + WIDE, 60 + FOOT - Y0 + 20)), (0, 0))


# ---- the floor
def spiral(x, y):
    """How far that is from the line of the spiral that goes down in the middle, in px."""
    dx, dy = x + .5 - MIDDLE[0], (y + .5 - MIDDLE[1]) * 1.5
    r, a = math.hypot(dx, dy), math.atan2(dy, dx) / TAU
    turn = 27.0
    k = r / turn - a
    return abs(k - round(k)) * turn, r


def stone(x, y):
    """The tone of the floor there: slabs that somebody has worn hollow, with the way down inlaid in them."""
    j = math.floor((y + 3) / 15)
    off = 13 * (j % 2) + 5 * (mess(j + 5, 3) - .5)
    i = math.floor((x + off) / 26)
    u, v = (x + off) - i * 26, (y + 3) - j * 15
    d, r = spiral(x, y)
    lit = 2 + (mess(i + 9, j + 9, 1) > .42) - (mess(i + 9, j + 9, 2) > .84)
    k = .7 * cloud(x, y, 34, 5) + .3 * cloud(x, y, 8, 6) + (.04 if (x + y) % 2 else -.04)
    if k > .68:
        lit += 1
    if u < 1 or v < 1:
        lit = 1
    elif u < 2 or v < 2:
        lit += 1
    elif u > 24.6 or v > 13.4:
        lit -= 1
    if 8 < r < 118 and d < 1.5:                     # the inlay
        lit = 0 if d < .8 else 1
    if mess(x // 2, y, 8) > .985:
        lit -= 1
    return '56789'[clamp(lit, 0, 4)]


def under(pic, x0, x1):
    """Under the wall it is dark."""
    for y in range(FOOT, FOOT + 11):
        for x in range(x0, x1):
            reach = 4 + 5 * cloud(x, 1, 13, 41)
            if y - FOOT < reach:
                pic.dims(x, y, 1 if y - FOOT > reach - 2.4 else 2)


def paper(x, y, n):
    """The tone of a page there: ruled in two columns, with its margins, and the fibres in it. None: it has crumbled away at its edge."""
    k = .55 * cloud(x, y, 40, 21 + n) + .3 * cloud(x, y, 11, 23 + n) + .15 * cloud(x, y * 3, 5, 25 + n) + (.03 if (x + y) % 2 else -.03)
    lit = 2 + (k > .47) - (k < .24)
    if (y - 100) % 24 == 0 and y > 98 and any(a <= x < b for a, b in COLUMNS):                   # ruled
        lit = 1 if (x * 7 + y) % 11 else 2
    if x in (COLUMNS[0][0] - 1, COLUMNS[0][1] + 1, COLUMNS[1][0] - 2, COLUMNS[1][1]) and 92 < y < END - 7:
        lit = 1
    edge = min(x - LEFT - 1.6 * cloud(1, y, 6, 31), END - 1 - y - 1.8 * cloud(x, 1, 6, 32))
    if edge < 0:
        return None
    if edge < 1:                                    # its shadow lies round it,
        return '5'
    if edge < 4 or x > RIGHT - 5:                   # it has gone brown there; and at its right side it is bound
        lit -= 1
    if x > RIGHT - 3:
        lit = 0
    if mess(x, y, 27 + n) > .991:
        lit += 1 if mess(x, y, 28) > .5 else -1
    return '6789@'[clamp(lit, 0, 4)]


VINE = [['..7..', '.777.', '..7..'], ['.7', '77'], ['7.', '77'], ['77.', '.7.']]


def initial(pic, x, y, n):
    """An illuminated letter, long faded: a square with a vine in it, and what it began."""
    for j in range(30):
        for i in range(30):
            rim_ = min(i, j, 29 - i, 29 - j)
            q = math.sin(i * .6 + 2.2 * math.sin(j * .33 + n)) + math.sin(j * .52 - i * .21)
            pic.put(x + i, y + j, '6' if rim_ in (0, 2) else '9' if rim_ == 1 else '7' if q > .9 else '6' if q > .55 else '8')
    big = LETTERS['WHO'[n % 3]]
    for j, row in enumerate(big):
        for i, ch in enumerate(row):
            if ch == '#':
                for p in range(4):
                    pic.put(x + 15 - len(row) + i * 2 + p % 2, y + 15 - len(big) + j * 2 + p // 2, '5')


def page(n):
    """A page, as wide and as deep as the floor."""
    pic = Picture(RIGHT - LEFT, END - FOOT, LEFT, FOOT)
    for y in range(FOOT, END):
        for x in range(LEFT, RIGHT):
            ch = paper(x, y, n)
            if ch:
                pic.put(x, y, ch)
    initial(pic, COLUMNS[n - 1][0] + 5, 106, n)
    for k in range(22):                             # a vine down its margins
        y = 104 + k * 9
        for m, x in enumerate((LEFT + 7, COLUMNS[1][1] + 6)):
            if (k + m) % 9 and (m == n - 1 or k > 9):
                pic.stamp(VINE[(k + m) % 4], x + 2.2 * math.sin(k * .9 + m), y, {'7': '7' if k % 3 else '6'})
    for k in range(9):                              # the thread it is bound with
        for j in range(5):
            pic.put(RIGHT - 3, 104 + k * 24 + j, '@' if j < 4 else '6')
    under(pic, LEFT, RIGHT)
    return pic.im


def chamber():
    """The vault itself, 800 x 400."""
    pic = Picture(WIDE, HIGH, X0, Y0)
    for y in range(FOOT, Y0 + HIGH):
        for x in range(X0, X0 + WIDE):
            pic.put(x, y, stone(x, y))
    under(pic, X0, X0 + WIDE)
    vault(pic)
    for foot, end, seed in sorted(CASES):
        case(pic, foot, end, seed)
        if seed in (2, 4):
            ladder(pic, end + (-46 if end < 120 else 30), foot + 3, 62, 9 if end < 120 else -9)
        if seed in (1, 3, 5, 6):                    # and what somebody has left on the floor
            lying(pic, end + (-16 if end < 120 else 2), foot + 11, 2 + seed % 3, seed * 31)
    px = pic.im.load()
    for y in range(HIGH):
        for x in range(WIDE):
            fx, fy = x + X0, y + Y0
            px[x, y] = darker(px[x, y], fx, fy, side=205, over=60 if fy < FOOT else 56, first=0)
    return pic.im


def ground():
    im = Image.new('RGBA', (WIDE, HIGH + END - FOOT))
    im.paste(chamber(), (0, 0))
    for n in (1, 2):
        im.paste(page(n), ((n - 1) * (RIGHT - LEFT), HIGH))
    return im
