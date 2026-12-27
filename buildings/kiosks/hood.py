"""The old press kiosk under a green hood, two sisters: the tent with yellow letters (beside Narimanov park, 2025) and the barrel hood with white letters and the names of the papers (No. 68, 2011).

Photos and sizes: README.md."""
from parts import *

GREEN, ROOF, FRAME, INNER = '1d4f36', '58806f', 'f2ede5', '173f33'
G = 'KioskGoods'


def window(p, x0, x1, z0, z1, frame, cols=3, transom=.0, deep=.95, tall=.0, white='e9e7df'):
    """The selling side: a frame with panes, the middle one below open, shelves with goods close behind it, a lit room."""
    M, I, r = 'KioskMetal', 'KioskInside', p.r; w = .045; p.frame(M, x0, z0, x1, z1, -.012, .07, w, frame); L = (x1 - x0)/cols; zm = z0 + (z1 - transom - z0)*.46; X = [x0 + i*L for i in range(cols + 1)]
    for x in X[1:-1]: p.box(M, (x - .02, -.008, z0 + .03), (x + .02, .056, z1 - .03), frame)
    rows = [z0 + w, zm, z1 - transom if transom else None, z1 - w]; rows = [q for q in rows if q]
    for z in rows[1:-1]: p.box(M, (x0 + .03, -.006, z - .02), (x1 - .03, .052, z + .02), frame)
    for i in range(cols):
        for j in range(len(rows) - 1):
            if i == cols//2 and j == 0: continue      # the hatch
            a, b = X[i] + (w if i == 0 else .021), X[i + 1] - (w if i == cols - 1 else .021); p.pane(a, rows[j] + (.021 if j else 0), b, rows[j + 1] - (.021 if j < len(rows) - 2 else 0), .022)
    p.box(I, (x0 - .02, deep, z0 - .10), (x1 + .02, deep + .05, z1 + .05), white); p.box(I, (x0 - .02, .05, z1 - .02), (x1 + .02, deep + .02, z1 + .05), white); p.box(I, (x0 - .02, .05, z0 - .10), (x1 + .02, deep + .02, z0 - .03), white)
    for x in (x0 - .03, x1 - .01): p.box(I, (x, .055, z0 - .10), (x + .04, deep + .02, z1 + .04), white)
    p.box('KioskLamp', (x0 + .25, .45, z1 - .035), (x1 - .25, .52, z1 - .01), 'ffffff')
    n = int((z1 - z0)/.19); c = cols//2
    for i in range(cols):
        if i == c: continue
        a, b = X[i] + .05, X[i + 1] - .045; p.box(I, (a, .27, z0 - .02), (b, .29, z1 - .03), white)
        for j in range(n): z = z0 + .02 + j*(z1 - z0 - .06)/n; p.box(I, (a - .004, .062, z - .010), (b + .004, .28, z), 'f2f1ec'); p.shelf_row(a + .01, b - .01, .085, .25, z, .165, (('boxes', 'packs'), ('packs',), ('boxes', 'tins'), ('books', 'boxes'), ('packs', 'boxes'))[(i + j) % 5])
    for j in range(n): z = z0 + .04 + j*.21; p.box(I, (X[c] - .3, deep - .20, z - .012), (X[c + 1] + .3, deep + .01, z), 'f2f1ec'); p.shelf_row(X[c] - .28, X[c + 1] + .28, deep - .18, deep - .02, z, .19, ('boxes', 'packs', 'drinks', 'boxes') if j < n - 1 else ('tins',))
    for k in range(9):      # packets hanging inside the top pane of the middle and over the hatch
        x = X[c] + .05 + (k % 5)*(L - .1)/4; z = zm + .20 + .17*(k//5); p.bag(G, x, .075, z - .15, .075, .13, art.pick('bags', r), .02, r.uniform(-9, 9))
    return X, zm


def counter(p, x0, x1, z, out, tint, crowd=1.):
    """The shelf before the window with everything that is wanted quickly."""
    r = p.r; p.box('KioskMetal', (x0, -out, z - .03), (x1, .02, z), tint)
    for x in (x0 + .12, (x0 + x1)/2, x1 - .12): p.prism('KioskMetal', [(-out + .06, z - .028), (-.004, z - .30), (.004, z - .26), (-out + .11, z - .028)], x - .012, x + .012, 'x', tint)
    x = x0 + .03
    while x < x1 - .14:
        w = r.uniform(.08, .19); k = r.random(); y = -out + .03 + r.uniform(0, .03)
        if k < .42: p.pack(x, x + w, y, y + r.uniform(.09, .16), z, r.uniform(.05, .13), art.pick('boxes', r), G)
        elif k < .62:      # open box of lighters, gum, pens
            p.box(G, (x, y, z), (x + w, y + .11, z + .045), ('c8a060', '1c4f9e', 'c8281c')[int(r.integers(3))])
            for i in range(int(w/.026)): p.box(G, (x + .006 + i*.026, y + .02 + .03*(i % 2), z + .04), (x + .022 + i*.026, y + .034 + .03*(i % 2), z + .085), ('d23b2a', 'f0b91e', '2f6db3', '3f9a52', 'e887ac', 'f4f4f0')[(i*5 + 1) % 6])
        elif k < .82: [p.bag(G, x + w/2 + r.uniform(-.02, .02), y + .03 + i*.05, z, .12, .16, art.pick('bags', r), .05, r.uniform(-14, 14), r.uniform(4, 16)) for i in range(2)]
        else: [p.ballon(x + r.uniform(.01, w), y + r.uniform(.02, .12), z + .022 + .02*(i > 5), .024, ('b06a2a', 'c98a3a', 'a85a22')[i % 3], n=6, m=4, squash=.8) for i in range(9)]
        x += w + r.uniform(.005, .03)/crowd


def sweets_bench(p, x0, x1, y0, y1, h):
    """A low green board on white legs with boxes of sweets, one of them tipped up to show what is in it."""
    r = p.r; M = 'KioskMetal'; p.box(M, (x0, y0, h - .025), (x1, y1, h), '2f6b45')
    for x in (x0 + .08, x1 - .08):
        for y in (y0 + .05, y1 - .05): p.rod(M, [(x + (.02 if x > 0 else -.02), y, -.03), (x, y, h - .02)], .014, 5, 'e9e6de')
    n = 4; w = (x1 - x0 - .06)/n
    for i in range(n):
        a = x0 + .03 + i*w; b = a + w - .02; c = ('2f7fd0', 'd8a020', '8f1a2a', 'c8501c')[i]; tip = i == 1
        with p.at(x=38 if tip else r.uniform(0, 4), at=((a + b)/2, (y0 + y1)/2 + (.10 if tip else 0), h + (.12 if tip else .003))):
            W, D_, H = (b - a)/2, .15, .085
            for q in ((-W, -D_, W, -D_ + .008), (-W, D_ - .008, W, D_), (-W, -D_ + .006, -W + .008, D_ - .006), (W - .008, -D_ + .006, W, D_ - .006)): p.box(G, (q[0], q[1], 0), (q[2], q[3], H), c)
            p.box(G, (-W + .004, -D_ + .004, .002), (W - .004, D_ - .004, .03), 'b08a5a'); u = art.pick('bags', r)
            for k in range(58):
                X, Y = r.uniform(-W + .035, W - .035), r.uniform(-D_ + .03, D_ - .03); s = lin(('e8c02a', 'f4f0e2', '1c1c1c', 'd23b2a', 'f0b91e', '3f9a52')[(k + i*2) % 6]) if not tip else lin(('f0c81e', 'f4f0e2', '1c1c1c')[k % 3])
                z = H - .025 + r.uniform(0, .03) + (.0 if tip else .06*max(0, 1 - (X/W)**2 - (Y/D_)**2)); t_ = r.uniform(0, pi); e = np.array([cos(t_), sin(t_)*.8, r.uniform(-.25, .25)])*.034; p.leaf(G, np.array([X, Y, z]) - e, np.array([X, Y, z]) + e, .042, .026, s, side=(.2, .3, 1.), at=.5)


def wave(p, mat, u, v, front, behind, h, tint):
    """One wave of a hanging edge from u to v, h deep: a thin closed body whose top is hidden in the edge above."""
    W = [u] + [u*(1 - b) + v*b - np.array([0, 0, h*q]) for b, q in ((0, .12), (.12, .60), (.35, 1), (.65, 1), (.88, .60), (1, .12))] + [v]; A, B = [front(q) for q in W], [behind(q) for q in W]; p.poly(mat, A, None, tint); p.poly(mat, B[::-1], None, INNER)
    for i in range(8): j = (i + 1) % 8; p.poly(mat, [B[i], B[j], A[j], A[i]], None, tint)


def tent(p, cy, words, n=12, R=1.70, z0=2.17, z1=2.50, zt=3.02):
    """Green tent of twelve fields over a hanging band with a wavy edge. words: field -> picture."""
    k = 1/cos(pi/n); a = [-pi/2 - pi/n + i*tau/n for i in range(n)]; q = lambda r, i, z: np.array([r*k*cos(a[i % n]), cy + r*k*sin(a[i % n]), z]); top = np.array([0, cy, zt]); inn = lambda v: np.array([v[0]*.992, cy + (v[1] - cy)*.992, v[2] - .008]); C = 'KioskCloth'
    for i in range(n):
        E, F = (q(R - .05, i, z1), q(R - .05, i + 1, z1)), (q(R, i, z0), q(R, i + 1, z0)); m = [(E[j]*.5 + top*.5) - [0, 0, .035] for j in (0, 1)]; c = lin(ROOF)*p.r.uniform(.88, 1.1); d = lin(INNER)
        rw = words.get(('roof', i)); u = art.spot(rw) if rw else None; mat = 'KioskPrint' if rw else C; t = np.ones(3) if rw else c
        p.poly(mat, [E[0], E[1], m[1], m[0]], [(u[0], u[1]), (u[2], u[1]), (u[2] - (u[2] - u[0])*.25, u[3]), (u[0] + (u[2] - u[0])*.25, u[3])] if rw else None, t); p.poly(C, [m[0], m[1], top], None, c); I = [inn(v) for v in (E[0], E[1], m[1], m[0])]; It = top - [0, 0, .010]; p.poly(C, I[::-1], None, d); p.poly(C, [I[2], I[3], It], None, d)
        w = words.get(i); u = art.spot(w) if w else None
        p.poly('KioskSign' if w else C, [F[0], F[1], E[1], E[0]], [(u[0], u[1]), (u[2], u[1]), (u[2], u[3]), (u[0], u[3])] if w else None, 'ffffff' if w else '1f5548'); J = [np.array([v[0]*.992, cy + (v[1] - cy)*.992, v[2]]) for v in F]; p.poly(C, [J[1], J[0], I[0], I[1]], None, d)
        p.poly(C, [J[0], J[1], F[1], F[0]], None, d); s = 5; lay = lambda v, k_: np.array([v[0]*k_, cy + (v[1] - cy)*k_, v[2]]); P = [F[0]*(1 - t_) + F[1]*t_ + [0, 0, .012] for t_ in np.linspace(0, 1, s + 1)]
        for g in range(s): wave(p, C, P[g], P[g + 1], lambda v: lay(v, .9975), lambda v: lay(v, .9945), .107, '1c4d41')
        p.rod('KioskMetal', [E[0]*.999 - [0, 0, .012], m[0] - [0, 0, .012], top - [0, 0, .02]], .012, 4, '8f9a94')
        p.rod('KioskMetal', [inn(E[0]) - [0, 0, .02], inn(E[1]) - [0, 0, .02]], .012, 4, '8f9a94')
    with p.at(at=(0, cy, zt)): p.lathe('KioskMetal', [(0, -.04), (.07, -.035), (.03, .02), (.035, .05), (0, .09)], 8, ROOF)
    return lambda i, r_, z: q(r_, i, z)


def body(p, W, D, z1, tint, foot='6a6a66'):
    """Walls of sheet with ribs, a concrete foot, a flat roof; the front stays open for the window."""
    M = 'KioskMetal'; p.box('KioskStone', (-W - .06, -.05, -.10), (W + .06, D + .05, .10), foot, bevel=.012, skip='z'); p.box(M, (-W, D - .04, .08), (W, D, z1), tint); p.box(M, (-W - .008, -.002, z1 - .05), (W + .008, D + .005, z1 + .02), tint)
    for s in (-1, 1): x0, x1 = sorted((s*(W - .004), s*(W - .04))); p.box(M, (x0, .04, .08), (x1, D - .02, z1 - .01), tint)
    for x in np.linspace(-W + .02, W - .02, 7): p.box(M, (x - .015, D - .01, .12), (x + .015, D + .014, z1 - .06), tint)
    for s in (-1, 1):
        for y in np.linspace(.10, D - .06, 5): x0, x1 = sorted((s*(W - .01), s*(W + .014))); p.box(M, (x0, y - .015, .12), (x1, y + .015, z1 - .06), tint)


def green(name, shut=False, seed=1):
    """The tent with yellow letters."""
    W, D, X0 = 1.22, 2.0, .82; p = Kiosk(name, 'Old press kiosk under a green tent with yellow letters' + (', shutters down' if shut else ', open, sweets in front'), limit=25000, seed=seed); p.glass = []; art.layout('hood'); M = 'KioskMetal'; r = p.r; body(p, W, D, 2.34, GREEN)
    for s in (-1, 1): x0, x1 = sorted((s*(X0 + .01), s*W)); x0, x1 = max(x0, -W + .009), min(x1, W - .009); p.box(M, (x0, .003, .085), (x1, .06, 2.33), GREEN); p.box(M, (sorted((s*X0, s*(X0 + .06)))[0], -.022, .10), (sorted((s*X0, s*(X0 + .06)))[1], .05, 2.33), FRAME)
    p.box(M, (-X0 - .02, 0, .08), (X0 + .02, .06, .98), GREEN); p.box(M, (-X0 - .01, .0, 2.26), (X0 + .01, .06, 2.33), GREEN)
    f = tent(p, D/2, {11: 'facet1', 0: 'facet2', 1: 'facet3', 10: 'facet0', 2: 'facet4', ('roof', 11): 'roof'})
    if shut:
        p.frame(M, -X0, .97, X0, 2.27, -.012, .06, .045, FRAME)
        for i in range(3): a = -X0 + .045 + i*(2*X0 - .09)/3; b = a + (2*X0 - .09)/3; p.box('KioskPrint', (a + .004, .004, 1.01), (b - .004, .05, 2.235), 'ffffff', faces={'y': (art.spot('roller'), None, None)}); i and p.box(M, (a - .02, -.010, 1.0), (a + .02, .04, 2.24), FRAME); p.box(M, (a + .16, -.012, 1.03), (b - .16, .01, 1.06), 'b9bab4')
        p.box('KioskMetal', (-X0, -.10, .945), (X0, .01, .97), 'cfcac0')
    else:
        window(p, -X0, X0, .97, 2.27, FRAME, 3, .30); counter(p, -X0 - .28, X0 + .02, .97, .30, 'e9e6de'); sweets_bench(p, -.98, .92, -.62, -.18, .36)
        for x, z in ((X0 - .05, 1.33), (-X0 - .13, .74)): p.box('KioskPrint', (x - .10, -.035 if x > 0 else -.312, z), (x + .12, -.028 if x > 0 else -.304, z + .30), 'ffffff', faces={'y': (art.spot('prices'), None, None)})
        for i in range(9): x = -.70 + i*.165 + r.uniform(-.02, .02); z = r.choice([.50, .68]); p.box(G, (x - .038, -.010, z), (x + .038, .01, z + .115), 'ffffff', faces={'y': (art.pick('packs', r), None, None)})      # empty packets glued to the wall
        for s in (-1, 1):
            for k in range(2):
                for j in range(5): p.bag(G, s*(X0 + .13 + k*.13), -.04, 1.98 - j*.165, .11, .155, art.pick('bags', r), .035, r.uniform(-8, 8))
                p.box(M, (s*(X0 + .13 + k*.13) - .01, -.03, 1.30), (s*(X0 + .13 + k*.13) + .01, -.024, 2.15), 'dcdad2')
    pts = [f(i, 1.60, 2.10) for i in (10, 11, 12, 13, 14)]; L = []      # bulbs under the edge
    for a, b in zip(pts[:-1], pts[1:]): L += [a*(1 - t) + b*t - np.array([0, 0, .03*sin(pi*t)]) for t in (0, .22, .5, .78)]
    p.bulbs([tuple(v) for v in L + [pts[-1]]], .034); back(p, W, D); return p


def back(p, W, D):
    """Door and vent behind, air conditioner at the side, cable from the roof."""
    M = 'KioskMetal'
    with p.at(z=180, at=(0, D, 0)): p.box(M, (-.95, -.030, .14), (-.20, .01, 2.12), '2a5a42'); p.frame(M, -.98, .11, -.17, 2.15, -.040, .05, .045, '173f2c'); p.box(M, (-.32, -.07, 1.02), (-.29, -.02, 1.16), 'b9bab4'); p.box('KioskPrint', (.15, -.03, 1.75), (.62, .01, 2.02), 'c9cbc6', faces={'y': (art.spot('vent'), None, 'ffffff')}); p.box(M, (.72, -.11, 1.20), (1.0, .01, 1.62), 'b7b8b2', bevel=.01); p.rod(M, [(.86, -.05, 1.60), (.86, -.05, 2.28), (.80, .06, 2.40)], .012, 5, '1a1a1a'); p.rod(M, [(.80, -.05, 1.22), (.80, -.05, -.04)], .010, 5, '1a1a1a')
    with p.at(z=90, at=(W, 0, 0)):
        x = D*.55; p.box(M, (x, -.30, 1.45), (x + .74, -.02, 1.98), 'dcdcd4', bevel=.012, faces={'y': (art.spot('vent'), 'KioskPrint', 'ffffff')}); [p.prism(M, [(-.01, 1.22), (.01, 1.22), (.01, 1.42), (-.29, 1.42)], x + q - .012, x + q + .012, 'x', '8a8c88') for q in (.12, .62)]; p.rod(M, [(x + .1, -.10, 1.46), (x + .1, -.06, 1.0), (x + .1, .01, .94)], .012, 5, 'd8d6ce')


def barrel(name, seed=1):
    """No. 68: a round hood with white letters, names of the papers on the board below."""
    W, D, Z = 1.45, 1.7, 2.50; p = Kiosk(name, 'Old press kiosk under a round hood with white letters, the names of the papers on the board below', limit=25000, seed=seed); p.glass = []; art.layout('hood'); M = 'KioskMetal'; r = p.r; body(p, W, D, Z, '8a8c86', '7a756c'); DARK = '4a4f4b'
    for s in (-1, 1): x0, x1 = sorted((s*(W - .10), s*(W + .006))); p.box(M, (x0, -.01, .085), (x1, .06, Z + .03), DARK)
    p.box(M, (-W + .08, 0, .10), (W - .08, .06, 1.02), DARK); p.box(M, (-W + .08, .0, 2.24), (W - .08, .06, Z - .01), DARK); p.box('KioskPrint', (-W - .03, -.030, .13), (W + .02, .02, .98), 'e6e4dc', faces={'y': (art.spot('names'), None, 'ffffff')})
    window(p, -W + .10, W - .10, 1.02, 2.25, DARK, 3, 0, .85); p.box(M, (-W - .32, -.34, .995), (W - .05, .02, 1.02), 'c9c7bf')
    for x in (-W - .2, -.4, W - .3): p.prism(M, [(-.28, .997), (-.024, .78), (-.02, .82), (-.23, .997)], x - .012, x + .012, 'x', 'c9c7bf') if x > -W else None
    for i in range(7): x = -W - .12 + i*.36; p.box(G, (x, -.31 + r.uniform(0, .02), 1.018 + .004*(i % 2)), (x + .33, -.03, 1.028 + .004*(i % 2) + r.uniform(0, .01)), 'dcd7ca', faces={'Z': (art.cell('news', i % 8), None, 'ffffff')})
    # hood: a quarter of an ellipse, ends and front alike
    O, zt, zb, V = 1.02, 2.94, 2.30, .55; C = 'KioskCloth'; X1 = W + V; th = np.linspace(0, pi/2, 9)
    def ring(a, k=1.): s, c = sin(a)*k, cos(a); x, y, z = W - .15 + (V + .15)*s, .10 - (O + .10)*s, zb + (zt - zb)*c; b = lambda k_: .10 + (y - .10)*k_; return [np.array(q) for q in ((-x, .10, z), (-x, b(.55), z), (-x*.985, b(.88), z), (-x*.93, y, z), (x*.93, y, z), (x*.985, b(.88), z), (x, b(.55), z), (x, .10, z))]
    Q = [ring(a) for a in th]; I = [[v*[.994, .994, 1] - [0, 0, .008] for v in q] for q in Q]; u = art.spot('barrel'); g = art.spot('green'); fit = lambda x: u[0] + (u[2] - u[0])*(x/X1/2*1.02 + .5)
    run = np.r_[0, np.cumsum([np.linalg.norm(Q[i + 1][3] - Q[i][3]) for i in range(8)])]; run = 1 - run/run[-1]; vv = lambda i: u[1] + (u[3] - u[1])*run[i]
    for i in range(8):
        for j in range(7):
            P = [Q[i + 1][j], Q[i + 1][j + 1], Q[i][j + 1], Q[i][j]]
            if np.linalg.norm(P[3] - P[2]) < 1e-6: P = P[:3]
            mid = j == 3; uv = [(fit(q[0]), vv(i + 1 if k < 2 else i)) for k, q in enumerate(P)] if mid else [(g[0], g[1]), (g[2], g[1]), (g[2], g[3]), (g[0], g[3])][:len(P)]; R_ = [I[i + 1][j + 1], I[i + 1][j], I[i][j], I[i][j + 1]][:4]
            for f in ((0, 1, 2), (0, 2, 3))[:len(P) - 2]: p.poly('KioskSign' if mid else 'KioskPrint', [P[k] for k in f], [uv[k] for k in f]); p.poly(C, [R_[k] for k in f], None, INNER)
    B, J = Q[-1], I[-1]; p.prism('KioskPrint', [(-X1 - .006, zb - .02), (X1 + .006, zb - .02)] + [(q[7][0] + .006, q[7][2] + .006) for q in Q[::-1]] + [(q[0][0] - .006, q[0][2] + .006) for q in Q], .085, .125, 'y', '9fb8ac')      # the plate at the wall that closes the hood; below: the hanging edge with its waves
    for j in range(7):
        a, b = B[j], B[j + 1]; p.poly(C, [J[j], J[j + 1], b, a], None, INNER); L = np.linalg.norm(b - a); n = max(1, int(round(L/.19)))
        for g_ in range(n): wave(p, C, a + (b - a)*g_/n + [0, 0, .012], a + (b - a)*(g_ + 1)/n + [0, 0, .012], lambda v: v*[.9985, .9985, 1], lambda v: v*[.9958, .9958, 1], .165, '3f6a58' if g_ % 2 else '7d9c8d')
    for v, w in zip(B[:-1], B[1:]): p.rod(M, [v*[.990, .990, 1] - [0, 0, .02], w*[.990, .990, 1] - [0, 0, .02]], .013, 5, 'dfe0da')
    for s in (-1, 1): p.rod(M, [(s*(W - .05), .03, 1.95), (s*(X1 - .06), -O + .14, zb - .02)], .012, 5, 'b9bab4'); p.box(M, (s*(W + .05) - .10, .05, zb - .05), (s*(W + .05) + .10, .12, zb + .02), DARK)
    n = 12
    for i in range(n): x = -W - .25 + i*(2*W + .5)/(n - 1); p.ballon(x, -O - .045, 2.215, .060, 'ffffff', 'KioskLamp', 10, 6); p.box(M, (x - .015, -O - .05, 2.262), (x + .015, -O + .02, 2.30), 'e9e6de')
    for j, z in enumerate((1.10, 1.35)): p.box(G, (-.20 + j*.30, .015, 1.07), (-.05 + j*.30, .03, 1.27), 'ffffff', faces={'y': (art.cell('covers', 3 + j), None, None)})
    with p.at(z=100, at=(W + .02, .02, 0)): p.box(M, (-.713, -.02, .147), (-.007, .02, 2.193), DARK); p.frame(M, -.72, .14, 0, 2.20, -.028, .05, .04, '3a3f3b')      # the door at the side, folded forward
    back(p, W, D); return p


def far():
    W, D = 1.22, 2.0; p = Kiosk('KioskHoodFar', 'Plain shape of the old press kiosk for far away', limit=1500); p.glass = []; art.layout('hood'); M = 'KioskMetal'; p.box(M, (-W, 0, -.10), (W, D, 2.30), GREEN, skip='z'); n = 12; k = 1/cos(pi/n); a = [-pi/2 - pi/n + i*tau/n for i in range(n)]; q = lambda r, i, z: (r*k*cos(a[i % n]), D/2 + r*k*sin(a[i % n]), z); C = 'KioskCloth'; w = {11: 'facet1', 0: 'facet2', 1: 'facet3', 10: 'facet0', 2: 'facet4'}
    for i in range(n): p.poly(C, [q(1.65, i, 2.5), q(1.65, i + 1, 2.5), (0, D/2, 3.02)], None, ROOF); u = art.spot(w[i]) if i in w else None; p.poly('KioskSign' if u else C, [q(1.7, i, 2.10), q(1.7, i + 1, 2.10), q(1.65, i + 1, 2.5), q(1.65, i, 2.5)], [(u[0], u[1]), (u[2], u[1]), (u[2], u[3]), (u[0], u[3])] if u else None, 'ffffff' if u else '1f5548'); p.poly(C, [q(1.7, i + 1, 2.10), q(1.7, i, 2.10), (0, D/2, 2.10)], None, INNER)
    p.frame(M, -.82, .97, .82, 2.2, -.02, .05, .05, FRAME); y, h = art.CELLS['row'][1], art.CELLS['row'][3]
    for j in range(5): z = 1.02 + j*.226; p.box('KioskGoodsInside', (-.78, -.012, z), (.78, .03, z + .21), 'ffffff', faces={'y': ((j*.17, y/art.N, j*.17 + .24, (y + h)/art.N), None, None)})
    p.box(M, (-1.1, -.30, .94), (.84, .02, .97), 'e9e6de'); p.box(G, (-.98, -.62, .06), (.92, -.18, .46), 'b8862a', faces={'Z': ((.1, y/art.N, .4, (y + h)/art.N), None, 'ffffff')}); return p


def make(): return [green('KioskHood', seed=41), barrel('KioskHoodBarrel', seed=42), green('KioskHoodShut', True, seed=43), far()]


HULL = [((-1.50, -.65, -.1), (1.50, 2.05, 2.45))]
