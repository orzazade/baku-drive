"""Two blocks of flats of dark red brick, Samad Vurgun street, one the mirror of the other, joined by a low row of shops: a foot of cream stone with a food market, French windows with iron rails, balconies of cream stone in upright strips, a round balcony at each outer corner.
x along Samad Vurgun street (to the south), y to the back (east), z up from the pavement. Parts from kit/highflats.py and kit/stately.py."""
import numpy as np
import mason, bodies as b, stately as t, highflats as h
from faced import Side, lin

X0, X1, YF, YB, NOTCH = 8.0, 49.1, -15.0, 19.3, 3.6                # inner end, outer end, front, rear, side of the cut corner; ways 382238773 and 382238774
FOOT, SHOP, HIGH, N = -3.3, 5.0, 3.2, 14
EAVE = SHOP + N*HIGH; TOP = EAVE + 1.0; Z = SHOP + np.arange(N)*HIGH; OPEN = HIGH - .34
t.STONE = lin('ddd3bd')*.84; t.FRAME = np.array([.66, .67, .67]); S = t.STONE; RED, WALL, IRON, DARK, GRANITE, GREEN = np.array([.215, .066, .050]), lin('ddd2ae')*.82, np.array([.035, .035, .038]), np.array([.03, .03, .032]), np.array([.20, .19, .18]), np.array([.055, .33, .095])
# corners of the south block against the clock, for each side what stands on it: (W window, F French window with a rail, B balcony with its width), metres from the side's first corner
BLOCK = [((X0, YF), [('F', 2.4), ('W', 6.8), ('B', 12.65, 6.9, 1), ('F', 18.2), ('F', 22.5), ('B', 28.05, 6.9, 0), ('W', 34.3)]), ((X1 - NOTCH, YF), []), ((X1 - NOTCH, YF + NOTCH), []),
         ((X1, YF + NOTCH), [('W', 2.8), ('B', 8.1, 6.0, 0), ('W', 13.0), ('W', 16.3), ('B', 20.3, 4.2, 0), ('F', 24.4), ('F', 28.0)]), ((X1, YB), [('F', 2.4), ('B', 7.6, 5.4, 0), ('W', 12.4), ('W', 15.6)]), ((31., YB), [('W', 3.4), ('W', 7.6), ('W', 11.6)]),
         ((31., 4.), [('W', 4.4)]), ((22.2, 4.), []), ((22.2, 10.7), [('W', 2.4), ('B', 7.1, 5.0, 0), ('W', 11.8)]), ((X0, 10.7), [('W', 2.6), ('W', 6.4), ('W', 10.4), ('B', 15.6, 4.8, 0), ('W', 21.0)])]
BAYS = [(.5, 4.4, ''), (5.4, 9.2, ''), (10.2, 12.4, ''), (13.4, 16.0, ''), (17.0, 20.4, 'S'), (21.4, 24.4, 'G'), (25.4, 30.6, 'S'), (31.6, 36.9, '')]          # shops of the front, metres from the inner end


def sides(sign):
    """The sides of the south block (1) or, turned over, of the north block (-1): (Side, things on it, is its first corner an outer one)."""
    P = [p for p, _ in BLOCK]; n = len(P); R = []
    for i in range(n):
        a, c = P[i], P[(i + 1) % n]; L = float(np.hypot(c[0] - a[0], c[1] - a[1])); it = BLOCK[i][1]
        if sign < 0: a, c = (-c[0], c[1]), (-a[0], a[1]); it = [(q[0], L - q[1], *q[2:]) for q in it]
        R.append((Side(a, c), it, i))
    m = len(R)
    def outer(j):
        s, q = R[j][0], R[j - 1][0] if sign > 0 else R[(j + 1) % m][0]; u, v = np.array(q.at(q.L, 0)) - np.array(q.at(0, 0)), np.array(s.at(s.L, 0)) - np.array(s.at(0, 0)); return u[0]*v[1] - u[1]*v[0] > 0
    return [(s, it, outer(j), i) for j, (s, it, i) in enumerate(R)]


def rail(s, m, w, z, high, o, n=9):
    """An iron rail before a French window."""
    x = np.linspace(m - w/2 + .02, m + w/2 - .02, n); s.box(m - w/2, m + w/2, o - .035, o, [z + .06, z + high - .04], [z + .09, z + high], 'HeroPaint', IRON); s.box(x - .011, x + .011, o - .029, o - .006, z + .02, z + high - .02, 'HeroPaint', IRON); s.box([m - w/2, m + w/2 - .03], [m - w/2 + .03, m + w/2], .05, o - .036, z + high - .04, z + high, 'HeroPaint', IRON)


