"""How the Archer moves: sideways to what he aims at, the bow in his left hand, his right one always on its way: to the string, past his ear, to the quiver at his hip, to the string again. In every view the arrow
lies the way it will fly in the picture, and the bow turns its whole curve to us, or from most sides one would see a stick. Poses as in poses.py; of a bow, `way` is where it is held out to and `edge` its upper limb."""
import copy
import math

from lib.plate import cross, unit

from .skeleton import DEPTH, LOWER, UPPER, VIEWS, Pose, heading, joint, shown

TAU = math.tau
OVER = 1.7                                          # how far over his left fist the arrow lies (gear.OVER)
EL = {'down': -26, 'down-side': -19.5, 'side': 0, 'up-side': 19.5, 'up': 36, 'up-side-left': 19.5, 'side-left': 0, 'down-side-left': -19.5}     # how far up he aims, so that it is the way it goes in the picture
add = lambda a, b, k=1.0: tuple(p + k * q for p, q in zip(a, b))


def angles(w):
    return math.degrees(math.atan2(w[1], w[0])), math.degrees(math.asin(max(-1, min(1, w[2]))))


def flat(name, deg):
    """The way that lies at deg in this view's picture (0: to the right, 90: up), in its whole length."""
    a, t = math.radians(VIEWS[name]), math.radians(deg)
    c, s, u = math.cos(a), math.sin(a), math.sin(t) / (1 + DEPTH * DEPTH)
    return angles(unit((c * math.cos(t) + DEPTH * s * u, s * math.cos(t) - DEPTH * c * u, u)))


def carry(at=(0, 0, 0), **views):
    """How he holds the bow when he doesn't shoot: name=(x, y, upper limb, belly[, d]): his left fist in the picture, from the middle of his hips on the ground, d further from us than he is; which way the upper limb
    points there, and which way the bow bends out."""
    out = {}
    for n, (x, y, limb, belly, *d) in views.items():
        name = n.replace('_', '-')
        a, d = math.radians(VIEWS[name]), d[0] if d else 0.0
        c, s = math.cos(a), math.sin(a)
        got = shown(name, x + at[0] * c + at[1] * s, y + at[2] + DEPTH * (at[0] * s - at[1] * c), d + at[0] * s - at[1] * c, limb, left=True)
        out[name] = dict(lh=got['lh'], way=flat(name, belly), edge=flat(name, limb))
    return out


def wrist(pose, side, palm):
    """Where his wrist is when the middle of his fist is there."""
    a, w, hint, k = pose.arm(side)[0], palm, pose.ground().way(*(side > 0 and pose.elbow or (-.8, side * .7, -.6))), pose.stretch if side < 0 else 1.0
    for _ in range(4):
        el = joint(a, w, k * UPPER, k * LOWER, hint)[0]
        w = add(palm, unit(add(palm, el, -1)), -.9)
    return w


