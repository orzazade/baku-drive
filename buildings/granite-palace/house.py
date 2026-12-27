"""Stone palace office, Azerbaijan avenue and Nigar Rafibayli street: a foot of rough stone on a terrace of red granite, tall flat pilasters and blind arches over three floors, a cornice on brackets, an arched floor over it, a main entrance set back over wide steps, four lamp pillars with shields, an iron fence with cast swags along the side street.
x along the avenue (to the north), y to the back (west, uphill), z up from the pavement of the avenue. The front looks east, the left side is the side street."""
import numpy as np
from math import pi, cos, sin, tau
import mason, bodies as b, stately as t, highflats as h
from faced import Side, lin

W, D = 18.55, 27.48; FOOT, TER, LEDGE, CORN, TOP = -3.3, 1.55, 4.9, 19.6, 25.3        # terrace, ledge over the rough foot, main cornice, upper edge
WING, BACK = 12.7, 1.7; OUT, FENCE = -33.6, -24.0                                    # width of each front block, how far the middle stands back; granite wall before the front, fence on the side
YARD = (-7.5, 8.5, -12.5, 14.5)
S, ROUGH, GRANITE, WOOD, IRON, HEDGE, STEP = lin('d9c7a0')*.84, lin('c9b68e')*.80, lin('8a6152')*.66, np.array([.105, .048, .026]), np.array([.022, .024, .027]), np.array([.026, .050, .017]), lin('a99a90')*.66
ROWS = ((5.55, 7.65), (9.0, 11.2), (12.4, 14.5), (16.35, 18.1)); LOW = (2.15, 4.05); HIGH = (20.75, 23.2); WIN = 1.15
CORNICE = [(0, 0), (.10, .02), (.10, .22), (.22, .30), (.22, .52), (.80, .60), (.80, .80), (.94, .90), (.94, 1.0), (0, 1.12)]
BELT = [(0, 0), (.10, .03), (.10, .16), (.26, .24), (.26, .40), (.34, .46), (.34, .54), (0, .60)]


def rough(s, a, c, z0, z1, holes=(), high=.52, long=.95):
    """Rough blocks in courses, each standing out a little differently."""
    n = max(1, round((z1 - z0)/high)); E = np.linspace(z0, z1, n + 1); d = t.dice
    for i in range(n):
        lo, hi = E[i] + .014, E[i + 1] - .014; e = [a] + [v for m, w, f, u, _ in sorted(holes) if f < hi and u > lo for v in (m - w/2 - .16, m + w/2 + .16)] + [c]
        for p, q in zip(e[::2], e[1::2]):
            if q - p < .08: continue
            m = max(1, round((q - p)/long)); x = np.linspace(p, q, m + 1); x[1:-1] += (.2 if i % 2 else -.2)*(q - p)/m; L, R = x[:-1] + .012, x[1:] - .012; L[0], R[-1] = p, q; s.box(L, R, .001, d.uniform(.07, .16, m), lo, hi, 'HeroStone', ROUGH*(1 + d.normal(0, .06, m))[:, None])


def casement(s, q, split=(2, 2), sill=True):
    """A brown wooden window with a flat stone frame."""
    t.window(s, q, split=split, o=-.24, tone=WOOD, bar=.06); m, w, f, e, r = q
    if sill: s.box(m - w/2 - .18, m + w/2 + .18, -.05, .15, f - .14, f - .005, 'HeroStone', S*1.04)


def frame(s, q, top=.18):
    m, w, f, e, r = q; s.box([m - w/2 - .16, m + w/2 + .003], [m - w/2 - .003, m + w/2 + .16], .0, .05, f, e, 'HeroStone', S*1.03); s.box(m - w/2 - .16, m + w/2 + .16, .0, .055, e + .003, e + top, 'HeroStone', S*1.03)


def pilaster(s, m, w=.72, z0=LEDGE, z1=CORN - 1.05, o=.20, tone=None):
    """A flat pillar with foot, two grooves and a leafy head."""
    q = S*1.04 if tone is None else tone; s.box(m - w/2 - .08, m + w/2 + .08, .0, o + .078, z0, z0 + .45, 'HeroStone', q); s.box(m - w/2 + .012, m + w/2 - .012, .0, o - .05, z0 + .45, z1 - .75, 'HeroStone', q*.93); x = np.array([-.5, -.12, .28])*w + m; s.box(x, x + .22*w, .0, o, z0 + .45, z1 - .75, 'HeroStone', q)
    s.box(m - w/2 - .03, m + w/2 + .03, .0, o + .04, z1 - .75, z1 - .66, 'HeroStone', q); s.box(m - w/2 + .02, m + w/2 - .02, .0, o + .02, z1 - .66, z1 - .16, 'HeroStone', q*.95); v = np.array([-.36, 0., .36])*w + m; s.box(v - .09, v + .09, .0, o + .10, z1 - .58, z1 - .16, 'HeroStone', q*1.03); s.box(m - w/2 - .10, m + w/2 + .10, .0, o + .13, z1 - .16, z1, 'HeroStone', q)


