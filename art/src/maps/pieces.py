"""Things that several maps use, cut from the packs or put together out of their pieces: gates, bridges, lamps, a tower, and the stone that Aldric stands on (maps/aldric.py)."""
import math

import numpy as np
from PIL import Image

from maps.kit import alone, RED, lum, ramped, rgb, tiled, trim, vendor

HOME = lambda *box: alone(vendor('main-characters-home', 'PNG', 'exterior.png').crop(box))
GLASS = lambda *box: vendor('glassblowers-workshop', 'PNG', 'Exterior_house.png').crop(box)
CHAPEL = lambda *box: vendor('chapel', 'PNG', 'Exterior.png').crop(box)
STREET = lambda *box: vendor('chapel', 'PNG', 'Walls_street.png').crop(box)
BRIDGE = lambda *box: vendor('bridges', 'PNG_n_Tiled', 'Bridges.png').crop(box)
TREE = lambda n: vendor('trees', 'PNG', 'Assets_separately', 'Trees', n + '.png')
BUSH = lambda n: vendor('bushes', 'PNG', 'Assets', n + '.png')
ROCK = lambda n: vendor('rocks-and-stones', 'PNG', 'Objects_separately', n + '.png')

SLATE = ['#2c3450', '#3a4766', '#4c5f82', '#637ca0', '#86a2c0']                # roofs in other colours than the packs' red
MOSS = ['#26402e', '#35583a', '#477247', '#5f8f55', '#82ad68']
PLUM = ['#38243c', '#54324e', '#74445e', '#96606e', '#b98280']

# what is glass: the packs paint their panes in cold blue
PANES = lambda a: (a[..., 2].astype(int) > a[..., 0].astype(int) + 71) & (a[..., 2] > 120)
LAMP_GLASS = lambda a: np.isin(a[..., 0], (143, 115, 159)) & np.isin(a[..., 2], (208, 184, 220))                 # and of a street lamp
LAMP_ROOM = lambda a: np.isin(a[..., 0], (90, 115, 143)) & np.isin(a[..., 2], (156, 184, 208)) | (a[..., 0] > 240) & (a[..., 1] > 200)      # the glass of the Keeper's Tower


GREENS = lambda h, s, l: (h > 72) & (h < 178) & (s > 0.22)


def muted(im):
    """A pack's tree in the greens of our own."""
    from maps.flora import LEAF
    return ramped(im, LEAF, GREENS)


def bricks():
    """The sand-coloured paving, whole."""
    return STREET(192, 240, 240, 288)


def flags():
    return STREET(224, 128, 272, 176)


def leaves():
    """The tufts of the pack, cut out one by one."""
    from builders.overworld_assets import _components
    im = STREET(208, 176, 336, 240)
    got = []
    for x0, y0, x1, y1, px in _components(im, 5):
        a = np.array(im.crop((x0, y0, x1, y1)))
        got.append(a)
    return got


def _walls(*box):
    """The chapel yard's stones, without the weeds in their joints: some single green pixels that would be a dotted line on a high wall."""
    g = np.array(tiled('chapel', ['Floor', 'Grass_Walls']).crop(box))
    weeds = (g[..., 1] > g[..., 2]) & (g[..., 1] > g[..., 0].astype(int) + 12) & (g[..., 3] > 0)
    for y, x in zip(*np.nonzero(weeds)):
        g[y, x] = g[y, x - 1] if x else g[y - 1, x]
    return Image.fromarray(g, 'RGBA')


def _round(tex, wide, high, light=(1.10, 1.06, 0.98, 0.88, 0.76, 0.64)):
    """A texture wrapped round a pillar: narrower towards its edges, and darker there in hard steps."""
    t = np.array(tex.convert('RGBA'))
    a = np.zeros((high, wide, 4), np.uint8)
    for x in range(wide):
        u = (x + 0.5) / wide * 2 - 1
        col = int((math.asin(u) / math.pi + 0.5) * wide * 1.45) % t.shape[1]
        k = light[int(abs(u) * 5.99)]
        c = t[np.arange(high) % t.shape[0], col].astype(float)
        c[:, 0] *= k
        c[:, 1] *= k
        c[:, 2] *= k ** 0.8
        a[:, x] = np.clip(c, 0, 255)
        a[:, x, 3] = 255
    return Image.fromarray(a, 'RGBA').copy()


