"""His drawings, taken apart into layers and bones and written as Pixelorama projects (lib/rig.py), as the Sentinel's are."""
import os

from builders.common import ROOT
from handdrawn.sentinel import project
from handdrawn.thornmother.project import build

from .drawing import CX, GY, H, W, canvas, flame_at, hangs, layers
from .palette import PAL
from .poses import ACTIONS, poses
from .skeleton import BLADE, GUARD, SHOULDER, Pose, staged
from .views import DRAW, VIEWS

# small parts share the layer of the one they belong to
WITH = {'eyes': 'head', 'far bits': 'bits'}


class Figure(project.Figure):
    """Him as he is drawn in one view."""
    size, pal = (W, H), PAL
    loose = ('bits', 'far bits', 'smear', 'halo', 'cloak', 'hair', 'mantle', 'head', 'sword', 'lantern', 'right hand', 'left hand', 'right arm', 'left arm', 'right leg', 'left leg', 'pauldron', 'chest', 'coat')
    actions = {a: (n, beats) for a, (_, n, beats, _, _) in ACTIONS.items()}
    root, rest = 'coat', Pose

    def __init__(self, view):
        self.name, self.view = view, VIEWS[view]
        self.marks = {a: ' '.join(self.marked(p) for p in poses(a)) for a in ACTIONS}
        self.sort({id(p): layers(DRAW[view], p) for a in ACTIONS for p in poses(a)}, WITH)

    def marked(self, pose):
        """Where his left fist is, the flame of his lantern, and his right fist: xxyy for each, x + 50 to the right of his feet, and y above them. What he doesn't hold is drawn there by whoever shows him:
        the chain, the throne, the sword as it leaves him."""
        pose = staged(self.name, pose)
        out = [self.view.at(*pose.arm(-1)[2]), self.view.at(*(flame_at(pose) if not pose.chain else pose.arm(-1)[2])), self.view.at(*pose.arm(1)[2])]
        return ''.join(f'{max(0, min(99, round(x) + 50)):02d}{max(0, min(99, round(z))):02d}' for x, z in out)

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
            a, _, w = pose.arm(side)
            return a, w
        if part == 'pauldron':
            f, r, z = SHOULDER
            return chest(f, r, z), chest(f - 6, r, z + 9)
        if part.endswith('hand'):
            _, el, w = pose.arm(side)
            return w, tuple(q + .4 * (q - p) for p, q in zip(el, w))
        if part in ('sword', 'smear'):
            at, way = pose.sword()
            return at, tuple(p + (GUARD + BLADE) * q for p, q in zip(at, way))
        if part == 'lantern':
            at = pose.hook()
            return at, tuple(p + 20 * q for p, q in zip(at, hangs(pose)))
        return {'coat': (hips.o, hips(0, 0, -16)), 'chest': (chest.o, chest(0, 0, 18)), 'cloak': (chest(-9, 0, 20), chest(-16, 0, -20)), 'mantle': (chest(0, -6, 22), chest(0, -18, 8)), 'head': (head.o, head(0, 0, 16)), 'hair': (head.o, head(-8, 0, -6)),
                'halo': (pose.halo_at().o, pose.halo_at()(0, 0, 14))}.get(part, ((0, 0, 0), (0, 0, 8)))


def job(view):
    fig = Figure(view)
    return path_of(view), len(build(fig, path_of(view))), len(fig.order), view, fig.marks


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'hollow-keeper.pxo' if view == 'side' else f'hollow-keeper-{view}.pxo')


MARKS = os.path.join(ROOT, 'handdrawn', 'hollow-keeper-marks.json')
EIGHT = ('side', 'down-side', 'down', 'down-side-left', 'side-left', 'up-side-left', 'up', 'up-side')            # as the sheets have them: from east round to north-east
