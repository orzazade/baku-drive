"""Grey concrete house with shell balconies, Azerbaijan avenue: a long front on round columns, at the south-west corner four round balconies stacked over each other round a thin core, over them a rounded wall with an eight-sided window.
x along the avenue (to the south), y to the back (east), z up from the pavement. Parts from kit/highflats.py and kit/stately.py."""
import numpy as np
from math import pi, cos, sin
import mason, bodies as b, stately as t, highflats as h
from faced import Side, lin

XN, XS, XC, YF, YB = -27.85, 18.0, 13.0, -9.2, 9.2                  # north end, south wall of the main part, where the balconies begin, front, rear; way 222090623
FOOT, SLAB, HIGH = -3.3, 4.8, 3.6; F = [SLAB + k*HIGH for k in range(4)]; ROOF = SLAB + 4*HIGH; TOP = ROOF + 1.35
CORE, RC = (22.6, -5.2), 2.6                                        # the core: middle and radius of its round end
SHELL, RS = (23.2, -4.9), 4.3                                       # the balconies: middle and radius of their round end
t.STONE = lin('9c978b')*.80; t.FRAME = np.array([.56, .58, .59]); S = t.STONE; SAND, GREY, WHITE, DARK, STEEL = lin('aaa291')*.82, lin('77797b')*.70, lin('dcdcd8')*.84, np.array([.03, .03, .032]), np.array([.30, .31, .32])


def arc(m, r, n=14, a0=-pi/2, a1=pi/2): return [(m[0] + r*cos(a), m[1] + r*sin(a)) for a in np.linspace(a0, a1, n + 1)]


def core_line(o=0.): return [(XC, CORE[1] - RC - o)] + arc(CORE, RC + o) + [(XS - .02, CORE[1] + RC + o)]
def shell_line(o=0.): return [(XC, SHELL[1] - RS - o)] + arc(SHELL, RS + o, 20) + [(XS - .02, SHELL[1] + RS + o)]


def shells():
    """The core with its round end, four balconies round it, the wall with the eight-sided window on top."""
    P = core_line(); W = h.sides(P, False); s = W[0]; H = [(m, 1.7, f + .08, f + 2.6, None) for m in (2.4, 6.6) for f in F[:3]]; t.wall(s, 0., s.L, SLAB - .3, F[3], H, o0=-.35, tone=GREY); [t.window(s, q, split=(2, 1), o=-.14) for q in H]
    for q in W[1:]: q.box(0., q.L, -.35, 0., SLAB - .3, F[3], 'HeroStone', GREY)
    for q in W[:-1]: q.box(0., q.L, -.35, .012, F[3] - .02, TOP + 1.2, 'HeroStone', SAND)
    h.rim(P[:-1], TOP + 1.19, TOP + 1.27, -.40, .05, 'HeroStone', SAND*.9, close=False)
    e = P[-2]; k = Side(e, (XC, e[1])); k.box(0., k.L, -.35, .0, F[3], TOP + 1.2, 'HeroStone', SAND*.95)
    m, z = 3.9, F[3] + 3.1; s.disc(m, z, 1.02, .0, .09, 'HeroPaint', WHITE*.8, 8); s.disc(m, z, .84, .085, .10, 'Glazing', (.10, .15, .17), 8); s.box(m - .025, m + .025, .095, .125, z - .78, z + .78, 'HeroPaint', WHITE*.8); s.box(m - .78, m + .78, .095, .124, z - .025, z + .025, 'HeroPaint', WHITE*.8)
    O = shell_line(); I = shell_line(-.03)
    for f in F:
        b.prism(I + [(XS - .1, CORE[1]), (XC, CORE[1])], f - .32, f - .004, 'HeroStone', SAND*.9, below=True); h.rim(O, f - .36, f + .98, -.16, 0., 'HeroStone', SAND, close=False); h.rim(O, f + 1.05, f + 1.09, -.11, -.05, 'HeroMetal', STEEL, close=False)
        for q in h.sides(O, False)[::3]: q.box(q.L/2 - .02, q.L/2 + .02, -.10, -.06, f + .97, f + 1.06, 'HeroMetal', STEEL)
    # the foot of the core and its columns
    for q in W: q.box(0., q.L, -.35, 0., FOOT, SLAB - .3, 'HeroStone', GREY)
    for x, y in ((25.3, -8.0), (15.6, -8.5), (20.5, -8.5)): t.turn((x, y), [(0., FOOT), (.30, FOOT), (.30, SLAB - .3), (0., SLAB - .3)], 'HeroStone', SAND, 22)


