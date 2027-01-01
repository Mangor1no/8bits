"""Shadow creatures redrawn from hand-drawn CraftPix sheets (the art-style bar) instead of modelled in 3D.

The black grouse of the "hunt animals" pack and the three "slime mobs" are recoloured into
each shadow's own palette: every source colour is placed by its brightness on the shadow's ramp (so the drawing's
shading, clusters and outlines survive), with a few materials on ramps of their own (white feathers, the brow). Their eyes become the shadows' ember eyes, and are listed per
frame for the glow (shadows.json 'eyes').

The packs have four directions (down, up, left, right); the diagonals use the side views. Kinds without an attack
in the pack lunge with their run. Hurt is the shared flash, death the pack's own fall and then the shared smoke.

The raw packs are git-ignored (art/vendor/craftpix, licence: no handing on raw files): without them the kinds keep
the sheets already built. Only the built sheets are committed.
"""
import colorsys
import os

from PIL import Image

from builders.common import ROOT
from builders import shadow_common as cp

VENDOR = os.path.join(ROOT, 'vendor', 'craftpix')
HUNT = os.path.join(VENDOR, 'hunt-animals', 'PNG', 'Without_shadow')
SLIME = os.path.join(VENDOR, 'slime-mobs', 'PNG')
ROWS = {'down': 0, 'up': 1, 'left': 2, 'right': 3}
DIR8 = ['right', 'down-right', 'down', 'down-left', 'left', 'up-left', 'up', 'up-right']
SRC_ROW = {'right': 'right', 'down-right': 'right', 'down': 'down', 'down-left': 'left', 'left': 'left',
           'up-left': 'left', 'up': 'up', 'up-right': 'right'}
EMBER = (0xFF, 0xB0, 0x50)
EMBER_CORE = (0xFF, 0xE0, 0x9A)


def hx(*cols):
    return [tuple(int(c.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)) for c in cols]


def _hsv(c):
    return colorsys.rgb_to_hsv(*(x / 255 for x in c[:3]))


def _lum(c):
    return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]


def _at(ramp, t):
    t = min(1.0, max(0.0, t)) * (len(ramp) - 1)
    i = min(len(ramp) - 2, int(t))
    f = t - i
    return tuple(int(round(ramp[i][k] * (1 - f) + ramp[i + 1][k] * f)) for k in range(3))


# ---- the kinds: source sheets (file stem, frame size) per animation, the ramp, and materials on ramps of their own
def _hunt(name, stems):
    return {a: (os.path.join(HUNT, name, f'{stem}.png'), 32) for a, stem in stems.items()}


def _slime(n):
    d = os.path.join(SLIME, f'Slime{n}', 'Without_shadow')
    return {a: (os.path.join(d, f'Slime{n}_{stem}_without_shadow.png'), 64)
            for a, stem in (('idle', 'Idle'), ('run', 'Run'), ('attack', 'Attack'), ('death', 'Death'))}


WHITE = lambda h, s, v: s < 0.2 and v > 0.62            # noqa: E731  white feathers, a slime's glints
NAVY = lambda h, s, v: 0.5 < h < 0.75 and v < 0.45      # noqa: E731  a boar's bristles (boss_handdrawn.py)
RED = lambda h, s, v: (h < 0.04 or h > 0.93) and s > 0.45 and v > 0.45   # noqa: E731  the grouse's brow

KINDS = {
    'shadow-crow': dict(src=_hunt('Black_grouse', dict(fly='Black_grouse_Flight', death='Black_grouse_Death')), gamma=1.1,
                        ramp=hx('#0B0812', '#15101F', '#221A33', '#30254A', '#41325E', '#574478', '#7A64A0'),
                        mats=[(RED, hx('#7A2A10', '#FF6A3D', '#FFB050')), (WHITE, hx('#41325E', '#5E4C84', '#8A76B0'))], eyes='red'),
    'murk-slime': dict(src=_slime(1), gamma=1.0,
                       ramp=hx('#0C1210', '#16221C', '#22342A', '#30483A', '#44624C', '#6A8A66', '#9AB890'),
                       mats=[(WHITE, hx('#B8D4B0', '#E8F4E0', '#F8FFF4'))], eye_max=14, eye_core=True, eye_top=0.85),
    'ink-slime': dict(src=_slime(2), gamma=1.1,
                      ramp=hx('#08060C', '#14101C', '#221C2E', '#342C44', '#4C4260', '#6E6288', '#9484B4'),
                      mats=[(WHITE, hx('#B8A8E0', '#D8CCF4', '#F0EAFF'))], eye=(0xC8, 0xA0, 0xFF), eye_max=14, eye_core=True, eye_top=0.85),
    'cinder-slime': dict(src=_slime(3), keep=True),
}


