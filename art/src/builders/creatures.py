"""The shadow creatures that are not people, modelled in 3D (lib/sculpt.py) and drawn in 8 directions.

Each kind is a function model(anim, t) -> shapes, t in [0, 1) through the animation, plus how many frames each
animation has and its frame time. build() renders every animation in the eight directions and adds the kind to
sprites/enemies/shadows.json in the same layout as the LPC shadows (rows anim x 8 directions in DIR8 order,
'anims' {name: [first row, frames, ms]}, 'eyes' [anim][dir][frame] = the ember pixels).

The animations the game plays (index.html, cbDrawShadow): idle (looping), run (or fly, looping), attack (its bite,
slam, spit or burst: the hit lands in the middle), hurt (a flash and a shake, drawn here from idle) and death (it
falls, then goes to smoke).

The shadows of each region keep the ember eyes and the dark coloured outline, but every kind has its own colours and
shape, so no two read alike.
"""
import json
import math

from PIL import Image

from lib.sculpt import ell, limb, disc, ramp, render, turn
from .common import out
from . import shadow_common as cp

DIR8 = ['right', 'down-right', 'down', 'down-left', 'left', 'up-left', 'up', 'up-right']
FACING = {'right': 0, 'down-right': 45, 'down': 90, 'down-left': 135, 'left': 180, 'up-left': 225, 'up': 270, 'up-right': 315}
EMBER = ramp('#FFB050')
EMBER_RED = ramp('#FF6A3D')
TAU = 2 * math.pi

def S(t):
    return math.sin(t * TAU)


def C(t):
    return math.cos(t * TAU)


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


# ---- four legs
def _leg(m, hip, foot, r0, r1, pal, part, back, paw=None, hoof=None):
    kx = (hip[0] + foot[0]) / 2
    ky = (hip[1] + foot[1]) / 2 + (1.2 if back else -0.4)
    kz = hip[2] * 0.5 + foot[2] * 0.5
    knee = (kx, ky, kz)
    m += limb(hip, knee, r0, (r0 + r1) / 2, pal, part)
    m += limb(knee, foot, (r0 + r1) / 2, r1, pal, part)
    if paw:
        m.append(ell((foot[0], foot[1] + paw * 0.5, foot[2] - 0.1), (paw * 0.8, paw, paw * 0.6), pal, part))
    if hoof:
        m.append(ell((foot[0], foot[1] + 0.2, foot[2] - 0.2), (r1 * 1.1, r1 * 1.2, r1), hoof, part))


def quad(p, anim, t):
    """A four-legged shadow. p: the kind's proportions and colours (see WOLF)."""
    L, legh, bw, bh = p['len'], p['legh'], p['bw'], p['bh']
    fur, under = p['fur'], p.get('under', p['fur'])
    gait = 0.0
    ph = t
    bob = 0.0
    head_dy, head_dz, jaw, crouch, pitch, roll, sink, look = 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
    if anim == 'run':
        gait = 1.0
        bob = abs(S(t)) * p.get('bob', 1.0)
    elif anim == 'idle':
        bob = S(t) * 0.35
        head_dz = S(t) * 0.3
    elif anim == 'attack':                          # wind up (crouch back), lunge and bite at the middle, recover
        k = t
        if k < 0.45:
            crouch = ease(k / 0.45) * 2.2
            head_dy = -ease(k / 0.45) * 2
        elif k < 0.65:
            q = ease((k - 0.45) / 0.2)
            crouch = 2.2 * (1 - q)
            head_dy = -2 + 7 * q
            head_dz = -1.5 * q
            jaw = q
        else:
            q = ease((k - 0.65) / 0.35)
            head_dy = 5 * (1 - q)
            head_dz = -1.5 * (1 - q)
            jaw = 1 - q
        if p.get('ram'):                             # the boar and the stag drive with the head down
            head_dz -= jaw * 2
            pitch = -jaw * 6
    elif anim == 'howl':                             # sits back, the head thrown up, the mouth open
        k = ease(min(1.0, t / 0.35)) * (1 - ease(max(0.0, (t - 0.8) / 0.2)))
        crouch, pitch, look, jaw, head_dz, head_dy = 1.2 * k, 14 * k, 42 * k, 0.8 * k, 2.5 * k, -1.5 * k
    elif anim == 'gore':                             # head down, a lunge, then the tusks tossed up; recover
        if t < 0.4:
            q = ease(t / 0.4)
            crouch, head_dz, head_dy, pitch, look = 1.5 * q, -2.5 * q, -1.5 * q, -6 * q, -18 * q
        elif t < 0.6:
            q = ease((t - 0.4) / 0.2)
            crouch, head_dy, head_dz, pitch, look = 1.5 * (1 - q), -1.5 + 7 * q, -2.5 + 6.5 * q, -6 + 14 * q, -18 + 58 * q
        else:
            q = ease((t - 0.6) / 0.4)
            head_dy, head_dz, pitch, look = 5.5 * (1 - q), 4 * (1 - q), 8 * (1 - q), 40 * (1 - q)
    z = legh + bh + bob - crouch - sink
    m = []
    # body: hindquarters, middle, chest
    m.append(ell((0, -L * 0.28, z), (bw, L * 0.42, bh), fur, 'body', pitch=pitch + 3, roll=roll))
    m.append(ell((0, L * 0.22, z + bh * 0.12), (bw * 1.12, L * 0.36, bh * 1.1), p.get('mane', fur), 'chest', pitch=pitch, roll=roll))
    if p.get('belly'):
        m.append(ell((0, 0, z - bh * 0.55), (bw * 0.7, L * 0.45, bh * 0.4), under, 'belly', roll=roll, bias=-0.5))
    # head
    hx, hy, hz = 0, L * 0.5 + p['neck'] + head_dy, z + p['headz'] + head_dz
    hr = p['head']
    i0 = None
    if p['neck'] > 1:
        m += limb((0, L * 0.4, z + bh * 0.5), (0, hy - hr * 0.5, hz - hr * 0.3), bw * 0.65, hr * 0.7, p.get('mane', fur), 'neck')
    i0 = len(m)
    m.append(ell((hx, hy, hz), (hr * 0.95, hr, hr * 0.88), fur, 'head', roll=roll * 0.5))
    sn, snl = p['snout'], p['snoutl']
    sz = hz - hr * 0.3 - p.get('snoutdrop', 0)
    m.append(ell((0, hy + hr * 0.7 + snl * 0.5, sz), (sn, snl, sn * 0.85), p.get('muzzle', fur), 'head', pitch=-6 - jaw * 4))
    if jaw > 0.05:                                   # the lower jaw drops open, the mouth inside is red
        m.append(ell((0, hy + hr * 0.6 + snl * 0.45, sz - sn * 0.8 - jaw * 1.4), (sn * 0.85, snl * 0.9, sn * 0.45),
                     p.get('muzzle', fur), 'jaw', pitch=jaw * 18))
        m.append(ell((0, hy + hr * 0.7 + snl * 0.4, sz - sn * 0.5 - jaw * 0.6), (sn * 0.6, snl * 0.7, 0.5 + jaw * 0.6),
                     ramp('#3A0E10', '#5A1418', '#7A1E22', '#9A2A2A'), 'mouth', bias=-0.4))
    m.append(ell((0, hy + hr * 0.7 + snl * 1.45, sz + 0.2), (sn * 0.55, 0.7, sn * 0.5), ramp('#06040A', '#0E0A16', '#1A1428'), 'nose', bias=0.3))
    ex, ey, ez = p.get('eye', (hr * 0.5, hr * 0.6, hr * 0.25))
    for sx in (1, -1):
        m.append(ell((sx * ex, hy + ey, hz + ez), p.get('eyer', (0.75, 0.55, 0.55)), p.get('eyecol', EMBER), 'eye', glow=True, bias=0.9,
                     roll=sx * p.get('eyetilt', 0)))
    for part in p.get('head_parts', lambda *a: [])(hy, hz, hr, jaw):
        m.append(part) if not isinstance(part, list) else m.extend(part)
    if look:                                         # the whole head tipped up (or down) about the neck
        m[i0:] = turn(m[i0:], pitch=look, about=(0, hy - hr * 0.6, hz - hr * 0.2))
    for part in p.get('neck_parts', lambda *a: [])(hy, hz, hr, z, L):
        m.append(part) if not isinstance(part, list) else m.extend(part)
    # tail
    tw = S(t * (2 if anim == 'idle' else 1)) * (1.5 if anim != 'death' else 0)
    for part in p['tail'](z, L, tw, roll):
        m.append(part) if not isinstance(part, list) else m.extend(part)
    # legs: a gallop when running (front pair, then back pair); hop for the hare
    lw = bw * 0.7
    hop = p.get('hop')
    for side, front, off in ((1, True, 0.0), (-1, True, 0.12 if not hop else 0), (1, False, 0.5), (-1, False, 0.62 if not hop else 0.5)):
        fy = L * 0.3 if front else -L * 0.32
        a = (ph + off) * TAU
        sw = math.sin(a) * p.get('stride', 3.5) * gait
        lift = max(0.0, math.cos(a)) * 2.4 * gait
        hip = (side * lw, fy, z - bh * 0.4)
        foot = (side * lw * 1.05, fy + sw + (crouch * 0.6 if front else -crouch * 0.4), 0.9 + lift * 0.7)
        part = ('legL' if side > 0 else 'legR') + ('f' if front else 'b')
        _leg(m, hip, foot, p['legr'][0], p['legr'][1], p.get('legcol', fur), part, not front, p.get('paw'), p.get('hoof'))
    if p.get('wrap'):                                # things wound round the body, moving with it
        m += p['wrap'](z, L, bw, bh, pitch)
    return m


