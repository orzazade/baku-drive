"""The Eastern Bazaar: ribbed domes over a low stone market. A big dome in a row of small ones, a second big one near the avenue, one behind, and
one on its own round house at the corner; tall gates of paired slabs between them. White panels in diamonds, as they are since 2022.
A gate stands beside it too. Where the domes stand comes from the lines of sight of seven street photos and one far view."""
from base import *

S1, S2, S3 = ashlar('d9c6a2'), ashlar('cdb892'), ashlar('bfa983'); CON, CON2, CON3 = paint('a99f8f'), paint('93897a'), paint('bdb4a4')
WH = [paint(k) for k in ('ebece9', 'd3dce2', 'e6e7e4', 'c9d4db')]; DARK, FR = paint('2b2d30'), paint('3a3d41'); ROOF, YARD = paint('8f8d88'), paint('85827c')
SEA = [glaze(k) for k in ('33434b', '3b4b53', '2f3e46')]; INK = paint('4a3c2c'); STEP, STEP2 = paint('d3c3a4'), paint('c4b494')

A, B, C, D = (-28., 9.), (19.6, -22.2), (40.3, -42.6), (1.4, 27.2); BIG = 16.6; GX = -1.5
LOW = 5.6

def rise_(u): return max(0., 1 - u**1.7)**.6           # the curve of the domes, read off the far view: fuller than a cone, sharper than a ball

def dome(x, y, z, r, h, rows=9, cells=6, strips=True):
    """Eight fields of white diamonds; between them two concrete ribs with a strip of windows that ends under the top."""
    us = [cos(pi/2*j/rows) for j in range(rows + 1)]; us[-1] = 0.
    def at(t, u, out=0.): q = u*r + out*(u > .02); return (q*sin(t), -q*cos(t), z + h*rise_(u) + out*(1 - u)*.9)
    g, e = radians(3.6), radians(6.4)
    with frame(x, y):
        for i in range(8):
            t = tau*i/8 + tau/16; a, b = t + e, t + tau/8 - e
            for j in range(rows - 1):
                for c in range(cells):
                    p, q = a + (b - a)*c/cells, a + (b - a)*(c + 1)/cells; f = [at(p, us[j]), at(q, us[j]), at(q, us[j + 1]), at(p, us[j + 1])]
                    mid = at((p + q)/2, (us[j] + us[j + 1])/2, .13)
                    for k in range(4): m.face(WH[(k + (k > 1)) % 4], f[k], f[(k + 1) % 4], mid)
            for s in (-1, 1):                                                       # the ribs
                lo, hi = sorted((t + s*g, t + s*e))
                for j in range(rows - 1):
                    u, w = us[j], us[j + 1]
                    m.face(CON, at(lo, u, .3), at(hi, u, .3), at(hi, w, .3), at(lo, w, .3))
                    m.face(CON2, at(lo, u, -.05), at(lo, u, .3), at(lo, w, .3), at(lo, w, -.05)); m.face(CON2, at(hi, u, .3), at(hi, u, -.05), at(hi, w, -.05), at(hi, w, .3))
            for j in range(rows - 1):                                               # the strip between them
                u, w = us[j], us[j + 1]; k = (SEA[(i + j) % 3] if strips and j < rows - 3 else CON3)
                m.face(k, at(t - g, u), at(t + g, u), at(t + g, w), at(t - g, w))
                if k != CON3:
                    n = us[j]*.96 + us[j + 1]*.04; m.face(FR, at(t - g, u, .06), at(t + g, u, .06), at(t + g, n, .06), at(t - g, n, .06))
        q = us[rows - 1]*r + .32; zc = z + h*rise_(us[rows - 1]) + .28                # the cap
        turned(CON, [(zc - .5, q), (zc, q), (z + h + .42, .12)], 16, cap=False); turned(CON2, [(z + h + .3, .12), (z + h + 1.5, .05)], 6)

def ringbeam(x, y, z, r, n=48, skirt=1.3, h=.9):
    """The concrete ring a dome sits on; under it the wall leans in."""
    with frame(x, y): turned(CON, [(z - h - skirt, r - .7), (z - h, r + .5), (z, r + .62), (z + .02, r - .4)], n, cap=False)

def arched(w, z0, z1, wall=S1, bay=6.2, deep=.5, top=S2):
    """A wall of wide flat arches with dark glass, a plinth and a flat cornice."""
    n = max(1, round(w/bay)); u = w/n
    if w < 3.4: quad(wall, -w/2, w/2, 0, z1); slab(top, 0, 0, z1 - .5, w + .16, .55, .16); return
    for i in range(n):
        x = -w/2 + u*(i + .5); a = min(u/2 - .7, 2.6); arch = bow(x - a, x + a, z0 + 1.5, 1.35, 10, .15)
        quad(S3, x - u/2, x + u/2, 0, z0, 0); archwall(wall, x - u/2, x + u/2, z0, z1, arch, z0, deep, S2, SEA[i % 3])
        archbars(FR, arch, z0, deep - .05, 4, 2, .08); archivolt(S2, arch, z0, .22, 0, .1)
    slab(top, 0, 0, z1 - .5, w + .2, .55, .2); slab(S3, 0, 0, z1 + .05, w + .3, .12, .3)

