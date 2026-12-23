"""Her head in each view: the hood of brambles by the pen, the face pixel by pixel. One who has wept for a long time, her eyes half
shut over the last of the light. The rows of a face: its brow, then the eyes, the cheeks, the mouth."""
import math

from lib.pen import Part, lick

from .drawing import outline
from .skeleton import near


def whole(half):
    """A face drawn as its left half and the middle column."""
    return [r + r[-2::-1] for r in half]


SHUT, WAIL = 'shut', 'wail'
FACES = {
    'down': dict(
        at=(-10, 12),
        brow=whole(['.......gggg', '.....gghhhh', '....ghhiiij', '...ghhiiijj', '..gghiiiijj', '..ghhiiiiij', '..ghhiiikij',
                    '.gghhikkihj', '.gghkkhhgij', '.ggkhhggghi']),
        eyes={'rest': whole(['.gghggkkkgi', '..gfkkttwkh', '..fkttuukgh', '..ghkkkkghi']),
              'wide': whole(['.gghkkkkkgi', '..gkttuuukh', '..fktuwwukh', '..ghkkkkkhi']),
              'shut': whole(['.gghggghhgi', '..gghhhhhkh', '..fkghhhkgh', '..ghkkkkghi'])},
        cheek=whole(['..gghtfgghi', '..gghtghhii', '...ghthhhgi', '...gghtfhhh']),
        mouth={SHUT: whole(['...fghthggh', '....fguhhkk', '....fgghkhh', '.....fghhgg', '.....ffghhh', '......ffggh', '........fff']),
               WAIL: whole(['...fghthgkk', '....fguhkmm', '....fgghkmm', '....ffghkmm', '.....fghhkm', '......ffghk', '........ffg'])}),
    'down-side': dict(
        at=(-7, 12),
        brow=['......gggggg.......', '....gghhhhhhg......', '...ghhhiiijihg.....', '..ghhiiiijjjihg....', '.gghiiiijjjjiihg...',
              '.ghhiiiiijjjiihg...', '.ghhiiiiikijkihg...', 'gghhiikkkhjihkhgg..', 'gghkkkhhggjigkhhg..', 'gkkhhhggghiihgkgg..'],
        eyes={'rest': ['gghhgkkkkghighkkg..', '.gfkkkttwkhikttwk..', '.fkttuuukghhkuukg..', '.ghkkkkkghhihkkgg..'],
              'wide': ['gghkkkkkkghikkkkg..', '.gkttuuuukhikuuuk..', '.fktuwwuukhhkwwuk..', '.ghkkkkkkhhikkkkg..'],
              'shut': ['gghhggghhghighhhg..', '.gghhhhhhkhikhhkg..', '.fkghhhhkghhhkkgg..', '.ghkkkkkghhihhggg..']},
        cheek=['.gghhtfgghhjigtg...', '.gghhtghhhhjihtg...', '..ghhthhhhgiihtg...', '..gghhtfhhhgghtg...'],
        mouth={SHUT: ['...fghhthhhgghg....', '...fgghuhhkkkhg....', '....fgghhkhhhkg....', '.....fgghhgghhg....', '......fgghhhhg.....',
                      '.......ffgghg......', '.........fff.......'],
               WAIL: ['...fghhthhkkkhg....', '...fgghuhkmmmkg....', '....fgghhkmmmkg....', '.....fgghkmmmkg....', '......fgghkmkg.....',
                      '.......ffghkg......', '.........ffg.......']}),
    'side': dict(
        at=(-1, 12),
        brow=['....ggggg......', '...ghhhhhg.....', '..ghhiiijhg....', '..ghiiijjihg...', '.ghhiiijjjhg...', '.ghiiiiijjig...',
              '.ghiiiiikkjg...', '.ghiiikkhhig...', '.ghikkhhgghg...', '.gkkhhgghhhg...'],
        eyes={'rest': ['.ghhgkkkkhhhg..', '.ghkkttwkhhihg.', '.ghkttuukhgijhg', '.gghkkkkghhijhg'],
              'wide': ['.ghhkkkkkhhhg..', '.ghkttuuukhihg.', '.ghktuwwukgijhg', '.gghkkkkkhhijhg'],
              'shut': ['.ghhgghhghhhg..', '.gghhhhhkhhihg.', '.ghkghhkghgijhg', '.gghkkkkghhijhg']},
        cheek=['..ghhtfghhgghg.', '..ghhtghhhggg..', '..gghthhhhhg...', '...ghhthhhkkg..'],
        mouth={SHUT: ['...ghhthhkkhg..', '...gghuhkhhhg..', '....gghhhhhg...', '....fgghhhhhg..', '.....fgghhhg...', '......ffggg....'],
               WAIL: ['...ghhthkmmkg..', '...gghuhkmmkg..', '....gghhkmkg...', '....fgghhkhhg..', '.....fgghhhg...', '......ffggg....']}),
}
# the hood round it: its outline; its strands of light; the thorns on its rim (x, z, their way, length, width, curl)
RIM = [(0, 17, 90, 9, 6, 0), (6.4, 16.4, 66, 8, 5.6, -10), (-6.4, 16.4, 114, 8, 5.6, 10), (12.4, 12.6, 40, 7.6, 5.2, -10), (-12.4, 12.6, 140, 7.6, 5.2, 10)]
HOODS = {
    'down': ('''0,18.6 7,17.8 13,14.4 17,7 17.6,-1 16.4,-9 17,-17 15,-24! 12,-19 10.6,-12 11,-3 10,5 6.4,10.4 0,12 -6.4,10.4 -10,5 -11,-3
 -10.6,-12 -12,-19 -15,-24! -17,-17 -16.4,-9 -17.6,-1 -17,7 -13,14.4 -7,17.8''',
             [('3', '-1,15 1,15 5,14.4 10,11 14,5 16.6,-1! 15.8,6 12.4,13 7,16.4 1,17.6 -1,17.6 -7,16.4 -12.4,13 -15.8,6 -16.6,-1! -14,5 -10,11 -5,14.4'),
              ('4', '2,17 7,15.6 11.4,12.4 14,7.6! 10,12 5.4,14.8 2,15.4'), ('4', '-2,17 -7,15.6 -11.4,12.4 -14,7.6! -10,12 -5.4,14.8 -2,15.4'),
              ('3', '12.4,1 14.8,-4 15,-11 16,-19! 13.6,-15 12.6,-9 11.8,-3'), ('3', '-12.4,1 -14.8,-4 -15,-11 -16,-19! -13.6,-15 -12.6,-9 -11.8,-3'),
              ('4', '13,-1 14.2,-6 14.4,-11! 13,-7'), ('4', '-13,-1 -14.2,-6 -14.4,-11! -13,-7')], RIM),
    'down-side': ('''-1,18.6 7,17.4 13,13 15.6,6 15.6,-2 14.4,-10 14,-19! 10,-14 2,-13 -5,-14 -7.4,-20 -10,-25! -13,-18 -16,-9 -17.4,1 -15.6,9 -10,15.4''',
                  [('3', '-1,17.4 6,16 11.6,12 14.4,5.4! 9.4,11 4,14 -2,14.6 -8,12.6 -11.6,7 -13,0 -12.6,-9! -15.4,-3 -16,3 -14,9 -9,14.6'),
                   ('4', '1,16.6 6,15 10.4,11.6! 5.4,13.4 0,15.2 -5,14.6 -9,12.4! -6,15.6'), ('4', '-14.6,4 -13.6,-1 -13.8,-7! -15.2,-2')],
                  [(3, 17.6, 84, 9, 6, 0), (9, 15.4, 58, 7.6, 5.4, -10), (-4, 17.4, 106, 8, 5.6, 10), (-10.4, 14.4, 132, 7.6, 5.4, 10), (13.8, 10, 30, 6.6, 4.8, -10)]),
    'side': ('''-1,18.4 6,17 11,13 13,7 12,-3 9,-12 4,-14 -3,-15 -7,-22! -11,-16 -14.4,-8 -16,1 -14.4,9 -9,15.6''',
             [('3', '0,17.2 5.6,15.6 10,11.6! 4.4,13.4 -1,13.6 -5,9 -6.6,2 -6,-9! -9,-2 -9,5 -6,12'),
              ('3', '-6,15.4 -11,10 -13.4,2 -12.4,-9! -10.6,-1 -9.4,6'), ('4', '1,16.4 5,15 8,12.8! 3.6,14 0,14.8'), ('4', '-9.4,11 -12,5 -12.6,-3! -10.6,2')],
             [(5.6, 16.4, 70, 8.4, 5.8, -8), (10.6, 12.6, 40, 7, 5, -10), (-1, 17.6, 98, 8.6, 5.8, 8), (-7.6, 15.6, 126, 7.6, 5.4, 10)]),
    'up-side': ('''1,18.6 8,16.8 13,12 15,5 14.6,-4 13,-12! 10,-10 8,-17! 4,-13 0,-19! -4,-13 -8,-18! -10.6,-11 -14,-13! -15,-5 -16,0 -14.6,9 -8,16''',
                [('1', '4,14 7,6 8,-3 7.4,-14! 5.4,-5 4,5'), ('1', '-3,14 -4,4 -4.4,-6 -4,-16! -6.6,-6 -6.4,5'), ('1', '-9,11 -12,2 -11,-12! -13,-4 -13.4,3'),
                 ('3', '2,17 9,15 13.4,8 13.6,-1 12.4,-11! 11.4,-2 9.8,6 6,12'), ('3', '0,17 3,9 4.4,-1 1,-17! 1,-6 -.6,4 -2.6,12'),
                 ('3', '-3,16.6 -8,11 -9.8,2 -8.6,-16! -7,-5 -6,5 -3.6,12'), ('4', '4,15.6 9.6,12.4 11.8,5! 8,10.4 4.4,13.4'),
                 ('4', '.6,14 2.8,5 2.4,-5! .8,2 -.8,9'), ('4', '-4.6,13 -8,6 -8.2,-4! -6.4,3 -4.4,9')],
                [(3, 17.4, 80, 7.6, 5.4, 0), (10, 14.4, 52, 7, 5, -10), (-5, 17, 108, 7.6, 5.4, 10), (-11.4, 12.4, 138, 7, 5, 10)]),
    'up': ('''0,18.6 7,17.2 13,12.6 16,5 15.6,-4 14,-13! 11,-11 9,-18! 5.4,-14 2,-20! -2,-14 -6,-19! -9,-12 -13,-15! -15.6,-4 -16,5 -13,12.6 -7,17.2''',
           [('1', '4,14 7.6,5 8,-5 8.4,-15! 5.6,-6 4.4,4'), ('1', '-3.4,14 -7,5 -8,-4 -7,-16! -5.2,-6 -4,4'), ('1', '10,11 13,3 12.6,-10! 11.4,-2 10.4,4'),
            ('3', '1,17.4 8,15.4 13,9 14.4,0 13,-11! 11.6,-2 9.6,6 5,12'), ('3', '-1,17.4 -8,15.4 -13,9 -14.4,0 -12.6,-13! -11,-3 -9.4,6 -5,12'),
            ('3', '0,16 3.4,7 3.6,-4 2,-18! -.6,-8 -2.6,2 -2,11'), ('4', '3,15.8 8.6,12.6 11.6,5.6! 7.4,10.4 3.4,13.4'),
            ('4', '-3,15.8 -8.6,12.6 -11.6,5.6! -7.4,10.4 -3.4,13.4'), ('4', '.4,13 2,5 1.6,-7! -.4,1 -1,8')],
           [(0, 17, 90, 8, 5.6, 0), (6.6, 16, 66, 7.4, 5.2, -10), (-6.6, 16, 114, 7.4, 5.2, 10), (12.4, 12, 40, 7, 5, -10), (-12.4, 12, 140, 7, 5, 10)]),
}


