"""Every piece. The ones of the net come once for each style; names: style + piece. See lay.py for how they stand."""
from math import sin, cos, radians, pi, hypot
import numpy as np
from parts import *
import prints


def picture(p, mat_uv, x, z, w, h, side, d, tint='ffffff', mat='Print'):
    """A flat print on a side wall, d in front of it, upright, readable from inside."""
    y = side*(B - d); u0, v0, u1, v1 = prints.uv(mat_uv); a, b = (x - w/2, x + w/2) if side > 0 else (x + w/2, x - w/2)       # looking to the left wall, x runs to the right
    p.oriented(mat, [(a, y, z - h/2), (b, y, z - h/2), (b, y, z + h/2), (a, y, z + h/2)], [(0, -side, 0)]*4, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], [(0, 1, 2), (0, 2, 3)], tint)


def niche(p, x, side, k, lean=.17):
    """A picture on a slanting grey board that glows at two edges (Nəriman Nərimanov)."""
    y = side*B; f = side*(B - .06); z = 1.42; w, h = 1.1, .98; O = np.array([(x - w/2 - lean, z - h/2 - .06), (x + w/2 - .08, z - h/2 + .02), (x + w/2 + .06, z + h/2 - .10), (x - w/2 + .05, z + h/2 + .06)])
    if k % 2: O = np.array([(2*x - a, b) for a, b in O[::-1]])
    p.face('Stone', [(a, f, b) for a, b in O], (0, -side, 0), '6f6a66', uv=O/5); c = O.mean(0); lit = {2, 3} if not k % 2 else {0, 1} if k % 4 == 1 else {1, 2}
    for i in range(4):
        a, b = O[i], O[(i + 1) % 4]; m = np.array([b[1] - a[1], 0, a[0] - b[0]]); m = m*np.sign(m@np.array([(a + b)[0]/2 - c[0], 0, (a + b)[1]/2 - c[1]])); q = [(a[0], f, a[1]), (b[0], f, b[1]), (b[0], y, b[1]), (a[0], y, a[1])]
        if i in lit: p.face('Lamp', q, m); g = m/np.linalg.norm(m); mid = (a + b)/2; p.lamp((mid[0] + g[0]*.02, side*(B - .04), mid[1] + g[2]*.02), (float(np.linalg.norm(b - a)), .03), 6000, 220)
        else: p.face('Steel', q, m, '8a8a8c')
    fw, fh = .74, .62
    for (a, b, c1, d) in ((-fw/2, -fh/2, fw/2, -fh/2 + .035), (-fw/2, fh/2 - .035, fw/2, fh/2), (-fw/2, -fh/2 + .035, -fw/2 + .035, fh/2 - .035), (fw/2 - .035, -fh/2 + .035, fw/2, fh/2 - .035)):
        lo, hi = sorted((f, side*(B - .085))); p.box('Steel', (x + a, lo, z + b), (x + c1, hi, z + d), 'e4e4e2', skip='Y' if side > 0 else 'y')
    picture(p, f'film{k % 4 + 1}', x, z, fw - .07, fh - .07, side, .066)


def rug(p, x, side, k, w=1.5, h=1.98):
    """A carpet of our own drawing in a frame of pale stone (passages under the avenues)."""
    z = 1.24; lo, hi = sorted((side*B, side*(B - .05)))
    for a, b, c, d in ((-w/2 - .09, -h/2 - .09, w/2 + .09, -h/2), (-w/2 - .09, h/2, w/2 + .09, h/2 + .09), (-w/2 - .09, -h/2, -w/2, h/2), (w/2, -h/2, w/2 + .09, h/2)): p.box('Marble', (x + a, lo, z + b), (x + c, hi, z + d), 'efe9dd', skip='Y' if side > 0 else 'y')
    picture(p, f'carpet{k % 3 + 1}', x, z, w, h, side, .022)


