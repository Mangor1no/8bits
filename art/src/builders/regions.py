"""A first area for every region, built from the CraftPix packs with the technique skills (.claude/skills).

  sprites/overworld/<id>-ground.png   flat ground: the cottage pack's grass/dirt autotile pieces (a dual grid,
                                      tiles-and-mapgen) recoloured to the region's ramps, a winding path, baked
                                      ice, lava banks lit in 3 hard bands (color-cycling); the road runs from west to east
  sprites/overworld/<id>-props.png    standing things from the packs' shadow-less sets, packed
  sprites/overworld/<id>-water.png    distance from land, 8 bits (d / 32), on water pixels only: the game's
                                      water shader draws depth bands, waves and foam from it (pixel-water)
  sprites/overworld/<id>-lava.png     the lava index map: R ring start, G ramp row, B ring length (color-cycling)
  sprites/overworld/<id>-lava-ramp.png  the lava rings, one per row
  sprites/overworld/<id>.json         size, props (atlas rect, position, base line, blocking feet, shadow width),
                                      blocks, spawns, the lantern post, townsfolk (from npc/cast.json), roaming
                                      foes (the region's shadows), tall-grass tufts, lights, weather
  sprites/overworld/areas.json        every area the lantern posts travel between

Needs numpy and scipy (scripts/art regions) and the CraftPix packs in art/vendor/craftpix.
"""
import glob
import json
import math
import os
import random

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

from builders.common import ROOT, out
from builders.overworld_assets import DIRT, GRASS_OF_MASK, VENDOR, DETAILS, LINE, NORTH, WEST
from lib.tmx import Map

W, H, T = 960, 480, 16                                # a landscape screen, wider and higher than any view (Game.MOST in the game)
COLS, ROWS = W // T, H // T
P = lambda *p: os.path.join(VENDOR, *p)
TREES = P('trees', 'PNG', 'Assets_separately', 'Trees')
BUSHES = P('bushes', 'PNG', 'Assets')
CRYSTALS = P('crystals', 'PNG', 'Assets')
RUINS = P('ruins', 'PNG', 'Assets')
FOREST = P('forest-objects', 'PNG', 'Assets_no_shadow')
ROCKS = P('rocks-and-stones', 'PNG', 'Objects_separately')
SEABED = P('seabed-objects', 'PNG', 'Objects_separately')
CAVE = P('cave-objects', 'PNG', 'Objects_separately')
LAMP = P('fields-tileset', '2 Objects', '7 Decor', 'Lamp1.png')
ROOSTER = P('farm-animals', 'PNG', 'Without_shadow', 'Rooster_animation_without_shadow.png')
CHEST = P('dungeon', 'PNG', 'doors_lever_chest_animation.png')
CAMPFIRE = P('fields-tileset', '3 Animated Objects', '2 Campfire', '2.png')      # 6 burning frames, 32 x 32

REGIONS = {
    'mossback': {
        'name': 'Mossback Hills', 'seed': 4, 'path_y': 16,
        'grass': ['#34452a', '#475c2e', '#5e7335', '#7a8a40', '#98a04e', '#bab768'],
        'dirt': ['#5a4232', '#6e523c', '#846548', '#9a7a58', '#b39270'],
        'water': {'kind': 'pond', 'at': (400, 152), 'r': (84, 44),
                  'colours': ['#1d3a44', '#2e6468', '#3f8484', '#5d9fa6', '#8fc8c0', '#d8f0e4']},
        'border': [(TREES, 'Autumn_tree*'), (TREES, 'Moss_tree*'), (TREES, 'Fruit_tree*')],
        'big': [(TREES, 'Autumn_tree2'), (TREES, 'Moss_tree3'), (ROCKS, 'Rock1_1_no_shadow'), (ROCKS, 'Rock2_1_no_shadow')],
        'small': [(BUSHES, 'Autumn_bush*'), (BUSHES, 'Fern*'), (BUSHES, 'Bush_orange_flowers*'), (FOREST, 'Chanterelles*'),
                  (ROCKS, 'Rock1_[345]_no_shadow')],
        'tufts': 115, 'wind': True, 'wang': True, 'foes': ['thorn-boar', 'dusk-hare', 'bramble-snake', 'shadow-scarecrow'], 'people': 'mossback',
    },
    'saltmere': {
        'name': 'The Fogbound Road', 'seed': 7, 'path_y': 10,
        'grass': ['#a88a58', '#bd9e68', '#cfb27a', '#ddc28c', '#e9d4a4', '#f4e6c4'],
        'dirt': ['#8a7660', '#9c8870', '#ae9a80', '#c0ac92'],
        'water': {'kind': 'sea', 'coast': 0.67,
                  'colours': ['#1c4a80', '#226296', '#348cb0', '#60bec4', '#96d6da', '#ecf6f4']},
        'border': [(TREES, 'Palm_tree1_*'), (TREES, 'Palm_tree2_*')],
        'big': [(ROCKS, 'Rock3_1_no_shadow'), (ROCKS, 'Rock4_1_no_shadow'), (RUINS, 'Sand_ruins[12]')],
        'small': [(SEABED, '*shell*shadow1'), (SEABED, '*coral*shadow3'), (BUSHES, 'Bush_simple1_*'),
                  (ROCKS, 'Rock3_[345]_no_shadow'), (RUINS, 'Sand_ruins[45]')],
        'shore': [(SEABED, '*coral*shadow2'), (SEABED, 'Anchor_shadow1'), (SEABED, '*shell*shadow2')],
        'wind': True, 'foes': ['fog-crab', 'drowned-lantern', 'fog-crab', 'net-wraith'], 'people': 'saltmere',
    },
    'frostpeak': {
        'name': 'The Frozen Pass', 'seed': 10, 'path_y': 16,
        'grass': ['#7e90b8', '#9cb0d4', '#bccce6', '#d8e2f2', '#eef3fb', '#f8faff'],
        'dirt': ['#6a7088', '#7e869e', '#949cb4', '#aab2c8'],
        'ice': {'at': (600, 142), 'r': (100, 44)},
        'bare': {'grass': ['#3e4a3c', '#4c5a48', '#5c6a56', '#6e7c66', '#828e78', '#98a08a'],
                 'dirt': ['#4c4a50', '#5c5a60', '#6e6c72', '#828088']},
        'border': [(TREES, 'Snow_tree*'), (TREES, 'Snow_christmass_tree*')],
        'big': [(RUINS, 'Snow_ruins[12]'), (CRYSTALS, 'Blue_crystal1'), (CRYSTALS, 'White_crystal1')],
        'small': [(BUSHES, 'Snow_bush*'), (CRYSTALS, 'Blue_crystal[34]'), (CRYSTALS, 'White_crystal[34]'), (RUINS, 'Snow_ruins[45]')],
        'weather': 'snow', 'foes': ['frost-wolf', 'snow-shade', 'ice-bat', 'frost-wolf'], 'people': 'frostpeak',
    },
    'embermines': {
        'name': 'The Ember Mines', 'seed': 13, 'path_y': 14,
        'grass': ['#2a2430', '#362e3c', '#443a48', '#544858', '#665868', '#7a6a7a'],
        'dirt': ['#3c2a2c', '#4c3434', '#5c403c', '#6e4c44'],
        'lava': {'x': 0.46, 'amp': 34, 'half': 14},
        'border': [(TREES, 'Burned_tree*'), (CRYSTALS, 'Dark_red_ crystal[12]'), (CRYSTALS, 'Black_crystal[12]')],
        'big': [(CRYSTALS, 'Red_crystal1'), (CRYSTALS, 'Red_crystal2'), (ROCKS, 'Rock2_1_no_shadow')],
        'small': [(CRYSTALS, 'Red_crystal[34]'), (CRYSTALS, 'Dark_red_ crystal[34]'), (CRYSTALS, 'Yellow_crystal[34]'),
                  (ROCKS, 'Rock2_[345]_no_shadow'), (BUSHES, 'Burned_tree*')],
        'fires': 7, 'dark': '#3a2e48', 'foes': ['slag-imp', 'powder-imp', 'mine-shade', 'dune-shade'], 'people': 'embermines',
    },
    'concord': {
        'name': 'Concord, Seventy Years Ago', 'seed': 16, 'path_y': 14,
        'grass': ['#5a5240', '#6e6650', '#837a62', '#988e74', '#ada288', '#c4b8a0'],
        'dirt': ['#6a604e', '#7c7260', '#908672', '#a49a86'],
        'tint': ['#3c3428', '#564c3c', '#706450', '#8c7e66', '#a89a80', '#c8bca0', '#e6dcc4'],
        'border': [(TREES, 'Flower_tree*'), (TREES, 'Tree[123]')],
        'big': [(RUINS, 'White_ruins[12]'), (RUINS, 'Yellow_ruins[12]'), (FOREST, 'Tree_idol_human')],
        'small': [(RUINS, 'White_ruins[45]'), (RUINS, 'Yellow_ruins[45]'), (BUSHES, 'Bush_simple*'), (BUSHES, 'Bush_pink_flowers*')],
        'wind': True, 'wfc': True, 'foes': ['silent-ghost', 'night-drummer', 'long-night-shade', 'page-wraith'], 'people': 'aldric',
    },
    'sylvanreach': {
        'name': 'Thornwall', 'seed': 19, 'path_y': 15,
        'grass': ['#1c3632', '#26463c', '#305846', '#3e6c50', '#52825e', '#6c9a70'],
        'dirt': ['#3c3240', '#4c4048', '#5c5054', '#6e6262'],
        'border': [(FOREST, 'Willow*'), (FOREST, 'Curved_tree*'), (TREES, 'Tree[123]'), (FOREST, 'Mega_tree1')],
        'big': [(FOREST, 'Luminous_tree*'), (FOREST, 'Light_balls_tree*'), (RUINS, 'Blue-gray_ruins[12]'), (FOREST, 'Tree_idol_deer')],
        'small': [(FOREST, 'Beige_green_mushroom[23]'), (FOREST, 'White-red_mushroom[23]'), (BUSHES, 'Fern*'),
                  (BUSHES, 'Bush_blue_flowers*'), (RUINS, 'Blue-gray_ruins[45]')],
        'tufts': 145, 'wind': True, 'weather': 'fireflies', 'foes': ['rot-treant', 'page-wraith', 'thorn-archer', 'ink-moth'], 'people': 'sylvanreach',
    },
    'heart-of-night': {
        'name': 'The Heart of Night', 'seed': 26, 'path_y': 14,
        'grass': ['#0a0810', '#100c18', '#16121f', '#1e1828', '#2a2236', '#3a2f4a'],
        'dirt': ['#05040a', '#0a0810', '#100c18', '#16121f'],
        'border': [(TREES, 'Burned_tree*'), (CRYSTALS, 'Black_crystal[12]'), (CRYSTALS, 'Violet_crystal[12]')],
        'big': [(CRYSTALS, 'Violet_crystal1'), (CRYSTALS, 'Black_crystal1'), (CAVE, '64/Dark_totem_dark_shadow5'),
                (CAVE, '64/Dinosaur_skeleton__head_dark_shadow')],
        'small': [(CRYSTALS, 'Violet_crystal[34]'), (CRYSTALS, 'Black_crystal[34]'), (CAVE, '32/Human_skeleton_dark_shadow'),
                  (BUSHES, 'Burned_tree*')],
        'glow': '#9a6ad8', 'dark': '#1a1426', 'fog': True,
        'foes': ['hollow-knight', 'long-night-shade', 'ink-slime', 'ink-shade'], 'people': 'none',
    },
}
ORDER = ['mae-house', 'mossback', 'saltmere', 'frostpeak', 'embermines', 'concord', 'sylvanreach', 'wickhaven-night',
         'heart-of-night']


