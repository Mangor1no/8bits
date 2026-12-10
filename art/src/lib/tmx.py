"""A small Tiled (.tmx) reader and renderer: CSV layers, finite or infinite (chunked), flip flags.

Enough for the CraftPix packs' maps; animated tiles render as the frame placed in the map.
"""
import os
import xml.etree.ElementTree as ET

from PIL import Image

FLIP_H, FLIP_V, FLIP_D = 0x80000000, 0x40000000, 0x20000000


class Map:
    def __init__(self, path):
        self.path = path
        root = ET.parse(path).getroot()
        self.tw, self.th = int(root.get('tilewidth')), int(root.get('tileheight'))
        base = os.path.dirname(path)
        self.tilesets = []                          # (firstgid, image, columns, tilecount)
        for ts in root.findall('tileset'):
            if ts.get('source'):
                raise ValueError('external .tsx tilesets are not supported')
            img = ts.find('image')
            im = Image.open(os.path.join(base, img.get('source'))).convert('RGBA')
            self.tilesets.append((int(ts.get('firstgid')), im, int(ts.get('columns')), int(ts.get('tilecount'))))
        self.tilesets.sort(key=lambda t: t[0])
        self.layers = []                            # (name, {(x, y): gid})
        for layer in root.iter('layer'):
            cells = {}
            data = layer.find('data')
            if data.get('encoding') != 'csv':
                raise ValueError('only CSV layers are supported')
            chunks = data.findall('chunk') or [data]
            for ch in chunks:
                cx, cy = int(ch.get('x', 0)), int(ch.get('y', 0))
                w = int(ch.get('width', layer.get('width')))
                vals = [int(v) for v in ch.text.replace('\n', '').split(',') if v.strip()]
                for i, gid in enumerate(vals):
                    if gid:
                        cells[(cx + i % w, cy + i // w)] = gid
            if layer.get('visible') != '0':
                self.layers.append((layer.get('name'), cells))

    def bounds(self):
        pts = [p for _, cells in self.layers for p in cells]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        return min(xs), min(ys), max(xs) + 1, max(ys) + 1

    def tile(self, gid):
        flags, gid = gid & (FLIP_H | FLIP_V | FLIP_D), gid & 0x1FFFFFFF
        first, im, cols, _ = [t for t in self.tilesets if t[0] <= gid][-1]
        i = gid - first
        t = im.crop((i % cols * self.tw, i // cols * self.th, (i % cols + 1) * self.tw, (i // cols + 1) * self.th))
        if flags & FLIP_D:
            t = t.transpose(Image.Transpose.TRANSPOSE)
        if flags & FLIP_H:
            t = t.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        if flags & FLIP_V:
            t = t.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        return t

    def render(self, names=None, bounds=None):
        """Draw the named layers (all if None), in map order, inside bounds (tile units)."""
        x0, y0, x1, y1 = bounds or self.bounds()
        out = Image.new('RGBA', ((x1 - x0) * self.tw, (y1 - y0) * self.th))
        for name, cells in self.layers:
            if names is not None and name not in names:
                continue
            for (x, y), gid in cells.items():
                if x0 <= x < x1 and y0 <= y < y1:
                    t = self.tile(gid)
                    out.alpha_composite(t, ((x - x0) * self.tw, (y - y0) * self.th))
        return out
