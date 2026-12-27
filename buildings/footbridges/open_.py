"""`Open`: a plain deck between two painted steel girders, a railing of level bars, no roof, plain stairs, round concrete pillars with a cross head.

No free photo of such a bridge in Baku was found: the railing follows one beside the road at Koroglu, the rest is the usual build for a span of 15 to 25 m."""
from parts import *

HALF, LOW, RAIL = 1.4, -.62, 1.12
FLOORY = HALF - .16; PAINT, RAILS, CONCRETE = 'b9c2c0', 'dfe3e2', 'd6d3ca'
GIRDER = [(-.22, LOW), (0, LOW), (0, LOW + .05), (-.10, LOW + .07), (-.10, -.16), (0, -.14), (0, .08), (-.22, .08)]


def side(p, line, posts, ribs, caps=(False, False)):
    p.sweep('Steel', line, GIRDER, PAINT, caps)
    p.sweep('Steel', line, [(-.145, RAIL - .05), (-.065, RAIL - .05), (-.065, RAIL), (-.145, RAIL)], RAILS, caps)
    for z in (.24, .41, .58, .75, .92): p.sweep('Steel', line, [(-.117, z - .012), (-.093, z - .012), (-.093, z + .012), (-.117, z + .012)], RAILS, caps)
    for a in posts: p.post('Steel', line, a, .06, RAIL - .03, (-.13, -.08), .05, RAILS)
    for a in ribs:
        i = line.seg(a); o = lambda d, g: np.array(line.at(i, a, d)) + line.t[i]*g; n = np.array([*line.n[i], 0]); t = np.array([*line.t[i], 0]); z0, z1 = LOW + .04, -.13; A, B, C, D = o(-.008, -.008), o(-.008, .008), o(-.12, .008), o(-.12, -.008); f = lambda P, Q, m: p.quad('Steel', [(*P, z0), (*Q, z0), (*Q, z1), (*P, z1)], m, None, PAINT); f(A, B, n); f(B, C, t); f(D, A, -t)


def floors(p, A, B, floor=True):
    o = lambda d: A.inset(d) + B.inset(d)[::-1]
    if floor: p.plate('Floor', o(-.16), 0.)
    p.plate('White', o(-.16), -.20, False, CONCRETE)


def straight(p, x0, x1, posts, ribs, beams, caps=(False, False), floor=True):
    L = [Line([(x0, s*HALF), (x1, s*HALF)], s) for s in (-1, 1)]
    for l in L: side(p, l, [a - x0 for a in posts], [a - x0 for a in ribs], caps)
    floors(p, *L, floor)
    for x in beams: p.box('Steel', (x - .06, -HALF + .15, LOW + .12), (x + .06, HALF - .15, -.19), PAINT, skip='yYZ')


def column(p, x, y, foot=-14., r=.34, wide=1.25):
    """Round concrete pillar with a cross head under both girders."""
    p.box('White', (x - .36, y - wide, LOW - .42), (x + .36, y + wide, LOW + .02), CONCRETE, bevel=.03)
    with p.at(np.array([[1, 0, 0, x], [0, 1, 0, y], [0, 0, 1, 0], [0, 0, 0, 1.]])): p.lathe('White', [(r, foot), (r, LOW - .40)], 20, CONCRETE); p.lathe('White', [(r + .12, foot), (r + .12, -5.95), (r + .08, -5.9), (r - .02, -5.9)], 20, 'bcb9b0')
    return dict(middle=[x, y, (foot + LOW)/2], size=[.92, .92, LOW - foot])


POSTS = [.5, 1.5, 2.5, 3.5]
BOX = lambda x, L: dict(middle=[x, 0, .25], size=[L, 2.8, 1.75])


