"""The non-human characters of Wickhaven and its woods: Flick, Biscuit, Truffle, Sal and
Old Mother Oak. Same frames as everyone else (64 x 56, ground anchor (32, 46)) except the Oak,
who is a tree (96 x 80, anchor (48, 74)).

    Flick    floating teardrop flame: idle (bob, flicker, embers), walk (drifts, tip trailing,
             sparks behind), talk (arms waving, mouth going). 4 directions.
    Biscuit  the Hendersons' old sheepdog: idle (tail, ear twitch, breathing), walk (trot),
             talk (barks), shake (himself off, once the smoke is gone) and wag. 4 directions.
    Truffle  the confused piglet: idle (sniffing, eyes wandering), walk (trot, bounce),
             talk (oinks). 4 directions.
    Sal      merfolk trader in her wheeled water barrel under a striped awning: idle (the water
             sloshes), walk (the barrel rolls, wheels turning), talk. 4 directions. Her upper
             body is drawn like the townsfolk (npc.py) and set into the barrel.
    Oak      Old Mother Oak, the face in the silver bark: idle (leaves sway, silver leaves
             chime, a blink), talk. Faces the player: one direction.

Every frame is a {(x, y): (r, g, b, a)} map, like figure.render. Left is right mirrored.
"""
import math

from hero import figure
from cast import npc
from hero.figure import W, H, OUT, SHADOW, Canvas, _grid
from cast.companions import _sym

AX, AY = 32, 46


def _rgba(col, a=255):
    return tuple(int(col[i:i + 2], 16) for i in (1, 3, 5)) + (a,)


def _ellipse_shadow(out, cx, cy, rx, ry):
    for y in range(-int(ry) - 1, int(ry) + 2):
        for x in range(-int(rx) - 1, int(rx) + 2):
            if (x / rx) ** 2 + (y / ry) ** 2 <= 1:
                out[(cx + x, cy + y)] = SHADOW


def _hash(x, y, s=0):
    """A stable pseudo-random number in [0, 1) for a pixel (leaf and bark texture)."""
    h = (x * 374761393 + y * 668265263 + s * 2147483647) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) / 2 ** 32


class Beast:
    """name, draw(view, action, i) -> (px, glow, shadow), actions [(name, frames)],
    dirs: the directions it has; size (w, h) and anchor."""

    def __init__(self, name, draw, actions, dirs=tuple(figure.DIRS), size=(W, H), anchor=(AX, AY)):
        self.name, self.draw, self.actions = name, draw, actions
        self.dirs, self.size, self.anchor = list(dirs), size, anchor


def _frames(b, action, direction):
    n = dict(b.actions)[action]
    w, h = b.size
    ax = b.anchor[0]
    out_frames = []
    for i in range(n):
        view = 'right' if direction == 'left' else direction
        px, glow, shadow = b.draw(view, action, i)
        out = {}
        if shadow and figure.BAKE_SHADOW:
            _ellipse_shadow(out, *shadow)
        layer = {}
        for (x, y), (col, a) in (glow or {}).items():
            layer[(x, y)] = _rgba(col, a)
        for (x, y), col in px.items():
            layer[(x, y)] = col if isinstance(col, tuple) else _rgba(col)
        if direction == 'left':
            layer = {(2 * ax - 1 - x, y): c for (x, y), c in layer.items()}
        for (x, y), c in layer.items():
            if 0 <= x < w and 0 <= y < h:
                if c[3] < 255 and (x, y) in out:
                    continue                       # glow doesn't darken over the shadow
                out[(x, y)] = c
        out_frames.append(out)
    return out_frames


def image(cells, size):
    from PIL import Image
    im = Image.new('RGBA', size, (0, 0, 0, 0))
    for (x, y), c in cells.items():
        if c[3] < 255:                     # proper 'over' blend, so glows stay their colour
            b = im.getpixel((x, y))
            a, ba = c[3] / 255, b[3] / 255
            oa = a + ba * (1 - a)
            rgb = tuple(int((c[k] * a + b[k] * ba * (1 - a)) / oa) for k in range(3))
            im.putpixel((x, y), rgb + (int(oa * 255),))
        else:
            im.putpixel((x, y), c)
    return im


def _halo(body, col, near=70, far=30, r1=2.3, r2=3.6):
    """Soft glow around a set of cells (outside the outline)."""
    glow = {}
    xs = [x for x, _ in body]
    ys = [y for _, y in body]
    for y in range(min(ys) - 4, max(ys) + 5):
        for x in range(min(xs) - 4, max(xs) + 5):
            if (x, y) in body:
                continue
            d = min(math.hypot(x - bx, y - by) for bx, by in body)
            if d <= 1.01:
                continue
            if d <= r1:
                glow[(x, y)] = (col, near)
            elif d <= r2:
                glow[(x, y)] = (col, far)
    return glow


# ---------------------------------------------------------------------------
# Shaded shapes
# ---------------------------------------------------------------------------
def attach(c, cells, behind=False):
    """Draw a limb so it grows out of what is already drawn: outlined against the empty
    background but with no outline where it meets the body. With `behind`, the body stays in
    front and only the part of the limb that sticks out shows. `behind` may also be a set of
    cells (the body): the limb then goes behind those only, in front of anything else, and
    keeps its outline over anything else."""
    before = dict(c.px)
    if behind is True:
        cells = {q: v for q, v in cells.items() if before.get(q) in (None, OUT)}
    elif behind:
        cells = {q: v for q, v in cells.items() if q not in behind}
    c.part(cells)
    for q, v in list(c.px.items()):
        if v == OUT and q not in cells and before.get(q) not in (None, OUT):
            if not behind or behind is True or q in behind:
                c.px[q] = before[q]
    # an outline pixel boxed in by body and limb on the left, right and top is a notch: fill it
    solid = lambda q: c.px.get(q) not in (None, OUT)
    for (x, y) in {(x + a, y + b) for (x, y) in cells for a, b in ((1, 0), (-1, 0))}:
        if c.px.get((x, y)) == OUT and solid((x - 1, y)) and solid((x + 1, y)) and solid((x, y - 1)):
            c.px[(x, y)] = c.px[(x, y - 1)]


# How square a blob is: |dx|^p + |dy|^p <= 1. 2 is a true ellipse; ~3 a rounded box, closer to the hand-drawn
# and LPC characters' chunkier shapes (see lib/sculpt.py SQUARE for the modelled ones).
BLOB_SQUARE = 3.0


