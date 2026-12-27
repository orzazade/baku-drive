"""Gənclik (1967): one flat hall with two rows of eight-sided columns that open into white funnels. x along the track, y = 0 the middle, z = 0 the platform. Sizes: README.md."""
import numpy as np
from math import cos, sin, tau, pi, sqrt, tan
from core import Part, lin, turn, shapes
import stations as st, shallow as sh, track
from stations import flat
from genclik_print import use, uv, GREENS, REDS

use()
BAY, ROW, COLS, END = 5.8, 1.95, 16, 4.6                # from column to column, row, columns in a row, what is left at both ends
TOP, FLATY, WALL = 5.30, 5.35, sh.WALL                  # ceiling, where it begins to bend down, wall behind the track
WTOP, CORN = 3.13, 3.36                                 # top of the stone, top of the cornice
APO = .32; CIR = APO/cos(pi/8)                          # column: middle to face, to corner
NECK, RIM = 2.66, 3.40                                  # where the capital begins and where its plate lies
WHITE, SHELL, REDG, BLACKG, PINK = 'f6f6f6', 'd9bfae', '9a4d45', '3a3d3e', 'd6b8a8'
FLOOR = sh.EDGE - .60


# ---- column
def column(name, stone, what):
    p = Part(name, what, seed=11 + len(name), limit=9000); r = p.r; zs = [(.0, .30), (.30, 1.16), (1.16, 2.04), (2.04, NECK - .22), (NECK - .22, NECK)]
    for k in range(8):          # eight faces in blocks, each in its own shade
        a0, a1 = (k - .5)*tau/8, (k + .5)*tau/8; P, Q = (CIR*cos(a0), CIR*sin(a0)), (CIR*cos(a1), CIR*sin(a1)); n = (cos(k*tau/8), sin(k*tau/8), 0); o = r.random(2)*2
        for i, (z0, z1) in enumerate(zs):
            t = lin(stone[int(r.integers(len(stone)))])*r.uniform(.90, 1.06); g = .003; w = 2*CIR*sin(pi/8)/2.4; p.oriented('MarbleGrey', [(*P, z0 + g*(i > 0)), (*Q, z0 + g*(i > 0)), (*Q, z1), (*P, z1)], [n]*4, [(o[0] + k*.3, z0/2.4 + o[1]), (o[0] + k*.3 + w, z0/2.4 + o[1]), (o[0] + k*.3 + w, z1/2.4 + o[1]), (o[0] + k*.3, z1/2.4 + o[1])], [(0, 1, 2), (0, 2, 3)], t)
            if i: p.oriented('Paint', [(*P, z0), (*Q, z0), (*Q, z0 + g), (*P, z0 + g)], [n]*4, [(0, 0), (1, 0), (1, .1), (0, .1)], [(0, 1, 2), (0, 2, 3)], '4c4a46')
    for k in range(8):
        for s in (1, -1):
            with p.at(turn(z=k*45)@np.diag([1., s, 1., 1.])): petal(p)
    e = [(.72, RIM), (.72, RIM + .035), (.755, RIM + .045), (.755, RIM + .095)]          # the plate: eight corners, a step in its edge
    for (r0, z0), (r1, z1) in zip(e[:-1], e[1:]):
        for k in range(8):
            a0, a1 = (k - .5)*tau/8, (k + .5)*tau/8; c = [(r0*cos(a0), r0*sin(a0), z0), (r0*cos(a1), r0*sin(a1), z0), (r1*cos(a1), r1*sin(a1), z1), (r1*cos(a0), r1*sin(a0), z1)]; m = k*tau/8; d = np.array([cos(m)*(z1 - z0), sin(m)*(z1 - z0), -(r1 - r0)]); flat(p, 'Paint', c, d if np.linalg.norm(d) else (0, 0, 1), SHELL)
    z = RIM + .095; f = shapes.circle(.29, 16); R8 = [(.755*cos((k - .5)*tau/8), .755*sin((k - .5)*tau/8)) for k in range(8)]
    for k in range(8): a, b = R8[k], R8[(k + 1) % 8]; u = lambda q, t: (q[0]*t, q[1]*t); flat(p, 'Paint', [(*u(a, .8), z), (*u(a, 1.), z), (*u(b, 1.), z), (*u(b, .8), z)], (0, 0, 1), SHELL); flat(p, 'Paint', [(*u(a, .36), z), (*u(a, .54), z), (*u(b, .54), z), (*u(b, .36), z)], (0, 0, 1), 'efe6e0'); flat(p, 'Lamp', [(*u(a, .54), z), (*u(a, .8), z), (*u(b, .8), z), (*u(b, .54), z)], (0, 0, 1))
    s = np.r_[0, .12, np.linspace(.25, 1, 13)]; prof = [(.27 + 1.15*q**3, z - .002 + (TOP - .03 - z)*q) for q in s] + [(1.445, TOP - .03), (1.445, TOP + .001)]; p.lathe('Paint', prof, 40, 'fbfbfb', sharp=50.); p.light((0, 0, z + .02), (1.15, 1.15), 19500, 4100, look=[0., 0., 1.]); p.hits_box((-CIR, -CIR, 0), (CIR, CIR, NECK)); p.hits_box((-.7, -.7, NECK), (.7, .7, TOP)); return p


