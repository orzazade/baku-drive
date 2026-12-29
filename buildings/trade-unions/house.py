"""House of the Trade Unions beside the Nizami museum: a long pale front of thirteen bays. Below, shop windows with flat arches between piers with deep joints and a low floor of small paired windows; above, three floors between tall fluted pillars, a wide cornice, an attic with round ornaments; a doorway with columns and a stone balcony in the middle. Lamps shine up and down the pillars.
x along the front as seen from the square (to the west), y to the back (south), z up from the pavement."""
import numpy as np
import mason, bodies as b, stately as t, highflats as h, classic as c
from faced import Side, lin

O = [(30.38, 14.74), (14.74, 15.21), (14.76, -1.45), (-13.38, -1.41), (-13.4, 14.4), (-30.38, 14.42), (-30.35, -15.2), (30.0, -15.2)]      # corners on the map, against the clock
FOOT = -3.2
BELT, PIL, CORN, ATT, TOP = 6.95, 7.85, 21.25, 22.4, 26.6                                            # belt over the shops, foot of the pillars, cornice, attic, wall top
SHOP, LOW = (2.65, .50, 3.80, .80), (2.1, 4.95, 6.2)                                                # width, foot, head (rise of the arch)
ROWS = ((2.45, 8.7, 11.3), (2.45, 13.0, 15.7), (2.45, 17.45, 20.1)); UP = (2.9, 22.95, 25.15)
STONE, PALE, SHADE, WHITE, DARK = lin('e0d6bf'), lin('e9e1cd'), lin('d3c8b0'), np.array([.70, .70, .69]), np.array([.05, .048, .045])
STEP = 4.867; MID = 30.16                                                                           # from bay to bay; the middle of the door from the left corner
K = [Side(O[i], O[(i + 1) % 8]) for i in range(8)]
FRONT = [2.15] + [MID + STEP*i for i in range(-5, 6)] + [58.2]
def side(L): return [2.15] + [2.15 + (L - 4.3)*i/6 for i in range(1, 6)] + [L - 2.15]


def casement(s, q, low=.68, o=-.24, k=.075):
    """A white window: a wide middle part between two narrow ones, small lights on top."""
    m, w, f, e = q; a, d = m - w/2, m + w/2; s.pane(a - .02, d + .02, f - .02, e + .02, o - .03, int(t.dice.integers(0, 24))); s.box([a - .02, d - k], [a + k, d + .02], o - .05, o + .04, f, e, 'HeroPaint', WHITE, skip=(0, 1, 4)); s.box(a + k, d - k, o - .05, o + .037, [f - .01, e - k], [f + k, e + .01], 'HeroPaint', WHITE, skip=(3, 4, 5))
    z = f + (e - f)*low; s.box(a + k, d - k, o - .05, o + .034, z - .035, z + .035, 'HeroPaint', WHITE, skip=(3, 4, 5)); x = np.array([a + w*.30, a + w*.70]); s.box(x - .035, x + .035, o - .05, o + .031, f + k, z - .035, 'HeroPaint', WHITE, skip=(0, 1, 4)); s.box(m - .03, m + .03, o - .05, o + .031, z + .035, e - k, 'HeroPaint', WHITE, skip=(0, 1, 4))


