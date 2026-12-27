"""The Eclipse Fields outside Wickhaven, at noon, with the sun out: as wide as every arena is (lib/wide.py: 800 x 400, x -280 to 520 and y -48 to 352 in the fights' measures; Lio walks from x -80 to 320). Wheat up to the
horizon, and a cart track that leads down to the town. It is the middle of the harvest: on both sides of the field it has been cut already, and stands there in sheaves; everybody has run home. Drawn twice at the same spots, as it
stands in the dark and as it stands in the light of the motes, so that each pixel can be taken from the one whose light falls there. The wind goes over it in a loop of 6."""
import math

from PIL import Image

from lib.wide import HIGH, WIDE, X0, Y0, into_night

from .drawing import mess

LOOP = 6
SKY = 25                                            # where the field begins
TAU = math.tau
NIGHT = dict(soil=((24, 30, 44), (28, 35, 49)), track=((33, 37, 52), (41, 46, 62), (51, 57, 73)), wheat=((29, 37, 51), (35, 45, 59), (43, 56, 68), (56, 72, 82), (76, 94, 100)), sky=((15, 12, 31), (22, 17, 43), (34, 24, 58), (56, 36, 74), (94, 54, 84), (142, 82, 84), (188, 120, 92)),
             hill=(12, 11, 25), far=(20, 22, 38), sheaf=((36, 44, 56), (54, 64, 74), (76, 88, 94), (104, 116, 116)), line=(13, 14, 27), grass=((22, 32, 44), (28, 42, 52), (38, 56, 62)), poppy=((52, 34, 58), (84, 50, 76)), wood=((28, 26, 42), (44, 42, 60), (64, 62, 82)), band=(96, 84, 120))
GOLD = dict(soil=((96, 62, 38), (108, 71, 41)), track=((104, 72, 50), (124, 89, 60), (142, 105, 70)), wheat=((118, 78, 42), (144, 98, 48), (168, 119, 57), (194, 144, 70), (222, 178, 96)), sky=((15, 12, 31), (22, 17, 43), (34, 24, 58), (56, 36, 74), (94, 54, 84), (142, 82, 84), (188, 120, 92)),
            hill=(12, 11, 25), far=(34, 26, 34), sheaf=((116, 78, 40), (168, 118, 52), (214, 164, 78), (250, 214, 130)), line=(52, 32, 28), grass=((66, 74, 38), (92, 98, 46), (126, 128, 62)), poppy=((150, 44, 40), (214, 78, 58)), wood=((74, 46, 34), (112, 74, 48), (152, 108, 70)), band=(150, 60, 48))
INKS = NIGHT, GOLD


def noise(x, y, big):
    """Soft hills from 0 to 1, so big."""
    x, y = x / big, y / big
    i, j = math.floor(x), math.floor(y)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    a, b, c, d = (mess(i + p + 40, j + q + 40, 5) for q in (0, 1) for p in (0, 1))
    return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v


def middle(y):
    """Where the cart track runs."""
    return 118 + 13 * math.sin((y - 20) / 62) - 5 * math.sin(y / 27)


def on_track(x, y):
    wide = 7 + (y - SKY) * .034
    return abs(x - middle(y)) < wide + 1.6 * math.sin(y / 5 + x) * .5


def beside(x, y):
    """How far beyond the wheat that place is: below 0 it still stands there; up to 10 there is grass, and then they have cut it."""
    return max(-95 - 3.4 * math.sin(y * .043) - 1.6 * math.sin(y * .13 + 2) - x, x - 335 - 3.4 * math.sin(y * .039 + 1) - 1.6 * math.sin(y * .11))


# three tufts, as they stand, as they lean, as they bow: 0 the darkest tone to 4
TUFTS = [[['..3...', '..3..3', '3.2..3', '32.2.2', '2.112.', '.0110.'], ['....3.', '.3..3.', '.3.2.3', '.2.223', '..212.', '..011.'], ['...3..', '3..3..', '3.23.3', '.2.223', '.2112.', '..010.']],
         [['...33.', '..32.3', '.32.3.', '3.2.2.', '2.12..', '.011..'], ['....33', '.33.2.', '.3.2.3', '2..22.', '..212.', '..011.'], ['...33.', '.332..', '32.2.3', '2..22.', '.2112.', '..010.']],
         [['......', '...333', '.3322.', '32.2.3', '.112..', '011...'], ['......', '..3333', '33.22.', '.2.233', '.212..', '.011..'], ['......', '...333', '.3322.', '3.2233', '.2112.', '.010..']]]


