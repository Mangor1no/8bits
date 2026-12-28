"""Lio's skeleton: hips, a chest, a head, two legs, two arms, and what he holds. A pose is set once, in his own frame (f forward, r to his right, z up), in pixels, and every view is that same pose turned and
projected; K says how many pixels one of his is on the sheets. All eight views are drawn, none is mirrored: his sword is in his right hand, his shield on his left arm, the scarf's end hangs over his left shoulder, wherever one sees him from."""
import copy
import math

from handdrawn.sentinel.skeleton import DEPTH, View, clamp, heading, joint, mix, near  # noqa: F401 (the drawing takes them from here)
from lib.plate import Frame, cross, dot, unit

K = .82                                             # his size: 33 pixels from his crown to his soles, as the companions and the townsfolk have (at 1.0 he was a head taller than all of them)
HIP = 8.8                                           # how high his hips are
THIGH, SHIN, ANKLE = 4.1, 4.1, 1.7
UPPER, LOWER = 4.3, 4.3                             # his arms, to the elbow and to the wrist
SHOULDER = -.2, 4.0, 5.9                            # in his chest's frame
NECK = .5, 0.0, 7.7                                 # where his head sits, in his chest's frame
SKULL = 6.0                                         # the middle of his head, over that
LYING = 6.4                                         # and over the ground, when he lies on it
VIEWS = {'down': -90, 'down-side': -45, 'side': 0, 'up-side': 45, 'up': 90, 'up-side-left': 135, 'side-left': 180, 'down-side-left': 225}

PARAMS = dict(at=(0.0, 0.0, 0.0), turn=0.0, lean=3.0, tilt=0.0, twist=0.0, nod=3.0, look=0.0, cock=0.0, lift=0.0, rise=0.0, hang=0.0, flow=0.0, wind=(0.0, 0.0, 0.0), flap=0.0, lies=0.0, swing=0.0, slide=0.0, stretch=1.0, glow=0.0)
STANCE = {1: (-1.5, 3.0, 0.0, 0.0, 24.0), -1: (1.4, -2.9, 0.0, 0.0, -10.0)}                  # (f, r, z, toes up, toes out to his right)
HANDS = {1: (2.4, 6.0, -.6), -1: (2.8, -6.0, .2)}                                             # his fists at rest, in his chest's frame


HOLDS = {'sword': 'plain-sword', 'knight': 'broadsword', 'heavy': 'bearded-axe', 'daggers': 'twin-knives', 'bow': 'recurve-bow', 'staff': 'orb-staff', 'crossbow': 'windlass-crossbow'}             # what he holds, unless a pose says otherwise
REACH = 8.4                                         # how far a fist gets from its shoulder