def pilaster(p, x, st, wide=.40, out=.13):
    """A frame of white marble across the passage: two flat pillars and a beam."""
    for g in (1, -1): lo, hi = sorted((g*B, g*(B - out))); p.box('Marble', (x - wide/2, lo, 0), (x + wide/2, hi, H), 'e6e8ec', skip='zZ' + ('Y' if g > 0 else 'y')); y = g*(B - out/2); [(p.box('Steel', (min(x + s*wide/2, x + s*(wide/2 + .02)), y - .04, .75), (max(x + s*wide/2, x + s*(wide/2 + .02)), y + .04, 2.05), 'c9cacb', skip='X' if s < 0 else 'x'), p.face('Lamp', [(x + s*(wide/2 + .021), y - .03, .77), (x + s*(wide/2 + .021), y + .03, .77), (x + s*(wide/2 + .021), y + .03, 2.03), (x + s*(wide/2 + .021), y - .03, 2.03)], (s, 0, 0))) for s in (-1, 1)]; p.box('Granite', (x - wide/2 - .012, min(lo, lo + (g < 0)*0 - (g > 0)*.012), 0), (x + wide/2 + .012, max(hi, hi + (g < 0)*.012), .14), st.base, skip='z' + ('Y' if g > 0 else 'y'))
    p.box('White', (x - wide/2, -B + out, H - .16), (x + wide/2, B - out, H), 'f6f5f1', skip='ZyY')


def zigzag(st, k=0):
    """The dark way that wanders through the yellow floor. It enters and leaves every piece at the same tile."""
    way = [0, 0, 1, 1, 0, -1, -1, 0]
    def pick(i, j):
        c = way[i % 8]; j2 = j
        if j2 == c or (j2 == c - 1 and i % 2 == 0): return st.floor2
        if (i, j) in ((2 + k, 3), (6, -4), (5 - k, 3), (1, -4)): return st.floor2
    return pick


def bands(st, k=0):
    if st.name == 'Pale': return lambda i, j: st.floor2 if i % 8 == 0 else None
    return lambda i, j: st.floor2 if j in (-5, 4) else ('a9a8a2' if (i*7 + j*3 + k) % 11 == 0 else None)


def level(st, name, bays, seed, kind=0, wide=False):
    """A level stretch: `bays` metres of passage."""
    half = WIDE/2 if wide else B; p = Piece(st.name + name, f'{bays} m of level passage' + (', wide, with a row of columns' if wide else ''), seed=seed); L = float(bays); g0 = globals(); 
    if wide:
        for g in (1, -1): q = half - B; p.M.append(shapes.turn(at=(0, g*q, 0))); p.wall(g, 0, L, st); p.M.pop()
    else:
        for g in (1, -1): p.wall(g, 0, L, st)
    p.tiles([(0, -half), (L, -half), (L, half), (0, half)], st, size=(.5, .5), pick=zigzag(st, kind) if st.name == 'Sand' and not wide else bands(st, kind))
    if st.ribs: p.beams(0, bays, st, half)
    else:
        p.flat_ceiling([(0, -half), (L, -half), (L, half), (0, half)], st)
        for i in range(bays): p.box('Steel', (i + .5 - .004, -half, H - .006), (i + .5 + .004, half, H), 'c9c7c0', skip='ZyY')
    if bays == 4 and not wide:
        if st.ribs: p.tube_lamp(1.5 if kind == 0 else 2.5, .0, H + .42, warm=4300)
        else:
            for y in (-1.1, 1.1): p.tube_lamp(1.6, y, H + .005, 1.2, True, 4600, 1700); p.tube_lamp(3.2, y, H + .005, 1.2, True, 4600, 1700)
            pilaster(p, .3, st)
        if st.name == 'Sand':
            for g, x in ((1, 1.1), (-1, 2.9)) if kind == 0 else ((1, 2.6), (-1, 1.0)): niche(p, x, g, kind*2 + (g > 0))
        if st.name == 'Pale':
            for g in (1, -1): rug(p, 2.3, g, kind + (g > 0))
        if st.name == 'Grey' and kind == 0:
            lo, hi = B - .085, B; p.box('Steel', (1.0, lo, .95), (3.0, hi, 2.05), 'b4b6b8', skip='Y'); picture(p, 'poster1', 1.5, 1.5, .84, 1.0, 1, .087, mat='Print'); picture(p, 'poster2', 2.5, 1.5, .84, 1.0, 1, .087)
        drain(p, 3.2 if kind == 0 else .8, -.8, st)
        # a pipe with wires under the ceiling, boxes for the wires, a socket
        y = -(B - .035)
        if (kind == 1 or st.name == 'Grey') and st.ribs: p.rod('Steel', [(0, y, 2.405), (L, y, 2.405)], .014, 7, 'dcdcd8'); [p.box('Steel', (x - .012, -B, 2.385), (x + .012, y + .017, 2.425), 'b9b9b6', skip='y') for x in (.5, 1.5, 2.5, 3.5)]; p.box('White', (1.9, -B, 2.35), (2.02, -B + .055, 2.46), 'eceae4', skip='y')
        p.box('White', (3.55, B - .012, .42), (3.64, B, .51), 'f0efeb', skip='Y')
    if wide and bays == 4:
        column(p, 2., 0., st)
        for y in (-half/2, half/2): p.tube_lamp(1.5, y, H + .42 if st.ribs else H + .005, warm=4300)
        p.solid((1.68, -.32, 0), (2.32, .32, H))
    for g in (1, -1): p.solid((0, min(g*half, g*(half + .3)), 0), (L, max(g*half, g*(half + .3)), H))
    p.solid((0, -half, -.3), (L, half, 0)); return p