def aimed(kw, pull=None, nock=(1.4, -.8, -2.2), hand=None, push=0.0, roll=0.0, views=None):
    """He aims, in every view the way the arrow will fly there. pull: how far behind the bow his right fist has the string; None: he has let go of it, and `hand` is where that fist is, from his collar (ahead, to his
    right, up), as nock is where it has the string. push: how far on the bow is; roll: how far its upper limb has tipped ahead in his hand. views: what a view has otherwise, of these too."""
    p = Pose(**kw, pull=True if pull else None, arrow='string' if pull else None)
    p.seen = {**p.seen}
    for name, yaw in VIEWS.items():
        own = dict((views or {}).get(name.replace('-', '_'), {}))
        el, far, at, to, more, tip = own.pop('el', EL[name]), own.pop('pull', pull or 10.0), own.pop('nock', nock), own.pop('hand', hand), own.pop('push', push), own.pop('roll', roll)
        q = copy.copy(p)
        vars(q).update(own)
        a = math.radians(yaw)
        eye, way = unit((-math.sin(a), math.cos(a), DEPTH)), heading(0, el)
        limb = heading(*flat(name, own.pop('limb'))) if 'limb' in own else unit((way[1] * eye[2] - way[2] * eye[1], way[2] * eye[0] - way[0] * eye[2], way[0] * eye[1] - way[1] * eye[0]))
        if limb[2] < -.05 or abs(limb[2]) <= .05 and limb[1] < 0:
            limb = tuple(-v for v in limb)
        k = sum(v * w for v, w in zip(limb, way))
        limb = unit(add(limb, way, -k))
        if 'cant' in own:                           # its upper limb leans towards us
            t = math.radians(own.pop('cant'))
            side = unit(cross(way, limb))
            side = side if sum(v * w for v, w in zip(side, eye)) > 0 else tuple(-v for v in side)
            limb = add(tuple(math.cos(t) * v for v in limb), side, math.sin(t))
        collar = q.chest()(.5, 0, 6.5)
        string = add(collar, at)
        grip = add(add(string, way, far + more), limb, -OVER)
        t = math.radians(tip)
        p.seen[name] = {**p.seen.get(name, {}), **own, 'lh': wrist(q, -1, grip), 'rh': wrist(q, 1, add(collar, to) if to else string),
                        'way': angles(add(tuple(math.cos(t) * v for v in way), limb, -math.sin(t))), 'edge': angles(add(tuple(math.cos(t) * v for v in limb), way, math.sin(t)))}
    return p


def reach(p):
    """How far each fist would have to be from its shoulder, in each view: his arms are 8.6 long."""
    out = {}
    for name in VIEWS:
        q = copy.copy(p)
        vars(q).update(p.seen.get(name, {}))
        out[name] = tuple(round(math.dist(q.arm(s)[0], q.rh if s > 0 else q.lh) / (q.stretch if s < 0 else 1), 1) for s in (1, -1))
    return out


def stand(up=0):
    """Half turned, the bow held out low at his left side, his right hand ready."""
    u = .7 * up
    return dict(at=(0, 0, -.6), lean=4, twist=26, look=-20, rh=(-3.4, 6.2, 8.8 + .5 * u), rf=(-2.2, 3.4, 0, 0, 34), lf=(2.4, -3.0, 0, 0, -8), pull=None,
                seen=carry((0, 0, -.6 + u), down=(9.6, 10.4, 56, -34, -3), down_side=(11.0, 9.8, 50, -40, 0), side=(10.6, 10.6, 42, -48, 5), up_side=(9.8, 14.6, 134, 44, 5), up=(-10.4, 12.0, 124, 214, 3),
                           up_side_left=(-10.8, 11.4, 124, 214, 0), side_left=(-10.4, 10.0, 132, 222, -3), down_side_left=(-7.8, 7.6, 132, 222, -7)))


def carried(s, bob):
    """He runs with the bow before him, his right arm swings."""
    return dict(lh=None, rh=(-.4 - 4.8 * s, 6.6, 10.2 + 1.0 * abs(s) + bob), pull=None,
                seen=carry((.6, .5 * s, bob), down=(11.8, 9.6, 44 + 6 * s, -46 + 6 * s, -4), down_side=(12.6, 9.2, 38 + 6 * s, -52 + 6 * s, 0), side=(12.8, 8.4, 22 + 6 * s, -68 + 6 * s, 5), up_side=(10.6, 15.6, 138 + 6 * s, 48 + 6 * s, 5),
                           up=(-9.8, 13.0, 118 + 6 * s, 208 + 6 * s, 4), up_side_left=(-11.4, 12.8, 126 + 6 * s, 216 + 6 * s, 0), side_left=(-12.6, 8.6, 156 + 6 * s, 246 + 6 * s, -3), down_side_left=(-10.8, 6.8, 154 + 6 * s, 244 + 6 * s, -7)))


def feet(k, wide=0.0):
    """He stands across: his left foot ahead, his right one behind and turned out."""
    return dict(lf=(3.0 + 2.4 * k + wide, -2.6, 0, 0, -6), rf=(-3.6 - 1.4 * k - wide, 2.8, 0, 0, 52))


