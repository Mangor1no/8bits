"""The bosses that are not people, modelled in 3D (lib/sculpt.py) like the shadow creatures, drawn in 8 directions.

Each boss is model(anim, t, facing) -> shapes (t in [0, 1) through the animation). `facing` is there for the things
that stay put in the world while the boss turns (the Cinder Golem's anvil, the Magma Drake's Beacon): still() turns
them back. MODELS[boss] = (model, scale, [(anim, frames, ms)]); boss_assets packs them.

The look follows villains-and-bosses.md: violet-black shadow with ember slit eyes, and one clue of the real thing in
its own colours (the Gloomhound's red collar and bell, the Bramblebeast's curly pink tail, the Bog Wyrm's blue toes,
the Avalanche Troll's knitted nightcap, the Magma Drake's tiny red wings, the Echo's six glowing symbols). The Book's
things (the Codex Guardian) are grey-violet with ink instead of smoke.
"""
import math

import numpy as np

from lib.sculpt import Shape, ell, limb, disc, box, cyl, ramp, flat, turn
from .creatures import quad, _bushy, _ears, scorpion_model, S, C, ease, TAU, EMBER, WOLF, BOAR

MODELS = {}
SLIT = (1.1, 0.5, 0.42)                              # the bosses' eyes: slits, not dots


def still(shapes, facing):
    """Shapes placed in the world (x right, y toward the viewer, z up) that must not turn with the boss."""
    f = math.radians(facing)
    F, R = np.array([math.cos(f), math.sin(f)]), np.array([-math.sin(f), math.cos(f)])
    M = np.array([[R[0], R[1], 0], [F[0], F[1], 0], [0, 0, 1]])
    return [Shape(M @ s.c, M @ s.m, s.ramp, s.part, s.glow, s.bias, s.pat) for s in flat(shapes)]


def slits(m, x, y, z, r=SLIT, col=EMBER, tilt=-14, part='eye'):
    for sx in (1, -1):
        m.append(ell((sx * x, y, z), r, col, part, glow=True, bias=1.0, roll=sx * tilt))


def ring(c, axis, rr, r, col, part, n=12, phase=0.0):
    """Spheres in a ring of radius rr round c, in the plane across `axis`."""
    a = np.array(axis, float)
    a /= np.linalg.norm(a)
    u = np.cross(a, [0, 0, 1]) if abs(a[2]) < 0.9 else np.cross(a, [1, 0, 0])
    u /= np.linalg.norm(u)
    v = np.cross(a, u)
    return [ell(tuple(np.array(c) + rr * (math.cos(k / n * TAU + phase) * u + math.sin(k / n * TAU + phase) * v)), r, col, part)
            for k in range(n)]


def _h(x, y, seed):
    h = (x * 374761393 + y * 668265263 + seed * 2246822519) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) / 2 ** 32


def grain(seed=1, dark=0.10, light=0.0):
    """A texture for big flat surfaces (fur, stone, smoke): a few pixels a band darker (or lighter)."""
    return lambda x, y: -1 if _h(x, y, seed) < dark else (1 if _h(x, y, seed + 7) < light else 0)


def wisps(m, base_r, z0, t, col, n=7, h=6.0, part='smoke'):
    """Ragged smoke curling up round the foot of a shadow."""
    for k in range(n):
        a = k / n * TAU + 0.6 * S(t + k / n)
        q = (t * 2 + k * 0.37) % 1
        m.append(ell((math.cos(a) * base_r, math.sin(a) * base_r, z0 + q * h), (1.4 - q, 1.4 - q, 2.2 - q), col, part))


# ---- colours
COLLAR = ramp('#3A0A0E', '#6A141A', '#9A2228', '#C83A3A', '#E85A50')
BELL = ramp('#4A3010', '#8A6018', '#C89A2A', '#F0CC50', '#FFF0A0')
PINK = ramp('#5A2A3A', '#9A4A60', '#D07890', '#F0A0B4', '#FFD0DC')
BRAMBLE = ramp('#06080A', '#0E140E', '#182216', '#24321E', '#34462A', '#4A5E34')
TUSK = ramp('#2A2430', '#4A4458', '#7A7488', '#A8A2B4', '#D0CCD8')
SMOKE = ramp('#0A0810', '#140F20', '#211A32', '#30264A', '#43365F')
MUD = ramp('#0C0A08', '#1A1410', '#2A2018', '#3C2E22', '#52402E', '#6A5440')
MUD_POOL = ramp('#08070A', '#120F12', '#1C1818', '#2A2420', '#3A3228')
SALAMANDER = ramp('#10204A', '#1E3A7A', '#3060B0', '#5090E0', '#90C4FF')
SNOW = ramp('#2A2E48', '#4A5478', '#7484A8', '#A8B8D4', '#D4E0F0', '#F4F8FF')
SNOW_SHADE = ramp('#0E0A16', '#1E1730', '#2E2346', '#41325E', '#574478', '#7A6A9C')
CAP_RED = ramp('#3A0C10', '#6A1A1E', '#A02A2A', '#D04A3A', '#F07A5A')
CAP_CREAM = ramp('#4A4030', '#8A7C60', '#C8BC98', '#ECE2C4', '#FFF8E4')
IRON_DARK = ramp('#050508', '#0C0C12', '#16161E', '#22222C', '#30303E', '#444456')
LAVA = ramp('#FF8A3D')
LAVA_HOT = ramp('#FFD27A')
STEEL = ramp('#1A1C22', '#34383F', '#585E66', '#8A9098', '#C0C6CC', '#E8ECF0')
HOTSTEEL = ramp('#3A1408', '#7A2A10', '#C84A18', '#FF8A3D', '#FFC070')
ANVIL = ramp('#08080C', '#14141A', '#22222A', '#32323C', '#464652')
BASALT = ramp('#0A0606', '#180C0A', '#26140E', '#361C12', '#4A2818', '#62361E')
WINGRED = ramp('#3A0808', '#701414', '#B02420', '#E04A34', '#FF8A5A')
STONE = ramp('#1A1820', '#2E2C36', '#46444E', '#62606A', '#828088', '#A6A4AA')
BEACON = ramp('#FF8A3D')
ROTBLACK = ramp('#06040A', '#0E0A14', '#1A1424', '#281E36')
BOOK = ramp('#2A2436', '#463C58', '#625478', '#8A7AA8', '#AC9CC8', '#D0C4E4')
INK = ramp('#040306', '#0A080E', '#141018', '#201A26', '#2E2636')
PAGE = ramp('#5A5048', '#8A8070', '#B8AE9A', '#DCD4C0', '#F4EEE0')
VIOLET = ramp('#C8A0FF')
WOOD = ramp('#0C0806', '#1A120C', '#2A1C12', '#3A2818', '#4E3620', '#66482A')
CANVAS = ramp('#1C1828', '#2E2840', '#463E5A', '#625878', '#857AA0', '#AAA0C4')
PATCH = ramp('#0E1A3A', '#1A2E66', '#2A4A98', '#4070C8', '#6A98E8')
HAND = ramp('#14101E', '#2A2140', '#3E3260', '#56477E', '#74649E')
OAK_BARK = ramp('#1A120A', '#33241A', '#4E3826', '#6A4E34', '#8A6844', '#A88458')
OAK_LEAF = ramp('#0E200E', '#1E3A16', '#2E5420', '#44702C', '#62923A', '#88B44E')
OAK_FACE = ramp('#3A2A1C', '#5E4630', '#846648', '#A88660', '#C8A87C')
AMBER = ramp('#FFB050')
GOLD = ramp('#FFE08A')
THORNMOTHER = ramp('#06050A', '#0E0B14', '#18131F', '#241C2E', '#33283F', '#463854')
SORROW = ramp('#2A2436', '#463C58', '#625478', '#8A7AA8', '#AC9CC8')
SYMBOLS = [ramp('#FFE08A'), ramp('#8AE07A'), ramp('#6AE0E0'), ramp('#A8D8FF'), ramp('#FF9A4A'), ramp('#E8F0FF')]


