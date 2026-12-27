"""The people mobs, drawn (2026-12-19) on the rig like the beasts and bosses, but in the cast's chibi proportions
(a big head with a readable face on a short body, Lio's height), each its own figure with its own attack
(combat-shadows.js names the abilities):

  hollow-knight     a small copy of the Hollow Keeper: cracked black plate, T-visor, heater shield; Shield Wall
  long-night-shade  a shadow foot-soldier, nasal helm, tattered cape, legs fading into smoke; Two Cuts
  ink-shade         hooded, ink-black, dripping, a curved sabre; Ink Step (melts to a puddle and runs)
  snow-shade        a frost troll: horned helm, a mantle of ice, a club; Snowball
  mine-shade        an orc miner: overalls, a kettle helmet with its lamp still lit, a pickaxe; Cave-in
  slag-imp          curled horns, bat wings, a lizard tail, slag glowing through its skin; Slag Glob
  net-wraith        a drowned fisherman: cap, open vest, dripping beard, trident and net; Fishing Net
  silent-ghost      a yurei: long black hair over her face, a white robe, floating; Hush
  page-wraith       a hooded scribe of ink with a quill-wand and pages turning round it; Written Lines

Registered in mob_drawn.MOBS, so creatures.build_kind packs them like every other drawn mob.
"""
import math

from lib import draw2d as D
from builders import mob_drawn as MD
from builders import boss_rig as BR
from builders.mob_drawn import P, EMBER

W, H, GX, GY = MD.W, MD.H, MD.GX, MD.GY
COUNTS = {'idle': 4, 'walk': 8, 'attack': 8, 'death': 6}
ANIMS = [('idle', 4, 360), ('walk', 8, 100), ('attack', 8, 80), ('death', 6, 110)]
K = 2.0                                                   # a chibi of 15-16 units: Lio's height
STEEL = P(0.64, 0.12, 0.66)
WOOD = P(0.08, 0.4, 0.5)


def chibi(**kw):
    """A short body under a big head (head radius `hr`, its centre at `headz`)."""
    S = dict(hipw=1.5, leg=3.2, lr=1.1, stride=1.6, belly=(2.6, 1.8), chest=(3.0, 2.8, 2.4, 5.4), sw=3.0, shz=7.4,
             arm=4.4, ar=1.0, hand=0.95, headz=11.4, headfwd=0.3, hr=3.6)
    S.update(kw)
    return S


def swing(i):
    return [0, 0.5, 1.0, 1.0, -0.6, -1.0, -0.7, -0.2][i]


def person(fn):
    def draw(view, anim, t, i):
        pic = D.Pic(W, H)
        r = BR.BigRig(pic, view, K, GX, GY)
        n = COUNTS[anim]
        p = BR.walk_pose('walk' if anim == 'walk' else 'idle', t, i, n, swing=0.6)
        if anim == 'death':                                         # buckles to its knees; then the smoke takes it
            u = i / max(1, n - 1)
            p['crouch'] = u * 2.0
            p['lean'] = u * 1.6
        fn(r, anim, t, i, n, p)
        r.draw()
        return pic
    return draw


def head(r, o, S, skin, eyes, glow=True, deco=None, bias=0.2):
    """The big head and its face: two tall eyes (a lit pixel over a dark one, like the cast's), set low on the face."""
    hx, hy, hz = o['head']
    hr = S['hr']
    hc = (hx, hy, hz)
    r.ball(hc, hr, hr * 0.95, skin, bias=bias, deco=deco)
    if eyes:
        for s in (-1, 1):
            e = (hx + s * hr * 0.38, hy + hr * 0.9, hz - hr * 0.12)
            r.px(e, eyes, hc, bias=bias + 0.6)
            r.px((e[0], e[1], e[2] - 0.6), eyes if glow else (30, 22, 36), hc, bias=bias + 0.6)
    return hc


def blade(r, a, b, pal, w=0.5, bias=0.4):
    r.limb([a, b], w, w * 0.6, pal, bias=bias)


