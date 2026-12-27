"""The inside of both cars: walls, posts with their light strips, the slanting band with the line map over each door, ceiling, seats, poles, the way through to the next car, and the cab.

b is the height above the rail, u the distance from the wall inside."""
import numpy as np
from math import cos, sin, pi, tau
import signs
from skin import Skin, rect, ring, offset, curve, flat, drawn, strip
from sizes import *
from shell import IN, barrel, Nose

WALL = 1.243                                   # the wall inside, at seat height
WHITE_, PANEL, GLOSS, FRAME = 'e4e2dc', 'd3d7da', 'aeb4bb', '1b1c1e'
BLUE, SEAT, STEEL_ = '0f6ed2', '0b4cc4', 'c9c7c2'
CEIL, SOFFIT = 3.335, 3.10
POST = (.69, .845, .965)                       # from and to along the car, how far it comes into the room (y of its face)
ROW, SEAT_W, POLE, STEP = 1.47, .49, .62, 1.55         # half a row of seats, one seat, the poles: how far from the middle, one every 1.55 m
CHEEK = 8.80                                   # the end wall
COVE = [(1.212, SOFFIT + .012), (1.206, SOFFIT), (1.052, SOFFIT), (1.034, SOFFIT + .006), (1.024, SOFFIT + .022), (.895, 3.302), (.872, 3.318)]


def inner(sign): return drawn(PROFILE, sign), (lambda x: -sign*x)


def wall(p, sign, x0, x1, holes=(), head=False, chair=False):
    """The wall between two doorways (or a doorway and the end). holes: the middles of its windows."""
    f, A = inner(sign); a0, a1 = sorted((A(x0), A(x1))); s = Skin(rect(a0, FLOOR, a1, SOFFIT + .012), f, 'Plastic', PANEL, IN, flip=True); s.lines(b=KINKS)
    for x in holes:
        c = A(x); w, lo, hi = WIN; s.put(rect(c - w - .045, lo - .045, c + w + .045, hi + .035, .085), 'Plastic', WHITE_, IN + .012, soft=.012, low=IN); s.put(rect(c - w - .005, lo - .005, c + w + .005, hi + .005, .065), 'Dark', FRAME, IN + .020, soft=.006, low=IN + .012); z = hi - .30
        s.put(rect(c - w + .032, lo + .032, c + w - .032, z - .0215, (.055, 0, 0, .055)), None, tube=IN); s.put(rect(c - w + .032, z + .0215, c + w - .032, hi - .032, (0, .055, .055, 0)), None, tube=IN)
        for i in (-1, 1): s.put(rect(c + i*.40 - .035, hi - .029, c + i*.40 + .035, hi - .006, .006, 2), 'Dark', '0c0c0d', IN + .034)
        for i, art in ((-1, 'rules' if sign > 0 else 'map'), (1, None)):
            m = c + i*1.115; q = rect(m - .305, 2.135, m + .305, 3.005, .01, 2)
            if chair and i*-sign > 0: continue
            if art: s.put(q, 'Steel', 'b4b8bb', IN + .008, soft=.003, low=IN); s.put(rect(m - .293, 2.147, m + .293, 2.993), 'Signs', 'ffffff', IN + .0085, uv=signs.AT[art])
            else: s.put(q, 'Plastic', 'c9ced2', IN + .006, soft=.003, low=IN)
            for u in (-.27, .27):
                for v in (2.165, 2.975): s.put(ring(m + u, v, .008, 8), 'Steel', '8f9192', IN + .011)
    s.lay(p)
    for x in holes: y0, y1 = sorted((sign*(1.327 - IN - .002), sign*1.316)); p.box('Dark', (x - WIN[0] + .033, y0, WIN[2] - .319), (x + WIN[0] - .033, y1, WIN[2] - .281), FRAME)
    for x in holes: q = rect(A(x) - .14, 2.415, A(x) + .14, 2.475); Skin(q, f, 'Signs', d=.010, flip=True).put(q, 'Signs', d=.010, uv=signs.AT['seats']).lay(p); Skin(q, f, 'Signs', d=-.0094, back=-.0101).put(q, 'Signs', d=-.0094, uv=signs.AT['seats']).lay(p)
    y = lambda z: float(np.interp(z, [b for _, b in PROFILE], [a for a, _ in PROFILE])) - IN; O = [(sign*y(FLOOR), FLOOR - .003), (sign*(y(FLOOR) - .012), FLOOR - .003), (sign*(y(FLOOR) - .012), FLOOR + .10), (sign*y(FLOOR + .104), FLOOR + .104)]; p.prism('Floor', O if sign < 0 else O[::-1], x0, x1, 'x', '274f96')


def cove(p, sign, x0, x1, doors, screens):
    """The band between wall and ceiling. Over a door: moving words, a loudspeaker and the lines."""
    f = drawn(COVE, sign, True); B = f.B; A = lambda x: -sign*x; a0, a1 = sorted((A(x0), A(x1))); lo, hi = B[4], B[5]; s = Skin(rect(a0, 0, a1, B[-1]), f, 'Plastic', 'dcdbd8', 0., flip=True); s.lines(b=B[1:-1]); h = hi - lo; J = []
    for c in doors:
        c_ = A(c); q = rect(c_ - .68, lo + .014, c_ + .68, hi - .012, .012, 2); s.put(q, 'Plastic', 'e6e5df', .010, soft=.004)
        s.put(rect(c_ - .65, lo + .022, c_ + .65, lo + .134), 'Signs', d=.0105, uv=signs.AT['lines']); s.put(rect(c_ - .50, lo + .141, c_ + .53, hi - .020, .004, 2), 'Screen', d=.0085, uv=signs.LIT['next']); s.put(rect(c_ - .635, lo + .139, c_ - .575, hi - .019), 'Signs', d=.0105, uv=signs.AT['speaker'])
        J += [c - .86, c + .86]
    for c in screens:
        c_ = A(c); s.put(rect(c_ - .145, lo + .020, c_ + .145, hi - .016, .012, 2), 'Dark', '17181a', .016, soft=.006); s.put(rect(c_ - .125, lo + .036, c_ + .125, hi - .030), 'Screen', d=.0165, uv=signs.LIT['tv']); J += [c - .30, c + .30]
    for x in J:
        if x0 + .05 < x < x1 - .05: s.put(rect(A(x) - .004, B[1] + .001, A(x) + .004, B[-1] - .001), 'Dark', '4a4b4c', -.008)
    s.lay(p)


