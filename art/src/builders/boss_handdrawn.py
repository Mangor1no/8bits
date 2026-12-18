"""Bosses built on hand-drawn sprites (chosen 2026-12-18 over code-drawn ones): an artist's drawing and animation,
enlarged and reworked into the boss.

A source sheet (a CraftPix animal from the "hunt animals" pack, the art-style bar) is recoloured into the boss's
ramps the way the shadow creatures are (craftpix_shadows.palette: every source colour placed by its brightness, a
few materials on ramps of their own), its eyes found and made embers, then doubled with scale2x (EPX: the
artist's edges stay crisp) and the doubled outline thinned back to one pixel, so the boss keeps the cast's line
weight. Then the boss's own pieces go on at full resolution: a collar and bell, a mane, brambles, tusks.

The raw packs are git-ignored (art/vendor/craftpix): without them the bosses keep the sheets already built.
"""
import math
import os

from PIL import Image

from builders import craftpix_shadows as CS

HUNT = CS.HUNT
DIR8 = CS.DIR8
SRC_ROW = CS.SRC_ROW
FACING = {'right': 1, 'left': -1, 'down': 0, 'up': 0}
OUT = (0x2B, 0x22, 0x30)
HAND = {}


def hx(*cols):
    return CS.hx(*cols)


def _lum(c):
    return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]


# ---------------------------------------------------------------------------
# enlarging: scale2x, then the outline back to one pixel
# ---------------------------------------------------------------------------
def epx(im):
    W, H = im.size
    s = im.load()
    o = Image.new('RGBA', (W * 2, H * 2))
    d = o.load()
    g = lambda x, y: s[x, y] if 0 <= x < W and 0 <= y < H else (0, 0, 0, 0)  # noqa: E731
    for y in range(H):
        for x in range(W):
            P = g(x, y)
            A, B, C, D = g(x, y - 1), g(x + 1, y), g(x - 1, y), g(x, y + 1)
            d[2 * x, 2 * y] = A if (C == A and C != D and A != B) else P
            d[2 * x + 1, 2 * y] = B if (A == B and A != C and B != D) else P
            d[2 * x, 2 * y + 1] = C if (D == C and D != B and C != A) else P
            d[2 * x + 1, 2 * y + 1] = D if (B == D and B != A and D != C) else P
    return o


def thin(im, dark=72):
    """The doubled outline back to one pixel: a dark pixel lying just inside a dark edge pixel of the same colour
    takes the colour of its lighter neighbour. Lines inside the drawing (two dark pixels wide after doubling)
    lose their lower-right half the same way."""
    px = im.load()
    W, H = im.size
    inside = lambda x, y: 0 <= x < W and 0 <= y < H and px[x, y][3] > 0     # noqa: E731
    N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
    edge = {(x, y) for y in range(H) for x in range(W) if inside(x, y) and any(not inside(x + a, y + b) for a, b in N4)}
    change = {}
    for y in range(H):
        for x in range(W):
            if not inside(x, y) or (x, y) in edge or _lum(px[x, y]) > dark:
                continue
            c = px[x, y]
            twin = [q for q in ((x - 1, y), (x, y - 1), (x + 1, y), (x, y + 1)) if q in edge and px[q] == c]
            if not twin:
                twin = [q for q in ((x - 1, y), (x, y - 1)) if inside(*q) and px[q] == c and q not in change]
                if not twin:
                    continue
            lit = [px[x + a, y + b] for a, b in N4 if inside(x + a, y + b) and _lum(px[x + a, y + b]) > dark]
            if lit:
                change[(x, y)] = lit[0]
    for q, c in change.items():
        px[q] = c
    return im


# ---------------------------------------------------------------------------
# painting on the enlarged frame
# ---------------------------------------------------------------------------
def _line(a, b):
    (x0, y0), (x1, y1) = a, b
    n = int(math.ceil(max(abs(x1 - x0), abs(y1 - y0), 1)))
    r = lambda v: int(math.floor(v + 0.5))                     # noqa: E731  (round() goes to even on .5)
    return [(r(x0 + (x1 - x0) * i / n), r(y0 + (y1 - y0) * i / n)) for i in range(n + 1)]


def band(im, pts, w, ramp, only_inside=True):
    """A band (a collar) w px thick along pts: lit along its upper edge, dark along its lower, outlined at both."""
    px = im.load()
    W, H = im.size
    path = []
    for a, b in zip(pts, pts[1:]):
        path += _line(a, b)
    cells = {}
    for (x, y) in path:
        for k in range(-1, w + 1):
            q = (x, y + k)
            if 0 <= q[0] < W and 0 <= q[1] < H and (px[q][3] or not only_inside):
                v = -1 if k == -1 else w if k == w else k
                if q not in cells or abs(v - (w - 1) / 2) < abs(cells[q] - (w - 1) / 2):
                    cells[q] = v
    for q, v in cells.items():
        px[q] = (OUT if v < 0 or v >= w else ramp[min(len(ramp) - 1, v)]) + (255,)
    return cells


def blob(im, cx, cy, r, ramp, out=OUT):
    """A small round thing (a bell, a stud): outlined, lit at its upper left, a glint."""
    px = im.load()
    W, H = im.size
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if not (0 <= x < W and 0 <= y < H):
                continue
            if d <= r:
                v = (x - cx) * 0.6 + (y - cy) * 0.8
                px[x, y] = ramp[0 if v < -r * 0.4 else 1 if v < r * 0.3 else 2] + (255,)
            elif d <= r + 1:
                px[x, y] = out + (255,)
    px[int(cx - r * 0.4), int(cy - r * 0.4)] = (255, 255, 236, 255)


