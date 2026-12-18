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
OPP = {d: DIR8[(i + 4) % 8] for i, d in enumerate(DIR8)}

# ---- ramps
VOID = ramp('#050409', '#0B0814', '#141020', '#1E1830', '#2A2142', '#382C56')        # the shadow inside armour
SENTINEL = ramp('#0A0A10', '#16161F', '#252632', '#383A4A', '#4E5266', '#6E7488')    # old dark steel
KEEPER = ramp('#0C0A10', '#1A1622', '#2E2838', '#433A52', '#5A4E6C', '#7A6C90')      # cracked black plate
KEEPER_FROST = ramp('#0C0A10', '#1A1622', '#2E2838', '#5A6E84', '#9CC0D4', '#C9E4F0')  # frost on gauntlets and boots
CLOAK = ramp('#040306', '#08060C', '#100C16', '#1A1422', '#241C30')
MIRROR = ramp('#2A2418', '#4E4430', '#7A6C4C', '#A89A72', '#D4C69C', '#F6EDCE')       # a statue come alive
BLACK_ICE = ramp('#04060C', '#0A1220', '#142236', '#22384E', '#3A5A74', '#7AA8C8')
SIREN = ramp('#08101A', '#122030', '#1E3246', '#2E4A62', '#46688A', '#6A90B0')
DESPAIR = ramp('#120E1A', '#221C30', '#342C48', '#4A4062', '#625882', '#80769E')
HERALD = ramp('#050409', '#0C0912', '#16111E', '#221A2C', '#30263E', '#433654')
SHADE = cp.SHADE
JOURNAL = [(0x4A, 0x2A, 0x12), (0x94, 0x60, 0x2C)]
EMBER = cp.EMBER
VIOLET_FLAME = (0x9A, 0x6A, 0xE0)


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
SH_STEEL = ramp('#08080E', '#141420', '#222434', '#343850', '#4C526E', '#6E7694', '#98A0BC')
SH_CLOTH = ramp('#060409', '#0E0A16', '#1A1426', '#28203A', '#3A2E52', '#52426E')
SH_SKIN = ramp('#0E0A14', '#1E1828', '#30283E', '#463C58', '#5E5476', '#7E7498')
SH_HAIR = ramp('#040306', '#0A080E', '#14101C', '#201A2C', '#2E263E')
SH_GOLD = ramp('#1A1208', '#3A2A10', '#5E4618', '#866424', '#AE8834')
DESPAIR_SKIN = ramp('#1A1622', '#2E2A3A', '#464058', '#625C78', '#827C98', '#A49EB8')
SOLDIER_PARTS = {'hat_helmet': SH_STEEL, 'torso_armour': SH_STEEL, 'weapon': SH_STEEL, 'cape': SH_CLOTH, 'legs': SH_CLOTH,
                 'feet': SH_HAIR}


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


def sentinel():
    def paint(anim, d, i, im):
        if d in ('down', 'down-left', 'down-right') and anim != 'cleansed':     # the journal through the chest plate
            px = im.load()
            x0 = 94 + {'down': 0, 'down-left': -2, 'down-right': 2}[d]
            y0 = 92 + (1 if anim == 'walk' and i % 4 in (1, 2) else 0)
            for x in range(x0, x0 + 4):
                for y in range(y0, y0 + 3):
                    if px[x, y][3]:
                        px[x, y] = (*JOURNAL[1 if y == y0 else 0], 255)
    spec = dict(body='muscular', shade=SENTINEL, parts={'body': VOID}, paint=paint,
                items=['body', 'legs_armour', 'feet_armour', 'torso_armour_plate', 'arms_armour', 'shoulders_pauldrons',
                       'hat_helmet_armet', 'weapon_sword_arming', 'shield_heater_revised_wood', 'shield_heater_revised_trim'])
    fr, feet = figure(spec, _seqs({'cleave': ('slash', None)}))
    for k in fr:
        fr[k] = {d: [aura(f, VOID[1], 1, j) for j, f in enumerate(fs)] for d, fs in fr[k].items()}
    fr['cleansed'] = {d: [prop(armour_heap(FACING[d]), FACING[d], 2.2, (192, 192), (96, feet - 1))] for d in DIR8}
    return fr, (192, 192, 96, feet)


