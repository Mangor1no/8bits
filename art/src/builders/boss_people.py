"""The bosses who are people, from the LPC generator's layers (lpc_assets), in 8 directions.

A figure is LPC items composed as the generator does, each item on its own ramp (the Shade Sentinel's steel round a
body of shadow, the Hollow Keeper's black plate with frosted gauntlets, Elise's red scarf kept red), scaled (1.0 is the
LPC figure's own size, half again Lio's height: the bosses), with the ember eyes, and, for some, things LPC has not got
drawn on (the Ice Warden's message tube, Pip's toy guard, the Herald's horn, the Siren's rock and white flag).

A group boss (the Vanguard, the Shadows of Despair, the Hollow Vanguard) is several figures standing where they stand
on screen, each turned to the boss's direction (the Shadows of Despair keep their backs to Lio).

Each boss is a function frames() -> ({anim: {dir: [images]}}, (W, H, ox, oy)): every image on one canvas, the boss's
feet at (ox, oy). PEOPLE[boss] = (frames, [(anim, frames, ms)]); boss_assets packs them.
"""
import math
import os

from PIL import Image

from lib.sculpt import ell, box, cyl, limb, disc, ramp, render
from . import lpc_assets as L
from . import shadow_common as cp
from .boss_models import still, armour_heap, STONE, PAGE
from .creatures import DIR8, FACING

PEOPLE = {}

# ---- ramps
SHADE = cp.SHADE
EMBER = cp.EMBER


# ---- a figure
_ramp_cache = {}


def _rich(rp, n=8):
    """A ramp stretched to n tones (in-between colours), so an LPC layer keeps its shading when it is recoloured
    instead of collapsing into a few flat tones."""
    if len(rp) >= n or len(rp) < 2:
        return rp
    res = []
    for i in range(n):
        t = i / (n - 1) * (len(rp) - 1)
        a = min(len(rp) - 2, int(t))
        f = t - a
        res.append(tuple(int(round(rp[a][k] * (1 - f) + rp[a + 1][k] * f)) for k in range(3)))
    return res


# the materials of the shadow people: steel and cloth and skin each on its own ramp (not all one purple)


def _colours(layer):
    """Every colour a layer's sheets use (for its ramp)."""
    import os
    base = os.path.join(L.SHEETS, layer.path)
    files = []
    if os.path.isdir(base):
        for root, _, fs in os.walk(base):
            files += [os.path.join(root, f) for f in fs if f.endswith('.png')]
    elif os.path.isfile(base + '.png'):
        files = [base + '.png']
    cols = set()
    for f in files:
        im = L._open(f)
        cs = im.getcolors(1 << 16) or []
        cols |= {c[:3] for _, c in cs if c[3]}
    return cols


class _Ramp(dict):
    """A colour -> ramp map; a colour it has not seen takes the nearest one's (by brightness)."""
    def __missing__(self, c):
        k = min(self, key=lambda q: abs(cp.lum(q) - cp.lum(c)))
        self[c] = self[k]
        return self[k]


def figure(spec, anims):
    """spec: items, body, scale, shade (the ramp for everything not in `parts`), parts {item prefix: ramp, or None to
    keep its own colours}, eyes, float, paint(anim, dir, i, image) to draw on (at LPC size, before scaling).
    anims {name: (LPC animation, frame list or None)}. Returns {anim: {dir: [images]}} on the LPC canvas, scaled."""
    layers = L._layers(spec['items'], spec.get('body', 'male'))
    for l in layers:
        l.colour = spec.get('colours', {}).get(l.credit)
        l.hold = spec.get('hold', False)
    parts = spec.get('parts', {})
    group = lambda l: next((p for p in parts if (l.credit or '').startswith(p)), None)
    ramps = {}
    for g in set(map(group, layers)):
        rp = parts[g] if g else spec.get('shade')
        if rp is None:
            continue
        cols = set()
        for l in layers:
            if group(l) == g:
                cols |= _colours(l)
        ramps[g] = _Ramp(cp.ramp_of(cols, _rich(rp)))

    def fx(layer, fr, d, i):
        g = group(layer)
        if g in ramps:
            fr = L._shade(fr, ramps[g])
        if spec.get('post'):                         # cracks, holes, a split helmet (the Hollow Keeper's stages)
            fr = spec['post'](layer, fr, d, i)
        return fr

    k = spec.get('scale', 1.0)
    res = {}
    feet = None
    for name, (anim, idx) in anims.items():
        seq = L._seq(anim, idx)
        by = L._eight(layers, seq, fx)
        eyes = L.Layer('eyes/human/child', 999, head=True) if spec.get('body') == 'child' else L.EYES
        masks = L._eight([eyes], seq) if spec.get('eyes', True) else None
        res[name] = {}
        for d, fs in by.items():
            out = []
            for i, f in enumerate(fs):
                if spec.get('paint'):
                    spec['paint'](name, d, i, f)
                im = redraw(f, k) if k > 1 else L.shrink(f, k) if k != 1 else f
                if feet is None:
                    feet = im.getbbox()[3]
                if masks:
                    px = im.load()
                    for x, y in L._pupils(masks[d][i], f):        # each pupil as large as the figure is scaled
                        for X in range(int(x * k), max(int(x * k) + 1, int((x + 1) * k))):
                            px[X, int(y * k)] = (*EMBER, 255)
                if spec.get('float'):
                    im = L._float(im, i, len(fs), feet, k)
                out.append(im)
            res[name][d] = out
    return res, feet