# ---- colours
HOUND_FUR = ramp('#07060C', '#110D1C', '#1C162C', '#2A2040', '#3A2D56', '#4E3E70')
HOUND_DEEP = ramp('#050409', '#0B0814', '#141020', '#1E1830', '#2A2142', '#382C56')
BOAR_FUR = ramp('#08060C', '#130F1C', '#1E182C', '#2C2240', '#3C3056', '#504070')
COLLAR = ramp('#3A0A0E', '#6A141A', '#9A2228', '#C83A3A', '#E85A50')
BELL = ramp('#4A3010', '#8A6018', '#C89A2A', '#F0CC50', '#FFF0A0')
PINK = ramp('#5A2A3A', '#9A4A60', '#D07890', '#F0A0B4', '#FFD0DC')
BRAMBLE = ramp('#030503', '#080C06', '#0E160C', '#162212', '#203018', '#2C3E20')
TUSK = ramp('#2A2430', '#4A4458', '#7A7488', '#A8A2B4', '#D0CCD8')
SMOKE = ramp('#06050A', '#0E0B16', '#181324', '#241C36', '#33284A', '#45385F')
WYRM = ramp('#06050A', '#0E0B12', '#18131C', '#241C28', '#322636', '#433446')
POOL = ramp('#040306', '#09070C', '#100C14', '#18121E', '#221A2A')
SALAMANDER = ramp('#10204A', '#1E3A7A', '#3060B0', '#5090E0', '#90C4FF')
SNOW = ramp('#2A2E48', '#4A5478', '#7484A8', '#A8B8D4', '#D4E0F0', '#F4F8FF')
TROLL = ramp('#08060E', '#120E1C', '#1E182E', '#2C2442', '#3C3258', '#524674')
CAP_RED = ramp('#3A0C10', '#6A1A1E', '#A02A2A', '#D04A3A', '#F07A5A')
CAP_CREAM = ramp('#4A4030', '#8A7C60', '#C8BC98', '#ECE2C4', '#FFF8E4')
GOLEM = ramp('#040406', '#0A0A0E', '#121218', '#1C1C24', '#282832', '#383844')
LAVA = ramp('#FF8A3D')
LAVA_HOT = ramp('#FFD27A')
STEEL = ramp('#1A1C22', '#34383F', '#585E66', '#8A9098', '#C0C6CC', '#E8ECF0')
HOTSTEEL = ramp('#3A1408', '#7A2A10', '#C84A18', '#FF8A3D', '#FFC070')
ANVIL = ramp('#08080C', '#14141A', '#22222A', '#32323C', '#464652', '#5E5E6C')
BASALT = ramp('#060404', '#100808', '#1C0E0A', '#2A160E', '#3A2014', '#4E2C1A')
WINGRED = ramp('#3A0808', '#701414', '#B02420', '#E04A34', '#FF8A5A')
STONE = ramp('#1A1820', '#2E2C36', '#46444E', '#62606A', '#828088', '#A6A4AA')
WALLSTONE = ramp('#121016', '#24222A', '#38363E', '#4E4C54', '#68666C', '#868488')
BEACON = ramp('#FF8A3D')
ROTBLACK = ramp('#06040A', '#0E0A14', '#1A1424', '#281E36')
BOOK = ramp('#2A2436', '#463C58', '#625478', '#8A7AA8', '#AC9CC8', '#D0C4E4')
COVER = ramp('#100C16', '#1E1828', '#2E263C', '#40364F', '#544868')
INK = ramp('#030205', '#08060C', '#100C16', '#1A1422', '#261E30', '#342A42')
PAGE = ramp('#5A5048', '#8A8070', '#B8AE9A', '#DCD4C0', '#F4EEE0')
VIOLET = ramp('#C8A0FF')
WOOD = ramp('#0A0706', '#16100C', '#221812', '#302218', '#402E20', '#523C2A')
CANVAS = ramp('#0E0C16', '#1C1828', '#2A2438', '#3A3250', '#4E4468', '#665A84')
PATCH = ramp('#0E1A3A', '#1A2E66', '#2A4A98', '#4070C8', '#6A98E8')
HAND = ramp('#0E0B16', '#1E1830', '#2E2446', '#40345E', '#56487A')
IRONW = ramp('#0A0C10', '#161A22', '#242A36', '#343C4C', '#4A5468')
OAK_BARK = ramp('#1A120A', '#33241A', '#4E3826', '#6A4E34', '#8A6844', '#A88458')
OAK_LEAF = ramp('#0E200E', '#1E3A16', '#2E5420', '#44702C', '#62923A', '#88B44E')
OAK_FACE = ramp('#3A2A1C', '#5E4630', '#846648', '#A88660', '#C8A87C')
AMBER = ramp('#FFB050')
GOLD = ramp('#FFE08A')
THORNMOTHER = ramp('#05040A', '#0C0A12', '#16121E', '#221A2C', '#30263C', '#42344F')
SORROW = ramp('#2A2436', '#4A405C', '#6A5C80', '#8E80A6', '#B0A4C6')
SYMBOLS = [ramp('#FFE08A'), ramp('#8AE07A'), ramp('#6AE0E0'), ramp('#A8D8FF'), ramp('#FF9A4A'), ramp('#E8F0FF')]
MOUTH = ramp('#1A0608', '#3A0E10', '#5A1418', '#7A1E22')
DARK = ramp('#020204', '#06050A')


def _compact(p, facing):
    """A long beast seen from the front or the back is drawn shorter, as a hand-drawn front view would be (a long
    body foreshortened up the screen reads as a pill)."""
    k = 0.62 + 0.38 * abs(math.cos(math.radians(facing)))
    return dict(p, len=p['len'] * k)


# ---- Gloomhound Alpha: a huge smoke wolf; a frayed red collar with a bell
def _collar(hy, hz, hr, z, L):
    a = np.array((0, L * 0.4, z + 2.5))
    b = np.array((0, hy - hr * 0.5, hz - hr * 0.3))
    c = a + (b - a) * 0.6
    res = ring(c, b - a, 3.6, 0.8, COLLAR, 'collar', 16)
    res.append(ell(tuple(c + np.array((0, 2.6, -3.4))), 1.3, BELL, 'bell'))
    res += limb(tuple(c + np.array((1.6, 1.6, -3.0))), tuple(c + np.array((2.2, 2.0, -4.8))), 0.45, 0.3, COLLAR, 'collar', step=0.4)
    return res


def _ruff(z, L, bw, bh, pitch):
    """Ragged smoke-fur along its back and round its chest."""
    res = []
    for k in range(6):                               # a shaggy hackle over the shoulders, swept back
        y = L * (0.42 - k * 0.07)
        res.append(ell((0, y, z + bh * 0.9 - k * 0.15), (bw * 0.55, 2.2, 1.6), HOUND_DEEP, 'fur', pitch=-30))
    for k in range(5):                               # the chest ruff
        x = (k - 2) * 1.8
        res.append(ell((x, L * 0.55, z - bh * 0.35 + abs(k - 2) * 0.5), (1.6, 1.6, 2.6), HOUND_DEEP, 'fur', pitch=20))
    return res


HOUND = dict(WOLF, len=21, legh=7, bw=6.0, bh=5.2, neck=2.0, headz=5.0, head=4.6, snout=2.2, snoutl=3.6, stride=4.6,
             legr=(2.7, 1.5), paw=1.8, fur=HOUND_FUR, mane=HOUND_DEEP, tail=_bushy(HOUND_DEEP, 1.3, -0.4, 2.6),
             head_parts=_ears(HOUND_FUR, h=3.6, w=1.7, spread=2.4, tilt=16), eyer=SLIT, eyetilt=-16, neck_parts=_collar, wrap=_ruff)


def gloomhound(anim, t, facing):
    return quad(_compact(HOUND, facing), anim, t)


MODELS['gloomhound'] = (gloomhound, 2.35, [('idle', 8, 120), ('run', 6, 90), ('howl', 6, 110), ('attack', 8, 70)])


# ---- Bramblebeast: a huge boar wrapped in black brambles; a curly pink tail
def _bramble_wrap(z, L, bw, bh, pitch):
    res = []
    for k, y in enumerate((L * 0.3, L * 0.02, -L * 0.28)):
        for j in range(30):
            a = j / 30 * TAU
            x, zz = math.cos(a) * (bw + 0.4), math.sin(a) * (bh + 0.3)
            if zz < -bh * 0.6:
                continue
            res.append(ell((x, y + math.sin(a * 3 + k) * 1.2, z + zz), 0.75, BRAMBLE, 'bramble'))
            if j % 5 == k % 5:                      # a thorn sticking out of the bramble
                res.append(ell((x * 1.2, y, z + zz * 1.2), (0.45, 0.45, 1.7), BRAMBLE, 'thorn',
                               roll=-math.degrees(math.atan2(x, zz))))
    for k in range(8):                               # a ridge of thorns along the spine
        y = L * (0.4 - k * 0.11)
        res.append(ell((0, y, z + bh + 1.4 - abs(k - 3.5) * 0.2), (0.8, 0.8, 2.6), BRAMBLE, 'thorn', pitch=-30))
    return res