def ceiling(p, x0, x1, doors, ends=()):
    """Shining panels with the lamps between them; a grille of long slots on both sides."""
    f = flat((0, 0, CEIL), (1, 0, 0), (0, 1, 0)); f = (lambda g: lambda a, b, d: g(a, b, np.asarray(d, float)))(f); s = Skin(rect(x0, -.455, x1, .455), f, 'Paint', GLOSS, flip=True, tile=2.4)
    X = np.arange(x0, x1, .93)
    for x in X[1:]: s.put(rect(x - .003, -.454, x + .003, .454), 'Dark', '3a3c3f', -.004)
    s.put(rect(x0 + .06, -.112, x1 - .06, .112), 'Plastic', 'c6cacf', .003)
    for i, x in enumerate(X):
        a, b = max(x + .008, x0 + .07), min(x + .922, x1 - .07)
        if b - a > .1: s.put(rect(a, -.105, b, .105), 'Lamp', d=.0032)
    for c in doors: s.put(rect(c - .24, -.238, c + .24, .238), 'Plastic', 'c6cacf', .0034); s.put(rect(c - .232, -.230, c + .232, .230), 'Lamp', d=.0036)
    s.lay(p)
    for sign in (1, -1):
        P = [(.880, 3.312), (.640, 3.318), (.460, 3.324), (.454, 3.328), (.454, CEIL)]; g = drawn(P, sign, True); B = g.B; A = lambda x: -sign*x; a0, a1 = sorted((A(x0), A(x1))); s = Skin(rect(a0, 0, a1, B[-1]), g, 'Plastic', 'cdd0d3', 0., flip=True); s.lines(b=B[1:-1]); w = B[2] - B[1]
        for x in X:
            a, b = sorted((A(max(x + .012, x0 + .01)), A(min(x + .918, x1 - .01))))
            for k in range(6): v = B[1] + .016 + k*(w - .032)/5; s.put(rect(a, v - .0085, b, v + .0085), 'Dark', '26282b', -.012)
        for x in X[1:]: s.put(rect(A(x) - .003, B[1] + .002, A(x) + .003, B[2] - .002), 'Dark', '33353a', -.005)
        s.lay(p)
    for i, x in enumerate(np.arange(x0 + 1.6, x1 - 1, 2.9)):       # eyes and noses in the ceiling
        g = -1 if i % 2 else 1
        with p.at(x=180, at=(x, g*.32, CEIL)): p.lathe('Plastic', [(.066, 0), (.066, .022), (.056, .034), (.040, .036), (.040, .034), (0, .034)], 24, 'd8d8d4'); p.lathe('Dark', [(.040, .034), (.036, .052), (.022, .066), (0, .072)], 20, '0b0c0e')
        with p.at(x=180, at=(x + .9, -g*.32, CEIL)): p.lathe('Plastic', [(.052, 0), (.052, .020), (.034, .028), (.034, .046), (.044, .050), (.044, .060), (.026, .066), (.026, .082), (.036, .086), (.030, .098), (0, .100)], 22, 'e2e1db')


def post(p, sign, x, way, kind):
    """The white post beside a doorway. way: +1 when the doorway lies towards +x of it. kind: 'handle' or 'talk'."""
    a, b = (x - (POST[1] - POST[0]), x) if way > 0 else (x, x + POST[1] - POST[0]); y0, y1 = sorted((sign*POST[2], sign*1.235)); r = .018; O = rect(a, y0, b, y1, (r, 0, 0, r) if sign > 0 else (0, r, r, 0), 3)
    p.prism('Plastic', O, FLOOR + .13, SOFFIT + .001, 'z', WHITE_, caps=(False, False)); p.prism('Dark', offset(O, .004), FLOOR, FLOOR + .13, 'z', '84888b', caps=(False, True))
    # the side to the doorway: a strip of light in a groove
    X = x; f = flat((X, 0, 0), (0, way, 0), (0, 0, 1)); L = sorted((way*sign*(POST[2] + .185), way*sign*(POST[2] + .202))); s = Skin(rect(L[0] - .012, 1.42, L[1] + .012, 2.93, .012, 2), f, 'Plastic', 'cfcdc8', .004, back=0.); s.put(rect(L[0], 1.435, L[1], 2.915, .010, 2), 'Screen', d=.006, uv=signs.LIT['glow']); s.lay(p)
    # the side to the room: emergency handle or intercom
    m = (a + b)/2; g = flat((0, sign*POST[2], 0), (sign, 0, 0), (0, 0, 1)); m_ = sign*m
    if kind == 'handle':
        q = rect(m_ - .055, 2.655, m_ + .055, 2.715, .004, 2); s = Skin(q, g, 'Signs', d=.002, back=0.); s.put(q, 'Signs', d=.002, uv=signs.AT['emergency']); s.lay(p); s = Skin(rect(m_ - .046, 2.545, m_ + .046, 2.637, .012, 3), g, 'Steel', 'b9babb', .005, back=0.); s.put(ring(m_, 2.591, .036, 22), 'Dark', '2a2b2d', .001); s.lay(p)
        with p.at(z=0, x=90*sign, at=(m, sign*(POST[2] - .001), 2.591)): p.lathe('Plastic', [(.026, 0), (.026, .014), (0, .014)], 18, 'c9c8c4')
        with p.at(y=25, at=(m, sign*(POST[2] - .024), 2.591)): p.box('Plastic', (-.031, -.010, -.011), (.031, .010, .011), 'c01a14', .004)
    else: q = rect(m_ - .042, 2.42, m_ + .042, 2.68, .006, 2); s = Skin(q, g, 'Signs', d=.007, back=0.); s.put(q, 'Signs', d=.007, uv=signs.AT['intercom']); s.lay(p)
    for z in (1.45, 2.90): s = Skin(ring(m_, z, .011, 10), g, 'Steel', '7d7f80', .003, back=0.); s.lay(p)