def petal(p):
    """A sixteenth of the capital, face to the +x side, from the middle of the face (u = 0) to the corner (u = 1): a flaring shell with a pointed niche before the flat face."""
    s = np.linspace(0, 1, 11); z = NECK + (RIM - NECK)*s; RC, RM = CIR + (.70 - CIR)*s**2.6, APO + (.50 - APO)*s**3.; h = pi/8; C, Mi = np.stack([RC*cos(h), RC*sin(h), z], 1), np.stack([RM, 0*s, z], 1); line = lambda u, i: Mi[i]*(1 - u) + C[i]*u
    niche = np.array([.62*sqrt(max(0, 1 - max(0, (q - .32)/.40)**1.7)) if q < .72 else 0. for q in s]); j = int(np.argmax(niche <= 0)); inner = lambda u, i: np.array([APO - .02, u*CIR*sin(h), z[i]]); mid = np.array([3., .3, 1.6])
    def tri(P, tint, look=mid):
        P = np.asarray(P); n = np.cross(P[1] - P[0], P[2] - P[0]); L = np.linalg.norm(n)
        if L < 1e-9: return
        n = n/L; n = n*np.sign(n@(look - P.mean(0))); p.oriented('Paint', P, [n]*3, P[:, 1:], [(0, 1, 2)], tint)
    def quad(a, b, c, d, tint, look=mid): tri([a, b, c], tint, look); tri([a, c, d], tint, look)
    for i in range(10):
        a, b = niche[i], niche[i + 1]; U = lambda q: q + (1 - q)*np.linspace(0, 1, 4)
        for k in range(3): quad(line(U(a)[k], i), line(U(a)[k + 1], i), line(U(b)[k + 1], i + 1), line(U(b)[k], i + 1), SHELL)
        if a > 0:
            P = [inner(a, i), inner(b, i + 1)]; quad(line(a, i), P[0], P[1], line(b, i + 1), lin(SHELL)*.86, np.array([(line(a, i)[0] + APO)/2, 0., NECK + .15])); quad(inner(0, i), P[0], P[1], inner(0, i + 1), 'e9dcd2' if i else 'f3efea')
    o = np.array([.72*cos(h), .72*sin(h), RIM]); m = np.array([.72*cos(h), 0, RIM]); c, q = line(1, 10), line(0, 10); tri([q, c, o], lin(SHELL)*.9, np.array([.6, .1, 0.])); tri([q, o, m], lin(SHELL)*.9, np.array([.6, .1, 0.]))
    b = .012; Y = CIR*sin(h) - .012; p.box('Paint', (APO - .025, 0, NECK), (APO + .03, Y*.96, NECK + .085), 'efeae6', skip='xy')          # white band at the foot of the niche


# ---- hall
def floor(p, x0, x1, columns=()):
    """Red granite with black bands along the columns and across at each of them, pale rose at the edge."""
    r = p.r; tone = {'red': lambda: ('Granite', lin(('94504b', '864743', '9b5953', '7e4644')[int(r.integers(4))])*r.uniform(.80, 1.15)), 'black': lambda: ('Granite', lin(BLACKG)*r.uniform(.75, 1.15)), 'pink': lambda: ('Granite', lin(PINK)*r.uniform(1.0, 1.28))}
    cuts = np.unique(np.round(np.r_[x0, x1, *[(c - .235, c + .235) for c in columns]], 4)) if len(columns) else np.array([x0, x1])
    for a, b in zip(cuts[:-1], cuts[1:]):
        across = any(abs((a + b)/2 - c) < .1 for c in columns)
        for y0, y1, k, w, h in ((-1.44, 1.44, 'red', .95, .58), (1.44, 2.03, 'black', .9, .6), (2.03, 2.72, 'red', .9, .7), (2.72, 2.88, 'black', .9, .2), (2.88, FLOOR, 'pink', .45, .72)):
            k = 'black' if across and y0 < 2.5 else k
            for s in ((1,) if y0 < 0 else (1, -1)): st.lay(p, st.grid(a, b, *sorted((s*y0, s*y1)), w, h, .5 if k == 'red' else 0), 0., {}, lambda q, k=k: tone[k]())
    p.hits_box((x0, -FLOOR, -.3), (x1, FLOOR, 0))


