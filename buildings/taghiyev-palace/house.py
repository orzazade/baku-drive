"""The palace of Haji Zeynalabdin Taghiyev, 1895: rough stone below, windows with gables above, four towers with bell-shaped roofs and two tall halls along the front, cut corners with carved blocks on top."""
import numpy as np
import curtain as cw, bays, mason
from curtain import lay, unit
from mason import quads
from bays import Way, boxes, panes, rods, holed, sheet, run, head, hoop, fan, balusters, shell, words, blocks, prism, lace, pediment
from sculpt import Relief
from shape import *

STONE, TRIM = np.array([.500, .405, .265]), np.array([.565, .470, .320])
IRON, BAYIRON, WOOD, SHUTTER, ZINC, PIPE = np.array([.018, .021, .026]), np.array([.020, .032, .038]), np.array([.115, .032, .018]), np.array([.330, .270, .165]), np.array([.560, .570, .570]), np.array([.62, .61, .58])
DARK = (.013, .014, .016); rooms = [*range(24)]; big = [*range(24, 32)]
w0 = bays.loop(P + P[:1]); S = w0.s


# ---- windows ------------------------------------------------------------------------------
def sash(w, c, z0, z1, wide, d=-.28, cells=None): h = wide/2; sheet(w, [c - h, c, c + h], [z0, z0 + (z1 - z0)*.70, z1], d, (1., 1., 1.), cells or rooms, WOOD, .075, .05, 'Paint')


def gabled(w, c, z0=SILL, z1=HEAD, wide=1.5, plain=False):
    """A window with a moulded frame, two brackets and a gable. Its hole: `hole`."""
    h = wide/2; sash(w, c, z0, z1, wide); T = TRIM; b = lambda a, e, lo, hi, d, k=1.: boxes(w, a, e, lo, hi, -.05, d, 'Stone', T*k)
    for s in (-1, 1): b(*sorted((c + s*(h + .012), c + s*(h + .20))), z0 + .012, z1 + .22, .07); b(*sorted((c + s*(h + .20), c + s*(h + .27))), z0, z1 + .28, .03); b(*sorted((c + s*(h + .28), c + s*(h + .50))), z0 - .0, z1 + .30, .05); b(*sorted((c + s*(h + .30), c + s*(h + .48))), z1 - .35, z1 + .40, .16); b(*sorted((c + s*(h + .33), c + s*(h + .45))), z1 - .62, z1 - .352, .10)
    b(c - h - .012, c + h + .012, z1 + .012, z1 + .218, .068); b(c - h - .52, c + h + .52, z1 + .40, z1 + .62, .09); pediment(w, c, h + .72, z1 + .74, .62, .36, 'Stone', T); b(c - h - .30, c + h + .30, z0 - .12, z0 + .01, .13)
    if not plain: b(c - h - .05, c + h + .05, BELT + .10, z0 - .20, .05); [b(*sorted((c + s*(h + .27), c + s*(h + .52))), BELT + .02, z0 - .125, .09) for s in (-1, 1)]
hole = lambda c, z0=SILL, z1=HEAD, wide=1.5: (c - wide/2, c + wide/2, z0, z1)


def arched(w, c, r, z0, zs, d=-.30, back=.6, deco=True, cells=None, tone=None):
    """A tall window with a round head; its hole goes up to zs + r + .03."""
    head(w, c, r, zs, zs + r + .031, back, 0., 'Stone', STONE if tone is None else tone); zz = z0 + (zs - z0)*.62; sheet(w, [c - r, c, c + r], [z0, zz, zs], d - .008, (1., 1., 1.), cells or rooms, WOOD, .08, .05, 'Paint'); fan(w, c, r, zs, d, cells=cells or rooms, frame=WOOD, framemat='Paint', bars=(.5,), n=14)
    if deco:
        hoop(w, c, r + .003, r + .20, zs, -.1, .07, 'Stone', TRIM); hoop(w, c, r + .20, r + .32, zs, -.1, .12, 'Stone', TRIM); prism(w, [(c - .13, zs + r - .03), (c + .13, zs + r - .03), (c + .20, zs + r + .48), (c - .20, zs + r + .48)], -.1, .20, 'Stone', TRIM)
        for s in (-1, 1): boxes(w, *sorted((c + s*(r + .003), c + s*(r + .34))), zs - .16, zs, -.1, .15, 'Stone', TRIM); boxes(w, *sorted((c + s*(r + .003), c + s*(r + .28))), z0, zs - .16, -.1, .07, 'Stone', TRIM)
ahole = lambda c, r, z0, zs: (c - r, c + r, z0, zs + r + .03)


def shutter(w, c, wide, z1=SHUT):
    """A shop opening closed with a roller shutter."""
    h = wide/2; boxes(w, c - h, c + h, .06, z1, -.40, -.30, 'Paint', SHUTTER); z = np.arange(.14, z1 - .05, .115); boxes(w, c - h, c + h, z, z + .05, -.31, -.285, 'Paint', SHUTTER*1.08); boxes(w, c - h - .02, c + h + .02, -3., .08, -.5, .03, 'Stone', TRIM*.8)
shole = lambda c, wide, z1=SHUT: (c - wide/2, c + wide/2, .06, z1)


