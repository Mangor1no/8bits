"""A pixel-art downscale that keeps outlines whole (for the LPC figures, drawn larger than ours)."""
from PIL import Image
from collections import Counter
def lum(c): return 0.3*c[0]+0.59*c[1]+0.11*c[2]
def shrink(im, k):
    """Pixel-art downscale: each output pixel takes the commonest colour of its source footprint; the outline
    (the darkest colours) wins where it is at least a third of the footprint, so outlines stay unbroken."""
    W, H = im.size; w, h = round(W * k), round(H * k); src = im.load()
    out = Image.new('RGBA', (w, h)); op = out.load()
    for Y in range(h):
        for X in range(w):
            x0, x1 = int(X / k), max(int(X / k) + 1, int((X + 1) / k)); y0, y1 = int(Y / k), max(int(Y / k) + 1, int((Y + 1) / k))
            cs = [src[x, y] for x in range(x0, min(W, x1)) for y in range(y0, min(H, y1))]
            solid = [c for c in cs if c[3] > 0]
            if len(solid) * 2 < len(cs): continue
            dark = [c for c in solid if lum(c) < 40]
            pick = Counter(dark if len(dark) * 3 >= len(cs) else solid).most_common(1)[0][0]
            op[X, Y] = pick
    return out