def column(p, x, y, st, a=.3):
    p.box('Granite', (x - a - .02, y - a - .02, 0), (x + a + .02, y + a + .02, .16), st.base, bevel=.008, skip='z'); w = .02
    for k, (t, n) in enumerate((((1, 0, 0), (0, -1, 0)), ((0, 1, 0), (1, 0, 0)), ((-1, 0, 0), (0, 1, 0)), ((0, -1, 0), (-1, 0, 0)))):
        o = np.array([x, y, 0]) - np.array(t)*a + np.array(n)*a; p.slabs(o, t, n, 2*a, .16, BAND, st, long=2*a, share=0, phase=0.); p.face('White', [o + np.array([0, 0, BAND]), o + np.array(t)*2*a + np.array([0, 0, BAND]), o + np.array(t)*2*a + np.array([0, 0, H]), o + np.array([0, 0, H])], n, st.ceiling)


def drain(p, x, y, st):
    """A small iron grating in the floor."""
    p.box('Steel', (x - .2, y - .15, 0), (x + .2, y + .15, .004), '55565a', skip='z'); [p.face('Steel', [(x - .17, y - .12 + .04*i, .0052), (x + .17, y - .12 + .04*i, .0052), (x + .17, y - .102 + .04*i, .0052), (x - .17, y - .102 + .04*i, .0052)], (0, 0, 1), '141416') for i in range(7)]


def floor_of(p, O, st, ring=False):
    """Floor of a joint: tiles, cut at its edges."""
    O = O if sum(a[0]*b[1] - a[1]*b[0] for a, b in zip(O, O[1:] + O[:1])) > 0 else O[::-1]; T = 1.3 if st.ground == 'Terrazzo' else 2.4
    def part(P, tint, k=1.): p.oriented('Granite' if st.ground == 'Terrazzo' else st.ground, [(x, y, 0) for x, y in P], [(0, 0, 1)]*len(P), np.asarray(P)/T, ears(P), np.clip(lin(tint)*k, 0, 1))
    if not ring: p.tiles(O, st); return
    a = O[(O.index((0, 0)) + 1) % 3]; b = O[(O.index((0, 0)) + 2) % 3]; at = lambda k: [(a[0]*k, a[1]*k), (b[0]*k, b[1]*k)]; last = [(0, 0)]        # rings of tiles round the middle: they meet, however the triangles are stretched
    for k, tint in ((.16, st.floor2), (.42, st.floor), (.50, st.floor2), (.86, st.floor), (.94, st.floor2), (1., st.floor)): q = at(k); part([*last, *q] if len(last) == 1 else [last[0], q[0], q[1], last[1]], tint); last = q


def arm(st, n): p = Piece(st.name + 'Arm', 'crossing: the triangle in front of one way', seed=n); O = [(0, 0), (B, -B), (B, B)]; floor_of(p, O, st, True); p.flat_ceiling(O, st); p.solid((.2, -B*.8, -.3), (B, B*.8, 0)); return p


