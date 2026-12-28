"""Lio's sheets, for the page and the game. From art/src: python3 -m handdrawn.lio.sheets [stance ...] (or build.py hero, with the stances not drawn anew yet and the previews)

He comes in layers, so that any hair goes with any rank and any weapon of a stance: sprites/hero/<stance>/base/<face>-<rank>.png (bald), <stance>/hair/<style>.png, weapons/<weapon>-back.png (all of what he holds) and
-front.png (only what is nearer than he is). hero/full/<face>-<rank>.png has all four in one, for the game: the Knight with his broadsword.
Cells of 64 x 56, the ground under him at (32, 46); seven blocks of eight rows, one row a direction (ROWS), and in each block two actions side by side (WHERE). The Artificer has an eighth: at the levers of his Titan.
Only what has changed since the last time is drawn (CACHE): all of it takes about a minute, a pose a few seconds."""
import copy
import hashlib
import pickle
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageChops

from . import drawing, gear, poses, views
from .outfits import RANKS, SHAPE, palette
from .palette import PAL

ROOT = Path(__file__).resolve().parents[4] / 'art/sprites/hero'
W, H, AX, AY = 64, 56, 32, 46
COLS = 20
ROWS = ['down', 'side-left', 'side', 'up', 'down-side-left', 'down-side', 'up-side-left', 'up-side']
WHERE = {'idle': (0, 0), 'step': (0, 10), 'run': (1, 0), 'back': (1, 10), 'attack': (2, 0), 'third': (2, 10), 'run_attack': (3, 0), 'run_back': (3, 10), 'hurt': (4, 0), 'run_third': (4, 10), 'death': (5, 0), 'hold': (5, 10), 'cast': (6, 0), 'run_cast': (6, 10), 'drive': (7, 0)}
WEAPONS = {'sword': ['plain-sword'], 'knight': ['arming-sword', 'broadsword', 'longsword'], 'heavy': list(gear.HEAVY), 'daggers': list(gear.DAGGERS), 'bow': list(gear.BOWS), 'staff': list(gear.STAVES), 'crossbow': list(gear.CROSSBOWS)}
DONE = ('knight', 'heavy', 'daggers', 'bow', 'staff', 'crossbow')                                # drawn anew; the old hero (art/src/hero) still has the others
FACES, STYLES = ('male', 'female'), ('short', 'long', 'bob', 'buzz', 'ponytail', 'spiky')
HELD = {'blade', 'guard', 'grip', 'shield', 'left blade', 'left guard', 'left grip', *gear.BITS}
SAME = set('oijklmnpqrstuvwx')                      # tones that no rank changes: his skin, his hair, the scarf
BOX = (drawing.CX - AX, drawing.GY - AY, drawing.CX - AX + W, drawing.GY - AY + H)
ACTIONS = {}
CACHE = Path(tempfile.gettempdir()) / 'kotl-lio'                                              # the layers as they were drawn last, each with a mark of the pose that it shows


def pose_of(stance, action, i, holds=None):
    if stance not in ACTIONS:
        ACTIONS[stance] = poses.actions(stance)
    p = ACTIONS[stance][action][i]
    if holds:
        p = copy.copy(p)
        p.holds = holds
    return p


def plane(layers, want=None):
    """The letters of these layers, as one picture (0: nothing there)."""
    out = Image.new('L', (drawing.W, drawing.H))
    for name, ink, mk in layers:
        if want is None or name in want:
            out.paste(ink, (0, 0), mk)
    return out


def own(im, letters, line):
    """A layer that goes over any rank: where its line took the tone of clothes under it, it has a line of its own."""
    return im.point([0 if not v else v if chr(v) in letters else ord(line) for v in range(256)])


def base(view, pose, shape, face):
    got = drawing.layers(lambda p: [q for q in views.draw(view, p, wears=shape, style='none', looks=face) if q.name not in HELD], pose)
    return plane(got)


def hair(view, pose, style):
    got = drawing.layers(lambda p: [q for q in views.draw(view, p, style=style) if q.name not in HELD], pose)
    return own(plane(got, {'hair'}), SAME, 'n')