def gate(name=False, top=18.):
    """Two pairs of tall slabs with a lattice between each pair, and a board between them. The way through is 5.4 m wide."""
    low = 3. if name else -LOW + .1
    for s in (-1, 1):
        for x in (3.3, 6.2): box(S1, s*x, 0, -low, 1.2, 3., top + low); box(S2, s*x, 0, top, 1.36, 3.16, .16)
        l, r = sorted((s*3.9, s*5.6)); c = s*4.75; h = top - .7; z0 = -low
        quad(DARK, l, r, z0, h, -1.1); m.face(DARK, (r, 1.1, z0), (l, 1.1, z0), (l, 1.1, h), (r, 1.1, h)); flat(S2, l, r, -1.1, 1.1, h)
        at = 1.8 if name else 6.; n = round((top - 1 - at)/1.1)
        for y, o in ((-1.18, -1), (1.18, 1)):
            for j in range(n):
                z, t = at + (h - at)*j/n, at + (h - at)*(j + 1)/n
                for d in (1, -1): fit(CON3, [(c - .85*d, y, z - .09), (c + .85*d, y, t - .09), (c + .85*d, y, t + .09), (c - .85*d, y, z + .09)], (0, o, 0))
    z = top - 9.; box(S1, 0, -.2, z, 5.38, 1.5, 5.)
    for e in (z, z + 4.8): box(S2, 0, -.2, e, 5.36, 1.62, .2)
    if name: letters(INK, 'Şərq', 0, -.96, z + 2.7, 1.9, .1, 3.9); letters(INK, 'bazarı', 0, -.96, z + .8, 1.6, .1, 4.4)

def block(p, z0, z1, wall=S2, band=True):
    """A hall on the low roof: plain stone with a dark window band."""
    for i, w in sides(p):
        quad(wall, -w/2, w/2, z0, z1)
        if band and w > 5: slab(FR, 0, 0, z1 - 2.1, w - 1.6, 1.3, .06); [quad(SEA[j % 3], x - .85, x + .85, z1 - 2., z1 - .9, -.09) for j, x in enumerate(row(w - 2, max(1, round((w - 2)/1.9))))]
        slab(CON3, 0, 0, z1 - .35, w + .2, .4, .12)
    lid(ROOF, p, z1 - .1)

def build(ring):
    low = [(-51.1, 8.4), (-49.7, -18.1), (-41., -26.6), (-40.2, -43.7), (GX - 7., -43.7), (GX - 7., -35.4), (GX + 7., -35.4), (GX + 7., -43.7), (28.5, -43.7), (36., -31.), (43.4, -31.), (43.7, -19.7),
           (35., -18.7), (36.3, 20.2), (25.1, 20.5), (24.6, 52.1), (17., 52.4), (17., 38.6), (-7.2, 38.6), (-8., 36.), (-8., 29.4), (-12.2, 24.4), (-18.2, 27.2), (-18.2, 47.2)]
    for i, w in sides(low):
        quad(S3, -w/2, w/2, -3., 0)
        if i in (4, 6): quad(S1, -w/2, w/2, 0, LOW); slab(S2, 0, 0, LOW - .5, w, .55, .05)
        elif i == 5:                                                                 # the glass hall behind the gate
            quad(S3, -w/2, w/2, 0, 1.4); quad(SEA[0], -w/2, w/2, 1.4, LOW - .5); bars(FR, -w/2, w/2, 1.4, LOW - .5, -.05, 8, 2, .1); slab(CON, 0, 0, LOW - .5, w, .6, .5)
        elif i == 8: quad(S1, -w/2, w/2, 0, LOW)
        else: arched(w, .45, LOW)
    lid(ROOF, low, LOW - .05)
    # the yard behind, with its wall and way out to the street
    yard = [(-18.2, 27.2), (-12.2, 24.4), (-8., 29.4), (-8., 36.), (-7.2, 38.6), (17., 38.6), (17., 52.4), (4.6, 52.8), (-12.8, 53.5), (-18.2, 47.2)]; lid(YARD, yard, .06)
    for a, b in (((17., 52.2), (10.4, 52.5)), ((-3., 53.), (-12.8, 53.3)), ((-12.8, 53.3), (-18.2, 47.))):
        with edge(a, b): w = dist(a, b); box(S2, 0, .15, -3., w, .3, 5.4); box(S3, 0, .15, 2.4, w + .1, .42, .14)
    # halls on the roof
    block(rect(26.4, 35.6, -3., 19.8), LOW - .1, 9.6); block(rect(17.4, 24.2, 21., 51.6), LOW - .1, 9.2); block([(-18.9, 31.), (-18.9, 45.), (-30.8, 31.)], LOW - .1, 8.8)
    block(rect(9.4, 25., -3.6, 20.4), LOW - .1, 7.4, CON3, False)
    for i in range(3):                                                               # its glass roof on dark beams
        for j in range(4): x, y = 11.6 + 5.6*i, -.6 + 6*j; m.face(SEA[(i + j) % 3], (x - 2.1, y - 2.6, 7.42), (x + 2.1, y - 2.6, 7.42), (x + 2.1, y + 2.6, 7.42), (x - 2.1, y + 2.6, 7.42))
    # the big dome and its small ones in front; a gate to each side
    x, y = A; r = BIG
    with frame(x, y): turned(CON3, [(LOW - .1, r - .5), (12.6, r - .5)], 48, cap=False)
    ringbeam(x, y, 14.2, r); dome(x, y, 14.2, r, 14.3, 12, 8)
    for p in ((-44.1, 9.5), (-31.2, -11.8), (-18.6, -10.4), (-7.4, -2.6)): small(*p, 6.1, 9.6, 5.4)
    for p, t, h in (((-42.6, -5.2), -pi/4, 20.5), ((-8.6, 13.6), pi/2, 22.)):
        with frame(*p, t): gate(top=h)
    # the second big one by the avenue, the one behind, and the round house at the corner
    x, y = B; hall(x, y, BIG, 9.6); dome(x, y, 9.6, BIG, 12.9, 12, 8)
    x, y = D; small(x, y, 9.9, 10.4, 9.6, 9)
    corner()
    # the gate to the avenue with its steps
    with frame(GX, -40.9): gate(True)
    for j in range(8): box(STEP if j % 2 else STEP2, GX, -43.5 + .33*j + .17, -3., 5.4, .34, 3 + 1.4*(j + 1)/8, 'u')
    flat(STEP, GX - 2.7, GX + 2.7, -40.9, -35.4, 1.4)
    for a, b in ((GX - 7., GX - 2.7), (GX + 2.7, GX + 7.)): flat(STEP2, a, b, -39.4, -35.4, 1.38); flat(STEP2, a, b, -43.7, -39.4, .12); quad(S2, a, b, .1, 1.38, -39.4); quad(S3, a, b, -3., .12, -43.7)