# ---- the hollow knight
def hollow_knight(r, anim, t, i, n, p):
    u = swing(i) if anim == 'attack' else 0.0
    up = max(0.0, u)
    p['arms'] = {1: (1.0 + (3.5 if u < 0 else 0), up * 8 + 0.4, 0.2), -1: (2.0, 2.6, -0.8)}
    S = chibi(body=BR.KARMOR, dark=BR.KARMOR_D, skin=BR.KFROST, chest_deco=BR._cracks(r, 2, 3))
    o = BR.biped(r, S, p)
    hc = head(r, o, S, BR.KARMOR, None, deco=BR._cracks(r, 1, 7))
    hx, hy, hz = hc
    for kx in (-1, 0, 1):                                           # the T-visor
        r.px((hx + kx * 0.7, hy + 3.4, hz), (14, 10, 20), hc, bias=0.8)
    for kz in (0.7, 1.4):
        r.px((hx, hy + 3.4, hz - kz), (14, 10, 20), hc, bias=0.8)
    for s in (-1, 1):
        r.px((hx + s * 0.8, hy + 3.5, hz), BR.KEYE, hc, bias=0.85)
    r.limb([(hx, hy + 2.6, hz + 3.0), (hx, hy - 2.6, hz + 3.0)], 0.5, 0.4, BR.KARMOR_D, bias=0.25)   # a ridge over the helm
    hl = o['hand-1']
    sx, sy, sz = hl[0], hl[1] + 1.0, hl[2] + 0.6
    front = r.near(-1) or r.ca > 0.3
    r.poly([(sx - 1.8, sy, sz + 2.4), (sx + 1.8, sy, sz + 2.4), (sx + 1.6, sy, sz - 1.0), (sx, sy, sz - 3.0), (sx - 1.6, sy, sz - 1.0)],
           BR.KARMOR_D, bias=0.9 if front else -0.7)
    r.px((sx, sy + 0.1, sz + 0.2), (138, 122, 168), bias=0.95 if front else -0.65)
    hr_ = o['hand1']
    tip = (hr_[0] - 0.4, hr_[1] - 0.6, hr_[2] + 6.0) if up > 0.3 else (hr_[0] - 1.6, hr_[1] + 6.0, max(0.6, hr_[2] - 2.0)) if u < 0 else (hr_[0] + 0.4, hr_[1] + 1.6, 0.6)
    blade(r, hr_, tip, STEEL, 0.6, 2.0 if u else (0.4 if r.near(1) else -0.6))


# ---- the long-night shade
SHADE = P(0.75, 0.3, 0.42)
SHADE_D = P(0.76, 0.33, 0.28)


def long_night_shade(r, anim, t, i, n, p):
    u = [0, 0.6, 1.0, -0.8, 0.4, 1.0, -0.8, 0][i] if anim == 'attack' else 0.0
    p['arms'] = {1: (1.6 + abs(u) * 2.4, 4.0 + u * 1.6 if u else 0.4, 0.8 + u * 2.4 if u else 0.0), -1: (0.4, 0.2, 0)}
    S = chibi(body=SHADE, dark=SHADE_D, skin=SHADE_D, legpal=SHADE_D)
    sway = math.sin(2 * math.pi * t) * 0.5
    r.poly([(-2.6, -1.2, 9.0), (2.6, -1.2, 9.0), (3.0 + sway, -2.6, 2.0), (1.0, -2.8, 3.2), (-0.8, -3.0, 1.4), (-3.0 + sway, -2.6, 2.6)],
           SHADE_D, bias=-1.2)                                      # the tattered cape
    o = BR.biped(r, S, p)
    for k in range(3):                                              # legs fading to smoke
        q = (t + k / 3) % 1
        r.ball(((k - 1) * 1.2, 0.4, 0.5 + q * 1.4), 1.0 * (1 - q * 0.5), 0.7, SHADE_D, bias=0.6)
    hc = head(r, o, S, SHADE, EMBER[0])
    hx, hy, hz = hc
    r.ball((hx, hy - 0.6, hz + 2.4), 3.7, 1.9, STEEL, bias=0.25)                           # the nasal helm over the crown
    r.ball((hx, hy, hz + 1.2), 3.9, 0.5, STEEL.darker(0.15), side=3.9, bias=0.26)          # its rim
    r.limb([(hx, hy + 3.5, hz + 1.2), (hx, hy + 3.7, hz - 0.4)], 0.3, 0.25, STEEL, bias=0.9)
    hr_ = o['hand1']
    tip = (hr_[0] - u * 5.5, hr_[1] + 4.0, hr_[2] + 0.8) if u else (hr_[0] + 0.5, hr_[1] + 1.6, max(0.6, hr_[2] - 5.0))
    blade(r, hr_, tip, STEEL, 0.5, 2.0 if u else (0.4 if r.near(1) else -0.6))
    if anim == 'attack' and i in (2, 5):
        for k in range(7):
            a = (k / 6 - 0.5) * 2.0
            r.px((hr_[0] - math.sin(a) * 5 * (1 if i == 2 else -1), hr_[1] + 3 + math.cos(a) * 3, hr_[2]), (200, 170, 250), bias=4)


