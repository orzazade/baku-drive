"""The slate roofs and the eight-sided tower of grey painted wood and zinc behind the corner front. Same axes as front.py; y to the back is -d."""
from palace import *
import palace as p_
from painted import scales

XT, YT = -.15, 6.12                                          # the middle of the tower
RA = 2.84                                                    # half its width at the rail
GREY = lin('b4bab0')
KW = dict(mat='HeroPaint')

def ring8(o, z=None, turn=0.):
    q = [((RA + o)/cos(pi/8)*sin(radians(22.5 + 45*i + turn)), (RA + o)/cos(pi/8)*cos(radians(22.5 + 45*i + turn))) for i in range(8)]; return q
def band(o, prof, **k): q = ring8(o); q = q if m.area(q) < 0 else q[::-1]; m.moulding(q, prof, closed=True, mat='HeroPaint', tint=k.pop('tint', .86), even=.02, stone=3., **k)

def ogive(u, w, z0, z1): return c.ogee(u, w, z0, z1 - w*.75, w*.75, 6, turn=.5, lean=.55)

def tower():
    wall_ = RA - .26; w = 2*wall_*np.tan(pi/8)
    with at(XT, YT):
        for i in range(8):
            with at(0, 0, i/2):
                n = 3 if i % 2 == 0 else 2; p = (w - .24)/n; H = [ogive((j - (n - 1)/2)*p, p*.70, 25.76, 27.52) for j in range(n)]; plate([(-w/2, 24.2), (w/2, 24.2), (w/2, 27.70), (-w/2, 27.70)], H, wall_ - .12, wall_, .012, 'HeroPaint', GREY*dice.uniform(.97, 1.03), rim=False); k = (int(dice.integers(0, 32)),)
                for h in H: window(h, wall_ - .06, cols=(.5,), bars=(.36, .68), frame=.05, sash=.035, wood=WOODS*.8, kind=k, deep=.05); edge(h, [(0, -.05), (0, .03), (.05, .045), (.08, .0)], wall_, 'HeroPaint', GREY*1.05)
                box(-w/2, w/2, wall_ - .02, wall_ + .07, 25.62, 25.74, **KW, tone=GREY, bevel=.008)
                [turned(s*w/2, wall_ - .03, [(.10, 24.2), (.10, 27.7)], 8, True, 'HeroPaint', GREY*1.03) for s in (1,)]
                # frieze with small scales
                S = lambda u, v, w=w: (np.stack([(u - .5)*w, np.full(len(u), wall_ + .045), 27.92 + v*.52], 1), np.tile([0, 1., 0], (len(u), 1))); scales(S, (.17, .13), GREY*.86, 'HeroPaint', thick=.014)
                # balustrade: slanting bars between posts, a rail
                R = RA + .02; W = 2*R*np.tan(pi/8); z0, z1 = 28.98, 29.92; m_ = 4 if n == 3 else 3
                for j in range(m_):
                    a, b = -W/2 + .12 + j*(W - .24)/m_, -W/2 + .12 + (j + 1)*(W - .24)/m_; mid = (a + b)/2
                    for q in ([(a, z0), (mid, z1 - .06)], [(mid, z1 - .06), (b, z0)]): solid([q], .075, R + .02, .09)
                    turned(mid, R - .03, [(.10, z1 - .24), (.10, z1 - .10)], 6, True, 'HeroPaint', GREY)
                box(-W/2, W/2, R - .10, R + .05, z1 - .06, z1 + .04, **KW, tone=GREY, bevel=.01); box(-W/2, W/2, R - .09, R + .04, z0 - .08, z0 + .04, **KW, tone=GREY, bevel=.01)
                turned(W/2, R - .02, [(.10, z0 - .1), (.10, z1 + .10), (.14, z1 + .12), (.14, z1 + .20), (.07, z1 + .26), (.12, z1 + .40), (.11, z1 + .52), (.055, z1 + .66), (.04, z1 + 1.05), (.07, z1 + 1.12), (.04, z1 + 1.20), (.02, z1 + 1.60), (.008, z1 + 1.75)], 8, False, 'HeroPaint', GREY)
        o = wall_ - RA; band(o, [(0, 27.66), (.08, 27.70), (.14, 27.78), (.16, 27.86), (.05, 27.92), (.03, 27.94)]); band(o, [(.03, 28.42), (.10, 28.46), (.14, 28.54), (.34, 28.60), (.40, 28.66), (.40, 28.74), (.28, 28.80), (.26, 28.92), (.10, 28.96), (-1.6, 28.98)])
        # second drum, its cornice and small rail
        d2 = RA; k2 = 1.20; w2 = 2*k2*np.tan(pi/8)
        rr = lambda r, z, prof, tint=.86: m.moulding((lambda q: q if m.area(q) < 0 else q[::-1])([(r/cos(pi/8)*sin(radians(22.5 + 45*i)), r/cos(pi/8)*cos(radians(22.5 + 45*i))) for i in range(8)]), prof, closed=True, mat='HeroPaint', tint=tint, even=.02, stone=3.)
        for i in range(8):
            with at(0, 0, i/2):
                H = [closed(np.array([(x*.30, 31.40 + y*.34) for x, y in ((-1, -.9), (1, -.9), (1, .15), (.72, .35), (.45, .30), (.30, .62), (0, .50), (-.30, .62), (-.45, .30), (-.72, .35), (-1, .15))]))]; plate(rect(0, w2, 28.9, 32.0), H, k2 - .10, k2, .01, 'HeroPaint', GREY, rim=False); window(H[0], k2 - .05, cols=(), bars=(), frame=.03, wood=GREY*.7, deep=.05); [turned(s*w2/2, k2 - .02, [(.06, 28.9), (.06, 32.0)], 8, True, 'HeroPaint', GREY) for s in (1,)]
                box(-.42, .42, k2 - .05, k2 + .05, 30.55, 30.75, **KW, tone=GREY*.95, bevel=.01)
                w3 = 2*1.25*np.tan(pi/8); turned(np.linspace(-w3/2 + .1, w3/2 - .1, 6), np.full(6, 1.25), [(.028, 32.60), (.028, 33.02)], 6, False, 'HeroPaint', GREY); box(-w3/2, w3/2, 1.20, 1.31, 33.0, 33.08, **KW, tone=GREY, bevel=.008); turned(w3/2, 1.24, [(.07, 32.55), (.07, 33.12), (.10, 33.16), (.05, 33.24), (.09, 33.42), (.05, 33.60), (.03, 33.95), (.008, 34.15)], 6, False, 'HeroPaint', GREY)
        rr(k2, 0, [(0, 31.92), (.05, 31.95), (.10, 32.05), (.20, 32.10), (.24, 32.18), (.14, 32.26), (.12, 32.42), (.18, 32.48), (.20, 32.56), (.12, 32.62), (-1., 32.64)])
        # flared cone with small gables, the open lantern, its hat
        def cone(prof, n=8, tone=GREY, start=pi/8, mat='HeroPaint'): turned(0, 0, prof, n, True, mat, tone, start=start)
        cone([(1.02, 32.62), (1.04, 32.80), (.92, 33.10), (.78, 33.45), (.68, 33.85), (.64, 34.20)], tone=GREY*.95)
        for i in range(8):
            with at(0, 0, i/2): g.sheet; m.solid([(-.22, 33.10), (.22, 33.10), (.22, 33.42), (0, 33.86), (-.22, 33.42)], .55, .98, 'HeroPaint', GREY); m.solid([(-.12, 33.16), (.12, 33.16), (.12, 33.36), (0, 33.62), (-.12, 33.36)], .97, .985, 'HeroPaint', GREY*.25)
        cone([(.68, 34.18), (.70, 34.24), (.70, 34.40), (.62, 34.44)], 6, start=pi/6)
        for i in range(6):
            a = pi/6 + tau*i/6; u, d = .58*cos(a), .58*sin(a); turned(u, d, [(.085, 34.42), (.085, 35.50), (.10, 35.54), (.075, 35.62), (.09, 35.80), (.04, 36.05), (.02, 36.50)], 8, True, 'HeroPaint', GREY)
            with at(0, 0, i*4/6 + 0.): w4 = 2*.50*np.tan(pi/6); H = [gothic(0, w4*.66, 34.62, 35.05, .24, 6)]; plate([(-w4/2, 34.42), (w4/2, 34.42), (w4/2, 35.52), (-w4/2, 35.52)], H, .46, .52, .006, 'HeroPaint', GREY, back=True)
        turned(0, 0, [(.10, 34.42), (.10, 35.5)], 8, True, 'HeroPaint', GREY*.4)
        cone([(.62, 35.48), (.66, 35.54), (.60, 35.62), (.42, 35.95), (.27, 36.35), (.16, 36.80), (.10, 37.02)], 6, start=pi/6); turned(0, 0, [(.10, 37.0), (.17, 37.12), (.10, 37.24), (.045, 37.30), (.035, 38.75), (.075, 38.82), (.02, 38.92)], 8, False, 'HeroPaint', GREY)
        tube([(-.66, .25, 35.6), (-.70, .26, 39.7)], [.03, .018], 6, tone=GREY*1.1); tube([(-.18, -.62, 35.8), (-.18, -.64, 38.7)], [.025, .02], 6, tone=GREY*1.1)

