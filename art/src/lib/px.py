"""Tiny pixel-art toolkit for Keeper of the Light concept sprites.

A Sprite is a grid of cells. Each cell holds (part_id, color) or None.
Parts are drawn with a *ramp* (dark -> light hex colors) and shaded with a
top-left light: edges facing up/left get lighter, edges facing down/right
get darker. A selective outline (darkest tone of the touching ramp, darkened)
is added around the whole silhouette at the end.
"""
from __future__ import annotations

import colorsys
import math
import random
from PIL import Image, ImageChops, ImageDraw, ImageFont


def hx(c: str) -> tuple:
    c = c.lstrip('#')
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def to_hex(rgb) -> str:
    return '#%02X%02X%02X' % tuple(max(0, min(255, int(round(v)))) for v in rgb[:3])


def mix(a: str, b: str, t: float) -> str:
    A, B = hx(a), hx(b)
    return to_hex([A[i] + (B[i] - A[i]) * t for i in range(3)])


def dark(c: str, t: float = 0.35) -> str:
    return mix(c, '#0E0A16', t)


def light(c: str, t: float = 0.35) -> str:
    return mix(c, '#FFF6DC', t)


def desat(c: str, t: float = 0.6) -> str:
    r, g, b = hx(c)
    y = 0.3 * r + 0.59 * g + 0.11 * b
    grey = (y * 0.95 + 8, y * 0.95 + 4, y * 0.95 + 14)
    return to_hex([r + (grey[0] - r) * t, g + (grey[1] - g) * t, b + (grey[2] - b) * t])


def shift(c: str, dv: float, dh: float = 0.0, ds: float = 0.0) -> str:
    """Move a color in HSV: value by dv, hue by dh (turns), saturation by ds."""
    r, g, b = [v / 255 for v in hx(c)]
    h, s_, v = colorsys.rgb_to_hsv(r, g, b)
    h = (h + dh) % 1.0
    s_ = max(0, min(1, s_ + ds))
    v = max(0, min(1, v + dv))
    return to_hex([x * 255 for x in colorsys.hsv_to_rgb(h, s_, v)])


def hue_toward(c: str, target_h: float, amt: float) -> float:
    r, g, b = [v / 255 for v in hx(c)]
    h, _, _ = colorsys.rgb_to_hsv(r, g, b)
    d = ((target_h - h + 0.5) % 1.0) - 0.5
    return d * amt


def hramp(c: str, steps=(-0.36, -0.18, 0, 0.14, 0.26)) -> list:
    """5-tone hue-shifted ramp from one base color: shadows lean blue-violet and get
    more saturated, highlights lean warm yellow and get less saturated."""
    out = []
    for dv in steps:
        if dv < 0:
            dh = hue_toward(c, 0.72, 0.12 * (-dv / 0.18))
            out.append(shift(c, dv, dh, 0.10 * (-dv / 0.18)))
        elif dv > 0:
            dh = hue_toward(c, 0.13, 0.10 * (dv / 0.14))
            out.append(shift(c, dv, dh, -0.08 * (dv / 0.14)))
        else:
            out.append(c)
    return out


def ramp(*cols) -> list:
    """Ramp (dark -> light). One color: a 5-tone hue-shifted ramp. A 4-list is
    extended with a deeper shadow tone so every ramp has 5 tones."""
    cols = list(cols)
    if len(cols) == 1:
        return hramp(cols[0])
    if len(cols) == 2:
        d, l = cols
        return [shift(d, -0.2, hue_toward(d, 0.72, 0.1), 0.1), d, mix(d, l, 0.5), l, shift(l, 0.12, hue_toward(l, 0.13, 0.08), -0.08)]
    if len(cols) == 4:
        c0 = cols[0]
        return [shift(c0, -0.12, hue_toward(c0, 0.72, 0.08), 0.06)] + cols
    return cols