def side(st, n, slim=False):
    w = .5 if slim else B; p = Piece(st.name + ('SideSlim' if slim else 'Side'), 'crossing: a triangle with a wall that fills the angle between two ways', seed=n); O = [(0, 0), (B, -w), (B, w)]; floor_of(p, O, st, True); p.flat_ceiling(O, st); plain_wall(p, (B, -w), (B, w), st, long=1. if slim else st.long); p.solid((B, -w, 0), (B + .3, w, H)); return p


def plain_wall(p, a, b, st, long=None):
    """A wall from a to b on the plan; the room lies to the left of the way."""
    a, b = np.array([*a, 0.]), np.array([*b, 0.]); L = np.linalg.norm(b - a); t = (b - a)/L; n = np.array([-t[1], t[0], 0]); up = np.array([0, 0, 1.]); q = lambda u, v: [a + up*u, b + up*u, b + up*v, a + up*v]
    p.face('Granite', q(0, .14), n, st.base); p.slabs(a, t, n, L, .14, BAND, st, long=long, mat=st.stone); p.face('White', q(BAND, H), n, st.ceiling)


def bend(st, k, n):
    b = radians(k/2); p = Piece(f'{st.name}Turn{k}', f'joint for a bend, built for {k} degrees', seed=n); A, C = (-W*sin(b), -W*cos(b)), (W*sin(b), -W*cos(b)); O = [(0, 0), A, (0, -2*W*cos(b)), C] if k == 90 else [(0, 0), A, C]; floor_of(p, O, st); p.flat_ceiling(O, st)
    if k == 90: plain_wall(p, A, O[2], st); plain_wall(p, O[2], C, st)
    else: plain_wall(p, A, C, st)
    if k > 30: p.tube_lamp(0, -W*.62, H + .005, .9, False, 4300, 2600)
    y = -2*W*cos(b) if k == 90 else -W*cos(b); p.solid((-W*sin(b), y - .3, 0), (W*sin(b), y if k < 90 else y + .3, H)); return p


def end(st, n):
    p = Piece(st.name + 'End', 'a passage that is closed', seed=n); plain_wall(p, (0, B), (0, -B), st) if False else plain_wall(p, (0, -B), (0, B), st); p.solid((0, -B, 0), (.3, B, H)); y = .55       # an iron door for the keepers
    for a, b, c, d in ((-y, 0, -y + .06, 2.08), (y - .06, 0, y, 2.08), (-y + .06, 2.02, y - .06, 2.08)): p.box('Steel', (-.03, a, b), (.0, c, d), '7a7d80', skip='Xz')
    p.box('Steel', (-.018, -y + .06, .0), (0, y - .06, 2.02), 'a7aaa8', skip='Xz'); p.box('Steel', (-.075, y - .2, 1.0), (-.055, y - .08, 1.02), 'c8c8c8'); p.box('Steel', (-.055, y - .1, .99), (-.018, y - .08, 1.03), 'c8c8c8', skip='X'); return p


def flight_in(st, n, k=10):
    """k steps. Ten have rails and a lamp, five a lamp; one and two are the small change between them."""
    p = Piece(st.name + 'FlightIn' + ('' if k == 10 else str(k)), {10: 'ten steps', 5: 'five steps', 2: 'two steps', 1: 'one step'}[k] + ' down under a ceiling', seed=n); l, h = .3*k, .15*k
    for g in (1, -1): p.wall(g, 0, l, st, slope=.5, share=0); p.face('Granite', [(0, g*B, -.17), (l, g*B, -.17 - h), (l, g*B, -h), (0, g*B, 0)], (0, -g, 0), st.base)
    toothed(p, 0, 0, st, k)
    p.steps(0, 0, st, n=k); p.flat_ceiling([(0, -B), (l, -B), (l, B), (0, B)], st, slope=.5)
    if k == 5: p.drawn('Lamp', [(-.1, H - .03), (.1, H - .03), (.1, H), (-.1, H)], [(.45, -.225), (1.05, -.525)], 'ffffff', (True, True), smooth=False); p.lamp((.75, 0, H - .425), (.6, .2), 4300, 1800)
    if k == 10: p.rail([(0, .9), (3, -.6)], st, caps=(True, True), brackets=[(.5, .65), (1.5, .15), (2.5, -.35)]); p.drawn('Lamp', [(-.1, H - .03), (.1, H - .03), (.1, H), (-.1, H)], [(1.2, -.6), (1.8, -.9)], 'ffffff', (True, True), smooth=False); p.lamp((1.5, 0, H - .8), (.6, .2), 4300, 1800)
    p.ramps.append(dict([('from', [0, 0, 0]), ('to', [round(l, 2), 0, -round(h, 2)]), ('width', W)])); return p


