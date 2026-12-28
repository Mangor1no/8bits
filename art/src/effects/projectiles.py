"""Projectiles and their impacts: sprites the game spawns and moves on its own.

A projectile sheet (art/sprites/fx/projectiles/<name>.png) has one row per flight direction and
one column per frame of its flight loop. Directions are 16 steps of 22.5 degrees, starting at
**right (east)** and turning **clockwise on screen** (so row 4 flies down, row 8 left, row 12 up).
A projectile that looks the same every way it flies (a bomb, an arrow falling from the sky) has
a single row. The frame's centre is the projectile's position in the game; the head sits `lead`
px ahead of it, in the flight direction.

An impact sheet (art/sprites/fx/impacts/<name>.png) is one row, played once where the projectile
hits; its centre goes on the point of impact.

Everything is drawn in code like the rest of the art: lines, triangles and discs on a pixel grid,
outlined in the game's ink colour where the piece needs to read on any ground.
"""
import math

from PIL import Image

from hero import figure
from lib import pixellab
from hero.figure import OUT

# ---------------------------------------------------------------------------
# Pixel tools
# ---------------------------------------------------------------------------
DIRS16 = [i * 22.5 for i in range(16)]


def rgba(c, a=255):
    if isinstance(c, tuple):
        return c if len(c) == 4 else c + (a,)
    c = c.lstrip('#')
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), a)


def fade(c, a):
    """The colour at alpha a (0..255): for glows and trails."""
    return rgba(c)[:3] + (max(0, min(255, int(a))),)


def vec(deg):
    r = math.radians(deg)
    return math.cos(r), math.sin(r)


def at(o, u, a, k=0.0):
    """a px along u and k px across it (to u's right on screen) from o."""
    return (o[0] + u[0] * a - u[1] * k, o[1] + u[1] * a + u[0] * k)


def px(p):
    return (math.floor(p[0] + 0.5), math.floor(p[1] + 0.5))


def line(cells, p0, p1, col):
    for q in figure._line(px(p0), px(p1)):
        cells[q] = col
    return cells


def tri(cells, a, b, c, col):
    """Fill a triangle (pixel centres inside, or on an edge)."""
    xs, ys = [a[0], b[0], c[0]], [a[1], b[1], c[1]]
    for y in range(math.floor(min(ys)), math.ceil(max(ys)) + 1):
        for x in range(math.floor(min(xs)), math.ceil(max(xs)) + 1):
            def s(p, q):
                return (q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0])
            d1, d2, d3 = s(a, b), s(b, c), s(c, a)
            neg = d1 < -0.01 or d2 < -0.01 or d3 < -0.01
            pos = d1 > 0.01 or d2 > 0.01 or d3 > 0.01
            if not (neg and pos):
                cells[(x, y)] = col
    return cells


def disc(cells, o, r, col, squash=1.0):
    for y in range(math.floor(o[1] - r - 1), math.ceil(o[1] + r + 1) + 1):
        for x in range(math.floor(o[0] - r - 1), math.ceil(o[0] + r + 1) + 1):
            if (x - o[0]) ** 2 + ((y - o[1]) / squash) ** 2 <= r * r + 0.3:
                cells[(x, y)] = col
    return cells


