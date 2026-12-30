"""The Long Night's drummer: a boy who beat the march for the Dark, because somebody had put a drum round his neck. Nobody has told him that he may stop. The helmet is a grown man's, and the drum is still as red as the
shields of those who marched behind it."""
from .drawing import BRASS, IRON, LINEN, SMOKE, TAU, WINE, WOOD, Frame, arm, ball, eyes, fallen, grip_of, hat, jag, leg, loft, math, ring, rod, skirt, skull, torso, turned
from .poses import MS, _with, chain, hurt, idle, standing, walk
from .skeleton import Build

BUILD = Build(hip=4.5, thigh=2.2, shin=2.1, wide=1.8, neck=4.1, skull=3.7, shoulder=(-.1, 2.9, 3.3), upper=3.0, lower=3.1, feet=((-.9, 2.2, 0, 0, 20), (1.0, -2.2, 0, 0, -18)), hands=((4.9, 3.3, 3.0), (4.7, -3.5, 2.2)))
COAT = [ring(t, a, b, c, n=18) for t, a, b, c in ((-1.3, 2.7, 2.6, 3.0), (.6, 2.7, 2.6, 3.0), (2.3, 2.8, 2.7, 3.3), (3.5, 2.4, 2.4, 2.9), (4.5, 1.5, 1.5, 1.9))]
HEM = [ring(t, a, b, c, n=24) for t, a, b, c in ((-2.7, 3.6, 3.6, 4.0), (-1.3, 3.2, 3.1, 3.5), (.2, 2.8, 2.7, 3.1))]
KETTLE = turned((-.5, 5.7), (.1, 5.9), (.7, 4.3), (2.0, 4.1), (3.2, 3.2), (4.1, 1.7), (4.4, .4), n=22)
DRUM = turned((-2.7, 3.5), (-2.6, 3.9), (-1.9, 4.0), (1.9, 4.0), (2.6, 3.9), (2.7, 3.5), n=24)
THINGS = 'hat', 'drum', 'held', 'left held'

SPEED = 40
STAND = standing(BUILD, way=(-52, 4), off=(52, 4), lean=2.0, nod=-4.0)
BEAT = dict(tell=560, wind='march_windup', play='march', does='strike', shape='disc', at=0, r=46, dmg=14, push=16, fx='mob-drum', shake=1, fast=dict(r=150, ms=3400, fx='mob-fast'), ms=190)
STICK = dict(tell=330, wind='sticks_windup', play='sticks', does='strike', shape='fan', r=30, half=78, go=10, dmg=13, push=6, fx='mob-sticks', ms=190)
FIGHT = dict(name='Long Night drummer', role='Drives them on', hp=1200, game_hp=40, speed=SPEED, r=6, top=24, rest=[900, 1500], moves=[
    dict(id='march', name='March', far=120, near=0, every=[4200, 6000], beats=[BEAT, dict(BEAT, tell=250), dict(BEAT, tell=330, r=60, dmg=20, push=24, fx='mob-drum-hard', shake=3, ms=520)],
         says=['both sticks go up over his helmet; a red ring round the drum', 'three beats, the last one the widest: 14, 14 and 20, and they throw Lio back; and every shadow that hears them is faster by a third for 3.4 s', 'strike him first; he is small, and any blow stops the march']),
    dict(id='sticks', name='Drumsticks', far=33, near=0, every=[0, 0], beats=[STICK, dict(STICK, tell=170, wind='back_windup', play='back', ms=360)],
         says=['one stick goes far back', 'one from the right and one from the left: 13 each', 'out of the fan, and then it is your turn'])],
    card=dict(where='Concord, and wherever the Long Night marches', group=1, beside=['long-night-shade', 'long-night-shade'], look='A boy who beat the march for the Dark, because somebody had put a drum round his neck. Nobody has told him that he may stop. The helmet is a grown man\'s; the drum is still red.'))


def beating(p, i, n, high=1.7):
    """While he stands and walks his sticks go on by themselves, one after the other."""
    b, up = STAND.build_hands, lambda k: high * max(0.0, math.cos(TAU * (i / n + k)))
    return _with(p, rh=(b[0][0] - .2 * up(0), b[0][1], b[0][2] + up(0)), lh=(b[1][0] - .2 * up(.5), b[1][1], b[1][2] + up(.5)), way=(-52, 2 + 16 * up(0)), off=(52, 2 + 16 * up(.5)))


