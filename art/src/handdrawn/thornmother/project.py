"""Her drawings, taken apart into layers and bones and written as Pixelorama projects (lib/rig.py)."""
import math
import os

from PIL import Image

from builders.common import ROOT
from lib.pen import colour, faults
from lib.rig import Bone, Rig, bone_angle

from . import DRAW, VIEWS
from .drawing import GROUND, H, W, canvas, ink, layers
from .palette import PAL
from .poses import ACTIONS, FPS, poses
from .skeleton import DEPTH, HEAD, NECK, SHOULDER, Pose, staged

# the layers of each view, back to front (views.draw): a part that is before her in some poses and behind her in others has one
# for each; the rest of the canes and strands that lie together share theirs
FRONT = ['smear behind', 'thorns', 'sparks', 'veil behind', 'far arm', 'gown', 'trunk', 'light', 'near arm', 'light held', 'veil', 'glints',
         'hood', 'face', 'smear', 'left arm', 'whip', 'right arm', 'light over', 'crack', 'tears']
BACK = ['smear behind', 'whip behind', 'thorns', 'sparks', 'veil behind', 'left arm behind', 'right arm behind', 'gown', 'trunk',
        'hood', 'veil', 'glints', 'thorns over', 'sparks over', 'smear', 'left arm', 'right arm', 'whip', 'fist', 'crack', 'tears']
NAMES = {'cane': 'thorns', 'strand': 'veil'}
ASIDE = 5, 6                                        # the canvas's top left: where the handles of undrawn parts line up


def part_of(layer):
    """The part a layer holds."""
    for word in (' over', ' behind', ' held'):
        layer = layer.removesuffix(word)
    return {'far arm': 'left arm', 'near arm': 'right arm', 'glints': 'sparks'}.get(layer, layer)


class Figure:
    """Her as she is drawn in one view: what a project is made from. order: its layers, back to front; loose: the parts that may
    lie apart from the rest."""
    size, pal, actions, loose = (W, H), PAL, {a: (n, beats) for a, (_, n, beats, _, _) in ACTIONS.items()}, ('tears', 'crack')
    root, rest, part_of = 'gown', Pose, staticmethod(part_of)       # the bone all others hang from; how it stands at rest

    def __init__(self, view):
        self.name, self.view, self.order = view, VIEWS[view], FRONT if view in ('down', 'down-side', 'side') else BACK

    def poses(self, action):
        return poses(action)

    def drawn(self, pose):
        return [(NAMES.get(name, name), ink_, mask) for name, ink_, mask in layers(DRAW[self.name], pose)]

    def flat(self, pose):
        return ink(DRAW[self.name], pose)

    def grouped(self, pose):
        return grouped(self, pose)

    def canvas(self):
        return canvas()

    def grounded(self, q):
        """A place on the game's ground, as if it lay on hers."""
        return q[0], q[1], q[2] + (GROUND - DEPTH) * (q[0] * self.view.s - q[1] * self.view.c)

    def ends(self, part, pose):
        """Where a part's bone begins and where it points, in her own frame."""
        pose = staged(self.name, pose)
        if part.endswith(' arm'):
            side = 1 if part == 'right arm' else -1
            return pose.body(0, side * SHOULDER[0], SHOULDER[1]), pose.hand(side)
        if part in ('whip', 'fist', 'smear', 'crack', 'tears'):
            a = pose.body(0, 0, NECK) if part == 'tears' else self.grounded(pose.crack[1]) if part == 'crack' and pose.crack else pose.hand(1)
            return a, self.grounded(pose.whip[-1]) if part == 'whip' and pose.whip else (a[0], a[1], a[2] + 8)
        if part == 'light':
            a = pose.light()
            return a, (a[0], a[1], a[2] + 6)
        return {'gown': ((0, 0, 0), (0, 0, 36)), 'trunk': (pose.body(0, 0, 40), pose.body(0, 0, NECK)),
                'face': (pose.head(), pose.body(10, 0, HEAD)), 'hood': (pose.body(0, 0, NECK), pose.body(0, 0, HEAD + 14))}.get(
            part, (pose.body(0, 0, HEAD + 8), pose.body(-8 if part == 'veil' else 0, 0, HEAD + (0 if part == 'veil' else 24))))


