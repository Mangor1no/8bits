"""The hollow throne, as a solid: so it is the same piece where he sits in it, over his head, and as it tumbles through the air. A block of black stone with a high back, and that ends in a ring with rays, the Keepers' sun, of which
only the frame is left: where he sits in it, the black sun in the sky stands in the ring, right behind his head."""
import functools
import math

from handdrawn.sentinel.drawing import spot
from handdrawn.warden.drawing import DEPTH, edges, loft
from lib.pen import Canvas, compose, flat
from lib.plate import Frame, step

from . import drawing as D
from .palette import DARK, PAL
from .skeleton import Pose
from .views import VIEWS, draw

RING = 48, 24, 18.5                               # px: how high its middle is over the ground, how far it reaches, and how wide it is open
RAYS = [(a, 11 if n % 2 == 0 else 7) for n, a in enumerate(range(-40, 221, 26))]              # degrees, 0 to our right, 90 up; how long
BACK = -15.0                                        # so far behind its middle is its back


def right_way(pts):
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    return pts if area > 0 else pts[::-1]


def prism(e, f, pts, t0, t1, snap, paint, part='throne', top=1.0):
    """A piece with so many corners, from t0 to t1 along the frame's up; top: how much narrower it is there."""
    pts = right_way(pts)
    mx, my = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    seen = loft(e, f, [[(a, b, t0) for a, b in pts], [(mx + (a - mx) * top, my + (b - my) * top, t1) for a, b in pts]], snap)
    e.lay(part, seen, {q: paint(seen, q, s) for q, s in seen.items()})


def stone(seen, q, s, lift=0):
    k = step(s.light, -.25, .1, .56, .74) + lift - 1
    if edges(seen, q, s):
        k += 3 if s.light > .2 else 2
    elif (int(s.p[0] * 3.1 + s.p[1] * 5.3 + s.p[2] * 7.7) % 23) == 0 and k > 0:
        k -= 1
    return 'abcdefg'[max(0, min(5, k))]


