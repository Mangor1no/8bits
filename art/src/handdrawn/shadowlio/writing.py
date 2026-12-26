"""I Can End This Now, as the Book writes it (things.py makes the sheets): with each number it runs over its own pages, until they are black and only the letters are light; what it writes goes round him, once more
with each number, and at the last it burns; and when he throws it all at Lio, two words lie on the floor. His sword stays the one he has in his hand."""
import math
import random

from handdrawn.despair import freed as b
from handdrawn.hollow.road import noise
from handdrawn.hollow.things import outlined, paint
from lib.pen import Canvas, Part, compose

from .palette import PAL

TAU = math.tau
PAPER = 'pqrst'                                     # from the edge of a page to where the light falls on it
# the pages, as white as they are and with each number darker; and what is written on them: a letter, and what stands over or under the line
PAGES = [((112, 104, 138), (158, 150, 178), (196, 188, 208), (222, 215, 230), (240, 235, 246)),
         ((70, 60, 98), (98, 86, 130), (124, 112, 158), (148, 134, 182), (170, 156, 204)),
         ((34, 25, 56), (50, 37, 82), (66, 50, 106), (82, 63, 128), (98, 77, 150)),
         ((13, 9, 24), (18, 12, 33), (24, 16, 43), (31, 21, 56), (40, 28, 72))]
HANDS = [((18, 14, 28), (40, 32, 58)), ((12, 8, 22), (30, 20, 50)), ((222, 206, 250), (162, 138, 216)), ((250, 244, 255), (176, 132, 250))]
INK, WET = (9, 6, 17), (98, 60, 182)
LINES = 4, 5, 6, 6                                  # of writing on a page
WRITING = 'nln npl nnl pn lnn '                     # l: a letter that goes up, p: one that goes down


def bare():
    """The Book as it lies open, and nothing on its pages: {(x, down): letter}."""
    cv, mid = Canvas(b.W, b.H, b.CX, b.GY), (0, b.HOVER)
    ground = Part(cv, 'shadow', edge=None, crease=False)
    ground.fill([(16 * math.cos(TAU * k / 16), 4.8 * math.sin(TAU * k / 16)) for k in range(16)], '4')
    parts = [ground, b.cover(cv, 'back', 0.0, mid), *b.pages(cv, 'right', 0.0, mid, 3), b.cover(cv, 'front', 180.0, mid), *b.pages(cv, 'left', 180.0, mid, 3)]
    got = {}
    for _, ink, mask in compose([q for q in parts if q.mask.getbbox()], b.DARK, least=((4, 'fedcba'), (3, 'tsrqp'))):
        tone, seen = ink.load(), mask.load()
        got.update({(x, y): chr(tone[x, y]) for y in range(b.H) for x in range(b.W) if seen[x, y]})
    return got


def written(level, done, seed=0):
    """What stands on both pages, as far as it has got (0 to 1, the left page first): {(x, down): 0 a letter, 1 what goes over or under the line}."""
    got, many = {}, LINES[level]
    for page, open_ in enumerate((180.0, 0.0)):
        at = b.half(1, open_)
        for j in range(many):
            k = done * 2 * many - page * many - j
            if k <= 0:
                continue
            v = .15 + .70 * j / (many - 1)
            x0, x1 = sorted((round(at(.18, v)[0]), round(at((.84, .90, .74, .86, .80, .88)[(j + page) % 6], v)[0])))
            for x in range(x0, x0 + round((x1 - x0) * min(1, k)) + 1):
                u = abs(x) / b.WIDE
                y = b.GY - round(at(u, v)[1] + b.HOVER)
                ch = WRITING[(x * 5 + 11 * j + 3 * seed + 7 * page) % len(WRITING)]
                if ch != ' ':
                    got[b.CX + x, y] = 0
                    if ch in 'lp' and many < 6:
                        got.setdefault((b.CX + x, y + (1 if ch == 'p' else -1)), 1)
    return got


