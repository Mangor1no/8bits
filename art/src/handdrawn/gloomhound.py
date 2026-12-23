"""The Gloomhound Alpha (Chapter 1's boss) as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/characters/villains-and-bosses.md: a hunched wolf of smoke with high shoulders, a mane of violet
flame, ember eyes, a frayed red collar and a gold bell. Under the shadow is Biscuit, the Hendersons' old sheepdog.

How it is drawn (handdrawn/hound/): the shapes of each view are placed by hand, point by point, and inked at the sprite's
own size (lib/pen.py); one skeleton poses them (skeleton.py, poses.py), so every action is planned once, as shapes and
paths, and all eight directions move as one animal. Nothing is ever turned or stretched as an image.

    python3 -m handdrawn.gloomhound            writes art/handdrawn/gloomhound.pxo (the side view, facing right) and
                                               gloomhound-<view>.pxo (down, down-side, up-side, up; the left ones are
                                               mirrored by the build). The projects are the masters from then on: fix and
                                               redraw in Pixelorama. It refuses to overwrite them unless given --force.
    python3 -m handdrawn.gloomhound --plan     draws the plan of the animations: previews/handdrawn/gloomhound-plan.png

In a project every part of the hound is a bone (a group layer) with its drawing for each frame inside. Draw mode shows the
parts at their rest place; the Pose Layer shows them posed. The timeline runs at 12 frames a second.
"""
import math
import os
import sys

from PIL import Image

from builders.common import ROOT, out
from handdrawn.hound import DRAW, back, front, quarter_back, quarter_front, side
from handdrawn.hound.drawing import CX, GY, H, W, bell_at, ink, layers
from handdrawn.hound.palette import PAL
from handdrawn.hound.poses import ACTIONS, FPS, STAND, poses
from handdrawn.hound.skeleton import CHEST, EAR, HEAD, HIPS, WIDE, Pose
from lib.pen import colour, faults
from lib.rig import Bone, Rig, bone_angle

VIEW = {'down': front.VIEW, 'down-side': quarter_front.VIEW, 'side': side.VIEW, 'up-side': quarter_back.VIEW, 'up': back.VIEW}
# each view's layers, back to front. A part that changes its place in some poses has a layer for each: a howl bares the
# collar, its loose end and the bell over the head and the ruff over the mane, and from behind the ears over the mane; a
# tucked chin comes down on the bell, a foreleg flung out ahead comes before the ruff
LAYERS = {
    'down': ['tail', 'right hind', 'left hind', 'belly', 'body', 'right fore', 'left fore', 'mane', 'ruff', 'strap', 'collar',
             'bell', 'head', 'strap over', 'collar over', 'bell over'],
    'down-side': ['tail', 'far hind', 'far fore', 'body', 'near hind', 'near fore', 'ruff', 'near fore over', 'mane', 'ruff over',
                  'throat', 'strap', 'collar', 'bell', 'head', 'strap over', 'collar over', 'ear', 'bell over', 'streak'],
    'side': ['far hind', 'far fore', 'tail', 'body', 'near hind', 'ruff', 'near fore', 'mane', 'strap', 'collar', 'bell behind',
             'head', 'streak', 'bell'],
    'up-side': ['far fore', 'head', 'streak', 'body', 'far hind', 'near fore', 'near hind', 'collar', 'mane', 'far ear',
                'near ear', 'strap', 'bell', 'tail'],
    'up': ['right fore', 'left fore', 'mane below', 'head', 'body', 'collar', 'right hind', 'left hind', 'rump', 'mane', 'cape',
           'left ear', 'right ear', 'tail'],
}
# what hangs from which bone (the rest hangs from the body's): drag the neck in Pixelorama and its head comes along, drag the
# head and its ear does. A bone is a group of layers there, so it can only hold parts that lie next to each other above
HANGS = {
    'down': {'mane': ('ruff', 'collar', 'head', 'collar over'), 'collar': ('strap', 'bell'),
             'collar over': ('strap over', 'bell over')},
    'down-side': {'mane': ('ruff over', 'throat', 'collar', 'head'), 'collar': ('strap', 'bell'),
                  'head': ('collar over', 'ear', 'bell over', 'streak'), 'collar over': ('strap over',)},
    'side': {'mane': ('collar', 'head', 'bell'), 'collar': ('strap', 'bell behind'), 'head': ('streak',)},
    'up-side': {'mane': ('collar', 'far ear', 'near ear', 'strap', 'bell'), 'head': ('streak',)},
    'up': {'mane': ('cape', 'left ear', 'right ear')},
}

ASIDE = 5, 6                                        # the canvas's top left: where the handles of undrawn parts line up


def part_of(layer):
    """The part a layer holds."""
    for word in (' over', ' behind'):
        layer = layer.removesuffix(word)
    return layer


