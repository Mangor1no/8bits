"""The cleansed creatures, as village NPCs (they all come back to defend Wickhaven in Ch 24):
Old Grumbles the troll, the Marshmother, the Forge Warden and Ember. beasts.Beast sprites on
their own frame sizes; idle and talk facing down and to the side (left is right mirrored);
Ember, being small and always about, also walks and has a back view. The empty armour that is left of the Shade
Sentinel is drawn by hand, from the front alone (handdrawn/sentinel/remains.py).
"""
import math

from hero.figure import Canvas, _grid
from cast.beasts import Beast, blob, attach, hand_drawn, _halo, _hash

D = '#2B2230'                       # eye / mouth dark


def _stamp(cells, x, y, r, col):
    for yy in range(int(y - r) - 1, int(y + r) + 2):
        for xx in range(int(x - r) - 1, int(x + r) + 2):
            if math.hypot(xx + 0.5 - x, yy + 0.5 - y) <= r:
                cells[(xx, yy)] = col


def _bez(p0, p1, p2, t):
    a = (1 - t) ** 2
    b = 2 * (1 - t) * t
    c = t * t
    return a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1]


# ---------------------------------------------------------------------------
# Old Grumbles: a huge white shaggy troll in a knitted nightcap, always half asleep
# ---------------------------------------------------------------------------
GW, GH, GAX, GAY = 64, 64, 32, 60
FUR = ['#FFFFFF', '#E6EAF0', '#C8CED8', '#9AA2B0']
TSKIN = ['#C8D0DC', '#AEB8C8', '#8E98AE', '#6E7890']
CAP = {'R': '#C8403A', 'r': '#9A2A2A', 'C': '#F0E6CC', 'c': '#C8BC9E'}


def _nightcap(c, base, mid, tip, r0, sway):
    """A knitted cone from the head (base) flopping over to the pompom at the tip; red and cream
    stripes, a ribbed cream band."""
    cells = {}
    tip = (tip[0], tip[1] + sway)
    for k in range(40):
        t = k / 39
        x, y = _bez(base, mid, tip, t)
        r = r0 * (1 - t) + 1.4 * t
        band = int(t * 6) % 2
        _stamp(cells, x, y, r, CAP['R'] if band == 0 else CAP['C'])
    c.part(cells)
    c.part(blob(tip[0], tip[1] + 1, 3, 3, [CAP['C'], CAP['C'], CAP['c'], CAP['c']], shag=1.2, seed=5))


