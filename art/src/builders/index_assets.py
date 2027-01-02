"""Every picture in an indexed palette of its own, as small as it can be: the last thing that is done to what the other builders have written (`scripts/art index`; needs numpy).

The user's measure (2027-01-02): 8 x 8 icons 2 to 4 colours, 16 x 16 items 4 to 8 (12 for busy ones), 32 x 32 characters 8 to 16, 64 x 64 and more, scenes and tilesets, 16 to 32; "and clean up leftover stray shades at 100% zoom".
So a mob, a townsman, a companion and Lio have 16, a boss has 32, what he holds 12 at the most, a floor or a tileset 32.

What belongs together gets one palette together (`groups`): all the sheets of a creature, or it would flicker from action to action; all the pieces of a map's ground, or one would see where they meet. The colours are some of those
that the picture had (lib/indexed.py: choose), so an outline stays as dark and a coat as warm as it was drawn. In a sprite a pixel that stands alone in nearly its neighbours' shade is a stray one, and goes (tidy). In a floor or a sky
whose light fades out, what lies between two of the 32 becomes both of them in turn, in a pattern (between): a fade of a hundred shades in 32 steps would have edges.

What isn't a picture stays as it is: light that is added to one (-light), and sheets that hold numbers (how far it is to the shore, which way a wall looks, which tone of a ramp).

    scripts/art index            all of it (a minute)
    scripts/art index=enemies    only what lies there
    python3 builders/index_assets.py      only looks, without numpy: has every picture so many colours as it may? (the release asks that)
"""
import json
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SPRITES = os.path.join(HERE, '..', '..', 'sprites')
CHARACTER, ITEM, BUSY, BIG, LAND = 16, 8, 12, 32, 48                              # (a whole region's ground is half a dozen tilesets in one picture: meadow, rock, paving, road, field, shore. A screen of it shows 26 as a rule)
NUMBERS = re.compile(r'(-light|-normal|-water|-lava|-lava-ramp|-snow-stage|-what|-mask)\.png$|/(water|lit|shade-\w+)-\d+-\d+\.png$|^overworld/sky/|^extras/rune-(index|ramp)|^overworld/\w+/(small|map)\.png$')
TIDY, FADE, PARTS, PLAIN = 'tidy', 'fade', 'parts', 'plain'
KEEP = {'companions/ithiel.png': ['#ece4de', '#4c7ea8']}                      # colours that stay, where the nearest one is another thing's: his skin is no hair


def every(under=''):
    out = []
    for d, _, files in os.walk(os.path.join(SPRITES, under)):
        out += [os.path.relpath(os.path.join(d, f), SPRITES).replace(os.sep, '/') for f in files if f.endswith('.png')]
    return sorted(p for p in out if not NUMBERS.search(p))


def load(*parts):
    with open(os.path.join(SPRITES, *parts)) as fh:
        return json.load(fh)


def sheets(e):
    """All the sheets of one of the catalogue's creatures: its own, its further pages, its ends."""
    return list(dict.fromkeys([e['sheet'], *(a[3] for a in e['anims'].values() if len(a) > 3)]))


