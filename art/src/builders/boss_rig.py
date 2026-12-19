"""Eight bosses redrawn from references (2026-12-19), each its own creature, in eight views with its attacks:
the Gloomhound Alpha (a hunched shadow wolf with a flame mane, a red collar and a gold bell), the Bramblebeast (a
bison carrying a thicket on its hump), the Avalanche Troll (a yeti), the Thornwall (a tortoise whose shell is a
hedge), the Cinder Golem (rock and slag round a furnace heart), the Echo (a hooded wraith with a cracked bell), the
Codex (a chained grimoire with an eye) and the Thornmother (a dryad crowned with thorns, rooted in her own skirt).

They are drawn the way the mobs are (mob_drawn): parts placed in 3D, turned to the view, drawn back to front at the
cast's own pixel size, flat tones, the dark line round the silhouette only; here at k times a mob's scale.
"""
import math

from lib import draw2d as D
from builders import mob_drawn as MD
from builders.mob_drawn import P, EMBER, bez3, quad, quad_pose, TOP

DIR8 = MD.DIR8
CANVAS = (128, 128, 64, 120)
BOSSES = {}


class BigRig(MD.Rig):
    """The mobs' rig, every length k times as long."""

    def __init__(self, pic, view, k, cx, gy):
        super().__init__(pic, view, cx, gy)
        self.k = k

    def P(self, x, y, z):
        return super().P(x * self.k, y * self.k, z * self.k)

    def ball(self, c, rx, ry, pal, side=None, bias=0.0, **kw):
        super().ball(c, rx * self.k, ry * self.k, pal, side=None if side is None else side * self.k, bias=bias * self.k, **kw)

    def limb(self, pts, r0, r1, pal, bias=0.0, **kw):
        super().limb(pts, r0 * self.k, r1 * self.k, pal, bias=bias * self.k, **kw)

    def poly(self, pts3, pal, bias=0.0, **kw):
        super().poly(pts3, pal, bias=bias * self.k, **kw)

    def px(self, c, col, centre=None, bias=0.5):
        super().px(c, col, centre, bias * self.k)

    def later(self, c, fn, bias=0.0):
        super().later(c, fn, bias * self.k)

    def near(self, s):
        """Whether the side s (-1 or 1, across the body) is the side towards us."""
        return -s * self.sa >= -0.01


def frames(draw, anims, k, canvas=CANVAS):
    W, H, cx, gy = canvas
    fr = {}
    for a, n, ms in anims:
        fr[a] = {}
        cache = {}
        for d in DIR8:
            view, mir = MD.VIEW[d]
            if (view, mir) not in cache:
                fs = []
                for i in range(n):
                    pic = D.Pic(W, H)
                    r = BigRig(pic, view, k, cx, gy)
                    draw(r, a, i / n, i, n)
                    r.draw()
                    fs.append(MD.lined(pic, mir, cx))
                cache[(view, mir)] = fs
            fr[a][d] = cache[(view, mir)]
    return fr, canvas, anims


def boss(name, draw, anims, k, canvas=CANVAS):
    BOSSES[name] = (draw, anims, k, canvas)


def build(name):
    draw, anims, k, canvas = BOSSES[name]
    return frames(draw, anims, k, canvas)


def ring(r, c, rad, col, step=0.35, squash=0.5):
    """A ring of light round a point on the ground or in the air (a howl, a toll)."""
    x, y, z = c
    for j in range(int(2 * math.pi / step)):
        a = j * step
        r.px((x + math.cos(a) * rad, y + math.sin(a) * rad, z + math.sin(a) * rad * squash * 0), col, bias=4)


# ===========================================================================
# the Gloomhound Alpha
# ===========================================================================
HOUND = P(0.74, 0.34, 0.46)
HOUND_D = P(0.76, 0.38, 0.3)
HOUND_MANE = P(0.79, 0.42, 0.8)
MANE_TIP = (226, 206, 255)
HOUND_MUZ = P(0.72, 0.2, 0.6)
COLLAR = P(0.99, 0.7, 0.82)
GOLD = P(0.12, 0.7, 0.98)
HOWL = (200, 180, 255)


def hound_head(spec):
    def fn(r, at, hc, p):
        x, y, z = hc
        hr = spec['head']
        up = p.get('up', 0.0)                                       # the howl: muzzle to the sky
        for s in (-1, 1):                                          # ears swept back, ragged
            r.poly([(x + s * 0.4, y - 0.4, z + hr * 0.6), (x + s * 3.0, y - 0.8, z + hr * 0.35),
                    (x + s * 2.2, y - 2.8 - up, z + hr * 2.2)], HOUND if r.near(s) else HOUND_D, bias=-0.4)
        r.ball((x, y, z), hr, hr * 0.9, HOUND)
        jaw = p['jaw']
        sn = spec['snout']
        tip = (x, y + hr * 0.4 + sn * (1 - up * 0.6), z - 0.8 + up * sn * 0.9)
        r.limb([(x, y + hr * 0.3, z - 0.2), tip], hr * 0.6, hr * 0.42, HOUND_MUZ, bias=0.3)
        if jaw:
            low = (x, y + hr * 0.3 + sn * 0.8 * (1 - up * 0.5), z - 2.6 + up * sn * 0.3)
            r.limb([(x, y + hr * 0.4, z - 1.2), low], hr * 0.42, hr * 0.3, HOUND_D, bias=0.25)
            for s in (-0.7, 0.7):
                r.px((x + s, low[1] - 0.6, low[2] + 0.9), (244, 240, 230), (x, y, z), bias=0.9)
        r.px((tip[0], tip[1] + 0.5, tip[2] + 0.2), (20, 14, 28), (x, y, z), bias=0.9)
        for s in (-1, 1):                                          # white-hot eyes with ember rims
            r.px((x + s * hr * 0.45, y + hr * 0.7, z + hr * 0.25), (255, 250, 230), (x, y, z), bias=0.95)
            r.px((x + s * hr * 0.6, y + hr * 0.6, z + hr * 0.25), EMBER[1], (x, y, z), bias=0.94)
    return fn


def _hound_tail(r, at, hip, p):
    x, y, z = hip
    tw = p['tail']
    pts = [at(0, y - 0.4, z + 0.8), at(tw * 0.4, y - 3.5, z + 2.4), at(tw, y - 6.5, z + 1.2)]
    r.limb(pts, 2.0, 2.6, HOUND, bias=-0.3)
    for k in range(3):
        r.ball(at(tw + (k - 1) * 1.1, y - 8.0 - k * 1.3, z + 1.2 - k * 0.4), 1.6 - k * 0.4, 1.3 - k * 0.3, HOUND_MANE, bias=-0.35)


def _hound_extra(r, at, p, z0):
    # a mane of shadow flame from its crown down over its shoulders
    flick = math.sin(2 * math.pi * p.get('t', 0) * 2)
    for row, (sx, dz) in enumerate(((-2.2, -0.8), (2.2, -0.8), (0, 0.6))):    # three rows of flame tongues
        for k in range(6):
            y = 8.4 - k * 2.0
            h = 5.4 - abs(k - 1.5) * 0.6 + ((k + row) % 2) * 1.4 + flick * 0.5 * (k % 2)
            lean = -2.4 - p['ears'] * 1.0
            base = z0 + 4.4 + dz + (1.4 if k < 2 else 0)
            tip = at(sx * 1.3 + 0.4 * ((k % 2) * 2 - 1), y + lean, base + h)
            r.poly([at(sx - 1.4, y + 1.9, base), at(sx + 1.4, y - 1.9, base), tip], HOUND_MANE, bias=0.3 + row * 0.01 + k * 0.002)
            r.px(tip, MANE_TIP, bias=0.31 + row * 0.01 + k * 0.002)
    # the red collar and its gold bell
    for k in range(9):
        a = k / 9 * 2 * math.pi
        r.ball(at(math.cos(a) * 3.0, 8.2 + math.sin(a) * 0.4, z0 + 2.2 + math.sin(a) * 2.6), 0.9, 0.9, COLLAR, bias=0.3)
    r.ball(at(0, 9.4, z0 - 0.4), 1.3, 1.3, GOLD, bias=0.8)
    if p.get('howl'):
        for k, rad in enumerate(p['howl']):
            ring(r, at(0, 10, z0 + 7), rad, HOWL)


HOUND_SPEC = dict(body=HOUND, belly=HOUND, dark=HOUND_D, L=7.0, R=5.4, W=3.0, leg=5.6, lr=1.9, head=3.9, snout=3.8,
                  paw=HOUND_D)
HOUND_SPEC['headfn'] = hound_head(HOUND_SPEC)
HOUND_SPEC['tail'] = _hound_tail
HOUND_SPEC['extra'] = _hound_extra


def gloomhound(r, anim, t, i, n):
    return _gloomhound(r, anim, t, i, n)


def _gloomhound(r, anim, t, i, n):
    if anim == 'howl':
        p = quad_pose('idle', t, i, n)
        u = [0.2, 0.6, 1.0, 1.0, 1.0, 0.5][i]
        p['up'] = u
        p['head'] = -u * 2.2
        p['pitch'] = u * 1.0
        p['jaw'] = 1.0 if u > 0.5 else 0.0
        p['howl'] = [4 + (i - 2) * 5, 1 + (i - 2) * 5] if i >= 2 else []
        p['howl'] = [x for x in p['howl'] if x > 0]
    else:
        p = quad_pose(anim, t, i, n)
    # high shoulders, a low rump: hunched like a hyena
    p['pitch'] += 0.9
    p['t'] = t
    quad(r, HOUND_SPEC, p)


boss('gloomhound', gloomhound, [('idle', 8, 120), ('run', 6, 90), ('howl', 6, 110), ('attack', 8, 70)], 1.9)


# ===========================================================================
# the Bramblebeast: a bison with a thicket on its hump
# ===========================================================================
BISON = P(0.07, 0.45, 0.46)
BISON_D = P(0.05, 0.48, 0.32)
SHAG = P(0.06, 0.5, 0.28)
HORN = P(0.12, 0.2, 0.92)
BRAMBLE = P(0.3, 0.55, 0.5)
BRAMBLE_L = P(0.27, 0.55, 0.68)
ROSE = P(0.95, 0.6, 0.92)


def bison_head(spec):
    def fn(r, at, hc, p):
        x, y, z = hc
        hr = spec['head']
        dip, toss = p['jaw'], p.get('toss', 0.0)
        z = z - dip * 2.0 + toss * 2.5
        for s in (-1, 1):                                          # horns: out, then up and in
            pal = HORN
            base = (x + s * hr * 0.8, y - 0.2, z + hr * 0.5)
            r.limb([base, (x + s * hr * 1.8, y + 0.2, z + hr * 0.6), (x + s * hr * 2.0, y + 0.8 + dip, z + hr * 1.6 - dip * 0.8)], 1.0, 0.45, pal, bias=-0.1)
        r.ball((x, y, z), hr, hr * 0.95, SHAG)                      # a shaggy brow
        r.ball((x, y + hr * 0.7, z - hr * 0.5), hr * 0.75, hr * 0.7, BISON, bias=0.2)           # the face, low
        r.ball((x, y + hr * 1.2, z - hr * 0.8), hr * 0.5, hr * 0.42, BISON_D, bias=0.35)        # the nose
        r.limb([(x, y + hr * 0.4, z - hr * 1.0), (x, y + hr * 0.5, z - hr * 2.2)], hr * 0.55, hr * 0.25, SHAG, bias=0.3)  # the beard
        for s in (-1, 1):
            r.px((x + s * hr * 0.6, y + hr * 0.9, z - hr * 0.1), EMBER[1], (x, y, z), bias=0.95)
            r.px((x + s * hr * 0.3, y + hr * 1.6, z - hr * 0.8), (20, 12, 10), (x, y, z), bias=0.95)
    return fn


def _bison_extra(r, at, p, z0):
    # the hump over its shoulders, a shaggy cape on its forequarters, and the thicket growing out of the hump
    r.ball(at(0, 3.5, z0 + 3.6), 5.6, 4.2, SHAG, side=4.6, bias=0.05)
    r.ball(at(0, 5.5, z0 + 0.5), 5.8, 4.6, SHAG, side=5.2, bias=0.2)
    # the thicket: a tangled dome of bramble, vines looping over it, thorns, wild roses
    r.ball(at(0, 2.5, z0 + 7.6), 5.0, 3.4, BRAMBLE, side=4.6, bias=0.08,
           deco=lambda c, x, y, w, ry: [r.pic.paint([q], BRAMBLE, 1 if (q[0] * 3 + q[1] * 5) % 7 < 2 else 3 if (q[0] + q[1] * 3) % 5 == 0 else c[q])
                                        for q in c if c[q] == 2])
    for k in range(6):
        a = k / 6 * 2 * math.pi + 0.3
        bx, by = math.cos(a) * 4.0, 2.5 + math.sin(a) * 3.4
        top = (bx * 0.4, 2.5 + (by - 2.5) * 0.4, z0 + 10.8 + (k % 2) * 0.8)
        r.limb([at(bx, by, z0 + 6.2), at(bx * 1.15, by, z0 + 9.0), at(*top)], 0.55, 0.45, BRAMBLE_L, bias=0.09 + k * 0.001)
        r.px(at(bx * 1.2, by, z0 + 8.4), HORN, bias=0.1)
        r.px(at(bx * 0.8, by, z0 + 10.0), HORN, bias=0.1)
    for k in range(4):                                              # a few briars standing up out of it
        a = k / 4 * 2 * math.pi + 1.0
        bx, by = math.cos(a) * 2.2, 2.5 + math.sin(a) * 2.0
        r.limb([at(bx, by, z0 + 9.8), at(bx * 1.4, by - 0.6, z0 + 12.4 + (k % 2))], 0.4, 0.3, BRAMBLE, bias=0.095)
    for (bx, by, bz) in ((-2.6, 1.0, 9.6), (2.4, 4.4, 9.2), (0.4, 3.0, 11.0), (1.8, 0.0, 10.0)):
        r.ball(at(bx, by, z0 + bz), 1.0, 0.9, ROSE, bias=0.2)
        r.px(at(bx, by + 0.2, z0 + bz + 0.3), (255, 240, 200), bias=0.21)


def _bison_tail(r, at, hip, p):
    x, y, z = hip
    r.limb([at(0, y - 0.6, z + 0.6), at(p['tail'] * 0.4, y - 1.6, z - 2.0), at(p['tail'] * 0.6, y - 1.8, z - 4.0)], 0.5, 0.4, BISON_D, bias=-0.3)
    r.ball(at(p['tail'] * 0.6, y - 1.9, z - 4.4), 0.9, 1.2, SHAG, bias=-0.29)


BISON_SPEC = dict(body=BISON, belly=BISON, dark=BISON_D, L=6.0, R=4.6, W=3.0, leg=4.4, lr=1.6, head=3.0, snout=0,
                  paw=P(0.06, 0.3, 0.2))
BISON_SPEC['headfn'] = bison_head(BISON_SPEC)
BISON_SPEC['extra'] = _bison_extra
BISON_SPEC['tail'] = _bison_tail


def bramblebeast(r, anim, t, i, n):
    if anim == 'gore':                                              # paw the ground, charge head-down, toss
        u = [0, -0.3, -0.5, -0.3, 0.6, 1.0, 1.0, 0.6, 0.2][i]
        p = quad_pose('idle', t, i, n)
        p['lunge'] = max(0.0, u) * 6
        p['jaw'] = 1.0 if 0.5 < u and i < 7 else 0.0               # head down
        p['toss'] = 1.0 if i == 7 else 0.0
        p['fl'] = [1.5 * math.sin(i * 2.0) if u < 0 else u * 3, u * 2.4]
        p['lift'][0] = 1.5 if i in (1, 3) else 0
        p['pitch'] = -max(0.0, u) * 0.8
    else:
        p = quad_pose('run' if anim == 'run' else 'idle', t, i, n)
    quad(r, BISON_SPEC, p)


boss('bramblebeast', bramblebeast, [('idle', 6, 130), ('run', 6, 85), ('gore', 9, 80)], 2.0)


# ===========================================================================
# upright bodies
# ===========================================================================
def walk_pose(anim, t, i, n, swing=1.0):
    p = dict(bob=0.0, step=0.0, lean=0.0, crouch=0.0, arms={-1: (0, 0, 0), 1: (0, 0, 0)}, look=0.0)
    if anim == 'idle':
        p['bob'] = math.sin(2 * math.pi * t) * 0.35
        p['arms'] = {s: (0, math.sin(2 * math.pi * t) * 0.3, 0) for s in (-1, 1)}
    elif anim in ('walk', 'run'):
        u = math.sin(2 * math.pi * t)
        p['step'] = u
        p['bob'] = abs(math.cos(2 * math.pi * t)) * 0.6
        p['arms'] = {s: (-u * s * 2.2 * swing, 0, 0) for s in (-1, 1)}
        p['lean'] = 0.6
    return p


def biped(r, S, p):
    """Legs, hips, a chest, shoulders and arms on the rig; returns where its parts are for the boss's own pieces.
    S: body, dark, skin (hands and feet), hipw, leg, lr, stride, belly (rx, rz), chest (rx, rz, depth, z), sw (half its
    shoulders), shz, arm (length), ar (arm radius), hand, headz, headfwd."""
    hz = S['leg'] + p['bob'] - p['crouch']
    lean = p['lean']
    out = {}
    for s in (-1, 1):                                               # legs
        st = p['step'] * s
        lift = max(0.0, st) * 1.6
        hip = (s * S['hipw'], 0, hz)
        foot = (s * S['hipw'] * 1.05, st * S['stride'], lift)
        knee = (s * S['hipw'] * 1.1, st * S['stride'] * 0.5 + 0.9, (hz + lift) / 2 + 0.3)
        pal = S['body'] if r.near(s) else S['dark']
        r.limb([hip, knee, foot], S['lr'], S['lr'] * 0.85, S.get('legpal', pal))
        r.ball((foot[0], foot[1] + 0.8, foot[2] + 0.4), S['lr'] * 1.1, S['lr'] * 0.6, S['skin'], side=S['lr'] * 1.6, bias=0.1)
    bx, bz = S['belly']
    r.ball((0, lean * 0.3, hz + bz * 0.6), bx, bz, S['body'], side=bx * 0.85)
    cx_, cz, cd, cz0 = S['chest']
    chest = (0, lean + 0.3, hz + cz0)
    r.ball(chest, cx_, cz, S['body'], side=cd, deco=S.get('chest_deco'), shape=S.get('chest_shape'))
    if S.get('hump'):                                               # a hunched back
        hy_, hz_, hrx, hrz, hside = S['hump']
        r.ball((0, lean + hy_, hz + hz_), hrx, hrz, S['body'], side=hside, bias=-0.2 if r.ca > 0.3 else 0.0,
               deco=S.get('chest_deco') if S.get('hump_deco', True) else None, shape=S.get('hump_shape'))
    out['chest'] = chest
    out['hz'] = hz
    for s in (-1, 1):                                               # arms: shoulder, elbow, hand
        sh = (s * S['sw'], lean * 1.2, hz + S['shz'])
        fwd, up, wide = p['arms'][s]
        fwd += S.get('armfwd', 0)
        L = S['arm']
        hand = (sh[0] + s * (0.6 + wide), sh[1] + 0.8 + fwd, sh[2] - L + up)
        el = ((sh[0] + hand[0]) / 2 + s * 1.2, (sh[1] + hand[1]) / 2 - 1.0 + (fwd * 0.2 if up > L * 0.8 else 0), (sh[2] + hand[2]) / 2 + 0.3)
        nearside = r.near(s)
        pal = S['body'] if nearside else S['dark']
        bb = 0.0 if nearside else -0.5
        r.limb([sh, el, hand], S['ar'], S['ar'] * 0.85, S.get('armpal', pal), bias=bb + (2.5 if fwd > 2 or up > L else 0))
        r.ball(sh, S['ar'] * 1.25, S['ar'] * 1.15, pal, bias=bb)
        r.ball(hand, S['hand'], S['hand'] * 0.9, S['skin'], bias=bb + 0.3 + (2.5 if fwd > 2 or up > L else 0))
        out['hand%d' % s] = hand
        out['sh%d' % s] = sh
    out['head'] = (0, lean * 1.4 + S['headfwd'], hz + S['headz'])
    return out