def swag(s, m, z):
    """A carved hanging between two windows: ribbon, shell and drop."""
    s.disc(m, z + .5, .30, .0, .12, 'HeroStone', S*1.04, 12); s.disc(m, z + .5, .17, .10, .19, 'HeroStone', S*.96, 10); s.plate([(m - .22, z + .25), (m + .22, z + .25), (m + .12, z - .85), (m, z - 1.05), (m - .12, z - .85)][::-1], .0, .10, 'HeroStone', S*1.02); s.box(m - .28, m + .28, .0, .14, z + .82, z + .92, 'HeroStone', S*1.03)


def wall_part(s, a, c, cols, arch=None, rich=True, foot=True, swags=()):
    """One stretch from the terrace to the cornice. cols: middles of the windows; arch: (middle, width) of a blind arch that takes in the windows under it."""
    inside = [m for m in cols if arch and abs(m - arch[0]) < arch[1]/2]; H = [(m, WIN, f, e, None) for m in cols for i, (f, e) in enumerate(ROWS) if not (m in inside and i < 3)]; low = [(m, WIN, *LOW, .22) for m in cols] if foot else []
    A = [(arch[0], arch[1], LEDGE + .02, 15.6, arch[1]/2)] if arch else []; up = [q for q in H if q[2] > 16.]
    t.wall(s, a, c, FOOT, LEDGE, low, tone=S*.92); t.wall(s, a, c, LEDGE, 15.9, [q for q in H if q[2] < 16.] + A, tone=S*.96); t.wall(s, a, c, 15.9, CORN - .9, up, tone=S*.96)
    if arch:
        i = s.part(arch[0] - arch[1]/2, arch[0] + arch[1]/2, -.38); v = [m - arch[0] + arch[1]/2 for m in inside]; J = [(m, WIN, f, e, None) for m in v for f, e in ROWS[:2]]; t.wall(i, -.02, i.L + .02, LEDGE + .3, 11.9, J, tone=S*.92); g = (i.L/2, i.L - 1.1, 12.3, 15.05, (i.L - 1.1)/2); t.wall(i, -.02, i.L + .02, 11.9, 15.7, [g], tone=S*.92); [casement(i, q) for q in J]; t.window(i, g, split=(4, 1), o=-.24, tone=WOOD, bar=.07); i.box(.3, i.L - .3, .0, .12, 11.75, 12.2, 'HeroStone', S*1.02); t.surround(s, A[0], .26, .10, tone=S*1.05, key=True, foot=True); s.box(arch[0] - arch[1]/2, arch[0] + arch[1]/2, -.45, -.001, LEDGE + .015, LEDGE + .33, 'HeroStone', S)
    for q in H: casement(s, q); frame(s, q) if rich else None
    for q in low: t.window(s, q, split=(2, 2), o=-.26, tone=WOOD, bar=.06); m = q[0]; x = np.linspace(m - WIN/2 + .08, m + WIN/2 - .08, 6); s.box(x - .012, x + .012, -.13, -.106, q[2] + .02, q[3] - .02, 'HeroPaint', IRON, skip=(0, 1)); s.box(m - WIN/2, m + WIN/2, -.14, -.10, [q[2] + .25, q[3] - .45], [q[2] + .29, q[3] - .41], 'HeroPaint', IRON)
    rough(s, a, c, TER + .62, LEDGE - .04, low) if foot else None; s.box(a, c, .0, .15, FOOT, TER + .60, 'HeroStone', S*.93); [swag(s, m, 8.05) for m in swags]


def attic(s, a, c, cols, arches=()):
    """The floor over the main cornice."""
    H = [(m, WIN, *HIGH, None) for m in cols] + [(m, 2.3, HIGH[0], 23.9, 1.15) for m in arches]; t.wall(s, a, c, CORN - .9, TOP - .5, H, tone=S*.97); [casement(s, q) for q in H if not q[4]]; [frame(s, q) for q in H if not q[4]]; [(t.window(s, q, split=(3, 2), o=-.24, tone=WOOD), t.surround(s, q, .22, .08, tone=S*1.04, key=True)) for q in H if q[4]]


