"""The office of the President of Azerbaijan in Baku (İstiqlaliyyət 19, 1978), measured in photographs (README.md, "How the sizes were found").
x to the right along the front, y to the back, z up; metres; zero and the middle are those of the first model. Only what one sees from public places."""
import numpy as np
from math import sin, cos, pi, tau, radians, hypot
import mason as m, gothic as g
from mason import window, boxes, box, at, rect, lin, trim, around, moulding, tube
from gothic import cheek, turned

T = np.array([lin(h) for h in ('dcd9d0', 'd5d1c7', 'cecbc3', 'e2dfd7', 'c7c4bc')])*(1.015, 1., .915); m.TONES[:] = list(T*.6 + T.mean(0)*.4); m.TRIM = lin('dbd8cf')*(1.01, 1., .92); m.MORTAR = T.mean(0)*.60
dice = np.random.default_rng(1978)
FRAME, SLOT, ZINC, IRON = lin('43302a'), lin('5a463c'), lin('a9aeb0'), lin('6a6c6e')
GRANITE = np.array([lin(h) for h in ('8a8782', '94908b', '7f7c78')])
BLINDS = (2, 3, 10, 11, 4, 12, 19, 26, 27)
ROOT = dict(x=0, y=0)
FRONT, BACKY, END = -13.27, 5.75, 44.25          # planes of the piers
DEEP, TOP, ROOF = -11., 46.15, 43.70               # foot in the earth (the hill falls), top of the piers, roof
ROWS = [35.14 - 3.49*j for j in range(6)]; HIGH = 1.85          # tops of the six even rows
TALL, LOW = (9.96, 14.0), [8.25, 4.75]                            # the tall row and the two below it
RIB, WALL, HEX, PAR, PRIB = -.95, -1.20, -1.25, -.45, -.15      # how far back: ribs, wall with the windows, wall with the six-sided windows, parapet and its ribs
L0, L1 = 35.95, 37.42                             # the white ledge
P0, P1 = 42.50, 45.20                             # parapet
STONE = dict(course=.60, length=(.85, 1.45))
P, A = 6.15, 1.46
MAIN = dict(cols=[-34.9 - P + A] + [-34.9 + P*i + s*A for i in range(10) for s in (-1, 1)] + [-34.9 + 10*P - A], double=[-34.9 + P*(i - .5) for i in range(11)], single=[-34.9 + P*i for i in range(10)])
RIGHT = dict(cols=[30.97, 33.98, 36.99, 40.0], double=[32.475, 38.495], single=[35.485])
ENTRY = -1.07                                    # middle of the entrance

def wall(u0, u1, z0, z1, d, holes=(), **k): m.wall(u0, u1, z0, z1, d, holes, bevel=None, **{**STONE, **k})
def strip(u0, u1, z0, z1, d, d0, sides=(1, 1)):
    m.wall(u0, u1, z0, z1, d, bevel=None, joint=False, course=1.2, length=(u1 - u0 + .1, u1 - u0 + .2))
    for u, s, on in ((u0, -1, sides[0]), (u1, 1, sides[1])):
        if on: cheek(u, d0 - .02, d, z0, z1, s, course=1.2)

def six(u, z0, z1, w=1.16):
    """Six-sided with a point above and below."""
    q = (z1 - z0)/4; return [(u, z0), (u + w/2, z0 + q), (u + w/2, z1 - q), (u, z1), (u - w/2, z1 - q), (u - w/2, z0 + q)]
def five(u, z0, z1, w=1.16): return [(u - w/2, z0), (u + w/2, z0), (u + w/2, z1 - .40), (u, z1), (u - w/2, z1 - .40)]
HX = (39.90, 41.50); FV = (37.66, 39.46)

def pane(h, d, deep=.17, cols=(.36,), bars=(), kind=BLINDS, frame=.075):
    around(h, [(0, -deep), (0, 0)], d, skip_foot=False, stone=9, clean=.85); window(h, d - deep + .03, cols=cols, bars=bars, frame=frame, sash=.06, wood=FRAME*dice.uniform(.8, 1.25), kind=kind); return h

