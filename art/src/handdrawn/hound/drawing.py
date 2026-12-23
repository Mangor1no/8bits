"""What the five views share: the canvas, a leg on its bones, the fire, the collar and its bell, the streaks.

The tags in the drawings are the bones that carry the points: hips, chest, neck, head, jaw, ear; th, sh, mt, pw (thigh,
shank, hock to toe, paw); ar, fa, pa, pw (upper arm, forearm, pastern, paw); toe (the ball of the foot, without its turn).
"""
import copy
import functools
import math
from collections import namedtuple

from PIL import ImageChops

from lib.pen import (AROUND, SIDES, Canvas, Part, both, compose, curve, flat, grow, hull, lick, minus, patches, pinholes,
                     points, ribbon, shorter, taper)

from .fire import TAU, eye_trail, on_neck, ring, tail_line
from .palette import DARK, FAR, PAL, SHADE  # noqa: F401 (the views take FAR and SHADE from here)
from .skeleton import HIPS, Bones, bearing, carry, clamp, near, segment, steady

W, H, CX, GY = 144, 124, 72, 104                    # the cell, the hound's middle and its ground row

# a leg as drawn at rest: its outline, its clusters [(tone, shape)], its lines [(tone, line)], its claws (a pixel each)
Limb = namedtuple('Limb', 'kind outline tones lines claws')


def canvas():
    return Canvas(W, H, CX, GY)


def shape(text, bones, default, closed=True, sym=False, flip=False):
    """The line a drawing makes once its bones have carried its points. sym: drawn as one half, mirrored; flip: mirrored."""
    pts = points(text)
    if sym:
        pts = pts + [(-x, z, c, t) for x, z, c, t in reversed(pts) if abs(x) > .01]
    if flip:
        pts = [(-x, z, c, t) for x, z, c, t in pts]
    return curve([(*bones[t or default](x, z), c) for x, z, c, t in pts], closed)


def landmarks(pose, view, marks, drawn=None):
    """The bones of a view: tag -> what carries the points drawn with it. marks: {tag: (part, x, z, r)}."""
    b = Bones()
    for t, (part, x, z, r) in marks.items():
        b[t] = carry(view, pose, part, x, z, r, drawn)
    return b


def higher(bones, dz, tags):
    """The same bones for a drawing made dz too low."""
    return Bones({t: (lambda f: lambda x, z: (f(x, z)[0], f(x, z)[1] + dz))(bones[t]) for t in tags})


def folded(base, k, dx, dz):
    """An ear's tip as it is laid back: from its root's place, by (dx, dz) at k = 1; mirrored for the other ear."""
    return lambda x, z: (base(x, z)[0] + (dx if x >= 0 else -dx) * k, base(x, z)[1] + dz * k)


def claws(p, at):
    """A pixel for each claw. Three close together stand evenly, 2 px apart: each rounded by itself, two of them touched in one
    paw of five, and as it walked the gaps between them flickered."""
    if len(at) == 3:
        (x0, z0), (x, z), (x1, z1) = at
        dx, dz = (x1 - x0) / 2, (z1 - z0) / 2
        wide = max(abs(dx), abs(dz), .1)
        if wide < 2.4:
            dx, dz = round(dx * 2 / wide), round(dz * 2 / wide)
            for back in (0, .5):                                        # (a pixel further back, if the first misses the paw)
                at = [(x + (i - back) * dx, z + (i - back) * dz) for i in (-1, 0, 1)]
                if p.has(*at[2]):
                    break
    for q in at:
        p.dot(*q, 'c')


def fang(p, at, long):
    """A fang that hangs from the point `at`, so many pixels long (below 0: it stands up from there). Set pixel by pixel, like the
    claws: it is the brightest thing in his face, and as a shape it was another one at each fraction of a pixel."""
    p.stamp(['W'] * abs(long), math.floor(at[0]), near(at[1]) + max(0, -long))


