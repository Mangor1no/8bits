"""Build every hero and aura asset, plus the preview sheets.

    python3 build.py            # from art/src

Game-ready sprite sheets (1x, transparent, 48 x 48 cells):
  art/sprites/hero/<look>-<rank>.png   rows = actions, columns = frames
  art/sprites/aura/<rank>.png          3 frames in a row
Previews:
  art/concepts/hero-ranks.png          idle frame 0 on aura frame 0, every rank
  art/concepts/aura-rings.png          every aura frame, enlarged
  art/concepts/actions/<rank>.png      every action of one rank, both looks
  art/concepts/anim/idle.gif           all ranks idling on their auras
  art/concepts/anim/<action>.gif       one action, all ranks, male look
"""
import os

from PIL import Image

from px import Sprite, sheet, hx
from hero3 import RANKS
from anim import ACTIONS, frames, W, H
from aura import aura, AURA_RANKS, FRAMES

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..'))
LOOKS = ['male', 'female']
DARK = dict(bg='#1C1722', cell_bg='#2C2436', ink=('#F3EDE0', '#B8B2A6', '#E8B04B', '#D8CBB0'))
DUSK = dict(bg='#2C2436', cell_bg='#4E465C', ink=('#F3EDE0', '#B8B2A6', '#E8B04B', '#D8CBB0'))
MID = dict(bg='#8C8698', cell_bg='#A8A2B4', ink=('#1C1722', '#2B2230', '#2B2230', '#2B2230'))


def out(*parts):
    p = os.path.join(ROOT, *parts)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


def stack(*sprites):
    """Composite sprites of the same size (first is at the back)."""
    s = Sprite(W, H)
    for sp in sprites:
        if sp is None:
            continue
        for y in range(H):
            for x in range(W):
                c = sp.cells[y][x]
                if c:
                    s.cells[y][x] = c
    return s


def hero_sheets():
    cols = max(n for _, n in ACTIONS)
    for look in LOOKS:
        for rank in RANKS:
            img = Image.new('RGBA', (W * cols, H * len(ACTIONS)), (0, 0, 0, 0))
            for r, (act, n) in enumerate(ACTIONS):
                for c, s in enumerate(frames(look, rank, act)):
                    img.alpha_composite(s.image(1), (c * W, r * H))
            img.save(out('sprites', 'hero', f'{look}-{rank.lower()}.png'))


def aura_sheets():
    for rank in AURA_RANKS:
        img = Image.new('RGBA', (W * FRAMES, H), (0, 0, 0, 0))
        for f in range(FRAMES):
            img.alpha_composite(aura(rank, f).image(1), (f * W, 0))
        img.save(out('sprites', 'aura', f'{rank.lower()}.png'))


def previews():
    idle0 = {(lk, rk): frames(lk, rk, 'idle')[0] for lk in LOOKS for rk in RANKS}
    rows = [(lk.title(), [(rk, stack(aura(rk, 0), idle0[(lk, rk)])) for rk in RANKS])
            for lk in LOOKS]
    sheet('The hero by rank', rows, scale=5, floor=False,
          subtitle='Idle frame 0 standing on aura frame 0. Aura circle from Blaze up.',
          **DUSK).save(out('concepts', 'hero-ranks.png'))

    rows = [(rk, [(f'frame {f}', aura(rk, f)) for f in range(FRAMES)]) for rk in AURA_RANKS]
    sheet('Aura rings: 3 frames per rank', rows, scale=5, floor=False,
          subtitle='48 x 48, anchor (24, 38) between the soles. The loop is seamless.',
          **DARK).save(out('concepts', 'aura-rings.png'))

    for rk in RANKS:
        rows = []
        for lk in LOOKS:
            for act, n in ACTIONS:
                rows.append((f'{lk.title()}: {act}',
                             [(str(i), s) for i, s in enumerate(frames(lk, rk, act))]))
        sheet(f'{rk}: battle actions', rows, scale=3, floor=False, label_h=14,
              subtitle='48 x 48 frames. Idle 4, walk 6, attack 6, hurt 2, skill 6, victory 4, KO 4.',
              **MID).save(out('concepts', 'actions', f'{rk.lower()}.png'))


def _gif(path, grid, n, scale=3, ms=140, bg='#4E465C'):
    """grid: rows of callables f(i) -> Sprite. Saves an animated GIF."""
    pad = 4
    cw, ch = W * scale, H * scale
    rows, cols = len(grid), max(len(r) for r in grid)
    shots = []
    for i in range(n):
        im = Image.new('RGBA', (cols * (cw + pad) + pad, rows * (ch + pad) + pad), hx(bg) + (255,))
        for r, row in enumerate(grid):
            for c, fn in enumerate(row):
                im.alpha_composite(fn(i).image(scale), (pad + c * (cw + pad), pad + r * (ch + pad)))
        shots.append(im.convert('RGB').convert('P', palette=Image.ADAPTIVE, colors=255))
    shots[0].save(path, save_all=True, append_images=shots[1:], duration=ms, loop=0,
                  disposal=2, optimize=False)


def gifs():
    cache = {}

    def fr(lk, rk, act):
        k = (lk, rk, act)
        if k not in cache:
            cache[k] = frames(lk, rk, act)
        return cache[k]

    # idle (4 frames) on the aura (3 frames): 12 frames loop both
    grid = [[(lambda i, lk=lk, rk=rk: stack(aura(rk, i % FRAMES),
                                            fr(lk, rk, 'idle')[i % 4]))
             for rk in RANKS] for lk in LOOKS]
    _gif(out('concepts', 'anim', 'idle.gif'), grid, 12, ms=160)
    for act, n in ACTIONS:
        if act == 'idle':
            continue
        grid = [[(lambda i, rk=rk, act=act, n=n: stack(aura(rk, i % FRAMES),
                                                       fr('male', rk, act)[i % n]))
                 for rk in RANKS[:4]],
                [(lambda i, rk=rk, act=act, n=n: stack(aura(rk, i % FRAMES),
                                                       fr('male', rk, act)[i % n]))
                 for rk in RANKS[4:]]]
        _gif(out('concepts', 'anim', f'{act}.gif'), grid, n * 3, ms=130)


if __name__ == '__main__':
    hero_sheets()
    aura_sheets()
    previews()
    gifs()
    print('done')