def _curly(z, L, tw, roll):
    pts = [(0.9 * math.cos(k * 0.9) + tw * 0.2, -L * 0.62 - 0.6 * k, z + 1.5 + 0.9 * math.sin(k * 0.9)) for k in range(8)]
    return [ell(p, 0.65, PINK, 'tail') for p in pts]


def _tusks(hy, hz, hr, jaw):
    res = []
    for sx in (1, -1):
        res += limb((sx * 2.2, hy + hr + 1.6, hz - hr * 0.6), (sx * 4.0, hy + hr + 3.8, hz + 1.4), 1.3, 0.5, TUSK, 'tusk', step=0.4)
        res.append(ell((sx * 2.8, hy - 0.6, hz + hr * 0.75), (1.4, 0.8, 1.8), BOAR_FUR, 'ear', roll=sx * 30))
    return res


BEAST = dict(BOAR, len=24, legh=6.0, bw=8.0, bh=6.6, head=6.6, snout=3.4, snoutl=3.4, snoutdrop=1.2, legr=(3.3, 2.5),
             fur=BOAR_FUR, mane=BOAR_FUR, muzzle=BOAR_FUR, eye=(2.4, 1.8, 1.0), eyer=SLIT, eyetilt=-16, eyecol=EMBER,
             head_parts=_tusks, tail=_curly, wrap=_bramble_wrap, extra=None)


def bramblebeast(anim, t, facing):
    return quad(_compact(BEAST, facing), anim, t)


MODELS['bramblebeast'] = (bramblebeast, 2.0, [('idle', 6, 130), ('run', 6, 85), ('gore', 9, 80)])


# ---- Sandshade Scorpion: a giant scorpion of black glass and sand
GLASS = ramp('#030408', '#080A10', '#10131C', '#1A1F2E', '#2A3248', '#4A5878')
GLASS_LEG = ramp('#020306', '#06080E', '#0C0F18', '#141A26', '#222A3C', '#36425E')
_sandshade = scorpion_model(GLASS, GLASS_LEG, eyer=SLIT, glints=True, legk=1.8, segs=12)


def sandshade(anim, t, facing):
    return _sandshade({'walk': 'run'}.get(anim, anim), t)


MODELS['sandshade-scorpion'] = (sandshade, 2.6, [('idle', 6, 140), ('walk', 8, 80), ('attack', 8, 75)])


WYRM_HEAD = ramp('#0A0810', '#18141E', '#28202E', '#3A2E40', '#4E4056', '#685670')


# ---- Bog Wyrm: a huge serpent of mud and shadow rising from its pool; small blue salamander toes
def bog_wyrm(anim, t, facing):
    rear, strike, jaw = 0.0, 0.0, 0.0
    sway = S(t) if anim == 'idle' else 0.0
    if anim == 'snap':
        if t < 0.45:
            rear = ease(t / 0.45)
        elif t < 0.6:
            q = ease((t - 0.45) / 0.15)
            rear, strike, jaw = 1 - q, q, q
        else:
            q = ease((t - 0.6) / 0.4)
            strike, jaw = 1 - q, 1 - q
        jaw = max(jaw, rear * 0.6)
    m = [disc((0, 0, 0.3), (13, 11), POOL, 'pool', thick=0.6)]
    for h, (a0, big) in enumerate(((2.3, 1.0), (3.6, 0.8), (0.9, 0.7))):     # coils humping out of the mud behind
        for k in range(7):
            u = k / 6
            a = a0 + (u - 0.5) * 0.9
            rr = 9 - h
            z = 4.5 * big * math.sin(math.pi * u) - 0.8
            m.append(ell((math.cos(a) * rr, math.sin(a) * rr * 0.8 - 2, z), 3.0 * big, WYRM, 'coil', pat=grain(h)))
            if k == 3:
                m.append(ell((math.cos(a) * rr, math.sin(a) * rr * 0.8 - 2, z + 3 * big), (0.6, 1.8, 2.2), SMOKE, 'fin', yaw=math.degrees(a)))
    n = 14
    pts = []
    for i in range(n):                               # the neck: up out of the pool and over toward Lio
        u = i / (n - 1)
        y = -1 + u * (6 + strike * 9 - rear * 5) + sway * 0.8 * u
        z = 1.5 + 20 * math.sin(u * math.pi * 0.62) * (1 + rear * 0.15) - strike * 9 * u * u
        x = 1.6 * math.sin(u * 3 + t * TAU) * (1 - u) + sway * 1.2 * u
        pts.append((x, y, z))
        m.append(ell((x, y, z), 4.8 - 1.6 * u, WYRM, 'neck', pat=grain(3)))
        if i % 2 == 0 and 0 < i < n - 2:            # fins down its back
            m.append(ell((x, y - 3.4 + u, z + 2.0), (0.6, 1.6, 2.2), SMOKE, 'fin', pitch=-30))
    hx, hy, hz = pts[-1]
    i0 = len(m)
    m.append(ell((hx, hy + 3.6, hz + 0.6), (6.2, 5.8, 2.8), WYRM_HEAD, 'head'))      # a broad flat salamander head
    m.append(ell((hx, hy + 4.4, hz - 1.4 - jaw * 2.2), (5.6, 5.2, 1.5), WYRM, 'jaw', pitch=jaw * 16))
    if jaw > 0.1:
        m.append(ell((hx, hy + 4.6, hz - 0.6 - jaw * 0.9), (4.6, 4.4, 0.4 + jaw * 1.0), MOUTH, 'mouth', bias=-0.3))
    slits(m, 2.8, hy + 7.4, hz + 2.2, (1.7, 0.6, 0.55))
    for sx in (1, -1):                               # the frilly gills
        for k in range(3):
            m += limb((hx + sx * 5.0, hy + 2.4, hz + 0.8), (hx + sx * (7.6 + k * 0.5), hy + 0.8 - k * 1.3, hz + 3.0 - k * 1.8), 0.7, 0.45, SMOKE, 'gill', step=0.5)
    m[i0:] = turn(m[i0:], pitch=-strike * 25 + rear * 20, about=(hx, hy, hz))
    for sx in (1, -1):                               # the blue toes, gripping the rim of the pool
        fx, fy = sx * 7.0, 8.0
        m.append(ell((fx, fy - 2.2, 1.6), (2.4, 3.2, 1.7), WYRM, 'arm'))
        for k in (-1, 0, 1):
            m.append(ell((fx + k * 1.4, fy + 1.0, 0.8), (0.65, 1.0, 0.6), SALAMANDER, 'toe'))
    return m


MODELS['bog-wyrm'] = (bog_wyrm, 2.6, [('idle', 8, 130), ('snap', 8, 80)])


