"""The big bosses, drawn in 2D the Forge Warden's way (lib/draw2d.py), no longer rendered from 3D models.

Each boss is drawn by hand, piece by piece, in three views: facing down (at us), facing right and facing up
(away); the diagonals use the side view and the left side is the right side mirrored (as the Warden and
Ember are drawn). Every animation frame is drawn by moving, turning and swapping pieces.

DRAWN[boss] = (draw, (W, H, ox, oy), [(anim, frames, ms)]); draw(view, anim, t, i) -> {'body': Pic,
'front': Pic | None, 'back': Pic | None}: the body is mirrored for the left side; props fixed in the arena
(swords stuck in the ground) are not, and go in front of or behind it. boss_assets packs them.
"""
import math

from lib.draw2d import Pic, Pal, ell, cap, tube, poly, line, bez, move, union, ease, S, _h, mix, rgb, TAU

DRAWN = {}
DIR8 = ['right', 'down-right', 'down', 'down-left', 'left', 'up-left', 'up', 'up-right']
VIEW = {'right': ('right', False), 'down-right': ('right', False), 'down': ('down', False),
        'down-left': ('right', True), 'left': ('right', True), 'up-left': ('right', True), 'up': ('up', False),
        'up-right': ('right', False)}


def frames(boss):
    """({anim: {dir: [images]}}, canvas, anims), as boss_assets.frames_of gives them."""
    draw, canvas, anims = DRAWN[boss]
    W, H, ox, oy = canvas
    fr = {}
    for a, n, ms in anims:
        fr[a] = {}
        cache = {}
        for d in DIR8:
            view, mir = VIEW[d]
            fs = []
            for i in range(n):
                if (view, i) not in cache:
                    cache[(view, i)] = draw(view, a, i / n, i)
                parts = cache[(view, i)]
                from PIL import Image
                im = Image.new('RGBA', (W, H))
                if parts.get('back'):
                    im.alpha_composite(parts['back'].image())
                im.alpha_composite(parts['body'].image(mirror=mir, ax=ox))
                if parts.get('front'):
                    im.alpha_composite(parts['front'].image())
                fs.append(im)
            fr[a][d] = fs
    return fr, canvas, anims


# ---------------------------------------------------------------------------
# Shared bits
# ---------------------------------------------------------------------------
LAVA = [(255, 224, 138), (255, 176, 64), (255, 122, 42), (200, 74, 26)]
STEEL = Pal('#E2E6EA', '#AEB4BC', '#7C838D', '#525862', '#33373F')
HOTSTEEL = Pal('#FFE08A', '#FFB040', '#FF7A2A', '#C84A1A', '#7A2A10', out='#3A1408')
WOOD = Pal('#8A6844', '#6A4E34', '#4E3826', '#33241A', '#1F160F')
IRON = Pal('#6A6A78', '#4E4E5A', '#383842', '#26262E', '#17171D')


def rock(x0, y0, x1, y1, seed, p=2.6, taper=0.0, chip=0.12, facets=None, rot=0.0, shift=0):
    """A rock filling about x0..x1, y0..y1 (cleansed._rock): faceted, chipped, bevelled."""
    return ell((x0 + x1 + 1) / 2, (y0 + y1 + 1) / 2, (x1 - x0 + 1) / 2, (y1 - y0 + 1) / 2, seed, p=p, taper=taper,
               chip=chip, tex='rock', facets=facets, rot=rot, shift=shift)


