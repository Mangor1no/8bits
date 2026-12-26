"""The Siren's animations, as poses of her skeleton: one set of poses drives all eight views.

Timed at 12 drawings a second: a breath and a build-up are drawn on twos, what strikes on ones. All that she does is music, or the sea's.
She sways as she hums, draws breath before she sings (her hair is drawn in to her), and with the first note her hair flies out round her and
her throat lights up. She conducts with the white flag: up, then the stroke, past its mark and back. Her tail comes up high before it slaps the
water. She goes into the water head first, her tail last, and bursts out of it with the spray, over the top of her leap, back onto the
rock. Hair, fin and flag come after her by a drawing or two. A strike lands on the drawing in its middle.

Plan before drawing: `python3 -m handdrawn.siren --plan` draws every action as its shapes and the paths they travel.
"""
import math

from .skeleton import FLAG, REST, SEAT, TAIL, Pose, mix

FPS = 12
TAU = math.tau


def tailed(**kw):
    """Her tail, some of its points moved: {number: (f, r, z)}."""
    return [kw.get(f'p{i}', q) for i, q in enumerate(TAIL)]


def moved(by, end=2):
    """Her tail, from its point `end` on, moved by so much, the more the further along."""
    n = len(TAIL) - 1
    return [tuple(a + b * max(0, i - end + 1) / (n - end + 1) for a, b in zip(q, by)) for i, q in enumerate(TAIL)]


def idle(i):
    """She hums: she sways, her breath quick in and slow out, her hair, her fin and the flag riding on the water that isn't there. She blinks once."""
    s = math.sin(TAU * i / 8)
    return dict(flow=i / 8, breath=(0, 1, 1, 1, 0, 0, 0, 0)[i], lean=(1, 1.1 * s), roll=0, cock=-3 * math.sin(TAU * (i - 1) / 8), eye='shut' if i == 5 else 'half', nod=(0, -2, -3, -2, 0, 2, 3, 2)[i])


WIDE_R, WIDE_L = (6, 17.4, 15.5), (5.5, -17, 15)                                 # her arms, as wide as she sings
OPEN = [dict(lean=(2.4, 0), nod=9, rh=(8, 8.6, 6), lh=(9.4, -12, 8), eye='half', mouth='hum', fan=.02, wave=.8, sway=.8),
        dict(lean=(4, 0), nod=17, lift=-1.6, rh=(7, 5.6, 9), lh=(10, -9.8, 9.6), eye='shut', mouth='hum', fan=-.05, float_=.7, wave=.5, sway=.5, spread=.8, staff=(8, 6)),
        dict(lean=(0, 0), nod=-3, lift=.8, rh=(5, 7.4, 13), lh=(8, -12.6, 11.6), eye='shut', mouth='gasp', fan=.1, float_=.8, wave=.5, breath=1, voice=.4, staff=(0, -4)),
        dict(lean=(-2.4, 0), nod=-9, lift=1.8, rh=(3.6, 9.8, 15), lh=(6, -14, 13), eye='half', mouth='gasp', fan=.2, float_=.9, wave=.6, breath=2, voice=.6, staff=(-8, -8))]


def sing_windup(i):
    """She draws breath: down and in, everything of hers drawn to her, then up, and back."""
    return dict(OPEN[i], flow=.1 + i / 8)


def sing(i):
    """The song itself: her arms open, her head back, her hair out round her like a crown, and it beats with the notes."""
    s, c = math.sin(TAU * i / 8), math.cos(TAU * i / 8)
    beat = (1, .7, .3, 0, .9, .6, .3, 0)[i]
    first = i == 0
    return dict(flow=.6 + i / 8, lean=(-2.6 - .5 * c, 1.4 * s), nod=-13 + 2.4 * s, cock=4 * s, lift=1.4 + .8 * beat, breath=1 + (beat > .5), eye='shut' if i in (1, 2, 5, 6) else 'half', mouth='loud' if beat > .5 else 'sing',
                rh=(WIDE_R[0] + 1.4 * s, WIDE_R[1] + .8 * beat, WIDE_R[2] + 2.4 * beat), lh=(WIDE_L[0] - 1.4 * s, WIDE_L[1] - .8 * beat, WIDE_L[2] + 2 * beat - 1),
                rp='open', voice=.7 + .3 * beat, fan=(1.08 if first else .86) + .12 * beat, wave=.55, sway=1.6, spread=1 + .12 * beat, staff=(-10 - 4 * s, -14 - 3 * beat), wind=.3 * beat)


