"""The mobs, drawn as pixel art in all eight directions (2026-12-19: every boss and mob redesigned from references,
each its own creature, each with eight views and its attacks).

Each mob is a few parts placed on its body in 3D (x across, y forward, z up), turned to the view (down, dr, right,
ur, up = facing us, down-right, right, up-right, away) and projected for the game's three-quarter camera, then drawn
back to front at the mobs' own pixel size (the hero's): flat tones, a lit top and a shadowed underside on every
part, a dark plum line wherever a part meets the air or a part behind it. Hand-placed details (eyes, teeth, frost,
moss) go on at the points they belong to, where they face us. The left-facing views are the right-facing ones
mirrored, as the cast's are.

MOBS[kind] = (draw, anims); draw(view, anim, t, i) -> Pic (the ground point at GROUND). creatures.build_kind
packs them with the shared hurt flash and death smoke.
"""
import math

from PIL import Image

from lib import draw2d as D
from builders import shadow_common as cp
from builders.boss_handdrawn import P, OUT

MOBS = {}
W, H = 80, 64                        # the drawing canvas (the mob's own pixels), its ground point
GX, GY = 40, 56
CANVAS = (160, 160, 80, 120)          # what creatures.pack wants
EMBER = [(255, 236, 170), (255, 176, 80), (230, 110, 50)]
DIR8 = ['right', 'down-right', 'down', 'down-left', 'left', 'up-left', 'up', 'up-right']
VIEW = {'down': ('down', False), 'down-right': ('dr', False), 'right': ('right', False), 'up-right': ('ur', False),
        'up': ('up', False), 'down-left': ('dr', True), 'left': ('right', True), 'up-left': ('ur', True)}
ANGLE = {'down': 0, 'dr': 45, 'right': 90, 'ur': 135, 'up': 180}
TOP = 10 ** 6


# ---------------------------------------------------------------------------
# drawing
# ---------------------------------------------------------------------------
def tone(cells, light=0):
    """A part's tones: base, a lit top edge, a shadowed underside (two rows on a big part), a highlight pixel."""
    m = set(cells)
    if not m:
        return {}
    ys = [q[1] for q in m]
    big = max(ys) - min(ys) > 7
    c = {}
    for (x, y) in m:
        b = 2
        if (x, y - 1) not in m:
            b = 1
        if (x, y + 1) not in m or (big and (x, y + 2) not in m):
            b = 3
        if (x, y - 1) not in m and (x - 1, y) not in m:
            b = 0
        c[(x, y)] = max(0, min(4, b - light))
    return c


def solid(pic, cells, pal, light=0):
    c = tone(cells, light)
    pic.put(c, pal, drop=False, outline=False)
    return c


def lined(pic, mirror=False, ax=GX):
    """The drawing as an image at its own size: the dark plum line round its silhouette only; where a part lies over
    another, its edge in its own darkest tone (the way small sprites are drawn), glowing pixels unlined."""
    im = Image.new('RGBA', (pic.W, pic.H))
    px = im.load()
    cells = {}
    for (x, y), (pal, b) in pic.px.items():
        if pal is not None and b in ('o', 'i'):
            continue
        cells[(x, y)] = (pic.part.get((x, y), 0) if pal is not None else TOP, tuple(b) if pal is None else tuple(pal.col(b)))
    dark = {}
    for (x, y), (pal, b) in pic.px.items():
        if pal is not None and b not in ('o', 'i'):
            dark[(x, y)] = tuple(pal.col(4))
    for (x, y), (pid, col) in cells.items():
        c = col
        if pid < TOP:
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = cells.get((x + a, y + b))
                if n is None:
                    c = OUT
                    break
                if n[0] < pid and n[0] < TOP and (a, b) != (0, -1):
                    c = dark.get((x, y), col)
        X = 2 * ax - 1 - x if mirror else x
        if 0 <= X < pic.W and 0 <= y < pic.H:
            px[X, y] = c + (255,)
    return im


