"""What all the shadow folk do alike: they stand, walk, are hit, and burn away. Each pose is set once for all eight views; each kind's own blows stand in its own file. Twelve drawings a second; a breath and a wind-up on
twos. `chain` gives each drawing the ones that led to it, so that hems and smoke come after the body."""
import copy
import math

from .skeleton import Pose

TAU = math.tau
MS = 83


def chain(poses, first=None, loop=False):
    """before: the drawings that led to each, the last one first. In a loop the end leads to the beginning."""
    out = [copy.copy(p) for p in poses]
    for i, p in enumerate(out):
        if loop:
            p.before = tuple(poses[(i - k) % len(poses)] for k in range(1, 4))
        else:
            back = list(poses[max(0, i - 3):i][::-1])
            p.before = tuple(back + [first or poses[0]] * (3 - len(back)))
    return out


def standing(build, **kw):
    """How it stands. build_hands: where its fists are then, in the ground's measures."""
    p = Pose(**kw)
    p.build = build
    p.build_hands = tuple((f, r, build.hip + 1 + z) for f, r, z in build.hands)
    return p


def idle(stand, n=4):
    """A breath: in, held, out; the head comes after the chest, the fists after the shoulders."""
    up = (0, 1, 1, 0)
    return chain([_with(stand, lift=.9 * up[i], rise=.9 * (up[i - 1] - up[i]), hang=-.5 * (up[i] - up[i - 1]), flow=stand.flow + i / n) for i in range(n)], loop=True)


def _with(pose, **kw):
    p = copy.copy(pose)
    p.more = dict(p.more)
    for k, v in kw.items():
        setattr(p, k, v)
    return p


def foot(i, side, stride, wide=2.0, high=2.4, out=12):
    """Where a foot is in the walk of six drawings: on the ground for three of them, going back as fast as it goes on, and three in the air."""
    k = (i - (0 if side > 0 else 3)) % 6
    r = side * wide
    if k < 3:
        return stride * (1 - k), r, 0.0 if k < 2 else .3, (12, 0, -30)[k], side * out
    f, z, up = ((-1.0, .75, -46), (.1, 1.0, -14), (1.0, .5, 14))[k - 3]
    return stride * f, r, high * z, up, side * out


def walk(stand, speed, lean=9.0, arms=1.0, bob=(0, -1, 1), high=2.4, wide=2.0, **kw):
    """Six drawings; speed: the px a second it is drawn for."""
    stride = speed * MS / 1000
    out = []
    for i in range(6):
        s = math.cos(TAU * i / 6)                   # 1: its right foot is ahead
        z = .9 * bob[i % 3]
        b = stand.build_hands
        out.append(_with(stand, rf=foot(i, 1, stride, wide, high), lf=foot(i, -1, stride, wide, high), at=(.4, .5 * s, z), lean=lean, twist=-8 * arms * s, look=6 * arms * s, nod=lean, flow=i / 6, wind=(-.5, .1 * s, .1), flap=.5,
                         rh=(b[0][0] - 1.6 * arms * s, b[0][1], b[0][2] + .4 * abs(s) + z), lh=(b[1][0] + 1.6 * arms * s, b[1][1], b[1][2] + .4 * abs(s) + z), **kw))
    return chain(out, loop=True)


def hurt(stand, far=2.4, **kw):
    """Struck: its head flies back, its feet slide; then it comes back to itself."""
    b = stand.build_hands
    back = lambda k: dict(at=(-far * k, 0, -.6 * k), lean=stand.lean - 26 * k, nod=stand.nod - 26 * k, cock=10 * k, twist=14 * k, rh=(b[0][0] + 1.6 * k, b[0][1] + 1.2 * k, b[0][2] + 2.4 * k), lh=(b[1][0] + 1.4 * k, b[1][1] - 1.2 * k, b[1][2] + 1.6 * k),
                          rf=(1.6 - far * .5 * k, 2.2, 0, 16 * k, 20), lf=(-1.0 - far * k, -2.2, 0, 0, -12))
    return chain([_with(stand, eyes='hurt', wind=(.7, 0, .3), **{**back(1), **kw}), _with(stand, eyes='hurt', wind=(.4, 0, .2), **{**back(.7), **kw}), _with(stand, eyes='low', wind=(-.2, 0, -.1), **back(.25))], stand)
