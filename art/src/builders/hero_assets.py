"""The hero: his sheets as layers (base, hair, weapon back and front per stance), the aura rings, and his previews. The stances drawn anew come from handdrawn/lio (its DONE), whole hero and all; the others are still
the old hero's (hero/figure.py), until they are redone too."""
from PIL import Image

from lib.px import sheet
from handdrawn.lio import sheets as lio
from hero.outfits import RANKS
from hero import hair
from hero.figure import W, H
from hero.aura import aura, AURA_RANKS, FRAMES
from builders import hero_previews
from builders.common import LOOKS, DARK, out, hero_frames, sheet_img, stances


def hero_sheets():
    """Per stance: a base per face and rank (no hair, no weapon) and a hair sheet per style. A hair
    sheet holds every pixel where the hero with that hair differs from the bald one, so base + hair
    is exactly the hero with that hair, on either face. Per weapon: its back and front layers,
    the same for every face, rank and hair."""
    for name, weapons in stances():
        if name in lio.DONE:
            continue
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


def aura_preview():
    rows = [(rk, [(f'frame {f + 1}', aura(rk, f)) for f in range(FRAMES)]) for rk in AURA_RANKS]
    sheet('Aura rings: 3 frames per rank', rows, scale=5, floor=False,
          subtitle='64 x 56, anchor (32, 46) under the hero. Frame 1 > 2 > 3 > 1: the ripple grows outward.',
          **DARK).save(out('previews', 'hero', 'aura.png'))


def build():
    lio.make()
    hero_sheets()
    aura_sheets()
    aura_preview()
    hero_previews.build()
