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
RAMP = [(14, 10, 22), (30, 22, 46), (48, 36, 70), (74, 56, 102), (102, 84, 140), (136, 118, 182)]   # GB_LOOK.shadow, dark to light
INK = [(8, 6, 12), (18, 14, 26), (32, 26, 46), (54, 46, 74), (88, 78, 114), (142, 128, 172)]   # the Book's ink: black armour
EMBER = (255, 138, 61)
DIRS = {'south': 'down', 'west': 'left', 'east': 'right', 'north': 'up',
        'south-east': 'down-right', 'south-west': 'down-left', 'north-east': 'up-right', 'north-west': 'up-left'}
ANIMS = [('idle', 'idle'), ('walk', 'run'), ('attack', 'attack')]


RAMP_FACE = [(30, 24, 44), (62, 50, 86), (100, 86, 130), (150, 136, 184), (196, 186, 222)]   # his face and hands, paler
INK_FACE = [(26, 22, 34), (54, 48, 70), (92, 84, 112), (140, 132, 164), (186, 180, 206)]


def _at(ramp, t):
    t = min(1.0, max(0.0, t)) * (len(ramp) - 1)
    i = min(len(ramp) - 2, int(t))
    f = t - i
    return tuple(int(round(ramp[i][k] * (1 - f) + ramp[i + 1][k] * f)) for k in range(3))


def shade(im, ramp=RAMP, gamma=1.0, face=None):
    """Every pixel onto the ramp by its brightness, smoothly (each of the drawing's tones stays its own, so his
    folds, buckles and hair keep their shading); skin goes on a paler ramp of its own so his face still reads."""
    import colorsys
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            lum = ((0.3 * r + 0.59 * g + 0.11 * b) / 255) ** gamma
            h, sat, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            skin = face is not None and 0.02 < h < 0.11 and 0.18 < sat < 0.62 and v > 0.55
            px[x, y] = _at(face if skin else ramp, min(1.0, lum * 1.15)) + (a,)
    return im


def _h(x, y, k):
    import zlib
    return (zlib.crc32(f'{x},{y},{k}'.encode()) & 0xffff) / 0xffff


def eyes_of(im):
    """Lio's eyes before the recolour: the blue pixels in the upper part of his figure (Aldric's blue eyes)."""
    import colorsys
    bb = im.getbbox()
    if not bb:
        return []
    px = im.load()
    top = bb[1] + (bb[3] - bb[1]) * 0.45
    res = []
    for y in range(bb[1], int(top)):
        for x in range(bb[0], bb[2]):
            r, g, b, a = px[x, y]
            if a:
                h, sat, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
                if 0.53 < h < 0.7 and sat > 0.35 and v > 0.4:
                    res.append((x, y))
    return res


def finish(im, eyes, d, i, kind):
    """Each dark self its own finish on Lio's figure.
    doubt: hollow pale eyes; smoke rising off his head and shoulders; shadow dripping off him.
    ink:   violet eyes; a rim of the Book's violet light round him; glowing cracks in the armour; ink dripping."""
    px = im.load()
    W_, H_ = im.size
    solid = {(x, y) for y in range(H_) for x in range(W_) if px[x, y][3]}
    if not solid:
        return
    for q in eyes:
        if q in solid:
            px[q] = ((226, 226, 244, 255) if kind == 'doubt' else (186, 146, 255, 255))
    tops = [(x, y) for (x, y) in solid if (x, y - 1) not in solid]
    bottoms = [(x, y) for (x, y) in solid if (x, y + 1) not in solid]
    if kind == 'doubt':
        for (x, y) in tops:                                     # smoke wisps rising, a little higher each frame
            if _h(x, 0, 1) > 0.86:
                h = 2 + int(_h(x, 1, 2) * 3)
                drift = ((i + int(_h(x, 2, 3) * 8)) % 6)
                for k in range(h):
                    yy, xx = y - 1 - k - drift, x + (1 if (k + drift) % 4 == 3 else 0)
                    if 0 <= yy < H_ and (xx, yy) not in solid and 0 <= xx < W_:
                        px[xx, yy] = ((74, 56, 102, 255) if k < h - 1 else (48, 36, 70, 255))
        for (x, y) in bottoms:                                  # shadow dripping off him
            if _h(x, 3, 4) > 0.9 and y < H_ - 3:
                ln = 1 + ((i + int(_h(x, 4, 5) * 5)) % 3)
                for k in range(1, ln + 1):
                    if (x, y + k) not in solid:
                        px[x, y + k] = (30, 22, 46, 255)
    else:
        ring = set()
        for (x, y) in solid:                                    # the Book's violet light round his edge
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + a, y + b)
                if q not in solid and 0 <= q[0] < W_ and 0 <= q[1] < H_:
                    ring.add(q)
        for q in ring:
            if (q[0] + q[1] + i) % 3:
                px[q] = (110, 80, 170, 255)
        bb = im.getbbox()
        for k in range(4):                                      # cracks of violet light in the armour
            x0 = bb[0] + 4 + int(_h(k, 0, 7) * max(1, bb[2] - bb[0] - 8))
            y0 = bb[1] + 14 + int(_h(k, 1, 7) * max(1, (bb[3] - bb[1]) // 2))
            for j in range(4):
                q = (x0 + (j if k % 2 else -j) // 2, y0 + j)
                if q in solid:
                    px[q] = (184, 168, 230, 255) if j % 2 == 0 else (138, 112, 200, 255)
        for (x, y) in bottoms:                                  # ink dripping
            if _h(x, 5, 6) > 0.88 and y < H_ - 3:
                ln = 1 + ((i + int(_h(x, 6, 7) * 5)) % 3)
                for k in range(1, ln + 1):
                    q = (x, y + k)
                    if q not in solid and q not in ring:
                        px[q] = (8, 6, 12, 255)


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
    for boss, rank, ramp, gamma, held, face in (('lios-doubt', 'Wick', RAMP, 1.0, cake, RAMP_FACE),
                                                 ('shadow-lio', 'Keeper', INK, 1.5, None, INK_FACE)):
        for name, action in ANIMS:
            os.makedirs(os.path.join(ROOT, boss, name), exist_ok=True)
            for d, hd in DIRS.items():
                cells = frames('male', rank, action, hd, w)
                strip = Image.new('RGBA', (C * len(cells), C))
                for i, c in enumerate(cells):
                    raw = image(c)
                    eyes = eyes_of(raw)
                    im = shade(raw, ramp, gamma, face)
                    if held and name != 'attack':
                        held(im, d, i)
                    finish(im, eyes, d, i, 'doubt' if boss == 'lios-doubt' else 'ink')
                    strip.alpha_composite(im, (i * C, C - H))
                strip.save(os.path.join(ROOT, boss, name, f'{d}.png'))


if __name__ == '__main__':
    build()
