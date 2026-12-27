"""The set for every other fountain on the map: round basins, a long basin in pieces, jets out of the paving, a wall fountain, a drinking fountain."""
import numpy as np
from math import cos, sin, tau, pi, radians
from masonry import Piece, circle, rect, curve
import jets as J
from known import round_basin, wet, tone, runs, nozzle, floor, DEEP, lobes, bowl, _rough
STONE = {3: ('b9aa92', .42, .30), 5: ('c2bfb8', .46, .36), 9: ('b9b6b0', .50, .46), 15: ('c6c2b9', .52, .55)}      # tint, height of the wall, width of the edge


def round_(D, kind, seed):
    words = {'Jet': 'one jet in the middle', 'Ring': 'a ring of arcs that meet round a low jet', 'Crown': 'a crown of jets that opens like a flower, with a ring of foam jets'}
    p = Piece(f'Round{D}{kind}', f'Round granite basin of {D} m, {words[kind]}', seed); t, h, w = STONE[D]; R = D/2; lv = h - .13
    o = .05 if D > 4 else .04; prof = [(-o, DEEP), (-o, .08), (-o - .02, .10), (-o - .02, h - .12), (-.02, h - .11), *curve((-.02, h - .11), (0, h - .07), (-.02, h - .01), (-.05, h), n=2), (-w + .02, h - .004), (-w, h - .03), (-w, h - .10), (-w + .04, h - .12), (-w + .04, DEEP)]
    round_basin(p, R, prof, max(8, round(R*tau/1.15)), 'Granite', t, lv, R - w + .02, '9fb2ae', .06, max(48, round(R*14)))
    s = {3: 1.1, 5: 1.7, 9: 3.0, 15: 4.6}[D]; r = R - w
    if kind == 'Jet':
        J.plume(p, (0, 0, lv + .06), s*1.15, .14 + s*.11, .02 + .012*s, 3, 8, 12, lv); J.foam(p, 0, 0, 0, .3 + s*.18, lv, 16); nozzle(p, 0, 0, lv, .1, .03)
        if D > 8:
            for i in range(8): a = i/8*tau; x, y = r*.62*cos(a), r*.62*sin(a); J.foamy(p, (x, y, lv), .55, .16); J.foam(p, x, y, 0, .38, lv, 12)
    if kind == 'Ring':
        n = {3: 12, 5: 18, 9: 30, 15: 44}[D]; a0, b0 = r - .18 - .012*D, r*(.42 if D < 15 else .55)
        for i in range(n): a = (i + .5)/n*tau; q = np.array([cos(a), sin(a)]); J.arc(p, (*q*a0, lv + .05), (*q*b0, lv), s*.42*(1 + .05*p.r.random()), .022, .07 + .012*D, 8, 1 if D > 5 else 2); nozzle(p, *q*a0, lv, .08)
        J.foam(p, 0, 0, b0 - .06*D**.5, b0 + .08*D**.5, lv, 36, .9); J.foamy(p, (0, 0, lv), .35 + s*.16, .10 + .03*s); J.foam(p, 0, 0, 0, .22 + .09*s, lv, 14); nozzle(p, 0, 0, lv, .08, .03)
    if kind == 'Crown':
        for k, (n, out, high) in enumerate((({3: 10, 5: 14, 9: 22, 15: 30}[D], .60, .72), ({3: 6, 5: 8, 9: 12, 15: 18}[D], .32, 1.))):
            for i in range(n): a = (i + .5*k)/n*tau; q = np.array([cos(a), sin(a)]); J.arc(p, (*q*(.05 + .02*D**.5), lv + .10), (*q*r*out*(1 + .05*p.r.random()), lv), s*high*(1 + .05*p.r.random()), .025, .08 + .012*D, 9, 1)
            J.foam(p, 0, 0, r*out - .05*D**.5, r*out + .10*D**.5, lv, 32, .8)
        J.plume(p, (0, 0, lv + .1), s*1.2, .10 + .06*s, .02 + .01*s, 2, 6, 10, lv); p.lathe('Bronze', [(0, -.4), (.06 + .02*D**.5, -.4), (.07 + .025*D**.5, lv + .05), (.05, lv + .09), (0, lv + .09)], 16, tint='6d6a64')
        if D > 4:
            n = {5: 6, 9: 10, 15: 16}[D]
            for i in range(n): a = (i + .5)/n*tau; x, y = r*.84*cos(a), r*.84*sin(a); J.foamy(p, (x, y, lv), .30 + .02*D, .10 + .003*D, lv, 6, 6); J.foam(p, x, y, 0, .22 + .008*D, lv, 10)
    return p


