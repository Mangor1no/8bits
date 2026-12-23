"""The Gloomhound's fire, the mane and the tail: licks of violet flame that live in 3D (x forward, z up, r to the hound's
right), so every view shows the same mane. Each lick is one curve, thick at the root and thinning to a tip. It waves as it
burns, and each point of it follows the body later than the one before. Also the streaks its ember eyes leave."""
import math

from .skeleton import clamp

TAU = 2 * math.pi


def _pairs(rows):
    """The licks off the crest come in pairs, right and left, that burn nearly in step."""
    return [(x, s * a, *rest, (beat + (0.2 if s < 0 else 0)) % 1.0) for x, a, *rest, beat in rows for s in ((1, -1) if a else (1,))]


# the mane's licks, placed by hand: how far along the neck and the back; the place round it, in degrees from the crest, + to
# the right; the way it sets off in the running plane, 90 up, 180 straight back; how far it turns on its way, + further back,
# - up; how far it splays out sideways; its length; its width; its beat, when in the flicker it swings (0-1).
# They run back along the spine and flick up at their tips. Behind the ears lies only a thin one: the nape dips there, and the
# ears stand clear. Fanned out from the neck, over the ears, they were a wing.
MANE = _pairs([
    # the crest, from behind the ears over the withers to the middle of the back
    (13, 0, 184, -16, 0, 10.5, 7, .44), (8, 0, 160, -52, 0, 17, 6.5, .93), (2, 0, 164, -56, 0, 22.5, 8.5, .59),
    (-4, 0, 172, -58, 0, 22, 9, .6), (-10, 0, 182, -58, 0, 20, 6.5, .9),
    # down the sides, each following the one above
    (8, 46, 178, -36, 20, 15.5, 10.5, .45), (1, 52, 180, -40, 20, 14.5, 11.5, .1), (8, 84, 186, -40, 26, 13, 10.5, .78),
    (0, 88, 190, -40, 24, 20, 8.5, .78),
])
HOT = (0,)                                            # which of them burn white-hot at the root (their places)
# seen end-on, that would be a pointed hat, or nothing but dots: those two views lay it out for themselves. Facing us it is a
# ruff round the face that leaves the ears clear; from behind, a crown round the head and a cape that falls over the spine
FACING = _pairs([
    (8, 0, 150, -46, 0, 15.6, 13.2, .57), (2, 0, 165, -46, 0, 18.8, 13.3, .51),
    (9, 50, 130, -30, 46, 24, 14, .54), (9, 86, 140, -44, 66, 26, 14, .9), (9, 122, 160, -60, 82, 23, 13, .43),
])
BEHIND = _pairs([
    (13, 0, 126, 22, 0, 23, 13, 0), (8, 0, 139, 22, 0, 28, 14, .37), (3, 0, 151, 22, 0, 28, 13, .74),
    (3, 48, 158, -34, 26, 29, 13, .11), (2, 84, 176, -34, 34, 24, 12, .48), (5, 112, 200, -34, 34, 18, 11, .85),
    (10, 134, 226, -34, 26, 14, 10, .22),
    (13, 40, 126, -34, 36, 21, 12, .59), (13, 78, 150, -34, 54, 18, 11, .96), (13, 112, 198, -34, 52, 14, 10, .33),
])
NECK_RING = (37.0, 8.5, 7.5)                        # the neck: its middle's height, its half height, its half width
WITHERS, SINK = 1, .62                              # behind the withers the crest runs down onto the back


def ring(x, a, k=1.0):
    """A point of the neck, or of the back behind it: x along it, a degrees round it from the crest."""
    t = math.radians(a)
    return x, NECK_RING[0] - max(0, WITHERS - x) * SINK + NECK_RING[1] * k * math.cos(t), NECK_RING[2] * k * math.sin(t)


def on_neck(pose, x, z, r):
    """A point of the neck as it is now: the shoulders' end of it moves with the chest."""
    k = clamp((x - 2) / 10, 0.0, 1.0)
    a, b = pose.f['chest'](x, z), pose.f['neck'](x, z)
    side = pose.r['chest'] + (pose.r['neck'] - pose.r['chest']) * k
    return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, r + side