def lintel(p, sign, c):
    """The underside over the way out, and the sill with its yellow line."""
    y0, y1 = sorted((sign*1.06, sign*1.250)); p.box('Plastic', (c - .70, y0, SOFFIT - .012), (c + .70, y1, SOFFIT + .040), 'dddcd6', skip='Z')
    f = flat((0, 0, FLOOR), (1, 0, 0), (0, 1, 0)); y0, y1 = sorted((sign*1.03, sign*1.273)); s = Skin(rect(c - .688, y0, c + .688, y1), f, 'Steel', 'a9a9a6', .006, back=-.02); a, b = sorted((sign*1.045, sign*1.10)); s.put(rect(c - .68, a, c + .68, b), 'Paint', 'e3b80e', .0085)
    for i in range(4): a, b = sorted((sign*(1.126 + i*.034), sign*(1.140 + i*.034))); s.put(rect(c - .68, a, c + .68, b), 'Dark', '4c4d4e', .003)
    s.lay(p)


SEAT_LINE = np.array([(.562, .345), (.578, .382), (.574, .420), (.548, .442), (.48, .444), (.37, .432), (.25, .420), (.190, .434), (.160, .472), (.142, .54), (.118, .67), (.098, .79), (.084, .88), (.076, .925)])


def seats(p, sign, x0, n, w=SEAT_W):
    """A row of n seats that hang on the wall, from x0 on: one white shell, blue pads."""
    line = curve(SEAT_LINE, 4); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]; e = np.gradient(line, axis=0); nn = np.stack([-e[:, 1], e[:, 0]], 1); nn = -nn/np.linalg.norm(nn, axis=1)[:, None]                 # upwards and away from the wall
    nn = nn*np.where((nn@np.array([.6, .8])) < 0, -1, 1)[:, None]; T = L[-1]
    def f(a, b, d):                            # a along the car, b from the front edge over the pan up the back
        a, b, d = (np.asarray(q, float) for q in (a, b, d)); s = np.abs(((a*sign*1. - 0) % w)/w*2 - 1); k = .013*(1 - s**2.2)*np.clip(b/.08, 0, 1)*np.clip((T - b)/.1, 0, 1); u, z, nu, nz = (np.interp(b, L, q) for q in (line[:, 0], line[:, 1], nn[:, 0], nn[:, 1])); h = d - k; u = u + .050*(1 - s*s)*np.clip((u - .28)/.25, 0, 1)
        return np.stack([x0 + a*sign, sign*(WALL - (u + nu*h)), FLOOR + z + nz*h], 1)
    # looked at from the room, a runs to the right: +x on the left wall
    a0, a1 = (0, n*w) if sign > 0 else (-n*w, 0); s = Skin(rect(a0, 0, a1, T, (0, .06, .06, 0)), f, 'Plastic', WHITE_, 0., back=-.012); bend = float(L[8*4])
    s.lines(b=np.r_[np.linspace(.02, .20, 7), np.linspace(.25, .40, 4), np.linspace(.44, .58, 8), np.linspace(.64, T - .06, 5)], a=[a0 + w*(i + v) for i in range(n) for v in (0, .06, .12, .25, .38, .5, .62, .75, .88, .94)][1:])
    for i in range(1, n): s.put(rect(a0 + i*w - .002, .004, a0 + i*w + .002, T - .004), 'Dark', '3a3a3a', -.004)
    for i in range(n):
        c = a0 + (i + .5)*w; pan = [(.145, .053), (.190, .060), (.215, .085), (.225, .13), (.226, .22), (.218, .33), (.200, .43), (.180, bend - .003)]; back = [(.176, bend + .003), (.170, bend + .06), (.176, bend + .14), (.198, bend + .24), (.206, T - .12), (.206, T - .045), (.192, T - .022)]
        for q, r in ((pan, .02), (back, .03)):
            c_ = np.array(q); h = curve(c_, 3); O = np.concatenate([h, (h*[-1, 1])[::-1]]); s.put(offset(O, .0025) + [c, 0], 'Dark', '3c4454', .0); s.put(O + [c, 0], 'Seat', SEAT, .015, soft=.010)
    s.lay(p); u = Skin(rect(a0, 0, a1, T, (0, .06, .06, 0)), f, 'Plastic', 'cfcdc7', .012, flip=True); u.lines(b=np.r_[np.linspace(.02, .20, 7), np.linspace(.25, .40, 4), np.linspace(.44, .58, 8), np.linspace(.64, T - .06, 5)], a=[a0 + w*(i + v) for i in range(n) for v in (0, .06, .12, .25, .38, .5, .62, .75, .88, .94)][1:]); u.lay(p)
    # the beam it hangs on
    q = [(.02, .34), (.47, .365), (.525, .345), (.52, .305), (.36, .235), (.02, .20)]; O = [(sign*(WALL - a), FLOOR + b) for a, b in q]; x = sorted((x0 + .02, x0 + n*w - .02)); p.prism('Plastic', O if (area2(O) > 0) else O[::-1], x[0], x[1], 'x', 'd9d7d1')


