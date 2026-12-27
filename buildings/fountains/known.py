"""The fountains of Baku that people know, one function each. Sizes: README.md."""
import numpy as np
from math import cos, sin, tau, pi, sqrt, radians, atan2
from masonry import Piece, circle, rect, curve, lin
import jets as J
DEEP = -1.5
GREY, PALE, WHITE_, HONEY, BEIGE, DARK = 'b9b8b4', 'd6d0c4', 'e9e7e1', 'd3b483', 'cdbb9c', '4a4a48'


def wet(level, k=.62, over=.05, green=0.):
    """Stone under water and a hand above it is darker, and a little green."""
    def f(P, N): t = np.clip((level + over - P[:, 2])/max(over, .01), 0, 1); g = 1 - (1 - k)*t; return np.stack([g*(1 - green*t), g, g*(1 - green*.8*t)], 1)
    return f


def tone(*fs):
    def f(P, N):
        k = np.ones((len(P), 3))
        for q in fs: v = np.asarray(q(P, N)); k = k*(v[:, None] if v.ndim == 1 else v)
        return k
    return f


def runs(seed=0, k=.35, n=17):
    """Dark and pale stripes that run down round the axis, where water has been for years."""
    r = np.random.default_rng(seed); a = r.random(9)*tau; m = r.integers(3, n*2, 9)
    def f(P, N): t = np.arctan2(P[:, 1], P[:, 0]); s = sum(np.sin(q*t + b) for q, b in zip(m, a))/3; return 1 - k*np.clip(s*.5 + .25, 0, 1)*np.clip(1.1 - np.abs(N[:, 2]), 0, 1)
    return f


def floor(p, R, level, mat='Granite', tint='9fb3ad', n=64, deep=.35):
    p.lathe(mat, [(0, DEEP), (R, DEEP), (R, level - deep), (0, level - deep)], n, tint=tint, vary=.0)


def round_basin(p, R, prof, stones, mat, tint, level, inner, floor_tint='9fb3ad', vary=.05, n=72, **k):
    """prof: (outwards from R, height) of the wall; inner: radius where the water ends."""
    p.ring_stones(mat, R, prof, stones, tint=tint, vary=vary, stain=wet(level), **k); floor(p, inner + .06, level, mat, floor_tint, n); J.pond(p, circle(inner + .03, n), level)


def flute(n, d, z0=-9, z1=9):
    return lambda A, R, Z: -d*np.abs(np.sin(A*n/2))**.7*((Z > z0) & (Z < z1))


def lobes(n, d, z0=-9, z1=9, r0=0.):
    return lambda A, R, Z: d*(np.abs(np.cos(A*n/2))**.6 - .6)*np.clip((Z - z0)/.05, 0, 1)*np.clip((z1 - Z)/.05, 0, 1)*(R > r0)


def nozzle(p, x, y, z, h=.12, r=.022, tint='6d6a64'): 
    with p.at(x, y, z): p.lathe('Bronze', [(0, -.4), (r*1.6, -.4), (r*1.6, h*.4), (r, h*.55), (r*.8, h), (0, h)], 8, tint=tint)


