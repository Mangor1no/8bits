"""The dusk fox: lean, quick, two tails, and the last of the evening sun on the tips of both. A white bib, plum socks; it never comes at anybody in a straight line."""
import copy

from .drawing import COAT, DARKS, PALE, Build, dabs, ear, embers, fur, head_frame, limb, mass, math, nape, ramp, skull, sprout, tail, trunk, tuft
from .poses import MS, _with, breath, chain, ends, gallop, hurt, standing, trot

PAL = {**ramp('abcdef', '#3A1630', '#62223E', '#96383F', '#C75B3C', '#E98C4A', '#FBC27C'), **ramp('klmnp', '#6E5468', '#A68C98', '#D9C4C2', '#F6EADF', '#FFFFFF'), **ramp('qrstu', '#B8401F', '#F07A20', '#FFB43C', '#FFE084', '#FFF8D8'),
       **ramp('wxyz', '#22122A', '#391B38', '#552A48', '#7A4058'), **ramp('1234', '#1F3A30', '#2F6A3E', '#58A04A', '#A8D468')}
BUILD = Build(high=8.8, half=6.8, fore=(4.4, 2.1, -1.8, 3.3, 3.4), hind=(-4.6, 2.2, -1.2, 3.7, 3.6), neck=(5.0, 1.8, 34, 4.4), stand=((4.6, 2.0), (-5.0, 2.2)), ankle=.8)
TRUNK = ((-7.4, .7, .7, .7, .4), (-6.6, 2.6, 2.6, 2.6, .3), (-4.4, 3.4, 3.2, 3.3, .1), (-1.4, 3.1, 2.8, 3.0, .2), (1.6, 3.4, 3.3, 3.3), (4.4, 3.7, 3.7, 3.4), (6.2, 2.6, 2.8, 2.6), (7.0, .6, .6, .6))
HEAD = ((-3.0, 1.8, 1.5, 2.0), (-2.2, 3.0, 2.5, 3.5), (-.2, 3.3, 2.7, 4.1), (1.6, 2.6, 2.3, 3.2), (3.2, 1.5, 1.7, 1.9), (5.4, 1.0, 1.3, 1.3), (7.2, .8, 1.0, 1.0), (7.7, .4, .5, .5))
SPEED = 46
THINGS = ('sprout',)
STAND = standing(BUILD, nod=12, feet=((.9, 0, 0, 0), (-1.0, 0, 0, 0), (-.9, 0, 0, 0), (1.1, 0, 0, 0)))


def hide(s):
    return PALE(s, .2) if s.p[0] < -2.3 and s.t > -3 or s.t > 5.6 and s.p[0] < .6 else COAT(s, fur(s) - (.34 if s.p[0] > 2.6 else 0))


def brush(s):
    """A tail: as its back is, and then it glows, and its tip burns."""
    k = s.t + .05 * math.sin(.05 * s.a)
    return 'utsr'[(s.light < .5) + (s.light < -.1) + (s.light < -.6)] if k > .8 else 'srq'[(s.light < .4) + (s.light < -.3)] if k > .62 else COAT(s, -.06)