def area2(P): x, y = np.asarray(P, float).T; return .5*np.sum(x*np.roll(y, -1) - np.roll(x, -1)*y)


def tube(p, P, r=.0175, tint=STEEL_, mat='Steel', n=12): p.rod(mat, P, r, n, tint)


def clamp(p, at, along='z', r=.024, h=.05):
    with p.at(at=at, **({} if along == 'z' else dict(y=90) if along == 'x' else dict(x=90))): p.lathe('Steel', [(0, -h/2), (r, -h/2), (r, h/2), (0, h/2)], 14, 'bdbbb6')


def pole(p, sign, x, foot='seat', way=0):
    """A pole from the ceiling; its foot goes round the edge of the seat, or curves down to the floor."""
    y = POLE; top = 3.31
    if foot == 'seat': P = [(y, .60), (y - .004, .53), (y - .012, .45), (y - .006, .37), (y + .025, .315), (y + .08, .290), (y + .22, .285)]; Q = [(x, sign*a, FLOOR + b) for a, b in curve(P, 4)]
    else: P = [(0, .84), (.012, .70), (.055, .48), (.125, .24), (.185, .0)]; Q = [(x + way*a, sign*y, FLOOR + b) for a, b in curve(P, 4)]
    tube(p, [(x, sign*y, top)] + Q); tube(p, [(x, sign*y, FLOOR + 1.13), (x, sign*y, 2.91)], .0195, BLUE, 'Plastic'); clamp(p, (x, sign*y, 3.29), h=.03, r=.030)
    if foot != 'seat': clamp(p, Q[-1][:2] + (FLOOR + .008,), h=.016, r=.032)


def arms(p, sign, x, to):
    """Two short bars from a pole to the post beside it."""
    for z in (.86, 1.05):
        g = 1 if to > x else -1; P = curve([(x, POLE), (x, POLE + .08), (x + g*.012, POLE + .20), (to, POST[2] - .06), (to, POST[2] - .004)], 4); tube(p, [(a, sign*b, FLOOR + z) for a, b in P], .0155); clamp(p, (to, sign*(POST[2] - .006), FLOOR + z), 'y', .027, .012); clamp(p, (x, sign*POLE, FLOOR + z), 'z', .021, .042)


def rail(p, sign, x0, x1, stops):
    z = 2.99; y = sign*POLE; tube(p, [(x0, y, z), (x1, y, z)], .0165); S = sorted(stops)
    for a, b in zip(S[:-1], S[1:]): tube(p, [(a + .13, y, z), (b - .13, y, z)], .0190, BLUE, 'Plastic')
    for x in S: clamp(p, (x, y, z), 'z', .026, .055); clamp(p, (x, y, z), 'x', .023, .12)


def bay(p, sign, c, chair=False):
    """Between two doorways: window, seats, poles."""
    wall(p, sign, c - 2.325 + POST[1] - .01, c + 2.325 - POST[1] + .01, [c], chair=chair); q = c - ROW
    if chair:
        seats(p, sign, q, 3); place(p, sign, c); rail(p, sign, c - STEP, c + STEP, [c - STEP, c, c + STEP])
        for x in (c - STEP, c): pole(p, sign, x)
        pole(p, sign, c + STEP, 'floor', 1)
    else:
        seats(p, sign, q, 6); rail(p, sign, c - STEP, c + STEP, [c - STEP, c, c + STEP]); [pole(p, sign, x) for x in (c - STEP, c, c + STEP)]
        p.box('Dark', (c - 1.2, *sorted((sign*1.10, sign*1.236))[:1], FLOOR), (c + 1.2, sorted((sign*1.10, sign*1.236))[1], FLOOR + .17), '55585b', .01)
    arms(p, sign, c - STEP, c - STEP - .01); arms(p, sign, c + STEP, c + STEP + .01)


def place(p, sign, c):
    """Room for a wheelchair: a rail, a screen with sockets, and the padded back on its foot."""
    y = lambda u: sign*(WALL - u); z = FLOOR + .93; P = curve([(c + .10, .012), (c + .12, .06), (c + .18, .095), (c + .30, .10), (c + 1.15, .10), (c + 1.27, .095), (c + 1.33, .06), (c + 1.35, .012)], 3); tube(p, [(a, y(u), z) for a, u in P], .0165)
    for x in (c + .4, c + 1.05): tube(p, [(x, y(.10), z), (x, y(.07), z - .06), (x, y(.004), z - .075)], .010)
    p.box('Plastic', (c + .06, *sorted((y(.05), y(0)))[:1], FLOOR + .06), (c + 1.46, sorted((y(.05), y(0)))[1], FLOOR + .22), 'b9bdc0', .012)
    screen(p, sign, c + 1.115, .25); x = c + 1.18; yy = sign*.60
    with p.at(at=(x, yy, FLOOR)): p.lathe('Steel', [(.10, 0), (.10, .012), (.034, .018), (.034, .40), (.045, .41), (.045, .44), (0, .44)], 22, STEEL_)
    O = np.array(rect(-.155, 0, .155, .92, (.05, .15, .15, .05), 8))
    g = flat((x, yy, FLOOR + .40), (0, -1, 0), (0, 0, 1)); s = Skin(O, g, 'Seat', SEAT, .035, back=-.035); s.put(O, 'Seat', SEAT, .045, soft=.02, low=.030); q = rect(-.095, .36, .095, .56); s.put(q, 'Signs', d=.046, uv=signs.AT['chair']); s.lay(p)
    s = Skin(O, g, 'Seat', SEAT, .035, back=None, flip=True); s.put(O, 'Seat', SEAT, .045, soft=.02, low=.030); s.lay(p); p.box('Dark', (x - .05, yy - .162, FLOOR + .46), (x + .05, yy + .162, FLOOR + .50), '101012', .006)


