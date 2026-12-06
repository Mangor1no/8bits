"""The cleansed creatures, as village NPCs (they all come back to defend Wickhaven in Ch 24):
Old Grumbles the troll, the Marshmother, the Forge Warden and Ember. beasts.Beast sprites on
their own frame sizes; idle and talk facing down and to the side (left is right mirrored);
Ember, being small and always about, also walks and has a back view.
"""
import math

from rpg import Canvas
from beasts import Beast, blob, _halo, _hash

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
BLUE = ['#A8DCF4', '#6AB0DC', '#4682BC', '#2E5A92']
BELLY = ['#D8F0F8', '#B8E0F0', '#98C8E0', '#78A8C8']
GILL = ['#FFC8D4', '#F49AB0', '#D8708E', '#A84A6A']
SPOT = '#2E5A92'


def _gill(c, x, y, dx, dy, wave, length=6):
    """A feathery gill: a pink stalk with little fronds either side."""
    cells = {}
    for k in range(length):
        px = x + dx * k + (wave if k > 2 else 0)
        py = y + dy * k
        cells[(round(px), round(py))] = GILL[1]
        if k % 2 == 1:
            cells[(round(px - dy), round(py + dx))] = GILL[0]
            cells[(round(px + dy), round(py - dx))] = GILL[2]
    c.part(cells)


def _marsh(view, action, i):
    c = Canvas()
    wave = [0, 0, 1, 1, 0, 0, -1, -1][i % 8] if action == 'idle' else [0, 1, 0, -1, 0, 1][i % 6]
    talk = action == 'talk' and i in (1, 3, 4)
    blink = action == 'idle' and i == 5
    if view == 'down':
        c.part(blob(MAX, 20, 10, 6, BLUE[1:] + BLUE[-1:], seed=31))                   # her back, behind
        tail = {}
        for k in range(12):
            _stamp(tail, MAX + 13 + k * 1.3, 18 - k * 0.4 + wave * (k > 6), 3.5 - k * 0.25, BLUE[2])
        c.part(tail)
        for side in (-1, 1):
            for k, (gy, gdy) in enumerate(((20, -0.6), (25, -0.1), (30, 0.4))):
                _gill(c, MAX + side * 15, gy, side * 1.0, gdy, wave * side, 6 - (k == 2))
        for lx in (MAX - 13, MAX + 12):                                                   # front legs
            c.part(blob(lx, MAY - 4, 3.5, 4.5, BLUE, seed=lx))
            c.raw({(lx - 2, MAY - 1): BLUE[3], (lx, MAY): BLUE[3], (lx + 2, MAY - 1): BLUE[3]})
        c.part(blob(MAX, 28, 17, 9.5, BLUE, seed=32))
        c.raw(blob(MAX, 32, 11, 5, BELLY, seed=33))
        f = {}
        for sx in (MAX - 8, MAX + 7):
            if blink:
                f[(sx - 1, 25)] = D
                f[(sx, 25)] = D
            else:
                f.update({(sx - 1, 24): D, (sx, 24): D, (sx - 1, 25): D, (sx, 25): D, (sx - 1, 24): '#FFFFFF'})
            f[(sx - 1 + (sx > MAX) * 2, 27)] = GILL[1]                                     # blush
        for x in range(MAX - 7, MAX + 7):                                                   # a wide smile
            y = 30 + (abs(x - MAX + 0.5) < 5)
            f[(x, y)] = BLUE[3]
            if talk and abs(x - MAX + 0.5) < 4:
                f[(x, y + 1)] = '#7A3A48'
                f[(x, y + 2)] = BLUE[3]
        f.update({(MAX - 3, 21): SPOT, (MAX + 4, 20): SPOT, (MAX - 10, 30): SPOT, (MAX + 11, 31): SPOT})
        c.raw(f)
        shadow = (MAX, MAY, 22, 3)
    else:
        tail = {}
        for k in range(26):
            t = k / 25
            _stamp(tail, 30 - k * 1.05, 33 - t * 4 + wave * t * 3, 5.5 * (1 - t) + 0.8, BLUE[1] if t < 0.5 else BLUE[2])
        c.part(tail)
        for lx in (34, 56):                                                               # far legs
            c.part(blob(lx + 2, MAY - 3, 2.5, 4, BLUE[2:] + BLUE[-1:] * 2, seed=lx))
        c.part(blob(46, 32, 20, 8, BLUE, seed=41))
        c.raw(blob(47, 37, 15, 3, BELLY, seed=42))
        for k, (gx, gy) in enumerate(((60, 22), (58, 26), (57, 30))):
            _gill(c, gx, gy, -0.8, -0.7 + k * 0.6, wave, 6 - k)
        c.part(blob(69, 31, 11, 7.5, BLUE, seed=43))
        for lx in (34, 56):                                                               # near legs
            c.part(blob(lx, MAY - 3, 3, 4.5, BLUE, seed=lx + 1))
            c.raw({(lx - 2, MAY): BLUE[3], (lx, MAY + 1): BLUE[3], (lx + 2, MAY): BLUE[3]})
        f = {}
        if blink:
            f.update({(70, 28): D, (71, 28): D})
        else:
            f.update({(70, 27): '#FFFFFF', (71, 27): D, (70, 28): D, (71, 28): D})
        f[(74, 31)] = GILL[1]
        for x in range(63, 79):                                                           # the smile
            f[(x, 34 - (x > 75))] = BLUE[3]
        if talk:
            f.update({(x, 35): '#7A3A48' for x in range(66, 76)})
            f.update({(x, 36): BLUE[3] for x in range(67, 75)})
        f.update({(40, 25): SPOT, (48, 25): SPOT, (55, 26): SPOT, (32, 29): SPOT, (66, 26): SPOT, (24, 30): SPOT})
        c.raw(f)
        shadow = (MAX, MAY, 26, 3)
    return c.px, None, shadow


