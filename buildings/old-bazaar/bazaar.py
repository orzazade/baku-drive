"""The site of the old bazaar west of the Maiden Tower: a sunken court with pointed arcades and carved graves, the bath house of Haji Bani with its domes, the ruins in front of them,
the terrace with the cafe roof, stairs, fences, and the blank stone house at the north-east. x east, y north, z over the zero of the Maiden Tower (17.7 below the game's zero)."""
import lane as L, land
from lane import *
OX, OY = -490., -408.                           # where the model's zero lies, metres of the game
def q(x, y): return (x - OX, y - OY)
def G(x, y): return float(land.height(x + OX, y + OY)) + 17.7       # the game's ground, model metres
COURT, PATH, ROOF, ARC = -1.10, -1.30, 3.42, 3.30
C3, C0, C1, C2 = q(-488., -413.2), q(-499.6, -400.3), q(-487.7, -393.4), q(-481.6, -405.2)        # the court: south corner, west, north, east
DEEP = 2.05                                     # the walk behind the arches
A = q(-495.2, -426.7); PL, PR, T = q(-494.9, -427.25), q(-492.35, -423.6), q(-489., -417.1)      # corner of the two-storey house, portal, corner of the wall
unit = lambda v: np.array(v, float)/np.linalg.norm(v)
nsw = unit((C3[1] - C0[1], C0[0] - C3[0])); nsw = -nsw if nsw@np.array([-1, -1]) < 0 else nsw                      # out of the court, behind the south-west arcade
nnw = unit((C1[1] - C0[1], C0[0] - C1[0])); nnw = -nnw if nnw@np.array([-1, 1]) < 0 else nnw
def meet(a, d, b, e): M = np.array([d, -np.array(e)]).T; s = np.linalg.solve(M, np.array(b) - np.array(a)); return tuple(np.array(a) + np.array(d)*s[0])
B3, B1 = tuple(np.array(C3) + nsw*DEEP), tuple(np.array(C1) + nnw*DEEP); B0 = meet(B3, np.array(C0) - C3, B1, np.array(C0) - C1)          # the back wall
# what the map must cut out of the ground: this outline, a hand inside the walls that hold the street
CUT = [q(*v) for v in ((-517.5, -418.5), (-516.7, -420.9), (-495.2, -426.7), (-493.6, -429.2), (-484., -434.3), (-480., -432.), (-474., -422.), (-463.6, -427.4), (-462.6, -412.), (-466.5, -403.4), (-474.6, -400.4))] + [q(-480.9, -405.8), q(-489.2, -390.2), q(-504.4, -398.2), q(-508.3, -404.2), q(-516.8, -409.8)]

def arcade():
    """Pointed arches on eight-sided columns, over a low wall one can sit on; carved stones hang on the rubble behind."""
    r = np.random.default_rng(4); sill = COURT + .62; spring, apex = COURT + 2.55, COURT + 3.62
    for k, (a, b, n) in enumerate(((C3, C0, 11), (C0, C1, 9))):
        ln = np.hypot(b[0] - a[0], b[1] - a[1]); s = ln/n
        p.arcade(a, b, 0., n, s - .36, spring, apex, ARC, .42, .125, 'smooth', 20 + k, foot=sill, framed=False, longer=(0, 0))
        with side(a, b): m.box(0, ln, -.62, .06, COURT - .6, sill - .10, tone=SAND*.8, bevel=0); [m.box(ln*i/14 + .003, ln*(i + 1)/14 - .003, -.66, .10, sill - .11, sill + .003, tone=SAND*(1 + r.normal(0, .05)), bevel=.012) for i in range(14)]
        na = (nsw, nnw)[k]; e, f = np.array(a) + na*DEEP, np.array(b) + na*DEEP; e, f = (B3, B0) if k == 0 else (B0, B1)
        # the wall behind: rubble of all sizes, laid by hand
        fv = unit(np.array(e) - f); L_ = np.hypot(*(np.array(e) - f)); rough([e, f, tuple(np.array(f) + na*.5), tuple(np.array(e) + na*.5)], ARC + .12, ARC - COURT + .44, 30 + k, .21, (.22, .55), lidded=False)
        with side(e, f) as W:
            for i in range(n):
                if r.random() < .30: continue
                u = W*(i + .5)/n + r.normal(0, .12); w, h = r.uniform(.28, .5), r.uniform(.40, .8); z = COURT + 1.75 + r.normal(0, .12); t = GREY*r.uniform(.9, 1.15)
                O = [(u - w/2, z - h/2), (u + w/2, z - h/2 + r.uniform(-.1, .1)), (u + w/2, z + h/2 - r.uniform(0, .15)), (u + w*.1, z + h/2 + .1), (u - w/2, z + h/2 - r.uniform(0, .12))]; m.solid(O, .0, .10, tone=t); m.flat(m.shrink(O, .03), .104, 'HeroCarved', t, uv=(np.array(m.shrink(O, .03)) + r.random(2)*3)/.9)
                m.box(u - .16, u + .16, .30, .52, COURT + .66, COURT + .69, mat='HeroIron', tone=lin('6b5a3a'), bevel=.004)
        # walk and roof
        P = [C3, C0, B0, B3] if k == 0 else [C0, C1, B1, B0]; slabs(P, sill - .012, size=(.5, .9), row=(.5, .7), seed=41 + k, tint=.85); both = nsw + nnw; W_ = [tuple(np.array(v) + (both if v in (C0, B0) else na)*(.62 if i > 1 else .37)) for i, v in enumerate(P)]; slabs(W_, ARC + .26, size=(.6, 1.1), row=(.5, .75), seed=43 + k, tint=.93)
        with side(a, b): m.box(-.40 if k else -.02, ln + .02 if k else ln - .05, -.40, .05, ARC, ARC + .10, tone=SAND*.95, bevel=0); m.box(-.40 if k else -.03, ln + .03 if k else ln - .108, -.40, .11, ARC + .10, ARC + .268, tone=PALE*.93, bevel=.02); k or m.box(-.03, .12, -.412, -.008, spring - .01, ARC + .08, tone=SAND*.95, bevel=.004)
        if k == 0:
            with side(e, f) as W: m.box(-.60, W + .62, -.66, -.44, ARC - .3, ARC + .275, tone=PALE*.9, bevel=.012)
        lid(P, ARC - .012, SAND*.6, up=False)
    ashlar(C1, tuple(np.array(C1) + nnw*(DEEP + .5)), COURT - .6, ARC + .12, seed=27, drips=False); ashlar(tuple(np.array(C1) + nnw*(DEEP + .5) - unit(np.array(C1) - C0)*.3), tuple(np.array(C1) - unit(np.array(C1) - C0)*.3 + nnw*.40), sill - .1, ARC + .12, seed=28, drips=False)
    with side(C1, tuple(np.array(C1) + nnw*(DEEP + .5))) as W: m.box(.05, W - .02, -.285, -.02, COURT - .5, ARC + .1, tone=SAND*.8, bevel=0)
    # the open end towards the path: a pier of old stones and a beam
    t = unit(np.array(B3) - C3); o = unit(np.array(C0) - C3); c = np.array(B3); rough([tuple(c - t*.5), tuple(c - t*.5 + o*.45), tuple(c + t*.1 + o*.45), tuple(c + t*.1)][::-1], ARC - .36, ARC - PATH + .06, 51, .23, (.2, .42), lidded=False)
    with side(tuple(np.array(B3) + nsw*.60), C3) as W: m.box(-.02, W + .02, -.42, .014, ARC - .42, ARC + .02, tone=SAND*.96, bevel=.015); m.box(-.04, W + .04, -.46, .05, ARC + .02, ARC + .29, tone=PALE*.92, bevel=.02)