LAID = 7                                            # an elbow this near the ground is on it


def limb(cv, name, d, j0, j, body, at=(0.0, 0.0), shade=None, soft=None, flip=False, floor=None):
    """A leg: d drawn on its joints j0, its points measured from `at`, and carried to the joints j. soft: where it melts into
    the body, as a shape of its own or a mask. floor: the ground's height under it: an elbow set down lies flat on it."""
    b = Bones(body)
    for i, t in enumerate(('th', 'sh', 'mt', 'pw') if d.kind == 'hind' else ('ar', 'fa', 'pa', 'pw')):
        b[t] = segment(j0[i], j0[i + 1], j[i], j[i + 1])
    dx, dz = j[3][0] - j0[3][0], j[3][1] - j0[3][1]
    b['toe'] = lambda x, z: (x + dx, z + dz)
    ox, oz = at

    def s(text, closed=True, mirrored=False):
        pts = [((-x if mirrored else x) + ox, z + oz, c, t) for x, z, c, t in points(text)]
        return curve([(*b[t](x, z), c) for x, z, c, t in pts], closed)
    p = Part(cv, name, soft=cv.mask(s(soft)) if isinstance(soft, str) else soft)
    p.fill(s(d.outline, mirrored=flip), '3')
    laid = floor is not None and d.kind == 'fore' and j[1][1] - floor < LAID and j[3][1] - floor < 4
    if laid:                                                            # its elbow is on the ground, so the forearm lies on it
        (ex, ez), (wx, wz), (px, _) = j[1], j[2], j[3]
        p.fill(curve([(ex - 5, ez + 1), (ex, ez + 4), (wx, wz), (px, floor + 4), (px, floor, True), (ex, floor - .4, True),
                      (ex - 3.6, floor + 1.2)]), '3')
    if floor is not None:
        p.mask = both(p.mask, cv.mask([(-W, floor), (W, floor), (W, H), (-W, H)]))
    for ch, t in d.tones:
        p.tone(s(t), ch)
    if laid:                                                            # dark underneath, all the way to the paw
        p.tone([(ex - 6, floor - 1), (ex - 4, floor + 2), (ex + 2, floor + 2.8), (wx - 2, floor + 5), (px, floor + 5), (px, floor - 1)], '2')
        p.tone([(ex - 6, floor - 1), (ex, floor + .9), (px, floor + 1.7), (px, floor - 1)], '1')
    p.mend().tidy(40).blunt()                                           # (a folded leg shuts in no gap at all)
    for ch, t in d.lines:
        p.line(s(t, closed=False), ch)
    claws(p, [b[t](x + ox, z + oz) for x, z, _, t in points(d.claws)])
    return p.remap(shade) if shade else p


def seat(cv, name, d, view, pose, key, r, shade=None, soft=None, flip=False, foot=(0, 0)):
    """A hind leg folded under a sitting hound, a drawing of its own: hp, its points measured from the middle of the hips;
    toe, from the ball of the foot; hp+toe, from halfway. foot: the foot set down this far off, where the view can see it."""
    x, z = view.leg(pose, key, r)[3]
    b = Bones(hp=_from(view.of(pose, 'hips', *HIPS, r)), toe=_from((x + foot[0], z + foot[1])))

    def s(text, closed=True, mirrored=False):
        return shape(text, b, 'hp', closed, flip=mirrored)
    p = Part(cv, name, soft=cv.mask(s(soft)) if soft else None)
    p.fill(s(d.outline, mirrored=flip), '3')
    for ch, t in d.tones:
        p.tone(s(t, mirrored=flip and ch in '12'), ch)
    p.tidy()
    for ch, t in d.lines:
        p.line(s(t, closed=False, mirrored=flip), ch)
    claws(p, [b[t](-x if flip else x, z) for x, z, _, t in points(d.claws)])
    return p.remap(shade) if shade else p


HOWLS = 30                                          # past this pitch the head is drawn howling, its muzzle to the sky


