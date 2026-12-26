"""Her drawings, taken apart into layers and bones and written as Pixelorama projects (lib/rig.py), as the Sentinel's are."""
import os

from builders.common import ROOT
from handdrawn.sentinel import project
from handdrawn.thornmother.project import build

from .drawing import BACK, FRONT, H, W, canvas, layers
from .palette import PAL
from .poses import ACTIONS, poses
from .skeleton import CHEST, Pose, staff_of, staged
from .views import DRAW, VIEWS

# small parts share the layer of the one they belong to
WITH = {'face': 'head', 'ears': 'head', 'cloth': 'flag', 'staff': 'flag', 'smear behind': 'smear'}


class Figure(project.Figure):
    """She as she is drawn in one view."""
    size, pal, loose = (W, H), PAL, ('drops', 'smear', 'smear behind', 'cloth', 'staff', 'fin', 'right hand', 'left hand', 'hair', 'right lock', 'left lock')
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
        """Where a part's bone begins and where it points, in her own frame."""
        pose = staged(self.name, pose)
        side = -1 if part.startswith('left') else 1
        head, tail = pose.head(), pose.tail_at(8)
        if part.endswith('arm'):
            return pose.arm(side)[:2]
        if part.endswith('hand'):
            _, e, w = pose.arm(side)
            return w, tuple(b + (b - a) * .5 for a, b in zip(e, w))
        if part.endswith('lock'):
            _, high, out = FRONT[0][:3]
            return head(0, side * out, high), head(0, side * out, high - 16)
        if part.startswith('hair'):
            return head(-BACK[2][2], 0, 3), head(-24, 0, 6)
        if part == 'flag':
            return staff_of(pose)[:2]
        if part == 'fin':
            return tail[-1], tuple(b + (b - a) * 2 for a, b in zip(tail[-2], tail[-1]))
        return {'body': (pose.body(0, 0, 0), pose.body(0, 0, CHEST)), 'tail': (tail[0], tail[4])}.get(part, (head.o, head(0, 0, 12)))


def job(view):
    fig = Figure(view)
    return path_of(view), len(build(fig, path_of(view))), len(fig.order)


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'siren.pxo' if view == 'side' else f'siren-{view}.pxo')