def march():
    """Up with both of them, as high as he can (2); down on it, and all of him goes down with them (1); and they jump off the skin again (2)."""
    s = STAND
    return [
        _with(s, at=(-.4, 0, .3), lean=-7, nod=-6, rh=(2.4, 5.0, 12.4), lh=(2.4, -5.0, 12.0), way=(30, 62), off=(-30, 62), seen={}, flow=.1),
        _with(s, at=(-.8, 0, .8), lean=-13, nod=-14, rh=(.6, 5.2, 15.4), lh=(.6, -5.2, 15.0), way=(24, 80), off=(-24, 80), eyes='wide', wind=(.2, 0, -.3), seen={}, flow=.3),
        _with(s, at=(.8, 0, -1.3), lean=18, nod=20, rh=(5.6, 2.2, 6.2), lh=(5.6, -2.2, 6.0), way=(-46, -22), off=(46, -22), eyes='wide', wind=(-.3, 0, 1.3), jolt=1, seen={}, flow=.5),
        _with(s, at=(.5, 0, -.9), lean=12, nod=14, rh=(5.0, 3.0, 8.4), lh=(5.0, -3.0, 8.0), way=(-46, 26), off=(46, 26), wind=(0, 0, .5), seen={}, flow=.7),
        _with(s, at=(.1, 0, -.2), lean=5, nod=8, rh=(4.8, 3.4, 9.0), lh=(4.6, -3.5, 8.6), way=(-50, 12), off=(50, 12), seen={}, flow=.9),
    ]


def stroke(side):
    """One stick far back (1), and round with it (1), and past him (1)."""
    s, far = STAND, side
    def _(f, r, z, a, up, of, or_, oz, **kw):       # the hand that strikes, and the one that waits
        one, two = (f, side * r, z), (of, -side * or_, oz)
        return _with(s, rh=one if side > 0 else two, lh=two if side > 0 else one, way=(a, up) if side > 0 else (10, 30), off=(-10, 30) if side > 0 else (-a, up), seen={}, **kw)
    return [
        _(-.6, 6.2, 11.0, 118, 28, 3.6, 3.4, 9.6, at=(-.7, 0, -.1), twist=26 * far, look=-20 * far, lean=0, eyes='wide', wind=(.2, 0, 0), flow=.2),
        _(7.2, 1.0, 8.4, -30, 0, .8, 4.4, 10.4, at=(1.9, 0, -.7), twist=-26 * far, look=18 * far, lean=16, nod=8, rf=(2.6, 2.2, 0, 0, 14), lf=(-1.8, -2.2, 0, -20, -20), eyes='wide', wind=(-.7, 0, .3), flow=.5),
        _(4.8, -3.6, 7.6, -76, -6, .4, 4.6, 10.8, at=(2.0, 0, -.8), twist=-38 * far, look=28 * far, lean=14, nod=8, rf=(2.6, 2.2, 0, 0, 14), lf=(-1.8, -2.2, 0, -20, -20), wind=(-.2, 0, .3), flow=.8),
        _(4.8, 2.0, 7.8, -30, -4, 2.6, 4.0, 9.4, at=(.9, 0, -.3), twist=-12 * far, look=8 * far, lean=6, flow=.0),
    ]


def death():
    """The drum comes down on its edge and rights itself, and the helmet ends up on it."""
    s = STAND
    top = BUILD.hip + 1 + BUILD.neck + BUILD.skull * 2 - 2.0
    away = dict(at=(-2.8, 0, .6), lean=-26, nod=-20, cock=14, twist=10, rf=(.8, 2.4, 1.0, 26, 20), lf=(-1.8, -2.4, .3, 0, -20), rh=(-.2, 5.6, 10.4), lh=(0, -5.6, 10.0), eyes='shut', wind=(.7, 0, .6), seen={})
    fly = lambda *a: {'held': a, 'left held': (a[0], -a[1] - 1.5, a[2] + .6, a[3] * .9, 180 - a[4], a[5])}
    return [
        _with(s, at=(-1.8, 0, .2), lean=-24, nod=-22, cock=10, rf=(.9, 2.3, .8, 24, 20), lf=(-1.2, -2.3, 0, 0, -16), rh=(1.6, 5.6, 11.4), lh=(1.8, -5.4, 11.0), way=(60, 50), off=(-60, 50), eyes='hurt', wind=(.9, 0, .4), seen={}),
        _with(s, **away, melt=.16, loose={**fly(0, 8.4, 1, 12.6, 60, 0), 'drum': (3.4, 0, 1, 4.6, 0, 14, -10), 'hat': (-1.6, 0, 0, top + 2.6, 0, -14, 12)}),
        _with(s, **away, melt=.36, loose={**fly(0, 9.8, 1.5, 9.0, 0, 0), 'drum': (3.4, 0, 1, 3.4, 0, 20, 14), 'hat': (.6, .4, 0, top + 1.4, 0, 6, -10)}),
        _with(s, **away, melt=.6, loose={**fly(0, 10.6, 2, 4.0, -60, 0), 'drum': (3.4, 0, 1, 3.0, 0, 6, -8), 'hat': (2.4, .4, 1, 9.8, 0, 12, -14)}),
        _with(s, **away, melt=.84, loose={**fly(0, 11.4, 2, .8, 8, 1), 'drum': (3.4, 0, 1, 2.8, 0, 0, 4), 'hat': (3.2, .2, 1, 6.4, 0, 6, 10)}),
        _with(s, **away, melt=1.1, loose={**fly(0, 11.6, 2, 1.4, -4, 1), 'drum': (3.4, 0, 1, 2.8, 0, 0, 0), 'hat': (3.4, .2, 1, 7.2, 0, 0, -8)}),
        _with(s, **away, melt=1.1, loose={**fly(0, 11.8, 2, .7, 4, 1), 'drum': (3.4, 0, 1, 2.8, 0, 0, 0), 'hat': (3.4, .2, 1, 6.3, 0, 0, 5)}),
    ]


