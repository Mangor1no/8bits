"""The region shadows drawn with PixelLab (villains-and-bosses.md, "Normal enemies"): one facing each, animated.

Sources: pixellab/mobs/<kind>/<anim>.png, a strip of CELL x CELL frames (move: its walk or flight loop; attack).
Each kind is added to sprites/enemies/shadows.json beside the CraftPix shadows (same layout: rows anim x
[down, left, right, up], 'anims' {name: [first row, frames, ms]}). Hurt and death are drawn here from its first
frame: a white flash and a shake; then it comes apart into smoke, rising and thinning, as every shadow does.
A side view (the snake, the scorpion) faces right: left is it mirrored, down and up reuse the two.
"""
import json
import os
import random

from PIL import Image

from .common import out

SRC = os.path.join(os.path.dirname(__file__), '..', 'pixellab', 'mobs')
CELL = 48
SMOKE = [(0x0E, 0x0A, 0x16), (0x2A, 0x1F, 0x3D), (0x4A, 0x38, 0x66), (0x80, 0x6E, 0xAE)]
# kind: (side view?, flies?, move ms, attack ms)
MOBS = {
    'bramble-snake': (True, False, 90, 70),
    'shadow-scarecrow': (False, False, 110, 90),
    'fog-crab': (False, False, 80, 80),
    'drowned-lantern': (False, True, 120, 80),
    'ice-bat': (False, True, 70, 70),
    'sand-scorpion': (True, False, 85, 70),
    'ink-moth': (False, True, 70, 70),
    'rot-treant': (False, False, 120, 90),
}


def _strip(kind, anim):
    im = Image.open(os.path.join(SRC, kind, f'{anim}.png')).convert('RGBA')
    return [im.crop((i * CELL, 0, (i + 1) * CELL, CELL)) for i in range(im.width // CELL)]


def _flash(im, k):
    res = im.copy()
    px = res.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a:
                px[x, y] = (r + (255 - r) * k // 10, g + (255 - g) * k // 10, b + (255 - b) * k // 10, a)
    return res


def _shift(im, dx, dy):
    res = Image.new('RGBA', im.size)
    res.alpha_composite(im, (dx, dy))
    return res


def _hurt(f0):
    return [_flash(f0, 8), _shift(_flash(f0, 4), -1, 0), _shift(f0, 1, 0), f0]


def _death(f0, seed):
    """Six frames: the body goes to smoke from the edges in, the smoke rises and thins."""
    rnd = random.Random(seed)
    src = f0.load()
    pts = [(x, y) for y in range(f0.height) for x in range(f0.width) if src[x, y][3]]
    if not pts:
        return [f0] * 6
    cy = sum(y for _, y in pts) / len(pts)
    order = {p: rnd.random() for p in pts}
    frames = []
    for i in range(6):
        k = (i + 1) / 6
        im = Image.new('RGBA', f0.size)
        px = im.load()
        for (x, y) in pts:
            o = order[(x, y)]
            if o > 1 - k * 0.55 or i == 5 and o > 0.15:          # gone to smoke: a puff above where it was
                if rnd.random() < 0.55 - k * 0.35:
                    ny = int(y - k * 10 - rnd.random() * 4)
                    nx = x + rnd.choice((-1, 0, 1))
                    if 0 <= nx < im.width and 0 <= ny < im.height:
                        c = SMOKE[min(3, int(rnd.random() * 2) + (1 if ny < cy else 0))]
                        px[nx, ny] = (*c, int(220 * (1 - k * 0.7)))
            else:                                                   # still body, darkening toward the smoke
                r, g, b, a = src[x, y]
                d = k * 0.6
                px[x, y] = (int(r * (1 - d) + 0x2A * d), int(g * (1 - d) + 0x1F * d), int(b * (1 - d) + 0x3D * d), a)
        frames.append(im)
    return frames


def _breath(f0):
    """Idle for those on the ground: settled, then a pixel lower and back."""
    sq = _shift(f0, 0, 1)
    return [f0, f0, sq, sq]


def build():
    path = out('sprites', 'enemies', 'shadows.json')
    with open(path) as fh:
        catalogue = json.load(fh)
    for n, (kind, (side, fly, move_ms, atk_ms)) in enumerate(MOBS.items()):
        move, attack = _strip(kind, 'move'), _strip(kind, 'attack')
        f0 = move[0]
        anims = ([('fly', move, move_ms)] if fly else [('idle', _breath(f0), 220), ('run', move, move_ms)]) + \
            [('attack', attack, atk_ms), ('hurt', _hurt(f0), 70), ('death', _death(f0, n), 100)]
        width = max(len(fr) for _, fr, _ in anims) * CELL
        sheet = Image.new('RGBA', (width, CELL * 4 * len(anims)))
        table = {}
        for k, (a, frames, ms) in enumerate(anims):
            table[a] = [k * 4, len(frames), ms]
            for d, dname in enumerate(['down', 'left', 'right', 'up']):
                flip = side and dname in ('left', 'up')
                for i, fr in enumerate(frames):
                    sheet.alpha_composite(fr.transpose(Image.FLIP_LEFT_RIGHT) if flip else fr, (i * CELL, (k * 4 + d) * CELL))
        sheet.save(out('sprites', 'enemies', f'{kind}.png'))
        feet = f0.getbbox()[3]
        catalogue[kind] = {'sheet': f'enemies/{kind}.png', 'cell': CELL, 'anchor': [CELL // 2, feet - 1],
                           'dirs': ['down', 'left', 'right', 'up'], 'anims': table}
    with open(path, 'w') as fh:
        json.dump(catalogue, fh, indent=1)