def lace(u, d):
    """The chain of small stones round each pair of six-sided windows."""
    w, k = .92, .62; zw = (FV[1] + HX[0])/2; Q = [(-w, FV[0] - .02), (-w, FV[1] - .32), (-k - .06, zw), (-w, HX[0] + .34), (-w, HX[1] - .30), (0., HX[1] + .32)]; Q = Q + [(-x, z) for x, z in Q[-2::-1]]
    g.edge([(u - x, z) for x, z in Q], [(-.17, 0), (-.17, .05), (-.13, .07), (.13, .07), (.17, .05), (.17, 0)], d, tone=m.TRIM*.96, shut=False)
    c = []
    for (a, b), (e, f) in zip(Q[:-1], Q[1:]):
        L = hypot(e - a, f - b); n = max(1, round(L/.25)); t = (np.arange(n) + .5)/n; c += [(u + a + (e - a)*s, d + .085, b + (f - b)*s) for s in t]
    c = np.array(c); h = .085; V = np.stack([c + o for o in np.array([(h, 0, 0), (0, 0, h), (-h, 0, 0), (0, 0, -h), (0, .06, 0), (0, -.05, 0)])], 1).reshape(-1, 3)        # small pointed studs
    F = np.array([[a, b, 4] for a, b in ((0, 1), (1, 2), (2, 3), (3, 0))] + [[a, b, 5] for a, b in ((0, 1), (1, 2), (2, 3), (3, 0))]); F = (F[None] + np.arange(len(c))[:, None, None]*6).reshape(-1, 3)
    X = V[F].reshape(-1, 3); mid = np.repeat(np.repeat(c, 8, 0), 3, 0); n = np.cross(X[1::3] - X[::3], X[2::3] - X[::3]); n *= np.sign((n*(X[::3] - mid[::3])).sum(1))[:, None]
    m.put('HeroStone', X, np.repeat(n, 3, 0), np.arange(len(X)).reshape(-1, 3), X[:, [0, 2]]/m.TILE, m.TRIM*.93)

def zone(u0, u1, cols, double, single, doors=(), low=True, edge=(1, 1)):
    """A field of the long front between two piers: windows between ribs, the ledge, six-sided windows, the parapet."""
    H, S, drips = [], [], [(u0, u1, L0, .30, 1.4)]
    for u in cols:
        for z in ROWS + (LOW if low else LOW[:1]):
            if z == LOW[1] and any(abs(u - q) < .1 for q in doors): continue
            H.append(pane(rect(u, 1.90, z - HIGH, z), WALL)); S.append((u, z - HIGH)); drips.append((u - 1, u + 1, z - HIGH - .1, .28, 1.2))
        H.append(pane(rect(u, 1.90, *TALL), WALL, bars=(.52,))); S.append((u, TALL[0]))
    for u in doors: H.append(pane(rect(u, 1.90, .75, 4.75), WALL, cols=(.5,), bars=(.68,), kind=(0, 1, 8, 9)))
    wall(u0, u1, DEEP + 9.6, L0 + .1, WALL, H, drips=drips)
    boxes([(u, WALL + .07, z - .08) for u, z in S], (2.02, .24, .13), tone=trim(len(S)), bevel=0.)
    for c in single: strip(c - .33, c + .33, 0., L0 + .05, RIB, WALL)
    for c in double:
        strip(c - .70, c - .12, 0., L0 + .05, RIB, WALL); strip(c + .12, c + .70, 0., L0 + .05, RIB, WALL); box(c - .13, c + .13, WALL - .02, RIB - .12, 0., L0 + .02, mat='HeroPaint', tone=SLOT, bevel=0.)
    first, last = min(cols) - 1.02, max(cols) + 1.02
    for a, b, s in ((u0, first - .05, 0), (last + .05, u1, 1)):
        if b - a > .25: strip(a + (.16 if s == 0 else 0), b - (.16 if s else 0), 0., L0 + .05, RIB, WALL)
    moulding([(u0, WALL), (u1, WALL)], [(0, L0), (.38, L0 + .02), (.38, L0 + .30), (.47, L0 + .36), (.47, L1 - .24), (.55, L1 - .18), (.55, L1), (-.07, L1 + .03)], stone=1.6, caps=True)
    K = [pane(six(u, *HX), HEX, kind=(0, 1, 8, 9, 16), cols=(), frame=.06) for u in cols] + [pane(five(u, *FV), HEX, kind=(0, 1, 8, 9, 16), cols=(), frame=.06) for u in cols]
    wall(u0, u1, L1 - .05, P0 + .10, HEX, K, drips=[(u0, u1, P0, .32, 1.6)] + [(u - .6, u + .6, HX[0] + .2, .3, 1.) for u in cols])
    for u in cols: lace(u, HEX)
    for c in double: strip(c - .33, c + .33, L1 - .04, 41.90, HEX + .34, HEX)
    top(u0, u1, sorted(double + single), HEX)