def redraw(im, k=1.5):
    """LPC art redrawn larger, crisp: Scale3x (edges and diagonals kept sharp, no new colours), then every 2 x 2 block
    takes its most common colour (ties: the darker, so outlines hold): 1.5x. k=3 stops after Scale3x."""
    import numpy as np
    a = np.asarray(im.convert('RGBA'), dtype=np.uint8)
    v = a.view(np.uint32)[..., 0]
    v = np.where(a[..., 3] == 0, 0, v)                # every clear pixel the same
    p = np.pad(v, 1, mode='edge')
    A, B, C = p[:-2, :-2], p[:-2, 1:-1], p[:-2, 2:]
    D, E, F = p[1:-1, :-2], p[1:-1, 1:-1], p[1:-1, 2:]
    G, H, I = p[2:, :-2], p[2:, 1:-1], p[2:, 2:]
    db, bf, dh, hf = (D == B) & (D != H) & (B != F), (B == F) & (B != D) & (F != H), (D == H) & (D != B) & (H != F), (H == F) & (D != H) & (B != F)
    out = [[np.where(db, D, E), np.where(db & (E != C) | bf & (E != A), B, E), np.where(bf, F, E)],
           [np.where(db & (E != G) | dh & (E != A), D, E), E, np.where(bf & (E != I) | hf & (E != C), F, E)],
           [np.where(dh, D, E), np.where(dh & (E != I) | hf & (E != G), H, E), np.where(hf, F, E)]]
    h, w = v.shape
    big = np.zeros((h * 3, w * 3), np.uint32)
    for y in range(3):
        for x in range(3):
            big[y::3, x::3] = out[y][x]
    if k != 3:
        blocks = np.stack([big[0::2, 0::2], big[0::2, 1::2], big[1::2, 0::2], big[1::2, 1::2]], -1)
        cnt = (blocks[..., :, None] == blocks[..., None, :]).sum(-1)
        rgba = blocks.view(np.uint8).reshape(*blocks.shape, 4).astype(np.float64)
        lum = np.where(rgba[..., 3] == 0, 1e6, rgba[..., 0] * 0.3 + rgba[..., 1] * 0.59 + rgba[..., 2] * 0.11)
        pick = np.argmax(cnt * 1e7 - lum, -1)
        big = np.take_along_axis(blocks, pick[..., None], -1)[..., 0]
    return Image.fromarray(np.ascontiguousarray(big).view(np.uint8).reshape(*big.shape, 4).copy(), 'RGBA').copy()


def aura(im, col, r=2, seed=0):
    """Darkness wrapped round a figure: its outline grown by up to r px, ragged."""
    src = im.load()
    W, H = im.size
    out = Image.new('RGBA', im.size)
    op = out.load()
    for y in range(H):
        for x in range(W):
            if src[x, y][3]:
                continue
            for rr in range(1, r + 1):
                if any(0 <= x + dx < W and 0 <= y + dy < H and src[x + dx, y + dy][3]
                       for dx, dy in ((rr, 0), (-rr, 0), (0, rr), (0, -rr))):
                    if rr == 1 or L._hash(x, y + seed) < 0.55:
                        op[x, y] = (*col, 255)
                    break
    out.alpha_composite(im)
    return out


def prop(model, facing, scale=1.0, size=(48, 48), origin=(24, 36)):
    return render(model, facing, size, origin, scale)