def lay(e, f, snap):
    """The throne in a frame whose origin is on the ground under its middle: forward is where he looks."""
    def box(f0, f1, r0, r1, t0, t1, paint=stone, top=1.0):
        prism(e, f, [(f1, r0), (f1, r1), (f0, r1), (f0, r0)], t0, t1, snap, paint, top=top)
    def front(seen, q, s):                          # a half sun is cut into it: it goes down, or it comes up
        if not s.cap and s.p[0] > 9.5:
            r, a = math.hypot(s.p[1], s.p[2] - 4), math.degrees(math.atan2(s.p[2] - 4, s.p[1]))
            if r < 5 or 6.4 < r < 11.5 + 2.5 * (round(a / 22.5) % 2) and abs((a + 11.25) % 22.5 - 11.25) * r < 46:
                return 'y' if r > 3.4 or s.p[1] < 0 else 'z'
        return stone(seen, q, s)

    def fluted(seen, q, s):
        if not s.cap and s.p[0] > 9.5 and 7 < s.p[2] < 28 and abs(abs(s.p[1]) - 19) < 1.1:
            return 'a' if abs(s.p[1]) * (1 if s.p[1] < 0 else -1) + 19 * (1 if s.p[1] > 0 else -1) > 0 else 'e'
        return stone(seen, q, s)
    box(-19, 15, -26, 26, 0, 3)                     # what it stands on
    box(-17, 12, -23, 23, 3, 6)
    box(-15, 10, -17, 17, 6, 21, front)             # its seat
    box(-15, 11, -17.5, 17.5, 20, 23, lambda seen, q, s: stone(seen, q, s, 1))
    for side in (-1, 1):                            # its arms: each of them ends in a lamp's socket, and there is no lamp in it
        box(-14, 10, *sorted((side * 16, side * 22)), 6, 32, fluted)
        box(-14, 12, *sorted((side * 15, side * 23)), 32, 35, lambda seen, q, s: stone(seen, q, s, 1))
        g = f.turned((8, side * 19, 35))
        prism(e, g, [(2.6 * math.cos(math.tau * k / 8), 2.6 * math.sin(math.tau * k / 8)) for k in range(8)], 0, 2.6, snap, lambda seen, q, s: 'yz'[s.light > .1] if not s.cap else 'o')
    box(BACK - 3, BACK + 1, -17, 17, 6, 36, top=.8)
    for side in (-1, 1):                            # two posts carry the ring
        box(BACK - 4, BACK + 2, *sorted((side * 14, side * 20)), 6, 40, top=.7)
    g = f.turned((BACK - 3, 0, RING[0]), pitch=90)  # (its up is our forward, its forward down)
    out, hole = RING[1], RING[2]
    wheel = [(out * math.cos(math.tau * k / 30), out * math.sin(math.tau * k / 30)) for k in range(30)]

    def band(seen, q, s):
        r = math.hypot(s.p[0], s.p[1])
        if s.cap and r < hole:
            return None
        if s.cap and (r < hole + 1.5):
            return 'yz'[s.light > .2 or s.p[1] < 0]
        if s.cap and r > out - 1.2:
            return 'e' if s.p[0] * .6 + s.p[1] * .5 < 0 else 'b'
        return 'd' if s.cap and s.p[0] * .6 + s.p[1] * .5 < 0 else 'c'
    for a, long in RAYS:
        c, s = -math.sin(math.radians(a)), math.cos(math.radians(a))

        def at(r, w, c=c, s=s):
            return r * c - w * s, r * s + w * c
        prism(e, g, [at(out - 2, 3.4), at(out + long, 0), at(out - 2, -3.4)], .6, 3.2, snap, lambda seen, q, it, c=c, s=s: ('e' if (it.p[0] * -s + it.p[1] * c) * (1 if c * .5 - s * .7 > 0 else -1) > 0 else 'b') if it.cap else 'c')
    prism(e, g, wheel, 0, 4, snap, band)
    inner = [(hole * math.cos(math.tau * k / 30), hole * math.sin(math.tau * k / 30)) for k in range(30)]
    seen = loft(e, g, [[(a, b, 0) for a, b in inner], [(a, b, 4) for a, b in inner]], snap, caps=False, inside=True)
    e.lay('throne', seen, lambda s: 'y')


def frost(e, f, snap, much=1.0):
    """It has grown over its edges, and hangs down from them."""
    n = 0
    for r in range(-22, 23):
        n = (n * 73 + 41) % 101
        for z, ahead in ((23, 11), (35, 12)) if abs(r) > 15 else ((23, 11),):
            if (z == 35) != (abs(r) > 15) or n > 72 * much:
                continue
            x, y = e.v.at(*f(ahead, r, z))
            x, y = math.floor(x + snap[0] + .5), math.floor(y + snap[1] + .5)
            for k in range(1 + n % 4):
                if (x, y - k) in e.at and e.at[x, y - k][2] == 'throne':
                    e.at[x, y - k] = e.at[x, y - k][0] + .2, 'kji'[min(2, k)], 'throne', True


def solid(cv, f=None, at=(0, 0, 0), cold=1.0, view='down'):
    """[Part] of the throne alone."""
    e = D.Eye(cv, VIEWS[view])
    f = f or Frame(at)
    lay(e, f, spot(e.v, f.o))
    if cold:
        frost(e, f, spot(e.v, f.o), cold)
    return list(e.parts(['throne']).values())


# ---- and he sits in it
SAT = dict(at=(-7, 0, -14), rf=(14, 10, 0, 0, 12), lf=(13, -10, 0, 0, -12), stuck=(22, 16), rh=(17, 16, 42), lh=(6, -21, 41), rests=False)


