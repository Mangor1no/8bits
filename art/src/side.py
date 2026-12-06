"""The hero in side view (3/4, facing right) for battle, built as a posable doll.

Guideline: a platformer action-hero sheet (side view, strong key poses,
anticipation, smear arcs, a scarf that trails and flutters). Our proportions
stay chibi: head 15 rows, body 7, legs 8.

A frame is 64 x 56. The anchor is (32, 46): the ground point under the hero.
The aura frames use the same size and anchor.

Parts are drawn far to near: back arm, back leg, scarf tail, back hair,
torso, front leg, head, front arm, sword, effects. Each part gets its own
1 px plum outline, so overlaps keep inside lines, as in the front sprites.
"""
import math

from hero3 import BASE, BODIES, OUTFITS, COAT_PAL, FLICKER_PAL, RANKS

W, H = 64, 56
AX, AY = 32, 46                     # anchor: ground under the hero
OUT = BASE['o']
THIGH, SHIN = 4, 4
UPPER, FORE = 4, 3
TORSO = 7

# ---------------------------------------------------------------------------
# Heads, 3/4 view facing right. 18 x 15; chin centre at (10, 14).
# ---------------------------------------------------------------------------
HEAD_M = [
    "......oooooo......",
    "....ooHHHHhhoo.o..",
    "...ohHHhhhhhHhoHo.",
    "..ohHhhhhhhhhhhjo.",
    ".ohHhhhhhhHhhhhhjo",
    ".ohhhhhhhhhhhhhhjo",
    "ohhhhjhhhhhjhhhhjo",
    "ohhhhhjhhhjsjhjsjo",
    "ohhhhhhjhjsbbbssbo",
    "ohhhhhhjssssssssso",
    "ohhhhhjkslllssllso",
    "ohhhhhjkswddssddso",
    "ohhhhjkssWEessEeso",
    "ohhhhjksxsssssxso.",
    ".ohhjoksssssssso..",
]
HEAD_F = [
    ".oo...oooooo......",
    "orrooohHHHHhhoo...",
    "ohHroHHhhhhhHhho..",
    ".ohhhhhhhhhhhhhhjo",
    ".ohHhhhhhhHhhhhhjo",
    "ohhhhhhhhhhhhhhhjo",
    "ohhhhhhhhhhjhhhhjo",
    "ohhhhhhhhhjsjhjsjo",
    "ohhhhhhhhjsbbbssbo",
    "ohhhhhhhjssssssssso"[:18],
    "ohhhhhhjslllssllso",
    "ohhhhhhjswddssddso",
    "ohhhhhjssWEessEeso",
    "ohhhhhjsxsssssxso.",
    "ohhhhhjoksssssso..",
]
# long hair falling down the back (behind the torso), top-left at head (0, 13)
HAIR_BACK_F = [
    "ohhhho",
    "ohhhjo",
    "ohhhjo",
    "ohhjo.",
    "ohhjo.",
    ".ohjo.",
    ".oho..",
    "..o...",
]
EYE_NEAR = [(9, 10), (10, 10), (11, 10), (9, 11), (10, 11), (11, 11), (9, 12), (10, 12), (11, 12)]
EYE_FAR = [(14, 10), (15, 10), (14, 11), (15, 11), (14, 12), (15, 12)]


def _check():
    for name, g in (('M', HEAD_M), ('F', HEAD_F)):
        for r in g:
            assert len(r) == 18, (name, r, len(r))


_check()

