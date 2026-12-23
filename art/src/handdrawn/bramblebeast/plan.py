"""The plan of the Bramblebeast's animations: his body as a few simple shapes, one over the other from the first drawing (dim) to the
last (bright), and the paths his parts travel, a dot for every drawing. Close dots are slow, far ones fast; a good path is an arc,
winds up the other way first and swings past its mark."""
from PIL import Image, ImageDraw

from lib.pen import curve
from lib.px import font

from .drawing import CREST, HEAD, ROWS, TUSK, arch, jaw_frame
from .poses import ACTIONS, FPS, poses
from .views import VIEWS

Z, W, H, CX, GY, SIDE = 4, 170, 150, 85, 118, VIEWS['side']


def cane(p):
    """The tip of the longest free bramble, as the side view shows it."""
    return arch(SIDE, p, max(CREST, key=lambda c: c[5]))[0][-1]


def at_side(of):
    return lambda p: SIDE.at(*of(p))


PATHS = [('snout', (255, 120, 90), at_side(lambda p: p.skull()(-HEAD[0][0], 0, 0))), ('right tusk', (255, 240, 190), at_side(lambda p: jaw_frame(p)(TUSK[-1][0], TUSK[-1][1], TUSK[-1][2]))),
         ('a bramble\'s tip', (150, 170, 255), cane), ('the tail', (255, 150, 180), at_side(lambda p: p.back(-37, 0, 40 + p.tail))),
         ('right forefoot', (120, 245, 170), at_side(lambda p: p.leg('rf')[3])), ('right hind foot', (225, 150, 255), at_side(lambda p: p.leg('rh')[3]))]


def panel(action):
    ps, (_, n, beats, loop, _) = poses(action), ACTIONS[action]
    im = Image.new('RGB', (W * Z, H * Z), (28, 23, 34))
    d = ImageDraw.Draw(im, 'RGBA')

    def at(p):
        return (CX + p[0]) * Z, (GY - p[1]) * Z
    d.line([at((-CX, 0)), at((W - CX, 0))], fill=(90, 80, 100, 255), width=2)
    for i, p in enumerate(ps):
        k = (i + 1) / n
        line = tuple(int(a + b * k) for a, b in ((90, 120), (80, 90), (150, 90)))

        def seen(*q):
            return at(SIDE.at(*q))
        d.polygon([seen(*p.back(-t, 0, top)) for t, top, _, _ in ROWS] + [seen(*p.back(-t, 0, low)) for t, _, low, _ in ROWS[::-1]],
                  outline=line, fill=(150, 100, 80, int(6 + 20 * k)))
        f = p.skull()
        d.polygon([seen(*f(-t, 0, up)) for t, up, _, _ in HEAD] + [seen(*f(-t, 0, -down)) for t, _, down, _ in HEAD[::-1]], outline=line)
        for s in ('rf', 'lf', 'rh', 'lh'):
            d.line([seen(*q) for q in p.leg(s)], fill=line, width=4)
    for _, c, of in PATHS:
        dots = [of(p) for p in ps]
        if len(dots) > 2:
            d.line([at(q) for q in curve([(*q, False) for q in dots], closed=loop)], fill=(*c, 255), width=3)
        for i, q in enumerate(dots):
            x, y = at(q)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=c)
            d.text((x + 7, y - 14), str(i), fill=c, font=font(11))
    hit = f', the hit on {n // 2}' if action in ('gore', 'quills', 'wallow') else ''
    d.text((8, 6), f'{action}: {n} drawings, {round(1000 / FPS * beats)} ms each{hit}', fill=(243, 237, 224), font=font(14))
    return im


def sheet(path, cols=5):
    cells = [panel(a) for a in ACTIONS]
    w, h = cells[0].size
    im = Image.new('RGB', (cols * (w + 6) - 6, -(-(len(cells) + 1) // cols) * (h + 6) - 6), (60, 52, 70))
    for i, c in enumerate(cells):
        im.paste(c, (i % cols * (w + 6), i // cols * (h + 6)))
    d = ImageDraw.Draw(im)                          # what the colours are, in the last cell
    x, y = (len(cells) % cols) * (w + 6) + 24, (len(cells) // cols) * (h + 6) + 40
    for i, (name, c, _) in enumerate(PATHS):
        d.ellipse([x, y + i * 34, x + 14, y + 14 + i * 34], fill=c)
        d.text((x + 26, y - 2 + i * 34), name, fill=c, font=font(16))
    im.save(path)
