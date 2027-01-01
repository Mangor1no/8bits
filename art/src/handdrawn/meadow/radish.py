"""Radishlings: they were left in the ground too long, and one evening they pulled themselves out. Red above, white below, a tuft of leaves for hair; and when one comes too near, they dig themselves in again and go for his feet."""
from .drawing import EYE, GAY, LEAF, MS, PALE, TAU, Build, Frame, _with, chain, clamp, face, facing, hose, loft, math, near, pool, ramp, ring, star, turned
from handdrawn.shades.skeleton import Pose

LOOKS = 'red', 'white', 'gold'                      # radish, turnip and swede
LOOK = 'red'
PAL = {**EYE, 'o': (86, 24, 50), **ramp('qrstu', '#96234A', '#C7365A', '#E6536E', '#F8879A', '#FFC4CC'), **ramp('klmnp', '#C79AA6', '#E6C4C8', '#F8E6E2', '#FFF8F2', '#FFFFFF'), **ramp('1234', '#1F4A30', '#33753C', '#5FA544', '#A6D566'), **ramp('WXYZ', '#4A3020', '#6E4A2C', '#96683A', '#C4945A'),
       **ramp('BCDE', '#B36A1F', '#E9A02C', '#FFD04A', '#FFF0A0')}
PALS = {'white': {'o': (66, 54, 70), **ramp('qrstu', '#7C5A80', '#A57CA0', '#CDA4BE', '#EACFDC', '#FBEFF4'), **ramp('klmnp', '#A9A0A4', '#D2CBC8', '#F0ECE2', '#FDFBF2', '#FFFFFF')},
        'gold': {'o': (92, 48, 18), **ramp('qrstu', '#A85E1C', '#D08428', '#EBA83A', '#F8CC66', '#FFEDA8'), **ramp('klmnp', '#C0955E', '#E0BC80', '#F6DEA8', '#FFF2D0', '#FFFFFF')}}
BUILD = Build(hip=1.4)
BODY = turned((-.4, 1.6), (.4, 3.6), (2.2, 6.0), (4.8, 7.4), (7.4, 7.3), (9.6, 5.8), (11.0, 3.4), (11.5, 1.2), n=24)
SPEED = 44
STAND = Pose(rf=(.5, 2.3, 0, 0, 10), lf=(.5, -2.3, 0, 0, -10))
STAND.build = BUILD
POP = [dict(tell=330, wind='dig', play='under', loop=1, does='dive', speed=132, ms=1300), dict(tell=460, wind='under', winds=1, play='pop', does='strike', shape='disc', at=0, r=22, dmg=12, push=10, fx='mob-clods', shake=1, ms=640, hidden=1)]
BUTT = dict(tell=380, wind='attack_windup', play='attack', does='strike', shape='disc', at=13, r=17, go=12, dmg=9, push=8, fx='mob-clods-small', ms=420)
FIGHT = dict(name='Radishling', role='Meadow', hp=340, game_hp=12, speed=SPEED, r=6, top=15, rest=[1000, 1900], ends='mob-off', rises='mob-dig', moves=[
    dict(id='pop', name='Up from Below', far=110, near=34, every=[2600, 4200], beats=POP,
         says=['it digs itself in till only its leaves show, and they come running', 'up it shoots under his feet: 12', 'watch the leaves, step aside, and it stands there in the open']),
    dict(id='butt', name='Butt', far=24, near=0, every=[0, 0], beats=[BUTT], says=['it bows, leaves first', 'a short run with its head: 9', 'any blow stops it'])],
    card=dict(where='Wickhaven: the Turnip Field, the kitchen gardens', group=4, look='Left in the ground too long. One evening they had had enough, pulled themselves out by their own leaves, and have held the field ever since. Radishes, turnips and swedes; they get on well with each other.'))


def _p(**kw):
    return _with(STAND, **kw)


def idle_():
    return chain([_p(press=(0, -.03, -.07, -.06, -.02, .03)[i], flow=i / 6, tilt=(0, 2, 3, 1, -2, -2)[i], eyes='shut' if i == 4 else 'open') for i in range(6)], loop=True)