# The remaining techniques, placed per area: fish in the pond, a sprite-stacked boat on the sea, cave spiders on
# IK legs, the rune circle's colour cycling.
EXTRAS = {
    'mossback': {'flock': {'kind': 'fish', 'centre': [400, 152], 'swing': [48, 14]}},
    'saltmere': {'boat': {'path': [[130, 420], [470, 398], [850, 428]]}},
    'embermines': {'spiders': [[250, 130], [610, 390], [760, 120]]},
    'heart-of-night': {'rune': [500, 250]},
}

# Each area's three lairs, by chapter (docs/systems/overworld.md): the lantern post's menu lists them.
LAIRS = {
    'mae-house': ['gloomhound', 'thornmother', 'sentinel'],
    'mossback': ['bramblebeast', 'mirror-knight', 'pip'],
    'saltmere': ['caravan', 'siren', 'bog-wyrm'],
    'frostpeak': ['avalanche-troll', 'ice-warden', 'black-knight'],
    'embermines': ['sandshade-scorpion', 'cinder-golem', 'magma-drake'],
    'concord': ['echo', 'vanguard', 'despair'],
    'sylvanreach': ['thornwall', 'codex', 'keeper-21'],
    'wickhaven-night': ['lios-doubt', 'colossus', 'herald'],
    'heart-of-night': ['hollow-vanguard', 'shadow-lio', 'hollow-keeper'],
}


def _hex(c):
    c = c.lstrip('#')
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _lum(c):
    return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]


def _ramp_map(colours, ramp):
    cols = sorted(set(colours), key=_lum)
    ramp = [_hex(r) for r in ramp]
    return {c: ramp[min(len(ramp) - 1, int(i * len(ramp) / len(cols)))] for i, c in enumerate(cols)}


def _recolour(im, mapping):
    px = im.load()
    out_im = im.copy()
    o = out_im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a and (r, g, b) in mapping:
                o[x, y] = (*mapping[(r, g, b)], a)
    return out_im


def _props(specs):
    found = []
    for folder, pat in specs:
        for f in sorted(glob.glob(os.path.join(folder, pat + '.png'))):
            im = Image.open(f).convert('RGBA')
            bb = im.getbbox()
            if bb:
                found.append(im.crop(bb))
    return found


def split_tree(im):
    """foliage-and-props: a tree split for the wind. Leaves are the opaque pixels that are neither wood
    (hue 5-40, saturation > 0.22, luma < 125) nor bark (saturation < 0.16, luma > 95), in the upper 78%;
    clumps are a watershed of the blurred luma from peaks at least 5 px apart; clumps under 25 px or sitting
    in the trunk's part go back to the trunk. The inside layer (clump pixels 2 px in, x 0.55) sits under the
    clumps, so a clump that steps aside never shows a hole. Returns (trunk, inside, [(clump, ox, oy, cx, cy)])
    or None when there are no leaves (snow, bare or burned trees)."""
    import colorsys
    from skimage.feature import peak_local_max
    from skimage.segmentation import watershed
    a = np.array(im).astype(float)
    solid = a[..., 3] > 0
    h, w = solid.shape
    luma = 0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2]
    hsv = np.array([colorsys.rgb_to_hsv(*(a[y, x, :3] / 255)) if solid[y, x] else (0, 0, 0)
                    for y in range(h) for x in range(w)]).reshape(h, w, 3)
    hue, sat = hsv[..., 0] * 360, hsv[..., 1]
    rows = np.nonzero(solid.any(axis=1))[0]
    top, bottom = rows.min(), rows.max()
    lower = np.zeros_like(solid)                       # wood and bark only count where trunks are: an autumn
    lower[int(top + 0.5 * (bottom - top)):] = True     # canopy's dark orange leaves are not wood
    wood = (hue >= 5) & (hue <= 40) & (sat > 0.22) & (luma < 125) & lower
    bark = (sat < 0.16) & (luma > 95) & lower
    upper = np.zeros_like(solid)
    upper[:int(top + 0.78 * (bottom - top))] = True
    leaves = solid & ~wood & ~bark & upper & (sat > 0.2)
    if leaves.sum() < 60:
        return None
    blurred = ndimage.gaussian_filter(luma, 1.6)
    peaks = peak_local_max(blurred, min_distance=5, labels=leaves.astype(int))
    if len(peaks) < 2:
        return None
    markers = np.zeros((h, w), int)
    for i, (y, x) in enumerate(peaks, 1):
        markers[y, x] = i
    labels = watershed(-blurred, markers, mask=leaves)
    clumps = []
    keep = np.zeros_like(solid)
    for i in range(1, len(peaks) + 1):
        m = labels == i
        if m.sum() < 25 or np.nonzero(m)[0].mean() > bottom - 0.4 * (bottom - top):
            continue
        keep |= m
        clumps.append(m)
    if len(clumps) < 2:
        return None
    arr = np.array(im)
    trunk = arr.copy()
    trunk[keep] = 0
    inner = ndimage.binary_erosion(keep, iterations=2)
    inside = np.zeros_like(arr)
    inside[inner] = arr[inner]
    inside[inner, :3] = (arr[inner, :3] * 0.55).astype(np.uint8)
    out_clumps = []
    for m in clumps:
        ys, xs = np.nonzero(m)
        c = np.zeros_like(arr)
        c[m] = arr[m]
        box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        out_clumps.append((Image.fromarray(c, 'RGBA').crop(box), int(box[0]), int(box[1]), float(xs.mean()), float(ys.mean())))
    return Image.fromarray(trunk, 'RGBA'), Image.fromarray(inside, 'RGBA'), out_clumps