# she conducts: the flag goes up (the note before), and down (the note), past its mark, and back
STROKE = [dict(lh=(6, -14.6, 15), staff=(-16, -22), lean=(-1, -1), nod=-5, rh=(7, 11, 9), rp='open', eye='open', mouth='gasp', fan=.28, voice=.5, lift=.8),
          dict(lh=(4.6, -14, 20), staff=(-26, -30), lean=(-2.4, -1.6), nod=-9, rh=(5.6, 13.4, 13), rp='open', eye='open', mouth='sing', fan=.42, voice=.8, lift=1.8, breath=1),
          dict(lh=(13, -11.6, 14), staff=(44, -8), lean=(3, .6), nod=6, rh=(8, 13, 9), rp='open', eye='glare', mouth='loud', fan=.5, voice=1, smears=1),
          dict(lh=(14.4, -9.8, 7), staff=(70, 4), lean=(4.6, 1.2), nod=10, rh=(8, 11, 5.6), rp='open', eye='glare', mouth='loud', fan=.44, voice=1),
          dict(lh=(13, -10.8, 8.4), staff=(52, 0), lean=(3, .8), nod=5, rh=(7.6, 10.6, 5), rp='rest', eye='half', mouth='sing', fan=.28, voice=.7),
          dict(lh=(10.4, -12.4, 9.4), staff=(18, -2), lean=(1.8, .2), nod=1, rh=REST, eye='half', mouth='hum', fan=.12, voice=.3)]


def beat(i):
    kw = dict(STROKE[i], flow=.15 + i / 8, late=1.6, wind=(.2, .3, 1, .8, .5, .2)[i])
    if kw.pop('smears', 0):
        kw['smears'] = [('flag', 11, 'YXW')]
    return kw


# the last stroke of a refrain is no note: she takes the flag in both hands, and swings it round her, low over the water, from her left to her right
def swung(way, up, hand, butt=6.4, **kw):
    """The flag points so far to her right of ahead of her, and so far up; hand: where her left hand has it, her right one is at its lower end."""
    a, b = math.radians(way), math.radians(up)
    w = math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)
    return dict(lh=hand, points=w, rh=tuple(p - butt * q for p, q in zip(hand, w)), rp='fist', lk=(-.3, -.8, -.5), rk=(-.2, .8, -.6), grip=6, streams=(math.sin(a), -math.cos(a), .16)) | kw


def held(way, up, hand):
    return hand, swung(way, up, hand)['points']


BACK_THERE, OUT_THERE = (-138, 24, (-2.4, -14.2, 15)), (-60, -6, (9, -11.6, 11.6))
HANGS = -.15, -.25, -1                                                          # as long as it is still, its cloth hangs


def above(way, up, hand):
    """Where her head and her hair would hide the flag behind her, she holds it up over them."""
    q = swung(way, up, hand)
    return {v: dict(lh=q['lh'], rh=q['rh'], points=q['points'], streams=s) for v, s in (('side', (-.9, -.2, .12)), ('down-side', (.1, -.95, .12)))}