def _from(at):
    return lambda x, z: (at[0] + x, at[1] + z)


def staged(pose, bow=90, ears=66, tail=90, wag=0, fling=0, howl=0, curl=180, steep=180, gape=0, low=(), duck=0):
    """The same pose staged for one view, as an animator cheats a pose to the camera: the head bowed no further than `bow`
    (tucked right under and seen end-on, it is only a skull), the ears laid back no further than `ears`, the tail lifted no
    higher than `tail`, hung no more than `steep` below its carriage, curled no more than `curl` and swept at least `wag`
    to the side, and `fling` more for each degree that it may not lift; a howling head thrown back at least `howl`, its jaws at
    least `gape` apart; and the paws `low` ('rf', 'lf', 'rh', 'lh') that are in the air lifted only a third as high: seen end-on,
    where the legs that bear it are hidden behind them, it hung over its shadow. duck: its neck laid that much lower."""
    q = copy.copy(pose)
    q.neck -= duck
    q.head, q.solved = max(pose.head, -bow, howl if pose.head > HOWLS else -90), False
    q.ears = min(pose.ears - max(0, -bow - pose.head), ears)            # (with the head less bowed they are as upright as before)
    q.tail = max(min(pose.tail[0], tail), pose.hips[2] - steep), min(pose.tail[1], curl)
    q.wag, q.jaw = max(pose.wag, wag + fling * max(0, pose.tail[0] - tail)), max(pose.jaw, gape if pose.head > HOWLS else 0)
    for name in low:
        x, up, heel = getattr(pose, name)
        if up > 1:                                      # (a paw on the ground stays where it is)
            setattr(q, name, (min(x, x * .35) if name[1] == 'h' else x, up * .35, heel))
    q.solve()
    q.fold = min(q.fold, ears)
    return q


# ---- the fire
def glow(pose, view, x0=0, x1=16, half=180):
    """The mane's glowing heart: the neck itself from x0 to x1 (half: how far round from the crest it shows), drawn out to a
    point at the back, or it is a box of light. whole: all of it, where the licks are hot."""
    def core(step, k, whole=False):
        first = x0 + step * 4 if x0 + step * 4 < x1 else x1 - 1
        return hull([view.at(*on_neck(pose, *ring(first + (x1 - first) * u, a, k * (1 if whole else thick))))
                     for u, thick in ((0, .15), (.3, .7), (.6, 1), (1, 1)) for a in range(-half, half + 1, 20)])
    return core


NEAR = 7                                            # px between the tips of two licks


def uneven(view, licks):
    """The licks, but of two whose tips a view sees side by side, the shorter is much shorter: level tips make a slab, no fire."""
    ends = [(view.at(*pts[0]), view.at(*pts[-1])) for pts, _, _ in licks]
    size = [(math.dist(a, b), k) for k, (a, b) in enumerate(ends)]
    short = [any(size[i] < size[k] and math.dist(ends[i][1], ends[k][1]) < NEAR for k in range(len(licks))) for i in range(len(licks))]
    return [(shorter(pts, .66) if s else pts, w, a) for s, (pts, w, a) in zip(short, licks)]


DEEP = 5                                            # px


