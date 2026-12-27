"""Office tower of blue glass at the crossing of Inshaatchilar avenue: a wide face of blue panes, many of them pushed open, between two strips of light stone with a dark groove, a row of eight windows under a slanting white roof edge, a foot of brown stone with shops and wide steps, two lower wings at the rear.
x along the front to the square (to the east), y to the back (north), z up from the pavement. Parts from kit/highflats.py and kit/stately.py."""
import numpy as np
import mason, bodies as b, stately as t, highflats as h
from faced import Side, lin

XW, XE, YF, YM, YB = -16.2, 16.2, -8.85, 3.2, 8.9                    # west, east, front, rear of the middle part, rear of the wings; way 211266568
LW, RW, OUT = -7.1, 7.1, .7                                           # inner sides of the wings, how far they stand out at the sides
FOOT, BASE, HIGH, N = -3.3, 9.0, 3.12, 14
EAVE = BASE + N*HIGH; Z = BASE + np.arange(N)*HIGH; LOW = BASE + 12*HIGH + 1.0; TOP = EAVE + 2.1
STONE, GROOVE, EDGE = 1.9, 1.15, .4                                   # strips of the front, from the corner to the glass
t.STONE = lin('d3cdc2')*.80; t.FRAME = np.array([.055, .085, .110]); S = t.STONE; WHITE, BROWN, DARK, BLACK, ORANGE, STEEL = lin('e2ded4')*.86, np.array([.235, .155, .120]), np.array([.060, .055, .052]), np.array([.03, .03, .032]), np.array([.62, .115, .030]), np.array([.34, .35, .36])
BLUE, SKY = np.array([.016, .105, .215]), np.array([.17, .33, .43])


def slabs(s, a, c, z0, z1, tone=None, o=.03, w=1.5, high=.78):
    """Plates of stone with thin joints before a plain wall."""
    tone = S if tone is None else tone; n, m = max(1, round((z1 - z0)/high)), max(1, round((c - a)/w)); E, X = np.linspace(z0, z1, n + 1), np.linspace(a, c, m + 1)
    for i in range(n): s.box(X[:-1] + .006, X[1:] - .006, -.02, o, E[i] + .006, E[i + 1] - .006, 'HeroStone', tone*(1 + t.dice.normal(0, .018, m))[:, None])


def glass(s, a, c, zs, n, open_=0., o=0., rows=2, high=HIGH):
    """A wall of blue panes in a thin dark net; some of the upper ones pushed open at the foot."""
    x = np.linspace(a, c, n + 1); w = x[1] - x[0]; q = high/rows; z = np.array([f + k*q for f in zs for k in range(rows)])
    for k, f in enumerate(z): d = t.dice.random(n); s.box(x[:-1], x[1:], o - .20, o - .08, f, f + q, 'Glazing', BLUE*(.72 + .55*d)[:, None])
    for f in z[::rows]:
        for j in range(n):
            if t.dice.random() < open_: g = f + q*(rows - 1); A, B = s.at(x[j] + .05, o), s.at(x[j + 1] - .05, o); r = q - .12; b.along([(*B, g + .05), (*A, g + .05)], [(-.04, r), (.36, .09), (.40, .11), (.0, r + .03)], 'Glazing', SKY*(.8 + .5*t.dice.random()))
    s.box(np.maximum(x - .03, a), np.minimum(x + .03, c), o - .16, o - .035, z[0], z[-1] + q, 'HeroPaint', t.FRAME); s.box(a, c, o - .15, o - .045, np.maximum(z - .03, z[0]), z + .03, 'HeroPaint', t.FRAME)