def _grumbles(view, action, i):
    c = Canvas()
    n = 8 if action == 'idle' else 6
    breathe = 1 if action == 'idle' and i in (3, 4, 5, 6) else 0
    sway = [0, 0, 1, 1, 1, 0, 0, 0][i % 8]
    talk = action == 'talk' and i in (1, 3, 4)
    awake = action == 'talk' or i in (2, 3)          # the lids lift a little now and then
    if view == 'down':
        for fx in (21, 43):
            c.part(blob(fx, GAY - 3, 6.5, 3.5, FUR[1:] + FUR[-1:], shag=1.2, seed=fx))
        for ax in (11, 53):
            c.part(blob(ax, GAY - 16 + breathe, 5.5, 11, FUR, shag=1.6, seed=ax))
            c.part(blob(ax, GAY - 5, 4.2, 3.2, TSKIN, seed=ax + 1))                  # knuckles
        c.part(blob(GAX, GAY - 18 - breathe, 19, 15, FUR, shag=2.2, seed=11))
        c.raw(blob(GAX, GAY - 14 - breathe, 11, 9, FUR[:2] + FUR[1:3], shag=1.4, seed=12))
        hx, hy = GAX, 23 - breathe
        c.part(blob(hx, hy, 13, 11, FUR, shag=2.0, seed=13))
        c.part(blob(hx, hy + 3, 9, 7, TSKIN, seed=14))
        f = {}
        for side in (-1, 1):
            ex = hx + side * 4 - (side > 0)
            f[(ex - 1, hy + 1)] = TSKIN[3]
            f[(ex, hy + 1)] = TSKIN[3]
            f[(ex + 1, hy + 1)] = TSKIN[3]
            if awake:
                f[(ex, hy + 2)] = D
                f[(ex - 1, hy + 2)] = D
                f[(ex + (side > 0) - (side < 0) * 0, hy + 2)] = D
            else:
                f[(ex - 1, hy + 2)] = TSKIN[3]
                f[(ex, hy + 2)] = D
        c.raw(f)
        c.part(blob(hx, hy + 5, 3.2, 2.3, TSKIN[1:] + TSKIN[-1:], seed=15))                # the big nose
        m = {}
        if talk:
            for x in range(hx - 3, hx + 3):
                m[(x, hy + 8)] = D
                m[(x, hy + 9)] = '#7A3A48'
        else:
            m.update({(x, hy + 8): TSKIN[3] for x in range(hx - 3, hx + 3)})
            m[(hx - 4, hy + 7)] = TSKIN[3]
            m[(hx + 3, hy + 7)] = TSKIN[3]
        m[(hx - 3, hy + 7)] = '#FFFFFF'
        m[(hx + 2, hy + 7)] = '#FFFFFF'                                                # small tusks
        c.raw(m)
        _nightcap(c, (hx, hy - 9), (hx + 8, hy - 24), (hx + 15, hy - 13), 6.5, sway)
        band = {}
        for x in range(hx - 8, hx + 8):
            for y in (hy - 5, hy - 4):
                band[(x, y)] = CAP['C'] if x % 2 else CAP['c']
        c.part(band)
        shadow = (GAX, GAY, 21, 3)
    else:
        c.part(blob(24, GAY - 3, 6.5, 3.5, FUR[1:] + FUR[-1:], shag=1.2, seed=21))
        c.part(blob(30, GAY - 18 - breathe, 17, 15, FUR, shag=2.2, seed=22))
        hx, hy = 40, 25 - breathe
        c.part(blob(hx, hy, 12, 10.5, FUR, shag=2.0, seed=23))
        c.part(blob(hx + 6, hy + 3, 6.5, 6.5, TSKIN, seed=24))
        c.part(blob(hx + 12, hy + 4, 3.2, 2.5, TSKIN[1:] + TSKIN[-1:], seed=25))
        f = {(hx + 6, hy + 1): TSKIN[3], (hx + 7, hy + 1): TSKIN[3], (hx + 8, hy + 1): TSKIN[3]}
        f[(hx + 7, hy + 2)] = D
        if awake:
            f[(hx + 6, hy + 2)] = D
        if talk:
            f.update({(hx + 7 + k, hy + 8): D for k in range(5)})
            f.update({(hx + 8 + k, hy + 9): '#7A3A48' for k in range(3)})
        else:
            f.update({(hx + 7 + k, hy + 8): TSKIN[3] for k in range(5)})
        f[(hx + 10, hy + 7)] = '#FFFFFF'
        c.raw(f)
        c.part(blob(38, GAY - 3, 6.5, 3.5, FUR[1:] + FUR[-1:], shag=1.2, seed=26))
        c.part(blob(36, GAY - 16 + breathe, 5.5, 11, FUR, shag=1.6, seed=27))
        c.part(blob(37, GAY - 5, 4.2, 3.2, TSKIN, seed=28))
        _nightcap(c, (hx - 1, hy - 9), (hx - 9, hy - 24), (hx - 16, hy - 13), 6.5, sway)
        band = {(x, y): (CAP['C'] if x % 2 else CAP['c']) for x in range(hx - 8, hx + 7) for y in (hy - 5, hy - 4)}
        c.part(band)
        shadow = (31, GAY, 20, 3)
    return c.px, None, shadow


# ---------------------------------------------------------------------------
# The Marshmother: a giant gentle blue salamander with frilly gills
# ---------------------------------------------------------------------------
MW, MH, MAX, MAY = 96, 48, 48, 42
# wet blue skin: sheen, light, mid, dark, deep; a pale belly; soft freckles
SKIN_M = ['#C8ECFA', '#86C6EC', '#5296D0', '#3A70AE', '#2A5288']
BELLY = ['#EAF6F2', '#CCE6EA', '#A6CCDC']
FRECKLE = '#DDF4FF'
FIN = ['#BFE4F6', '#94CCEA']
GILL = ['#FFE0E8', '#FAB2C6', '#EC88A6', '#C2607E']
LILY = {'P': '#6AAA4C', 'p': '#467F3A', 'F': '#FFF6FA', 'f': '#F6C4D6', 'c': '#F0CC5A'}
EYE = {'i': '#26304E', 'W': '#FFFFFF', 'L': '#2A5288', 'l': '#1C2440'}


def _gill(c, x, y, ang, bend, length, wave):
    """One feathery gill: a tapered coral stroke curving out from the head, little frills on its
    outer edge, paler toward the tip; it waves."""
    cells = {}
    a, px, py = ang, float(x), float(y)
    for k in range(length):
        a += bend + 0.07 * wave * (k > 1)
        px += math.cos(a)
        py += math.sin(a)
        t = k / max(1, length - 1)
        q = (round(px), round(py))
        cells[q] = GILL[2] if t < 0.5 else GILL[1]
        nx, ny = -math.sin(a), math.cos(a)
        if t < 0.55:                                   # thick at the root
            cells.setdefault((round(px - nx), round(py - ny)), GILL[3])
        if k >= 2 and k % 2 == 0:                      # frills on the outer edge
            cells.setdefault((round(px + nx * 1.2), round(py + ny * 1.2)), GILL[0])
    c.part(cells)