# ---------------------------------------------------------------------------
# Torsos, side view facing right, 10 x 8. Hip centre at (4, 7), neck at (4, 0).
# Row 0-1 is the scarf wrap. One per rank.
# ---------------------------------------------------------------------------
TORSOS = {
    'Wick': ["..ooRRRRoo.",
             ".oRRrrrrrqo",
             ".oMMMvgMMmo",
             ".oMMMvMgMmo",
             ".oMMMvMMgmo",
             ".oMMMvMMmmo",
             ".oTTTTTTTTo",
             "..oooooooo."],
    'Spark': ["..ooRRRRoo.",
              ".ocRRrrrrqo",
              "occ9cc9cc9o",
              "o9c99c99c9o",
              "ocnnnnnnnno",
              ".onnnnnnno.",
              "..oo9nn9oo.",
              "....oooo..."],
    'Flame': ["..ooRRRRoo.",
              ".o9RRrrrrqo",
              ".oTttttttUo",
              ".oTttttttUo",
              ".ogggSKgggo",
              ".ot9t9t9t9o",
              ".oUUUUUUUUo",
              "..oooooooo."],
    'Blaze': [".oooRRRRoo.",
              "oFGRRrrrrqo",
              "oFFGFFGFFGo",
              "oJFJiiiJFJo",
              ".oiiDiiDiio",
              ".oiDiiDiiio",
              ".oFGFFGFGFo",
              "..oooooooo."],
    'Torch': ["..ooRRRRoo.",
              ".oVRRrrrrqo",
              ".oV1VVVV1Vo",
              ".oVVVVVVVVo",
              ".ovvv12vvvo",
              ".omMmmmmMmo",
              ".onnnnnnnno",
              "..oooooooo."],
    'Coat': ["..ooRRRRoo.",
             ".oORRrrrrqo",
             ".oOOOOX1OXo",
             ".oOOO3X1OXo",
             ".oOOOOX1OXo",
             ".o1111X1OXo",
             ".oOOOOX1OXo",
             ".oOOOOX1OXo"],
}
TORSOS['Flickering'] = TORSOS['Torch']
TORSOS['Beacon'] = TORSOS['Coat']
TORSOS['Keeper'] = ["..ooRRRRoo.",
                    ".oORRrrrrqo",
                    ".oOOOOX1OXo",
                    ".oOOO3X4OXo",
                    ".oOOOOX5OXo",
                    ".o4567X6OXo",
                    ".oOOOOX7OXo",
                    ".oOOOOX8OXo"]
# Coat tails for Beacon / Keeper: hang behind the legs from the hip, flutter.
COAT_TAIL = ["oOOOXo", "oOOXXo", "oOOXXo", "oOXX1o", "o1112o", "oooooo"]
# Keeper's cape: hangs from the back shoulder, white with the six-colour hem.
KEEPER_CAPE = ["..oOOo.", "..oOXo.", ".oOOXo.", ".oOOXo.", ".oOOXXo", "oOOOXXo",
               "oOOOXXo", "oOOOXXo", "oOOXXXo", "o11112o", "o45678o", "ooooooo"]


def _limb_colors(rank):
    """(sleeve light, sleeve dark, cuff, hand, thigh, shin, boot, boot dark, pauldron)."""
    if rank == 'Wick':
        return ('#F2C450', '#D4A030', '#F8DC8A', BASE['s'], '#5E8A50', '#43663C',
                '#8E5E3C', '#5A3826', None)
    if rank == 'Spark':
        return ('#A87A50', '#7A5236', '#F08A40', BASE['s'], '#7A5A3E', '#FFF0D8',
                '#8E5E3C', '#5A3826', None)
    if rank == 'Flame':
        return ('#46C0B0', '#2A8A82', '#F6F2EA', BASE['s'], '#F6F2EA', BASE['s'],
                '#8E5E3C', '#5A3826', None)
    if rank == 'Blaze':
        return ('#6AB0DC', '#3E74A8', '#A87A50', BASE['s'], '#4E5A78', '#FBFAF6',
                '#D6D2DE', '#9E9AAE', None)
    if rank == 'Torch':
        return ('#F07A50', '#D4502E', '#7A5236', '#5A3A24', '#6A564A', '#7A5236',
                '#B4BCC8', '#6E7686', ('#B4BCC8', '#6E7686', '#F2F4F8'))
    if rank == 'Flickering':
        return ('#8E6AD0', '#6A4AA8', '#3A2E52', '#2E2444', '#4A3E6A', '#3A2E52',
                '#9A90C8', '#54497A', ('#9A90C8', '#54497A', '#D8CEFF'))
    gold = ('#FFD45A', '#C8962A', '#FFF2B0') if rank == 'Keeper' else None
    return ('#FFFCF4', '#DCD4C4', '#FFD45A', BASE['s'], '#C9D3DC', '#C9D3DC',
            '#C8962A', '#8A6420', gold)


def _palette(rank):
    pal = dict(BASE)
    pal.update(BODIES['B'][1])
    for rk in ('Spark', 'Flame', 'Blaze', 'Torch'):
        if rank == rk or (rank == 'Flickering' and rk == 'Torch'):
            pal.update(OUTFITS[rk][1])
    if rank in ('Beacon', 'Keeper'):
        pal.update(COAT_PAL)
    if rank == 'Flickering':
        pal.update(FLICKER_PAL)
    return pal


# ---------------------------------------------------------------------------
# Drawing helpers
# ---------------------------------------------------------------------------

def _dir(ang):
    """Angle in degrees from straight down, positive toward the front (right)."""
    t = math.radians(ang)
    return math.sin(t), math.cos(t)