def flight(st, i, n):
    """Ten steps in the open, the i-th flight under the street."""
    p = Piece(f'{st.name}Flight{i}', f'ten steps in the open cutting, {["first", "second", "third"][i - 1]} flight under the street', seed=n); z = -1.5*(i - 1); p.trench(0, 3, z - 1.62, st); p.steps(0, z, st); p.rail([(0, z + .9), (3, z - .6)], st, brackets=[(.5, z + .65), (1.5, z + .15), (2.5, z - .35)])
    p.ramps.append(dict([('from', [0, 0, z]), ('to', [3, 0, z - 1.5]), ('width', W)])); toothed(p, 0, z, st)
    if st.name != 'Pale':
        for k in (1, 3, 5, 7, 9):
            for g in (1, -1): p.step_light(.3*k + .15 - .3 + .3, z - .15*(k + 1) + .27, g)
    return p


def toothed(p, x0, z0, st, n=10):
    """The foot of the wall over the steps: a strip of dark stone cut like the steps."""
    for g in (1, -1):
        lo, hi = sorted((g*B, g*(B - .014)))
        for i in range(n): p.box('Granite', (x0 + .3*i, lo, z0 - .15*(i + 1)), (x0 + .3*i + .3, hi, z0 - .15*(i + 1) + .27), st.base, skip='z' + ('Y' if g > 0 else 'y') + ('x' if i else '') )


def rest(st, i, n):
    p = Piece(f'{st.name}Rest{i}', 'landing in the open cutting', seed=n); z = -1.5*i; p.trench(0, REST, z - .1, st); p.crazy(0, REST, z, st); p.rail([(0, z + .9), (REST, z + .9)], st, brackets=[(.75, z + .9)]); p.solid((0, -B, z - .3), (REST, B, z)); 
    for g in (1, -1): lo, hi = sorted((g*B, g*(B - .014))); p.box('Granite', (0, lo, z), (REST, hi, z + .12), st.base, skip='zxX' + ('Y' if g > 0 else 'y'))
    return p


