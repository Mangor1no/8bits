"""The hand-drawn sprites: every Pixelorama project in art/handdrawn/ (*.pxo), read as Pixelorama saved it
(lib/rig.posed_frames: each frame's Pose Layer when Skeletor posed it, else its visible layers composited).

A project's animation tags are "<action> <view>", the views being down, up and side (facing right). For a
project named after a shadow (a kind in sprites/enemies/shadows.json) this writes the game sheet
sprites/enemies/<kind>.png and the kind's entry: one block of 8 rows per action (idle, run, attack, hurt,
death) in the game's direction order, the diagonals using the side view, the left ones mirrored. The baked
deaths (dissolve, knockdown) are kept; `scripts/art reprocess` re-bakes them from the new sheet.
Previews go to previews/handdrawn/<name>.png and .gif.
"""
import glob
import json
import os

from PIL import Image, ImageDraw

from builders.common import ROOT, out
from lib.px import font
from lib import rig

Z = 4
GROUND = (96, 118, 84, 255)
INK = (243, 237, 224, 255)
ORDER = ['idle', 'run', 'walk', 'attack', 'hurt', 'death']
DIR8 = ['right', 'down-right', 'down', 'down-left', 'left', 'up-left', 'up', 'up-right']
VIEW_OF = {'right': ('side', False), 'down-right': ('side', False), 'down': ('down', False),
           'down-left': ('side', True), 'left': ('side', True), 'up-left': ('side', True), 'up': ('up', False),
           'up-right': ('side', False)}


def actions(path):
    """{action: {view: [(frame, ms)]}} from a project's "<action> <view>" tags."""
    frames, tags = rig.posed_frames(path)
    res = {}
    for name, a, b in tags:
        act, _, view = name.partition(' ')
        res.setdefault(act, {})[view or 'side'] = frames[a:b + 1]
    return res


def _on(im, bg=GROUND):
    c = Image.new('RGBA', im.size, bg)
    c.alpha_composite(im)
    return c


def preview(name, acts):
    order = [a for a in ORDER if a in acts]
    views = ['down', 'side', 'up']
    w, h = next(iter(acts[order[0]].values()))[0][0].size
    cols = max(len(fs) for by in acts.values() for fs in by.values())
    pad, label = 4, 70
    rows = [(a, v) for a in order for v in views if v in acts[a]]
    sheet = Image.new('RGBA', (label + cols * (w + pad) * Z, len(rows) * (h + pad) * Z), (28, 23, 34, 255))
    d = ImageDraw.Draw(sheet)
    for r, (a, v) in enumerate(rows):
        y = r * (h + pad) * Z
        d.text((6, y + 6), f'{a}\n{v}', fill=INK, font=font(12))
        for i, (f, _) in enumerate(acts[a][v]):
            sheet.paste(_on(f).resize((w * Z, h * Z), Image.NEAREST), (label + i * (w + pad) * Z, y))
    sheet.save(out('previews', 'handdrawn', f'{name}.png'))
    # the GIF: each action in turn, the four main directions side by side
    hero = Image.open(os.path.join(ROOT, 'sprites', 'hero', 'full', 'male-keeper.png')).convert('RGBA')
    hero = hero.crop((0, 0, 64, 56))
    hero = hero.crop(hero.getbbox())
    ground = max(f.getbbox()[3] for by in acts.values() for fs in by.values() for f, _ in fs if f.getbbox())
    W, H = hero.width + 4 * (w + 2) + 8, max(h, ground + 4) + 10
    gif, times = [], []
    for a in order:
        n = max(len(fs) for fs in acts[a].values())
        for loop in range(2 if a != 'death' else 1):
            for i in range(n):
                c = Image.new('RGBA', (W, H), GROUND)
                c.alpha_composite(hero, (2, ground - hero.height))
                x = hero.width + 6
                for d8 in ('down', 'right', 'left', 'up'):
                    v, flip = VIEW_OF[d8]
                    fs = acts[a].get(v)
                    if fs:
                        f = fs[min(i, len(fs) - 1)][0]
                        c.alpha_composite(f.transpose(Image.FLIP_LEFT_RIGHT) if flip else f, (x, 0))
                    x += w + 2
                ImageDraw.Draw(c).text((2, H - 10), a, fill=INK, font=font(8))
                gif.append(c.resize((W * Z, H * Z), Image.NEAREST).convert('P', palette=Image.ADAPTIVE))
                times.append(next(iter(acts[a].values()))[0][1])
    gif[0].save(out('previews', 'handdrawn', f'{name}.gif'), save_all=True, append_images=gif[1:],
                duration=times, loop=0, disposal=2)


def export_shadow(kind, acts):
    """The game sheet and shadows.json entry for a shadow kind."""
    order = [a for a in ORDER if a in acts]
    cell = next(iter(acts[order[0]].values()))[0][0].width
    width = max(len(fs) for by in acts.values() for fs in by.values())
    sheet = Image.new('RGBA', (width * cell, cell * 8 * len(order)))
    table = {}
    for a_i, a in enumerate(order):
        fs0 = acts[a].get('side') or next(iter(acts[a].values()))
        table[a] = [a_i * 8, len(fs0), fs0[0][1]]
        for d_i, d8 in enumerate(DIR8):
            v, flip = VIEW_OF[d8]
            fs = acts[a].get(v) or fs0
            for f_i, (f, _) in enumerate(fs):
                sheet.alpha_composite(f.transpose(Image.FLIP_LEFT_RIGHT) if flip else f,
                                      (f_i * cell, (a_i * 8 + d_i) * cell))
    sheet.save(out('sprites', 'enemies', f'{kind}.png'))
    path = os.path.join(ROOT, 'sprites', 'enemies', 'shadows.json')
    data = json.load(open(path))
    old = data.get(kind, {})
    rest = (acts.get('idle') or acts[order[0]])        # the feet at rest, seen from the side (a lunge moves
    rest = rest.get('side') or next(iter(rest.values()))  # them; the back view's tail hangs below them)
    ground = max(f.getbbox()[3] for f, _ in rest if f.getbbox())
    entry = {'sheet': f'enemies/{kind}.png', 'cell': cell, 'anchor': [cell // 2, ground - 1], 'dirs': DIR8,
             'anims': table}
    for a, spec in old.get('anims', {}).items():        # the baked deaths live on their own sheets
        if len(spec) > 3:
            entry['anims'][a] = spec
    data[kind] = entry
    json.dump(data, open(path, 'w'), indent=1)


def build():
    kinds = json.load(open(os.path.join(ROOT, 'sprites', 'enemies', 'shadows.json')))
    for path in sorted(glob.glob(os.path.join(ROOT, 'handdrawn', '*.pxo'))):
        name = os.path.splitext(os.path.basename(path))[0]
        acts = actions(path)
        preview(name, acts)
        if name in kinds:
            export_shadow(name, acts)
        print('  handdrawn', name, '(in the game)' if name in kinds else '(preview only)')
