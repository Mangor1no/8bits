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

from lib import pixellab

from effects.projectiles import Frame, fade, vec, at, px, line, tri, disc, ring, sparkle, burst, FLARE

DIRS = ['down', 'left', 'right', 'up']
FACE = {'down': 90.0, 'right': 0.0, 'up': 270.0, 'left': 180.0}

# the elements' colours (hero-builds.md §8), light -> dark
LIGHT = ('#FFFFFF', '#FFF3C4', '#FFD45A', '#E8A030', '#A86A18')
ICE = ('#FFFFFF', '#DFF4FF', '#9ED8F4', '#5AA8D8', '#2E6A9A')
HEARTH = ('#FFF6D8', '#FFD08A', '#FF9A3A', '#D8602A', '#8A3A1A')
SLASH = ('#FFFFFF', '#E6ECF2', '#B8C4D0', '#7E8A98')


class Effect:
    """One Art effect sheet. draw(back, front, o, i, view): paint frame i on the two layers, o
    being the anchor in the cell, view 'down'/'right'/'up' (left is right mirrored) or None."""

    def __init__(self, name, title, draw, frames, size, anchor, directional=False, fps=12, segments=None,
                 place='hero', starts=4, notes=''):
        self.name, self.title, self.draw, self.frames = name, title, draw, frames
        self.size, self.anchor, self.directional, self.fps = size, anchor, directional, fps
        self.segments, self.place, self.starts, self.notes = segments, place, starts, notes
        if draw == 'pixellab' and not directional:     # frames and segments come from its exports
            segs = pixellab.segments(name)
            self.frames = sum(n for _, n in segs)
            if len(segs) > 1:
                self.segments, at = {}, 0
                for seg, n in segs:
                    self.segments[seg.rsplit('-', 1)[1]] = [at, at + n]
                    at += n
        assert anchor[0] * 2 == size[0], 'mirroring needs the anchor in the middle'

    def rows(self):
        return DIRS if self.directional else [None]

    def layers(self, d, i):
        view = 'right' if d == 'left' else d
        if self.draw == 'pixellab' or callable(getattr(self.draw, 'picture', None)):
            if self.draw == 'pixellab':       # made on PixelLab: src/pixellab/<name>[-<view>]
                src = f'{self.name}-{view}' if view else self.name
                ims = list(pixellab.wrapped(src, i, self.size, self.anchor))
            else:                             # PixelLab pieces laid out by draw.picture
                ims = [Image.new('RGBA', self.size, (0, 0, 0, 0)),
                       self.draw.picture(self.size, self.anchor, i, view)]
            return [ImageOps.mirror(im) for im in ims] if d == 'left' else ims
        b, f = Frame(self.size), Frame(self.size)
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
def split_glow(back, front, cells, by):
    """Light cells: behind the hero above the line y = by, over him below it."""
    back.glow({q: c for q, c in cells.items() if q[1] < by})
    front.glow({q: c for q, c in cells.items() if q[1] >= by})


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


GROUND = dict(directional=False)
class PixellabWave:
    """The Great Wave from PixelLab: one wave per view (src/pixellab/great-wave-<front|side|back>-
    <start|loop>), laid out as a row of five across the aim. Frames 0-5 are the rise, 6-11 the loop;
    each wave's loop runs a little out of step with its neighbours."""
    VIEWS = {'down': 'front', 'right': 'side', 'up': 'back'}
    # (dx, dy, loop phase) per wave, drawn in this order (the furthest first)
    ROWS = {
        'down': [(-26, -4, 2), (26, -4, 4), (-52, 0, 0), (52, 0, 3), (0, 0, 1)],
        'up': [(-26, -4, 2), (26, -4, 4), (-52, 0, 0), (52, 0, 3), (0, 0, 1)],
        'right': [(-8, -72, 4), (-6, -54, 2), (-4, -36, 0), (-2, -18, 3), (0, 0, 1)],
    }

    @classmethod
    def picture(cls, size, anchor, i, view):
        base = f'great-wave-{cls.VIEWS[view]}'
        out = Image.new('RGBA', size, (0, 0, 0, 0))
        for dx, dy, phase in cls.ROWS[view]:
            if i < 6:
                im = pixellab.placed(f'{base}-start', i, size, (anchor[0] + dx, anchor[1] + dy))
            else:
                im = pixellab.placed(f'{base}-loop', (i - 6 + phase) % 6, size, (anchor[0] + dx, anchor[1] + dy))
            out.alpha_composite(im)
        return out