def long_(W, end, seed):
    """The run goes along x, 4 m each; the end closes it at +x (turn it by 180 degrees for the other one) and starts at x = 0."""
    t = 'c2bfb8'; lv = .33; h = .46; w = .38; name = f'Long{"Wide" if W > 6 else ""}{"End" if end else "Mid"}'; rows = (-2., 2.) if W > 6 else (0.,)
    p = Piece(name, f'Long granite basin {W} m wide, {"the end, 2 m, it closes the side of +x; x = 0 joins the run" if end else "a piece of 4 m that repeats along x"}, {"two rows" if W > 6 else "a row"} of jets', seed, kind='end' if end else 'run', length=None if end else 4.)
    prof = [(0, DEEP), (0, .08), (-.02, .10), (-.02, h - .12), (.02, h - .11), *curve((.02, h - .11), (.04, h - .07), (.02, h - .01), (-.01, h), n=2), (-w, h - .004), (-w, h - .10), (-w + .04, h - .12), (-w + .04, DEEP)]
    from masonry import _in, _clean, lin; core = _in(_clean(prof), .012)
    def wall(a, b, o, n, m0=None, m1=None, **k):
        a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.hypot(*d); d /= L; o = np.array(o, float); f = lambda s, e: (a + d*(s*L + e), np.array(m0) if s == 0 and m0 else np.array(m1) if s == 1 and m1 else o)
        for i in range(n): p.stone('Granite', [f(i/n, .0025 if i or m0 else .0), f((i + 1)/n, -.0025 if i < n - 1 or m1 else 0)], prof, tint=t, vary=.05, stain=wet(lv), spin=None)
        g = [f(0, 0 if m0 else .004), f(1, 0 if m1 else -.004)]; p.loft('Granite', [[(*(x[0] + np.asarray(x[1])*o_), z) for o_, z in core] for x in g], closed=False, tint=np.asarray(lin(t))*.42)
    x0, x1 = (0, 2.) if end else (-2., 2.); y = W/2
    wall((x0, -y), (x1, -y), (0, -1), 2 if end else 3, None, (1, -1) if end else None); wall((x1, y), (x0, y), (0, 1), 2 if end else 3, (1, 1) if end else None, None)
    if end: wall((x1, -y), (x1, y), (1, 0), round(W/1.2), (1, -1), (1, 1))
    xi = x1 - w + .06 if end else x1; yi = y - w + .06; p.prism('Granite', [(x0 + .002, -yi), (xi - .002, -yi), (xi - .002, yi), (x0 + .002, yi)], DEEP, lv - .35, tint='9fb2ae'); yi -= .03; xi = xi - .03 if end else xi; J.pond(p, [(x0, -yi), (xi, -yi), (xi, yi), (x0, yi)], lv)
    for r in rows:
        for x in ((.5,) if end else (-1.5, -.5, .5, 1.5)): J.plume(p, (x, r, lv + .05), 1.25 + .2*p.r.random(), .26, .035, 2, 7, 10, lv); J.foam(p, x, r, 0, .42, lv, 12); nozzle(p, x, r, lv, .1)
    if end: p.r.random(); [J.foamy(p, (1.25, r, lv), .5, .14) for r in rows]; [J.foam(p, 1.25, r, 0, .32, lv, 12) for r in rows]
    return p


