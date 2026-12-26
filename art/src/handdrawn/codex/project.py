"""Its drawings, taken apart into layers and bones and written as Pixelorama projects (lib/rig.py), as the Sentinel's are."""
import os

from builders.common import ROOT
from handdrawn.sentinel import project
from handdrawn.thornmother.project import build

from .drawing import SHOULDER, TALL, H, W, canvas, layers
from .palette import PAL
from .poses import ACTIONS, poses
from .skeleton import Pose, staged
from .views import DRAW, PARTS, VIEWS


class Figure(project.Figure):
    """It as it is drawn in one view."""
    size, pal = (W, H), PAL
    loose = tuple(p for p in PARTS if p != 'robe')
    actions = {a: (n, beats) for a, (_, n, beats, _, _) in ACTIONS.items()}
    root, rest = 'robe', Pose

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
        hips, chest, head, g = pose.hips(), pose.chest(), pose.head(), pose.ground()
        if part.endswith('arm'):
            a, _, w = pose.arm(side)
            return a, w
        if part.endswith('sleeve'):
            _, el, w = pose.arm(side)
            return el, w
        if part.endswith('hand'):
            _, el, w = pose.arm(side)
            return w, tuple(q + .4 * (q - p) for p, q in zip(el, w))
        if part.endswith('cape'):
            f, r, z = SHOULDER
            return chest(f, side * r, z), chest(f - 4, side * (r + 4), z - 12)
        lies = g(*pose.at[:2], 0)
        return {'robe': (hips.o, lies), 'pool': (lies, g(pose.at[0] + 14, pose.at[1], 0)), 'raft': (lies, g(pose.at[0], pose.at[1] + 12, 0)), 'stuck': (hips.o, hips(6, 0, -14)), 'collar': (chest(-4, 0, 21), chest(-12, 0, 36)), 'tail': (chest(-8, 0, 8), chest(-16, 0, -10)),
                'body': (chest.o, chest(0, 0, 18)), 'mantle': (chest(0, 0, 21), chest(-10, 0, 16)), 'ribbon': (head(-4, 0, -TALL), head(-4, 0, -TALL - 14)), 'head': (head.o, head(0, 0, 11)), 'drips': (hips.o, hips(0, 0, 10)), 'left smear': (chest(6, -14, 10), chest(16, -8, 10)), 'right smear': (chest(6, 14, 10), chest(16, 8, 10))}[part]


def job(view):
    fig = Figure(view)
    return path_of(view), len(build(fig, path_of(view))), len(fig.order)


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'codex.pxo' if view == 'side' else f'codex-{view}.pxo')
