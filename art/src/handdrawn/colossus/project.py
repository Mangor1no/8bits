"""Its drawings, taken apart into layers and bones and written as Pixelorama projects (lib/rig.py), as the Sentinel's are."""
import os

from builders.common import ROOT
from handdrawn.sentinel import project
from handdrawn.thornmother.project import build

from .drawing import H, W, canvas
from .palette import PAL
from .poses import ACTIONS, poses
from .skeleton import Pose, staged
from .views import ORDER, VIEWS, layers


class Figure(project.Figure):
    """It as it is drawn in one view."""
    size, pal, loose = (W, H), PAL, tuple(ORDER)
    actions = {a: (n, beats) for a, (_, n, beats, _, _) in ACTIONS.items()}
    root, rest = 'body', Pose

    def __init__(self, view):
        self.name, self.view = view, VIEWS[view]
        self.sort({id(p): layers(p, view) for a in ACTIONS for p in poses(a)}, {})

    def poses(self, action):
        return poses(action)

    def canvas(self):
        return canvas()

    def ends(self, part, pose):
        """Where a part's bone begins and where it points, in its own frame."""
        pose = staged(self.name, pose)
        side = -1 if part.startswith('left') else 1
        if part.endswith('leg'):
            hip, _, ankle = pose.leg(side)
            return hip, ankle
        if part.endswith('arm'):
            a, _, w = pose.arm(side)
            return a, w
        if part == 'sun':
            q = pose.sun()
            return q, (*q[:2], q[2] + 16)
        return pose.hips().o, pose.chest()(0, 0, 34)


def job(view):
    fig = Figure(view)
    return path_of(view), len(build(fig, path_of(view))), len(fig.order)


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'colossus.pxo' if view == 'side' else f'colossus-{view}.pxo')