def head(cv, name, v, pose):
    """-> [the hood, the face], the face only where there is one to see."""
    x, u = v.at(*pose.head())
    x, u = near(x), near(u)
    line, strands, rim = HOODS[name]
    move = {None: lambda a, b: (a + x, b + u)}
    hood = Part(cv, 'hood', edge='O')
    for a, b, way, long, wide, curl in rim:
        hood.fill(lick(a + x, b + u - 2, way, long + 2, wide, curl), '3')
        hood.tone(lick(a + x + (.8 if a <= 0 else -.8), b + u, way, long, wide * .4, curl), '5')
    if name in ('down', 'down-side'):                   # the dark in it, round her face
        hood.fill([(x + 13 * math.cos(math.radians(a)), u + 13 * math.sin(math.radians(a))) for a in range(0, 360, 20)], '1')
    hood.fill(outline(line, move=move), '2')
    for ch, t in strands:
        hood.tone(outline(t, move=move), ch)
    hood.tidy()
    if name not in FACES:
        return [hood]
    u -= near(max(-2, min(4, .16 * (pose.nod - 7))))    # bowed, more of the hood shows over her face; thrown back, less
    d, face = FACES[name], Part(cv, 'face')
    face.stamp(d['brow'] + d['eyes'][pose.eye] + d['cheek'] + d['mouth'][WAIL if pose.gape > .5 else SHUT], x + d['at'][0], u + d['at'][1])
    return [hood, face]
