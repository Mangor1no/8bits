"""What the sea has to do with: boats in the water, on the slip and bottom up, sunken ones and the wreck of the Patience; the crane; the fountain of the Court; what grows on a coast, pines that the wind has bent, marram, sea pinks, sea holly.
All of it from the same 25 degrees (maps/slant.py). What stands about in the white town and under the clear water is in maps/shore.py."""
import math

import numpy as np
from PIL import Image

from maps import coral as Co
from maps import harbour as Hb
from maps import houses as Q
from maps.goods import heap
from maps.kit import makers, rgb
from maps.slant import GREY, IRON, SLANT, WOOD, Pad, hash_, trim

ROPE = ['#5c3c28', '#8a6238', '#b88a50', '#dcb67c', '#f2dca8']
NET = ['#5e6a5c', '#8c9880', '#b8bd9c']
CORK = ('#8a3c24', '#d8683c', '#f6a878')
WET = ['#2c2838', '#4a4450', '#6c6468', '#8e857e', '#b2a898']                                # wood that the sea has had: grey
WEED = ['#22382e', '#36563a', '#527a46', '#78a058', '#a6c470']
FISH = [('#3c5c7c', '#6c9ab8', '#c4dce4'), ('#8a3c3c', '#d07868', '#f4c0a8'), ('#4a5a5c', '#8ca094', '#dce4d4')]
PAINTS = {'blue': ['#1e3450', '#2f5076', '#44709a', '#6494b8', '#98c0d4'], 'red': ['#4a1a24', '#7a2a2e', '#a4403a', '#c65e4a', '#e49070'], 'green': ['#1e3a34', '#2e584c', '#447866', '#649a82', '#98c4a6'],
          'white': ['#7c8494', '#aab0b6', '#cfd0cc', '#e8e6dc', '#fbf8ee'], 'yellow': ['#6a4420', '#a0702a', '#cc9a3c', '#e6bc5c', '#f8de98'], 'tar': ['#1e1a26', '#30282f', '#463a3c', '#604e4a', '#84706a'], 'wreck': WET}


# ---- boats

