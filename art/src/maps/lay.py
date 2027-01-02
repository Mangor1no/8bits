"""What the plan of every region lays out with: how wide its ways are, bridges, fences, piers and lamps, the few kinds of plants, washing lines, the tall grass that leads to the camps, what one finds
along the lanes, and the bushes that close a wood. Where all that stands is the plan's (maps/wickhaven.py, maps/mossback.py)."""
import json
import math
import os

import numpy as np
from PIL import Image
from scipy import ndimage

from maps import flora as F
from maps import goods
from maps import pieces as P
from maps.kit import SPRITES, named, noise, rgb, trim

# how wide what one walks on is: the roads from town to town, the paved streets, the lanes of the town, what feet have trodden to the camps, the path to a door. (Lio is 20 px broad)
ROAD, STREET, LANE, TRAIL, DOOR = 100, 92, 58, 50, 32


BLOOMS = [[F.blossoms(i + 10 * j, c, (5, 3, 4)[j] + i % 2) for j in range(3)] for i, c in enumerate((['#cc5f58', '#ec9a84'], ['#5e72bc', '#9cb2e2'], ['#dadae6', '#f6f4ee'], ['#d6963c', '#efc866'], ['#9c62b4', '#cf9edc'], ['#d892b0', '#f2ccda']))]
BLOOM = [b[0] for b in BLOOMS]
BUSH = [F.bush(i, big=b) for i, b in ((1, 1.0), (2, 0.86), (3, 1.0))]
DARK_BUSH = [F.bush(i, F.DEEP, b) for i, b in ((4, 1.0), (5, 0.9), (6, 0.8))]
SHRUB = [F.shrub(i) for i in (1, 2, 3)]
BROAD = [F.broad(i, big=b) for i, b in ((1, 1.0), (2, 1.0), (3, 0.88))]
SLIM = [F.slim(i) for i in (4, 5)]
ROSE = [F.broad(7, F.ROSE), F.broad(8, F.ROSE, 0.9)]
FIR = [F.fir(9), F.fir(10, tall=0.88), F.fir(11, tall=0.96)]
NIGHT = [F.broad(12, F.DEEP), F.broad(13, F.DEEP, 0.92)]                       # the broad trees of the deep wood
TUFT = [F.tuft(1), F.tuft(2), F.tuft(3, F.DEEP), F.tuft(4, F.DEEP)]
FERN = [F.fern(1), F.fern(2), F.fern(3, F.LEAF)]


def sheets():
    """Everybody who has been drawn (npc/cast.json)."""
    c = json.load(open(os.path.join(SPRITES, 'npc', 'cast.json')))
    return {p['sheet'] for p in c['companions'] + c['people']}