def _bushy(col, length=1.0, up=0.0, r=2.0):
    def tail(z, L, tw, roll):
        base = (0, -L * 0.62, z + 1.0)
        tip = (tw, -L * 0.62 - 6 * length, z + 1 + up * 4 - 1)
        return [limb(base, tip, r * 0.8, r * 1.15, col, 'tail'),
                ell((tw * 1.2, tip[1] - 1.8 * length, tip[2] - 0.5 + up), (r * 1.05, 2.6 * length, r), col, 'tail', pitch=-20 + up * 30)]
    return tail


def _ears(col, h=2.6, w=1.2, spread=2.1, tilt=14, inner=None, back=-0.2):
    def parts(hy, hz, hr, jaw):
        res = []
        for sx in (1, -1):
            res.append(ell((sx * spread * hr / 3.8, hy + back * hr, hz + hr * 0.8 + h * 0.5), (w, 0.8, h), col, 'ear',
                           pitch=-12, roll=sx * tilt))
        return res
    return parts


# ---- the kinds
SHADE = ramp('#0E0A16', '#1E1730', '#2E2346', '#41325E', '#574478', '#7A64A0')
SHADE_DEEP = ramp('#0B0812', '#15101F', '#221A33', '#30254A', '#41325E', '#574478')

WOLF = dict(len=17, legh=6, bw=5.0, bh=4.2, neck=1.5, headz=4.5, head=3.8, snout=1.9, snoutl=3.0, stride=3.8,
            legr=(2.2, 1.2), paw=1.4, fur=SHADE, mane=SHADE_DEEP, tail=_bushy(SHADE_DEEP), head_parts=_ears(SHADE))

FROST_FUR = ramp('#10162A', '#1E2944', '#2E3E60', '#465C86', '#6884AE', '#98B6D8')
FROST_MANE = ramp('#141A2C', '#2E3E60', '#4E6890', '#7898C0', '#A8C8E4', '#DCEEFA')
FROST = dict(WOLF, len=19, bw=5.4, bh=4.6, head=4.2, fur=FROST_FUR, mane=FROST_MANE, tail=_bushy(FROST_MANE, 1.1),
             head_parts=_ears(FROST_FUR, h=2.4), eyecol=ramp('#9EF0FF'))

DUSK_FUR = ramp('#24121E', '#4A2232', '#7A3A42', '#B05A4E', '#DC8A62', '#F4BC86')
DUSK_UNDER = ramp('#3A2030', '#6A4050', '#A0707A', '#D0A8A4', '#F0D8CC', '#FFF0E6')
FOX = dict(WOLF, len=14, legh=5, bw=3.9, bh=3.4, head=3.6, snout=1.3, snoutl=3.0, neck=1.2, fur=DUSK_FUR, mane=DUSK_FUR,
           muzzle=DUSK_UNDER, belly=True, under=DUSK_UNDER, legcol=ramp('#14080E', '#24121E', '#3A1C2A', '#4A2232', '#6A3040', '#8A4452'),
           tail=_bushy(DUSK_FUR, 1.0, 0.9, 2.8), head_parts=_ears(DUSK_FUR, h=3.0, w=1.5, spread=2.6, tilt=18))

GLOOM_FUR = ramp('#0A0812', '#171226', '#251C3A', '#362A52', '#4C3C6C', '#6A5890')

BRISTLE = ramp('#120C08', '#2A1A12', '#40281A', '#5A3A24', '#7A5232', '#9E7048')
THORN = ramp('#0E140A', '#1E2A14', '#2E401E', '#46602A', '#648838', '#8AAE4A')
IVORY = ramp('#3A3026', '#6A5A48', '#A8987E', '#D8CCB0', '#F4ECD8')


def _boar_head(hy, hz, hr, jaw):
    res = []
    for sx in (1, -1):                               # tusks curling up from the jaw
        res.append(limb((sx * 1.6, hy + hr + 1.5, hz - hr * 0.6), (sx * 2.4, hy + hr + 2.8, hz - hr * 0.1), 0.7, 0.45, IVORY, 'tusk', step=0.4))
        res.append(ell((sx * 2.2, hy - 0.4, hz + hr * 0.75), (1.1, 0.7, 1.4), BRISTLE, 'ear', roll=sx * 30))
    return res


def _boar_tail(z, L, tw, roll):
    return [limb((0, -L * 0.62, z + 1), (tw * 0.5, -L * 0.62 - 2.5, z - 1), 0.7, 0.5, BRISTLE, 'tail')]


def _thorns(z, L):
    """Thorny bramble bristles along the boar's back."""
    res = []
    for k in range(6):
        y = L * (0.35 - k * 0.15)
        res.append(ell((0, y, z + 5.6 - abs(k - 2) * 0.3), (1.0, 1.0, 2.6), THORN, 'thorn', pitch=-30))
        res.append(ell((2.4 * (1 if k % 2 else -1), y - 0.8, z + 4.4), (0.8, 0.8, 2.0), THORN, 'thorn', pitch=-25, roll=(1 if k % 2 else -1) * 35))
    return res