class Rig:
    """Parts placed in 3D, drawn back to front for a view."""

    def __init__(self, pic, view, cx=GX, gy=GY, tilt=0.45):
        self.pic, self.view, self.cx, self.gy, self.tilt = pic, view, cx, gy, tilt
        a = math.radians(ANGLE[view])
        self.ca, self.sa = math.cos(a), math.sin(a)
        self.q = []

    def P(self, x, y, z):
        wx = x * self.ca + y * self.sa
        d = -x * self.sa + y * self.ca
        return (self.cx + wx, self.gy - z + d * self.tilt, d)

    def faces(self, centre, point, slack=0.1):
        """Whether a point on a round part faces us."""
        nx, ny = point[0] - centre[0], point[1] - centre[1]
        return -nx * self.sa + ny * self.ca > -slack * (abs(nx) + abs(ny) + 1e-6)

    def ball(self, c, rx, ry, pal, side=None, deco=None, bias=0.0, light=0, shape=None):
        x, y, d = self.P(*c)
        side = rx if side is None else side
        w = max(0.6, math.hypot(rx * self.ca, side * self.sa))
        self.q.append((d + bias, lambda: self._ball(x, y, w, ry, pal, deco, light, shape)))

    def _ball(self, x, y, w, ry, pal, deco, light, shape):
        m = set(shape(x, y, w, ry)) if shape else set(D.ell(x, y, w, ry))
        c = solid(self.pic, m, pal, light)
        if deco:
            deco(c, x, y, w, ry)

    def limb(self, pts, r0, r1, pal, deco=None, bias=0.0, light=0):
        sp = [self.P(*p) for p in pts]
        d = sum(p[2] for p in sp) / len(sp) + bias
        self.q.append((d, lambda: self._limb([(p[0], p[1]) for p in sp], r0, r1, pal, deco, light)))

    def _limb(self, pts, r0, r1, pal, deco, light):
        c = solid(self.pic, set(D.tube(pts, r0, r1)), pal, light)
        if deco:
            deco(c, pts)

    def poly(self, pts3, pal, bias=0.0, light=0, deco=None):
        sp = [self.P(*p) for p in pts3]
        d = sum(p[2] for p in sp) / len(sp) + bias
        self.q.append((d, lambda: self._poly([(p[0], p[1]) for p in sp], pal, light, deco)))

    def _poly(self, pts, pal, light, deco):
        c = solid(self.pic, set(D.poly(pts)), pal, light)
        if deco:
            deco(c, pts)

    def px(self, c, col, centre=None, bias=0.5):
        """One pixel at a body point (an eye, a tooth), where it faces us."""
        if centre is not None and not self.faces(centre, c):
            return
        x, y, d = self.P(*c)

        def put():
            q = (round(x), round(y))
            if isinstance(col, D.Pal):
                self.pic.px[q] = (col, 4)
            else:
                self.pic.px[q] = (None, col)
                self.pic.part[q] = TOP
        self.q.append((d + bias, put))

    def later(self, c, fn, bias=0.0):
        x, y, d = self.P(*c)
        self.q.append((d + bias, lambda: fn(x, y)))

    def draw(self):
        for d, f in sorted(self.q, key=lambda e: e[0]):
            f()
        self.q = []


def eyes_of(im):
    """Where its ember eyes are (for the glow the game draws)."""
    px = im.load()
    return [(x, y) for y in range(im.height) for x in range(im.width) if px[x, y][3] and px[x, y][:3] in EMBER]


def frames_of(kind):
    """({anim: {dir: [images on the 160 x 160 canvas]}}, eyes, ms, canvas), as creatures.pack wants them."""
    draw, anims = MOBS[kind]
    frames, eyes, ms = {}, {}, {}
    for a, n, t in anims:
        frames[a], eyes[a], ms[a] = {}, {}, t
        cache = {}
        for d in DIR8:
            view, mir = VIEW[d]
            if (view, mir) not in cache:
                fs = []
                for i in range(n):
                    small = lined(draw(view, a, i / n, i), mir)
                    big = Image.new('RGBA', CANVAS[:2])
                    big.alpha_composite(small, (CANVAS[2] - GX, CANVAS[3] - GY))
                    fs.append(big)
                cache[(view, mir)] = fs
            frames[a][d] = cache[(view, mir)]
            eyes[a][d] = [eyes_of(f) for f in frames[a][d]]
    base = 'idle' if 'idle' in frames else 'fly'
    frames['hurt'] = {d: cp.hurt(fs[0]) for d, fs in frames[base].items()}
    eyes['hurt'] = {d: [p[0], [(x - 1, y) for x, y in p[0]], [(x + 1, y) for x, y in p[0]], p[0]] for d, p in eyes[base].items()}
    ms['hurt'] = 70
    for d, fs in frames['death'].items():                # after the fall it goes to smoke
        smoke = cp.death(fs[-1], sum(map(ord, kind)))
        frames['death'][d] = fs + smoke[2:]
        eyes['death'][d] = eyes['death'][d] + [[]] * 4
    return frames, eyes, ms, CANVAS


# ---------------------------------------------------------------------------
# slimes: a blob that squashes and stretches; each its own sort
# ---------------------------------------------------------------------------
def slime_pose(anim, t, i, n):
    p = dict(sq=0.0, hop=0.0, lean=0.0, open=0.0, fade=0.0)
    if anim == 'idle':
        p['sq'] = math.sin(2 * math.pi * t) * 0.08
    elif anim == 'run':
        u = t % 1
        p['hop'] = max(0.0, math.sin(2 * math.pi * u)) * 4
        p['sq'] = -math.sin(2 * math.pi * u) * 0.18
        p['lean'] = 1.5
    elif anim == 'attack':
        u = [0, 0.4, 0.8, 1.0, 1.0, 0.6, 0.2, 0][i]
        p['sq'] = 0.2 - u * 0.45 if i < 3 else -0.15
        p['hop'] = u * 2 if i >= 3 else 0
        p['lean'] = u * 3
        p['open'] = 1.0 if 2 <= i <= 5 else 0.0
    elif anim == 'death':
        u = i / max(1, n - 1)
        p['sq'] = 0.45 * u
        p['fade'] = u
    return p