# ---------------------------------------------------------------- Fountains Square
def mushroom():
    p = Piece('MushroomFountain', 'Fountains Square: grey stone, one wide bowl on a fluted foot, a crown of thin jets on it, a ring of small arcs', 11)
    lv = .46; prof = [(0, DEEP), (0, .10), (-.03, .12), (-.03, .30), *curve((-.02, .31), (.06, .37), (.09, .46), (.06, .56), (-.03, .62), n=3), (-.05, .64), (-.55, .64), (-.60, .60), (-.60, DEEP)]
    p.lathe('Granite', [(5.0, DEEP), (5.72, DEEP), (5.72, .09), (5.69, .12), (5.0, .12)], 96, tint='aca397'); round_basin(p, 5.55, prof, 26, 'Granite', 'c9bdac', lv, 4.95, 'b3c4bc')
    foot = curve((0, .0), (.86, .0), (.86, .0), (.86, .56), (.86, .56), (.80, .60), (.70, .72), (.56, 1.1), (.46, 1.6), (.42, 2.1), (.44, 2.45), (.44, 2.45), (.60, 2.47), (.60, 2.56), (.60, 2.56), (0, 2.56), n=4)
    p.lathe('Granite', foot, 96, push=flute(32, .035, .62, 2.44), tint='cdc4b6', stain=tone(wet(lv, green=.05), runs(3, .22)))
    bowl = curve((0, 2.5), (.62, 2.5), (.62, 2.5), (1.1, 2.55), (1.75, 2.70), (1.93, 2.80), (1.93, 2.80), (2.03, 2.83), (2.06, 2.92), (2.02, 3.02), (1.95, 3.05), (1.86, 3.05), (1.86, 3.05), (1.80, 2.93), (1.2, 2.84), (0, 2.82), n=4)
    p.lathe('Granite', bowl, 96, tint='d2cabd', stain=runs(4, .20)); J.pond(p, circle(1.84, 48), 3.0)
    n = 30
    for i in range(n): a = i/n*tau; q = np.array([cos(a), sin(a)]); J.arc(p, (*q*.16, 3.05), (*q*(1.22 + .06*p.r.random()), 3.0), 1.62, .022, .10, 8, 1, 1.1)
    J.plume(p, (0, 0, 3.05), 1.35, .16, .05, 2, 7, 8, 3.0); J.foam(p, 0, 0, 1.02, 1.44, 3.0, 24)
    J.curtain(p, J.rim(2.06, 64), 2.94, lv, .34, 6, .55, .75); J.curtain(p, J.rim(2.03, 40), 2.90, lv, .14, 5, .8, .5); J.foam(p, 0, 0, 1.95, 2.75, lv, 32)
    n = 58
    for i in range(n): a = i/n*tau; q = np.array([cos(a), sin(a)]); J.arc(p, (*q*4.72, lv + .05), (*q*3.66, lv), .92*(1 + .05*p.r.random()), .035, .12, 8, 1, 1.35)
    for i in range(n//2): a = i/n*2*tau; nozzle(p, 4.72*cos(a), 4.72*sin(a), lv, .06)
    J.foam(p, 0, 0, 3.45, 4.0, lv, 48); return p


def colonnade():
    p = Piece('SquareColonnade', 'Fountains Square: curved row of eight fluted columns with a beam, behind the MushroomFountain; its middle is the middle of that fountain, the row stands at +y', 12, hit=None)
    R = 10.2; at = np.radians(90 + np.linspace(-56, 56, 8))
    for a in at:
        with p.at(R*cos(a), R*sin(a), 0, np.degrees(a) - 90):
            p.box('Granite', (-.34, -.34, DEEP), (.34, .34, .16), tint='bcbab4'); p.lathe('Granite', curve((0, .15), (.31, .15), (.31, .15), (.33, .20), (.30, .26), (.25, .30), (.25, .30), (.245, 1.2), (.21, 2.95), (.21, 2.95), (.25, 3.0), (.27, 3.06), (.27, 3.06), (0, 3.06), n=3), 40, push=flute(16, .025, .31, 2.94), tint='cfcdc8', vary=.03); p.box('Granite', (-.29, -.29, 3.05), (.29, .29, 3.17), tint='cfcdc8')
    a = np.radians(np.linspace(90 - 60, 90 + 60, 49)); f = [((R*cos(x), R*sin(x)), (cos(x), sin(x))) for x in a]
    for i in range(8): p.stone('Granite', f[i*6:i*6 + 7], [(-.24, 3.16), (.24, 3.16), (.24, 3.40), (.32, 3.43), (.32, 3.55), (-.32, 3.55), (-.32, 3.43), (-.24, 3.40)], tint='d2d0ca', vary=.03)
    for i in range(7):
        b = (at[i] + at[i + 1])/2
        with p.at(R*cos(b), R*sin(b)): p.lathe('Granite', curve((0, DEEP), (.26, DEEP), (.26, DEEP), (.26, .10), (.26, .10), (.13, .20), (.10, .55), (.14, .72), (.38, .86), (.44, .98), (.44, .98), (.38, .98), (.38, .98), (.2, .88), (0, .86), n=3), 28, tint='cfcdc8', vary=.04)
    return p


def balls():
    p = Piece('BallsFountain', 'Fountains Square: mirror balls on a steel tray, water falls from its edge all round into a square pool', 13)
    lv = .34; W = 8.4; P = rect(W, W); prof = [(0, DEEP), (0, .40), (.04, .41), (.04, .50), (-.42, .50), (-.42, .43), (-.38, .42), (-.38, DEEP)]
    p.line_stones('Limestone', P, prof, 1.25, tint='c3b8a4', vary=.07, stain=wet(lv)); p.prism('Limestone', rect(W - .7, W - .7), DEEP, lv - .4, tint='8fb0a4'); J.pond(p, rect(W - .72, W - .72), lv)
    # pillar in small bronze tiles
    n, m = 60, 24; r0 = .80; z = np.linspace(-.4, 1.5, m*2 + 1); prof = [(0, z[0])] + [q for i in range(m*2) for q in ((r0 - (.010 if i % 2 else 0), z[i] + .004), (r0 - (.010 if i % 2 else 0), z[i + 1] - .004))] + [(0, z[-1])]
    p.lathe('Bronze', [(0, -.4), (r0 - .012, -.4), (r0 - .012, 1.55), (0, 1.55)], n, tint='3b3020')
    for i in range(46):
        for k in range(18):
            a = i/46*tau; c = lin(['a9803f', '8b6a38', 'b98f4c', '6f5834'][p.r.integers(4)]); w = .046; zz = -.02 + k*.086
            with p.at(0, 0, 0, np.degrees(a)): _tile(p, 'Bronze', r0, w, .038, zz, c)
    T = 2.95; oct_ = [(T, -T + 1.0), (T, T - 1.0), (T - 1.0, T), (-T + 1.0, T), (-T, T - 1.0), (-T, -T + 1.0), (-T + 1.0, -T), (T - 1.0, -T)]
    p.prism('Steel', oct_, 1.70, 1.86, .01, tint='8f9292'); p.prism('Steel', np.array(oct_)*.985, 1.60, 1.705, tint='6c6f70')
    for i in range(8):
        a = i*45 + 22.5
        with p.at(0, 0, 0, a):
            p.tube('Steel', [(.7, 0, .85), (1.5, 0, 1.25), (2.75, 0, 1.62)], .045, 6, tint='55585a'); p.tube('Steel', [(.7, 0, 1.57), (2.75, 0, 1.57)], .035, 6, tint='55585a')
            for x in (1.15, 1.6, 2.1): p.tube('Steel', [(x, 0, .85 + (x - .7)*.40), (x + .25, 0, 1.57)], .022, 5, tint='55585a')
    for i in range(5): a = i*tau/5 + .32; p.ball('Steel', (1.72*cos(a), 1.72*sin(a), 2.715), .87, 64, tint='eef0f0')
    p.ball('Steel', (0, 0, 2.52), .66, 56, tint='eef0f0')
    e = []
    for a, b in zip(oct_, oct_[1:] + oct_[:1]):
        a, b = np.array(a), np.array(b); d = b - a; o = np.array([d[1], -d[0]])/np.hypot(*d); k = max(3, round(np.hypot(*d)/.28)); e += [(*(a + d*t), *o) for t in (np.arange(k) + .5)/k]
    J.curtain(p, e, 1.78, lv, .13, 6, .8, .72); J.curtain(p, e[::2], 1.76, lv, .05, 5, .95, .5)
    for i in range(8): a = i/8*tau + .2; r = 2.05 if i % 2 else 3.75*min(1/abs(cos(a)), 1/abs(sin(a)), 1.12); x, y = np.clip([r*cos(a), r*sin(a)], -3.55, 3.55); J.foamy(p, (x, y, lv), .72 + .2*p.r.random(), .16); J.foam(p, x, y, 0, .34, lv, 12)
    for a, b in zip(oct_, oct_[1:] + oct_[:1]): m = 1.04; J.foam_line(p, np.array(a)*m, np.array(b)*m, .55, lv, 8, .9)
    return p


def _tile(p, mat, r, w, h, z, c): p.loft(mat, [[(r - .02, -w/2, z), (r - .02, w/2, z), (r - .02, w/2, z + h*2 - .008), (r - .02, -w/2, z + h*2 - .008)], [(r + .004, -w/2, z), (r + .004, w/2, z), (r + .004, w/2, z + h*2 - .008), (r + .004, -w/2, z + h*2 - .008)]], closed=False, tint=c)


def hippo():
    """The grey stone hippo with its mouth wide open; it looks to -y. Returns V, F."""
    from figure import Clay, egg, limb, block, turn
    c = Clay((-.30, -.52, -.05), (.30, .42, .62), .014); A = c.add; C = c.cut
    A(egg((0, .16, .20), (.19, .25, .17)), .05); A(egg((0, .02, .22), (.17, .16, .16)), .05)
    for e in (-1, 1): A(egg((e*.15, .27, .08), (.075, .11, .085)), .04); A(egg((e*.14, -.03, .07), (.065, .10, .075)), .04); A(egg((e*.10, -.02, .45), (.032, .022, .045)), .02)
    A(egg((0, -.06, .33), (.14, .14, .14)), .06); up = turn(0, -.95); lo = turn(0, .18)
    A(block((0, -.21, .47), (.115, .19, .055), up.T, .05), .05); A(block((0, -.27, .17), (.12, .19, .045), lo.T, .045), .04); C(block((0, -.245, .175 + .068), (.088, .15, .030), lo.T, .02), .01); C(block((0, -.262, .425), (.085, .15, .022), up.T, .015), .01)
    for e in (-1, 1): A(egg((e*.088, -.12, .475), (.030, .034, .034)), .012); A(egg((e*.055, -.30, .625), (.026, .03, .02)), .012)
    A(egg((0, .40, .22), (.03, .04, .03)), .02); V, F, N = c.skin(2600); return V, F


def stepcone():
    p = Piece('StepFountain', 'Fountains Square: seven round steps of brown stone, water runs down over all of them, a ring to sit on, eight grey stone hippos round it', 14)
    lv = .33; R = 4.35; prof = [(0, DEEP), (0, .30), *curve((0, .30), (-.04, .44), (-.16, .53), (-.35, .56), n=3), (-.80, .53), (-.90, .50), (-.92, .46), (-.92, DEEP)]
    p.ring_stones('Granite', R, prof, 18, tint='c2a27e', vary=.10, stain=tone(wet(lv), _veins(2, .17)), sub=8); floor(p, 3.5, lv, 'Granite', '8d7350'); J.pond(p, circle(3.47, 72), lv)
    p.lathe('Granite', [(4.3, DEEP), (4.72, DEEP), (4.72, .012), (4.3, .012)], 96, tint='b5b2aa')
    rs = [2.95, 2.55, 2.17, 1.81, 1.47, 1.15, .82]; z = .10; tops = []
    for i, r in enumerate(rs):
        h = (.40 if i == 0 else .20 if i < 6 else .26); in_ = (rs[i + 1] if i < 6 else 0) - .12
        p.ring_stones('Granite', r, [(-.03, z - (.5 if i == 0 else .06)), *curve((-.03, z), (.045, z + h*.35), (.05, z + h*.65), (.0, z + h*.93), (-.09, z + h), n=2), (max(in_, .0) - r, z + h - .004), (max(in_, 0) - r, z - (.5 if i == 0 else .06))] if i < 6 else [(0, z - .06), (0, z + h - .08), *curve((0, z + h - .08), (.03, z + h - .05), (.02, z + h - .01), (-.05, z + h), n=3), (-r + .16, z + h), (-r + .16, z - .06)], max(6, round(r*5)), tint='c6a986' if i % 2 else 'b99a74', vary=.12, core=i < 6, stain=_veins(40 + i), sub=5)
        z += h; tops.append(z)
    p.lathe('Bronze', [(0, z - .4), (.17, z - .4), (.17, z - .02), (0, z - .02)], 24, tint='5a4a34')
    for i, r in enumerate(rs): J.curtain(p, J.rim(r + .03, max(20, round(r*13))), tops[i] - .015, tops[i - 1] if i else lv, .055, 3, .45, .85)
    for i, r in enumerate(rs[1:], 1): J.foam(p, 0, 0, r + .02, r + .30, tops[i - 1], 32, .55)
    J.foamy(p, (0, 0, z), .62, .20, z, 9, 8); J.foam(p, 0, 0, .12, .75, z, 20, .7); J.foam(p, 0, 0, 2.93, 3.25, lv, 40, .9)
    for i in range(8): a = i/8*tau + .3; x, y = 3.2*cos(a), 3.2*sin(a); J.foamy(p, (x, y, lv), .42 + .12*p.r.random(), .13); J.foam(p, x, y, 0, .24, lv, 10)
    V, F = hippo()
    for i in range(8):
        a = -90 + (i - 3.5)*24 + p.r.uniform(-3, 3)
        with p.at(5.35*cos(radians(a)), 5.35*sin(radians(a)), 0, a + 90 + p.r.uniform(-8, 8)): p.body('Granite', V*.88, F, 'a5a7a8', crease=70, vary=.05)
    return p


def sunk(name, wide, jets_, seed):
    p = Piece(name, f'Fountains Square, the garden steps: long basin level with the lawn, {jets_} white jets in a row', seed, hit=dict(middle=[0, 0, .08], size=[wide, 10.85, .16]))
    L = 10.85; lv = .04; P = rect(wide, L); p.line_stones('Limestone', P, [(0, DEEP), (0, .16), (-.44, .16), (-.44, DEEP)], .95, tint='e0cb9e', vary=.05, stain=wet(lv, .8)); w, l = wide - .84, L - .84
    p.prism('Limestone', rect(w + .04, l + .04), DEEP, lv - .42, tint='c4ad79'); J.pond(p, rect(w + .04, l + .04), lv)
    for i in range(jets_): y = (i + .5)/jets_*(L - 1.6) - (L - 1.6)/2; J.foamy(p, (0, y, lv), .50 + .10*p.r.random(), .15); J.foam(p, 0, y, 0, .40, lv, 12); nozzle(p, 0, y, lv - .12, .1)
    # overflow slits in the kerb along one side
    for i in range(26): y = -4.4 + i*.35; p.box('Limestone', (wide/2 - .27, y, .156), (wide/2 - .235, y + .24, .1625), .001, tint='3a3630')
    return p


# ---------------------------------------------------------------- tiers
def bowl(p, r, z, h, mat, tint, lobe=0, foot=.35, lip=.06, seed=1, n=80, k=.25, water=True):
    """A bowl whose edge is at height z, h deep; stands on a neck of radius foot."""
    c = curve((0, z - h), (foot, z - h), (foot, z - h), (foot*1.25 + .02, z - h*.94), (r*.55 + foot*.3, z - h*.74), (r*.86, z - h*.40), (r*.93, z - lip*2.2), (r*.93, z - lip*2.2), (r - .012, z - lip*1.7), (r, z - lip), (r - .015, z - .008), (r - .04, z), (r - .04, z), (r*.90, z), (r*.90, z), (r*.86, z - h*.25), (r*.5, z - h*.45), (0, z - h*.5), n=4)
    p.lathe(mat, c, n, push=lobes(lobe, .035*min(1.5, r), z - h*.96, z - lip*2.3, foot*1.02) if lobe else None, tint=tint, stain=runs(seed, k))
    if water: J.pond(p, circle(r*.92, 40), z - .035)


def academy():
    p = Piece('TierFountain', 'Academy park and Dede Gorgud park: three lobed bowls of yellow stone, foam on top, two rings of arcs in a wide low pool', 21)
    lv = .26; R = 7.75; round_basin(p, R, [(0, DEEP), (0, .10), (-.05, .12), (-.05, .26), (.02, .29), (.04, .33), (.02, .38), (-.56, .40), (-.60, .37), (-.60, DEEP)], 34, 'Marble', 'd8cdb6', lv, 7.14, 'a5b8a8'); t = 'd9b06c'
    p.lathe('Limestone', [(0, DEEP), (1.12, DEEP), (1.12, .30), (1.08, .34), (0, .34)], 48, tint=t, stain=wet(lv))
    p.lathe('Limestone', curve((0, .33), (.92, .33), (.92, .33), (1.10, .55), (1.12, .85), (.92, 1.25), (.70, 1.5), (.70, 1.5), (.78, 1.54), (.80, 1.62), (.76, 1.68), (.76, 1.68), (.62, 1.72), (.60, 1.95), (0, 1.95), n=5), 96, push=lobes(14, .09, .36, 1.48), tint=t, stain=runs(5, .28))
    bowl(p, 1.98, 2.62, .74, 'Limestone', t, 36, .62, .07, 6); p.lathe('Limestone', curve((0, 2.2), (.55, 2.2), (.55, 2.2), (.55, 2.64), (.55, 2.64), (.40, 2.78), (.36, 3.0), (.46, 3.2), (.46, 3.32), (0, 3.32), n=4), 48, tint=t, stain=runs(7))
    bowl(p, 1.26, 3.78, .52, 'Limestone', t, 28, .42, .055, 8); p.lathe('Limestone', curve((0, 3.4), (.34, 3.4), (.34, 3.4), (.34, 3.8), (.34, 3.8), (.24, 3.95), (.22, 4.15), (.30, 4.3), (.30, 4.38), (0, 4.38), n=4), 40, tint=t)
    bowl(p, .78, 4.70, .36, 'Limestone', t, 20, .28, .045, 9)
    J.foamy(p, (0, 0, 4.66), .95, .24, 4.66, 9, 9); J.foam(p, 0, 0, .05, .6, 4.66, 16)
    for r, z, to, o in ((1.98, 2.60, lv, .62), (1.26, 3.76, 2.6, .34), (.78, 4.68, 3.76, .22)): J.curtain(p, J.rim(r, round(26 + r*20)), z - .01, to, o, 6, .75, .85); J.curtain(p, J.rim(r - .01, round(18 + r*12)), z - .02, to, o*.45, 5, .9, .7); J.foam(p, 0, 0, r + o - .35 if to == lv else r + .02, r + o + .30, to, 32, .9) if to == lv else None
    n = 24
    for i in range(n):
        a = (i + .5)/n*tau; q = np.array([cos(a), sin(a)]); w = np.array([-q[1], q[0]])
        for s in (-1, 1): J.arc(p, (*q*6.35, lv + .06), (*(q*4.35 + w*s*.55), lv), 1.35 + .12*p.r.random(), .025, .13, 8, 1, 1.05)
        nozzle(p, *q*6.35, lv, .09)
    J.foam(p, 0, 0, 4.0, 4.75, lv, 40, .8); return p


def egg_ring(p, R, z, n, w, h, d, mat, tint):
    """The frieze of eggs round the basin of the Andalusian fountains: ovals in raised frames."""
    m = 7
    for i in range(n):
        with p.at(0, 0, 0, i*360/n):
            u = np.linspace(0, tau, 13)[:-1]; L = [[(R - .02 + d*k, w*s*np.cos(a), z + h*s*np.sin(a)) for a in u] for k, s in ((0, .62), (.55, .60), (.88, .42), (1., .15))]; p.loft(mat, L, closed=False, tint=tint, crease=70)
            L = [[(R - .02 + e, x*w*np.cos(a), z + x*h*np.sin(a)) for x, e in ((.76, 0), (.80, d*.5), (.93, d*.5), (.97, 0))] for a in u]; p.loft(mat, L, tint=tint, crease=60)


def andalusian():
    p = Piece('GarlandFountain', 'Nizami Street and the Art Museum: a brown stone bowl with garlands and lion heads on four dolphins, a small bowl above, eggs round the basin', 22)
    t = 'b59f7c'; lv = .56; R = 3.55; prof = [(0, DEEP), (0, .10), (-.05, .12), *curve((-.05, .12), (-.12, .20), (-.14, .24), n=2), (-.14, .50), *curve((-.14, .50), (-.02, .56), (.05, .64), (.04, .72), (-.04, .76), n=3), (-.62, .77), (-.66, .73), (-.66, DEEP)]
    round_basin(p, R, prof, 20, 'Limestone', t, lv, 2.86, '8fb3bd', .06); egg_ring(p, R - .14, .37, 88, .112, .145, .06, 'Limestone', t)
    o8 = lambda r: circle(r/cos(pi/8), 8, a0=pi/8)
    for r, a, b in ((.98, DEEP, .74), (.90, .73, .82), (.80, .81, 1.10), (.88, 1.09, 1.17)): p.prism('Limestone', o8(r), a, b, .02, tint=t, stain=wet(lv))
    p.lathe('Limestone', curve((0, 1.16), (.40, 1.16), (.40, 1.16), (.42, 1.3), (.30, 1.45), (.28, 1.75), (.40, 1.98), (.52, 2.06), (.52, 2.12), (0, 2.12), n=4), 40, tint=t)
    for i in range(4):          # dolphins: a fat curl standing on its head
        with p.at(0, 0, 0, 45 + i*90):
            s = np.linspace(0, 1, 15); x = .60 - .20*np.sin(s*pi*1.1) + .20*s; z = 1.24 + .84*s; r = .125*(1 - .62*s) + .02*np.sin(s*pi); p.tube('Limestone', np.stack([x, 0*s, z], 1), r, 10, tint=t, crease=60); p.ball('Limestone', (.62, 0, 1.27), .15, 14, .8, tint=t); p.tube('Limestone', [(.72, 0, 1.25), (.84, 0, 1.22), (.88, 0, 1.19)], [.07, .055, .03], 8, tint=t, crease=60)
            b = np.linspace(0, tau*.8, 10); p.tube('Limestone', np.stack([.80 + .10*np.cos(b), 0*b, 1.95 + .10*np.sin(b)], 1), np.linspace(.055, .03, 10), 8, tint=t, crease=60)
    bowl(p, 1.36, 2.72, .62, 'Limestone', t, 24, .50, .07, 12, 96, .35)
    for i in range(10):         # garlands from head to head
        a0, a1 = i*tau/10, (i + 1)*tau/10; s = np.linspace(0, 1, 13); a = a0 + (a1 - a0)*s; d = .17*4*s*(1 - s); r = 1.37 - .55*d; p.tube('Limestone', np.stack([r*np.cos(a), r*np.sin(a), 2.60 - d], 1), .035 + .022*np.sin(s*pi) + .010*np.sin(s*pi*9), 8, tint=t, crease=70)
        with p.at(0, 0, 0, np.degrees(a0)): p.ball('Limestone', (1.37, 0, 2.60), .085, 14, 1.1, tint=t); p.ball('Limestone', (1.45, 0, 2.575), .045, 10, .8, tint=t); [p.ball('Limestone', (1.37, e*.06, 2.67), .03, 8, tint=t) for e in (-1, 1)]; p.tube('Limestone', [(1.36, 0, 2.55), (1.33, 0, 2.36)], [.035, .015], 6, tint=t)
    p.lathe('Limestone', curve((0, 2.35), (.30, 2.35), (.30, 2.35), (.30, 2.76), (.30, 2.76), (.17, 2.86), (.13, 3.05), (.17, 3.2), (.24, 3.25), (0, 3.25), n=4), 32, tint=t); bowl(p, .56, 3.50, .27, 'Limestone', t, 14, .22, .045, 13, 56, .35)
    p.lathe('Limestone', curve((0, 3.38), (.12, 3.38), (.12, 3.38), (.09, 3.55), (.14, 3.62), (.14, 3.66), (.06, 3.70), (.09, 3.78), (.05, 3.86), (0, 3.87), n=3), 20, tint=t)
    J.foamy(p, (0, 0, 3.84), .38, .10, 3.48, 7, 7); J.curtain(p, J.rim(.56, 24), 3.48, 2.70, .13, 5, .8, .7); J.curtain(p, J.rim(1.36, 48), 2.70, lv, .30, 7, .85, .8); J.curtain(p, J.rim(1.35, 30), 2.69, lv, .10, 6, .95, .6); J.foam(p, 0, 0, 1.30, 1.95, lv, 28, .8)
    n = 44
    for i in range(n): a = i/n*tau; q = np.array([cos(a), sin(a)]); J.arc(p, (*q*2.66, lv + .08), (*q*2.05, lv), .42 + .05*p.r.random(), .022, .08, 6, 1, 1.1); nozzle(p, *q*2.66, lv, .1) if i % 2 == 0 else None
    J.foam(p, 0, 0, 1.92, 2.22, lv, 40, .8); return p


def bank():
    p = Piece('PagodaFountain', 'Central Bank square: four eight-sided trays of rough yellow-grey stone one above the other, water drips over all their edges', 23)
    lv = .36; o8 = lambda r: circle(r/cos(pi/8), 8, a0=pi/8); R = 5.6; p.line_stones('Granite', o8(R), [(0, DEEP), (0, .36), (.06, .38), (.06, .48), (-.44, .48), (-.44, .40), (-.38, .38), (-.38, DEEP)], 1.15, tint='b48a72', vary=.06, stain=wet(lv)); p.prism('Granite', o8(R - .34), DEEP, lv - .4, tint='8a8f6e'); J.pond(p, o8(R - .36), lv); t = 'a8967a'
    p.lathe('Limestone', [(0, DEEP), (1.14, DEEP), (1.14, .50), (1.10, .54), (1.06, .54), (1.06, .74), (1.02, .78), (.90, .78), *curve((.90, .78), (.83, 1.0), (.86, 1.2), (1.02, 1.36), n=4), (0, 1.36)], 48, tint=t, stain=tone(wet(lv, .55, .45), runs(15, .4)))
    z = 1.34; zs = []
    for i, r in enumerate((1.95, 1.68, 1.38, 1.02)):
        h = .74 if i == 0 else .60; P = o8(r); pr = [(-r*.36, z), (-.26, z + h*.30), (-.24, z + h*.40), (-.14, z + h*.48), (-.12, z + h*.66), (0, z + h*.70), (.02, z + h*.94), (-.04, z + h), (-.20, z + h), (-.24, z + h - .07)]
        L = [[(*(np.array(q)*(1 + o/r)), zz) for q in _bend8(P, 5)] for o, zz in pr]; p.loft('Limestone', np.array(L), closed=False, tint=t, vary=.05, stain=tone(runs(16 + i, .42), _rough(31 + i)), crease=30)
        zs.append(z + h - .03); J.pond(p, o8(r - .22), z + h - .05) if i < 3 else None; p.prism('Limestone', o8(r*.42), z + h*.6, z + h + .12, tint=t); z += h - .04
    e = lambda r: [(*q, *(np.array(q)/np.hypot(*q))) for q in _bend8(o8(r), 6)]
    for i, r in enumerate((1.95, 1.68, 1.38, 1.02)): J.curtain(p, e(r), zs[i], zs[i - 1] if i else lv, .16 if i else .30, 5 if i else 7, .8, .85)
    J.foamy(p, (0, 0, z - .08), .42, .16, z - .1, 7, 7); J.foam(p, 0, 0, 1.9, 2.75, lv, 32, .9)
    for i in range(12): a = (i + .5)/12*tau; x, y = 4.2*cos(a), 4.2*sin(a); J.plume(p, (x, y, lv + .04), 1.05 + .35*p.r.random(), .28, .03, 2, 5, 8, lv, .9); J.foam(p, x, y, 0, .42, lv, 10); nozzle(p, x, y, lv, .08)
    return p


def _bend8(P, k): return [tuple(np.array(a) + (np.array(b) - np.array(a))*t/k) for a, b in zip(P, np.roll(P, -1, 0)) for t in range(k)]


def _veins(seed, warm=.30):
    """Clouds of rust, sand and grey through the stone."""
    r = np.random.default_rng(seed); f = r.normal(size=(9, 3))*np.array([2.2, 2.2, 5]); g = r.random(9)*tau; h = r.normal(size=(9, 3))*7; m = r.random(9)*tau
    def fn(P, N): a = sum(np.sin(P@q + b) for q, b in zip(f, g))/3; b = sum(np.sin(P@q + c) for q, c in zip(h, m))/3; k = a*.8 + b*.7; return np.stack([1 + .16*k, 1 - warm*.3*k + .05*b, 1 - warm*k*.9 + .05*b], 1).clip(.35, 1.6)
    return fn


def _rough(seed, k=.16):
    r = np.random.default_rng(seed); f = r.normal(size=(6, 3))*5; g = r.random(6)*tau
    return lambda P, N: 1 + k*sum(np.sin(P@a + b) for a, b in zip(f, g))/2.5


# ---------------------------------------------------------------- parks and boulevard
def goblets():
    p = Piece('WhiteBowlsFountain', 'Flowers park: eight white bowls on thin stems, each with a jet, in a round pool with a rim of small beige tiles', 31)
    lv = .42; R = 7.0; p.lathe('Mosaic', np.array([(R + q, z) for q, z in [(0, DEEP), (0, .10), *curve((0, .10), (.07, .20), (.05, .32), (-.04, .37), n=5), (-.10, .37), *curve((-.10, .37), (-.05, .46), (-.12, .56), (-.35, .60), (-.62, .57), (-.70, .48), n=5), (-.70, DEEP)]]), 112, tint='dcc09a', stain=wet(lv), spin=0); floor(p, 6.4, lv, 'Marble', 'cfe0d4', 96); J.pond(p, circle(6.35, 96), lv)
    for x, y, h, r in ((0, .3, 3.15, 1.12), (-1.0, 1.9, 2.85, .95), (-2.45, -.3, 2.45, 1.05), (2.05, -.5, 2.10, .95), (1.55, 1.75, 1.95, .75), (3.5, .5, 1.95, .72), (-4.2, .5, 1.80, .80), (.7, -2.4, 1.55, .80)):
        with p.at(x, y): 
            p.lathe('Marble', curve((0, DEEP), (.14, DEEP), (.14, DEEP), (.14, .4), (.135, h*.5), (.18, h*.72), (.40, h - .30), (r*.78, h - .13), (r*.97, h - .09), (r*.97, h - .09), (r, h - .05), (r*.985, h - .005), (r*.95, h), (r*.95, h), (r*.90, h), (r*.90, h), (r*.86, h - .05), (0, h - .07), n=4), 44, tint='efeee8', stain=tone(wet(lv, .85, green=.06), runs(int(h*100), .07))); J.pond(p, circle(r*.93, 28), h - .025)
            J.foamy(p, (0, 0, h - .03), .80 + .25*p.r.random(), .17, h - .02, 6, 7); J.foam(p, 0, 0, .04, .42, h - .025, 12, .7); J.curtain(p, J.rim(r, 30), h - .015, lv, .10, 6, .95, .62); J.foam(p, 0, 0, r*.9, r + .38, lv, 20, .7)
    return p


def dandelions():
    p = Piece('DandelionFountain', 'Seaside boulevard: nine balls of thin steel rods that spray fine water, a row of white jets round them, long pool with a broad granite edge', 32)
    lv = .44; W, D = 15., 6.4; P = rect(W, D); p.line_stones('Granite', P, [(0, DEEP), (0, .44), (.05, .46), *curve((.05, .46), (.09, .52), (.07, .60), (-.02, .63), n=3), (-.55, .58), (-.60, .54), (-.60, DEEP)], 1.5, tint='c9c8c4', vary=.05, stain=lambda P_, N: np.where(P_[:, 2] < .45, .58, 1.)*np.where((P_[:, 2] < lv + .03) & (np.abs(P_[:, 1]) < D/2 - .4) & (np.abs(P_[:, 0]) < W/2 - .4), .8, 1.))
    p.prism('Granite', rect(W - 1.1, D - 1.1), DEEP, lv - .4, tint='9db4ae'); J.pond(p, rect(W - 1.14, D - 1.14), lv)
    for x, y, z, r in ((.4, .3, 2.05, 1.30), (-2.6, .9, 1.75, .95), (3.3, .7, 1.50, .95), (-1.2, -1.0, 1.35, .90), (2.2, -1.2, 1.20, .85), (-3.9, -.6, 1.40, .85), (-5.1, .8, 1.35, .75), (5.2, -.5, 1.15, .80), (5.0, 1.3, 1.05, .62)):
        p.tube('Steel', [(x, y, lv - .5), (x, y, z)], .045, 8, tint='6f7478'); J.ball(p, (x, y, z), r, lv)
    n = 0
    for x in np.linspace(-6.4, 6.4, 9): 
        for y in (-2.2, 2.2): J.foamy(p, (x, y, lv), .50 + .10*p.r.random(), .13, lv, 5, 4); J.foam(p, x, y, 0, .30, lv, 9)
    for y in (-.75, .75):
        for x in (-6.4, 6.4): J.foamy(p, (x, y, lv), .50, .13, lv, 5, 4); J.foam(p, x, y, 0, .30, lv, 9)
    return p


def swans():
    p = Piece('SwansFountain', 'Seaside boulevard, Azneft square: seven white swans with long necks in a marble pool, sixteen jets', 33)
    lv = .40; R = 8.; round_basin(p, R, [(0, DEEP), (0, .42), (.05, .44), (.05, .54), (-.45, .54), (-.45, .47), (-.40, .45), (-.40, DEEP)], 30, 'Marble', 'dcd9d1', lv, 7.62, '6fa3b4')
    for i, (r, a, h, turn) in enumerate(((0, 0, 2.7, 20), (2.9, 20, 2.3, 60), (3.1, 80, 2.1, 200), (4.4, 140, 2.4, 330), (3.4, 200, 2.2, 90), (4.6, 255, 2.5, 160), (3.2, 315, 2.0, 280))):
        with p.at(r*cos(radians(a)), r*sin(radians(a)), lv, turn): _swan(p, h)
    for i in range(16): a = (i + .5)/16*tau; q = 6.4; x, y = q*cos(a), q*sin(a); J.plume(p, (x, y, lv + .03), 1.1 + .2*p.r.random(), .24, .03, 2, 6, 9, lv); J.foam(p, x, y, 0, .5, lv, 12); nozzle(p, x, y, lv, .08)
    return p


def _swan(p, h):
    """One line from the tail through the drop-shaped body up the neck to the bill; it swims to -y."""
    s = np.linspace(0, 1, 40); y = np.interp(s, [0, .12, .3, .42, .55, .75, .9, 1], [.62, .42, .05, -.18, -.12, .10, -.02, -.42]); z = np.interp(s, [0, .12, .3, .42, .55, .75, .9, 1], [.34, .16, .10, .28, .62, .84, 1., .93]); q = np.ones(7)/7
    y, z = (np.convolve(np.pad(v, 3, 'edge'), q, 'valid') for v in (y, z)); z = np.where(s < .36, z, .12 + (z - .12)*h/1.0*.98); r = np.interp(s, [0, .06, .18, .3, .40, .5, .62, .8, .88, .925, .955, 1], [.015, .12, .30, .34, .24, .145, .095, .070, .064, .066, .045, .012])
    p.tube('Marble', np.stack([0*s, y, z], 1), r, 20, tint='f4f3ef', crease=80)


def music():
    p = Piece('MusicFountain', 'Seaside boulevard by the Museum Centre: pool of 53 x 23 m, a wall of tall jets that swings up to 11 m, eight single tall jets, a ring of low arcs', 34)
    lv = .42; W, D = 53.1, 22.8; P = rect(W, D); p.line_stones('Limestone', P, [(0, DEEP), (0, .16), (-.10, .18), (-.10, .40), *curve((-.10, .40), (-.02, .44), (.0, .52), (-.06, .58), n=3), (-.72, .60), (-.76, .56), (-.76, DEEP)], 1.55, tint='d3cdbe', vary=.05, stain=wet(lv)); p.prism('Limestone', rect(W - 1.45, D - 1.45), DEEP, lv - .5, tint='7fa793'); J.pond(p, rect(W - 1.48, D - 1.48), lv)
    n = 26
    for i in range(n):          # the wall, on a bow
        t = i/(n - 1); a = radians(200 - 250*t); x, y = 9 + 8.6*cos(a), -.5 + 7.4*sin(a); h = 2.2 + 8.6*sin(pi*min(t*1.15, 1)*.5)**1.6; J.plume(p, (x, y, lv + .1), h*(.93 + .1*p.r.random()), .30 + .050*h, .05, 2, 5, 8, lv); J.foam(p, x, y, 0, .75, lv, 10); nozzle(p, x, y, lv, .16, .035)
    for i in range(6): x, y = -22 + i*3.6, (-5.2 if i % 2 else 5.2); J.plume(p, (x, y, lv + .1), 7.2 + 1.2*p.r.random(), .7, .06, 2, 5, 9, lv); J.foam(p, x, y, 0, 1.1, lv, 14); nozzle(p, x, y, lv, .16, .035)
    m = 26
    for i in range(m): a = i/m*tau; q = np.array([cos(a), sin(a)]); J.arc(p, (-13 + 5.2*q[0], 3.6*q[1], lv + .06), (-13 + 3.7*q[0], 2.3*q[1], lv), 1.3, .03, .16, 7, 1)
    return p


def beauties():
    p = Piece('SevenBeautiesFountain', 'Boulevard opposite Government House: round pool of 22.5 m, seven tall jets, a crown in the middle, a ring of arcs', 35)
    lv = .40; R = 11.25; round_basin(p, R, [(0, DEEP), (0, .40), (.05, .42), (.05, .52), (-.65, .54), (-.68, .50), (-.68, DEEP)], 48, 'Granite', 'c6c3bc', lv, 10.6, '7fa79c', .05, 96)
    J.plume(p, (0, 0, lv + .1), 8.6, 1.0, .09, 3, 8, 13, lv); J.foam(p, 0, 0, 0, 1.8, lv, 20)
    for i in range(7): a = i/7*tau + pi/2; x, y = 5.2*cos(a), 5.2*sin(a); J.plume(p, (x, y, lv + .1), 5.4 + .5*p.r.random(), .55, .06, 2, 7, 11, lv); J.foam(p, x, y, 0, 1., lv, 14); nozzle(p, x, y, lv, .14, .03)
    n = 40
    for i in range(n): a = (i + .5)/n*tau; q = np.array([cos(a), sin(a)]); J.arc(p, (*q*9.9, lv + .06), (*q*7.0, lv), 1.75, .03, .17, 8, 1); nozzle(p, *q*9.9, lv, .1)
    for i in range(24): a = (i + .5)/24*tau; q = np.array([cos(a), sin(a)]); J.arc(p, (*q*.7, lv + .06), (*q*3.3, lv), 3.2, .03, .18, 8, 1)
    J.foam(p, 0, 0, 6.6, 7.5, lv, 48, .8); J.foam(p, 0, 0, 2.9, 3.8, lv, 32, .8); return p


def khagani():
    p = Piece('KhaganiFountain', 'Khagani garden: pool with round corners, white rim with a pattern of thin dark waves, dark bronze of three girls at one end, white jets', 36)
    lv = .30; W, D = 17.7, 12.2; line = _oval(W, D, .62); prof = [(0, DEEP), (0, .08), *curve((0, .08), (.05, .20), (.0, .36), (-.14, .44), (-.42, .44), (-.52, .36), n=3), (-.52, DEEP)]
    p.around('Mosaic', line, prof, tint='f2eee4', stain=tone(wet(lv, .8), _net()), spin=0); p.prism('Marble', line*.94, DEEP, lv - .4, tint='4b5550'); J.pond(p, line - _off(line)*.49, lv)
    for i in range(12): a = (i + .5)/12*tau; x, y = 6.3*cos(a)*1.02, 4.0*sin(a); J.plume(p, (x, y, lv + .03), 1.15 + .35*p.r.random(), .26, .035, 2, 6, 8, lv); J.foam(p, x, y, 0, .42, lv, 12)
    with p.at(5.4, .6, 0, -60): _girls(p, lv)
    return p


def _oval(W, D, k, n=96):
    a = np.arange(n)/n*tau; f = lambda v: np.sign(v)*np.abs(v)**k; return np.stack([W/2*f(np.cos(a)), D/2*f(np.sin(a))], 1)


def _off(P): from masonry import _mitres; return _mitres(P)


def _net():
    """Thin brown waves over the rim, as the mosaic has them."""
    def f(P, N): a = np.arctan2(P[:, 1], P[:, 0])*7; w = np.sin(a*9 + P[:, 2]*14)*np.sin(a*9 - P[:, 2]*14); return np.where(np.abs(w) < .16, .62, 1.)
    return f


def _girls(p, lv):
    from figure import Clay, egg, limb, bend, head, turn
    c = Clay((-1.15, -.75, -.1), (1.15, .75, 2.05), .022); A = lambda q, k=.05: c.add(q, k); A(egg((0, 0, .05), (1.05, .62, .22)), .06)
    for x, y, lean, up in ((-.55, .05, -.18, 1.0), (.05, -.12, .05, 1.12), (.62, .08, .22, .95)):
        hip = np.array([x, y, .42]); chest = hip + (lean*.8, -.04, .46*up); neck = chest + (lean*.3, .03, .22); A(egg(hip, (.21, .19, .18))); A(limb(hip, chest, .15, .13)); A(egg(chest, (.17, .13, .15))); A(limb(chest, neck, .07, .055))
        for e in (-1, 1): [A(q, .04) for q in bend([hip + (e*.10, .05, -.02), hip + (e*.20 + lean, .52, .06), hip + (e*.12 + lean, .55, -.36)], [.11, .085, .055])]; [A(q, .03) for q in bend([chest + (e*.17, 0, .09), chest + (e*.36, .12, .16*up), chest + (e*.20 + lean*.4, .22, .52*up)], [.055, .045, .035])]
        head(neck + (0, .02, .06), .27, c, (lean, .1, 0), None, eyes=False, soft=True, ears=False); A(egg(neck + (0, -.07, .20), (.12, .13, .14)), .03); A(egg(neck + (0, -.17, .10), (.08, .08, .15)), .03)
    V, F, N = c.skin(16000); p.body('Bronze', V + (0, 0, lv + .05), F, '4b4238', crease=75); p.lathe('Marble', [(0, DEEP), (1.0, DEEP), (1.0, lv + .10), (.95, lv + .14), (0, lv + .14)], 32, tint='6b655c')


def palace():
    p = Piece('PalacePool', "Shirvanshahs' palace, the court: flat round pool of 2.6 m with one small jet", 37)
    lv = .16; round_basin(p, 1.30, [(0, DEEP), (0, .20), (-.02, .24), (-.17, .24), (-.19, .21), (-.19, DEEP)], 12, 'Limestone', 'cdbd9d', lv, 1.12, '8a9a84', .08, 48)
    J.plume(p, (0, 0, lv + .03), .42, .12, .015, 2, 6, 8, lv); J.foam(p, 0, 0, 0, .24, lv, 14, .8); nozzle(p, 0, 0, lv, .06); return p


def tulips():
    p = Piece('GlobeFountain', 'Tulip park: wide round pool with a white wall, in its middle a ball of steel net on a white block, jets in two rings', 38)
    lv = .50; R = 18.1; round_basin(p, R, [(0, DEEP), (0, .62), (.05, .64), (.05, .72), (-.40, .72), (-.40, DEEP)], 72, 'Marble', 'd8d6d0', lv, 17.74, '9db9c0', .04, 144)
    p.lathe('Marble', [(0, DEEP), (1.75, DEEP), (1.75, 1.12), (1.70, 1.17), (0, 1.17)], 64, tint='e6e4de', stain=wet(lv)); c = np.array([0, 0, 4.55]); r = 2.6
    for i in range(6): a = i/6*tau; q = np.array([cos(a), sin(a), 0]); p.tube('Steel', [q*1.05 + (0, 0, 1.1), q*.75 + (0, 0, 2.15)], .06, 8, tint='c8caca')
    for i in range(30): a = i/30*pi; b = np.arange(61)/60*tau; u = np.array([cos(a), sin(a), 0]); X = c + r*(np.sin(b)[:, None]*u + np.cos(b)[:, None]*np.array([0, 0, 1.])); L = _hoop(X[:-1], c, .024); p.loft('Marble', L, tint='d2c6b2', crease=70)
    for k in range(1, 26): z = -cos(k/26*pi); q = sqrt(1 - z*z)*r*.99; b = np.arange(72)/72*tau; X = c + np.stack([q*np.cos(b), q*np.sin(b), 0*b + z*r*.99], 1); p.loft('Marble', _hoop(X, c, .024), tint='d2c6b2', crease=70)
    for i in range(16): a = i/16*tau; x, y = 5.6*cos(a), 5.6*sin(a); J.plume(p, (x, y, lv + .05), 3.0 + .4*p.r.random(), .42, .04, 2, 6, 9, lv); J.foam(p, x, y, 0, .7, lv, 12); nozzle(p, x, y, lv, .12)
    n = 40
    for i in range(n): a = (i + .5)/n*tau; q = np.array([cos(a), sin(a)]); J.arc(p, (*q*15.6, lv + .05), (*q*12.6, lv), 1.7, .03, .16, 8, 1); nozzle(p, *q*15.6, lv, .1)
    J.foam(p, 0, 0, 12.1, 13.2, lv, 64, .7); return p


def _hoop(X, c, w):
    o = (X - c); o /= np.linalg.norm(o, axis=1)[:, None]; t = np.roll(X, -1, 0) - np.roll(X, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]; s = np.cross(t, o); return np.stack([X + o*w*a + s*w*b for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))], 1)