def avenue():
    """The long front: windows between piers, below it a walk behind round columns."""
    s = Side((XN, YF), (XC, YF)); L = s.L; n = 7; w = L/n; H = [((i + .5)*w, w - 1.1, f + .95, f + (2.85 if k < 3 else 2.2), None) for i in range(n) for k, f in enumerate(F)]; t.wall(s, .46, L, SLAB + .9, TOP, H, tone=S); [t.window(s, q, split=(4, 1), o=-.26, tone=WHITE*.7) for q in H]
    for i in range(n + 1): m = min(max(i*w, .3), L - .3); s.box(m - .3, m + .3, 0., .22, SLAB + .95, ROOF - .2, 'HeroStone', SAND)
    for f in F[1:] + [ROOF]: s.box(.31, L - .31, 0., .10, f - .22, f + .10, 'HeroStone', SAND*.97)
    s.box(0., L, -.40, .42, SLAB - .42, SLAB + .92, 'HeroStone', SAND); s.box(-.0, L, -.46, .10, TOP - .02, TOP + .10, 'HeroStone', SAND*.92)
    b.box(XN + .45, XC, YF + .40, YF + 4.0, SLAB - .4, SLAB - .1, 'HeroStone', S*.9)                  # ceiling of the walk
    q = Side((XN, YF + 3.6), (XC + .4, YF + 3.6)); G = [((i + .5)*w, w - .9, FOOT, 3.7, None) for i in range(n)]; t.wall(q, .46, q.L, FOOT, SLAB - .38, G, tone=GREY)
    for m, v, _, u, _ in G: q.box(m - v/2, m + v/2, -.30, -.24, .22, u, 'Glass', (.042, .050, .054)); x = np.linspace(m - v/2, m + v/2, 5); q.box(np.maximum(x - .035, m - v/2), np.minimum(x + .035, m + v/2), -.26, -.17, .22, u, 'HeroPaint', STEEL*.8); q.box(m - v/2, m + v/2, -.26, -.175, [.22, 2.7, u - .06], [.30, 2.77, u], 'HeroPaint', STEEL*.8); q.box(m - v/2, m + v/2, -.45, -.001, FOOT, .22, 'HeroStep', (.19, .185, .18))
    b.box(XN + .012, XC + 5., YF + .35, YF + 3.9, FOOT, .16, 'HeroStep', (.21, .205, .20)); s.box(-.3, L, -.36, .02, FOOT, .08, 'HeroStep', (.20, .195, .19))
    for i in range(n + 1): m = min(max(i*w, .75), L - .1); t.turn(s.at(m, -.85), [(0., .15), (.33, .15), (.33, SLAB - .41), (0., SLAB - .41)], 'HeroStone', SAND, 22)
    # a frame of beams on the roof beside the round wall
    for u in (L - 7., L - .3): s.box(u, u + .3, -1.0, -.7, TOP, TOP + 1.2, 'HeroPaint', WHITE); s.box(u, u + .3, -4.0, -3.7, TOP, TOP + 1.2, 'HeroPaint', WHITE)
    s.box(L - 7.2, L + .0, -1.1, -.6, TOP + 1.19, TOP + 1.55, 'HeroPaint', GREY); s.box(L - 7.2, L + .0, -4.1, -3.6, TOP + 1.19, TOP + 1.55, 'HeroPaint', GREY); s.box([L - 7.2, L - .5], [L - 6.7, L], -3.61, -1.09, TOP + 1.2, TOP + 1.54, 'HeroPaint', GREY)


