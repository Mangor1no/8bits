"""What every map is built with (maps/<name>.py holds one map's plan: what stands where, and why).

A map is a whole region, some sixty screens of it, and a place first: landmarks to walk towards, ways that lead there, and things
that stand together because somebody put them there. Roads, water, hills, houses, glades and hunting grounds are laid out by hand in
its plan; what fills a wood or a meadow is strewn by rules of the plan's own.

`Land` keeps the ground as masks one pixel fine (road, water, paving, lawn) and paints it: turf that overhangs its edges, bricks
that wear out towards the edge of a road, kerbs round a lawn, banks along the water. `bake` then writes, under sprites/overworld/:
  <id>/props.png, props-snow.png  all that stands on it, packed; and the same under snow, which lies on what faces the sky and leaves the walls bare
  <id>/<layer>-<column>-<row>.png the ground in pieces, because a region is far too big for one picture:
      ground, snow                the ground, bare and white
      water                       the distance from land (the water shader)
      shade-day, shade-afternoon  the shadows that the sun casts: straight towards the viewer, short by day, longer in the afternoon
      lit                         window panes and lamp glass alight, where nothing stands in front of them
      wet                         puddles
  <id>.json                       what stands where, the outlines of all that stops one, lamps, hunting grounds, people, ways out
Needs numpy and scipy (scripts/art maps) and the CraftPix packs."""
import base64
import functools
import json
import math
import multiprocessing
import os
import queue
import zlib

import numpy as np
from PIL import Image
from scipy import ndimage

from builders.common import ROOT, out
from lib.tmx import Map

VENDOR = os.path.join(ROOT, 'vendor', 'craftpix')
SPRITES = os.path.join(ROOT, 'sprites')


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


@functools.lru_cache(None)
def vendor(*p):
    return grade(Image.open(os.path.join(VENDOR, *p)))


def named(what, im):
    """The same picture, said to be of this type."""
    im.what = what
    return im


def trim(im):
    box = im.getbbox()
    out = named(getattr(im, 'what', None), im.crop(box))
    if getattr(im, 'flat', None) is not None:                                  # (which of its pixels lie flat: a lid, the top of a crate)
        out.flat = im.flat[box[1]:box[3], box[0]:box[2]]
    return out


HEAD = 3                                                                         # px over every thing on the sheet: snow lies on it there, and isn't cut off ("Snow on barrel looks clipped")


def roomy(im):
    out = named(getattr(im, 'what', None), Image.new('RGBA', (im.width, im.height + HEAD)))
    out.paste(im, (0, HEAD))
    for k in ('roofs', 'flat'):
        if getattr(im, k, None) is not None:
            setattr(out, k, np.pad(getattr(im, k), ((HEAD, 0), (0, 0))))
    return out


# What stops one is decided by the type of a thing, never by its size (the user: "Don't limit them by pixel, limit them by the type of props"). What is built or rooted does; what lies or stands about
# loose, what hangs, and every pole doesn't: small rocks, washing lines, posts, lamps, baskets, crates, barrels, benches, gravestones, stakes, fires. Whoever wants another one to count adds it here. A type is what
# a thing looks like: a mushroom with a trunk is a tree, a bale is a bale whether it lies alone or in a stack, beans as high as Lio are bushes, a barricade is a wall.
LYING = {'log', 'trunk', 'boat', 'mound', 'burrow', 'washstone'}                   # these lie on the ground along all of their length, slanting: their shadow follows that line ("This log shadow is bugged")
HITBOX = {'house', 'wall', 'gate', 'fence', 'well', 'stall', 'monument', 'fountain', 'pier',               # what people built
          'tree', 'bush', 'boulder', 'menhir', 'ruin',                                                      # what grows, and rock as high as a man
          'hearth', 'shrine', 'idol', 'shell', 'bramble',                                                   # the beastkin's carved posts, the stone shells of their dead; and Bramble, who is as big as a hill
          'tent', 'straw', 'thorns', 'tomb', 'mine', 'altar', 'charred', 'watchtower', 'sawbench', 'woodpile', 'wagon', 'boat', 'hay', 'haystack', 'kiln', 'trunk', 'den', 'burrow', 'feast',
          'hives', 'mound', 'trellis'}       # and the big things in the camps
ROUND = {'tree', 'bush', 'boulder', 'menhir', 'well', 'fountain', 'thorns', 'hay', 'haystack', 'hearth', 'idol', 'shell', 'kiln', 'mound'}      # these have a round foot: one glides along it
CLEAR = 'dew', 'flood'                                                          # of what lies in puddles (ground.LIQUID) this is water: it moves as the river does
SWAYS = {'blossoms', 'fern', 'tuft', 'reeds'}                                  # one walks through these, and they bend (the user: "Make these flowers wiggle when the character moves inside like the tall grasses")
PLANTS = {'tree', 'bush', 'fern', 'tuft', 'twig', 'blossoms', 'reeds', 'mushroom', None}                      # behind these a thing may stand: that is a wood (None: a crop, a rail)
NATURE = {'stone', 'boulder', 'stump', 'log', 'rubble'}                                                       # nobody put these there
LOOSE = NATURE | {'lamp', 'basket', 'barrel', 'crates', 'sacks', 'stake', 'bench', 'table', 'tub', 'rack', 'spikes', 'cart', 'coal', 'cage', 'post', 'lamp_post', 'planter', 'pot', 'drum', 'board', 'hive', 'well', 'candle', 'sign', 'grave'}   # what can be moved


THIN, FIRM, JOINT_ = (0.45, 0.42, 0.51), (0.38, 0.33, 0.42), (0.52, 0.47, 0.57)     # the line round what one walks through (the user's choice out of five: 0.73 was "too light"); round what stops one; between the parts of a thing
INK = (51, 34, 46)                                                               # (slant.LINE: what everything is drawn with)


def slim(im, solid=False, firm=None):
    """No thick black borders ("check the props that have bold black border and reduce theirs (flowers, beehives, etc)", the user, 2027-01-02). The line round a thing is one px wide and takes the colour of what lies inside it, only
    darker: a good deal darker round what stops one than round what one can walk through ("Props that can be walk-through should have lighter/slimmer border than props that have hitbox"), and lighter again between its own parts.
    What is dark because it is a hole stays so, and so do eyes and letters: whatever doesn't hang together with the border. No line gets darker than it was. Of a house only the border changes, of what grows and of rock no second
    row (that is its shade)."""
    a, what = np.array(im.convert('RGBA')), getattr(im, 'what', None)
    a[a[..., 3] < 128] = 0                                                        # (no half pixels)
    a[a[..., 3] > 127, 3] = 255
    on, l = a[..., 3] > 0, lum(a)
    far = ndimage.distance_transform_cdt(np.pad(on, 1), 'taxicab')[1:-1, 1:-1]
    ink = on & (np.abs(a[..., :3].astype(int) - INK).max(-1) <= 8)
    rim = on & (far == 1) & ((l < 64) | ink if solid else l < 92)
    dark = on & (ink if what in PLANTS | NATURE else ink | (far == 2) & (l < 56)) & ~rim & (what not in ('house', 'gate'))
    hole = ndimage.binary_dilation(ndimage.binary_opening(dark | rim, np.ones((4, 4))), np.ones((3, 3))) & dark
    net, _ = ndimage.label(dark & ~hole | rim, np.ones((3, 3)))                       # the lines that hang together with the border
    line = dark & ~hole & np.isin(net, np.unique(net[rim])) if rim.any() else dark & False
    body = on & ~rim & ~line & ~ink & (l > 52)
    if not rim.any() or body.sum() < 6:
        return im
    at = ndimage.distance_transform_edt(~body, return_distances=False, return_indices=True)
    near = a[at[0], at[1], :3].copy()
    for m, k in ((rim, (firm or FIRM) if solid else THIN), (line, JOINT_)):
        new = (near * np.array(k)).astype(np.uint8)
        m = m & (lum(new) > l)
        a[m, :3] = new[m]
    out = named(getattr(im, 'what', None), Image.fromarray(a, 'RGBA').copy())
    for k in ('roofs', 'flat'):
        if getattr(im, k, None) is not None:
            setattr(out, k, getattr(im, k))
    return out


def makers(space, **types_):
    """Whatever a function of this module draws is of the type that the function is called, or that is given for it."""
    def typed(what, f):
        @functools.wraps(f)
        def made(*a, **k):
            got, of = f(*a, **k), next((getattr(q, 'what', None) for q in a if isinstance(q, Image.Image)), None)
            return named(of or what, got) if isinstance(got, Image.Image) else got           # (what is made of a picture stays what it was)
        return made
    for name, f in [*space.items()]:
        if callable(f) and not isinstance(f, type) and getattr(f, '__module__', None) == space['__name__'] and getattr(f, '__name__', '') == name:
            space[name] = typed(types_.get(name, name), f)


def grade(im):
    """The packs' colours, tuned to ours: greens away from yellow, everything fuller, the dark tones towards blue-violet."""
    a = np.array(im.convert('RGBA')).astype(np.float32)
    m = a[..., 3] > 0
    if not m.any():
        return im
    h, s = hue_sat(a)
    l = lum(a)[..., None]
    c = a[..., :3]
    c = l + (c - l) * np.where((h > 60) & (h < 170), np.where(s > 0.62, 0.86, 1.40), 1.12)[..., None]
    leaf = ((h > 60) & (h < 150) & (s > 0.2))[..., None]
    c = np.where(leaf, c * (0.82, 1.02, 0.98) + (0, 0, 6), c)
    c = (c - 118) * 1.08 + 118
    c = c + np.clip((70 - l) / 70, 0, 1) * np.array((2, -4, 12))
    a[..., :3] = np.clip(c, 0, 255)
    return Image.fromarray(a.astype(np.uint8), 'RGBA').copy()


def alone(im):
    """A thing cut from a sheet without what its neighbour left in the box: small pieces that the box's edge cuts through."""
    a = np.array(im)
    n, k = ndimage.label(a[..., 3] > 0, np.ones((3, 3)))
    if k < 2:
        return im
    size = np.bincount(n.ravel())
    size[0] = 0
    for i in set(np.concatenate([n[0], n[-1], n[:, 0], n[:, -1]])) - {0}:
        if size[i] < 0.3 * size.max():
            a[n == i] = 0
    return Image.fromarray(a, 'RGBA').copy()


def tiled(pack, layers, plan='Tiled_files/Exterior.tmx'):
    return grade(trim(Map(os.path.join(VENDOR, pack, plan)).render(layers)))


def lum(a):
    return a[..., 0] * 0.3 + a[..., 1] * 0.59 + a[..., 2] * 0.11


