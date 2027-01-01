"""The thorn boar: one of the Bramblebeast's herd. Low on short legs, a hump of shoulders, a wedge of a head with bone tusks; and a briar has grown over its back while it lay in the hedge. It doesn't go round anything."""
from .drawing import BONE, COAT, DARKS, TAU, Build, dabs, ear, embers, fur, hose, jaws, limb, mass, math, nape, ramp, skin, skull, sprout, tail, trunk, tuft
from .poses import MS, STAY, _with, breath, chain, ends, gallop, hurt, standing, trot

PAL = {**ramp('abcdef', '#1D1734', '#2E2450', '#42366E', '#5E4E92', '#8272B4', '#B2A4DA'), **ramp('klmnp', '#3C2846', '#5E4268', '#8A6690', '#B690B0', '#E0C0D2'), **ramp('wxyz', '#1A1228', '#2B2040', '#44345C', '#6C5A80'),
       **ramp('1234', '#1C2E28', '#2F5536', '#5A8A3E', '#A6C65A'), **ramp('FGHI', '#6A5660', '#A8937E', '#DDCBA8', '#FFF6DC'), **ramp('BCDE', '#8A2F4E', '#D65C7E', '#F7A2B0', '#FFE0DC')}
BUILD = Build(high=9.0, half=8.4, fore=(4.0, 3.6, -2.4, 3.0, 3.0), hind=(-5.2, 3.5, -2.0, 3.4, 3.2), neck=(5.6, 1.4, -8, 5.6), stand=((4.4, 3.8), (-5.6, 3.7)), ankle=.8)
TRUNK = ((-9.2, .7, .7, .7, .2), (-8.5, 2.8, 2.8, 3.0, 0), (-6.4, 4.2, 4.3, 5.0), (-2.8, 4.7, 4.6, 5.6), (.8, 6.2, 4.7, 6.2), (3.4, 7.2, 4.6, 6.2), (5.8, 6.0, 4.1, 5.2), (7.6, 3.6, 3.0, 3.6), (8.4, .6, .6, .6))
HEAD = ((-3.8, 2.8, 2.2, 3.0), (-2.6, 4.9, 3.5, 4.4), (.4, 5.0, 3.2, 4.6), (3.2, 3.6, 2.5, 3.5), (6.0, 2.5, 2.1, 2.7), (8.6, 2.1, 1.9, 2.4), (9.8, 2.1, 1.9, 2.4), (10.0, 1.6, 1.4, 1.9))
JAW = ((0, 1.0, 1.9, 3.0), (3.0, .8, 1.6, 2.4), (5.6, .6, 1.2, 1.8), (6.6, .3, .5, .8))
SPEED = 30
THINGS = ('sprout',)
STAND = standing(BUILD, nod=16, feet=((.8, 0, 0, 0), (-1.7, 0, 0, 0), (-1.0, 0, 0, 0), (1.9, 0, 0, 0)))


def idle_():
    """It snorts: its head sinks, one ear goes, and its tail swings."""
    return breath(STAND, 6, .8, nod=[16, 18, 22, 24, 19, 16], look=[0, 0, 0, 8, 8, 0], cock=[0, 0, 0, 6, 4, 0], tail=[(0, 0, 0), (0, 26, 0), (4, 40, 0), (0, 10, 0), (0, -26, 0), (0, -14, 0)])


def scrapes():
    """Its head goes down between its shoulders, its weight on its haunches, every thorn on its back stands up, and it tears at the ground with one hoof: again and again, till it goes."""
    s = STAND
    low = dict(at=(-1.8, 0, -.6), lean=9, neck=-18, nod=38, ears=.7, bristle=1, eyes='wide', tail=(40, 0, 0), wind=(.3, 0, .2))
    hoof = ((1.4, 0, 1.0, 12), (3.0, 0, 1.6, 20), (.6, 0, 0, -6), (-1.8, 0, .2, -24))
    return [_with(s, **{**low, 'at': (-1.8 - .4 * (i == 2), 0, -.6), 'nod': 38 + 3 * (i == 2)}, feet=(h, (-1.0, 0, 0, 0), (-1.8, 0, 0, 0), (1.0, 0, 0, 0)), flow=i / 4) for i, h in enumerate(hoof)]


def rams():
    """The run: low, its tusks ahead of it."""
    return gallop(_with(STAND, neck=-14, nod=30, bristle=.8, feet=None), far=.85, high=.7, nod=2, ears=1, tail=(36, 0, 0))