# ===========================================================================
# the Avalanche Troll: a yeti, white shag, a blue-black face, hands and feet, icicle tusks; it heaves a snow boulder
# ===========================================================================
FUR = P(0.58, 0.1, 0.95)
FUR_D = P(0.6, 0.16, 0.76)
YSKIN = P(0.64, 0.4, 0.42)
ICE = P(0.53, 0.35, 0.98)
SNOWBALL = P(0.58, 0.08, 0.98)


def _shag(c, x, y, w, ry, pal, r):
    """Shaggy fur: ragged tufts of the darker tone in rows."""
    for q, b in c.items():
        if b == 2 and (q[0] * 3 + (q[1] // 4) * 5) % 9 == 0 and (q[1] % 4) == 0:
            r.pic.paint([q, (q[0] + 1, q[1] + 1)], pal, 3)


YETI = dict(body=FUR, dark=FUR_D, skin=YSKIN, hipw=2.6, leg=4.2, lr=2.0, stride=2.2, belly=(5.0, 3.8),
            chest=(6.8, 5.6, 6.4, 8.0), sw=6.0, shz=10.0, arm=10.5, ar=2.4, hand=2.3, headz=11.0, headfwd=5.0,
            hump=(-2.6, 11.0, 5.6, 4.4, 5.0), armfwd=3.6, hump_deco=False)


def avalanche_troll(r, anim, t, i, n):
    if anim == 'throw':
        p = walk_pose('idle', 0, 0, n)
        u = [0, 0.4, 0.8, 1.0, 1.0, 0.4, 0.0, 0.0][i]               # up over its head, then hurled
        p['arms'] = {s: (-u * 2.5 + (5 if i in (4, 5) else 0), u * 18 - (6 if i in (5, 6) else 0), -0.6 * u) for s in (-1, 1)}
        p['lean'] = -u * 1.2 + (2.2 if i in (4, 5, 6) else 0)
        p['crouch'] = 0.8 if i in (0, 6, 7) else 0
    else:
        p = walk_pose(anim, t, i, n, swing=1.4)
    S = dict(YETI, chest_deco=lambda c, x, y, w, ry: _shag(c, x, y, w, ry, FUR, r))
    o = biped(r, S, p)
    hx, hy, hz = o['head']
    # the head sunk between the shoulders: a shaggy crown, the face a dark mask below it
    r.ball((hx, hy - 0.8, hz + 0.6), 4.0, 3.4, FUR, bias=0.2, deco=lambda c, x, y, w, ry: _shag(c, x, y, w, ry, FUR, r))
    r.ball((hx, hy + 1.6, hz - 0.8), 3.0, 2.6, YSKIN, side=2.6, bias=0.4)
    r.ball((hx, hy + 2.4, hz - 2.2), 2.4, 1.4, YSKIN, side=2.2, bias=0.42)                  # a heavy jaw, under-bitten
    r.ball((hx, hy - 0.2, hz + 2.2), 3.4, 1.6, FUR, side=3.4, bias=0.45)                     # the brow of fur
    for s_ in (-1, 1):                                               # shaggy cheeks
        r.ball((hx + s_ * 2.8, hy - 0.4, hz - 0.4), 1.2, 1.8, FUR, bias=0.43 if r.near(s_) else -0.1)
    for s in (-1, 1):
        r.px((hx + s * 1.1, hy + 3.4, hz - 0.2), (150, 230, 255), (hx, hy + 1.6, hz - 0.8), bias=0.6)
        r.limb([(hx + s * 1.4, hy + 3.0, hz - 2.0), (hx + s * 1.8, hy + 3.4, hz - 0.2)], 0.55, 0.3, ICE, bias=0.6)  # tusks up
    r.px((hx, hy + 3.9, hz - 1.6), (30, 30, 50), (hx, hy + 1.6, hz - 0.8), bias=0.62)
    for k in (-1, 0, 1):                                             # its lower teeth
        r.px((hx + k * 0.8, hy + 3.8, hz - 2.0), (236, 244, 255), (hx, hy + 2.4, hz - 2.2), bias=0.65)
    for k in range(5):                                              # icicles hanging off its forearms and back
        for s in (-1, 1):
            hand = o['hand%d' % s]
            sh = o['sh%d' % s]
            m = (sh[0] + (hand[0] - sh[0]) * (0.5 + k * 0.08), sh[1] + (hand[1] - sh[1]) * (0.5 + k * 0.08), sh[2] + (hand[2] - sh[2]) * (0.5 + k * 0.08))
            if k % 2 == 0:
                r.limb([(m[0] + s * 1.8, m[1] - 1.0, m[2]), (m[0] + s * 2.0, m[1] - 1.2, m[2] - 1.6)], 0.5, 0.2, ICE, bias=-0.2 if not r.near(s) else 0.2)
    if anim == 'throw':                                             # the boulder: held overhead, then flung forward
        if i <= 4:
            b = ((o['hand-1'][0] + o['hand1'][0]) / 2, (o['hand-1'][1] + o['hand1'][1]) / 2, (o['hand-1'][2] + o['hand1'][2]) / 2 + 3.4)
        else:
            b = (0, 10 + (i - 4) * 7, 18 - (i - 4) * 4)
        if i <= 6:
            r.ball(b, 4.2, 3.8, SNOWBALL, bias=3,
                   deco=lambda c, x, y, w, ry: [r.pic.paint([q], ICE, 2) for q in c if (q[0] * 3 + q[1] * 2) % 7 == 0 and c[q] >= 2])
        if i >= 5:
            for k in range(6):
                r.px((math.cos(k) * 4, 8 + (i - 4) * 5 - k, 14 - k), (240, 248, 255), bias=3)


boss('avalanche-troll', avalanche_troll, [('idle', 6, 160), ('walk', 8, 130), ('throw', 8, 90)], 2.1)


# ===========================================================================
# the Cinder Golem: basalt blocks, molten seams, a furnace heart behind a grate, fists like anvils
# ===========================================================================
BASALT = P(0.72, 0.14, 0.42)
BASALT_D = P(0.74, 0.16, 0.3)
SLAG = [(255, 240, 170), (255, 178, 64), (232, 96, 40)]


def boxy(x, y, w, ry):
    return set(D.ell(x, y, w, ry, p=3.6))


def seams(r, seed):
    """Molten seams in a stone block: a crack or two of glowing slag."""
    def deco(c, x, y, w, ry):
        from lib.draw2d import _h
        for k in range(2):
            a = _h(seed, k, 3) * math.pi
            x0, y0 = x + math.cos(a) * w * 0.8, y + math.sin(a) * ry * 0.8
            x1, y1 = x - math.cos(a) * w * 0.2, y - math.sin(a) * ry * 0.2 + 2
            for j, q in enumerate(D.line((round(x0), round(y0)), (round(x1), round(y1)))):
                q = (q[0] + (1 if _h(q[0], q[1], seed) > 0.75 else 0), q[1])
                if q in c and c[q] >= 1:
                    r.pic.px[q] = (None, SLAG[1] if j % 3 else SLAG[0])
                    r.pic.part[q] = TOP
    return deco


GOLEM = dict(body=BASALT, dark=BASALT_D, skin=BASALT, hipw=3.0, leg=4.0, lr=2.4, stride=1.8, belly=(5.0, 3.6),
             chest=(7.2, 6.0, 6.4, 8.6), sw=7.4, shz=11.0, arm=9.0, ar=2.4, hand=3.4, headz=13.0, headfwd=2.4,
             hump=(-2.4, 10.6, 6.0, 4.6, 4.4), hump_shape=boxy, armfwd=1.2)


def cinder_golem(r, anim, t, i, n):
    if anim == 'slam':
        p = walk_pose('idle', 0, 0, n)
        u = [0, 0.5, 1.0, 1.0, -0.2, -0.4, -0.3, 0][i]               # both fists up, then down into the ground
        up = max(0.0, u)
        p['arms'] = {s: (up * 1.5 + (5.0 if u < 0 else 0), up * 17 + (u * 6 if u < 0 else 0) + (2.6 if u < 0 else 0), -1.0 * up) for s in (-1, 1)}
        p['crouch'] = 1.6 if u < 0 else 0
        p['lean'] = 1.8 if u < 0 else -up * 0.8
    else:
        p = walk_pose(anim, t, i, n)
    S = dict(GOLEM)
    o = biped(r, dict(S, chest_deco=seams(r, 3)), p)
    # the furnace heart behind its iron grate
    ch = o['chest']
    flick = 0.2 * math.sin(2 * math.pi * t * 3)
    r.ball((ch[0], ch[1] + 4.6, ch[2] + 0.4), 2.6 + flick, 2.4, P(0.06, 0.9, 1.0), side=0.6, bias=0.6,
           deco=lambda c, x, y, w, ry: [r.pic.px.__setitem__(q, (None, SLAG[0] if abs(q[0] - x) < w * 0.45 and abs(q[1] - y) < ry * 0.45 else SLAG[1])) for q in c])
    for k in (-1, 0, 1):
        r.limb([(ch[0] + k * 1.2, ch[1] + 5.2, ch[2] + 2.6), (ch[0] + k * 1.2, ch[1] + 5.2, ch[2] - 1.8)], 0.35, 0.35, P(0.7, 0.1, 0.25), bias=0.7)
    for s in (-1, 1):                                               # stone pauldrons with slag between
        sh = o['sh%d' % s]
        r.ball((sh[0] + s * 0.6, sh[1], sh[2] + 1.4), 3.4, 2.8, BASALT if r.near(s) else BASALT_D, shape=boxy, bias=0.2 if r.near(s) else -0.4,
               deco=seams(r, 7 + s))
        h = o['hand%d' % s]                                         # fists like anvils
        big = (2.5 if (anim == 'slam' and i in (2, 3)) else 0)
        r.ball(h, 3.6, 3.2, BASALT if r.near(s) else BASALT_D, shape=boxy, bias=(0.4 if r.near(s) else -0.4) + big, deco=seams(r, 11 + s))
    hx, hy, hz = o['head']
    r.ball((hx, hy, hz), 2.6, 2.4, BASALT, shape=boxy, bias=0.1)  # a small head sunk between the shoulders
    r.ball((hx, hy + 0.4, hz + 2.2), 1.6, 1.4, P(0.06, 0.6, 0.5), bias=0.15)                # a cinder crest
    for k in range(-1, 2):
        r.px((hx + k * 0.6, hy + 2.6, hz + 0.2), SLAG[0] if k == 0 else SLAG[1], (hx, hy, hz), bias=0.6)    # a slit of fire for eyes
    for k in range(3):                                              # smoke from its shoulders
        q = (t + k / 3) % 1
        r.px(((k - 1) * 4.0, -1.0, 17 + q * 6), (120, 110, 120) if q < 0.6 else (90, 84, 96), bias=-1)
    if anim == 'slam' and i >= 4:                                   # the shockwave of fire along the ground
        rad = 4 + (i - 4) * 4.5
        for j in range(22):
            a = j / 22 * 2 * math.pi
            r.px((math.cos(a) * rad, 6 + math.sin(a) * rad * 0.8, 0.3 + (j % 2) * 0.5), SLAG[(j + i) % 3], bias=4)


boss('cinder-golem', cinder_golem, [('idle', 6, 140), ('slam', 8, 90)], 2.05)


# ===========================================================================
# the Thornwall: an old tortoise whose shell has grown into a hedge of thorns
# ===========================================================================
SHELL = P(0.12, 0.42, 0.5)
SHELL_D = P(0.1, 0.45, 0.36)
HEDGE = P(0.3, 0.5, 0.48)
HEDGE_L = P(0.26, 0.5, 0.66)
TSKIN = P(0.2, 0.25, 0.5)
TSKIN_D = P(0.2, 0.28, 0.36)
BEAK = P(0.12, 0.25, 0.78)
THORNC = P(0.08, 0.3, 0.82)


def thornwall(r, anim, t, i, n):
    rear = snap = 0.0
    step = 0.0
    if anim == 'idle':
        bob = math.sin(2 * math.pi * t) * 0.3
    else:
        bob = 0.0
    if anim == 'attack':                                            # the neck shoots out, the beak snaps
        snap = [0, 0.3, 0.6, 1.0, 1.0, 0.7, 0.3, 0][i]
    if anim == 'slam':                                              # rears up on its hind legs and comes down: thorns burst up
        rear = [0, 0.4, 0.8, 1.0, 0.3, 0.0, 0.0, 0.0][i]
    lift = rear * 6.0
    z0 = 4.2 + bob
    pitch = rear * 0.5                                              # the front rises
    for k, (sx, sy) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))):   # four legs like tree stumps
        fore = sy > 0
        up = lift if fore else 0.0
        hip = (sx * 5.6, sy * 4.6, z0 - 1.0 + up * 0.8)
        foot = (sx * 6.2, sy * 5.2 + (0.6 if fore else 0), up)
        pal = TSKIN if r.near(sx) else TSKIN_D
        r.limb([hip, foot], 2.9, 3.2, pal, bias=-0.3 if not r.near(sx) else 0.3,
               deco=lambda c, pts: [r.pic.paint([q], TSKIN, 3) for q in c if q[1] % 3 == 0 and c[q] == 2])
        for c in (-1, 0, 1):                                        # claws
            r.px((foot[0] + c * 1.0, foot[1] + 2.2, foot[2] + 0.3), BEAK, bias=0.6 if r.near(sx) else -0.2)

    def shell_deco(c, x, y, w, ry):
        # plates: a ring of darker seams, a hex in the middle
        for q, b in c.items():
            dx, dy = (q[0] - x) / max(1, w), (q[1] - y) / max(1, ry)
            d = math.hypot(dx, dy)
            if abs(d - 0.62) < 0.07 or (d < 0.62 and abs(dx) < 0.04) or (d > 0.62 and (round(math.atan2(dy, dx) * 6 / math.pi) % 2 == 0) and abs((math.atan2(dy, dx) * 6 / math.pi) % 1 - 0.5) < 0.08):
                r.pic.paint([q], SHELL, 4)
    sz = z0 + 2.4 + lift * 0.5
    r.ball((0, 0, sz), 9.4, 6.4, SHELL, side=8.8, deco=shell_deco)
    r.ball((0, 0.4, sz - 3.2), 9.8, 1.8, SHELL_D, side=9.2, bias=0.1,
           deco=lambda c, x, y, w, ry: [r.pic.paint([q], SHELL, 1) for q in c if q[0] % 4 == 0 and c[q] <= 2])   # the rim
    # the hedge on its back: clumps of leaves, thorns sticking out, a few white blossoms
    for k in range(8):
        a = k / 8 * 2 * math.pi
        bx, by = math.cos(a) * 4.4, math.sin(a) * 3.6
        bx, by = bx * 0.7, by * 0.7
        r.ball((bx, by, sz + 5.0 + (k % 2) * 0.8), 2.4, 1.8, HEDGE if k % 3 else HEDGE_L, bias=0.2 + k * 0.001)
        r.poly([(bx - 0.4, by, sz + 6.0), (bx + 0.4, by, sz + 6.0), (bx * 1.6, by * 1.6, sz + 7.6 + (k % 2) * 1.2)], THORNC, bias=0.25)
    r.ball((0, 0, sz + 6.6), 3.0, 2.2, HEDGE_L, bias=0.3)
    for k in range(5):
        a = k / 5 * 2 * math.pi + 0.5
        r.limb([(math.cos(a) * 1.4, math.sin(a) * 1.4, sz + 7.4), (math.cos(a) * 2.4, math.sin(a) * 2.4, sz + 11.0 + (k % 2))], 0.4, 0.3, THORNC, bias=0.35)
    for (bx, by, bz) in ((-2.6, 2.6, 7.4), (3.0, -1.0, 6.6), (0.8, 3.4, 8.2)):
        r.px((bx, by, sz + bz), (250, 250, 236), bias=0.5)
    # the head on its long wrinkled neck, a hooked beak and a mossy brow
    ext = snap * 5.0
    nb = (0, 8.4, sz - 1.6)
    hc = (0, 12.0 + ext, sz + 0.4 + rear * 2.0 - snap * 1.0)
    r.limb([nb, (0, 9.6 + ext * 0.6, sz + 0.6 + rear), hc], 2.6, 2.2, TSKIN, bias=0.4)
    r.ball(hc, 2.9, 2.5, TSKIN, bias=0.5)
    r.ball((hc[0], hc[1] - 0.4, hc[2] + 1.9), 2.6, 1.1, HEDGE_L, bias=0.55)                 # moss on its brow
    gape = 0.9 if snap > 0.6 or (anim == 'slam' and i in (1, 2, 3)) else 0.0
    r.poly([(hc[0] - 1.4, hc[1] + 1.8, hc[2] + 0.4), (hc[0] + 1.4, hc[1] + 1.8, hc[2] + 0.4), (hc[0], hc[1] + 4.0, hc[2] - 0.6)], BEAK, bias=0.6)
    r.poly([(hc[0] - 1.2, hc[1] + 1.8, hc[2] - 0.6 - gape), (hc[0] + 1.2, hc[1] + 1.8, hc[2] - 0.6 - gape), (hc[0], hc[1] + 3.2, hc[2] - 1.0 - gape)], BEAK.darker(0.1), bias=0.58)
    for s in (-1, 1):
        r.px((hc[0] + s * 1.5, hc[1] + 1.6, hc[2] + 0.8), EMBER[1], hc, bias=0.9)
    # its stubby tail
    r.limb([(0, -8.6, sz - 2.4), (0, -10.4, sz - 3.4)], 1.2, 0.5, TSKIN_D, bias=-0.6)
    if anim == 'slam' and i >= 4:                                   # thorns burst out of the ground round it
        rad = 9 + (i - 4) * 3.5
        for j in range(12):
            a = j / 12 * 2 * math.pi
            x, y = math.cos(a) * rad, math.sin(a) * rad
            h = 3.4 - (i - 4) * 0.6
            r.poly([(x - 0.9, y, 0), (x + 0.9, y, 0), (x, y, h)], THORNC, bias=0.0)


