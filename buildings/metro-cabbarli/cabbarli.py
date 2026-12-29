"""Cəfər Cabbarlı (1993, renewed in the 2010s): a narrow hall between two platforms behind pylons of veined brown stone, cream vaults with one row of tubes, a cornice like lace with light behind it, three escalators under white slats, ten steps up to the tunnel to 28 May. x along the track, z = 0 the platform. Sizes: README.md."""
import numpy as np
from math import cos, sin, pi, sqrt, tau
import core, stones, steel, shallow as sh, columns as c, pylons as py, stations as st, escalator as es
from core import Part, lin, shapes
from stations import flat, rail
from pylons import run, curve, oval, M, pick

ARTIST = 1
stones.use({'Dune': (stones.slabs(3., (.6,), (.45, .6, .75, .9), ('cbbfad', 'b9ab97', 'a99985', 'd6ccbc', 'c2b29c'), (.3, .25, .15, .15, .15), '7a6954', .62, (2, 12), (4.5, 1.), .08, .05, seed=6, pale='e6ddcf', whiten=.35), 3.),
            'Cloud': (stones.slabs(2.7, (.45,), (.45, .6, .9), ('d9d9d6', 'cfd0ce', 'e2e1dd', 'c6c6c2'), None, '9a9992', .4, (2, 14), (1.6, 1.), seed=8), 2.7),
            'Slate': (stones.slabs(2.8, (.35,), (.35, .45), ('5b5e63', '6b6e73', '484b50', '7c7f84'), (.35, .3, .25, .1), 'c3c5c8', .5, (3, 24), (2.2, 1.), .08, .07, seed=4, pale='8b8e92', whiten=.2), 2.8)},
           stones.sheet('Cəfər Cabbarlı', 'green', ((), (('Dəmiryol vağzalı', 'Railway station'), ('Cəfər Cabbarlı meydanı', 'Jafar Jabbarly square'), ('Azadlıq prospekti', 'Azadlig avenue'), ('28 May (keçid)', 'Change to 28 May')))))
core.ART['metal'] = steel.sheets
W, O, BASE = 2.25, 5.35, .34                              # faces of the pylons towards the hall and the platform, height of the dark foot
STONE, UPW, CROWN = 1.95, 2.35, 3.55                      # hall: top of the stone, foot and crown of the vault
SO, LACE, UPO, TOP = 2.65, 3.02, 3.15, 4.90               # platform: top of the stone, of the lace, foot and crown of its vault
WALL = 12.40
DARK, CREAM, WHITE = ('3a2f2d', '352b29', '423633'), 'ece4d3', 'f1ebdd'
FLOOR, LINE = ('6b5a50', '74625a', '5f5049', '7b6a61'), 'cfc0a6'
WARM = 4000
hall, side = oval(0., UPW, W, CROWN - UPW), oval((O + WALL)/2, UPO, (WALL - O)/2, TOP - UPO)
low = lambda t: 1.92 + .34*sqrt(max(0., 1 - t*t))          # the ways through: height towards the hall and towards the platform
high = lambda t: 2.42 + .66*sqrt(max(0., 1 - t*t))
PASS, FIRST, LONG, STUB, END, LEN = 2.3, 1., 7.7, 1.2, 2.1, 5.25


# ---- what runs along the walls
def plate(p, x0, x1, y, z0, z1, k, mat, tint): X = np.linspace(x0, x1, max(2, round((x1 - x0)/1.4) + 1)); [flat(p, mat, [(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)], (0, k, 0), pick(p, tint)) for a, b in zip(X[:-1], X[1:])]