def marble_long():
    p = Piece('MarblePool', 'Dede Gorgud park: long pool of 47.6 x 8.7 m with a broad white marble edge, two rows of arcs that meet over the middle', 39)
    lv = .42; W, D = 47.6, 8.7; P = rect(W, D); p.line_stones('Marble', P, [(0, DEEP), (0, .05), (-.12, .06), (-.12, .20), *curve((-.12, .20), (-.02, .26), (-.02, .33), (-.10, .37), n=3), (-.10, .52), (-1.05, .54), (-1.08, .50), (-1.08, DEEP)], 1.7, tint='e0ddd2', vary=.05, stain=wet(lv)); p.prism('Marble', rect(W - 2.1, D - 2.1), DEEP, lv - .4, tint='9fb07c'); J.pond(p, rect(W - 2.13, D - 2.13), lv); n = 34
    for i in range(n):
        x = (i + .5)/n*(W - 4) - (W - 4)/2
        for s in (-1, 1): J.arc(p, (x, s*2.7, lv + .05), (x, s*.35, lv), 1.45 + .1*p.r.random(), .028, .15, 7, 1); nozzle(p, x, s*2.7, lv, .1)
    J.foam_line(p, (-W/2 + 1.9, 0), (W/2 - 1.9, 0), 1.3, lv, 40, .9); return p