# ---------------------------------------------------------------------------
# The Forge Warden: a black-iron golem with lava seams, an anvil on its back
# ---------------------------------------------------------------------------
FW, FH, FAX, FAY = 64, 72, 32, 66
IRON = ['#6A6A78', '#4A4A56', '#33333C', '#202026']
LAVA = ['#FFE08A', '#FFB040', '#FF7A2A', '#C84A1A']
ANVIL = ['#8C95A3', '#6E7686', '#4A505C', '#2E3238']


def _seams(cells, lines, hot):
    lit = {}
    for (x0, y0), (x1, y1) in lines:
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for k in range(n + 1):
            x = round(x0 + (x1 - x0) * k / n)
            y = round(y0 + (y1 - y0) * k / n)
            if (x, y) in cells:
                lit[(x, y)] = LAVA[1 - hot] if k % 3 else LAVA[0 if hot else 2]
    return lit


def _anvil(c, x, y, flip=False):
    rows = ["HHHHHHHHHHHHHH..", ".HHHHHHHHHHHHHhh", "...hhhhhhhhhh...", ".....mmmmmm.....",
            "....mmmmmmmm....", "...dddddddddd..."]
    pal = {'H': ANVIL[0], 'h': ANVIL[1], 'm': ANVIL[2], 'd': ANVIL[3]}
    cells = {}
    for j, r in enumerate(rows):
        for k, ch in enumerate(r[::-1] if flip else r):
            if ch != '.':
                cells[(x + k, y + j)] = pal[ch]
    c.part(cells)


