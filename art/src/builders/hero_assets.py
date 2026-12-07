"""The hero: his sheets (full, and as layers: base, hair, weapon back and front per stance), the
aura rings, and the hero previews (ranks, hair, aura, every action, one GIF per action)."""
from PIL import Image

from lib.px import sheet
from hero.outfits import RANKS
from hero import hair
from hero.figure import HERO_ACTIONS as ACTIONS, DIRS, W, H, frames, image
from hero.aura import aura, AURA_RANKS, FRAMES
from builders.common import (LOOKS, DARK, DUSK, out, on_aura, hero_frames, sheet_img, stances, label_sheet,
                             gif)


def hero_sheets():
    """Per stance: a base per face and rank (no hair, no weapon) and a hair sheet per style. A hair
    sheet holds every pixel where the hero with that hair differs from the bald one, so base + hair
    is exactly the hero with that hair, on either face. Per weapon: its back and front layers,
    the same for every face, rank and hair. The plain-sword hero is also written whole."""
    for name, weapons in stances():
        kit = weapons[0]
        for rank in RANKS:
            base = {face: hero_frames(face + '/none', rank, kit, 'body') for face in LOOKS}
            for face in LOOKS:
                sheet_img(base[face]).save(out('sprites', 'hero', name, 'base', f'{face}-{rank.lower()}.png'))
            for style in hair.STYLES:
                layer = None
                for face in LOOKS:
                    full = hero_frames(f'{face}/{style}', rank, kit, 'body')
                    diff = [(c, r, {q: v for q, v in cells.items() if b.get(q) != v})
                            for (c, r, cells), (_, _, b) in zip(full, base[face])]
                    assert all(q in cells for (_, _, cells), (_, _, b) in zip(full, base[face]) for q in b)
                    assert layer is None or diff == layer, (name, rank, style, 'hair layer differs by face')
                    layer = diff
                    if name == 'sword' and style == hair.DEFAULT[face]:
                        sheet_img(hero_frames(face, rank)).save(out('sprites', 'hero', 'full', f'{face}-{rank.lower()}.png'))
                sheet_img(layer).save(out('sprites', 'hero', name, 'hair', f'{style}-{rank.lower()}.png'))
        # every weapon of the stance holds the same body
        if len(weapons) > 1:
            assert hero_frames('male/none', 'Wick', weapons[-1], 'body') == hero_frames('male/none', 'Wick', kit, 'body')
        for w in weapons:
            slug = w.name if w else 'plain-sword'
            for side in ('back', 'front'):
                lay = hero_frames('male/none', 'Wick', w, side)
                assert lay == hero_frames('female/long', 'Keeper', w, side), (slug, side, 'weapon layer differs')
                sheet_img(lay).save(out('sprites', 'hero', 'weapons', f'{slug}-{side}.png'))


def aura_sheets():
    for rank in AURA_RANKS:
        img = Image.new('RGBA', (W * FRAMES, H), (0, 0, 0, 0))
        for f in range(FRAMES):
            img.alpha_composite(aura(rank, f).image(1), (f * W, 0))
        img.save(out('sprites', 'hero', 'aura', f'{rank.lower()}.png'))


def previews():
    rows = []
    for lk in LOOKS:
        rows.append((lk.title(), [(rk, on_aura(rk, 0, frames(lk, rk, 'idle', 'down')[0]).resize((W * 5, H * 5), Image.NEAREST))
                                  for rk in RANKS]))
    sheet('The hero by rank', rows, scale=5, floor=False,
          subtitle='Facing down, idle frame 1, standing on aura frame 1 (aura from Blaze up).',
          **DUSK).save(out('previews', 'hero', 'ranks.png'))

    big = lambda look: (look, image(frames(look, 'Wick', 'idle', 'down')[0]).resize((W * 4, H * 4), Image.NEAREST))
    side = lambda look, d: (d, image(frames(look, 'Wick', 'idle', d)[0]).resize((W * 4, H * 4), Image.NEAREST))
    rows = [(f'{face.title()} face', [big(f'{face}/none')] + [big(f'{face}/{st}') for st in hair.STYLES])
            for face in LOOKS]
    rows += [(f'{st.title()} hair, every view',
              [side(f"{hair.DEFAULT_FACE.get(st, ['male', 'female'][i % 2])}/{st}", d) for d in DIRS])
             for i, st in enumerate(hair.STYLES)]
    rows += [('Colours', [(col, big(f'{face}/{st}/{col}')[1]) for face, st, col in
                          zip(['male', 'female'] * 3, ['spiky', 'long', 'ponytail', 'bob', 'short'], hair.COLOURS)])]
    sheet('The hero: face + hair', rows, scale=4, floor=False,
          subtitle='The hair is its own layer: any style on either face, any colour. "none" is the bald base.',
          **DUSK).save(out('previews', 'hero', 'hair.png'))

    rows = [(rk, [(f'frame {f + 1}', aura(rk, f)) for f in range(FRAMES)]) for rk in AURA_RANKS]
    sheet('Aura rings: 3 frames per rank', rows, scale=5, floor=False,
          subtitle='64 x 56, anchor (32, 46) under the hero. Frame 1 > 2 > 3 > 1: the ripple grows outward.',
          **DARK).save(out('previews', 'hero', 'aura.png'))

    for rk in RANKS:
        rows = []
        for act, n, _ in ACTIONS:
            for d in DIRS:
                rows.append((f'{act} - {d}', [image(c) for c in frames('male', rk, act, d)]))
        label_sheet(out('previews', 'hero', 'actions', f'{rk.lower()}.png'), f'{rk.upper()}  (male)', rows, 2)


TIMING = {'idle': 140, 'run': 90, 'attack': 80, 'run_attack': 80,
          'hurt': 100, 'death': 140, 'cast': 90}


def gifs():
    for act, n, _ in ACTIONS:
        cache = {(rk, d): frames('male', rk, act, d) for rk in RANKS for d in DIRS}
        loop = n * 3 if n % 3 else n            # loop the 3-frame aura too
        grid = [[(lambda i, rk=rk, d=d: on_aura(rk, i % FRAMES, cache[(rk, d)][i % n])) for rk in RANKS]
                for d in DIRS]
        gif(out('previews', 'hero', 'anim', f'{act}.gif'), grid, loop, ms=TIMING[act])


def build():
    hero_sheets()
    aura_sheets()
    previews()
    gifs()