class Canvas:
    def __init__(self):
        self.px = {}

    def layer(self, pts, outline=True):
        """Paint a part (dict) with its own outline."""
        if outline:
            for (x, y) in pts:
                for n in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if n not in pts:
                        self.px[n] = OUT
        self.px.update(pts)

    def raw(self, pts):
        self.px.update(pts)


def _grid(rows, pal, x0, y0, flip=False):
    pts = {}
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == '.':
                continue
            x = x0 + (len(row) - 1 - i if flip else i)
            pts[(x, y0 + j)] = OUT if ch == 'o' else pal[ch]
    return pts


def _rot_grid(rows, pal, pivot, ang, at):
    """Nearest-neighbour rotate a pixel map about `pivot`, placing pivot at `at`."""
    t = math.radians(ang)
    c, s = math.cos(t), math.sin(t)
    src = {}
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != '.':
                src[(i, j)] = OUT if ch == 'o' else pal[ch]
    if abs(ang) < 1:
        return {(at[0] + x - pivot[0], at[1] + y - pivot[1]): col for (x, y), col in src.items()}
    xs = [p[0] for p in src]; ys = [p[1] for p in src]
    R = int(max(max(xs) - min(xs), max(ys) - min(ys))) + 3
    out = {}
    for dy in range(-R, R + 1):
        for dx in range(-R, R + 1):
            # inverse map destination -> source
            sx = c * dx + s * dy + pivot[0]
            sy = -s * dx + c * dy + pivot[1]
            k = (int(round(sx)), int(round(sy)))
            if k in src:
                out[(at[0] + dx, at[1] + dy)] = src[k]
    return out


def _thick(p0, p1, w, cols):
    """A limb from p0 to p1, `w` px thick; cols = (light, dark) across the width."""
    (x0, y0), (x1, y1) = p0, p1
    L = max(math.hypot(x1 - x0, y1 - y0), 0.01)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    pts = {}
    steps = int(L * 4) + 1
    offs = {1: [0], 2: [0, 1], 3: [-1, 0, 1]}[w]
    for i in range(steps + 1):
        t = i / steps
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        for k, o in enumerate(offs):
            p = (int(math.floor(x + nx * o + 0.5)), int(math.floor(y + ny * o + 0.5)))
            pts.setdefault(p, cols[0] if k < len(offs) - 1 or w == 1 else cols[1])
    return pts


def _arc_band(cx, cy, r_out, r_in_off, a0, a1, cols, squash=1.0):
    """A crescent smear between two arcs (angles: 0 = right, 90 = down)."""
    pts = {}
    n = int(abs(a1 - a0) * r_out / 6) + 8
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        # thickness tapers at both ends
        tt = i / n
        th = max(1, int(round(r_in_off * math.sin(math.pi * tt))))
        for k in range(th + 1):
            r = r_out - k
            p = (int(round(cx + math.cos(a) * r)), int(round(cy + math.sin(a) * r * squash)))
            col = cols[0] if k == 0 else (cols[1] if k < th else cols[2])
            if p not in pts or k == 0:
                pts[p] = col
    return pts


SMEAR = ('#FFFFFF', '#FFF2C8', '#E8C878')
SWORD = ('#F2F6FA', '#B8C2CE', '#C8962A', '#6E4028')


# ---------------------------------------------------------------------------
# The doll
# ---------------------------------------------------------------------------

class Pose:
    def __init__(self, **k):
        self.hip = k.get('hip', (0, -9))          # relative to the anchor
        self.lean = k.get('lean', 4)               # torso, degrees forward
        self.head = k.get('head', (0, 0))          # extra head offset
        self.eyes = k.get('eyes', 'open')
        self.fa = k.get('fa', (15, 40))            # front arm: upper, fore
        self.ba = k.get('ba', (-10, 10))           # back arm
        self.fl = k.get('fl', (18, 0))             # front leg: thigh, shin
        self.bl = k.get('bl', (-18, -5))           # back leg
        self.sword = k.get('sword', 120)           # blade angle, or None
        self.smear = k.get('smear')                # (cx, cy, r, a0, a1, thick) rel. to anchor
        self.scarf = k.get('scarf', (-110, 0))     # flow angle (deg from down), phase
        self.fx = k.get('fx', [])                  # extra effects
        self.flash = k.get('flash', False)
        self.lantern_swing = k.get('lsw', 0)
        self.lantern_burst = k.get('burst', 0)
        self.dropped_sword = k.get('dropped')      # (x, y, angle) on the ground
        self.behind = k.get('behind', False)        # arm + sword drawn behind the head
        self.lantern_hand = k.get('lhand', False)   # lantern lifted in the front hand
        self.sword_b = k.get('sword_b')             # sword angle in the back hand