def curve(n=9): t = np.linspace(0, pi/2, n); return [(FLATY + (WALL + .02 - FLATY)*cos(q), CORN + (TOP - CORN)*sin(q)) for q in t]


def ceiling(p, x0, x1):
    X = np.linspace(x0, x1, max(2, round((x1 - x0)/1.5) + 1)); Y = np.linspace(-FLATY, FLATY, 7); p.sheet('Paint', lambda a, b: np.stack([a, b, np.full_like(a, TOP)], -1), *np.meshgrid(X, Y), (0, 0, -1, 0), WHITE)
    for s in (1, -1): st.bow(p, 'Paint', [(s*y, z) for y, z in curve()], X, WHITE, toward=(-s, -1)); p.box('Paint', (x0, s*(FLATY - .05) - .025, TOP - .012), (x1, s*(FLATY - .05) + .025, TOP), 'ffffff', skip='ZxX')


def ribs(p, m, side):
    """The raised lines of the ceiling round the middle of a bay at x = m; side 1: the half towards +x, -1: towards -x."""
    w, d, t = .035, .022, 'd3d5d9'; b = lambda q, r_, o: p.bar('Paint', (m + side*q[0], q[1], TOP - d - o), (m + side*r_[0], r_[1], TOP - d - o), w, d - .001 + o, (0, 0, -1), t)
    for y in (0., 3.9, -3.9):
        for s in (1, -1):
            e = y + s*.83
            if abs(e) < FLATY - .3: b((0., e), (.76, y), 0. if s > 0 else .0012)
            f = y + s*1.06; b((.87, f), (1.86, y), .0024 if s > 0 else .0036) if abs(f) < FLATY - .3 else None
    for s in (1, -1): b((.87, s*1.06), (.87, s*2.84), .005)


def bay():
    p = Part('GenclikBay', 'One bay of the hall, 5.8 m, from half way between two columns to half way: floor, ceiling with its raised lines. The columns stand at x = 2.9, y = 1.95 and -1.95 and are pieces of their own', seed=1); p.length = BAY; floor(p, 0, BAY, (BAY/2,)); ceiling(p, 0, BAY); ribs(p, 0, 1); ribs(p, BAY, -1); return p


def end():
    p = Part('GenclikEnd', 'Last 4.6 m of the platform before the stairs; x = 0 fits the bays', seed=2); p.length = END; floor(p, 0, END, (BAY/2,)); ceiling(p, 0, END); ribs(p, 0, 1); return p


