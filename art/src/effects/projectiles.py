"""Projectiles and their impacts: sprites the game spawns and moves on its own.

A projectile sheet (art/sprites/fx/projectiles/<name>.png) has one row per flight direction and
one column per frame of its flight loop. Directions are 16 steps of 22.5 degrees, starting at
**right (east)** and turning **clockwise on screen** (so row 4 flies down, row 8 left, row 12 up).
A projectile that looks the same every way it flies (a bomb, an arrow falling from the sky) has
a single row. The frame's centre is the projectile's position in the game; the head sits `lead`
px ahead of it, in the flight direction.

An impact sheet (art/sprites/fx/impacts/<name>.png) is one row, played once where the projectile
hits; its centre goes on the point of impact.

Everything is drawn in code like the rest of the art: lines, triangles and discs on a pixel grid,
outlined in the game's ink colour where the piece needs to read on any ground.
"""
import math

from PIL import Image

from hero import figure
from hero.figure import OUT
from hero.armory import GOLD, EMBER

# ---------------------------------------------------------------------------
# Pixel tools
# ---------------------------------------------------------------------------
DIRS16 = [i * 22.5 for i in range(16)]


def rgba(c, a=255):
    if isinstance(c, tuple):
        return c if len(c) == 4 else c + (a,)
    c = c.lstrip('#')
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), a)


def fade(c, a):
    """The colour at alpha a (0..255): for glows and trails."""
    return rgba(c)[:3] + (max(0, min(255, int(a))),)


def vec(deg):
    r = math.radians(deg)
    return math.cos(r), math.sin(r)


def at(o, u, a, k=0.0):
    """a px along u and k px across it (to u's right on screen) from o."""
    return (o[0] + u[0] * a - u[1] * k, o[1] + u[1] * a + u[0] * k)


def px(p):
    return (math.floor(p[0] + 0.5), math.floor(p[1] + 0.5))


def line(cells, p0, p1, col):
    for q in figure._line(px(p0), px(p1)):
        cells[q] = col
    return cells


def tri(cells, a, b, c, col):
    """Fill a triangle (pixel centres inside, or on an edge)."""
    xs, ys = [a[0], b[0], c[0]], [a[1], b[1], c[1]]
    for y in range(math.floor(min(ys)), math.ceil(max(ys)) + 1):
        for x in range(math.floor(min(xs)), math.ceil(max(xs)) + 1):
            def s(p, q):
                return (q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0])
            d1, d2, d3 = s(a, b), s(b, c), s(c, a)
            neg = d1 < -0.01 or d2 < -0.01 or d3 < -0.01
            pos = d1 > 0.01 or d2 > 0.01 or d3 > 0.01
            if not (neg and pos):
                cells[(x, y)] = col
    return cells


def disc(cells, o, r, col, squash=1.0):
    for y in range(math.floor(o[1] - r - 1), math.ceil(o[1] + r + 1) + 1):
        for x in range(math.floor(o[0] - r - 1), math.ceil(o[0] + r + 1) + 1):
            if (x - o[0]) ** 2 + ((y - o[1]) / squash) ** 2 <= r * r + 0.3:
                cells[(x, y)] = col
    return cells