TAKES = [swung(-84, 50, (6, -13.6, 11.4), twist=-10, lean=(1, -1), nod=2, eye='open', mouth='hum', fan=.06, streams=(.2, -1, -.3), seen=above(-84, 68, (5, -13, 13.4))),
         swung(-116, 34, (1.4, -14.4, 14), twist=-26, lean=(-2.4, -2.4), nod=-1, look=14, eye='glare', mouth='grit', lift=.8, fan=.2, wind=.2, streams=HANGS, seen=above(-110, 72, (1, -13, 18))),
         swung(*BACK_THERE, twist=-36, lean=(-4.4, -3.4), nod=2, look=26, eye='glare', mouth='grit', lift=-.8, fan=.3, wind=.3, streams=HANGS, seen=above(-130, 74, (-1, -12.4, 20.4))),
         swung(-143, 26, (-3, -14, 15.4), twist=-39, lean=(-5, -3.8), nod=3, look=28, eye='glare', mouth='grit', lift=-1.4, fan=.34, wind=.35, streams=HANGS, seen=above(-140, 71, (-1.6, -12.4, 20.8)))]
SWEEPS = [swung(*OUT_THERE, twist=-16, lean=(1.4, -2), nod=6, look=8, eye='glare', mouth='grit', fan=.4, wind=1, sweep=[held(*BACK_THERE)]),
          swung(30, -17, (13.6, 1.6, 8.4), twist=16, lean=(5, .6), nod=13, eye='glare', mouth='loud', fan=.5, wind=1, voice=.6, sweep=[held(*BACK_THERE), held(*OUT_THERE)]),
          swung(96, 4, (8.4, 8.6, 11.6), twist=34, lean=(3, 3.4), nod=9, look=-14, eye='glare', mouth='loud', fan=.44, wind=.8, voice=.4, sweep=[held(-10, -14, (13, -5, 9)), held(30, -17, (13.6, 1.6, 8.4))]),
          swung(110, 26, (5.4, 8.4, 13.4), twist=37, lean=(1.4, 4), nod=6, look=-18, eye='glare', mouth='grit', fan=.3, wind=.5),
          swung(38, 28, (11.8, -2, 10), twist=12, lean=(2, 1), nod=3, look=-6, eye='half', mouth='gasp', fan=.16, wind=.2, streams=(-.2, 1, .1)),
          dict(lh=(11, -10.6, 9.6), staff=(16, 6), lean=(1.8, .2), nod=1, rh=REST, eye='half', mouth='hum', fan=.08)]


def sweep_windup(i):
    return dict(TAKES[i], flow=.1 + i / 9, late=1.8)


def sweep(i):
    return dict(SWEEPS[i], flow=.5 + i / 8, late=1.5, sway=(1, 1.6, 1.8, 1.5, 1.2, 1)[i], drops=[((27 + 5 * k, -14 + 11 * k, 6 + 5 * (k % 2)), 1 + k % 3) for k in range(4)] if i in (1, 2) else ())


# the slap: her tail comes out of the water, over her head, and down on it
HIGH = [(0, 0, .6), (9, .6, 2.4), (18, 2, 4), (25, 4, 11), (25.6, 5.6, 20), (20.6, 6, 28)]
RISING = [(0, 0, .6), (9.4, .6, 2), (18, 2.4, -.4), (25.6, 6.4, -3), (31, 11, 1), (32, 14, 8.6)]
LAID = [(0, 0, .6), (9, .4, 1), (17, 1.6, -4), (24, 3.4, -12.6), (32, 5.6, -18), (40.6, 6.4, -20)]
LIFTED = {'down': 108, 'down-side': 98, 'side': 118, 'up-side': 100, 'up': 74, 'up-side-left': 78, 'side-left': 62, 'down-side-left': 84}
UPRIGHT = {'down': 82, 'down-side': 110, 'side': 124, 'up-side': 118, 'up': 96, 'up-side-left': 64, 'side-left': 56, 'down-side-left': 70}
FLAT = {'down': -84, 'down-side': -30, 'side': -4, 'up-side': 26, 'up': 82, 'up-side-left': 154, 'side-left': 184, 'down-side-left': 210}
WHIP = [(23, 6, 32), (34, 6.4, 24), (40, 6.4, 8), (40, 6, -8)]
SWING = [dict(tail=moved((3, 2, 3)), lean=(-1, 1), nod=3, eye='half', spread=.8, sway=.5),
         dict(tail=RISING, fin=LIFTED, lean=(-3.4, 1), nod=-1, eye='open', mouth='gasp', rh=(-3, 10.6, 3), sway=.6, spread=.86),
         dict(tail=HIGH, fin=UPRIGHT, lean=(-5.4, .6), nod=3, eye='glare', mouth='grit', rh=(-6, 10.4, 2.6), sway=.3, spread=1.04, lift=-.6),
         dict(tail=[mix(a, b, .12) for a, b in zip(HIGH, [(0, 0, 0), (8, 0, 2), (15, 1, 6), (20, 2, 15), (18, 3, 26), (11, 3, 34)])], fin=UPRIGHT, lean=(-6.4, .4), nod=5, eye='glare', mouth='grit', rh=(-6.4, 10.4, 2.4), sway=.2, spread=1.12, lift=-1)]