class Pose:
    """at: how far his hips are from where he stands; turn: they turn to his right, in degrees. lean, tilt, twist: his chest on them: bowed forward, to his right, turned to his right. nod, look, cock: his head:
    down, to his right, tilted. rf, lf: his feet (f, r, z, toes up, toes out), or None: as he stands. rh, lh: his fists, or None: at rest. way: the way what is in his right hand points (to his right, up); shield:
    the way its face looks (to his right, up), and how far it is turned. lift, rise, hang: his chest, his head and his fists ride with his breath. flow: where his scarf is in its sway, 0 to 1; wind: where it blows
    (ahead, to his right, up); flap: how far his capelet stands out behind him. face: which one he makes. sweep: the way his blade has just come: [(fist, way), ...]. before: the poses that led here, the last one
    first. rests: he stands as he always does. lies: his body lies so far down. seen: what a view shows otherwise; sure: that this is how it holds the sword (order.py leaves it). gone: what isn't there. dropped: what he held lies on the ground: where in the picture its grip is (across, up), how high over that spot, and
    how it is turned there. kit: which weapons he fights with, so how he moves; holds: which one it is (gear.py). swing: how far the lantern swings to his right.
    off: the way the dagger in his left hand points; None: as the right one does, on his other side. let_go: as dropped, of that one.
    pull: a bow's string is in his right hand (True), or so far behind the bow (a number), or as it hangs (None); arrow: on the string ('string') or in his right hand ('hand', pointing `off`). Of a bow, `way` is the
    way it is held out to, `edge` the way of its upper limb. elbow: where that of his right arm is (ahead, to his right, up). stretch: how much longer his left arm is, for the drawing in which he is all stretched out.
    glow: how much light there is in the head of his staff, or on the bolt of his crossbow, 0 to 1.
    span: how far the string of his crossbow is drawn, 0 to 1; crank: how far its winch has been turned, in degrees, with his left hand on its handle; None: that hand is elsewhere.
    grip: how far along what he holds his left hand is from his right one, if it needs both (it slides as far as it has to); slide: how far his right hand has gone up the haft; edge: the way its edge looks (to his right, up); butt: how far the haft
    goes on behind that hand, where it isn't its whole length (views.fitted)."""

    def __init__(self, rf=None, lf=None, rh=None, lh=None, way=(24, -38), shield=(-34, 4, 0), face='calm', sweep=(), before=(), rests=False, seen=None, sure=False, gone=(), dropped=None, kit='sword', holds=None, grip=None, edge=None, butt=None, bare=(), off=None, let_go=None, pull=None, arrow=None, elbow=None, span=1.0, crank=None, **kw):
        self.rf, self.lf, self.rh, self.lh, self.way, self.shield, self.face, self.sweep, self.before = rf, lf, rh, lh, way, shield, face, sweep, before
        self.rests, self.seen, self.sure, self.gone, self.dropped, self.kit, self.holds = rests, seen or {}, sure, gone, dropped, kit, holds or HOLDS.get(kit)
        self.grip, self.edge, self.butt, self.bare, self.off, self.let_go, self.pull, self.arrow, self.elbow, self.span, self.crank, self.yaw = grip, edge, butt, bare, off, let_go, pull, arrow, elbow, span, crank, 0.0
        for n, v in PARAMS.items():
            setattr(self, n, kw.pop(n, v))
        if kw:
            raise TypeError(f'no such part: {sorted(kw)}')

    def ground(self):
        return Frame().turned(yaw=self.turn)

    def hips(self):
        f, r, z = self.at
        return Frame((f, r, HIP + z)).turned(yaw=self.turn).turned(pitch=self.lies)

    def chest(self):
        return self.hips().turned((0, 0, 1 + self.lift), self.twist, self.lean, self.tilt)

    def head(self):
        """He holds it level, however he bends. Its origin is the middle of his skull. When he lies his chin is on the ground."""
        f, r, z = NECK
        h = self.chest().turned((f, r, z + self.rise), self.look, self.nod - self.lean, self.cock)
        o = h(0, 0, SKULL)
        return Frame((o[0], o[1], LYING + self.rise) if self.lies > 50 else o, h.f, h.r, h.u)

    def leg(self, side):
        """hip, knee, ankle, and the foot it stands on."""
        foot, g = self.rf if side > 0 else self.lf, self.ground()
        if not foot:
            foot = (*g(*STANCE[side][:3]), *STANCE[side][3:])
        elif self.turn:
            foot = (*g(*foot[:3]), *foot[3:])
        a = self.hips()(0, side * 1.9, -.6)
        up = math.radians(foot[3])
        heel = g.way(-.5, 0, 0)
        ankle = foot[0] + heel[0], foot[1] + heel[1], foot[2] + ANKLE + max(0, -math.sin(up)) * 1.6
        return (a, *joint(a, ankle, THIGH, SHIN, unit(self.hips().way(1, side * .25, .1))), foot)

    def fist(self, side):
        q = self.rh if side > 0 else self.lh
        if side < 0 and self.crank is not None:
            return self.wrist(self.handle())
        if side < 0 and self.grip is not None:
            both = self.second()
            if both:
                return both
        if q is None:
            f, r, z = HANDS[side]
            return self.chest()(f, r, z + self.hang)
        return self.ground()(*q) if self.turn else q

    def arm(self, side):
        """shoulder, elbow, wrist."""
        a = self.chest()(SHOULDER[0], side * SHOULDER[1], SHOULDER[2])
        k = self.stretch if side < 0 else 1.0
        return (a, *joint(a, self.fist(side), k * UPPER, k * LOWER, self.ground().way(*(side > 0 and self.elbow or (-.8, side * .7, -.6)))))

    def blade(self, side=1):
        """The way what he holds points."""
        az, el = self.way if side > 0 else self.off or (-self.way[0], self.way[1])
        return heading(az + self.turn, el)

    def palm(self, side=1):
        """The middle of a fist: what he holds goes through it."""
        _, el, w = self.arm(side)
        return tuple(b + .9 * v for b, v in zip(w, unit(tuple(b - a for a, b in zip(el, w)))))

    def second(self):
        """Where his left wrist is, on what he holds with both hands: as near to `grip` as his arm lets him. None: he can't reach it."""
        q, way, a = self.palm(), self.blade(), self.chest()(SHOULDER[0], -SHOULDER[1], SHOULDER[2])
        lo, hi = (min(self.grip, -2.7) - 1.6 - .6 * self.slide, -2.7) if self.grip < 0 else (2.7, max(self.grip, 2.7) + 1.6)
        spots = [(max(0, math.dist(a, p) - REACH) * 4 + .3 * abs(t - self.grip), p) for i in range(17) for t in [lo + (hi - lo) * i / 16] for p in [tuple(b + t * v for b, v in zip(q, way))]]
        p = min(spots)[1]
        if math.dist(a, p) > REACH + 1.4:
            return None
        w = p
        for _ in range(3):                          # (his wrist is short of it, by half his fist)
            el = joint(a, w, UPPER, LOWER, self.ground().way(-.8, -.7, -.6))[0]
            w = tuple(b - .9 * v for b, v in zip(p, unit(tuple(b - c for c, b in zip(el, p)))))
        return w

    def handle(self):
        """Where the handle of its winch is: it goes round beside the butt, and one sees it go round."""
        way = self.blade()
        g, k, t = lying_open(self.yaw, way)[0], CRANK[self.holds], math.radians(self.crank)
        return tuple(p + (k[1] * math.cos(t) - k[0]) * w + k[1] * math.sin(t) * v for p, w, v in zip(self.palm(), way, g))

    def wrist(self, p):
        """Where his left wrist is when the middle of his fist is at p."""
        a, w = self.chest()(SHOULDER[0], -SHOULDER[1], SHOULDER[2]), p
        for _ in range(3):
            el = joint(a, w, self.stretch * UPPER, self.stretch * LOWER, self.ground().way(-.8, -.7, -.6))[0]
            w = tuple(b - .9 * v for b, v in zip(p, unit(tuple(b - c for c, b in zip(el, p)))))
        return w

    def past(self, n, of):
        """Where a place of his was n drawings ago, between two of them if need be."""
        if not self.before or n <= 0:
            return of(self)
        i = min(int(n), len(self.before) - 1)
        a, b = (self if i == 0 else self.before[i - 1]), self.before[i]
        return mix(of(a), of(b), min(1.0, n - i))

    def lag(self, n, of, most):
        """How far behind him a loose place still is."""
        d = tuple(p - q for p, q in zip(self.past(n, of), of(self)))
        far = math.sqrt(sum(v * v for v in d))
        return tuple(v * min(1, most / far) for v in d) if far > .01 else (0.0, 0.0, 0.0)