def dry():
    p = Piece('DryJets', 'Flat fountain: twelve jets of changing height out of dark granite slabs, water runs into a slit; people walk and cars may drive over it', 71, hit=None); W = 6.
    n = 10; s = W/n
    p.box('Granite', (-W/2, -W/2, DEEP), (W/2, W/2, .004), .002, tint='3c3c3c')
    for i in range(n):
        for j in range(n):
            x, y = -W/2 + (i + .5)*s, -W/2 + (j + .5)*s; p.box('Granite', (x - s/2 + .003, y - s/2 + .003, -.1), (x + s/2 - .003, y + s/2 - .003, .018), .003, tint='8d8c89' if (i in (0, n - 1) or j in (0, n - 1)) else '6b6b6a', vary=.12)
    for i in range(4):
        for j in range(4):
            if (i in (1, 2)) and (j in (1, 2)): continue
            x, y = (i - 1.5)*1.2, (j - 1.5)*1.2; p.lathe('Steel', [(0, -.05), (.13, -.05), (.13, .021), (.12, .024), (.035, .024), (.03, .012), (0, .012)], 24, tint='8d9092') if 0 else None
            with p.at(x, y): p.lathe('Steel', [(0, -.05), (.13, -.05), (.13, .021), (.12, .025), (.035, .025), (.03, .019), (0, .019)], 24, tint='8d9092'); J.plume(p, (0, 0, .025), 1.1 + 1.0*p.r.random(), .26, .03, 2, 7, 10, .02); J.foam(p, 0, 0, .10, .42, .019, 14, .7)
    with p.at(0, 0): p.lathe('Steel', [(0, -.05), (.17, -.05), (.17, .021), (.16, .025), (.045, .025), (.04, .019), (0, .019)], 28, tint='8d9092'); J.plume(p, (0, 0, .025), 2.9, .5, .045, 3, 8, 12, .02); J.foam(p, 0, 0, .12, .8, .019, 18, .8)
    J.pond(p, circle(2.45, 40), .0195); return p


def arch(w, h, n=14):
    """Half width w, height h over the springing: the pointed arch of Baku, two arcs that meet, from right to left."""
    from math import acos; c = .75*w; R = w + c; e = acos(c/R); a = np.linspace(0, e, n); x = R*np.cos(a) - c; z = R*np.sin(a)/(R*sin(e))*h; x[-1] = 0; return [(a, b) for a, b in zip(x, z)] + [(-a, b) for a, b in zip(x[-2::-1], z[-2::-1])]


def wall_fountain():
    p = Piece('WallFountain', 'Drinking fountain in a stone wall with a pointed niche (Ateshgah, Old City): spout, trough on top of the base, frieze and cornice; stands on its own or against a wall behind it', 72)
    t = 'e8cb98'; W, H = 2.9, 2.62; r = dict(tint=t, vary=.045, stain=_rough(72, .05))
    p.box('Limestone', (-W/2 + .02, .30, DEEP), (W/2 - .02, .60, H - .02), .01, tint='a08c62')          # the back
    p.box('Limestone', (-W/2 - .06, -.36, DEEP), (W/2 + .06, .32, .14), .012, **r)
    for i in range(3): x = -W/2 + i*W/3; p.box('Limestone', (x + .003, -.29, .12), (x + W/3 - .003, .33, .30), .004, **r); p.box('Limestone', (x + .003, -.29, .72), (x + W/3 - .003, .33, .86), .004, **r)
    p.box('Limestone', (-W/2 + .003, -.29, .306), (-W/2 + .40, .33, .714), .004, **r); p.box('Limestone', (W/2 - .40, -.29, .306), (W/2 - .003, .33, .714), .004, **r); p.box('Limestone', (-W/2 + .38, -.24, .29), (W/2 - .38, .33, .73), .004, **r)
    # shelf with the trough
    p.box('Limestone', (-W/2 - .05, -.36, .855), (W/2 + .05, -.20, .97), .015, **r); p.box('Limestone', (-W/2 - .05, .10, .855), (W/2 + .05, .33, .97), .012, **r)
    for s in (-1, 1): p.box('Limestone', (min(s*.62, s*(W/2 + .05)), -.21, .855), (max(s*.62, s*(W/2 + .05)), .11, .97), .012, **r)
    p.box('Limestone', (-.64, -.22, .80), (.64, .12, .875), .004, tint='85795a'); J.pond(p, [(-.625, -.205), (.625, -.205), (.625, .105), (-.625, .105)], .935)
    # front plate with the niche: stones round the arch
    z0, z1 = .965, 2.30; aw, ah, sp = .80, .72, 1.30; A = [(x, sp + z) for x, z in arch(aw, ah)]; y0, y1 = -.16, .16
    def plate(line, y0, y1, **k): L = np.array(line, float); p.loft('Limestone', [np.c_[L[:, 0], np.full(len(L), y), L[:, 1]] for y in (y0, y1)], closed=False, crease=30, **k)
    m = len(A)//2
    plate([(aw, z0), (1.30, z0), (1.30, z1), (0, z1), *A[m::-1]], y0, y1, **r); plate([(-1.30, z0), (-aw, z0), *A[:m - 1:-1], (0, z1), (-1.30, z1)], y0, y1, **r)
    for s in (-1, 1):
        for a, b in ((z0, 1.42), (1.42, 1.86), (1.86, z1)): p.box('Limestone', (min(s*1.29, s*W/2), -.25, a + .002), (max(s*1.29, s*W/2), .33, b - .002), .005, **r)
    p.box('Limestone', (-W/2, -.25, z1), (W/2, .33, z1 + .17), .005, **r)
    for a, b, o in ((z1 + .165, z1 + .22, .03), (z1 + .215, z1 + .28, .08), (z1 + .275, H + .04, .13)): p.box('Limestone', (-W/2 - o, -.25 - o, a), (W/2 + o, .60 + o*.5, b), .012, **r)
    # rope round the arch, stone behind with stains, plate, spout
    p.tube('Limestone', [(x, y0 - .005, z) for x, z in [(aw + .045, z0 + .01), *[(x*1.055, sp + (z - sp)*1.06) for x, z in A], (-aw - .045, z0 + .01)]], .028, 8, **r)
    p.box('Limestone', (-.42, .24, 1.62), (.42, .31, 1.90), .008, tint='4c4a45'); p.box('Limestone', (-.11, .06, 1.30), (.11, .31, 1.50), .02, tint=t, stain=runs(5, .3)); p.tube('Bronze', [(0, .08, 1.41), (0, -.02, 1.40), (0, -.06, 1.36)], .022, 10, tint='8a6d3c')
    J.arc(p, (0, -.06, 1.35), (0, -.12, .935), .002, .022, .045, 7, 2, 1.2); J.foam(p, 0, -.11, 0, .10, .935, 10); return p