def lace(p, x0, x1, y, k):
    """The cornice at y, which looks to k: a lip, over it a lattice with light behind."""
    f = y + k*.24; b = y + k*.10; n = max(2, round((x1 - x0)/.185)); w = (x1 - x0)/n; h = .0835; z0 = SO + .055
    run(p, 'Paint', [x0, x1], [(y, SO), (f, SO + .02), (f, z0)], (y + k*3, 2.2), WHITE); run(p, 'Paint', [x0, x1], [(f, z0 + 3*h), (f, LACE), (b, LACE), (y, LACE)], (y + k*3, 4.), WHITE); flat(p, 'Lamp', [(x0, b, z0 - .02), (x1, b, z0 - .02), (x1, b, LACE), (x0, b, LACE)], (0, k, 0)); q = sorted((b, f)); flat(p, 'Paint', [(x0, q[0], z0 - .02), (x1, q[0], z0 - .02), (x1, q[1], z0 - .02), (x0, q[1], z0 - .02)], (0, 0, 1), WHITE); flat(p, 'Paint', [(x0, q[0], LACE - .004), (x1, q[0], LACE - .004), (x1, q[1], LACE - .004), (x0, q[1], LACE - .004)], (0, 0, -1), WHITE); [flat(p, 'Paint', [(x, y, SO), (x, f, SO + .02), (x, f, LACE), (x, y, LACE)], (g, 0, 0), WHITE) for x, g in ((x0, -1), (x1, 1), (x0 + .003, 1), (x1 - .003, -1))]
    F = lambda P: flat(p, 'Paint', [(u, f, v) for u, v in P], (0, k, 0), WHITE)
    for j in range(3):
        z = z0 + j*h; o = j % 2; cells = [(x0 + (i + .5*o)*w, x0 + (i + 1 + .5*o)*w) for i in range(n - o)]
        if o: F([(x0, z), (x0 + w/2, z), (x0 + w/2, z + h), (x0, z + h)]); F([(x1 - w/2, z), (x1, z), (x1, z + h), (x1 - w/2, z + h)])
        for a, e in cells: m = (a + e)/2; r, s, t = w*.42, w*.22, h*.36; o = z + h/2; F([(a, z), (e, z), (m + s, o - t), (m - s, o - t)]); F([(a, z + h), (e, z + h), (m + s, o + t), (m - s, o + t)]); [F([(u, z), (u, z + h), (m + g*s, o + t), (m + g*r, o), (m + g*s, o - t)]) for u, g in ((a, -1), (e, 1))]
    n = max(1, round((x1 - x0)/1.35)); d = (x1 - x0)/n; [p.light((x0 + (i + .5)*d, y + k*.17, LACE + .03), (d*.9, .08), 1500, 4600, look=[0., k*.35, .94]) for i in range(n)]


def tubes(p, x0, x1, y, z, lumen, r=.058, step=1.35):
    """The one row of round tubes under the crown, steel caps between them."""
    n = max(1, round((x1 - x0)/step)); d = (x1 - x0)/n
    for i in range(n): a = x0 + i*d; p.rod('Lamp', [(a + .06, y, z), (a + d - .06, y, z)], r, 12); p.rod('Metal', [(a, y, z), (a + .06, y, z)], r*1.08, 12, 'c9cacb'); p.rod('Metal', [(a + d - .06, y, z), (a + d, y, z)], r*1.08, 12, 'c9cacb'); p.box('Paint', (a + .015, y - .015, z + r*.8), (a + .045, y + .015, z + .16), 'd9d6cf', skip='zZ'); p.light((a + d/2, y, z - r - .01), (d*.9, r*1.6), lumen, WARM)


def platform(p, x0, x1):
    """Vault over platform and track: thin ribs along it, one row of tubes; the lace on the far wall. y > 0."""
    X = np.linspace(x0, x1, max(2, round((x1 - x0)/2.6) + 1)); curve(p, 'Paint', X, side, np.linspace(0, pi, 33), (8.9, 1.5), CREAM); lace(p, x0, x1, WALL, -1); run(p, 'Paint', X, [(WALL, LACE), (WALL, UPO)], (8., 3.), WHITE); tubes(p, x0, x1, side(pi/2)[0], TOP - .20, 9000)
    for a in np.linspace(.32, pi - .32, 12):
        y, z = (float(v) for v in side(a)); m = np.array([-cos(a)/3.525, -sin(a)/1.75]); m = m/np.linalg.norm(m); t = np.array([-m[1], m[0]]); P = [np.array([y, z]) + t*u + m*v for u, v in ((-.028, 0), (-.016, .030), (.016, .030), (.028, 0))]; run(p, 'Paint', X, [tuple(q) for q in P], (8.9, 1.5), 'f6f0e4')


def inner(p, x0, x1): X = np.linspace(x0, x1, max(2, round((x1 - x0)/2.6) + 1)); curve(p, 'Paint', X, hall, np.linspace(0, pi, 29), (0., 1.8), CREAM); tubes(p, x0, x1, 0., CROWN - .17, 7800)


