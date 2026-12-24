"""Its drawings, taken apart into layers and bones and written as Pixelorama projects (lib/rig.py), as the Sentinel's are."""
import os

from builders.common import ROOT
from handdrawn.sentinel import project
from handdrawn.thornmother.project import build

from .drawing import H, W, arm_of, canvas, layers
from .palette import PAL
from .poses import ACTIONS, poses
from .skeleton import BIG, FRONT, RAIL, REAR, SMALL, TRACK, Pose, staged
from .views import DRAW, VIEWS

# small parts share the layer of the one they belong to
WITH = {'mouth': 'canvas', 'rim': 'canvas', 'rags': 'canvas', 'collar': 'shafts', 'bells': 'shafts', 'right shaft': 'shafts', 'left shaft': 'shafts', 'axles': 'bed', 'board': 'bed', 'rope': 'bed', 'barrel': 'bed', 'tail lamp': 'bed',
        **{f'{s} {e} hub': f'{s} {e} wheel' for s in ('right', 'left') for e in ('front', 'back')}, **{f'{s} {e} wheel off': f'{s} {e} wheel' for s in ('right', 'left') for e in ('front', 'back')},
        **{f'{s} fingers {f}': 'canvas' for side, s in ((1, 'right'), (-1, 'left')) for f, _ in RAIL[side]}}


class Figure(project.Figure):
    """The wagon as it is drawn in one view."""
    size, pal, loose = (W, H), PAL, ('right front wheel', 'right back wheel', 'left front wheel', 'left back wheel', 'right hand', 'left hand', 'cargo', 'bed')
    actions = {a: (n, beats) for a, (_, n, beats, _, _) in ACTIONS.items()}
    root, rest = 'canvas', Pose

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
        bed, base = pose.bed(), pose.chassis()
        if part.endswith('wheel'):
            f, z = (FRONT, SMALL) if 'front' in part else (REAR, BIG)
            return base(f, side * TRACK, z), base(f, side * TRACK, 2 * z)
        if part.endswith(' arm'):
            return arm_of(pose, side)[:2]
        if part.endswith(' hand'):
            _, e, w = arm_of(pose, side)
            return w, tuple(b + (b - a) * .3 for a, b in zip(e, w))
        if part.endswith('lantern'):
            return bed(30, side * 5, 36), bed(30, side * 5, 28)
        if part == 'cargo':
            f, r, z = pose.cargo or (44, 0, 20)
            return base(f, r, z), base(f, r, z + 8)
        return {'shafts': (base(19, 0, 9.4), base(47, 0, 16.6)), 'bed': (base(-20, 0, 14), base(20, 0, 14))}.get(part, (bed(0, 0, 24), bed(0, 0, 46)))


def job(view):
    fig = Figure(view)
    return path_of(view), len(build(fig, path_of(view))), len(fig.order)


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'caravan.pxo' if view == 'side' else f'caravan-{view}.pxo')
