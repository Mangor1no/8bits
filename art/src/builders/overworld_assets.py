"""Overworld areas baked from CraftPix Tiled maps (the packs stay out of the repo, see art/README.md).

  sprites/overworld/<area>-ground.png   everything flat (ground, grass, paths), drawn under everyone
  sprites/overworld/<area>-props.png    every standing thing (trees, rocks, the house, fence posts), packed
  sprites/overworld/<area>.json         size, each prop's atlas rect, world position and base line (the
                                        game y-sorts props with the actors by it), blocking footprints,
                                        the spawn points, the exits and the people placed there

The first area is Grandma Mae's cottage on the edge of Wickhaven, from the *Main Character's Home* pack.
"""
import json
import os

from PIL import Image

from builders.common import ROOT, out
from lib.tmx import Map

VENDOR = os.path.join(ROOT, 'vendor', 'craftpix')

GROUND = ['Ground', 'Spots', 'Road', 'Plates', 'Grass', 'Grass_detail6', 'Grass_details3', 'Grass_details4',
          'Grass_details5', 'Grass_top_details']
HOUSE = ['House_wall', 'windows1', 'windows2', 'House_roof']
OBJECTS = ['Objects4', 'Objects1', 'Objects2', 'Objects3', 'Birds', 'cat']
DETAILS = ['Grass_detail6', 'Grass_details3', 'Grass_details4', 'Grass_details5']

WEST, NORTH, SOUTH = 33, 8, 2                        # tiles of meadow round the cottage's own map (27 x 20): 960 x 480 in all, wider and
                                                     # higher than any view (Game.MOST in the game)
DIRT = 1116                                          # the pack's ground tile
# grass over dirt, chosen by which corners are grass (TL 1, TR 2, BL 4, BR 8): the pack's island and hole pieces,
# read off its tileset (its edges run through the middle of each tile, so this is a dual-grid set). The two
# diagonals (6, 9) have no piece: paths step at most one tile per row, which never makes them.
GRASS_OF_MASK = {15: 1065, 8: 1047, 12: 1048, 4: 1049, 10: 1064, 5: 1066, 2: 1081, 3: 1082, 1: 1083,
                 7: 1050, 11: 1051, 13: 1067, 14: 1068}


def _components(im, min_px=1):
    """Groups of touching opaque pixels (8-connected): [(x0, y0, x1, y1, pixels)]."""
    w, h = im.size
    a = im.getchannel('A').load()
    seen = bytearray(w * h)
    found = []
    for sy in range(h):
        for sx in range(w):
            if not a[sx, sy] or seen[sy * w + sx]:
                continue
            stack, px = [(sx, sy)], []
            seen[sy * w + sx] = 1
            while stack:
                x, y = stack.pop()
                px.append((x, y))
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < w and 0 <= ny < h and a[nx, ny] and not seen[ny * w + nx]:
                            seen[ny * w + nx] = 1
                            stack.append((nx, ny))
            if len(px) >= min_px:
                xs, ys = [p[0] for p in px], [p[1] for p in px]
                found.append((min(xs), min(ys), max(xs) + 1, max(ys) + 1, px))
    return found


def _foot(im, box, band):
    """A blocking rect at a prop's foot: the bottom `band` rows, 60% as wide as its pixels there (roots and
    tufts spread wider than the trunk), centred on them."""
    x0, y0, x1, y1 = box
    a = im.getchannel('A').load()
    xs = [x for y in range(max(y0, y1 - band), y1) for x in range(x0, x1) if a[x, y]]
    if not xs:
        return None
    mid, w = sum(xs) / len(xs), max(4, round((max(xs) + 1 - min(xs)) * 0.6))
    return [round(mid - w / 2), y1 - band, w, band]


