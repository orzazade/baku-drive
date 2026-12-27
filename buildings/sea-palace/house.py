"""Palace on the sea road: a long front of pale stone with a giant arch between groups of round columns in the middle, a square brick storey and a large four-sided silver dome over it, two wings of seven windows with a silver roof and round topped roof windows, corner blocks with small curved roofs, a wall of 4 m along the pavement.
x along the sea (to the east), y to the back (north), z up from the pavement of the sea road. A wing goes back behind the middle."""
import numpy as np
from math import pi, cos, sin, tau
import mason, bodies as b, stately as t, highflats as h, classic as k
from faced import Side, lin

W, F, D0 = 36.88, -29.96, -10.1; BACK = (-11.0, 11.75, 30.0)                      # half the length, front, back of the front block; the wing behind
MID, PAV, IN = 9.6, 5.2, .55                                                     # half the middle block, width of a corner block, how far the wings stand back
FOOT, F1, F2, F3, F4, EAVE, ROOF = -3.3, 4.55, 8.35, 11.95, 15.45, 19.4, 23.2      # floors, eave, top of the silver roof
DRUM, DOME, TOP = 23.6, 31.6, 36.6                                               # top of the brick storey, of the dome, of the lantern
WALL = -38.6
S, BRICK, SILVER, SEAM, IRON, FRAME = lin('d3c9b4')*.84, lin('a8654e')*.62, lin('b4bcc4')*.72, lin('98a2ac')*.6, np.array([.03, .03, .032]), np.array([.070, .058, .046])
GLASS = (.032, .042, .048)


def bay(s, u, deep=True, low=True):
    """One upright row of windows: a low one, an arched one, two tall ones with small balustrades, a square one."""
    q = [(u, 1.5, F1 + 1.15, F1 + 3.05, .42), (u, 1.35, F2 + .35, F2 + 2.95, None), (u, 1.35, F3 + .35, F3 + 2.85, None), (u, 1.35, F4 + .55, F4 + 2.55, None)]; return ([(u, 1.4, .95, 2.9, None)] if low else []) + q


def dress(s, H):
    """Frames, bars and small balustrades of the windows H."""
    for q in H:
        m, w, f, e, r = q; k.sash(s, q, split=(2, 2 if e - f > 2.2 else 1), tone=FRAME, sill=f < 8. or f > 15.); k.frame(s, q, head='key' if r else 'hood' if f > 8. and f < 12. else None)
        if 8. < f < 15.: s.box(m - .95, m + .95, .0, .34, f - .28, f - .10, 'HeroStone', S*1.03); s.box([m - .92, m + .74], [m - .74, m + .92], .12, .32, f - .10, f + .55, 'HeroStone', S*1.03); t.balusters(s, m - .74, m + .74, f - .10, f + .55, .14, .29, tone=S*1.03, step=.27)


def ledges(s, a, c):
    t.moulding(s, a, c, F2 - .28, prof=k.BELT, tone=S*1.03); t.moulding(s, a, c, F1 - .45, prof=k.BELT, deep=1.2, tone=S*1.02); s.box(a + .01, c - .01, .0, .10, F4 - .22, F4 - .04, 'HeroStone', S*1.03); s.box(a, c, .0, .10, FOOT, .75, 'HeroStone', S*.84)


def wing(x0, x1, pavilion):
    """The part between the middle and a corner, and the corner block itself (pavilion: -1 at the west end, 1 at the east end)."""
    a, c = (x0 + PAV, x1) if pavilion < 0 else (x0, x1 - PAV); s = Side((a, F + IN), (c, F + IN)); n = 6; g = s.L/n; H = [q for i in range(n) for q in bay(s, (i + .5)*g)]; k.wall(s, 0., s.L, FOOT, EAVE - .7, H, tone=S); dress(s, H); ledges(s, .0, s.L); [k.pillar(s, i*g, F2 + .22, EAVE - 1.1, w=.55, o=.11) for i in range(1, n)]; k.brackets(s, .0, s.L, EAVE - .54, step=.75, out=.42)
    p = Side((x0, F), (x0 + PAV, F)) if pavilion < 0 else Side((x1 - PAV, F), (x1, F)); H = bay(p, PAV/2); k.wall(p, .0, PAV, FOOT, EAVE - .7, H, tone=S); dress(p, H); ledges(p, .0, PAV); [k.pillar(p, v, F2 + .22, EAVE - 1.1, w=.75, o=.15) for v in (.55, PAV - .55)]; [t.courses(p, v - .42, v + .42, .8, F1 - .5, h=.5, o=.09, gap=.04, tone=S) for v in (.55, PAV - .55)]; k.brackets(p, .0, PAV, EAVE - .54, step=.75, out=.42)
    r = Side((x0 + PAV, F), (x0 + PAV, F + IN)) if pavilion < 0 else Side((x1 - PAV, F + IN), (x1 - PAV, F)); r.box(*((.451, r.L) if pavilion < 0 else (.0, r.L - .451)), -.45, .0, FOOT, EAVE - .7, 'HeroStone', S*.96)
    for i in range(n): k.dormer(s, (i + .5)*g, EAVE + .12, stone=S, tin=SILVER, glass_tone=FRAME, o=-.04)