# ---- wall behind the track
def trackwall():
    """Stone over a dark red foot, on top the cornice of small pointed shells."""
    L = 6.; p = Part('GenclikWall', 'Six metres of the wall behind the track: rose-beige stone, cornice of thirty small shells', seed=3, limit=9000); p.length = L; track.wall_(p, L, 'foot'); X = np.linspace(0, L, 5); f = lambda y0, z0, y1, z1, mat, t, n: [flat(p, mat, [(a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1)], n, t) for a, b in zip(X[:-1], X[1:])]
    f(-.012, -.16, -.012, .22, 'Granite', '5a4340', (0, -1, 0)); f(-.012, .22, 0, .22, 'Granite', '5a4340', (0, 0, 1)); f(-.012, -.16, 0, -.16, 'Granite', '5a4340', (0, 0, -1)); f(0, .22, 0, WTOP, 'MarbleRose', 'ffffff', (0, -1, 0)); p.box('Paint', (0, -.004, WTOP - .30), (L, 0, WTOP - .293), '6b5238', skip='YxX')
    n = 30; w = L/n; Z0, H = WTOP + .012, CORN - .045 - WTOP - .012; front = lambda v: -(.028 + .10*(max(0., v - Z0)/H)**1.4); T = np.linspace(0, pi/2, 6)
    p.box('Paint', (0, -.03, WTOP), (L, 0, WTOP + .012), 'cdb29c', skip='YxX')
    for i in range(n):          # each shell: a white half round at the back, a funnel from it to a pointed arch in front, a rib between two arches
        c = (i + .5)*w
        for m in (1, -1):
            disc = [(c + m*.066*cos(t), -.004, Z0 + .092*sin(t)) for t in T]; arch = [(c + m*(w/2 - .007)*(1 - (k/5)**2.1), 0, Z0 + H*.94*(k/5)**.85) for k in range(6)]; arch = [(x, front(z), z) for x, _, z in arch]; mid = [tuple(.55*np.array(d) + .45*np.array(q) + [0, .018, 0]) for d, q in zip(disc, arch)]
            for k in range(5):
                for A, B, q in ((disc, mid, 'd9c4b4'), (mid, arch, 'e6d6c9')): O = np.array([A[k], B[k], B[k + 1], A[k + 1]]); v = np.array([c, -.2, Z0 + .02]) - O.mean(0); flat(p, 'Paint', [tuple(o) for o in O], v, q)
                flat(p, 'Paint', [(c, -.004, Z0), disc[k], disc[k + 1]], (0, -1, 0), 'fdfcf9'); a, b = arch[k], arch[k + 1]; flat(p, 'Paint', [a, (c + m*w/2, front(a[2]), a[2]), (c + m*w/2, front(b[2]), b[2]), b], (0, -1, -.3), 'eadbcf')
            a = arch[5]; flat(p, 'Paint', [a, (c + m*w/2, a[1], a[2]), (c + m*w/2, front(Z0 + H), Z0 + H), (c, front(Z0 + H), Z0 + H)], (0, -1, -.3), 'eadbcf')
    flat(p, 'Lamp', [(0, -.10, CORN + .003), (L, -.10, CORN + .003), (L, -.03, CORN + .003), (0, -.03, CORN + .003)], (0, 0, 1)); p.light((L/2, -.06, CORN + .03), (5.6, .06), 5200, 4300, look=[0., -.35, 1.])
    p.box('Paint', (0, -.15, CORN - .045), (L, .02, CORN), 'e3d0c0', skip='xX'); p.hits_box((0, 0, track.LOW), (L, .4, CORN)); return p


def name():
    """Seven bronze letters far apart; below them the two lines as small plates."""
    p = Part('GenclikName', 'The name on the wall behind the track in bronze letters, 4.6 m wide, and under it the stations of both lines on green and red plates. x = 0 is its middle, z = 0 the foot of the letters', seed=4, limit=6000)
    for i, c in enumerate('GƏNCLİK'): p.writing(c, (-1.95 + i*.68, 0, 0), .27, 'Metal', 'b07a44', .045)
    def plate(k, x, z, w=.40, h=.185): u = uv(k); p.box('Print', (x - w/2, -.018, z - h/2), (x + w/2, 0, z + h/2), faces={'y': (u, None, None)}, skip='Y')
    for i in range(10): plate(f'g{i}', -2.25 + i*.452, -.66); i and p.box('Paint', (-2.25 + (i - .5)*.452 - .025, -.012, -.70), (-2.25 + (i - .5)*.452 + .025, 0, -.62), '3a3842', skip='Y')
    for i in range(4): plate(f'r{i}', -2.25 + (i + 6)*.452, -.30)
    plate('kecid', -2.25 + 8*.452, -.48, .20, .12); return p


def seat():
    p = Part('GenclikSeat', 'Grey steel seat for two, back to back with another one beside a column, 1.0 m wide; it looks to -y', seed=5, limit=300); p.box('Paint', (-.5, -.42, .40), (.5, -.02, .45), 'b9bcbe', .01); p.box('Paint', (-.5, -.05, .45), (.5, 0, .86), 'c6c9cb', .01); [p.box('Paint', (x - .03, -.36, 0), (x + .03, -.06, .40), '3c3e40', skip='zZ') for x in (-.38, .38)]; p.hits_box((-.5, -.42, 0), (.5, 0, .86)); return p


GREYS = ('f4f7f8', 'e9eeef', 'fbfbf8', 'f1ebe5'); ROSES = ('f8e2d0', 'efd6c3', 'fbeee1', 'eadacf')
PIECES = {'GenclikBay': bay, 'GenclikEnd': end, 'GenclikColumn': lambda: column('GenclikColumn', GREYS, 'Column: eight-sided trunk of pale grey marble, capital of pointed niches, white funnel up to the ceiling; its lamps lie on the plate of the capital and shine up'), 'GenclikColumnRose': lambda: column('GenclikColumnRose', ROSES, 'The same column in rose-beige marble'), 'GenclikWall': trackwall, 'GenclikName': name, 'GenclikSeat': seat, **sh.mouths('GenclikMouth', 5.6, 'f0e6d8')}
