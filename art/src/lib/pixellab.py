"""Effects made with PixelLab, read from their exports in src/pixellab/.

Each effect is made on pixellab.ai (the VFX Creator, through the PixelLab MCP's vfx_workbench) and
exported in one of two forms:

- `<name>.png` + `<name>.json`: an Aseprite-style sheet (frame rects and the anchor);
- `<name>/`: its game pack (`manifest.json` and one sheet per clip: `whole`, and `behind` / `front`,
  the parts drawn under and over the sprite it was made round).

An effect in segments is exported once per segment: `<name>-start`, `<name>-loop`, `<name>-end`.
The build only turns, mirrors and places those frames; it never draws on them.
"""
import json
import math
import os

from PIL import Image

SRC = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', 'pixellab'))
SEGMENTS = ('start', 'loop', 'end')

_cache = {}


def has(name):
    return os.path.isdir(os.path.join(SRC, name)) or os.path.exists(os.path.join(SRC, f'{name}.json'))


def strip(name, clip='whole'):
    """The export's frames, in order (None where that clip draws nothing), and its anchor (x, y) in
    the frame. `clip` picks a game pack's piece; a plain export has only 'whole'."""
    key = (name, clip)
    if key not in _cache:
        folder = os.path.join(SRC, name)
        if os.path.isdir(folder):
            with open(os.path.join(folder, 'manifest.json')) as f:
                meta = json.load(f)
            frames = [None] * meta['frames']
            c = next((c for c in meta['clips'] if c['name'] == clip), None)
            anchor = (0, 0)
            if c:
                w, h = c['frame']['w'], c['frame']['h']
                anchor = (-c['offset']['x'], -c['offset']['y'])
                for sh in c['sheets']:
                    sheet = Image.open(os.path.join(folder, sh['file'])).convert('RGBA')
                    for k in range(sh['frames']):
                        x, y = (k % sh['columns']) * w, (k // sh['columns']) * h
                        frames[c['start_frame'] + sh['first_frame'] + k] = sheet.crop((x, y, x + w, y + h))
        else:
            with open(os.path.join(SRC, f'{name}.json')) as f:
                meta = json.load(f)
            sheet = Image.open(os.path.join(SRC, f'{name}.png')).convert('RGBA')
            frames = []
            for fr in meta['frames']:
                r = fr['frame']
                frames.append(sheet.crop((r['x'], r['y'], r['x'] + r['w'], r['y'] + r['h'])))
            a = meta['meta']['anchor']
            anchor = (a['x'], a['y'])
        _cache[key] = (frames, anchor)
    return _cache[key]


def segments(base):
    """[(export name, frame count)] making up `base`: its start / loop / end exports, or itself."""
    parts = [f'{base}-{s}' for s in SEGMENTS if has(f'{base}-{s}')]
    return [(p, len(strip(p)[0])) for p in (parts or [base])]


def frame_of(base, i):
    """Which export and frame the effect's frame i is."""
    for name, n in segments(base):
        if i < n:
            return name, i
        i -= n
    return None, 0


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
    the projectile's position and whose head is `lead` px ahead of it. With no lead (a thing that
    looks the same every way, like a spinning shield) its anchor goes on the centre instead."""
    frames, anchor = strip(name)
    pin = head(name) if lead else anchor
    im, (px, py) = turned(frames[i % len(frames)], deg, pin)
    u = (math.cos(math.radians(deg)), math.sin(math.radians(deg)))
    c = size // 2
    tx, ty = c + u[0] * lead, c + u[1] * lead
    cell = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    cell.paste(im, (round(tx - px), round(ty - py)), im)
    return cell


def placed(name, i, size, anchor, clip='whole'):
    """Frame `i` of an export on a cell of `size`, its own anchor on `anchor`. Frames past the
    export's end are empty (a one-shot that is over)."""
    cell = Image.new('RGBA', size, (0, 0, 0, 0))
    if name is None:
        return cell
    frames, (ax, ay) = strip(name, clip)
    if i < len(frames) and frames[i] is not None:
        cell.paste(frames[i], (anchor[0] - ax, anchor[1] - ay), frames[i])
    return cell


def wrapped(base, i, size, anchor):
    """(back, front) for frame i of an effect made round the hero: its game pack's behind and front
    clips, or the whole export in front when it has no pack."""
    name, j = frame_of(base, i)
    if name and os.path.isdir(os.path.join(SRC, name)):
        return placed(name, j, size, anchor, 'behind'), placed(name, j, size, anchor, 'front')
    return Image.new('RGBA', size, (0, 0, 0, 0)), placed(name, j, size, anchor)