# ---- balconies, pipes, carving ------------------------------------------------------------
def bracket(w, u, z, deep, wide=.30, high=.95):
    """A scrolled console: an S seen from the side, a little wider plate on top."""
    boxes(w, u - wide/2 - .03, u + wide/2 + .03, z - .10, z, -.05, deep*.97, 'Stone', TRIM); q = Way([w.at(u, 0, -.3)[:2], w.at(u, 0, deep)[:2]]); t = np.linspace(0, np.pi*.92, 9); top, low = z - .099, z - high; a, b = .17, .115
    A = [(deep*.92 - a + a*np.cos(x), top - a - a*np.sin(x)) for x in np.linspace(-np.pi/2, np.pi*.85, 10)]; B = [(b*1.05 + .02 + b*np.cos(x), low + b + b*np.sin(x)) for x in np.linspace(.62, -np.pi*.62, 8)]; neck = [(deep*.92 - 2*a - .02, top - a*1.55), (deep*.40, top - high*.50)]
    prism(q, [(max(x, -.05) + .3, y) for x, y in A + neck + B + [(-.05, low + .06), (-.05, top)]], -wide/2, wide/2, 'Stone', TRIM); boxes(w, u - .035, u + .035, low + .25, top - .02, -.05, deep*.30, 'Stone', TRIM)


def balcony(w, a, b, z=BELT, deep=1.15, n=2, rail=True):
    boxes(w, a, b, z - .20, z, -.05, deep, 'Stone', TRIM); boxes(w, a - .05, b + .05, z - .10, z - .04, -.05, deep + .05, 'Stone', TRIM); boxes(w, a + .06, b - .06, z - .30, z - .199, -.05, deep - .10, 'Stone', TRIM)
    for u in np.linspace(a + .35, b - .35, n): bracket(w, u, z - .30, deep - .15)
    if rail:
        lace(w, a + .05, b - .05, z - .01, 1.02, deep - .08)
        for u, s in ((a + .07, 1), (b - .07, -1)): p = [w.at(u, 0., .02)[:2], w.at(u, 0., deep - .10)[:2]]; q = Way(p[::-1] if s > 0 else p); lace(q, 0., q.long, z - .01, 1.02, 0.)


def pipe(w, u, z1=CORNICE - .55, d=.12):
    """A white rain pipe with its big head."""
    k = np.array([.3, 2.2, BELT - .5]); x, y, _ = w.at(u, 0., d + .06); mason.turned(float(x), -float(y), [(0., .25), (.07, .25), (.07, z1), (.15, z1 + .35), (.17, z1 + .62), (.19, z1 + .64), (.19, z1 + .72), (0., z1 + .72)], 10, mat='Paint', tone=PIPE, flat_sides=False); boxes(w, u - .09, u + .09, k, k + .05, -.02, d + .14, 'Paint', PIPE*.8)


def carve(w, R, u, d, tone=TRIM*1.03):
    """Puts a relief (drawn round u = 0, heights as they are) on the wall."""
    old = mason.warp; i = min(np.searchsorted(w.s, u, side='right') - 1, len(w.seg) - 1); n = np.array([*w.seg[i], 0.]); t = np.array([-n[1], n[0], 0.]); o = w.at(u, 0., 0.) if True else 0; o = np.array([*w.p[i], 0.]) + t*(u - w.s[i]); up = np.array([0., 0., 1.]); mason.warp = lambda V, N: (o + V[:, :1]*t + V[:, 1:2]*n + V[:, 2:]*up, N[:, :1]*t + N[:, 1:2]*n + N[:, 2:]*up)
    try: R.lay(d, tone, 'Stone')
    finally: mason.warp = old


def scrollwork(half, z0, z1, mask=True):
    """A field with a mask between two scrolls."""
    R = Relief(-half, half, z0, z1, .024); m = (z0 + z1)/2; h = z1 - z0
    for k, x in enumerate(np.arange(h*.72, half - h*.12, h*.62)): R.spiral(x, m, h*.34, 1.4, .035, .06, 0., np.pi, 1 if k % 2 else -1); R.leaf(x + h*.2, m - h*.1, h*.45, h*.12, .8 if k % 2 else -.8, .05); R.leaf(x + h*.1, m + h*.15, h*.40, h*.10, 2.2, .05)
    R.both()
    if mask: R.face(0., m, h*.42, .13)
    return R


def cartouche():
    """The arms over a cut corner: an oval shield with a crown, garlands of fruit, palm leaves."""
    z = 14.25; R = Relief(-1.60, 1.60, 13.15, 15.48, .024); R.blob(0, z, .42, .58, .20); R.ring(0, z, .50, .09, .20, .02, squash=1.32); R.ring(0, z, .30, .03, .05, .18, squash=1.35); R.fan(0, z + .66, .52, 5, 1.7, np.pi/2, .17); R.fan(0, z - .72, .34, 5, 1.8, -np.pi/2, .13); R.spiral(.62, z + .52, .20, 1.4, .05, .11, 0., np.pi, 1); R.spiral(.60, z - .52, .18, 1.4, .05, .10, 0., np.pi, -1)
    for k in range(10): f = k/9; y = z + .28 - .62*np.sin(np.pi*(.10 + .85*f)); R.blob(.62 + .86*f, y, .15, .15, .18); R.blob(.66 + .84*f, y - .15, .10, .10, .18); R.blob(.60 + .86*f, y + .16, .09, .09, .15)
    for k in range(7): R.leaf(.62 + .05*k, z + .12 + .05*k, .80 - .05*k, .09, .22 + .15*k, .11)
    for k in range(4): R.leaf(1.42, z + .30, .34, .08, -np.pi/2 + .35*(k - 1.5), .12); R.leaf(1.45, z + .1 - .15*k, .30, .07, -1.9 + .1*k, .10)
    return R.both()