def front(st, i, n):
    """The foot of the stairs: the wall over the opening with its lamp, the iron grating, the first metre and a half under the ceiling."""
    p = Piece(f'{st.name}Front{i}', f'foot of the stairs {1.5*i} m under the street: wall over the opening, grating', seed=n); z = -1.5*i; X = FRONT; f = .25; bk = f + THICK; c = z + H
    p.trench(0, bk, c, st, share=0); h = p.hit[:]; p.hit.clear(); p.hole = [0., round(f + .1, 3), -B - .1, B + .1]
    for g in (1, -1): p.slabs((0, g*B, 0), (1, 0, 0), (0, -g, 0), f, z - .02, c, st, zero=TOP, share=0, tint=st.front); q = lambda a, b: [(f, g*B, z + a), (X, g*B, z + a), (X, g*B, z + b), (f, g*B, z + b)]; p.face('Granite', q(0, .14), (0, -g, 0), st.base); p.slabs((f, g*B, z), (1, 0, 0), (0, -g, 0), X - f, .14, BAND, st, share=0); p.face('White', q(BAND, H), (0, -g, 0), st.ceiling); p.solid((0, min(g*B, g*(B + .3)), z), (X, max(g*B, g*(B + .3)), TOP if False else c))
    p.slabs((f, B, 0), (0, -1, 0), (-1, 0, 0), W, c, TOP, st, share=0, tint=st.front); p.slabs((bk, -B, 0), (0, 1, 0), (1, 0, 0), W, max(-1.2, c), TOP, st, share=0, tint=st.front); a, b = f - .03, bk + .03
    O = [(a, TOP), (b, TOP), (b, TOP + CAP - .012), (b - .012, TOP + CAP), (a + .012, TOP + CAP), (a, TOP + CAP - .012)]; p.prism('Granite', O, -B + .03, B - .03, 'y', st.coping); p.flat_ceiling([(f, -B), (X, -B), (X, B), (f, B)], st, z=c)
    for g in (1, -1):       # the ends of the copings of the side walls
        lo, hi = sorted((g*(B - .03), g*(B + THICK + .03))); p.oriented('Granite', [(bk, y, zz) for y, zz in ((lo, TOP), (hi, TOP), (hi, TOP + CAP - .012), (hi - .012, TOP + CAP), (lo + .012, TOP + CAP), (lo, TOP + CAP - .012))], [(1, 0, 0)]*6, np.zeros((6, 2)), ears([(lo, TOP), (hi, TOP), (hi, TOP + CAP - .012), (hi - .012, TOP + CAP), (lo + .012, TOP + CAP), (lo, TOP + CAP - .012)]), st.coping); y0, y1 = sorted((g*B, g*(B + THICK))); p.slabs((bk, y0, 0), (0, 1, 0), (1, 0, 0), THICK, max(-1.2, c), TOP, st, share=0, tint=st.front, long=9.)
    p.solid((f, -B, c), (bk, B, TOP + CAP)); p.hit += [dict(middle=q['middle'], size=q['size']) for q in h]; p.solid((0, -B, z - .3), (X, B, z))
    # floor: a strip of granite, then the grating in its frame
    p.face('Granite', [(0, -B, z), (f, -B, z), (f, B, z), (0, B, z)], (0, 0, 1), st.step); gx0, gx1, gy = f, 1.4, B - .35; [p.tiles(q, st, z) for q in ([(f, -B), (X, -B), (X, -gy), (f, -gy)], [(f, gy), (X, gy), (X, B), (f, B)], [(gx1, -gy), (X, -gy), (X, gy), (gx1, gy)])]
    p.face('Steel', [(gx0, -gy, z - .03), (gx1, -gy, z - .03), (gx1, gy, z - .03), (gx0, gy, z - .03)], (0, 0, 1), '08080a')
    for q, l in (([(gx0, -gy), (gx1, -gy)], (0, 1, 0)), ([(gx0, gy), (gx1, gy)], (0, -1, 0)), ([(gx0, -gy), (gx0, gy)], (1, 0, 0)), ([(gx1, -gy), (gx1, gy)], (-1, 0, 0))): p.face('Steel', [(*q[0], z - .03), (*q[1], z - .03), (*q[1], z), (*q[0], z)], l, '6a6b6e')
    m = 4; ww = 2*gy/m
    for k in range(m):
        y0 = -gy + k*ww; p.box('Steel', (gx0, y0 - (.03 if k else 0), z - .028), (gx1, y0 + .03, z + .001), 'a9abad', skip='z' + ('' if k else 'y') + 'xX')
        for v in np.arange(y0 + .055, y0 + ww - .035, .034): p.box('Steel', (gx0, v - .006, z - .025), (gx1, v + .006, z - .002), '77797d', skip='zxX')
    p.box('Steel', (gx0, gy - .03, z - .028), (gx1, gy, z + .001), 'a9abad', skip='zxXY')
    for u in np.arange(gx0 + .1, gx1, .1): p.box('Steel', (u - .006, -gy + .03, z - .024), (u + .006, gy - .03, z - .004), '77797d', skip='zyY')
    # rail ends, the lamp on the wall
    p.rail([(0, z + .9), (.5, z + .9)], st, caps=(False, True), brackets=[(.3, z + .9)]); y = 1.15; p.box('Steel', (f - .10, -y, TOP - .16), (f, y, TOP - .09), 'd9d9d6', skip='X'); p.face('Lamp', [(f - .09, -y + .01, TOP - .161), (f - .01, -y + .01, TOP - .161), (f - .01, y - .01, TOP - .161), (f - .09, y - .01, TOP - .161)], (0, 0, -1)); p.lamp((f - .06, 0, TOP - .18), (.07, 2*y), 4500, 3400)
    return p


