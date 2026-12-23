"""His drawings, taken apart into layers and bones and written as Pixelorama projects (lib/rig.py), as the Sentinel's are."""
import os

from builders.common import ROOT
from handdrawn.sentinel import project
from handdrawn.thornmother.project import build

from .drawing import H, W, canvas, grip, layers, shield_frame
from .palette import PAL
from .poses import ACTIONS, poses
from .skeleton import SHOULDER, Pose, staged
from .views import DRAW, VIEWS

# small parts share the layer of the one they belong to
WITH = {'hair': 'head', 'right sleeve': 'right shoulder', 'left sleeve': 'left shoulder', 'hilt': 'left arm', 'smear': 'blade', 'guard': 'blade', 'flash': 'shield',
        'right tasset': 'tassets', 'left tasset': 'tassets'}


class Figure(project.Figure):
    """Him as he is drawn in one view."""
    size, pal, loose = (W, H), PAL, ('head', 'blade', 'hilt', 'guard', 'shield', 'cape')
    actions = {a: (n, beats) for a, (_, n, beats, _, _) in ACTIONS.items()}
    root, rest = 'faulds', Pose

    def __init__(self, view):
        self.name, self.view = view, VIEWS[view]
        self.sort({id(p): layers(DRAW[view], p) for a in ACTIONS for p in poses(a)}, WITH)

    def poses(self, action):
        return poses(action)

    def canvas(self):
        return canvas()

    def ends(self, part, pose):
        """Where a part's bone begins and where it points, in his own frame."""
        pose = staged(self.name, pose)
        side = -1 if part.startswith('left') else 1
        hips, chest, head = pose.hips(), pose.chest(), pose.head()
        if part.endswith('leg'):
            hip, _, ankle, _ = pose.leg(side)
            return hip, ankle
        if part.endswith('arm'):
            return pose.arm(side)[1:]
        if part.endswith('shoulder'):
            f, r, z = SHOULDER
            return chest(f, side * r, z), chest(f, side * (r + 2), z + 8)
        if part == 'blade':
            at, way = grip(pose)
            return at, tuple(p + 28 * q for p, q in zip(at, way))
        if part == 'shield':
            f = shield_frame(pose)
            return f.o, f(0, 0, 10)
        return {'tassets': (hips(7.4, 0, -4), hips(8, 0, -13)), 'faulds': (hips.o, hips(0, 0, 7)), 'chest': (chest.o, chest(0, 0, 16)),
                'cape': (chest(-6, 0, 16), chest(-8, 0, -4))}.get(part, (head.o, head(0, 0, 14)))


def job(view):
    fig = Figure(view)
    return path_of(view), len(build(fig, path_of(view))), len(fig.order)


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'mirror-knight.pxo' if view == 'side' else f'mirror-knight-{view}.pxo')
