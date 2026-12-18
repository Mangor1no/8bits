"""The bosses, drawn small and chibi the way the cast and the CraftPix creatures are (approved 2026-12-18).

Each boss is a few silhouettes, each shaded as a whole (draw2d.form: lit along its upper-left edge, shadowed along
its lower-right), with a coloured outline, fur or thorns pushed out of its edge (draw2d.jag) and a handful of
contrasting pieces on top (a mane, a collar, ember eyes). No noise textures. They stand 1.5 to 3 times the hero's
height: beasts about 1.5 to 2, giants up to about 3.

CHIBI[boss] = (draw, (W, H, ox, oy), [(anim, frames, ms)]), and draw(view, anim, t, i) -> {'body': Pic}: each
boss is drawn facing down (at us), right and up (away); the diagonals use the side view and the left side is the
right side mirrored. frames() packs the eight directions for boss_assets.
"""
import math

from lib.draw2d import Pic, Pal, ell, cap, tube, poly, line, bez, ease, TAU, form, mask_of, jag, cel, hpal

CHIBI = {}


DIR8 = ['right', 'down-right', 'down', 'down-left', 'left', 'up-left', 'up', 'up-right']
VIEW = {'right': ('right', False), 'down-right': ('right', False), 'down': ('down', False),
        'down-left': ('right', True), 'left': ('right', True), 'up-left': ('right', True), 'up': ('up', False),
        'up-right': ('right', False)}


def frames(boss):
    """({anim: {dir: [images]}}, canvas, anims), as boss_assets.frames_of gives them."""
    draw, canvas, anims = CHIBI[boss]
    W, H, ox, oy = canvas
    fr = {}
    for a, n, ms in anims:
        fr[a] = {}
        cache = {}
        for d in DIR8:
            view, mir = VIEW[d]
            if (view, mir) not in cache:
                cache[(view, mir)] = [draw(view, a, i / n, i)['body'].image(mirror=mir, ax=ox) for i in range(n)]
            fr[a][d] = cache[(view, mir)]
    return fr, canvas, anims


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def solid(pic, mask, pal, light=0.0, drop=True, outline=True):
    """Put one silhouette down, shaded the cast's way (draw2d.cel). Returns its cells {q: band}."""
    cells = cel(mask, light=light)
    pic.put(cells, pal, drop=drop, outline=outline)
    return cells


def seam(pic, part, whole, pal, cells, below=None):
    """A soft dark line round `part` where it lies inside `whole` (a leg against the body), so it reads as its own
    shape inside one silhouette. Lines lower than `below` are left out (the legs part at the ground anyway)."""
    for q in part:
        if below is not None and q[1] > below:
            continue
        for d in ((0, -1), (-1, 0), (1, 0)):
            r = (q[0] + d[0], q[1] + d[1])
            if r not in part and r in whole:
                pic.paint([q], pal, min(4, cells.get(q, 2) + 2))
                break


def tops(mask, x0, x1):
    t = {}
    for (x, y) in mask:
        if x0 <= x <= x1 and (x, y - 1) not in mask:
            t[x] = min(t.get(x, 9999), y)
    return t


def strip(top, th):
    """A band `th(x)` px deep under the top edge: a mane along a back."""
    return {(x, y) for x, y0 in top.items() for y in range(y0, y0 + th(x))}


def ember(pic, pts, hot=(255, 214, 120), mid=(255, 150, 60), low=(220, 90, 40)):
    """Ember eyes: the first pixel of each run hottest."""
    cols = {}
    for run in pts:
        for j, q in enumerate(run):
            cols[q] = hot if j == 0 else mid if j < len(run) - 1 else low
    pic.emit(cols, halo=(255, 120, 40))


def dot(pic, qs, c):
    for q in qs:
        pic.px[(int(q[0]), int(q[1]))] = (None, c)


def mv(m, dx, dy):
    return {(x + dx, y + dy) for (x, y) in m}


def rot(p, c, a):
    ca, sa = math.cos(a), math.sin(a)
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca)


def k(*maps):
    return mask_of(*maps)


WHITE = (244, 238, 220)
NOSE = (28, 22, 38)
MOUTH = Pal('#B0384A', '#8A2638', '#641A2A', '#44121E', '#2A0A12', out='#14060A')
RED = Pal('#E85A4A', '#C0382E', '#8E2420', '#601818', '#3A1010', out='#200808')
GOLD = Pal('#FFE08A', '#F0B848', '#C08428', '#8A5A1C', '#5A3A12', out='#2A1A08')
BONE = Pal('#FFFFF0', '#E8E0C8', '#C8BC9C', '#9A8E70', '#6A604A', out='#2A2418')


# ---------------------------------------------------------------------------
# Gloomhound Alpha (Ch 1): a great shadow wolf, a dark jagged mane, a red collar with a gold bell (it was
# someone's dog). Idle, run, howl, attack (a lunge with the jaws open).
# ---------------------------------------------------------------------------
HOUND = Pal('#7A70A4', '#5C5286', '#433A68', '#2E284A', '#1E1A32', out='#110D1C')
HOUND_FAR = HOUND.darker(0.3)
MANE = Pal('#4A4670', '#363256', '#262340', '#1A182E', '#100E1E', out='#08070F')
MUZZLE = Pal('#A49AC8', '#8278AA', '#625888', '#463E66', '#2E284A', out='#110D1C')


# A dog's gallop, six keys: (front paw dx, lift), (hind paw dx, lift) from the hips, then the body's rise and
# stretch. Extended in the air, the front paws land, they pass under, gathered in the air, the hind paws land, push.
GALLOP = [((14, 5), (-14, 3), -3, 3), ((9, 0), (-12, 7), -1, 1), ((-2, 0), (-1, 8), 0, -1),
          ((-12, 3), (9, 3), -2, -3), ((-12, 8), (7, 0), 0, -1), ((3, 9), (-6, 0), -1, 1)]


def _key(table, u):
    """The gallop at u (0..1), between its keys."""
    n = len(table)
    f = (u % 1.0) * n
    a, b = table[int(f) % n], table[(int(f) + 1) % n]
    w = f - int(f)
    lerp = lambda p, q: p + (q - p) * w
    return ((lerp(a[0][0], b[0][0]), lerp(a[0][1], b[0][1])), (lerp(a[1][0], b[1][0]), lerp(a[1][1], b[1][1])),
            lerp(a[2], b[2]), lerp(a[3], b[3]))


def _hound_pose(anim, t, i):
    p = dict(bob=0, stretch=0, paws={'nf': (0, 0), 'ff': (0, 0), 'nh': (0, 0), 'fh': (0, 0)}, head=0.0, lunge=0,
             jaw=0.0, tail=math.sin(TAU * t) * 2, ears=0, lift=[0, 0])
    if anim == 'idle':
        p['bob'] = round(math.sin(TAU * t))
    elif anim == 'run':
        f, h, rise, st = _key(GALLOP, t)
        f2, h2, _, _ = _key(GALLOP, t - 0.08)                  # the far pair a beat behind (a rotary gallop)
        p.update(bob=round(rise), stretch=round(st), ears=2, tail=5)
        p['paws'] = {'nf': f, 'nh': h, 'ff': f2, 'fh': h2}
        p['lift'] = [max(0, math.sin(TAU * t)) * 4, max(0, -math.sin(TAU * t)) * 4]
        p['head'] = -0.08 * math.sin(TAU * t)
    elif anim == 'howl':
        u = [0.2, 0.6, 1, 1, 1, 0.5][i]
        p['head'] = -u * 0.9
        p['bob'] = -round(u)
        p['jaw'] = 0.6 if 1 < i < 5 else 0.0
    elif anim == 'attack':
        u = [0, 0.3, 0.8, 1, 1, 0.6, 0.3, 0][i]
        crouch = [0, 1, 0, 0, 0, 0, 0, 0][i]
        p['lunge'] = round(u * 9)
        p['bob'] = crouch * 2
        p['jaw'] = [0, 0.3, 1, 1, 1, 0.6, 0, 0][i]
        p['head'] = 0.12 * u
        p['paws'] = {'nf': (u * 8, u * 2), 'ff': (u * 6, u * 3), 'nh': (-u * 7, 0), 'fh': (-u * 5, 0)}
    return p


def ik(hip, paw, l1, l2, bend):
    """Two bones from hip to paw; the joint bends forward (bend > 0) or back."""
    dx, dy = paw[0] - hip[0], paw[1] - hip[1]
    d = min(math.hypot(dx, dy), l1 + l2 - 0.5) or 1
    a = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, l1 * l1 - a * a))
    ux, uy = dx / (math.hypot(dx, dy) or 1), dy / (math.hypot(dx, dy) or 1)
    mx, my = hip[0] + ux * a, hip[1] + uy * a
    nx, ny = -uy, ux
    if nx * bend < 0:
        nx, ny = -nx, -ny
    return (mx + nx * h, my + ny * h)


def fang(pic, top, d, h=3):
    """A fang, h px long, pointing down (d = 1) or up (d = -1) from top: white, two wide at the root."""
    x, y = top
    cells = {}
    for j in range(h):
        cells[(x, y + d * j)] = WHITE
        if j < h - 1:
            cells[(x + 1, y + d * j)] = (214, 206, 196)
    for q, c in cells.items():
        pic.px[q] = (None, c)


def paw_paint(pic, cells, x, y, w, pal=None):
    """Cream toes painted onto the end of a leg (part of the leg, not a separate blob), split by toe lines."""
    pal = pal or CREAM
    region = {q for q in k(ell(x, y - 1, w, 3.2)) if q in cells}
    pic.paint(list(region), pal, 2)
    for q in region:
        if (x, y) and q[1] >= y - 3 and (q[1] - y + 4) <= 1:
            pass
    for d in (-round(w / 3), round(w / 3)):
        for yy in range(round(y - 2), round(y + 2)):
            if (round(x + d), yy) in region:
                pic.paint([(round(x + d), yy)], pal, 4)
    for q in region:
        if (q[0], q[1] + 1) not in cells:
            pic.paint([q], pal, 3)


OUT = '#2B2230'
IRIS = ((106, 20, 32), (216, 64, 42), (255, 192, 96))          # dark, mid, the glowing light
SCLERA = (255, 244, 216)


def eye(pic, x, y, s, n=3, iris=IRIS, angry=True, glow=True):
    """A cast-style eye (the hero's: a dark lid, then iris and white, then iris, a light and a pale corner), made
    a foe's: the lid runs on inward and a brow lifts outward (a scowl), the iris an ember. (x, y) is the inner end
    of the lid; s = +1 for the eye on the right (its white toward the outside), -1 on the left."""
    P = lambda j, r: (x + s * j, y + r)
    out = OUT_RGB
    cells = {}
    for j in range(-1 if angry else 0, n):
        cells[P(j, 0)] = out
    if angry:
        for j in range(1, n + 1):
            cells[P(j, -1)] = out
    for j in range(n):
        cells[P(j, 1)] = iris[0] if j < n - 1 else SCLERA
        cells[P(j, 2)] = iris[1] if j == 0 else iris[2] if j < n - 1 else (250, 226, 214)
    if n >= 4:
        for j in range(n - 1):
            cells[P(j, 3)] = iris[1] if j else iris[0]
    for q, c in cells.items():
        pic.px[q] = (None, c)
    if glow:
        pic.emit({q: c for q, c in cells.items() if c == iris[2]}, halo=(255, 120, 60))


OUT_RGB = (0x2B, 0x22, 0x30)


