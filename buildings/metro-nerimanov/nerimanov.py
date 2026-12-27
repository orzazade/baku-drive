"""Nəriman Nərimanov (1967): a flat pale ceiling full of small lamps on two rows of glazed columns that open like flowers, white shells over the tracks. x along the track, y = 0 the middle, z = 0 the platform. Sizes: README.md."""
import numpy as np
from math import cos, sin, tau, pi, sqrt
from core import Part, lin, turn, shapes
import stations as st, shallow as sh, track
from stations import flat
from nerimanov_print import use, uv, COURSES, FOOT, HIGH

use()
BAY, ROW, COLS, END = 5.6, 1.95, 17, 3.4                # from column to column, row, columns in a row, what is left at both ends
TOP, IN, OUT, WALL = 5.30, 3.84, 4.36, sh.WALL          # ceiling; the ribbed strip at its edge from y = IN to OUT; wall behind the track
CORN = 3.30                                             # top of the cornice, foot of the shells
SHELL, SAG = BAY/2, .13                                 # length of a shell along the track, how deep it is
R0, R1, NECK, FOOTZ = .275, .335, 4.15, .14             # column: radius at the foot and at the neck, height of the neck and of the white foot
FLOOR, PALE, ZIG = sh.EDGE - .60, 3.33, 3.24            # floor of the piece; where the pale edge begins; how far the white lines swing out
GOLD, PETAL, VIOLET, LINE = 'd8b25a', 'c9a452', '7b7786', 'f2efea'


# ---- column
def column():
    p = Part('NerimanovColumn', 'Column of glazed ceramic: twenty rounded staves from foot to neck with a joint half way, white foot on a white eight-sided plate, capital of three rows of twenty petals, dark plate under the ceiling', seed=11, limit=9000); r = p.r; n = 20; w = tau/n; rad = lambda z: R0 + (R1 - R0)*z/NECK; V = np.linspace(-1, 1, 5)
    O = shapes.circle(.43, 8); [flat(p, 'Granite', [(0, 0, .006), (*O[k], .006), (*O[(k + 1) % 8], .006)], (0, 0, 1), 'f2efe9') for k in range(8)]
    for k in range(12): a, b = k*tau/12, (k + 1)*tau/12; q = R0 + .004; flat(p, 'MarbleWhite', [(q*cos(a), q*sin(a), .006), (q*cos(b), q*sin(b), .006), (q*cos(b), q*sin(b), FOOTZ), (q*cos(a), q*sin(a), FOOTZ)], (cos((a + b)/2), sin((a + b)/2), 0), lin('e9ebe4')*r.uniform(.85, 1.05)); flat(p, 'MarbleWhite', [(q*cos(a), q*sin(a), FOOTZ), (q*cos(b), q*sin(b), FOOTZ), ((q - .05)*cos(b), (q - .05)*sin(b), FOOTZ), ((q - .05)*cos(a), (q - .05)*sin(a), FOOTZ)], (0, 0, 1), 'b9b8a8')
    shade = np.array([.50, .97, 1.05, .97, .50])[None, :, None]
    for k in range(n):
        o = r.random(2)
        for z0, z1 in ((FOOTZ, 2.147), (2.153, NECK)):
            f = lambda v, z, k=k: np.stack([(rad(z) - .020*v*v)*np.cos((k + .5*v)*w), (rad(z) - .020*v*v)*np.sin((k + .5*v)*w), z], -1); B, A = np.meshgrid(V, [z0, z1]); p.sheet('Glaze', f, B, A, (cos(k*w), sin(k*w), 0, 0), None, lambda v, z: np.stack([k*.107 + v*.04 + o[0], z/1.6 + o[1]], 2), tints=np.repeat(shade, 2, 0)*lin(GOLD)*r.uniform(.86, 1.10)*np.array([r.uniform(.92, 1.0), 1., r.uniform(.8, 1.05)]))
    p.lathe('Paint', [(rad(2.15) - .012, 2.146), (rad(2.15) - .012, 2.154)], 20, '4a3a1c')
    tier(p, 0., [(R1 - .004, NECK - .01), (.355, 4.32), (.395, 4.50), (.475, 4.66)], GOLD, .020); tier(p, .5, [(.40, 4.52), (.47, 4.70), (.60, 4.84), (.81, 4.97)], PETAL, .026); tier(p, 0., [(.66, 4.93), (.78, 5.005), (.95, 5.08), (1.145, 5.145)], 'b8954a', .030)
    p.lathe('Glaze', [(.70, 5.10), (1.17, 5.172), (1.215, 5.172), (1.235, 5.19), (1.235, TOP + .001)], 40, '8f733c', sharp=40.); p.lathe('Glaze', [(.30, NECK + .1), (.36, 4.52), (.46, 4.72), (.74, 4.99)], 20, '5a4826')
    p.hits_box((-R1, -R1, 0), (R1, R1, NECK)); p.hits_box((-.8, -.8, NECK + .5), (.8, .8, TOP)); return p