def licks(pose, trim=None, mane=MANE):
    """-> [(the points (x, z, r) of its middle line, its width, its place round the neck)] for every lick in this pose.
    trim(x, a) -> (length, splay) factors, and how far the lick is raised upright (0-1): a view may shorten the licks that
    would hide the head, or stand up the ones that would only point at us."""
    out, w = [], pose.wind
    chest, neck = (pose.drawn[k][0] if k in pose.drawn else v for k, v in (('chest', pose.chest[2]), ('neck', pose.neck_turn)))
    spine = mane is MANE
    torn = clamp((w - .6) / .25, 0, 1)
    rage = .3 * max(0, pose.bristle) if spine else 0                # calm it is low, so that it can burst
    drawn_in = max(clamp((1 - pose.flare) / .35, 0, 1), clamp(pose.chest[2] / 30, 0, 1)) if spine else 0
    for x, a, pitch, turn, splay, length, width, own in mane:
        if x < -3:                                                  # burning low, or as he rears, its last lick would lie
            x += (-3 - x) * drawn_in                                # on the back by itself
        kl, ks, up = trim(x, a) if trim else (1.0, 1.0, 0.0)
        k = clamp((x - 2) / 10, 0.0, 1.0)
        lean = chest + (neck - chest) * k                           # it turns with the neck it grows from, but fire rises:
        lean *= 0.7 if lean < 0 or not spine else 0.3               # behind a head thrown back it does not point at the ground
        way = pitch + lean + pose.bristle * (90 - pitch) * 0.5
        if spine and pose.bristle > 0:                              # and a howl's burst fans out, or it is a wing
            way -= 2.2 * (x + 3) * pose.bristle * clamp(lean / 12, 0, 1)
        way += (178 - way) * w * (0.75 if way < 178 else 0.5)
        way += (90 - way) * up
        out_by = splay * ks * (1 - 0.45 * w) * (1 if a >= 0 else -1)
        beat = TAU * (pose.flow + own + (0 if spine else pose.end_on))
        # speed, rage and a breath drawn in straighten it
        bend = turn * (1 - 0.8 * w) * (1 - (0.75 * min(1, abs(pose.bristle)) if spine else 0))
        long = length * kl * pose.flare * (1 + rage) * (1 + 0.09 * math.sin(beat + 1.3)) * (1 + 0.12 * w)
        if spine and not a:                                         # at full speed the wind tears the crest into tongues, the
            long *= 1 + .06 * torn * (x + 3)                        # front ones on top: all of them to one point, it is a leaf
            way -= 1.4 * torn * (x + 3)
        p = on_neck(pose, *ring(x, a, 0.8))
        pts, n, swing = [p], 8, 1 - .5 * w if spine else 1          # wind holds it down, or one tip stands up like an ear
        for q in range(1, n + 1):
            u = q / n
            wave = swing * math.sin(beat - 3.4 * u) * (5 + 17 * u)  # the wave runs out along the lick
            t = math.radians(way + bend * u + wave)
            e = math.radians(out_by + wave * 0.4)
            p = (p[0] + math.cos(t) * math.cos(e) * long / n, p[1] + math.sin(t) * math.cos(e) * long / n,
                 p[2] + math.sin(e) * long / n)
            pts.append(p)
        slim = 0.4 if pose.flare > 1 or not spine else 0.8          # a longer lick is wider, and a small flame thin, or it is
        wide = width * (1 - slim + slim * pose.flare)               # a lump. One cut short thins with it, where a view hides
        if not spine or pose.bristle < 0:                           # it behind the head or a breath draws it in, or a row of
            wide *= min(1, kl * min(1, pose.flare)) ** .75          # them is a wig
        out.append((_late(pose, pts, 'neck', 1.5, 0.75), wide, a))
    return out


# seen end-on, the pairs would mirror each other: no two are of a length (by their place round the neck); the crest leads, or
# the longest of the others stands up beside the head like a horn
UNEVEN = {0: 1.07, 40: 1.02, -40: .9, 78: .86, -78: 1.12, 48: .8, -48: .86, 84: 1.1, -84: .9,
          50: .95, -50: 1.1, 86: 1, -86: .92, 122: .9, -122: 1.05}


def rears(pose):
    """How far his neck is thrown back (0-1)."""
    return clamp((pose.chest[2] + pose.neck) / 40, 0, 1)


def swept(mane, pose, x=0.0, r=0.0, low=0.0):
    """Calm, the crest leans back, the more the higher (x), and the less it stands over the ears (low). A quarter view foreshortens
    how far it leans but not how high it stands, and an upright flame beside the ears is a third ear: there it leans further,
    or to a side (r). As he rears to howl his neck tips it back already."""
    by = (1 - clamp(pose.bristle, 0, 1)) * (1 - pose.wind) * (1 - rears(pose))

    def lean(pts):
        ups = [by * max(0, z - pts[0][1]) for _, z, _ in pts]
        return [(px + x * up, z - low * up, pr + r * up) for (px, z, pr), up in zip(pts, ups)]

    return [(pts if a else lean(pts), wide, a) for pts, wide, a in mane]


