"""The plan of the Codex Guardian's animations: its body as a few simple shapes, one over the other from the first drawing (dim) to the last (bright), and the paths its parts travel, a dot for every
drawing. Close dots are slow, far ones fast; a good path is an arc, winds up the other way first and swings past its mark."""
from PIL import Image, ImageDraw

from lib.pen import curve
from lib.px import font

from .drawing import BODY, LEAFWIDE, TALL
from .poses import ACTIONS, FPS, poses
from .views import VIEWS

Z, W, H, CX, GY, SIDE = 4, 176, 156, 82, 128, VIEWS['side']
PATHS = [('the hand it bids with', (255, 214, 120), lambda p: p.arm(1)[2]), ('its left hand', (255, 150, 90), lambda p: p.arm(-1)[2]), ('its head', (190, 150, 255), lambda p: p.head()(2, 0, 0)),
         ('its breast', (120, 200, 255), lambda p: p.chest()(9, 0, 12)), ('its hem', (120, 245, 170), lambda p: p.ground()(p.at[0] * .5 + p.sway[0], p.at[1] * .5 + p.sway[1], 0))]


def panel(action):
    ps, (_, n, beats, loop, _) = poses(action), ACTIONS[action]
    im = Image.new('RGB', (W * Z, H * Z), (34, 26, 38))
    d = ImageDraw.Draw(im, 'RGBA')

    def at(p):
        return (CX + p[0]) * Z, (GY - p[1]) * Z
    d.line([at((-CX, 0)), at((W - CX, 0))], fill=(100, 80, 96, 255), width=2)
    for i, p in enumerate(ps):
        k = (i + 1) / n
        line = tuple(int(a + b * k) for a, b in ((90, 100), (80, 90), (120, 110)))

        def seen(*q):
            return at(SIDE.at(*q))
        c, h, m, g = p.chest(), p.hips(), p.head(), p.ground()
        foot = p.at[0] * .5 + p.sway[0]
        if h.o[2] > 4:
            d.polygon([seen(*h(9, 0, 0)), seen(*g(foot + 20, 0, 0)), seen(*g(foot - 20, 0, 0)), seen(*h(-8, 0, 0))], outline=line, fill=(110, 90, 190, int(6 + 18 * k)))
            d.polygon([seen(*c(f, 0, t)) for t, f, _, _ in BODY] + [seen(*c(-b, 0, t)) for t, _, b, _ in BODY[::-1]], outline=line, fill=(110, 90, 190, int(6 + 18 * k)))
        d.polygon([seen(*m(f, 0, z)) for f, z in ((-5, TALL), (-5, -TALL), (LEAFWIDE * .5, -TALL), (LEAFWIDE * .5, TALL))], outline=line, fill=(200, 190, 230, int(8 + 26 * k)))
        for side in (-1, 1):
            if h.o[2] > 4 or p.holds:
                d.line([seen(*q) for q in p.arm(side)], fill=line, width=7)
    for _, c, of in PATHS:
        dots = [SIDE.at(*of(p)) for p in ps]
        if len(dots) > 2:
            d.line([at(q) for q in curve([(*q, False) for q in dots], closed=loop)], fill=(*c, 255), width=3)
        for i, q in enumerate(dots):
            x, y = at(q)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=c)
            d.text((x + 7, y - 14), str(i), fill=c, font=font(11))
    d.text((8, 6), f'{action}: {n} drawings, {round(1000 / FPS * beats)} ms each', fill=(243, 237, 224), font=font(14))
    return im


def sheet(path, cols=5):
    cells = [panel(a) for a in ACTIONS]
    w, h = cells[0].size
    im = Image.new('RGB', (cols * (w + 6) - 6, -(-(len(cells) + 1) // cols) * (h + 6) - 6), (66, 52, 62))
    for i, c in enumerate(cells):
        im.paste(c, (i % cols * (w + 6), i // cols * (h + 6)))
    d = ImageDraw.Draw(im)                          # what the colours are, in the last cell
    x, y = (len(cells) % cols) * (w + 6) + 24, (len(cells) // cols) * (h + 6) + 40
    for i, (name, c, _) in enumerate(PATHS):
        d.ellipse([x, y + i * 34, x + 14, y + 14 + i * 34], fill=c)
        d.text((x + 26, y - 2 + i * 34), name, fill=c, font=font(16))
    im.save(path)