def small(x, y, r, z, h, rows=6):
    """A small dome on a drum of dark glass between concrete posts."""
    with frame(x, y):
        turned(CON3, [(LOW - .1, r - .75), (LOW + .25, r - .75), (LOW + .26, r - .9)], 24, cap=False); ring_(lambda i, j: SEA[i % 3], r - .9, LOW + .2, r - .9, z - .5, 24)
        for i in range(16):
            with frame(0, 0, tau*i/16):
                with frame(0, -r + .92): slab(CON2, 0, 0, LOW, .22, z - LOW - .3, .3)
        turned(CON, [(z - .75, r - .9), (z - .55, r + .28), (z, r + .34), (z + .02, r - .3)], 32, cap=False)
    dome(x, y, z, r, h, rows, 4)

def hall(x, y, r, z):
    """The drum of the dome by the avenue: twenty flat arches of glass under a wide concrete ring."""
    with frame(x, y):
        for i in range(20):
            with frame(0, 0, tau*i/20):
                q = r - .8; w = 2*q*tan(pi/20)
                with frame(0, -q): arch = bow(-w/2 + .5, w/2 - .5, LOW + 1., 1., 8, .1); archwall(CON3, -w/2, w/2, LOW - .1, z - 1.9, arch, LOW + .1, .4, CON2, SEA[i % 3]); archbars(FR, arch, LOW + .1, .35, 3, 1, .07)
    ringbeam(x, y, z, r)

def corner():
    x, y = C; r = 11.; n = 16; z = 8.6
    with frame(x, y):
        for i in range(n):
            t = tau*(i + .5)/n; q = r*cos(pi/n)
            with frame(0, 0, t):
                with frame(0, -q):
                    w = 2*r*sin(pi/n); quad(S3, -w/2, w/2, -3., .6, 0)
                    if i in (0, 13):                                                 # the doors to the avenue
                        arch = bow(-1.5, 1.5, 2.5, .8, 10, .1); archwall(S1, -w/2, w/2, .6, z, arch, .6, .5, S2, SEA[1]); archbars(FR, arch, .6, .45, 4, 2, .08); archivolt(S2, arch, .6, .4, 0, .15)
                        for s in (-1, 1): slab(S2, s*.75, 0, 4.7, 1., 1.3, .06); quad(SEA[0], s*.75 - .4, s*.75 + .4, 4.8, 5.9, -.07)
                    elif i in (2, 11, 15, 5): hole(S1, -w/2, w/2, .6, z, -.6, .6, 3.6, 5., .3, S2, SEA[2])
                    else: quad(S1, -w/2, w/2, .6, z)
                    for a, h, d in ((.6, .14, .1), (3.1, .1, .05), (6.4, .12, .07), (z - .4, .4, .22)): slab(S2, 0, 0, a, w + d*.3, h, d)
        lid(ROOF, [((r - .1)*cos(tau*i/n), (r - .1)*sin(tau*i/n)) for i in range(n)], z - .05)
    dome(x, y, z, 10.5, 6.6, 9, 6)
