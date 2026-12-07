"""Rank auras: a magic circle on the ground under the hero's feet (Blaze up).

Each rank has 3 frames that loop, and the three are clearly different: a
pulse ripple travels outward (inner, middle, outer), and each rank's own
effects change a lot from frame to frame. Every frame is 64 x 56 and shares
the hero frame's anchor: the circle's centre is the ground point under the
hero, (32, 46). Draw the aura first, then the hero on top.

The circle is designed top-down and squashed into an ellipse for ground
perspective. Angles: 0 = right, 90 = front (nearest the viewer), 180 = left,
270 = back. Patterns rotate by (their repeat / 3) per frame so the loop is
seamless.
"""
import math

from lib.px import Sprite

W, H = 64, 56
CX, CY = 32, 46                           # anchor: ground under the hero
SQUASH = 7 / 19                           # ground perspective
FRAMES = 3
AURA_RANKS = ['Blaze', 'Torch', 'Flickering', 'Beacon', 'Keeper']


def _sx(u):
    """Continuous x offset -> pixel column, mirror-symmetric about CX."""
    return CX + int(math.floor(u)) if u >= 0 else CX - 1 - int(math.floor(-u))


def _sy(v):
    return CY + int(math.floor(v)) if v >= 0 else CY - 1 - int(math.floor(-v))


def _pt(r, ang):
    t = math.radians(ang)
    return _sx(r * math.cos(t)), _sy(r * SQUASH * math.sin(t))


def _rel(dx, dy):
    """A point given relative to the anchor."""
    return CX + dx, CY + dy


def _quad(rx, ry):
    """Midpoint ellipse, one quadrant, as (x, y) offsets >= 0."""
    pts, x, y = [], 0, ry
    rx2, ry2 = rx * rx, ry * ry
    d1 = ry2 - rx2 * ry + rx2 / 4
    dx, dy = 2 * ry2 * x, 2 * rx2 * y
    while dx < dy:
        pts.append((x, y))
        if d1 < 0:
            x += 1; dx += 2 * ry2; d1 += dx + ry2
        else:
            x += 1; y -= 1; dx += 2 * ry2; dy -= 2 * rx2; d1 += dx - dy + ry2
    d2 = ry2 * (x + 0.5) ** 2 + rx2 * (y - 1) ** 2 - rx2 * ry2
    while y >= 0:
        pts.append((x, y))
        if d2 > 0:
            y -= 1; dy -= 2 * rx2; d2 += rx2 - dy
        else:
            y -= 1; x += 1; dx += 2 * ry2; dy -= 2 * rx2; d2 += dx - dy + rx2
    return pts


def _ring(rx, ry):
    """Pixels of a ground ellipse with their angle: [(x, y, angle)]."""
    out = {}
    for x, y in _quad(rx, ry):
        for sx in (1, -1):
            for sy in (1, -1):
                px = CX + x if sx > 0 else CX - 1 - x
                py = CY + y if sy > 0 else CY - 1 - y
                ang = math.degrees(math.atan2(sy * y / max(ry, 1), sx * x / rx)) % 360
                out[(px, py)] = ang
    return [(x, y, a) for (x, y), a in out.items()]


def _in(a, spans, rot=0):
    a = (a - rot) % 360
    return any((lo <= a < hi) if lo < hi else (a >= lo or a < hi) for lo, hi in spans)