def _lily(c, x, y):
    c.part(_grid([".pPPPPp.", "pPPpPPPp", ".ppPPpp."], LILY, x - 4, y))
    c.part(_grid([".f.", "fFf", "FcF"], LILY, x - 1, y - 2))


def _taper(cells, pts, r0, r1, pal, seed):
    """A tapered limb or tail along points: a shaded blob stamped at each point."""
    for k, (x, y) in enumerate(pts):
        t = k / max(1, len(pts) - 1)
        cells.update(blob(x, y, r0 + (r1 - r0) * t, (r0 + (r1 - r0) * t) * 0.9, pal, seed=seed + k))


def _sheen(c, cells, n=2):
    """A wet highlight along the top edge of a shaded shape."""
    tops = {}
    for (x, y) in cells:
        if x not in tops or y < tops[x]:
            tops[x] = y
    for x, y in tops.items():
        if (x + y) % 5 and (x, y + 1) in cells:
            c.px[(x, y + 1)] = SKIN_M[0]


BLUE4 = SKIN_M[1:]
FAR4 = [SKIN_M[2], SKIN_M[3], SKIN_M[4], SKIN_M[4]]


EYE_LO = '#5A7EB8'


def _big_eye(f, x, y, blink, lash):
    """A big round glossy eye (3 x 4): a white catch-light, a pale blue glint at the bottom, a
    little lash flicking out level at the top; closed, a soft downward curve. `lash`: -1 or +1."""
    if blink:
        f.update({(x, y + 1): EYE['l'], (x + 1, y + 2): EYE['l'], (x + 2, y + 1): EYE['l']})
        f[(x - 1 if lash < 0 else x + 3, y + 1)] = EYE['l']
        return
    f.update({(x, y): EYE['i'], (x + 1, y): EYE['i'], (x + 2, y): EYE['i'],
              (x, y + 1): EYE['W'], (x + 1, y + 1): EYE['W'], (x + 2, y + 1): EYE['i'],
              (x, y + 2): EYE['W'], (x + 1, y + 2): EYE['i'], (x + 2, y + 2): EYE['i'],
              (x, y + 3): EYE['i'], (x + 1, y + 3): EYE_LO, (x + 2, y + 3): EYE['i']})
    f[(x - 1 if lash < 0 else x + 3, y)] = EYE['l']