class Sprite:
    def __init__(self, w: int, h: int):
        self.w, self.h = w, h
        self.cells = [[None] * w for _ in range(h)]   # (part, color, ramp)
        self.glow = []                                # (x, y, r, color, alpha)
        self._pid = 0
        self.no_outline = set()
        self.no_contour = set()

    # ---------- parts -------------------------------------------------
    def part(self, rmp, shade=True, light_edge=True, dark_edge=True, outline=True, band=2):
        """Start a new part. Returns a Part to draw shapes into."""
        self._pid += 1
        return Part(self, self._pid, ramp(*rmp) if isinstance(rmp, (list, tuple)) else ramp(rmp),
                    shade, light_edge, dark_edge, outline, band)

    def px(self, x, y, color, pid=0):
        """Raw pixel (details: eyes, buttons). pid 0 = detail."""
        if 0 <= x < self.w and 0 <= y < self.h:
            self.cells[y][x] = (pid, color, None)

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.cells[y][x]
        return None

    def add_glow(self, x, y, r, color, alpha=0.35):
        self.glow.append((x, y, r, color, alpha))

    def erase(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.cells[y][x] = None

    # ---------- finish ------------------------------------------------
    def outline(self, color=None, diagonal=False):
        add = []
        for y in range(self.h):
            for x in range(self.w):
                if self.cells[y][x] is not None:
                    continue
                nbrs = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
                if diagonal:
                    nbrs += [(x - 1, y - 1), (x + 1, y - 1), (x - 1, y + 1), (x + 1, y + 1)]
                best = None
                for nx, ny in nbrs:
                    c = self.get(nx, ny)
                    if c is None or c[0] in self.no_outline:
                        continue
                    r = c[2]
                    base = r[0] if r else c[1]
                    cand = color or mix(dark(base, 0.62), '#140C1E', 0.5)
                    if best is None or sum(hx(cand)) < sum(hx(best)):
                        best = cand
                if best:
                    add.append((x, y, best))
        for x, y, c in add:
            self.cells[y][x] = (-1, c, None)
        return self

    def recolor(self, fn):
        for y in range(self.h):
            for x in range(self.w):
                c = self.cells[y][x]
                if c:
                    self.cells[y][x] = (c[0], fn(c[1]), c[2])
        self.glow = [(x, y, r, fn(col), a) for x, y, r, col, a in self.glow]
        return self

    def flip(self):
        for row in self.cells:
            row.reverse()
        self.glow = [(self.w - 1 - x, y, r, c, a) for x, y, r, c, a in self.glow]
        return self

    def image(self, scale=1, glow=False, shadow=True) -> Image.Image:
        img = Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0))
        p = img.load()
        for y in range(self.h):
            for x in range(self.w):
                c = self.cells[y][x]
                if c:
                    p[x, y] = hx(c[1]) + (255,)
        if scale != 1:
            img = img.resize((self.w * scale, self.h * scale), Image.NEAREST)
        return img

    def glow_image(self, scale=1, pad=0):
        """Light as stepped, dithered pixels on black, for a screen blend."""
        if not self.glow:
            return None
        W, H = self.w + 2 * pad, self.h + 2 * pad
        g = Image.new('RGB', (W, H), (0, 0, 0))
        gp = g.load()
        for (cx, cy, r, col, a) in self.glow:
            cr = hx(col)
            cx += pad
            cy += pad
            for y in range(max(0, int(cy - r)), min(H, int(cy + r) + 1)):
                for x in range(max(0, int(cx - r)), min(W, int(cx + r) + 1)):
                    d = math.hypot(x - cx, y - cy) / r
                    if d > 1:
                        continue
                    if d < 0.5:
                        al = a
                    elif d < 0.8:
                        al = a * 0.55
                    else:
                        al = a * 0.3 if (x + y) % 2 == 0 else 0
                    o = gp[x, y]
                    v = tuple(int(c * al) for c in cr)
                    gp[x, y] = tuple(max(o[i], v[i]) for i in range(3))
        if scale != 1:
            g = g.resize((W * scale, H * scale), Image.NEAREST)
        return g


