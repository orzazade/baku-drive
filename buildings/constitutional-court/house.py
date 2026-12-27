"""The Constitutional Court: four storeys of cut stone, seven tall arched windows over a row of thirteen, a porch with three carved doors and a balcony; the side bends with the street along the old city wall."""
import numpy as np
import curtain as cw, bays, mason
from curtain import lay, unit
from bays import Way, boxes, holed, sheet, run, head, hoop, fan, balusters, words, blocks, prism, pediment
from sculpt import Relief
from shape import *

STONE, TRIM = np.array([.560, .470, .315]), np.array([.610, .518, .355])
FRAME, DOOR, BRONZE, GREY, GRANITE = np.array([.030, .024, .020]), np.array([.120, .040, .018]), np.array([.045, .030, .012]), np.array([.45, .45, .38]), np.array([.115, .050, .042])
rooms = [*range(24)]; big = [*range(24, 32)] + rooms[:10]
w = bays.loop(P + P[:1]); S = w.s
b = lambda a, e, lo, hi, d, k=1., back=-.05: boxes(w, a, e, lo, hi, back, d, 'Stone', TRIM*k)
two = lambda c, p, q: (c - q, c - p, c + p, c + q)


# ---- windows ------------------------------------------------------------------------------
def sash(c, z0, z1, wide, d=-.28, bars=1, part=.70, cells=None): h = wide/2; sheet(w, np.linspace(c - h, c + h, bars + 1), [z0, z0 + (z1 - z0)*part, z1], d, (1., 1., 1.), cells or rooms, FRAME, .07, .05, 'Paint')
hole = lambda c, wide=1.0, z0=SILL, z1=HEAD: (c - wide/2, c + wide/2, z0, z1)


def framed(c, wide=1.0, top='flat', z0=SILL, z1=HEAD, mate=0):
    """A window of the second floor: toothed frame, keystones under a lintel with a flat, gabled or bowed head. mate: on which side (-1, 1) a second window stands close by, .72 m from the middle between them; the lintel then runs through."""
    h = wide/2; sash(c, z0, z1, wide, bars=2 if wide > 1.1 else 1)
    def lie(out, lo, hi, d): b(c - (.72 if mate < 0 else h + out), c + (.72 if mate > 0 else h + out), lo, hi, d)
    for s in (-1, 1):
        q = lambda p, r: sorted((c + s*(h + p), c + s*(h + r))); b(*q(.012, .20), z0 + .012, z1 + .16, .06)
        if s != mate: n = 7; Z = np.linspace(z0 + .02, z1 + .10, n + 1); b(*q(.20, .33), Z[:-1:2] + .02, Z[1::2] - .02, .045); b(*q(.10, .28), z1 + .17, z1 + .50, .11); b(*q(.13, .25), z1 - .05, z1 + .171, .085)
    b(c - h - .012, c + h + .012, z1 + .012, z1 + .16, .058); prism(w, [(c - .10, z1 + .05), (c + .10, z1 + .05), (c + .16, z1 + .49), (c - .16, z1 + .49)], -.05, .13, 'Stone', TRIM); lie(.30, z1 + .50, z1 + .62, .12); lie(.30, z0 - .145, z0 + .012, .12)
    if top == 'flat': lie(.40, z1 + .62, z1 + .72, .26); lie(.46, z1 + .72, z1 + .80, .33)
    elif top == 'gable': pediment(w, c, h + .455, z1 + .74, .48, .32, 'Stone', TRIM)
    else:
        b(c - h - .62, c + h + .62, z1 + .62, z1 + .74, .30); a = np.linspace(0, np.pi, 15); R, r = h + .62, .62; prism(w, [(c + R*np.cos(x), z1 + .735 + r*np.sin(x)**.8) for x in a], -.05, .16, 'Stone', TRIM); o = [(c + (R + .05)*np.cos(x), z1 + .74 + (r + .08)*np.sin(x)**.8) for x in a]; i = [(c + (R - .14)*np.cos(x), z1 + .74 + (r - .08)*np.sin(x)**.8) for x in a]
        for k in range(14): prism(w, [o[k], o[k + 1], i[k + 1], i[k]], -.04, .34, 'Stone', TRIM)
        R_ = Relief(-.95, .95, z1 + .78, z1 + 1.32, .024); R_.fan(0, z1 + .80, .36, 7, 2.6, np.pi/2, .06); R_.spiral(.52, z1 + .98, .13, 1.3, .03, .05, 0., np.pi, 1); R_.both(); carve(R_, c, .155)
        for s in (-1, 1): b(*sorted((c + s*(h + .34), c + s*(h + .58))), z0 - .1, z1 + .62, .098); b(*sorted((c + s*(h + .32), c + s*(h + .60))), z1 + .2, z1 + .5, .15)
    b(c - h - .02, c + h + .02, BAND + .22, z0 - .26, .03); [b(*sorted((c + s*(h + .10), c + s*(h + .30))), BAND + .06, z0 - .17, .07) for s in (-1, 1) if s != mate]


