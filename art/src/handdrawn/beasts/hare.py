"""The dusk hare: as pink as the sky was on the evening when the light went out. It sits up on its haunches with its ears in the air, a pair of little antlers between them; it never walks, it only hops, and what it
strikes with is behind it."""
from .drawing import BONE, COAT, DARKS, PALE, Build, clamp, dabs, ear, embers, fur, hose, limb, mass, math, nape, ramp, skull, sprout, trunk
from .poses import MS, _with, breath, chain, ends, hurt, standing

PAL = {**ramp('abcdef', '#2E1C3C', '#4C2F5C', '#774D82', '#A673A4', '#CC9ABF', '#EFCBDB'), **ramp('klmnp', '#5E4870', '#8E7798', '#C3ABC4', '#EBDBE8', '#FFF6FA'), **ramp('qrstu', '#6E2C52', '#A84A72', '#DA7E94', '#F4B0B4', '#FFD8D0'),
       **ramp('wxyz', '#24162F', '#3A2348', '#573A66', '#7C5A88'), **ramp('1234', '#1F3A30', '#2F6A3E', '#58A04A', '#A8D468'), **ramp('FGHI', '#6A5660', '#A8937E', '#DDCBA8', '#FFF6DC')}
BUILD = Build(high=6.2, half=5.6, fore=(3.2, 1.9, -1.2, 3.0, 3.1), hind=(-2.6, 2.7, -.8, 3.4, 3.2), neck=(4.2, 1.4, 16, 2.4), stand=((3.2, 1.9), (-1.0, 3.3)), ankle=.7)
TRUNK = ((-6.6, .7, .7, .7), (-5.9, 2.8, 3.0, 3.0), (-4.0, 4.6, 4.2, 4.6), (-1.4, 4.9, 4.2, 4.7), (1.2, 4.1, 3.7, 3.8), (3.4, 3.3, 3.1, 3.1), (5.0, 2.3, 2.3, 2.3), (5.8, .6, .6, .6))
HEAD = ((-3.2, 1.6, 1.4, 1.8), (-2.4, 3.1, 2.6, 3.2), (-.4, 3.7, 3.0, 3.8), (1.8, 3.2, 2.7, 3.3), (3.4, 2.1, 2.2, 2.4), (4.6, 1.2, 1.7, 1.7), (5.2, .4, .8, .8))
SPEED = 52
THINGS = ('sprout',)
# (Its ears are up, or they lie along its back: half way between the two they were sticks that stood out behind its head. "Bug here.")
SIT = standing(BUILD, lean=-34, nod=6, feet=((.4, 0, 0, 0), (-.6, 0, 0, 0), (.2, 0, 0, 0), (.9, 0, 0, 0)))


def hide(s):
    return PALE(s, .3) if s.p[0] < -2.2 and s.t < 5 else COAT(s, fur(s) - (.3 if s.p[0] > 4.0 else .22 if s.t < 1.5 and s.p[0] < 2.4 else .04))


def antlers(e, pose):
    for side in (1, -1):
        root, fork, tip, tine = (e.head(a, side * b, c) for a, b, c in ((.8, 1.2, 3.2), (.9, 2.2, 6.0), (.2, 3.0, 9.0), (2.4, 3.4, 7.6)))
        e.lay('antlers', hose(e, [root, fork, tip], [.75, .7, .3], e.head.f, e.head_snap, n=8), lambda s: BONE(s, .35))
        e.lay('antlers', hose(e, [fork, tine], [.6, .3], e.head.f, e.head_snap, n=8), lambda s: BONE(s, .35))


def draw(e, pose):
    if pose.melt > 1:
        if pose.grown:
            sprout(e, pose, GROWS[int(pose.grown) - 1])
        return
    trunk(e, pose, TRUNK, hide)
    for side in (1, -1):
        mass(e, pose, (-2.8, side * 2.5, -.7), (3.5, 2.5, 3.7), lambda s: COAT(s, .16 + .6 * fur(s)))
    nape(e, pose, ((3.4, 3.0), (3.0, 2.7), (2.7, 2.6)), lambda s: PALE(s, .2) if s.p[0] > .35 else COAT(s, -.04), back=1.6)
    for n in range(4):
        limb(e, pose, n, (1.9, 1.35, 1.0) if n < 2 else (2.9, 1.7, 1.1), lambda s: COAT(s, .5 * fur(s)), lambda s: PALE(s, .05), shoe=(1.7, 1.15, 1.1) if n < 2 else (3.3, 1.25, 1.2))
    b = pose.body()
    e.lay('scut', __import__('handdrawn.beasts.drawing', fromlist=['ball']).ball(e, pose.place(-6.7, 0, 1.6), 1.9, e.body_snap, n=12), lambda s: PALE(s, .45))
    skull(e, pose, HEAD, lambda s: PALE(s, .15) if s.p[0] < -1.0 and s.t > -.6 or s.t > 4.3 else COAT(s, .04))
    for side in (1, -1):
        ear(e, pose, side, (-1.5, 1.7, 2.7), (-.30, .26, 1), 9.6, 1.75, lambda s: 'bx'[s.light < .2] if s.t > .78 else 'srq'[(s.light < .6) + (s.light < .0)] if s.p[0] > .1 else COAT(s, .0), flat=(.3, .42), bend=(-1.2 * (1 - pose.ears), .5, 0))
    antlers(e, pose)
    dabs(e, e.head(5.2, 0, -.1), ('q',), 'head')
    embers(e, pose, at=(2.0, 3.1, .9), quarter=.2)