# ---- the ink shade
INKB = P(0.68, 0.38, 0.28)
INKB_L = P(0.66, 0.32, 0.42)


def ink_shade(r, anim, t, i, n, p):
    melt = [0, 0.4, 0.9, 1.0, 1.0, 0.6, 0.2, 0][i] if anim == 'attack' else 0.0
    p['crouch'] += melt * 3.4
    p['lean'] += melt * 2.4
    p['arms'] = {1: (2.4 + melt * 1.6, 0.8, 0.3), -1: (0.8, 0.4, 0.4)}
    S = chibi(body=INKB, dark=INKB, skin=INKB_L, lr=0.9, ar=0.8)
    r.ball((0, 1.0 + melt * 2.4, 0.2), 3.2 + melt * 2.4, 0.7, INKB, side=3.0 + melt * 1.6, bias=-3)   # its puddle
    o = BR.biped(r, S, p)
    hc = head(r, o, S, INKB_L, (236, 220, 255))
    hx, hy, hz = hc
    r.ball((hx, hy - 0.6, hz + 0.6), 3.9, 3.8, INKB_L, side=3.6, bias=0.15)                # the hood round the face
    r.poly([(hx - 1.0, hy - 2.4, hz + 3.6), (hx + 1.0, hy - 2.4, hz + 3.6), (hx, hy - 4.6, hz + 5.0)], INKB_L, bias=0.14)
    r.ball((hx, hy + 2.6, hz - 0.4), 2.4, 2.4, P(0.68, 0.4, 0.14), side=0.6, bias=0.3)     # the dark in the hood
    for s in (-1, 1):
        r.px((hx + s * 1.0, hy + 3.4, hz - 0.2), (236, 220, 255), hc, bias=0.9)
    for k in range(4):                                              # drips
        q = (t * 2 + k / 4) % 1
        r.px(((k - 1.5) * 1.4, 1.0, 7.0 - q * 6.0), INKB_L.col(1), bias=0.8)
    hr_ = o['hand1']
    tip = (hr_[0] + 0.4, hr_[1] + 5.0, hr_[2] - 0.8) if melt > 0.5 else (hr_[0] + 0.5, hr_[1] + 1.6, max(0.6, hr_[2] - 5.0))
    mid = ((hr_[0] + tip[0]) / 2 + 0.7, (hr_[1] + tip[1]) / 2, (hr_[2] + tip[2]) / 2 + 0.4)
    r.limb([hr_, mid, tip], 0.45, 0.25, STEEL, bias=1.6 if melt > 0.5 else (0.4 if r.near(1) else -0.6))


# ---- the snow shade: a frost troll
FTROLL = P(0.56, 0.22, 0.7)
FTROLL_D = P(0.58, 0.28, 0.5)
SNOW = P(0.58, 0.06, 0.98)