def middle():
    """The giant arch between three round columns on each side."""
    s = Side((-MID, F), (MID, F)); L = 2*MID; A = (MID, 5.6, F1 + 3.9, EAVE - 2.0, 2.8); D = (MID, 4.2, F1 - .28, F1 + 2.95, None); k.wall(s, .0, L, FOOT, F1 + 3.4, [D], tone=S, joints=.5, o=.05, gap=.03); t.wall(s, .0, L, F1 + 3.4, EAVE - .7, [A], tone=S*.97)
    m = MID; s.box(m - 2.8, m + 2.8, -.45, -.40, A[2] - .02, A[3], 'Glass', GLASS); x = np.linspace(m - 2.8, m + 2.8, 7); s.box(x[1:-1] - .05, x[1:-1] + .05, -.40, -.28, A[2], [A[3] - v for v in (1.35, .35, .05, .35, 1.35)], 'HeroPaint', FRAME); s.box(m - 2.8, m + 2.8, -.40, -.30, [A[2], A[2] + 3.0, A[3] - 2.85], [A[2] + .12, A[2] + 3.3, A[3] - 2.7], 'HeroPaint', FRAME); t.surround(s, A, .42, .14, tone=S*1.05, key=True)
    s.box([m - 3.55, m + 3.30], [m - 3.30, m + 3.55], .0, .20, A[2], EAVE - 1.45, 'HeroStone', S*1.02); s.box(m - 3.55, m + 3.55, .0, .21, EAVE - 1.45, EAVE - 1.2, 'HeroStone', S*1.03)
    w, f, e = D[1], D[2], D[3]; s.box(m - w/2, m + w/2, -.42, -.36, f, e, 'Glass', GLASS); v = np.linspace(m - w/2 + .06, m + w/2 - .06, 5); s.box(v - .06, v + .06, -.36, -.24, f, e, 'HeroPaint', FRAME); s.box(m - w/2, m + w/2, -.36, -.25, [2.35 + f, e - .1], [2.5 + f, e], 'HeroPaint', FRAME)
    s.box(m - 3.6, m + 3.6, .0, 2.6, F1 + 3.1, F1 + 3.42, 'HeroStone', S*1.03); s.box(m - 3.7, m + 3.7, .0, 2.72, F1 + 3.42, F1 + 3.56, 'HeroStone', S*1.05); [t.column(s, m + q*3.15, 2.1, F1 - .28, F1 + 3.1, .27, tone=S*1.03, n=14) for q in (-1, 1)]
    for q in (-1, 1):                                                          # the column groups on their blocks
        u = m + q*6.55; s.box(u - 2.65, u + 2.65, .0, 1.35, FOOT, F1 + 2.2, 'HeroStone', S*.95); t.courses(Side(s.at(u - 2.65, 1.35), s.at(u + 2.65, 1.35)), .0, 5.3, .8, F1 + 2.15, h=.5, o=.04, gap=.03, tone=S); s.box(u - 2.75, u + 2.75, .0, 1.45, F1 + 2.2, F1 + 2.45, 'HeroStone', S*1.04)
        [t.column(s, u + d, .78, F1 + 2.45, EAVE - 1.15, .50, tone=S*1.04, n=18, fancy=True) for d in (-1.95, 0., 1.95)]; s.box(u - 2.65, u + 2.65, .0, 1.35, EAVE - 1.15, EAVE - .30, 'HeroStone', S*1.0); s.box(u - 2.85, u + 2.85, .0, 1.62, EAVE - .30, EAVE + .02, 'HeroStone', S*1.04); s.box(u - 2.5, u + 2.5, .0, 1.1, EAVE + .02, EAVE + .75, 'HeroStone', S*.98)
    s.box(m - 4.2, m + 4.2, .0, 4.6, FOOT, F1 - .30, 'HeroStep', S*.66); n = 14; i = np.arange(n); s.box(m - 4.2, m + 4.2, 4.59 + .30*i, 4.60 + .30*(i + 1), FOOT, F1 - .30 - (F1 - .30)/(n + 1)*(i + 1), 'HeroStep', (S*(.66 - .02*(i % 2))[:, None])); s.box([m - 4.65, m + 4.2], [m - 4.2, m + 4.65], .0, 5.0, FOOT, F1 + .35, 'HeroStone', S*.96)
    for x, z in ((-MID, 0), (MID, 1)): r = Side((x, F), (x, F + IN)) if z else Side((x, F + IN), (x, F)); r.box(*((.451, r.L) if z else (.0, r.L - .451)), -.45, .0, FOOT, EAVE - .7, 'HeroStone', S*.96)