def bands(line, z, prof, tone=1.03, **k): t.ledge(line, z, prof=prof, tone=S*tone, **k)


def brackets(s, a, c, step=.95):
    n = max(1, round((c - a)/step)); u = a + (np.arange(n) + .5)*(c - a)/n; s.box(u - .13, u + .13, .0, .62, CORN - .72, CORN - .54, 'HeroStone', S*1.0); s.box(u - .11, u + .11, .0, .36, CORN - .98, CORN - .72, 'HeroStone', S*.97)


def front():
    a = WING; s = Side((-W, -D), (-W + a, -D)); r = Side((W - a, -D), (W, -D)); m = Side((-W + a, -D + BACK), (W - a, -D + BACK)); C = (1.75, 4.85, 7.85, 10.95)
    for q in (s, r): wall_part(q, 0., a, C, arch=(a/2, 5.0), swags=()); attic(q, 0., a, (C[0], C[3]), arches=(a/2,)); [pilaster(q, v) for v in (.55, 3.0, a - 3.0, a - .55)]; [pilaster(q, v, z0=CORN + .35, z1=TOP - .5, o=.14) for v in (.55, 3.3, a - 3.3, a - .55)]; brackets(q, .0, a)
    # the middle: the entrance
    L = m.L; C = (1.9, L/2, L - 1.9); door = (L/2, 2.6, TER + .02, 4.9, .6); t.wall(m, 0., L, FOOT, 5.45, [door] + [(v, WIN, 2.4, 4.4, .22) for v in (C[0], C[2])], tone=S*.95); H = [(v, WIN, f, e, None) for v in C for f, e in ROWS]; t.wall(m, 0., L, 5.45, CORN - .9, H, tone=S*.96); [casement(m, q) for q in H]; [frame(m, q) for q in H]; [casement(m, (v, WIN, 2.4, 4.4, .22)) for v in (C[0], C[2])]
    attic(m, 0., L, C); [pilaster(m, v, w=.8, o=.26) for v in (.60, 3.75, L - 3.75, L - .60)]; [pilaster(m, v, z0=CORN + .35, z1=TOP - .5, o=.14) for v in (.6, 3.75, L - 3.75, L - .6)]; brackets(m, .0, L)
    x, w, f, e, _ = door; m.box(x - w/2, x + w/2, -.40, -.34, f, e, 'Glass', (.032, .036, .036)); m.box([x - w/2, x - .07, x + w/2 - .14], [x - w/2 + .14, x + .07, x + w/2], -.34, -.22, f, e, 'HeroPaint', WOOD); m.box(x - w/2, x + w/2, -.34, -.225, [f, 3.9], [f + .3, 4.05], 'HeroPaint', WOOD); m.box([x - w/2 - .55, x + w/2 + .05], [x - w/2 - .05, x + w/2 + .55], .0, .34, TER, 5.0, 'HeroStone', S*1.03); m.box(x - w/2 - .8, x + w/2 + .8, .0, .60, 5.0, 5.28, 'HeroStone', S*1.05)
    # a plain shield over the door
    P = [(-.62, 1.5), (-.62, .55), (-.45, .22), (0., -.05), (.45, .22), (.62, .55), (.62, 1.5)]; m.plate([(x + u, 14.65 + v) for u, v in P], .0, .22, 'HeroStone', S*1.05); m.plate([(x + u*.78, 14.80 + v*.80) for u, v in P], .20, .28, 'HeroStone', S*.93); m.disc(x, 15.45, .24, .26, .33, 'HeroStone', S*1.06, 16)
    for x0, z in ((-W + a, 1), (W - a, 0)):                                    # the short sides of the two blocks
        q = Side((x0, -D), (x0, -D + BACK)) if z else Side((x0, -D + BACK), (x0, -D)); u = (.451, q.L) if z else (0., q.L - .451); q.box(*u, -.45, .0, FOOT, TOP - .5, 'HeroStone', S*.96); q.box(.0, q.L, .0, .14, FOOT, TER + .6, 'HeroStone', S*.93); rough(q, .0, q.L, TER + .62, LEDGE - .04)


