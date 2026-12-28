"""The hero: his layers per stance and where the points of his weapons are (handdrawn/lio), the aura rings, and his previews."""
from PIL import Image

from lib.px import sheet
from handdrawn.lio import points, sheets as lio
from hero.figure import W, H
from hero.aura import aura, AURA_RANKS, FRAMES
from builders import hero_previews
from builders.common import DARK, out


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
    points.write()
    aura_sheets()
    aura_preview()
    hero_previews.build()