# ---- Avalanche Troll: a mountain of snow and shadow with arms; a knitted nightcap
def avalanche_troll(anim, t, facing):
    walk = 1.0 if anim == 'walk' else 0.0
    lift, throw = 0.0, 0.0
    if anim == 'throw':                              # the snowball up over its head, then hurled forward
        if t < 0.5:
            lift = ease(t / 0.5)
        elif t < 0.62:
            lift, throw = 1 - ease((t - 0.5) / 0.12), ease((t - 0.5) / 0.12)
        else:
            throw = 1 - ease((t - 0.62) / 0.38)
    sway = S(t) * 3 * walk + S(t) * 0.5 * (1 - walk)
    bob = abs(S(t)) * 1.2 * walk
    z0 = 4 + bob
    m = [ell((0, -1, z0 + 10), (11, 9, 10), TROLL, 'body', roll=sway, pat=grain(2)),            # the shadow mountain, hunched
         ell((0, -4, z0 + 16), (9, 6.5, 5.0), SNOW, 'snow', roll=sway),                       # snow on its back
         ell((-5, -2, z0 + 18), (4.5, 4.0, 3.0), SNOW, 'snow'), ell((5, -3, z0 + 17.5), (4.5, 4.0, 3.0), SNOW, 'snow'),
         ell((2, -8, z0 + 9), (3.0, 2.6, 2.4), STONE, 'rock'), ell((-6, -7, z0 + 5), (2.4, 2.2, 2.0), STONE, 'rock')]
    hx, hy, hz = 0, 7 + throw * 1.5, z0 + 17 - throw
    m.append(ell((hx, hy, hz), (4.6, 4.2, 4.0), TROLL, 'head'))                   # the head, thrust forward
    m.append(ell((hx, hy + 2.6, hz - 1.6), (3.4, 2.0, 1.8), TROLL, 'jaw'))
    slits(m, 1.8, hy + 3.6, hz + 0.6, (1.0, 0.5, 0.45))
    for sx in (1, -1):                               # two blunt tusks of ice
        m.append(ell((sx * 1.8, hy + 4.0, hz - 1.4), (0.5, 0.5, 1.0), SNOW, 'tooth', pitch=-20))
    for k in range(6):                               # the nightcap: red and cream rings, flopping over to one side, a bobble
        u = k / 5
        c = (hx + u * 3.6 + sway * 0.2, hy - 1.0 - u * 2.6, hz + 3.0 + 3.0 * math.sin(u * 2.4))
        m.append(ell(c, (3.9 - 2.6 * u, 3.7 - 2.4 * u, 1.4), CAP_RED if k % 2 == 0 else CAP_CREAM, 'cap'))
    m.append(ell((hx + 4.8 + sway * 0.2, hy - 4.0, hz + 2.6), 1.4, CAP_CREAM, 'cap'))
    for sx in (1, -1):
        ph = t + (0.5 if sx < 0 else 0)
        sw = C(ph) * 3 * walk
        m.append(ell((sx * 6, sw - 1, 2.8 + max(0.0, S(ph)) * 1.5 * walk), (3.8, 4.2, 3.2), TROLL, 'leg'))
        sh = (sx * 10, 3, z0 + 14)
        el = (sx * 14, 5 - lift * 4 + throw * 3, z0 + 9 + lift * 11 - throw * 2)
        fist = (sx * (12 - lift * 8), 9 - lift * 6 + throw * 8 - sw * 0.5, 3.2 + lift * 24 - throw * 6 + walk * max(0.0, S(ph + 0.5)) * 2)
        m += limb(sh, el, 4.0, 3.2, TROLL, 'arm', step=0.8) + limb(el, fist, 3.2, 3.0, TROLL, 'arm', step=0.8)
        m.append(ell(fist, (3.9, 3.7, 3.3), TROLL, 'fist'))
        m.append(ell((sh[0], sh[1] - 1, sh[2] + 3.0), (3.6, 3.4, 2.0), SNOW, 'snow'))
    if lift > 0.15 or 0 < throw < 0.5:              # the snowball it throws (gone once thrown: the game flies it)
        m.append(ell((0, 9 - lift * 7 + throw * 8, 3.2 + lift * 26 - throw * 6 + 2), 5.0 * min(1.0, lift + throw), SNOW, 'ball'))
    return m


MODELS['avalanche-troll'] = (avalanche_troll, 2.3, [('idle', 6, 160), ('walk', 8, 130), ('throw', 8, 90)])


# ---- Cinder Golem: black iron and lava hammering an empty anvil, half-made swords round it
def _swords():
    res = []
    for x, y, a in ((-17, 6, -14), (-13, 13, 10), (15, 11, 18), (19, 2, -8), (-5, 17, 22)):
        hot = (x + y) % 3 == 0
        res.append(box((x, y, 5), (1.0, 0.3, 4.6), HOTSTEEL if hot else STEEL, 'blade', roll=a * 0.5))
        res.append(box((x + a * 0.04, y, 9.8), (2.2, 0.5, 0.45), ANVIL, 'guard', roll=a * 0.5))
        res.append(cyl((x + a * 0.06, y, 11.4), (0.45, 0.45, 1.3), WOOD, 'grip', roll=a * 0.5))
    return res


def cinder_golem(anim, t, facing):
    up, slam = 0.0, 0.0
    if anim == 'slam':
        if t < 0.45:
            up = ease(t / 0.45)
        elif t < 0.58:
            up, slam = 1 - ease((t - 0.45) / 0.13), ease((t - 0.45) / 0.13)
        else:
            slam = 1 - ease((t - 0.58) / 0.42) * 0.8
    br = S(t) * 0.4
    hot = anim == 'slam' and 0.45 < t < 0.75
    glow = LAVA_HOT if hot else LAVA
    z0 = 8
    lean = slam * 10
    m = [box((0, 0, z0 + 11 + br), (8.5, 5.5, 6.5), GOLEM, 'chest', pitch=-lean),
         box((0, 0.5, z0 + 3), (6.5, 4.5, 3.0), GOLEM, 'hips'),
         ell((0, 0, z0 + 6.5), (6.0, 4.2, 3.0), GOLEM, 'belly'),
         box((0, 3.5 + lean * 0.2, z0 + 19.5 + br), (3.4, 3.2, 3.0), GOLEM, 'head', pitch=-lean)]
    m.append(box((0, 6.8 + lean * 0.2, z0 + 20 + br), (2.4, 0.3, 0.5), glow, 'eye', glow=True, bias=0.3))
    m.append(box((0, 5.6 + lean * 0.2, z0 + 21.6 + br), (3.8, 1.6, 0.9), GOLEM, 'brow', pitch=-lean))
    for x, z, a, w in ((-4, 13, 25, 2.8), (3, 10, -35, 2.4), (5, 15, 55, 2.0), (-2, 8, -10, 2.2), (0.5, 16.5, 80, 1.8), (-6, 9, 70, 1.6)):
        m.append(box((x, 5.6, z0 + z + br), (w, 0.3, 0.35), glow, 'crack', glow=True, bias=0.3, yaw=0, roll=0, pitch=0) if False else
                 Shape((x, 5.6, z0 + z + br), np.array([[math.cos(math.radians(a)) * w, 0, -math.sin(math.radians(a)) * 0.4],
                                                        [0, 0.3, 0], [math.sin(math.radians(a)) * w, 0, math.cos(math.radians(a)) * 0.4]]).T,
                       glow, 'crack', True, 0.3, None, 'box'))
    for sx in (1, -1):
        m.append(box((sx * 10, 0.5, z0 + 16 + br), (3.4, 4.0, 3.0), GOLEM, 'shoulder', roll=-sx * 12))
        for dy, w in ((-1.6, 2.2), (1.2, 1.6)):     # molten seams split the shoulder slab
            m.append(box((sx * 10.3, 0.5 + dy, z0 + 18.9 + br), (w, 0.35, 0.3), glow, 'crack', glow=True, bias=0.2, roll=-sx * 12))
        m.append(box((sx * 10.6, 0.5, z0 + 18.9 + br), (0.35, 2.6, 0.3), glow, 'crack', glow=True, bias=0.2, roll=-sx * 12))
        m += limb((sx * 4, 1, z0 + 2), (sx * 5.5, 2, 3.0), 3.4, 3.2, GOLEM, 'leg', step=0.8)
        m.append(box((sx * 5.5, 3.2, 1.6), (3.2, 4.4, 1.6), GOLEM, 'foot'))
    m += limb((-10, 1, z0 + 14), (-12, 5, z0 + 6), 3.0, 2.8, GOLEM, 'arm', step=0.8)
    m.append(box((-12, 6.5, z0 + 4.5), (2.8, 2.8, 2.8), GOLEM, 'fist'))
    hand = (7, 10 - up * 8 + slam * 4, z0 + 10 + up * 16 - slam * 6)
    m += limb((10, 1, z0 + 14), hand, 3.0, 2.8, GOLEM, 'arm', step=0.8)
    m.append(box(hand, (2.8, 2.8, 2.8), GOLEM, 'fist'))
    ang = -30 + up * 140 - slam * 60                 # the haft's tilt: down at the anvil, up behind the head
    a = math.radians(ang)
    head = (hand[0] - 2, hand[1] + math.cos(a) * 9, hand[2] + math.sin(a) * 9)
    m.append(cyl(tuple((np.array(hand) + np.array(head)) / 2), (0.8, 0.8, 4.6), WOOD, 'haft', pitch=90 - ang))
    m.append(box(head, (4.2, 2.4, 2.6), ANVIL, 'hammer', pitch=-ang))
    if hot:                                          # sparks off the anvil
        for k in range(7):
            q = k / 7 * TAU
            m.append(ell((math.cos(q) * 5, 14 + math.sin(q) * 3, 9 + (k % 3) * 2), 0.7, LAVA_HOT, 'spark', glow=True))
    world = [box((0, 15, 2.5), (3.6, 2.2, 2.5), ANVIL, 'anvil'), box((0, 15, 5.6), (6.6, 3.0, 1.0), ANVIL, 'anvil'),
             box((-7.6, 15, 5.8), (1.8, 1.6, 0.6), ANVIL, 'anvil'), box((0, 15, 0.6), (5.0, 3.6, 0.6), ANVIL, 'anvil')] + _swords()
    return m + still(world, facing)


