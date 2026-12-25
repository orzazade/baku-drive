"""The glass tower that stands on the west part of the mall: two bulging faces with the same outline at every height, two sharp upright edges, cut off by a slanting plane."""
import numpy as np
import shape as S
import curtain as cw, lattice as lt
from curtain import unit, strip
from lattice import Face
from way import Way

LINE, BLACK, METAL = (.075, .095, .105), (.036, .044, .050), (.36, .38, .39)
T = np.linspace(0, 1, 241); UP = np.array([0, 0, 1.]); BASE = S.DECK - .4
WAYS = {'full': Way(S.leaf(T[::-1], 'full')), 'flat': Way(S.leaf(T, 'flat'))}          # both run against the clock


def face(k, margin=.01):
    w = WAYS[k]; w.smooth = True; return Face(lambda a, z: w.at(a, z), lambda P: np.concatenate([P[..., :2] - S.MID - (0 if k == 'full' else 8.)*S.SIDE, 0*P[..., :1]], -1), lambda a, z: np.minimum(np.minimum(a, w.long - a) - margin, S.top(w.at(a, 0.)[..., :2]) - .3 - z))


def rows():
    n = int((160 - S.LINE)/S.FLOOR); b = S.LINE + S.FLOOR*np.arange(n); return b, b + S.STRIP, b + S.FLOOR


def glass():
    r = np.random.default_rng(170); lo, mid, hi = rows(); b0 = np.ravel(np.column_stack([lo, mid])); b1 = np.ravel(np.column_stack([mid, hi])); kinds = ['strip', 'room']*len(lo); shade = r.normal(1., .025, 300); shade[r.random(300) < .14] = 1.09; R = np.array(S.LOWROWS)
    for k, w in WAYS.items():
        f = face(k); n = round(w.long/S.PITCH); A = np.linspace(0, w.long, n + 1); A[0], A[-1] = .10, w.long - .10; hole = []
        if k == 'flat': i = np.searchsorted(A, w.long*.36); j = len(lo) - 6; hole = [(A[i], A[i + 5], mid[j], hi[j])]          # five dark louvres near the top
        gone = lambda a, z, H=hole: np.any([(a > x0) & (a < x1) & (z > z0) & (z < z1) for x0, x1, z0, z1 in H], 0) if H else np.zeros(np.shape(a), bool)
        lt.panes(f, A, b0, b1, kind=kinds, tone=(.86, .95, .96), tilt=.0013, bow=.0024, even=.065, skip=gone, pick=lambda i, j: shade[j//2]); lt.panes(f, A, R[:-1], R[1:], kind=['room', 'room', 'strip', 'room', 'strip', 'room', 'strip'], tone=(.84, .93, .95), tilt=.0013, bow=.002, even=.07)
        lt.uprights(f, A, np.concatenate([R[:-1], b0]), np.concatenate([R[1:], b1]), .040, .030, .10, tone=LINE, skip=gone); lt.ledges(f, A, mid, .040, .024, .10, tone=LINE, skip=gone); lt.ledges(f, A, np.concatenate([lo[1:], R[1:-1]]), .060, .045, .10, tone=BLACK, skip=gone); lt.ledges(f, A, [S.LINE], .26, .09, .12, tone=BLACK)
        # here and there a cross line two thirds up: the panes that open
        on = r.random((len(lo), 90)) < .16; on = on | np.roll(on, 1, 1) & (r.random(on.shape) < .6); pick = lambda a, z, A=A, on=on: ~on[np.clip(((np.asarray(z) - S.LINE)//S.FLOOR).astype(int), 0, len(lo) - 1), np.clip(np.searchsorted(A, a) - 1, 0, 89)] | gone(a, z); lt.ledges(f, A, mid + 1.02, .036, .027, .10, tone=LINE, skip=pick)
        for x0, x1, z0, z1 in hole:
            X = np.linspace(x0, x1, 6); Z = np.linspace(z0, z1, 15); lt.ledges(f, X, Z[1:-1], .11, -.05, .16, tone=(.045, .045, .048)); lt.uprights(f, X, [z0], [z1], .09, .062, .2, tone=BLACK); lt.ledges(f, X, [z0 + .03, z1 - .03], .07, .055, .2, tone=BLACK)
        q = np.linspace(.5, w.long - .5, 81); high = S.top(w.at(q, 0.)[:, :2]) - .4; H = np.linspace(0, 1, 40)[:, None]; P = w.at(np.broadcast_to(q, (40, 81)), BASE + (high - BASE)*H, -.42); lt.sheet(P, w.at(q, 0., 1.) - w.at(q, 0.))          # the dark skin behind the joints


def edges():
    """The two sharp corners: a slender light post, and the crown: a cap along the slanting edge, the inner side of the glass, a roof below."""
    for t in (0., 1.):
        p = S.leaf([t], 'full')[0]; o = unit(np.append(S.AXIS*(2*t - 1), 0.)); s = np.cross(UP, o); P = np.array([np.append(p, BASE), np.append(p, S.top(p) - .1)]) - o*.10; strip(P, [s]*2, [o]*2, ((-.20, .20), (-.45, .16)), mat='Frame', tone=(.50, .52, .53))
    roof = 131.5
    inner = {}
    for k, w in WAYS.items():
        a = np.linspace(0, w.long, 97); P = w.at(a, 0.); P[:, 2] = S.top(P[:, :2]); o = unit(w.at(a, 0., 1.) - w.at(a, 0.)); n = np.tile(UP, (97, 1)); lt.band(P, o, n, [(-.55, -.50), (.12, -.50), (.12, .10), (.02, .16), (-.55, .16)], 2.9, .012, 'Frame', METAL, .04); lt.band(P, o, n, [(-.51, -.45), (.09, -.45), (.09, .08), (-.51, .08)], None, 0., 'Dark', (.03, .03, .03))
        q = np.linspace(.4, w.long - .4, 81); high = S.top(w.at(q, 0.)[:, :2]) - .35; G = w.at(np.broadcast_to(q, (10, 81)), roof - .2 + (high - roof + .2)*np.linspace(0, 1, 10)[:, None], -.52); i = w.at(q, 0.) - w.at(q, 0., 1.); lt.sheet(G, i, 'Frame', (.20, .21, .22)); inner[k] = G
        for c in range(3, 79, 4): strip(G[:, c] + i[c]*.02, np.tile(np.cross(UP, i[c]), (10, 1)), np.tile(i[c], (10, 1)), ((-.10, .10), (0., .34)), tone=(.33, .34, .35))
    for a, b, s in ((inner['full'][:, -1], inner['flat'][:, 0], 1.), (inner['full'][:, 0], inner['flat'][:, -1], -1.)): lt.sheet(np.stack([a, b], 1), np.append(S.AXIS*s, 0.), 'Frame', (.20, .21, .22))
    c = S.tower(40); c = S.MID + (c - S.MID)*.985; cw.top(c, roof, 'Roof', (.27, .27, .265)); at = lambda a, b: S.MID + S.AXIS*a + S.SIDE*b
    for a, b, l, d, z, tone in ((0, 9, 17., 8., 3.4, (.33, .34, .34)), (-3, 20, 9., 6., 2.6, (.40, .41, .41)), (9, 1, 4., 4., 2., (.45, .45, .44)), (-10, 2, 4., 3., 2.2, (.42, .42, .42))): q = np.array([at(a - l/2, b - d/2), at(a + l/2, b - d/2), at(a + l/2, b + d/2), at(a - l/2, b + d/2)]); cw.slab(q if S.area(q) > 0 else q[::-1], roof - .05, roof + z, 'Frame', tone)


def build(): glass(); edges()