def tier(p, off, prof, tint, bulge):
    """One row of twenty petals along a line of (radius, z) from their foot to their round tip."""
    n = 20; w = tau/n; P = np.array(prof); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; L /= L[-1]; f = min(.6, P[-1, 0]*w*.49/np.hypot(*np.diff(P, axis=0).T).sum()); T = np.r_[0, (1 - f)*.5, 1 - f, 1 - f + f*np.array([.40, .68, .87, .97, 1.])]; V = np.linspace(-1, 1, 5)
    r_, z_ = np.interp(T, L, P[:, 0]), np.interp(T, L, P[:, 1]); wide = np.where(T <= 1 - f, 1., np.sqrt(np.clip(1 - ((T - 1 + f)/f)**2, 0, 1))); g = np.gradient(P, axis=0); g = np.array([np.interp(T, L, g[:, i]) for i in (0, 1)]).T; g /= np.linalg.norm(g, axis=1)[:, None]; nx, nz = g[:, 1], -g[:, 0]; shade = np.array([.58, .98, 1.06, .98, .58])
    for k in range(n):
        a = (k + off)*w; Q = np.zeros((8, 5, 3)); C = np.zeros((8, 5, 3)); q = lin(tint)*p.r.uniform(.84, 1.12)*np.array([1., p.r.uniform(.94, 1.04), p.r.uniform(.8, 1.1)])
        for j, v in enumerate(V): b = bulge*(1 - v*v)*np.minimum(1, 1.6 - T*.8); b[-1] = bulge*.4; rr = r_ + nx*b; an = a + v*wide*w*.49; Q[:, j] = np.stack([rr*np.cos(an), rr*np.sin(an), z_ + nz*b], 1); C[:, j] = q[None]*(shade[j]*(1 - .22*T**3))[:, None]
        i = np.arange(7)[:, None]*5 + np.arange(4)[None]; F = np.concatenate([np.stack([i, i + 1, i + 6], -1).reshape(-1, 3), np.stack([i, i + 6, i + 5], -1).reshape(-1, 3)]); X = Q.reshape(-1, 3); m = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); keep = np.linalg.norm(m, axis=1) > 1e-8; F, m = F[keep], m[keep]; c = X[F].mean(1); out = np.stack([np.cos(a)*np.ones(len(c))*.6, np.sin(a)*np.ones(len(c))*.6, -np.ones(len(c))*.8], 1); 
        if (m*out).sum() < 0: F, m = F[:, ::-1], -m
        p.add('Glaze', X, shapes.weldnormals(X, F, m), np.stack([X[:, 1]*.9 + k*.13, X[:, 2]*.9 + X[:, 0]*.9], 1), F, C.reshape(-1, 3))
        for j in range(3, 7):          # the lip round the tip
            for s in (0, 4):
                A, B = Q[j, s], Q[j + 1, s]; up = np.array([-.012*cos(a), -.012*sin(a), .022]); d = (Q[j, s] + Q[j + 1, s])/2 - Q[4, 2]; flat(p, 'Glaze', [tuple(A), tuple(B), tuple(B + up), tuple(A + up)], tuple(d/np.linalg.norm(d)), lin(tint)*.6) if np.linalg.norm(B - A) > .004 else None


# ---- hall
def floor(p, x0, x1):
    """Violet-grey granite, white lines that cross at every pair of columns and swing out to the pale edge."""
    r = p.r; g = st.grid(x0, x1, -PALE, PALE, .93, .555, .5); X = (0., BAY)
    for s in (1, -1): g = st.stripe(g, (X[0], -s*ZIG), (X[1], s*ZIG), .15, 'line')
    st.lay(p, g, 0., {'line': ('Paint', lambda: lin(LINE)*r.uniform(.90, 1.02))}, lambda k: ('Granite', lin((VIOLET, '6c6976', '7e7a85', '726c78')[int(r.integers(4))])*r.uniform(.86, 1.08)))
    for s in (1, -1): st.lay(p, st.grid(x0, x1, *sorted((s*PALE, s*FLOOR)), .60, .30, 0), 0., {}, lambda k: ('Granite', lin('efebe6')*r.uniform(.88, 1.08)))
    p.hits_box((x0, -FLOOR, -.3), (x1, FLOOR, 0))