def sides():
    s = Side((-W, D), (-W, -D)); L = s.L; n = 4; a = WING; g = (L - .0)/4
    for i in range(n):
        u0 = i*g; C = [u0 + g*k for k in (.13, .37, .63, .87)]; p, q = u0, (u0 + g if i < n - 1 else L - .451); wall_part(s, p, q, C, arch=(u0 + g/2, 5.4) if i in (0, 3) else None); attic(s, p, q, (C[0], C[3]) if i in (0, 3) else C, arches=(u0 + g/2,) if i in (0, 3) else ()); V = (.45, g*.25, g*.75, g - .45) if i in (0, 3) else (.45, g*.25, g*.5, g*.75, g - .45)
        [pilaster(s, u0 + v) for v in V]; [pilaster(s, u0 + v, z0=CORN + .35, z1=TOP - .5, o=.14) for v in V]
    brackets(s, .0, L)
    for s, n, u0, u1 in ((Side((W, -D), (W, D)), 16, .451, 2*D), (Side((W, D), (-W, D)), 11, .451, 2*W - .451)):
        g = s.L/n; C = [(i + .5)*g for i in range(n)]; wall_part(s, u0, u1, C, rich=False); attic(s, u0, u1, C); brackets(s, .0, s.L, 1.4)
    x0, x1, y0, y1 = YARD
    for p, q in (((x0, y0), (x0, y1)), ((x0, y1), (x1, y1)), ((x1, y1), (x1, y0)), ((x1, y0), (x0, y0))):
        s = Side(p, q); n = round(s.L/3.2); H = [((i + .5)*s.L/n, WIN, f, e, None) for i in range(n) for f, e in ROWS + (HIGH,)]; t.wall(s, -.003, s.L + .003, TER, TOP - .97, H, tone=S*.88); [t.window(s, q, split=(2, 1), o=-.22, tone=WOOD) for q in H]


def crown():
    w = W - WING; P = [(W, D), (-W, D), (-W, -D), (-w, -D), (-w, -D + BACK), (w, -D + BACK), (w, -D), (W, -D), (W, D)]; e = [(W, .0)] + P[0:1]
    way = [(W, 0.)] + P[:-1] + [(W, 0.)]
    for z, prof, k in ((LEDGE - .06, BELT, 1.), (CORN - .54, CORNICE, 1.), (TOP - .62, CORNICE, .8)): t.ledge(way, z, prof=prof, deep=k, high=k if k < 1 else 1., tone=S*1.03)
    for i in range(8):
        s = Side(P[i], P[i + 1]); inner = i in (3, 5); s.box(.0 if inner else .04, s.L - .0 if inner else s.L - .04, -.42 - .003*i, -.03, TOP - .52, TOP + .62 - .004*i, 'HeroStone', S*.98)
    x0, x1, y0, y1 = YARD; b.box([-W + .46, x1 + .3, x0 - .3, x0 - .3], [x0 - .3, W - .46, x1 + .3, x1 + .3], [-D + .46, -D + .46, -D + BACK + .46, y1 + .3], [D - .46, D - .46, y0 - .3, D - .46], TOP - .9, TOP - .5, 'HeroRoof', (.25, .235, .22)); b.box([x0 - .4, x1, x0, x0], [x0, x1 + .4, x1, x1], [y0 - .4, y0 - .4, y0 - .4, y1], [y1 + .4, y1 + .4, y0, y1 + .4], TOP - .95, TOP - .15, 'HeroStone', S*.9); b.box(x0 - .1, x1 + .1, y0 - .1, y1 + .1, TER - .4, TER, 'HeroStep', (.24, .235, .22))
    b.box([-14., 11.], [-10.5, 14.], [-6., 6.], [-2., 9.], TOP - .6, TOP + 1.7, 'HeroStone', S*.85)


