"""Its drawings, taken apart into layers and bones and written as Pixelorama projects (lib/rig.py), as the Sentinel's are."""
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
    """All of them as they are drawn in one view."""
    size, pal = (W, H), PAL
    loose = tuple(p for p in PARTS if p != 'flood')
    actions = {a: (n, beats) for a, (_, n, beats, _, _) in ACTIONS.items()}
    root, rest = 'flood', Pose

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
        if part.startswith('man'):
            f = pose.man(int(part.split()[1])).frame(pose.ground())
            return f(0, 0, 2), f(0, 0, 22)
        side = -1 if part.startswith('left') else 1
        if part.endswith('arm'):
            a, _, w = pose.arm(side)
            return a, w
        if part.endswith('hand'):
            w, c = pose.arm(side)[2], pose.chest()
            return w, tuple(p + 6 * q for p, q in zip(w, c.f))
        if part in ('staff', 'cloth'):
            return pose.pole_ends()[:2]
        d, chest, skull = pose.disc(), pose.chest(), pose.head()
        return {'flood': ((0, 0, 0), (0, 0, 8)), 'shield': (d.o, d(12, 0, 0)), 'legs': (pose.hips().o, pose.hips()(0, 0, -6)), 'body': (chest.o, chest(0, 0, 9)),
                'cloak': (chest(-4, 0, 9), chest(-10, 0, -4))}.get(part, (skull.o, skull(0, 0, 9)))


def job(view):
    fig = Figure(view)
    return path_of(view), len(build(fig, path_of(view))), len(fig.order)


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'vanguard.pxo' if view == 'side' else f'vanguard-{view}.pxo')
