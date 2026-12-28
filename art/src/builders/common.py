"""Shared by every builder: where files go, the hero sheet grid, labelled preview sheets and GIFs."""
import os

from PIL import Image, ImageDraw

from lib.px import font
from hero.figure import W, H
from hero.aura import AURA_RANKS


ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))     # art/


LOOKS = ['male', 'female']


DARK = dict(bg='#1C1722', cell_bg='#2C2436', ink=('#F3EDE0', '#B8B2A6', '#E8B04B', '#D8CBB0'))


DUSK = dict(bg='#2C2436', cell_bg='#4E465C', ink=('#F3EDE0', '#B8B2A6', '#E8B04B', '#D8CBB0'))


REF_BG = (190, 200, 192, 255)


COLS = 10                                            # as many drawings as the longest action of a companion has


def out(*parts):
    p = os.path.join(ROOT, *parts)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


def label_sheet(path, title, rows, scale, bg=REF_BG):
    """rows: [(label, [PIL images])]. Reference-style sheet: black pill labels, flat background."""
    lab_w = 150
    cw, ch = W * scale, H * scale
    cols = max(len(r[1]) for r in rows)
    im = Image.new('RGBA', (lab_w + cols * cw + 16, 56 + len(rows) * ch), bg)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 8, 360, 44), radius=18, fill=(0, 0, 0, 255))
    d.text((18, 14), title, font=font(20, True), fill=(255, 255, 255, 255))
    for r, (label, ims) in enumerate(rows):
        y = 56 + r * ch
        d.text((10, y + ch // 2 - 8), label, font=font(13, True), fill=(30, 30, 36, 255))
        for c, fr in enumerate(ims):
            im.alpha_composite(fr.resize((cw, ch), Image.NEAREST), (lab_w + c * cw, y))
    im.convert('RGB').save(path)


def gif(path, grid, n, scale=2, ms=110, bg=REF_BG[:3], size=(W, H)):
    """grid: rows of callables f(i) -> PIL image."""
    pad = 2
    cw, ch = size[0] * scale, size[1] * scale
    rows, cols = len(grid), max(len(r) for r in grid)
    shots = []
    for i in range(n):
        im = Image.new('RGBA', (cols * (cw + pad) + pad, rows * (ch + pad) + pad), bg + (255,))
        for r, row in enumerate(grid):
            for c, fn in enumerate(row):
                im.alpha_composite(fn(i).resize((cw, ch), Image.NEAREST), (pad + c * (cw + pad), pad + r * (ch + pad)))
        shots.append(im.convert('RGB').convert('P', palette=Image.ADAPTIVE, colors=255))
    shots[0].save(path, save_all=True, append_images=shots[1:], duration=ms, loop=0, disposal=2,
                  optimize=False)


def clip_over(base, im, x, y):
    """alpha_composite that lets im hang off any edge of base."""
    x0, y0 = max(0, -x), max(0, -y)
    x1, y1 = min(im.size[0], base.size[0] - x), min(im.size[1], base.size[1] - y)
    if x1 > x0 and y1 > y0:
        base.alpha_composite(im.crop((x0, y0, x1, y1)), (x + x0, y + y0))