def balcony(s, m, w, pier):
    """A strip of balconies: half sunk rooms, before them a parapet of cream stone with slanting ends and a thin rail on it."""
    e = .85; p = [(-w/2, 0.), (-w/2 + .28, e), (w/2 - .28, e), (w/2, 0.)]; path = [tuple(s.at(m + x, y)) for x, y in p]; flat = [tuple(s.at(m + x*.996, y*.985 + (.004 if y == 0 else 0))) for x, y in p]; hole = [(w*.25, 1.7, .10, 2.3), (w*.75, 1.7, .10, 2.3)]
    for z in Z:
        h.recess(s, m, w - .3, z, z + OPEN, 1.15, WALL, t.FRAME, hole if w > 4.5 else [(w*.48, 1.8, .10, 2.3)]); b.prism(flat, z - .22, z - .004, 'HeroPaint', S*.92, below=True); h.rim(path, z - .30, z + .84, -.13, 0., 'HeroStone', S, close=False); h.rim(path, z + .30, z + .32, -.02, .004, 'HeroPaint', S*.45, close=False)
        h.rim(path, z + 1.06, z + 1.10, -.085, -.045, 'HeroPaint', IRON, close=False); x = np.linspace(m - w/2 + .45, m + w/2 - .45, 5); s.box(x - .015, x + .015, e - .08, e - .05, z + .83, z + 1.07, 'HeroPaint', IRON)
        if pier: s.box(m - .45, m + .45, -1.14, -.02, z - .003, z + OPEN + .003, 'HeroStone', RED)
        if t.dice.random() < .25: h.cooler(s.part(m - w/2, m + w/2, -1.15), w*.5 + (.9 if pier else 0), z + 1.95)


def corner(sign):
    """The round balconies at the outer corner."""
    xa, ya, e = X1 - NOTCH, YF + NOTCH, .55; A, B, C, D = (xa, YF), (xa, YF - e), (X1 + e, YF - e), (X1 + e, ya); p = [(xa, YF + .004), (xa + .25, YF - e)] + h.corner((xa + .25, YF - e), C, (X1 + e, ya - .25), 2.3, 7) + [(X1 + e, ya - .25), (X1 - .004, ya)]
    if sign < 0: p = [(-x, y) for x, y in p[::-1]]
    q = [(sign*(xa - .1), ya + .1)]; k = np.array((sign*(X1 - 1.6), YF + 1.6)); flat = [tuple(k + (np.array(v) - k)*.993) for v in p] + q
    for z in np.append(Z, EAVE):
        b.prism(flat, z - .30, z - .004, 'HeroPaint', S*.92, below=True)
        if z < EAVE: h.rim(p, z - .34, z + .84, -.13, 0., 'HeroStone', S, close=False); h.rim(p, z + .30, z + .32, -.02, .004, 'HeroPaint', S*.45, close=False); h.rim(p, z + 1.06, z + 1.10, -.085, -.045, 'HeroPaint', IRON, close=False)
        else: h.rim(p, z - .34, TOP + .008, -.13, 0., 'HeroStone', S, close=False)