def grooves(pic, cells, pal, xs, y0, y1, glow=None, hot=0):
    """Fingers or toes (cleansed._grooves): a dark groove at each x, a lit edge left of it, lava in the middle one."""
    for gx in xs:
        for y in range(y0, y1 + 1):
            if (gx, y) in cells:
                pic.paint([(gx, y)], pal, 4)
                if (gx - 1, y) in cells:
                    pic.shift([(gx - 1, y)], -1)
    if glow is not None:
        gx, my = xs[len(xs) // 2], (y0 + y1) // 2
        cols = (LAVA[1], LAVA[2], LAVA[3]) if hot else (LAVA[2], LAVA[3], LAVA[3])
        glow.update({(gx, my - 1 + k): cols[k] for k in range(3) if (gx, my - 1 + k) in cells})


def crack(pic, cells, pts, hot, glow, pal):
    """A crack across a piece: a dark cut with a lit lip right of it, molten in the middle."""
    path = []
    for a, b in zip(pts, pts[1:]):
        for q in line(a, b):
            if q not in path:
                path.append(q)
    path = [q for q in path if q in cells]
    pic.paint(path, pal, 4)
    pic.shift([(x + 1, y) for x, y in path if (x + 1, y) in cells and (x + 1, y) not in path], -1)
    n = len(path)
    for j, q in enumerate(path):
        if 0 < j < n - 1 and (n < 6 or 0.15 < j / n < 0.85):
            glow[q] = LAVA[(0 if hot else 1) + (j % 3 == 0)]


def sword(pic, x, y, ang, seed, hot=False):
    """A sword stuck in the ground at (x, y), leaning ang degrees."""
    a = math.radians(ang)
    up = lambda d, s=0: (x + math.sin(a) * d + math.cos(a) * s, y - math.cos(a) * d + math.sin(a) * s)
    blade = poly([up(0, -1.6), up(15, -1.6), up(15, 1.6), up(0, 1.6)], seed)
    pic.put(blade, HOTSTEEL if hot else STEEL)
    for d in range(1, 15):                                   # the fuller, a lit line down the blade
        q = tuple(int(round(v)) for v in up(d, -0.4))
        if q in blade:
            pic.paint([q], HOTSTEEL if hot else STEEL, 0 if d % 4 else 1)
    pic.put(cap(up(16, -4.5), up(16, 4.5), 1.3, 1.3, seed + 1), IRON)
    pic.put(cap(up(17.5), up(21.5), 1.2, 1.2, seed + 2), WOOD)
    pic.put(ell(*up(23), 1.8, 1.8, seed + 3), IRON)


# ---------------------------------------------------------------------------
# The Cinder Golem (Ch 14): a hulk of black basalt split by molten seams, a forge hammer in its fist, an anvil
# before it and the swords of the miners it beat stuck in the ground around it. Idle (it breathes; the seams
# pulse; an ember drifts up) and slam (the hammer goes up behind its head and comes down on the anvil).
# ---------------------------------------------------------------------------
BASALT = Pal('#6A6472', '#4C4756', '#36323F', '#25222D', '#17151D', out='#0A080D')
BASALT_FAR = Pal('#4C4756', '#36323F', '#28252F', '#1C1A23', '#121017', out='#08070A')
ANVIL = Pal('#7A7A88', '#5A5A68', '#41414D', '#2C2C36', '#1B1B22', out='#0B0B10')


def _hammer(pic, fist, head, seed, hot):
    """A forge hammer: a haft from the fist to a heavy iron head across its end."""
    fx, fy = fist
    hx, hy = head
    L = math.hypot(hx - fx, hy - fy) or 1
    ex, ey = (hx - fx) / L, (hy - fy) / L
    pic.put(cap((fx - ex * 6, fy - ey * 6), (hx, hy), 2.6, 2.6, seed), WOOD)
    px, py = -ey, ex
    hd = poly([(hx + px * 13 - ex * 1, hy + py * 13 - ey * 1), (hx + px * 13 + ex * 12, hy + py * 13 + ey * 12),
               (hx - px * 13 + ex * 12, hy - py * 13 + ey * 12), (hx - px * 13 - ex * 1, hy - py * 13 - ey * 1)], seed + 1)
    pic.put(hd, ANVIL)
    band_ = [q for q in hd if abs((q[0] + 0.5 - hx) * ex + (q[1] + 0.5 - hy) * ey - 5) < 1]
    pic.shift(band_, 1)
    if hot:
        face = [q for q in hd if abs((q[0] + 0.5 - hx) * px + (q[1] + 0.5 - hy) * py) > 11.5]
        pic.emit({q: LAVA[1] for q in face}, halo=LAVA[1])


def _anvil(pic, x, y, seed, side=False):
    """An anvil on its block, its face at y."""
    if side:
        pic.put(rock(x - 7, y + 4, x + 7, y + 16, seed, p=4, chip=0.03, facets=2), BASALT)
        pic.put(poly([(x - 16, y), (x + 13, y), (x + 9, y + 5), (x - 9, y + 5)], seed + 1), ANVIL)
        pic.put(poly([(x - 22, y), (x - 16, y), (x - 16, y + 3)], seed + 2), ANVIL)
    else:
        pic.put(rock(x - 8, y + 4, x + 8, y + 15, seed, p=4, chip=0.03, facets=2), BASALT)
        pic.put(rock(x - 12, y - 3, x + 12, y + 5, seed + 1, p=5, chip=0.0, facets=1), ANVIL)
    face = [q for q, v in pic.px.items() if v[0] is ANVIL and q[1] == y - (0 if side else 3) + 1]
    pic.shift(face, -1)


def cinder_golem(view, anim, t, i):
    W, H, FX, FY = 220, 220, 110, 176
    pic = Pic(W, H)
    up = 0
    raise_, slam = 0.0, 0.0
    if anim == 'idle':
        up = -1 if i in (2, 3, 4) else 0
        hot = 1 if i in (2, 3, 4) else 0
    else:
        hot = 1 if i in (4, 5, 6) else 0
        raise_ = [0.25, 0.6, 0.9, 1.0, 0, 0, 0, 0][i]
        slam = [0, 0, 0, 0, 1.0, 0.85, 0.6, 0.25][i]
        up = [-1, -2, -3, -3, 2, 2, 1, 0][i]
    lean = int(round(slam * 4))
    glow = {}
    B, BF = BASALT, BASALT_FAR

    if view == 'down':
        if raise_ and raise_ > 0.5:                                           # the hammer up behind its head
            fist = (FX + 30 - raise_ * 10, FY - 100 - raise_ * 26 + up)
            _hammer(pic, fist, (fist[0] - 6 - raise_ * 8, fist[1] - 26), 70, False)
        for lx, sd in ((FX - 30, 1), (FX + 8, 2)):                            # legs, set wide
            pic.put(rock(lx, FY - 40, lx + 22, FY - 12, 10 + sd, taper=0.2), B)
            fx0 = lx - 3 + (sd == 2) * 2
            foot = pic.put(rock(fx0, FY - 15, fx0 + 26, FY, 20 + sd, p=3, chip=0.06, facets=2), B)
            grooves(pic, foot, B, (fx0 + 8, fx0 + 13, fx0 + 18), FY - 7, FY - 1, None, hot)
        pic.put(rock(FX - 24, FY - 52, FX + 23, FY - 30, 30, p=3), B)          # hips
        belly = pic.put(rock(FX - 26, FY - 70 + up + lean, FX + 25, FY - 44 + up, 31, p=3, facets=3), B)
        for x in range(FX - 22, FX + 22):                                     # a band of strata
            y = FY - 55 + up + (x * 7 // 23) % 2
            if (x, y) in belly and _h(x - FX, 0, 33) > 0.2:
                pic.paint([(x, y)], B, 3)
                pic.shift([(x, y - 1)], -1)
        chest = {}
        for px0, sd in ((FX - 33, 3), (FX + 1, 4)):                           # two chest slabs
            chest.update(pic.put(rock(px0, FY - 100 + up + lean, px0 + 32, FY - 62 + up + lean, 40 + sd, taper=0.25), B))
        crack(pic, chest, [(FX - 20, FY - 92 + up + lean), (FX - 16, FY - 84 + up + lean), (FX - 18, FY - 78 + up + lean),
                           (FX - 12, FY - 70 + up + lean)], hot, glow, B)
        crack(pic, chest, [(FX + 22, FY - 90 + up + lean), (FX + 17, FY - 82 + up + lean), (FX + 20, FY - 74 + up + lean)], hot, glow, B)
        for y in range(FY - 96 + up + lean, FY - 66 + up + lean):            # the seam between the slabs runs molten
            for x in (FX, FX + 1):
                if (x, y) in chest and (y + i) % 5 != 0:
                    glow[(x, y)] = LAVA[1 + (y % 3 == 0) - hot]
        for side in (-1, 1):                                                  # arms
            ax = FX + side * 46
            hold = side > 0
            if (hold and raise_) or (not hold and raise_ > 0.5):
                sx0 = FX - 58 if side < 0 else FX + 16
                pic.put(rock(sx0, FY - 112 + up, sx0 + 42, FY - 78 + up, 70 + side, p=2.3, chip=0.15), B)
                continue
            if hold and slam:
                fist = (FX + 22, FY - 40 + lean * 2)
                pic.put(rock(ax - 8, FY - 86 + up, ax + 8, FY - 54 + up, 51, taper=-0.3, facets=2, rot=25), B)
            else:
                fist = (ax, FY - 38 + (6 if hold and raise_ else 0))
                pic.put(rock(ax - 8, FY - 84 + up, ax + 8, FY - 46, 50 + side, taper=-0.3, facets=2), B)  # forearm
            if hold and not slam:
                head = (ax + 9, FY - 6) if not raise_ else (ax + 16, FY - 30)
                _hammer(pic, (fist[0] + 2, fist[1] + 4), head, 70, False)
            f = pic.put(rock(int(fist[0]) - 11, int(fist[1]) - 13, int(fist[0]) + 11, int(fist[1]) + 13, 60 + side, p=2.8, facets=3), B)
            grooves(pic, f, B, (int(fist[0]) - 5, int(fist[0]), int(fist[0]) + 5), int(fist[1]), int(fist[1]) + 12, glow, hot)
            sx0 = FX - 58 if side < 0 else FX + 16
            sh = pic.put(rock(sx0, FY - 112 + up, sx0 + 42, FY - 78 + up, 70 + side, p=2.3, chip=0.15), B)  # shoulder
            cx = sx0 + 21
            crack(pic, sh, [(cx - 12 * side, FY - 104 + up), (cx - 2 * side, FY - 98 + up), (cx + 4 * side, FY - 100 + up),
                            (cx + 12 * side, FY - 92 + up)], hot, glow, B)
            crack(pic, sh, [(cx - 2 * side, FY - 98 + up), (cx - 4 * side, FY - 88 + up)], hot, glow, B)
        hy = FY - 114 + up + lean * 2                                         # the head, sunk between the shoulders
        pic.put(rock(FX - 12, hy + 14, FX + 12, hy + 24, 82, p=3.2, chip=0.05, facets=2), B)   # jaw
        skull = pic.put(rock(FX - 14, hy, FX + 14, hy + 19, 80, p=2.6, chip=0.08, facets=2), B)
        for x in range(FX - 12, FX + 13):
            if (x, hy + 7) in skull:
                pic.paint([(x, hy + 6)], B, 0 if x % 3 else 1)                # the brow ridge
                pic.paint([(x, hy + 7)], B, 4)
                pic.paint([(x, hy + 8)], B, 4)
        for ex in (FX - 8, FX + 4):
            glow.update({(ex, hy + 9): LAVA[0], (ex + 1, hy + 9): LAVA[0], (ex + 2, hy + 9): LAVA[1], (ex + 3, hy + 9): LAVA[2]})
            glow.update({(ex + 1, hy + 10): LAVA[2], (ex + 2, hy + 10): LAVA[3]})
        for x in range(FX - 6, FX + 7):                                       # teeth
            pic.paint([(x, hy + 19)], B, 0 if x % 2 else 4)
        pic.paint([(FX, hy + 12), (FX, hy + 13)], B, 0)
        pic.paint([(FX + 1, hy + 13)], B, 4)
        if raise_ and raise_ <= 0.5:
            fist = (FX + 40, FY - 72 + up)
            pic.put(cap((FX + 40, FY - 96 + up), fist, 9, 8, 52, tex='rock'), B)
            pic.put(rock(int(fist[0]) - 11, int(fist[1]) - 13, int(fist[0]) + 11, int(fist[1]) + 13, 61, p=2.8, facets=3), B)
            _hammer(pic, (fist[0], fist[1] - 2), (fist[0] + 4, fist[1] - 30), 70, False)
        if raise_ > 0.5:                                                       # both fists up on the haft
            fist = (FX + 30 - raise_ * 10, FY - 100 - raise_ * 26 + up)
            pic.put(cap((FX + 38, FY - 96 + up), (fist[0], fist[1] + 4), 9, 7, 52, tex='rock'), B)
            pic.put(cap((FX - 38, FY - 96 + up), (fist[0] - 12, fist[1] + 4), 9, 7, 53, tex='rock'), B)
            for dx in (0, -12):
                pic.put(rock(int(fist[0] + dx) - 9, int(fist[1]) - 10, int(fist[0] + dx) + 9, int(fist[1]) + 10, 61 + dx, p=2.8, facets=2), B)
        _anvil(pic, FX - 4, FY + 9, 90)
        if slam:
            _hammer(pic, (FX + 18, FY - 30 + lean * 2), (FX + 2, FY - 6), 70, hot)
    elif view == 'right':                                                     # side on, hunched forward
        if raise_ > 0.5:
            fist = (FX - 6 - raise_ * 6, FY - 104 - raise_ * 22 + up)
            _hammer(pic, fist, (fist[0] - 24, fist[1] - 14), 70, False)
        pic.put(rock(FX - 22, FY - 40, FX - 4, FY - 4, 11, taper=0.2), BF)    # far leg
        pic.put(rock(FX - 26, FY - 14, FX + 2, FY, 21, p=3, chip=0.06, facets=2), BF)
        if not raise_ and not slam:
            far = pic.put(rock(FX + 14, FY - 56, FX + 36, FY - 30, 61, p=2.8), BF)    # far fist, a step behind
            grooves(pic, far, BF, (FX + 30,), FY - 44, FY - 32)
        back = pic.put(rock(FX - 30, FY - 92 + up, FX + 16, FY - 34, 32, p=2.7, facets=5), B)   # back and belly
        crack(pic, back, [(FX - 22, FY - 84 + up), (FX - 14, FY - 74 + up), (FX - 18, FY - 64 + up), (FX - 10, FY - 52 + up)], hot, glow, B)
        pic.put(rock(FX - 10, FY - 40, FX + 10, FY - 14, 12, taper=0.2), B)    # near leg
        foot = pic.put(rock(FX - 12, FY - 15, FX + 18, FY, 22, p=3, chip=0.06, facets=2), B)
        grooves(pic, foot, B, (FX + 9, FX + 14), FY - 7, FY - 1)
        sh = pic.put(rock(FX - 26, FY - 112 + up, FX + 14, FY - 74 + up, 71, p=2.3, chip=0.15), B)   # near shoulder
        crack(pic, sh, [(FX - 18, FY - 104 + up), (FX - 8, FY - 96 + up), (FX - 2, FY - 100 + up), (FX + 6, FY - 90 + up)], hot, glow, B)
        hx, hy = FX + 8 + lean * 2, FY - 102 + up + lean * 3                 # the head, thrust forward, low
        pic.put(rock(hx + 4, hy + 13, hx + 24, hy + 23, 82, p=3.2, chip=0.05, facets=2), B)
        skull = pic.put(rock(hx, hy, hx + 24, hy + 19, 80, p=2.5, chip=0.08, facets=2), B)
        for x in range(hx + 6, hx + 24):
            if (x, hy + 7) in skull:
                pic.paint([(x, hy + 6)], B, 0 if x % 3 else 1)
                pic.paint([(x, hy + 7), (x, hy + 8)], B, 4)
        glow.update({(hx + 16, hy + 9): LAVA[0], (hx + 17, hy + 9): LAVA[0], (hx + 18, hy + 9): LAVA[1], (hx + 19, hy + 9): LAVA[2],
                     (hx + 17, hy + 10): LAVA[2], (hx + 18, hy + 10): LAVA[3]})
        for x in range(hx + 12, hx + 23):
            pic.paint([(x, hy + 19)], B, 0 if x % 2 else 4)
        pic.paint([(hx + 23, hy + 12), (hx + 24, hy + 12)], B, 1)
        if raise_ > 0.5:
            fist = (FX - 6 - raise_ * 6, FY - 104 - raise_ * 22 + up)
            pic.put(rock(int(fist[0]) - 8, FY - 96 + up, int(fist[0]) + 8, int(fist[1]) + 8, 51, taper=0.3, facets=2), B)
            pic.put(rock(int(fist[0]) - 10, int(fist[1]) - 11, int(fist[0]) + 10, int(fist[1]) + 11, 62, p=2.8, facets=3), B)
        elif slam:
            fist = (FX + 34, FY - 46 + lean * 2)
            pic.put(cap((FX - 4, FY - 88 + up), (fist[0] - 4, fist[1] - 4), 8, 7, 51, tex='rock'), B)
            _anvil(pic, FX + 54, FY - 2, 90, side=True)
            _hammer(pic, fist, (FX + 54, FY - 12), 70, hot)
            f = pic.put(rock(int(fist[0]) - 10, int(fist[1]) - 12, int(fist[0]) + 12, int(fist[1]) + 12, 62, p=2.8, facets=3), B)
            grooves(pic, f, B, (int(fist[0]) + 2, int(fist[0]) + 7), int(fist[1]), int(fist[1]) + 11, glow, hot)
        else:
            fist = (FX + 10, FY - 38 + (int(raise_ * -30)))
            pic.put(rock(FX - 8, FY - 84 + up, FX + 12, FY - 44 + int(raise_ * -30), 51, taper=-0.3, facets=2), B)
            _hammer(pic, (fist[0] + 4, fist[1] + 2), (FX + 44, FY - 6) if not raise_ else (FX + 30, FY - 92), 70, False)
            f = pic.put(rock(int(fist[0]) - 10, int(fist[1]) - 12, int(fist[0]) + 12, int(fist[1]) + 12, 62, p=2.8, facets=3), B)
            grooves(pic, f, B, (int(fist[0]) + 2, int(fist[0]) + 7), int(fist[1]), int(fist[1]) + 11, glow, hot)
        if not slam:
            _anvil(pic, FX + 58, FY - 2, 90, side=True)
    else:                                                                     # from behind
        _anvil(pic, FX + 2, FY - 30, 90)
        for lx, sd in ((FX - 30, 1), (FX + 8, 2)):
            pic.put(rock(lx, FY - 40, lx + 22, FY - 10, 10 + sd, taper=0.2), B)
            pic.put(rock(lx - 1, FY - 13, lx + 23, FY, 20 + sd, p=3, chip=0.06, facets=2), B)
        pic.put(rock(FX - 24, FY - 54, FX + 23, FY - 30, 30, p=3), B)
        back = {}
        for px0, sd in ((FX - 34, 3), (FX + 1, 4)):
            back.update(pic.put(rock(px0, FY - 104 + up, px0 + 33, FY - 48 + up, 140 + sd, taper=0.2, facets=4), B))
        for y in range(FY - 100 + up, FY - 52 + up):                          # the molten spine
            for x in (FX, FX + 1):
                if (x, y) in back and (y + i) % 6:
                    glow[(x, y)] = LAVA[1 + (y % 3 == 0) - hot]
        crack(pic, back, [(FX - 24, FY - 92 + up), (FX - 14, FY - 80 + up), (FX - 20, FY - 66 + up)], hot, glow, B)
        crack(pic, back, [(FX + 24, FY - 88 + up), (FX + 16, FY - 72 + up)], hot, glow, B)
        pic.put(rock(FX - 10, FY - 118 + up, FX + 10, FY - 98 + up, 80, p=2.6, facets=2), B)  # the back of its head
        for side in (-1, 1):
            ax = FX + side * 46
            sx0 = FX - 58 if side < 0 else FX + 16
            if raise_ > 0.5 or (side > 0 and raise_):
                pic.put(rock(sx0, FY - 114 + up, sx0 + 42, FY - 80 + up, 170 + side, p=2.3, chip=0.15), B)
                continue
            pic.put(rock(ax - 8, FY - 84 + up, ax + 8, FY - 46 + (8 if slam else 0), 150 + side, taper=-0.3, facets=2), B)
            if side > 0 and not slam:
                _hammer(pic, (ax + 2, FY - 34), (ax + 10, FY - 4), 70, False)
            if not slam:
                pic.put(rock(ax - 11, FY - 51, ax + 11, FY - 25, 160 + side, p=2.8, facets=3), B)
            sx0 = FX - 58 if side < 0 else FX + 16
            sh = pic.put(rock(sx0, FY - 114 + up, sx0 + 42, FY - 80 + up, 170 + side, p=2.3, chip=0.15), B)
            cx = sx0 + 21
            crack(pic, sh, [(cx - 12 * side, FY - 106 + up), (cx, FY - 98 + up), (cx + 10 * side, FY - 94 + up)], hot, glow, B)
        if raise_:
            fist = (FX + 22, FY - 124 + up) if raise_ > 0.5 else (FX + 40, FY - 72 + up)
            pic.put(cap((FX + 38, FY - 98 + up), fist, 9, 7, 152, tex='rock'), B)
            if raise_ > 0.5:
                pic.put(cap((FX - 38, FY - 98 + up), (fist[0] - 12, fist[1]), 9, 7, 153, tex='rock'), B)
            pic.put(rock(int(fist[0]) - 10, int(fist[1]) - 11, int(fist[0]) + 10, int(fist[1]) + 11, 62, p=2.8, facets=3), B)
            _hammer(pic, fist, (fist[0] - 10, fist[1] - 30) if raise_ > 0.5 else (fist[0] + 4, fist[1] - 30), 70, False)
    pic.emit({q: c for q, c in glow.items()}, halo=LAVA[1] if hot else LAVA[2])
    if anim == 'idle' and i == 5:                                            # an ember drifts up off a hot seam
        pic.emit({(FX + 30, FY - 122): LAVA[0], (FX + 31, FY - 125): LAVA[1]})
    sparks = None
    if slam > 0.5:                                                           # sparks off the anvil
        sparks = Pic(W, H)
        cx, cy = (FX - 4, FY + 4) if view == 'down' else (FX + 50, FY - 8) if view == 'right' else (FX, FY - 112)
        n = 9
        for k in range(n):
            a = k / n * math.pi + math.pi
            r = 12 + 10 * (1 - slam) + (k % 3) * 3
            sparks.emit({(int(cx + math.cos(a) * r), int(cy + math.sin(a) * r * 0.7)): LAVA[k % 2]}, halo=LAVA[1])
    front = Pic(W, H)
    for x, y, a, h in ((-66, 6, -14, 0), (-50, 22, 10, 1), (56, 18, 18, 0), (72, 2, -8, 1), (-18, 30, 22, 0)):
        sword(front, FX + x, FY + y, a, 300 + x, hot=bool(h))
    if sparks:
        front.px.update(sparks.px)
        front.halo_cols += sparks.halo_cols
    return {'body': pic, 'front': front}


DRAWN['cinder-golem'] = (cinder_golem, (220, 220, 110, 176), [('idle', 6, 140), ('slam', 8, 90)])


def chain(pic, pts, radii, pal, seed, tex=None, **kw):
    """A limb through several joints, drawn as one piece per bone."""
    out = {}
    for j in range(len(pts) - 1):
        out.update(pic.put(cap(pts[j], pts[j + 1], radii[j], radii[j + 1], seed + j, tex=tex, **kw), pal))
    return out


def ember_eyes(glow, x, y, w=4, gap=6, n=2, tilt=1):
    """Ember slits: a hot core, cooling outward, slanting down toward the nose."""
    xs = [x - gap // 2 - w, x + gap // 2] if n == 2 else [x]
    for k, ex in enumerate(xs):
        for j in range(w):
            dy = (j * tilt // 3) if (k == 0) else ((w - 1 - j) * tilt // 3)
            glow[(ex + j, y + dy)] = LAVA[0] if 0 < j < w - 1 else LAVA[1]
        glow[(ex + w // 2, y + 1 + (tilt > 0))] = LAVA[2]


# ---------------------------------------------------------------------------
# The Gloom Colossus (Ch 23): a silent giant of packed shadow, soft-edged and smoking. Idle (it breathes;
# smoke rises off its shoulders and coils at its feet) and attack (one arm goes up and comes down like a
# falling tower, a ring of smoke bursting off the ground).
# ---------------------------------------------------------------------------
SHADE = Pal('#8A78AE', '#64528A', '#493B6C', '#332850', '#211936', out='#0E0A16')
SHADE_FAR = Pal('#64528A', '#493B6C', '#362B52', '#251D3C', '#171128', out='#08060E')
SHADE_FACE = Pal('#3A2E52', '#2A2140', '#1E172F', '#140F21', '#0B0814', out='#05030A')


def _puff(pic, x, y, r, seed, pal=SHADE):
    pic.put(ell(x, y, r, r * 0.85, seed, tex='smoke', mott=0.4, wisp=4 if r >= 6 else 0), pal)


def colossus(view, anim, t, i):
    W, H, FX, FY = 260, 260, 130, 222
    pic = Pic(W, H)
    up, slam = 0.0, 0.0
    if anim == 'attack':
        up = [0.3, 0.65, 0.95, 1.0, 0, 0, 0, 0][i]
        slam = [0, 0, 0, 0, 1.0, 0.8, 0.5, 0.2][i]
    br = int(round(S(t) * 1.5)) if anim == 'idle' else -int(up * 2) + int(slam * 3)
    glow = {}
    P, PF = SHADE, SHADE_FAR
    smoke = []
    for k in range(3):                                                         # smoke rising off its shoulders
        q = (t + k / 3) % 1
        smoke.append((k, q))
    if view in ('down', 'up'):
        back = view == 'up'
        for k in range(6):                                                     # smoke coiling at its feet
            a = k / 6 * math.pi + t * 0.8
            _puff(pic, FX + math.cos(a) * 30, FY - 4 + math.sin(a * 2) * 2, 7 + (k % 2) * 2, 400 + k)
        for sx in (-1, 1):                                                     # legs: columns of shadow
            pic.put(cap((FX + sx * 18, FY - 6), (FX + sx * 17, FY - 52), 14, 16, 10 + sx, tex='smoke', mott=0.4), P)
        pic.put(ell(FX, FY - 58, 30, 15, 20, p=2.2, tex='smoke'), P)           # hips
        chest = pic.put(ell(FX, FY - 94 + br + slam * 4, 42, 32, 21, p=2.3, tex='smoke', taper=0.25), P)
        if not back:                                                           # the heart: an ember deep in its chest,
            hx, hy = FX - 6, FY - 96 + br + slam * 4                           # showing through a rift in the smoke
            rift = ell(hx, hy, 7, 10, 23, p=1.6)
            pic.put(rift, SHADE_FACE, drop=False)
            pulse = 0 if anim == 'idle' and i in (3, 4) else 1
            glow.update({(hx + dx, hy + dy): LAVA[min(3, abs(dx) + abs(dy) // 2 + pulse)]
                         for dx in range(-2, 3) for dy in range(-3, 4) if abs(dx) + abs(dy) <= 3})
        for k in range(5):                                                     # a mantle of smoke over its shoulders
            a = (k - 2) / 2
            pic.put(ell(FX + a * 26, FY - 118 + br + abs(a) * 4, 15, 9, 24 + k, tex='smoke', wisp=7), P)
        for sx in (-1, 1):
            lift = up if sx > 0 else 0
            sl = slam if sx > 0 else 0
            sh = (FX + sx * 42, FY - 112 + br)
            if back:
                pass
            if lift > 0.5:
                el = (FX + sx * 52, FY - 150)
                hand = (FX + sx * 34, FY - 186 - lift * 6)
            elif lift:
                el = (FX + sx * 60, FY - 112)
                hand = (FX + sx * 58, FY - 140)
            elif sl:
                el = (FX + sx * 44, FY - 76 + br)
                hand = (FX + sx * 24, FY - 30 + (1 - sl) * 10)
            else:
                el = (FX + sx * 56, FY - 82 + br)
                hand = (FX + sx * 54, FY - 46 + br)
            behind = back and lift > 0.5
            chain(pic, [sh, el, hand], [14, 12, 11], P, 30 + sx, tex='smoke', mott=0.4)
            pic.put(ell(hand[0], hand[1] + 4, 13, 14, 40 + sx, p=2.4, tex='smoke'), P)
            fx = hand[0]
            for k in (-1, 0, 1):                                               # fingers
                pic.put(cap((fx + k * 7, hand[1] + 10), (fx + k * 8, hand[1] + 18), 3.5, 2.5, 45 + k), P)
            pic.put(ell(sh[0], sh[1], 19, 17, 50 + sx, p=2.2, tex='smoke'), P)  # shoulder
        hy = FY - 134 + br + slam * 6
        pic.put(ell(FX, hy, 14, 15, 60, p=2.2, tex='smoke'), P)               # the head, small on the great body
        if not back:
            pic.put(ell(FX, hy + 3, 9, 8, 61, p=2.6), SHADE_FACE, drop=False)  # the face: a hollow of deeper shadow
            ember_eyes(glow, FX, hy + 1, w=4, gap=4)
        else:
            pass
        for k, q in smoke:
            for sx in (-1, 1):
                _puff(pic, FX + sx * (40 + (k - 1) * 6), FY - 128 - q * 26 + br, max(1.5, 5 * (1 - q)), 70 + k + sx)
    else:                                                                      # side on
        for k in range(5):
            a = k / 5 * math.pi + t * 0.8
            _puff(pic, FX + math.cos(a) * 24, FY - 4 + math.sin(a * 2) * 2, 7 + (k % 2) * 2, 400 + k, PF if k % 2 else P)
        pic.put(cap((FX - 6, FY - 6), (FX - 6, FY - 52), 13, 15, 11, tex='smoke', mott=0.4), PF)   # far leg
        far_hand = (FX + 12, FY - 48 + br) if not up and not slam else (FX - 8, FY - 60)
        chain(pic, [(FX + 2, FY - 112 + br), (FX + 12, FY - 82 + br), far_hand], [13, 11, 10], PF, 31, tex='smoke')
        pic.put(ell(far_hand[0], far_hand[1] + 4, 12, 13, 41, p=2.4, tex='smoke'), PF)
        pic.put(ell(FX - 2, FY - 58, 22, 15, 20, p=2.2, tex='smoke'), P)
        pic.put(ell(FX - 2 + slam * 6, FY - 94 + br + slam * 4, 30, 33, 21, p=2.3, tex='smoke', rot=slam * 12), P)
        pic.put(cap((FX + 6, FY - 6), (FX + 4, FY - 52), 14, 16, 10, tex='smoke', mott=0.4), P)    # near leg
        hx, hy = FX + 16 + slam * 10, FY - 128 + br + slam * 10
        pic.put(ell(hx, hy, 14, 14, 60, p=2.2, tex='smoke'), P)
        pic.put(ell(hx + 8, hy + 3, 5, 8, 61, p=2.6), SHADE_FACE, drop=False)
        ember_eyes(glow, hx + 10, hy + 1, w=4, n=1)
        if up > 0.5:
            el, hand = (FX - 4, FY - 152), (FX - 22, FY - 184)
        elif up:
            el, hand = (FX - 18, FY - 108), (FX - 24, FY - 136)
        elif slam:
            el, hand = (FX + 26, FY - 84 + br), (FX + 52, FY - 34 + (1 - slam) * 10)
        else:
            el, hand = (FX + 4, FY - 80 + br), (FX + 12, FY - 46 + br)
        sh = (FX - 4, FY - 112 + br)
        chain(pic, [sh, el, hand], [14, 12, 11], P, 30, tex='smoke', mott=0.4)
        pic.put(ell(hand[0], hand[1] + 4, 13, 14, 40, p=2.4, tex='smoke'), P)
        for k in (-1, 0, 1):
            pic.put(cap((hand[0] + 4 + k * 6, hand[1] + 10), (hand[0] + 6 + k * 7, hand[1] + 18), 3.5, 2.5, 45 + k), P)
        pic.put(ell(sh[0], sh[1], 19, 17, 50, p=2.2, tex='smoke'), P)
        for k, q in smoke:
            _puff(pic, FX - 4 + (k - 1) * 6, FY - 128 - q * 26 + br, max(1.5, 5 * (1 - q)), 70 + k)
    pic.emit(glow, halo=LAVA[2])
    front = None
    if slam > 0.4:                                                             # a ring of smoke bursting off the ground
        front = Pic(W, H)
        cx = FX + (24 if view == 'down' else 52 if view == 'right' else 0)
        cy = FY - (18 if view == 'down' else 22 if view == 'right' else 40)
        r = 18 + (1 - slam) * 30
        for k in range(10):
            a = k / 10 * TAU
            _puff(front, cx + math.cos(a) * r, cy + math.sin(a) * r * 0.35, 4 + slam * 3, 500 + k)
    return {'body': pic, 'front': front}


DRAWN['colossus'] = (colossus, (260, 260, 130, 222), [('idle', 8, 150), ('attack', 8, 90)])


# ---------------------------------------------------------------------------
# Thornwall Sentinel (Ch 19): a wall of laid stones the brambles took over and stood up, thorn vines woven
# through its courses, black rot eating the stones, a bramble head crowned with thorns, bramble arms with
# claws. Idle (it creaks; the crown sways), attack (both arms rake forward) and slam (arms up, then down
# on the ground in a burst of grit).
# ---------------------------------------------------------------------------
WALL = Pal('#9A97A0', '#76737E', '#57545F', '#3D3A45', '#28252F', out='#120F16')
WALL_FAR = Pal('#76737E', '#5A5762', '#423F4A', '#2D2A34', '#1D1A22', out='#0C0A0F')
BRAMBLE = Pal('#6E8A4A', '#4E6A36', '#365026', '#24381A', '#152410', out='#08100A')
BRAMBLE_FAR = Pal('#4E6A36', '#3A5229', '#283C1D', '#1A2A13', '#10190B', out='#050A04')
ROT = Pal('#4A3A5E', '#33284A', '#221A34', '#140F21', '#0A0712', out='#040208')


def _thorns(pic, path, pal, seed, every=6, L=4, behind=None):
    """Thorns along a vine: little hooked spikes on alternate sides."""
    for j in range(2, len(path) - 1, max(1, every // 2)):
        (x0, y0), (x1, y1) = path[j - 1], path[j + 1]
        dx, dy = x1 - x0, y1 - y0
        dl = math.hypot(dx, dy) or 1
        sd = 1 if (j // max(1, every // 2)) % 2 else -1
        nx, ny = -dy / dl * sd, dx / dl * sd
        x, y = path[j]
        pic.put(cap((x, y), (x + nx * L + dx / dl * 1.5, y + ny * L + dy / dl * 1.5), 1.3, 0.4, seed + j), pal, drop=False, behind=behind)


def _path(pts, n=10):
    path = []
    for a, b, c in zip(pts[::2], pts[1::2], pts[2::2]):
        path += bez(a, b, c, n)[:-1]
    path.append(pts[-1])
    return path


def _vine(pic, pts, r, pal, seed, thorny=True, r1=None, behind=None, weave=None, every=6):
    """A bramble vine through the control points (quadratic curves, a b c, c d e, ...): one barked piece, with
    thorns. weave: (cells, period) dips it behind those cells every other stretch of `period` px."""
    path = _path(pts)
    cells = tube(path, r, r if r1 is None else r1, seed, tex='bark', flow=(1, 0))
    if weave:
        under, period = weave
        hide = set()
        for q in cells:
            # how far along the vine this pixel is: nearest path point
            j = min(range(len(path)), key=lambda k: (path[k][0] - q[0]) ** 2 + (path[k][1] - q[1]) ** 2)
            if (j * 3 // period) % 2 and q in under:
                hide.add(q)
        behind = (behind or set()) | hide
    pic.put(cells, pal, behind=behind)
    if thorny:
        _thorns(pic, path, pal, seed + 50, every=every, behind=behind)
    return path


def _rot(pic, cx, cy, rx, ry, seed):
    """Black rot eating into the stone: the stone's own shading, in rot colours, ragged at the edge."""
    for q, v in list(pic.px.items()):
        if v[0] is None or v[1] in ('o', 'i'):
            continue
        d = ((q[0] - cx) / rx) ** 2 + ((q[1] - cy) / ry) ** 2
        if d < 1 - 0.35 * _h(q[0] // 2, q[1] // 2, seed):
            pic.px[q] = (ROT, min(4, v[1] + 1))
        elif d < 1.25 and _h(q[0], q[1], seed + 1) > 0.6:
            pic.px[q] = (v[0], min(4, v[1] + 1))


def thornwall(view, anim, t, i):
    W, H, FX, FY = 220, 220, 110, 184
    pic = Pic(W, H)
    reach, slam = 0.0, 0.0
    if anim == 'attack':
        reach = [0.3, 0.7, 1.0, 1.0, 0.7, 0.4, 0.15, 0][i]
    if anim == 'slam':
        reach = [0.3, 0.6, 0.6, 0.3, 0, 0, 0, 0][i] * 0
        slam = [0, 0, 0, 0, 1.0, 0.8, 0.5, 0.2][i]
    lift = [0.4, 0.8, 1.0, 1.0, 0, 0, 0, 0][i] if anim == 'slam' else 0.0
    sway = S(t) * 1.2 if anim == 'idle' else 0
    squash = int(round(slam * 3))
    glow = {}
    B, BF, Wl = BRAMBLE, BRAMBLE_FAR, WALL
    if view in ('down', 'up'):
        back = view == 'up'
        for sx in (-1, 0, 1):                                                   # roots into the ground
            _vine(pic, [(FX + sx * 18, FY - 10), (FX + sx * 30, FY - 4), (FX + sx * 40 + 4 * sx, FY + 2)], 3.2, B, 600 + sx, thorny=False)
        stones = {}
        for row in range(5):                                                    # the wall: courses of laid stone
            n = 3 if row < 4 else 2
            y = FY - 10 - row * 15 + int(row * squash * 0.5)
            for col in range(n):
                x = FX + int((col - (n - 1) / 2) * 25 + (row % 2 - 0.5) * 6)
                sd = row * 7 + col * 13 + (100 if back else 0)
                w = 12 + int(_h(sd, 1) * 2)
                stones.update(pic.put(rock(x - w, y - 8, x + w, y + 7, sd, p=3.4, chip=0.1, facets=2 + (sd % 2)), Wl))
        if not back:
            for x, y, rx, ry, sd in ((FX - 14, FY - 40, 9, 6, 1), (FX + 16, FY - 62, 8, 5, 2), (FX - 4, FY - 76, 6, 4, 3), (FX + 20, FY - 18, 7, 5, 4)):
                _rot(pic, x, y + squash, rx, ry, sd)
        else:
            _rot(pic, FX + 6, FY - 50, 10, 6, 5)
        for v, ph in ((0, 0.0), (1, 2.6)):                                      # two thorn vines woven through its courses
            pts = []
            for k in range(9):
                y = FY - 8 - k * 9
                pts.append((FX + math.sin(k * 0.75 + ph) * (24 + v * 6), y + squash * k * 0.2))
            _vine(pic, pts, 2.8 - v * 0.4, B, 700 + v * 40, weave=(stones, 4))
        hy = FY - 96 + squash * 3
        for sx in (-1, 1):
            lx = lift
            sh = (FX + sx * 38, FY - 66 + squash)
            if lx > 0.5:
                el, hand = (FX + sx * 50, FY - 104), (FX + sx * 34, FY - 132)
            elif lx:
                el, hand = (FX + sx * 54, FY - 82), (FX + sx * 50, FY - 104)
            elif slam:
                el, hand = (FX + sx * 44, FY - 40), (FX + sx * 26, FY - 6 + (1 - slam) * 6)
            else:
                el = (FX + sx * (54 - reach * 10), FY - 44 + reach * 8 + sway * sx)
                hand = (FX + sx * (52 - reach * 26), FY - 22 + reach * 18)
            if back and not lx:
                pass
            arm = []
            hid = back and (reach or slam)
            _vine(pic, [sh, ((sh[0] + el[0]) / 2 + sx * 4, (sh[1] + el[1]) / 2), el, ((el[0] + hand[0]) / 2, (el[1] + hand[1]) / 2 + 2), hand], 4.2, B, 800 + sx, r1=3.6, every=14,
                  behind=set(stones) if hid else None)
            if not hid:
                pic.put(ell(hand[0], hand[1], 6, 5, 840 + sx, tex='bark'), B)
                dn = -1 if lx > 0.5 else 1
                for k in range(4):                                              # claws
                    cx = hand[0] + (k - 1.5) * 3.2
                    pic.put(cap((cx, hand[1] + 3 * dn), (cx + (k - 1.5) * 1.5, hand[1] + 11 * dn), 1.6, 0.4, 850 + k), B)
            pic.put(rock(sh[0] - 14, sh[1] - 10, sh[0] + 14, sh[1] + 9, 860 + sx, p=3.2, chip=0.1, facets=2), Wl)   # shoulder stones
        head = pic.put(ell(FX + sway * 0.5, hy, 17, 14, 900, tex='bark', flow=(0, 1)), B)
        for k in range(9):                                                      # a crown of thorns
            a = math.pi + (k + 0.5) / 9 * math.pi
            bx, by = FX + sway * 0.5 + math.cos(a) * 14, hy + math.sin(a) * 11
            L = 9 if k % 2 == 0 else 6
            pic.put(cap((bx, by), (bx + math.cos(a) * L + sway, by + math.sin(a) * L), 2.2, 0.4, 910 + k), B)
        if not back:
            ember_eyes(glow, int(FX + sway * 0.5), hy + 1, w=5, gap=6)
            for x in range(int(FX - 5 + sway * 0.5), int(FX + 6 + sway * 0.5)):   # a split of a mouth
                if (x, hy + 7) in head:
                    pic.paint([(x, hy + 7)], B, 4)
    else:                                                                       # side on: the wall is narrow
        _vine(pic, [(FX - 6, FY - 8), (FX - 18, FY - 2), (FX - 30, FY + 2)], 3.0, BF, 600, thorny=False)
        _vine(pic, [(FX + 6, FY - 8), (FX + 18, FY - 2), (FX + 32, FY + 2)], 3.2, B, 601, thorny=False)
        far_sh = (FX - 4, FY - 70 + squash)
        if lift > 0.5:
            fe, fh = (FX - 18, FY - 104), (FX - 10, FY - 130)
        elif slam:
            fe, fh = (FX + 18, FY - 44), (FX + 34, FY - 8)
        else:
            fe, fh = (FX + 8 + reach * 14, FY - 46), (FX + 18 + reach * 30, FY - 26 + reach * 6)
        _vine(pic, [far_sh, ((far_sh[0] + fe[0]) / 2, (far_sh[1] + fe[1]) / 2), fe, ((fe[0] + fh[0]) / 2, (fe[1] + fh[1]) / 2 + 2), fh], 3.8, BF, 801, r1=3.2, every=14)
        pic.put(ell(fh[0], fh[1], 5, 5, 841, tex='bark'), BF)
        for row in range(5):
            y = FY - 10 - row * 15 + int(row * squash * 0.5)
            for col, pal in ((0, WALL_FAR), (1, Wl)):
                x = FX - 8 + col * 14 + (row % 2) * 3
                sd = row * 7 + col * 13 + 200
                pic.put(rock(x - 9, y - 8, x + 9, y + 7, sd, p=3.4, chip=0.1, facets=2), pal)
        _rot(pic, FX + 6, FY - 46 + squash, 6, 6, 7)
        _vine(pic, [(FX + 12, FY - 6), (FX + 22, FY - 30), (FX + 6, FY - 48), (FX - 6, FY - 66), (FX + 12, FY - 82)], 2.6, B, 720)
        hx, hy = FX + 6 + slam * 6, FY - 96 + squash * 3
        head = pic.put(ell(hx + sway * 0.5, hy, 14, 14, 900, tex='bark', flow=(0, 1)), B)
        for k in range(7):
            a = math.pi + (k + 0.5) / 7 * math.pi
            bx, by = hx + sway * 0.5 + math.cos(a) * 11, hy + math.sin(a) * 11
            L = 9 if k % 2 == 0 else 6
            pic.put(cap((bx, by), (bx + math.cos(a) * L - 2, by + math.sin(a) * L), 2.2, 0.4, 910 + k), B)
        ember_eyes(glow, int(hx + 8 + sway * 0.5), hy + 1, w=5, n=1)
        sh = (FX + 8, FY - 66 + squash)
        if lift > 0.5:
            el, hand = (FX - 4, FY - 104), (FX + 8, FY - 134)
        elif lift:
            el, hand = (FX + 18, FY - 84), (FX + 22, FY - 108)
        elif slam:
            el, hand = (FX + 30, FY - 40), (FX + 50, FY - 4 + (1 - slam) * 6)
        else:
            el, hand = (FX + 16 + reach * 14, FY - 44 + sway), (FX + 24 + reach * 36, FY - 24 + reach * 6)
        _vine(pic, [sh, ((sh[0] + el[0]) / 2 + 4, (sh[1] + el[1]) / 2), el, ((el[0] + hand[0]) / 2, (el[1] + hand[1]) / 2 + 2), hand], 4.2, B, 800, r1=3.6, every=14)
        pic.put(ell(hand[0], hand[1], 6, 5, 840, tex='bark'), B)
        dn = -1 if lift > 0.5 else 1
        for k in range(4):
            cx = hand[0] + 2 + (k - 1.5) * 2.5
            pic.put(cap((cx, hand[1] + 3 * dn), (cx + 3, hand[1] + 11 * dn), 1.6, 0.4, 850 + k), B)
        pic.put(rock(sh[0] - 12, sh[1] - 10, sh[0] + 12, sh[1] + 9, 860, p=3.2, chip=0.1, facets=2), Wl)
    pic.emit(glow, halo=LAVA[2])
    front = None
    if slam > 0.4:                                                              # grit bursting off the ground
        front = Pic(W, H)
        pts = [(FX - 26, FY - 2), (FX + 26, FY - 2)] if view != 'right' else [(FX + 50, FY)]
        for (cx, cy) in pts:
            for k in range(7):
                a = math.pi + (k + 0.5) / 7 * math.pi
                r = 6 + (1 - slam) * 16 + (k % 2) * 4
                q = (cx + math.cos(a) * r * 1.4, cy + math.sin(a) * r * 0.7)
                front.put(ell(q[0], q[1], 2.2, 1.8, 950 + k, tex='rock'), WALL, drop=False)
    return {'body': pic, 'front': front}


DRAWN['thornwall'] = (thornwall, (220, 220, 110, 184), [('idle', 8, 140), ('attack', 8, 80), ('slam', 8, 85)])


# ---------------------------------------------------------------------------
# The Avalanche Troll (Ch 10): Old Grumbles under the Shadow: a hunched mountain of shaggy shadow-fur, snow
# drifted on its back and rocks frozen into it, ice tusks, its red and cream nightcap still on. Idle (it
# breathes, the cap's bobble swings), walk (a knuckle-walking lurch) and throw (a snowball heaved up over its
# head, then hurled; the game flies it from there).
# ---------------------------------------------------------------------------
TROLL = Pal('#76669A', '#574878', '#40345A', '#2B2340', '#1B152A', out='#0A0712')
TROLL_FAR = Pal('#574878', '#433762', '#30284A', '#211B33', '#140F21', out='#06040A')
SNOWP = Pal('#F6FAFF', '#D8E2F2', '#AEBCD8', '#7C8AB0', '#525C82', out='#2A2E48')
TROLL_HEAD = Pal('#8676AA', '#665788', '#4C3F69', '#33294A', '#201931', out='#0A0712')
CAP_R = Pal('#F07A5A', '#D04A3A', '#A02A2A', '#6A1A1E', '#3A0C10', out='#1E0608')
CAP_C = Pal('#FFF8E4', '#ECE2C4', '#C8BC98', '#8A7C60', '#5A5040', out='#2A2418')


def _snow(pic, x, y, rx, ry, seed, behind=None):
    c = ell(x, y, rx, ry, seed, p=2.2, chip=0.12, mott=0.15)
    for q in list(c):
        if c[q] <= 1 and _h(q[0], q[1], seed) > 0.93:
            c[q] = 0
    return pic.put(c, SNOWP, behind=behind)


def _nightcap(pic, x, y, flop, seed, swing=0.0, n=6, r=11):
    """The nightcap: rings of red and cream, narrowing as it flops over to one side, and a bobble."""
    pts = []
    for k in range(n):
        u = k / (n - 1)
        cx = x + flop * (u * 16 + u * u * 6) + swing * u * u * 3
        cy = y - 6 - math.sin(u * 2.3) * 9 + u * u * 8
        pts.append((cx, cy, r * (1 - 0.68 * u)))
    for k, (cx, cy, rr) in enumerate(pts):
        pic.put(ell(cx, cy, rr, rr * 0.72, seed + k, p=2.2, tex='cloth', flow=(0, 1)), CAP_R if k % 2 == 0 else CAP_C)
    bx, by, _ = pts[-1]
    pic.put(ell(bx + flop * 4, by + 4, 4, 4, seed + 9, tex='fur', tufts=0.6), CAP_C)


def avalanche_troll(view, anim, t, i):
    W, H, FX, FY = 230, 210, 115, 184
    pic = Pic(W, H)
    walk = anim == 'walk'
    lift, throw = 0.0, 0.0
    if anim == 'throw':
        lift = [0.25, 0.55, 0.85, 1.0, 0.0, 0.0, 0.0, 0.0][i]
        throw = [0, 0, 0, 0, 1.0, 0.75, 0.45, 0.2][i]
    ph = t * TAU
    sway = int(round(math.sin(ph) * 3)) if walk else 0
    bob = int(round(abs(math.sin(ph)) * -3)) if walk else (-1 if anim == 'idle' and i in (2, 3) else 0)
    swing = math.sin(ph)
    glow = {}
    T, TF = TROLL, TROLL_FAR
    lean = int(throw * 6) - int(lift * 3)
    if view in ('down', 'up'):
        back = view == 'up'
        for sx in (-1, 1):                                                     # stumpy legs
            st = math.sin(ph + (0 if sx < 0 else math.pi)) if walk else 0
            pic.put(ell(FX + sx * 17 + sway // 2, FY - 11 - max(0, st) * 4, 13, 12, 10 + sx, tex='fur', flow=(0, 1), tufts=0.5), T)
        body = pic.put(ell(FX + sway, FY - 54 + bob + lean, 46, 38, 20, p=2.1, taper=0.18, tex='fur', flow=(0, 1)), T)
        if back:                                                                # its back: drifts of snow, frozen rocks
            _snow(pic, FX + sway, FY - 74 + bob, 38, 20, 30)
            for x, y, r in ((-14, -52, 7), (18, -46, 6), (2, -36, 5)):
                pic.put(rock(FX + x - r + sway, FY + y - r + bob, FX + x + r + sway, FY + y + r - 2 + bob, 40 + x, p=2.4), WALL)
            for x, y, rx, ry in ((-22, -86, 14, 9), (20, -88, 15, 9), (0, -92, 12, 7)):
                _snow(pic, FX + x + sway, FY + y + bob, rx, ry, 50 + x)
        else:
            for x, y, rx, ry in ((-24, -88, 16, 9), (22, -90, 16, 9), (0, -94, 14, 8)):   # snow on its shoulders behind its head
                _snow(pic, FX + x + sway, FY + y + bob, rx, ry, 50 + x)
        for sx in (-1, 1):
            sw = math.sin(ph + (math.pi if sx < 0 else 0)) if walk else 0
            sh = (FX + sx * 40 + sway, FY - 78 + bob)
            if lift:
                el = (FX + sx * (52 - lift * 18), FY - 74 - lift * 30)
                fist = (FX + sx * (40 - lift * 26), FY - 60 - lift * 66)
            elif throw:
                el = (FX + sx * 44, FY - 66 + throw * 10)
                fist = (FX + sx * (26 - throw * 4), FY - 34 + throw * 14)
            else:
                el = (FX + sx * 54 + sway, FY - 50 + bob - sw * 3)
                fist = (FX + sx * 50 + sway, FY - 14 - max(0, sw) * 8)
            hid = back and (lift or throw)
            arm = tube([sh, el, fist], 13, 11, 60 + sx, tex='fur', flow=(0, 1), tufts=0.7)
            pic.put(arm, T, behind=set(body) if hid else None)
            fcells = ell(fist[0], fist[1], 13, 12, 70 + sx, p=2.4, tex='fur', flow=(0, 1), tufts=0.4)
            f = pic.put(fcells, T, behind=set(body) if hid else None)
            if not hid and not lift:
                grooves(pic, f, T, (int(fist[0]) - 4, int(fist[0]) + 1, int(fist[0]) + 6), int(fist[1]) + 3, int(fist[1]) + 11)
            _snow(pic, sh[0] + sx * 2, sh[1] - 8, 13, 8, 80 + sx)
        if not back:                                                            # the head, thrust forward and low
            hx, hy = FX + sway, FY - 64 + bob + lean * 2
            pic.put(ell(hx, hy + 13, 15, 9, 91, tex='fur', flow=(0, 1), tufts=0.5), TROLL_HEAD)      # the jaw
            head = pic.put(ell(hx, hy, 20, 17, 90, tex='fur', flow=(0, 1), tufts=0.8), TROLL_HEAD)
            for x in range(hx - 15, hx + 16):                                   # the brow
                if (x, hy - 2) in head:
                    pic.paint([(x, hy - 3)], TROLL_HEAD, 1 if x % 3 else 2)
                    pic.paint([(x, hy - 2), (x, hy - 1)], TROLL_HEAD, 4)
            ember_eyes(glow, hx, hy + 1, w=5, gap=8)
            pic.paint([(hx, hy + 6), (hx - 1, hy + 7), (hx + 1, hy + 7)], T, 4)  # nostrils
            for sx in (-1, 1):                                                  # ice tusks, jutting up
                pic.put(cap((hx + sx * 8, hy + 16), (hx + sx * 10, hy + 6), 2.6, 0.8, 95 + sx), SNOWP)
            _nightcap(pic, hx - 2, hy - 12, 1, 100, swing)
        else:
            _nightcap(pic, FX + sway - 2, FY - 100 + bob, 1, 100, swing, r=9)
        ball = None
        if lift > 0.15:
            ball = (FX, FY - 128 - lift * 6)
        elif 0 < throw < 0.6:
            ball = (FX, FY - 30)
        if ball and not (back and throw):
            r = 14 * min(1.0, lift + throw)
            _snow(pic, ball[0], ball[1], r, r * 0.95, 110)
    else:                                                                       # side on
        st = math.sin(ph) if walk else 0
        pic.put(ell(FX - 6 + 4 * st, FY - 11, 12, 12, 11, tex='fur', flow=(0, 1), tufts=0.5), TF)    # far leg
        far_fist = (FX + 26 - 6 * st, FY - 14) if not (lift or throw) else (FX + 12, FY - 60 - lift * 50)
        pic.put(tube([(FX + 6, FY - 82 + bob), (FX + 22, FY - 54), far_fist], 12, 10, 61, tex='fur', flow=(0, 1), tufts=0.6), TF)
        pic.put(ell(far_fist[0], far_fist[1], 12, 11, 71, p=2.4, tex='fur', tufts=0.4), TF)
        body = pic.put(ell(FX - 8, FY - 56 + bob + lean, 38, 36, 20, p=2.1, tex='fur', flow=(0.5, 1), rot=-12 + lean * 2), T)
        _snow(pic, FX - 16, FY - 84 + bob, 26, 13, 30)                          # the drift on its hump
        _snow(pic, FX - 34, FY - 66 + bob, 10, 8, 31)
        pic.put(rock(FX - 40, FY - 54 + bob, FX - 28, FY - 42 + bob, 40, p=2.4), WALL)
        pic.put(ell(FX + 6 - 4 * st, FY - 11 - max(0, -st) * 4, 13, 12, 10, tex='fur', flow=(0, 1), tufts=0.5), T)  # near leg
        hx, hy = FX + 30 + lean, FY - 58 + bob + lean
        pic.put(ell(hx + 6, hy + 12, 13, 8, 91, tex='fur', tufts=0.5), TROLL_HEAD)
        head = pic.put(ell(hx, hy, 18, 16, 90, tex='fur', flow=(0, 1), tufts=0.8), TROLL_HEAD)
        for x in range(hx - 2, hx + 18):
            if (x, hy - 2) in head:
                pic.paint([(x, hy - 3)], TROLL_HEAD, 1 if x % 3 else 2)
                pic.paint([(x, hy - 2), (x, hy - 1)], TROLL_HEAD, 4)
        ember_eyes(glow, hx + 10, hy + 1, w=5, n=1)
        pic.put(cap((hx + 14, hy + 15), (hx + 18, hy + 5), 2.6, 0.8, 95), SNOWP)
        _nightcap(pic, hx - 4, hy - 12, -1, 100, swing)
        if lift:
            el, fist = (FX + 16, FY - 96), (FX + 6, FY - 126 - lift * 8)
        elif throw:
            el, fist = (FX + 36, FY - 70), (FX + 60, FY - 46 + throw * 10)
        else:
            el, fist = (FX + 22, FY - 52 + bob), (FX + 30 + 6 * st, FY - 14)
        sh = (FX + 4, FY - 80 + bob)
        pic.put(tube([sh, el, fist], 13, 11, 60, tex='fur', flow=(0, 1), tufts=0.7), T)
        f = pic.put(ell(fist[0], fist[1], 13, 12, 70, p=2.4, tex='fur', tufts=0.4), T)
        if not lift:
            grooves(pic, f, T, (int(fist[0]) + 2, int(fist[0]) + 7), int(fist[1]) + 3, int(fist[1]) + 11)
        _snow(pic, sh[0], sh[1] - 8, 12, 8, 80)
        if lift > 0.15:
            r = 14 * lift
            _snow(pic, FX + 4, FY - 140 - lift * 6, r, r * 0.95, 110)
        elif 0 < throw < 0.6:
            _snow(pic, FX + 70, FY - 50, 14, 13, 110)
    pic.emit(glow, halo=LAVA[2])
    return {'body': pic}


DRAWN['avalanche-troll'] = (avalanche_troll, (230, 210, 115, 184), [('idle', 6, 160), ('walk', 8, 130), ('throw', 8, 90)])


# ---------------------------------------------------------------------------
# Four-legged beasts: legs, ears, jaws
# ---------------------------------------------------------------------------
def leg(pic, hip, paw, r0, r1, pal, seed, bend=1.0, tex='fur', paw_r=None, behind=None, back=False):
    """A leg from the hip to the paw, the joint bent forward (front legs, bend > 0) or back (hind legs)."""
    mx, my = (hip[0] + paw[0]) / 2, (hip[1] + paw[1]) / 2
    L = math.hypot(paw[0] - hip[0], paw[1] - hip[1]) or 1
    knee = (mx + bend * L * 0.18, my - abs(bend) * L * 0.02)
    cells = pic.put(tube([hip, knee, paw], r0, r1, seed, tex=tex, flow=(0, 1), tufts=0.35), pal, behind=behind)
    pr = paw_r or r1 * 1.25
    p = pic.put(ell(paw[0] + (2 if not back else 0), paw[1] - pr * 0.5, pr * 1.25, pr * 0.8, seed + 7, p=2.4), pal, behind=behind)
    toes = [(int(paw[0]) + k, int(paw[1]) - 1) for k in (-2, 1, 4)] if not back else []
    pic.paint([q for q in toes if q in p], pal, 4)
    return cells


def ridge(pic, pts, pal, seed, L=9, d=(-0.6, -1.0), r=3.4):
    """A ridge of fur spikes (hackles, a mane) along pts, each swept along d."""
    dl = math.hypot(*d) or 1
    for j, (x, y) in enumerate(pts):
        k = 0.55 + 0.6 * _h(j, 3, seed)
        w = (_h(j, 4, seed) - 0.5) * 0.5
        ex, ey = d[0] / dl + w * d[1] / dl, d[1] / dl - w * d[0] / dl
        pic.put(cap((x, y), (x + ex * L * k, y + ey * L * k), r, 0.5, seed + j, tex='fur', tufts=0.2), pal, drop=False)


def gallop(t, off, stride, lift):
    """Where a paw is in a gallop: forward/back and how high, for a leg with phase offset off."""
    a = TAU * t + off
    return math.sin(a) * stride, max(0.0, math.cos(a)) * lift


# ---------------------------------------------------------------------------
# The Gloomhound Alpha (Ch 1): a wolf the size of a cart, made of the Shadow's smoke-fur, a frayed red collar
# with a bell still on it (it was someone's dog). Idle, run (a gallop), howl and attack (a crouch and a
# lunging bite).
# ---------------------------------------------------------------------------
HOUND = Pal('#6E5E98', '#504276', '#3A2F5A', '#271F40', '#18122A', out='#08060E')
HOUND_FAR = Pal('#504276', '#3C3160', '#2A2246', '#1C1630', '#110D1E', out='#050408')
HOUND_DEEP = Pal('#5A4C84', '#403466', '#2D244C', '#1E1834', '#120E22', out='#06040A')
HOUND_MUZ = Pal('#8676AE', '#66578C', '#4A3E6C', '#30284A', '#1E1830', out='#08060E')
COLLAR = Pal('#E85A50', '#C83A3A', '#9A2228', '#6A141A', '#3A0A0E', out='#1E0406')
BELL = Pal('#FFF0A0', '#F0CC50', '#C89A2A', '#8A6018', '#4A3010', out='#2A1A08')
FANG = Pal('#F4F0FA', '#D4CEE0', '#A8A0B8', '#7A7290', '#4E4864', out='#1E1A2A')


def _wolf_head(pic, glow, hx, hy, face, gape=0.0, up=0.0, seed=0, ear_twitch=0):
    """A wolf's head in profile, facing `face` (+1 right): skull, muzzle, jaw (open by gape), ears, an ember eye.
    up tilts the muzzle skyward (the howl)."""
    a = math.radians(-60 * up)
    fx, fy = math.cos(a) * face, math.sin(a)
    pic.put(poly([(hx - 4 * face, hy - 10), (hx - 12 * face, hy - 30 + ear_twitch), (hx - 16 * face, hy - 8)], seed + 1), HOUND_FAR)  # far ear
    jaw_a = math.radians(-60 * up + 24 * gape)
    jx, jy = math.cos(jaw_a) * face, math.sin(jaw_a)
    j0 = (hx + 6 * fx, hy + 6 + 6 * fy)
    pic.put(cap(j0, (j0[0] + jx * 20 - jy * 0, j0[1] + jy * 20 + 3), 5.5, 3.2, seed + 2, tex='fur', tufts=0.3), HOUND_MUZ)  # lower jaw
    if gape > 0.2:                                                              # the mouth: dark, red-lit, fangs
        for k in range(2, 18, 3):
            pic.emit({(int(j0[0] + jx * k), int(j0[1] + jy * k)): (90, 20, 30)})
    skull = pic.put(ell(hx, hy, 15, 13, seed + 3, tex='fur', flow=(-face, 0.4), tufts=0.8), HOUND)
    m0 = (hx + 8 * fx, hy + 2 + 8 * fy)
    m1 = (hx + 30 * fx, hy + 4 + 30 * fy)
    muz = pic.put(cap(m0, m1, 8, 5.5, seed + 4, tex='fur', tufts=0.0), HOUND_MUZ)
    pic.put(ell(m1[0] + 2 * fx, m1[1] - 1, 3.2, 2.6, seed + 5, p=2.2), FANG.darker(0.75))   # the nose
    if gape > 0.2:
        for k in (6, 13, 20):
            q = (m0[0] + (m1[0] - m0[0]) * k / 22, m0[1] + (m1[1] - m0[1]) * k / 22 + 5)
            pic.put(cap(q, (q[0], q[1] + 4), 1.3, 0.4, seed + 6 + k), FANG, drop=False)
    else:
        for k in range(8, 22):                                                  # the lip line
            q = (int(m0[0] + (m1[0] - m0[0]) * k / 22), int(m0[1] + (m1[1] - m0[1]) * k / 22 + 4))
            if q in muz:
                pic.paint([q], HOUND_MUZ, 4)
        q = (int(m0[0] + (m1[0] - m0[0]) * 0.5), int(m0[1] + (m1[1] - m0[1]) * 0.5 + 5))
        pic.put(cap(q, (q[0], q[1] + 3), 1.2, 0.4, seed + 9), FANG, drop=False)
    for x in range(-12, 4):                                                     # the brow over the eye
        q = (int(hx + x * face * 0.6 + 6 * fx), int(hy - 5 + x * 0.1))
        if q in skull:
            pic.paint([q], HOUND, 4)
    ex, ey = int(hx + 6 * fx + 2 * face), int(hy - 3 + 6 * fy)
    glow.update({(ex, ey): LAVA[0], (ex + face, ey): LAVA[0], (ex + 2 * face, ey + 1): LAVA[1], (ex - face, ey - 1): LAVA[2]})
    pic.put(poly([(hx + 2 * face, hy - 9), (hx - 4 * face, hy - 32 + ear_twitch), (hx - 11 * face, hy - 8)], seed + 7, tex='fur', tufts=0.4), HOUND)   # near ear
    inner = [(int(hx - 3 * face), int(hy - 14 - k)) for k in range(0, 12)]
    pic.paint([q for q in inner if q in pic.px and pic.px[q][0] is HOUND], HOUND, 4)


def _collar_side(pic, cx, cy, seed, face=1, ring_=1.0):
    band = tube([(cx - 4 * face, cy - 14), (cx + 3 * face, cy), (cx + 1 * face, cy + 14)], 3.2, 3.2, seed, tex='cloth', flow=(0, 1))
    pic.put(band, COLLAR)
    for k in range(3):                                                          # frayed threads
        pic.put(cap((cx + 4 * face, cy + 4 + k * 3), (cx + (7 + k) * face, cy + 6 + k * 4), 0.9, 0.5, seed + 1 + k), COLLAR, drop=False)
    pic.put(ell(cx + 3 * face + ring_, cy + 18, 4, 4, seed + 5, p=2.0), BELL)
    pic.paint([(int(cx + 3 * face + ring_), cy + 20)], BELL, 4)


def gloomhound(view, anim, t, i):
    W, H, FX, FY = 280, 220, 140, 186
    pic = Pic(W, H)
    glow = {}
    run, howl, bite = anim == 'run', anim == 'howl', anim == 'attack'
    up = 0.0
    gape = 0.0
    crouch, lunge = 0.0, 0.0
    if howl:
        up = [0.3, 0.7, 1.0, 1.0, 0.8, 0.4][i]
        gape = [0.2, 0.6, 0.8, 0.8, 0.6, 0.2][i]
    if bite:
        crouch = [0.4, 0.8, 1.0, 0.2, 0, 0, 0.2, 0.1][i]
        lunge = [0, 0, 0, 0.8, 1.0, 0.8, 0.4, 0.1][i]
        gape = [0, 0.2, 0.4, 1.0, 1.0, 0.6, 0.2, 0][i]
    bob = int(round(math.sin(TAU * t * 2) * 3)) if run else (-1 if anim == 'idle' and i in (2, 3, 4) else 0)
    dy = bob + int(crouch * 8) - int(lunge * 4)
    dx = int(lunge * 18) - int(crouch * 6)
    tail_sw = math.sin(TAU * t) * (6 if not run else 3)
    twitch = 4 if anim == 'idle' and i == 6 else 0
    if view == 'right':
        stride, lift = (22, 14) if run else (0, 0)
        legs = {}
        for name, off in (('ff', 0.5), ('hf', math.pi + 0.5), ('fn', 0.0), ('hn', math.pi)):
            sx, ly = gallop(t, off, stride, lift) if run else (0.0, 0.0)
            if bite:
                sx = {'ff': 10, 'fn': 14, 'hf': -6, 'hn': -10}[name] * lunge - 4 * crouch
            legs[name] = (sx, ly)
        # far legs
        sx, ly = legs['hf']
        leg(pic, (FX - 50 + dx, FY - 62 + dy), (FX - 46 + sx + dx * 0.3, FY - 2 - ly), 9, 5, HOUND_FAR, 10, bend=-1.2)
        sx, ly = legs['ff']
        leg(pic, (FX + 30 + dx, FY - 60 + dy), (FX + 38 + sx + dx * 0.6, FY - 2 - ly), 8, 5, HOUND_FAR, 11, bend=0.8)
        tail = [(FX - 62 + dx, FY - 78 + dy), (FX - 84 + dx, FY - 78 + dy + tail_sw * 0.5), (FX - 100 + dx, FY - 62 + dy + tail_sw)]
        pic.put(tube(tail, 10, 5, 20, tex='fur', flow=(-1, 0.3), tufts=1.2, tuft_all=True), HOUND_DEEP)
        pic.put(ell(FX - 44 + dx, FY - 66 + dy, 26, 24, 21, tex='fur', flow=(-1, 0.4)), HOUND)          # haunch
        pic.put(ell(FX - 8 + dx, FY - 68 + dy, 48, 22, 22, tex='fur', flow=(-1, 0.3), rot=-4), HOUND)    # barrel
        pic.put(ell(FX + 30 + dx, FY - 68 + dy, 28, 28, 23, tex='fur', flow=(-0.3, 1)), HOUND)          # chest
        ridge(pic, [(FX + 44 - k * 6 + dx, FY - 88 + dy + abs(k - 3) * 0.6) for k in range(12)], HOUND, 24, L=9, r=2.6)   # hackles
        pic.put(ell(FX + 38 + dx, FY - 58 + dy, 14, 18, 25, tex='fur', flow=(0, 1), tufts=1.2, tuft_all=True), HOUND_DEEP)  # chest ruff
        sx, ly = legs['hn']
        pic.put(ell(FX - 46 + dx, FY - 62 + dy, 20, 20, 26, tex='fur', flow=(-1, 0.6)), HOUND)          # near thigh
        leg(pic, (FX - 48 + dx, FY - 56 + dy), (FX - 44 + sx + dx * 0.3, FY - 2 - ly), 10, 5, HOUND, 12, bend=-1.3)
        sx, ly = legs['fn']
        leg(pic, (FX + 32 + dx, FY - 58 + dy), (FX + 36 + sx + dx * 0.6, FY - 2 - ly), 9, 5.5, HOUND, 13, bend=0.8)
        hx, hy = FX + 58 + dx + int(lunge * 6), FY - 92 + dy + int(crouch * 10) - int(up * 8)
        _collar_side(pic, FX + 50 + dx, FY - 80 + dy, 40, ring_=math.sin(TAU * t) * 1.5)
        _wolf_head(pic, glow, hx, hy, 1, gape, up, 50, twitch)
    elif view == 'down':
        for sx in (-1, 1):                                                      # hind legs, behind, at the sides
            st = gallop(t, math.pi + (0.5 if sx > 0 else 0), 1, 8)[1] if run else 0
            leg(pic, (FX + sx * 28, FY - 52 + dy), (FX + sx * 30, FY - 12 - st), 9, 6, HOUND_FAR, 10 + sx, bend=0)
        tail = [(FX + 10, FY - 96 + dy), (FX + 30 + tail_sw, FY - 112 + dy), (FX + 38 + tail_sw, FY - 98 + dy)]
        pic.put(tube(tail, 9, 5, 20, tex='fur', flow=(1, -0.3), tufts=1.2, tuft_all=True), HOUND_DEEP)
        pic.put(ell(FX, FY - 78 + dy, 36, 22, 22, tex='fur', flow=(0, -1)), HOUND_FAR)               # the back, behind
        pic.put(ell(FX, FY - 62 + dy - int(lunge * 2), 32, 28, 23, tex='fur', flow=(0, 1)), HOUND)     # chest
        for sx in (-1, 1):
            st = gallop(t, 0.5 if sx > 0 else 0, 1, 10)[1] if run else 0
            spread = 4 * lunge
            leg(pic, (FX + sx * 16, FY - 48 + dy), (FX + sx * (17 + spread), FY - 2 - st + int(lunge * 4)), 9, 6, HOUND, 12 + sx, bend=0)
        hy = FY - 104 + dy + int(crouch * 12) + int(lunge * 18)
        big = 1 + lunge * 0.12
        if not howl or up < 0.5:
            pic.put(tube([(FX - 20, FY - 82 + dy), (FX, FY - 73 + dy), (FX + 20, FY - 82 + dy)], 2.4, 2.4, 40, tex='cloth', flow=(1, 0)), COLLAR)
        for sx in (-1, 1):                                                      # the ruff, falling over the collar
            ridge(pic, [(FX + sx * (8 + k * 7), FY - 90 + dy + k * 2) for k in range(4)], HOUND, 24 + sx, L=12, d=(sx * 0.5, 1.0), r=4)
        if not howl or up < 0.5:
            pic.put(ell(FX + 1, FY - 66 + dy, 4.5, 4.5, 45), BELL)
            pic.paint([(FX + 1, FY - 64 + dy)], BELL, 4)
        for sx in (-1, 1):                                                      # ears
            pic.put(poly([(FX + sx * 6, hy - 10), (FX + sx * 18, hy - 36 + (twitch if sx > 0 else 0)), (FX + sx * 22, hy - 4)], 50 + sx,
                         tex='fur', tufts=0.4), HOUND)
            pic.paint([(FX + sx * (15 + k // 4), hy - 14 - k) for k in range(14)], HOUND, 4)
        head = pic.put(ell(FX, hy, 19 * big, 16 * big, 53, tex='fur', flow=(0, 1), tufts=0.9), HOUND)
        for sx in (-1, 1):                                                      # cheek tufts
            ridge(pic, [(FX + sx * 15, hy + 2), (FX + sx * 16, hy + 7)], HOUND, 56 + sx, L=8, d=(sx, 0.6), r=3)
        if howl and up >= 0.5:                                                  # muzzle pointing up at the sky
            pic.put(ell(FX, hy - 16, 10, 12, 54, tex='fur', tufts=0), HOUND_MUZ)
            pic.put(ell(FX, hy - 27, 4, 3, 55), FANG.darker(0.75))
            pic.emit({(FX + k, hy - 8 + abs(k) // 2): (90, 20, 30) for k in range(-4, 5)})
            ember_eyes(glow, FX, hy + 2, w=4, gap=14, tilt=-1)
        else:
            mh = 13 + 4 * gape
            pic.put(ell(FX, hy + 10 + 2 * gape, 9 * big, mh * big, 54, tex='fur', tufts=0, taper=-0.3), HOUND_MUZ)
            pic.put(ell(FX, hy + 18 + 2 * gape, 4.5, 3.2, 55), FANG.darker(0.75))
            pic.paint([(FX, hy + 21 + k) for k in range(2)], HOUND_MUZ, 4)
            if gape > 0.3:
                pic.emit({(FX + x, hy + 24 + y): (90, 20, 30) for x in range(-5, 6) for y in range(0, int(5 * gape) + 2)})
                for x in (-5, -2, 2, 5):
                    pic.put(cap((FX + x, hy + 23), (FX + x, hy + 27), 1.2, 0.4, 60 + x), FANG, drop=False)
            else:
                pic.paint([(FX + x, hy + 24) for x in range(-5, 6)], HOUND_MUZ, 4)
                pic.put(cap((FX - 4, hy + 24), (FX - 4, hy + 27), 1.2, 0.4, 66), FANG, drop=False)
                pic.put(cap((FX + 4, hy + 24), (FX + 4, hy + 27), 1.2, 0.4, 67), FANG, drop=False)
            ember_eyes(glow, FX, hy - 3, w=5, gap=10)
    else:                                                                       # from behind
        for sx in (-1, 1):
            st = gallop(t, 0.5 if sx > 0 else 0, 1, 8)[1] if run else 0
            leg(pic, (FX + sx * 18, FY - 52 + dy), (FX + sx * 18, FY - 10 - st), 8, 5, HOUND_FAR, 12 + sx, bend=0, back=True)
        for sx in (-1, 1):                                                      # ears, over the back
            pic.put(poly([(FX + sx * 6, FY - 104 + dy), (FX + sx * 16, FY - 128 + dy), (FX + sx * 20, FY - 100 + dy)], 50 + sx, tex='fur', tufts=0.4), HOUND)
        pic.put(ell(FX, FY - 100 + dy, 20, 14, 53, tex='fur', tufts=0.8), HOUND)
        pic.put(ell(FX, FY - 76 + dy, 38, 26, 22, tex='fur', flow=(0, 1)), HOUND)
        ridge(pic, [(FX + (k - 4) * 5, FY - 96 + dy + abs(k - 4) * 1.5) for k in range(9)], HOUND, 24, L=10, d=(0, 1), r=2.8)
        for sx in (-1, 1):
            st = gallop(t, math.pi + (0.5 if sx > 0 else 0), 1, 10)[1] if run else 0
            pic.put(ell(FX + sx * 24, FY - 54 + dy, 18, 22, 26 + sx, tex='fur', flow=(0, 1)), HOUND)
            leg(pic, (FX + sx * 26, FY - 44 + dy), (FX + sx * 27, FY - 2 - st), 10, 6, HOUND, 14 + sx, bend=0, back=True)
        tail = [(FX, FY - 60 + dy), (FX + tail_sw * 1.5, FY - 40 + dy), (FX + tail_sw * 2.5, FY - 22 + dy)]
        pic.put(tube(tail, 10, 5, 20, tex='fur', flow=(0, 1), tufts=1.2, tuft_all=True), HOUND_DEEP)
    pic.emit(glow, halo=LAVA[2])
    return {'body': pic}


DRAWN['gloomhound'] = (gloomhound, (280, 220, 140, 186), [('idle', 8, 120), ('run', 6, 90), ('howl', 6, 110), ('attack', 8, 70)])


# ---------------------------------------------------------------------------
# The Bramblebeast (Ch 4): a boar the size of a hut, bound in black brambles that grew into it, a ridge of
# thorns down its spine, tusks like scythes, and still the curly pink tail it had as a piglet. Idle, run (a
# heavy gallop) and gore (head down, a charge, a toss of the tusks).
# ---------------------------------------------------------------------------
BOAR = Pal('#745E88', '#56446C', '#3D3052', '#29203A', '#191325', out='#08060E')
BOAR_FAR = Pal('#56446C', '#423458', '#2E2440', '#1F182C', '#130E1C', out='#050408')
BOAR_SNOUT = Pal('#9A7A9A', '#7A5A7C', '#5A405E', '#3C2A40', '#24182A', out='#0E0812')
TUSKP = Pal('#F2EEF6', '#D2CCDC', '#A8A0B6', '#7A7290', '#4E4864', out='#1E1A2A')
PINKP = Pal('#FFD0DC', '#F0A0B4', '#D07890', '#9A4A60', '#5A2A3A', out='#2A1018')
HOOF = Pal('#5A5060', '#40384A', '#2C2634', '#1C1822', '#100E14', out='#060508')


def _tusk(pic, x, y, face, lift, seed, s=1.0):
    pts = [(x, y), (x + 10 * face * s, y + 2 * s - lift), (x + 16 * face * s, y - 12 * s - lift * 1.5)]
    pic.put(tube(bez(*pts, 8), 3.2 * s, 0.8, seed), TUSKP)


def _curl(pic, x, y, face, seed, wag=0.0):
    pts = [(x - face * (2 + 4 * math.cos(k * 0.9 + wag)) - face * k * 1.2, y - 4 * math.sin(k * 0.9 + wag) - k * 0.6) for k in range(9)]
    pic.put(tube(pts, 2.6, 1.6, seed), PINKP)


def _wrap(pic, cx, cy, rx, ry, seed, loops=3, face=1):
    """Brambles bound round a body: loops crossing it, thorns sticking out."""
    for k in range(loops):
        x = cx + (k - (loops - 1) / 2) * rx * 0.62
        lean = (k - 1) * 6 * face
        pts = [(x - 4 + lean, cy - ry - 2), (x + 8 + lean, cy - ry * 0.2), (x + lean * 0.5, cy + ry * 0.55),
               (x - 8, cy + ry * 0.85), (x - 12, cy + ry * 0.5)]
        _vine(pic, pts[:3] + pts[3:], 2.6, BRAMBLE, seed + k * 20, every=8)


def bramblebeast(view, anim, t, i):
    W, H, FX, FY = 270, 210, 135, 182
    pic = Pic(W, H)
    glow = {}
    run, gore = anim == 'run', anim == 'gore'
    low, charge, toss = 0.0, 0.0, 0.0
    if gore:
        low = [0.4, 0.8, 1.0, 1.0, 1.0, 0.6, 0.2, 0.1, 0][i]
        charge = [0, 0, 0.3, 0.8, 1.0, 1.0, 0.6, 0.3, 0][i]
        toss = [0, 0, 0, 0, 0.3, 1.0, 0.8, 0.4, 0.1][i]
    bob = int(round(math.sin(TAU * t * 2) * 3)) if run else (-1 if anim == 'idle' and i in (2, 3) else 0)
    dy = bob + int(low * 4)
    dx = int(charge * 20)
    wag = TAU * t
    if view == 'right':
        stride, lift = (16, 10) if run or (gore and 0.2 < charge < 1) else (0, 0)
        L = {}
        for name, off in (('ff', 0.5), ('hf', math.pi + 0.5), ('fn', 0.0), ('hn', math.pi)):
            L[name] = gallop(t, off, stride, lift) if stride else (0.0, 0.0)
        sx, ly = L['hf']
        leg(pic, (FX - 46 + dx, FY - 50 + dy), (FX - 44 + sx + dx * 0.4, FY - 2 - ly), 10, 7, BOAR_FAR, 10, bend=-0.6, paw_r=7)
        sx, ly = L['ff']
        leg(pic, (FX + 26 + dx, FY - 50 + dy), (FX + 30 + sx + dx * 0.6, FY - 2 - ly), 10, 7, BOAR_FAR, 11, bend=0.4, paw_r=7)
        _curl(pic, FX - 62 + dx, FY - 78 + dy, 1, 20, wag)
        body = pic.put(ell(FX - 8 + dx, FY - 66 + dy, 58, 34, 21, p=2.2, tex='fur', flow=(-1, 0.5), rot=-3), BOAR)
        pic.put(ell(FX + 22 + dx, FY - 70 + dy, 30, 32, 22, p=2.2, tex='fur', flow=(-0.4, 1)), BOAR)     # the shoulder hump
        _wrap(pic, FX - 8 + dx, FY - 66 + dy, 54, 30, 30)
        ridge(pic, [(FX + 40 - k * 9 + dx, FY - 98 + dy + abs(k - 2) * 2.2 + k * 0.4) for k in range(9)], BRAMBLE, 40, L=13, d=(-0.5, -1), r=3)
        sx, ly = L['hn']
        pic.put(ell(FX - 46 + dx, FY - 58 + dy, 22, 22, 23, tex='fur', flow=(-1, 0.6)), BOAR)
        leg(pic, (FX - 46 + dx, FY - 48 + dy), (FX - 42 + sx + dx * 0.4, FY - 2 - ly), 11, 8, BOAR, 12, bend=-0.6, paw_r=8)
        sx, ly = L['fn']
        leg(pic, (FX + 28 + dx, FY - 48 + dy), (FX + 32 + sx + dx * 0.6, FY - 2 - ly), 11, 8, BOAR, 13, bend=0.4, paw_r=8)
        a = math.radians(30 * low - 40 * toss)
        hx, hy = FX + 56 + dx, FY - 66 + dy + int(low * 10) - int(toss * 10)
        fx, fy = math.cos(a), math.sin(a)
        pic.put(poly([(hx - 8, hy - 18), (hx - 4, hy - 34), (hx + 6, hy - 16)], 50, tex='fur', tufts=0.3), BOAR_FAR)     # far ear
        head = pic.put(ell(hx, hy, 24, 21, 51, p=2.2, tex='fur', flow=(-1, 0.4), taper=0.2), BOAR)
        s0 = (hx + 12 * fx, hy + 6 + 12 * fy)
        s1 = (hx + 34 * fx, hy + 10 + 34 * fy)
        pic.put(cap(s0, s1, 12, 9, 52, tex='fur', tufts=0), BOAR)
        pic.put(ell(s1[0] + 3 * fx, s1[1], 4, 8.5, 53, p=2.2, rot=math.degrees(a)), BOAR_SNOUT)          # the snout disc
        pic.paint([(int(s1[0] + 4 * fx), int(s1[1]) + k) for k in (-3, 2)], BOAR_SNOUT, 4)
        _tusk(pic, s0[0] + 14 * fx, s0[1] + 8 + 14 * fy, 1, toss * 6, 54)
        for x in range(-10, 6):
            q = (int(hx + x * 0.8 + 4), int(hy - 7 + x * 0.2))
            if q in head:
                pic.paint([q], BOAR, 4)
        ex, ey = int(hx + 8), int(hy - 4)
        glow.update({(ex, ey): LAVA[0], (ex + 1, ey): LAVA[0], (ex + 2, ey + 1): LAVA[1], (ex - 1, ey - 1): LAVA[2]})
        pic.put(poly([(hx - 2, hy - 18), (hx - 12, hy - 36), (hx - 14, hy - 14)], 55, tex='fur', tufts=0.3), BOAR)    # near ear
    elif view == 'down':
        for sx in (-1, 1):
            st = gallop(t, math.pi + (0.5 if sx > 0 else 0), 1, 8)[1] if run else 0
            leg(pic, (FX + sx * 40, FY - 48 + dy), (FX + sx * 42, FY - 12 - st), 10, 7, BOAR_FAR, 10 + sx, bend=0, paw_r=7)
        pic.put(ell(FX, FY - 82 + dy, 52, 32, 21, p=2.2, tex='fur', flow=(0, -1)), BOAR)
        for k, x in enumerate((-30, 0, 30)):                                    # brambles over its back
            _vine(pic, [(FX + x - 14, FY - 108 + dy), (FX + x, FY - 116 + dy), (FX + x + 14, FY - 104 + dy),
                        (FX + x + 20, FY - 90 + dy), (FX + x + 16, FY - 76 + dy)], 2.6, BRAMBLE, 30 + k * 20, every=8)
        ridge(pic, [(FX + (k - 4) * 6, FY - 110 + dy + abs(k - 4) * 2) for k in range(9)], BRAMBLE, 40, L=12, d=(0, -1), r=3)
        for sx in (-1, 1):
            st = gallop(t, 0.5 if sx > 0 else 0, 1, 10)[1] if run else 0
            leg(pic, (FX + sx * 22, FY - 46 + dy), (FX + sx * 24, FY - 2 - st), 11, 8, BOAR, 12 + sx, bend=0, paw_r=8)
        hy = FY - 66 + dy + int(low * 12) - int(toss * 8)
        big = 1 + charge * 0.1
        for sx in (-1, 1):
            pic.put(poly([(FX + sx * 12, hy - 14), (FX + sx * 30, hy - 30), (FX + sx * 30, hy - 8)], 50 + sx, tex='fur', tufts=0.3), BOAR)
        head = pic.put(ell(FX, hy, 28 * big, 22 * big, 51, p=2.3, tex='fur', flow=(0, 1)), BOAR)
        pic.put(ell(FX, hy + 16, 14, 11, 52, p=2.4, tex='fur', tufts=0), BOAR)
        pic.put(ell(FX, hy + 20, 11, 7, 53, p=2.2), BOAR_SNOUT)
        pic.paint([(FX - 4, hy + 20), (FX - 3, hy + 20), (FX + 3, hy + 20), (FX + 4, hy + 20)], BOAR_SNOUT, 4)
        for sx in (-1, 1):
            pic.put(tube(bez((FX + sx * 12, hy + 22), (FX + sx * 22, hy + 22 - toss * 4), (FX + sx * 24, hy + 6 - toss * 6), 8), 3.2, 0.8, 54 + sx), TUSKP)
        for x in range(-18, 19):
            q = (FX + x, hy - 6 + abs(x) // 5)
            if q in head:
                pic.paint([q], BOAR, 4 if abs(x) > 3 else 3)
        ember_eyes(glow, FX, hy - 3, w=5, gap=16)
    else:
        for sx in (-1, 1):
            st = gallop(t, 0.5 if sx > 0 else 0, 1, 8)[1] if run else 0
            leg(pic, (FX + sx * 22, FY - 48 + dy), (FX + sx * 22, FY - 10 - st), 10, 7, BOAR_FAR, 12 + sx, bend=0, back=True, paw_r=7)
        for sx in (-1, 1):
            pic.put(poly([(FX + sx * 10, FY - 112 + dy), (FX + sx * 26, FY - 128 + dy), (FX + sx * 28, FY - 106 + dy)], 50 + sx, tex='fur', tufts=0.3), BOAR)
        pic.put(ell(FX, FY - 76 + dy, 54, 36, 21, p=2.2, tex='fur', flow=(0, 1)), BOAR)
        for k, x in enumerate((-30, 0, 30)):
            _vine(pic, [(FX + x - 12, FY - 110 + dy), (FX + x + 2, FY - 108 + dy), (FX + x + 14, FY - 92 + dy),
                        (FX + x + 18, FY - 74 + dy), (FX + x + 12, FY - 56 + dy)], 2.6, BRAMBLE, 30 + k * 20, every=8)
        ridge(pic, [(FX + (k - 4) * 6, FY - 112 + dy + abs(k - 4) * 2) for k in range(9)], BRAMBLE, 40, L=12, d=(0, -1), r=3)
        for sx in (-1, 1):
            st = gallop(t, math.pi + (0.5 if sx > 0 else 0), 1, 10)[1] if run else 0
            pic.put(ell(FX + sx * 28, FY - 54 + dy, 22, 22, 26 + sx, tex='fur', flow=(0, 1)), BOAR)
            leg(pic, (FX + sx * 30, FY - 44 + dy), (FX + sx * 30, FY - 2 - st), 11, 8, BOAR, 14 + sx, bend=0, back=True, paw_r=8)
        _curl(pic, FX + 4, FY - 66 + dy, 1, 20, wag)
    pic.emit(glow, halo=LAVA[2])
    return {'body': pic}


DRAWN['bramblebeast'] = (bramblebeast, (270, 210, 135, 182), [('idle', 6, 130), ('run', 6, 85), ('gore', 9, 80)])


# ---------------------------------------------------------------------------
# The Sandshade Scorpion (Ch 15): a scorpion of black volcanic glass that sand has scoured, plates catching
# the light in glints, a segmented tail arched over its back to an ember-hot sting. Idle (claws working, tail
# swaying), walk (eight legs in two alternating fours) and attack (the tail strikes forward over its head).
# ---------------------------------------------------------------------------
GLASSP = Pal('#8494BC', '#56648C', '#384262', '#222A40', '#131826', out='#05070C')
GLASS_FAR = Pal('#56648C', '#3E4A6E', '#2A3350', '#1A2034', '#0E121E', out='#030408')
SANDP = Pal('#F2DCA8', '#D8BC80', '#B49460', '#8A6E44', '#5A462A', out='#2A2010')


def _glint(pic, cells, n=1, seed=0):
    """A glint on glass: a short bright diagonal near the piece's upper-left."""
    if not cells:
        return
    xs = [q[0] for q in cells]
    ys = [q[1] for q in cells]
    x0, y0 = min(xs) + (max(xs) - min(xs)) * 0.3, min(ys) + (max(ys) - min(ys)) * 0.3
    for k in range(n):
        gx, gy = int(x0 + k * 7), int(y0 + k * 2)
        pts = [(gx + j, gy - j) for j in range(3)]
        if all(p in cells for p in pts):
            pic.emit({pts[0]: (200, 214, 240), pts[1]: (255, 255, 255), pts[2]: (200, 214, 240)})


def _plates(pic, cells, pal, xs=None, ys=None):
    """Seams between the carapace plates: a dark cut with a lit lip."""
    for q in list(cells):
        x, y = q
        if (xs and x in xs) or (ys and y in ys):
            pic.paint([q], pal, 4)
            for n in ((x - 1, y) if xs and x in xs else (x, y - 1),):
                if n in cells:
                    pic.shift([n], -1)


def _claw(pic, base, hand, face, snap, pal, seed, flip=1):
    """An arm to a pincer: the hand and two fingers, opened by (1 - snap)."""
    mid = ((base[0] + hand[0]) / 2, (base[1] + hand[1]) / 2 - 6 * flip)
    pic.put(tube([base, mid, hand], 5, 4.5, seed), pal)
    h = pic.put(ell(hand[0] + 4 * face, hand[1], 11, 8, seed + 1, p=2.3), pal)
    _glint(pic, h, 1, seed)
    op = (1 - snap) * 0.5
    tip = (hand[0] + 14 * face, hand[1])
    pic.put(tube(bez((tip[0] - 2 * face, tip[1] - 3), (tip[0] + 8 * face, tip[1] - 6 - op * 12), (tip[0] + 14 * face, tip[1] - op * 10), 6), 3.4, 0.6, seed + 2), pal)
    pic.put(tube(bez((tip[0] - 2 * face, tip[1] + 3), (tip[0] + 8 * face, tip[1] + 6 + op * 10), (tip[0] + 12 * face, tip[1] + 1 + op * 8), 6), 3.0, 0.6, seed + 3), pal)


def _sting_tail(pic, path, pal, seed, glow, hot):
    """The tail: a run of plates along path, shrinking, and the hooked sting at its end."""
    n = len(path)
    for j, (x, y) in enumerate(path):
        r = 10 - j * 5.0 / n
        c = pic.put(ell(x, y, r, r * 0.85, seed + j, p=2.6), pal)
        if j % 3 == 0:
            _glint(pic, c, 1, seed + j)
    (x0, y0), (x1, y1) = path[-2], path[-1]
    dx, dy = x1 - x0, y1 - y0
    dl = math.hypot(dx, dy) or 1
    ex, ey = dx / dl, dy / dl
    bulb = (x1 + ex * 8, y1 + ey * 8)
    pic.put(ell(bulb[0], bulb[1], 7, 6, seed + 40, p=2.0), pal)
    tip = (bulb[0] + ex * 6 - ey * 8, bulb[1] + ey * 6 + ex * 8)
    pic.put(tube(bez(bulb, (bulb[0] + ex * 10, bulb[1] + ey * 10), tip, 6), 3.2, 0.6, seed + 41), pal)
    glow[(int(tip[0]), int(tip[1]))] = LAVA[0 if hot else 1]
    glow[(int((tip[0] * 2 + bulb[0]) / 3), int((tip[1] * 2 + bulb[1]) / 3))] = LAVA[2]


def _scorp_leg(pic, hip, foot, pal, seed, up=1):
    knee = (hip[0] + (foot[0] - hip[0]) * 0.55, min(hip[1], foot[1]) - 16 * up)
    ank = (foot[0] - (foot[0] - hip[0]) * 0.12, foot[1] - 8)
    pic.put(tube([hip, knee, ank, foot], 3.8, 1.4, seed), pal)


def sandshade(view, anim, t, i):
    W, H, FX, FY = 270, 230, 135, 196
    pic = Pic(W, H)
    glow = {}
    walk, atk = anim == 'walk', anim == 'attack'
    strike = [0.3, 0.7, 1.0, 0.2, 0, 0, 0, 0][i] if atk else 0.0
    hit = [0, 0, 0, 0.6, 1.0, 0.8, 0.5, 0.2][i] if atk else 0.0
    sway = math.sin(TAU * t) * 3
    snap = 0.5 + 0.5 * math.sin(TAU * t * (2 if anim == 'idle' else 1))
    bob = int(round(math.sin(TAU * t * 2) * 1.5)) if walk else 0
    G, GF = GLASSP, GLASS_FAR

    def feet(j, side):
        a = TAU * t + (j % 2) * math.pi + (math.pi / 2 if side else 0)
        return (math.sin(a) * 7, max(0.0, math.cos(a)) * 6) if walk else (0.0, 0.0)

    if view == 'right':
        for j in range(4):                                                      # far legs
            fx, fl = feet(j, 1)
            _scorp_leg(pic, (FX + 14 - j * 12, FY - 40 + bob), (FX + 14 - j * 12 + (1.5 - j) * 20 + 6 + fx, FY - 4 - fl), GF, 10 + j)
        _claw(pic, (FX + 34, FY - 48 + bob), (FX + 54, FY - 58 + bob), 1, snap, GF, 20)
        # the tail arches up over the back
        if hit:
            path = bez((FX - 34, FY - 48), (FX - 30, FY - 150), (FX + 40 + hit * 20, FY - 100 + hit * 30), 21)
        else:
            path = bez((FX - 34, FY - 48), (FX - 90 + strike * 10, FY - 90 - strike * 30), (FX - 40 + sway + strike * 10, FY - 150 - strike * 10), 15)
        _sting_tail(pic, path, G, 30, glow, hit > 0.5)
        body = pic.put(ell(FX - 6, FY - 46 + bob, 40, 16, 40, p=2.4), G)
        _plates(pic, body, G, xs=set(range(FX - 30, FX + 20, 10)))
        _glint(pic, body, 2, 41)
        head = pic.put(ell(FX + 30, FY - 46 + bob, 18, 14, 42, p=2.3), G)
        _glint(pic, head, 1, 43)
        ember_eyes(glow, FX + 38, FY - 54 + bob, w=3, n=1)
        glow[(FX + 33, FY - 56 + bob)] = LAVA[1]
        for j in range(4):                                                      # near legs
            fx, fl = feet(j, 0)
            _scorp_leg(pic, (FX + 16 - j * 12, FY - 38 + bob), (FX + 16 - j * 12 + (1.5 - j) * 24 + fx, FY - 2 - fl), G, 50 + j)
        _claw(pic, (FX + 36, FY - 42 + bob), (FX + 60, FY - 46 + bob), 1, snap if not hit else 0.2, G, 60)
    elif view == 'down':
        for sx in (-1, 1):
            for j in range(4):
                fx, fl = feet(j, sx > 0)
                hip = (FX + sx * 16, FY - 52 + j * 6 + bob)
                foot = (FX + sx * (44 + j * 6), FY - 24 + j * 6 + fx * 0.5 - fl)
                _scorp_leg(pic, hip, foot, GF if j > 1 else G, 10 + j + (sx > 0) * 4, up=0.6)
        body = pic.put(ell(FX, FY - 66 + bob, 30, 22, 40, p=2.4), GF)
        _plates(pic, body, GF, ys={FY - 78 + bob, FY - 70 + bob})
        if hit:                                                                  # the tail comes over its head at us
            path = bez((FX, FY - 80), (FX + 4, FY - 140), (FX, FY - 70 + hit * 20), 13)
        else:
            path = bez((FX, FY - 78), (FX + sway, FY - 130 - strike * 20), (FX + sway, FY - 116 - strike * 30), 13)
        _sting_tail(pic, path, G, 30, glow, hit > 0.5)
        head = pic.put(ell(FX, FY - 46 + bob, 22, 15, 42, p=2.3), G)
        _glint(pic, head, 1, 43)
        ember_eyes(glow, FX, FY - 52 + bob, w=3, gap=6)
        for sx in (-1, 1):
            _claw(pic, (FX + sx * 16, FY - 40 + bob), (FX + sx * 40, FY - 26 + bob), sx, snap if not hit else 0.2, G, 60 + sx, flip=-1)
    else:
        for sx in (-1, 1):
            _claw(pic, (FX + sx * 14, FY - 60 + bob), (FX + sx * 38, FY - 70 + bob), sx, snap, GF, 60 + sx)
        for sx in (-1, 1):
            for j in range(4):
                fx, fl = feet(j, sx > 0)
                hip = (FX + sx * 16, FY - 52 + j * 6 + bob)
                foot = (FX + sx * (44 + j * 4), FY - 20 + j * 4 + fx * 0.5 - fl)
                _scorp_leg(pic, hip, foot, G, 10 + j + (sx > 0) * 4, up=0.6)
        body = pic.put(ell(FX, FY - 50 + bob, 32, 26, 40, p=2.4), G)
        _plates(pic, body, G, ys={FY - 62 + bob, FY - 52 + bob, FY - 42 + bob})
        _glint(pic, body, 2, 41)
        path = bez((FX, FY - 34), (FX - sway, FY - 100 - strike * 10), (FX - sway, FY - 140 - strike * 10 - hit * 10), 14)
        _sting_tail(pic, path, G, 30, glow, hit > 0.5)
    if anim == 'idle' and i in (2, 3, 4):                                       # sand trickling off its plates
        for k in range(3):
            x = FX - 20 + k * 20 + (i - 2) * 0
            pic.emit({(x, FY - 30 + (i - 2) * 6 + k % 2 * 3): SANDP.t[1]})
    pic.emit(glow, halo=LAVA[2])
    return {'body': pic}


DRAWN['sandshade-scorpion'] = (sandshade, (270, 230, 135, 196), [('idle', 6, 140), ('walk', 8, 80), ('attack', 8, 75)])


def _ring(cx, cy, rx, ry, a0, a1, n=24):
    return [(cx + math.cos(a0 + (a1 - a0) * k / n) * rx, cy + math.sin(a0 + (a1 - a0) * k / n) * ry) for k in range(n + 1)]


def _seams(pic, path, cells, pal, glow, every=7, hot=False, lava=True):
    """Seams across a coil every few px along it: a dark cut, a lit lip, lava in the cut on the top half."""
    acc = 0.0
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        acc += math.hypot(x1 - x0, y1 - y0)
        if acc < every:
            continue
        acc = 0.0
        dx, dy = x1 - x0, y1 - y0
        dl = math.hypot(dx, dy) or 1
        nx, ny = -dy / dl, dx / dl
        for s in range(-14, 15):
            q = (int(round(x1 + nx * s * 0.5)), int(round(y1 + ny * s * 0.5)))
            if q in cells:
                pic.paint([q], pal, 4)
                if lava and abs(s) < 6 and (s % 3 == 0):
                    glow[q] = LAVA[1 if hot else 2]


# ---------------------------------------------------------------------------
# The Magma Drake (Ch 16): a drake of basalt plates with lava between them, coiled round the foot of the Ember
# Beacon it guards; its neck rises out of the coil to a horned head with a molten jaw. Its wings are tiny and
# red: the clue (it is the Ember the miners lost, grown huge). Idle and breath (it rears and breathes fire).
# ---------------------------------------------------------------------------
BASALTD = Pal('#86604E', '#644236', '#462C24', '#2E1C17', '#1C100C', out='#0A0504')
BASALTD_FAR = Pal('#644236', '#4E3229', '#36221B', '#231511', '#150B08', out='#060302')
DRAKE_H = Pal('#B07A5C', '#8A5A42', '#663E2E', '#45281E', '#2A1711', out='#100806')
WINGP = Pal('#FF9A6A', '#E8583C', '#B82A22', '#781616', '#400A0A', out='#200404')


def _drake_head_side(pic, glow, hx, hy, face, blow, rear, seed):
    a = math.radians(-25 * rear + 15 * blow)
    fx, fy = math.cos(a) * face, math.sin(a)
    for sd, pal in ((1, BASALTD_FAR), (0, TUSKP)):                               # horns swept back
        pic.put(tube(bez((hx - 2 * face, hy - 8), (hx - 14 * face, hy - 14 - sd * 2), (hx - 26 * face, hy - 10 - sd * 6), 8), 3.4, 0.7, seed + sd), pal)
    jaw0 = (hx + 4 * fx, hy + 7)
    ja = math.radians(-25 * rear + 15 * blow + 28 * blow)
    jx, jy = math.cos(ja) * face, math.sin(ja)
    pic.put(cap(jaw0, (jaw0[0] + jx * 24, jaw0[1] + jy * 24 + 2), 6, 3.6, seed + 2, tex='scale'), BASALTD)
    skull = pic.put(ell(hx, hy, 16, 12, seed + 3, tex='scale', scale=(5, 3)), DRAKE_H)
    s1 = (hx + 28 * fx, hy + 3 + 28 * fy)
    snout = pic.put(cap((hx + 6 * fx, hy + 1 + 6 * fy), s1, 10, 6.5, seed + 4, tex='scale', scale=(5, 3)), DRAKE_H)
    for k in range(4, 26):                                                       # the molten seam along the jaw
        q = (int(hx + 4 * fx + fx * k), int(hy + 8 + fy * k + (blow * k * 0.4)))
        glow[q] = LAVA[1 if blow else 2]
    glow[(int(s1[0] - 2 * face), int(s1[1] - 3))] = LAVA[1]                      # a nostril, smoking
    for x in range(-6, 10):                                                      # the brow
        q = (int(hx + x * face + 2 * face), int(hy - 5 + abs(x) // 4))
        if q in skull:
            pic.paint([q], DRAKE_H, 4)
    ex, ey = int(hx + 6 * face), int(hy - 3)
    glow.update({(ex, ey): LAVA[0], (ex + face, ey): LAVA[0], (ex + 2 * face, ey): LAVA[1], (ex + 3 * face, ey + 1): LAVA[2]})
    return (s1[0] + 4 * face, s1[1] + 6)


def _fire(pic, mouth, face, k, ang=0.0):
    """A cone of fire from the mouth, hottest at the root."""
    L = 70 * k
    a = math.radians(ang)
    cells = {}
    for d in range(4, int(L)):
        w = 2 + d * 0.32
        for s in range(-int(w), int(w) + 1):
            x = mouth[0] + (math.cos(a) * d) * face - math.sin(a) * s
            y = mouth[1] + math.sin(a) * d + math.cos(a) * s * 0.8
            if _h(int(x) // 2, int(y) // 2, int(d)) > 0.15 + d / L * 0.5:
                u = d / L + abs(s) / (w + 1) * 0.5
                cells[(int(x), int(y))] = LAVA[min(3, int(u * 3.2))]
    pic.emit(cells, halo=LAVA[1])


def _beacon(pic, x, y, i, glow):
    pic.put(rock(x - 11, y - 46, x + 11, y, 900, p=4.0, chip=0.04, facets=3), WALL)
    pic.put(rock(x - 16, y - 54, x + 16, y - 42, 901, p=5, chip=0.03, facets=2), WALL)
    for k in range(-10, 11):
        glow[(x + k, y - 55 - (abs(k) < 7) - (abs(k) < 3) - (k + i) % 2)] = LAVA[(abs(k) // 3 + i) % 3]


def magma_drake(view, anim, t, i):
    W, H, FX, FY = 260, 250, 130, 214
    pic = Pic(W, H)
    glow = {}
    rear, blow = 0.0, 0.0
    if anim == 'breath':
        rear = [0.3, 0.7, 1.0, 1.0, 0, 0, 0, 0][i]
        blow = [0, 0, 0, 0, 1.0, 1.0, 0.7, 0.3][i]
    sway = math.sin(TAU * t) * 3 if anim == 'idle' else 0
    hot = anim == 'idle' and i in (2, 3, 4) or blow > 0.5
    cx, cy, rx, ry = FX, FY - 22, 52, 26
    back_arc = _ring(cx, cy, rx, ry, math.pi * 1.05, math.pi * 1.95, 18)
    coil_b = pic.put(tube(back_arc, 15, 15, 10, tex='scale', scale=(6, 3)), BASALTD_FAR)
    _seams(pic, back_arc, coil_b, BASALTD_FAR, glow, hot=hot)
    ridge(pic, [p for p in back_arc[2:-2:2]], BASALTD_FAR, 11, L=10, d=(0, -1), r=3)
    up_view = view == 'up'
    if up_view:                                                                   # the neck rises from the back, away
        path = bez((cx, cy - 26), (cx + sway, cy - 80 + rear * 10), (cx + sway, cy - 120 + rear * 16 - blow * 10), 14)
        pic.put(tube(path, 14, 9, 30, tex='scale', scale=(6, 3)), BASALTD)
        ridge(pic, path[1:-2:2], BASALTD, 31, L=10, d=(0, 1), r=3)
        hx, hy = path[-1]
        for sd in (-1, 1):
            pic.put(tube(bez((hx + sd * 6, hy - 4), (hx + sd * 16, hy - 12), (hx + sd * 22, hy - 4), 6), 3.4, 0.7, 40 + sd), TUSKP)
        pic.put(ell(hx, hy, 15, 12, 41, tex='scale'), DRAKE_H)
    _beacon(pic, cx, cy + 6, i, glow)
    front_arc = _ring(cx, cy, rx, ry, -0.05, math.pi * 1.05, 22)
    coil_f = pic.put(tube(front_arc, 17, 17, 12, tex='scale', scale=(6, 3)), BASALTD)
    _seams(pic, front_arc, coil_f, BASALTD, glow, hot=hot)
    ridge(pic, [(x, y - 14) for x, y in front_arc[3:-3:2]], BASALTD, 13, L=9, d=(0, -1), r=3)
    tail = bez((cx - rx + 4, cy + 4), (cx - rx - 26, cy + 20), (cx - rx - 14, cy + 34), 8)
    pic.put(tube(tail, 13, 2, 14, tex='scale'), BASALTD)
    if view == 'right':
        base = (cx + rx - 6, cy - 6)
        tip = (cx + rx + 20 - rear * 16 + blow * 18, cy - 112 + rear * 4 + blow * 22)
        path = bez(base, (cx + rx + 30 + sway, cy - 56), tip, 14)
        for sd, pal in ((1, WINGP.darker(0.3)), (0, WINGP)):                       # tiny wings at its shoulders
            flap = 0.5 + 0.5 * math.sin(TAU * t * 2)
            wb = path[5]
            wt = (wb[0] - 18 - sd * 4, wb[1] - 10 - flap * 10)
            pic.put(poly([wb, wt, (wt[0] + 4, wt[1] + 10), (wb[0] - 6, wb[1] + 8)], 50 + sd), pal)
            pic.put(cap(wb, wt, 1.6, 1.0, 52 + sd), pal)
        neck = pic.put(tube(path, 14, 9, 30, tex='scale', scale=(6, 3)), BASALTD)
        _seams(pic, path, neck, BASALTD, glow, every=9, hot=hot)
        ridge(pic, [(x - 8, y) for x, y in path[2:-2:2]], BASALTD, 31, L=10, d=(-1, -0.4), r=3)
        for (x, y) in path[1:-1]:                                                  # lava down its throat
            glow[(int(x + 8), int(y + 2))] = LAVA[2 if not hot else 1]
        hx, hy = tip
        mouth = _drake_head_side(pic, glow, hx + 10, hy, 1, blow, rear, 60)
        if blow > 0.2:
            _fire(pic, mouth, 1, blow, ang=25)
    elif view == 'down':
        base = (cx, cy + ry - 6)
        tip = (cx + sway, cy - 92 + rear * -10 + blow * 30)
        path = bez(base, (cx + 18 + sway, cy - 30), tip, 14)
        for sd in (-1, 1):
            flap = 0.5 + 0.5 * math.sin(TAU * t * 2)
            wb = (path[5][0] + sd * 10, path[5][1])
            wt = (wb[0] + sd * 22, wb[1] - 12 - flap * 10)
            pic.put(poly([wb, wt, (wt[0] - sd * 4, wt[1] + 12), (wb[0] + sd * 4, wb[1] + 8)], 50 + sd), WINGP)
            pic.put(cap(wb, wt, 1.6, 1.0, 52 + sd), WINGP)
        neck = pic.put(tube(path, 15, 10, 30, tex='scale', scale=(6, 3)), BASALTD)
        _seams(pic, path, neck, BASALTD, glow, every=9, hot=hot)
        for (x, y) in path[1:-2]:
            glow[(int(x), int(y + 4))] = LAVA[2 if not hot else 1]
        hx, hy = tip
        big = 1 + blow * 0.1
        for sd in (-1, 1):
            pic.put(tube(bez((hx + sd * 10, hy - 6), (hx + sd * 22, hy - 16), (hx + sd * 26, hy - 30), 8), 3.6, 0.7, 40 + sd), TUSKP)
        pic.put(ell(hx, hy + 14 + blow * 4, 12, 8 + blow * 3, 44, tex='scale'), BASALTD)       # the jaw
        if blow > 0.2:
            pic.emit({(hx + x, hy + 14 + y): LAVA[min(3, abs(x) // 3)] for x in range(-8, 9) for y in range(0, 4 + int(blow * 4))})
        head = pic.put(ell(hx, hy, 18 * big, 14 * big, 41, tex='scale', scale=(5, 3)), DRAKE_H)
        pic.put(ell(hx, hy + 8, 11, 8, 42, tex='scale'), DRAKE_H)
        for x in range(-9, 10):
            glow[(hx + x, hy + 15)] = LAVA[1 if hot else 2] if blow < 0.2 else LAVA[0]
        glow[(hx - 4, hy + 9)] = LAVA[1]
        glow[(hx + 4, hy + 9)] = LAVA[1]
        ember_eyes(glow, hx, hy - 3, w=5, gap=12)
        if blow > 0.2:
            _fire(pic, (hx, hy + 18), 1, blow * 0.7, ang=90)
    pic.emit(glow, halo=LAVA[1])
    return {'body': pic}


DRAWN['magma-drake'] = (magma_drake, (260, 250, 130, 214), [('idle', 8, 130), ('breath', 8, 90)])


# ---------------------------------------------------------------------------
# The Bog Wyrm (Ch 9): a serpent of mud and shadow risen out of its pool, coils humping out of the mud
# behind it, fins down its back, a broad flat salamander head with frilly gills, and small blue toes
# gripping the rim of the pool (it was a salamander once). Idle and snap (it rears, then strikes).
# ---------------------------------------------------------------------------
WYRMP = Pal('#7E6C86', '#5C4C66', '#40344A', '#2A2232', '#1A1520', out='#09070C')
WYRM_FAR = Pal('#5C4C66', '#463A50', '#31283A', '#201A27', '#141018', out='#050407')
WYRM_HEADP = Pal('#988AA2', '#74667E', '#54485E', '#383040', '#221C28', out='#0C0910')
POOLP = Pal('#4A4250', '#363040', '#26222E', '#18151E', '#0E0C12', out='#060508')
GILL = Pal('#C89AB8', '#A07494', '#784E70', '#50324C', '#2E1C2C', out='#140A12')
TOE = Pal('#90C4FF', '#5090E0', '#3060B0', '#1E3A7A', '#10204A', out='#081028')


def _gills(pic, x, y, side, seed, wave):
    for k in range(3):
        a = math.radians(-30 - k * 30) if side > 0 else math.radians(180 + 30 + k * 30)
        L = 14 - k * 2
        end = (x + math.cos(a) * L, y + math.sin(a) * L + wave * (k - 1))
        mid = ((x + end[0]) / 2 + side * 2, (y + end[1]) / 2 - 2)
        pic.put(tube(bez((x, y), mid, end, 6), 2.6, 1.2, seed + k, tex='fur', tufts=0.8, tuft_all=True), GILL)


def bog_wyrm(view, anim, t, i):
    W, H, FX, FY = 260, 250, 130, 214
    pic = Pic(W, H)
    glow = {}
    rear, strike, jaw = 0.0, 0.0, 0.0
    if anim == 'snap':
        rear = [0.3, 0.7, 1.0, 0.3, 0, 0, 0, 0][i]
        strike = [0, 0, 0, 0.8, 1.0, 0.7, 0.4, 0.1][i]
        jaw = max([0, 0.2, 0.5, 1.0, 1.0, 0.6, 0.2, 0][i], rear * 0.5)
    sway = math.sin(TAU * t) * 4 if anim == 'idle' else 0
    wave = math.sin(TAU * t * 2) * 2
    pcx, pcy = FX, FY - 14
    pool = pic.put(ell(pcx, pcy, 74, 26, 5, p=2.0, mott=0.15), POOLP, drop=False)  # the pool
    for k in range(3):                                                            # ripples
        r = 20 + ((t * 30 + k * 18) % 54)
        for a in range(0, 360, 6):
            q = (int(pcx + math.cos(math.radians(a)) * r), int(pcy + math.sin(math.radians(a)) * r * 0.35))
            if q in pool and a % 12 < 7:
                pic.paint([q], POOLP, 1)
    for h, (x0, w, top) in enumerate(((-46, 26, 17), (42, 22, 14), (-10, 18, 11))):   # coils humping out of the mud behind
        if view == 'up':
            y0 = pcy + 6
        else:
            y0 = pcy - 6
        pal = WYRM_FAR if h < 2 else WYRMP
        path = bez((pcx + x0 - w, y0), (pcx + x0, y0 - top * 2), (pcx + x0 + w, y0), 12)
        c = pic.put(tube(path, 14 - h, 14 - h, 20 + h, tex='scale', scale=(5, 3)), pal)
        mid = path[6]
        pic.put(poly([(mid[0] - 7, mid[1] - 10), (mid[0] - 2, mid[1] - 24), (mid[0] + 7, mid[1] - 10)], 30 + h, tex='fur', tufts=0.3), pal.darker(0.2))
    if view == 'right':
        base = (pcx - 6, pcy - 2)
        tip = (pcx + 30 - rear * 20 + strike * 46 + sway * 0.5, pcy - 118 + rear * -12 + strike * 70)
        ctrl = (pcx - 40 + sway, pcy - 70)
        path = bez(base, ctrl, tip, 16)
        pic.put(tube(path, 16, 10, 40, tex='scale', scale=(6, 3)), WYRMP)
        ridge(pic, [(x - 10, y) for x, y in path[2:-2:2]], WYRMP.darker(0.15), 41, L=10, d=(-1, -0.3), r=3)
        hx, hy = tip
        a = math.radians(30 * strike - 25 * rear)
        fx, fy = math.cos(a), math.sin(a)
        _gills(pic, hx - 6, hy - 4, -1, 50, wave)
        pic.put(cap((hx + 2, hy + 6), (hx + 2 + 30 * math.cos(a + jaw * 0.6), hy + 6 + 30 * math.sin(a + jaw * 0.6)), 8, 5, 52, tex='scale'), WYRMP)
        if jaw > 0.3:
            for k in range(4, 26, 2):
                glow[(int(hx + 2 + k * math.cos(a + jaw * 0.3)), int(hy + 7 + k * math.sin(a + jaw * 0.3)))] = (110, 30, 40)
        head = pic.put(cap((hx - 4, hy), (hx + 30 * fx, hy + 30 * fy), 13, 8, 53, tex='scale', scale=(5, 3)), WYRM_HEADP)
        ex, ey = int(hx + 8 * fx), int(hy - 6 + 8 * fy)
        glow.update({(ex, ey): LAVA[0], (ex + 1, ey): LAVA[0], (ex + 2, ey): LAVA[1], (ex + 3, ey + 1): LAVA[2]})
        for k in range(6, 26):                                                     # the long flat mouth line
            q = (int(hx + k * fx), int(hy + 5 + k * fy))
            if q in head:
                pic.paint([q], WYRM_HEADP, 4)
        _gills(pic, hx - 2, hy - 2, -1, 56, -wave)
    elif view == 'down':
        base = (pcx, pcy + 2)
        tip = (pcx + sway, pcy - 112 + rear * -14 + strike * 64)
        path = bez(base, (pcx + 30 + sway, pcy - 60), tip, 16)
        pic.put(tube(path, 17, 11, 40, tex='scale', scale=(6, 3)), WYRMP)
        hx, hy = tip
        big = 1 + strike * 0.15
        for sd in (-1, 1):
            _gills(pic, hx + sd * 20, hy - 2, sd, 50 + sd * 5, wave * sd)
        pic.put(ell(hx, hy + 10 + jaw * 6, 22 * big, 8 + jaw * 5, 52, tex='scale'), WYRMP)
        if jaw > 0.3:
            pic.emit({(hx + x, hy + 8 + y): (110, 30, 40) for x in range(-16, 17) for y in range(0, int(jaw * 8) + 1)
                      if (x / 17) ** 2 + (y / (jaw * 8 + 1)) ** 2 < 1})
        head = pic.put(ell(hx, hy, 26 * big, 13 * big, 53, p=2.3, tex='scale', scale=(5, 3)), WYRM_HEADP)
        for x in range(-20, 21):
            q = (hx + x, hy + 7 + int(abs(x) * 0.15))
            if q in head:
                pic.paint([q], WYRM_HEADP, 4)
        ember_eyes(glow, hx, hy - 4, w=5, gap=20)
    else:
        base = (pcx, pcy - 4)
        tip = (pcx - sway, pcy - 118 + rear * -12 + strike * 20)
        path = bez(base, (pcx - 26 - sway, pcy - 60), tip, 16)
        pic.put(tube(path, 16, 10, 40, tex='scale', scale=(6, 3)), WYRMP)
        ridge(pic, path[2:-2:2], WYRMP.darker(0.15), 41, L=10, d=(0, 1), r=3)
        hx, hy = tip
        for sd in (-1, 1):
            _gills(pic, hx + sd * 18, hy, sd, 50 + sd * 5, wave * sd)
        pic.put(ell(hx, hy, 24, 13, 53, p=2.3, tex='scale', scale=(5, 3)), WYRM_HEADP)
    if view != 'up':                                                              # small blue toes gripping the rim
        for sd in (-1, 1):
            ax = pcx + sd * 34
            pic.put(ell(ax, pcy + 18, 10, 7, 60 + sd, tex='scale'), WYRMP)
            for k in (-1, 0, 1):
                pic.put(ell(ax + k * 5 + sd, pcy + 25, 2.4, 3.2, 62 + k), TOE)
    pic.emit(glow, halo=LAVA[2])
    return {'body': pic}


DRAWN['bog-wyrm'] = (bog_wyrm, (260, 250, 130, 214), [('idle', 8, 130), ('snap', 8, 80)])


# ---------------------------------------------------------------------------
# Echo of the Last Night (Ch 18): a vast shadow risen in the council hall, the six symbols of the Keepers
# carved in an arc on its breast and glowing. Idle (it rises and settles; smoke pours off its base) and attack
# (an arm sweeps across).
# ---------------------------------------------------------------------------
ECHO = Pal('#7462A0', '#54447C', '#3C305E', '#282042', '#18132A', out='#0A0712')
ECHO_FAR = Pal('#54447C', '#403466', '#2C2448', '#1D1730', '#110D1E', out='#05040A')
GLYPHS = [((255, 224, 138), ['..#..', '#.#.#', '.###.', '#.#.#', '..#..']),     # the sun
          ((138, 224, 122), ['..#..', '.###.', '#.#.#', '..#..', '..#..']),     # the leaf
          ((106, 224, 224), ['.....', '#...#', '.#.#.', '#.#.#', '.#.#.']),     # the wave
          ((168, 216, 255), ['..#..', '.#.#.', '#...#', '.#.#.', '..#..']),     # the star
          ((255, 154, 74), ['..#..', '.##..', '.###.', '#####', '.###.']),      # the flame
          ((232, 240, 255), ['.....', '.###.', '#.#.#', '.###.', '.....'])]     # the eye


def _glyph(pic, x, y, k, dim=False, z=2):
    col, rows = GLYPHS[k]
    if dim:
        col = mix(col, (40, 30, 60), 0.45)
    core = mix(col, (255, 255, 255), 0.5)
    cells = {}
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch == '#':
                for a in range(z):
                    for b in range(z):
                        cells[(x + c * z + a, y + r * z + b)] = core if (a + b == 0) else col
    for (cx, cy) in list(cells):                                                # carved: a dark rim round each stroke
        for q in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if q not in cells and pic.px.get(q, (None,))[0] is not None:
                pic.shift([q], 2)
    pic.emit(cells, halo=col)


def echo(view, anim, t, i):
    W, H, FX, FY = 250, 270, 125, 236
    pic = Pic(W, H)
    glow = {}
    sweep = [0.3, 0.7, 1.0, 1.0, 0.7, 0.4, 0.15, 0][i] if anim == 'attack' else 0.0
    rise = int(round(math.sin(TAU * t) * 3))
    P, PF = ECHO, ECHO_FAR
    for k in range(7):                                                         # smoke pouring off its base over the floor
        a = k / 7 * math.pi + t * 0.6
        _puff(pic, FX + math.cos(a) * 48, FY - 8 + math.sin(a * 2) * 3, 9 + (k % 3) * 2, 400 + k, PF if k % 2 else P)
    robe = ell(FX, FY - 78 + rise // 2, 46, 70, 11, p=2.2, taper=-0.5, tex='cloth', flow=(0, 1))
    pic.put(robe, P)
    for k in range(5):
        _puff(pic, FX + (k - 2) * 20, FY - 10 + abs(k - 2) * 2, 12 - abs(k - 2), 410 + k, P)
    chest = robe
    hy = FY - 144 + rise
    for side in (-1, 1):
        if view == 'right' and side < 0:
            continue
        sh = (FX + side * 40, FY - 124 + rise) if view != 'right' else (FX + 6, FY - 124 + rise)
        sw = sweep if side > 0 else 0
        if view == 'right':
            el = (FX + 20 + sw * 20, FY - 92 + rise - sw * 10)
            hand = (FX + 26 + sw * 50, FY - 60 + rise - sw * 30)
        else:
            el = (sh[0] + side * (12 - sw * 20), FY - 92 + rise + sw * 6)
            hand = (sh[0] + side * (10 - sw * 52), FY - 60 + rise + sw * 14)
        if view == 'up' and sw:
            continue
        pic.put(tube([sh, el, hand], 13, 9, 20 + side, tex='smoke', wisp=3), P)
        pic.put(ell(hand[0], hand[1] + 3, 10, 10, 30 + side, tex='smoke', wisp=0), P)
        for k in (-1, 0, 1):
            pic.put(cap((hand[0] + k * 5, hand[1] + 8), (hand[0] + k * 7, hand[1] + 18), 3, 1.2, 35 + k), P)
        pic.put(ell(sh[0], sh[1], 16, 15, 40 + side, tex='smoke', wisp=0), P)
    if view == 'down':
        for k in range(6):                                                     # the six symbols in an arc on its breast
            a = math.radians(-60 + k * 24)
            _glyph(pic, int(FX - 5 + math.sin(a) * 34), int(FY - 108 + rise + (1 - math.cos(a)) * 18 - 6), k)
    elif view == 'right':
        for k in range(3, 6):
            a = math.radians(-60 + k * 24)
            _glyph(pic, int(FX + 2 + math.sin(a) * 24), int(FY - 108 + rise + (1 - math.cos(a)) * 18 - 6), k)
    pic.put(ell(FX + (8 if view == 'right' else 0), hy, 20, 19, 50, tex='smoke', wisp=0), P)   # the hood
    if view == 'down':
        pic.put(ell(FX, hy + 4, 12, 11, 51, p=2.4), SHADE_FACE, drop=False)
        ember_eyes(glow, FX, hy + 3, w=4, gap=6)
    elif view == 'right':
        pic.put(ell(FX + 20, hy + 4, 6, 10, 51, p=2.4), SHADE_FACE, drop=False)
        ember_eyes(glow, FX + 22, hy + 3, w=4, n=1)
    tipd = -1 if view == 'right' else 0
    pic.put(tube(bez((FX + 2 * tipd, hy - 12), (FX + 22 * tipd, hy - 26), (FX + 34 * tipd, hy - 20 + (6 if tipd == 0 else 0)), 8) if tipd else
                 bez((FX, hy - 12), (FX + 4, hy - 26), (FX + 10, hy - 32), 8), 8, 1.5, 52, tex='smoke', wisp=0), P)
    pic.emit(glow, halo=LAVA[2])
    return {'body': pic}


DRAWN['echo'] = (echo, (250, 270, 125, 236), [('idle', 8, 140), ('attack', 8, 80)])


# ---------------------------------------------------------------------------
# The Codex Guardian (Ch 20): a giant of ink and loose pages in the Book's grey-violet, an open book for a
# chest, a pale face hooded in ink with violet eyes; ink drips off its hem in points (it floats) and pages
# circle it. Idle and attack (arms thrown forward, the pages flung out).
# ---------------------------------------------------------------------------
INKP = Pal('#665A7E', '#483E5C', '#30283E', '#1E1828', '#120E18', out='#06040A')
INK_FAR = Pal('#483E5C', '#363048', '#241E30', '#18131F', '#0C0A10', out='#030205')
BOOKP = Pal('#DCD0EE', '#B8A8D4', '#9282B2', '#6A5C88', '#4A3E62', out='#1E1828')
COVERP = Pal('#7A6898', '#5A4A76', '#423658', '#2C243C', '#1A1524', out='#0A0810')
PAGEP = Pal('#FFF8EA', '#ECE4D0', '#C8BEA4', '#9A9078', '#6A6250', out='#2E2A20')
VIOLETG = (200, 160, 255)


def _page(pic, x, y, a, seed, s=1.0):
    ca, sa = math.cos(a), math.sin(a)
    w, h = 6 * s, 8 * s
    pts = [(x + ca * dx - sa * dy, y + sa * dx * 0.6 + ca * dy) for dx, dy in ((-w, -h), (w, -h), (w, h), (-w, h))]
    c = pic.put(poly(pts, seed), PAGEP)
    for r in range(-int(h) + 3, int(h) - 2, 3):                                 # lines of writing
        for dx in range(-int(w) + 2, int(w) - 1):
            q = (int(x + ca * dx - sa * r), int(y + sa * dx * 0.6 + ca * r))
            if q in c and _h(dx, r, seed) > 0.25:
                pic.paint([q], PAGEP, 3)


def _book(pic, x, y, seed, side=False, flap=0):
    if side:
        pic.put(poly([(x - 2, y - 22), (x + 10, y - 18 - flap), (x + 10, y + 18 + flap), (x - 2, y + 22)], seed), COVERP)
        pic.put(poly([(x + 2, y - 18), (x + 8, y - 16), (x + 8, y + 16), (x + 2, y + 18)], seed + 1), PAGEP)
        return
    for sd in (-1, 1):
        cov = [(x, y - 22), (x + sd * 30, y - 26 - flap), (x + sd * 30, y + 20 - flap), (x, y + 24)]
        pic.put(poly(cov, seed + sd), COVERP)
        pg = [(x, y - 19), (x + sd * 26, y - 22 - flap), (x + sd * 26, y + 16 - flap), (x, y + 20)]
        c = pic.put(poly(pg, seed + 2 + sd), PAGEP)
        for r in range(-14, 14, 4):                                             # writing, and one line glowing
            for dx in range(3, 23):
                q = (x + sd * dx, y + r - int(dx * 0.15) - (flap * dx // 26))
                if q in c and _h(dx // 2, r, seed + sd) > 0.3:
                    pic.paint([q], PAGEP, 3)
        q0 = [(x + sd * dx, y - 2 - int(dx * 0.15)) for dx in range(4, 20)]
        pic.emit({q: VIOLETG for q in q0 if q in c and (q[0] + seed) % 3})
    pic.put(cap((x, y - 22), (x, y + 24), 2.2, 2.2, seed + 9), COVERP)


def codex(view, anim, t, i):
    W, H, FX, FY = 260, 270, 130, 236
    pic = Pic(W, H)
    glow = {}
    throw = [0.3, 0.7, 1.0, 1.0, 0.7, 0.4, 0.15, 0][i] if anim == 'attack' else 0.0
    bob = int(round(math.sin(TAU * t) * 3))
    P = INKP
    orbit = []
    for k in range(8):                                                          # loose pages circling it
        a = k / 8 * TAU + t * TAU * 0.125
        r = 66 + throw * 30
        orbit.append((math.sin(a) > 0, FX + math.cos(a) * r, FY - 90 + bob + math.sin(a) * r * 0.3 + 10 * math.sin(a * 2 + t * TAU), a, k))
    for front, x, y, a, k in orbit:
        if not front:
            _page(pic, x, y, a, 300 + k, 0.9)
    for k in range(6):                                                          # ink dripping off its hem, in points
        a = k / 6 * math.pi
        x = FX + math.cos(a) * 26
        L = 22 + (k % 2) * 10 + math.sin(TAU * t + k) * 4
        pic.put(tube([(x, FY - 54 + bob), (x - math.cos(a) * 4, FY - 54 + bob + L * 0.6), (x - math.cos(a) * 6, FY - 54 + bob + L)], 7, 1, 10 + k, tex='smoke', wisp=0), P)
    body = pic.put(ell(FX, FY - 96 + bob, 34, 46, 11, p=2.2, taper=0.15, tex='smoke', wisp=0), P)
    hy = FY - 158 + bob
    sides = (-1, 1) if view != 'right' else (1,)
    for sd in sides:
        sh = (FX + sd * 38, FY - 130 + bob) if view != 'right' else (FX + 2, FY - 130 + bob)
        if view == 'right':
            el, hand = (FX + 16 + throw * 20, FY - 104 + bob - throw * 10), (FX + 28 + throw * 40, FY - 80 + bob - throw * 20)
        else:
            el = (sh[0] + sd * (14 - throw * 8), FY - 104 + bob + throw * 6)
            hand = (sh[0] + sd * (12 - throw * 30), FY - 76 + bob + throw * 16)
        if view == 'up' and throw:
            continue
        pic.put(tube([sh, el, hand], 11, 7, 20 + sd, tex='smoke', wisp=0), P)
        for k in (-1, 0, 1):                                                    # ink fingers, tipped with pages
            ft = (hand[0] + sd * k * 6, hand[1] + 16)
            pic.put(cap(hand, ft, 3, 1.2, 25 + k), P)
            _page(pic, ft[0], ft[1] + 3, 0.2 * k, 330 + k + sd, 0.45)
        pic.put(ell(sh[0], sh[1], 15, 14, 30 + sd, p=2.6, tex='cloth', flow=(0, 1)), COVERP)
    if view == 'down':
        _book(pic, FX, FY - 100 + bob, 40, flap=int(throw * 6))
    elif view == 'right':
        _book(pic, FX + 30, FY - 100 + bob, 40, side=True, flap=int(throw * 4))
    hx = FX + (8 if view == 'right' else 0)
    pic.put(ell(hx - (4 if view == 'right' else 0), hy - 2, 21, 20, 51, tex='smoke', wisp=3), P)    # the hood
    if view != 'up':
        face = pic.put(ell(hx + (8 if view == 'right' else 0), hy + 4, 11 if view != 'right' else 8, 13, 50, p=2.2), BOOKP)
    if view == 'down':
        for sd in (-1, 1):
            pic.paint([(hx + sd * 4 + k, hy + 3) for k in range(-2, 3)], BOOKP, 4)       # sockets under a heavy brow
            pic.emit({(hx + sd * 4 + k, hy + 5): VIOLETG for k in range(-1, 2)}, halo=VIOLETG)
        pic.paint([(hx + k, hy + 11) for k in range(-3, 4)], BOOKP, 4)
        pic.paint([(hx, hy + 7), (hx, hy + 8)], BOOKP, 1)
    elif view == 'right':
        pic.paint([(hx + 11 + k, hy + 3) for k in range(4)], BOOKP, 4)
        pic.emit({(hx + 12 + k, hy + 5): VIOLETG for k in range(2)}, halo=VIOLETG)
    for front, x, y, a, k in orbit:
        if front:
            _page(pic, x, y, a, 300 + k, 1.0)
    pic.emit(glow, halo=LAVA[2])
    return {'body': pic}


DRAWN['codex'] = (codex, (260, 270, 130, 236), [('idle', 8, 120), ('attack', 8, 80)])


# ---------------------------------------------------------------------------
# The Lost Caravan (Ch 7): a covered wagon that came back from the Long Night without its horses or its
# people, its canvas patched with blue jacket cloth, something dark inside with ember eyes and too many hands
# reaching out of the front; shafts with nothing between them. Idle (it rocks; the hands grope), walk (the
# wheels turn) and attack (it lurches; the hands grab).
# ---------------------------------------------------------------------------
WOODP = Pal('#9A7650', '#765838', '#563E28', '#3A291B', '#231810', out='#0E0906')
WOOD_FAR = Pal('#765838', '#5C442C', '#422F1F', '#2B1F14', '#1A120C', out='#080503')
CANVASP = Pal('#B4AACC', '#8E84A8', '#6A6082', '#4A4262', '#302A44', out='#141020')
PATCHP = Pal('#7AA4EE', '#4E7ED0', '#30559E', '#1E356C', '#101E40', out='#060C1E')
HANDP = Pal('#7C6CA6', '#5C4C84', '#433766', '#2C2446', '#1A152C', out='#0A0812')


def _wheel(pic, x, y, r, roll, seed, pal=WOODP, edge=False):
    if edge:
        pic.put(ell(x, y, 4, r, seed, p=2.6), pal)
        pic.put(ell(x, y, 2.5, 4, seed + 1), IRON)
        return
    rim = _ring(x, y, r - 1.5, r - 1.5, 0, TAU, 28)
    for k in range(3):                                                           # spokes, turning
        a = roll + k * math.pi / 3
        pic.put(cap((x - math.cos(a) * (r - 2), y - math.sin(a) * (r - 2)), (x + math.cos(a) * (r - 2), y + math.sin(a) * (r - 2)), 1.5, 1.5, seed + 2 + k), pal)
    pic.put(tube(rim, 3.2, 3.2, seed), pal)
    pic.put(ell(x, y, 4.5, 4.5, seed + 9, p=2.0), IRON)


def _hand(pic, base, tip, pal, seed, fingers=True):
    pic.put(tube([base, ((base[0] + tip[0]) / 2, (base[1] + tip[1]) / 2 - 3), tip], 3.4, 2.6, seed), pal)
    pic.put(ell(tip[0], tip[1], 4, 3.5, seed + 1), HANDP)
    if fingers:
        dx, dy = tip[0] - base[0], tip[1] - base[1]
        dl = math.hypot(dx, dy) or 1
        for k in (-1, 0, 1):
            a = math.atan2(dy, dx) + k * 0.45
            pic.put(cap(tip, (tip[0] + math.cos(a) * 7, tip[1] + math.sin(a) * 7), 1.4, 0.6, seed + 3 + k), HANDP)


def caravan(view, anim, t, i):
    W, H, FX, FY = 290, 230, 145, 196
    pic = Pic(W, H)
    glow = {}
    walk = anim == 'walk'
    lurch = [0.3, 0.7, 1.0, 1.0, 0.6, 0.3, 0.1, 0][i] if anim == 'attack' else 0.0
    roll = TAU * t if walk else 0.0
    rock_ = int(round(math.sin(TAU * t * 2) * (2 if walk else 1)))
    dx = int(lurch * 12)
    if view == 'right':
        for wx in (-46, 40):                                                     # far wheels
            _wheel(pic, FX + wx + 6 + dx, FY - 24, 22, roll, 10 + wx, WOOD_FAR)
        bed = pic.put(poly([(FX - 76 + dx, FY - 52 + rock_), (FX + 68 + dx, FY - 52 - rock_), (FX + 68 + dx, FY - 34 - rock_), (FX - 76 + dx, FY - 34 + rock_)], 20, tex='bark', flow=(1, 0)), WOODP)
        for x in range(FX - 70, FX + 66, 18):                                    # plank seams
            pic.paint([(x + dx, y) for y in range(FY - 52, FY - 33) if (x + dx, y) in bed], WOODP, 4)
        cover = ell(FX - 4 + dx, FY - 54 + rock_, 76, 52, 21, p=2.4, tex='cloth', flow=(0, 1))
        cover = {q: k for q, k in cover.items() if q[1] < FY - 50 + rock_}
        c = pic.put(cover, CANVASP)
        for hx in (-40, 0, 40):                                                  # the hoops under the canvas
            pic.paint([q for q in c if abs(q[0] - (FX - 4 + hx + dx)) <= 1], CANVASP, 3)
            pic.paint([q for q in c if q[0] == FX - 6 + hx + dx], CANVASP, 1)
        for (px, py, w, h) in ((-56, -78, 12, 10), (18, -92, 14, 9), (40, -66, 10, 11)):    # blue jacket patches
            pic.put(rock(FX + px + dx, FY + py + rock_, FX + px + w + dx, FY + py + h + rock_, 30 + px, p=5, chip=0, facets=1), PATCHP, drop=False)
            for k in range(0, w, 3):
                pic.paint([(FX + px + k + dx, FY + py + rock_)], PATCHP, 4)
        mouth = pic.put(ell(FX + 70 + dx, FY - 74 + rock_, 8, 26, 40, p=2.2), SHADE_FACE, drop=False)   # the opening, dark
        glow.update({(FX + 72 + dx, FY - 82 + rock_): LAVA[0], (FX + 73 + dx, FY - 82 + rock_): LAVA[1], (FX + 72 + dx, FY - 76 + rock_): LAVA[1]})
        for k in range(4):                                                        # hands reaching out of the front
            ph = TAU * t + k * 1.7
            reach = 14 + 8 * math.sin(ph) + lurch * 22
            base = (FX + 72 + dx, FY - 90 + k * 10 + rock_)
            tip = (base[0] + reach, base[1] + 6 * math.sin(ph * 0.7) + (k - 1.5) * 4)
            _hand(pic, base, tip, PATCHP if k == 1 else HANDP, 50 + k * 7)
        for sd, pal in ((0, WOOD_FAR), (1, WOODP)):                              # shafts with nothing between them
            pic.put(cap((FX + 60 + dx, FY - 40 + sd * 4), (FX + 118 + dx, FY - 20 + sd * 4 + rock_), 2.4, 2.0, 80 + sd), pal)
        for wx in (-46, 40):
            _wheel(pic, FX + wx + dx, FY - 22, 24, roll, 90 + wx)
    elif view == 'down':
        for sd in (-1, 1):
            _wheel(pic, FX + sd * 66, FY - 30, 22, 0, 10 + sd, WOOD_FAR, edge=True)
        pic.put(rock(FX - 60, FY - 54, FX + 60, FY - 34, 20, p=5, chip=0.02, facets=1), WOODP)    # the front board
        arch = {q: k for q, k in ell(FX, FY - 56 + rock_, 62, 70, 21, p=2.2, tex='cloth', flow=(0, 1)).items() if q[1] < FY - 52}
        pic.put(arch, CANVASP)
        inner = {q: k for q, k in ell(FX, FY - 54 + rock_, 44, 54, 22, p=2.2).items() if q[1] < FY - 52}
        pic.put(inner, SHADE_FACE, drop=False)
        pic.put(rock(FX + 32, FY - 108 + rock_, FX + 46, FY - 96 + rock_, 30, p=5, chip=0, facets=1), PATCHP, drop=False)
        ember_eyes(glow, FX, FY - 84 + rock_, w=4, gap=10)
        for k in range(4):
            ph = TAU * t + k * 1.7
            base = (FX + (k - 1.5) * 18, FY - 76 + (k % 2) * 12 + rock_)
            tip = (base[0] + (k - 1.5) * 8 + 4 * math.sin(ph), base[1] + 18 + 8 * math.sin(ph) + lurch * 24)
            _hand(pic, base, tip, PATCHP if k == 1 else HANDP, 50 + k * 7)
        for sd in (-1, 1):                                                     # shafts with nothing between them
            pic.put(cap((FX + sd * 24, FY - 38), (FX + sd * 34, FY + 4 + rock_), 2.2, 2.6, 80 + sd), WOODP)
        pic.put(cap((FX - 36, FY + 4 + rock_), (FX + 36, FY + 4 + rock_), 1.8, 1.8, 83), WOODP)    # the empty yoke
        for sd in (-1, 1):
            _wheel(pic, FX + sd * 70, FY - 24, 24, 0, 90 + sd, edge=True)
    else:
        for sd in (-1, 1):
            _wheel(pic, FX + sd * 66, FY - 50, 22, 0, 10 + sd, WOOD_FAR, edge=True)
            pic.put(cap((FX + sd * 22, FY - 56), (FX + sd * 24, FY - 90), 2.4, 2.0, 80 + sd), WOOD_FAR)
        arch = {q: k for q, k in ell(FX, FY - 56 + rock_, 62, 70, 21, p=2.2, tex='cloth', flow=(0, 1)).items() if q[1] < FY - 52}
        c = pic.put(arch, CANVASP)
        for k in range(12):                                                      # puckered to a drawstring
            a = math.pi + k / 11 * math.pi
            pic.paint(line((FX, FY - 70 + rock_), (FX + math.cos(a) * 50, FY - 70 + rock_ + math.sin(a) * 56)), CANVASP, 3)
        pic.put(ell(FX, FY - 70 + rock_, 6, 5, 23), CANVASP.darker(0.3))
        pic.put(rock(FX - 40, FY - 104 + rock_, FX - 26, FY - 92 + rock_, 30, p=5, chip=0, facets=1), PATCHP, drop=False)
        pic.put(rock(FX - 60, FY - 54, FX + 60, FY - 34, 20, p=5, chip=0.02, facets=1), WOODP)
        for sd in (-1, 1):
            _wheel(pic, FX + sd * 70, FY - 24, 24, 0, 90 + sd, edge=True)
    for k in range(4):                                                            # smoke curling off it
        q = (t + k / 4) % 1
        _puff(pic, FX - 50 + k * 30, FY - 120 - q * 30, max(1.5, 5 * (1 - q)), 700 + k)
    pic.emit(glow, halo=LAVA[2])
    return {'body': pic}


DRAWN['caravan'] = (caravan, (290, 230, 145, 196), [('idle', 8, 120), ('walk', 8, 100), ('attack', 8, 80)])


# ---------------------------------------------------------------------------
# The Thornmother (Ch 2): a towering tangle of black thorns, vines twisting up into a body, a crown of thorns
# swept back round a pale and sorrowful face; amber sparks drift among the thorns. Idle, lash (one vine arm
# whips out), slam (both come down), weep (tears of sap) and cleansed: Old Mother Oak, the tree she was.
# ---------------------------------------------------------------------------
THORNP = Pal('#76668E', '#56486C', '#3C3050', '#271F36', '#171221', out='#08060C')
THORN_FAR = Pal('#56486C', '#433858', '#2E253E', '#1E1829', '#120E19', out='#050407')
SORROWP = Pal('#E2D8F0', '#BCB0D2', '#9488B0', '#6E6088', '#4C4264', out='#1E1828')
AMBERG = (255, 176, 80)
OAK_BARKP = Pal('#B08C5C', '#8E6E46', '#6C5034', '#4C3824', '#302216', out='#140E08')
OAK_LEAFP = Pal('#96C258', '#6CA040', '#4C7C2E', '#335A20', '#203C16', out='#0C1A08')
OAK_FACEP = Pal('#F0D4A6', '#D0B084', '#AC8C64', '#86684A', '#5E4632', out='#281C12')


def mother_oak(view, t, i):
    W, H, FX, FY = 260, 270, 130, 236
    pic = Pic(W, H)
    sway = math.sin(TAU * t) * 2
    for k in range(5):                                                            # roots
        a = k / 5 * math.pi + 0.3
        pic.put(tube(bez((FX, FY - 12), (FX + math.cos(a) * 30, FY - 6), (FX + math.cos(a) * 50, FY + 2 + abs(math.sin(a)) * 4), 8), 8, 2, 10 + k, tex='bark', flow=(1, 0)), OAK_BARKP)
    trunk = pic.put(tube([(FX, FY - 6), (FX - 2, FY - 60), (FX + 2, FY - 110)], 24, 16, 20, tex='bark', flow=(0, -1)), OAK_BARKP)
    for sd in (-1, 1):                                                            # boughs
        pic.put(tube(bez((FX + sd * 6, FY - 100), (FX + sd * 30, FY - 120), (FX + sd * 50 + sway, FY - 150), 8), 9, 4, 30 + sd, tex='bark', flow=(sd, -1)), OAK_BARKP)
    for x, y, r, sd in ((0, -178, 46, 40), (-50, -150, 30, 41), (50, -152, 30, 42), (-28, -200, 28, 43), (30, -198, 28, 44)):
        pic.put(ell(FX + x + sway * (-y / 180), FY + y, r, r * 0.8, sd, tex='fur', flow=(0, 1), tufts=1.2, tuft_all=True), OAK_LEAFP)
    if view != 'up':                                                              # her face in the bark, at peace
        fx = FX + (10 if view == 'right' else 0)
        face = pic.put(ell(fx, FY - 70, 13, 17, 50, p=2.2), OAK_FACEP, drop=False)
        for sd in ((-1, 1) if view == 'down' else (1,)):
            pic.paint([(fx + sd * 5 + k, FY - 74 - (abs(k) == 2) * 0 + (abs(k) < 2) * 1) for k in range(-2, 3)], OAK_FACEP, 4)   # closed eyes, smiling
        pic.paint([(fx + k, FY - 62 + (abs(k) == 3) * -1) for k in range(-3, 4)], OAK_FACEP, 4)
    sparks = {}
    for k in range(6):                                                            # gold sparks drifting up
        q = (t + k / 6) % 1
        sparks[(int(FX + math.cos(k * 2.3) * 60), int(FY - 30 - q * 190))] = (255, 224, 138)
    pic.emit(sparks, halo=(255, 224, 138))
    return {'body': pic}


def thornmother(view, anim, t, i):
    if anim == 'cleansed':
        return mother_oak(view, t, i)
    W, H, FX, FY = 260, 270, 130, 236
    pic = Pic(W, H)
    glow = {}
    lash = slam = weep = 0.0
    if anim == 'lash':
        lash = [0.3, 0.7, 1.0, 1.0, -0.4, -0.3, 0.0, 0.0, 0.0][i]
    if anim == 'slam':
        lash = [0.3, 0.6, 0.8, 0.8, 0, 0, 0, 0, 0][i]
        slam = [0, 0, 0, 0, 1.0, 0.8, 0.5, 0.3, 0.1][i]
    if anim == 'weep':
        weep = math.sin(math.pi * t)
    sway = math.sin(TAU * t) * 2
    T, TF = THORNP, THORN_FAR
    for k in range(6):                                                            # roots
        a = k / 6 * math.pi + 0.25
        pic.put(tube(bez((FX, FY - 10), (FX + math.cos(a) * 34, FY - 4), (FX + math.cos(a) * 56, FY + 2 + abs(math.sin(a)) * 4), 8), 7, 1.5, 10 + k, tex='bark', flow=(1, 0)), TF)
    for k in range(5):                                                            # vines twisting up into her body
        pts = []
        for j in range(12):
            u = j / 11
            a = k / 5 * TAU + u * 2.4 + t * 0.4
            rr = 30 * (1 - u) + 10
            pts.append((FX + math.cos(a) * rr + sway * u, FY - 8 - u * 120))
        front = math.sin(k / 5 * TAU + 1.2) > 0
        _vine(pic, pts, 6, T if front else TF, 20 + k * 30, every=6 if weep < 0.5 else 4)
    body = pic.put(ell(FX + sway, FY - 116, 28, 42, 30, tex='bark', flow=(0, -1)), T)
    hy = FY - 178 - int(weep * 4) + int(sway * 0.5) + int(slam * 10)
    for sd in ((-1, 1) if view != 'right' else (1, -1)):                          # vine arms
        lk = lash if (sd > 0 or anim == 'slam') else 0.0
        sh = (FX + sd * 24 + sway, FY - 140)
        if view == 'right':
            sh = (FX + 6 + sway, FY - 140)
        if slam:
            el, hand = (FX + sd * 50, FY - 120 + slam * 30), (FX + sd * 40, FY - 20 + (1 - slam) * 30)
        elif lk > 0:
            el, hand = (FX + sd * (52 - lk * 10), FY - 160 - lk * 20), (FX + sd * (40 - lk * 20), FY - 200 - lk * 20)
        elif lk < 0:
            el, hand = (FX + sd * 60, FY - 120), (FX + sd * 96, FY - 90 + lk * 40)
        else:
            el, hand = (FX + sd * 52, FY - 120 + sway), (FX + sd * 58, FY - 84 + sway)
        if view == 'right':
            el = (el[0] if sd > 0 else el[0] + 40, el[1])
            hand = (hand[0] if sd > 0 else hand[0] + 40, hand[1])
        _vine(pic, [sh, ((sh[0] + el[0]) / 2, (sh[1] + el[1]) / 2 - 6), el, ((el[0] + hand[0]) / 2, (el[1] + hand[1]) / 2), hand], 6, T if sd > 0 else TF, 200 + sd, r1=3, every=8)
        pic.put(cap(hand, (hand[0] + (hand[0] - el[0]) * 0.3, hand[1] + (hand[1] - el[1]) * 0.3), 3, 0.4, 210 + sd), T)
    for k in range(10):                                                           # the tangle round her face, swept back
        a = math.pi * 0.95 + k / 9 * math.pi * 1.1
        bx, by = FX + sway + math.cos(a) * 24, hy + math.sin(a) * 20
        L = 22 if k % 2 == 0 else 15
        d = (math.cos(a) * 0.9, math.sin(a) - 0.4)
        pic.put(tube(bez((bx, by), (bx + d[0] * L * 0.5, by + d[1] * L * 0.5 - 4), (bx + d[0] * L, by + d[1] * L), 6), 5.5, 0.6, 300 + k, tex='bark'), T)
    pic.put(ell(FX + sway, hy, 26, 24, 310, tex='bark', flow=(0, -1)), T)
    if view != 'up':
        fx = FX + sway + (10 if view == 'right' else 0)
        pic.put(ell(fx, hy + 4 + weep * 2, 13 if view != 'right' else 9, 17, 320, p=2.2), SORROWP, drop=False)   # the pale sorrowful face
        eyes = (-1, 1) if view == 'down' else (1,)
        for sd in eyes:
            ex = fx + sd * 5 + (2 if view == 'right' else 0)
            ey = int(hy + 1 + weep * 2)
            glow.update({(int(ex) - 2 * sd, ey - 1): LAVA[1], (int(ex) - sd, ey): LAVA[0], (int(ex), ey): LAVA[0], (int(ex) + sd, ey + 1): LAVA[1]})
            pic.paint([(int(ex) + k, ey - 3 + (k * sd > 0)) for k in range(-2, 3)], SORROWP, 4)     # brows drawn up in grief
            if anim == 'weep' and weep > 0.2:
                for j in range(int(weep * 10)):
                    glow[(int(ex), ey + 2 + j)] = AMBERG
        mx = int(fx + (2 if view == 'right' else 0))
        pic.paint([(mx + k, int(hy + 12 + weep * 2) + (abs(k) >= 2)) for k in range(-3, 4)], SORROWP, 4)  # a mouth turned down
    sparks = {}
    for k in range(7):                                                            # amber sparks among the thorns
        a = k * 2.1 + t * TAU * 0.3
        sparks[(int(FX + math.cos(a) * 44), int(FY - 30 - (k * 37 + t * 40) % 170))] = AMBERG
    pic.emit(sparks, halo=AMBERG)
    pic.emit(glow, halo=LAVA[2])
    return {'body': pic}


DRAWN['thornmother'] = (thornmother, (260, 270, 130, 236), [('idle', 8, 130), ('lash', 9, 80), ('slam', 9, 85), ('weep', 9, 110), ('cleansed', 12, 140)])
