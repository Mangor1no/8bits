"""Lio's two dark selves as they were drawn on the rig (2026-12-19), before they were drawn by hand: the record behind
boss_handdrawn.py. The people among the mobs, which were in here too, are drawn by hand now (handdrawn/shades).
"""
import math

from lib import draw2d as D
from builders import mob_drawn as MD
from builders import boss_rig as BR
from builders.mob_drawn import P, EMBER

W, H, GX, GY = MD.W, MD.H, MD.GX, MD.GY
K = 2.0                                                   # a chibi of 15-16 units: Lio's height


def chibi(**kw):
    """A short body under a big head (head radius `hr`, its centre at `headz`)."""
    S = dict(hipw=1.5, leg=3.2, lr=1.1, stride=1.6, belly=(2.6, 1.8), chest=(3.0, 2.8, 2.4, 5.4), sw=3.0, shz=7.4,
             arm=4.4, ar=1.0, hand=0.95, headz=11.4, headfwd=0.3, hr=3.6)
    S.update(kw)
    return S


def swing(i):
    return [0, 0.5, 1.0, 1.0, -0.6, -1.0, -0.7, -0.2][i]


def blade(r, a, b, pal, w=0.5, bias=0.4):
    r.limb([a, b], w, w * 0.6, pal, bias=bias)


# ===========================================================================
# Lio's two dark selves, each its own figure, unmistakably Lio: his messy fringe, his scarf, his sword, and a face
# painted pixel by pixel for each view (big two-tone eyes under the fringe, brows, a mouth), the way the cast's
# faces are, not built from shapes.
#   lios-doubt  Lio at 16 made of shadow: smoke rising off him, hollow pale eyes, a small frown; the one thing in
#               colour is the burnt cake he holds out
#   shadow-lio  Lio older, taller, in the Keeper's armour, black with the Book's ink: violet eyes, its light in the
#               cracks of his armour and round his edge, ink dripping
# ===========================================================================
DOUBT = P(0.75, 0.28, 0.4)
DOUBT_D = P(0.76, 0.32, 0.26)
DOUBT_SKIN = P(0.72, 0.14, 0.7)
DOUBT_HAIR = P(0.77, 0.34, 0.2)
INKL = P(0.74, 0.25, 0.24)
INKL_D = P(0.75, 0.28, 0.15)
INK_SKIN = P(0.72, 0.14, 0.56)
INK_HAIR = P(0.76, 0.3, 0.12)
VLIGHT = [(196, 160, 255), (140, 110, 210)]

# the face, in screen pixels from the head's centre, per view (the left views are these mirrored):
#   eye: (x, y, width): two rows of the eye's light over one of its dark; brow over each eye; the mouth
FACE = {'down': dict(eyes=[(-5, 1, 2), (3, 1, 2)], mouth=[(-1, 6), (0, 6), (1, 6)]),
        'dr': dict(eyes=[(-1, 1, 2), (5, 1, 1)], mouth=[(3, 6), (4, 6)]),
        'right': dict(eyes=[(5, 1, 1)], mouth=[(6, 6)])}


def _paint_face(r, hc, kind):
    """The face on the projected head (painted after it, so nothing covers it; not from behind)."""
    view = r.view
    if view not in FACE:
        return
    f = FACE[view]
    light = (232, 232, 248) if kind == 'doubt' else VLIGHT[0]
    deep = (150, 146, 180) if kind == 'doubt' else VLIGHT[1]
    line = (24, 18, 36)

    def paint(x, y):
        cx, cy = round(x), round(y)
        pc = r.pic.px
        for (ex, ey, w) in f['eyes']:
            for dx in range(w):
                for dy, col in ((0, light), (1, light), (2, deep)):
                    q = (cx + ex + dx, cy + ey + dy)
                    pc[q] = (None, col)
                    r.pic.part[q] = MD.TOP
            for dx in range(-1 if w == 2 else 0, w + (1 if w == 2 else 0)):   # the brow, a little cross for the Doubt
                q = (cx + ex + dx, cy + ey - 2 + (1 if kind == 'doubt' and ((dx < 0) == (ex < 0)) else 0))
                pc[q] = (None, line)
                r.pic.part[q] = MD.TOP
        for (mx, my) in f['mouth']:
            q = (cx + mx, cy + my + (1 if kind == 'doubt' and mx == f['mouth'][0][0] else 0))
            pc[q] = (None, line)
            r.pic.part[q] = MD.TOP
    r.later(hc, paint, bias=2.0)