GROWS = (('.....', '.....', '..3..', '..2..'),
         ('.....', '.3.3.', '.424.', '..2..'),
         ('..t..', '.tut.', '.3s3.', '43.34', '.424.', '..2..'))


def feet(fore, hind, split=.8):
    """Two and two, one of each pair a little ahead: (ahead, up, toes up)."""
    return tuple((p[0] + s * split, 0, max(0.0, p[1]), p[2]) for p, s in ((fore, 1), (fore, -1), (hind, -1), (hind, 1)))


def idle_():
    """Its nose goes, an ear turns to whatever it hears, then the other."""
    return breath(SIT, 6, .6, nod=[6, 8, 5, 9, 6, 7], look=[0, 0, 12, 12, -6, 0], flick=[0, 0, .28, .15, -.28, -.1])


def hops():
    """One hop: it pushes off (1), stretches in the air (2), its forefeet land (1), its hind feet swing past them (1), and it is a ball again (1)."""
    s = _with(SIT, feet=None)
    return chain([
        _with(s, at=(.6, 0, 2.2), lean=-30, long=2.4, nod=-4, ears=.2, feet=feet((3.4, 4.4, 10), (-5.4, .2, -44)), flow=0, wind=(-.6, 0, -.3)),
        _with(s, at=(.8, 0, 5.6), lean=-10, long=3.2, nod=0, ears=1, feet=feet((5.6, 5.4, 16), (-6.4, 5.6, -50)), flow=.16, wind=(-1, 0, 0)),
        _with(s, at=(.6, 0, 5.0), lean=10, long=1.6, nod=6, ears=.95, feet=feet((5.0, 3.0, 4), (-3.0, 7.0, -40)), flow=.33, wind=(-.8, 0, .5)),
        _with(s, at=(.2, 0, 1.2), lean=22, bend=1.6, nod=10, ears=.25, feet=feet((2.6, 0, 0), (1.0, 5.0, 0)), flow=.5, wind=(-.5, 0, .6)),
        _with(s, at=(-.2, 0, .2), lean=-8, bend=2.2, long=-1.6, nod=10, ears=.1, feet=feet((-1.6, 1.0, -20), (3.0, .2, 8)), flow=.66, wind=(0, 0, .3)),
        _with(s, at=(-.2, 0, -.5), lean=-26, bend=.8, nod=8, ears=.2, feet=feet((.6, .4, 0), (1.2, 0, 0)), flow=.83)], loop=True)


def leaps():
    """Hop Hop Hop: it flattens itself and its hind part goes from side to side (2); off (1), over (2), and down on all four (1), and up into the next (1)."""
    s = SIT
    flat = dict(lean=-6, neck=-20, nod=14, ears=.9, eyes='wide')
    return [
        _with(s, at=(-.8, .3, -1.6), tilt=5, feet=feet((1.2, 0, 0), (.8, 0, 0)), flow=.1, **flat),
        _with(s, at=(-1.4, -.4, -2.0), tilt=-6, feet=feet((1.0, 0, 0), (.6, 0, 0)), flow=.3, **flat),
        _with(s, at=(1.0, 0, 1.0), lean=-36, long=3.4, nod=-10, ears=1, eyes='wide', feet=feet((4.2, 5.0, 20), (-6.4, .6, -50)), flow=.4, wind=(-1.2, 0, -.4)),
        _with(s, at=(.8, 0, 2.0), lean=-12, long=3.0, nod=-2, ears=1, eyes='wide', feet=feet((6.0, 5.6, 20), (-6.8, 5.8, -54)), flow=.55, wind=(-1.1, 0, 0)),
        _with(s, at=(.4, 0, 1.6), lean=16, bend=1.0, nod=8, ears=.95, eyes='wide', feet=feet((4.6, 2.4, 4), (.6, 7.6, -10)), flow=.7, wind=(-.6, 0, .9)),
        _with(s, at=(0, 0, -1.8), lean=4, bend=1.6, long=-1.0, nod=18, ears=.1, eyes='low', feet=feet((2.4, 0, 0), (2.2, 0, 4), 1.4), flow=.85, wind=(0, 0, .8)),
        _with(s, at=(-.2, 0, -.8), lean=-20, nod=10, flow=.95, feet=feet((.8, 0, 0), (1.0, 0, 0)))]


