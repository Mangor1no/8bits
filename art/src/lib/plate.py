"""Hard plates for pixel art: a suit of armour, a shield, a helm. A plate is a loft: rings of points along an axis. It is turned
in space and inked at the sprite's own size: every pixel asks which bit of the plate it sees (how far round it, how far along
it, which way that faces) and a painter chooses its tone. So a rim, a crack or a rivet is laid down once, on the plate, and
sits right from all eight sides, and the light always falls from the upper left of the picture. The lines round and between
plates are pen.compose's.

A plate stands on whole pixels (`snap` in look, sentinel/drawing.spot): as long as it doesn't turn it is the same drawing wherever it goes, and it can't
swim or shimmer.

Asking every pixel is slow in Python, so plate.c does it where there is a C compiler (python3 -m lib.plate checks that both see the same).
"""
import ctypes
import hashlib
import math
import os
import platform
import struct
import subprocess
from array import array
from itertools import chain
from pathlib import Path

LIGHT = (-.56, .62, .55)                            # where the light comes from: across, up, and from our side


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def unit(v):
    d = math.sqrt(dot(v, v)) or 1
    return v[0] / d, v[1] / d, v[2] / d


def cross(a, b):
    return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]


class Frame:
    """A rigid piece: where its origin is, and which way its own forward, right and up point (f, r, z of the creature)."""

    def __init__(self, at=(0, 0, 0), f=(1, 0, 0), r=(0, 1, 0), u=(0, 0, 1)):
        self.o, self.f, self.r, self.u = at, f, r, u

    def __call__(self, f, r, u):
        return tuple(self.o[k] + f * self.f[k] + r * self.r[k] + u * self.u[k] for k in range(3))

    def way(self, f, r, u):
        """A direction of the piece, in the creature's frame."""
        return tuple(f * self.f[k] + r * self.r[k] + u * self.u[k] for k in range(3))

    def turned(self, at=(0, 0, 0), yaw=0, pitch=0, roll=0):
        """A piece that sits on this one at `at`: yaw turns it to its right, pitch bows it forward, roll tilts it to its right."""
        F, R, U = self.f, self.r, self.u

        def spin(a, b, deg):
            c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
            return tuple(p * c + q * s for p, q in zip(a, b)), tuple(q * c - p * s for p, q in zip(a, b))
        F, R = spin(F, R, yaw)
        U, F = spin(U, F, pitch)
        U, R = spin(U, R, roll)
        return Frame(self(*at), F, R, U)


def along(a, b, front=(1, 0, 0)):
    """A frame at a whose up goes to b, its forward as near to `front` as may be: a limb's plate."""
    u = unit(tuple(q - p for p, q in zip(a, b)))
    r = cross(u, front)
    if dot(r, r) < 1e-6:
        r = cross(u, (0, 0, 1))
    r = unit(r)
    return Frame(a, cross(r, u), r, u)


def ring(t, front, back, side, n=24, square=0.0, at=(0, 0)):
    """An egg-shaped ring at height t: so far to the front, the back and each side; square: towards a box; at: its middle."""
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        k = 1 + square * (1 / max(abs(c), abs(s)) - 1)
        out.append((at[0] + (front if c >= 0 else back) * c * k, at[1] + side * s * k, t))
    return out


def turned(*rows, n=24, square=0.0):
    """A plate turned on a lathe: rows of (t, radius) or (t, front, back, side)."""
    return [ring(r[0], *(r[1:] if len(r) > 2 else (r[1],) * 3), n=n, square=square) for r in rows]


class Seen:
    """What a pixel sees of a plate. a: how far round it (degrees, 0 its front, + its right); t: how far along its axis;
    p: the place on it, in its own frame; n: the way it faces (across, up, to us); cap: 1 its last end, -1 its first, 0 its side;
    light: how much light falls there, -1 to 1."""
    __slots__ = 'a', 't', 'p', 'n', 'cap', 'light', 'near'


