"""Shadowed Pip's skeleton. Two of them stand there: the boy, small, on his own bare feet; and behind him, over him, round him, the dark,
which has put on his blanket. A pose is set once, in his own frame (f forward, r to his right, z up), and every view is that same pose
turned and projected; all eight are drawn, none is mirrored.
"""
import copy
import math

from handdrawn.sentinel.skeleton import DEPTH, View, clamp, heading, joint, mix, near  # noqa: F401 (the drawing takes them from here)
from lib.plate import Frame, unit

TALL = 62.0                                         # the blanket, from its hem to the crown of the hood
NECK = 39.0                                         # where the hood sits on it
SHOULDER = 1.0, 12.6, 35.0                          # where the dark's arms come from
UPPER, LOWER = 15.0, 15.0
STANDS = 9.0                                        # how far before the dark's middle the boy stands
HEAD = 14.4                                         # how high his chin is
REST = (12.6, 8.0, 12.0)                            # where the dark's hands are at rest: on his shoulders (its arms are in the blanket)

PARAMS = dict(at=(0.0, 0.0, 0.0), turn=0.0, lean=0.0, tilt=0.0, twist=0.0, tall=1.0, wide=1.0, nod=0.0, look=0.0, cock=0.0, open=1.0, flare=0.0,
              rise=0, flow=0.0, wave=0.0, late=2.0, tip=0.0, light=0.0, lump=0.0, smear=0, candle=0,
              hop=0.0, step=(0.0, 0.0), bow=0.0, gaze=0.0, tears=0)


class Pose:
    """The dark: at: how far it is from where it stands; turn: it turns to his right, in degrees. lean, tilt: how many px its crown goes
    forward, and to his right; twist: how far its hood end is turned against its hem; tall, wide: stretched and squashed; nod, look,
    cock: its hood: down, to his right, tilted. open: how far its blanket stands open; flare: how far the hem flies out. flow: where
    the cloth is in its sway, 0 to 1; wave: how much it billows; late: how many drawings behind it its hem and the tip of its hood
    follow; tip: how far the ears of it are flung up. rise: it breathes, by whole pixels. eye, mouth: its face. rh, lh: its hands, or None: on his
    shoulders; rp, lp: how they are held (drawing.HANDS); rw, lw: the way they point on the picture, or None: as the arm goes.
    candle: its left hand holds one, and how brightly it burns, 0 to 3; smear: its hands go too fast to be seen. lump: how far the blanket
    has sunk down over him to a heap on the ground. light: how much light there is in under it, 0 to 1.
    The boy: hop: how high he is off the ground; step: how far his right and left foot are ahead; bow, gaze: his head down, and to his right;
    look_: his eyes ('scared', 'shut', 'wide', 'cry'); says: his mouth; tears: how far they have run; toy: None: he hugs it, or where
    he holds it up (f, r, z) and how far it leans. gone: what isn't there. seen: what a view shows otherwise. before: the poses that led here."""

    def __init__(self, eye='half', mouth=None, rh=None, lh=None, rp='rest', lp='rest', rw=None, lw=None, look_='scared', says='small', toy=None, gone=(), seen=None, before=(), **kw):
        self.eye, self.mouth, self.rh, self.lh, self.rp, self.lp, self.rw, self.lw = eye, mouth, rh, lh, rp, lp, rw, lw
        self.look_, self.says, self.toy, self.gone, self.seen, self.before = look_, says, toy, gone, seen or {}, before
        for n, v in PARAMS.items():
            setattr(self, n, kw.pop(n, v))
        if kw:
            raise TypeError(f'no such part: {sorted(kw)}')

    def middle(self, t):
        """The blanket's middle line, at the height t of its cloth: hunched over the boy."""
        k = clamp(t / TALL, 0, 1.2)
        f = -1.6 * math.sin(math.pi * min(1, k * 1.5)) + 4.6 * max(0, k - .52) / .48 * (1 - .45 * max(0, k - .8) / .2)
        b = k ** 1.5
        z = t * self.tall - .012 * b * (self.lean ** 2 + self.tilt ** 2)
        return f + self.lean * b, self.tilt * b, z + self.rise * clamp((t - 16) / 20, 0, 1)

    def frame(self, t):
        """Where its cloth is at that height, and which way that faces; the lower, the later it follows."""
        k = clamp(1 - t / TALL, 0, 1)
        by = self.past(self.late * k)
        a = by.turn + self.twist * clamp(t / TALL, 0, 1)
        base = Frame((by.at[0], by.at[1], by.at[2] if t > 0 else max(0, by.at[2]))).turned(yaw=a)
        return Frame(base(*self.middle(t)), base.f, base.r, base.u)

    def hood(self):
        """The frame of its hood: it nods, looks and tilts from the neck."""
        return self.frame(NECK).turned(yaw=self.look, pitch=self.nod, roll=self.cock)

    def on(self, f, r, t):
        """A place at the height t of the cloth, so far from its middle."""
        if t <= NECK:
            return self.frame(t)(f, r, 0)
        a, b, c = self.middle(t), self.middle(NECK), self.hood()
        return c(f + a[0] - b[0], r + a[1] - b[1], a[2] - b[2])

    def past(self, n):
        """How it stood n drawings ago, between two of them if need be."""
        if not self.before or n <= 0:
            return self
        i = min(int(n), len(self.before) - 1)
        a, b, k = (self if i == 0 else self.before[i - 1]), self.before[i], min(1.0, n - i)
        p = copy.copy(self)
        p.at, p.turn, p.lean, p.tilt = mix(a.at, b.at, k), a.turn + (b.turn - a.turn) * k, a.lean + (b.lean - a.lean) * k, a.tilt + (b.tilt - a.tilt) * k
        return p

    def arm(self, side):
        """Its shoulder, elbow and wrist."""
        a = self.on(SHOULDER[0], side * SHOULDER[1] * self.wide, SHOULDER[2])
        held = self.rh if side > 0 else self.lh
        base = Frame(self.at).turned(yaw=self.turn)
        c = base(*(held or (REST[0], side * REST[1], REST[2])))
        return (a, *joint(a, c, UPPER, LOWER, unit((-.5, side * 1.0, -.35))))

    def boy(self):
        """Where he stands. He goes with the dark."""
        base = Frame((self.at[0], self.at[1], 0)).turned(yaw=self.turn)
        return Frame(base(STANDS, 0, max(0, self.at[2]) + self.hop), base.f, base.r, base.u)

    def head(self):
        return self.boy().turned((.8, 0, HEAD), self.gaze, self.bow)


def staged(name, pose):
    """The pose as this view shows it."""
    if name in pose.seen:
        pose = copy.copy(pose)
        vars(pose).update(pose.seen[name])
    return pose