def tower():
    s = Side((XW, YF), (XE, YF)); L = s.L; e = STONE + GROOVE + EDGE; up = EAVE - HIGH
    for a, c in ((0., STONE), (L - STONE, L)): s.box(a, c, -.6, 0., FOOT, EAVE, 'HeroStone', S); slabs(s, a, c, BASE, EAVE)
    for a in (STONE, L - STONE - GROOVE): s.box(a, a + GROOVE, -.6, -.45, BASE, EAVE, 'HeroPaint', DARK); z = np.arange(BASE + .15, EAVE - .1, .30); s.box(a, a + GROOVE, -.46, -.36, z, z + .13, 'HeroPaint', DARK*1.9)
    for a in (STONE + GROOVE, L - e): s.box(a, a + EDGE, -.6, .06, BASE - .02, EAVE, 'HeroStone', WHITE)
    glass(s, e, L - e, Z[:-1], 24, .16); w = (L - 2*e)/8; x = e + (np.arange(8) + .5)*w; H = [(m, w - .75, up + .40, up + 2.45, None) for m in x]; t.wall(s, e, L - e, up, EAVE, H, o0=-.6, o1=.0, tone=WHITE); [(t.window(s, q, split=(2, 1), o=-.14, bar=.05), s.box(q[0] - .16, q[0] + .16, .0, .10, up + 1.35, up + 1.47, 'HeroPaint', STEEL)) for q in H]
    m = e + (L - 2*e)*(np.arange(5) + .72)/5.05
    for z in Z[:-1]: s.box(m - .17, m + .17, -.04, .30, z + .06, z + .38, 'HeroPaint', (.60, .60, .58)); s.box(e, L - e, -.03, .035, z - .025 if z > BASE else z, z + .03, 'HeroMetal', STEEL)
    # the slanting white edge of the roof, higher at the front
    P = [(-.6, 0.), (.02, 0.), (.95, 1.25), (.95, TOP - EAVE), (-.6, TOP - EAVE)]; a, c = s.at(-.25, 0.), s.at(L + .25, 0.); b.along([(*c, EAVE), (*a, EAVE)], P, 'HeroStone', WHITE)
    for sign in (1, -1): side(sign)
    q = Side((RW, YM), (LW, YM)); H = [(u, 1.7, z + .9, z + 2.4, None) for u in (1.8, 5.35, 8.85, 12.4) for z in Z]; t.wall(q, -.3, q.L + .3, FOOT, EAVE, H, o0=-.45); [t.window(q, k, split=(2, 1), o=-.16) for k in H]
    q = Side((XE, YM), (XW, YM)); t.wall(q, .46, q.L - .46, LOW, EAVE + .8, [(u, 1.7, EAVE - HIGH + .9, EAVE - HIGH + 2.4, None) for u in (3.2, q.L - 3.2)], o0=-.44, o1=-.004); [t.window(q, k, split=(2, 1), o=-.16) for k in [(u, 1.7, EAVE - HIGH + .9, EAVE - HIGH + 2.4, None) for u in (3.2, q.L - 3.2)]]
    b.box(XW + .4, XE - .4, YF + .55, YM - .4, EAVE - .15, EAVE + .1, 'HeroPaint', lin('8d8a84')*.6)
    for x0, x1, y0, y1, z in ((-11., -3., -5.5, 1., 3.0), (3., 9.5, -4.5, 1.5, 3.4)): b.box(x0, x1, y0, y1, EAVE + .05, EAVE + z, 'HeroPaint', lin('b9b7b0')*.7); b.box(x0 - .12, x1 + .12, y0 - .12, y1 + .12, EAVE + z, EAVE + z + .16, 'HeroMetal', STEEL)


def side(sign):
    """A side of the tower and its rear wing: blank stone, a thin line of glass, one window on each floor, then the wing with a corner of blue glass."""
    f = lambda a, c: Side(a, c) if sign > 0 else Side((-c[0], c[1]), (-a[0], a[1])); s = f((XE, YF), (XE, YM)); L = s.L; u = (lambda v: v) if sign > 0 else (lambda v: L - v)
    cut = lambda a, c: sorted((u(a), u(c)))
    H = [(u(9.7), 1.5, z + .75, z + 2.45, None) for z in Z]; a, c = cut(.6, 7.4); s.box(a, c, -.45, 0., FOOT, EAVE, 'HeroStone', S); slabs(s, *cut(.0, 7.4), BASE, EAVE); a, c = cut(7.4, 8.0); s.box(a, c, -.45, -.25, FOOT, EAVE, 'Glazing', BLUE*.6); z = np.arange(BASE + 1., EAVE - .2, HIGH/2); s.box(a, c, -.26, -.19, z, z + .05, 'HeroPaint', t.FRAME)
    a, c = cut(8.0, L); t.wall(s, a, c, FOOT, EAVE, H, o0=-.45); [(t.window(s, k, split=(2, 1), o=-.2), t.sill(s, k, .0)) for k in H]; a, c = cut(.58, L); s.box(a, c, -.42, -.004, EAVE + .001, EAVE + .8, 'HeroStone', WHITE); s.box(a, c, -.46, .06, EAVE + .8, EAVE + .92, 'HeroMetal', STEEL)
    # the wing
    x = XE + OUT; y = YM - 1.9; w = f((x, y), (x, YB)); M = w.L; v = (lambda k: k) if sign > 0 else (lambda k: M - k); a, c = sorted((v(.45), v(2.0))); w.box(a, c, -.45, 0., BASE, LOW, 'HeroStone', S); w.box(a, c, -.45, 0., FOOT, BASE, 'HeroStone', BROWN); slabs(w, *sorted((v(0.), v(2.0))), BASE, LOW, w=1.0)
    zs = BASE + np.arange(12)*HIGH; a, c = sorted((v(2.0), v(M - .02))); glass(w, a, c, zs, 5); w.box(a, c, -.45, -.02, FOOT, BASE, 'HeroStone', BROWN); w.box(*sorted((v(2.0), v(M))), -.44, .02, BASE + 12*HIGH, LOW, 'HeroStone', WHITE)
    q = f((XE - .3, y), (x, y)); q.box(*((0., q.L - .004) if sign > 0 else (.004, q.L)), -.45, 0., BASE, LOW, 'HeroStone', S); q.box(*((0., q.L - .004) if sign > 0 else (.004, q.L)), -.45, 0., FOOT, BASE, 'HeroStone', BROWN)
    r = f((x, YB), (sign*RW*sign if sign > 0 else RW, YB)); R = r.L; g = (lambda k: k) if sign > 0 else (lambda k: R - k); a, c = sorted((g(.02), g(3.2))); glass(r, a, c, zs, 3); r.box(*sorted((g(.456), g(3.2))), -.45, -.02, FOOT, BASE, 'HeroStone', BROWN); r.box(*sorted((g(.0), g(3.2))), -.44, .02, BASE + 12*HIGH, LOW + .004, 'HeroStone', WHITE)
    H = [(g(6.2), 1.7, z + .9, z + 2.4, None) for z in zs]; a, c = sorted((g(3.2), g(R))); t.wall(r, a, c, FOOT, LOW, H, o0=-.45); [t.window(r, k, split=(2, 1), o=-.16) for k in H]; k = f((RW, YB), (RW, YM)); a, c = sorted((.45, k.L) if sign > 0 else (0., k.L - .45)); k.box(a, c, -.45, 0., FOOT, LOW, 'HeroStone', S)
    a, c = sorted((sign*(RW + .3), sign*(x - .3))); b.box(a, c, YM - .1, YB - .3, LOW - .6, LOW - .4, 'HeroPaint', lin('8d8a84')*.6); a, c = sorted((sign*(XE - .1), sign*(x - .3))); b.box(a, c, y + .3, YM - .1, LOW - .604, LOW - .404, 'HeroPaint', lin('8d8a84')*.6)