def screen(p, sign, m, w=.27):
    """A panel on the wall with a screen and four sockets."""
    f = drawn([(WALL - .01, FLOOR), (WALL - .01, 3.05)], sign); A = lambda x: -sign*x
    s = Skin(rect(A(m) - w, 2.10, A(m) + w, 3.0, .01, 2), f, 'Plastic', 'c4c9cd', .008, flip=True, back=0.); s.put(rect(A(m) - .22, 2.52, A(m) + .22, 2.86, .012, 2), 'Dark', '0c0d0f', .020, soft=.006, low=.008); s.put(rect(A(m) - .195, 2.545, A(m) + .195, 2.835), 'Screen', d=.0205, uv=signs.LIT['tv']); s.put(rect(A(m) - .055, 2.13, A(m) + .055, 2.44), 'Signs', d=.0095, uv=signs.AT['usb']); 
    for u in (.02 - w, w - .02):
        for v in (2.12, 2.98): s.put(ring(A(m) + u, v, .007, 8), 'Steel', '8f9192', .011)
    s.lay(p)


def tail(p, sign, e):
    """From the last doorway to the end: two leaning seats, a screen with sockets above them, a cupboard beside the way through. e: which end."""
    x0, x1 = sorted((e*(6.975 + POST[1] - .01), e*(CHEEK + .01))); wall(p, sign, x0, x1); m = e*8.36
    screen(p, sign, m)
    for i in range(2):                         # the leaning seats: a wedge with a round front
        c = e*(8.075 + i*.475); a, b = c - .232, c + .232; O = [(0, .66), (.10, .60), (.17, .62), (.20, .66), (.185, .72), (.03, .94), (0, .95)]; W = [(sign*(WALL - .008 - u), FLOOR + z) for u, z in curve(O, 3)]; W = W if area2(W) > 0 else W[::-1]
        p.prism('Plastic', W, a - .004, b + .004, 'x', WHITE_, smooth=False)
        A = lambda x: -sign*x; P = curve([(WALL - .008 - u, FLOOR + z) for u, z in ((.13, .604), (.17, .62), (.20, .66), (.185, .72), (.115, .82), (.03, .94))], 4); h = drawn(P, sign); q = rect(A(c) - .219, float(h.B[1]), A(c) + .219, float(h.B[-1]) - .006, .03, 4); s = Skin(q, h, 'Seat', SEAT, .003, flip=True, back=-.004); s.put(offset(q, -.002), 'Seat', SEAT, .017, soft=.012, low=.003); s.lines(b=h.B[2:-1]); s.lay(p)
    pole(p, sign, e*(6.975 + .775), 'floor', -e); arms(p, sign, e*7.75, e*7.76)


def passage(p, e):
    """The end of the room: a white wall with the barrel-shaped way through, its lining, steel plates on the floor."""
    X = CHEEK; f = flat((e*X, 0, 0), (0, -e, 0), (0, 0, 1)); top = [(1.235, SOFFIT + .012), (1.03, SOFFIT + .015), (.872, 3.319), (.455, 3.33), (.45, CEIL)]; half = [(1.25, FLOOR), (1.25, 2.6)] + top; O = np.array([(-y, z) for y, z in half] + half[::-1])[::-1]; B = barrel(); hole = np.concatenate([B, (B*[-1, 1])[::-1]]); s = Skin(O, f, 'Plastic', WHITE_)
    lip = np.concatenate([B[:0], [(B[0, 0] + .10, FLOOR)], [(y + .10, z) for y, z in B[1:-1]], [(.66, 3.20)]]); lip = np.concatenate([lip, (lip*[-1, 1])[::-1]]); s.put(lip, 'Plastic', 'efede8', .030, soft=.035); s.put(hole, None, tube=-(HALF - X), tube_mat='Plastic', tube_tint='d9d7d2')
    for g in (1, -1):
        q = rect(*sorted((g*.925, g*1.17))[:1], 1.36, sorted((g*.925, g*1.17))[1], 2.98, .02, 2); s.put(offset(q, .003), 'Dark', '77797a', -.003); s.put(q, 'Plastic', WHITE_, .001); s.put(rect(*sorted((g*.70, g*1.222))[:1], FLOOR + .001, sorted((g*.70, g*1.222))[1], FLOOR + .115), 'Floor', '274f96', .006)
        for v in (1.42, 2.92): s.put(ring(g*.955, v, .012, 10), 'Steel', '7d7f80', .004)
    s.lay(p)
    g = flat((0, 0, FLOOR), (1, 0, 0), (0, 1, 0)); a, b = sorted((e*X, e*CUT)); s = Skin(rect(a, -B[0, 0] - .02, b, B[0, 0] + .02), g, 'Dark', '6a6d70', .004); n = int((b - a)/.05)
    for lo, hi in ((8.82, 8.92), (9.40, 9.46)): u, v = sorted((e*lo, e*hi)); s.put(rect(u, -B[0, 0], v, B[0, 0]), 'Steel', 'a7a8a6', .010)
    u, v = sorted((e*9.50, e*(CUT - .004)))
    for i in range(int((v - u)/.055)):
        for j in range(17): c = (u + .03 + i*.055, -.46 + j*.0575); s.put(np.array([(.017, 0), (0, .007), (-.017, 0), (0, -.007)] if (i + j) % 2 else [(.007, 0), (0, .017), (-.007, 0), (0, -.017)]) + c, 'Steel', '9c9e9f', .008)
    s.lay(p); z = 3.118; p.box('Lamp', (min(e*8.90, e*8.93), -.45, z), (max(e*8.90, e*8.93), .45, z + .012), skip='Z')