def sides():
    x0, x1, y1 = BACK
    for s, n, a, c in ((Side((-W, D0), (-W, F)), 5, .0, -.451), (Side((W, F), (W, D0)), 5, .451, .0), (Side((W, D0), (x1, D0)), 6, .451, .0), (Side((x0, D0), (-W, D0)), 6, .0, -.451), (Side((x1, D0), (x1, y1)), 9, .0, .0), (Side((x1, y1), (x0, y1)), 6, .451, -.451), (Side((x0, y1), (x0, D0)), 9, .0, .0)):
        g = s.L/n; H = [q for i in range(n) for q in bay(s, (i + .5)*g)]; k.wall(s, a, s.L + c, FOOT, EAVE - .7, H, tone=S, joints=.62 if n < 9 else 0); rich = s.a[0] in (-W, W) and n == 5
        for q in H: k.sash(s, q, split=(2, 2), tone=FRAME)
        if rich: [k.frame(s, q) for q in H]; [k.pillar(s, v, F2 + .22, EAVE - 1.1, w=.6, o=.12) for v in [.5] + [i*g for i in range(1, n)] + [s.L - .5]]; k.brackets(s, .0, s.L, EAVE - .54, step=.75, out=.42)
        ledges(s, .0, s.L); [k.dormer(s, (i + .5)*g, EAVE + .12, stone=S, tin=SILVER, glass_tone=FRAME, o=-.04) for i in range(n) if n in (5, 6) and not (rich and i == (n - 1 if s.a[0] < 0 else 0))]


def roofs():
    x0, x1, y1 = BACK; way = [(0., F), (W, F), (W, D0), (x1, D0), (x1, y1), (x0, y1), (x0, D0), (-W, D0), (-W, F), (0., F)]; t.ledge(way, EAVE - .56, prof=k.EDGE, high=.62, tone=S*1.04); b.box(-W + .3, W - .3, F + .3, D0 - .3, EAVE - .45, EAVE - .02, 'HeroStone', S*.9); b.box(x0 + .3, x1 - .3, D0 - .5, y1 - .3, EAVE - .44, EAVE - .025, 'HeroStone', S*.9)
    a = [(-W + .25, F + .85), (W - .25, F + .85), (W - .25, D0 - .25), (x1 - .25, D0 - .25), (x1 - .25, y1 - .25), (x0 + .25, y1 - .25), (x0 + .25, D0 - .25), (-W + .25, D0 - .25)]; k.curved(a, [(0., EAVE - .03), (.20, EAVE + 1.2), (.62, EAVE + 2.5), (1.35, ROOF - .2), (1.45, ROOF - .004)], SILVER, top=SEAM, seams=.62)
    for x in (-W + .12, W - PAV - .12):                                          # the corner blocks
        P = [(x, F + .12), (x + PAV, F + .12), (x + PAV, F + 5.6), (x, F + 5.6)]; R = k.curved(P, [(0., EAVE + .0), (.05, EAVE + 1.3), (.35, EAVE + 2.7), (.95, EAVE + 3.9), (1.45, EAVE + 4.5)], SILVER*1.05, top=SEAM, seams=.55); c = (x + PAV/2, F + 2.86); b.box(c[0] - 1.45, c[0] + 1.45, c[1] - 1.6, c[1] + 1.6, EAVE + 4.4, EAVE + 4.75, 'HeroRoof', SEAM); k.curved([(c[0] - 1.1, c[1] - 1.2), (c[0] + 1.1, c[1] - 1.2), (c[0] + 1.1, c[1] + 1.2), (c[0] - 1.1, c[1] + 1.2)], [(0., EAVE + 4.75), (.15, EAVE + 5.2), (.75, EAVE + 5.7), (1.0, EAVE + 5.8)], SILVER); t.turn(c, [(.0, EAVE + 5.75), (.16, EAVE + 5.75), (.10, EAVE + 6.0), (.20, EAVE + 6.2), (.05, EAVE + 6.5), (.02, EAVE + 7.4), (.0, EAVE + 7.45)], 'HeroMetal', (.55, .56, .58), 10); s = Side((x, F + .12), (x + PAV, F + .12)); k.dormer(s, PAV/2, EAVE + .12, stone=S, tin=SILVER, glass_tone=FRAME, o=.32)
    b.box([-28., 22., 2.], [-24., 26., 5.], [-20., -20., 12.], [-17., -17., 16.], ROOF - .1, ROOF + 1.3, 'HeroMetal', (.42, .42, .42))