def beside(tail, by=17):
    """From the front her raised tail would hide her: there it goes up beside her."""
    n = len(tail) - 1
    return [(f, r + by * min(1, i / (n - 1)), z) for i, (f, r, z) in enumerate(tail)]


def slap_windup(i):
    """Her fin comes out of the water and goes up, and up, and hangs there."""
    return dict(SWING[i], seen={'down': dict(tail=beside(SWING[i]['tail'], (0, 8, 17, 18)[i]))}, flow=.1 + i / 10, drops=[((26 - 2 * k, 5 + 5 * (k % 2), 14 + 6 * i - 5 * k), 1 + k % 2) for k in range(3)] if i > 1 else ())


def slap(i):
    """Down it comes, in one drawing; the water jumps; it bounces, and slides back in."""
    down = [mix(a, b, .5) for a, b in zip(HIGH, LAID)]
    halfway = {k: (UPRIGHT[k] + FLAT[k]) / 2 for k in FLAT}
    return dict([dict(tail=down, fin=halfway, lean=(1, .4), nod=8, eye='glare', mouth='grit', rh=(-4, 10.4, 3), spread=.8, smears=1),
                 dict(tail=LAID, fin=FLAT, lean=(5.4, 0), nod=12, eye='glare', mouth='loud', rh=(3, 11.4, 2.6), spread=1.3, voice=.5),
                 dict(tail=[(f, r, z + (0, 0, .6, 1.4, 2.2, 3.4)[k]) for k, (f, r, z) in enumerate(LAID)], fin=FLAT, lean=(6, 0), nod=12, eye='glare', mouth='loud', rh=(4, 11, 2.6), spread=1.22, voice=.5),
                 dict(tail=[(f, r, z + (0, 0, .4, .6, .4, 0)[k]) for k, (f, r, z) in enumerate(LAID)], fin=FLAT, lean=(4.4, 0), nod=8, eye='half', mouth='grit', rh=(5, 10.4, 3), spread=1.1),
                 dict(tail=[mix(a, b, .5) for a, b in zip(LAID, TAIL)], fin={k: mix(FLAT[k], (Pose().fin)[k], .5) if k not in ('down', 'up-side-left', 'side-left') else {'down': 200, 'up-side-left': 60, 'side-left': 165}[k] for k in FLAT},
                      lean=(2.4, 0), nod=4, eye='half', rh=(6, 10, 3.2), spread=.95),
                 dict(tail=moved((1.4, -1, .6)), lean=(1.4, 0), nod=1, eye='half', spread=1)][i], flow=.5 + i / 8, late=1.8,
                **(dict(smears=[(WHIP, 11, 'uvw')], seen={'down': dict(tail=beside(down, 13), smears=[([(f, r + 13 - 4 * k, z) for k, (f, r, z) in enumerate(WHIP)], 11, 'uvw')])}) if i == 0 else {}))