def snow_shade(r, anim, t, i, n, p):
    u = [0, -0.5, -1.0, -0.6, 0.6, 1.0, 0.6, 0][i] if anim == 'attack' else 0.0
    p['arms'] = {1: (0.8 + max(0.0, -u) * 2.4, max(0.0, u) * 8 - max(0.0, -u) * 2 + 0.6, 0.3), -1: (1.2, 0.6, -0.2)}
    p['crouch'] += max(0.0, -u) * 1.2
    S = chibi(body=FTROLL, dark=FTROLL_D, skin=FTROLL_D, hipw=1.9, lr=1.4, belly=(3.4, 2.4), chest=(3.8, 3.2, 3.2, 5.4),
              sw=3.8, ar=1.3, hand=1.3, hr=3.8)
    o = BR.biped(r, S, p)
    for s in (-1, 1):
        sh = o['sh%d' % s]
        r.ball((sh[0] + s * 0.3, sh[1], sh[2] + 0.4), 2.0, 1.3, BR.FROSTE, bias=0.25 if r.near(s) else -0.4)
    hc = head(r, o, S, FTROLL, (150, 230, 255))
    hx, hy, hz = hc
    r.ball((hx, hy + 2.4, hz - 2.0), 2.8, 1.4, FTROLL, side=2.0, bias=0.45)                # an underbite
    for s in (-1, 1):
        r.limb([(hx + s * 1.2, hy + 3.4, hz - 2.4), (hx + s * 1.4, hy + 3.8, hz - 0.8)], 0.4, 0.2, SNOW, bias=0.9)   # tusks
    r.ball((hx, hy - 0.2, hz + 2.2), 3.8, 1.6, STEEL, bias=0.3)                           # horned helm
    for s in (-1, 1):
        r.limb([(hx + s * 3.0, hy, hz + 2.4), (hx + s * 4.6, hy + 0.4, hz + 3.6), (hx + s * 4.2, hy + 1.0, hz + 5.2)], 0.7, 0.3, P(0.1, 0.15, 0.85), bias=0.32)
    hr_ = o['hand1']
    if u < 0:
        r.ball((hr_[0], hr_[1] + 0.6, hr_[2] + 0.4), 1.4, 1.3, SNOW, bias=1.0)
    elif u > 0.6:
        r.ball((hr_[0], hr_[1] + 0.6 + (i - 4) * 2.4, hr_[2] + 1.0), 1.4, 1.3, SNOW, bias=3)
    hl = o['hand-1']
    blade(r, hl, (hl[0] - 0.4, hl[1] + 1.6, max(0.6, hl[2] - 4.6)), WOOD, 0.9, 0.5 if r.near(-1) else -0.6)   # the club


# ---- the mine shade: an orc miner
OVERALL = P(0.07, 0.4, 0.5)
ORCSK = P(0.3, 0.28, 0.52)


def mine_shade(r, anim, t, i, n, p):
    u = swing(i) if anim == 'attack' else 0.0
    up = max(0.0, u)
    p['arms'] = {s: (0.8 + (3.0 if u < 0 else 0), up * 8 + 0.4, 0.2) for s in (-1, 1)}
    p['lean'] += 1.2 if u < 0 else 0
    p['crouch'] += 0.8 if u < -0.6 else 0
    S = chibi(body=OVERALL, dark=OVERALL.darker(0.2), skin=ORCSK, armpal=ORCSK, hipw=1.8, lr=1.3, belly=(3.2, 2.2),
              chest=(3.6, 3.0, 3.0, 5.4), sw=3.6, ar=1.2, hand=1.1)
    o = BR.biped(r, S, p)
    hc = head(r, o, S, ORCSK, EMBER[1])
    hx, hy, hz = hc
    for s in (-1, 1):
        r.limb([(hx + s * 1.2, hy + 3.4, hz - 2.0), (hx + s * 1.3, hy + 3.6, hz - 0.8)], 0.35, 0.15, P(0.1, 0.1, 0.92), bias=0.9)
        r.poly([(hx + s * 3.2, hy, hz + 0.4), (hx + s * 3.4, hy, hz - 0.6), (hx + s * 5.0, hy - 0.8, hz + 0.6)], ORCSK, bias=0.12)   # ears
    r.ball((hx, hy, hz + 2.6), 4.2, 0.6, P(0.12, 0.3, 0.5), side=4.2, bias=0.3)            # kettle helmet brim
    r.ball((hx, hy, hz + 3.0), 3.0, 1.6, P(0.12, 0.3, 0.5), bias=0.31)
    r.ball((hx, hy + 2.8, hz + 3.0), 0.8, 0.8, P(0.13, 0.7, 1.0), side=0.3, bias=0.9)      # the lamp, still lit
    hr_, hl = o['hand1'], o['hand-1']
    mid = ((hr_[0] + hl[0]) / 2, (hr_[1] + hl[1]) / 2, (hr_[2] + hl[2]) / 2)
    if u < 0:
        ph = (mid[0], mid[1] + 5.0, max(0.6, mid[2] - 2.4))
    elif up > 0.3:
        ph = (mid[0], mid[1] - 0.8, mid[2] + 5.0)
    else:
        ph = (mid[0] + 0.8, mid[1] + 1.6, max(0.6, mid[2] - 4.0))
    wb = 1.8 if u else (0.4 if r.near(1) else -0.4)
    r.limb([mid, ph], 0.4, 0.4, WOOD, bias=wb)
    d = [ph[k] - mid[k] for k in range(3)]
    L = math.sqrt(sum(v * v for v in d)) or 1
    pp = (-d[1] / L, d[0] / L)
    r.limb([(ph[0] + pp[0] * 2.0, ph[1] + pp[1] * 2.0, ph[2] - 0.5), ph, (ph[0] - pp[0] * 2.0, ph[1] - pp[1] * 2.0, ph[2] - 0.5)], 0.4, 0.2, STEEL, bias=wb + 0.02)
    if anim == 'attack' and i in (5, 6):
        for k in range(6):
            a = k / 6 * 2 * math.pi
            r.px((ph[0] + math.cos(a) * 2.0, ph[1] + math.sin(a) * 2.0, 0.4), (170, 150, 130), bias=4)