class Part:
    def __init__(self, spr, pid, rmp, shade, le, de, outline, band):
        self.s, self.pid, self.r = spr, pid, rmp
        self.shade, self.le, self.de, self.band = shade, le, de, band
        self.mask = set()
        if not outline:
            spr.no_outline.add(pid)

    # shapes --------------------------------------------------------------
    def pt(self, x, y):
        self.mask.add((int(x), int(y)))
        return self

    def rect(self, x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.mask.add((x, y))
        return self

    def ellipse(self, cx, cy, rx, ry):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                if ((x - cx) / (rx + 0.5)) ** 2 + ((y - cy) / (ry + 0.5)) ** 2 <= 1.0:
                    self.mask.add((x, y))
        return self

    def poly(self, pts):
        ys = [p[1] for p in pts]
        n = len(pts)
        for y in range(int(min(ys)), int(max(ys)) + 1):
            yc = y + 0.5
            xs = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yc < y1) or (y1 <= yc < y0):
                    xs.append(x0 + (yc - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for x in range(int(math.floor(xs[i] + 0.5)), int(math.floor(xs[i + 1] + 0.5))):
                    self.mask.add((x, y))
        return self

    def line(self, x0, y0, x1, y1, w=1):
        steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(steps + 1):
            t = i / max(1, steps)
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t
            for dx in range(w):
                for dy in range(w):
                    self.mask.add((int(round(x)) + dx - w // 2, int(round(y)) + dy - w // 2))
        return self

    def rows(self, y0, spans):
        """spans: list of (x0, x1) per row starting at y0."""
        for i, sp in enumerate(spans):
            if sp:
                for x in range(sp[0], sp[1] + 1):
                    self.mask.add((x, y0 + i))
        return self

    def sym(self, cx2):
        """Mirror the mask around center line where x' = cx2 - x (cx2 = w-1 for full sprite)."""
        self.mask |= {(cx2 - x, y) for (x, y) in self.mask}
        return self

    def cut(self, other_mask):
        self.mask -= other_mask
        return self

    def rough(self, seed=1, amount=0.25):
        """Ragged edges: remove some edge pixels."""
        rnd = random.Random(seed)
        edge = [p for p in self.mask if any((p[0] + dx, p[1] + dy) not in self.mask
                                             for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        for p in edge:
            if rnd.random() < amount:
                self.mask.discard(p)
        return self

    # paint -----------------------------------------------------------------
    def draw(self, base=None, dither=False, contour=True, spec=False):
        """Shade with a top-left light. Tones: 0 deep shadow (contour), 1 shadow,
        2 base, 3 light, 4 highlight. Pixels bordering a part drawn earlier get a
        dark contour line, so overlapping parts read as separate shapes."""
        r = self.r
        n = len(r)
        base = (n // 2) if base is None else base
        m = self.mask
        cells = self.s.cells
        W, H = self.s.w, self.s.h
        def inside(x, y):
            return (x, y) in m
        for (x, y) in m:
            if not (0 <= x < W and 0 <= y < H):
                continue
            idx = base
            if self.shade:
                up = not inside(x, y - 1)
                lf = not inside(x - 1, y)
                dn = not inside(x, y + 1)
                rt = not inside(x + 1, y)
                rt2 = not inside(x + 2, y)
                rt3 = not inside(x + 3, y)
                dn2 = not inside(x, y + 2)
                if self.de and (rt or dn):
                    idx = base - 1
                elif self.de and self.band > 1 and (rt2 or dn2):
                    idx = base - 1
                elif dither and self.de and rt3 and (x + y) % 2 == 0:
                    idx = base - 1
                if self.le and (up or lf) and not (rt or dn):
                    idx = min(n - 1, base + 1)
                    if spec and up and lf:
                        idx = n - 1
                if dither and idx == base and (x + 2 * y) % 4 == 0:
                    idx = base - 1 if not (up or lf) else idx
            if contour:
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if (nx, ny) in m or not (0 <= nx < W and 0 <= ny < H):
                        continue
                    c = cells[ny][nx]
                    if c is not None and c[0] not in (0, self.pid, -1) and c[0] not in self.s.no_contour:
                        # only contour against parts behind (drawn earlier)
                        if (ny > y or nx > x) or True:
                            idx = 0
                            break
            cells[y][x] = (self.pid, r[max(0, min(n - 1, idx))], r)
        return self

    def flat(self, idx=None):
        idx = len(self.r) // 2 if idx is None else idx
        for (x, y) in self.mask:
            if 0 <= x < self.s.w and 0 <= y < self.s.h:
                self.s.cells[y][x] = (self.pid, self.r[idx], self.r)
        return self


# ---------------------------------------------------------------------------
# Sheets
# ---------------------------------------------------------------------------

FONT_PATH = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONT_BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def font(size, bold=False):
    try:
        return ImageFont.truetype(FONT_BOLD if bold else FONT_PATH, size)
    except Exception:
        return ImageFont.load_default()


def sheet(title, rows, scale=4, bg='#1B1726', cell_bg='#262035', pad=16, label_h=34,
          subtitle=None, cols=None, floor=True, ink=('#F3EDE0', '#B8B2A6', '#E8B04B', '#D8CBB0')):
    """rows: list of (row_label, [(name, Sprite or PIL image), ...]).
    Every cell in a row has the same height (tallest sprite)."""
    f_title, f_row, f_lbl = font(28, True), font(18, True), font(14)
    blocks = []
    width = 0
    for rl, items in rows:
        imgs = []
        for name, s in items:
            if isinstance(s, Sprite):
                im = s.image(scale)
                gl = s.glow_image(scale, pad=10)
                imgs.append((name, (im, gl)))
            else:
                imgs.append((name, (s, None)))
        chunks = [imgs] if not cols else [imgs[i:i + cols] for i in range(0, len(imgs), cols)]
        for ci, ch in enumerate(chunks):
            ch_h = max(im[0].height for _, im in ch) + label_h + pad
            ch_w = sum(max(im[0].width, 120) + pad for _, im in ch) + pad
            width = max(width, ch_w)
            blocks.append((rl if ci == 0 else None, ch, ch_h))
    header = 70 + (24 if subtitle else 0)
    height = header + sum(b[2] + (30 if b[0] else 6) for b in blocks) + pad
    width = max(width, 900)
    out = Image.new('RGBA', (width, height), hx(bg) + (255,))
    d = ImageDraw.Draw(out)
    d.text((pad, 18), title, font=f_title, fill=hx(ink[0]))
    if subtitle:
        d.text((pad, 54), subtitle, font=font(15), fill=hx(ink[1]))
    y = header
    for rl, ch, ch_h in blocks:
        if rl:
            d.text((pad, y), rl, font=f_row, fill=hx(ink[2]))
            y += 30
        else:
            y += 6
        x = pad
        for name, (im, gl) in ch:
            cw = max(im.width, 120)
            ch_img_h = ch_h - label_h - pad
            d.rectangle([x, y, x + cw, y + ch_img_h + label_h], fill=hx(cell_bg))
            ix = x + (cw - im.width) // 2
            iy = y + (ch_img_h - im.height)
            if floor:
                d.ellipse([ix + im.width * 0.15, iy + im.height - scale * 2,
                           ix + im.width * 0.85, iy + im.height + scale * 1], fill=hx('#1A1524'))
            if gl is not None:
                P = 10 * scale
                box = (ix - P, iy - P, ix - P + gl.width, iy - P + gl.height)
                region = out.crop(box).convert('RGB')
                region = ImageChops.screen(region, gl)
                out.paste(region, box[:2])
            out.alpha_composite(im, (ix, iy))
            # label (wrap)
            words, lines, cur = name.split(' '), [], ''
            for w_ in words:
                t = (cur + ' ' + w_).strip()
                if d.textlength(t, font=f_lbl) > cw - 6 and cur:
                    lines.append(cur)
                    cur = w_
                else:
                    cur = t
            lines.append(cur)
            for li, ln in enumerate(lines[:2]):
                tw = d.textlength(ln, font=f_lbl)
                d.text((x + (cw - tw) / 2, y + ch_img_h + 4 + li * 15), ln, font=f_lbl, fill=hx(ink[3]))
            x += cw + pad
        y += ch_h
    return out