def hub_lamp(): p = Piece('HubLamp', 'lamp in the middle of a crossing', seed=3); p.box('Steel', (-.62, -.62, H - .05), (.62, .62, H), 'ecebe7', skip='Z'); p.face('Lamp', [(-.58, -.58, H - .0505), (.58, -.58, H - .0505), (.58, .58, H - .0505), (-.58, .58, H - .0505)], (0, 0, -1)); p.lamp((0, 0, H - .07), (1.1, 1.1), 4300, 4200); return p


def mouth(st, n):
    """What closes the open cutting at the street: a doorstep of granite, two end posts."""
    p = Piece(st.name + 'Mouth', 'upper end of the open stairs: doorstep and two posts', seed=n); y = B + THICK/2
    for g in (1, -1):
        a, b = sorted((g*(B - .04), g*(B + THICK + .04))); p.box('Stone', (-.46, a, -1.2), (.0, b, TOP + .06), st.front, bevel=.006, skip='zX'); p.box('Granite', (-.50, a - .04, TOP + .06), (.02, b + .04, TOP + .06 + CAP), st.coping, bevel=.012); p.solid((-.5, a, -1.2), (0, b, TOP + .16)); p.face('Stone', [(0, a, -1.2), (0, b, -1.2), (0, b, TOP + .06), (0, a, TOP + .06)], (1, 0, 0), st.front); p.box('Granite', (-.468, a - .008, -1.2), (.0, b + .008, .14), st.base, bevel=.004, skip='zX')
    p.face('Granite', [(-.46, -B + .04, .012), (0, -B + .04, .012), (0, B - .04, .012), (-.46, B - .04, .012)], (0, 0, 1), st.step); p.face('Granite', [(-.46, -B + .04, .012), (-.46, B - .04, .012), (-.46, B - .04, -.3), (-.46, -B + .04, -.3)], (-1, 0, 0), st.step)
    p.face('Granite', [(0, -B, -.001), (0, B, -.001), (0, B, .012), (0, -B, .012)], (1, 0, 0), st.step)
    for k in range(int((W - .1)/.36)):       # studs for the blind
        for q in range(4): p.box('Granite', (-.40 + .09*q, -B + .09 + .36*k, .012), (-.365 + .09*q, -B + .39 + .36*k, .017), 'c9a63a', skip='z')
    p.rail([(-.3, .9), (0, .9)], st, caps=(True, False), brackets=[(-.2, .9)]); return p


