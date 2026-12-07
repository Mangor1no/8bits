"""Light Arts: what each Art looks like, on top of the hero's own motion.

An Art is the hero playing one of his actions (his weapon's `attack`, or the `cast` every stance
has) plus effect sheets the game lays over him, where he aims, or on a target:

- **Swing overlays** (`shield-bash`, `cleave`, ...) play frame for frame with his `attack`, one row
  per direction (down, left, right, up), in a big cell with his anchor at its `anchor`.
- **Ground effects** (`ground-slam`, `whirlwind`, `frost-nova`, `beacon`, ...) are one row, centred on his
  anchor (or on the spot they are cast at), and start on his hit or release frame (index 4).
- Effects that wrap round him come in two sheets: `-back` (drawn under him) and `-front` (over
  him). The ring on the ground splits at his feet; a swing behind him (facing up) goes on the back.
- A few have **segments**: `start` plays once, `loop` repeats while the Art lasts, `end` once.

Projectiles the Arts fire (Piercing Shot, Volley, Venom Arrow, the spirit foxes...) are in `projectiles.py`;
the turret, the hound, the golem and the banner are in `summons.py`.
"""
import math

from PIL import Image, ImageOps

from effects.projectiles import (Frame, rgba, fade, vec, at, px, line, tri, disc, sparkle, star, burst,
                                 STEEL, SILVER, FLARE, VENOM)

DIRS = ['down', 'left', 'right', 'up']
FACE = {'down': 90.0, 'right': 0.0, 'up': 270.0, 'left': 180.0}

# the elements' colours (hero-builds.md §8), light -> dark
LIGHT = ('#FFFFFF', '#FFF3C4', '#FFD45A', '#E8A030', '#A86A18')
ICE = ('#FFFFFF', '#DFF4FF', '#9ED8F4', '#5AA8D8', '#2E6A9A')
HEARTH = ('#FFF6D8', '#FFD08A', '#FF9A3A', '#D8602A', '#8A3A1A')
SEA = ('#FFFFFF', '#BFF0E8', '#5FD0C0', '#2E8C86', '#1E5E66')
SLASH = ('#FFFFFF', '#E6ECF2', '#B8C4D0', '#7E8A98')
REND = ('#FFD8D0', '#F05A50', '#B02C38', '#5A1824')
CRY = ('#FFFFFF', '#FFD8B0', '#FF8A5A', '#D84A3A')
BLOOD = ('#FFE8C8', '#FF9A3A', '#F05A50', '#B02C38', '#5A1824')
MEND = ('#FFFFFF', '#D8FFE8', '#8CF0B0', '#3CC080', '#1E7A58')     # healing
BLIGHT = '#4A2E5A'                                       # the stain Venom leaves
CLOUD = ('#EEF6F6', '#B8D0D8', '#7E9AA8', '#56707E')


class Effect:
    """One Art effect sheet. draw(back, front, o, i, view): paint frame i on the two layers, o
    being the anchor in the cell, view 'down'/'right'/'up' (left is right mirrored) or None."""

    def __init__(self, name, title, draw, frames, size, anchor, directional=False, fps=12, segments=None,
                 place='hero', starts=4, notes=''):
        self.name, self.title, self.draw, self.frames = name, title, draw, frames
        self.size, self.anchor, self.directional, self.fps = size, anchor, directional, fps
        self.segments, self.place, self.starts, self.notes = segments, place, starts, notes
        assert anchor[0] * 2 == size[0], 'mirroring needs the anchor in the middle'

    def rows(self):
        return DIRS if self.directional else [None]

    def layers(self, d, i):
        b, f = Frame(self.size), Frame(self.size)
        view = 'right' if d == 'left' else d
        self.draw(b, f, self.anchor, i, view)
        ims = [b.image(), f.image()]
        if d == 'left':
            ims = [ImageOps.mirror(im) for im in ims]
        return ims

    def sheets(self):
        """(back, front) sheets: one row per direction, one column per frame."""
        w, h = self.size
        rows = self.rows()
        out = [Image.new('RGBA', (w * self.frames, h * len(rows)), (0, 0, 0, 0)) for _ in range(2)]
        for r, d in enumerate(rows):
            for i in range(self.frames):
                for k, im in enumerate(self.layers(d, i)):
                    out[k].alpha_composite(im, (i * w, r * h))
        return out


# ---------------------------------------------------------------------------
# Shapes
# ---------------------------------------------------------------------------
def _wrap(a):
    return (a + 180) % 360 - 180


def crescent(c, face, a0, a1, r, width, cols, squash=0.75, alpha=255, dotted=0):
    """A swing's crescent round c: from angle a0 (its tail) to a1 (its head), degrees relative to
    `face`, clockwise on screen. Thickest just behind the head, the outer edge brightest."""
    cells = {}
    lo, hi = min(a0, a1), max(a0, a1)
    span = max(1e-3, hi - lo)
    R = r + 1
    for y in range(math.floor(c[1] - R * squash) - 1, math.ceil(c[1] + R * squash) + 2):
        for x in range(math.floor(c[0] - R) - 1, math.ceil(c[0] + R) + 2):
            dx, dy = x - c[0], (y - c[1]) / squash
            d = math.hypot(dx, dy)
            if d > r or d < r - width - 1:
                continue
            ang = _wrap(math.degrees(math.atan2(dy, dx)) - face)
            if not lo <= ang <= hi:
                continue
            t = (ang - a0) / (a1 - a0)                 # 0 at the tail, 1 at the head
            w = width * min(1.0, 0.15 + 0.85 * t) * min(1.0, (1 - t) * 4 + 0.3)
            if d < r - w:
                continue
            if dotted and (x + y) % dotted:
                continue
            u = (r - d) / max(w, 0.8)
            col = cols[0] if u < 0.28 else cols[1] if u < 0.6 else cols[2]
            cells[(x, y)] = fade(col, alpha * (0.35 + 0.65 * t))
    return cells