def ceiling(p, x0, x1, columns=()):
    """The flat middle with its lamps, the ribbed strip at both edges with hidden lamps behind it, the shells."""
    X = np.linspace(x0, x1, max(2, round((x1 - x0)/1.4) + 1)); Y = np.linspace(-IN, IN, 7); p.sheet('Paint', lambda a, b: np.stack([a, b, np.full_like(a, TOP)], -1), *np.meshgrid(X, Y), (0, 0, -1, 0), 'f1f3fc'); L = x1 - x0; r = p.r
    for x in np.arange(BAY/12, x1, BAY/6):
        for y in (-3.5, -2.5, -1.5, -.5, .5, 1.5, 2.5, 3.5):
            if any((x - c)**2 + (abs(y) - ROW)**2 < 1.38**2 for c in columns): continue
            O, I = shapes.circle(.125, 10, x, y), shapes.circle(.092, 10, x, y); [flat(p, 'Paint', [(*O[k], TOP - .012), (*O[(k + 1) % 10], TOP - .012), (*I[(k + 1) % 10], TOP - .005), (*I[k], TOP - .005)], (0, 0, -1), 'f4f4f4') for k in range(10)]; [flat(p, 'Lamp', [(x, y, TOP - .005), (*I[k], TOP - .005), (*I[(k + 1) % 10], TOP - .005)], (0, 0, -1)) for k in range(10)]
    p.light(((x0 + x1)/2, 0, TOP - .03), (L - .6, 6.6), 3300*L, 5000)
    for s in (1, -1):
        a, b = np.array([s*IN, TOP - .02]), np.array([s*OUT, TOP - .13]); n = np.array([0, (b - a)[1], -(b - a)[0]]); n = n/np.linalg.norm(n); n *= -np.sign(n[2]); up = OUT + .05
        for u, v in zip(X[:-1], X[1:]): flat(p, 'Paint', [(u, *a), (v, *a), (v, *b), (u, *b)], n, '4a3a26'); flat(p, 'Paint', [(u, s*IN, TOP), (v, s*IN, TOP), (v, *a), (u, *a)], (0, -s, 0), '3a2e20'); flat(p, 'Paint', [(u, *b), (v, *b), (v, s*OUT, TOP + .06), (u, s*OUT, TOP + .06)], (0, s, 0), 'd8d2c8'); flat(p, 'Lamp', [(u, s*OUT, TOP + .06), (v, s*OUT, TOP + .06), (v, s*up, TOP + .06), (u, s*up, TOP + .06)], (0, 0, -1))
        k = max(1, round(L/.112)); d = L/k
        for i in range(k):          # laths across
            u, v = x0 + i*d + .012, x0 + (i + 1)*d - .022; q = lin(('a68a5c', '997e52', 'b29464')[i % 3])*r.uniform(.88, 1.08); o = n*.022; A, B = np.array([0, *a]), np.array([0, *b]); e = np.array([1., 0, 0]); flat(p, 'Paint', [tuple(A + e*u + o), tuple(A + e*v + o), tuple(B + e*v + o), tuple(B + e*u + o)], n, q); [flat(p, 'Paint', [tuple(A + e*w), tuple(B + e*w), tuple(B + e*w + o), tuple(A + e*w + o)], (g, 0, 0), q*.6) for w, g in ((u, -1), (v, 1))]
        p.light(((x0 + x1)/2, s*(OUT + .05), TOP + .03), (L - .3, .05), 2100*L, 4300, look=[0., s*1., -.45])
        u = x0
        while u < x1 - 1e-6: v = min(u + SHELL, x1); shell(p, s, u, v, up); u = v