def _marsh(view, action, i):
    c = Canvas()
    n = 8 if action == 'idle' else 6
    ph = 2 * math.pi * i / n
    wave = math.sin(ph)
    breathe = 1 if action == 'idle' and i in (3, 4, 5) else 0
    talk = action == 'talk' and i in (1, 3, 4)
    blink = action == 'idle' and i == 6
    if view == 'right':
        shape = {}
        _taper(shape, [(31 - k * 1.7, 32 - k * 0.2 + 2.2 * math.sin(ph - k * 0.45) * k / 14) for k in range(15)],
               7, 1.6, BLUE4, 60)
        tail_cells = set(shape)
        shape.update(blob(45, 32 - breathe, 17, 8.5, BLUE4, seed=61))
        shape.update(blob(70, 29 - breathe, 12.5, 9, BLUE4, seed=64))
        fin = {}
        for (x, y) in tail_cells:
            if (x, y - 1) not in shape and x < 28:
                fin[(x, y - 1)] = FIN[0]
                if x % 3:
                    fin[(x, y - 2)] = FIN[1]
        c.raw(fin)
        c.part(shape)
        for lx in (40, 60):                                                       # far feet
            attach(c, blob(lx, MAY - 3, 3, 4, FAR4, seed=lx), behind=True)
        c.raw(blob(47, 37 - breathe, 14, 2.5, BELLY, seed=62))
        c.raw(blob(72, 35 - breathe, 8, 2.2, BELLY, seed=65))
        _freckles_on(c, shape, 63, 0.03)
        for lx in (36, 56):                                                       # near feet
            attach(c, blob(lx, MAY - 3, 3.4, 4.2, BLUE4, seed=lx + 1))
            c.raw({(lx - 2, MAY): SKIN_M[4], (lx, MAY + 1): SKIN_M[4], (lx + 2, MAY): SKIN_M[4]})
        for k, (gy, ang) in enumerate(((22, -2.2), (26, -2.75), (30, 2.95))):
            _gill(c, 61, gy - breathe, ang, 0.07 * (1 - k), 9 - k, wave)
        _lily(c, 68, 18 - breathe)
        f = {}
        ey = 25 - breathe
        _big_eye(f, 73, ey, blink, 1)
        f.update({(76, ey + 5): GILL[1], (77, ey + 5): GILL[1]})                   # blush
        for x in range(68, 81):                                                   # a long soft smile
            f[(x, ey + 7 - (x >= 79) + (x <= 69))] = EYE['l']
        f[(82, ey + 1)] = SKIN_M[4]                                               # nostril
        if talk:
            f.update({(x, ey + 8): '#8A3A58' for x in range(71, 78)})
            f.update({(x, ey + 9): SKIN_M[4] for x in range(72, 77)})
        c.raw(f)
        shadow = (48, MAY, 30, 3)
    else:
        tail = {}
        _taper(tail, [(58 + k * 1.5, 25 - k * 0.6 + 1.5 * math.sin(ph - k * 0.5) * k / 12) for k in range(13)],
               4.5, 1.1, FAR4, 70)
        tail.update(blob(MAX, 22, 13, 7, FAR4, seed=71))
        c.part(tail)
        _freckles_on(c, tail, 72, 0.03)
        for side in (-1, 1):                                                      # gills
            for k, (gy, ang) in enumerate(((22, -2.4), (26, -2.85), (30, 2.9))):
                a = ang if side < 0 else math.pi - ang
                _gill(c, MAX + side * 15 - (side > 0), gy - breathe, a, -0.07 * side * (1 - k), 9 - k, wave * side)
        head = blob(MAX, 29 - breathe, 17, 10.5, BLUE4, seed=73)
        c.part(head)
        c.raw(blob(MAX, 37 - breathe, 10, 2.2, BELLY, seed=74))
        for side in (-1, 1):                                                      # front feet
            fx = MAX + side * 13 - (side > 0)
            attach(c, blob(fx, MAY - 3, 3.8, 4.2, BLUE4, seed=fx))
            c.raw({(fx - 2, MAY): SKIN_M[4], (fx, MAY + 1): SKIN_M[4], (fx + 2, MAY): SKIN_M[4]})
        _freckles_on(c, head, 75, 0.025)
        _lily(c, MAX, 18 - breathe)
        f = {}
        ey = 25 - breathe
        for side in (-1, 1):
            ex = MAX + side * 8 - 1 - (side > 0)
            _big_eye(f, ex, ey, blink, side)
            f.update({(ex + k, ey + 5): GILL[1] for k in range(3)})               # blush
        for x in range(MAX - 6, MAX + 6):                                         # a soft smile
            f[(x, ey + 7 + (abs(x - MAX + 0.5) < 4))] = EYE['l']
        f.update({(MAX - 2, ey + 3): SKIN_M[4], (MAX + 1, ey + 3): SKIN_M[4]})    # nostrils
        if talk:
            f.update({(x, ey + 9): '#8A3A58' for x in range(MAX - 3, MAX + 3)})
            f.update({(x, ey + 10): SKIN_M[4] for x in range(MAX - 2, MAX + 2)})
        c.raw(f)
        shadow = (MAX, MAY, 22, 3)
    return c.px, None, shadow


def _freckles_on(c, cells, seed, rate):
    """Soft pale freckles on the upper part of a shape."""
    ys = [y for _, y in cells]
    y0, y1 = min(ys), max(ys)
    for (x, y) in cells:
        if y < y0 + (y1 - y0) * 0.6 and _hash(x, y, seed) < rate and c.px.get((x, y)) in SKIN_M[1:3]:
            c.px[(x, y)] = FRECKLE


# ---------------------------------------------------------------------------
# The Forge Warden: a stone golem built of rocks, each outlined on its own like stacked boulders: a small
# head (brow ridge, deep ember eyes, a jaw that drops to talk) sunk between boulder shoulders, fists with
# lava between the fingers hanging to its knees. Every rock is cut into a few flat facets with chiselled
# creases, rolls away from the light at its bevelled edge, casts a contact shadow on the rock behind it and
# is mottled with weathered brown and pitting. The forge shows in the eyes, a chest crack and the fingers.
# ---------------------------------------------------------------------------
FW, FH, FAX, FAY = 64, 72, 32, 66
STONE = ['#D2C8AA', '#A89F88', '#7E786D', '#5B5751', '#423F3B']   # light -> dark
RUST = ['#8E6C4C', '#6B4F39']                                       # weathered patches
FAR = ['#8C8576', '#6A655C', '#504D48', '#3C3A37', '#2F2D2B']      # the far side, a step darker
LAVA = ['#FFE08A', '#FFB040', '#FF7A2A', '#C84A1A']
IRON = STONE + RUST + FAR                                           # what the forge glow may tint