# ---------------------------------------------------------------- Philharmonic garden
def triton():
    """A boy who kneels on a fish and blows a horn upwards; looks to +y. V, F."""
    from figure import Clay, egg, limb, bend, head, turn
    c = Clay((-.40, -.55, -.03), (.40, .60, 1.12), .014); A = lambda q, k=.03: c.add(q, k)
    for i, (a, b, ra, rb) in enumerate((((-.05, .46, .10), (0, .20, .13), .07, .13), ((0, .20, .13), (.05, -.15, .13), .13, .11), ((.05, -.15, .13), (-.06, -.36, .22), .11, .06), ((-.06, -.36, .22), (.05, -.42, .42), .06, .03))): A(limb(a, b, ra, rb))
    A(egg((.05, -.42, .48), (.12, .03, .07))); hip = np.array([0, -.08, .36]); ch = np.array([0, .0, .64]); A(egg(hip, (.14, .13, .12))); A(limb(hip, ch, .115, .12)); A(egg(ch, (.145, .11, .12)))
    for e in (-1, 1): [A(q) for q in bend([hip + (e*.08, .02, 0), (e*.15, .24, .30), (e*.13, .02, .17)], [.085, .068, .045])]
    [A(q, .02) for q in bend([ch + (.13, 0, .07), (.21, .20, .66), (.05, .30, .84)], [.045, .038, .03])]; [A(q, .02) for q in bend([ch + (-.13, 0, .07), (-.20, .16, .60), (-.02, .24, .80)], [.045, .038, .03])]
    head(ch + (0, .02, .13), .24, c, (0, .35, 0), None, soft=True, eyes=False); [A(egg(ch + (0, -.03, .27) + .092*np.array([sqrt(1 - z*z)*cos(i*2.4), sqrt(1 - z*z)*sin(i*2.4) - .25, z]), (.036, .036, .034)), .012) for i, z in enumerate(np.linspace(.98, -.45, 26)) if sqrt(1 - z*z)*sin(i*2.4) < .45 or z > .75]; A(limb(ch + (-.10, .05, .31), ch + (.10, .05, .31), .02), .015)
    [A(q, .012) for q in bend([(.01, .20, .82), (.02, .34, .90), (.02, .42, 1.02)], [.018, .028, .055])]; [A(limb((x, -.12, .52), (x*1.3, -.30, .34), .035, .02, .01, 5, seed=3), .02) for x in (-.08, 0, .08)]
    return c.skin(7000)[:2]


