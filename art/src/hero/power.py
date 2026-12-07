"""Rank power: the hero's attacks grow stronger-looking with every rank.

The weapon sheets are the same for every rank, so the power is its own layer, drawn by the game
over the attack. Three kinds, all in the rank's own light (the colours of its aura, main-cast.md):

  * a melee / release overlay per weapon and rank (art/sprites/hero/power/<weapon>/<rank>.png):
    the hero sheet's grid, filled on the attack and run-attack rows only. It wraps the weapon's own
    slash arcs, cracks, muzzle sparks and casting flashes in a glow and throws off the rank's
    particles, which drift on for a frame or two after the arc fades. Drawn last, over weapon front.
  * a projectile trail per rank (art/sprites/fx/rank/<rank>-trail.png): 16 rows (directions, as
    the projectile sheets) x 4 frames, 64 x 64, the projectile's HEAD at the centre. Drawn under
    any of the hero's projectiles, so the shot itself stays the class's own.
  * a hit overlay per rank (art/sprites/fx/rank/<rank>-hit.png): 64 x 64, played once over the
    impact (or a melee hit), centred on the hit point.

Wick is the plain attack: no layers. Each rank after it adds something, and the step to a new
aura rank (Blaze) is the biggest:

  Spark       a few hearth-orange sparks
  Flame       a warm glow round the arc, more sparks, a short warm trail
  Blaze       an orange glow, embers rising, a flame ring on the hit
  Torch       a double glow, flame tongues licking up, a crown of fire on the hit
  Flickering  violet light and ember shards that flicker on and off, lightning on the hit
  Beacon      white-gold light, rays and gold motes, light pillars on the hit
  Keeper      white light with motes in all six Beacon colours, a six-point star on the hit
"""
import math
import random
import zlib

from PIL import Image

from hero.outfits import RANKS
from hero.figure import SIX
from effects import projectiles
from effects.projectiles import Frame, at, px, vec, fade, disc, ring, line, sparkle, star

POWER = {
    'Wick': dict(lvl=0),
    'Spark': dict(lvl=1, cols=('#FFF0C0', '#FFB060', '#E07A3A'), glow=1, motes=4, kind='spark'),
    'Flame': dict(lvl=2, cols=('#FFF6C8', '#FFC060', '#F08A40'), glow=1, motes=6, kind='spark'),
    'Blaze': dict(lvl=3, cols=('#FFF0C0', '#F8B060', '#C8602E'), glow=1, motes=6, kind='ember'),
    'Torch': dict(lvl=4, cols=('#FFE8A0', '#FFA040', '#E8603A'), glow=2, motes=7, kind='flame'),
    'Flickering': dict(lvl=5, cols=('#F0E0FF', '#B48CFF', '#6A4AB8'), glow=2, motes=6, kind='crackle',
                       ember=('#FFC080', '#FF8A3D')),
    'Beacon': dict(lvl=6, cols=('#FFF3C4', '#FFD45A', '#C8962A'), glow=2, motes=7, kind='rays'),
    'Keeper': dict(lvl=7, cols=('#FFFFFF', '#FFE68A', '#E8B848'), glow=2, motes=10, kind='prism'),
}
# Game feel per rank (suggested; tune in play): how long a hit freezes, how far the camera shakes,
# how big the damage numbers pop.
FEEL = {'Wick': (0, 0, 1.0), 'Spark': (20, 0, 1.0), 'Flame': (30, 1, 1.05), 'Blaze': (40, 1, 1.1),
        'Torch': (50, 2, 1.15), 'Flickering': (50, 2, 1.15), 'Beacon': (60, 2, 1.2), 'Keeper': (70, 3, 1.25)}
POWER_RANKS = [r for r in RANKS if POWER[r]['lvl']]
TRAIL_FRAMES, HIT_FRAMES, SIZE = 4, 7, 64


def _seed(*key):
    return zlib.crc32(repr(key).encode())


def _rgba(c, a=255):
    return projectiles.rgba(c, a)