def mane_part(cv, name, view, licks, core=None, bright=(), soft=None):
    """Licks, the farthest first: laid in the outer tone, then again shorter and brighter, over the neck's glow. bright: the
    places of the few licks with a white-hot heart (or a rule that picks them, for a view that lays its heat out for itself).
    The heat comes from the glow: a lick that grows out of the cooler fire around it stays as cool, or its own heart is a
    loose bright blot. soft: a shape where they grow out of the licks under them, no line.
    It is one light, that runs out into the licks: theirs begins DEEP inside the glow, or a dark slit between the two makes the
    glow a lamp behind the collar."""
    p, licks = Part(cv, name, edge='O', soft=cv.mask(soft) if soft else None, gap='v'), uneven(view, licks)
    heat = [cv.mask(core(k, 1.05, True)) for k in (1, 2)] if core and not callable(bright) else None

    def hot(pts, k):
        X, Y = cv.xy(*view.at(*pts[0]))
        return not heat or heat[k].getpixel((round(X), round(Y)))

    def lay(length, width, ch, put, pick=lambda a: True, need=None, deep=0):
        for pts, w, a in licks:
            if pick(a) and (need is None or hot(pts, need)):
                q = [view.at(*t) for t in (shorter(pts, length) if length < 1 else pts)]
                (x0, z0), (x1, z1) = q[:2]
                k = deep / max(.1, math.dist(*q[:2]))
                q = [(x0 - (x1 - x0) * k, z0 - (z1 - z0) * k)] * bool(deep) + q
                put(ribbon(q, taper(len(q) - 1, w * width)), ch)

    def light(k, thick, length, width, ch, need=None):
        lit = [cv.mask(core(k, thick))] if core else []
        lay(length, width, ch, lambda line, _: lit.append(cv.mask(line)), need=need, deep=DEEP if core else 0)
        p.ink.paste(ord(ch), (0, 0), both(joined(functools.reduce(ImageChops.lighter, lit)), p.mask))
    if core:
        p.fill(core(0, 1.05), 'v')
    lay(1, 1, 'v', p.fill)
    light(1, .92, .78, .60, 'w')
    light(2, .8, .56, .34, 'y', 0)
    lay(.44, .22, 'z', p.tone, bright if callable(bright) else lambda a: a in bright, 1)
    return p.mend(14).tidy()


def joined(m):
    """The mask, the slits a pixel or two wide in it filled, and any hole of up to 20 px that this shuts in."""
    m = ImageChops.invert(grow(ImageChops.invert(grow(m))))
    for q in (q for hole in pinholes(m, 20) for q in hole):
        m.putpixel(q, 255)
    return m


GOING_OUT = {'z': 'y', 'y': 'w', 'w': 'v'}, {'z': 'w', 'y': 'v', 'w': 'u', 'v': 'u'}       # a tone down, two tones down


WORN = 'collar', 'strap', 'bell'
SPECK = 8                                           # px: less coat than this alone in the fire, or fire in the coat, is dirt
INSIDE = 6, 12                                      # px of a patch of coat that its line leaves free, or it is a black blot: on the
                                                    # hound's edge, and in the midst of the fire


def clean(parts):
    """Specks of coat that peep out of the fire, away from the rest of it, and of fire out of the coat, go."""
    top, fire = {}, [p for p in parts if p.edge == 'O']
    for p in parts:
        px, ink = p.mask.load(), p.ink.load()
        for x, y in ((x, y) for y in range(H) for x in range(W) if px[x, y]):
            top[x, y] = 'worn' if p.name in WORN else 'fire' if p in fire and chr(ink[x, y]) in 'uvwyz' else 'coat'
    for kind, other in (('coat', 'fire'), ('fire', 'coat')):
        for patch in patches((q for q in top if top[q] == kind), AROUND)[1:]:
            rim = {top.get((x + i, y + j)) for x, y in patch for i, j in AROUND}
            cells = set(patch)
            blot = kind == 'coat' and sum(all((x + i, y + j) in cells for i, j in SIDES) for x, y in patch) < INSIDE[None not in rim]
            if len(patch) > SPECK and not blot or other not in rim or kind == 'coat' and 'worn' in rim:     # (beside the collar
                continue                                                                                    # it is its shade)
            for q in patch:
                for p in parts:
                    if (p in fire) == (kind == 'fire') and p.name not in WORN:
                        p.mask.putpixel(q, 0)
                if kind == 'coat' and None not in rim:                                  # in the midst of the fire it burns too
                    fire[-1].mask.putpixel(q, 255)
                    fire[-1].ink.putpixel(q, ord('v'))