def blob(r, size, pal, p, deco=None, z=0.0):
    """The slime's body: a dome that flattens and widens as it squashes."""
    sq = p['sq']
    rx = size * (1 + sq * 0.8)
    rz = size * (0.82 - sq)
    c = (0, p['lean'], rz + p['hop'] + z)

    def shape(x, y, w, ry):
        m = set(D.ell(x, y, w, ry, p=2.2))
        bot = max(q[1] for q in m)
        return {q for q in m if q[1] <= bot - 1} | {(q[0], bot - 1) for q in m if q[1] == bot}
    def gloss(cells, x, y, w, ry):
        # a glossy blob: a bright shine at its upper left, a lit rim, its lower third deeper
        bot = max(q[1] for q in cells)
        for q in cells:
            if q[1] > bot - ry * 0.55 and cells[q] == 2:
                r.pic.paint([q], pal, 3)
        sx, sy = round(x - w * 0.45), round(y - ry * 0.45)
        for q in ((sx, sy), (sx + 1, sy), (sx, sy + 1), (sx + 2, sy - 1)):
            if q in cells:
                r.pic.px[q] = (None, (250, 252, 244))
                r.pic.part[q] = TOP
        if deco:
            deco(cells, x, y, w, ry)
    r.ball(c, rx, rz, pal, side=rx * 0.9, shape=shape, deco=gloss)
    return c, rx, rz


MURK, MURK_D = P(0.28, 0.38, 0.55), P(0.3, 0.42, 0.4)
SKULL = P(0.12, 0.12, 0.88)


def murk_slime(view, anim, t, i):
    pic = D.Pic(W, H)
    r = Rig(pic, view)
    n = {'idle': 4, 'run': 6, 'attack': 8, 'death': 6}[anim]
    p = slime_pose(anim, t, i, n)
    c, rx, rz = blob(r, 7.5, MURK, p)
    x, y, z = c
    # a skull sunk inside it, seen through the murk (only from the front and the sides)
    r.ball((x, y + rx * 0.35, z - 0.5), 2.6, 2.4, SKULL, bias=0.3)
    for s in (-1, 1):
        r.px((x + s * 1.0, y + rx * 0.35 + 2.4, z - 0.2), (40, 50, 40), (x, y + rx * 0.35, z - 0.5), bias=0.4)
    # bubbles rising in it, and weed on its crown
    for k in range(3):
        q = (t + k / 3) % 1
        r.px((x + (k - 1) * 2.5, y + rx * 0.6, z - rz * 0.6 + q * rz * 1.4), (190, 230, 170), (x, y, z), bias=0.5)
    r.poly([(x - 1, y, z + rz - 0.5), (x + 1, y, z + rz - 0.5), (x + 2, y - 1, z + rz + 2.5)], P(0.3, 0.55, 0.45), bias=0.2)
    if p['open']:
        r.ball((x, y + rx * 0.8, z - rz * 0.4), 2.4, 1.4, P(0.32, 0.5, 0.25), side=0.4, bias=0.6)       # its gulping mouth
    for s in (-1, 1):
        r.px((x + s * 2.6, y + rx * 0.85, z + rz * 0.2), EMBER[1], (x, y, z), bias=0.7)
    r.draw()
    return pic


INK, INK_D = P(0.74, 0.25, 0.2), P(0.75, 0.25, 0.12)


def ink_slime(view, anim, t, i):
    pic = D.Pic(W, H)
    r = Rig(pic, view)
    n = {'idle': 4, 'run': 6, 'attack': 8, 'death': 6}[anim]
    p = slime_pose(anim, t, i, n)
    c, rx, rz = blob(r, 7.0, INK, p)
    x, y, z = c
    r.ball((x, y, 0.2), rx * 1.25, 1.4, INK_D, side=rx * 1.1, bias=-5)       # the puddle it leaves
    for k in range(5):                                              # drips running down its sides
        a = k / 5 * 2 * math.pi + 0.3
        L = 2 + (k % 3) + (math.sin(2 * math.pi * t + k) * 0.8)
        top = (x + math.cos(a) * rx * 0.85, y + math.sin(a) * rx * 0.85, z - rz * 0.1)
        r.limb([top, (top[0], top[1], max(0.6, top[2] - L))], 0.9, 0.7, INK, bias=0.05)
    for (ex, ez) in ((-3, 1.5), (2.5, 2.5), (0, -0.5), (-1.2, 4), (3.6, -0.2)):       # many small eyes
        r.px((x + ex, y + rx * 0.9, z + ez), (236, 220, 255) if (ex + ez) % 2 else EMBER[1], (x, y, z), bias=0.6)
    if p['open']:                                                   # it spits a gob of ink
        k = i - 2
        r.ball((x, y + rx + 2 + k * 3.5, z + 1 - k * 0.6), 1.6, 1.4, INK, bias=2)
    r.draw()
    return pic


CINDER, CRUST = P(0.06, 0.85, 0.9), P(0.04, 0.22, 0.34)
CINDER_EMB = [(255, 240, 160), (255, 170, 60)]


def cinder_slime(view, anim, t, i):
    pic = D.Pic(W, H)
    r = Rig(pic, view)
    n = {'idle': 4, 'run': 6, 'attack': 8, 'death': 6}[anim]
    p = slime_pose(anim, t, i, n)
    def cracks(cells, cx_, cy_, w, ry):
        # molten cracks branching over its crust, hottest at their middles
        from lib.draw2d import _h
        for k in range(5):
            a = k / 5 * 2 * math.pi + i * 0.15
            x0, y0 = cx_, cy_ - ry * 0.1
            x1, y1 = cx_ + math.cos(a) * w * 0.95, cy_ + math.sin(a) * ry * 0.95
            for j, q in enumerate(D.line((round(x0), round(y0)), (round(x1), round(y1)))):
                q = (q[0] + (1 if _h(q[0], q[1], k) > 0.7 else 0), q[1])
                if q in cells:
                    r.pic.px[q] = (None, CINDER_EMB[0] if j < 2 else CINDER_EMB[1])
                    r.pic.part[q] = TOP
    c, rx, rz = blob(r, 7.0, CRUST, p, deco=cracks)
    x, y, z = c
    for s in (-1, 1):
        r.px((x + s * 2.4, y + rx * 0.85, z + 1.2), CINDER_EMB[0], (x, y, z), bias=0.7)
    if p['open'] or anim == 'attack' and i in (3, 4, 5):            # it erupts sparks
        for k in range(6):
            a = k / 6 * 2 * math.pi
            hgt = (i - 2) * 2.5
            r.px((x + math.cos(a) * 3, y + math.sin(a) * 3, z + rz + hgt + (k % 2) * 2), CINDER_EMB[k % 2], bias=3)
    r.draw()
    return pic