# ---- the slag imp
IMP = P(0.03, 0.6, 0.6)
IMP_D = P(0.02, 0.62, 0.4)
SLAGG = [(255, 220, 120), (255, 150, 60)]


def slag_imp(r, anim, t, i, n, p):
    u = [0, -0.5, -1.0, -0.4, 0.8, 1.0, 0.4, 0][i] if anim == 'attack' else 0.0
    p['arms'] = {1: (0.8 + max(0.0, u) * 4.0, max(0.0, u) * 5 + 0.4 - max(0.0, -u) * 1.6, 0.3), -1: (0.6, 0.4, 0.3)}
    p['bob'] += 1.0 + math.sin(2 * math.pi * t * 2) * 0.4           # it hovers a little on its wings
    S = chibi(body=IMP, dark=IMP_D, skin=IMP_D, leg=2.6, headz=10.0, hr=3.4,
              chest_deco=lambda c, x, y, w, ry: [r.pic.px.__setitem__(q, (None, SLAGG[(q[0] + q[1]) % 2])) for q in c
                                                if c[q] == 2 and (q[0] * 2 + q[1] * 3) % 7 == 0])
    flap = math.sin(2 * math.pi * t * 2)
    for s in (-1, 1):                                               # bat wings
        r.poly([(s * 1.0, -1.0, 8.0), (s * (4.6 + flap), -2.0, 11.0 + flap), (s * (5.6 + flap), -2.4, 7.0), (s * 3.6, -2.0, 6.0), (s * 2.0, -1.6, 5.6)],
               IMP_D, bias=-0.8)
    r.limb([(0, -1.4, 4.0), (0.8, -3.6, 2.4), (-0.4, -5.2, 1.6), (0.6, -6.0, 2.8)], 0.7, 0.3, IMP, bias=-0.6)   # tail
    o = BR.biped(r, S, p)
    hc = head(r, o, S, IMP, SLAGG[0])
    hx, hy, hz = hc
    for s in (-1, 1):
        r.limb([(hx + s * 2.2, hy - 0.2, hz + 2.2), (hx + s * 3.6, hy - 0.6, hz + 3.4), (hx + s * 3.0, hy + 0.4, hz + 4.6)], 0.6, 0.25, P(0.1, 0.2, 0.3), bias=0.25)
        r.poly([(hx + s * 3.0, hy, hz), (hx + s * 5.0, hy - 0.4, hz + 0.8), (hx + s * 3.2, hy, hz + 1.2)], IMP, bias=0.15)
    r.px((hx, hy + 3.5, hz - 1.6), (60, 20, 20), hc, bias=0.85)                              # a grin
    r.px((hx + 0.7, hy + 3.4, hz - 1.4), (60, 20, 20), hc, bias=0.85)
    hr_ = o['hand1']
    if u < 0 or (0 < u < 0.9):
        r.ball((hr_[0], hr_[1] + 0.6, hr_[2] + 0.8), 1.0, 1.0, P(0.07, 0.9, 1.0), bias=1.0)
    elif u >= 0.9:
        r.ball((hr_[0], hr_[1] + 3.0 + (i - 4) * 2.4, hr_[2] + 1.4), 1.0, 1.0, P(0.07, 0.9, 1.0), bias=3)


# ---- the net wraith: a drowned fisherman
SEA = P(0.45, 0.22, 0.62)
SEA_D = P(0.46, 0.28, 0.44)
VEST = P(0.08, 0.38, 0.45)
NETC = P(0.12, 0.2, 0.75)