def ring(cells, o, r, col, step=1, gap=0, squash=1.0, phase=0.0):
    n = max(8, int(6.3 * r))
    for i in range(0, n, step):
        if gap and (i // gap) % 2:
            continue
        a = 2 * math.pi * i / n + phase
        cells[px((o[0] + r * math.cos(a), o[1] + r * squash * math.sin(a)))] = col
    return cells


def outline(cells, col=OUT):
    """An ink outline round a piece (4-neighbours), like Canvas.part."""
    out = {}
    for (x, y) in cells:
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q not in cells:
                out[q] = col
    return out


class Frame:
    """One frame: layers painted in order (later wins), with an optional outline per piece."""

    def __init__(self, size):
        self.size = size
        self.px = {}

    def piece(self, cells, ink=OUT):
        if ink:
            for q, c in outline(cells, ink).items():
                self.px[q] = rgba(c)
        for q, c in cells.items():
            self.px[q] = rgba(c)

    def glow(self, cells):
        """Unoutlined, maybe see-through pixels (trails, sparks, light): blended over what is there."""
        for q, c in cells.items():
            c = rgba(c)
            if c[3] < 255 and q in self.px:
                b = self.px[q]
                a = c[3] / 255
                c = tuple(int(b[k] * (1 - a) + c[k] * a) for k in range(3)) + (max(b[3], c[3]),)
            self.px[q] = c

    def under(self, cells):
        """Painted only where nothing is yet (a trail behind the body)."""
        for q, c in cells.items():
            if q not in self.px:
                self.px[q] = rgba(c)

    def image(self):
        w, h = self.size
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        for (x, y), c in self.px.items():
            if 0 <= x < w and 0 <= y < h and c[3] > 0:
                im.putpixel((x, y), c)
        return im


def sparkle(cells, o, size=2, core='#FFFFFF', tip='#DFF4FF'):
    x, y = px(o)
    cells[(x, y)] = core
    for d in range(1, size + 1):
        for q in ((x + d, y), (x - d, y), (x, y + d), (x, y - d)):
            cells[q] = core if d == 1 else tip
    return cells


def star(cells, o, r, col, inner=None):
    """A small 4- or 8-point star."""
    x, y = px(o)
    for d in range(0, r + 1):
        for q in ((x + d, y), (x - d, y), (x, y + d), (x, y - d)):
            cells[q] = col
    for d in range(1, max(1, r - 1)):
        for q in ((x + d, y + d), (x - d, y - d), (x + d, y - d), (x - d, y + d)):
            cells[q] = col
    if inner:
        cells[(x, y)] = inner
    return cells


# ---------------------------------------------------------------------------
# Palettes (the elements' colours, from hero-builds.md)
# ---------------------------------------------------------------------------
STEEL = ('#FFFFFF', '#C9D3DC', '#8C98A8', '#5E6878')
WOOD = ('#E0A868', '#B07A4A', '#7A5232')
SILVER = ('#FFFFFF', '#E6F0FF', '#B8D8F4', '#7FA6D0')
FROST = ('#FFFFFF', '#DFF4FF', '#7FC8E8', '#3FA7A0')
SHADOW = ('#FF8A3D', '#B07CE8', '#6A3CA8', '#2A1F3D', '#140E20')
FLARE = ('#FFFFFF', '#FFF6C8', '#FFE070', '#E8B848', '#A87A24')
IRON = ('#8A8A9A', '#5A5A6A', '#3A3A48')


# ---------------------------------------------------------------------------
# Building blocks
# ---------------------------------------------------------------------------
def trail(f, start, u, length, cols, width=0, frame=0, gap=0, alpha=(220, 40)):
    """A fading streak behind a projectile: cols run from the head end to the far end."""
    cells = {}
    for i in range(int(length)):
        if gap and (i + frame) % gap == 0:
            continue
        t = i / max(1, length - 1)
        col = cols[min(len(cols) - 1, int(t * len(cols)))]
        a = alpha[0] + (alpha[1] - alpha[0]) * t
        for k in range(-width, width + 1):
            if abs(k) == width and width and i > length * (0.6 if k else 1):
                continue
            q = px(at(start, u, -i, k))
            if q not in f.px:
                cells[q] = fade(col, a * (0.6 if k and width else 1))
    f.glow(cells)


def orb(f, o, r, cols, ink=None):
    """A round glowing ball: rim, body, a bright core up-left."""
    cells = {}
    disc(cells, o, r, cols[-1])
    disc(cells, o, max(0.6, r - 1), cols[-2])
    disc(cells, (o[0] - 0.4, o[1] - 0.4), max(0.4, r - 2), cols[1])
    cells[px((o[0] - 0.5, o[1] - 0.5))] = cols[0]
    f.piece(cells, ink)


# ---------------------------------------------------------------------------
# Projectiles: each is draw(frame, centre, u, i) for flight frame i
# ---------------------------------------------------------------------------
class Projectile:
    def __init__(self, name, title, owner, draw, frames, size=32, lead=0, dirs=16, fps=12,
                 speed=10, impact=None, pierce=False, arc=0.0, fixed_dir=None, notes='', chain=0, vfx=None):
        # draw is a drawing function, or 'pixellab': the frames come from src/pixellab/<name>
        self.name, self.title, self.owner, self.draw = name, title, owner, draw
        self.chain, self.vfx = chain, vfx          # vfx: an effect of vfx.json that runs along the ground in place of the sheet
        self.frames, self.size, self.lead, self.dirs, self.fps = frames, size, lead, dirs, fps
        self.speed, self.impact, self.pierce, self.arc = speed, impact, pierce, arc
        self.fixed_dir, self.notes = fixed_dir, notes

    def angles(self):
        return DIRS16 if self.dirs == 16 else [self.fixed_dir or 0.0]

    def frame(self, deg, i):
        if self.draw == 'pixellab':
            return pixellab.projectile_frame(self.name, i, deg, self.size, self.lead)
        f = Frame((self.size, self.size))
        c = (self.size // 2, self.size // 2)
        u = vec(deg)
        self.draw(f, at(c, u, self.lead), u, i)
        return f.image()


class Impact:
    def __init__(self, name, draw, frames, size=32, fps=14):
        self.name, self.draw, self.frames, self.size, self.fps = name, draw, frames, size, fps

    def frame(self, i):
        if self.draw == 'pixellab':           # made on PixelLab: src/pixellab/<name>
            c = self.size // 2
            return pixellab.placed(self.name, i, (self.size, self.size), (c, c))
        f = Frame((self.size, self.size))
        self.draw(f, (self.size // 2, self.size // 2), i)
        return f.image()


# --- the bow's arrow ---------------------------------------------------------


def _hash(a, b, c=0):
    """A fixed pseudo-random value in [0, 1) (spray, breaking edges)."""
    return ((a * 73856093) ^ (b * 19349663) ^ (c * 83492791)) % 1000 / 1000


# --- the Mage's Arcane shots ------------------------------------------------------------
ARC = ('#FFFFFF', '#ECC8FF', '#C684FF', '#9A48EC', '#6B2CC0')
ARC_INK = '#2B1252'


def draw_arcane_bolt(f, o, u, i):
    """A violet orb with a white heart, a short tail of motes behind it; it pulses (4 frames)."""
    trail(f, at(o, u, -3), u, 7 + (i % 2), (ARC[2], ARC[3], ARC[4]), width=1, frame=i, gap=3, alpha=(200, 50))
    orb(f, o, 3 + (1 if i % 4 == 1 else 0), ARC, ARC_INK)


def draw_arcane_spark(f, o, u, i):
    """A small spinning four-point star of arcane light (Spark Fan)."""
    cells = star({}, o, 2 + i % 2, ARC[2], ARC[0])
    f.piece(cells, ARC_INK)
    trail(f, at(o, u, -3), u, 5, (ARC[2], ARC[4]), frame=i, gap=2, alpha=(180, 40))


def draw_lightning_lance(f, o, u, i):
    """A jagged spear of lightning, re-struck every frame: white core, violet edge, dark ink."""
    pts = [o]
    for k in range(1, 7):
        side = (_hash(k, i, 7) - 0.5) * 5 if k < 6 else 0
        pts.append(at(o, u, -4 * k, side))
    core, edge = {}, {}
    for a, b in zip(pts, pts[1:]):
        line(core, a, b, ARC[0])
        for d in (-1, 1):
            line(edge, at(a, u, 0, d), at(b, u, 0, d), ARC[2])
    f.piece({**{q: c for q, c in edge.items() if q not in core}, **core}, ARC_INK)
    f.glow(sparkle({}, o, 2, ARC[0], ARC[1]))


def draw_arcane_hit(f, o, i):
    """An Arcane shot landing (for the previews; the game plays CraftPix's cp-arcane-pop)."""
    burst(f, o, i, 6, ARC, rays=6, reach=8, core=3, ring_at=6)


# --- Dawn Shield (Knight II): a spinning shield of light ------------------------------


# --- Clockwork Mines (Artificer III): a mine tossed in a lob, tumbling ----------------------


HEARTH = ('#FFFFFF', '#FFF0C8', '#FFC870', '#FF9A3A', '#D8602A')


def burst(f, o, i, n, cols, rays=8, reach=9, core=4, ring_at=None, sparkles=None, debris=None):
    """A flash that grows into rays, a ring and specks, then fades: frame i of n."""
    t = i / max(1, n - 1)
    cells = {}
    if i == 0:
        disc(cells, o, 2.2, cols[1])
        disc(cells, o, 1.2, cols[0])
    elif i == 1:
        disc(cells, o, core, cols[2])
        disc(cells, o, core - 1.5, cols[1])
        disc(cells, o, core - 2.6, cols[0])
    else:
        # rays shooting out, dotted as they fade
        for k in range(rays):
            a = 2 * math.pi * k / rays + (0.2 if k % 2 else 0)
            r0, r1 = 2 + reach * (t - 0.15), 3 + reach * t
            for r in range(int(r0), int(r1) + 1):
                if i >= n - 2 and r % 2:
                    continue
                cells[px((o[0] + r * math.cos(a), o[1] + r * math.sin(a)))] = cols[1] if r < r1 - 1 else cols[2]
        if ring_at and i <= n - 2:
            ring(cells, o, ring_at * t + 2, cols[3] if i > 2 else cols[2], gap=2 if i >= n - 3 else 0)
        if i < n - 2:
            disc(cells, o, max(0.5, core - i), cols[1])
            cells[px(o)] = cols[0]
    f.glow({q: fade(c, 255 if i < n - 2 else 170) for q, c in cells.items()})
    if sparkles and 1 < i < n - 1:
        for k, (dx, dy) in enumerate(sparkles):
            if (k + i) % 2 == 0:
                f.glow(sparkle({}, (o[0] + dx, o[1] + dy), 1, cols[0], cols[1]))
    if debris:
        debris(f, o, i)


IMPACTS = {imp.name: imp for imp in [
    Impact('arrow-hit', 'pixellab', 6, fps=16),
    Impact('bolt-hit', 'pixellab', 8, fps=16),
    Impact('light-hit', 'pixellab', 8, fps=16),
    Impact('shadow-hit', 'pixellab', 8, fps=16),
    Impact('flare-hit', 'pixellab', 8, size=40, fps=16),
    Impact('pierce-hit', 'pixellab', 8, fps=16),
    Impact('venom-hit', 'pixellab', 8, size=40, fps=16),
    Impact('arrow-stuck', 'pixellab', 8, fps=10),
    Impact('starfall-hit', 'pixellab', 8, size=40, fps=16),
    Impact('bomb-blast', 'pixellab', 10, size=48, fps=12),
    Impact('comet-burst', 'pixellab', 14, size=96),
    Impact('ballista-hit', 'pixellab', 8, size=40, fps=16),
    Impact('mine-blast', 'pixellab', 12, size=48, fps=14),
    Impact('slash-hit', 'pixellab', 7, fps=16),
    Impact('smash-hit', 'pixellab', 8, size=40, fps=16),
    Impact('fox-hit', 'pixellab', 8, size=40, fps=16),
    Impact('arcane-hit', draw_arcane_hit, 6, size=32, fps=16),       # the Mage's shots (the game: cp-arcane-pop)
    Impact('icebreak', 'pixellab', 12, size=112, fps=20),
    # the other five classes' basics (class-paths.md: Basics); placed with their anchor on the cell centre
    Impact('shield-bash', 'pixellab', 8, size=80, fps=16),        # Knight finisher, on the target
    Impact('judgement', 'pixellab', 10, size=216, fps=18),        # Knight reaction: its anchor on the target's feet
    Impact('parry', 'pixellab', 9, size=72, fps=20),              # Knight Perfect Step, on him
    Impact('avalanche-drop', 'pixellab', 12, size=96, fps=18),    # Breaker finisher, 1 tile ahead, on the ground
    Impact('glacier-breaker', 'pixellab', 12, size=152, fps=16),  # Breaker full charge, where he lands
    Impact('crash', 'pixellab', 8, size=80, fps=20),              # Breaker reaction, between the two bodies
    Impact('step-dust', 'pixellab', 8, size=64, fps=14),          # Guard Step, Shoulder Check, Backflip: at his feet
    Impact('fang-cross', 'pixellab', 10, size=80, fps=18),        # Assassin finisher, on the target
    Impact('shadow-step', 'pixellab', 7, size=72, fps=16),        # Assassin Step, where he was
    Impact('bloodlet', 'pixellab', 8, size=80, fps=20),           # Assassin reaction, on the target
    Impact('starburst', 'pixellab', 9, size=80, fps=20),          # Archer reaction, on the Marked target
    Impact('smoke-hop', 'pixellab', 7, size=72, fps=16),          # Artificer Step, where he was
    Impact('overheat', 'pixellab', 10, size=80, fps=18),          # Artificer reaction, on the target
]}

PROJECTILES = [
    Projectile('arrow', 'Arrow', 'Archer: basic attack (bow)', 'pixellab', 2, lead=7, speed=12,
               impact='arrow-hit'),
    Projectile('bolt', 'Crossbow bolt', 'Artificer: basic attack (crossbow)', 'pixellab', 2, lead=6,
               speed=14, impact='bolt-hit'),
    Projectile('arcane-bolt', 'Arcane bolt', 'Mage: combo hit 1 and half charge (staff)', draw_arcane_bolt, 4,
               lead=6, speed=10, impact='arcane-hit'),
    Projectile('arcane-spark', 'Spark Fan', 'Mage: combo hit 2 (staff)', draw_arcane_spark, 2, lead=4, speed=12,
               impact='arcane-hit', notes='three in a 30 degree fan from the staff, 4 tiles; 1 Static each'),
    Projectile('lightning-lance', 'Lightning Lance', 'Mage: full charge (staff)', draw_lightning_lance, 4,
               size=48, lead=14, speed=18, impact='arcane-hit', pierce=True,
               notes='a spear of lightning from the staff along 12 tiles, through everything; 2 Static on each'),
    Projectile('shadow-bolt', 'Shadow bolt', 'Shadows: the Shooter archetype', 'pixellab', 8, lead=4,
               speed=4.5, impact='shadow-hit', notes='slower than Lio runs, so it can be walked out of'),
    Projectile('flare-arrow', 'Flare arrow', 'Story Art Flare Slash, with a bow', 'pixellab', 2,
               size=40, lead=8, speed=13, impact='flare-hit'),
    Projectile('flare-bolt', 'Flare bolt', 'Story Art Flare Slash, with a staff or crossbow', 'pixellab',
               8, lead=6, speed=11, impact='flare-hit'),
    Projectile('piercing-shot', 'Piercing Shot', 'Archer Art I', 'pixellab', 2, size=48, lead=10, speed=16,
               impact='pierce-hit', pierce=True, notes='passes through every enemy in a line'),
    Projectile('venom-arrow', 'Venom Arrow', 'Archer Art III', 'pixellab', 2, size=40, lead=8,
               speed=12, impact='venom-hit',
               notes='where it hits, the venom cloud opens on the ground (arts.json: venom-cloud)'),
    Projectile('volley-arrow', 'Volley arrow', 'Archer Art II', 'pixellab', 2, lead=6, speed=14,
               impact='arrow-hit', notes='5 in a fan, 15 degrees apart, centred on the aim'),
    Projectile('starfall-arrow', 'Starfall arrow', 'Archer Affinity Art (Elves): Starfall Volley',
               'pixellab', 2, size=40, lead=8, dirs=1, fixed_dir=90.0, speed=14, impact='starfall-hit',
               notes='falls straight down from the sky; every crit spawns another'),
    Projectile('dawn-thrust', 'Dawn Wave', 'Knight: full charge (sword)', 'pixellab', 4, size=64, lead=30, fps=15,
               speed=12, impact='light-hit', pierce=True, vfx='dawn-wave',
               notes='a wave of morning light, more than 3 tiles wide, 5 tiles along the ground; Dazzles and taunts '
                     'what it passes'),
    Projectile('starshot', 'Starshot', 'Archer: combo finisher (bow)', 'pixellab', 4, size=44, lead=18, fps=15, speed=15,
               impact='starfall-hit', pierce=True, notes='pierces the line; Marks each enemy it passes'),
    Projectile('comet-draw', 'Comet Draw', 'Archer: full charge (bow)', 'pixellab', 6, size=104, lead=48, fps=15,
               speed=18, impact='comet-burst', pierce=True,
               notes='across the whole screen, through everything'),
    Projectile('firebrand-bolt', 'Firebrand Bolt', 'Artificer: full charge (crossbow)', 'pixellab', 12, size=72,
               lead=33, speed=14, fps=15, impact='flare-hit', pierce=True,
               notes='6 tiles through everything; fire-line (arts.json) burns along its path for 3 s'),
    Projectile('dawn-hook', 'Chain of Dawn', 'Knight Art I', 'pixellab', 4, size=32, lead=12, fps=15, speed=20,
               impact='light-hit',
               notes='the barbed head of a chain of light: 5 tiles, hooks the first enemy and yanks it to him (a big '
                     'one pulls him to it); the game draws the chain links back to his shield hand'),
    Projectile('dawn-shield', 'Dawn Shield', 'Knight Art II', 'pixellab', 8, size=40, lead=0, dirs=1, speed=13,
               impact='light-hit',
               notes='thrown from his shield arm: bounces from enemy to enemy (up to 4, within 4 tiles), then flies '
                     'back to him; it spins, so it looks the same every way it flies'),
    Projectile('clockwork-mine', 'Clockwork mine', 'Artificer Art III', 'pixellab', 6, size=24, lead=0, dirs=1,
               speed=9, arc=1.5, impact='mine-blast',
               notes='5 tossed from his hand in a lob, a spread over the target area; where each lands the game '
                     'plays mine-armed (arts.json); it blows up in a mine-blast when an enemy comes within half a tile'),
    Projectile('bellows-bomb', 'Bellows Bomb', 'Artificer Art I', 'pixellab', 8, lead=0, dirs=1, speed=7,
               impact='bomb-blast', arc=1.5,
               notes='lobbed: rises about 1.5 tiles and lands on the target; the game draws its ground shadow'),
    Projectile('spirit-fox', 'Spirit fox', 'Assassin Affinity Art (Beastkin): Pack Hunt', 'pixellab', 4,
               size=48, lead=10, speed=13, impact='fox-hit', pierce=True,
               notes='three dash through, a beat apart, from behind Lio along the aim'),
    Projectile('ballista-bolt', 'Ballista bolt', 'Artificer Art II (the turret fires it)', 'pixellab', 2,
               size=48, lead=9, speed=15, impact='ballista-hit', pierce=True),
]
BY_NAME = {p.name: p for p in PROJECTILES}


def projectile_sheet(p):
    s = p.size
    rows = p.angles()
    im = Image.new('RGBA', (s * p.frames, s * len(rows)), (0, 0, 0, 0))
    for r, deg in enumerate(rows):
        for i in range(p.frames):
            im.alpha_composite(p.frame(deg, i), (i * s, r * s))
    return im


def impact_sheet(imp):
    s = imp.size
    im = Image.new('RGBA', (s * imp.frames, s), (0, 0, 0, 0))
    for i in range(imp.frames):
        im.alpha_composite(imp.frame(i), (i * s, 0))
    return im


def catalogue():
    """What the game needs to play them (written next to the sheets as projectiles.json)."""
    return {
        'directions': 'rows: 16 steps of 22.5 degrees from right (east), clockwise on screen; '
                      'one-row sheets fly one way (fixed_dir) or look the same every way',
        'anchor': 'frame centre = the projectile position; the head is `lead` px ahead of it',
        'speed_units': 'tiles per second (a tile is 16 px)',
        'projectiles': {p.name: {
            'title': p.title, 'used_by': p.owner, 'sheet': f'projectiles/{p.name}.png',
            'frame': [p.size, p.size], 'frames': p.frames, 'fps': p.fps, 'rows': len(p.angles()),
            'fixed_dir': p.fixed_dir, 'lead': p.lead, 'speed': p.speed, 'pierce': p.pierce,
            'chain': p.chain or None, **({'vfx': p.vfx} if p.vfx else {}),
            'lob_height_tiles': p.arc or None, 'impact': p.impact, 'notes': p.notes or None,
        } for p in PROJECTILES},
        'impacts': {imp.name: {'sheet': f'impacts/{imp.name}.png', 'frame': [imp.size, imp.size],
                               'frames': imp.frames, 'fps': imp.fps} for imp in IMPACTS.values()},
    }


# ---------------------------------------------------------------------------
# Previews (art/previews/fx)
# ---------------------------------------------------------------------------
PREVIEW_BG = (88, 110, 82, 255)


def _clip(base, im, x, y):
    x0, y0 = max(0, -x), max(0, -y)
    x1, y1 = min(im.size[0], base.size[0] - x), min(im.size[1], base.size[1] - y)
    if x1 > x0 and y1 > y0:
        base.alpha_composite(im.crop((x0, y0, x1, y1)), (x + x0, y + y0))


def preview_sheet(path, scale=2):
    """Every projectile: 8 of its directions (or its frames, if it flies one way), then its impact."""
    from PIL import ImageDraw
    from lib.px import font
    cell, lab = 48, 210
    rows = []
    for p in PROJECTILES:
        if p.dirs == 1:
            fly = [p.frame(p.fixed_dir or 0, i) for i in range(p.frames)]
        else:
            fly = [p.frame(a, 0) for a in range(0, 360, 45)]
        imp = IMPACTS[p.impact]
        rows.append((p.title, p.owner, fly, [imp.frame(i) for i in range(imp.frames)]))
    cols = max(len(f) for _, _, f, _ in rows) + 1 + max(len(i) for _, _, _, i in rows)
    cs = cell * scale
    im = Image.new('RGBA', (lab + cols * cs + 12, 60 + len(rows) * cs), (226, 230, 222, 255))
    d = ImageDraw.Draw(im)
    title = 'PROJECTILES: flight (8 of 16 directions) and impact'
    d.rounded_rectangle((0, 8, d.textlength(title, font=font(18, True)) + 36, 46), radius=18, fill=(0, 0, 0, 255))
    d.text((18, 15), title, font=font(18, True), fill=(255, 255, 255, 255))
    for r, (title, owner, fly, imps) in enumerate(rows):
        y = 60 + r * cs
        d.text((10, y + cs // 2 - 16), title, font=font(14, True), fill=(30, 30, 36, 255))
        d.text((10, y + cs // 2 + 2), owner, font=font(10), fill=(80, 80, 90, 255))
        for c, fr in enumerate(fly + [None] + imps):
            if fr is None:
                continue
            x = lab + c * cs
            bg = PREVIEW_BG if (r + c) % 2 else (70, 90, 66, 255)
            d.rectangle((x, y, x + cs - 1, y + cs - 1), fill=bg)
            sm = Image.new('RGBA', (cell, cell), (0, 0, 0, 0))
            _clip(sm, fr, (cell - fr.size[0]) // 2, (cell - fr.size[1]) // 2)
            im.alpha_composite(sm.resize((cs, cs), Image.NEAREST), (x, y))
    im.convert('RGB').save(path)


def preview_gif(path, scale=3, ms=70):
    """Every projectile flying across its cell and hitting, side by side."""
    from PIL import ImageDraw
    from lib.px import font
    cw, ch, cols, n_fly, n = 120, 72, 4, 10, 22
    rows = (len(PROJECTILES) + cols - 1) // cols
    pad = 4
    shots = []
    for t in range(n):
        im = Image.new('RGBA', (cols * (cw * scale + pad) + pad, rows * (ch * scale + 18 + pad) + pad),
                       (40, 46, 40, 255))
        d = ImageDraw.Draw(im)
        for k, p in enumerate(PROJECTILES):
            c = Image.new('RGBA', (cw, ch), PREVIEW_BG)
            down = p.dirs == 1 and p.fixed_dir == 90
            start, end = ((cw // 2, -6), (cw // 2, ch - 18)) if down else ((14, ch // 2), (cw - 24, ch // 2))
            imp = IMPACTS[p.impact]
            if t < n_fly:
                f = t / (n_fly - 1)
                x = start[0] + (end[0] - start[0]) * f
                y = start[1] + (end[1] - start[1]) * f
                deg = p.fixed_dir if p.dirs == 1 else 0
                if p.arc:               # a lob: up and over, its shadow on the ground
                    y -= 4 * 22 * f * (1 - f)
                    sh = {(round(x) + dx, end[1] + 4): 1 for dx in range(-3, 4)}
                    for q in sh:
                        if 0 <= q[0] < cw:
                            c.putpixel(q, (60, 76, 56, 255))
                fr = p.frame(deg or 0, t % p.frames)
                _clip(c, fr, round(x - p.size / 2), round(y - p.size / 2))
            elif t - n_fly < imp.frames:
                fr = imp.frame(t - n_fly)
                _clip(c, fr, end[0] - imp.size // 2, end[1] - imp.size // 2)
            x0 = pad + (k % cols) * (cw * scale + pad)
            y0 = pad + (k // cols) * (ch * scale + 18 + pad)
            im.alpha_composite(c.resize((cw * scale, ch * scale), Image.NEAREST), (x0, y0))
            d.text((x0 + 4, y0 + ch * scale + 2), p.title, font=font(14, True), fill=(235, 235, 225, 255))
        shots.append(im.convert('RGB').convert('P', palette=Image.ADAPTIVE, colors=255))
    shots[0].save(path, save_all=True, append_images=shots[1:], duration=ms, loop=0, disposal=2, optimize=False)