def court():
    """White gravel with strips and rings of paving stones, the graves on their slab, three groups of figures, a stone ball."""
    r = np.random.default_rng(6); O = [C3, C2, C1, C0]; lid(O, COURT - .03, lin('dcd8cf'))
    d1, d2 = unit(np.array(C0) - C3), unit(np.array(C1) - C0)
    def strip_(a, b, w):
        with side(a, b) as W:
            n = round(W/.42)
            for i in range(n): m.box(W*i/n + .03, W*(i + 1)/n - .03, -w/2, w/2, COURT - .1, COURT + .012, mat='HeroPave', tone=GREY*r.uniform(.75, .95), bevel=.012)
    c = np.array(C3); at_ = lambda u, v: tuple(c + d1*u + d2*v)
    strip_(at_(1., .75), at_(16.2, .75), .55); strip_(at_(1., 5.6), at_(15.6, 5.6), .55); strip_(at_(16.3, 1.), at_(16.3, 11.5), .55)
    # the slab with the graves
    P = [at_(2.2, 1.7), at_(2.2, 4.7), at_(13.4, 4.7), at_(13.4, 1.7)]; P = P if m.area(P) > 0 else P[::-1]; lid(P, COURT + .10, GREY*.95)
    for i in range(4):
        with side(P[i], P[(i + 1) % 4]) as W: m.box(0, W, -.05, 0., COURT - .2, COURT + .10, tone=GREY*.85, bevel=0)
    for i, (u, w, h, l) in enumerate(((3.1, .50, .52, 1.5), (4.6, .72, .95, 1.9), (6.0, .55, .60, 1.9), (7.4, .60, .72, 2.1), (8.8, .50, .45, 1.8), (10.2, .66, .80, 2.0), (11.6, .55, .5, 1.9))): grave(at_(u, 3.2 + r.normal(0, .08)), d2, w, h, l, i, GREY*r.uniform(.72, 1.0)); x, y = at_(u, 4.45); m.boxes([(x, -y, COURT + .15)], (.26, .20, .07), 'HeroStone', GOLD, .01)
    for k, (u, v, R) in enumerate(((14.2, 8.4, 1.15), (9.4, 8.9, 1.2), (4.6, 8.6, .95))):
        x, y = at_(u, v); m.turned(x, -y, [(R, COURT - .1), (R, COURT + .09), (R - .02, COURT + .11), (.002, COURT + .115)], 40, flat_sides=False, mat='HeroPave', tone=GREY*.95); n = 30
        for i in range(n):
            a = tau*i/n; rr = R + .62; b = R + .22; ps = [(x + cos(a + s*tau/n*.44)*z, y + sin(a + s*tau/n*.44)*z) for z, s in ((b, -1), (rr, -1), (rr, 1), (b, 1))]; ps = ps if m.area(ps) > 0 else ps[::-1]
            with m.at(0, 0): m.put('HeroPave', [(a_, -b_, COURT + .012) for a_, b_ in ps], [(0, 0, 1)]*4, m.quads(1), np.array(ps)/2.2, GREY*r.uniform(.72, .92))
        figures(k, x, y, COURT + .11)
def grave(c, d, w, h, l, k, tone):
    """A carved chest of stone: a stepped foot, sides with stars and script, a lid that rises like a roof on some."""
    a, b = np.array(c) - np.array(d)*l/2, np.array(c) + np.array(d)*l/2; z = COURT + .10
    with side(tuple(a), tuple(b), z) as W:
        for (x, y0, y1) in ((.10, 0, .10), (.05, .10, .17)): m.box(-x, W + x, -w/2 - x, w/2 + x, y0, y1, tone=tone*.95, bevel=.015)
        m.box(0, W, -w/2, w/2, .17, h, tone=tone, bevel=.012)
        if k % 3 == 1: m.box(-.04, W + .04, -w/2 - .04, w/2 + .04, h - .10, h, tone=tone, bevel=.015)
        if k % 3 == 0: m.solid([(.12, h), (W - .12, h), (W - .3, h + .15), (.3, h + .15)], -w*.32, w*.32, tone=tone)
    n = np.array([-d[1], d[0]])
    for s in (1, -1):
        e, f = (a, b) if s > 0 else (b, a); o = n*(-s)*(w/2); 
        with side(tuple(e + o), tuple(f + o), z) as W: P = m.rect(W/2, W - .10, .21, h - .12 if k % 3 == 1 else h - .05); m.flat(P, .004, 'HeroCarved', tone*1.05, uv=(np.array(P) + k*.37)/.45)