def cab(p):
    """Between the wall behind the driver and the windscreen."""
    X, Z = 8.40, 3.27
    # to the passengers: a white wall with a door
    f = flat((8.24, 0, 0), (0, -1, 0), (0, 0, 1)); top = [(1.235, SOFFIT + .012), (1.03, SOFFIT + .015), (.872, 3.319), (.455, 3.33), (.45, CEIL)]; half = [(1.25, FLOOR), (1.25, 2.6)] + top; O = np.array([(-y, z) for y, z in half] + half[::-1])[::-1]; s = Skin(O, f, 'Plastic', WHITE_)
    q = rect(-.37, FLOOR + .02, .37, 3.08, .02, 3); s.put(offset(q, .005), 'Dark', '3c3d3e', -.006); s.put(q, 'Plastic', 'e8e6e0', .003, soft=.004); s.put(rect(-.36, FLOOR + .03, .36, FLOOR + .15), 'Steel', 'b0b1af', .006)
    for y0, y1 in ((-1.20, -.42), (.42, 1.20)): s.put(rect(y0, FLOOR + .002, y1, FLOOR + .15), 'Steel', 'b0b1af', .006); s.put(rect((y0 + y1)/2 - .004, FLOOR + .155, (y0 + y1)/2 + .004, 3.04), 'Dark', '6d6e6e', -.004)
    s.put(rect(.22, 2.02, .33, 2.18, .012, 3), 'Steel', 'b7b8b7', .008, soft=.003, low=.003); s.lay(p); tube(p, [(8.225, -.25, FLOOR + .93), (8.19, -.25, FLOOR + .93), (8.185, -.27, FLOOR + .93), (8.185, -.33, FLOOR + .93)], .008)
    # to the driver: dark cupboards with switches
    f = flat((X, 0, 0), (0, 1, 0), (0, 0, 1)); s = Skin([(-1.305, FLOOR), (1.305, FLOOR), (1.305, 2.3), (1.262, Z), (-1.262, Z), (-1.305, 2.3)], f, 'Plastic', 'd9d9d5'); s.put(rect(.36, 1.95, .98, 2.98, .01, 2), 'Dark', '1c1d1f', .02, soft=.004); s.put(rect(.39, 1.98, .95, 2.95), 'Signs', '8a8a8e', .021, uv=signs.AT['cabinet']); s.put(rect(.36, 1.22, .98, 1.90, .01, 2), 'Plastic', 'e3e2dd', .015, soft=.004)
    q = rect(-.62, FLOOR + .02, .12, 3.08, .02, 3); s.put(offset(q, .005), 'Dark', '3c3d3e', -.004); s.put(q, 'Plastic', 'e3e2dd', .003, soft=.004); s.lay(p); p.box('Dark', (X, .56, 3.02), (X + .16, .78, 3.18), '1a1b1d', .015)
    with p.at(y=90, at=(X, -.95, 1.62)): p.lathe('Plastic', [(0, 0), (.075, 0), (.075, 0)][:2] + [(.075, .01), (.075, .13), (0, .15)], 18, 'b81c16')
    with p.at(at=(X + .10, -.95, FLOOR + .05)): p.lathe('Plastic', [(0, 0), (.072, 0), (.075, .02), (.075, .48), (.05, .54), (.025, .56), (.025, .60), (0, .60)], 20, 'b81c16')
    for g in (1, -1):                          # side walls beside the door
        h = drawn(PROFILE, g); a0, a1 = sorted((-g*X, -g*SEAM)); s = Skin(rect(a0, FLOOR, a1, Z), h, 'Plastic', 'dddcd8', .05, flip=True); s.lines(b=KINKS); a, b = sorted((-g*8.49, -g*9.11)); s.put(rect(a - .004, FLOOR + .03, b + .004, 3.204, .034, 4), 'Dark', '2b2c2d', .044); s.put(rect(a + .003, FLOOR + .037, b - .003, 3.197, .03, 4), 'Plastic', 'e4e3de', .054, soft=.004, low=.051); a, b = sorted((-g*8.565, -g*9.045)); s.put(rect(a - .035, 2.065, b + .035, 3.135, .085), 'Dark', '121314', .062, soft=.008, low=.055); s.put(rect(a + .02, 2.12, b - .02, 3.08, .045), None, tube=.047)
        w = 1.343 - .052; rod = lambda x, z, d, r, tint='b4b6b6', m='Steel': p.rod(m, [(x, g*(w + .004), z), (x, g*(w - d), z)], r, 16, tint); rod(9.055, 2.00, .012, .017); rod(9.055, 1.90, .040, .013); rod(9.055, 1.90, .008, .024); p.rod('Steel', [(9.066, g*(w - .036), 1.90), (8.945, g*(w - .036), 1.895)], .0095, 12, 'b4b6b6'); rod(9.055, 1.81, .012, .024); rod(9.055, 1.81, .030, .010, '17181a', 'Dark')
        for z in (1.50, 2.86): p.box('Steel', (8.445, *sorted((g*(w - .014), g*(w + .010)))[:1], z), (8.535, sorted((g*(w - .014), g*(w + .010)))[1], z + .075), 'c3c4c2', .004); p.rod('Steel', [(8.49, g*(w - .016), z - .03), (8.49, g*(w - .016), z + .105)], .010, 10, 'd2d3d1')
        s.lay(p); p.box('Dark', (8.60, *sorted((g*1.235, g*1.275))[:1], 2.60), (9.01, sorted((g*1.235, g*1.275))[1], 2.64), '161718', .004)
    f = flat((0, 0, Z), (1, 0, 0), (0, 1, 0)); nose = Nose(); edge = lambda z, w: [(X, -w)] + nose(np.linspace(-nose.A, nose.A, 41), np.full(41, nose.high(z)), np.full(41, -.03))[:, :2].tolist() + [(X, w)]; O = edge(Z, 1.268); s = Skin(O, f, 'Plastic', 'd6d6d2', flip=True)
    for x in (8.8, 9.6): s.put(rect(x - .28, -.62, x + .28, -.50, .03), 'Lamp', d=.004)
    s.lay(p); f = flat((0, 0, FLOOR), (1, 0, 0), (0, 1, 0)); O = edge(FLOOR, 1.30); Skin(O, f, 'Floor', '5298e4').lay(p)
    desk(p)
    chair(p, 9.02, .43)


