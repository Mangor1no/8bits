"""The Eclipse Fields outside Wickhaven, at noon, with the sun out: 240 x 304, wheat up to the horizon, a cart track that leads down to the town. Drawn twice at the same spots, as it stands in the dark and as it stands in
the light of the motes, so that each pixel can be taken from the one whose light falls there. The wind goes over it in a loop of 6."""
import math

from PIL import Image

from .drawing import mess

WIDE, HIGH, LOOP = 240, 304, 6
SKY = 25                                            # where the field begins
TAU = math.tau
NIGHT = dict(soil=((24, 30, 44), (28, 35, 49)), track=((33, 37, 52), (41, 46, 62), (51, 57, 73)), wheat=((29, 37, 51), (35, 45, 59), (43, 56, 68), (56, 72, 82), (76, 94, 100)), sky=((15, 12, 31), (22, 17, 43), (34, 24, 58), (56, 36, 74), (94, 54, 84), (142, 82, 84), (188, 120, 92)),
             hill=(12, 11, 25), far=(20, 22, 38), sheaf=((36, 44, 56), (54, 64, 74), (76, 88, 94), (104, 116, 116)), line=(13, 14, 27))
GOLD = dict(soil=((96, 62, 38), (108, 71, 41)), track=((104, 72, 50), (124, 89, 60), (142, 105, 70)), wheat=((118, 78, 42), (144, 98, 48), (168, 119, 57), (194, 144, 70), (222, 178, 96)), sky=((15, 12, 31), (22, 17, 43), (34, 24, 58), (56, 36, 74), (94, 54, 84), (142, 82, 84), (188, 120, 92)),
            hill=(12, 11, 25), far=(34, 26, 34), sheaf=((116, 78, 40), (168, 118, 52), (214, 164, 78), (250, 214, 130)), line=(52, 32, 28))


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


# three tufts, as they stand, as they lean, as they bow: 0 the darkest tone to 4
TUFTS = [[['..3...', '..3..3', '3.2..3', '32.2.2', '2.112.', '.0110.'], ['....3.', '.3..3.', '.3.2.3', '.2.223', '..212.', '..011.'], ['...3..', '3..3..', '3.23.3', '.2.223', '.2112.', '..010.']],
         [['...33.', '..32.3', '.32.3.', '3.2.2.', '2.12..', '.011..'], ['....33', '.33.2.', '.3.2.3', '2..22.', '..212.', '..011.'], ['...33.', '.332..', '32.2.3', '2..22.', '.2112.', '..010.']],
         [['......', '...333', '.3322.', '32.2.3', '.112..', '011...'], ['......', '..3333', '33.22.', '.2.233', '.212..', '.011..'], ['......', '...333', '.3322.', '3.2233', '.2112.', '.010..']]]


def stamp(px, rows, x, y, ink, tone=0):
    """A few pixels, its foot at y."""
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            q, r = x + i, y - len(rows) + 1 + j
            if ch != '.' and 0 <= q < WIDE and SKY <= r < HIGH:
                px[q, r] = ink[max(0, min(4, int(ch) + (tone if ch in '23' else 0)))]


def field(i, ink):
    im = Image.new('RGB', (WIDE, HIGH), ink['soil'][0])
    px = im.load()
    for y in range(SKY):                            # stars at noon, and black hills
        for x in range(WIDE):
            k = (y / 20) ** 1.25 * 6 + ((x + y) % 2) * .5                                        # with the sun out, it is evening all round the horizon
            px[x, y] = ink['sky'][min(6, int(k))]
    for n in range(26):
        x, y = int(mess(n, 1) * WIDE), int(mess(n, 2) * 11)
        if 180 < x < 228:                           # (how many of them are left stands there)
            continue
        px[x, y] = (150, 144, 196) if mess(n, 3) > .4 else (92, 84, 142)
    for x in range(WIDE):
        h = 5 + 4 * noise(x + 400, 3, 46) + 2.2 * noise(x, 9, 11)
        for y in range(int(SKY - h), SKY):
            px[x, y] = ink['hill'] if y < SKY - 2 else ink['far']
    for y in range(SKY, HIGH):
        for x in range(WIDE):
            if on_track(x, y):
                off = (x - middle(y)) / (7 + (y - SKY) * .034)
                rut = min(abs(off - .52), abs(off + .52)) < .17
                k = 0 if rut else 1 + (noise(x, y * 1.6, 5) > .62)
                px[x, y] = ink['track'][k]
            else:
                px[x, y] = ink['soil'][noise(x, y, 4) > .55]
    wave = TAU * i / LOOP
    for row in range((HIGH - SKY) // 5 + 3):        # wheat, a row over the one behind it
        y = SKY + 3 + row * 5
        for col in range(WIDE // 6 + 2):
            x = col * 6 - 3 + 3 * (row % 2) + int(mess(col, row, 1) * 3) - 1
            if any(on_track(x + d, y) for d in (0, 3, 5)):
                if mess(col, row, 6) > .3 or on_track(x + 3, y):
                    continue
            blow = math.sin(x * .034 + y * .052 - wave) + .55 * math.sin(x * .021 - y * .037 - wave + 1.4)                   # the wind
            lean = 2 if blow > .95 else 1 if blow > .3 else 0
            tone = (noise(x, y, 30) > .55) - (noise(x + 90, y, 22) > .66) + (blow > 1.3)
            stamp(px, TUFTS[lean][int(mess(col, row, 2) * 3)], x, y, ink['wheat'], tone)
    return im


if __name__ == '__main__':
    import sys
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(2) as p:
        a, b = p.map(field, (0, 0), (NIGHT, GOLD))
    o = Image.new('RGB', (WIDE * 2 + 8, HIGH))
    o.paste(a, (0, 0))
    o.paste(b, (WIDE + 8, 0))
    o.resize((o.width * 3, o.height * 3), 0).save(sys.argv[1])