def figures(k, x, y, z):
    """Rams and a ring of standing stones, from clay; every one is a likeness."""
    import figure as F; t = np.array(SAND)*.85
    if k == 1:
        for a in (.4, 2.5, 4.4):
            cx, cy = x + cos(a)*.52, y + sin(a)*.52; h = a + 1.7; e = np.array([cos(h), -sin(h), 0]); s = np.array([-e[1], e[0], 0]); C = F.Clay((-.75, -.4, -.02), (.75, .4, .85), .03); C.add(F.limb((-.30, 0, .42), (.28, 0, .45), .19, .17), .05); C.add(F.limb((.28, 0, .48), (.44, 0, .66), .12, .10), .05); C.add(F.limb((.42, 0, .68), (.60, 0, .60), .10, .07), .04)
            for u in (-.28, .24):
                for v in (-.10, .10): C.add(F.limb((u, v, .34), (u, v, .0), .075, .07), .04)
            for v in (-.10, .10): [C.add(k_, .02) for k_ in F.bend([(.44, v, .74), (.34, v*1.4, .76), (.30, v*1.5, .64), (.40, v*1.5, .58)], .035)]
            V, f, N = skin_of(C); V = V@np.array([e, s, [0, 0, 1.]]) + [cx, -cy, z]; N = N@np.array([e, s, [0, 0, 1.]]); m.put('HeroStone', V, N, f, V[:, [0, 2]]/2.2, t*(.85 + .1*a/4))
    if k == 0:
        for a, r_, h in ((.3, .55, .9), (1.5, .5, 1.25), (2.7, .55, .75), (4., .5, 1.05), (5.2, .55, .8), (0, .05, 1.7)):
            cx, cy = x + cos(a)*r_, y + sin(a)*r_; C = F.Clay((-.35, -.3, -.02), (.35, .3, h + .15), .035); C.add(F.limb((0, 0, 0), (.02, 0, h*.62), .20, .17), .05); C.add(F.egg((.02, 0, h*.82), (.13, .13, .17)), .05)
            for v in (-.17, .17): [C.add(k_, .03) for k_ in F.bend([(.02, v, h*.60), (.10, v*1.1, h*.42), (.16, v*.4, h*.36)], .05)]
            V, f, N = skin_of(C); c, s = cos(a), -sin(a); R = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.]]); m.put('HeroStone', V@R + [cx, -cy, z], N@R, f, V[:, [0, 2]]/2.2, t*.95)
    if k == 2: m.turned(x, -y, [(.30, z - .02), (.46, z + .12), (.55, z + .34), (.52, z + .58), (.36, z + .78), (.14, z + .86), (.002, z + .87)], 22, flat_sides=False, mat='HeroStone', tone=t*.9)
def skin_of(C):
    o = C.skin(); V, f = np.asarray(o[0], float), np.asarray(o[1]); import figure as F; N = F.normals(V, f); return V, f, N