def flats(sign):
    for s, things, outer, i in sides(sign):
        a = .45 if outer else 0.; H, L = [], s.L; cream = i in (1, 2)
        for k, m, *w in things:
            for z in Z:
                low = z == Z[0] or k == 'W'; H.append((m, w[0] - .3, z, z + OPEN, None) if k == 'B' else (m, 1.65, z + .85, z + 2.45, None) if low else (m, 1.65, z + .22, z + 2.45, None))
        if cream: H = [(L/2 + .1, 1.5, z + .10, z + 2.3, None) for z in Z]
        t.wall(s, a, L, SHOP, EAVE - HIGH, [q for q in H if q[2] < EAVE - HIGH], tone=WALL if cream else RED); t.wall(s, a, L, EAVE - HIGH, EAVE, [q for q in H if q[2] > EAVE - HIGH - .01], tone=WALL if cream else S)
        for q in H:
            if not cream and q[1] > 2.: continue
            tall = q[3] - q[2] > 2.; t.window(s, q, split=(3, 1) if not tall else (2, 1), o=-.16)
            if cream: continue
            t.surround(s, q, .17, .05, tone=S, key=False, foot=False); s.box(q[0] - 1.02, q[0] + 1.02, -.1, .10 if not tall else .30, q[2] - (.17 if not tall else .20), q[2] - .004, 'HeroStone', S)
            if tall: rail(s, q[0], 1.95, q[2], .95, .27)
        for k, m, *w in things:
            if k == 'B': balcony(s, m, *w)
        if i not in (1, 2): s.box(a - .45 if outer else 0., L, -.42, -.004, EAVE + .001, TOP - .1, 'HeroStone', S) if i % 2 else s.box(.42 if outer else 0., L - .42, -.42, -.004, EAVE + .001, TOP - .1, 'HeroStone', S)
    P = [p for p, _ in BLOCK]; P = P if sign > 0 else [(-x, y) for x, y in P[::-1]]
    roof = [p for p in P]; b.prism(h.grown(roof, -.3), EAVE - .1, EAVE + .1, 'HeroPaint', lin('8d8a84')*.6); C = [q for q, (_, i) in zip(P + [P[0]], enumerate(P + [P[0]]))]
    for s, _, outer, i in sides(sign):
        if i in (1, 2): continue
        t.moulding(s, -.18 if outer or i in (0, 3) else .02, s.L + .18 if i not in (4, 7) else s.L, TOP - .45 + .004*(i % 2), prof=[(0, 0), (.06, .02), (.06, .12), (.22, .24), (.22, .34), (0, .36)]); s.box(-.05 + .004*(i % 2), s.L + .05 - .004*(i % 2), -.46, .05 + .003*(i % 2), TOP - .10 - .003*(i % 2), TOP + .003*(i % 2), 'HeroStone', S*.95)
    for x0, x1, y0, y1, z in ((14., 20., -8., 1., 3.2), (36., 43., -6., 8., 3.4)): x0, x1 = sorted((sign*x0, sign*x1)); b.box(x0, x1, y0, y1, EAVE + .05, EAVE + z, 'HeroStone', RED); b.box(x0 - .15, x1 + .15, y0 - .15, y1 + .15, EAVE + z, EAVE + z + .16, 'HeroPaint', lin('8d8a84')*.6)


def shop(s, u0, u1, kind, top=4.1, o=-.42):
    """High glass of a shop with dark bars; S: a green sign board over the doors, G: a green upright panel."""
    f = .35; s.box(u0, u1, o - .06, o, f, top, 'Glass', (.045, .052, .055)); n = max(2, round((u1 - u0)/1.5)); x = np.linspace(u0, u1, n + 1); s.box(np.maximum(x - .035, u0), np.minimum(x + .035, u1), o - .02, o + .05, f, top, 'HeroPaint', IRON); s.box(u0, u1, o - .02, o + .045, [f, 2.75, top - .07], [f + .08, 2.82, top], 'HeroPaint', IRON); s.box(u0, u1, o - .1, .03, FOOT, f, 'HeroStep', GRANITE)
    if kind == 'S': s.box(u0 + .02, u1 - .02, o + .06, -.12, 2.9, top - .03, 'HeroPaint', GREEN)
    if kind == 'G': s.box(u0 + .1, u0 + 1.1, o + .055, o + .09, f + .1, top - .1, 'HeroPaint', GREEN)


def foot(sign):
    for s, _, outer, i in sides(sign):
        L = s.L; a = .45 if outer else 0.
        if i == 0:
            B = BAYS if sign > 0 else [(L - c, L - a_, k) for a_, c, k in BAYS[::-1]]; t.wall(s, a, L, FOOT, SHOP, [((p + q)/2, q - p, FOOT, 4.1, None) for p, q, _ in B]); [shop(s, p, q, k) for p, q, k in B]
        elif i in (1, 2): t.wall(s, a, L, FOOT, SHOP, [(L/2, 2.2, FOOT, 4.1, None)]); shop(s, L/2 - 1.1, L/2 + 1.1, '')
        elif i == 3: B = [((j + .5)*(L - .6)/7 + .5, 3.2) for j in range(7)] if sign > 0 else [(L - (j + .5)*(L - .6)/7 - .5, 3.2) for j in range(7)]; t.wall(s, a, L, FOOT, SHOP, [(m, w, FOOT, 4.1, None) for m, w in B]); [shop(s, m - w/2, m + w/2, '') for m, w in B]
        else: n = max(1, int(L/4.5)); B = [((j + .5)*L/n, 1.6, 1.3, 3.4, None) for j in range(n)]; t.wall(s, a, L, FOOT, SHOP, B); [t.window(s, q, split=(2, 1), o=-.16) for q in B]
        if i not in (1, 2): s.box(a - .45 if outer else 0., L, .0, .06, 4.25, SHOP + .10, 'HeroStone', S) if not outer else s.box(-.055, L, .0, .06, 4.25, SHOP + .10, 'HeroStone', S); s.box(-.09 if outer else 0., L, .0, .12, SHOP + .098, SHOP + .20, 'HeroStone', S*.95)
    x = sign*(X1 - .7); t.turn((x, YF + .7), [(.0, FOOT), (.42, FOOT), (.42, SHOP - .3), (.0, SHOP - .3)], 'HeroStone', S, 20); q = sorted((sign*(X1 - NOTCH), sign*X1)); b.box(q[0], q[1], YF, YF + NOTCH, FOOT, .34, 'HeroStep', GRANITE)
    for k in (1, 2): b.box(q[0] - (.3*k if sign < 0 else 0), q[1] + (.3*k if sign > 0 else 0), YF - .3*k, YF + NOTCH - .005*k, FOOT, .34 - .115*k, 'HeroStep', GRANITE)
    p = [(X1 - NOTCH, YF - .02), (X1 - 1.2, YF - .02), (X1 + .02, YF + 1.2), (X1 + .02, YF + NOTCH)]; p = p if sign > 0 else [(-x, y) for x, y in p[::-1]]; q = [(sign*(X1 - NOTCH - .1), YF + NOTCH + .1)]; b.prism(p + q, 4.2, SHOP - .3, 'HeroStone', S, below=True)


