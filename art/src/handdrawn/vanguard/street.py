"""The square behind Concord's gate, on the night when nobody came (vanguard-street.png, vanguard-dawn.png). Six houses stand behind it, one of each people, and the town goes on beside them in the same
row; the gate is shut, and the flood comes up between the stones and out of the drain in the middle. Its paving runs on to both sides, and nothing stands there (lib/wide.py). The picture is as wide as every arena's (lib/wide.py) and is painted place
by place, in the fights' measures: x = 120 is the middle, and the houses stand on the street at FOOT.
"""
import math
from functools import lru_cache

from PIL import Image

from lib.wide import BAYER, HIGH, WIDE, X0, Y0, darker

TAU = math.tau
FOOT = 34                                           # the row where the houses stand on the street
PEOPLES = ['human', 'elf', 'dwarf', 'orc', 'merfolk', 'beastkin']
HOUSES = [(-80, -23), (-22, 35), (36, 93), (148, 205), (206, 262), (263, 321)]                # theirs, three on each side of the gate
WINDOWS = [(-51, 17), (7, 16), (64, 18), (176, 18), (234, 16), (292, 19)]                     # the middle of each one's window
WALLS = {'human': 'UVW', 'elf': 'bcd', 'dwarf': 'CHI', 'orc': 'mst', 'merfolk': '678', 'beastkin': 'stu'}
BESIDE = [('dwarf', -152, -94), ('human', -210, -153), ('elf', -268, -211), ('orc', -300, -269), ('human', 332, 390), ('merfolk', 391, 447), ('dwarf', 448, 506), ('beastkin', 507, 540)]                       # and the rest of the town
ALLEYS = [(-93, -81), (321, 332)]
SPILLS = [(-22, 226, 18, 6.4), (232, 250, 21, 7.4), (-48, 142, 13, 5.2), (270, 122, 14, 5.4), (118, 288, 22, 6.4), (58, 92, 11, 4.2), (182, 176, 9, 3.6), (20, 276, 9, 3.4), (290, 196, 10, 4), (62, 198, 8, 3),
          (-122, 208, 17, 6.2), (-176, 128, 13, 5), (-186, 262, 20, 7), (-236, 178, 12, 4.6), (352, 156, 16, 6), (404, 236, 19, 6.8), (384, 90, 11, 4.2), (450, 150, 13, 5), (330, 282, 12, 4.6), (-112, 84, 9, 3.4)]                          # where the flood stands between the stones
GRATE = (120, 131, 17, 8.5)                         # and where it comes from


def mess(*n):
    """A number from 0 to 1 that belongs to these."""
    q = 0
    for v in n:
        q = (q * 73 + int(v) * 179 + 41) % 10007
    return (q * q % 9973) / 9973


def hole(kind, x, y):
    """Whether that is in the window, from its middle. Each people has its own."""
    a = abs(x)
    if kind == 'human':
        return a <= 5 and abs(y) <= 5
    if kind == 'elf':
        return -8 < y <= 6 and a <= (4.4 if y > -2 else 4.4 * math.sqrt(max(0, 1 - ((y + 2) / 6.4) ** 2)))
    if kind == 'dwarf':
        return a <= 5 and abs(y) <= 4
    if kind == 'orc':
        return -6 <= y <= 5 and a <= (y + 7) * .5
    if kind == 'merfolk':
        return x * x + y * y <= 34
    return y <= 5 and (a <= 6 if y > 0 else (a / 6.4) ** 2 + (y / 5.4) ** 2 <= 1)


