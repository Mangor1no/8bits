"""The shadow folk's colours: one letter for each tone of each material, dark to light. Smoke is the same for all of them; each has one thing on it that keeps its own colours: what it was."""


def ramp(letters, *codes):
    return {ch: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for ch, c in zip(letters, codes)}


PAL = {
    'o': (22, 14, 34),                                                                         # the line
    'v': (12, 8, 20),                                                                          # the dark under a hat
    **ramp('abcdef', '#1D152C', '#2F2347', '#483667', '#664F8C', '#8B74B4', '#B9A6DE'),       # smoke
    **ramp('ghij', '#A33B1E', '#FF8A3D', '#FFC76C', '#FFF4CF'),                                # embers: their eyes
    **ramp('klmnp', '#292C43', '#464D70', '#6E7AA2', '#A5B3D1', '#E6EEFA'),                    # iron
    **ramp('qrstu', '#3C1127', '#701C34', '#A32E3E', '#D5524B', '#F59676'),                    # wine red
    **ramp('wxyz', '#38222A', '#643F31', '#956341', '#C8955E'),                                # wood, leather
    **ramp('BCDE', '#6B3D20', '#B2782C', '#EAB746', '#FFEA9E'),                                # brass
    **ramp('FGHI', '#4D4359', '#85798D', '#BFB3B5', '#F1E8DA'),                                # linen, bone
    **ramp('JKLMNO', '#19141E', '#262137', '#393252', '#584F7A', '#8A7AA8', '#CEC0EC'),       # night plate, and what the Book has touched
    **ramp('PQR', '#5638A0', '#8A68E0', '#D6B8FF'),                                            # its light
    **ramp('STUV', '#5A6EA0', '#8AAAD6', '#BEDAEE', '#F6FAFF'),                                # frost, snow
    **ramp('WXYZ', '#271B32', '#3F2C4C', '#5F476E', '#8C6E98'),                                # plum cloth
    **ramp('1234', '#1E2F30', '#2F5240', '#578048', '#9DB45A'),                                # leaves
    **ramp('5678', '#5A2F2A', '#9A5A32', '#D29146', '#F4CB7C'),                                # ochre cloth, sand
}

# a step darker: the line where one part lies on another
DARK = {**{b: a for r in ('oabcdef', 'oghij', 'oklmnp', 'oqrstu', 'owxyz', 'oBCDE', 'oFGHI', 'oJKLMNO', 'oPQR', 'oSTUV', 'oWXYZ', 'o1234', 'o5678') for a, b in zip(r, r[1:])}, 'v': 'o', 'o': 'o', 'c': 'a', 'd': 'b', 'e': 'c', 'f': 'd', 'n': 'l', 'p': 'm', 'm': 'k', 't': 'r', 'u': 's', 's': 'q', 'z': 'x', 'y': 'w', 'E': 'C', 'D': 'B',
        'I': 'G', 'H': 'F', 'O': 'M', 'N': 'L', 'M': 'K', 'V': 'T', 'U': 'S', 'Z': 'X', 'Y': 'W', '4': '2', '3': '1', '8': '6', '7': '5', 'h': 'g', 'i': 'g', 'j': 'h'}
# its far side: a tone darker
FAR = {b: a for r in ('abcdef', 'klmnp', 'qrstu', 'wxyz', 'BCDE', 'FGHI', 'JKLMNO', 'PQR', 'STUV', 'WXYZ', '1234', '5678') for a, b in zip(r, r[1:])}