def top(u0, u1, ribs, back, par=PAR, prib=PRIB):
    """The parapet that stands out, its ribs and the steps of stone that carry them."""
    n = len(ribs); c = np.array(ribs); out = par - back
    boxes(np.stack([c, np.full(n, back + out*.28), np.full(n, 41.96)], 1), (.62, out*.56 + .06, .50), tone=trim(n), bevel=0.); boxes(np.stack([c, np.full(n, back + out*.52), np.full(n, 42.32)], 1), (.66, out*1.04 + .05, .42), tone=trim(n), bevel=0.)
    E = [u0] + ribs + [u1]
    box(u0, u1, back - .44, par - .06, P0 + .006, P1 - .006, tone=trim(1)[0], bevel=0.)
    for a, b in zip(E[:-1], E[1:]):                     # slabs of marble between the ribs
        k = max(2, round((b - a)/.8)); w = (b - a)/k; boxes([(a + (i + .5)*w, par - .20 + dice.uniform(-.003, .003), (P0 + P1)/2) for i in range(k)], (w - .006, .40, P1 - P0), tone=trim(k), bevel=0.)
    boxes(np.stack([c, np.full(n, (par - .4 + prib)/2), np.full(n, (P0 + P1)/2)], 1), (.64, prib - par + .4, P1 - P0 + .24), tone=trim(n), bevel=0.)

def pier(u0, u1, sides, deep=2.6, d=0., top_=TOP):
    """A plain pier from the ground to above the parapet."""
    wall(u0, u1, 0., top_, d, drips=[(u0, u1, top_, .30, 2.4)])
    for u, s, on in ((u0, -1, sides[0]), (u1, 1, sides[1])):
        if on: cheek(u, min(WALL, d - deep) if on == 1 else -on, d, 0., top_, s, course=.6)
    box(u0 + .006, u1 - .006, d - deep, d - .0135, .5, top_ - .01, tone=trim(1)[0]*.92, bevel=0.); box(u0 - .02, u1 + .02, d - deep, d + .025, top_ - .012, top_ + .06, tone=trim(1)[0]*.9, bevel=.008)

def base(u0, u1, d, z=1.25, back=2.2):
    """The grey foot; it goes deep, for the street falls along the house."""
    n = max(1, round((u1 - u0)/1.6)); X = np.linspace(u0, u1, n + 1); z -= .005*(abs(m.here[-1][1][0]) > .5)
    boxes([((a + b)/2, d - back/2, (DEEP + z)/2) for a, b in zip(X[:-1], X[1:])], [(b - a, back, z - DEEP) for a, b in zip(X[:-1], X[1:])], 'HeroStep', tone=GRANITE[dice.integers(0, 3, n)]*dice.uniform(.9, 1.08, n)[:, None], bevel=0.)

def front():
    with at(0, FRONT):
        zone(-41.85, 27.18, doors=[u for u in MAIN['cols'] if abs(u - ENTRY) < 5.2], **MAIN); zone(29.60, 41.53, **RIGHT)
        pier(-END, -41.85, (0, 1)); pier(27.18, 29.60, (1, 1)); pier(41.53, END, (1, 0))
        base(-END - .06, -41.79, .06); base(27.12, 29.66, .06); base(41.47, END + .06, .06); base(-41.79, 27.12, RIB + .08, 1.2); base(29.66, 41.47, RIB + .08, 1.2)
        porch()

def porch():
    """Steps, floor and a flat roof on four piers before the doors. No photograph shows it (README.md)."""
    a, b = ENTRY - 7.4, ENTRY + 7.4; step = lin('aaa7a1')
    for i in range(5): o = i*.36; box(a - o, b + o, WALL - .3 - .012*i, 5.0 + o, DEEP - .02*(i + 1), .75 - .15*i, mat='HeroStep', tone=step*dice.uniform(.94, 1.06), bevel=.012)
    box(a + .2, b - .2, WALL - .1, 4.9, 5.10, 5.62, bevel=0.); moulding([(a + .2, RIB), (a + .2, 4.9), (b - .2, 4.9), (b - .2, RIB)], [(-.05, 5.115), (0, 5.08), (.10, 5.10), (.10, 5.50), (.18, 5.56), (.18, 5.70), (-.3, 5.72)])
    box(a + .4, b - .4, WALL - .1, 4.7, 5.5, 5.705, mat='HeroRoof', tone=ZINC*.6, bevel=0.)
    for i in range(4): u = a + 1.1 + i*(b - a - 2.2)/3; box(u - .32, u + .32, 3.9, 4.54, .70, 5.15, bevel=.012); box(u - .38, u + .38, 3.84, 4.60, .70, 1.0, bevel=.012)

