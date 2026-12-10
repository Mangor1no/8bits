"""The cleansed creatures, as village NPCs (they all come back to defend Wickhaven in Ch 24):
Old Grumbles the troll, the Marshmother, the Forge Warden and Ember. beasts.Beast sprites on
their own frame sizes; idle and talk facing down and to the side (left is right mirrored);
Ember, being small and always about, also walks and has a back view.
"""
import math

from hero.figure import Canvas, _grid
from cast.beasts import Beast, blob, attach, _halo, _hash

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
# The Forge Warden: a stone golem built of slabs (each outlined on its own, like stacked rocks), a small
# head sunk between boulder shoulders, fists hanging to its knees; mottled warm stone with weathered brown
# patches, ember eyes and forge-hot seams between the slabs.
# ---------------------------------------------------------------------------
FW, FH, FAX, FAY = 64, 72, 32, 66
STONE = ['#D2C8AA', '#A89F88', '#7E786D', '#5B5751', '#423F3B']   # light -> dark
RUST = ['#8E6C4C', '#6B4F39']                                       # weathered patches
FAR = ['#8C8576', '#6A655C', '#504D48', '#3C3A37', '#2F2D2B']      # the far side, a step darker
LAVA = ['#FFE08A', '#FFB040', '#FF7A2A', '#C84A1A']
IRON = STONE + RUST + FAR                                           # what the forge glow may tint