PEOPLE['sentinel'] = (sentinel, [('idle', 4, 400), ('walk', 8, 110), ('cleave', 6, 90), ('cleansed', 1, 1000)])


def mirror_knight():
    spec = dict(body='male', shade=MIRROR, eyes=False,
                items=['body', 'heads_human_male', 'hair_messy1', 'legs_armour', 'feet_armour', 'torso_armour_plate', 'arms_armour',
                       'shoulders_pauldrons', 'cape_solid', 'weapon_sword_longsword'])
    fr, feet = figure(spec, _seqs({'slash': ('slash', None)}))
    return fr, (192, 192, 96, feet)


PEOPLE['mirror-knight'] = (mirror_knight, [('idle', 4, 400), ('walk', 8, 110), ('slash', 6, 85)])


TOY = [box((0, 0, 3.2), (1.3, 0.9, 2.0), ramp('#10204A', '#1E3A7A', '#3060B0', '#5090E0'), 'body'),
       ell((0, 0, 6.2), 1.2, ramp('#5A3A20', '#8A6038', '#B88A58', '#D8AC78'), 'head'),
       cyl((0, 0, 7.6), (1.3, 1.3, 0.5), ramp('#4A1010', '#8A2020', '#C03A30'), 'hat'),
       cyl((1.8, 0, 3.8), (0.3, 0.3, 3.0), ramp('#3A2A1A', '#6A5034', '#9A7850'), 'spear'),
       box((-0.6, 0, 0.6), (0.5, 0.6, 0.8), ramp('#3A2A1A', '#6A5034'), 'leg'), box((0.6, 0, 0.6), (0.5, 0.6, 0.8), ramp('#3A2A1A', '#6A5034'), 'leg')]


# Pip is a shadow, but a small boy first: his own lighter ramps (the blue jacket the Caravan is patched with,
# lilac-grey skin, hair with a sheen) so he reads at a glance instead of as a black blot
PIP_CLOTH = ramp('#141C38', '#1E2C56', '#2C4078', '#3C5898', '#5276B6', '#7898D0')
PIP_PANTS = ramp('#120E1C', '#1E182C', '#2C2440', '#3C3256', '#50446C')
PIP_SKIN = ramp('#2A2238', '#40364E', '#584E6A', '#746A88', '#948AA6', '#B4ACC4')
PIP_HAIR = ramp('#0C0814', '#181224', '#261E36', '#362A4C', '#4A3C64', '#625080')


def pip():
    toys = {d: render(TOY, FACING[d], (24, 24), (12, 20), 1.6) for d in DIR8}
    spec = dict(body='child', shade=PIP_CLOTH, parts={'body': PIP_SKIN, 'heads': PIP_SKIN, 'hair': PIP_HAIR, 'legs': PIP_PANTS,
                                                       'torso': PIP_CLOTH},
                items=['body', 'heads_human_child', 'hair_wavy_child', 'torso_clothes_child_shirt', 'legs_childpants'])
    fr, feet = figure(spec, _seqs({'attack': ('jump', None)}))
    out = {}
    for a, by in fr.items():
        out[a] = {}
        for d, fs in by.items():
            res = []
            for j, f in enumerate(fs):
                f = aura(f, VOID[1], 1, j)
                im = Image.new('RGBA', f.size)
                fdeg = math.radians(FACING[d])
                hx = 96 - math.sin(fdeg) * 7 + math.cos(fdeg) * 2      # the toy in his right hand
                hy = feet - 13 + (-3 if a == 'attack' and j in (1, 2, 3) else 0)
                behind = math.cos(fdeg) * 0 + math.sin(fdeg) < -0.3
                if behind:
                    place(im, toys[d], hx - 12, hy - 20)
                im.alpha_composite(f)
                if not behind:
                    place(im, toys[d], hx - 12, hy - 20)
                res.append(im)
            out[a][d] = res
    return out, (192, 192, 96, feet)


PEOPLE['pip'] = (pip, [('idle', 4, 400), ('walk', 8, 110), ('attack', 5, 110)])


