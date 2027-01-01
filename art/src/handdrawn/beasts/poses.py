"""How beasts on four legs move: a breath, a trot, a gallop, a blow they take, and how they burn away. Twelve drawings a second. A kind's own file has what it does with its teeth, its tusks, its antlers."""
from handdrawn.shades.poses import MS, chain  # noqa: F401

from .drawing import TAU, Pose, _with, clamp, math  # noqa: F401


def standing(build, **kw):
    p = Pose(**{**dict(lean=0.0, nod=0.0), **kw})
    p.build = build
    return p


STAY = (0, 0, 0, 0)


def breath(stand, n=6, deep=.7, sway=0.0, **more):
    """In, held, and slowly out; its head rides it a beat late. more: what else changes from drawing to drawing, a list for each."""
    up = [(0, .7, 1, 1, .6, .2), (0, 1, 1, 0)][n == 4]
    return chain([_with(stand, at=(0, 0, deep * .5 * up[i]), bend=stand.bend + .5 * deep * up[i], neck=stand.neck + 2.5 * (up[i - 1] - .5), flow=i / n, **{k: v[i] for k, v in more.items()}) for i in range(n)], loop=True)


def paws(i, n, far, high, order=(0, .5, .5, 0), toes=(10, -26), ground=.5):
    """Where the four are in a trot (order: when each one's beat begins: crosswise): so much of it on the ground, going back as fast as the beast goes on, and then through the air."""
    out = []
    for o in order:
        k = (i / n + o) % 1
        if k < ground:
            u = k / ground
            out.append((far * (1 - 2 * u), 0, 0, toes[0] * (1 - u) * (u < .3) + toes[1] * .5 * (u > .8)))
        else:
            u = (k - ground) / (1 - ground)
            out.append((-far * math.cos(math.pi * u), 0, high * math.sin(math.pi * u), toes[1] * (1 - u) + toes[0] * u))
    return tuple(out)


def trot(stand, speed, n=6, high=2.2, bob=.9, lean=0.0, nod=4.0, order=(0, .5, .5, 0), ms=MS, **kw):
    """speed: the px a second that it is drawn for: a foot on the ground doesn't slide."""
    far = speed * ms / 1000 * n * .25
    out = []
    for i in range(n):
        t = TAU * i / n
        out.append(_with(stand, feet=paws(i, n, far, high, order), at=(.3, .3 * math.cos(t), bob * abs(math.sin(t)) - .2), lean=stand.lean + lean + 1.6 * math.sin(2 * t), tilt=2.0 * math.cos(t), neck=stand.neck - 3 * math.sin(2 * t + .8), nod=stand.nod + nod * (.4 + .3 * math.sin(2 * t + .8)),
                         flow=i / n, wind=(-.5, .15 * math.cos(t), .1), **kw))
    return chain(out, loop=True)


# the gallop, in six: stretched out in the air; its forefeet land; they push, and its back arches; gathered, in the air; its hind feet land under it; they push. (ahead, up, toes) of the forefeet, of the hind feet, then how
# far its back is stretched, arched, how high it is, how far its chest is down
LEAP = (((7.0, 3.4, 20), (-6.6, 3.2, -50)), 4.0, -1.2, 1.6, -4), (((5.4, .4, 10), (-4.8, 4.4, -60)), 2.0, -.4, .4, 7), (((-.6, 0, 0), (-1.0, 4.0, -30)), -1.0, 1.4, -.6, 9), (((-4.4, 3.2, -60), (3.4, 2.6, 10)), -4.0, 2.4, .9, 2), (
    ((-.4, 4.4, -40), (4.6, 0, 6)), -2.4, 1.2, -.3, -6), (((5.0, 5.0, 10), (-3.2, .2, -34)), 2.4, -.6, .5, -11)


def gallop(stand, far=1.0, high=1.0, split=1.5, nod=6.0, ears=.8, tail=(8, 0, 0), **kw):
    """split: how far one foot of a pair is ahead of the other."""
    out = []
    for i, ((fore, hind), long, bend, up, lean) in enumerate(LEAP):
        feet = tuple((far * p[0] + split * s, 0, max(0.0, high * p[1] + (.5 * s if p[1] > .5 else 0)), p[2]) for p, s in ((fore, 1), (fore, -1), (hind, -1), (hind, 1)))
        out.append(_with(stand, feet=feet, long=far * long, bend=far * bend, at=(0, 0, high * up), lean=stand.lean + lean * far, neck=stand.neck - .7 * lean, nod=stand.nod + nod + .3 * lean, ears=ears, flow=i / 6, wind=(-1.4, 0, .1), tail=tuple(a + b for a, b in zip(stand.tail or (0, 0, 0), tail)), **kw))
    return chain(out, loop=True)


def hurt(stand, far=2.6, ears=(1, .65, .2), **kw):
    """Struck: its head flies up and aside, it slides back with its feet against the ground; then it comes to itself."""
    out = []
    for (k, eyes), back in zip(((1, 'hurt'), (.65, 'hurt'), (.2, 'low')), ears):
        out.append(_with(stand, at=(-far * k, 0, .6 * k), lean=stand.lean - 9 * k, neck=stand.neck + 20 * k, nod=stand.nod - 24 * k, look=18 * k, cock=14 * k, ears=back, bend=1.2 * k, eyes=eyes, wind=(.8 * k, 0, .3 * k), flow=.2 * k,
                         feet=((1.4 - far * .5 * k, 0, 1.6 * k, 20 * k), (-far * .6 * k, 0, 0, 0), (-far * k, 0, 0, 0), (.6 - far * k, 0, 0, 0)), **kw))
    return chain(out, stand)


def ends(stand, grows, high=3.0, far=3.4, burns=(.18, .42, .68), **kw):
    """Thrown up and onto its side, it burns away, and where it was something comes up: grows: three drawings of that (drawing.sprout), or so many as there are; burns: how much of it is gone in each of the three drawings of its fall."""
    kick = lambda a, b: ((a, 0, 1.4, -20), (-a * .6, 0, .8, -30), (-b, 0, 1.0, -30), (b * .5, 0, 1.6, -10))
    fall = dict(free=1, eyes='shut', ears=1, wind=(.6, 0, .6))
    return chain([
        _with(stand, at=(-.5 * far, 0, high * .6), lean=-20, neck=stand.neck + 26, nod=-30, cock=12, feet=((3, 0, 4.0, 20), (2, 0, 3.0, 20), (-1, 0, 0, -20), (-.4, 0, 0, -20)), eyes='hurt', ears=1, wind=(.9, 0, .4), **kw),
        _with(stand, at=(-far, 0, high), lean=-8, tilt=52, nod=10, cock=10, feet=kick(2.4, 2.0), melt=burns[0], **fall, **kw),
        _with(stand, at=(-far * 1.1, 0, -stand.build.high * .46), lean=2, tilt=80, nod=12, feet=kick(1.0, 1.0), melt=burns[1], **fall, **kw),
        _with(stand, at=(-far * 1.1, 0, -stand.build.high * .5), tilt=82, nod=16, feet=kick(.4, .4), melt=burns[2], **fall, **kw)]
        + [_with(stand, melt=1.1, at=(-far * 1.1, 0, 0), grown=g + 1, **kw) for g in range(len(grows))], stand)
