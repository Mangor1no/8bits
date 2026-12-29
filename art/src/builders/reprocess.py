"""Re-process the built character sheets with the technique skills (.claude/skills). Runs on what the mobs,
bosses and cast parts wrote, so it comes after them; running it twice changes nothing more.

  palette-only (pixel-perfect)   translucent pixels (the shadows' death smoke, glows) become opaque pixels
                                 thinned by a 4 x 4 Bayer pattern: the same thinning, no new colours
  sprite-shadows                 a ground shadow still baked into a sheet (one translucent colour) goes;
                                 the game draws shadows as a multiply
  enemy-deaths                   enemies/deaths/<kind>-dissolve.png for every shadow and boss: the body burns
                                 away from the hit point with an ember edge, embers rising (20 frames, 40 ms), or,
                                 for a boss whose fall is drawn, is cleansed as it lies (cleanse.py), shatters (shatter.py), or lets go of its ink (spill.py);
                                 enemies/deaths/<kind>-knockdown.png for the four-legged beasts: rotated
                                 RotSprite-style to 15, 35, 60, 90 degrees, the lowest corner on the floor.
                                 Both are added to shadows.json / bosses.json as anims with their own sheet.
Needs numpy (scripts/art reprocess).
"""
import glob
import json
import os

import numpy as np
from PIL import Image

from builders import cleanse, shatter, spill, windows
from builders.common import ROOT, out

SPRITES = os.path.join(ROOT, 'sprites')
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16
EMBER_HOT, EMBER, CINDER = (0xFF, 0xD2, 0x7A), (0xFF, 0x8A, 0x3D), (0x8A, 0x3A, 0x1E)
BEASTS = ['gloom-wolf', 'frost-wolf', 'dusk-fox', 'thorn-boar', 'rot-stag', 'dusk-hare']        # roll onto their backs
UPRIGHT = ['hollow-knight', 'ink-shade', 'snow-shade', 'mine-shade', 'slag-imp']  # fall flat
DISSOLVE_FRAMES, DISSOLVE_MS, BODY_S = 20, 40, 0.38


def _load(path):
    return np.array(Image.open(path).convert('RGBA'))


def _save(arr, path):
    Image.fromarray(arr, 'RGBA').save(path)


def palette_only(arr):
    """Drop a baked shadow (all translucent pixels one colour), then dither what translucency is left.
    Returns (array, shadow pixels removed, pixels dithered)."""
    a = arr[..., 3]
    soft = (a > 0) & (a < 255)
    if not soft.any():
        return arr, 0, 0
    kinds = np.unique(arr[soft].reshape(-1, 4), axis=0)
    if len(kinds) == 1:
        arr = arr.copy()
        arr[soft] = 0
        return arr, int(soft.sum()), 0
    h, w = a.shape
    thr = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
    arr = arr.copy()
    keep = soft & (a / 255.0 > thr)
    arr[soft, 3] = 0
    arr[keep, 3] = 255
    return arr, 0, int(soft.sum())


def _hash(x, y, s):
    h = (x * 374761393 + y * 668265263 + s * 2147483647) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65536.0


