"""The sheets of the shadow folk, of the beasts that the Night has taken (handdrawn/beasts) and of the small creatures round the town (handdrawn/meadow), for the page and the game. From art/src: python3 -m handdrawn.shades.sheets [kind ...] (or build.py shades)

One sheet a kind, sprites/enemies/<kind>.png: a block of eight rows for each action, one row a direction (DIRS). A second one, <kind>-2.png, where the first would be longer than phones take. Its entry in shadows.json
says which rows, how many drawings and how long each is up, where its eyes are (they glow), and how it fights (FIGHT in the kind's own file: the page and the game read the same numbers). Not all of a kind need look alike:
LOOKS are drawn on a sheet each, laid out the same (looks: the gloomlings, and what each of them has found)."""
import importlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image

from . import drawing, hold
from .palette import PAL

ROOT = Path(__file__).resolve().parents[4] / 'art/sprites'
BOOK = ROOT / 'enemies/shadows.json'
KINDS = {'long-night-shade': 'soldier', 'hollow-knight': 'knight', 'ink-shade': 'inkshade', 'gloomling': 'gloomling',
         'shadow-scarecrow': 'scarecrow', 'snuffer': 'snuffer', 'net-wraith': 'fisher', 'snow-shade': 'snowman',
         'slag-imp': 'slag', 'mine-shade': 'miner', 'powder-imp': 'powder', 'dune-shade': 'dune',
         'silent-ghost': 'ghost', 'night-drummer': 'drummer', 'page-wraith': 'reader', 'thorn-archer': 'archer',
         'dew-slime': 'meadow.slime', 'goose': 'meadow.goose', 'hedgehog': 'meadow.hedgehog', 'bumblebee': 'meadow.bee', 'radishling': 'meadow.radish', 'frog': 'meadow.frog', 'toadling': 'meadow.mushling',
         'thorn-boar': 'beasts.boar', 'dusk-hare': 'beasts.hare', 'rot-stag': 'beasts.stag', 'dusk-fox': 'beasts.fox', 'gloom-wolf': 'beasts.gloomwolf', 'frost-wolf': 'beasts.frostwolf', 'rot-treant': 'beasts.treant'}
DIRS = ['side', 'down-side', 'down', 'down-side-left', 'side-left', 'up-side-left', 'up', 'up-side']             # right, then clockwise, as everywhere
SIDE = 4096


def kind_of(name):
    return importlib.import_module('handdrawn.' + ('' if '.' in KINDS[name] else 'shades.') + KINDS[name])


def one(job):
    """All the drawings of a kind in one direction: [(action, drawing, its picture as letters, its eyes)], and where its hand is in those that HOLDS names"""
    name, view, look = job
    kind, out, at = kind_of(name), [], {}
    if look:
        kind.LOOK = look
    actions = hold.clear(kind, kind.actions(), (view,))
    for act, (poses, _) in actions.items():
        for i, pose in enumerate(poses):
            layers = drawing.layers(kind, view, pose)
            im, face = Image.new('L', (drawing.W, drawing.H)), Image.new('L', (drawing.W, drawing.H))
            for part, ink, mk in layers:
                im.paste(ink, (0, 0), mk)
                face.paste(ink if part == getattr(kind, 'FACE', 'head') else 0, (0, 0), mk)
            out.append((act, i, im.tobytes(), [] if KINDS[name].startswith('meadow.') else eyes(face)))        # (only the eyes of shadows glow)
            if act in getattr(kind, 'HOLDS', {}):
                at.setdefault(act, []).append(hand(view, pose, kind.BUILD, kind.HOLDS[act]))
    return out, at