def desk(p):
    """The driver's desk: one bent sheet with room for the knees, three displays under a visor, two gauges, buttons, phone, lever, brake valve."""
    Y = np.linspace(-.16, 1.02, 31); t = np.clip((.40 - np.abs(Y - .46))/.20, 0, 1); t = t*t*(3 - 2*t); F_ = 9.47 + .13*t; K_ = 9.58 + .36*t
    def section(f, k): return [(k, FLOOR), (k, 1.66), (f + .035, 1.735), (f + .012, 1.765), (f, 1.86), (f + .002, 1.905), (f + .014, 1.930), (f + .036, 1.9345 + (f - 9.47)/7), (9.84, 1.986), (9.931, 2.217), (9.894, 2.235), (9.893, 2.254), (9.915, 2.268), (10.03, 2.275), (10.20, 2.20), (10.26, 1.90), (10.26, FLOOR)]
    p.grid('Plastic', [[(x, y, z) for x, z in section(f, k)] for y, f, k in zip(Y, F_, K_)], '92979a')
    for a, b, f, k in ((-.172, -.16, F_[0], K_[0]), (1.02, 1.032, F_[-1], K_[-1])): p.prism('Plastic', section(f, k)[::-1], a, b, 'y', '92979a')
    # the plate with the buttons
    f = flat((9.7, .43, 1.966), (0, -1, 0), (.28, 0, .04)); low = [(-.55, -.17), (-.40, -.17), (-.22, -.06), (.16, -.06), (.34, -.17), (.55, -.17)]; O = np.array(curve(low, 3).tolist() + [(.55, .115), (-.55, .115)])
    s = Skin(O, f, 'Dark', '1c1d1f', .004, back=0.); s.put(offset(O, -.006), 'Signs', d=.0045, uv=signs.AT['desk']); s.lay(p)
    def on(a, b, h=0.): return tuple(f(np.array([a]), np.array([b]), np.array([h]))[0])
    def knob(a, b, r, h, tint, mat='Plastic'): p.rod('Steel', [on(a, b, .003), on(a, b, .008)], r + .004, 14, 'a9abab'); p.rod(mat, [on(a, b, .006), on(a, b, .006 + h)], r, 14, tint)
    R, G, Y_, W_ = 'b51d17', '1f8f4a', 'e0a91c', 'e9e8e2'
    for i, (a, b, c) in enumerate([(-.06, .0, W_), (-.02, .0, G), (.02, .0, Y_), (.06, .0, W_), (.10, .0, W_), (.0, -.035, R), (.04, -.035, R), (.08, -.035, R), (.12, -.035, Y_), (-.04, .045, W_), (.0, .045, W_), (.16, .045, Y_), (.33, -.10, Y_), (.37, -.10, W_), (.41, -.10, W_), (.33, -.06, G), (-.36, .05, W_), (-.32, .05, W_), (-.36, .015, W_)]): knob(a, b, .0105, .006, c)
    for a, b in ((.37, .02), (.44, .02)): knob(a, b, .020, .026, W_)
    # the lever in its slot, the microphone, the phone with its cord
    p.box('Dark', (9.655, .515, 1.955), (9.745, .605, 1.985), '17181a', .008); p.rod('Dark', [(9.70, .56, 1.98), (9.675, .56, 2.05)], .013, 10, '1d1e20'); p.box('Dark', (9.645, .53, 2.045), (9.70, .59, 2.085), '1d1e20', .014); p.box('Plastic', (9.662, .545, 2.083), (9.690, .575, 2.094), R, .004)
    p.rod('Dark', curve([(9.875, .585, 2.075), (9.80, .585, 2.10), (9.74, .62, 2.115), (9.70, .66, 2.13)], 4), .0045, 8, '111113'); p.rod('Dark', [(9.705, .655, 2.128), (9.685, .675, 2.136)], .011, 10, '0c0c0d')
    p.box('Dark', (9.60, .80, 1.950), (9.70, .985, 1.985), '1a1b1d', .012); p.rod('Dark', [(9.65, .795, 2.012), (9.65, .985, 2.012)], .013, 12, '141416')
    for y in (.80, .965): p.box('Dark', (9.63, y - .02, 1.978), (9.67, y + .02, 2.024), '141416', .012)
    q = curve([(9.63, .79, 2.00), (9.585, .74, 1.975), (9.60, .67, 1.966), (9.66, .66, 1.972), (9.70, .72, 1.980)], 8); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; w = np.linspace(0, L[-1], 150); c = np.stack([np.interp(w, L, q[:, i]) for i in range(3)], 1); e = np.gradient(c, axis=0); e /= np.linalg.norm(e, axis=1)[:, None]; u = np.cross(e, [0, 0, 1.]); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(u, e); g = w/.0085*tau
    p.rod('Dark', [tuple(x) for x in c + .0075*(np.cos(g)[:, None]*u + np.sin(g)[:, None]*v)], .0026, 5, '161618')
    # the displays and the two gauges
    f = flat((9.885, .43, 2.10), (0, -1, 0), (.09, 0, .23)); s = Skin(rect(-.55, -.112, .55, .112, .012, 3), f, 'Dark', '131416', .010, back=0.)
    for a, w_, k in ((-.375, .145, 'tv'), (-.055, .160, 'instruments'), (.265, .145, 'cctv')): s.put(rect(a - w_, -.098, a + w_, .098, .008, 2), 'Dark', '1d1e21', .014, soft=.003, low=.011); s.put(rect(a - w_ + .018, -.080, a + w_ - .018, .084), 'Screen', d=.0145, uv=signs.LIT[k])
    for b in (.052, -.052): s.put(ring(.482, b, .046, 28), 'Steel', 'b9bbba', .022); s.put(ring(.482, b, .040, 28), 'Signs', d=.020, uv=signs.AT['dial'])
    s.lay(p)
    # the brake valve
    with p.at(y=-90, at=(9.478, -.045, 1.815)): p.lathe('Paint', [(0, 0), (.072, 0), (.072, .016), (.050, .020), (.050, .085), (.040, .098), (.040, .125), (.030, .135), (0, .135)], 26, 'b56a42'); [p.rod('Steel', [(.061*cos(i*pi/3), .061*sin(i*pi/3), .014), (.061*cos(i*pi/3), .061*sin(i*pi/3), .023)], .007, 6, 'a0a1a0') for i in range(6)]
    p.rod('Steel', [(9.385, -.045, 1.80), (9.375, .035, 1.765)], .009, 10, 'b0a070'); p.rod('Dark', [(9.376, .03, 1.767), (9.362, .15, 1.715)], .015, 12, '17181a')