def run():
    out = []
    for i in range(6):
        s, up = math.cos(TAU * i / 6), (0, 1.3, .6)[i % 3]

        def foot(side):
            k = (i - (0 if side > 0 else 3)) % 6
            f, z = ((2.2, 0), (.5, 0), (-1.4, .1), (-2.2, 1.7), (.2, 2.3), (2.2, 1.0))[k]
            return f, side * 2.3, z, (12, 0, -20, -40, 0, 18)[k], side * 8
        out.append(_p(rf=foot(1), lf=foot(-1), at=(0, .6 * s, up), tilt=7 * s, lean=9, press=(-.05, .04, .02)[i % 3], flow=i / 6, blown=.5))
    return chain(out, loop=True)


def dig():
    """In: it turns and screws itself down till only its leaves look out (3)."""
    return [_p(press=.08, at=(0, 0, 1.8), eyes='cross', flow=.1, rf=(.4, 2.2, 1.6, -20, 8), lf=(.4, -2.2, 1.6, -20, -8)), _p(at=(0, 0, -4.6), eyes='cross', flow=.3, tilt=8, earth=1, gone=('feet',)), _p(at=(0, 0, -9.4), eyes='none', flow=.5, tilt=-6, earth=1, gone=('feet',))]


def under():
    """Only its leaves look out, and they tremble, they are in such a hurry."""
    return chain([_p(at=(0, 0, -11.0), eyes='none', flow=i / 4, tilt=(5, 0, -5, 0)[i], earth=1, gone=('feet',), blown=.5) for i in range(4)], loop=True)


def pop():
    """Out of the ground with all its might (2), over the top (1), and there it stands and has to find out where it is (4)."""
    up = dict(rf=(-.4, 2.3, 4.6, -50, 10), lf=(-.8, -2.3, 3.8, -50, -10))
    return [_p(press=.2, at=(0, 0, 3.4), eyes='cross', mouth='shout', flow=.2, earth=1, **up), _p(press=.14, at=(0, 0, 7.2), eyes='cross', mouth='shout', flow=.4, **{k: (v[0], v[1], v[2] + 3.4, v[3], v[4]) for k, v in up.items()}),
            _p(press=.02, at=(0, 0, 4.6), eyes='cross', mouth='open', flow=.6, tilt=6, rf=(.6, 2.4, 3.4, 0, 14), lf=(.6, -2.4, 3.4, 0, -14)), _p(press=-.24, eyes='shut', mouth='open', flow=.8), _p(press=.06, eyes='dizzy', flow=.0, tilt=5), _p(press=-.04, eyes='dizzy', flow=.2, tilt=-5), _p(eyes='open', flow=.4, tilt=2)]


def butt():
    return [_p(at=(-1.0, 0, 0), lean=-10, eyes='cross', flow=.1), _p(at=(-1.8, 0, .2), lean=-17, press=-.08, eyes='cross', flow=.3), _p(at=(2.2, 0, .6), lean=46, press=.06, eyes='cross', flow=.5, blown=.9), _p(at=(2.8, 0, .2), lean=52, press=-.08, eyes='cross', flow=.7, blown=.5), _p(at=(1.4, 0, 0), lean=18, press=-.04, eyes='shut', flow=.9)]


def hurt_():
    return chain([_p(press=-.16, at=(-2.0, 0, .3), lean=-20, eyes='hurt', mouth='open', flow=.2, blown=-.5), _p(press=.05, at=(-1.4, 0, 0), lean=-11, eyes='hurt', flow=.5), _p(at=(-.5, 0, 0), lean=-3, eyes='shut', flow=.8)], STAND)


def death():
    """It sits down hard, sees stars, and digs itself in for good: only its leaves stay, and they wither into the grass."""
    sit = dict(rf=(3.4, 2.8, .3, 50, 16), lf=(3.4, -2.8, .3, 50, -16))
    return [_p(press=-.1, at=(-2.4, 0, .9), lean=-26, eyes='hurt', mouth='open', flow=.1, rf=(1.6, 2.4, 1.6, 30, 10), lf=(1.0, -2.4, .9, 20, -10)), _p(press=-.2, at=(-2.8, 0, -1.2), lean=-12, eyes='dizzy', mouth='open', stars=1, flow=.3, **sit),
            _p(press=-.1, at=(-2.8, 0, -1.2), lean=-6, tilt=6, eyes='dizzy', stars=2, flow=.5, **sit), _p(press=-.1, at=(-2.8, 0, -1.2), lean=-4, tilt=-6, eyes='dizzy', stars=3, flow=.7, **sit),
            _p(press=.04, at=(-2.8, 0, -4.2), eyes='shut', flow=.9, earth=1, gone=('feet',)), _p(at=(-2.8, 0, -8.6), eyes='none', flow=.1, earth=1, gone=('feet',)), _p(at=(-2.8, 0, -10.4), eyes='none', flow=.3, earth=1, gone=('feet',))]


