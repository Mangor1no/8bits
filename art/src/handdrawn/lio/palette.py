"""Lio's colours (docs/characters/main-cast.md, a little warmer): one letter for each tone of each material, dark to light, so that a rank is another table of the same letters (outfits.py)."""


def h(*codes):
    return [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in codes]


def ramp(letters, *codes):
    return dict(zip(letters, h(*codes)))


PAL = {
    'o': (42, 27, 46),                                                                         # the line
    **ramp('abcde', '#7A4A22', '#B07A2C', '#DCA436', '#F6C84E', '#FFE492'),                    # the tunic: mustard
    **ramp('fgh', '#96601E', '#E0A83C', '#FFE07A'),                                            # gold: a hem, a buckle
    **ramp('ijklm', '#87464A', '#C47A62', '#EFA684', '#FFCFAE', '#FFE4CC'),                                # his skin
    **ramp('npqrs', '#3C2119', '#5C3423', '#875231', '#B07846', '#D8A468'),                    # his hair
    **ramp('tuvwx', '#5E1828', '#96242E', '#C93A38', '#EA5E4C', '#FF9072'),                    # Elise's scarf
    **ramp('yzAB', '#3A2322', '#643E2C', '#92603A', '#C08C56'),                                # his boots
    **ramp('CDEF', '#442A26', '#704832', '#9C6C42', '#CC9C62'),                                # leather: the belt, the satchel
    **ramp('7890', '#2C4632', '#43683E', '#5F8E4C', '#86B662'),                                # his trousers: moss
    **ramp('GHIJK', '#1C2244', '#2A3468', '#3E4E92', '#5C74BC', '#86A2DE'),                    # the capelet: navy
    'L': (30, 26, 58),                                                                         # and what is under its hood
    **ramp('56', '#CC4C44', '#F6E6CC'),                                                        # his socks, striped
    **ramp('123', '#3C3448', '#685E78', '#A29CB4'),                                            # the lantern's iron
    **ramp('MN', '#FFB43C', '#FFF4C0'),                                                        # and its light
    'R': (255, 255, 255), 'S': (110, 196, 250), 'T': (46, 108, 200), 'U': (30, 40, 84),        # his eyes
    'Q': (252, 230, 224), 'P': (66, 36, 34), 'V': (250, 160, 138), 'W': (150, 54, 60), 'X': (92, 28, 44), 'Y': (244, 150, 140), 'Z': (218, 96, 96),        # the white of an eye seen from the side, lashes, blush, his mouth, her lips
    # what he holds
    **ramp('()[]{', '#3A4058', '#6C7894', '#A8B8D0', '#DCE8F6', '#FFFFFF'),                    # steel
    **ramp('<>^', '#7E4A1C', '#D89A34', '#FFDC72'),                                            # brass
    **ramp('-=+', '#4A2A22', '#7C4A30', '#AE7848'),                                            # a grip; wood
    **ramp('!@#$%', '#25386A', '#3A5A9C', '#5F88CC', '#92BCEC', '#C8E4FF'),                    # the shield's field
    **ramp('àáâã', '#6E5A5E', '#B8A088', '#E8DAB8', '#FFFBE8'),                                # a fang
    **ramp('äåæ', '#5A3424', '#9C6638', '#DCA866'),                                            # bows: hazel,
    **ramp('èéê', '#46202A', '#8A3A3A', '#D07452'),                                            # yew,
    **ramp('ìíî', '#66503C', '#B09468', '#F2E2B6'),                                            # and ash;
    'ð': (255, 250, 236), **ramp('ñò', '#5A3226', '#9A6038'), **ramp('óôõ', '#9A2430', '#EE5646', '#FFF4E4'),        # the string; an arrow's shaft, and its feathers
    **ramp('çëï', '#33205C', '#6A40B0', '#A87CEC'), **ramp('öø', '#1C5458', '#3CB0A2'),        # staves: violet wood, and a grip wound with teal;
    **ramp('ùúûü', '#5A1026', '#B2203C', '#F2546C', '#FFD6DA'),                                # a ruby,
    **ramp('¢£¤¥', '#2C4A9C', '#5AA0E8', '#A8E4FF', '#FFFFFF'),                                # an orb,
    **ramp('¦§©', '#23502E', '#4C9A3C', '#9CD85C'),                                            # leaves,
    **ramp('ª«®»', '#4A1E9A', '#9A54F0', '#DCB8FF', '#FFFFFF'),                                # and any of them while there is lightning in it
    **ramp('¡¬¯¨', '#2E3040', '#565B70', '#8C93A8', '#C9D2E0'),                                # crossbows: iron, darker than a blade,
    **ramp('°±²³', '#8E1E14', '#EE5A22', '#FFB648', '#FFF6D2'),                                # and a bolt that glows
    # what only some ranks wear (outfits.py)
    **ramp('ÀÁÂÃ', '#8E96B8', '#C8D0E4', '#F2F5FB', '#FFFFFF'),                                # fur, or white cloth
    **ramp('ÈÉÊË', '#2E3244', '#5A6478', '#9AA6BA', '#E8F0F6'),                                # iron
    **ramp('ÌÍÎÏ', '#442A26', '#704832', '#9C6C42', '#FFE07A'),                                # a sash, and its clasp
    **ramp('ÒÓÔÕÖØ', *['#FFD45A'] * 6),                                                        # trim: one colour of each Beacon
    'Ù': (68, 42, 38),                                                                         # a seam, or a crack
}