def _leg(c, hip, thigh, shin, cols, flip_foot=False):
    tdx, tdy = _dir(thigh)
    knee = (hip[0] + tdx * THIGH, hip[1] + tdy * THIGH)
    sdx, sdy = _dir(shin)
    foot = (knee[0] + sdx * SHIN, knee[1] + sdy * SHIN)
    pts = _thick(hip, knee, 3, (cols[4], cols[4]))
    pts.update(_thick(knee, foot, 2, (cols[5], cols[5])))
    # boot: 2 rows, toe pointing along the foot direction (forward)
    fx, fy = int(round(foot[0])), int(round(foot[1]))
    toe = 1 if not flip_foot else -1
    # boot sole stays horizontal unless the shin is far from vertical
    ang = math.radians(shin)
    boot = {(fx, fy - 1): cols[6], (fx + toe, fy - 1): cols[6],
            (fx - toe, fy - 1): cols[6], (fx, fy): cols[7], (fx + toe, fy): cols[7],
            (fx - toe, fy): cols[7], (fx + 2 * toe, fy): cols[7]}
    if abs(shin) > 60:
        boot = {(fx, fy): cols[6], (fx + toe, fy): cols[6], (fx, fy + 1): cols[7],
                (fx + toe, fy + 1): cols[7]}
    pts.update(boot)
    c.layer(pts)
    return foot


def _arm(c, sh, upper, fore, cols, pauldron=None):
    udx, udy = _dir(upper)
    el = (sh[0] + udx * UPPER, sh[1] + udy * UPPER)
    fdx, fdy = _dir(fore)
    hand = (el[0] + fdx * FORE, el[1] + fdy * FORE)
    pts = _thick(sh, el, 2, (cols[0], cols[1]))
    pts.update(_thick(el, hand, 2, (cols[0], cols[1])))
    hx_, hy_ = int(round(hand[0])), int(round(hand[1]))
    for p in ((hx_, hy_ - 1), (hx_ + 1, hy_ - 1)):
        pts[p] = cols[2]
    for p in ((hx_, hy_), (hx_ + 1, hy_), (hx_, hy_ + 1), (hx_ + 1, hy_ + 1)):
        pts[p] = cols[3]
    c.layer(pts)
    if pauldron:
        sx, sy = int(round(sh[0])), int(round(sh[1]))
        # sits on the upper arm, below the chin line
        sy += 1
        c.layer({(sx - 1, sy): pauldron[2], (sx, sy): pauldron[0], (sx + 1, sy): pauldron[0],
                 (sx - 1, sy + 1): pauldron[1], (sx, sy + 1): pauldron[0], (sx + 1, sy + 1): pauldron[1]})
    return (hx_ + 0.5, hy_ + 0.5)


def _sword(c, hand, ang, length=11):
    dx, dy = _dir(ang)
    pts = {}
    for i in range(-2, 0):                       # grip
        pts[(int(round(hand[0] + dx * i)), int(round(hand[1] + dy * i)))] = SWORD[3]
    for i in range(1, length + 1):
        x, y = hand[0] + dx * i, hand[1] + dy * i
        pts[(int(round(x)), int(round(y)))] = SWORD[0] if i < length else SWORD[1]
        if i < length - 1:
            pts.setdefault((int(round(x - dy * 0.9)), int(round(y + dx * 0.9))), SWORD[1])
    gx, gy = hand[0] + dx * 1, hand[1] + dy * 1
    for k in (-2, -1, 1, 2):
        pts[(int(round(gx - dy * k)), int(round(gy + dx * k)))] = SWORD[2]
    c.layer(pts)


def _scarf(c, neck, flow, phase, pal, length=11):
    """A ribbon from the back of the neck, flowing at `flow` deg, waving."""
    pts = {}
    fx, fy = _dir(flow)
    nx, ny = -fy, fx
    x, y = neck
    for i in range(length):
        wave = math.sin(phase + i * 0.9) * min(1.8, i * 0.35)
        px_ = x + fx * i + nx * wave
        py_ = y + fy * i + ny * wave
        w = 2 if i < length - 3 else 1
        for o in range(w):
            p = (int(round(px_ + nx * o)), int(round(py_ + ny * o)))
            pts[p] = pal['R'] if o == 0 else pal['r']
    tip = (int(round(x + fx * (length - 1))), int(round(y + fy * (length - 1))))
    pts[tip] = pal['q']
    c.layer(pts)


