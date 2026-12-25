"""The Banner of Concord: what is left when the crowd has run off between the stones (docs/script/arc-6-no-one-offered.md). It is the very banner that they followed: the same staff, the same cloth,
only that its sun is whole again. It has six rays, one for each of the peoples, each in the colour of its own. It stands there by itself, planted in the paving; nobody stands under it. From art/src:

    python3 -m handdrawn.vanguard.freed [--force]         writes art/handdrawn/banner-of-concord.pxo; then scripts/art cast

    shake 18     it hangs there; a breath opens it; one ray after another gets its colour back; then the wind of the morning takes it
    idle 12      it waves, slowly, over an empty street
"""
import math
import os
import sys

from builders.common import ROOT
from handdrawn.thornmother import project
from lib.pen import Canvas, Part, compose, flat

from .drawing import Eye, banner, clamp, near
from .palette import DARK as DIM
from .palette import PAL as NIGHT
from .skeleton import STAFF, Pose
from .views import VIEWS, whole

W, H, CX, GY = 88, 96, 30, 82
PAL = {**NIGHT, '1': (26, 34, 74), '2': (38, 58, 112), '3': (56, 90, 152), '4': (98, 144, 198), 'h': (122, 74, 34), 'i': (186, 124, 48), 'j': (238, 190, 96),                          # the blue of a clear morning, and a hem of gold
       's': (70, 46, 42), 't': (112, 78, 56), 'u': (158, 118, 80), 'm': (92, 58, 34), 'n': (142, 92, 40), 'p': (196, 138, 54), 'q': (238, 188, 84), 'r': (255, 232, 160),
       'b': (52, 50, 72), 'c': (80, 80, 104), 'd': (118, 122, 144), 'e': (166, 172, 186),                                                                                                # the stones that it stands between
       'A': (74, 82, 122), 'B': (238, 178, 72), 'C': (214, 226, 234), 'H': (232, 100, 62), 'I': (140, 208, 240), 'J': (80, 208, 190), 'K': (240, 146, 78)}
DARK = {**DIM, 'A': '2', 'B': 'i', 'C': '4', 'H': 'i', 'I': '4', 'J': '3', 'K': 'i'}
RAYS = 'BCHIJK'                                     # human, elf, dwarf, orc, merfolk, beastkin
IDLE, SHAKE = 12, 18
GLINT = {1: ['.S.', 'STS', '.S.'], 2: ['..S..', '..T..', 'STTTS', '..T..', '..S..'], 3: ['.R.', 'RTR', '.R.']}
HANGS = [1, .98, .8, .5, .3, .24, .22, .2, .2, .2, .2, .2, 0, -.18, .06, .14, .1, .1]                                              # how slack it is: it waits, a breath takes it, and then the wind


class Cloth(Eye):
    """lit: so many of its rays have their colour back."""
    lit = 6

    def dyed(self, x, y, k, hem):
        d, a = math.hypot(x, y), math.degrees(math.atan2(y, x))
        if d < 4.6:
            return 'q' if k == 0 else 'r' if d < 3 or k > 1 else 'S'
        n = round((a - 90) / 60) % 6                # from the one that points up, against the clock
        off = (a - 90 - 60 * n + 180 + 360) % 360 - 180
        if 5.4 < d < 11.4 and abs(math.radians(off)) * d < 2.9 - .3 * (d - 5.4):
            return RAYS[n] if n < self.lit else 'A'
        return ('hiij' if hem else '1234')[k]