def arch(c, r=RAD, z0=SILL3, zs=SPRING, deco=True, d=-.30, back=.6):
    head(w, c, r, zs, zs + r + .031, back, 0., 'Stone', STONE); n = 3 if r > .6 else 2; sheet(w, np.linspace(c - r, c + r, n + 1), [z0, z0 + .42, zs - .52, zs], d - .008, (1., 1., 1.), big, FRAME, .07, .05, 'Paint'); fan(w, c, r, zs, d, cells=big, frame=FRAME, framemat='Paint', bars=(.33, .67) if n == 3 else (.5,), n=14)
    if not deco: hoop(w, c, r + .003, r + .13, zs, -.1, .05, 'Stone', TRIM, foot=z0); b(c - r - .2, c + r + .2, z0 - .12, z0 + .012, .10); return
    hoop(w, c, r + .003, r + .13, zs, -.1, .05, 'Stone', TRIM, foot=z0); hoop(w, c, r + .13, r + .30, zs - .35, -.1, .11, 'Stone', TRIM) if False else hoop(w, c, r + .13, r + .28, zs, -.1, .11, 'Stone', TRIM, foot=zs - .55)
    prism(w, [(c - .11, zs + r + .02), (c + .11, zs + r + .02), (c + .18, zs + r + .55), (c - .18, zs + r + .55)], -.1, .19, 'Stone', TRIM); b(c - .28, c + .28, zs + r + .55, zs + r + .64, .23); b(c - r - .22, c + r + .22, z0 - .13, z0 + .012, .12); b(c - r - .1, c + r + .1, LEDGE + .30, z0 - .22, .03)
ahole = lambda c, r=RAD, z0=SILL3, zs=SPRING: (c - r, c + r, z0, zs + r + .03)


def small(c, wide=.72, frame=True):
    """Two small windows under the roof."""
    for s in (-1, 1): sheet(w, [c + s*.69 - wide/2, c + s*.69 + wide/2], [SILL4, HEAD4], -.26, (1., 1., 1.), rooms, FRAME, .07, .05, 'Paint')
    if frame: b(c - 1.28, c + 1.28, SILL4 - .16, SILL4 + .012, .10); b(c - 1.20, c + 1.20, SILL4 - .42, SILL4 - .16, .05); b(c - 1.32, c + 1.32, SILL4 - .52, SILL4 - .42, .13); b(c - .34, c + .34, SILL4 - .36, SILL4 - .20, .08); b(np.array([c - .69 - wide/2 - .14, c + .69 + wide/2 + .012]), np.array([c - .69 - wide/2 - .012, c + .69 + wide/2 + .14]), SILL4 + .013, HEAD4 + .2, .035)
sholes = lambda c, wide=.72: [(c + s*.69 - wide/2, c + s*.69 + wide/2, SILL4, HEAD4) for s in (-1, 1)]


def shopwin(c, wide, z0=SILL0, z1=HEAD0, bars=3): sash(c, z0, z1, wide, -.32, bars, .76, big); b(c - wide/2 - .16, c + wide/2 + .16, z0 - .15, z0 + .012, .12)