def solid(p, x0, x1, both=True):
    """Pylon without a way through, y > 0."""
    for y, k, top in (((W, -1, STONE), (O, 1, SO)) if both else ((O, 1, SO),)): plate(p, x0, x1, y, BASE, top, k, 'Dune', ('ffffff', 'f6f1e8')); e = y + k*.02; plate(p, x0, x1, e, -.01, BASE, k, 'Granite', DARK); q = sorted((y, e)); flat(p, 'Granite', [(x0, q[0], BASE), (x1, q[0], BASE), (x1, q[1], BASE), (x0, q[1], BASE)], (0, 0, 1), '54463f')
    lace(p, x0, x1, O, 1); run(p, 'Paint', [x0, x1], [(O, LACE), (O, UPO)], (8., 3.), WHITE)
    if both: run(p, 'Paint', [x0, x1], [(W, STONE), (W - .03, STONE), (W - .03, STONE + .06)], (0., 1.), WHITE); run(p, 'Paint', [x0, x1], [(W - .03, STONE + .06), (W, STONE + .07), (W, UPW)], (0., 4.), WHITE)
    p.hits_box((x0, W - .02 if both else O - .3, 0), (x1, O + .02, 2.6))


def through(p, x0, x1, n=19):
    """A way between the pylons: low and round towards the hall, high under a hood towards the platform, y > 0."""
    m, h = (x0 + x1)/2, (x1 - x0)/2; t = np.unique(np.r_[-np.cos(np.linspace(0, pi, n)), 0]); X = m + h*t; a, b = np.array([low(v) for v in t]), np.array([high(v) for v in t]); X[0], X[-1] = x0, x1
    for x, k in ((x0, 1), (x1, -1)):
        u, v = W - .02, O + .02; e = x + k*.02; flat(p, 'Dune', [(x, W, BASE), (x, O, BASE), (x, O, b[0]), (x, W, a[0])], (k, 0, 0), 'e9e2d6'); flat(p, 'Granite', [(e, u, -.01), (e, v, -.01), (e, v, BASE), (e, u, BASE)], (k, 0, 0), DARK[0]); q = sorted((x, e)); flat(p, 'Granite', [(q[0], u, BASE), (q[1], u, BASE), (q[1], v, BASE), (q[0], v, BASE)], (0, 0, 1), '54463f'); [flat(p, 'Granite', [(q[0], y, -.01), (q[1], y, -.01), (q[1], y, BASE), (q[0], y, BASE)], (0, s, 0), DARK[1]) for y, s in ((u, -1), (v, 1))]
    F = O + .30; r = .075
    for i in range(len(X) - 1):
        x, w, a0, a1, b0, b1 = X[i], X[i + 1], a[i], a[i + 1], b[i], b[i + 1]; mid = (m, (W + O)/2, 1.2); look = (mid[0] - (x + w)/2, 0, mid[2] - (a0 + a1)/2)
        for u, v, z0, z1, z2, z3 in ((W, O, a0, a1, b1, b0),): p.oriented('Paint', [(x, u, z0), (w, u, z1), (w, v, z2), (x, v, z3)], [tuple(np.array(look)/np.linalg.norm(look))]*4, [(x, u), (w, u), (w, v), (x, v)], [(0, 1, 2), (0, 2, 3)], 'e4dcca')
        flat(p, 'Paint', [(x, O, b0), (w, O, b1), (w, F, b1), (x, F, b0)], look, WHITE, axes=(0, 1)); flat(p, 'Paint', [(x, W, a0), (w, W, a1), (w, W, UPW), (x, W, UPW)], (0, -1, 0), WHITE); o = lambda i: (m + (X[i] - m)*(1 + r/h), b[i] + r)
        A, B = o(i), o(i + 1); flat(p, 'Paint', [(x, F, b0), (w, F, b1), (B[0], F, B[1]), (A[0], F, A[1])], (0, 1, 0), WHITE); flat(p, 'Paint', [(A[0], O, A[1]), (B[0], O, B[1]), (B[0], F, B[1]), (A[0], F, A[1])], tuple(-np.array(look)), WHITE, axes=(0, 1)); flat(p, 'Paint', [(x, O, b0), (w, O, b1), (w, O, UPO), (x, O, UPO)], (0, 1, 0), WHITE)
    for s, i in ((-1, 0), (1, -1)): e = m + s*(h + r); z = b[i]; q = sorted((e, X[i])); flat(p, 'Paint', [(q[0], O, z), (q[1], O, z), (q[1], F, z), (q[0], F, z)], (0, 0, -1), WHITE); flat(p, 'Paint', [(e, O, z), (e, F, z), (e, F, z + r), (e, O, z + r)], (s, 0, 0), WHITE); flat(p, 'Paint', [(q[0], F, z), (q[1], F, z), (q[1], F, z + r), (q[0], F, z + r)], (0, 1, 0), WHITE)