def draw(e, pose):
    if pose.melt > 1:
        if pose.grown:
            sprout(e, pose, GROWS[int(pose.grown) - 1])
        return
    front = head_frame(e, pose)[1] == 0                                                   # (from there two tails on end over laid-back ears are a hare: both go to one side, and its ears stay up)
    if front:
        pose = copy.copy(pose)
        pose.ears = min(pose.ears, .35)
    trunk(e, pose, TRUNK, hide)
    for side, lift, beat in ((1, 46, 0), (-1, 16, .22)):
        lift = min(lift + pose.tail[0], 50 if side > 0 else 14) - pose.tail[0] if front and pose.tail else lift
        tail(e, pose, (-6.6, side * .9, 1.4), lift, 13.4, (1.0, 1.7, 2.4, 2.7, 2.2, .5), brush, part='tail' if side > 0 else 'other tail', aside=64 if front else side * 32, curl=9, sway=9, beat=beat)
    nape(e, pose, ((3.3, 2.9), (3.0, 2.6), (2.5, 2.4)), lambda s: PALE(s, .25) if s.p[0] > .25 else COAT(s, -.05), back=2)
    for side in (1, -1):
        mass(e, pose, (-4.2, side * 1.9, .0), (2.9, 1.8, 3.2), lambda s: COAT(s, .02 + .6 * fur(s)))
        mass(e, pose, (4.0, side * 2.0, .2), (2.3, 1.7, 3.3), lambda s: COAT(s, .04 + .6 * fur(s)))
    for n in range(4):
        limb(e, pose, n, (1.9, 1.3, 1.0) if n < 2 else (2.3, 1.35, 1.0), lambda s: COAT(s, -.04 + .5 * fur(s)), lambda s: DARKS(s, .1), shoe=(1.8, 1.15, 1.1), sock=(-.1, lambda s: DARKS(s, .0)))
    skull(e, pose, HEAD, lambda s: 'x' if s.cap > 0 else PALE(s, .25) if s.p[0] < -.3 - .12 * max(0, 3 - s.t) and s.t > -1.6 or s.t > 3.2 and abs(s.p[1]) > .9 and s.p[0] < .5 else 'zy'[s.light < .5] if abs(s.t - 2.3) < 1.5 and abs(s.p[1]) > 1.3 and -.4 < s.p[0] < 2.2 else COAT(s, .05))
    for side in (1, -1):
        ear(e, pose, side, (-1.0, 2.5, 2.2), (-.12, .34, 1), 5.6, 2.1, lambda s: 'x' if s.t > .72 else 'yx'[s.light < .2] if s.p[0] > .15 else COAT(s, .0), back=(-.9, .4, .25))
    for side in (1, -1):
        q = e.head(-.4, side * 3.3, -1.0)
        tuft(e, q, e.head.way(-.5, side * .8, -.35), 2.8, 1.3, lambda s: PALE(s, .25), 'head', e.head_snap)
    dabs(e, e.head(7.5, 0, .3), ('x',) if abs(e.facing) > 1 else ('xx',), 'head')
    embers(e, pose, at=(2.2, 2.8, .8), front=.3, quarter=.2)


GROWS = (('.....', '.....', '..3..', '..2..'),
         ('.....', '..r..', '.3r3.', '..2..', '..2..'),
         ('.rsr.', 'rstsr', '.rsr.', '..2..', '.323.', '..2..'))


def idle_():
    """Its tails never rest: one goes as the other comes."""
    return breath(STAND, 6, .6, nod=[12, 12, 8, 8, 14, 13], look=[0, 0, -12, -12, 0, 0], flick=[0, .3, 0, 0, -.3, 0], tail=[(0, 0, 0), (5, 9, 2), (8, 12, 4), (4, 2, 3), (-2, -9, 1), (-3, -8, 0)])


def crouches():
    """Down on its elbows, its hind part up, both tails on end and quivering; it goes as soon as it stops."""
    s = _with(STAND, lean=15, at=(-2.0, 0, -2.8), neck=-26, nod=18, ears=.7, eyes='wide')
    paws_ = ((2.6, 0, 0, 0), (1.4, 0, 0, 0), (-.6, 0, 0, 0), (1.6, 0, 0, 0))
    return [_with(s, at=(-2.0 - .5 * k, .3 * k, -2.8), tilt=4 * k, tail=(34 + 6 * k, 12 * k, -4), feet=paws_, flow=i / 2, wind=(.2, 0, .3)) for i, k in enumerate((1, -1))]


def dashes():
    return gallop(_with(STAND, neck=-22, nod=14, eyes='wide', feet=None), far=1.1, high=1.0, nod=0, ears=1, tail=(-26, 0, -4))


def pants():
    """That was the third: it has to get its breath back."""
    s = _with(STAND, lean=3, at=(-.4, 0, -.6), neck=-10, nod=22, jaw=14, eyes='low', tail=(-34, 0, -2))
    return [_with(s, at=(-.4, 0, -.6 + .5 * k), bend=.7 * k, neck=-10 + 4 * k, flow=i / 4, feet=((1.4, .4, 0, 0), (-.6, -.4, 0, 0), (-1.2, .3, 0, 0), (1.2, -.3, 0, 0))) for i, k in enumerate((0, 1, .6, -.3))]