def carve(R, u, d, tone=TRIM*1.02):
    """Puts a relief (drawn round u = 0, heights as they are) on the wall."""
    old = mason.warp; i = min(np.searchsorted(w.s, u, side='right') - 1, len(w.seg) - 1); n = np.array([*w.seg[i], 0.]); t = np.array([-n[1], n[0], 0.]); o = np.array([*w.p[i], 0.]) + t*(u - w.s[i]); up = np.array([0., 0., 1.]); mason.warp = lambda V, N: (o + V[:, :1]*t + V[:, 1:2]*n + V[:, 2:]*up, N[:, :1]*t + N[:, 1:2]*n + N[:, 2:]*up)
    try: R.lay(d, tone, 'Stone')
    finally: mason.warp = old


# ---- what runs along all three street sides -----------------------------------------------
def bands(a, e):
    run(w, [(-.1, BELT), (.08, BELT), (.12, BELT + .10), (.20, BELT + .16), (.20, BELT + .24), (.05, BELT + .30), (.05, BAND - .20), (.12, BAND - .14), (.16, BAND - .04), (.16, BAND + .02), (-.1, BAND + .06)], 'Stone', TRIM, a, e)
    run(w, [(-.1, SILL - .16), (.05, SILL - .16), (.09, SILL - .10), (.09, SILL - .02), (-.1, SILL)], 'Stone', TRIM, a, e)
    run(w, [(-.6, LEDGE - .72), (.05, LEDGE - .72), (.09, LEDGE - .62), (.09, LEDGE - .22), (.38, LEDGE - .20), (.38, LEDGE - .06), (.44, LEDGE), (.44, LEDGE + .05), (-.6, LEDGE + .16)], 'Stone', TRIM, a, e)
    run(w, [(-.6, WALL), (.05, WALL), (.10, WALL + .10), (.10, WALL + .40), (.66, WALL + .42), (.66, WALL + .62), (.76, WALL + .74), (.80, WALL + .88), (-.6, EAVES)], 'Stone', TRIM, a, e)
    k = w.cut(a, e, 1e9)
    for p, q in zip(k[:-1], k[1:]):
        for z, out, step, wd in ((LEDGE - .20, .30, 1.05, .12), (WALL + .42, .54, 1.05, .20)):
            n = max(1, round((q - p)/step)); u = p + (np.arange(n) + .5)*(q - p)/n; b(u - wd/2, u + wd/2, z - .24, z + .001, out, 1., .0); b(u - wd/2 + .012, u + wd/2 - .012, z - .34, z - .238, out*.5, 1., .0)
        n = max(1, round((q - p)/.23)); u = p + (np.arange(n) + .5)*(q - p)/n; prisms(u, BELT + .32, BAND - .22, .075)


def prisms(u, z0, z1, d):
    """The carved band: a row of round flowers, each a flat pointed knob."""
    m, r = (z0 + z1)/2, (z1 - z0)*.46; a = np.linspace(0, 2*np.pi, 9)[:-1]
    A = np.stack([w.at(u + r*np.cos(x), m + r*np.sin(x), .045) for x in a], 1); O = w.at(u, m, d + .03); K = np.stack([A, np.roll(A, -1, 1), np.repeat(O[:, None], 8, 1)], 2).reshape(-1, 3, 3); g = unit(np.cross(K[:, 1] - K[:, 0], K[:, 2] - K[:, 0])); lay('Stone', K.reshape(-1, 3), np.repeat(g, 3, 0), np.arange(len(K)*3).reshape(-1, 3), np.zeros((len(K)*3, 2)), TRIM)


def body(a, e, holes, foot=True):
    """The wall with its cut stone: deep on the ground floor, flatter beside the windows of the second one."""
    holed(w, a, e, -3., WALL, holes, 'Stone', STONE, .6); a, e = a + .03*(a == 0), e - .03*(e == S[3]); low = [h for h in holes if h[2] < 1.5]; blocks(w, a, e, FOOT + .02, BELT - .06, [(p - .02, q + .02, lo - .16, hi + .02) for p, q, lo, hi in holes if lo < BELT], .37, 2.6, .03, .05, tone=STONE*1.02)
    blocks(w, a, e, SILL + .02, LEDGE - .78, [(p - .30, q + .30, lo - .2, hi + .9) for p, q, lo, hi in holes if BELT < lo < 8], .42, 3.4, .03, .03, tone=STONE*1.01)
    blocks(w, a, e, LEDGE + .18, WALL - .02, [(p - .02, q + .02, lo - .02, hi + .02) for p, q, lo, hi in holes if lo > 12], .42, 40., .022, .022, tone=STONE*1.01)
    x = [a] + [v for h in sorted(low) if h[2] < FOOT for v in (h[0] - .012, h[1] + .012)] + [e]; boxes(w, x[0::2], x[1::2], -3., FOOT, -.003, .12, 'Stone', TRIM*.9, 0., 3.6, own=False)


