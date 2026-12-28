"""The training dummy: a straw-stuffed burlap sack on a wooden post, arms on a crossbar, a target
painted on its chest. Something to hit in the first-fight tutorial and in town.

Frames are 64 x 56 with the hero's anchor: the foot of the post is on the ground at (32, 46).
Sheet (art/sprites/props/training-dummy.png), one action per row:
  idle        4 frames  the straw at its arms, head and hem stirs in the wind
  hit-right   6 frames  knocked toward screen right (the hero faced right): a white flash, it
                        rocks over on its springy post, wobbles back past upright and settles,
                        shedding straw
  hit-left    6 frames  the same, toward screen left
  hit-up      6 frames  knocked away from the camera (the hero faced up): it tips back, shorter
  hit-down    6 frames  knocked toward the camera (the hero faced down): it tips forward, lower
"""
import math

from PIL import Image

from hero.figure import OUT, _line

W, H = 64, 56
AX, AY = 32, 46
WOOD = ('#B07A4A', '#8A5A34', '#5E3B22')
SACK = ('#E2C48A', '#C9A66B', '#A07E4A', '#6E5232')
STRAW = ('#F4E08A', '#E8CF6A', '#C9A93E')
ROPE = ('#E8D8A8', '#B89C68')
RED, CREAM = '#D04848', '#F0E6D0'
DIRT = ('#7A5E44', '#5E4632')
ACTIONS = [('idle', 4), ('hit-right', 6), ('hit-left', 6), ('hit-up', 6), ('hit-down', 6)]


def rgba(c, a=255):
    if isinstance(c, tuple):
        return c if len(c) == 4 else c + (a,)
    c = c.lstrip('#')
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), a)


def fade(c, a):
    """The colour at alpha a (0..255): for glows and trails."""
    return rgba(c)[:3] + (max(0, min(255, int(a))),)


def px(p):
    return (math.floor(p[0] + 0.5), math.floor(p[1] + 0.5))


def line(cells, p0, p1, col):
    for q in _line(px(p0), px(p1)):
        cells[q] = col
    return cells


def disc(cells, o, r, col, squash=1.0):
    for y in range(math.floor(o[1] - r - 1), math.ceil(o[1] + r + 1) + 1):
        for x in range(math.floor(o[0] - r - 1), math.ceil(o[0] + r + 1) + 1):
            if (x - o[0]) ** 2 + ((y - o[1]) / squash) ** 2 <= r * r + 0.3:
                cells[(x, y)] = col
    return cells


def outline(cells, col=OUT):
    """An ink outline round a piece (4-neighbours), like Canvas.part."""
    out = {}
    for (x, y) in cells:
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q not in cells:
                out[q] = col
    return out


class Frame:
    """One frame: layers painted in order (later wins), with an optional outline per piece."""

    def __init__(self, size):
        self.size = size
        self.px = {}

    def piece(self, cells, ink=OUT):
        if ink:
            for q, c in outline(cells, ink).items():
                self.px[q] = rgba(c)
        for q, c in cells.items():
            self.px[q] = rgba(c)

    def glow(self, cells):
        """Unoutlined, maybe see-through pixels (trails, sparks, light): blended over what is there."""
        for q, c in cells.items():
            c = rgba(c)
            if c[3] < 255 and q in self.px:
                b = self.px[q]
                a = c[3] / 255
                c = tuple(int(b[k] * (1 - a) + c[k] * a) for k in range(3)) + (max(b[3], c[3]),)
            self.px[q] = c

    def under(self, cells):
        """Painted only where nothing is yet (a trail behind the body)."""
        for q, c in cells.items():
            if q not in self.px:
                self.px[q] = rgba(c)

    def image(self):
        w, h = self.size
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        for (x, y), c in self.px.items():
            if 0 <= x < w and 0 <= y < h and c[3] > 0:
                im.putpixel((x, y), c)
        return im


def _tuft(cells, o, way, i, n=4):
    """A fan of straw sticking out of o toward `way` (-1 left, 1 right; 0 down), stirring with i."""
    for k in range(n):
        spread = (k - (n - 1) / 2) * 0.9
        sway = (0.5 if (i + k) % 2 else -0.5)
        if way:
            end = (o[0] + way * (3 + (k % 2)), o[1] + spread + sway)
        else:
            end = (o[0] + spread + sway, o[1] + 2 + (k % 2))
        line(cells, o, end, STRAW[k % 3])