def bath():
    """The bath house of Haji Bani: only its front stands free; its roof lies level with the street behind and carries the domes."""
    d = unit(np.array(PR) - PL); out = np.array([d[1], -d[0]]); base = PATH; h = 3.62
    with side(PL, PR) as W:
        u = W/2; arch = m.point(u, 2.30, base, base + 3.55, 8, 52., .80); zs = fs.heights(base - .9, ROOF + .72, .28, .38, 61)
        fs.wall(0, W, base - .9, ROOF + .72, .55, [arch], zs=zs, look=look('smooth', 61), seed=61, bevel=.004, sink=.006); 
        p.around([tuple(v) for v in m.grow(arch, .0013)], [(0, -1.25), (0, .55)], 0., both=True, stone=.45); m.around(m.grow(arch, .10), [(0, 0), (.02, .03), (.10, .03), (.12, 0)], .55, stone=.5)
        dr = m.point(u, 1.05, base + .30, base + 2.15, 7, 52., .8); fs.wall(u - 1.5, u + 1.5, base - .3, base + 3.7, -.70, [dr], look=look('smooth', 62), seed=62, bevel=.004, sink=.006); m.around(dr, [(0, -.25), (0, .002)], -.70, stone=.5); a = np.array(m.grow(dr, .01)); m.flat([tuple(v) for v in a], -.93, 'HeroWood', WOODS[3], uv=np.stack([(a[:, 0] - u) + .5, a[:, 1]/2.4], 1))
        for z in (.55, 1.1, 1.6): m.box(u - .50, u + .50, -.93, -.905, base + z, base + z + .05, mat='HeroIron', tone=BLACK, bevel=0)
        m.box(u - 1.14, u + 1.14, -.71, .56, base - .5, base + .012, mat='HeroPave', tone=SAND*.85, bevel=.01); m.box(u - .7, u + .7, -.72, -.35, base, base + .30, tone=SAND*.9, bevel=.01)
        m.box(-.05, W + .05, -1.5, .63, ROOF + .72, ROOF + .88, tone=PALE*.92, bevel=.02); lamp_wall(.42, base + 2.6, .55); m.box(u + 1.5, u + 1.85, .55, .57, base + 1.5, base + 1.75, mat='HeroIron', tone=(.10, .11, .11), bevel=.004)
        for s, t_ in ((0, 1), (W, -1)):
            a_, b_ = np.array(PL) + d*s, np.array(PL) + d*s + out*.55
            ashlar(*((tuple(a_), tuple(b_)) if t_ > 0 else (tuple(b_), tuple(a_))), base - .9, ROOF + .72, seed=63, zs=zs, drips=False)
            c_ = a_ - out*1.4; ashlar(*((tuple(c_), tuple(a_)) if t_ > 0 else (tuple(a_), tuple(c_))), ROOF - .1, ROOF + .72, seed=64, drips=False)
    with side(PR, PL) as W: fs.wall(0, W, ROOF - .1, ROOF + .72, 1.4 - .0, look=look('smooth', 65), seed=65, bevel=.004, sink=.006)
    ashlar(PR, T, base - .9, ROOF + .03, [slot(3.2, base + 1.4, .55, 1.0)], seed=66, low=.30, high=.42, length=(.5, 1.05))
    B = tuple(np.array(B3) + unit(np.array(B0) - B3)*6.); e = tuple(np.array(T) + unit(np.array(C0) - C3)*7.5); ashlar(T, e, base - .9, ROOF + .03, seed=67, low=.30, high=.42, length=(.5, 1.0)); coping([PR, T, e], ROOF - .05, out=.06, high=.16, deep=.34, closed=False, inner=ROOF - .12)
    with side(PR, T) as W: bars([(.1, -.12, ROOF + .10), (W/2, -.12, ROOF + .10), (W - .1, -.12, ROOF + .10)], .55, True, .16)
    with side(T, e) as W: bars([(.1, -.12, ROOF + .10), (W/2, -.12, ROOF + .10), (W - .1, -.12, ROOF + .10)], .55, True, .16)
    with side(PR, T) as W: m.box(W*.62 - .2, W*.62 + .2, 0, .06, base - .5, ROOF - .1, tone=SAND*.97, bevel=.012)
    # the gap between the wall and the arcade: a gate, ivy, steps that nobody uses
    g0, g1 = np.array(T) + unit(np.array(C0) - C3)*1.2, np.array(B3) + unit(np.array(C0) - C3)*1.2; star_fence([tuple(g0), tuple(g1)], base, 2.0, 1.4)
    # roof: pale slabs, with lines; then the domes
    k = np.array(B0) + nsw*2.6; R = [q(-516.7, -420.7), A, tuple(np.array(PL) - out*.0), PR, T, e, q(-503.8, -403.6), q(-508.2, -404.4), q(-516.7, -410.)]
    for i, P in enumerate(([R[0], R[1], R[3], R[4], R[5]], [R[0], R[5], R[6], R[7], R[8]])): slabs(P if m.area(P) > 0 else P[::-1], ROOF - .02, size=(.45, .8), row=(.42, .6), seed=70 + i, tint=.95)
    ashlar(e, q(-503.8, -403.6), base - .9, ROOF + .05, seed=71, drips=False); coping([e, *R[6:], R[0], A], ROOF, out=.05, high=.14, deep=.3, closed=False, inner=ROOF - .12); [ashlar(a, b, ROOF - 1.3, ROOF + .05, seed=72 + i, drips=False) for i, (a, b) in enumerate(zip(R[6:] + R[:2], R[7:] + R[:3]))]
    for i, (x, y, r, l) in enumerate(DOMES): dome(*q(x, y), r, ROOF - .03, seed=80 + i, lantern=l)
    for i, (x, y) in enumerate(KNOBS): X, Y = q(x, y); m.turned(X, -Y, [(.26, ROOF - .05), (.26, ROOF + .22), (.20, ROOF + .30), (.16, ROOF + .42), (.09, ROOF + .52), (.002, ROOF + .54)], 12, flat_sides=False, tone=PALE*.93)
def slot(u, z0, w, h):
    def f(o): reveal(o, .12); m.flat(m.grow(o.poly, .004), -.12, 'HeroStone', SAND*.7)
    return Opening(u, z0, w, h, f)
DOMES = [(-496.0, -418.4, 2.75, True), (-502.6, -411.9, 2.2, True), (-492.3, -418.2, 1.35, True), (-496.2, -423.3, 1.05, True), (-508.6, -418.4, .95, True), (-506.9, -416.0, .95, True), (-505.6, -418.6, 1.0, True), (-503.9, -416.6, 1.1, True), (-506.6, -412.3, .95, True), (-503.9, -408.6, .75, True), (-501.4, -409.0, .95, True), (-500., -411.0, .95, True), (-499.0, -414.2, .95, True)]
KNOBS = [(-502.8, -406.0), (-499.6, -407.8), (-497.0, -413.0), (-501.5, -420.7), (-505.5, -407.6)]

def edge_walls():
    """What holds the street in the north and the square in the south, up to the game's ground and a parapet over it."""
    a, b = q(-508.4, -404.), q(-489.4, -389.9); w0 = np.array(B0) + nnw*.55; w1 = np.array(B1) + nnw*.55; n = 7
    P = [tuple(w0 - unit(w1 - w0)*4.5), tuple(w1 + unit(w1 - w0)*1.2)]; c = [np.array(P[0]) + (np.array(P[1]) - P[0])*i/n for i in range(n + 1)]; k = nnw*2.6
    for i in range(n):          # the wall between the roof of the arcade and the street climbs with the street
        u, v = c[i] + k + nnw*.004*(i % 2), c[i + 1] + k + nnw*.004*(i % 2); top = max(G(*u), G(*v)) + .62 + .006*(i % 2); ashlar(tuple(u), tuple(v), ARC - .9, top, seed=90 + i, low=.28, high=.40, drips=False, core=(-.02, -.02)); coping([tuple(u), tuple(v)], top, out=.05, high=.13, deep=.40, closed=False, inner=min(G(*u), G(*v)) - .4)
        with side(tuple(v), tuple(u)): fs.wall(0, float(np.hypot(*(v - u))), min(G(*u), G(*v)) - .4, top + .02, .36, look=look('smooth', 97), seed=97 + i, bevel=.004, sink=.006)
        with side(tuple(u), tuple(v)) as W: m.box(.02 if i else -.004, W - (.02 if i < n - 1 else -.004), -.352, -.010, ARC - .9, top - .006, tone=SAND*.8, bevel=0)
        m.turned((u + v)[0]/2, -(u + v)[1]/2, [(.08, top + .1), (.08, top + .42), (.06, top + .46), (.002, top + .48)], 12, flat_sides=False, mat='HeroIron', tone=(.06, .06, .06))
    O = [tuple(np.array(B0) + nnw*.3 - unit(w1 - w0)*4.5), tuple(np.array(B1) + nnw*.3 + unit(w1 - w0)*1.2), tuple(c[-1] + k), tuple(c[0] + k)]; slabs(O if m.area(O) > 0 else O[::-1], ARC + .235, size=(.6, 1.), row=(.5, .7), seed=98, tint=.95)
