"""The Gloomhound's fire, the mane and the tail: licks of violet flame that live in 3D (x forward, z up, r to the hound's
right), so every view shows the same mane. Each lick is one curve, thick at the root and thinning to a tip. It waves as it
burns, and each point of it follows the body later than the one before. Also the streaks its ember eyes leave."""
import math

from .skeleton import clamp

TAU = 2 * math.pi


def _pairs(rows):
    """The licks off the crest come in pairs, right and left, that burn nearly in step: each with its own beat (0-1)."""
    return [(x, s * a, *rest, (0.37 * k + (0.2 if s < 0 else 0)) % 1.0) for k, (x, a, *rest) in enumerate(rows)
            for s in ((1, -1) if a else (1,))]


# the mane's licks, placed by hand: how far along the neck; the place round it, in degrees from the crest, + to the right;
# the way it streams in the running plane, 90 up, 180 straight back; how far it splays out sideways; its length; its width
MANE = _pairs([
    # the crest, from behind the ears to the shoulders
    (13, 0, 126, 0, 23, 13), (8, 0, 139, 0, 28, 14), (3, 0, 151, 0, 28, 13),
    # down the sides, each following the one above
    (3, 48, 158, 26, 29, 13), (2, 84, 176, 34, 24, 12), (5, 112, 200, 34, 18, 11), (10, 134, 226, 26, 14, 10),
    # round the face: these show from the front
    (13, 40, 126, 36, 21, 12), (13, 78, 150, 54, 18, 11), (13, 112, 198, 52, 14, 10),
])
NECK_RING = (37.0, 8.5, 7.5)                        # the neck: its middle's height, its half height, its half width


def ring(x, a, k=1.0):
    """A point of the neck: x along it, a degrees round it from the crest."""
    t = math.radians(a)
    return x, NECK_RING[0] + NECK_RING[1] * k * math.cos(t), NECK_RING[2] * k * math.sin(t)


def on_neck(pose, x, z, r):
    """A point of the neck as it is now: the shoulders' end of it moves with the chest."""
    k = clamp((x - 2) / 10, 0.0, 1.0)
    a, b = pose.f['chest'](x, z), pose.f['neck'](x, z)
    side = pose.r['chest'] + (pose.r['neck'] - pose.r['chest']) * k
    return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, r + side


def licks(pose, trim=None):
    """-> [(the points (x, z, r) of its middle line, its width, its place round the neck)] for every lick in this pose.
    trim(x, a) -> (length, splay) factors, and how far the lick is raised upright (0-1): a view may shorten the licks that
    would hide the head, or stand up the ones that would only point at us."""
    out, w = [], pose.wind
    for x, a, pitch, splay, length, width, own in MANE:
        kl, ks, up = trim(x, a) if trim else (1.0, 1.0, 0.0)
        k = clamp((x - 2) / 10, 0.0, 1.0)
        lean = pose.chest[2] + pose.neck * k                        # it turns with the neck it grows from
        way = pitch + lean * 0.7 + pose.bristle * (90 - pitch) * 0.5
        way += (178 - way) * w * (0.75 if way < 178 else 0.5)
        way += (90 - way) * up
        out_by = splay * ks * (1 - 0.45 * w) * (1 if a >= 0 else -1)
        beat = TAU * (pose.flow + own)
        long = length * kl * pose.flare * (1 + 0.09 * math.sin(beat + 1.3)) * (1 + 0.12 * w)
        p = on_neck(pose, *ring(x, a, 0.8))
        pts, n = [p], 8
        for q in range(1, n + 1):
            u = q / n
            wave = math.sin(beat - 3.4 * u) * (5 + 17 * u)          # the wave runs out along the lick
            bend = 22 if abs(a) < 30 else -34                       # the crest sweeps back; the sides' tips curl up
            t = math.radians(way + bend * u * (1 - 0.8 * w) + wave)
            e = math.radians(out_by + wave * 0.4)
            p = (p[0] + math.cos(t) * math.cos(e) * long / n, p[1] + math.sin(t) * math.cos(e) * long / n,
                 p[2] + math.sin(e) * long / n)
            pts.append(p)
        out.append((_late(pose, pts, 'neck', 1.5, 0.75), width * (0.6 + 0.4 * pose.flare), a))      # a longer lick is wider
    return out


# seen end-on, the pairs would mirror each other: no two are of a length (by their place round the neck); the crest leads, or
# the longest of the others stands up beside the head like a horn
UNEVEN = {0: 1.07, 40: 1.02, -40: .9, 78: .86, -78: 1.12, 48: .8, -48: .86, 84: 1.1, -84: .9}


def blown(pose, lick, lean=1.0, curl=.5):
    """A lick for the views that see the mane end-on, or it is a star, or a headdress: it sets off outward and turns up at its
    tip, and all of them lean the same way, to the hound's right. The wind of its speed straightens them."""
    pts, width, a = lick
    root, n, out = pts[0], len(pts) - 1, []
    lean *= (3 + 2.5 * math.sin(TAU * pose.flow)) * (1 - 0.6 * pose.wind)
    for k, p in enumerate(pts):
        x, z, r = (q - o for q, o in zip(p, root))
        bow = curl * (1 - pose.wind) * (1 - k / n)
        out.append((root[0] + x * (1 - bow), root[1] + z * (1 - bow), root[2] + r * (1 + bow) + lean * (k / n) ** 2))
    return out, width, a


def tail_line(pose, sweep=1.0, hang=0.0):
    """The tail's middle line, from the rump out. It hangs back and down, then sweeps up and to one side (pose.wag: how far;
    sweep: which way it shows best in a view); hang keeps its tip down, for a view that would fold it on itself."""
    lift, curl = pose.tail
    x, z = pose.f['hips'](-22.0, 33.0)
    root = 214 - lift + pose.hips[2]
    n, long, beat = 14, 38.0 * (1 + 0.10 * pose.wind), TAU * pose.flow
    r = pose.r['hips']
    pts = [(x, z, r)]
    for k in range(1, n + 1):
        u = k / n
        way = root - (curl + (98 - hang) * (1 - 0.75 * pose.wind)) * u ** 1.6 + 12 * math.sin(beat - 4.2 * u) * u
        side = math.radians(clamp(sweep * pose.wag * (1 - 0.6 * pose.wind) * u + 14 * math.cos(beat - 3.4 * u) * u, -78, 78))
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

    def state(p):
        return (p.neck_at, p.neck_turn, p.r['neck']) if part == 'neck' else (p.hip_at, p.hips[2], p.r['hips'])
    at0, turn0, side0 = state(pose.solve())
    out, n, root = [], len(pts) - 1, pts[0]
    for k, p in enumerate(pts):
        at, turn, side = state(pose.past(frames * k / n))
        a = math.radians((turn - turn0) * gain)
        x, z = p[0] - root[0], p[1] - root[1]
        out.append((root[0] + x * math.cos(a) - z * math.sin(a) + (at[0] - at0[0]) * gain,
                    root[1] + x * math.sin(a) + z * math.cos(a) + (at[1] - at0[1]) * gain,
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