def shell(p, s, u, v, up):
    """One shell between the ribbed strip and the cornice, hollow along the track, with a thin rib at both ends (half of it belongs to the neighbour)."""
    T = np.linspace(0, pi/2, 11); y = lambda t: up + (WALL + .02 - up)*np.sin(t); z = lambda t: CORN + (TOP + .06 - CORN)*np.clip(np.cos(t), 0, 1)**.9; U = np.linspace(u, v, 9 if v - u > 1 else 3); deep = SAG*min(1., (v - u)/SHELL)
    def f(a, t): h = np.clip((a - u)/(v - u), 0, 1); d = deep*(1 - (2*h - 1)**2)*np.minimum(1, np.minimum(6*t, 6*(pi/2 - t))/1.); return np.stack([a, s*(y(t) + d*np.sin(t)), z(t) + d*np.cos(t)], -1)
    p.sheet('Paint', f, *np.meshgrid(U, T), (0, -s, -1, 0), 'f7f6f4'); w, h = .028, .045
    for a, g in ((u, 1), (v, -1)):
        E = [np.array([(0, s*(y(t) - k*sin(t)), z(t) - k*cos(t)) for t in T]) for k in (0., h)]; e = np.array([1., 0, 0])
        for i in range(10):
            m = np.array([0, -s*sin((T[i] + T[i + 1])/2), -cos((T[i] + T[i + 1])/2)]); q = [E[1][i] + e*a, E[1][i + 1] + e*a, E[1][i + 1] + e*(a + g*w), E[1][i] + e*(a + g*w)]; flat(p, 'Paint', [tuple(c) for c in q], m, 'f1efec'); q = [E[0][i] + e*(a + g*w), E[0][i + 1] + e*(a + g*w), E[1][i + 1] + e*(a + g*w), E[1][i] + e*(a + g*w)]; flat(p, 'Paint', [tuple(c + (m*-.05 if j < 2 else 0)) for j, c in enumerate(q)], (g, 0, 0), '9c9a99')


def bay():
    p = Part('NerimanovBay', 'One bay of the hall, 5.6 m, from half way between two columns to half way: floor with its crossing lines, ceiling with forty lamps, ribbed strips, two shells on each side. The columns stand at x = 2.8, y = 1.95 and -1.95 and are pieces of their own', seed=1); p.length = BAY; floor(p, 0, BAY); ceiling(p, 0, BAY, (BAY/2,)); return p


def end():
    p = Part('NerimanovEnd', 'Last 3.4 m of the platform before the stairs; x = 0 fits the bays', seed=2); p.length = END; floor(p, 0, END); ceiling(p, 0, END); return p


# ---- wall behind the track
def trackwall():
    """White marble over a black base, on top the golden cornice of small half round scales."""
    L = 6.; p = Part('NerimanovWall', 'Six metres of the wall behind the track: black granite below the platform, white marble, golden cornice of sixty scales', seed=3, limit=9000); p.length = L; r = p.r; X = np.linspace(0, L, 5); LOW = track.LOW
    f = lambda y0, z0, y1, z1, mat, t, n: [flat(p, mat, [(a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1)], n, t) for a, b in zip(X[:-1], X[1:])]; p.sheet('MarbleWhite', lambda a, b: np.stack([a, 0*a, b], -1), *np.meshgrid(X, [FOOT, HIGH]), (0, -1, 0, 0), 'ffffff', lambda a, b: np.stack([a/3.15, (b - FOOT)/3.15], 2))
    f(0, -.98, 0, LOW, 'Concrete', '37332f', (0, -1, 0)); f(-.016, FOOT, 0, FOOT, 'Granite', '2c2d30', (0, 0, 1)); f(-.016, -.98, 0, -.98, 'Granite', '2c2d30', (0, 0, -1)); f(-.0085, -.98, -.0085, FOOT, 'Paint', '55555a', (0, -1, 0))
    for j, (a, b) in enumerate(((-.98, -.54), (-.54, FOOT))):          # black slabs with open joints
        c = np.unique(np.r_[0, np.arange(.45*(j % 2) + .9, L - .2, .9), L]); [flat(p, 'Granite', [(u + .003, -.016, a + .003), (v - .003, -.016, a + .003), (v - .003, -.016, b - .003), (u + .003, -.016, b - .003)], (0, -1, 0), lin('3e3f45')*r.uniform(.75, 1.35)) for u, v in zip(c[:-1], c[1:])]
    Z0, Z1 = HIGH, CORN; p.box('Glaze', (0, -.075, Z0), (L, 0, Z0 + .022), 'c99a34', skip='xXY'); p.box('Glaze', (0, -.115, Z1 - .03), (L, .02, Z1), 'c99a34', skip='xX'); f(-.02, Z0 + .022, -.02, Z1 - .03, 'Paint', '3b2c12', (0, -1, 0)); n = 60; w = L/n; h0, h1 = Z0 + .024, Z1 - .075
    for i in range(n):          # half round scales with a hollow brown top
        c = (i + .5)*w; q = np.linspace(-pi/2, pi/2, 6); P = [(c + .043*sin(t), -.022 - .046*cos(t)) for t in q]; tone = lin('f3c43c')*r.uniform(.85, 1.1)
        for a, b, u, v in zip(P[:-1], P[1:], q[:-1], q[1:]): flat(p, 'Glaze', [(*a, h0), (*b, h0), (*b, h1), (*a, h1)], (sin((u + v)/2), -cos((u + v)/2), 0), tone*(.62 + .4*cos((u + v)/2))); flat(p, 'Paint', [(*a, h1), (*b, h1), (c + (b[0] - c)*.55, -.021, h1 + .036), (c + (a[0] - c)*.55, -.021, h1 + .036)], (0, -.6, .8), '7a5a30')
    p.hits_box((0, 0, LOW), (L, .4, CORN)); return p