def actions():
    two = butt()
    return {'idle': (idle_(), 167), 'walk': (run(), MS), 'dig': (chain(dig(), STAND), 110), 'under': (under(), MS), 'pop': (chain(pop(), STAND), MS), 'attack_windup': (chain(two[:2], STAND), 125), 'attack': (chain(two[2:], two[1]), MS), 'hurt': (hurt_(), MS), 'death': (chain(death(), STAND), 125)}


def draw(e, pose):
    k = 1 + pose.press
    f = pose.hips().turned(pitch=pose.lean, roll=pose.tilt)
    snap = e.spot(f.o)
    under = lambda s, q: q
    if 'feet' not in pose.gone:
        for side, name in ((1, 'right leg'), (-1, 'left leg')):
            x, r, z, up, out = pose.rf if side > 0 else pose.lf
            g = Frame((pose.at[0] * .7 + x, pose.at[1] * .4 + r, z)).turned(yaw=out, pitch=-up)
            e.lay(name, loft(e, Frame(g.o, g.u, tuple(-q for q in g.r), g.f), [ring(t, a, .1, b, n=12) for t, a, b in ((-1.4, .8, .8), (-.9, 1.9, 1.5), (.8, 1.9, 1.8), (1.9, 1.3, 1.3), (2.4, .4, .4))], e.spot(g.o)), lambda s: PALE(s, -.25))

    def skin(s):
        low = s.t / k + .9 * math.sin(math.radians(s.a) * 3 + .6)
        if low < 3.0:
            return PALE(s, .06)
        if low < 4.0 and int(s.a / 11) % 2:
            return PALE(s, -.1)
        return GAY(s, .04)
    body = loft(e, f, [[(a / k ** .5, b / k ** .5, t * k) for a, b, t in r] for r in BODY], snap)
    ground = near(e.px((f.o[0], f.o[1], 0))[1])
    if pose.earth:                                                                  # what is under the ground doesn't show
        body = {q: s for q, s in body.items() if q[1] >= ground + (1 if abs(q[0] - e.px(f.o)[0]) < 5 else 0)}
    e.lay('body', body, skin)
    q = facing(e, f)
    face(e, pose, q(6.3 / k ** .5, 0, 5.9 * k), 'body')
    top = 11.0 * k
    lag = pose.lag(1.5, lambda p: p.hips().turned(pitch=p.lean, roll=p.tilt)(0, 0, 14), 3.0)
    wob = math.sin(TAU * pose.flow)
    for n, (a, out, up) in enumerate(((200, 4.8, 5.2), (20, 4.6, 5.6), (110, 5.2, 4.4), (290, 5.2, 4.6), (60, 1.4, 8.4))):
        a = math.radians(a)
        bend = lambda t: tuple(c + (.75 * d * t * t) for c, d in zip(q(out * math.cos(a) * t - 2.6 * pose.blown * t * t, out * math.sin(a) * t + .7 * wob * t * (1 if n % 2 else -1), top - .6 + up * (t - .32 * t * t) * 1.35), lag))
        r = (-math.sin(a), math.cos(a), 0)
        e.lay(f'leaf {n}', hose(e, [bend(0), bend(.3), bend(.65), bend(1)], [(.45, .5), (.45, .7), (.5, 1.9), (.25, .35)], q.way(*r), snap, n=8), lambda s, n=n: '2' if abs(s.p[1]) < .16 and s.t < .8 else LEAF(s, .12 - .2 * (n == 2)))
    if pose.earth:                                                                  # and round it the earth is broken up
        pool(e, 7.4, lambda s: 'XYZ'[clamp(int(1.5 + 1.6 * s.light + .8 * math.sin(s.a * .4)), 0, 2)] if s.p[2] > .05 else 'W', part='earth', at=(f.o[0], f.o[1]), wave=.12, flow=pose.flow)
    for i in range(3 if pose.stars else 0):
        a = TAU * (i / 3 + pose.stars * .13)
        star(e, (f.o[0] + 7 * math.cos(a), f.o[1] + 7 * math.sin(a), f.o[2] + top + 5), i + int(pose.stars))
