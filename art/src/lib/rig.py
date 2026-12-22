"""A hand-drawn character's rig, as a Pixelorama project that Skeletor (the Pixelorama skeleton extension,
github.com/Variable-Interactive/Skeletor) can pose.

How Skeletor works, from its source (v0.19, ExtensionsAPI 10, Pixelorama 1.2.4):
  - every group layer is a bone, named after the group; a group inside a group is a child bone, which moves
    when its parent moves;
  - a pixel layer is moved by the bone of the group it sits in (only its own group, not the ones above);
  - a pixel layer named "Pose Layer" (layer metadata SkeletorPoseLayer = true) holds each frame's posed render;
    selecting it switches to pose mode (the art groups hide, the pose shows, the Skeleton tool is picked);
    selecting a part layer switches back to drawing;
  - each frame's bones are saved on that frame's Pose Layer cel, metadata "SkeletorSkeleton", as Godot's
    var_to_str of {bone name: bone}, a bone being {bone_name, parent_bone_name, gizmo_origin (the pivot, a
    canvas position), gizmo_rotate_origin (rest angle, radians), start_point (the displacement from rest, in
    whole pixels, already including the parent's), bone_rotation (radians), transformation_algorithm
    (0 cleanEdge, 1 OmniScale, 2 nearest), gizmo_length}.

Our way of animating (Slynyrd's pixelblogs 55/56 and the classic sprite sheets): a part is never rotated by
software, which smears pixel art; each pose of a limb is drawn by hand, and the rig only moves parts by whole
pixels (body bob, lunge, recoil, head lag). So every frame holds the drawing of each part for that frame at its
rest place (what draw mode shows) and the bones carry the motion (what pose mode shows). Bones can still be
rotated in Pixelorama for a quick test, but a rotated limb should be redrawn before it ships.
"""
import math

from PIL import Image

from lib import pxo

POSE_LAYER = 'Pose Layer'


def grid(rows, palette):
    """A drawing: one character per pixel ('.' and ' ' are empty), coloured by the palette."""
    w = max(len(r) for r in rows)
    im = Image.new('RGBA', (w, len(rows)))
    px = im.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch not in '. ':
                px[x, y] = tuple(palette[ch]) + (255,)
    return im


class Bone:
    def __init__(self, name, parent, pivot, angle, length=10):
        self.name, self.parent, self.pivot, self.angle, self.length = name, parent, pivot, angle, length