def drinking():
    p = Piece('DrinkingFountain', 'Small drinking fountain of granite: eight-sided post with a bowl, a bronze tap that bubbles, a step for children', 73)
    t = 'aaa7a1'; o8 = lambda r: circle(r/cos(pi/8), 8, a0=pi/8); k = dict(tint=t, vary=.04)
    p.prism('Granite', o8(.42), DEEP, .10, .012, **k); p.prism('Granite', o8(.21), .095, .20, .01, **k); p.prism('Granite', o8(.165), .195, .74, .008, stain=runs(9, .25), **k); p.prism('Granite', o8(.20), .735, .79, .01, **k)
    p.lathe('Granite', curve((0, .785), (.15, .785), (.15, .785), (.26, .82), (.33, .89), (.33, .89), (.345, .91), (.34, .95), (.33, .96), (.33, .96), (.295, .96), (.295, .96), (.26, .915), (.12, .89), (0, .885), n=4), 56, **k)
    J.pond(p, circle(.262, 28), .918); p.lathe('Bronze', [(0, .87), (.045, .87), (.045, .925), (.022, .94), (.018, 1.0), (.03, 1.01), (.03, 1.03), (0, 1.03)], 20, tint='9a7a45'); p.lathe('Bronze', [(0, .90), (.02, .90), (.02, .921), (0, .921)], 12, tint='9a7a45') if 0 else None
    p.box('Granite', (-.20, -.72, DEEP), (.20, -.44, .17), .01, **k); J.arc(p, (0, 0, 1.03), (.0, -.17, .918), .09, .014, .035, 8, 2, 1.2); J.foam(p, 0, -.17, 0, .06, .918, 8); return p


ALL = tuple((lambda D=D, k=k, s=s: round_(D, k, s)) for s, (D, k) in enumerate(((D, k) for D in (3, 5, 9, 15) for k in ('Jet', 'Ring', 'Crown')), 51)) + (lambda: long_(4.4, False, 63), lambda: long_(4.4, True, 64), lambda: long_(8.4, False, 65), lambda: long_(8.4, True, 66), dry, wall_fountain, drinking)
