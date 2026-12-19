"""The hand-drawn sprites: every Pixelorama project in art/handdrawn/ (*.pxo), read as Skeletor posed it
(lib/rig.posed_frames: each frame's Pose Layer), its animation tags naming the actions.

For now this writes review previews only (previews/handdrawn/): the side view facing right as drawn and facing
left as its mirror, every action looping, next to the hero and the CraftPix fox at the same scale. The game
sheets come once the pilot is approved and every direction is drawn.
"""
import glob
import os

from PIL import Image, ImageDraw

from builders.common import ROOT, out
from lib.px import font
from lib import rig

Z = 4
GROUND = (96, 118, 84, 255)
INK = (243, 237, 224, 255)


def _on(im, bg=GROUND):
    c = Image.new('RGBA', im.size, bg)
    c.alpha_composite(im)
    return c


def _refs(h):
    """The hero (idle, facing right) and the CraftPix fox (walk, facing right), feet on the same ground row."""
    refs = []
    hero = os.path.join(ROOT, 'sprites', 'hero', 'full', 'male-keeper.png')
    if os.path.exists(hero):
        sheet = Image.open(hero).convert('RGBA')
        refs.append(('hero', sheet.crop((0, 2 * 56, 64, 3 * 56)), 46))
    fox = os.path.join(ROOT, 'vendor', 'craftpix', 'hunt-animals', 'Tiled', 'Fox_walk.png')
    if os.path.exists(fox):
        sheet = Image.open(fox).convert('RGBA')
        f = sheet.crop((0, 96, 32, 128))
        refs.append(('CraftPix fox', f, f.getbbox()[3] - 1))
    return refs


def preview(name, path):
    frames, tags = rig.posed_frames(path)
    w, h = frames[0][0].size
    ground = max(f.getbbox()[3] for f, _ in frames if f.getbbox()) - 1
    refs = _refs(h)
    # the still sheet: each action a row, facing right then left
    pad, label = 6, 64
    cols = max(b - a + 1 for _, a, b in tags)
    sheet = Image.new('RGBA', (label + cols * (w + pad) * Z, len(tags) * 2 * (h + pad) * Z), (28, 23, 34, 255))
    d = ImageDraw.Draw(sheet)
    for r, (act, a, b) in enumerate(tags):
        for side in range(2):
            y = (2 * r + side) * (h + pad) * Z
            d.text((6, y + 6), f'{act}\n{"right" if side == 0 else "left"}', fill=INK, font=font(10))
            for i in range(a, b + 1):
                f = frames[i][0]
                f = f if side == 0 else f.transpose(Image.FLIP_LEFT_RIGHT)
                sheet.paste(_on(f).resize((w * Z, h * Z), Image.NEAREST), (label + (i - a) * (w + pad) * Z, y))
    sheet.save(out('previews', 'handdrawn', f'{name}.png'))
    # the GIF: every action in turn, right and left, with the references standing beside it
    ref_w = sum(r.width for _, r, _ in refs) + 4 * len(refs)
    W, H = ref_w + 2 * w + 8, max([h] + [ground + (r.height - g) for _, r, g in refs]) + 12
    gif, times = [], []
    for act, a, b in tags:
        for loop in range(3 if b - a < 6 else 2):
            for i in range(a, b + 1):
                f, ms = frames[i]
                c = Image.new('RGBA', (W, H), GROUND)
                x = 0
                for _, r, g in refs:
                    c.alpha_composite(r, (x, ground - g))
                    x += r.width + 4
                c.alpha_composite(f, (x, 0))
                c.alpha_composite(f.transpose(Image.FLIP_LEFT_RIGHT), (x + w + 8, 0))
                ImageDraw.Draw(c).text((2, H - 11), act, fill=INK, font=font(8))
                gif.append(c.resize((W * Z, H * Z), Image.NEAREST).convert('P', palette=Image.ADAPTIVE))
                times.append(ms)
    gif[0].save(out('previews', 'handdrawn', f'{name}.gif'), save_all=True, append_images=gif[1:],
                duration=times, loop=0, disposal=2)


def build():
    for path in sorted(glob.glob(os.path.join(ROOT, 'handdrawn', '*.pxo'))):
        name = os.path.splitext(os.path.basename(path))[0]
        preview(name, path)
        print('  handdrawn', name)