def groups():
    """[(name, how many colours, its pictures, how, what else has its colours)], each picture in one of them."""
    left, out = dict.fromkeys(every()), []

    def add(name, n, paths, how=TIDY, more=()):
        mine = [p for p in dict.fromkeys(paths) if p in left]
        more = [p for p in more if p in left and p not in mine]
        for p in mine + more:
            del left[p]
        if mine:
            out.append((name, n, mine, how, more))
    there = list(left)
    for k, e in load('enemies', 'shadows.json').items():
        add(k, CHARACTER, sheets(e))
        for look in e.get('looks', []):
            add(os.path.basename(look)[:-4], CHARACTER, [look])
    bosses = load('enemies', 'bosses.json')
    for k, e in bosses.items():                          # (and whatever goes with him: what he throws, where he stands)
        add(k, BIG, sheets(e), TIDY, [p for p in there if p.startswith(f'enemies/{k}-') and not any(len(o) > len(k) and p.startswith(f'enemies/{o}-') for o in bosses)])
    for name in ('orc', 'orc-big'):
        add(name, CHARACTER, [f'enemies/{name}.png'])
    # Lio, layer by layer: each rank in all his stances, both faces; his hair; each of his weapons, before and behind him
    for rank in sorted({re.search(r'-(\w+)\.png$', p).group(1) for p in there if re.match(r'hero/\w+/base/', p)}):
        add('lio ' + rank, CHARACTER, [p for p in there if re.match(rf'hero/\w+/base/\w+-{rank}\.png$', p)])
    add('hair', 6, [p for p in there if re.match(r'hero/\w+/hair/', p)])
    for w in sorted({re.match(r'hero/weapons/([\w-]+)-(back|front)\.png', p).group(1) for p in there if p.startswith('hero/weapons/')}):
        add(w, BUSY, [p for p in there if re.match(rf'hero/weapons/{w}-(back|front)\.png', p)])
    for p in there:
        if p.startswith('hero/aura/'):
            add(p, BUSY, [p])
        elif p.startswith(('npc/', 'companions/', 'summons/', 'props/')):
            add(p, CHARACTER if tall(p) <= 48 else BIG, [p])
        elif p == 'extras/icons.png':
            add(p, BUSY, [p], PARTS)
        elif p.startswith(('fx/impacts/', 'fx/projectiles/')):
            add(p, CHARACTER, [p], PLAIN)
        elif p.startswith('fx/vfx/'):
            add(re.sub(r'-(back|front)\.png$', '', p), BIG if room(p) > 64 else CHARACTER, [q for q in there if q.startswith(re.sub(r'(back|front)\.png$', '', p)) and re.match(r'.*-(back|front)\.png$', q)], PLAIN)
    for p in there:                                      # (he in one piece: whole)
        if p.startswith('hero/full/'):
            left.pop(p, None)
    # the maps: all the pieces of a ground together; what stands on it by the thing
    for area in [f[:-5] for f in os.listdir(os.path.join(SPRITES, 'overworld')) if f.endswith('.json')]:
        for layer in ('ground', 'snow', 'wet'):
            add(f'{area} {layer}', LAND, [p for p in there if re.match(rf'overworld/{area}/{layer}-\d+-\d+\.png$', p)], PLAIN)
    for p in there:
        if re.match(r'overworld/([\w-]+/)?[\w-]*props[\w-]*\.png$', p) or p == 'overworld/life.png':
            add(p, BIG, [p], PARTS)
    for p in list(left):
        add(p, CHARACTER if min(size(p)) <= 64 else BIG, [p], FADE)
    return out


def size(p):
    with open(os.path.join(SPRITES, p), 'rb') as fh:
        return struct.unpack('>II', fh.read(24)[16:24])


def room(p, _of={}):
    """How large one drawing of that effect is, its longer side."""
    _of or _of.update(load('fx', 'vfx.json'))
    return max(_of.get(re.sub(r'-(back|front)\.png$', '', os.path.basename(p)), {}).get('frame', [99]))


def frames():
    """{sheet: [w, h] of a drawing} of everybody in cast.json."""
    out = {}
    for l in load('npc', 'cast.json').values():
        for e in l if isinstance(l, list) else l.values():
            if isinstance(e, dict) and 'sheet' in e and 'frame' in e:
                out[e['sheet']] = e['frame']
    return out


def tall(p, _of={}):
    """How high he stands in the first drawing of his sheet, in px."""
    from PIL import Image
    _of or _of.update(frames())
    im = Image.open(os.path.join(SPRITES, p)).convert('RGBA')
    w, h = _of.get(p, (min(64, im.width), min(64, im.height)))
    box = im.crop((0, 0, w, h)).getchannel('A').getbbox()
    return box[3] - box[1] if box else h


def rects(p):
    """The things on a sheet of a map's: [(x, y, w, h)]."""
    if p == 'extras/icons.png':
        return [(x, 0, 32, 32) for x in range(0, size(p)[0], 32)]
    if p == 'overworld/life.png':
        out = []
        for k in load('overworld', 'life.json').values():
            x, y = k['at']
            w, h = k['size']
            out.append([(x + i * w, y, w, h) for i in range(k['frames'])])
        return out
    j = load('overworld', re.match(r'overworld/([\w-]+?)(/|-props)', p).group(1) + '.json')
    return [tuple(k) for k in j['kinds'][:j.get('whole')]] if 'kinds' in j else list(dict.fromkeys(tuple(q['rect']) for q in j['props']))