def lamp(x, y, z):
    """A lamp pillar: a stone block with shields, a round shaft in an iron cup, a ring with six white balls and one on top."""
    s = Side((x - .8, y - .8), (x + .8, y - .8)); b.box(x - .88, x + .88, y - .88, y + .88, z - .3, z + .26, 'HeroStone', S*1.02); b.box(x - .78, x + .78, y - .78, y + .78, z + .26, z + 1.95, 'HeroStone', S*1.0); b.box(x - .92, x + .92, y - .92, y + .92, z + 1.95, z + 2.12, 'HeroStone', S*1.05); b.prism([(x - .7, y - .7), (x + .7, y - .7), (x + .7, y + .7), (x - .7, y + .7)], z + 2.12, z + 2.34, 'HeroStone', S)
    for i in range(4):
        n = [(0, -1), (1, 0), (0, 1), (-1, 0)][i]; r = (-n[1], n[0]); q = Side((x + n[0]*.78 - r[0]*.8, y + n[1]*.78 - r[1]*.8), (x + n[0]*.78 + r[0]*.8, y + n[1]*.78 + r[1]*.8)); P = [(-.40, 1.42), (-.40, .75), (-.28, .50), (0., .30), (.28, .50), (.40, .75), (.40, 1.42), (0., 1.52)]; q.plate([(.8 + u, z + .12 + v) for u, v in P], -.02, .09, 'HeroStone', S*1.06); q.disc(.8, z + 1.12, .16, .07, .13, 'HeroStone', S*.95, 12)
    t.turn((x, y), [(.0, z + 2.3), (.52, z + 2.3), (.56, z + 2.45), (.44, z + 2.62), (.58, z + 3.15), (.50, z + 3.4), (.38, z + 3.42), (.0, z + 3.42)], 'HeroMetal', (.045, .040, .030), 14); t.turn((x, y), [(.36, z + 3.3), (.34, z + 5.6), (.40, z + 5.66), (.40, z + 5.8), (.0, z + 5.8)], 'HeroStone', S*1.02, 16); t.turn((x, y), [(.0, z + 5.78), (.30, z + 5.78), (.52, z + 6.1), (.30, z + 6.3), (.16, z + 6.45), (.14, z + 7.35), (.24, z + 7.45), (.0, z + 7.5)], 'HeroMetal', (.045, .040, .030), 12)
    A = np.arange(13)*tau/12; ring = np.column_stack([x + .82*np.cos(A), y + .82*np.sin(A), np.full(13, z + 6.12)]); b.bars(ring[:-1], ring[1:], .10, .13, 'HeroMetal', (.045, .040, .030)); V = np.arange(6)*tau/6; e = np.column_stack([x + .82*np.cos(V), y + .82*np.sin(V)])
    b.bars(np.column_stack([np.full(6, x), np.full(6, y), np.full(6, z + 6.05)]), np.column_stack([e, np.full(6, z + 6.12)]), .07, .07, 'HeroMetal', (.045, .040, .030)); [t.turn(p, [(.0, z + 6.15), (.09, z + 6.15), (.12, z + 6.32), (.20, z + 6.42), (.23, z + 6.6), (.18, z + 6.78), (.07, z + 6.88), (.05, z + 6.97), (.0, z + 7.0)], 'Lamp', (.80, .79, .75), 10) for p in e]; t.turn((x, y), [(.0, z + 7.45), (.10, z + 7.45), (.22, z + 7.6), (.25, z + 7.8), (.19, z + 8.0), (.07, z + 8.1), (.0, z + 8.2)], 'Lamp', (.80, .79, .75), 10)


def terrace():
    """The red granite wall, the hedge on it, the wide steps and the four lamps."""
    q = 5.9; X = W + 1.2; b.box([-X, q], [-q, X], OUT, -D + .3, FOOT, TER, 'HeroStep', GRANITE); b.box(-q - .01, q + .01, -D - 2.6, -D + BACK + .3, FOOT, TER - .003, 'HeroStep', STEP*1.02)
    for x0, x1 in ((-X, -q), (q, X)):
        P = [(x0, OUT), (x1, OUT), (x1, -D - 2.6), (x0, -D - .3)]; k = [Side((x0, OUT), (x1, OUT)), Side((x1, OUT), (x1, -D - .5)), Side((x0, -D - .5), (x0, OUT))]
        for i, s in enumerate(k):
            n = max(1, round(s.L/2.1)); u = np.linspace(0, s.L, n + 1); s.box(u[:-1] + .008, u[1:] - .008, .0, .035, .02, .95, 'HeroStep', GRANITE*(1 + t.dice.normal(0, .06, n))[:, None]); s.box(u[:-1] + .008, u[1:] - .008, .0, .035, .97, TER - .02, 'HeroStep', GRANITE*(1 + t.dice.normal(0, .06, n))[:, None]); s.box(-.0, s.L, -.4, .07 + .003*i, TER + .001*i, TER + .10 + .002*i, 'HeroStep', GRANITE*.85)
        a, c = (x0 + 1.9, x1 - 1.9); n = 130; u = np.linspace(a, c, n + 1); d = t.dice; b.box(u[:-1], u[1:], OUT + .32 + d.uniform(-.05, .05, n), OUT + 1.15 + d.uniform(-.06, .06, n), TER, TER + .72 + d.uniform(-.035, .035, n), 'HeroLeaf', HEDGE*(1 + d.normal(0, .16, n))[:, None])
        [lamp(v, OUT + .98, TER + .1) for v in (x0 + .98, x1 - .98)]
    n = 10; h_ = TER/n; k = np.arange(n - 1); y1 = -D - 2.6; b.box(-q - .02, q + .02, y1 - .36*(k + 1), y1 - .36*k + .01, FOOT, TER - h_*(k + 1), 'HeroStep', (STEP*(1 - .03*(k % 2))[:, None]))