def place(dst, src, x, y):
    dst.alpha_composite(src, (int(x), int(y)))


# where a figure's hands are, roughly, on the LPC 192 canvas (the figure's feet at (96, 118)), per direction
def hand(d, side=1):
    f = math.radians(FACING[d])
    rx, ry = -math.sin(f), math.cos(f)                # its right on screen
    return 96 + side * rx * 9 + math.cos(f) * 3, 104 + side * ry * 3 * 0.5


# ---- single figures
def _seqs(attack=None, n_idle=(0, 0, 1, 1), walk=True):
    a = {'idle': ('idle', list(n_idle))}
    if walk:
        a['walk'] = ('walk', list(range(1, 9)))
    if attack:
        a.update(attack)
    return a


# the Shade Sentinel is drawn in boss_rig.py (redrawn 2026-12-19: rusted hollow armour, the journal in its cracked chest)


# the Mirror Knight is drawn in boss_rig.py (redrawn 2026-12-19: Lio in the statue's mirror-gold armour)


# Shadowed Pip is drawn in boss_rig.py (redrawn 2026-12-19: a child in a blanket of shadow, hugging his toy guard)




# the Ice Warden is drawn in boss_rig.py (redrawn 2026-12-19: an orc guard of black ice, the message tube in his hand)


# ---- the Hollow Keeper, in his stages (villains-and-bosses.md §2): the Black Knight (Ch 12, a few hairline cracks), the
# Hollow Keeper at Sylvanreach (Ch 21, badly cracked, shadow pouring out; his helmet splits: Aldric's grey face), and on
# the black throne (Ch 27, helmetless: phase 1 cracked, 2 flaking, 3 barely holding, his light flickering violet/gold)


# the Black Knight and the Hollow Keeper are drawn in boss_rig.py (redrawn 2026-12-19: one figure, every stage)


def _rock(facing):
    m = [box((0, 0, 2.5), (9, 6.5, 2.5), STONE, 'rock', yaw=8), box((-2, -1, 6.5), (6.5, 5, 2.0), STONE, 'rock', yaw=-12),
         box((3, -3, 4.5), (4, 3, 4.5), STONE, 'rock', yaw=25), ell((-7, 3, 1.5), (3, 2.4, 1.8), STONE, 'rock')]
    flag = [cyl((7, -4, 10), (0.4, 0.4, 10), ramp('#2A1C10', '#4A3420', '#6E5034'), 'pole'),
            box((10.8, -4, 17), (3.6, 0.2, 2.6), ramp('#5A5A64', '#9A9AA4', '#D8D8E0', '#F4F4F8', '#FFFFFF'), 'flag', roll=-6)]
    return still(m, facing), still(flag, facing)




SIREN_SKIN = ramp('#162830', '#22404A', '#325A64', '#467880', '#62989C', '#88BCBA', '#B4DCD6')
SIREN_HAIR = ramp('#081820', '#0E2A36', '#164050', '#20586A', '#2E7486', '#4894A0', '#70B8BC')
SIREN_SKIRT = ramp('#0E2A36', '#14404E', '#1C5866', '#28727E', '#3A8E96', '#56ACAE', '#80CAC6')
SLATE = [(20, 26, 36), (32, 42, 56), (46, 60, 78), (64, 82, 104), (88, 108, 132), (118, 140, 162)]
WEED = [(20, 52, 48), (30, 82, 70), (48, 116, 96), (76, 150, 120)]
FOAM = [(236, 248, 252), (186, 222, 236), (130, 180, 206)]


def _siren_rock():
    """A boulder heap from the CraftPix rocks pack, wet slate now, its grass turned to weed."""
    import colorsys
    from builders import craftpix_shadows as CS
    path = os.path.join(CS.VENDOR, 'rocks-and-stones', 'PNG', 'Objects_separately', 'Rock4_2.png')
    im = Image.open(path).convert('RGBA')
    px = im.load()
    for y in range(im.height):                                  # its baked shadow off: the arena draws its own
        for x in range(im.width):
            if px[x, y][3] < 255:
                px[x, y] = (0, 0, 0, 0)
    im = im.crop(im.getbbox())
    px = im.load()
    cols = {px[x, y][:3] for y in range(im.height) for x in range(im.width) if px[x, y][3]}
    green = lambda c: colorsys.rgb_to_hsv(*[v / 255 for v in c])[0] > 0.15 and colorsys.rgb_to_hsv(*[v / 255 for v in c])[1] > 0.3  # noqa: E731
    lum = lambda c: 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]                                                                   # noqa: E731
    for grp, ramp_ in (([c for c in cols if not green(c)], SLATE), ([c for c in cols if green(c)], WEED)):
        if not grp:
            continue
        lo, hi = min(map(lum, grp)), max(map(lum, grp))
        m = {c: ramp_[min(len(ramp_) - 1, int((lum(c) - lo) / max(1, hi - lo) * (len(ramp_) - 0.01)))] for c in grp}
        for y in range(im.height):
            for x in range(im.width):
                if px[x, y][3] and px[x, y][:3] in m:
                    px[x, y] = m[px[x, y][:3]] + (px[x, y][3],)
    return im


