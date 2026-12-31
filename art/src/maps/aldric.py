"""The statue of Aldric on the market place, drawn with the pen (docs/characters/main-cast.md, "Aldric - the statue"): bronze, about three times as tall as a man, chin up,
the lantern held out over the square, his cape in the wind, Kara's greatsword before him. One material in seven tones, warm where the light lies and green in the creases, where
the rain has stood for seventy years; only the glass of the lantern has another colour. Natural proportions: he is six and a half heads tall, not two as the townsfolk are."""
from PIL import Image

from lib import pen

W, H, CX, GY = 116, 122, 56, 116
PAL = {ord(k): tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for k, c in {
    'o': '#2b1b22', '1': '#46302d', '2': '#654431', '3': '#865b39', '4': '#a87845', '5': '#c99c60', '6': '#ead09a',   # the bronze
    'w': '#3f5f58', 'v': '#5e8a7a', 'V': '#86ae98',                                                                   # its verdigris
    'g': '#ffcf66', 'G': '#fff3c0', 'h': '#f0a83e'}.items()}                                                         # the lantern's glass
DARKER = {'6': '3', '5': '2', '4': '2', '3': '1', '2': '1', '1': 'o', 'v': 'w', 'V': 'v', 'w': '1'}

# from the side, his chin up: swept-back hair, a brow, a straight nose, a short beard that juts out
HEAD = ['......44443.....',
        '....455555443...',
        '...45533333443..',
        '..4532222222343.',
        '..53234444322342',
        '..56433333443232',
        '..56642222334232',
        '.356665433223231',
        '.222256543123231',
        '.451555454113221',
        '4564565464113221',
        '565355545311322.',
        '.323455443222 2.'.replace(' ', '2'),
        '.23323344322221.',
        '.21122233222211.',
        '354333322222111.',
        '24433322221111..',
        '.2332222111.....',
        '...22111........']
FIST = ['..555554.', '.56565653', '.56565653', '.43434342', '.35353532', '..333332.']
REST = ['.6666554.', '565656543', '454545432', '.3434332.']


def _s(text):
    return pen.curve(pen.points(text), True, 7)


def _l(text):
    return pen.curve(pen.points(text), False, 7)


