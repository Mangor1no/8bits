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
}

# a step darker: the line where one part lies on another
DARK = {**{b: a for r in ('oabcdef', 'oghij', 'oklmnp', 'oqrstu', 'owxyz', 'oBCDE', 'oFGHI') for a, b in zip(r, r[1:])}, 'v': 'o', 'o': 'o', 'c': 'a', 'd': 'b', 'e': 'c', 'f': 'd', 'n': 'l', 'p': 'm', 'm': 'k', 't': 'r', 'u': 's', 's': 'q', 'z': 'x', 'y': 'w', 'E': 'C', 'D': 'B',
        'I': 'G', 'H': 'F', 'h': 'g', 'i': 'g', 'j': 'h'}
# its far side: a tone darker
FAR = {b: a for r in ('abcdef', 'klmnp', 'qrstu', 'wxyz', 'BCDE', 'FGHI') for a, b in zip(r, r[1:])}