NOTE = [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2), (2, 3), (0, 3), (1, 3), (0, 4), (1, 4)]


def siren():
    spec = dict(body='female', shade=None, parts={'body': SIREN_SKIN, 'heads': SIREN_SKIN, 'hair': SIREN_HAIR,
                                                  'torso': None, 'legs': SIREN_SKIRT, 'neck': None, 'facial': None},
                colours={'torso_clothes_blouse': 'sky', 'torso_clothes_corset': 'navy'},
                items=['body', 'heads_human_female', 'hair_xlong_wavy', 'legs_skirt_straight', 'torso_clothes_blouse',
                       'torso_clothes_corset', 'neck_necklace_beaded_small', 'facial_earrings_emerald'])
    fr, feet = figure(spec, _seqs({'sing': ('spellcast', None), 'attack': ('slash', None)}, walk=False))
    rock = _siren_rock()
    W, H = 192, 192
    base = feet + 26
    lift = rock.height - 12                                   # she stands on the top of the heap
    out = {}
    for a, by in fr.items():
        out[a] = {}
        for d, fs in by.items():
            res = []
            for j, f in enumerate(fs):
                im = Image.new('RGBA', (W, H))
                px = im.load()
                rx, ry = rock.width / 2 + 6, 6                 # the pool round the foot of the rock
                for y in range(int(base - ry), int(base + ry) + 1):
                    for x in range(int(96 - rx), int(96 + rx) + 1):
                        u, v = (x - 96) / rx, (y - base) / ry
                        rr = u * u + v * v
                        if rr > 1 or not (0 <= x < W and 0 <= y < H) or (px[x, y][3] and y < base - 2):
                            continue
                        if rr > 0.86:
                            px[x, y] = (24, 40, 52, 255)                       # its dark rim
                        elif rr > 0.62 and (x + y + j * 2) % 5 < 2:
                            px[x, y] = FOAM[(x + j) % 2] + (255,)              # foam lapping at the rock
                        elif not px[x, y][3] or y >= base - 2:
                            px[x, y] = ((52, 96, 120) if v < 0 else (40, 76, 98)) + (255,)
                im.alpha_composite(rock, (96 - rock.width // 2, base - rock.height + 3))
                im.alpha_composite(f, (0, -lift + (base - feet - 6) + 3))
                px = im.load()
                if a == 'sing':                              # her song: notes drifting up
                    for n in range(2):
                        q = ((j / max(1, len(fs))) + n / 2) % 1
                        nx, ny = int(96 + (18 if n else -22) + math.sin(q * 6) * 3), int(base - lift - 40 - q * 30)
                        for (dx, dy) in NOTE:
                            if 0 <= nx + dx < W and 0 <= ny + dy < H:
                                px[nx + dx, ny + dy] = (150, 230, 240, 255)
                res.append(im)
            out[a][d] = res
    return out, (W, H, 96, base)


PEOPLE['siren'] = (siren, [('idle', 4, 400), ('sing', 7, 120), ('attack', 6, 80)])


# the Night Herald is drawn in boss_rig.py (redrawn 2026-12-19: tall, masked, a war horn and a black banner)


# ---- groups


# the Long Night's Vanguard is drawn in boss_rig.py (redrawn 2026-12-19: a phalanx of shadow soldiers under a black banner)


# the Shadows of Despair are drawn in boss_rig.py (redrawn 2026-12-19: smoke silhouettes, backs turned, Elise's red scarf)


# the Hollow Vanguard is drawn in boss_rig.py (redrawn 2026-12-19: six shadow leaders, each with its race's dark Beacon)