def block():
    """The blank stone house north-east of the court (OpenStreetMap w1416581099)."""
    P = [q(-481., -406.), q(-474.8, -393.2), q(-482.4, -384.8), q(-493.7, -391.4)]; top = 6.4; Z = fs.heights(COURT - .8, top, .29, .39, 101)
    for i in range(4):
        a, b = P[i], P[(i + 1) % 4]; W = np.hypot(b[0] - a[0], b[1] - a[1]); H = []
        if i in (1, 2): H = [win(W*f, 4.35, .9, 1.35, .12, 1, grille=True) for f in (.3, .7)] if i == 2 else [door(W*.5, G(*((np.array(a) + b)/2)) + .1, 1.2, 2.3, .2)]
        if i == 0: H = [slit_(W*f) for f in (.3, .55, .8)]
        ashlar(a, b, COURT - .8, top, H, seed=101 + i, zs=Z, length=(.4, .95))
    coping(P, top, out=.10, high=.22, deep=.4, closed=True, inner=top - .5); lid(P, top - .3, SAND*.8)
def slit_(u): return p.slit(u, 4.3, .8, .16)
def flights():
    """Stairs from the court up to the trees in the east, and from the square down to the path."""
    a = np.array(q(-482.2, -408.6)); d = unit((.84, .54)); top = G(*(a + d*7.6)); n = round((top - PATH)/.155); wide = 3.6; b = a + d*(n*.30); flight(tuple(a), tuple(b), wide, PATH, top, n, 0, seed=110); s = np.array([d[1], -d[0]])
    for k, off in ((0, .0), (1, -wide - .34)):
        u, v = (a + s*(.34 if k == 0 else -wide)), (b + s*(.34 if k == 0 else -wide)); g0, g1 = PATH, top
        with side(tuple(u), tuple(v)) as W: m.solid([(-.4, g0 - .9), (W + .5, g0 - .9), (W + .5, g1 + .55), (W, g1 + .55), (0, g0 + .62), (-.4, g0 + .62)], -.34, 0., tone=SAND*.93); m.tube([(-.2, -.17, g0 + .70), (W/2, -.17, (g0 + g1)/2 + .66), (W + .3, -.17, g1 + .63)], .05, 6, 'HeroIron', BLACK)
    a = np.array(q(-491.0, -431.2)); d = unit(np.array(PR) - PL)*-1; top = G(*(a)); n = round((top - PATH)/.155); d = unit(np.array(q(-491., -424.8)) - a); f = a; g = a + d*(n*.30); flight(tuple(g), tuple(f), 2.4, PATH, top, n, 0, seed=111); cheeks(g, f, PATH, top, 2.4)
    return a, g
def cheeks(a, b, z0, z1, wide):
    """Stone sides of a flight that climbs from a to b."""
    for s, e in ((.24, 0), (-wide, 1)):
        t = unit(np.array(b) - a); n = np.array([t[1], -t[0]]); u, v = np.array(a) + n*s - t*.2, np.array(b) + n*s
        with side(tuple(u), tuple(v)) as W: m.solid([(0, z0 - .9), (W, z0 - .9), (W, z1 + .16), (.2, z0 + .22), (0, z0 + .22)], -.24, 0., tone=SAND*.92)
def terrace():
    """The square's edge over the ruins: a wall of rubble, on it the cafe under a black steel roof; a booth of dark wood with a grey dome."""
    E = [q(-493.4, -429.4), q(-490.9, -430.9), q(-484., -434.4), q(-480., -432.1), q(-474., -422.1), q(-463.7, -427.5)]; low = -2.6
    for i, (a, b) in enumerate(zip(E[:-1], E[1:])):
        if i == 0: continue
        a, b = np.array(a), np.array(b); t = unit(b - a); W = np.hypot(*(b - a)); top = min(G(*a), G(*b)) - .02; o = np.array([-t[1], t[0]])          # the ruins lie to the left
        b = np.array(b) - unit(np.array(b) - a)*.02; rough([tuple(b), tuple(a), tuple(a - o*.5), tuple(b - o*.5)], top + .06, top - low, 120 + i, .23, (.25, .6))
    star_fence([tuple(np.array(v) + (0, -.25)) for v in E[1:]], lambda x, y: G(x, y) + .05, 1.0, 1.9)
    # cafe: a floor two steps up, a roof on four posts, tables
    c = np.array(q(-485.6, -437.6)); t = unit((.90, -.44)); u = np.array([-t[1], t[0]]); z = max(G(*(c + t*a + u*b)) for a in (-3, 3) for b in (-2, 2)) + .16; P = [tuple(c + t*a + u*b) for a, b in ((-3.4, -2.2), (3.4, -2.2), (3.4, 2.2), (-3.4, 2.2))]
    for i in range(4): plain_wall(P[i], P[(i + 1) % 4], z - 1.6, z, tone=SAND*.8)
    slabs(P, z, seed=130, tint=.8); star_fence([P[1], P[2], P[3], P[0]], z, .95, 1.8)
    for a in (-2.3, 2.3):
        v = c + t*a; m.boxes([(v[0], -v[1], z + 1.55)], (.14, .14, 3.1), 'HeroIron', STEEL, .01, turn=-atan2(t[1], t[0]))
        for b in (-1, 1): e = v + u*b*2.1; m.tube([(v[0], -v[1], z + 3.05), ((v + e)[0]/2, -(v + e)[1]/2, z + 2.95), (e[0], -e[1], z + 2.72)], .045, 6, 'HeroIron', STEEL); m.tube([(v[0], -v[1], z + 3.4), ((v + e)[0]/2, -(v + e)[1]/2, z + 3.08), (e[0], -e[1], z + 2.78)], .02, 5, 'HeroIron', STEEL)
    for b in (-1, 1):
        e = [c + t*a + u*b*w for a, w in ((-3.5, .06), (3.5, .06), (3.5, 2.5), (-3.5, 2.5))]; h = (2.98, 2.98, 2.66, 2.66); V = np.array([(v[0], -v[1], z + k) for v, k in zip(e, h)]); n = np.cross(V[1] - V[0], V[3] - V[0]); n = unit(n if n[2] > 0 else -n)
        m.put('HeroPlain', V + n*.03, [n]*4, m.quads(1), np.zeros((4, 2)), lin('b9b6ae')); m.put('HeroIron', V, [-n]*4, m.quads(1), np.zeros((4, 2)), STEEL)
        for i in range(4): A_, B_ = V[i], V[(i + 1) % 4]; m.tube([A_, (A_ + B_)/2, B_], .05, 4, 'HeroIron', STEEL)
    r = np.random.default_rng(8)
    for a in (-2.3, 0., 2.3):
        for b in (-1.1, 1.1): v = c + t*(a + .35) + u*b; table(v[0], v[1], z, r)
    for i, v in enumerate(P): pot(*(np.array(v) + (np.array(v) - c)*.10), G(*v), .26, .36, 140 + i)
    # the booth
    x, y = q(-478.8, -436.2); z = G(x, y); w = lin('4a1a16'); m.turned(x, -y, [(.82, z - .4), (.82, z + .35), (.74, z + .38), (.74, z + 2.35), (.86, z + 2.42), (.90, z + 2.55), (.80, z + 2.62)], 8, mat='HeroWood', tone=w); m.turned(x, -y, [(.86, z + 2.60), (.84, z + 2.85), (.72, z + 3.12), (.48, z + 3.34), (.20, z + 3.46), (.07, z + 3.50), (.05, z + 3.62), (.10, z + 3.70), (.04, z + 3.82), (.02, z + 4.15), (.002, z + 4.16)], 16, flat_sides=False, mat='HeroPlain', tone=lin('7d8284'))
    for i in range(8):
        a = tau*(i + .5)/8; e = np.array([cos(a), sin(a)]); s = np.array([-e[1], e[0]]); o = np.array([x, y]) + e*.74*cos(pi/8)
        with side(tuple(o - s*.27), tuple(o + s*.27), z):
            m.box(.05, .49, -.01, .03, .50, 1.05, mat='HeroWood', tone=w*1.3, bevel=.01)
            if i % 2 == 0: m.window(m.rect(.27, .44, 1.15, 2.2), .03, (.5,), (.7,), frame=.05, wood=w*1.2, kind=[24, 25, 26])