def stook(ink, i):
    """{(across, up from its foot): colour}. Six sheaves, bound, with their heads together: none of them would stand alone. i: 0 or 1, the wind."""
    dark, mid, light, tip = ink['sheaf']
    line, band, px = ink['line'], ink['band'], {}

    def bundle(x0, x1, tall, tones, seed):
        for u in range(0, tall):
            k = u / tall
            c = x0 + (x1 - x0) * k + (i * 1.2 * k * k)
            wide = 5.2 - 3.0 * (k / .62) if k < .62 else 2.2 + 3.6 * (k - .62) / .38
            for x in range(round(c - wide), round(c + wide) + 1):
                off = (x - c) / max(1, wide)
                if u > tall - 1 - 6 * off * off - 3.4 * mess(x + 30, seed, 4):
                    continue
                t = 0 if off > .45 else 2 if off < -.25 else 1
                if (x * 3 + seed) % 5 == 0 and k < .9:
                    t = max(0, t - 1)
                if k > .74 and mess(x + 40, u, seed) > .5:
                    t = 3
                px[x, u] = tones[t] if abs(k - .62) > .035 else band
            if .7 < k and u < tall - 9 and u % 2 == seed % 2:                                   # its ears hang over
                px[round(c - wide) - 1, u] = tones[2]
                px[round(c + wide) + 1, u] = tones[1]
    for x0, x1, tall, seed in ((-9, -2, 35, 1), (9, 3, 34, 2)):
        bundle(x0, x1, tall, (line, dark, mid, mid), seed)
    for x0, x1, tall, seed in ((-13, -3, 32, 3), (13, 4, 31, 4), (1, 0, 34, 5)):
        bundle(x0, x1, tall, (dark, mid, light, tip), seed)
    edge = {(x + a, y + b) for x, y in px for a, b in ((1, 0), (-1, 0), (0, 1)) if y + b >= 0} - set(px)
    px.update({q: line for q in edge})
    return px


STOOKS = [(-128, 84), (-176, 92), (-226, 80), (-140, 138), (-196, 146), (-250, 134), (-138, 270), (-192, 278), (-246, 266), (-130, 334), (-186, 340), (-240, 330),
          (374, 76), (424, 88), (476, 78), (366, 132), (482, 142), (384, 258), (436, 268), (488, 254), (368, 326), (424, 338), (480, 330)]                                    # where they have bound it already
RICKS = [(394, 204, 23, 44), (446, 198, 20, 37), (-226, 206, 21, 40)]                                                                                                                                # and built ricks of it: where, half as broad, how high
CART = -152, 212
POPLARS = [(-262, 15), (-255, 19), (-247, 14), (-70, 13), (-64, 17), (-57, 15), (-51, 12), (300, 12), (306, 17), (313, 19), (320, 15), (326, 17), (470, 17), (477, 20), (484, 15)]
MILL = 40, 13                                       # it stands still. (Where, and how high its tower is)


