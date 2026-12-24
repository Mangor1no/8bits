"""Its drawings, taken apart into layers and bones and written as Pixelorama projects (lib/rig.py), as the Sentinel's are."""
import os

from builders.common import ROOT
from handdrawn.sentinel import project
from handdrawn.thornmother.project import build

from .drawing import LEGS, H, W, canvas, layers
from .palette import PAL
from .poses import ACTIONS, poses
from .skeleton import BACK, Pose, staged
from .views import DRAW, VIEWS

# small parts share the layer of the one they belong to
WITH = {'jaws': 'shield', 'far grains': 'grains', 'sting': 'tail 5'}


class Figure(project.Figure):
    """It as it is drawn in one view."""
    size, pal = (W, H), PAL
    loose = ('grains', 'far grains', 'smear', 'sting', *(f'tail {i}' for i in (5, 4, 3, 2, 1)), 'right claw', 'left claw', 'right arm', 'left arm', *LEGS, 'jaws', 'shield', 'back')
    actions = {a: (n, beats) for a, (_, n, beats, _, _) in ACTIONS.items()}
    root, rest = 'back', Pose

    def __init__(self, view):
        self.name, self.view = view, VIEWS[view]
        self.sort({id(p): layers(DRAW[view], p) for a in ACTIONS for p in poses(a)}, WITH)

    def poses(self, action):
        return poses(action)

    def canvas(self):
        return canvas()

    def ends(self, part, pose):
        """Where a part's bone begins and where it points, in its own frame."""
        pose = staged(self.name, pose)
        side = -1 if part.startswith('left') else 1
        if ' leg ' in part:
            hip, _, tip = pose.leg(int(part[-1]) - 1, side)
            return hip, tip
        if part.endswith('arm'):
            a, _, w = pose.arm(side)
            return a, w
        if part.endswith('claw'):
            f = pose.claw(side)
            return f.o, f(24, 0, 0)
        if part.startswith('tail'):
            at, i = pose.bits(), int(part[-1])
            return at[i - 1], at[i]
        if part == 'sting':
            return pose.bits()[5], pose.hook()[-1]
        s, b = pose.shield(), pose.back()
        return {'shield': (s.o, s(16, 0, 0)), 'back': (b.o, b(-BACK, 0, 0))}.get(part, ((0, 0, 0), (0, 0, 8)))


def job(view):
    fig = Figure(view)
    return path_of(view), len(build(fig, path_of(view))), len(fig.order)


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'sandshade-scorpion.pxo' if view == 'side' else f'sandshade-scorpion-{view}.pxo')