def shop(s, m, door=False):
    """A shop window under a flat arch in a stone frame with a keystone."""
    w, f, e, r = SHOP; q = (m, w, f, e, r); t.window(s, q, split=(1, 1), tone=WHITE*.9, bar=.07, o=-.26); s.box(m - w/2, m + w/2, -.31, -.22, 1.55, 1.62, 'HeroPaint', WHITE*.9, skip=(4,)); s.box(m - .035, m + .035, -.31, -.223, f + .05, 1.56, 'HeroPaint', WHITE*.9, skip=(0, 1, 4)); t.surround(s, q, .24, .10, tone=PALE, key=True); s.box(m - w/2 - .3, m + w/2 + .3, -.05, .148, f - .16, f - .005, 'HeroStone', PALE, skip=(4,))
    if door: s.box([m - w/2 + .1, m + .045], [m - .045, m + w/2 - .1], -.31, -.21, f + .02, .82, 'HeroPaint', WHITE*.8, skip=(4,)); s.box([m - .13, m + .09], [m - .09, m + .13], -.23, -.14, 1.2, 1.9, 'HeroPaint', DARK)
    s.box(m - 1.5, m + 1.5, .0, .20, 4.36, 4.55, 'HeroStone', PALE, skip=(4,)); s.box(m - 1.42, m + 1.42, .0, .12, 4.22, 4.365, 'HeroStone', PALE, skip=(4,))


def low(s, m, wide=False):
    """The pair of small windows over a shop with a carved bracket between them."""
    w, f, e = LOW
    if wide:
        x = m - 1.45 + np.arange(13)*.2417; s.box(x - .07, x + .07, .0, .07, 4.62, 4.76, 'HeroStone', PALE, skip=(4,)); s.box(m - 1.25, m + 1.25, -.2, .10, f - .14, f - .005, 'HeroStone', PALE, skip=(4,)); s.box(m - 1.25, m + 1.25, .0, .12, e + .14, e + .3, 'HeroStone', PALE, skip=(4,)); casement(s, (m, w, f, e), low=.99); return
    s.pane(m - w/2 - .02, m + w/2 + .02, f - .02, e + .02, -.2, int(t.dice.integers(0, 24))); s.box(m - .24, m + .24, -.44, .0, f - .01, e + .01, 'HeroStone', PALE); s.box(m - .13, m + .13, .0, .12, 5.0, 6.05, 'HeroStone', PALE*1.03, skip=(4,)); s.box(m - .18, m + .18, .0, .19, 6.05, 6.3, 'HeroStone', PALE*1.03, skip=(4,)); s.box(m - .09, m + .09, .12, .19, 5.55, 6.05, 'HeroStone', PALE*1.03, skip=(4,)); s.box(m - 1.25, m + 1.25, .0, .12, e + .14, e + .3, 'HeroStone', PALE, skip=(4,))


def pier(s, m, w, lamps=True):
    """A pier with deep joints below, a tall fluted pillar above, two lamps."""
    z = np.arange(1.0, 6.1, .345); s.box(m - w/2, m + w/2, .0, .16, FOOT, .97, 'HeroStone', SHADE, skip=(4,)); s.box(m - w/2, m + w/2, .0, .16, z + .035, z + .345, 'HeroStone', STONE*t.dice.uniform(.97, 1.04, (len(z), 1)), skip=(4,)); s.box(m - w/2 - .22, m + w/2 + .22, .0, .075, .3, 6.2, 'HeroStone', SHADE, skip=(4,))
    s.box(m - w/2 - .04, m + w/2 + .04, .0, .20, 6.24, 6.36, 'HeroStone', PALE, skip=(4,)); s.box(m - w/2 + .02, m + w/2 - .02, .0, .15, 6.36, 6.96, 'HeroStone', PALE*.92, skip=(1, 4)); n = 5; x = m - w/2 + .06 + (np.arange(n) + .5)*(w - .12)/n; s.box(x - .07, x + .07, .0, .19, 6.40, 6.90, 'HeroStone', PALE, skip=(4,))
    s.box(m - w/2 - .34, m + w/2 + .34, .0, .08, PIL + .002, CORN + .1, 'HeroStone', SHADE, skip=(4,)); s.box(m - w/2, m + w/2, .0, .17, PIL + .004, CORN + .1, 'HeroStone', SHADE*.98, skip=(4,)); n = 6; x = m - w/2 + (np.arange(n) + .5)*w/n; s.box(x - w*.055, x + w*.055, .0, .23, PIL + .55, CORN - .95, 'HeroStone', STONE, skip=(4,)); s.box(m - w/2 - .05, m + w/2 + .05, .0, .27, [PIL + .006, CORN - .95], [PIL + .55, CORN - .80], 'HeroStone', PALE, skip=(4,)); s.box(m - w/2 - .02, m + w/2 + .02, .0, .24, CORN - .80, CORN + .1, 'HeroStone', STONE, skip=(4,))
    x = m - w*.3 + np.arange(4)*w*.2; s.box(x - .05, x + .05, .24, .28, CORN - .5, CORN - .38, 'HeroStone', PALE, skip=(4,))
    if lamps: p = s.at(m, .42); t.turn(p, [(0, BELT - .22), (.10, BELT - .22), (.10, BELT + .02), (0, BELT + .02)], 'HeroPaint', DARK, 10); t.turn(p, [(0, BELT - .225), (.075, BELT - .225), (.075, BELT - .215)], 'Lamp', (1., .86, .62), 10); p = s.at(m, .50); t.turn(p, [(0, PIL - .02), (.10, PIL - .02), (.10, PIL + .12), (0, PIL + .12)], 'HeroPaint', DARK, 10); t.turn(p, [(.075, PIL + .118), (.075, PIL + .126), (0, PIL + .126)], 'Lamp', (1., .86, .62), 10)


