"""Shopping house with a round glass drum, Inshaatchilar avenue: a straight stone foot with shop windows, over it a drum of glass two and a half floors high with a stepped stone rim, a stone block with square windows on each side, a main entrance set back in the dark under the drum.
x along the avenue (to the north), y to the back, z up from the pavement. The middle of the drum is the zero of x and y. One model for the three pieces of the map."""
import numpy as np
from math import pi, cos, sin, tau
import mason, bodies as b, stately as t, highflats as h
from faced import Side, lin

FOOT, BASE, LOW, GLASS, RIM, ROOF = -3.3, 4.4, 3.5, 11.6, 13.6, 12.4      # foot of the ground, top of the stone foot, lower edge of the glass over the entrance, its upper edge, top of the rim, top of the blocks
R, N = 15.4, 84; FRONT = -14.4                                     # the drum and its number of panes round; the plane of the stone foot
L0, L1, R0, R1, B0, B1 = -21.6, -11.7, 16.4, 21.8, 7.9, 28.2       # the left block, the right block, the bar behind them
BAR = (-26.8, 26.6); CROSS = (R*R - FRONT*FRONT)**.5
S = lin('cdb092')*.80; FRAME = np.array([.040, .045, .050]); SHOP = (.030, .040, .046); ROWS = (LOW, 5.8, 6.5, 8.7, 9.4, GLASS)
SHOPS = [(-20.0, 1.9), (-16.5, 3.4), (-13.0, 1.9), (-8.7, 3.6), (8.3, 2.9), (11.9, 1.6), (14.9, 1.6)]; OPEN = (19.2, 2.6)      # shop windows: middle and width; the dark opening at the north end


def slabs(s, a, c, z0, z1, holes=(), tone=S):
    """Thin stone slabs in courses with fine joints."""
    t.courses(s, a, c, z0, z1, h=.72, o=.022, gap=.012, holes=[(m, w + .012, f, e, None) for m, w, f, e, _ in holes if a < m < c], tone=tone)


def square(s, q, n=1):
    """A square window without a frame of stone: glass deep in the wall with a thin dark bar."""
    m, w, f, e, _ = q; s.pane(m - w/2, m + w/2, f, e, -.20, int(t.dice.integers(0, 24))); s.box([m - w/2, m + w/2 - .05], [m - w/2 + .05, m + w/2], -.20, -.13, f, e, 'HeroMetal', FRAME); s.box(m - w/2, m + w/2, -.20, -.134, [f, e - .05], [f + .05, e], 'HeroMetal', FRAME); s.box(m - w/2 - .03, m + w/2 + .03, -.12, .05, f - .06, f - .004, 'HeroStone', S*1.05)


def shop(s, m, w):
    f, e = .12, 3.92; n = max(1, round(w/1.7)); x = np.linspace(m - w/2 + .03, m + w/2 - .03, n + 1); s.box(m - w/2, m + w/2, -.42, -.36, f, e, 'Glass', SHOP); s.box(x - .03, x + .03, -.36, -.28, f, e, 'HeroMetal', FRAME); s.box(m - w/2, m + w/2, -.36, -.285, [f, 2.55, e - .06], [f + .06, 2.61, e], 'HeroMetal', FRAME)