def dissolve(cell):
    """enemy-deaths dissolve: frames of one cell burning away, ember edge, embers rising."""
    h, w = cell.shape[:2]
    a = cell[..., 3] > 0
    if not a.any():
        return [cell] * DISSOLVE_FRAMES
    ys, xs = np.nonzero(a)
    hx, hy = (xs.min() + xs.max()) / 2, ys.min() + 0.55 * (ys.max() - ys.min())
    yy, xx = np.mgrid[0:h, 0:w]
    dist = np.hypot(xx - hx, yy - hy)
    dist = dist / max(1.0, dist[a].max())
    hx3 = np.vectorize(lambda x, y: _hash(x // 3, y // 3, 7))(xx, yy)
    hx1 = np.vectorize(lambda x, y: _hash(x, y, 3))(xx, yy)
    v = 0.3 * (0.85 * hx3 + 0.15 * hx1) + 0.7 * dist
    born = (v + 0.12) / 1.24 * BODY_S                       # when the edge passes each texel
    ember = a & (np.vectorize(lambda x, y: _hash(x, y, 11))(xx, yy) < 1 / 14)
    eys, exs = np.nonzero(ember)
    speed = np.array([12 + 12 * _hash(int(x), int(y), 5) for y, x in zip(eys, exs)])
    life = np.array([0.30 + 0.25 * _hash(int(x), int(y), 9) for y, x in zip(eys, exs)])
    frames = []
    for i in range(DISSOLVE_FRAMES):
        t = i * DISSOLVE_MS / 1000
        th = t / BODY_S * 1.24 - 0.12
        f = cell.copy()
        gone = a & (v <= th)
        f[gone] = 0
        edge1 = a & ~gone & (v <= th + 0.035)
        edge2 = a & ~gone & ~edge1 & (v <= th + 0.075)
        f[edge1, :3] = EMBER_HOT
        f[edge2, :3] = EMBER
        for k in range(len(eys)):
            age = t - born[eys[k], exs[k]]
            if 0 <= age < life[k]:
                y = int(round(eys[k] - speed[k] * age))
                x = int(round(exs[k] + np.sin(age * 9 + k)))
                if 0 <= x < w and 0 <= y < h:
                    u = age / life[k]
                    f[y, x] = (*(EMBER_HOT if u < 0.4 else EMBER if u < 0.8 else CINDER), 255)
        frames.append(f)
    return frames


def _scale2x(arr):
    """EPX/Scale2x on an RGBA array: doubles the size, keeping edges crisp (RotSprite's first step)."""
    p = np.pad(arr, ((1, 1), (1, 1), (0, 0)), mode='edge')
    c = p[1:-1, 1:-1]
    up, dn, lf, rt = p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]
    eq = lambda m, n: np.all(m == n, axis=-1)
    e0 = np.where((eq(lf, up) & ~eq(up, rt) & ~eq(lf, dn))[..., None], up, c)
    e1 = np.where((eq(up, rt) & ~eq(up, lf) & ~eq(rt, dn))[..., None], rt, c)
    e2 = np.where((eq(dn, lf) & ~eq(lf, up) & ~eq(dn, rt))[..., None], lf, c)
    e3 = np.where((eq(rt, dn) & ~eq(rt, up) & ~eq(dn, lf))[..., None], dn, c)
    h, w = c.shape[:2]
    o = np.zeros((h * 2, w * 2, 4), np.uint8)
    o[0::2, 0::2], o[0::2, 1::2], o[1::2, 0::2], o[1::2, 1::2] = e0, e1, e2, e3
    return o


def rotsprite(cell, deg, centre):
    """Rotate pixel art without blur: 8x by Scale2x, nearest rotation, then the centre of each 8x8 block."""
    big = _scale2x(_scale2x(_scale2x(cell)))
    im = Image.fromarray(big, 'RGBA').rotate(deg, resample=Image.NEAREST, center=(centre[0] * 8 + 4, centre[1] * 8 + 4))
    return np.array(im)[4::8, 4::8]


def _on_floor(r, floor):
    ra = r[..., 3] > 0
    if ra.any():
        r = np.roll(r, floor - np.nonzero(ra)[0].max(), axis=0)   # the lowest corner stays on the floor
    return r


def knockdown(cell, dir_name, beast):
    """Falls backward, away from where it faces. An upright figure tips to 15, 35, 60 and 90 degrees and lies
    flat; a four-legged beast (drawn side-on, already lying along the ground) tips back 15 and 35 degrees,
    then rolls onto its back, legs up."""
    a = cell[..., 3] > 0
    if not a.any():
        return [cell] * 4
    ys, xs = np.nonzero(a)
    floor = ys.max()
    centre = ((xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2)
    sign = -1 if 'left' in dir_name or dir_name in ('west', 'north-west', 'south-west') else 1
    if beast:
        return [_on_floor(rotsprite(cell, sign * d, centre), floor) for d in (15, 35)] + \
               [_on_floor(np.flipud(cell), floor)] * 2
    return [_on_floor(rotsprite(cell, sign * d, centre), floor) for d in (15, 35, 60, 90)]


def _sheet_of(rows, cell):
    n = max(len(r) for r in rows)
    sheet = np.zeros((cell * len(rows), cell * n, 4), np.uint8)
    for i, row in enumerate(rows):
        for j, f in enumerate(row):
            sheet[i * cell:(i + 1) * cell, j * cell:(j + 1) * cell] = f
    return sheet


def _deaths(index_path, kinds_of):
    with open(index_path) as f:
        index = json.load(f)
    lineup = []
    for kind, e in index.items():
        if kind not in kinds_of(index):
            continue
        sheet = _load(os.path.join(SPRITES, e['sheet']))
        c = e['cell']
        rest = next(k for k in ('idle', 'fly', 'walk', 'run') if k in e['anims'])
        r0 = e['anims'][rest][0]
        dirs = e['dirs']
        cells = [sheet[(r0 + d) * c:(r0 + d + 1) * c, 0:c] for d in range(len(dirs))]
        if kind in windows.KINDS:
            cells = [windows.shut(x) for x in cells]
        path, fall = f'enemies/deaths/{kind}-dissolve.png', e['anims'].get('death')
        if fall and (kind in cleanse.WAS or kind in shatter.GLASS or kind in spill.INK):
            lies = _load(os.path.join(SPRITES, fall[3])) if len(fall) > 3 else sheet
            last = [lies[(fall[0] + d) * c:(fall[0] + d + 1) * c, (fall[1] - 1) * c:fall[1] * c] for d in range(len(dirs))]
            ends = shatter if kind in shatter.GLASS else spill if kind in spill.INK else cleanse
            rows = [[np.array(f) for f in ends.drawings(Image.fromarray(x, 'RGBA'), e['anchor'], cleanse.BIG.get(kind, 1))] for x in last]
            e['anims']['dissolve'] = [0, len(rows[0]), ends.MS, path]
            if ends is not shatter and kind in ends.WAS:
                e['was'], e['reveal'] = ends.WAS[kind], ends.REVEAL
        else:
            rows = [dissolve(x) for x in cells]
            e['anims']['dissolve'] = [0, DISSOLVE_FRAMES, DISSOLVE_MS, path]
        _save(_sheet_of(rows, c), out('sprites', *path.split('/')))
        burnt = rows[dirs.index('down') if 'down' in dirs else 2]
        if kind in BEASTS + UPRIGHT:
            rows = [knockdown(x, dirs[d], kind in BEASTS) for d, x in enumerate(cells)]
            kpath = f'enemies/deaths/{kind}-knockdown.png'
            _save(_sheet_of(rows, c), out('sprites', *kpath.split('/')))
            e['anims']['knockdown'] = [0, 4, 50, kpath]
        lineup.append((kind, None, [burnt]))
    with open(index_path, 'w') as f:
        json.dump(index, f, indent=1)
    return lineup


def build():
    cleaned = []
    for path in sorted(glob.glob(os.path.join(SPRITES, 'enemies', '*.png')) + glob.glob(os.path.join(SPRITES, 'npc', '*', '*.png'))):
        if windows.has(path):                        # (there a translucent pixel is a window)
            continue
        arr = _load(path)
        new, shadow, dithered = palette_only(arr)
        if shadow or dithered:
            _save(new, path)
            cleaned.append((os.path.relpath(path, SPRITES), shadow, dithered))
    for p, s, d in cleaned:
        print(f'reprocess: {p}: ' + (f'baked shadow removed ({s} px)' if s else f'{d} translucent px dithered'))
    shadows = _deaths(os.path.join(SPRITES, 'enemies', 'shadows.json'), lambda idx: [k for k in idx if 'fight' not in idx[k]])          # (the end of the folk is drawn: handdrawn/shades)
    bosses = _deaths(os.path.join(SPRITES, 'enemies', 'bosses.json'), lambda idx: list(idx))
    # a review sheet: each kind's dissolve facing down, every other frame, on a mid ground
    rows = [(k, d[0][::2]) for k, _, d in shadows + bosses]
    cw = max(f.shape[1] for _, fr in rows for f in fr[:1])
    prev = Image.new('RGBA', (cw * 10, sum(fr[0].shape[0] for _, fr in rows)), (92, 84, 104, 255))
    y = 0
    for _, fr in rows:
        for j, f in enumerate(fr):
            prev.alpha_composite(Image.fromarray(f, 'RGBA'), (j * cw, y))
        y += fr[0].shape[0]
    prev.save(out('previews', 'enemies', 'deaths.png'))
    print(f'reprocess: {len(cleaned)} sheets cleaned, {len(shadows)} shadow and {len(bosses)} boss deaths baked')