def fence():
    """Iron panels between square posts on a stone wall that climbs with the side street; cast swags and small shields in turn."""
    n = 9; Y = np.linspace(-D + 1.5, D - .5, n + 1)
    for i in range(n):
        s = Side((FENCE, Y[i + 1]), (FENCE, Y[i])); L = s.L; z = .85 + .28*i; s.box(.0, L, -.42, .0, FOOT, z, 'HeroStone', S*.88); s.box(-.0, L, -.50, .08, z, z + .13, 'HeroStone', S*1.0); z += .13; s.box([L - .17], [L + .17], -.38, -.04, z, z + 2.55, 'HeroPaint', IRON); s.box(L - .24, L + .24, -.45, .03, [z, z + 2.55], [z + .10, z + 2.66], 'HeroPaint', IRON); m = L/2; s.box(m - .06, m + .06, -.27, -.15, z, z + 2.35, 'HeroPaint', IRON)
        x = np.linspace(.2, L - .3, 29); s.box(x - .013, x + .013, -.223, -.197, z + .05, z + 2.2 + .12*(np.arange(29) % 2), 'HeroPaint', IRON, skip=(0,)); s.box(.0, L - .17, -.24, -.18, [z + .08, z + .62, z + 2.05], [z + .13, z + .67, z + 2.10], 'HeroPaint', IRON)
        for j, v in enumerate((x[:-1] + x[1:])[::2]/2): r = .125; e = np.linspace(0, tau, 9)[:-1]; b.bars([(*s.at(v + r*cos(w), -.21), z + .37 + r*1.5*sin(w)) for w in e], [(*s.at(v + r*cos(w), -.21), z + .37 + r*1.5*sin(w)) for w in np.roll(e, -1)], .035, .03, 'HeroPaint', IRON)
        for j, v in enumerate((L*.25, L*.75)):
            if (i + j) % 2: e = np.linspace(pi, tau, 9); p = [(v + .52*cos(w), z + 1.72 + .42*sin(w)) for w in e]; r = [(v + .52*cos(w), z + 1.76 + .22*sin(w)) for w in e[::-1]]; s.plate(p + r, -.195, -.10, 'HeroPaint', IRON*1.3); s.box([v - .60, v + .44], [v - .44, v + .60], -.195, -.11, z + 1.42, z + 1.86, 'HeroPaint', IRON*1.3)
            else: s.plate([(v - .17, z + 1.75), (v - .17, z + 1.45), (v, z + 1.18), (v + .17, z + 1.45), (v + .17, z + 1.75)], -.195, -.12, 'HeroPaint', IRON*1.3)


def lay():
    t.dice = np.random.default_rng(46); t.STONE = S; t.FRAME = WOOD; h.plain_panes(((.036, .036, .034), (.028, .030, .030), (.055, .050, .044))); front(); sides(); crown(); terrace(); fence()


def hull():
    mason.hull.clear(); w = W - WING; mason.hull_box(-W, W, -D + BACK, D, FOOT, TOP + .5); mason.hull_box(-W, -w, -D, -D + BACK, FOOT, TOP + .5); mason.hull_box(w, W, -D, -D + BACK, FOOT, TOP + .5); X = W + 1.2; [mason.hull_box(p, q, OUT, -D, FOOT, TER + .1) for p, q in ((-X, -5.9), (5.9, X))]; mason.hull_box(-5.9, 5.9, -D - 5.6, -D + BACK, FOOT, .5); mason.hull_box(-5.9, 5.9, -D - 3.6, -D + BACK, .5, TER)
    n = 3; Y = np.linspace(-D + 1.5, D - .5, 10); [mason.hull_box(FENCE, FENCE + .5, Y[i], Y[i + 3], FOOT, 3.4 + .28*i) for i in (0, 3, 6)]