def governor():
    p = Piece('PhilharmonicFountain', "Governor's (Philharmonic) garden: black-green bronze with gold, three bowls, a crown of water on top, lion heads that spout, eight kneeling boys with horns, white marble pool", 41, 120000)
    lv = .58; R = 5.55; round_basin(p, R, [(0, DEEP), (0, .10), (-.07, .13), (-.07, .66), (.02, .68), (.02, .80), (-.42, .80), (-.42, .72), (-.36, .70), (-.36, DEEP)], 24, 'Marble', 'e2d7c0', lv, 5.17, '8fa58f', .05, 96); g, k = 'e0a83c', '26302b'; o8 = lambda r: circle(r/cos(pi/8), 8, a0=pi/8)
    for r, a, b, t in ((1.22, DEEP, 1.02, k), (1.27, 1.02, 1.10, k), (1.20, 1.10, 1.22, g), (1.12, 1.22, 1.50, k), (1.17, 1.50, 1.58, k), (.92, 1.58, 1.66, k), (.74, 1.66, 1.74, g), (.66, 1.74, 2.62, k), (.74, 2.62, 2.70, g), (.86, 2.70, 2.82, k)): p.prism('Bronze', o8(r), a, b, .015, tint=t, stain=wet(lv, .7) if a < 0 else None)
    for i in range(8):
        with p.at(0, 0, 0, i*45):
            s = np.linspace(0, 1, 12); p.tube('Bronze', np.stack([.74 + .16*np.sin(s*pi*2)*(1 - .3*s) + .10*s, 0*s, 1.62 + 1.15*s], 1), .075 - .03*s, 8, tint=k, crease=60)
            for e in (-1, 0, 1): t = np.linspace(0, 1, 7); p.tube('Bronze', np.stack([.72 + .06*np.sin(t*pi), e*(.04 + .15*t), 1.80 + .68*t*(1 - .18*abs(e))], 1), .046*np.sin(t*pi*.85 + .35), 6, tint=g, crease=60)
    bowl(p, 1.40, 3.20, .44, 'Bronze', k, 20, .62, .06, 41, 96, .1); p.lathe('Bronze', [(1.37, 3.02), (1.435, 3.03), (1.435, 3.065), (1.37, 3.075)], 96, tint=g)
    for i in range(16):
        with p.at(0, 0, 0, i*22.5 + 11.25):
            p.ball('Bronze', (1.45, 0, 3.17), .10, 12, 1.05, tint=g); p.ball('Bronze', (1.55, 0, 3.14), .055, 10, .8, tint=g); [p.ball('Bronze', (1.45, e*.075, 3.24), .035, 8, tint=g) for e in (-1, 1)]
            for q in range(5): b = (q - 2)*.5; p.ball('Bronze', (1.42, .125*sin(b)*1.2, 3.17 + .125*cos(b)), .032, 8, tint=g)
    p.lathe('Bronze', curve((0, 2.9), (.50, 2.9), (.50, 2.9), (.50, 3.24), (.50, 3.24), (.40, 3.34), (.22, 3.50), (.17, 3.75), (.24, 3.92), (.15, 4.10), (.15, 4.25), (.26, 4.36), (0, 4.36), n=4), 40, tint=k)
    for z, r in ((3.36, .39), (3.92, .245), (4.10, .16)): p.lathe('Bronze', [(r - .04, z - .025), (r + .015, z - .018), (r + .015, z + .018), (r - .04, z + .025)], 40, tint=g)
    bowl(p, .74, 4.62, .28, 'Bronze', k, 18, .24, .045, 42, 64, .1); p.lathe('Bronze', [(.71, 4.52), (.755, 4.53), (.755, 4.56), (.71, 4.57)], 56, tint=g)
    p.lathe('Bronze', curve((0, 4.42), (.17, 4.42), (.17, 4.42), (.17, 4.65), (.09, 4.78), (.12, 4.95), (.08, 5.12), (.15, 5.22), (0, 5.22), n=4), 28, tint=k); bowl(p, .42, 5.40, .20, 'Bronze', k, 14, .14, .035, 43, 48, .1); p.lathe('Bronze', curve((0, 5.28), (.07, 5.28), (.07, 5.28), (.05, 5.42), (.08, 5.50), (.03, 5.58), (0, 5.59), n=3), 16, tint=g)
    n = 28
    for i in range(n): a = i/n*tau; q = np.array([cos(a), sin(a)]); J.arc(p, (*q*.03, 5.58), (*q*.66, 4.60), .16, .02, .075, 7, 1, 1.3)
    J.curtain(p, J.rim(.42, 20), 5.38, 4.60, .10, 5, .9, .6); J.curtain(p, J.rim(.74, 30), 4.60, 3.18, .18, 6, .92, .6); J.foam(p, 0, 0, .55, 1.0, 3.165, 20, .6)
    for i in range(16): a = radians(i*22.5 + 11.25); q = np.array([cos(a), sin(a)]); J.arc(p, (*q*1.60, 3.12), (*q*(2.60 + .15*p.r.random()), lv), .02, .02, .10, 8, 2)
    J.foam(p, 0, 0, 2.40, 2.95, lv, 36, .6); V, F = triton()
    for i in range(8):
        a = i*45 + 22.5
        with p.at(4.15*cos(radians(a)), 4.15*sin(radians(a)), 0, a - 90):
            p.box('Granite', (-.31, -.42, DEEP), (.31, .42, .62), .01, tint='6e6c66', stain=wet(lv)); p.box('Granite', (-.34, -.45, .62), (.34, .45, .72), .01, tint='3c3d3c'); p.body('Bronze', V*.86 + (0, 0, .73), F, '1f2925', crease=75); J.arc(p, (.02, .38, 1.62), (.05, -.85, lv), .42, .014, .07, 8, 2); J.arc(p, (-.05, .45, .815), (-.05, 1.0, lv), .03, .025, .09, 5, 1); J.foam(p, .05, -.85, 0, .28, lv, 10); J.foam(p, -.05, .98, 0, .22, lv, 10)
    return p