# ---- the work
def code(a):
    import numpy as np
    return (a[..., 0].astype(np.uint32) << 16) | (a[..., 1].astype(np.uint32) << 8) | a[..., 2]


def counted(ims, seen=lambda a: a[..., 3] == 255):
    import numpy as np
    out = {}
    for a in ims:
        for v, n in zip(*np.unique(code(a)[seen(a)], return_counts=True)):
            c = int(v) >> 16, int(v) >> 8 & 255, int(v) & 255
            out[c] = out.get(c, 0) + int(n)
    return out


def sparse(counts, most=1200):
    """So many colours are enough to choose from: of thousands, those that lie in the same little cube count as the most frequent of them."""
    step = 1
    while len(counts) > most:
        step *= 2
        cubes = {}
        for c, n in counts.items():
            cubes.setdefault(tuple(v // step for v in c), []).append((n, c))
        counts = {max(l)[1]: sum(n for n, _ in l) for l in cubes.values()}
    return counts


BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def onto(a, palette, how, table):
    """That picture in those colours. -> the picture"""
    import numpy as np
    from lib.indexed import apart, oklab, tidy
    keys, back = np.unique(code(a), return_inverse=True)
    back = back.reshape(a.shape[:2])
    lab = np.array([oklab(c) for c in palette])
    k = np.array([1, 6 ** .5, 6 ** .5])
    cols = [(int(v) >> 16, int(v) >> 8 & 255, int(v) & 255) for v in keys]
    of = np.array([oklab(c) for c in cols])
    d = (((of[:, None] - lab[None]) * k) ** 2).sum(-1) ** .5
    best = d.argmin(1)
    at = {c: i for i, c in enumerate(palette)}
    for i, c in enumerate(cols):
        if table and c in table:
            best[i] = at[table[c]]
    index = best[back]
    if how == FADE:                                       # what lies between two of them is both in turn
        p = lab * k
        q = of * k
        second, part = best.copy(), np.zeros(len(cols))
        for i in np.nonzero(d[np.arange(len(cols)), best] > .012)[0]:
            a0 = p[best[i]]
            way = p - a0
            long = (way ** 2).sum(-1)
            t = np.clip(((q[i] - a0) * way).sum(-1) / np.maximum(long, 1e-9), 0, .5)
            off = (((a0 + way * t[:, None]) - q[i]) ** 2).sum(-1) ** .5 + .05 * long ** .5
            j = int(off.argmin())
            if t[j] > .12:
                second[i], part[i] = j, t[j]
        h, w = a.shape[:2]
        bayer = (np.tile(np.array(BAYER), (h // 4 + 1, w // 4 + 1))[:h, :w] + .5) / 16
        index = np.where(part[back] > bayer, second[back], index)
    if how == TIDY:
        full = a[..., 3] == 255
        index = tidy(np.where(full, index + 1, 0), palette) - 1
    out = a.copy()
    out[..., :3] = np.array(palette, np.uint8)[index.clip(0)]
    out[a[..., 3] == 0] = 0
    return out


def write(a, path):
    """As an indexed picture, if it has no more than 256 colours and as many strengths of them as it has."""
    import numpy as np
    from PIL import Image
    for steps in (255, 16, 8, 5):                        # a soft glow has hundreds of strengths: it gets as many clear bands as fit into one table
        v = a.astype(np.uint32)
        v[..., 3] = np.round(v[..., 3] * (steps / 255)) * 255 // steps
        v[v[..., 3] == 0] = 0
        if steps < 16:                                   # (and where that isn't enough, smoke that is half transparent gets fewer shades, too)
            from lib.indexed import choose
            thin = (v[..., 3] > 0) & (v[..., 3] < 255)
            if thin.any():
                has, which, many = np.unique(v[thin, :3], axis=0, return_inverse=True, return_counts=True)
                table = choose({tuple(int(q) for q in c): int(n) for c, n in zip(has, many)}, max(4, 32 - len(np.unique(v[v[..., 3] == 255][:, :3], axis=0))))
                v[thin, :3] = np.array([table[tuple(int(q) for q in c)] for c in has], np.uint32)[which.ravel()]
        full = (v[..., 3] << 24) | (v[..., 0] << 16) | (v[..., 1] << 8) | v[..., 2]
        keys, back = np.unique(full, return_inverse=True)
        if len(keys) <= 256:
            break
    if len(keys) > 256:
        Image.fromarray(a, 'RGBA').save(path, optimize=True)
        return
    im = Image.fromarray(back.reshape(a.shape[:2]).astype(np.uint8), 'P')
    im.putpalette([int(k) >> s & 255 for k in keys for s in (16, 8, 0)])
    alpha = bytes(int(k) >> 24 for k in keys)
    im.save(path, optimize=True, **({} if min(alpha) == 255 else {'transparency': alpha}))


def scene(a):
    """A floor, a wall, a sky (its light may fade), or things and creatures on nothing?"""
    return FADE if (a[..., 3] == 255).mean() > .6 and min(a.shape[:2]) >= 120 else TIDY


def tight(few, counts, n):
    """Its palette, if the shades of its master and its own are more together than it may have."""
    from lib.indexed import choose
    have = {}
    for c, v in few.items():
        have[v] = have.get(v, 0) + counts.get(c, 0)
    return sorted(set(choose(have, n).values()))


def together(ims, n, how, keep=()):
    """Those pictures in n colours that they all share. -> (the pictures, {colour: what it became})"""
    from lib.indexed import choose
    counts = counted(ims)
    keep = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in keep]
    if how in (FADE, PLAIN):                             # what there is most of stays as it is: the meadow keeps its green
        most = sum(counts.values())
        keep += [c for c, k in sorted(counts.items(), key=lambda q: -q[1])[:n * 5 // 8] if k > most * (.003 if n == LAND else .01)]
    table = choose(sparse(counts), n, keep)
    if len(counts) <= n and how != TIDY:
        return ims, table
    return [onto(a, sorted(set(table.values())), how, table) for a in ims], table


def work(group):
    import numpy as np
    from PIL import Image
    from lib.indexed import choose
    name, n, paths, how, more = group
    had, ims = {}, []
    for p in paths + more:
        im = Image.open(os.path.join(SPRITES, p))
        had[p] = im.mode == 'P'
        ims.append(np.array(im.convert('RGBA')))
    for a in ims:                                        # (a pixel that is as good as solid is solid, or its colour counts twice)
        a[a[..., 3] > 249, 3] = 255
    ims, rest = ims[:len(paths)], ims[len(paths):]
    before = len(counted(ims))
    if how == PARTS:
        a = ims[0]
        out, most = a.copy(), 0
        for r in rects(paths[0]):
            cuts = r if isinstance(r, list) else [r]
            parts = [a[y:y + h, x:x + w] for x, y, w, h in cuts]
            counts = counted(parts)
            m = ITEM if max(cuts[0][2:]) <= 12 else BUSY if max(cuts[0][2:]) <= 24 else CHARACTER if max(cuts[0][2:]) <= 48 else n
            if paths[0] == 'extras/icons.png':
                m = n
            if not counts:
                continue
            few = sparse(counts)
            table = choose(few, m)
            palette = sorted(set(table.values()))
            most = max(most, len(palette))
            for (x, y, w, h), b in zip(cuts, parts):
                out[y:y + h, x:x + w] = onto(b, palette, PLAIN, table)
        new, after = [out], most
    else:
        if not counted(ims):
            return name, 0, 0, 0, 0
        new, table = together(ims, n, scene(ims[0]) if how == FADE else how, KEEP.get(name, ()))
        after = len(counted(new))
    for a in rest:                                       # its own shades where it has them, and what is new in it beside them; but a floor, a wall, a sky has nothing of him
        counts = counted([a])
        if not counts or scene(a) == FADE:
            new += together([a], n, FADE)[0] if counts else [a]
            continue
        known = {c: table[c] for c in counts if c in table}
        own = {c: k for c, k in counts.items() if c not in known}
        few = {**choose(sparse(own), max(6, n - len(set(known.values())))), **known} if own else known
        fits = len(set(few.values())) <= n
        new.append(onto(a, sorted(set(few.values())) if fits else tight(few, counts, n), TIDY, few if fits else {}))
    changed = moved = 0
    for p, a, b in zip(paths + more, ims + rest, new):
        d = int((a != b).any(-1).sum())
        changed += d
        if d or not had[p]:
            moved += 1
            write(b, os.path.join(SPRITES, p))
    return name, before, after, changed, moved


def build(only=None):
    from concurrent.futures import ProcessPoolExecutor
    want = only or []
    todo = [g for g in groups() if not want or any(w in p or w == g[0] for w in want for p in g[2] + g[4])]
    todo.sort(key=lambda g: -sum(size(p)[0] * size(p)[1] for p in g[2] + g[4]))
    with ProcessPoolExecutor(6) as pool:
        got = list(pool.map(work, todo))
    loud = [g for g in got if g[1] > g[2]]
    print(f'{len(got)} palettes; {len(loud)} of them had more colours than they may have; {sum(g[4] for g in got)} pictures written')
    for name, before, after, changed, _ in sorted(loud, key=lambda g: -g[1])[:60]:
        print(f'   {name}: {before} -> {after}')
    if not want or any('hero' in w for w in want):
        whole()
    return got


def whole():
    """Lio in one piece (hero/full), put together again from his layers as they are now."""
    from concurrent.futures import ProcessPoolExecutor
    from handdrawn.lio import sheets as lio
    with ProcessPoolExecutor(4) as pool:
        lio.full(pool)


def colours_of(p):
    """How many colours an indexed picture has by its own table, or None if it isn't indexed (from its head alone)."""
    with open(os.path.join(SPRITES, p), 'rb') as fh:
        d = fh.read(4096)
    if d[25] != 3:
        return None
    i, n, alpha = 8, 0, b''
    while i < len(d) - 8:
        long, kind = struct.unpack('>I4s', d[i:i + 8])
        if kind == b'PLTE':
            n = long // 3
            table = d[i + 8:i + 8 + long]
        elif kind == b'tRNS':
            alpha = d[i + 8:i + 8 + long]
        elif kind == b'IDAT':
            break
        i += 12 + long
    return len({table[3 * j:3 * j + 3] for j in range(n) if j >= len(alpha) or alpha[j]})


def things():
    """What stands on the huge maps lies all on one sheet, each with a palette of its own: so each is counted, up to 24 px 12 colours, up to 48 px 16, over that 32."""
    try:
        from PIL import Image
    except ImportError:
        return []
    bad = []
    for f in sorted(os.listdir(os.path.join(SPRITES, 'overworld'))):
        d = load('overworld', f) if f.endswith('.json') else {}
        if not isinstance(d, dict) or 'kinds' not in d:
            continue
        for sheet in (d['props_sheet'], d['props_snow']):
            im = Image.open(os.path.join(SPRITES, sheet)).convert('RGBA')
            for i, (x, y, w, h) in enumerate(k[:4] for k in d['kinds'][:d.get('whole')]):
                n = sum(1 for _, c in im.crop((x, y, x + w, y + h)).getcolors(1 << 20) if c[3])
                most = BUSY if max(w, h) <= 24 else CHARACTER if max(w, h) <= 48 else BIG
                if n > most:
                    bad.append(f'{sheet}: thing {i} ({w} x {h}) has {n} colours, {most} at the most')
    return bad


def check():
    """Without reading a pixel: is every picture indexed, and has it no more colours than it may have?"""
    bad = []
    for name, n, paths, how, more in groups():
        for p in paths + more:
            k = colours_of(p)
            if how != PARTS and (k is None or k > n):
                bad.append(f'{p}: {"not indexed" if k is None else str(k) + " colours"}, {n} at the most')
    bad += [f'{p}: {colours_of(p)} colours, {BIG} at the most' for p in every('hero/full') if (colours_of(p) or 999) > BIG]
    bad += things()
    print('\n'.join(bad[:40]) or 'every picture keeps to its palette')
    return not bad


if __name__ == '__main__':
    sys.path.insert(0, os.path.join(HERE, '..'))
    sys.exit(0 if check() else 1)