def _lantern(c, at, pal, swing=0, burst=0):
    x, y = int(round(at[0])), int(round(at[1]))
    x += swing
    art = ['.oLo.', 'oLLLo', 'oyYyo', 'oYzyo', 'ozzzo', '.oLo.']
    c.layer(_grid(art, pal, x - 2, y), outline=False)
    cx, cy = x, y + 3
    if burst >= 1:
        rays = []
        for k in range(8):
            a = math.radians(k * 45 + (22.5 if burst == 2 else 0))
            for r in range(4, 6 + burst * 2):
                rays.append(((int(round(cx + math.cos(a) * r)), int(round(cy + math.sin(a) * r))),
                             pal['Y'] if r < 6 else pal['y']))
        c.raw(dict(rays))
    if burst >= 2:
        ring = {}
        for k in range(48):
            a = 2 * math.pi * k / 48
            ring[(int(round(cx + math.cos(a) * 10)), int(round(cy + math.sin(a) * 10)))] = pal['y']
        c.raw(ring)


def render(look, rank, pose):
    """Pose -> {(x, y): color} in frame coordinates."""
    pal = _palette(rank)
    cols = _limb_colors(rank)
    c = Canvas()
    hipx, hipy = AX + pose.hip[0], AY + pose.hip[1]
    ldx, ldy = _dir(180 - pose.lean)             # up the spine (lean > 0 = forward)
    neck = (hipx + ldx * TORSO, hipy + ldy * TORSO)
    # shoulders sit 2 px down the spine from the neck, the far one behind
    sh_f = (neck[0] - ldx * 2 + 2, neck[1] - ldy * 2)
    sh_b = (neck[0] - ldx * 2 - 2, neck[1] - ldy * 2)
    hip_f = (hipx + 1, hipy)
    hip_b = (hipx - 1, hipy)

    if rank == 'Keeper':
        flow, phase = pose.scarf
        flare = max(18, min(50, 24 + (100 + flow) * 0.8)) + 4 * math.sin(phase)
        c.layer(_rot_grid(KEEPER_CAPE, pal, (4, 0), pose.lean + flare,
                          (int(round(sh_b[0])), int(round(sh_b[1])))), outline=False)
    # far side
    hand_b = _arm(c, sh_b, pose.ba[0], pose.ba[1], tuple(_shade(cols[:4], 0.18)),
                  pauldron=None)
    if pose.sword_b is not None:
        _sword(c, hand_b, pose.sword_b)
    _leg(c, hip_b, pose.bl[0], pose.bl[1], tuple(_shade(cols[:4], 0)) + tuple(_shade(cols[4:8], 0.2)))
    if rank in ('Beacon', 'Keeper'):
        tail = _rot_grid(COAT_TAIL, pal, (3, 0), -pose.lean * 0.5 - 8 + pose.scarf[1] * 0,
                         (int(round(hipx - 2)), int(round(hipy - 1))))
        c.layer(tail, outline=False)
    _scarf(c, (neck[0] - 3, neck[1] + 1), pose.scarf[0], pose.scarf[1], pal,
           length=12 if rank != 'Wick' else 11)
    # head position: chin centre sits on the neck
    hx0 = int(round(neck[0] + pose.head[0])) - 10
    hy0 = int(round(neck[1] + pose.head[1])) - 14
    head_rows = HEAD_F if look == 'female' else HEAD_M
    lying = abs(pose.lean) > 50
    if look == 'female' and not lying:
        c.layer(_grid(HAIR_BACK_F, pal, hx0, hy0 + 13), outline=False)
    # torso
    trows = TORSOS[rank]
    c.layer(_rot_grid(trows, pal, (5, 7), pose.lean, (int(round(hipx)), int(round(hipy)))),
            outline=False)
    if rank in ('Torch', 'Flickering'):
        c.layer({(int(round(hipx - 1)), int(round(hipy - 3))): pal['1']}, outline=False)
    # front leg
    _leg(c, hip_f, pose.fl[0], pose.fl[1], cols)
    # head (rotated when lying down)
    paul = cols[8]
    if pose.behind:                              # wind-ups: arm and sword go behind the head
        hand = _arm(c, sh_f, pose.fa[0], pose.fa[1], cols[:4], pauldron=paul)
        if pose.sword is not None:
            _sword(c, hand, pose.sword)
    head = [list(r) for r in head_rows]
    _eyes(head, pose.eyes)
    head = [''.join(r) for r in head]
    if rank in ('Torch', 'Flickering'):
        r = list(head[13]); r[8] = 'D' if rank == 'Torch' else '1'; head[13] = ''.join(r)
    if lying:
        hp = _rot_grid(head, pal, (10, 14), pose.lean, (int(round(neck[0])), int(round(neck[1]))))
        # the big head rests on the floor (the body is thinner, so it sits under the head)
        lift = max(y for _, y in hp) - (AY + 1)
        if lift > 0:
            hp = {(x, y - lift): col for (x, y), col in hp.items()}
        c.layer(hp, outline=False)
    else:
        c.layer(_grid(head, pal, hx0, hy0), outline=False)
    # lantern on the belt (front hip), unless lying
    if not lying and not pose.lantern_hand:
        _lantern(c, (hipx - 3, hipy - 2), pal, pose.lantern_swing, pose.lantern_burst)
    # front arm and sword
    if not pose.behind:
        hand = _arm(c, sh_f, pose.fa[0], pose.fa[1], cols[:4], pauldron=paul)
    if pose.sword is not None and not pose.behind:
        _sword(c, hand, pose.sword)
        # redraw the hand on top of the grip
        hx_, hy_ = int(hand[0] - 0.5), int(hand[1] - 0.5)
        c.raw({(hx_, hy_): cols[3], (hx_ + 1, hy_): cols[3], (hx_, hy_ + 1): cols[3],
               (hx_ + 1, hy_ + 1): cols[3]})
    if pose.lantern_hand and not pose.behind:
        _lantern(c, (hand[0], hand[1] + 1), pal, 0, pose.lantern_burst)
    if pose.dropped_sword:
        x, y, a = pose.dropped_sword
        _sword(c, (AX + x, AY + y), a, 10)
    if pose.smear:
        cx, cy, r, a0, a1, th = pose.smear
        c.raw(_arc_band(AX + cx, AY + cy, r, th, a0, a1, SMEAR))
    for fx in pose.fx:
        fx(c)
    px = c.px
    if pose.flash:
        from px import mix
        px = {p: (col if col == OUT else mix(col, '#FFFFFF', 0.7)) for p, col in px.items()}
    return px


