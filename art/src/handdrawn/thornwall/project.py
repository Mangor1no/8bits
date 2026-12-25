"""Its drawings, taken apart into layers and bones and written as Pixelorama projects (lib/rig.py), as the Sentinel's are."""
import os

from builders.common import ROOT
from handdrawn.sentinel import project
from handdrawn.thornmother.project import build

from .drawing import LONG, SHOULDER_AT, H, W, canvas, horn_path, layers
from .palette import PAL
from .poses import ACTIONS, poses
from .skeleton import NEST, Pose, staged
from .views import DRAW, PARTS, VIEWS


class Figure(project.Figure):
    """It as it is drawn in one view."""
    size, pal = (W, H), PAL
    loose = tuple(p for p in PARTS if p != 'belt')
    actions = {a: (n, beats) for a, (_, n, beats, _, _) in ACTIONS.items()}
    root, rest = 'belt', Pose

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
        hips, chest, head = pose.hips(), pose.chest(), pose.head()
        if part.endswith('leg'):
            hip, _, ankle, _ = pose.leg(side)
            return hip, ankle
        if part.endswith('arm'):
            a, _, w = pose.arm(side)
            return a, w
        if part.endswith('hand'):
            _, el, w = pose.arm(side)
            return w, tuple(q + .4 * (q - p) for p, q in zip(el, w))
        if part.endswith('wing'):
            f = pose.wing(side)
            return f(6, 0, -6), f(6, 0, LONG - 6)
        if part.endswith('shoulder'):
            f, r, z = SHOULDER_AT
            return chest(f, side * r, z), chest(f, side * (r + 4), z + 9)
        if part.endswith('arch'):
            path = horn_path(pose, side)
            return path[0][0], path[4][0]
        return {'belt': (hips.o, hips(0, 0, 8)), 'basket': (chest.o, chest(0, 0, 20)), 'nest': (chest(*NEST), chest(NEST[0], 0, NEST[2] + 8)), 'head': (head.o, head(0, 0, 12)),
                'trails': (chest(-9, 0, 28), chest(-13, 0, 8))}[part]


def job(view):
    fig = Figure(view)
    return path_of(view), len(build(fig, path_of(view))), len(fig.order)


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'thornwall.pxo' if view == 'side' else f'thornwall-{view}.pxo')