# ---- the front ----------------------------------------------------------------------------
def front():
    L = S[1]; H_ = [hole(c, 1.25 if k == 6 else 1.0) for k, c in enumerate(SECOND)] + [ahole(c) for c in ARCHES] + [h for c in ARCHES for h in sholes(c)] + [hole(c, q, SILL0, HEAD0) for c, q in WIDE0] + [hole(c, 1.85, .285, 3.55) for c in DOORS]; body(0., L, H_)
    for k, c in enumerate(SECOND): framed(c, 1.25 if k == 6 else 1.0, 'bow' if k == 6 else 'gable' if k in (2, 3, 9, 10) else 'flat')
    for c in ARCHES: arch(c); small(c)
    for c, q in WIDE0: shopwin(c, q)
    for u in PILASTERS:                            # flat columns through the two upper storeys, on two scrolled brackets
        b(u - .50, u + .50, LEDGE + .62, LEDGE + .80, .26); b(u - .44, u + .44, LEDGE + .80, 19.45, .12); b(u - .48, u + .48, LEDGE + .80, LEDGE + 1.06, .18); b(u + np.array([-.36, .14]), u + np.array([-.14, .36]), LEDGE + .12, LEDGE + .622, .20); b(u + np.array([-.33, .17]), u + np.array([-.17, .33]), LEDGE + .13, LEDGE + .35, .27)
        f = u - .34 + .136*np.arange(6); b(f - .028, f + .028, 14.2, 16.3, .155); b(u - .48, u + .48, 19.45, 19.53, .17); b(u - .42, u + .42, 19.53, 19.86, .13); b(u - .56, u + .56, 19.86, 20.02, .24); b(u - .50, u + .50, 20.02, WALL + .02, .14)
        for s in (-1, 1): hoop(w, u + s*.42, .045, .125, 19.72, .05, .21, 'Stone', TRIM, 8); b(*sorted((u + s*.30, u + s*.54)), 19.60, 19.722, .205)
    porch()