# ---- recolouring
def palette(kind, cols, skip=()):
    """{source colour: shadow colour} for every colour the kind's sheets use."""
    k = KINDS[kind]
    if k.get('keep'):
        return {c: c for c in cols}
    ls = [_lum(c) for c in cols]
    lo, hi = min(ls), max(ls)
    res = {}
    for c in cols:
        h, s, v = _hsv(c)
        t = ((_lum(c) - lo) / max(1, hi - lo)) ** k.get('gamma', 1.0)
        for test, r in k.get('mats', []):
            if test not in skip and test(h, s, v):
                # place it on the material's ramp by its brightness among that material's colours
                same = [x for x in cols if test(*_hsv(x))]
                l2 = [_lum(x) for x in same]
                res[c] = _at(r, (_lum(c) - min(l2)) / max(1, max(l2) - min(l2)))
                break
        else:
            res[c] = _at(k['ramp'], t)
    return res


def find_eyes(im, side=0, maxn=4, core=False, edge_ok=False, slit=False, vmax=0.42, top_k=0.5):
    """The eyes: the pack draws them as tiny dots of dark slate blue inside the head. Small clusters (at most 4 px)
    of that colour, off the silhouette, in the upper part of the figure (and its front half in a side view)."""
    px = im.load()
    W, H = im.size
    bb = im.getbbox()
    if not bb:
        return []
    def eyeish(x, y):
        c = px[x, y]
        if c[3] < 255:
            return False
        h, s, v = _hsv(c)
        return 0.5 < h < 0.78 and s > 0.12 and v < vmax
    top = bb[1] + (bb[3] - bb[1]) * top_k
    mid = (bb[0] + bb[2]) / 2
    seen, found = set(), []
    for y in range(bb[1], bb[3]):
        for x in range(bb[0], bb[2]):
            if (x, y) in seen or not eyeish(x, y):
                continue
            comp, todo = [], [(x, y)]
            seen.add((x, y))
            while todo:
                cx, cy = todo.pop()
                comp.append((cx, cy))
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        q = (cx + dx, cy + dy)
                        if 0 <= q[0] < W and 0 <= q[1] < H and q not in seen and eyeish(*q):
                            seen.add(q)
                            todo.append(q)
            if len(comp) > maxn:
                continue
            inside = all(px[min(W - 1, max(0, cx + dx)), min(H - 1, max(0, cy + dy))][3] == 255
                         for cx, cy in comp for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            cy = sum(q[1] for q in comp) / len(comp)
            cx = sum(q[0] for q in comp) / len(comp)
            if (inside or edge_ok) and cy <= top and (side == 0 or (cx - mid) * side > -1):
                if core:                             # a ringed eye (the slimes): only the inside glows
                    lo = min(_lum(px[q]) for q in comp)
                    ring = [q for q in comp if _lum(px[q]) <= lo + 2]
                    comp = [q for q in comp if q not in ring] or comp
                    xs, ys = [q[0] for q in ring], [q[1] for q in ring]
                    comp += [(qx, qy) for qy in range(min(ys), max(ys) + 1) for qx in range(min(xs), max(xs) + 1)
                             if (qx, qy) not in ring and (qx, qy) not in comp and px[qx, qy][3] and _lum(px[qx, qy]) > 170]
                if slit and len(comp) > 3:          # a big round eye reads as a sparkle in ember: keep its middle row
                    comp = [q for q in comp if q[1] == round(cy)] or comp
                found.append((cy, comp))
    found.sort(key=lambda e: e[0])                   # the eyes are the highest dots (a nose or a spot sits lower)
    res = []
    for _, comp in found[:1 if side else 2]:
        res += comp
    return res


def _load(path, fw):
    im = Image.open(path).convert('RGBA')
    n = im.width // fw
    return {d: [im.crop((i * fw, r * fw, (i + 1) * fw, (r + 1) * fw)) for i in range(n)] for d, r in ROWS.items()}


def _lunge(frames, d):
    """An attack from the run: it gathers back, lunges (the hit in the middle) and settles."""
    dx, dy = {'right': (1, 0), 'left': (-1, 0), 'down': (0, 1), 'up': (0, -1)}[d]
    offs = [0, -1, -2, -1, 3, 5, 3, 1]
    res = []
    for i, o in enumerate(offs):
        f = frames[i % len(frames)]
        im = Image.new('RGBA', f.size)
        im.alpha_composite(f, (dx * o, dy * o)) if 0 <= dx * o and 0 <= dy * o else im.paste(f, (dx * o, dy * o), f)
        res.append(im)
    return res


def available(kind):
    return kind in KINDS and all(os.path.exists(p) for p, _ in KINDS[kind]['src'].values())


def frames_of(kind):
    """({anim: {dir: [images on the 160 x 160 canvas]}}, eyes, ms, canvas) in the layout creatures.pack wants."""
    k = KINDS[kind]
    src = {a: _load(p, fw) for a, (p, fw) in k['src'].items()}
    cols = set()
    for by in src.values():
        for fs in by.values():
            for f in fs:
                cols |= {c[:3] for c in f.getdata() if c[3] == 255}
    pal = palette(kind, sorted(cols))
    pal_death = palette(kind, sorted(cols), skip=(RED,))   # blood in the falls goes to smoke, not to embers
    red = {c for c in cols if RED(*_hsv(c))} if k.get('eyes') == 'red' else set()
    eye_col = k.get('eye', EMBER)
    core = EMBER_CORE if eye_col == EMBER else tuple(min(255, c + 50) for c in eye_col)
    fly = 'fly' in src
    move = 'fly' if fly else 'run'
    if 'attack' not in src:
        src['attack'] = {d: _lunge(src[move][d], d) for d in ROWS}
    # the feet: the lowest the figure reaches standing, the same place on every canvas
    base = src['fly' if fly else 'idle']['down'][0]
    fw = base.width
    foot = max(f.getbbox()[3] for f in src['fly' if fly else 'idle']['down'] if f.getbbox())
    canvas = (160, 160, 80, 120)
    at = (canvas[2] - fw // 2, canvas[3] - foot + (10 if fly else 0))
    frames, eyes, ms = {}, {}, {}
    times = {'idle': 180, 'run': 80, 'fly': 80, 'attack': 75, 'death': 100}
    for a in (['fly'] if fly else ['idle', 'run']) + ['attack', 'death']:
        frames[a], eyes[a], ms[a] = {}, {}, times[a]
        for d in DIR8:
            fs, es = [], []
            for f in src[a][SRC_ROW[d]]:
                g = f.copy()
                side = {'right': 1, 'left': -1}.get(SRC_ROW[d], 0)
                if k.get('keep') or a == 'death' or SRC_ROW[d] == 'up':     # no eyes on its back
                    ep = []
                elif red:
                    fp = f.load()
                    ep = [(x, y) for y in range(f.height) for x in range(f.width) if fp[x, y][3] == 255 and fp[x, y][:3] in red]
                else:
                    ep = find_eyes(f, side, k.get('eye_max', 4), k.get('eye_core', False), k.get('edge_ok', False),
                                   k.get('slit', False), k.get('eye_v', 0.42), k.get('eye_top', 0.5))
                px = g.load()
                P = pal_death if a == 'death' else pal
                for y in range(g.height):
                    for x in range(g.width):
                        c = px[x, y]
                        if c[3]:
                            px[x, y] = (*P.get(c[:3], c[:3]), c[3])
                for i, (x, y) in enumerate(ep):
                    px[x, y] = (*eye_col, 255)
                im = Image.new('RGBA', canvas[:2])
                im.alpha_composite(g, at)
                fs.append(im)
                es.append([(x + at[0], y + at[1]) for x, y in ep])
            frames[a][d], eyes[a][d] = fs, es
    base_a = 'fly' if fly else 'idle'
    frames['hurt'] = {d: cp.hurt(fs[0]) for d, fs in frames[base_a].items()}
    eyes['hurt'] = {d: [p[0], [(x - 1, y) for x, y in p[0]], [(x + 1, y) for x, y in p[0]], p[0]] for d, p in eyes[base_a].items()}
    ms['hurt'] = 70
    for d, fs in frames['death'].items():                # after the fall it goes to smoke
        smoke = cp.death(fs[-1], sum(map(ord, kind)))
        frames['death'][d] = fs + smoke[2:]
        eyes['death'][d] = eyes['death'][d] + [[]] * 4
    return frames, eyes, ms, canvas
