"""The plan of the Thornmother's animations: her body as a few simple shapes, one over the other from the first drawing (dim) to
the last (bright), and the paths her parts travel, a dot for every drawing. Close dots are slow, far ones fast; a good path is an
arc, winds up the other way first and swings past its mark."""
from PIL import Image, ImageDraw

from lib.pen import curve
from lib.px import font

from .drawing import CANES, STEPS, cane_line
from .poses import ACTIONS, FPS, poses
from .views import VIEWS

Z, W, H, CX, GY, SIDE = 4, 188, 172, 94, 144, VIEWS['side']
PATHS = [('head', (255, 120, 90), lambda p: SIDE.at(*p.head())), ('right hand', (255, 210, 90), lambda p: SIDE.at(*p.hand(1))),
         ('left hand', (120, 215, 255), lambda p: SIDE.at(*p.hand(-1))), ('the light', (120, 245, 170), lambda p: SIDE.at(*p.light())),
         ('a thorn cane (late)', (225, 150, 255), lambda p: cane_line(SIDE, p, CANES[6])[0][STEPS]),
         ('the whip', (150, 170, 255), lambda p: SIDE.at(*p.whip[-1]) if p.whip else None)]


def panel(action):
    ps, (_, n, beats, loop, _) = poses(action), ACTIONS[action]
    im = Image.new('RGB', (W * Z, H * Z), (28, 23, 34))
    d = ImageDraw.Draw(im, 'RGBA')

    def at(p):
        return (CX + p[0]) * Z, (GY - p[1]) * Z
    d.line([at((-CX, 0)), at((W - CX, 0))], fill=(90, 80, 100, 255), width=2)
    d.polygon([at(q) for q in ((-44, 0), (-12, 14), (-7, 40), (7, 40), (12, 14), (44, 0), (0, -16))], outline=(110, 90, 130), fill=(60, 50, 74, 255))
    for i, p in enumerate(ps):
        k = (i + 1) / n
        line = tuple(int(a + b * k) for a, b in ((90, 120), (80, 90), (150, 90)))
        x, y = at(SIDE.at(*p.head()))
        d.ellipse([x - 12 * Z, y - 14 * Z, x + 12 * Z, y + 14 * Z], outline=line, fill=(120, 110, 190, int(6 + 20 * k)), width=2)
        d.line([at(SIDE.at(*p.body(0, 0, z))) for z in range(38, 72, 4)], fill=(255, 255, 255, int(40 + 120 * k)), width=3)
        for s in (-1, 1):
            d.line([at(SIDE.at(*q)) for q in p.arm(s)], fill=line, width=4)
        for c in (CANES[0], CANES[6]):
            d.line([at(q) for q in cane_line(SIDE, p, c)[0]], fill=line, width=2)
        if p.whip:
            d.line([at(q) for q in curve([(*SIDE.at(*q), False) for q in (p.hand(1), *p.whip)], closed=False)], fill=(150, 170, 255, int(60 + 160 * k)), width=4)
    for _, c, of in PATHS:
        dots = [(i, of(p)) for i, p in enumerate(ps) if of(p)]
        if len(dots) > 2:
            d.line([at(q) for q in curve([(*q, False) for _, q in dots], closed=loop)], fill=(*c, 255), width=3)
        for i, q in dots:
            x, y = at(q)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=c)
            d.text((x + 7, y - 14), str(i), fill=c, font=font(11))
    hit = f', the hit on {n // 2}' if action in ('lash', 'slam', 'weep') else ''
    d.text((8, 6), f'{action}: {n} drawings, {round(1000 / FPS * beats)} ms each{hit}', fill=(243, 237, 224), font=font(14))
    return im


def sheet(path, cols=3):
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