boss('thornwall', thornwall, [('idle', 8, 140), ('attack', 8, 80), ('slam', 8, 85)], 1.8)


# ===========================================================================
# the Echo: a hooded wraith that drifts above the floor, ringing a cracked bell; its toll comes back as rings
# ===========================================================================
SHROUD = P(0.66, 0.3, 0.42)
SHROUD_D = P(0.68, 0.34, 0.28)
SHROUD_L = P(0.6, 0.25, 0.62)
BONE = P(0.58, 0.1, 0.86)
BRONZE = P(0.1, 0.55, 0.7)
SOUL = (150, 255, 236)
SOUL2 = (80, 200, 200)


def echo(r, anim, t, i, n):
    fl = 4.0 + math.sin(2 * math.pi * t) * 0.8                      # it floats
    toll = [0, 0.4, 1.0, 1.0, 0.6, 0.3, 0.1, 0][i] if anim == 'attack' else 0.0
    sway = math.sin(2 * math.pi * t) * 0.8
    # the shroud: a long robe from the shoulders to a tattered hem
    top = (0, 0, fl + 15)
    hem = (sway * 0.4, -0.6, fl)
    r.ball((0, 0, fl + 14.0), 5.0, 2.6, SHROUD, side=3.8, bias=0.05)                       # the mantle over its shoulders
    r.limb([top, (0, -0.2, fl + 8), hem], 3.6, 6.4 + toll * 0.8, SHROUD, bias=0,
           deco=lambda c, pts: [r.pic.paint([q], SHROUD, 3) for q in c if (q[0] % 4 == 0) and c[q] == 2])
    for k in range(9):                                              # rags hanging off the hem
        a = k / 9 * 2 * math.pi + 0.2
        x, y = math.cos(a) * 5.0, -0.6 + math.sin(a) * 4.0
        w = math.sin(2 * math.pi * t + k) * 0.8
        r.poly([(x - 1.0, y, fl + 0.8), (x + 1.0, y, fl + 0.8), (x * 1.15 + w, y * 1.15, fl - 2.6 - (k % 3))], SHROUD_D if not r.faces((0, 0), (x, y)) else SHROUD, bias=0.1 if r.faces((0, 0), (x, y)) else -0.8)
    # arms: long, thin, bone-white hands; the near one holds up the bell
    bell_up = toll * 5.0
    for s in (-1, 1):
        sh = (s * 3.4, 0.4, fl + 13.6)
        if s == 1:
            hand = (s * 6.0, 3.0 + toll * 2.0, fl + 9.0 + bell_up)
        else:
            hand = (s * 5.0, 2.0, fl + 6.0 + sway * 0.3)
        el = (s * 5.6, 0.6, fl + 10.0)
        r.limb([sh, el, hand], 1.4, 1.0, SHROUD if r.near(s) else SHROUD_D, bias=0.3 if r.near(s) else -0.4)
        for f in (-0.5, 0.5):
            r.limb([hand, (hand[0] + f, hand[1] + 0.8, hand[2] - 1.6)], 0.4, 0.3, BONE, bias=0.4 if r.near(s) else -0.3)
        if s == 1:
            bh = hand
    # the bell on its chain, swinging; cracked, a soul-light inside
    sw = math.sin(2 * math.pi * t * 2) * (0.6 + toll * 1.4)
    for k in range(3):
        r.px((bh[0] + sw * k * 0.3, bh[1], bh[2] - 1.6 - k), P(0.6, 0.1, 0.5), bias=0.6)
    bc = (bh[0] + sw, bh[1] + 0.4, bh[2] - 6.0)
    near_bell = r.near(1)
    bb_ = 0.7 if near_bell else -0.5
    r.ball((bc[0], bc[1], bc[2] + 2.4), 1.8, 1.4, BRONZE, bias=bb_)
    r.ball((bc[0], bc[1], bc[2] - 2.0), 3.6, 0.9, BRONZE.darker(0.2), side=3.6, bias=bb_ - 0.05)   # its open mouth
    r.limb([(bc[0], bc[1], bc[2] + 2.4), (bc[0], bc[1], bc[2] - 1.6)], 2.0, 3.6, BRONZE, bias=bb_,
           deco=lambda c, pts: [r.pic.px.__setitem__(q, (None, (36, 24, 20))) for q in D.line((round(pts[0][0]) + 1, round(pts[0][1]) + 1), (round(pts[0][0]) + 2, round(pts[-1][1])))
                                if q in c])
    r.px((bc[0], bc[1] + 0.4, bc[2] - 2.6), SOUL, bias=bb_ + 0.1)
    # the hood, and the dark inside it where two eyes burn
    hc = (0, 1.2, fl + 16.6)
    r.ball((0, -0.6, fl + 17.2), 3.6, 3.8, SHROUD, bias=0.4)
    r.poly([(-1.4, -2.4, fl + 19.0), (1.4, -2.4, fl + 19.0), (sway * 0.5, -5.6, fl + 21.4)], SHROUD, bias=0.3)   # its point, trailing
    r.ball((0, 2.0, fl + 16.4), 2.4, 2.6, P(0.7, 0.4, 0.12), side=0.5, bias=0.5)
    for s in (-1, 1):
        r.px((s * 0.9, 3.2, fl + 16.8), SOUL, (0, 1.2, fl + 16.4), bias=0.7)
    # the toll: rings spreading out on the floor and in the air
    if anim == 'attack' and i >= 2:
        for k, rad in enumerate((3 + (i - 2) * 5, (i - 2) * 5 - 4)):
            if rad > 0:
                for j in range(int(rad * 3)):
                    a = j / (rad * 3) * 2 * math.pi
                    r.px((bc[0] + math.cos(a) * rad, bc[1] + math.sin(a) * rad, 0.4), SOUL if k == 0 else SOUL2, bias=5)
    for k in range(4):                                              # motes of soul-light drifting up
        q = (t + k / 4) % 1
        r.px((math.cos(k * 2.1) * 6, math.sin(k * 2.1) * 4, fl + q * 20), SOUL2, bias=2)


boss('echo', echo, [('idle', 8, 140), ('attack', 8, 80)], 1.9)


# ===========================================================================
# the Codex: a chained grimoire that has grown a mouth; an eye watches from its throat; it spits its own pages
# ===========================================================================
LEATHER = P(0.97, 0.5, 0.42)
LEATHER_D = P(0.97, 0.52, 0.3)
GILT = P(0.12, 0.65, 0.9)
PAGE = P(0.12, 0.14, 0.96)
CHAIN = P(0.62, 0.08, 0.62)
EYEW = (250, 246, 230)
THROAT = P(0.99, 0.62, 0.66)            # the inside of its mouth
RIBBON = P(0.99, 0.7, 0.8)              # its bookmark, now a tongue


def codex(r, anim, t, i, n):
    fl = 7.0 + math.sin(2 * math.pi * t) * 1.0
    bite = [0.2, 0.5, 0.9, 1.0, 0.3, 0.9, 0.5, 0.2][i] if anim == 'attack' else 0.25 + 0.1 * math.sin(2 * math.pi * t)
    a = 0.55 + bite * 0.75                                          # how wide the covers gape
    Wd, Ln, T = 6.4, 9.0, 1.2
    spine_y = -Ln / 2
    lz = fl
    # lower cover, its page block, its teeth (the page edges)
    r.poly([(-Wd, spine_y, lz), (Wd, spine_y, lz), (Wd, spine_y + Ln, lz - 0.4), (-Wd, spine_y + Ln, lz - 0.4)], LEATHER_D, bias=-0.2)
    r.poly([(-Wd + 0.6, spine_y + 0.4, lz + T), (Wd - 0.6, spine_y + 0.4, lz + T), (Wd - 0.6, spine_y + Ln - 0.5, lz + T - 0.4), (-Wd + 0.6, spine_y + Ln - 0.5, lz + T - 0.4)], PAGE, bias=-0.1,
           deco=lambda c, pts: [r.pic.paint([q], PAGE, 3) for q in c if q[1] % 2 == 0])
    r.poly([(-Wd + 1.4, spine_y + 0.6, lz + T + 0.05), (Wd - 1.4, spine_y + 0.6, lz + T + 0.05), (Wd - 1.4, spine_y + Ln - 2.4, lz + T - 0.3), (-Wd + 1.4, spine_y + Ln - 2.4, lz + T - 0.3)],
           THROAT, bias=1.0 if r.ca > 0.2 else -3)                 # its throat, a page's width in from the edges
    # the eye in its throat
    ez = lz + T + 1.4 + a * 1.2
    r.ball((0, spine_y + Ln * 0.4, ez), 2.0 * (0.5 + a * 0.5), 1.8 * (0.5 + a * 0.5), P(0.0, 0.0, 0.95), bias=0.0 if r.ca < 0.2 else 1.5,
           deco=lambda c, x, y, w, ry: [r.pic.px.__setitem__(q, (None, (120, 30, 40) if abs(q[0] - x) < 1.1 and abs(q[1] - y) < 1.1 else EYEW)) for q in c if c[q] < 4])
    # upper cover, hinged at the spine and lifted by a
    ux = lambda u: (spine_y + Ln * u * math.cos(a), lz + T * 2 + Ln * u * math.sin(a))      # noqa: E731
    y1, z1 = ux(1.0)
    upper_pages = [(-Wd + 0.6, spine_y + 0.4, lz + T * 2 - 0.4), (Wd - 0.6, spine_y + 0.4, lz + T * 2 - 0.4), (Wd - 0.6, y1 - 0.4, z1 - 0.6), (-Wd + 0.6, y1 - 0.4, z1 - 0.6)]
    front = r.ca > 0.2                                              # seen from in front, the open mouth faces us
    r.poly(upper_pages, PAGE, bias=0.2 if front else 0.1, deco=lambda c, pts: [r.pic.paint([q], PAGE, 3) for q in c if q[1] % 2 == 0])
    yi, zi = ux(0.78)
    r.poly([(-Wd + 1.4, spine_y + 0.6, lz + T * 2 - 0.3), (Wd - 1.4, spine_y + 0.6, lz + T * 2 - 0.3), (Wd - 1.4, yi - 0.4, zi - 0.6), (-Wd + 1.4, yi - 0.4, zi - 0.6)],
           THROAT.darker(0.15), bias=(1.0 if front else -3))     # the roof of its mouth
    # the bookmark ribbon, lolling out over its lip as a tongue; it lashes out in the attack
    lash = max(0.0, bite - 0.6) * 2.5 if anim == 'attack' else 0.0
    sway = math.sin(2 * math.pi * t) * 0.8
    tongue = bez3((0.4, spine_y + 2.0, lz + T + 0.2), (1.0 + sway, spine_y + Ln + 1.0 + lash * 3, lz + T + 0.6),
                  (0.6 + sway * 1.5, spine_y + Ln + 2.0 + lash * 7, lz - 3.0 + lash * 2.5), 7)
    r.limb(tongue, 1.0, 0.8, RIBBON, bias=1.6 if front else -0.3)
    tip = tongue[-1]
    r.poly([(tip[0] - 1.0, tip[1], tip[2]), (tip[0] + 1.0, tip[1], tip[2]), (tip[0], tip[1] + 0.6, tip[2] - 1.6)], RIBBON, bias=1.61 if front else -0.29)
    for k in range(6):                                              # fangs: torn page corners along both jaws
        x = -Wd + 1.4 + k * (2 * Wd - 2.8) / 5
        r.poly([(x - 0.8, spine_y + Ln - 0.6, lz + T - 0.4), (x + 0.8, spine_y + Ln - 0.6, lz + T - 0.4), (x, spine_y + Ln - 0.4, lz + T + 2.0)], P(0.12, 0.08, 1.0), bias=0.4)
        r.poly([(x - 0.6, y1 - 0.8, z1 - 0.8), (x + 0.6, y1 - 0.8, z1 - 0.8), (x, y1 - 0.6 - math.cos(a), z1 - 2.4)], PAGE, bias=0.35)
    r.poly([(-Wd - 0.3, spine_y - 0.2, lz + T * 2 + 0.3), (Wd + 0.3, spine_y - 0.2, lz + T * 2 + 0.3), (Wd + 0.3, y1 + 0.3, z1 + 0.6), (-Wd - 0.3, y1 + 0.3, z1 + 0.6)],
           LEATHER, bias=-0.5 if front else 0.4,
           deco=lambda c, pts: [r.pic.paint([q], LEATHER, 1 if (q[0] + q[1]) % 7 == 0 else c[q]) for q in c])
    # gilt corners and a sigil on the cover; the spine, banded in gold
    for (u, s) in ((0.15, -1), (0.15, 1), (0.9, -1), (0.9, 1)):
        yy, zz = ux(u)
        r.px((s * (Wd - 0.8), yy, zz + 0.9), GILT, bias=0.5 if not front else -0.45)
    yy, zz = ux(0.55)
    r.ball((0, yy, zz + 1.0), 1.6, 1.6, GILT, side=1.6, bias=0.5 if not front else -0.45, deco=lambda c, x, y, w, ry: [r.pic.paint([q], GILT, 4) for q in c if abs(q[0] - x) < 1 or abs(q[1] - y) < 1])
    r.limb([(-Wd, spine_y - 0.4, lz + T), (Wd, spine_y - 0.4, lz + T)], 1.6, 1.6, LEATHER_D, bias=-0.3 if r.ca < 0.2 else -6,
           deco=lambda c, pts: [r.pic.paint([q], GILT, 1) for q in c if (q[0] - round(pts[0][0])) % 5 == 0])
    # the chains that bound it, broken, and a padlock swinging
    for s in (-1, 1):
        for k in range(5):
            r.ball((s * (Wd + 0.6), spine_y + 1.5 + k * 1.6, lz - 0.6 - k * 0.9 - math.sin(2 * math.pi * t + k) * 0.3), 0.6, 0.5, CHAIN, bias=0.5 if r.near(s) else -0.6)
    r.ball((Wd + 0.8, spine_y + 9.0, lz - 6.0), 1.2, 1.4, GILT, bias=0.6 if r.near(1) else -0.6)
    # loose pages circling it; in the attack they fly out at you
    for k in range(5):
        if anim == 'attack' and 3 <= i <= 6:
            q = (0 + (k - 2) * 2.4, spine_y + Ln + 3 + (i - 3) * 4 + k * 1.2, lz + 3 - k * 0.4)
        else:
            ang = 2 * math.pi * (t + k / 5)
            q = (math.cos(ang) * 10, math.sin(ang) * 7, lz + 4 + math.sin(ang * 2) * 2)
        r.poly([(q[0] - 0.9, q[1] - 0.6, q[2]), (q[0] + 0.9, q[1] - 0.6, q[2] + 0.2), (q[0] + 0.9, q[1] + 0.6, q[2] + 1.6), (q[0] - 0.9, q[1] + 0.6, q[2] + 1.4)],
               PAGE, bias=0.1)
    for k in range(3):                                              # violet ink dripping off its jaw
        q = (t * 2 + k / 3) % 1
        r.px(((k - 1) * 3, spine_y + Ln - 0.4, lz - 0.6 - q * 6), (150, 90, 220), bias=1)


boss('codex', codex, [('idle', 8, 120), ('attack', 8, 80)], 2.0)


# ===========================================================================
# the Thornmother: a dryad, bark-skinned, leaf-haired, a crown of thorny antlers; below the waist her skirt is roots.
# Cleansed, the thorns blossom and she settles into the Mother Oak.
# ===========================================================================
BARKSKIN = P(0.11, 0.16, 0.9)                  # pale birch
BARKSKIN_D = P(0.1, 0.2, 0.7)
LEAFHAIR = P(0.36, 0.55, 0.46)
LEAFHAIR_L = P(0.3, 0.5, 0.66)
ROOT = P(0.07, 0.42, 0.42)
ROOT_D = P(0.06, 0.45, 0.3)
ANTLER2 = P(0.06, 0.45, 0.42)
BLOSSOM = P(0.95, 0.4, 0.98)
SAP = (255, 200, 90)
SICK = (200, 120, 255)                   # her eyes while the blight has her