def south():
    """The south wall behind the balconies: a strip of windows, blank grey wall, windows along the whole top floor under a white band."""
    s = Side((XS, CORE[1] + RC), (XS, YB)); L = s.L; g = 4.5; w = (L - g - .5)/3; H = [(g/2 + .05, g - .5, f + 1.0, f + 3.05, None) for f in F[:3]] + [(g/2 + .05, g - .5, .3, 3.9, None)] + [(g/2 + .05, g - .5, F[3] + .75, F[3] + 3.05, None)] + [(g + .1 + (i + .5)*w, w - .3, F[3] + .75, F[3] + 3.05, None) for i in range(3)]
    t.wall(s, .0, L, FOOT, ROOF, H, tone=GREY)
    for q in H: t.window(s, q, split=(3 if q[1] > 3. else 2, 2), o=-.16, tone=WHITE*.7, mat='HeroPaint')
    s.box(g - .02, g + .06, 0., .05, .0, ROOF - .3, 'HeroPaint', DARK); [s.box(.1, g - .1, .0, .05, f - .25, f + .85, 'HeroStone', S) for f in F[1:3]]; s.box(.0, L - .006, -.40, .30, ROOF - .28, ROOF + .02, 'HeroStone', GREY); s.box(.0, L - .006, -.35, .12, ROOF + .02, TOP - .02, 'HeroPaint', WHITE); s.box(0., L - .006, -.42, .18, TOP - .02, TOP + .08, 'HeroStone', GREY)


def rest():
    e = Side((XS, YB), (XN, YB)); n = 9; H = [((i + .5)*e.L/n, 2.6, f + 1., f + 2.7, None) for i in range(n) for f in [.6] + F]; t.wall(e, .46, e.L - .46, FOOT, TOP, H, tone=GREY); [t.window(e, q, split=(3, 1), o=-.2, tone=WHITE*.7) for q in H]
    q = Side((XN, YB), (XN, YF)); H = [((i + .5)*(q.L - 1.)/4 + .2, 2.4, f + 1., f + 2.7, None) for i in range(4) for f in F]; t.wall(q, 0., q.L, SLAB + .9, TOP, H, tone=S); [t.window(q, k, split=(3, 1), o=-.2, tone=WHITE*.7) for k in H]; q.box(0., q.L - 3.6, -.45, 0., FOOT, SLAB + .9, 'HeroStone', S); q.box(q.L - 3.6, q.L - .41, -.40, -.004, SLAB - .42, SLAB + .9, 'HeroStone', S)
    b.box(XN + .3, XS - .3, YF + .3, YB - .3, ROOF - .1, ROOF + .15, 'HeroPaint', lin('8d8a84')*.6); b.box(XC - .02, XS - .3, YF + 1.7, CORE[1] + 2., ROOF - .4, ROOF + .14, 'HeroPaint', lin('8d8a84')*.6); b.box(XS - .4, CORE[0] + .8, CORE[1] - RC + .3, CORE[1] + RC - .3, ROOF - .4, ROOF + .13, 'HeroPaint', lin('8d8a84')*.6)
    q = Side((XC, YF + 3.7), (XC, CORE[1] - RC)); q.box(0., q.L - .01, -.3, -.006, FOOT, SLAB - .39, 'HeroStone', GREY)
    k = Side((XC, YF), (XC, CORE[1] - RC)); k.box(.46, k.L, -.45, 0., SLAB, TOP, 'HeroStone', S)
    for x0, x1, y0, y1, z in ((-20., -13., 0., 5., 2.8), (5., 11., 2., 7., 2.4)): b.box(x0, x1, y0, y1, ROOF + .1, ROOF + z, 'HeroStone', GREY); b.box(x0 - .1, x1 + .1, y0 - .1, y1 + .1, ROOF + z, ROOF + z + .15, 'HeroPaint', WHITE*.8)


def lay(): t.dice = np.random.default_rng(87); h.plain_panes(((.060, .075, .085), (.045, .056, .064), (.085, .105, .118))); shells(); avenue(); south(); rest()


def hull():
    mason.hull.clear(); mason.hull_box(XN, XS, YF + 3.6, YB, FOOT, TOP); mason.hull_box(XN, XC, YF - .3, YF + 3.8, SLAB - .4, TOP); mason.hull_prism(shell_line()[::4] + [shell_line()[-1], (XS - .1, CORE[1]), (XC, CORE[1])], SLAB - .35, F[3] + 1.); mason.hull_prism(core_line()[::3] + [core_line()[-1], (XC, CORE[1] + RC)], FOOT, TOP + 1.2)
    w = (XC - XN)/7
    for x, y in [(XN + min(max(i*w, .75), 7*w - .1), YF + .85) for i in range(8)] + [(25.3, -8.0), (15.6, -8.5), (20.5, -8.5)]: mason.hull_box(x - .35, x + .35, y - .35, y + .35, FOOT, SLAB)