BOAR = dict(len=20, legh=4.5, bw=6.4, bh=5.2, neck=0, headz=1.0, head=4.2, snout=2.2, snoutl=2.4, snoutdrop=1.0, stride=2.8,
            legr=(2.2, 1.5), fur=BRISTLE, mane=ramp('#0C0806', '#1E140C', '#2E1E14', '#40281A', '#5A3A24', '#7A5232'),
            hoof=ramp('#06040A', '#141016', '#221C24'), tail=_boar_tail, head_parts=_boar_head, ram=True, bob=0.6,
            eye=(2.0, 1.4, 0.9), eyecol=EMBER_RED, extra=_thorns)

HARE_FUR = ramp('#1C1220', '#36243C', '#56385A', '#7A5478', '#A47A9C', '#D0AAC4')


def _hare_head(hy, hz, hr, jaw):
    return [ell((sx * 1.0, hy - 0.6, hz + hr + 3.4), (0.95, 0.75, 3.6), HARE_FUR, 'ear', pitch=-18, roll=sx * 10) for sx in (1, -1)]


def _puff(z, L, tw, roll):
    return [ell((0, -L * 0.62, z + 0.5), (1.6, 1.4, 1.6), DUSK_UNDER, 'tail')]


HARE = dict(len=11, legh=3.4, bw=3.8, bh=3.6, neck=0.4, headz=3.2, head=3.0, snout=1.4, snoutl=1.4, stride=3.0, hop=True,
            legr=(1.7, 0.9), paw=1.4, fur=HARE_FUR, muzzle=DUSK_UNDER, belly=True, under=DUSK_UNDER, tail=_puff, head_parts=_hare_head,
            bob=3.0, eye=(1.5, 1.2, 0.6))

STAG_FUR = ramp('#0E1210', '#1C2620', '#2C3A30', '#3E5042', '#566C58', '#748C72')
ROT = ramp('#0A0A06', '#1A1A0E', '#2A2814', '#3E3A1C', '#5A5428', '#787034')


def _antlers(hy, hz, hr, jaw):
    res = []
    for sx in (1, -1):
        a = (sx * 1.6, hy - 0.5, hz + hr * 0.7)
        b = (sx * 4.0, hy - 1.5, hz + hr + 4.5)
        c = (sx * 5.5, hy - 2.5, hz + hr + 8.0)
        res += limb(a, b, 0.75, 0.6, ROT, 'antler', step=0.4) + limb(b, c, 0.6, 0.45, ROT, 'antler', step=0.4)
        res += limb(b, (sx * 3.0, hy + 1.2, hz + hr + 6.5), 0.5, 0.4, ROT, 'antler', step=0.4)
        res += limb(((b[0] + c[0]) / 2, (b[1] + c[1]) / 2, (b[2] + c[2]) / 2), (sx * 6.6, hy - 1.0, hz + hr + 6.0), 0.5, 0.35, ROT, 'antler', step=0.4)
        res.append(ell((sx * 2.4, hy - 0.4, hz + hr * 0.5), (1.2, 0.6, 0.8), STAG_FUR, 'ear', roll=sx * 40))
    return res


STAG = dict(len=19, legh=9, bw=4.6, bh=4.2, neck=4.0, headz=8.5, head=3.0, snout=1.5, snoutl=2.6, stride=4.2,
            legr=(1.7, 0.9), fur=STAG_FUR, mane=STAG_FUR, belly=True, under=ramp('#141A16', '#2C3A30', '#4A5C4C', '#6A806A', '#90A68C', '#B4C8AE'),
            hoof=ramp('#06040A', '#141016', '#221C24'), tail=lambda z, L, tw, r: [ell((0, -L * 0.62, z + 1.5), (1.2, 1.0, 1.6), STAG_FUR, 'tail')],
            head_parts=_antlers, ram=True, eye=(1.5, 0.8, 0.4))

QUADS = {'gloom-wolf': dict(WOLF, fur=GLOOM_FUR), 'frost-wolf': FROST, 'dusk-fox': FOX, 'thorn-boar': BOAR,
         'dusk-hare': HARE, 'rot-stag': STAG}


def fall(m, t, side=1, height=6.0, flip=False):
    """Death: it keels over onto its side and lies there (flip: onto its back, legs up, the crab and the scorpion)."""
    q = ease(t / 0.6)
    if flip:
        return turn(m, roll=side * 170 * q, about=(0, 0, height * 0.5), move=(0, 0, -q * height * 0.2))
    return turn(m, roll=side * 85 * q, about=(0, 0, 0), move=(0, 0, -q * height * 0.15))


def quad_model(p):
    def model(anim, t):
        m = quad(p, 'idle' if anim == 'death' else anim, 0 if anim == 'death' else t)
        if p.get('extra'):
            m += p['extra'](p['legh'] + p['bh'], p['len'])
        if anim == 'death':
            m = fall(m, t, 1, p['legh'] + p['bh'])
        return m
    return model


# ---- packing
GROUND = [('idle', 4, 200), ('run', 8, 80), ('attack', 8, 75), ('death', 6, 100)]
FLY = [('fly', 6, 70), ('attack', 8, 75), ('death', 6, 100)]
SCALE = {}
MODELS = {}
ANIMS = {}


def model_of(kind):
    if kind in QUADS:
        return quad_model(QUADS[kind])
    return MODELS[kind]


def scale_of(kind):
    return SCALE.get(kind, 1.3)