def _step(col, d):
    """col one shade darker (d = 1) or lighter (d = -1) in its own ramp."""
    for pal in (STONE, FAR):
        if col in pal:
            return pal[max(0, min(len(pal) - 1, pal.index(col) + d))]
    if col in RUST:
        return {(0, 1): RUST[1], (1, 1): STONE[4], (0, -1): STONE[1], (1, -1): RUST[0]}[(RUST.index(col), d)]
    return col


def _rock(x0, y0, x1, y1, seed, pal=STONE, p=2.6, taper=0.0, chip=0.12, facets=None):
    """A rock filling about x0..x1, y0..y1: a superellipse (p) with chipped edges, wider at the top when
    taper > 0; cut into flat facets with chiselled creases; the bevel rolls away from the upper-left light;
    mottled. The texture is tied to the rock, so it doesn't swim when the rock moves."""
    w, h = x1 - x0 + 1, y1 - y0 + 1
    cx, cy, rx, ry = (x0 + x1 + 1) / 2, (y0 + y1 + 1) / 2, w / 2, h / 2
    n = facets or max(2, min(5, w * h // 70))
    pts = [(1 + _hash(k, 1, seed) * (w - 2), 1 + _hash(k, 2, seed) * (h - 2), (_hash(k, 3, seed) - 0.5) * 0.9)
           for k in range(n)]
    shape, fac = {}, {}
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            u, v = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            u = u / (1 - taper * v * 0.5)
            d = (abs(u) ** p + abs(v) ** p) ** (1 / p)
            if d > 1 - chip * _hash((x - x0) // 2, (y - y0) // 2, seed + 5):
                continue
            lx, ly = x - x0 + 0.5, y - y0 + 0.5
            shape[(x, y)] = (u, v, d)
            fac[(x, y)] = min(range(n), key=lambda i: (lx - pts[i][0]) ** 2 + ((ly - pts[i][1]) * 1.3) ** 2)
    cells = {}
    for (x, y), (u, v, d) in shape.items():
        lx, ly = x - x0, y - y0
        val = -0.45 * u - 0.8 * v + pts[fac[(x, y)]][2] + 0.3 * (_hash(lx // 3, ly // 2, seed + 3) - 0.5)
        if d > 0.7:
            val += (-0.5 * u - 0.8 * v) * 0.9 * (d - 0.7) / 0.3
        k = 0 if val > 0.75 else 1 if val > 0.2 else 2 if val > -0.45 else 3 if val > -1.05 else 4
        if (x, y - 1) not in shape and v < 0.3:
            k = max(0, k - 1)                                   # the top edge catches the light
        col = pal[k]
        if pal is STONE and 1 <= k <= 3 and _hash(lx // 4, ly // 3, seed + 7) > 0.82:
            col = RUST[0 if k <= 2 else 1]
        elif k == 2 and _hash(lx // 5, ly // 4, seed + 9) > 0.8 and (lx + ly) % 2 == 0:
            col = pal[3]                                        # pitted
        cells[(x, y)] = col
    lit, dark = set(), set()
    for (x, y), k in fac.items():                               # creases: a lit lip above/left, a dark cut
        for q in ((x + 1, y), (x, y + 1)):
            if q in fac and fac[q] != k:
                lit.add((x, y))
                dark.add(q)
    for q in lit - dark:
        cells[q] = _step(cells[q], -1)
    for q in dark:
        cells[q] = _step(_step(cells[q], 1), 1)
    return cells


def _put(c, cells):
    """Outline the rock over what's behind it, after a contact shadow on the rocks it overlaps."""
    shade = set()
    for (x, y) in cells:
        for q in ((x + 1, y + 2), (x, y + 2), (x + 2, y + 1), (x + 2, y + 2)):
            if q not in cells and c.px.get(q) in IRON:
                shade.add(q)
    for q in shade:
        c.px[q] = _step(c.px[q], 1)
    c.part(cells)
    return cells


def _grooves(c, cells, xs, y0, y1, glow, hot):
    """Fingers or toes: a dark groove at each x from y0 to y1, a lit edge left of it, lava in the fingers."""
    for gx in xs:
        for y in range(y0, y1 + 1):
            if (gx, y) in cells:
                c.px[(gx, y)] = STONE[4]
                if (gx - 1, y) in cells:
                    c.px[(gx - 1, y)] = _step(c.px[(gx - 1, y)], -1)
    if glow is not None:                                        # lava seeps down the middle groove only
        gx, my = xs[len(xs) // 2], (y0 + y1) // 2
        cols = (LAVA[1], LAVA[2], LAVA[3]) if hot else (LAVA[2], LAVA[3], LAVA[3])
        glow.update({(gx, my - 1 + k): cols[k] for k in range(3) if (gx, my - 1 + k) in cells})


def _hot(cells, pts, hot):
    """Forge-hot pixels at pts (only where they fall on the stone)."""
    return {q: (LAVA[1 - hot] if n % 2 else LAVA[0 if hot else 2]) for n, q in enumerate(pts) if q in cells}


def _pebble(c, x, y):
    c.raw({(x, y): STONE[0], (x + 1, y): STONE[1], (x, y + 1): STONE[2], (x + 1, y + 1): STONE[4]})


def _head(c, hx, hy, talk, glow, side=False):
    """Jaw, then the skull over it: brow ridge, sockets with ember eyes, a nose ridge, square teeth.
    Talking drops the jaw two pixels onto a lava-lit throat. Side view faces right."""
    w = 11 if side else 13
    jaw = 2 if talk else 0
    jx0 = hx + (3 if side else 1)
    _put(c, _rock(jx0, hy + 7 + jaw, hx + w - (0 if side else 1), hy + 12 + jaw, 82, p=3.2, chip=0.05, facets=2))
    skull = _put(c, _rock(hx, hy, hx + w, hy + 10, 80, p=2.5, chip=0.08, facets=2))
    m0, m1 = (hx + 5, hx + w - 1) if side else (hx + 3, hx + w - 3)
    for x in range(m0, m1 + 1):                                 # the mouth: teeth on the jaw's top row
        if talk:
            c.raw({(x, hy + 11): STONE[0] if x % 2 else STONE[4], (x, hy + 12): STONE[4],
                   (x, hy + 13): STONE[1] if x % 2 == 0 else STONE[4]})
            if x % 3 == 0:
                glow[(x, hy + 12)] = LAVA[3]
        else:
            c.raw({(x, hy + 11): STONE[0] if x % 2 else STONE[4]})
    eyes = [hx + w - 4] if side else [hx + 2, hx + w - 4]
    for x in range(hx + (4 if side else 2), hx + w - (0 if side else 1)):
        if (x, hy + 3) in skull:
            c.px[(x, hy + 3)] = STONE[0] if x % 3 else STONE[1]    # the brow ridge
            c.px[(x, hy + 4)] = STONE[4]                           # its shadow
    for ex in eyes:
        c.raw({(ex - 1, hy + 5): STONE[4], (ex + 2, hy + 5): STONE[4], (ex, hy + 6): STONE[3], (ex + 1, hy + 6): STONE[3]})
        glow.update({(ex, hy + 5): LAVA[0], (ex + 1, hy + 5): LAVA[1]})
    nx = hx + w - 1 if side else hx + w // 2
    c.raw({(nx, hy + 6): STONE[0], (nx, hy + 7): STONE[1], (nx + 1, hy + 7): STONE[4]} if not side else
          {(nx, hy + 6): STONE[1], (nx + 1, hy + 6): STONE[2], (nx + 1, hy + 7): STONE[4]})


def _warden(view, action, i):
    c = Canvas()
    hot = 1 if (action == 'idle' and i in (2, 3, 4)) or (action == 'talk' and i in (1, 3, 4)) else 0
    talk = action == 'talk' and i in (1, 3, 4)
    up = -1 if (action == 'idle' and i in (3, 4, 5)) or talk else 0   # it breathes: the top half lifts
    glow = {}
    if view == 'down':
        _put(c, _rock(FAX - 10, FAY - 22, FAX + 9, FAY - 12, 30, p=3))                  # hips
        for lx, sd in ((FAX - 15, 1), (FAX + 5, 2)):                                     # legs, set wide
            _put(c, _rock(lx, FAY - 18, lx + 10, FAY - 7, 10 + sd, taper=0.2))
            fx0 = lx - 2 + (sd == 2)
            foot = _put(c, _rock(fx0, FAY - 8, fx0 + 13, FAY - 1, 20 + sd, p=3, chip=0.06, facets=2))
            _grooves(c, foot, (fx0 + 4, fx0 + 9), FAY - 4, FAY - 1, None, hot)
        belly = _put(c, _rock(FAX - 11, FAY - 30 + up, FAX + 10, FAY - 18 + up, 31, p=3, facets=3))
        for x in range(FAX - 9, FAX + 9):                                                # a band of strata
            if (x, FAY - 22 + up) in belly and _hash(x - FAX, 0, 33) > 0.2:
                c.px[(x, FAY - 22 + up)] = STONE[3]
                c.px[(x, FAY - 23 + up)] = _step(c.px[(x, FAY - 23 + up)], -1)
        _pebble(c, FAX - 6, FAY - 27 + up)
        _pebble(c, FAX + 5, FAY - 26 + up)
        chest = {}
        for px0, sd in ((FAX - 14, 3), (FAX + 1, 4)):                                    # two chest plates
            chest.update(_put(c, _rock(px0, FAY - 44 + up, px0 + 13, FAY - 28 + up, 40 + sd, taper=0.25)))
        crack = [(FAX - 8, FAY - 38), (FAX - 7, FAY - 37), (FAX - 7, FAY - 36), (FAX - 6, FAY - 35), (FAX - 6, FAY - 34),
                 (FAX - 5, FAY - 33)]
        crack = [(x, y + up) for x, y in crack]
        c.raw({q: STONE[4] for q in crack if q in chest})
        c.raw({(x + 1, y): _step(c.px[(x + 1, y)], -1) for x, y in crack if (x + 1, y) in chest and (x + 1, y) not in crack})
        glow.update(_hot(chest, crack[1:5], hot))
        for side in (-1, 1):                                                             # arms
            ax = FAX + side * 23 - (side > 0)
            _put(c, _rock(ax - 5, FAY - 36 + up, ax + 5, FAY - 22, 50 + side, taper=-0.3, facets=2))   # forearm
            fist = _put(c, _rock(ax - 7, FAY - 26, ax + 7, FAY - 10, 60 + side, p=2.8, facets=3))
            _grooves(c, fist, (ax - 3, ax + 1, ax + 4), FAY - 18, FAY - 11, glow, hot)
            sx0 = FAX - 27 if side < 0 else FAX + 7
            _put(c, _rock(sx0, FAY - 51 + up, sx0 + 20, FAY - 33 + up, 70 + side, p=2.3, chip=0.15))  # shoulder
        _head(c, FAX - 7, FAY - 53 + up, talk, glow)
        shadow = (FAX, FAY, 24, 3)
    else:                                                                                # facing right, hunched
        _put(c, _rock(FAX - 11, FAY - 18, FAX - 2, FAY - 1, 11, FAR, taper=0.2))        # far leg
        far = _put(c, _rock(FAX + 3, FAY - 26, FAX + 15, FAY - 11, 61, FAR, p=2.8))     # far fist, a step behind
        _grooves(c, far, (FAX + 12,), FAY - 18, FAY - 12, None, hot)
        _put(c, _rock(FAX - 12, FAY - 41 + up, FAX + 7, FAY - 15, 32, p=2.8, facets=4))  # back and belly
        _pebble(c, FAX - 8, FAY - 22 + up)
        _put(c, _rock(FAX - 4, FAY - 18, FAX + 5, FAY - 7, 12, taper=0.2))            # near leg
        foot = _put(c, _rock(FAX - 5, FAY - 8, FAX + 9, FAY - 1, 22, p=3, chip=0.06, facets=2))
        _grooves(c, foot, (FAX + 5,), FAY - 4, FAY - 1, None, hot)
        _put(c, _rock(FAX - 11, FAY - 51 + up, FAX + 8, FAY - 32 + up, 71, p=2.3, chip=0.15))   # near shoulder
        _head(c, FAX + 4, FAY - 46 + up, talk, glow, side=True)                          # thrust forward, low
        _put(c, _rock(FAX - 3, FAY - 37 + up, FAX + 7, FAY - 22, 51, taper=-0.3, facets=2))   # near forearm
        fist = _put(c, _rock(FAX - 3, FAY - 25, FAX + 11, FAY - 9, 62, p=2.8, facets=3))
        _grooves(c, fist, (FAX + 2, FAX + 6), FAY - 17, FAY - 10, glow, hot)
        shadow = (FAX, FAY, 20, 3)
    c.raw({k: v for k, v in glow.items() if v not in LAVA})
    c.raw({k: v for k, v in glow.items() if v in LAVA})
    hotset = {k for k, v in glow.items() if v in LAVA}
    halo = _halo(hotset, LAVA[1], near=60 if hot else 40, far=20 if hot else 12, r1=1.5, r2=2.6)
    halo = {k: v for k, v in halo.items() if k not in c.px or c.px[k] in IRON}
    if action == 'idle' and i in (5, 6, 7):                     # an ember drifts up off a hot hand
        sx = FAX + 19 if view == 'down' else FAX + 4
        c.raw({(sx + (i == 7), FAY - 20 - (i - 5) * 3): LAVA[0 if i < 7 else 1]})
    return c.px, halo, shadow


# ---------------------------------------------------------------------------
# Ember: a small red magma lizard with stubby wings (Kara keeps it)
# ---------------------------------------------------------------------------
EW, EH, EAX, EAY = 32, 24, 16, 20
EMB = {'R': '#E8503A', 'r': '#B8302A', 'd': '#7A1E1E', 'h': '#FFB040', 'y': '#FFE08A', 'W': '#FFD0A0',
       'w': '#E89060', 'e': D, 'g': '#FFFFFF'}
EMBER_SIDE = [
    "........ww.....",
    ".......wWWw.RR.",
    "tt....RRRRRRRRR",
    ".tRRRRRhRhRRRge",
    "..rRRRRRRRRRRRR",
    "...rhhyhhyhRRd.",
    "....rRr..rRr...",
    "....d.d..d.d...",
]
EMBER_DOWN = [
    "....RRRRR....",
    "...RRRRRRR...",
    "...ReRRReR...",
    "...RRRddRR...",
    "ww..RRRRR..ww",
    "wWwrRhyhRrwWw",   # stubby wings out to the sides
    ".w.rRhhhRr.w.",
    "...rRRRRRr...",
    "..d.rRRRr.d..",
    ".....rtr.....",
]
EMBER_UP = [
    "....RRRRR....",
    "...RRRRRRR...",
    "...RRhRhRR...",
    "...rRRRRRr...",
    "wWwrRhRhRrwWw",
    ".w.rRRRRRr.w.",
    "..d.rRRRr.d..",
    ".....rRr.....",
    "......rt.....",
    ".......t.....",
]


def _ember(view, action, i):
    c = Canvas()
    flap = (i % 2) if action == 'walk' else (1 if action == 'idle' and i in (3, 4) else 0)
    hop = 1 if action == 'walk' and i % 4 in (1, 2) else 0
    puff = action == 'talk' and i in (1, 3, 4)
    pal = dict(EMB)
    pal['t'] = EMB['r']
    grid = {'down': EMBER_DOWN, 'up': EMBER_UP}.get(view, EMBER_SIDE)
    w, h = len(grid[0]), len(grid)
    x0 = EAX - w // 2
    y0 = EAY - h - hop
    body, wing = {}, {}
    for j, r in enumerate(grid):
        for k, ch in enumerate(r):
            if ch in 'wW':
                wing[(x0 + k, y0 + j - flap)] = pal[ch]
            elif ch != '.':
                body[(x0 + k, y0 + j)] = pal[ch]
    if action == 'walk' and view == 'right' and i % 2:            # the little legs step
        for (x, y) in [q for q in body if q[1] == y0 + h - 1]:
            body.pop((x, y))
        body.update({(x0 + k, y0 + h - 1): EMB['d'] for k in (4, 6, 10, 12)})
    c.part(wing)
    c.part(body)
    if puff:                                                     # a puff of smoke and a spark
        if view == 'right':
            c.raw({(x0 + w + 1, y0 + 2 - (i == 4)): '#C8C0C0', (x0 + w + 2, y0 + 1 - (i == 4)): '#E8E0E0',
                   (x0 + w, y0 + 3): EMB['y']})
        elif view == 'down':
            c.raw({(EAX - 1, y0 - 2 - (i == 4)): '#C8C0C0', (EAX, y0 - 3 - (i == 4)): '#E8E0E0'})
    lit = {k for k, v in c.px.items() if v in (EMB['h'], EMB['y'])}
    glow = _halo(set(c.px), EMB['h'], near=36, far=14, r1=1.6, r2=2.8) if lit else None
    return c.px, glow, (EAX, EAY, 6, 1.4)


GRUMBLES = Beast('Old Grumbles', _grumbles, [('idle', 8), ('talk', 6)], dirs=['down', 'left', 'right'],
                 size=(GW, GH), anchor=(GAX, GAY))
MARSHMOTHER = Beast('The Marshmother', _marsh, [('idle', 8), ('talk', 6)], dirs=['down', 'left', 'right'],
                    size=(MW, MH), anchor=(MAX, MAY))
WARDEN = Beast('The Forge Warden', _warden, [('idle', 8), ('talk', 6)], dirs=['down', 'left', 'right'],
               size=(FW, FH), anchor=(FAX, FAY))
EMBER = Beast('Ember', _ember, [('idle', 8), ('walk', 8), ('talk', 6)], size=(EW, EH), anchor=(EAX, EAY))
ARMOUR = Beast('The Empty Armour', hand_drawn('empty-armour', (64, 52, 30, 4)), [('idle', 8)], dirs=('down',), size=(128, 72), anchor=(64, 52),
               ms={'idle': 167})
CREATURES = [GRUMBLES, MARSHMOTHER, WARDEN, EMBER, ARMOUR]
PEOPLE = []