def solid(lines, wide, d, thick):
    for p in lines: g.edge(p, [(-wide/2, -thick), (-wide/2, 0), (wide/2, 0), (wide/2, -thick), (-wide/2, -thick)], d, 'HeroPaint', GREY, shut=False)

def ridge(P, r=.07): tube([(x, -y, z) for x, y, z in P], r, 8, 'HeroRoof', SLATE*1.15)

def side(*P, size=(.30, .27), tone=SLATE): g.slates([(x, -y, z) for x, y, z in P], size, tone)

def saddle(M, left, right, back, ze, zr, shut=False):
    """A gable roof behind a gable; M(u, y): from its own axes (u along the wall, y to the back) to those of the front."""
    P = lambda u, y, z: (*M(u, y), z)
    for e in (left, right): side(P(e, .40, ze), P(e, back, ze), P(0, back, zr), P(0, .40, zr))
    ridge([P(0, .40, zr + .03), P(0, back, zr + .03)])
    if shut:
        [ridge([P(e, back, ze + .02), P(0, back, zr + .02)], .06) for e in (left, right)]; V = np.array([P(left, back, ze - .2), P(right, back, ze - .2), P(right, back, ze), P(0, back, zr), P(left, back, ze)])*[1, -1, 1]; n = np.cross(V[1] - V[0], V[3] - V[0]); n = n/np.linalg.norm(n); y = np.array([*M(0, back)]) - np.array([*M(0, 0)]); n = n if n[:2]@[y[0], -y[1]] > 0 else -n; m.put('HeroRoof', V, np.tile(n, (5, 1)), [(0, 1, 2), (0, 2, 3), (0, 3, 4)], V[:, [0, 2]]/m.TILE, SILVER*.6)