def house(L, h, x, base):
    """A house out in the country, with a light over its door. A strip of grass goes round it: no road and no yard runs under it, only the way up to each door
    ("House bugged out on the road", the user, 2027-01-01). What is to lie round it has to be laid before."""
    im = h['im']
    wide, deep = im.width - 14, h['deep']
    here = np.s_[base - deep - 26:base + 26, x - wide // 2 - 26:x + wide // 2 + 26]
    far = np.hypot(np.maximum(0, np.abs(L.X[here] - x) - wide / 2), np.maximum(0, np.maximum(base - deep - L.Y[here], L.Y[here] - base)))
    near = far < 13 + L.wobble[here] * 4 + L.ripple[here] * 1.5
    L.road[here] &= ~near
    L.trod[here] &= ~near
    was = L.road.copy()
    for dx in h['doors']:
        L.way([(x + dx, base), (x + dx, base + 24)], DOOR - 4, rough=1.5)
    L.paths |= L.road & ~was
    L.put(im, x, base, (im.width - 14, h['deep']), lit=P.PANES, what='house').update(roof=True, box=(50, 0))
    for dx, up in h['fires']:
        L.move('smoke', x + dx, base - up, foot=base + 1)
    for dx in h['doors'][:1]:
        L.lamp(x + dx, base - 2, 78, '#ffcc8c', strong=0.6)
    L.free[base - im.height + 10:base + 14, max(0, x - im.width // 2 - 10):x + im.width // 2 + 10] = True


def hill_starts(L):
    """Where the rock of a hill's side begins, a boulder and a bush stand: it doesn't rise out of the grass as a line."""
    for i, (x, y, side) in enumerate(L.starts):
        L.put(F.boulder(90 + i, 38, 32), x, y + 14, (30, 10))
        L.put(F.stone(96 + i, 22, 18), x + side * 22, y + 24, (16, 8))
        L.put((L.shrubs or DARK_BUSH)[i % 3], x - side * 24, y + 6, (34, 13))


def street_lamp(L, x, y):
    """It burns at night: its glass is alight, a glow is round its head, and its pool lies on the ground right under it."""
    L.put(P.lamp_post(), x, y, (6, 4), lit=P.LAMP_GLASS)
    L.lamp(x, y - 2, 94, up=51)


def banks(L, x0, x1, row, way, far=58):
    """At a bridge the river is just as broad as its arches are, and finds back from there to its own banks ("this part of the bridge is mismatched with the river bank"). `way`: up (-1) or down the map (1) from `row`."""
    mid = (x0 + x1) // 2
    for i in range(far):
        y = row + way * i
        if not 0 <= y < L.h or not L.water[y, mid - 8:mid + 9].any():
            break
        wet = np.nonzero(~L.water[y, max(0, mid - 160):mid - 8])[0], np.nonzero(~L.water[y, mid + 9:mid + 161])[0]           # its own banks there
        a, b = max(0, mid - 160) + (wet[0][-1] + 1 if len(wet[0]) else 0), mid + 9 + (wet[1][0] if len(wet[1]) else 152)
        k = i / far
        k = k * k * (3 - 2 * k)
        l, r = round(x0 * (1 - k) + a * k), round(x1 * (1 - k) + b * k)
        flow = L.flow[y, mid]
        L.water[y, min(a, l):max(b, r)] = False
        L.water[y, l:r] = True
        L.flow[y, l:r] = np.where(L.flow[y, l:r] == 0, flow, L.flow[y, l:r])


def bridge(L, x, y, long, wide):
    """A bridge from west to east, its middle at x, y, as wide as the way that runs over it. Its deck is paved as the streets are; whoever crosses walks before its far wall and behind its near one."""
    far, near = P.bridge(long)
    if L.plaka:                                                                   # (on the islands it has its coat of lime like everything else)
        from maps import islands
        far, near = islands.limed(far), islands.limed(near)
    x0, x1, top, foot = x - long // 2, x - long // 2 + long, y - wide // 2, y - wide // 2 + wide
    banks(L, x0 + 21, x1 - 21, foot + 6, 1, 58 + P.SIDE)
    banks(L, x0 + 21, x1 - 21, top - 8, -1, 58 + 24)
    L.put(far, x, top, None, form='flat', what='pier')
    L.put(near, x, foot + P.SIDE, None, form=8, what='pier')
    L.water[top - 8:foot + 6, x0 + 4:x1 - 4] = False
    L.free_way[top - 8:foot + 6, x0:x1] = True
    L.road[top - 8:foot + 6, x0 + 2:x1 - 2] = True
    L.cobble[top - 8:foot + 6, x0 + 2:x1 - 2] = True
    L.blocks += [[x0 + 3, top - 7, long - 6, 7], [x0 + 3, foot - 1, long - 6, 7]]


def planter(i):
    """A round tub of stone, full of flowers."""
    return goods.planter([BLOOMS[(i * 2 + j) % 6][j % 3] for j in range(3)], i)


class Room:
    """What stands in the town was put there by hand, but not on the streets: whoever would stand on one goes to the nearest place beside it."""
    def __init__(self, L, box=(1560, 860, 4420, 2560)):
        self.L, self.box = L, box
        self.look()

    def look(self):
        L, (x0, y0, x1, y1) = self.L, self.box
        full = (L.road | L.cobble | L.water | L.solid | L.face)[y0:y1, x0:x1]
        self.sum = np.pad(full.astype(np.int64).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        self.away = ndimage.distance_transform_edt(~(L.road | L.cobble)[y0:y1, x0:x1])
        from PIL import ImageDraw
        market = Image.new('1', (x1 - x0, y1 - y0))
        for q in L.places():
            ImageDraw.Draw(market).polygon([(x - x0, y - y0) for x, y in L._curve(q + q[:1])], fill=1)
        self.market = np.array(market)                                             # (the market place is there to be stood on)

    def near(self, x, y, wide, deep, gap=3, far=200, high=0, along=False, broad=0):
        """The place for a foot `wide` and `deep`, its middle at x and its lower edge at y, where no house stands before it, nor it before a house (`high` and `broad`: its picture). `along`: at the edge of a way."""
        if self.market[y - deep // 2 - self.box[1], x - self.box[0]]:
            return x, y
        dy, dx = np.mgrid[-far:far + 1:2, -far:far + 1:2]
        x0, y0, x1, y1 = self.box
        X, Y = np.clip(x + dx, x0 + wide + gap, x1 - wide - gap), np.clip(y + dy, y0 + deep + 2 * gap, y1 - gap - 1)
        dx, dy = X - x, Y - y
        x0, y0, bx, by = X - wide // 2 - gap - x0, Y - deep - gap - y0, wide + 2 * gap, deep + 2 * gap
        s = self.sum
        bad = s[y0 + by, x0 + bx] - s[y0, x0 + bx] - s[y0 + by, x0] + s[y0, x0] > 0
        for a, b, w, h in self.L.blocks + self.L.thin:
            if abs(a + w / 2 - x) < far + 120 and abs(b + h / 2 - y) < far + 120:
                bad |= (X - wide // 2 - gap < a + w) & (X + wide // 2 + gap > a) & (Y - deep - gap < b + h) & (Y + gap > b)
        for p in self.L.props:
            if p.get('roof'):
                half = max(wide, broad) // 2
                bad |= (X + half > p['pos'][0] - 3) & (X - half < p['pos'][0] + p['im'].width + 3) & (Y > p['pos'][1] + 6) & (Y - high < p['base'] - 4)
        if along:
            bad |= self.away[Y - self.box[1], X - self.box[0]] > 14
        d = np.hypot(dx, dy * 1.2) + bad * 1e6
        i = np.unravel_index(d.argmin(), d.shape)
        if d[i] > 1e5:
            print(f'    no room beside the street for what stands at ({x},{y})')
            return None
        return int(X[i]), int(Y[i])


def hang(L, inside, kind, x, y, w, h, ways=False):
    """A line between two poles, as near to (x, y) as there is room for all of it: it hides no door, and nothing stands before it. `ways`: it crosses a street, and then its poles stand on the grass
    beside it ("Stripped flag pole are placed onto road which looks annoying")."""
    no = ~inside | L.water | L.solid | L.face | (np.zeros_like(L.road) if ways else L.road | L.cobble)
    boxes = [(p['pos'][0], p['pos'][1], p['pos'][0] + p['im'].width, p['pos'][1] + p['im'].height) for p in L.props] + L.hung
    best, way = None, L.road | L.cobble

    def spans(cx, cy):
        return not any(way[cy - 9:cy + 7, int(cx + s * (w / 2 - 4.5)) - 8:int(cx + s * (w / 2 - 4.5)) + 9].any() for s in (-1, 1)) and way[cy - 4:cy + 1, cx - 24:cx + 25].all()
    for dy in range(-240, 241, 6):
        for dx in range(-260, 261, 6):
            far = math.hypot(dx, dy)
            if best and far >= best[0] or ways and not spans(x + dx, y + dy):
                continue
            a, b, c, e = x + dx - w // 2 - 4, y + dy - h - 4, x + dx + w // 2 + 4, y + dy + 6
            if not no[b:e, a:c].any() and not any(p < c and r > a and q < e and t > b for p, q, r, t in boxes) and not any(abs(door - x - dx) < w // 2 + 12 and base - 6 < y + dy < base + 74 for door, base in L.homes):
                best = far, x + dx, y + dy
    if best is None:
        print(f'    no room for {kind} at {x}, {y}')
        return
    far, x, y = best
    if far > 40:
        print(f'    {kind} moved {far:.0f} px, to {x}, {y}')
    L.move(kind, x, y)
    L.hung.append((x - w // 2 - 4, y - h - 4, x + w // 2 + 4, y + 6))
    L.footing(kind, x, y, w, 4)                                                       # (one walks through under it)


def rail(L, x0, x1, y, gap=()):
    """A fence from west to east, with gaps where a way goes through."""
    piece = goods.fence()
    for x in range(x0, x1, 32):
        if not any(a < x + 16 < b for a, b in gap):
            L.put(piece, x + 16, y, (32, 5), form='flat')


def posts_(L, x, y0, y1, gap=()):
    """And one from north to south."""
    piece = goods.fence_up()
    for y in range(y0, y1, 32):
        if not any(a < y + 16 < b for a, b in gap):
            L.put(piece, x, y + 32, (7, 32))['box'] = (32, piece.height - 26)


def pen(L, x0, y0, x1, y1, gate=None, wide=56):
    """A yard with a fence all round; `gate`: the middle of the gap in its southern side."""
    rail(L, x0, x1, y0)
    rail(L, x0, x1, y1, [(gate - wide / 2, gate + wide / 2)] if gate else ())
    posts_(L, x0, y0, y1)
    posts_(L, x1, y0, y1)


def patch(L, x, y, cols, rows, kinds, dx=17, dy=15):
    for j in range(rows):
        for i in range(cols):
            L.put(kinds[(i + j * 2) % len(kinds)], x + i * dx + (j % 2) * 4, y + j * dy, None)


def bed(L, x, y, rx, ry, kinds, seed=0, tall=None):
    """A flower bed as a gardener plants it: dark earth in a ring of stones, no corner anywhere, and the flowers close together in drifts, from left to right one kind and colour after the other. `kinds`: [(drawing, its
    colours), ...] (maps/carts.py); `tall`: what stands behind them all."""
    from maps import carts as C
    im, r = C.bed_ground(rx, ry, seed), np.random.default_rng(seed)
    L.stamp(im, x - im.width // 2, y - im.height // 2)
    here = np.s_[y - ry - 10:y + ry + 10, x - rx - 10:x + rx + 10]
    L.free[here] = True
    L.planted[here] |= np.hypot((L.X[here] - x) / (rx + 3), (L.Y[here] - y) / (ry + 3)) < 1
    L.beds.append((x, y, rx, ry))
    n = max(2, round(ry * 1.5 / 10) + 1)
    for j in range(n):
        v = -0.62 + 1.2 * j / (n - 1)                                            # (the stones before them stay free)
        half, draw = rx * math.sqrt(1 - v * v) - 14, tall if tall and j == 0 else None
        many = max(1, int(half * 2 / 20) + 1)
        for i in range(many):
            u = (i - (many - 1) / 2) * min(20, half * 2 / max(1, many - 1)) + r.uniform(-2, 2)
            f, ramp = draw or kinds[min(len(kinds) - 1, max(0, int(((u / rx + 1) / 2 + 0.07 * math.sin(j * 2.4 + seed)) * len(kinds))))]
            L.put(f(ramp, (i + j * 2 + seed) % 3), x + u, y + v * ry + 3, None)


def pier(L, x, y0, y1, wide=54):
    """Planks out over the water. They begin on the land and end on it, or out in the water, where one sees what bears them. It is a thing that lies over the water, not a piece of painted ground: that had been a bank of
    its own for the water, with a light shore along it and turf mirrored at its foot, and its posts had hung at its sides ("The wooden bay is bugged, fix it")."""
    x0, x1 = x - wide // 2, x + wide // 2
    dry = lambda y: not L.water[max(0, min(L.h - 1, y)), x0 - 3:x1 + 3].any()
    up = next((d for d in range(0, 70) if dry(y0 - d)), 0)
    down = next((d for d in range(0, 70) if dry(y1 + d)), None)
    y0, y1 = y0 - up - 4, y1 + (down + 5 if down is not None else 0)
    wet = L.water.copy()
    im = goods.jetty(y1 - y0, wide, down is None, x)
    q = L.put(im, x, y0 + im.height, None, form='flat', what='pier', sun=False)
    q['base'], q['wet'] = y0 + 2, True                                                 # (whoever walks on it is nearer than it)
    L.free_way[y0:y1, x0 + 3:x1 - 3] = True
    L.solid[y0:y1, x0:x1] = True
    for y in range(y0 + 26, y1 + 8, 46):
        for s in (-1, 1):
            px, py = x + s * (wide // 2 + 3), min(y1 + 9, y)
            if wet[min(L.h - 1, py), px - 3:px + 4].all():
                L.put(goods.pile(), px, py + 3, None, what='post')['wet'] = True


def beside(L, x, y, wide, deep):
    """The nearest place off the road, anywhere on the map."""
    return Room(L, (max(0, x - 260), max(0, y - 240), min(L.w - 1, x + 260), min(L.h - 1, y + 240))).near(x, y, wide, deep, 2, min(110, x - 12, y - 12)) or (x, y)


def people(folk, talkers):
    """Those who live there (`folk`), and who of them talks with company."""
    got, cast = [], sheets()
    for c in folk:
        who = c['sheet'].split('/')[-1][:-4]
        assert c['sheet'] in cast, who
        if who in talkers:                                                         # with company they talk, not only when Lio comes by
            c['chats'] = True
        got.append(c)
    return got


def groves(L, open_, seed=79, least=46, most=140, fill=(0.80, 1.0), between=(-30, 62, 82, 104)):
    """Where the groups of trees stand: in the middle of whatever lies open between the ways, the camps and the water, each as big as its place allows; between most of them there is room to run, and
    some grow together to a wood. `open_`: places [(x, y, rx, ry)] where none stand; `fill`: how much of its place a group takes; `between`: how far it is to the next one. Gives a field: over 0.63 a tree stands for sure, over 0.52 is the fringe with its shrubs and ferns. And the ground is a wood's ground where the trees are, nowhere else."""
    rng, s = np.random.default_rng(L.seed + seed), 8
    h, w = L.h // s, L.w // s
    Y, X = np.mgrid[0:h, 0:w] * s + s / 2.0
    space = L.room()[s // 2::s, s // 2::s][:h, :w].astype(np.float32)
    for x, y, rx, ry in open_:
        space = np.minimum(space, (np.hypot((X - x) / rx, (Y - y) / ry) - 1) * min(rx, ry))
    for x, y in L.spots:
        space = np.minimum(space, np.hypot(X - x, Y - y) - 30)
    rag, like = noise((h, w), 5, seed), noise((h, w), 12, seed + 1)
    field = np.zeros((h, w), np.float32)
    n = 0
    while n < 400:
        score = np.minimum(space, most + 40) + like * 46
        score[space < least - 12] = -1
        k = int(score.argmax())
        if score.flat[k] < 0:
            break
        x, y, r = float(X.flat[k]), float(Y.flat[k]), float(np.clip((space.flat[k] + 12) * rng.uniform(*fill), least, most))
        wide, deep = (1.24, 0.90) if rng.random() < 0.7 else (1.0, 1.08)
        e = np.hypot((X - x) / (r * wide), (Y - y) / (r * deep)) + (rag - 0.5) * 0.5
        field = np.maximum(field, np.clip(0.63 + (1 - e) * 0.42, 0, 1))
        space = np.minimum(space, np.hypot((X - x) / wide, (Y - y) / deep) - r - rng.choice(between))     # (the way between this one and the next)
        n += 1
    full = np.repeat(np.repeat(field, s, 0), s, 1)
    full = np.pad(full, ((0, L.h - full.shape[0]), (0, L.w - full.shape[1])), mode='edge')
    L.grove = (ndimage.gaussian_filter(full, 5) > 0.56) & ~L.water
    print(f'  {n} groups of trees, a wood\'s ground on {L.grove.mean():.1%} of the map')
    return field


def meadows(L, grounds, lairs, woods=lambda X, Y: np.zeros(X.shape, bool), dry_=0.585, tame=()):
    """The tall grass, on its grid. It stands in patches, closed and with round lobes, on open ground: more of them round the camps and along the lanes, so that they lead the way.
    Each patch is of one kind: green, now and then one that bears seeds, blue-green in the deep wood; and near the shadows it has turned violet.
    `woods`: where the deep wood is. `dry_`: the lower, the more of it bears seeds. `tame`: the grounds where no shadow lives."""
    from maps import grass
    (cw, ch), (rows, cols) = grass.CELL, L.tall.shape
    at = lambda a: a[ch // 2:rows * ch:ch, cw // 2:cols * cw:cw]
    no = L.road | L.cobble | L.water | L.face | L.solid | L.soil | L.stairs | L.lawn | L.town | L.cracked | L.planted | L.lagoon
    for x, y, w, h in L.blocks + L.thin:
        no[max(0, y - 2):y + h + 6, max(0, x - 4):x + w + 4] = True
    clear, lane = at(ndimage.distance_transform_edt(~no)), at(ndimage.distance_transform_edt(~L.trod))
    X, Y = np.meshgrid(np.arange(cols) * cw + cw / 2, np.arange(rows) * ch + ch / 2)
    big, rag, dry = noise((rows, cols), 7, 91), noise((rows, cols), 2, 92), noise((rows, cols), 24, 93)
    want = big * 0.86 + rag * 0.14 + 0.05 * np.exp(-((lane - 40) / 46) ** 2)
    near, inner = np.full((rows, cols), 9.0), np.zeros((rows, cols), bool)
    for name, x, y, r in [g[:4] for g in grounds] + [(None, x, y, 130) for _, x, y in lairs]:
        e = np.hypot((X - x) / r, (Y - y) / (r * 0.68))
        inner |= e < 1.08
        want += 0.13 * np.exp(-((e - 1.30) / 0.22) ** 2)
        near = np.minimum(near, 9 if name in tame else e)
    for x, y in L.spots:                                                           # nothing stands before what one should find
        inner |= np.hypot(X - x, (Y - y) * 1.3) < 30
    round_ = np.hypot(*np.mgrid[-2:3, -2:3]) < 2.6
    m = ndimage.binary_opening((want > 0.625) & (clear > 7) & (lane > 4) & ~inner, round_)
    m = ndimage.binary_closing(np.pad(m, 4), round_)[4:-4, 4:-4] & (clear > 7) & (lane > 4) & ~inner
    lab, n = ndimage.label(m)
    m &= np.bincount(lab.ravel())[lab] > 34                                        # no crumbs of it
    lab, n = ndimage.label(m)
    ids = np.arange(1, n + 1)
    mean = lambda a: np.concatenate([[0], ndimage.mean(a, lab, ids)])[lab]
    deep = ndimage.distance_transform_edt(np.pad(m, 1), (ch, cw))[1:-1, 1:-1]
    high = np.where(deep < 9, 0, np.where(rag < 0.52, 1, 2))
    kind = np.where(mean(woods(X, Y).astype(float)) > 0.5, 2, np.where(mean(dry) > dry_, 1, 0))
    own = np.concatenate([[0], np.random.default_rng(94).random(n)])[lab]
    kind = np.full_like(kind, 4) if L.lagoon.any() else kind                       # on the coast: marram
    kind = np.where((mean(near) < 1.5) & (own < 0.42), 3, kind)                     # (some of what stands round a camp of theirs)
    L.tall = np.where(m, 1 + kind * 3 + high, 0).astype(np.uint8)
    print(f'  tall grass on {m.mean():.1%} of the map: {n} patches, {m.sum()} clumps, ' + ', '.join(f'{((L.tall[m] - 1) // 3 == k).sum()} {q}' for k, q in enumerate(grass.KINDS)))


FLAT = {'fern', 'tuft', 'twig', 'blossoms'}


def marks(L, camp, who, tame=()):
    """What one finds along the lanes: feathers, or the marks of claws, say who lives ahead before he is seen. And at the lane's edge stand the shadows' posts, each in sight of the last, with a
    lantern that burns at night: they lead from one to the next up to the camp. `who`: {camp: goose, crow or claw}. No such posts where nobody of theirs lives (`tame`)."""
    from maps import campkit as C
    dark = ('#4a3a7a', '#2e2450', '#1c1634')
    goose, crow, claw = [C.feather(0), C.feather(1)], [C.feather(0, dark), C.feather(1, dark)], [C.claws()]
    what = {'goose': goose, 'crow': crow, 'claw': claw}
    count = 0
    for line in L.lanes:
        run = 0.0
        for (ax, ay), (bx, by) in zip(line, line[1:]):
            run += math.hypot(bx - ax, by - ay)
            c = min(camp, key=lambda c: math.hypot((bx - c.x) / c.rx, (by - c.y) / c.ry))
            e = math.hypot((bx - c.x) / c.rx, (by - c.y) / c.ry)
            if run < (40 if e < 1.8 else 54) or not 1.15 < e < 3.4:
                continue
            run, count = 0.0, count + 1
            side = 1 if count % 2 else -1
            nx, ny = -(by - ay), bx - ax
            n = max(1, math.hypot(nx, ny))
            ims = what.get(who.get(c.name))
            if ims:
                im = ims[count // 2 % len(ims)]
                x, y = bx + nx / n * side * 15, by + ny / n * side * 12
                here = np.s_[max(0, int(y) - 6):int(y) + 6, max(0, int(x) - 8):int(x) + 8]
                if not (L.water[here] | L.face[here] | L.solid[here] | L.stairs[here] | L.free_way[here]).any():         # (nor on a bridge)
                    L.stamp(im, int(x - im.width / 2), int(y - im.height / 2))
            if count % 3 == 0 and c.name not in tame:
                x, y = bx + nx / n * side * 37, by + ny / n * side * 33
                here = np.s_[max(0, int(y) - 12):int(y) + 8, max(0, int(x) - 14):int(x) + 14]
                before = any(abs(q['pos'][0] + q['im'].width / 2 - x) < q['im'].width / 2 + 11 and y - 58 < q['base'] < y + q['im'].height - 4 for q in L.props if q['what'] not in FLAT)
                if not (L.water[here] | L.face[here] | L.solid[here] | L.stairs[here] | L.road[here] | L.cobble[here]).any() and not before:       # (it hides nothing, and nothing hides it)
                    L.put(C.post(count, True), x, y, (8, 5), lit=C.warm)
                    L.lamp(x + 7, y, 46, '#ffc070', 30, 0.45)


def hedge(L, taken):
    """Bushes in the gaps that a wood is closed at: what one can't go through has to look like it."""
    shut = L.stops() & ~(L.water | L.face | L.solid | L.free | L.road | L.trod | L.cobble)
    for q in L.props:                                                              # what stands there fills its own place
        if q['pos'][1] + q['im'].height > q['base'] - 2:
            half = 15 if q.get('tree') else q['im'].width // 2
            x = q['pos'][0] + q['im'].width // 2
            shut[max(0, q['base'] - 14):q['base'] + 3, max(0, x - half):x + half] = False
    ys, xs = np.nonzero(ndimage.distance_transform_edt(shut, (1.4, 1)) > 6)
    rng, n = np.random.default_rng(L.seed + 113), 0
    for i in rng.permutation(len(ys)):
        x, y = int(xs[i]), int(ys[i]) + 5
        cx, cy = x // 32, y // 32
        if any(abs(x - a) < 27 and abs(y - b) < 17 for j in (-1, 0, 1) for k in (-1, 0, 1) for a, b in taken.get((cx + j, cy + k), ())):
            continue
        im = ((L.shrubs * 2)[:6] or DARK_BUSH + BUSH)[int(rng.integers(6))]
        if L.hides(im, x, y):
            continue
        taken.setdefault((cx, cy), []).append((x, y))
        L.put(im, x, y, (int(im.width * 0.86), 14))
        n += 1
    return n


def one_window(a):
    """Of all the glass in a picture, the panes of one window: somebody is still awake."""
    m = P.PANES(a)
    lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=3))
    if not n:
        return m
    low = max(range(1, n + 1), key=lambda i: ((lab == i) & m).sum() * (np.nonzero(lab == i)[0].mean() > a.shape[0] * 0.5))
    return m & (lab == low)


def grow(L, rng, woods, stony=lambda x, y: 0, floor=None, blooms=None, thick=0.63, flowers=0.86, reed=0.57, under=(), far=30):
    """What fills the rest, by rules (as maps/wickhaven.py, where they were found). A wood is no carpet: its trees stand in groups, close together, and between the groups lies open land, wide enough to run
    and to shake off whoever comes after one. A group stops one as a whole, and bushes fill its gaps, so one sees that there is no way through. No bush grows out in the open, and round the camps no trees do.
    `woods`: [(where(x, y), kinds, how far from trunk to trunk)], a place belongs to the first that says yes. `stony`: how likely a stone is. `under`: other bushes that grow where a wood is closed, [(picture, weight)]."""
    H, W = L.h, L.w
    near, group = noise((H // 8, W // 8), 9, 78 + L.seed), noise((H // 8, W // 8), 21, 79 + L.seed)
    at = lambda n, x, y: n[min(H // 8 - 1, max(0, int(y) // 8)), min(W // 8 - 1, max(0, int(x) // 8))]
    at_all = lambda n: np.repeat(np.repeat(n, 8, 0), 8, 1)[:H, :W]
    dark = lambda x, y: L.grove[min(H - 1, max(0, int(y))), min(W - 1, max(0, int(x)))]
    grown = lambda x, y: L.tall[min(L.tall.shape[0] - 1, max(0, int(y) // 8)), min(L.tall.shape[1] - 1, max(0, int(x) // 12))] > 0      # (the tall grass)
    room, taken = L.room(), {}
    ways = ndimage.distance_transform_edt(~(L.road | L.trod | L.cobble)).astype(np.float32)
    mine = lambda i: lambda x, y: woods[i][0](x, y) and not any(w[0](x, y) for w in woods[:i])

    def stand(where):                                                              # how likely a tree is: sure in the middle of a group, none far from it
        def f(x, y):
            if not dark(x, y) or not where(x, y):
                return 0
            d = ways[min(H - 1, max(0, int(y))), min(W - 1, max(0, int(x)))]
            return 0.96 if at(group, x, y) + 0.05 * math.exp(-((d - 84) / 32) ** 2) > thick else 0.012
        return f
    broad = dict(foot=(0.86, 14))                                                  # a bush or a stone stops one all across
    stones_ = {}
    bare = lambda x, y: not any(grown(x + i, y + j) for i in (-18, 0, 18) for j in (-4, 10, 26))                                            # (in it one would only see crumbs of a stone)
    stones = L.wood(lambda x, y: stony(x, y) if bare(x, y) and dark(x, y) and at(group, x, y) > 0.55 else 0, [(F.stone(1, 34, 28), 1), (F.stone(5), 1), (F.boulder(2, 48, 40), 0.3)], 74, room, taken=stones_, seed=40, off=10, **broad)
    taken.update({k: list(v) for k, v in stones_.items()})
    trees = sum(L.wood(stand(mine(i)), kinds, gap, room, taken=taken, seed=1 + i, off=20) for i, (_, kinds, gap) in enumerate(woods))
    trees += sum(L.wood(lambda x, y, i=i: 0.012 if not dark(x, y) and mine(i)(x, y) else 0, kinds, gap + 12, room, taken=taken, seed=60 + i, off=far) for i, (_, kinds, gap) in enumerate(woods))             # a few stand by themselves
    fill = {k: list(v) for k, v in stones_.items()}
    small = lambda f, kinds, gap, s, **k: L.wood(f, kinds, gap, room, taken=fill, seed=s, **k)
    for q in L.props:                                                              # nothing small grows into a trunk
        if q.get('tree'):
            fill.setdefault((int(q['pos'][0] + q['im'].width / 2) // 32, q['base'] // 32), []).append((q['pos'][0] + q['im'].width / 2, q['base']))
    among = lambda x, y: dark(x, y) and at(group, x, y) > 0.52
    bushes = hedge(L, fill)
    shut = ndimage.distance_transform_edt(~(L.stops() & ~(L.water | L.face | L.solid | L.free)), (1.4, 1))        # a shrub is a bush too, and stops one: it grows only where a wood is closed anyway
    bushes += small(lambda x, y: 0.5 if among(x, y) and shut[min(H - 1, int(y)), int(x)] < 6 else 0, [*((b, 1) for b in SHRUB), *under], 30, 12, off=9, foot=(0.86, 8))
    low = floor or [(FERN[0], 1), (FERN[1], 1), (F.twig(1), 0.6), (F.twig(2), 0.6), (F.stump(1), 0.25), (named('mushroom', trim(P.HOME(69, 595, 93, 620))), 0.25)]
    grass = small(lambda x, y: 0.30 if among(x, y) and not grown(x, y) else 0, low, 24, 13, off=6, block=False)
    drift = lambda x, y: at(near, x, y)
    grass += small(lambda x, y: 0.16 if not among(x, y) and not grown(x, y) else 0, [(TUFT[0], 2), (TUFT[1], 2), (FERN[2], 0.4)], 30, 14, off=5, block=False)
    many = 0
    for i, b in enumerate(blooms or BLOOMS):                                       # each kind has patches of its own
        many += small(lambda x, y, i=i: 0.80 if not among(x, y) and not grown(x, y) and drift(x + i * 640, y + i * 330) > flowers else 0, [(q, 1) for q in b], 22, 20 + i, off=5, block=False)
    n, deep = 0, ndimage.distance_transform_edt(L.water)
    pads, calm = [F.lily(i) for i in range(8)], (L.flow == 0) & L.water & (at_all(near) > 0.60)
    for y, x in zip(*np.nonzero((deep > 8) & (deep < 34) & calm & (rng.random((H, W)) < 0.0024))):          # lilies, in some still bays, a few beside each other
        if all(abs(x - a) > 13 or abs(y - b) > 8 for _, a, b in L.pads):
            L.pads.append((pads[n % 8], int(x) - 6, int(y) - 4))
            n += 1
    reeds, k = [F.reeds(i) for i in range(6)], 0
    for y, x in zip(*np.nonzero((deep > 1) & (deep < 5) & (at_all(group) > reed) & (rng.random((H, W)) < 0.012))):      # and reeds where it is shallow, in stands
        here = np.s_[max(0, y - 26):y + 26, max(0, x - 26):x + 26]
        if L.free_way[here].any() or L.trod[here].any() or L.cobble[here].any() or L.face[here].any() or any(abs(x - a) < 11 and abs(y - b) < 7 for a, b in fill.get(('reed', x // 64, y // 64), [])):
            continue
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                fill.setdefault(('reed', x // 64 + i, y // 64 + j), []).append((x, y))
        L.put(reeds[k % 6], int(x), int(y) + 2, None, form='flat')
        k += 1
    print(f'  {trees} trees, {bushes} bushes, {grass} ferns and tufts, {many} flowers, {stones} stones, {n} lilies, {k} stands of reed')


def undergrowth(L, rng, group, near, fill, room, floor, grass=None, blooms=None, much=lambda x, y: 0.83, bare=()):
    """What grows between and under the trees: bushes that close the gaps of a group, so that one sees that there is no way through; ferns and twigs on a wood's ground, tufts in the open, flowers in patches, each
    kind by itself (`much`: the lower, the more of them); lilies in the still bays and reeds where it is shallow. `group`, `near`: fields, a value for each 8 px (lay.groves, kit.noise); `fill`: where a trunk stands already; `bare`: [(x0, y0, x1, y1)], water that stays
    clear."""
    H, W = L.h, L.w
    at = lambda n, x, y: n[min(H // 8 - 1, max(0, int(y) // 8)), min(W // 8 - 1, max(0, int(x) // 8))]
    at_all = lambda n: np.repeat(np.repeat(n, 8, 0), 8, 1)[:H, :W]
    dark = lambda x, y: L.grove[min(H - 1, max(0, int(y))), min(W - 1, max(0, int(x)))]
    grown = lambda x, y: L.tall[min(L.tall.shape[0] - 1, max(0, int(y) // 8)), min(L.tall.shape[1] - 1, max(0, int(x) // 12))] > 0      # (the tall grass)
    small = lambda f, kinds, gap, s, **k: L.wood(f, kinds, gap, room, taken=fill, seed=s, **k)
    among = lambda x, y: dark(x, y) and at(group, x, y) > 0.52
    bushes = hedge(L, fill)
    shut = ndimage.distance_transform_edt(~(L.stops() & ~(L.water | L.face | L.solid | L.free)), (1.4, 1))        # a shrub is a bush too, and stops one: it grows only where a wood is closed anyway
    bushes += small(lambda x, y: 0.5 if among(x, y) and shut[min(H - 1, int(y)), int(x)] < 6 else 0, [(b, 1) for b in SHRUB], 30, 12, off=9, foot=(0.86, 8))
    under = small(lambda x, y: 0.30 if among(x, y) and not grown(x, y) else 0, floor, 24, 13, off=6, block=False)
    drift = lambda x, y: at(near, x, y)
    tufts = small(lambda x, y: 0.16 if not among(x, y) and not grown(x, y) else 0, grass or [(TUFT[0], 2), (TUFT[1], 2), (FERN[2], 0.4)], 30, 14, off=5, block=False)
    flowers = 0
    for i, b in enumerate(blooms or BLOOMS):                                                 # each kind has patches of its own
        flowers += small(lambda x, y, i=i: 0.80 if not among(x, y) and not grown(x, y) and drift(x + i * 640, y + i * 330) > much(x, y) else 0, [(q, 1) for q in b], 22, 20 + i, off=5, block=False)
    n = 0
    deepness = ndimage.distance_transform_edt(L.water)
    for x0, y0, x1, y1 in bare:
        deepness[y0:y1, x0:x1] = 0
    if L.sea.any():                                                                  # (no reed and no lily in the sea)
        deepness[ndimage.distance_transform_edt(~L.sea) < 70] = 0
    pads, calm = [F.lily(i) for i in range(8)], (L.flow == 0) & L.water & (at_all(near) > 0.60)
    for y, x in zip(*np.nonzero((deepness > 8) & (deepness < 34) & calm & (rng.random((H, W)) < 0.0024))):          # lilies, in some still bays, a few beside each other
        if all(abs(x - a) > 13 or abs(y - b) > 8 for _, a, b in L.pads):
            L.pads.append((pads[n % 8], int(x) - 6, int(y) - 4))
            n += 1
    reeds, k, stands = [F.reeds(i) for i in range(6)], 0, noise((H // 8, W // 8), 21, 79)
    for y, x in zip(*np.nonzero((deepness > 1) & (deepness < 5) & (at_all(stands) > 0.57) & (rng.random((H, W)) < 0.012))):      # and reeds where it is shallow, in stands
        here = np.s_[max(0, y - 26):y + 26, max(0, x - 26):x + 26]
        if L.hides(reeds[k % 6], x, y + 2) or L.free_way[here].any() or L.trod[here].any() or L.cobble[here].any() or L.face[here].any() or any(abs(x - a) < 11 and abs(y - b) < 7 for a, b in fill.get(('reed', x // 64, y // 64), [])):
            continue
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                fill.setdefault(('reed', x // 64 + i, y // 64 + j), []).append((x, y))
        L.put(reeds[k % 6], int(x), int(y) + 2, None, form='flat')
        k += 1
    return f'{bushes} bushes, {under + tufts} ferns and tufts, {flowers} flowers, {n} lilies, {k} stands of reed'