def _fringe(r, hc, hr, pal):
    """Lio's hair: a cap over the crown, messy spikes over the brow (stopping above the eyes), a tuft on top."""
    hx, hy, hz = hc
    r.ball((hx, hy + 0.3, hz + hr * 0.5), hr * 1.08, hr * 0.72, pal, bias=0.26,
           deco=lambda c, x, y, w, ry: [r.pic.paint([q], pal, 2 if (q[0] + q[1]) % 5 else 1) for q in c if c[q] < 2])   # a dark cap, a few glints
    for k in range(6):
        x = (k - 2.5) * hr * 0.32
        r.poly([(hx + x - hr * 0.2, hy + hr * 0.62, hz + hr * 0.62), (hx + x + hr * 0.2, hy + hr * 0.62, hz + hr * 0.62),
                (hx + x + hr * 0.1, hy + hr * 0.92, hz + hr * 0.32 - (k % 2) * hr * 0.12)], pal, bias=0.6)
    for s in (-1, 1):                                               # locks over his ears
        r.limb([(hx + s * hr * 0.85, hy + hr * 0.1, hz + hr * 0.4), (hx + s * hr * 0.95, hy + hr * 0.25, hz - hr * 0.3)], hr * 0.22, hr * 0.15, pal, bias=0.4)
    r.poly([(hx - 0.5, hy - 0.8, hz + hr * 1.0), (hx + 0.5, hy - 0.8, hz + hr * 1.0), (hx + 1.0, hy - 2.0, hz + hr * 1.45)], pal, bias=0.27)