def end(sx):
    """A narrow side: three windows in each storey between plain piers. s runs from the front corner to the back."""
    L = BACKY - FRONT; f = sx; U = lambda s: f*(s - L/2); R = lambda a, b: tuple(sorted((U(a), U(b))))
    W, HW, PR = -.80, -.80, -.12; cols = [7.0, 10.3, 13.6]; mid = [8.65, 11.95]
    with at(sx*END, (FRONT + BACKY)/2, 1 if sx > 0 else 3):
        def cheeks(s, side, d0, d1, z0=0., z1=TOP): cheek(U(s), d0, d1, z0, z1, side*f, course=.6)
        a, b = R(0., 1.65); wall(a, b, 0., TOP, 0., drips=[(a, b, TOP, .3, 2.4)]); cheeks(1.65, 1, -.30, 0.); a, b = R(1.65, 4.55); wall(a, b, 0., TOP, -.28, drips=[(a, b, TOP, .3, 2.4)]); cheeks(4.55, 1, -1.0, -.28)
        a, b = R(15.9, L); wall(a, b, 0., TOP, 0., drips=[(a, b, TOP, .3, 2.4)]); cheeks(15.9, -1, -1.0, 0.)
        a, b = R(4.55, 15.9); H, S = [], []
        for s in cols:
            for z in ROWS + LOW: H.append(pane(rect(U(s), 1.55, z - HIGH, z), W)); S.append((U(s), z - HIGH))
            H.append(pane(rect(U(s), 1.55, *TALL), W, bars=(.52,))); S.append((U(s), TALL[0]))
        wall(a, b, 0. - 1.4, L0 + .1, W, H, drips=[(a, b, L0, .3, 1.4)] + [(u - .9, u + .9, z - .1, .28, 1.2) for u, z in S]); boxes([(u, W + .06, z - .08) for u, z in S], (1.75, .22, .13), tone=trim(len(S)), bevel=0.)
        for s in mid:
            for q in (-.20, .20): e = R(s + q - .13, s + q + .13); strip(*e, 0., L0 + .05, W + .30, W)
            e = R(s - .08, s + .08); box(*e, W - .02, W + .06, 0., L0 + .02, mat='HeroPaint', tone=SLOT, bevel=0.)
        for s0, s1 in ((4.75, 5.15), (15.3, 15.7)): strip(*R(s0, s1), 0., L0 + .05, W + .30, W)
        moulding([(a, W), (b, W)], [(0, L0), (.40, L0 + .02), (.40, L0 + .30), (.48, L0 + .36), (.48, L1 - .24), (.56, L1 - .18), (.56, L1), (-.01, L1 + .03)], stone=1.6)
        K = [pane(six(U(s), *HX), HW, kind=(0, 1, 8, 9, 16), cols=(), frame=.06) for s in cols] + [pane(five(U(s), *FV), HW, kind=(0, 1, 8, 9, 16), cols=(), frame=.06) for s in cols]
        wall(a, b, L1 - .05, P0 + .10, HW, K, drips=[(a, b, P0, .32, 1.6)])
        for s in mid + [5.2, 15.4]: strip(*R(s - .22, s + .22), L1 - .04, 41.90, HW + .16, HW)
        top(a, b, sorted(U(s) for s in mid + [5.2, 15.4]), HW, -.30, PR)
        e = R(.02, 4.54); box(*e, -2.37, -.2935, .5, TOP - .01, tone=trim(1)[0]*.92, bevel=0.); box(*e, -2.37, -.262, TOP - .013, TOP + .048, tone=trim(1)[0]*.9, bevel=.008); e = R(.026, 1.64); box(*e, -.6, -.0135, .5, TOP - .012, tone=trim(1)[0]*.92, bevel=0.); box(*e, -.6, .018, TOP - .014, TOP + .053, tone=trim(1)[0]*.9, bevel=.008); e = R(15.91, L - .02); box(*e, -2.37, -.0135, .5, TOP - .01, tone=trim(1)[0]*.92, bevel=0.); box(*R(15.88, L - .02), -2.37, .018, TOP - .013, TOP + .05, tone=trim(1)[0]*.9, bevel=.008)
        e = R(-.055, 1.71); base(*e, .055); e = R(1.71, 4.61); base(*e, -.22); e = R(4.61, 15.84); base(*e, W + .36, 1.2); e = R(15.84, L + .055); base(*e, .055)