# into the water: she leans out over the edge, goes over, and only her fin stands there a moment
UNDER = ('hair', 'hair behind', 'right lock', 'left lock', 'head', 'ears', 'face', 'right arm', 'left arm', 'right hand', 'left hand', 'staff', 'cloth')


def dive(i):
    """She lets herself fall forward off the rock, arms ahead of her; her tail comes after her in an arc."""
    lie = [(0, 0, -.4), (-8.6, .4, 1.6), (-17.6, 1, 3), (-26, 1.6, 2), (-33, 2, -1.6), (-39, 2.4, -7)]
    return [dict(lean=(5, 0), nod=10, lift=-1.4, rh=(11, 5, 4), lh=(12, -6.6, 6), rp='flat', rw=None, eye='open', fan=.1, late=1.4, tail=moved((-4, -2, 1)), staff=(30, 0)),
            dict(at=(7, 0, SEAT + 4), pitch=48, lean=(3, 0), nod=-20, rh=(7, 4, 25), lh=(8, -5.4, 24), rp='flat', eye='open', mouth='gasp', late=1.2, tail=[mix(a, b, .62) for a, b in zip(TAIL, lie)],
                 fin={k: 220 if k in ('side', 'down-side') else -40 if k in ('side-left', 'up-side-left') else 250 for k in FLAT}, staff=(60, 0)),
            dict(at=(17, 0, SEAT + 1), pitch=106, lean=(0, 0), nod=-10, rh=(3, 3.4, 33), lh=(3, -4, 32), rp='flat', eye='open', mouth='gasp', late=1, tail=lie,
                 fin={'down': 100, 'down-side': 130, 'side': 150, 'up-side': 200, 'up': 260, 'up-side-left': -20, 'side-left': 30, 'down-side-left': 50}, staff=(84, 0), cut=(24, 0)),
            dict(at=(25, 0, 3), pitch=158, lean=(0, 0), nod=0, rh=(2, 3, 33), lh=(2, -4, 32), rp='flat', eye='shut', late=.8, tail=[(0, 0, -.4), (-1.6, .4, -9), (-1.8, 1, -18), (-1, 1.6, -26), (1.6, 2, -33), (4.6, 2.4, -39)],
                 fin={k: 100 if k in ('side', 'down-side', 'up-side') else 80 for k in FLAT}, staff=(86, 0), cut=(25, 0), gone=UNDER),
            dict(at=(27, 0, -16), pitch=172, late=.6, tail=[(0, 0, -.4), (-.6, .4, -9), (-.6, 1, -18), (0, 1.6, -26), (1, 2, -33), (2, 2.4, -39)], fin={k: 92 if k in ('side', 'down-side', 'up-side') else 88 for k in FLAT},
                 cut=(27, 0), spread=1.16, gone=UNDER),
            dict(at=(28, 0, -29), pitch=176, late=.4, tail=[(0, 0, -.4), (0, .4, -9), (0, 1, -18), (0, 1.6, -26), (.4, 2, -33), (.8, 2.4, -39)], fin={k: 96 if k in ('side', 'down-side', 'up-side') else 84 for k in FLAT},
                 cut=(28, 0), spread=.86, gone=UNDER)][i] | dict(flow=.3 + i / 8)


# and out of it: straight up with the flag held high, over the top, and down onto the rock that rises under her
STRAIGHT = [(0, 0, .6), (-1, 0, -8), (-2.4, .4, -17), (-4, 1, -25), (-5.4, 1.4, -32), (-6.6, 1.8, -38)]
BENT = [(0, 0, .6), (4, 0, -6), (5.6, 1, -14.6), (3, 3, -22), (-2, 5, -27.6), (-8, 7, -30)]


