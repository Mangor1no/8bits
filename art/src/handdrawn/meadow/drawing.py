"""What the small creatures round the town are drawn with: the tools of the shadow folk (shades/drawing.py), in colours of their own, and a face that is alive: dark eyes with a light in them, red cheeks, a mouth.

The user (2027-01-01): "Low-level & friendly-looking mobs should be nearby the town, while shadow mobs & bosses should be further." So whoever comes out of the gate meets nothing of the Night first, but what lives in the
meadows there: round, bright, half as high as Lio, and cross with everybody who treads on their grass. None of them dies: they have had enough, and are off."""
import math

from handdrawn.shades.drawing import *  # noqa: F401,F403
from handdrawn.shades.drawing import TAU, Frame, head_frame, loft, near, ring, rod, tones, turned  # noqa: F401
from handdrawn.shades.palette import ramp  # noqa: F401
from handdrawn.shades.poses import MS, _with, chain  # noqa: F401
from handdrawn.shades.skeleton import Build, Pose, clamp  # noqa: F401

# the letters that they all use alike, in every one's own colours (PAL): abcdef its coat, dark to light; klmnp what is light on it; qrstu what is bright; 1234 leaves; BCDE beak, feet, honey; v w j its eye
COAT = tones('abcdef', -.5, -.12, .28, .66, .93)
PALE = tones('klmnp', -.3, .1, .5, .86)
GAY = tones('qrstu', -.3, .15, .6, .92)
LEAF = tones('1234', -.15, .3, .75)
GOLD = tones('BCDE', -.2, .3, .8)
EYE = {'v': (34, 24, 46), 'w': (92, 74, 120), 'j': (255, 255, 255), 'x': (232, 112, 118), 'y': (120, 48, 62), 'z': (255, 236, 196)}


def squashed(rings, k, wide=None):
    """Pressed down to k of its height, and so much broader; or drawn up (k over 1) and thinner."""
    w = wide if wide else 1 / math.sqrt(k)
    return [[(a * w, b * w, t * k) for a, b, t in r] for r in rings]


def facing(e, f):
    """Which way it looks in this view, in eighths (e.facing), and its frame turned to that eighth."""
    a = math.degrees(math.atan2(f.f[1], f.f[0])) - e.v.yaw
    k = near((a - 90) / 45)
    turn = (4 - k) % 8 - 4
    e.facing = turn if turn > -4 else 4
    return Frame(f.o, f.f, f.r, f.u)


# its eyes from the middle of its face, for each eighth that it looks away: the top left pixel of each (across, up); then its cheeks, and its mouth
FACE = {0: (((-4, 1), (2, 1)), ((-6, -2), (4, -2)), (-1, -2)), 1: (((-5, 1), (0, 1)), ((-7, -2), (1, -2)), (-3, -2)), 2: (((-4, 1),), ((-6, -2),), (-3, -2))}
EYES = {'open': ('jv', 'vv', 'vw'), 'up': ('jv', 'vv', 'vw'), 'cross': ('v.', 'jv', 'vv'), 'shut': ('..', 'vv', '..'), 'happy': ('.v.', 'v.v', '...'), 'hurt': ('v.', '.v', 'v.'), 'dizzy': ('v.v', '.v.', 'v.v'), 'wide': ('jvv', 'vvv', 'vvw')}
MOUTH = {'': (), 'small': ('vv',), 'open': ('vv', 'xx'), 'shout': ('vvv', 'yxy', '.x.'), 'smile': ('v..v', '.vv.'), 'wry': ('.vv', 'v..')}


def face(e, pose, at, part, face_=FACE, eyes=EYES, cheeks='xx', on=None):
    """Placed by the pixel, as far as one sees it from here. at: the middle of its face, in the creature's frame."""
    k = abs(e.facing) if pose.eyes != 'none' else 4
    if k > 2:
        return
    x, z = (near(c) for c in e.px(at))
    look, red, mouth = face_[k]
    flip = e.facing < 0
    put = lambda dx, dz, rows, name=part: e.stamp((x + (-dx - len(rows[0]) if flip else dx), z + dz), [r[::-1] if flip else r for r in rows], name, on or (part,))
    for n, (dx, dz) in enumerate(look):
        rows = eyes[pose.eyes]
        rows = [r[::-1] for r in rows] if pose.eyes in ('cross', 'hurt') and n else rows
        put(dx, dz, rows)
    if cheeks:
        for dx, dz in red:
            put(dx, dz, (cheeks,))
    rows = MOUTH[pose.mouth or '']
    if rows:
        put(mouth[0] - (len(rows[0]) - 2) // 2, mouth[1], rows)


def lying(f, at=(0, 0, 0)):
    """A frame along its back: a ring's `front` is then up, its `back` down, and it goes from the tail on to the nose."""
    return Frame(f(*at), f.u, tuple(-q for q in f.r), f.f)


def paw(e, name, at, paint, yaw=0, up=0, long=2.3, wide=1.7, high=1.6, snap=None):
    """A short foot, flat on the ground, its toes so far up."""
    g = Frame(at).turned(yaw=yaw, pitch=-up)
    e.lay(name, loft(e, lying(g), [ring(t * long, high * a, .1, wide * b, n=12) for t, a, b in ((-.7, .5, .5), (-.45, 1, .9), (.35, 1, 1), (.85, .7, .7), (1.05, .2, .2))], snap or e.spot(at)), paint)


def dazed(e, pose, q, wide=7.0):
    """Stars round its head, as long as pose.stars says so."""
    for i in range(3 if pose.stars else 0):
        a = TAU * (i / 3 + pose.stars * .13)
        star(e, (q[0] + wide * math.cos(a), q[1] + wide * math.sin(a), q[2]), i + int(pose.stars))


def star(e, q, n, part='spark'):
    """What goes round one's head then."""
    x, y = (near(v) for v in e.px(q))
    for j, row in enumerate((('.D.', 'DED', '.D.'), ('D.D', '.E.', 'D.D'))[n % 2]):
        for i, ch in enumerate(row):
            if ch != '.':
                e.at[x - 1 + i, y + 1 - j] = e.far(q) + 40, ch, part, True