MODELS['cinder-golem'] = (cinder_golem, 2.3, [('idle', 6, 140), ('slam', 8, 90)])


DRAKE_HEAD = ramp('#100806', '#241008', '#3E1C0E', '#5C2C14', '#7E401C', '#A65A28')


# ---- Magma Drake: a dragon of molten rock and shadow coiled round the Ember Beacon; tiny red wings
def magma_drake(anim, t, facing):
    rear, blow = 0.0, 0.0
    if anim == 'breath':
        if t < 0.45:
            rear = ease(t / 0.45)
        elif t < 0.6:
            rear, blow = 1 - ease((t - 0.45) / 0.15), ease((t - 0.45) / 0.15)
        else:
            blow = 1 - ease((t - 0.6) / 0.4)
    sway = S(t) if anim == 'idle' else 0.0
    pulse = 0.5 + 0.5 * S(t * 2)
    m = []
    for k in range(24):                              # the coil, wound round the Beacon's foot
        a = -math.pi * 0.5 + k / 24 * TAU * 1.05
        rr = 9.5 - k * 0.08
        c = (math.cos(a) * rr, math.sin(a) * rr * 0.9, 3.4 + k * 0.12)
        m.append(ell(c, 3.8 - k * 0.06, BASALT, 'coil'))
        if k % 2 == 0:                               # lava glowing between the plates
            m.append(ell((c[0] * 1.27, c[1] * 1.27, c[2] + 1.6), (0.9, 0.9, 0.5), LAVA, 'crack', glow=True, bias=0.5))
            m.append(ell((c[0], c[1], c[2] + 3.6), (0.8, 1.3, 1.6), BASALT, 'spine', yaw=math.degrees(a)))
    for k in range(6):                               # the tail tip
        m.append(ell((-9 + k * 1.2, -6 - k * 1.4, 2.0), 2.2 - k * 0.3, BASALT, 'coil'))
    n = 11
    pts = []
    for i in range(n):                               # the neck rising from the front of the coil
        u = i / (n - 1)
        y = 8 + u * (4 - rear * 6 + blow * 6) + sway * 0.6 * u
        z = 4 + 18 * math.sin(u * math.pi * 0.55) + rear * 3 * u - blow * 4 * u * u
        x = sway * 1.2 * u
        pts.append((x, y, z))
        m.append(ell((x, y, z), 3.6 - 1.2 * u, BASALT, 'neck'))
        if i % 2:
            m.append(ell((x, y - 2.4, z + 2.2), (0.6, 1.4, 1.9), BASALT, 'spine', pitch=-35))
            m.append(ell((x, y + 2.6 - u, z - 1.0), (1.4, 0.5, 0.6), LAVA, 'crack', glow=True, bias=0.4))
    hx, hy, hz = pts[-1]
    i0 = len(m)
    m.append(ell((hx, hy + 2.8, hz + 0.8), (4.6, 5.2, 3.4), DRAKE_HEAD, 'head'))
    m.append(ell((hx, hy + 7.6, hz - 0.1), (3.0, 4.0, 1.9), DRAKE_HEAD, 'snout'))
    m.append(ell((hx, hy + 6.8, hz - 1.9 - blow * 2.0), (2.8, 3.9, 1.0), BASALT, 'jaw', pitch=blow * 18))
    m.append(ell((hx, hy + 7.0, hz - 1.15 - blow * 1.0), (2.9, 3.6, 0.25), LAVA, 'crack', glow=True, bias=0.2))
    for sx in (1, -1):                               # two swept horns
        m += limb((hx + sx * 2.6, hy + 0.6, hz + 3.0), (hx + sx * 4.6, hy - 3.6, hz + 6.4), 1.1, 0.35, TUSK, 'horn', step=0.4)
    if blow > 0.15 or rear > 0.5:
        k = max(blow, (rear - 0.5) * 0.8)
        m.append(ell((hx, hy + 7.4, hz - 1.0 - k * 0.8), (2.0, 3.0, 0.5 + k * 0.9), LAVA_HOT, 'fire', glow=True, bias=0.4))
    slits(m, 2.2, hy + 5.4, hz + 2.3, (1.5, 0.55, 0.5))
    for sx in (1, -1):                               # spines swept back (not horns)
        m += limb((hx + sx * 2.2, hy + 1.6, hz + 2.6), (hx + sx * 3.4, hy - 3.2, hz + 4.0), 0.9, 0.3, BASALT, 'spine', step=0.4)
    m[i0:] = turn(m[i0:], pitch=rear * 30 - blow * 20, about=(hx, hy, hz))
    wz = pts[4][2]
    for sx in (1, -1):                               # the tiny red wings: the clue
        flap = 0.35 + 0.3 * S(t * 2)
        a = math.radians(flap * 50)
        base = (sx * 2.6, pts[4][1] - 1.4, wz + 1.4)
        tip = (sx * (2.6 + 6.0 * math.cos(a)), pts[4][1] - 3.0, wz + 1.4 + 6.0 * math.sin(a))
        m += limb(base, tip, 0.6, 0.35, WINGRED, 'wing', step=0.4)
        for f in range(3):
            u = (f + 1) / 3.5
            m.append(disc((base[0] + (tip[0] - base[0]) * u, base[1] - 1.4 - f * 0.4, base[2] + (tip[2] - base[2]) * u - 0.6),
                          (1.6, 1.8 - f * 0.3), WINGRED, 'wing', roll=-sx * math.degrees(a), thick=0.5))
    world = [cyl((0, -1, 6), (3.6, 3.6, 6.0), STONE, 'beacon'), cyl((0, -1, 12.6), (4.8, 4.8, 0.8), STONE, 'beacon'),
             cyl((0, -1, 13.3), (3.4, 3.4, 0.4), ramp('#FF8A3D') if pulse > 0.5 else ramp('#E06A2A'), 'flame', glow=True, bias=0.3)]
    return m + still(world, facing)


MODELS['magma-drake'] = (magma_drake, 2.6, [('idle', 8, 130), ('breath', 8, 90)])


# ---- Echo of the Last Night: a vast shadow rising in the council hall; six carved symbols glowing in it
def echo(anim, t, facing):
    sweep = 0.0
    if anim == 'attack':
        sweep = ease(t / 0.45) if t < 0.45 else 1 - ease((t - 0.45) / 0.55)
    rise = S(t) * 0.8
    g = grain(5, 0.08)
    m = [ell((0, 0, 5), (12, 10, 6.5), SMOKE, 'body', pat=g),                         # spreading out over the floor
         ell((0, 0, 14 + rise * 0.5), (9.5, 7.0, 10), SMOKE, 'body', pat=g),
         ell((0, 0, 24 + rise), (10.5, 7.0, 7.5), SMOKE, 'body', pat=g),
         ell((0, 1.0, 33.5 + rise), (5.6, 5.0, 5.2), SMOKE, 'head'),
         ell((0, -1.4, 36 + rise), (6.0, 5.2, 4.6), SMOKE, 'hood', pitch=-20),
         ell((0, 4.2, 33 + rise), (4.0, 1.6, 3.6), DARK, 'face', bias=0.4)]
    slits(m, 1.7, 5.8, 33.6 + rise, (1.2, 0.5, 0.45))
    for k in range(6):                               # the six symbols, in an arc on its breast
        a = math.radians(-55 + k * 22)
        m.append(ell((math.sin(a) * 7.0, 6.6 * math.cos(a * 0.8), 25 + math.cos(a) * 2.6 + rise), (1.0, 0.5, 1.0), SYMBOLS[k],
                     'symbol', glow=True, bias=1.2))
    for sx in (1, -1):
        sh = (sx * 10, 0.5, 28 + rise)
        el = (sx * (15 - sweep * 3), 3 + sweep * 9, 21 + sweep * 6)
        hand = (sx * (13 - sweep * 10), 7 + sweep * 13, 10 + sweep * 3)
        m.append(ell(sh, (4.0, 4.0, 3.6), SMOKE, 'shoulder'))
        m += limb(sh, el, 3.2, 2.4, SMOKE, 'arm', step=0.8) + limb(el, hand, 2.4, 1.6, SMOKE, 'arm', step=0.8)
        for k in range(3):
            m += limb(hand, (hand[0] + sx * (k - 1) * 1.8, hand[1] + 2.8, hand[2] - 2.6), 0.8, 0.4, SMOKE, 'arm', step=0.5)
    wisps(m, 11, 2, t, SMOKE, 10, 9)
    return m


