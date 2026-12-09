"""What every shadow shares (villains-and-bosses.md §1): the regions' colour ramps, the ember eyes, and the hurt and
death frames (a white flash and a shake; then it comes apart into smoke, rising and thinning)."""
import random

from PIL import Image

EMBER, EMBER_HOT = (0xFF, 0x8A, 0x3D), (0xFF, 0xD2, 0x7A)
SMOKE = [(0x0E, 0x0A, 0x16), (0x2A, 0x1F, 0x3D), (0x4A, 0x38, 0x66), (0x80, 0x6E, 0xAE)]
# the violet-black of the Long Night, and the regions' leanings
SHADE = [(0x0E, 0x0A, 0x16), (0x1A, 0x14, 0x28), (0x2A, 0x1F, 0x3D), (0x3A, 0x2D, 0x54), (0x4A, 0x38, 0x66),
         (0x62, 0x50, 0x8A), (0x80, 0x6E, 0xAE)]
FROST = [(0x10, 0x12, 0x22), (0x1A, 0x20, 0x36), (0x28, 0x32, 0x50), (0x3A, 0x4A, 0x70), (0x52, 0x6A, 0x96), (0x7E, 0x9C, 0xC4),
         (0xC8, 0xE4, 0xF4)]
INK = [(0x08, 0x06, 0x0C), (0x14, 0x10, 0x1C), (0x22, 0x1C, 0x2E), (0x34, 0x2C, 0x44), (0x4C, 0x42, 0x60), (0x6E, 0x62, 0x88),
       (0xA8, 0x98, 0xC8)]
WATER = [(0x08, 0x10, 0x1A), (0x10, 0x1C, 0x2A), (0x1A, 0x2C, 0x40), (0x26, 0x40, 0x5A), (0x38, 0x5C, 0x7A), (0x58, 0x88, 0xA4),
         (0x9A, 0xD0, 0xE8)]
PALE = [(0x1A, 0x16, 0x24), (0x2E, 0x2A, 0x3E), (0x4A, 0x46, 0x60), (0x6E, 0x6A, 0x88), (0x96, 0x92, 0xB0), (0xBE, 0xBC, 0xD4),
        (0xE8, 0xE6, 0xF4)]
DUSK = [(0x14, 0x0C, 0x18), (0x26, 0x16, 0x2C), (0x3C, 0x22, 0x40), (0x58, 0x30, 0x50), (0x7C, 0x42, 0x5C), (0xA8, 0x5C, 0x62),
        (0xE0, 0x9A, 0x7A)]                         # the hills at dusk: violet into a rose-orange glow
SLAG = [(0x16, 0x0A, 0x0A), (0x2A, 0x12, 0x10), (0x44, 0x1C, 0x16), (0x62, 0x28, 0x1A), (0x8A, 0x3A, 0x1E), (0xC8, 0x5A, 0x28),
        (0xFF, 0xB0, 0x50)]                         # slag: black crust, glowing at the seams
INKBLACK = [(0x03, 0x02, 0x05), (0x06, 0x05, 0x0A), (0x0A, 0x08, 0x10), (0x0E, 0x0B, 0x16), (0x14, 0x10, 0x20), (0x22, 0x1A, 0x34),
            (0x7A, 0x5C, 0xB8)]                     # the Book's own ink: near black, a violet sheen at the edges


def lum(c):
    return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]


def ramp_of(cols, ramp):
    """Every colour, ranked by brightness, spread over the ramp."""
    cols = sorted(cols, key=lum)
    return {c: ramp[min(len(ramp) - 1, int(i * len(ramp) / len(cols)))] for i, c in enumerate(cols)}


def _flash(im, k):
    res = im.copy()
    px = res.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a:
                px[x, y] = (r + (255 - r) * k // 10, g + (255 - g) * k // 10, b + (255 - b) * k // 10, a)
    return res


def _shift(im, dx, dy):
    res = Image.new('RGBA', im.size)
    res.alpha_composite(im, (dx, dy))
    return res


def hurt(f0):
    return [_flash(f0, 8), _shift(_flash(f0, 4), -1, 0), _shift(f0, 1, 0), f0]


def death(f0, seed):
    """Six frames: the body goes to smoke from the edges in, the smoke rises and thins."""
    rnd = random.Random(seed)
    src = f0.load()
    pts = [(x, y) for y in range(f0.height) for x in range(f0.width) if src[x, y][3]]
    if not pts:
        return [f0] * 6
    cy = sum(y for _, y in pts) / len(pts)
    order = {p: rnd.random() for p in pts}
    frames = []
    for i in range(6):
        k = (i + 1) / 6
        im = Image.new('RGBA', f0.size)
        px = im.load()
        for (x, y) in pts:
            o = order[(x, y)]
            if o > 1 - k * 0.55 or i == 5 and o > 0.15:          # gone to smoke: a puff above where it was
                if rnd.random() < 0.55 - k * 0.35:
                    ny = int(y - k * 10 - rnd.random() * 4)
                    nx = x + rnd.choice((-1, 0, 1))
                    if 0 <= nx < im.width and 0 <= ny < im.height:
                        c = SMOKE[min(3, int(rnd.random() * 2) + (1 if ny < cy else 0))]
                        px[nx, ny] = (*c, int(220 * (1 - k * 0.7)))
            else:                                                   # still body, darkening toward the smoke
                r, g, b, a = src[x, y]
                d = k * 0.6
                px[x, y] = (int(r * (1 - d) + 0x2A * d), int(g * (1 - d) + 0x1F * d), int(b * (1 - d) + 0x3D * d), a)
        frames.append(im)
    return frames