def gores():
    """Its tusks go down to one side (2), up through whoever stands there (1, a smear), and it hangs on that swing with its forefeet off the ground (1); then it drops back (2)."""
    s = STAND
    wide = ((.8, .6, 0, 0), (-.6, -.6, 0, 0), (-1.0, .3, 0, 0), (1.2, -.3, 0, 0))
    return [
        _with(s, at=(-1.2, .2, -.3), lean=6, neck=-16, nod=40, look=18, cock=10, ears=.6, bristle=.6, eyes='wide', feet=wide, tail=(20, -20, 0), flow=.1),
        _with(s, at=(-2.2, .5, -.8), lean=10, neck=-26, nod=50, look=34, cock=22, ears=.9, bristle=1, eyes='wide', feet=wide, tail=(34, -34, 0), wind=(.3, 0, .2), flow=.2),
        _with(s, at=(3.4, -.2, .4), lean=-6, long=2.0, neck=10, nod=-6, look=-10, cock=-14, ears=1, bristle=1, eyes='wide', feet=((4.0, .6, 1.6, 10), (3.0, -.6, .8, 6), (-.4, .3, 0, -14), (1.6, -.3, 0, -10)), tail=(-10, 30, 0), wind=(-1.2, 0, -.2), flow=.35),
        _with(s, at=(4.0, -.6, 1.6), lean=-19, long=1.0, neck=22, nod=-38, look=-30, cock=-26, ears=1, bristle=1, eyes='wide', feet=((5.0, .6, 4.2, 20), (4.2, -.6, 3.4, 16), (.6, .3, 0, -6), (2.4, -.3, 0, -4)), tail=(-24, 20, 0), wind=(-.2, 0, .6), flow=.5),
        _with(s, at=(2.6, -.3, .2), lean=-4, neck=4, nod=4, look=-12, cock=-10, bristle=.6, feet=((3.0, .4, 0, 0), (1.4, -.4, .6, 6), (-.2, .2, 0, 0), (1.8, -.2, 0, 0)), tail=(10, 0, 0), flow=.7),
        _with(s, at=(.8, 0, -.5), lean=4, neck=-5, nod=24, bristle=.3, feet=((1.4, 0, 0, 0), (-.6, 0, 0, 0), (-.8, 0, 0, 0), (1.9, 0, 0, 0)), flow=.9)]


def hide(s):
    """Its back is darker where the briar lies, its flank has the light, its belly none."""
    return COAT(s, fur(s) - (.42 if s.p[0] > 4.4 else .5 if s.p[0] < -2.8 else .16))


CANE = (6.4, -100), (5.6, -30), (4.2, 20), (1.8, 62), (-1.2, 100), (-3.2, 140)
THIRD = (3.2, 30), (.6, -14), (-2.6, -48), (-5.2, -84), (-6.6, -130)
THORNS = (6.2, 0, 4.4), (4.4, -26, 4.4), (3.8, 24, 4.6), (1.8, -4, 5.8), (-.6, 26, 4.4), (-1.2, -24, 4.4), (-3.6, 4, 4.8), (-6.0, -12, 3.6)


def briar(e, pose):
    """Canes that it ran through and never got rid of: round its neck and its belly and down its back, with thorns as long as a finger."""
    for cane in (CANE, THIRD):
        e.lay('briar', hose(e, [skin(pose, TRUNK, t, a, .25)[0] for t, a in cane], [.5 if i in (0, len(cane) - 1) else .9 for i in range(len(cane))], pose.body().f, e.body_snap, n=8), lambda s: '2' if s.light > .0 else '1')
        for (t, a), (u, b) in zip(cane, cane[1:]):
            q, w = skin(pose, TRUNK, (t + u) / 2, (a + b) / 2, .3)
            tuft(e, q, tuple(x + .5 * y for x, y in zip(w, pose.body().f)), 1.7, .7, lambda s: '3', 'briar')
    for i, (t, a, long) in enumerate(THORNS):
        q, w = skin(pose, TRUNK, t, a, -.5)
        back = .8 - .55 * pose.bristle + .08 * math.sin(TAU * pose.flow + 2 * i)
        f = pose.body().f
        tuft(e, q, tuple(x - back * y for x, y in zip(w, f)), long * (1 + .2 * pose.bristle), 1.15, lambda s, long=long: '4' if s.t > .55 * long and s.light > -.1 else '3' if s.light > .3 else '2', 'briar')


def tusks(e, pose):
    for side in (1, -1):
        pts = [e.head(a, side * b, c) for a, b, c in ((4.6, 2.4, -1.4), (5.8, 3.6, -1.2), (6.3, 4.3, .2), (5.9, 4.3, 1.9), (5.1, 3.9, 3.0))]
        e.lay('tusks', hose(e, pts, [.85, .9, .8, .6, .25], e.head.r, e.head_snap, n=8), lambda s: BONE(s, .3))