def bone(view, layer, pose):
    """Where a part's bone is in a pose, and the way it points: ((x, y), radians), on the canvas."""
    v, part, side = VIEW[view], 'ear' if layer.endswith(' ear') else part_of(layer), -1 if layer in ('far ear', 'left ear') else 1

    def of(piece, x, z, r=0.0):
        return v.of(pose, piece, x, z, r)
    if part.endswith((' hind', ' fore')):
        far, kind = part.split()
        r = WIDE[kind] * (1 if far in ('near', 'right') else -1)
        joints = v.leg(pose, ('r' if r > 0 else 'l') + kind[0], r)
        a, b = joints[0], joints[3]
    elif part == 'tail':
        along = next(p.along for p in DRAW[view](pose) if p.name == 'tail')
        a, b = along[0], along[8]
    elif part == 'bell':
        a = bell_at(v, pose)
        b = a[0], a[1] - 6
    else:
        a, b = {'body': (of('hips', *HIPS), of('chest', *CHEST)), 'rump': (of('hips', -14, 36), of('hips', -25, 27)),
                'belly': (of('hips', -8, 22), of('chest', 4, 20)),
                'mane': (of('neck', 12, 40), of('neck', -4, 58)), 'mane below': (of('neck', 12, 40), of('neck', 0, 26)),
                'cape': (of('neck', 3, 44), of('neck', -14, 38)),
                'ruff': (of('chest', 14, 28), of('tufts', 22, 12)), 'collar': (of('neck', 14, 46), of('neck', 20, 26)),
                'strap': (of('neck', 16, 28, 5), of('neck', 11, 21, 5)), 'throat': (of('neck', 18, 36), of('neck', 20, 28)),
                'ear': (of('head', *EAR, 5 * side), of('head', EAR[0] - 6, EAR[1] + 14, 7 * side)),
                'head': (of('head', *HEAD), of('head', 46, 34)), 'streak': (of('head', 30, 38), of('head', 20, 38))}[part]
    if math.dist(a, b) < 1:
        b = a[0], a[1] - 1
    return (round(CX + a[0]), round(GY - a[1])), bone_angle(b[0] - a[0], a[1] - b[1])


def rig(view):
    rest = Pose(**STAND).solve()
    bones = [Bone('body', None, *bone(view, 'body', rest), 24)]
    parent = {part: of for of, parts in HANGS[view].items() for part in parts}
    for layer in LAYERS[view]:
        if layer != 'body':
            bones.append(Bone(layer, parent.get(layer, 'body'), *bone(view, layer, rest), 12))
    return Rig((W, H), bones, LAYERS[view])


def frame(r, view, pose):
    """One drawing, taken apart for the rig: {layer: (its image, where that lies at rest, its bone's move, its angle)}."""
    drawn, at = {}, -1
    for name, ink_, mask in layers(DRAW[view], pose):
        at = next(i for i in range(at + 1, len(r.order)) if part_of(r.order[i]) == name)
        drawn[r.order[at]] = colour(ink_, mask, PAL)
    parts, idle = {}, 0
    for layer in r.order:
        (x, y), angle = bone(view, layer, pose)
        dx, dy = x - r.bones[layer].pivot[0], y - r.bones[layer].pivot[1]
        im = drawn.get(layer)
        box = im.getbbox() if im else None
        if box:                                     # at rest it must still lie inside the canvas
            dx, dy = min(max(dx, box[2] - W), box[0]), min(max(dy, box[3] - H), box[1])
            parts[layer] = im.crop(box), (box[0] - dx, box[1] - dy), (dx, dy), angle
        else:                                       # not drawn here: its handle waits aside, off the handles that are
            x, y = r.bones[layer].pivot
            parts[layer] = Image.new('RGBA', (1, 1)), (0, 0), (ASIDE[0] - x, ASIDE[1] + 7 * idle - y), 0.0
            idle += 1
    return parts


def build(view, path):
    """Writes the view's project. -> its posed frames"""
    r, frames, tags, durations, flat = rig(view), [], [], [], []
    for action, (_, n, beats, _, _) in ACTIONS.items():
        tags.append((f'{action} {view}', len(frames), len(frames) + n - 1))
        frames += [frame(r, view, p) for p in poses(action)]
        flat += [ink(DRAW[view], p) for p in poses(action)]
        for i, im in enumerate(flat[-n:]):
            for fault in faults(im):
                print(f'  {action} {view} {i}: {fault}')
        durations += [float(beats)] * n
    posed = r.write(path, frames, tags, durations, float(FPS))
    for i, (a, b) in enumerate(zip(posed, flat)):
        assert a.tobytes() == b.tobytes(), f'{view}: frame {i} comes out of the rig changed'
    return posed


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'gloomhound.pxo' if view == 'side' else f'gloomhound-{view}.pxo')


if __name__ == '__main__':
    if '--plan' in sys.argv:
        from handdrawn.hound.plan import sheet
        where = out('previews', 'handdrawn', 'gloomhound-plan.png')
        sheet(where)
        print('wrote', where)
        raise SystemExit
    there = [p for p in map(path_of, DRAW) if os.path.exists(p)]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    for name in DRAW:
        print('wrote', path_of(name), len(build(name, path_of(name))), 'frames')
