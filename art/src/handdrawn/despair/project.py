"""Their drawings, taken apart into layers and bones and written as Pixelorama projects (lib/rig.py), as the Sentinel's are."""
import os

from builders.common import ROOT
from handdrawn.sentinel import project
from handdrawn.thornmother.project import build

from .drawing import H, W, canvas, layers
from .palette import PAL
from .poses import ACTIONS, poses
from .skeleton import Pose, staged
from .views import DRAW, PARTS, VIEWS


class Figure(project.Figure):
    """The two of them as they are drawn in one view."""
    size, pal = (W, H), PAL
    loose = tuple(p for p in PARTS if p != 'pool')
    actions = {a: (n, beats) for a, (_, n, beats, _, _) in ACTIONS.items()}
    root, rest = 'pool', Pose

    def __init__(self, view):
        self.name, self.view = view, VIEWS[view]
        self.sort({id(p): layers(DRAW[view], p) for a in ACTIONS for p in poses(a)}, {})

    def poses(self, action):
        return poses(action)

    def canvas(self):
        return canvas()

    def ends(self, part, pose):
        """Where a part's bone begins and where it points, in its own frame."""
        pose = staged(self.name, pose)
        m, side = pose.mae(), -1 if 'left' in part else 1
        if part.startswith('mae') and part.endswith('arm'):
            a, _, w = pose.mae_arm(side)
            return a, w
        if part in ('mae', 'mae legs', 'candle'):
            return m(0, 0, 4), m(0, 0, 18)
        if part in ('mae head', 'bunches'):
            h = pose.mae_head()
            return h(0, 0, -4), h(0, 0, 5)
        if part.endswith('arm'):
            a, _, w = pose.arm(side)
            return a, w
        if part.endswith('hand'):
            w, c = pose.arm(side)[2], pose.chest()
            return w, tuple(p + 5 * q for p, q in zip(w, c.f))
        h, c, skull = pose.hips(), pose.chest(), pose.head()
        return {'pool': ((0, 0, 0), (0, 0, 8)), 'skirt': (h.o, (h.o[0], h.o[1], 4)), 'body': (c.o, c(0, 0, 14)), 'braid': (skull(-6, 0, -3), c(-7, 0, 5)), 'scarf': (c(0, 0, 17), c(5, 0, 18)), 'scarf front': (c(5, 2, 17), c(5, 2, 6)),
                'scarf end': (c(-5.6, -3, 18), c(-8, -3, 0))}.get(part, (skull.o, skull(0, 0, 8)))


def job(view):
    fig = Figure(view)
    return path_of(view), len(build(fig, path_of(view))), len(fig.order)


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'despair.pxo' if view == 'side' else f'despair-{view}.pxo')