def draw(e, pose):
    if pose.melt > 1:
        if pose.grown:
            sprout(e, pose, GROWS[int(pose.grown) - 1])
        return
    trunk(e, pose, TRUNK, hide)
    nape(e, pose, ((5.2, 4.6), (4.9, 4.4), (4.2, 3.9)), lambda s: COAT(s, -.16))
    for side in (1, -1):
        mass(e, pose, (-5.0, side * 3.0, -.4), (3.9, 2.9, 4.2), lambda s: COAT(s, -.08 + .6 * fur(s)))
        mass(e, pose, (3.6, side * 3.3, .4), (3.1, 2.9, 4.8), lambda s: COAT(s, -.06 + .6 * fur(s)))
    for n in range(4):
        limb(e, pose, n, (2.9, 2.0, 1.5) if n < 2 else (3.3, 2.0, 1.5), lambda s: COAT(s, -.1 + .5 * fur(s)), lambda s: 'z' if s.light > .1 else 'y' if s.light > -.4 else 'x', shoe=(1.9, 1.5, 1.6), sock=(.35, lambda s: COAT(s, -.5)))
    tail(e, pose, (-9.2, 0, 2.2), 24, 5.4, (.7, .6, .55, .6, .9, .3), lambda s: 'y' if s.t < .66 else 'x', turns=5, curl=-26)
    skull(e, pose, HEAD, lambda s: 'm' if s.cap > 0 else PALE_(s) if s.t > 3.8 else COAT(s, -.02 if s.p[0] > 1 else -.2))
    jaws(e, pose, JAW, lambda s: 'k' if pose.jaw > 6 and s.p[0] > .1 else 'l' if s.light < .1 else 'm', hinge=(2.0, -1.4))
    for side in (1, -1):
        ear(e, pose, side, (-1.6, 3.1, 3.6), (-.3, .8, .55), 4.4, 1.6, lambda s: COAT(s, -.15))
    tusks(e, pose)
    dabs(e, e.head(10.0, 0, .2), ('k..k',) if abs(e.facing) < 1 else ('k',), 'head')
    embers(e, pose, at=(2.6, 3.4, 1.4), front=.2, quarter=.2)
    briar(e, pose)


def PALE_(s):
    return 'nmlk'[(s.light < .55) + (s.light < .05) + (s.light < -.4)]


# a briar rose: where the boar lay
GROWS = (('.....', '.....', '..3..', '..2..'),
         ('.....', '..4..', '.343.', '..2..', '..2..'),
         ('..D..', '.DED.', '.3D43', '..32.', '.42..', '..23.', '..2..'))


def actions():
    hook = gores()
    return {
        'idle': (idle_(), 167), 'walk': (trot(_with(STAND, feet=None), SPEED, high=1.8), MS), 'run_windup': (chain(scrapes(), STAND, loop=True), 110), 'run': (rams(), MS),
        'gore_windup': (chain(hook[:2], STAND), 190), 'gore': (chain(hook[2:], hook[1]), MS), 'hurt': (hurt(STAND), MS), 'death': (ends(STAND, GROWS), 110)}


CHARGE = dict(tell=760, wind='run_windup', play='run', loop=1, does='runs', shape='lane', len=196, w=21, run=640, dmg=32, push=30, trail='mob-charge', shake=2, ms=700, steady=1)
FIGHT = dict(name='Thorn boar', role='Brute', hp=2400, game_hp=77, speed=SPEED, r=10, top=21, rest=[900, 1500], shade=[14, 8], glow=.4, big=1, moves=[
    dict(id='charge', name='Thorn Charge', far=190, near=48, every=[3800, 5600], beats=[CHARGE, dict(CHARGE, tell=480), dict(tell=1, play='idle', loop=1, does='rests', ms=700)],
         says=['it puts its head down and scrapes the ground; a broad red lane through Lio', 'it comes, and nothing stops it: 32, and he flies; at the end of the lane it turns round and comes again', 'out of the lane sideways, twice; then it gets its breath: go']),
    dict(id='gore', name='Gore', far=40, near=0, every=[0, 0], beats=[dict(tell=520, wind='gore_windup', play='gore', does='strike', shape='fan', r=38, half=64, go=14, dmg=28, push=26, fx='mob-gore', shake=2, ms=520)],
         says=['its tusks go down to the ground, to one side of him', 'and up through the red in front of it: 28'])],
    card=dict(where='Mossback Hills: the fields and the hollows', group=2, look='An old boar that slept under a bramble, and the bramble took hold. It wears the thorns as its mane now, and the one rose that is still in bloom over its tail. It only wants everybody out of its field.'))