def dome():
    """The square brick storey with three windows on each side, the four-sided dome with three roof windows in front, the lantern."""
    q = 8.6; y0 = F + .75; y1 = y0 + 2*q; P = [(-q, y0), (q, y0), (q, y1), (-q, y1)]
    for i in range(4):
        s = Side(P[i], P[(i + 1) % 4]); H = [(q + d, 1.3, EAVE + 1.45, DRUM - .75, None) for d in (-2.1, 0., 2.1)]; e = .45 if i % 2 else 0.; t.wall(s, e, 2*q - e, EAVE - .1, DRUM - .02, H, tone=BRICK, mat='HeroStone'); [k.sash(s, r, split=(2, 1), tone=FRAME, stone=S) for r in H]; [s.box(v - .42, v + .42, .0, .10, EAVE + .5, DRUM - .4, 'HeroStone', S*1.02) for v in (.45, 3.6, q - 3.4, q + 3.4, 2*q - 3.6, 2*q - .45)]; s.box(.0, 2*q, .0, .14 + .002*i, EAVE + .01, EAVE + .72, 'HeroStone', S); t.moulding(s, -.0, 2*q, DRUM - .42, prof=k.EDGE, high=.42, deep=.75, tone=S*1.04)
    e = np.linspace(0, pi/2, 9); h_ = DOME - DRUM; prof = [((q - 2.7)*(1 - cos(v)), DRUM + h_*sin(v)) for v in e]; k.curved([(-q - .2, y0 - .2), (q + .2, y0 - .2), (q + .2, y1 + .2), (-q - .2, y1 + .2)], [(0., DRUM - .02)] + [(a + .2, z + .12) for a, z in prof], SILVER*1.12, top=SEAM, seams=.95)
    s = Side((-q, y0), (q, y0)); [k.dormer(s, q + d, DRUM + .10, w=.95, high=1.95, deep=1.5, stone=S, tin=SILVER, glass_tone=FRAME, o=.36, ears=False) for d in (-1.75, 0., 1.75)]
    c = (0., (y0 + y1)/2); z = DOME + .1; b.box(-2.75, 2.75, c[1] - 2.75, c[1] + 2.75, z - .05, z + .35, 'HeroStone', S*1.03); [t.turn((c[0] + a*1.75, c[1] + d*1.75), [(.0, z + .3), (.22, z + .3), (.17, z + .5), (.15, z + 2.4), (.24, z + 2.6), (.0, z + 2.6)], 'HeroStone', S*1.05, 10) for a in (-1, 0, 1) for d in (-1, 0, 1) if a or d]; b.box(-2.15, 2.15, c[1] - 2.15, c[1] + 2.15, z + 2.6, z + 2.9, 'HeroStone', S*1.04)
    k.curved([(-2.05, c[1] - 2.05), (2.05, c[1] - 2.05), (2.05, c[1] + 2.05), (-2.05, c[1] + 2.05)], [(0., z + 2.88), (.15, z + 3.4), (.6, z + 3.95), (1.3, z + 4.3), (1.85, z + 4.45)], SILVER*1.1); t.turn(c, [(.0, z + 4.4), (.18, z + 4.4), (.09, z + 4.6), (.20, z + 4.8), (.05, z + 5.05), (.02, TOP + .55), (.0, TOP + .6)], 'HeroMetal', (.55, .56, .58), 10)