def link():
    """The low row of shops between the blocks: an entrance hall and an iron gate to the yard."""
    s = Side((-X0, YF + .3), (X0, YF + .3)); L = s.L; y = 8.5; B = [(2.9, 4.6, FOOT, 4.1, None), (7.9, 2.9, FOOT, 3.6, None), (12.7, 5.0, FOOT, 4.1, None)]; t.wall(s, .003, L - .003, FOOT, 5.0, B); shop(s, .6, 5.2, ''); shop(s, 10.2, 15.2, 'G')
    m = 7.9; x = np.linspace(m - 1.42, m + 1.42, 12); s.box(x - .025, x + .025, -.30, -.25, .05, 3.6, 'HeroPaint', RED*.6); s.box(m - 1.45, m + 1.45, -.31, -.24, [.1, 1.4, 2.5, 3.5], [.17, 1.47, 2.57, 3.6], 'HeroPaint', RED*.6); s.box(m - 1.45, m + 1.45, -3.4, -3.3, FOOT, 3.62, 'HeroPaint', DARK); s.box(m - 1.45, m + 1.45, -3.4, .03, FOOT, .05, 'HeroStep', GRANITE); s.box([m - 1.55, m + 1.45], [m - 1.45, m + 1.55], -3.4, -.44, FOOT, 3.7, 'HeroStone', S*.8); s.box(m - 1.5, m + 1.5, -3.4, -.44, 3.6, 3.7, 'HeroPaint', S*.8)
    s.box(.003, L - .003, 0., .10, 4.25, 4.40, 'HeroStone', S*.95); s.box(.003, L - .003, -.4, .12, 5.0, 5.14, 'HeroStone', S*.95); s.box(.003, L - .003, -.35, .02, 5.13, 5.95, 'HeroStone', S); s.box(.003, L - .003, -.4, .07, 5.94, 6.06, 'HeroStone', S*.95); b.box(-X0 + .003, X0 - .003, YF + .7, YF + y - .46, 4.8, 5.06, 'HeroPaint', lin('8d8a84')*.6); q = Side((X0, YF + y), (-X0, YF + y)); H = [(3.5, 2., 1., 3.2, None), (12.5, 2., 1., 3.2, None)]; t.wall(q, .003, L - .003, FOOT, 5.3, H, tone=WALL); [t.window(q, k, split=(2, 1), o=-.16) for k in H]


def lay():
    t.dice = np.random.default_rng(81); h.plain_panes(((.055, .070, .080), (.040, .052, .060), (.080, .098, .108))); link()
    for sign in (1, -1): flats(sign); corner(sign); foot(sign)


def hull():
    mason.hull.clear()
    for k in (1, -1):
        f = lambda P: P if k > 0 else [(-x, y) for x, y in P[::-1]]; mason.hull_prism(f([(X0, YF), (X1 - 1.6, YF), (X1, YF + 1.6), (X1, 4.), (X0, 4.)]), FOOT, TOP); mason.hull_prism(f([(X0, 4.), (22.2, 4.), (22.2, 10.7), (X0, 10.7)]), FOOT, TOP); mason.hull_prism(f([(31., 4.), (X1, 4.), (X1, YB), (31., YB)]), FOOT, TOP)
    mason.hull_box(-X0, X0, YF + .3, YF + 8.5, FOOT, 6.)