# ---- pieces of front ----------------------------------------------------------------------
def body(w, a, b, holes, upto=FRIEZE, end=0., back=.6):
    """The wall itself with its rough stone foot. end: how far the foot stays back from both ends."""
    holed(w, a, b, -3., upto, holes, 'Stone', STONE, back); a, b = a + end, b - end; low = [h for h in holes if h[2] < 1]; blocks(w, a, b, FOOT, RUST, [(p - .16, q + .16, lo, hi + .20) for p, q, lo, hi in holes if lo < 2], .405, 1.35, tone=STONE*1.02)
    e = [a] + [x for h in sorted(low) for x in (h[0] - .012, h[1] + .012)] + [b]; boxes(w, e[0::2], e[1::2], -3., FOOT, -.3, .11, 'Stone', TRIM*.92, 0., 3.6, own=False)
    for p, q, lo, hi in low: boxes(w, [p - .14, q + .012], [p - .012, q + .14], FOOT, hi + .18, -.05, .045, 'Stone', TRIM); boxes(w, p - .012, q + .012, hi + .012, hi + .18, -.05, .045, 'Stone', TRIM)


def bands(w, a, b, frieze=True):
    run(w, [(-.1, RUST + .02), (.08, RUST + .02), (.10, RUST + .12), (.05, RUST + .16), (.05, BELT - .42), (.12, BELT - .38), (.20, BELT - .24), (.20, BELT - .14), (.06, BELT - .06), (-.1, BELT - .06)], 'Stone', TRIM, a, b); run(w, [(-.1, SILL - .13), (.06, SILL - .13), (.10, SILL - .07), (.10, SILL - .01), (-.1, SILL - .01)], 'Stone', TRIM, a, b)
    if frieze: run(w, [(-.6, FRIEZE), (.06, FRIEZE), (.12, FRIEZE + .08), (.12, FRIEZE + .15), (.03, FRIEZE + .20), (.03, FRIEZE + .52), (-.6, FRIEZE + .52)], 'Stone', TRIM, a, b); cornice(w, a, b, FRIEZE + .52, CORNICE)


def cornice(w, a, b, z, top, out=.78, closed=False):
    h = top - z; k = z + h*.42; run(w, [(-.6, z), (.05, z), (.09, z + .05), (.09, k), (out - .08, k + .02), (out - .08, k + h*.26), (out - .02, k + h*.32), (out, k + h*.50), (-.6, top)], 'Stone', TRIM, None if closed else a, None if closed else b); c = w.cut(a, b, 1e9)
    for p, q in zip(c[:-1], c[1:]):
        n = max(1, round((q - p)/.52)); u = p + (np.arange(n) + .5)*(q - p)/n; boxes(w, u - .09, u + .09, k - .20, k + .001, .05, out - .20, 'Stone', TRIM); boxes(w, u - .075, u + .075, k - .27, k - .198, .05, out*.42, 'Stone', TRIM)


def crest(w, a, b, posts):
    """Stone posts on the roof edge with iron rails between them."""
    for u in posts: boxes(w, u - .34, u + .34, CORNICE - .06, RAIL, -.42, .16, 'Stone', TRIM); boxes(w, u - .42, u + .42, RAIL, RAIL + .14, -.50, .24, 'Stone', TRIM)
    for p, q in zip(posts[:-1], posts[1:]): lace(w, p + .34, q - .34, CORNICE - .03, .92, -.13, pitch=.34); boxes(w, p + .34, q - .34, CORNICE - .05, CORNICE + .03, -.25, 0., 'Stone', TRIM)


def pillar(w, u0, u1, z0, z1, d=.11): blocks(w, u0, u1, z0, z1, (), .36, 3., .05, d, tone=TRIM)          # a strip of cut stone


# ---- the front to Taghiyev Street ---------------------------------------------------------
def lifted(w, a, b, d=OUT): return Way([tuple(w.at(np.array(a), 0., d)[:2]), tuple(w.at(np.array(b), 0., d)[:2])]) if w.s[0] < a and b < w.s[-1] else None