def chair(p, x, y):
    """The driver's chair: dark cloth with blue sides, on a foot."""
    from shapes import rounded
    put = lambda q, a, b, tint, mat='Seat': p.prism(mat, [(x + u, z) for u, z in q], y + a, y + b, 'y', tint, smooth=True); cloth, side_, dark = '454b52', '2f93cf', '1b1c1e'
    with p.at(at=(x, y, FLOOR)): p.lathe('Dark', [(.22, 0), (.22, .03), (.10, .05), (.10, .30), (0, .30)], 24, dark)
    p.box('Dark', (x - .24, y - .22, FLOOR + .27), (x + .22, y + .22, FLOOR + .34), dark, .02)
    line = curve([(-.20, .40), (.0, .385), (.20, .40), (.27, .385)], 5); pan = lambda t, c=0.: [(u, FLOOR + z - .06) for u, z in line] + [(u + (.02 if k == 0 else 0), FLOOR + z + t) for k, (u, z) in enumerate(line[::-1])]
    put(pan(.05), -.15, .15, cloth); low = [(u, z - .002) for u, z in pan(.077)]; put(low, -.255, -.152, side_); put(low, .152, .255, side_)
    spine = curve([(-.20, .42), (-.235, .60), (-.25, .78), (-.29, .96), (-.33, 1.09)], 5); back = lambda t, r: [(u + t, FLOOR + z) for u, z in spine] + [(u - r, FLOOR + z) for u, z in spine[::-1]]
    put(back(.035, .07), -.17, .17, cloth); put(back(.075, .06), -.235, -.172, side_); put(back(.075, .06), .172, .235, side_); put([(u, z + .003) for u, z in back(-.06, .10)], -.235, .235, '3a4046')
    h = np.array(rounded(.125, .27, .05, 5)); h = [(u - .335 + .12*v, FLOOR + 1.265 + v) for u, v in h]; put(h, -.115, .115, '3a4046'); put(h, -.16, -.117, side_); put(h, .117, .16, side_)
    for a, b in ((-.250, -.237), (.237, .250)): put(back(.052, .075), a, b, '4a5057'); put([(u, z - .004) for u, z in pan(.066)], *((a - .02, b - .02) if a < 0 else (a + .02, b + .02)), '4a5057')
    for g in (-.06, .06): p.rod('Steel', [(x - .345, y + g, FLOOR + 1.05), (x - .345, y + g, FLOOR + 1.18)], .008, 8, 'a0a1a0')
    for g in (1, -1): p.box('Dark', (x - .24, y + g*.295 - .033, FLOOR + .635), (x + .13, y + g*.295 + .033, FLOOR + .685), dark, .016); p.rod('Dark', [(x - .26, y + g*.25, FLOOR + .655), (x - .22, y + g*.30, FLOOR + .655)], .022, 10, dark)


def saloon(p, head):
    x0, x1 = -CHEEK - .005, 8.245 if head else CHEEK + .005; f = flat((0, 0, FLOOR), (1, 0, 0), (0, 1, 0)); s = Skin(rect(x0, -1.236, x1, 1.236), f, 'Floor', '5298e4')
    for c in DOORS: s.put(ring(c, 0, .49, 56), 'Floor', 'f4f8fa', .0006)
    s.lay(p); ceiling(p, x0, x1, DOORS)
    for g in (1, -1):
        for c in WINDOWS: bay(p, g, c, chair=head and g < 0 and c > 4)
        for i, c in enumerate(DOORS): lintel(p, g, c); post(p, g, c - POST[0], 1, 'handle' if i % 2 else 'talk'); post(p, g, c + POST[0], -1, 'talk' if i % 2 else 'handle')
        cove(p, g, x0, x1, DOORS, [c + d for c in WINDOWS for d in (.35,)]); tail(p, g, -1)
        if head: wall(p, g, 6.975 + POST[1] - .01, 8.245)
        else: tail(p, g, 1)
    passage(p, -1)
    if head: cab(p)
    else: passage(p, 1)