# ---- the ground
def paved(x, y):
    """Old paving: it is laid in arches, one beside the other. (the tone of the stone there, or None for a joint; how far up on it)"""
    gy = 2 * (y - FOOT)
    c = (x + 480) // 48
    dx = x + 480 + .5 - 48 * c - 24
    v = gy + (34 - math.sqrt(34 * 34 - dx * dx)) + (9 if c % 2 else 0) + 400
    k = int(v // 10)
    s = 34 * math.asin(dx / 34) + (5.2 if k % 2 else 0) + 200
    n = int(s // 10.4)
    if v % 10 < 2.1 or s % 10.4 < 1.3:
        return None, 0
    return 2 + (mess(c, k, n) > .32) + (mess(n, c, k, 7) > .8), (10 - v % 10) / 10


def slabs(x, y, w, h, seed):
    """Big flat stones, in rows: their tone, or None for a joint."""
    row = (y + 400) // h
    off = x + 700 + (w // 2) * (row % 2) + 3 * (row % 3)
    u, v, m = off % w, (y + 400) % h, mess(row, off // w, seed)
    if u == 0 or v == 0:
        return None
    if m < .14 and abs((u - w / 2) - (v - h / 2) * (1.8 if m < .07 else -1.5)) < 1:
        return None
    return 'J' if (v == 1 or u == 1) and m > .3 else 'H' if m < .24 else 'I'


def crossing(x, y):
    """The two ways that cross at the drain are laid with slabs, and worn by wheels."""
    return 105 <= x < 135 and y < 124 or abs(y - 131) < 9 or 105 <= x < 135 and y > 138


def water(x, y, i, d):
    """Black water: d: how far that is from its edge, in px."""
    w = math.sin(x * .3 + y * .55 + 2 * math.sin(y * .2 + TAU * i / 6)) + .5 * math.sin(y * 1.1 - TAU * i / 6)
    return '7' if d < 1 else '6' if d < 2 or w > .95 else '5'


def ground(x, y, i):
    if y < FOOT + 10:                               # the pavement in front of the houses, and its edge
        t = slabs(x, y, 17, 9, 3)
        return 'J' if y == FOOT + 8 else 'B' if y == FOOT + 9 else 'C' if t is None else {'J': 'I', 'I': 'H', 'H': 'H'}[t]
    if crossing(x, y):
        edge = x in (105, 134) and abs(y - 131) >= 9 or y in (122, 139) and not 105 < x < 134
        t = None if edge else slabs(x, y, 15, 10, 21)
        rut = abs(abs(x - 119.5) - 8) < 1.2 and abs(y - 131) > 9 or abs(abs(y - 131) - 5) < .8 and not 104 < x < 135
        return 'B' if t is None else {'J': 'I', 'I': 'H', 'H': 'C'}[t] if rut else t
    tone, up = paved(x, y)
    return 'B' if tone is None else 'ABCHIJ'[tone + (up > .72 and tone > 1)]


def wet(x, y, i, ch):
    """The flood between the stones; and the drain."""
    for cx, cy, rx, ry in SPILLS:
        e = math.hypot((x + .5 - cx) / (rx * (1 + .12 * math.sin(3 * math.atan2(y - cy, x - cx) + cx))), (y + .5 - cy) / ry)
        if e < 1:
            ch = water(x, y, i, (1 - e) * ry)
        elif e < 1.18 and ch != 'B':
            ch = 'BC'[ch in 'IJ']                   # the stones round it are wet
    cx, cy, rx, ry = GRATE
    e = math.hypot((x + .5 - cx) / rx, (y + .5 - cy) / ry)
    if e < 1.16:
        ch = 'A' if e > 1.06 else 'cd'[x + y < cx + cy - 6] if e > .86 else '5' if (x - cx + 30) % 6 in (1, 2, 3, 4) and abs(y - cy) > .5 else 'bc'[x < cx]
        if e < .86 and ch == '5' and math.sin(x * .7 + y + TAU * i / 6) > .8:
            ch = '6'
    return ch


# ---- the houses. Each paints from its roof down to the street; the light comes from the left
def frame(p, x0, y0, x1, y1, ch):
    for x in range(x0, x1):
        for y in range(y0, y1):
            p(x, y, ch(x, y) if callable(ch) else ch)


def pane(p, kind, wx, wy, dark=None):
    """A window: a hole in the wall with a frame round it and a sill. dark: its shutters are closed (else window() is laid over it)."""
    low, mid, top = WALLS[kind]
    for y in range(wy - 11, wy + 10):
        for x in range(wx - 9, wx + 10):
            if hole(kind, x - wx, y - wy):
                u = x - wx
                p(x, y, 'A' if not dark or u == 0 else 'V' if u % 3 == 0 else 'W' if u < 0 else 'V')
                if dark and y - wy in (-3, 3):
                    p(x, y, 'b')
            elif any(hole(kind, x - wx + a, y - wy + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                p(x, y, 'U' if low == 'U' else top if x < wx + 2 else mid)
            elif y == wy + 8:
                p(x, y, 'J' if x < wx - 2 else 'I' if x < wx + 5 else 'H')
            elif y == wy + 9:
                p(x, y, 'A')


def small(p, x, y, w, h, bar='U', open_=False):
    """A small window further up: dark, or its shutters are closed."""
    for a in range(-1, w + 1):
        for b in range(-1, h + 1):
            edge = a in (-1, w) or b in (-1, h)
            p(x + a, y + b, ('J' if b == h and a < w - 1 else bar) if edge else 'A' if open_ else 'U' if a == w // 2 else 'V' if a % 2 else 'W')


def door(p, x, w, h, kind='planks', frame_='U'):
    for a in range(-2, w + 2):
        for y in range(FOOT - h - 2, FOOT):
            v = FOOT - 1 - y
            if kind == 'round' and math.hypot((a + .5 - w / 2) / (w / 2 + 2), max(0, v - h + w / 2) / (w / 2 + 2)) > 1:
                continue
            edge = a < 0 or a >= w or v >= h or kind == 'round' and math.hypot((a + .5 - w / 2) / (w / 2), max(0, v - h + w / 2) / (w / 2)) > 1
            p(x + a, y, (frame_ if a >= 0 else {'U': 'V', 'H': 'J', 'm': 't', 'c': 'e'}.get(frame_, frame_)) if edge else 'm' if a % 4 == 3 else 's' if (a + v // 9) % 3 else 't')
    for a in range(1, w - 1):                       # iron
        for v in (h // 4, h - h // 4):
            p(x + a, FOOT - 1 - v, 'b' if a % 4 else 'd')
    p(x + w - 3, FOOT - 1 - h // 2, 'r')


def human(p, x0, x1, wx, wy, lit):
    """Beams and plaster, and a steep gable."""
    w, cx = x1 - x0, (x0 + x1) / 2
    beam = lambda x, y: 'U' if (x + y) % 9 else 'L'
    for y in range(-46, FOOT):
        half = w / 2 if y >= -12 else (y + 44) * (w / 2 + 5) / 32
        for x in range(math.ceil(cx - half), math.ceil(cx + half)):
            u, a = x - x0, abs(x + .5 - cx)
            if y < -12 and half - a < 4.4:          # the edge of its roof
                p(x, y, 'k' if half - a < 1.2 and x < cx else 'j' if half - a < 1.2 or half - a < 2.6 and x < cx else 'i' if half - a < 3.4 else 'h')
                continue
            ch = 'W' if mess(5, u // 5, y // 3) > .3 and x < cx + 14 else 'V'
            if y > FOOT - 7:                        # a foot of stones
                ch = 'B' if (y - FOOT) % 3 == 0 or (u + 4 * ((y - FOOT) // 3 % 2)) % 8 == 0 else 'I' if x < cx else 'H'
            elif u < 3 or u >= w - 3 or y in (3, 4, 5) or -14 < y < -10 or y < 4 and abs(abs(u - w / 2) - 14.5) < 1.2 or -11 < y < 3 and abs(abs(u - w / 2) - 27 + (y + 11) * .9) < 1.1 or y < -12 and a < 1.4:
                ch = beam(x, y)
            p(x, y, ch)
    for x in range(x0 - 4, x1 + 4):
        p(x, -11, 'A' if x0 <= x < x1 else 'h')
    small(p, near(cx) - 4, -8, 8, 9)
    if (lit or w > 50) and cx + 13 < x1:
        door(p, x1 - 17, 9, 19)
    pane(p, 'human', wx, wy, not lit)


def elf(p, x0, x1, wx, wy, lit):
    """Tall pale stones, a slim tower, and a vine."""
    w, cx = x1 - x0, x0 + (x1 - x0) // 2
    for y in range(-47, FOOT):
        for x in range(x0, x1):
            u, a = x - x0, abs(x + .5 - cx)
            if y < -14:
                if y >= -26 and a < 11 or a < (y + 48) * .5 and y < -24:                            # the tower, and its roof
                    if y < -24:
                        half = (y + 48) * .5
                        p(x, y, 'K' if x < cx - half * .55 else 'J' if x < cx else 'I' if x < cx + half * .6 else 'H')
                        if y % 4 == 0:
                            p(x, y, 'H' if x < cx else 'C')
                    else:
                        p(x, y, 'd' if x < cx - 6 else 'c' if x < cx + 5 else 'b')
                    continue
                if y >= -21 and (u // 4) % 2 == 0 and u < w - 1:                                  # a crest of leaves along its edge
                    q = abs(u % 4 - 1.5)
                    if y >= -20 + q * 2:
                        p(x, y, 'd' if x < cx else 'c')
                    continue
                if y >= -16:
                    p(x, y, 'e' if y == -16 and x < cx else 'c')
                continue
            ch = 'b' if u in (0, w - 1) or (y + 14) % 12 == 0 or (u + 7 * ((y + 14) // 12 % 2)) % 15 == 0 else 'd' if mess(9, (u + 7 * ((y + 14) // 12 % 2)) // 15, (y + 14) // 12) > .7 or (y + 14) % 12 == 1 and x < cx + 9 else 'c'
            if y in (-14, -13):
                ch = 'e' if y == -14 and x < cx + 10 else 'b'
            if y > FOOT - 5:
                ch = 'b' if y < FOOT - 3 else 'a'
            p(x, y, ch)
    for ax in (cx - 1,):                            # a slit in the tower
        frame(p, ax - 1, -22, ax + 2, -15, 'A')
    for ax in (x0 + 11, x1 - 12):                   # pointed windows, dark
        for y in range(-9, 5):
            half = 3.4 if y > -4 else 3.4 * math.sqrt(max(0, 1 - ((y + 4) / 6) ** 2))
            for x in range(ax - 4, ax + 5):
                if abs(x - ax) <= half:
                    p(x, y, '7' if x == ax else 'A')
                elif abs(x - ax) <= half + 1.2:
                    p(x, y, 'e' if x < ax else 'b')
        frame(p, ax - 5, 5, ax + 6, 6, 'd')
    for y in range(-13, FOOT - 1):                  # the vine
        v = x0 + 5 + 2.2 * math.sin(y * .33) + 1.4 * math.sin(y * .9)
        for x in range(math.floor(v) - 1, math.floor(v) + 3):
            if mess(x, y, 3) > .24:
                p(x, y, ')' if mess(y, x, 8) > .55 else '(')
    if lit or w > 50:
        d = x1 - 14
        for y in range(FOOT - 22, FOOT):
            half = 5 if y > FOOT - 14 else 5 * math.sqrt(max(0, 1 - ((FOOT - 14 - y) / 9) ** 2))
            for x in range(d - 7, d + 8):
                a = abs(x - d)
                if a <= half:
                    p(x, y, '3' if a < .6 else '4' if x < d else '2')
                elif a <= half + 1.6:
                    p(x, y, 'e' if x < d else 'b')
        p(d + 2, FOOT - 9, 'r')
    pane(p, 'elf', wx, wy, not lit)


def dwarf(p, x0, x1, wx, wy, lit):
    """Great blocks, a flat roof to stand on, and a chimney."""
    w, cx = x1 - x0, (x0 + x1) / 2
    for y in range(-46, FOOT):
        for x in range(x0, x1):
            u = x - x0
            if y < -16:
                c = u - (w - 17)                    # the chimney
                if 0 <= c < 12 and y >= -38:
                    p(x, y, 'A' if y == -38 and 1 < c < 10 else 'J' if y < -34 and c < 7 else 'H' if y < -34 else 'B' if (y + 38) % 6 == 0 or (c + 3 * ((y + 38) // 6 % 2)) % 6 == 5 else 'I' if c < 4 else 'H' if c < 9 else 'C')
                elif y >= -23 and u % 12 < 7:       # a wall round the roof
                    p(x, y, 'K' if y == -23 else 'J' if y == -22 or u % 12 == 0 else 'C' if u % 12 == 6 else 'I' if x < cx else 'H')
                continue
            r = (y + 16) // 9
            q = (u + 9 * (r % 2)) % 18
            ch = 'B' if (y + 16) % 9 == 0 or q == 0 else 'J' if ((y + 16) % 9 == 1 or q == 1) and x < cx + 12 else 'I' if mess(4, (u + 9 * (r % 2)) // 18, r) > .5 else 'H'
            if y in (-16, -15, -14):
                ch = 'K' if y == -16 and x < cx + 8 else 'J' if y == -16 else 'H' if y == -15 else 'B'
            if u > w - 5:
                ch = {'K': 'I', 'J': 'I', 'I': 'H', 'H': 'C'}.get(ch, ch)
            p(x, y, ch)
    for ax in (x0 + 12, near(cx) + 6):              # two narrow windows, barred
        frame(p, ax - 1, -9, ax + 7, 0, 'C')
        frame(p, ax, -8, ax + 6, -1, lambda x, y: 'c' if (x - ax) % 3 == 1 else 'A')
        frame(p, ax - 2, -11, ax + 8, -9, lambda x, y: 'J' if y == -11 else 'H')
    if lit or w > 50:
        door(p, x1 - 18, 11, 17, frame_='H')
        frame(p, x1 - 22, FOOT - 22, x1 - 3, FOOT - 18, lambda x, y: 'K' if y == FOOT - 22 and x < x1 - 8 else 'J' if y == FOOT - 21 else 'H' if y < FOOT - 18 - 1 else 'B')
    pane(p, 'dwarf', wx, wy, not lit)


def orc(p, x0, x1, wx, wy, lit):
    """Logs, a roof like a tent, and the ends of its beams crossed over it like horns."""
    w, cx = x1 - x0, (x0 + x1) / 2
    for y in range(-46, FOOT):
        for x in range(x0 - 3, x1 + 3):
            u, a = x - x0, abs(x + .5 - cx)
            half = (y + 38) * (w / 2 + 4) / 36
            if y < -2:
                if a < half:
                    e = half - a
                    p(x, y, ('u' if x < cx else 't') if e < 1.6 else 's' if e < 3.4 else 'm' if e < 4.6 else ('m' if (x + 40) % 5 == 0 else 't' if x < cx and mess(6, x // 5, y // 6) > .4 else 's'))
                elif y < -34:                       # the horns
                    q = (a - (-34 - y) * .9)
                    if -1.2 < q < 1.8 and y > -46:
                        p(x, y, 'u' if x < cx else 's')
                continue
            if not 0 <= u < w:
                continue
            ch = 'm' if (y + 2) % 6 == 0 or u < 3 or u >= w - 3 else 'u' if (y + 2) % 6 == 1 and mess(7, u // 7, y // 6) > .25 and x < cx + 12 else 's' if (y + 2) % 6 == 5 or mess(2, u // 9, y // 6) < .2 else 't'
            if u in (1, w - 2):
                ch = 't'
            if y > FOOT - 3:
                ch = 'B'
            if y in (-2, -1):
                ch = 'o' if y == -1 else 'm'
            p(x, y, ch)
    for x in (near(cx) - 1,):                       # a round hole for the smoke, and a row of tusks under the roof
        for y in range(-20, -13):
            for a in range(-4, 6):
                d = math.hypot(a - .5, y + 16.5)
                if d < 4:
                    p(x + a, y, 'A' if d < 2.8 else 'u' if a < 0 else 'm')
    for k in range(7):
        ax = x0 + 6 + k * (w - 12) // 6
        for b, (l, r) in enumerate(((0, 3), (0, 3), (1, 3), (1, 2))):
            frame(p, ax - 1 + l, b, ax - 1 + r, b + 1, 'r' if b < 2 and k < 4 else 'q')
    if lit or w > 50:
        d = x1 - 17
        frame(p, d - 2, FOOT - 20, d + 13, FOOT, lambda x, y: 'u' if x < d else 'm' if x > d + 10 or y < FOOT - 18 else 'j' if (x - d + (y // 6)) % 7 < 2 else 'i')                                         # a hide hangs before it
        frame(p, d, FOOT - 3, d + 11, FOOT, 'h')
    pane(p, 'orc', wx, wy, not lit)


def merfolk(p, x0, x1, wx, wy, lit):
    """Scales, a dome, and round windows."""
    w, cx = x1 - x0, (x0 + x1) / 2
    scale = lambda x, y, dim=0: (lambda e, m: '6' if e > 3 else '8' if e < 1.3 and m > .42 - dim else '7')(math.hypot(((x - x0 + 3 * (y // 4 % 2)) % 6) - 2.5, (y % 4) - .5), mess(3, (x - x0 + 3 * (y // 4 % 2)) // 6, y // 4))
    for y in range(-46, FOOT):
        for x in range(x0 - 1, x1 + 1):
            u, a = x - x0, abs(x + .5 - cx)
            if y < -9:                              # its dome, in ribs
                r = math.hypot(a / (w / 2 - 4), (y + 9) / 27)
                if r < 1:
                    rib = near((x + .5 - cx) / (math.sqrt(max(.02, 1 - ((y + 9) / 27) ** 2)) * (w / 2 - 4)) * 4.5)
                    on = (x + .5 - cx) / (math.sqrt(max(.02, 1 - ((y + 9) / 27) ** 2)) * (w / 2 - 4)) * 4.5 - rib
                    p(x, y, '6' if abs(on) > .42 else '9' if rib < -1 and on < 0 and y < -16 else '8' if x < cx + 2 else '7')
                elif y >= -41 and a < 2.4 and y < -34:
                    p(x, y, '9' if x < cx else '8')
                elif y >= -46 and y < -40 and a < 4 - abs(y + 43):
                    p(x, y, 'd' if x < cx else 'c')
                continue
            if not 0 <= u < w:
                if y in (-9, -8, -7):
                    p(x, y, '8' if y == -9 else '6')
                continue
            ch = scale(x, y)
            if y in (-9, -8, -7):
                ch = '9' if y == -9 and x < cx else '8' if y == -9 else '7' if y == -8 else '5'
            if u in (0, w - 1):
                ch = '6'
            if y > FOOT - 6:                        # waves of stone along its foot
                q = math.sin(x * .52) * 1.4 + FOOT - 4
                ch = 'A' if y == FOOT - 1 else 'J' if abs(y - q) < .8 else 'H' if y > q else ch
            p(x, y, ch)
    for ax in (x0 + 10, near(cx), x1 - 11):
        for y in range(-5, 5):
            for a in range(-5, 6):
                d = math.hypot(a, y)
                if d < 4.4:
                    p(ax + a, y, 'A' if d < 3 else '9' if a < 0 and y < 1 else '6')
    if lit or w > 50:
        door(p, x1 - 17, 10, 19, 'round', 'H')
    pane(p, 'merfolk', wx, wy, not lit)


def beastkin(p, x0, x1, wx, wy, lit):
    """Earth, and a heavy roof of straw that hangs low over it."""
    w, cx = x1 - x0, (x0 + x1) / 2
    for y in range(-34, FOOT):
        for x in range(x0 - 4, x1 + 4):
            u, a = x - x0, abs(x + .5 - cx)
            low = 4 + 2.4 * math.sin(x * .33) * .5 + (1 if (x * 7) % 5 < 2 else 0)
            half = (w / 2 + 3) * math.sqrt(max(0, 1 - ((4 - max(y, -32)) / 37) ** 2)) if y > -33 else 0
            if y < low and a < half:
                r = (y + 40) % 9
                straw = (x * 3 + y) % 7
                p(x, y, 'm' if r == 0 and (x + y // 9) % 5 or low - y < 1.4 else 'u' if (straw < 3 and x < cx + 8 and r < 5) else 's' if straw == 5 or x > cx + 17 else 't')
                if y < -27 and a < 9 and (x + y) % 3 == 0:
                    p(x, y, 'n')
                continue
            if y < low or not 0 <= u < w:
                continue
            ch = 't' if mess(8, x // 3, y // 2) > .3 else 's'
            if x > cx + 16:
                ch = 's' if mess(8, x // 3, y // 2) > .2 else 'm'
            if y < low + 4:
                ch = 'm' if y < low + 2.4 else 's'
            if u in (0, 1, w - 1):
                ch = 'm'
            if y > FOOT - 5:
                ch = 'A' if y == FOOT - 1 else 'B' if (x + 3 * (y % 2)) % 7 == 0 else 'H'
            p(x, y, ch)
    if lit or w > 50:
        door(p, x0 + 7, 11, 19, 'round', 'm')
    pane(p, 'beastkin', wx, wy, not lit)


KINDS = dict(human=human, elf=elf, dwarf=dwarf, orc=orc, merfolk=merfolk, beastkin=beastkin)


def gate(p):
    """Two leaves of oak, a bar across, an arch of stone round it, and a wall with a walk along its top. It is shut."""
    cx = 120
    for x in range(91, 149):
        for y in range(-44, FOOT):
            a, tower = abs(x + .5 - cx), abs(abs(x + .5 - cx) - 24.5)
            if y < -26:
                if tower < 5 and y >= -38 and (y >= -34 or int(tower + (x > cx)) % 4 < 2):          # the heads of its two towers
                    p(x, y, 'K' if y in (-34, -38) else 'J' if x % 2 and y < -31 and x < cx else 'I' if (x < cx) == (abs(x + .5 - cx) > 24.5) else 'H')
                elif a < 19 and y >= -31 and (x + 60) % 9 < 5:
                    p(x, y, 'J' if y == -31 else 'I' if x < cx else 'H')
                continue
            arch = 21.4 if y > 6 else 21.4 * math.sqrt(max(0, 1 - ((6 - y) / 20) ** 2))
            if a > arch:
                ring_ = arch + 5
                ch = ('J' if x < cx else 'I') if a < ring_ and int(y * .9 + a * .6) % 6 else 'B' if a < ring_ else 'C' if (y % 8 and (x + 6 * (y // 8 % 2)) % 12) else 'B'
                if y in (-26, -25, -24):
                    ch = 'K' if y == -26 and x < cx + 10 else 'J' if y == -26 else 'H' if y == -25 else 'B'
                if tower < 5 and y > -24 and a >= ring_:
                    ch = 'B' if (y + 30) % 9 == 0 else 'I' if x + .5 < (cx - 24.5 if x < cx else cx + 24.5) else 'H'
            else:
                ch = 'A' if a < 1 else 'stm'[(int(a) // 5) % 2 * 2 if int(a) % 5 else 2]
                if int(a) % 5 == 0 and a > 1:
                    ch = 'm'
                if y in (-3, -2, 9, 10, 27, 28):    # iron bands
                    ch = 'c' if y in (-3, 9, 27) else 'a'
                    if int(a) % 5 == 2 and y in (-3, 9, 27):
                        ch = 'e'
                if 17 <= y <= 20 and a < 19:        # the bar
                    ch = 'u' if y == 17 else 't' if y < 20 else 'm'
                if 15 <= y <= 22 and 11 < a < 14:
                    ch = 'd' if y < 17 else 'b'
            if y > FOOT - 2:
                ch = 'A'
            p(x, y, ch)
    for y in range(-31, -12):                       # over it the sign of the Concord: six lamps in a ring. None of them is lit
        for x in range(110, 130):
            d = math.hypot(x + .5 - cx, y + .5 + 21.5)
            if d < 9.4:
                p(x, y, ('K' if x + y < cx - 26 else 'H') if d > 8 else 'C')
    for x, y in ((120, -27), (125, -24), (125, -18), (120, -15), (115, -18), (115, -24)):
        for a, b, ch in ((-1, -1, '8'), (0, -1, '7'), (-1, 0, '7'), (0, 0, 'A')):
            p(x + a, y + b - 1, ch)


def alley(p, x0, x1):
    """Between two houses it is dark; there are steps in it, and somebody's washing."""
    for x in range(x0, x1):
        for y in range(-46, FOOT):
            u = x - x0
            ch = 'B' if u < 2 or u > x1 - x0 - 3 else 'A'
            if y > 12 and (FOOT - 1 - y) % 6 == 5 and 1 < u < x1 - x0 - 2:
                ch = 'H' if y > 22 else 'C'
            if y < -20 and ch == 'A':
                ch = None
            if ch:
                p(x, y, ch)
    for x in range(x0, x1):
        p(x, near(-11 + 5 * (1 - ((x - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2) * .6), 'K')
    frame(p, x0 + 3, -8, x0 + 7, 0, lambda x, y: 'e' if x < x0 + 5 else 'd')


# ---- what stands before it, at the foot: low things, and a row of posts with a chain
def shade(p, cx, foot, half, deep=3):
    for y in range(foot - deep, foot + deep + 1):
        for x in range(cx - half, cx + half + 4):
            if math.hypot((x - cx - 2) / (half + 2), (y - foot) / deep) < 1:
                p(x, y, 'B')


def post(p, x, foot):
    shade(p, x, foot, 4, 2)
    for y in range(foot - 13, foot + 1):
        half = 3 if y > foot - 12 else 2
        for a in range(-half, half + 1):
            p(x + a, y, 'K' if y == foot - 13 else 'J' if a < -1 else 'I' if a < 2 else 'C')
    frame(p, x - 3, foot - 9, x + 4, foot - 7, lambda X, y: 'd' if X < x else 'b')


STANDS = [(lambda p, x=x: post(p, x, 317), 317) for x in range(-280, 521, 40)]


# ---- all of it
class Square:
    """The square, letter by letter (INK); `sky`: where it is seen."""
    def __init__(self, i):
        self.at = [[None] * WIDE for _ in range(HIGH)]
        self.sky = set()

        def p(x, y, ch):
            if X0 <= x < X0 + WIDE and Y0 <= y < Y0 + HIGH:
                self.at[y - Y0][x - X0] = ch
                self.sky.discard((x, y))
        for y in range(FOOT, Y0 + HIGH):
            for x in range(X0, X0 + WIDE):
                p(x, y, wet(x, y, i, ground(x, y, i)))
        for y in range(Y0, FOOT):                   # the sky over the roofs
            for x in range(X0, X0 + WIDE):
                t = (y + 48) / 50 + (BAYER[(y % 8) * 8 + x % 8] / 64 - .5) * .34 + .1 * math.sin(x * .021 + y * .06 + 2 * math.sin(x * .009))
                self.at[y - Y0][x - X0] = '9' if mess(x, y, 77) > .9965 and y < -14 else 'B' if t < .28 else 'C' if t < .66 else 'H'
                self.sky.add((x, y))
        for x0, x1 in ALLEYS:
            alley(p, x0, x1)
        for kind, x0, x1 in BESIDE:
            KINDS[kind](p, x0, x1, x0 + 28, 17, False)
        gate(p)
        for kind, (x0, x1), (wx, wy) in zip(PEOPLES, HOUSES, WINDOWS):
            KINDS[kind](p, x0, x1, wx, wy, True)
        for x in range(X0, X0 + WIDE):              # the shade at their feet
            for y, q in ((FOOT, 'A'), (FOOT + 1, 'A'), (FOOT + 2, 'B')):
                p(x, y, q)
        for it, _ in sorted(STANDS, key=lambda q: q[1]):
            it(p)
        for k in range(20):                         # chains from post to post
            for a in range(1, 40):
                y = near(317 - 8 + 5 * (1 - ((a - 20) / 20) ** 2))
                p(-280 + 40 * k + a, y, 'd' if a % 3 == 0 else 'b')


@lru_cache(None)
def square(i):
    return Square(i)


def picture(i, INK, morning=None):
    """As one sees it. morning(c, x, y, sky): another light on all of it."""
    s, im = square(i), Image.new('RGB', (WIDE, HIGH))
    px = im.load()
    for v, row in enumerate(s.at):
        y = v + Y0
        for u, ch in enumerate(row):
            x = u + X0
            c, sky = INK[ch], (x, y) in s.sky
            if morning:
                c = morning(c, x, y, sky)
            px[u, v] = darker(c, x, y if y > FOOT else 0, over=56, first=0) if y > -20 else darker(c, x, min(0, y + 20), over=60, first=0)
    return im


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def near(v):
    return math.floor(v + .5)