def compiled():
    """plate.c, compiled once and kept beside Python's own; None where that can't be done."""
    src = Path(__file__).with_name('plate.c')
    lib = src.parent / '__pycache__' / f'plate-{platform.system()}-{platform.machine()}-{hashlib.md5(src.read_bytes()).hexdigest()[:10]}.so'
    try:
        if not lib.exists():
            lib.parent.mkdir(exist_ok=True)
            new = lib.with_suffix(f'.{os.getpid()}')
            subprocess.run(['cc', '-O2', '-ffp-contract=off', '-shared', '-fPIC', '-o', str(new), str(src), '-lm'], check=True, capture_output=True)
            os.replace(new, lib)
        f = ctypes.CDLL(str(lib)).look
    except (OSError, subprocess.CalledProcessError):
        return None
    p, d, i = ctypes.c_void_p, ctypes.c_double, ctypes.c_int
    f.argtypes = [p, p, i, i, p, d, d, d, d, d, i, i, i, p, i]
    return f


FAST = compiled()
ROOM = 1 << 16
BUFFER = ctypes.create_string_buffer(80 * ROOM) if FAST else None
PIXEL = struct.Struct('10d')


def look(view, frame, rings, depth, snap=(0, 0), hard=False, caps=True, inside=False, placed=None):
    """The pixels that see a plate: {(column, row up): Seen}, in whole pixels from the creature's foot. depth: how much of the
    ground's depth shows up the picture. hard: flat facets (a blade), or else round. inside: its inner side is seen, too.
    placed: where each point of the rings is, if the piece is bent (a back) and no frame can say it."""
    n = len(rings[0])
    if not FAST or any(len(r) != n for r in rings):
        return slow(view, frame, rings, depth, snap, hard, caps, inside, placed)
    points = lambda rs: array('d', chain.from_iterable(chain.from_iterable(rs)))
    a, w, f = points(rings), placed and points(placed), array('d', (*frame.o, *frame.f, *frame.r, *frame.u))
    at = lambda v: v.buffer_info()[0]
    got = FAST(at(a), at(w) if w else None, len(rings), n, at(f), view.c, view.s, depth, *snap, hard, caps, inside, BUFFER, ROOM)
    if got < 0:
        return slow(view, frame, rings, depth, snap, hard, caps, inside, placed)
    out, (lx, ly, lz) = {}, LIGHT
    for x, y, near, px, py, pz, nx, ny, nz, cap in PIXEL.iter_unpack(memoryview(BUFFER)[:80 * got]):
        s = Seen()
        s.p, s.t, s.cap, s.near, s.n = (px, py, pz), pz, int(cap), near, (nx, ny, nz)
        s.a = math.degrees(math.atan2(py, px))
        s.light = nx * lx + ny * ly + nz * lz
        out[int(x), int(y)] = s
    return out