def ember_eye(im, pts, s, brow=True):
    """The eye (enlarged source pixels) made a narrow glowing ember under a scowling dark lid: the top row of the
    eye glows, the rest goes dark."""
    px = im.load()
    if not pts:
        return
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    for (x, y) in pts:
        px[x, y] = OUT + (255,)
    my = (y0 + y1) // 2 + 1
    row = list(range(x0, x1 + 1))
    for j, x in enumerate(row):
        inner = (j == len(row) - 1) if s < 0 else (j == 0) if s > 0 else False
        px[x, my] = ((255, 236, 170) if j == (0 if s >= 0 else len(row) - 1) else (255, 150, 60)) + (255,)
    if brow:
        for j, x in enumerate(range(x0 - 1, x1 + 2)):
            y = y0 - 1 - ((j if s > 0 else (x1 - x0 + 2 - j)) // 3 if s else 0)
            if 0 <= x < im.width and 0 <= y < im.height and px[x, y][3]:
                px[x, y] = OUT + (255,)


def spikes(im, xs_range, ramp, every=4, h=(2, 4), seed=0):
    """A mane of spikes up from the top edge of the drawing between xs_range (fur or thorns)."""
    px = im.load()
    W, H = im.size
    tops = {}
    for x in range(max(0, xs_range[0]), min(W, xs_range[1])):
        for y in range(H):
            if px[x, y][3]:
                tops[x] = y
                break
    for x, y in tops.items():
        for k in range(1, 4):                                   # darken the top of the back: the mane itself
            if y + k < H and px[x, y + k][3]:
                px[x, y + k] = ramp[min(len(ramp) - 1, k - 1)] + (255,)
    for j, x in enumerate(sorted(tops)):
        if j % every:
            continue
        hh = h[0] + (CS._lum((x * 37 % 255, seed, 0)) % (h[1] - h[0] + 1) if h[1] > h[0] else 0)
        y = tops[x]
        for k in range(1, int(hh) + 1):
            for dx in (0, 1) if k < hh else (0,):
                q = (x + dx, y - k)
                if 0 <= q[0] < W and 0 <= q[1] < H:
                    px[q] = ramp[1] + (255,)
        for k in range(1, int(hh) + 2):                          # its outline
            for q in ((x - 1, y - k + 1), (x + 2, y - k + 1), (x, y - hh - 1)):
                if 0 <= q[0] < W and 0 <= q[1] < H and not px[q][3]:
                    px[q] = OUT + (255,)


# ---------------------------------------------------------------------------
# a boss from a CraftPix animal
# ---------------------------------------------------------------------------
def _pad(f, n):
    im = Image.new('RGBA', (n, n))
    im.alpha_composite(f, ((n - f.width) // 2, n - f.height))
    return im


def _facing_row(by, row):
    """The sheet's row that really faces `row`: the pack's left and right rows are swapped in some sheets."""
    if row not in ('left', 'right'):
        return row
    f = by['right'][0]
    bb = f.getbbox()
    eyes = CS.find_eyes(f, 0, 4)
    if not bb or not eyes:
        return row
    faces_right = sum(q[0] for q in eyes) / len(eyes) > (bb[0] + bb[2]) / 2
    return row if faces_right else ('left' if row == 'right' else 'right')


def _warp(im, cx, k_far, k_near, far_side=1):
    """Turn a figure a little: the columns on its far side of cx squeezed (k_far), the near side stretched."""
    W, H = im.size
    s = im.load()
    out = Image.new('RGBA', im.size)
    d = out.load()
    for X in range(W):
        off = X - cx
        x = cx + off / (k_far if off * far_side >= 0 else k_near)
        xi = int(round(x))
        if 0 <= xi < W:
            for y in range(H):
                d[X, y] = s[xi, y]
    return out


def _turn_layers(body, head, head_shift=2):
    """A three-quarter view (turned to the right) of a figure drawn in a body and a head layer: the body's far side
    tucked in, the head turned further and moved over, so the face looks the way it turns."""
    out = Image.new('RGBA', body.size)
    bb = body.getbbox()
    if bb:
        out.alpha_composite(_warp(body, (bb[0] + bb[2]) // 2, 0.78, 1.08))
    hb = head.getbbox()
    if hb:
        out.alpha_composite(_warp(head, (hb[0] + hb[2]) // 2, 0.72, 1.06), (head_shift, 0))
    return out


def _squeeze(im, k):
    bb = im.getbbox()
    if not bb:
        return im
    c = im.crop(bb)
    w = c.width
    nw = max(1, round(w * k))
    out = Image.new('RGBA', (nw, c.height))
    s, d = c.load(), out.load()
    for X in range(nw):
        x = min(w - 1, int(X / k))
        for y in range(c.height):
            d[X, y] = s[x, y]
    return out


def _cols(im, lo, hi):
    bb = im.getbbox()
    out = Image.new('RGBA', im.size)
    if bb:
        w = bb[2] - bb[0]
        out.alpha_composite(im.crop((bb[0] + int(w * lo), 0, bb[0] + int(w * hi), im.height)), (bb[0] + int(w * lo), 0))
    return out


def _animal34(front, side, toward=True):
    """A four-legged animal turned three-quarters to the right from its front (or back) view and its side view:
    toward us the rear of its side runs back up and left behind its front; away, the front of its side runs off up
    and right beyond its back."""
    W, H = front.size
    out = Image.new('RGBA', (W, H))
    fb = front.getbbox()
    if not fb:
        return out
    fc = front.crop(fb)
    base = fb[3]
    cx = W // 2
    if toward:
        sq = _squeeze(_cols(side, 0.0, 0.62), 0.62)
        out.alpha_composite(sq, (cx - sq.width + 4, base - sq.height - 3))
        out.alpha_composite(fc, (cx - fc.width // 2 + 5, base - fc.height))
    else:
        sq = _squeeze(_cols(side, 0.38, 1.0), 0.62)
        out.alpha_composite(sq, (cx - 2, base - sq.height - 3))
        out.alpha_composite(fc, (cx - fc.width // 2 - 4, base - fc.height))
    return out


def _mirror(fs):
    return [f.transpose(Image.FLIP_LEFT_RIGHT) for f in fs]


def _with_diagonals(rows, layers=None):
    """Add the three-quarter rows dr, dl, ur, ul to a source's four rows (layers: the body and head rows apart)."""
    if layers:
        body, head = layers
        dr = [_turn_layers(b, h) for b, h in zip(body['down'], head['down'])]
        ur = [_turn_layers(b, h) for b, h in zip(body['up'], head['up'])]
    else:
        dr = [_animal34(f, s_, True) for f, s_ in zip(rows['down'], rows['right'])]
        ur = [_animal34(f, s_, False) for f, s_ in zip(rows['up'], rows['right'])]
    rows = dict(rows)
    rows.update(dr=dr, dl=_mirror(dr), ur=ur, ul=_mirror(ur))
    return rows


def _hunt_loader(kind):
    def load(stem):
        path = os.path.join(HUNT, kind.split('-')[0], f'{stem}.png')
        rows = {d: [_pad(f, 48) for f in fs] for d, fs in CS._load(path, 32).items()}
        rows['right'] = rows[_facing_row(rows, 'right')]          # the pack swaps left and right in some sheets
        return _with_diagonals(rows)
    return load


def _parts_loader(folder, prefix, parts=('body', 'head'), cell=64):
    """A CraftPix character drawn in layers (body, head, weapon...): the layers wanted, stacked, per frame."""
    def cut(sheet):
        n = sheet.width // cell
        return {d: [sheet.crop((i * cell, r * cell, (i + 1) * cell, (r + 1) * cell)) for i in range(n)] for d, r in CS.ROWS.items()}

    def load(stem):
        sheet, layers = None, {}
        for part in parts:
            path = os.path.join(CS.VENDOR, folder, f'{prefix}_{stem}_{part}.png')
            if not os.path.exists(path):
                continue
            im = Image.open(path).convert('RGBA')
            layers[part] = im
            if sheet is None:
                sheet = im.copy()
            else:
                sheet.alpha_composite(im)
        body = cut(layers['body'])
        head = cut(layers['head']) if 'head' in layers else {d: [Image.new('RGBA', f.size) for f in fs] for d, fs in body.items()}
        return _with_diagonals(cut(sheet), (body, head))
    return load


def _from_animal(kind, spec, anims, deco, canvas, load=None, eyes_fn=None, scale=2):
    """spec: {boss anim: (source stem, [frame indices])}, '_lunge': anims made lunges. deco(im, anim, d, i, eyes, s)
    paints the boss's own pieces on each enlarged frame."""
    load = load or _hunt_loader(kind)
    src = {}
    for a, v in spec.items():
        if a.startswith('_'):
            continue
        stem = v[0]
        if stem not in src:
            src[stem] = load(stem)
    cols = set()
    for by in src.values():
        for fs in by.values():
            for f in fs:
                cols |= {c[:3] for c in f.getdata() if c[3] == 255}
    pal = CS.palette(kind, sorted(cols))
    W, H, ox, oy = canvas
    base = src[spec['idle'][0]]['down']
    foot = max(f.getbbox()[3] for f in base if f.getbbox()) * scale
    fr = {}
    for a, n, ms in anims:
        stem, idx = spec[a]
        fr[a] = {}
        for d in DIR8:
            row = {'down-right': 'dr', 'down-left': 'dl', 'up-right': 'ur', 'up-left': 'ul'}.get(d, SRC_ROW[d])
            frames = src[stem][row if (eyes_fn or row in ('dr', 'dl', 'ur', 'ul')) else _facing_row(src[stem], row)]
            seq = [frames[j % len(frames)] for j in idx]
            if a in spec.get('_lunge', ()):
                seq = CS._lunge(seq, {'dr': 'down', 'dl': 'down', 'ur': 'up', 'ul': 'up'}.get(row, row))
            out = []
            deco_row = {'dr': 'down', 'dl': 'down', 'ur': 'up', 'ul': 'up'}.get(row, row)
            for i, f in enumerate(seq[:n]):
                s = FACING[deco_row]
                eyes = [] if deco_row == 'up' else (eyes_fn or (lambda f, s: CS.find_eyes(f, s, 4)))(f, s)
                g = f.copy()
                px = g.load()
                for y in range(g.height):
                    for x in range(g.width):
                        c = px[x, y]
                        if c[3]:
                            px[x, y] = (*pal.get(c[:3], c[:3]), c[3])
                big = thin(epx(g))
                if scale == 4:
                    big = thin(epx(big))
                e2 = [(scale * x + a_, scale * y + b_) for x, y in eyes for a_ in range(scale) for b_ in range(scale)]
                deco(big, a, deco_row, i, e2, s)
                if row == 'right' or row == 'left' or row == 'down':
                    pass
                im = Image.new('RGBA', (W, H))
                im.alpha_composite(big, (ox - big.width // 2, oy - foot))
                out.append(im)
            fr[a][d] = out
    return fr, canvas, anims


# ---- the Gloomhound Alpha: the fox, grown into a great shadow wolf with a red collar and a gold bell
CS.KINDS['Fox-gloomhound'] = dict(gamma=1.0,
                                  ramp=hx('#1E1838', '#2E265A', '#43397E', '#5A50A0', '#766EBE', '#9A94D8', '#C0BAEE'),
                                  mats=[(CS.WHITE, hx('#B8A890', '#DCCCB0', '#F4E6CC', '#FFF6E4')),
                                        (CS.NAVY, hx('#0C0A18', '#16122A', '#211B3C'))])
COLLAR = hx('#F05A48', '#C83A32', '#8E2626')
GOLD = hx('#FFE48A', '#F0B040', '#B87A24')
MANE = hx('#1C1630', '#28203F', '#342A50')


def _hound_deco(im, a, row, i, eyes, s):
    bb = im.getbbox()
    if not bb:
        return
    if eyes:
        if s:
            ember_eye(im, eyes, s)
        else:
            mid = sum(q[0] for q in eyes) / len(eyes)
            ember_eye(im, [q for q in eyes if q[0] < mid], -1)
            ember_eye(im, [q for q in eyes if q[0] >= mid], 1)
    if row in ('right', 'left') and eyes:
        ex = sum(q[0] for q in eyes) / len(eyes)
        ey = sum(q[1] for q in eyes) / len(eyes)
        a0 = (ex - s * 9, ey + 3)
        a1 = (ex - s * 6, ey + 13)
        band(im, [a0, ((a0[0] + a1[0]) / 2 - s, (a0[1] + a1[1]) / 2), a1], 3, COLLAR)
        blob(im, a1[0] + s * 1, a1[1] + 5, 2.2, GOLD)
    elif row == 'down' and eyes:
        xs = [q[0] for q in eyes]
        ey = sum(q[1] for q in eyes) / len(eyes)
        cx = (min(xs) + max(xs)) / 2
        y = ey + 13
        band(im, [(cx - 11, y - 2), (cx - 5, y + 1), (cx + 5, y + 1), (cx + 11, y - 2)], 3, COLLAR)
        blob(im, cx, y + 6, 2.4, GOLD)
    elif row == 'up':
        cx = (bb[0] + bb[2]) / 2
        y = bb[1] + 22
        band(im, [(cx - 10, y), (cx, y + 2), (cx + 10, y)], 3, COLLAR)


def gloomhound():
    spec = {'idle': ('Fox_Idle', [0, 0, 1, 1, 2, 2, 3, 3]), 'run': ('Fox_Run', [0, 1, 2, 3, 4, 5]),
            'howl': ('Fox_Idle', [0, 1, 2, 3, 3, 2]), 'attack': ('Fox_Run', [3, 4, 5, 0, 1, 2, 3, 4]), '_lunge': ('attack',)}
    anims = [('idle', 8, 120), ('run', 6, 90), ('howl', 6, 110), ('attack', 8, 70)]
    return _from_animal('Fox-gloomhound', spec, anims, _hound_deco, (112, 112, 56, 104))


HAND['gloomhound'] = gloomhound


def available(boss):
    return boss in HAND and os.path.isdir(CS.VENDOR)


def frames(boss):
    return HAND[boss]()


# ---- the Bramblebeast: the boar, grown huge, brambles wound round it and a ridge of thorns down its back
CS.KINDS['Boar-bramblebeast'] = dict(gamma=1.0,
                                     ramp=hx('#2A1A28', '#48293E', '#683E58', '#885672', '#A8708C', '#C690A8', '#E2B4C6'),
                                     mats=[(CS.NAVY, hx('#14200E', '#22361A', '#345026', '#4A6E32', '#66903E')),
                                           (CS.WHITE, hx('#B8A888', '#DCCFAE', '#F4EAD0', '#FFF8EA'))])
THORN = hx('#2E4A1E', '#46702C', '#66963C')
VINE = hx('#7EB04A', '#5A8C36', '#3E6626')


def _boar_deco(im, a, row, i, eyes, s):
    bb = im.getbbox()
    if not bb:
        return
    if eyes:
        if s:
            ember_eye(im, eyes, s)
        else:
            mid = sum(q[0] for q in eyes) / len(eyes)
            ember_eye(im, [q for q in eyes if q[0] < mid], -1)
            ember_eye(im, [q for q in eyes if q[0] >= mid], 1)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    if row in ('right', 'left'):
        for f in (0.32, 0.55):                                  # brambles wound round its body
            x = bb[0] + w * (f if s > 0 else 1 - f)
            band(im, [(x - 3, bb[1] + h * 0.15), (x + 1, bb[1] + h * 0.45), (x - 2, bb[1] + h * 0.75)], 2, VINE)
            for k in (0.25, 0.5, 0.7):
                q = (round(x - 3 + 4 * k), round(bb[1] + h * k))
                if 0 <= q[0] + 2 < im.width and 0 <= q[1] < im.height:
                    im.putpixel((q[0] + 2, q[1]), THORN[2] + (255,))
    elif row in ('down', 'up'):
        band(im, [(bb[0] + 2, bb[1] + h * 0.74), (bb[0] + w / 2, bb[1] + h * 0.8), (bb[2] - 3, bb[1] + h * 0.74)], 2, VINE)


def bramblebeast():
    spec = {'idle': ('Boar_Idle', [0, 1, 2, 3, 2, 1]), 'run': ('Boar_Run', [0, 1, 2, 3, 4, 0]),
            'gore': ('Boar_Attack', [0, 0, 1, 1, 2, 3, 4, 4, 0])}
    anims = [('idle', 6, 130), ('run', 6, 85), ('gore', 9, 80)]
    return _from_animal('Boar-bramblebeast', spec, anims, _boar_deco, (112, 112, 56, 104))


HAND['bramblebeast'] = bramblebeast



# ---------------------------------------------------------------------------
# giants from the CraftPix orcs (their body and head layers, no weapons)
# ---------------------------------------------------------------------------
def colour_eyes(pred, top_k=0.5, maxn=4):
    """Eyes drawn in a colour of their own (the orcs' and vampires' red or yellow dots): small clusters of it in
    the upper part of the figure, the highest two (one in a side view)."""
    def find(f, s):
        bb = f.getbbox()
        if not bb:
            return []
        px = f.load()
        W, H = f.size
        top = bb[1] + (bb[3] - bb[1]) * top_k
        ok = lambda x, y: 0 <= x < W and 0 <= y < H and px[x, y][3] == 255 and pred(*CS._hsv(px[x, y]))  # noqa: E731
        seen, found = set(), []
        for y in range(bb[1], int(top) + 1):
            for x in range(bb[0], bb[2]):
                if (x, y) in seen or not ok(x, y):
                    continue
                comp, todo = [], [(x, y)]
                seen.add((x, y))
                while todo:
                    q = todo.pop()
                    comp.append(q)
                    for a in (-1, 0, 1):
                        for b in (-1, 0, 1):
                            r = (q[0] + a, q[1] + b)
                            if r not in seen and ok(*r):
                                seen.add(r)
                                todo.append(r)
                if len(comp) <= maxn:
                    found.append((sum(q[1] for q in comp) / len(comp), comp))
        found.sort(key=lambda e: e[0])
        res = []
        for _, comp in found[:1 if s else 2]:
            res += comp
        return res
    return find


RED_EYE = lambda h, s, v: (h < 0.05 or h > 0.95) and s > 0.55 and v > 0.6        # noqa: E731
GREEN = lambda h, s, v: 0.15 < h < 0.45 and s > 0.25                              # noqa: E731
TEAL = lambda h, s, v: 0.42 < h < 0.6 and s > 0.2                                  # noqa: E731
WARM = lambda h, s, v: (h < 0.12 or h > 0.9) and s > 0.3                           # noqa: E731
PALE = lambda h, s, v: s < 0.25 and v > 0.7                                        # noqa: E731


def cap(im, cx, top, w, ramp, tip_side=1, snow=None):
    """A drooping knitted nightcap over the top of a head: a dome w px wide, its tip hanging down one side,
    knitted rows, a rolled brim."""
    px = im.load()
    W, H = im.size
    cells = {}
    for y in range(top - 2, top + 7):
        for x in range(cx - w // 2 - 1, cx + w // 2 + 2):
            u, v = (x - cx) / (w / 2 + 0.5), (y - (top + 6)) / 8.0
            if u * u + v * v <= 1.0 and y <= top + 6:
                cells[(x, y)] = 1 if y <= top + 1 else 2 if (y - top) % 2 else 1
    for k in range(9):                                      # the tip, flopping over to one side
        x = cx + tip_side * (w // 2 - 2 + k // 2 + (k > 5))
        y = top - 1 + k
        for d in range(max(1, 3 - k // 3)):
            cells[(x + tip_side * d, y)] = 2
    for x in range(cx - w // 2 - 1, cx + w // 2 + 2):     # the brim
        for y in (top + 6, top + 7):
            cells[(x, y)] = 0 if (x + y) % 2 else 1
    edge = {(x + a, y + b) for (x, y) in cells for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))} - set(cells)
    for q in edge:
        if 0 <= q[0] < W and 0 <= q[1] < H and not (px[q][3] and _lum(px[q]) < 60):
            px[q] = OUT + (255,)
    for q, k in cells.items():
        if 0 <= q[0] < W and 0 <= q[1] < H:
            px[q] = ramp[k] + (255,)
    if snow:
        for x in range(cx - 4, cx + 3):
            if 0 <= x < W and 0 <= top - 2 < H:
                px[x, top - 2] = snow[0] + (255,)
                px[x, top - 1] = snow[1] + (255,)


def heap(im, cx, cy, w, h, ramp):
    """A heap of snow: a white mound outlined, lit on top, lumpy along its lower edge."""
    px = im.load()
    W, H = im.size
    cells = {}
    for y in range(int(cy - h), int(cy + h) + 1):
        for x in range(int(cx - w), int(cx + w) + 1):
            u, v = (x - cx) / w, (y - cy) / h
            if u * u + v * v <= 1 and (y < cy + h * 0.4 or (x // 2) % 2):
                cells[(x, y)] = 0 if v < -0.3 else 1 if v < 0.3 else 2
    edge = {(x + a, y + b) for (x, y) in cells for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))} - set(cells)
    for q in edge:
        if 0 <= q[0] < W and 0 <= q[1] < H:
            px[q] = OUT + (255,)
    for q, k in cells.items():
        if 0 <= q[0] < W and 0 <= q[1] < H:
            px[q] = ramp[k] + (255,)


def _head_top(im):
    """The top of the figure and the middle of its top rows (where a hat goes)."""
    bb = im.getbbox()
    px = im.load()
    for y in range(bb[1], bb[3]):
        xs = [x for x in range(bb[0], bb[2]) if px[x, y][3]]
        if len(xs) >= 6:
            return (min(xs) + max(xs)) // 2, y
    return (bb[0] + bb[2]) // 2, bb[1]


CS.KINDS['orc1-troll'] = dict(gamma=1.0,
                              ramp=hx('#22183A', '#362A58', '#4C3E78', '#665A98', '#8478B6', '#A49AD0', '#C6BEE6'),
                              mats=[(PALE, hx('#B8E0F4', '#E4F6FF', '#FFFFFF')), (WARM, hx('#3A2A3E', '#56405A', '#725874'))])
WOOL = hx('#9CC4DA', '#7AA2BE', '#58809E')
SNOW = hx('#FFFFFF', '#DCE8F6', '#AFC2DC')


def _troll_deco(im, a, row, i, eyes, s):
    bb = im.getbbox()
    if not bb:
        return
    if eyes:
        if s:
            ember_eye(im, eyes, s)
        else:
            mid = sum(q[0] for q in eyes) / len(eyes)
            ember_eye(im, [q for q in eyes if q[0] < mid], -1)
            ember_eye(im, [q for q in eyes if q[0] >= mid], 1)
    hx_, top = _head_top(im)
    w = bb[2] - bb[0]
    if row in ('down', 'up'):
        heap(im, bb[0] + w * 0.24, top + 25, 6, 3, SNOW)
        heap(im, bb[2] - w * 0.24, top + 25, 6, 3, SNOW)
    else:
        heap(im, hx_ - s * 5, top + 25, 6, 3, SNOW)
    cap(im, hx_, top - 3, 16, WOOL, tip_side=-1 if s >= 0 else 1, snow=SNOW)
    if a == 'throw' and i < 5:                                # the snowball, hefted
        bb2 = im.getbbox()
        x = bb2[2] - 6 if s >= 0 else bb2[0] + 6
        blob(im, x, bb2[1] + 4 + i * 2, 5, SNOW)


def avalanche_troll():
    load = _parts_loader('orc/PNG/Orc1/Parts', 'orc1')
    spec = {'idle': ('idle', [0, 1, 2, 3, 2, 1]), 'walk': ('walk', [0, 1, 2, 3, 4, 5, 0, 1]),
            'throw': ('attack', [0, 1, 2, 3, 4, 5, 6, 7])}
    anims = [('idle', 6, 160), ('walk', 8, 130), ('throw', 8, 90)]
    return _from_animal('orc1-troll', spec, anims, _troll_deco, (128, 128, 64, 116), load=load,
                        eyes_fn=colour_eyes(RED_EYE))


HAND['avalanche-troll'] = avalanche_troll



def cracks(im, pts_list, hot=((255, 236, 160), (255, 170, 60), (200, 80, 30))):
    """Molten cracks across the drawing (only on it): a hot core line, its dark lip below."""
    px = im.load()
    W, H = im.size
    for pts in pts_list:
        for a, b in zip(pts, pts[1:]):
            for j, (x, y) in enumerate(_line(a, b)):
                if 0 <= x < W and 0 <= y < H and px[x, y][3]:
                    px[x, y] = (hot[0] if j % 3 == 0 else hot[1]) + (255,)
                    if y + 1 < H and px[x, y + 1][3] and _lum(px[x, y + 1]) > 40:
                        px[x, y + 1] = hot[2] + (255,)


def _eyes_any(im, eyes, s):
    if not eyes:
        return
    if s:
        ember_eye(im, eyes, s)
    else:
        mid = sum(q[0] for q in eyes) / len(eyes)
        ember_eye(im, [q for q in eyes if q[0] < mid], -1)
        ember_eye(im, [q for q in eyes if q[0] >= mid], 1)


YELLOW_EYE = lambda h, s, v: 0.04 < h < 0.18 and s > 0.4 and v > 0.75       # noqa: E731
DARKGREEN = lambda h, s, v: 0.15 < h < 0.5 and v < 0.35                     # noqa: E731
BROWN = lambda h, s, v: 0.02 < h < 0.15 and s > 0.4 and v < 0.6             # noqa: E731
CAPE = lambda h, s, v: (h < 0.04 or h > 0.92) and s > 0.45 and v < 0.75     # noqa: E731
BLUE = lambda h, s, v: 0.52 < h < 0.7 and s > 0.3                           # noqa: E731


# ---- the Cinder Golem: orc 3 turned to black basalt, molten cracks, its pauldrons boulders
CS.KINDS['orc3-golem'] = dict(gamma=0.95, ramp=hx('#221C26', '#342C3A', '#4A4050', '#625668', '#7E7282', '#9E929E', '#C2B8BE'),
                              mats=[(lambda h, s, v: 0.58 < h < 0.8 and s < 0.4 and v < 0.32, hx('#7A2A10', '#C84A1A', '#FF7A2A', '#FFB040', '#FFE08A')),(BROWN, hx('#3A2E2A', '#5A4840', '#7E665A', '#A08878')),
                                    (PALE, hx('#B8A898', '#D8C8B6', '#F0E4D2'))])


def _golem_deco(im, a, row, i, eyes, s):
    _eyes_any(im, eyes, s)
    bb = im.getbbox()
    if not bb:
        return
    cx, top = _head_top(im)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    y0 = top + h * 0.38
    cracks(im, [[(cx - 3, y0), (cx + 1, y0 + 6), (cx - 2, y0 + 12), (cx + 2, y0 + 18)],
                [(bb[0] + w * 0.22, y0 + 2), (bb[0] + w * 0.26, y0 + 8)],
                [(bb[2] - w * 0.22, y0), (bb[2] - w * 0.26, y0 + 7)]])
    if a == 'slam' and i in (4, 5, 6):                       # sparks off the ground
        px = im.load()
        r = (i - 3) * 6
        for j in range(9):
            ang = j / 8 * math.pi
            x, y = int(cx + math.cos(ang) * r * 1.5), int(bb[3] - 2 - math.sin(ang) * r * 0.5)
            if 0 <= x < im.width and 0 <= y < im.height:
                px[x, y] = (255, 210, 120, 255) if j % 2 else (255, 140, 50, 255)


def cinder_golem():
    load = _parts_loader('orc/PNG/Orc3/Parts', 'orc3')
    spec = {'idle': ('idle', [0, 1, 2, 3, 2, 1]), 'slam': ('attack', [0, 1, 2, 3, 4, 5, 6, 7])}
    anims = [('idle', 6, 140), ('slam', 8, 90)]
    return _from_animal('orc3-golem', spec, anims, _golem_deco, (128, 128, 64, 116), load=load, eyes_fn=colour_eyes(YELLOW_EYE))


HAND['cinder-golem'] = cinder_golem


# ---- the Thornwall Sentinel: orc 2 turned to wall stone, its crest a crown of thorns, vines wound round it
CS.KINDS['orc2-thornwall'] = dict(gamma=1.0, ramp=hx('#2A2620', '#423C32', '#5C5446', '#7A705E', '#9A8E78', '#BAAE96', '#D8CEB6'),
                                  mats=[(WARM, hx('#1E3412', '#30501E', '#46702C', '#62903A', '#86B04C')),
                                        (BROWN, hx('#2E2418', '#4A3A26', '#6A5436'))])


def _thornwall_deco(im, a, row, i, eyes, s):
    _eyes_any(im, eyes, s)
    bb = im.getbbox()
    if not bb:
        return
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    px = im.load()
    for y in range(bb[1] + int(h * 0.42), bb[3] - int(h * 0.2)):    # the mortar between wall stones
        for x in range(bb[0], bb[2]):
            c = px[x, y]
            if c[3] and _lum(c) > 60 and ((y - bb[1]) % 6 == 0 or (x + ((y - bb[1]) // 6) * 5) % 10 == 0):
                px[x, y] = tuple(max(0, v - 34) for v in c[:3]) + (255,)
    band(im, [(bb[0] + 2, bb[1] + h * 0.5), (bb[0] + w / 2, bb[1] + h * 0.6), (bb[2] - 3, bb[1] + h * 0.48)], 2, VINE)
    band(im, [(bb[0] + 4, bb[1] + h * 0.68), (bb[0] + w / 2, bb[1] + h * 0.62), (bb[2] - 4, bb[1] + h * 0.72)], 2, VINE)


def thornwall():
    load = _parts_loader('orc/PNG/Orc2/Parts', 'orc2')
    spec = {'idle': ('idle', [0, 0, 1, 1, 2, 2, 3, 3]), 'attack': ('attack', [0, 1, 2, 3, 4, 5, 6, 7]),
            'slam': ('run_attack', [0, 1, 2, 3, 4, 5, 6, 7])}
    anims = [('idle', 8, 140), ('attack', 8, 80), ('slam', 8, 85)]
    return _from_animal('orc2-thornwall', spec, anims, _thornwall_deco, (128, 128, 64, 116), load=load, eyes_fn=colour_eyes(YELLOW_EYE))


HAND['thornwall'] = thornwall




# ---- the vampires, for the robed and caped shadows
GLYPHS = [((255, 224, 138), ['.#.', '###', '.#.']), ((138, 224, 122), ['.#.', '##.', '.#.']), ((106, 224, 224), ['#.#', '.#.', '#.#']),
          ((168, 216, 255), ['.#.', '#.#', '.#.']), ((255, 154, 74), ['.#.', '###', '###']), ((232, 240, 255), ['###', '#.#', '###'])]


def glyph(im, x, y, k):
    """One of the six symbols, carved and glowing: strokes two pixels wide, a pale core, a dark carved rim."""
    px = im.load()
    col, rows = GLYPHS[k]
    core = tuple(min(255, v // 2 + 128) for v in col)
    cells = {}
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch == '#':
                for a in (0, 1):
                    for b in (0, 1):
                        cells[(x + c * 2 + a, y + r * 2 + b)] = core if a == b == 0 else col
    for (qx, qy) in list(cells):
        for q in ((qx + 1, qy), (qx - 1, qy), (qx, qy + 1), (qx, qy - 1)):
            if q not in cells and 0 <= q[0] < im.width and 0 <= q[1] < im.height and px[q][3]:
                px[q] = OUT + (255,)
    for q, c in cells.items():
        if 0 <= q[0] < im.width and 0 <= q[1] < im.height:
            px[q] = c + (255,)


CS.KINDS['V2-echo'] = dict(gamma=0.9, ramp=hx('#1C2238', '#2A3454', '#3C4A72', '#526490', '#6E82AE', '#90A4CA', '#B8C8E4'),
                           mats=[(PALE, hx('#3A4462', '#4E5A7E', '#66749A')), (BLUE, hx('#1A2036', '#262E4C', '#343E62'))])


def _echo_deco(im, a, row, i, eyes, s):
    _eyes_any(im, eyes, s)
    bb = im.getbbox()
    if not bb or row == 'up':
        return
    cx, top = _head_top(im)
    h = bb[3] - bb[1]
    y = int(top + h * 0.56)
    ks = range(6) if row == 'down' else range(3, 6)
    for n, k in enumerate(ks):
        ang = math.radians(-62 + k * 25)
        if row == 'down':
            glyph(im, int(cx - 3 + math.sin(ang) * 13), int(y + (1 - math.cos(ang)) * 8), k)
        else:
            glyph(im, int(cx + 2 * s + n * 6 * s - 5), int(y + n * 4), k)


def echo():
    load = _parts_loader('vampire/PNG/Vampires2/Parts', 'Vampires2')
    spec = {'idle': ('Idle', [0, 0, 1, 1, 2, 2, 3, 3]), 'attack': ('Attack', [0, 2, 4, 5, 6, 7, 9, 11])}
    anims = [('idle', 8, 140), ('attack', 8, 80)]
    return _from_animal('V2-echo', spec, anims, _echo_deco, (128, 128, 64, 116), load=load, eyes_fn=colour_eyes(RED_EYE))


HAND['echo'] = echo


CS.KINDS['V1-codex'] = dict(gamma=1.0, ramp=hx('#16121E', '#241E30', '#342C44', '#4A405C', '#625878', '#807696', '#A298B6'),
                            mats=[(PALE, hx('#B8A8D0', '#D4C8E8', '#EEE6FA')), (lambda h, s, v: 0.3 < h < 0.5 and s > 0.3, hx('#2A2238', '#3A3050', '#4C4068')),
                                  (CAPE, hx('#2A2238', '#3A3050', '#4C4068'))])
PAGE = hx('#FFF8EA', '#E4DAC4', '#B4AA92')
COVER = hx('#7A6898', '#5A4A76', '#3E3258')


def _page(im, x, y):
    px = im.load()
    for yy in range(y, y + 6):
        for xx in range(x, x + 5):
            if 0 <= xx < im.width and 0 <= yy < im.height:
                edge = xx in (x, x + 4) or yy in (y, y + 5)
                px[xx, yy] = (OUT if edge else PAGE[2] if (yy - y) % 2 == 0 and x < xx < x + 4 else PAGE[0]) + (255,)


def _codex_deco(im, a, row, i, eyes, s):
    if eyes:
        px = im.load()
        for q in eyes:
            px[q] = (200, 150, 255, 255)
    bb = im.getbbox()
    if not bb:
        return
    cx, top = _head_top(im)
    h = bb[3] - bb[1]
    if row == 'down':                                              # the open book on its chest
        y = int(top + h * 0.45)
        px = im.load()
        for side in (-1, 1):
            for yy in range(y, y + 9):
                for k in range(0, 8):
                    x = cx + side * k
                    if 0 <= x < im.width:
                        if k == 7 or yy in (y, y + 8):
                            px[x, yy] = COVER[1] + (255,)
                        else:
                            px[x, yy] = (PAGE[2] if (yy - y) % 2 == 0 else PAGE[0]) + (255,)
            px[cx, y + 4] = (200, 150, 255, 255)
        for yy in range(y, y + 9):
            px[cx, yy] = COVER[2] + (255,)
    t = (i % 8) / 8
    for k in range(4):                                             # loose pages circling it
        ang = (k / 4 + t * 0.25) * 2 * math.pi
        x = int(cx + math.cos(ang) * (bb[2] - bb[0]) * 0.58)
        y = int(top + h * 0.5 + math.sin(ang) * 6)
        if math.sin(ang) > -0.2 or row == 'up':
            _page(im, x - 2, y - 3)


def codex():
    load = _parts_loader('vampire/PNG/Vampires1/Parts', 'Vampires1')
    spec = {'idle': ('Idle', [0, 0, 1, 1, 2, 2, 3, 3]), 'attack': ('Attack', [0, 2, 4, 5, 6, 7, 9, 11])}
    anims = [('idle', 8, 120), ('attack', 8, 80)]
    return _from_animal('V1-codex', spec, anims, _codex_deco, (128, 128, 64, 116), load=load, eyes_fn=colour_eyes(RED_EYE))


HAND['codex'] = codex


CS.KINDS['V3-thornmother'] = dict(gamma=1.0, ramp=hx('#1A1422', '#2A2036', '#3C304C', '#524466', '#6C5C84', '#8A7AA4', '#AC9EC4'),
                                  mats=[(PALE, hx('#B8ACCC', '#D8CEE8', '#F2ECFA')),
                                        (CAPE, hx('#1A2A12', '#2A4020', '#3E5A2C', '#56783A')),
                                        (BLUE, hx('#2A2036', '#3C304C', '#524466'))])
AMBER = (255, 184, 80)


def _thornmother_deco(im, a, row, i, eyes, s):
    _eyes_any(im, eyes, s)
    bb = im.getbbox()
    if not bb:
        return
    px = im.load()
    cx, top = _head_top(im)
    if a == 'weep' and eyes and 2 <= i <= 7:                         # tears of sap
        for q in eyes[:2] if not s else eyes[:1]:
            for k in range(2, 2 + min(i, 6)):
                if q[1] + k < im.height and px[q[0], q[1] + k][3]:
                    px[q[0], q[1] + k] = AMBER + (255,)
    for k in range(5):                                             # amber sparks among the thorns
        x = int(bb[0] + (k * 37 + i * 5) % max(1, bb[2] - bb[0]))
        y = int(bb[1] + (k * 23 + i * 7) % max(1, bb[3] - bb[1]))
        if px[x, y][3]:
            px[x, y] = AMBER + (255,)


def mother_oak_frames(n):
    tree = Image.open(os.path.join(CS.VENDOR, 'trees', 'PNG', 'Assets_separately', 'Trees', 'Tree1.png')).convert('RGBA')
    bb = tree.getbbox()
    res = []
    for i in range(n):
        f = tree.copy()
        px = f.load()
        bark = [(x, y) for y in range(bb[1], bb[3]) for x in range(bb[0], bb[2])
                if px[x, y][3] and 0.03 < CS._hsv(px[x, y])[0] < 0.12 and CS._hsv(px[x, y])[1] > 0.35]
        cx = (min(q[0] for q in bark) + max(q[0] for q in bark)) // 2
        ty = (min(q[1] for q in bark) + max(q[1] for q in bark)) // 2 - 3     # her face in the bark, at peace
        for d in (-4, 4):
            for x in range(cx + d - 1, cx + d + 2):
                px[x, ty + (1 if x == cx + d else 0)] = OUT + (255,)
        for x in range(cx - 2, cx + 3):
            px[x, ty + 6 + (1 if abs(x - cx) < 2 else 0)] = OUT + (255,)
        for k in range(5):                                         # gold sparks drifting up
            q = ((i / n) + k / 5) % 1
            x, y = int(bb[0] + 10 + (k * 29) % (bb[2] - bb[0] - 20)), int(bb[3] - 10 - q * (bb[3] - bb[1] - 10))
            px[x, y] = (255, 224, 138, 255)
        res.append(f)
    return res


def thornmother():
    load = _parts_loader('vampire/PNG/Vampires3/Parts', 'Vampires3')
    spec = {'idle': ('Idle', [0, 0, 1, 1, 2, 2, 3, 3]), 'lash': ('Attack', [0, 1, 2, 3, 4, 5, 6, 8, 10]),
            'slam': ('Attack', [0, 2, 3, 4, 5, 6, 7, 9, 11]), 'weep': ('Idle', [0, 0, 1, 1, 2, 2, 3, 3, 0])}
    anims = [('idle', 8, 130), ('lash', 9, 80), ('slam', 9, 85), ('weep', 9, 110)]
    fr, canvas, _ = _from_animal('V3-thornmother', spec, anims, _thornmother_deco, (144, 144, 72, 134), load=load,
                                 eyes_fn=colour_eyes(RED_EYE))
    W, H, ox, oy = canvas
    oak = mother_oak_frames(12)
    bb = oak[0].getbbox()
    fr['cleansed'] = {}
    for d in DIR8:
        out = []
        for f in oak:
            im = Image.new('RGBA', (W, H))
            im.alpha_composite(f.crop(bb), (ox - (bb[2] - bb[0]) // 2, oy - (bb[3] - bb[1])))
            out.append(im)
        fr['cleansed'][d] = out
    return fr, canvas, anims + [('cleansed', 12, 140)]


HAND['thornmother'] = thornmother


# ---------------------------------------------------------------------------
# The four with no sprite to start from (no scorpion, drake, serpent or wagon in our packs): drawn small, at the
# packs' own size, the way their artist draws (flat tones, a dark line round every part), then enlarged the same way.
# ---------------------------------------------------------------------------
from lib import draw2d as D


def P(h, s, v):
    """A small-sprite ramp: hue-shifted tones, the dark plum line round every part (inside lines too)."""
    p = D.hpal(h, s, v)
    p.out = p.inner = OUT
    return p


def solid1(pic, cells, pal, light=0.0):
    """A part at small size: flat tones (base, a one-pixel shadow edge, a highlight), lined all round."""
    m = set(cells)
    if m:
        xs, ys = [q[0] for q in m], [q[1] for q in m]
        if min(max(xs) - min(xs), max(ys) - min(ys)) > 12:      # a big part: a shadow side as well
            c = D.cel(m, shade=2, light=light)
            pic.put(c, pal, drop=False, outline=False)
            return c
    c = {}
    for (x, y) in m:
        top = (x, y - 1) not in m
        bot = (x, y + 1) not in m or (x + 1, y + 1) not in m and (x + 1, y) not in m
        c[(x, y)] = 1 if top and not bot else 3 if bot and not top else 2
    if light > 0.25:
        c = {q: max(0, b - 1) for q, b in c.items()}
    elif light < -0.25:
        c = {q: min(4, b + 1) for q, b in c.items()}
    pic.put(c, pal, drop=False, outline=False)
    return c


def big2(pic, mirror=False, ax=None):
    """A small drawing enlarged x2 the clean way: scale2x run on (part, colour) together, then a one-pixel dark line
    wherever a part meets the air or a part behind it (so curves stay smooth and every part keeps its line)."""
    W, H = pic.W, pic.H
    ax = W // 2 if ax is None else ax
    key = {}
    for (x, y), (pal, b) in pic.px.items():
        if pal is not None and b in ('o', 'i'):
            continue
        X = 2 * ax - 1 - x if mirror else x
        if 0 <= X < W and 0 <= y < H:
            col = tuple(b) if pal is None else tuple(pal.col(b))
            key[(X, y)] = (pic.part.get((x, y), 0) if pal is not None else 10 ** 6, col)
    g = lambda x, y: key.get((x, y))                                     # noqa: E731
    big = {}
    for (x, y), P_ in key.items():
        A, B, C, Dd = g(x, y - 1), g(x + 1, y), g(x - 1, y), g(x, y + 1)
        big[(2 * x, 2 * y)] = A if (C == A and C != Dd and A != B and A) else P_
        big[(2 * x + 1, 2 * y)] = B if (A == B and A != C and B != Dd and B) else P_
        big[(2 * x, 2 * y + 1)] = C if (Dd == C and Dd != B and C != A and C) else P_
        big[(2 * x + 1, 2 * y + 1)] = Dd if (B == Dd and B != A and Dd != C and Dd) else P_
    im = Image.new('RGBA', (2 * W, 2 * H))
    px = im.load()
    for (x, y), (pid, col) in big.items():
        line = False
        if pid < 10 ** 6:
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = big.get((x + a, y + b))
                if n is None or (n[0] < pid and n[0] != pid):
                    line = True
                    break
        if 0 <= x < 2 * W and 0 <= y < 2 * H:
            px[x, y] = (OUT if line else col) + (255,)
    return im


def small(draw, canvas, anims, eyes_glow=True):
    """Frames from a small drawing: draw(view, anim, t, i) -> Pic at half size; enlarged x2, line thinned."""
    W, H, ox, oy = canvas
    fr = {}
    for a, n, ms in anims:
        fr[a] = {}
        cache = {}
        for d in DIR8:
            view, mir = {'right': ('right', False), 'down-right': ('right', False), 'down': ('down', False),
                         'down-left': ('right', True), 'left': ('right', True), 'up-left': ('right', True),
                         'up': ('up', False), 'up-right': ('right', False)}[d]
            if getattr(draw, 'diagonals', False) and d in ('down-right', 'down-left', 'up-right', 'up-left'):
                view = 'dr' if d.startswith('down') else 'ur'          # its own three-quarter views
            if (view, mir) not in cache:
                fs = []
                for i in range(n):
                    pic = draw(view, a, i / n, i)
                    fs.append(big2(pic, mir, W // 4))
                cache[(view, mir)] = fs
            fr[a][d] = cache[(view, mir)]
    return fr, canvas, anims


EMB = [(255, 236, 170), (255, 150, 60)]


def ember1(pic, pts):
    for j, q in enumerate(pts):
        pic.px[q] = (None, EMB[0] if j == 0 else EMB[1])


# ---- the Sandshade Scorpion
GLASS1, GLASS1F, STING1 = P(0.66, 0.38, 0.62), P(0.67, 0.42, 0.44), P(0.08, 0.75, 0.95)


def plate(pic, cells, pal, glint=True):
    """A glass plate: a lit rim along its top, a dark seam along its bottom, a glint."""
    m = set(cells)
    for (x, y) in m:
        if (x, y - 1) not in m and (x, y - 2) in m:
            pic.paint([(x, y + 1)], pal, 1)
    if glint and m:
        top = min(m, key=lambda q: (q[1], q[0]))
        g = (top[0] + 1, top[1] + 2)
        if g in m:
            pic.px[g] = (None, (236, 240, 255))


def leg2(pic, pts, pal):
    """A jointed leg: thin segments, each joint a darker knob."""
    c = solid1(pic, D.tube(pts, 1.2, 0.7), pal)
    for q in pts[1:-1]:
        q = (round(q[0]), round(q[1]))
        if q in c:
            pic.paint([q], pal, 4)


def scorpion1(view, anim, t, i):
    W, H, cx, FY = 72, 52, 36, 48
    pic = D.Pic(W, H)
    walk = anim == 'walk'
    u = [0, 0.3, 0.7, 1.0, 1.0, 0.6, 0.3, 0][i] if anim == 'attack' else 0.0
    snap = 1 if anim == 'attack' and i in (1, 2, 5, 6) else 0
    bob = -1 if walk and i % 2 else 0
    sway = math.sin(D.TAU * t) * 1.5
    def legs(pal, side_ph, xs, y0, front):
        for j, x in enumerate(xs):
            ph = j * 0.25 + side_ph
            d = math.sin(D.TAU * (t + ph)) * 2 if walk else 0
            lift = 1 if walk and math.cos(D.TAU * (t + ph)) > 0.3 else 0
            leg2(pic, [(x, y0 + bob), (x + 3 + d * 0.5, y0 - 3 + bob), (x + 5 + d, FY - 2 - lift), (x + 6 + d, FY - lift)], pal)
    if view == 'right':
        legs(GLASS1F, 0.5, [cx - 6, cx - 2, cx + 2, cx + 6], FY - 6, False)
        for j in range(4):                                             # the abdomen, overlapping plates
            plate(pic, solid1(pic, D.ell(cx - 9 + j * 4, FY - 7 + bob, 3.5, 3.5 + (j > 0)), GLASS1), GLASS1, j % 2 == 0)
        p0, p1, p2 = (cx - 11, FY - 8 + bob), (cx - 19, FY - 24 + bob), (cx - 4 + u * 13, FY - 25 + bob + u * 10)
        seg = D.bez(p0, p1, p2, 10 + round(u * 6))
        for j, (x, y) in enumerate(seg[1:]):
            plate(pic, solid1(pic, D.ell(x, y, 3.2 - j * 0.12, 2.8 - j * 0.1), GLASS1), GLASS1, j % 3 == 0)
        tip = seg[-1]
        solid1(pic, D.poly([(tip[0] - 2, tip[1] - 1), (tip[0] + 2, tip[1] - 1), (tip[0] + 3 + u * 2, tip[1] + 6)]), STING1)
        pic.emit({(round(tip[0] + 2 + u * 2), round(tip[1] + 6)): (255, 220, 120)} if i % 3 == 0 else {})   # venom beading
        plate(pic, solid1(pic, D.ell(cx + 6, FY - 7 + bob, 4.5, 3.5), GLASS1), GLASS1)
        legs(GLASS1, 0.0, [cx - 8, cx - 4, cx, cx + 4], FY - 4, True)
        cl = (cx + 15 + u * 3, FY - 6 + bob)
        solid1(pic, D.tube([(cx + 8, FY - 5 + bob), (cx + 12, FY - 8 + bob), cl], 1.4, 1.2), GLASS1)
        solid1(pic, D.ell(cl[0] + 1, cl[1], 2.8, 2), GLASS1)
        up_ = solid1(pic, D.poly([(cl[0] + 2, cl[1] - 1), (cl[0] + 7, cl[1] - 3 - snap), (cl[0] + 5, cl[1])]), GLASS1)
        solid1(pic, D.poly([(cl[0] + 2, cl[1] + 1), (cl[0] + 6, cl[1] + 2 + snap), (cl[0] + 4, cl[1] + 2)]), GLASS1)
        for k in range(3, 6):                                          # the claw's serrated edge
            q = (round(cl[0] + k), round(cl[1] - 1 - (k - 2) * 0.4 - snap * 0.5))
            if q in up_:
                pic.paint([q], GLASS1, 4)
        ember1(pic, [(cx + 9, FY - 9 + bob), (cx + 8, FY - 9 + bob)])
        pic.emit({(cx + 7, FY - 10 + bob): (255, 150, 60), (cx + 10, FY - 10 + bob): (255, 150, 60)})   # its smaller eyes
        return pic
    q34 = view if view in ('dr', 'ur') else None                     # turned three-quarters to the right
    toward = view in ('down', 'dr')
    L = 4 if q34 else 0                                                # its front swings to the right
    nearside = -1 if q34 == 'dr' else 1
    for s in (-1, 1):                                                  # legs splayed to both sides
        f = (1.15 if s == nearside else 0.75) if q34 else 1.0
        for j in range(4):
            ph = j * 0.25 + (0.5 if s > 0 else 0)
            d = math.sin(D.TAU * (t + ph)) * 1.5 if walk else 0
            y0 = FY - 11 + j * 2 + bob
            x0 = cx + L // 2 + s * 4
            leg2(pic, [(x0, y0), (x0 + s * (6 + j) * f, y0 - 4 + d * 0.5), (x0 + s * (10 + j) * f, FY - 4 + j), (x0 + s * (11 + j) * f, FY - 2 + j - (1 if walk and d > 0 else 0))],
                 GLASS1F if (j % 2 or (q34 and s != nearside)) else GLASS1)
    segs = [(cx + sway * j * 0.25 - (j * 0.9 if q34 else 0), (FY - 15 - j * 3.2 + u * j * 1.8) if toward else (FY - 8 - j * 3.2 + u * j)) for j in range(7)]
    if toward:
        for j, (x, y) in enumerate(segs):
            plate(pic, solid1(pic, D.ell(x, y, 3.0 - j * 0.15, 2.6), GLASS1F if j < 2 else GLASS1), GLASS1, j % 3 == 1)
        tip = segs[-1]
        solid1(pic, D.poly([(tip[0] - 1.5, tip[1]), (tip[0] + 1.5, tip[1]), (tip[0], tip[1] + 4 + u * 4)]), STING1)
    bc = solid1(pic, D.ell(cx + L // 2, FY - 9 + bob, 6 + (1 if q34 else 0), 6), GLASS1)
    plate(pic, bc, GLASS1)
    for y in (FY - 12 + bob, FY - 8 + bob):                              # plate seams across its back
        for x in range(cx - 5, cx + 6):
            if (x, y) in bc:
                pic.paint([(x, y)], GLASS1, 3)
    for s in ((nearside * -1, nearside) if q34 else (-1, 1)):            # the far claw first
        big = (1.15 if s == nearside else 0.8) if q34 else 1.0
        cl = (cx + L + s * (7 - u * 2) * big, FY - 3 + bob + u * 2 + (u * 2 if q34 else 0)) if toward else (cx + L + s * 7 * big, FY - 16 + bob)
        solid1(pic, D.tube([(cx + L // 2 + s * 4, FY - 6 + bob), cl], 1.5 * big, 1.4 * big), GLASS1 if toward else GLASS1F)
        solid1(pic, D.ell(cl[0], cl[1] + (1 if toward else -1), 2.6 * big, 2.3 * big), GLASS1 if toward else GLASS1F)
        if toward:
            solid1(pic, D.poly([(cl[0] - 1.5, cl[1] + 2), (cl[0] - s * snap, cl[1] + 6), (cl[0] + 0.5, cl[1] + 2)]), GLASS1)
    if toward:
        ember1(pic, [(cx - 2 + L, FY - 6 + bob), (cx - 1 + L, FY - 6 + bob)])
        ember1(pic, [(cx + 2 + L, FY - 6 + bob), (cx + 1 + L, FY - 6 + bob)])
    else:
        for j, (x, y) in enumerate(segs):
            plate(pic, solid1(pic, D.ell(x, y, 3.0 - j * 0.15, 2.6), GLASS1), GLASS1, j % 3 == 1)
        tip = segs[-1]
        solid1(pic, D.poly([(tip[0] - 1.5, tip[1]), (tip[0] + 1.5, tip[1]), (tip[0], tip[1] - 4)]), STING1)
    return pic


scorpion1.diagonals = True


def sandshade_scorpion():
    return small(scorpion1, (144, 104, 72, 96), [('idle', 6, 140), ('walk', 8, 80), ('attack', 8, 75)])


HAND['sandshade-scorpion'] = sandshade_scorpion


# ---- the Magma Drake, coiled round its beacon
DRAKE1, DRAKE1F, BELLY1 = P(0.02, 0.42, 0.55), P(0.02, 0.45, 0.4), P(0.09, 0.45, 0.92)
WING1, STONE1, HORN1 = P(0.0, 0.65, 0.8), P(0.1, 0.12, 0.72), P(0.11, 0.18, 0.95)
FIRE1 = [(255, 250, 200), (255, 214, 100), (255, 150, 50), (220, 80, 30)]


def _drake_head34(pic, hx, hy, toward, fire, i):
    """The Drake's head turned three-quarters to the right, toward us (snout down and right, fire that way) or away."""
    ridged = lambda m: [pic.paint([q], HORN1, 3) for q in m if (q[0] + q[1]) % 2 == 0]           # noqa: E731
    horn = lambda bx, by, dx, dy: ridged(solid1(pic, D.tube(D.bez((bx, by), (bx + dx * 0.4, by + dy * 0.7), (bx + dx, by + dy), 5), 1.3, 0.5), HORN1))  # noqa: E731
    if toward:
        horn(hx - 3, hy - 3, -3, -7)
        hc = solid1(pic, D.ell(hx, hy - 1, 4.5, 4), DRAKE1)
        scales(pic, hc, DRAKE1)
        horn(hx + 2, hy - 4, 5, -6)
        sn = solid1(pic, D.ell(hx + 4, hy + 2, 4.5, 2.8), DRAKE1)                  # the snout, down and to the right
        for q in sn:
            if (q[0], q[1] + 1) not in sn:
                pic.paint([q], BELLY1, 2)
        pic.px[(hx + 6, hy + 1)] = (DRAKE1, 4)
        pic.px[(hx + 4, hy + 1)] = (DRAKE1, 4)
        for k in (2, 4, 6):
            pic.px[(hx + k, hy + 4)] = (None, (244, 238, 220))                     # teeth
        ember1(pic, [(hx - 2, hy - 2), (hx - 1, hy - 2)])
        ember1(pic, [(hx + 2, hy - 2), (hx + 3, hy - 2)])
        pic.px[(hx - 2, hy - 3)] = (DRAKE1, 4)
        pic.px[(hx + 3, hy - 3)] = (DRAKE1, 4)
        if fire:
            from lib.draw2d import _h
            pic.emit({(hx + 7 + n + m // 2, hy + 4 + n - m // 2): FIRE1[min(3, abs(m) + n // 4)] for n in range(11) for m in range(-(n // 3), n // 3 + 1)
                      if _h(n, m, i) > 0.2 + n / 28})
    else:
        sn = solid1(pic, D.ell(hx + 4, hy - 3, 4, 2.5), DRAKE1F)                  # the snout, away up and right
        horn(hx - 3, hy - 3, -3, -7)
        hc = solid1(pic, D.ell(hx, hy, 4.5, 4), DRAKE1)
        scales(pic, hc, DRAKE1)
        horn(hx + 2, hy - 3, 5, -7)
        for k in range(-2, 4, 2):                                                  # spines down the back of its head
            solid1(pic, D.poly([(hx - 1, hy + k + 1), (hx + 1, hy + k + 1), (hx, hy + k - 2)]), HORN1)
        ember1(pic, [(hx + 4, hy - 1)])


def drake1(view, anim, t, i):
    W, H, cx, FY = 80, 70, 40, 66
    pic = D.Pic(W, H)
    q34 = view if view in ('dr', 'ur') else None                      # turned three-quarters to the right
    if q34:
        view = 'down' if q34 == 'dr' else 'up'
    rear = [0, 0.4, 0.8, 1, 1, 1, 0.6, 0.2][i] if anim == 'breath' else 0.0
    fire = anim == 'breath' and 2 <= i <= 6
    bob = round(math.sin(D.TAU * t))
    ring = lambda a0, a1: [(cx - 2 + math.cos(a) * 16, FY - 6 + math.sin(a) * 4.5) for a in [a0 + (a1 - a0) * k / 10 for k in range(11)]]

    def beacon():
        bc = solid1(pic, D.poly([(cx - 6, FY - 6), (cx + 2, FY - 6), (cx + 1, FY - 27), (cx - 5, FY - 27)]), STONE1)
        for (x, y), b in bc.items():                                   # its brick courses
            if (y - FY) % 4 == 0 or ((x + ((y - FY) // 4) * 2) % 5 == 0 and (y - FY) % 4):
                pic.paint([(x, y)], STONE1, 3)
        solid1(pic, D.poly([(cx - 9, FY - 31), (cx + 5, FY - 31), (cx + 3, FY - 27), (cx - 7, FY - 27)]), IRON1)   # the brazier
        fl = {}
        for k in range(-5, 5):
            h = 3 + ((k * 7 + i * 3) % 4)
            for j in range(h):
                fl[(cx - 2 + k, FY - 32 - j)] = FIRE1[min(3, j * 2 // max(1, h - 1) + (1 if abs(k) > 3 else 0))]
        pic.emit(fl)

    back = solid1(pic, D.tube(ring(math.pi, 2 * math.pi), 3.4, 3.4), DRAKE1F)
    scales(pic, back, DRAKE1F)
    if view != 'up':
        beacon()
    tail = D.bez((cx - 18, FY - 6), (cx - 26, FY - 10), (cx - 24, FY - 17), 6)
    solid1(pic, D.tube(tail, 2.6, 0.8), DRAKE1)
    tp = tail[-1]
    solid1(pic, D.poly([(tp[0] - 3, tp[1]), (tp[0], tp[1] - 4), (tp[0] + 3, tp[1]), (tp[0], tp[1] + 2)]), WING1)   # a spade tip
    c = solid1(pic, D.tube(ring(0, math.pi), 4, 4), DRAKE1)
    scales(pic, c, DRAKE1)
    for q in c:
        if q[1] >= FY - 3:
            pic.paint([q], BELLY1, 3 if q[0] % 3 == 0 else 2)            # belly plates
    for k in range(1, 10):                                             # spines along the top of the coil
        a = ring(0, math.pi)[k]
        if a[1] < FY - 5 or True:
            solid1(pic, D.poly([(a[0] - 1, a[1] - 3), (a[0] + 1, a[1] - 3), (a[0], a[1] - 6)]), HORN1) if k % 2 and a[1] < FY - 3 else None
    for (x, y) in ((cx - 11, FY - 3), (cx - 3, FY - 2), (cx + 6, FY - 3)):     # molten seams between the plates
        pic.emit({(x, y): FIRE1[1], (x + 1, y): FIRE1[2], (x, y - 1): FIRE1[2]})
    if q34 == 'dr':
        neck = D.bez((cx + 13, FY - 6), (cx + 19, FY - 20 - rear * 3), (cx + 16 + rear * 2, FY - 29 - rear * 5 + bob), 9)
    elif q34 == 'ur':
        neck = D.bez((cx + 13, FY - 6), (cx + 14, FY - 20 - rear * 3), (cx + 12, FY - 31 - rear * 5 + bob), 9)
    elif view == 'up':
        neck = D.bez((cx + 13, FY - 6), (cx + 15, FY - 20 - rear * 3), (cx + 9, FY - 30 - rear * 5 + bob), 9)
    else:
        neck = D.bez((cx + 13, FY - 6), (cx + 18, FY - 20 - rear * 3), (cx + 14 + rear * 3, FY - 30 - rear * 5 + bob), 9)
    flap = round(math.sin(D.TAU * t * 2))
    for s_ in ((-1, 1) if view != 'right' else (-1,)):                 # bat wings: bones and membrane, a claw at the wrist
        wx, wy = neck[3][0] + s_ * 3, neck[3][1]
        span = (11 if (q34 == 'dr' and s_ < 0) or (q34 == 'ur' and s_ > 0) else 7) if q34 else 11   # the far wing foreshortened
        tip = (wx + s_ * span, wy - 8 + flap)
        wc = solid1(pic, D.poly([(wx, wy - 1), tip, (wx + s_ * 10, wy - 1 + flap), (wx + s_ * 7, wy + 3), (wx + s_ * 4, wy + 2), (wx + s_ * 2, wy + 4)]), WING1)
        for f in ((wx + s_ * 10, wy - 1 + flap), (wx + s_ * 7, wy + 3)):
            for q in D.line((round(wx), round(wy - 1)), (round(f[0]), round(f[1]))):
                if q in wc:
                    pic.paint([q], WING1, 4)
        solid1(pic, D.cap((wx, wy - 1), tip, 0.9, 0.7), DRAKE1)
        pic.px[(round(tip[0]), round(tip[1]) - 1)] = (HORN1, 1)
    nc = solid1(pic, D.tube(neck, 3.6, 2.8), DRAKE1)
    scales(pic, nc, DRAKE1)
    if view != 'up':
        for q in D.tube(neck[:-2], 1.6, 1.3):
            if q in nc:
                pic.paint([q], BELLY1, 3 if q[1] % 3 == 0 else 2)
    for a in neck[1:-2:2]:                                              # spines down the back of the neck
        if view == 'right':
            solid1(pic, D.poly([(a[0] - 3, a[1] - 1), (a[0] - 3, a[1] + 2), (a[0] - 6, a[1])]), HORN1)
    hx, hy = round(neck[-1][0]), round(neck[-1][1])
    if q34:
        _drake_head34(pic, hx, hy, q34 == 'dr', fire, i)
    elif view == 'right':
        for k, hp in enumerate((D.bez((hx - 2, hy - 3), (hx - 6, hy - 7), (hx - 10, hy - 6), 5), D.bez((hx, hy - 3), (hx - 2, hy - 8), (hx - 5, hy - 10), 5))):
            hc_ = solid1(pic, D.tube(hp, 1.3, 0.5), HORN1)
            for q in hc_:
                if (q[0] + q[1]) % 2 == 0:
                    pic.paint([q], HORN1, 3)                            # ridged horns
        solid1(pic, D.ell(hx + 1, hy, 4.5, 4), DRAKE1)
        sn = solid1(pic, D.poly([(hx + 2, hy - 2), (hx + 10, hy), (hx + 10, hy + 3), (hx + 2, hy + 4)]), DRAKE1)
        pic.px[(hx + 9, hy)] = (DRAKE1, 4)                                # a nostril
        for k in range(3, 9, 2):
            pic.px[(hx + k, hy + 3)] = (None, (244, 238, 220)) if k % 4 == 3 else (DRAKE1, 4)   # teeth along the jaw
        pic.px[(hx + 2, hy - 2)] = (DRAKE1, 4)
        pic.px[(hx + 3, hy - 3)] = (DRAKE1, 4)
        ember1(pic, [(hx + 2, hy - 1), (hx + 3, hy - 1)])
        if not fire and i % 4 == 0:
            pic.emit({(hx + 11, hy - 2): (170, 160, 160), (hx + 12, hy - 4): (130, 120, 120)})   # smoke from the nostrils
        if fire:
            from lib.draw2d import _h
            pic.emit({(hx + 11 + n, hy + 1 + m): FIRE1[min(3, abs(m) + n // 5)] for n in range(16) for m in range(-(n // 3), n // 3 + 1)
                      if _h(n, m, i) > 0.2 + n / 34})
    else:
        for s_ in (-1, 1):
            hc_ = solid1(pic, D.tube(D.bez((hx + s_ * 2, hy - 3), (hx + s_ * 6, hy - 6), (hx + s_ * 7, hy - 10), 5), 1.3, 0.5), HORN1)
            for q in hc_:
                if (q[0] + q[1]) % 2 == 0:
                    pic.paint([q], HORN1, 3)
        hcc = solid1(pic, D.ell(hx, hy, 5, 4.2), DRAKE1)
        scales(pic, hcc, DRAKE1)
        if view == 'down':
            solid1(pic, D.ell(hx, hy + 3, 3.4, 2.4), DRAKE1)
            pic.px[(hx - 1, hy + 3)] = (DRAKE1, 4)
            pic.px[(hx + 1, hy + 3)] = (DRAKE1, 4)
            for s_ in (-1, 1):
                pic.px[(hx + s_ * 2, hy - 3)] = (DRAKE1, 4)
                pic.px[(hx + s_ * 3, hy - 2)] = (DRAKE1, 4)
            ember1(pic, [(hx - 2, hy - 1), (hx - 1, hy - 1)])
            ember1(pic, [(hx + 2, hy - 1), (hx + 1, hy - 1)])
            if fire:
                from lib.draw2d import _h
                pic.emit({(hx + m, hy + 6 + n): FIRE1[min(3, abs(m) + n // 5)] for n in range(13) for m in range(-(n // 3), n // 3 + 1)
                          if _h(n, m, i) > 0.2 + n / 34})
    if view == 'up':
        beacon()
    return pic


drake1.diagonals = True


def magma_drake():
    return small(drake1, (160, 140, 80, 132), [('idle', 8, 130), ('breath', 8, 90)])


HAND['magma-drake'] = magma_drake


# ---- the Bog Wyrm, rising out of its black pool
WYRM1, BELLY2, FIN1, POOL1 = P(0.42, 0.32, 0.55), P(0.18, 0.3, 0.85), P(0.5, 0.35, 0.75), P(0.45, 0.25, 0.3)


def scales(pic, cells, pal, step=3, seed=0):
    """Scales on a part: little dark crescents with a lit top, in staggered rows."""
    for (x, y), b in cells.items():
        r = y // step
        xx = x + (r % 2) * (step // 2 + 1)
        if b == 2 and xx % (step + 1) in (0, step) and y % step == step - 1:
            pic.paint([(x, y)], pal, 3)
        elif b == 2 and xx % (step + 1) == step // 2 + 1 and y % step == 0:
            pic.paint([(x, y)], pal, 1)


def ribbed_fin(pic, pts, pal, seed):
    """A fin: a membrane between spines, its ribs drawn darker."""
    c = solid1(pic, D.poly(pts), pal)
    base, tip = pts[0], pts[len(pts) // 2]
    for k in range(1, 3):
        f = k / 3
        a = (pts[0][0] + (pts[-1][0] - pts[0][0]) * f, pts[0][1] + (pts[-1][1] - pts[0][1]) * f)
        for q in D.line((round(a[0]), round(a[1])), (round(tip[0] + (a[0] - base[0]) * 0.3), round(tip[1] + (a[1] - base[1]) * 0.3))):
            if q in c:
                pic.paint([q], pal, 3)
    return c


REED, PAD = P(0.2, 0.45, 0.6), P(0.28, 0.5, 0.62)


def rot(p_, c, a):
    ca, sa = math.cos(a), math.sin(a)
    x, y = p_[0] - c[0], p_[1] - c[1]
    return (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca)


def arch(pic, x0, x1, base, h, r, pal, fin=True, seed=0):
    """A coil of the body breaking the water: a thick arch from x0 to x1, h high, scaled, a ribbed fin on top."""
    pts = [(x0 + (x1 - x0) * k / 10, base - math.sin(math.pi * k / 10) * h) for k in range(11)]
    c = solid1(pic, {q for q in D.tube(pts, r, r) if q[1] < base + 1}, pal)
    scales(pic, c, pal)
    for q in D.tube(pts[2:-2], r * 0.35, r * 0.35):
        q2 = (q[0], q[1] + round(r * 0.55))
        if q2 in c:
            pic.paint([q2], BELLY2, 2 if q2[0] % 3 else 3)              # its pale underside
    if fin:
        top = [(p_[0], p_[1] - r) for p_ in pts[2:-2]]
        tips = [(p_[0] - 1, p_[1] - r - 5 - 2 * math.sin(k * 1.7 + seed)) for k, p_ in enumerate(pts[2:-2])]
        fc = solid1(pic, D.poly(top + tips[::-1]), FIN1)
        for a, b in zip(top, tips):
            for q in D.line((round(a[0]), round(a[1])), (round(b[0]), round(b[1]))):
                if q in fc:
                    pic.paint([q], FIN1, 4)
    return c


WYRMB = P(0.38, 0.42, 0.5)          # the body: murky bog green
WYRMBD = P(0.4, 0.45, 0.36)
BELLY3 = P(0.13, 0.42, 0.88)         # a pale yellow belly
SPINE = P(0.48, 0.32, 0.72)


def coil_ring(pic, cx0, cy0, rx, ry, r, pal, a0, a1, wl=None, spines=True, belly=True, n=14):
    """Half a ring of the coil (a0..a1 radians round an ellipse), a thick scaled tube with a segmented pale belly
    along its lower front and spines along its top; cut off below the waterline wl."""
    pts = [(cx0 + math.cos(a0 + (a1 - a0) * k / n) * rx, cy0 + math.sin(a0 + (a1 - a0) * k / n) * ry) for k in range(n + 1)]
    m = D.tube(pts, r, r)
    if wl is not None:
        m = {q: b for q, b in m.items() if q[1] <= wl}
    c = solid1(pic, m, pal)
    scales(pic, c, pal)
    dense = [(cx0 + math.cos(a0 + (a1 - a0) * k / 60) * rx, cy0 + math.sin(a0 + (a1 - a0) * k / 60) * ry) for k in range(61)]
    for (x, y) in dense:                                            # the round of the tube: a lit stripe along its top
        q = (round(x), round(y - r + 2))
        if q in c:
            pic.paint([q], pal, 1)
    if belly:
        for (x, y) in dense:                                        # a pale belly band along its lower front, plated
            for d in range(round(r * 0.25), round(r)):
                q = (round(x), round(y + d))
                if q in c:
                    pic.paint([q], BELLY3, 3 if q[0] % 4 == 0 else 1 if d == round(r * 0.25) else 2)
    if spines:
        for k, (x, y) in enumerate(pts[1:-1]):
            if k % 2 == 0:
                tx, ty = x, y - r
                solid1(pic, D.poly([(tx - 1.6, ty + 1), (tx + 1.6, ty + 1), (tx - 0.5, ty - 3.5)]), SPINE)
    return c


def _wyrm_head34(pic, hx, hy, toward, o):
    """The Wyrm's head turned three-quarters: toward us and to the right (toward) or away and to the right.
    The near (right) side of everything is the bigger; the snout points the way it faces."""
    horn = lambda bx, by, dx, dy: solid1(pic, D.tube(D.bez((bx, by), (bx + dx * 0.5, by + dy * 0.6), (bx + dx, by + dy), 5), 1.8, 0.5), HORN1)
    if toward:
        ribbed_fin(pic, [(hx - 6, hy - 3), (hx - 13, hy - 8), (hx - 12, hy), (hx - 6, hy + 2)], FIN1.darker(0.15), 1)        # the far frill, small
        horn(hx - 4, hy - 6, -4, -9)
        ribbed_fin(pic, [(hx + 6, hy - 4), (hx + 18, hy - 11), (hx + 18, hy - 1), (hx + 14, hy + 4), (hx + 7, hy + 3)], FIN1, 2)  # the near frill
        horn(hx + 3, hy - 7, 6, -10)
        for k in range(3):                                                  # cheek spikes, near side
            solid1(pic, D.poly([(hx + 6 + k * 2, hy + 2 + k), (hx + 6 + k * 2, hy + 4 + k), (hx + 12 + k * 2, hy + 6 + k * 2)]), SPINE)
        if o:
            solid1(pic, D.ell(hx + 5, hy + 7, 6, 3.5), P(0.97, 0.6, 0.55))       # the open mouth
            solid1(pic, D.ell(hx + 5, hy + 8, 2.5, 1.2), P(0.95, 0.45, 0.75))
        skull = solid1(pic, D.ell(hx, hy - 1, 9, 7), WYRMB)
        scales(pic, skull, WYRMB)
        sn = solid1(pic, D.ell(hx + 5, hy + 3 - o, 7.5, 4.5), WYRMB)             # the snout, pointing down and right
        for q in sn:
            if (q[0], q[1] + 1) not in sn:
                pic.paint([q], BELLY3, 2)                                    # its pale lip
        for k in range(-1, 3):                                                # a crest ridge over the brow
            solid1(pic, D.poly([(hx + k * 2 - 1, hy - 7 + k), (hx + k * 2 + 1, hy - 7 + k), (hx + k * 2 - 1, hy - 10 + k)]), SPINE) if k % 2 == 0 else None
        pic.px[(hx + 8, hy + 1 - o)] = (WYRMB, 4)                            # nostrils
        pic.px[(hx + 10, hy + 2 - o)] = (WYRMB, 4)
        for k in range(3, 11, 2):                                             # teeth along the near jaw
            pic.px[(hx + k, hy + 6 - o)] = (None, (244, 238, 220))
        for k in range(5):                                                    # the brows, the far one shorter
            pic.px[(hx - 5 + k, hy - 4 + (1 if k > 2 else 0))] = (WYRMB, 4)
        for k in range(6):
            pic.px[(hx + 1 + k, hy - 4 + (1 if k > 3 else 0))] = (WYRMB, 4)
        ember1(pic, [(hx - 3, hy - 2), (hx - 2, hy - 2)])
        ember1(pic, [(hx + 4, hy - 2), (hx + 3, hy - 2), (hx + 5, hy - 2)])
        for k in range(5):                                                    # barbels
            pic.px[(hx + 9 - k // 3, hy + 7 + k)] = (FIN1, 2)
            pic.part[(hx + 9 - k // 3, hy + 7 + k)] = 10 ** 5
    else:
        sn = solid1(pic, D.ell(hx + 6, hy - 5, 6.5, 3.5), WYRMBD)              # the snout, pointing away up and right
        pic.px[(hx + 11, hy - 6)] = (WYRMBD, 4)
        ribbed_fin(pic, [(hx - 6, hy - 2), (hx - 15, hy - 6), (hx - 14, hy + 2), (hx - 7, hy + 3)], FIN1.darker(0.15), 1)
        horn(hx - 3, hy - 5, -3, -10)
        skull = solid1(pic, D.ell(hx, hy, 9, 7), WYRMB)
        scales(pic, skull, WYRMB)
        ribbed_fin(pic, [(hx + 6, hy - 1), (hx + 17, hy - 7), (hx + 17, hy + 2), (hx + 12, hy + 6), (hx + 6, hy + 5)], FIN1, 2)
        horn(hx + 3, hy - 6, 5, -10)
        for k in range(-5, 7, 3):                                             # spines down the back of its head
            solid1(pic, D.poly([(hx - 2.5 + k * 0.2, hy + k + 1), (hx + 0.5 + k * 0.2, hy + k + 1), (hx - 1 + k * 0.2, hy + k - 2)]), SPINE)
        ember1(pic, [(hx + 7, hy - 3)])                                       # the near eye, just showing at the edge


def wyrm1(view, anim, t, i):
    W, H, cx, FY = 96, 82, 48, 78
    pic = D.Pic(W, H)
    snap = [0, -0.5, -1, -0.6, 1, 1, 0.6, 0.2][i] if anim == 'snap' else 0.0
    o = 1.0 if (anim == 'snap' and i in (2, 3, 4, 5)) else 0.0
    sway = math.sin(D.TAU * t)
    heave = round(math.sin(D.TAU * t))
    wl = FY - 6                                                     # the waterline
    # the bog pool
    pc = solid1(pic, D.ell(cx, FY - 5, 36, 8), POOL1)
    for q in pc:
        if q[1] == min(y for (x_, y) in pc if x_ == q[0]):
            pic.paint([q], POOL1, 0)
    rr = ((t * 2) % 1) * 20 + 26
    for k in range(32):
        a = k / 32 * D.TAU
        q = (round(cx + math.cos(a) * rr * 0.9), round(FY - 5 + math.sin(a) * rr * 0.2))
        if q in pc and k % 3:
            pic.paint([q], POOL1, 1)
    for (rx_, h) in ((-34, 11), (-32, 8), (33, 10), (35, 7)):        # reeds with cattails
        for y in range(FY - 5 - h, FY - 3):
            pic.px[(cx + rx_, y)] = (REED, 2 if y > FY - 5 - h + 2 else 4)
            pic.part[(cx + rx_, y)] = 10 ** 5
        solid1(pic, D.ell(cx + rx_, FY - 6 - h, 1, 1.8), P(0.06, 0.55, 0.45))
    for (px_, py) in ((-26, 1), (25, 2)):
        solid1(pic, D.ell(cx + px_, FY + py - 5, 3.5, 1.5), PAD)
    side = view == 'right'
    ox_ = -3 if side else 0
    # the coil: a big ring in the water, a smaller one stacked on it
    coil_ring(pic, cx + ox_, FY - 9 - heave, 22, 7, 6.5, WYRMBD, math.pi, 2 * math.pi, wl, True, False)   # far half, low ring
    coil_ring(pic, cx + ox_ + 1, FY - 19 - heave, 15, 5, 5.8, WYRMBD, math.pi, 2 * math.pi, None, True, False)  # far half, high ring
    # the tail, trailing off the low ring across the water
    tail = D.bez((cx + ox_ - 20, FY - 6), (cx + ox_ - 30, FY - 4), (cx + ox_ - 38, FY - 9), 8)
    tc = solid1(pic, {q: b for q, b in D.tube(tail, 4.5, 1.2).items() if q[1] <= wl + 1}, WYRMB)
    tp = tail[-1]
    ribbed_fin(pic, [(tp[0] + 2, tp[1] - 1), (tp[0] - 4, tp[1] - 7), (tp[0] - 3, tp[1] + 1), (tp[0] + 1, tp[1] + 2)], FIN1, 4)
    coil_ring(pic, cx + ox_, FY - 9 - heave, 22, 7, 6.5, WYRMB, 0, math.pi, wl, False, True)            # near half, low ring
    # the neck: rising out of the top ring in an S
    lean = snap * 7
    if side:
        neck = D.bez((cx + ox_ + 8, FY - 17 - heave), (cx + ox_ - 6 - lean * 0.4, FY - 36), (cx + 12 + lean, FY - 48 + abs(snap) * 4 + sway), 12)
    elif view == 'down':
        neck = D.bez((cx + 4, FY - 17 - heave), (cx - 10 + sway, FY - 32), (cx + sway, FY - 50 + snap * 6), 12)
    elif view == 'dr':
        neck = D.bez((cx + 5, FY - 17 - heave), (cx - 8 + sway, FY - 32), (cx + 6 + sway + lean * 0.6, FY - 48 + snap * 5), 12)
    elif view == 'ur':
        neck = D.bez((cx - 3, FY - 17 - heave), (cx + 9 + sway, FY - 33), (cx + 5 + sway, FY - 51 - snap * 3), 12)
    else:
        neck = D.bez((cx - 4, FY - 17 - heave), (cx + 10 + sway, FY - 32), (cx + sway, FY - 50 - snap * 3), 12)
    coil_ring(pic, cx + ox_ + 1, FY - 19 - heave, 15, 5, 5.8, WYRMB, 0, math.pi, None, False, True)    # near half, high ring
    if view not in ('down',):                                         # spines down the back of the neck
        for k, a in enumerate(neck[1:-2]):
            if k % 2 == 0:
                bx = a[0] - (5 if side else 4 if view == 'dr' else 2 if view == 'ur' else 0)
                solid1(pic, D.poly([(bx - 1.6, a[1] + 1), (bx + 1.6, a[1] + 1), (bx - (3 if side or view == 'dr' else 0), a[1] - 4)]), SPINE)
    nc = solid1(pic, D.tube(neck, 6, 4.6), WYRMB)
    scales(pic, nc, WYRMB)
    if view not in ('up', 'ur'):                                      # the belly up the front of the neck
        for k, (x, y) in enumerate(neck[:-1]):
            off = 3 if side else 2 if view == 'dr' else 0
            for d in range(-2, 3):
                q = (round(x + off + (d if not side else 0)), round(y + (d if side else 0)))
                if q in nc:
                    pic.paint([q], BELLY3, 3 if (q[1] % 3 == 0) else 1)
    hx, hy = round(neck[-1][0]), round(neck[-1][1])
    if side:
        # crest frill, horns, then the head: skull, long snout, a hinged jaw, teeth, a brow over a glowing eye
        ribbed_fin(pic, [(hx - 4, hy - 4), (hx - 14, hy - 12), (hx - 17, hy - 4), (hx - 13, hy + 3), (hx - 5, hy + 4)], FIN1, 2)
        for bx, L in ((hx - 1, 10), (hx + 4, 8)):
            hc_ = solid1(pic, D.tube(D.bez((bx, hy - 6), (bx - 4, hy - 11), (bx - L, hy - 12), 5), 1.8, 0.5), HORN1)
            for q in hc_:
                if (q[0] + q[1]) % 2 == 0:
                    pic.paint([q], HORN1, 3)
        hinge = (hx + 1, hy + 3)
        J = lambda q: rot(q, hinge, o * 0.5)
        if o:
            solid1(pic, D.poly([hinge, (hx + 20, hy + 1), J((hx + 19, hy + 5)), J((hx + 2, hy + 7))]), P(0.97, 0.6, 0.55))
            solid1(pic, D.ell(*J((hx + 9, hy + 6)), 4, 1.4), P(0.95, 0.45, 0.75))          # its tongue
        jc = solid1(pic, D.poly([J((hx - 1, hy + 3)), J((hx + 18, hy + 4)), J((hx + 17, hy + 8)), J((hx + 1, hy + 9))]), WYRMB)
        for q in jc:
            if (q[0], q[1] + 1) not in jc or (q[0], q[1] + 2) not in jc:
                pic.paint([q], BELLY3, 2)
        for k in range(3):                                            # cheek spikes
            solid1(pic, D.poly([(hx - 3 + k * 3, hy + 3), (hx - 1 + k * 3, hy + 3), (hx - 4 + k * 3, hy + 8)]), SPINE)
        skull = solid1(pic, D.ell(hx + 2, hy - 1, 9, 6.5) | D.poly([(hx + 4, hy - 6), (hx + 12, hy - 5), (hx + 18, hy - 3),
                                                                   (hx + 21, hy - 1), (hx + 21, hy + 2), (hx + 17, hy + 3), (hx + 4, hy + 4)]).keys() and
                       set(D.ell(hx + 2, hy - 1, 9, 6.5)) | set(D.poly([(hx + 4, hy - 6), (hx + 12, hy - 5), (hx + 18, hy - 3),
                                                                       (hx + 21, hy - 1), (hx + 21, hy + 2), (hx + 17, hy + 3), (hx + 4, hy + 4)])), WYRMB)
        scales(pic, skull, WYRMB)
        for k in range(5, 18):                                        # the ridge down its snout, lit
            q = (hx + k, hy - 5 + (k * 4) // 17)
            if q in skull:
                pic.paint([q], WYRMB, 1)
        for k in range(4, 20, 3):
            pic.px[(hx + k, hy + 3)] = (None, (244, 238, 220))
            if o:
                q = J((hx + k - 1, hy + 4))
                pic.px[(round(q[0]), round(q[1]))] = (None, (244, 238, 220))
        pic.px[(hx + 19, hy - 1)] = (WYRMB, 4)
        for k in range(0, 9):
            pic.px[(hx + 3 + k, hy - 5 + (1 if k > 5 else 0))] = (WYRMB, 4)
        ember1(pic, [(hx + 7, hy - 3), (hx + 8, hy - 3), (hx + 9, hy - 3)])
        for g in range(3):
            for d in range(4):
                pic.px[(hx - 5 + g * 2, hy - 2 + d)] = (WYRMB, 4)
        for k in range(5):
            q = J((hx + 13 - k // 3, hy + 9 + k))
            pic.px[(round(q[0]), round(q[1]))] = (FIN1, 2)
            pic.part[(round(q[0]), round(q[1]))] = 10 ** 5
    elif view in ('dr', 'ur'):
        _wyrm_head34(pic, hx, hy, view == 'dr', o)
    else:
        for s_ in (-1, 1):
            ribbed_fin(pic, [(hx + s_ * 7, hy - 3), (hx + s_ * 18, hy - 10), (hx + s_ * 17, hy - 1), (hx + s_ * 13, hy + 4), (hx + s_ * 7, hy + 3)], FIN1, 3 + s_)
            hc_ = solid1(pic, D.tube(D.bez((hx + s_ * 4, hy - 6), (hx + s_ * 8, hy - 12), (hx + s_ * 10, hy - 16), 5), 1.8, 0.5), HORN1)
            for q in hc_:
                if (q[0] + q[1]) % 2 == 0:
                    pic.paint([q], HORN1, 3)
        for s_ in (-1, 1):                                            # cheek spikes
            for k in range(2):
                solid1(pic, D.poly([(hx + s_ * (8 + k * 2), hy + 1 + k * 2), (hx + s_ * (8 + k * 2), hy + 3 + k * 2), (hx + s_ * (14 + k * 2), hy + 4 + k * 3)]), SPINE)
        hc = solid1(pic, D.ell(hx, hy, 10, 7.5), WYRMB)
        scales(pic, hc, WYRMB)
        for k in range(-6, 3):                                        # a crest ridge over the brow (seen from the front)
            solid1(pic, D.poly([(hx - 1, hy + k), (hx + 1, hy + k), (hx, hy + k - 2)]), SPINE) if k % 3 == 0 and view == 'down' else None
        if view == 'up':                                              # from behind: spines down the back of its head
            for k in range(-5, 7, 3):
                solid1(pic, D.poly([(hx - 1.5, hy + k + 1), (hx + 1.5, hy + k + 1), (hx, hy + k - 2)]), SPINE)
        if view == 'down':
            sn = solid1(pic, D.ell(hx, hy + 5, 7, 4), WYRMB)                # the snout toward us
            if o:
                solid1(pic, D.ell(hx, hy + 6, 5.5, 3), P(0.97, 0.6, 0.55))
                solid1(pic, D.ell(hx, hy + 7, 2.5, 1.2), P(0.95, 0.45, 0.75))
                for k in (-4, -2, 2, 4):
                    pic.px[(hx + k, hy + 4)] = (None, (244, 238, 220))
                    pic.px[(hx + k + (1 if k < 0 else -1), hy + 8)] = (None, (244, 238, 220))
            else:
                for k in range(-5, 6):
                    pic.px[(hx + k, hy + 6)] = (WYRMB, 4)
                for k in (-4, 4):
                    pic.px[(hx + k, hy + 7)] = (None, (244, 238, 220))
            pic.px[(hx - 2, hy + 3)] = (WYRMB, 4)
            pic.px[(hx + 2, hy + 3)] = (WYRMB, 4)
            for s_ in (-1, 1):
                for k in range(4):
                    pic.px[(hx + s_ * 3 + s_ * (k // 2), hy - 4 + (1 if k > 1 else 0))] = (WYRMB, 4)
                for k in range(5):
                    pic.px[(hx + s_ * 6, hy + 8 + k)] = (FIN1, 2)
                    pic.part[(hx + s_ * 6, hy + 8 + k)] = 10 ** 5
            ember1(pic, [(hx - 4, hy - 2), (hx - 3, hy - 2), (hx - 5, hy - 2)])
            ember1(pic, [(hx + 4, hy - 2), (hx + 3, hy - 2), (hx + 5, hy - 2)])
    # foam where the coil meets the water, slime dripping
    from lib.draw2d import _h
    for k in range(48):                                               # foam where the coil meets the water
        a = k / 48 * math.pi
        q = (round(cx + ox_ + math.cos(a) * (24 + _h(k, i, 3) * 2)), round(wl + 1 + math.sin(a) * 2.5))
        if _h(k // 2, i // 2, 5) > 0.35:
            pic.px[q] = (None, (226, 240, 232) if _h(k, 1, 6) > 0.5 else (170, 206, 196))
    for k in range(2):
        q = (t * 2 + k / 2) % 1
        a = neck[3 + k * 4]
        pic.emit({(round(a[0]) + 6, round(a[1] + q * 8)): (150, 210, 170)})
    return pic


wyrm1.diagonals = True


def bog_wyrm():
    return small(wyrm1, (192, 164, 96, 156), [('idle', 8, 130), ('snap', 8, 80)])


HAND['bog-wyrm'] = bog_wyrm


# ---- the Lost Caravan
WOOD1, CANVAS1, PATCH1, HAND1, IRON1 = P(0.08, 0.5, 0.62), P(0.72, 0.12, 0.85), P(0.6, 0.55, 0.85), P(0.72, 0.35, 0.55), P(0.7, 0.08, 0.45)
VOID1 = P(0.75, 0.4, 0.14)


def wheel1(pic, x, y, r, roll, pal):
    """A cart wheel: an iron tyre, a wooden rim, six spokes turning, a hub."""
    solid1(pic, D.ell(x, y, r, r), IRON1)
    rim = {q for q in D.ell(x, y, r - 1, r - 1)}
    inner = {q for q in D.ell(x, y, r - 2.6, r - 2.6)}
    solid1(pic, rim, pal)
    for q in inner:
        pic.px[q] = (VOID1, 1)                                     # the gaps between the spokes
    for k in range(3):
        a = roll + k * math.pi / 3
        for q in D.line((round(x - math.cos(a) * (r - 1.5)), round(y - math.sin(a) * (r - 1.5))),
                        (round(x + math.cos(a) * (r - 1.5)), round(y + math.sin(a) * (r - 1.5)))):
            if q in rim:
                pic.px[q] = (pal, 1)
    solid1(pic, D.ell(x, y, 1.4, 1.4), IRON1)


def edge_wheel(pic, x, y, r, pal):
    solid1(pic, D.ell(x, y, 2.2, r, p=2.6), IRON1)
    solid1(pic, D.ell(x, y, 1.4, r - 1, p=2.6), pal)


def hand1(pic, base, tip, pal):
    """A grasping hand on a thin arm: a palm and three fingers."""
    solid1(pic, D.tube([base, tip], 1.2, 1.1), pal)
    dx, dy = tip[0] - base[0], tip[1] - base[1]
    L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L
    m = set(D.ell(tip[0], tip[1], 1.8, 1.6))
    for k in (-1, 0, 1):
        a = math.atan2(uy, ux) + k * 0.55
        m |= set(D.line((round(tip[0]), round(tip[1])), (round(tip[0] + math.cos(a) * 3.2), round(tip[1] + math.sin(a) * 3.2))))
    solid1(pic, m, HAND1)


def planks(pic, cells, pal, every=4, horiz=False):
    for (x, y), b in cells.items():
        if (y if horiz else x) % every == 0:
            pic.paint([(x, y)], pal, min(4, b + 1))
        elif ((x * 7 + y * 3) % 11 == 0):
            pic.paint([(x, y)], pal, min(4, b + 1))                  # grain


def patch1(pic, x, y, w, h):
    c = solid1(pic, D.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)]), PATCH1)
    for q in c:
        if (q[0] - x) in (0, w - 1) and (q[1] - y) % 2 == 0 or (q[1] - y) in (0, h - 1) and (q[0] - x) % 2 == 0:
            pic.px[q] = (PATCH1, 0)                                  # stitches


def lantern(pic, x, y, t):
    solid1(pic, D.poly([(x - 1.5, y), (x + 1.5, y), (x + 1.5, y + 3), (x - 1.5, y + 3)]), IRON1)
    glow = (255, 200, 110) if int(t * 8) % 3 else (255, 170, 80)
    pic.emit({(x, y + 1): glow, (x - 1, y + 1): (255, 150, 60), (x, y + 2): (255, 150, 60)})


WOOD1, CANVAS1, PATCH1, HAND1, IRON1 = P(0.08, 0.5, 0.62), P(0.12, 0.14, 0.88), P(0.6, 0.55, 0.85), P(0.74, 0.3, 0.62), P(0.65, 0.12, 0.5)
ROPE1 = P(0.1, 0.4, 0.75)


def wheel_e(pic, x, y, rx, ry, roll, pal):
    """A cart wheel seen at an angle: an iron tyre, a wooden rim, three spokes turning, a hub, all squashed to rx."""
    solid1(pic, D.ell(x, y, rx, ry), IRON1)
    rim = set(D.ell(x, y, rx - 0.8, ry - 1))
    inner = set(D.ell(x, y, max(0.6, rx - 2), ry - 2.4))
    solid1(pic, rim, pal)
    for q in inner:
        pic.px[q] = (VOID1, 1)
    for k in range(3):
        a = roll + k * math.pi / 3
        for q in D.line((round(x - math.cos(a) * (rx - 1)), round(y - math.sin(a) * (ry - 1.5))),
                        (round(x + math.cos(a) * (rx - 1)), round(y + math.sin(a) * (ry - 1.5)))):
            if q in rim:
                pic.px[q] = (pal, 1)
    solid1(pic, D.ell(x, y, max(0.8, rx * 0.25), 1.3), IRON1)


def caravan34(pic, view, t, i, cx, FY, lurch, roll, rk):
    """The Lost Caravan turned three-quarters: toward us and right (its side and its dark front with the hands) or
    away and right (its side and its puckered back)."""
    toward = view == 'dr'
    d = round(lurch * 3)
    if toward:
        nb0, nb1 = (cx - 17, FY - 18), (cx + 9 + d, FY - 8)          # the near bottom edge, back to front
        far = (7, -4)
    else:
        nb0, nb1 = (cx - 11, FY - 8), (cx + 15 + d, FY - 18)          # back (near us) to front (away)
        far = (-7, -4)
    at = lambda u, h=0, w=0: (nb0[0] + (nb1[0] - nb0[0]) * u + far[0] * w, nb0[1] + (nb1[1] - nb0[1]) * u + far[1] * w - h + (rk if u < 0.5 else 0))   # noqa: E731
    for u in (0.2, 0.78):                                             # the far wheels, behind
        x, y = at(u, -2, 1)
        wheel_e(pic, x, y, 3.2, 6, roll, WOOD1.darker(0.3))
    if not toward:                                                    # the shafts go off the front, away from us
        for w in (0.15, 0.85):
            solid1(pic, D.cap(at(1, 1, w), (at(1, 1, w)[0] + 12, at(1, 1, w)[1] - 6), 0.9, 0.8), WOOD1.darker(0.25))
    # the bed: its side face and its end
    side = solid1(pic, D.poly([at(0), at(1), at(1, 5), at(0, 5)]), WOOD1)
    planks(pic, side, WOOD1, 4)
    end_u = 1 if toward else 0
    endf = solid1(pic, D.poly([at(end_u), at(end_u, 0, 1), at(end_u, 5, 1), at(end_u, 5)]), WOOD1)
    planks(pic, endf, WOOD1, 3, True)
    # the canvas: hoop after hoop along the length, a dome in three-quarters, its hem torn
    dome = set()
    for k in range(13):
        u = k / 12
        x, y = at(u, 5, 0.5)
        dome |= set(D.ell(x, y - 8, 6.5, 10))
    dome = {q for q in dome if q[1] <= max(at(0, 5)[1], at(1, 5)[1]) + 1}
    cc = solid1(pic, dome, CANVAS1)
    for u in (0.25, 0.5, 0.75):                                       # the hoops showing through
        x, y = at(u, 5, 0.5)
        for q in D.ell(x, y - 8, 6.5, 10).keys():
            if q in cc and abs(q[0] - (x - 4)) < 1 and q[1] < y - 2:
                pic.paint([q], CANVAS1, 3)
    for k, u in enumerate((0.35, 0.62)):
        x, y = at(u, 11, 0.1)
        patch1(pic, round(x), round(y), 3, 3)
    for u in (0.3, 0.7):                                              # rope ties
        a = at(u, 16, 0.1)
        b = at(u + 0.05, 5, 0)
        solid1(pic, D.cap(a, b, 0.6, 0.6), ROPE1)
    if toward:
        # its front end: the opening, dark, eyes, hands reaching out toward us and to the right
        fx, fy = at(1, 5, 0.5)
        solid1(pic, D.ell(fx + 1, fy - 8, 4, 7.5), VOID1)
        for (ex, ey) in ((0, -11), (2, -7), (-1, -5)):
            pic.emit({(round(fx + ex), round(fy + ey)): (255, 210, 120)})
        for k in range(3):
            ph = D.TAU * t + k * 1.7
            base = (fx + 2, fy - 11 + k * 3)
            reach = 4 + 1.5 * math.sin(ph) + lurch * 5
            hand1(pic, base, (base[0] + reach, base[1] + reach * 0.5 + (k - 1)), PATCH1 if k == 1 else HAND1)
        lantern(pic, round(fx + 3), round(fy - 17), t)
        for w in (0.15, 0.85):                                        # the shafts, empty, toward us
            a = at(1, 1, w)
            solid1(pic, D.cap(a, (a[0] + 13, a[1] + 6), 0.9, 1), WOOD1)
        a = at(1, 1, 0.5)
        solid1(pic, {q for q in D.ell(a[0] + 13, a[1] + 6, 3.5, 2) if q not in D.ell(a[0] + 13, a[1] + 6, 2, 0.8)}, ROPE1)
    else:
        # its back end, near us: puckered to a drawstring, a crate lashed on
        bx, by_ = at(0, 5, 0.5)
        back = {q for q in D.ell(bx - 1, by_ - 8, 6, 10) if q[1] <= by_}
        bc = solid1(pic, back, CANVAS1)
        for k in range(7):
            a = math.pi + k / 6 * math.pi
            pic.paint([q for q in D.line((round(bx - 1), round(by_ - 9)), (round(bx - 1 + math.cos(a) * 6), round(by_ - 9 + math.sin(a) * 10))) if q in bc], CANVAS1, 3)
        solid1(pic, D.ell(bx - 1, by_ - 9, 1.5, 1.5), ROPE1)
        cr = solid1(pic, D.poly([(bx - 5, by_ - 3), (bx + 3, by_ - 3), (bx + 3, by_ + 3), (bx - 5, by_ + 3)]), WOOD1)
        planks(pic, cr, WOOD1, 3, True)
    for u in (0.2, 0.78):                                              # the near wheels
        x, y = at(u, -2, 0)
        wheel_e(pic, x, y, 3.6, 6.5, roll, WOOD1)


def caravan1(view, anim, t, i):
    W, H, cx, FY = 88, 60, 44, 56
    pic = D.Pic(W, H)
    lurch = [0.3, 0.7, 1.0, 1.0, 0.6, 0.3, 0.1, 0][i] if anim == 'attack' else 0.0
    roll = D.TAU * t / 3 if anim == 'walk' else 0.0
    rk = round(math.sin(D.TAU * t * 2)) if anim == 'walk' else 0
    dx = round(lurch * 4)
    if view in ('dr', 'ur'):
        caravan34(pic, view, t, i, cx, FY, lurch, roll, rk)
        return pic
    if view == 'right':
        for wx in (-13, 12):
            wheel1(pic, cx + wx + 2 + dx, FY - 7, 7, roll + 0.4, WOOD1.darker(0.3))
        crate = solid1(pic, D.poly([(cx - 28 + dx, FY - 23 + rk), (cx - 19 + dx, FY - 23 + rk), (cx - 19 + dx, FY - 13 + rk), (cx - 28 + dx, FY - 13 + rk)]), WOOD1)
        planks(pic, crate, WOOD1, 3, True)
        bed = solid1(pic, D.poly([(cx - 21 + dx, FY - 15 + rk), (cx + 19 + dx, FY - 15), (cx + 19 + dx, FY - 10), (cx - 21 + dx, FY - 10 + rk)]), WOOD1)
        planks(pic, bed, WOOD1, 5)
        cov = {q for q in D.ell(cx - 1 + dx, FY - 15 + rk, 21, 16, p=2.5) if q[1] < FY - 14 + rk}
        cov |= {(x, FY - 14 + rk + (1 if (x // 2) % 2 else 0)) for x in range(cx - 21 + dx, cx + 20 + dx)}   # the torn hem
        cc = solid1(pic, cov, CANVAS1)
        for hx in (-12, -1, 10):                                     # hoops, and folds between them
            pic.paint([q for q in cc if q[0] == cx + hx + dx], CANVAS1, 3)
            pic.paint([q for q in cc if q[0] == cx + hx + 5 + dx and q[1] > FY - 26 + rk], CANVAS1, 3)
        patch1(pic, cx - 16 + dx, FY - 24 + rk, 4, 3)
        patch1(pic, cx + 3 + dx, FY - 28 + rk, 5, 3)
        patch1(pic, cx + 12 + dx, FY - 21 + rk, 3, 4)
        for rx in (-15, 6):                                          # rope ties down the canvas
            solid1(pic, D.cap((cx + rx + dx, FY - 27 + rk), (cx + rx + 3 + dx, FY - 12 + rk), 0.6, 0.6), ROPE1)
        solid1(pic, D.ell(cx + 19 + dx, FY - 20 + rk, 3, 7), VOID1)  # the opening, dark, full of eyes
        for (ex, ey) in ((19, -24), (20, -19), (18, -16)):
            pic.emit({(cx + ex + dx, FY + ey + rk): (255, 210, 120)})
        for k in range(3):                                           # hands reaching out of it
            ph = D.TAU * t + k * 1.7
            reach = 5 + 2 * math.sin(ph) + lurch * 7
            base = (cx + 21 + dx, FY - 24 + k * 4 + rk)
            hand1(pic, base, (base[0] + reach, base[1] + (k - 1) * 1.5 + math.sin(ph)), PATCH1 if k == 1 else HAND1)
        solid1(pic, D.cap((cx + 17 + dx, FY - 30 + rk), (cx + 23 + dx, FY - 31 + rk), 0.6, 0.6), IRON1)
        lantern(pic, cx + 23 + dx, FY - 30 + rk, t)
        for sd in (0, 1):                                            # the empty shafts and harness
            solid1(pic, D.cap((cx + 16 + dx, FY - 11 + sd), (cx + 36 + dx, FY - 6 + sd * 2 + rk), 0.9, 0.8), WOOD1.darker(0.3 * (1 - sd)))
        solid1(pic, {q for q in D.ell(cx + 35 + dx, FY - 6 + rk, 2.5, 3.5) if q not in D.ell(cx + 35 + dx, FY - 6 + rk, 1.2, 2.2)}, ROPE1)
        for wx in (-13, 12):
            wheel1(pic, cx + wx + dx, FY - 7, 7.5, roll, WOOD1)
        return pic
    for s in (-1, 1):
        edge_wheel(pic, cx + s * 19, FY - 8, 7, WOOD1.darker(0.3))
    if view == 'up':
        for s in (-1, 1):
            solid1(pic, D.cap((cx + s * 6, FY - 15), (cx + s * 7, FY - 26), 0.9, 0.8), WOOD1.darker(0.3))
    arch = {q for q in D.ell(cx, FY - 15 + rk, 17, 18, p=2.2) if q[1] < FY - 14}
    arch |= {(x, FY - 14 + rk + (1 if (x // 2) % 2 else 0)) for x in range(cx - 16, cx + 17)}
    ac = solid1(pic, arch, CANVAS1)
    pic.paint([q for q in ac if abs(math.hypot((q[0] - cx) / 17, (q[1] - FY + 15 - rk) / 18) - 0.88) < 0.06], CANVAS1, 3)
    if view == 'down':
        solid1(pic, {q for q in D.ell(cx, FY - 15 + rk, 11, 13, p=2.2) if q[1] < FY - 14}, VOID1)
        for (ex, ey) in ((-4, -22), (3, -22), (-7, -17), (6, -18), (0, -26)):     # too many eyes in the dark
            pic.emit({(cx + ex, FY + ey + rk): (255, 210, 120), (cx + ex + 1, FY + ey + rk): (255, 150, 60)})
        patch1(pic, cx + 9, FY - 30 + rk, 4, 3)
        patch1(pic, cx - 14, FY - 22 + rk, 3, 4)
        solid1(pic, D.cap((cx, FY - 33 + rk), (cx, FY - 31 + rk), 0.6, 0.6), IRON1)
        lantern(pic, cx, FY - 31 + rk, t)
    else:
        for k in range(9):                                           # puckered to a drawstring
            a = math.pi + k / 8 * math.pi
            pic.paint([q for q in D.line((cx, FY - 19 + rk), (round(cx + math.cos(a) * 15), round(FY - 19 + rk + math.sin(a) * 16))) if q in ac], CANVAS1, 3)
        solid1(pic, D.ell(cx, FY - 19 + rk, 2, 2), ROPE1)
        patch1(pic, cx - 11, FY - 27 + rk, 4, 3)
        patch1(pic, cx + 7, FY - 23 + rk, 3, 3)
        cr = solid1(pic, D.poly([(cx - 5, FY - 16), (cx + 5, FY - 16), (cx + 5, FY - 9), (cx - 5, FY - 9)]), WOOD1)
        planks(pic, cr, WOOD1, 3, True)
    bd = solid1(pic, D.poly([(cx - 17, FY - 15), (cx + 17, FY - 15), (cx + 17, FY - 9), (cx - 17, FY - 9)]), WOOD1)
    planks(pic, bd, WOOD1, 3, True)
    if view == 'down':
        for k in range(4):
            ph = D.TAU * t + k * 1.7
            base = (cx + (k - 1.5) * 4, FY - 18 + rk)
            hand1(pic, base, (base[0] + (k - 1.5) * 1.5, base[1] + 6 + math.sin(ph) + lurch * 6), PATCH1 if k == 1 else HAND1)
        for s in (-1, 1):
            solid1(pic, D.cap((cx + s * 6, FY - 10), (cx + s * 8, FY + 1), 0.9, 1), WOOD1)
        solid1(pic, {q for q in D.ell(cx, FY + 1, 4, 2) if q not in D.ell(cx, FY + 1, 2.5, 0.8)}, ROPE1)
    for s in (-1, 1):
        edge_wheel(pic, cx + s * 20, FY - 7, 7.5, WOOD1)
    return pic


caravan1.diagonals = True


def caravan():
    return small(caravan1, (176, 120, 88, 112), [('idle', 8, 120), ('walk', 8, 100), ('attack', 8, 80)])


HAND['caravan'] = caravan


# ---- the Colossus of the Long Night, drawn small with detail (the 4x orc was too smooth)
SMOKE1, SMOKE1D, SMOKE1L = P(0.73, 0.38, 0.48), P(0.74, 0.42, 0.32), P(0.72, 0.3, 0.66)
HORN2, IRON2, CLAW1 = P(0.08, 0.2, 0.85), P(0.65, 0.12, 0.5), P(0.1, 0.15, 0.9)
EMBERS = [(255, 240, 180), (255, 190, 90), (255, 130, 50), (200, 70, 30)]


def puffs(cells, r=2.2, every=3, seed=0):
    """Smoke: round puffs along the edge of a shape."""
    from lib.draw2d import _h
    m = set(cells)
    edge = [q for q in m if any((q[0] + a, q[1] + b) not in m for a, b in ((1, 0), (-1, 0), (0, -1)))]
    add = set()
    for (x, y) in edge:
        if (x * 5 + y * 3) % every == 0 and _h(x, y, seed) > 0.4:
            rr = r * (0.7 + 0.6 * _h(x, y, seed + 1))
            add |= set(D.ell(x, y, rr, rr))
    return m | add


def curl(pic, cells, pal, x, y, r, a0, span=3.6):
    """A smoke curl painted on a part: a lit arc with its shadow under it."""
    for j in range(int(r * span * 1.5)):
        a = a0 + j / (r * 1.5)
        rr = r * (1 - 0.45 * j / (r * span * 1.5))
        q = (round(x + math.cos(a) * rr), round(y + math.sin(a) * rr * 0.8))
        if q in cells:
            pic.paint([q], pal, 1)
            q2 = (q[0], q[1] + 1)
            if q2 in cells:
                pic.paint([q2], pal, 3)


def colossus1(view, anim, t, i):
    W, H, cx, FY = 96, 90, 48, 86
    pic = D.Pic(W, H)
    bob = round(math.sin(D.TAU * t) * 1.2)
    up = [0.3, 0.7, 1.0, 1.0, 0, 0, 0, 0][i] if anim == 'attack' else 0.0
    sl = [0, 0, 0, 0, 1.0, 1.0, 0.6, 0.2][i] if anim == 'attack' else 0.0
    by = FY + bob + (2 if sl > 0.5 else 0) - round(up * 2)
    side = view == 'right'
    tq = view in ('dr', 'ur')                                         # turned three-quarters to the right
    base = 'down' if view == 'dr' else 'up' if view == 'ur' else view
    near = -1 if view == 'dr' else 1                                  # which arm is nearer us when it turns
    sx_ = lambda s: cx + 2 + s * (18 if s == near else 12) if tq else cx + s * 17     # noqa: E731
    # the pool of smoke it rises from
    solid1(pic, puffs(D.ell(cx, FY - 3, 27, 5), 2.5, 3, 1), SMOKE1D)
    # the column, widening into the pool
    col = set(D.poly([(cx - 10, by - 30), (cx + 10, by - 30), (cx + 18, FY - 4), (cx - 18, FY - 4)]))
    colc = solid1(pic, puffs(col, 2.6, 4, 2), SMOKE1)
    for (x, y, r, a) in ((-8, -22, 4, 3.4), (6, -14, 5, 0.3), (-3, -10, 3, 1.8), (9, -26, 3, 2.6), (-12, -9, 3, 4.4)):
        curl(pic, colc, SMOKE1, cx + x * (0.7 if side else 1), by + y, r, a + t * 1.5)
    # arms: shoulder, a heavy forearm, a clawed fist with a broken shackle
    def arm(s, pal):
        shx = sx_(s) if not side else cx + (3 if s > 0 else -4)
        sh = (shx, by - 46)
        rest = (shx + (s * 4 if not side else 4), by - 22)
        over = (shx - (s * 3 if not side else 2), by - 68)
        ground = (cx + s * 12 + (5 if view == 'dr' else 0) if not side else cx + 20, FY - 6)
        hand = rest
        for tgt, w in ((over, up), (ground, sl)):
            hand = (hand[0] + (tgt[0] - hand[0]) * w, hand[1] + (tgt[1] - hand[1]) * w)
        el = ((sh[0] + hand[0]) / 2 + (s * 4 if not side else -3), (sh[1] + hand[1]) / 2)
        ac = solid1(pic, puffs(D.tube([sh, el, hand], 5, 6), 1.8, 4, 3 + s), pal)
        for k in range(3):                                         # ember runes down the forearm
            u_ = 0.3 + k * 0.2
            rx, ry = round(el[0] + (hand[0] - el[0]) * u_), round(el[1] + (hand[1] - el[1]) * u_)
            for (a_, b_) in ((0, 0), (1, 0), (0, 1)) if k % 2 else ((0, 0), (0, 1), (1, 1)):
                if (rx + a_, ry + b_) in ac:
                    pic.emit({(rx + a_, ry + b_): EMBERS[1 if (i + k) % 3 else 0]})
        sc = solid1(pic, D.poly([(hand[0] - 5, hand[1] - 3), (hand[0] + 5, hand[1] - 3), (hand[0] + 4, hand[1] + 1), (hand[0] - 4, hand[1] + 1)]), IRON2)
        for q in sc:
            if q[0] % 3 == 0:
                pic.paint([q], IRON2, 3)                           # the shackle's rivets
        solid1(pic, D.ell(hand[0], hand[1] + 4, 5.5, 4.5), pal)
        for k in (-1, 0, 1):                                       # claws
            solid1(pic, D.poly([(hand[0] + k * 3 - 1, hand[1] + 7), (hand[0] + k * 3 + 1, hand[1] + 7), (hand[0] + k * 3.4, hand[1] + 11)]), CLAW1)
        for k in range(2):                                         # a broken chain hanging off it
            pic.px[(round(hand[0] + s * 4), round(hand[1] + 2 + k * 2))] = (IRON2, 1 + k)
    if tq:
        arm(-near, SMOKE1D)                                           # the far arm, behind its chest
    if side:
        for k, (y0, L) in enumerate(((by - 50, 22), (by - 38, 26), (by - 24, 20))):     # smoke streaming off its back
            ph = (t + k * 0.3) % 1
            pts = [(cx - 8 - j * L / 6, y0 + math.sin(j * 0.9 + ph * D.TAU) * 2 - j * 0.6) for j in range(7)]
            tc = solid1(pic, puffs(D.tube(pts, 4.5 - k * 0.5, 1.2), 1.4, 4, 20 + k), SMOKE1D)
            curl(pic, tc, SMOKE1D, pts[3][0], pts[3][1], 2.5, ph * 6)
        far_p = solid1(pic, D.ell(cx - 4, by - 55, 6, 4, p=2.4), IRON2.darker(0.3))     # the far pauldron
        arm(-1, SMOKE1D)
        for k in range(6):                                                 # spines down its hunched back
            y = by - 54 + k * 5
            x = cx - 11 + abs(k - 2) * 0.8
            solid1(pic, D.poly([(x + 1, y - 2), (x + 1, y + 2), (x - 5 - (k % 2) * 2, y - 2)]), SMOKE1D)
    # the chest: a broad mass, cracked open over the ember heart
    chest = puffs(D.ell(cx + (2 if side or tq else 0), by - 42, 13 if side else 17 if tq else 19, 14), 2.6, 3, 4)
    cc = solid1(pic, chest, SMOKE1)
    for (x, y, r, a) in ((-12, -38, 3, 3.6), (11, -34, 3, 0.6)):
        curl(pic, cc, SMOKE1, cx + x * (0.6 if side else 1), by + y, r, a + t * 1.5)
    for (x0, y0, x1, y1) in ((-8, -48, -3, -44), (7, -50, 3, -45), (-4, -34, -1, -38), (5, -33, 2, -38)) if not side else ((4, -46, 8, -50), (4, -38, 8, -34)):
        for q in D.line((cx + x0, by + y0), (cx + x1, by + y1)):
            if q in cc:
                pic.paint([q], SMOKE1, 4)                          # smoke-dark seams
    if base != 'up':
        hx = cx + (9 if side else 6 if tq else 0)
        rift = set(D.poly([(hx - 2, by - 48), (hx + 2, by - 46), (hx + 1, by - 41), (hx + 3, by - 36), (hx - 2, by - 37), (hx - 1, by - 43)]))
        pulse = 1 if i % 4 < 2 else 0
        pic.emit({q: EMBERS[0] if abs(q[0] - hx) < 1 + pulse and abs(q[1] - by + 42) < 2 + pulse else EMBERS[1] if abs(q[1] - by + 42) < 4 else EMBERS[2] for q in rift})
        for (ddx, ddy) in ((-7, -5), (6, -6), (-6, 5), (7, 4), (0, 8)):            # glowing cracks spreading from it
            for k, q in enumerate(D.line((hx + ddx // 3, by - 42 + ddy // 3), (hx + ddx, by - 42 + ddy))):
                if q in cc:
                    pic.emit({q: EMBERS[2] if k > 2 else EMBERS[1]})
    # shoulders: great puffs of smoke
    for s in ((-1, 1) if not side else (1,)):
        sx = sx_(s) if not side else cx + 3
        solid1(pic, puffs(D.ell(sx, by - 52, 8, 6), 2, 3, 6 + s), SMOKE1L)
        pc = solid1(pic, D.ell(sx + (s * 1 if not side else 0), by - 54, 7, 4.5, p=2.4), IRON2)   # an iron pauldron
        for q in pc:
            if q[1] == by - 52 and q[0] % 2 == 0:
                pic.paint([q], IRON2, 0)                           # its rivets
            elif q[1] >= by - 51:
                pic.paint([q], IRON2, 3)
        solid1(pic, D.poly([(sx - 1.5, by - 57), (sx + 1.5, by - 57), (sx + s * 2 if not side else sx - 2, by - 64)]), CLAW1)   # a spike
    # a chain across the chest, over one shoulder
    if view != 'up' or True:
        a0, a1 = ((cx - 17, by - 52), (cx + 12, by - 26)) if not side else ((cx - 2, by - 52), (cx + 9, by - 28))
        for k, q in enumerate(D.line(a0, a1)):                       # heavy links, two pixels wide
            for dx_, b_ in (((0, 1), (1, 3)) if k % 4 < 2 else ((0, 3), (1, 0))):
                r = (q[0] + dx_, q[1])
                pic.px[r] = (IRON2, b_)
                pic.part[r] = 10 ** 5
            if k % 4 == 3:
                pic.px[(q[0] - 1, q[1])] = (IRON2, 4)
                pic.part[(q[0] - 1, q[1])] = 10 ** 5
    # the head, low between the shoulders, horned
    hx, hy = cx + (5 if side else 4 if view == 'dr' else 3 if view == 'ur' else 0), by - 60
    for s in ((-1, 1) if not side else (-1,)):
        hp = D.bez((hx + s * 5, hy - 3), (hx + s * 12, hy - 8), (hx + s * 11, hy - 16), 6) if not side else D.bez((hx - 3, hy - 4), (hx - 10, hy - 9), (hx - 13, hy - 4), 6)
        hc = solid1(pic, D.tube(hp, 2.2, 0.6), HORN2)
        for q in hc:
            if (q[0] + q[1]) % 3 == 0:
                pic.paint([q], HORN2, 3)                           # ridges
    head_m = puffs(D.ell(hx, hy, 8, 7), 1.6, 3, 8) if not side else \
        set(D.ell(hx, hy, 7, 7)) | set(D.ell(hx + 3, hy + 4, 5, 3)) | set(D.poly([(hx, hy - 4), (hx + 8, hy - 3), (hx + 7, hy)]))   # brow and jaw jut forward
    hcells = solid1(pic, head_m, SMOKE1)
    crown = D.poly([(hx - 7, hy - 4), (hx + 7, hy - 4), (hx + 7, hy - 6), (hx + 5, hy - 10), (hx + 3, hy - 6), (hx + 1, hy - 7),
                    (hx - 1, hy - 11), (hx - 3, hy - 6), (hx - 6, hy - 9), (hx - 7, hy - 6)]) if not side else \
        D.poly([(hx - 6, hy - 4), (hx + 5, hy - 4), (hx + 5, hy - 6), (hx + 3, hy - 9), (hx + 1, hy - 6), (hx - 2, hy - 10), (hx - 4, hy - 6), (hx - 6, hy - 6)])
    crc = solid1(pic, crown, IRON2)
    for q in crc:
        if q[1] == hy - 5:
            pic.paint([q], IRON2, 0 if q[0] % 3 else 3)
    pic.emit({(hx, hy - 5): (200, 120, 255)})                           # a dark gem
    if view == 'down':
        solid1(pic, D.ell(hx, hy + 1, 5, 4), SMOKE1D)
        pic.emit({(hx - 3, hy): EMBERS[0], (hx - 2, hy): EMBERS[1], (hx + 3, hy): EMBERS[0], (hx + 2, hy): EMBERS[1],
                  (hx - 1, hy + 3): EMBERS[2], (hx, hy + 3): EMBERS[1], (hx + 1, hy + 3): EMBERS[2]})
    elif view == 'dr':                                                # its face turned toward the right
        solid1(pic, D.ell(hx + 2, hy + 1, 4.5, 4), SMOKE1D)
        pic.emit({(hx - 1, hy): EMBERS[1], (hx + 4, hy): EMBERS[0], (hx + 5, hy): EMBERS[1],
                  (hx + 1, hy + 3): EMBERS[2], (hx + 2, hy + 3): EMBERS[1], (hx + 3, hy + 3): EMBERS[2]})
    elif side:
        for q in D.ell(hx + 4, hy, 2.6, 2.2):                                                                 # the hollow under the brow
            if q in hcells:
                pic.paint([q], SMOKE1, 4)
        for x in range(hx + 1, hx + 8):                                                                     # the brow's lit edge
            if (x, hy - 3) in hcells:
                pic.paint([(x, hy - 3)], SMOKE1, 1)
        for x in range(hx + 2, hx + 8):                                                                     # the line of the jaw
            if (x, hy + 2) in hcells:
                pic.paint([(x, hy + 2)], SMOKE1, 4)
        pic.emit({(hx + 4, hy): EMBERS[0], (hx + 5, hy): EMBERS[1],
                  (hx + 4, hy + 4): EMBERS[2], (hx + 5, hy + 4): EMBERS[1], (hx + 6, hy + 4): EMBERS[1], (hx + 7, hy + 4): EMBERS[2]})
        for k in (4, 6):
            pic.px[(hx + k, hy + 3)] = (CLAW1, 1)                                                              # teeth
    if tq:
        arm(near, SMOKE1)
    elif not side:
        for s in (-1, 1):
            arm(s, SMOKE1)
    else:
        arm(1, SMOKE1)
    # embers rising off it
    sp = {}
    for k in range(6):
        q = (t + k / 6) % 1
        sp[(round(cx - 20 + (k * 13) % 40), round(FY - 8 - q * 60))] = EMBERS[1 if k % 2 else 2]
    pic.emit(sp)
    if anim == 'attack' and i >= 4:                                 # the slam's ring of smoke
        r = [0, 0, 0, 0, 6, 11, 15, 18][i]
        for k in range(24):
            a = k / 24 * D.TAU
            q = (round(cx + (5 if view == 'dr' else 0) + math.cos(a) * r * 1.6), round(FY - 3 + math.sin(a) * r * 0.35))
            pic.px[q] = (SMOKE1L, 0)
            pic.part[q] = 10 ** 5
    return pic


colossus1.diagonals = True


def colossus():
    return small(colossus1, (192, 180, 96, 172), [('idle', 8, 150), ('attack', 8, 90)])


HAND['colossus'] = colossus