SLIME_ANIMS = [('idle', 4, 200), ('run', 6, 90), ('attack', 8, 80), ('death', 6, 100)]
MOBS['murk-slime'] = (murk_slime, SLIME_ANIMS)
MOBS['ink-slime'] = (ink_slime, SLIME_ANIMS)
MOBS['cinder-slime'] = (cinder_slime, SLIME_ANIMS)


# ---------------------------------------------------------------------------
# flyers
# ---------------------------------------------------------------------------
def fly_pose(anim, t, i, n):
    p = dict(flap=math.sin(2 * math.pi * t), z=13 + math.sin(2 * math.pi * t) * 1.2, dive=0.0, open=0.0, fall=0.0, spin=0.0)
    if anim == 'attack':
        u = [0, -0.3, -0.5, 0.6, 1.0, 1.0, 0.5, 0][i]
        p['dive'] = max(0.0, u)
        p['z'] = 13 - max(0.0, u) * 6 + max(0.0, -u) * 3
        p['flap'] = 1.0 if u < 0 else -0.6
        p['open'] = 1.0 if u > 0.5 else 0.0
    elif anim == 'death':
        u = i / max(1, n - 1)
        p['fall'] = u
        p['z'] = 13 * (1 - u) + 1
        p['flap'] = -0.8 + u * 0.4
    return p


def wing(r, s, z, root_y, span, chord, flap, pal, struts=None, fringe=None, bias=0.0, dip=0.0):
    """A wing on side s: its leading edge from the shoulder to the tip, raised or lowered by flap, its trailing edge
    scalloped between the fingers."""
    a = 0.55 + flap * 0.7                                            # held in a raised V, beating up and down
    tip = (s * span * math.cos(a), root_y - chord * 0.2, z + span * math.sin(a))
    mid = (s * span * 0.55 * math.cos(a), root_y + 0.4, z + span * 0.55 * math.sin(a) + 0.5)
    # the trailing edge level with the leading edge (the wing seen spread from above in every view), scalloped
    back = [(s * span * 0.95 * math.cos(a), root_y - chord * 0.8, z + span * 0.95 * math.sin(a)),
            (s * span * 0.78 * math.cos(a), root_y - chord * 0.75 + dip * 0.4, z + span * 0.78 * math.sin(a)),
            (s * span * 0.6 * math.cos(a), root_y - chord, z + span * 0.6 * math.sin(a)),
            (s * span * 0.42 * math.cos(a), root_y - chord * 0.8 + dip * 0.4, z + span * 0.42 * math.sin(a)),
            (s * span * 0.25 * math.cos(a), root_y - chord * 0.9, z + span * 0.25 * math.sin(a))]
    pts = [(s * 0.8, root_y + 0.6, z), mid, tip] + back + [(s * 0.8, root_y - chord * 0.5, z)]
    def deco(c, sp):
        if struts:
            for k in (0.35, 0.65, 0.95):
                a2 = (s * span * k * math.cos(a), root_y - chord * 0.9, z + span * k * math.sin(a))
                p0, p1 = r.P(s * 0.8, root_y + 0.4, z), r.P(*a2)
                for q in D.line((round(p0[0]), round(p0[1])), (round(p1[0]), round(p1[1]))):
                    if q in c:
                        r.pic.paint([q], pal, 4)
        if fringe:
            fringe(c)
    r.poly(pts, pal, bias=bias, deco=deco)


CROW, CROW_D, BEAK = P(0.74, 0.25, 0.3), P(0.75, 0.3, 0.2), P(0.1, 0.5, 0.75)


def shadow_crow(view, anim, t, i):
    pic = D.Pic(W, H)
    r = Rig(pic, view, tilt=0.85)                                  # seen from above: the wings spread to us
    n = {'fly': 6, 'attack': 8, 'death': 6}[anim]
    p = fly_pose(anim, t, i, n)
    z = p['z']
    pitch = p['dive'] * 2
    for s in (-1, 1):
        wing(r, s, z + 1, 0.5, 10, 7, p['flap'], CROW if s > 0 else CROW_D, bias=-0.5 if s < 0 else 0.6,
             fringe=lambda c: [r.pic.paint([q], CROW, 4) for q in c if (q[0] + q[1]) % 3 == 0 and c[q] >= 2])
    r.poly([(-1.4, -3, z + 0.5), (1.4, -3, z + 0.5), (2.4, -7.5, z + 0.8 + pitch), (0, -6.5, z + 1 + pitch), (-2.4, -7.5, z + 0.8 + pitch)], CROW_D, bias=-0.6)   # tail fan
    r.ball((0, -0.5, z), 3.2, 3.0, CROW, side=4.6)
    hc = (0, 3.8, z + 2.2 - pitch)
    r.ball(hc, 2.6, 2.5, CROW)
    bo = p['open'] * 0.8
    r.poly([(-0.8, 5.0, z + 2.0 - pitch), (0.8, 5.0, z + 2.0 - pitch), (0, 8.2, z + 1.0 - pitch * 1.4)], BEAK, bias=0.4)
    if bo:
        r.poly([(-0.6, 5.0, z + 1.0 - pitch), (0.6, 5.0, z + 1.0 - pitch), (0, 7.6, z - 0.4 - pitch * 1.6)], BEAK, bias=0.35)
    for s in (-1, 1):
        r.px((s * 1.2, 5.2, z + 2.6 - pitch), EMBER[0], hc, bias=0.9)
    r.draw()
    return pic