def garden():
    """The wall along the pavement: cut blocks between flat pillars, a heavy double edge, a gate in the middle for people."""
    y = WALL; x0, x1 = -38.6, 38.8; g = 1.7
    for a, c in ((x0, -g), (g, x1)):
        s = Side((a, y), (c, y)); L = s.L; n = 4; u = np.linspace(.625, L - .625, n + 1); s.box(.0, L, -.6, .0, FOOT, 4.05, 'HeroStone', S*.90); t.courses(s, .012, L - .012, .55, 3.35, h=.40, o=.05, gap=.035, holes=[(v, 1.3, 0., 4., None) for v in u[1:-1]], tone=S*.97); [s.box(v - .6, v + .6, .0, .22, FOOT, 3.42, 'HeroStone', S*1.0) for v in u]; s.box(.006, L - .006, .0, .12, FOOT, .5, 'HeroStone', S*.86)
        m = s; [m.box(-.008, L + .008, -.62, o, z0, z1, 'HeroStone', S*q) for o, z0, z1, q in ((.24, 3.42, 3.62, 1.0), (.34, 3.62, 3.78, 1.04), (.14, 3.78, 4.0, .98), (.38, 4.0, 4.16, 1.05))]; [m.box(v - .64, v + .64, .0, .48, 3.44, 4.14, 'HeroStone', S*1.03) for v in u]
    s = Side((-g, y), (g, y)); s.box([0., g*2 - .5], [.5, 2*g], -.62, .30, FOOT, 4.9, 'HeroStone', S*1.02); s.box(-.15, 2*g + .15, -.70, .45, 4.16, 4.5, 'HeroStone', S*1.05); s.box(-.05, 2*g + .05, -.64, .34, 4.5, 4.95, 'HeroStone', S*.99); x = np.linspace(.56, 2*g - .56, 15); s.box(x - .014, x + .014, -.27, -.24, .12, 3.9, 'HeroPaint', IRON); s.box(.5, 2*g - .5, -.29, -.22, [.15, 1.5, 3.4], [.24, 1.58, 3.48], 'HeroPaint', IRON); s.box(.5, 2*g - .5, -.6, .0, FOOT, .10, 'HeroStep', S*.6)
    for x, a in ((x0, 0), (x1, 1)): s = Side((x, y + 5.), (x, y)) if a == 0 else Side((x, y), (x, y + 5.)); r = (.0, s.L - .601) if a == 0 else (.601, s.L); s.box(*r, -.6, .0, FOOT, 4.04, 'HeroStone', S*.90); t.courses(s, *r, .55, 3.35, h=.40, o=.05, gap=.035, tone=S*.97); r = (-.01, r[1]) if a == 0 else (r[0], r[1] + .01); s.box(*r, -.62, .30, 3.42, 4.10, 'HeroStone', S*1.02)


def lay():
    t.dice = np.random.default_rng(49); t.STONE = S; t.FRAME = FRAME; h.plain_panes(((.040, .048, .054), (.030, .038, .044), (.060, .068, .072))); wing(-W, -MID, -1); wing(MID, W, 1); middle(); sides(); roofs(); dome(); garden()


def hull():
    mason.hull.clear(); mason.hull_box(-W, W, F, D0, FOOT, ROOF); mason.hull_box(BACK[0], BACK[1], D0, BACK[2], FOOT, ROOF); mason.hull_box(-8.6, 8.6, F + .75, F + 17.95, ROOF, DRUM + 5.); mason.hull_box(-5., 5., F + 4., F + 13., DRUM + 5., TOP); mason.hull_box(-4.65, 4.65, F - 8.8, F, FOOT, 2.); mason.hull_box(-4.65, 4.65, F - 5., F, 2., F1); mason.hull_box(-38.6, 38.8, WALL, WALL + .6, FOOT, 4.1)