# how far to his right the string is from his collar, in each view: before his chest where one sees that, before his throat where one sees his back
LINE = dict(down=3.4, down_side=4.0, side=4.6, up_side=5.4, up=10.2, up_side_left=-2.6, side_left=-1.4, down_side_left=.2)
TURNED = dict(down=.56, up=.7, up_side_left=.52, side_left=.76, down_side_left=.84)   # and how much less he turns his chest there
TOP = dict(side=70, side_left=110)                                          # from the side the upper limb leans ahead, clear of his face
ELBOW = dict(down=(-.2, 1, .35), down_side=(-.5, .8, .4), up=(-.4, .9, .2), up_side=(-.7, .6, .4))                                                     # his right elbow is high as he draws


def across(ahead, up, turn=0.0, k=1.0, limb=0, **more):
    """How each view shows him as he draws: turn: how far his chest is turned to his right; k: how much of it all; ahead, up: where the string is from his collar; limb: how far he cants the bow (seen from the side it is
    as high as he is, and he may be low on the ground). From behind he
    leans his head out of the way, and the arm that nobody sees there reaches as far as it has to."""
    out = {}
    for v, r in LINE.items():
        t = turn * TURNED.get(v, 1)
        far, off = (3.0 * (1 - k), 44 * (1 - k)) if v in TOP else (0, 0)                       # undrawn it is nearer, and from the side it stands clear of his face all the same
        if v == 'up':                               # from behind it stays on one side of his head
            r = r * max(k, .86) / k
        out[v] = dict(nock=(ahead + far, k * r + (1 - k) * -.4, up), twist=t, look=-.82 * t, elbow=ELBOW.get(v, (-.8, .4, .45)), **({'limb': TOP[v]} if v in TOP else {}))
        out[v].update({'up': dict(lean=-16 * k, stretch=1 + .5 * k, el=46), 'up_side': dict(lean=-10 * k), 'side': dict(stretch=1.22, cant=limb + off), 'side_left': dict(stretch=1.22, cant=limb + off)}.get(v, {}))
        out[v].update(more.get(v, {}))
    return out


def loose(kit):
    """The first arrow: he leans away from it, all of him between the string and the bow (2); it is gone (3), his hand flies on past his ear (4) to the feathers (5, 6), and the next one is on the string (7)."""
    g = dict(kit=kit)
    return [
        aimed(dict(**g, at=(-.2, 0, -1.0), lean=2, face='firm', **feet(.2)), pull=5.4, views=across(3.4, -3.8, 44, .4)),
        aimed(dict(**g, at=(-.8, 0, -1.4), tilt=4, face='firm', stretch=1.08, wind=(.1, 0, -.2), **feet(.6)), pull=7.6, views=across(3.4, -3.2, 70, .8)),
        aimed(dict(**g, at=(-1.2, 0, -1.8), tilt=11, face='firm', stretch=1.16, wind=(.2, 0, -.2), **feet(1)), pull=10.4, views=across(2.6, -2.8, 86)),
        aimed(dict(**g, at=(-.4, 0, -1.6), tilt=7, face='shout', stretch=1.16, wind=(-.7, .2, .2), flap=.9, **feet(1)), hand=(-6.0, 5.0, .6), push=1.6, roll=8, views=across(2.6, -2.8, 88, 1, 14)),
        aimed(dict(**g, at=(-1.4, 0, -1.8), tilt=10, face='grit', stretch=1.16, wind=(-.5, .4, .3), flap=.8, **feet(1)), hand=(-7.2, 5.4, .8), push=.2, roll=24, views=across(2.6, -2.8, 88)),
        aimed(dict(**g, at=(-1.0, 0, -1.4), tilt=5, face='firm', wind=(-.2, .2, -.1), flap=.3, **feet(.9)), hand=(-5.6, 5.2, 2.6), roll=30, views=across(2.4, -4.0, 66, .7)),
        aimed(dict(**g, at=(-.6, 0, -1.2), lean=3, face='firm', **feet(.6)), hand=(-3.4, 5.8, 3.4), roll=20, views=across(2.4, -5.2, 40, .4)),
        aimed(dict(**g, at=(-.2, 0, -1.0), lean=4, face='firm', **feet(.3)), pull=5.0, views=across(3.4, -4.8, 32, .3)),
    ]