# ---------------------------------------------------------------------------
# Melee / release overlay
# ---------------------------------------------------------------------------
def _particle(kind, rng, q, out, rk):
    """A new particle at q flying out along `out` (unit), of the rank's kind."""
    P = POWER[rk]
    c = P['cols']
    if kind == 'crackle' and rng.random() < 0.4:
        kind, c = 'shard', P['ember'] + P['ember'][-1:]
    v = (out[0] * 1.2, out[1] * 1.2 - (0.8 if kind in ('ember', 'flame') else 0.3))
    col = rng.choice(SIX) if kind == 'prism' else c[rng.randrange(2)]
    return dict(kind=kind, q=q, v=v, age=0, life=2 + (kind in ('ember', 'flame', 'prism')), col=col,
                out=out, seed=rng.random())


def _draw_particle(cells, pt, rk):
    c = POWER[rk]['cols']
    x, y = pt['q']
    k, age = pt['kind'], pt['age']
    dim = 1 - age / (pt['life'] + 1)
    a = int(255 * (0.55 + 0.45 * dim))
    put = lambda q, col, al=a: cells.__setitem__(px(q), _rgba(col, al))
    if k == 'spark':
        put((x, y), c[0])
        put((x - pt['v'][0] * 0.7, y - pt['v'][1] * 0.7), c[1])
        put((x - pt['v'][0] * 1.4, y - pt['v'][1] * 1.4), c[2], a // 2)
    elif k == 'ember':
        put((x, y), pt['col'])
        if age == 0:
            put((x + 1, y), c[2])
    elif k == 'flame':          # a tongue licking upward: tip bright, root deep
        h = 3 if age == 0 else 2
        for j in range(h):
            put((x, y - j), (c[2], c[1], c[0])[min(2, j)])
        if age == 0:
            put((x - 1, y), c[2], a // 2)
            put((x + 1, y), c[2], a // 2)
    elif k == 'crackle':        # a short zigzag of violet lightning out from the arc
        if age:
            put((x, y), c[2], a // 2)
            return
        q = (x, y)
        o = pt['out']
        for j in range(4):
            side = 1 if (j + int(pt['seed'] * 10)) % 2 else -1
            nq = at(q, o, 1.6, side * 1.0)
            line(cells, q, nq, _rgba(c[0] if j < 2 else c[1], a))
            q = nq
    elif k == 'shard':
        put((x, y), pt['col'])
        put((x + 1, y - 1), POWER[rk]['ember'][1], a // 2)
    elif k == 'rays':           # a ray of light pointing out from the arc
        if age:
            put((x, y), c[1], a // 2)
            return
        o = pt['out']
        for j in range(4):
            put(at((x, y), o, j), c[0] if j < 2 else c[1], a - j * 40)
    elif k == 'prism':
        if age == 0 and pt['seed'] < 0.4:
            sparkle(cells, (x, y), 1, _rgba(c[0], a), _rgba(pt['col'], a))
        else:
            put((x, y), pt['col'])


def melee_overlay(seq, rk, seed=0, solid=None):
    """seq: the weapon's effect pixels per frame of one action and direction, [{(x, y): rgba}];
    solid: the hero's own pixels per frame (the outer glow keeps off him, so his face stays clear).
    Returns the rank's overlay per frame, [{(x, y): rgba}], same coordinates."""
    P = POWER[rk]
    if not P['lvl']:
        return [{} for _ in seq]
    rng = random.Random(_seed(rk, seed))
    parts, got = [], []
    for i, E in enumerate(seq):
        cells = {}
        flick_off = P['kind'] == 'crackle' and i % 2 == 1
        if E:
            g = P['glow'] - (1 if flick_off else 0)
            # the glow: rings of soft light round the effect, never over it
            if g > 0:
                ring_cells = {}
                for (x, y) in E:
                    for dx in range(-g, g + 1):
                        for dy in range(-g, g + 1):
                            q = (x + dx, y + dy)
                            if q in E:
                                continue
                            dd = max(abs(dx), abs(dy))
                            if dd and (q not in ring_cells or dd < ring_cells[q]):
                                ring_cells[q] = dd
                body = solid[i] if solid else ()
                weak = P['lvl'] == 1          # Spark: a faint warm edge only
                for q, dd in ring_cells.items():
                    if q in body and (dd > 1 or weak):
                        continue
                    col = P['cols'][1] if dd == 1 else P['cols'][2]
                    cells[q] = _rgba(col, (90 if weak else 140) if dd == 1 else 70)
            # the rank's light over the effect's brightest pixels from Beacon up
            if P['lvl'] >= 6:
                for q, c in E.items():
                    if sum(c[:3]) > 640:
                        cells[q] = _rgba(P['cols'][0], 255)
            cx = sum(x for x, _ in E) / len(E)
            cy = sum(y for _, y in E) / len(E)
            pts = sorted(E)
            n = P['motes'] - (P['motes'] // 2 if flick_off else 0)
            for k in range(min(n, len(pts))):
                q = pts[rng.randrange(len(pts))]
                d = (q[0] - cx, q[1] - cy)
                m = math.hypot(*d) or 1
                out = (d[0] / m, d[1] / m)
                start = (q[0] + out[0] * (1 + rng.random() * 2), q[1] + out[1] * (1 + rng.random() * 2))
                parts.append(_particle(P['kind'], rng, start, out, rk))
        alive = []
        for pt in parts:
            _draw_particle(cells, pt, rk)
            pt['age'] += 1
            pt['q'] = (pt['q'][0] + pt['v'][0], pt['q'][1] + pt['v'][1])
            if pt['age'] <= pt['life']:
                alive.append(pt)
        parts = alive
        got.append(cells)
    return got


# ---------------------------------------------------------------------------
# Projectile trail (drawn under the projectile, its head at the frame centre)
# ---------------------------------------------------------------------------
def trail_frame(rk, deg, i):
    P = POWER[rk]
    f = Frame((SIZE, SIZE))
    if not P['lvl']:
        return f.image()
    lvl, c = P['lvl'], P['cols']
    u = vec(deg)
    h = (SIZE / 2 - 0.5, SIZE / 2 - 0.5)
    flick_off = P['kind'] == 'crackle' and i % 2 == 1
    rng = random.Random(_seed(rk, round(deg), i))
    cells = {}
    # the halo round the head, growing with rank
    if lvl >= 2:
        r = 1.0 + lvl * 0.35 - (0.6 if flick_off else 0)
        disc(cells, h, r + 1, _rgba(c[2], 70))
        disc(cells, h, r, _rgba(c[1], 140))
    # the streak behind, longer and wider with rank
    length = 6 + 3 * lvl
    width = 0 if lvl < 3 else 1 if lvl < 6 else 2
    for j in range(length):
        t = j / length
        if P['kind'] == 'crackle' and (j + i) % 5 == 4:
            continue
        for k in range(-width, width + 1):
            if abs(k) == width and width and t > 0.6:
                continue
            col = c[0] if (t < 0.25 and abs(k) < max(1, width)) else c[1] if t < 0.6 else c[2]
            a = int((230 - 190 * t) * (0.55 if abs(k) == width and width else 1) * (0.6 if flick_off else 1))
            q = px(at(h, u, -j, k))
            if q not in cells:
                cells[q] = _rgba(col, a)
    f.glow(cells)
    # what the trail sheds, moving back along it from frame to frame
    bits = {}
    n = 2 + lvl
    for k in range(n):
        s = (k * 7 + i * 3) % length + 3
        side = (k % 2 * 2 - 1) * (1 + (k % 3) * 0.7 + (lvl >= 5))
        q = at(h, u, -s, side)
        kind = P['kind']
        if kind == 'spark' or kind == 'ember':
            bits[px(q)] = _rgba(c[0] if k % 2 else c[1], 220)
            if kind == 'ember':
                bits[px((q[0], q[1] - 1))] = _rgba(c[2], 140)
        elif kind == 'flame':
            for j in range(3 if k % 2 else 2):
                bits[px((q[0], q[1] - j))] = _rgba((c[2], c[1], c[0])[j], 230)
        elif kind == 'crackle':
            if not flick_off and k % 2:
                p0 = q
                for j in range(3):
                    p1 = at(p0, u, -1.5, (1 if (j + k) % 2 else -1) * 1.2)
                    line(bits, p0, p1, _rgba(c[0], 230))
                    p0 = p1
            else:
                bits[px(q)] = _rgba(P['ember'][k % 2], 230)
        elif kind == 'rays':
            bits[px(q)] = _rgba(c[0], 230)
            if k % 3 == 0:
                sparkle(bits, q, 1, _rgba(c[0], 230), _rgba(c[1], 200))
        elif kind == 'prism':
            col = SIX[(k + i) % 6]
            if k % 3 == 0:
                sparkle(bits, q, 1, _rgba('#FFFFFF', 240), _rgba(col, 230))
            else:
                bits[px(q)] = _rgba(col, 240)
    if P['kind'] in ('rays', 'prism'):     # two thin rays of light running beside the streak
        for side in (-1, 1):
            off = side * (width + 2)
            for j in range(2 + i % 2, length - 2, 2):
                bits.setdefault(px(at(h, u, -j, off)), _rgba(c[1], 150 - j * 4))
    f.glow(bits)
    return f.image()


# ---------------------------------------------------------------------------
# Hit overlay (over the impact, centred on the hit)
# ---------------------------------------------------------------------------
def hit_frame(rk, i):
    P = POWER[rk]
    f = Frame((SIZE, SIZE))
    if not P['lvl']:
        return f.image()
    lvl, c, kind = P['lvl'], P['cols'], P['kind']
    o = (SIZE / 2 - 0.5, SIZE / 2 - 0.5)
    t = i / (HIT_FRAMES - 1)
    fadeout = 1 - max(0, (i - 2) / (HIT_FRAMES - 2))
    reach = 6 + lvl * 1.6
    rng = random.Random(_seed(rk, 'hit'))
    cells = {}
    # sparks thrown out (every rank)
    for k in range(3 + lvl):
        a = 2 * math.pi * (k + rng.random() * 0.5) / (3 + lvl)
        d = 2 + (reach + 2) * min(1, (i + 1) / 4)
        q = (o[0] + d * math.cos(a), o[1] + d * math.sin(a) * 0.8 + (i * 0.5 if lvl >= 3 else 0))
        if i < HIT_FRAMES - 1:
            cells[px(q)] = _rgba(c[0] if k % 2 else c[1], int(255 * fadeout))
            if i < 3:
                cells[px(at(q, (math.cos(a), math.sin(a)), -1))] = _rgba(c[2], int(160 * fadeout))
    if lvl >= 2 and 1 <= i <= 5:            # a ring of the rank's light opening out
        r = 3 + (reach - 3) * min(1, i / 4)
        ring(cells, o, r, _rgba(c[1], int(220 * fadeout)), step=1 if lvl >= 4 else 2, squash=0.8)
        if lvl >= 4:
            ring(cells, o, r + 1.5, _rgba(c[2], int(130 * fadeout)), step=2, squash=0.8)
    if i == 0 and lvl >= 3:                 # the flash
        disc(cells, o, 2 + lvl * 0.5, _rgba(c[0], 200))
    if kind == 'ember' and i >= 2:          # embers rising off the hit
        for k in range(5):
            x = o[0] + (k - 2) * 3 + (1 if i % 2 else 0)
            cells[px((x, o[1] - 2 - (i - 1) * 2 - k % 2 * 2))] = _rgba(c[1 + k % 2], int(255 * fadeout))
    if kind == 'flame' and 1 <= i <= 5:     # a crown of flame tongues round the ring
        r = 3 + (reach - 3) * min(1, i / 4)
        for k in range(8):
            a = 2 * math.pi * k / 8 + i * 0.2
            b = (o[0] + r * math.cos(a), o[1] + r * 0.8 * math.sin(a))
            h = 3 + (2 if (k + i) % 2 else 0) - (i >= 4) * 2
            for j in range(max(1, h)):
                cells[px((b[0], b[1] - j))] = _rgba((c[2], c[1], c[1], c[0], c[0])[min(4, j)], int(240 * fadeout))
    if kind == 'crackle' and i <= 4 and i != 3:     # violet lightning forking out (it flickers)
        for k in range(4):
            a = 2 * math.pi * (k + 0.3) / 4 + 0.4
            u = (math.cos(a), math.sin(a) * 0.8)
            q = at(o, u, 2)
            for j in range(3 + min(i, 3)):
                nq = at(q, u, 2.2, (1 if (j + k) % 2 else -1) * 1.3)
                line(cells, q, nq, _rgba(c[0] if j < 2 else c[1], 240))
                q = nq
        for k in range(4):                  # ember shards
            a = 2 * math.pi * k / 4
            d = 4 + i * 2.5
            cells[px((o[0] + d * math.cos(a), o[1] + d * math.sin(a)))] = _rgba(P['ember'][k % 2], 255)
    if kind in ('rays', 'prism') and i <= 5:        # rays of light, and pillars rising
        nr = 8 if kind == 'rays' else 12
        for k in range(nr):
            a = 2 * math.pi * k / nr + (0.13 if kind == 'prism' else 0)
            u = (math.cos(a), math.sin(a) * 0.8)
            r0, r1 = 3 + i * 1.5, 3 + i * 1.5 + (5 if k % 2 else 3) + lvl * 0.3
            col = SIX[k % 6] if kind == 'prism' and k % 2 == 0 else c[0]
            line(cells, at(o, u, r0), at(o, u, r1), _rgba(col, int(230 * fadeout)))
        if 1 <= i <= 4:
            for dx in ((-reach * 0.7, 0, reach * 0.7) if kind == 'rays' else (-reach * 0.8, -reach * 0.3, reach * 0.3, reach * 0.8)):
                hgt = 4 + (4 - abs(i - 2)) * 3
                for j in range(hgt):
                    a = int(200 * (1 - j / hgt) * fadeout)
                    cells[px((o[0] + dx, o[1] - j))] = _rgba(c[0] if j < hgt // 2 else c[1], a)
    if kind == 'prism' and i <= 4:          # a six-point star in the middle
        for k in range(6):
            a = 2 * math.pi * k / 6 - math.pi / 2 + i * 0.15
            u = (math.cos(a), math.sin(a))
            line(cells, o, at(o, u, 3 + i * 1.5), _rgba(SIX[k], 230))
        sparkle(cells, o, 2, _rgba('#FFFFFF'), _rgba(c[1]))
    f.glow(cells)
    return f.image()


# ---------------------------------------------------------------------------
# Sheets
# ---------------------------------------------------------------------------
def trail_sheet(rk):
    im = Image.new('RGBA', (SIZE * TRAIL_FRAMES, SIZE * 16), (0, 0, 0, 0))
    for r, deg in enumerate(projectiles.DIRS16):
        for i in range(TRAIL_FRAMES):
            im.alpha_composite(trail_frame(rk, deg, i), (i * SIZE, r * SIZE))
    return im


def hit_sheet(rk):
    im = Image.new('RGBA', (SIZE * HIT_FRAMES, SIZE), (0, 0, 0, 0))
    for i in range(HIT_FRAMES):
        im.alpha_composite(hit_frame(rk, i), (i * SIZE, 0))
    return im


def catalogue():
    return {
        'about': 'The hero\'s attacks get stronger with rank. Wick has no layers; from Spark up draw: '
                 'the melee/release overlay (sprites/hero/power/<weapon>/<rank>.png, the hero grid) over '
                 'weapon front; the trail under every projectile the hero shoots, its centre on the '
                 'projectile\'s head (projectile centre + lead along the flight); the hit overlay over the '
                 'impact or a melee hit.',
        'trail': {'frame': [SIZE, SIZE], 'frames': TRAIL_FRAMES, 'fps': 12, 'rows': 16,
                  'directions': 'as the projectile sheets: 22.5 degree steps from east, clockwise'},
        'hit': {'frame': [SIZE, SIZE], 'frames': HIT_FRAMES, 'fps': 14},
        'ranks': {rk: {'trail': f'rank/{rk.lower()}-trail.png', 'hit': f'rank/{rk.lower()}-hit.png',
                       'melee_overlay': f'../hero/power/<weapon>/{rk.lower()}.png',
                       'hitstop_ms': FEEL[rk][0], 'shake_px': FEEL[rk][1], 'damage_number_scale': FEEL[rk][2]}
                  if POWER[rk]['lvl'] else {'hitstop_ms': 0, 'shake_px': 0, 'damage_number_scale': 1.0,
                                            'note': 'the plain attack: no layers'}
                  for rk in RANKS},
    }


def shot_image(pr, deg, i, rk):
    """A hero projectile as it flies at this rank: its trail under it. 64 x 64 (or the projectile's
    size, if bigger), its centre on the projectile's position."""
    s = max(SIZE, pr.size)
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    u = vec(deg)
    if POWER[rk]['lvl']:
        tr = trail_frame(rk, deg, i % TRAIL_FRAMES)
        projectiles._clip(im, tr, round((s - SIZE) / 2 + u[0] * pr.lead), round((s - SIZE) / 2 + u[1] * pr.lead))
    projectiles._clip(im, pr.frame(deg, i % pr.frames), (s - pr.size) // 2, (s - pr.size) // 2)
    return im


def cells_image(cells, w, h):
    """Overlay cells {(x, y): rgba} as a transparent image (alpha kept, not blended)."""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    for (x, y), c in cells.items():
        if 0 <= x < w and 0 <= y < h:
            im.putpixel((x, y), c)
    return im