CORE = [(-5.80, BACKY), (-5.80, 10.0), (-.65, 10.0), (-.65, 11.70), (3.85, 11.70), (3.85, 13.45), (9.80, 13.45), (9.80, 10.40), (14.60, 10.40), (14.60, BACKY)]; CTOP = 47.2
def back():
    """The side to the hill: the same ribs and rows; in its middle the house for stairs and lifts stands out."""
    with at(0, BACKY, 2):
        for a, b, e0, e1 in ((-41.53, -14.60, 0, 1), (5.80, 41.85, 1, 0)):
            n = round((b - a - .8)/3.075); w = (b - a - .8)/n; cols = [a + .4 + (i + .5)*w for i in range(n)]; between = [a + .4 + (i + 1)*w for i in range(n - 1)]
            zone(a, b, cols, between[::2], between[1::2]); base(a, b, RIB + .08, 1.2)
        pier(-END, -41.53, (0, 1)); pier(41.85, END, (1, 0)); base(-END - .045, -41.47, .058); base(41.79, END + .045, .058)
    Q = CORE
    for (x0, y0), (x1, y1) in zip(Q[:-1], Q[1:]):
        L = abs(x1 - x0) + abs(y1 - y0); turn = 2 if x1 > x0 else 3 if y1 > y0 else 1; cx, cy = (x0 + x1)/2, (y0 + y1)/2
        with at(cx, cy, turn):
            a, b = -L/2, L/2; H = []                    # the outer sides begin inside the ribs
            if turn == 3 and x0 < -5.7: b += 1.9
            if turn == 1 and x0 > 14.5: a -= 1.9
            if turn == 2 and L > 4: H = [pane(rect(0., 1.5, z - HIGH, z), 0.) for z in ROWS + LOW + [TALL[1] - .4, 38.63, 42.12]]
            dr = [(a, b, CTOP, .32, 2.2)] + [(h[0][0], h[1][0], h[0][1], .3, 1.) for h in H]; cut = [1.6 if turn == 3 and x0 < -5.7 else 0., 1.6 if turn == 1 and x0 > 14.5 else 0.]
            if sum(cut): wall(a, b, 0., ROOF - .06, 0., H, drips=dr); wall(a + cut[1], b - cut[0], ROOF - .06, CTOP, 0., H, drips=dr)          # over the roof it ends at the front wall of the core
            else: wall(a, b, 0., CTOP, 0., H, drips=dr)
            e = .044 if turn == 2 else .036; base(a - e, b + e, .05 if turn == 2 else .058)
    path = [(x, -y) for x, y in Q][::-1]
    with at(0, 0): moulding(path, [(0, CTOP - .5), (.10, CTOP - .48), (.10, CTOP - .1), (.16, CTOP - .06), (.16, CTOP), (-.05, CTOP + .03)])
    lid(-5.79, 14.59, BACKY - .33, 10.0, CTOP + .04); lid(9.79, 14.60, 9.98, 10.40, CTOP + .03); lid(-5.785, 14.585, BACKY - 1.7, BACKY - .2, ROOF - .02); lid(-.65, 9.80, 9.99, 11.70, CTOP + .036); lid(3.85, 9.80, 11.69, 13.45, CTOP + .032)
    with at(4.4, BACKY - .3): wall(-10.2, 10.2, ROOF - .3, CTOP, 0., drips=[(-10.2, 10.2, CTOP, .3, 1.8)])

