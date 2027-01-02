"""The road between two regions, as one sees it while the next land is fetched ("We can have transition loading page between 2 places, but to travel between Wickhaven and Mossback we have to go on a road", the user,
2027-01-02): a stretch of the same road, painted with the same brushes as the maps, along which Lio walks on (game/scripts/ui/road.gd). One from west to east, one from north to south; the road runs along their middle,
so broad as it crosses every border (maps/world.py), and both ends are alike, so that one can begin again where the other ends."""
import numpy as np
from PIL import Image

from maps import flora as F
from maps import stuff as T
from maps.kit import Land, out
from maps.lay import BLOOM, BROAD, BUSH, DARK_BUSH, FERN, FIR, ROAD, SLIM, TUFT

LONG, VIEW = 1280, (640, 360)


def strip(w, h, points, seed, along):
    L = Land(w, h, seed)
    L.way(points, ROAD, rough=9)
    r = np.random.default_rng(seed)
    far = L._far(points, ROAD)[0]
    from scipy import ndimage
    far = ndimage.distance_transform_edt(~L.road)
    wood = ndimage.gaussian_filter(r.random((h // 10 + 2, w // 10 + 2)), 3.2)
    wood = (wood - wood.min()) / (wood.max() - wood.min())
    full = []

    def fits(x, y, wide, deep):
        return all(abs(x - a) > (wide + b) / 2 or abs(y - c) > (deep + d) / 2 for a, c, b, d in full)
    trees = [*BROAD, *FIR, *SLIM]
    for _ in range(5200):                                                                # trees in groups, and none so close before the road that its crown hangs over it
        x, y = int(r.integers(10, w - 10)), int(r.integers(14, h + 84))
        im = trees[int(r.integers(len(trees)))]
        row = L.road[max(0, min(h, y - im.height)):max(0, min(h, y)), max(0, x - im.width // 2):x + im.width // 2]
        if wood[min(h, y) // 10, x // 10] < 0.50 or row.any() or (y < h and far[y, x] < 20) or not fits(x, y, 44, 26):
            continue
        L.put(im, x, y, (18, 11))
        full.append((x, y, 44, 26))
    for kinds, n, wide, deep, gap in ((BUSH + DARK_BUSH, 26, 40, 20, 16), (FERN + TUFT[:2], 70, 22, 12, 8), (BLOOM[:4], 120, 16, 10, 6), ([F.twig(1), F.twig(2)], 12, 22, 10, 8)):
        for _ in range(n * 9):
            x, y = int(r.integers(8, w - 8)), int(r.integers(20, h - 2))
            if n and far[y, x] > gap + 18 * (wide > 30) and fits(x, y, wide, deep):
                L.put(kinds[int(r.integers(len(kinds)))], x, y, None)
                full.append((x, y, wide, deep))
                n -= 1
    from maps import ground
    ground.edges(L)
    g = L.paint()
    shade = np.array(L.shade(0.20).convert('RGBA'))[..., 3:] / 255
    a = np.array(g.convert('RGB')).astype(float)
    a *= 1 - shade * (1 - np.array([0.549, 0.525, 0.682]))
    g = Image.fromarray(a.astype(np.uint8)).convert('RGBA')
    for q in sorted(L.props, key=lambda q: q['base']):
        x, y = q['pos']
        if x < w and y < h:
            g.alpha_composite(q['im'].convert('RGBA'), (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
    return g.convert('RGB').quantize(64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)


def build():
    w, h = VIEW
    m = h // 2
    strip(LONG, h, [(-70, m), (0, m), (200, m), (420, m - 7), (660, m + 6), (880, m - 5), (1080, m), (LONG, m), (LONG + 70, m)], 23, 'x').save(out('sprites', 'overworld', 'road-we.png'), optimize=True)
    m = w // 2
    strip(w, LONG, [(m, -70), (m, 0), (m, 200), (m - 9, 420), (m + 8, 660), (m - 6, 880), (m, 1080), (m, LONG), (m, LONG + 70)], 29, 'y').save(out('sprites', 'overworld', 'road-ns.png'), optimize=True)