def _shade(cols, t):
    from px import mix
    return [mix(col, '#2B2230', t) if col else col for col in cols]


def _eyes(head, kind):
    if kind == 'open':
        return
    for (x, y) in EYE_NEAR + EYE_FAR:
        head[y][x] = 's'
    if kind == 'closed':
        for x in (9, 10, 11, 14, 15):
            head[12][x] = 'o'
    elif kind == 'squeeze':
        head[10][9] = 'o'; head[11][10] = 'o'; head[12][9] = 'o'; head[11][11] = 'o'
        head[10][15] = 'o'; head[11][14] = 'o'; head[12][15] = 'o'
    elif kind == 'focus':                     # narrowed, determined
        for x in (9, 10, 11):
            head[11][x] = 'o'
        head[12][10] = 'E'; head[12][11] = 'e'
        for x in (14, 15):
            head[11][x] = 'o'
        head[12][14] = 'E'; head[12][15] = 'e'


# ---------------------------------------------------------------------------
# Animations (key poses by hand). hip is relative to the anchor.
# ---------------------------------------------------------------------------

def _speed_lines(y0, x0, x1):
    def fx(c):
        for k, (dy, ln) in enumerate([(-2, 7), (1, 10), (4, 6)]):
            for x in range(AX + x0, AX + x0 + ln):
                c.px[(x, AY + y0 + dy)] = '#FFF2C8' if x < AX + x0 + ln - 2 else '#FFFFFF'
    return fx


def _sparks(pts, col='#FFE8A0'):
    def fx(c):
        for (x, y) in pts:
            c.px[(AX + x, AY + y)] = col
    return fx


def _hit_stars():
    def fx(c):
        for (x, y) in [(-12, -30), (-9, -34), (-14, -26)]:
            for dx, dy in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]:
                c.px[(AX + x + dx, AY + y + dy)] = '#FFFFFF' if (dx, dy) == (0, 0) else '#FFE680'
    return fx


ANIMS = {}