def _trunk(im, x, y):
    """What blocks at a tree's foot, for a tree that lies at (x, y): the longest run of its lowest rows, not the tufts beside it."""
    a, band = im.getchannel('A').load(), max(4, min(8, im.height // 6))
    runs, run = [], []
    for q in range(im.width + 1):
        if q < im.width and sum(1 for v in range(im.height - band, im.height) if a[q, v]) >= band / 2:
            run.append(q)
        elif run:
            runs.append(run)
            run = []
    best = max(runs, key=len)
    w = max(6, round(len(best) * 0.7))
    return [[round(x + (best[0] + best[-1] + 1) / 2 - w / 2), y + im.height - band, w, band]]


LINE = (434, 266), (514, 266)                         # Mae's washing line, in the meadow west of the house


def _meadow(m, W, H, cottage, cottage_props):
    """The meadow west of the cottage, and what closes its own map to the north and the south: grass over dirt autotiled
    from one corner grid. The village path comes from the west and runs into the road past the cottage. Grass details, a
    forest edge made of the cottage's own trees, a few of them out in the meadow, bushes and rocks."""
    import math
    import random
    rng = random.Random(11)
    t = m.tw
    cols, rows = W // t, H // t
    ox, oy = WEST * t, NORTH * t
    img = Image.new('RGBA', (W, H))
    grass = {(i, j): True for i in range(cols + 1) for j in range(rows + 1)}
    path = {}                                          # column: its upper and its lower corner
    top, low = 14, 16
    for i in range(4, WEST + 1):                      # it fades out at the lantern post; one tile a column at the most: no diagonal pieces needed
        k = min(1, max(0, (i - 11) / 19))
        mid = 14 + 2.0 * math.sin(i / 3.6 + 0.2) * (1 - k) + 8 * k * k * (3 - 2 * k)
        broad = max(0, i - WEST + 4)                   # and widens to the road that runs past the cottage (corners 22 to 27)
        up, down = min(22, round(mid)), min(27, round(mid) + 2 + broad)
        top += (up > top) - (up < top)
        low += (down > low) - (down < low)
        path[i] = (top, low)
        for j in range(top, low + 1):
            grass[(i, j)] = False
    px = cottage.load()
    last = 19                                          # its map ends here: the row under it is empty
    for i in range(cottage.width // t + 1):
        r, g, b, a = px[min(cottage.width - 1, i * t), last * t - 2]
        grass[(WEST + i, NORTH + last)] = not (a and not g > 1.08 * r)
    details = [g for name, cells in m.layers if name in DETAILS for g in cells.values()]
    for ty in range(rows):
        for tx in range(cols):
            if tx >= WEST and NORTH <= ty < NORTH + last:
                continue
            mask = sum(b for b, q in ((1, (tx, ty)), (2, (tx + 1, ty)), (4, (tx, ty + 1)), (8, (tx + 1, ty + 1))) if grass[q])
            img.alpha_composite(m.tile(DIRT), (tx * t, ty * t))
            if mask:
                img.alpha_composite(m.tile(GRASS_OF_MASK.get(mask, GRASS_OF_MASK[15])), (tx * t, ty * t))
            near_path = tx in path and path[tx][0] - 2 <= ty <= path[tx][1] + 1
            if mask == 15 and not near_path and rng.random() < 0.12:
                img.alpha_composite(m.tile(rng.choice(details)), (tx * t, ty * t))

    def path_y(x):
        i = max(4, min(WEST, int(x // t)))
        return (path[i][0] + 1) * t

    def look(im):
        px = [c for c in im.getdata() if c[3]]
        r, g, b = (sum(c[k] for c in px) / len(px) for k in range(3))
        return r, g, b, len(px) / (im.width * im.height)

    def green(im):
        r, g, b, _ = look(im)
        return g > 1.12 * r and g > b

    def natural(im):                                 # bushes, rocks, stumps; not crates, barrels or the well
        r, g, b, fill = look(im)
        return fill < 0.72 and (green(im) or (abs(r - g) < 14 and abs(g - b) < 22) or r > g > b)
    cut = min(p[2] for p in cottage_props)            # the first row of its map: it cuts through what stands there, and at its left and right
    whole = [p for p in cottage_props if p[4] and p[1] > 0 and p[2] > cut and p[1] + p[0].width < cottage.width]
    well = (338, 150)
    trees = [p for p in whole if p[0].height >= 44 and p[0].width >= 36 and green(p[0])]
    small = [p for p in whole if 12 <= p[0].height < 40 and p[0].width < 40 and natural(p[0])
             and not (p[1] <= well[0] < p[1] + p[0].width and p[2] <= well[1] < p[3])]
    placed, out_props = [], []
    (wx, wy), (we, _) = LINE

    def put(src, bx, by, gap):
        im, sx, sy, base, blocks = src
        if bx + im.width / 2 > wx - 14 and bx - im.width / 2 < we + 14 and by > wy - 56 and by - im.height < wy + 14:
            return False                                                                  # there the washing hangs
        x, y = round(bx - im.width / 2), round(by - im.height)
        x = max(-im.width // 3, min(W - 2 * im.width // 3, x))
        if by > oy + 6 and bx + im.width / 2 > ox - 4:                                    # the cottage's own
            return False
        if bx > 40 and any(path_y(q) - 30 < by and by - im.height * .8 < path_y(q) + 30 for q in range(int(bx - im.width / 2), int(bx + im.width / 2) + 1, 8)):
            return False                                                                  # nothing on the path, and no crown over it
        if any(abs(bx - qx) < (gap + pw) / 2 and abs(by - qy) < 18 for qx, qy, pw in placed):
            return False
        placed.append((bx, by, im.width))
        dx, dy = x - sx, y - sy
        out_props.append((im, x, y, by, _trunk(im, x, y) if im.height >= 44 else [[b[0] + dx, b[1] + dy, b[2], b[3]] for b in blocks]))
        return True
    # the forest edge: a row of trees along the top and down the west side, and on the east down to the cottage's own
    for bx, by in ([(x, rng.randint(46, 62)) for x in range(10, W, 34)] +
                   [(rng.randint(6, 26), y) for y in range(110, H - 10, 44)] +
                   [(W - rng.randint(6, 26), y) for y in range(96, oy, 44)]):
        put(rng.choice(trees), bx, by, 6)
    for p in cottage_props:                          # whole ones where its map has cut one off
        if p[4] and p[0].height >= 24 and (p[1] == 0 or p[2] == cut) and green(p[0]):
            im, sx, sy, base, blocks = max(trees, key=lambda q: (q[0].width, q[3])) if p[1] == 0 and p[0].width > 60 else rng.choice(trees)
            bx, by = p[1] + ox + (p[0].width - 34 if p[1] == 0 else p[0].width // 2), p[3] + oy
            dx, dy = round(bx - im.width / 2) - sx, by - im.height - sy
            placed.append((bx, by, im.width))
            out_props.append((im, sx + dx, sy + dy, by, _trunk(im, sx + dx, sy + dy)))
    for _ in range(200):                             # some trees stand out in the meadow
        if sum(1 for p in out_props if p[0].height >= 44 and p[3] > 70 and p[1] > 40) >= 7:
            break
        put(rng.choice(trees), rng.randint(70, ox - 40), rng.randint(110, H - 14), 70)
    for _ in range(300):                             # and bushes, stumps and rocks between them
        if sum(1 for p in out_props if p[0].height < 40) >= 24:
            break
        put(rng.choice(small), rng.randint(56, ox - 24), rng.randint(96, H - 12), 34)
    return img, out_props, path_y


def _loose_stones(im, x0, wide=48):
    """The cottage's cobbled road runs out to the west in loose stones: `wide` px of its own pattern once more (it repeats
    after so many), each stone kept less likely the further out it lies, the joints only where both their stones are left."""
    import random
    rng = random.Random(5)
    light, shade = (231, 220, 196, 255), (154, 123, 113, 255)
    px = im.load()
    rows = [y for y in range(im.height) if px[x0 + 6, y] == light or px[x0 + 12, y] == light]
    y0, y1 = min(rows) - 1, max(rows) + 2
    stone, stones = {}, []
    for x in range(x0, x0 + wide):
        for y in range(y0, y1):
            if px[x, y] != light or (x, y) in stone:
                continue
            todo, one = [(x, y)], []
            stone[(x, y)] = len(stones)
            while todo:
                a, b = todo.pop()
                one.append((a, b))
                for q in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                    if x0 <= q[0] < x0 + wide and y0 <= q[1] < y1 and q not in stone and px[q] == light:
                        stone[q] = len(stones)
                        todo.append(q)
            stones.append(one)
    left = set()
    for i, one in enumerate(stones):
        k = (sum(q[0] for q in one) / len(one) - x0) / wide            # 0 far out .. 1 at the road
        if len(one) >= 4 and rng.random() < 1.25 * k:
            left.add(i)
    new = {}
    for x in range(x0, x0 + wide):
        for y in range(y0, y1):
            if (x, y) in stone:
                if stone[(x, y)] in left:
                    new[(x - wide, y)] = light
                continue
            by = {stone[q] for q in ((x + a, y + b) for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2)) if q in stone}
            if by and by <= left:
                new[(x - wide, y)] = px[x, y]
            elif stone.get((x, y - 1)) in left or stone.get((x - 1, y)) in left:
                new[(x - wide, y)] = shade
    for q, c in new.items():
        px[q] = c


def _mae_house():
    path = os.path.join(VENDOR, 'main-characters-home', 'Tiled_files', 'Exterior.tmx')
    m = Map(path)
    bounds = m.bounds()
    ground = m.render(GROUND, bounds)
    W, H = ground.size
    props = []                                       # (image, x, y, base, blocks)

    house = m.render(HOUSE, bounds)
    hb = house.getbbox()
    wall = m.render(['House_wall'], bounds).getbbox()
    house_blocks = [[wall[0] + 1, wall[1] - 10, wall[2] - wall[0] - 2, wall[3] - wall[1] + 10]]

    objs = m.render(OBJECTS, bounds)
    for x0, y0, x1, y1, px in _components(objs):
        if hb[0] <= x0 and hb[1] <= y0 and x1 <= hb[2] and y1 <= hb[3] and y1 < wall[1]:
            house.alpha_composite(objs.crop((x0, y0, x1, y1)), (x0, y0))      # the chimney and its crow
            continue
        crop = Image.new('RGBA', (x1 - x0, y1 - y0))
        src = objs.load()
        for x, y in px:
            crop.putpixel((x - x0, y - y0), src[x, y])
        h = y1 - y0
        blocks = []
        if len(px) >= 120 and h >= 12:               # trees, rocks, stumps, the well, crates: not grass and flowers
            f = _foot(objs, (x0, y0, x1, y1), max(4, min(8, h // 6)))
            if f:
                blocks.append(f)
        props.append((crop, x0, y0, y1, blocks))
    objects = list(props)                            # the natural things, reused for the meadow

    hb = house.getbbox()
    props.append((house.crop(hb), hb[0], hb[1], wall[3], house_blocks))

    # the fence, one prop per tile so its long runs y-sort and block properly
    _, fence = [l for l in m.layers if l[0] == 'Fence'][0]
    for (tx, ty), gid in fence.items():
        t = m.tile(gid)
        bb = t.getbbox()
        if not bb:
            continue
        x, y = (tx - bounds[0]) * m.tw, (ty - bounds[1]) * m.th
        props.append((t.crop(bb), x + bb[0], y + bb[1], y + bb[3],
                      [[x + bb[0], y + max(bb[1], bb[3] - 6), bb[2] - bb[0], min(6, bb[3] - bb[1])]]))

    # the meadow west of the cottage, with the path from the village; the cottage's own map lies in the east of it
    ox, oy = WEST * m.tw, NORTH * m.th
    cut = min(p[2] for p in objects)                 # what its map cuts through is left out: whole trees stand there (_meadow)
    meadow, meadow_props, path_y = _meadow(m, W + ox, H + oy + SOUTH * m.th, ground, objects)
    W, H = meadow.size
    under = m.tile(DIRT).copy()
    under.alpha_composite(m.tile(GRASS_OF_MASK[15]))
    full = Image.new('RGBA', (W, H))
    for ty in range(0, H, m.th):
        for tx in range(0, W, m.tw):
            full.alpha_composite(under, (tx, ty))     # fills the gaps in the cottage map's edge rows
    full.alpha_composite(meadow, (0, 0))
    full.alpha_composite(ground, (ox, oy))
    _loose_stones(full, ox)
    ground = full
    props = [(im, x + ox, y + oy, base + oy, [[b[0] + ox, b[1] + oy, b[2], b[3]] for b in blocks])
             for im, x, y, base, blocks in props if x > 0 and y > cut or im.height < 12] + meadow_props
    # the lantern post at the end of the meadow path: fast travel to every region (regions.py)
    lamp = Image.open(os.path.join(VENDOR, 'fields-tileset', '2 Objects', '7 Decor', 'Lamp1.png')).convert('RGBA')
    post = (100, path_y(100) - 26)
    props.append((lamp, post[0] - lamp.width // 2, post[1] - lamp.height, post[1],
                  [[post[0] - 3, post[1] - 5, 6, 5]]))

    # pack the props into rows
    props.sort(key=lambda p: -p[0].height)
    aw, x, y, row = 512, 0, 0, 0
    places = []
    for im, *_ in props:
        if x + im.width > aw:
            x, y, row = 0, y + row + 1, 0
        places.append((x, y))
        x, row = x + im.width + 1, max(row, im.height)
    atlas = Image.new('RGBA', (aw, y + row))
    for (im, *_), (ax, ay) in zip(props, places):
        atlas.alpha_composite(im, (ax, ay))

    # walls round the area; the road leaves east (to the arena) through a gap
    road = (214 + oy, 266 + oy)                      # the east road's gap
    edge = [[-8, -8, W + 16, 8], [-8, H, W + 16, 8], [-8, 0, 8, H], [W, 0, 8, road[0]], [W, road[1], 8, H - road[1]]]
    data = {
        'size': [W, H], 'tile': m.tw,
        'ground': 'overworld/mae-house-ground.png', 'props_sheet': 'overworld/mae-house-props.png',
        'props': [{'rect': [ax, ay, im.width, im.height], 'pos': [px_, py_], 'base': base, 'blocks': blocks}
                  for (im, px_, py_, base, blocks), (ax, ay) in zip(props, places)],
        'blocks': edge,
        'spawns': {'start': [241 + ox, 236 + oy], 'from_arena': [410 + ox, 240 + oy], 'post': [post[0] + 26, post[1] + 24]},
        'post': list(post), 'name': "Mae's Cottage", 'lights': [],
        'exits': [{'rect': [W - 2, road[0], 10, road[1] - road[0]], 'to': 'arena', 'spawn': 'start'}],
        'people': [{'sheet': 'npc/wickhaven/mae.png', 'pos': [262 + ox, 176 + oy], 'dir': 'down'}],
        'source': 'CraftPix "Main Character\'s Home" (Exterior.tmx); licence: use in the game, no raw files',
    }
    d = os.path.dirname(out('sprites', 'overworld', 'x'))
    ground.save(os.path.join(d, 'mae-house-ground.png'))
    atlas.save(os.path.join(d, 'mae-house-props.png'))
    with open(os.path.join(d, 'mae-house.json'), 'w') as f:
        json.dump(data, f, indent=1)

    # a review image: everything put together, blocks in red
    prev = ground.copy()
    for im, px_, py_, *_ in sorted(props, key=lambda p: p[3]):
        prev.alpha_composite(im, (px_, py_))
    over = Image.new('RGBA', prev.size)
    for r in [b for p in data['props'] for b in p['blocks']]:
        over.paste((255, 0, 0, 110), (r[0], r[1], r[0] + r[2], r[1] + r[3]))
    prev.alpha_composite(over)
    prev.resize((W * 2, H * 2), Image.NEAREST).save(out('previews', 'overworld', 'mae-house.png'))
    print(f'overworld: mae-house {W}x{H}, {len(props)} props')


def build():
    if not os.path.isdir(os.path.join(VENDOR, 'main-characters-home')):
        print(f'overworld: skipped, the CraftPix packs are not in {VENDOR} (see art/README.md)')
        return
    _mae_house()