def actions():
    one, a, b = march(), stroke(1), stroke(-1)
    steps = walk(STAND, SPEED, lean=5, arms=.4, high=2.6)
    return {
        'idle': (chain([beating(p, i, 4, 1.2) for i, p in enumerate(idle(STAND))], loop=True), 167), 'walk': (chain([beating(p, i, 6) for i, p in enumerate(steps)], loop=True), 83),
        'march_windup': (chain(one[:2], STAND), 100), 'march': (chain(one[2:], one[1]), 83),
        'sticks_windup': (chain(a[:1], STAND), 330), 'sticks': (chain(a[1:], a[0]), 83), 'back_windup': (chain(b[:1], a[-1]), 170), 'back': (chain(b[1:], b[0]), 83),
        'hurt': (hurt(STAND), 83), 'death': (chain(death(), STAND), 83)}


def drum(e, pose):
    """It hangs from his neck, before his belly: two brass hoops, a white skin, and cords that go up and down between them."""
    if 'drum' in pose.loose:
        f, snap = fallen(e, pose, 'drum')
    else:
        h, c = pose.hips(), pose.chest()
        q = h(4.9, -.3, 2.2 - .7 * pose.jolt)
        f, snap = Frame(q).turned(yaw=pose.turn + .5 * pose.twist, pitch=12, roll=-5), e.spot(h.o)

    def paint(s):
        if s.cap > 0:
            return 'H' if math.hypot(s.p[0], s.p[1]) > 2.9 else 'I'
        if s.cap < 0:
            return 'x'
        if abs(s.t) > 1.75:
            return BRASS(s, .12)
        k = abs(((s.a / 45) % 1) * 2 - 1)           # the cords
        return LINEN(s, .3) if abs((s.t + 1.75) / 3.5 - k) < .15 else WINE(s, .04)
    e.lay('drum', loft(e, f, DRUM, snap), paint)


def stick(e, pose, side):
    part = 'held' if side > 0 else 'left held'
    snap, at, way, g = grip_of(e, pose, side)
    e.lay(part, rod(e, at(-1.8), at(5.4), ((0, .5), (1, .6)), snap, n=8), lambda s: 'z' if s.light > .1 else 'y')
    e.lay(part, ball(e, at(6.0), 1.2, snap, n=10), lambda s: WOOD(s, .25))


def draw(e, pose):
    torso(e, pose, COAT, lambda s: 'H' if abs((s.a - 16 * s.t) % 360 - 340) < 11 or abs((s.a - 16 * s.t) % 360 - 160) < 11 else SMOKE(s, .2))
    skirt(e, pose, HEM, lambda s: None if s.t < -2.7 + 1.3 * jag(s.a, 40) else SMOKE(s, .1 + .3 * math.sin(math.radians(s.a) * 6)))
    for side in (1, -1):
        leg(e, pose, side, lambda s: SMOKE(s, -.25), lambda s: WOOD(s, -.2), thick=(1.35, 1.25), shoe=(2.4, 1.3, 1.5))
        arm(e, pose, side, SMOKE, lambda s: SMOKE(s, .45), cuff=lambda s: WINE(s, .05), thick=(1.3, 1.2), big=1.3)
    skull(e, pose, 4.1, lambda s: 'v' if abs(s.a) < 78 else SMOKE(s, -.2))
    hat(e, KETTLE, lambda s: 'v' if s.cap < 0 else 'n' if s.t < .1 and s.light > .3 else IRON(s, -.35), at=(-.9, 0, 3.4), pose=pose)
    eyes(e, pose, drop=1)
    drum(e, pose)
    for side in (1, -1):
        stick(e, pose, side)
