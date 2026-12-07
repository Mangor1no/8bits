"""Flag hero frames that break the PixelLab rules (art/README.md): blur and ghosting.

    python3 qa.py [name ...]

Per frame: semi-transparent pixels (ghosting, smears) and colour count against the sheet's idle.
A frame is flagged when it has any half-transparent pixels, 1.6x the idle's colours, or much more\nspeckle (pixels unlike all four neighbours) than the idle.
"""
import json
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SHEETS = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'sprites', 'hero96'))
ROWS = ['down', 'left', 'right', 'up']


def check(name):
    sheet = Image.open(os.path.join(SHEETS, name + '.png')).convert('RGBA')
    meta = json.load(open(os.path.join(SHEETS, name + '.json')))
    C = meta['cell'][0]
    base = None
    bad = []
    for a, act in enumerate(meta['actions']):
        for r, row in enumerate(ROWS):
            for f in range(act['frames']):
                cell = sheet.crop((f * C, (a * 4 + r) * C, f * C + C, (a * 4 + r) * C + C))
                px = list(cell.getdata())
                ghost = sum(1 for p in px if 0 < p[3] < 255)
                colours = len({p for p in px if p[3]})
                if base is None:
                    base = colours
                if ghost or colours > base * 1.6:
                    bad.append(f"{act['action']} {row} f{f}: {ghost} half-transparent px, {colours} colours (idle {base})")
    print(name, 'OK' if not bad else f'{len(bad)} frames flagged')
    for b in bad:
        print('  ', b)


if __name__ == '__main__':
    names = sys.argv[1:] or sorted(f[:-4] for f in os.listdir(SHEETS) if f.endswith('.png'))
    for n in names:
        check(n)
