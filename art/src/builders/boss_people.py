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


# the Siren is drawn in boss_rig.py (redrawn 2026-12-19, keeping her hair, blouse, corset, skirt, jewellery and rock)


# the Night Herald is drawn in boss_rig.py (redrawn 2026-12-19: tall, masked, a war horn and a black banner)


# ---- groups


# the Long Night's Vanguard is drawn in boss_rig.py (redrawn 2026-12-19: a phalanx of shadow soldiers under a black banner)


# the Shadows of Despair are drawn in boss_rig.py (redrawn 2026-12-19: smoke silhouettes, backs turned, Elise's red scarf)


# the Hollow Vanguard is drawn in boss_rig.py (redrawn 2026-12-19: six shadow leaders, each with its race's dark Beacon)