TUBE = [cyl((0, 0, 3), (0.9, 0.9, 2.6), ramp('#3A2410', '#6A4420', '#9A6A34', '#C8964C', '#E8C070'), 'tube', pitch=70),
        cyl((0, 2.4, 3.8), (1.0, 1.0, 0.4), ramp('#2A2418', '#5A5040', '#9A8E70'), 'cap', pitch=70)]


def ice_warden():
    tubes = {d: render(TUBE, FACING[d], (16, 16), (8, 12), 1.2) for d in DIR8}
    spec = dict(body='muscular', shade=BLACK_ICE,
                items=['body', 'heads_orc_male', 'legs_pants', 'feet_boots_fold', 'torso_armour_leather', 'shoulders_mantal', 'cape_solid',
                       'weapon_polearm_spear'])
    fr, feet = figure(spec, _seqs({'thrust': ('thrust', None)}, walk=False))
    for a, by in fr.items():
        for d, fs in by.items():
            fdeg = math.radians(FACING[d])
            hx = 96 + math.sin(fdeg) * 10 + math.cos(fdeg) * 1        # the message tube frozen in his left hand
            for f in fs:
                if math.sin(fdeg) > -0.3:
                    place(f, tubes[d], hx - 8, feet - 22 - 12)
    return fr, (192, 192, 96, feet)


PEOPLE['ice-warden'] = (ice_warden, [('idle', 4, 400), ('thrust', 8, 85)])


# ---- the Hollow Keeper, in his stages (villains-and-bosses.md §2): the Black Knight (Ch 12, a few hairline cracks), the
# Hollow Keeper at Sylvanreach (Ch 21, badly cracked, shadow pouring out; his helmet splits: Aldric's grey face), and on
# the black throne (Ch 27, helmetless: phase 1 cracked, 2 flaking, 3 barely holding, his light flickering violet/gold)
CRACK = [(0x8A, 0x7A, 0xA8), (0xB8, 0xA8, 0xD8)]      # grey-violet light through the cracks
GOLD = [(0xC8, 0x8A, 0x2A), (0xFF, 0xD4, 0x5A)]
BLADE = ramp('#030205', '#08060C', '#100C18', '#1A1428', '#2E2442', '#8A62D0')        # the black Dawnbreaker, a violet edge
ALDRIC = ramp('#2E2C36', '#4A4854', '#686672', '#86848F', '#A4A2AC', '#BEBCC6')       # his face, grey and tired
ALDRIC_HAIR = ramp('#3A3844', '#5E5C6A', '#8A8896', '#B4B2BE', '#D6D4DE', '#ECEAF2')  # white hair and beard
ARMOUR = ('torso_armour_plate', 'legs_armour', 'arms_armour', 'shoulders_pauldrons', 'hat_helmet', 'feet_armour')


def _scars(key, w, h, n_cracks, n_holes):
    """A layer's cracks (lines) and holes (blobs), in px from its middle; the same for every frame of that layer."""
    import random, zlib
    rnd = random.Random(zlib.crc32(key.encode()))
    hx, hy = max(2, w / 2 - 1.5), max(2, h / 2 - 1.5)
    cracks, holes = {}, set()
    for _ in range(n_cracks):
        x, y = rnd.uniform(-hx, hx) * 0.7, rnd.uniform(-hy, hy) * 0.7
        a = rnd.uniform(0, math.tau)
        steps = rnd.randint(3, 7)
        for k in range(steps + 1):
            cracks[(round(x), round(y))] = 1 if 0 < k < steps else 0     # its middle brighter than its ends
            a += rnd.uniform(-0.8, 0.8)
            x, y = max(-hx, min(hx, x + math.cos(a))), max(-hy, min(hy, y + math.sin(a)))
    for _ in range(n_holes):
        x, y, r = rnd.uniform(-hx, hx), rnd.uniform(-hy, hy), rnd.choice((0.8, 1.2, 1.6))
        holes |= {(round(x) + dx, round(y) + dy) for dx in range(-2, 3) for dy in range(-2, 3) if dx * dx + dy * dy <= r * r}
    return cracks, holes