def grouped(fig, pose):
    """The parts of this drawing, those of one layer laid together: {layer: its image}, back to front."""
    res, at = {}, 0
    for name, ink_, mask in fig.drawn(pose):
        at = next((i for i in range(at, len(fig.order)) if fig.part_of(fig.order[i]) == name), None)
        assert at is not None, f'{fig.name}: {name} lies where no layer is for it'
        im = colour(ink_, mask, fig.pal)
        if fig.order[at] in res:
            res[fig.order[at]].alpha_composite(im)
        else:
            res[fig.order[at]] = im
    return res


def bone(fig, layer, pose):
    """Where a layer's bone is in a pose, and the way it points: ((x, y), radians), on the canvas."""
    a, b = (fig.view.at(*q) for q in fig.ends(fig.part_of(layer), pose))
    if math.dist(a, b) < 1:
        b = a[0], a[1] + 1
    x, y = fig.canvas().xy(*a)
    return (min(max(round(x), 0), fig.size[0] - 1), min(max(round(y), 0), fig.size[1] - 1)), bone_angle(b[0] - a[0], a[1] - b[1])


def rig(fig):
    rest = fig.rest()
    bones = [Bone(fig.root, None, *bone(fig, fig.root, rest), 24)]
    bones += [Bone(layer, fig.root, *bone(fig, layer, rest), 12) for layer in fig.order if layer != fig.root]
    return Rig(fig.size, bones, fig.order)


def frame(r, fig, pose):
    """One drawing, taken apart for the rig: {layer: (its image, where that lies at rest, its bone's move, its angle)}."""
    drawn, parts, idle, (w, h) = fig.grouped(pose), {}, 0, fig.size
    for layer in r.order:
        (x, y), angle = bone(fig, layer, pose)
        dx, dy = x - r.bones[layer].pivot[0], y - r.bones[layer].pivot[1]
        im = drawn.get(layer)
        box = im.getbbox() if im else None
        if box:                                     # at rest it must still lie inside the canvas
            dx, dy = min(max(dx, box[2] - w), box[0]), min(max(dy, box[3] - h), box[1])
            parts[layer] = im.crop(box), (box[0] - dx, box[1] - dy), (dx, dy), angle
        else:                                       # not drawn here: its handle waits aside, off the handles that are
            x, y = r.bones[layer].pivot
            parts[layer] = Image.new('RGBA', (1, 1)), (0, 0), (ASIDE[0] - x, ASIDE[1] + 7 * idle - y), 0.0
            idle += 1
    return parts


def build(fig, path):
    """Writes the figure's project. -> its posed frames"""
    r, frames, tags, durations, flat = rig(fig), [], [], [], []
    for action, (n, beats) in fig.actions.items():
        tags.append((f'{action} {fig.name}', len(frames), len(frames) + n - 1))
        for i, pose in enumerate(fig.poses(action)):
            frames.append(frame(r, fig, pose))
            flat.append(fig.flat(pose))
            loose = any(name in fig.loose and mask.getbbox() for name, _, mask in fig.drawn(pose))
            for fault in faults(flat[-1]):
                if not (loose and 'loose' in fault):
                    print(f'  {action} {fig.name} {i}: {fault}')
        durations += [float(beats)] * n
    posed = r.write(path, frames, tags, durations, float(FPS))
    for i, (a, b) in enumerate(zip(posed, flat)):
        assert a.tobytes() == b.tobytes(), f'{fig.name}: frame {i} comes out of the rig changed'
    return posed


def job(view):
    return path_of(view), len(build(Figure(view), path_of(view)))


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'thornmother.pxo' if view == 'side' else f'thornmother-{view}.pxo')