BAT, BAT_D, BAT_W = P(0.6, 0.25, 0.62), P(0.62, 0.3, 0.44), P(0.58, 0.22, 0.78)
ICICLE = (214, 240, 255)


def ice_bat(view, anim, t, i):
    pic = D.Pic(W, H)
    r = Rig(pic, view, tilt=0.85)                                  # seen from above: the wings spread to us
    n = {'fly': 6, 'attack': 8, 'death': 6}[anim]
    p = fly_pose(anim, t, i, n)
    z = p['z']

    def icicles(c):
        if not c:
            return
        cols = {}
        for (x, y) in c:
            cols[x] = max(cols.get(x, y), y)
        for x, y in cols.items():
            if x % 3 == 0:
                for k in range(1 + (x % 2)):
                    r.pic.px[(x, y + 1 + k)] = (None, ICICLE)
                    r.pic.part[(x, y + 1 + k)] = TOP
    for s in (-1, 1):
        wing(r, s, z + 0.5, 0, 11, 8, p['flap'], BAT_W if s > 0 else BAT_D, struts=True, fringe=icicles, bias=-0.5 if s < 0 else 0.6, dip=1.5)
    r.ball((0, 0, z), 3.0, 3.6, BAT, side=2.6)
    hc = (0, 1.4, z + 3.2)
    for s in (-1, 1):
        r.poly([(s * 0.4, 1.0, z + 4.4), (s * 2.8, 0.8, z + 4.0), (s * 2.2, 0.4, z + 8.6)], BAT if s > 0 else BAT_D, bias=-0.2)
    r.ball(hc, 2.0, 1.8, BAT)
    for s in (-1, 1):
        r.px((s * 0.9, 3.2, z + 3.6), EMBER[1] if False else (150, 230, 255), hc, bias=0.9)
        r.px((s * 0.5, 3.2, z + 2.0), (250, 250, 255), hc, bias=0.95)            # fangs
    r.draw()
    return pic


MOTH, MOTH_D, PAGEW = P(0.1, 0.25, 0.55), P(0.1, 0.28, 0.4), P(0.12, 0.12, 0.94)