def both(p, f):
    for y in (1, -1):
        with p.at(M(1, y)): f()


def stroke(a, b, w=.07): a, b = np.array(a, float), np.array(b, float); u = (b - a)/np.linalg.norm(b - a); n = np.array([-u[1], u[0]])*w/2; return ([tuple(a - n), tuple(b - n), tuple(b + n), tuple(a + n)], LINE)


def net(m, x0, x1, w=1.55, tint=None):
    """The pale lines of the narrow floors: along both sides, crossing at m into a chain of diamonds."""
    a, b = 2.1, .62; L = [((x0, s*w), (m - a, s*w)) for s in (1, -1)] + [((m + a, s*w), (x1, s*w)) for s in (1, -1)] + [((m - a, s*w), (m + b, 0)) for s in (1, -1)] + [((m + a, s*w), (m - b, 0)) for s in (1, -1)]
    L += [((m, s*w*.96), (m + k*1.35, 0)) for s in (1, -1) for k in (1, -1)] + [((m, s*w*.36), (m + k*.36, 0)) for s in (1, -1) for k in (1, -1)]; return [stroke(*q) for q in L if abs(q[0][0] - q[1][0]) > .02]


def floor(p, x0, x1, pads=(), tact=True):
    c.floor(p, x0, x1, FLOOR, (.62, .31), W, pads=pads, lo=.9, hi=1.08, shift=.5)
    for y0, y1 in ((W, py.Section(W=0, O=0).FLOOR), (-8.45, -W)): c.floor(p, x0, x1, ('6d5a52', '66544c', '76635a'), (.9, .6), y1, y0=y0, lo=.93, hi=1.05, shift=0)
    if tact: py.tactile(p, (x0, .98), (x1, .98), .28)


# ---- hall and platforms
def bay():
    p = Part('CabbarliBay', 'One bay, 7.7 m, hall and both platforms: a way through on both sides, then a pylon of 5.4 m of veined stone', seed=1); p.length = LONG; inner(p, 0, LONG); both(p, lambda: (platform(p, 0, LONG), solid(p, 0, FIRST), through(p, FIRST, FIRST + PASS), solid(p, FIRST + PASS, LONG)))
    m = FIRST + PASS/2; floor(p, 0, LONG, net(m, 0, LONG)); both(p, lambda: py.tactile(p, (m, 1.14), (m, 8.45), .15)); [p.light((m, y*3.9, 2.3), (.9, .9), 700, WARM) for y in (1, -1)]; return p


def stub(name, what, L, seed, pads):
    p = Part(name, what, seed=seed); p.length = L; inner(p, 0, L); both(p, lambda: (platform(p, 0, L), solid(p, 0, L))); floor(p, 0, L, pads); return p


def end_escalators(): return stub('CabbarliEnd', 'End of the hall towards the escalators, 1.2 m without a way through', STUB, 2, [stroke((0, s*1.55), (STUB, s*1.55)) for s in (1, -1)] )
def end_steps(): return stub('CabbarliEndSteps', 'End of the hall towards the steps to 28 May, 2.1 m', END, 3, [stroke((0, s*1.55), (END - .5, s*1.55)) for s in (1, -1)] + [stroke((END - .5, -1.585), (END - .5, 1.585))])


def side_piece():
    p = Part('CabbarliSide', 'Platform beyond the hall, 5.25 m, for y > 0; turn it by 180 degrees for the other side', seed=5, limit=20000); p.length = LEN; platform(p, 0, LEN); solid(p, 0, LEN, False); c.floor(p, 0, LEN, ('6d5a52', '66544c', '76635a'), (.9, .6), 8.45, y0=O, lo=.93, hi=1.05, shift=0); return p


def outline(n=15): q = np.linspace(0, pi, 2*n - 1); y, z = hall(q); return [(W, 0.)] + [(float(a), float(b)) for a, b in zip(y, z)] + [(-W, 0.)]          # opening of the hall's end, from +y over the crown to -y