def held(view, pose):
    """What he holds: all of it, and what of it is before him."""
    pose = views.fitted(view, pose)
    tones = set('()[]{<>^-=+!@#$%tuGHoàáâãäåæèéêìíîðñòóôõ' + 'çëïöøùúûü¢£¤¥¦§©ª«®»vw' * (pose.holds in gear.STAVES) + 'äåæìíîñòóôõ¡¬¯¨°±²³tuvwE' * (pose.holds in gear.CROSSBOWS) + 'CDEF' * (gear.SHIELDS.get(pose.holds) == 'tower' or pose.holds in ('fang-daggers', 'recurve-bow')))
    whole = plane(drawing.layers(lambda p: views.draw(view, p, only='held'), pose))
    eye = {}
    parts = views.draw(view, pose, keep=eye)
    got = drawing.layers(lambda p: parts, pose)
    seen = own(plane(got, HELD), tones, 'o')
    at, body = eye['at'], eye['body']
    keep = Image.new('L', seen.size)
    px, out = seen.load(), keep.load()
    for y in range(drawing.H):
        for x in range(drawing.W):
            if px[x, y]:
                q = (x - drawing.CX, drawing.GY - y)
                near = max((at[q[0] + i, q[1] + j][0] for i in (-1, 0, 1) for j in (-1, 0, 1) if at.get((q[0] + i, q[1] + j), (0, 0, ''))[2] in HELD), default=None)
                if near is None:
                    continue
                by = [body[q[0] + i, q[1] + j] for i in range(-4, 5) for j in range(-4, 5) if (q[0] + i, q[1] + j) in body]
                if q in body or by and near > max(by):
                    out[x, y] = px[x, y]
    return whole, keep


def one(job):
    kind, stance, action, i, view, *what = job
    pose = pose_of(stance, action, i, what[0] if kind == 'held' else None)
    if kind == 'base':
        return [base(view, pose, *what).crop(BOX).tobytes()]
    if kind == 'hair':
        return [hair(view, pose, *what).crop(BOX).tobytes()]
    return [p.crop(BOX).tobytes() for p in held(view, pose)]


def painted(cells, pal):
    """A sheet of letters as a picture with a palette."""
    im = Image.new('P', (W * COLS, H * 8 * (1 + max(WHERE[a][0] for a, _, _ in cells))), 0)
    for (action, i, view), data in cells.items():
        b, c = WHERE[action]
        im.paste(Image.frombytes('L', (W, H), data), ((c + i) * W, (b * 8 + ROWS.index(view)) * H))
    used = {n for _, n in im.getcolors(256)}         # (only the tones that are in it: a new one for another weapon changes no other sheet)
    table = [v for n in range(256) for v in (pal.get(chr(n), (0, 0, 0)) if n in used else (0, 0, 0))]
    im.putpalette(table)
    return im


def save(im, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, optimize=True, transparency=0)


def code():
    """A mark of the code that draws: when that changes, everything is drawn again."""
    src = Path(__file__).resolve().parents[2]
    files = sorted(f for f in (src / 'handdrawn/lio').glob('*.py') if f.name not in ('poses.py', 'order.py', 'points.py'))
    files += [src / f for f in ('lib/pen.py', 'lib/plate.py', 'lib/plate.c', 'handdrawn/doubt/drawing.py', 'handdrawn/sentinel/skeleton.py')]
    return hashlib.md5(b''.join(f.read_bytes() for f in files)).hexdigest()


def mark(pose, view):
    """A mark of all that a view shows of a pose: its own numbers, and those of the drawings before it, that his scarf and his hair come after."""
    own = lambda p: repr(sorted((k, v) for k, v in vars(p).items() if k not in ('before', 'name', 'seen')))
    return hashlib.md5(''.join(map(own, [views.staged(view, pose), *pose.before])).encode()).hexdigest()