def attic(s, m, w):
    """A pier of the attic with a long panel and a round ornament."""
    s.box(m - w/2, m + w/2, .0, .10, ATT + .3, TOP - .55, 'HeroStone', PALE, skip=(4,)); s.box(m - w*.28, m + w*.28, .10, .19, ATT + .55, 24.2, 'HeroStone', STONE, skip=(4,)); s.disc(m, 24.75, w*.30, .10, .24, 'HeroStone', PALE*1.03, n=14); s.disc(m, 24.75, w*.17, .24, .29, 'HeroStone', SHADE, n=12); s.box(m - w*.34, m + w*.34, .10, .22, 25.25, 25.45, 'HeroStone', PALE, skip=(4,))


def front(s, at, a, e, door=None):
    """A side to the street: every bay the same."""
    G = [(m, *SHOP) if i != door else (m, 1.9, .05, 3.3, None) for i, m in enumerate(at)]; L = [(m, *LOW, None) if i != door else (m, 1.9, 3.75, 6.35, .95) for i, m in enumerate(at)]; R = [(m, *q, None) for m in at for q in ROWS]; U = [(m, *UP, None) for m in at]
    t.wall(s, a, e, FOOT, BELT + .02, G + L, tone=STONE); t.wall(s, a, e, BELT + .02, ATT - .02, R, tone=STONE*.97); t.wall(s, a, e, ATT - .02, TOP, U, tone=STONE)
    for i, m in enumerate(at):
        if i != door: shop(s, m, i in (0, len(at) - 1)); low(s, m, i in (0, len(at) - 1))
        for j, q in enumerate(ROWS):
            casement(s, (m, *q)); w, f, z = q; s.box(m - w/2 - .18, m + w/2 + .18, -.23, .20, f - .16, f - .005, 'HeroStone', PALE, skip=(4,)); s.box(m - w/2 - .10, m + w/2 + .10, .0, .13, z + .16, z + .34, 'HeroStone', PALE, skip=(4,)); s.box(m - w/2 - .02, m + w/2 + .02, .0, .06, f - .95, f - .16, 'HeroStone', SHADE*1.03, skip=(4,))
            if j == 0: s.plate([(m - .8, z + .34), (m + .8, z + .34), (m + .8, z + .62)] + [(m + .8*np.cos(v), z + .62 + .32*np.sin(v)) for v in np.linspace(.25, 2.9, 7)] + [(m - .8, z + .62)], .0, .10, 'HeroStone', PALE)
        casement(s, (m, *UP), low=.72); s.box(m - 1.6, m + 1.6, -.23, .12, UP[1] - .14, UP[1] - .005, 'HeroStone', PALE, skip=(4,))
    x = [(p + q)/2 for p, q in zip(at, at[1:])]; [pier(s, m, 1.28) for m in x]; [attic(s, m, .95) for m in x]
    s.box(.2, s.L - .2, .0, .14, TOP - .55, TOP - .3, 'HeroStone', PALE, skip=(4,))