def drum():
    """The glass, its bars and the stepped rim. Pane i lies between the angles i and i + 1; those inside the blocks are left out."""
    P = lambda i, r=R: (r*cos(tau*i/N), r*sin(tau*i/N)); seen = []
    for i in range(N):
        m = tau*(i + .5)/N; x, y = R*cos(m), R*sin(m)
        if y < B0 + .6 and not (x < L1 - .9 and y > FRONT): seen.append(i)
    for i in seen:
        s = Side(P(i), P(i + 1)); y = R*sin(tau*(i + .5)/N); low = LOW if y < FRONT else BASE - .05
        for j, (f, e) in enumerate(zip(ROWS, ROWS[1:])): f = max(f, low); s.box(0., s.L, -.06, .0, f, e, 'Glazing', np.array([.060, .082, .098])*(1 + t.dice.uniform(-.12, .12))*(.80 if j % 2 else 1.))
        s.box(-.03, .03, -.05, .045, low + .01, GLASS, 'HeroMetal', FRAME); z = np.array([v for v in ROWS[1:-1]] + [low + .03]); s.box(.0, s.L, -.048, .035, z - .025, z + .025, 'HeroMetal', FRAME)
        if y < FRONT: s.box(0., s.L, -.044, .02, LOW + .015, LOW + .55, 'HeroMetal', FRAME*2.2)
    for r0, r1, z0, z1, q in ((R - .5, R + .10, GLASS - .02, GLASS + .42, .97), (R - .5, R + .24, GLASS + .42, GLASS + .84, 1.0), (R - .5, R + .38, GLASS + .84, RIM, 1.03)):
        for i in range(N): b.prism([P(i, r0), P(i, r1), P(i + 1, r1), P(i + 1, r0)], z0, z1, 'HeroStone', S*q, below=True)
    b.prism([P(i, R - .45) for i in range(N)], GLASS + .2, RIM - .7, 'HeroRoof', (.24, .235, .23), below=True)
    a = [i for i in range(N + 1) if P(i)[1] < FRONT]; b.prism([P(i, R - .02) for i in a], LOW - .06, LOW + .02, 'HeroMetal', FRAME*2.2, below=True)


def foot():
    """The stone foot along the avenue, its terrace and the entrance."""
    s = Side((L0, FRONT), (R1, FRONT)); u = lambda x: x - L0; H = [(u(m), w, .12, 3.92, None) for m, w in SHOPS] + [(u(OPEN[0]), OPEN[1], FOOT, 3.92, None)]; E = (u(0.), 2*CROSS - 1.5, FOOT, LOW - .06, None); t.wall(s, .0, s.L, FOOT, BASE, H + [E], tone=S*.95)
    slabs(s, .0, u(-CROSS - .05), .1, BASE - .02, H); slabs(s, u(CROSS + .05), s.L, .1, BASE - .02, H); slabs(s, u(-CROSS + .04), u(-CROSS + .74), .1, LOW - .08); slabs(s, u(CROSS - .74), u(CROSS - .04), .1, LOW - .08); [shop(s, u(m), w) for m, w in SHOPS]
    a, c = u(-CROSS + .75), u(CROSS - .75); g = -3.6; s.box([a - .3, c], [a, c + .3], g, -.451, FOOT, LOW, 'HeroStone', S*.6); s.box(a, c, g, -.451, LOW - .1, LOW, 'HeroPaint', (.05, .05, .05)); s.box(a, c, g - .3, .9, FOOT, .10, 'HeroStep', S*.5); s.box(a - .4, c + .4, .9, 1.25, FOOT, .02, 'HeroStep', S*.48)
    s.box(a, c, g - .06, g, .10, LOW, 'Glass', SHOP); x = np.linspace(a + .04, c - .04, 8); s.box(x - .035, x + .035, g, g + .09, .10, LOW, 'HeroMetal', FRAME); s.box(a, c, g, g + .085, 2.3, 2.4, 'HeroMetal', FRAME); m = (a + c)/2; s.box(np.array([m - 1.9, m, m + 1.9]) - .06, np.array([m - 1.9, m, m + 1.9]) + .06, g, g + .16, .10, 2.38, 'HeroMetal', (.45, .45, .45))
    m, w = u(OPEN[0]), OPEN[1]; s.box([m - w/2 - .2, m + w/2], [m - w/2, m + w/2 + .2], -3., -.451, FOOT, 4.0, 'HeroStone', S*.6); s.box(m - w/2, m + w/2, -3.1, -3., FOOT, 4.0, 'HeroPaint', (.045, .045, .045)); s.box(m - w/2, m + w/2, -3., -.451, 3.93, 4.0, 'HeroPaint', (.05, .05, .05)); s.box(m - w/2, m + w/2, -3., .35, FOOT, .08, 'HeroStep', S*.5)
    b.box(L1 - .3, R0 + .3, FRONT + .44, -4., BASE - .3, BASE - .06, 'HeroRoof', (.24, .235, .23)); b.box(R0 - 4., R0 + .3, -4.001, B0 + .3, BASE - .3, BASE - .061, 'HeroRoof', (.24, .235, .23))