def low(k):
    """Down on his bent left knee, his right leg stretched out behind him."""
    return dict(lf=(4.0 + 3.4 * k, -2.8, 0, 0, -8), rf=(-4.4 - 3.6 * k, 3.0, 0, -22 * k, 46))


def snap(kit):
    """The second one, quick and low: he drops into it, his weight on the knee before him."""
    g = dict(kit=kit)
    return [
        aimed(dict(**g, at=(.4, 0, -1.8), tilt=-4, face='firm', **low(.3)), pull=5.4, views=across(3.2, -4.4, 40, .4, 16)),
        aimed(dict(**g, at=(1.4, 0, -3.2), tilt=-9, face='firm', stretch=1.08, wind=(.2, 0, -.2), **low(.8)), pull=7.8, views=across(2.6, -4.0, 68, .8, 36)),
        aimed(dict(**g, at=(1.8, 0, -4.0), tilt=-12, face='grit', stretch=1.14, wind=(.2, 0, -.2), **low(1)), pull=10.2, views=across(1.4, -3.8, 84, 1, 44)),
        aimed(dict(**g, at=(2.8, 0, -4.0), tilt=-15, face='shout', stretch=1.16, wind=(-.8, .2, .1), flap=.9, **low(1.1)), hand=(-6.2, 5.2, -.6), push=1.8, roll=4, views=across(1.4, -3.8, 86, 1, 42)),
        aimed(dict(**g, at=(1.8, 0, -3.8), tilt=-10, face='grit', stretch=1.12, wind=(-.5, .4, .2), flap=.7, **low(1.05)), hand=(-7.2, 5.6, .4), push=.6, roll=26, views=across(1.4, -3.8, 86, 1, 34)),
        aimed(dict(**g, at=(1.0, 0, -2.8), tilt=-5, face='firm', wind=(-.2, .2, -.1), flap=.3, **low(.8)), hand=(-5.6, 5.2, 2.6), roll=30, views=across(2.0, -4.6, 64, .7, 20)),
        aimed(dict(**g, at=(.4, 0, -1.8), lean=2, face='firm', **low(.4)), hand=(-3.4, 5.8, 3.4), roll=20, views=across(2.4, -5.4, 38, .4)),
        aimed(dict(**g, at=(0, 0, -1.2), lean=4, face='firm', **low(.1)), pull=5.0, views=across(3.4, -4.8, 32, .3)),
    ]