def _hull(p, cx, cy, long, beam, deep, c, rim=WOOD, water=None, sharp=2.5, seed=0, stem=7):
    """A boat that lies from west to east, seen a little from above: its near side from outside, its floor and its far side from within. Its left end is cut off straight. `water`: so many px under its rim it dips into the water."""
    half = lambda u: beam * max(0.0, 1 - abs(u) ** (sharp if u > 0 else 9)) ** (0.72 if u > 0 else 0.4)
    for x in range(-long, long + 1):
        u = x / long
        h, down = half(u), deep * (1 - (u * u if u > 0 else abs(u) ** 8)) ** 0.5
        rise = -stem * abs(u) ** 3 * (1 if u > 0 else 0.45)
        foot = h + rise + down
        if water is not None:
            foot = min(foot, beam * 0.9 + water - abs(u) ** 2 * 2)
        for y in range(int(h + rise), int(foot) + 1):                                          # her near side, from outside
            t = (y - h - rise) / max(1, down)
            k = (3 if t < 0.30 else 2 if t < 0.76 else 1) + (u < -0.45) - (u > 0.62)
            seam = int((t + 1.01 / max(1, down)) * 4.01) != int(t * 4.01) and t < 0.9
            p.dot(cx + x, cy + y, c[max(0, min(4, k - (1 if seam else 0)))])
        for y in range(int(-h + rise), int(h + rise) + 1):
            e = h - abs(y - rise)
            if e < 2.2:
                q = rim[5 if y < rise or e > 1 else 4]
            elif y - rise < -h * 0.42:                                                          # the far side, from inside
                q = rim[3 if int((y - rise + h) / 3) % 2 else 2]
            else:
                q = rim[1] if (y + 40) % 5 == 0 else rim[2 if hash_(x // 7, (y + 40) // 5, 1 + seed) > 0.3 else 3]
            p.dot(cx + x, cy + y, q)
    return half


def _benches(q, ox, oy, long, half, at, rim=WOOD, stem=7):
    for x in at:
        h = half(x / long) - 1
        b = Pad(8, int(h * 2) + 4)
        b.boards(0, 0, 7, int(h * 2), rim, 4, 7, int(x) + 60, True)
        q.over(b.ink(), ox + x - 4, int(oy - h - stem * abs(x / long) ** 3), 2)


def _oar(p, x0, y0, x1, y1):
    p.line(x0, y0 + 1, x1, y1 + 1, WOOD[1], 2)
    p.line(x0, y0, x1, y1, WOOD[4], 1)
    dx, dy = x1 - x0, y1 - y0
    n = math.hypot(dx, dy)
    for i in range(12):
        t = i / 11
        p.disc(x1 - dx / n * (11 - i), y1 - dy / n * (11 - i), 1.2 + 1.4 * math.sin(t * math.pi * 0.8), 1.6, WOOD[3 if i < 9 else 4])


def _flip(im, yes):
    return im.transpose(Image.FLIP_LEFT_RIGHT) if yes else im


def rowboat(c='blue', seed=0, load=None, flip=False):
    """On the slip or on the beach: two benches, her oars laid in her, a rope over her bow."""
    p = Pad(104, 60)
    long, cx, cy = 42, 48, 24
    half = _hull(p, cx, cy, long, 12, 12, PAINTS[c], seed=seed)
    im, box = p.ink(), p.im.getbbox()
    q = Pad(im.width + 6, im.height + 12)
    q.im.alpha_composite(im, (3, 9))
    ox, oy = 3 + 1 + cx - box[0], 9 + 1 + cy - box[1]
    _benches(q, ox, oy, long, half, (-22, 2))
    if load == 'nets':
        n = Pad(34, 18)
        heap(n, 16, 9, 13, 5.5, NET, seed, 3.2, 4.4)
        for i in range(6):
            n.disc(5 + i * 5, 7 + (i * 7) % 6, 1.8, 1.8, CORK[1])
            n.dot(4 + i * 5, 6 + (i * 7) % 6, CORK[2])
        q.over(n.ink(), ox + 5, oy - 9, 2)
    else:
        _oar(q, ox - 30, oy - 3, ox + 27, oy + 3)
        _oar(q, ox - 28, oy + 3, ox + 28, oy - 2)
    for i in range(9):                                                                       # the rope over her bow
        q.dot(ox + 37 - i * 0.5, oy - 6 + i * 1.7, ROPE[3 if i % 2 else 2])
    return _flip(trim(q.seal().im), flip)


def _afloat(im, top=0, keep=lambda x: True, seed=0):
    """Where she dips into the water, a broken line of light runs round her."""
    a = np.array(im)
    for x in range(a.shape[1]):
        ys = np.nonzero(a[top:, x, 3])[0]
        if len(ys) and keep(x):
            a[top + int(ys[-1]), x] = (*rgb('#d8efe8' if (x * 7 + seed) % 11 < 8 else '#86bdc0'), 255)
    im = Image.fromarray(a, 'RGBA').copy()
    return im.crop(im.getbbox())


def moored(c='red', seed=0, flip=False):
    """A fishing boat afloat: her mast, her sail made fast to the yard, nets and a crate on board."""
    p = Pad(136, 70)
    long, cx, cy = 52, 62, 30
    half = _hull(p, cx, cy, long, 14, 15, PAINTS[c], water=7, seed=seed)
    im, box, top = p.ink(), p.im.getbbox(), 78
    q = Pad(im.width + 20, im.height + 84)
    q.im.alpha_composite(im, (8, top))
    ox, oy = 8 + 1 + cx - box[0], top + 1 + cy - box[1]
    _benches(q, ox, oy, long, half, (-30,))
    n = Pad(30, 16)
    heap(n, 14, 8, 11, 4.5, NET, seed, 3, 4)
    for i in range(5):
        n.disc(5 + i * 5, 6 + (i * 5) % 5, 1.7, 1.7, CORK[1])
    q.over(n.ink(), ox + 12, oy - 8, 2)
    q.over(fishbox(seed), ox - 26, oy - 9, 2)
    m = Pad(90, 86)                                                                          # the mast, the yard with the sail made fast to it, and her pennant
    m.line(42, 4, 42, 82, WOOD[1], 4)
    m.line(42, 4, 42, 82, WOOD[4], 2)
    cloth = ('#8a3430', '#b84c40', '#d8705a') if seed % 2 else ('#cfc0a0', '#efe4cc', '#fffaf0')
    for i in range(64):
        t = i / 63
        fat = 3.4 + 0.75 * math.sin(t * 19) + 1.2 * math.sin(t * math.pi)
        m.disc(10 + 64 * t, 29 - 12 * t, 2.4, fat, cloth[1 + (i % 9 < 3) - (i % 9 > 6)])
    m.line(8, 25, 76, 12, WOOD[3], 2)
    for i in range(6):                                                                       # the ties
        x = 14 + i * 11
        m.line(x, 25 - (x - 10) * 0.19, x, 33 - (x - 10) * 0.19, ROPE[1])
    flag = '#44709a' if seed % 2 else '#c65e4a'
    for i in range(14):
        m.line(44 + i, 5 + abs(math.sin(i * 0.5)) * 1.5, 44 + i, 11 - i * 0.25 + abs(math.sin(i * 0.5)), flag if i < 9 else '#f2dca8')
    q.over(m.ink(), ox - 32, oy - 82, 0)
    q.line(ox + 12, oy - 78, ox + 46, oy - 7, ROPE[1])                                         # a stay to her bow
    q.seal()
    return _flip(_afloat(q.im, top, lambda x: abs(x - ox) < long - 2, seed), flip)


def dinghy(c='yellow', seed=0, flip=False):
    """A small one, afloat on a line."""
    p = Pad(80, 50)
    long, cx, cy = 31, 36, 20
    half = _hull(p, cx, cy, long, 10, 10, PAINTS[c], water=4, seed=seed, stem=5)
    im, box = p.ink(), p.im.getbbox()
    q = Pad(im.width + 4, im.height + 8)
    q.im.alpha_composite(im, (2, 6))
    ox, oy = 3 + cx - box[0], 7 + cy - box[1]
    _benches(q, ox, oy, long, half, (-14, 6), stem=5)
    _oar(q, ox - 20, oy - 2, ox + 20, oy + 2)
    return _flip(_afloat(q.seal().im, 0, lambda x: abs(x - ox) < long - 2, seed), flip)


def upturned(c='green', seed=0):
    """Bottom up on two trestles, half of it tarred, the pot still beside her."""
    p = Pad(104, 58)
    long, cx, cy = 42, 48, 30
    for x in range(-long, long + 1):
        u = x / long
        h = 11 * max(0.0, 1 - abs(u) ** (2.4 if u > 0 else 8)) ** (0.66 if u > 0 else 0.4)
        high = 15 * max(0.0, 1 - abs(u) ** (2.6 if u > 0 else 9)) ** 0.5
        top, foot = -high - h * 0.25 + 8, h * 0.62 + 8
        for y in range(int(top), int(foot) + 1):
            t = (y - top) / max(1, foot - top)
            k = 4 if t < 0.14 else 3 if t < 0.42 else 2 if t < 0.76 else 1
            ramp = PAINTS['tar'] if x < -4 + 3 * math.sin(y * 0.8) else PAINTS[c]
            seam = int(t * 5.01) != int((t + 1.01 / max(1, foot - top)) * 5.01) and t < 0.94
            p.dot(cx + x, cy + y, ramp[max(0, k - (1 if seam else 0) - (u > 0.66))])
        p.dot(cx + x, cy + int(top), PAINTS['tar'][4] if x < -4 else PAINTS[c][4])
        if abs(u) < 0.93:
            p.dot(cx + x, cy + int(foot), WOOD[4])
            p.dot(cx + x, cy + int(foot) + 1, WOOD[2])
    for x in (-24, 20):                                                                      # the trestles
        for s in (-4, 4):
            p.line(cx + x + s * 0.5, cy + 15, cx + x + s, cy + 24, WOOD[3], 2)
        p.box(cx + x - 6, cy + 15, cx + x + 7, cy + 17, WOOD[4])
    im = p.ink()
    t = Pad(14, 14)                                                                          # the pot of tar
    t.round(6, 5, 5, 6, lambda a, u: IRON[2 if u > 0.2 else 3], 4.6)
    t.lid(6, 5, 5, IRON[4])
    t.lid(6, 5, 3.8, '#1e1a26')
    q = Pad(im.width + 10, im.height + 4)
    q.im.alpha_composite(im, (0, 0))
    q.over(t.ink(), im.width - 6, im.height - 13, 0)
    return trim(q.im)


def sunk(seed=0, flip=False):
    """One of three that came back without anybody in them, and nobody had the heart to pull them out: her bow still looks over the water, the rest of her has gone under. What is under it, one doesn't see."""
    p = Pad(120, 84)
    cx, cy, long = 50, 44, 50
    for x in range(-long, long + 1):
        u = x / long
        up = 2.5 + 0.29 * x + 9 * max(0, u) ** 3                                                   # how high her rim stands over the water there
        if up <= 0:
            continue
        h = 13 * max(0.0, 1 - abs(u) ** 2.5) ** 0.72
        side = min(up, 17 * (1 - u * u) ** 0.5 + 8 * max(0, u) ** 2)
        far, near = -h - up, h - up
        for y in range(int(far), int(far + min(up, 9)) + 1):                                         # the far side, from within, down to the water that stands in her
            p.dot(cx + x, cy + y, WET[2 if int(y - far) // 3 % 2 else 1])
        for y in range(int(near), int(near + side) + 1):                                             # the near side, from without
            t = (y - near) / max(1, side)
            seam = int((y - near) // 4) != int((y + 1 - near) // 4) and t < 0.9
            k = (3 if t < 0.3 else 2 if t < 0.72 else 1) - seam - (u > 0.72)
            p.dot(cx + x, cy + y, WEED[1 + (x % 3 == 0)] if t > 0.66 and hash_(x // 3, 2, seed) > 0.5 else WET[max(0, k)])
        for d in (0, 1):                                                                         # her rim
            p.dot(cx + x, cy + far + d, WET[4])
            p.dot(cx + x, cy + near - d, WET[4 if d == 0 else 3])
    im, box = p.ink(), p.im.getbbox()
    q = Pad(im.width + 12, im.height + 34)
    q.im.alpha_composite(im, (4, 32))
    ox, oy = 5 + cx - box[0], 33 + cy - box[1]
    a = np.array(q.im)                                                                       # (within her too the water draws its line of light: the sea itself stands in her)
    for x in range(a.shape[1]):
        on = a[..., x, 3] > 0
        ends = np.nonzero(on[:-1] & ~on[1:])[0]
        if len(ends) > 1:
            a[ends[0], x] = (*rgb('#d8efe8' if (x * 5 + seed) % 9 < 6 else '#86bdc0'), 255)
    q.im = Image.fromarray(a, 'RGBA').copy()
    if seed % 2 == 0:                                                                        # what is left of her mast, and a rag on it
        m = Pad(40, 50)
        m.line(6, 46, 22, 4, WET[1], 4)
        m.line(6, 46, 22, 4, WET[4], 2)
        for i in range(12):
            m.line(20 + i * 0.8, 9 + i, 30 - i * 0.2, 11 + i, ('#8e857e', '#b2a898', '#d8cdb8')[i % 3])
        q.over(m.ink(), ox + 2, oy - 52, 0)
    return _flip(_afloat(q.im, 0, lambda x: x < ox + 36, seed), flip)


def wreck(seed=0, flip=False):
    """The Patience, or what the sand has left of her: she lies on her keel up to the waist in it, her planks stove in, so that one looks through at her timbers; her deck is gone and her mast has broken off."""
    p = Pad(210, 120)
    long, cx, cy, deep = 88, 98, 66, 34
    brown = ['#2e222c', '#4e3836', '#705046', '#946e5a', '#ba977a', '#d8bd9c']
    half = lambda u: 21 * max(0.0, 1 - abs(u) ** (2.6 if u > 0 else 7)) ** (0.66 if u > 0 else 0.4)
    gaps = [(-0.62, 0.34, 0.17, 0.30), (-0.08, 0.52, 0.22, 0.26), (0.40, 0.30, 0.13, 0.24), (0.62, 0.70, 0.10, 0.16)]
    for x in range(-long, long + 1):
        u = x / long
        h = half(u)
        rise = -20 * max(0, u) ** 2.6 - 9 * max(0, -u) ** 3                                        # her bow and her stern stand higher
        sand = h * 0.9 + 17 + 2.2 * math.sin(x * 0.11 + seed) - 5 * abs(u) ** 2                    # up to here she lies in the sand
        far, near = -h + rise, h + rise
        torn = 3 * hash_(x // 6, 4, seed) + 5 * (hash_(x // 17, 7, seed) > 0.66)                    # where her rail was
        timber = (x + 200) % 13 < 4
        for y in range(int(far - (4 if timber else 0)), int(far + deep * 0.5) + 1):                  # the far side, from within: planks, and the timbers that hold them
            if y < near + torn:
                v = (y - far) % 7
                c = brown[3 if (x + 200) % 13 < 2 else 2] if timber else brown[0 if v >= 6 else 1]
                p.dot(cx + x, cy + y, c)
        for y in range(int(far + deep * 0.5) + 1, int(near + torn) + 1):                           # and the dark in her hold
            dune = near + torn - 9 - 5 * math.sin((u + 1.1) * 2.1) - 2 * math.sin(x * 0.13)               # (the wind has carried it in)
            p.dot(cx + x, cy + y, ('#e8d8b0' if y < dune + 1.5 else '#c9b184' if (y * 5 + x) % 23 < 4 else '#dcc89c') if y > dune else brown[2] if timber and y < far + deep * 0.5 + 5 else '#2e222c')
        for y in range(int(near + torn), int(sand) + 1):                                           # the near side, from without
            t = (y - near) / max(1, sand - near)
            hole = any(abs(u - a) / w + abs(t - b) / q < 1 + 0.35 * math.sin(x * 0.9 + y * 0.5) * 0.6 for a, b, w, q in gaps)
            line = (y - near) % 7
            if hole:
                c = brown[3 if (x + 200) % 13 < 2 else 2] if timber else '#211a26'
            else:
                k = (4 if t < 0.16 else 3 if t < 0.55 else 2) - (line >= 6) * 2 + (line < 1) - (u > 0.66) - (hash_(x // 11, int((y - near) // 7), seed) > 0.78)
                c = brown[max(0, min(5, k))]
                if line == 3 and (x + int((y - near) // 7) * 9) % 26 == 4:
                    c = brown[0]
            p.dot(cx + x, cy + y, c)
        if sand - near > 4:                                                                      # sand that has blown against her
            for d in range(4):
                p.dot(cx + x, cy + sand + d - 1, ('#c9b184', '#dcc89c', '#e8d8b0', '#dcc89c')[d])
    for j in range(40):                                                                      # her stem
        for d, k in enumerate((5, 4, 3, 2, 1)):
            p.dot(cx + long - 1 + d + 5 * (j / 40) ** 2, cy + 14 - j, brown[k])
    im, box = p.ink(), p.im.getbbox()
    q = Pad(im.width + 20, im.height + 62)
    q.im.alpha_composite(im, (8, 58))
    ox, oy = 9 + cx - box[0], 59 + cy - box[1]
    m = Pad(60, 92)                                                                          # the stump of her mast, a yard that hangs from it by one rope, and a rag of her sail
    for d, k in enumerate((1, 4, 4, 3, 2, 1)):
        m.line(18 + d, 88, 24 + d, 16 + (d * 5) % 7, brown[k])
    m.line(10, 30, 52, 46, brown[1], 3)
    m.line(10, 29, 52, 45, brown[4])
    for i in range(24):
        drop = 12 + 7 * math.sin(i * 0.5) + 6 * hash_(i // 3, 3, seed)
        m.line(24 + i, 38 + i * 0.38, 24 + i * 0.94, 38 + i * 0.38 + drop, ('#a89c88', '#cabfa8', '#e0d6c0', '#cabfa8')[i % 4])
    q.over(m.ink(), ox - 46, oy - 92, 0)
    return _flip(trim(q.im), flip)


# ---- what fishermen have standing about


def fishbox(seed=0):
    """A flat crate, fish on ice in it."""
    p = Pad(30, 21)
    p.box(1, 1, 28, 12, WOOD[2])
    p.box(3, 2, 26, 11, '#dcebf0')
    for i in range(22):
        p.dot(3 + (i * 7) % 23, 2 + (i * 5) % 9, '#ffffff' if i % 2 else '#a8c8d8')
    for i, (x, y) in enumerate(((8, 4), (18, 4), (12, 8), (21, 8))):
        lo, mi, hi = FISH[(i + seed) % 3]
        p.disc(x, y, 4.4, 1.9, lo)
        p.disc(x, y - 0.3, 3.6, 1.3, mi)
        p.line(x - 2, y - 1, x + 1, y - 1, hi)
        p.line(x + 4, y, x + 6, y - 1, lo)
        p.line(x + 4, y, x + 6, y + 1, lo)
        p.dot(x - 3, y, '#1e1a26')
    p.boards(1, 12, 28, 19, WOOD, 3, 4, seed)
    for x in (1, 25):
        p.box(x, 11, x + 3, 19, WOOD[4])
    return p.ink()


def crane(seed=0):
    """The crane of the quay: a post that turns, a jib with a stay, a wheel to wind by; on its hook a bale that has been hanging there since breakfast."""
    p = Pad(118, 138)
    bx = 34
    base = Pad(60, 34)                                                                       # its stone foot
    base.round(28, 12, 23, 12, lambda t, u: GREY[1] if int(t * 12) == 6 or (int(u * 24 + 40) + (t > 0.5) * 5) % 11 == 0 else GREY[3 if u < -0.35 else 2], 24)
    base.lid(28, 12, 23, GREY[4])
    base.lid(28, 12, 18, GREY[3])
    p.over(base.ink(), bx - 28, 102, 0)
    for d, k in ((-5, 2), (-4, 4), (-3, 4), (-2, 3), (-1, 3), (0, 3), (1, 3), (2, 2), (3, 2), (4, 1)):
        p.line(bx + d, 20, bx + d, 113, WOOD[k])
    for y in (30, 66, 98):
        p.box(bx - 6, y, bx + 6, y + 4, IRON[2])
        p.box(bx - 6, y, bx + 6, y + 1, IRON[4])
    for d, k in enumerate((5, 4, 3, 3, 2, 1)):                                                # the jib, and the strut under it
        p.line(bx + 4, 52 + d, 100, 14 + d, WOOD[k])
    for d, k in enumerate((4, 3, 2, 1)):
        p.line(bx + 4, 92 + d, 74, 30 + d, WOOD[k])
    p.line(bx, 20, 99, 14, ROPE[1], 2)
    p.line(bx, 19, 99, 13, ROPE[3])
    for r, c in ((5, IRON[1]), (4, IRON[3]), (1.6, IRON[5])):
        p.disc(100, 17, r, r, c)
    p.line(104, 18, 104, 72, ROPE[2])
    for y in range(62, 95):                                                                  # the wheel
        for x in range(bx - 32, bx + 5):
            d = math.hypot(x - bx + 14, y - 78)
            if 10.6 < d < 15.5:
                p.dot(x, y, WOOD[1] if d > 14.4 or d < 11.5 else WOOD[4 if x + y < bx + 64 else 3])
    for k in range(6):
        t = k * math.tau / 6 + 0.3
        p.line(bx - 14, 78, bx - 14 + 12 * math.cos(t), 78 + 12 * math.sin(t), WOOD[3], 2)
    p.disc(bx - 14, 78, 3.2, 3.2, IRON[3])
    p.disc(bx - 14.5, 77.5, 1.4, 1.4, IRON[5])
    im, box = p.ink(), p.im.getbbox()
    b = Pad(30, 34)                                                                          # the bale, in a sling
    b.line(13, 0, 4, 10, ROPE[2])
    b.line(13, 0, 23, 10, ROPE[2])
    b.box(2, 10, 26, 28, '#b8945c')
    b.box(2, 10, 26, 15, '#dcbc84')
    b.box(18, 15, 26, 28, '#94703f')
    for x in (7, 18):
        b.box(x, 10, x + 2, 28, ROPE[0])
    b.box(2, 20, 26, 21, ROPE[0])
    q = Pad(im.width + 16, im.height + 6)
    q.im.alpha_composite(im, (0, 0))
    q.over(b.ink(), 104 - box[0] + 1 - 14, 70 - box[1], 0)
    return trim(q.im)


# ---- what the sea throws up


def weed(seed=0):
    """What the tide left: a line of weed, with a cork in it."""
    p, r = Pad(50, 16), np.random.default_rng(seed + 9)
    for i in range(26):
        x, y, t, n = r.uniform(4, 44), r.uniform(5, 12), r.uniform(-0.6, 0.6), int(r.uniform(4, 9))
        c = WEED[int(r.integers(0, 4))]
        for j in range(n):
            p.dot(x + j * math.cos(t), y + j * math.sin(t) + math.sin(j * 0.8), c)
    if seed % 3 == 0:
        p.disc(30, 8, 2.6, 2.6, CORK[0])
        p.disc(29.6, 7.6, 1.8, 1.8, CORK[1])
    return p.im.crop(p.im.getbbox())


def planks(seed=0):
    """Wreckage: boards with their nails still in them."""
    q = Pad(66, 38)
    for x0, y0, x1, y1, w in ((4, 24, 46, 12, 6), (16, 8, 58, 24, 6), (8, 14, 34, 28, 5))[:3 - seed % 2]:
        p = Pad(66, 38)
        for d in range(w):
            p.line(x0, y0 + d, x1, y1 + d, WET[4 if d == 0 else 1 if d == w - 1 else 3 if d < 3 else 2])
        for t in (0.12, 0.88):
            p.dot(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + 2, '#1e1a26')
        q.over(p.seal().im, 0, 0, 2)
    return trim(q.im)


# ---- the merfolk's


def shell_fountain(seed=0):
    """Three shells, the water running from one into the next: it is the harbour's water, washed."""
    q = Pad(100, 100)
    for cy, R, high, c in ((70, 44, 14, Co.PEARL), (42, 27, 10, Co.CORAL), (20, 15, 7, Co.SHELL)):
        p = Pad(100, 100)

        def skin(t, u):
            rib = abs((math.asin(max(-1, min(1, u))) * 4.4 + 0.5) % 1 - 0.5) > 0.36
            return c[max(0, min(4, int(2.9 - u * 1.3 - t * 0.9 - rib)))]
        p.round(49, cy, R, high, skin, R * 0.62)
        p.lid(49, cy, R, c[4])
        p.lid(49, cy, R - 3, '#35687c')
        p.lid(49, cy - 1, R - 5, '#629ea9')
        for i in range(int(R * 0.9)):
            t, far = i * 2.4, (R - 8) * (((i * 37) % 100 / 100 + seed / 8) % 1) ** 0.5                    # (rings that run outwards, where the water falls in)
            p.dot(49 + far * 0.9 * math.cos(t), cy + far * 0.42 * math.sin(t), '#d8efe8' if i % 3 else '#86bdc0')
        if cy < 60:                                                                          # a stem under it
            s = Pad(100, 100)
            s.box(44, cy + high + 4, 55, cy + 30, c[2])
            s.box(44, cy + high + 4, 47, cy + 30, c[4])
            s.box(52, cy + high + 4, 55, cy + 30, c[1])
            q.over(s.seal().im, 0, 0, 0)
        q.over(p.seal().im, 0, 0, 0)
    for cy, R in ((42, 27), (20, 15)):                                                       # what runs over
        for i in range(-4, 5):
            x = 49 + i * R * 0.23
            y0 = int(cy + R * SLANT * math.sqrt(max(0, 1 - ((x - 49) / R) ** 2)))
            for y in range(y0, y0 + (20 if cy > 30 else 15)):
                if (y + i * 3 - seed) % 7 < 5:
                    q.dot(x, y, '#d8efe8' if (y + i - seed) % 3 == 0 else '#a8dcf0')
                    q.dot(x + 1, y, '#86bdc0')
    for r, k in ((6, '#8e96b0'), (5.2, '#c8ccd4'), (4, '#eeeae0')):
        q.disc(49 - (6 - r) * 0.3, 14 - (6 - r) * 0.3, r, r, k)
    q.disc(47, 12, 1.4, 1.2, '#ffffff')
    return trim(q.im)


# ---- what grows here

PINE = ['#0f2f34', '#1b4440', '#2c5a46', '#43704a', '#63894f', '#8ba660', '#b8c47c']
SALT = ['#3a4c3a', '#5c6c44', '#7e8a52', '#a0a668', '#bfc088', '#d8d6a8', '#ecebc8']


def pine(seed=0, big=1.0):
    """A pine as the wind from the sea wants it: bent, all its green on the lee side."""
    from maps import flora as F
    rng = np.random.default_rng(seed + 50)
    w, h = 126, 122
    a = np.zeros((h, w, 4), np.uint8)
    R = [rgb(c) for c in ('#2e1a22', '#5a3026', '#87492c', '#b06c38', '#d49650', '#eebc78')]
    lean, n = rng.uniform(20, 30) * big, int(74 * big)

    def limb(x0, y0, dx, dy, w0, w1, steps, bow):
        for i in range(steps):
            t = i / steps
            x, y, half = x0 + dx * t ** bow, y0 + dy * t, w0 + (w1 - w0) * t + (2.4 * (1 - t / 0.12) if t < 0.12 and w0 > 3 else 0)
            for d in range(-int(half) - 1, int(half) + 2):
                if abs(d) <= half:
                    u = d / max(0.5, half)
                    k = (4 if u < -0.35 else 3 if u < 0.2 else 2) - ((i * 3 + d * 5) % 11 == 0)
                    if 0 <= int(y) < h and 0 <= int(x + d) < w:
                        a[int(y), int(x + d)] = (*R[max(1, k)], 255)
    x0, y0 = 42, 116
    limb(x0, y0, lean, -n, 4.6 * big, 2.6 * big, n * 2, 1.7)
    limb(x0 + lean * 0.38, y0 - n * 0.56, 26 * big, -n * 0.26, 2.2 * big, 1.4, 60, 0.9)
    limb(x0 + lean * 0.30, y0 - n * 0.50, -13 * big, -n * 0.24, 1.9 * big, 1.2, 50, 0.9)
    cx, cy = x0 + lean, y0 - n
    balls = [(cx - 2, cy - 7, 20 * big, 9 * big), (cx + 23 * big, cy + 1, 18 * big, 8.5 * big), (cx - 25 * big, cy + 11 * big, 14 * big, 7.5 * big), (cx + 32 * big, cy + 16 * big, 14 * big, 7 * big), (cx + 6, cy + 5, 23 * big, 8.5 * big)]
    return F.over(F.rim(a, R[0]), F.crown(w, h, balls, PINE, seed + 5, 3.2))


def coconut(seed=0):
    """One that has come down; or the two halves of it."""
    p = Pad(20, 12)
    if seed % 2:
        for x in (5, 13):
            p.disc(x, 6, 4.2, 3.4, '#5a3826')
            p.disc(x, 5.2, 3.2, 2.2, '#fbf6ea')
            p.disc(x, 5.6, 1.9, 1.1, '#cfc8b8')
    else:
        p.disc(8, 6, 4.4, 4.2, '#5a3826')
        p.disc(7.4, 5.4, 3.3, 3.1, '#8a5a34')
        p.disc(6.4, 4.2, 1.3, 1.2, '#c48c54')
    return trim(p.ink())


def marram(seed=0):
    """The grass that holds the dunes: stiff, pale, all of it combed one way."""
    rng = np.random.default_rng(seed + 70)
    p = Pad(30, 24)
    for i in range(13):
        x0, n, lean = 5 + i * 1.5, int(rng.integers(10, 19)), rng.uniform(1.5, 7)
        for j in range(n):
            t = j / n
            p.dot(x0 + lean * t * t, 21 - j, SALT[1 if t < 0.2 else 2 if t < 0.5 else 3 if t < 0.8 else 4])
    return trim(p.im)


def thrift(seed=0, c=('#9c4a68', '#d07a94', '#f4b4c0')):
    """Sea pinks on their cushion."""
    rng = np.random.default_rng(seed + 80)
    p = Pad(26, 22)
    for x in range(-9, 10):
        for y in range(int(5 * math.sqrt(max(0, 1 - (x / 9.6) ** 2))) + 1):
            p.dot(12 + x, 19 - y, SALT[0 if y == 0 else 2 if (x + y * 3) % 4 else 3])
    for i, n in enumerate(rng.permutation([5, 7, 9, 10, 12, 13])):
        x, n = 4 + i * 3.1 + rng.uniform(-0.6, 0.6), int(n)
        p.line(x, 17, x, 17 - n, SALT[1])
        p.disc(x, 16 - n, 1.7, 1.5, c[1])
        p.dot(x - 1, 15 - n, c[2])
        p.dot(x + 1, 17 - n, c[0])
    return trim(p.im)


def holly(seed=0):
    """Sea holly: blue, and no fun to sit on."""
    return thrift(seed + 40, ('#3c5a84', '#6c94bc', '#b4d0e4'))


def potato(seed=0):
    """A potato in flower, as they stand in rows on the people's new fields."""
    p = Pad(20, 17)
    for i in range(16):
        t = i * 2.4
        r = 6.4 * ((i + 0.5) / 16) ** 0.5
        p.disc(9 + r * math.cos(t), 10 + r * 0.62 * math.sin(t), 2.1, 1.7, ('#2b6046', '#427648', '#64904e', '#93b05e')[min(3, int(1.6 - math.sin(t) * 1.4 + (i % 3 == 0)))])
    if seed % 3:
        for x, y in ((6, 6), (12, 7)):
            p.disc(x, y, 1.6, 1.4, '#f4eef4')
            p.dot(x, y, '#e8b84a')
    return trim(p.seal('#1c4a44').im)


makers(globals(), rowboat='boat', moored='boat', dinghy='boat', upturned='boat', sunk='boat', wreck='ruin', fishbox='crates', crane='monument', weed='rubble', planks='rubble', shell_fountain='fountain', pine='tree', coconut='rubble', marram='tuft',
       thrift='blossoms', holly='blossoms', potato='tuft')
SHEETS = {'fountain-shell': (lambda: [shell_fountain(i) for i in range(8)], 110)}


def sheet():
    """One of each, for looking at."""
    return [rowboat(), rowboat('red', 1, 'nets', True), moored(), moored('blue', 1, True), dinghy(), upturned(), sunk(), sunk(1, True), wreck(), fishbox(), crane(), weed(), planks(), shell_fountain(), pine(), pine(1, 0.86), coconut(), coconut(1), marram(), marram(1), thrift(), holly(), potato(), potato(1)]