def wang_tiles(fill, patch):
    """tiles-and-mapgen: 16 edge-matched Wang tiles from the grass fill. An edge of colour 1 carries a patch
    of detail centred on the edge's middle; each tile draws its half, so the neighbour sharing the edge draws
    the other half and the patch is whole. Index = top + 2 right + 4 bottom + 8 left."""
    t = fill.width
    tiles = []
    for i in range(16):
        big = Image.new('RGBA', (t * 3, t * 3))
        for bit, (cx, cy) in ((1, (t // 2, 0)), (2, (t, t // 2)), (4, (t // 2, t)), (8, (0, t // 2))):
            if i & bit:
                big.alpha_composite(patch, (t + cx - patch.width // 2, t + cy - patch.height // 2))
        im = fill.copy()
        im.alpha_composite(big.crop((t, t, 2 * t, 2 * t)))
        tiles.append(im)
    return tiles


class WFC:
    """tiles-and-mapgen: wave function collapse. Modules have a weight and four sockets; neighbours must fit
    socket to socket. Pick the lowest-entropy open cell in the frontier (with a little noise), collapse it by
    weight, propagate with a stack; a contradiction restarts with the next seed."""

    def __init__(self, w, h, modules, fits, allowed, seed):
        self.w, self.h, self.mods = w, h, modules
        self.fits = fits
        self.allowed_at = allowed                       # (x, y) -> set of module indices allowed there
        self.seed = seed

    def _ok(self, a, b, d):
        sa, sb = self.mods[a]['sock'][d], self.mods[b]['sock'][(d + 2) % 4]
        return (sa, sb) in self.fits or (sb, sa) in self.fits

    def run(self, tries=30):
        for attempt in range(tries):
            out = self._run(random.Random(self.seed * 1000 + attempt))
            if out is not None:
                return out
        return None

    def _run(self, rng):
        n = len(self.mods)
        dom = {(x, y): set(self.allowed_at(x, y)) for y in range(self.h) for x in range(self.w)}
        dirs = ((0, -1), (1, 0), (0, 1), (-1, 0))     # N E S W
        def entropy(c):
            ws = [self.mods[m]['w'] for m in dom[c]]
            W_ = sum(ws)
            return math.log(W_) - sum(w * math.log(w) for w in ws) / W_ if W_ > 0 else 0
        def propagate(stack):
            while stack:
                c = stack.pop()
                for d, (dx, dy) in enumerate(dirs):
                    nb = (c[0] + dx, c[1] + dy)
                    if nb not in dom:
                        continue
                    keep = {b for b in dom[nb] if any(self._ok(a, b, d) for a in dom[c])}
                    if not keep:
                        return False
                    if keep != dom[nb]:
                        dom[nb] = keep
                        stack.append(nb)
            return True
        if not propagate(list(dom)):
            return None
        frontier = set()
        while True:
            open_cells = [c for c in (frontier or dom) if len(dom[c]) > 1]
            if not open_cells:
                open_cells = [c for c in dom if len(dom[c]) > 1]
                if not open_cells:
                    return {c: next(iter(v)) for c, v in dom.items()}
            c = min(open_cells, key=lambda q: entropy(q) + rng.random() * 0.3)
            ms = sorted(dom[c])
            r = rng.random() * sum(self.mods[m]['w'] for m in ms)
            for m in ms:
                r -= self.mods[m]['w']
                if r < 0:
                    break
            dom[c] = {m}
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    q = (c[0] + dx, c[1] + dy)
                    if q in dom:
                        frontier.add(q)
            if not propagate([c]):
                return None


def normal_map(im):
    """pixel-lighting: a normal map from the outline. Height rises over a bevel from the edge (a quarter
    circle), plus a little surface detail from the pixels' own brightness, blurred 0.7 px; the normal is the
    height's slope. Sprites about 30 px wide: bevel 5, top 12, detail 1.5 (smaller things a smaller bevel)."""
    a = np.array(im).astype(float)
    inside = a[..., 3] > 127
    if not inside.any():
        return Image.new('RGBA', im.size, (128, 128, 255, 0))
    bevel = 5.0 if im.width >= 24 else 3.0
    top = 12.0 * bevel / 5.0
    d = ndimage.distance_transform_edt(np.pad(inside, 1))[1:-1, 1:-1]
    r = np.clip(d / bevel, 0, 1)
    lum = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]) / 255
    h = top * np.sqrt(1 - (1 - r) ** 2) + 1.5 * (lum - lum[inside].mean())
    h[~inside] = 0
    h = ndimage.gaussian_filter(h, 0.7)
    gy, gx = np.gradient(h)
    n = np.stack([-gx, gy, np.ones_like(h)], axis=-1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    out_arr = np.zeros(a.shape, np.uint8)
    out_arr[..., :3] = np.round((n * 0.5 + 0.5) * 255).astype(np.uint8)
    out_arr[..., 3] = np.where(inside, 255, 0)
    return Image.fromarray(out_arr, 'RGBA')


def squash_frames(im):
    """foliage-and-props: a bush's squash as pre-drawn frames, scaled from its base (nearest): walking in
    (1.14, 0.86), (0.90, 1.10), (1.05, 0.95); walking out (1.07, 0.93), (0.95, 1.05)."""
    frames = []
    for sx, sy in ((1.14, 0.86), (0.90, 1.10), (1.05, 0.95), (1.07, 0.93), (0.95, 1.05)):
        fw, fh = max(1, round(im.width * sx)), max(1, round(im.height * sy))
        frames.append(im.resize((fw, fh), Image.NEAREST))
    return frames


def _foot(im):
    """Blocking feet: the bottom rows, 60% as wide as the pixels there, centred on them."""
    a = np.array(im.getchannel('A')) > 0
    band = max(4, min(8, im.height // 6))
    rows = a[-band:]
    xs = np.nonzero(rows.any(axis=0))[0]
    if len(xs) == 0:
        return None
    mid = (xs.min() + xs.max() + 1) / 2
    w = max(4, round((xs.max() + 1 - xs.min()) * 0.6))
    return [round(mid - w / 2), im.height - band, w, band]


class Area:
    def __init__(self, rid, cfg, m):
        self.id, self.cfg, self.m = rid, cfg, m
        self.rng = random.Random(cfg['seed'])
        self.grass = {(i, j): True for i in range(COLS + 1) for j in range(ROWS + 1)}
        self.free = np.ones((H, W), bool)            # where things may still go
        self.wet = np.zeros((H, W), bool)            # water or lava: not walkable
        self.props, self.blocks, self.lights = [], [], []
        self.anims = {}                              # prop index -> its animation (campfires)
        self.data = {'id': rid, 'name': cfg['name'], 'size': [W, H], 'tile': T}

    # ------------------------------------------------------------------ ground
    def path(self):
        cy = self.cfg['path_y']
        self.path_rows = []
        for i in range(COLS + 1):
            want = self.cfg['path_y'] + round(2.4 * math.sin(i / 4.3 + self.cfg['seed']))
            cy += (want > cy) - (want < cy)
            self.path_rows.append(cy)
            for j in range(cy, cy + 3):
                self.grass[(i, j)] = False
        for i, cy in enumerate(self.path_rows):      # keep things off the path (and a step either side)
            x0, x1 = max(0, i * T - 8), min(W, i * T + T + 8)
            self.free[max(0, cy * T - 18):min(H, (cy + 3) * T + 18), x0:x1] = False

    def path_y(self, x):
        i = min(len(self.path_rows) - 1, max(0, int(x // T)))
        return (self.path_rows[i] + 1.5) * T

    def ground(self):
        m = self.m
        pieces = {g: m.tile(g) for g in GRASS_OF_MASK.values()}
        detail_tiles = [m.tile(g) for name, cells in m.layers if name in DETAILS for g in set(cells.values())]
        gcols = [p[:3] for im in list(pieces.values()) + detail_tiles for p in im.getdata() if p[3]]
        dirt = m.tile(DIRT)
        dcols = [p[:3] for p in dirt.getdata() if p[3]]
        gmap, dmap = _ramp_map(gcols, self.cfg['grass']), _ramp_map(dcols, self.cfg['dirt'])
        raw_pieces, raw_dirt = dict(pieces), dirt
        pieces = {g: _recolour(im, gmap) for g, im in pieces.items()}
        dirt = _recolour(dirt, dmap)
        details = [_recolour(t, gmap) for t in detail_tiles]
        self.details = details
        wang = None
        if self.cfg.get('wang'):                       # Wang tiles break up the open grass (seeded coin flips per edge)
            patch_src = max(details, key=lambda t: sum(1 for p in t.getdata() if p[3]))
            patch = patch_src.crop(patch_src.getbbox())
            wang = wang_tiles(pieces[GRASS_OF_MASK[15]], patch)
            er = random.Random(self.cfg['seed'] + 99)
            self.rng_edges = {(k, x, y): er.random() < 0.3 for k in 'hv' for x in range(COLS + 2) for y in range(ROWS + 2)}
            self.wang_count = 16
        img = Image.new('RGBA', (W, H))
        for ty in range(ROWS):
            for tx in range(COLS):
                q = ((1, (tx, ty)), (2, (tx + 1, ty)), (4, (tx, ty + 1)), (8, (tx + 1, ty + 1)))
                mask = sum(b for b, c in q if self.grass[c])
                img.alpha_composite(dirt, (tx * T, ty * T))
                if mask == 15 and wang:
                    e = lambda key: 1 if self.rng_edges.get(key) else 0
                    idx = e(('h', tx, ty)) + 2 * e(('v', tx + 1, ty)) + 4 * e(('h', tx, ty + 1)) + 8 * e(('v', tx, ty))
                    img.alpha_composite(wang[idx], (tx * T, ty * T))
                    continue
                if mask:
                    img.alpha_composite(pieces[GRASS_OF_MASK.get(mask, GRASS_OF_MASK[15])], (tx * T, ty * T))
                if mask == 15 and self.free[ty * T + 8, tx * T + 8] and self.rng.random() < 0.10:
                    img.alpha_composite(self.rng.choice(details), (tx * T, ty * T))
        self.img = img
        if 'bare' in self.cfg:                         # the same ground before the snow came (snow-ice-trails)
            b = self.cfg['bare']
            bg, bd = _ramp_map(gcols, b['grass']), _ramp_map(dcols, b['dirt'])
            bpieces = {g: _recolour(im, bg) for g, im in raw_pieces.items()}
            bdirt = _recolour(raw_dirt, bd)
            bare = Image.new('RGBA', (W, H))
            for ty in range(ROWS):
                for tx in range(COLS):
                    q = ((1, (tx, ty)), (2, (tx + 1, ty)), (4, (tx, ty + 1)), (8, (tx + 1, ty + 1)))
                    mask = sum(bb for bb, c in q if self.grass[c])
                    bare.alpha_composite(bdirt, (tx * T, ty * T))
                    if mask:
                        bare.alpha_composite(bpieces[GRASS_OF_MASK.get(mask, GRASS_OF_MASK[15])], (tx * T, ty * T))
            self.bare = bare

    # ------------------------------------------------------------------ water, ice, lava
    def _blob(self, cx, cy, rx, ry):
        yy, xx = np.mgrid[0:H, 0:W]
        ang = np.arctan2(yy - cy, xx - cx)
        wob = 1 + 0.12 * np.sin(3 * ang + self.cfg['seed']) + 0.07 * np.sin(5 * ang + 1.3)
        return ((xx - cx) / (rx * wob)) ** 2 + ((yy - cy) / (ry * wob)) ** 2 <= 1

    def _set_dirt_under(self, mask):
        for (i, j) in list(self.grass):
            x, y = min(W - 1, i * T), min(H - 1, j * T)
            if mask[max(0, y - 2):y + 3, max(0, x - 2):x + 3].any():
                self.grass[(i, j)] = False

    def water(self):
        w = self.cfg.get('water')
        if not w:
            return
        if w['kind'] == 'pond':
            mask = self._blob(*w['at'], *w['r'])
        else:
            yy, xx = np.mgrid[0:H, 0:W]
            coast = H * w['coast'] + 18 * np.sin(xx / 57.0) + 9 * np.sin(xx / 23.0 + 1)
            mask = yy > coast
        self.wet |= mask
        self.free &= ~ndimage.binary_dilation(mask, iterations=10)
        self._set_dirt_under(mask)
        d = ndimage.distance_transform_edt(mask)
        noise = np.array(Image.fromarray((np.random.RandomState(self.cfg['seed']).rand(H, W) * 255).astype(np.uint8))
                         .filter(ImageFilter.GaussianBlur(8)), float)
        noise = (noise - noise.mean()) / max(1e-6, noise.std()) * 2.0
        v = np.clip((d + noise) / 32.0, 1 / 255, 1.0)
        arr = np.zeros((H, W, 4), np.uint8)
        arr[..., 0] = (v * 255).astype(np.uint8)
        arr[..., 3] = np.where(mask, 255, 0)
        Image.fromarray(arr, 'RGBA').save(out('sprites', 'overworld', f'{self.id}-water.png'))
        self.data['water'] = {'map': f'overworld/{self.id}-water.png', 'kind': w['kind'], 'colours': w['colours']}

    def ice(self):
        c = self.cfg.get('ice')
        if not c:
            return
        mask = self._blob(*c['at'], *c['r'])
        self._set_dirt_under(mask)
        self.ice_mask = mask
        self.free &= ~ndimage.binary_dilation(mask, iterations=6)

    def paint_ice(self):
        if not hasattr(self, 'ice_mask'):
            return
        tones = [_hex(t) for t in ('#426280', '#6890ac', '#92bace', '#bedce9', '#eaf6fb')]
        mask = self.ice_mask
        d = ndimage.distance_transform_edt(mask)
        rng = np.random.RandomState(3)
        noise = ndimage.uniform_filter(rng.rand(H, W), 5)
        pxs = [self.img.load()] + ([self.bare.load()] if hasattr(self, 'bare') else [])
        ys, xs = np.nonzero(mask)
        for y, x in zip(ys, xs):
            dd = d[y, x] + 1.2 * (noise[y, x] - 0.5) * 4
            t = 4 if dd < 2 else 3 if dd < 6 else 2 if dd < 14 else 1
            if dd > 3 and ((x - 1.4 * y) % 46 < 1.5 or (x - 1.4 * y + 5) % 46 < 0.8):
                t = 4                                 # glare streaks
            for px in pxs:
                px[int(x), int(y)] = (*tones[t], 255)
        cy, cx = np.mean(ys), np.mean(xs)               # five cracks, random walks out from the middle
        for k in range(5):
            x, y, a = cx + rng.randint(-20, 20), cy + rng.randint(-10, 10), rng.rand() * 6.28
            for _ in range(rng.randint(12, 25)):
                x, y, a = x + math.cos(a), y + 0.5 * math.sin(a), a + rng.uniform(-0.6, 0.6)
                if 0 <= int(y) < H and 0 <= int(x) < W and mask[int(y), int(x)]:
                    for px in pxs:
                        px[int(x), int(y)] = (*tones[0], 255)

    def lava(self):
        c = self.cfg.get('lava')
        if not c:
            return
        yy, xx = np.mgrid[0:H, 0:W]
        mid = W * c['x'] + c['amp'] * np.sin(yy / 61.0 + 0.7) + 8 * np.sin(yy / 23.0)
        half = c['half'] + 3 * np.sin(yy / 17.0)
        mask = np.abs(xx - mid) < half
        by = self.path_y(W * c['x'])
        mask &= ~(np.abs(yy - by) < 25)               # a rock bridge where the path crosses
        self.wet |= mask
        self.free &= ~ndimage.binary_dilation(mask, iterations=10)
        self._set_dirt_under(mask)
        self.lava_mask = mask
        d = ndimage.distance_transform_edt(mask)
        rng = np.random.RandomState(5)
        jitter = ndimage.uniform_filter(rng.rand(H, W), 7)
        row = np.where(d < 3, 0, np.where(d < 7, 1, 2))
        start = ((xx // 3) + (jitter * 24).astype(int) + row * 5) % 12
        arr = np.zeros((H, W, 4), np.uint8)
        arr[..., 0], arr[..., 1], arr[..., 2] = start, row, 12
        arr[..., 3] = np.where(mask, 255, 0)
        Image.fromarray(arr, 'RGBA').save(out('sprites', 'overworld', f'{self.id}-lava.png'))
        rings = [['#622826'] * 4 + ['#b0281c'] * 5 + ['#de481e'] * 2 + ['#622826'],
                 ['#b0281c'] * 3 + ['#de481e'] * 4 + ['#f67422'] * 3 + ['#fc922c'] * 2,
                 ['#f67422'] * 3 + ['#fc922c'] * 4 + ['#ffb238'] * 3 + ['#ffde60', '#fff0a0']]
        ramp = Image.new('RGBA', (12, 3))
        for r, ring in enumerate(rings):
            for i, col in enumerate(ring):
                ramp.putpixel((i, r), (*_hex(col), 255))
        ramp.save(out('sprites', 'overworld', f'{self.id}-lava-ramp.png'))
        self.data['lava'] = {'index': f'overworld/{self.id}-lava.png', 'ramp': f'overworld/{self.id}-lava-ramp.png',
                             'steps_per_s': 12}
        for y in range(20, H, 70):                     # the river glows
            xs = np.nonzero(mask[y])[0]
            if len(xs):
                self.lights.append([int(xs.mean()), y, 70, '#ff8a3d'])

    def light_banks(self):
        """Rock beside the lava moves toward red-brown in 3 hard bands (85%, 60%, 35%)."""
        if not hasattr(self, 'lava_mask'):
            return
        d = ndimage.distance_transform_edt(~self.lava_mask)
        px = self.img.load()
        warm = (0x8a, 0x3a, 0x1e)
        for amt, lo, hi in ((0.85, 0, 3), (0.6, 3, 6), (0.35, 6, 10)):
            ys, xs = np.nonzero((d > lo) & (d <= hi))
            for y, x in zip(ys, xs):
                r, g, b, a = px[int(x), int(y)]
                px[int(x), int(y)] = (round(r + (warm[0] - r) * amt * 0.5), round(g + (warm[1] - g) * amt * 0.5),
                                      round(b + (warm[2] - b) * amt * 0.5), a)

    def snow_stages(self):
        """The stage each pixel's snow arrives in (snow-ice-trails): 1 small clusters on open ground, 2 those
        grown and new ones, 3 most open ground, 4 the rest, sheltered spots last; 0 never (the trodden path,
        the ice). Seeds favour open ground: weight (1 - shelter)^2 + 0.03."""
        if not hasattr(self, 'bare'):
            return
        rng = np.random.RandomState(self.cfg['seed'])
        shelter = np.zeros((H, W))
        for im, x, y, base, blocks, sw in self.props:
            if im.height >= 40:
                shelter[max(0, base - 18):min(H, base + 10), max(0, x):min(W, x + im.width)] = 1
        shelter = ndimage.gaussian_filter(shelter, 6)
        shelter = shelter / max(1e-6, shelter.max()) * 0.9
        weight = (1 - shelter) ** 2 + 0.03
        flat = weight.ravel() / weight.sum()
        noise = ndimage.gaussian_filter(rng.rand(H, W), 1.2) - 0.5
        def clusters(n, r0, r1, grow=1.0):
            seeds = np.zeros((H, W), bool)
            radius = np.zeros((H, W))
            for i in rng.choice(H * W, n, p=flat):
                y, x = divmod(int(i), W)
                seeds[y, x] = True
                radius[y, x] = rng.uniform(r0, r1) * grow
            d, (iy, ix) = ndimage.distance_transform_edt(~seeds, return_indices=True)
            return (d + noise * 2.5) / np.maximum(radius[iy, ix], 0.5)
        first = clusters(440, 0.7, 2.6)
        second = clusters(720, 0.8, 2.8)
        stage = np.full((H, W), 4, np.uint8)
        stage[(shelter < 0.45) & (noise > 0.0)] = 3
        stage[(first / 3.2 <= 1) | (second / 2.2 <= 1)] = 3
        stage[(first / 2.4 <= 1) | (second / 1.6 <= 1)] = 2
        stage[first <= 1] = 1
        never = np.zeros((H, W), bool)
        for i, cy in enumerate(self.path_rows):          # the trodden path keeps clear
            never[max(0, cy * T + 4):min(H, (cy + 3) * T - 4), max(0, i * T - 4):min(W, i * T + T + 4)] = True
        if hasattr(self, 'ice_mask'):
            never |= self.ice_mask
        stage[never] = 0
        arr = np.zeros((H, W, 4), np.uint8)
        arr[..., 0] = stage
        arr[..., 3] = 255
        Image.fromarray(arr, 'RGBA').save(out('sprites', 'overworld', f'{self.id}-snow-stage.png'))
        self.bare.save(out('sprites', 'overworld', f'{self.id}-ground-bare.png'))
        self.data['snow_stages'] = {'bare': f'overworld/{self.id}-ground-bare.png', 'stage': f'overworld/{self.id}-snow-stage.png',
                                    'at_s': [2.5, 5.0, 8.0, 11.0]}
        print(f'regions: {self.id} snow stages: ' + ', '.join(f'{k} {np.mean(stage == k) * 100:.0f}%' for k in range(5)))

    def reflections(self):
        """Trees and bushes on the pond's far bank, flipped about their base, squashed to 55%, in three
        dark tones by brightness (pixel-water); stored in the water map's green channel, darker wins."""
        w = self.cfg.get('water')
        if not w or w['kind'] != 'pond':
            return
        path = out('sprites', 'overworld', f'{self.id}-water.png')
        arr = np.array(Image.open(path))
        water = arr[..., 3] > 0
        far = np.full(W, -1)
        for x in range(W):
            ys = np.nonzero(water[:, x])[0]
            if len(ys):
                far[x] = ys.min()
        lums = []
        for im, *_ in self.props:
            a = np.array(im)
            lums += list((0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2])[a[..., 3] > 0])
        dark_cut = np.percentile(lums, 15) if lums else 40
        refl = np.zeros((H, W), np.uint8)
        count = 0
        for im, x, y, base, blocks, sw in self.props:
            cx = min(W - 1, max(0, x + im.width // 2))
            if far[cx] < 0 or not (far[cx] - 30 <= base <= far[cx] + 6):
                continue
            a = np.array(im)
            lum = 0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2]
            count += 1
            r = 0
            while int(r / 0.55) < im.height:
                sy = im.height - 1 - int(r / 0.55)
                yy = base + r
                if 0 <= yy < H:
                    for sx in range(im.width):
                        xx = x + sx
                        if 0 <= xx < W and a[sy, sx, 3] and water[yy, xx]:
                            tone = 1 if lum[sy, sx] < dark_cut else 2 if lum[sy, sx] < 110 else 3
                            refl[yy, xx] = tone if refl[yy, xx] == 0 else min(refl[yy, xx], tone)
                r += 1
        arr[..., 1] = refl * 60
        Image.fromarray(arr, 'RGBA').save(path)
        print(f'regions: {self.id} pond reflects {count} props')

    def blocks_from(self, mask):
        """Not-walkable pixels as rects: 8 px cells more than half covered, merged along each row."""
        cell = 8
        for cy in range(0, H, cell):
            run = None
            for cx in range(0, W + cell, cell):
                hit = cx < W and mask[cy:cy + cell, cx:cx + cell].mean() > 0.5
                if hit and run is None:
                    run = cx
                elif not hit and run is not None:
                    self.blocks.append([run, cy, cx - run, cell])
                    run = None

    # ------------------------------------------------------------------ props
    def place(self, im, bx, by, gap=6, block=True, shadow=True, force=False):
        x, y = round(bx - im.width / 2), round(by - im.height)
        x = max(-im.width // 3, min(W - 2 * im.width // 3, x))
        fx0, fx1 = max(0, x + im.width // 4), min(W, x + 3 * im.width // 4)
        fy0, fy1 = max(0, by - 10), min(H, by + 2)
        if fx1 <= fx0 or fy1 <= fy0 or (not force and not self.free[fy0:fy1, fx0:fx1].all()):
            return False
        road = self.path_y((fx0 + fx1) / 2) + 24
        if not force and by > road and y + im.height * .12 < road:      # south of the road: it may not hide it
            return False
        self.free[max(0, by - 14 - gap):min(H, by + gap), max(0, x - gap):min(W, x + im.width + gap)] = False
        f = _foot(im) if block else None
        blocks = [[x + f[0], y + f[1], f[2], f[3]]] if f else []
        self.props.append((im, x, y, by, blocks, max(8, im.width // 2) if shadow else 0))
        return True

    def scatter(self):
        cfg, rng = self.cfg, self.rng
        border, big, small = _props(cfg['border']), _props(cfg['big']), _props(cfg['small'])
        w = cfg.get('water')
        if w and w['kind'] == 'pond':                  # trees on the far bank, for the pond to reflect
            cx, cy = w['at']
            rx, ry = w['r']
            for k, fx in enumerate((cx - rx * 0.55, cx, cx + rx * 0.5)):
                col = self.wet[:, int(fx)]
                top = int(np.nonzero(col)[0].min()) if col.any() else cy - ry
                self.place((border if k != 1 else small)[k % len(border if k != 1 else small)], int(fx), top - 3, force=True)
        if 'tint' in cfg:                              # a memory: every prop in the same sepia ramp
            border, big, small = ([_recolour(im, _ramp_map([p[:3] for p in im.getdata() if p[3]], cfg['tint'])) for im in pool]
                                  for pool in (border, big, small))
        for x in range(8, W, 36):                      # the edge of the area: a wall of big things
            self.place(rng.choice(border), x + rng.randint(-4, 4), rng.randint(44, 66))
        for y in range(110, H - 30, 46):
            self.place(rng.choice(border), rng.randint(6, 28), y + rng.randint(-8, 8))
            self.place(rng.choice(border), W - rng.randint(6, 28), y + rng.randint(-8, 8))
        for _ in range(400):
            if len(self.props) > 100:
                break
            pool = big if rng.random() < 0.3 else small
            x, y = rng.randint(30, W - 30), rng.randint(90, H - 30)
            if self.place(rng.choice(pool), x, y, gap=10) and 'glow' in cfg and pool is small and rng.random() < 0.4:
                self.lights.append([x, y - 8, 44, cfg['glow']])
        if 'shore' in cfg:                             # shells and corals along the tide line
            shore = _props(cfg['shore'])
            d = ndimage.distance_transform_edt(~self.wet)
            ys, xs = np.nonzero((d > 6) & (d < 14))
            for k in rng.sample(range(len(ys)), min(400, len(ys))):
                if sum(1 for p in self.props if p[0] in shore) >= 14:
                    break
                self.place(rng.choice(shore), int(xs[k]), int(ys[k]), gap=18, block=False)

    def fires(self):
        n = self.cfg.get('fires', 0)
        if not n:
            return
        sheet = Image.open(CAMPFIRE).convert('RGBA')
        n_frames = sheet.width // 32
        boxes = [sheet.crop((i * 32, 0, i * 32 + 32, 32)).getbbox() for i in range(n_frames)]
        box = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
        strip = Image.new('RGBA', ((box[2] - box[0]) * n_frames, box[3] - box[1]))
        for i in range(n_frames):
            strip.alpha_composite(sheet.crop((i * 32 + box[0], box[1], i * 32 + box[2], box[3])), ((box[2] - box[0]) * i, 0))
        strip.save(out('sprites', 'overworld', 'campfire.png'))
        frame = strip.crop((0, 0, box[2] - box[0], box[3] - box[1]))
        placed = 0
        for _ in range(300):
            if placed >= n:
                break
            x, y = self.rng.randint(40, W - 40), self.rng.randint(120, H - 60)
            if self.place(frame, x, y, gap=24, shadow=False):
                self.anims[len(self.props) - 1] = {'sheet': 'overworld/campfire.png', 'frames': n_frames, 'ms': 110}
                self.lights.append([x, y - 6, 64, '#ffc070'])
                placed += 1

    def wfc_details(self):
        """tiles-and-mapgen, the details pass: the open ground split into 8 px spots, laid out by wave function
        collapse. Fence pieces chain left end -> middles -> right end (runs of at least four, never stacked);
        flowers only beside the ruins; pebbles only on the path; tall tufts more likely beside it."""
        if not self.cfg.get('wfc'):
            return
        S = 8
        sw, sh = W // S, (H - 100) // S
        y0 = 92
        m = self.m
        def rail(g):                                   # the horizontal fence tile: the most rail across its middle
            a = np.array(m.tile(g))[..., 3] > 0
            return a[5:11].sum() if a[:, 0].any() and a[:, -1].any() else -1
        fence_tile = m.tile(max({g for n, c in m.layers if n == 'Fence' for g in c.values()}, key=rail))
        gmap = _ramp_map([p[:3] for p in fence_tile.getdata() if p[3]], self.cfg['tint']) if 'tint' in self.cfg else None
        if gmap:
            fence_tile = _recolour(fence_tile, gmap)
        left, right = fence_tile.crop((0, 0, 8, 16)), fence_tile.crop((8, 0, 16, 16))
        flower = [t.crop(t.getbbox()) for t in self.details if t.getbbox() and t.crop(t.getbbox()).width <= 10][:4]
        pebble = [im for im in _props([(ROCKS, 'Rock*_5_no_shadow')])][:2]
        if gmap:
            pebble = [_recolour(p, _ramp_map([q[:3] for q in p.getdata() if q[3]], self.cfg['tint'])) for p in pebble]
        mods = [{'name': 'empty', 'w': 2.6, 'sock': 'nnnn'},
                {'name': 'flower', 'w': 2.2, 'sock': 'nnnn'},
                {'name': 'pebble', 'w': 0.18, 'sock': 'nnnn'},
                {'name': 'tuft', 'w': 0.15, 'sock': 'nnnn'},
                {'name': 'fence-l', 'w': 1.2, 'sock': ['f', 'a1', 'f', 'n']},
                {'name': 'fence-m1', 'w': 1.2, 'sock': ['f', 'b1', 'f', 'a2']},
                {'name': 'fence-m2', 'w': 1.2, 'sock': ['f', 'c1', 'f', 'b2']},
                {'name': 'fence-r', 'w': 1.2, 'sock': ['f', 'n', 'f', 'c2']}]
        fits = {('n', 'n'), ('n', 'f'), ('a1', 'a2'), ('b1', 'b2'), ('c1', 'a2'), ('c1', 'c2')}
        ruins = np.zeros((H, W), bool)
        for im, x, y, base, blocks, sw_ in self.props:
            if im.height >= 30:
                ruins[max(0, base - 12):min(H, base + 12), max(0, x - 8):min(W, x + im.width + 8)] = True
        on_path = ~self.free & ~self.wet & ~ndimage.binary_dilation(ruins, iterations=2)
        path_px = np.zeros((H, W), bool)
        for i, cy in enumerate(self.path_rows):
            path_px[max(0, cy * T + 6):min(H, (cy + 3) * T - 6), max(0, i * T):min(W, i * T + T)] = True
        def allowed(sx, sy):
            x0, y = sx * S, y0 + sy * S
            cell = (slice(y, y + S), slice(x0, x0 + S))
            if self.wet[cell].any():
                return {0}
            if path_px[cell].mean() > 0.5:
                return {0, 2}
            if not self.free[cell].all():
                return {0, 1} if ruins[cell].any() else {0}
            near_path = path_px[max(0, y - S):y + 2 * S, max(0, x0 - S):x0 + 2 * S].any()
            near_ruin = ruins[max(0, y - 3 * S):y + 4 * S, max(0, x0 - 3 * S):x0 + 4 * S].any()
            return {0, 3} | ({4, 5, 6, 7} if near_ruin else set()) | ({1} if ruins[cell].any() else set())
        solved = WFC(sw, sh, mods, fits, allowed, self.cfg['seed']).run()
        if solved is None:
            print(f'regions: {self.id} WFC found no layout')
            return
        counts = {}
        for (sx, sy), k in solved.items():
            name = mods[k]['name']
            counts[name] = counts.get(name, 0) + 1
            x, y = sx * S, y0 + sy * S
            if name == 'flower' and flower:
                f = flower[(sx * 7 + sy) % len(flower)]
                self.img.alpha_composite(f, (x + (S - f.width) // 2, y + max(0, S - f.height)))
            elif name == 'pebble' and pebble:
                p = pebble[(sx + sy) % len(pebble)]
                self.img.alpha_composite(p, (x + (S - p.width) // 2, y + max(0, S - p.height)))
            elif name == 'tuft' and flower:
                f = flower[(sx * 3 + sy + 1) % len(flower)]
                self.img.alpha_composite(f, (x + (S - f.width) // 2, y + max(0, S - f.height)))
            elif name.startswith('fence'):
                piece = left if name in ('fence-l', 'fence-m2') else right
                self.props.append((piece, x, y + S - 16, y + S, [[x, y + S - 4, S, 4]], 0))
        self.wfc_counts = counts
        print(f'regions: {self.id} WFC details: ' + ', '.join(f'{v} {k}' for k, v in sorted(counts.items())))

    def tufts(self):
        n = self.cfg.get('tufts', 0)
        if not n:
            return
        sprites = []
        for t in self.details:                          # tall blades from the cottage pack's grass details
            bb = t.getbbox()
            if bb and bb[3] - bb[1] >= 9 and bb[2] - bb[0] <= 14:
                sprites.append(t.crop(bb))
        sprites = sprites[:6] or [t.crop(t.getbbox()) for t in self.details[:4] if t.getbbox()]
        at = []
        for _ in range(n * 6):
            if len(at) >= n:
                break
            cx, cy = self.rng.randint(30, W - 30), self.rng.randint(90, H - 30)
            for k in range(self.rng.randint(3, 6)):    # tufts grow in clumps, about 13 px apart in rows 8 px apart
                x, y = cx + (k % 3) * 13 + self.rng.randint(-2, 2), cy + (k // 3) * 8
                if 0 < x < W and 0 < y < H and self.free[min(H - 1, y), min(W - 1, x)] and not self.wet[min(H - 1, y), min(W - 1, x)]:
                    at.append([x, y, self.rng.randrange(len(sprites))])
        self.tuft_sprites, self.tuft_at = sprites, at

    def post_and_spawn(self):
        x = 84                                          # where the road comes in, the lantern post beside it
        y = round(self.path_y(x + 34)) - 28
        lamp = Image.open(LAMP).convert('RGBA')
        self.free[max(0, y - 40):y + 20, x - 30:x + 100] = True
        self.place(lamp, x + 34, y, gap=4)
        self.data['post'] = [x + 34, y]
        self.lights.append([x + 34, y - 30, 56, '#ffd27a'])
        self.data['spawns'] = {'post': [x, round(self.path_y(x)) + 4], 'start': [x, round(self.path_y(x)) + 4]}
        self.free[max(0, y - 60):y + 70, 0:x + 110] = False

    def people_and_foes(self, cast):
        rng = self.rng
        people = [p for p in cast['people'] if p['region'] == self.cfg['people']][:5]
        placed = []
        for k, p in enumerate(people):
            for _ in range(60):
                x = rng.randint(170, 380)
                y = self.path_y(x) + rng.choice([-1, 1]) * rng.randint(44, 104)
                if 40 < y < H - 20 and not self.wet[int(y), int(x)] and all(abs(x - a) + abs(y - b) > 36 for a, b in placed):
                    placed.append((x, y))
                    self.data.setdefault('people', []).append({**{k2: p[k2] for k2 in ('name', 'sheet', 'frame', 'anchor', 'dirs', 'anims')},
                                                               'pos': [round(x), round(y)], 'dir': 'down'})
                    break
        foes = []
        if 'fog' in self.cfg:
            self.data['fog'] = True
        for kind in self.cfg['foes']:
            for _ in range(80):
                x, y = rng.randint(440, W - 60), rng.randint(100, H - 50)
                if not self.wet[y, x] and all(abs(x - a) + abs(y - b) > 70 for a, b, _k in foes):
                    foes.append((x, y, kind))
                    break
        self.data['foes'] = [{'kind': k, 'pos': [x, y]} for x, y, k in foes]

    # ------------------------------------------------------------------ write
    def write(self):
        rid, data = self.id, self.data
        self.blocks_from(self.wet)
        props = self.props
        tufts = getattr(self, 'tuft_sprites', [])
        extras, wind, squash = [], {}, {}
        for i, (im, px, py, base, blocks, sw) in enumerate(props):
            if i in self.anims:
                continue
            if self.cfg.get('wind') and im.height >= 44 and im.width >= 36:
                split = split_tree(im)
                if split:
                    trunk, inside, clumps = split
                    k = len(extras)
                    extras += [trunk, inside] + [c[0] for c in clumps]
                    wind[i] = (k, clumps)
            elif 12 <= im.height <= 40 and im.width <= 40 and im.width >= 10:
                a = np.array(im)
                g = a[..., 1][a[..., 3] > 0].mean() > a[..., 0][a[..., 3] > 0].mean() * 1.1
                if g:
                    squash[i] = len(extras)
                    extras += squash_frames(im)
        items = [p[0] for p in props] + tufts + extras
        order = sorted(range(len(items)), key=lambda i: -items[i].height)
        aw, x, y, row, places = 512, 0, 0, 0, [None] * len(items)
        for i in order:
            im = items[i]
            if x + im.width > aw:
                x, y, row = 0, y + row + 1, 0
            places[i] = (x, y)
            x, row = x + im.width + 1, max(row, im.height)
        atlas = Image.new('RGBA', (aw, y + row))
        for i, im in enumerate(items):
            atlas.alpha_composite(im, places[i])
        atlas.save(out('sprites', 'overworld', f'{rid}-props.png'))
        if 'dark' in self.cfg:                         # normals for the stepped light on props in the dark
            normals = Image.new('RGBA', atlas.size, (128, 128, 255, 0))
            for i, im in enumerate(items):
                normals.alpha_composite(normal_map(im), places[i])
            normals.save(out('sprites', 'overworld', f'{rid}-props-normal.png'))
            data['props_normal'] = f'overworld/{rid}-props-normal.png'
        self.img.save(out('sprites', 'overworld', f'{rid}-ground.png'))
        data['ground'] = f'overworld/{rid}-ground.png'
        data['props_sheet'] = f'overworld/{rid}-props.png'
        e0 = len(props) + len(tufts)
        rect = lambda j: [*places[e0 + j], extras[j].width, extras[j].height]
        data['props'] = []
        for i, (im, px, py, base, blocks, sw) in enumerate(props):
            p = {'rect': [*places[i], im.width, im.height], 'pos': [px, py], 'base': base, 'blocks': blocks, 'shadow': sw}
            if i in self.anims:
                p['anim'] = self.anims[i]
            if i in wind:
                k, clumps = wind[i]
                cx = sum(c[3] for c in clumps) / len(clumps)
                cy = sum(c[4] for c in clumps) / len(clumps)
                half = max(1.0, max(abs(c[3] - cx) for c in clumps), max(abs(c[4] - cy) for c in clumps))
                p['wind'] = {'trunk': rect(k), 'inside': rect(k + 1),
                             'clumps': [[*rect(k + 2 + n), c[1], c[2], round(0.35 + 0.65 * min(1.0, math.hypot(c[3] - cx, c[4] - cy) / half), 2)]
                                        for n, c in enumerate(clumps)]}
            if i in squash:
                p['squash'] = [rect(squash[i] + n) for n in range(5)]
            data['props'].append(p)
        if tufts:
            n = len(props)
            data['tufts'] = {'sprites': [[*places[n + i], im.width, im.height] for i, im in enumerate(tufts)],
                             'at': self.tuft_at}
        data['blocks'] = self.blocks + [[-8, -8, W + 16, 8], [-8, H, W + 16, 8], [-8, 0, 8, H], [W, 0, 8, H]]
        data['lights'] = self.lights
        for k in ('weather', 'dark'):
            if k in self.cfg:
                data[k] = self.cfg[k]
        data['source'] = 'CraftPix packs (trees, bushes, rocks, crystals, ruins, forest, seabed, fields, home); licence: use in the game, no raw files'
        with open(out('sprites', 'overworld', f'{rid}.json'), 'w') as f:
            json.dump(data, f, indent=1)
        # a review image with the water and lava drawn flat
        prev = self.img.copy()
        if 'water' in data:
            wm = Image.open(out('sprites', 'overworld', f'{rid}-water.png')).getchannel('A')
            prev.paste(Image.new('RGBA', prev.size, (*_hex(data['water']['colours'][1]), 255)), mask=wm)
        if 'lava' in data:
            lm = Image.open(out('sprites', 'overworld', f'{rid}-lava.png')).getchannel('A')
            prev.paste(Image.new('RGBA', prev.size, (0xf6, 0x74, 0x22, 255)), mask=lm)
        for im, px, py, *_ in sorted(props, key=lambda p: p[3]):
            prev.alpha_composite(im, (px, py))
        for x, y, i in getattr(self, 'tuft_at', []):
            t = tufts[i]
            prev.alpha_composite(t, (x - t.width // 2, y - t.height))
        prev.save(out('previews', 'overworld', f'{rid}.png'))
        print(f'regions: {rid}: {len(wind)} trees in the wind, {len(squash)} bushes that squash')
        print(f'regions: {rid} ({data["name"]}): {len(props)} props, {len(data.get("people", []))} people, '
              f'{len(data["foes"])} foes, {len(self.blocks)} water/lava blocks')


def chest_sheet():
    """Five drawings of a lid that goes up, as the pack has them, and a sixth: open, and nothing in it any more."""
    chest = Image.open(CHEST).convert('RGBA').crop((0, 128, 160, 160))
    a = np.array(chest.crop((128, 0, 160, 32)))
    r, g, b = (a[..., i].astype(int) for i in range(3))
    gold = (a[..., 3] > 0) & (r > 150) & (r - b > 90) & (g > 70)
    gold = ndimage.binary_closing(np.pad(gold, 2), np.ones((3, 3)))[2:-2, 2:-2] & (a[..., 3] > 0)
    ys, xs = np.nonzero(gold.any(1))[0], np.nonzero(gold.any(0))[0]
    gold[ys[0] - 1:ys[-1] + 1, xs[0]:xs[-1] + 1] |= (r - b > 34)[ys[0] - 1:ys[-1] + 1, xs[0]:xs[-1] + 1]          # (and its dark coins)
    for y, x in zip(*np.nonzero(gold)):                  # one looks at its back wall, and lower down at its floor
        a[y, x, :3] = (38, 22, 34) if y < ys[0] + 3 else (58, 34, 40) if y < ys[-1] - 1 else (82, 50, 44)
    got = Image.new('RGBA', (192, 32))
    got.paste(chest, (0, 0))
    got.paste(Image.fromarray(a, 'RGBA'), (160, 0))
    return got


def our_wood(a):
    """The pack's lantern post is salmon red with black lines. Ours is of the wood that everything else is made of, and has the light border of what one walks through."""
    from maps.kit import slim
    from maps.slant import WOOD, rgb
    a = a.copy()
    r, g, b = (a[..., i].astype(float) for i in range(3))
    red, l = (a[..., 3] > 0) & (r > g * 1.35) & (r > 70), 0.3 * r + 0.59 * g + 0.11 * b
    k = np.clip(np.round(np.interp(l, [70, 95, 118, 150], [1, 2, 3, 5])), 1, 5).astype(int)
    a[red, :3] = np.array([rgb(c) for c in WOOD])[k][red]
    return np.array(slim(Image.fromarray(a, 'RGBA')))


def react_props():
    """foliage-and-props: the props that react, as pre-drawn frames. The lantern post split into the post and
    its lantern in six poses (RotSprite about the hook, 0.11 rad apart); the chest's lid frames; the rooster's
    idle and walk rows (down, up, right, left)."""
    from builders.reprocess import rotsprite
    lamp = our_wood(np.array(Image.open(LAMP).convert('RGBA')))
    h, w = lamp.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    head = (xx >= 14) & (yy >= 7) & (yy <= 16) & (lamp[..., 3] > 0)
    post = lamp.copy()
    post[head] = 0
    Image.fromarray(post, 'RGBA').save(out('sprites', 'overworld', 'lamp-post.png'))
    cell = np.zeros((24, 24, 4), np.uint8)               # the lantern on a canvas with its hook at (12, 3)
    ys, xs = np.nonzero(head)
    hook = (16, 6)
    for y, x in zip(ys, xs):
        cell[y - hook[1] + 3, x - hook[0] + 12] = lamp[y, x]
    poses = [rotsprite(cell, -math.degrees(k * 0.11), (12, 3)) for k in range(-3, 3)]
    strip = np.concatenate(poses, axis=1)
    Image.fromarray(strip, 'RGBA').save(out('sprites', 'overworld', 'lamp-swing.png'))
    chest_sheet().save(out('sprites', 'overworld', 'chest.png'))
    Image.open(ROOSTER).convert('RGBA').save(out('sprites', 'overworld', 'rooster.png'))
    data = {'post': {'sheet': 'overworld/lamp-post.png', 'swing': 'overworld/lamp-swing.png', 'cell': 24,
                     'hook': [hook[0], hook[1]], 'size': [w, h]},
            'chest': {'sheet': 'overworld/chest.png', 'cell': 32, 'frames': 6},
            'rooster': {'sheet': 'overworld/rooster.png', 'cell': 32, 'idle': 0, 'walk': 4, 'dirs': ['down', 'up', 'left', 'right']}}
    with open(out('sprites', 'overworld', 'react.json'), 'w') as f:
        json.dump(data, f, indent=1)
    return data


def _mark_post(data):
    """The lantern post's prop is drawn by the game's swinging lantern instead (it keeps its blocks)."""
    px, py = data['post']
    for p in data['props']:
        if p['base'] == py and abs(p['pos'][0] + p['rect'][2] / 2 - px) <= 2 and p['rect'][3] == 35:
            p['post'] = True


def build():
    if not os.path.isdir(os.path.join(VENDOR, 'trees')):
        print(f'regions: skipped, the CraftPix packs are not in {VENDOR}')
        return
    m = Map(os.path.join(VENDOR, 'main-characters-home', 'Tiled_files', 'Exterior.tmx'))
    with open(os.path.join(ROOT, 'sprites', 'npc', 'cast.json')) as f:
        cast = json.load(f)
    from builders import daynight
    react_props()
    with open(out('sprites', 'overworld', 'mae-house.json')) as f:
        cottage = json.load(f)
    _mark_post(cottage)
    ox, oy = WEST * T, NORTH * T                        # where the cottage's own map lies in it
    cottage['critters'] = [{'kind': 'rooster', 'pos': [180 + ox, 192 + oy]}, {'kind': 'rooster', 'pos': [292 + ox, 184 + oy]}]
    cottage['chests'] = [{'pos': [128 + ox, 184 + oy], 'loot': True}]
    cottage['flock'] = {'kind': 'birds', 'centre': [340, 170], 'swing': [190, 40]}
    cottage['laundry'] = {'from': list(LINE[0]), 'to': list(LINE[1])}
    with open(out('sprites', 'overworld', 'mae-house.json'), 'w') as f:
        json.dump(cottage, f, indent=1)
    daynight.build()
    areas = [{'id': 'mae-house', 'name': "Mae's Cottage", 'region': 'wickhaven', 'bosses': LAIRS['mae-house']},
             {'id': 'wickhaven-night', 'name': 'Wickhaven at Night', 'region': 'wickhaven', 'bosses': LAIRS['wickhaven-night']}]
    for rid, cfg in REGIONS.items():
        a = Area(rid, cfg, m)
        a.path()
        a.water()
        a.ice()
        a.lava()
        a.post_and_spawn()
        a.ground()
        a.paint_ice()
        a.light_banks()
        a.fires()
        a.scatter()
        a.wfc_details()
        a.tufts()
        a.reflections()
        a.snow_stages()
        a.people_and_foes(cast)
        a.write()
        with open(out('sprites', 'overworld', f'{rid}.json')) as f:
            d = json.load(f)
        _mark_post(d)
        d.update(EXTRAS.get(rid, {}))
        with open(out('sprites', 'overworld', f'{rid}.json'), 'w') as f:
            json.dump(d, f, indent=1)
        areas.append({'id': rid, 'name': cfg['name'], 'region': rid, 'bosses': LAIRS.get(rid, [])})
    areas.sort(key=lambda a: ORDER.index(a['id']))
    with open(out('sprites', 'overworld', 'areas.json'), 'w') as f:
        json.dump(areas, f, indent=1)
