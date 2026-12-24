"""His drawings, taken apart into layers and bones and written as Pixelorama projects (lib/rig.py), as the Sentinel's are."""
import os

from builders.common import ROOT
from handdrawn.sentinel import project
from handdrawn.thornmother.project import build

from .drawing import H, W, cap_line, canvas, hand_frame, layers
from .palette import PAL
from .poses import ACTIONS, poses
from .skeleton import BACK, Pose, staged
from .views import DRAW, VIEWS

# small parts share the layer of the one they belong to
WITH = {'eyes': 'head', 'tusks': 'head', 'right ear': 'head', 'left ear': 'head', 'far bits': 'bits', 'smear': 'bits'}


class Figure(project.Figure):
    """Him as he is drawn in one view."""
    size, pal, loose = (W, H), PAL, ('bits', 'far bits', 'smear', 'cap', 'head', 'tusks', 'right ear', 'left ear', 'right hand', 'left hand', 'right arm', 'left arm', 'right leg', 'left leg', 'bulk')
    actions = {a: (n, beats) for a, (_, n, beats, _, _) in ACTIONS.items()}
    root, rest = 'bulk', Pose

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
        if part.endswith('leg'):
            hip, _, ankle, _ = pose.leg(side)
            return hip, ankle
        if part.endswith('arm'):
            shoulder, _, wrist = pose.arm(side)
            return shoulder, wrist
        if part.endswith('hand'):
            f = hand_frame(pose, side)
            return f.o, f(0, 0, 9)
        if part == 'cap':
            line = cap_line(pose)
            return line[0], line[-1]
        if part == 'head':
            f = pose.skull()
            return f.o, f(12, 0, 0)
        return {'bulk': (pose.hips().o, pose.back(BACK + 24, 0, 0))}.get(part, ((0, 0, 0), (0, 0, 8)))


def job(view):
    fig = Figure(view)
    return path_of(view), len(build(fig, path_of(view))), len(fig.order)


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'avalanche-troll.pxo' if view == 'side' else f'avalanche-troll-{view}.pxo')