CRUMBS = 16                                         # px of the collar that must show, or it is only red specks in the fur


def burning(parts, pose, scrap=3):
    """The parts there are, back to front, the fire as low as it burns. A piece of the collar of fewer than `scrap` pixels
    that peeps out away from the rest of it goes."""
    parts, low = [p for p in parts if p], round(pose.dim * len(GOING_OUT))
    clean(parts)
    seen = {}
    for k, p in enumerate(parts):
        if p.name in ('collar', 'strap'):
            seen[p] = p.mask
            for q in parts[k + 1:]:
                seen[p] = minus(seen[p], q.mask)
    for p in [p for p in seen if p.name == 'collar' and sum(seen[p].histogram()[1:]) < CRUMBS]:
        parts.remove(p)
        del seen[p]
    if seen:
        red = functools.reduce(ImageChops.lighter, seen.values())
        px = red.load()
        for patch in patches(((x, y) for y in range(red.height) for x in range(red.width) if px[x, y]), AROUND)[1:]:
            for p in seen if len(patch) < scrap else ():
                for q in patch:
                    p.mask.putpixel(q, 0)
    for p in parts if low else ():
        if p.edge == 'O':
            p.remap(GOING_OUT[low - 1])
            p.gap = GOING_OUT[low - 1].get(p.gap, p.gap)
    return parts


WHIP = 20
SHOWN = 30                                           # how long a view draws a tail, at least
TAIL_WIDTH = (5.6, 6.6, 7.8, 9, 10, 10.7, 11, 10.8, 10.2, 9.2, 7.8, 6.2, 4.4, 2.4, .3)


def tail_shown(view, pose, sweep=1.0, hang=0.0, da=0.0, du=0.0, **swing):
    """The tail's middle line as a view shows it (tail_line). da, du: laid aside, for a view whose body would hide it. It
    keeps its length: truly foreshortened it was a stub each time it pointed at the eye or away from it."""
    line = [(a + da, u + du) for a, u in (view.at(*p) for p in tail_line(pose, sweep, hang, **swing))]
    x0, z0 = line[0]
    k = clamp(SHOWN / max(math.dist(line[0], q) for q in line), 1, 1.5)
    return [(x0 + (x - x0) * k, z0 + (z - z0) * k) for x, z in line]


