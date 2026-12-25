"""Windows in a sprite: what the Hollow Keeper carries is the Night itself, and one looks through him into it (handdrawn/hollowkeeper/). In a sheet such a pixel has an alpha of 128, and nothing else
may have that. Whoever shows the sheet puts the stars there, and they stay where they are while he moves: the game's window.gdshader, the page's kgShow, and `shown` here for the previews."""
import os

from PIL import Image

from builders.common import ROOT

KEY = 128
KINDS = {'keeper-21': (12, 9, 28)}                  # whose sheets have them, and the colour that the drawings have there
_sky = {}


def cut(kind, im):
    """A drawing as the sheet has it."""
    if kind not in KINDS:
        return im
    im, colour = im.copy(), KINDS[kind]
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y][3] and px[x, y][:3] == colour:
                px[x, y] = (*colour, KEY)
    return im


def shown(kind, im, x=0, y=0):
    """And with the Night in it. x, y: where the picture stands."""
    if kind not in KINDS:
        return im
    if kind not in _sky:
        _sky[kind] = Image.open(os.path.join(ROOT, 'sprites', 'enemies', f'{kind}-stars.png')).convert('RGBA')
    sky, im = _sky[kind], im.copy()
    px, side, stars = im.load(), sky.height, sky.load()
    for j in range(im.height):
        for i in range(im.width):
            if px[i, j][3] == KEY:
                px[i, j] = stars[(i + x) % side, (j + y) % side]
    return im


def shut(arr):
    """The same as an array, with no windows in it: as it burns away one can't see through it."""
    arr = arr.copy()
    arr[arr[..., 3] == KEY, 3] = 255
    return arr


def has(path):
    """Whether that sheet is one of theirs."""
    name = os.path.basename(path)
    return any(name == f'{k}.png' or name.startswith(f'{k}-') for k in KINDS)
