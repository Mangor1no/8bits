"""The Hollow Keeper's colours in the last chapter: the Black Knight's plate and his cloth, and the face of Chapter 21 (handdrawn/hollowkeeper/palette.py); but his hair has gone white as frost. Behind
his head stands a black sun: `n` is the black of it, and its rim the only white-hot light there is. Where his armour breaks open, one sees the Keeper's burgundy; and in the last third the light in him
is violet now, gold now (GOLD: the same drawing with the other light)."""
from handdrawn.hollowkeeper.palette import DARK as _DARK
from handdrawn.hollowkeeper.palette import PAL as _PAL

PAL = {**_PAL,
       'n': (7, 5, 14), 'C': (112, 78, 204), 'K': (190, 160, 250),                                                                         # the black sun, and what streams from it
       '8': (66, 74, 116), '9': (124, 138, 184), '0': (190, 204, 232), '%': (246, 250, 255),                                               # his hair and his beard
       'A': (36, 24, 44), 'S': (84, 66, 94), 'T': (128, 108, 126), 'U': (168, 150, 158), 'Y': (202, 186, 186), 'Z': (228, 216, 212),        # the line of his eyes and mouth; his face
       '!': (126, 72, 98),                                                                                                                  # under his eyes
       '(': (128, 48, 58), ')': (160, 74, 70),                                                                                              # the burgundy where light falls on it
       '+': (255, 244, 206), '*': (255, 196, 92), '=': (206, 118, 50), '-': (122, 62, 48), '_': (58, 34, 44),                              # the light in him when it is gold
       }
DARK = {**_DARK, 'K': 'C', 'C': 'p', 'n': 'n', '(': '6', ')': '7', '+': '*', '*': '=', '=': '-', '-': '_', '_': 'o', 'A': 'o', 'S': 'A', '8': 'O', '9': '8', '0': '9', '%': '9'}
GOLD = {'t': '+', 's': '*', 'r': '=', 'q': '-', 'p': '_', 'm': '+', 'l': '*', 'W': '*', 'V': '=', 'X': '+'}