class Field:
    def __init__(self, i, ink):
        self.i, self.ink = i, ink
        self.im = Image.new('RGB', (WIDE, HIGH), ink['soil'][0])
        self.px = self.im.load()
        self.sky()
        self.ground()
        self.wheat()
        stands = [(y, self.stook, (x, y)) for x, y in STOOKS] + [(r[1], self.rick, r) for r in RICKS] + [(CART[1], self.cart, CART)]
        for _, what, at in sorted(stands, key=lambda s: s[0]):
            what(*at)
        into_night(self.im)

    def p(self, x, y, c):
        i, j = x - X0, y - Y0
        if 0 <= i < WIDE and 0 <= j < HIGH:
            self.px[i, j] = c

    def dims(self, x, y, by=.7):
        i, j = x - X0, y - Y0
        if 0 <= i < WIDE and 0 <= j < HIGH:
            self.px[i, j] = tuple(round(v * by) for v in self.px[i, j])

    def stamp(self, rows, x, y, tones, tone=0):
        """A few pixels, its foot at y."""
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != '.' and y - len(rows) + 1 + j >= SKY:
                    self.p(x + i, y - len(rows) + 1 + j, tones[max(0, min(4, int(ch) + (tone if ch in '23' else 0)))])

    # ---- up there
    def sky(self):
        """Stars at noon. With the sun out, it is evening all round the horizon."""
        ink, tones = self.ink, self.ink['sky']
        for y in range(Y0, SKY):
            for x in range(X0, X0 + WIDE):
                self.p(x, y, tones[min(6, int((max(0, y) / 20) ** 1.25 * 6 + ((x + y) % 2) * .5))])
        for n in range(170):
            x, y = X0 + int(mess(n, 1) * WIDE), Y0 + int(mess(n, 2) * 59)
            if not (204 < x < 256 and 0 <= y < 18):     # (there they are counted, crowd.gd: Count)
                self.p(x, y, (150, 144, 196) if mess(n, 3) > .4 else (92, 84, 142))
        for x in range(X0, X0 + WIDE):
            h = 5 + 4 * noise(x + 400, 3, 46) + 2.2 * noise(x, 9, 11)
            for y in range(int(SKY - h), SKY):
                self.p(x, y, ink['hill'] if y < SKY - 2 else ink['far'])
        for x, high in POPLARS:                     # and black before it whatever stands on the hills
            for u in range(high):
                for a in range(-(u < high * .72), 1 + (1 < u < high * .5)):
                    self.p(x + a, SKY - 4 - u, ink['hill'])
        x, high = MILL
        for u in range(high):
            for a in range(-round(3 - 1.4 * u / high), round(3 - 1.4 * u / high) + 1):
                self.p(x + a, SKY - 4 - u, ink['hill'])
        for u, a in ((0, 2), (1, 1), (2, 0)):
            for b in range(-a, a + 1):
                self.p(x + b, SKY - 4 - high - u, ink['hill'])
        for arm in range(4):
            c, s = math.cos(.5 + arm * TAU / 4), math.sin(.5 + arm * TAU / 4)
            for r in range(10):
                for w in (0, 1) if r > 3 else (0,):
                    self.p(round(x + r * c - w * s), round(SKY - 3 - high + r * s + w * c), ink['hill'])

    # ---- the ground
    def ground(self):
        ink = self.ink
        for y in range(SKY, Y0 + HIGH):
            for x in range(X0, X0 + WIDE):
                off = beside(x, y)
                if on_track(x, y):
                    q = (x - middle(y)) / (7 + (y - SKY) * .034)
                    rut = min(abs(q - .52), abs(q + .52)) < .17
                    c = ink['track'][0 if rut else 1 + (noise(x, y * 1.6, 5) > .62)]
                elif off > 9 + 2 * math.sin(y * .21 + x * .1):                                   # cut, and only stubble there, in rows
                    row = (y - SKY + 1.4 * math.sin(x * .05)) % 6
                    c = ink['wheat'][3 if row < 1.6 and mess(x // 2, y // 3, 7) > .42 else 2 if row < 2.6 and mess(x // 2, y // 3, 8) > .3 else 1] if noise(x, y, 26) < .74 or row < 2.6 else ink['soil'][1]
                elif off > 0:
                    c = ink['grass'][(noise(x, y, 5) > .45) + (mess(x, y // 2, 3) > .84)]
                else:
                    c = ink['soil'][noise(x, y, 4) > .55]
                self.p(x, y, c)
        for n in range(120):                        # poppies, along it
            y = SKY + 10 + int(mess(n, 21) * 312)
            left = mess(n, 22) > .5
            x = next(v for v in (range(-60, -130, -1) if left else range(300, 370)) if beside(v, y) > 1) + (-1 if left else 1) * int(8 * mess(n, 23))
            for a, b, t in ((0, 0, 1), (1, 0, 0), (0, 1, 0), (0, 2, None)):
                self.p(x + a, y + b, ink['grass'][2] if t is None else ink['poppy'][t])

    def wheat(self):
        """A row over the one behind it."""
        wave = TAU * self.i / LOOP
        for row in range((Y0 + HIGH - SKY) // 5 + 3):
            y = SKY + 3 + row * 5
            for col in range(-18, 60):
                x = col * 6 - 3 + 3 * (row % 2) + int(mess(col, row, 1) * 3) - 1
                if beside(x + 3, y) > 0 or any(on_track(x + d, y) for d in (0, 3, 5)) and (mess(col, row, 6) > .3 or on_track(x + 3, y)):
                    continue
                blow = math.sin(x * .034 + y * .052 - wave) + .55 * math.sin(x * .021 - y * .037 - wave + 1.4)                                                                  # the wind
                lean = 2 if blow > .95 else 1 if blow > .3 else 0
                tone = (noise(x, y, 30) > .55) - (noise(x + 90, y, 22) > .66) + (blow > 1.3)
                self.stamp(TUFTS[lean][int(mess(col, row, 2) * 3)], x, y, self.ink['wheat'], tone)

    # ---- what stands on what is cut
    def shade(self, x, foot, half, deep):
        for b in range(-deep, deep + 1):
            for a in range(-half, half + 1):
                if math.hypot(a / half, b / deep) < 1:
                    self.dims(x + a, foot + b)

    def stook(self, x, y):
        self.shade(x + 3, y, 19, 5)
        for (a, u), c in stook(self.ink, self.i // 3).items():
            self.p(x + a, y - u, c)

    def rick(self, x, y, half, high):
        """Round, built about a pole, and combed so that the rain runs off."""
        dark, mid, light, tip = self.ink['sheaf']
        line, on = self.ink['line'], {}
        self.shade(x + 4, y, half + 7, 8)
        for u in range(-6, high + 1):
            k = u / high
            wide = half * (math.sqrt(max(0, 1 - (u / 7) ** 2)) if u < 0 else 1 + .12 * math.sin(math.pi * min(1, k * 1.7)) if k < .4 else 1.1 * math.cos((k - .4) / .6 * 1.44) ** .82)
            for a in range(-round(wide), round(wide) + 1):
                q = a / max(1, half)
                t = 3 if q < -.62 + .5 * k else 2 if q < .02 + .3 * k else 1 if q < .56 + .2 * k else 0
                comb = mess(round(a / (1 - .5 * max(0, k))) + 60, (u + 2 * a) // 9, 3)          # straw that runs down it
                on[a, u] = max(0, t - 1) if comb > .62 else min(3, t + 1) if comb < .1 else t
        for (a, u), t in on.items():
            out = any((a + i, u + j) not in on for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            self.p(x + a, y - u, line if out else (dark, mid, light, tip)[t])
        for u in range(high - 1, high + 6):
            self.p(x, y - u, line)
        for a in range(-round(half * .9), round(half * .9) + 1):                                # a cord round it, with stones on it
            u = round(high * .56 + 2.4 * (a / half) ** 2 * -1)
            if (a, u) in on and (a, u - 1) in on and (a + 1, u) in on and (a - 1, u) in on:
                self.p(x + a, y - u, line if a % 7 else tip)

    def cart(self, x, y):
        """Somebody has left it standing, half laden, with its shafts on the ground."""
        dark, mid, light = self.ink['wood']
        line = self.ink['line']
        self.shade(x + 2, y + 1, 32, 6)
        tones = self.ink['sheaf']
        for a in range(-22, 20):                    # what lies on it
            top = 19 + 13 * math.sqrt(max(0, 1 - ((a + 1) / 21.5) ** 2)) + 1.6 * mess(a + 40, 5)
            for u in range(18, int(top) + 1):
                self.p(x + a, y - u - round(a * .1), line if u == int(top) or a in (-22, 19) else tones[3 if u > top - 3 and a < 6 else 2 if mess(a + 40, u // 2, 9) > .5 and a < 10 else 1])
        for a in range(-25, 24):                    # its boards
            up = round(a * .1)
            for u in range(11, 19):
                c = line if u in (11, 18) or a in (-25, 23) else light if u in (17, 13) else mid if u not in (14, 15) else dark
                self.p(x + a, y - u - up, c)
        for a in range(24, 46):                     # its shafts
            up = round(12 - (a - 24) * .56)
            self.p(x + a, y - up, light)
            self.p(x + a, y - up + 1, dark)
        for r, c in ((10, line), (9, light), (8, mid), (7, line)):
            for n in range(120):
                self.p(round(x - 6 + r * math.cos(TAU * n / 120)), round(y - 9 + r * math.sin(TAU * n / 120)), c)
        for arm in range(6):
            for r in range(7):
                self.p(round(x - 6 + r * math.cos(.3 + arm * TAU / 6)), round(y - 9 + r * math.sin(.3 + arm * TAU / 6)), light if arm < 3 else mid)
        self.p(x - 6, y - 9, line)


def field(i, ink):
    return Field(i, ink).im


if __name__ == '__main__':
    import sys
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(2) as p:
        a, b = p.map(field, (0, 0), (NIGHT, GOLD))
    o = Image.new('RGB', (WIDE, HIGH * 2 + 8))
    o.paste(a, (0, 0))
    o.paste(b, (0, HIGH + 8))
    o.resize((o.width * 2, o.height * 2), 0).save(sys.argv[1])