def leap(i):
    return [dict(at=(0, 0, 9), pitch=-6, nod=-12, rh=(1, 9.4, 34), lh=(1, -9.4, 34), rp='flat', rw=84, eye='open', mouth='loud', voice=1, tail=STRAIGHT, cut=(0, 0), float_=.35, late=2, staff=(0, -8), fan=0, wave=.5),
            dict(at=(0, 0, 33), pitch=-8, nod=-14, lift=1.6, rh=(0, 12, 33), lh=(1, -11, 33), rp='open', eye='open', mouth='loud', voice=1, tail=STRAIGHT, fin={k: 262 for k in FLAT}, cut=(0, 0), float_=.3, late=2.4, staff=(0, -10), wave=.5, smears=1),
            dict(at=(0, 0, 43), pitch=-2, nod=-8, lift=1.6, rh=(1, 17, 28), lh=(2, -14.6, 29), rp='open', eye='open', mouth='loud', voice=1, tail=BENT, fin={k: 240 if k in ('down', 'down-side', 'side', 'down-side-left') else -60 for k in FLAT}, float_=.7, late=2, staff=(-6, -20), wave=.8),
            dict(at=(0, 0, 41), pitch=7, nod=4, rh=(4, 16, 18), lh=(5, -14.6, 21), rp='open', eye='glare', mouth='sing', voice=.7, tail=[mix(a, b, .5) for a, b in zip(BENT, TAIL)], fin={k: 205 if k in ('down', 'down-side', 'side', 'down-side-left') else -20 for k in FLAT},
                 float_=1, fan=.5, late=1.6, staff=(-8, -24), wave=.8),
            dict(at=(0, 0, 29), pitch=6, nod=8, rh=(4, 15, 13), lh=(6, -15, 16), rp='open', eye='glare', mouth='grit', tail=[mix(a, b, .8) for a, b in zip(BENT, TAIL)], float_=1, fan=.85, late=1.6, staff=(-8, -20), spread=1.1),
            dict(lift=-2.6, lean=(3.4, 0), nod=13, rh=(5.6, 12, 2.4), lh=(9.4, -14, 7), rp='flat', eye='glare', mouth='grit', fan=.5, tail=moved((2, 1, -1.4)), spread=1.24, sway=1.4, late=1.4, wind=.7),
            dict(lift=1.4, lean=(0, 0), nod=-5, rh=(6, 11, 5), lh=(8, -13.6, 11), eye='half', mouth='sing', fan=.24, voice=.4, tail=moved((-1, 0, 1)), spread=.94, late=1.6, staff=(-4, -6)),
            dict(lift=.2, lean=(1.2, 0), nod=1, eye='half', fan=.06)][i] | dict(flow=.55 + i / 8) | (
        {'smears': [([(-4, 0, -44), (-3, 0, -30), (-1, 0, -14)], 16, 'vwx')]} if i == 1 else {})


def daze(i):
    """Out of breath: her hair has come down, wet, the flag hangs, her hand is at her throat; she gasps, and sways."""
    s = math.sin(TAU * i / 8)
    puff = (0, 1, 1, 0, 0, 1, 1, 0)[i]
    return dict(flow=i / 8, float_=.06, fan=0, wave=.6, droop=1, lean=(3.6 + .8 * puff, 1.4 * s), nod=13 - 5 * puff, cock=5 * s, lift=-1.6 + .8 * puff, breath=puff, rh=(6.2, 1.6, 15.6 + .4 * puff), rp='rest', rk=(-.1, .7, -1),
                lh=(9.4, -12.6, 5.4 - .4 * puff), staff=(24, -6), eye='daze', mouth='gasp' if puff else 'hum', sway=.5, spread=.78, drops=[((8, -6 + 9 * (i % 3), 16 - 6 * (i % 4)), 1 + i % 2)])