def net_wraith(r, anim, t, i, n, p):
    cast = [0, 0.4, 0.8, 1.0, 1.0, 0.8, 0.4, 0][i] if anim == 'attack' else 0.0
    p['arms'] = {1: (1.2, 4.0, 0.0), -1: (1.2 + cast * 4.0, 0.8 + cast * 4.4, -0.4)}
    S = chibi(body=VEST, dark=VEST.darker(0.2), skin=SEA, armpal=SEA)
    o = BR.biped(r, S, p)
    hc = head(r, o, S, SEA, (180, 255, 230))
    hx, hy, hz = hc
    r.ball((hx, hy - 0.2, hz + 2.4), 3.7, 1.6, VEST, bias=0.3)                             # a leather cap
    r.ball((hx, hy, hz + 2.4), 4.4, 0.4, VEST.darker(0.1), side=4.4, bias=0.29)
    r.ball((hx, hy + 2.8, hz - 2.4), 2.2, 1.8, P(0.45, 0.1, 0.82), side=1.4, bias=0.5)    # a straggly beard
    q = (t * 2) % 1
    r.px((hx, hy + 3.4, hz - 4.0 - q * 3), (150, 220, 230), bias=0.9)                       # dripping
    hr_ = o['hand1']
    tip = (hr_[0] + 0.2, hr_[1] + 0.4, hr_[2] + 7.0)
    tb = 0.4 if r.near(1) else -0.6
    r.limb([(hr_[0], hr_[1], 0.6), tip], 0.3, 0.3, WOOD, bias=tb)
    for kx in (-1, 0, 1):
        r.limb([(tip[0] + kx * 0.8, tip[1], tip[2]), (tip[0] + kx * 0.9, tip[1], tip[2] + 1.6)], 0.3, 0.2, STEEL, bias=tb + 0.02)
    hl = o['hand-1']
    net = lambda cc, x, y, w, ry: [r.pic.paint([q2], NETC, 4) for q2 in cc if (q2[0] + q2[1]) % 2 == 0]   # noqa: E731
    if cast > 0.5:
        r.ball((hl[0] - 0.8, hl[1] + 4.0 + cast * 2.4, hl[2] + 0.8), 3.0, 2.4, NETC, side=1.0, bias=1.6, deco=net)
    else:
        r.ball((hl[0], hl[1] + 0.6, hl[2] - 0.6), 1.3, 1.5, NETC, bias=0.5 if r.near(-1) else -0.4, deco=net)


# ---- the silent ghost: a yurei
GHOSTW = P(0.6, 0.06, 0.92)
GHAIR = P(0.72, 0.2, 0.18)


def silent_ghost(r, anim, t, i, n, p):
    lift = [0, 0.4, 0.8, 1.0, 1.0, 0.8, 0.4, 0][i] if anim == 'attack' else 0.0
    sink = (i / max(1, n - 1)) if anim == 'death' else 0.0
    fl = 2.4 + math.sin(2 * math.pi * t) * 0.6 - sink * 2.0
    r.limb([(0, 0, fl + 8.0), (0, 0.2, fl + 4.0), (0, 0.3, fl)], 2.2, 3.2, GHOSTW, bias=0)
    for k in range(5):
        a = k / 5 * 2 * math.pi + t * 2
        r.ball((math.cos(a) * 2.2, math.sin(a) * 1.8, fl - 0.4), 0.9, 0.6, GHOSTW.darker(0.1), bias=0.1 if math.sin(a) > 0 else -0.6)
    for s in (-1, 1):
        sh = (s * 2.2, 0.2, fl + 7.6)
        hand = (s * (2.6 + lift * 1.2), 1.4 + lift * 0.8, fl + 4.4 + lift * 5.0)
        r.limb([sh, hand], 1.0, 1.3, GHOSTW, bias=0.3 if r.near(s) else -0.4)
        r.px((hand[0], hand[1] + 0.6, hand[2] - 1.0), (230, 236, 240), bias=0.35 if r.near(s) else -0.35)
    hc = (0, 0.4, fl + 11.6)
    r.ball(hc, 3.4, 3.4, GHOSTW, bias=0.2)
    r.ball((0, 0.2, fl + 12.2), 3.7, 3.4, GHAIR, side=3.5, bias=0.25)                      # her hair, over her face
    r.limb([(0, -0.8, fl + 11.4), (0, -1.6, fl + 3.6)], 3.0, 2.2, GHAIR, bias=-0.3)          # down her back
    r.limb([(-0.6, 2.8, fl + 11.0), (-0.4, 3.2, fl + 6.4)], 1.4, 0.9, GHAIR, bias=0.4)       # and down her front
    r.px((1.0, 3.6, fl + 11.4), (255, 255, 255), hc, bias=0.9)                                # one eye between the strands
    r.px((1.0, 3.6, fl + 10.8), (60, 70, 80), hc, bias=0.9)
    if anim == 'attack' and i >= 3:
        rad = 3 + (i - 3) * 2.2
        for j in range(16):
            a = j / 16 * 2 * math.pi
            r.px((math.cos(a) * rad, 5 + math.sin(a) * rad, 0.4), (220, 230, 240), bias=4)