def layers(p):
    """p: (action, drawing)"""
    action, i = p
    cv = Canvas(W, H, CX, GY)
    e = Cloth(cv, VIEWS['down'])
    if action == 'idle':
        slack, flow = .1 + .05 * math.sin(math.tau * i / IDLE), i / IDLE
    else:
        slack, flow = HANGS[i], (i * .05 if i < 12 else (i - 6) / IDLE)
        e.lit = clamp(i - 4, 0, 6)
    before = [Pose(staff=((0, 0, -3), (0, 90)))]
    pose = Pose(staff=((0, 0, -3), (0, 90)), slack=slack, flow=flow, wind=1.0 if action == 'idle' or i > 11 else .5, before=before * 4)
    banner(e, pose)
    whole(e, ('cloth',))
    parts = list(e.parts(['cloth', 'staff']).values())
    feet = Part(cv, 'stones', edge='o')             # four stones of the paving that it has pushed up
    for x, z, w, h, ch in ((-6, 1.4, 4.4, 2.4, 'c'), (4.6, 1.8, 4.6, 2.2, 'c'), (-2.6, -1.6, 4, 2.3, 'd'), (3, -1.9, 3.6, 2.1, 'd')):
        feet.fill([(x - w, z - h * .4), (x - w * .7, z + h * .8), (x + w * .6, z + h), (x + w, z + h * .1), (x + w * .8, z - h), (x - w * .6, z - h)], ch)
        feet.tone([(x - w * .8, z + h * .1), (x - w * .5, z + h * .8), (x + w * .5, z + h * .9), (x + w * .2, z + h * .2)], 'e' if ch == 'd' else 'd')
        feet.tone([(x - w * .5, z - h), (x + w * .8, z - h), (x + w, z), (x + w * .4, z - h * .4)], 'b')
    light = Part(cv, 'light', edge=None, crease=False)
    if action == 'shake' and 5 <= i < 11:           # the one that has just got its colour back glints
        n = i - 5
        a = math.radians(90 + 60 * n)
        x, z = e.v.at(*[p for p in _place(pose, 8.4 * math.cos(a), 8.4 * math.sin(a))])
        light.stamp(GLINT[2], near(x) - 2, near(z) + 2)
    if action == 'shake' and i in (13, 14, 15):     # and the point of the staff catches the sun
        rows = GLINT[{13: 1, 14: 2, 15: 3}[i]]
        light.stamp(rows, -(len(rows[0]) // 2), near(STAFF - 6) + len(rows) // 2)
    for q in range(5):                              # motes of the morning
        t = (i / (IDLE if action == 'idle' else 9) + q * .37) % 1
        if action == 'idle' or i > 11 + q:
            light.stamp(['T' if t < .5 else 'S'], near((-14, 9, 24, 38, 47)[q] + 3 * math.sin(TAU_ * t + q)), near(4 + 52 * t - 5 * (q % 2)))
    return compose([q for q in [feet, *parts, light] if q.mask.getbbox()], DARK, least=((4, '4321'), (4, 'rqpnm')))


TAU_ = math.tau


def _place(pose, x, y):
    """About where that is on the cloth as it hangs."""
    from .skeleton import FLY, HOIST
    u, w = x / FLY + .44, .5 - y / HOIST
    phi = math.radians(clamp(8 + 14 * u + 64 * pose.slack, 0, 88))
    return 0, -(u * FLY * math.cos(phi)), STAFF - 13.4 - HOIST * w - u * FLY * math.sin(phi)


class Banner(project.Figure):
    name, view, size, pal, loose = 'down', VIEWS['down'], (W, H), PAL, ('light',)
    actions, root, rest, part_of = {'idle': (IDLE, 2), 'shake': (SHAKE, 2)}, 'stones', staticmethod(lambda: ('idle', 0)), staticmethod(lambda layer: layer)

    def __init__(self):
        self.order = ['stones', 'cloth', 'staff', 'light']

    def poses(self, action):
        return [(action, i) for i in range(self.actions[action][0])]

    def drawn(self, p):
        return layers(p)

    def flat(self, p):
        return flat(layers(p), PAL)

    def canvas(self):
        return Canvas(W, H, CX, GY)

    def ends(self, part, p):
        return {'stones': ((0, 0, 0), (0, 0, 4)), 'staff': ((0, 0, 4), (0, 0, STAFF - 4))}.get(part, ((0, 0, STAFF - 14), (0, -24, STAFF - 20)))


PATH = os.path.join(ROOT, 'handdrawn', 'banner-of-concord.pxo')

if __name__ == '__main__':
    if os.path.exists(PATH) and '--force' not in sys.argv:
        raise SystemExit(f'{PATH} exists: it is the master now (edit it in Pixelorama); pass --force to redo it')
    print('wrote', PATH, len(project.build(Banner(), PATH)), 'frames')
