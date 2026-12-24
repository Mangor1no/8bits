"""Its drawings, taken apart into layers and bones and written as Pixelorama projects (lib/rig.py), as the Sentinel's are."""
import os

from builders.common import ROOT
from handdrawn.sentinel import project
from handdrawn.thornmother.project import build

from .drawing import H, W, canvas, layers
from .palette import PAL
from .poses import ACTIONS, poses
from .skeleton import MOUTH, SHOULDER, STACK, Pose, staged
from .views import DRAW, PARTS, VIEWS

# small parts share the layer of the one they belong to
WITH = {'far air': 'air', 'yoke': 'belly', 'smear': 'hammer'}


class Figure(project.Figure):
    """It as it is drawn in one view."""
    size, pal = (W, H), PAL
    loose = ('air', *(p for p in PARTS if p not in ('hips', 'yoke')))
    actions = {a: (n, beats) for a, (_, n, beats, _, _) in ACTIONS.items()}
    root, rest = 'hips', Pose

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
        hips, chest, helm = pose.hips(), pose.chest(), pose.helm()
        if part.endswith('leg'):
            hip, _, ankle, _ = pose.leg(side)
            return hip, ankle
        if part.endswith('arm'):
            a, _, w = pose.arm(side)
            return a, w
        if part.endswith('dome'):
            f, r, z = SHOULDER
            return chest(f, side * r, z), chest(f, side * (r + 8), z + 9)
        if part in ('hammer', 'left hand', 'held'):
            t = pose.tool(1 if part == 'hammer' else -1)
            return t.o, t(12, 0, 0)
        if part == 'chimney':
            return chest(*STACK[0]), chest(*STACK[1])
        if part == 'grate':
            return chest(*MOUTH), chest(MOUTH[0], 0, MOUTH[2] + 8)
        return {'hips': (hips.o, hips(0, 0, 8)), 'belly': (chest.o, chest(0, 0, 20)), 'head': (helm.o, helm(0, 0, 14))}.get(part, ((0, 0, 0), (0, 0, 8)))


def job(view):
    fig = Figure(view)
    return path_of(view), len(build(fig, path_of(view))), len(fig.order)


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'cinder-golem.pxo' if view == 'side' else f'cinder-golem-{view}.pxo')