def kicks():
    """It throws itself round on its forefeet (2) and gathers both hind legs under it, looking back at whom it means, both ears up (1: laid back they stood out sideways from a head that looks over its shoulder); out they go
    (1, a smear), and hang there (1); down (1), and round again (2)."""
    s = SIT
    return [
        _with(s, turn=70, at=(.4, 0, .6), lean=6, nod=10, look=-30, ears=.2, feet=feet((.4, 0, 0), (1.4, 1.8, -10))),
        _with(s, turn=150, at=(1.0, 0, .2), lean=16, nod=8, look=-50, ears=.1, eyes='wide', feet=feet((-.6, 0, 0), (2.6, .6, 0)), wind=(.3, .6, 0)),
        _with(s, turn=180, at=(-1.0, 0, -.8), lean=14, bend=2.6, long=-2.0, nod=4, look=-56, ears=.0, eyes='wide', feet=feet((-.4, 0, 0), (4.0, 1.2, 10)), flow=.3),
        _with(s, turn=180, at=(3.6, 0, 1.6), lean=30, long=3.6, bend=-1.2, nod=22, ears=.35, eyes='wide', feet=feet((-3.4, 0, 0), (-13.4, 7.4, -76), .2), flow=.5, wind=(1.4, 0, .4)),
        _with(s, turn=180, at=(3.2, 0, 2.2), lean=34, long=2.6, nod=26, ears=.45, eyes='wide', feet=feet((-3.2, 0, 0), (-12.0, 9.0, -80), 1.2), flow=.6, wind=(.4, 0, .8)),
        _with(s, turn=180, at=(1.4, 0, .2), lean=4, bend=1.4, nod=10, ears=.25, feet=feet((-1.2, 0, 0), (1.0, .6, 0)), flow=.75, wind=(0, 0, .6)),
        _with(s, turn=96, at=(.6, 0, .8), lean=-14, nod=8, look=-20, ears=.15, feet=feet((1.2, 2.2, 0), (.6, 0, 0)), flow=.85),
        _with(s, turn=24, at=(0, 0, -.2), lean=-28, nod=8, ears=.1, feet=feet((.8, .6, 0), (.4, 0, 0)), flow=.95)]


def actions():
    hop, kick = leaps(), kicks()
    return {
        'idle': (idle_(), 167), 'walk': (hops(), MS), 'hop_windup': (chain(hop[:2], SIT, loop=True), 110), 'hop': (chain(hop[2:], hop[1]), MS),
        'kick_windup': (chain(kick[:3], SIT), 120), 'kick': (chain(kick[3:], kick[2]), MS), 'hurt': (hurt(_with(SIT, lean=-20), ears=(1, 1, .1)), MS), 'death': (ends(_with(SIT, lean=0), GROWS, burns=(.18, .4, .58)), 110)}


HOP = dict(tell=420, wind='hop_windup', play='hop', does='leap', shape='disc', at='lio', r=18, air=290, up=26, short=6, dmg=14, push=8, fx='mob-pounce', shake=1, ms=430)
FIGHT = dict(name='Dusk hare', role='Runners', hp=420, game_hp=14, speed=SPEED, r=5, top=19, rest=[800, 1500], shade=[9, 7], glow=.4, moves=[
    dict(id='hop', name='Hop Hop Hop', far=130, near=40, every=[3200, 5200], beats=[HOP, dict(HOP, tell=190), dict(HOP, tell=190, at='lead', ms=640)],
         says=['it flattens itself; a red spot under Lio', 'it comes down on it: 14; and the next one is red already, and the one after', 'keep running: it lands where he was, and the third time where he is going']),
    dict(id='kick', name='Double Kick', far=30, near=0, every=[0, 0], beats=[dict(tell=420, wind='kick_windup', play='kick', does='strike', shape='fan', r=34, half=56, go=10, dmg=18, push=34, fx='mob-kick', shake=1, ms=560)],
         says=['it turns its back on him, and looks over its shoulder', 'both hind feet go out: 18, and it kicks him far away', 'any blow stops it'])],
    card=dict(where='Mossback Hills: the strips of corn, the carrot rows', group=3, look='It stayed out one evening too long, and something grew on its head that no hare should have. Ears as long as the rest of it, dark at the tips; they turn to whatever moves. In the morning its clover is still there.'))