def blown(pose, lick, lean=1.0, curl=.5):
    """A lick for the views that see the mane end-on, or it is a star, or a headdress: it sets off outward and turns up at its
    tip, and all of them lean the same way, to the hound's right. The wind of its speed straightens them."""
    pts, width, a = lick
    root, n, out = pts[0], len(pts) - 1, []
    lean *= (3 + 2.5 * math.sin(TAU * (pose.flow + pose.end_on))) * (1 - 0.6 * pose.wind)
    for k, p in enumerate(pts):
        x, z, r = (q - o for q, o in zip(p, root))
        bow = curl * (1 - pose.wind) * (1 - k / n)
        out.append((root[0] + x * (1 - bow), root[1] + z * (1 - bow), root[2] + r * (1 + bow) + lean * (k / n) ** 2))
    return out, width, a


def tail_line(pose, sweep=1.0, hang=0.0, arcs=((36, 16), (16, 34)), late=2.0):
    """The tail's middle line, from the rump out. It hangs back and down, then sweeps up and to one side (pose.wag: how far;
    sweep: which way it shows best in a view); hang keeps its tip down, for a view that would fold it on itself.
    arcs: how a view shows it swing, as he stands and as he walks: the middle of its arc and its reach from there, in degrees
    to the hound's right. late: how many drawings its tip comes after its root."""
    lift, curl = pose.tail
    x, z = pose.f['hips'](-22.0, 33.0)
    root = 214 - lift + (pose.drawn['hips'][0] if 'hips' in pose.drawn else pose.hips[2])
    n, long, beat = 14, 38.0 * (1 + 0.10 * pose.wind), TAU * pose.flow
    r = pose.r['hips']
    pts = [(x, z, r)]
    for k in range(1, n + 1):
        u = k / n
        way = root - (curl + (98 - hang) * (1 - 0.75 * pose.wind)) * u ** 1.6 + 12 * math.sin(beat - 4.2 * u) * u
        turn = sweep * pose.wag
        if pose.swing[0]:
            middle, reach = arcs[pose.swing[0] - 1]
            turn = middle + reach * pose.past(late * u).swing[1]
        side = math.radians(clamp(turn * (1 - 0.6 * pose.wind) * u + 14 * math.cos(beat - 3.4 * u) * u, -78, 78))
        c = math.cos(side) ** 0.5
        x += math.cos(math.radians(way)) * c * long / n
        z += math.sin(math.radians(way)) * c * long / n
        r += math.sin(side) * long / n
        pts.append((x, z, r))
    return _late(pose, pts, 'hips', 2.2, 0.85)


def _late(pose, pts, part, frames, gain):
    """Follow-through: the further out along a lick or the tail, the longer it takes to hear that the body has moved."""
    if not pose.before:
        return pts
    speed = pose.wind if part == 'neck' else 9                      # (the mane trails; swung out far without the wind of its
    most, far = 14 + 12 * speed, 8 + 10 * speed                     # speed in it, it was a wing)

    def state(p):
        return (p.neck_at, p.neck_turn, p.r['neck']) if part == 'neck' else (p.hip_at, p.hips[2], p.r['hips'])
    at0, turn0, side0 = state(pose.solve())
    out, n, root = [], len(pts) - 1, pts[0]
    for k, p in enumerate(pts):
        at, turn, side = state(pose.past(frames * k / n))
        a = math.radians(clamp((turn - turn0) * gain, -most, most))
        x, z = p[0] - root[0], p[1] - root[1]
        dx, dz = (at[0] - at0[0]) * gain, (at[1] - at0[1]) * gain
        if dx > 0 and part == 'neck':                               # (as he pulls back it cannot run on into the head: it would
            dx *= .4                                                # bunch up there in a ball)
        near = min(1, far / (math.hypot(dx, dz) or 1))
        out.append((root[0] + x * math.cos(a) - z * math.sin(a) + dx * near, root[1] + x * math.sin(a) + z * math.cos(a) + dz * near,
                    p[2] + (side - side0) * gain))
    return out


# ---- the smear: what it stretches is drawn stretched (Pose.stretch, headlong); the embers of its eyes streak
def eye_trail(view, pose, r):
    """An eye leaves a line of light along the way it came, over the ground as well: (points, widths, tone), widest first."""
    pts = []
    for k in range(11):
        back = pose.streak * k / 10
        x, z = pose.past(back).f['head'](30.5, 38)
        pts.append(view.at(x - pose.speed * back, z, r + pose.r['head']))
    return [(pts, [w * (1 - k / 10) ** 0.8 for k in range(11)], ch) for w, ch in ((3.6, 'e'), (2.4, 'E'), (1.3, 'Y'))]