def tail_part(cv, view, pose, sweep=1.0, hang=0.0, away=False, soft=0.0, da=0.0, du=0.0, coat=None, **swing):
    """The tail: a brush of coat that burns from a third of the way out. away: seen from behind, its tip is the nearest part
    of it and lies over its root. soft: how far round its root it melts into the rump, without a line. coat: the part that its
    root is painted on, if the mane must lie over that. The rest is its line's (tail_shown)."""
    line = tail_shown(view, pose, sweep, hang, da, du, **swing)
    n = len(line)
    p = Part(cv, 'tail', edge='O', gap='v')
    p.along = line                                      # (its handle in Pixelorama lies on it)
    for x, z in line[:4:3] if coat else line[:1] if soft else ():
        spot = cv.mask([(x + soft * math.cos(TAU * k / 12), z + soft * math.sin(TAU * k / 12)) for k in range(12)])
        p.soft = ImageChops.lighter(p.soft, spot) if p.soft else spot
    coat = coat or p
    left = [sum(math.dist(*q) for q in zip(line[k:], line[k + 1:])) for k in range(n)]  # what a view sees of it from here on:
    widths = [min(w, .3 + .8 * far) for w, far in zip(TAIL_WIDTH, left)]               # it tapers to one tip, even end-on
    # one bold lick stands off its top side, and is placed by its tip, so high over the tail's edge: set off at an angle, it sank
    # into a tail that curls up, and left a crumb. It leans along the tail, its tip well short of the tail's own, or it is a fin.
    # There is no room for it where the tail curls round, or is up beside a mane that stands on end; off the outside of a whip
    # it would be a fluke
    up = 1 if math.cos(math.radians(bearing(line[5], line[7]))) <= 0.2 else -1
    bend = (bearing(line[6], line[10]) - bearing(line[2], line[6]) + 180) % 360 - 180
    spur, reach = None, max(math.dist(line[0], q) for q in line)
    for e in () if pose.bristle * pose.tail[0] > 30 or pose.felled and bend * up > WHIP else (10, 9, 8, 7):
        out = math.radians(bearing(line[e - 1], line[e + 1]) - 90 * up)
        high = widths[e] / 2 + (.23 - .07 * pose.wind) * reach * (1 + .2 * math.sin(TAU * pose.flow - 5))
        tip = line[e][0] + high * math.cos(out), line[e][1] + high * math.sin(out)
        if math.dist(tip, line[-1]) > 10:
            root_at = line[e - 4]
            spur = *root_at, bearing(root_at, tip) + 16 * up, math.dist(root_at, tip), 9, -38 * up
            if math.dist(line[0], tip) < .66 * reach:
                break

    def flame(first):
        for put, ch, k, kw, kl, start in ((p.fill, 'v', 1, 1, 1, 0), (p.tone, 'w', .62, .55, .72, 3), (p.tone, 'y', .32, .26, .5, 5)):
            a = max(first, start) + (0 if ch == 'v' or not first else 1)
            z = n if ch != 'y' else n - 1
            wide = [w * k for w in widths[a:z]]
            if first:
                wide = [w * m for w, m in zip(wide, (.55, .85) + (1,) * n)]
            put(ribbon(line[a:z], wide), ch)
            if spur:
                x, y, way, long, width, curl = spur
                put(lick(x, y, way, long * kl, width * kw, curl), ch)

    def root():
        way, put = bearing(line[3], line[5]), coat.fill if away else coat.tone
        put(ribbon(line[:5], [w * 1.3 for w in (7, 8.4, 9, 9, 1)]), '3')
        for off, long in ((8, 9), (-10, 9)):
            put(lick(*line[3], way + off, long, 4), '3')
        coat.tone(ribbon(line[:4], [4, 4.4, 3.6, .6], 1, 1.6 if line[4][0] <= line[0][0] + 1 else -1.6), '4')
        if away:
            coat.tone(ribbon(line[:5], [9, 9.6, 9, 6, 1]), '4')
            coat.tone(ribbon(line[:4], [4.6, 5, 4, .6], 1, -1), '5')
    if away:
        root()
        flame(3)
        for off, long in ((22, 6), (4, 10), (-16, 7)):                                  # its coat runs out into the fire
            p.tone(lick(*line[3], bearing(line[3], line[5]) + off, long, 5), '3')
    else:
        flame(0)
        root()
    return p.mend(14).tidy()


def docked(tail, trunk):
    """The tail from where it leaves the rump on: what ran on over the back showed under the mane as a black scrap."""
    line = [tuple(int(v) for v in tail.cv.xy(*q)) for q in tail.along]
    first = max((k for k, q in enumerate(line) if trunk.mask.getpixel(q)), default=-1) - 1
    px = tail.mask.load()
    for q in ((x, y) for y in range(H) for x in range(W) if px[x, y]):
        if min(range(len(line)), key=lambda k: math.dist(line[k], q)) < first:
            px[q] = 0
    return tail


def clear_of(tail, view, licks):
    """The licks, each no longer than it can be without running over the tail's root, and as much thinner: there its line and
    the tail's were a knot, and the tail grew out of the mane."""
    near, out = grow(grow(tail.mask)), []
    for pts, w, a in licks:
        k = 1
        while k > .5 and both(tail.cv.mask(ribbon([view.at(*p) for p in shorter(pts, k)], taper(len(pts) - 1, w * k))), near).getbbox():
            k -= .07
        out.append((shorter(pts, k), w * k, a) if k < 1 else (pts, w, a))
    return out


