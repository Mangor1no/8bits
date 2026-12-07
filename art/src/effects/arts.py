"""Light Arts: what each Art looks like, on top of the hero's own motion.

An Art is the hero playing one of his actions (his weapon's `attack`, or the `cast` every stance
has) plus effect sheets the game lays over him, where he aims, or on a target:

- **Swing overlays** (`shield-charge`, `cleave`, ...) play frame for frame with his `attack`, one row
  per direction (down, left, right, up), in a big cell with his anchor at its `anchor`.
- **Ground effects** (`ground-slam`, `whirlwind`, `hallowed-ground`, `beacon`, ...) are one row, centred on his
  anchor (or on the spot they are cast at), and start on his hit or release frame (index 4).
- Effects that wrap round him come in two sheets: `-back` (drawn under him) and `-front` (over
  him). The ring on the ground splits at his feet; a swing behind him (facing up) goes on the back.
- A few have **segments**: `start` plays once, `loop` repeats while the Art lasts, `end` once.

Projectiles the Arts fire (Dawn Shield, Riptide Lance, Frost Comet, Venom Arrow, the spirit foxes...) are
in `projectiles.py`; the turret and the golem are in `summons.py`.
"""
import math

from PIL import Image, ImageOps

from effects.projectiles import (Frame, rgba, fade, vec, at, px, line, tri, disc, ring, sparkle, star, burst,
                                 mine_body, EMBER, IRON,
                                 STEEL, SILVER, FLARE, FROST, VENOM)

DIRS = ['down', 'left', 'right', 'up']
FACE = {'down': 90.0, 'right': 0.0, 'up': 270.0, 'left': 180.0}

# the elements' colours (hero-builds.md §8), light -> dark
LIGHT = ('#FFFFFF', '#FFF3C4', '#FFD45A', '#E8A030', '#A86A18')
ICE = ('#FFFFFF', '#DFF4FF', '#9ED8F4', '#5AA8D8', '#2E6A9A')
HEARTH = ('#FFF6D8', '#FFD08A', '#FF9A3A', '#D8602A', '#8A3A1A')
SEA = ('#FFFFFF', '#BFF0E8', '#5FD0C0', '#2E8C86', '#1E5E66')
SLASH = ('#FFFFFF', '#E6ECF2', '#B8C4D0', '#7E8A98')
REND = ('#FFD8D0', '#F05A50', '#B02C38', '#5A1824')
BLOOD = ('#FFE8C8', '#FF9A3A', '#F05A50', '#B02C38', '#5A1824')
BLIGHT = '#4A2E5A'                                       # the stain Venom leaves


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
    """Knight Affinity (Humans): he leaps and lands shield-first; a ring rushes in, dragging every enemy
    within 4 tiles to him; a dome of light closes over him (3 s of total Block), then bursts outward."""
    if i == 0:
        burst(front, (o[0], o[1] + 2), 1, 5, LIGHT, rays=8, reach=6, core=5)
        du = {}                        # he lands: dust thrown out
        for k in range(8):
            a = 2 * math.pi * k / 8
            disc(du, (o[0] + 12 * math.cos(a), o[1] + 5 * math.sin(a) - 1), 2.5, fade('#C8BCA8', 200))
        split_glow(back, front, du, o[1])
    if i <= 3:                         # the pull: a ring rushing in, chevrons pointing at him
        r = 60 - i * 12
        ground_ring(back, front, o, r, LIGHT[2], alpha=230, width=2, gap=2, phase=i * 0.3)
        ch = {}
        for k in range(10):
            a = 2 * math.pi * k / 10 + 0.4
            q = (o[0] + (r - 5) * math.cos(a), o[1] + (r - 5) * 0.45 * math.sin(a))
            v = (-math.cos(a), -0.45 * math.sin(a))
            m = math.hypot(*v)
            v = (v[0] / m, v[1] / m)
            line(ch, q, at(q, v, -3, 2.5), LIGHT[1])
            line(ch, q, at(q, v, -3, -2.5), LIGHT[1])
        split_glow(back, front, ch, o[1])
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
# The Knight
# ---------------------------------------------------------------------------
def draw_shield_charge(back, front, o, i, view):
    """Knight I, frame for frame with his run attack while the game slides him 3 tiles: a bow of
    gold light on his shield, streaks and dust behind him, and a flash when he rams."""
    face = FACE[view]
    u = vec(face)
    c = (o[0], o[1] - CHEST)
    L = _layer(back, front, view)
    if 1 <= i <= 7:
        sh = {}                        # the shock front bowed out ahead of the shield
        for w in range(3):
            r = 13 + (i % 2) - w
            for k in range(-64, 65, 3):
                if w == 2 and abs(k) > 40:
                    continue
                a = math.radians(face + k)
                sh[px((c[0] + r * math.cos(a), c[1] + r * 0.8 * math.sin(a)))] = fade(LIGHT[w], 255 - abs(k) * 2)
        L.glow(sh)
        st = {}                        # streaks behind him
        for k, side in enumerate((-9, -4, 1, 6, 10)):
            s0 = 11 + ((k * 3 + i * 4) % 5)
            for j in range(8 + (k * 5 + i * 3) % 6):
                st[px(at(c, u, -s0 - j, side))] = fade(LIGHT[1] if j < 3 else LIGHT[2], 220 - j * 20)
        (front if view == 'up' else back).glow(st)
        du = {}                        # dust kicked up at his heels
        for k in range(3):
            q = at(o, u, -9 - k * 5 - (i % 2) * 2, (k - 1) * 3)
            disc(du, (q[0], q[1] - (i % 3)), 2.4 - k * 0.5, fade('#C8BCA8', 200 - k * 55))
        (front if view == 'up' else back).glow(du)
    if i >= 5:                         # the ram
        burst(L, at(c, u, 16), i - 5, 4, LIGHT, rays=10, reach=10, core=5, ring_at=10)