def writes(row, i):
    """Rows 0 to 3, 6 of each: the ink runs over its pages from the middle out, and then it writes. Row 4, 6: they are black, and what stands there burns. Row 5, 6: all the ink is gone from them, down over the edge."""
    level = min(row, 3)
    px, out = bare(), {}
    rag, fine = noise(61 + row, 5), noise(17 + row, 2.4)
    done = max(0, i - 1) / 4 if row < 4 else 1
    now, was = written(level, done, row), written(max(0, level - 1), 1, row - 1)
    for (x, y), ch in px.items():
        c = b.PAL[ch]
        if ch in PAPER:
            k = PAPER.index(ch)
            u = abs(x + .5 - b.CX) / b.WIDE + .34 * (rag(x, y) - .5) + .10 * (fine(x, y) - .5)
            if row == 5:                            # it runs out from above
                v = (y - (b.GY - b.HOVER - 15)) / 30 + .5 * (rag(x, 7) - .5)
                far = (.10, .42, .78, 1.3, 9, 9)[i]
                c = PAGES[0][k] if v < far - .10 else INK if v < far else PAGES[3][k]
                if v >= far and (x, y) in now:
                    c = HANDS[3][now[x, y]]
            else:
                far = 9 if row in (0, 4) else (.46, .92, 9, 9, 9, 9)[i]
                here = u < far
                c = PAGES[level if here else level - 1][k]
                if here and u > far - .13:
                    c = INK                         # where it runs it is wet
                elif here and u > far - .20:
                    c = WET
                elif (x, y) in (now if here else was):
                    c = HANDS[level if here else level - 1][(now if here else was)[x, y]]
                    if row == 4 and (y * 3 + abs(x - b.CX) // 3 - 2 * i) % 12 < 4 or row == 3 and i > 1 and now[x, y] == 0 and y > max((q for _, q in now), default=0) - 3:
                        c = (255, 255, 255)
        out[x, y] = c
    if row in (3, 4):                               # light runs along the edge of the black pages
        for (x, y), ch in px.items():
            if ch in PAPER and any(px.get((x + p, y + q), 'o') == 'o' for p, q in ((0, -1),)):
                out[x, y] = (146, 104, 224) if (x + 2 * i) % 9 < 6 else (206, 170, 252)
    drops = random.Random(5 + row)
    if row in (2, 3, 4):                            # drops of ink come off it, upwards
        for n in range(3 + 2 * (row > 2)):
            x, t = b.CX + drops.randint(-17, 17), (drops.random() + i / 6) % 1
            y = b.GY - round(b.HOVER + 15 + 18 * t)
            for u, v, c in ((0, 0, INK), (0, 1, INK), (-1, 0, WET), (-1, 1, WET)) if t < .7 else ((0, 0, WET),):
                if (x + u, y + v) not in out and 0 <= y + v:
                    out[x + u, y + v] = c
    if row == 5 and i < 5:                          # and here it goes down
        for n in range(9):
            x = b.CX + round(-19 + 38 * n / 8) + (n * 7 + i) % 3 - 1
            top, long = b.GY - round(b.HOVER - 13) + 1 + max(0, i - 2) * 6, (3, 7, 10, 8, 3)[i] - (n * 5) % 3
            for y in range(top, min(b.GY - 1, top + long)):
                out[x, y] = INK
                if y < top + long - 1:
                    out.setdefault((x - 1, y), WET)
    return paint((b.W, b.H), {(x - b.CX, b.GY - y): c for (x, y), c in out.items()}, (b.CX, b.GY))


# ---- what it says goes round him
CAPS = {'A': '.#. #.# ### #.# #.#', 'C': '.## #.. #.. #.. .##', 'D': '##. #.# #.# #.# ##.', 'E': '### #.. ##. #.. ###', 'H': '#.# #.# ### #.# #.#', 'I': '# # # # #', 'N': '#..# ##.# #.## #..# #..#',
        'O': '### #.# #.# #.# ###', 'S': '.## #.. .#. ..# ##.', 'T': '### .#. .#. .#. .#.', 'W': '#...# #...# #.#.# ##.## #...#', '.': '. . . . #'}
SAYS = 'I CAN END THIS NOW.'
ROUND = 80                                          # px: so long it is, and then it begins again;
STEPS = 16                                          # and so many drawings take it that far
PITCH, WIDE, LEAN = 23.0, (28, 26, 23), .36         # px: how much higher with each turn, and how far out; it is seen as flat as his shadow
GLOW = [((126, 104, 186), (74, 58, 120)), ((160, 132, 222), (90, 70, 146)), ((204, 178, 250), (108, 82, 172)), ((250, 244, 255), (130, 96, 208))]          # before him, behind him


def columns():
    got = []
    for word in SAYS.split():
        for ch in word:
            rows = CAPS[ch].split()
            got += [[len(rows) - 1 - j for j in range(len(rows)) if rows[j][x] == '#'] for x in range(len(rows[0]))] + [[]]
        got += [[]] * 4
    return got + [[]] * (ROUND - len(got))


def lines(row, i):
    """Two rows for each number: what goes behind him, and what goes before him. 16 of each; and in the last two rows 2 more, as it is drawn together up his sword."""
    level, front = divmod(row, 2)
    if i >= STEPS and level < 3:
        return paint((64, 124), {}, (32, 114))
    pull, lift = ((1, 0), (.62, 16), (.30, 34))[max(0, i - STEPS + 1)]
    text, px, length = columns(), {}, 0.0
    assert len(text) == ROUND, len(text)
    for turn in range(min(3, level + 1)):
        r, half = WIDE[turn] * pull, 0 if front else 1
        start = length + math.pi * WIDE[turn] * half
        length += TAU * WIDE[turn]
        if turn == 2 and half:                      # (the last one ends before him)
            continue
        n = math.ceil(r)
        for x in range(-n, n + 1):
            if abs(x) > r:
                continue
            a = math.acos(-x / r) if not half else TAU - math.acos(-x / r)
            s = start + WIDE[turn] * (a - math.pi * half)
            up = 6 + lift + PITCH * (turn + a / TAU) - r * LEAN * math.sin(a)
            for j in text[int(s - i * ROUND / STEPS) % ROUND]:
                px[x, round(up) + j] = GLOW[level][0 if front else 1]
    return paint((64, 124), px, (32, 114))


# ---- what lies on the floor
THE_END = 'THEND'


def end(row, i):
    """A letter of it, 15 px high: it is let into the ink; 0 it comes, 1 white, 2 it stands there, 3 it goes."""
    from .things import glyph
    face, long = glyph(THE_END[i], 15, 3.9)
    face |= {(x, y + 1) for x, y in face if (x, y + 2) in face}
    rag = noise(80 + i, 2.2)
    px = {}
    for x, y in face:
        if row == 0 and y < 6 + 4 * rag(x, 3) or row == 3 and rag(x, y) > .52:
            continue
        edge = (x + 1, y) not in face or (x, y - 1) not in face
        px[x - round(long / 2), y] = ((206, 170, 252), (255, 255, 255), (222, 215, 230) if edge else (246, 242, 252), (158, 150, 178) if edge else (196, 188, 208))[row]
    return paint((22, 22), px, (11, 18))