def _stones():
    return _walls(150, 34, 246, 58)


def keepers_tower():
    """The Keeper's Tower: round, of the wall's own stone, a gallery, and over it the lamp room with the Great Lantern."""
    W, H = 92, 190
    im = Image.new('RGBA', (W, H))
    dark, rim, pale = rgb('#1e2132'), rgb('#6f87a8'), rgb('#93abc6')
    def box(x0, y0, x1, y1, c):
        im.paste((*c, 255), (x0, y0, x1, y1))
    body = _round(_stones(), 58, 104)
    im.paste(body, (17, 78))
    foot = _round(_stones(), 66, 14)
    im.paste(foot, (13, 174))
    box(13, 173, 79, 174, rim)
    for x0, x1, y0, y1 in ((16, 17, 78, 174), (75, 76, 78, 174), (12, 13, 173, 188), (79, 80, 173, 188), (13, 79, 188, 189)):
        box(x0, y0, x1, y1, dark)
    # the gallery: a ring of stone that stands out, a rail round it
    ring = _round(_stones(), 78, 12)
    im.paste(ring, (7, 68))
    box(7, 67, 85, 69, pale)
    box(7, 79, 85, 80, dark)
    box(6, 67, 7, 80, dark)
    box(85, 67, 86, 80, dark)
    for x in range(12, 84, 8):                                                    # the corbels under it
        box(x, 80, x + 4, 83, rgb('#39445c'))
        box(x, 83, x + 3, 84, dark)
    # the lamp room: panes between bars of iron
    glass = [rgb(c) for c in ('#5a6c9c', '#7388b8', '#8fa6d0')]
    for x in range(24, 68):
        box(x, 42, x + 1, 67, glass[2] if x < 36 else glass[1] if x < 54 else glass[0])
    for x in (23, 33, 44, 47, 58, 68):
        box(x, 41, x + 1, 67, dark)
    box(23, 53, 69, 54, dark)
    box(20, 39, 72, 42, rim)
    box(20, 42, 72, 43, dark)
    for y in range(47, 64):                                                       # the lantern itself, as big as a man
        r = 5 if 50 < y < 61 else 3
        box(46 - r, y, 46 + r, y + 1, rgb('#ffd268') if r == 5 else rgb('#8a6434'))
    box(44, 52, 48, 59, rgb('#fff6cf'))
    for x in range(8, 85, 6):                                                     # the rail
        box(x, 58, x + 1, 67, rgb('#2f3a54'))
    box(7, 57, 85, 59, rgb('#4d607e'))
    box(7, 57, 85, 58, pale)
    # the roof: tiles of the houses', round, up to a point
    tiles = np.array(ramped(GLASS(300 - 0, 120, 340, 160), ['#4c1626', '#6e1c2c', '#8f2834', '#ac3a3e', '#c4574c']))
    for y in range(5, 41):
        half = int(1 + (y - 5) / 35 * 28 + (3 if y > 36 else 0))
        for x in range(46 - half, 46 + half):
            u = (x + 0.5 - 46) / half
            c = tiles[(y * 1) % tiles.shape[0], int((u * 0.5 + 0.5) * 38)][:3].astype(float)
            k = 1.18 if u < -0.35 else 1.02 if u < 0.15 else 0.84 if u < 0.6 else 0.66
            im.putpixel((x, y), (*[min(255, int(v * k)) for v in c], 255))
        im.putpixel((46 - half - 1, y), (*rgb('#3a1220'), 255))
        im.putpixel((46 + half, y), (*rgb('#3a1220'), 255))
    box(15, 41, 78, 42, rgb('#3a1220'))
    box(45, 0, 47, 6, rgb('#e8b84a'))
    box(44, 2, 48, 4, rgb('#ffe08a'))
    # a door, two windows, ivy
    gate = CHAPEL(176, 116, 209, 153)
    im.alpha_composite(gate.crop((2, 2, 31, 36)), (32, 154))
    for wx, wy in ((43, 98), (30, 126), (56, 126)):
        box(wx - 1, wy - 2, wx + 6, wy + 11, dark)
        box(wx, wy, wx + 5, wy + 10, glass[1])
        box(wx, wy, wx + 2, wy + 10, glass[2])
        box(wx, wy + 4, wx + 5, wy + 5, dark)
        box(wx - 2, wy + 11, wx + 7, wy + 12, pale)
    return im


