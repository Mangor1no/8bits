"""His drawings, taken apart into layers and bones and written as Pixelorama projects (lib/rig.py), as the Sentinel's are."""
import os

from builders.common import ROOT
from handdrawn.sentinel import project
from handdrawn.thornmother.project import build

from .drawing import H, W, canvas, hangs, layers
from .palette import PAL
from .poses import ACTIONS, poses
from .skeleton import BLADE, GUARD, SHOULDER, Pose, staged
from .views import DRAW, VIEWS

# small parts share the layer of the one they belong to
WITH = {'eyes': 'head', 'far bits': 'bits'}


class Figure(project.Figure):
    """Him as he is drawn in one view."""
    size, pal = (W, H), PAL
    loose = ('bits', 'far bits', 'smear', 'cloak', 'slab', 'head', 'helm', 'sword', 'lantern', 'right hand', 'left hand', 'right arm', 'left arm', 'right leg', 'left leg', 'pauldron', 'chest', 'coat')
    actions = {a: (n, beats) for a, (_, n, beats, _, _) in ACTIONS.items()}
    root, rest = 'coat', Pose

    def __init__(self, view):
        self.name, self.view = view, VIEWS[view]
        self.sort({id(p): layers(DRAW[view], p) for a in ACTIONS for p in poses(a)}, WITH)

    def poses(self, action):
        return poses(action)

    def canvas(self):
        return canvas()

    def ends(self, part, pose):
        """Where a part's bone begins and where it points, in his own frame."""
        pose = staged(self.name, pose)
        side = -1 if part.startswith('left') else 1
        hips, chest, head = pose.hips(), pose.chest(), pose.head()
        if part.endswith('leg'):
            hip, _, ankle, _ = pose.leg(side)
            return hip, ankle
        if part.endswith('arm'):
            a, _, w = pose.arm(side)
            return a, w
        if part == 'pauldron':
            f, r, z = SHOULDER
            return chest(f, r, z), chest(f - 6, r, z + 9)
        if part.endswith('hand'):
            _, el, w = pose.arm(side)
            return w, tuple(q + .4 * (q - p) for p, q in zip(el, w))
        if part in ('sword', 'smear'):
            at, way = pose.sword()
            return at, tuple(p + (GUARD + BLADE) * q for p, q in zip(at, way))
        if part == 'lantern':
            at = pose.hook()
            return at, tuple(p + 20 * q for p, q in zip(at, hangs(pose)))
        return {'coat': (hips.o, hips(0, 0, -16)), 'chest': (chest.o, chest(0, 0, 18)), 'cloak': (chest(-9, 0, 20), chest(-16, 0, -20)), 'head': (head.o, head(0, 0, 16)), 'helm': (head.o, head(0, 0, 16)),
                'slab': (pose.slab().o, pose.slab()(-24, 0, 0)) if pose.load else (chest.o, chest(-24, 0, 20))}.get(part, ((0, 0, 0), (0, 0, 8)))


def job(view):
    fig = Figure(view)
    return path_of(view), len(build(fig, path_of(view))), len(fig.order)


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'keeper-21.pxo' if view == 'side' else f'keeper-21-{view}.pxo')