def _warden(view, action, i):
    c = Canvas()
    hot = 1 if (action == 'idle' and i in (2, 3, 4)) or (action == 'talk' and i in (1, 3, 4)) else 0
    talk = action == 'talk' and i in (1, 3, 4)
    glow_cells = {}
    if view == 'down':
        _anvil(c, FAX - 8, 17)                                                              # on its back
        for lx in (FAX - 8, FAX + 7):
            leg = blob(lx, FAY - 6, 5, 7, IRON, seed=lx)
            c.part(leg)
        for ax in (FAX - 21, FAX + 20):
            c.part(blob(ax, FAY - 24, 6, 12, IRON, seed=ax))
            fist = blob(ax, FAY - 11, 6, 5, IRON, seed=ax + 3)
            c.part(fist)
            glow_cells.update(_seams(fist, [((ax - 3, FAY - 12), (ax + 3, FAY - 12))], hot))
        body = blob(FAX, FAY - 28, 16, 15, IRON, seed=51)
        c.part(body)
        for sx in (FAX - 13, FAX + 12):                                                    # shoulder plates
            c.part(blob(sx, FAY - 40, 7, 5, IRON, seed=sx))
        head = blob(FAX, FAY - 43, 7.5, 6.5, IRON, seed=52)
        c.part(head)
        lines = [((FAX, FAY - 38), (FAX - 1, FAY - 30)), ((FAX - 1, FAY - 30), (FAX + 2, FAY - 22)),
                 ((FAX - 9, FAY - 32), (FAX - 3, FAY - 28)), ((FAX + 10, FAY - 25), (FAX + 4, FAY - 24)),
                 ((FAX - 12, FAY - 20), (FAX - 7, FAY - 17))]
        glow_cells.update(_seams(body, lines, hot))
        eyes = {(FAX - 4, FAY - 44): LAVA[0], (FAX - 3, FAY - 44): LAVA[1], (FAX + 2, FAY - 44): LAVA[1],
                (FAX + 3, FAY - 44): LAVA[0]}
        mouth = {(FAX + dx, FAY - 40): (LAVA[1 if talk else 3] if dx % 2 == 0 else IRON[3]) for dx in range(-3, 3)}
        if talk:
            mouth.update({(FAX + dx, FAY - 39): LAVA[2] for dx in range(-2, 2)})
        glow_cells.update(eyes)
        glow_cells.update(mouth)
        shadow = (FAX, FAY, 20, 3)
    else:
        c.part(blob(FAX - 4, FAY - 6, 5, 7, IRON[1:] + IRON[-1:], seed=61))
        _anvil(c, FAX - 22, FAY - 47, flip=True)
        body = blob(FAX - 2, FAY - 28, 13, 15, IRON, seed=62)
        c.part(body)
        head = blob(FAX + 8, FAY - 41, 6.5, 6, IRON, seed=63)
        c.part(head)
        c.part(blob(FAX + 4, FAY - 6, 5, 7, IRON, seed=64))
        c.part(blob(FAX + 6, FAY - 25, 6, 12, IRON, seed=65))
        fist = blob(FAX + 8, FAY - 11, 6, 5, IRON, seed=66)
        c.part(fist)
        glow_cells.update(_seams(body, [((FAX - 2, FAY - 38), (FAX - 6, FAY - 28)), ((FAX - 6, FAY - 28), (FAX - 3, FAY - 18)),
                                        ((FAX - 12, FAY - 30), (FAX - 7, FAY - 27))], hot))
        glow_cells.update(_seams(fist, [((FAX + 5, FAY - 12), (FAX + 11, FAY - 12))], hot))
        glow_cells.update({(FAX + 10, FAY - 42): LAVA[0], (FAX + 11, FAY - 42): LAVA[1]})
        glow_cells.update({(FAX + 9 + dx, FAY - 38): (LAVA[1 if talk else 3] if dx % 2 == 0 else IRON[3])
                           for dx in range(0, 5)})
        shadow = (FAX, FAY, 18, 3)
    c.raw(glow_cells)
    glow = _halo(set(glow_cells), LAVA[1], near=60 if hot else 40, far=20 if hot else 12, r1=1.5, r2=2.6)
    glow = {k: v for k, v in glow.items() if k not in c.px or c.px[k] in IRON}
    # a spark rising off the anvil now and then
    if action == 'idle' and i in (5, 6, 7):
        sx = FAX + 6 if view == 'down' else FAX - 14
        c.raw({(sx + (i == 7), 9 - (i - 5) * 3 + (0 if view == 'down' else 10)): LAVA[0 if i < 7 else 1]})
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