def lid(x0, x1, y0, y1, z, tile=3.4, tone=.60):
    """A closed flat roof: a body and sheets of felt on it. z is the top."""
    with at(0, 0):
        box(x0, x1, -y1, -y0, z - .40, z - .012, mat='HeroRoof', tone=m.TRIM*.35, bevel=0.); nx, ny = max(1, round((x1 - x0)/tile)), max(1, round((y1 - y0)/tile)); w, h = (x1 - x0)/nx, (y1 - y0)/ny
        c = [(x0 + (i + .5)*w, -y0 - (j + .5)*h, z - .03) for i in range(nx) for j in range(ny)]; boxes(c, (w - .008, h - .008, .06), 'HeroRoof', tone=(lin('9b9a96')*tone*(1 + dice.normal(0, .06, len(c)))[:, None]), bevel=0.)

HOUSES = [(-35., -25., -7.4, -.6, 46.6), (-11.8, -4., -7.8, -2.2, 46.4), (16., 28., -7.4, -.6, 46.6), (32.8, 39., -7.8, -2.2, 46.4)]
def roofs():
    lid(-END + .5, END - .5, FRONT + 1.65, BACKY - 1.65, ROOF)
    with at(0, 0):
        for x0, x1, y0, y1, z in HOUSES:
            box(x0, x1, -y1, -y0, ROOF - .1, z, tone=T.mean(0)*.80, bevel=0.); hip(x0 - .3, x1 + .3, y0 - .3, y1 + .3, z, .95)
        for i, x in enumerate((33.0, 35.5, 38.0)): h = (53., 51.2, 50.4)[i]; tube([(x, 2.95, 46.9), (x, 2.95, h)], [.07, .03], 6, tone=IRON); [tube([(x - .5, 2.95, h - q), (x + .5, 2.95, h - q)], .025, 5, tone=IRON) for q in (.8, 1.6)]
        for i in range(9): x = -40 + i*9.3 + dice.uniform(-1, 1); y = dice.uniform(1.0, 3.2); box(x - .5, x + .5, -y - .4, -y + .4, ROOF - .05, ROOF + dice.uniform(.6, 1.2), mat='HeroRoof', tone=ZINC*.7, bevel=0.)

def hip(x0, x1, y0, y1, z, h):
    """A low zinc roof with four slopes, closed below."""
    r = (y1 - y0)/2; c = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (x0 + r, y0 + r, z + h), (x1 - r, y0 + r, z + h), (x0, y0, z - .14), (x1, y0, z - .14), (x1, y1, z - .14), (x0, y1, z - .14)]
    c = np.array([(x, -y, q) for x, y, q in c]); mid = np.array([(x0 + x1)/2, -(y0 + y1)/2, z + .1])
    for f in ((0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4), (6, 7, 1, 0), (7, 8, 2, 1), (8, 9, 3, 2), (9, 6, 0, 3), (6, 7, 8, 9)):
        V = c[list(f)]; n = np.cross(V[1] - V[0], V[2] - V[0]); n = n/np.linalg.norm(n); n = n if n@(V.mean(0) - mid) > 0 else -n
        m.put('HeroPaint', V, np.tile(n, (len(V), 1)), [[0, i, i + 1] for i in range(1, len(V) - 1)], V[:, :2]/m.TILE, ZINC*dice.uniform(.85, 1.05))

def ends(): end(1); end(-1)

def hull():
    B = m.hull_box; y0, y1 = FRONT, BACKY
    B(-END, END, y0 + .95, y1 - .95, DEEP, ROOF); B(-END, END, y0 + .15, y1 - .15, P0, P1)
    for a, b in ((-END, -41.85), (27.18, 29.6), (41.53, END)): B(a, b, y0, y0 + 3., DEEP, TOP)
    for a, b in ((-END, -41.85), (41.53, END)): B(a, b, y1 - 3., y1, DEEP, TOP)
    B(-5.8, 14.6, y1 - 1., 10., DEEP, CTOP); B(-.65, 9.8, 9.5, 11.7, DEEP, CTOP); B(3.85, 9.8, 11., 13.45, DEEP, CTOP)
    for x0, x1, a, b, z in HOUSES: B(x0, x1, a, b, ROOF - .2, z + .4)
    a, b = ENTRY - 7.4, ENTRY + 7.4; B(a - .5, b + .5, y0 - 5.6, y0 + 1., DEEP, .75); B(a - 1.4, b + 1.4, y0 - 6.4, y0 + 1., DEEP, .40); B(a + .1, b - .1, y0 - 5., y0 + 1.5, 5.1, 5.7)
    for i in range(4): u = a + 1.1 + i*(b - a - 2.2)/3; B(u - .38, u + .38, y0 - 4.6, y0 - 3.84, .3, 5.4)