def doorway(s, m):
    """The middle: two columns on blocks carry a stone balcony; behind them the door and a round window."""
    q = (m, 1.9, 3.75, 6.35, .95); t.window(s, q, split=(2, 2), tone=lin('5a4030')*.7, bar=.07, o=-.25); t.surround(s, q, .2, .09, tone=PALE); t.window(s, (m, 1.9, .06, 3.3, None), split=(2, 3), tone=lin('5a4030')*.7, bar=.11, o=-.27); c.frame(s, (m, 1.9, .06, 3.3, None), .2, .10, tone=PALE)
    s.box(m - 1.3, m + 1.3, .0, 1.35, FOOT, .045, 'HeroStep', (.42, .41, .39))
    for k in (-1, 1): u = m + k*1.62; s.box(u - .42, u + .42, .0, 1.32, FOOT, 1.5, 'HeroStone', SHADE); s.box(u - .47, u + .47, .0, 1.37, 1.5, 1.68, 'HeroStone', PALE); t.column(s, u, .86, 1.68, 6.55, .29, tone=PALE, n=18, plinth=True); s.box(u - .2, u + .2, .0, .12, 1.7, 6.5, 'HeroStone', PALE, skip=(4,))
    s.box(m - 2.12, m + 2.12, .0, 1.30, 6.55, 6.95, 'HeroStone', PALE); s.box(m - 2.3, m + 2.3, .0, 1.52, 6.952, 7.2, 'HeroStone', PALE); s.box([m - 2.22, m + 1.92], [m - 1.92, m + 2.22], 1.12, 1.42, 7.2, 8.15, 'HeroStone', PALE); t.balusters(s, m - 1.92, m + 1.92, 7.2, 8.15, 1.17, 1.39, tone=PALE, step=.27)
    for u in (m - 2.07, m + 2.07): s.box(u - .1, u + .1, .28, 1.12, 7.2, 8.13, 'HeroStone', PALE)


def corner(p, sx, sy, back=False):
    """A corner of the house in one piece: joints below, a smooth pillar above, a panel in the attic."""
    def ring(o, i, z0, z1, tone):
        x = sorted((p[0] + sx*o, p[0] - sx*i)); y = sorted((p[1] + sy*(.05 + o*.1 if back else o), p[1] - sy*i)); b.box(x[0], x[1], y[0], y[1], z0, z1, 'HeroStone', tone)
    ring(.10, .50, FOOT, TOP - .2, SHADE); ring(.165, .56, FOOT + .01, .97, SHADE)
    for z in np.arange(1.0, 6.1, .345): ring(.165, .56, z + .035, z + .345, STONE*t.dice.uniform(.97, 1.04))
    ring(.20, .60, 6.24, 6.36, PALE); ring(.15, .54, 6.37, 6.9, PALE*.92); ring(.17, .56, PIL + .01, CORN + .05, STONE); ring(.27, .66, PIL + .02, PIL + .55, PALE); ring(.25, .64, CORN - .95, CORN - .8, PALE); ring(.16, .55, ATT + .3, TOP - .6, PALE)


def yard(s, a, e, gap=4.2):
    """The sides to the yard: plain plaster with rows of windows."""
    n = max(1, int((s.L - 1.6)/gap)); at = s.L/2 + (np.arange(n) - (n - 1)/2)*gap; H = [(m, 1.5, z, z + 1.9, None) for m in at for z in (1.2, 5.0, 9.1, 13.4, 17.8, 22.9)]; t.wall(s, a, e, FOOT, TOP, H, tone=SHADE*.93)
    for m, w, f, z, _ in H: casement(s, (m, w, f, z)); s.box(m - w/2 - .12, m + w/2 + .12, -.05, .10, f - .12, f - .004, 'HeroStone', PALE, skip=(4,))