def _decay(cracks, holes=None, flicker=False, split=False):
    """post(layer, frame, LPC dir, i): armour cracked (cracks: n per layer), holed (holes: n per layer: the shadow
    inside showing), the crack light gold on odd frames (flicker), the helmet broken in half (split)."""
    holes = holes or {}

    def post(layer, fr, d, i):
        key = layer.credit or ''
        part = next((p for p in ARMOUR if key.startswith(p)), None)
        if not part:
            return fr
        bb = fr.getbbox()
        if not bb:
            return fr
        fr = fr.copy()
        px = fr.load()
        cx, cy = (bb[0] + bb[2]) // 2, (bb[1] + bb[3]) // 2
        if split and part == 'hat_helmet':           # half of it gone: the face shows
            cut = {'s': lambda x: x >= cx, 'n': lambda x: x < cx, 'e': lambda x: x >= cx - 1, 'w': lambda x: x <= cx}[d]
            for y in range(bb[1], bb[3]):
                for x in range(bb[0], bb[2]):
                    if cut(x):
                        px[x, y] = (0, 0, 0, 0)
                    elif px[x, y][3] and (cut(x + 1) or cut(x - 1)):
                        px[x, y] = (*CRACK[1], 255)
        light = GOLD if flicker and i % 2 else CRACK
        cr, ho = _scars(key, bb[2] - bb[0], bb[3] - bb[1], cracks.get(part, 0), holes.get(part, 0))
        for (dx, dy) in ho:
            x, y = cx + dx, cy + dy
            if 0 <= x < fr.width and 0 <= y < fr.height and px[x, y][3]:
                rim = any((dx + a, dy + b) not in ho for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                px[x, y] = (*(light[0] if rim else VOID[2]), 255)
        for (dx, dy), bright in cr.items():
            x, y = cx + dx, cy + dy
            if 0 <= x < fr.width and 0 <= y < fr.height and px[x, y][3]:
                px[x, y] = (*light[bright], 255)
        return fr
    return post


def _lantern(anim, d, i, im):                        # the black lantern at his hip, its violet flame
    if d in ('up', 'up-left', 'up-right'):
        return
    f = math.radians(FACING[d])
    x = int(96 + math.sin(f) * 9 + math.cos(f) * 2)
    y = 99 + (1 if anim.startswith('walk') and i % 4 in (1, 2) else 0)
    px = im.load()
    for yy in range(y, y + 6):
        for xx in range(x - 2, x + 2):
            px[xx, yy] = (*CLOAK[0], 255) if xx in (x - 2, x + 1) or yy in (y, y + 5) else (*VIOLET_FLAME, 255)
    px[x - 1, y - 1] = px[x, y - 1] = (*CLOAK[1], 255)


KEEPER_ITEMS = ['body', 'legs_armour', 'feet_armour', 'torso_armour_plate', 'arms_armour', 'shoulders_pauldrons', 'cape_tattered',
                'weapon_sword_longsword']
_CREDITED_KEEPER = dict(items=['cape_tattered', 'weapon_sword_longsword', 'heads_human_male', 'heads_human_male_elderly', 'hair_balding', 'beards_beard', 'hat_helmet_barbuta'])


def _keeper(post, helm=True, aldric=False, smoke=1, suffix='', scale=1.0):
    """One stage of the Hollow Keeper: idle, walk and slash, named with suffix (the game picks rows by phase)."""
    heads = ['heads_human_male_elderly', 'hair_balding', 'beards_beard'] if aldric else ['heads_human_male']
    parts = {'arms_armour': KEEPER_FROST, 'feet_armour': KEEPER_FROST, 'cape': CLOAK, 'weapon': BLADE}
    if aldric:
        parts.update({'heads': ALDRIC, 'hair': ALDRIC_HAIR, 'beards': ALDRIC_HAIR, 'body': VOID})
    else:
        parts.update({'body': VOID, 'heads': VOID})
    spec = dict(body='muscular', shade=KEEPER, paint=_lantern, parts=parts, post=post, hold=True, scale=scale,
                items=KEEPER_ITEMS + heads + (['hat_helmet_barbuta'] if helm else []))
    fr, feet = figure(spec, _seqs({'slash': ('slash', None)}))
    out = {}
    for a, by in fr.items():
        out[a + suffix] = {d: [aura(f, VOID[1], smoke, j) for j, f in enumerate(fs)] for d, fs in by.items()}
    return out, feet


def black_knight():                                  # Ch 12: full armour, a few hairline cracks
    fr, feet = _keeper(_decay({'torso_armour_plate': 2, 'shoulders_pauldrons': 1, 'legs_armour': 1, 'hat_helmet': 1}))
    return fr, (192, 192, 96, feet)


def keeper_21():                                     # Ch 21: badly cracked, shadow pouring out; then the helmet splits
    heavy = {'torso_armour_plate': 7, 'shoulders_pauldrons': 3, 'legs_armour': 4, 'arms_armour': 3, 'hat_helmet': 3, 'feet_armour': 1}
    fr, feet = _keeper(_decay(heavy, {'torso_armour_plate': 1}), smoke=3)
    un, _ = _keeper(_decay(heavy, {'torso_armour_plate': 1}, split=True), aldric=True, smoke=3, suffix='X')
    return {**fr, **un}, (192, 192, 96, feet)


def hollow_keeper():                                 # Ch 27: helmetless on the black throne, three phases; the final
    heavy = {'torso_armour_plate': 7, 'shoulders_pauldrons': 3, 'legs_armour': 4, 'arms_armour': 3, 'feet_armour': 1}   # boss,
    k = 1.5                                          # redrawn 1.5x the Black Knight (villains-and-bosses.md §2: 96 px to his 64)
    fr, feet = _keeper(_decay(heavy, {'torso_armour_plate': 1}), helm=False, aldric=True, smoke=2, scale=k)
    p2, _ = _keeper(_decay(heavy, {'torso_armour_plate': 5, 'shoulders_pauldrons': 2, 'legs_armour': 3, 'arms_armour': 2}),
                    helm=False, aldric=True, smoke=3, suffix='2', scale=k)
    p3, _ = _keeper(_decay(heavy, {'torso_armour_plate': 10, 'shoulders_pauldrons': 4, 'legs_armour': 6, 'arms_armour': 4, 'feet_armour': 2},
                           flicker=True), helm=False, aldric=True, smoke=3, suffix='3', scale=k)
    return {**fr, **p2, **p3}, (288, 288, 144, feet)


KEEPER_ANIMS = [('idle', 4, 400), ('walk', 8, 110), ('slash', 6, 90)]
PEOPLE['black-knight'] = (black_knight, KEEPER_ANIMS)
PEOPLE['keeper-21'] = (keeper_21, KEEPER_ANIMS + [(a + 'X', n, ms) for a, n, ms in KEEPER_ANIMS])
PEOPLE['hollow-keeper'] = (hollow_keeper, KEEPER_ANIMS + [(a + k, n, ms) for k in '23' for a, n, ms in KEEPER_ANIMS])


def _rock(facing):
    m = [box((0, 0, 2.5), (9, 6.5, 2.5), STONE, 'rock', yaw=8), box((-2, -1, 6.5), (6.5, 5, 2.0), STONE, 'rock', yaw=-12),
         box((3, -3, 4.5), (4, 3, 4.5), STONE, 'rock', yaw=25), ell((-7, 3, 1.5), (3, 2.4, 1.8), STONE, 'rock')]
    flag = [cyl((7, -4, 10), (0.4, 0.4, 10), ramp('#2A1C10', '#4A3420', '#6E5034'), 'pole'),
            box((10.8, -4, 17), (3.6, 0.2, 2.6), ramp('#5A5A64', '#9A9AA4', '#D8D8E0', '#F4F4F8', '#FFFFFF'), 'flag', roll=-6)]
    return still(m, facing), still(flag, facing)


SIREN_ROCK = ramp('#06080C', '#0E1218', '#181E26', '#242C36', '#344050', '#4A586A')


SIREN_SKIN = ramp('#162830', '#22404A', '#325A64', '#467880', '#62989C', '#88BCBA', '#B4DCD6')
SIREN_HAIR = ramp('#081820', '#0E2A36', '#164050', '#20586A', '#2E7486', '#4894A0', '#70B8BC')
SIREN_ROBE = ramp('#2C3468', '#3C4C88', '#4E64A4', '#647EBC', '#7E9AD0', '#9EB8E2', '#C4D6F2')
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


def _siren_dress(f):
    """Her robe given what the cast's clothes have: folds, a sash of sea-gold, a pearl necklace, a pale trimmed hem."""
    f = f.copy()
    px = f.load()
    robe = {tuple(c) for c in SIREN_ROBE}
    cells = [(x, y) for y in range(f.height) for x in range(f.width) if px[x, y][3] and px[x, y][:3] in robe]
    if not cells:
        return f
    y0, y1 = min(q[1] for q in cells), max(q[1] for q in cells)
    h = y1 - y0
    cs = set(cells)
    for (x, y) in cells:
        r = (y - y0) / max(1, h)
        if y >= y1 - 1:
            px[x, y] = (150, 210, 214, 255) if (x + y) % 2 else (110, 176, 186, 255)       # the trimmed hem
        elif 0.36 < r < 0.42:
            px[x, y] = (232, 196, 110, 255) if r < 0.39 else (188, 146, 70, 255)   # the sash
        elif r > 0.6 and (x * 7 + (y // 4)) % 9 == 0 and (x, y - 1) in cs:
            px[x, y] = tuple(max(0, v - 26) for v in px[x, y][:3]) + (255,)              # folds
    top = [q for q in cells if q[1] <= y0 + 1]
    if top:
        xs = sorted(q[0] for q in top)
        for k, x in enumerate(range(xs[0] + 1, xs[-1], 2)):                                # pearls at the neck
            yy = y0 + 1 + (1 if abs(x - (xs[0] + xs[-1]) / 2) < 3 else 0)
            if (x, yy) in cs:
                px[x, yy] = (244, 240, 250, 255)
    return f


NOTE = [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2), (2, 3), (0, 3), (1, 3), (0, 4), (1, 4)]


def siren():
    spec = dict(body='female', shade=SIREN_ROBE, parts={'body': SIREN_SKIN, 'heads': SIREN_SKIN, 'hair': SIREN_HAIR},
                items=['body', 'heads_human_female', 'hair_xlong_wavy', 'torso_clothes_robe'])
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
                im.alpha_composite(_siren_dress(f), (0, -lift + (base - feet - 6) + 3))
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


HORN = [limb((0, 0, 0), (0, 3, 1.5), 0.7, 1.0, ramp('#0A0810', '#1A1424', '#2E2440', '#463860'), 'horn', step=0.3),
        limb((0, 3, 1.5), (0, 5.5, 4.2), 1.0, 1.7, ramp('#0A0810', '#1A1424', '#2E2440', '#463860'), 'horn', step=0.3),
        ell((0, 5.9, 4.8), (1.3, 0.4, 1.3), ramp('#FF8A3D'), 'mouth', glow=True, pitch=-45)]


def herald():
    horns = {d: render(HORN, FACING[d], (24, 24), (12, 16), 1.5) for d in DIR8}
    spec = dict(body='female', shade=SH_CLOTH, float=True, parts={'heads': SH_SKIN, 'body': SH_SKIN, 'cape': HERALD},
                items=['body', 'heads_human_male_gaunt', 'torso_clothes_robe', 'hat_hood_cloth', 'cape_tattered'])
    fr, feet = figure(spec, _seqs({'attack': ('spellcast', None)}, walk=False))
    out = {}
    for a, by in fr.items():
        out[a] = {}
        for d, fs in by.items():
            fdeg = math.radians(FACING[d])
            res = []
            for j, f in enumerate(fs):
                f = aura(f, VOID[1], 1, j)
                im = Image.new('RGBA', f.size)
                up = a == 'attack' and j >= 2               # raised to the hood to blow
                hx = 96 + (math.cos(fdeg) * 7 if up else -math.sin(fdeg) * 8)
                hy = (feet - 40 if up else feet - 22) - 4
                behind = math.sin(fdeg) < -0.3
                if behind:
                    place(im, horns[d], hx - 12, hy - 12)
                im.alpha_composite(f)
                if not behind:
                    place(im, horns[d], hx - 12, hy - 12)
                res.append(im)
            out[a][d] = res
    return out, (192, 192, 96, feet)


PEOPLE['herald'] = (herald, [('idle', 4, 420), ('attack', 7, 110)])


# ---- groups
def group(members, anims, shade_aura=None, backs=False, W=224, H=192, feet=150):
    """members: [(spec, dx, dy)] on screen; every member turned to each direction (or away from it, backs)."""
    rendered = []
    for spec, dx, dy in members:
        fr, f_feet = figure(spec, anims)
        rendered.append((fr, f_feet, dx, dy))
    out = {}
    for a in anims:
        out[a] = {}
        for d in DIR8:
            n = max(len(fr[a][d]) for fr, _, _, _ in rendered)
            res = []
            for i in range(n):
                im = Image.new('RGBA', (W, H))
                for j, (fr, f_feet, dx, dy) in sorted(enumerate(rendered), key=lambda e: e[1][3]):
                    fs = fr[a][OPP[d] if backs else d]
                    f = fs[(i + j * 2) % len(fs)] if a in ('idle', 'walk') else fs[min(i, len(fs) - 1)]
                    if shade_aura:
                        f = aura(f, shade_aura, 1, j)
                    x = W // 2 + dx - f.width // 2
                    y = feet + dy - f_feet
                    im.alpha_composite(f, (x, y))
                res.append(im)
            out[a][d] = res
    return out, (W, H, W // 2, feet)


_CREDITED = dict(items=['hat_helmet_nasal', 'hat_helmet_kettle', 'hat_helmet_spangenhelm', 'hat_helmet_norman', 'hat_helmet_barbuta',
                        'weapon_polearm_spear', 'torso_armour_leather'])    # _soldier's parts, for the credits (lpc_assets.write_credits)


def _soldier(helm, weapon='weapon_polearm_spear', torso='torso_armour_leather'):
    return dict(body='male', shade=SH_SKIN, float=True, parts=SOLDIER_PARTS,
                items=['body', 'heads_human_male', 'legs_pants', 'feet_boots_basic', torso, helm, 'cape_tattered', weapon])


BANNER = ramp('#020204', '#06050A', '#0C0A12', '#15111E', '#201A2C')


def vanguard():
    mem = [(_soldier('hat_helmet_nasal'), 0, 8), (_soldier('hat_helmet_kettle'), -25, 0), (_soldier('hat_helmet_spangenhelm'), 25, 0),
           (_soldier('hat_helmet_norman'), -12, -11), (_soldier('hat_helmet_barbuta'), 12, -11)]
    out, canvas = group(mem, {'idle': ('idle', [0, 0, 1, 1]), 'walk': ('walk', list(range(1, 9))), 'attack': ('thrust', None)},
                        shade_aura=VOID[1])
    for a, by in out.items():                        # the black banner over them, planted behind
        for d, fs in by.items():
            for i, f in enumerate(fs):
                wave = math.sin(i / max(1, len(fs)) * math.tau)
                m = [cyl((0, -8, 22), (0.55, 0.55, 22), ramp('#06040A', '#120E18', '#221C2C'), 'pole'),
                     ell((0, -8, 44.6), 0.9, ramp('#06040A', '#120E18', '#221C2C'), 'pole'),
                     box((5.4, -8, 38 + wave * 0.4), (5.0, 0.25, 5.0), BANNER, 'flag', roll=-4 + wave * 3),
                     box((6.0, -8, 31.4), (4.0, 0.2, 1.6), BANNER, 'flag', roll=10 - wave * 4),
                     box((5.4, -7.7, 38.5 + wave * 0.4), (1.4, 0.1, 1.4), ramp('#FF8A3D'), 'mark', glow=True, roll=45)]
                ban = render(still(m, FACING[d]), FACING[d], f.size, (canvas[2], canvas[3]), 2.0)
                ban.alpha_composite(f)
                fs[i] = ban
    return out, canvas


PEOPLE['vanguard'] = (vanguard, [('idle', 4, 380), ('walk', 8, 110), ('attack', 8, 85)])


SCARF_RED = None                                     # Elise's red scarf: its own colours


def despair():
    elise = dict(body='female', shade=DESPAIR, float=True, parts={'neck_scarf': None, 'body': DESPAIR_SKIN, 'heads': DESPAIR_SKIN,
                 'hair': SH_HAIR}, colours={'neck_scarf': 'red'},
                 items=['body', 'heads_human_female', 'hair_long', 'torso_clothes_blouse_longsleeve', 'legs_skirts_plain', 'neck_scarf'])
    mae = dict(body='child', shade=DESPAIR, float=True, parts={'body': DESPAIR_SKIN, 'heads': DESPAIR_SKIN, 'hair': SH_HAIR},
               items=['body', 'heads_human_child', 'hair_wavy_child', 'torso_clothes_child_shirt', 'legs_childpants'])
    man = dict(body='male', shade=DESPAIR, float=True, parts={'body': DESPAIR_SKIN, 'heads': DESPAIR_SKIN, 'hair': SH_HAIR,
               'hat': SH_HAIR},
               items=['body', 'heads_human_male', 'hair_plain', 'torso_clothes_longsleeve', 'legs_pants', 'feet_shoes_basic', 'hat_formal_bowler'])
    out, canvas = group([(elise, -6, 0), (mae, 14, 4), (man, -25, -7)],
                        {'idle': ('idle', [0, 0, 1, 1]), 'walk': ('walk', list(range(1, 9)))}, shade_aura=VOID[1], backs=True,
                        W=176, H=160, feet=130)
    return out, canvas


PEOPLE['despair'] = (despair, [('idle', 4, 420), ('walk', 8, 120)])


def hollow_vanguard():
    base = dict(shade=SH_SKIN, parts={'hat_formal': SH_GOLD, 'cape': SH_CLOTH, 'torso': SH_CLOTH, 'legs': SH_CLOTH, 'feet': SH_HAIR,
                                      'hair': SH_HAIR, 'beards': SH_HAIR, 'hat_helmet': SH_STEEL, 'shoulders': SH_STEEL})
    leaders = [
        dict(base, body='male', items=['body', 'heads_human_male', 'beards_beard', 'hat_formal_crown', 'torso_clothes_longsleeve', 'cape_trim',
                                       'legs_pants', 'feet_boots_basic']),                                    # the King of Aurel
        dict(base, body='male', items=['body', 'heads_human_male_small', 'head_ears_elven', 'hair_long_straight', 'torso_clothes_longsleeve2',
                                       'legs_pants', 'feet_boots_basic', 'cape_solid']),                      # young Ithiel
        dict(base, body='female', items=['body', 'heads_human_female', 'head_fins_fin', 'hair_xlong_wavy', 'hat_formal_tiara',
                                         'torso_clothes_robe']),                                              # the merfolk queen
        dict(base, body='muscular', items=['body', 'heads_orc_male', 'legs_pants', 'feet_boots_fold', 'shoulders_mantal',
                                           'hat_helmet_barbarian']),                                          # the orc chief
        dict(base, body='male', items=['body', 'heads_human_male_plump', 'beards_winter', 'legs_pants', 'feet_boots_fold',
                                                   'torso_aprons_apron', 'hat_helmet_kettle']),              # the dwarf
        dict(base, body='male', items=['body', 'heads_wolf_male', 'torso_clothes_vest', 'legs_pantaloons', 'feet_boots_basic']),   # beastkin
    ]
    xs = [-55, -33, -11, 11, 33, 55]
    out, canvas = group([(s, x, -3 if k % 2 else 3) for k, (s, x) in enumerate(zip(leaders, xs))],
                        {'idle': ('idle', [0, 0, 1, 1]), 'attack': ('spellcast', None)}, shade_aura=VOID[1], W=224, H=160, feet=130)
    for a, by in out.items():                        # each holds their race's dark Beacon symbol before them
        for d, fs in by.items():
            for f in fs:
                px = f.load()
                for k, x in enumerate(xs):
                    cx, cy = canvas[2] + x + round(math.cos(math.radians(FACING[d])) * 5), canvas[3] + (-3 if k % 2 else 3) - 28
                    if math.sin(math.radians(FACING[d])) < -0.3:
                        continue
                    for yy in range(cy - 2, cy + 2):
                        for xx in range(cx - 1, cx + 2):
                            px[xx, yy] = (*CLOAK[0], 255) if xx != cx or yy in (cy - 2, cy + 1) else (*VIOLET_FLAME, 255)
    return out, canvas


PEOPLE['hollow-vanguard'] = (hollow_vanguard, [('idle', 4, 420), ('attack', 7, 110)])