def eyes(im):
    """Where they are: the middle of each cluster of embers in its face (not the fire that eats it)."""
    px, w, h = im.load(), *im.size
    lit = {(x, y) for y in range(h) for x in range(w) if chr(px[x, y]) in 'hij'}
    out = []
    while lit:
        todo, patch = [lit.pop()], []
        while todo:
            q = todo.pop()
            patch.append(q)
            for n in ((q[0] + a, q[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1)):
                if n in lit:
                    lit.remove(n)
                    todo.append(n)
        if len(patch) < 9:
            out.append((min(p[0] for p in patch), min(p[1] for p in patch)))
    out = sorted(out, key=lambda q: q[1])
    return sorted(out[:2]) if len(out) == 3 and out[2][1] > out[1][1] + 1 else sorted(out) if len(out) < 3 else []          # (what is lit below them is its mouth)


def hand(view, pose, build, side):
    """Where that hand is in the picture, px from where it stands (a rope goes from there)."""
    e, p = drawing.Eye(drawing.canvas(), drawing.EYES[view]), drawing.staged(view, pose)
    p.build = build
    x, y = e.px(p.palm(side))
    return [round(x), -round(y)]


def painted(im, pal):
    out = im.copy()
    used = {n for _, n in out.getcolors(256)}
    out.putpalette([v for n in range(256) for v in (pal.get(chr(n), (0, 0, 0)) if n in used else (0, 0, 0))])
    return out


def build(names=None):
    book = json.loads(BOOK.read_text())
    names = list(names or KINDS)
    looks = {n: getattr(kind_of(n), 'LOOKS', (None,)) for n in names}
    jobs = [(n, v, o) for n in names for o in looks[n] for v in DIRS]
    with ProcessPoolExecutor() as pool:
        got = dict(zip(jobs, pool.map(one, jobs)))
    for name in names:
        kind = kind_of(name)
        cells = {(act, i, v, o): (Image.frombytes('L', (drawing.W, drawing.H), data), seen) for o in looks[name] for v in DIRS for act, i, data, seen in got[name, v, o][0]}
        boxes = [im.getbbox() for im, _ in cells.values() if im.getbbox()]
        x0, y0, x1, y1 = min(b[0] for b in boxes) - 1, min(b[1] for b in boxes) - 1, max(b[2] for b in boxes) + 1, max(b[3] for b in boxes) + 1
        assert x0 >= 0 and y0 >= 0 and x1 <= drawing.W and y1 <= drawing.H, f'{name} runs off its canvas'
        c = max(x1 - x0, y1 - y0)
        c += c % 2
        x0, y0 = x0 - (c - (x1 - x0)) // 2, y1 - c
        actions = {act: (len(poses), ms) for act, (poses, ms) in kind.actions().items()}
        pages, anims, row = [[]], {}, 0
        for act, (n, ms) in actions.items():
            if (row + 8) * c > SIDE:
                pages.append([])
                row = 0
            pages[-1].append((act, row, n))
            anims[act] = [row, n, ms] + ([f'enemies/{name}-{len(pages)}.png'] if len(pages) > 1 else [])
            row += 8
        assert len(looks[name]) == 1 or len(pages) == 1, f'{name} has too many drawings to have looks as well'
        for o in looks[name]:
            for p, acts in enumerate(pages):
                sheet = Image.new('L', (c * max(n for _, _, n in acts), c * 8 * len(acts)))
                for act, at, n in acts:
                    for d, v in enumerate(DIRS):
                        for i in range(n):
                            sheet.paste(cells[act, i, v, o][0].crop((x0, y0, x0 + c, y0 + c)), (i * c, (at + d) * c))
                path = ROOT / 'enemies' / (name + (f'-{o}' if o != looks[name][0] else '') + (f'-{p + 1}' if p else '') + '.png')
                painted(sheet.convert('P'), {**PAL, **getattr(kind, 'PAL', {}), **getattr(kind, 'PALS', {}).get(o, {})}).save(path, optimize=True, transparency=0)
        light = {act: [[[[x - x0, y - y0] for x, y in cells[act, i, v, looks[name][0]][1]] for i in range(n)] for v in DIRS] for act, (n, _) in actions.items() if act != 'death'}
        book[name] = {'sheet': f'enemies/{name}.png', 'cell': c, 'anchor': [drawing.CX - x0, drawing.GY - y0], 'dirs': ['right', 'down-right', 'down', 'down-left', 'left', 'up-left', 'up', 'up-right'], 'anims': anims, 'eyes': light,
                      'fight': kind.FIGHT, **({'holds': {act: [got[name, v, looks[name][0]][1][act] for v in DIRS] for act in kind.HOLDS}} if hasattr(kind, 'HOLDS') else {}), **({'looks': [f'enemies/{name}' + (f'-{o}' if i else '') + '.png' for i, o in enumerate(looks[name])]} if looks[name][0] else {})}
        for old in ('dissolve', 'knockdown'):       # (their end is drawn; the baked ones go)
            (ROOT / f'enemies/deaths/{name}-{old}.png').unlink(missing_ok=True)
        print(f'{name}: cell {c}, {sum(n for n, _ in actions.values()) * 8} drawings, {len(pages)} sheet(s)')
    BOOK.write_text(json.dumps(book, indent=1))


if __name__ == '__main__':
    build(sys.argv[1:])