def of(w): t = w['turn']*pi/2; return lambda u, y: (w['x'] + u*cos(t) - y*sin(t), w['y'] + u*sin(t) + y*cos(t))

def roofs():
    """Seen in the photograph from the left street: over the corner a high hipped roof, its ridge along the front and through the tower; every gable has its own roof that runs into it.
    From the street before the front one sees that the two gables further on in the right wing have plain roofs of their own that run back at the height of the tip."""
    with at(0, 0):
        A, B = (6.4, 6.1, 24.6), (-6.4, 6.1, 24.6); L = [(-6.45, 2.75, 17.9), (-11.9, 7.1, 17.9), (-7.8, 10.3, 17.9)]; R = [(6.45, 2.75, 17.9), (11.65, 7.35, 17.9), (7.7, 10.3, 17.9)]
        side(L[0], R[0], A, B); side(L[1], L[0], B); side(L[2], L[1], B); side(R[0], R[1], A); side(R[1], R[2], A); side(R[2], L[2], B, A)
        ridge([B, A]); [ridge([a, b_], .05) for a, b_ in ((B, L[0]), (B, L[1]), (B, L[2]), (A, R[0]), (A, R[1]), (A, R[2]))]
        saddle(lambda u, y: (u, y), -4.05, 4.05, 6.1, 18.05, 24.05)
        # the steep eight-sided foot of the tower
        for i in range(8):
            a, b_ = [radians(22.5 + 45*(i + e)) for e in (-1, 0)]; q = lambda r, w, z: (XT + r/cos(pi/8)*sin(w), YT - r/cos(pi/8)*cos(w), z); side(q(5.53, a, 17.84), q(5.53, b_, 17.84), q(RA - .20, b_, 25.62), q(RA - .20, a, 25.62)); ridge([q(5.55, a, 17.86), q(RA - .18, a, 25.62)], .05)
        r, l = of(RIGHT), of(LEFT)
        saddle(lambda u, y: r(u + GH, y), -2.80, 2.80, 2.6, 17.95, 22.45, True); saddle(lambda u, y: l(u - GH, y), -2.80, 2.80, 2.6, 17.95, 22.45, True)
        for k in (1, 2): saddle(lambda u, y: r(u + GH + k*(G + 3*PR), y), -2.80, 2.80, 11.6, 17.95, 22.50, True)
        # flat zinc behind the slopes, so that no look falls into the house
        for P, z in FLATS(): level([(x, -y) for x, y in P], z, 'HeroRoof', SILVER*.5, tile=3.)

