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

NORTH = 21                                           # tiles of meadow added north of the cottage (fills a portrait screen)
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


def _north(m, W, cottage_props):
    """The meadow between the cottage and the village: grass over dirt autotiled from a corner grid, a path
    winding north, grass details, and a forest edge made of the cottage's own trees, bushes and rocks."""
    import math
    import random
    rng = random.Random(11)
    cols, rows, t = W // m.tw, NORTH, m.tw
    img = Image.new('RGBA', (W, rows * t))
    grass = {(i, j): True for i in range(cols + 1) for j in range(rows + 1)}
    path, cx = [], 11
    for j in range(rows - 1):                         # the path fades out just above the cottage's trees
        want = 11 + round(2.2 * math.sin(j / 4.0 + 0.6))
        cx += (want > cx) - (want < cx)                # at most one tile per row: no diagonal pieces needed
        path.append(cx)
        for i in range(cx, cx + 3):
            grass[(i, j)] = False
    details = [g for name, cells in m.layers if name in DETAILS for g in cells.values()]
    for ty in range(rows):
        for tx in range(cols):
            mask = sum(b for b, q in ((1, (tx, ty)), (2, (tx + 1, ty)), (4, (tx, ty + 1)), (8, (tx + 1, ty + 1))) if grass[q])
            img.alpha_composite(m.tile(DIRT), (tx * t, ty * t))
            if mask:
                img.alpha_composite(m.tile(GRASS_OF_MASK.get(mask, GRASS_OF_MASK[15])), (tx * t, ty * t))
            near_path = ty < len(path) and path[ty] - 2 <= tx <= path[ty] + 3
            if mask == 15 and not near_path and rng.random() < 0.12:
                img.alpha_composite(m.tile(rng.choice(details)), (tx * t, ty * t))

    def path_x(y):
        j = min(len(path) - 1, max(0, int(y // t)))
        return (path[j] + 1) * t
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
    trees = [p for p in cottage_props if p[4] and p[0].height >= 44 and p[0].width >= 36 and green(p[0])]
    small = [p for p in cottage_props if p[4] and 12 <= p[0].height < 40 and p[0].width < 40 and natural(p[0])]
    placed, out_props = [], []

    def put(src, bx, by, gap):
        im, sx, sy, base, blocks = src
        x, y = round(bx - im.width / 2), round(by - im.height)
        x = max(-im.width // 3, min(W - 2 * im.width // 3, x))
        if by > rows * t - 6 or abs(bx - path_x(by)) < 30 + im.width / 3:
            return False
        if any(abs(bx - px) < (gap + pw) / 2 and abs(by - py) < 18 for px, py, pw in placed):
            return False
        placed.append((bx, by, im.width))
        dx, dy = x - sx, y - sy
        out_props.append((im, x, y, by, [[b[0] + dx, b[1] + dy, b[2], b[3]] for b in blocks]))
        return True
    # the forest edge: a row of trees along the top and down both sides
    for band in ([(x, rng.randint(46, 62)) for x in range(10, W, 34)] +
                 [(rng.randint(6, 26), y) for y in range(110, rows * t - 20, 44)] +
                 [(W - rng.randint(6, 26), y) for y in range(96, rows * t - 20, 44)]):
        put(rng.choice(trees), band[0], band[1], 6)
    # a few bushes, stumps and rocks in the meadow
    for _ in range(80):
        if sum(1 for p in out_props if p[0].height < 40) >= 10:
            break
        put(rng.choice(small), rng.randint(56, W - 56), rng.randint(96, rows * t - 20), 34)
    return img, out_props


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

    # the meadow north of the cottage, with the path to the village; the cottage moves down by its height
    nh = NORTH * m.th
    north, north_props = _north(m, W, objects)
    full = Image.new('RGBA', (W, H + nh))
    under = m.tile(DIRT).copy()
    under.alpha_composite(m.tile(GRASS_OF_MASK[15]))
    for ty in range(0, H + nh, m.th):
        for tx in range(0, W, m.tw):
            full.alpha_composite(under, (tx, ty))     # fills the gaps in the cottage map's edge rows
    full.alpha_composite(north, (0, 0))
    full.alpha_composite(ground, (0, nh))
    ground, H = full, H + nh
    props = [(im, x, y + nh, base + nh, [[b[0], b[1] + nh, b[2], b[3]] for b in blocks])
             for im, x, y, base, blocks in props] + north_props
    # the lantern post at the end of the meadow path: fast travel to every region (regions.py)
    lamp = Image.open(os.path.join(VENDOR, 'fields-tileset', '2 Objects', '7 Decor', 'Lamp1.png')).convert('RGBA')
    post = (150, 322)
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
    road = (214 + nh, 266 + nh)                      # the east road's gap
    edge = [[-8, -8, W + 16, 8], [-8, H, W + 16, 8], [-8, 0, 8, H], [W, 0, 8, road[0]], [W, road[1], 8, H - road[1]]]
    data = {
        'size': [W, H], 'tile': m.tw,
        'ground': 'overworld/mae-house-ground.png', 'props_sheet': 'overworld/mae-house-props.png',
        'props': [{'rect': [ax, ay, im.width, im.height], 'pos': [px_, py_], 'base': base, 'blocks': blocks}
                  for (im, px_, py_, base, blocks), (ax, ay) in zip(props, places)],
        'blocks': edge,
        'spawns': {'start': [241, 236 + nh], 'from_arena': [410, 240 + nh], 'post': [post[0] + 26, post[1] + 10]},
        'post': list(post), 'name': "Mae's Cottage", 'lights': [],
        'exits': [{'rect': [W - 2, road[0], 10, road[1] - road[0]], 'to': 'arena', 'spawn': 'start'}],
        'people': [{'sheet': 'npc/wickhaven/mae.png', 'pos': [262, 176 + nh], 'dir': 'down'}],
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
