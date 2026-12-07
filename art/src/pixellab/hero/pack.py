"""Pack the PixelLab hero into game sheets.

    python3 pack.py [name ...]        (from art/src/pixellab/hero; no names = every spec)

Each <name>.json here names a PixelLab character group, a state in it and, per action, the
animation of that state. The script downloads the group (cached in /tmp), puts every frame on a
112 x 112 cell (96 x 96 frames sit at (8, 8), the way PixelLab frames them), and writes
art/sprites/hero96/<name>.png + .json and art/previews/hero96/<name>.gif.

Rows: one block of 4 per action, down, left, right, up; left is right mirrored.
"""
import io
import json
import os
import sys
import urllib.request
import zipfile

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
SHEETS = os.path.join(ART, 'sprites', 'hero96')
PREVIEWS = os.path.join(ART, 'previews', 'hero96')
C = 112
ANCHOR = [56, 90]
DIRS = {'down': 'south', 'right': 'east', 'up': 'north'}
FPS_MS = {'idle': 160, 'run': 90, 'attack': 80, 'run_attack': 80, 'hurt': 100, 'death': 140, 'cast': 90}


def group_zip(character):
    path = f'/tmp/pixellab-{character}.zip'
    if not os.path.exists(path):
        url = f'https://api.pixellab.ai/mcp/characters/{character}/download'
        with urllib.request.urlopen(url) as r, open(path, 'wb') as f:
            f.write(r.read())
    return zipfile.ZipFile(path)


def frames(z, state, anim, d):
    pre = f'{state}/animations/{anim}/{d}/'
    out = []
    for n in sorted(n for n in z.namelist() if n.startswith(pre) and n.endswith('.png')):
        im = Image.open(io.BytesIO(z.read(n))).convert('RGBA')
        if im.size != (C, C):
            cell = Image.new('RGBA', (C, C))
            cell.paste(im, ((C - im.width) // 2, (C - im.height) // 2))
            im = cell
        out.append(im)
    return out


def preview(sheet, meta, path, scale=2, ticks=24):
    acts = meta['actions']
    out = []
    for t in range(ticks):
        f = Image.new('RGBA', (C * scale * len(acts), C * scale * 4), (74, 110, 62, 255))
        for a, act in enumerate(acts):
            i = t % act['frames']
            for r in range(4):
                cell = sheet.crop((i * C, (a * 4 + r) * C, i * C + C, (a * 4 + r) * C + C))
                f.alpha_composite(cell.resize((C * scale, C * scale), Image.NEAREST), (a * C * scale, r * C * scale))
        out.append(f.convert('P', palette=Image.ADAPTIVE))
    out[0].save(path, save_all=True, append_images=out[1:], duration=110, loop=0, optimize=True)


def pack(name):
    spec = json.load(open(os.path.join(HERE, name + '.json')))
    z = group_zip(spec['character'])
    blocks, meta = [], []
    for action, anim in spec['actions']:
        rows = {k: frames(z, spec['state'], anim, v) for k, v in DIRS.items()}
        rows['left'] = [im.transpose(Image.FLIP_LEFT_RIGHT) for im in rows['right']]
        n = len(rows['down'])
        assert n and all(len(r) == n for r in rows.values()), (name, action, {k: len(r) for k, r in rows.items()})
        blocks.append([rows[k] for k in ('down', 'left', 'right', 'up')])
        meta.append({'action': action, 'frames': n, 'ms': FPS_MS[action]})
    cols = max(m['frames'] for m in meta)
    sheet = Image.new('RGBA', (cols * C, len(blocks) * 4 * C))
    for b, block in enumerate(blocks):
        for r, row in enumerate(block):
            for c, im in enumerate(row):
                sheet.alpha_composite(im, (c * C, (b * 4 + r) * C))
    os.makedirs(SHEETS, exist_ok=True)
    os.makedirs(PREVIEWS, exist_ok=True)
    sheet.save(os.path.join(SHEETS, name + '.png'), optimize=True)
    info = {'cell': [C, C], 'anchor': ANCHOR, 'rows': ['down', 'left', 'right', 'up'], 'actions': meta}
    with open(os.path.join(SHEETS, name + '.json'), 'w') as f:
        json.dump(info, f, indent=1)
    preview(sheet, info, os.path.join(PREVIEWS, name + '.gif'))
    print(name, sheet.size, [(m['action'], m['frames']) for m in meta])


if __name__ == '__main__':
    names = sys.argv[1:] or sorted(f[:-5] for f in os.listdir(HERE) if f.endswith('.json'))
    for n in names:
        pack(n)