def _mother_body(r, t, i, anim, n):
    sway = math.sin(2 * math.pi * t) * 0.6
    lash = [0, -0.4, -0.8, 0.2, 1.0, 1.0, 0.7, 0.3, 0][i] if anim == 'lash' else 0.0
    slam = [0, 0.4, 0.8, 1.0, -0.4, -0.6, -0.5, -0.2, 0][i] if anim == 'slam' else 0.0
    weep = [0.2, 0.6, 1.0, 1.0, 1.0, 1.0, 1.0, 0.6, 0.2][i] if anim == 'weep' else 0.0
    # roots: her skirt spreading over the ground in a ring
    for k in range(9):
        a = k / 9 * 2 * math.pi + 0.15
        rx, ry = math.cos(a), math.sin(a)
        reach = 7.5 + (k % 3) * 1.4 + (2.5 if slam < 0 and ry > 0 else 0)
        pal = ROOT if r.faces((0, 0), (rx, ry)) else ROOT_D
        r.limb([(rx * 2.0, ry * 2.0, 6.0), (rx * 4.6, ry * 4.6, 1.8), (rx * reach, ry * reach, 0.4)], 1.8, 0.6, pal,
               bias=0.2 if r.faces((0, 0), (rx, ry)) else -1.0)
    # the skirt of roots woven up to her waist
    r.limb([(0, 0, 11.0), (0, 0, 6.5), (0, 0, 2.0)], 2.6, 4.6, ROOT, bias=0,
           deco=lambda c, pts: [r.pic.paint([q], ROOT, 3 if (q[0] + q[1] // 2) % 3 == 0 else c[q]) for q in c])
    bow = weep * 1.6
    chest = (0, 0.3 + bow * 0.4, 14.0)
    r.ball(chest, 2.6, 3.0, BARKSKIN, side=2.0)
    r.ball((0, 0, 11.6), 2.2, 1.6, BARKSKIN_D, side=1.8, bias=0.05)                         # her waist
    r.ball((chest[0], chest[1] + 0.2, chest[2] + 0.2), 2.8, 1.7, LEAFHAIR, side=2.2, bias=0.1,  # a bodice of leaves
           deco=lambda c, x, y, w, ry: [r.pic.paint([q], LEAFHAIR_L, 2) for q in c if (q[0] + q[1]) % 3 == 0 and c[q] == 2])
    for k in range(6):                                              # a collar of leaves at her throat
        a = k / 6 * 2 * math.pi
        r.ball((math.cos(a) * 1.6, 0.4 + bow * 0.6 + math.sin(a) * 1.2, 16.6 - bow * 0.4), 0.9, 0.7, LEAFHAIR_L, bias=0.12 if math.sin(a) > -0.3 else -0.2)
    hc = (sway * 0.3, 0.6 + bow, 18.6 - bow * 0.8)
    # hair: a long fall of leaves down her back
    for k in range(5):
        x = (k - 2) * 1.1
        tip = (x * 1.4 + sway * 0.6, -2.4 - abs(k - 2) * 0.4, 10.0 - (k % 2) * 1.5)
        r.limb([(hc[0] + x * 0.6, hc[1] - 0.8, hc[2] + 1.0), (x * 1.2, -2.0, 14.0), tip], 1.2, 0.9, LEAFHAIR if k % 2 else LEAFHAIR_L, bias=-0.6)
    # arms: long, ending in vines; the lash whips one out, the slam brings both down to call up the roots
    for s in (-1, 1):
        sh = (s * 2.8, 0.2, 15.6)
        if anim == 'lash' and s == 1:
            u = lash
            hand = (s * 4.6, 2.0 + max(0.0, u) * 4.0, 15.6 - max(0.0, -u) * -4.0 + max(0.0, u) * -2.0)
        elif anim == 'slam':
            up = max(0.0, slam)
            hand = (s * 3.4, 2.4 + (3.0 if slam < 0 else 0), 13.0 + up * 9.0 - (4.0 if slam < 0 else 0))
        elif anim == 'weep':
            hand = (s * 1.0, 3.4, 17.2 - bow * 0.6)
        else:
            hand = (s * 4.2, 1.0, 9.6 + math.sin(2 * math.pi * t + s) * 0.4)
        el = ((sh[0] + hand[0]) / 2 + s * 1.0, (sh[1] + hand[1]) / 2 - 0.4, (sh[2] + hand[2]) / 2)
        pal = BARKSKIN if r.near(s) else BARKSKIN_D
        bb = 0.4 if r.near(s) else -0.4
        if anim == 'weep':
            bb += 1.2
        r.limb([sh, el, hand], 0.9, 0.7, pal, bias=bb)
        # a vine trailing from the hand; in the lash it cracks out a long way
        if anim == 'lash' and s == 1 and lash > 0:
            L = lash * 14
            pts = bez3(hand, (hand[0] + 2, hand[1] + L * 0.6, hand[2] + 2), (hand[0] - 1, hand[1] + L, 2.0 + (1 - lash) * 4), 8)
        else:
            pts = bez3(hand, (hand[0] + s * 1.6, hand[1] + 0.6, hand[2] - 3), (hand[0] + s * 1.0, hand[1] + 0.4, max(0.6, hand[2] - 7)), 5)
        r.limb(pts, 0.6, 0.4, LEAFHAIR, bias=bb + 0.05)
        for q in pts[2::2]:
            r.px((q[0], q[1], q[2] + 0.6), ANTLER2, bias=bb + 0.1)
    # the head: a face of pale bark, a crown of thorny antlers
    r.ball(hc, 2.5, 2.7, BARKSKIN, bias=0.2)
    r.ball((hc[0], hc[1] - 0.8, hc[2] + 1.2), 2.8, 2.2, LEAFHAIR, bias=0.1)                # her hair over her crown
    for s in (-1, 1):
        base = (hc[0] + s * 1.2, hc[1] - 0.6, hc[2] + 2.2)
        mid = (hc[0] + s * 3.0, hc[1] - 1.0, hc[2] + 4.6)
        r.limb([base, mid, (hc[0] + s * 3.6, hc[1] - 1.6, hc[2] + 7.4)], 0.6, 0.35, ANTLER2, bias=-0.1)
        r.limb([mid, (hc[0] + s * 5.2, hc[1] - 0.8, hc[2] + 5.6)], 0.45, 0.3, ANTLER2, bias=-0.1)
        r.limb([(hc[0] + s * 2.2, hc[1] - 0.8, hc[2] + 3.4), (hc[0] + s * 1.6, hc[1] - 1.0, hc[2] + 6.0)], 0.4, 0.3, ANTLER2, bias=-0.1)
        r.px((hc[0] + s * 0.9, hc[1] + 2.4, hc[2] + 0.2), SICK, hc, bias=0.9)
        r.px((hc[0] + s * 0.9, hc[1] + 2.4, hc[2] + 0.8), (40, 30, 40), hc, bias=0.9)          # brows, knotted
        r.limb([(hc[0] + s * 2.0, hc[1] + 0.6, hc[2] + 1.6), (hc[0] + s * 2.6, hc[1] + 0.8, hc[2] - 2.6)], 0.9, 0.7, LEAFHAIR, bias=0.35)   # locks framing her face
    if weep:                                                        # tears of sap
        for s in (-1, 1):
            for k in range(1, 1 + int(weep * 4)):
                r.px((hc[0] + s * 0.9, hc[1] + 2.5, hc[2] - k * 0.5), SAP, hc, bias=1.0)
    if anim == 'slam' and slam < 0:                                 # roots burst out of the ground in front of her
        for k in range(5):
            x = (k - 2) * 2.2
            y = 6 + (i - 4) * 3 + (k % 2) * 1.5
            h = 3.0 + (k % 2) * 1.5
            r.limb([(x, y, 0), (x + 0.4, y + 0.3, h)], 1.0, 0.3, ROOT, bias=1.0)
    return hc


def _mother_oak(r, t, i, n):
    """The Mother Oak, cleansed: a trunk with her face at peace in the bark, a crown of leaves, blossom, gold motes."""
    grow = min(1.0, (i + 1) / (n * 0.5))
    for k in range(6):
        a = k / 6 * 2 * math.pi + 0.3
        r.limb([(math.cos(a) * 2.6, math.sin(a) * 2.6, 3.0), (math.cos(a) * 6.0, math.sin(a) * 6.0, 0.4)], 1.8, 0.8, ROOT if r.faces((0, 0), (math.cos(a), math.sin(a))) else ROOT_D,
               bias=0.2 if r.faces((0, 0), (math.cos(a), math.sin(a))) else -1)
    r.limb([(0, 0, 0.5), (0, 0, 10), (0.4, 0, 17)], 3.6, 2.6, ROOT, bias=0,
           deco=lambda c, pts: [r.pic.paint([q], ROOT, 3) for q in c if q[0] % 3 == 0 and c[q] == 2])
    for s in (-1, 1):                                               # her face, peaceful, closed eyes and a small smile
        r.px((s * 1.0, 2.8, 11.6), (60, 36, 30), (0, 0, 11), bias=0.9)
        r.px((s * 1.6, 2.6, 11.8), (60, 36, 30), (0, 0, 11), bias=0.9)
    r.px((0, 2.9, 9.8), (60, 36, 30), (0, 0, 10), bias=0.9)
    r.px((0.5, 2.9, 9.6), (60, 36, 30), (0, 0, 10), bias=0.9)
    for (x, y, z, rad) in ((0, 0, 23, 7.0), (-5, 1, 20, 4.6), (5, -1, 20.5, 4.8), (0, 3, 19.5, 4.4), (0, -3, 21, 4.6)):
        r.ball((x, y, z), rad * (0.6 + grow * 0.4), rad * 0.8 * (0.6 + grow * 0.4), LEAFHAIR_L, bias=0.5,
               deco=lambda c, x_, y_, w, ry: [r.pic.paint([q], LEAFHAIR_L, 3) for q in c if (q[0] * 2 + q[1] * 3) % 7 == 0 and c[q] == 2])
    for k in range(9):                                              # blossom opening across the crown
        if k < grow * 9:
            a = k * 2.4
            r.ball((math.cos(a) * 5.5, math.sin(a) * 3.0 + 2.0, 21 + math.sin(a * 1.7) * 3), 0.8, 0.7, BLOSSOM, bias=1.0)
    for k in range(5):                                              # gold motes drifting up
        q = (t + k / 5) % 1
        r.px((math.cos(k * 1.9) * 8, math.sin(k * 1.9) * 5, 2 + q * 26), (255, 224, 138), bias=3)


def thornmother(r, anim, t, i, n):
    if anim == 'cleansed':
        _mother_oak(r, t, i, n)
    else:
        _mother_body(r, t, i, anim, n)


boss('thornmother', thornmother, [('idle', 8, 130), ('lash', 9, 80), ('slam', 9, 85), ('weep', 9, 110), ('cleansed', 12, 140)], 2.2,
     canvas=(144, 144, 72, 136))


# ===========================================================================
# the Night Herald: tall, masked, floating over smoke, a herald's tabard with a broken sun on it, a great war horn in
# one hand and a black banner on a staff in the other. It blows the horn (blasts, dirges, the call) and raises the
# banner to bring up the army.
# ===========================================================================
HROBE = P(0.72, 0.35, 0.32)
HROBE_L = P(0.7, 0.3, 0.46)
TABARD = P(0.98, 0.55, 0.42)
MASK = P(0.1, 0.06, 0.94)
IVORY = P(0.11, 0.22, 0.9)
HGOLD = P(0.12, 0.65, 0.9)
BANNER = P(0.75, 0.3, 0.2)
SMOKE = P(0.72, 0.2, 0.36)
DOOM = (200, 150, 255)


def herald(r, anim, t, i, n):
    fl = 6.0 + math.sin(2 * math.pi * t) * 0.8
    blow = [0, 0.4, 0.8, 1.0, 1.0, 1.0, 0.7, 0.3][i] if anim == 'attack' else 0.0
    raise_ = [0, 0.4, 0.8, 1.0, 1.0, 1.0, 0.6, 0.2][i] if anim == 'summon' else 0.0
    sway = math.sin(2 * math.pi * t) * 0.6
    # smoke beneath it where its robe ends
    for k in range(6):
        a = k / 6 * 2 * math.pi + t * 2
        q = (t + k / 6) % 1
        r.ball((math.cos(a) * 3.0, math.sin(a) * 2.4, fl - 1.0 - q * 4.0), 1.8 * (1 - q * 0.6), 1.4 * (1 - q * 0.6), SMOKE,
               bias=0.2 if math.sin(a) > 0 else -0.8)
    # the tattered cape behind
    for k in range(5):
        x = (k - 2) * 1.6
        r.poly([(x - 1.0, -2.0, fl + 19.0), (x + 1.0, -2.0, fl + 19.0), (x * 1.3 + sway, -3.6, fl + 1.0 - (k % 2) * 1.5)], HROBE, bias=-1.0)
    # the robe: long, narrowing to the waist, its hem ragged
    r.limb([(0, 0, fl + 14.0), (0, 0, fl + 7.0), (0, 0.2, fl + 0.5)], 3.0, 5.2, HROBE, bias=0,
           deco=lambda c, pts: [r.pic.paint([q], HROBE, 3) for q in c if q[0] % 4 == 1 and c[q] == 2])
    for k in range(7):
        a = k / 7 * 2 * math.pi
        x, y = math.cos(a) * 4.6, math.sin(a) * 4.0
        r.poly([(x - 0.9, y, fl + 1.2), (x + 0.9, y, fl + 1.2), (x * 1.1, y * 1.1, fl - 1.6 - (k % 2))], HROBE,
               bias=0.1 if r.faces((0, 0), (x, y)) else -0.9)
    # the tabard: crimson, a broken sun on it in gold
    r.poly([(-2.2, 3.2, fl + 15.0), (2.2, 3.2, fl + 15.0), (2.6, 4.8, fl + 3.0), (0, 5.2, fl + 1.6), (-2.6, 4.8, fl + 3.0)], TABARD, bias=0.4,
           deco=lambda c, pts: [r.pic.paint([q], TABARD, 1) for q in c if c[q] == 2 and (q[0] + q[1]) % 9 == 0])
    sc = (0, 4.8, fl + 10.0)
    r.ball(sc, 1.4, 1.4, HGOLD, side=0.6, bias=0.45)
    for k in range(5):                                              # its rays, one of them broken off
        a = -math.pi / 2 + (k - 2) * 0.55
        if k != 3:
            r.limb([(sc[0] + math.cos(a) * 1.6, sc[1], sc[2] - math.sin(a) * 1.6), (sc[0] + math.cos(a) * 2.8, sc[1], sc[2] - math.sin(a) * 2.8)],
                   0.35, 0.3, HGOLD, bias=0.46)
    # shoulders: a mantle with tall points
    for s in (-1, 1):
        r.ball((s * 3.2, 0, fl + 14.6), 2.4, 1.8, HROBE_L, bias=0.2 if r.near(s) else -0.4)
        r.poly([(s * 3.0, 0, fl + 15.6), (s * 4.4, 0, fl + 15.6), (s * 4.0, -0.4, fl + 19.0)], HROBE_L, bias=0.15 if r.near(s) else -0.45)
    # arms: the horn in its right hand, the banner staff in its left
    hr_ = (4.2 - blow * 2.4, 2.0 + blow * 2.2, fl + 8.6 + blow * 7.6)
    hl_ = (-4.6, 1.6 + raise_ * 0.6, fl + 9.0 + raise_ * 6.0)
    for s, hand in ((1, hr_), (-1, hl_)):
        sh = (s * 3.4, 0.2, fl + 14.0)
        el = ((sh[0] + hand[0]) / 2 + s * 1.2, (sh[1] + hand[1]) / 2 - 0.6, (sh[2] + hand[2]) / 2 - 0.4)
        bb = 0.3 if r.near(s) else -0.5
        r.limb([sh, el, hand], 1.2, 1.0, HROBE_L if r.near(s) else HROBE, bias=bb + (1.6 if s == 1 and blow > 0.5 else 0))
        r.ball(hand, 0.9, 0.9, MASK, bias=bb + 0.1 + (1.6 if s == 1 and blow > 0.5 else 0))
    # the banner staff, its black pennant streaming
    top = (hl_[0] - 0.4, hl_[1] - 0.4, hl_[2] + 12.0)
    bot = (hl_[0] + 0.2, hl_[1] + 0.2, max(0.5, hl_[2] - 8.0))
    r.limb([bot, top], 0.45, 0.45, HGOLD.darker(0.25), bias=0.25 if r.near(-1) else -0.5)
    r.ball(top, 0.8, 0.8, HGOLD, bias=0.26 if r.near(-1) else -0.49)
    wave = math.sin(2 * math.pi * t * 2)
    flag = [(top[0], top[1], top[2] - 0.8), (top[0] - 4.0, top[1] - 1.0 + wave * 0.6, top[2] - 0.4 + wave * 0.5),
            (top[0] - 7.0, top[1] - 1.6 - wave * 0.6, top[2] - 1.6 - wave * 0.6), (top[0] - 5.4, top[1] - 1.2, top[2] - 4.2),
            (top[0] - 6.6, top[1] - 1.4, top[2] - 6.4 + wave * 0.4), (top[0], top[1], top[2] - 5.2)]
    r.poly(flag, BANNER, bias=0.24 if r.near(-1) else -0.51,
           deco=lambda c, pts: [r.pic.paint([q], BANNER, 1) for q in c if c[q] == 2 and (q[0] * 2 + q[1]) % 7 == 0])
    # the horn: an ivory war horn banded in gold; raised to the mask, it blows rings of doom
    if blow > 0.5:
        mouth = (0.0, 6.0, fl + 18.2)
        horn = bez3((hr_[0] - 0.4, hr_[1] + 0.4, hr_[2]), (1.2, 5.4, fl + 17.4), (0.6, 9.0, fl + 18.8), 6)
    else:
        horn = bez3((hr_[0], hr_[1] + 0.2, hr_[2] + 0.4), (hr_[0] + 2.6, hr_[1] + 1.6, hr_[2] + 2.6), (hr_[0] + 1.4, hr_[1] + 3.0, hr_[2] + 5.2), 6)
    hb = 0.6 if r.near(1) else -0.3
    if blow > 0.5:
        hb = 2.4
    r.limb(horn, 0.5, 1.4, IVORY, bias=hb, deco=lambda c, pts: [r.pic.paint([q], HGOLD, 2) for q in c
                                                              for j in (2, 4) if abs(q[0] - pts[j][0]) + abs(q[1] - pts[j][1]) < 1.2])
    r.ball(horn[-1], 1.5, 1.5, IVORY.darker(0.3), side=0.8, bias=hb + 0.05)                 # the horn's bell
    # the head: a tall double-peaked hood, a white mask with violet slits
    hc = (0, 1.0, fl + 18.4)
    r.ball((0, -0.4, fl + 18.8), 2.8, 3.0, HROBE, bias=0.3)
    for s in (-1, 1):
        r.poly([(s * 0.4, -0.4, fl + 20.6), (s * 2.4, -0.4, fl + 20.0), (s * 1.6, -1.2, fl + 25.0)], HROBE_L, bias=0.29)
    r.ball((0, 1.6, fl + 18.2), 1.9, 2.3, MASK, side=0.8, bias=0.5)
    for s in (-1, 1):
        r.px((s * 0.8, 2.6, fl + 18.8), DOOM, hc, bias=0.9)
        r.px((s * 0.8, 2.6, fl + 18.2), (40, 30, 60), hc, bias=0.9)
    r.px((0, 2.6, fl + 17.0), (40, 30, 60), hc, bias=0.9)
    if anim == 'attack' and i >= 3:                                 # the blast: rings of sound from the horn's bell
        b = horn[-1]
        for k, rad in enumerate(((i - 2) * 3.0, (i - 2) * 3.0 - 4.0)):
            if rad > 0:
                for j in range(int(rad * 3) + 4):
                    a = j / (rad * 3 + 4) * 2 * math.pi
                    r.px((b[0] + math.cos(a) * rad * 0.6, b[1] + 2 + rad, b[2] + math.sin(a) * rad * 0.6), DOOM if k == 0 else SMOKE.col(1), bias=5)
    if anim == 'summon' and i >= 3:                                 # the army rising: shadows welling up from the floor
        for k in range(4):
            a = k / 4 * 2 * math.pi + 0.6
            x, y = math.cos(a) * 9, math.sin(a) * 7
            h = min(1.0, (i - 2) / 3) * 4.0
            r.limb([(x, y, 0.2), (x, y, h)], 1.4, 0.9, SMOKE, bias=0.0)
            r.px((x + 0.4, y + 1.2, h - 0.6), (255, 170, 80), (x, y, h - 1), bias=0.3)


boss('herald', herald, [('idle', 8, 150), ('attack', 8, 95), ('summon', 8, 110)], 2.0, canvas=(144, 144, 72, 136))


# ===========================================================================
# the Shade Sentinel: a suit of hollow armour, rusted and green with age, shadow leaking from every joint, an empty
# helm with ember eyes, a crack down its breastplate with Aldric's journal caught inside; a notched greatsword and a
# tower shield with a faded sun. Beaten, it falls in a heap, the journal on top.
# ===========================================================================
RUST = P(0.06, 0.16, 0.54)
RUST_D = P(0.05, 0.2, 0.38)
PATINA = P(0.42, 0.3, 0.55)
STEEL4 = P(0.6, 0.1, 0.72)
LEATHERJ = P(0.07, 0.55, 0.5)
SHADE4 = P(0.76, 0.4, 0.3)
SUNF = P(0.12, 0.45, 0.7)


def _patina(r, seed):
    def deco(c, x, y, w, ry):
        from lib.draw2d import _h
        for q, b in c.items():                                       # a few patches of verdigris, never speckle
            if b == 2 and _h(q[0] // 3, q[1] // 3, seed) > 0.9 and (q[0] + q[1]) % 3:
                r.pic.paint([q], PATINA, 2)
    return deco


SENT = dict(body=RUST, dark=RUST_D, skin=RUST_D, hipw=2.8, leg=5.0, lr=2.0, stride=1.6, belly=(4.6, 3.0),
            chest=(6.0, 5.4, 4.8, 8.6), sw=6.4, shz=11.6, arm=8.0, ar=2.0, hand=1.8, headz=15.4, headfwd=0.6)


def sentinel(r, anim, t, i, n):
    if anim == 'cleansed':
        _sentinel_heap(r)
        return
    p = walk_pose('walk' if anim == 'walk' else 'idle', t, i, n, swing=0.4)
    if anim == 'walk':
        p['bob'] = abs(math.cos(2 * math.pi * t)) * 0.4 - 0.3       # heavy steps
    swing = [0, 0.4, 0.9, 1.0, -0.5, -1.0, -0.8, -0.3][i] if anim == 'cleave' else 0.0
    bash = [0, 0.5, 1.0, 0.2, -0.6, -0.6, -0.3, 0][i] if anim == 'bash' else 0.0
    up = max(0.0, swing)
    p['arms'] = {1: (1.2 + (6.0 if swing < 0 else 0) - up * 1.5, up * 15 + (swing * 2 if swing < 0 else 0), 0.4),
                 -1: (2.8 + max(0.0, -bash) * 3.0, 3.6 + max(0.0, bash) * 4.0, -1.0)}
    p['lean'] = (1.8 if swing < 0 else -up * 0.6) + max(0.0, -bash) * 1.6
    p['crouch'] = 0.8 if swing < -0.6 or bash < 0 else 0.0
    S = dict(SENT, chest_deco=_patina(r, 3))
    o = biped(r, S, p)
    ch = o['chest']
    # faulds: a skirt of plates over its hips
    for k in range(5):
        a = (k - 2) * 0.55
        r.poly([(math.sin(a) * 4.4 - 1.2, math.cos(a) * 3.0, o['hz'] + 2.4), (math.sin(a) * 4.4 + 1.2, math.cos(a) * 3.0, o['hz'] + 2.4),
                (math.sin(a) * 4.8 + 1.0, math.cos(a) * 3.4, o['hz'] - 1.4), (math.sin(a) * 4.8 - 1.0, math.cos(a) * 3.4, o['hz'] - 1.4)],
               RUST if r.faces((0, 0), (math.sin(a), math.cos(a))) else RUST_D, bias=0.3 if r.faces((0, 0), (math.sin(a), math.cos(a))) else -0.6)
    # the crack down its breastplate: shadow inside, the journal caught in it
    r.poly([(ch[0] - 0.6, ch[1] + 4.6, ch[2] + 4.0), (ch[0] + 1.0, ch[1] + 4.7, ch[2] + 3.0), (ch[0] + 1.6, ch[1] + 4.6, ch[2] - 2.4),
            (ch[0] - 0.4, ch[1] + 4.7, ch[2] - 3.2), (ch[0] - 1.4, ch[1] + 4.6, ch[2] + 0.4)], SHADE4, bias=0.5)
    r.poly([(ch[0] - 0.6, ch[1] + 5.0, ch[2] + 1.0), (ch[0] + 1.2, ch[1] + 5.0, ch[2] + 1.0), (ch[0] + 1.2, ch[1] + 5.0, ch[2] - 1.6),
            (ch[0] - 0.6, ch[1] + 5.0, ch[2] - 1.6)], LEATHERJ, bias=0.6)
    r.px((ch[0] + 0.3, ch[1] + 5.1, ch[2] - 0.2), (236, 200, 120), ch, bias=0.65)              # its clasp
    # pauldrons, layered
    for s in (-1, 1):
        sh = o['sh%d' % s]
        nb = 0.25 if r.near(s) else -0.4
        r.ball((sh[0] + s * 0.4, sh[1], sh[2] + 1.0), 3.0, 2.2, RUST if r.near(s) else RUST_D, bias=nb, deco=_patina(r, 5 + s))
        r.ball((sh[0] + s * 0.8, sh[1], sh[2] - 0.6), 2.6, 1.4, RUST_D, bias=nb - 0.02)
    # the helm: a tall bucket helm, a T-slit, nothing inside but dark and two embers
    hx, hy, hz = o['head']
    r.limb([(hx, hy, hz - 1.6), (hx, hy, hz + 2.6)], 2.6, 2.4, RUST, bias=0.2, deco=lambda c, pts: _patina(r, 9)(c, 0, 0, 0, 0))
    r.ball((hx, hy, hz + 2.8), 2.4, 1.0, RUST_D, bias=0.21)
    for k in range(-2, 3):                                           # the eye slit
        r.px((hx + k * 0.6, hy + 2.4, hz + 0.8), (20, 12, 28), (hx, hy, hz), bias=0.6)
    for k in range(0, 3):
        r.px((hx, hy + 2.4, hz + 0.4 - k * 0.7), (20, 12, 28), (hx, hy, hz), bias=0.6)
    for s in (-1, 1):
        r.px((hx + s * 0.9, hy + 2.5, hz + 0.8), EMBER[1], (hx, hy, hz), bias=0.7)
    # shadow leaking from its joints
    for k, (jx, jy, jz) in enumerate(((0, 0.4, hz - 1.6), (-SENT['sw'], 0.4, o['sh-1'][2] - 3), (SENT['sw'], 0.4, o['sh1'][2] - 3), (0, 0.6, o['hz'] + 1.2))):
        q = (t + k * 0.27) % 1
        r.ball((jx + math.sin(k + t * 6) * 0.6, jy, jz + q * 3.6), 1.1 * (1 - q * 0.5), 0.9 * (1 - q * 0.5), SHADE4, bias=-0.2 if k else 0.15)
    # the tower shield in its left hand, a faded sun on its face
    hl = o['hand-1']
    sx, sy, sz = hl[0] - 0.6, hl[1] + 1.6, hl[2] + 1.0
    shield = [(sx - 0.2, sy - 2.8, sz + 5.4), (sx + 0.2, sy + 2.8, sz + 5.4), (sx + 0.2, sy + 2.8, sz - 5.0), (sx, sy, sz - 6.4), (sx - 0.2, sy - 2.8, sz - 5.0)]
    if r.ca > 0.3:                                                  # from in front it is held across the body
        shield = [(sx - 0.6 + 2.6 * (k in (1, 2)) - 2.6 * (k in (0, 4)), sy + 1.0, z_) for k, (_, _, z_) in enumerate(shield)]
        shield[3] = (sx, sy + 1.0, sz - 6.4)
    sb = 0.8 if r.near(-1) or r.ca > 0.3 else -0.7
    r.poly(shield, RUST, bias=sb, deco=lambda c, pts: _patina(r, 13)(c, 0, 0, 0, 0))
    mid = (sum(q[0] for q in shield) / 5, sum(q[1] for q in shield) / 5 + 0.2, sz + 0.6)
    r.ball(mid, 1.4, 1.4, SUNF, side=0.5, bias=sb + 0.05)
    # the notched greatsword in its right hand
    hr = o['hand1']
    if swing > 0:
        tip = (hr[0] - 0.6, hr[1] - 1.0 - up * 2.0, hr[2] + 12.0)
    elif swing < 0:
        tip = (hr[0] - 3.0, hr[1] + 10.0, max(0.6, hr[2] - 5.0))
    else:
        tip = (hr[0] + 0.6, hr[1] + 3.0, 0.8)
    wb = (2.6 if swing < 0 or up > 0.5 else 0.4) if r.near(1) or swing else -0.6
    r.limb([hr, tip], 1.5, 0.9, STEEL4, bias=wb, deco=lambda c, pts: [r.pic.paint([q], STEEL4, 1) for q in c
                                                                     for k in (3,) if c[q] == 2 and (q[0] + q[1]) % 2 == 0 and abs(q[0] - pts[0][0]) % 7 == k])
    for f in (0.35, 0.6):                                           # notches in its edge
        q = (hr[0] + (tip[0] - hr[0]) * f, hr[1] + (tip[1] - hr[1]) * f, hr[2] + (tip[2] - hr[2]) * f)
        r.px((q[0] + 1.2, q[1], q[2]), (60, 50, 60), bias=wb + 0.05)
    r.limb([(hr[0] - 1.6, hr[1], hr[2]), (hr[0] + 1.6, hr[1], hr[2])], 0.45, 0.45, RUST_D, bias=wb + 0.02)   # the crossguard
    if anim == 'cleave' and i in (4, 5):                            # the shadow trail of the cut
        for k in range(8):
            a = k / 7
            r.px((hr[0] - 1 - a * 3, hr[1] + 6 + a * 4, hr[2] + 8 - a * 10), (150, 110, 220) if k % 2 else (90, 70, 150), bias=4)
    if anim == 'bash' and i >= 4:                                   # the quake: a ring of dust off the shield's rim
        rad = 4 + (i - 4) * 4
        for j in range(16):
            a = j / 16 * 2 * math.pi
            r.px((math.cos(a) * rad, 6 + math.sin(a) * rad * 0.8, 0.4), (170, 150, 130), bias=4)


def _sentinel_heap(r):
    """Cleansed: rusty empty armour in a heap, the journal lying on the breastplate."""
    r.ball((0, 0, 2.2), 5.4, 2.4, RUST, side=4.4, deco=_patina(r, 21))                     # the breastplate on its back
    r.ball((-4.6, 2.6, 1.6), 2.0, 1.6, RUST_D, bias=0.2)                                   # a pauldron
    r.ball((4.2, -2.0, 1.4), 2.2, 1.4, RUST_D, bias=-0.2)
    r.limb([(5.0, 3.0, 2.0), (6.6, 4.4, 2.0)], 2.2, 2.0, RUST, bias=0.3)                     # the helm, rolled away
    r.limb([(-7.0, -3.0, 0.6), (5.0, -6.0, 0.6)], 0.7, 0.5, STEEL4, bias=-0.5)               # the sword in the dirt
    r.poly([(-1.2, 0.2, 4.7), (1.4, 0.2, 4.7), (1.4, 2.4, 4.6), (-1.2, 2.4, 4.6)], LEATHERJ, bias=0.6)
    r.px((0.1, 1.3, 4.8), (236, 200, 120), bias=0.7)


boss('sentinel', sentinel, [('idle', 6, 300), ('walk', 8, 110), ('cleave', 8, 85), ('bash', 8, 90), ('cleansed', 1, 1000)], 2.0)


# ===========================================================================
# Shadowed Pip: a small boy wrapped in darkness like a blanket, only his face showing, hugging his wooden toy guard
# (painted like Wren: a blue gambeson, a grey tabard with a gold crest, a round buckler). He is scared, not cruel:
# he stamps and throws his arms up (attack), hides his face (hide), wails (cry).
# ===========================================================================
BLANKET = P(0.76, 0.42, 0.34)
BLANKET_L = P(0.74, 0.36, 0.48)
PIPSKIN = P(0.07, 0.3, 0.88)
PIPHAIR = P(0.07, 0.45, 0.42)
TOY_BLUE = P(0.6, 0.45, 0.58)
TOY_TABARD = P(0.6, 0.06, 0.8)
TOY_WOOD = P(0.08, 0.5, 0.6)
CREST = (232, 176, 75)
TEAR = (170, 220, 255)


def pip(r, anim, t, i, n):
    flare = [0, 0.5, 1.0, 1.0, 0.5, 0.1][i] if anim == 'attack' else 0.0
    hide = [0.3, 0.8, 1.0, 1.0, 1.0, 0.6][i] if anim == 'hide' else 0.0
    cry = [0.3, 0.8, 1.0, 1.0, 0.9, 0.5][i] if anim == 'cry' else 0.0
    shake = (0.4 if i % 2 else -0.4) if anim == 'hide' and i in (2, 3, 4) else 0.0
    step = math.sin(2 * math.pi * t) if anim == 'walk' else 0.0
    breathe = math.sin(2 * math.pi * t) * 0.3 if anim == 'idle' else 0.0
    stamp = 1.2 if anim == 'attack' and i in (2, 3) else 0.0
    # the hem of the blanket pooling on the ground, tendrils curling off it
    for k in range(8):
        a = k / 8 * 2 * math.pi + 0.2
        reach = 5.2 + flare * 4.0 + (k % 2) * 0.8 + step * 0.5 * (1 if k % 2 else -1)
        tip = (math.cos(a) * reach + shake, math.sin(a) * reach * 0.9, 0.3 + flare * (1.5 + (k % 3)))
        r.limb([(math.cos(a) * 3.4 + shake, math.sin(a) * 3.0, 2.4), tip], 1.4, 0.5 + flare * 0.3, BLANKET,
               bias=0.1 if r.faces((0, 0), (math.cos(a), math.sin(a))) else -0.9)
        if flare > 0.6:                                             # little grasping hands at the ends of the tendrils
            for f in (-1, 1):
                r.px((tip[0] + f * 0.6, tip[1], tip[2] + 0.8), BLANKET_L, bias=0.12)
    # the blanket itself: a lumpy dome, a hood over his head
    hz = 9.6 - hide * 1.6 + breathe
    r.limb([(shake, 0, 1.0), (shake, 0, 5.0), (shake, 0.2, hz - 1.2)], 5.0 + flare * 0.6, 3.6, BLANKET, bias=0,
           deco=lambda c, pts: [r.pic.paint([q], BLANKET_L, 2) for q in c if c[q] == 2 and (q[0] * 3 + q[1] * 2) % 11 == 0])
    hood = (shake, 0.0, hz)
    r.ball(hood, 3.4, 3.2, BLANKET, bias=0.05)
    r.poly([(shake - 0.8, -1.6, hz + 2.4), (shake + 0.8, -1.6, hz + 2.4), (shake + math.sin(2 * math.pi * t) * 0.6, -3.4, hz + 3.6)], BLANKET, bias=0.04)
    # his face peeking out of the hood: wavy brown fringe, big frightened eyes
    face = (shake, 2.0, hz - 0.4)
    if hide < 0.7:
        r.ball(face, 2.2, 2.1, PIPSKIN, side=0.8, bias=0.4)
        r.ball((shake, 2.3, hz + 1.2), 2.3, 0.9, PIPHAIR, side=0.9, bias=0.45)
        for s in (-1, 1):
            r.px((shake + s * 0.8, 3.0, hz - 0.2), (30, 24, 40), face, bias=0.9)
            r.px((shake + s * 0.8, 3.0, hz + 0.3), (250, 250, 255), face, bias=0.91)
            if cry:
                for k in range(1, 1 + int(cry * 3)):
                    r.px((shake + s * 0.9, 3.0, hz - 0.4 - k * 0.6), TEAR, face, bias=0.92)
        if cry > 0.6:
            r.px((shake, 3.0, hz - 1.3), (90, 30, 40), face, bias=0.9)                         # his mouth, wailing
            r.px((shake, 3.0, hz - 1.8), (90, 30, 40), face, bias=0.9)
    # his arms: hugging the toy, or thrown up in a tantrum, or over his face
    for s in (-1, 1):
        if flare > 0.3:
            hand = (shake + s * 3.6, 1.6, hz + 2.6 + flare * 2.0)
        elif hide > 0.6:
            hand = (shake + s * 0.6, 3.0, hz - 0.2)
        else:
            hand = (shake + s * 1.2, 3.2, hz - 3.4)
        sh = (shake + s * 2.4, 1.0, hz - 1.8)
        r.limb([sh, hand], 1.0, 0.8, BLANKET_L if r.near(s) else BLANKET, bias=0.5 if r.near(s) or hide > 0.6 else -0.3)
        r.ball(hand, 0.7, 0.7, PIPSKIN, bias=0.55 if r.near(s) or hide > 0.6 else -0.25)
    # the toy guard, hugged to his chest (or flung up with his arms in the tantrum)
    toy = (shake, 3.4, hz - 4.2) if flare <= 0.3 else (shake + 0.4, 2.6, 1.6)
    tb = 0.48 if flare <= 0.3 else 0.3
    r.limb([(toy[0], toy[1], toy[2] - 1.8), (toy[0], toy[1], toy[2] + 0.8)], 1.1, 1.1, TOY_BLUE, bias=tb)
    r.poly([(toy[0] - 0.6, toy[1] + 0.8, toy[2] + 0.6), (toy[0] + 0.6, toy[1] + 0.8, toy[2] + 0.6), (toy[0] + 0.6, toy[1] + 0.8, toy[2] - 1.4),
            (toy[0] - 0.6, toy[1] + 0.8, toy[2] - 1.4)], TOY_TABARD, bias=tb + 0.01)
    r.px((toy[0], toy[1] + 0.9, toy[2] - 0.2), CREST, toy, bias=tb + 0.02)
    r.ball((toy[0], toy[1], toy[2] + 1.8), 1.0, 1.0, TOY_WOOD, bias=tb + 0.01)                 # its painted head
    r.px((toy[0], toy[1] + 0.8, toy[2] + 1.6), (40, 30, 30), toy, bias=tb + 0.03)
    r.ball((toy[0] + 1.3, toy[1] + 0.5, toy[2] - 0.4), 1.0, 1.0, TOY_WOOD.darker(0.15), side=0.4, bias=tb + 0.015)   # its buckler
    if anim == 'attack' and i >= 2:                                 # the stamp: a ring of shadow off his feet
        rad = 3 + (i - 2) * 3.5
        for j in range(14):
            a = j / 14 * 2 * math.pi
            r.px((math.cos(a) * rad, math.sin(a) * rad * 0.9, 0.3), (150, 110, 220), bias=4)


boss('pip', pip, [('idle', 4, 400), ('walk', 8, 110), ('attack', 6, 100), ('hide', 6, 110), ('cry', 6, 120)], 1.7)


# ===========================================================================
# the Mirror Knight: Lio, taller, in Aldric's armour as the town's statue shows it, polished like a mirror: gold plate
# with white glints and a streak of reflected sky, a white cape, an open helm with a gold crest; the statue's cold
# smile on Lio's face, and under it Lio's freckles and blue eyes. A long sword and a round mirror shield.
# ===========================================================================
GOLDP = P(0.11, 0.55, 0.84)
GOLDP_D = P(0.09, 0.58, 0.62)
CAPEW = P(0.6, 0.06, 0.92)
LIOSKIN = P(0.07, 0.32, 0.92)
MIRROR = P(0.56, 0.12, 0.92)


def _mirror_shine(r):
    def deco(c, x, y, w, ry):
        for q, b in c.items():                                       # a streak of reflected sky, a hard white glint
            if b <= 2 and abs((q[0] - x) + (q[1] - y) * 0.8 + w * 0.3) < 0.6 and (q[1] - y) < ry * 0.3:
                r.pic.paint([q], GOLDP, 0)
    return deco


MK = dict(body=GOLDP, dark=GOLDP_D, skin=GOLDP_D, hipw=2.2, leg=6.4, lr=1.6, stride=2.4, belly=(3.6, 2.6),
          chest=(4.6, 4.4, 3.6, 9.0), sw=4.8, shz=12.4, arm=8.4, ar=1.5, hand=1.3, headz=16.4, headfwd=0.4)


def mirror_knight(r, anim, t, i, n):
    p = walk_pose('walk' if anim == 'walk' else 'idle', t, i, n, swing=0.6)
    cut = [0, -0.6, -1.0, 1.0, 0.6, -1.0, 1.0, 0.3][i] if anim == 'slash' else 0.0     # two cuts, left then right
    guard = [0.3, 0.8, 1.0, 1.0, 1.0, 0.6][i] if anim == 'guard' else 0.0
    p['arms'] = {1: (2.0 + abs(cut) * 3.0, 6.0 + cut * 2.0 if cut else 1.0, 2.0 + cut * 3.0 if cut else 0.0),
                 -1: (1.6 + guard * 3.4, 4.0 + guard * 5.0, -1.0 - guard * 0.5)}
    p['lean'] = abs(cut) * 0.8
    S = dict(MK, chest_deco=_mirror_shine(r))
    # the white cape behind
    sway = math.sin(2 * math.pi * t) * 0.6 + (0.8 if anim == 'walk' else 0)
    r.poly([(-3.6, -1.6, 15.6), (3.6, -1.6, 15.6), (4.4 + sway * 0.4, -3.6 - sway, 2.0), (0, -3.4 - sway, 1.4), (-4.4 + sway * 0.4, -3.6 - sway, 2.0)],
           CAPEW, bias=-1.2, deco=lambda c, pts: [r.pic.paint([q], CAPEW, 3) for q in c if q[0] % 3 == 0 and c[q] == 2])
    o = biped(r, S, p)
    # pauldrons and a gold sun on the breastplate (the family crest)
    for s in (-1, 1):
        sh = o['sh%d' % s]
        r.ball((sh[0] + s * 0.4, sh[1], sh[2] + 0.8), 2.0, 1.4, GOLDP if r.near(s) else GOLDP_D, bias=0.25 if r.near(s) else -0.4, deco=_mirror_shine(r))
    ch = o['chest']
    r.ball((ch[0], ch[1] + 3.6, ch[2] + 0.6), 1.2, 1.2, P(0.08, 0.7, 0.98), side=0.4, bias=0.4)
    # the head: an open helm with a gold crest, Lio's face in it: blue eyes, freckles, the statue's cold smile
    hx, hy, hz = o['head']
    r.ball((hx, hy, hz), 2.4, 2.6, GOLDP, bias=0.2)
    r.ball((hx, hy + 1.4, hz - 0.4), 1.7, 1.8, LIOSKIN, side=0.7, bias=0.35)
    for s in (-1, 1):
        r.px((hx + s * 0.7, hy + 2.6, hz), (70, 130, 220), (hx, hy + 1.4, hz - 0.4), bias=0.9)     # Aldric's blue eyes
        r.px((hx + s * 1.1, hy + 2.5, hz - 0.8), (200, 120, 90), (hx, hy + 1.4, hz - 0.4), bias=0.9)  # freckles
    for k in (-1, 0, 1):                                             # the smile, a little too fixed
        r.px((hx + k * 0.6, hy + 2.6, hz - 1.4 + (0.3 if k else 0)), (150, 70, 60), (hx, hy + 1.4, hz - 0.4), bias=0.9)
    r.limb([(hx, hy - 0.6, hz + 2.4), (hx, hy - 2.4, hz + 4.2), (hx, hy - 4.2, hz + 3.0)], 0.8, 0.5, P(0.08, 0.7, 0.98), bias=0.15)   # the crest
    # the sword: long, gold-hilted
    hr = o['hand1']
    if cut:
        tip = (hr[0] - cut * 8.0, hr[1] + 6.0, hr[2] + 1.0)
    else:
        tip = (hr[0] + 0.8, hr[1] + 2.4, max(0.8, hr[2] - 8.5))
    wb = 2.2 if cut else (0.4 if r.near(1) else -0.6)
    r.limb([hr, tip], 0.7, 0.5, MIRROR, bias=wb, deco=lambda c, pts: [r.pic.paint([q], MIRROR, 0) for q in c if c[q] <= 1])
    r.limb([(hr[0] - 1.2, hr[1], hr[2]), (hr[0] + 1.2, hr[1], hr[2])], 0.4, 0.4, GOLDP, bias=wb + 0.02)
    if anim == 'slash' and cut and i in (3, 4, 6, 7):                 # the gold arc of the cut
        for k in range(9):
            a = (k / 8 - 0.5) * 2.2
            r.px((hr[0] - math.sin(a) * 8 * (1 if cut > 0 else -1), hr[1] + math.cos(a) * 7, hr[2] + 1.0), (255, 226, 130) if k % 2 else (255, 246, 200), bias=4)
    # the round mirror shield
    hl = o['hand-1']
    sc = (hl[0] - 0.4, hl[1] + 1.0, hl[2] + 1.0)
    sb = 0.9 if r.near(-1) or guard > 0.5 else -0.7
    r.ball(sc, 3.0, 3.0, MIRROR, side=0.9, bias=sb,
           deco=lambda c, x, y, w, ry: [r.pic.px.__setitem__(q, (None, (240, 248, 255))) for q in c
                                        if abs((q[0] - x) - (q[1] - y)) < 0.7 and c[q] <= 2])
    r.ball(sc, 3.4, 3.4, GOLDP, side=1.0, bias=sb - 0.02)                                     # its gold rim
    if guard > 0.5:                                                 # the reflection gathering round it
        rad = 4 + guard * 4 + i
        for j in range(16):
            a = j / 16 * 2 * math.pi
            r.px((math.cos(a) * rad, math.sin(a) * rad, 0.4), (255, 220, 120), bias=4)


boss('mirror-knight', mirror_knight, [('idle', 6, 200), ('walk', 8, 100), ('slash', 8, 80), ('guard', 6, 110)], 2.0, canvas=(144, 144, 72, 136))


# ===========================================================================
# the Ice Warden: an orc guard turned to black ice, still at attention facing the road: glassy blue-black, pale
# cracks and frost on every edge, tusks of clear ice, a spear, and a brass message tube frozen in his left hand.
# ===========================================================================
BICE = P(0.62, 0.45, 0.36)
BICE_D = P(0.64, 0.5, 0.24)
FROSTE = P(0.55, 0.15, 0.95)
BRASS = P(0.12, 0.6, 0.82)


def _black_ice(r, seed):
    def deco(c, x, y, w, ry):
        from lib.draw2d import _h
        ys = [q[1] for q in c]
        top = min(ys) if ys else 0
        for q, b in c.items():
            if q[1] - top <= 1 and b <= 1:
                r.pic.paint([q], FROSTE, 1)                          # frost along the top edge
        for k in range(2):                                           # a pale crack or two through the ice
            x0 = x + (_h(seed, k, 1) - 0.5) * w
            for j in range(int(ry * 1.2)):
                q = (round(x0 + math.sin(j * 0.9 + k) * 1.2), round(y - ry * 0.5 + j))
                if q in c and c[q] >= 1:
                    r.pic.paint([q], FROSTE, 3)
    return deco


ORCI = dict(body=BICE, dark=BICE_D, skin=BICE_D, hipw=2.8, leg=5.2, lr=2.0, stride=1.8, belly=(4.4, 3.0),
            chest=(5.6, 5.0, 4.4, 8.4), sw=6.0, shz=11.4, arm=8.4, ar=1.9, hand=1.6, headz=14.8, headfwd=1.0)


def ice_warden(r, anim, t, i, n):
    p = walk_pose('idle', t, i, n)
    p['bob'] = 0.0                                                   # at attention: not a breath
    jab = [0, -0.5, 1.0, 0.2, -0.3, 1.0, 0.3, 0][i] if anim == 'thrust' else 0.0
    cast = [0, 0.4, 0.8, 1.0, 1.0, 0.6][i] if anim == 'cast' else 0.0
    p['arms'] = {1: (1.0 + max(0.0, jab) * 6.0 - max(0.0, -jab) * 1.5, 3.0 + cast * 9.0, 0.0),
                 -1: (2.4, 4.6, -1.4)}
    p['lean'] = max(0.0, jab) * 1.2
    S = dict(ORCI, chest_deco=_black_ice(r, 3))
    o = biped(r, S, p)
    # a mantle of ice over his shoulders
    for s in (-1, 1):
        sh = o['sh%d' % s]
        r.ball((sh[0] + s * 0.4, sh[1], sh[2] + 0.8), 2.6, 1.8, BICE if r.near(s) else BICE_D, bias=0.25 if r.near(s) else -0.4, deco=_black_ice(r, 5 + s))
        for k in range(2):                                           # icicles hanging off it
            r.limb([(sh[0] + s * (1.0 + k), sh[1] + 0.6, sh[2] - 0.4), (sh[0] + s * (1.0 + k), sh[1] + 0.6, sh[2] - 2.4 - k)], 0.45, 0.15, FROSTE,
                   bias=0.3 if r.near(s) else -0.35)
    # the head: an orc's, heavy-jawed, ears swept back, tusks of clear ice, a leather cap frozen solid
    hx, hy, hz = o['head']
    r.ball((hx, hy, hz), 3.0, 3.0, BICE, bias=0.2, deco=_black_ice(r, 9))
    r.ball((hx, hy + 1.6, hz - 1.4), 2.6, 1.6, BICE, side=2.0, bias=0.3)                    # the jaw
    for s in (-1, 1):
        r.poly([(hx + s * 2.0, hy - 0.2, hz + 0.6), (hx + s * 2.4, hy - 0.2, hz - 0.4), (hx + s * 4.2, hy - 1.4, hz + 1.0)], BICE_D, bias=0.1)   # ears
        r.limb([(hx + s * 1.0, hy + 2.6, hz - 1.8), (hx + s * 1.2, hy + 3.0, hz - 0.4)], 0.45, 0.2, FROSTE, bias=0.6)   # tusks
        r.px((hx + s * 0.9, hy + 2.5, hz + 0.4), (120, 220, 255), (hx, hy, hz), bias=0.8)                              # cold eyes
    r.ball((hx, hy - 0.2, hz + 2.0), 2.6, 1.0, BICE_D, side=2.6, bias=0.25)                 # the cap
    # the spear: a long haft, a leaf blade; frost along it
    hr = o['hand1']
    if jab > 0:
        tip = (hr[0] - 0.4, hr[1] + 12.0, hr[2] + 0.4)
        butt = (hr[0] + 0.4, hr[1] - 5.0, hr[2] - 0.4)
    elif cast > 0.5:
        tip = (hr[0], hr[1] + 1.0, hr[2] + 12.0)
        butt = (hr[0], hr[1], hr[2] - 4.0)
    else:
        tip = (hr[0] + 0.4, hr[1] + 0.6, hr[2] + 10.0)               # held upright, at attention
        butt = (hr[0], hr[1], 0.4)
    wb = 2.0 if jab > 0 else (0.4 if r.near(1) else -0.6)
    r.limb([butt, tip], 0.45, 0.45, BICE_D, bias=wb)
    d_ = [tip[k] - butt[k] for k in range(3)]
    L = math.sqrt(sum(v * v for v in d_)) or 1
    u = [v / L for v in d_]
    r.limb([tip, (tip[0] + u[0] * 2.4, tip[1] + u[1] * 2.4, tip[2] + u[2] * 2.4)], 0.9, 0.1, FROSTE, bias=wb + 0.02)
    # the message tube frozen in his left hand
    hl = o['hand-1']
    r.limb([(hl[0], hl[1] - 0.8, hl[2]), (hl[0], hl[1] + 1.6, hl[2] + 0.2)], 0.7, 0.7, BRASS, bias=0.9 if r.near(-1) else -0.3)
    r.px((hl[0], hl[1] + 1.8, hl[2] + 0.4), (255, 236, 170), bias=0.95 if r.near(-1) else -0.25)
    if cast > 0.5:                                                   # frost gathering at the spear's point
        for k in range(8):
            a = k / 8 * 2 * math.pi + t * 4
            r.px((tip[0] + math.cos(a) * 2.6, tip[1], tip[2] + 2.0 + math.sin(a) * 2.6), (210, 240, 255), bias=4)
    if anim == 'thrust' and jab > 0.5:
        for k in range(5):
            r.px((tip[0] + (k - 2) * 0.6, tip[1] + 3 + k, tip[2]), (220, 244, 255), bias=4)


boss('ice-warden', ice_warden, [('idle', 4, 400), ('thrust', 8, 70), ('cast', 6, 110)], 1.9)


# ===========================================================================
# the Shadows of Despair: shadows shaped like Elise, little Mae and a townsman, flat silhouettes of smoke with their
# backs always turned to Lio, their hems trailing off into the floor; the one colour is Elise's red scarf. They drift;
# their attack raises their hands and murmurs.
# ===========================================================================
SIL = P(0.75, 0.3, 0.2)
SIL_L = P(0.74, 0.25, 0.3)
SCARF = P(0.01, 0.8, 0.82)
WHISPER = (170, 140, 230)


def _shadow_person(r, base, h, kind, raise_, t, phase):
    """One silhouette, facing away (its front is -y): kind 'woman', 'child' or 'man'."""
    bx, by = base
    sway = math.sin(2 * math.pi * t + phase) * 0.4
    fl = 1.2 + math.sin(2 * math.pi * t + phase) * 0.4
    # the body: a robe-like silhouette narrowing into smoke at the floor
    r.limb([(bx + sway, by, fl + h * 0.62), (bx + sway * 0.6, by, fl + h * 0.3), (bx, by, fl)], h * 0.12, h * (0.2 if kind != 'man' else 0.16), SIL, bias=0)
    for k in range(3):
        q = (t + k / 3 + phase) % 1
        r.ball((bx + (k - 1) * h * 0.08, by + 0.4, fl - q * 2.0), h * 0.07 * (1 - q * 0.6), h * 0.05, SIL, bias=-0.1)
    sh = (bx + sway, by, fl + h * 0.66)
    for s in (-1, 1):                                               # arms: hanging, or lifted when they murmur
        hand = (bx + sway + s * h * (0.2 + raise_ * 0.1), by - 0.6 - raise_ * 1.0, fl + h * (0.36 + raise_ * 0.62))
        r.limb([(sh[0] + s * h * 0.12, by, sh[2]), hand], h * 0.05, h * 0.04, SIL_L if r.near(s) else SIL, bias=0.2 if r.near(s) else -0.3)
    head = (bx + sway, by - 0.2, fl + h * 0.82)
    r.ball(head, h * 0.11, h * 0.12, SIL, bias=0.1)
    if kind == 'woman':                                             # long hair down her back; the red scarf
        r.limb([(head[0], head[1] + 0.4, head[2]), (head[0] + sway, head[1] + 1.0, fl + h * 0.48)], h * 0.1, h * 0.07, SIL_L, bias=0.15)
        for k in range(4):
            a = k / 4 * 2 * math.pi
            r.ball((head[0] + math.cos(a) * h * 0.1, head[1] + math.sin(a) * h * 0.1, fl + h * 0.7), h * 0.05, h * 0.04, SCARF,
                   bias=0.3 if math.sin(a) > -0.2 else -0.2)
        r.limb([(head[0] + h * 0.06, head[1] + h * 0.1, fl + h * 0.68), (head[0] + h * 0.12 + sway, head[1] + h * 0.16, fl + h * 0.46)],
               h * 0.04, h * 0.03, SCARF, bias=0.32)                # its tail fluttering behind her
    elif kind == 'man':                                             # a bowler hat
        r.ball((head[0], head[1], head[2] + h * 0.1), h * 0.14, h * 0.03, SIL_L, side=h * 0.14, bias=0.2)
        r.ball((head[0], head[1], head[2] + h * 0.14), h * 0.08, h * 0.06, SIL, bias=0.21)
    else:                                                           # little Mae: two bunches of hair
        for s in (-1, 1):
            r.ball((head[0] + s * h * 0.12, head[1] + 0.2, head[2] + h * 0.02), h * 0.05, h * 0.05, SIL_L, bias=0.12)
    if raise_ > 0.6:                                                # the murmur: wisps rising from them
        for k in range(3):
            q = (t * 2 + k / 3) % 1
            r.px((head[0] + (k - 1) * 1.4, head[1], head[2] + 2 + q * 5), WHISPER, bias=3)


def despair(r, anim, t, i, n):
    raise_ = [0, 0.3, 0.7, 1.0, 1.0, 0.8, 0.3][i] if anim == 'attack' else 0.0
    drift = math.sin(2 * math.pi * t) * 0.6 if anim == 'walk' else 0.0
    people = [((-3.2 + drift, 1.0), 20.0, 'woman', 0.0), ((4.4, 2.6 + drift), 12.0, 'child', 1.7), ((-9.0, -3.0), 21.0, 'man', 3.1)]
    for (base, h, kind, ph) in people:
        _shadow_person(r, base, h, kind, raise_ * (1.0 if kind != 'man' or i > 1 else 0.5), t, ph)


boss('despair', despair, [('idle', 4, 420), ('walk', 8, 120), ('attack', 7, 95)], 2.3, canvas=(176, 160, 88, 140))


# ===========================================================================
# the Long Night's Vanguard: a flood of shadow soldiers in a block: kettle and nasal helmets with ember eyes, round
# shields locked along the front, a forest of spears, and a black banner with a broken sun over them. They march;
# their attack lowers every spear and the block lunges.
# ===========================================================================
SOLD = P(0.72, 0.25, 0.3)
SOLD_L = P(0.7, 0.2, 0.44)
HELM = P(0.66, 0.15, 0.5)
SHIELDV = P(0.74, 0.3, 0.38)


def _soldier(r, x, y, ph, anim, t, lower, front, helm_kind):
    step = math.sin(2 * math.pi * t * (2 if anim == 'walk' else 0) + ph) * 0.5
    bob = abs(step) * 0.6
    z0 = bob
    for s in (-1, 1):                                               # legs
        r.limb([(x + s * 0.8, y, z0 + 4.0), (x + s * 0.9, y + s * step, 0.3)], 0.8, 0.7, SOLD, bias=-0.1)
    r.limb([(x, y, z0 + 4.0), (x, y, z0 + 8.6)], 1.8, 1.6, SOLD, bias=0)                  # body
    hc = (x, y, z0 + 10.2)
    r.ball(hc, 1.4, 1.5, SOLD, bias=0.05)
    if helm_kind == 0:                                              # a kettle hat
        r.ball((x, y, z0 + 11.0), 2.2, 0.5, HELM, side=2.2, bias=0.1)
        r.ball((x, y, z0 + 11.4), 1.3, 0.9, HELM, bias=0.11)
    else:                                                           # a nasal helm
        r.ball((x, y, z0 + 11.0), 1.5, 1.4, HELM, bias=0.1)
        r.limb([(x, y + 1.3, z0 + 11.4), (x, y + 1.5, z0 + 9.8)], 0.3, 0.3, HELM, bias=0.12)
    for s in (-1, 1):
        r.px((x + s * 0.5, y + 1.4, z0 + 10.2), EMBER[1], hc, bias=0.5)
    # the spear: upright on the march, lowered forward in the attack
    hand = (x + 1.6, y + 0.6, z0 + 7.0)
    if lower > 0.4:
        a, b = (hand[0], hand[1] - 3.0, hand[2] + 0.4), (hand[0], hand[1] + 9.0 + lower * 2.0, hand[2] - 0.6)
    else:
        a, b = (hand[0], hand[1], 0.6), (hand[0] + 0.2, hand[1] - 0.2, hand[2] + 10.0)
    r.limb([a, b], 0.3, 0.3, SOLD_L, bias=0.3)
    r.px(b, (210, 200, 230), bias=0.32)
    if front:                                                       # the front rank's round shields, locked
        r.ball((x - 0.4, y + 1.8, z0 + 6.4), 2.0, 2.2, SHIELDV, side=0.6, bias=0.6,
               deco=lambda c, x_, y_, w, ry: [r.pic.paint([q], SHIELDV, 1) for q in c if abs(q[0] - x_) + abs(q[1] - y_) < 1.2])


def vanguard(r, anim, t, i, n):
    lower = [0, 0.5, 1.0, 1.0, 1.0, 1.0, 0.6, 0.2][i] if anim == 'attack' else 0.0
    lunge = [0, -0.5, 0, 2.0, 3.0, 2.4, 1.0, 0][i] if anim == 'attack' else 0.0
    rows = [(-6.0, 4), (0.0, 4), (6.0, 4)]                            # back, middle, front rank
    # the black banner at the back, a broken sun on it
    wave = math.sin(2 * math.pi * t * 2)
    pole = [(0.4, -8.0, 0.4), (0.4, -8.0, 26.0)]
    r.limb(pole, 0.4, 0.4, SOLD_L, bias=-2)
    top = pole[1]
    flag = [(top[0], top[1], top[2] - 0.6), (top[0] + 7.0, top[1] - 0.6 + wave * 0.8, top[2] - 0.2), (top[0] + 7.6, top[1] - 1.0 - wave * 0.6, top[2] - 7.0),
            (top[0] + 5.6, top[1] - 0.8, top[2] - 5.6), (top[0] + 3.8, top[1] - 0.6, top[2] - 8.0), (top[0], top[1], top[2] - 7.0)]
    r.poly(flag, BANNER, bias=-1.9)
    r.ball((top[0] + 3.8, top[1] - 0.3, top[2] - 3.6), 1.4, 1.4, HGOLD.darker(0.35), side=0.5, bias=-1.85)
    for ri, (y, cnt) in enumerate(rows):
        for c in range(cnt):
            x = (c - (cnt - 1) / 2) * 4.2 + (1.0 if ri == 1 else 0)
            yy = y + (lunge if ri == 2 else lunge * 0.6) + ((c * 7 + ri * 3) % 3 - 1) * 0.4
            _soldier(r, x, yy, c * 1.3 + ri * 0.7, anim, t, lower if ri >= 1 or lower > 0.9 else 0, ri == 2, (c + ri) % 2)


boss('vanguard', vanguard, [('idle', 4, 380), ('walk', 8, 110), ('attack', 8, 85)], 1.6, canvas=(176, 160, 88, 140))


# ===========================================================================
# the Hollow Vanguard: six towering shadows of the leaders who refused at the Council, each its own silhouette (the
# King of Aurel crowned, young Ithiel with a bow, the merfolk queen with a tiara and fins, the orc chief in a horned
# helm, the dwarf broad and bearded, the wolf-headed beastkin), each holding its race's Beacon, dark: an unlit
# lantern, a star, a conch, a frost crystal, an ember, a hearth bowl, each with a cold violet flame. Their attack
# lifts the Beacons together.
# ===========================================================================
HOLLOW = P(0.76, 0.3, 0.3)
HOLLOW_L = P(0.74, 0.24, 0.52)
DARKB = P(0.72, 0.12, 0.68)
VFLAME = [(220, 190, 255), (150, 110, 230)]


def _leader(r, x, y, kind, lift, t, ph):
    h = {'dwarf': 15.0, 'ithiel': 19.0}.get(kind, 21.0)
    w = {'dwarf': 1.25, 'orc': 1.3, 'queen': 0.85, 'ithiel': 0.85}.get(kind, 1.0)
    fl = 0.8 + math.sin(2 * math.pi * t + ph) * 0.3
    # the robe / body, its hem breaking into smoke
    r.limb([(x, y, fl + h * 0.64), (x, y, fl + h * 0.3), (x, y, fl)], h * 0.11 * w, h * 0.15 * w, HOLLOW, bias=0,
           deco=lambda c, pts: [r.pic.paint([q], HOLLOW_L, 2) for q in c if c[q] == 1])
    for s in (-1, 1):
        r.ball((x + s * h * 0.15 * w, y, fl + h * 0.64), h * 0.08 * w, h * 0.06, HOLLOW_L if r.near(s) else HOLLOW, bias=0.1 if r.near(s) else -0.2)
    head = (x, y + 0.2, fl + h * 0.8)
    r.ball(head, h * 0.14, h * 0.15, HOLLOW_L, bias=0.1)
    if kind == 'king':
        r.limb([(x, y - 0.4, fl + h * 0.6), (x, y - 0.9, fl + h * 0.08)], h * 0.2, h * 0.24, HOLLOW_L, bias=-0.6)     # a long mantle
        for k in range(5):
            a = k / 5 * 2 * math.pi
            r.limb([(head[0] + math.cos(a) * h * 0.09, head[1] + math.sin(a) * h * 0.09, head[2] + h * 0.08),
                    (head[0] + math.cos(a) * h * 0.1, head[1] + math.sin(a) * h * 0.1, head[2] + h * 0.16)], 0.35, 0.2, DARKB, bias=0.15)
        r.limb([(x, y + 0.9, fl + h * 0.74), (x, y + 1.0, fl + h * 0.62)], h * 0.06, h * 0.03, HOLLOW_L, bias=0.2)   # beard
    elif kind == 'ithiel':
        r.limb([(head[0], head[1] - 0.4, head[2]), (head[0], head[1] - 1.2, fl + h * 0.5)], h * 0.09, h * 0.06, HOLLOW_L, bias=-0.1)  # long hair
        for s in (-1, 1):
            r.poly([(head[0] + s * h * 0.08, head[1], head[2]), (head[0] + s * h * 0.09, head[1], head[2] + 0.8), (head[0] + s * h * 0.2, head[1] - 0.4, head[2] + 1.4)],
                   HOLLOW, bias=0.12)                               # pointed ears
        bow = bez3((x - h * 0.22, y + 1.0, fl + h * 0.75), (x - h * 0.3, y + 2.4, fl + h * 0.5), (x - h * 0.22, y + 1.0, fl + h * 0.25), 6)
        r.limb(bow, 0.35, 0.35, DARKB, bias=0.5)
    elif kind == 'queen':
        for s in (-1, 1):
            r.poly([(head[0] + s * h * 0.09, head[1], head[2]), (head[0] + s * h * 0.22, head[1] - 0.4, head[2] + 0.6), (head[0] + s * h * 0.1, head[1], head[2] + 1.6)],
                   HOLLOW_L, bias=0.12)                             # fins
        r.limb([(head[0], head[1] - 0.4, head[2]), (head[0] + math.sin(2 * math.pi * t) * 0.6, head[1] - 1.2, fl + h * 0.3)], h * 0.11, h * 0.08, HOLLOW_L, bias=-0.1)  # wavy hair
        r.ball((head[0], head[1], head[2] + h * 0.1), h * 0.07, h * 0.03, DARKB, side=h * 0.07, bias=0.16)   # tiara
    elif kind == 'orc':
        for s in (-1, 1):
            r.limb([(head[0] + s * h * 0.08, head[1], head[2] + h * 0.06), (head[0] + s * h * 0.2, head[1] + 0.4, head[2] + h * 0.14),
                    (head[0] + s * h * 0.2, head[1] + 0.8, head[2] + h * 0.24)], 0.7, 0.3, DARKB, bias=0.13)   # helm horns
            r.limb([(head[0] + s * 0.8, head[1] + h * 0.08, head[2] - h * 0.06), (head[0] + s * 0.9, head[1] + h * 0.1, head[2] - h * 0.01)], 0.35, 0.2, DARKB, bias=0.4)  # tusks
    elif kind == 'dwarf':
        r.ball((head[0], head[1] + 0.8, head[2] - h * 0.12), h * 0.12, h * 0.16, HOLLOW_L, side=h * 0.1, bias=0.3)   # a great beard
        r.ball((head[0], head[1], head[2] + h * 0.08), h * 0.14, h * 0.04, DARKB, side=h * 0.14, bias=0.15)          # kettle helm brim
    elif kind == 'beast':
        r.limb([(head[0], head[1] + 0.4, head[2] - 0.4), (head[0], head[1] + h * 0.18, head[2] - h * 0.04)], h * 0.07, h * 0.04, HOLLOW, bias=0.2)  # snout
        for s in (-1, 1):
            r.poly([(head[0] + s * h * 0.04, head[1], head[2] + h * 0.07), (head[0] + s * h * 0.11, head[1], head[2] + h * 0.06),
                    (head[0] + s * h * 0.08, head[1] - 0.2, head[2] + h * 0.2)], HOLLOW, bias=0.14)                       # ears
    for s in (-1, 1):                                               # eyes: two cold violet points
        r.px((head[0] + s * h * 0.04, head[1] + h * 0.1, head[2] + h * 0.01), VFLAME[0], head, bias=0.6)
    # the dark Beacon, held before them, lifted in the attack
    hand = (x + h * 0.05, y + 1.6, fl + h * (0.45 + lift * 0.5))
    r.limb([(x + h * 0.12, y + 0.2, fl + h * 0.62), hand], 0.8, 0.7, HOLLOW_L, bias=0.4)
    b = (hand[0], hand[1] + 0.6, hand[2] + 1.2)
    sym = {'king': 'lantern', 'ithiel': 'star', 'queen': 'conch', 'orc': 'crystal', 'dwarf': 'ember', 'beast': 'hearth'}[kind]
    if sym == 'lantern':
        r.limb([(b[0], b[1], b[2] - 1.0), (b[0], b[1], b[2] + 1.2)], 1.0, 1.0, DARKB, bias=0.5)
    elif sym == 'star':
        for k in range(5):
            a = k / 5 * 2 * math.pi
            r.limb([b, (b[0] + math.cos(a) * 1.6, b[1], b[2] + math.sin(a) * 1.6)], 0.45, 0.2, DARKB, bias=0.5)
    elif sym == 'conch':
        r.limb([(b[0] - 1.0, b[1], b[2] - 0.6), (b[0] + 1.2, b[1], b[2] + 0.8)], 1.0, 0.4, DARKB, bias=0.5)
    elif sym == 'crystal':
        r.poly([(b[0] - 0.8, b[1], b[2]), (b[0], b[1], b[2] + 2.2), (b[0] + 0.8, b[1], b[2]), (b[0], b[1], b[2] - 1.6)], DARKB, bias=0.5)
    elif sym == 'ember':
        r.ball(b, 1.1, 1.0, DARKB, bias=0.5)
    else:
        r.ball(b, 1.4, 0.6, DARKB, side=1.4, bias=0.5)
    flick = (t * 3 + ph) % 1
    r.px((b[0], b[1] + 0.2, b[2] + 1.4 + flick * (1 + lift * 2)), VFLAME[0], bias=0.7)
    r.px((b[0], b[1] + 0.2, b[2] + 0.8), VFLAME[1], bias=0.69)


def hollow_vanguard(r, anim, t, i, n):
    lift = [0, 0.3, 0.7, 1.0, 1.0, 0.7, 0.3][i] if anim == 'attack' else 0.0
    kinds = ['beast', 'dwarf', 'king', 'ithiel', 'queen', 'orc']
    for k, kind in enumerate(kinds):                               # in an arc, facing out
        a = (k - 2.5) / 2.5 * 1.1
        x, y = math.sin(a) * 22.0, math.cos(a) * 10.0 - 7.0
        _leader(r, x, y, kind, lift, t, k * 1.1)


boss('hollow-vanguard', hollow_vanguard, [('idle', 4, 420), ('attack', 7, 110)], 1.9, canvas=(224, 176, 112, 160))


# ===========================================================================
# the Hollow Keeper (the Black Knight): Aldric's soul in cracked black plate cut like his old Keeper armour, grey-violet
# light leaking through the cracks, a T-visor with two dying-ember eyes, frost on his gauntlets and boots, a tattered
# black cloak, the black lantern (the family lantern's hexagon in black iron, a violet flame, the dent on the same
# side as Flick's) and a black Dawnbreaker greatsword (villains-and-bosses.md §2). One figure for every stage:
#   'whole'  Ch 12, the duel: full armour, hairline cracks
#   'split'  Ch 21: badly cracked, shadow pouring out, the helm split: Aldric's grey, tired face
#   'bare1'..'bare3'  Ch 27, helmetless: whole, then flaking, then barely holding, his light flickering violet and gold
# ===========================================================================
KARMOR = P(0.76, 0.28, 0.34)
KARMOR_D = P(0.77, 0.3, 0.22)
KCRACK = [(184, 168, 216), (138, 122, 168)]
KGOLD = [(255, 224, 138), (232, 176, 75)]
KFROST = P(0.55, 0.16, 0.94)
KEYE = (255, 138, 61)
KFLAME = (154, 106, 224)
AGED = P(0.08, 0.1, 0.62)                       # Aldric's grey face
AGED_HAIR = P(0.6, 0.04, 0.8)


def _cracks(r, n, seed, gold=False):
    def deco(c, x, y, w, ry):
        from lib.draw2d import _h
        cols = KGOLD if gold else KCRACK
        for k in range(n):
            x0 = x + (_h(seed, k, 1) - 0.5) * w * 1.4
            y0 = y + (_h(seed, k, 2) - 0.5) * ry * 1.2
            ln = 2 + int(_h(seed, k, 3) * ry)
            for j in range(ln):
                q = (round(x0 + math.sin(j * 1.3 + k) * 0.8 + (j * (0.5 if k % 2 else -0.5))), round(y0 + j))
                if q in c and c[q] >= 1:
                    r.pic.px[q] = (None, cols[0] if j % 3 == 0 else cols[1])
                    r.pic.part[q] = TOP
    return deco


def _flaking(r, seed):
    def deco(c, x, y, w, ry):
        from lib.draw2d import _h
        for q in list(c):
            if _h(q[0] // 3, q[1] // 3, seed) > 0.88:
                r.pic.px[q] = (KARMOR_D, 4)                         # plates gone: the shadow under them
    return deco


KEEPER = dict(body=KARMOR, dark=KARMOR_D, skin=KARMOR_D, hipw=2.6, leg=6.6, lr=1.9, stride=2.0, belly=(4.0, 2.8),
              chest=(5.4, 5.0, 4.2, 9.6), sw=5.8, shz=13.0, arm=8.8, ar=1.8, hand=1.5, headz=17.4, headfwd=0.6,
              chest_shape=lambda x, y, w, ry: set(D.ell(x, y, w, ry, p=3.0)))


def keeper(stage):
    nc = {'whole': 1, 'split': 4, 'bare1': 3, 'bare2': 4, 'bare3': 5}[stage]

    def draw(r, anim, t, i, n):
        base = anim.rstrip('X23')
        gold = stage == 'bare3' and i % 2 == 1                      # phase 3: his light flickers violet and gold
        p = walk_pose('walk' if base == 'walk' else 'idle', t, i, n, swing=0.5)
        cut = [0, 0.5, 1.0, 1.0, -0.6, -1.0, -0.8, -0.3][min(i, 7)] if base == 'slash' else 0.0
        up = max(0.0, cut)
        p['arms'] = {1: (1.6 - up * 1.4 + (6.5 if cut < 0 else 0), up * 16 + (cut * 2 if cut < 0 else 0) + 1.0, 0.4),
                     -1: (1.0, 0.6, 0.6)}
        p['lean'] = (1.6 if cut < 0 else -up * 0.6)
        p['crouch'] = 0.8 if cut < -0.6 else 0.0
        deco = _cracks(r, nc, 3, gold)
        if stage in ('bare2', 'bare3'):
            fl, cr = _flaking(r, 5), deco

            def deco(c, x, y, w, ry):                               # noqa: F811
                fl(c, x, y, w, ry)
                cr(c, x, y, w, ry)
        # the tattered black cloak behind
        sway = math.sin(2 * math.pi * t) * 0.6 + (0.8 if base == 'walk' else 0)
        pts = [(-4.0, -1.8, 16.6), (4.0, -1.8, 16.6)]
        for k in range(5, -1, -1):
            x = -4.6 + k * 1.84
            pts.append((x + sway * 0.3, -3.6 - sway, 1.0 + (k % 2) * 2.4))
        r.poly(pts, KARMOR_D, bias=-1.2)
        o = biped(r, dict(KEEPER, chest_deco=deco), p)
        # the coat of his old Keeper armour, cut long: plated skirts to the knee, a belt with a square buckle
        hz_ = o['hz']
        for k in range(6):
            a = (k - 2.5) * 0.62
            fx, fy = math.sin(a), math.cos(a)
            front = r.faces((0, 0), (fx, fy))
            r.poly([(fx * 3.6 - fy * 1.2, fy * 2.8 + fx * 0.6, hz_ + 2.0), (fx * 3.6 + fy * 1.2, fy * 2.8 - fx * 0.6, hz_ + 2.0),
                    (fx * 4.4 + fy * 1.2, fy * 3.4 - fx * 0.6, hz_ - 3.6), (fx * 4.4 - fy * 1.2, fy * 3.4 + fx * 0.6, hz_ - 3.6)],
                   KARMOR if front else KARMOR_D, bias=0.3 if front else -0.7)
        r.ball((0, 0.2, hz_ + 2.4), 4.2, 0.8, KARMOR_D, side=3.4, bias=0.35)
        r.px((0, 3.5, hz_ + 2.4), (90, 80, 110), (0, 0, hz_ + 2.4), bias=0.4)
        # pauldrons (Aldric's), frost on gauntlets and boots
        for s in (-1, 1):
            sh = o['sh%d' % s]
            r.ball((sh[0] + s * 0.5, sh[1], sh[2] + 1.0), 2.6, 1.9, KARMOR if r.near(s) else KARMOR_D, bias=0.25 if r.near(s) else -0.4,
                   deco=_cracks(r, max(1, nc // 2), 7 + s, gold))
            h = o['hand%d' % s]
            r.ball(h, 1.6, 1.5, KFROST, bias=(0.32 if r.near(s) else -0.3) + (2.0 if s == 1 and (up > 0.5 or cut < 0) else 0))
        for s in (-1, 1):
            r.px((s * KEEPER['hipw'], 1.4, 0.6), KFROST.col(1), bias=0.3 if r.near(s) else -0.5)
        # shadow pouring out of the cracks from the split stage on
        if nc >= 3:
            for k in range(3 + nc):
                q = (t + k / (3 + nc)) % 1
                a = k * 2.4
                r.px((math.cos(a) * 4.5, math.sin(a) * 3.0 + 1.0, 6 + (k % 4) * 3 + q * 5), (90, 76, 120) if not gold else KGOLD[1], bias=2)
        # the head
        hx, hy, hz = o['head']
        if stage == 'whole':
            r.limb([(hx, hy, hz - 1.4), (hx, hy, hz + 2.4)], 2.4, 2.4, KARMOR, bias=0.2, deco=lambda c, pts: _cracks(r, 1, 9)(c, 0, 0, 2, 2))
            r.limb([(hx, hy + 1.6, hz + 3.0), (hx, hy - 2.0, hz + 3.0)], 0.6, 0.5, KARMOR_D, bias=0.25)   # a ridge over the crown
            for k in range(-2, 3):
                r.px((hx + k * 0.6, hy + 2.4, hz + 0.8), (14, 10, 20), (hx, hy, hz), bias=0.6)
            for k in range(3):
                r.px((hx, hy + 2.4, hz + 0.2 - k * 0.7), (14, 10, 20), (hx, hy, hz), bias=0.6)
            for s in (-1, 1):
                r.px((hx + s * 0.9, hy + 2.5, hz + 0.8), KEYE, (hx, hy, hz), bias=0.7)
        else:
            # Aldric's face: grey, tired, ember eyes; grey hair; in the split stage, the helm's broken halves either side
            r.ball((hx, hy + 0.3, hz), 2.1, 2.4, AGED, bias=0.25)
            r.ball((hx, hy - 0.6, hz + 1.4), 2.3, 1.4, AGED_HAIR, bias=0.24)
            for s in (-1, 1):
                r.px((hx + s * 0.8, hy + 2.2, hz + 0.2), KEYE, (hx, hy, hz), bias=0.7)
                r.px((hx + s * 0.8, hy + 2.2, hz + 0.8), (60, 56, 66), (hx, hy, hz), bias=0.7)   # heavy brows
            if stage.startswith('bare'):
                r.ball((hx, hy + 1.6, hz - 1.6), 1.6, 1.2, AGED_HAIR, side=1.2, bias=0.3)       # a short grey beard
            if stage == 'split':
                for s in (-1, 1):
                    r.poly([(hx + s * 1.6, hy + 1.0, hz + 2.8), (hx + s * 2.8, hy + 0.6, hz + 2.4), (hx + s * 2.6, hy - 0.4, hz - 1.6),
                            (hx + s * 1.8, hy + 0.8, hz - 1.0)], KARMOR, bias=0.3 if r.near(s) else 0.1)
        # the black lantern in his left hand: the family lantern's hexagon, black iron, a violet flame
        hl = o['hand-1']
        lc = (hl[0] - 0.4, hl[1] + 0.8, hl[2] - 3.2 + math.sin(2 * math.pi * t) * 0.3)
        lb = 0.5 if r.near(-1) else -0.6
        r.limb([(hl[0], hl[1] + 0.6, hl[2] - 0.6), (lc[0], lc[1], lc[2] + 1.8)], 0.25, 0.25, KARMOR_D, bias=lb)
        r.limb([(lc[0], lc[1], lc[2] - 1.4), (lc[0], lc[1], lc[2] + 1.4)], 1.3, 1.3, KARMOR_D, bias=lb,
               deco=lambda c, pts: [r.pic.px.__setitem__(q, (None, KFLAME if not gold else KGOLD[0])) for q in c
                                    if c[q] == 2 and abs(q[0] - round((pts[0][0] + pts[-1][0]) / 2)) <= 0])
        r.poly([(lc[0] - 1.4, lc[1], lc[2] + 1.4), (lc[0] + 1.4, lc[1], lc[2] + 1.4), (lc[0] + 0.4, lc[1], lc[2] + 2.6), (lc[0] - 0.4, lc[1], lc[2] + 2.6)],
               KARMOR, bias=lb + 0.01)                              # its cap, the dent on its left corner
        # the black Dawnbreaker
        hr = o['hand1']
        if cut > 0:
            tip = (hr[0] - 0.6, hr[1] - 1.0 - up * 2.0, hr[2] + 13.0)
        elif cut < 0:
            tip = (hr[0] - 3.4, hr[1] + 11.0, max(0.6, hr[2] - 5.0))
        else:
            tip = (hr[0] + 0.6, hr[1] + 3.0, 0.8)
        wb = (2.4 if cut else 0.4) if (r.near(1) or cut) else -0.6
        r.limb([hr, tip], 1.5, 0.7, KARMOR_D, bias=wb, deco=lambda c, pts: [r.pic.px.__setitem__(q, (None, KCRACK[1] if not gold else KGOLD[1]))
                                                                         for q in c if c[q] == 1 and (q[0] + q[1]) % 3 == 0])
        r.limb([(hr[0] - 1.8, hr[1], hr[2]), (hr[0] + 1.8, hr[1], hr[2])], 0.5, 0.5, KARMOR, bias=wb + 0.02)
        if base == 'slash' and i in (4, 5, 6):                       # the Dawnbreaker Cut: a black arc of fire, a journal page beside it
            for k in range(12):
                a = (k / 11 - 0.5) * 2.4
                q = (hr[0] - math.sin(a) * 9, hr[1] + 5 + math.cos(a) * 7, hr[2] + 6 - k)
                r.px(q, (40, 30, 56) if k % 3 else (KFLAME if not gold else KGOLD[0]), bias=4)
                r.px((q[0], q[1], q[2] + 0.8), (70, 52, 100), bias=4)
            r.px((hr[0] + 3, hr[1] + 6, hr[2] + 4), (244, 232, 200), bias=4.1)
            r.px((hr[0] + 3.6, hr[1] + 6, hr[2] + 4), (244, 232, 200), bias=4.1)
    return draw


boss('black-knight', keeper('whole'), [('idle', 4, 400), ('walk', 8, 110), ('slash', 8, 80)], 2.0, canvas=(160, 160, 80, 148))
_k21w, _k21s = keeper('whole'), keeper('split')
boss('keeper-21', lambda r, a, t, i, n: (_k21s if a.endswith('X') else _k21w)(r, a, t, i, n),
     [('idle', 4, 400), ('walk', 8, 110), ('slash', 8, 80), ('idleX', 4, 400), ('walkX', 8, 110), ('slashX', 8, 80)], 2.1,
     canvas=(160, 160, 80, 148))
_hk = {'': keeper('bare1'), '2': keeper('bare2'), '3': keeper('bare3')}
boss('hollow-keeper', lambda r, a, t, i, n: _hk[a[-1] if a[-1] in '23' else ''](r, a, t, i, n),
     [('idle', 4, 400), ('walk', 8, 110), ('slash', 8, 80), ('idle2', 4, 400), ('walk2', 8, 110), ('slash2', 8, 80),
      ('idle3', 4, 300), ('walk3', 8, 100), ('slash3', 8, 75)], 3.0, canvas=(224, 224, 112, 208))


# ===========================================================================
# the Siren of Grey Water: a singing shadow on a black rock in the bay, the details your passes gave her kept: long
# wavy teal hair, a sky-blue blouse under a navy corset, a teal skirt draped over the rock, a beaded necklace,
# emerald earrings; the slate rock with weed, in a pool with foam round it; and in her hand the white flag of peace.
# She sings (notes rising, a hand to her chest), flicks the water into a spray, and raises both arms for the breaker.
# ===========================================================================
SIR_SKIN = P(0.55, 0.16, 0.74)
SIR_HAIR = P(0.47, 0.5, 0.62)
SIR_HAIR_D = P(0.49, 0.55, 0.42)
BLOUSE = P(0.56, 0.3, 0.86)
CORSET = P(0.64, 0.5, 0.36)
SKIRT = P(0.47, 0.45, 0.5)
SLATE = P(0.62, 0.14, 0.4)
SLATE_D = P(0.64, 0.16, 0.28)
WEED = P(0.3, 0.45, 0.45)
WATERP = P(0.55, 0.35, 0.5)
FOAM = (226, 240, 244)
EMERALD = (90, 220, 150)
NOTE = (200, 230, 255)


def siren(r, anim, t, i, n):
    sing = [0.3, 0.7, 1.0, 1.0, 1.0, 0.7, 0.3][i] if anim == 'sing' else 0.0
    flick = [0, 0.5, 1.0, 1.0, 0.5, 0][i] if anim == 'attack' else 0.0
    raise_ = [0, 0.4, 0.8, 1.0, 1.0, 0.5][i] if anim == 'raise' else 0.0
    sway = math.sin(2 * math.pi * t) * 0.5
    # the pool, foam round the rock
    ring = [(math.cos(a) * 10.0, math.sin(a) * 8.0, 0.05) for a in (j / 20 * 2 * math.pi for j in range(20))]
    r.poly(ring, WATERP, bias=-8, deco=lambda c, pts: [r.pic.paint([q], WATERP, 1) for q in c if (q[0] * 2 + q[1] * 5 + i) % 13 == 0])
    for j in range(24):                                             # foam where the water meets the rock
        a = j / 24 * 2 * math.pi
        r.px((math.cos(a) * 6.6, math.sin(a) * 5.0, 0.3), FOAM if (j + i) % 3 else (180, 210, 220), bias=-0.4 if math.sin(a) < 0 else 0.6)
    # the rock: slate, two blocks, weed hanging off it
    boxy_ = lambda x, y, w, ry: set(D.ell(x, y, w, ry, p=2.8))       # noqa: E731
    r.ball((0.6, -0.6, 3.4), 6.0, 4.0, SLATE, side=5.2, shape=boxy_, bias=-0.5)
    r.ball((-1.6, 1.2, 2.2), 4.2, 2.6, SLATE_D, side=3.8, shape=boxy_, bias=-0.2)
    for k in range(5):
        a = k / 5 * 2 * math.pi + 0.4
        x, y = math.cos(a) * 5.0, math.sin(a) * 4.0
        r.limb([(x, y, 5.6), (x * 1.06 + sway * 0.4, y * 1.06, 2.4), (x * 1.1, y * 1.1, 0.6)], 0.6, 0.4, WEED,
               bias=0.0 if r.faces((0, 0), (x, y)) else -1.0)
    # her skirt draped over the rock's front, the blouse and corset, sitting
    hz = 7.4
    r.poly([(-2.8, 0.6, hz + 0.6), (2.8, 0.6, hz + 0.6), (3.4, 3.8, hz - 4.2), (0.4, 4.2, hz - 5.0), (-3.0, 3.8, hz - 4.4)], SKIRT, bias=0.3,
           deco=lambda c, pts: [r.pic.paint([q], SKIRT, 3) for q in c if q[0] % 3 == 0 and c[q] == 2])
    r.ball((0, 0.4, hz + 0.6), 3.0, 1.6, SKIRT, side=2.6, bias=0.2)
    chest = (0, 0.4, hz + 4.4)
    r.ball(chest, 2.2, 2.6, BLOUSE, side=1.8, bias=0.25)
    r.ball((0, 0.6, hz + 2.8), 2.0, 1.4, CORSET, side=1.7, bias=0.3)
    # her hair, long and wavy down her back
    lift = sing * 1.0
    hc = (sway * 0.3, 0.6 - lift * 0.4, hz + 8.8 + lift * 0.4)
    for k in range(4):
        x = (k - 1.5) * 1.1
        r.limb([(hc[0] + x * 0.6, hc[1] - 1.0, hc[2] + 0.8), (x * 1.1 + sway, -1.8, hz + 5.0), (x * 1.3 + sway * 1.4, -2.4, hz + 0.6)],
               1.0, 0.8, SIR_HAIR if k % 2 else SIR_HAIR_D, bias=-0.6)
    # arms: a hand to her chest as she sings, one flicking the water, both raised for the breaker; the white flag in her left
    for s in (-1, 1):
        sh = (s * 2.0, 0.4, hz + 6.0)
        if raise_:
            hand = (s * 3.0, 1.0, hz + 5.0 + raise_ * 5.0)
        elif s == 1 and flick:
            hand = (3.6 + flick * 1.6, 2.4 + flick * 2.0, hz + 2.2 - flick * 1.4)
        elif s == 1 and sing:
            hand = (0.6, 2.2, hz + 4.2)
        else:
            hand = (s * 2.8, 1.6, hz + 1.6)
        r.limb([sh, hand], 0.7, 0.6, SIR_SKIN, bias=0.4 if r.near(s) or (s == 1 and (sing or flick)) else -0.3)
        if s == -1:
            top = (hand[0] - 0.2, hand[1] + 0.2, hand[2] + 5.0)
            r.limb([hand, top], 0.2, 0.2, WOOD3, bias=0.45 if r.near(-1) else -0.25)
            r.poly([(top[0], top[1], top[2]), (top[0] - 2.6, top[1] - 0.4 + sway * 0.3, top[2] - 0.2), (top[0] - 2.4, top[1] - 0.4, top[2] - 1.8), (top[0], top[1], top[2] - 1.6)],
                   P(0.6, 0.02, 0.97), bias=0.46 if r.near(-1) else -0.24)                  # the white flag of peace
    # her head: a pale face, eyes shut as she sings, mouth open; emerald earrings; the necklace of beads
    r.ball(hc, 2.0, 2.2, SIR_SKIN, bias=0.3)
    r.ball((hc[0], hc[1] - 0.6, hc[2] + 1.2), 2.3, 1.5, SIR_HAIR, bias=0.32)
    for s in (-1, 1):                                               # her hair framing her face
        r.limb([(hc[0] + s * 1.9, hc[1] + 0.2, hc[2] + 0.6), (hc[0] + s * 2.3, hc[1] + 0.4, hc[2] - 3.4)], 0.8, 0.6, SIR_HAIR, bias=0.31)
    for s in (-1, 1):
        r.px((hc[0] + s * 0.8, hc[1] + 1.9, hc[2] + 0.1), (40, 60, 70) if sing else (230, 250, 255), hc, bias=0.9)
        r.px((hc[0] + s * 1.9, hc[1] + 0.8, hc[2] - 0.8), EMERALD, hc, bias=0.95)
    if sing > 0.5:
        r.px((hc[0], hc[1] + 2.3, hc[2] - 1.0), (60, 30, 50), hc, bias=0.9)
    for k in range(5):
        a = (k - 2) * 0.5
        r.px((math.sin(a) * 1.8, 0.4 + math.cos(a) * 1.8, hz + 5.2 - abs(k - 2) * 0.3), (236, 230, 250), chest, bias=0.6)
    if sing:                                                        # notes rising off her song
        for k in range(3):
            q = (t * 1.5 + k / 3) % 1
            r.px((math.sin(k * 2.1) * 3 + q * 2, 1.0, hz + 9.0 + q * 7.0), NOTE, bias=3)
            r.px((math.sin(k * 2.1) * 3 + q * 2 + 0.6, 1.0, hz + 9.6 + q * 7.0), NOTE, bias=3)
    if flick > 0.5:                                                 # the spray
        for k in range(8):
            a = k / 8 * 2 * math.pi + i
            r.px((5.0 + math.cos(a) * (2 + flick * 3), 4.0 + math.sin(a) * (2 + flick * 3), hz + 1.0), (190, 230, 250), bias=4)
    if raise_ > 0.6:                                                # the breaker gathering at the pool's edge
        for j in range(20):
            a = j / 20 * 2 * math.pi
            r.px((math.cos(a) * 10.5, math.sin(a) * 8.6, 0.8 + (j % 2) * 0.6), FOAM, bias=4)


WOOD3 = P(0.08, 0.4, 0.55)
boss('siren', siren, [('idle', 4, 400), ('sing', 7, 120), ('attack', 6, 80), ('raise', 6, 100)], 2.8, canvas=(176, 160, 88, 148))