def oldcity():
    p = Piece('GateFountain', 'By the wall of the Old City: round pool of polished dark brown granite, two carved pale bowls, arcs out of both, a ring of short jets', 42)
    lv = .50; R = 5.6; round_basin(p, R, [(0, DEEP), (0, .10), (-.08, .12), (-.08, .44), *curve((-.08, .44), (.02, .47), (.05, .54), (.0, .61), (-.08, .63), n=3), (-.62, .60), (-.66, .56), (-.66, DEEP)], 24, 'Granite', '574235', lv, 4.93, '7d9a96', .05, 96); o8 = lambda r: circle(r/cos(pi/8), 8, a0=pi/8); t = 'd5d6d0'
    p.lathe('Granite', [(0, DEEP), (.85, DEEP), (.85, .62), (.82, .65), (0, .65)], 48, tint='574235'); p.prism('Granite', o8(.46), .64, 1.12, .015, tint='574235'); p.prism('Marble', o8(.50), 1.11, 1.18, .012, tint=t)
    p.lathe('Marble', curve((0, 1.17), (.40, 1.17), (.40, 1.17), (.34, 1.26), (.24, 1.36), (.30, 1.50), (.30, 1.55), (0, 1.55), n=4), 40, push=lobes(12, .03, 1.18, 1.5), tint=t); bowl(p, 1.02, 1.98, .48, 'Marble', t, 28, .30, .06, 51, 96, .12)
    p.lathe('Marble', curve((0, 1.7), (.30, 1.7), (.30, 1.7), (.30, 2.02), (.30, 2.02), (.18, 2.12), (.14, 2.3), (.22, 2.46), (.22, 2.50), (0, 2.50), n=4), 36, tint=t); bowl(p, .68, 2.88, .40, 'Marble', t, 22, .22, .05, 52, 72, .12); p.lathe('Marble', curve((0, 2.7), (.16, 2.7), (.16, 2.7), (.12, 2.95), (.17, 3.04), (.10, 3.12), (0, 3.13), n=3), 24, tint=t)
    for i in range(28): a = i*2.39996; q = np.array([cos(a), sin(a)]); J.arc(p, (*q*.05, 3.13), (*q*.60, 2.85), .22, .02, .08, 6, 1, 1.2)
    J.foamy(p, (0, 0, 3.1), .42, .11, 2.86, 6, 6)
    for r, z, n, out, h in ((.62, 2.90, 16, 2.0, .42), (.95, 2.0, 16, 2.35, .34)):
        for i in range(n): a = (i + .5*(r < .7))/n*tau; q = np.array([cos(a), sin(a)]); J.arc(p, (*q*r, z), (*q*(out + .1*p.r.random()), lv), h, .02, .14, 9, 1, 1.1)
    J.curtain(p, J.rim(.68, 24), 2.86, 1.96, .10, 5, .9, .6); J.curtain(p, J.rim(1.02, 34), 1.96, lv, .14, 6, .9, .6); J.foam(p, 0, 0, 1.75, 2.6, lv, 36, .8)
    for i in range(48): a = i/48*tau; q = np.array([cos(a), sin(a)]); J.arc(p, (*q*4.72, lv + .04), (*q*4.0, lv), .34, .025, .08, 5, 1, 1.2); nozzle(p, *q*4.72, lv, .05) if i % 2 == 0 else None
    J.foam(p, 0, 0, 3.82, 4.18, lv, 48, .8); return p