def hue_sat(a):
    """Hue in degrees and saturation, of an array of colours."""
    a = a[..., :3].astype(float) / 255
    hi, lo = a.max(-1), a.min(-1)
    d = np.where(hi > lo, hi - lo, 1)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    h = np.where(hi == r, (g - b) / d % 6, np.where(hi == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    return np.where(hi > lo, h, 0), np.where(hi > 0, (hi - lo) / np.where(hi > 0, hi, 1), 0)


def ramped(im, ramp, pick=None):
    """The picture in another ramp, tone for tone by brightness. `pick(hue, sat, lum)` says which of its pixels."""
    a = np.array(im.convert('RGBA'))
    h, s = hue_sat(a)
    l = lum(a)
    m = a[..., 3] > 0
    if pick:
        m &= pick(h, s, l)
    if not m.any():
        return im
    lo, hi = np.percentile(l[m], [2, 98])
    r = np.array([rgb(c) for c in ramp])
    k = np.clip(((l - lo) / max(1, hi - lo) * len(r)).astype(int), 0, len(r) - 1)
    a[m, :3] = r[k[m]]
    return Image.fromarray(a, 'RGBA').copy()


RED = lambda h, s, l: ((h < 14) | (h > 335)) & (s > 0.45)


def noise(shape, scale, seed):
    """Smooth noise, 0 to 1, with bumps about `scale` pixels wide."""
    rng = np.random.default_rng(seed)
    h, w = shape
    g = rng.random((h // scale + 3, w // scale + 3))
    n = ndimage.zoom(g.astype(np.float32), scale, order=3)[scale // 2:scale // 2 + h, scale // 2:scale // 2 + w]
    return np.clip((n - 0.5) * 1.15 + 0.5, 0, 1)


class Land:
    # the water's tones; no pixel of it ever has another colour. 0 to 4: from what is mirrored darkly to the light of the sky, 5 a glint, 6 foam, 7 shallow over mud, 8 and 9 the far
    # bank's mud and grass as the water mirrors them, 10 to 13 lily pads, 14 where the sky's light is a little weaker
    WATER = ['#21404f', '#2a5163', '#35687c', '#47828f', '#629ea9', '#86bdc0', '#d8efe8', '#6a9788', '#36444a', '#37594c', '#2f4f38', '#4f7440', '#7e9a50', '#e2b0b8', '#5b97a3']

    def __init__(self, w, h, seed):
        self.w, self.h, self.seed = w, h, seed
        self.rng = np.random.default_rng(seed)
        self.Y, self.X = np.mgrid[0:h, 0:w].astype(np.int32)
        z = lambda: np.zeros((h, w), bool)
        self.road, self.water, self.lawn, self.solid, self.high, self.soil, self.free = z(), z(), z(), z(), z(), z(), z()
        self.grove, self.cobble, self.stairs, self.dim = z(), z(), z(), None
        self.sand, self.sea = z(), z()                  # the beach; and so much of the water is the sea: waves come in there (`coast`, `beach`)
        self.quay, self.walled, self.nacre, self.cracked = z(), z(), z(), z()          # a walled shore, and its wall (`wharf`); where the paving is of shells (ground._nacre); mud that has dried and split
        self.limed, self.lagoon, self.low = z(), z(), z()                              # walls and stairs that people have built and whitewashed (`terrace`); the sea where it is so shallow that one walks through it; and walls so low that one steps up
        self.shrubs = []                                # the bushes of this land, if they are not those of the woods
        self.plaka = False                              # paved as on the islands: slabs, and whitewash between them (ground._plaka)
        self.wobble = (noise((h, w), 22, seed + 1) - 0.5) * 2
        self.ripple = (noise((h, w), 7, seed + 2) - 0.5) * 2
        self.free_way = z()                             # where one walks over water: bridges
        self.flow = np.zeros((h, w), np.uint8)          # which way a stream runs: 0 it stands, 1 east, 2 south-east, 3 south ... 8 north-east
        self.still = z()                                # ponds and lakes
        self.pads = []                                  # lily pads: [(picture, x, y)]
        self.town, self.lanes = z(), []                 # inside the walls; the lanes' lines
        self.beds = []                                  # flower beds: (x, y, half as wide, half as deep)
        self.flags, self.slabs = False, None            # paved with flat stones in moss (ground._flags), not with cobbles
        self.streets, self.paths = None, z()            # the paved streets alone, without the ways up to the doors; and such ways of earth
        self.market = None                              # the outline of the market place, if there is one: on it things may stand though it is paved
        self.tones = {}                                 # what this land has in colours of its own: {'summer' or 'winter': {name of a ramp in maps/ground.py: the ramp}}
        self.trod = z()                                 # lanes in the tall grass: trodden by those who live at their ends
        self.tall = np.zeros((h // 8, w // 12), np.uint8)   # the tall grass, for every 12 x 8 px (maps/grass.py)
        self.face = z()                                 # the rock faces of the high ground,
        self.depth, self.foot, self.down = (np.zeros((self.h, self.w), np.float32) for _ in range(3))     # and where on them a pixel is
        self.doors, self.moving = [], []
        self.stamps, self.props, self.blocks, self.lamps, self.glass = [], [], [], [], []
        self.courses = []                               # the roads and streets: [(through which points, how wide)]
        self.casts = []                                 # what only throws a shadow: the things that move are no props
        self.hung = []                                  # [x0, y0, x1, y1] of each line between two poles; y1 is 6 px below its foot
        self.starts = []
        self.planted = np.zeros((self.h, self.w), bool)                             # flower beds
        self.thin, self.round, self.nameless = [], set(), []                       # the feet of what stops nobody, for whoever looks for a free place; which feet are round; and what has no type
        self.shown = []                                 # what has to stay in sight: [(x, y, so wide, so high)]
        self.pours = []                                 # what lies about in puddles: [(of what, x, y, rx, ry)]
        self.falls = []                                 # where the water comes down a cliff: {pictures, pos, base} (maps/cascade.py)

    # ---- the plan
    def _far(self, points, most):
        """The distance of each pixel from a line, and how far along it (0 to 1) its nearest point lies. Nothing is reckoned further off than `most`."""
        best, along = np.full((self.h, self.w), 1e9, np.float32), np.zeros((self.h, self.w), np.float32)
        pts = self._curve(points)
        n = len(pts) - 1
        for i in range(n):
            (ax, ay), (bx, by) = pts[i], pts[i + 1]
            x0, x1 = int(max(0, min(ax, bx) - most)), int(min(self.w, max(ax, bx) + most + 1))
            y0, y1 = int(max(0, min(ay, by) - most)), int(min(self.h, max(ay, by) + most + 1))
            if x0 >= x1 or y0 >= y1:
                continue
            here = np.s_[y0:y1, x0:x1]
            X, Y = self.X[here], self.Y[here]
            dx, dy = bx - ax, by - ay
            k = np.clip(((X - ax) * dx + (Y - ay) * dy) / max(1e-6, dx * dx + dy * dy), 0, 1)
            d = np.hypot(X - ax - k * dx, Y - ay - k * dy)
            near = d < best[here]
            best[here][near], along[here][near] = d[near], (i + k[near]) / n
        return best, along

    @staticmethod
    def _curve(p, steps=8):
        """Through every point, rounded (Catmull-Rom)."""
        if len(p) < 3:
            return p
        q = [p[0]] + list(p) + [p[-1]]
        got = []
        for i in range(1, len(q) - 2):
            for s in range(steps):
                t = s / steps
                got.append(tuple(0.5 * (2 * q[i][k] + (q[i + 1][k] - q[i - 1][k]) * t + (2 * q[i - 1][k] - 5 * q[i][k] + 4 * q[i + 1][k] - q[i + 2][k]) * t * t
                                       + (3 * q[i][k] - q[i - 1][k] - 3 * q[i + 1][k] + q[i + 2][k]) * t ** 3) for k in (0, 1)))
        return got + [p[-1]]

    def way(self, points, wide, rough=3.0):
        """A road through these points, so wide."""
        self.courses.append((points, wide))
        d, _ = self._far(points, wide)
        edge = wide / 2 + self.wobble * rough + self.ripple * 1.2
        self.road |= d < edge

    def lane(self, points, wide=50, rough=7.0):
        """No road: a lane that feet have trodden through the tall grass."""
        d, _ = self._far(points, wide)
        self.lanes.append(self._curve(points))
        self.trod |= d < wide / 2 + self.wobble * rough + self.ripple * 1.5

    def ruts(self, points, apart=19, wide=7.0):
        """Where carts go now and then: two ruts, and grass between them."""
        d, _ = self._far(points, apart + 32)
        self.road |= np.abs(d - apart - self.wobble * 2) < wide + self.ripple * 1.6
        self.trod |= d < apart + wide + 5 + self.wobble * 3

    def stream(self, points, wide):
        """`wide`: at its beginning and its end."""
        d, a = self._far(points, max(wide))
        m = d < (wide[0] + (wide[1] - wide[0]) * a) / 2 + self.wobble * 5 + self.ripple * 1.5
        self.water |= m
        p = np.array(self._curve(points), float)
        i = np.clip((a[m] * (len(p) - 1)).astype(int), 0, len(p) - 2)
        way = p[i + 1] - p[i]
        fresh = ~self.still[m]                                                      # (where it runs into a lake or leaves one, the lake stays a lake)
        self.flow[m] = np.where(fresh, np.round(np.arctan2(way[:, 1], way[:, 0]) / (math.pi / 4)).astype(int) % 8 + 1, 0)

    def pool(self, x, y, rx, ry):
        m = np.hypot((self.X - x) / rx, (self.Y - y) / ry) < 1 + self.wobble * 0.16 + self.ripple * 0.03
        self.water |= m
        self.still |= m
        self.flow[m] = 0

    def coast(self, points, rough=13):
        """The sea: all that lies inside this line, which runs along the coast and then round by the edges of the map. Its own winding comes on top."""
        from PIL import ImageDraw
        im = Image.new('1', (self.w, self.h))
        ImageDraw.Draw(im).polygon([(int(x), int(y)) for x, y in points], fill=1)
        m = np.array(im)
        d = ndimage.distance_transform_edt(m) - ndimage.distance_transform_edt(~m)
        m = d.astype(np.float32) > self.wobble * rough + self.ripple * 3
        self.water |= m
        self.still |= m
        self.sea |= m
        self.flow[m] = 0

    def beach(self, broad=(20, 96), none=()):
        """Sand along the sea, here more of it and there less. None on high ground, and none at the places `none` [(x, y, rx, ry)]: a quay, a shore of rock."""
        d = ndimage.distance_transform_edt(~self.sea).astype(np.float32)
        calm = ndimage.gaussian_filter(self.wobble, 26)                             # (a long, quiet edge: by the fine noise alone it was all holes and fingers)
        m = (d < broad[0] + (broad[1] - broad[0]) * np.clip(calm / max(1e-6, calm.std()) * 0.30 + 0.5, 0, 1) + self.wobble * 7 + self.ripple * 3) & ~self.water & ~self.high & ~self.face & ~self.quay & ~self.solid
        for x, y, rx, ry in none:
            m &= np.hypot((self.X - x) / rx, (self.Y - y) / ry) > 1 + self.wobble * 0.16
        self.sand |= m
        self.free |= m
        self.road &= ~m                                                             # (no patch of earth on it: `shore` comes first, the roads after)

    def wharf(self, points, wall=18):
        """A walled shore: inside this outline the ground is paved right up to the water. Where it ends towards us one looks at its wall, so many px high, and the water begins below that. Lay it before the beach."""
        from PIL import ImageDraw
        im = Image.new('1', (self.w, self.h))
        ImageDraw.Draw(im).polygon(self._curve(list(points) + [points[0]]), fill=1)
        m = np.array(im)
        wet = self.water.copy()
        face = np.zeros_like(m)
        for i in range(1, wall + 1):
            face[i:] |= m[:-i]
        face &= wet & ~m
        for a in (self.water, self.sea, self.still):
            a &= ~(m | face)
        self.quay |= m
        self.cobble |= m
        self.walled |= face
        self.solid |= face
        self.free |= m

    def dry_out(self, x, y, rx, ry):
        """Here the ground was a marsh once: mud that has dried and split."""
        self.spread(x, y, rx, ry, 'cracked')
        self.clear(x, y, rx * 1.05, ry * 1.1)

    def bay(self, spots, flow=1):
        """Here the bank bends in: round these places [(x, y, rx, ry)], which run together, with an edge that winds like every other ("The water here is too rectangle", the user, 2027-01-01).
        The water runs out of it (`flow`, as above: to the east)."""
        f = sum(np.exp(-1.2 * (((self.X - x) / rx) ** 2 + ((self.Y - y) / ry) ** 2)) for x, y, rx, ry in spots)
        m = (f > math.exp(-1.2) * (1 - self.wobble * 0.34 - self.ripple * 0.10)) & ~self.water
        self.water |= m
        self.flow[m] = flow

    def hill(self, points, face=64):
        """High ground: inside this outline of straight edges. Its southern edges are a wall of rock, so high; its sides wind, and along them one sees a flank of the rock that
        swells and narrows, with an outer edge of round stones: nowhere is a hill cut off along a straight line. Where it begins, at the back, the flank is still thin.
        A lower terrace may reach into a higher one: that one's wall stays."""
        from PIL import ImageDraw
        from maps.ground import scallop
        xs, ys = [p[0] for p in points], [p[1] for p in points]
        x0, x1, y0, y1 = max(0, min(xs) - 90), min(self.w, max(xs) + 90), max(0, min(ys) - 40), min(self.h, max(ys) + face + 40)
        box, h, w = np.s_[y0:y1, x0:x1], y1 - y0, x1 - x0
        im = Image.new('1', (w, h))
        ImageDraw.Draw(im).polygon([(int(x - x0), int(y - y0)) for x, y in points], fill=1)
        m = np.array(im)
        wob, rip = self.wobble[box], self.ripple[box]
        wide, sway = (noise((h, w), 64, self.seed + 60 + x0) - 0.5) * 2, (noise((h, w), 38, self.seed + 61 + y0) - 0.5) * 2
        Y, X = np.mgrid[0:h, 0:w]
        dy, dx = (wob * 5 + rip * 1.5).astype(int), (wide * 26 + sway * 12 + rip * 1.5).astype(int)
        run = np.zeros((h, w), np.float32)                                        # how much of the plan lies above each pixel: at the hill's back the flank begins at nothing
        for y in range(h):
            run[y] = np.where(m[y], (run[y - 1] if y else (999 if y0 == 0 else 0)) + 1, 0)
        far, at = ndimage.distance_transform_edt(~m, (4000, 1), return_indices=True)
        run = run[at[0], at[1]] * (far < 3999)
        m = m[np.clip(Y + dy, 0, h - 1), np.clip(X + dx, 0, w - 1)]
        side = ndimage.distance_transform_edt(~m, (4000, 1))
        broad = np.minimum(17 + sway * 7 + rip * 4, run / 4)                       # so wide is the flank here; it never begins as a thin line
        broad = np.where(broad < 8, 0, broad)
        down = lambda a, n: np.pad(np.cumsum(a, 0, dtype=np.int32), ((n, 0), (0, 0)))[:h] < np.cumsum(a, 0, dtype=np.int32)
        body = m | (side <= broad)
        full = body | down(body, face + 1)
        winds = np.clip(Y + (rip * 2).astype(int), 0, h - 1), np.clip(X + (np.roll(wob, 60, 0) * 6 + rip * 3).astype(int), 0, w - 1)
        rock = scallop(full[winds], 7, 6, self.seed + 62 + x0)
        near = m | (side <= np.minimum(broad + 14, run / 2 - 3)) & (broad > 0)
        rock = (rock & (near | down(near, face + 5))[winds] | (side <= np.minimum(broad, 9))) & ~m          # (this border winds as the rock does: where a hill bulges out to the side, it cut the rock off along a ruler)
        lab, _ = ndimage.label(rock)
        rock &= np.bincount(lab.ravel())[lab] > 2000                               # no crumbs beside it
        new = rock & ~self.high[box] & ~self.face[box]
        plain, foot = ndimage.distance_transform_edt(~m), ndimage.distance_transform_edt(m | rock)
        self.depth[box][new] = ndimage.distance_transform_edt(~m, (1, 2.4))[new]  # how far under the edge each bit of the rock is, how far from its foot, and both in one
        self.foot[box][new] = foot[new]
        self.down[box][new] = (plain / np.maximum(1, plain + foot))[new]
        ry, rx = np.nonzero(new)
        for half in (rx < w / 2, rx >= w / 2):                                    # where its flanks begin: something should stand there
            if half.any() and ry[half].min() + y0 > 60:                             # (not those that come in from beyond the map)
                i = np.argmin(np.where(half, ry, 9999))
                self.starts.append((int(rx[i]) + x0, int(ry[i]) + y0, 1 if half[0] == (rx[0] < w / 2) and rx[i] < w / 2 else -1))
        self.face[box] |= rock & ~self.high[box]
        self.high[box] |= m & ~self.face[box]

    def terrace(self, points, face=56):
        """Level ground that people have won from a hill: inside this outline, with round corners; towards us it ends at a wall, so high, which they whitewash every spring. Its sides have to run aslant, in
        towards us, then one sees the wall along them too."""
        from PIL import ImageDraw
        im = Image.new('1', (self.w, self.h))
        ImageDraw.Draw(im).polygon(self._curve(list(points) + [points[0]]), fill=1)
        m = np.array(im)
        under = np.zeros((self.h, self.w), np.int32)                               # so many px under the edge
        run = np.full(self.w, 9999)
        y0, y1 = max(0, min(p[1] for p in points) - 4), min(self.h, max(p[1] for p in points) + face + 4)
        for y in range(y0, y1):
            run = np.where(m[y], 0, run + 1)
            under[y] = run
        wall = (under > 0) & (under <= face) & ~m & ~self.high & ~self.face
        self.depth[wall], self.foot[wall], self.down[wall] = under[wall], face + 1 - under[wall], under[wall] / face
        self.face |= wall
        self.limed |= wall
        self.high |= m & ~self.face
        ys, xs = np.nonzero(wall)                                                    # where it begins on either side something should stand
        for k, side in ((np.argmin(np.where(xs < (xs.min() + xs.max()) / 2, ys, 9999)), 1), (np.argmin(np.where(xs >= (xs.min() + xs.max()) / 2, ys, 9999)), -1)):
            if 8 < xs[k] < self.w - 8 and ys[k] < np.median(ys) - 60:               # (a tip; not where it only goes on at a stair or at the edge of the map)
                self.starts.append((int(xs[k]), int(ys[k]), side))

    def lay_lagoon(self, points, rough=8):
        """Here the sea is ankle deep, and one walks through it: inside this outline."""
        from PIL import ImageDraw
        im = Image.new('1', (self.w, self.h))
        ImageDraw.Draw(im).polygon(self._curve(list(points) + [points[0]]), fill=1)
        m = np.array(im)
        d = ndimage.distance_transform_edt(m) - ndimage.distance_transform_edt(~m)
        m = (d.astype(np.float32) > self.wobble * rough + self.ripple * 2) & ~self.high & ~self.face
        river = m & self.water & ~self.sea                                         # (a stream that comes in here ends at the shore: it loses itself in the lagoon)
        self.water &= ~river
        self.flow[river] = 0
        self.lagoon |= m & ~self.water
        self.free |= self.lagoon

    def plinth(self, points, wall=7):
        """A platform of stone in the lagoon, paved, its edge so high over the water. One steps up on it."""
        from PIL import ImageDraw
        im = Image.new('1', (self.w, self.h))
        ImageDraw.Draw(im).polygon(self._curve(list(points) + [points[0]]) if len(points) > 2 else points, fill=1)
        self.raise_(np.array(im), wall)

    def causeway(self, points, wide, wall=6):
        """A paved way through the lagoon, a little higher than its water."""
        self.courses.append((points, wide))
        d, _ = self._far(points, wide)
        m = (d < wide / 2 + self.wobble * 2) & ~self.water & ~self.face & ~self.high
        wet = ndimage.binary_dilation(self.lagoon, iterations=3)
        self.cobble |= m & ~wet                                                      # (where it reaches the land it is a street like any other)
        self.raise_(m & (self.lagoon | wet), wall)

    def raise_(self, m, wall=7):
        face = np.zeros_like(m)
        for i in range(1, wall + 1):
            face[i:] |= m[:-i]
        face &= self.lagoon & ~m
        self.lagoon &= ~(m | face)
        self.quay |= m
        self.cobble |= m
        self.walled = (self.walled & ~m) | face
        self.low = (self.low & ~m) | face
        self.free |= m | face

    def straight(self):
        """The longest upright run of a hill's edge without a bend, and where: (px, x, y). The user's rule: never a flat hill edge."""
        f = self.face & ~self.water & ~self.stairs & ~self.limed
        near = ndimage.binary_dilation(self.water | self.stairs | self.limed, iterations=3)
        best = (0, 0, 0)
        for a in (f[:, :-1] & ~f[:, 1:] & ~near[:, 1:], f[:, 1:] & ~f[:, :-1] & ~near[:, :-1]):
            run = np.zeros(a.shape[1], np.int32)
            for y in range(1, a.shape[0] - 1):
                run = np.where(a[y], run + 1, 0)
                x = int(run.argmax())
                if run[x] > best[0]:
                    best = (int(run[x]), x, y)
        return best

    def stair(self, x, y0, y1, wide=44):
        """Wooden stairs up a wall of rock, between these heights; or a little further, for the rock's foot winds, and they have to reach it."""
        x0, x1 = int(x - wide / 2), int(x + wide / 2)
        for _ in range(26):
            y0 -= bool(y0 > 0 and self.face[y0 - 1, x0:x1].any())
            y1 += bool(y1 < self.h and self.face[y1, x0:x1].any())
        self.stairs[y0:y1, x0:x1] = self.face[y0:y1, x0:x1].any(1)[:, None]
        self.free[y0 - 40:y1 + 60, x0 - 30:x1 + 30] = True

    def spread(self, x, y, rx, ry, of='road'):
        """A patch of earth (or of another ground) with an uneven outline."""
        x0, x1, y0, y1 = max(0, int(x - rx * 1.5)), int(x + rx * 1.5), max(0, int(y - ry * 1.5)), int(y + ry * 1.5)
        here = np.s_[y0:y1, x0:x1]
        a = np.arctan2((self.Y[here] - y) / ry, (self.X[here] - x) / rx)
        k = 1 + 0.10 * np.sin(a * 3 + x * 0.7) + 0.08 * np.sin(a * 5 + y * 0.3) + self.wobble[here] * 0.13
        getattr(self, of)[here] |= np.hypot((self.X[here] - x) / rx, (self.Y[here] - y) / ry) < k

    def pour(self, of, x, y, rx, ry):
        """A puddle: 'ooze', 'mud', 'suds' or 'flood' (ground.LIQUID). One that touches another of its kind, or nearly, runs together with it: they are one, with one edge."""
        self.pours.append((of, float(x), float(y), float(rx), float(ry)))

    @functools.cached_property
    def liquids(self):
        """{of what: where it lies}, a mask for each kind. All puddles of a kind are poured into one field, and where that is high enough there is liquid."""
        got, no = {}, ndimage.binary_dilation(self.water | self.solid | self.face | self.stairs, iterations=2)
        for of in dict.fromkeys(q[0] for q in self.pours):
            f = np.zeros((self.h, self.w), np.float32)
            for _, x, y, rx, ry in (q for q in self.pours if q[0] == of):
                here = np.s_[max(0, int(y - ry * 2.4)):int(y + ry * 2.4), max(0, int(x - rx * 2.4)):int(x + rx * 2.4)]
                d = np.hypot((self.X[here] - x) / rx, (self.Y[here] - y) / ry) / (1 + self.wobble[here] * 0.24 + self.ripple[here] * 0.05)
                f[here] += np.clip(1 - (d / 1.9) ** 2, 0, 1) ** 2
            m = ndimage.binary_opening((f > 0.5227) & ~no, iterations=3)
            lab, _ = ndimage.label(m)
            m &= np.bincount(lab.ravel())[lab] > 160                                 # no drops of it,
            lab, _ = ndimage.label(~m)
            m |= np.bincount(lab.ravel())[lab] < 90                                  # and no holes in it
            if of == 'flood' and self.sea.any():                                      # a lagoon is open to the sea: no strip of sand lies between the two
                m |= ndimage.binary_dilation(m, iterations=6) & ndimage.binary_dilation(self.sea, iterations=6) & ~self.water & ~self.solid
            got[of] = m
            no = no | ndimage.binary_dilation(m, iterations=4)
        return got

    def shore(self, least=12, most=30):
        """Earth in places along the water. And no puddles or specks of land are left over from its uneven outline."""
        for m, least_, is_ in ((self.water, 900, False), (~self.water, 260, True)):
            lab, _ = ndimage.label(m)
            self.water[np.bincount(lab.ravel())[lab] * m < least_ * m] = is_
        d = ndimage.distance_transform_edt(~self.water).astype(np.float32)
        self.road |= (d < least + (most - least) * np.clip(self.wobble * 0.7 + 0.5, 0, 1)) & ~self.water & ~self.high

    def field(self, x, y, w, h):
        """Ploughed earth."""
        self.soil[y:y + h, x:x + w] = True
        self.free[max(0, y - 24):y + h + 84, max(0, x - 34):x + w + 34] = True
        self.road[y:y + h, x:x + w] = True

    def clear(self, x, y, rx, ry):
        """No tree grows here: a glade."""
        x0, x1, y0, y1 = max(0, int(x - rx * 1.4)), int(x + rx * 1.4), max(0, int(y - ry * 1.4)), int(y + ry * 1.4)
        here = np.s_[y0:y1, x0:x1]
        self.free[here] |= np.hypot((self.X[here] - x) / rx, (self.Y[here] - y) / ry) < 1 + self.wobble[here] * 0.25

    def room(self):
        """How far each pixel is from anything that a tree may not stand on."""
        return ndimage.distance_transform_edt(~(self.road | self.trod | self.water | self.lawn | self.solid | self.face | self.free | self.cobble | self.stairs)).astype(np.float32)

    def wood(self, inside, kinds, gap, room, off=14, taken=None, seed=0, block=True, lit=None, foot=None, stray=0.42):
        """Trees wherever `inside(x, y)` gives a chance above 0, no two nearer than `gap` px. `kinds`: [(picture, weight)]. `off`: so far from any road.
        `foot`: what isn't a trunk stands on so much of its width, and so deep. `stray`: how far from its place in the pattern each may stand, in gaps: the less, the closer they stand."""
        rng = np.random.default_rng(self.seed + 100 + seed)
        taken = {} if taken is None else taken
        cell, n = 32, 0
        weights = np.array([k[1] for k in kinds], float)
        weights /= weights.sum()
        spots = [(x + rng.uniform(-stray, stray) * gap, y + rng.uniform(-stray, stray) * gap) for y in np.arange(gap / 2, self.h + 40, gap * 0.72) for x in np.arange(gap / 2, self.w, gap)]
        for x, y in spots:
            if not 0 <= x < self.w or rng.random() >= inside(x, y):
                continue
            yy = min(self.h - 1, int(y))
            if room[yy, int(x)] < off:
                continue
            cx, cy = int(x) // cell, int(y) // cell
            if any(math.hypot(x - a, (y - b) * 1.35) < gap * 0.8 for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2) for a, b in taken.get((cx + i, cy + j), ())):
                continue
            taken.setdefault((cx, cy), []).append((x, y))
            im = kinds[int(rng.choice(len(kinds), p=weights))][0]
            if self.hides(im, x, y):
                continue
            self.put(im, x, y, None if not block else (int(im.width * foot[0]), foot[1]) if foot else (max(18, int(im.width * 0.28)), 11), lit=lit)['tree'] = block and not foot
            n += 1
        return n

    def hides(self, im, x, base):
        """Whether it would stand before washing, flags, something that burns, or anything else that one has to see."""
        x0, x1, y0 = x - im.width / 2 - 2, x + im.width / 2 + 2, base - im.height - 2
        if any(base > b and y0 < b - 3 and x0 < a + w / 2 and x1 > a - w / 2 and base > b - h for a, b, w, h in self.shown):
            return True
        return any(a < x1 and c > x0 and e > y0 and base > e - 6 for a, b, c, e in self.hung) or any(x0 < a < x1 and y0 < b - up and base > b for a, b, r, c, up, s in self.lamps if up)

    def show_all(self):
        """Before the woods are planted: whatever somebody put there is to be seen, so nothing grows in front of it."""
        for q in self.props:
            if q['what'] not in PLANTS | NATURE | {'house', 'wall', 'fence', 'gate', 'pier', 'hay', 'trellis'}:
                self.shown.append((q['pos'][0] + q['im'].width / 2, q['base'], q['im'].width * 0.8, min(q['im'].height, 64)))

    def standing(self, x, y, rx, ry):
        """What stands about there: [(left, top, foot, which of its pixels are there)]."""
        return [(p['pos'][0], p['pos'][1], p['base'], np.array(p['im'])[..., 3] > 0) for p in self.props if abs(p['pos'][0] + p['im'].width / 2 - x) < rx and abs(p['base'] - y) < ry]

    @staticmethod
    def hidden(among, x, y, wide, high, foot=None):
        """How much of a figure whose feet are at (x, y) is hidden by what stands before it, of all that is `among` these (`standing`): 0 to 1. `foot`: it is drawn as if it stood there."""
        no = np.zeros((high, wide), bool)
        x0, y0, foot = int(round(x)) - wide // 2, int(round(y)) - high, y if foot is None else foot
        for px, py, base, a in among:
            u, v, w, z = max(px, x0), max(py, y0), min(px + a.shape[1], x0 + wide), min(py + a.shape[0], y0 + high)
            if base > foot and u < w and v < z:
                no[v - y0:z - y0, u - x0:w - x0] |= a[v - py:z - py, u - px:w - px]
        return no.mean()

    def bed(self, x, y, w, h):
        """A lawn with a kerb round it, in the paving."""
        self.lawn[y:y + h, x:x + w] = True

    def stamp(self, im, x, y):
        """Something flat, painted on the ground at its top left corner."""
        self.stamps.append((im, int(x), int(y)))

    def footing(self, what, x, base, wide, deep):
        """So wide and so deep something of this type stands on the ground: it stops one or doesn't, by its type (HITBOX)."""
        box = [int(round(x - wide / 2)), int(base - deep), int(wide), int(deep)]
        (self.blocks if what in HITBOX else self.thin).append(box)
        if what in ROUND:
            self.round.add(tuple(box))
        if not what:
            self.nameless.append((int(x), int(base)))
        return box

    def put(self, im, x, base, block=None, lit=None, sun=True, high=None, form='round', what=None):
        """Something that stands: its middle at x, its foot on the line `base`. `block`: how wide and how deep its foot is (and how far beside its middle: a crooked tree's trunk), or None. `lit`: which of
        its pixels are glass. `high`: it hangs, or stands on something, so far over the ground. `form`: what body it has for its shadow (see _shadow).
        `what`: its type, if its picture doesn't say (`named`): only some types stop one."""
        what, roofs = what or getattr(im, 'what', None), getattr(im, 'roofs', None)
        im = trim(im)
        if roofs is not None and roofs.shape == (im.height, im.width):               # (a house says what of it is roof)
            im.roofs = roofs
        form = 'lies' if what in LYING else form
        px, py = int(round(x - im.width / 2)), int(round(base - im.height - (high or 0)))
        thing = {'im': im, 'pos': [px, py], 'base': int(base), 'lit': lit, 'sun': sun, 'form': form, 'what': what, 'feet': None}
        if base < 6 or px + im.width < 6 or px > self.w - 6:                            # beyond the edge of the map
            return thing
        self.props.append(thing)
        if block:
            wide, deep, beside = (*block, 0)[:3]
            if what in HITBOX and what not in PLANTS | {'fence', 'gate', 'pier', 'wall', 'house'}:          # as broad as one sees it stand there: nobody walks into the wall of a tent
                a, b = foot_of(im)
                if b - a - 4 > wide:
                    wide, beside = b - a - 4, round((a + b) / 2 - im.width / 2)
            thing['feet'] = self.footing(what, x + beside, base, wide, deep)
        return thing

    def places(self):
        """The outlines of what is paved and yet no road: a market, a quay (`market`: one outline, or several)."""
        return [] if not self.market else self.market if isinstance(self.market[0][0], (list, tuple)) else [self.market]

    def core(self, inside=5):
        """Where people go: the roads and streets, `inside` px within their edges. Not the market, which is a place to stand on, nor the paths up to the doors."""
        from PIL import ImageDraw
        m = np.zeros((self.h, self.w), bool)
        for points, wide in self.courses:
            pts, r = self._curve(points), wide / 2 - inside
            for (ax, ay), (bx, by) in zip(pts, pts[1:]) if wide >= 40 else ():
                x0, x1, y0, y1 = max(0, int(min(ax, bx) - r)), min(self.w, int(max(ax, bx) + r + 2)), max(0, int(min(ay, by) - r)), min(self.h, int(max(ay, by) + r + 2))
                if x0 < x1 and y0 < y1:
                    X, Y, dx, dy = self.X[y0:y1, x0:x1], self.Y[y0:y1, x0:x1], bx - ax, by - ay
                    k = np.clip(((X - ax) * dx + (Y - ay) * dy) / max(1e-6, dx * dx + dy * dy), 0, 1)
                    m[y0:y1, x0:x1] |= np.hypot(X - ax - k * dx, Y - ay - k * dy) < r
        if self.market:
            place = Image.new('1', (self.w, self.h))
            for q in self.places():
                ImageDraw.Draw(place).polygon(self._curve(q + q[:1]), fill=1)
            m &= ~np.array(place)
        return m & (self.road | self.cobble) & ~self.soil

    def uncover(self, most=0.10, far=64):
        """Nothing stands hidden behind something else. What people put there and is covered by more than `most` goes to the nearest place, `far` px off at the most, where one sees it. A rock there, or what finds no
        such place, is left out together with its foot: what nobody sees must not stop anybody either. And nothing stands on a road or hides one ("please do not put any prop to block the roads, both
        basically and visually UNLESS it's intentional for the gameplay"): a bridge and a gate belong to it, a tree or a fence before it goes, all else moves to its side. Trees and bushes hide a thing as walls do, and so does the washing on its line; only a stone, a stump or a log
        may lie half behind one."""
        things = self.props + [c for c in self.casts if c.get('sun')]                  # (what moves hides something, too)
        see = functools.lru_cache(None)(lambda i: np.asarray(things[i]['im'])[..., 3] > 0)
        fixed = [i for i, p in enumerate(self.props) if p['what'] not in PLANTS - {'tree', 'bush'} and p['sun']]
        boxes = np.array([(*p['pos'], p['pos'][0] + p['im'].width, p['pos'][1] + p['im'].height) for p in things])
        order = np.array(fixed + list(range(len(self.props), len(things))))

        @functools.lru_cache(None)
        def near(i):                                                                # (who could stand before it, wherever it goes)
            x0, y0, x1, y1 = boxes[i]
            b = boxes[order]
            return order[(b[:, 0] < x1 + far * 2) & (b[:, 2] > x0 - far * 2) & (b[:, 1] < y1 + far * 2) & (b[:, 3] > y0 - far * 2)].tolist()
        gone, moved, ways = [], [], self.road | self.cobble
        core, beside = self.core(), ndimage.binary_dilation(ways, iterations=15)

        def over(i, dx=0, dy=0):                                                    # so much of a road lies under its picture, if it stood there (px2)
            (x, y), m = self.props[i]['pos'], see(i)
            x, y = x + dx, y + dy
            x0, x1, y0, y1 = max(0, x), min(self.w, x + m.shape[1]), max(0, y), min(self.h, y + m.shape[0])
            return int((core[y0:y1, x0:x1] & m[y0 - y:y1 - y, x0 - x:x1 - x]).sum()) if x0 < x1 and y0 < y1 else 0
        shut = self.water | self.face | self.solid | self.stairs | self.soil

        def covered(i, dx=0, dy=0):                                                 # how much of it, if it stood there
            p, m = self.props[i], see(i)
            (x, y), b, (h, w) = p['pos'], p['base'] + dy, m.shape
            x, y, no = x + dx, y + dy, np.zeros((h, w), bool)
            for j in near(i):
                q = things[j]
                (u, v), a = q['pos'], q['im']
                if j == i or j in gone or (q['base'], j) <= (b, i) or u >= x + w or u + a.width <= x or v >= y + h or v + a.height <= y:
                    continue
                x0, x1, y0, y1 = max(x, u), min(x + w, u + a.width), max(y, v), min(y + h, v + a.height)
                no[y0 - y:y1 - y, x0 - x:x1 - x] |= see(j)[y0 - v:y1 - v, x0 - u:x1 - u]
            return (no & m).sum() / m.sum()

        def fits(i, dx, dy):                                                        # is there room for its foot, and does it hide nothing itself?
            p = self.props[i]
            x, y, w, h = p['feet'] or [p['pos'][0] + 3, p['base'] - 8, p['im'].width - 6, 8]
            here, was = np.s_[max(0, y + dy):y + dy + h, max(0, x + dx):x + dx + w], np.s_[max(0, y):y + h, max(0, x):x + w]
            if not shut[here].size or shut[here].any() or ways[here].any() and not ways[was].any():
                return False
            if any(b is not p['feet'] and b[0] < x + dx + w + 3 and b[0] + b[2] > x + dx - 3 and b[1] < y + dy + h + 2 and b[1] + b[3] > y + dy - 2 for b in self.blocks + self.thin):
                return False
            lamps, self.lamps = self.lamps, [q for q in self.lamps if q not in own(i)]
            no = self.hides(p['im'], p['pos'][0] + dx + p['im'].width / 2, p['base'] + dy)
            self.lamps = lamps
            return not no

        own = lambda i: [q for q in self.lamps if q[4] and self.props[i]['lit'] is not None and abs(q[0] - self.props[i]['pos'][0] - self.props[i]['im'].width / 2) < 14 and abs(q[1] - self.props[i]['base']) < 8]
        still = []
        for i, p in enumerate(self.props):                                          # first the plants and rails before a road: they go
            if (p['what'] in PLANTS | {'fence', 'boulder'}) and not p.get('wet') and over(i) > 40:
                gone.append(i)
                for feet in (self.blocks, self.thin):
                    feet[:] = [b for b in feet if b is not p['feet']]
        out = len(gone)
        for i in [i for i in fixed if self.props[i]['what'] in LOOSE | {'hay', 'haystack', 'lantern'} and i not in gone and not self.props[i].get('pile')]:
            p, lies = self.props[i], over(i)
            if lies <= 40 and covered(i) <= (0.5 if p['what'] in ('stone', 'stump', 'log') else most):
                continue
            place = None if p['what'] in NATURE else next(((dx, dy) for r in range(8, 150 if lies > 40 else far, 6) for k in range(16) for dx, dy in [(round(math.cos(k * math.tau / 16) * r), round(math.sin(k * math.tau / 16) * r * (1 if lies > 40 else 0.7)))]
                                                           if over(i, dx, dy) <= 12 and (p['what'] not in ('lamp_post', 'lamp', 'sign') or beside[min(self.h - 1, max(0, p['base'] + dy)), min(self.w - 1, max(0, p['pos'][0] + p['im'].width // 2 + dx))])
                                                           and covered(i, dx, dy) < 0.06 and fits(i, dx, dy)), None)
            lights, foot = own(i), p['feet']
            if place:
                dx, dy = place
                p['pos'], p['base'] = [p['pos'][0] + dx, p['pos'][1] + dy], p['base'] + dy
                for q in lights:
                    q[0], q[1] = q[0] + dx, q[1] + dy
                if foot:
                    round_ = tuple(foot) in self.round
                    foot[0], foot[1] = foot[0] + dx, foot[1] + dy
                    if round_:
                        self.round.add(tuple(foot))
                moved.append(f"{p['what']} {p['pos'][0]}, {p['base']}")
            else:
                gone.append(i)
                self.lamps = [q for q in self.lamps if q not in lights]
                for feet in (self.blocks, self.thin):
                    feet[:] = [b for b in feet if b is not foot]
        for i, p in enumerate(self.props):
            n = over(i) if i not in gone and p['what'] not in ('pier', 'gate') else 0
            if n > (600 if p['what'] == 'house' else 40):
                still.append(f"{p['what']} {p['pos'][0] + p['im'].width // 2}, {p['base']}: {n} px2")
        print(f'  before a road: {out} plants and rails left out' + (f'; STILL: {", ".join(still)}' if still else ''))
        print(f'  nothing hidden: {len(moved)} moved ({", ".join(moved)}), {len(gone)} left out ({", ".join(self.props[i]["what"] for i in gone)})')
        for i in sorted(gone, reverse=True):
            del self.props[i]

    def untangle(self, far=46):
        """Whoever stands nearer to us is drawn later: that is settled by one line for each thing, its foot. A broad one that lies at a slant has its foot line elsewhere at each of its ends; so a toadstool stood nearer than
        the end of a mound and was hidden by it all the same ("The draw order is bugged"). Such a pair isn't left: the smaller one goes aside, or, if it is only a plant, goes."""
        cell, at = 96, {}
        for i, p in enumerate(self.props):
            (x, y), im = p['pos'], p['im']
            for cy in range(y // cell, (y + im.height) // cell + 1):
                for cx in range(x // cell, (x + im.width) // cell + 1):
                    at.setdefault((cx, cy), set()).add(i)
        mask = functools.lru_cache(None)(lambda i: np.asarray(self.props[i]['im'])[..., 3] > 0)
        low = functools.lru_cache(None)(lambda i: np.where(mask(i).any(0), mask(i).shape[0] - np.argmax(mask(i)[::-1], 0), 0))
        thin = {'blossoms', 'fern', 'tuft', 'twig', 'reeds', None}
        gone, moved = set(), []

        def wrong(i, dx=0, dy=0):
            p = self.props[i]
            (x, y), b, (h, w) = p['pos'], p['base'] + dy, mask(i).shape
            x, y, by = x + dx, y + dy, set()
            for cy in range(y // cell, (y + h) // cell + 1):
                for cx in range(x // cell, (x + w) // cell + 1):
                    by |= at.get((cx, cy), set())
            for j in by:
                q = self.props[j]
                if j == i or j in gone or q['what'] in thin or q['what'] == 'pier' or not q['sun']:
                    continue
                (u, v), (g, f) = q['pos'], mask(j).shape
                x0, x1, y0, y1 = max(x, u), min(x + w, u + f), max(y, v), min(y + h, v + g)
                if x0 >= x1 or y0 >= y1:
                    continue
                both = mask(i)[y0 - y:y1 - y, x0 - x:x1 - x] & mask(j)[y0 - v:y1 - v, x0 - u:x1 - u]
                if both.sum() < 5:
                    continue
                front, back, oy, hb, bb = (j, i, y, h, b) if (q['base'], j) > (b, i) else (i, j, v, g, q['base'])
                top, x_ = (v, u) if front == j else (y, x)
                cols = np.nonzero(both[max(0, int(oy + hb * 0.6) - y0):].any(0))[0]          # (it hides the other one's foot there)
                if len(cols) > 2 and (top + low(front)[cols + x0 - x_] < bb - 1).mean() > 0.5:
                    return True
            return False
        for i, p in enumerate(self.props):
            small = p['what'] in thin
            if not (small or p['what'] in LOOSE or p['what'] == 'mushroom') or p.get('wet') or p.get('tree') or not wrong(i):
                continue
            place = None if small else next(((dx, dy) for r in range(4, far, 4) for k in range(16) for dx, dy in [(round(math.cos(k * math.tau / 16) * r), round(math.sin(k * math.tau / 16) * r * 0.6))]
                                             if not wrong(i, dx, dy) and not (self.water | self.face | self.stairs)[max(0, p['base'] + dy - 6):p['base'] + dy + 1, max(0, p['pos'][0] + dx):p['pos'][0] + dx + p['im'].width].any()), None)
            if place is None:
                gone.add(i)
                for feet in (self.blocks, self.thin):
                    feet[:] = [b for b in feet if b is not p['feet']]
                continue
            dx, dy = place
            for l in self.lamps:
                if l[4] and p['lit'] is not None and abs(l[0] - p['pos'][0] - p['im'].width / 2) < 14 and abs(l[1] - p['base']) < 8:
                    l[0], l[1] = l[0] + dx, l[1] + dy
            p['pos'], p['base'] = [p['pos'][0] + dx, p['pos'][1] + dy], p['base'] + dy
            if p['feet']:
                round_ = tuple(p['feet']) in self.round
                p['feet'][0], p['feet'][1] = p['feet'][0] + dx, p['feet'][1] + dy
                if round_:
                    self.round.add(tuple(p['feet']))
            (x, y), im = p['pos'], p['im']
            for cy in range(y // cell, (y + im.height) // cell + 1):
                for cx in range(x // cell, (x + im.width) // cell + 1):
                    at.setdefault((cx, cy), set()).add(i)
            moved.append(f"{p['what']} {p['pos'][0]}, {p['base']}")
        print(f'  nobody is drawn before who stands nearer: {len(moved)} moved ({", ".join(moved[:30])}), {len(gone)} left out')
        self.props = [p for i, p in enumerate(self.props) if i not in gone]

    def apart(self, far=120):
        """Of what people have put there no two things stand in one another: no bench against a lamp, no drum in a tent, and no lamp, bench or cart before the front of a house ("Bugs", the user, 2027-01-02, with a circle
        round each of them). Whatever can be carried goes to the nearest place where it stands by itself, beside the road and not on it; if there is none, it goes. Its light goes with it."""
        things = self.props + [c for c in self.casts if c.get('sun')]
        mask = functools.lru_cache(None)(lambda i: np.asarray(things[i]['im'])[..., 3] > 0)
        area = functools.lru_cache(None)(lambda i: int(mask(i).sum()))
        room_round = functools.lru_cache(None)(lambda i: ndimage.binary_dilation(np.pad(mask(i), 3), iterations=3))
        BIG = {'tent', 'den', 'burrow', 'mound', 'watchtower', 'kiln', 'idol', 'stall', 'straw', 'shrine', 'altar', 'mine', 'tomb', 'trunk', 'wagon'}            # beside these there is some air
        built = [i for i, p in enumerate(things) if p.get('what') not in PLANTS | NATURE | {'grave', 'candle', 'snow', 'rubble', 'wall', 'fence'} and not p.get('tree')
                 and (i >= len(self.props) or p['feet'] or p['what'] in ('house', 'pier', 'sign'))]                  # (a shop's sign hangs in the air: no lantern behind it)
        cell, at = 128, {}

        def lay(i, x, y):
            m = mask(i)
            for cy in range(int(y) // cell, (int(y) + m.shape[0]) // cell + 1):
                for cx in range(int(x) // cell, (int(x) + m.shape[1]) // cell + 1):
                    at.setdefault((cx, cy), set()).add(i)
        for i in built:
            lay(i, *things[i]['pos'])
        # so much of a house's front each may cover (px2): a lantern, a cart, a rack none at all; barrels, crates and benches stand at the walls, tubs of flowers and a board with news before them
        BEFORE = {**dict.fromkeys(('lamp', 'lamp_post', 'cart', 'rack', 'drum', 'hay', 'table', 'banner'), 24), 'planter': 9e9, 'board': 9e9}
        gone, moved, body = set(), [], self.core(0)
        lanterns = [i for i, p in enumerate(self.props) if p['what'] in ('lamp', 'lamp_post')]
        rails = [i for i, p in enumerate(self.props) if p['what'] == 'fence' and p['feet']]

        def both(i, j, dx=0, dy=0, air=False):                                      # so many px do two pictures share (`air`: with 3 px round the first)
            (x, y), (u, v), m, a = (int(things[i]['pos'][0]) + dx, int(things[i]['pos'][1]) + dy), (int(c) for c in things[j]['pos']), mask(i), mask(j)
            if air:
                x, y, m = x - 3, y - 3, room_round(i)
            x0, x1, y0, y1 = max(x, u), min(x + m.shape[1], u + a.shape[1]), max(y, v), min(y + m.shape[0], v + a.shape[0])
            return int((m[y0 - y:y1 - y, x0 - x:x1 - x] & a[y0 - v:y1 - v, x0 - u:x1 - u]).sum()) if x0 < x1 and y0 < y1 else 0

        def in_bed(i, dx=0, dy=0):                                                  # does it stand in a flower bed, behind its flowers or right before it?
            p, m = things[i], mask(i)
            x, y, (h, w) = int(p['pos'][0]) + dx, int(p['pos'][1]) + dy, m.shape
            for a, b, rx, ry in self.beds:
                x0, x1, y0, y1 = max(x, a - rx - 5), min(x + w, a + rx + 5), max(y, b - ry - 20), min(y + h, b + ry + 6)
                if x0 < x1 and y0 < y1 and m[y0 - y:y1 - y, x0 - x:x1 - x].sum() > 16:
                    return True
            return False

        def stuck(i, dx=0, dy=0):
            p, m = things[i], mask(i)
            (h, w), x, y = m.shape, int(p['pos'][0]) + dx, int(p['pos'][1]) + dy
            if in_bed(i, dx, dy):
                return True
            if p['what'] in ('lamp', 'lamp_post') and p['feet']:                    # its foot stands beside the way, not on its edge
                a, b, c, d = p['feet']
                if body[max(0, b + dy):b + dy + d, max(0, a + dx):a + dx + c].any():
                    return True
            by = set().union(*(at.get((cx, cy), ()) for cy in range(y // cell, (y + h) // cell + 1) for cx in range(x // cell, (x + w) // cell + 1)))
            for j in by:
                q = things[j]
                if j == i or j in gone or p.get('pile') and q.get('pile') or p.get('with') and p.get('with') == q.get('with'):
                    continue
                n = both(i, j, dx, dy, q.get('what') in BIG or p['what'] == 'banner' or q.get('what') == 'house' and p['base'] + dy < q['base'] - 6)
                if q.get('what') == 'house':                                        # (what stands at its front may cover some of it; what stands behind it is not to be hidden)
                    aside = p['what'] == 'bench' and m.shape[1] < m.shape[0]        # (a bench that is seen from its end stands in the wall, not along it)
                    if n > ((24 if aside else BEFORE.get(p['what'], area(i) * 0.35)) if p['base'] + dy >= q['base'] - 6 else max(12, area(i) * 0.008)):
                        return True
                elif n > 12 and n > 0.015 * min(area(i), area(j)):
                    return True
            return False
        shut, core, ways = self.water | self.face | self.solid | self.stairs | self.soil, self.core(), self.road | self.cobble
        beside = ndimage.binary_dilation(ways, iterations=15)

        def room(i, dx, dy):
            p, m = things[i], mask(i)
            x, y, w, h = p['feet']
            here = np.s_[max(0, y + dy):y + dy + h, max(0, x + dx):x + dx + w]
            if not shut[here].size or shut[here].any() or ways[here].any():
                return False
            if p['what'] in ('lamp', 'lamp_post') and not beside[min(self.h - 1, max(0, p['base'] + dy)), min(self.w - 1, max(0, x + dx + w // 2))]:
                return False
            a, b = int(p['pos'][0]) + dx, int(p['pos'][1]) + dy
            if i in lanterns and any(j != i and j not in gone and math.hypot(things[j]['pos'][0] + things[j]['im'].width / 2 - a - m.shape[1] / 2, (things[j]['base'] - p['base'] - dy) * 1.4) < 80 for j in lanterns):
                return False                                                        # (no two of them side by side)
            x0, x1, y0, y1 = max(0, a), min(self.w, a + m.shape[1]), max(0, b), min(self.h, b + m.shape[0])
            if x0 >= x1 or y0 >= y1 or (core[y0:y1, x0:x1] & m[y0 - b:y1 - b, x0 - a:x1 - a]).sum() > 12:
                return False
            if any(f is not p['feet'] and f[0] < x + dx + w + 4 and f[0] + f[2] > x + dx - 4 and f[1] < y + dy + h + 3 and f[1] + f[3] > y + dy - 3 for f in self.blocks + self.thin):
                return False
            lamps, self.lamps = self.lamps, [l for l in self.lamps if l not in own(i)]
            no = self.hides(p['im'], p['pos'][0] + dx + p['im'].width / 2, p['base'] + dy)
            self.lamps = lamps
            return not no
        own = lambda i: [l for l in self.lamps if l[4] and things[i]['lit'] is not None and abs(l[0] - things[i]['pos'][0] - things[i]['im'].width / 2) < 20 and abs(l[1] - things[i]['base']) < 8]
        fenced = {}
        for j in rails:
            for cy in range(things[j]['pos'][1] // cell, (things[j]['pos'][1] + things[j]['im'].height) // cell + 1):
                for cx in range(things[j]['pos'][0] // cell, (things[j]['pos'][0] + things[j]['im'].width) // cell + 1):
                    fenced.setdefault((cx, cy), set()).add(j)

        def in_the_way(i):                                                          # a tree or a bush that stands before what people built, a stone or a log that lies in it
            p, rock = things[i], things[i]['what'] in NATURE
            (x, y), (h, w) = p['pos'], mask(i).shape
            cells = [(cx, cy) for cy in range(y // cell, (y + h) // cell + 1) for cx in range(x // cell, (x + w) // cell + 1)]
            for j in set().union(*(at.get(c, ()) for c in cells), *(fenced.get(c, ()) for c in cells)):
                if j in gone or things[j].get('what') in ('pier', 'watchtower') or not rock and things[j]['base'] > p['base']:
                    continue
                n = both(i, j)
                if n > 24 and n > (0.04 * min(area(i), area(j)) if rock else 0.16 * area(j)):
                    return True
            return False
        wild = 0
        for i, p in enumerate(self.props):                                          # what grows there or lies there gives way: it goes
            if p['what'] in ('bush', 'tree', 'fern', 'tuft', 'twig', 'log', 'stone', 'boulder', 'stump') and not p.get('wet') and not p.get('tree') and not p.get('pile') and (in_bed(i) or p['feet'] and in_the_way(i)):
                gone.add(i)
                wild += 1
                for feet in (self.blocks, self.thin):
                    feet[:] = [f for f in feet if f is not p['feet']]
        carried = LOOSE - NATURE | {'hay', 'lantern', 'cart', 'washing', 'banner', 'trellis', 'woodpile', 'scarecrow', 'menhir', 'hives'}
        for i in sorted((i for i in built if things[i].get('what') in carried and things[i].get('feet')), key=area):
            if not stuck(i):
                continue
            p, lights = things[i], own(i)
            place = next(((dx, dy) for r in range(6, far, 6) for k in range(20) for dx, dy in [(round(math.cos(k * math.tau / 20) * r), round(math.sin(k * math.tau / 20) * r * 0.8))]
                          if room(i, dx, dy) and not stuck(i, dx, dy)), None)
            if place is None:
                gone.add(i)
                self.lamps = [l for l in self.lamps if l not in lights]
                for feet in (self.blocks, self.thin):
                    feet[:] = [f for f in feet if f is not p['feet']]
                continue
            dx, dy = place
            p['pos'], p['base'] = [p['pos'][0] + dx, p['pos'][1] + dy], p['base'] + dy
            for l in lights:
                l[0], l[1] = l[0] + dx, l[1] + dy
            round_ = tuple(p['feet']) in self.round
            p['feet'][0], p['feet'][1] = p['feet'][0] + dx, p['feet'][1] + dy
            if round_:
                self.round.add(tuple(p['feet']))
            if p.get('of'):                                                         # (it moves: the page and the game draw it)
                p['of']['at'], p['of']['base'] = [p['of']['at'][0] + dx, p['of']['at'][1] + dy], p['of']['base'] + dy
            lay(i, *p['pos'])
            moved.append(f"{p['what']} {p['pos'][0] + p['im'].width // 2}, {p['base']}")
        still = {tuple(sorted((i, j))) for i in built if i not in gone for j in built if j > i and j not in gone and abs(things[i]['pos'][0] - things[j]['pos'][0]) < 300 and abs(things[i]['pos'][1] - things[j]['pos'][1]) < 300
                 and things[i].get('what') != 'pier' != things[j].get('what') and not (things[i].get('pile') and things[j].get('pile')) and both(i, j) > max(24, 0.04 * min(area(i), area(j)))}
        name = lambda i: f"{things[i]['what']} ({things[i]['pos'][0] + things[i]['im'].width // 2}, {things[i]['base']})"
        print(f'  no two in one another: {len(moved)} moved ({", ".join(moved)}), {len(gone) - wild} left out ({", ".join(name(i) for i in sorted(gone) if things[i]["what"] not in PLANTS | NATURE)}), {wild} plants and stones in the way')
        print(f'  STILL in one another: {"; ".join(f"{name(i)} and {name(j)}, {both(i, j)} px2" for i, j in sorted(still)) or "none"}')
        drop = {id(things[i]) for i in gone}
        self.moving = [q for q in self.moving if not any(id(c) in drop and c.get('of') is q for c in self.casts)]
        self.casts = [c for c in self.casts if id(c) not in drop]
        self.props = [p for p in self.props if id(p) not in drop]

    def crowded(self, least=22, hides=600, grass=8):
        """What is wrong with how the houses stand, as the user saw it on 2027-01-01 ("2 houses are stuck together", "Bugged houses", "House bugged out on the road"): two whose pictures come nearer to each other than
        `least` px; one with less than `grass` px between its foot and a street (`self.streets`: what is paved without the ways up to the doors; roads of earth, too); one that stands or hangs over the water, or on a
        cliff; and one that hides more than `hides` px2 of a way behind it."""
        got, at, ways = [], [q for q in self.props if q['what'] == 'house' and 'when' not in q], (self.road | self.cobble) & ~self.soil & ~ndimage.binary_dilation(self.water, iterations=34)           # (the sand of a bank is no way)
        seen = [np.array(q['im'])[..., 3] > 0 for q in at]
        streets = (self.road & ~self.paths & ~self.soil & ~self.cobble & ~ndimage.binary_dilation(self.water, iterations=34)) | (self.cobble if self.streets is None else self.streets)
        for i, (p, a) in enumerate(zip(at, seen)):
            (x, y), (h, w) = p['pos'], a.shape
            where = f'({x + w // 2}, {p["base"]})'
            if p['feet']:
                u, v, wide, deep = p['feet']
                here = np.s_[v:v + max(6, deep - 18), u:u + wide]                     # (the way to its door ends under its front)
                near = np.s_[max(0, v - 30):v + deep + 30, max(0, u - 30):u + wide + 30]
                d = ndimage.distance_transform_edt(~streets[near])[min(v, 30):, min(u, 30):][:deep, :wide] if streets[near].any() else np.array([99.0])
                if d.min() < grass:
                    got.append(f'{where} stands ' + (f'on a street: {int((d == 0).sum())} px2' if d.min() == 0 else f'{d.min():.0f} px from a street'))
                for what, m, most in (*([] if p.get('wet') else [('a wall', self.solid, 0.02)]), *([] if p.get('rock') else [('a cliff', self.face, 0.02)]), *([] if p.get('wet') else [('the water', self.water, 0.0)])):
                    if m[here].mean() > most:
                        got.append(f'{where} stands on {what}: {m[here].mean():.0%}')
                front = self.face[max(0, p['base'] - 22):p['base'] + 9, max(0, x + 2):x + w - 2]
                if not p.get('rock') and front.sum() > 30:                        # (a post of its gallery, too)
                    got.append(f'{where} hangs over a cliff: {int(front.sum())} px2')
            x0, x1, top, foot = max(0, x), min(self.w, x + w), max(0, y), min(self.h, y + h)
            b = a[top - y:foot - y, x0 - x:x1 - x]
            if not p.get('wet'):
                low = np.s_[max(top, foot - 50):foot, x0:x1]
                n = int((ndimage.binary_dilation(self.water[low], iterations=5) & b[-(foot - low[0].start):]).sum())
                if n:
                    got.append(f'{where} hangs over the water: {n} px2')
            behind = ways[top:foot - (p['feet'][3] if p['feet'] else 0) - 20, x0:x1]                     # (round its foot there may be a yard)
            n = int((behind & b[:behind.shape[0]]).sum())
            if n > hides:
                got.append(f'{where} hides a way: {n} px2')
            for q, c in zip(at[i + 1:], seen[i + 1:]):
                (u, v), (H, W) = q['pos'], c.shape
                if u > x + w + least or x > u + W + least or v > y + h + least or y > v + H + least:
                    continue
                m = np.pad(a, least + 1)
                far = ndimage.distance_transform_edt(~m)
                X0, Y0, X1, Y1 = max(x - least - 1, u), max(y - least - 1, v), min(x + w + least + 1, u + W), min(y + h + least + 1, v + H)
                d = far[Y0 - y + least + 1:Y1 - y + least + 1, X0 - x + least + 1:X1 - x + least + 1][c[Y0 - v:Y1 - v, X0 - u:X1 - u]]
                if len(d) and d.min() < least:
                    got.append(f'{where} and ({u + W // 2}, {q["base"]}) stand {d.min():.0f} px apart' + (f', one over the other: {int((d == 0).sum())} px2' if d.min() == 0 else ''))
        return got

    def door(self, im, x, base, when, block=None, lit=None):
        """Something that is there at some times of the day only (the gate's leaves at night)."""
        self.put(im, x, base, None, lit=lit, sun=False)
        self.props[-1]['when'] = when
        self.doors.append((self.props[-1], block))

    def lamp(self, x, y, r, colour='#ffdc9a', up=0, strong=0.8):
        """Light at night: a soft pool on the ground round (x, y) that is gone `r` px away. `up`: so high over it something burns, and has a glow of its own."""
        self.lamps.append([int(x), int(y), int(r), colour, int(up), strong])

    def fall(self, x, rocks=(), reach=104, run=(-0.35, 1.0), side=36, seed=1):
        """The water that comes down the cliff at column x, as a loop of pictures cut to its outline there. `rocks`: [(x, half its width)] standing in the lip.
        Gives its lip, its foot, and where it begins and ends from west to east, half way down."""
        from maps import cascade
        m = self.water & self.face
        ys = np.nonzero(m[:, x])[0]
        top, foot = int(ys[0]), int(ys[-1]) + 1
        rows = np.array([(x - np.argmin(self.water[y, x::-1]) + 1, x + np.argmin(self.water[y, x:])) for y in range(top - 16, foot + 2)])
        left, high = int(rows.min()) - side, foot - top
        open_ = rows[16 + 10:16 + high - 20]
        west, east = int(np.median(open_[:, 0])), int(np.median(open_[:, 1]))
        face = rows.copy()
        for i in range(16 + high - 24, len(rows)):                                  # at its foot the pool is broader than the fall is: it spreads a little there, and has no corner ("like the waterfall was clipped")
            face[i] = max(rows[i, 0], face[i - 1, 0] - i % 2), min(rows[i, 1], face[i - 1, 1] + i % 2)
        edge = lambda v: (face if v < high else rows)[int(min(max(v + 16, 0), len(rows) - 1))] - left
        for y in range(top + 2, foot):                                              # along both its sides the wet rock shows between the last threads of water
            a, b = face[y - top + 16]
            for x0, x1 in ((a, a + 7), (b - 7, b)):
                self.water[y, x0:x1] &= ~self.face[y, x0:x1]                        # (only where there is a wall: or a crumb of bank is left in the pool)
        low, high_ = max(0, left - 90), min(self.w, int(rows.max()) + 126)               # beside it the wall is rock right down to its foot, whatever line that takes (water had stood under it there, painted as if it fell, and a
        for y in range(top + 2, min(self.h, foot + 60)):                            # splinter of rock between that and the fall: "Bug in waterfall in Wickhaven")
            a, b = face[min(y - top + 16, 15 + high)]
            if y >= foot:                                                           # (below the fall itself the pool begins, though the wall beside it may reach lower)
                self.face[y, a:b] &= ~self.water[y, a:b]
            for x0, x1 in ((low, max(low, a + 7)), (b - 7, high_)):
                self.water[y, x0:x1] &= ~self.face[y, x0:x1]
        here = np.s_[foot - 26:foot + 30, low:high_]                                # no thin spur of rock hangs down into the pool
        whole = np.pad(self.face[here], 12, mode='edge')
        spur = self.face[here] & ~ndimage.binary_opening(whole, np.ones((7, 13)))[12:-12, 12:-12]
        spur &= ndimage.binary_dilation(self.water[here] & ~self.face[here], iterations=6)
        self.face[here] &= ~spur
        self.water[here] |= spur
        ims, _ = cascade.cascade(edge, foot - top, int(rows.max()) + side - left, reach, [(a - left, r) for a, r in rocks], run, seed)
        w, h = ims[0].size
        wet = ndimage.binary_erosion(self.water, iterations=2)[top - 16:top - 16 + h, left:left + w]          # no foam lies on the land
        col, row = left + np.arange(w)[None], np.arange(h)[:, None]
        wet |= (row < foot - top + 20) & (col > west - 7) & (col < east + 7)
        ims = [Image.fromarray(np.dstack([a[..., :3], np.where(wet, a[..., 3], 0)]).astype(np.uint8), 'RGBA') for a in map(np.array, ims)]
        self.falls.append({'ims': ims, 'pos': [left, top - 16], 'base': top - 4})
        return top, foot, west, east

    def move(self, kind, x, base, foot=None, block=None, when=None, dry=False, phase=None):
        """Something that moves where it stands (maps/life.py), its foot at x, base. `foot`: the line that it is drawn on, if that is another one."""
        q = {'kind': kind, 'at': [int(x), int(base)], 'base': int(foot or base), 'phase': int(x * 37 + base * 11) % 1000 if phase is None else phase}
        self.moving.append({**q, **({'when': when} if when else {}), **({'dry': True} if dry else {})})
        box = self.footing('fountain' if kind.startswith('fountain') else kind, x, base, *block) if block else None
        from maps import life
        if kind in life.CASTS:
            im, (fx, fy), form = life.still(kind)
            self.casts.append({'im': im, 'pos': [int(x) - fx, int(base) - fy], 'base': int(foot or base), 'sun': True, 'form': form, 'what': None if kind == 'bunting' else kind.split('-')[0], 'feet': box, 'lit': None, 'of': self.moving[-1]})

    # ---- the ground
    def pave(self, x0, y0, x1, y1):
        self.cobble[y0:y1, x0:x1] = True

    def pave_way(self, points, wide, rough=2.2):
        """A paved street that winds through these points."""
        self.courses.append((points, wide))
        d, _ = self._far(points, wide)
        self.cobble |= d < wide / 2 + self.wobble * rough

    def fillet(self, box, r=8):
        """Where paved ways meet, the grass between them ends round, not in a spike of a few px (x0, y0, x1, y1: where)."""
        x0, y0, x1, y1 = box
        here = np.s_[max(0, y0):y1, max(0, x0):x1]
        m = np.pad(self.cobble[here], r + 1, mode='edge')
        m = ndimage.distance_transform_edt(~m) <= r                                 # closed with a disc
        m = ndimage.distance_transform_edt(m) > r
        self.cobble[here] |= m[r + 1:-r - 1, r + 1:-r - 1] & ~self.water[here] & ~self.face[here] & ~self.stairs[here]

    def pave_in(self, points):
        """A paved place: round corners through these points."""
        from PIL import ImageDraw
        im = Image.new('1', (self.w, self.h))
        ImageDraw.Draw(im).polygon(self._curve(list(points) + [points[0]]), fill=1)
        self.cobble |= np.array(im)

    def island(self, x, y, rx, ry):
        self.water &= ~(np.hypot((self.X - x) / rx, (self.Y - y) / ry) < 1 + self.wobble * 0.14)

    def light(self, near=52, more=()):
        """Which grass lies open and which under the trees: open along the roads and in the places [(x, y, rx, ry)], dark in between, and in some islands."""
        d = ndimage.distance_transform_edt(~(self.road | self.trod | self.cobble | self.water | self.soil)).astype(np.float32)
        m = d < near + self.wobble * 30
        for x, y, rx, ry in more:
            here = np.s_[max(0, int(y - ry * 1.5)):int(y + ry * 1.5), max(0, int(x - rx * 1.5)):int(x + rx * 1.5)]
            m[here] |= np.hypot((self.X[here] - x) / rx, (self.Y[here] - y) / ry) < 1 + self.wobble[here] * 0.22
        big = noise((self.h, self.w), 34, self.seed + 60)
        self.grove = (~m | ((big > 0.70) & (d > 14))) & ~self.water

    def paint(self, snow=False):
        from maps import ground
        im = ground.paint(self, {**(ground.WINTER if snow else ground.SUMMER), **self.tones.get('winter' if snow else 'summer', {})})
        for s, x, y in self.stamps:
            im.alpha_composite(self.snow_prop(s, x) if snow and s.height > 20 else s, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
        return im

    # ---- under snow
    SNOW = ['#8fa3cc', '#b4c5e4', '#d3dff2', '#e9f0fa', '#fbfdff']

    def snow_prop(self, im, seed, house=False):
        """Snow on whatever faces the sky: the top of every edge, the lit side of leaves and roofs. Walls stay as they are."""
        a = np.array(im.convert('RGBA'))
        S = np.array([rgb(c) for c in self.SNOW])
        solid = a[..., 3] > 0
        h, w = solid.shape
        hue, sat = hue_sat(a)
        l = lum(a)
        leaf = solid & (hue > 58) & (hue < 178) & (sat > 0.18)
        roof = solid & RED(hue, sat, l)
        blue = solid & (hue > 185) & (hue < 250) & (sat > 0.42) & (l < 130) & (l > 24)
        if house:                                                             # its shaded side is nearly plum
            roof = solid & ((hue < 13) | (hue > 300)) & (sat > 0.36)
        else:                                                                 # a tree in blossom is a tree
            leaf |= solid & ((hue > 318) | (hue < 14)) & (sat > 0.16) if (solid & (hue > 318) & (sat > 0.16)).mean() > 0.2 else False
            roof[:] = False
            blue[:] = False
        if getattr(im, 'roofs', None) is not None:                            # no guess: doors have the colours of roofs
            leaf, roof, blue = np.zeros_like(solid), im.roofs & solid, np.zeros_like(solid)
        for m in (leaf, roof, blue):                                          # only if it is a real part of the thing: no flower turns white
            if m.sum() < 0.16 * solid.sum() and not hasattr(im, 'roofs'):
                m[:] = False
        n = noise((h + 8, w + 8), 6, seed)[:h, :w]
        b = a.copy()
        tops = solid & ~np.vstack([np.zeros((1, w), bool), solid[:-1]])          # the uppermost pixel of each column's pieces
        wide = ndimage.uniform_filter1d(tops.any(0).astype(float), 3)
        for m, share in ((leaf, 0.62), (roof | blue, 0.94)):
            if not m.any():
                continue
            ys = np.nonzero(m.any(1))[0]
            top, low = ys[0], ys[-1]
            v = (np.arange(h) - top)[:, None] / max(1, low - top)
            lo, hi = np.percentile(l[m], [5, 97])
            k = np.clip((l - lo) / max(1, hi - lo), 0, 1)
            lit = m & (k > 0.18 + v * share * (0.9 if share < 0.7 else 0.15) + (n - 0.5) * 0.35)
            if share > 0.7:                                                   # the roof's last row of tiles shows its colour
                under = ndimage.binary_dilation(~m & solid, iterations=1) | ~np.vstack([m[4:], np.zeros((4, w), bool)])
                lit = m & ~(under & (n > 0.25))
                if hasattr(im, 'roofs'):                                      # and here and there it has slid off
                    lit &= ~((noise((h + 8, w + 8), 15, seed + 3)[:h, :w] > 0.66) & (n > 0.34))
                k = k * 0.8 + 0.2
            q = np.clip((k * 2.6 + 1.9 + (n - 0.5)).astype(int), 1, 4)
            b[lit, :3] = S[q[lit]]
            b[lit & ~np.vstack([lit[1:], np.zeros((1, w), bool)]), :3] = S[1]
        flat = im.flat & solid if getattr(im, 'flat', None) is not None else np.zeros((h, w), bool)
        cap = np.zeros((h, w), bool)
        for x in range(w):
            for y in np.nonzero(tops[:, x])[0]:
                if y > h * 0.86 or flat[y:y + 3, x].any():
                    continue
                run = solid[y:y + 6, x].sum()
                d = min(run - 1, 1 + int(n[y, x] * 3.4))
                if run >= 4 and d > 0:
                    cap[y:y + d, x] = True
        cap = cap & ndimage.binary_opening(np.pad(cap, 1), np.ones((1, 3)))[1:-1, 1:-1]
        b[cap, :3] = S[4]
        b[cap & ~np.vstack([cap[1:], np.zeros((1, w), bool)]), :3] = S[2]
        if leaf.any() or hasattr(im, 'roofs'):
            return Image.fromarray(b, 'RGBA')
        # on everything else it lies as a soft heap: higher than the edge it covers, with a line of blue round it, or on snowy ground one doesn't see where it ends
        up = lambda m, k=1: np.vstack([m[k:], np.zeros((k, w), bool)])
        outer = cap & (np.cumsum(solid, 0) <= 4)                                 # (at its very top, not in a hole)
        heap = ndimage.binary_opening(np.pad(outer, 1), np.ones((1, 5)))[1:-1, 1:-1]
        heap = heap | up(heap) & ~solid
        lids, many = ndimage.label(flat)
        dim = np.zeros_like(heap)
        for i in range(1, many + 1):                                             # on a lid it lies as on a cushion: the rim shows at both ends, and here and there it hangs over the edge that looks at us
            m = lids == i
            xs = np.nonzero(m.any(0))[0]
            for x in xs:
                ys, at = np.nonzero(m[:, x])[0], abs(x - xs.mean()) / max(1, len(xs) / 2)
                if at > 0.94 or len(xs) < 6:
                    continue
                y1 = ys[-1] + int(np.clip(round((n[ys[-1], x] - 0.42) * 5), -1, 2)) + 1 - (at > 0.8)
                heap[max(1, ys[0] + (at > 0.8) - (at < 0.78) - (at < 0.5)):y1, x] = True
                dim[max(0, y1 - 2 - (x > xs.mean() + len(xs) * 0.2)):y1, x] = True
        heap &= np.arange(h)[:, None] > 0
        low = heap & ~up(heap)
        b[heap] = (*S[4], 255)
        b[heap & dim] = (*S[3], 255)
        b[low] = (*S[2], 255)
        edge = ~heap & ~solid & (np.roll(heap, -1, 0) | np.roll(heap, 1, 1) | np.roll(heap, -1, 1))
        edge[-1] = False
        b[edge] = (*rgb('#7b8fbe'), 255)
        return Image.fromarray(b, 'RGBA')

    # ---- the sun, the lamps, the rain
    def shade(self, k):
        """The shadows of all that stands there, on the ground. The sun stands high behind it all, so they fall straight towards whoever looks at the map, never to
        a side: `k` px for each px of height. Nothing is a board that is laid down: each thing has a body (`form`), and every slice of it lies where its height
        puts it. 1: in the shade; 2: right at its foot, a little darker; 3: what is thin (a post, a flower), a little paler."""
        m = np.zeros((self.h, self.w), np.uint8)
        laid = {}
        for p in self.props + self.casts:
            if 'box' not in p and not p['sun']:
                continue
            base = p.get('foot', p['base'])
            up = base - p['pos'][1] - p['im'].height
            key = p['im'].size, hash(p['im'].tobytes()), up, str(p.get('box', p.get('form'))), p.get('what')
            if key not in laid:
                laid[key] = _box_shadow(p['im'], *p['box'], k) if 'box' in p else _shadow(p['im'], up, p['form'], k, p.get('what'))
            s, ox, oy = laid[key]
            x, y = p['pos'][0] + ox, base + oy
            x0, y0, x1, y1 = max(0, x), max(0, y), min(self.w, x + s.shape[1]), min(self.h, y + s.shape[0])
            if x0 < x1 and y0 < y1:
                here = m[y0:y1, x0:x1]
                np.maximum(here, s[y0 - y:y1 - y, x0 - x:x1 - x], out=here)
        if self.face.any():                                                      # the hills cast one, too
            f = self.face & ~self.road & ~self.water
            for y in range(1, int(45 * (k - BACK)) + 1):
                here = m[y:]
                np.maximum(here, f[:-y] * np.uint8(2 if y < 3 else 1), out=here)
            m[f] = 0
        m[ndimage.binary_closing(m > 0, iterations=1) & (m == 0)] = 1
        m[(m == 1) & ~ndimage.binary_opening(m > 0, iterations=2)] = 3
        m[self.solid] = 0
        im = Image.fromarray(m, 'P')
        im.putpalette([0, 0, 0] + [255] * 9)
        im.info['transparency'] = bytes([0, 120, 153, 87])
        return im

    def lit(self):
        """The panes that are alight at night, in lamplight, and only where nothing stands before them."""
        o = Image.new('RGBA', (self.w, self.h))
        window, violet, cool = [np.array([rgb(c) for c in r]) for r in (('#c8702c', '#f0a040', '#ffc860', '#ffe9a4'), ('#6a48c8', '#9a72f0', '#cda4ff', '#f6e8ff'), ('#2f86a0', '#62bcd0', '#a8ecf0', '#f2fffa'))]       # (the merfolk's light is the sea's)
        for p in sorted((p for p in self.props if 'when' not in p), key=lambda p: p['base']):
            im = np.array(p['im'])
            solid = im[..., 3] > 0
            gone = Image.fromarray((solid * 255).astype(np.uint8))
            o.paste((0, 0, 0, 0), (p['pos'][0], p['pos'][1]), gone)
            if p['lit'] is None:
                continue
            m = p['lit'](im) & solid
            if not m.any():
                continue
            l = lum(im)
            lo, hi = np.percentile(l[m], [5, 95])
            k = np.clip(((l - lo) / max(1, hi - lo) * 4).astype(int), 0, 3)
            g = np.zeros_like(im)
            g[m, :3] = (violet if getattr(p['lit'], 'violet', False) else cool if getattr(p['lit'], 'cool', False) else window)[k[m]]
            g[m, 3] = 255
            o.paste(Image.fromarray(g, 'RGBA'), tuple(p['pos']), Image.fromarray(g[..., 3]))
        return o

    def wet(self):
        """Puddles, where the road lies low: how far each pixel is from the puddle's edge (R, 16 a pixel)."""
        low = noise((self.h, self.w), 26, self.seed + 12) + self.ripple * 0.05 + noise((self.h, self.w), 11, self.seed + 13) * 0.22
        ok = self.road & ~self.water & ~self.lawn & ~self.solid & ~self.stairs                      # (never on a stair)
        for m in self.liquids.values():                                             # nor into another puddle
            ok &= ~ndimage.binary_dilation(m, iterations=6)
        ok = ndimage.binary_erosion(ok, iterations=4)
        m = ndimage.binary_opening(ok & (low > np.percentile(low[ok], 86)), iterations=2)
        squash = ndimage.distance_transform_edt(m)
        r = np.clip(squash * 16, 0, 255).astype(np.uint8)
        return Image.fromarray(np.dstack([r, r, r, m.astype(np.uint8) * 255]), 'RGBA')

    def water_map(self):
        """What game and page paint the water from (game/shaders/regionwater.gdshader, page/js/region.js). R: how far from the land, up to 15 px, and 16 times which way it runs (flow);
        G: ten times what one sees there: 1 to 4 something mirrored (dark, green, the far bank's mud, its grass), 5 the near shore, 6 to 9 a lily pad, 25.5 it falls down a rock
        face; B: how many rows below the far shore. A: water."""
        W = self.water.copy()
        W |= self.lagoon
        for of in CLEAR:                                                            # the small ponds of the meadows, too: painted on the ground they lay there as still as a picture ("these water are static")
            if of in self.liquids:
                W |= self.liquids[of]
        h, w = W.shape
        fall = W & self.face
        flow = self.flow * W                                                        # 9 and 10: in a lake, near and not so far from where a stream meets it: it has the stream's tone and one between
        off = ndimage.distance_transform_edt(flow == 0) + self.wobble * 9 + self.ripple * 4
        flow[(flow == 0) & W & (off < 46)] = 10
        flow[(self.flow == 0) & W & (off < 22)] = 9
        near = np.minimum(15, np.ceil(ndimage.distance_transform_edt(np.pad(W, 1, mode='edge'))[1:-1, 1:-1])).astype(np.uint8)
        below, run = np.zeros((h, w), np.int32), np.zeros(w, np.int32)
        for y in range(h):
            run = np.where(W[y] & ~fall[y], np.where(fall[max(0, y - 1)], 60, run + 1), 0)      # (at the foot of a fall there is no bank)
            below[y] = run
        mirror = np.zeros((h, w), np.uint8)                                         # what is darker lies over what is lighter
        rank = np.array([9, 0, 1, 2, 3])
        shade = np.minimum(below, 60)                                               # the bank's shade grows narrower further out, as a mirrored point of land does; it has no upright sides
        for i in range(30):
            left, right = shade[:, :-1] - 1 - i % 2, shade[:, 1:] - 1 - i % 2
            np.maximum(shade[:, 1:], left, out=shade[:, 1:])
            np.maximum(shade[:, :-1], right, out=shade[:, :-1])
        shade = np.where(below > 60, below, np.where(below > 2, np.maximum(3, shade + np.round(self.ripple * 3.4)), below)) * W
        x = self.X[0]
        mud = (5.5 + 1.6 * np.sin(x * 0.31 + 2 * np.sin(x * 0.07))).astype(int)
        turf = mud + (3.2 + 1.6 * np.sin(x * 0.9) + 1.4 * np.sin(x * 2.3)).astype(int)
        still = (below > 0) & (below - self.Y <= 0)                                 # (a column that begins in the water has no far shore)
        mirror[still & (below <= turf)] = 4
        mirror[still & (below <= mud)] = 3
        for q in sorted(self.props, key=lambda q: q['base']):
            im, (px, _), b = q['im'], q['pos'], q['base'] - (3 if q.get('tree') else 1)
            n = int(im.height * 0.55)
            x0, x1, y1 = max(0, px), min(w, px + im.width), min(h, b + n)
            if x0 >= x1 or b < 0 or b >= y1 or 'when' in q or q.get('wet') or not W[b:y1, x0:x1].any():             # (before the mill the wheel stirs the water: nothing is mirrored there)
                continue
            a = np.asarray(im)[::-1][np.minimum(im.height - 1, (np.arange(y1 - b) / 0.55).astype(int))][:, x0 - px:x1 - px].astype(int)
            lum = a[..., 0] * 0.3 + a[..., 1] * 0.59 + a[..., 2] * 0.11
            kind = np.where(lum < 82, 1, np.where((a[..., 1] > a[..., 0]) & (a[..., 1] >= a[..., 2]), 4, 2))
            here = np.s_[b:y1, x0:x1]
            shore = self.Y[here] - below[here] + 1                                  # the far shore lies before the thing, not behind it; or it stands in the water itself
            on = (a[..., 3] > 127) & W[here] & ~fall[here] & (below[here] > 0) & ((shore >= b - 2) | W[min(h - 1, b + 1), min(w - 1, px + im.width // 2)])
            on &= rank[kind] < rank[mirror[here]]
            on &= np.arange(y1 - b)[:, None] < n - (1.6 + 1.6 * np.sin(x[x0:x1] * 0.8) + 1.4 * np.sin(x[x0:x1] * 2.1 + b))       # (nothing mirrored ends along a ruler)
            mirror[here][on] = kind[on]
        side = np.zeros_like(W)
        for i in range(1, 5):
            side[:-i] |= ~W[i:]
            if i < 4:
                side[:, i:] |= ~W[:, :-i]
                side[:, :-i] |= ~W[:, i:]
        sea = W & ~fall & (ndimage.distance_transform_edt(~self.sea) < 46 + self.wobble * 16)        # (and a river's mouth)
        shoal = self.lagoon.copy()
        for of in CLEAR if shoal.any() else ():                                     # (on such a coast every pool is as clear)
            if of in self.liquids:
                shoal |= self.liquids[of]
        if sea.any():                                                               # (where a river runs out it grows lighter bit by bit)
            flow[(flow > 0) & (flow < 9) & (ndimage.distance_transform_edt(~(sea | shoal)) < 64 + self.wobble * 14)] = 9
        # 11: the sea. B is there how far it is from any land, for its waves go by that; of a bank nothing is mirrored in it
        if sea.any():
            flow[sea] = 11
            out = ndimage.distance_transform_edt(np.pad(W & ~shoal, 1, mode='edge'))[1:-1, 1:-1]
            shade = np.where(sea, np.minimum(250, out), shade)
            mirror[sea] = 0                                                         # (nor anything else: in the surf a boat's reflection is a dark blotch)
            side &= ~sea
        # 12: a lagoon. It is as clear as air, so nothing is mirrored in it either; and where it ends the sea breaks on its reef
        if shoal.any():
            flow[shoal] = 12
            shade = np.where(shoal, np.minimum(250, ndimage.distance_transform_edt(np.pad(W, 1, mode='edge'))[1:-1, 1:-1]), shade)
            lie = self.depths(shoal)
            mirror[shoal] = lie[shoal]                                              # (0 pale over sand, 1 deeper, 2 deep, 3 a bank of sand right under the surface)
            side &= ~shoal
        code = mirror.astype(np.int32)
        code[(code == 0) & side & W & (near <= 4) & (below > 8)] = 5
        for im, px, py in self.pads:
            a = np.asarray(im)
            y1, x1 = min(h, py + a.shape[0]), min(w, px + a.shape[1])
            here = np.s_[max(0, py):y1, max(0, px):x1]
            a = a[max(0, -py):y1 - py, max(0, -px):x1 - px]
            on = (a > 0) & W[here] & ~fall[here]
            code[here][on] = a[on] + 5
        g = np.where(fall, 255, code * 10).astype(np.uint8)
        return Image.fromarray(np.dstack([near + 16 * flow, g, np.minimum(255, shade).astype(np.uint8), W.astype(np.uint8) * 255]).astype(np.uint8), 'RGBA')

    def depths(self, shoal):
        """How deep a lagoon is: hollows with round edges, here and there a bank of sand, and where a stream runs into it a channel that loses itself."""
        land = ndimage.distance_transform_edt(shoal | self.water).astype(np.float32)
        hollow = noise((self.h, self.w), 74, self.seed + 71) + 0.07 * self.wobble * np.minimum(1, land / 30) - 0.30 * np.clip(1 - land / 44, 0, 1)
        run = ndimage.distance_transform_edt(~((self.flow > 0) & self.water)).astype(np.float32) + self.wobble * 16 + self.ripple * 4
        k = np.zeros((self.h, self.w), np.uint8)
        k[(hollow < 0.20) & (land > 12)] = 3
        k[hollow > 0.62] = 1
        k[(hollow > 0.76)] = 2
        k[(run < 128) & (k != 2)] = 1
        k[run < 78] = 2
        k[run < 34] = 4
        return k

    def stops(self):
        """Where nobody can walk: the water, the rock faces, the foot of what stands there, and the gaps that Lio is too broad for. What looks open is open: no wall that one can't see. Only where
        crowns touch is a wood closed: it is a few big shapes with open land between them, not a hundred trunks to get caught on. The ways stay open."""
        s = (self.water | self.walled & ~self.low | (self.face & ~self.road)) & ~self.free_way
        ways = self.road & ~self.soil | self.trod | self.cobble                 # (a field is of earth too, but no way: a row of beans is one thing)
        trunks, feet = np.zeros_like(s), np.zeros_like(s)
        broad = {tuple(q['feet']) for q in self.props if q['feet'] and q['what'] in HITBOX and q['what'] not in PLANTS | {'fence', 'gate', 'pier', 'wall', 'trellis'}}
        for x, y, w, h in self.blocks:
            round_ = (x, y, w, h) in self.round
            if (x, y, w, h) in broad:
                x, w = x - ARM, w + 2 * ARM                                         # (his feet are 12 px broad, he himself 20: he keeps his arm out of what he stands beside)
            here = np.s_[max(0, y):y + h, max(0, x):x + w]
            feet[here] |= ((self.X[here] + 0.5 - x - w / 2) / w) ** 2 + ((self.Y[here] + 0.5 - y - h / 2) / h) ** 2 < 0.26 if round_ else True
        for q in self.props:
            if q.get('tree') and q['feet']:
                x, y, w, h = q['feet']
                trunks[max(0, y):y + h, max(0, x):x + w] = True
        s |= feet
        s |= closed(trunks, *GROVE) & ~ways
        s |= closed(s, *GAP) & ~ways
        lab, _ = ndimage.label(s)
        keep = np.bincount(lab.ravel()) > CRUMB
        keep[np.unique(lab[feet])] = True                                       # (whatever is of a type that stops one does, however small its foot is)
        keep[0] = False
        return keep[lab]


ARM = 3                                                  # px: so much broader than his feet he is, on either side
CRUMB = 110                                              # px^2: what filling the gaps leaves over in the corners
GAP, GROVE = (10, 7), (28, 20)                           # half the width and half the depth of what one can still walk through: between two things (he is 20 px broad), and between two trees


def closed(m, a, b):
    """The mask with every gap in it filled that an ellipse of these half axes doesn't go through."""
    h, w = m.shape[0] // 2, m.shape[1] // 2                                      # (at half the size: it is only about gaps)
    s = m[:h * 2, :w * 2].reshape(h, 2, w, 2).any((1, 3))
    far = ndimage.distance_transform_edt(~s, (a / b, 1)) > a / 2
    s |= ndimage.distance_transform_edt(~far, (a / b, 1)) > a / 2
    got = m.copy()
    got[:h * 2, :w * 2] |= s.repeat(2, 0).repeat(2, 1)
    return got


def rings(m, slack=2.0):
    """The outlines of a mask, its holes' too, as closed lines of few corners: [[x, y, x, y, ...], ...]. What is inside is what an odd number of them go round."""
    p = np.pad(m, 1)
    edges = {}
    for dy, dx, (x0, y0), (x1, y1) in ((-1, 0, (0, 0), (1, 0)), (0, 1, (1, 0), (1, 1)), (1, 0, (1, 1), (0, 1)), (0, -1, (0, 1), (0, 0))):
        ys, xs = np.nonzero(p & ~np.roll(p, (-dy, -dx), (0, 1)))
        for y, x in zip((ys - 1).tolist(), (xs - 1).tolist()):
            edges.setdefault((x + x0, y + y0), []).append((x + x1, y + y1))
    got = []
    while edges:
        at = start = next(iter(edges))
        line = []
        while True:
            line.append(at)
            to = edges[at]
            nxt = to.pop()
            if not to:
                del edges[at]
            at = nxt
            if at == start:
                break
        a = np.array(line, np.float32)
        if len(a) < 24:                                                          # a crumb
            continue
        k = int(np.argmax(np.hypot(*(a - a[0]).T)))
        keep = np.zeros(len(a) + 1, bool)
        a = np.vstack([a, a[:1]])
        keep[[0, k, -1]] = True
        todo = [(0, k), (k, len(a) - 1)]
        while todo:
            i, j = todo.pop()
            if j - i < 2:
                continue
            (ax, ay), (bx, by) = a[i], a[j]
            dx, dy = bx - ax, by - ay
            q = a[i + 1:j]
            n = math.hypot(dx, dy)
            d = np.abs((q[:, 0] - ax) * dy - (q[:, 1] - ay) * dx) / n if n else np.hypot(q[:, 0] - ax, q[:, 1] - ay)
            c = int(np.argmax(d))
            if d[c] > slack:
                keep[i + 1 + c] = True
                todo += [(i, i + 1 + c), (i + 1 + c, j)]
        got.append([int(v) for v in a[:-1][keep[:-1]].ravel()])
    return got


def pack(ims, wide=1024):
    """Shelves, the tallest first: the sheet and where each picture is on it."""
    order = sorted(range(len(ims)), key=lambda i: -ims[i].height)
    at, x, y, row = {}, 0, 0, 0
    for i in order:
        im = ims[i]
        if x + im.width > wide:
            x, y, row = 0, y + row + 1, 0
        at[i] = [x, y, im.width, im.height]
        x += im.width + 1
        row = max(row, im.height)
    sheet = Image.new('RGBA', (wide, y + row))
    for i, r in at.items():
        sheet.paste(ims[i], (r[0], r[1]))
    return sheet, at


PIECE = 1024, 960                                        # px: the ground is cut into pieces of this size; the game holds only the ones in view


def _runs(row, gap):
    """[from, to) of each stretch of a row, small gaps closed."""
    xs = np.nonzero(row)[0]
    if not len(xs):
        return []
    cut_ = np.nonzero(np.diff(xs) > gap)[0]
    return list(zip([xs[0], *xs[cut_ + 1]], [*(xs[cut_] + 1), xs[-1] + 1]))


BACK = 0.09                                                                      # of its height: so far each shadow lies back under what throws it


ROUNDED = {'barrel', 'basket', 'planter', 'pot', 'tub', 'well', 'idol', 'drum', 'monument', 'den', 'kiln', 'hearth', 'thorns', 'straw', 'stump', 'nest', 'tent', 'mine', 'post', 'table', 'totem', 'menhir', 'shell', 'hive'}


@functools.lru_cache(None)
def _foot_of(data, w, h):
    a = np.frombuffer(data, np.uint8).reshape(h, w) > 0
    low = a[max(0, h - max(10, round(min(w, h) * 0.32))):]
    on = np.nonzero(low.sum(0) >= 5)[0]                                                      # (no guy rope, no blade of grass)
    return (int(on[0]), int(on[-1]) + 1) if len(on) else (0, 0)


def foot_of(im):
    """From where to where a thing stands on the ground, in px of its picture."""
    return _foot_of(np.asarray(im.convert('RGBA'))[..., 3].tobytes(), im.width, im.height)


def upright(q, a=None, feet=None):
    """What is broad and stands on a round foot, or lies at a slant, meets the ground further back at its sides than in its middle. So it is cut into upright strips, each on the line where it stands there. As one picture on one line,
    whoever stood beside it stood behind it, and lost a slice: "bug, player got clipped here" (the user, 2027-01-02, at the steps of Aldric's statue). -> [(from, to, its line)] in px of its picture, or None"""
    from maps.slant import SLANT
    what, feet = q.get('what'), feet or q.get('feet')
    if a is None:
        if not feet or what not in HITBOX or what in PLANTS | {'fence', 'gate', 'pier', 'wall'} or 'when' in q:
            return None
        a = np.asarray(q['im'])[..., 3] > 0
    h, w = a.shape
    if w < 40 or what in {'hives', 'stall', 'woodpile', 'feast', 'watchtower', 'sawbench', 'trellis', 'thorns'} or not round_foot(a) and what not in LYING:          # (these stand on legs, or straight)
        return None
    rise = np.where(a.any(0), np.argmax(a[::-1], 0), 99)                                     # so far over its lowest px it ends in each column,
    rise = ndimage.median_filter(np.minimum(rise, min(46, feet[2] / 2 * SLANT)), 5)          # but no further than its foot goes back: what reaches out over that hangs in the air
    if rise.max() < 5:
        return None
    cuts = [0]
    for c in range(2, w - 1):
        if c - cuts[-1] >= 2 and abs(rise[c] - rise[cuts[-1]]) > 3:
            cuts.append(c)
    return [(x0, x1, int(q['base'] - round(float(rise[x0:x1].mean())))) for x0, x1 in zip(cuts, cuts[1:] + [w])]


def round_foot(a):
    """Does it stand on something round? Then the lowest edge of its picture is an arc: its middle reaches further down than its sides. -> so many px over its lowest row the middle of its foot lies, or 0 if it
    stands on a straight edge. ("Shadow of the statue is blocky which is incorrect", the user, 2027-01-02: whoever had put it there had said how deep it is, and a depth makes a box)"""
    h, w = a.shape
    wide = []
    for r in range(h - 1, max(-1, h - 4 - int(w * 0.34)), -1):
        on = np.nonzero(a[r])[0]
        wide.append(on[-1] - on[0] + 1 if len(on) else 0)
    most = max(wide)
    if most < 6:
        return 0
    at = next(i for i, n in enumerate(wide) if n >= most * 0.97)
    first = next(n for n in wide if n)
    return int(min(at, most * 0.25)) if at >= max(2, most * 0.06) and most - first >= most * 0.22 else 0


def _solid_shadow(a, mid, solids, k):
    """The shadow of what one knows better than its picture tells: bodies that stand side by side and one on the other. `a`: its picture, as a mask; `mid`: how far over its lowest row the middle of its foot lies;
    `solids`: [(how far beside the middle, half its width, its depth on the ground or None if it is round, from which height, to which)]; instead of one of them a height: what its picture shows over that is thrown down
    row by row, as it is drawn (a figure on its stone)."""
    from maps.slant import SLANT
    h, w = a.shape
    tall = max([h - mid] + [s[4] for s in solids if isinstance(s, tuple)])
    back, slide = mid * 2 + 10, k - BACK
    m = np.zeros((back + int(tall * slide) + 16, w + 40), np.uint8)
    Y, X = np.mgrid[0:m.shape[0], 0:m.shape[1]]
    Y, X = Y + 0.5 - back + mid, X + 0.5 - 20 - w / 2
    for s in solids:
        if not isinstance(s, tuple):
            for u in range(s + mid, h):
                for l, e in _runs(a[h - 1 - u], 2):
                    rx = (e - l) / 2
                    m[np.hypot((X + w / 2 - l - rx) / rx, (Y - (u - mid) * slide) / max(1.6, rx * 0.34)) < 1] = 1
            continue
        dx, rx, deep, lo, hi = s
        for z in np.arange(lo, hi + 1, 2.0):
            y = Y - z * slide
            m[np.hypot((X - dx) / rx, y / (rx * SLANT)) < 1 if deep is None else (abs(X - dx) < rx) & (abs(y) < deep * SLANT / 2)] = 1
    for dx, rx, deep, lo, hi in (s for s in solids if isinstance(s, tuple) and s[3] == 0):       # right at its foot it is darkest
        g = max(2.5, rx * 0.085)
        ring = lambda g: np.hypot((X - dx) / (rx + g), Y / ((rx + g) * SLANT)) < 1 if deep is None else (abs(X - dx) < rx + g) & (abs(Y) < deep * SLANT / 2 + g)
        m[ring(g) & ~ring(0) & (Y > -rx * SLANT * 0.2)] = 2
    return m, -20, -back


def _shadow(im, up, form, k, what=None):
    """The shadow of one thing: a mask, and where its corner lies from the left edge of the picture and from the foot. `form`: 'round' (a tree, a barrel), 'flat'
    (a fence, washing), or how many px deep it is (a crate, a stall)."""
    a = np.array(im)[..., 3] > 120
    h, w = a.shape
    if isinstance(form, tuple):
        return _solid_shadow(a, *form, k)
    arc = round_foot(a) if what in ROUNDED and up == 0 else 0
    if (arc or what == 'straw') and not isinstance(form, str):                                       # (a number says how deep a box is; this is none)
        form = 'round'
    if form == 'lies':                                                           # a log, a boat, a mound: each column of it touches the ground at a place of its own, and throws its shadow from there
        top = np.where(a.any(0), np.argmax(a, 0), h)
        foot = ndimage.median_filter(np.where(a.any(0), h - np.argmax(a[::-1], 0), 0), 5)
        far = foot - h + 1 + np.round((k + 0.06) * (foot - top)).astype(int)
        m = np.zeros((h + max(0, int(far.max())) + 4, w + 8), np.uint8)
        y = np.arange(m.shape[0])[:, None] - h
        m[:, 4:4 + w][(y < far) & (y > top - h + 4) & a.any(0)] = 1
        m[:, 4:4 + w][(abs(y - foot + h) <= 1) & a.any(0)] = 2
        m[:, 4:4 + w][:, :2] = 0
        return m, -4, -h
    small = h + up <= 17                                                         # grass and flowers: their blades, not a blot
    rows = [(up + h - 1 - r, _runs(a[r], 1 if small else 4)) for r in range(h - 1, -1, -1)]              # how high, and what is there: the lowest first
    wide = [max((e - l for l, e in q), default=0) for _, q in rows]
    lean = (h + up) * BACK
    back = int(lean) + (int(w * 0.35) + 8 + arc if form == 'round' else 6 if form == 'flat' else form + 3)
    m = np.zeros((back + int((h + up) * k + w * 0.35) + 8, w + 10), np.uint8)
    Y, X = np.mgrid[0:m.shape[0], 0:m.shape[1]]
    Y, X = Y + 0.5 - back, X + 0.5 - 4                                           # from the foot, from the left edge

    def pool(x, y, rx, ry, tone=1):
        m[np.hypot((X - x) / rx, (Y - y) / ry) < 1] = tone
    if form == 'round' and h + up > 40 and max(wide) >= 24 and max(wide) > max(wide[:8]) * 2:            # a crown on its trunk: a flat pool of leaves
        high, x = np.mean([(u, (q[0][0] + q[-1][1]) / 2) for (u, q), n in zip(rows, wide) if n > max(wide) / 2], 0)
        rx, ry, y = max(wide) * 0.46, max(wide) * (0.12 + 0.4 * k), high * (k * 0.55 - 0.19)             # (the trunk stands in its front half)
        pool(x, y, rx * 0.94, ry * 0.90)
        rng = np.random.default_rng(w * 31 + h)
        n = int(math.pi * math.sqrt(2 * (rx * rx + ry * ry)) / 6)
        for i in range(n):
            t, s = (i + rng.uniform(-0.25, 0.25)) / n * 2 * math.pi, rng.uniform(2.6, 4.4)
            pool(x + rx * 0.92 * math.cos(t), y + ry * 0.86 * math.sin(t), s, s * 0.62)
        l, e = rows[0][1][0]
        pool((l + e) / 2, 0, (e - l) / 2 + 3, 3, 2)
        return m, -4, -back
    low = [n for n in wide[:min(14, int(h * 0.3) + 1)] if n]
    lift = 1.0 if form != 'round' or small or not low else arc or min(9.0, max(low) * 0.19)          # a round foot: its middle lies behind its lowest pixel
    for u, q in rows:
        for l, e in q:
            near = u < 5 and not small
            sy = back + max(0, u - arc) * k - (0 if near or u < arc else lean)           # (what lies lower than the middle of the foot is the foot itself, and no height)
            if form == 'round':
                rx, cy = (e - l) / 2, sy - lift
                ry = max(0.7, rx * (0.2 if small else 0.38))
                for y in range(math.ceil(cy - ry), math.floor(cy + ry) + 1):
                    half = rx * math.sqrt(max(0.0, 1 - ((y - cy) / ry) ** 2))
                    m[y, int(4 + l + rx - half + 0.5):int(4 + l + rx + half + 0.5)] |= 1
                    if near:
                        m[y:y + 2, int(4 + l + rx - half) - 1:int(4 + l + rx + half) + 2] = 2
            else:
                deep = 2 if form == 'flat' else form
                m[int(sy) - deep:int(sy) + 1, 4 + l:4 + e] |= 1
                if near:
                    m[int(sy) - deep:int(sy) + 2, 3 + l:5 + e] = 2
    m[m == 3] = 2
    return m, -4, -back


def _box_shadow(im, deep, high, k):
    """The shadow of a house or a wall, `deep` on the ground: every column of its picture throws its own, so that a gable's ends in a point. `high`: one height
    for all of them (a wall, of which we see the walk as well), or 0."""
    a = np.array(im)[..., 3] > 120
    h, w = a.shape
    top = np.where(a.any(0), np.argmax(a, 0), h)
    foot = ndimage.maximum_filter1d(np.where(a.any(0), h - np.argmax(a[::-1], 0), 0), 17)       # (under the eaves: where the wall beside them stands)
    far = foot - h + np.round((k - BACK) * np.full(w, high) if high else (k * 0.85 - BACK) * (foot - top)).astype(int)
    m = np.zeros((deep + max(0, int(far.max())) + 4, w + 8), np.uint8)
    y = np.arange(m.shape[0])[:, None] - deep
    m[:, 4:4 + w][y < far] = 1
    m[:, 4:4 + w][(abs(y - foot + h) <= 1) & (y < far)] = 2
    if high:                                                                     # a wall that runs away from us: a hand's breadth on both its sides
        m[:deep, 1:7 + w] = np.maximum(m[:deep, 1:7 + w], 1)
    return m, -4, -deep


def few(im):
    """The ground in at most 256 colours: a third of the size, and no visible change (it hasn't many more)."""
    return im.convert('RGB').quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)


def cut(im, mid, layer):
    """Into pieces: overworld/<id>/<layer>-<column>-<row>.png. Returns which of them hold anything."""
    os.makedirs(os.path.join(SPRITES, 'overworld', mid), exist_ok=True)
    got = []
    for j in range(math.ceil(im.height / PIECE[1])):
        for i in range(math.ceil(im.width / PIECE[0])):
            box = (i * PIECE[0], j * PIECE[1], min(im.width, (i + 1) * PIECE[0]), min(im.height, (j + 1) * PIECE[1]))
            p, path = im.crop(box), os.path.join(SPRITES, 'overworld', mid, f'{layer}-{i}-{j}.png')
            some = p.convert('RGBA').getchannel('A').getbbox() if im.mode != 'RGB' else True
            if not some:
                if os.path.exists(path):
                    os.remove(path)
                continue
            if 'transparency' in im.info:
                p.save(path, transparency=im.info['transparency'], optimize=True)
            else:
                p.save(path, optimize=True)
            got.append(f'{i}-{j}')
    return got


# The light of each time of the day and what each weather does to it: the picture is multiplied by `mul`, then `add` is added.
# `grey`: how much of the colour goes out of it. The page and the game both read these numbers from the map's json.
TIMES = {'day': {'mul': [1, 1, 1], 'add': [0, 0, 0]}, 'afternoon': {'mul': [1, 0.85, 0.65], 'add': [10, 0, 18]}, 'night': {'mul': [0.30, 0.38, 0.62], 'add': [12, 8, 26]}}
WEATHERS = {'clear': {'mul': [1, 1, 1], 'add': [0, 0, 0], 'grey': 0}, 'rain': {'mul': [0.74, 0.80, 0.92], 'add': [4, 6, 14], 'grey': 0.28}, 'snow': {'mul': [0.94, 0.97, 1], 'add': [0, 0, 0], 'grey': 0},
            'fog': {'mul': [0.88, 0.90, 0.96], 'add': [10, 10, 18], 'grey': 0.30}, 'storm': {'mul': [0.60, 0.66, 0.82], 'add': [4, 5, 14], 'grey': 0.34}}


def sky_tiles(size=512):
    """What drifts over every map: banks of fog, without a seam (one is laid beside the other)."""
    os.makedirs(out('sprites', 'overworld', 'sky'), exist_ok=True)

    def soft(seed, *waves):
        n = np.random.default_rng(seed).normal(size=(size, size))
        total = 0
        for (sy, sx), much in waves:
            g = ndimage.gaussian_filter(n, (sy, sx), mode='wrap')
            total = total + g / g.std() * much
        return total
    f = soft(8, ((20, 70), 1), ((6, 20), 0.30))
    steps = np.zeros((size, size), np.uint8)
    for least in (45, 65, 82):
        steps += (f > np.percentile(f, least)).astype(np.uint8)
    Image.fromarray(np.dstack([np.full((size, size, 3), 255, np.uint8), np.array([0, 46, 86, 122], np.uint8)[steps]]), 'RGBA').save(out('sprites', 'overworld', 'sky', 'fog.png'), optimize=True)


# what falls out of a shadow: a coin that turns, a heap of coins, a mote of light, and a pouch (its cloth in five colours, by rarity)
DROPS = [
    ['..oooo..', '.oyyyyo.', 'oylwyyao', 'oywyyyao', 'oyyyyaao', 'oyyyaaao', '.oaaaao.', '..oooo..'],
    ['...ooo..', '..oyyyo.', '..olwyao', '..owyyao', '..oyyyao', '..oyyaao', '..oaaao.', '...ooo..'],
    ['...oo...', '..oyyo..', '..owyo..', '..owyo..', '..oyao..', '..oyao..', '..oaao..', '...oo...'],
    ['..ooo...', '.oyyyo..', 'oyywlo..', 'oyyywo..', 'oayyyo..', 'oaayyo..', '.oaaao..', '..ooo...'],
    ['....oooo....', '...oywyao...', '...oyyaao...', '.ooooooooo..', 'oywyaoywyao.', 'oyyaaoyyaao.', '.oooooooooo.', '............'],
    ['...w....', '..wyw...', '.wyyyw..', '..wyw...', '...w....'],
    ['....w...', '...w....', '..wyw...', '...w....', '..w.....'],
    ['...o...o....', '..oDo.oDo...', '...oDoDo....', '..oorrroo...', '..oMMLMMo...', '.oMMLLMMMo..', 'oMMLLMMMMDo.', 'oMMMMMMMDDo.', 'oDMMMMMDDDo.', '.oDDDDDDDo..', '..ooooooo...'],
]
CLOTH = {'common': ('#5e6878', '#8b96a6', '#c2ccd8'), 'uncommon': ('#3a7d3a', '#6cbf4a', '#b4e67c'), 'rare': ('#2f6fc4', '#64b3f0', '#b8e2ff'), 'epic': ('#6d3aa8', '#a974e0', '#dcb8ff'), 'legendary': ('#b8742c', '#f2b84b', '#ffe9a4')}


def drops_sheet():
    """overworld/drops.png: cells of 12 px in a row: 0 to 3 the coin, 4 the heap, 5 and 6 the mote, 7 to 11 the pouches."""
    base = {'o': '#4a2a30', 'y': '#f2b84b', 'l': '#ffe9a4', 'w': '#fffbe0', 'a': '#c07a2c', 'r': '#f2d16b'}
    im = Image.new('RGBA', (12 * 12, 12))
    rows = [(g, base) for g in DROPS[:7]] + [(DROPS[7], {**base, 'D': c[0], 'M': c[1], 'L': c[2]}) for c in CLOTH.values()]
    for i, (grid, cols) in enumerate(rows):
        x0, y0 = i * 12 + (12 - len(grid[0])) // 2, 12 - len(grid)
        for y, line in enumerate(grid):
            for x, ch in enumerate(line):
                if ch != '.':
                    im.putpixel((x0 + x, y0 + y), rgb(cols[ch]) + (255,))
    im.save(out('sprites', 'overworld', 'drops.png'))


def small(land, ground, mid):
    """The whole map as one small picture, a pixel for every sixteen: what the page and the game show to find one's way."""
    g = ground.copy()
    for q in sorted((q for q in land.props if 'when' not in q), key=lambda q: q['base']):
        x, y = q['pos']
        if x < g.width and y < g.height:
            g.alpha_composite(q['im'], (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
    a = np.array(g.convert('RGB'))
    deep = ndimage.binary_erosion(land.water & ~land.face, iterations=5)
    a[land.water & ~land.face], a[deep] = rgb(land.WATER[2]), rgb(land.WATER[4])
    a = Image.fromarray(a)
    a.resize((land.w // 16, land.h // 16), Image.BOX).save(out('sprites', 'overworld', mid, 'small.png'), optimize=True)
    a.resize((512, land.h * 512 // land.w), Image.BOX).quantize(200, dither=Image.Dither.NONE).save(out('sprites', 'overworld', mid, 'map.png'), optimize=True)      # the game's map screen


class Paths:
    """The way from one place to another for somebody who lives there: round everything, and by the streets rather than over the grass."""
    CELL = 4

    def __init__(self, land, free):
        c = self.CELL
        self.free, self.none = free, []
        h, w = land.h // c, land.w // c
        cut = lambda m: m[:h * c, :w * c].reshape(h, c, w, c)
        street = cut(land.road | land.cobble).mean((1, 3)) > 0.5
        is_open = cut(free).all((1, 3))
        parts, _ = ndimage.label(is_open)                # only what hangs together with the rest of the land
        self.open = parts == np.bincount(parts[is_open]).argmax()
        self.near = ndimage.distance_transform_edt(~self.open, return_distances=False, return_indices=True)
        self.shape = h, w
        self.cost = np.where(street, 1.0, 2.6) + 8.0 * self.behind(land)

    def behind(self, land, wide=14, high=28):
        """Where somebody is half hidden or more by what stands before the place (a statue, a stall, a roof): one rather goes round it on the near side. A name over nobody is a riddle."""
        c, (h, w) = self.CELL, self.shape
        got = np.zeros((h, w), bool)
        for p in land.props:
            im = p['im']
            if im.width < 12 or im.height < 14 or p['what'] in SWAYS | {'twig'}:
                continue
            a = np.pad(np.asarray(im)[..., 3] > 0, ((high + 1, 1), (wide + 1, wide + 1))).astype(np.int32).cumsum(0).cumsum(1)
            (px, py), (ah, aw) = p['pos'], a.shape
            for cy in range(max(0, py // c), min(h, (p['base'] - 2) // c)):
                cx = np.arange(max(0, px // c - 1), min(w, (px + im.width) // c + 2))
                y1 = min(ah - 1, cy * c + c // 2 - py + high)                         # (the row under his feet, in the padded picture)
                x0 = np.clip(cx * c + c // 2 - wide // 2 - px + wide, 0, aw - 1)
                x1, y0 = np.clip(x0 + wide, 0, aw - 1), max(0, y1 - high)
                got[cy, cx] |= a[y1, x1] - a[y0, x1] - a[y1, x0] + a[y0, x0] > 0.4 * wide * high
        return got

    def cell(self, p):
        y, x = min(self.shape[0] - 1, max(0, int(p[1]) // self.CELL)), min(self.shape[1] - 1, max(0, int(p[0]) // self.CELL))
        return int(self.near[0][y, x]), int(self.near[1][y, x])

    def at(self, p):
        """The spot nearest to p that one can walk to."""
        y, x = self.cell(p)
        return list(p[:2]) if (y, x) == (int(p[1]) // self.CELL, int(p[0]) // self.CELL) else [x * self.CELL + self.CELL // 2, y * self.CELL + self.CELL // 2]

    def find(self, a, b):
        import heapq
        c, (h, w) = self.CELL, self.shape
        s, e = self.cell(a), self.cell(b)
        far = lambda q: math.hypot(q[0] - e[0], q[1] - e[1])
        heap, cost, came = [(far(s), s)], {s: 0.0}, {}
        while heap:
            _, q = heapq.heappop(heap)
            if q == e:
                break
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    n = q[0] + dy, q[1] + dx
                    if (dy or dx) and 0 <= n[0] < h and 0 <= n[1] < w and self.open[n] and self.open[q[0], n[1]] and self.open[n[0], q[1]]:
                        k = cost[q] + self.cost[n] * math.hypot(dy, dx)
                        if k < cost.get(n, 1e9):
                            cost[n], came[n] = k, q
                            heapq.heappush(heap, (k + far(n), n))
        if e not in cost:
            self.none.append(f'no way from {a} to {b}')
            return [list(a), list(b)]
        q, line = e, [e]
        while q != s:
            q = came[q]
            line.append(q)
        line = line[::-1]
        got, i = [line[0]], 0                            # corners only: as far ahead as one sees over ground that is no worse
        while i < len(line) - 1:
            j = min(len(line) - 1, i + 60)
            while j > i + 1 and not self._clear(line[i], line[j], max(self.cost[q] for q in line[i:j + 1])):
                j -= 1
            got.append(line[j])
            i = j
        return [list(a)] + [[x * c + c // 2, y * c + c // 2] for y, x in got[1:-1]] + [list(b)]

    def _clear(self, a, b, worst):
        n = int(max(abs(a[0] - b[0]), abs(a[1] - b[1])) * 2)
        for i in range(n + 1):
            q = round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n)
            if not self.open[q] or self.cost[q] > worst:
                return False
        return True


def settle(land, stop, extra):
    """Everything that lives there stands where one can stand: what was planned in the water, a trunk or a wall goes to the nearest free spot.
    A hunting ground gets its `spots`, one for each of its shadows, spread like the seeds of a sunflower."""
    free = ~(stop | (land.solid & ~land.free_way) | land.planted)                  # (nobody who lives here walks through a flower bed; on a pier one may stand)
    free[:, :20] = free[:, -20:] = free[:30] = free[-20:] = False
    whole, _ = ndimage.label(on_foot(stop))                                                      # (over the bridges too)
    sx, sy = extra['spawns']['start']
    free = ndimage.binary_erosion(free, iterations=9) & (whole == whole[sy, sx])                 # and only where one gets to from the way in
    near = ndimage.distance_transform_edt(~free, return_distances=False, return_indices=True)
    moved = []
    paths = Paths(land, free)

    def at(p, what=None):                                # (`near` is what it says when it is asked)
        x, y = min(land.w - 1, max(0, int(p[0]))), min(land.h - 1, max(0, int(p[1])))
        q = [int(near[1][y, x]), int(near[0][y, x])]
        if what and math.dist(q, (x, y)) > 1:
            moved.append(f'{what} {math.dist(q, (x, y)):.0f} px')
        return q

    def seen(p, wide, high, what):                       # the nearest free place where nothing stands before it
        among = land.standing(*p, 380, 380)
        for far in range(0, 240, 8):
            for k in range(10 if far else 1):
                a = k * math.tau / 10 + far
                q = at((p[0] + math.cos(a) * far, p[1] + math.sin(a) * far * 0.7))
                if land.hidden(among, *q, wide, high) < 0.05:
                    if math.dist(p, q) > 12:
                        moved.append(f'{what} {tuple(p)} {math.dist(p, q):.0f} px')
                    return q
        raise SystemExit(f'{what} at {p} can be seen from nowhere')
    for g in extra['grounds']:
        from maps import camps
        g['dens'] = [at(p) for p in g['camp'].dens]
        g['spots'], g['doing'] = [], camps.company(g.pop('camp'), g['kinds'], g['many'], at)
        for q in g['doing']:
            g['spots'].append(at(q.pop('at')) if 'up' not in q else list(q.pop('at')))
            if 'to' in q:
                q['to'] = at(q['to'])
    for c in extra['chests']:
        c['pos'] = seen(c['pos'], 22, 18, 'a chest')
    places = []                                          # where somebody stands: nobody else does (Greta stood in Abel)

    def alone(q, who, find):
        for far in range(0, 120, 6):
            for k in range(12 if far else 1):
                a = k * math.tau / 12
                p = find((q[0] + math.cos(a) * far, q[1] + math.sin(a) * far * 0.7))
                if all(o is who or abs(p[0] - x) >= 26 or abs(p[1] - y) >= 48 for o, x, y in places) and (not far or land.hidden(land.standing(p[0], p[1] + 90, 190, 160), *p, 14, 33) < 0.1):
                    if far:
                        moved.append(f"{who['sheet'].split('/')[-1][:-4]} away from somebody at {tuple(int(v) for v in q[:2])}")
                    places.append((who, *p))
                    return list(p)
        raise SystemExit(f"{who['sheet']} at {q} stands in somebody")
    def in_view(p, who, find):                           # who would stand behind something, stands beside it
        q = find(p)
        behind = lambda u: Land.hidden(land.standing(u[0], u[1] + 90, 190, 160), *u, 14, 33)
        if behind(q) <= 0.3:
            return p
        for far in range(6, 110, 6):
            for k in range(14):
                a = k * math.tau / 14 + far
                u = find((p[0] + math.cos(a) * far, p[1] + math.sin(a) * far * 0.8))
                if math.dist(u, p[:2]) < far + 12 and behind(u) < 0.06:
                    moved.append(f"{who['sheet'].split('/')[-1][:-4]} into view from {tuple(int(v) for v in p[:2])}, {math.dist(u, p[:2]):.0f} px")
                    return [*u, *p[2:]]
        return p
    for c in extra['people']:
        if 'pos' in c:
            c['pos'] = in_view(c['pos'], c, at)
        if 'stops' in c:
            c['stops'] = [in_view(s, c, paths.at) for s in c['stops']]
        if 'pos' in c:
            c['pos'] = at(c['pos'], c['sheet'].split('/')[-1])
            if 'stops' not in c:
                c['pos'] = alone(c['pos'], c, at)
        if 'stops' in c:                                 # his round: from stop to stop and back to the first, by the streets
            planned = c.pop('stops')
            stops = [(*alone(paths.at(s), c, paths.at), *s[2:]) for s in planned]
            for s, q in zip(planned, stops):
                if math.dist(s[:2], q[:2]) > 14:
                    moved.append(f"{c['sheet'].split('/')[-1][:-4]} {s[:2]} {math.dist(s[:2], q[:2]):.0f} px")
            c['way'] = []
            for a, b in zip(stops, stops[1:] + stops[:1]):
                c['way'] += [[a[0], a[1], a[2] if len(a) > 2 else 2500, a[3] if len(a) > 3 else 'down'], *[[x, y, 0] for x, y in paths.find(a[:2], b[:2])[1:-1]]]
            c['pos'] = list(stops[0][:2])
    if paths.none:
        raise SystemExit('\n'.join(paths.none))
    hid = []                                             # whoever stands anywhere is seen there ("The NPC here is blocked by the view, move him elsewhere")
    for c in extra['people']:
        for x, y, *_ in [c['pos']] + [q for q in c.get('way', []) if q[2] > 0]:
            no = Land.hidden(land.standing(x, y + 90, 190, 160), x, y, 14, 33)
            if no > 0.3:
                hid.append(f"{c['sheet'].split('/')[-1][:-4]} at {x}, {y}: {no:.0%} behind something")
    if hid:
        raise SystemExit('nobody sees them where they stand:\n  ' + '\n  '.join(hid))
    from_land = ndimage.distance_transform_edt(land.water & ~land.face & ~land.free_way)
    for c in extra.get('beasts', []):
        if not c.get('swims'):
            c['at'] = at(c['at'])
            continue
        x, y = c['at']                                   # a duck stays on the water, all the way round
        y0, x0 = max(0, y - 90), max(0, x - 90)
        d = from_land[y0:y + 90, x0:x + 90]
        Y, X = np.mgrid[y0:y0 + d.shape[0], x0:x0 + d.shape[1]]
        i = np.unravel_index(np.argmax(np.minimum(d, c['r'] + 14) - 0.2 * np.hypot(X - x, Y - y)), d.shape)
        c['at'], c['r'] = [int(X[i]), int(Y[i])], int(min(c['r'], d[i] - 14))
        if c['r'] < 4:
            raise SystemExit(f'no water for a duck at {x}, {y}')
    for c in extra['lairs']:
        c['at'] = at(c['at'], c['boss'])
    both = free.copy()                                   # by a post there is room for whoever travels to it (RegionMap sets him down 26 px below)
    both[:-26] &= free[26:]
    near = ndimage.distance_transform_edt(~both, return_distances=False, return_indices=True)
    extra['posts'] = [seen(p, 18, 34, 'a post') for p in extra['posts']]
    near = ndimage.distance_transform_edt(~free, return_distances=False, return_indices=True)
    extra['spawns'] = {k: at(p, k) for k, p in extra['spawns'].items()}
    return moved


def on_foot(stop):
    """Where Lio's feet can be: they are 12 px broad and 6 deep."""
    return ndimage.maximum_filter(stop, (7, 13)) == 0


def pockets(land, stop, start, least=2600):
    """The land that one sees and can't get to, where it is bigger than `least` px^2: each piece of it with its number, and how big they are. What lies behind houses nobody sees."""
    lab, n = ndimage.label(on_foot(stop))
    lab[lab == lab[start[1], start[0]]] = 0
    for p in land.props:
        if p['what'] == 'house':
            (x, y), a = p['pos'], np.asarray(p['im'])[..., 3] > 0
            x0, y0, x1, y1 = max(0, x), max(0, y), min(land.w, x + a.shape[1]), min(land.h, y + a.shape[0])
            lab[y0:y1, x0:x1][a[y0 - y:y1 - y, x0 - x:x1 - x]] = 0
    size = np.bincount(lab.ravel(), minlength=n + 1)
    size[0] = 0
    return lab, {int(i): int(size[i]) for i in np.nonzero(size > least)[0]}


def cut_off(land, stop, start):
    """Where such land is: [(how big, x, y)]."""
    lab, big = pockets(land, stop, start)
    return [(big[i], int(x), int(y)) for i, (y, x) in zip(big, ndimage.center_of_mass(lab > 0, lab, list(big)))] if big else []


def let_in(land, stop, start):
    """No hedge of trees and bushes shuts off open land: at its thinnest place they go, for as broad a gap as there is between two groups (the thinnest that doesn't lead over rock, water or a house). Gives what stops one then."""
    out = 0
    hard = (land.face | land.water | land.solid) & ~land.free_way
    woods = {id(q['feet']) for q in land.props if q['what'] in ('tree', 'bush') and q['feet']}
    for b in land.blocks:
        if id(b) not in woods:
            hard[max(0, b[1]):b[1] + b[3], max(0, b[0]):b[0] + b[2]] = True
    for _ in range(6):
        lab, big = pockets(land, stop, start)
        whole, _ = ndimage.label(on_foot(stop))
        far, (to_y, to_x) = ndimage.distance_transform_edt(whole != whole[start[1], start[0]], return_indices=True)
        gone = set()
        for k in big:
            ys, xs = np.nonzero(lab == k)
            i, by = None, far[ys, xs].argsort()
            for j in by[::max(1, len(by) // 4000)]:
                x0, y0, x1, y1 = xs[j], ys[j], to_x[ys[j], xs[j]], to_y[ys[j], xs[j]]
                t = np.linspace(0, 1, int(max(abs(x1 - x0), abs(y1 - y0))) + 2)
                if not hard[np.rint(y0 + (y1 - y0) * t).astype(int), np.rint(x0 + (x1 - x0) * t).astype(int)].any():
                    i = j
                    break
            if i is None:
                continue
            a = np.array((xs[i], ys[i]), float)
            way = np.array((to_x[ys[i], xs[i]], to_y[ys[i], xs[i]]), float) - a
            for n, q in enumerate(land.props):
                if q['what'] in ('tree', 'bush') and q['feet']:
                    x, y, w, h = q['feet']
                    c = np.array((x + w / 2, y + h / 2))
                    dx, dy = c - a - way * min(1, max(0, float((c - a) @ way) / max(1e-6, float(way @ way))))
                    if (dx / (GROVE[0] + w / 2)) ** 2 + (dy / (GROVE[1] + h / 2)) ** 2 < 1:
                        gone.add(n)
        if not gone:
            break
        for n in sorted(gone, reverse=True):
            foot = land.props[n]['feet']
            land.blocks[:] = [b for b in land.blocks if b is not foot]
            del land.props[n]
        out += len(gone)
        stop = land.stops()
    if out:
        print(f'  {out} trees and bushes taken out of hedges that shut off open land')
    return stop


def reach(land, stop, extra):
    """What nobody can walk to from where one comes in: a list, which should be empty."""
    stop = stop.copy()
    for c in extra['chests']:
        stop[c['pos'][1] - 6:c['pos'][1], c['pos'][0] - 9:c['pos'][0] + 9] = True
    lab, _ = ndimage.label(on_foot(stop))
    sx, sy = extra['spawns']['start']
    near = ndimage.distance_transform_edt(lab != lab[sy, sx])
    got = []

    def say(what, x, y, far):
        d = near[min(land.h - 1, max(0, int(y))), min(land.w - 1, max(0, int(x)))]
        if d > far:
            got.append(f'{what} at {int(x)}, {int(y)}: {d:.0f} px away from any way')
    for g in extra['grounds']:
        for (x, y), q in zip(g['spots'], g['doing']):
            say(f"{g['name']}, its {q['kind']}", x, y, 16)
    for l in extra['lairs']:
        say(l['boss'], *l['at'], 14)
    for x, base in getattr(land, 'homes', []):
        say('a front door', x, base + 14, 12)
    for c in extra['chests']:
        say('a chest', *c['pos'], 24)
    for p in extra['posts']:
        say('a post', *p, 24)
    for e in extra['exits']:
        say('the way to ' + e['to'], e['rect'][0] + e['rect'][2] / 2, e['rect'][1] + e['rect'][3] / 2, 24)
    return got


def bake(mid, name, land, sky, extra):
    """All of a map's files. `sky`: what the weather is like at each time of the day; `extra`: people, spawns, exits, what else its json holds."""
    longest = land.straight()
    print('  the longest straight edge of a hill: %d px, at %d, %d' % longest)
    if longest[0] > 26:
        raise SystemExit('a hill is cut off along a straight line')
    if land.nameless:                                                              # (whether it stops one is a matter of its type)
        raise SystemExit(f'{len(land.nameless)} things on the ground have no type: {land.nameless[:12]}')
    wrong = land.crowded()
    if wrong:
        raise SystemExit('houses stand wrong:\n  ' + '\n  '.join(wrong))
    import time
    t0 = time.time()
    say = lambda what: print(f'  {time.time() - t0:5.1f} s  {what}', flush=True)
    land.untangle()
    land.uncover()                                                                # (nothing hidden, nothing on a road)
    land.apart()                                                                  # (the last word: no two things in one another)
    from maps import ground as painter
    painter.edges(land)
    dry = [(x, q['base']) for q in land.props if q['what'] == 'coral' or q['what'] == 'shell' and q.get('wet') for x in [q['pos'][0] + q['im'].width // 2]
           if not (land.lagoon | land.sea)[q['base'] - 8:q['base'] - 2, x - q['im'].width // 4:x + q['im'].width // 4].all()]
    if dry:                                                                        # ("Coral does not grow on grass, have some basic knowledge please", the user, 2027-01-02)
        raise SystemExit(f'coral grows in the sea, not on land: {dry}')
    say('the edges')
    from maps import world                                                         # (the rule of the roads: maps/world.py)
    wrong = world.check(mid, land, extra['spawns']['village'])
    if wrong:
        raise SystemExit('the borders are wrong:\n  ' + '\n  '.join(wrong))
    stop = let_in(land, land.stops(), extra['spawns']['start'])            # first, for a plan that nobody can walk in need not be painted
    say('what stops one')
    moved = settle(land, stop, extra)
    say('who lives there, and the ways they take')
    lost = reach(land, stop, extra)
    if lost:
        raise SystemExit('cannot be reached on foot:\n  ' + '\n  '.join(lost))
    lost = cut_off(land, stop, extra['spawns']['start'])
    if lost:
        raise SystemExit('open land that nobody can get to: ' + ', '.join('%d px2 round %d, %d' % q for q in lost))
    say('everything can be reached')
    thin = functools.lru_cache(None)(lambda i, solid: slim(first_[i], solid))
    first_ = {id(q['im']): q['im'] for q in land.props}
    for q in land.props:
        by_hand = q['what'] == 'gate' or q['what'] == 'pier' and not q.get('wet')        # (the great gate and the walls of a bridge stop one, though their feet were laid by hand)
        q['im'] = thin(id(q['im']), q['what'] in HITBOX and bool(q['feet'] or by_hand))
    # the layers don't depend on each other: each is drawn and cut by a process of its own, which has all of the land as it is now
    def in_summer():
        g = land.paint()
        small(land, g, mid)
        return few(g)

    jobs = {'ground': in_summer, 'snow': lambda: few(land.paint(True)), 'shade-day': lambda: land.shade(0.20), 'shade-afternoon': lambda: land.shade(0.38),
            'lit': land.lit, 'wet': land.wet, 'water': land.water_map}
    mp = multiprocessing.get_context('fork')
    done = mp.Queue()

    def work(names):
        for n in names:
            done.put((n, cut(jobs[n](), mid, n)))

    hands = [mp.Process(target=work, args=(names,)) for names in (['snow'], ['ground'], ['shade-day', 'water'], ['shade-afternoon'], ['lit', 'wet'])]
    for p in hands:
        p.start()
    kinds, ims, first = {}, [], {}                        # the same picture is packed once
    for q in land.props:
        if id(q['im']) not in kinds:
            key = q['im'].tobytes(), q['im'].size
            if key not in first:
                first[key] = len(ims)
                ims.append(q['im'])
            kinds[id(q['im'])] = first[key]
        q['i'] = kinds[id(q['im'])]
    ims = [roomy(im) for im in ims]
    sheet, at = pack(ims)
    sheet.save(out('sprites', 'overworld', mid, 'props.png'))
    white = Image.new('RGBA', sheet.size)
    roofs = {q['i'] for q in land.props if q.get('roof')}
    for i, q in at.items():
        white.paste(land.snow_prop(ims[i], i + 1, i in roofs), (q[0], q[1]))
    white.save(out('sprites', 'overworld', mid, 'props-snow.png'))
    say('the things')
    got = {}
    while len(got) < len(jobs):
        try:
            n, pieces = done.get(timeout=5)
            got[n] = pieces
        except queue.Empty:
            if any(p.exitcode for p in hands):
                raise SystemExit('a layer failed: see above')
    layers = {n: got[n] for n in jobs}
    from maps import cascade, grass
    places, things, cut_ = [list(at[i]) for i in range(len(ims))], [], {}
    for q in land.props:
        if 'when' in q:
            continue
        i, (x, y), strips = q['i'], q['pos'], upright(q)
        for x0, x1, line in strips or ():
            if (i, x0, x1) not in cut_:
                cut_[i, x0, x1] = len(places)
                places.append([at[i][0] + x0, at[i][1], x1 - x0, at[i][3]])
            things.append([cut_[i, x0, x1], x + x0, y - HEAD, line, x, q['im'].width])                                  # (and where the whole of it is: Region.tall)
        if not strips:
            things.append([i, x, y - HEAD, q['base']])
    moving = []
    for q in land.moving:
        strips = None
        if q['kind'] in ('fountain', 'fountain-shell', 'bramble'):
            from maps import life, mosskit
            im = mosskit.bramble(1)[0] if q['kind'] == 'bramble' else life.still(q['kind'])[0]
            strips = upright({**q, 'what': 'boat'}, np.asarray(im)[..., 3] > 0, [0, 0, 142 if q['kind'] == 'bramble' else 75, 0])
        moving += [{**q, 'base': line, 'cut': [x0, x1 - x0]} for x0, x1, line in strips] if strips else [q]
    falls = []
    for i, q in enumerate(land.falls):
        cascade.sheet(q['ims']).save(out('sprites', 'overworld', mid, f'fall-{i}.png'), optimize=True)
        falls.append({'sheet': f'overworld/{mid}/fall-{i}.png', 'pos': q['pos'], 'base': q['base'], 'size': list(q['ims'][0].size), 'frames': len(q['ims']), 'cols': cascade.COLS, 'ms': cascade.MS})
    for p in hands:
        p.join()
    say('snow, shadows, lamps and water')
    d = {'id': mid, 'name': name, 'size': [land.w, land.h], 'piece': list(PIECE), 'layers': layers, 'props_sheet': f'overworld/{mid}/props.png',
         'props_snow': f'overworld/{mid}/props-snow.png', 'water_colours': land.WATER,
         'kinds': places,                                   # each picture's place on the sheet, and the strips of those that are cut (`upright`)
         'whole': len(ims),                                 # so many of them are whole things; the strips of them come after
         'things': sorted(things, key=lambda q: q[3]),
         'sways': sorted({q['i'] for q in land.props if q['what'] in SWAYS and not q['feet']}),         # which of them give way to whoever walks in them
         'doors': [{'thing': [q['i'], q['pos'][0], q['pos'][1] - HEAD, q['base']], 'when': q['when'], 'block': b} for q, b in land.doors],
         'moving': sorted(moving, key=lambda q: q['base']), 'walls': rings(stop), 'falls': falls, 'lamps': land.lamps, 'small': f'overworld/{mid}/small.png',
         'sky': {**sky, 'times': TIMES, 'weathers': WEATHERS},
         'source': 'CraftPix packs, laid out for this map; licence: use in the game, no raw files'}
    d['tall'] = grass.lay(land, [g['at'] for g in extra['grounds'] + extra['lairs']])
    shallow = land.lagoon.copy()                                 # where one goes through water: rings round everybody's feet (a bit for each 8 x 8 px)
    for of in CLEAR:
        if of in land.liquids:
            shallow |= land.liquids[of]
    if shallow.any():
        bits = shallow[4::8, 4::8]
        d['wade'] = {'cell': 8, 'cols': bits.shape[1], 'rows': bits.shape[0], 'data': base64.b64encode(zlib.compress(np.packbits(bits).tobytes(), 9)).decode()}
    d.update(extra)
    with open(out('sprites', 'overworld', f'{mid}.json'), 'w') as f:
        f.write('{\n' + ',\n'.join(f'{json.dumps(k)}: {json.dumps(v, separators=(",", ":"))}' for k, v in d.items()) + '\n}\n')
    say(f'{len(land.props)} things of {len(ims)} kinds on a sheet of {sheet.size}, {len(d["walls"])} outlines of {sum(map(len, d["walls"])) // 2} corners')
    say('moved to where one can stand: ' + (', '.join(moved) or 'nothing'))