class Rig:
    """bones: [Bone], the root first. order: the bones' art from bottom to top, each name being a bone (its art
    layer sits in its group), with the root's own art among them. A part's art layer is called '<bone> art'."""

    def __init__(self, size, bones, order):
        self.size, self.bones, self.order = size, {b.name: b for b in bones}, order
        self.root = bones[0].name

    def layers(self):
        """Pixelorama layers bottom to top: each group after its children, the Pose Layer on top."""
        out = []

        def add(name, kind, parent):
            out.append([name, kind, parent])
            return len(out) - 1

        # build bottom-up: a group's index is only known once its children are in, so patch parents after
        children = {n: [] for n in self.bones}
        for n, b in self.bones.items():
            if b.parent:
                children[b.parent].append(n)

        def emit(bone):
            mine = []
            for part in self.order:
                if part == bone:
                    mine.append(add(f'{bone} art', pxo.PIXEL, None))
                elif part in children[bone]:
                    mine.append(emit(part))
            g = add(bone, pxo.GROUP, -1)
            for i in mine:
                out[i][2] = g
            return g

        emit(self.root)
        add(POSE_LAYER, pxo.PIXEL, -1)
        return [tuple(l) for l in out]

    def skeleton(self, offsets, angles=None):
        """Godot var_to_str text of the frame's bones; offsets {bone: (dx, dy)} absolute (parent's included);
        angles {bone: radians}: which way the bone's drawing points in this frame, where it isn't the rest angle."""
        angles = angles or {}
        def vec(p):
            return 'Vector2(%s, %s)' % (_num(p[0]), _num(p[1]))
        entries = []
        for n, b in self.bones.items():
            dx, dy = offsets.get(n, (0, 0))
            entries.append(
                f'"{n}": {{\n"bone_name": "{n}",\n"bone_rotation": 0.0,\n"gizmo_length": {b.length},\n'
                f'"gizmo_origin": "{vec(b.pivot)}",\n"gizmo_rotate_origin": "{_num(angles.get(n, b.angle))}",\n'
                f'"parent_bone_name": "{b.parent or ""}",\n"start_point": "{vec((dx, dy))}",\n'
                f'"transformation_algorithm": 0\n}}')
        return '{\n' + ',\n'.join(entries) + '\n}'

    def frame(self, parts):
        """parts {bone: (Image, (x, y) rest place, (dx, dy) absolute offset[, angle])} -> ({layer: Image}, pose,
        offsets)."""
        w, h = self.size
        cels, offsets = {}, {}
        pose = Image.new('RGBA', (w, h))
        for name in self.order:
            if name not in parts:
                continue
            im, (x, y), off = parts[name][:3]
            rest = Image.new('RGBA', (w, h))
            rest.paste(im, (x, y), im)
            cels[f'{name} art'] = rest
            offsets[name] = off
            moved = Image.new('RGBA', (w, h))
            moved.paste(im, (x + off[0], y + off[1]), im)
            pose.alpha_composite(moved)
        cels[POSE_LAYER] = pose
        return cels, pose, offsets

    def seal(self, parts, bone, colour, limit=3):
        """Close the see-through specks (up to `limit` px, shut in on every side) that parts leave between them: they
        twinkle against the ground as the creature moves. They go on `bone`'s art in the given colour."""
        w, h = self.size
        px = self.frame(parts)[1].load()
        empty = {(x, y) for y in range(h) for x in range(w) if not px[x, y][3]}
        specks = []
        while empty:
            todo = [empty.pop()]
            patch = list(todo)
            while todo:
                x, y = todo.pop()
                for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if q in empty:
                        empty.remove(q)
                        todo.append(q)
                        patch.append(q)
            if len(patch) <= limit:
                specks += patch
        im, (x0, y0), off = parts[bone][:3]
        art = Image.new('RGBA', (w, h))
        art.paste(im, (x0, y0), im)
        for x, y in specks:
            x, y = x - off[0], y - off[1]
            if 0 <= x < w and 0 <= y < h and not art.getpixel((x, y))[3]:
                art.putpixel((x, y), tuple(colour) + (255,))
        parts[bone] = (art, (0, 0), off) + tuple(parts[bone][3:])
        return parts

    def write(self, path, frames, tags, durations, fps):
        """frames: [{bone: (Image, rest xy, offset)}], one per frame. Returns the posed frames."""
        layers = self.layers()
        cels, poses, metas = [], [], []
        for parts in frames:
            c, pose, offsets = self.frame(parts)
            cels.append(c)
            poses.append(pose)
            angles = {n: p[3] for n, p in parts.items() if len(p) > 3 and p[3] is not None}
            metas.append({POSE_LAYER: {'SkeletorSkeleton': self.skeleton(offsets, angles)}})
        names = [l[0] for l in layers]
        layer_meta = {POSE_LAYER: {'SkeletorPoseLayer': True}}
        pxo.write(path, self.size, layers, cels, tags=tags, fps=fps, durations=durations,
                  layer_meta=layer_meta, cel_meta=metas, current_layer=names.index(POSE_LAYER),
                  hidden={self.root})  # open in pose mode, as Skeletor shows it on selecting the Pose Layer
        return poses


def _num(v):
    return repr(float(v)) if isinstance(v, float) or v != int(v) else f'{int(v)}.0'


def posed_frames(path):
    """The frames of a project as Skeletor posed them (the Pose Layer), with each frame's duration in ms.
    A frame whose Pose Layer is empty (never posed) falls back to all visible art layers composited."""
    p = pxo.read(path)
    out = []
    for f_i, cels in enumerate(p['frames']):
        im = cels.get(POSE_LAYER)
        if im is None or im.getbbox() is None:
            im = Image.new('RGBA', p['size'])
            for name, kind, _, visible in p['layers']:
                if kind == pxo.PIXEL and name != POSE_LAYER and name in cels:
                    im.alpha_composite(cels[name])
        out.append((im, round(1000 * p['durations'][f_i] / p['fps'])))
    return out, p['tags']


def bone_angle(dx, dy):
    """Rest angle of a bone pointing along (dx, dy) on the canvas (y down)."""
    return math.atan2(dy, dx)