def front(p, x, k, S, spr, crown, mat, tint, rim=.10):
    """The wall round the end of the hall at x, seen from k, up to the vault of the room before it (half width S, foot spr, crown)."""
    H = outline(); up = lambda y: spr + (crown - spr)*sqrt(max(0., 1 - (y/S)**2)); lo = lambda y: UPW + (CROWN - UPW)*sqrt(max(0., 1 - (y/W)**2)); Y = sorted({round(q[0], 5) for q in H} | {round(float(S*v), 5) for v in np.cos(np.linspace(0, pi, 29))} | {-S, S})
    for a, b in zip(Y[:-1], Y[1:]):
        if b - a > 1e-4: z = (lo(a), lo(b)) if abs(a + b)/2 < W else (-.01, -.01); flat(p, mat, [(x, a, z[0]), (x, b, z[1]), (x, b, up(b)), (x, a, up(a))], (k, 0, 0), tint)
    d = x + k*.03
    for (a, za), (b, zb) in zip(H[:-1], H[1:]):          # pale rim of the opening
        m = np.array([(a + b)/2, (za + zb)/2 - 1.6]); m = m/np.linalg.norm(m); g = lambda y, z: (y*(1 + rim/W), z if z < UPW - 1e-6 else UPW + (z - UPW)*(1 + rim/(CROWN - UPW))); A, B = g(a, za), g(b, zb); flat(p, 'Paint', [(d, a, za), (d, b, zb), (d, *B), (d, *A)], (k, 0, 0), WHITE); flat(p, 'Paint', [(x, a, za), (x, b, zb), (d, b, zb), (d, a, za)], (0, *-m), WHITE, axes=(0, 1)); flat(p, 'Paint', [(x, *A), (x, *B), (d, *B), (d, *A)], (0, *m), WHITE, axes=(0, 1))
    for s in (1, -1): p.hits_box((min(x, x - k*.4), min(s*W, s*S), 0), (max(x, x - k*.4), max(s*W, s*S), 2.4))


def slatted(p, x0, x1, S, spr, crown, ribs, n=34):
    """A vault of white slats along x with dark joints, and white ribs across."""
    q = np.linspace(0, pi, n + 1); P = lambda a, o=0.: ((S - o)*cos(a), spr + (crown - spr - o)*sin(a)); X = [x0, x1]; g = .0016
    for i in range(n): t = lin('eef0f0')*p.r.uniform(.94, 1.02); run(p, 'Paint', X, [P(q[i] + g), P((q[i] + q[i + 1])/2), P(q[i + 1] - g)], (0., 1.4), t); run(p, 'Paint', X, [P(q[i + 1] - g), P(min(pi, q[i + 1] + g))], (0., 1.4), '6d7073')
    run(p, 'Paint', X, [P(0), P(g)], (0., 1.4), '6d7073'); a = np.linspace(0, pi, 33)
    for x in ribs:
        for (u, e), (v, f), k in (((x - .07, .05), (x + .07, .05), 0), ((x - .07, 0), (x - .07, .05), -1), ((x + .07, 0), (x + .07, .05), 1)): p.sheet('Paint', lambda A, B: np.stack([u + (v - u)*A, (S - e - (f - e)*A)*np.cos(B), spr + (crown - spr - e - (f - e)*A)*np.sin(B)], -1), *np.meshgrid([0, 1.], a), (x + k*3, 0, 1.4), 'fafaf8')


def foot():
    """The hall before the escalators."""
    L, S, SP, CR = 9., 3.30, 2.05, 4.35; p = Part('CabbarliFoot', 'Hall between the pylons and the escalators, 9 m: walls of pale marble, a vault of white slats; laid turned round, x runs away from the platform', seed=6, limit=20000); p.length = L; front(p, 0, 1, S, SP, CR, 'Cloud', 'f4f4f2'); slatted(p, 0, L, S, SP, CR, np.arange(.95, L, 1.78)); X = np.linspace(0, L, 6)
    for s in (1, -1): [flat(p, 'Cloud', [(a, s*S, .2), (b, s*S, .2), (b, s*S, SP), (a, s*S, SP)], (0, -s, 0), pick(p, 'ffffff')) for a, b in zip(X[:-1], X[1:])]; q = sorted((s*S, s*(S - .02))); p.box('Granite', (0, q[0], 0), (L, q[1], .20), DARK[0], skip='zxX' + ('Y' if s > 0 else 'y')); q = sorted((s*S, s*(S - .05))); p.box('Metal', (0, q[0], SP - .03), (L, q[1], SP + .015), 'd8dadb', skip='xX' + ('Y' if s > 0 else 'y')); p.hits_box((0, min(s*S, s*(S + .4)), 0), (L, max(s*S, s*(S + .4)), 3))
    c.floor(p, 0, L, ('5f6262', '676a69', '575a5a', '6f7170'), (.6, .6), S, pads=net(4.4, 0., L - .4, 2.3), lo=.93, hi=1.06, shift=.5); py.tactile(p, (0, .98), (L - .1, .98), .28)
    for x in (1.84, 5.4, 7.9 + .15): c.panel(p, x, 0, CR - .085, .62, 1.24, 17000, 4600, 1, 2)
    return p


