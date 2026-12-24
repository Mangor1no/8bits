"""Its drawings, taken apart into layers and bones and written as Pixelorama projects (lib/rig.py), as the Sentinel's are."""
import os

from builders.common import ROOT
from handdrawn.sentinel import project
from handdrawn.thornmother.project import build

from .drawing import H, W, canvas, layers
from .palette import PAL
from .poses import ACTIONS, poses
from .skeleton import SHOULDER, TOP, Pose, staged
from .views import DRAW, PARTS, VIEWS


class Figure(project.Figure):
    """It as it is drawn in one view."""
    size, pal = (W, H), PAL
    loose = ('echo', *(p for p in PARTS if p != 'table'))
    actions = {a: (n, beats) for a, (_, n, beats, _, _) in ACTIONS.items()}
    root, rest = 'table', Pose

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
        side = -1 if part.startswith('left') else 1
        chest, skull = pose.chest(), pose.head()
        if part.endswith('arm'):
            a, _, w = pose.arm(side)
            return a, w
        if part.endswith('hand'):
            _, t = pose.hand(side)
            return t.o, t(10, 0, 0)
        if part == 'chain':
            return chest(0, SHOULDER[1], 6), chest(0, -SHOULDER[1], 6)
        return {'table': ((0, 0, 0), (0, 0, TOP)), 'body': (chest.o, chest(0, 0, 14)), 'echo': (chest.o, chest(-14, 0, 0))}.get(part, (skull.o, skull(0, 0, 12)))


def job(view):
    fig = Figure(view)
    return path_of(view), len(build(fig, path_of(view))), len(fig.order)


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'echo.pxo' if view == 'side' else f'echo-{view}.pxo')