def tower(k, u):
    w = lifted(w0, u, u + WIDE); c = WIDE/2; H_ = [hole(c, BELT + .12, HEAD, 1.15), hole(c, 13.75, 15.5, .95), shole(c, 1.45, 3.3)]; body(w, 0., WIDE, H_, TOWERTOP - .8, .012, 1.); gabled(w, c, BELT + .12, HEAD, 1.15, True); shutter(w, c, 1.45, 3.3); sash(w, c, 13.75, 15.5, .95)
    [pillar(w, a, b, SILL, 11.45) for a, b in ((.02, .42), (WIDE - .42, WIDE - .02))]; [pillar(w, a, b, 13.1, TOWERTOP - 1.0, .09) for a, b in ((.02, .50), (WIDE - .50, WIDE - .02))]; bands(w, .012, WIDE - .012, False)
    run(w, [(-.1, 12.35), (.08, 12.35), (.12, 12.48), (.30, 12.55), (.30, 12.68), (.36, 12.76), (-.1, 12.86)], 'Stone', TRIM, .012, WIDE - .012); boxes(w, .30, WIDE - .30, 10.95, 11.0, -.05, .08, 'Stone', TRIM); boxes(w, .30, WIDE - .30, 11.95, 12.0, -.05, .08, 'Stone', TRIM); carve(w, scrollwork(.95, 11.02, 11.93), c, .0); [boxes(w, *sorted((c + s*1.0, c + s*1.32)), 11.0, 12.30, -.05, .16, 'Stone', TRIM) for s in (-1, 1)]
    boxes(w, [c - .62, c + .487], [c - .487, c + .62], 13.65, 15.65, -.05, .06, 'Stone', TRIM); boxes(w, c - .62, c + .62, 15.65, 15.80, -.05, .10, 'Stone', TRIM); boxes(w, c - .65, c + .65, 13.58, 13.74, -.05, .12, 'Stone', TRIM)
    # the tower behind and over it, its roof like a bell with four sides
    n = -np.array(w.seg[0]); p, q = w.p[0], w.p[1]; dd = 4.2; O = [tuple(p), tuple(q), tuple(q + n*dd), tuple(p + n*dd)]; v = bays.loop(O + O[:1])
    tt = unit(np.array(q) - p)*.015; I = [tuple(p + tt), tuple(q - tt), tuple(q - tt + n*dd), tuple(p + tt + n*dd)]; vi = bays.loop(I + I[:1])
    for i in (1, 2, 3): holed(vi, vi.s[i], vi.s[i + 1], CORNICE - .4, TOWERTOP - .8, (), 'Stone', STONE, .5)
    cornice(v, 0., v.long, TOWERTOP - .8, TOWERTOP, .74, True); m = (p + q)/2 + n*dd/2; t = np.array([-w.seg[0][1], w.seg[0][0]]); z0 = TOWERTOP - .03
    prof = [(2.28, z0), (2.28, z0 + .55), (2.10, z0 + .62)] + [(.34 + 1.70*(1 - t)**.72, z0 + .62 + (DOME - z0 - .62)*t) for t in np.array([.0, .12, .25, .4, .55, .7, .82, .92, .985])] + [(.46, DOME), (.46, DOME + .14)]
    f = lambda h: [np.array([*(m + t*h*sx - n*h*sy), 0.]) for sx, sy in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    for (h0, a), (h1, b) in zip(prof[:-1], prof[1:]):
        A, B = f(h0), f(h1)
        for i in range(4): j = (i + 1) % 4; Q = np.array([A[i] + [0, 0, a], A[j] + [0, 0, a], B[j] + [0, 0, b], B[i] + [0, 0, b]]); g = np.cross(Q[2] - Q[0], Q[3] - Q[1]); lay('Metal', Q, np.tile(unit(g), (4, 1)), quads(1), np.array([(0, a), (2*h0, a), (h0 + h1, b), (h0 - h1, b)])/2., ZINC)
    for z, h in ((prof[0][1], prof[0][0]), (prof[-1][1], prof[-1][0])): cw.top([tuple(x[:2]) for x in f(h)], z, 'Metal', ZINC, z > 20, 2.)
    mason.turned(float(m[0]), -float(m[1]), [(.0, DOME + .13), (.16, DOME + .13), (.10, DOME + .5), (.06, DOME + .7), (.035, SPIKE), (0., SPIKE)], 8, mat='Paint', tone=ZINC, flat_sides=False)


def hall(a, b):
    w = lifted(w0, a, b); L = b - a; n = 4; p = L/n; C = p*(np.arange(n) + .5); r = 1.12; zs = 11.65; H_ = [ahole(c, r, BELT + .06, zs) for c in C] + [shole(c, 1.75) for c in C]; body(w, 0., L, H_, HALLTOP - .75, .012, .9); bands(w, .012, L - .012, False)
    for c in C: arched(w, c, r, BELT + .06, zs, -.50, .9, cells=big); shutter(w, c, 1.75)
    for u in p*np.arange(n + 1):                   # slender columns before the piers
        for x in ((u - .27, u + .27) if 0 < u < L - .1 else (u + .22,) if u < .1 else (u - .22,)):
            q = w.at(x, 0., .22); mason.turned(float(q[0]), -float(q[1]), [(.25, SILL - .02), (.25, SILL + .14), (.19, SILL + .20), (.17, SILL + .30), (.16, 10.55), (.19, 10.62), (.17, 10.68), (.25, 11.02), (.27, 11.06), (.27, 11.16), (0., 11.16)], 14, mat='Stone', tone=TRIM, flat_sides=False)
        lo, hi = max(.01, u - .58), min(L - .01, u + .58); boxes(w, lo, hi, 11.16, 11.50, -.05, .46, 'Stone', TRIM); boxes(w, max(.005, lo - .05), min(L - .005, hi + .05), 11.40, 11.485, -.05, .52, 'Stone', TRIM); boxes(w, lo, hi, BELT + .0, SILL, -.05, .44, 'Stone', TRIM)
    for u in p*np.arange(1, n): R = Relief(-.42, .42, 13.0, 13.84, .024); R.ring(0, 13.42, .30, .07, .07); R.blob(0, 13.42, .19, .19, .09); carve(w, R, u, .0)
    run(w, [(-.1, 14.3), (.05, 14.3), (.09, 14.38), (.09, 14.46), (-.1, 14.5)], 'Stone', TRIM, .012, L - .012); cornice(w, 0., L, HALLTOP - .75, HALLTOP)
    # the hall behind it: plain walls over the other roofs, a low roof with a skylight
    n2 = -np.array(w.seg[0]); p0, p1 = w.p[0] + n2*.02, w.p[1] + n2*.02; dd = 9.; t = np.array([-w.seg[0][1], w.seg[0][0]]); O = [tuple(p0 + t*.02), tuple(p1 - t*.02), tuple(p1 - t*.02 + n2*dd), tuple(p0 + t*.02 + n2*dd)]; v = bays.loop(O + O[:1]); [holed(v, v.s[i], v.s[i + 1], CORNICE - .4, HALLTOP - .1, (), 'Stone', STONE*.95, .5) for i in (1, 2, 3)]
    e = [np.array(x) for x in O]; mid = [(e[0] + e[3])/2 + t*3.2, (e[1] + e[2])/2 - t*3.2]; z = HALLTOP - .12; zr = HALLTOP + 1.5; E = [np.array([*x, z]) for x in (e[0] + n2*.3, e[1] + n2*.3, e[2] - n2*-.25, e[3] - n2*-.25)]; M = [np.array([*x, zr]) for x in mid]
    for Q in ([E[0], E[1], M[1], M[0]], [E[2], E[3], M[0], M[1]], [E[1], E[2], M[1]], [E[3], E[0], M[0]]): Q = np.array(Q); g = unit(np.cross(Q[1] - Q[0], Q[2] - Q[0])); lay('Metal', Q, np.tile(g, (len(Q), 1)), quads(1) if len(Q) == 4 else np.array([(0, 1, 2)]), Q[:, :2]/2., ZINC*.75)
    Q = np.array(E)[::-1]; lay('Metal', Q, np.tile([0, 0, -1.], (4, 1)), quads(1), Q[:, :2]/2., ZINC*.5)


def front():
    L = S[1]; w = w0; zones = [(0., TOWERS[0]), (30.3, TOWERS[2]), (TOWERS[3] + WIDE, L)]; H_ = []; G = []
    for i, (a, b) in enumerate(zones):
        if i == 1: C = [32.2, 35.5, 44.2, 47.5]; m = (a + b)/2
        else: C = [a + 2.35, a + 6.95] if i == 0 else [b - 6.95, b - 2.35]
        h = [hole(c) for c in C] + [shole(c, (2.7, 1.7, 1.95)[i]) for c in C]
        if i == 1: h += [ahole(m + s*2.0, .62, BELT + .06, 9.2) if s else ahole(m, .82, BELT + .06, 9.2) for s in (-1, 0, 1)] + [(m - .85, m + .85, .06, 3.35)]
        body(w, a, b, h); bands(w, a, b); [gabled(w, c) for c in C]; [shutter(w, c, (2.7, 1.7, 1.95)[i]) for c in C]
        if i == 1: porch(w, m); posts = np.linspace(a + .4, b - .4, 5)
        else: posts = np.linspace(a + .9, b - .4, 3) if i == 0 else np.linspace(a + .4, b - .9, 3)
        crest(w, a, b, posts); [pipe(w, u) for u in ((b - .30,) if i == 0 else (a + .30, b - .30) if i == 1 else (a + .30,))]
    [tower(k, u) for k, u in enumerate(TOWERS)]; [hall(*h) for h in HALLS]
    for a, b in ((TOWERS[0] + .1, TOWERS[1] + WIDE - .1), (TOWERS[2] + .1, TOWERS[3] + WIDE - .1)): balcony(lifted(w0, a - .05, b + .05), .05, b - a + .05, BELT + .05, 1.20, 7)


def porch(w, m):
    """The door: two columns with a small gable, a balcony on two big brackets over it."""
    for s in (-1, 0, 1): arched(w, m + s*2.0, .62 if s else .82, BELT + .06, 9.2)
    balcony(w, m - 3.1, m + 3.1, BELT + .02, 1.25, 2); sheet(w, [m - .85, m, m + .85], [.10, 2.45, 3.35], -.38, (1., 1., 1.), rooms, WOOD, .12, .06, 'Paint'); boxes(w, m - .73, m + np.array([-.14, .73]), .22, 1.0, -.4, -.31, 'Paint', WOOD) if False else [boxes(w, m + a, m + b, .22, 1.05, -.42, -.30, 'Paint', WOOD) for a, b in ((-.74, -.13), (.13, .74))]
    for s in (-1, 1): q = w.at(m + s*1.22, 0., .42); mason.turned(float(q[0]), -float(q[1]), [(.27, .56), (.27, .70), (.21, .76), (.20, .86), (.19, 1.7), (.17, 3.28), (.20, 3.32), (.20, 3.38), (.25, 3.46), (0., 3.46)], 16, mat='Stone', tone=TRIM, flat_sides=False); boxes(w, m + s*1.22 - .30, m + s*1.22 + .30, -3., .58, -.05, .72, 'Stone', TRIM); boxes(w, m + s*1.22 - .27, m + s*1.22 + .27, 3.455, 3.56, -.05, .68, 'Stone', TRIM)
    boxes(w, m - 1.55, m + 1.55, 3.56, 3.88, -.05, .62, 'Stone', TRIM); pediment(w, m, 1.72, 3.98, .52, .80, 'Stone', TRIM); boxes(w, m - .85, m + .85, -3., .10, -.6, .35, 'Stone', TRIM*.8); boxes(w, m - .80, m + .80, -3., .05, -.6, .75, 'Stone', TRIM*.8)


# ---- the cut corners ----------------------------------------------------------------------
def corner(i, bay, date=None):
    w = w0; a, b = S[i], S[i + 1]; m = (a + b)/2; L = b - a; r = .92; H_ = [ahole(m, r, BELT + .06, 9.45)] + ([shole(m, 2.1)] if not bay else [(m - .62, m + .62, .06, 1.55), (m - .58, m + .58, 1.95, 3.75)]); body(w, a, b, H_); arched(w, m, r, BELT + .06, 9.45, deco=not bay); [pillar(w, p, q, SILL, 11.45, .13) for p, q in ((a + .03, a + .98 - .22*bay), (b - .98 + .22*bay, b - .03))]; bands(w, a, b)
    if not bay: shutter(w, m, 2.1); balcony(w, m - 1.95, m + 1.95, BELT + .02, 1.15, 2)
    else: boxes(w, m - .62, m + .62, .06, 1.55, -.35, -.22, 'Paint', WOOD*1.3); boxes(w, m - .58, m + .58, 1.95, 3.75, -.35, -.12, 'Paint', np.array([.030, .029, .028])); boxes(w, m - .40, m + .40, 2.05, 2.45, -.13, -.09, 'Paint', np.array([.05, .048, .045])); bust(w, m, 2.62); iron_bay(w, m, 3.0, 1.15, 1)
    if date: words(w, date, m, FRIEZE + .22, .02, .28, .07, TRIM*.82, 'Stone', 2.1)
    # the block with the arms on the roof
    hw = L/2; q = Way([w.at(m - hw - 0., 0, -.10)[:2], w.at(m + hw + 0., 0, -.10)[:2]]); c = q.long/2; boxes(q, c - 2.0, c + 2.0, CORNICE - .1, ATTIC, -.75, 0., 'Stone', STONE*1.03, 0., 3.6, own=False); boxes(q, c - 2.2, c + 2.2, ATTIC, ATTIC + .16, -.90, .20, 'Stone', TRIM); boxes(q, c - 2.0, c + 2.0, ATTIC + .16, ATTIC + .42, -.8, .04, 'Stone', TRIM); boxes(q, c - 2.05, c + 2.05, CORNICE - .13, CORNICE + .28, -.8, .12, 'Stone', TRIM)
    for s in (-1, 1): boxes(q, *sorted((c + s*1.62, c + s*2.07)), CORNICE + .28, ATTIC - .001, -.1, .15, 'Stone', TRIM); boxes(q, *sorted((c + s*1.67, c + s*2.03)), 14.45, 15.15, -.08, .30, 'Stone', TRIM); boxes(q, *sorted((c + s*2.0, c + s*2.30)), CORNICE - .16, 14.35, -.65, -.03, 'Stone', TRIM); boxes(q, *sorted((c + s*2.30, c + s*2.48)), CORNICE - .19, 13.75, -.60, -.05, 'Stone', TRIM)
    carve(q, cartouche(), c, .0)


def bust(w, u, z):
    """The portrait in the corner niche, dark metal on dark stone."""
    R = Relief(-.46, .46, z - .1, z + 1.08, .020); R.blob(0, z + .06, .42, .26, .10); R.blob(0, z + .20, .24, .24, .12); R.blob(0, z + .42, .10, .16, .13); R.blob(0, z + .66, .135, .19, .17); R.blob(0, z + .53, .10, .13, .16); carve(w, R, u, -.13, np.array([.105, .10, .092]))


def iron_bay(w, m, wide, deep, n, z0=BELT + .02, z1=11.35):
    """A glazed iron bay: n round-headed lights in front, one at each side, on a stone floor with brackets."""
    h = wide/2; boxes(w, m - h - .08, m + h + .08, z0 - .28, z0, -.05, deep + .08, 'Stone', TRIM); boxes(w, m - h + .05, m + h - .05, z0 - .42, z0 - .279, -.05, deep - .05, 'Stone', TRIM); [bracket(w, u, z0 - .42, deep - .15, .34, 1.05) for u in np.linspace(m - h + .32, m + h - .32, max(2, n + 1))]
    p = [w.at(m - h, 0, .0)[:2], w.at(m - h, 0, deep)[:2], w.at(m + h, 0, deep)[:2], w.at(m + h, 0, .0)[:2]]; v = Way(p); s = v.s; I = BAYIRON; b = lambda a, e, lo, hi, d, k=1.: boxes(v, a, e, lo, hi, -.10, d, 'Frame', I*k)
    lo, sp = z0 + 1.0, 9.55
    for i, k in ((0, 1), (1, n), (2, 1)):
        a, e = s[i], s[i + 1]; pw = (e - a)/k
        b(a, e, z0, lo - .004, .0); b(a, e, z0, z0 + .12, .05); b(a, e, lo - .10, lo, .05); b(a, e, z1 - .42, z1, .02)
        for j in range(k):
            c = a + pw*(j + .5); r = min(pw/2 - .17, 1.22); zz = sp if i == 1 else sp + .3; holed(v, a + pw*j, a + pw*(j + 1), lo, z1 - .42, [(c - r, c + r, lo, zz + r + .03)], 'Frame', I, .10, 0., 9., 2.); head(v, c, r, zz, zz + r + .031, .10, 0., 'Frame', I); q = 3 if r > .7 else 2; sheet(v, np.linspace(c - r, c + r, q + 1), [lo, lo + (zz - lo)*.72, zz], -.058, (1., 1., 1.), big, WOOD*.8, .06, .04, 'Paint'); fan(v, c, r, zz, -.05, cells=big, frame=WOOD*.8, framemat='Paint', bars=(.33, .67) if q == 3 else (.5,)); hoop(v, c, r + .003, r + .09, zz, -.05, .05, 'Frame', I)
            x = np.arange(c - r + .12, c + r - .05, .24); b(x - .07, x + .07, z0 + .30, lo - .25, .03, 1.5)
        for u in (a + .07, e - .07): b(u - .06, u + .06, z0 + .12, z1 - .42, .07)
    f = Way([w.at(m - h - .1, 0, .0)[:2], w.at(m - h - .1, 0, deep + .1)[:2], w.at(m + h + .1, 0, deep + .1)[:2], w.at(m + h + .1, 0, .0)[:2]]); run(f, [(-.35, z1), (.0, z1), (.06, z1 + .10), (.22, z1 + .18), (.22, z1 + .27), (-.35, z1 + .30)], 'Frame', I, 0., f.long)
    A, B, C, D = [w.at(np.array(u), z, d) for u, z, d in ((m - h - .05, z1 + .28, deep + .05), (m + h + .05, z1 + .28, deep + .05), (m + h + .05, z1 + .55, -.05), (m - h - .05, z1 + .55, -.05))]; Q = np.array([A, B, C, D]); lay('Metal', Q, np.tile(unit(np.cross(Q[2] - Q[0], Q[3] - Q[1])), (4, 1)), quads(1), np.zeros((4, 2)), ZINC*.9); [lay('Metal', X, np.tile(unit(np.cross(X[1] - X[0], X[2] - X[0])), (3, 1)), np.array([(0, 1, 2)]), np.zeros((3, 2)), I) for X in (np.array([B, C - [0, 0, .27], C]), np.array([D - [0, 0, .27], A, D]))]; cw.top([tuple(x) for x in np.array(p)], z1 + .02, 'Frame', I*.5, False, 2.)


# ---- the other streets --------------------------------------------------------------------
def side_se():
    """Zarifa Aliyeva Street: two gabled windows at each end, three arches with a long balcony in the middle."""
    w = w0; a, b = S[2], S[3]; L = b - a; m = (a + b)/2; C = [a + 2.35, a + 6.8, b - 6.8, b - 2.35]; A = [m - 3.85, m, m + 3.85]; H_ = [hole(c) for c in C] + [ahole(c, .78, BELT + .06, 9.0) for c in A] + [shole(c, 1.9) for c in C + A]; body(w, a, b, H_); bands(w, a, b); [gabled(w, c) for c in C]; [arched(w, c, .78, BELT + .06, 9.0) for c in A]; [shutter(w, c, 1.9) for c in C + A]
    [pillar(w, c - .42, c + .42, SILL, 11.45, .12) for c in (m - 5.75, m - 1.92, m + 1.92, m + 5.75)]; balcony(w, m - 5.55, m + 5.55, BELT + .02, 1.25, 4); crest(w, a, b, [a + .9, a + 5.0, a + 9.3]); crest(w, a, b, [b - 9.3, b - 5.0, b - .9]); boxes(w, a + 9.6, b - 9.6, CORNICE - .05, RAIL - .1, -.45, -.02, 'Stone', TRIM); boxes(w, a + 9.6, b - 9.6, RAIL - .1, RAIL + .04, -.52, .06, 'Stone', TRIM); [pipe(w, u) for u in (a + 9.0, b - 9.0)]


def side_nw():
    """Abdulkarim Alizade Street: gabled windows, in the middle a long glazed iron bay."""
    w = w0; a, b = S[6], S[7]; m = (a + b)/2; C = [a + 2.35, a + 6.6, b - 6.6, b - 2.35]; A = [m - 3.4, m, m + 3.4]; H_ = [hole(c) for c in C] + [ahole(c, .78, BELT + .06, 9.0) for c in A] + [ahole(m + s*6.6, .62, SILL, 9.0) for s in (-1, 1)] + [shole(c, 1.9) for c in C + A]; body(w, a, b, H_); bands(w, a, b); [gabled(w, c) for c in C]; [arched(w, c, .78, BELT + .06, 9.0, deco=False) for c in A]; [arched(w, m + s*6.6, .62, SILL, 9.0) for s in (-1, 1)]; [shutter(w, c, 1.9) for c in C + A]
    iron_bay(w, m, 10.4, 1.3, 3); crest(w, a, b, [a + .9, a + 5.0, a + 9.0]); crest(w, a, b, [b - 9.0, b - 5.0, b - .9]); boxes(w, a + 9.3, b - 9.3, CORNICE - .05, RAIL - .1, -.45, -.02, 'Stone', TRIM); boxes(w, a + 9.3, b - 9.3, RAIL - .1, RAIL + .04, -.52, .06, 'Stone', TRIM); [pipe(w, u) for u in (a + 8.9, b - 8.9)]


def side_ne():
    """Mammadaliyev Street: a long plain front, four small balconies."""
    w = w0; a, b = S[4], S[5]; n = 18; p = (b - a - 1.6)/n; C = a + .8 + p*(np.arange(n) + .5); door = {2, 6, 11, 15}; H_ = [ahole(c, .66, BELT + .06, 9.0) if k in door else hole(c) for k, c in enumerate(C)] + [shole(c, 1.85) for c in C]; body(w, a, b, H_); bands(w, a, b)
    for k, c in enumerate(C):
        if k in door: arched(w, c, .66, BELT + .06, 9.0); balcony(w, c - 1.3, c + 1.3, BELT + .02, 1.05, 2)
        else: gabled(w, c)
        shutter(w, c, 1.85)
    crest(w, a, b, np.concatenate([[a + .9], (C[1:-1:2] + C[2::2])/2, [b - .9]])); [pipe(w, (C[k] + C[k + 1])/2) for k in (4, 8, 12)]


def roofs():
    x0, x1, y0, y1 = YARD; pave = (.34, .32, .28); z = CORNICE - .12; c = bays.core; e = 1.4
    F = [[(-40.6, -17.3), (38.9, -17.4), (41.8, -14.3), (42.4, y0), (-43.4, y0), (-43.4, -14.2)], [(x1, y0), (42.4, y0), (42.7, y1), (x1, y1)], [(-43.4, y0), (x0, y0), (x0, y1), (-43.1, y1)], [(-43.1, y1), (42.7, y1), (43.0, 14.9), (39.6, 18.2), (-39.9, 22.6), (-43.0, 19.8)]]
    for f in F: cw.top(f, z, 'Pave', pave, True, 2.4)
    for f in ([(-41.8, -15.8), (38.9, -15.9), (40.5, -13.5), (41.0, y0 - e), (-41.9, y0 - e)], [(x1 + e, y0 - e), (41.0, y0 - e), (41.2, y1 + e), (x1 + e, y1 + e)], [(-41.9, y0 - e), (x0 - e, y0 - e), (x0 - e, y1 + e), (-41.8, y1 + e)], [(-41.8, y1 + e), (41.2, y1 + e), (41.4, 13.8), (39., 16.8), (-39.2, 21.0), (-41.6, 18.8)]): c(f, -3., CORNICE - .5)
    # the yard: plain walls looking inwards
    Y = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]; w = bays.loop(Y + Y[:1])
    for i in range(4):
        a, b = w.s[i], w.s[i + 1]; n = max(1, int((b - a)/3.4)); C = a + (np.arange(n) + .5)*(b - a)/n; H_ = [(c - .6, c + .6, *q) for c in C for q in ((1.1, 3.4), (SILL, HEAD))]; holed(w, a, b, -3., CORNICE + .3, H_, 'Stone', STONE*.95, .6); [sash(w, (q[0] + q[1])/2, q[2], q[3], 1.2) for q in H_]
    run(w, [(-.62, CORNICE + .29), (.12, CORNICE + .29), (.12, CORNICE + .42), (-.62, CORNICE + .42)], 'Stone', TRIM); cw.top([(x0 - .5, y0 - .5), (x1 + .5, y0 - .5), (x1 + .5, y1 + .5), (x0 - .5, y1 + .5)], .0, 'Pave', (.30, .28, .25), True, 2.4)
    for x, y, a, b, h in ((22., 2., 5., 3.4, 1.8), (5., 12.5, 4., 3., 1.6), (-20., 13.5, 3., 3., 1.7), (-36., 4., 3., 4., 1.6), (33., -2., 2.4, 2.4, 1.4)): cw.slab([(x, y), (x + a, y), (x + a, y + b), (x, y + b)], z - .02, z + h, 'Stone', STONE*.85); cw.slab([(x - .15, y - .15), (x + a + .15, y - .15), (x + a + .15, y + b + .15), (x - .15, y + b + .15)], z + h, z + h + .12, 'Metal', ZINC*.7)


def build(): front(); side_se(); side_ne(); side_nw(); corner(1, False, '1895 - 1896'); corner(3, False); corner(5, True); corner(7, True); roofs()