MODELS['echo'] = (echo, 2.5, [('idle', 8, 140), ('attack', 8, 80)])


# ---- Thornwall Sentinel: a guardian of woven thorns and wall stones, riddled with black rot
def thornwall(anim, t, facing):
    reach, slam = 0.0, 0.0
    if anim == 'attack':
        reach = ease(t / 0.45) if t < 0.45 else 1 - ease((t - 0.45) / 0.55)
    if anim == 'slam':
        if t < 0.45:
            reach = ease(t / 0.45) * 0.6
        elif t < 0.58:
            reach, slam = 0.6 * (1 - ease((t - 0.45) / 0.13)), ease((t - 0.45) / 0.13)
        else:
            slam = 1 - ease((t - 0.58) / 0.42)
    sway = S(t) * 0.6
    m = []
    for row in range(5):                             # the wall stones, stacked in courses: its body
        n = 3 if row < 4 else 2
        for col in range(n):
            x = (col - (n - 1) / 2) * 6.6 + (row % 2 - 0.5) * 1.4
            z = 2.8 + row * 5.4 - slam * row * 0.4
            m.append(box((x, 0, z), (3.1, 4.2, 2.5), WALLSTONE, 'stone', yaw=((row * 7 + col * 13) % 7 - 3), roll=((row + col) % 3 - 1) * 2))
    for k in range(22):                              # thorn vines woven through it
        a = k * 0.8
        m.append(ell((math.sin(a) * 9.6, 4.4 * math.cos(a * 0.7), 2 + k * 1.15), 1.1, BRAMBLE, 'vine'))
        if k % 2:
            m.append(ell((math.sin(a) * 11.2, 4.9 * math.cos(a * 0.7), 2.4 + k * 1.15), (0.4, 0.4, 1.7), BRAMBLE, 'thorn', roll=math.sin(a) * 60))
    for x, z in ((-5, 8), (4, 14), (-2, 19.5), (6, 4)):                 # black rot eating the stones
        m.append(ell((x, 4.3, z), (2.2, 0.6, 1.8), ROTBLACK, 'rot', bias=0.6))
    hz = 29 - slam * 2
    m.append(ell((0, 1, hz + sway * 0.3), (5.0, 4.4, 4.2), BRAMBLE, 'head'))
    for k in range(8):                               # a crown of thorns
        a = k / 8 * TAU
        m.append(ell((math.cos(a) * 4.2, math.sin(a) * 3.6 + 1, hz + 3.6), (0.6, 0.6, 2.6), BRAMBLE, 'thorn', pitch=math.sin(a) * 30, roll=-math.cos(a) * 30))
    slits(m, 1.8, 5.0, hz + 0.6, (1.2, 0.5, 0.45))
    for sx in (1, -1):
        sh = (sx * 10.5, 1, 21)
        el = (sx * (16 - reach * 4), 4 + reach * 8, 15 + reach * 8 - slam * 6)
        hand = (sx * (13 - reach * 8), 8 + reach * 14 + slam * 4, 8 + reach * 8 - slam * 8)
        m.append(box((sh[0], sh[1], sh[2] + 1.5), (3.4, 3.8, 2.6), WALLSTONE, 'stone', roll=-sx * 10))
        m += limb(sh, el, 2.6, 2.0, BRAMBLE, 'arm', step=0.7) + limb(el, hand, 2.0, 1.6, BRAMBLE, 'arm', step=0.7)
        for k in range(4):
            m.append(ell((hand[0] + sx * (k - 1.5) * 1.2, hand[1] + 2.4, hand[2] - 1), (0.45, 0.45, 2.0), BRAMBLE, 'claw', pitch=-60))
    for sx in (-1, 0, 1):                            # roots into the ground
        m += limb((sx * 6, 2, 1.5), (sx * 10, 7, 0.5), 1.8, 1.0, BRAMBLE, 'root', step=0.6)
    return m


MODELS['thornwall'] = (thornwall, 2.3, [('idle', 8, 140), ('attack', 8, 80), ('slam', 8, 85)])


# ---- The Codex Guardian: a giant of ink and loose pages, Book-style grey-violet; an open book for a chest
def codex(anim, t, facing):
    throw = 0.0
    if anim == 'attack':
        throw = ease(t / 0.45) if t < 0.45 else 1 - ease((t - 0.45) / 0.55)
    z0 = 5 + 0.6 * S(t)
    m = [ell((0, -0.5, z0 + 12), (8.5, 6.0, 10), INK, 'body', pat=grain(8, 0.08)),
         ell((0, -0.5, z0 + 22), (10, 6.0, 4.6), INK, 'shoulders')]
    for sx in (1, -1):                               # the open book on its breast: two covers and the pages between
        m.append(box((sx * 4.4, 5.0, z0 + 15), (4.4, 0.7, 5.8), COVER, 'cover', yaw=sx * 18))
        m.append(box((sx * 4.0, 5.9, z0 + 15), (3.8, 0.5, 5.2), PAGE, 'pages', yaw=sx * 14))
        for k in range(3):                           # writing on the pages
            m.append(box((sx * 4.0, 6.5, z0 + 17.5 - k * 2.2), (2.6, 0.1, 0.25), INK, 'writing', yaw=sx * 14, bias=0.4))
    m.append(box((0, 4.6, z0 + 15), (0.8, 0.8, 5.8), COVER, 'spine'))
    m += [ell((0, 0.5, z0 + 28), (4.6, 4.2, 4.4), BOOK, 'head'),                   # a grey-violet head, hooded in ink
          ell((0, -1.0, z0 + 30), (5.2, 4.6, 3.8), INK, 'hood', pitch=-18)]
    for sx in (1, -1):
        m.append(ell((sx * 1.7, 4.4, z0 + 28.4), (1.1, 0.5, 0.45), VIOLET, 'eye', glow=True, bias=1.0, roll=sx * -12))
    for k in range(6):                               # ink dripping off its hem into points (it floats)
        a = k / 6 * TAU + 0.3
        m += limb((math.cos(a) * 6.0, math.sin(a) * 4.2, z0 + 3), (math.cos(a) * 4.0, math.sin(a) * 2.8, z0 - 4 - (k % 2) * 2 - S(t + k / 6)), 1.6, 0.5, INK, 'drip', step=0.6)
    for sx in (1, -1):
        sh = (sx * 10, 0, z0 + 22)
        el = (sx * 14, 2 + throw * 4, z0 + 15 + throw * 8)
        hand = (sx * (12 - throw * 5), 5 + throw * 10, z0 + 9 + throw * 12)
        m.append(ell(sh, (3.6, 3.6, 3.2), BOOK, 'shoulder'))
        m += limb(sh, el, 2.6, 2.2, INK, 'arm', step=0.7) + limb(el, hand, 2.2, 1.8, INK, 'arm', step=0.7)
        for k in range(3):                           # fingers of ink, tipped with pages
            m += limb(hand, (hand[0] + sx * (k - 1) * 1.6, hand[1] + 2.6, hand[2] - 2), 0.7, 0.4, INK, 'arm', step=0.5)
    for k in range(8):                               # loose pages circling it (flung out in the attack)
        a = k / 8 * TAU + t * TAU * 0.5
        rr = 14 + throw * 6
        m.append(box((math.cos(a) * rr, math.sin(a) * rr * 0.8, z0 + 10 + 6 * math.sin(a * 2 + t * TAU)), (1.6, 2.1, 0.12), PAGE, 'page',
                     yaw=math.degrees(a), pitch=35 * math.sin(a + t * 3), roll=20))
    return m


MODELS['codex'] = (codex, 2.3, [('idle', 8, 120), ('attack', 8, 80)])