def table(x, y, z, r):
    m.turned(x, -y, [(.20, z), (.20, z + .02), (.03, z + .04), (.03, z + .70), (.36, z + .71), (.36, z + .74), (.002, z + .745)], 14, flat_sides=False, mat='HeroWood', tone=WOODS[2])
    for i in range(3):
        a = tau*i/3 + r.random(); c = np.array([x, y]) + .62*np.array([cos(a), sin(a)]); m.boxes([(c[0], -c[1], z + .44)], (.40, .40, .05), 'HeroWood', lin('5a1f22'), .015, turn=-a); b = c + .19*np.array([cos(a), sin(a)]); m.boxes([(b[0], -b[1], z + .70)], (.04, .38, .50), 'HeroWood', WOODS[1], .01, turn=-a); m.boxes([(c[0] + u*cos(a) - v*sin(a), -(c[1] + u*sin(a) + v*cos(a)), z + .21) for u in (-.17, .17) for v in (-.17, .17)], (.035, .035, .42), 'HeroWood', WOODS[2], 0)

def ruins():
    """The excavation: walls of rooms a metre or two high, two cellar arches, slabs, rubble; the ground between them is trodden earth and rock."""
    nx, ny = 128, 104; X, Y = np.meshgrid(np.linspace(q(-518., 0)[0], q(-462., 0)[0], nx), np.linspace(q(0, -435.)[1], q(0, -389.)[1], ny)); x, y = X.ravel(), Y.ravel()
    fl = L_fence(x, y); east = np.clip(fl/3., 0, 1); h = PATH - .02 + east*(-.75 + 1.1*noise2(x, y, 5., 3) + .35*(noise2(x, y, 1.3, 4) - .5) + .10*(noise2(x, y, .4, 5) - .5)); near = np.clip((x - q(-468., 0)[0])/5., 0, 1); h = h*(1 - near) + (-.35)*near; h = np.where(fl > .3, h, PATH - .06)
    i = (np.arange(ny - 1)[:, None]*nx + np.arange(nx - 1)).ravel(); cx, cy = (X[:-1, :-1] + X[1:, 1:]).ravel()/2, (Y[:-1, :-1] + Y[1:, 1:]).ravel()/2; big = np.array(CUT); mid = big.mean(0); ins = inside(big, cx, cy) & ~inside([C3, C2, C1, C0], cx, cy)
    i = i[ins]; F = np.concatenate([np.stack([i, i + 1, i + nx + 1], 1), np.stack([i, i + nx + 1, i + nx], 1)]); V = np.stack([x, -y, h], 1); V0 = np.stack([x, y, h], 1); col = ROUGHS_M*(.62 + .5*noise2(x, y, .8, 9))[:, None]*np.where(fl > .3, 1., 1.05)[:, None]
    N0 = relief.face_normals(V0, F); N0 = N0*np.sign(N0[:, 2:] + 1e-9); m.put('HeroRough', V, N0*[1, -1, 1], F, np.stack([x, y], 1)/1.7, col)
    for i, (a, b, w, top, hh) in enumerate(WALLS): a, b = q(*a), q(*b); rough(strip(a, b, w), top, hh, 150 + i, .155, (.18, .56), wear=1.1)
    r = np.random.default_rng(17)          # loose stones
    for i in range(130):
        x, y = q(r.uniform(-486, -464), r.uniform(-430, -403))
        if not inside(CUT, np.array([x]), np.array([y]))[0] or L_fence(np.array([x]), np.array([y]))[0] < 1.: continue
        j = np.argmin((V[:, 0] - x)**2 + (V[:, 1] + y)**2); s = r.uniform(.10, .34, 3)*[1, 1, .7]; m.boxes([(x, -y, V[j, 2] + s[2]*.3)], tuple(s), 'HeroRough', ROUGHS[r.integers(0, 4)]*.9, .03, turn=r.uniform(0, 3))
    # two pointed cellar mouths in a wall
    a, b = np.array(q(-470.6, -415.5)), np.array(q(-474.2, -409.6)); W = np.hypot(*(b - a)); 
    with side(tuple(b), tuple(a)) as W:
        H = [m.point(W*f, 1.5, -2.4, -.75, 7, 55., .8) for f in (.27, .73)]; fs.wall(0, W, -3.2, -.25, 0, H, look=look('rough', 5), seed=171, low=.16, high=.24, length=(.2, .45), bevel=.014, sink=.022, mat='HeroRough')
        for h_ in H: p.around([tuple(v) for v in m.grow(h_, .0013)], [(0, -1.3), (0, 0)], 0., both=False, stone=.3); m.flat(m.grow(h_, .01), -1.3, 'HeroDark', DARK)
        m.box(-.25, W + .25, -1.7, -1.32, -3.2, -.22, mat='HeroRough', tone=ROUGHS_M*.9, bevel=.02); m.box(-.25, W + .25, -1.32, .03, -.262, -.18, mat='HeroRough', tone=ROUGHS_M*.95, bevel=.02); [m.box(x0, x1, -1.33, .01, -3.2, -.262, mat='HeroRough', tone=ROUGHS_M*.85, bevel=0) for x0, x1 in ((-.25, .0), (W, W + .25))]
    path_()