def figure():
    cv = pen.Canvas(W, H, CX, GY)
    P = lambda name, **k: pen.Part(cv, name, **k)

    # ---- the cape: it hangs from both shoulders, and the wind takes it to the right
    cape = P('cape').fill(_s('-10,70 -12,60 -9,48 -4,30 2,14 8,5 14,9 21,2! 28,8 35,4! 42,11 51,13! 45,24 37,37 29,49 22,60 14,71'), '2')
    cape.tone(_s('14,71 22,60 29,49 37,37 45,24 51,13! 44,15 38,27 30,40 23,51 15,62'), '4')
    cape.tone(_s('20,61 27,50 35,38 43,25 47,17 40,27 32,39 24,52'), '5')
    cape.tone(_s('9,58 14,44 17,28 17,12 21,3 25,7 24,22 21,38 16,54'), '1')
    cape.tone(_s('22,46 28,32 32,18 35,6 39,9 38,20 32,34 26,46'), '3')
    for t, c in (('22,53 30,40 37,27 42,16', '6'), ('19,44 23,30 26,15', 'w'), ('20,44 24,30 27,13', 'v'), ('21,43 25,30 28,14', 'w'), ('33,30 37,20 39,12', 'v'), ('32,30 36,20 38,12', 'w'), ('28,36 32,24 35,11', '1'), ('13,46 16,32 17,18', 'w')):
        cape.line(_l(t), c)

    # ---- his legs: he stands on the right one (on our left), the other is set out
    far = P('left leg').fill(_s('1,46 10,46 13,34 13,24 14,14 14,6 21,2 21,0! 8,0! 8,8 6,18 5,28 2,36'), '3')
    far.tone(_s('8,46 12,46 14,34 14,24 15,14 15,4 12,4 11,16 10,26 9,36'), '2')
    far.tone(_s('5,23 13,23 13,19 5,18'), '4').line(_l('5,19 9,17 14,18'), '1').line(_l('4,40 6,28 8,20'), '5').line(_l('9,14 9,5 14,3'), '4').line(_l('12,14 12,6'), 'w')
    near = P('right leg').fill(_s('-10,46 0,46 -1,34 -3,22 -3,12 -3,3 -3,0! -16,0! -15,3 -10,6 -10,14 -11,24 -12,34'), '4')
    near.tone(_s('-5,46 0,46 -1,34 -3,22 -3,10 -3,0! -6,0 -6,12 -6,24 -5,36'), '2')
    near.tone(_s('-10,42 -12,34 -11,25 -9,25 -9,36 -7,44'), '5')
    near.tone(_s('-12,23 -2,23 -2,18 -12,18'), '5').line(_l('-12,18 -7,17 -2,18'), '1').line(_l('-10,14 -9,7 -14,3'), '5').line(_l('-5,14 -5,5'), '1').line(_l('-6,13 -6,7'), 'w')

    # ---- the Keeper's coat, open in front, its tails to the knee
    tails = P('coat').fill(_s('-9,50 -13,40 -17,27! -10,24 -5,27! -3,38 0,47 3,38 5,26! 12,23 19,28! 14,40 9,50'), '4')
    tails.tone(_s('-3,50 -3,40 -5,27! -8,25 -7,36 -6,50'), '2').tone(_s('9,50 14,40 19,28! 14,24 10,36 6,50'), '2').tone(_s('3,48 4,38 5,27 9,25 8,37 6,48'), '3')
    tails.tone(_s('-9,48 -13,38 -16,28 -13,26 -12,37 -8,48'), '5')
    for t, c in (('-3,45 -4,36 -6,27', '6'), ('3,45 4,36 6,26', '5'), ('-9,42 -11,28', '3'), ('-8,42 -10,30', 'v'), ('11,42 13,30', '1'), ('14,36 16,29', 'v'), ('-16,28 -10,25 -5,28', '3'), ('6,27 12,24 18,29', '1')):
        tails.line(_l(t), c)

    body = P('body').fill(_s('-9,47 -10,56 -13,65 -12,71 -4,74 5,74 12,71 13,64 10,55 9,47 0,46'), '4')
    body.tone(_s('-12,68 -11,60 -8,52 -5,52 -6,62 -5,72 -10,71'), '5')                      # the breast: the light lies on the lantern's side
    body.tone(_s('5,73 12,71 13,64 10,55 9,47 5,47 6,58 7,66'), '2').tone(_s('9,70 13,64 10,54 8,55 10,63'), '1')
    body.tone(_s('-3,72 3,72 4,60 2,50 -2,50 -2,60'), '3')                                  # the shirt between the lapels
    body.tone(_s('-3,71 -8,66 -5,58 -2,51 -2,60'), '6').tone(_s('3,71 8,66 6,58 2,51 3,60'), '4')
    for t, c in (('-2,70 -2,60 -2,50', '2'), ('3,70 3,60 2,50', '1'), ('0,66 0,52', '4'), ('-10,57 -7,55 -5,51', '3'), ('8,61 7,53', 'v')):
        body.line(_l(t), c)
    belt = P('belt').fill(_s('-10,51! 10,51! 10,46! -10,46!'), '2').tone(_s('-10,51! -3,51! -3,49! -10,49!'), '4').tone(_s('5,51! 10,51! 10,46! 5,46!'), '1')
    belt.stamp(['5665', '6115', '6115', '4554'], -2, 51)

    # ---- the greatsword, its point on the stone, and the arm that rests on it
    blade = P('sword').fill(_s('17,34! 25,34! 25,6 21,0! 17,6'), '4').tone(_s('17,34! 21,34! 21,0! 17,6'), '6').tone(_s('23,34! 25,34! 25,6 21,1 23,8'), '2').line(_l('21,33 21,3'), '3')
    guard = P('guard').fill(_s('11,37 14,38 21,37 28,38 31,37 30,33 21,34 12,33'), '5').tone(_s('11,35 21,35 31,35 30,33 21,33 12,33'), '2').line(_l('13,37 20,36'), '6')
    grip = P('grip').fill(_s('19,47! 23,47! 23,37! 19,37!'), '2').line(_l('19,45 22,44'), '4').line(_l('19,42 22,41'), '4').line(_l('19,39 22,38'), '4')
    upper = P('left arm').fill(_s('8,70 15,70 21,63 27,56 27,51 22,51 16,57 10,62'), '3')
    upper.tone(_s('10,64 16,58 21,52 26,51 27,53 21,58 14,64'), '1').line(_l('13,69 19,64 24,58'), '4').line(_l('18,59 22,60'), '1')
    fore = P('left forearm').fill(_s('27,57 28,52 25,48 21,46 18,48 19,52 22,55'), '4').tone(_s('27,56 28,52 25,48 22,47 24,51'), '2').tone(_s('19,51 22,54 24,55 21,50'), '5')
    hand = P('left hand').stamp(REST, 16, 51)
    plate = P('pauldron').fill(_s('6,72 10,75 16,73 19,67 18,62 14,62 9,65 6,68'), '4').tone(_s('7,72 10,75 15,73 16,70 10,71'), '6').tone(_s('11,64 18,66 18,62 14,62'), '2')
    plate.line(_l('8,68 12,68 18,65'), '2').line(_l('9,70 13,70 17,68'), '5')

    # ---- his collar and his head: chin up, his eyes on the light
    tail = P('hair').fill(_s('4,86 8,86 12,81 13,74 11,67! 8,69 7,75 5,80'), '3').line(_l('8,84 11,79 11,71'), '1').line(_l('6,83 9,78 9,71'), '4').line(_l('4,84 8,87'), '5')
    collar = P('collar').fill(_s('-8,72 -8,79 -3,81 4,81 9,79 9,72 4,70 0,68 -4,70'), '4').tone(_s('1,81 9,79 9,72 4,70 1,69'), '2').tone(_s('-4,81 3,81 2,74 0,70 -3,75'), '1').line(_l('-8,78 -5,73 0,69'), '6').line(_l('9,78 4,73 1,69'), '5')
    head = P('head').stamp(HEAD, -9, 98)

    # ---- the lantern, held out over the square
    sleeve = P('right arm').fill(_s('-3,73 -9,67 -15,70 -21,73 -26,79 -30,87 -29,91 -25,93 -20,87 -17,82 -11,79 -6,77'), '4')
    sleeve.tone(_s('-6,77 -11,79 -17,82 -20,87 -25,92 -28,91 -23,83 -18,78 -11,76'), '6').tone(_s('-4,71 -9,67 -15,70 -21,73 -26,79 -30,87 -28,88 -23,80 -18,75 -10,72 -5,73'), '2')
    for t, c in (('-10,78 -12,74 -11,70', '2'), ('-18,82 -20,78 -24,76', '2'), ('-20,86 -24,82', '3'), ('-14,80 -15,76', '3'), ('-13,71 -20,74 -24,79', 'v')):
        sleeve.line(_l(t), c)
    cuff = P('cuff').fill(_s('-25,85 -22,91 -25,96 -31,94 -32,88 -29,85'), '5').tone(_s('-25,85 -23,88 -31,91 -32,88 -29,85'), '3').line(_l('-23,92 -25,95 -30,93'), '6')
    fist = P('right hand').stamp(FIST, -39, 98)
    lamp = P('lantern').stamp(['....55....',
                               '...4..3...',
                               '...4..3...',
                               '....65....',
                               '...5643...',
                               '..564332..',
                               '.56444322.',
                               '4555443321',
                               '.4ggGggh2.',
                               '.4gGGggh2.',
                               '.4gGGghh2.',
                               '.4gGgghh2.',
                               '.4ggghhh2.',
                               '.4gghhhh2.',
                               '4555443321',
                               '.45443322.',
                               '..334322..',
                               '....32....'], -39, 92)
    parts = [cape, far, near, tails, body, belt, blade, guard, grip, upper, fore, hand, plate, tail, collar, head, lamp, sleeve, cuff, fist]
    for p in parts:
        p.tidy(6, 1) if p.name not in ('head', 'lantern', 'belt', 'right hand', 'left hand') else None
    return pen.flat(pen.compose(parts, DARKER, seal=6, shade='1'), {chr(k): v for k, v in PAL.items()})


if __name__ == '__main__':
    figure().save('aldric.png')