def block(x0, x1, n, w, outside):
    """A block with two floors of square windows. outside: 'left' or 'right', the side that is a street."""
    Z = ((5.35, 7.5), (8.75, 10.9)); s = Side((x0, FRONT), (x1, FRONT)); H = [((i + .5)*s.L/n, w, f, e, None) for i in range(n) for f, e in Z]; t.wall(s, .0, s.L, BASE, ROOF, H, tone=S*.95); slabs(s, .0 - .02, s.L + .02, BASE + .02, ROOF - .02, H); [square(s, q) for q in H]
    r = Side((x0, B0), (x0, FRONT)) if outside == 'left' else Side((x1, FRONT), (x1, B0)); n = 6; H = [((i + .5)*r.L/n, 1.9, f, e, None) for i in range(n) for f, e in ((1.0, 3.6),) + Z]; u0, u1 = (.0, r.L - .46) if outside == 'left' else (.46, r.L); t.wall(r, u0, u1, FOOT, ROOF, H, tone=S*.95); slabs(r, .0, r.L, .1, ROOF - .02, H); [square(r, q) for q in H]
    q = Side((x1, FRONT), (x1, B0)) if outside == 'left' else Side((x0, B0), (x0, FRONT)); q.box(*((.46, q.L) if outside == 'left' else (.0, q.L - .46)), -.45, .0, BASE - .3, ROOF, 'HeroStone', S*.95); slabs(q, .0, q.L, BASE + .02, ROOF - .02)
    b.box(x0 + .4, x1 - .4, FRONT + .4, B0 + .5, ROOF - .7, ROOF - .456, 'HeroRoof', (.24, .235, .23))


def behind():
    """The bar behind the drum; its back touches the tower."""
    x0, x1 = BAR; Z = ((1.0, 3.6), (5.35, 7.5), (8.75, 10.9))
    for s, n in ((Side((x0, B1), (x0, B0)), 5), (Side((x1, B0), (x1, B1)), 5)): H = [((i + .5)*s.L/n, 1.9, f, e, None) for i in range(n) for f, e in Z]; t.wall(s, .46, s.L - .46, FOOT, ROOF, H, tone=S*.95); slabs(s, .0, s.L, .1, ROOF - .02, H); [square(s, q) for q in H]
    s = Side((x0, B0), (x1, B0)); s.box([0., R1 - x0], [L0 - x0, s.L], -.45, .0, FOOT, ROOF, 'HeroStone', S*.95); slabs(s, .0, L0 - x0 - .03, .1, ROOF - .02); slabs(s, R1 - x0 + .03, s.L, .1, ROOF - .02); s.box(L0 - x0, R1 - x0, -.45, .0, BASE - .4, ROOF - .003, 'HeroStone', S*.95); Side((x1, B1), (x0, B1)).box(0., x1 - x0, -.45, 0., FOOT, ROOF, 'HeroStone', S*.9)
    b.box(x0 + .4, x1 - .4, B0 + .4, B1 - .4, ROOF - .7, ROOF - .45, 'HeroRoof', (.24, .235, .23)); [b.box(x - 1.2, x + 1.2, 19.4, 21.2, ROOF - .5, ROOF + .9, 'HeroMetal', (.42, .42, .42)) for x in (-14., -6., 8.)]


def lay():
    t.dice = np.random.default_rng(91); t.STONE = S; h.plain_panes(((.055, .072, .084), (.042, .056, .066), (.075, .094, .106))); drum(); foot(); block(L0, L1, 3, 2.0, 'left'); block(R0, R1, 2, 1.55, 'right'); behind()


def hull():
    mason.hull.clear(); n = 24; mason.hull_prism([(R*cos(tau*i/n), R*sin(tau*i/n)) for i in range(n)], LOW, RIM); mason.hull_box(L0, R1, FRONT, B0, FOOT, BASE); mason.hull_box(L0, L1, FRONT, B0, BASE, ROOF); mason.hull_box(R0, R1, FRONT, B0, BASE, ROOF); mason.hull_box(*BAR, B0, B1, FOOT, ROOF)