def rooted(fire, line, on=None):
    """Fire under the fire, all along the back: between its tongues, or a pixel past the last one, the back's own line lay
    beside the fire's, and the two were a black bar. on: the part it burns on, and nothing but that."""
    base = minus(fire.cv.mask(line), fire.mask)
    if on:
        base = both(base, on.mask)
    fire.ink.paste(ord('v'), (0, 0), base)
    fire.mask = ImageChops.lighter(fire.mask, base)
    return fire.mend(14)


def closed(fire, *coats):
    """A finger of the coat between two flames, no more than 6 px high, burns too: it curled into the fire like a snail."""
    px, coat = fire.mask.load(), [p.mask.load() for p in coats if p]
    for x in range(W):
        lit = [y for y in range(H) if px[x, y]]
        for a, b in zip(lit, lit[1:]):
            if 1 < b - a <= 7 and all(any(c[x, y] for c in coat) for y in range(a + 1, b)):
                for y in range(a + 1, b):
                    px[x, y] = 255
                    fire.ink.putpixel((x, y), ord('v'))
    return fire


# ---- the collar and its bell
def collar_at(pose, t):
    """A point of the collar: t degrees round the neck, 0 on top, 90 on its right, 180 under the throat."""
    c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
    return pose.f['neck'](14 - 1.75 * c + 4.75 * c * c, 36.2 + 11.8 * c) + (8.6 * s,)


def collar_line(view, pose, t0, t1, da=0.0, du=0.0, wide=1.0, n=22):
    """The part of the ring from t0 to t1 that a view sees; wide: how much the ruff there spreads it; da, du: laid on it.
    It is one piece, and goes by whole pixels."""
    def at(t):
        x, z, r = collar_at(pose, t)
        return view.at(x, z, r * wide + pose.r['neck'])
    low = at(180)
    if pose.drawn:
        da, du = da + near(low[0]) - low[0], du + near(low[1]) - low[1]
    return [(a + da, u + du) for a, u in (at(t0 + (t1 - t0) * i / n) for i in range(n + 1))]