def porch():
    a, e, o = PORCH; p, q = w.at(a, 0, o)[:2], w.at(e, 0, o)[:2]; v = Way([w.at(a, 0, 0.)[:2], p, q, w.at(e, 0, 0.)[:2]]); s = v.s; f = lambda x: s[1] + x - a; B = lambda x0, x1, lo, hi, d, k=1., back=-.05: boxes(v, f(x0), f(x1), lo, hi, back, d, 'Stone', TRIM*k)
    for c in DOORS:                                # carved leaves with a round light over them, a stone frame
        h = .925; boxes(w, c - h, c + h, .30, 3.55, -.42, -.34, 'Paint', DOOR*.8); boxes(w, [c - h, c + h - .11, c - .05], [c - h + .11, c + h, c + .05], [.32, .32, .33], [3.53, 3.53, 3.52], -.35, -.22, 'Paint', DOOR); boxes(w, c - h + .11, c + h - .11, [.32, 2.35, 3.43], [.48, 2.50, 3.53], -.35, -.23, 'Paint', DOOR)
        for x in (-.44, .44):
            sheet(w, [c + x - .27, c + x + .27], [1.25, 2.22], -.31, (1., 1., 1.), rooms, DOOR, .06, .05, 'Paint'); boxes(w, c + x - .27, c + x + .27, .62, 1.10, -.35, -.27, 'Paint', DOOR*1.2); boxes(w, c + x - .16, c + x + .16, .74, .98, -.35, -.24, 'Paint', DOOR); boxes(w, c - .10 if x < 0 else c + .06, c - .06 if x < 0 else c + .10, 1.15, 1.6, -.23, -.18, 'Paint', BRONZE*3)
        fan(w, c, .70, 2.56, -.31, cells=rooms, frame=DOOR, framemat='Paint', bars=(.25, .5, .75), n=12); hoop(w, c, .703, .80, 2.56, -.35, -.24, 'Paint', DOOR); b(two(c, h + .022, h + .26)[0::2], two(c, h + .022, h + .26)[1::2], .30, 3.80, .10); b(c - h - .012, c + h + .012, 3.562, 3.80, .10)
    for c in (9.2, 13.25, 14.42, 18.13, 19.30, 23.35):              # piers of cut stone
        for z in np.arange(.75, 3.9, .40): boxes(w, c - .40, c + .40, z + .015, z + .385, -.003, o - .06, 'Stone', TRIM)
        boxes(w, c - .36, c + .36, .3, 4.0, -.003, o - .11, 'Stone', TRIM*.95); boxes(w, c - .47, c + .47, -3., .745, -.003, o + .02, 'Stone', TRIM*.95); boxes(w, c - .45, c + .45, 3.965, 4.09, -.003, o - .01, 'Stone', TRIM)
    run(v, [(-.55, 4.08), (.0, 4.08), (.03, 4.16), (.0, 4.20), (.0, 4.66), (.08, 4.72), (.12, 4.80), (.36, 4.86), (.36, 5.0), (.42, 5.06), (-.55, 5.09)], 'Stone', TRIM, 0., v.long); cw.slab([tuple(w.at(a + .3, 0, -.02)[:2]), tuple(w.at(a + .3, 0, o - .3)[:2])][::1] + [tuple(w.at(e - .3, 0, o - .3)[:2]), tuple(w.at(e - .3, 0, -.02)[:2])], 4.62, 5.06, 'Stone', TRIM)
    words(v, 'AZƏRBAYCAN RESPUBLİKASININ KONSTİTUSİYA MƏHKƏMƏSİ', f((a + e)/2), 4.29, .025, .27, .04, BRONZE, 'Paint', 12.4)
    posts = np.array([a - .05, a + 5.25, e - 5.25, e + .05]); balusters(v, f(a), f(e), 5.07, 1.08, .06, .22, .24, 'Stone', TRIM, 6, f(posts*1.) if False else [f(x) for x in np.clip(posts, a + .2, e - .2)])
    for i, r in ((0, (.0, s[1] - .15)), (2, (s[2] + .15, v.long))): balusters(v, *r, 5.07, 1.08, .06, .22, .24, 'Stone', TRIM, 6)
    for x in (a + 1.6, e - 1.6): m = w.at(x, 0, o - .75); mason.turned(float(m[0]), -float(m[1]), [(0., 5.06), (.20, 5.06), (.20, 6.1), (.12, 6.16), (.07, 6.3), (.20, 6.5), (.24, 6.75), (.20, 6.84), (.24, 6.9), (0., 6.93)], 12, mat='Stone', tone=TRIM, flat_sides=False)
    boxes(w, a + .9, e - .9, -3., .30, -.5, o + .9, 'Paint', GRANITE); boxes(w, a + .6, e - .6, -3., .15, -.5, o + 1.25, 'Paint', GRANITE)
    for c in (13.84, 18.72): boxes(w, c - .22, c + .22, 1.75, 2.35, .0, .066, 'Paint', np.array([.42, .36, .24]))