def door(st, n):
    """The doors to the hall: a wall of steel frames with five swing doors, glass over them."""
    p = Piece(st.name + 'DoorToHall', 'five swing doors to the hall of the metro', seed=n); x = .06; d = .035; zt = 2.12; N = 5; w = (W - .24)/N
    for g in (1, -1): lo, hi = sorted((g*B, g*(B - .12))); p.box('Steel', (x - .05, lo, 0), (x + .05, hi, H), 'b9bcbf', skip='zZ' + ('Y' if g > 0 else 'y'))
    p.box('Steel', (x - .05, -B + .12, zt), (x + .05, B - .12, zt + .07), 'b9bcbf', skip='yY'); p.box('Steel', (x - .05, -B + .12, H - .05), (x + .05, B - .12, H), 'b9bcbf', skip='ZyY')
    for g in (1, -1): q = [(0, g*B, 0), (.12, g*B, 0), (.12, g*B, H), (0, g*B, H)]; p.face('Granite', q, (0, -g, 0), st.base)
    p.face('Granite', [(0, -B, 0), (.12, -B, 0), (.12, B, 0), (0, B, 0)], (0, 0, 1), '4c4d50'); p.face('White', [(0, -B, H), (.12, -B, H), (.12, B, H), (0, B, H)], (0, 0, -1), st.ceiling)
    for k in range(N):
        a, b = -B + .12 + k*w, -B + .12 + (k + 1)*w
        if k: p.box('Steel', (x - .05, a - .03, 0), (x + .05, a + .03, zt), '9ea1a4', skip='zZ'); p.box('Steel', (x - .03, a - .02, zt + .07), (x + .03, a + .02, H - .05), '9ea1a4', skip='zZ')
        l, r = a + (.034 if k else .004), b - (.034 if k < N - 1 else .004); e = .075
        for u, v, m, t in ((l, .012, l + e, zt - .008), (r - e, .012, r, zt - .008), (l + e, .012, r - e, .20), (l + e, zt - .09, r - e, zt - .008)): p.box('Steel', (x - d/2, u, v), (x + d/2, m, t), 'd3d5d7')
        for X, g in ((x - .004, -1), (x + .004, 1)): p.face('Glass', [(X, l + e, .20), (X, r - e, .20), (X, r - e, zt - .09), (X, l + e, zt - .09)], (g, 0, 0)); p.face('Glass', [(X, a + (.02 if k else 0), zt + .07), (X, b - (.02 if k < N - 1 else 0), zt + .07), (X, b - (.02 if k < N - 1 else 0), H - .05), (X, a + (.02 if k else 0), H - .05)], (g, 0, 0))
        u0, v0, u1, v1 = prints.uv('push'); y0, y1 = l + e, r - e; p.oriented('Print', [(x - .0055, y1, 1.42), (x - .0055, y0, 1.42), (x - .0055, y0, 1.56), (x - .0055, y1, 1.56)], [(-1, 0, 0)]*4, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], [(0, 1, 2), (0, 2, 3)], 'ffffff')
        for s in (-1, 1): X = x + s*(d/2 + .045); y = r - e/2; p.rod('Steel', [(x + s*d/2, y, .92), (X, y, .94), (X, y, 1.28), (x + s*d/2, y, 1.30)], .011, 7, 'e2e3e4')
    p.solid((0, -B, 0), (.12, B, H)); return p


def behind(st, n):
    """A metre and a half of a lit hall, for behind the doors as long as no hall is built there."""
    p = Piece('HallBehind', 'a metre and a half of lit hall behind the doors, where no hall is built yet', seed=n); p.M.append(shapes.turn(at=(.12, 0, 0)))
    for g in (1, -1): p.wall(g, 0, 1.5, st, share=0)
    p.tiles([(0, -B), (1.5, -B), (1.5, B), (0, B)], st); p.beams(0, 1, st); p.flat_ceiling([(1, -B), (1.5, -B), (1.5, B), (1, B)], st); p.M.pop(); q = shapes.turn(at=(1.62, 0, 0)); p.M.append(q); plain_wall(p, (0, -B), (0, B), st); p.M.pop()
    for y in (-1.5, -.75, 0, .75, 1.5): p.box('Steel', (.75, y - .1, 0), (1.45, y + .1, 1.0), 'c9cbcd', bevel=.03, skip='z'); p.box('Print', (.8, y - .06, 1.0), (.96, y + .06, 1.006), 'ffffff', skip='z', faces={'Z': (prints.uv('exit'), None, None)})
    p.tube_lamp(.62, 0, H + .42, warm=3600, lumen=5200); return p


def net_pieces():
    n = 100
    for st in STYLES:
        for name, bays, kind, wide in (('Passage', 4, 0, False), ('PassageB', 4, 1, False), ('Short', 1, 0, False), ('PassageWide', 4, 0, True), ('ShortWide', 1, 0, True)):
            n += 1
            yield lambda st=st, a=(name, bays, n, kind, wide): level(st, *a)
        for f in (arm, side, lambda s, m: side(s, m, True), *(lambda s, m, k=k: bend(s, k, m) for k in (30, 60, 90)), end, flight_in, *(lambda s, m, i=i: flight(s, i, m) for i in (1, 2, 3)), lambda s, m: rest(s, 1, m), *(lambda s, m, i=i: front(s, i, m) for i in (2, 3)), mouth, door): n += 1; yield lambda f=f, st=st, n=n: f(st, n)
    for st in STYLES:           # after all others: the numbers they are drawn with stay as they were
        for k in (5, 2, 1): n += 1; yield lambda st=st, n=n, k=k: flight_in(st, n, k)
    yield hub_lamp; yield lambda: behind(STYLES[0], 7)
