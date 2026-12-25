"""The skeleton of Elise and of little Mae, hand in hand, stretched as shadows are in the evening. A pose is set once, in its own frame (f forward, r to her right, z up from the ground), and
every view is that same pose turned and projected. No view is the mirror of another: Mae goes at her right hand. The lantern is always behind them: that is why they stand as they do.
"""
import copy
import math

from handdrawn.echo import skeleton
from handdrawn.echo.skeleton import DEPTH, YAWS  # noqa: F401 (the drawing takes them from here)
from handdrawn.sentinel.skeleton import clamp, heading, joint, mix, near  # noqa: F401
from lib.plate import Frame, unit

WAIST = 38.6                                        # how high her waist is: she is as long as an evening shadow, two and a half times Lio
SHOULDER = -.2, 6.4, 14.2                           # in her chest's frame
NECK = .4, 0.0, 27.4                                # to the middle of her head
UPPER, LOWER = 15.5, 15.0
MAE = 1.0, 16.4                                     # where little Mae stands
KID = 28.6                                          # how high the middle of her head is
KID_SHOULDER = 0.0, 4.2, 20.4

PARAMS = dict(at=(0.0, 0.0, 0.0), turn=0.0, lean=2.0, tilt=0.0, twist=0.0, nod=6.0, look=0.0, cock=0.0, swell=0.0, flow=0.0, sway=(0.0, 0.0), stream=(0.0, 0.0, 0.0), sink=0.0, burn=0.0, gone=0.0, spread=1.0, fingers=0.0,
              kid=(0.0, 0.0, 0.0), kid_yaw=0.0, kid_lean=0.0, kid_look=0.0, kid_nod=2.0, kid_step=0.0, kid_tilt=0.0)
LEFT = 1.8, -9.2, -12.6                             # her left hand at rest, in her chest's frame
CANDLE = 5.2, 3.0, 14.6                             # the candle, in Mae's frame


class View(skeleton.View):
    def lamp(self, way):
        """A direction on the ground (or up), as one sees it: across, up, to us."""
        x, y, z = unit(way)
        return x * self.c + y * self.s, z, -x * self.s + y * self.c


class Pose:
    """at: how far her hips are from where she stands; turn: both of them, turned to the right. lean, tilt, twist: her chest: bowed forward, to her right, turned to her right; nod, look, cock: her
    head: down, to her right, tilted; swell: a breath. rh, lh: her hands (f, r, z in her chest's frame), or None: the right one holds Mae's, the left one hangs; hands: (right, left): 'shut' or
    'open'; ways: the way open fingers point. free: her hands are given from the ground up. sway: so far the hem of her dress is off to the front and to her right; stream: the way the ends of
    her scarf blow, and how hard (f, r, z). flow: where the smoke is, 0 to 1. spread: how far that runs out over the floor. sink: so far she has gone down into the floor. burn: 0 to 1, the light
    goes through her: all her edges glow. gone: 0 to 1, she isn't there any more, from her feet up.
    kid: how far Mae is from her place (f, r, z), kid_yaw, kid_lean, kid_tilt, kid_look, kid_nod: as hers; kid_step: where she is in her steps, 0 to 1, or 0. kid_hands: (right, left) in her own
    frame, or None: a candle, her mother's hand. alone: Mae isn't there.
    eye, kid_eye: 'shut', 'lit', 'wide', 'sad' or 'out'. seen: what a view shows otherwise. before: the poses that led here."""

    def __init__(self, rh=None, lh=None, hands=('shut', 'shut'), ways=(None, None), elbows=(None, None), free=False, eye='shut', kid_eye='shut', kid_hands=(None, None), alone=False, scarf=True, light='behind', seen=None, before=(), **kw):
        self.rh, self.lh, self.hands, self.ways, self.elbows, self.free, self.eye, self.kid_eye, self.kid_hands = rh, lh, hands, ways, elbows, free, eye, kid_eye, kid_hands
        self.alone, self.scarf, self.light, self.seen, self.before = alone, scarf, light, seen or {}, before
        for n, v in PARAMS.items():
            setattr(self, n, kw.pop(n, v))
        if kw:
            raise TypeError(f'no such part: {sorted(kw)}')

    def ground(self):
        return Frame().turned(yaw=self.turn)

    def hips(self):
        f, r, z = self.at
        g = self.ground()
        return Frame(g(f, r, WAIST + z - self.sink), g.f, g.r, g.u)

    def chest(self):
        return self.hips().turned((0, 0, 0), self.twist, self.lean, self.tilt)

    def head(self):
        """She holds it level, however she bends."""
        return self.chest().turned(NECK, self.look, self.nod - self.lean * .8, self.cock - self.tilt * .6)

    def mae(self):
        """Mae's own frame, on the ground under her."""
        f, r, z = self.kid
        step = 1.5 * abs(math.sin(math.tau * self.kid_step)) if self.kid_step else 0.0
        return self.ground().turned((MAE[0] + f, MAE[1] + r, z + step - self.sink), self.kid_yaw, self.kid_lean, self.kid_tilt)

    def mae_head(self):
        return self.mae().turned((.6, 0, KID), self.kid_look, self.kid_nod - self.kid_lean * .7, 0)

    def mae_arm(self, side):
        m = self.mae()
        a = m(KID_SHOULDER[0], side * KID_SHOULDER[1], KID_SHOULDER[2])
        h = self.kid_hands[0 if side > 0 else 1]
        if h:
            w = m(*h)
        elif side < 0 and self.rh is None:
            w = self.held()
        else:
            w = m(*(CANDLE if side > 0 else (1.4, -6.4, 11.6)))
        return (a, *joint(a, w, 6.2, 6.0, unit((-.5, side * 1.0, -.3))))

    def held(self):
        """Where the two hold hands: a little nearer to Mae, who has to reach up."""
        m = self.mae()
        return m(1.4, -7.8, 25.4)

    def arm(self, side):
        """shoulder, elbow, wrist."""
        c = self.chest()
        a = c(SHOULDER[0], side * SHOULDER[1], SHOULDER[2])
        h = self.rh if side > 0 else self.lh
        if side > 0 and h is None:
            w = self.held() if not self.alone else c(1.6, 8.6, -13.6)
        else:
            h = h or LEFT
            w = self.ground()(*h) if self.free else c(*h)
        hint = self.elbows[0 if side > 0 else 1] or (-.8, side * .7, -.2)
        return (a, *joint(a, w, UPPER, LOWER, unit(self.hips().way(*hint))))

    def past(self, n, of):
        """Where a place of theirs was n drawings ago, between two of them if need be."""
        if not self.before or n <= 0:
            return of(self)
        i = min(int(n), len(self.before) - 1)
        a, b = (self if i == 0 else self.before[i - 1]), self.before[i]
        return mix(of(a), of(b), min(1.0, n - i))


AHEAD = {'side-left': (8.4, 0), 'down-side-left': (0, 1.6), 'up-side-left': (3.0, 1.0)}         # there her mother's skirt would hide little Mae: she goes a step ahead of her


def staged(name, pose):
    """The pose as this view shows it."""
    if name in AHEAD and not pose.alone:
        pose = copy.copy(pose)
        f, r = AHEAD[name]
        pose.kid = pose.kid[0] + f, pose.kid[1] + r, pose.kid[2]
    if name in pose.seen:
        pose = copy.copy(pose)
        vars(pose).update(pose.seen[name])
    return pose