def collar_part(cv, view, pose, t0, t1, da=0.0, du=0.0, wide=1.0, w=4.0, shine=(.12, .4), shade=.42):
    p, n, q = Part(cv, 'collar'), 22, collar_line(view, pose, t0, t1, da, du, wide)
    p.fill(ribbon(q, [w * (.7 if i in (0, n) else 1) for i in range(n + 1)]), 'R')
    low = 1 if q[n // 2 + 1][0] < q[n // 2 - 1][0] else -1
    p.tone(ribbon(q, [w * shade] * (n + 1), 1, low * w * .32), 'r')
    i, j = int(n * shine[0]), int(n * shine[1])
    p.tone(ribbon(q[i:j + 1], [w * .3] * (j - i + 1), 1, -low * w * .22), 'q')
    return p


def under_collar(view, pose, da=0.0, du=0.0):
    """The bones of what hangs out below the collar, or a lowered head would hide all but crumbs of it: co, measured from the
    collar's lowest point (da, du: as the collar is drawn), and tip, the same but late, for the ends of the tufts."""
    x, z, r = collar_at(pose, 180)
    a, u = view.at(x, z, r + pose.r['neck'])
    (x1, z1), (x0, z0) = (view.of(pose, k, 22, 12) for k in ('tufts', 'chest'))
    return Bones(co=_from((a + da, u + du)), tip=_from((a + da + x1 - x0, u + du + z1 - z0)))


BELL = ['.GGG.', 'GhhGG', 'GhGGG', 'GGGGg', 'GkkkG', '.ggg.']
BELL_NEAR = ['..GG..', '.GhGG.', 'GhhGGG', 'GhGGGg', 'GGGGGg', 'GkkkkG', '.gGGg.']


def bell_part(cv, x, z, rows=BELL):
    p = Part(cv, 'bell')
    p.stamp(rows, round(x) - len(rows[0]) // 2, round(z))
    return p


def bell_at(view, pose, da=0.0, du=0.0):
    """Where the bell hangs: from the collar's lowest point, swinging after the neck."""
    x, z, r = collar_at(pose, 180)
    now, late = pose.f['neck'](21, 24), pose.f['bell'](21, 24)
    a, u = view.at(x + late[0] - now[0], z + late[1] - now[1], r + pose.r['bell'])
    return a + da, u + du


SWING = 17                                          # degrees


def strap_part(cv, view, pose, at, way, long=8.0):
    """The strap's loose end, chewed through and frayed: it sticks out from under the collar at the point `at` (across, up),
    pointing `way`, and swings after the bell, further, as it is lighter. As the neck rears up it hangs."""
    if pose.head > HOWLS:
        way += (264 - way) * .75
    (x1, z1), (x0, z0) = (view.at(*pose.f[k](21, 24), pose.r[k]) for k in ('bell', 'neck'))
    turn = ((x1 - x0) * math.sin(math.radians(way)) - (z1 - z0) * math.cos(math.radians(way))) * -14
    turn = clamp(near(turn, SWING), -2 * SWING, 2 * SWING)              # (it swings from one to the next of a few drawings:
    line, a = [(near(at[0]), near(at[1]))], way                         # its threads were new ones in each)
    for k in range(4):                                                  # it bends as it swings, its end the most
        a = way + turn * (k + 1) / 4
        x, z = line[-1]
        line.append((x + long / 4 * math.cos(math.radians(a)), z + long / 4 * math.sin(math.radians(a))))
    p = Part(cv, 'strap')
    p.fill(ribbon(line, [3.2] * 5), 'R')
    low = 1 if math.cos(math.radians(way)) > 0 else -1
    p.tone(ribbon(line, [1.3] * 5, 1, -low * 1.1), 'r')
    for off, far in ((-1.5, 3.4), (1.5, 2.4)):                          # it is torn in two, its threads pale. They set out from
        x, z = line[-1]                                                 # inside it: by a shaded pixel alone, one hung loose
        x, z = x - off * math.sin(math.radians(a)), z + off * math.cos(math.radians(a))
        dx, dz = math.cos(math.radians(a + off * 9)), math.sin(math.radians(a + off * 9))
        p.fill(ribbon([(x - 1.2 * dx, z - 1.2 * dz), (x + far * dx, z + far * dz)], [1.4, 1.1]), 'q')
    return p


STREAK = 6                                          # px: a shorter one curls round the eye, a yellow C


def streak_part(cv, view, pose, da=0.0, du=0.0, eyes=(4,)):
    """The light its eyes leave behind as the head flies, or None; da, du: where this view draws the eye."""
    trails = [t for r in eyes for t in eye_trail(view, pose, r)] if pose.streak else []
    trails = [t for t in trails if math.dist(t[0][0], t[0][-1]) >= STREAK]
    if not trails:
        return None
    p = Part(cv, 'streak', edge=None, crease=False)
    for pts, widths, ch in trails:
        p.fill(ribbon([(a + da, u + du) for a, u in pts], widths), ch)
    return p


def howl_pose():
    """The pose the howling heads are drawn in: the note at its loudest."""
    from .poses import poses
    return poses('howl')[4].solve()


def _bright(tones):
    return ''.join(sorted(tones, key=lambda c: -sum(k * v for k, v in zip((.3, .59, .11), PAL[c]))))


LEAST = (6, _bright('1234567abcduvwyz')), (3, _bright('qRr'))      # px: a smaller cluster of coat or fire, or of leather, is a speck


def layers(draw, pose):
    """One view of a pose: its parts as they lie on each other, back to front (pen.compose)."""
    return compose(draw(pose), DARK, least=LEAST)


def ink(draw, pose):
    """One view of a pose, as an image."""
    return flat(layers(draw, pose), PAL)
