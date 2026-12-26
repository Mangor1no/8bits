"""His drawings, taken apart into layers and bones and written as Pixelorama projects (lib/rig.py), as the Sentinel's are."""
import os

from builders.common import ROOT
from handdrawn.sentinel import project
from handdrawn.thornmother.project import build

from .drawing import CRACKS, CX, GY, SIX, H, W, canvas, flame_at, hangs, layers, seen_at
from .palette import PAL
from .poses import ACTIONS, poses
from .skeleton import BLADE, GUARD, SHOULDER, Pose, staged
from .views import DRAW, VIEWS

WITH = {'drops': 'smear', 'comet': 'smear'}        # small parts share the layer of the one they belong to
BODY = {'coat', 'chest', 'left arm', 'right arm', 'pauldron'}


class Figure(project.Figure):
    """Him as he is drawn in one view."""
    size, pal = (W, H), PAL
    loose = ('smear', 'flakes', 'hair', 'head', 'sword', 'lantern', 'right hand', 'left hand', 'right arm', 'left arm', 'right leg', 'left leg', 'pauldron', 'chest', 'coat')
    actions = {a: (n, beats) for a, (_, n, beats, _, _) in ACTIONS.items()}
    root, rest = 'coat', Pose

    def __init__(self, view):
        self.name, self.view = view, VIEWS[view]
        drawn = {id(p): layers(DRAW[view], p) for a in ACTIONS for p in poses(a)}
        self.marks = {a: ' '.join(self.marked(p, drawn[id(p)]) for p in poses(a)) for a in ACTIONS}
        self.sort(drawn, WITH)

    def marked(self, pose, drawn):
        """Where on him the six cracks can be, then his flame and the point of his sword: xxyy for each, x + 50 to the right of his feet and y above them. '....' where there is no room for it."""
        pose, over = staged(self.name, pose), {}
        for name, _, mk in drawn:
            box = mk.getbbox()
            for y in range(box[1], box[3]) if box else ():
                for x in range(box[0], box[2]):
                    if mk.getpixel((x, y)):
                        over[x, y] = name
        out = []
        for shape, (front, back) in zip(CRACKS, SIX):
            (x, y), at = seen_at(self.view, max((front(pose), back(pose)), key=lambda q: self.view.near(q[0], q[1]))), None
            for i, j in ((0, 0), (0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, 1), (1, -1), (-1, -1), (0, 2), (2, 0), (-2, 0), (0, -2)):
                if not at and all(over.get((x + i + a, y + j + b)) in BODY for a, b in shape):
                    at = x + i, y + j
            out.append(at)
        way = pose.way()
        tip = tuple(p + (GUARD + BLADE) * q for p, q in zip(pose.arm(1)[2], way))
        out += [seen_at(self.view, flame_at(pose)), None if 'sword' in pose.gone else seen_at(self.view, tip)]
        return ''.join(f'{max(0, min(99, q[0] - CX + 50)):02d}{max(0, min(99, GY - 1 - q[1])):02d}' if q and pose.at[2] > -20 and not pose.dust else '....' for q in out)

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
            at, way = pose.arm(1)[2], pose.way()
            return at, tuple(p + (GUARD + BLADE) * q for p, q in zip(at, way))
        if part == 'lantern':
            at = pose.arm(-1)[2]
            return at, tuple(p + 20 * q for p, q in zip(at, hangs(pose)))
        return {'coat': (hips.o, hips(0, 0, -16)), 'chest': (chest.o, chest(0, 0, 18)), 'head': (head.o, head(0, 0, 16)), 'hair': (head.o, head(-6, 0, 22))}.get(part, ((0, 0, 0), (0, 0, 8)))


def job(view):
    fig = Figure(view)
    return path_of(view), len(build(fig, path_of(view))), len(fig.order), view, fig.marks


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'shadow-lio.pxo' if view == 'side' else f'shadow-lio-{view}.pxo')


MARKS = os.path.join(ROOT, 'handdrawn', 'shadow-lio-marks.json')
EIGHT = ('side', 'down-side', 'down', 'down-side-left', 'side-left', 'up-side-left', 'up', 'up-side')            # as the sheets have them: from east round to north-east