def base():
    """The foot of brown stone: shops, an orange band, blue glass over it."""
    s = Side((XW - .35, YF - .55), (XE + .35, YF - .55)); L = s.L; B = np.linspace(1.1, L - 1.1, 8); H = [((p + q)/2, q - p - .5, .93, 3.4, None) for p, q in zip(B, B[1:])]; s.box(0, 1.1, -.95, 0., FOOT, BASE - 1.5, 'HeroStone', BROWN); s.box(L - 1.1, L, -.95, 0., FOOT, BASE - 1.5, 'HeroStone', BROWN)
    t.wall(s, 1.1, L - 1.1, FOOT, 3.6, H, o0=-.9, o1=-.05, tone=BROWN)
    for i, (m, w, f, u, _) in enumerate(H):
        s.box(m - w/2, m + w/2, -.40, -.34, f, u, 'Glass', (.045, .055, .060)); x = np.linspace(m - w/2, m + w/2, 4); s.box(np.maximum(x - .03, m - w/2), np.minimum(x + .03, m + w/2), -.36, -.28, f, u, 'HeroPaint', BLACK*2); s.box(m - w/2, m + w/2, -.36, -.285, [f, 2.75, u - .06], [f + .07, 2.82, u], 'HeroPaint', BLACK*2)
    s.box(1.1, L - 1.1, -.9, -.02, 3.6, 4.7, 'HeroPaint', ORANGE); glass(s, 1.1, L - 1.1, [4.7], 22, .1, o=-.05, high=2.8); s.box(0, L, -.95, .10, BASE - 1.5, BASE, 'HeroStone', BROWN); s.box(-.03, L + .03, -.96, .13, [BASE - 1.54, BASE - .8, BASE - .02], [BASE - 1.44, BASE - .75, BASE + .08], 'HeroStone', BROWN*1.15)
    for sign in (1, -1):
        a, c = ((XE + .35, YF - .55), (XE + .35, YM - 1.9)); q = Side(a, c) if sign > 0 else Side((-c[0], c[1]), (-a[0], a[1])); k, r = (.95, q.L) if sign > 0 else (0., q.L - .95); q.box(k, r, -.36, 0., FOOT, BASE - 1.5, 'HeroStone', BROWN); q.box(k, r, -.36, .10, BASE - 1.5, BASE - .004, 'HeroStone', BROWN)
    t.stairs(s.part(1.4, L - 1.4, 0.), 0, L - 2.8, 6, .15, .36, .0, tone=np.array([.24, .23, .22]))


def lay(): t.dice = np.random.default_rng(82); h.plain_panes(tuple(BLUE*k for k in (.8, .6, 1.1))); tower(); base()


def hull():
    mason.hull.clear(); mason.hull_box(XW, XE, YF, YM, FOOT, TOP); mason.hull_box(XW - .35, XE + .35, YF - .55, YM - 1.9, FOOT, BASE); mason.hull_box(RW, XE + OUT, YM - 1.9, YB, FOOT, LOW); mason.hull_box(-XE - OUT, LW, YM - 1.9, YB, FOOT, LOW)