def _slab(x0, y0, x1, y1, seed, pal=STONE, round_=4.0):
    """A stone block filling x0..x1, y0..y1 (inclusive), corners rounded by |u|^round_ + |v|^round_ <= 1,
    lit from the upper left in flat bands, mottled with light chips, brown weathering and a little dither."""
    cx, cy = (x0 + x1 + 1) / 2, (y0 + y1 + 1) / 2
    rx, ry = (x1 - x0 + 1) / 2, (y1 - y0 + 1) / 2
    cells = {}
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            u, v = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            if abs(u) ** round_ + abs(v) ** round_ > 1:
                continue
            val = -0.35 * u - 1.0 * v + 0.55 * (_hash(x // 4, y // 3, seed) - 0.5)
            k = 0 if val > 0.62 else 1 if val > 0.15 else 2 if val > -0.5 else 3 if val > -1.0 else 4
            if v > 0.72 or (u > 0.8 and v > -0.3):
                k = max(k, 3)                                   # the underside and the far edge in shade
            col = pal[k]
            if pal is STONE and 1 <= k <= 3 and _hash(x // 4, y // 3, seed + 7) > 0.8:
                col = RUST[0 if k <= 2 else 1]
            elif k == 2 and _hash(x // 5, y // 4, seed + 9) > 0.8 and (x + y) % 2 == 0:
                col = pal[3]                                    # pitted stone
            cells[(x, y)] = col
    return cells


def _hot(cells, pts, hot):
    """Forge-hot seam pixels at pts (only where they fall on the stone)."""
    return {q: (LAVA[1 - hot] if n % 2 else LAVA[0 if hot else 2]) for n, q in enumerate(pts) if q in cells}


def _face(x, y, talk, w=12):
    """Eyes and mouth on a head whose left edge is x, top y (front view)."""
    f = {}
    for ex in (x + 2, x + w - 4):                               # deep sockets, an ember in each
        f.update({(ex - 1, y + 4): STONE[4], (ex, y + 4): STONE[4], (ex + 1, y + 4): STONE[4], (ex + 2, y + 4): STONE[4],
                  (ex - 1, y + 5): STONE[4], (ex + 2, y + 5): STONE[4]})
        f.update({(ex, y + 5): LAVA[0], (ex + 1, y + 5): LAVA[1]})
    for dx in range(2, w - 2):                                  # a grin of square teeth
        f[(x + dx, y + 8)] = STONE[0] if dx % 2 else STONE[4]
        if talk:
            f[(x + dx, y + 9)] = STONE[4] if dx in (2, w - 3) else LAVA[3] if dx % 3 else STONE[4]
            f[(x + dx, y + 10)] = STONE[1] if dx % 2 == 0 else STONE[4]
    return f


def _warden(view, action, i):
    c = Canvas()
    hot = 1 if (action == 'idle' and i in (2, 3, 4)) or (action == 'talk' and i in (1, 3, 4)) else 0
    talk = action == 'talk' and i in (1, 3, 4)
    up = -1 if (action == 'idle' and i in (3, 4, 5)) or talk else 0   # it breathes: the top half lifts
    glow_cells = {}
    if view == 'down':
        c.part(_slab(FAX - 10, FAY - 22, FAX + 9, FAY - 12, 30))                         # hips
        for lx, sd in ((FAX - 15, 1), (FAX + 5, 2)):                                     # legs, set wide
            c.part(_slab(lx, FAY - 17, lx + 10, FAY - 7, 10 + sd))
            c.part(_slab(lx - 2 + (sd == 2), FAY - 7, lx + 11 + (sd == 2), FAY - 1, 20 + sd))
        c.part(_slab(FAX - 11, FAY - 29 + up, FAX + 10, FAY - 18 + up, 31))            # belly
        chest = {}
        for px0, sd in ((FAX - 14, 3), (FAX + 1, 4)):                                    # two chest slabs
            sl = _slab(px0, FAY - 43 + up, px0 + 13, FAY - 28 + up, 40 + sd)
            c.part(sl)
            chest.update(sl)
        crack = [(FAX - 8, FAY - 36), (FAX - 7, FAY - 35), (FAX - 7, FAY - 34), (FAX - 6, FAY - 33), (FAX - 5, FAY - 33)]
        crack = [(x, y + up) for x, y in crack]
        c.raw({q: STONE[4] for q in crack if q in chest})
        glow_cells.update(_hot(chest, crack[1:4], hot))
        for side in (-1, 1):                                                             # arms
            ax = FAX + side * 23 - (side > 0)
            c.part(_slab(ax - 5, FAY - 35 + up, ax + 5, FAY - 22, 50 + side))           # forearm
            fist = _slab(ax - 7, FAY - 25, ax + 7, FAY - 10, 60 + side)
            c.part(fist)
            glow_cells.update(_hot(fist, [(ax - 4 + k, FAY - 20) for k in range(0, 10, 3)], hot))
            sx0 = FAX - 26 if side < 0 else FAX + 7
            c.part(_slab(sx0, FAY - 50 + up, sx0 + 19, FAY - 33 + up, 70 + side))      # shoulder boulder
        hx, hy = FAX - 7, FAY - 52 + up                                                  # the head, sunk low
        c.part(_slab(hx, hy, hx + 13, hy + 12, 80))
        c.part({(hx + dx, hy + 2): STONE[1] for dx in range(2, 12)}, outline=False)     # the brow
        face = _face(hx + 1, hy, talk)
        c.raw({k: v for k, v in face.items() if v not in LAVA})
        glow_cells.update({k: v for k, v in face.items() if v in LAVA})
        shadow = (FAX, FAY, 24, 3)
    else:                                                                                # facing right, hunched
        c.part(_slab(FAX - 11, FAY - 18, FAX - 2, FAY - 1, 11, FAR))                    # far leg
        c.part(_slab(FAX + 3, FAY - 25, FAX + 15, FAY - 11, 61, FAR))                  # far fist, a step behind
        c.part(_slab(FAX - 12, FAY - 40 + up, FAX + 7, FAY - 15, 32))                  # the back and belly
        c.part(_slab(FAX - 4, FAY - 18, FAX + 5, FAY - 6, 12))                         # near leg
        c.part(_slab(FAX - 5, FAY - 7, FAX + 8, FAY - 1, 22))                          # near foot
        c.part(_slab(FAX - 11, FAY - 50 + up, FAX + 8, FAY - 32 + up, 71))            # near shoulder boulder
        hx, hy = FAX + 4, FAY - 45 + up                                                 # head thrust forward, low
        c.part(_slab(hx, hy, hx + 11, hy + 11, 81))
        c.part({(hx + dx, hy + 2): STONE[1] for dx in range(2, 11)}, outline=False)
        c.raw({(hx + 7, hy + 4): STONE[4], (hx + 8, hy + 4): STONE[4], (hx + 9, hy + 4): STONE[4], (hx + 10, hy + 4): STONE[4],
               (hx + 7, hy + 5): STONE[4]})
        glow_cells.update({(hx + 8, hy + 5): LAVA[0], (hx + 9, hy + 5): LAVA[1]})
        for dx in range(5, 11):
            c.raw({(hx + dx, hy + 8): STONE[0] if dx % 2 else STONE[4]})
            if talk:
                c.raw({(hx + dx, hy + 9): STONE[4], (hx + dx, hy + 10): STONE[1] if dx % 2 == 0 else STONE[4]})
                if dx % 3:
                    glow_cells[(hx + dx, hy + 9)] = LAVA[3]
        c.part(_slab(FAX - 3, FAY - 36 + up, FAX + 7, FAY - 22, 51))                   # near forearm
        fist = _slab(FAX - 3, FAY - 24, FAX + 11, FAY - 9, 62)
        c.part(fist)
        glow_cells.update(_hot(fist, [(FAX + 1 + k, FAY - 19) for k in range(0, 10, 3)], hot))
        shadow = (FAX, FAY, 20, 3)
    c.raw({k: v for k, v in glow_cells.items() if v in LAVA})
    c.raw({k: v for k, v in glow_cells.items() if v not in LAVA})
    hotset = {k for k, v in glow_cells.items() if v in LAVA}
    glow = _halo(hotset, LAVA[1], near=60 if hot else 40, far=20 if hot else 12, r1=1.5, r2=2.6)
    glow = {k: v for k, v in glow.items() if k not in c.px or c.px[k] in IRON}
    if action == 'idle' and i in (5, 6, 7):                     # an ember drifts up off a hot knuckle
        sx = FAX + 18 if view == 'down' else FAX + 6
        c.raw({(sx + (i == 7), FAY - 24 - (i - 5) * 3): LAVA[0 if i < 7 else 1]})
    return c.px, glow, shadow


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
CREATURES = [GRUMBLES, MARSHMOTHER, WARDEN, EMBER]
PEOPLE = []