CRANK = {'hand-crossbow': (2.6, 2.2), 'windlass-crossbow': (4.2, 2.6), 'arbalest': (4.6, 2.8)}              # how far behind his right fist the axle of its winch is, and how long its crank


def lying_open(yaw, way):
    """How a crossbow lies in his hands, seen from there: the way of the limb that is higher in the picture, and which way its upper side looks. One looks down at it, so one sees that side; and from beside him he
    leans it towards us, or its bow would be a stick."""
    a = math.radians(yaw)
    c, s = math.cos(a), math.sin(a)
    eye = unit((-s, c, .5))
    g = cross(way, eye)
    g = unit(g) if dot(g, g) > .02 else (0.0, 0.0, 1.0)
    x, y = way[0] * c + way[1] * s, way[2] + DEPTH * (way[0] * s - way[1] * c)
    if g[2] + DEPTH * (g[0] * s - g[1] * c) < 0:
        g = tuple(-v for v in g)
    t = math.radians(34) * abs(x) / (math.hypot(x, y) or 1)
    g = unit(tuple(math.cos(t) * p - math.sin(t) * q for p, q in zip(g, eye)))
    n = unit(cross(g, way))
    return g, n if dot(n, eye) > 0 else tuple(-v for v in n)


def shown(name, x, y, d, deg, away=0.0, edge=None, left=False):
    """A hold as it looks from there: his fist at (x, y) in the picture, from where he stands, and d further away from us than he is; what he holds at `deg` in the picture (0: to the right, 90: up), its end turned
    away from us (up to .8) or towards us (down to -.8). edge: the way its edge looks in the picture. left: his left hand."""
    a, t = math.radians(VIEWS[name]), math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    long = (away * math.sin(t) + math.sqrt(away * away * math.sin(t) ** 2 - 4 * (1.25 * away * away - 1))) / 2
    wx, wz = long * math.cos(t), long * math.sin(t) - DEPTH * away
    way = c * wx + s * away, s * wx - c * away
    out = dict(rh=(c * x + s * d, s * x - c * d, y - DEPTH * d), way=(math.degrees(math.atan2(way[1], way[0])), math.degrees(math.asin(max(-1, min(1, wz))))), sure=True)
    if edge is not None:
        q = math.cos(math.radians(edge)), math.sin(math.radians(edge))
        out['edge'] = math.degrees(math.atan2(s * q[0], c * q[0])), math.degrees(math.asin(q[1]))
    return {'lh': out['rh'], 'off': out['way'], 'sure': True} if left else out


def staged(name, pose):
    """The pose as this view shows it."""
    pose, mine = copy.copy(pose), pose.seen.get(name, {})
    vars(pose).update(mine)
    pose.yaw = VIEWS[name]
    if pose.kit == 'daggers':                       # a dagger that points at us is a stump
        if 'way' not in mine:
            pose.way = openly(VIEWS[name], pose.way, pose.turn)
        if 'off' not in mine:
            pose.off = openly(VIEWS[name], pose.off or (-pose.way[0], pose.way[1]), pose.turn)
    return pose


def openly(yaw, way, turn=0.0, least=.76):
    """The way of a short blade, turned no more than it needs so that one sees most of its length from there."""
    a = math.radians(yaw)
    c, s = math.cos(a), math.sin(a)

    def long(az, el):
        f, r, z = heading(az + turn, el)
        return math.hypot(f * c + r * s, z + DEPTH * (f * s - r * c))
    ways = [(abs(i) + 1.2 * abs(j), way[0] + 4 * i, max(-70, min(70, way[1] + 5 * j))) for i in range(-24, 25) for j in range(-6, 7)]
    good = [w for w in ways if long(*w[1:]) >= least]
    return min(good)[1:] if good else way