ANIMS['idle'] = [
    Pose(hip=(0, -9), scarf=(-100, 0.0), fa=(25, 70), sword=125),
    Pose(hip=(0, -8), head=(0, 0), scarf=(-98, 1.6), fa=(25, 72), sword=127, fl=(22, 0), bl=(-22, -5)),
    Pose(hip=(0, -8), head=(0, 0), scarf=(-102, 3.2), fa=(25, 72), sword=127, fl=(22, 0), bl=(-22, -5), lsw=1),
    Pose(hip=(0, -9), scarf=(-100, 4.8), fa=(25, 70), sword=125, lsw=1),
]

_run_legs = [((45, 20), (-40, -95), -9), ((25, 0), (-15, -100), -8), ((-5, -40), (20, -30), -9),
             ((-40, -95), (45, 20), -9), ((-15, -100), (25, 0), -8), ((20, -30), (-5, -40), -9)]
_run_arms = [((-35, 10), (35, 75)), ((-15, 30), (20, 60)), ((15, 60), (-10, 20)),
             ((35, 75), (-35, 10)), ((20, 60), (-15, 30)), ((-10, 20), (15, 60))]
ANIMS['run'] = [Pose(hip=(1, y), lean=16, fl=fl, bl=bl, fa=fa, ba=ba, sword=-105 + (i % 3) * 5,
                     scarf=(-78 + (i % 2) * 6, i * 1.1), lsw=(-1 if i % 3 == 0 else 0), head=(1, 0))
                for i, ((fl, bl, y), (fa, ba)) in enumerate(zip(_run_legs, _run_arms))]

# Attack 1: overhead chop with a tall crescent
ANIMS['attack1'] = [
    Pose(hip=(-1, -8), lean=-6, fa=(-50, -80), sword=-120, fl=(25, 5), bl=(-30, -10),
         scarf=(-120, 0), eyes='focus', head=(-1, 0)),
    Pose(hip=(-2, -7), lean=-12, fa=(-70, -100), sword=-140, fl=(35, 5), bl=(-35, -20),
         scarf=(-125, 1), eyes='focus', head=(-1, 1)),
    Pose(hip=(3, -7), lean=22, fa=(80, 70), sword=80, fl=(55, 10), bl=(-40, -20),
         smear=(4, -20, 15, -110, 75, 5), scarf=(-70, 2), eyes='focus', head=(1, 0)),
    Pose(hip=(3, -7), lean=20, fa=(40, 30), sword=40, fl=(55, 10), bl=(-40, -20),
         smear=(4, -20, 15, 20, 85, 3), scarf=(-75, 3), eyes='focus', head=(1, 0)),
    Pose(hip=(1, -8), lean=8, fa=(25, 60), sword=110, fl=(25, 0), bl=(-25, -5), scarf=(-95, 4)),
]

# Attack 2: low-to-high rising cut
ANIMS['attack2'] = [
    Pose(hip=(-1, -7), lean=18, fa=(-20, -30), sword=-60, fl=(45, -10), bl=(-35, -30),
         scarf=(-100, 0), eyes='focus'),
    Pose(hip=(-1, -6), lean=25, fa=(-35, -45), sword=-75, fl=(55, -15), bl=(-40, -40),
         scarf=(-95, 1), eyes='focus'),
    Pose(hip=(2, -9), lean=-5, fa=(150, 165), sword=170, fl=(30, 10), bl=(-25, -5),
         smear=(6, -18, 14, 60, -100, 5), scarf=(-130, 2), eyes='focus', head=(0, -1)),
    Pose(hip=(2, -10), lean=-8, fa=(165, 185), sword=200, fl=(25, 15), bl=(-20, -5),
         smear=(6, -18, 14, -60, -110, 2), scarf=(-140, 3), eyes='focus', head=(0, -1)),
    Pose(hip=(1, -9), lean=0, fa=(100, 130), sword=150, fl=(25, 5), bl=(-25, -5), scarf=(-115, 4)),
    Pose(hip=(0, -9), fa=(25, 70), sword=125, scarf=(-100, 5)),
]

# Attack 3: lunge thrust with speed lines
ANIMS['attack3'] = [
    Pose(hip=(-2, -8), lean=-6, fa=(-60, 60), sword=95, fl=(20, -5), bl=(-25, -10),
         scarf=(-105, 0), eyes='focus'),
    Pose(hip=(-3, -7), lean=-10, fa=(-75, 70), sword=95, fl=(30, 0), bl=(-30, -20),
         scarf=(-110, 1), eyes='focus'),
    Pose(hip=(5, -6), lean=28, fa=(90, 90), sword=90, fl=(70, 15), bl=(-55, -60),
         fx=[_speed_lines(-19, -14, -2)], scarf=(-65, 2), eyes='focus', head=(1, 0)),
    Pose(hip=(6, -6), lean=30, fa=(90, 92), sword=92, fl=(72, 15), bl=(-58, -62),
         fx=[_sparks([(22, -20), (24, -22), (24, -18), (26, -20)], '#FFFFFF')],
         scarf=(-60, 3), eyes='focus', head=(1, 0)),
    Pose(hip=(3, -7), lean=15, fa=(60, 70), sword=100, fl=(45, 5), bl=(-40, -20), scarf=(-80, 4)),
    Pose(hip=(0, -9), fa=(25, 70), sword=125, scarf=(-100, 5)),
]