EFFECTS = [
    Effect('shield-charge', 'Shield Charge', 'pixellab', 8, SWING, SWING_O, True, starts=0,
           notes='frame for frame with his run attack; the game slides him and it with him'),
    Effect('cleave', 'Cleave', draw_cleave, 8, SWING, SWING_O, True, starts=0),
    Effect('flare-slash', 'Flare Slash', draw_flare_slash, 8, SWING, SWING_O, True, starts=0),
    Effect('dawnbreaker-cut', 'Dawnbreaker Cut', draw_dawnbreaker, 8, SWING, SWING_O, True, starts=0),
    Effect('avalanche-rift', 'Avalanche Rift', draw_avalanche_rift, 12, RIFT, RIFT_O, True, starts=4,
           notes='from his hit frame, one row per direction: the rift runs 5 tiles along his aim'),
    Effect('hallowed-ground', 'Hallowed Ground', 'pixellab', 0, (112, 80), (56, 50),
           notes='stays where it was cast: loop for the 8 s it lasts, then the end'),
    Effect('ground-slam', 'Ground Slam', 'pixellab', 0, (144, 96), (72, 62)),
    Effect('whirlwind', 'Whirlwind', 'pixellab', 0, (128, 96), (64, 70), fps=16, segments={'loop': [0, 6]},
           notes='loop while he spins (2 s); the hero turns a quarter every attack frame under it'),
    Effect('blood-rush', 'Blood Rush', 'pixellab', 0, (112, 112), (56, 88),
           notes='the loop stays on him for the 6 s of the rush'),
    Effect('wickhaven-stand', 'Wickhaven Stand', 'pixellab', 0, (128, 112), (64, 84),
           notes='starts as he lands from his leap: loop for the 3 s of Block, then play the end'),
    Effect('beacon', 'Beacon', 'pixellab', 0, (112, 160), (56, 136),
           notes='the loop is the aura: keep it on him while it lasts'),
    Effect('starfall-zone', 'Starfall circle', 'pixellab', 0, (96, 64), (48, 38), place='target-ground', fps=10,
           segments={'loop': [0, 6]}, notes='on the ground where the arrows fall, while they fall'),
    Effect('venom-cloud', 'Venom cloud', 'pixellab', 0, (96, 72), (48, 48), place='target-ground', fps=10,
           notes='on the ground where the Venom Arrow hit: loop for 4 s, then the end'),
    Effect('mine-armed', 'Clockwork mine (armed)', 'pixellab', 0, (32, 24), (16, 18), place='target-ground',
           fps=8,
           notes='where each clockwork mine lands: the start once, then the loop until it blows up '
                 '(projectiles.json: mine-blast)'),
    Effect('comet-mark', 'Frost Comet mark', 'pixellab', 8, (64, 32), (32, 16), place='target-ground',
           notes='on the ground where the comet will land, played once over its fall'),
    Effect('maelstrom', 'Maelstrom', 'pixellab', 0, (96, 64), (48, 36), place='target-ground',
           notes='on the ground where he aims: loop for 4 s, then the end'),
    Effect('great-wave', 'Great Wave', PixellabWave, 12, (176, 196), (88, 116), True, place='moving',
           segments={'start': [0, 6], 'loop': [6, 12]},
           notes='a row of five breaking waves: they rise just in front of Lio and the game moves them away from him '
                 'across the whole field along his aim '
                 '(about 8 tiles/s); the start is it rising from the ground as it sets off, then loop; one row '
                 'per direction it rolls; its anchor is the middle of its foot'),
    Effect('rend-flurry', 'Rend Flurry', 'pixellab', 0, (48, 48), (24, 24), place='target', fps=20,
           notes='over the target: three quick cuts, each with a spark pop'),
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