def upright(i=0):
    """The dummy standing still: {(x, y): '#rrggbb'} in pieces [(cells, outlined?)]."""
    pieces = []
    # the post, driven into a little mound of dirt
    post = {}
    for y in range(32, AY + 1):
        post[(31, y)] = WOOD[0]
        post[(32, y)] = WOOD[1]
    post[(32, AY - 3)] = WOOD[2]
    pieces.append((post, True))
    mound = {}
    for x in range(-5, 6):
        for y in range(-1, 2):
            if (x / 5.5) ** 2 + (y / 1.6) ** 2 <= 1:
                mound[(AX + x - 1, AY + y)] = DIRT[0] if y < 1 else DIRT[1]
    pieces.append((mound, None))       # None: the ground, which neither rocks nor flashes
    # the crossbar, with straw bursting from its ends (the arms)
    bar = {}
    for x in range(20, 44):
        bar[(x, 24)] = WOOD[0]
        bar[(x, 25)] = WOOD[1]
    pieces.append((bar, True))
    straw = {}
    _tuft(straw, (19, 24.5), -1, i)
    _tuft(straw, (44, 24.5), 1, i + 1)
    pieces.append((straw, False))
    # the sack body, bulging, tied at the neck and the hem
    body = {}
    for y in range(20, 37):
        t = (y - 20) / 16
        half = 5.2 + 2.2 * math.sin(math.pi * min(1, t * 1.15))
        for x in range(math.floor(31.5 - half), math.ceil(31.5 + half) + 1):
            if abs(x - 31.5) <= half:
                edge = x - 31.5
                body[(x, y)] = SACK[2] if edge > half - 2 else SACK[0] if edge < -half + 2 else SACK[1]
    for x in range(26, 38):                         # burlap weave, a stitch every other pixel
        if (x + 1) % 3 == 0 and (x, 34) in body:
            body[(x, 34)] = SACK[2]
    for y in (21, 35):                              # rope ties
        for x in range(24, 40):
            if (x, y) in body:
                body[(x, y)] = ROPE[0] if x % 2 else ROPE[1]
    # the target painted on its chest
    for (dx, dy) in [(dx, dy) for dx in range(-4, 5) for dy in range(-4, 5)]:
        r2 = dx * dx + dy * dy
        q = (31 + dx, 28 + dy)
        if q in body and r2 <= 16:
            body[q] = RED if r2 > 9 or r2 <= 2 else CREAM
    body[(31, 28)] = CREAM
    pieces.append((body, True))
    hem = {}
    _tuft(hem, (29, 36.5), 0, i, 3)
    _tuft(hem, (34, 36.5), 0, i + 1, 3)
    pieces.append((hem, False))
    # the head: a round sack with stitched X eyes and a stitched grin, straw on top
    head = {}
    disc(head, (31.5, 15.5), 5.2, SACK[1])
    for q in list(head):
        if q[0] >= 34:
            head[q] = SACK[2]
        elif q[0] <= 28:
            head[q] = SACK[0]
    for ex in (29, 34):
        for d in (-1, 0, 1):
            head[(ex + d, 14 + d)] = SACK[3]
            head[(ex + d, 14 - d)] = SACK[3]
    for x in range(29, 35):
        head[(x, 18)] = SACK[3] if x % 2 else SACK[2]
    pieces.append((head, True))
    top = {}
    for k, dx in enumerate((-2, 0, 1, 3)):
        line(top, (31.5 + dx * 0.5, 11), (31.5 + dx + (0.6 if (i + k) % 2 else -0.4), 8 + (k % 2)), STRAW[k % 3])
    pieces.append((top, False))
    return pieces


# The rock of a hit, frame by frame: how far it leans (1 = full), and the flash.
ROCK = [0.55, 1.0, 0.35, -0.45, 0.2, 0.0]


def _transform(cells, lean, way):
    """Lean the dummy over on its springy post (the foot stays put): sideways it shears, row by
    row; away from or toward the camera it gets shorter (tipping back or forward)."""
    if way in ('right', 'left'):
        s = lean * (0.22 if way == 'right' else -0.22)
        return {(x + round(s * (AY - y)), y): c for (x, y), c in cells.items()}
    f = 1 - abs(lean) * 0.1
    drop = round(lean * 2) if way == 'down' else 0
    out = {}
    for (x, y), c in cells.items():
        ny = AY - round((AY - y) * f) + (drop if y < AY - 2 else 0)
        out[(x, ny)] = c
    return out


def frame(action='idle', i=0):
    f = Frame((W, H))
    if action == 'idle':
        for cells, ink in upright(i):
            f.piece(cells, OUT if ink else None)
        return f.image()
    way = action.split('-')[1]
    lean = ROCK[i]
    flash = i == 0
    for cells, ink in upright(i):
        if ink is not None:
            cells = _transform(cells, lean, way)
            if flash:
                cells = {q: _lighten(c, 0.6) for q, c in cells.items()}
        f.piece(cells, OUT if ink else None)
    # straw knocked loose, flying off the far side and drifting down
    if 1 <= i <= 5:
        side = {'right': 1, 'left': -1}.get(way, 0)
        bits = {}
        for k in range(5):
            dx = (side * (3 + k * 1.6) if side else (k - 2) * 2.6) * (i / 2.5)
            dy = -3 - k % 3 + (i - 1) ** 2 * 0.7
            o = (31.5 + dx + side * 6, 26 + dy)
            a = (k + i) % 3
            tip = [(1, 0), (1, 1), (0, 1)][a]
            col = STRAW[k % 3]
            bits[px(o)] = fade(col, 255 if i < 5 else 150)
            bits[px((o[0] + tip[0], o[1] + tip[1]))] = fade(col, 255 if i < 5 else 150)
        f.glow(bits)
    return f.image()


def _lighten(c, t):
    r, g, b, _ = rgba(c)
    return '#%02X%02X%02X' % (int(r + (255 - r) * t), int(g + (255 - g) * t), int(b + (255 - b) * t))


def sheet():
    cols = max(n for _, n in ACTIONS)
    im = Image.new('RGBA', (W * cols, H * len(ACTIONS)), (0, 0, 0, 0))
    for r, (act, n) in enumerate(ACTIONS):
        for i in range(n):
            im.alpha_composite(frame(act, i), (i * W, r * H))
    return im
