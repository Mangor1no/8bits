"""Effects made with PixelLab, read from their exports in src/pixellab/.

Each effect is made on pixellab.ai (the VFX Creator, through the PixelLab MCP's vfx_workbench) and
exported as `<name>.png` + `<name>.json` (an Aseprite-style sheet: frame rects and the anchor).
The build only turns, mirrors and places those frames; it never draws on them.
"""
import json
import math
import os

from PIL import Image

SRC = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', 'pixellab'))

_cache = {}


def strip(name):
    """The export's frames, in order, and its anchor (x, y) in the frame."""
    if name not in _cache:
        with open(os.path.join(SRC, f'{name}.json')) as f:
            meta = json.load(f)
        sheet = Image.open(os.path.join(SRC, f'{name}.png')).convert('RGBA')
        frames = []
        for fr in meta['frames']:
            r = fr['frame']
            frames.append(sheet.crop((r['x'], r['y'], r['x'] + r['w'], r['y'] + r['h'])))
        a = meta['meta']['anchor']
        _cache[name] = (frames, (a['x'], a['y']))
    return _cache[name]


def head(name):
    """Where a projectile drawn flying right has its head: its rightmost pixel, on the anchor's row."""
    frames, (_, ay) = strip(name)
    return max(f.getbbox()[2] for f in frames if f.getbbox()), ay


def turned(im, deg, pivot, up=8):
    """`im` turned `deg` degrees clockwise on screen about `pivot`, without blending a colour.

    Quarter turns are exact. Other angles are sampled from the picture enlarged `up` times, so each
    new pixel takes the colour of the old pixel under its centre (no smearing, no new colours).
    Returns the turned picture and where the pivot is in it.
    """
    q = deg % 360
    if q % 90 == 0:
        k = int(q // 90)
        out = im
        px, py = pivot
        w, h = im.size
        for _ in range(k):          # 90 degrees clockwise each time
            out = out.transpose(Image.Transpose.ROTATE_270)
            px, py = h - py, px
            w, h = h, w
        return out, (px, py)
    w, h = im.size
    big = im.resize((w * up, h * up), Image.Resampling.NEAREST)
    cx, cy = (pivot[0] + 0.5) * up, (pivot[1] + 0.5) * up
    r = math.hypot(max(pivot[0], w - pivot[0]), max(pivot[1], h - pivot[1])) * up + up
    pad = Image.new('RGBA', (int(2 * r), int(2 * r)), (0, 0, 0, 0))
    pad.alpha_composite(big, (int(r - cx), int(r - cy)))
    rot = pad.rotate(-deg, resample=Image.Resampling.NEAREST)
    n = int(2 * r) // up
    small = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    src, dst = rot.load(), small.load()
    for y in range(n):
        for x in range(n):
            dst[x, y] = src[x * up + up // 2, y * up + up // 2]
    return small, (n / 2 - 0.5, n / 2 - 0.5)


def projectile_frame(name, i, deg, size, lead):
    """Frame `i` of an exported projectile flying `deg` degrees, on a size x size cell whose centre is
    the projectile's position and whose head is `lead` px ahead of it."""
    frames, _ = strip(name)
    hx, hy = head(name)
    im, (px, py) = turned(frames[i % len(frames)], deg, (hx, hy))
    u = (math.cos(math.radians(deg)), math.sin(math.radians(deg)))
    c = size // 2
    tx, ty = c + u[0] * lead, c + u[1] * lead
    cell = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    cell.paste(im, (round(tx - px), round(ty - py)), im)
    return cell


def placed(name, i, size, anchor):
    """Frame `i` of an export on a cell of `size`, its own anchor on `anchor`. Frames past the
    export's end are empty (a one-shot that is over)."""
    frames, (ax, ay) = strip(name)
    cell = Image.new('RGBA', size, (0, 0, 0, 0))
    if i < len(frames):
        cell.paste(frames[i], (anchor[0] - ax, anchor[1] - ay), frames[i])
    return cell