def ground_ring(back, front, o, r, col, squash=0.45, alpha=255, gap=0, phase=0.0, width=1):
    """An ellipse on the ground round o: its far half under the hero, its near half over him."""
    bc, fc = {}, {}
    for w in range(width):
        rr = r - w
        n = max(12, int(7 * rr))
        for k in range(n):
            if gap and (k // gap) % 2:
                continue
            a = 2 * math.pi * k / n + phase
            q = px((o[0] + rr * math.cos(a), o[1] + rr * squash * math.sin(a)))
            (fc if math.sin(a) >= 0 else bc)[q] = fade(col, alpha)
    back.glow(bc)
    front.glow(fc)


def ground_disc(back, front, o, r, col, alpha, squash=0.45):
    bc, fc = {}, {}
    disc(bc, o, r, fade(col, alpha), squash)
    for q in list(bc):
        if q[1] >= o[1]:
            fc[q] = bc.pop(q)
    back.glow(bc)
    front.glow(fc)


def spike(cells, base, h, w, cols):
    """An ice spike standing on base: a lit left face, a shaded right one."""
    x, y = base
    tri(cells, (x, y - h), (x - w, y), (x, y), cols[1])
    tri(cells, (x, y - h), (x, y), (x + w, y), cols[2])
    cells[px((x, y - h))] = cols[0]
    return cells


def split(back, front, o, cells, ink=None, by=None):
    """Put the cells in front of the hero if they are nearer the viewer than `by` (default his
    feet), else behind him."""
    by = o[1] if by is None else by
    b = {q: c for q, c in cells.items() if q[1] < by}
    f = {q: c for q, c in cells.items() if q[1] >= by}
    if b:
        back.piece(b, ink)
    if f:
        front.piece(f, ink)


def note(cells, o, col):
    """A music note: a round head, a stem and a flag."""
    x, y = px(o)
    for q in ((x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)):
        cells[q] = col
    for k in range(1, 6):
        cells[(x + 1, y - k)] = col
    cells[(x + 2, y - 5)] = col
    cells[(x + 3, y - 4)] = col
    return cells


# ---------------------------------------------------------------------------
# Swing overlays: 8 frames with the hero's attack (hit on index 4), a 192 x 160 cell
# ---------------------------------------------------------------------------
SWING = (192, 160)
SWING_O = (96, 104)
CHEST = 10                       # the swing turns round his chest, this far above his feet


# facing down or up his blade comes across from his right hand (screen left facing down), so the
# swing runs the other way round to facing right
def _layer(back, front, view):
    return back if view == 'up' else front


def _swing(back, front, o, i, view, r, width, cols, spread, squash=0.75, sparks=None):
    face = FACE[view]
    c = (o[0], o[1] - CHEST)
    L = _layer(back, front, view)
    a0, a1 = (-spread, spread) if view == 'right' else (spread, -spread)    # the way his blade goes
    span = a1 - a0
    shape = {3: (a0, a0 + span * 0.55, 255), 4: (a0, a1, 255), 5: (a0 + span * 0.45, a1, 235),
             6: (a0 + span * 0.75, a1, 150)}
    if i in shape:
        lo, hi, al = shape[i]
        L.glow(crescent(c, face, lo, hi, r, width, cols, squash, al, dotted=2 if i == 6 else 0))
    if sparks and i in (5, 6, 7):
        sp = {}
        for k in range(4):
            a = math.radians(face + a0 + span * (k + 0.5) / 4)
            rr = r - width * 0.4 + (i - 5) * 2
            q = (c[0] + rr * math.cos(a), c[1] + rr * squash * math.sin(a) - (i - 5) * 2)
            if (k + i) % 2 == 0:
                sparkle(sp, q, 1 if i < 7 else 0, sparks[0], sparks[1])
        L.glow(sp)


def draw_cleave(back, front, o, i, view):
    """Breaker I: a wide, heavy swing, and the dust it kicks up."""
    _swing(back, front, o, i, view, 25, 9, SLASH, 80)
    if i in (5, 6, 7):
        face = FACE[view]
        L = _layer(back, front, view)
        dust = {}
        for k in range(5):
            a = math.radians(face - 60 + 30 * k)
            rr = 20 + (i - 5) * 3
            q = (o[0] + rr * math.cos(a), o[1] + rr * 0.45 * math.sin(a) - (i - 5))
            disc(dust, q, 2.2 - (i - 5) * 0.5, fade('#C8BCA8', 200 - (i - 5) * 60))
        L.glow(dust)


def draw_avalanche(back, front, o, i, view):
    """Breaker Affinity (Orcs): a huge Frost swing, and the ice it leaves standing."""
    _swing(back, front, o, i, view, 36, 12, ICE, 100, sparks=ICE)
    face = FACE[view]
    if i >= 4:
        h = {4: 4, 5: 9, 6: 9, 7: 7}[i]
        for k in range(7):
            a = math.radians(face - 75 + 25 * k)
            rr = 22 + (k % 2) * 6
            base = (o[0] + rr * math.cos(a), o[1] + rr * 0.45 * math.sin(a))
            cells = spike({}, base, h - (k % 3), 2.2, ICE)
            if i == 7:
                cells = {q: c for q, c in cells.items() if (q[0] + q[1]) % 3}
            split(back, front, o, cells, ICE[4])
    if i in (5, 6, 7):                 # cold mist over the ice
        mist = {}
        for k in range(6):
            a = math.radians(face - 70 + 28 * k + i * 4)
            q = (o[0] + 28 * math.cos(a), o[1] + 13 * math.sin(a) - 6 - (i - 5) * 2)
            disc(mist, q, 1.5, fade(ICE[1], 150 - (i - 5) * 40))
        front.glow(mist)


def draw_flare_slash(back, front, o, i, view):
    """Story Art (melee weapons): a gold arc."""
    _swing(back, front, o, i, view, 25, 8, (FLARE[0], FLARE[2], FLARE[3]), 80, sparks=LIGHT)


def draw_dawnbreaker(back, front, o, i, view):
    """Story Art: a huge arc of light that leaves his weapon and rolls on."""
    face = FACE[view]
    u = vec(face)
    L = _layer(back, front, view)
    c = (o[0], o[1] - CHEST)
    if i in (1, 2):                    # light drawn in to the weapon
        m = {}
        for k in range(8):
            a = 2 * math.pi * k / 8 + i
            rr = (16, 9)[i - 1]
            sparkle(m, (c[0] + u[0] * 6 + rr * math.cos(a), c[1] + u[1] * 4 + rr * 0.7 * math.sin(a)), 0,
                    LIGHT[1], LIGHT[2])
        front.glow(m)
    shapes = {3: (0, 34, 12, -100, 30, 255), 4: (0, 36, 13, -105, 105, 255), 5: (12, 38, 11, -95, 95, 240),
              6: (26, 40, 8, -85, 85, 190), 7: (40, 42, 5, -70, 70, 120)}
    if i in shapes:
        fwd, r, w, a0, a1, al = shapes[i]
        cc = (c[0] + u[0] * fwd, c[1] + u[1] * fwd * 0.75)
        L.glow(crescent(cc, face, a0, a1, r, w, LIGHT, 0.75, al, dotted=2 if i == 7 else 0))
    if i in (4, 5):                    # rays thrown up off the blade
        rays = {}
        for k in range(9):
            a = math.radians(face - 90 + 22.5 * k)
            for j in range(4):
                rr = 40 + j * 3 + (i - 4) * 6
                rays[px((c[0] + rr * math.cos(a), c[1] + rr * 0.75 * math.sin(a)))] = fade(LIGHT[1], 220 - j * 45)
        L.glow(rays)


def draw_shield_bash(back, front, o, i, view):
    """Knight I: the shield thrown forward in a flash that stuns and Dazzles."""
    face = FACE[view]
    u = vec(face)
    L = _layer(back, front, view)
    c = (o[0], o[1] - CHEST + 2)
    hit = (c[0] + u[0] * 16, c[1] + u[1] * 12)
    if i == 2:
        L.glow(sparkle({}, (c[0] + u[0] * 6, c[1] + u[1] * 4), 2, LIGHT[0], LIGHT[2]))
    if 3 <= i <= 7:
        burst(L, hit, i - 3, 5, LIGHT, rays=10, reach=9, core=5, ring_at=9)
    if i in (3, 4, 5):                 # shockwaves rolling forward
        for k in range(2):
            r = 6 + k * 4 + (i - 3) * 4
            L.glow(crescent(hit, face, -55, 55, r, 1.5, LIGHT[1:], 0.9, 230 - (i - 3) * 50 - k * 40))
    if i in (5, 6, 7):                 # Dazzle: gold stars spinning over the target
        st = {}
        for k in range(3):
            a = 2 * math.pi * k / 3 + i * 0.9
            star(st, (hit[0] + 7 * math.cos(a), hit[1] - 10 + 2.5 * math.sin(a)), 1, LIGHT[2], LIGHT[0])
        L.glow(st)


# ---------------------------------------------------------------------------
# Ground effects round the hero (one row, start on his hit/release frame)
# ---------------------------------------------------------------------------
def draw_ground_slam(back, front, o, i, view):
    """Breaker II: the axe hits the ground; a Frost shockwave runs out round him, cracks and spikes."""
    if i == 0:
        ground_disc(back, front, o, 9, ICE[0], 230)
        ground_ring(back, front, o, 11, ICE[1], width=2)
    if 1 <= i <= 6:
        r = 8 + i * 7
        ground_ring(back, front, o, r, ICE[1] if i < 4 else ICE[2], alpha=255 - (i - 1) * 25, width=2,
                    gap=3 if i >= 5 else 0)
        ground_ring(back, front, o, r - 4, ICE[3], alpha=150 - (i - 1) * 15)
    if i <= 6:                         # cracks in the ground
        cr = {}
        reach = min(30, 8 + i * 5)
        for k in range(9):
            a = 2 * math.pi * k / 9 + 0.3
            p = (o[0], o[1])
            for j in range(1, reach // 3 + 1):
                jit = 0.35 * math.sin(j * 1.7 + k * 2.3)
                q = (o[0] + 3 * j * math.cos(a + jit), o[1] + 3 * j * 0.45 * math.sin(a + jit))
                line(cr, p, q, fade(ICE[4] if j % 2 else ICE[3], 230 if i < 5 else 150))
                p = q
        ground = {q: c for q, c in cr.items()}
        back.glow({q: c for q, c in ground.items() if q[1] < o[1]})
        front.glow({q: c for q, c in ground.items() if q[1] >= o[1]})
    if 2 <= i <= 7:                    # ice spikes pushed up out of the ring
        h = {2: 4, 3: 8, 4: 10, 5: 9, 6: 6, 7: 3}[i]
        for k in range(10):
            a = 2 * math.pi * k / 10 + 0.15
            base = (o[0] + 24 * math.cos(a), o[1] + 24 * 0.45 * math.sin(a))
            split(back, front, o, spike({}, base, h - (k % 3), 2.4, ICE), ICE[4])
    if 3 <= i <= 7:
        sp = {}
        for k in range(6):
            a = 2 * math.pi * k / 6 + i
            sparkle(sp, (o[0] + 30 * math.cos(a), o[1] - 6 - (i - 3) * 2 + 8 * math.sin(a)), 0, ICE[0], ICE[1])
        front.glow(sp)


def draw_frost_nova(back, front, o, i, view):
    """Mage III: a burst of frost round him; ice shards fly out and the ground frosts over."""
    c = (o[0], o[1] - 8)
    if i <= 1:
        burst(front, (o[0], o[1] - 14), i, 6, ICE, rays=8, reach=8, core=6)
    if 1 <= i <= 8:
        r = min(36, 6 + i * 5)
        ground_disc(back, front, o, r, ICE[2], 90 if i < 7 else 90 - (i - 6) * 30)
        ground_ring(back, front, o, r, ICE[1], alpha=230 if i < 7 else 120, width=2)
    if 1 <= i <= 7:                    # shards flying out at waist height
        for k in range(12):
            a = 2 * math.pi * k / 12 + (0.13 if k % 2 else 0)
            r = 6 + i * 6
            p = (c[0] + r * math.cos(a), c[1] + r * 0.55 * math.sin(a))
            u = (math.cos(a), 0.55 * math.sin(a))
            n = math.hypot(*u)
            u = (u[0] / n, u[1] / n)
            cells = {}
            tri(cells, at(p, u, 3), at(p, u, -2, -1.4), at(p, u, -2, 1.4), ICE[2])
            line(cells, at(p, u, 3), at(p, u, -1), ICE[0])
            if i >= 6:
                cells = {q: v for q, v in cells.items() if (q[0] + q[1]) % 2}
            split(back, front, o, cells, ICE[4] if i < 6 else None, by=c[1])
    if 3 <= i <= 9:                    # snowflakes over the frost
        sp = {}
        for k in range(7):
            a = 2.4 * k + 0.5
            rr = 10 + (k * 7) % 24
            if (k + i) % 3:
                star(sp, (o[0] + rr * math.cos(a), o[1] + rr * 0.45 * math.sin(a) - 4 - (i - 3)), 1,
                     fade(ICE[1], 220), ICE[0])
        front.glow(sp)


def split_glow(back, front, cells, by):
    """Light cells: behind the hero above the line y = by, over him below it."""
    back.glow({q: c for q, c in cells.items() if q[1] < by})
    front.glow({q: c for q, c in cells.items() if q[1] >= by})


def draw_whirlwind(back, front, o, i, view):
    """Breaker III (a loop while he spins): two frost crescents chase each other round him at
    waist height, a blur ring inside them, frost thrown off the ground and ice chips flung out."""
    c = (o[0], o[1] - 9)
    for k in range(2):
        face = i * 60 + k * 180
        split_glow(back, front, crescent(c, face, -120, 0, 27, 8, ICE, squash=0.42), c[1])
    blur = {}
    n = 110
    for j in range(n):
        if (j + i * 3) % 7 < 3:
            continue
        a = 2 * math.pi * j / n
        blur[px((c[0] + 20 * math.cos(a), c[1] + 20 * 0.42 * math.sin(a)))] = fade(ICE[2], 120)
    split_glow(back, front, blur, c[1])
    ground_ring(back, front, o, 30, ICE[2], alpha=200, gap=3, phase=i * math.pi / 9, width=2)
    ground_ring(back, front, o, 24, ICE[3], alpha=120, gap=2, phase=-i * math.pi / 9)
    chips = {}
    for k in range(6):                 # flung out along the turn
        a = 2 * math.pi * k / 6 + i * math.radians(60)
        r = 29 + (k % 3) * 3
        q = (c[0] + r * math.cos(a), c[1] + r * 0.42 * math.sin(a) - (k % 2) * 3)
        t = (-math.sin(a), 0.42 * math.cos(a))
        chips[px(q)] = ICE[0]
        chips[px((q[0] - t[0] * 2, q[1] - t[1] * 2))] = fade(ICE[1], 200)
    split_glow(back, front, chips, c[1])


def draw_tide_song(back, front, o, i, view):
    """Mage II (one pulse; it plays every 2 s for 10 s): a ring of sea water runs out over the
    ground, droplets on its crest, and notes rise round him."""
    if i <= 8:
        r = 6 + i * 5
        al = 255 if i < 6 else 255 - (i - 5) * 60
        ground_ring(back, front, o, r, SEA[2], alpha=al, width=3)
        ground_ring(back, front, o, r + 1, SEA[0], alpha=al, gap=2, phase=i * 0.2)
        if 1 <= i <= 6:                # droplets thrown up off the crest
            dr = {}
            for k in range(10):
                a = 2 * math.pi * k / 10 + i * 0.3
                q = (o[0] + (r + 1) * math.cos(a), o[1] + (r + 1) * 0.45 * math.sin(a) - 2 - (k % 2) * 2)
                dr[px(q)] = fade(SEA[1], 230)
            split(back, front, o, dr)
    ns = {}
    for k, (dx, dy, ph) in enumerate(((-15, -18, 0), (13, -24, 2), (-4, -32, 4))):
        t = i - ph
        if 0 <= t <= 5:
            note(ns, (o[0] + dx + round(1.5 * math.sin(t * 1.3 + k)), o[1] + dy - t * 2), SEA[1])
    front.piece(ns, SEA[4])


def _plus(cells, o, col, core):
    """A healing cross, 5 px across."""
    x, y = px(o)
    for d in (1, 2):
        for q in ((x - d, y), (x + d, y), (x, y - d), (x, y + d)):
            cells[q] = core if d == 1 else col
    cells[(x, y)] = core


def draw_mending_rain(back, front, o, i, view):
    """Mage I: a rain cloud gathers just over his head and follows him; the rain heals him (green
    crosses rise) and Soaks the enemies round him. Start, loop while it lasts, end."""
    cy = o[1] - 54
    if i < 4:
        s, al = (i + 1) / 4, 150 + 25 * i
    elif i < 10:
        s, al = 1.0, 235
    else:
        s, al = 1.0 - (i - 9) * 0.18, 235 - (i - 9) * 50
    cl = {}
    for k, (dx, dy, r) in enumerate(((-18, 2, 7), (-8, -2, 9), (4, -3, 9), (16, 1, 7), (-2, 4, 7), (10, 4, 6),
                                     (-13, 5, 6))):
        wob = math.sin(i * 0.9 + k) * 0.6
        q = (o[0] + dx * s + wob, cy + dy)
        rr = r * (0.45 + 0.55 * s)
        disc(cl, (q[0], q[1] + 1), rr, CLOUD[3], 0.75)
        disc(cl, q, rr - 1, CLOUD[2], 0.75)
        disc(cl, (q[0] - 1, q[1] - 2), max(0.6, rr - 3), CLOUD[1], 0.75)
        disc(cl, (q[0] - 2, q[1] - 3), max(0.5, rr - 5.5), CLOUD[0], 0.75)
    front.glow({q: fade(c, al) for q, c in cl.items()})
    if 3 <= i <= 12:                   # rain: each drop falls to its spot on the ground, then splashes
        top = cy + 7
        for k in range(18):
            x = o[0] - 22 + (k * 5) % 45
            gy = o[1] - 6 + (k * 7) % 13
            ph = (i + k * 2) % 5
            cells = {}
            if ph < 4:
                y = top + ph * (gy - top) / 4 + (k % 3) * 2
                if y < gy - 3:
                    line(cells, (x, y), (x, y + 3), SEA[2])
                    cells[px((x, y + 3))] = SEA[0]
            else:
                for q in ((x - 2, gy), (x - 1, gy - 1), (x + 1, gy - 1), (x + 2, gy)):
                    cells[q] = SEA[1]
            cells = {q: fade(c, 235 if i < 11 else 130) for q, c in cells.items()}
            (front if gy >= o[1] else back).glow(cells)
    if 4 <= i <= 11:                   # healing: a green ring, crosses rising round him
        ground_ring(back, front, o, 18, MEND[2], alpha=190, gap=2, phase=i * 0.3, width=2)
        hp = {}
        for k, dx in enumerate((-13, 11, -7, 15)):
            ph = (i + k * 2) % 6
            _plus(hp, (o[0] + dx, o[1] - 8 - ph * 4 - k * 3), fade(MEND[3], 250 - ph * 30),
                  fade(MEND[1], 250 - ph * 30))
        front.glow(hp)


def _dome(back, front, o, rx, hgt, phase, alpha, fill):
    """A half-sphere of light over him: its outline, meridians turning, a faint fill."""
    sil, fc, bc = {}, {}, {}
    for k in range(int(4 * rx)):
        t = math.pi * k / (4 * rx)
        sil[px((o[0] + rx * math.cos(t), o[1] - hgt * math.sin(t)))] = fade(LIGHT[1], alpha)
    for m in range(6):                 # meridians
        phi = phase + math.pi * m / 3
        for k in range(24):
            th = math.pi / 2 * k / 24
            q = px((o[0] + rx * math.cos(th) * math.cos(phi),
                    o[1] - hgt * math.sin(th) + rx * 0.45 * math.cos(th) * math.sin(phi)))
            (fc if math.sin(phi) > 0 else bc)[q] = fade(LIGHT[2], alpha * (0.75 if math.sin(phi) > 0 else 0.45))
    if fill:
        fl = {}
        for y in range(int(o[1] - hgt), int(o[1]) + 1):
            for x in range(int(o[0] - rx), int(o[0] + rx) + 1):
                if ((x - o[0]) / rx) ** 2 + ((y - o[1]) / hgt) ** 2 <= 1:
                    fl[(x, y)] = fade(LIGHT[1], fill)
        front.glow(fl)
    back.glow(bc)
    front.glow(fc)
    front.glow(sil)
    ground_ring(back, front, o, rx, LIGHT[2], alpha=alpha, width=2)


def draw_wickhaven_stand(back, front, o, i, view):
    """Knight Affinity (Humans): he plants his shield and a dome of light closes over him (3 s of
    total Block), then bursts outward."""
    if i == 0:
        burst(front, (o[0], o[1] + 2), 1, 5, LIGHT, rays=8, reach=6, core=5)
    if 1 <= i <= 3:                    # start: the dome rises
        _dome(back, front, o, 22, (10, 18, 26)[i - 1], 0.0, 160 + i * 30, 25)
    if 4 <= i <= 7:                    # loop: it holds, shimmering
        _dome(back, front, o, 22, 26, (i - 4) * math.pi / 12, 255, 35)
        sp = {}
        for k in range(3):
            a = math.pi * (0.2 + 0.3 * k) + (i - 4) * 0.5
            sparkle(sp, (o[0] + 22 * math.cos(a), o[1] - 26 * math.sin(a)), 1, LIGHT[0], LIGHT[1])
        front.glow(sp)
    if i == 8:                         # end: the blast
        _dome(back, front, o, 23, 27, 0.0, 255, 140)
    if 9 <= i <= 14:
        t = i - 9
        burst(front, (o[0], o[1] - 14), t + 1, 7, LIGHT, rays=12, reach=26, core=10)
        ground_ring(back, front, o, 26 + t * 6, LIGHT[1] if t < 3 else LIGHT[3], alpha=255 - t * 35, width=2,
                    gap=2 if t >= 3 else 0)


def _shell(back, front, o, alpha, phase, crack=0):
    """A shell of gold light round him, an egg from his feet to over his head: a faint lattice with a
    shimmer sweeping across it and a bright rim. crack > 0: the rim breaks into shards that fall."""
    cx, cy, rx, ry = o[0], o[1] - 17, 15, 23
    rim = {}
    n = 130
    for k in range(n):
        a = 2 * math.pi * k / n
        q = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        seg = k // 7
        if crack:
            if seg % 3 == 2:
                continue
            out_ = 1 + crack * (1.2 + (seg % 2))
            q = (cx + (q[0] - cx) * (1 + crack * 0.08), q[1] + crack * crack * 0.9 * out_ / 2)
        col = LIGHT[1] if math.sin(a - phase) > 0.2 else LIGHT[2]
        rim[px(q)] = fade(col, alpha)
    if not crack:
        lat = {}
        sweep = (phase / (2 * math.pi)) * 80 - 20
        for y in range(int(cy - ry) + 1, int(cy + ry)):
            for x in range(int(cx - rx) + 1, int(cx + rx)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 >= 0.9:
                    continue
                d = (x - cx) + (y - cy) * 0.6 - sweep
                if abs(d) < 2.5:
                    lat[(x, y)] = fade(LIGHT[0], alpha * 0.45)
                elif y % 4 == 0 and (x + (y // 4 % 2) * 2) % 4 == 0:
                    lat[(x, y)] = fade(LIGHT[2], alpha * 0.4)
                else:
                    lat[(x, y)] = fade(LIGHT[1], alpha * 0.1)
        front.glow(lat)
    front.glow(rim)
    ground_ring(back, front, o, rx + 1, LIGHT[2], alpha=alpha * (0.5 if crack else 1), width=1)


def draw_iron_oath(back, front, o, i, view):
    """Knight II: a challenge. A red-gold ring runs out over the ground (every enemy it reaches turns
    on Lio), and a shell of light closes round him: the barrier. It holds, shimmering, then shatters."""
    if i == 0:
        burst(front, (o[0], o[1] - 16), 1, 5, LIGHT, rays=8, reach=8, core=6)
    if i <= 4:                         # start: the challenge ring
        ground_ring(back, front, o, 10 + i * 8, CRY[2] if i < 3 else CRY[3], alpha=255 - i * 35, width=2)
        ground_ring(back, front, o, 6 + i * 8, LIGHT[1], alpha=200 - i * 35, gap=2)
        if i >= 2:
            _shell(back, front, o, 90 + (i - 2) * 70, 0.0)
    if 5 <= i <= 10:                   # loop: the barrier holds
        _shell(back, front, o, 235, (i - 5) * math.pi / 3)
    if 11 <= i <= 14:                  # end: it shatters
        _shell(back, front, o, 230 - (i - 11) * 55, 0.0, crack=i - 10)


def draw_beacon(back, front, o, i, view):
    """Story Art (Arc 8): a pillar of light comes down on him, then stays as an aura round his feet
    (+10% damage, regen) with motes rising out of it."""
    if i <= 4:                         # start: the pillar
        w = (1, 3, 7, 4, 2)[i]
        top = (0, 0, 0, 30, 60)[i]
        al = (200, 230, 210, 170, 110)[i]
        pil = {}
        for y in range(top, o[1] + 2):
            for x in range(o[0] - w, o[0] + w + 1):
                edge = abs(x - o[0]) / max(1, w)
                pil[(x, y)] = fade(LIGHT[0] if edge < 0.4 else LIGHT[1] if edge < 0.8 else LIGHT[2], al)
        front.glow(pil)
    if 2 <= i <= 5:
        ground_disc(back, front, o, 6 + (i - 2) * 5, LIGHT[1], 150 - (i - 2) * 25)
        ground_ring(back, front, o, 8 + (i - 2) * 5, LIGHT[2], width=2)
    if i >= 5:                         # loop (frames 6-11, 6 frames)
        t = (i - 6) % 6
        ground_ring(back, front, o, 22, LIGHT[2], width=2)
        ground_ring(back, front, o, 16, LIGHT[1], alpha=200, gap=2, phase=t * math.pi / 18)
        mo = {}
        for k in range(6):
            a = 2 * math.pi * k / 6 + 0.5
            y = o[1] + 22 * 0.45 * math.sin(a) - ((t + k * 2) % 6) * 5
            al = 255 - ((t + k * 2) % 6) * 35
            sparkle(mo, (o[0] + 20 * math.cos(a), y), 1 if (t + k) % 3 == 0 else 0, fade(LIGHT[0], al),
                    fade(LIGHT[2], al))
        split(back, front, o, mo, None, by=o[1] - 4)


def draw_blood_rush(back, front, o, i, view):
    """Assassin III: a red flash from his feet, then hearth-red flames lick up round him, a red glow
    clings to him and streaks race up past his sides while the rush lasts (his attacks play faster)."""
    if i <= 3:                         # start: the flash and a ring
        burst(front, (o[0], o[1] - 14), i + 1, 5, (BLOOD[0], BLOOD[1], BLOOD[2], BLOOD[3]), rays=10, reach=14,
              core=6)
        ground_ring(back, front, o, 8 + i * 5, BLOOD[2], alpha=255 - i * 40, width=2)
    s = min(1.0, (i + 1) / 4)
    ground_disc(back, front, o, 14, BLOOD[3], 110 * s)
    for k in range(11):                # flame tongues round his feet
        a = 2 * math.pi * k / 11 + 0.3
        base = (o[0] + 13 * math.cos(a), o[1] + 13 * 0.45 * math.sin(a))
        h = s * (11 + 3 * ((k * 5 + i * 3) % 4))
        cells = {}
        for j in range(int(h)):
            t = j / h
            x = base[0] + math.sin(j * 0.5 + i * 1.3 + k) * 1.5 * t
            half = 1.6 * (1 - t) + 0.4
            for dxp in range(-2, 3):
                if abs(dxp) > half:
                    continue
                col = BLOOD[0] if dxp == 0 and t < 0.35 else BLOOD[1] if t < 0.45 else BLOOD[2] if t < 0.75 else BLOOD[3]
                cells[px((x + dxp, base[1] - j))] = fade(col, 245 * (1 - t * 0.6))
        (front if math.sin(a) >= 0 else back).glow(cells)
    if i >= 3:                         # streaks racing up past his sides
        st = {}
        for k, dx in enumerate((-15, -11, 11, 15)):
            for m in range(2):
                y0 = o[1] - 2 - ((i * 9 + k * 13 + m * 20) % 40)
                for j in range(7):
                    st[px((o[0] + dx, y0 - j))] = fade(BLOOD[0] if j < 2 else BLOOD[1] if j < 4 else BLOOD[2],
                                                       230 - j * 28)
        front.glow(st)


def draw_starfall_zone(back, front, o, i, view):
    """Archer Affinity (Elves): the circle the silver arrows fall into (loops while it rains)."""
    ground_ring(back, front, o, 28, SILVER[2], alpha=230, gap=3, phase=i * math.pi / 18, width=2)
    ground_ring(back, front, o, 18, SILVER[1], alpha=150, gap=2, phase=-i * math.pi / 12)
    sp = {}
    for k in range(5):
        a = 2.3 * k + 1
        rr = 6 + (k * 5) % 20
        if (k + i) % 3 == 0:
            sparkle(sp, (o[0] + rr * math.cos(a), o[1] + rr * 0.45 * math.sin(a) - 6), 1, SILVER[0], SILVER[1])
    front.glow(sp)


def draw_venom_cloud(back, front, o, i, view):
    """Archer III: where the Venom Arrow hits, a low cloud of green gas rolls over the ground: see-
    through puffs, wisps curling up off it, bubbles rising and popping. Start, loop, end."""
    if i < 3:
        s, al, rise = 0.4 + 0.2 * i, 1.0, 0
    elif i < 9:
        s, al, rise = 1.0, 1.0, 0
    else:
        s, al, rise = 1.0 - (i - 8) * 0.15, 1.0 - (i - 8) * 0.28, (i - 8) * 2
    ground_disc(back, front, o, 24 * s, BLIGHT, 100 * al)
    ground_ring(back, front, o, 26 * s, VENOM[1], alpha=170 * al, gap=2, phase=i * 0.25)
    t = i - 3
    gas, rim = {}, {}
    for k, (dx, dy, r) in enumerate(((-15, -1, 7), (14, 0, 7), (-5, -4, 8), (6, -6, 8), (0, 1, 6), (-10, -8, 6),
                                     (11, -9, 5), (0, -11, 6))):
        wob = math.sin(2 * math.pi * t / 6 + k) if 3 <= i < 9 else 0
        q = (o[0] + dx * s + wob * 1.5, o[1] + dy * s - rise)
        rr = r * (0.5 + 0.5 * s) + wob * 0.6
        lo = {}
        disc(lo, q, rr, VENOM[2], 0.8)
        for p in lo:                   # lit from above: pale top, lime body, darker underside
            u = (q[1] - p[1]) / max(1, rr * 0.8)
            gas[p] = VENOM[0] if u > 0.55 else VENOM[1] if u > -0.25 else VENOM[2]
        disc(rim, q, rr + 1, VENOM[4], 0.8)
    rim = {p: c for p, c in rim.items() if p not in gas}
    front.glow({p: fade(c, 170 * al) for p, c in rim.items()})
    front.glow({p: fade(c, 215 * al) for p, c in gas.items()})
    wisp = {}                          # wisps curling up
    for k in range(4):
        ph = (i + k * 3) % 8
        x0 = o[0] - 15 + k * 10
        for j in range(5):
            y = o[1] - 10 - ph * 2.5 - j
            wisp[px((x0 + 2 * math.sin(j * 0.8 + ph + k), y))] = fade(VENOM[1], (200 - ph * 22 - j * 20) * al)
    front.glow(wisp)
    if i < 10:                         # bubbles rising and popping
        bb = {}
        for k in range(5):
            ph = (i + k * 2) % 6
            x, y = o[0] - 14 + k * 7, o[1] - 4 - ph * 3 - (k % 2) * 3
            if ph < 5:
                for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    bb[px(q)] = VENOM[0] if q[1] < y else VENOM[1]
            else:
                sparkle(bb, (x, y), 1, VENOM[0], VENOM[1])
        front.glow(bb)


def draw_great_wave(back, front, o, i, view):
    """Mage Affinity (Merfolk): a wall of sea water rolling across the field the way he aims, a foam
    crest curling over its front edge. The frame centre is the crest's middle; the game moves it."""
    u = vec(FACE[view])
    sq = 0.7 if view in ('down', 'up') else 1.0         # lengths along the screen's depth look shorter
    cells, foam = {}, {}
    half, depth = 74, 46
    for y in range(o[1] - 80, o[1] + 81):
        for x in range(o[0] - 80, o[0] + 81):
            dx, dy = x - o[0], y - o[1]
            a = (dx * u[0] + dy * u[1]) / (sq if u[1] else 1)     # along the travel (0 = crest)
            k = -dx * u[1] + dy * u[0]                            # across it
            if abs(k) > half:
                continue
            edge = 2.5 * math.sin(k * 0.13 + i * math.pi / 3) + 1.0 * math.sin(k * 0.31 - i * math.pi / 1.5)
            tail = -depth + 4 * math.sin(k * 0.17 + i)
            end = 1 - (abs(k) / half) ** 6                        # the wave thins out at its ends
            if not tail * end <= a <= edge * end:
                continue
            t = (a - tail) / max(1, edge - tail)                  # 0 at the back, 1 at the crest
            if t > 0.9:
                foam[(x, y)] = SEA[0] if (x + y + i) % 3 else SEA[1]
            else:
                col = SEA[1] if t > 0.8 else SEA[4] if t > 0.7 else SEA[2] if t > 0.45 else SEA[3]
                if t < 0.4 and (round(k) + i * 3) % 11 == 0:
                    col = SEA[2]                                  # streaks of light in the water
                cells[(x, y)] = fade(col, 120 + 120 * t)
    # spray thrown ahead of the crest
    for j in range(14):
        k = -half + 8 + j * 10 + 3 * math.sin(j + i)
        a = 4 + ((j * 5 + i * 3) % 7)
        foam[px((o[0] + u[0] * a * sq - u[1] * k, o[1] + u[1] * a * sq + u[0] * k))] = fade(SEA[0], 230)
    front.glow(cells)
    front.glow(foam)


# --- on a target ----------------------------------------------------------------
def draw_rend_flurry(back, front, o, i, view):
    """Assassin II, on the target: six quick cuts, each leaving a Rend mark."""
    angles = [-35, 40, -65, 15, -10, 60]
    marks = {}
    for k in range(min(6, i // 2 + 1)):
        u = vec(angles[k])
        c = (o[0] + ((k * 5) % 7) - 3, o[1] + ((k * 3) % 5) - 2)
        cut = {}
        if k == i // 2 and i < 12:
            n = 9 if i % 2 == 0 else 7
            line(cut, at(c, u, -n + 2, 1), at(c, u, n - 2, 1), REND[1])
            line(cut, at(c, u, -n + 3, -1), at(c, u, n - 3, -1), REND[0] if i % 2 == 0 else REND[1])
            line(cut, at(c, u, -n), at(c, u, n), SLASH[0] if i % 2 == 0 else REND[0])
            front.glow(cut)
            if i % 2 == 0:
                dr = {}
                for j in range(3):
                    dr[px(at(c, u, n - 1 + j * 2, -1 - j))] = REND[1]
                front.glow(dr)
        else:
            line(marks, at(c, u, -5, 1), at(c, u, 5, 1), fade(REND[3], 200 if i < 10 else 110))
            line(marks, at(c, u, -6), at(c, u, 6), fade(REND[2], 230 if i < 10 else 130))
    front.glow(marks)


def _fox_streak(f, c, u, i):
    """Fox Step: a hearth-orange streak behind the dash, flickering like flame."""
    cells = {}
    for j in range(36):
        if (j + i) % 5 == 4 and j > 10:
            continue
        t = j / 36
        for k in (-2, -1, 0, 1, 2):
            if abs(k) == 2 and (t > 0.5 or (j + i) % 2):
                continue
            if abs(k) == 1 and t > 0.8:
                continue
            col = HEARTH[0] if k == 0 and t < 0.4 else HEARTH[1] if abs(k) <= 1 and t < 0.6 else HEARTH[2]
            wav = math.sin(j * 0.5 + i * 1.6) * t * 2
            cells[px(at(c, u, -j - 3, k + wav))] = fade(col, 230 * (1 - t) + 25)
    f.glow(cells)
    emb = {}
    for k in range(4):
        q = at(c, u, -8 - k * 8 - (i % 2) * 3, (-3 if k % 2 else 3) * (1 + k * 0.2))
        emb[px((q[0], q[1] - i % 3))] = HEARTH[1]
    f.glow(emb)


def fox_step_frame(deg, i, s=96):
    f = Frame((s, s))
    _fox_streak(f, (s // 2, s // 2 - 10), vec(deg), i)
    return f.image()


def fox_step_sheet():
    """16 directions x 4 frames, 96 x 96, centred on the hero's anchor: drawn under him while he
    dashes (the game draws his after-images)."""
    s, n = 96, 4
    im = Image.new('RGBA', (s * n, s * 16), (0, 0, 0, 0))
    for r in range(16):
        for i in range(n):
            im.alpha_composite(fox_step_frame(r * 22.5, i, s), (i * s, r * s))
    return im


# ---------------------------------------------------------------------------
# The effects
# ---------------------------------------------------------------------------
GROUND = dict(directional=False)
EFFECTS = [
    Effect('shield-bash', 'Shield Bash', draw_shield_bash, 8, SWING, SWING_O, True, starts=0),
    Effect('cleave', 'Cleave', draw_cleave, 8, SWING, SWING_O, True, starts=0),
    Effect('avalanche-swing', 'Avalanche Swing', draw_avalanche, 8, SWING, SWING_O, True, starts=0),
    Effect('flare-slash', 'Flare Slash', draw_flare_slash, 8, SWING, SWING_O, True, starts=0),
    Effect('dawnbreaker-cut', 'Dawnbreaker Cut', draw_dawnbreaker, 8, SWING, SWING_O, True, starts=0),
    Effect('iron-oath', 'Iron Oath', draw_iron_oath, 15, (128, 112), (64, 84),
           segments={'start': [0, 5], 'loop': [5, 11], 'end': [11, 15]},
           notes='the ring is the taunt (3 tiles); loop the shell while the barrier holds, then the end'),
    Effect('ground-slam', 'Ground Slam', draw_ground_slam, 8, (144, 96), (72, 62)),
    Effect('whirlwind', 'Whirlwind', draw_whirlwind, 6, (128, 96), (64, 70), fps=16, segments={'loop': [0, 6]},
           notes='loop while he spins (2 s); the hero turns a quarter every attack frame under it'),
    Effect('blood-rush', 'Blood Rush', draw_blood_rush, 10, (112, 112), (56, 88),
           segments={'start': [0, 4], 'loop': [4, 10]}, notes='the loop stays on him for the 6 s of the rush'),
    Effect('frost-nova', 'Frost Nova', draw_frost_nova, 10, (144, 104), (72, 68)),
    Effect('mending-rain', 'Mending Rain', draw_mending_rain, 14, (112, 136), (56, 112),
           segments={'start': [0, 4], 'loop': [4, 10], 'end': [10, 14]},
           notes='the cloud follows him: loop for the 6 s of rain, then the end'),
    Effect('tide-song', 'Tide Song', draw_tide_song, 10, (144, 96), (72, 66),
           notes='one pulse: play it every 2 s for the 10 s the song lasts'),
    Effect('wickhaven-stand', 'Wickhaven Stand', draw_wickhaven_stand, 15, (128, 112), (64, 84),
           segments={'start': [0, 4], 'loop': [4, 8], 'end': [8, 15]},
           notes='loop for the 3 s of Block, then play the end'),
    Effect('beacon', 'Beacon', draw_beacon, 12, (112, 160), (56, 136),
           segments={'start': [0, 6], 'loop': [6, 12]}, notes='the loop is the aura: keep it on him while it lasts'),
    Effect('starfall-zone', 'Starfall circle', draw_starfall_zone, 6, (96, 64), (48, 38), place='target-ground',
           segments={'loop': [0, 6]}, notes='on the ground where the arrows fall, while they fall'),
    Effect('venom-cloud', 'Venom cloud', draw_venom_cloud, 12, (96, 72), (48, 48), place='target-ground',
           segments={'start': [0, 3], 'loop': [3, 9], 'end': [9, 12]},
           notes='on the ground where the Venom Arrow hit: loop for 4 s, then the end'),
    Effect('great-wave', 'Great Wave', draw_great_wave, 6, (176, 176), (88, 88), True, place='moving',
           segments={'loop': [0, 6]},
           notes='a wall of water: the game moves it from behind Lio across the whole field along his aim '
                 '(about 8 tiles/s); one row per direction it rolls'),
    Effect('rend-flurry', 'Rend Flurry', draw_rend_flurry, 12, (48, 48), (24, 24), place='target', fps=20,
           notes='over the target: six cuts, two frames each'),
]
BY_NAME = {e.name: e for e in EFFECTS}


# ---------------------------------------------------------------------------
# The Arts: what plays for each (written next to the sheets as arts.json)
# ---------------------------------------------------------------------------
class Art:
    def __init__(self, name, title, source, stance, action, effects=(), projectiles=(), summon=None,
                 notes=''):
        self.name, self.title, self.source, self.stance, self.action = name, title, source, stance, action
        self.effects, self.projectiles, self.summon, self.notes = list(effects), list(projectiles), summon, notes


ARTS = [
    # Knight (sword and shield)
    Art('shield-bash', 'Shield Bash', 'Knight I', 'knight', 'attack', ['shield-bash'],
        notes='the front enemy is stunned 1 s, Dazzled and taunted for 3 s; play light-hit on it'),
    Art('iron-oath', 'Iron Oath', 'Knight II', 'knight', 'cast', ['iron-oath'],
        notes='on the release frame the challenge ring runs out: every enemy within 3 tiles is taunted for 4 s; '
              'the shell loops on Lio while the barrier holds (6 s, or until it breaks), then shatters'),
    Art('rally-banner', 'Rally Banner', 'Knight III', 'knight', 'cast', summon='rally-banner',
        notes='the banner is planted 1 tile in front of Lio on the release frame: plant, then wave for 8 s, '
              'then fade; its aura ring is 2.5 tiles across, and enemies inside it attack the banner'),
    Art('wickhaven-stand', 'Wickhaven Stand', 'Knight Affinity (Humans)', 'knight', 'cast', ['wickhaven-stand'],
        notes='Lio holds the last cast frame while the dome loops (3 s of total Block), then the end bursts '
              'and hits everything within 3 tiles'),
    # Breaker (two-handed)
    Art('cleave', 'Cleave', 'Breaker I', 'heavy', 'attack', ['cleave'], notes='smash-hit on every enemy in front'),
    Art('ground-slam', 'Ground Slam', 'Breaker II', 'heavy', 'attack', ['ground-slam'],
        notes='the shockwave starts on the hit frame round Lio; 2 Chill on everything within 2.5 tiles'),
    Art('whirlwind', 'Whirlwind', 'Breaker III', 'heavy', 'attack', ['whirlwind'],
        notes='after his wind-up (attack frames 0-3) Lio spins for 2 s: he holds his swing frame (index 4) and '
              'turns a quarter every attack frame (from his aim, clockwise) while the whirlwind loops round him; '
              'he can walk at half speed; everything within 1.5 tiles takes a hit every 0.4 s (smash-hit); then '
              'frames 5-7 to finish'),
    Art('avalanche-swing', 'Avalanche Swing', 'Breaker Affinity (Orcs)', 'heavy', 'attack', ['avalanche-swing'],
        notes='Freezes everything in the arc; smash-hit on each'),
    # Assassin (twin daggers)
    Art('fox-step', 'Fox Step', 'Assassin I', 'daggers', 'run_attack', ['fox-step'],
        notes='the game slides Lio 4 tiles along the aim over the 8 frames, the fox-step streak under him '
              'and his after-images behind; slash-hit on every enemy he passes'),
    Art('rend-flurry', 'Rend Flurry', 'Assassin II', 'daggers', 'attack', ['rend-flurry'],
        notes='play his attack twice, fast (60 ms frames); the flurry plays on the target from his first hit frame'),
    Art('blood-rush', 'Blood Rush', 'Assassin III', 'daggers', 'cast', ['blood-rush'],
        notes='+40% attack speed and +20% damage for 6 s (each kill adds 1 s): the loop stays on him and his '
              'attacks play that much faster'),
    Art('pack-hunt', 'Pack Hunt', 'Assassin Affinity (Beastkin)', 'daggers', 'cast', projectiles=['spirit-fox'],
        notes='three spirit foxes run out from behind Lio along the aim, 150 ms apart, through every enemy '
              'in the line'),
    # Archer (bow)
    Art('piercing-shot', 'Piercing Shot', 'Archer I', 'bow', 'attack', projectiles=['piercing-shot'],
        notes='leaves from the bow, like his arrows (projectile-spawns.json)'),
    Art('volley', 'Volley', 'Archer II', 'bow', 'attack', projectiles=['volley-arrow'],
        notes='5 arrows from the bow in a fan, 15 degrees apart'),
    Art('venom-arrow', 'Venom Arrow', 'Archer III', 'bow', 'attack', ['venom-cloud'], ['venom-arrow'],
        notes='leaves from the bow; where it hits, the venom cloud opens on the ground for 4 s: 3 Venom on the '
              'target, then 1 more every 0.5 s on everything inside'),
    Art('starfall-volley', 'Starfall Volley', 'Archer Affinity (Elves)', 'bow', 'cast', ['starfall-zone'],
        ['starfall-arrow'],
        notes='the circle opens on the target area; silver arrows fall into it for 3 s, about 5 a second'),
    # Mage (staff)
    Art('mending-rain', 'Mending Rain', 'Mage I', 'staff', 'cast', ['mending-rain'],
        notes='the cloud gathers over Lio on the release frame and follows him for 6 s: heals 2% max HP a '
              'second; enemies within 2 tiles are Soaked'),
    Art('tide-song', 'Tide Song', 'Mage II', 'staff', 'cast', ['tide-song'],
        notes='a pulse every 2 s for 10 s, centred on Lio as he moves: Soaks everything within 2.5 tiles'),
    Art('frost-nova', 'Frost Nova', 'Mage III', 'staff', 'cast', ['frost-nova'],
        notes='3 Chill on everything within 2.5 tiles'),
    Art('great-wave', 'Great Wave', 'Mage Affinity (Merfolk)', 'staff', 'cast', ['great-wave'],
        notes='the wave rolls from behind Lio across the whole field; it always double-casts: a second '
              'wave 0.5 s behind the first'),
    # Artificer (crossbow)
    Art('bellows-bomb', 'Bellows Bomb', 'Artificer I', 'crossbow', 'attack', projectiles=['bellows-bomb'],
        notes='lobbed from the crossbow (its spawn point); bomb-blast, 3 Burn'),
    Art('ballista-turret', 'Ballista Turret', 'Artificer II', 'crossbow', 'cast', projectiles=['ballista-bolt'],
        summon='ballista-turret',
        notes='built 1 tile in front of Lio; turns to face its target and fires a ballista-bolt every 1.5 s '
              'for 12 s (each bolt applies 1 Burn), then breaks'),
    Art('clockwork-hound', 'Clockwork Hound', 'Artificer III', 'crossbow', 'cast', summon='clockwork-hound',
        notes='wound up beside Lio, fights for 15 s (its bites Burn), then winds down'),
    Art('forge-golem', 'Forge Golem', 'Artificer Affinity (Dwarves)', 'crossbow', 'cast', summon='forge-golem',
        notes='rises out of a molten pool beside Lio, fights for 15 s, then crumbles'),
    # Story Arts (any weapon)
    Art('flare-slash', 'Flare Slash', 'Story Art (Ch 5)', 'any', 'attack', ['flare-slash'],
        ['flare-arrow', 'flare-bolt'],
        notes='its shape follows the weapon: the gold arc with a melee weapon, a flare-arrow from the bow, a '
              'flare-bolt from the staff or crossbow (from their spawn points)'),
    Art('dawnbreaker-cut', 'Dawnbreaker Cut', 'Story Art (Arc 4)', 'any', 'attack', ['dawnbreaker-cut'],
        notes='the arc rolls on 2.5 tiles in front of him; flare-hit on everything it crosses'),
    Art('beacon', 'Beacon', 'Story Art (Arc 8)', 'any', 'cast', ['beacon'],
        notes='the aura loop stays on him while it lasts: +10% damage, regen'),
]
ARTS_BY_NAME = {a.name: a for a in ARTS}


def effect_files(e):
    """The sheet names an effect is written as: <name>-back and -front when it wraps round the
    hero, else <name>."""
    if e.place == 'hero':
        return [f'{e.name}-back', f'{e.name}-front']
    return [e.name]