def star(kit):
    """The third: he goes up with it, draws the string past his ear, and is thrown back when it leaves."""
    g = dict(kit=kit)
    up = dict(lf=(6.8, -2.6, 2.4, 24, -6), rf=(-3.8, 2.8, 0, 0, 52))
    back = lambda k: dict(lf=(4.4 - 1.6 * k, -2.8, .6 * k, 20 * k, -8), rf=(-7.6 - 1.4 * k, 3.0, 0, 0, 50))
    return [
        aimed(dict(**g, at=(-.8, 0, -3.0), tilt=2, face='firm', wind=(.1, 0, -.3), **feet(.7)), pull=5.8, views=across(3.2, -4.0, 60, .6)),
        aimed(dict(**g, at=(-1.8, 0, -1.2), tilt=12, face='grit', stretch=1.12, wind=(.3, 0, -.3), **up), pull=8.8, views=across(3.0, -2.8, 80)),
        aimed(dict(**g, at=(-2.6, 0, -1.0), tilt=18, face='grit', stretch=1.2, wind=(.3, 0, -.3), flap=.3, **{**up, 'lf': (7.4, -2.6, 3.6, 32, -6)}), pull=11.4, views=across(2.4, -2.4, 90)),
        aimed(dict(**g, at=(.2, 0, -2.4), tilt=4, face='shout', stretch=1.2, wind=(-1, .1, .2), flap=1.4, **feet(1.3, .4)), hand=(-7.4, 4.6, .4), push=1.8, roll=8, views=across(2.4, -2.4, 90, 1, 14)),
        aimed(dict(**g, at=(-4.2, 0, -2.2), tilt=20, face='shout', stretch=1.12, wind=(.9, .3, .3), flap=-.6, **back(1)), hand=(-8.0, 6.0, 1.6), roll=30, views=across(2.8, -1.2, 90)),
        aimed(dict(**g, at=(-3.8, 0, -3.0), tilt=13, face='grit', wind=(.5, .3, .1), flap=-.3, **back(.4)), hand=(-7.4, 5.8, -1.2), roll=36, views=across(2.6, -3.0, 80, .9)),
        aimed(dict(**g, at=(-2.0, 0, -2.0), tilt=5, face='firm', wind=(.1, .1, -.3), **feet(.8, .3)), hand=(-5.0, 5.6, 2.8), roll=26, views=across(2.4, -4.6, 54, .5)),
        aimed(dict(**g, at=(-.6, 0, -1.2), lean=3, face='firm', **feet(.4)), pull=5.0, views=across(3.4, -4.8, 34, .3)),
    ]


def draw(kit):
    """He draws and holds it (0 to 3; while the attack is held he stays in 2 and 3): deep on his right leg, the string at his ear. Then it leaves him (4), and he is thrown back on his heels (5)."""
    g = dict(kit=kit)
    deep = dict(lf=(6.6, -2.6, 0, 0, -6), rf=(-6.0, 3.0, 0, 0, 54))
    return [
        aimed(dict(**g, at=(-.4, 0, -1.6), lean=4, face='firm', **feet(.5)), pull=5.4, views=across(3.2, -4.6, 44, .4)),
        aimed(dict(**g, at=(-1.4, 0, -2.6), tilt=6, face='firm', stretch=1.08, wind=(.1, 0, -.3), **deep), pull=8.2, views=across(3.2, -3.2, 74, .9)),
        aimed(dict(**g, at=(-2.4, 0, -3.2), tilt=14, face='firm', stretch=1.18, flow=.1, wind=(-.3, .2, .3), flap=.3, **deep), pull=11.0, views=across(2.4, -2.6, 88)),
        aimed(dict(**g, at=(-2.6, 0, -3.4), tilt=15, face='grit', stretch=1.18, flow=.6, wind=(-.3, .2, .3), flap=.5, **deep), pull=11.3, views=across(2.2, -2.6, 88)),
        aimed(dict(**g, at=(-.6, 0, -2.8), tilt=5, face='shout', stretch=1.2, wind=(-1, .1, .3), flap=1.5, **deep), hand=(-7.4, 4.8, .4), push=1.8, roll=8, views=across(2.4, -2.6, 90, 1, 14)),
        aimed(dict(**g, at=(-4.4, 0, -2.6), tilt=21, face='shout', stretch=1.1, wind=(1, .3, .4), flap=-.6, lf=(3.4, -2.8, 1.2, 26, -8), rf=(-8.8, 3.0, 0, 0, 50)), hand=(-8.0, 6.0, 1.8), roll=32, views=across(2.8, -1.0, 90)),
        aimed(dict(**g, at=(-3.6, 0, -2.8), tilt=11, face='grit', wind=(.3, .3, 0), lf=(3.8, -2.8, 0, 0, -8), rf=(-7.8, 3.0, 0, 0, 50)), hand=(-6.4, 5.8, .8), roll=34, views=across(2.6, -3.4, 74, .8)),
        aimed(dict(**g, at=(-1.4, 0, -1.6), lean=3, face='firm', **feet(.6)), pull=5.0, views=across(3.4, -4.8, 38, .4)),
    ]