def rim():
    """Walls of old stone that hold the ground of the game all round the hole, where nothing else does."""
    k = 0
    for i in (2, 7, 8, 9, 13, 14):
        a, b = np.array(CUT[i]), np.array(CUT[(i + 1) % len(CUT)]); L_ = np.hypot(*(b - a)); n = max(1, round(L_/3.)); t = unit(b - a); o = np.array([t[1], -t[0]])          # the hole lies to the left, the street to the right
        for j in range(n):
            u, v = a + (b - a)*j/n, a + (b - a)*(j + 1)/n; g = [G(*u), G(*v)]; top = max(g) + (.10 if i in (7, 8, 9) else .06); rough([tuple(v), tuple(u), tuple(u + o*.6), tuple(v + o*.6)], top, top + 2.6 if i != 2 else top + 1.4, 200 + 10*i + j, .20, (.22, .6)); k += 1
    star_fence([tuple(np.array(v) + w) for v, w in ((CUT[7], (.25, .2)), (CUT[8], (.3, 0)), (CUT[9], (.2, .2)))], lambda x, y: G(x, y) + .10, 1.0, 1.9)
ROUGHS_M = np.array(ROUGHS).mean(0)
WALLS = [((-484.6, -422.), (-478., -425.4), .65, -.55, 1.3), ((-478.4, -425.2), (-476., -419.6), .6, -.45, 1.4), ((-484.2, -421.4), (-481.6, -415.8), .6, -.70, 1.1), ((-481.9, -416.2), (-475.9, -419.4), .6, -.60, 1.2), ((-480.6, -413.4), (-474.8, -416.4), .7, -.35, 1.5), ((-480.4, -413.2), (-478.2, -408.4), .6, -.50, 1.3),
         ((-478.6, -408.8), (-474.6, -410.8), .7, -.75, 1.), ((-471.6, -420.8), (-468.4, -414.6), .7, -.15, 1.8), ((-468.8, -415.), (-464.4, -417.2), .6, -.20, 1.5), ((-472.4, -407.6), (-467.6, -410.0), .7, -.30, 1.5), ((-483.4, -426.6), (-481.2, -429.8), .7, -.4, 1.2), ((-476.2, -414.6), (-474.9, -411.9), .5, -.8, 1.)]
FENCE = [q(*v) for v in ((-488.9, -429.6), (-489.0, -424.4), (-486.4, -419.6), (-484.6, -415.2), (-482.6, -410.4), (-480.9, -407.9))]          # between the path and the ruins
def L_fence(x, y):
    """How far east of the path's edge; less than nothing on the path."""
    P = np.array(FENCE); yy = P[:, 1]; return x - np.interp(y, yy, P[:, 0])
def inside(P, x, y):
    P = np.array(P); r = np.zeros(np.shape(x), bool)
    for (a, b), (c, d) in zip(P, np.roll(P, -1, 0)):
        if b != d: r ^= ((b > y) != (d > y)) & (x < (c - a)*(y - b)/(d - b) + a)
    return r
def path_():
    P = [q(-495.2, -427.4), FENCE[0], FENCE[1], FENCE[2], FENCE[3], FENCE[4], FENCE[5], C2, C3, B3, T, PR, PL]
    for i, R in enumerate(([PL, q(-493.4, -429.4), FENCE[0], FENCE[1], PR], [PR, FENCE[1], FENCE[2], T], [T, FENCE[2], FENCE[3], B3], [B3, FENCE[3], FENCE[4], C3], [C3, FENCE[4], FENCE[5], C2])): slabs(R if m.area(R) > 0 else R[::-1], PATH, size=(.5, .95), row=(.45, .7), seed=180 + i, tint=.92)
    with side(C3, C2) as W: m.box(0, W, -.35, .02, COURT - .6, COURT + .03, tone=SAND*.9, bevel=.012)
    chain_posts(FENCE[1:4], PATH, .8, 1.5); star_fence(FENCE[3:], PATH, 1.0, 1.9); a = np.array(C3) + unit(np.array(C2) - C3)*.6; b = np.array(C2) - unit(np.array(C2) - C3)*.4; chain_posts([tuple(a), tuple(b)], COURT + .03, .95, 1.6)
    m_ = np.array(FENCE[3]); n_ = np.array(FENCE[4]); w = unit(n_ - m_); s = np.array([w[1], -w[0]])
    with side(tuple(n_), tuple(m_)) as W: carpet([(.3, .06, PATH + .25), (1.9, .06, PATH + .25), (1.9, .05, PATH + 1.02), (.3, .05, PATH + 1.02)], 0); carpet([(2.3, .06, PATH + .20), (3.9, .06, PATH + .20), (3.9, .05, PATH + 1.02), (2.3, .05, PATH + 1.02)], 4)
    for i, (x, y) in enumerate(((-491.6, -423.0), (-490.4, -420.8), (-488.6, -416.3))): pot(*q(x, y), PATH, .22, .3, 190 + i)