def draw_hallowed_ground(back, front, o, i, view):
    """Knight III: his sword goes into the ground; cracks of light run out to a circle 2.5 tiles
    across and the ground inside glows, runes turning round its rim and light rising off it.
    Enemies inside are taunted and burn. Start, loop while it lasts (8 s), end."""
    R = 40
    if i == 0:
        burst(front, (o[0], o[1] - 2), 1, 5, LIGHT, rays=10, reach=10, core=6)
    if i <= 4:                         # start: the cracks run out, the ring opens
        reach = R * (i + 1) / 5
        cr = {}
        for k in range(8):
            a = 2 * math.pi * k / 8 + 0.2
            q0 = o
            for j in range(1, int(reach // 4) + 1):
                jit = 0.3 * math.sin(j * 1.9 + k * 2.7)
                q = (o[0] + 4 * j * math.cos(a + jit), o[1] + 4 * j * 0.45 * math.sin(a + jit))
                line(cr, q0, q, fade(LIGHT[1] if j % 2 else LIGHT[2], 240))
                q0 = q
        split_glow(back, front, cr, o[1])
        ground_ring(back, front, o, reach, LIGHT[1], width=2)
    if i >= 4:
        al = 1.0 if i < 10 else 1 - (i - 9) * 0.22
        t = (i - 4) % 6
        ground_disc(back, front, o, R, LIGHT[2], 55 * al)
        ground_ring(back, front, o, R, LIGHT[2], alpha=255 * al, width=2)
        ground_ring(back, front, o, R - 6, LIGHT[1], alpha=190 * al, gap=3, phase=t * 0.026)
        ground_ring(back, front, o, R * 0.5, LIGHT[1], alpha=150 * al, gap=2, phase=-t * 0.04)
        rn = {}                        # runes round the rim, a step a frame (one rune per loop)
        for k in range(10):
            a = 2 * math.pi * k / 10 + t * math.pi / 30
            x, y = px((o[0] + (R - 3) * math.cos(a), o[1] + (R - 3) * 0.45 * math.sin(a)))
            for d in ((0, 0), (0, -1), (0, -2), (1 if k % 2 else -1, -1)):
                rn[(x + d[0], y + d[1])] = fade(LIGHT[0], 255 * al)
        split_glow(back, front, rn, o[1])
        ry = {}                        # light rising off the ring
        for k in range(12):
            a = 2 * math.pi * k / 12 + 0.13
            ph = (t + k * 2) % 6
            b = (o[0] + R * math.cos(a), o[1] + R * 0.45 * math.sin(a))
            for j in range(4):
                ry[px((b[0], b[1] - 2 - ph * 3 - j))] = fade(LIGHT[1] if j == 0 else LIGHT[2],
                                                            max(0, 220 - ph * 35 - j * 40) * al)
        split_glow(back, front, ry, o[1])


# ---------------------------------------------------------------------------
# The Breaker's rift
# ---------------------------------------------------------------------------
RIFT = (224, 224)
RIFT_O = (112, 120)


def draw_avalanche_rift(back, front, o, i, view):
    """Breaker Affinity (Orcs): the axe comes down and a rift of ice tears along the ground 5 tiles
    ahead: spikes burst up one after another (two a frame), Freezing what they catch, then shatter."""
    u = vec(FACE[view])
    cr = {}                            # the crack running ahead of the spikes
    reach = min(96, 14 + i * 16)
    q0 = at(o, u, 8)
    for j in range(int((reach - 8) // 3)):
        q = at(o, u, 8 + 3 * (j + 1), 1.4 * math.sin(j * 1.7))
        line(cr, q0, q, fade(ICE[4] if j % 2 else ICE[3], 230 if i < 9 else 110))
        q0 = q
    split_glow(back, front, cr, o[1])
    for k in range(10):
        age = i - k / 2
        if age < 0:
            continue
        base = at(o, u, 14 + 8 * k, 2.5 if k % 2 else -2.5)
        if i < 8:
            h = min(1.0, (age + 1) / 2) * (10 + k * 1.2 + (k % 3) * 3)    # growing as the rift runs on
            split(back, front, o, spike({}, base, h, 3.0, ICE), ICE[4])
            if age < 1.5:              # snow thrown up as it bursts out
                sn = {}
                for m in range(5):
                    a = math.radians(-160 + m * 35)
                    r = 3 + age * 4
                    sn[px((base[0] + r * math.cos(a), base[1] - 2 + r * 0.7 * math.sin(a)))] = ICE[0]
                split_glow(back, front, sn, o[1])
        else:                          # shatter: shards fly up and out
            t = i - 8
            sh = {}
            for m in range(4):
                a = math.radians(-90 + (m - 1.5) * 35 + k * 7)
                q = (base[0] + (3 + t * 3) * math.cos(a), base[1] - 6 + (3 + t * 3) * math.sin(a) + t * t * 0.6)
                sh[px(q)] = fade(ICE[0] if m % 2 else ICE[1], 255 - t * 60)
                sh[px((q[0] + 1, q[1]))] = fade(ICE[2], 255 - t * 60)
            split_glow(back, front, sh, o[1])
    if 2 <= i <= 10:                   # cold mist along the line
        mi = {}
        for k in range(6):
            q = at(o, u, 20 + k * 13, 4 * math.sin(k + i * 0.7))
            disc(mi, (q[0], q[1] - 4 - (i - 2) * 0.8), 2.5, fade(ICE[1], 120 - abs(i - 6) * 12))
        front.glow(mi)


# ---------------------------------------------------------------------------
# The Artificer's mines
# ---------------------------------------------------------------------------
def draw_mine_armed(back, front, o, i, view):
    """Clockwork Mines: a mine where it landed. Start: it bounces, settles, its legs click out and its
    lamp comes on; loop: the lamp blinks, a ring pulsing out on each blink, until something steps near."""
    hop = (3, 1, 0, 0)[i] if i < 4 else 0
    c = (o[0], o[1] - 3 - hop)
    if i == 0:                                          # the dust it kicks up landing
        front.glow({px((o[0] + dx, o[1] - 1)): fade('#C8BCA8', 200) for dx in (-6, -5, 5, 6)})
    front.glow(disc({}, (o[0], o[1]), 4.5, fade('#1E1A22', 70), squash=0.45))   # its shadow
    legs = {}
    if i >= 2:                                          # three little legs, clicked out
        for dx in (-5, 0, 5):
            legs[px((o[0] + dx, o[1] - (0 if dx else 1)))] = IRON[1]
            legs[px((o[0] + dx * 0.8, o[1] - 1 - (0 if dx else 1)))] = IRON[0]
        front.piece(legs)
    lit = i == 3 or (i >= 4 and i % 4 < 2)
    body = {}
    mine_body(body, c, 0.5, EMBER[1] if lit else '#5A2A22')
    front.piece(body)
    if lit:
        front.glow({px((c[0], c[1] - 3)): EMBER[0], px((c[0], c[1] - 4)): fade(EMBER[1], 200)})
    if i >= 4 and i % 4 == 0:
        front.glow(ring({}, (o[0], o[1]), 8, fade(EMBER[1], 150), squash=0.45, gap=1))


# ---------------------------------------------------------------------------
# The Mage
# ---------------------------------------------------------------------------
def draw_comet_mark(back, front, o, i, view):
    """Frost Comet, while it falls: its shadow on the ground growing and a ring of frost closing in on
    the spot, so enemies can see it coming. Played once over the fall (the game stretches it)."""
    t = i / 7
    front.glow(disc({}, o, 3 + 13 * t, fade('#123A54', 60 + 70 * t), squash=0.45))
    r = 26 - 14 * t
    front.glow(ring({}, o, r, fade(FROST[1] if i % 2 else FROST[2], 180 + 60 * t), squash=0.45, gap=1,
                    phase=i * 0.2))
    ch = {}
    for k in range(4):                                  # four ticks pointing in at the spot
        a = math.pi / 4 + k * math.pi / 2
        q = (o[0] + (r + 3) * math.cos(a), o[1] + (r + 3) * 0.45 * math.sin(a))
        line(ch, q, (o[0] + (r - 2) * math.cos(a), o[1] + (r - 2) * 0.45 * math.sin(a)), FROST[0])
    front.glow(ch)


DEEP = '#123A44'


def draw_maelstrom(back, front, o, i, view):
    """Mage III: a whirlpool opens where he aims: three arms of sea water spiral in to a dark eye,
    foam on the arms, drops swept round and down. Start, loop while it lasts (4 s), end."""
    if i < 3:
        s, al = 0.4 + 0.2 * i, 1.0
    elif i < 9:
        s, al = 1.0, 1.0
    else:
        s, al = 1.0 - (i - 8) * 0.18, 1.0 - (i - 8) * 0.25
    R, sq = 34 * s, 0.5
    ph = ((i - 3) % 6) * (2 * math.pi / 3) / 6          # one loop turns it by an arm
    cells = {}
    for y in range(int(o[1] - R * sq) - 1, int(o[1] + R * sq) + 2):
        for x in range(int(o[0] - R) - 1, int(o[0] + R) + 2):
            dx, dy = x - o[0], (y - o[1]) / sq
            r = math.hypot(dx, dy)
            if r > R:
                continue
            f = r / max(1, R)
            v = math.cos(3 * (math.atan2(dy, dx) + ph) + r * 0.32)
            if f < 0.16:
                col = DEEP
            elif v > 0.78:
                col = SEA[0] if v > 0.94 else SEA[1]
            else:
                col = SEA[4] if f < 0.35 else SEA[3] if v < -0.2 else SEA[2]
            a = 235 if f < 0.82 else 235 * (1 - f) / 0.18
            cells[(x, y)] = fade(col, a * al)
    front.glow(cells)
    ground_ring(back, front, o, R + 1, SEA[1], squash=sq, alpha=200 * al, gap=2, phase=-ph)
    dr = {}                            # drops swept round and in
    for k in range(8):
        a = 2 * math.pi * k / 8 + ph * 1.6
        r = R * (0.95 - ((k * 3 + i) % 5) * 0.12)
        dr[px((o[0] + r * math.cos(a), o[1] + r * sq * math.sin(a) - 3))] = fade(SEA[0], 230 * al)
    front.glow(dr)


def _nz(x, y, z=0):
    """A fixed pseudo-random value in [0, 1) for a pixel (foam, speckles)."""
    return ((x * 73856093) ^ (y * 19349663) ^ (z * 83492791)) % 1000 / 1000


WAVE_H = 42                                             # the crest, in pixels above the ground (Lio is 46)
WAVE = ('#FFFFFF', '#B8F0F4', '#5CC6DC', '#2C8AB4', '#1A5684')   # foam, light, mid, deep, the hollow
WAVE_INK = '#0E2E4E'


def _wave_profile(i):
    """The wave's side profile for frame i, in (a along its travel, z up): a long swell behind, the crest,
    a lip curling over a hollow and down to the foot in front. Returns {(a, z): colour} for the water,
    {(a, z): colour} for the hollow (the inside of the tube), and the top of each column."""
    from PIL import ImageDraw
    H = WAVE_H
    lean = 1.2 * math.sin(i * math.pi / 3)            # the lip reaching forward and drawing back
    pts = [(-38.0, 0.0)]
    for k in range(1, 20):                             # the swell, rising smoothly to the crest
        t = k / 19
        pts.append((-38 + 38 * t, H * (0.5 - 0.5 * math.cos(math.pi * t)) ** 1.15))
    lip = [(3, H + 0.6), (7, H + 0.2), (11 + lean * 0.4, H - 2.5), (14.5 + lean, H - 6.5), (16.5 + lean, H - 11),
           (16.5 + lean, H - 15), (15 + lean, H - 17.5),           # the lip's tip, pointing down
           (13 + lean * 0.6, H - 15.5), (10.5, H - 13.5), (8, H - 13), (5.5, H - 14.5)]   # under the lip
    wall = [(4, H - 18), (3.6, H - 23), (4.6, H - 29), (7, H - 34.5), (10.5, H - 38.5), (14.5, H - 41), (18, 0)]
    A0, Z0 = 40, 2

    def raster(poly):
        im = Image.new('L', (A0 + 28, H + 6), 0)
        ImageDraw.Draw(im).polygon([(x + A0, H + Z0 - z) for x, z in poly], fill=255)
        return {(x - A0, H + Z0 - y) for y in range(im.size[1]) for x in range(im.size[0]) if im.getpixel((x, y))}
    cells = {q for q in raster(pts + lip + wall) if q[1] >= 0}
    tube = raster(lip[-5:] + [(14 + lean, H - 22), (11, H - 28)] + wall[:3]) - cells
    top = {}
    for (a, z) in cells:
        top[a] = max(top.get(a, -1), z)
    # how deep each cell is inside the water (for stripes that follow its surface)
    depth, edge = {}, [q for q in cells if any(n not in cells for n in
                                               ((q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)))]
    for q in edge:
        depth[q] = 0
    frontier = edge
    while frontier:
        nxt = []
        for (x, y) in frontier:
            for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if n in cells and n not in depth:
                    depth[n] = depth[(x, y)] + 1
                    nxt.append(n)
        frontier = nxt
    water = {}
    for (a, z) in cells:
        d = depth[(a, z)]
        nz = _nz(a // 3, z // 2, i)
        if (-8 <= a <= 10 and top[a] - z <= 2) or (a > 4 and H - 18 <= z < H - 14):
            col = WAVE[0] if nz > 0.2 else WAVE[1]        # foam on the crest and along the lip's tip
        elif z <= 2 and a > 10:
            col = WAVE[0] if nz > 0.35 else WAVE[1]       # white water at the foot
        elif a > 4 and z > H - 20 and (a, z - 1) not in cells:
            col = WAVE[4]                                 # the lip's shadowed underside
        elif a > 2 and z > H - 22 and z < H - 14:
            col = WAVE[4]                                 # the hollow's back wall, in shadow
        elif (d + (a - i * 2) // 6) % 6 == 3 and d > 1:
            col = WAVE[1] if z > H * 0.5 else WAVE[2]     # stripes of light following the surface
        elif a > 2:
            col = WAVE[3]                                 # the face below the hollow
        elif d <= 1 and (a - i * 2) % 8 == 0 and 3 < z < H - 4:
            col = WAVE[1]                                 # ridges of light rolling up the swell
        elif d <= 1:
            col = WAVE[2] if z > H * 0.6 else WAVE[3] if z > H * 0.25 else WAVE[4]
        else:
            col = WAVE[2] if z > H * 0.45 else WAVE[3]
        water[(a, z)] = col
    inside = {q: (WAVE[4] if (q[0] + q[1]) % 7 else WAVE[3]) for q in tube}
    return water, inside, top


_WAVE_CACHE = {}


def _wave(i, sc):
    """The profile scaled by sc (the wave is lower towards its ends), cached: {(a, z): (colour, z0)}."""
    key = (i, round(sc * 40))
    if key not in _WAVE_CACHE:
        if ('base', i) not in _WAVE_CACHE:
            _WAVE_CACHE[('base', i)] = _wave_profile(i)
        water, inside, _ = _WAVE_CACHE[('base', i)]
        s_ = key[1] / 40
        out = {}
        for (a, z), col in list(inside.items()) + list(water.items()):
            out[(round(a * s_), round(z * s_))] = (col, z)
        _WAVE_CACHE[key] = out
    return _WAVE_CACHE[key]


GROW = (0.22, 0.36, 0.52, 0.68, 0.83, 0.94)             # the start: how tall it has risen, frame by frame


def _foam(x, y, j, light=0.25):
    """Foam in clumps of 2 x 2: mostly white, flecked with pale water."""
    return WAVE[0] if _nz(x // 2, y // 2, j) > light else WAVE[1]


def draw_great_wave(back, front, o, i, view):
    """Mage Affinity (Merfolk): a breaking wave rolls along his aim. It rises out of the ground over its
    start (frames 0-5, from a quarter of its height to full) and loops at full height (6-11), as tall as
    Lio. Coming at you: a foam crest with claws of foam hanging over its lip, a shadow under the lip, the
    face streaked as the water is pulled down, white water splashing at its foot. Side-on: a row of its
    curl, receding. Going away: its glossy back, lighter where it thins towards the top, ridges rolling up
    it, foam and spray along the crest. Foam is left on the ground behind it. The anchor is the middle of
    the wave's foot; the game moves it."""
    j = i % 6                                           # the loop's phase
    g = GROW[i] if i < 6 else 1.0
    u = vec(FACE[view])
    n = (-u[1], u[0])
    half = round(60 * (0.55 + 0.45 * g))
    H = WAVE_H * g

    def taper(k):                                       # rounded shoulders over the last 35% of each side
        f = (abs(k) - half * 0.65) / (half * 0.35)
        return 1.0 if f <= 0 else math.sqrt(max(0.0, 1 - f * f))

    def swell(k):
        return 0.88 + 0.08 * math.sin(k * 0.11 - j * math.pi / 3) + 0.04 * math.sin(k * 0.29 + j * math.pi / 1.5)
    cells = {}
    if view == 'right':                                 # side-on: its curl, again and again into the distance
        for k in (-48, -24, 0, 24, 48):
            kk = k * (0.55 + 0.45 * g)
            sc = (0.62 + 0.38 * taper(kk * 1.1) if k < 0 else 1.0) * swell(k) * g
            piece = {}
            for (a, z), (col, z0) in _wave(j, sc).items():
                piece[(round(o[0] + a), round(o[1] + kk - z))] = col
            front.piece(piece, WAVE_INK)
    else:                                               # a row of five waves, like the five curls side-on
        spread = 0.55 + 0.45 * g
        lh = 19 * spread                                # each wave's half width (neighbours overlap)
        order = [(-24, 4), (24, 4), (-48, 0), (48, 0), (0, 0)]   # the two set back first, the middle one last
        if view == 'up':
            order = [(c, -dy) for c, dy in order]
        for c, dy in order:
            piece = {}
            cx = o[0] + c * spread
            yb0 = o[1] - dy * g
            for kk in range(-int(lh) - 1, int(lh) + 2):
                f = abs(kk) / lh
                if f >= 1:
                    continue
                t = (1 - f * f) ** 0.55                 # a rounded dome
                k = c + kk
                x = round(cx + kk)
                if view == 'down':                      # coming at you
                    h = H * t * swell(k) + 2 * g * _nz(k // 3, 7, j)
                    yb = yb0 + 2 * g * (1 - f * f)      # its middle runs ahead of its shoulders
                    top = yb - h
                    cap = (2 + 1.5 * _nz(k // 2, 3, j)) * g          # foam on the crest
                    tip = cap + 0.3 * h                 # where the curling lip ends
                    drip = 4 * g * max(0.0, 1 - abs(((k + j) % 7) / 7 - 0.5) * 4)   # white water dripping off it
                    edge = tip + max(1.0, 2 * g) + drip
                    tube = edge + max(1.0, 0.16 * h)
                    for y in range(round(top), round(yb) + 1):
                        d, fr = y - top, (y - top) / max(1, h)
                        if d < cap:
                            col = _foam(x, y, j)
                        elif d < tip:                   # the lip: clear water curling over towards you
                            col = WAVE[1] if (d - cap) < (tip - cap) * 0.45 else WAVE[2]
                        elif d < edge:
                            col = _foam(x, y, j, 0.3)   # its edge: white water, dripping
                        elif d < tube:
                            col = WAVE[4]               # the dark tube under the lip
                        elif yb - y < 1 + 2.5 * g:
                            col = _foam(x, y, j, 0.35)  # white water at its foot
                        elif _nz(k, (y + j * 4) // 5, 3) > 0.86:
                            col = WAVE[1] if fr < 0.6 else WAVE[2]   # streaks: the face pulled down
                        else:
                            col = WAVE[2] if fr < 0.55 else WAVE[3]
                        piece[(x, y)] = col
                else:                                   # going away: its back
                    h = (H + 10 * g) * t * swell(k) + 2 * g * _nz(k // 3, 7, j)
                    yb = yb0 - 2 * g * (1 - f * f)
                    top = yb - h
                    crest = (2.5 + 2 * _nz(k // 2, 5, j)) * g
                    for y in range(round(top), round(yb) + 1):
                        d, fr = y - top, (y - top) / max(1, h)
                        if d < crest:
                            col = _foam(x, y, j)        # foam along the crest
                        elif yb - y < 2:
                            col = WAVE[1]               # thin water at its foot
                        elif (d - j * 2 + round(2 * math.sin(k * 0.2))) % 7 == 0 and fr > 0.12:
                            col = WAVE[1] if fr < 0.5 else WAVE[2]   # ridges of light rolling up its back
                        else:
                            col = WAVE[1] if fr < 0.16 else WAVE[2] if fr < 0.55 else WAVE[3]
                        piece[(x, y)] = col
            if view == 'down':                          # its splash running out along the ground in front
                for kk in range(-int(lh) - 3, int(lh) + 4, 3):
                    q = (cx + kk, yb0 + 3 + (kk * 7 + j * 3) % 3)
                    piece.setdefault(px(q), _foam(round(q[0]), round(q[1]), j, 0.4))
            front.piece(piece, WAVE_INK)
            for m in range(3):                          # spray off its crest
                kk = (m - 1) * lh * 0.6 + math.sin(m + j) * 2
                lift = (H + (10 * g if view == 'up' else 0)) * swell(c) + 3 + ((m * 5 + j * 3) % 7) * g
                front.glow({px((cx + kk, yb0 - lift)): fade(WAVE[0], 235)})
    if cells:
        front.piece(cells, WAVE_INK)
    fx = {}
    for jj in range(22):                                # spray thrown off the crest
        k = (-half + 5 + jj * 5.3 * half / 60 + 2 * math.sin(jj + j))
        end = 1.0
        if view != 'right' or jj % 3:
            continue
        if view == 'right':
            a, z, kk = (2 + (jj * 7 + j * 3) % 14) * g, (WAVE_H + 3 + (jj * 5 + j * 4) % 9) * g, k
            q = (o[0] + a, o[1] + kk - z)
        else:
            lift = (H + (12 * g if view == 'up' else 0)) * end + 3 + (jj * 5 + j * 4) % 8 * g
            q = (o[0] + k + (jj % 3 - 1), o[1] - lift)
        fx[px(q)] = fade(WAVE[0], 235)
    for jj in range(26):                                # foam left on the wet ground behind it, in clumps
        k = -half + _nz(jj, 1, j) * 2 * half
        a = -(40 if view == 'right' else 2) * (0.5 + 0.5 * g) - _nz(jj, 2, j) * 18
        end = taper(k)
        if end > 0.2 and view != 'down':           # (coming at you, the wave hides the ground behind it)
            q = (o[0] + u[0] * a + n[0] * k, o[1] + u[1] * a + n[1] * k)
            for dq in ((0, 0), (1, 0), (0, 1), (-1, 1))[:2 + jj % 3]:
                fx[px((q[0] + dq[0], q[1] + dq[1]))] = fade(WAVE[1] if dq[1] else WAVE[0], 150 * end)
    front.glow(fx)


# ---------------------------------------------------------------------------
# The effects
# ---------------------------------------------------------------------------
GROUND = dict(directional=False)
EFFECTS = [
    Effect('shield-charge', 'Shield Charge', draw_shield_charge, 8, SWING, SWING_O, True, starts=0,
           notes='frame for frame with his run attack; the game slides him and it with him'),
    Effect('cleave', 'Cleave', draw_cleave, 8, SWING, SWING_O, True, starts=0),
    Effect('flare-slash', 'Flare Slash', draw_flare_slash, 8, SWING, SWING_O, True, starts=0),
    Effect('dawnbreaker-cut', 'Dawnbreaker Cut', draw_dawnbreaker, 8, SWING, SWING_O, True, starts=0),
    Effect('avalanche-rift', 'Avalanche Rift', draw_avalanche_rift, 12, RIFT, RIFT_O, True, starts=4,
           notes='from his hit frame, one row per direction: the rift runs 5 tiles along his aim'),
    Effect('hallowed-ground', 'Hallowed Ground', draw_hallowed_ground, 14, (112, 80), (56, 50),
           segments={'start': [0, 4], 'loop': [4, 10], 'end': [10, 14]},
           notes='stays where it was cast: loop for the 8 s it lasts, then the end'),
    Effect('ground-slam', 'Ground Slam', draw_ground_slam, 8, (144, 96), (72, 62)),
    Effect('whirlwind', 'Whirlwind', draw_whirlwind, 6, (128, 96), (64, 70), fps=16, segments={'loop': [0, 6]},
           notes='loop while he spins (2 s); the hero turns a quarter every attack frame under it'),
    Effect('blood-rush', 'Blood Rush', draw_blood_rush, 10, (112, 112), (56, 88),
           segments={'start': [0, 4], 'loop': [4, 10]}, notes='the loop stays on him for the 6 s of the rush'),
    Effect('wickhaven-stand', 'Wickhaven Stand', draw_wickhaven_stand, 15, (128, 112), (64, 84),
           segments={'start': [0, 4], 'loop': [4, 8], 'end': [8, 15]},
           notes='starts as he lands from his leap: loop for the 3 s of Block, then play the end'),
    Effect('beacon', 'Beacon', draw_beacon, 12, (112, 160), (56, 136),
           segments={'start': [0, 6], 'loop': [6, 12]}, notes='the loop is the aura: keep it on him while it lasts'),
    Effect('starfall-zone', 'Starfall circle', draw_starfall_zone, 6, (96, 64), (48, 38), place='target-ground',
           segments={'loop': [0, 6]}, notes='on the ground where the arrows fall, while they fall'),
    Effect('venom-cloud', 'Venom cloud', draw_venom_cloud, 12, (96, 72), (48, 48), place='target-ground',
           segments={'start': [0, 3], 'loop': [3, 9], 'end': [9, 12]},
           notes='on the ground where the Venom Arrow hit: loop for 4 s, then the end'),
    Effect('mine-armed', 'Clockwork mine (armed)', draw_mine_armed, 8, (32, 24), (16, 18), place='target-ground',
           fps=8, segments={'start': [0, 4], 'loop': [4, 8]},
           notes='where each clockwork mine lands: the start once, then the loop until it blows up '
                 '(projectiles.json: mine-blast)'),
    Effect('comet-mark', 'Frost Comet mark', draw_comet_mark, 8, (64, 32), (32, 16), place='target-ground',
           notes='on the ground where the comet will land, played once over its fall'),
    Effect('maelstrom', 'Maelstrom', draw_maelstrom, 12, (96, 64), (48, 36), place='target-ground',
           segments={'start': [0, 3], 'loop': [3, 9], 'end': [9, 12]},
           notes='on the ground where he aims: loop for 4 s, then the end'),
    Effect('great-wave', 'Great Wave', draw_great_wave, 12, (176, 196), (88, 116), True, place='moving',
           segments={'start': [0, 6], 'loop': [6, 12]},
           notes='a row of five breaking waves: they rise just in front of Lio and the game moves them away from him '
                 'across the whole field along his aim '
                 '(about 8 tiles/s); the start is it rising from the ground as it sets off, then loop; one row '
                 'per direction it rolls; its anchor is the middle of its foot'),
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
    # Knight (sword and shield): the tank
    Art('shield-charge', 'Shield Charge', 'Knight I', 'knight', 'run_attack', ['shield-charge'],
        notes='the game slides Lio 3 tiles along the aim over his run attack; enemies in the way are knocked '
              'aside and taunted for 3 s (light-hit on each), the first one is stunned for 1 s'),
    Art('dawn-shield', 'Dawn Shield', 'Knight II', 'knight', 'attack', projectiles=['dawn-shield'],
        notes='thrown from his shield arm on the hit frame: it bounces between up to 4 enemies (taunts and '
              'Dazzles each, light-hit), then flies back to him'),
    Art('hallowed-ground', 'Hallowed Ground', 'Knight III', 'knight', 'attack', ['hallowed-ground'],
        notes='his sword goes into the ground on the hit frame: the circle (2.5 tiles) stays for 8 s; enemies '
              'inside are taunted and take Light damage every 0.5 s; Lio inside takes 25% less damage'),
    Art('wickhaven-stand', 'Wickhaven Stand', 'Knight Affinity (Humans)', 'knight', 'cast', ['wickhaven-stand'],
        notes='the game lifts Lio into a leap over his cast (frames 0-3) and he lands on the release frame: '
              'every enemy within 4 tiles is dragged in to him; he holds the last cast frame while the dome loops '
              '(3 s of total Block), then the end bursts and hits everything within 3 tiles'),
    # Breaker (two-handed): cleave and area
    Art('cleave', 'Cleave', 'Breaker I', 'heavy', 'attack', ['cleave'], notes='smash-hit on every enemy in front'),
    Art('ground-slam', 'Ground Slam', 'Breaker II', 'heavy', 'attack', ['ground-slam'],
        notes='the shockwave starts on the hit frame round Lio; 2 Chill on everything within 2.5 tiles'),
    Art('whirlwind', 'Whirlwind', 'Breaker III', 'heavy', 'attack', ['whirlwind'],
        notes='after his wind-up (attack frames 0-3) Lio spins for 2 s: he holds his swing frame (index 4) and '
              'turns a quarter every attack frame (from his aim, clockwise) while the whirlwind loops round him; '
              'he can walk at half speed; everything within 1.5 tiles takes a hit every 0.4 s (smash-hit); then '
              'frames 5-7 to finish'),
    Art('avalanche-rift', 'Avalanche Rift', 'Breaker Affinity (Orcs)', 'heavy', 'attack', ['avalanche-rift'],
        notes='from the hit frame the rift tears 5 tiles along the aim, a spike every half tile; every enemy on '
              'the line is Frozen as its spike bursts up (smash-hit), then the spikes shatter'),
    # Assassin (twin daggers): attack speed and damage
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
    # Archer (bow): projectile effects and poison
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
    # Mage (staff): projectiles and area damage
    Art('riptide-lance', 'Riptide Lance', 'Mage I', 'staff', 'attack', projectiles=['riptide-lance'],
        notes='leaves from the staff; from each hit it leaps on to the next enemy (chain 3): a new lance from '
              'the hit point, Soaking each'),
    Art('frost-comet', 'Frost Comet', 'Mage II', 'staff', 'cast', ['comet-mark'], ['frost-comet'],
        notes='on the release frame the comet appears high above the target and falls (frost-comet\'s '
              'fixed_dir) while comet-mark tightens on the ground under it; it shatters in the comet-burst '
              '(on the ground point), Freezing everything within 2 tiles'),
    Art('maelstrom', 'Maelstrom', 'Mage III', 'staff', 'cast', ['maelstrom'],
        notes='opens on the target area on the release frame for 4 s: pulls enemies within 2.5 tiles to its eye, '
              'Tide damage every 0.4 s, Soaks'),
    Art('great-wave', 'Great Wave', 'Mage Affinity (Merfolk)', 'staff', 'cast', ['great-wave'],
        notes='the waves rise just in front of Lio and roll away across the whole field; it always '
              'double-casts: a second row 0.5 s behind the first'),
    # Artificer (crossbow): burning and minions
    Art('bellows-bomb', 'Bellows Bomb', 'Artificer I', 'crossbow', 'attack', projectiles=['bellows-bomb'],
        notes='lobbed from the crossbow (its spawn point); bomb-blast, 3 Burn'),
    Art('ballista-turret', 'Ballista Turret', 'Artificer II', 'crossbow', 'cast', projectiles=['ballista-bolt'],
        summon='ballista-turret',
        notes='built 1 tile in front of Lio; turns to face its target and fires a ballista-bolt every 1.5 s '
              'for 12 s (each bolt applies 1 Burn), then breaks'),
    Art('clockwork-mines', 'Clockwork Mines', 'Artificer III', 'crossbow', 'cast', ['mine-armed'], ['clockwork-mine'],
        notes='on the release frame Lio tosses 5 mines from his hand, a spread over the target area (2.5 tiles); '
              'each plays mine-armed where it lands and blows up (mine-blast: 2 Burn within 1 tile) when an '
              'enemy comes within half a tile, or after 10 s'),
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