# ---- Gloom Colossus: a silent shadow giant
def colossus(anim, t, facing):
    up, slam = 0.0, 0.0
    if anim == 'attack':
        if t < 0.45:
            up = ease(t / 0.45)
        elif t < 0.58:
            up, slam = 1 - ease((t - 0.45) / 0.13), ease((t - 0.45) / 0.13)
        else:
            slam = 1 - ease((t - 0.58) / 0.42)
    br = S(t) * 0.6
    g = grain(11, 0.07)
    m = [ell((0, 0, 3), (10, 8, 4), SMOKE, 'base', pat=g)]
    for sx in (1, -1):                               # legs: columns of smoke
        m += limb((sx * 4.5, 0, 3), (sx * 4.2, 0.5, 16), 3.8, 4.2, SMOKE, 'leg', step=0.9)
    m += [ell((0, 0, 19), (8.5, 5.6, 5), SMOKE, 'hips', pat=g),
          ell((0, 0, 28 + br), (11.5, 7, 8.5), SMOKE, 'chest', pitch=slam * 12, pat=g),
          ell((0, 2 + slam * 3, 38.5 + br - slam * 2), (3.8, 3.6, 4.0), SMOKE, 'head'),
          ell((0, 5.0 + slam * 3, 38 + br - slam * 2), (2.6, 1.0, 2.2), DARK, 'face', bias=0.4)]
    slits(m, 1.3, 5.9 + slam * 3, 38.8 + br - slam * 2, (0.9, 0.45, 0.45))
    for sx in (1, -1):
        sh = (sx * 11.5, 0, 33 + br)
        lift = up if sx > 0 else 0
        sl = slam if sx > 0 else 0
        el = (sx * 15.5, 2 + lift * 4 + sl * 6, 24 + lift * 18 - sl * 8)
        hand = (sx * (14.5 - lift * 4), 4 + lift * 4 + sl * 14, 11 + lift * 34 - sl * 10)
        m.append(ell(sh, (4.6, 4.4, 4.2), SMOKE, 'shoulder', pat=g))
        m += limb(sh, el, 3.6, 3.0, SMOKE, 'arm', step=0.9) + limb(el, hand, 3.2, 3.0, SMOKE, 'arm', step=0.9)
        m.append(ell(hand, (3.4, 3.2, 3.6), SMOKE, 'hand'))
        for k in range(3):                           # smoke rising off its shoulders
            q = (t + k / 3 + (0.5 if sx < 0 else 0)) % 1
            m.append(ell((sh[0] + (k - 1) * 1.5, sh[1], sh[2] + 4 + q * 7), (1.5 - q, 1.5 - q, 2.2 - q), SMOKE, 'smoke'))
    wisps(m, 9, 1, t, SMOKE, 9, 7)
    return m


MODELS['colossus'] = (colossus, 2.6, [('idle', 8, 150), ('attack', 8, 90)])


# ---- The Lost Caravan: a ghost wagon pulled by nothing, hands reaching from inside; patched blue jackets
def caravan(anim, t, facing):
    roll_ = t * TAU * (1 if anim == 'walk' else 0)
    rock = S(t * 2) * (1.5 if anim == 'walk' else 0.4)
    lurch = 0.0
    if anim == 'attack':
        lurch = ease(t / 0.45) if t < 0.45 else 1 - ease((t - 0.45) / 0.55)
    m = [box((0, 0, 7.5), (6.6, 12, 1.6), WOOD, 'bed'),
         box((6.4, 0, 9.6), (0.5, 12, 1.4), WOOD, 'board'), box((-6.4, 0, 9.6), (0.5, 12, 1.4), WOOD, 'board'),
         ell((0, 0, 12.6), (7.0, 12.8, 7.6), CANVAS, 'cover')]
    for y in (-6, 0, 6):                             # the hoops under the canvas
        m.append(cyl((0, y, 12.6), (7.25, 7.8, 0.45), CANVAS, 'hoop', pitch=90))
    for x, y, z in ((6.9, -3, 15), (6.0, 7, 18), (-6.8, 3, 15.5), (-4.2, -8, 19)):     # patched with blue jacket cloth
        m.append(box((x, y, z), (0.4, 1.6, 1.4), PATCH, 'patch', bias=0.6, roll=-math.degrees(math.atan2(x, z - 12)) * 0.5))
    m.append(ell((0, 12.4, 12.6), (5.4, 0.6, 5.8), DARK, 'dark', bias=0.3))       # the dark inside
    slits(m, 1.8, 13.0, 14, (0.9, 0.4, 0.45))
    for k in range(4):                               # hands reaching out of the front
        a = k / 4
        reach = 0.4 + 0.6 * (0.5 + 0.5 * S(t + a)) + lurch
        base = ((a - 0.4) * 8, 12.5, 11 + (k % 2) * 4)
        tip = (base[0] * 1.4 + S(t + a) * 1.2, 13.5 + reach * 7, base[2] + 2 - k % 2 * 4 + lurch * 3)
        m += limb(base, tip, 1.4, 1.1, PATCH if k == 1 else HAND, 'arm', step=0.5)
        m.append(ell(tip, (1.6, 1.4, 1.2), HAND, 'hand'))
        for f in range(3):
            m.append(ell((tip[0] + (f - 1) * 0.8, tip[1] + 1.5, tip[2] + 0.4), (0.4, 1.1, 0.4), HAND, 'hand', pitch=20))
    for sx in (1, -1):                               # shafts with nothing between them
        m.append(cyl((sx * 2.8, 17, 5.8), (0.55, 0.55, 5.5), WOOD, 'shaft', pitch=-75))
        for wy in (-8, 8):
            m.append(cyl((sx * 7.6, wy, 5), (5.0, 5.0, 0.7), WOOD, 'wheel', roll=90))
            m.append(cyl((sx * 8.4, wy, 5), (1.3, 1.3, 0.6), IRONW, 'hub', roll=90))
            for s_ in range(3):                      # spokes, turning
                a = roll_ + s_ * math.pi / 3
                m.append(box((sx * 8.35, wy, 5), (0.2, 4.2, 0.35), IRONW, 'spoke', pitch=math.degrees(a), bias=0.2))
    m = turn(m, pitch=lurch * 10 + rock * 0.6, roll=rock, about=(0, -8, 0))
    wisps(m, 9, 0.5, t, SMOKE, 6, 4)
    return m


MODELS['caravan'] = (caravan, 2.6, [('idle', 8, 120), ('walk', 8, 100), ('attack', 8, 80)])