def FLATS():
    r, l = of(RIGHT), of(LEFT); return [([(-4.1, .5), (4.1, .5), r(-.9, .03), r(-.02, .03), r(-.02, .44), r(END_R, .44), *BACK()[::-1], l(-END_L, .44), l(.02, .44), l(.02, .03), l(.9, .03)], EAVE - .002)]

def BACK():
    """The three corners at the yards, as the first model has them (nobody photographed this side)."""
    return [of(LEFT)(-END_L, DEPTH_L), (7.59, 28.88), of(RIGHT)(END_R, DEPTH_R)]

def rear():
    """Plain walls to the yards; only the hill sees them."""
    P = BACK()
    for x, y in P: q = np.array([0, 14.]) - (x, y); q = q/np.hypot(*q)*.10; core(x + q[0], -(y + q[1]))
    for i, (a, b_) in enumerate(zip(P[:-1], P[1:])):
        a, b_ = np.array(a), np.array(b_); L = hypot(*(b_ - a)); mid = (a + b_)/2; t = atan2(*(b_ - a)[::-1])
        with at(mid[0], mid[1], 2*t/pi + 2):
            n = int(L/3.6); H = [rect(-L/2 + (j + .5)*L/n, 1.3, z, z + 2.3) for j in range(n) for z in (3.0, 9.4, 13.4)] if L > 6 else []; wall(-L/2, L/2, DEEP, 17.85, 0., H, bevel=None, joint=False, tint=.9, salt=50 + i); sheet(rect(0, L, DEEP, 17.84), [m.grow(h, .02) for h in H], -.03, tone=m.MORTAR)
            for h in H: window(h, -.18, cols=(.5,), bars=(.7,), wood=WOODS); m.around(h, [(0, -.28), (0, .0)], 0., stone=2., skip_foot=False)
            run(-L/2 + .01, L/2 - .01, 0., [(0, 17.5), (.12, 17.62), (.14, 17.84), (-.4, 17.90), (-.4, 17.5)])

def top(): tower(); roofs(); rear()