# ---- the page wraith: a hooded scribe of ink
SCRIBE = P(0.66, 0.35, 0.36)
SCRIBE_L = P(0.64, 0.3, 0.52)
PAGEP = P(0.12, 0.12, 0.94)


def page_wraith(r, anim, t, i, n, p):
    write = [0, 0.4, 0.9, 1.0, 0.6, 1.0, 0.5, 0][i] if anim == 'attack' else 0.0
    sink = (i / max(1, n - 1)) if anim == 'death' else 0.0
    fl = 2.0 + math.sin(2 * math.pi * t) * 0.5 - sink * 1.8
    r.limb([(0, 0, fl + 8.0), (0, 0.2, fl + 3.6), (0, 0.3, fl)], 2.4, 3.4, SCRIBE, bias=0,
           deco=lambda c, pts: [r.pic.paint([q], SCRIBE_L, 2) for q in c if q[0] % 3 == 0 and c[q] == 2])
    hc = (0, 0.4, fl + 11.4)
    r.ball((0, -0.2, fl + 11.8), 3.7, 3.7, SCRIBE_L, bias=0.2)                             # the hood
    r.poly([(-1.0, -2.6, fl + 14.4), (1.0, -2.6, fl + 14.4), (0, -4.6, fl + 16.0)], SCRIBE_L, bias=0.19)
    r.ball((0, 2.4, fl + 11.2), 2.4, 2.4, P(0.68, 0.4, 0.12), side=0.6, bias=0.4)          # the dark inside it
    for s in (-1, 1):
        r.px((s * 1.0, 3.2, fl + 11.4), (200, 160, 255), hc, bias=0.8)
    for s in (-1, 1):
        sh = (s * 2.2, 0.3, fl + 7.6)
        hand = (s * 2.8, 1.6 + (write * 3.0 if s == 1 else 0), fl + 4.8 + (write * 2.4 if s == 1 else 0))
        r.limb([sh, hand], 0.9, 1.1, SCRIBE_L if r.near(s) else SCRIBE, bias=0.3 if r.near(s) or (s == 1 and write) else -0.4)
        if s == 1:                                                  # the quill-wand, writing in the air
            tip = (hand[0] - 0.3, hand[1] + 2.4, hand[2] + 1.4)
            wb = 1.2 if write else (0.4 if r.near(1) else -0.6)
            r.limb([hand, tip], 0.3, 0.3, WOOD, bias=wb)
            r.px(tip, (200, 160, 255), bias=wb + 0.05)
            if write > 0.8:
                for k in range(6):
                    r.px((tip[0] + (k % 2), tip[1] + 2 + k * 1.2, tip[2] - 0.4), (160, 120, 230), bias=4)
    for k in range(4):                                              # pages turning round it
        a = 2 * math.pi * (t + k / 4)
        q = (math.cos(a) * 4.4, math.sin(a) * 3.4, fl + 6 + math.sin(a * 2) * 1.6)
        r.poly([(q[0] - 0.7, q[1], q[2]), (q[0] + 0.7, q[1], q[2] + 0.2), (q[0] + 0.7, q[1], q[2] + 1.4), (q[0] - 0.7, q[1], q[2] + 1.2)], PAGEP, bias=0.1)


for _kind, _fn in (('hollow-knight', hollow_knight), ('long-night-shade', long_night_shade), ('ink-shade', ink_shade),
                   ('snow-shade', snow_shade), ('mine-shade', mine_shade), ('slag-imp', slag_imp),
                   ('net-wraith', net_wraith), ('silent-ghost', silent_ghost), ('page-wraith', page_wraith)):
    MD.MOBS[_kind] = (person(_fn), ANIMS)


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