def flip(kit):
    """The Backflip: he throws himself back (0), over (1, 2), lands low on three points (3), and the next arrow is on the string (4)."""
    g = dict(kit=kit)
    # turned so far, where the middle of him is, and his feet from there: (ahead, up), seen from his side
    def over(deg, mid, feet_, toes, **kw):
        t = math.radians(deg)
        u = math.sin(t), math.cos(t)
        at = mid[0] - 5 * u[0], 0, mid[1] - 5 * u[1] - 8.8
        spot = lambda d, r: (mid[0] + d[0], r, mid[1] + d[1])
        return Pose(**g, lies=deg, at=at, lf=(*spot(feet_[0], -2.6), toes[0], -8), rf=(*spot(feet_[1], 2.6), toes[1], 14), **kw)
    out = [
        Pose(**g, at=(-1.6, 0, -1.4), lies=-26, lean=-6, nod=-10, face='grit', rh=(-7.6, 7.0, 21.0), lh=(-6.8, -7.4, 20.6), way=(-60, 20), edge=(-30, 74), wind=(.6, 0, -.4), lf=(3.8, -2.8, 0, 0, -8), rf=(1.8, 2.8, 0, 10, 20)),
        over(-118, (-1.0, 22.0), ((8.2, 7.2), (6.0, 9.2)), (96, 104), face='shout', rh=(-11.0, 6.6, 26.0), lh=(-10.0, -8.4, 24.0), way=(-150, 40), edge=(120, 30), wind=(.8, 0, .3), lean=18),
        over(-238, (0, 23.0), ((-9.4, 4.8), (-8.2, 7.4)), (218, 226), face='shout', rh=(6.0, 7.4, 14.0), lh=(5.0, -8.8, 16.0), way=(-40, -30), edge=(40, 20), wind=(.6, 0, .6), lean=16),
        Pose(**g, at=(-1.0, 0, -5.2), lean=30, nod=2, twist=20, look=-16, face='grit', rh=(6.6, 5.4, 1.6), wind=(.9, 0, .5), flap=-.6, lf=(5.6, -3.4, 0, 0, -12), rf=(-7.6, 3.6, 0, -30, 30),
             seen=carry((-1.0, 0, -5.2), down=(12.6, 14.0, 30, -60, -2), down_side=(13.0, 13.4, 34, -56, 0), side=(-8.6, 15.4, 150, 60, 7), up_side=(-11.4, 17.0, 150, 60, 4), up=(-13.0, 15.4, 150, 240, 2), up_side_left=(-12.6, 12.0, 146, 236, -2), side_left=(9.6, 11.6, 26, -64, -6), down_side_left=(10.4, 10.4, 26, -64, -5))),
        aimed(dict(**g, at=(-.8, 0, -2.4), tilt=4, face='firm', wind=(.3, 0, -.3), **feet(.8)), pull=6.4, views=across(3.2, -4.0, 60, .6)),
    ]
    held = (dict(down=(11.0, 15.8, 227, 317, -0.8), down_side=(5.5, 10.0, 118, 208, 1.5), side=(3.6, 14.5, 295, 205, 0.2), up_side=(-13.9, 16.5, 323, 53, 1.4), up=(-12.5, 12.4, 285, 195, -3.9), up_side_left=(-8.5, 10.9, 90, 180, -7.0),
                 side_left=(-2.6, 11.6, 296, 206, -6.8), down_side_left=(12.2, 9.7, 238, 328, -4.1)),
            dict(down=(11.2, 14.0, 304, 34, 6.7), down_side=(-8.7, 14.3, 10, 280, 6.5), side=(-13.1, 12.4, 176, 266, 1.1), up_side=(-15.6, 4.3, 23, 293, -1.9), up=(-12.3, 6.6, 254, 164, -5.4), up_side_left=(-3.8, 10.5, 211, 121, -6.7),
                 side_left=(3.3, 13.5, 26, 116, -4.2), down_side_left=(15.4, 10.5, 344, 254, 3.8)),
            dict(down=(11.8, 4.0, 284, 14, -4.3), down_side=(12.3, 9.1, 120, 30, -2.3), side=(1.0, -2.4, 279, 9, -0.1), up_side=(-4.2, -1.1, 273, 3, 3.1), up=(-12.4, 7.7, 246, 156, 5.4), up_side_left=(-6.2, 13.2, 71, 341, 3.7),
                 side_left=(1.1, -1.2, 92, 2, -8.6), down_side_left=(7.3, 0.2, 272, 2, -7.8)))
    for p, views in zip(out, held):                 # (where one sees it best, off his face)
        p.seen = carry(p.at, **views)
    return out