def lay():
    t.dice = np.random.default_rng(13); t.STONE = STONE; t.FRAME = WHITE; h.plain_panes(((.030, .034, .036), (.044, .050, .050), (.022, .026, .028)))
    A, B, C = K[6], K[7], K[5]; front(A, FRONT, .004, A.L - .004, door=6); doorway(A, FRONT[6]); front(B, side(B.L), .45, B.L - .004); front(C, side(C.L), .004, C.L - .45)
    yard(K[0], .45, K[0].L - .004); yard(K[1], .45, K[1].L); yard(K[2], .0, K[2].L); yard(K[3], .0, K[3].L - .004); yard(K[4], .45, K[4].L - .45)
    corner(O[6], -1, -1); corner(O[7], 1, -1); corner(O[0], 1, 1, True); corner(O[5], -1, 1, True)
    P = [O[5], O[6], O[7], O[0]]; m = lambda u, v, k: tuple(np.array(u) + (np.array(v) - np.array(u))*k); e0 = m(P[0], P[1], .002); e1 = m(P[3], P[2], .002)
    t.ledge([e0, P[1], P[2], e1], BELT + .005, [(0, 0), (.22, .02), (.22, .30), (.34, .38), (.34, .62), (.44, .70), (.44, .84), (0, .89)], tone=PALE); t.ledge([e0, P[1], P[2], e1], CORN + .005, [(0, 0), (.30, .02), (.30, .26), (.42, .34), (.42, .50), (.88, .60), (.88, .86), (1.0, .95), (1.0, 1.06), (0, 1.14)], tone=PALE)
    b.prism(h.grown(O, .32), TOP + .005, TOP + .22, 'HeroRoof', (.10, .10, .105), below=True); q = K[6].at(18., -7.); b.box(q[0] - 2, q[0] + 2, q[1] - 1.6, q[1] + 1.6, TOP + .2, TOP + 2.8, 'HeroStone', SHADE); q = K[6].at(44., -7.); b.box(q[0] - 1.5, q[0] + 1.5, q[1] - 1.4, q[1] + 1.4, TOP + .2, TOP + 2.4, 'HeroStone', SHADE)
    for i, j, d in ((11, 0, .3), (10, 0, .5), (10, 1, .6), (9, 1, -.5), (9, 2, .4), (8, 0, .3), (8, 2, .5), (5, 1, -.4), (5, 2, .3), (4, 0, .2), (3, 1, .4), (2, 2, -.3), (1, 1, .3), (12, 0, -.2)): h.cooler(A, FRONT[i] + d, ROWS[j][1] - .80)
    for u in (FRONT[11] - 1.55, FRONT[7] - 1.55, FRONT[5] + 1.55, FRONT[2] + 1.55):
        for z0, z1 in ((.3, BELT - .02), (BELT + .92, CORN - .02), (CORN + 1.16, TOP - .02)): t.turn(A.at(u, .17), [(.065, z0), (.065, z1)], 'HeroPaint', WHITE*.9, 8)
def hull():
    mason.hull.clear(); s = K[6]; mason.hull_prism([O[5], O[6], (-13.38, -15.2), (-13.4, 14.4)], FOOT, TOP); mason.hull_prism([(-13.38, -15.2), (14.76, -15.2), (14.76, -1.43), (-13.38, -1.41)], FOOT, TOP); mason.hull_prism([(14.76, -15.2), O[7], O[0], O[1]], FOOT, TOP); m = FRONT[6]; mason.hull_prism([tuple(s.at(m - 2.1, -.1)), tuple(s.at(m - 2.1, 1.35)), tuple(s.at(m + 2.1, 1.35)), tuple(s.at(m + 2.1, -.1))], FOOT, 8.1)