# ---- the side along the old wall ----------------------------------------------------------
def side():
    a = S[1]; U = [a + x for x in (3.55, 8.75, 11.65, 14.5, 19.5)]; low = [(3.6, 2.7, 1.05, 4.1), (8.85, 1.9, 1.25, 4.1), (11.9, 1.75, 1.35, 4.1), (14.75, 1.5, .95, 4.1), (19.6, 1.7, .42, 2.5)]; mez = [(19.05, .72), (20.15, .72)]; tall = [(11.75, .42), (15.2, .75), (18.0, .75), (21.1, .75)]; tiny = (2.9, 4.2, 5.7, 6.95, 8.35, 9.55, 11.75)
    H_ = [hole(c, .95) for c in U] + [hole(a + c, q, z0, z1) for c, q, z0, z1 in low] + [hole(a + c, q, 3.2, 4.3) for c, q in mez] + [ahole(a + c, r, zs=SPRING + .6) for c, r in tall] + [hole(a + c, .62, SILL4, HEAD4) for c in tiny]; body(S[1], S[2], H_)
    for k, c in enumerate(U): framed(c, .95, 'gable' if k == 2 else 'flat')
    for c, q, z0, z1 in low: sash(a + c, z0, z1, q, -.30, max(2, round(q/.8)), .74); b(a + c - q/2 - .12, a + c + q/2 + .12, z0 - .13, z0 + .012, .10); x = a + c + np.arange(-q/2 + .08, q/2, .16); boxes(w, x - .012, x + .012, z0 + .02, z1 - .05, -.10, -.07, 'Paint', FRAME) if k and z1 > 3 and c < 13 else None
    for c, q in mez: sash(a + c, 3.2, 4.3, q, -.28, 1, .999 if False else .6)
    for c, r in tall: arch(a + c, r, zs=SPRING + .6, deco=False)
    for c in tiny: sheet(w, [a + c - .31, a + c + .31], [SILL4, HEAD4], -.26, (1., 1., 1.), rooms, FRAME, .07, .05, 'Paint'); b(a + c - .42, a + c + .42, SILL4 - .12, SILL4 + .012, .09)
    for c, z in ((1.05, 3.25), (1.05, 2.35), (7.0, 11.9), (6.7, 4.62), (13.6, 12.6), (13.8, 11.7), (16.6, 8.3)): boxes(w, a + c - .45, a + c + .45, z, z + .72, .10, .42, 'Paint', np.array([.52, .52, .50])); boxes(w, a + c - .34, a + c + .16, z + .10, z + .62, .41, .43, 'Paint', np.array([.06, .06, .06])); boxes(w, a + c + np.array([-.35, .31]), a + c + np.array([-.31, .35]), z - .07, z + .003, -.02, .40, 'Paint', np.array([.3, .3, .3]))
    for u in (a + .35, a + 13.05, S[2] - .35): x, y, _ = w.at(u, 0., .22); mason.turned(float(x), -float(y), [(0., .3), (.06, .3), (.06, WALL - .1), (.12, WALL + .10), (.13, WALL + .32), (0., WALL + .32)], 8, mat='Paint', tone=np.array([.50, .45, .36]), flat_sides=False)
    a = S[2]; L = S[3] - a; C = [a + x for x in (1.75, 5.45, 9.15)]; H_ = [h for c in C for h in [hole(c - .72, .85), hole(c + .72, .85), ahole(c, .78, zs=SPRING + .6), hole(c - .72, .75, 3.35, 4.35), hole(c + .72, .75, 3.35, 4.35)]] + [(c - 1.2, c + 1.2, .12 if k else -.88, 2.92) for k, c in enumerate(C)]; body(S[2], S[3], H_)
    for k, c in enumerate(C):
        framed(c - .72, .85, mate=1); framed(c + .72, .85, mate=-1); arch(c, .78, zs=SPRING + .6, deco=False); [sash(c + s*.72, 3.35, 4.35, .75, -.28, 1, .6) for s in (-1, 1)]
        z0 = .12 if k else -.88; zs = 2.35; head(w, c, 1.2, zs, 2.921, .6, 0., 'Stone', STONE, rise=.54); sheet(w, np.linspace(c - 1.2, c + 1.2, 4), [z0, zs - .5, zs], -.31, (1., 1., 1.), big, FRAME, .08, .05, 'Paint'); fan(w, c, 1.2, zs, -.30, cells=big, frame=FRAME, framemat='Paint', bars=(.33, .67), n=12) if False else low_arch(c, 1.2, zs, .54)
        b(c - .16, c + .16, 2.80, 3.20, .16)