def _fill(s, rx, ry, bands, f=0):
    """Floor glow. bands: [(outer edge as a fraction, color, pattern)]."""
    for y in range(s.h):
        for x in range(s.w):
            d = math.hypot((x + 0.5 - CX) / rx, (y + 0.5 - CY) / ry)
            for edge, col, pat in bands:
                if d < edge:
                    if (pat == 'solid' or (pat == 'check' and (x + y) % 2 == 0)
                            or (pat == 'sparse' and x % 2 == 0 and (x // 2 + y + f) % 2 == 0)
                            or (pat == 'patchy' and (x + y) % 2 == 0
                                and (x * 7 + y * 13 + f * 3) % 5 > 1)):
                        s.px(x, y, col, pid=2)
                    break


def _line(s, p0, p1, col):
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        s.px(x0, y0, col, pid=2)
        if (x0, y0) == (x1, y1):
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy; x0 += sx
        if e2 <= dx:
            err += dx; y0 += sy


def _stamp(s, x, y, art, pal):
    """Paint a small pixel shape; its last row sits on y, centred on x."""
    h, w = len(art), len(art[0])
    for j, row in enumerate(art):
        for i, ch in enumerate(row):
            if ch != '.':
                s.px(x - w // 2 + i, y - (h - 1) + j, pal[ch], pid=2)


FLAME_HUGE = ['..Y..', '..Y..', '.yYy.', '.yYy.', 'zyYyz', 'zzyzz', '.qzq.']
FLAME_BIG = ['.Y.', '.Y.', 'yYy', 'yYy', 'zyz']
FLAME_MID = ['.Y.', 'yYy', 'zyz']
FLAME_SMALL = ['Y', 'y']
FLAMES = [FLAME_SMALL, FLAME_MID, FLAME_BIG, FLAME_HUGE]
SMOKE = ['.s', 'S.', '.s', 's.']
BOLT = ['.w', 'w.', 'Ww', '.w', 'wW', 'w.']
SPARKLE = ['.w.', 'wWw', '.w.']
SPARKLE_SMALL = ['W']
SIX = ['#FFD45A', '#E07A3A', '#3FA7A0', '#7FC8E8', '#D4502E', '#C9D3DC']


def _rising(s, pts, f, cols, step=2, span=12):
    """Sparks that rise `step` px per frame and wrap inside `span`."""
    for dx, dy, big in pts:
        y = dy - ((f * step) % span)
        x, yy = _rel(dx, y)
        s.px(x, yy, cols[0], pid=2)
        if big:
            for ex, ey in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                s.px(x + ex, yy + ey, cols[1], pid=2)
        else:
            s.px(x, yy + 1, cols[1], pid=2)


def _ripple(s, f, cols, gap=1):
    """A pulse ring that grows from the middle to the rim over the 3 frames."""
    rx = [8, 13, 18][f]
    ry = max(2, round(rx * SQUASH))
    col = cols[f]
    for x, y, a in _ring(rx, ry):
        if gap == 1 or int(a // 10) % gap == 0:
            s.px(x, y, col, pid=2)


def _pillars(s, pts, h, cols):
    """Thin columns of light rising from points on the ring."""
    for x, y in pts:
        for k in range(h):
            s.px(x, y - 1 - k, cols[0] if k < h // 2 else cols[1], pid=2)
        s.px(x, y - 1 - h, cols[1], pid=2)


def blaze(s, f):
    rot = f * 30                              # 4 gleams 90 deg apart
    _fill(s, 18, 6.5, [(0.5, '#5C3328', 'check'), (0.85, '#4A2C2E', 'sparse')], f)
    for x, y, a in _ring(16, 5):
        if int(((a - f * 8) % 360) // 12) % 2 == 0:   # dashes, 24 deg repeat
            s.px(x, y, '#C8602E', pid=2)
    base = ['#F08A40', '#FFB060', '#C8602E'][f]            # flare, peak, ebb
    for x, y, a in _ring(19, 7):
        core = _in(a, [(85, 95), (265, 275), (355, 5), (175, 185)], rot)
        gleam = _in(a, [(70, 110), (250, 290), (340, 20), (160, 200)], rot)
        s.px(x, y, '#FFF0C0' if core else '#FFD27A' if gleam else base, pid=2)
    _ripple(s, f, ('#FFE8A0', '#F8B060', '#C8602E'))
    for k, ang in enumerate((45, 135, 225, 315)):
        x, y = _pt(19, ang)
        hot = (k + f) % 3 == 0
        _stamp(s, x, y + 1, ['.W.', 'WwW', '.W.'],
               {'w': '#FFFFFF' if hot else '#FFF0C0', 'W': '#FFD27A' if hot else '#F08A40'})
    for r, ang in [(11, 15), (12, 165), (9, 200), (12, 340), (6, 120), (7, 60)]:
        x, y = _pt(r, ang + f * 10)
        s.px(x, y - f, '#F8B060', pid=2); s.px(x + 1, y - 1 - f, '#FFD27A', pid=2)
    _rising(s, [(-19, -9, 0), (15, -11, 0), (-16, -15, 0), (12, -16, 0)], f,
            ('#FFD27A', '#F08A40'))


def torch(s, f):
    _fill(s, 18, 6.5, [(0.45, '#6A2C24', 'solid'), (0.7, '#5A2826', 'check'),
                       (0.9, '#48242A', 'sparse')], f)
    for x, y, a in _ring(20, 8):
        s.px(x, y, '#8E2E24', pid=2)
    for x, y, a in _ring(19, 7):
        s.px(x, y, '#FFC060' if _in(a, [(80, 100), (260, 280), (350, 10), (170, 190)], f * 30)
             else '#E8603A', pid=2)
    for x, y, a in _ring(15, 5):
        s.px(x, y, '#FFA040', pid=2)
    for ang in range(0, 360, 30):             # flame notches, 30 deg repeat
        _line(s, _pt(15.6, ang + f * 10), _pt(18.4, ang + f * 10), '#FFC060')
    for ang in range(15, 360, 30):
        x, y = _pt(17, ang + f * 10)
        s.px(x, y, '#FFE8A0', pid=2)
    fp = {'Y': '#FFF0A0', 'y': '#FFC040', 'z': '#E8603A', 'q': '#8E2E24'}
    # each flame cycles through sizes so the crown flickers
    crowns = [
        [(0, 3), (180, 3), (40, 2), (140, 2), (90, 1), (220, 2), (320, 2), (270, 1),
         (65, 0), (115, 0), (245, 0), (295, 0)],                       # tall at the sides
        [(0, 1), (180, 1), (40, 3), (140, 3), (90, 2), (220, 1), (320, 1), (270, 3),
         (15, 0), (165, 0), (65, 2), (115, 2)],                        # tall on the diagonals
        [(0, 2), (180, 2), (40, 1), (140, 1), (90, 3), (220, 3), (320, 3), (270, 2),
         (245, 1), (295, 1), (15, 1), (165, 1)],                       # tall front and back
    ]
    for ang, sz in crowns[f]:
        x, y = _pt(20, ang)
        _stamp(s, x, y - 1, FLAMES[sz], fp)
    _ripple(s, f, ('#FFE8A0', '#FFA040', '#E8603A'))
    _rising(s, [(-20, -13, 1), (16, -15, 1), (-17, -21, 0), (13, -22, 0), (-22, -18, 0),
                (18, -9, 0), (-14, -26, 0), (10, -28, 1)], f, ('#FFE8A0', '#FFA040'), 3, 15)


def flickering(s, f):
    crack = ['#8A5AE0', '#B48CFF', '#6A4AB8'][f]
    _fill(s, 18, 6.5, [(0.7, '#3A2458', 'patchy'), (0.9, '#2E1E48', 'sparse')], f)
    for p0, p1 in [((0, 0), (-8, 3)), ((-8, 3), (-13, 2)), ((0, 0), (9, -3)),
                   ((9, -3), (12, -2)), ((-1, -1), (-5, -5)), ((1, 1), (5, 5))]:
        _line(s, _rel(*p0), _rel(*p1), crack)
    jit = [0, 6, -4][f]                       # the broken arcs twitch
    # frame 0 holds together, frame 1 breaks wider, frame 2 almost goes out
    outer = [[(0, 28), (62, 110), (150, 200), (232, 262), (300, 338)],
             [(5, 20), (70, 95), (160, 185), (240, 255), (310, 325)],
             [(80, 100), (250, 262)]][f]
    for x, y, a in _ring(20, 8):
        if _in(a, outer, -jit):
            s.px(x, y, '#5A3A9A', pid=2)
    inner = [[(12, 50), (95, 140), (175, 222), (265, 300), (330, 352)],
             [(20, 40), (100, 125), (185, 210), (270, 290)],
             [(30, 45), (200, 215)]][f]
    ends = [(e + jit) % 360 for lo, hi in inner for e in (lo, hi)]
    for x, y, a in _ring(19, 7):
        if _in(a, inner, jit):
            end = any(min(abs(a - e), 360 - abs(a - e)) < 5 for e in ends)
            s.px(x, y, '#F0E0FF' if end else '#B48CFF', pid=2)
    slip = [1, 2, 1][f]
    for x, y, a in _ring(19, 7):              # chunks that slipped out of place
        if _in(a, [(55, 75)]):
            s.px(x + 1, y + slip, '#8A6AD0', pid=2)
        if _in(a, [(228, 246)]):
            s.px(x - 1, y - slip, '#8A6AD0', pid=2)
    for x, y, a in _ring(15, 5):
        if int(a // 8) % 3 == f:
            s.px(x, y, '#6A4AB8', pid=2)
    bolts = [(0, 180), (60, 230, 300, 130), (110, 340)][f]
    for ang in bolts:
        x, y = _pt(20, ang)
        _stamp(s, x, y - 1, BOLT, {'w': '#F0E0FF', 'W': '#B48CFF'})
    for ang in [(40, 140, 220), (100, 160, 280), (20, 250, 320)][f]:
        x, y = _pt(20, ang)
        _stamp(s, x, y - 1, SMOKE, {'s': '#7A5AB8', 'S': '#B49AE8'})
    _rising(s, [(-18, -11, 0), (14, -13, 0), (-13, -19, 0), (11, -20, 0), (17, -8, 0),
                (-8, -24, 0)], f, ('#C8A8FF', '#7A5AB8'), 3, 12)
    if f == 2:                                # the big flash as it nearly dies
        for ang in (110, 340):
            x, y = _pt(20, ang)
            _pillars(s, [(x, y - 6)], 6, ('#F0E0FF', '#B48CFF'))
    _ripple(s, f, ('#B48CFF', '#8A5AE0', '#5A3A9A'), gap=2)
    for r, ang in [(19, 100), (20, 205), (21, 30), (18, 160)]:
        x, y = _pt(r, ang + f * 15)
        s.px(x, y, '#FF8A3D', pid=2)
        s.px(x + 1, y - 1, '#FFC080', pid=2)


def beacon(s, f):
    _fill(s, 14, 4.6, [(0.6, '#5A4A2C', 'check'), (1.0, '#463A2C', 'sparse')], f)
    for x, y, a in _ring(19, 7):
        s.px(x, y, '#C8962A', pid=2)
    for x, y, a in _ring(15, 5):
        s.px(x, y, ['#FFD45A', '#FFE890', '#FFD45A'][f], pid=2)
    for ang in range(15, 360, 30):            # rune ticks, 30 deg repeat
        _line(s, _pt(15.6, ang + f * 10), _pt(18.4, ang + f * 10), '#FFE890')
    for ang in range(0, 360, 30):
        if ang % 90:
            x, y = _pt(17, ang + f * 10)
            s.px(x, y, '#FFF3C4', pid=2)
    if f == 1:                                # light pillars rise at the arrow points
        _pillars(s, [_pt(19, 0), _pt(19, 180), _pt(19, 270)], 7, ('#FFF3C4', '#FFD45A'))
    _ripple(s, f, ('#FFF3C4', '#FFE890', '#C8962A'))
    ap = {'w': '#FFFFFF' if f == 1 else '#FFF3C4', 'W': '#FFD45A'}
    push = [0, 1, 0][f]                       # the arrow points breathe outward
    x, y = _pt(19, 0);   _stamp(s, x + 2 + push, y + 1, ['W.', 'wW', 'W.'], ap)
    x, y = _pt(19, 180); _stamp(s, x - 2 - push, y + 1, ['.W', 'Ww', '.W'], ap)
    x, y = _pt(19, 90);  _stamp(s, x, y + 2 + push, ['WwW', '.W.'], ap)
    x, y = _pt(19, 270); _stamp(s, x, y - 1 - push, ['.W.', 'WwW'], ap)


def keeper(s, f):
    _fill(s, 17, 6, [(0.5, '#5C5238', 'solid'), (0.75, '#4C4434', 'check'),
                     (1.0, '#3E3832', 'sparse')], f)
    for x, y, a in _ring(20, 7):
        s.px(x, y, '#E6EEF6', pid=2)
    for x, y, a in _ring(18, 6):
        s.px(x, y, '#FFD45A', pid=2)
    for r, ang in [(8, 30), (10, 140), (6, 230), (11, 300), (4, 100), (13, 200)]:
        x, y = _pt(r, ang - f * 20)
        s.px(x, y, '#8A7A4A', pid=2)
    rot = f * 20                              # six-point star, 60 deg repeat
    verts = [_pt(17, 270 + 60 * k + rot) for k in range(6)]
    for k in range(6):
        _line(s, verts[k], verts[(k + 2) % 6], '#FFE68A')
    _ripple(s, f, ('#FFFFFF', '#FFE68A', '#E6EEF6'))
    for k, (x, y) in enumerate(verts):
        if k % 3 == f:                        # two nodes send up a beam each frame
            _pillars(s, [(x, y - 1)], 9, ('#FFFFFF', SIX[k]))
        for dx, dy in [(0, 0), (1, 0), (-1, 0), (0, -1), (0, 1)]:
            s.px(x + dx, y + dy, '#FFFFFF' if (dx, dy) == (0, 0) else SIX[k], pid=2)
    for i, (dx, dy) in enumerate([(-20, -17), (15, -21), (-22, -6), (17, -7)]):
        big = (i + f) % 3 != 2
        x, y = _rel(dx, dy)
        _stamp(s, x, y + 1, SPARKLE if big else SPARKLE_SMALL,
               {'w': '#FFE680', 'W': '#FFFFFF'})


DRAW = {'Blaze': blaze, 'Torch': torch, 'Flickering': flickering,
        'Beacon': beacon, 'Keeper': keeper}


def aura(rank, frame=0):
    """One 48 x 48 aura frame (transparent where empty), or None below Blaze."""
    if rank not in DRAW:
        return None
    s = Sprite(W, H)
    DRAW[rank](s, frame % FRAMES)
    return s