def name(k, what):
    """Golden letters in two lines on one grid; under them the stations of the way this track goes."""
    p = Part(k, f'The name on the wall behind the track in golden letters, two lines, 4.4 m wide, and under it {what}. x = 0 is its middle, z = 0 the foot of the lower line', seed=4, limit=6000); D = .51
    for i, c in enumerate('NƏRİMANOV'): p.writing(c, ((i - 4)*D, 0, 0), .245, 'Metal', 'd9ac3c', .045)
    for i, c in enumerate('NƏRİMAN'): p.writing(c, ((i - 3)*D, 0, .325), .245, 'Metal', 'd9ac3c', .045)
    def plate(q, x, z, w=.312, h=.19): u = uv(q); p.box('Print', (x - w/2, -.018, z - h/2), (x + w/2, 0, z + h/2), faces={'y': (u, None, None)}, skip='Y')
    def row(q, n, x, z): [plate(f'{q}{i}', x + i*.345, z) for i in range(n)]; [p.box('Paint', (x + (i - .5)*.345 - .018, -.012, z - .035), (x + (i - .5)*.345 + .018, 0, z + .035), '3a3842', skip='Y') for i in range(1, n)]
    if k.endswith('East'): x = -1.02; row('e', 8, x, -.285); plate('kecid', x + 7*.345, -.445, .20, .12); plate('bakmil', x + 7*.345, -.605)
    else: x = -1.02; row('w', 4, x + 4*.345, -.285); plate('kecid', x + 6*.345, -.445, .20, .12); row('g', 8, x, -.605)
    return p


def seat():
    p = Part('NerimanovSeat', 'Small grey steel seat for one with a bent back, on one foot; stands with its back to a column and looks to -y', seed=5, limit=300); p.box('Paint', (-.24, -.40, .40), (.24, -.02, .44), 'b9bcc2', .012); p.box('Paint', (-.24, -.05, .44), (.24, 0, .82), 'c6c8ce', .012); p.box('Paint', (-.24, -.40, .26), (.24, -.36, .40), 'a5a8ae', .008); p.box('Paint', (-.07, -.26, 0), (.07, -.10, .40), '6e7176', skip='zZ'); p.hits_box((-.24, -.40, 0), (.24, 0, .82)); return p


def mouth(left):
    """The shared end wall in this station's own white marble."""
    k = 'NerimanovMouth' + 'Left'*left; p = sh.mouths('NerimanovMouth', 5.75, 'eceae6')[k](); p.S['MarbleWhite'] = p.S.pop('Marble'); return p


PIECES = {'NerimanovBay': bay, 'NerimanovEnd': end, 'NerimanovColumn': column, 'NerimanovWall': trackwall, 'NerimanovNameEast': lambda: name('NerimanovNameEast', 'the stations towards Həzi Aslanov on red plates'), 'NerimanovNameWest': lambda: name('NerimanovNameWest', 'the stations towards İçərişəhər on red and of the green line on green plates'), 'NerimanovSeat': seat, 'NerimanovMouth': lambda: mouth(0), 'NerimanovMouthLeft': lambda: mouth(1)}