def _lio_self(kind):
    older = kind == 'shadow'
    body, dark, skin, hair = (INKL, INKL_D, INK_SKIN, INK_HAIR) if older else (DOUBT, DOUBT_D, DOUBT_SKIN, DOUBT_HAIR)

    def fn(r, anim, t, i, n, p):
        u = swing(i) if anim == 'attack' else 0.0
        up = max(0.0, u)
        p['arms'] = {1: (1.0 + (3.6 if u < 0 else 0), up * 8 + 0.4, 0.2),
                     -1: ((2.0, 2.0, -0.8) if not older and not u else (0.6, 0.4, 0.2))}
        p['lean'] += 1.2 if u < 0 else 0
        S = chibi(body=body, dark=dark, skin=skin, leg=3.8 if older else 3.2, headz=12.6 if older else 11.4,
                  hr=3.3 if older else 3.6, chest=(3.3, 3.2, 2.7, 6.0) if older else (3.0, 2.8, 2.4, 5.4),
                  sw=3.4 if older else 3.0, shz=8.0 if older else 7.4,
                  chest_deco=BR._cracks(r, 3, 11) if older else None)
        sway = math.sin(2 * math.pi * t) * 0.5
        if older:                                                   # the Keeper's cloak
            r.poly([(-3.0, -1.2, 10.2), (3.0, -1.2, 10.2), (3.6 + sway, -2.8, 1.0), (0, -3.0, 2.2), (-3.6 + sway, -2.8, 1.0)], INKL_D, bias=-1.2)
        o = BR.biped(r, S, p)
        if older:
            for s in (-1, 1):                                       # pauldrons, the Keeper's sun on his chest
                sh = o['sh%d' % s]
                r.ball((sh[0] + s * 0.4, sh[1], sh[2] + 0.6), 1.9, 1.3, INKL if r.near(s) else INKL_D, bias=0.25 if r.near(s) else -0.4,
                       deco=BR._cracks(r, 1, 13 + s))
            ch = o['chest']
            r.ball((ch[0], ch[1] + 2.6, ch[2] + 0.4), 0.9, 0.9, P(0.74, 0.2, 0.5), side=0.3, bias=0.4)
        else:                                                       # his Wick tunic: a belt
            r.ball((0, 0.2, o['hz'] + 2.0), 2.8, 0.5, DOUBT_D, side=2.4, bias=0.35)
        hx, hy, hz = o['head']
        hc = (hx, hy, hz)
        r.ball(hc, S['hr'], S['hr'] * 0.95, skin, bias=0.2)
        _fringe(r, hc, S['hr'], hair)
        _paint_face(r, (hx, hy, hz + 0.2), kind)
        for k in range(6):                                          # his scarf, round his neck, its tail behind
            a = k / 6 * 2 * math.pi
            r.ball((hx + math.cos(a) * 2.0, hy + math.sin(a) * 1.6, o['hz'] + S['shz'] + 0.6), 0.9, 0.65, dark,
                   bias=0.35 if math.sin(a) > -0.2 else -0.2)
        r.limb([(hx + 1.0, hy - 1.4, o['hz'] + S['shz'] + 0.4), (hx + 2.2 + sway * 2, hy - 3.2, o['hz'] + S['shz'] - 1.6)], 0.7, 0.45, dark, bias=-0.3)
        # his sword
        hr_ = o['hand1']
        tip = ((hr_[0] - 0.4, hr_[1] - 0.6, hr_[2] + 6.4) if up > 0.3 else
               (hr_[0] - 1.6, hr_[1] + 6.4, max(0.6, hr_[2] - 2.0)) if u < 0 else (hr_[0] + 0.4, hr_[1] + 1.6, 0.6))
        blade(r, hr_, tip, P(0.74, 0.12, 0.5) if not older else INKL_D, 0.7, 2.0 if u else (0.4 if r.near(1) else -0.6))
        if anim == 'attack' and i in (4, 5):
            for k in range(8):
                a = (k / 7 - 0.5) * 2.0
                r.px((hr_[0] - math.sin(a) * 6, hr_[1] + 3 + math.cos(a) * 4, hr_[2]), VLIGHT[k % 2] if older else (140, 120, 180), bias=4)
        if not older:
            if not u and r.view != 'up':                            # the burnt cake held out: the one thing in colour
                hl = o['hand-1']
                c = (hl[0] * 0.4, hl[1] + 1.0, hl[2] + 0.4)
                r.limb([c, (c[0], c[1], c[2] + 1.2)], 1.7, 1.7, P(0.06, 0.6, 0.4), bias=1.0,
                       deco=lambda cc, pts: [r.pic.paint([q], P(0.06, 0.5, 0.18), 4) for q in cc if cc[q] <= 1])
                r.px((c[0], c[1], c[2] + 2.1), (80, 80, 80), bias=1.1)
                r.px((c[0] + 0.8, c[1] + 1.4, c[2] + 1.2), EMBER[1], bias=1.1)
            for k in range(4):                                      # smoke rising off him
                q = (t + k / 4) % 1
                r.px(((k - 1.5) * 2.0, -0.4, hz + S['hr'] * 1.2 + q * 4.0), (100, 84, 130) if q < 0.6 else (70, 58, 96), bias=-0.5)
        else:
            for k in range(3):                                      # ink dripping off him
                q = (t * 2 + k / 3) % 1
                r.px(((k - 1) * 1.6, 1.0, 5.0 - q * 4.6), (10, 8, 16), bias=0.8)
            for k in range(3):                                      # the Book's violet light flickering off him
                q = (t + k / 3) % 1
                r.px((math.cos(k * 2.1) * 3.4, math.sin(k * 2.1) * 2.4, 4 + q * 9), VLIGHT[k % 2], bias=2)
    return fn


def _as_boss(fn):
    def draw(r, anim, t, i, n):
        p = BR.walk_pose('walk' if anim == 'walk' else 'idle', t, i, n, swing=0.6)
        fn(r, anim, t, i, n, p)
    return draw


BR.boss('lios-doubt', _as_boss(_lio_self('doubt')), [('idle', 10, 110), ('walk', 8, 90), ('attack', 8, 70)], 2.3, canvas=(112, 112, 56, 104))
BR.boss('shadow-lio', _as_boss(_lio_self('shadow')), [('idle', 10, 110), ('walk', 8, 90), ('attack', 8, 65)], 2.5, canvas=(112, 112, 56, 104))