def ring(cells, o, r, col, step=1, gap=0, squash=1.0, phase=0.0):
    n = max(8, int(6.3 * r))
    for i in range(0, n, step):
        if gap and (i // gap) % 2:
            continue
        a = 2 * math.pi * i / n + phase
        cells[px((o[0] + r * math.cos(a), o[1] + r * squash * math.sin(a)))] = col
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


def sparkle(cells, o, size=2, core='#FFFFFF', tip='#DFF4FF'):
    x, y = px(o)
    cells[(x, y)] = core
    for d in range(1, size + 1):
        for q in ((x + d, y), (x - d, y), (x, y + d), (x, y - d)):
            cells[q] = core if d == 1 else tip
    return cells


def star(cells, o, r, col, inner=None):
    """A small 4- or 8-point star."""
    x, y = px(o)
    for d in range(0, r + 1):
        for q in ((x + d, y), (x - d, y), (x, y + d), (x, y - d)):
            cells[q] = col
    for d in range(1, max(1, r - 1)):
        for q in ((x + d, y + d), (x - d, y - d), (x + d, y - d), (x - d, y + d)):
            cells[q] = col
    if inner:
        cells[(x, y)] = inner
    return cells


# ---------------------------------------------------------------------------
# Palettes (the elements' colours, from hero-builds.md)
# ---------------------------------------------------------------------------
STEEL = ('#FFFFFF', '#C9D3DC', '#8C98A8', '#5E6878')
WOOD = ('#E0A868', '#B07A4A', '#7A5232')
SILVER = ('#FFFFFF', '#E6F0FF', '#B8D8F4', '#7FA6D0')
FROST = ('#FFFFFF', '#DFF4FF', '#7FC8E8', '#3FA7A0')
TIDE = ('#FFFFFF', '#BFF0E8', '#5FD0C0', '#2E8C86', '#1E5E66')
SHADOW = ('#FF8A3D', '#B07CE8', '#6A3CA8', '#2A1F3D', '#140E20')
FLARE = ('#FFFFFF', '#FFF6C8', '#FFE070', '#E8B848', '#A87A24')
FLETCH = ('#FFFFFF', '#E04848', '#A02C38')
IRON = ('#8A8A9A', '#5A5A6A', '#3A3A48')
VENOM = ('#F4FFD0', '#C8F060', '#7CC83A', '#3E8A2E', '#1E4A22')    # Venom (no element), light -> dark


# ---------------------------------------------------------------------------
# Building blocks
# ---------------------------------------------------------------------------
def arrow_body(f, head, u, length, shaft=(WOOD[1], WOOD[2]), tip=STEEL, fletch=FLETCH,
               head_len=3, head_w=1.6, flutter=0, glow_shaft=None):
    """An arrow with its tip at `head`, flying along u: steel head, shaft, two feathers."""
    cells = {}
    tail = at(head, u, -length)
    line(cells, at(head, u, -head_len + 0.5), tail, glow_shaft or shaft[0])
    # feathers: two swept-back vanes at the tail, fluttering by a pixel
    for side in (-1, 1):
        w = 1.6 + (0.6 if (flutter and side == 1) else 0)
        line(cells, at(tail, u, 3.2), at(tail, u, 0.2, side * w), fletch[1])
        line(cells, at(tail, u, 2.0), at(tail, u, -0.8, side * w), fletch[0])
    line(cells, at(tail, u, 3.0), tail, shaft[1])
    # the head: a barbed triangle with a bright edge
    tri(cells, head, at(head, u, -head_len, -head_w), at(head, u, -head_len, head_w), tip[1])
    line(cells, head, at(head, u, -head_len + 0.5), tip[0])
    cells[px(head)] = tip[0]
    f.piece(cells)
    return tail


def trail(f, start, u, length, cols, width=0, frame=0, gap=0, alpha=(220, 40)):
    """A fading streak behind a projectile: cols run from the head end to the far end."""
    cells = {}
    for i in range(int(length)):
        if gap and (i + frame) % gap == 0:
            continue
        t = i / max(1, length - 1)
        col = cols[min(len(cols) - 1, int(t * len(cols)))]
        a = alpha[0] + (alpha[1] - alpha[0]) * t
        for k in range(-width, width + 1):
            if abs(k) == width and width and i > length * (0.6 if k else 1):
                continue
            q = px(at(start, u, -i, k))
            if q not in f.px:
                cells[q] = fade(col, a * (0.6 if k and width else 1))
    f.glow(cells)


def orb(f, o, r, cols, ink=None):
    """A round glowing ball: rim, body, a bright core up-left."""
    cells = {}
    disc(cells, o, r, cols[-1])
    disc(cells, o, max(0.6, r - 1), cols[-2])
    disc(cells, (o[0] - 0.4, o[1] - 0.4), max(0.4, r - 2), cols[1])
    cells[px((o[0] - 0.5, o[1] - 0.5))] = cols[0]
    f.piece(cells, ink)


# ---------------------------------------------------------------------------
# Projectiles: each is draw(frame, centre, u, i) for flight frame i
# ---------------------------------------------------------------------------
class Projectile:
    def __init__(self, name, title, owner, draw, frames, size=32, lead=0, dirs=16, fps=12,
                 speed=10, impact=None, pierce=False, arc=0.0, fixed_dir=None, notes='', chain=0):
        self.name, self.title, self.owner, self.draw = name, title, owner, draw
        self.chain = chain
        self.frames, self.size, self.lead, self.dirs, self.fps = frames, size, lead, dirs, fps
        self.speed, self.impact, self.pierce, self.arc = speed, impact, pierce, arc
        self.fixed_dir, self.notes = fixed_dir, notes

    def angles(self):
        return DIRS16 if self.dirs == 16 else [self.fixed_dir or 0.0]

    def frame(self, deg, i):
        f = Frame((self.size, self.size))
        c = (self.size // 2, self.size // 2)
        u = vec(deg)
        self.draw(f, at(c, u, self.lead), u, i)
        return f.image()


class Impact:
    def __init__(self, name, draw, frames, size=32, fps=14):
        self.name, self.draw, self.frames, self.size, self.fps = name, draw, frames, size, fps

    def frame(self, i):
        f = Frame((self.size, self.size))
        self.draw(f, (self.size // 2, self.size // 2), i)
        return f.image()


# --- the bow's arrow ---------------------------------------------------------
def draw_arrow(f, head, u, i):
    tail = arrow_body(f, head, u, 12, flutter=i % 2)
    trail(f, at(tail, u, -1), u, 6, SILVER[1:], frame=i, gap=2 if i % 2 else 0, alpha=(170, 30))


# --- the crossbow's bolt -----------------------------------------------------
BOLT_SHAFT = ('#6A5A50', '#3E3430')
EMBER_FLETCH = (EMBER[0], EMBER[1], EMBER[2])


def draw_bolt(f, head, u, i):
    tail = arrow_body(f, head, u, 9, shaft=BOLT_SHAFT, fletch=EMBER_FLETCH, head_len=3, head_w=2.0)
    # a short fiery trail with sparks that flicker
    trail(f, at(tail, u, -1), u, 5, (EMBER[0], EMBER[1], EMBER[2]), frame=i, alpha=(230, 60))
    sp = {}
    for k, (a, side) in enumerate(((-3, 1.5), (-5, -1.5), (-7, 1))):
        if (k + i) % 3 != 2:
            sp[px(at(tail, u, a - (i % 2), side))] = fade(EMBER[1] if k % 2 else EMBER[0], 220 - 50 * k)
    f.glow(sp)


# --- the staff's light bolt (Mage basic attack) ----------------------------------
def draw_light_bolt(f, head, u, i):
    o = at(head, u, -3)
    # comet tail: wide near the orb, thinning out
    trail(f, at(o, u, -3), u, 10, (FROST[1], FROST[2], FROST[3]), width=1, frame=i, alpha=(210, 30))
    r = 3.0 + (0.5 if i % 2 else 0)
    f.glow(disc({}, o, r + 1.6, fade(FROST[2], 110)))          # soft halo
    orb(f, o, r, (FROST[0], FROST[0], FROST[1], FROST[2], FROST[3]))
    # a twinkle turning round it
    a = math.radians(90 * i - 45)
    f.glow(sparkle({}, (o[0] + 5.5 * math.cos(a), o[1] + 5.5 * math.sin(a)), 1, FROST[0], FROST[1]))


# --- the enemy shadow bolt --------------------------------------------------------
def draw_shadow_bolt(f, head, u, i):
    o = at(head, u, -2.5)
    # ragged smoke behind it, wobbling
    smoke = {}
    for j in range(1, 9):
        wob = math.sin(j * 1.3 + i * 1.7) * (0.4 + j * 0.15)
        for k in (-1, 0, 1):
            if abs(k) == 1 and j > 5:
                continue
            q = px(at(o, u, -j - 1, k * (1.4 - j * 0.1) + wob))
            smoke[q] = fade(SHADOW[2] if j < 4 else SHADOW[3], 230 - j * 22)
    f.glow(smoke)
    cells = {}
    disc(cells, o, 3.2, SHADOW[3])
    disc(cells, (o[0] - 0.5, o[1] - 0.5), 2.0, SHADOW[2])
    # flickering violet licks round the edge
    for k in range(5):
        a = 2 * math.pi * k / 5 + i * 0.6
        cells[px((o[0] + 3.6 * math.cos(a), o[1] + 3.6 * math.sin(a)))] = SHADOW[2] if k % 2 else SHADOW[3]
    cells[px(o)] = SHADOW[0]                 # the ember eye
    cells[px(at(o, u, 0, 1))] = SHADOW[0] if i % 2 else '#FFC08A'
    f.piece(cells, SHADOW[4])


# --- Flare Slash, the bow's shape: a gold flare arrow ------------------------------
def draw_flare_arrow(f, head, u, i):
    trail(f, at(head, u, -6), u, 10, (FLARE[1], FLARE[2], FLARE[3]), width=1, frame=i, alpha=(230, 40))
    tail = arrow_body(f, head, u, 12, shaft=(FLARE[2], FLARE[3]), tip=(FLARE[0], FLARE[1]),
                      fletch=(FLARE[0], FLARE[2], FLARE[3]), flutter=i % 2)
    f.glow({px(at(head, u, 1)): FLARE[0], px(at(head, u, -1, 2.5)): fade(FLARE[1], 200),
            px(at(head, u, -1, -2.5)): fade(FLARE[1], 200)} if i % 2 == 0 else
           {px(at(head, u, 1)): FLARE[1]})


# --- Flare Slash, the staff and crossbow shape: a gold light bolt --------------------
def draw_flare_bolt(f, head, u, i):
    o = at(head, u, -2)
    trail(f, at(o, u, -2), u, 10, (FLARE[1], FLARE[2], FLARE[3]), width=1, frame=i, alpha=(220, 30))
    orb(f, o, 2.8 + (0.4 if i % 2 else 0), (FLARE[0], FLARE[0], FLARE[1], FLARE[2], FLARE[3]))
    tw = {}
    for k in range(3):
        a = math.radians(120 * k + 40 * i)
        q = (o[0] + 5 * math.cos(a), o[1] + 5 * math.sin(a))
        tw[px(q)] = FLARE[1]
    f.glow(tw)


# --- Piercing Shot (Archer I): a long silver arrow in a straight white streak -----------
def draw_piercing(f, head, u, i):
    trail(f, at(head, u, -14), u, 12, (SILVER[0], SILVER[1], SILVER[2]), width=1, frame=i,
          alpha=(230, 30))
    tail = arrow_body(f, head, u, 15, shaft=(SILVER[1], SILVER[3]), tip=STEEL, fletch=(SILVER[0], SILVER[2], SILVER[3]),
                      head_len=4, head_w=2.0, flutter=i % 2)
    # speed lines either side of the head
    sl = {}
    for side in (-3, 3):
        for a in range(-3 - (i % 2) * 2, -9, -1):
            if a % 3:
                sl[px(at(head, u, a, side))] = fade(SILVER[1], 160)
    f.glow(sl)


# --- Venom Arrow (Archer III): a green-tipped arrow, venom dripping off it ---------------
def draw_venom(f, head, u, i):
    tail = arrow_body(f, head, u, 12, tip=(VENOM[0], VENOM[2]), fletch=(VENOM[0], VENOM[2], VENOM[3]),
                      flutter=i % 2)
    trail(f, at(tail, u, -1), u, 8, (VENOM[1], VENOM[2], VENOM[3]), frame=i, gap=3, alpha=(200, 30))
    dr = {}                                   # drops falling off behind the head
    for k in range(3):
        p = at(head, u, -3 - 4 * k - (i % 3))
        dr[px((p[0], p[1] + 1.5 + k * 1.3 + (i % 2)))] = fade(VENOM[1] if k % 2 else VENOM[2], 240 - 50 * k)
    f.glow(dr)
    f.glow({px(head): VENOM[0], px(at(head, u, -1)): VENOM[1]})


# --- arrows falling from the sky: Volley (Archer II) and Starfall Volley (Archer, Elves) ----
def draw_volley(f, head, u, i):
    tail = arrow_body(f, head, u, 11, flutter=i % 2)
    sl = {}
    for side in (-2, 2):
        for a in range(2 + (i % 2), 9, 3):
            sl[px(at(tail, u, -a, side * 0.6))] = fade(SILVER[1], 150)
    f.glow(sl)


def draw_starfall(f, head, u, i):
    trail(f, at(head, u, -11), u, 9, (SILVER[0], SILVER[1], SILVER[2]), width=1, frame=i, alpha=(230, 40))
    arrow_body(f, head, u, 11, shaft=(SILVER[0], SILVER[2]), tip=(SILVER[0], SILVER[1]),
               fletch=(SILVER[0], SILVER[1], SILVER[2]), flutter=i % 2)
    f.glow(star({}, at(head, u, 1), 2 if i % 2 == 0 else 1, fade(SILVER[0], 240), '#FFFFFF'))


def _hash(a, b, c=0):
    """A fixed pseudo-random value in [0, 1) (spray, breaking edges)."""
    return ((a * 73856093) ^ (b * 19349663) ^ (c * 83492791)) % 1000 / 1000


# --- Riptide Lance (Mage I): a spear of sea water, two currents twisting round it ---------
def draw_riptide(f, head, u, i):
    L = 42                                              # head to tail
    ph = i * math.pi / 2                                # the currents turn a quarter a frame
    wake = {}                                           # a V of white water spreading behind it, like a bow wave
    for side in (-1, 1):
        for j in range(26):
            s_ = 12 + j * 1.1
            k = side * (4.5 + j * 0.42) + math.sin(j * 0.8 - ph) * 0.6
            if (j + i) % 4 != 3:
                wake[px(at(head, u, -s_, k))] = fade(TIDE[0] if j < 9 else TIDE[1], 235 - j * 8)
    f.glow(wake)

    def width(s):                                       # the shaft: thick behind the head, thin at the tail
        return (4.4 * (1 - s / L) ** 0.6 + 0.8) * (1 + 0.22 * math.sin(s * 0.55 - ph * 2))
    body = {}
    for j in range(10, L * 2):                          # a stream of water, surging as it flies
        s_ = j / 2
        w = width(s_)
        for kk in range(-int(w * 2), int(w * 2) + 1):
            k = kk / 2
            if s_ > L - 8 and _hash(round(s_), kk, i) > 0.55:
                continue                                # the tail breaking up into drops
            col = TIDE[1] if -w * 0.5 < k < w * 0.1 else TIDE[3] if k > w * 0.55 else TIDE[2]
            body[px(at(head, u, -s_, k))] = col
    f.piece(body, TIDE[4])
    cur = {}                                            # two currents twisting round it, catching the light
    for j in range(16, L * 2 - 10):
        s_ = j / 2
        for m in (0, 1):
            a_ = s_ * 0.6 - ph + m * math.pi
            if math.cos(a_) > 0.1:
                cur[px(at(head, u, -s_, width(s_) * 0.95 * math.sin(a_)))] = TIDE[0]
    f.glow(cur)
    tip = {}                                            # the spearhead: white water, barbed like a crest
    tri(tip, head, at(head, u, -11, -5.5), at(head, u, -11, 5.5), TIDE[1])
    tri(tip, at(head, u, -1), at(head, u, -9, -3), at(head, u, -9, 3), TIDE[0])
    for side in (-1, 1):                                # barbs curling back like little waves
        line(tip, at(head, u, -10, side * 5.5), at(head, u, -14, side * 7), TIDE[1])
        line(tip, at(head, u, -14, side * 7), at(head, u, -13, side * 5), TIDE[0])
    f.piece(tip, TIDE[4])
    sp = {}                                             # spray thrown off the tail, droplets falling away
    for j in range(10):
        a = -L - 1 - j * 1.8 - (i % 2) * 0.9
        side = math.sin(j * 2.3 + i * 1.7) * (2 + j * 0.45)
        sp[px(at(head, u, a, side))] = fade(TIDE[0] if j % 3 == 0 else TIDE[1], 240 - j * 20)
    f.glow(sp)
    f.glow(sparkle({}, at(head, u, 1), 1, '#FFFFFF', TIDE[1]))


# --- Dawn Shield (Knight II): a spinning shield of light ------------------------------
def _heater(cells, o, w, h, cols):
    """A heater shield face-on, w wide (squeezed as it spins edge-on), h tall: rim, field, a sun."""
    for y in range(-h // 2, h // 2 + 1):
        t = (y + h / 2) / h                          # 0 at the top, 1 at the point
        half = w / 2 * (1.0 if t < 0.55 else max(0.0, 1 - (t - 0.55) / 0.45) ** 0.8)
        for x in range(-int(half + 0.5), int(half + 0.5) + 1):
            edge = abs(x) >= half - 1 or y == -h // 2
            cells[px((o[0] + x, o[1] + y))] = cols[3] if edge else cols[1]
    if w > 3:
        cells[px((o[0], o[1] - 1))] = cols[0]
        for q in ((0, -3), (0, 1), (-2, -1), (2, -1)):
            cells[px((o[0] + q[0] * w / 9, o[1] - 1 + q[1]))] = cols[0]


def draw_dawn_shield(f, head, u, i):
    o = head
    f.glow(disc({}, o, 11, fade(FLARE[2], 70)))        # its halo
    w = 14 * max(0.3, abs(math.cos(i * math.pi / 4)))   # spinning: wide, edge-on, wide again
    cells = {}
    _heater(cells, o, w, 17, (FLARE[0], FLARE[1], FLARE[2], FLARE[4]))
    f.piece(cells, None)
    sp = {}
    for k in range(3):                                  # motes thrown off the rim
        a = 2 * math.pi * k / 3 + i * 0.9
        sp[px((o[0] + 12 * math.cos(a), o[1] + 12 * math.sin(a)))] = FLARE[1]
    f.glow(sp)


# --- Frost Comet (Mage II): a comet of ice falling out of the sky --------------------------
COMET_DEG = 66.0                                        # it comes down steeply from up and to the left
ICE_INK = '#1E4A6A'


def draw_frost_comet(f, head, u, i):
    o = at(head, u, -5)                                 # the core, just behind its leading edge
    tail = {}                                           # a long tail of frost streaming back up the sky
    tail = {}                                           # a long, straight tail of frost streaming back up the sky
    for j in range(2, 46):
        w = max(0.0, 8.5 * (1 - j / 46) ** 0.75)
        for kk in range(-int(w * 2), int(w * 2) + 1):
            k = kk / 2
            r = abs(k) / max(0.5, w)
            streak = (kk + j // 4 + i) % 6 == 0 and j > 6
            col = FROST[0] if r < 0.3 and j < 22 else FROST[1] if r < 0.6 or streak else FROST[2]
            al = 255 if j < 18 else 255 * (46 - j) / 28
            tail[px(at(o, u, -j, k))] = fade(col, al * (1 if r < 0.75 else 0.75))
    f.glow(tail)
    sh = {}                                             # ice chips shed along the tail
    for k in range(6):
        d = 10 + ((k * 7 + i * 5) % 34)
        q = at(o, u, -d, (k % 3 - 1) * 8 + math.sin(k + i) * 1.5)
        sh[px(q)] = FROST[0]
        if k % 2:
            sh[px((q[0] + 1, q[1]))] = FROST[2]
    f.glow(sh)
    f.glow(ring({}, o, 11, fade(FROST[2], 200), gap=1, phase=i * 0.3))   # its cold glitter
    core = {}
    disc(core, o, 8, FROST[3])
    disc(core, (o[0] - 0.8, o[1] - 0.8), 6.6, FROST[2])
    disc(core, (o[0] - 2, o[1] - 2), 3.6, FROST[1])
    for k in range(5):                                  # crystal points jutting out, turning as it tumbles
        a = i * math.pi / 3 + k * 2 * math.pi / 5
        b = (o[0] + 6.5 * math.cos(a), o[1] + 6.5 * math.sin(a))
        tri(core, (o[0] + 11.5 * math.cos(a), o[1] + 11.5 * math.sin(a)),
            (b[0] - 2 * math.sin(a), b[1] + 2 * math.cos(a)), (b[0] + 2 * math.sin(a), b[1] - 2 * math.cos(a)),
            FROST[1] if k % 2 else FROST[2])
    core[px((o[0] - 2, o[1] - 2))] = FROST[0]
    core[px((o[0] - 1, o[1] - 3))] = FROST[0]
    f.piece(core, ICE_INK)
    f.glow(sparkle({}, at(o, u, 9), 2 if i % 2 else 1, '#FFFFFF', FROST[1]))


# --- Clockwork Mines (Artificer III): a mine tossed in a lob, tumbling ----------------------
MINE = ('#FFE9A0', '#E8B848', '#B8862C', '#7A5420')    # brass, light -> dark


def mine_body(cells, o, spin, light):
    """A small brass mine: a domed disc on an iron rim, three spikes, a lamp on top."""
    disc(cells, o, 4.2, IRON[2])
    disc(cells, (o[0], o[1] - 0.6), 3.4, MINE[2])
    disc(cells, (o[0] - 0.6, o[1] - 1.2), 2.2, MINE[1])
    cells[px((o[0] - 1.2, o[1] - 2))] = MINE[0]
    for k in range(3):                                  # spikes round the rim
        a = spin + k * 2 * math.pi / 3
        cells[px((o[0] + 5.2 * math.cos(a), o[1] + 4.2 * math.sin(a)))] = IRON[0]
    cells[px((o[0], o[1] - 3))] = light


def draw_mine(f, head, u, i):
    o = head
    cells = {}
    mine_body(cells, o, i * math.pi / 3, EMBER[1] if i % 2 else '#7A2A1E')
    f.piece(cells)
    f.glow({px((o[0] - 4 - k, o[1] + 1 + k * 0.5)): fade(EMBER[1], 180 - k * 50) for k in range(3)})


# --- Bellows Bomb (Artificer I): thrown in an arc, the fuse fizzing -----------------
def draw_bomb(f, head, u, i):
    o = head
    cells = {}
    disc(cells, o, 4.2, IRON[2])
    disc(cells, (o[0] - 0.7, o[1] - 0.7), 3.0, IRON[1])
    disc(cells, (o[0] - 1.5, o[1] - 1.5), 1.0, IRON[0])
    # a brass band that turns as it spins
    a = i * math.pi / 4
    bx, by = math.cos(a), math.sin(a)
    for t in range(-4, 5):
        cells[px((o[0] + bx * t * 0.95, o[1] + by * t * 0.95))] = GOLD[1] if abs(t) < 4 else GOLD[2]
    # the fuse stub on top, a spark that flickers
    cells[px((o[0] + 2, o[1] - 4))] = '#5A3A24'
    cells[px((o[0] + 3, o[1] - 5))] = '#5A3A24'
    f.piece(cells)
    s = (o[0] + 4, o[1] - 6)
    f.glow(sparkle({}, s, 1 + (i % 2), EMBER[0], EMBER[1]))
    if i % 2:
        f.glow({px((s[0] + 2, s[1] - 2)): EMBER[2], px((s[0] - 1, s[1] - 3)): EMBER[1]})


# --- Ballista Turret's bolt (Artificer II): big, heavy, ember-hot --------------------
def draw_ballista(f, head, u, i):
    cells = {}
    tail = at(head, u, -18)
    for k in (-0.5, 0.5):
        line(cells, at(head, u, -4, k), at(tail, u, 0, k), WOOD[2])
    line(cells, at(head, u, -4, -0.5), at(tail, u, 2, -0.5), WOOD[1])
    tri(cells, head, at(head, u, -5, -2.8), at(head, u, -5, 2.8), STEEL[2])
    tri(cells, head, at(head, u, -5, -1.2), at(head, u, -5, 1.2), STEEL[1])
    cells[px(head)] = EMBER[0]
    cells[px(at(head, u, -1))] = EMBER[1]
    for side in (-1, 1):                   # broad iron fins
        tri(cells, at(tail, u, 5), at(tail, u, -0.5, side * 3), at(tail, u, 1.5), IRON[1])
    f.piece(cells)
    trail(f, at(tail, u, -1), u, 7, (EMBER[1], EMBER[2], IRON[1]), width=1, frame=i, alpha=(200, 30))
    glow = {}
    for k in (-2, 2):
        glow[px(at(head, u, -3 - (i % 2), k * 1.6))] = fade(EMBER[1], 200)
    f.glow(glow)


# --- Pack Hunt's spirit foxes (Assassin Affinity): running foxes of hearth light ------------
HEARTH = ('#FFFFFF', '#FFF0C8', '#FFC870', '#FF9A3A', '#D8602A')


def _fox_shape(a, k, i):
    """Is (a along the run, k across it, down positive) inside the running fox on frame i? -> shade
    0 (bright) .. 3 (rim), or None."""
    stride = (0, 1, 0, -1)[i % 4]
    def ell(ca, ck, ra, rk):
        return ((a - ca) / ra) ** 2 + ((k - ck) / rk) ** 2
    body = ell(-1, 0.3 - abs(stride) * 0.4, 6.5, 2.7)
    head = ell(6, -1.6, 2.8, 2.3)
    snout = ell(9, -0.9, 1.8, 1.0)
    tail = ell(-11 - stride * 0.5, -1.8 + stride * 0.6, 5.2, 2.2)
    best = min(body, head, snout, tail)
    if best <= 1:
        if tail <= 1 and a < -14:
            return 0                                    # the white tail tip
        return 1 if best < 0.35 else 2 if best < 0.75 else 3
    # ears
    if 4.2 <= a <= 6.8 and -6 <= k <= -3 and (k + 3) >= -(6.8 - a) * 1.6 and (k + 3) >= -(a - 4.2) * 1.8:
        return 2
    # legs: front pair and back pair, reaching on alternate frames
    for base, sw in ((4, stride), (-6, -stride)):
        for side in (-1, 1):
            la = base + sw * 2.2 * side
            if 2 <= k <= 5.5 and abs(a - (base + (la - base) * (k - 2) / 3.5)) <= 0.7:
                return 3 if side < 0 else 2
    return None


def draw_spirit_fox(f, head, u, i):
    """A fox of light running along u; upright whichever way it runs (flipped running left)."""
    flip = -1 if u[0] < -1e-6 else 1
    c = at(head, u, -9)
    cells, halo = {}, {}
    cols = (HEARTH[0], HEARTH[1], HEARTH[2], HEARTH[3])
    for y in range(int(c[1]) - 18, int(c[1]) + 19):
        for x in range(int(c[0]) - 18, int(c[0]) + 19):
            dx, dy = x - c[0], y - c[1]
            a = dx * u[0] + dy * u[1]
            k = (-dx * u[1] + dy * u[0]) * flip
            s = _fox_shape(a, k, i)
            if s is not None:
                cells[(x, y)] = fade(cols[s], 235)
            else:
                for da, dk in ((1.5, 0), (-1.5, 0), (0, 1.5), (0, -1.5)):
                    if _fox_shape(a + da, k + dk, i) is not None:
                        halo[(x, y)] = fade(HEARTH[3], 90)
                        break
    eye = at(c, u, 6.8, -2.0 * flip)
    cells[px(eye)] = fade(HEARTH[4], 255)
    trail(f, at(c, u, -16), u, 10, (HEARTH[2], HEARTH[3], HEARTH[4]), width=1, frame=i, gap=4, alpha=(170, 20))
    f.glow(halo)
    f.glow(cells)


# ---------------------------------------------------------------------------
# Impacts
# ---------------------------------------------------------------------------
def burst(f, o, i, n, cols, rays=8, reach=9, core=4, ring_at=None, sparkles=None, debris=None):
    """A flash that grows into rays, a ring and specks, then fades: frame i of n."""
    t = i / max(1, n - 1)
    cells = {}
    if i == 0:
        disc(cells, o, 2.2, cols[1])
        disc(cells, o, 1.2, cols[0])
    elif i == 1:
        disc(cells, o, core, cols[2])
        disc(cells, o, core - 1.5, cols[1])
        disc(cells, o, core - 2.6, cols[0])
    else:
        # rays shooting out, dotted as they fade
        for k in range(rays):
            a = 2 * math.pi * k / rays + (0.2 if k % 2 else 0)
            r0, r1 = 2 + reach * (t - 0.15), 3 + reach * t
            for r in range(int(r0), int(r1) + 1):
                if i >= n - 2 and r % 2:
                    continue
                cells[px((o[0] + r * math.cos(a), o[1] + r * math.sin(a)))] = cols[1] if r < r1 - 1 else cols[2]
        if ring_at and i <= n - 2:
            ring(cells, o, ring_at * t + 2, cols[3] if i > 2 else cols[2], gap=2 if i >= n - 3 else 0)
        if i < n - 2:
            disc(cells, o, max(0.5, core - i), cols[1])
            cells[px(o)] = cols[0]
    f.glow({q: fade(c, 255 if i < n - 2 else 170) for q, c in cells.items()})
    if sparkles and 1 < i < n - 1:
        for k, (dx, dy) in enumerate(sparkles):
            if (k + i) % 2 == 0:
                f.glow(sparkle({}, (o[0] + dx, o[1] + dy), 1, cols[0], cols[1]))
    if debris:
        debris(f, o, i)


def splinters(f, o, i):
    """Two-pixel chips of wood thrown out, tumbling (a stick at a new angle each frame)."""
    if 1 <= i <= 4:
        d = {}
        for k, (dx, dy) in enumerate(((-1, -1), (1, -1.4), (1.3, 0.6), (-1.2, 0.8))):
            r = 3 + i * 1.6
            q = (o[0] + dx * r, o[1] + dy * r + (i - 2) * 0.8 * (i > 2))
            spin = [(1, 0), (1, 1), (0, 1), (-1, 1)][(i + k) % 4]
            col = WOOD[1] if k % 2 else WOOD[0]
            d[px(q)] = col
            d[px((q[0] + spin[0], q[1] + spin[1]))] = WOOD[2]
        f.glow({q: fade(c, 255 if i < 4 else 160) for q, c in d.items()})


def imp_arrow(f, o, i):
    burst(f, o, i, 6, (SILVER[0], SILVER[0], SILVER[2], SILVER[3]), rays=8, reach=8, core=3.5,
          debris=splinters)


def imp_bolt(f, o, i):
    burst(f, o, i, 6, (EMBER[0], EMBER[0], EMBER[1], EMBER[2]), rays=6, reach=9, core=4,
          sparkles=((-5, -4), (5, -2), (-3, 5)))
    if i >= 3:              # a puff of smoke drifting up off the hit
        f.glow(disc({}, (o[0] + 3, o[1] - i - 1), 1.2 + (i - 3) * 0.5, fade('#B8A8A8', 150 - (i - 3) * 40)))


def imp_light(f, o, i):
    burst(f, o, i, 6, FROST, rays=8, reach=7, core=4, ring_at=8, sparkles=((-6, -5), (6, -3), (-4, 6), (7, 5)))


def imp_shadow(f, o, i):
    n = 6
    cells = {}
    if i == 0:
        disc(cells, o, 2.5, SHADOW[2])
        cells[px(o)] = SHADOW[0]
        f.piece(cells, SHADOW[4])
        return
    # a violet splash: blobs thrown out that sink and thin into smoke
    for k in range(7):
        a = 2 * math.pi * k / 7 + 0.3
        r = 2 + i * 1.8
        q = (o[0] + r * math.cos(a), o[1] + r * 0.8 * math.sin(a) + (i - 2) * 0.6 * (i > 2))
        size = max(0.5, 1.8 - i * 0.3)
        disc(cells, q, size, SHADOW[2] if k % 2 else SHADOW[3])
    if i < 3:
        disc(cells, o, 3 - i, SHADOW[3])
        cells[px(o)] = SHADOW[0]
    alpha = 255 if i < n - 2 else 150
    f.glow({q: fade(c, alpha) for q, c in cells.items()})


def imp_flare(f, o, i):
    burst(f, o, i, 7, (FLARE[0], FLARE[1], FLARE[2], FLARE[3]), rays=12, reach=11, core=5, ring_at=10,
          sparkles=((-7, -6), (7, -4), (-5, 7), (8, 6)))


def imp_pierce(f, o, i):
    burst(f, o, i, 5, (SILVER[0], SILVER[0], SILVER[2], SILVER[3]), rays=6, reach=6, core=3)


def imp_venom(f, o, i):
    """Venom Arrow's hit: a green flash and a splash of venom thrown out, dripping down."""
    burst(f, o, i, 7, (VENOM[0], VENOM[1], VENOM[2], VENOM[3]), rays=7, reach=8, core=4, ring_at=9)
    if 2 <= i <= 6:
        bl = {}
        for k in range(6):
            a = 2 * math.pi * k / 6 + 0.5
            r = 3 + i * 1.5
            q = (o[0] + r * math.cos(a), o[1] + r * 0.8 * math.sin(a) + (i - 2) * 0.9)
            disc(bl, q, max(0.6, 1.6 - (i - 2) * 0.25), VENOM[2] if k % 2 else VENOM[3])
        f.glow({q: fade(c, 240 if i < 6 else 140) for q, c in bl.items()})


def imp_stuck(f, o, i):
    """An arrow from the sky sticks in the ground, quivers and fades."""
    n = 8
    lean = [0, 1, -1, 1, 0, 0, 0, 0][i]
    a = math.radians(-90 + lean * 6)
    u = (math.cos(a), math.sin(a))
    head = (o[0], o[1] + 1)
    tail = at(head, u, 8)
    cells = {}
    line(cells, head, tail, WOOD[1])
    line(cells, at(tail, u, -1.5), at(tail, u, 1, 1.5), FLETCH[1])
    line(cells, at(tail, u, -1.5), at(tail, u, 1, -1.5), FLETCH[1])
    if i < n - 2:
        f.piece(cells)
    else:
        f.glow({q: fade(c, 150 if i == n - 2 else 70) for q, c in cells.items()})
    if i < 4:                                   # a dust puff at the foot
        dust = {}
        for k in (-1, 1):
            for r in range(1, 2 + i):
                dust[(px(o)[0] + k * (r + 1), px(o)[1] + 1 - (r > 2))] = fade('#C8B89A', 220 - i * 40)
        f.glow(dust)


def imp_starfall(f, o, i):
    burst(f, o, i, 7, (SILVER[0], SILVER[1], SILVER[2], SILVER[3]), rays=8, reach=9, core=4, ring_at=10)
    if 1 <= i <= 4:
        f.glow(star({}, o, 5 - abs(i - 2), fade(SILVER[0], 240), '#FFFFFF'))


def imp_riptide(f, o, i):
    """Riptide Lance hits: a burst of white water, a whirl of current round the target, a crown of
    spray thrown out and raining back."""
    n = 9
    if i == 0:
        f.glow(disc(disc({}, o, 5, TIDE[1]), o, 3, TIDE[0]))
        return
    wh = {}                                             # the whirl round the target, turning
    if i <= 7:
        r = 9 + i * 2
        for k in range(36):
            a = 2 * math.pi * k / 30 + i * 0.7
            if (k + i) % 6 < 4:
                wh[px((o[0] + r * math.cos(a), o[1] + 4 + r * 0.42 * math.sin(a)))] = TIDE[1] if k % 2 else TIDE[2]
        f.glow({q: fade(c, 255 if i < 6 else 150) for q, c in wh.items()})
    if i <= 3:                                          # the burst of white water
        bl = {}
        r = (0, 8, 11, 9)[i]
        disc(bl, o, r, TIDE[2])
        disc(bl, (o[0] - 1, o[1] - 1), r - 2, TIDE[1])
        disc(bl, (o[0] - 1.5, o[1] - 1.5), max(1, r - 4.5), TIDE[0])
        f.piece(bl, TIDE[4]) if i < 3 else f.glow({q: fade(c, 170) for q, c in bl.items()})
    cr = {}                                             # the crown: blobs thrown up and out, falling back
    for k in range(9):
        a = math.radians(-170 + k * 20)
        r = 6 + i * 2.8
        q = (o[0] + r * math.cos(a), o[1] + r * 0.9 * math.sin(a) + i * i * 0.4)
        disc(cr, q, max(0.8, 2.4 - i * 0.18), TIDE[0] if k % 2 else TIDE[1])
    f.glow({q: fade(c, 255 if i < 7 else 140) for q, c in cr.items()})


def imp_bomb(f, o, i):
    """Ember explosion: a white flash, a fireball, smoke rings and flying embers."""
    n = 8
    cells = {}
    if i == 0:
        disc(cells, o, 4, EMBER[0])
        f.glow(cells)
        return
    if i <= 3:
        r = [0, 7, 10, 11][i]
        disc(cells, o, r, EMBER[2])
        disc(cells, (o[0] - 1, o[1] - 1), r - 2.5, EMBER[1])
        disc(cells, (o[0] - 1.5, o[1] - 1.5), max(1, r - 5.5), EMBER[0])
        f.glow(cells)
    # smoke puffs round the edge, rising
    sm = {}
    for k in range(8):
        a = 2 * math.pi * k / 8 + 0.4
        r = 8 + i * 1.4
        q = (o[0] + r * math.cos(a), o[1] + r * 0.7 * math.sin(a) - i * 0.8)
        disc(sm, q, max(0.8, 3.2 - abs(i - 4) * 0.5), '#5A4A50' if k % 2 else '#7A6A6E')
    if i >= 2:
        f.glow({q: fade(c, 230 if i < 6 else 140) for q, c in sm.items()})
    # embers flying out
    em = {}
    for k in range(10):
        a = 2 * math.pi * k / 10
        r = 4 + i * 2.4
        q = (o[0] + r * math.cos(a), o[1] + r * math.sin(a) + i * i * 0.08)
        em[px(q)] = EMBER[0] if k % 3 == 0 else EMBER[1]
    if i >= 2:
        f.glow({q: fade(c, 255 if i < 6 else 150) for q, c in em.items()})


def _crystal(cells, b, h, w, lean, cols):
    """An ice crystal standing on b: a long six-sided prism with a pointed top, leaning by `lean`."""
    top = (b[0] + lean * h, b[1] - h)
    for y in range(int(h) + 1):
        t = y / max(1, h)
        x0 = b[0] + lean * y
        half = w if t < 0.7 else w * (1 - t) / 0.3
        for x in range(-int(half + 0.5), int(half + 0.5) + 1):
            cells[px((x0 + x, b[1] - y))] = cols[2] if x > half * 0.3 else cols[1] if x > -half * 0.4 else cols[0]
    cells[px(top)] = cols[0]


def imp_comet(f, o, i):
    """Frost Comet lands and shatters: a white flash, a frost ring rolling out over the ground, a
    cluster of ice crystals bursting up, cracking, then flying apart in shards, cold mist left."""
    n = 12
    g = (o[0], o[1] + 10)                               # the ground under the hit
    if i <= 2:                                          # the flash
        fl = {}
        r = (7, 13, 10)[i]
        disc(fl, o, r, fade(FROST[1], 230))
        disc(fl, o, r * 0.6, FROST[0])
        f.glow(fl)
    if 1 <= i <= 10:                                    # the frost ring on the ground, and the frosted crater
        r = min(30, 8 + i * 4)
        f.glow(disc({}, g, min(16, 6 + i * 2), fade(FROST[2], 110 if i < 8 else 60), squash=0.45))
        f.glow(ring({}, g, r, fade(FROST[1] if i < 6 else FROST[2], 250 - i * 18), squash=0.45,
                    gap=2 if i > 6 else 0))
    spikes = ((-12, 0, 13, -0.35), (-5, -3, 22, -0.12), (3, -2, 26, 0.08), (11, 0, 17, 0.3),
              (-8, 4, 11, -0.25), (7, 4, 14, 0.2), (0, 5, 9, 0.0))
    if 2 <= i <= 7:                                     # the crystals burst up, then crack
        cr = {}
        grow = min(1.0, (i - 1) / 3)
        for dx, dy, h, lean in spikes:
            _crystal(cr, (g[0] + dx, g[1] + dy - 6), h * grow, 2.6 if h > 15 else 2.0, lean,
                     (FROST[0], FROST[1], FROST[2]))
        if i >= 6:                                      # cracks of light running through them
            for dx, dy, h, lean in spikes:
                for y in range(2, int(h) - 2, 3):
                    cr[px((g[0] + dx + lean * y + (1 if y % 2 else -1), g[1] + dy - 6 - y))] = '#FFFFFF'
        f.piece(cr, ICE_INK)
    if i >= 8:                                          # shattered: shards fly out and fall, tumbling
        t = i - 7
        sh = {}
        for k, (dx, dy, h, lean) in enumerate(spikes):
            for m in range(4):
                a = math.radians(-90 + (dx * 4) + (m - 1.5) * 32)
                y0 = h * (m + 0.5) / 4
                q = (g[0] + dx + lean * y0 + math.cos(a) * t * 4.5,
                     g[1] + dy - 6 - y0 + math.sin(a) * t * 3.5 + t * t * 1.1)
                spin = [(1, 0), (1, 1), (0, 1), (-1, 1)][(t + k + m) % 4]
                sh[px(q)] = FROST[0] if m % 2 else FROST[1]
                sh[px((q[0] + spin[0], q[1] + spin[1]))] = FROST[2]
        f.glow({q: fade(c, 255 if i < 11 else 150) for q, c in sh.items()})
        mi = {}                                         # cold mist where they stood
        for k in range(6):
            q = (g[0] - 15 + k * 6, g[1] - 3 - t * 1.2 + (k % 2) * 2)
            disc(mi, q, 3 + t * 0.4, fade(FROST[1], max(0, 150 - t * 30)))
        f.glow(mi)


def imp_mine(f, o, i):
    """A clockwork mine goes off: a white flash, a fireball, a ring of fire running over the ground,
    brass shrapnel and a puff of smoke."""
    g = (o[0], o[1] + 6)
    if i == 0:
        f.glow(disc(disc({}, o, 5, EMBER[1]), o, 3, EMBER[0]))
        return
    if i <= 4:
        r = (0, 7, 9, 8, 5)[i]
        fb = {}
        disc(fb, o, r, EMBER[2])
        disc(fb, (o[0] - 1, o[1] - 1), r - 2.5, EMBER[1])
        disc(fb, (o[0] - 1.5, o[1] - 1.5), max(1, r - 5), EMBER[0])
        f.glow({q: fade(c, 255 if i < 4 else 170) for q, c in fb.items()})
    if 1 <= i <= 6:
        f.glow(ring({}, g, 5 + i * 2.6, fade(EMBER[1] if i < 4 else EMBER[2], 250 - i * 30), squash=0.45,
                    gap=2 if i > 4 else 0))
    if 2 <= i <= 7:
        sh = {}
        for k in range(8):
            a = 2 * math.pi * k / 8 + 0.3
            r = 4 + i * 2.6
            q = (o[0] + r * math.cos(a), o[1] + r * 0.8 * math.sin(a) + (i - 2) ** 2 * 0.3)
            sh[px(q)] = MINE[1] if k % 2 else MINE[0]
        f.glow({q: fade(c, 255 if i < 7 else 140) for q, c in sh.items()})
    if i >= 4:
        sm = {}
        disc(sm, (o[0] + 1, o[1] - 2 - (i - 4) * 2), 2.5 + (i - 4) * 0.6, '#6A5A5E')
        f.glow({q: fade(c, 200 - (i - 4) * 45) for q, c in sm.items()})


def imp_ballista(f, o, i):
    burst(f, o, i, 6, (EMBER[0], STEEL[0], EMBER[1], EMBER[2]), rays=10, reach=10, core=4.5,
          sparkles=((-6, -5), (6, -4)), debris=splinters)


# ---------------------------------------------------------------------------
# The catalogue
# ---------------------------------------------------------------------------
def imp_slash(f, o, i):
    """A melee hit (sword, daggers): a white cut across the target, a star flash, sparks."""
    burst(f, o, i, 5, (STEEL[0], '#FFF6C8', '#FFE070', '#E8B848'), rays=6, reach=7, core=3)
    if i <= 2:              # the cut itself, a bright streak at an angle
        u = vec(-30)
        n = (4, 7, 6)[i]
        cells = {}
        line(cells, at(o, u, -n), at(o, u, n), STEEL[0])
        line(cells, at(o, u, -n + 2, 1), at(o, u, n - 2, 1), '#FFE070')
        f.glow({q: fade(c, (255, 255, 150)[i]) for q, c in cells.items()})


def imp_fox(f, o, i):
    """A spirit fox's bite: three claw streaks of hearth light and a flash."""
    burst(f, o, i, 6, (HEARTH[0], HEARTH[1], HEARTH[2], HEARTH[3]), rays=8, reach=8, core=4)
    if i <= 3:
        u = vec(-55)
        cells = {}
        n = (5, 9, 9, 7)[i]
        for k in (-3, 0, 3):
            line(cells, at(o, u, -n, k), at(o, u, n, k), HEARTH[0] if i < 2 else HEARTH[2])
            line(cells, at(o, u, -n + 2, k + 1), at(o, u, n - 2, k + 1), HEARTH[3])
        f.glow({q: fade(c, (255, 255, 220, 140)[i]) for q, c in cells.items()})


def imp_smash(f, o, i):
    """A heavy hit (axe, maul): a big flash, frost shards and dust thrown out."""
    burst(f, o, i, 6, (FROST[0], FROST[0], FROST[2], FROST[3]), rays=8, reach=10, core=5, ring_at=8)
    if 1 <= i <= 4:
        d = {}
        for k in range(6):
            a = 2 * math.pi * k / 6 + 0.3
            r = 3 + i * 2.2
            q = (o[0] + r * math.cos(a), o[1] + r * math.sin(a) * 0.7 + (i - 1) * 0.6)
            d[px(q)] = FROST[1] if k % 2 else FROST[2]
            d[px((q[0], q[1] - 1))] = FROST[0]
        f.glow({q: fade(c, 255 if i < 4 else 150) for q, c in d.items()})


IMPACTS = {imp.name: imp for imp in [
    Impact('arrow-hit', imp_arrow, 6),
    Impact('bolt-hit', imp_bolt, 6),
    Impact('light-hit', imp_light, 6),
    Impact('shadow-hit', imp_shadow, 6),
    Impact('flare-hit', imp_flare, 7, size=40),
    Impact('pierce-hit', imp_pierce, 5),
    Impact('venom-hit', imp_venom, 7, size=40),
    Impact('arrow-stuck', imp_stuck, 8, fps=10),
    Impact('starfall-hit', imp_starfall, 7, size=40),
    Impact('riptide-hit', imp_riptide, 9, size=64),
    Impact('bomb-blast', imp_bomb, 8, size=48),
    Impact('comet-burst', imp_comet, 12, size=80),
    Impact('ballista-hit', imp_ballista, 6, size=40),
    Impact('mine-blast', imp_mine, 8, size=48),
    Impact('slash-hit', imp_slash, 5),
    Impact('smash-hit', imp_smash, 6, size=40),
    Impact('fox-hit', imp_fox, 6, size=40),
]}

PROJECTILES = [
    Projectile('arrow', 'Arrow', 'Archer: basic attack (bow)', draw_arrow, 2, lead=7, speed=12,
               impact='arrow-hit'),
    Projectile('bolt', 'Crossbow bolt', 'Artificer: basic attack (crossbow)', draw_bolt, 3, lead=6,
               speed=14, impact='bolt-hit'),
    Projectile('light-bolt', 'Light bolt', 'Mage: basic attack (staff)', draw_light_bolt, 4, lead=6,
               speed=9, impact='light-hit'),
    Projectile('shadow-bolt', 'Shadow bolt', 'Shadows: the Shooter archetype', draw_shadow_bolt, 4, lead=4,
               speed=4.5, impact='shadow-hit', notes='slower than Lio runs, so it can be walked out of'),
    Projectile('flare-arrow', 'Flare arrow', 'Story Art Flare Slash, with a bow', draw_flare_arrow, 2,
               size=40, lead=8, speed=13, impact='flare-hit'),
    Projectile('flare-bolt', 'Flare bolt', 'Story Art Flare Slash, with a staff or crossbow', draw_flare_bolt,
               4, lead=6, speed=11, impact='flare-hit'),
    Projectile('piercing-shot', 'Piercing Shot', 'Archer Art I', draw_piercing, 2, size=48, lead=10, speed=16,
               impact='pierce-hit', pierce=True, notes='passes through every enemy in a line'),
    Projectile('venom-arrow', 'Venom Arrow', 'Archer Art III', draw_venom, 3, size=40, lead=8,
               speed=12, impact='venom-hit',
               notes='where it hits, the venom cloud opens on the ground (arts.json: venom-cloud)'),
    Projectile('volley-arrow', 'Volley arrow', 'Archer Art II', draw_volley, 2, lead=6, speed=14,
               impact='arrow-hit', notes='5 in a fan, 15 degrees apart, centred on the aim'),
    Projectile('starfall-arrow', 'Starfall arrow', 'Archer Affinity Art (Elves): Starfall Volley',
               draw_starfall, 2, size=40, lead=8, dirs=1, fixed_dir=90.0, speed=14, impact='starfall-hit',
               notes='falls straight down from the sky; every crit spawns another'),
    Projectile('riptide-lance', 'Riptide Lance', 'Mage Art I', draw_riptide, 4, size=88, lead=24, speed=12,
               impact='riptide-hit', chain=3,
               notes='Tide: Soaks what it hits, then leaps from that hit to the nearest enemy not yet hit '
                     '(within 4 tiles), up to 3 enemies in all'),
    Projectile('frost-comet', 'Frost Comet', 'Mage Art II', draw_frost_comet, 6, size=112, lead=30, dirs=1,
               fixed_dir=COMET_DEG, speed=13, impact='comet-burst',
               notes='falls out of the sky onto the target: it starts about 10 tiles up and comes down at '
                     f'{COMET_DEG:.0f} degrees (down and to the right) while the comet-mark tightens on the ground; '
                     'the comet-burst plays on the ground point and Freezes everything within 2 tiles'),
    Projectile('dawn-shield', 'Dawn Shield', 'Knight Art II', draw_dawn_shield, 8, size=40, lead=0, dirs=1, speed=13,
               impact='light-hit',
               notes='thrown from his shield arm: bounces from enemy to enemy (up to 4, within 4 tiles), then flies '
                     'back to him; it spins, so it looks the same every way it flies'),
    Projectile('clockwork-mine', 'Clockwork mine', 'Artificer Art III', draw_mine, 6, size=24, lead=0, dirs=1,
               speed=9, arc=1.5, impact='mine-blast',
               notes='5 tossed from his hand in a lob, a spread over the target area; where each lands the game '
                     'plays mine-armed (arts.json); it blows up in a mine-blast when an enemy comes within half a tile'),
    Projectile('bellows-bomb', 'Bellows Bomb', 'Artificer Art I', draw_bomb, 8, lead=0, dirs=1, speed=7,
               impact='bomb-blast', arc=1.5,
               notes='lobbed: rises about 1.5 tiles and lands on the target; the game draws its ground shadow'),
    Projectile('spirit-fox', 'Spirit fox', 'Assassin Affinity Art (Beastkin): Pack Hunt', draw_spirit_fox, 4,
               size=48, lead=10, speed=13, impact='fox-hit', pierce=True,
               notes='three dash through, a beat apart, from behind Lio along the aim'),
    Projectile('ballista-bolt', 'Ballista bolt', 'Artificer Art II (the turret fires it)', draw_ballista, 2,
               size=48, lead=9, speed=15, impact='ballista-hit', pierce=True),
]
BY_NAME = {p.name: p for p in PROJECTILES}


def projectile_sheet(p):
    s = p.size
    rows = p.angles()
    im = Image.new('RGBA', (s * p.frames, s * len(rows)), (0, 0, 0, 0))
    for r, deg in enumerate(rows):
        for i in range(p.frames):
            im.alpha_composite(p.frame(deg, i), (i * s, r * s))
    return im


def impact_sheet(imp):
    s = imp.size
    im = Image.new('RGBA', (s * imp.frames, s), (0, 0, 0, 0))
    for i in range(imp.frames):
        im.alpha_composite(imp.frame(i), (i * s, 0))
    return im


def catalogue():
    """What the game needs to play them (written next to the sheets as projectiles.json)."""
    return {
        'directions': 'rows: 16 steps of 22.5 degrees from right (east), clockwise on screen; '
                      'one-row sheets fly one way (fixed_dir) or look the same every way',
        'anchor': 'frame centre = the projectile position; the head is `lead` px ahead of it',
        'speed_units': 'tiles per second (a tile is 16 px)',
        'projectiles': {p.name: {
            'title': p.title, 'used_by': p.owner, 'sheet': f'projectiles/{p.name}.png',
            'frame': [p.size, p.size], 'frames': p.frames, 'fps': p.fps, 'rows': len(p.angles()),
            'fixed_dir': p.fixed_dir, 'lead': p.lead, 'speed': p.speed, 'pierce': p.pierce,
            'chain': p.chain or None,
            'lob_height_tiles': p.arc or None, 'impact': p.impact, 'notes': p.notes or None,
        } for p in PROJECTILES},
        'impacts': {imp.name: {'sheet': f'impacts/{imp.name}.png', 'frame': [imp.size, imp.size],
                               'frames': imp.frames, 'fps': imp.fps} for imp in IMPACTS.values()},
    }


# ---------------------------------------------------------------------------
# Previews (art/previews/fx)
# ---------------------------------------------------------------------------
PREVIEW_BG = (88, 110, 82, 255)


def _clip(base, im, x, y):
    x0, y0 = max(0, -x), max(0, -y)
    x1, y1 = min(im.size[0], base.size[0] - x), min(im.size[1], base.size[1] - y)
    if x1 > x0 and y1 > y0:
        base.alpha_composite(im.crop((x0, y0, x1, y1)), (x + x0, y + y0))


def preview_sheet(path, scale=2):
    """Every projectile: 8 of its directions (or its frames, if it flies one way), then its impact."""
    from PIL import ImageDraw
    from lib.px import font
    cell, lab = 48, 210
    rows = []
    for p in PROJECTILES:
        if p.dirs == 1:
            fly = [p.frame(p.fixed_dir or 0, i) for i in range(p.frames)]
        else:
            fly = [p.frame(a, 0) for a in range(0, 360, 45)]
        imp = IMPACTS[p.impact]
        rows.append((p.title, p.owner, fly, [imp.frame(i) for i in range(imp.frames)]))
    cols = max(len(f) for _, _, f, _ in rows) + 1 + max(len(i) for _, _, _, i in rows)
    cs = cell * scale
    im = Image.new('RGBA', (lab + cols * cs + 12, 60 + len(rows) * cs), (226, 230, 222, 255))
    d = ImageDraw.Draw(im)
    title = 'PROJECTILES: flight (8 of 16 directions) and impact'
    d.rounded_rectangle((0, 8, d.textlength(title, font=font(18, True)) + 36, 46), radius=18, fill=(0, 0, 0, 255))
    d.text((18, 15), title, font=font(18, True), fill=(255, 255, 255, 255))
    for r, (title, owner, fly, imps) in enumerate(rows):
        y = 60 + r * cs
        d.text((10, y + cs // 2 - 16), title, font=font(14, True), fill=(30, 30, 36, 255))
        d.text((10, y + cs // 2 + 2), owner, font=font(10), fill=(80, 80, 90, 255))
        for c, fr in enumerate(fly + [None] + imps):
            if fr is None:
                continue
            x = lab + c * cs
            bg = PREVIEW_BG if (r + c) % 2 else (70, 90, 66, 255)
            d.rectangle((x, y, x + cs - 1, y + cs - 1), fill=bg)
            sm = Image.new('RGBA', (cell, cell), (0, 0, 0, 0))
            _clip(sm, fr, (cell - fr.size[0]) // 2, (cell - fr.size[1]) // 2)
            im.alpha_composite(sm.resize((cs, cs), Image.NEAREST), (x, y))
    im.convert('RGB').save(path)


def preview_gif(path, scale=3, ms=70):
    """Every projectile flying across its cell and hitting, side by side."""
    from PIL import ImageDraw
    from lib.px import font
    cw, ch, cols, n_fly, n = 120, 72, 4, 10, 22
    rows = (len(PROJECTILES) + cols - 1) // cols
    pad = 4
    shots = []
    for t in range(n):
        im = Image.new('RGBA', (cols * (cw * scale + pad) + pad, rows * (ch * scale + 18 + pad) + pad),
                       (40, 46, 40, 255))
        d = ImageDraw.Draw(im)
        for k, p in enumerate(PROJECTILES):
            c = Image.new('RGBA', (cw, ch), PREVIEW_BG)
            down = p.dirs == 1 and p.fixed_dir == 90
            start, end = ((cw // 2, -6), (cw // 2, ch - 18)) if down else ((14, ch // 2), (cw - 24, ch // 2))
            imp = IMPACTS[p.impact]
            if t < n_fly:
                f = t / (n_fly - 1)
                x = start[0] + (end[0] - start[0]) * f
                y = start[1] + (end[1] - start[1]) * f
                deg = p.fixed_dir if p.dirs == 1 else 0
                if p.arc:               # a lob: up and over, its shadow on the ground
                    y -= 4 * 22 * f * (1 - f)
                    sh = {(round(x) + dx, end[1] + 4): 1 for dx in range(-3, 4)}
                    for q in sh:
                        if 0 <= q[0] < cw:
                            c.putpixel(q, (60, 76, 56, 255))
                fr = p.frame(deg or 0, t % p.frames)
                _clip(c, fr, round(x - p.size / 2), round(y - p.size / 2))
            elif t - n_fly < imp.frames:
                fr = imp.frame(t - n_fly)
                _clip(c, fr, end[0] - imp.size // 2, end[1] - imp.size // 2)
            x0 = pad + (k % cols) * (cw * scale + pad)
            y0 = pad + (k // cols) * (ch * scale + 18 + pad)
            im.alpha_composite(c.resize((cw * scale, ch * scale), Image.NEAREST), (x0, y0))
            d.text((x0 + 4, y0 + ch * scale + 2), p.title, font=font(14, True), fill=(235, 235, 225, 255))
        shots.append(im.convert('RGB').convert('P', palette=Image.ADAPTIVE, colors=255))
    shots[0].save(path, save_all=True, append_images=shots[1:], duration=ms, loop=0, disposal=2, optimize=False)