# a step darker: the soft line where one part lies on another
DARK = {'¨': '¯', '¯': '¬', '¬': '¡', '¡': 'o', '³': '²', '²': '±', '±': '°', '°': 'o', 'ï': 'ë', 'ë': 'ç', 'ç': 'o', 'ø': 'ö', 'ö': 'o', 'ü': 'û', 'û': 'ú', 'ú': 'ù', 'ù': 'o', '¥': '¤', '¤': '£', '£': '¢', '¢': 'o', '©': '§', '§': '¦', '¦': 'o', '»': '®', '®': '«', '«': 'ª', 'ª': 'o',
        'e': 'c', 'd': 'b', 'c': 'a', 'b': 'a', 'a': 'o', 'h': 'f', 'g': 'f', 'f': 'a', 'm': 'k', 'l': 'j', 'k': 'j', 'j': 'i', 'i': 'o', 's': 'q', 'r': 'p', 'q': 'n', 'p': 'n', 'n': 'o', 'x': 'v', 'w': 'u', 'v': 't', 'u': 't', 't': 'o',
        'B': 'z', 'A': 'z', 'z': 'y', 'y': 'o', 'F': 'D', 'E': 'C', 'D': 'C', 'C': 'o', '0': '8', '9': '7', '8': '7', '7': 'o', 'K': 'I', 'J': 'H', 'I': 'G', 'H': 'G', 'G': 'o', 'L': 'o', '5': 'u', '6': 'j', '3': '1', '2': '1', '1': 'o',
        'M': 'f', 'N': 'M', 'R': 'T', 'S': 'T', 'T': 'U', 'U': 'o', 'Q': 'S', 'P': 'o', 'V': 'j', 'W': 'X', 'X': 'o', 'Y': 'W', '{': '[', ']': ')', '[': ')', ')': '(', '(': 'o', '^': '<', '>': '<', '<': 'o', '+': '=', '=': '-', '-': 'o',
        '%': '#', '$': '@', '#': '!', '@': '!', '!': 'o', 'Ã': 'Á', 'Â': 'À', 'Á': 'À', 'À': 'o', 'Ë': 'É', 'Ê': 'È', 'É': 'È', 'È': 'o', 'Ï': 'Í', 'Î': 'Ì', 'Í': 'Ì', 'Ì': 'o', **dict.fromkeys('ÒÓÔÕÖØ', 'f'), 'Ù': 'o', 'æ': 'å', 'å': 'ä', 'ä': 'o', 'ê': 'é', 'é': 'è', 'è': 'o', 'î': 'í', 'í': 'ì', 'ì': 'o', 'õ': 'ô', 'ô': 'ó', 'ó': 'o', 'ã': 'á', 'â': 'à', 'á': 'à', 'à': 'o'}
# his far side: a tone darker
FAR = dict(zip('edcbxwvuKJIHmlkBAzFED0986srqpÃÂÁËÊÉÎÍ', 'dcbawvutJIHGlkjAzyEDC9875rqpnÂÁÀÊÉÈÍÌ'))