def slow(view, frame, rings, depth, snap=(0, 0), hard=False, caps=True, inside=False, placed=None):
    """look, in Python."""
    across, to_us = (view.c, view.s, 0), (-view.s, view.c, 0)
    world = placed or [[frame(*p) for p in r] for r in rings]
    m, n = len(rings), len(rings[0])

    def project(q):
        return q[0] * view.c + q[1] * view.s + snap[0], q[2] + depth * (q[0] * view.s - q[1] * view.c) + snap[1], dot(q, to_us) + depth * q[2]
    flat = [[project(q) for q in r] for r in world]
    faces = []
    for j in range(m - 1):
        for i in range(n):
            faces.append(((j, i), (j, (i + 1) % n), (j + 1, (i + 1) % n), (j + 1, i), 0))
    normals = {}
    if not hard:
        for j in range(m):
            for i in range(n):
                u = tuple(q - p for p, q in zip(world[j][i - 1], world[j][(i + 1) % n]))
                w = tuple(q - p for p, q in zip(world[max(0, j - 1)][i], world[min(m - 1, j + 1)][i]))
                normals[j, i] = unit(cross(u, w))
    out = {}

    def put(tri, cap, face_n):
        pts = [flat[j][i] for j, i in tri]
        (x0, y0, d0), (x1, y1, d1), (x2, y2, d2) = pts
        area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(area) < 1e-9:
            return
        for y in range(math.floor(min(y0, y1, y2) - .5), math.ceil(max(y0, y1, y2) + .5)):
            for x in range(math.floor(min(x0, x1, x2) - .5), math.ceil(max(x0, x1, x2) + .5)):
                px, py = x + .5, y + .5
                b = ((px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)) / area
                c = ((x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)) / area
                a = 1 - b - c
                if a < -1e-6 or b < -1e-6 or c < -1e-6:
                    continue
                near = a * d0 + b * d1 + c * d2
                if (x, y) in out and out[x, y].near >= near:
                    continue
                s = Seen()
                ps = [rings[j][i] for j, i in tri]
                s.p = tuple(a * ps[0][q] + b * ps[1][q] + c * ps[2][q] for q in range(3))
                s.a = math.degrees(math.atan2(s.p[1], s.p[0]))
                s.t, s.cap, s.near = s.p[2], cap, near
                nn = face_n
                if not hard and not cap:
                    ns = [normals[q] for q in tri]
                    nn = unit(tuple(a * ns[0][q] + b * ns[1][q] + c * ns[2][q] for q in range(3)))
                s.n = dot(nn, across), nn[2], dot(nn, to_us)
                s.light = dot(s.n, LIGHT)
                out[x, y] = s
    eye = unit((to_us[0], to_us[1], depth))
    for a, b, c, d, _ in faces:
        q = [world[j][i] for j, i in (a, b, c, d)]
        nn = cross(tuple(y - x for x, y in zip(q[0], q[2])), tuple(y - x for x, y in zip(q[1], q[3])))
        if dot(nn, nn) < 1e-12:
            continue
        nn = unit(nn)
        if dot(nn, eye) <= 0:
            if not inside:
                continue
            nn = tuple(-v for v in nn)
        put((a, b, c), 0, nn)
        put((a, c, d), 0, nn)
    for j, cap in ((0, -1), (m - 1, 1)) if caps else ():
        nn = tuple(cap * v for v in frame.u)
        if dot(nn, eye) > 0:
            for i in range(1, n - 1):
                put(((j, 0), (j, i), (j, i + 1)), cap, nn)
    return out


def step(v, *at):
    """Which band v falls in: 0 below the first of `at`, len(at) above the last."""
    return sum(v >= q for q in at)


if __name__ == '__main__':
    import random
    import time
    R, V, took = random.Random(7), type('View', (), {}), [0.0, 0.0]
    for k in range(400):
        v, yaw = V(), math.radians(R.choice((-90, -45, 0, 45, 90, 135, 180, 225, R.uniform(0, 360))))
        v.c, v.s = round(math.cos(yaw), 6), round(math.sin(yaw), 6)
        g = lambda s: R.uniform(-s, s)
        f = Frame((g(9), g(9), g(20))).turned(yaw=g(180), pitch=g(90), roll=g(90))
        rings = [ring(i * R.uniform(.5, 4), R.uniform(.2, 7), R.uniform(.2, 7), R.uniform(.2, 7), n=R.choice((8, 12, 20)) if not i else len(rings0)) for i in range(R.randint(2, 7)) for rings0 in [locals().get('rings0') or [0] * 12]]
        n = min(len(r) for r in rings)
        rings = [r[:n] for r in rings]
        way = dict(snap=(g(1), g(1)), hard=R.random() < .4, caps=R.random() < .7, inside=R.random() < .3, placed=[[tuple(c * 1.1 for c in f(*p)) for p in r] for r in rings] if R.random() < .4 else None)
        got = []
        for i, do in enumerate((look, slow)):
            t = time.perf_counter()
            got.append(do(v, f, rings, .5, **way))
            took[i] += time.perf_counter() - t
        a, b = ({q: tuple(getattr(s, n) for n in Seen.__slots__) for q, s in g.items()} for g in got)
        assert list(a.items()) == list(b.items()), (k, len(a), len(b))
    print('the same, bit for bit' if FAST else 'no C compiler here', f'- C {took[0] * 1000:.0f} ms, Python {took[1] * 1000:.0f} ms')