def fall(i):
    """The last note cracks: she is thrown back, hangs there, folds up, and slides off the rock into the shallows, round her flag."""
    limp = dict(float_=.3, droop=1, wave=.4, sway=.3)
    down = [(0, 0, .6), (9, 2, 1), (17, 5, -.4), (23, 11, -1.6), (22, 20, -2), (15, 27, -2)]
    side = {'down': 176, 'down-side': 182, 'side': 196, 'up-side': 8, 'up': 6, 'up-side-left': 8, 'side-left': 158, 'down-side-left': 172}
    held = dict(rh=(10, -5.4, 11.4), lh=(10, -7.4, 6.6), rp='fist', staff=(2, -6), droop=.92, hugs=1)                       # (both her hands are on the flag)
    return [dict(lean=(-6, 1.4), nod=-24, lift=2, rh=(2, 16.6, 17), lh=(1, -16, 18), rp='open', eye='wide', mouth='loud', voice=1, fan=1.1, spread=1.2, staff=(-24, -30), late=1.2, wind=1),
            dict(lean=(-7.4, 1), nod=-28, lift=2.4, rh=(0, 17, 20), lh=(0, -16.4, 20), rp='open', eye='wide', mouth='gasp', voice=.5, fan=.8, float_=.8, spread=1.1, staff=(-30, -30), late=2),
            dict(lean=(0, 1), nod=6, lift=-1, rh=(6, 9, 13), lh=(8, -10, 13), rp='rest', eye='shut', mouth='gasp', fan=.2, staff=(0, 0), **limp),
            dict(at=(6, 1, SEAT - 1.4), lean=(6.4, 2.4), nod=26, lift=-3, eye='shut', mouth='hum', tail=moved((3, 3, .6)), late=2.6, **(limp | held)),
            dict(at=(15, 3, 11), lean=(5.4, 3), nod=22, lift=-2.6, roll=6, eye='shut', mouth='gasp', tail=[mix(a, b, .6) for a, b in zip(TAIL, down)], fin=side, late=2.6, **(limp | held)),
            dict(at=(19, 4, 3.2), lean=(9, 4), nod=34, lift=-4.4, roll=8, eye='shut', mouth='hum', tail=down, fin=side, late=2.2, spread=1.16, **(limp | held)),
            dict(at=(19, 4, 3.8), lean=(6.6, 3.4), nod=26, lift=-2.6, roll=5, eye='shut', mouth='hum', tail=down, fin=side, late=1.8, **(limp | held)),
            dict(at=(19, 4, 3.4), lean=(7.8, 3.8), nod=30, lift=-3.4, roll=6, eye='shut', mouth='hum', tail=down, fin=side, late=1.4, spread=.9, **(limp | held))][i] | dict(flow=.2 + i / 10)


# what each action does, how many drawings it has, how many beats each is held, whether it goes round, and what comes before its first drawing
ACTIONS = {'idle': (idle, 8, 2, True, None), 'sing_windup': (sing_windup, 4, 2, False, ('idle', 0)), 'sing': (sing, 8, 1, True, ('sing_windup', 3)), 'beat': (beat, 6, 1, False, ('idle', 0)),
           'sweep_windup': (sweep_windup, 4, 2, False, ('idle', 0)), 'sweep': (sweep, 6, 1, False, ('sweep_windup', 3)),
           'slap_windup': (slap_windup, 4, 2, False, ('idle', 0)), 'slap': (slap, 6, 1, False, ('slap_windup', 3)), 'dive': (dive, 6, 1, False, ('idle', 0)), 'leap': (leap, 8, 1, False, None),
           'daze': (daze, 8, 2, True, None), 'death': (fall, 8, 1, False, ('daze', 0))}
_all = {}


def poses(action):
    if action not in _all:
        of, n, _, loop, start = ACTIONS[action]
        ps = [Pose(**of(i)) for i in range(n)]
        for i, p in enumerate(ps):
            if loop:
                p.before = tuple(ps[(i - k) % n] for k in range(1, 5))
            else:
                came = [ps[i - k] for k in range(1, i + 1)]
                if start:
                    q = poses(start[0])[start[1]]
                    came += [q, *q.before]
                p.before = tuple((came + [came[-1] if came else p] * 4)[:4])
        _all[action] = ps
    return _all[action]
