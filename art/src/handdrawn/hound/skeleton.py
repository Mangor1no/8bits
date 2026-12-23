"""The Gloomhound's skeleton. A pose is set once, in the plane the hound runs in (x forward, z up), with a right and a left
leg of each pair; every view is that same pose turned and projected, so all eight directions move as one animal.

A drawing never turns by itself: each of its points is carried by a bone (segment, for the legs), or by the landmark of
the body it was drawn on (carry), and only then is the shape inked.
"""
import math

DEPTH = 0.35                                        # how much of the ground's depth shows as height (the 3/4 top-down view)

# the rest pose, in x, z
HIPS, CHEST = (-16.0, 28.0), (9.0, 29.0)            # the pelvis and the rib cage, each turning about its own middle
NECK, HEAD, HINGE, EAR, FAR_EAR = (12.0, 36.0), (21.0, 36.0), (29.0, 27.4), (22.0, 41.0), (27.0, 41.0)
HIND = {'hip': (-17.0, 28.0), 'knee': (-11.0, 19.5), 'hock': (-22.0, 11.5), 'toe': (-18.0, 3.0), 'tip': (-10.0, 1.5)}
FORE = {'shoulder': (12.0, 26.0), 'elbow': (4.0, 17.0), 'wrist': (11.0, 8.0), 'toe': (11.5, 3.0), 'tip': (19.0, 1.5)}
WIDE = {'fore': 6.5, 'hind': 6.0}                   # the legs' distance from the middle line
MIDDLE = {'hips': HIND['hip'], 'chest': FORE['shoulder'], 'neck': (15, 38), 'head': (31, 38)}   # what a held part turns about

PARAMS = dict(hips=(0, 0, 0), chest=(0, 0, 0), neck=0, head=0, jaw=0, ears=0, rf=(11.5, 0, 0), lf=(11.5, 0, 0),
              rh=(-18, 0, 0), lh=(-18, 0, 0), scap=(0, 0), wind=0.0, flare=1.0, dim=0.0, bristle=0.0, tail=(0, 0), wag=38.0,
              swing=(0, 0), sway=(0, 0), stretch=1.0, headlong=1.0, flow=0.0, end_on=0.0)


