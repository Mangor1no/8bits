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
    edge = [[-8, -8, W + 16, 8], [-8, H, W + 16, 8], [-8, 0, 8, H], [W, 0, 8, 214], [W, 266, 8, H - 266]]
    data = {
        'size': [W, H], 'tile': m.tw,
        'ground': 'overworld/mae-house-ground.png', 'props_sheet': 'overworld/mae-house-props.png',
        'props': [{'rect': [ax, ay, im.width, im.height], 'pos': [px_, py_], 'base': base, 'blocks': blocks}
                  for (im, px_, py_, base, blocks), (ax, ay) in zip(props, places)],
        'blocks': edge,
        'spawns': {'start': [241, 236], 'from_arena': [410, 240]},
        'exits': [{'rect': [W - 2, 214, 10, 52], 'to': 'arena', 'spawn': 'start'}],
        'people': [{'sheet': 'npc/wickhaven/mae.png', 'pos': [262, 176], 'dir': 'down'}],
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