def build(stance, ex, only=None):
    acts = [(a, i, v) for a, ps in poses.actions(stance).items() for i in range(len(ps)) for v in ROWS]
    cells = lambda kind: [c for c in acts if kind != 'held' or c[0] != 'drive']                  # (there he holds nothing)
    kinds = [('base', s, f) for s in dict.fromkeys(SHAPE.values()) for f in FACES] + [('hair', s) for s in STYLES] + [('held', w) for w in WEAPONS[stance]]
    if only:
        kinds = [k for k in kinds if only(k)]
    CACHE.mkdir(exist_ok=True)
    this, jobs, was = code(), [], {}
    for k in kinds:
        path = CACHE / f'{stance}-{"-".join(k)}.pickle'
        old = pickle.loads(path.read_bytes()) if path.exists() else {}
        was[k] = path, old if old.get('code') == this else {'code': this}
        jobs += [((k[0], stance, a, i, v, *k[1:]), k, m) for a, i, v in cells(k[0]) for m in [mark(pose_of(stance, a, i, k[1] if k[0] == 'held' else None), v)] if was[k][1].get((a, i, v), ('',))[0] != m]
    for ((_, _, *cell), k, m), data in zip([((j[0], j[1], *j[2:5]), k, m) for j, k, m in jobs], ex.map(one, [j for j, _, _ in jobs], chunksize=max(1, min(24, len(jobs) // 64)))):
        was[k][1][tuple(cell)] = m, data
    got = {}
    for k, (path, now) in was.items():
        path.write_bytes(pickle.dumps(now))
        for cell in cells(k[0]):
            for n, d in enumerate(now[cell][1]):
                got.setdefault((*k, n), {})[cell] = d
    print(f'{stance}: {len(jobs)} of {sum(len(cells(k[0])) for k in kinds)} drawn')
    todo = []
    for k, cells in got.items():
        if k[0] == 'base':
            todo += [(cells, rank, ROOT / stance / 'base' / f'{k[2]}-{rank}.png') for rank in RANKS if SHAPE[rank] == k[1]]
        else:
            todo.append((cells, None, ROOT / stance / 'hair' / f'{k[1]}.png' if k[0] == 'hair' else ROOT / 'weapons' / f"{k[1]}-{('back', 'front')[k[2]]}.png"))
    list(ex.map(sheet, todo))
    return got


def sheet(job):
    cells, rank, path = job
    save(painted(cells, palette(rank) if rank else PAL), path)


def full(ex, stance='knight', weapon='broadsword'):
    """All in one sheet for the game, each face with its usual hair."""
    list(ex.map(whole, [(stance, weapon, face, style, rank) for face, style in (('male', 'short'), ('female', 'long')) for rank in RANKS]))


def whole(job):
    stance, weapon, face, style, rank = job
    out = None
    for p in (ROOT / 'weapons' / f'{weapon}-back.png', ROOT / stance / 'base' / f'{face}-{rank}.png', ROOT / stance / 'hair' / f'{style}.png', ROOT / 'weapons' / f'{weapon}-front.png'):
        im = Image.open(p).convert('RGBA')
        out = im if out is None else Image.alpha_composite(out, im)
    save(exact(out), ROOT / 'full' / f'{face}-{rank}.png')


def exact(im):
    """The same picture with a palette (it has fewer than 256 colours)."""
    tones = [c for _, c in im.getcolors(1 << 16) if c[3]]
    index = {c: i + 1 for i, c in enumerate(sorted(tones))}
    out = Image.new('P', im.size, 0)
    alpha = im.getchannel('A')
    for c, i in index.items():
        m = None
        for band, v in zip(im.split()[:3], c):
            b = band.point([255 if n == v else 0 for n in range(256)])
            m = b if m is None else ImageChops.multiply(m, b)
        out.paste(i, (0, 0), ImageChops.multiply(m, alpha))
    out.putpalette([v for c in [(0, 0, 0)] + sorted(tones) for v in c[:3]])
    return out


def make(stances=DONE):
    with ProcessPoolExecutor(8) as ex:
        for stance in stances:
            print(stance, len(build(stance, ex)), 'layers')
        if 'knight' in stances:
            full(ex)


if __name__ == '__main__':
    make(sys.argv[1:] or DONE)
