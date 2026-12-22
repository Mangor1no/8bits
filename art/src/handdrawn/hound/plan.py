"""The plan of the Gloomhound's animations, drawn before the hound is: its body as a few simple shapes, one over the other
from the first drawing (dim) to the last (bright), and the paths its parts travel, a dot for every drawing. Close dots are
slow, far ones fast; a good path is an arc, winds up the other way first and swings past its mark."""
from PIL import Image, ImageDraw

from lib.pen import curve
from lib.px import font

from . import back
from .drawing import tail_shown
from .fire import tail_line
from .poses import ACTIONS, ONE, poses
from .skeleton import between

Z, W, H, CX, GY = 5, 144, 96, 72, 84
PATHS = [('nose', (255, 120, 90), lambda p: p.f['head'](46, 34)), ('chest', (120, 215, 255), lambda p: p.chest_at),
         ('hips', (120, 245, 170), lambda p: p.hip_at), ('fore paw', (255, 210, 90), lambda p: p.joints['rf'][3]),
         ('hind paw', (225, 150, 255), lambda p: p.joints['rh'][3])]
TAIL = (110, 140, 255)                              # its tip: it comes late, so its path runs through the drawings' own places


def panel(action):
    ps = [p.solve() for p in poses(action)]
    n, loop, beats = len(ps), ACTIONS[action][3], ACTIONS[action][2]
    im = Image.new('RGB', (W * Z, H * Z), (28, 23, 34))
    d = ImageDraw.Draw(im, 'RGBA')

    def at(p):
        return (CX + p[0]) * Z, (GY - p[1]) * Z

    def path(line, dots, c):
        d.line([at(q) for q in line], fill=(*c, 255), width=3)
        for i, p in enumerate(dots):
            x, y = at(p)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=c)
            d.text((x + 7, y - 14), str(i), fill=c, font=font(11))

    def ball(c, r, line, fill):
        x, y = at(c)
        d.ellipse([x - r * Z, y - r * Z, x + r * Z, y + r * Z], outline=line, fill=fill, width=2)
    d.line([at((-CX, 0)), at((W - CX, 0))], fill=(90, 80, 100, 255), width=2)
    for i, p in enumerate(ps):
        k = (i + 1) / n
        line, fill = tuple(int(a + b * k) for a, b in ((90, 120), (80, 90), (150, 90), (60, 110))), (120, 110, 190, int(6 + 20 * k))
        head = p.f['head'](24, 36)
        for c, r in ((p.hip_at, 9), (p.chest_at, 11), (head, 9)):
            ball(c, r, line, fill)
        for bone in ([head, p.f['head'](46, 34)], [p.f['head'](30, 28), p.f['jaw'](42, 26)], p.joints['rf'], p.joints['rh'], tail_line(p)):
            d.line([at(q) for q in bone], fill=line, width=4)
        d.line([at(q) for q in (p.hip_at, p.chest_at, p.neck_at, head)], fill=(255, 255, 255, int(40 + 120 * k)), width=3)
    for _, c, of in PATHS:
        fine = [of(between(ps[i], ps[(i + 1) % n], s / 6)) for i in range(n if loop else n - 1) for s in range(6)]
        path(fine + [of(ps[0] if loop else ps[-1])], [of(p) for p in ps], c)
    tips = [tail_line(p)[-1][:2] for p in ps]
    path(curve(tips, loop) + tips[:loop], tips, TAIL)
    hit = ', the hit on %d' % (n // 2) if action in ('attack', 'howl') else ''
    d.text((8, 6), f'{action}: {n} drawings, {round(ONE * beats)} ms each{hit}', fill=(243, 237, 224), font=font(14))
    return im


def swing(d, action, x, y):
    """The tail from behind as it swings: the side view can't show how far it goes, nor that it stands still."""
    ps = [p.solve() for p in poses(action)]
    lines = [[(x + a * Z, y - u * Z) for a, u in tail_shown(back.VIEW, p, hang=45, arcs=back.SWING)] for p in ps]
    for i, line in enumerate(lines):
        k = (i + 1) / len(ps)
        d.line(line, fill=tuple(int(a + b * k) for a, b in ((90, 120), (80, 90), (150, 90))), width=4)
    tips = [line[-1] for line in lines]
    d.line(curve(tips) + tips[:1], fill=TAIL, width=3)
    for i, (a, b) in enumerate(tips):
        d.ellipse([a - 5, b - 5, a + 5, b + 5], fill=TAIL)
        d.text((a + 7, b - 14), str(i), fill=TAIL, font=font(11))
    d.text((x - 60, y - 200), f'{action}: the tail from behind', fill=(243, 237, 224), font=font(14))


def sheet(path, cols=2):
    cells = [panel(a) for a in ACTIONS]
    w, h = cells[0].size
    rows = -(-(len(cells) + 1) // cols)
    im = Image.new('RGB', (cols * (w + 6) - 6, rows * (h + 6) - 6), (60, 52, 70))
    for i, c in enumerate(cells):
        im.paste(c, (i % cols * (w + 6), i // cols * (h + 6)))
    d = ImageDraw.Draw(im)                          # what the colours are, in the last cell
    x, y = (len(cells) % cols) * (w + 6) + 24, (len(cells) // cols) * (h + 6) + 40
    for i, (name, c) in enumerate([q[:2] for q in PATHS] + [('tail', TAIL)]):
        d.ellipse([x, y + i * 34, x + 14, y + 14 + i * 34], fill=c)
        d.text((x + 26, y - 2 + i * 34), name, fill=c, font=font(16))
    swing(d, 'idle', x + 300, y + 240)
    swing(d, 'walk', x + 540, y + 240)
    im.save(path)
