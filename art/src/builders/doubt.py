"""Lio's two dark selves, drawn by hero/figure.py and recoloured, so they are unmistakably him. Writes each boss's
source strips to pixellab/bosses/<boss>/<anim>/<dir>.png (the folder boss_assets reads; the art is ours, not
PixelLab's).
  lios-doubt (Ch 22): Lio at 16 (Wick) in shadow; the one thing in colour, a burnt cake held out in front of him.
  shadow-lio (Ch 26): Lio older, in the Keeper armour (the Keeper rank's outfit), in the Book's grey-violet ink."""
import os
from PIL import Image
from hero.figure import W, H, AX, AY, frames, image
from hero import armory

ROOT = os.path.join(os.path.dirname(__file__), '..', 'pixellab', 'bosses')
C = 64                                               # the cell: the 64 x 56 hero frame, 8 px of headroom
RAMP = [(14, 10, 22), (42, 31, 61), (74, 56, 102), (128, 110, 174)]   # GB_LOOK.shadow, dark to light
INK = [(8, 6, 12), (26, 20, 36), (50, 42, 68), (138, 122, 168)]        # the Book's ink: GB_LOOK.ink, black armour
EMBER = (255, 138, 61)
DIRS = {'south': 'down', 'west': 'left', 'east': 'right', 'north': 'up',
        'south-east': 'down-right', 'south-west': 'down-left', 'north-east': 'up-right', 'north-west': 'up-left'}
ANIMS = [('idle', 'idle'), ('walk', 'run'), ('attack', 'attack')]


def shade(im, ramp=RAMP, gamma=1.0):
    """Every pixel to a four-tone ramp by its brightness (gamma above 1 pushes it darker)."""
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            lum = ((0.3 * r + 0.59 * g + 0.11 * b) / 255) ** gamma
            px[x, y] = ramp[min(3, int(lum * 4.2))] + (a,)
    return im


def cake(im, d, i):
    """A small burnt cake in his hands (not when he faces away, and not mid-swing)."""
    if d.startswith('north'):
        return
    bob = (i // 3) % 2
    cx = {'south': AX - 3, 'west': AX - 9, 'east': AX + 3, 'south-east': AX, 'south-west': AX - 6}[d]
    cy = AY - 15 + 8 + bob
    for x in range(6):
        for y in range(4):
            col = (58, 30, 18) if y else (24, 14, 10)   # brown sides, a charred black top
            if (x in (0, 5)) and y == 3:
                continue
            im.putpixel((cx + x, cy + y), col + (255,))
    im.putpixel((cx + 2, cy - 1), (40, 40, 40, 255))   # the candle, out
    im.putpixel((cx + 2, cy - 2), (90, 90, 90, 255))
    im.putpixel((cx + 4, cy), EMBER + (255,))          # one ember still glowing in the char


def build():
    w = armory.WEAPONS['broadsword']
    for boss, rank, ramp, gamma, held in (('lios-doubt', 'Wick', RAMP, 1.0, cake), ('shadow-lio', 'Keeper', INK, 1.9, None)):
        for name, action in ANIMS:
            os.makedirs(os.path.join(ROOT, boss, name), exist_ok=True)
            for d, hd in DIRS.items():
                cells = frames('male', rank, action, hd, w)
                strip = Image.new('RGBA', (C * len(cells), C))
                for i, c in enumerate(cells):
                    im = shade(image(c), ramp, gamma)
                    if held and name != 'attack':
                        held(im, d, i)
                    strip.alpha_composite(im, (i * C, C - H))
                strip.save(os.path.join(ROOT, boss, name, f'{d}.png'))


if __name__ == '__main__':
    build()