def low_arch(c, r, zs, rise):
    """Glass in the flat bow over a ground floor window, with a frame along the bow."""
    boxes(w, c - r, c + r, zs - .025, zs + .03, -.36, -.22, 'Paint', FRAME); a = np.linspace(0, np.pi, 13); x, z = c + r*np.cos(a), zs + rise*np.sin(a); T = w.at(x, z, -.31); O = w.at(c, zs, -.31); n = unit(np.cross(T[0] - O, T[6] - O)); V = np.concatenate([O[None], T]); uv = np.stack([.05 + .02*(V[:, 0] - V[:, 0].min()), .52 + .02*(V[:, 2] - zs)], 1); lay('Glass', V, np.tile(n, (14, 1)), np.array([(0, k, k + 1) for k in range(1, 13)]), uv, (1., 1., 1.))
    for k in range(12): prism(w, [(x[k], z[k]), (x[k + 1], z[k + 1]), (c + (r - .08)*np.cos(a[k + 1]), zs + (rise - .08)*np.sin(a[k + 1])), (c + (r - .08)*np.cos(a[k]), zs + (rise - .08)*np.sin(a[k]))], -.34, -.25, 'Paint', FRAME)


# ---- walls to the neighbours, roof --------------------------------------------------------
def rest():
    e = S[-1]; [holed(w, S[k], S[k + 1], -3., EAVES - .35, (), 'Stone', STONE*.93, .5) for k in range(3, len(P))]; run(w, [(-.6, EAVES - .35), (.08, EAVES - .35), (.12, EAVES - .20), (.12, EAVES - .05), (-.6, EAVES)], 'Stone', TRIM, S[3] + .05, e - .05)
    q = np.array(P); m = q.mean(0); i = np.array([w.at(u + .001, 0., -.45)[:2] for u in w.s[:-1]]); z = EAVES - .16; pave = (.33, .32, .29)
    f = [tuple(x) for x in w_in(.5)]; cw.top([f[0], f[1], f[2], f[7], f[8], f[9]], z, 'Pave', pave, True, 2.4); cw.top([f[2], f[3], f[4], f[5], f[6], f[7]], z, 'Pave', pave, True, 2.4)
    g = [tuple(x) for x in w_in(1.6)]; bays.core([g[0], g[1], g[2], g[7], g[8], g[9]], -3., WALL - .1); bays.core([g[2], g[3], g[4], g[5], g[6], g[7]], -3., WALL - .1)
    x0, x1, y0, y1, h = HOUSE; O = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; v = bays.loop(O + O[:1])
    for k in range(4):
        a, e = v.s[k], v.s[k + 1]; n = int((e - a)/2.1); C = a + (np.arange(n) + .5)*(e - a)/n; H_ = [(c - .42, c + .42, 23.5, 24.25) for c in C]; holed(v, a, e, z - .2, h - .6, H_, 'Paint', GREY, .5); [sheet(v, [c - .42, c + .42], [23.5, 24.25], -.2, (1., 1., 1.), rooms, FRAME, .06, .04, 'Paint') for c in C]
    run(v, [(-.5, h - .6), (.10, h - .6), (.14, h - .42), (.45, h - .36), (.45, h - .08), (-.5, h)], 'Paint', GREY*1.1); cw.top([(x0 + .4, y0 + .4), (x1 - .4, y0 + .4), (x1 - .4, y1 - .4), (x0 + .4, y1 - .4)], h - .06, 'Pave', pave, True, 2.4)
    for x, y, a, c, h in ((4., -8., 4., 6., 1.1), (14., 2., 3.4, 3.4, 1.5), (-8., 6., 5., 3., 1.2), (17., 15., 3., 3., 1.4)): cw.slab([(x, y), (x + a, y), (x + a, y + c), (x, y + c)], z - .1, z + h, 'Paint', GREY*.8)


def w_in(d):
    """The outline moved inwards."""
    q = np.array(P); n = len(q); R = []
    for i in range(n): a, m, c = q[i - 1], q[i], q[(i + 1) % n]; t, s = unit(m - a), unit(c - m); k = np.array([-t[1], t[0]]) + np.array([-s[1], s[0]]); R.append(m + k*d/(1 + t@s))
    return R


def build(): front(); side(); bands(.03, S[3] - .03); rest()