def well():
    p = Piece('OldCityWell', 'Old City, by a house wall: worn stone post with a spout, a rough trough and a stone pit in the ground, brown and green from water', 43); t = 'b7a68a'
    slime = lambda P, N: np.stack([1 - .42*(g := np.clip((1.33 - P[:, 2])/.25, 0, 1)*np.clip(.9 + .5*np.sin(P[:, 0]*31 + P[:, 2]*3), 0, 1)), 1 - .50*g, 1 - .88*g], 1)
    for a, b in ((DEEP, .72), (.724, 1.06), (1.064, 1.30)): p.box('Limestone', (-.275, .02, a), (.275, .50, b), .012, tint='a08a66', vary=.08, stain=slime)
    p.box('Limestone', (-.29, .00, 1.302), (.29, .52, 1.50), .012, tint='a59b8a')
    for a, b, o in ((1.49, 1.54, .02), (1.535, 1.585, .05), (1.58, 1.65, .08)): p.box('Limestone', (-.29 - o, .0 - o, a), (.29 + o, .52 + o*.5, b), .014, tint='a59b8a')
    for s in (-1, 1): p.box('Limestone', (min(s*.10, s*.24), -.012, 1.34), (max(s*.10, s*.24), .02, 1.47), .008, tint='978d7c'); p.ball('Limestone', (s*.045, -.04, 1.43), .045, 12, 1.3, tint='c8b596')
    r = np.random.default_rng(5); worn = lambda V: V + .012*np.stack([np.sin(V[:, 1]*17 + V[:, 2]*11), np.sin(V[:, 0]*13 + V[:, 2]*19), np.sin(V[:, 0]*15 + V[:, 1]*12)*(V[:, 2] > .02)], 1)
    def lump(lo, hi, tint, n=7, stain=None):        # a rough block with rounded, wavy faces
        lo, hi = np.array(lo), np.array(hi); q = [rect(hi[0] - lo[0] - e, hi[1] - lo[1] - e, (lo[0] + hi[0])/2, (lo[1] + hi[1])/2) for e in (0., .05)]; L = []
        for z, k in [(lo[2], 0), *[(z, 0) for z in np.linspace(max(lo[2], 0), hi[2] - .03, 5)], (hi[2], 1)]: s_ = q[k]; L.append([(*(a + (b - a)*u), z) for a, b in zip(s_, np.roll(s_, -1, 0)) for u in np.arange(n)/n])
        L = np.array(L); L = worn(L.reshape(-1, 3)).reshape(L.shape); p.loft('Limestone', L, closed=False, tint=tint, crease=55, stain=stain or _rough(77, .22))
    lump((-.70, -.72, DEEP), (.70, -.56, .55), '857b60'); lump((-.70, -.10, DEEP), (.70, .02, .52), '7d6640'); lump((-.688, -.60, DEEP), (-.55, -.06, .55), '857b60'); lump((.55, -.60, DEEP), (.688, -.06, .545), '857b60'); p.box('Limestone', (-.57, -.58, DEEP), (.57, -.08, .30), .01, tint='6b5228'); J.pond(p, [(-.56, -.57), (.56, -.57), (.56, -.09), (-.56, -.09)], .40)
    lump((-.22, -.90, .12), (-.045, -.66, .46), '92876b', 4); lump((.045, -.90, .12), (.22, -.66, .46), '92876b', 4); lump((-.06, -.86, .10), (.06, -.66, .285), '6f5f3e', 3)
    lump((-.85, -2.00, DEEP), (-.62, -.72, .11), '8d8d88'); lump((.62, -2.00, DEEP), (.85, -.72, .11), '8d8d88'); lump((-.85, -2.2, DEEP), (.85, -1.96, .125), '8d8d88'); lump((-.66, -.90, DEEP), (.66, -.70, .10), '6e6656'); p.box('Limestone', (-.64, -1.98, DEEP), (.64, -.86, .012), .002, tint='8a6a2c', stain=_rough(8, .5)); J.pond(p, [(-.635, -1.97), (.635, -1.97), (.635, -.87), (-.635, -.87)], .05)
    J.arc(p, (0, -.05, 1.41), (.0, -.22, .40), .004, .05, .07, 8, 2, 1.2); J.foam(p, 0, -.22, 0, .13, .40, 10); J.arc(p, (0, -.88, .30), (0, -.98, .05), .003, .03, .05, 6, 2, 1.1); J.foam(p, 0, -.98, 0, .11, .05, 10); return p