def pack(kind, frames, eyes, ms, canvas):
    """frames {anim: {dir: [images]}} (all on one canvas, the ground point at the same place) -> the sheet and its
    shadows.json entry, every frame cropped to one square cell round the figure."""
    order = [a for a in ('idle', 'fly', 'run', 'walk', 'attack', 'hurt', 'death') if a in frames]
    W, H, ox, oy = canvas
    boxes = [f.getbbox() for by in frames.values() for fs in by.values() for f in fs if f.getbbox()]
    x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    half = max(ox - x0, x1 - ox)
    cell = (max(2 * half, y1 - y0) + 3) // 4 * 4
    top, left = y1 - cell, ox - cell // 2
    width = max(len(fs) for by in frames.values() for fs in by.values())
    sheet = Image.new('RGBA', (width * cell, cell * 8 * len(order)))
    table, eyes_out = {}, {}
    for a_i, a in enumerate(order):
        table[a] = [a_i * 8, len(frames[a]['down']), ms[a]]
        eyes_out[a] = []
        for d_i, d in enumerate(DIR8):
            for f_i, f in enumerate(frames[a][d]):
                sheet.alpha_composite(f.crop((left, top, left + cell, top + cell)), (f_i * cell, (a_i * 8 + d_i) * cell))
            eyes_out[a].append([[[x - left, y - top] for x, y in p] for p in eyes[a][d]])
    sheet.save(out('sprites', 'enemies', f'{kind}.png'))
    return {'sheet': f'enemies/{kind}.png', 'cell': cell, 'anchor': [cell // 2, oy - 1 - top], 'dirs': DIR8,
            'anims': table, 'eyes': eyes_out}


FINISH = {'tex': 0.07, 'grain': 1.8, 'drawn': True, 'merge': {'fur': 'body', 'chest': 'body', 'hips': 'body', 'coil': 'neck'}}               # the modelled kinds get the hand-finished touches (sculpt.render)


def build_kind(kind):
    from builders import craftpix_shadows as CS, mob_drawn as MD, mob_people  # noqa: F401
    if kind in MD.MOBS:                              # drawn as pixel art in all eight directions (mob_drawn)
        frames, eyes, ms, canvas = MD.frames_of(kind)
        return pack(kind, frames, eyes, ms, canvas)
    if kind in CS.KINDS:                             # redrawn from the hand-drawn packs (see craftpix_shadows)
        frames, eyes, ms, canvas = CS.frames_of(kind)
        return pack(kind, frames, eyes, ms, canvas)
    mdl, sc = model_of(kind), scale_of(kind)
    canvas = (160, 160, 80, 120)
    frames, eyes, ms = {}, {}, {}
    for a, n, t in ANIMS.get(kind, GROUND):
        frames[a], eyes[a], ms[a] = {}, {}, t
        for d in DIR8:
            fs = [render(mdl(a, i / n), FACING[d], canvas[:2], canvas[2:], sc, finish=FINISH) for i in range(n)]
            frames[a][d], eyes[a][d] = fs, [f.info['eyes'] for f in fs]
    base = 'idle' if 'idle' in frames else 'fly'
    frames['hurt'] = {d: cp.hurt(fs[0]) for d, fs in frames[base].items()}
    eyes['hurt'] = {d: [p[0], [(x - 1, y) for x, y in p[0]], [(x + 1, y) for x, y in p[0]], p[0]] for d, p in eyes[base].items()}
    ms['hurt'] = 70
    for d, fs in frames['death'].items():                # after the fall it goes to smoke
        smoke = cp.death(fs[-1], sum(map(ord, kind)))
        frames['death'][d] = fs + smoke[2:]
        eyes['death'][d] = eyes['death'][d] + [[]] * 4
    return pack(kind, frames, eyes, ms, canvas)


def kinds():
    from builders import mob_drawn as MD, mob_people  # noqa: F401  (registers the people mobs in MD.MOBS)
    from handdrawn.shades.sheets import KINDS as FOLK
    ks = list(QUADS) + list(MODELS)
    return [k for k in ks + [k for k in MD.MOBS if k not in ks] if k not in FOLK]         # (those are drawn by hand)


def build(only=None):
    path = out('sprites', 'enemies', 'shadows.json')
    with open(path) as fh:
        catalogue = json.load(fh)
    from builders import craftpix_shadows as CS
    for kind in kinds():
        if only and kind not in only:
            continue
        from builders import mob_drawn as MD
        if kind in CS.KINDS and kind not in MD.MOBS and not CS.available(kind):
            print('creature', kind, 'kept: the CraftPix packs are not here (art/vendor/craftpix)')
            continue
        catalogue[kind] = build_kind(kind)
        print('creature', kind, catalogue[kind]['cell'])
    with open(path, 'w') as fh:
        json.dump(catalogue, fh, indent=1)


# ---- slimes: a blob that squashes, hops and spits (or, the cinder slime, sinks and bursts up in flame)
def slime(body, eyecol, extra=None, burst=False, r=7.0):
    def model(anim, t):
        sq, hz, lean, mouth, flat_, flame = 1.0, 0.0, 0.0, 0.0, 0.0, 0.0
        if anim == 'idle':
            sq = 1 + 0.08 * S(t)
        elif anim == 'run':                          # a hop: squash, spring up stretched, land
            hz = max(0.0, S(t)) * 5
            sq = 1.18 - 0.36 * max(0.0, S(t)) if S(t) > 0 else 0.82
        elif anim == 'attack' and not burst:         # swell, spit (mouth open, lurch forward), settle
            if t < 0.45:
                sq = 1 + 0.25 * ease(t / 0.45)
            elif t < 0.65:
                sq, lean, mouth = 0.85, 3.0, 1.0
            else:
                q = ease((t - 0.65) / 0.35)
                sq, lean, mouth = 0.85 + 0.15 * q, 3 * (1 - q), 1 - q
        elif anim == 'attack':                       # 0 still, 1 sunk flat, 2 coming up, 3-5 bursting up in flame, 6-7 settling
            i = int(t * 8 + 0.01)
            sq = [1.0, 0.35, 0.7, 1.55, 1.4, 1.15, 1.05, 1.0][i]
            hz = [0, 0, 0, 3, 4, 1.5, 0.5, 0][i]
            flame = [0, 0, 0.4, 1, 1, 0.6, 0.2, 0][i]
        elif anim == 'death':
            sq = max(0.18, 1 - ease(t / 0.8) * 0.85)
            flat_ = ease(t / 0.8)
        h = r * 0.85 * sq
        w = r * min(1.2, 1 / math.sqrt(sq)) * (1 + flat_ * 0.12)
        m = [ell((0, lean, hz + h), (w, w, h), body, 'body'),
             ell((0, lean * 0.5, hz + 0.9), (w * 1.12, w * 1.12, 1.0), body, 'skirt', bias=-0.5)]
        if anim != 'death' or t < 0.5:
            ez = hz + h * 1.15
            for sx in (1, -1):
                m.append(ell((sx * w * 0.34, lean + w * 0.8, ez), (1.0, 0.6, 1.4 * min(1.2, sq)), eyecol, 'eye', glow=True, bias=1.5))
        if anim != 'death':                          # the wet shine, upper left
            m.append(ell((-w * 0.36, lean + w * 0.12, hz + h * 1.8), (w * 0.2, w * 0.14, 0.6), ramp('#E8F4F0'), 'shine', glow=True, bias=3.0))
        if mouth > 0.1:
            m.append(ell((0, lean + w * 0.9, hz + h * 0.75), (w * 0.28, 0.6, h * 0.22 * mouth), ramp('#06040A', '#12091A'), 'mouth', bias=0.8))
        if flame > 0:
            m += _flames(0, 0, hz + 0.5, w * 1.1, flame, t)
        if extra:
            m += extra(w, h, hz, lean, t)
        return m
    return model


FIRE = ramp('#8A3A1E', '#C85A28', '#FF8A3D', '#FFB050', '#FFD27A', '#FFF0C0')


def _flames(x, y, z, r, k, t):
    res = []
    for i in range(7):
        a = i / 7 * TAU + t * 3
        res.append(ell((x + math.cos(a) * r * 0.8, y + math.sin(a) * r * 0.8, z + 2 + k * (3 + 2 * S(t * 3 + i / 7))),
                       (1.3, 1.3, 2.4 * k + 0.5), FIRE, 'flame', glow=True))
    return res


MURK = ramp('#0C1210', '#16221C', '#22342A', '#30483A', '#44624C', '#6A8A66')
CINDER = ramp('#120808', '#241010', '#361814', '#4A2018', '#62301E', '#7E4626')
INKY = ramp('#04040A', '#0A0A16', '#121224', '#1C1A34', '#2C2850', '#4A3E7A')


def _murk_bits(w, h, hz, lean, t):                   # bubbles rising in the murk
    return [ell((w * 0.3 * math.cos(i * 2.4), lean + w * 0.2 * math.sin(i * 2.4), hz + h * (0.6 + 0.5 * ((t + i / 3) % 1))),
                0.7, ramp('#30483A', '#6A8A66', '#9ABA8A'), 'bubble', bias=0.5) for i in range(3)]


def _cinder_bits(w, h, hz, lean, t):                 # glowing cracks in the crust
    return [ell((w * 0.62 * math.cos(a), lean + w * 0.62 * math.sin(a), hz + h * (0.55 + 0.25 * math.sin(a * 3))), (0.6, 0.6, 1.3),
                ramp('#FF8A3D'), 'crack', glow=True, bias=0.4, yaw=math.degrees(a)) for a in (0.4, 1.6, 2.9, 4.1, 5.3)]


def _ink_bits(w, h, hz, lean, t):                    # ink dripping off, a violet sheen on top
    res = [ell((w * 0.75 * math.cos(a), lean + w * 0.75 * math.sin(a), hz + h * 0.25 - ((t * 2 + a) % 1) * 1.5), (0.7, 0.7, 1.2),
               INKY, 'drip', bias=-0.2) for a in (0.8, 2.6, 4.4)]
    res.append(ell((-w * 0.25, lean - w * 0.1, hz + h * 1.6), (w * 0.35, w * 0.25, 0.4), ramp('#7A5CB8'), 'sheen', glow=True, bias=0.3))
    return res


MODELS['murk-slime'] = slime(MURK, EMBER, _murk_bits)
MODELS['cinder-slime'] = slime(CINDER, EMBER, _cinder_bits, burst=True)
MODELS['ink-slime'] = slime(INKY, ramp('#C8A0FF'), _ink_bits, r=7.4)


# ---- wings
def _wing(m, side, shoulder, span, chord, flap, col, part, sweep=0.0, feathers=0, membrane=None, bones=None):
    """A wing from the shoulder, flapping (flap: -1 down .. 1 up), as a row of flat pieces out along the span."""
    a = math.radians(flap * 55)
    n = 4
    for k in range(n):
        u = (k + 0.5) / n
        x = shoulder[0] + side * span * u * math.cos(a)
        z = shoulder[2] + span * u * math.sin(a)
        y = shoulder[1] - sweep * u * span * 0.5
        c = chord * (1 - 0.45 * u) if not feathers else chord * (1.05 - 0.2 * u)
        m.append(disc((x, y - c * 0.3, z), (span / n * 0.8, c), membrane or col, part, roll=-side * math.degrees(a), thick=0.8))
    if bones:
        tip = (shoulder[0] + side * span * math.cos(a), shoulder[1] - sweep * span * 0.5, shoulder[2] + span * math.sin(a))
        m += limb(shoulder, tip, 0.6, 0.35, bones, part, step=0.5)


CROW = ramp('#06050A', '#0E0B16', '#181324', '#241C36', '#34284C', '#4A3A6C')
BEAK = ramp('#1A1610', '#2E281E', '#4A4030', '#6A5C44')


def crow(anim, t):
    flap, z, pitch = S(t), 4.0, 0.0
    if anim == 'attack':                             # a dive: wings swept back, beak down
        flap, pitch = -0.2 + 0.4 * S(t * 2), -25 * math.sin(math.pi * t)
    if anim == 'death':
        flap, z = -0.6 + 0.2 * t, 4.0 - 2.5 * ease(t)
    m = [ell((0, 0, z), (2.6, 4.2, 2.4), CROW, 'body', pitch=pitch),
         ell((0, 3.8, z + 1.6), (2.2, 2.2, 2.0), CROW, 'head'),
         limb((0, 5.4, z + 1.4), (0, 8.0, z + 0.8), 0.9, 0.3, BEAK, 'beak', step=0.4),
         disc((0, -5.2, z + 0.3), (2.2, 2.6), CROW, 'tail', pitch=8)]
    for sx in (1, -1):
        m.append(ell((sx * 1.2, 5.0, z + 2.3), 0.55, EMBER, 'eye', glow=True, bias=1.0))
        _wing(m, sx, (sx * 1.8, 0.6, z + 1.0), 8.0, 3.4, flap, CROW, 'wing', sweep=0.6, feathers=1)
    m = turn(m, pitch=pitch, about=(0, 0, z))
    return fall(m, t, 1) if anim == 'death' else m


ICE = ramp('#10162A', '#1E2944', '#2E3E60', '#465C86', '#6884AE', '#98B6D8')
ICE_WING = ramp('#1A2848', '#2E4870', '#4A6E9C', '#78A0C8', '#A8CCE8', '#DAF0FF')


def bat(anim, t):
    flap, z = S(t * (1.5 if anim == 'fly' else 1)), 4.0
    if anim == 'attack':                             # hangs still, wings wide, then flicks them forward (the shards)
        flap = 0.6 if t < 0.5 else 0.6 - 1.4 * ease((t - 0.5) / 0.2) + 0.8 * ease((t - 0.7) / 0.3)
    if anim == 'death':
        flap, z = -0.8, 4 - 2.5 * ease(t)
    m = [ell((0, 0, z), (2.4, 2.6, 3.0), ICE, 'body'),
         ell((0, 1.6, z + 3.0), (2.2, 2.0, 1.9), ICE, 'head')]
    for sx in (1, -1):
        m.append(ell((sx * 1.4, 1.3, z + 5.2), (0.9, 0.6, 1.9), ICE, 'ear', roll=sx * 20))
        m.append(ell((sx * 0.8, 3.3, z + 3.3), 0.5, ramp('#9EF0FF'), 'eye', glow=True, bias=1.0))
        _wing(m, sx, (sx * 1.6, 0.2, z + 1.5), 9.5, 4.6, flap, ICE, 'wing', sweep=0.3, membrane=ICE_WING, bones=ICE)
        m.append(ell((sx * 1.0, -0.6, z - 2.6), (0.5, 0.5, 1.2), ICE, 'foot'))
    return fall(m, t, 1) if anim == 'death' else m


PAPER = ramp('#2A2420', '#4A4038', '#786A5A', '#A8988A', '#D4C6B2', '#F0E6D2')
INKBODY = ramp('#06050A', '#0E0C16', '#1A1626', '#2A2440', '#3E3660')


def moth(anim, t):
    flap, z = S(t * 2), 4.0
    if anim == 'attack':
        flap = S(t * 4) * 1.1
    if anim == 'death':
        flap, z = -0.3, 4 - 2.5 * ease(t)
    m = [ell((0, -1.0, z), (1.6, 3.4, 1.6), INKBODY, 'body'),
         ell((0, 2.6, z + 0.6), (1.6, 1.4, 1.5), INKBODY, 'head')]
    for sx in (1, -1):
        m.append(ell((sx * 0.9, 3.6, z + 1.0), 0.55, ramp('#C8A0FF'), 'eye', glow=True, bias=1.0))
        m += limb((sx * 0.6, 3.2, z + 1.6), (sx * 2.6, 6.2, z + 3.6), 0.35, 0.3, INKBODY, 'antenna', step=0.4)
        for fore, chord, back in ((True, 4.2, 0.0), (False, 3.2, 3.2)):
            a = math.radians(flap * (60 if fore else 50))
            for k in range(3):
                u = (k + 0.5) / 3
                span = 7.5 if fore else 5.5
                c = (sx * (1.2 + span * u * math.cos(a)), 0.6 - back - u * (1.0 if fore else 0.5), z + 0.6 + span * u * math.sin(a))
                m.append(disc(c, (span / 3 * 0.85, chord * (1 - 0.25 * u)), PAPER, 'wing', roll=-sx * math.degrees(a), thick=0.8))
                if k == 1:                          # an ink blot on each wing, like a letter
                    m.append(disc((c[0], c[1] + 0.3, c[2] + 0.5 * math.cos(a)), (1.1, 1.2), INKBODY, 'blot', roll=-sx * math.degrees(a), thick=0.6, bias=0.6))
    return fall(m, t, 1) if anim == 'death' else m


IRON = ramp('#0A0C10', '#161A22', '#242A36', '#343C4C', '#4A5468', '#6A7690')
COLD = ramp('#5AC8E8')
COLDFLAME = ramp('#B8F4FF')
WEED = ramp('#0C1410', '#162418', '#223822', '#30502E', '#46703E')


def lantern(anim, t):
    z = 5.0 + 0.6 * S(t)
    sw = 6 * S(t)
    glare = 0.0
    if anim == 'attack':
        glare = math.sin(math.pi * min(1.0, t * 1.4))
    m = [ell((0, 0, z + 4.6), (3.0, 3.0, 0.9), IRON, 'cap'),
         ell((0, 0, z + 5.8), (1.6, 1.6, 1.0), IRON, 'cap'),
         ell((0, 0, z - 0.4), (3.2, 3.2, 1.0), IRON, 'base'),
         ell((0, 0, z + 2.0), (2.5, 2.5, 2.4), ramp('#4AA8C8'), 'glass', glow=True, bias=-0.3),
         ell((0, 0, z + 1.8 + glare), (1.2 + glare * 0.6, 1.2 + glare * 0.6, 1.8 + glare * 1.2), COLDFLAME, 'eye', glow=True, bias=0.2)]
    for k in range(4):                               # the bars
        a = k / 4 * TAU + math.pi / 4
        m += limb((math.cos(a) * 2.7, math.sin(a) * 2.7, z), (math.cos(a) * 2.7, math.sin(a) * 2.7, z + 4.4), 0.55, 0.55, IRON, 'bar', step=0.5)
    m += limb((0, 0, z + 6.6), (0, 0, z + 8.8), 0.45, 0.45, IRON, 'ring', step=0.4)
    for k in range(3):                               # weed and drips hanging off the base
        a = k / 3 * TAU + 0.5
        m += limb((math.cos(a) * 2.6, math.sin(a) * 2.6, z - 0.8), (math.cos(a) * 2.9 + 0.5 * S(t + k / 3), math.sin(a) * 2.9, z - 3.5 - k * 0.6), 0.5, 0.3, WEED, 'weed', step=0.5)
    m = turn(m, roll=sw * 0.6, about=(0, 0, z + 8.8))
    return fall(m, t, 1) if anim == 'death' else m


MODELS['shadow-crow'] = crow
MODELS['ice-bat'] = bat
MODELS['ink-moth'] = moth
MODELS['drowned-lantern'] = lantern
for _k in ('shadow-crow', 'ice-bat', 'ink-moth', 'drowned-lantern'):
    ANIMS[_k] = FLY


# ---- the snake: a chain of vine coils that slithers in a wave, rears and strikes
VINE = ramp('#080C06', '#121C0E', '#1E2E16', '#2C421E', '#3E5A28', '#567834')
VINE_THORN = ramp('#1A1008', '#3A2412', '#5E3C1E', '#86582C', '#B07C40')


def snake(anim, t):
    n, seg = 16, 1.45
    rear, strike, coil = 0.0, 0.0, 0.0
    if anim == 'attack':
        if t < 0.45:
            rear = ease(t / 0.45)
        elif t < 0.65:
            rear, strike = 1 - ease((t - 0.45) / 0.2) * 0.5, ease((t - 0.45) / 0.2)
        else:
            rear, strike = 0.5 * (1 - ease((t - 0.65) / 0.35)), 1 - ease((t - 0.65) / 0.35)
    amp = 2.2 if anim == 'run' else 1.2
    speed = 1 if anim == 'run' else 0.25
    pts = []
    for i in range(n):
        u = i / (n - 1)                              # 0 the head .. 1 the tail
        y = 9 - i * seg + strike * 5 * (1 - u) ** 2
        x = amp * math.sin(u * 2.6 * math.pi - t * TAU * speed * (2 if anim == 'run' else 1)) * (0.3 + u)
        zz = 1.8 + rear * 6 * max(0.0, 1 - u * 2.6) ** 1.5
        if anim == 'death':
            x, zz = x * (1 - ease(t)) + 3 * math.sin(u * 7) * ease(t), 1.4
        pts.append((x, y, zz))
    m = []
    for i, p in enumerate(pts):
        u = i / (n - 1)
        r = 1.3 + 1.6 * math.sin(math.pi * min(1.0, u * 1.2 + 0.12))
        m.append(ell(p, (r, r * 1.1, r * 0.9), VINE, 'body'))
        if i % 2 == 1 and 0.1 < u < 0.9:
            m.append(ell((p[0] + (1 if i % 4 == 1 else -1) * r * 0.7, p[1], p[2] + r * 0.9), (0.7, 0.7, 1.8), VINE_THORN, 'thorn',
                         roll=(1 if i % 4 == 1 else -1) * 35, bias=-0.2))
    hx, hy, hz = pts[0]
    m.append(ell((hx, hy + 1.6, hz + 0.5), (2.6, 3.2, 1.9), VINE, 'head'))
    for sx in (1, -1):
        m.append(ell((hx + sx * 1.5, hy + 2.8, hz + 1.7), 0.6, EMBER, 'eye', glow=True, bias=1.0))
    if strike > 0.3:
        m.append(ell((hx, hy + 3.6, hz - 0.2), (1.0, 1.2, 0.6 * strike), ramp('#3A0E10', '#7A1E22', '#9A2A2A'), 'mouth', bias=0.6))
    return m


# ---- the crab: a wide shell on six legs, two big claws, eyes on stalks
FOG = ramp('#121620', '#222A38', '#343E50', '#4A566A', '#667488', '#8E9CAE')
FOG_CLAW = ramp('#16141E', '#2A2836', '#403C50', '#585470', '#7A7494', '#A29CB8')


def crab(anim, t):
    z, claw_up, slam, open_ = 4.2, 0.0, 0.0, 0.3
    if anim == 'idle':
        open_ = 0.3 + 0.2 * S(t)
    if anim == 'attack':                             # both claws up and back, then slammed down in front
        if t < 0.45:
            claw_up = ease(t / 0.45)
        elif t < 0.6:
            claw_up, slam = 1 - ease((t - 0.45) / 0.15) * 1.4, ease((t - 0.45) / 0.15)
        else:
            claw_up, slam = -0.4 * (1 - ease((t - 0.6) / 0.4)), 1 - ease((t - 0.6) / 0.4)
        open_ = 0.8 if t < 0.5 else 0.1
    walk = 1.0 if anim == 'run' else 0.0
    m = [ell((0, 0, z), (7.0, 5.0, 3.2), FOG, 'shell'),
         ell((0, 0.6, z + 1.6), (5.4, 3.6, 2.0), FOG, 'shell', bias=-0.4)]
    for sx in (1, -1):
        for k, ly in enumerate((2.0, 0.0, -2.0)):     # legs, scuttling
            ph = t + k / 3 + (0.5 if sx < 0 else 0)
            lift = max(0.0, S(ph)) * 1.8 * walk
            sw = C(ph) * 1.4 * walk
            hip = (sx * 5.6, ly, z - 0.5)
            kneeP = (sx * 9.0, ly + sw * 0.5, z + 2.0 + lift)
            foot = (sx * 10.8, ly + sw, 0.6 + lift * 0.5)
            m += limb(hip, kneeP, 1.0, 0.8, FOG, 'leg', step=0.5) + limb(kneeP, foot, 0.8, 0.45, FOG, 'leg', step=0.5)
        # the claw arm
        sh = (sx * 4.4, 3.6, z + 0.4)
        el = (sx * 6.4, 6.6, z + 1.5 + claw_up * 5 - slam * 2)
        pc = (sx * 5.2, 9.2 - claw_up * 2, z + 1.8 + claw_up * 7 - slam * 4.5)
        m += limb(sh, el, 1.3, 1.2, FOG_CLAW, 'arm', step=0.5) + limb(el, pc, 1.2, 1.5, FOG_CLAW, 'arm', step=0.5)
        m.append(ell((pc[0], pc[1] + 1.4, pc[2]), (2.0, 2.8, 1.7), FOG_CLAW, 'claw'))
        m.append(ell((pc[0] + sx * 0.6, pc[1] + 3.4, pc[2] + 0.9 + open_ * 1.4), (0.9, 1.8, 0.7), FOG_CLAW, 'claw', pitch=20 + open_ * 25))
        m += limb((sx * 1.5, 3.5, z + 2.8), (sx * 1.9, 4.4, z + 5.4), 0.45, 0.4, FOG, 'stalk', step=0.4)
        m.append(ell((sx * 1.9, 4.5, z + 5.9), 0.75, EMBER, 'eye', glow=True, bias=1.0))
    return fall(m, t, 1, z, flip=True) if anim == 'death' else m


# ---- the scorpion: sand and shadow; pincers, eight legs, the tail curled over its back
SAND = ramp('#1A120A', '#33241A', '#4E3826', '#6E5034', '#946E48', '#BC9462')
SAND_DARK = ramp('#0E0A06', '#1E160E', '#2E2216', '#40301E', '#56422A', '#6E5634')


def scorpion_model(SAND=None, SAND_DARK=None, eyer=0.5, glints=False, legk=1.0, segs=7):
    SAND = SAND or globals()['SAND']
    SAND_DARK = SAND_DARK or globals()['SAND_DARK']
    def model(anim, t):
        return _scorpion(anim, t, SAND, SAND_DARK, eyer, glints, legk, segs)
    return model


def _scorpion(anim, t, SAND, SAND_DARK, eyer, glints, legk, segs):
    z, strike, pinch = 3.0, 0.0, 0.3
    if anim == 'attack':
        strike = ease(t / 0.5) if t < 0.5 else 1 - ease((t - 0.5) / 0.5)
        pinch = 0.8 if t < 0.5 else 0.2
    walk = 1.0 if anim == 'run' else 0.0
    m = [ell((0, 0, z), (3.6, 5.2, 2.2), SAND, 'body'),
         ell((0, 4.4, z + 0.3), (2.8, 2.4, 1.8), SAND, 'head')]
    for sx in (1, -1):
        m.append(ell((sx * 1.0, 6.2, z + 1.6), eyer, EMBER, 'eye', glow=True, bias=1.0, roll=sx * -14 if glints else 0))
        if glints:                                   # black glass: a cold glint on the shell
            m.append(ell((sx * 1.6 - 0.8, -1.0 + sx, z + 2.0), (0.9, 0.5, 0.3), ramp('#B8C8E8'), 'glint', glow=True, bias=0.2))
        for k, ly in enumerate((2.6, 0.9, -0.8, -2.5)):
            ph = t * 2 + k / 4 + (0.5 if sx < 0 else 0)
            lift = max(0.0, S(ph)) * 1.4 * walk
            sw = C(ph) * 1.2 * walk
            hip = (sx * 3.0, ly, z - 0.3)
            kn = (sx * 6.0, ly + sw * 0.5, z + 1.6 + lift)
            ft = (sx * 7.4, ly + sw - 0.4, 0.5 + lift * 0.4)
            m += limb(hip, kn, 0.7 * legk, 0.55 * legk, SAND_DARK, 'leg', step=0.5) + limb(kn, ft, 0.55 * legk, 0.35 * legk, SAND_DARK, 'leg', step=0.5)
        sh, el = (sx * 2.2, 5.2, z), (sx * 4.6, 7.8, z + 0.6)
        pc = (sx * 3.4, 10.2 + strike * 0.8, z + 0.8)
        m += limb(sh, el, 0.9, 0.9, SAND, 'arm', step=0.5) + limb(el, pc, 0.9, 1.1, SAND, 'arm', step=0.5)
        m.append(ell((pc[0], pc[1] + 1.0, pc[2]), (1.6, 2.0, 1.1), SAND, 'claw'))
        m.append(ell((pc[0] - sx * 0.8, pc[1] + 2.6, pc[2]), (0.7, 1.4, 0.6), SAND, 'claw', yaw=-sx * (10 + pinch * 30)))
    # the tail: segments arching up and over, the sting striking forward
    for i in range(segs + 1):
        u = i / segs
        ang = math.pi * (0.15 + 0.85 * u) * (1 + strike * 0.35)
        rr = 6.0
        y = -4.6 - rr * math.sin(ang) * 0.9 + strike * u * u * 4
        zz = z + rr * (1 - math.cos(ang)) * 0.95 + 0.5
        m.append(ell((0, y, zz), (1.6 - u * 0.6) * (1 + (legk - 1) * 0.4), SAND, 'tail'))
    m.append(ell((0, y + 1.5, zz - 0.4), (0.7, 1.6, 0.7), ramp('#3A0E10', '#7A1E22', '#C83A2A', '#FF6A3D'), 'sting', pitch=-50))
    return fall(m, t, 1, z + 2, flip=True) if anim == 'death' else m


scorpion = scorpion_model()


# ---- the rot-treant: a small tree of black rot on two root-legs, branch arms with leaves
BARK = ramp('#0A0806', '#18120C', '#261C12', '#36281A', '#4A3824', '#624A30')
LEAF = ramp('#0C1008', '#18200E', '#263216', '#36461E', '#4A5E28', '#627A34')
ROTMOSS = ramp('#1A1A08', '#34320E', '#504C16', '#6E6820')


def treant(anim, t):
    walk = 1.0 if anim == 'run' else 0.0
    sway = S(t) * (2 if anim == 'run' else 1)
    arms_up, slam = 0.0, 0.0
    if anim == 'attack':
        if t < 0.45:
            arms_up = ease(t / 0.45)
        elif t < 0.6:
            arms_up, slam = 1 - ease((t - 0.45) / 0.15) * 1.5, ease((t - 0.45) / 0.15)
        else:
            arms_up, slam = -0.5 * (1 - ease((t - 0.6) / 0.4)), 1 - ease((t - 0.6) / 0.4)
    bob = abs(S(t)) * 1.0 * walk
    z0 = 7 + bob
    m = [ell((0, 0, z0 + 6), (5.0, 4.4, 7.0), BARK, 'trunk', roll=sway),
         ell((0, 0.4, z0 + 1), (5.6, 5.0, 3.0), BARK, 'trunk'),
         ell((0, -0.4, z0 + 14), (7.4, 6.4, 5.0), LEAF, 'crown'),
         ell((-3.6, 0.8, z0 + 12.4), (4.0, 3.6, 3.4), LEAF, 'crown'),
         ell((3.8, -0.6, z0 + 12.8), (4.0, 3.6, 3.4), LEAF, 'crown'),
         ell((1.4, 3.6, z0 + 3.8), (1.6, 0.8, 1.2), ROTMOSS, 'moss', bias=-0.3)]
    for sx in (1, -1):
        m.append(ell((sx * 1.6, 3.9, z0 + 8.4), (0.7, 0.5, 0.9), EMBER, 'eye', glow=True, bias=1.0))
        ph = t + (0.5 if sx < 0 else 0)
        lift = max(0.0, S(ph)) * 2.6 * walk
        sw = C(ph) * 2.6 * walk
        hip = (sx * 2.6, 0, z0)
        ft = (sx * 3.6, sw, 0.8 + lift)
        m += limb(hip, ft, 2.0, 1.6, BARK, 'root', step=0.5)
        for k in (-1, 0, 1):                         # root toes
            m += limb(ft, (ft[0] + sx * 1.2 + k * 1.0, ft[1] + 2.0 + abs(k) * -0.6, 0.6), 1.0, 0.5, BARK, 'root', step=0.5)
        sh = (sx * 4.4, 0.6, z0 + 9)
        el = (sx * 8.0, 2.0 + slam * 2, z0 + 6 + arms_up * 8 - slam * 3)
        hand = (sx * 7.0, 5.0 + slam * 3, z0 + 2 + arms_up * 12 - slam * 6)
        m += limb(sh, el, 1.5, 1.1, BARK, 'arm', step=0.5) + limb(el, hand, 1.1, 0.8, BARK, 'arm', step=0.5)
        for k in range(3):
            m += limb(hand, (hand[0] + sx * (k - 1) * 1.2, hand[1] + 1.8, hand[2] - 1.0 + k * 0.6), 0.6, 0.35, BARK, 'arm', step=0.4)
        m.append(ell((el[0], el[1], el[2] + 1.0), (2.0, 1.8, 1.6), LEAF, 'leaf'))
    return fall(m, t, 1) if anim == 'death' else m


# ---- the shadow scarecrow: rags and straw on a pole, hopping
STRAW = ramp('#3A2A0E', '#6A5018', '#9A7A2A', '#C8A240', '#E8C860', '#FFE89A')
SACK = ramp('#1C1410', '#34261C', '#4E3A2A', '#6A503A', '#8A6C4E')
RAGS = ramp('#0E0A16', '#1E1730', '#2E2346', '#41325E', '#574478')
POLE = ramp('#0C0806', '#1E140C', '#30200E', '#463018', '#5E4222')


def scarecrow(anim, t):
    hop, lean, arms, shake = 0.0, 0.0, 0.0, 0.0
    if anim == 'idle':
        lean = S(t) * 4
    elif anim == 'run':                              # it hops on its pole
        hop = max(0.0, S(t)) * 5
        lean = 6
    elif anim == 'attack':                           # 0 still, 1 sinking, 2 rising, then shudders, straw bristling, arms flung up
        i = int(t * 8 + 0.01)
        shake = [0, 0, 0, 1, -1, 1, -1, 0][i]
        arms = [0, 0, 0.3, 1, 1, 0.8, 0.4, 0][i]
    z = hop
    m = limb((0, 0, z), (0, 0, z + 19), 0.8, 0.8, POLE, 'pole', step=0.6)
    m += limb((-8.5, 0.2, z + 14 + arms * 3), (8.5, 0.2, z + 14 + arms * 3), 0.7, 0.7, POLE, 'bar', step=0.6)
    m.append(ell((0, 0.6, z + 11.5), (4.0, 3.0, 4.6), RAGS, 'coat'))
    m.append(ell((0, 0.6, z + 7.6), (3.4, 2.6, 1.6), RAGS, 'coat', bias=-0.3))
    for sx in (1, -1):
        sl = (sx * 6.0, 0.4, z + 13.8 + arms * 3.4)
        m.append(ell(sl, (3.0, 1.9, 1.7), RAGS, 'sleeve', roll=-sx * arms * 25))
        m.append(ell((sx * 9.0, 0.4, z + 13.6 + arms * 4.4), (1.3, 1.1, 1.4), STRAW, 'straw'))
        m.append(ell((sx * 1.6, 0.6, z + 6.8), (1.0, 1.0, 1.6), STRAW, 'straw'))
    m.append(ell((0, 0.4, z + 19.3), (3.6, 3.4, 3.4), SACK, 'head'))
    m.append(ell((0, 0.2, z + 22.2), (4.4, 4.2, 0.7), STRAW, 'hat'))
    m.append(ell((0, 0.2, z + 23.4), (2.4, 2.3, 1.7), STRAW, 'hat'))
    for sx in (1, -1):
        m.append(ell((sx * 1.3, 3.2, z + 20.0), (0.6, 0.4, 0.6), EMBER, 'eye', glow=True, bias=1.0))
    m.append(ell((0, 3.3, z + 18.4), (1.6, 0.3, 0.3), ramp('#06040A', '#12091A'), 'stitch', bias=0.6))
    if arms > 0.5:                                   # straw bristling out all over
        for k in range(8):
            a = k / 8 * TAU
            m.append(ell((math.cos(a) * 5.2, math.sin(a) * 3.2 + 0.6, z + 11 + math.sin(a * 2) * 2), (0.5, 0.5, 1.6), STRAW, 'bristle',
                         yaw=math.degrees(a), pitch=70))
    m = turn(m, roll=lean + shake * 6, about=(0, 0, z))
    return fall(m, t, 1) if anim == 'death' else m


MODELS['bramble-snake'] = snake
MODELS['fog-crab'] = crab
MODELS['sand-scorpion'] = scorpion
MODELS['rot-treant'] = treant
MODELS['shadow-scarecrow'] = scarecrow
SCALE.update({'shadow-crow': 1.45, 'ice-bat': 1.45, 'ink-moth': 1.6, 'drowned-lantern': 2.2, 'murk-slime': 1.5,
              'cinder-slime': 1.5, 'ink-slime': 1.5, 'bramble-snake': 1.5, 'fog-crab': 1.5, 'sand-scorpion': 1.55,
              'rot-treant': 1.45, 'shadow-scarecrow': 1.55, 'dusk-hare': 1.3})


def build_all():
    """Every shadow, from scratch: the creatures modelled here, and the folk drawn by hand (handdrawn/shades)."""
    from . import lpc_assets, shade_assets
    with open(out('sprites', 'enemies', 'shadows.json'), 'w') as fh:
        json.dump({}, fh)
    lpc_assets.build()
    build()
    shade_assets.build()
    from . import page_data
    page_data.page_data()                            # the page reads shadows.json through page-data.js


# the hand-drawn surfaces the modelled kinds' palettes get (sculpt.render finish 'mats')
FINISH['mats'] = {id(r): k for k, rs in (('bark', (BARK, POLE)), ('leaf', (LEAF, WEED)), ('cloth', (RAGS, SACK)),
                                         ('scale', (FOG, FOG_CLAW, SAND, SAND_DARK, VINE))) for r in rs}
