"""Its drawings, taken apart into layers and bones and written as Pixelorama projects (lib/rig.py), as the Sentinel's are."""
import os

from builders.common import ROOT
from handdrawn.sentinel import project
from handdrawn.thornmother.project import build

from .drawing import HEAD, HINGE, H, W, canvas, layers
from .palette import PAL
from .poses import ACTIONS, poses
from .skeleton import Pose, staged
from .views import DRAW, PARTS, VIEWS

# small parts share the layer of the one they belong to
WITH = {'far air': 'air', 'smear': 'tail'}


class Figure(project.Figure):
    """It as it is drawn in one view."""
    size, pal = (W, H), PAL
    loose = ('air', *PARTS)
    actions = {a: (n, beats) for a, (_, n, beats, _, _) in ACTIONS.items()}
    root, rest = 'body', Pose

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
        k = pose.px()
        return tuple(tuple(v * k for v in q) for q in self.bone(part, pose, HEAD[pose.coat] / k))

    @staticmethod
    def bone(part, pose, h):
        side = -1 if part.startswith('left') else 1
        body, back, chest, head = pose.body(), pose.back(), pose.chest(), pose.head()
        if part.endswith(('fore', 'hind')):
            hip, _, ankle, _ = pose.leg(1 if part.endswith('fore') else -1, side)
            return hip, ankle
        if part.endswith('wing'):
            w = pose.wing(side)
            return w.o, w(-4 / pose.px(), side * 11 / pose.px(), 9 / pose.px())
        if part == 'tail':
            line = pose.bits()
            return line[0], line[-1]
        if part == 'club':
            c = pose.club()
            return c.o, c(10, 0, 0)
        return {'mountain': (back(-6, 0, 10), back(-6, 0, 36)), 'neck': (chest(9, 0, 3), head(-3 * h, 0, 0)), 'head': (head.o, head(18 * h, 0, 0)), 'jaw': (head(HINGE[0] * h, 0, HINGE[2] * h), head(20 * h, 0, HINGE[2] * h)),
                'body': (body.o, body(0, 0, 10))}.get(part, ((0, 0, 0), (0, 0, 8)))


def job(view):
    fig = Figure(view)
    return path_of(view), len(build(fig, path_of(view))), len(fig.order)


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'magma-drake.pxo' if view == 'side' else f'magma-drake-{view}.pxo')