# Cast: the free hand reaches out, the lantern on the belt bursts with light
ANIMS['cast'] = [
    Pose(hip=(0, -9), fa=(60, 90), lhand=True, sword=None, ba=(-10, 20), sword_b=150,
         scarf=(-100, 0)),
    Pose(hip=(0, -9), lean=-3, fa=(100, 115), lhand=True, sword=None, ba=(-10, 20), sword_b=150,
         eyes='closed', burst=1, scarf=(-115, 1), head=(0, 0)),
    Pose(hip=(0, -10), lean=-6, fa=(115, 125), lhand=True, sword=None, ba=(-15, 15), sword_b=145,
         eyes='open', burst=2, scarf=(-130, 2), head=(-1, -1)),
    Pose(hip=(0, -9), lean=-2, fa=(100, 120), lhand=True, sword=None, ba=(-10, 20), sword_b=150,
         burst=1, scarf=(-110, 3)),
]

ANIMS['hurt'] = [
    Pose(hip=(-2, -9), lean=-18, head=(-2, 0), eyes='squeeze', fa=(-20, 20), sword=150,
         ba=(-50, -20), fl=(35, 10), bl=(-15, 0), scarf=(-60, 0), fx=[_hit_stars()]),
    Pose(hip=(-3, -9), lean=-22, head=(-2, 0), eyes='squeeze', fa=(-25, 15), sword=150,
         ba=(-55, -25), fl=(35, 10), bl=(-15, 0), scarf=(-55, 1), flash=True),
    Pose(hip=(-1, -9), lean=-6, eyes='squeeze', fa=(10, 50), sword=130, scarf=(-80, 2)),
]

ANIMS['die'] = [
    Pose(hip=(-2, -9), lean=-18, head=(-2, 0), eyes='squeeze', fa=(-20, 20), sword=150,
         ba=(-50, -20), fl=(35, 10), bl=(-15, 0), scarf=(-60, 0)),
    Pose(hip=(-3, -8), lean=-30, head=(-2, 1), eyes='squeeze', fa=(-40, -10), sword=170,
         ba=(-70, -40), fl=(40, 20), bl=(0, 10), scarf=(-50, 1)),
    Pose(hip=(-3, -5), lean=-25, head=(-1, 1), eyes='closed', fa=(-10, 10), sword=None,
         ba=(-30, -10), fl=(80, -10), bl=(70, -20), scarf=(-30, 2), dropped=(12, 0, 95)),
    Pose(hip=(-4, -4), lean=-45, head=(-1, 1), eyes='closed', fa=(-60, -40), sword=None,
         ba=(-80, -60), fl=(85, 30), bl=(80, 10), scarf=(-20, 3), dropped=(12, 0, 92)),
    Pose(hip=(-2, -4), lean=-80, eyes='closed', fa=(-150, -120), sword=None, ba=(-160, -130),
         fl=(95, 80), bl=(90, 70), scarf=(-95, 4), dropped=(12, 0, 91)),
    Pose(hip=(-2, -4), lean=-80, eyes='closed', fa=(-160, -130), sword=None, ba=(-165, -140),
         fl=(100, 95), bl=(95, 85), scarf=(-92, 5), dropped=(12, 0, 91)),
    Pose(hip=(-2, -4), lean=-88, eyes='closed', fa=(-170, -150), sword=None, ba=(-175, -150),
         fl=(95, 90), bl=(90, 88), scarf=(-90, 6), dropped=(12, 0, 91)),
]

ACTIONS = [('idle', 4), ('run', 6), ('attack1', 5), ('attack2', 6), ('attack3', 6),
           ('cast', 4), ('hurt', 3), ('die', 7)]


def frames(look, rank, action):
    from px import Sprite
    out = []
    for pose in ANIMS[action]:
        s = Sprite(W, H)
        for (x, y), col in render(look, rank, pose).items():
            s.px(x, y, col, pid=1)
        out.append(s)
    return out