# ---- The Thornmother: a towering tangle of black thorns with a sorrowful face; amber sparks; cleansed, Old Mother Oak
def thornmother(anim, t, facing):
    if anim == 'cleansed':
        return mother_oak(t)
    lash, slam, weep = 0.0, 0.0, 0.0
    if anim == 'lash':
        lash = ease(t / 0.45) if t < 0.45 else max(-0.4, 1 - 2.2 * ease((t - 0.45) / 0.3)) * (1 - ease(max(0.0, (t - 0.75) / 0.25)))
    if anim == 'slam':
        if t < 0.45:
            lash = ease(t / 0.45) * 0.8
        elif t < 0.58:
            lash, slam = 0.8 * (1 - ease((t - 0.45) / 0.13)), ease((t - 0.45) / 0.13)
        else:
            slam = 1 - ease((t - 0.58) / 0.42)
    if anim == 'weep':
        weep = math.sin(math.pi * t)
    sway = S(t) * 0.8
    m = []
    for k in range(5):                               # thick vines twisting up into her body
        a0 = k / 5 * TAU
        for i in range(14):
            u = i / 13
            a = a0 + u * 2.4
            rr = 6.5 * (1 - u) + 3.0
            m.append(ell((math.cos(a) * rr, math.sin(a) * rr * 0.8, 1 + u * 26 + sway * u), 1.9 - u * 0.5, THORNMOTHER, 'vine'))
            if i % 3 == 1:
                m.append(ell((math.cos(a) * (rr + 1.6), math.sin(a) * (rr + 1.6) * 0.8, 1.5 + u * 26), (0.4, 0.4, 1.6 + weep * 1.4),
                             THORNMOTHER, 'thorn', roll=math.degrees(math.cos(a)) * 0.8, pitch=-math.degrees(math.sin(a)) * 0.8))
    m.append(ell((0, 0, 17 + sway * 0.6), (6.0, 5.2, 9.0), THORNMOTHER, 'body'))
    hz = 30 - weep * 2.5 + sway
    m.append(ell((0, -0.5, hz), (6.4, 5.0, 6.0), THORNMOTHER, 'crown'))
    for k in range(9):                               # the tangle round her face, swept back from it
        a = k / 9 * TAU
        m.append(ell((math.cos(a) * 6, math.sin(a) * 4.0 - 1.6, hz + 3 + math.sin(a * 2) * 1.5), (2.2, 2.2, 2.6), THORNMOTHER, 'crown'))
        m.append(ell((math.cos(a) * 8.6, math.sin(a) * 5.6 - 1.6, hz + 4), (0.5, 0.5, 2.6), THORNMOTHER, 'thorn',
                     roll=-math.cos(a) * 55, pitch=math.sin(a) * 55))
    m.append(ell((0, 4.4, hz - 0.4 - weep), (3.9, 1.4, 4.4), SORROW, 'face', pitch=-weep * 20, bias=0.6))     # the pale sorrowful face
    for sx in (1, -1):                               # eyes slanting down at the outer ends, a mouth turned down
        m.append(ell((sx * 1.7, 5.7, hz + 0.8 - weep), (1.0, 0.35, 0.4), EMBER, 'eye', glow=True, bias=1.6, roll=sx * 22))
        m.append(ell((sx * 0.8, 5.7, hz - 2.6 - weep), (0.85, 0.3, 0.3), ramp('#140E1C', '#241A30'), 'mouth', bias=1.6, roll=-sx * 25))
        if anim == 'weep':                           # tears of sap
            m.append(ell((sx * 1.9, 5.8, hz - 0.6 - weep * 2), (0.35, 0.3, 0.6), AMBER, 'tear', glow=True, bias=1.8))
    for k in range(7):                               # amber sparks among the thorns
        a = k * 2.1 + t * TAU * 0.3
        m.append(ell((math.cos(a) * 7.5, math.sin(a) * 5, 6 + (k * 3.7) % 22), 0.6, AMBER, 'spark', glow=True, bias=1.0))
    for sx in (1, -1):                               # the vine arms: one lashes (the right), both slam
        lk = lash if (sx > 0 or anim == 'slam') else 0.0
        sh = (sx * 6, 0.5, 23)
        el = (sx * (12 - lk * 3), 2 + lk * 6 + slam * 6, 22 + lk * 8 - slam * 10)
        hand = (sx * (13 - lk * 9), 4 + lk * 10 + slam * 12, 14 + lk * 10 - slam * 12)
        if anim == 'lash' and sx > 0 and t > 0.45:  # the whip out in front
            hand = (sx * 2, 6 + 14 * max(0.0, 1 - lk), 8)
        m += limb(sh, el, 2.0, 1.6, THORNMOTHER, 'arm', step=0.6) + limb(el, hand, 1.6, 0.9, THORNMOTHER, 'arm', step=0.6)
        m.append(ell(hand, (0.6, 0.6, 2.4), THORNMOTHER, 'thorn', pitch=-50))
    for k in range(6):                               # roots
        a = k / 6 * TAU + 0.3
        m += limb((math.cos(a) * 5, math.sin(a) * 4, 2), (math.cos(a) * 11, math.sin(a) * 9, 0.6), 1.6, 0.8, THORNMOTHER, 'root', step=0.6)
    return m


def mother_oak(t):
    """Old Mother Oak: the tree she was, green and kind, swaying, gold sparks drifting off."""
    sway = S(t) * 1.0
    m = [ell((0, 0, 9), (5.0, 4.4, 9.5), OAK_BARK, 'trunk'), ell((0, 0, 2.5), (6.4, 5.6, 3.0), OAK_BARK, 'trunk')]
    for k in range(5):
        a = k / 5 * TAU + 0.3
        m += limb((math.cos(a) * 4, math.sin(a) * 3.4, 2), (math.cos(a) * 9, math.sin(a) * 7.5, 0.6), 1.6, 0.8, OAK_BARK, 'root', step=0.6)
    for sx in (1, -1):
        m += limb((sx * 3, 0, 16), (sx * 9, 0.5, 23), 2.0, 1.2, OAK_BARK, 'branch', step=0.6)
    for x, y, z, r in ((0, 0, 28, 9), (-8, 1, 24, 6), (8, -1, 24.5, 6), (-4, -3, 32, 6), (5, 2, 31, 6)):
        m.append(ell((x + sway * (z / 30), y, z), (r, r * 0.85, r * 0.75), OAK_LEAF, 'leaves'))
    m.append(ell((0, 4.3, 12), (3.0, 0.6, 3.4), OAK_FACE, 'face', bias=0.3))
    for sx in (1, -1):                               # closed, smiling eyes and a smile
        m.append(ell((sx * 1.3, 4.9, 13), (0.8, 0.3, 0.25), ramp('#2A1C10', '#3A2A1C'), 'eye', bias=0.8, roll=-sx * 20))
    m.append(ell((0, 4.9, 10.6), (1.1, 0.3, 0.3), ramp('#2A1C10', '#3A2A1C'), 'mouth', bias=0.8))
    for k in range(6):
        q = (t + k / 6) % 1
        m.append(ell((math.cos(k * 2.3) * 9, math.sin(k * 2.3) * 7, 8 + q * 26), 0.6, GOLD, 'spark', glow=True))
    return m


MODELS['thornmother'] = (thornmother, 2.5, [('idle', 8, 130), ('lash', 9, 80), ('slam', 9, 85), ('weep', 9, 110), ('cleansed', 12, 140)])


# ---- the Shade Sentinel, cleansed: a heap of rusty empty armour, Aldric's journal on top
RUST = ramp('#120C0A', '#241814', '#3A2820', '#523A2C', '#6E5038', '#8E6A4A')
RUSTSTEEL = ramp('#101014', '#1E1E24', '#32323A', '#4A4A54', '#646470', '#848490')
JOURNAL = ramp('#2A1608', '#4A2A12', '#6E441E', '#94602C', '#B8803C')


def armour_heap(facing):
    """The Shade Sentinel, cleansed: its empty armour fallen in a heap, rusted, Aldric's journal on top."""
    m = [box((0, 0, 2.6), (6.0, 3.2, 2.6), RUSTSTEEL, 'plate', pitch=-60, yaw=15),              # the breastplate, tipped back
         box((-0.4, -1.5, 2.2), (5.0, 2.6, 2.0), RUST, 'plate', pitch=-60, yaw=15),
         ell((-7, 3, 2.2), (3.2, 2.8, 2.2), RUSTSTEEL, 'pauldron', roll=40),
         ell((7, -1, 2.4), (3.2, 2.8, 2.2), RUSTSTEEL, 'pauldron', roll=-35),
         cyl((4, 7.5, 3.4), (3.2, 3.2, 3.2), RUSTSTEEL, 'helm', roll=80, yaw=20),               # the helm on its side
         ell((4, 7.5, 3.4), (3.3, 3.3, 3.0), RUSTSTEEL, 'helm', roll=80, yaw=20),
         box((5.4, 10.4, 3.6), (1.8, 0.3, 0.45), ramp('#06040A', '#100C14'), 'visor', bias=0.6, yaw=20),
         cyl((-4, -7, 1.6), (1.6, 1.6, 4.2), RUSTSTEEL, 'greave', pitch=90, yaw=30),
         cyl((-8, -2, 1.3), (1.3, 1.3, 3.0), RUSTSTEEL, 'greave', pitch=90, yaw=-50),
         box((0, 0.5, 5.4), (2.6, 2.0, 0.6), JOURNAL, 'journal', yaw=-20),
         box((0.2, 0.5, 6.05), (2.2, 1.7, 0.12), PAGE, 'page', yaw=-20),
         box((-1.5, -8.0, 0.6), (8.5, 0.6, 0.3), STEEL, 'sword', yaw=-20),
         box((-8.6, -5.4, 0.8), (0.6, 2.4, 0.5), RUST, 'guard', yaw=-20)]
    return still(m, facing)


# ---- the hand-drawn surfaces each palette gets (sculpt.render finish 'mats')
MATS = {id(r): k for k, rs in (('fur', (HOUND_FUR, HOUND_DEEP, BOAR_FUR, TROLL)),
                               ('rock', (GOLEM, STONE, WALLSTONE, ANVIL)),
                               ('scale', (WYRM, WYRM_HEAD, BASALT, SALAMANDER, DRAKE_HEAD, GLASS, GLASS_LEG)),
                               ('bark', (BRAMBLE, THORNMOTHER, WOOD, OAK_BARK)),
                               ('smoke', (SMOKE,)),
                               ('cloth', (CANVAS, COVER, HAND)), ('leaf', (OAK_LEAF,))) for r in rs}