def deck(): p = Piece('OpenDeck', 'Four metres of open deck with a railing', limit=12000, seed=31); straight(p, 0, 4, POSTS, [1, 2, 3], [1, 3]); p.hit = [BOX(2, 4)]; return p
def middle(): p = Piece('OpenMiddle', 'Over the middle pillar, its cross beams closer', limit=20000, seed=32); straight(p, -4, 4, [x - 4 for x in (*POSTS, 4.5, 5.5, 6.5, 7.5)], [-3, -2, -1, -.3, .3, 1, 2, 3], [-3, -1, -.45, .45, 1, 3]); p.hit = [BOX(0, 8)]; return p
def pillar(): p = Piece('OpenPillar', 'Round concrete pillar with a cross head', limit=6000, seed=33); p.hit = [column(p, 0, 0)]; return p
def head_on(): p = Piece('OpenHeadOn', 'End of the bridge, the stairs go straight on', limit=15000, seed=34); straight(p, 0, 4, POSTS, [1, 2, 3], [1, 3]); p.hit = [column(p, 2, 0), BOX(2, 4)]; return p


def head(name, s):
    p = Piece(name, 'End of the bridge, the stairs go down to the ' + ('left' if s > 0 else 'right'), limit=20000, seed=35); q = HALF
    with p.at(np.diag([1., s, 1., 1.])):
        A, B = Line([(0, -q), (2 + q, -q), (2 + q, 2)], -1), Line([(0, q), (2 - q, q), (2 - q, 2)], 1); side(p, A, [.5, 1.5, 2.5, 3.4, 4.3, 5.2, 6.3], [1, 2, 4.4, 5.4, 6.4]); side(p, B, [.6], []); floors(p, A, B)
        p.box('Steel', (.29, -q + .15, LOW + .12), (.41, q - .15, -.19), PAINT, skip='yYZ'); h = column(p, 1.6, 0)
    p.hit = [h, dict(middle=[1.7, .3*s, .25], size=[3.4, 3.4, 1.75])]; return p


def flight():
    p = Piece('OpenFlight', 'Ten steps down, 3 m on and 1.5 m down', limit=15000, seed=36)
    with p.at(SHEAR): straight(p, 0, 3, [.5, 1.5, 2.5], [], [], floor=False)
    stairs(p, FLOORY); p.hit = [dict(middle=[x + .5, 0, -.5*(x + .5) + .25], size=[1, 2.8, 2.1]) for x in (0, 1, 2)]; return p


def rest(): p = Piece('OpenRest', 'Landing between two flights, on its own pillar', limit=8000, seed=37); straight(p, 0, 1.5, [.5, 1.], [], []); p.hit = [column(p, .75, 0, r=.24), BOX(.75, 1.5)]; return p


def foot():
    p = Piece('OpenFoot', 'Way in at the ground, open at the far end', limit=12000, seed=38); L, q = 2.3, HALF; straight(p, 0, L, [.5, 1.4, L - .06], [], [], caps=(False, True), floor=False); p.plate('Floor', [(0, -FLOORY), (L + .034, -FLOORY), (L + .034, FLOORY), (0, FLOORY)], 0.)
    for i in (1, 2): p.box('Floor', (L - .1*i, -q + .14 - .02*i, -2.5 + .02*i), (L + .04 + .32*i, q - .14 + .02*i, -.16*i), 'e6e3da', bevel=.012)
    for s in (-1, 1): y0, y1 = sorted((s*(q - .24), s*(q + .025))); p.box('Floor', (.002, y0, -2.5), (L + .04, y1, .11), 'd2cfc6', bevel=.012)
    p.quad('Floor', [(L + .034, -FLOORY, -.3), (L + .034, FLOORY, -.3), (L + .034, FLOORY, 0), (L + .034, -FLOORY, 0)], (1, 0, 0), None, 'dcd9d0'); p.quad('Floor', [(.004, -FLOORY, -2.5), (.004, FLOORY, -2.5), (.004, FLOORY, -.15), (.004, -FLOORY, -.15)], (-1, 0, 0), None, 'dcd9d0')
    p.hit = [dict(middle=[L/2, s*(q - .1), -.65], size=[L, .3, 3.6]) for s in (-1, 1)]; return p


PIECES = [deck, middle, pillar, lambda: head('OpenHeadLeft', 1), lambda: head('OpenHeadRight', -1), head_on, flight, rest, foot]