def plants():
    r = np.random.default_rng(3); bin_(*q(-488.0, -417.6), PATH); lamp_post(*q(-483.8, -412.2), PATH, 3.4, 3); lamp_post(*q(-481.2, -434.6), G(*q(-481.2, -434.6)), 3.7)
    with side(C1, B1) as W: vine(0, W, COURT + 1.2, ARC + .3, .0, 7)
    e = tuple(np.array(T) + unit(np.array(C0) - C3)*7.5); 
    with side(e, q(-503.8, -403.6)) as W: vine(0., W - 2, ROOF - 1.6, ROOF + .3, .05, 8, 200)

def build():
    put = m.put; m.put = lambda mat, *a, **k: put('HeroIron' if mat == 'HeroDark' else mat, *a, **k)          # ten materials at most: what is only black goes with the iron
    for f in (arcade, court, bath, edge_walls, block, flights, terrace, ruins, rim, plants): f()
    m.put = put
def hull():
    H = m.hull_prism; N = np.array
    def wall_(a, b, w, z0, z1): a, b = N(a, float), N(b, float); t = unit(b - a); n = N([-t[1], t[0]])*w; H([a, b, b + n, a + n], z0, z1)
    for a, b, na in ((B3, B0, nsw), (B0, B1, nnw)): H([a, b, tuple(N(b) + na*.5), tuple(N(a) + na*.5)], -4, ARC + .26)
    P = [C3, C0, B0, B3]; H(P, ARC - .1, ARC + .26); H([C0, C1, B1, B0], ARC - .1, ARC + .26); H(P, -4, COURT + .6); H([C0, C1, B1, B0], -4, COURT + .6)
    w0 = N(B0) + nnw*.5; w1 = N(B1) + nnw*.5; e = unit(w1 - w0); H([w0 - e*4.5, w1 + e*1.2, w1 + e*1.2 + nnw*2.7, w0 - e*4.5 + nnw*2.7], -4, ARC + .24); 
    for i in range(7): c0, c1 = w0 - e*4.5 + (w1 - w0 + e*5.7)*i/7 + nnw*2.6, w0 - e*4.5 + (w1 - w0 + e*5.7)*(i + 1)/7 + nnw*2.6; H([c0, c1, c1 + nnw*.6, c0 + nnw*.6], -4, max(G(*c0), G(*c1)) + .75)
    E = tuple(N(T) + unit(N(C0) - C3)*7.5); H([q(-516.7, -420.7), A, PL, PR, T, E], -4, ROOF); H([q(-516.7, -420.7), E, q(-503.8, -403.6), q(-508.2, -404.4), q(-516.7, -410.)], -4, ROOF)
    d = unit(N(PR) - PL); o = N([d[1], -d[0]]); H([PL, N(PL) + o*.55, N(PR) + o*.55, PR], -4, ROOF + .85)
    for x, y, r, _ in DOMES: c = q(x, y); [H([(c[0] + r*k*cos(tau*i/8), c[1] + r*k*sin(tau*i/8)) for i in range(8)], ROOF - .8, ROOF + z) for k, z in ((.98, r*.35), (.75, r*.68), (.4, r*.95))]
    H([q(-481., -406.), q(-474.8, -393.2), q(-482.4, -384.8), q(-493.7, -391.4)], -4, 6.6); H([C3, C2, C1, C0], -4, COURT); R = [PL, q(-493.4, -429.4), *FENCE, C2, C3, B3, T, PR]
    H([PL, q(-493.4, -429.4), FENCE[0], FENCE[1], PR], -4, PATH); H([PR, FENCE[1], FENCE[2], T], -4, PATH); H([T, FENCE[2], FENCE[3], B3], -4, PATH); H([B3, FENCE[3], FENCE[4], C3], -4, PATH); H([C3, FENCE[4], FENCE[5], C2], -4, PATH)
    H([FENCE[0], q(-484., -434.3), q(-480., -432.), q(-474., -422.), FENCE[2], FENCE[1]], -5, -1.7); H([FENCE[2], q(-474., -422.), q(-463.6, -427.4), q(-462.6, -412.), q(-466.5, -403.4), q(-474.6, -400.4), FENCE[5], FENCE[4]], -5, -1.6)
    for a, b, w, top, hh in WALLS: wall_(q(*a), q(*b), w, -4, top)
    a = N(q(-482.2, -408.6)); d = unit((.84, .54)); top = G(*(a + d*7.6)); n = round((top - PATH)/.155); s = N([d[1], -d[0]]); b = a + d*(n*.30); H([a, b, b - s*3.6, a - s*3.6], -4, [PATH, top, top, PATH])
    a = N(q(-491.0, -431.2)); top = G(*a); n = round((top - PATH)/.155); d = unit(N(q(-491., -424.8)) - a); g = a + d*(n*.30); s = N([-d[1], d[0]])*-1; k = N([(a - g)[1], -(a - g)[0]]); k = k/np.hypot(*k); H([g, a, a - k*2.4, g - k*2.4], -4, [PATH, top, top, PATH])
    c = N(q(-485.6, -437.6)); t = unit((.90, -.44)); u = N([-t[1], t[0]]); z = max(G(*(c + t*a + u*b)) for a in (-3, 3) for b in (-2, 2)) + .16; H([c + t*a + u*b for a, b in ((-3.4, -2.2), (3.4, -2.2), (3.4, 2.2), (-3.4, 2.2))], -3, z + .1); x, y = q(-478.8, -436.2); H([(x + .8*cos(i*tau/6), y + .8*sin(i*tau/6)) for i in range(6)], -3, 5.)