HEYDAR = [(1416.2, 315.3), (1419.9, 319.6), (1437.5, 329.4), (1448.2, 323.8), (1456.5, 325.3), (1463.9, 331.7), (1505.5, 338.9), (1528.1, 342.0), (1532.6, 338.7), (1541.7, 338.9), (1551.6, 341.6), (1563.5, 337.5), (1558.7, 330.6), (1538.6, 313.6), (1522.6, 306.0), (1501.3, 298.6), (1483.4, 295.7), (1465.3, 296.2), (1448.0, 298.6), (1436.8, 302.4), (1427.1, 305.4), (1421.1, 305.4), (1417.8, 307.1), (1415.5, 310.2)]


def heydar():
    p = Piece('ParkLake', 'Heydar Aliyev park: the long curved pool of 148 x 46 m after the outline on the map; edge of pale stone, two groups of tall jets, a row of arcs. No photo was found: likely, not sure', 44)
    P = np.array(HEYDAR[::-1]) - (1489.5, 318.8); n = len(P); Q = np.concatenate([[.5*(2*b + (c - a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b - a - 3*c + d)*t**3) for t in np.arange(4)/4] for a, b, c, d in ((P[i - 1], P[i], P[(i + 1) % n], P[(i + 2) % n]) for i in range(n))]); lv = .30
    p.line_stones('Limestone', Q, [(0, DEEP), (0, .36), (.04, .37), (.04, .45), (-.60, .46), (-.62, .42), (-.62, DEEP)], 1.8, core=False, tint='cfc7b6', vary=.05, stain=wet(lv)); p.around('Limestone', Q, [(-.02, DEEP), (-.02, .35), (-.60, .40), (-.60, DEEP)], tint='6a655b'); from masonry import _mitres; I = Q - _mitres(Q)*.58
    p.prism('Limestone', I, DEEP, lv - .4, tint='86a8a0'); J.pond(p, I, lv, concave=True)
    for cx, cy in ((-22, -3), (28, 3)):
        J.plume(p, (cx, cy, lv + .1), 8.5, .9, .08, 3, 7, 12, lv); J.foam(p, cx, cy, 0, 1.6, lv, 18)
        for i in range(10): a = i/10*tau; x, y = cx + 6*cos(a), cy + 6*sin(a); J.plume(p, (x, y, lv + .05), 4.2 + .4*p.r.random(), .5, .045, 2, 5, 9, lv); J.foam(p, x, y, 0, .8, lv, 12); nozzle(p, x, y, lv, .14, .03)
    for i in range(12): x = -58 + i*2.5; y = -3.5 + .02*i; J.foamy(p, (x, y, lv), .8, .2, lv, 5, 5); J.foam(p, x, y, 0, .5, lv, 10)
    return p


ALL = (oldcity, well, heydar, mushroom, colonnade, balls, stepcone, lambda: sunk('SunkBasinWide', 4.4, 6, 15), lambda: sunk('SunkBasinNarrow', 3.2, 8, 16), academy, andalusian, bank, goblets, dandelions, swans, music, beauties, khagani, palace, tulips, marble_long, governor)