# ---- the steps and the tunnel to 28 May
UP, SS = 1.5, 3.30


def steps():
    L, SP, CR = 5.6, UP + 1.95, UP + 3.42; p = Part('CabbarliSteps', 'Ten steps up at the end of the hall, 1.5 m, under a vault of its own, and a landing', seed=7, limit=20000); p.length = L; front(p, 0, 1, SS, SP, CR, 'Dune', 'f4ede2'); f = oval(0., SP, SS, CR - SP); curve(p, 'Paint', np.linspace(0, L, 4), f, np.linspace(0, pi, 29), (0., 2.5), CREAM); tubes(p, .3, L - .1, 0., CR - .17, 9000)
    q = np.linspace(0, pi, 35); e = lambda a, o: ((SS + o)*cos(a), SP + (CR - SP + o)*sin(a)); [flat(p, 'Paint', [(L - d, *e(a, -.05)), (L - d, *e(b, -.05)), (L - d, *e(b, .05)), (L - d, *e(a, .05))], (k, 0, 0), 'fafaf8') for a, b in zip(q[:-1], q[1:]) for d, k in ((.010, -1), (.005, 1))]
    p.box('Granite', (0, -SS, -.02), (1., SS, 0), '8f867b', skip='zxXyY'); p.hits_box((0, -SS, -.3), (1., SS, 0)); x = 1.
    for i in range(10):
        z = i*.15; X = np.linspace(-SS, SS, 8); w = .31 if i < 9 else 0
        for a, b in zip(X[:-1], X[1:]):
            t = '5a3a36' if i % 2 else '33292a'; flat(p, 'Granite', [(x, a, z), (x, b, z), (x, b, z + .15), (x, a, z + .15)], (-1, 0, 0), pick(p, '6e4640', .9, 1.1))
            if w: flat(p, 'Granite', [(x, a, z + .15), (x + .11, a, z + .15), (x + .11, b, z + .15), (x, b, z + .15)], (0, 0, 1), pick(p, '2f2728', .9, 1.1)); flat(p, 'Granite', [(x + .11, a, z + .15), (x + w, a, z + .15), (x + w, b, z + .15), (x + .11, b, z + .15)], (0, 0, 1), pick(p, '7a4c44', .9, 1.1))
        if w: p.hits_box((x, -SS, z - .3), (x + w, SS, z + .15))
        x += w
    c.floor(p, x, L, ('5f6262', '676a69', '575a5a'), (.6, .6), SS, z=UP, lo=.93, hi=1.06); p.ramp((1. - .15, 0, 0), (x + .15, 0, UP), 2*SS)
    for s in (1, -1):
        Q = np.r_[0, np.linspace(1., x, 4), L]; g = lambda u: float(np.interp(u, [0, 1., x, L], [0, 0, UP, UP]))
        for a, b in zip(Q[:-1], Q[1:]): flat(p, 'Dune', [(a, s*SS, g(a) + .3), (b, s*SS, g(b) + .3), (b, s*SS, SP), (a, s*SS, SP)], (0, -s, 0), pick(p, 'f8f3ea')); y = s*(SS - .02); flat(p, 'Granite', [(a, y, g(a) - .17), (b, y, g(b) - .17), (b, y, g(b) + .3), (a, y, g(a) + .3)], (0, -s, 0), DARK[0]); q = sorted((y, s*SS)); flat(p, 'Granite', [(a, q[0], g(a) + .3), (b, q[0], g(b) + .3), (b, q[1], g(b) + .3), (a, q[1], g(a) + .3)], (-(g(b) - g(a)), 0, b - a), '54463f', axes=(0, 1))
        y = s*(SS - .11); rail(p, [(.35, y, .9), (1. - .15, y, .92), (x + .15, y, UP + .92), (x + .8, y, UP + .9)], .021, '9a9088'); [p.rod('Metal', [(u, y, g(u) + .90 - .05), (u, s*SS, g(u) + .82)], .010, 6, '8d9194') for u in (.6, 2.4, x + .5)]; p.hits_box((0, min(s*SS, s*(SS + .4)), 0), (L, max(s*SS, s*(SS + .4)), 3.4)); q = sorted((s*SS, s*(SS - .03))); p.box('Paint', (0, q[0], SP - .01), (L, q[1], SP + .05), WHITE, skip='xX' + ('Y' if s > 0 else 'y'))
    return p


