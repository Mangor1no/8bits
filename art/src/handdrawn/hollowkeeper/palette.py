"""The Hollow Keeper's colours: the Black Knight's (handdrawn/blackknight/palette.py), for he is the same man, and three things more. The Night, one tone, `n`: that is no paint but a window. Wherever
it stands, in the load on his back, in the hole in his breast, at the hem of his cloak, the game and the page show the same stars behind it, and those stay where they are when he moves (night.gdshader;
combat-hollow.js). What breaks has an edge of grey-violet light. And under the helm a face that has had no blood in it for fifty years, with the last of the chestnut in its hair."""
from handdrawn.blackknight.palette import DARK as _DARK
from handdrawn.blackknight.palette import PAL as _PAL

NIGHT = 12, 9, 28
PAL = {**_PAL,
       'n': NIGHT,                                                                                                                          # the Night
       'P': (30, 21, 62), 'Q': (56, 41, 106), 'R': (98, 78, 158),                                                                          # where it is broken off
       'S': (58, 48, 70), 'T': (86, 76, 98), 'U': (120, 110, 128), 'Y': (152, 142, 156), 'Z': (184, 175, 186),                              # his face
       '8': (38, 29, 38), '9': (64, 50, 56), '0': (92, 76, 80), '%': (132, 118, 122),                                                      # his hair and his beard, gone grey
       '@': (45, 39, 58), '#': (68, 61, 82), '$': (94, 86, 106), '&': (134, 124, 140),                                                      # the earth that his sword breaks up
       '!': (106, 62, 82),                                                                                                                  # under his eyes
       }
DARK = {**_DARK, '@': 'o', '#': '@', '$': '@', '&': '#', 'n': 'n', 'R': 'P', 'Q': 'P', 'P': 'o', 'Z': 'T', 'Y': 'T', 'U': 'S', 'T': 'S', 'S': 'o', '%': '9', '0': '8', '9': 'o', '8': 'o', '!': 'S'}