def rot(p, o, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    x, z = p[0] - o[0], p[1] - o[1]
    return o[0] + x * c - z * s, o[1] + x * s + z * c


def bearing(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def dist(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def ik(a, c, l1, l2, side):
    """The joint between a and c for two bones l1, l2; side +1 bends to the left of a->c, -1 to the right.
    -> (joint, c, pulled in when it is out of reach)"""
    d = dist(a, c)
    if d > (l1 + l2) * 0.995:
        k = (l1 + l2) * 0.995 / d
        c = (a[0] + (c[0] - a[0]) * k, a[1] + (c[1] - a[1]) * k)
        d = dist(a, c)
    d = max(d, abs(l1 - l2) + 0.01)
    h = math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1))
    t = math.atan2(c[1] - a[1], c[0] - a[0]) + side * h
    return (a[0] + l1 * math.cos(t), a[1] + l1 * math.sin(t)), c


def turned(o0, o, deg, sx=1.0, sz=1.0):
    """How a body part that turns about o0, now at o, moves the points on it; sx, sz stretch it along and across itself."""
    def f(x, z):
        q = rot((o0[0] + (x - o0[0]) * sx, o0[1] + (z - o0[1]) * sz), o0, deg)
        return q[0] + o[0] - o0[0], q[1] + o[1] - o0[1]
    return f


def near(v, step=1):
    """The nearest whole one (Python rounds halves to even: 1, 1, 3)."""
    return step * math.floor(v / step + .5)


def _leg(root, names, rest, spec, side):
    """A leg from its shoulder or hip to a paw at spec (toe x, height, how far the heel is lifted)."""
    top, mid, low, toe, tip = (rest[n] for n in names)
    tx, tz, heel = spec
    droop = -max(0, heel - 25) * 0.9 if tz > 0.5 else 0                 # a paw in the air hangs
    hang = rot((tip[0] - toe[0], tip[1] - toe[1]), (0, 0), droop)[1]
    paw = (tx, max(toe[1] + tz, 1.5 - hang))                            # never through the ground
    want = rot((paw[0] + low[0] - toe[0], paw[1] + low[1] - toe[1]), paw, -heel)
    joint, got = ik(root, want, dist(top, mid), dist(mid, low), side)
    paw = (paw[0] + got[0] - want[0], paw[1] + got[1] - want[1])
    return [root, joint, got, paw, rot((paw[0] + tip[0] - toe[0], paw[1] + tip[1] - toe[1]), paw, droop)]


FORE_JOINTS, HIND_JOINTS = ('shoulder', 'elbow', 'wrist', 'toe', 'tip'), ('hip', 'knee', 'hock', 'toe', 'tip')


def leg_rest(kind):
    return [HIND[n] for n in HIND_JOINTS] if kind == 'hind' else [FORE[n] for n in FORE_JOINTS]


class Pose:
    """hips, chest: (dx, dz, pitch) from rest, pitch in degrees, nose up positive. neck: its turn on the chest; head: its own
    pitch, whatever the neck does (a hound looks where it looks); jaw: how far it hangs open; ears: how far laid back.
    rf, lf, rh, lh: (toe x, toe height, how far the heel is lifted; negative: let down). scap: how far each shoulder slides
    forward. stretch: the body drawn long and thin (over 1) or short and thick; headlong the same for the head. sway: how far
    the chest and the hips swing to the hound's right.
    The fire: flow, its place in its loop (0-1), and end_on, how much further on it is seen from the front or the back; wind,
    how far it streams back (0-1); flare, how long it burns; dim, how far it has gone out (0-1); bristle, how it stands up
    (below 0: lies flat). tail: (lift, curl) in degrees; wag: how far to the side. swing: of a tail that swings and isn't
    held there: 1 as he stands or 2 as he walks, and where it is in its arc, from -1 to 1 (the hound's right).
    eye: 'rest', 'shut', or 'asleep': shut, and the snarl gone from its lips. streak: how many drawings back the light of its
    eyes trails; speed: how far a drawing carries it over the ground; bites: it springs, and bites, where it stands.
    before: the poses that led here, the last one first: what hangs from the body follows them, late.
    drawn: the parts of it that are held: {part: (the turn it is drawn at, how far its middle has gone, in whole pixels)}
    (poses.hold)."""

    def __init__(self, eye='rest', before=(), streak=0.0, speed=0.0, bites=False, **kw):
        self.eye, self.before, self.streak, self.speed, self.bites, self.solved = eye, before, streak, speed, bites, False
        self.drawn = {}
        for n, v in PARAMS.items():
            setattr(self, n, kw.pop(n, v))
        if kw:
            raise TypeError(f'no such part: {sorted(kw)}')

    def solve(self):
        """Where everything is: self.joints (each leg's five), self.f (how each part of the body moves its points, in the
        running plane) and self.r (how far it has swung to the side)."""
        if self.solved:
            return self
        self.solved = True
        sx, sz = self.stretch, self.stretch ** -0.5

        def held(part, o0, o, deg, kx=sx, kz=sz):
            if part not in self.drawn:
                return turned(o0, o, deg, kx, kz)
            (x, z), (turn, (dx, dz)) = MIDDLE[part], self.drawn[part]
            return turned((x, z), (x + dx, z + dz), turn, kx, kz)
        self.hip_at = (HIPS[0] + self.hips[0], HIPS[1] + self.hips[1])
        self.chest_at = (CHEST[0] + self.chest[0], CHEST[1] + self.chest[1])
        hips, chest = held('hips', HIPS, self.hip_at, self.hips[2]), held('chest', CHEST, self.chest_at, self.chest[2])
        self.joints = {}
        for k, name in enumerate(('rf', 'lf')):
            root = chest(FORE['shoulder'][0] + self.scap[k], FORE['shoulder'][1])
            self.joints[name] = _leg(root, FORE_JOINTS, FORE, getattr(self, name), -1)
        for name in ('rh', 'lh'):
            self.joints[name] = _leg(hips(*HIND['hip']), HIND_JOINTS, HIND, getattr(self, name), 1)
        self.neck_at = turned(CHEST, self.chest_at, self.chest[2], sx, sz)(*NECK)
        self.neck_turn = self.chest[2] + self.neck
        self.head_at = rot((self.neck_at[0] + (HEAD[0] - NECK[0]) * sx, self.neck_at[1] + HEAD[1] - NECK[1]), self.neck_at,
                           self.neck_turn)
        lx, lz = self.headlong, self.headlong ** -0.5
        f = self.f = {'hips': hips, 'chest': chest, 'neck': held('neck', NECK, self.neck_at, self.neck_turn, sx, 1),
                      'head': held('head', HEAD, self.head_at, self.head, lx, lz)}
        look = self.drawn['head'][0] if 'head' in self.drawn else self.head
        self.r = {'chest': self.sway[0], 'hips': self.sway[1], 'neck': self.sway[0] * 0.8, 'head': self.sway[0] * 0.45}
        self.r.update({k: near(self.r[k]) for k in self.drawn})
        self.r['jaw'] = self.r['ear'] = self.r['ear2'] = self.r['head']
        f['jaw'] = turned(HINGE, f['head'](*HINGE), look - (near(self.jaw, 3) if self.drawn else self.jaw), lx, lz)
        self.fold = clamp(self.ears + self._flop(), -12, 66)
        if self.drawn:                                              # (what turns on a held head does so in steps, or it creeps)
            self.fold = near(self.fold, 6)
        self.sits = self.hips[1] < -8                               # on its haunches: the hind legs are drawn folded
        self.rises = not self.sits and bool(self.before) and self.before[0].hips[1] < -8        # just up from them
        self.struck = self.eye != 'rest' and not self.sits          # beaten, still on its feet
        self.felled = self.eye != 'rest' and self.chest[1] < -8     # its chest is on the ground
        self.lies = self.felled and self.sits                       # and its hips
        f['ear'] = turned(EAR, f['head'](*EAR), look + self.fold, lx, lz)
        f['ear2'] = turned(FAR_EAR, f['head'](*FAR_EAR), look + self.fold * .8, lx, lz)
        self._swing('bell', 'neck', (21.0, 24.0), 0.9, 0.8, 3.0)
        self._swing('tufts', 'chest', (22.0, 12.0), 0.7, 0.5, 2.0)
        return self

    # ---- secondary motion: what hangs from the body gets there late, and swings past it
    def past(self, frames):
        """The body as it was `frames` drawings ago (up to as many as led here): between two drawings, along its path."""
        if not self.before or frames <= 0:
            return self.solve()
        i = min(int(frames), len(self.before) - 1)
        return between(self if i == 0 else self.before[i - 1], self.before[i], min(1.0, frames - i))

    def _swing(self, name, part, at, frames, gain, most):
        """What hangs from the part at a point of it: it swings, it doesn't fly."""
        f, side = self.f[part], self.r[part]
        self.f[name], self.r[name] = f, side
        if not self.before:
            return
        b = self.past(frames)
        now, then = between(self, self, 0).f[part](*at), b.f[part](*at)         # (where it would be, were it not held)
        dx = clamp((then[0] - now[0]) * gain, -most, most)
        dz = clamp((then[1] - now[1]) * gain * 0.5, -most * 0.4, most * 0.4)
        self.f[name] = lambda x, z: (f(x, z)[0] + dx, f(x, z)[1] + dz)
        self.r[name] = side + clamp((b.r[part] - side) * gain, -most, most)

    def _flop(self):
        """Ears: laid back as the head jerks forward or up, thrown forward as it stops."""
        if not self.before:
            return 0.0
        b = self.before[0].solve()
        return clamp(2.2 * (self.head_at[0] - b.head_at[0]) + 1.6 * (self.head_at[1] - b.head_at[1])
                     - 0.35 * (self.head - b.head), -26, 26)


def between(a, b, k):
    """The pose k of the way from a to b, its angles turning. For the paths, the lag and the plan: it is never shipped."""
    def mid(p, q):
        return tuple(x + (y - x) * k for x, y in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * k
    return Pose(**{n: mid(getattr(a, n), getattr(b, n)) for n in PARAMS if n != 'flow'}).solve()


class View:
    """yaw: the way the hound faces, 0 right, -90 at us, 90 away."""

    def __init__(self, yaw):
        self.c, self.s = round(math.cos(math.radians(yaw)), 6), round(math.sin(math.radians(yaw)), 6)

    def at(self, x, z, r=0.0):
        """Where a point (x forward, z up, r to the hound's right) shows: (across, up)."""
        return x * self.c + r * self.s, z + DEPTH * (x * self.s - r * self.c)

    def of(self, pose, part, x, z, r=0.0):
        """Where a point of the rest body shows now."""
        return self.at(*pose.f[part](x, z), r + pose.r[part])

    def leg(self, pose, key, r):
        """A leg's five joints; the body's sway leaves it on the way down to the planted paw."""
        side = pose.r['hips' if key[1] == 'h' else 'chest']
        return [self.at(x, z, r + side * k) for (x, z), k in zip(pose.joints[key], (1, 0.6, 0.25, 0, 0))]


def segment(a0, b0, a, b):
    """Moves a drawing with a bone: a0-b0 where it was drawn, a-b where the bone is now. Along the bone it stretches with it
    (a leg seen end-on gets shorter); across, it keeps its width."""
    l0, l = max(1e-6, dist(a0, b0)), dist(a, b)
    ux0, uz0 = (b0[0] - a0[0]) / l0, (b0[1] - a0[1]) / l0
    t = math.radians(bearing(a, b) if l > 1e-3 else bearing(a0, b0))
    ux, uz, k = math.cos(t), math.sin(t), l / l0

    def f(x, z):
        dx, dz = x - a0[0], z - a0[1]
        along, across = (dx * ux0 + dz * uz0) * k, -dx * uz0 + dz * ux0
        return a[0] + ux * along - uz * across, a[1] + uz * along + ux * across
    return f


def carry(view, pose, part, x, z, r=0.0, drawn=None):
    """Moves a drawing with a landmark of the body: the point (x, z, r) of a part. Points shared between two landmarks bend
    with both, so the drawing turns as the body does. drawn: the pose it was drawn in, if not the rest."""
    a = view.of(drawn, part, x, z, r) if drawn else view.at(x, z, r)
    b = view.of(pose, part, x, z, r)
    return lambda px, pz: (px + b[0] - a[0], pz + b[1] - a[1])


class Bones(dict):
    """tag -> the function that moves a drawn point; 'a+b' is halfway between the two, 'a+a+b' two thirds of a."""

    def __missing__(self, tags):
        fs = [self[t] for t in tags.split('+')]

        def f(x, z):
            q = [g(x, z) for g in fs]
            return sum(a for a, _ in q) / len(q), sum(b for _, b in q) / len(q)
        self[tags] = f
        return f


class Steady(Bones):
    """The same bones for a drawing that keeps its pixels: each part of it goes by whole pixels. Inked at another fraction of a
    pixel in every drawing, a coat swam over the body that wears it: a fifth of each patch was new from one drawing to the next
    as he only breathed (in good animals by hand, a twentieth). To be made last, when nothing moves the bones any more.
    middle: (tag, x, z), the point that all of it rides on: a head is one piece, a body is not."""

    def __init__(self, bones, middle=None):
        super().__init__()
        self.bones, self.middle = bones, middle

    def __missing__(self, tags):
        f, (tag, x0, z0) = self.bones[tags], self.middle or (tags, 0, 0)
        a, u = self.bones[tag](x0, z0)
        dx, dz = near(a - x0) - (a - x0), near(u - z0) - (u - z0)
        self[tags] = lambda x, z: (f(x, z)[0] + dx, f(x, z)[1] + dz)
        return self[tags]


def steady(pose, bones, middle=None):
    """(Steady) while he holds the turns that he is drawn at; as he throws himself about, every drawing is a new one."""
    return Steady(bones, middle) if pose.drawn else bones