def tunnel():
    """The way to 28 May: dark walls with a shelf of pale stone, a strip of green glass with light behind it, slats and ribs over it."""
    L, S, H, SP, CR = 6., 3.30, 1.46, 1.95, 3.42; p = Part('CabbarliTunnel', 'Six metres of the tunnel to 28 May: dark grey marble, a strip of green glass with light over it, a vault of white slats', seed=8, limit=20000); p.length = L; slatted(p, 0, L, S, SP, CR, (1., 3., 5.)); X = np.linspace(0, L, 6)
    for s in (1, -1):
        for a, b in zip(X[:-1], X[1:]): flat(p, 'Slate', [(a, s*(S - .16), .14), (b, s*(S - .16), .14), (b, s*(S - .16), H), (a, s*(S - .16), H)], (0, -s, 0), pick(p, 'ffffff'))
        q = sorted((s*(S - .16), s*(S - .20))); p.box('Granite', (0, q[0], 0), (L, q[1], .14), '55443f', skip='zxX' + ('Y' if s > 0 else 'y')); q = sorted((s*S, s*(S - .20))); p.box('Cloud', (0, q[0], H), (L, q[1], H + .10), 'f1f1ec', skip='xX' + ('Y' if s > 0 else 'y'))
        for i in range(3): a, b = i*2., i*2. + 2.; q = sorted((s*(S - .05), s*(S - .03))); p.box('Paint', (a + .05, q[0], H + .10), (b - .05, q[1], SP - .02), '2f5a55', skip='zxX'); q = sorted((s*S, s*(S - .06))); p.box('Cloud', (a, q[0], H + .10), (a + .05, q[1], SP - .02), 'f1f1ec', skip='zZ'); p.box('Cloud', (b - .05, q[0], H + .10), (b, q[1], SP - .02), 'f1f1ec', skip='zZ')
        q = sorted((s*(S - .10), s*(S - .03))); p.box('Lamp', (0, q[0], SP - .02), (L, q[1], SP + .01), skip='xX'); [p.light((1.5 + 3*i, s*(S - .16), SP + .04), (2.6, .06), 11000, 4900, look=[0., -s*.55, .83]) for i in range(2)]; p.hits_box((0, min(s*(S - .18), s*(S + .3)), 0), (L, max(s*(S - .18), s*(S + .3)), 3))
    for s in (1, -1): [flat(p, 'Cloud', [(x, s*(S - u), z0), (x, s*S, z0), (x, s*S, z1), (x, s*(S - u), z1)], (k, 0, 0), 'e6e6e1') for x, k in ((0., -1), (L, 1)) for u, z0, z1 in ((.20, 0, .14), (.16, .14, H), (.20, H, H + .10))]
    m = 3.; G = ('66706b', '6e7772', '5d6763', '747d78'); R = [([(m - .62, 0), (m, -.42), (m + .62, 0), (m, .42)], '7c4038')] + [([(m + k*1.25 - .5, 0), (m + k*1.25, -.33), (m + k*1.25 + .5, 0), (m + k*1.25, .33)], '7c4038') for k in (1, -1)]
    c.floor(p, 0, L, G, (.75, .75), S - .15, pads=[(q[0], 'd5d8d2') for q in net(m, 0, L, 2.35)[:8]] + R, lo=.93, hi=1.06, shift=.5); return p


# ---- upstairs: no photo; the stones of the station in a low hall under the square
HALL = dict(L=22., W=8.5, H=3.1, open=4.4, wall=('Cloud', 'f6f5f1'), skirt=(.34, DARK[0]), doors=[(17.9, 1, 2.7, 2.30), (17.9, -1, 2.7, 2.30)], desk=(-2.6, 2.6, .95, 1.95), warm=4300)
ROWS = 3.75


def hall_floor(p): c.floor(p, 0, 22., ('6b6a66', '73726e', '626160', '7b7a75'), (.9, .6), 8.5, pads=[(q[0], q[1]) for m in (7.,) for q in net(m, 1., 21., 2.6)] + [stroke((1., -2.6), (1., 2.6)), stroke((21., -2.6), (21., 2.6))], lo=.93, hi=1.06, hit=False)