def sits(i):
    """He breathes, and else he does nothing. His head has sunk down, and his hand lies on the sword."""
    b = (0, 0, 1, 1, 1, 1, 0, 0)[i]
    return Pose(**dict(SAT, lean=12, nod=20, lift=0, rise=(0, 0, -1, 0, 0, 0, 1, 0)[i], hang=b, swing=(90, 4 * math.sin(math.tau * i / 8)), flow=i / 8, flame=(1, .94, 1, 1.05, .96, 1.04, .98, 1.04)[i], face='shut', halo=0))


LOOKS = [dict(SAT, lean=11, nod=17, flow=.1, face='shut'), dict(SAT, lean=9, nod=11, flow=.24, face='tired'), dict(SAT, lean=6, nod=2, flow=.38, face='look'), dict(SAT, lean=5, nod=0, flow=.52, face='look')]
RISES = [dict(SAT, at=(-4, 0, -15), lean=22, nod=8, flow=.1, face='tired'),
         dict(SAT, at=(3, 0, -14), lean=30, nod=8, rh=(17, 15, 43), lh=(12, -19, 34), flow=.22, face='strain'),
         dict(SAT, at=(7, 0, -8), lean=22, nod=4, rh=(18, 15, 44), lh=(14, -19, 38), flow=.34, face='stern'),
         dict(SAT, at=(8, 0, -2), lean=8, nod=0, rh=(18, 16, 45), lh=(14, -19, 38), flow=.46, face='stern', halo=0),
         dict(at=(8, 0, 0), lean=2, nod=-2, rh=(14, 23, 40), blade=(98, -58), lh=(17, -21, 36), rf=(9, 9, 0, 0, 20), lf=(13, -9, 0, 0, -12), flow=.58, face='stern', halo=.4, flare=1.6),
         dict(at=(8, 0, 0), lean=2, nod=0, rh=(13, 22.4, 36), blade=(98, -40), lh=(17, -21, 36), rf=(6, 9, 0, 0, 30), lf=(13, -9, 0, 0, -12), flow=.7, face='stern', halo=1, flare=1.5)]


@functools.lru_cache(None)
def poses(row):
    ps = [sits(i) for i in range(8)] if row == 'sits' else [Pose(**dict(halo=0, **{k: v for k, v in d.items() if k != 'halo'}) if 'halo' not in d else d) for d in (LOOKS if row == 'looks' else RISES)]
    for i, p in enumerate(ps):
        p.before = [ps[(i - k) % 8] for k in range(1, 5)] if row == 'sits' else ps[:i][::-1][:4]
    return ps


def held(cv, pose):
    """He in his throne: its back is behind him, and his cloak lies over its seat."""
    return [*solid(cv, Frame((-6, 0, 0))), *(p for p in draw('down', pose, cv) if p)]


def picture(parts, w, h, cx, gy, W=None):
    im = flat(compose([p for p in parts if p.mask.getbbox()], DARK, least=D.LEAST), PAL)
    return im


def test(out):
    from PIL import Image
    W, H, CX, GY = 176, 150, 88, 118
    ims = []
    for q in ([None] + [p for r in ('sits', 'looks', 'rises') for p in poses(r)[::1 if r != 'sits' else 4]]):
        cv = Canvas(W, H, CX, GY)
        ims.append(picture(held(cv, q) if q else solid(cv, Frame((-6, 0, 0))), W, H, CX, GY))
    for k in range(8):
        cv = Canvas(W, H, CX, GY)
        a = 45 * k
        ims.append(picture(solid(cv, Frame((0, 0, 26)).turned(yaw=20, pitch=-a, roll=12).turned((0, 0, -26)), cold=0), W, H, CX, GY))
    K, cols = 2, 7
    sheet = Image.new('RGB', (W * K * cols, H * K * ((len(ims) + cols - 1) // cols)), (92, 84, 104))
    for n, im in enumerate(ims):
        im = im.resize((W * K, H * K), 0)
        sheet.paste(im, (n % cols * W * K, n // cols * H * K), im)
    sheet.save(out)
    print(sheet.size)


if __name__ == '__main__':
    import sys
    test(sys.argv[1])