def pounces():
    """It sits back on its haunches (2), goes straight up (1), over (1), and comes down nose first, its tails like a torch over it (2); and shakes it off (1)."""
    s = STAND
    return [
        _with(s, at=(-1.4, 0, -1.6), lean=-12, neck=4, nod=16, ears=.2, eyes='wide', feet=((.2, 0, 0, 0), (-1.4, 0, 0, 0), (1.0, 0, 0, 0), (2.0, 0, 0, 0)), tail=(-20, 14, 0), flow=.1),
        _with(s, at=(-2.6, 0, -2.4), lean=-20, neck=0, nod=22, ears=.6, eyes='wide', feet=((-.6, 0, .6, 0), (-2.0, 0, .2, 0), (1.4, 0, 0, 0), (2.4, 0, 0, 0)), tail=(-30, -14, 0), flow=.3),
        _with(s, at=(1.4, 0, 1.6), lean=-46, long=3.0, neck=-6, nod=-20, ears=.8, eyes='wide', feet=((3.0, 0, 7.0, 30), (1.6, 0, 6.0, 30), (-5.6, 0, .4, -50), (-4.2, 0, .6, -50)), tail=(-44, 0, -6), flow=.45, wind=(-.8, 0, -.9)),
        _with(s, at=(.8, 0, 2.6), lean=-4, bend=3.2, neck=-30, nod=26, ears=.7, eyes='wide', feet=((3.4, 0, 6.0, 0), (2.2, 0, 5.4, 0), (-3.4, 0, 7.0, -50), (-2.0, 0, 7.6, -50)), tail=(10, 0, -4), flow=.6, wind=(-.5, 0, .2)),
        _with(s, at=(.6, 0, 1.0), lean=42, long=1.4, neck=-24, nod=62, ears=.9, eyes='wide', feet=((2.0, 0, 1.0, -10), (.8, 0, .4, -10), (-4.0, 0, 10.0, -60), (-2.6, 0, 11.0, -60)), tail=(56, 0, 2), flow=.75, wind=(-.2, 0, 1.2)),
        _with(s, at=(.4, 0, -2.0), lean=20, neck=-26, nod=40, ears=.4, eyes='wide', feet=((3.4, .8, 0, 0), (2.4, -.8, 0, 0), (-.4, 0, 2.0, -20), (.8, 0, 1.2, -20)), tail=(44, 0, 6), flow=.85, wind=(0, 0, .7)),
        _with(s, at=(0, 0, -.6), lean=3, neck=-6, nod=18, cock=10, feet=((1.4, .4, 0, 0), (-.2, -.4, 0, 0), (-.8, 0, 0, 0), (1.2, 0, 0, 0)), tail=(8, 10, 0), flow=.95)]


def actions():
    leap = pounces()
    return {
        'idle': (idle_(), 167), 'walk': (trot(_with(STAND, feet=None), SPEED, high=2.6, bob=.9), MS), 'dash_windup': (chain(crouches(), STAND, loop=True), 90), 'dash': (dashes(), 70), 'pant': (chain(pants(), loop=True), 125),
        'pounce_windup': (chain(leap[:2], STAND), 180), 'pounce': (chain(leap[2:], leap[1]), MS), 'hurt': (hurt(STAND), MS), 'death': (ends(STAND, GROWS), 110)}


DASH = dict(tell=520, wind='dash_windup', play='dash', loop=1, does='runs', shape='lane', len=130, w=17, run=300, dmg=20, push=8, trail='mob-foxfire', ms=340)
FIGHT = dict(name='Dusk fox', role='Runners', hp=700, game_hp=22, speed=SPEED, r=6, top=20, rest=[800, 1400], shade=[12, 6], glow=.4, moves=[
    dict(id='zigzag', name='Zigzag', far=160, near=38, every=[3400, 5200], beats=[DASH, dict(DASH, tell=270), dict(DASH, tell=270), dict(tell=1, play='pant', loop=1, does='rests', ms=850)],
         says=['it goes down on its elbows, both tails up; a red lane through Lio', 'it is through him and past: 20; and has turned round already, and again', 'three lanes, each straight at him: out of each sideways; then it stands there and pants: go']),
    dict(id='pounce', name='Pounce', far=74, near=0, every=[0, 0], beats=[dict(tell=420, wind='pounce_windup', play='pounce', does='leap', shape='disc', at='lio', r=20, air=380, up=34, short=9, dmg=22, push=10, fx='mob-torch', shake=1, ms=560)],
         says=['it sits back on its haunches; a red spot under Lio', 'straight up, over, and down nose first as if he were a mouse: 22, and its tails set the spot alight', 'any blow stops it while it crouches'])],
    card=dict(where='Mossback Hills: the folds, the fallen trees, the weir', group=3, look='There is an hour at dusk when the hills are the colour of foxes, and this one stayed in it. It has two tails now, and both are still alight at the tip. A mask of plum, a white bib, and much too clever to be caught twice.'))