def blob(cx, cy, rx, ry, pal, light=(-0.55, -0.85), shag=0.0, seed=0, bands=(-0.45, 0.1, 0.55)):
    """A filled ellipse shaded by a light from the top-left: pal is light -> dark (len(bands)+1).
    shag roughens the edge (fur)."""
    cells = {}
    for y in range(int(cy - ry) - 2, int(cy + ry) + 3):
        for x in range(int(cx - rx) - 2, int(cx + rx) + 3):
            dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            d = (abs(dx) ** BLOB_SQUARE + abs(dy) ** BLOB_SQUARE) ** (1 / BLOB_SQUARE)
            edge = 1 + shag * (_hash(x, y, seed) - 0.5) * 2 / max(rx, ry)
            if d > edge:
                continue
            lum = dx * light[0] + dy * light[1]           # 1 = facing the light
            v = -lum * 0.8 + d * 0.35 + shag * 0.25 * (_hash(x // 2, y, seed + 1) - 0.5)
            k = sum(v > b for b in bands)
            cells[(x, y)] = pal[min(k, len(pal) - 1)]
    return cells


def _mirror_x(cells, axis=AX):
    return {(2 * axis - 1 - x, y): c for (x, y), c in cells.items()}


# ---------------------------------------------------------------------------
# Flick
# ---------------------------------------------------------------------------
FLICK = {'r': '#E07A3A', 'e': '#E8B04B', 'c': '#FFD66B', 'h': '#FFF3C4', 'd': '#2B2230',
         'm': '#7A2E1A', 't': '#E0605A', 'W': '#FFFFFF'}
FLICK_N = {'idle': 8, 'walk': 8, 'talk': 6}


def _flame(cx, cy, R, L, sway, flick):
    """Teardrop: a round base (radius R at (cx, cy)) narrowing to a tip L above it, bent by
    sway; flick wobbles the two little side tongues. Coloured by heat from the core."""
    cells = {}
    for y in range(int(cy - R - L) - 2, int(cy + R) + 2):
        for x in range(int(cx - R) - 4, int(cx + R) + 5):
            fx, fy = x + 0.5, y + 0.5
            if fy >= cy:
                inside = math.hypot(fx - cx, fy - cy) <= R
                t = 0
            else:
                t = (cy - fy) / L
                if t > 1:
                    continue
                mid = cx + sway * t * t
                w = R * (1 - t) ** 1.25 * (1 + 0.12 * math.sin(t * 9 + flick))
                inside = abs(fx - mid) <= w
            if not inside:
                continue
            heat = math.hypot((fx - cx) / R, (fy - cy - R * 0.25) / (R * 1.15))
            heat = max(heat, t * 1.02 - 0.05)
            col = 'h' if heat < 0.38 else 'c' if heat < 0.72 else 'e' if heat < 0.98 else 'r'
            cells[(x, y)] = FLICK[col]
    return cells


def _flick(view, action, i):
    n = FLICK_N[action]
    bob = round(1.6 * math.sin(2 * math.pi * i / n))
    R, L = 6, 11
    cx, cy = AX, AY - 15 - bob
    if action == 'walk' and view == 'right':
        sway = [-4, -5, -4, -3][i % 4]                      # the tip streams out behind him
        cx += 0
    else:
        sway = [0, 1.5, 0, -1.5][i % 4]
    c = Canvas()
    body = _flame(cx, cy, R, L, sway, i)
    # stubby arms
    arm = ({'idle': [0, 0, 0, -1, -1, 0, 0, 0], 'walk': [0, -1, 0, -1, 0, -1, 0, -1],
            'talk': [0, -3, -3, 0, -1, 0]}[action])[i]
    arm2 = arm if action == 'idle' else -1 - arm if action == 'walk' else [0, 0, -1, -3, -3, 0][i]
    ay = cy + 1
    arms = {}
    for side, lift in ((-1, arm), (1, arm2)):
        x = cx + side * (R + 1) - (1 if side > 0 else 0)
        arms[(x, ay)] = FLICK['e']
        arms[(x + side, ay + (0 if lift == 0 else -1))] = FLICK['c']
        if lift <= -2:
            arms[(x + side, ay - 2)] = FLICK['c']
            arms[(x + 2 * side, ay - 3)] = FLICK['h']
    c.part(arms)
    c.part(body)
    # face: big dark eyes with a glint, a small mouth
    face = {}
    blink = (action == 'idle' and i == 5)
    if view == 'down':
        eyes, mx = (cx - 3, cx + 2), cx - 1
    elif view == 'right':
        eyes, mx = (cx, cx + 3), cx + 2
    else:
        eyes, mx = (), None
    ey = cy - 2
    for x in eyes:
        if blink:
            face[(x, ey + 1)] = FLICK['d']
            face[(x + 1, ey + 1)] = FLICK['d']
        else:
            for q in ((x, ey), (x + 1, ey), (x, ey + 1), (x + 1, ey + 1), (x, ey + 2), (x + 1, ey + 2)):
                face[q] = FLICK['d']
            face[(x, ey)] = FLICK['W']
    if mx is not None:
        my = cy + 2
        if action == 'talk' and i in (1, 3, 4):
            face.update({(mx, my): FLICK['m'], (mx + 1, my): FLICK['m'], (mx + 2, my): FLICK['m'],
                         (mx, my + 1): FLICK['m'], (mx + 1, my + 1): FLICK['t'], (mx + 2, my + 1): FLICK['m']})
        else:
            face.update({(mx, my): FLICK['m'], (mx + 1, my + 1): FLICK['m'], (mx + 2, my): FLICK['m']})
        if view == 'down':                                   # rosy cheeks
            face[(cx - 5, cy + 1)] = FLICK['r']
            face[(cx + 4, cy + 1)] = FLICK['r']
    c.raw(face)
    sparks = {}
    if action == 'walk' and view == 'right':
        for k in range(3):
            t = (i + k * 3) % 8
            sparks[(cx - R - 3 - t, cy + 2 - (t * 3 + k) % 5)] = FLICK['h' if t < 3 else 'c' if t < 6 else 'e']
    else:
        for k in range(2):
            t = (i + k * 4) % 8
            sparks[(cx - 4 + k * 8 + (t % 3) - 1, cy - L - 1 - t)] = FLICK['h' if t < 4 else 'e']
    c.raw({p: v for p, v in sparks.items() if p not in c.px})
    glow = _halo(set(body) | set(arms), '#FFD66B', near=60, far=26, r1=2.5, r2=4.2)
    return c.px, glow, (AX, AY, 5 - 0.7 * max(-bob, 0), 1.5)


# ---------------------------------------------------------------------------
# Biscuit, the Hendersons' old sheepdog
# ---------------------------------------------------------------------------
WHITE = ['#FFFFFF', '#E6ECF0', '#C2C8D1', '#A6AFBC']
GREY = ['#A6AFBC', '#8C95A3', '#6E7684', '#5E6673']
DOG = {'n': '#2B2230', 'N': '#6E6A7A', 't': '#F08A9A', 'T': '#C25A6E', 'm': '#4A3A44', 'k': '#3A3440',
       'W': '#FFFFFF'}
DOG_N = {'idle': 8, 'walk': 8, 'talk': 6, 'shake': 8}


def _trot(i, n=8):
    """Lift of the two diagonal leg pairs over a trot cycle, and the body bounce."""
    a = 1 if i % n in (1, 2) else 0
    b = 1 if i % n in (5, 6) else 0
    return a, b, 1 if a or b else 0


def _fluff_leg(x, top, ground, lift, dx, pal):
    """A shaggy 3 px leg with a paw."""
    cells = {}
    for y in range(top, ground - lift + 1):
        cells[(x + dx, y)] = pal[0]
        cells[(x + dx + 1, y)] = pal[1]
        cells[(x + dx + 2, y)] = pal[2]
    for k in range(3):
        cells[(x + dx + k, ground - lift)] = WHITE[1] if k < 2 else WHITE[2]
    cells[(x + dx - 1, top + 1)] = pal[1]                   # a tuft
    return cells


def _fringe(cells, x0, x1, y0, y1, seed):
    """Shaggy hair hanging over the eyes: light and grey strands."""
    for x in range(x0, x1 + 1):
        ln = y1 - y0 + round(2 * _hash(x, 0, seed)) - 1
        for k, y in enumerate(range(y0, y0 + ln)):
            tip = k == ln - 1
            cells[(x, y)] = GREY[0] if tip else WHITE[2] if (x + seed) % 2 == 0 else WHITE[0] if k < 2 else WHITE[1]
        if _hash(x, 1, seed) < 0.3:
            cells[(x, y0 + ln - 1)] = GREY[1]


# The collar he wore all the while (hound/palette.py has the same colours): the one thing of his that the smoke left alone.
COLLAR = ['#BE2230', '#701228']
BELL = {'h': '#FFEA94', 'G': '#E49C30', 'g': '#864A1C', 'k': '#33201A'}


def _collar(c, row, cx, y, swing=0, bell=True):
    """Its strap, two rows of pixels under his chin: row, how far each column hangs below y from cx - len / 2 on; and the
    bell under the middle of it, `swing` aside."""
    x0 = cx - len(row) // 2
    c.raw({(x0 + k, y + d + j): COLLAR[j] for k, d in enumerate(row) for j in (0, 1)})
    if bell:
        by = y + max(row) + 1 - (abs(swing) > 1)
        c.raw({(cx - 2 + swing + k, by + j): BELL[ch] for j, line in enumerate(('.GG.', 'hhGg', 'GGGg', '.kg.'))
               for k, ch in enumerate(line) if ch != '.'})


UNDER_CHIN = [0, 0, 1, 1, 2, 2, 2, 2, 2, 1, 1, 0, 0]                # from the front
NAPE = [0, 0, 1, 1, 2, 2, 2, 2, 2, 1, 1, 0, 0]                      # from behind, over his shoulders
BESIDE = [-1, 0, 1, 1, 2, 2, 2, 1, 0]                              # from the side


# He shakes himself off (a dog does it some five times a second, the head first, the body after it, the tail last). Per
# drawing, twelve a second: how far the head has rolled (-1 to 1), how far the body has, how low he crouches, how his coat
# stands off him.
SHAKE = [(0, 0, 2, 0), (-.7, 0, 1, .5), (1, -.6, 0, 1), (-1, 1, 0, 1), (1, -1, 0, 1), (-.7, .8, 0, .7), (.2, -.4, -1, 1), (0, 0, 0, .3)]


def _rolled(cells, cy, k, far=3.0):
    """Cells rolled about their middle row: the top goes one way, the chin the other, row by row in whole pixels."""
    out = {}
    for (x, y), col in cells.items():
        out[(x + round(k * far * max(-1, min(1, (cy - y) / 7))), y)] = col
    return out


def _flung(i, cx, cy, wide):
    """What flies off his coat while he shakes: a few hairs, straight out from it and falling."""
    out = {}
    for k in range(9):
        age = i - 1 - k % 5
        if 0 <= age <= 2:
            a = math.radians(200 + 140 * ((k * 5 % 9) / 8))
            r = wide + 3 + 5 * age
            out[(round(cx + r * math.cos(a)), round(cy + r * .75 * math.sin(a) + age * age))] = WHITE[1 + age % 2] if k % 3 else GREY[1]
    return out


def _shaking(view, i):
    """Biscuit shaking himself off: his own parts, rolled."""
    c = Canvas()
    roll, body_roll, low, stand = SHAKE[i]
    shag = 1.6 + 1.2 * stand
    if view == 'right':
        by = AY - 9 + low
        c.part(blob(AX - 12, AY - 13 + low + round(3 * body_roll), 2.6, 2.4, WHITE, shag=1.2 + stand, seed=5 + i))          # the tail
        body = blob(AX - 2, by, 10.5 + stand * .7, 6.5 + stand * .7, GREY, shag=1.5 + 1.2 * stand, seed=3 + i)
        body.update(blob(AX + 4, AY - 8 + low, 5.5, 6, WHITE, shag=1.2 + 1.5 * stand, seed=4 + i))
        c.part(body)
        for x, pal, behind in ((AX - 9, GREY[1:], True), (AX + 2, WHITE[1:], True), (AX - 6, GREY, False), (AX + 5, WHITE, False)):
            attach(c, _fluff_leg(x, AY - 6 + low, AY, 0, 0, pal), behind=behind)
        hx, hy = AX + 7, AY - 17 + low + (1 if low > 0 else 0)
        _collar(c, BESIDE, hx + 1, AY - 12 + low, round(-3 * roll))
        head = blob(hx, hy, 7 + stand * .5, 6.5 + stand * .5, WHITE, shag=1.4 + 1.2 * stand, seed=6 + i)
        head.update(blob(hx + 6, hy + 2.5, 3.5, 2.8, WHITE, shag=0.6, seed=7))
        c.part(head)
        # the ear on this side is thrown up over his head, or down across his cheek; the other one shows when it is up
        if roll > .3:
            c.part(blob(hx - 4, hy - 7, 3.6, 2.2, WHITE[1:] + GREY[1:2], shag=0.9, seed=8))
        elif roll < -.3:
            c.part({(hx - 1, hy - 8): GREY[1], (hx, hy - 8): GREY[0], (hx - 1, hy - 7): GREY[1], (hx, hy - 7): GREY[0], (hx - 2, hy - 7): GREY[1]})
            c.part(blob(hx - 2, hy + 4, 2.4, 3.6, WHITE[1:] + GREY[1:2], shag=0.9, seed=8))
        else:
            c.part({(hx - 1, hy - 7): GREY[1], (hx, hy - 7): GREY[0], (hx - 1, hy - 6): GREY[1], (hx, hy - 6): GREY[0], (hx + 1, hy - 6): WHITE[2]})
            c.part(blob(hx - 3, hy + 2, 2, 3.8, WHITE[1:] + GREY[1:2], shag=0.8, seed=8))
        face, up = {}, -round(2 * roll)
        _fringe(face, hx, hx + 5, hy - 2 + up, hy + 2 + up, 1)
        face = {q: v for q, v in face.items() if q in head}
        ny = hy + 1 - round(roll)
        face.update({(hx + 9, ny): DOG['n'], (hx + 9, ny + 1): DOG['n'], (hx + 8, ny): DOG['n'], (hx + 9, ny - 1): DOG['N'],
                     (hx + 6, hy + 4): DOG['k'], (hx + 7, hy + 4): DOG['k'], (hx + 8, hy + 3): DOG['k']})
        c.raw(face)
        c.raw({q: v for q, v in _flung(i, AX, AY - 13, 13).items() if q not in c.px})
        return c.px, None, (AX - 1, AY, 12, 2.2)
    back = view != 'down'
    hx, hy = AX, AY - 18 + low + (1 if low > 0 else 0)

    def head():
        # the ears are flung out level by the spin, the one on the side that comes up higher than the other
        for side in (-1, 1):
            if stand > .4:
                c.part(blob(hx + side * 10, hy - 1 + side * 3 * roll, 3.6, 2.4, GREY, shag=0.9, seed=8 + side))
        if stand <= .4:
            c.part({(hx - 7, hy - 6): GREY[1], (hx - 6, hy - 6): GREY[0], (hx - 7, hy - 5): GREY[1],
                    (hx - 6, hy - 5): GREY[0], (hx - 5, hy - 5): GREY[1], (hx - 8, hy - 4): GREY[2]})
            c.part(blob(hx + 8, hy + 1, 2.3, 4.5, GREY, shag=0.8, seed=8))
        skull = _rolled(blob(hx, hy, 8.5 + stand * .5, 7, WHITE, shag=shag, seed=6 + i), hy, roll)
        c.part(skull)
        if back:
            return
        face = {}
        _fringe(face, hx - 6, hx + 5, hy - 3, hy + 1, 2 + i % 2)
        face.update({(hx - 2, hy + 2): DOG['n'], (hx - 1, hy + 2): DOG['N'], (hx, hy + 2): DOG['n'], (hx + 1, hy + 2): DOG['n'],
                     (hx - 1, hy + 3): DOG['n'], (hx, hy + 3): DOG['n'], (hx - 2, hy + 4): DOG['k'], (hx + 1, hy + 4): DOG['k'],
                     (hx - 1, hy + 4): WHITE[1], (hx, hy + 4): WHITE[1]})
        c.raw({q: v for q, v in _rolled(face, hy, roll).items() if q in skull})

    def trunk():
        coat = blob(AX, AY - 9 + low, 9 + stand, 6 + .5 * back, GREY, shag=1.5 + 1.5 * stand, seed=(9 if back else 3) + i)
        c.part(_rolled(coat, AY - 6, body_roll, 2.0))
        if not back:
            c.part(_rolled(blob(AX, AY - 7 + low, 6.5, 5, WHITE, shag=1.4 + stand, seed=4 + i), AY - 5, body_roll, 2.0))
        for x in ((AX - 6, AX + 3) if back else (AX - 5, AX + 2)):
            apart = (1 if x > AX else -1) if low > 0 or stand > .4 else 0           # he braces his legs apart
            attach(c, _fluff_leg(x + apart, AY - 5 + low, AY, 0, 0, GREY[:3] if back else WHITE[:3]), behind=back)
    if back:
        head()
        _collar(c, NAPE, AX, AY - 17 + low, bell=False)
        trunk()
    else:
        trunk()
        _collar(c, UNDER_CHIN, AX, AY - 12 + low, round(-4 * roll))                             # the bell is flung about
        head()
    c.raw({q: v for q, v in _flung(i, AX, AY - 17, 11).items() if q not in c.px})
    return c.px, None, (AX, AY, 9, 2.2)


WAG = -1, 0, 1, 0                                           # which side his tail is on, a drawing each


def _biscuit(view, action, i):
    if action == 'shake':
        return _shaking(view, i)
    c = Canvas()
    walk = action == 'walk'
    la, lb, bounce = _trot(i) if walk else (0, 0, 0)
    breathe = 1 if action == 'idle' and i in (3, 4, 5) else 0
    bark = action == 'talk' and i in (1, 2, 4)
    glad = action == 'wag'                                  # he wags with his whole hind end
    to = WAG[i % 4] if glad else 0
    pant = glad or action == 'idle' and i % 4 in (0, 1)
    hop = 1 if bark else 0
    wag = (i // 2) % 2 if action != 'walk' else i % 2
    ground = AY
    up = -bounce
    if view == 'right':
        # far legs, tail, body, near legs, head
        pom = blob(AX - 12 + wag, AY - 13 + up, 2.6, 2.4, WHITE, shag=1.2, seed=5)            # the pom tail
        if glad:                                            # seen from the side it swings at us and away: down and up
            pom = blob(AX - 13 - (not to), AY - 13 + 4 * to, 2.8, 2.6 + (not to) * 1.4, WHITE, shag=1.2, seed=5 + i)
        if to <= 0:
            c.part(pom)
        body = blob(AX - 2, AY - 9 + up - breathe, 10.5, 6.5, GREY, shag=1.5, seed=3)
        if glad:
            body = blob(AX - 3, AY - 9 + to, 9.5, 6.5, GREY, shag=1.5, seed=3)
        front = blob(AX + 4, AY - 8 + up, 5.5, 6, WHITE, shag=1.2, seed=4)                  # white chest
        body.update(front)
        c.part(body)
        # every leg grows out of the coat: no outline where it meets the body (the far pair
        # tucked behind it, the near pair over it)
        attach(c, _fluff_leg(AX - 9, AY - 6 + up, ground, lb, lb, GREY[1:]), behind=True)
        attach(c, _fluff_leg(AX + 2, AY - 6 + up, ground, la, la, WHITE[1:]), behind=True)
        attach(c, _fluff_leg(AX - 6, AY - 6 + up, ground, la, la, GREY))
        attach(c, _fluff_leg(AX + 5, AY - 6 + up, ground, lb, lb, WHITE))
        if to > 0:
            c.part(pom)
        hx, hy = AX + 7, AY - 17 + up - hop
        _collar(c, BESIDE, hx + 1, AY - 12 + up, -to)
        head = blob(hx, hy, 7, 6.5, WHITE, shag=1.4, seed=6)
        head.update(blob(hx + 6, hy + 2.5, 3.5, 2.8, WHITE, shag=0.6, seed=7))             # muzzle
        c.part(head)
        # the standing ear (behind) and the floppy one
        twitch = action == 'idle' and i in (6, 7)
        c.part({(hx - 1, hy - 7 - twitch): GREY[1], (hx, hy - 7 - twitch): GREY[0], (hx - 1, hy - 6): GREY[1],
                (hx, hy - 6): GREY[0], (hx + 1, hy - 6): WHITE[2]})
        c.part(blob(hx - 3, hy + 2, 2, 3.8, WHITE[1:] + GREY[1:2], shag=0.8, seed=8))
        face = {}
        _fringe(face, hx, hx + 5, hy - 2, hy + 2, 1)
        face[(hx + 9, hy + 1)] = DOG['n']
        face[(hx + 9, hy + 2)] = DOG['n']
        face[(hx + 8, hy + 1)] = DOG['n']
        face[(hx + 9, hy)] = DOG['N']
        if bark:
            for x in range(hx + 4, hx + 10):
                face[(x, hy + 4)] = DOG['m']
            face[(hx + 6, hy + 5)] = DOG['t']
            face[(hx + 7, hy + 5)] = DOG['t']
        else:
            face[(hx + 6, hy + 4)] = DOG['k']
            face[(hx + 7, hy + 4)] = DOG['k']
            face[(hx + 8, hy + 3)] = DOG['k']
            if pant:
                face[(hx + 6, hy + 5)] = DOG['t']
                face[(hx + 7, hy + 5)] = DOG['T']
        c.raw(face)
        shadow = (AX - 1, AY, 12, 2.2)
    elif view == 'down':
        if to:
            c.part(blob(AX + 14 * to, AY - 12, 3, 2.8, WHITE, shag=1.2, seed=5 + i))          # the tail, out beside him
            c.part(blob(AX + 10 * to, AY - 10, 3, 3, GREY, shag=.8, seed=5))
        c.part(blob(AX + 2 * to, AY - 9 + up - breathe, 9, 6, GREY, shag=1.5, seed=3))
        c.part(blob(AX, AY - 7 + up, 6.5, 5, WHITE, shag=1.4, seed=4))                    # chest
        attach(c, _fluff_leg(AX - 5, AY - 5 + up, ground, la, 0, WHITE[:3]))
        attach(c, _fluff_leg(AX + 2, AY - 5 + up, ground, lb, 0, WHITE[:3]))
        _collar(c, UNDER_CHIN, AX, AY - 12 + up, to)
        hx, hy = AX, AY - 18 + up - hop - (glad and not to)
        twitch = action == 'idle' and i in (6, 7)
        # one ear up (his right, our left), one flopped down
        c.part({(hx - 7, hy - 6 - twitch): GREY[1], (hx - 6, hy - 6 - twitch): GREY[0], (hx - 7, hy - 5): GREY[1],
                (hx - 6, hy - 5): GREY[0], (hx - 5, hy - 5): GREY[1], (hx - 8, hy - 4): GREY[2]})
        c.part(blob(hx + 8 + (to > 0), hy + 1, 2.3, 4.5, GREY, shag=0.8, seed=8))
        head = _rolled(blob(hx, hy, 8.5, 7, WHITE, shag=1.6, seed=6), hy, -to / 3)          # he tilts it against his tail
        c.part(head)
        face = {}
        _fringe(face, hx - 6, hx + 5, hy - 3, hy + 1, 2)
        for x in range(hx - 5, hx + 5):                    # a grey parting in the fringe
            if (x + i // 4) % 4 == 0:
                face[(x, hy - 3)] = GREY[1]
        face.update({(hx - 3, hy + 1): DOG['k'], (hx + 2, hy + 1): DOG['k']})     # eyes, just showing
        if action == 'idle' and i in (2, 3):
            face[(hx + 2, hy)] = DOG['W']
        face.update({(hx - 2, hy + 2): DOG['n'], (hx - 1, hy + 2): DOG['n'], (hx, hy + 2): DOG['n'],
                     (hx + 1, hy + 2): DOG['n'], (hx - 1, hy + 3): DOG['n'], (hx, hy + 3): DOG['n'],
                     (hx - 1, hy + 2): DOG['N']})
        if bark:
            for x in range(hx - 3, hx + 3):
                face[(x, hy + 4)] = DOG['m']
                face[(x, hy + 5)] = DOG['m']
            face[(hx - 1, hy + 5)] = DOG['t']
            face[(hx, hy + 5)] = DOG['t']
        else:
            face.update({(hx - 2, hy + 4): DOG['k'], (hx + 1, hy + 4): DOG['k'], (hx - 1, hy + 4): WHITE[1],
                         (hx, hy + 4): WHITE[1]})
            if pant:
                face.update({(hx - 1, hy + 5): DOG['t'], (hx, hy + 5): DOG['T'], (hx - 1, hy + 4): DOG['k'],
                             (hx, hy + 4): DOG['k']})
        c.raw(_rolled(face, hy, -to / 3))
        shadow = (AX, AY, 9, 2.2)
    else:
        hx, hy = AX, AY - 18 + up - hop
        twitch = action == 'idle' and i in (6, 7)
        c.part({(hx - 7, hy - 6 - twitch): GREY[1], (hx - 6, hy - 6 - twitch): GREY[0], (hx - 7, hy - 5): GREY[1],
                (hx - 6, hy - 5): GREY[0], (hx - 5, hy - 5): GREY[1], (hx - 8, hy - 4): GREY[2]})
        c.part(blob(hx + 8, hy + 1, 2.3, 4.5, GREY, shag=0.8, seed=8))
        c.part(blob(hx, hy, 8.5, 7, WHITE, shag=1.6, seed=6))
        _collar(c, NAPE, AX, AY - 17 + up, bell=False)
        c.part(blob(AX + 2 * to, AY - 9 + up - breathe, 9, 6.5, GREY, shag=1.5, seed=9))
        attach(c, _fluff_leg(AX - 6, AY - 5 + up, ground, la, 0, GREY[:3]), behind=True)
        attach(c, _fluff_leg(AX + 3, AY - 5 + up, ground, lb, 0, GREY[:3]), behind=True)
        for side in (-1, 1):                                  # fluffy white trousers
            c.raw({(AX + side * 5 - (side > 0) + dx, AY - 6 + up + dy): WHITE[1 + (dx + dy) % 2]
                   for dx in (-1, 0, 1) for dy in (0, 1) if (AX + side * 5 - (side > 0) + dx, AY - 6 + up + dy) in c.px})
        if glad:                                            # the tail is on our side of him
            c.part(blob(AX + 9 * to, AY - 11 + (not to), 2.8 + 1.2 * (not to), 2.6, WHITE, shag=1.2, seed=5 + i))
        shadow = (AX, AY, 9, 2.2)
    return c.px, None, shadow


# ---------------------------------------------------------------------------
# Truffle, the tiny confused piglet
# ---------------------------------------------------------------------------
PINK = ['#FFD2D6', '#F4A6B0', '#E08A98', '#C46A7C']
SNOUT = ['#FFC0C8', '#F09AA8', '#D87A8A']
PIG = {'n': '#7A3A48', 'M': '#8A6A4A', 'm': '#6A4E36', 'W': '#FFFFFF', 'd': '#2B2230', 'k': '#6A4A50',
       'x': '#F08090', 'o': '#4A2A34'}
LOOK = [(0, 0), (0, 0), (1, 0), (1, 0), (0, 0), (-1, 0), (0, 0), (0, 0)]   # his eyes wander


PIG_FAR = ['#D07C8C', '#B86274', '#9E5062']
HOOF = ['#7A5258', '#5A3A42']


def _hoof(x, top, ground, lift, dx, far=False):
    """A short, chunky 3 px piglet leg, lit from the left, on a dark cloven hoof. Far legs are
    a shade darker so they read as behind."""
    pal = PIG_FAR if far else PINK[1:]
    cells = {}
    gy = ground - lift
    for y in range(top, gy):
        for k in range(3):
            cells[(x + dx + k, y)] = pal[k]
    cells.update({(x + dx, gy): HOOF[0], (x + dx + 1, gy): HOOF[1], (x + dx + 2, gy): HOOF[0]})
    return cells


def _pig_ear(hx, hy, side, inner=True):
    """A floppy ear folded forward, on the left (side -1) or right (+1) of the head."""
    e = {}
    for (dx, dy, k) in ((-6, -7, 1), (-5, -7, 1), (-7, -6, 1), (-6, -6, 0), (-5, -6, 1), (-4, -6, 2),
                        (-7, -5, 2), (-6, -5, 1), (-5, -5, 2), (-6, -4, 3)):
        col = PINK[k] if not (inner and k == 0) else PIG['x']
        e[(hx + dx * -side - (1 if side > 0 else 0), hy + dy)] = col
    return e


PIG_BROWS = {'idle': [(0, 0), (0, 0), (0, 1), (0, 1), (0, 0), (1, 0), (1, 0), (0, 0)]}


def _truffle(view, action, i):
    c = Canvas()
    walk = action == 'walk'
    la, lb, bounce = _trot(i) if walk else (0, 0, 0)
    oink = action == 'talk' and i in (1, 2, 4)
    sniff = action == 'idle' and i in (2, 3)
    up = 1 - bounce - (1 if oink else 0)        # sits low: short little legs
    ground = AY
    curl = (i // 2) % 2
    if view == 'right':
        far = [_hoof(AX - 9, AY - 7 + up, ground, lb, lb, True), _hoof(AX + 5, AY - 7 + up, ground, la, la, True)]
        # curly tail
        c.part({(AX - 11, AY - 10 + up): PINK[2], (AX - 11, AY - 12 + up - curl): PINK[2],
                (AX - 12, AY - 12 + up - curl): PINK[2], (AX - 12, AY - 13 + up - curl): PINK[2],
                (AX - 11, AY - 14 + up - curl): PINK[2]})
        # the floppy ear, behind the crown of the head, tipping forward
        ey0 = AY - 19 + up
        c.part({(AX + 1, ey0): PINK[1], (AX + 2, ey0): PINK[1], (AX + 1, ey0 + 1): PINK[1], (AX + 2, ey0 + 1): PIG['x'],
                (AX + 3, ey0 + 1): PINK[1], (AX + 3, ey0 + 2): PINK[2], (AX + 4, ey0 + 2): PINK[2],
                (AX + 2, ey0 + 2): PINK[2], (AX + 1, ey0 + 2): PINK[2]})
        body = blob(AX - 3, AY - 8 + up, 8, 5.5, PINK)
        head = blob(AX + 4, AY - 11 + up, 6.5, 6, PINK)
        body.update(head)
        c.part(body)
        torso = {q for q, v in c.px.items() if v != OUT}
        for h in far:
            attach(c, h, behind=True)
        attach(c, _hoof(AX - 6, AY - 7 + up, ground, la, la), behind=torso)
        attach(c, _hoof(AX + 2, AY - 7 + up, ground, lb, lb), behind=torso)
        sy = AY - 11 + up + (-1 if oink else 0)
        sn = blob(AX + 11 + (0.5 if sniff else 0), sy + 1, 1.8, 2.3, SNOUT)
        c.part(sn)
        nx = max(x for x, _ in sn)
        c.raw({(nx, sy + 1): PIG['n'], (nx - 1, sy + 2): PIG['M'], (nx - 2, sy + 2): PIG['m']})
        dx, _ = LOOK[i % 8] if action == 'idle' else (0, 0)
        ex, ey = AX + 5, AY - 13 + up
        c.raw({(ex, ey): PIG['d'], (ex + 1, ey): PIG['d'], (ex, ey + 1): PIG['d'], (ex + 1, ey + 1): PIG['d']})
        c.raw({(ex + (1 if dx > 0 else 0), ey): PIG['W']})
        c.raw({(ex - 1, ey - 2 + (1 if dx < 0 else 0)): PINK[3], (ex, ey - 2): PINK[3]})        # puzzled brow
        c.raw({(ex - 1, ey + 3): PIG['x'], (ex, ey + 3): PIG['x']})
        if oink:
            c.raw({(nx - 2, sy + 3): PIG['o'], (nx - 3, sy + 3): PIG['o']})
        else:
            c.raw({(nx - 3, sy + 3): PINK[3]})
        c.raw({(AX - 6, AY - 6 + up): PIG['M'], (AX - 5, AY - 6 + up): PIG['m'], (AX - 5, AY - 7 + up): PIG['M']})
        shadow = (AX, AY, 10, 2)
    else:
        legs = [_hoof(AX - 5, AY - 7 + up, ground, la, 0), _hoof(AX + 2, AY - 7 + up, ground, lb, 0)]
        hx, hy = AX, AY - 13 + up
        if view == 'down':
            c.part(_pig_ear(hx, hy, -1) | _pig_ear(hx, hy, 1))
            whole = blob(AX, AY - 8 + up, 8, 5.5, PINK)
            whole.update(blob(hx, hy, 7.5, 6.2, PINK))           # one round piglet, no seam
            c.part(whole)
            for h in legs:
                attach(c, h, behind=True)
            sy = hy + 2 + (-1 if oink else 0)
            sn = blob(hx, sy + 0.5, 3.2, 2.4, ['#FFD0D6', '#F8B0BA'], bands=(0.2,))
            rim = {q: '#B05468' for q in sn if any((q[0] + a, q[1] + b) not in sn
                                                   for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
            c.raw(sn | rim)
            face = {(hx - 2, sy): PIG['n'], (hx + 1, sy): PIG['n'], (hx - 1, sy + 1): PIG['M'],
                    (hx, sy + 2): PIG['m'], (hx + 2, sy + 1): PIG['M'], (hx - 2, sy + 2): PIG['M']}
            dx, _ = LOOK[i % 8] if action == 'idle' else (0, 0)
            # big glossy eyes; the glints don't agree on where to look
            for k, ex in enumerate((hx - 5, hx + 3)):
                face.update({(ex, hy - 2): PIG['d'], (ex + 1, hy - 2): PIG['d'], (ex, hy - 1): PIG['d'],
                             (ex + 1, hy - 1): PIG['d'], (ex, hy - 3): PIG['d'], (ex + 1, hy - 3): PIG['d']})
                gx = ex + (k if dx == 0 else (1 if dx > 0 else 0))
                face[(gx, hy - 3)] = PIG['W']
            # puzzled brows: one up, one down
            b1, b2 = PIG_BROWS['idle'][i % 8] if action == 'idle' else (0, 0)
            face.update({(hx - 6, hy - 5 - b1): PINK[3], (hx - 5, hy - 5 - b1): PINK[3],
                         (hx + 3, hy - 4 - b2): PINK[3], (hx + 4, hy - 5 - b2): PINK[3]})
            face.update({(hx - 7, hy): PIG['x'], (hx - 6, hy): PIG['x'], (hx + 5, hy): PIG['x'], (hx + 6, hy): PIG['x']})
            if oink:
                face.update({(hx - 1, sy + 3): PIG['o'], (hx, sy + 3): PIG['o']})
            else:
                face.update({(hx - 1, sy + 3): PINK[3]})
            if sniff:
                face.update({(hx - 4, sy + 1): '#E6ECF0', (hx + 4, sy): '#E6ECF0'})
            c.raw(face)
        else:
            c.part(_pig_ear(hx, hy, -1, False) | _pig_ear(hx, hy, 1, False))
            c.part(blob(hx, hy, 7.5, 6.2, PINK))
            c.part(blob(AX, AY - 8 + up, 8, 5.8, PINK))
            for h in legs:
                attach(c, h, behind=True)
            ty = AY - 13 + up
            ty = AY - 10 + up
            dk = '#A04A5E'
            c.raw({(AX, ty + 1): dk, (AX, ty): dk, (AX + 1, ty - 1 - curl): dk, (AX + 2, ty - 1 - curl): dk,
                   (AX + 3, ty - 2 - curl): dk, (AX + 2, ty - 3 - curl): dk, (AX + 1, ty - 3 - curl): dk,
                   (AX, ty - 2 - curl): dk, (AX + 1, ty - 2 - curl): PINK[0], (AX + 2, ty - 2 - curl): PINK[1]})
            c.raw({(AX + 4, AY - 6 + up): PIG['M'], (AX + 5, AY - 6 + up): PIG['m']})
        shadow = (AX, AY, 8, 2)
    return c.px, None, shadow


# ---------------------------------------------------------------------------
# Sal, in her barrel chair
# ---------------------------------------------------------------------------
def _sal_char():
    """Stout older merfolk woman: blue-grey scaled skin, silver-streaked green hair in a bun with
    a fishbone pin, teal fin-ears, a wry smile. Rust knitted shawl over a sea-blue blouse, a
    string of shells."""
    front = _sym([
        ".........ooo",   # 0  the bun
        "........oHSH",   # 1
        "........ohHh",   # 2
        "......ooojhj",   # 3
        ".....ohHSHHH",   # 4  silver streaks
        "....ohHhSHhH",   # 5
        "...ohhHShhhh",   # 6
        "...ohhhsssss",   # 7
        "..oohhsbbsss",   # 8  silver brows
        ".oFohsssssss",   # 9  fin-ears
        ".oFFohslllss",   # 10
        "..oFohsWEdss",   # 11
        "...oohcscsss",   # 12 scales on the cheeks
        "....okscsssk",   # 13
        ".....okssssm",   # 14
        "......okkkkm",   # 15 wry smile
        ".......ooooo",   # 16
    ], [(7, 2, "P"), (16, 2, "PPP"), (17, 1, "P"), (17, 3, "P"), (13, 15, "kk"), (12, 14, "s")])
    pal = dict(npc.EYES)
    pal.update({'s': '#7AA6A2', 'k': '#5A8482', 'c': '#5F8E8A', 'x': '#8AB4B0', 'n': '#5A8482',
                'H': '#6E8E56', 'h': '#557043', 'j': '#3E5230', 'S': '#C8D0D8', 'P': '#DDE4EA',
                'F': '#5EB8C8', 'f': '#2E8494', 'b': '#C2C8D1', 'E': '#2E7A7A', 'e': '#2E7A7A',
                'm': '#7A4A5A',
                # rust knitted shawl, sea-blue blouse, shells
                'K': '#C8703A', 'q': '#9E5228', 'T': '#3E7CA8', 't': '#2E5C80', 'u': '#22445E',
                'M': '#F6EEE0', 'Z': '#F08870'})
    side = npc.side_head([(5, 0, "HH"), (4, 1, "HSHH"), (5, 2, "PPP"), (3, 1, "P"), (8, 2, "S"), (6, 3, "S"),
                          (5, 8, "FF"), (4, 9, "FfF"), (5, 10, "Ff"), (11, 12, "c"), (13, 13, "c"),
                          (14, 12, "m")])
    back = npc.back_head([(6, 0, "HHHH"), (5, 1, "HSHHhH"), (4, 2, "PPhHhPP"), (7, 4, "S"), (9, 6, "S"),
                          (0, 8, "F"), (0, 9, "f"), (15, 8, "F"), (15, 9, "f")])
    slots = dict(A='#C8703A', a='#9E5228', g='#7AA6A2', P='#3E7CA8', p='#2E5C80', B='#3E7CA8', N='#2E5C80')
    torso_front = [
        "qKqKKqKqKq",     # knitted shawl
        "KqMKZKMqKK",     # shells on a string
        "qKKTTTTKKq",
        "KKTTtTTTKK",
        "KKTTTTTTKK",
        "KqTTTTTTqK",
        "KKTTTTTTKK",
        "KKTTTTTTKK",
        "uuuuuuuuuu",
        "uuuuuuuuuu",
    ]
    torso_side = [
        "..qKqKq...",
        ".KqKKqKK..",
        "qKKqKKqKTT",
        "KKqKKqKTTZ",
        "KqKKqKKTTT",
        "KKqKKqKTTT",
        "KqKKqKKTTT",
        "KKqKKqKTTT",
        "uuuuuuuuuu",
        "uuuuuuuuuu",
    ]
    torso_back = [
        "qKqKKqKqKq",
        "KqKKqKKqKK",
        "qKKqKKqKKq",
        "KqKKqKKqKK",
        "qKKqKKqKKq",
        "KqKKqKKqKK",
        ".KqKKqKKq.",
        "TTTTTTTTTT",
        "uuuuuuuuuu",
        "uuuuuuuuuu",
    ]
    ch = npc._char('Sal', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
                   weapon=npc.empty_hand, boots=3)
    return npc._with_mouth(ch, [(11, 15, "oo")], [(14, 12, "l")])


SAL_LIFT = 8                       # her body sits this much higher, in the barrel
SAL_CUT = figure.GY + 24              # rows below this (her legs) are inside the barrel
RIM = SAL_CUT - SAL_LIFT
OAK_ = {'O': '#9A6A42', 'o': '#7A5232', 'D': '#5A3C24', 'b': '#D89A48', 'B': '#B8742A', 'r': '#E8C070',
        'w': '#4E8AB0', 'W': '#8EC8E0', 'R': '#C23A3A', 'Q': '#8E2A2E', 'C': '#F0E6CC', 'c': '#D2C6A6',
        'h': '#4A3222', 'H': '#6A4A30'}


def _barrel_front(c, x0, x1, top, bottom, slosh, view, pal=None):
    """Staves, two brass bands, the lip; viewed from the front or back."""
    OAK_ = pal or globals()['OAK_']
    cells = {}
    mid = (top + bottom) / 2
    for y in range(top, bottom + 1):
        bulge = 1 if abs(y - mid) < (bottom - top) / 3 else 0
        a, b = x0 - bulge, x1 + bulge
        for x in range(a, b + 1):
            k = (x - a) % 4
            col = OAK_['o'] if k == 0 else OAK_['O']
            if x - a < 2:
                col = OAK_['O'] if k else OAK_['o']
            if b - x < 3:
                col = OAK_['D'] if k == 0 or b - x < 1 else OAK_['o']
            if y in (top + 2, bottom - 2):
                col = OAK_['b'] if (x - a) % 5 else OAK_['r']
                if b - x < 3:
                    col = OAK_['B']
            if y == top:
                col = OAK_['D']
            cells[(x, y)] = col
    c.part(cells)


def _wheel(c, cx, cy, r, turn):
    """Side wheel: rim, four spokes that turn, a brass hub."""
    cells = {}
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d = math.hypot(x - cx, y - cy)
            if d <= r + 0.3:
                cells[(x, y)] = OAK_['h'] if d > r - 1.3 else None
    for k in range(4):
        t = math.pi / 4 * k + turn * math.pi / 8
        for s in range(1, r):
            cells[(round(cx + s * math.cos(t)), round(cy + s * math.sin(t)))] = OAK_['H']
            cells[(round(cx - s * math.cos(t)), round(cy - s * math.sin(t)))] = OAK_['H']
    for q in ((cx, cy), (cx + 1, cy), (cx, cy + 1), (cx + 1, cy + 1)):
        cells[q] = OAK_['b']
    c.part({k: v for k, v in cells.items() if v})


def _awning(c, x0, x1, y0, sag, flap):
    """Red-and-cream striped canopy with a scalloped edge."""
    cells = {}
    for y in range(y0, y0 + 4):
        for x in range(x0, x1 + 1):
            cells[(x, y + (1 if sag and x0 + 3 < x < x1 - 3 and y == y0 else 0))] = \
                (OAK_['R'] if ((x - x0) // 3) % 2 == 0 else OAK_['C']) if y > y0 else OAK_['Q']
    for x in range(x0, x1 + 1):
        if (x - x0 + flap) % 3 != 2:
            cells[(x, y0 + 4)] = OAK_['R'] if ((x - x0) // 3) % 2 == 0 else OAK_['c']
    c.part(cells)


def _basket(c, x, y):
    """A wicker basket of bread hung on the barrel: Sal's trade."""
    c.part(_grid([".LlL.L", "lBbBbBl", "wWwWwWw", "WwWwWwW", ".wWwWw."],
                 {'L': '#E0A858', 'l': '#B8742A', 'B': '#F0C878', 'b': '#C88A40', 'w': '#A07040', 'W': '#C8A060'},
                 x, y))


def _post(c, x, y0, y1):
    c.part({(x, y): OAK_['H'] for y in range(y0, y1 + 1)})


SAL = None
SAL_N = {'idle': 10, 'walk': 8, 'talk': 6}


def _sal_cached():
    global SAL
    if SAL is None:
        SAL = _sal_char()
    return SAL


def _sal_layers(view, action, i, top, bob):
    """The barrel and awning, drawn for down / right / up: (behind her, in front of her)."""
    roll = action == 'walk'
    slosh = i % 4
    flap = i % 3 if roll else (i // 3) % 3
    back, front = Canvas(), Canvas()
    if view in ('down', 'up'):
        lay = back if view == 'down' else front
        _post(lay, AX - 11, 4, top)
        _post(lay, AX + 10, 4, top)
        _awning(lay, AX - 16, AX + 15, 1, False, flap)
        back.part({(x, top - 1): (OAK_['W'] if (x + slosh) % 5 == 0 else OAK_['w'])
                   for x in range(AX - 10, AX + 10)})
        _barrel_front(front, AX - 11, AX + 10, top, AY - 2 - bob, slosh, view)
        if view == 'down':
            _basket(front, AX + 3, top + 4)
        for x in (AX - 13, AX + 12):                         # the wheels, edge on
            side = 1 if x > AX else -1
            front.part({(x, y): OAK_['h'] for y in range(AY - 9 - bob, AY + 1)} |
                       {(x - side, y): OAK_['H'] for y in range(AY - 8 - bob, AY)})
    else:
        _post(back, AX - 10, 4, top)
        _awning(back, AX - 14, AX + 13, 1, False, flap)
        back.part({(x, top - 1): (OAK_['W'] if (x + slosh) % 5 == 0 else OAK_['w'])
                   for x in range(AX - 9, AX + 9)})
        _barrel_front(front, AX - 10, AX + 9, top, AY - 2 - bob, slosh, view)
        _wheel(front, AX - 1, AY - 5, 5, i if roll else 0)
        _basket(front, AX + 8, top + 3)
    return back.px, front.px


class Rider:
    """Someone seated in or on something: their upper body comes from npc.frames (already facing
    the direction), lifted by `lift` and cut at row `cut`; `layers(view, action, i, top, bob)`
    returns the vehicle's cells behind and in front of them, drawn facing right (mirrored for
    left). `extra(view, action, i, top)` adds loose pixels (splashes, snow)."""

    def __init__(self, char, layers, lift, cut, rx=14, bounce=None, extra=None, walk_src='idle'):
        self.char, self.layers, self.lift, self.cut, self.rx = char, layers, lift, cut, rx
        self.bounce = bounce or (lambda action, i: 1 if action == 'walk' and i % 4 in (1, 2) else 0)
        self.extra, self.walk_src = extra, walk_src


def ride_frames(b, action, direction):
    n = dict(b.actions)[action]
    r = b.rider
    ch = r.char() if callable(r.char) else r.char
    src = npc.frames(ch, r.walk_src if action == 'walk' else action, direction)
    out_frames = []
    for i in range(n):
        bob = r.bounce(action, i)
        top = r.cut - r.lift - bob
        view = 'right' if direction == 'left' else direction
        back, front = r.layers(view, action, i, top, bob)
        body = {(x, y - r.lift - bob): col for (x, y), col in src[i % len(src)].items()
                if col != SHADOW and y < r.cut}
        fx = (lambda q: (2 * AX - 1 - q[0], q[1])) if direction == 'left' else (lambda q: q)
        px = {fx(k): _rgba(v) for k, v in back.items()}
        px.update(body)
        px.update({fx(k): _rgba(v) for k, v in front.items()})
        if r.extra:
            px.update({fx(k): _rgba(v) for k, v in r.extra(view, action, i, top).items()})
        out = {}
        if figure.BAKE_SHADOW:
            _ellipse_shadow(out, AX, AY, r.rx, 2.4)
        for (x, y), c in px.items():
            if 0 <= x < W and 0 <= y < H:
                out[(x, y)] = c
        out_frames.append(out)
    return out_frames


def _sal_extra(view, action, i, top):
    px = {}
    if action == 'idle' and i in (2, 3):                     # the water sloshes over the lip
        px[(AX + 4 + i, top - 3 - (i - 2) * 2)] = OAK_['W']
    if action == 'walk' and i % 4 == 3:
        px[(AX - 14, AY - 6)] = OAK_['W']
    return px


# ---------------------------------------------------------------------------
# Old Mother Oak
# ---------------------------------------------------------------------------
OW, OH, OAX, OAY = 96, 80, 48, 74
BARK = ['#C8986A', '#A6774E', '#86593A', '#663F2A', '#45281E']
LEAF = ['#B8D86A', '#6EB04E', '#3E8A48', '#246646', '#163E3A']
MOSS = {'M': '#2E6A3A', 'm': '#5E9E44'}
LICHEN = ['#D4E4B0', '#A8C488', '#7A9A64']
SILV = ['#FFD878', '#E8A040', '#B8742A', '#FFF3C4', '#FFE08A']   # amber glints: lit, unlit, underside, sparkle
GLEAM = ['#E8A040', '#FFD878']
BROW_TIP = '#8CC458'
MOUTH = ['#3A2420', '#22140F', '#7A3A30']
AMBER = '#FFB840'
CROWN = [(48, 17, 13), (33, 20, 11), (63, 20, 11), (22, 29, 9), (74, 29, 9), (39, 9, 9), (57, 9, 9),
         (48, 6, 7), (30, 32, 8), (66, 32, 8), (48, 28, 10), (14, 34, 6), (82, 34, 6), (25, 14, 7),
         (71, 14, 7)]
SILVER = [(27, 14), (40, 5), (60, 9), (71, 19), (16, 31), (82, 30), (52, 21), (35, 26), (63, 29),
          (45, 12), (23, 36), (74, 36), (55, 2), (31, 19), (66, 13), (42, 33), (86, 35), (11, 35)]
ROOTS = [(-1, 18, 3), (1, 18, 3), (-1, 11, 4), (1, 12, 4), (-1, 5, 5), (1, 6, 5)]


def _trunk_half(y):
    """Half width of the trunk at row y: narrow under the crown, broad at the foot."""
    t = max(0, y - 30) / (OAY - 30)
    return 8 + 5 * t ** 1.6


def _oak(view, action, i):
    c = Canvas()
    talk = action == 'talk'
    n = 8 if action == 'idle' else 6
    ph = 2 * math.pi * i / n
    # the leaves are drawn "on twos" (idle) or threes (talk): 4 or 2 poses, each held, so the
    # crown stirs gently instead of churning
    poses = 4 if action == 'idle' else 2
    leaf_ph = 2 * math.pi * (i * poses // n) / poses
    sway = round(math.sin(ph))

    def drift(k):
        """Each clump of leaves sways on its own small loop, out of step with its neighbours,
        so the crown moves like foliage, not like one block. Outer clumps move most; the ones
        over the trunk hardly at all."""
        cx, cy, r = CROWN[k]
        if math.hypot(cx - OAX, cy - 30) < 22:
            return 0, 0                                    # the heart of the crown stays put
        t = leaf_ph + k * 2.39                             # golden-angle phases: no pattern
        if math.sin(t) <= 0.3:
            return 0, 0
        return (1 if cx >= OAX else -1), 0                 # a 1 px lean outward, then back

    moves = [drift(k) for k in range(len(CROWN))]

    def owner(x, y):
        """The front clump at (x, y), for things that ride on the leaves."""
        best = None
        for k, (cx, cy, r) in enumerate(CROWN):
            if math.hypot(x - cx, (y - cy) * 1.1) <= r and (best is None or cy < CROWN[best][1]):
                best = k
        return moves[best] if best is not None else (0, 0)
    # roots: tapering fingers gripping the ground
    roots = {}
    for side, reach, drop in ROOTS:
        x0 = OAX + side * 9
        for k in range(reach + 1):
            t = k / reach
            x = round(x0 + side * k)
            y = round(OAY - 5 + drop * t * t * 0.6 + (2 * t if reach > 12 else 0))
            w = max(1, round(3 * (1 - t)))
            for d in range(w + 1):
                roots[(x, min(OAY, y + d))] = BARK[2 if d == 0 else 3]
    c.part(roots)
    # the bole: silver bark with wavy dark furrows, lit from the left
    trunk = {}
    for y in range(26, OAY + 1):
        hw = _trunk_half(y)
        for x in range(round(OAX - hw), round(OAX + hw) + 1):
            t = (x - (OAX - hw)) / (2 * hw)
            k = 0 if t < 0.12 else 1 if t < 0.35 else 2 if t < 0.75 else 3
            wave = x + round(1.2 * math.sin(y / 3.0 + x))
            if wave % 5 == 0 and _hash(x, y // 2, 1) < 0.8:
                k = min(4, k + 2)                             # furrows
            elif _hash(x, y, 2) < 0.08:
                k = max(0, k - 1)
            trunk[(x, y)] = BARK[k]
    # limbs reaching up into the crown
    for (x0, y0, x1, y1, w) in ((OAX - 3, 32, OAX - 20, 18, 2), (OAX + 3, 32, OAX + 21, 17, 2),
                                (OAX - 1, 30, OAX - 6, 12, 2), (OAX + 2, 30, OAX + 9, 10, 1),
                                (OAX - 12, 25, OAX - 28, 27, 1), (OAX + 13, 24, OAX + 30, 27, 1)):
        for (x, y) in figure._line((x0, y0), (x1, y1)):
            for dx in range(-w, w + 1):
                trunk[(x + dx, y)] = BARK[1 if dx < 0 else 2 if dx == 0 else 3]
    c.part(trunk)
    # the crown: leafy clumps lit from the top-left, each swaying on its own
    crown = {}
    order = sorted(range(len(CROWN)), key=lambda k: -CROWN[k][1])  # low clumps first, the top ones over them
    for kk in order:
        cx, cy, r = CROWN[kk]
        mx, my = moves[kk]
        for y in range(cy - r - 1, cy + r + 2):
            for x in range(cx - r - 1, cx + r + 2):
                d = math.hypot(x + 0.5 - cx, (y + 0.5 - cy) * 1.1)
                if d > r + 1.6 * (_hash(x // 2, y // 2, 3) - 0.5):
                    continue
                lum = ((x - cx) * 0.6 + (y - cy) * 0.8) / r + 0.55 * (_hash(x // 2, y // 2, 4) - 0.5)
                k = 0 if lum < -0.6 else 1 if lum < -0.15 else 2 if lum < 0.3 else 3 if lum < 0.7 else 4
                crown[(x + mx, y + my)] = LEAF[k]
    c.part(crown)
    # silver leaves that chime: they catch the light in turn
    for k, (x, y) in enumerate(SILVER):
        ox, oy = owner(x, y)
        lit = (k + i) % 4 == 0 or (talk and (k + i) % 2 == 0)
        x, y = x + ox, y + oy
        c.raw({(x, y): SILV[0] if lit else SILV[1], (x + 1, y): SILV[1] if lit else SILV[2],
               (x, y + 1): SILV[2]})
        if lit and (k + i) % 6 == 0:
            c.raw({(x, y - 2): SILV[3], (x - 2, y): SILV[3], (x + 2, y): SILV[3], (x, y - 1): SILV[4]})
    # the face in the bark
    face = {}
    fy = 46
    lift = 1 if talk and i in (1, 2, 4) else 0
    blink = (action == 'idle' and i == 5) or (talk and i == 3)
    for side in (-1, 1):
        ex = OAX + side * 5 - (1 if side > 0 else 0)
        # deep-set eyes: a hollow with a heavy lid, crinkled at the corners
        for dx in range(-2, 3):
            face[(ex + dx, fy + 1)] = BARK[4]
            face[(ex + dx, fy + 2)] = BARK[3] if abs(dx) < 2 else BARK[4]
        if blink:
            for dx in range(-2, 3):
                face[(ex + dx, fy + 2)] = BARK[4]
        else:
            face[(ex, fy + 2)] = '#2B2230'
            face[(ex - side, fy + 2)] = '#2B2230'
            face[(ex - side, fy + 1)] = GLEAM[1] if talk else GLEAM[0]   # a gleam in her eye
        face[(ex + 3 * side, fy)] = BARK[3]
        face[(ex + 3 * side, fy + 3)] = BARK[3]
        face[(ex + 2 * side, fy + 4)] = BARK[3]
        # moss eyebrows: bushy, drooping at the outer ends, lifting when she speaks
        for dx in range(-3, 5):
            yb = fy - 1 - lift + (1 if dx * side >= 3 else 0)
            if dx * side == 4:
                yb += 1
            face[(ex + dx, yb)] = MOSS['M']
            if -3 <= dx * side <= 2:
                face[(ex + dx, yb - 1)] = MOSS['m']
            if dx * side in (-2, 0, 1):
                face[(ex + dx, yb - 2)] = BROW_TIP
    # a long knobbly nose
    for y in range(fy, fy + 9):
        face[(OAX - 2, y)] = BARK[1]
        face[(OAX - 1, y)] = BARK[0]
        face[(OAX, y)] = BARK[1] if y < fy + 7 else BARK[2]
        face[(OAX + 1, y)] = BARK[3]
    face.update({(OAX - 3, fy + 8): BARK[3], (OAX + 2, fy + 8): BARK[4], (OAX - 1, fy + 9): BARK[3],
                 (OAX, fy + 9): BARK[4]})
    # cheeks and the smile lines
    for side in (-1, 1):
        face[(OAX + side * 6 - (side > 0), fy + 7)] = BARK[3]
        face[(OAX + side * 6 - (side > 0), fy + 8)] = BARK[3]
        face[(OAX + side * 5 - (side > 0), fy + 9)] = BARK[3]
    my = fy + 11
    if talk and i in (1, 3, 4):
        for dx in range(-3, 3):
            face[(OAX + dx, my)] = MOUTH[0]
            if -3 < dx < 2:
                face[(OAX + dx, my + 1)] = MOUTH[1]
        face[(OAX - 1, my + 1)] = MOUTH[2]
    else:
        for dx in range(-3, 3):
            face[(OAX + dx, my - (1 if dx in (-3, 2) else 0))] = BARK[4]
    c.raw(face)
    # lichen beard: hanging strands, swaying
    beard = {}
    lens = [2, 4, 6, 8, 9, 10, 9, 10, 8, 6, 4, 2]
    for k, ln in enumerate(lens):
        x = OAX - 6 + k
        for d in range(ln):
            bx = x + (sway if d > 5 and k % 2 else 0)
            beard[(bx, my + 2 + d)] = LICHEN[0 if d < 2 else 1 if (k + d) % 3 else 2]
        if k % 2:
            beard.pop((x, my + 2 + ln - 1), None)
    # strands: every third column stops short, so the bark shows between them
    beard = {q: v for q, v in beard.items() if not (q[1] > my + 3 and (q[0] - OAX) % 3 == 1)}
    c.raw(beard)
    # a leaf drifting down
    if action == 'idle':
        # it flutters side to side as it falls, flat then edge-on
        lx, ly = 72 + round(2.5 * math.sin(ph * 2)), 40 + i * 4
        leaf = {(lx, ly): LEAF[1], (lx + 1, ly): LEAF[2]} if i % 2 == 0 else \
            {(lx, ly): LEAF[1], (lx, ly + 1): LEAF[3]}
        c.part(leaf)
    # amber sparkles drifting up around her, each with a soft glow
    glow = {}
    for k, (mx, my0, rise) in enumerate(((14, 58, 10), (24, 68, 12), (78, 62, 11), (86, 48, 9), (8, 44, 8),
                                         (70, 72, 12), (28, 50, 9), (90, 70, 10))):
        t = ((i + k * 3) % n) / n
        x = round(mx + 1.5 * math.sin(2 * math.pi * (t + k / 8)))
        y = round(my0 - rise * t)
        if (x, y) in c.px:
            continue
        bright = (i + k) % 3 == 0 or talk
        c.raw({(x, y): '#FFF3C4' if bright else AMBER})
        if bright:
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                c.px.setdefault(q, '#E8A040')
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                q = (x + dx, y + dy)
                if q not in c.px and abs(dx) + abs(dy) <= 3:
                    glow[q] = (AMBER, 80 if abs(dx) + abs(dy) <= 1 else 35)
    return c.px, glow, (OAX, OAY, 30, 3.5)


def frames(b, action, direction):
    if getattr(b, 'rider', None):
        return ride_frames(b, action, direction)
    return _frames(b, action, direction)


FLICK_B = Beast('Flick', _flick, [('idle', 8), ('walk', 8), ('talk', 6)])
BISCUIT = Beast('Biscuit', _biscuit, [('idle', 8), ('walk', 8), ('talk', 6), ('shake', 8), ('wag', 4)])
TRUFFLE = Beast('Truffle', _truffle, [('idle', 8), ('walk', 8), ('talk', 6)])
SAL_B = Beast('Sal', None, [('idle', 10), ('walk', 8), ('talk', 6)])
SAL_B.rider = Rider(_sal_cached, _sal_layers, SAL_LIFT, SAL_CUT, extra=_sal_extra)
OAK = Beast('Old Mother Oak', _oak, [('idle', 8), ('talk', 6)], dirs=('down',), size=(OW, OH),
            anchor=(OAX, OAY))
BEASTS = [FLICK_B, BISCUIT, TRUFFLE, SAL_B, OAK]
