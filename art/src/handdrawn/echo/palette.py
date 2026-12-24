"""The Echo's colours (docs/characters/villains-and-bosses.md, the shadow language: violet-black smoke, eyes like coals). Three blocks: the night it is made of, with the light of the
water along its upper edge; the grey stone of the Council's table; and one bright thing, the six signs on the chain round its neck. Its echoes are flat and have no line."""

PAL = {
    'o': (9, 7, 20),                                                                                                                                     # the line
    'a': (20, 15, 38), 'b': (33, 26, 60), 'c': (50, 41, 88), 'd': (72, 64, 122), 'e': (101, 102, 162), 'f': (142, 164, 208), 'g': (202, 228, 246),       # night, and moonlit water on it
    '1': (44, 52, 88), '2': (35, 42, 74),                                                                                                                # what it was a moment ago
    'D': (132, 38, 30), 'E': (236, 92, 36), 'F': (255, 164, 60), 'G': (255, 238, 178),                                                                   # its eyes
    'h': (34, 36, 52), 'i': (54, 58, 78), 'j': (80, 86, 108), 'k': (112, 120, 142), 'l': (152, 162, 180), 'm': (200, 210, 220),                           # the stone of the table
    'p': (58, 52, 84), 'q': (112, 112, 146), 'r': (182, 190, 214),                                                                                       # the chain
    's': (48, 112, 142), 't': (112, 212, 226), 'u': (226, 254, 250),                                                                                     # the signs
}

# a step darker: the soft line where one part lies on another
DARK = {'g': 'e', 'f': 'd', 'e': 'c', 'd': 'b', 'c': 'a', 'b': 'o', 'a': 'o', 'G': 'E', 'F': 'D', 'E': 'D', 'D': 'o', 'm': 'k', 'l': 'j', 'k': 'i', 'j': 'h', 'i': 'h', 'h': 'o',
        'r': 'p', 'q': 'p', 'p': 'o', 'u': 's', 't': 's', 's': 'p', '1': '2', '2': '2'}