BLOWS = loose, snap, star


def struck(got):
    """As he is hit, and as he falls: the bow flies out at his left side, and slips from him."""
    # name=(x, y, upper limb, belly, d), of three drawings: flung up beside him, falling, down at his knee. The string looks away from his face in all of them
    a = dict(down=(13.4, 14.2, 58, -32, -3), down_side=(13.6, 13.4, 50, -40, -4), side=(10.6, 11.4, 34, -56, 4), up_side=(10.8, 16.6, 128, 38, 5), up=(-13.0, 15.4, 118, 208, 2), up_side_left=(-13.4, 14.0, 118, 208, -1), side_left=(-11.4, 11.0, 146, 236, -5), down_side_left=(-9.0, 9.6, 146, 236, -8))
    b = dict(down=(12.6, 11.6, 48, -42, -3), down_side=(12.8, 11.0, 42, -48, -4), side=(10.6, 9.6, 30, -60, 4), up_side=(10.6, 14.4, 138, 48, 5), up=(-12.4, 13.4, 128, 218, 2), up_side_left=(-12.8, 12.0, 128, 218, -1), side_left=(-11.4, 9.2, 150, 240, -5), down_side_left=(-9.0, 8.0, 150, 240, -8))
    z = dict(down=(11.2, 8.6, 40, -50, -3), down_side=(11.6, 8.2, 36, -54, -4), side=(10.2, 8.0, 26, -64, 4), up_side=(10.2, 12.4, 144, 54, 5), up=(-11.2, 10.4, 136, 226, 2), up_side_left=(-11.8, 9.6, 136, 226, -1), side_left=(-11.0, 7.4, 154, 244, -5), down_side_left=(-8.8, 6.2, 154, 244, -8))
    out = {'hurt': (a, b, z), 'death': (a, z, dict(down=(10.4, 5.4, 26, -64, -3), down_side=(10.8, 5.4, 24, -66, -4), side=(9.8, 5.6, 20, -70, 4), up_side=(10.0, 9.4, 156, 66, 5), up=(-10.2, 7.4, 150, 240, 2), up_side_left=(-10.6, 6.6, 150, 240, -1), side_left=(-10.0, 5.4, 158, 248, -5), down_side_left=(-8.8, 4.4, 158, 248, -8)))}
    rest = stand()['seen']
    for name, holds in out.items():
        for p, views in zip(got[name], holds):
            mine = carry(p.at, **views)
            p.seen = {v: {**{k: w for k, w in p.seen.get(v, {}).items() if k in ('rh', 'turn')}, **mine[v]} for v in VIEWS}
    for p in got['hurt'][3:]:
        p.seen = {v: dict(rest[v]) for v in VIEWS}
    got['death'][3].seen = {v: {**d} for v, d in got['death'][2].seen.items()}
    for p in got['death'][4:]:                      # it lies where what he held in his right hand would lie, and that hand had nothing; 3 px higher: it is long, and nothing of it may be cut off at the edge of the cell
        p.seen = {v: {**{k: w for k, w in d.items() if k != 'dropped'}, 'let_go': (d['dropped'][0], -3.6, d['dropped'][2], d['dropped'][3] + 24)} for v, d in p.seen.items() if 'dropped' in d}