def hall_ceiling(p):
    H = HALL['H']; p.box('Paint', (.02, -ROWS + .32, H - .05), (.32, ROWS - .32, 3.95), WHITE, skip='Z'); b0, b1 = ROWS - .32, ROWS + .32; c.sheet(p, np.linspace(0, 22., 9), np.linspace(-b0, b0, 3), H, CREAM)
    for s in (1, -1): p.box('Paint', (0, min(s*b0, s*b1), 2.62), (22., max(s*b0, s*b1), H), WHITE, skip='ZxX'); c.sheet(p, np.linspace(0, 22., 9), np.linspace(*sorted((s*b1, s*8.5)), 3), H - .12, CREAM); [c.tube(p, a, a + 2.6, s*6.1, H - .21, 15000, 4300) for a in np.arange(1.2, 20., 3.4)]
    tubes(p, .6, 21.4, 0., H - .14, 12500)


def hall_pillars(p): [c.pillar(p, x, s*ROWS, .30, [(-.01, BASE, 'Granite', DARK, .02), (BASE, 2.62, 'Dune', ('ffffff', 'f2ece2'))]) for s in (1, -1) for x in (3.5, 8., 16., 20.)]


HALL.update(floor=hall_floor, ceiling=hall_ceiling, pillars=hall_pillars)


def trackwall(stone):
    N = 'CabbarliWallStone' if stone else 'CabbarliWall'; p = c.trackwall(N, 'Six metres of the wall behind the track: ' + ('veined stone down to the cables, standing out' if stone else 'white panels over a dark foot'), [(-.72, SO, -.06, 'Dune', 'f6f1e8')] if stone else [(-.72, -.02, -.03, 'Granite', '4a3833'), (-.02, SO, 0., 'Paint', 'e6e0d4')])
    if stone: [flat(p, 'Dune', [(x, -.06, -.72), (x, .02, -.72), (x, .02, SO), (x, -.06, SO)], (k, 0, 0), 'e4dccf') for x, k in ((0., -1), (6., 1))]
    else: [p.box('Paint', (x - .004, -.0012, .0), (x + .004, .0, SO), 'a79f92', skip='zZxXY') for x in (1.5, 3., 4.5)]; [flat(p, 'Paint', [(a, -.0012, z - .004), (b, -.0012, z - .004), (b, -.0012, z + .004), (a, -.0012, z + .004)], (0, -1, 0), 'a79f92') for z in (.87, 1.76) for a, b in ((0, 1.496), (1.504, 2.996), (3.004, 4.496), (4.504, 6.))]
    return p


def edge(): return c.edge('CabbarliEdge', 'Six metres of the platform edge: pale granite, behind it yellow ribbed plates', [(-.60, -.30, 'Paint', ('d9a53c', 'd4a038', 'dfac45'), True), (-.30, 0, 'Granite', ('a79a8b', '9f9284', 'afa294'))])


N = 'Cabbarli'
PIECES = {'CabbarliBay': bay, 'CabbarliEnd': end_escalators, 'CabbarliEndSteps': end_steps, 'CabbarliSide': side_piece, 'CabbarliWall': lambda: trackwall(0), 'CabbarliWallStone': lambda: trackwall(1), 'CabbarliEdge': edge, 'CabbarliFoot': foot, 'CabbarliSteps': steps, 'CabbarliTunnel': tunnel, 'CabbarliTop': lambda: c.hall('CabbarliTop', 'Hall with the turnstiles under the station square, 22 by 17 m, ways in on both sides', HALL),
          'CabbarliName': lambda: c.name('CabbarliName', 'The name in steel letters, 3.4 m wide, and the stations towards Dərnəgül on green plates', 'CƏFƏR CABBARLI', .20, 1.2, [f'p{i}' for i in range(2, 10)], dz=-.32), 'CabbarliName2': lambda: c.name('CabbarliName2', 'The same with the station towards Şah İsmayıl Xətai', 'CƏFƏR CABBARLI', .20, 1.2, ['p1', 'p0'], dz=-.32),
          'CabbarliSeat': lambda: c.seat('CabbarliSeat', 'Three grey seats on one foot each, at the pylons', 3, .52, 'a9b3b0', '7d8583'), **{k: v for k, v in c.signs(N, .22).items() if k in ('CabbarliTrains2', 'CabbarliExit2')}, **c.steel_goods(N), **sh.mouths_of('CabbarliMouth', O - .2 - 10.5, TOP + .15, 'f3ece0', 'Dune')}