def great_gate(shut=True):
    """The great gate of Wickhaven, from outside: a round tower on either side, and over the road, as wide as a cart and its horses, an arch with the gatekeepers' room on it. At night two
    leaves of oak with iron bands (by day one sees through). In the right one is the small window where Sal of the merfolk has been selling shells for bread, ten years long."""
    from maps import houses as Q
    G, M = Q.GROUND, Q.MID
    h = Q.House(3).wall(-60, 60, 0, 72, 'stone', plinth=False)
    y, x = h.Y, h.X
    u, foot, spring, half = (x + 0.5 - M), G, G - 30, 46                           # the opening: straight for 30, then a round vault, 62 high
    def arch(grow):
        return (abs(u) < half + grow) & (y < foot) & ((y >= spring) | (u ** 2 / (half + grow) ** 2 + (y - spring) ** 2 / (32 + grow) ** 2 < 1))
    ring = arch(8) & ~arch(0)
    stone = np.where(y >= spring, (foot - y) // 8, np.floor(np.arctan2(spring - y, u) * 9.6)).astype(int)
    h._lay(ring, '#8ea6c2')
    h._lay(ring & (stone % 2 == 0), '#a9bed4')
    joint = ring & ((np.roll(stone, 1, 0) != stone) | (np.roll(stone, 1, 1) != stone) & (y < spring))
    h._lay(joint, '#54698a')
    h._lay(arch(9) & ~arch(8), '#39445c')
    h.wall(-63, 63, -72, 24, 'cream', True, plinth=False).long_roof(-60, 60, 94, 36, Q.TEAL, hip=10)
    h.chimney(-34, 94 + 30, 'stack', fire=False).windows([-42, -20, 20, 42], 76, 'win').dormer(0, 98, Q.TEAL)
    im = shield()
    h.pic(im, M - im.width // 2, G - 92, 2)
    hole = arch(0)
    under = hole & ~np.roll(hole, 5, 0)                                             # the thickness of the vault, over the way
    if shut:
        wood = [rgb(c) for c in ('#3e2620', '#5c3a2a', '#754c34', '#8f6242', '#a87850')]
        plank = (x - M + 46) % 8
        for m, c in ((hole, wood[2]), (hole & (plank == 0), wood[0]), (hole & (plank == 1), wood[3]), (hole & ((x * 13 + y * 7) % 41 == 0), wood[1]), (hole & (abs(u) < 1), wood[0])):
            h._lay(m, '#%02x%02x%02x' % c)
        for b in (-14, -46):                                                        # iron
            band = hole & (y >= G + b) & (y < G + b + 4)
            h._lay(band, '#39445c')
            h._lay(band & (y == G + b), '#6f87a8')
            h._lay(band & (x % 8 == 4) & (y == G + b + 1), '#b9cbe0')
        h._box(M - 4, G - 30, M - 2, G - 26, '#e8b84a')
        h._box(M + 2, G - 30, M + 4, G - 26, '#e8b84a')
        h._box(M + 12, G - 40, M + 32, G - 25, '#1e2132')                             # Sal's window, its shutter down: a shelf
        h._box(M + 13, G - 39, M + 31, G - 27, '#7388b8')
        h._box(M + 13, G - 39, M + 31, G - 37, '#8fa6d0')
        h._box(M + 21, G - 39, M + 23, G - 27, '#1e2132')
        h._box(M + 10, G - 27, M + 34, G - 24, '#a87850')
        h._box(M + 10, G - 24, M + 34, G - 23, '#3e2620')
        h._lay(under, '#262b40')
    else:
        h.a[hole] = 0
        h._lay(under, '#39445c')
        h._lay(hole & ~np.roll(hole, 2, 0), '#262b40')
    for side in (-78, 78):
        t = Q.House(5 + (side > 0)).round_wall(side, 54, 104, 'stone')
        for wide, high, up in ((62, 9, 0), (60, 9, 90)):                            # rings of pale stone: its foot, and under the roof
            r = Q.House(7).round_wall(side, wide, high, 'stone')
            on = r.a[..., 3] > 0
            lit = r.a[..., :3] * 1.25 + 34
            lit[on & ~np.roll(on, 2, 0)] = rgb('#b9cbe0')
            t.a[:G + 6 - up][on[up:G + 6]] = np.dstack([lit, np.full((*on.shape, 1), 255)])[up:G + 6][on[up:G + 6]]
        t.windows([side], 66, 'arch').cone(side, 56, 98, 58, Q.TEAL)
        h.over(t, 6)
    return h.done()['im']


def shield():
    """The arms of Wickhaven: a lantern on blue."""
    rows = ['ooooooooooooo', 'obbbbbybbbbbo', 'obbbbyyybbbbo', 'obbbyyyyybbbo', 'obbbygGgybbbo', 'obbbygGgybbbo', 'obbbygggybbbo', 'obbbyyyyybbbo', 'obbbbyyybbbbo', '.obbbbbbbbbo.', '..obbbbbbbo..', '...obbbbbo...', '....ooooo....']
    c = {'o': '#26304c', 'b': '#46609a', 'y': '#d9a441', 'g': '#ffe08a', 'G': '#fff6cf'}
    im = Image.new('RGBA', (13, 13))
    for y, row in enumerate(rows):
        for x, q in enumerate(row):
            if q != '.':
                im.putpixel((x, y), (*rgb(c[q]), 255))
    return im


def lamp_post():
    """A street lamp: the pack's iron post, a lantern on it."""
    im = Image.new('RGBA', (13, 46))
    im.alpha_composite(CHAPEL(90, 164, 95, 192), (4, 16))
    px = im.load()
    dark, iron, pale = (*rgb('#1e2132'), 255), (*rgb('#4d607e'), 255), (*rgb('#8fa9c4'), 255)
    rows = {0: (6, 6), 1: (5, 7), 2: (4, 8), 3: (3, 9), 4: (2, 10), 14: (3, 9), 15: (4, 8), 16: (5, 7)}
    for y, (a, b) in rows.items():
        for x in range(a, b + 1):
            px[x, y] = dark if x in (a, b) or y in (0, 16) else pale if x == a + 1 else iron
    for y in range(5, 14):
        for x in range(3, 10):
            px[x, y] = dark if x in (3, 9) else (*rgb('#8fa6d0' if x < 6 else '#7388b8'), 255)
    for y in range(8, 13):
        px[6, y] = (*rgb('#9fb4dc'), 255)
    return im


def drum(wide, high, deep, top, seed=0):
    """A round block of the town's stone, seen from a little above: its top is an ellipse `deep` high, its side goes `high` down. `top`: (its light rim, its face, the joints)."""
    u = (np.arange(wide) + 0.5) / wide * 2 - 1
    bow = np.sqrt(1 - u * u) * deep / 2
    y, x = np.mgrid[0:deep + high, 0:wide]
    lid = abs(y + 0.5 - deep / 2) < bow
    side = ~lid & (y + 0.5 >= deep / 2) & (y + 0.5 < deep / 2 + bow + high)
    a = np.zeros((deep + high, wide, 4), np.uint8)
    t = np.array(_stones().convert('RGB')).astype(float)
    col = (np.arcsin(u) * wide * 0.72 + 200 + seed * 17).astype(int) % t.shape[1]
    row = np.clip(np.floor(y + 0.5 - deep / 2 - bow), 0, None).astype(int) % t.shape[0]
    shade = np.array([1.12, 1.06, 0.98, 0.90, 0.80, 0.70])[(abs(u) * 5.99).astype(int)]
    c = t[row, col[x]] * shade[x][..., None] ** np.array([1, 1, 0.85])
    a[side, :3] = np.clip(c, 0, 255)[side]
    rim, face, joint = (rgb(q) for q in top)
    a[lid, :3] = face
    inner = abs(y + 0.5 - deep / 2) < bow - 2
    a[lid & ~inner, :3] = rim
    ray = np.floor((np.arctan2((y - deep / 2) * wide / deep, x - wide / 2) / np.pi + 1) * 8 + 0.5)                     # the joints run to its middle
    a[inner & (np.roll(ray, 1, 1) != ray), :3] = joint
    edge = side & (np.floor(y + 0.5 - deep / 2 - bow) < 2)                                                          # the light on its edge
    a[edge, :3] = rim
    a[lid | side, 3] = 255
    return Image.fromarray(a, 'RGBA')


def monument():
    """Aldric on his stone: two round steps, a drum with his plate on it, and he (maps/aldric.py)."""
    from maps import aldric
    pale, dim = ('#c3d0de', '#a3b5c9', '#8499b2'), ('#a9bacd', '#8ea3bb', '#738aa5')
    him = aldric.figure()
    W, H = 128, him.height + 52
    im, foot = Image.new('RGBA', (W, H)), H - 2
    for wide, high, deep, up, top in ((118, 6, 40, 0, dim), (92, 6, 30, 6, dim), (66, 22, 22, 12, pale), (72, 5, 24, 32, pale)):          # step, step, drum, the slab he stands on
        d = drum(wide, high, deep, top, up)
        im.alpha_composite(d, ((W - wide) // 2, foot - up - high - deep + (40 - deep) // -2 - 0))
    plate = Image.new('RGBA', (32, 11), (*rgb('#46302d'), 255))                      # his name, and what they wrote under it
    plate.paste((*rgb('#a87845'), 255), (1, 1, 31, 10))
    plate.paste((*rgb('#865b39'), 255), (2, 2, 31, 10))
    for y, row in ((3, '.xxx.xx.xxxx.xxx.xx.xxx.xxx'), (6, '...xx.xxx.xx.xxxx.xx.xxx...')):
        for x, c in enumerate(row):
            if c == 'x':
                plate.putpixel((3 + x, y), (*rgb('#ead09a'), 255))
                plate.putpixel((3 + x, y + 1), (*rgb('#46302d'), 255))
    im.alpha_composite(plate, (W // 2 - 16, foot - 40 + 11 - 6))
    a = np.array(im)                                                                 # one dark line round all of the stone
    on = a[..., 3] > 0
    out = np.zeros_like(on)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        out |= np.roll(on, (dy, dx), (0, 1))
    a[out & ~on] = (*rgb('#2b2f45'), 255)
    im = Image.fromarray(a, 'RGBA')
    im.alpha_composite(him, (W // 2 - aldric.CX - 2, foot - 58 - aldric.GY + 8))
    return im

def bridge(deck, wide=25):
    """The pale bridge with the slate rail, its deck so long (32 n + 10: a post every 32) and at least so wide: (far rail and deck, near rail, how wide it is). The pack's is 25 wide;
    its courses are laid again."""
    whole, rail = BRIDGE(64, 482, 208, 527), BRIDGE(64, 458, 208, 475)
    more = 8 * math.ceil(max(0, wide - 25) / 8)

    def fit(im):
        n = Image.new('RGBA', (deck, im.height))
        for x in range(0, deck, 32):
            n.paste(im.crop((36, 0, 68, im.height)), (16 + x, 0))
        n.paste(im.crop((0, 0, 16, im.height)), (0, 0))
        n.paste(im.crop((128, 0, 144, im.height)), (deck - 16, 0))
        return n
    one = fit(whole)
    deep = Image.new('RGBA', (deck, one.height + more))
    deep.paste(one.crop((0, 0, deck, 23)), (0, 0))
    deep.paste(one.crop((0, 23, deck, one.height)), (0, 23 + more))
    two = one.crop((16, 15, 16 + 64, 23))                                        # two courses, twice the pattern
    for i in range(more // 8):                                                   # each pair a little further on than the last
        deep.paste(one.crop((0, 15, deck, 23)), (0, 23 + i * 8))
        for x in range(16, deck - 16, 32):
            by = (i * 11 + 5) % 32
            deep.paste(two.crop((by, 0, by + min(32, deck - 16 - x), 8)), (x, 23 + i * 8))
    return deep, fit(rail), 25 + more


def pier():
    """A pier of the town's stone with a lantern on it: where a road comes into the town."""
    im = Image.new('RGBA', (24, 60))
    dark, rim, pale = (*rgb('#1e2132'), 255), (*rgb('#8ea6c2'), 255), (*rgb('#b9cbe0'), 255)

    def block(x0, y0, x1, y1, tex=None):
        im.paste(dark, (x0 - 1, y0 - 1, x1 + 1, y1 + 1))
        im.paste(tex.crop((0, 0, x1 - x0, y1 - y0)) if tex else rim, (x0, y0, x1, y1))
    block(4, 30, 20, 56, _stones())
    block(2, 53, 22, 59)
    im.paste(pale, (2, 53, 22, 54))
    block(2, 24, 22, 30)
    im.paste(pale, (2, 24, 22, 26))
    rows = ['......oo......', '.....oioo.....', '....oiiiio....', '...oiiiiiio...', '..opppppppioo.', '.oooooooooooo.', '..oglogGogLo..', '..oglogGogLo..', '..oglogGogLo..', '..oglogGogLo..', '..oglogGogLo..', '..oglogGogLo..', '..oooooooooo..',
            '.oppiiiiiiiio.']
    ink = {'o': '#1e2132', 'i': '#4d607e', 'p': '#8fa9c4', 'g': '#8fa6d0', 'l': '#7388b8', 'G': '#9fb4dc', 'L': '#7388b8'}
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != '.':
                im.putpixel((5 + x, 10 + y), (*rgb(ink[c]), 255))
    return trim(im)


def guild():
    """The guild hall of the pack without its sign: an inn, a school."""
    return trim(tiled('guild-hall', ['House', 'Roof']))


def town_hall():
    """The guild hall of the pack, with another sign: TOWN HALL."""
    im = tiled('guild-hall', ['House', 'Flags', 'Roof', 'Sign'])
    a = np.array(im)
    x0, y0 = 39, 80
    sign = a[y0 - 1:y0 + 9, x0 - 1:x0 + 24]
    ink = (lum(sign) < 62) & (sign[..., 2] > sign[..., 0])
    colour = np.median(sign[ink], axis=0)
    for row, m in zip(sign, ink):                                                 # the old letters go, the board stays
        row[m] = np.median(row[~m], axis=0) if (~m).any() else np.median(sign[~ink], axis=0)
    letters = {'T': ['#####', '  #  ', '  #  ', '  #  ', '  #  ', '  #  ', '  #  '], 'O': [' ### ', '#   #', '#   #', '#   #', '#   #', '#   #', ' ### '],
               'W': ['#   #', '#   #', '#   #', '# # #', '# # #', '## ##', '#   #'], 'N': ['#   #', '##  #', '##  #', '# # #', '#  ##', '#  ##', '#   #']}
    top = int(np.nonzero(ink.any(1))[0][0]) + y0 - 1
    for i, c in enumerate('TOWN'):
        for y, line in enumerate(letters[c]):
            for x, p in enumerate(line):
                if p == '#':
                    a[top + y, x0 + i * 6 + x] = colour
    return Image.fromarray(a, 'RGBA').copy()


def stall(ramp):
    """A market stall: the awning on two posts, a table with wares under it."""
    im = Image.new('RGBA', (54, 60))
    aw = GLASS(267, 15, 316, 77)
    im.alpha_composite(aw.transpose(Image.FLIP_LEFT_RIGHT).crop((0, 30, 8, 62)), (3, 28))
    crate = GLASS(338, 13, 379, 55)
    im.alpha_composite(crate, (6, 17))
    im.alpha_composite(ramped(aw, ramp, lambda h, s, l: l > 120), (4, 0))
    return im