def marks(pic, cells, pal, seed, step=6, only=(2,)):
    """Fur, the cast's way: a short dark stroke with a light pixel above it, one per little patch of fur."""
    from lib.draw2d import _h
    seen = set()
    for (x, y), b in sorted(cells.items()):
        g = (x // step, y // step)
        if g in seen or b not in only:
            continue
        if _h(g[0], g[1], seed) > 0.5 and (x - g[0] * step) == 2 + (g[1] % 2) * 2 and (y - g[1] * step) == 1:
            seen.add(g)
            run = [(x, y), (x, y + 1), (x - 1, y + 2)]
            if all(q in cells and cells[q] == b for q in run):
                pic.paint(run, pal, min(4, b + 1))


FUR = hpal(0.69, 0.42, 0.58)
FUR_FAR = hpal(0.70, 0.45, 0.42)
CREAM = hpal(0.09, 0.22, 0.9)
MANE2 = hpal(0.71, 0.45, 0.34)
COLLAR = hpal(0.99, 0.72, 0.82)
BELL = hpal(0.12, 0.75, 0.95)
PINK = hpal(0.97, 0.42, 0.9)
NOSE2 = hpal(0.74, 0.3, 0.22)


def _pads(pic, cx, cy, w, pal=CREAM):
    """A paw: cream toes split by short dark lines."""
    c = solid(pic, k(ell(cx, cy, w, w * 0.55, p=2.4)), pal)
    for d in (-w // 3, w // 3):
        for y in range(round(cy - w * 0.1), round(cy + w * 0.55)):
            if (round(cx + d), y) in c:
                pic.px[(round(cx + d), y)] = (pal, 4)
    return c


def _tail(pic, base, tip, mid, r0, r1, seed, pal=None):
    """A bushy tail with a cream tip."""
    m = jag(jag(k(tube(bez(base, mid, tip, 8), r0, r1)), (0, -1), 2, 2, seed), (0, 1), 2, 2, seed + 1)
    c = solid(pic, m, pal or FUR)
    tipm = {q for q in m if math.hypot(q[0] - tip[0], q[1] - tip[1]) < r1 * 0.9}
    pic.paint(list(tipm), CREAM, 2)
    return c


def _side_head(pic, X, Y, hx, hy, a, o, ears, howl):
    """The Gloomhound's head in profile, turned a about (hx - 6, hy + 8); o: the jaw open 0..1."""
    hc = (X(hx - 6), Y(hy + 8))
    R = lambda q: rot((X(q[0]), Y(q[1])), hc, a)
    RI = lambda q: tuple(round(v) for v in R(q))
    ruff = jag(jag(k(ell(*R((hx - 6, hy + 12)), 11, 10)), (0, 1), 2, 3, 10), (-1, 0), 2, 3, 11)
    solid(pic, ruff, MANE2)
    pic.put(cel(k(tube([R((hx - 11, hy + 5)), R((hx - 4, hy + 13)), R((hx + 3, hy + 15))], 2.4, 2.4))), COLLAR, drop=False)
    bl = RI((hx + 3, hy + 19))
    solid(pic, k(ell(bl[0], bl[1], 3, 3)), BELL)
    dot(pic, [(bl[0] - 1, bl[1] - 1)], (255, 255, 230))
    ear = k(poly([R((hx - 9, hy - 7)), R((hx - 8 - ears * 3, hy - 25 + ears * 2)), R((hx + 2, hy - 9))]))
    solid(pic, ear, FUR)
    solid(pic, k(poly([R((hx - 6, hy - 8)), R((hx - 7 - ears * 3, hy - 20 + ears * 2)), R((hx, hy - 9))])), PINK, drop=False, outline=False)
    hinge = (hx + 3, hy + 8)
    J = lambda q: R(rot(q, hinge, o * 0.55))
    if o:
        inside = k(poly([R(hinge), R((hx + 20, hy + 6)), J((hx + 19, hy + 9)), J((hx + 5, hy + 11))]))
        solid(pic, inside, MOUTH, drop=False)
        solid(pic, {q for q in k(ell(*J((hx + 9, hy + 10)), 5, 2)) if q in inside}, PINK, drop=False, outline=False)
        solid(pic, k(poly([J((hx + 3, hy + 9)), J((hx + 19, hy + 9)), J((hx + 18, hy + 12)), J((hx + 4, hy + 14))])), CREAM)
    skull = jag(k(ell(*R((hx, hy)), 15, 13)), (-1, 0), 2, 3, 12, only=lambda q: q[1] > R((hx, hy))[1])
    snout = k(ell(*R((hx + 13, hy + 4 - o)), 8, 5 if o else 6))
    hcells = solid(pic, skull | snout, FUR)
    marks(pic, hcells, FUR, 13)
    solid(pic, {q for q in k(ell(*R((hx + 13, hy + 7 - o * 2)), 8, 3.5 if o else 4.5)) if q in hcells}, CREAM, drop=False, outline=False)
    n = RI((hx + 20, hy + 2))
    solid(pic, k(ell(n[0], n[1], 2.5, 2)), NOSE2, drop=False)
    dot(pic, [(n[0] - 1, n[1] - 1)], (190, 180, 210))
    if o:
        for fx, h in ((hx + 17, 4), (hx + 11, 3)):
            fang(pic, RI((fx, hy + 7)), 1, h)
        for fx in (hx + 16, hx + 10):
            fang(pic, tuple(round(v) for v in J((fx, hy + 9))), -1, 3)
    else:
        pic.paint([RI((x, hy + 8 + (x < hx + 10))) for x in range(hx + 8, hx + 20)], CREAM, 4)
        fang(pic, RI((hx + 16, hy + 9)), 1, 3)
    e = RI((hx + 5, hy - 3))
    eye(pic, e[0], e[1], 1, n=3)
    if howl:
        for j in range(3):
            c = RI((hx + 30 + j * 5, hy - 4 - j * 5))
            pic.emit({(c[0] + dx, c[1] + dy): (220, 210, 255) for dx, dy in ((0, 0), (1, -1), (-1, 1))})


def gloomhound(view, anim, t, i):
    W, H, ox, FY = 130, 110, 65, 104
    pic = Pic(W, H)
    p = _hound_pose(anim, t, i)
    b, L = p['bob'], p['lunge']
    cx = ox
    run = anim == 'run'
    howl = anim == 'howl' and p['head'] < -0.5
    if view == 'right':
        X = lambda x: cx + x + L
        Y = lambda y: FY + y + b
        st = p['stretch']
        arch = -st                                                        # gathered: the back arches
        FH, HH = (X(12 + st), Y(-27)), (X(-14 - st), Y(-28 + max(0, arch) * 0.5))
        legs = {}
        for key, hip, bend, l1, l2 in (('ff', (FH[0] - 3, FH[1] + 2), 1, 11, 12), ('fh', (HH[0] - 3, HH[1] + 3), -1, 11, 12),
                                       ('nf', (FH[0], FH[1] + 2), 1, 11, 12), ('nh', (HH[0], HH[1] + 3), -1, 11, 12)):
            dx, lift = p['paws'][key]
            paw = (hip[0] + dx, FY - 3 - lift)
            legs[key] = (hip, ik(hip, paw, l1, l2, bend), paw)

        def legmask(key, r0, r1):
            hip, joint, paw = legs[key]
            return k(tube([hip, joint, paw], r0, r1), ell(paw[0] + 1.5, paw[1] - 0.5, r1 + 1.6, 2.4, p=2.4))
        farm = legmask('ff', 3.6, 3) | legmask('fh', 4, 3)
        fc = solid(pic, farm, FUR_FAR)
        for key in ('ff', 'fh'):
            paw_paint(pic, fc, legs[key][2][0] + 1.5, legs[key][2][1], 4, CREAM.darker(0.25))
        tw = p['tail']
        if run:
            _tail(pic, (HH[0] - 6, HH[1] - 5), (HH[0] - 30, HH[1] - 8 + tw), (HH[0] - 18, HH[1] - 8), 4.5, 5.5, 3)
        else:
            _tail(pic, (HH[0] - 6, HH[1] - 5), (HH[0] - 22, HH[1] - 18 + tw * 1.5), (HH[0] - 18, HH[1] - 2 + tw), 4.5, 5.5, 3)
        mid = ((FH[0] + HH[0]) / 2, (FH[1] + HH[1]) / 2 - 2 - max(0, arch))
        body = k(ell(FH[0] + 1, FH[1] - 2, 11, 12), ell(HH[0], HH[1] - 1, 9.5, 10),
                 tube(bez((HH[0], HH[1] - 3), mid, (FH[0], FH[1] - 4), 8), 8, 9))
        nm = legmask('nf', 4.2, 3.3) | legmask('nh', 4.6, 3.3)
        whole = body | nm
        bc = solid(pic, jag(whole, (0, -1), 3, 2, 5, only=lambda q: q[0] < FH[0]), FUR)
        marks(pic, bc, FUR, 6)
        for key in ('nf', 'nh'):
            paw_paint(pic, bc, legs[key][2][0] + 1.5, legs[key][2][1], 4.6)
        chest = {q for q in jag(k(ell(FH[0] + 5, FH[1] + 3, 6, 8)), (0, 1), 2, 2, 7) if q in bc or q[1] > FH[1] + 6}
        solid(pic, chest, CREAM, drop=False, outline=False)
        mane = jag(strip(tops(bc, HH[0] - 4, FH[0] + 2), lambda x: 4), (0, -1), 2, 3, 8)
        solid(pic, jag(mane, (0, 1), 2, 2, 9), MANE2, drop=False)
        hx = 24 + st + (4 if run else 0)
        hy = -38 + (4 if run else 0)
        _side_head(pic, X, Y, hx, hy, p['head'], p['jaw'], p['ears'], howl)
        return {'body': pic}

    # facing us or away, from the game's 3/4 top-down view: the near end is low and big, the far end higher
    ph = TAU * t
    squash = round(math.sin(ph * 1) * 2) if run else 0                    # the gallop seen end-on: bunch and stretch
    fr = [max(0.0, math.sin(ph)) * 5, max(0.0, math.sin(ph + 0.6)) * 5] if run else [0, 0]   # forepaws reaching
    hr = [max(0.0, -math.sin(ph)) * 4, max(0.0, -math.sin(ph + 0.6)) * 4] if run else [0, 0]
    lunge = p['lunge']
    if view == 'down':
        yb = b + lunge // 3 + squash
        hind = set()
        for s, h in ((-1, hr[0]), (1, hr[1])):                            # hind legs, behind the chest
            hind |= k(ell(cx + s * 11, FY - 20 + yb, 7, 7), cap((cx + s * 12, FY - 16 + yb), (cx + s * 13, FY - 6 - h), 3.6, 3),
                      ell(cx + s * 13, FY - 6 - h, 4.6, 2.3, p=2.4))
        back = k(ell(cx, FY - 38 + yb, 13, 9))                            # the back, rising behind the head
        hc_ = solid(pic, hind | back, FUR_FAR)
        for s, h in ((-1, hr[0]), (1, hr[1])):
            paw_paint(pic, hc_, cx + s * 13, FY - 6 - h, 4, CREAM.darker(0.25))
        tw = p['tail'] * (2 if run else 1)
        _tail(pic, (cx + 12, FY - 18 + yb), (cx + 21 + tw, FY - 22 + yb), (cx + 18, FY - 16 + yb), 3, 3.5, 20, FUR_FAR)
        legs, feet = set(), []
        for s, r in ((-1, fr[0]), (1, fr[1])):
            fy = FY - 2 + round(r * 0.4) - round(r)
            legs |= k(cap((cx + s * 7, FY - 22 + yb), (cx + s * 8, fy), 4.6, 4), ell(cx + s * 8, fy, 5.6, 2.8, p=2.4))
            feet.append((cx + s * 8, fy))
        chest = k(ell(cx, FY - 25 + yb, 14, 12))
        cc = solid(pic, chest | legs, FUR)
        marks(pic, cc, FUR, 22)
        bib = jag(k(ell(cx, FY - 26 + yb, 8, 9)), (0, 1), 2, 3, 23)
        solid(pic, {q for q in bib if q in cc}, CREAM, drop=False, outline=False)
        for f in feet:
            paw_paint(pic, cc, f[0], f[1], 5.4)
        hs = 1.0 + lunge / 45
        hy = FY - 50 + yb + round(p['head'] * 10) + lunge // 2 + (2 if run else 0)
        ruff = jag(jag(jag(k(ell(cx, hy + 13, 20, 9)), (0, 1), 2, 3, 24), (-1, 0), 2, 3, 25), (1, 0), 2, 3, 26)
        solid(pic, ruff, MANE2)
        pic.put(cel(k(tube(bez((cx - 13, hy + 12), (cx, hy + 18), (cx + 13, hy + 12), 8), 2.4, 2.4))), COLLAR, drop=False)
        solid(pic, k(ell(cx, hy + 20, 3.5, 3.5)), BELL)
        dot(pic, [(cx - 1, hy + 18)], (255, 255, 230))
        pic.paint([(cx + d, hy + 22) for d in (-1, 0, 1)], BELL, 4)
        ea = p['ears']
        for s in (-1, 1):
            ear = k(poly([(cx + s * 15, hy - 4), (cx + s * (15 + ea * 3), hy - 24 + ea * 3), (cx + s * 4, hy - 11)]))
            solid(pic, ear, FUR)
            solid(pic, k(poly([(cx + s * 12, hy - 7), (cx + s * (13 + ea * 3), hy - 19 + ea * 3), (cx + s * 7, hy - 10)])), PINK, drop=False, outline=False)
        head = jag(jag(k(ell(cx, hy, 17 * hs, 14 * hs)), (-1, 0), 2, 3, 27, only=lambda q: q[1] > hy), (1, 0), 2, 3, 28, only=lambda q: q[1] > hy)
        hcells = solid(pic, head, FUR)
        marks(pic, hcells, FUR, 29)
        for s in (-1, 1):
            solid(pic, {q for q in jag(k(ell(cx + s * 11, hy + 6, 6, 4)), (s, 0), 2, 2, 30 + s) if q in hcells or abs(q[0] - cx) > 14}, CREAM, drop=False)
        my = hy + 6 + round(p['head'] * 3)
        solid(pic, k(ell(cx, my, 8.5 * hs, 6.5 * hs)), CREAM, drop=False)
        solid(pic, k(ell(cx, my - 3, 3.5, 2.5)), NOSE2, drop=False)
        dot(pic, [(cx - 1, my - 4)], (190, 180, 210))
        if p['jaw']:
            o = p['jaw']
            solid(pic, k(ell(cx, my + 7 + round(o * 3), 8 * hs, 4)), CREAM)
            inside = k(ell(cx, my + 4 + round(o * 1.5), 6.5 * hs, 3 + o * 2.5))
            solid(pic, inside, MOUTH, drop=False)
            solid(pic, {q for q in k(ell(cx, my + 6 + round(o * 3), 3.5, 2)) if q in inside}, PINK, drop=False, outline=False)
            top, bot = min(y for (_, y) in inside), max(y for (_, y) in inside)
            for s in (-1, 1):
                fang(pic, (cx + s * 4 - (1 if s > 0 else 0), top), 1, 4)
                fang(pic, (cx + s * 3 - (1 if s > 0 else 0), bot), -1, 3)
        else:
            pic.paint([(cx, my), (cx, my + 1)], CREAM, 4)
            pic.paint([(cx + d, my + 2 + (abs(d) >= 3)) for d in range(-4, 5) if d], CREAM, 4)
            dot(pic, [(cx - 3, my + 3), (cx - 3, my + 4), (cx + 3, my + 3), (cx + 3, my + 4)], WHITE)
        ey = hy - 4 + round(p['head'] * 3)
        eye(pic, cx - 4, ey, -1, n=4)
        eye(pic, cx + 4, ey, 1, n=4)
        if howl:
            for j in range(3):
                pic.emit({(cx + dx, hy - 30 - j * 5 + dy): (220, 210, 255) for dx, dy in ((-2 - j, 0), (-1 - j, -1), (j + 1, -1), (j + 2, 0))})
        return {'body': pic}

    # up: running away from us. The rump and tail nearest (low), the back running up to the shoulders and a
    # smaller head at the far end, the forelegs showing either side of the chest.
    yb = b - lunge // 3 + squash
    hy = FY - 56 + yb + round(p['head'] * 8) + (3 if run else 0)
    fore = set()
    for s, r in ((-1, fr[1]), (1, fr[0])):
        fore |= k(cap((cx + s * 9, FY - 34 + yb), (cx + s * 11, FY - 16 - round(r)), 3.6, 3), ell(cx + s * 11, FY - 16 - round(r), 4.4, 2.2))
    fc_ = solid(pic, fore, FUR_FAR)
    for s, r in ((-1, fr[1]), (1, fr[0])):
        paw_paint(pic, fc_, cx + s * 11, FY - 16 - round(r), 3.8, CREAM.darker(0.25))
    ea = p['ears']
    for s in (-1, 1):
        solid(pic, k(poly([(cx + s * 12, hy - 2), (cx + s * (12 + ea * 3), hy - 19 + ea * 3), (cx + s * 3, hy - 8)])), FUR)
    head = k(ell(cx, hy, 13, 10.5))
    ruff = jag(jag(jag(k(ell(cx, hy + 9, 16, 7)), (0, 1), 2, 3, 38), (-1, 0), 2, 3, 39), (1, 0), 2, 3, 40)
    solid(pic, head, FUR)
    solid(pic, ruff, MANE2)
    pic.put(cel(k(tube(bez((cx - 11, hy + 7), (cx, hy + 11), (cx + 11, hy + 7), 8), 2.2, 2.2))), COLLAR, drop=False)
    legs, feet = set(), []
    for s, h in ((-1, hr[1]), (1, hr[0])):
        fy = FY - 3 - round(h)
        legs |= k(ell(cx + s * 9, FY - 17 + yb, 7, 8), cap((cx + s * 10, FY - 14 + yb), (cx + s * 10, fy), 4.2, 3.4), ell(cx + s * 10, fy, 5, 2.4, p=2.4))
        feet.append((cx + s * 10, fy))
    back = k(tube([(cx, FY - 20 + yb), (cx, FY - 34 + yb), (cx, hy + 10)], 13, 11))
    bc = solid(pic, jag(back | legs, (-1, 0), 3, 2, 31, only=lambda q: q[1] < FY - 10) , FUR)
    marks(pic, bc, FUR, 32)
    for f in feet:
        paw_paint(pic, bc, f[0], f[1], 4.6)
        pic.paint([q for q in k(ell(f[0], f[1] - 1, 2, 1)) if q in bc], PINK, 2)
    mane = jag(jag(k(tube([(cx, hy + 10), (cx, FY - 30 + yb), (cx, FY - 24 + yb)], 2.5, 1)), (-1, 0), 2, 3, 33), (1, 0), 2, 3, 34)
    solid(pic, mane, MANE2, drop=False)
    sway = math.sin(ph) * (5 if run else 2)                                 # the tail streams back toward us
    _tail(pic, (cx, FY - 22 + yb), (cx + sway, FY - 1 + yb), (cx + sway * 0.4, FY - 12 + yb), 4.5, 5.5, 35)
    return {'body': pic}


CHIBI['gloomhound'] = (gloomhound, (130, 110, 65, 104), [('idle', 8, 120), ('run', 6, 90), ('howl', 6, 110), ('attack', 8, 70)])


# ---------------------------------------------------------------------------
# A chibi giant: short legs, a chunky body, long heavy arms and a head set low between the shoulders. The rig
# gives the masks and the points the bosses decorate (the hands, the head, the chest).
# ---------------------------------------------------------------------------
def arm_points(view, s, cx, sh_y, tw, legtop, headtop, pose, side_x=0):
    """(shoulder, elbow, hand) for arm side s (-1 left/far, +1 right/near). pose: raise 0..1 (to overhead),
    reach 0..1 (forward: toward us facing down, ahead facing right, away facing up), slam 0..1 (both fists
    brought down to the ground in front)."""
    u, f, sl = pose.get('raise', [0, 0])[s > 0], pose.get('reach', [0, 0])[s > 0], pose.get('slam', 0)
    if view == 'right':
        sh = (cx + side_x + (3 if s > 0 else -2), sh_y)
        rest = (cx + side_x + (5 if s > 0 else -1), legtop + 2)
        up = (cx + side_x - 2, headtop - 6)
        fwd = (cx + side_x + tw + 16, sh_y + 4)
        ground = (cx + side_x + tw + 10, legtop + (legtop - sh_y) * 0.2 + 14)
    else:
        sh = (cx + s * (tw - 2), sh_y)
        rest = (cx + s * (tw + 4), legtop + 2)
        up = (cx + s * (tw - 4), headtop - 6)
        fwd = (cx + s * 7, sh_y + (10 if view == 'down' else -2))
        ground = (cx + s * 9, legtop + 14)
    hand = rest
    for tgt, w in ((up, u), (fwd, f), (ground, sl)):
        hand = (hand[0] + (tgt[0] - hand[0]) * w, hand[1] + (tgt[1] - hand[1]) * w)
    mid = ((sh[0] + hand[0]) / 2, (sh[1] + hand[1]) / 2)
    out = 5 if view != 'right' else 0
    el = (mid[0] + (s * out if view != 'right' else -3), mid[1] + (2 if u < 0.5 else -2))
    return sh, el, hand


def giant(pic, view, pose, g):
    """Draw a giant. g: cx, FY, tw (half torso width), th (torso height), leg (leg length), lw (leg radius),
    hr (head radius), arm (arm radius), fist (fist radius), skin, far (palettes), legs (False: a robe or smoke base
    drawn by `base`), base(pic, ...), deco_* callbacks. Returns the key points."""
    cx, FY = g['cx'], g['FY'] + pose.get('bob', 0)
    tw, th, leg = g['tw'], g['th'], g.get('leg', 10)
    step = pose.get('step', 0)
    legtop = round(FY - leg)
    ty = round(legtop - th / 2 + 4)
    sh_y = round(legtop - th + g.get('arm', 6) + 2)
    head_y = round(legtop - th - g['hr'] * g.get('neck', 0.35) + pose.get('nod', 0))
    headtop = round(head_y - g['hr'])
    P = dict(cx=cx, FY=FY, legtop=legtop, ty=ty, sh_y=sh_y, head_y=head_y, headtop=headtop)
    skin, far = g['skin'], g.get('far', g['skin'].darker(0.3))
    hx = cx + (g.get('face_dx', 5) if view == 'right' else 0)
    P['hx'] = hx
    arms = {}
    for s in (-1, 1):
        arms[s] = arm_points(view, s, cx, sh_y, tw, sh_y + g['hang'] if g.get('hang') else legtop, headtop, pose)
    P['arms'] = arms
    order = [-1] if view == 'right' else []
    if view == 'up' and pose.get('raise', [0, 0]) != [0, 0]:
        order = []
    def draw_arm(s, pal, behind=None):
        sh, el, hand = arms[s]
        isfar = pal is far
        if g.get('arm_pal'):
            pal = g['arm_pal'].darker(0.3) if isfar else g['arm_pal']
        fist = k(ell(hand[0], hand[1] + 1, g.get('fist', 7), g.get('fist', 7) * 0.9, p=2.4))
        m = k(tube([sh, el, hand], g.get('arm', 6), g.get('arm', 6) * 0.85))
        if not g.get('hand_pal'):
            m |= fist
        if g.get('arm_jag'):
            m = jag(m, *g['arm_jag'])
        if g.get('hand_pal') and isfar:
            solid(pic, fist, g['hand_pal'].darker(0.3))
        c = solid(pic, m, pal)
        if g.get('hand_pal') and not isfar:
            c.update(solid(pic, fist, g['hand_pal']))
        if g.get('deco_arm'):
            g['deco_arm'](pic, view, s, (sh, el, hand), c, pal)
        return c
    if view == 'right':
        draw_arm(-1, far)
    if g.get('back_deco'):
        g['back_deco'](pic, view, P)
    if g.get('legs', True):
        lm = set()
        for s in (-1, 1):
            if view == 'right':
                lx = cx + (s * 3) + step * s * 3
                pal = skin if s > 0 else far
                m = k(cap((cx + s, legtop - 2), (lx, FY - 3), g.get('lw', 6), g.get('lw', 6)), ell(lx + 2, FY - 2, g.get('lw', 6) + 2, 3, p=2.5))
                if s < 0:
                    solid(pic, m, far)
                else:
                    lm |= m
            else:
                lift = max(0, step * s) * 2
                m = k(cap((cx + s * tw * 0.5, legtop - 2), (cx + s * tw * 0.55, FY - 3 - lift), g.get('lw', 6), g.get('lw', 6)),
                      ell(cx + s * tw * 0.55, FY - 2 - lift, g.get('lw', 6) + 2, 3, p=2.5))
                lm |= m
    else:
        lm = set()
        if g.get('base'):
            g['base'](pic, view, P)
    torso = g['torso'](view, P) if g.get('torso') else k(ell(cx + (1 if view == 'right' else 0), ty, tw if view != 'right' else tw * 0.8, th / 2 + 2, p=g.get('p', 2.4)))
    whole = torso | lm
    if g.get('body_jag'):
        for jj in g['body_jag']:
            whole = jag(whole, *jj)
    cells = solid(pic, whole, skin)
    if lm:
        seam(pic, lm, whole, skin, cells, below=FY - 6)
    if g.get('foot_pal') and g.get('legs', True):
        for s in ((1,) if view == 'right' else (-1, 1)):
            if view == 'right':
                lx = cx + 3 + step * 3
                solid(pic, k(ell(lx + 3, FY - 2, g.get('lw', 6) + 2.5, 3.2, p=2.5)), g['foot_pal'])
            else:
                lift = max(0, step * s) * 2
                solid(pic, k(ell(cx + s * tw * 0.55, FY - 2 - lift, g.get('lw', 6) + 2.5, 3.2, p=2.5)), g['foot_pal'])
    P['torso'], P['cells'] = whole, cells
    if g.get('deco_body'):
        g['deco_body'](pic, view, P)
    hr = g['hr']
    head = g['head'](view, P) if g.get('head') else k(ell(hx, head_y, hr * (0.9 if view == 'right' else 1), hr * 0.9, p=2.3))
    head_first = view == 'up'
    if not head_first:
        for s in ([1] if view == 'right' else [-1, 1]):
            if view == 'up':
                continue
            draw_arm(s, skin)
    hc = solid(pic, head, g.get('head_pal', skin))
    P['head'], P['hcells'] = head, hc
    if g.get('deco_head'):
        g['deco_head'](pic, view, P)
    if view == 'up':
        for s in (-1, 1):
            draw_arm(s, skin)
    if g.get('deco_front'):
        g['deco_front'](pic, view, P)
    return P


# ---------------------------------------------------------------------------
# The Cinder Golem (Ch 9): a giant of black basalt with molten cracks, a small head sunk between boulder
# shoulders, huge fists. Idle (it breathes heat) and slam (both fists up, then down on the ground: sparks).
# ---------------------------------------------------------------------------
BASALT = Pal('#8C8494', '#686070', '#4C4656', '#36303E', '#221E2A', out='#120E16')
LAVA_C = [(255, 236, 160), (255, 184, 70), (255, 120, 40), (200, 70, 24)]


def _cracks(pic, pts, cells):
    """A molten crack along pts, only where it lies on cells: hot in the middle, a dark lip under it."""
    run = []
    for a, b in zip(pts, pts[1:]):
        run += line((round(a[0]), round(a[1])), (round(b[0]), round(b[1])))
    cols = {}
    for j, q in enumerate(run):
        if q in cells:
            cols[q] = LAVA_C[1] if j % 4 else LAVA_C[0]
            below = (q[0], q[1] + 1)
            if below in cells and below not in run:
                pic.shift([below], 1)
    pic.emit(cols, halo=LAVA_C[2])


def chunk(cx, cy, rx, ry, seed, cut=0.4):
    """An angular rock: a box with its corners cut off unevenly (an octagon), as a mask."""
    from lib.draw2d import _h
    c = [cut * (0.6 + 0.8 * _h(seed, j, 77)) for j in range(4)]
    m = min(rx, ry)
    pts = [(cx - rx + c[0] * m, cy - ry), (cx + rx - c[1] * m, cy - ry), (cx + rx, cy - ry + c[1] * m),
           (cx + rx, cy + ry - c[2] * m), (cx + rx - c[2] * m, cy + ry), (cx - rx + c[3] * m, cy + ry),
           (cx - rx, cy + ry - c[3] * m), (cx - rx, cy - ry + c[0] * m)]
    return k(poly(pts))


def crease(pic, cells, pal, a, b):
    """A chiselled crease across a rock: a dark line with a lit edge above it."""
    for q in line((round(a[0]), round(a[1])), (round(b[0]), round(b[1]))):
        if q in cells:
            pic.paint([q], pal, min(4, cells[q] + 2))
            up = (q[0], q[1] - 1)
            if up in cells:
                pic.paint([up], pal, max(0, cells[up] - 1))


def rocks(pic, parts, pal, creases=True):
    """Put angular rocks down back to front, each its own outlined shape. parts: [(cx, cy, rx, ry, seed)]."""
    from lib.draw2d import _h
    allc = {}
    for (cx, cy, rx, ry, sd) in parts:
        m = chunk(cx, cy, rx, ry, sd)
        c = solid(pic, m, pal)
        if creases and rx > 4 and ry > 4:
            a = (cx - rx * 0.6, cy - ry * (0.1 + 0.5 * _h(sd, 1, 5)))
            b = (cx + rx * 0.2, cy + ry * (0.2 + 0.4 * _h(sd, 2, 5)))
            crease(pic, c, pal, a, b)
        allc.update(c)
    return allc


def cinder_golem(view, anim, t, i):
    W, H, ox, FY = 130, 120, 65, 114
    pic = Pic(W, H)
    bob = round(math.sin(TAU * t))
    pose = {}
    if anim == 'slam':
        up = [0.3, 0.7, 1.0, 1.0, 0, 0, 0, 0][i]
        sl = [0, 0, 0, 0, 1.0, 1.0, 0.6, 0.2][i]
        pose.update({'raise': [up, up], 'slam': sl})
        bob = [0, -1, -2, -2, 2, 2, 1, 0][i]
    cx, fy = ox, FY + bob
    legtop, ty = fy - 12, fy - 32
    sh_y, hy = fy - 46, fy - 56
    far = BASALT.darker(0.3)
    arms = {s: arm_points(view, s, cx, sh_y, 18, legtop, hy - 8, pose) for s in (-1, 1)}
    if view == 'right':
        arms = {s: ((a[0][0], a[0][1]), a[1], (min(a[2][0], cx + 30), a[2][1])) for s, a in arms.items()}

    def arm(s, pal):
        sh, el, hand = arms[s]
        rocks(pic, [((sh[0] + el[0]) / 2, (sh[1] + el[1]) / 2, 6, 7, 10 + s), ((el[0] + hand[0]) / 2, (el[1] + hand[1]) / 2, 6, 6, 12 + s)], pal, creases=False)
        c = rocks(pic, [(hand[0], hand[1] + 2, 9, 8, 14 + s)], pal)
        for d in (-4, 0, 4):
            for y in range(round(hand[1] + 5), round(hand[1] + 9)):
                if (round(hand[0] + d), y) in c:
                    pic.paint([(round(hand[0] + d), y)], pal, 4)
        _cracks(pic, [((sh[0] + el[0]) / 2 - 1, (sh[1] + el[1]) / 2 - 3), ((sh[0] + el[0]) / 2 + 2, (sh[1] + el[1]) / 2 + 2)], c | {q: 1 for q in chunk((sh[0] + el[0]) / 2, (sh[1] + el[1]) / 2, 6, 7, 10 + s)})

    if view == 'right':
        arm(-1, far)
        rocks(pic, [(cx - 3, fy - 6, 6, 7, 20)], far, creases=False)
        rocks(pic, [(cx + 3, fy - 6, 7, 7, 21)], BASALT, creases=False)
        body = rocks(pic, [(cx - 2, ty + 6, 14, 11, 22), (cx + 1, ty - 8, 15, 12, 23), (cx + 4, sh_y + 1, 10, 7, 24)], BASALT)
        _cracks(pic, [(cx - 8, ty - 12), (cx - 3, ty - 4), (cx - 7, ty + 4), (cx - 2, ty + 12)], body)
        head = rocks(pic, [(cx + 8, hy + 2, 8, 7, 25)], BASALT, creases=False)
        pic.paint([(cx + 8 + d, hy - 1) for d in range(0, 9)], BASALT, 4)                 # the brow
        ember(pic, [[(cx + 12, hy + 1), (cx + 13, hy + 1), (cx + 14, hy + 2)]])
        pic.emit({(cx + 12 + d, hy + 6): LAVA_C[1] for d in range(0, 3)}, halo=LAVA_C[2])
        arm(1, BASALT)
    else:
        if view == 'up' and anim == 'slam':
            pass
        for s in (-1, 1):
            if view == 'down':
                continue
        rocks(pic, [(cx - 9, fy - 6, 7, 7, 20), (cx + 9, fy - 6, 7, 7, 21)], BASALT, creases=False)
        if view == 'up':
            head = rocks(pic, [(cx, hy + 2, 9, 7, 25)], BASALT, creases=False)
        body = rocks(pic, [(cx, ty + 7, 16, 10, 22), (cx, ty - 7, 18, 12, 23)], BASALT)
        sh = rocks(pic, [(cx - 17, sh_y + 2, 9, 8, 26), (cx + 17, sh_y + 2, 9, 8, 27)], BASALT)
        if view == 'down':
            _cracks(pic, [(cx - 3, ty - 14), (cx + 2, ty - 6), (cx - 2, ty + 2), (cx + 3, ty + 12)], body)
            heart = {(cx + dx, ty - 4 + dy) for dx in range(-2, 3) for dy in range(-2, 3) if abs(dx) + abs(dy) < 3}
            pic.emit({q: LAVA_C[0] if q == (cx, ty - 4) else LAVA_C[1] for q in heart}, halo=LAVA_C[2])
            head = rocks(pic, [(cx, hy + 3, 9, 7, 25)], BASALT, creases=False)
            pic.paint([(cx + d, hy) for d in range(-7, 8)], BASALT, 4)
            ember(pic, [[(cx - 5, hy + 2), (cx - 4, hy + 2), (cx - 3, hy + 3)], [(cx + 5, hy + 2), (cx + 4, hy + 2), (cx + 3, hy + 3)]])
            pic.emit({(cx + d, hy + 7): LAVA_C[1] for d in range(-2, 3)}, halo=LAVA_C[2])
        else:
            _cracks(pic, [(cx + 5, ty - 14), (cx, ty - 4), (cx + 4, ty + 10)], body)
            _cracks(pic, [(cx - 18, sh_y - 2), (cx - 14, sh_y + 4)], sh)
        for s in (-1, 1):
            arm(s, BASALT)
    if anim == 'slam' and i >= 4:
        r = [0, 0, 0, 0, 6, 12, 17, 21][i]
        sparks = {}
        for j in range(10):
            a = j / 10 * math.pi + 0.15
            sparks[(round(cx + (14 if view == 'right' else 0) + math.cos(a) * r * 1.6), round(fy - 2 - math.sin(a) * r * 0.6))] = LAVA_C[0] if j % 2 else LAVA_C[1]
        pic.emit(sparks, halo=LAVA_C[2])
    return {'body': pic}


CHIBI['cinder-golem'] = (cinder_golem, (130, 120, 65, 114), [('idle', 6, 140), ('slam', 8, 90)])


# ---------------------------------------------------------------------------
# The Avalanche Troll (Ch 6): a hulking shaggy troll gone to shadow, snow heaped on its shoulders and its
# nightcap, ice tusks. Idle, walk, throw (a snowball hefted overhead and hurled).
# ---------------------------------------------------------------------------
TROLLP = Pal('#8A7AB0', '#6A5A92', '#4E4272', '#362D52', '#221C36', out='#120E1E')
TROLL_FACE = Pal('#B0A4CC', '#9084B2', '#706494', '#524874', '#383052', out='#18132A')
SNOW = Pal('#FFFFFF', '#E4ECF8', '#BCCCE4', '#8EA2C4', '#64789C', out='#2C3448')
CAPP = Pal('#8AB4C8', '#6890AA', '#4C6E8A', '#36506A', '#24364A', out='#101C28')
ICE = Pal('#F4FCFF', '#C8ECFA', '#90CCEA', '#5C9CC8', '#3A6C98', out='#18304A')


def avalanche_troll(view, anim, t, i):
    W, H, ox, FY = 130, 120, 65, 114
    pic = Pic(W, H)
    pose = {'bob': round(math.sin(TAU * t))}
    ball = None
    if anim == 'walk':
        pose['step'] = math.sin(TAU * t)
        pose['bob'] = -round(abs(math.sin(TAU * t)) * 2)
    if anim == 'throw':
        up = [0.2, 0.6, 1.0, 1.0, 0.4, 0, 0, 0][i]
        f = [0, 0, 0, 0, 0.8, 1.0, 0.6, 0.2][i]
        pose.update({'raise': [0, up], 'reach': [0, f]})
        ball = i < 5

    def head(view, P):
        hx, hy = P['hx'], P['head_y']
        if view == 'right':
            return k(ell(hx + 2, hy, 11, 10, p=2.3), ell(hx + 10, hy + 3, 5, 4))
        return k(ell(hx, hy, 12, 10.5, p=2.3))

    def deco_head(pic, view, P):
        hx, hy, hc = P['hx'], P['head_y'], P['hcells']
        side = 1 if view == 'right' else -1
        y0 = hy - 7
        tip = (hx - side * 18, hy + 2) if view != 'up' else (hx + 16, hy + 2)
        y0 = hy - 5
        cap_m = k(ell(hx, y0 - 3, 12, 5.5, p=2.2), tube(bez((hx, y0 - 6), (hx - side * 8, y0 - 16), (hx - side * 20, y0 + 4), 10), 6, 2.5))
        cc = solid(pic, cap_m, CAPP)
        for q in cc:                                                   # knitted rows
            if q[1] % 3 == 0:
                pic.paint([q], CAPP, min(4, cc[q] + 1))
        rim = k(cap((hx - 12, y0), (hx + 12, y0), 3, 3))
        rc = solid(pic, rim, CAPP.lighter(0.1), 0.1, drop=False)
        for q in rc:
            if q[0] % 2 == 0:
                pic.paint([q], CAPP, min(4, rc[q] + 1))
        solid(pic, jag(k(ell(hx - 4, y0 - 10, 6, 2.5)), (0, -1), 2, 1, 33), SNOW, 0.3, drop=False)   # snow on the cap
        if view == 'up':
            return
        fx = hx + (6 if view == 'right' else 0)
        face = k(ell(fx, hy + 3, 7 if view == 'right' else 9, 6))
        solid(pic, {q for q in face if q in hc}, TROLL_FACE, 0.1, drop=False, outline=False)
        if view == 'down':
            pic.paint([(hx + d, hy - 1 + (abs(d) > 4)) for d in range(-7, 8) if abs(d) > 1], TROLLP, 4)
            ember(pic, [[(hx - 5, hy + 1), (hx - 4, hy + 1), (hx - 3, hy + 2)], [(hx + 5, hy + 1), (hx + 4, hy + 1), (hx + 3, hy + 2)]])
            solid(pic, k(ell(hx, hy + 4, 3, 2.5)), TROLL_FACE, 0.3, drop=False)                         # a big nose
            pic.paint([(hx + d, hy + 8) for d in range(-4, 5)], TROLL_FACE, 4)
            for s in (-1, 1):
                solid(pic, k(poly([(hx + s * 4, hy + 8), (hx + s * 6, hy + 8), (hx + s * 6, hy + 2)])), ICE, 0.3, drop=False)
        else:
            pic.paint([(hx + d, hy - 1) for d in range(3, 12)], TROLLP, 4)
            ember(pic, [[(hx + 9, hy + 1), (hx + 10, hy + 1), (hx + 11, hy + 2)]])
            solid(pic, k(ell(hx + 15, hy + 4, 3, 2.5)), TROLL_FACE, 0.3, drop=False)
            pic.paint([(hx + d, hy + 8) for d in range(8, 15)], TROLL_FACE, 4)
            solid(pic, k(poly([(hx + 12, hy + 8), (hx + 14, hy + 8), (hx + 14, hy + 1)])), ICE, 0.3, drop=False)

    def deco_body(pic, view, P):
        cx, sh_y = P['cx'], P['sh_y']
        for s in ((-1, 1) if view != 'right' else (1,)):              # snow heaped on the shoulders
            x = cx + s * 16 if view != 'right' else cx + 2
            drift = jag(k(ell(x, sh_y - 8, 11, 5.5)), (0, 1), 2, 2, 40 + s)
            solid(pic, drift, SNOW, 0.2)
        if view == 'down':                                             # a paler shaggy belly
            belly = jag(k(ell(cx, P['ty'] + 4, 10, 10)), (0, 1), 2, 2, 42)
            solid(pic, {q for q in belly if q in P['torso'] or q[1] > P['ty'] + 10}, TROLL_FACE, 0.0, drop=False)

    def deco_arm(pic, view, s, pts, c, pal):
        sh, el, hand = pts
        for d in (-3, 0, 3):
            q = (round(hand[0] + d), round(hand[1] + 6))
            if q in c:
                pic.paint([q, (q[0], q[1] - 1)], pal, 4)

    def deco_front(pic, view, P):
        if ball:
            hand = P['arms'][1][2]
            if view == 'up' and pose.get('raise', [0, 0])[1] < 0.5:
                return
            solid(pic, jag(k(ell(hand[0], hand[1] - 9, 8, 7)), (0, -1), 2, 1, 50), SNOW, 0.2)
        elif anim == 'throw' and i in (5, 6) and view != 'up':
            d = (i - 4) * 16
            x, y = (P['cx'] + 34 + d, P['sh_y'] - 4) if view == 'right' else (P['cx'] + 6, P['sh_y'] + 10 + d // 2)
            solid(pic, jag(k(ell(x, y, 7 - (i - 5) * 2, 6 - (i - 5) * 2)), (0, -1), 2, 1, 51), SNOW, 0.2)

    g = dict(cx=ox, FY=FY, tw=19, th=30, leg=15, lw=7, hr=12, arm=7, fist=7, skin=TROLLP, neck=0.2, head=head,
             hand_pal=TROLL_FACE, foot_pal=TROLL_FACE,
             deco_head=deco_head, deco_body=deco_body, deco_arm=deco_arm, deco_front=deco_front, face_dx=4,
             body_jag=[((-1, 0), 3, 2, 44), ((1, 0), 3, 2, 45)], arm_jag=((0, 1), 3, 2, 46))
    giant(pic, view, pose, g)
    return {'body': pic}


CHIBI['avalanche-troll'] = (avalanche_troll, (130, 120, 65, 114), [('idle', 6, 160), ('walk', 8, 130), ('throw', 8, 90)])


# ---------------------------------------------------------------------------
# The Thornwall Sentinel (Ch 4): a guardian built of wall stones and woven thorn vines, black rot in the
# mortar, a bramble head crowned with thorns. Idle, attack (one vine arm lashes), slam (both come down).
# ---------------------------------------------------------------------------
STONE = Pal('#C8BCA8', '#A49884', '#807462', '#5C5244', '#3C342A', out='#1C1812')
VINE = Pal('#86B04C', '#62903A', '#46702C', '#30501E', '#1E3412', out='#0C1808')
BRAMBLE = Pal('#6C8A44', '#4E6C32', '#384E24', '#263618', '#18220E', out='#0A1006')
ROT = (48, 30, 58)


def courses(pic, cells, pal, x0, y0, row=6, brick=11, seed=0):
    """Wall stones: mortar every `row` px, joints staggered by course, each stone a little lighter or darker."""
    from lib.draw2d import _h
    for q, b in cells.items():
        x, y = q
        r = (y - y0) // row
        off = (r % 2) * (brick // 2)
        if (y - y0) % row == 0 or (x - x0 + off) % brick == 0:
            pic.paint([q], pal, min(4, b + 2))
        else:
            sh = int(_h((x - x0 + off) // brick, r, seed) * 3) - 1
            if (x - x0 + off) % brick == 1 or (y - y0) % row == 1:
                sh -= 1                                                       # the lit edge of each stone
            pic.paint([q], pal, max(0, min(4, b + sh)))


def thorny(pic, path, r, pal, seed, every=7, behind=None):
    """A vine along path with little thorns along it."""
    from lib.draw2d import _h
    m = k(tube(path, r, r * 0.8))
    for j, (a, b) in enumerate(zip(path, path[1:])):
        if j % 2 == 0:
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            s = 1 if _h(j, seed, 3) > 0.5 else -1
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy) or 1
            nx, ny = -dy / L * s, dx / L * s
            m |= k(poly([(mx - dx / L * 1.5 + nx * r * 0.7, my - dy / L * 1.5 + ny * r * 0.7), (mx + dx / L * 1.5 + nx * r * 0.7, my + dy / L * 1.5 + ny * r * 0.7),
                         (mx + nx * (r + 3.5), my + ny * (r + 3.5))]))
    if behind:
        m = {q for q in m if q not in behind}
    return solid(pic, m, pal)


def thornwall(view, anim, t, i):
    W, H, ox, FY = 130, 124, 65, 118
    pic = Pic(W, H)
    pose = {'bob': round(math.sin(TAU * t))}
    if anim == 'attack':
        f = [0.2, 0.5, 1.0, 1.0, 0.7, 0.3, 0.1, 0][i]
        pose['reach'] = [0, f]
        pose['raise'] = [0, [0.4, 0.6, 0, 0, 0, 0, 0, 0][i]]
    if anim == 'slam':
        up = [0.3, 0.7, 1.0, 1.0, 0, 0, 0, 0][i]
        sl = [0, 0, 0, 0, 1.0, 1.0, 0.6, 0.2][i]
        pose.update({'raise': [up, up], 'slam': sl, 'bob': [0, -1, -2, -2, 2, 2, 1, 0][i]})

    def torso(view, P):
        cx, ty = P['cx'], P['ty']
        w = 14 if view == 'right' else 19
        return k(ell(cx, ty, w, 21, p=4.0))

    def deco_body(pic, view, P):
        cx, ty, c = P['cx'], P['ty'], P['cells']
        body = {q: b for q, b in c.items() if q in P['torso'] and q[1] < P['legtop'] + 2}
        courses(pic, body, STONE, cx - 30, ty - 22, seed=3)
        for q in body:                                                        # rot seeping from the mortar
            if (q[0] * 7 + q[1] * 3) % 23 == 0 and q[1] > ty:
                pic.px[q] = (None, ROT)
        w = 14 if view == 'right' else 19
        thorny(pic, bez((cx - w - 2, ty - 14), (cx, ty - 2), (cx + w + 2, ty - 18), 10), 2.6, VINE, 5)
        thorny(pic, bez((cx - w - 2, ty + 10), (cx + 2, ty + 2), (cx + w + 2, ty + 14), 10), 2.6, VINE, 6)

    def head(view, P):
        hx, hy = P['hx'], P['head_y']
        return jag(jag(k(ell(hx, hy, 11, 10)), (0, -1), 2, 4, 60), (-1, 0), 2, 3, 61) | jag(k(ell(hx, hy, 11, 10)), (1, 0), 2, 3, 62)

    def deco_head(pic, view, P):
        hx, hy = P['hx'], P['head_y']
        for j in range(5):                                                    # the thorn crown
            a = math.pi * (1.1 + j * 0.2)
            x, y = hx + math.cos(a) * 10, hy + math.sin(a) * 9
            solid(pic, k(poly([(x - 2, y + 2), (x + 2, y + 2), (x + math.cos(a) * 7, y + math.sin(a) * 7)])), STONE.darker(0.2), 0.2, drop=False)
        if view == 'up':
            return
        ex = hx + (4 if view == 'right' else 0)
        pic.put(k(ell(ex, hy + 2, 7 if view != 'right' else 5, 4)) and {q: 4 for q in k(ell(ex, hy + 2, 7 if view != 'right' else 5, 4))}, BRAMBLE, outline=False, drop=False)
        if view == 'down':
            ember(pic, [[(hx - 4, hy + 1), (hx - 3, hy + 1), (hx - 2, hy + 2)], [(hx + 4, hy + 1), (hx + 3, hy + 1), (hx + 2, hy + 2)]])
        else:
            ember(pic, [[(hx + 6, hy + 1), (hx + 7, hy + 1), (hx + 8, hy + 2)]])

    def deco_arm(pic, view, s, pts, c, pal):
        sh, el, hand = pts
        for j in range(3):                                                    # bramble claws
            a = math.atan2(hand[1] - el[1], hand[0] - el[0]) + (j - 1) * 0.5
            solid(pic, k(poly([(hand[0] - 2, hand[1]), (hand[0] + 2, hand[1]), (hand[0] + math.cos(a) * 11, hand[1] + math.sin(a) * 11)])), STONE.darker(0.2), 0.1, drop=False)

    g = dict(cx=ox, FY=FY, tw=19, th=42, leg=12, lw=7, hr=10, arm=5, fist=5, skin=STONE, neck=0.2, torso=torso, arm_pal=VINE,
             arm_jag=((0, -1), 3, 2, 63),
             head=head, head_pal=BRAMBLE, deco_body=deco_body, deco_head=deco_head, deco_arm=deco_arm, face_dx=3)
    # the arms are vines, not stone
    P = giant(pic, view, pose, dict(g, skin=STONE))
    return {'body': pic}


CHIBI['thornwall'] = (thornwall, (130, 124, 65, 118), [('idle', 8, 140), ('attack', 8, 80), ('slam', 8, 85)])


def cloud(mask, r=3, every=5, seed=0, sides=((0, -1), (-1, 0), (1, 0))):
    """Smoke: round puffs bulging out of the silhouette's edge."""
    from lib.draw2d import _h
    add = set()
    edge = [q for q in mask if any((q[0] + dx, q[1] + dy) not in mask for dx, dy in sides)]
    for (x, y) in edge:
        if (x * 3 + y * 5) % every == 0 and _h(x, y, seed) > 0.35:
            rr = r * (0.7 + 0.6 * _h(x, y, seed + 1))
            add |= k(ell(x, y, rr, rr))
    return mask | add


SMOKEP = Pal('#7C6CA8', '#5E4F8A', '#45386C', '#2F264E', '#1E1834', out='#0E0A1A')
SMOKE_FAR = SMOKEP.darker(0.3)
VOIDFACE = Pal('#2A2238', '#1E182A', '#16121F', '#0E0B15', '#08060C', out='#050308')


def swirl(pic, cells, pal, cx, cy, r, a0=0.0, span=4.2):
    """A smoke curl: a lighter arc (a highlight) with a darker one inside it."""
    for j in range(int(r * span * 1.4)):
        a = a0 + j / (r * 1.4)
        rr = r * (1 - j / (r * span * 1.4) * 0.5)
        q = (round(cx + math.cos(a) * rr), round(cy + math.sin(a) * rr * 0.8))
        if q in cells:
            pic.paint([q], pal, max(0, cells[q] - 1))
        q2 = (q[0], q[1] + 1)
        if q2 in cells:
            pic.paint([q2], pal, min(4, cells[q2] + 1))


def _ring(pic, cx, cy, r, col=(170, 150, 230)):
    pts = {}
    for j in range(28):
        a = j / 28 * TAU
        pts[(round(cx + math.cos(a) * r * 1.6), round(cy + math.sin(a) * r * 0.5))] = col
    pic.emit(pts, halo=col)


# ---------------------------------------------------------------------------
# The Colossus of the Long Night (Ch 24): the biggest shadow, a giant of smoke rising off a pool of it, an
# ember heart burning in a rift in its chest. Idle and attack (both fists up, then a slam: a ring of smoke).
# ---------------------------------------------------------------------------
def colossus(view, anim, t, i):
    W, H, ox, FY = 150, 140, 75, 134
    pic = Pic(W, H)
    pose = {'bob': round(math.sin(TAU * t) * 1.5)}
    if anim == 'attack':
        up = [0.3, 0.7, 1.0, 1.0, 0, 0, 0, 0][i]
        sl = [0, 0, 0, 0, 1.0, 1.0, 0.6, 0.2][i]
        pose.update({'raise': [up, up], 'slam': sl, 'bob': [0, -1, -2, -2, 2, 2, 1, 0][i]})

    def base(pic, view, P):
        cx = P['cx']
        pool = cloud(k(ell(cx, FY - 6, 32, 7)), 4, 4, 70, sides=((0, -1), (-1, 0), (1, 0)))
        solid(pic, pool, SMOKE_FAR, 0.0)

    def torso(view, P):
        cx, ty = P['cx'], P['ty']
        w = 17 if view == 'right' else 23
        m = k(ell(cx, ty - 4, w, 24, p=2.4), ell(cx, P['legtop'] - 2, w * 0.7, 12))
        return cloud(m, 4, 5, 71)

    def deco_body(pic, view, P):
        cx, ty = P['cx'], P['ty']
        c = P['cells']
        for (sx, sy, r, a) in ((-12, 10, 6, 3.6), (12, -14, 5, 0.4), (-6, -20, 4, 2.0), (10, 16, 5, 4.4)):
            swirl(pic, c, SMOKEP, cx + sx * (0.6 if view == 'right' else 1), ty + sy, r, a + t * 2)
        if view == 'up':
            return
        x = cx + (8 if view == 'right' else 0)
        rift = k(poly([(x - 2, ty - 16), (x + 3, ty - 9), (x + 1, ty - 2), (x + 4, ty + 6), (x - 1, ty + 4), (x - 3, ty - 4)]))
        pic.put({q: 4 for q in rift}, VOIDFACE, drop=False)
        heart = {(x + dx, ty - 6 + dy) for dx in range(-3, 4) for dy in range(-3, 4) if abs(dx) + abs(dy) < 4}
        pic.emit({q: LAVA_C[0] if abs(q[0] - x) + abs(q[1] - ty + 6) < 2 else LAVA_C[1] if abs(q[0] - x) + abs(q[1] - ty + 6) < 3 else LAVA_C[2] for q in heart}, halo=LAVA_C[2])

    def head(view, P):
        hx, hy = P['hx'], P['head_y']
        return cloud(k(ell(hx, hy, 11, 10)), 3, 4, 72, sides=((0, -1),))

    def deco_head(pic, view, P):
        hx, hy = P['hx'], P['head_y']
        if view == 'up':
            return
        fx = hx + (4 if view == 'right' else 0)
        pic.put({q: 2 for q in k(ell(fx, hy + 2, 7 if view != 'right' else 5, 6))}, VOIDFACE, drop=False)
        if view == 'down':
            ember(pic, [[(hx - 4, hy + 1), (hx - 3, hy + 1), (hx - 2, hy + 2)], [(hx + 4, hy + 1), (hx + 3, hy + 1), (hx + 2, hy + 2)]])
        else:
            ember(pic, [[(hx + 6, hy + 1), (hx + 7, hy + 1), (hx + 8, hy + 2)]])

    def deco_front(pic, view, P):
        for j in range(3):                                                 # smoke rising off its shoulders
            q = (t + j / 3) % 1
            x = P['cx'] + (-22 + j * 20) * (0.6 if view == 'right' else 1)
            solid(pic, k(ell(x, P['sh_y'] - 12 - q * 26, 4 * (1 - q) + 1.5, 4 * (1 - q) + 1.5)), SMOKEP, 0.1, drop=False)
        if anim == 'attack' and i >= 4:
            _ring(pic, P['cx'] + (16 if view == 'right' else 0), FY - 4, [0, 0, 0, 0, 8, 14, 19, 23][i])

    g = dict(cx=ox, FY=FY, tw=23, th=54, leg=14, hr=11, arm=8, fist=9, skin=SMOKEP, neck=0.1, legs=False, base=base,
             torso=torso, head=head, deco_body=deco_body, deco_head=deco_head, deco_front=deco_front,
             arm_jag=((0, -1), 3, 2, 73), face_dx=3)
    giant(pic, view, pose, g)
    return {'body': pic}


CHIBI['colossus'] = (colossus, (150, 140, 75, 134), [('idle', 8, 150), ('attack', 8, 90)])


# ---------------------------------------------------------------------------
# The Echo of the Last Night (Ch 18): a vast hooded shadow risen in the council hall, the six symbols of the
# Keepers carved glowing on its breast. Idle and attack (one sleeve sweeps across).
# ---------------------------------------------------------------------------
ROBE = Pal('#7C8CB8', '#5C6A98', '#434E78', '#2E3656', '#1D2238', out='#0C0F1C')
GLYPHS = [((255, 224, 138), ['.#.', '###', '.#.']), ((138, 224, 122), ['.#.', '##.', '.#.']), ((106, 224, 224), ['#.#', '.#.', '#.#']),
          ((168, 216, 255), ['.#.', '#.#', '.#.']), ((255, 154, 74), ['.#.', '###', '###']), ((232, 240, 255), ['###', '#.#', '###'])]


def _glyph(pic, x, y, j):
    """One of the six symbols, carved and glowing: each stroke 2 px, a pale core."""
    col, rows = GLYPHS[j]
    core = tuple(min(255, int(v * 0.5 + 128)) for v in col)
    cells = {}
    for r, row in enumerate(rows):
        for cc, ch in enumerate(row):
            if ch == '#':
                for a in (0, 1):
                    for b in (0, 1):
                        cells[(x + cc * 2 + a, y + r * 2 + b)] = core if a == b == 0 else col
    pic.emit(cells, halo=col)


def echo(view, anim, t, i):
    W, H, ox, FY = 140, 140, 70, 134
    pic = Pic(W, H)
    pose = {'bob': round(math.sin(TAU * t) * 2) - 2}
    if anim == 'attack':
        f = [0.3, 0.7, 1.0, 1.0, 0.7, 0.4, 0.15, 0][i]
        pose.update({'reach': [0, f], 'raise': [0, [0.3, 0.5, 0, 0, 0, 0, 0, 0][i]]})

    def base(pic, view, P):
        pass

    def torso(view, P):
        cx, top = P['cx'], P['sh_y'] - 8
        w = 14 if view == 'right' else 18
        robe = k(poly([(cx - w, top), (cx + w, top), (cx + w + 12, FY - 4), (cx - w - 12, FY - 4)]), ell(cx, top + 2, w, 8))
        return cloud(robe, 3, 5, 80, sides=((0, 1),))

    def deco_body(pic, view, P):
        cx, c = P['cx'], P['cells']
        for x in range(-24, 25, 8):                                         # folds
            for y in range(round(P['sh_y'] + 14), FY - 4):
                q = (cx + x + (y - P['sh_y']) * x // 60, y)
                if q in c and (y + x) % 9 < 6:
                    pic.paint([q], ROBE, min(4, c[q] + 1))
        if view == 'down':
            for j in range(6):
                a = math.radians(-62 + j * 25)
                gx, gy = round(cx - 2 + math.sin(a) * 13), round(P['sh_y'] + 4 + (1 - math.cos(a)) * 14)
                _glyph(pic, gx - 2, gy, j)
        elif view == 'right':
            for j in range(3, 6):
                a = math.radians(-62 + j * 25)
                gx, gy = round(cx + 4 + math.sin(a) * 9), round(P['sh_y'] + 8 + (1 - math.cos(a)) * 12)
                _glyph(pic, gx, gy, j)

    def head(view, P):
        hx, hy = P['hx'], P['head_y']
        tipx = hx - (12 if view == 'right' else 0)
        return k(ell(hx, hy, 12, 11), poly([(hx - 9, hy - 6), (hx + 9, hy - 6), (tipx, hy - 22)]))

    def deco_head(pic, view, P):
        hx, hy = P['hx'], P['head_y']
        if view == 'up':
            return
        fx = hx + (5 if view == 'right' else 0)
        pic.put({q: 2 for q in k(ell(fx, hy + 2, 7 if view != 'right' else 4.5, 7))}, VOIDFACE, drop=False)
        if view == 'down':
            ember(pic, [[(hx - 4, hy + 1), (hx - 3, hy + 1), (hx - 2, hy + 2)], [(hx + 4, hy + 1), (hx + 3, hy + 1), (hx + 2, hy + 2)]])
        else:
            ember(pic, [[(hx + 6, hy + 1), (hx + 7, hy + 1), (hx + 8, hy + 2)]])

    def deco_arm(pic, view, s, pts, c, pal):
        sh, el, hand = pts
        for j in (-1, 0, 1):                                                 # smoky fingers
            solid(pic, k(cap((hand[0] + j * 3, hand[1] + 4), (hand[0] + j * 4, hand[1] + 10), 1.6, 0.8)), pal, 0.0, drop=False)

    g = dict(cx=ox, FY=FY, tw=18, th=60, leg=8, hr=12, arm=7, fist=7, skin=ROBE, neck=0.1, legs=False, base=base, hang=28,
             torso=torso, head=head, deco_body=deco_body, deco_head=deco_head, deco_arm=deco_arm, face_dx=3)
    giant(pic, view, pose, g)
    return {'body': pic}


CHIBI['echo'] = (echo, (140, 140, 70, 134), [('idle', 8, 140), ('attack', 8, 80)])


# ---------------------------------------------------------------------------
# The Codex Guardian (Ch 20): a giant of ink in the Book's grey-violet, an open book for a chest, a pale face
# hooded in ink with violet eyes; it floats, ink dripping off its hem in points, loose pages circling it.
# Idle and attack (both arms thrown forward, the pages flung out).
# ---------------------------------------------------------------------------
INKP = Pal('#7A6E94', '#5A5074', '#403856', '#2A243A', '#1A1626', out='#0A0810')
BOOKP = Pal('#7A6898', '#5A4A76', '#423658', '#2C243C', '#1A1524', out='#0A0810')
PAGEP = Pal('#FFF8EA', '#ECE4D0', '#C8BEA4', '#9A9078', '#6A6250', out='#2E2A20')
FACEP = Pal('#E8DEF4', '#C4B8D8', '#A094BA', '#7A6E96', '#564C70', out='#221C30')
VIOLET = (200, 160, 255)


def page(pic, x, y, a, s=1.0):
    ca, sa = math.cos(a), math.sin(a)
    w, h = 3.5 * s, 4.5 * s
    pts = [(x + ca * dx - sa * dy, y + sa * dx + ca * dy) for dx, dy in ((-w, -h), (w, -h), (w, h), (-w, h))]
    c = solid(pic, k(poly(pts)), PAGEP, 0.3)
    for q in c:
        if (q[1] - round(y)) % 2 == 0 and abs(q[0] - x) < w - 1:
            pic.paint([q], PAGEP, 3)


def codex(view, anim, t, i):
    W, H, ox, FY = 140, 130, 70, 124
    pic = Pic(W, H)
    throw = [0.3, 0.7, 1.0, 1.0, 0.7, 0.4, 0.15, 0][i] if anim == 'attack' else 0.0
    pose = {'bob': round(math.sin(TAU * t) * 2) - 6, 'reach': [throw, throw]}
    orbit = []
    for j in range(6):
        a = j / 6 * TAU + t * TAU / 3
        r = 42 + throw * 14
        orbit.append((math.sin(a) > 0, ox + math.cos(a) * r, FY - 50 + math.sin(a) * 10 + 4 * math.sin(a * 2 + t * TAU), a))
    for front, x, y, a in orbit:
        if not front:
            page(pic, x, y, a * 0.5, 0.9)

    def base(pic, view, P):
        cx = P['cx']
        for j in range(5):                                                  # ink dripping in points
            x = cx + (j - 2) * 8 * (0.7 if view == 'right' else 1)
            L = 10 + (j % 2) * 6 + round(math.sin(TAU * t + j) * 2)
            solid(pic, k(poly([(x - 4, P['legtop'] - 6), (x + 4, P['legtop'] - 6), (x, P['legtop'] + L)])), INKP)

    def torso(view, P):
        cx, ty = P['cx'], P['ty']
        w = 15 if view == 'right' else 19
        return k(ell(cx, ty, w, 22, p=2.3, taper=0.25))

    def deco_body(pic, view, P):
        cx, ty = P['cx'], P['ty']
        if view == 'down':                                                  # the open book
            for s in (-1, 1):
                solid(pic, k(poly([(cx, ty - 12), (cx + s * 15, ty - 14 - throw * 3), (cx + s * 15, ty + 8 - throw * 3), (cx, ty + 10)])), BOOKP)
                c = solid(pic, k(poly([(cx, ty - 10), (cx + s * 13, ty - 12 - throw * 3), (cx + s * 13, ty + 6 - throw * 3), (cx, ty + 8)])), PAGEP, 0.2, drop=False)
                for q in c:
                    if (q[1] - ty) % 3 == 0 and 2 < abs(q[0] - cx) < 12:
                        pic.paint([q], PAGEP, 3)
                pic.emit({(cx + s * d, ty - 1 - d // 7): VIOLET for d in range(3, 11) if d % 3}, halo=VIOLET)
            solid(pic, k(cap((cx, ty - 12), (cx, ty + 10), 1.2, 1.2)), BOOKP, drop=False)
        elif view == 'right':
            solid(pic, k(poly([(cx + 10, ty - 12), (cx + 17, ty - 11), (cx + 17, ty + 9), (cx + 10, ty + 10)])), BOOKP)
            solid(pic, k(poly([(cx + 12, ty - 10), (cx + 16, ty - 9), (cx + 16, ty + 7), (cx + 12, ty + 8)])), PAGEP, 0.2, drop=False)

    def head(view, P):
        hx, hy = P['hx'], P['head_y']
        return k(ell(hx, hy, 12, 11), poly([(hx - 9, hy - 6), (hx + 9, hy - 6), (hx - (8 if view == 'right' else 0), hy - 17)]))

    def deco_head(pic, view, P):
        hx, hy = P['hx'], P['head_y']
        if view == 'up':
            return
        fx = hx + (6 if view == 'right' else 0)
        fc = solid(pic, k(ell(fx, hy + 2, 7 if view != 'right' else 5, 7.5)), FACEP, 0.2, drop=False)
        if view == 'down':
            for s in (-1, 1):
                pic.paint([(hx + s * 3 + d, hy) for d in (-1, 0, 1)], FACEP, 4)
                pic.emit({(hx + s * 3, hy + 1): (236, 210, 255), (hx + s * 3 - s, hy + 1): (150, 90, 240)}, halo=(150, 90, 240))
            pic.paint([(hx + d, hy + 6) for d in (-1, 0, 1)], FACEP, 3)
        else:
            pic.paint([(fx + 1 + d, hy) for d in (0, 1, 2)], FACEP, 4)
            pic.emit({(fx + 3, hy + 1): (236, 210, 255), (fx + 2, hy + 1): (150, 90, 240)}, halo=(150, 90, 240))

    def deco_arm(pic, view, s, pts, c, pal):
        sh, el, hand = pts
        for j in (-1, 0, 1):
            solid(pic, k(cap((hand[0] + j * 3, hand[1] + 3), (hand[0] + j * 4, hand[1] + 9), 1.5, 0.7)), pal, 0.0, drop=False)

    g = dict(cx=ox, FY=FY, tw=19, th=44, leg=16, hr=12, arm=6, fist=6, skin=INKP, neck=0.15, legs=False, base=base, hang=26,
             torso=torso, head=head, deco_body=deco_body, deco_head=deco_head, deco_arm=deco_arm, face_dx=3)
    giant(pic, view, pose, g)
    for front, x, y, a in orbit:
        if front:
            page(pic, x, y, a * 0.5, 1.0)
    return {'body': pic}


CHIBI['codex'] = (codex, (140, 130, 70, 124), [('idle', 8, 120), ('attack', 8, 80)])


# ---------------------------------------------------------------------------
# The Thornmother (Ch 2): a towering tangle of black thorns twisting up out of the ground, a crown of thorns
# swept back round a pale and sorrowful face, amber sparks among the thorns. Idle, lash (her right arm whips
# out), slam (both come down), weep (tears of sap) and cleansed: Old Mother Oak, the tree she was.
# ---------------------------------------------------------------------------
THORNP = Pal('#8A7AA4', '#665784', '#4A3E64', '#322A46', '#1F1A2E', out='#0E0B16')
THORN_DK = THORNP.darker(0.3)
SORROW = Pal('#F2EAF8', '#D4C8E4', '#B0A2C8', '#8A7CA6', '#665A80', out='#2A2238')
AMBER = (255, 184, 80)
OAKBARK = Pal('#B08C5C', '#8E6E46', '#6C5034', '#4C3824', '#302216', out='#140E08')
OAKLEAF = Pal('#A6CE62', '#7EAE46', '#5A8A32', '#3E6422', '#284216', out='#102008')
OAKFACE = Pal('#F4DCB0', '#D8B888', '#B49466', '#8C6E4A', '#644C32', out='#2A1C10')


def mother_oak(view, t, i):
    W, H, ox, FY = 140, 140, 70, 134
    pic = Pic(W, H)
    cx = ox
    sway = round(math.sin(TAU * t) * 1.5)
    roots = set()
    for j in range(5):
        a = j / 4 * math.pi
        roots |= k(tube(bez((cx, FY - 8), (cx + math.cos(a) * 14, FY - 4), (cx + math.cos(a) * 24, FY - 1 + abs(math.sin(a)) * 2), 6), 5, 2))
    trunk = k(tube([(cx, FY - 4), (cx - 1, FY - 34), (cx + 1, FY - 58)], 13, 9))
    boughs = k(tube(bez((cx - 4, FY - 52), (cx - 16, FY - 60), (cx - 24 + sway, FY - 74), 6), 5, 3),
               tube(bez((cx + 4, FY - 52), (cx + 16, FY - 62), (cx + 24 + sway, FY - 76), 6), 5, 3))
    bc = solid(pic, roots | trunk | boughs, OAKBARK)
    for q in bc:                                                           # bark grooves
        if q[0] % 5 == 0 and (q[1] // 3) % 3 and q in trunk:
            pic.paint([q], OAKBARK, min(4, bc[q] + 1))
    canopy = k(*[ell(cx + x + sway * (-y // 40), FY + y, r, r * 0.82) for x, y, r in ((0, -92, 26), (-26, -78, 17), (26, -80, 17), (-14, -106, 16), (14, -106, 16))])
    canopy = cloud(canopy, 4, 4, 90, sides=((0, -1), (-1, 0), (1, 0), (0, 1)))
    lc = solid(pic, canopy, OAKLEAF)
    from lib.draw2d import _h
    for q in lc:                                                           # leaf clusters
        if _h(q[0] // 4, q[1] // 3, 91) > 0.7 and lc[q] < 3:
            pic.paint([q], OAKLEAF, max(0, lc[q] - 1))
        elif _h(q[0] // 3, q[1] // 4, 92) > 0.8:
            pic.paint([q], OAKLEAF, min(4, lc[q] + 1))
    if view != 'up':
        fx = cx + (6 if view == 'right' else 0)
        solid(pic, k(ell(fx, FY - 34, 7, 9)), OAKFACE, 0.2, drop=False)
        for s in ((-1, 1) if view == 'down' else (1,)):
            ex = fx + s * 3 + (1 if view == 'right' else 0)
            pic.paint([(ex - 1, FY - 36), (ex, FY - 35), (ex + 1, FY - 36)], OAKFACE, 4)        # eyes closed, smiling
        pic.paint([(fx - 2, FY - 30), (fx - 1, FY - 29), (fx, FY - 29), (fx + 1, FY - 29), (fx + 2, FY - 30)], OAKFACE, 4)
    sparks = {}
    for j in range(6):
        q = (t + j / 6) % 1
        sparks[(round(cx + math.cos(j * 2.3) * 34), round(FY - 10 - q * 110))] = (255, 224, 138)
    pic.emit(sparks, halo=(255, 224, 138))
    return {'body': pic}


def thornmother(view, anim, t, i):
    if anim == 'cleansed':
        return mother_oak(view, t, i)
    W, H, ox, FY = 140, 140, 70, 134
    pic = Pic(W, H)
    pose = {'bob': round(math.sin(TAU * t))}
    weep = math.sin(math.pi * t) if anim == 'weep' else 0.0
    if anim == 'lash':
        f = [0.3, 0.7, 1.0, 1.0, 0.8, 0.4, 0.2, 0.1, 0][i]
        up = [0.4, 0.8, 0.3, 0, 0, 0, 0, 0, 0][i]
        pose.update({'reach': [0, f], 'raise': [0, up]})
    if anim == 'slam':
        up = [0.3, 0.6, 0.9, 1.0, 0, 0, 0, 0, 0][i]
        sl = [0, 0, 0, 0, 1.0, 1.0, 0.7, 0.4, 0.1][i]
        pose.update({'raise': [up, up], 'slam': sl})
    pose['nod'] = round(weep * 3)

    def base(pic, view, P):
        cx = P['cx']
        roots = set()
        for j in range(6):
            a = j / 5 * math.pi
            roots |= k(tube(bez((cx, FY - 10), (cx + math.cos(a) * 16, FY - 5), (cx + math.cos(a) * 28, FY - 1 + abs(math.sin(a)) * 2), 6), 4.5, 1.5))
        solid(pic, roots, THORN_DK)
        ty = P['ty']
        vines = []
        for j in range(4):                                                  # vines twisting up into her body
            pts = []
            for n in range(9):
                u = n / 8
                a = j / 4 * TAU + u * 2.6 + t * 0.3
                pts.append((cx + math.cos(a) * (12 * (1 - u) + 5), FY - 8 - u * (FY - 8 - ty)))
            vines.append((math.sin(j / 4 * TAU + 1.3), pts))
        for front, pts in sorted(vines):
            thorny(pic, pts, 4, THORNP if front > 0 else THORN_DK, 104 + int(front * 10))

    def torso(view, P):
        cx, ty = P['cx'], P['ty']
        w = 13 if view == 'right' else 17
        body = k(ell(cx, ty - 4, w, 18, taper=0.3))
        return jag(jag(jag(body, (-1, 0), 3, 3, 100), (1, 0), 3, 3, 101), (0, 1), 3, 3, 102)

    def deco_body(pic, view, P):
        c = P['cells']
        for j in range(3):                                                  # the tangle: vines wound round her
            y = P['ty'] - 14 + j * 9
            thorny(pic, bez((P['cx'] - 16, y + 3), (P['cx'], y - 4 + j), (P['cx'] + 16, y + 2), 8), 2.4, THORNP.lighter(0.08), 110 + j)
        sp = {}
        for j in range(6):
            a = j * 2.1 + t * TAU * 0.3
            q = (round(P['cx'] + math.cos(a) * 14), round(FY - 14 - (j * 17 + t * 30) % 70))
            sp[q] = AMBER
        pic.emit(sp, halo=AMBER)

    def head(view, P):
        hx, hy = P['hx'], P['head_y']
        m = k(ell(hx, hy, 12, 12))
        for j in range(9):                                                  # the crown of thorns, swept back
            a = math.pi * (1.05 + j * 0.11) if view != 'right' else math.pi * (1.0 + j * 0.08)
            L = 14 if j % 2 == 0 else 9
            bx, by = hx + math.cos(a) * 9, hy + math.sin(a) * 9
            d = (math.cos(a) - (0.5 if view == 'right' else 0), math.sin(a) - 0.2)
            m |= k(poly([(bx - 2.5, by + 1), (bx + 2.5, by + 1), (bx + d[0] * L, by + d[1] * L)]))
        return m

    def deco_head(pic, view, P):
        hx, hy = P['hx'], P['head_y']
        if view == 'up':
            return
        fx = hx + (5 if view == 'right' else 0)
        solid(pic, k(ell(fx, hy + 3, 8 if view != 'right' else 5.5, 9)), SORROW, 0.2, drop=False)
        eyes = (-1, 1) if view == 'down' else (1,)
        for s in eyes:
            ex = fx + s * 3 + (1 if view == 'right' else 0)
            pic.paint([(ex - s, hy - 1), (ex, hy - 1), (ex + s, hy)], SORROW, 4)               # brows drawn up in grief
            ember(pic, [[(ex - s, hy + 1), (ex, hy + 1), (ex + s, hy + 2)]])
            if weep > 0.2:
                pic.emit({(ex, hy + 3 + j): AMBER for j in range(round(weep * 7))}, halo=AMBER)
        pic.paint([(fx - 2, hy + 8), (fx - 1, hy + 7), (fx, hy + 7), (fx + 1, hy + 7), (fx + 2, hy + 8)], SORROW, 4)

    def deco_arm(pic, view, s, pts, c, pal):
        sh, el, hand = pts
        a = math.atan2(hand[1] - el[1], hand[0] - el[0])
        solid(pic, k(poly([(hand[0] - 2, hand[1]), (hand[0] + 2, hand[1]), (hand[0] + math.cos(a) * 10, hand[1] + math.sin(a) * 10)])), pal, 0.1, drop=False)
        for (p0, p1) in ((sh, el), (el, hand)):                             # thorns along the arm
            L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) or 1
            ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
            for n in range(1, int(L // 6) + 1):
                sd = 1 if n % 2 else -1
                bx, by = p0[0] + ux * n * 6, p0[1] + uy * n * 6
                nx, ny = -uy * sd, ux * sd
                solid(pic, k(poly([(bx - ux * 1.5 + nx * 3, by - uy * 1.5 + ny * 3), (bx + ux * 1.5 + nx * 3, by + uy * 1.5 + ny * 3), (bx + nx * 7 + ux * 2, by + ny * 7 + uy * 2)])), pal, 0.1, drop=False)

    g = dict(cx=ox, FY=FY, tw=17, th=52, leg=22, hr=12, arm=4.5, fist=3, skin=THORNP, neck=0.2, legs=False, base=base, hang=36,
             torso=torso, head=head, deco_body=deco_body, deco_head=deco_head, deco_arm=deco_arm, face_dx=3,
             )
    giant(pic, view, pose, g)
    return {'body': pic}


CHIBI['thornmother'] = (thornmother, (140, 140, 70, 134), [('idle', 8, 130), ('lash', 9, 80), ('slam', 9, 85), ('weep', 9, 110), ('cleansed', 12, 140)])


# ---------------------------------------------------------------------------
# The Bramblebeast (Ch 3): a great boar gone to shadow, brambles wound round it, a ridge of thorns down its
# back, ivory tusks and a curly pink tail. Idle, run, gore (head down, a charge, the tusks tossed up).
# ---------------------------------------------------------------------------
BOARP = Pal('#A07A92', '#7E5C74', '#604458', '#432F3E', '#2C1E2A', out='#140C14')
BOAR_FAR = BOARP.darker(0.3)
SNOUT = Pal('#F0B4B8', '#D8909A', '#B4707E', '#8A5262', '#603848', out='#281418')
HOOF = Pal('#5A4A52', '#443840', '#30282E', '#201A1F', '#141014', out='#080608')


def bramblebeast(view, anim, t, i):
    W, H, ox, FY = 130, 96, 65, 90
    pic = Pic(W, H)
    bob, lunge, dip, toss = round(math.sin(TAU * t)), 0, 0, 0
    legs = [0, 0, 0, 0]
    lift = [0, 0, 0, 0]
    if anim == 'run':
        for j, ph in enumerate((0.0, 0.1, 0.5, 0.6)):
            legs[j] = math.sin(TAU * (t + ph)) * 5
            lift[j] = max(0.0, math.cos(TAU * (t + ph))) * 3
        bob = -round(abs(math.sin(TAU * t * 2)) * 2)
    if anim == 'gore':
        dip = [1, 2, 3, 3, 2, 0, 0, 0, 0][i] * 2
        lunge = [0, 0, 2, 6, 10, 10, 6, 3, 0][i]
        toss = [0, 0, 0, 0, 0, 1, 1, 0.5, 0][i]
        legs = [-lunge * 0.3, -lunge * 0.3, lunge * 0.5, lunge * 0.5]
    cx = ox
    if view == 'right':
        X = lambda x: cx + x + lunge
        Y = lambda y: FY + y + bob
        far, near = set(), set()
        for hx, j in ((-14, 0), (-17, 1), (10, 2), (13, 3)):
            hip = (X(hx), Y(-16))
            foot = (X(hx + legs[j]), FY - 3 - lift[j])
            m = k(cap(hip, foot, 4.5, 4))
            (far if j in (0, 2) else near).update(m)
        solid(pic, far, BOAR_FAR, -0.2)
        for hx, j in ((-14, 0), (10, 2)):
            solid(pic, k(ell(X(hx + legs[j]) + 1, FY - 2 - lift[j], 4, 2.2)), HOOF.darker(0.2))
        tail = k(tube([(X(-27), Y(-28)), (X(-32), Y(-31)), (X(-34), Y(-27)), (X(-31), Y(-25))], 1.6, 1.2))
        solid(pic, tail, SNOUT, 0.2)
        a = -0.35 * toss + 0.12 * dip / 6
        hc = (X(16), Y(-24))
        R = lambda q: rot((X(q[0]), Y(q[1] + dip)), hc, a)
        body = k(ell(X(-4), Y(-26), 24, 15, p=2.2))
        head = k(ell(*R((18, -24)), 11, 10), poly([R((22, -32)), R((35, -24)), R((35, -15)), R((22, -14))]),
                 poly([R((12, -31)), R((14, -40)), R((19, -32))]))
        whole = jag(body | head | near, (0, -1), 3, 2, 120, only=lambda q: q[0] < X(14))
        cells = solid(pic, whole, BOARP)
        seam(pic, near, whole, BOARP, cells, below=FY - 6)
        for hx, j in ((-17, 1), (13, 3)):
            solid(pic, k(ell(X(hx + legs[j]) + 1, FY - 2 - lift[j], 4.5, 2.4)), HOOF)
        ridge = strip(tops(whole, X(-26), X(14)), lambda x: 4)
        ridge = jag(ridge, (0, -1), 2, 4, 121)
        solid(pic, ridge, BRAMBLE, 0.1, drop=False)
        for j in range(2):                                                   # brambles wound round it
            x0 = -14 + j * 16
            thorny(pic, bez((X(x0 - 4), Y(-40)), (X(x0 + 2), Y(-26)), (X(x0 - 2), Y(-12)), 8), 2.2, VINE, 122 + j)
        sn = R((35, -20))
        solid(pic, k(ell(sn[0], sn[1], 2.5, 4.5)), SNOUT, 0.1, drop=False)
        dot(pic, [(sn[0] + 1, sn[1] - 1), (sn[0] + 1, sn[1] + 2)], NOSE)
        t0, t1, t2 = R((29, -15)), R((33, -19)), R((34, -27))
        solid(pic, k(tube(bez(t0, t1, t2, 5), 2.2, 0.8)), BONE, 0.2)
        e = R((24, -27))
        pic.paint([(round(e[0]) + d, round(e[1]) - 2) for d in (-1, 0, 1, 2)], BOARP, 4)
        ember(pic, [[(round(e[0]), round(e[1])), (round(e[0]) + 1, round(e[1])), (round(e[0]) + 2, round(e[1]) + 1)]])
        return {'body': pic}

    yb = bob + (lunge // 3 if view == 'down' else -lunge // 3)
    if view == 'down':
        hind = k(ell(cx - 16, FY - 3, 4, 2.2), ell(cx + 16, FY - 3, 4, 2.2))
        solid(pic, hind, HOOF.darker(0.2))
        body = k(ell(cx, FY - 28 + yb, 24, 16))
        ridge = jag(k(ell(cx, FY - 40 + yb, 14, 5)), (0, -1), 2, 4, 123)
        solid(pic, ridge, BRAMBLE, 0.1)
        lg = set()
        for s, ph in ((-1, 0.0), (1, 0.5)):
            lf = max(0.0, math.cos(TAU * (t + ph))) * 3 if anim == 'run' else 0
            lg |= k(cap((cx + s * 12, FY - 18 + yb), (cx + s * 12, FY - 4 - lf), 5, 4.5))
        whole = jag(body, (-1, 0), 3, 2, 124) | lg
        cells = solid(pic, whole, BOARP)
        seam(pic, lg, whole, BOARP, cells, below=FY - 6)
        for s, ph in ((-1, 0.0), (1, 0.5)):
            lf = max(0.0, math.cos(TAU * (t + ph))) * 3 if anim == 'run' else 0
            solid(pic, k(ell(cx + s * 12, FY - 3 - lf, 5, 2.5)), HOOF)
        thorny(pic, bez((cx - 24, FY - 36 + yb), (cx, FY - 26 + yb), (cx + 24, FY - 36 + yb), 10), 2.2, VINE, 125)
        hy = FY - 30 + yb + dip - round(toss * 6)
        head = k(ell(cx, hy, 13, 11), poly([(cx - 13, hy - 6), (cx - 16, hy - 16), (cx - 7, hy - 10)]), poly([(cx + 13, hy - 6), (cx + 16, hy - 16), (cx + 7, hy - 10)]))
        solid(pic, jag(head, (0, -1), 3, 2, 126, only=lambda q: abs(q[0] - cx) < 7), BOARP)
        sy = hy + 5
        solid(pic, k(ell(cx, sy, 6, 4.5)), SNOUT, 0.1)
        dot(pic, [(cx - 2, sy), (cx - 2, sy + 1), (cx + 2, sy), (cx + 2, sy + 1)], NOSE)
        for s in (-1, 1):
            solid(pic, k(tube(bez((cx + s * 6, sy + 3), (cx + s * 10, sy + 2), (cx + s * 11, sy - 5 - round(toss * 2)), 5), 2.2, 0.8)), BONE, 0.2)
            pic.paint([(cx + s * (3 + d), hy - 3 + (d > 1)) for d in range(0, 4)], BOARP, 4)
        ember(pic, [[(cx - 4, hy - 1), (cx - 5, hy - 1), (cx - 6, hy)], [(cx + 4, hy - 1), (cx + 5, hy - 1), (cx + 6, hy)]])
        return {'body': pic}

    # up: the rump, the curly tail, the ridge running away up the back
    hy = FY - 40 + yb
    head = k(ell(cx, hy, 11, 8), poly([(cx - 11, hy - 2), (cx - 14, hy - 12), (cx - 5, hy - 6)]), poly([(cx + 11, hy - 2), (cx + 14, hy - 12), (cx + 5, hy - 6)]))
    solid(pic, head, BOAR_FAR)
    lg = set()
    for s, ph in ((-1, 0.5), (1, 0.0)):
        lf = max(0.0, math.cos(TAU * (t + ph))) * 3 if anim == 'run' else 0
        lg |= k(cap((cx + s * 11, FY - 16 + yb), (cx + s * 12, FY - 4 - lf), 5.5, 4.5))
    body = k(ell(cx, FY - 26 + yb, 23, 17))
    whole = jag(body, (-1, 0), 3, 2, 127) | lg
    cells = solid(pic, whole, BOARP)
    seam(pic, lg, whole, BOARP, cells, below=FY - 6)
    for s, ph in ((-1, 0.5), (1, 0.0)):
        lf = max(0.0, math.cos(TAU * (t + ph))) * 3 if anim == 'run' else 0
        solid(pic, k(ell(cx + s * 12, FY - 3 - lf, 5, 2.5)), HOOF)
    ridge = jag(jag(k(tube([(cx, hy + 4), (cx, FY - 30 + yb)], 5, 4)), (-1, 0), 2, 3, 128), (1, 0), 2, 3, 129)
    solid(pic, ridge, BRAMBLE, 0.1)
    thorny(pic, bez((cx - 23, FY - 22 + yb), (cx, FY - 30 + yb), (cx + 23, FY - 22 + yb), 10), 2.2, VINE, 130)
    tw = round(math.sin(TAU * t * 2) * 1.5)
    solid(pic, k(tube([(cx, FY - 22 + yb), (cx + 3 + tw, FY - 19 + yb), (cx + 2 + tw, FY - 15 + yb), (cx - 1 + tw, FY - 16 + yb)], 1.8, 1.4)), SNOUT, 0.2)
    return {'body': pic}


CHIBI['bramblebeast'] = (bramblebeast, (130, 96, 65, 90), [('idle', 6, 130), ('run', 6, 85), ('gore', 9, 80)])


# ---------------------------------------------------------------------------
# The Sandshade Scorpion (Ch 11): a scorpion of dark desert glass, its plates catching glints, a long tail of
# overlapping segments with a burning sting. Idle, walk, attack (the claws snap and the sting strikes down).
# ---------------------------------------------------------------------------
GLASS = Pal('#9AA0D0', '#7078AE', '#50568C', '#363A68', '#222546', out='#0E1022')
GLASS_FAR = GLASS.darker(0.3)
STING = Pal('#FFD890', '#F0A048', '#C06A28', '#86441A', '#542A10', out='#28140A')


def glints(pic, cells, n, seed):
    from lib.draw2d import _h
    ks = sorted(q for q, b in cells.items() if b <= 1)
    for j in range(n):
        if ks:
            q = ks[int(_h(j, seed, 9) * len(ks))]
            dot(pic, [q], (240, 244, 255))
            if (q[0] + 1, q[1]) in cells:
                dot(pic, [(q[0] + 1, q[1])], (190, 200, 240))


def sandshade_scorpion(view, anim, t, i):
    W, H, ox, FY = 140, 110, 70, 104
    pic = Pic(W, H)
    cx = ox
    walk = anim == 'walk'
    strike = [0, 0.3, 0.7, 1.0, 1.0, 0.6, 0.3, 0][i] if anim == 'attack' else 0.0
    snap = [0, 1, 1, 0, 0, 1, 1, 0][i] if anim == 'attack' else 0
    bob = round(math.sin(TAU * t)) if not walk else -round(abs(math.sin(TAU * t * 2)))
    sway = math.sin(TAU * t) * 2

    def leg(hip, knee, foot, pal):
        return solid(pic, k(tube([hip, knee, foot], 2.2, 1.3)), pal)

    if view == 'right':
        for j in range(4):                                                   # far legs
            ph = j * 0.25 + 0.5
            d = math.sin(TAU * (t + ph)) * 4 if walk else 0
            hx = cx - 10 + j * 8
            leg((hx, FY - 16 + bob), (hx + 6 + d * 0.5, FY - 20 + bob), (hx + 10 + d, FY - 3 - (max(0, math.cos(TAU * (t + ph))) * 2 if walk else 0)), GLASS_FAR)
        claw_far = (cx + 34 + strike * 4, FY - 20 + bob)
        solid(pic, k(tube([(cx + 14, FY - 18 + bob), (cx + 24, FY - 24 + bob), claw_far], 3, 2.5), ell(claw_far[0] + 3, claw_far[1], 6, 4)), GLASS_FAR)
        # the tail, over the back: segments from the rump up and forward, the sting at the tip
        u = strike
        p0, p1, p2 = (cx - 18, FY - 20 + bob), (cx - 34, FY - 56 + bob), (cx - 2 + u * 22, FY - 54 + bob + u * 22)
        segs = bez(p0, p1, p2, 12 + round(u * 7))[1:]
        for j in range(4):                                                   # the abdomen: overlapping plates
            glints(pic, solid(pic, k(ell(cx - 16 + j * 8, FY - 19 + bob, 7, 8 + (j > 0))), GLASS), 1, 142 + j)
        body = k(ell(cx + 16, FY - 18 + bob, 9, 7.5))
        bc = solid(pic, body, GLASS)
        glints(pic, bc, 2, 140)
        for j, (x, y) in enumerate(segs):
            r = 6.5 - j * 3.5 / len(segs)
            c = solid(pic, k(ell(x, y, r, r * 0.85)), GLASS)
            glints(pic, c, 1, 141 + j)
        tip = segs[-1]
        d = (tip[0] - segs[-2][0], tip[1] - segs[-2][1])
        L = math.hypot(*d) or 1
        ux, uy = d[0] / L, d[1] / L
        ux, uy = (ux * 0.6 + 0.0, uy * 0.6 + 0.8)                          # the sting hooks down
        L = math.hypot(ux, uy)
        ux, uy = ux / L, uy / L
        sting = (tip[0] + ux * 11, tip[1] + uy * 11)
        solid(pic, k(poly([(tip[0] - uy * 3.5, tip[1] + ux * 3.5), (tip[0] + uy * 3.5, tip[1] - ux * 3.5), sting])), STING, 0.1)
        for j in range(4):                                                   # near legs
            ph = j * 0.25
            d = math.sin(TAU * (t + ph)) * 4 if walk else 0
            hx = cx - 13 + j * 8
            leg((hx, FY - 12 + bob), (hx + 6 + d * 0.5, FY - 17 + bob), (hx + 9 + d, FY - 2 - (max(0, math.cos(TAU * (t + ph))) * 2 if walk else 0)), GLASS)
        claw = (cx + 38 + strike * 6, FY - 14 + bob)
        solid(pic, k(tube([(cx + 18, FY - 14 + bob), (cx + 28, FY - 18 + bob), claw], 3.4, 3)), GLASS)
        cc = solid(pic, k(ell(claw[0] + 4, claw[1], 7, 5)), GLASS)
        jaw = k(poly([(claw[0] + 6, claw[1] - 2), (claw[0] + 16, claw[1] - 5 - snap * 3), (claw[0] + 12, claw[1] + 1)]),
                poly([(claw[0] + 6, claw[1] + 2), (claw[0] + 15, claw[1] + 4 + snap * 2), (claw[0] + 10, claw[1] + 4)]))
        solid(pic, jaw, GLASS)
        ember(pic, [[(cx + 20, FY - 21 + bob), (cx + 21, FY - 21 + bob)], [(cx + 23, FY - 21 + bob)]])
        return {'body': pic}

    toward = view == 'down'
    for s in (-1, 1):                                                        # legs splayed out to both sides
        for j in range(4):
            ph = j * 0.25 + (0.5 if s > 0 else 0)
            d = math.sin(TAU * (t + ph)) * 3 if walk else 0
            y0 = FY - 22 + j * 5 + bob
            leg((cx + s * 10, y0), (cx + s * (22 + j), y0 - 8 + d * 0.5), (cx + s * (30 + j * 2), FY - 6 + j * 2 - (max(0, math.cos(TAU * (t + ph))) * 2 if walk else 0)), GLASS_FAR if j % 2 else GLASS)
    body = k(ell(cx, FY - 20 + bob, 13, 14, p=2.3))
    segs = []
    u = strike
    for j in range(6):
        if toward:
            segs.append((cx + sway * j * 0.3, FY - 32 - j * 7 + bob + u * j * 4))
        else:
            segs.append((cx + sway * j * 0.3, FY - 14 - j * 7 + bob + u * j * 2))
    if toward:
        for j, (x, y) in enumerate(segs):
            r = 6 - j * 0.6
            glints(pic, solid(pic, k(ell(x, y, r, r * 0.9)), GLASS_FAR if j < 2 else GLASS), 1, 150 + j)
        tip = segs[-1]
        solid(pic, k(poly([(tip[0] - 3, tip[1]), (tip[0] + 3, tip[1]), (tip[0], tip[1] + 8 + u * 8)])), STING, 0.1)
    bc = solid(pic, body, GLASS)
    for y in (-26, -18, -10):
        for x in range(cx - 14, cx + 15):
            q = (x, FY + y + bob)
            if q in bc:
                pic.paint([q], GLASS, min(4, bc[q] + 2))
    glints(pic, bc, 4, 151)
    for s in (-1, 1):
        clw = (cx + s * (14 - strike * 4), FY - 8 + bob + strike * 4) if toward else (cx + s * 14, FY - 34 + bob)
        solid(pic, k(tube([(cx + s * 8, FY - 14 + bob), clw], 3, 3)), GLASS if toward else GLASS_FAR)
        solid(pic, k(ell(clw[0], clw[1] + (3 if toward else -3), 6, 5)), GLASS if toward else GLASS_FAR)
        if toward:
            solid(pic, k(poly([(clw[0] - 3, clw[1] + 6), (clw[0] - 1 - s * snap * 2, clw[1] + 14), (clw[0] + 1, clw[1] + 7)]),
                         poly([(clw[0] + 3, clw[1] + 6), (clw[0] + 2 + s * snap * 2, clw[1] + 13), (clw[0] + 4, clw[1] + 6)])), GLASS)
    if toward:
        ember(pic, [[(cx - 3, FY - 12 + bob), (cx - 2, FY - 12 + bob)], [(cx + 3, FY - 12 + bob), (cx + 2, FY - 12 + bob)]])
    else:
        for j, (x, y) in enumerate(segs):
            r = 6 - j * 0.6
            glints(pic, solid(pic, k(ell(x, y, r, r * 0.9)), GLASS), 1, 160 + j)
        tip = segs[-1]
        solid(pic, k(poly([(tip[0] - 3, tip[1]), (tip[0] + 3, tip[1]), (tip[0], tip[1] - 8)])), STING, 0.1)
    return {'body': pic}


CHIBI['sandshade-scorpion'] = (sandshade_scorpion, (140, 110, 70, 104), [('idle', 6, 140), ('walk', 8, 80), ('attack', 8, 75)])


# ---------------------------------------------------------------------------
# The Magma Drake (Ch 10): a small fat drake of cooling black rock with molten seams, coiled round the stone
# beacon it guards, horns, tiny wings. Idle and breath (it rears and breathes fire).
# ---------------------------------------------------------------------------
DRAKE = Pal('#9C7468', '#7A5650', '#5A3E3C', '#3E2A2C', '#28191C', out='#120A0C')
DRAKE_BELLY = Pal('#F0C080', '#D89C5C', '#B07642', '#84522E', '#5A361E', out='#2A1608')
WINGP = Pal('#E06A4A', '#B84A36', '#8C3428', '#60221C', '#3C1412', out='#1C0808')
BEACON = Pal('#C8C0B0', '#A49C8C', '#807868', '#5C5448', '#3C362E', out='#1C1814')
FIRE = [(255, 250, 200), (255, 220, 110), (255, 160, 60), (230, 90, 30), (170, 50, 20)]


def seams(pic, cells, every, seed):
    from lib.draw2d import _h
    cols = {}
    for q in cells:
        if (q[0] + q[1] * 3) % every == 0 and _h(q[0] // 3, q[1] // 3, seed) > 0.45 and cells[q] >= 1:
            cols[q] = LAVA_C[1]
    pic.emit(cols, halo=LAVA_C[2])


def fire_cone(pic, x0, y0, dx, dy, L, t):
    from lib.draw2d import _h
    cols = {}
    for n in range(int(L)):
        w = 1 + n * 0.35
        for m in range(-int(w), int(w) + 1):
            q = (round(x0 + dx * n - dy * m), round(y0 + dy * n + dx * m))
            if _h(q[0], q[1], int(t * 50)) > 0.25 + n / L * 0.4:
                cols[q] = FIRE[min(4, int(abs(m) / (w + 0.01) * 3 + n / L * 2))]
    pic.emit(cols, halo=FIRE[3])


def magma_drake(view, anim, t, i):
    W, H, ox, FY = 140, 130, 70, 124
    pic = Pic(W, H)
    cx = ox
    rear = [0, 0.4, 0.8, 1, 1, 1, 0.6, 0.2][i] if anim == 'breath' else 0.0
    fire = anim == 'breath' and 2 <= i <= 6
    bob = round(math.sin(TAU * t))
    # the beacon: a stone post with a brazier, the coil round its foot
    def beacon(front):
        if front:
            return
        bc = solid(pic, k(ell(cx - 4, FY - 34, 6, 26, p=3.5)), BEACON)
        solid(pic, k(ell(cx - 4, FY - 62, 9, 4, p=3)), BEACON)
        pic.emit({(cx - 4 + d, FY - 66 - abs(d) % 2 - (j if abs(d) < 3 else 0)): FIRE[1 + (abs(d) + j) % 3] for d in range(-5, 6) for j in range(3)}, halo=FIRE[3])
    ring = lambda a0, a1: [(cx - 4 + math.cos(a) * 30, FY - 12 + math.sin(a) * 9) for a in [a0 + (a1 - a0) * n / 10 for n in range(11)]]
    solid(pic, k(tube(ring(math.pi * 1.0, math.pi * 2.0), 6, 6)), DRAKE.darker(0.25))        # the coil behind the beacon
    if view != 'up':
        beacon(False)
    tail = k(tube(bez((cx - 34, FY - 12), (cx - 48, FY - 18), (cx - 46, FY - 30), 6), 5, 1.5))
    solid(pic, tail, DRAKE)
    coil = k(tube(ring(math.pi * 0.0, math.pi * 1.0), 7, 7))
    cc = solid(pic, coil, DRAKE)
    for q in cc:
        if q[1] >= FY - 3:
            pic.paint([q], DRAKE_BELLY, min(4, cc[q] + 1))
    _cracks(pic, [(cx - 26, FY - 9), (cx - 20, FY - 5), (cx - 14, FY - 7)], cc)
    _cracks(pic, [(cx + 2, FY - 6), (cx + 8, FY - 3), (cx + 13, FY - 6)], cc)
    if view == 'up':
        neck_pts = bez((cx + 28, FY - 10), (cx + 30, FY - 40 - rear * 6), (cx + 18, FY - 56 - rear * 10 + bob), 8)
    else:
        neck_pts = bez((cx + 28, FY - 10), (cx + 36, FY - 36 - rear * 6), (cx + 26 + rear * 6, FY - 54 - rear * 10 + bob), 8)
    neck = k(tube(neck_pts, 7.5, 6))
    nc = solid(pic, jag(neck, (-1, 0), 3, 3, 171), DRAKE)
    for a, b in zip(neck_pts[1:-2:2], neck_pts[2:-1:2]):
        _cracks(pic, [(a[0] + 2, a[1]), (b[0] + 3, b[1] + 1)], nc)
    hx, hy = neck_pts[-1]
    hx, hy = round(hx), round(hy)
    flap = round(math.sin(TAU * t * 2) * 2)
    for s in ((-1, 1) if view != 'right' else (-1,)):                       # tiny bat wings off the neck
        wx, wy = (round(neck_pts[3][0]) + s * 5, round(neck_pts[3][1]))
        tipx = wx + s * 18
        wing = k(poly([(wx, wy - 2), (tipx, wy - 12 + flap), (tipx - s * 2, wy - 2 + flap), (wx + s * 12, wy + 2), (wx + s * 7, wy + 6), (wx, wy + 6)]))
        wc = solid(pic, wing, WINGP)
        for f in (0.45, 0.75):                                              # the finger struts
            pic.paint(line((wx, wy), (round(wx + (tipx - wx) * f), round(wy - 10 * f + flap + 6 * (1 - f) * 0.3))), WINGP, 4)
        solid(pic, k(cap((wx, wy), (tipx, wy - 12 + flap), 1.3, 1)), DRAKE, 0.1, drop=False)
    if view == 'right':
        head = k(ell(hx, hy, 9, 8), poly([(hx + 2, hy - 5), (hx + 17, hy), (hx + 16, hy + 5), (hx + 2, hy + 6)]))
        horn = k(tube(bez((hx - 4, hy - 6), (hx - 10, hy - 12), (hx - 15, hy - 11), 5), 2.4, 0.8))
        solid(pic, horn, BONE, 0.2)
        hc = solid(pic, head, DRAKE)
        pic.paint([(hx + d, hy - 3) for d in range(0, 6)], DRAKE, 4)
        ember(pic, [[(hx + 3, hy - 1), (hx + 4, hy - 1), (hx + 5, hy)]])
        dot(pic, [(hx + 14, hy - 1)], NOSE)
        pic.paint([(hx + d, hy + 3) for d in range(6, 16)], DRAKE, 4)
        if fire:
            fire_cone(pic, hx + 17, hy + 2, 0.94, 0.34, 30, t)
    else:
        head = k(ell(hx, hy, 10, 9), ell(hx, hy + 6, 7, 5))
        for s in (-1, 1):
            solid(pic, k(tube(bez((hx + s * 5, hy - 6), (hx + s * 12, hy - 12), (hx + s * 13, hy - 18), 5), 2.4, 0.8)), BONE, 0.2)
        hc = solid(pic, head, DRAKE)
        if view == 'down':
            for s in (-1, 1):
                pic.paint([(hx + s * (2 + d), hy - 2 + (d > 1)) for d in range(0, 4)], DRAKE, 4)
            ember(pic, [[(hx - 4, hy), (hx - 3, hy), (hx - 2, hy + 1)], [(hx + 4, hy), (hx + 3, hy), (hx + 2, hy + 1)]])
            dot(pic, [(hx - 2, hy + 7), (hx + 2, hy + 7)], NOSE)
            if fire:
                fire_cone(pic, hx, hy + 11, 0.0, 1.0, 22, t)
            belly = k(tube(neck_pts[:-1], 3.5, 3))
            for q in belly:
                if q in nc and q not in hc:
                    pic.paint([q], DRAKE_BELLY, min(4, nc[q]))
    if view == 'up':
        beacon(False)
    return {'body': pic}


CHIBI['magma-drake'] = (magma_drake, (140, 130, 70, 124), [('idle', 8, 130), ('breath', 8, 90)])


# ---------------------------------------------------------------------------
# The Bog Wyrm (Ch 5): a serpent of the marsh rising out of its black pool, humps of its coils breaking the
# water behind it, fins, a flat head with gills. Idle and snap (it rears back and lunges, jaws wide).
# ---------------------------------------------------------------------------
WYRM = Pal('#7EA48C', '#5C846C', '#426452', '#2C463A', '#1C2E26', out='#0A1410')
WYRM_BELLY = Pal('#D8E0A8', '#B4BE84', '#8E9864', '#687048', '#464C30', out='#1C2012')
FIN = Pal('#8CC4C0', '#64A0A0', '#467C80', '#2E5860', '#1C3840', out='#0A181C')
POOL = Pal('#3E5450', '#2E423E', '#22322E', '#182420', '#0E1614', out='#060A08')


def bog_wyrm(view, anim, t, i):
    W, H, ox, FY = 140, 130, 70, 124
    pic = Pic(W, H)
    cx = ox
    snap = [0, -0.5, -1, -0.6, 1, 1, 0.6, 0.2][i] if anim == 'snap' else 0.0
    jaw = anim == 'snap' and i in (2, 3, 4, 5)
    sway = math.sin(TAU * t) * 2
    pool = k(ell(cx, FY - 8, 44, 10))
    pc = solid(pic, pool, POOL, -0.2)
    for j in range(3):                                                      # ripples
        r = ((t + j / 3) % 1) * 36 + 6
        for n in range(24):
            a = n / 24 * TAU
            q = (round(cx + math.cos(a) * r), round(FY - 8 + math.sin(a) * r * 0.22))
            if q in pc and n % 3:
                pic.paint([q], POOL, 0)
    for j, (hx0, w, h) in enumerate(((-28, 12, 12), (26, 10, 9))):         # humps of its coils
        x = cx + hx0 + (0 if view != 'right' else -4)
        hump = {q for q in k(ell(x, FY - 10, w, h)) if q[1] < FY - 9}
        hc = solid(pic, hump, WYRM.darker(0.15) if j else WYRM)
        fin = k(poly([(x - 5, FY - 8 - h), (x + 1, FY - 18 - h), (x + 5, FY - 8 - h)]))
        solid(pic, fin, FIN)
        pic.paint([(x + d, FY - 9) for d in range(-w + 1, w)], POOL, 1)     # the waterline
    lean = snap * 14
    if view == 'right':
        pts = bez((cx - 2, FY - 8), (cx + 10 - lean * 0.3, FY - 50), (cx + 12 + lean, FY - 64 + abs(snap) * 6 + sway), 9)
    elif view == 'down':
        pts = bez((cx - 6, FY - 8), (cx + 22 + sway, FY - 40), (cx + sway, FY - 66 + snap * 10), 10)
    else:
        pts = bez((cx + 6, FY - 8), (cx - 22 + sway, FY - 40), (cx + sway, FY - 66 - snap * 6), 10)
    neck = k(tube(pts, 10, 7))
    nc = solid(pic, neck, WYRM)
    for q in nc:                                                            # scale rings
        if (q[1] - FY) % 5 == 0:
            pic.paint([q], WYRM, min(4, nc[q] + 1))
    if view != 'up':
        for q in k(tube(pts[:-1], 4, 3)):
            if q in nc:
                pic.paint([q], WYRM_BELLY, min(4, nc[q]))
    for a, b in zip(pts[1:-1:2], pts[2::2]):                                # fins down its back
        bx = min(a[0], b[0]) - (6 if view == 'right' else 0)
        if view == 'right':
            solid(pic, k(poly([(bx, a[1]), (bx - 6, (a[1] + b[1]) / 2), (bx, b[1])])), FIN, 0.1, drop=False)
    hx, hy = round(pts[-1][0]), round(pts[-1][1])
    if view == 'right':
        head = k(ell(hx + 2, hy, 11, 7), poly([(hx + 6, hy - 5), (hx + 20, hy - 2), (hx + 20, hy + 2), (hx + 6, hy + 4)]))
        if jaw:
            solid(pic, k(poly([(hx + 6, hy + 2), (hx + 20, hy + 2), (hx + 18, hy + 10), (hx + 6, hy + 6)])), MOUTH, -0.1)
            solid(pic, k(poly([(hx + 4, hy + 5), (hx + 18, hy + 10), (hx + 16, hy + 13), (hx + 4, hy + 9)])), WYRM)
            dot(pic, [(hx + 10, hy + 3), (hx + 14, hy + 3), (hx + 12, hy + 9)], WHITE)
        solid(pic, head, WYRM)
        for g in range(3):                                                  # gills
            pic.paint([(hx - 4 - g * 2, hy - 2 + d) for d in range(0, 5)], WYRM, 4)
        solid(pic, k(poly([(hx - 6, hy - 4), (hx - 14, hy - 10), (hx - 8, hy)])), FIN, 0.1, drop=False)
        pic.paint([(hx + d, hy - 3) for d in range(5, 11)], WYRM, 4)
        ember(pic, [[(hx + 8, hy - 1), (hx + 9, hy - 1), (hx + 10, hy)]])
        if not jaw:
            pic.paint([(hx + d, hy + 3) for d in range(8, 20)], WYRM, 4)
    else:
        head = k(ell(hx, hy, 13, 8))
        for s in (-1, 1):
            solid(pic, k(poly([(hx + s * 10, hy - 3), (hx + s * 20, hy - 9), (hx + s * 13, hy + 3)])), FIN, 0.1)
        hc = solid(pic, head, WYRM)
        if view == 'down':
            if jaw:
                solid(pic, k(ell(hx, hy + 4, 9, 4)), MOUTH, -0.1, drop=False)
                dot(pic, [(hx - 6, hy + 2), (hx + 6, hy + 2), (hx - 3, hy + 6), (hx + 3, hy + 6)], WHITE)
            else:
                pic.paint([(hx + d, hy + 4 + (abs(d) > 6)) for d in range(-8, 9)], WYRM, 4)
            for s in (-1, 1):
                pic.paint([(hx + s * (4 + d), hy - 3) for d in range(0, 4)], WYRM, 4)
            ember(pic, [[(hx - 5, hy - 1), (hx - 6, hy - 1), (hx - 7, hy)], [(hx + 5, hy - 1), (hx + 6, hy - 1), (hx + 7, hy)]])
        for g in range(2):
            for s in (-1, 1):
                pic.paint([(hx + s * (9 - g * 2), hy - 2 + d) for d in range(0, 4)], WYRM, 4)
    return {'body': pic}


CHIBI['bog-wyrm'] = (bog_wyrm, (140, 130, 70, 124), [('idle', 8, 130), ('snap', 8, 80)])


# ---------------------------------------------------------------------------
# The Lost Caravan (Ch 7): a covered wagon that came back from the Long Night without its horses or its
# people, the canvas patched with blue jacket cloth, something dark inside with ember eyes and too many hands
# reaching out of the front; empty shafts. Idle (it rocks; the hands grope), walk (the wheels turn) and attack
# (it lurches; the hands grab).
# ---------------------------------------------------------------------------
WOODP = Pal('#B08A5C', '#8C6A44', '#6A4E32', '#4A3624', '#2E2218', out='#140E08')
CANVASP = Pal('#D8D0E4', '#B4AAC8', '#8E84A6', '#6A6282', '#4A4460', out='#1E1A2A')
PATCHP = Pal('#88B0F0', '#5C88D4', '#3C62A8', '#284478', '#182A4C', out='#0A1222')
HANDP = Pal('#8C7CB4', '#6A5A94', '#4E4274', '#362D54', '#221C38', out='#0E0A1A')
IRONP = Pal('#8A8A96', '#6A6A76', '#4E4E58', '#36363E', '#222228', out='#0E0E12')


def wheel(pic, x, y, r, roll, pal=WOODP, edge=False):
    if edge:
        solid(pic, k(ell(x, y, 3, r, p=2.6)), pal)
        return
    rim = k(ell(x, y, r, r)) - k(ell(x, y, r - 3, r - 3))
    spokes = set()
    for j in range(3):
        a = roll + j * math.pi / 3
        spokes |= k(cap((x - math.cos(a) * (r - 2), y - math.sin(a) * (r - 2)), (x + math.cos(a) * (r - 2), y + math.sin(a) * (r - 2)), 1.2, 1.2))
    solid(pic, spokes - rim, pal.darker(0.15), drop=False)
    solid(pic, rim, pal)
    solid(pic, k(ell(x, y, 3, 3)), IRONP)


def hand(pic, base, tip, pal):
    solid(pic, k(tube([base, tip], 2.4, 2)), pal)
    a = math.atan2(tip[1] - base[1], tip[0] - base[0])
    m = k(ell(tip[0], tip[1], 3, 3))
    for j in (-1, 0, 1):
        b = a + j * 0.5
        m |= k(cap(tip, (tip[0] + math.cos(b) * 6, tip[1] + math.sin(b) * 6), 1.1, 0.7))
    solid(pic, m, HANDP)


def caravan(view, anim, t, i):
    W, H, ox, FY = 150, 110, 75, 104
    pic = Pic(W, H)
    cx = ox
    lurch = [0.3, 0.7, 1.0, 1.0, 0.6, 0.3, 0.1, 0][i] if anim == 'attack' else 0.0
    roll = TAU * t if anim == 'walk' else 0.0
    rk = round(math.sin(TAU * t * 2) * (1.5 if anim == 'walk' else 0.8))
    dx = round(lurch * 8)
    if view == 'right':
        for wx in (-24, 22):
            wheel(pic, cx + wx + 3 + dx, FY - 14, 12, roll, WOODP.darker(0.3))
        bed = k(poly([(cx - 40 + dx, FY - 30 + rk), (cx + 36 + dx, FY - 30 - rk), (cx + 36 + dx, FY - 20 - rk), (cx - 40 + dx, FY - 20 + rk)]))
        bc = solid(pic, bed, WOODP)
        for x in range(cx - 36, cx + 34, 10):
            pic.paint([(x + dx, y) for y in range(FY - 31, FY - 18) if (x + dx, y) in bc], WOODP, 4)
        cover = {q for q in k(ell(cx - 3 + dx, FY - 30 + rk, 40, 28, p=2.4)) if q[1] < FY - 29 + rk}
        cc = solid(pic, cover, CANVASP)
        for hx in (-20, 0, 20):                                               # hoops under the canvas
            pic.paint([q for q in cc if q[0] == cx - 3 + hx + dx], CANVASP, 3)
        for (px, py) in ((-30, -44), (10, -50), (22, -38)):                    # patched with blue jacket cloth
            c = solid(pic, chunk(cx + px + dx, FY + py + rk, 5, 4, px, cut=0.2), PATCHP, drop=False)
            for q in c:
                if q[1] == min(y for (_, y) in c) and q[0] % 2:
                    pic.paint([q], PATCHP, 4)
        mouth = k(ell(cx + 36 + dx, FY - 42 + rk, 5, 13))
        pic.put({q: 2 for q in mouth}, VOIDFACE, drop=False)
        ember(pic, [[(cx + 38 + dx, FY - 46 + rk), (cx + 39 + dx, FY - 46 + rk)], [(cx + 38 + dx, FY - 42 + rk)]])
        for j in range(4):                                                    # hands reaching out of the front
            ph = TAU * t + j * 1.7
            reach = 8 + 5 * math.sin(ph) + lurch * 14
            base = (cx + 37 + dx, FY - 50 + j * 6 + rk)
            hand(pic, base, (base[0] + reach, base[1] + 3 * math.sin(ph * 0.7) + (j - 1.5) * 2), PATCHP if j == 1 else HANDP)
        for sd in (0, 1):                                                     # the empty shafts
            solid(pic, k(cap((cx + 30 + dx, FY - 24 + sd * 3), (cx + 62 + dx, FY - 12 + sd * 3 + rk), 1.6, 1.3)), WOODP.darker(0.3 * (1 - sd)))
        for wx in (-24, 22):
            wheel(pic, cx + wx + dx, FY - 13, 13, roll)
        return {'body': pic}
    dy = round(lurch * 6) if view == 'down' else 0
    for s in (-1, 1):
        wheel(pic, cx + s * 34, FY - 18, 12, 0, WOODP.darker(0.3), edge=True)
    if view == 'up':
        for s in (-1, 1):
            solid(pic, k(cap((cx + s * 12, FY - 30), (cx + s * 13, FY - 50), 1.6, 1.3)), WOODP.darker(0.3))
    arch = {q for q in k(ell(cx, FY - 30 + rk, 32, 36, p=2.2)) if q[1] < FY - 28}
    ac = solid(pic, arch, CANVASP)
    if view == 'down':
        inner = {q for q in k(ell(cx, FY - 30 + rk, 22, 26, p=2.2)) if q[1] < FY - 28}
        pic.put({q: 2 for q in inner}, VOIDFACE, drop=False)
        ember(pic, [[(cx - 5, FY - 44 + rk), (cx - 4, FY - 44 + rk), (cx - 3, FY - 43 + rk)], [(cx + 5, FY - 44 + rk), (cx + 4, FY - 44 + rk), (cx + 3, FY - 43 + rk)]])
        solid(pic, chunk(cx + 20, FY - 56 + rk, 5, 4, 3, cut=0.2), PATCHP, drop=False)
    else:
        for j in range(9):                                                    # puckered to a drawstring
            a = math.pi + j / 8 * math.pi
            pic.paint([q for q in line((cx, FY - 40 + rk), (round(cx + math.cos(a) * 30), round(FY - 40 + rk + math.sin(a) * 30))) if q in ac], CANVASP, 3)
        solid(pic, k(ell(cx, FY - 40 + rk, 3, 3)), CANVASP.darker(0.3))
        solid(pic, chunk(cx - 18, FY - 50 + rk, 5, 4, 4, cut=0.2), PATCHP, drop=False)
    bc = solid(pic, k(poly([(cx - 32, FY - 30), (cx + 32, FY - 30), (cx + 32, FY - 20), (cx - 32, FY - 20)])), WOODP)
    for x in range(cx - 28, cx + 30, 10):
        pic.paint([(x, y) for y in range(FY - 31, FY - 19) if (x, y) in bc], WOODP, 4)
    if view == 'down':
        for j in range(4):
            ph = TAU * t + j * 1.7
            base = (cx + (j - 1.5) * 9, FY - 38 + (j % 2) * 6 + rk)
            hand(pic, base, (base[0] + (j - 1.5) * 3 + 2 * math.sin(ph), base[1] + 12 + 4 * math.sin(ph) + lurch * 14), PATCHP if j == 1 else HANDP)
        for s in (-1, 1):
            solid(pic, k(cap((cx + s * 12, FY - 22), (cx + s * 16, FY + 2 + rk), 1.6, 1.8)), WOODP)
        solid(pic, k(cap((cx - 17, FY + 2 + rk), (cx + 17, FY + 2 + rk), 1.3, 1.3)), WOODP)
    for s in (-1, 1):
        wheel(pic, cx + s * 36, FY - 14, 13, 0, edge=True)
    return {'body': pic}


CHIBI['caravan'] = (caravan, (150, 110, 75, 104), [('idle', 8, 120), ('walk', 8, 100), ('attack', 8, 80)])