def ink_moth(view, anim, t, i):
    pic = D.Pic(W, H)
    r = Rig(pic, view, tilt=0.85)                                  # seen from above: the wings spread to us
    n = {'fly': 6, 'attack': 8, 'death': 6}[anim]
    p = fly_pose(anim, t, i, n)
    z = p['z']

    def page(c):
        # lines of writing across the wing, and an ink eye-spot
        if not c:
            return
        ys = sorted({q[1] for q in c})
        for q in c:
            if (q[1] - ys[0]) % 2 == 1 and c[q] == 2:
                r.pic.paint([q], PAGEW, 3)
        xs = [q[0] for q in c]
        ex, ey = round(sum(xs) / len(xs)), ys[len(ys) // 2]
        for q in ((ex, ey), (ex + 1, ey), (ex, ey + 1), (ex + 1, ey + 1)):
            if q in c:
                r.pic.px[q] = (None, (30, 22, 40))
                r.pic.part[q] = TOP
        if (ex, ey) in c:
            r.pic.px[(ex, ey)] = (None, (200, 160, 255))
    for s in (-1, 1):                                               # fore and hind wings
        wing(r, s, z + 1, 0.8, 12, 8, p['flap'], PAGEW, fringe=page, bias=-0.5 if s < 0 else 0.6)
        wing(r, s, z - 0.5, -2.5, 9, 6, p['flap'] * 0.8, PAGEW.darker(0.1), fringe=page, bias=-0.6 if s < 0 else 0.5)
    r.ball((0, -0.5, z), 2.0, 2.0, MOTH, side=4.6)
    hc = (0, 3.2, z + 1.0)
    r.ball(hc, 2.0, 1.9, MOTH)
    for s in (-1, 1):                                               # feathery antennae
        r.limb([(s * 0.5, 3.2, z + 2.0), (s * 2.0, 4.6, z + 4.4), (s * 3.2, 4.0, z + 5.6)], 0.5, 0.4, MOTH_D, bias=0.2)
        r.px((s * 0.9, 4.2, z + 1.2), (200, 160, 255), hc, bias=0.9)
    if anim == 'attack' and 3 <= i <= 6:                            # a burst of ink dust
        for k in range(8):
            a = k / 8 * 2 * math.pi
            rr = (i - 2) * 2.5
            r.px((math.cos(a) * rr, 3 + math.sin(a) * rr, z - 1 + (k % 2)), (60, 40, 90) if k % 2 else (150, 110, 200), bias=3)
    r.draw()
    return pic


IRONL, GLASSL = P(0.6, 0.15, 0.45), P(0.5, 0.25, 0.4)
GHOST = [(220, 255, 240), (140, 240, 210), (70, 180, 170)]
WEED = P(0.38, 0.5, 0.5)


def drowned_lantern(view, anim, t, i):
    pic = D.Pic(W, H)
    r = Rig(pic, view)
    K = 1.5                                                         # it is drawn half again as big
    n = {'fly': 6, 'attack': 8, 'death': 6}[anim]
    p = fly_pose(anim, t, i, n)
    z = p['z'] - 1
    tilt = math.sin(2 * math.pi * t) * 0.8 if anim != 'death' else p['fall'] * 3
    flare = 1.0 if anim == 'attack' and 3 <= i <= 5 else 0.0
    # chain hanging above, broken
    for k in range(4):
        r.ball((tilt * k * 0.2, 0, z + (9 + k * 1.6) * K), 0.9, 1.0, IRONL, bias=-1)
    r.poly([(-4.5, -4.5, z + 11), (4.5, -4.5, z + 11), (4.5, 4.5, z + 11), (-4.5, 4.5, z + 11), (0, 0, z + 14)], IRONL, bias=-0.8)   # its cap
    # the glass with the ghost flame inside
    r.ball((0, 0, z + 5.2), 4.8, 6.0, GLASSL, side=4.8, bias=0,
           deco=lambda c, x, y, w, ry: [r.pic.paint([q], GLASSL, 1) for q in c if (q[0] - round(x)) % 3 == 0])
    fh = 3.4 + flare * 3 + math.sin(2 * math.pi * t * 2) * 0.5
    def flame(x, y):
        cells = {}
        for k in range(int(fh * 2) + 1):
            yy = round(y - k)
            w = max(0, round((fh * 2 - k) / 3.5))
            for dx in range(-w, w + 1):
                cells[(round(x) + dx, yy)] = GHOST[0] if abs(dx) < w - 0.5 or w == 0 else GHOST[1]
        for q, col in cells.items():
            r.pic.px[q] = (None, col)
            r.pic.part[q] = TOP
        r.pic.px[(round(x) - 1, round(y - 1))] = (None, (30, 60, 60))           # the face in the flame
        r.pic.px[(round(x) + 1, round(y - 1))] = (None, (30, 60, 60))
    r.later((0, 0.1, z + 2.0), flame, bias=0.5)
    # the iron cage over the glass
    for k in range(4):
        a = k / 4 * 2 * math.pi + math.pi / 4
        r.limb([(math.cos(a) * 4.8, math.sin(a) * 4.8, z + 11), (math.cos(a) * 5.1, math.sin(a) * 5.1, z + 0.3)], 0.7, 0.7, IRONL, bias=0.1)
    r.poly([(-4.5, -4.5, z), (4.5, -4.5, z), (4.5, 4.5, z), (-4.5, 4.5, z)], IRONL, bias=-0.3)
    for k in range(3):                                              # seaweed trailing from its base
        sway = math.sin(2 * math.pi * t + k) * 1.2
        r.limb([((k - 1) * 2.4, 0.5, z - 0.2), ((k - 1) * 2.6 + sway, 0.5, z - 3.5), ((k - 1) * 2.4 + sway * 1.5, 0.5, z - 6.5 - k)], 0.8, 0.5, WEED, bias=0.2)
    if flare:
        for k in range(10):
            a = k / 10 * 2 * math.pi
            rr = 6 + (i - 3) * 2
            r.px((math.cos(a) * rr, math.sin(a) * rr * 0.6, z + 3.5 + math.sin(a) * rr * 0.4), GHOST[1], bias=3)
    r.draw()
    return pic


FLY_ANIMS = [('fly', 6, 90), ('attack', 8, 75), ('death', 6, 100)]
MOBS['shadow-crow'] = (shadow_crow, FLY_ANIMS)
MOBS['ice-bat'] = (ice_bat, FLY_ANIMS)
MOBS['ink-moth'] = (ink_moth, FLY_ANIMS)
MOBS['drowned-lantern'] = (drowned_lantern, [('fly', 6, 120), ('attack', 8, 80), ('death', 6, 100)])


def bez3(a, b, c, n):
    """n+1 points along a quadratic curve in 3D."""
    return [tuple((1 - u) ** 2 * a[k] + 2 * (1 - u) * u * b[k] + u * u * c[k] for k in range(3)) for u in (j / n for j in range(n + 1))]


def ground_pose(anim, t, i, n):
    p = dict(step=0.0, bob=0.0, strike=0.0, fall=0.0, ph=2 * math.pi * t)
    if anim == 'idle':
        p['bob'] = math.sin(2 * math.pi * t) * 0.4
    elif anim == 'run':
        p['step'] = math.sin(2 * math.pi * t)
        p['bob'] = abs(math.sin(2 * math.pi * t)) * 0.8
    elif anim == 'attack':
        p['strike'] = [0, -0.4, -0.7, 0.6, 1.0, 1.0, 0.5, 0][i]
    elif anim == 'death':
        p['fall'] = i / max(1, n - 1)
    return p


GROUND_ANIMS = [('idle', 4, 180), ('run', 6, 90), ('attack', 8, 75), ('death', 6, 100)]


# ---- the bramble snake: a coiling body of twisted vines, thorns, a hood of leaves
VINE2, VINE2_D, LEAF2 = P(0.25, 0.5, 0.62), P(0.22, 0.5, 0.42), P(0.3, 0.6, 0.78)
THORN2 = P(0.1, 0.25, 0.8)


def bramble_snake(view, anim, t, i):
    pic = D.Pic(W, H)
    r = Rig(pic, view)
    n = {'idle': 4, 'run': 6, 'attack': 8, 'death': 6}[anim]
    p = ground_pose(anim, t, i, n)
    st = p['strike']
    ph = p['ph'] * (2 if anim == 'run' else 0.5)
    pts = []
    N = 16
    for k in range(N):
        u = k / (N - 1)
        y = -11 + u * 18 + max(0.0, st) * u * 7 - max(0.0, -st) * u * 2
        x = math.sin(ph + u * 6) * 4 * (1 - u * 0.7) * (1 - p['fall'] * 0.5)
        rise = max(0.0, (u - 0.62) / 0.38)
        z = 2.2 + rise * (11 - max(0.0, st) * 7 + max(0.0, -st) * 2) * (1 - p['fall'])
        pts.append((x, y, z))
    for k, q in enumerate(pts):                                      # its body, segment by segment
        rad = 1.8 + 1.4 * math.sin(math.pi * min(1, k / (N - 3)))
        r.ball(q, rad, rad * 0.9, VINE2,
               deco=(lambda c, x, y, w, ry: [r.pic.paint([q2], VINE2, 3) for q2 in c if (q2[0] + q2[1]) % 4 == 0]) if k % 2 else None)
        if k % 3 == 1 and k < N - 2:
            r.poly([(q[0] - 0.5, q[1], q[2] + rad * 0.6), (q[0] + 0.5, q[1], q[2] + rad * 0.6), (q[0] + 0.4, q[1] - 0.4, q[2] + rad + 1.8)], THORN2, bias=0.05)
    hx, hy, hz = pts[-1]
    for s in (-1, 1):                                               # the hood of leaves
        r.poly([(hx + s * 0.8, hy - 1.2, hz + 0.6), (hx + s * 5.0, hy - 2.0, hz + 2.0), (hx + s * 3.8, hy - 0.6, hz - 2.4)], LEAF2, bias=-0.1)
    r.ball((hx, hy + 0.8, hz + 0.3), 2.8, 2.2, VINE2)
    r.ball((hx, hy + 2.6, hz - 0.2), 1.8, 1.4, VINE2, bias=0.1)
    if anim == 'attack' and st > 0.5:
        r.poly([(hx - 1, hy + 2.4, hz - 0.2), (hx + 1, hy + 2.4, hz - 0.2), (hx, hy + 3.6, hz - 1.6)], P(0.97, 0.6, 0.6), bias=0.5)
    r.px((hx, hy + 3.0, hz - 0.6), (200, 60, 60), (hx, hy, hz), bias=0.8)                       # its tongue
    for s in (-1, 1):
        r.px((hx + s * 1.0, hy + 2.0, hz + 0.8), EMBER[1], (hx, hy, hz), bias=0.9)
    r.draw()
    return pic


MOBS['bramble-snake'] = (bramble_snake, GROUND_ANIMS)


# ---- the fog crab: a broad barnacled shell, eyes on stalks, a big claw, mist round its legs
CRAB, CRAB_D, BARN = P(0.55, 0.25, 0.55), P(0.58, 0.3, 0.4), P(0.12, 0.1, 0.85)
MIST = P(0.55, 0.06, 0.92)


def fog_crab(view, anim, t, i):
    pic = D.Pic(W, H)
    r = Rig(pic, view)
    n = {'idle': 4, 'run': 6, 'attack': 8, 'death': 6}[anim]
    p = ground_pose(anim, t, i, n)
    st = p['strike']
    z0 = 4.5 + p['bob'] - p['fall'] * 2
    for s in (-1, 1):                                               # three legs a side, jointed, scuttling
        for k in range(3):
            y = -2.5 + k * 2.2
            ph = math.sin(p['ph'] * 2 + k * 2 + (0 if s > 0 else math.pi)) * (1.2 if anim == 'run' else 0)
            r.limb([(s * 4.5, y, z0), (s * 7.5, y + ph * 0.5, z0 + 1.6), (s * 9.0, y + ph, 0.4)], 0.8, 0.5, CRAB if s > 0 else CRAB_D)
    r.ball((0, 0, z0 + 0.6), 6.6, 3.6, CRAB, side=5.2,
           deco=lambda c, x, y, w, ry: [r.pic.paint([q], CRAB, 1) for q in c if q[1] < round(y - ry * 0.3) and c[q] == 2])
    for (bx, by) in ((-3, -1.5), (2.4, -2.5), (0.5, 1.0), (-1.6, 2.0), (3.6, 0.6)):          # barnacles
        r.ball((bx, by, z0 + 3.6), 1.0, 0.8, BARN, bias=0.2)
    for s in (-1, 1):                                               # eyes on stalks
        r.limb([(s * 1.6, 4.4, z0 + 2.4), (s * 1.9, 5.0, z0 + 5.0)], 0.45, 0.45, CRAB_D, bias=0.3)
        r.ball((s * 1.9, 5.0, z0 + 5.4), 0.9, 0.9, P(0.1, 0.1, 0.1), bias=0.35)
        r.px((s * 1.9, 5.6, z0 + 5.6), EMBER[0], (s * 1.9, 5.0, z0 + 5.4), bias=0.9)
    for s in (-1, 1):                                               # claws: the near one big, raised to pinch
        big = 1.3 if s > 0 else 0.8
        lift = max(0.0, st) * 4 if s > 0 else 0
        sh = (s * 4.5, 4.0, z0 + 0.5)
        hand = (s * 6.5, 8.0 + max(0.0, st) * 2, z0 + 1.5 + lift)
        r.limb([sh, (s * 6.4, 6.0, z0 + 1.0 + lift * 0.5), hand], 1.0 * big, 0.9 * big, CRAB if s > 0 else CRAB_D, bias=0.3)
        gap = 0.4 + (1.2 if (st > 0.4 and s > 0 and i % 2 == 0) else 0)
        r.poly([(hand[0] - 1.2 * big, hand[1], hand[2] + 0.2), (hand[0] + 1.2 * big, hand[1], hand[2] + 0.2), (hand[0], hand[1] + 3 * big, hand[2] + gap + 0.6)], CRAB, bias=0.4)
        r.poly([(hand[0] - 1.0 * big, hand[1], hand[2] - 0.2), (hand[0] + 1.0 * big, hand[1], hand[2] - 0.2), (hand[0], hand[1] + 2.4 * big, hand[2] - gap)], CRAB_D, bias=0.38)
    for k in range(4):                                              # fog curling round its feet
        q = (t + k / 4) % 1
        r.ball((math.cos(k * 1.7) * 7, math.sin(k * 1.7) * 4, 0.5 + q * 2), 1.6 * (1 - q) + 0.6, 0.8, MIST, bias=1.5 if k % 2 else -1.5)
    r.draw()
    return pic


MOBS['fog-crab'] = (fog_crab, GROUND_ANIMS)


# ---- the sand scorpion: squat, banded sand-tan, a thick tail and a dark sting
SAND, SAND_D, BAND = P(0.1, 0.4, 0.78), P(0.08, 0.45, 0.58), P(0.06, 0.45, 0.38)


def sand_scorpion(view, anim, t, i):
    pic = D.Pic(W, H)
    r = Rig(pic, view)
    n = {'idle': 4, 'run': 6, 'attack': 8, 'death': 6}[anim]
    p = ground_pose(anim, t, i, n)
    st = p['strike']
    z0 = 3.6 - p['fall'] * 1.5
    for s in (-1, 1):                                               # four legs a side, jointed
        for k in range(4):
            y = -3 + k * 2.2
            ph = math.sin(p['ph'] * 2 + k * 1.6 + (0 if s > 0 else math.pi)) * (1.4 if anim == 'run' else 0)
            r.limb([(s * 3.0, y, z0), (s * 6.2, y + ph * 0.4, z0 + 2.2), (s * 8.4, y + ph - 0.6, 0.4)], 0.8, 0.55, SAND if s > 0 else SAND_D)
    for k in range(4):                                              # banded plates down its back
        r.ball((0, -k * 2.6, z0 + 0.8), 4.2 - k * 0.45, 2.6, SAND if k % 2 == 0 else BAND, side=1.9)
    r.ball((0, 3.0, z0 + 0.8), 3.8, 2.6, SAND, side=2.8)            # the head-plate
    seg = bez3((0, -9, z0 + 1.5), (0, -15 + st * 4, z0 + 11), (0, -5 + st * 14, z0 + 14 - st * 6), 8)
    for k, q in enumerate(seg[1:]):                                 # its thick tail, arching over
        r.ball(q, 2.3 - k * 0.15, 2.0 - k * 0.12, SAND if k % 2 else BAND)
    tip = seg[-1]
    r.poly([(tip[0] - 1.1, tip[1], tip[2] + 0.5), (tip[0] + 1.1, tip[1], tip[2] + 0.5), (tip[0], tip[1] + 3.4, tip[2] - 2.2)], P(0.75, 0.3, 0.2), bias=0.2)
    if st > 0.6:
        r.px((tip[0], tip[1] + 3.8, tip[2] - 2.8), (190, 255, 120), tip, bias=0.5)      # venom
    for s in (-1, 1):                                               # pincers, snapping when it strikes
        cl = (s * 4.8, 7.4 + max(0.0, st) * 2, z0 + 1.0)
        r.limb([(s * 2.2, 4.4, z0 + 0.8), (s * 4.4, 5.6, z0 + 1.4), cl], 1.0, 1.0, SAND if s > 0 else SAND_D, bias=0.3)
        gap = 0.8 if (st > 0.4 and i % 2 == 0) else 0.2
        r.poly([(cl[0] - 1.6, cl[1], cl[2] + 0.4), (cl[0] + 1.6, cl[1], cl[2] + 0.4), (cl[0] - s * 0.4, cl[1] + 3.2, cl[2] + gap + 0.4)], SAND if s > 0 else SAND_D, bias=0.35)
        r.poly([(cl[0] - 1.2, cl[1], cl[2] - 0.2), (cl[0] + 1.2, cl[1], cl[2] - 0.2), (cl[0] + s * 0.4, cl[1] + 2.4, cl[2] - gap)], BAND, bias=0.34)
        r.px((s * 0.9, 5.6, z0 + 2.0), (40, 20, 20), (0, 3.0, z0 + 0.8), bias=0.9)
    r.draw()
    return pic


MOBS['sand-scorpion'] = (sand_scorpion, GROUND_ANIMS)
