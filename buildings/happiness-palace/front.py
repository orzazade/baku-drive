"""The corner front with the door, and the two eight-sided bays beside it. Local axes of the front: u = 0 its middle, d = 0 its wall."""
from palace import *
import palace as p_
from functools import lru_cache
import baroque as b
from figure import egg, limb, bend, block, Clay

ARCH = dict(r=1.90, z=4.66)                                 # inner line of the great arch
POST = 2.87                                                 # middle of the piers beside the great window

STEPS = [(x, y*.84 if y < 0 else y) for x, y in [(0, -1.26), (.03, -1.22), (.03, -1.10), (.08, -1.05), (.15, -1.06), (.20, -1.12), (.24, -1.12), (.26, -.90), (.31, -.80), (.38, -.76), (.45, -.80), (.48, -.88), (.51, -.88), (.53, -.58), (.58, -.48), (.65, -.44), (.72, -.48), (.75, -.56), (.78, -.56), (.80, -.22), (.86, -.12), (.93, -.10), (.98, -.02), (1.02, .05), (1.08, .05)]] + [(1.12, -SINK)]
def portal():
    """The great arch, the stone frame in it, the door, dragons, small heads, columns, steps."""
    r, zc = ARCH['r'], ARCH['z']; A = arc((0, zc), r, 0, 180, 40); edge(join([(r, zc - .02)], A, [(-r, zc - .02)]), STEPS, 0., shut=False, stone=.75, ends=False); [level([(e*(r + x), y) for x, y in STEPS] + [(e*(r + STEPS[-1][0]), -1.30), (e*r, -1.30)], zc - .02, up=False) for e in (-1, 1)]
    zb, zi = 1.98, 4.26                                     # head of the plinth, foot of the carved band
    for s in (-1, 1):                                       # jambs: the same steps as a plan
        for (o, y, q) in ((.38, -.93, .125), (.65, -.61, .125), (.10, -1.20, .105)):
            u = s*(r + o); turned(u, y, [(q*1.25, zb), (q*1.25, zb + .06), (q, zb + .10), (q, zi)], 14, False); c.rope(np.stack([np.full(24, u), np.full(24, y), np.linspace(zb + .10, zb + .62, 24)], 1), q*1.12, .55, 6, .22, hand=s, per=3, caps=True); turned(u, y, [(q*1.3, zb + .60), (q*1.3, zb + .68), (q, zb + .72)], 14, False)
        P = [(s*(r - .02), -1.40), (s*(r - .02), -1.26), (s*(r + .24), -1.26), (s*(r + .24), -1.0), (s*(r + .50), -1.0), (s*(r + .50), -.68), (s*(r + .78), -.68), (s*(r + .78), -.12), (s*(r + .86), -.03), (s*(r + 1.0), -.01)]
        for q0, q1 in zip(P[:-1], P[1:]):
            v = np.subtract(q1, q0); n = np.array([v[1], -v[0]])*(-1 if s > 0 else 1); n = n/np.hypot(*n); n = n if n@np.array([-s, .2]) > 0 or abs(v[0]) > .01 and n[1] > 0 else -n; k = max(1, round((zi - DEEP)/.45)); Z = np.linspace(DEEP, zi, k + 1)
            V = [(*q, z) for a_, b_ in zip(Z[:-1], Z[1:]) for q, z in ((q0, a_), (q1, a_), (q1, b_), (q0, b_))]; m.put('HeroStone', V, [(n[0], n[1], 0)]*len(V), m.quads(k), (np.array([(q[0]*.7 + q[1], q[2]) for q in V]) + np.repeat(dice.random((k, 2))*4, 4, 0))/m.TILE, np.repeat(m.tones(k), 4, 0))
        # low plinth under the columns and the carved band over them
        Q = [(s*(r + .02), -1.45), (s*(r + .02), -1.06), (s*(r + .28), -1.04), (s*(r + .30), -.74), (s*(r + .55), -.72), (s*(r + .57), -.42), (s*(r + .82), -.40), (s*(r + .84), .04), (s*(r + 1.08), .115), (s*(r + 1.08), -1.45)]
        Q_ = Q if m.area(Q) < 0 else Q[::-1]; m.moulding(Q_, [(0, DEEP), (0, zb - .18), (-.04, zb - .10), (-.10, zb)], closed=True, stone=1.); level(inset(closed(Q), -.09), zb, tone=m.TRIM*.9)
        B = [(s*(r - .03), -1.45), (s*(r - .03), -1.05), (s*(r + .22), -1.02), (s*(r + .26), -.72), (s*(r + .50), -.70), (s*(r + .54), -.40), (s*(r + .78), -.36), (s*(r + .84), .03), (s*(r + .84), -1.45)]
        B_ = B if m.area(B) < 0 else B[::-1]; m.moulding(B_, [(0, zi), (.05, zi + .02), (.05, zi + .08), (.0, zi + .11), (.0, zi + .30), (.05, zi + .33), (.07, zi + .40), (0, zi + .41)], closed=True, stone=1.); level(inset(closed(B), .001), zi + .001, tone=m.TRIM*.7, up=False); level(inset(closed(B), .001), zi + .405, tone=m.TRIM*.9)
        # block at the spring of the arch, with leaves above and a scroll below
        x0, x1 = sorted((s*(r + .80), s*(r + 1.22))); box(x0, x1, -.05, .17, zi + .33, zi + .47, bevel=.012); box(x0 + .03, x1 - .03, -.05, .09, 3.92, zi + .34, bevel=.01); carved(rect((x0 + x1)/2, x1 - x0 - .08, zi + .06, zi + .32), .09, .07, 3, .020); relief(x0 + .05, x1 - .05, 3.96, zi + .02, lambda P: np.maximum(c.ribbon(P, [(x0 + .08, 4.18), (x0 + .16, 4.05), ((x0 + x1)/2, 4.12), (x1 - .12, 4.20), (x1 - .07, 4.05)], [.05, .08, .10, .08, .04]), 0), .09, .06, .018)
    # the frame of stone in the arch
    d = -.94; inner = join([(r + .03, DEEP), (r + .03, zc)], arc((0, zc), r + .03, 0, 180, 40)[1:-1], [(-r - .03, zc), (-r - .03, DEEP)]); rr = r - .04
    def cut(u0, u1, z0):
        t = np.linspace(u1, u0, 14); return closed(join([(u0, z0), (u1, z0)], np.stack([t, np.maximum(zc + np.sqrt(np.maximum(rr*rr - t*t, .0)), z0 + .04)], 1)))
    door = rect(0, 1.86, DEEP - 1, 4.12); sw = [rect(s*1.60, .64, 2.69, 4.18) for s in (-1, 1)]; up = [cut(-.92, .92, 4.95), cut(1.22, 1.82, 4.95), cut(-1.82, -1.22, 4.95)]
    blocks(inner, [door, *sw, *up], d); [edge(h, [(0, -.30), (0, -.03), (.03, .015), (.06, -.004)], d, stone=.8) for h in sw + up]; edge([(.93, DEEP), (.93, 4.12), (-.93, 4.12), (-.93, DEEP)], [(0, -.36), (0, -.04), (.04, .02), (.08, .02), (.11, -.004)], d, shut=False, stone=.8)
    [window(h, d - .16, cols=k_, bars=l_, frame=.05, sash=.035, wood=WOODS*.8, kind=(9,)) for h, k_, l_ in [(q, (.25, .5, .75), tuple(np.arange(1, 7)/7)) for q in sw] + [(up[0], tuple(np.arange(1, 10)/10), tuple(np.arange(1, 6)/6)), (up[1], (.36, .70), tuple(np.arange(1, 6)/6)), (up[2], (.30, .64), tuple(np.arange(1, 6)/6))]]
    for s in (-1, 1):
        cheek(s*(r + .03), -1.5, d, DEEP, zc + .02, s)
        for e in (1.09, 1.99 - .14): turned(s*e, d + .02, [(.05, 2.6), (.05, 4.2)], 8, False)
        box(*sorted((s*1.22, s*1.98)), d - .3, d + .09, 2.58, 2.682, bevel=.012)
    box(-r, r, d - .02, d + .10, 4.20, 4.29, bevel=.012); box(-r, r, d - .02, d + .12, 4.66, 4.76, bevel=.012); relief(-r + .02, r - .02, 4.30, 4.66, g.vine(-r + .02, r - .02, 4.30, 4.66, 8, size=.13), d, .06, .024)
    for x in [-1.62, -1.44, -1.26] + list(np.linspace(-.86, .86, 9)) + [1.26, 1.44, 1.62]: box(x - .055, x + .055, d - .05, d + .10, 4.74, 4.86, bevel=.01); b.put(bust(), x, d + .02, 4.85, tone=m.TRIM)
    # door leaves below a row of little posts
    z0 = p_.SILL; leaves(.92, z0, 3.62, d - .22); box(-.93, .93, d - .36, d - .30, 3.62, 4.13, mat='HeroWood', tone=WOODS*.55, bevel=0); window(rect(0, 1.80, 3.86, 4.10), d - .27, cols=tuple(np.arange(1, 9)/9), bars=(.5,), frame=.02, sash=.02, wood=WOODS*.6)
    turned(np.linspace(-.80, .80, 9), np.full(9, d - .22), [(.045, 3.66), (.06, 3.72), (.035, 3.78), (.055, 3.84), (.03, 3.88)], 8, False, 'HeroWood', WOODS*.5)
    for s in (-1, 1): b.put(dragon(s > 0), s*1.53, d - .02, 2.0, scale=(.98, 1.25, 1.02), tone=m.TRIM*1.05, dirt=.45)
    # terrace of round steps
    n = p_.RISERS; h = z0/n
    for i in range(n): a_, b_ = 2.62 + .34*i, 1.42 + .34*i; P = [(a_*cos(t), max(b_*sin(t), 0)) for t in np.linspace(0, pi, 36)]; P = [(a_, -.30 if i else -1.5)] + P + [(-a_, -.30 if i else -1.5)]; g.terrace(P, DEEP if i == n - 1 else z0 - h*(i + 1) - .02, z0 - h*i, tone=lin('c6baa4')*dice.uniform(.94, 1.04))

@lru_cache(None)
def bust():
    """One of the small heads that look down over the door."""
    k = b.clay((-.07, -.06, -.02), (.07, .09, .20), .0115); return b.many(k, [egg((0, .0, .045), (.052, .045, .05)), egg((0, .015, .125), (.036, .042, .050)), limb((0, 0, .05), (0, .01, .12), .026, .024), egg((0, .058, .115), (.010, .014, .012))], .008).skin(120)

@lru_cache(None)
def dragon(prowling):
    """The two dragons beside the door, .96 wide and .50 high: one slinks along the ground, the other rears its head back over its wing."""
    k = b.clay((-.56, -.05, -.06), (.56, .22, .58), .0125); add = lambda L, s=.02: b.many(k, L, s); W = b.way
    if prowling:                                              # head low on the left, the wing arched over the back
        add(W([(-.34, .07, .16), (-.18, .09, .27), (.02, .09, .27), (.20, .08, .24)], [.065, .090, .080, .080])); add(W([(-.34, .08, .16), (-.42, .10, .08), (-.50, .11, .02)], [.055, .052, .030])); add([egg((-.42, .11, .085), (.070, .055, .045))])
        add(W([(.20, .08, .24), (.34, .08, .17), (.45, .08, .24), (.46, .08, .37), (.38, .08, .40)], [.075, .050, .042, .036, .022])); add(W([(.36, .07, .16), (.42, .08, .06), (.44, .08, -.02)], [.03, .028, .012]))
        add(W([(-.20, .10, .22), (-.22, .13, .10), (-.30, .14, .015), (-.37, .14, .0)], [.055, .042, .032, .024])); add(W([(.16, .10, .20), (.24, .13, .12), (.10, .14, .05), (.02, .14, .02)], [.070, .055, .036, .024]))
        add([limb((-.05, .06, .30), (.03, .07, .48), .035, .030)]); 
        for i, (x, z) in enumerate(((.10, .53), (.22, .50), (.32, .42), (.40, .31))): add([limb((-.02, .06, .40), (x, .07, z), .055 - .006*i, .030, flat=.55)], .025)
        for x, z in ((-.20, .47), (-.32, .40), (-.40, .32)): add([limb((-.16, .05, .33), (x, .055, z), .045, .024, flat=.5)], .02)
    else:                                                     # body on the left, neck and open jaws thrown back to the right
        add(W([(-.38, .08, .20), (-.24, .09, .26), (-.04, .10, .20), (.10, .12, .14)], [.085, .090, .085, .095])); add(W([(.10, .12, .14), (.22, .13, .24), (.27, .13, .38), (.22, .12, .47)], [.085, .070, .055, .045])); add([limb((.22, .12, .47), (.32, .12, .50), .042, .020), limb((.23, .12, .43), (.33, .12, .43), .030, .014)])
        add(W([(-.40, .08, .22), (-.50, .08, .12), (-.44, .09, .03), (-.28, .10, .02), (-.10, .10, .03), (.02, .10, -.03)], [.060, .048, .042, .036, .030, .014])); add(W([(-.24, .12, .20), (-.18, .14, .08), (-.08, .14, .03)], [.060, .042, .024])); add(W([(.16, .13, .16), (.32, .14, .10), (.42, .14, .0)], [.055, .040, .026])); add(W([(.06, .13, .20), (.12, .15, .34), (.06, .15, .38)], [.045, .032, .022]))
        for i, (x, z) in enumerate(((-.50, .24), (-.46, .40), (-.32, .50), (-.14, .54))): add([limb((.02, .06, .34), (x, .06, z), .050, .028, flat=.5)], .025)
        for x, z in ((.50, .22), (.52, .36), (.44, .48)): add([limb((.30, .06, .26), (x, .05, z), .045, .024, flat=.5)], .02)
    return k.skin(3200)

def hood():
    """The rib over the great arch that swings up into a flower before the balcony, with curled buds on its back."""
    r, zc = ARCH['r'] + 1.06, ARCH['z']; q = arc((0, zc), r, 0, 57, 16); a = q[-1]; t = np.array([-sin(radians(57)), cos(radians(57))]); tip = 8.66; s = np.linspace(0, 1, 13)[1:, None]; mid = a + t*1.05; bend_ = (1 - s)**2*a + 2*s*(1 - s)*mid + s**2*np.array([.10, tip]); R = join([(r, zc)], q, bend_)
    edge(join(R, (R*[-1, 1])[::-1]), [(-.12, -SINK), (-.12, .10), (-.05, .20), (.05, .20), (.11, .10), (.11, -SINK)], 0., shut=False, stone=.8)
    U = R[max(np.argmax(R[:, 1] > 7.25) - 1, 0):]; edge(join(U, (U*[-1, 1])[::-1]), [(-.115, -.32), (-.115, .06), (-.05, .15), (.05, .15), (.105, .06), (.105, -.32), (-.115, -.32)], .30, shut=False, stone=.8)       # it swings up before the pierced balcony
    for x in (-1, 1):
        for i in (3, 7, 11, 15, 18, 21): i = min(i, len(R) - 3); p, v = R[i], R[i + 1] - R[i - 1]; an = np.degrees(atan2(v[1], -v[0])); grow(g.crocket(), x*p[0], .12 + .30*(p[1] > 7.35), p[1], -x*(90 - an)*.6 - x*18, .80, mirror=x < 0)
        grow(g.crocket(), x*.12, .42, 8.66, x*-55, .95, mirror=x < 0)
    box(-.14, .14, .0, .46, 8.5, 9.80, bevel=.02); m.solid([(-.27, 9.78), (.27, 9.78), (.18, 9.98), (.12, 10.05), (-.12, 10.05), (-.18, 9.98)], .02, .48); turned(0, .25, [(.16, 10.0), (.13, 10.12), (.14, 10.40)], 8, True); g.set_(g.fleuron(), 0, .25, 10.05, scale=(1., 1., .80), tone=m.TRIM); turned(0, .25, [(.07, 10.8), (.015, 11.25)], 6, False); balls([(0, .25, 10.94)], .06, 8)

def great_balcony():
    """Pierced stone between two fluted piers: a frieze of vine leaves, cusped lights, a leafy rail."""
    d = .30; z0, z1 = 7.76, 9.52; a = POST - .29; p = a/4; H = []; r = ARCH['r'] + 1.0; zc = ARCH['z']
    for s in (-1, 1):
        for i in range(4):
            u = s*(i + .5)*p; H.append(g.trefoil_light(u, p*.72, 8.18, 8.80)); H.append(closed(np.array([(u, 9.20), (u - p*.17, 8.98), (u - p*.05, 8.84), (u, 8.88), (u + p*.05, 8.84), (u + p*.17, 8.98)])))
        for i in (1, 3): u = s*i*p; H.append(closed(np.array([(u, 8.86), (u + p*.20, 9.06), (u + p*.13, 9.30), (u, 9.42), (u - p*.13, 9.30), (u - p*.20, 9.06)])))
        for i in (2,): u = s*i*p; H.append(closed(np.array([(u - p*.36, 9.44), (u - p*.05, 9.20), (u, 9.04), (u + p*.05, 9.20), (u + p*.36, 9.44)])))
    plate([(-a, z0), (a, z0), (a, z1), (-a, z1)], H, d - .16, d, .02, back=True); sheet([(-a, z0), (a, z0), (a, z1), (-a, z1)], [], .012, tone=m.TRIM*.34)
    level([(-a, .0), (a, .0), (a, d - .163), (-a, d - .163)], z0, up=False)
    for s in (-1, 1):
        for i in range(4): u = s*(i + .5)*p; carved(rect(u, p*.86, 7.80, 8.10), d, .05, i, .020); 
        for i in range(1, 4): u = s*i*p; turned(u, d + .01, [(.045, 7.8), (.045, 8.2), (.03, 8.8)], 8, False)
        for i in (1, 3): u = s*i*p; L = arc((u, 8.72), p*.93, 8, 172, 14, .74); g.edge(L, [(-.05, -.01), (-.03, .05), (.03, .05), (.05, -.01)], d, shut=False)
        for i in range(2, 4): u = s*i*p; zz = zc + sqrt(max(r*r - u*u, 0)); box(u - .035, u + .035, -.01, .08, zz, z0 + .02, bevel=0)
        u = s*POST; f = [(u + x, y) for x, y in ((.29, 0), (.29, .46), (-.29, .46), (-.29, 0))]; box(u - .29, u + .29, -.02, .44, 8.42, 9.60, bevel=.015)
        for x in np.linspace(-.21, .21, 6): turned(u + x, .445, [(.026, 8.50), (.026, 9.44)], 6, False)
        m.moulding(f[::-1], [(0, 9.50), (.03, 9.52), (.05, 9.62), (.10, 9.70), (.12, 9.74), (.12, 9.80), (0, 9.82)]); level([(q[0]*1., q[1]) for q in f], 9.815); relief(u - .36, u + .36, 9.53, 9.71, g.vine(u - .36, u + .36, 9.53, 9.71, 3, size=.07), .49, .06, .02); m.moulding(f[::-1], [(-.05, 8.32), (.02, 8.34), (.05, 8.40), (.05, 8.46), (0, 8.50)]); level(f, 8.33, up=False)
        carved([(u - .18, 6.34), (u + .18, 6.34), (u + .18, 7.86), (u - .18, 7.86)], .06, .08, 9, .022); box(u - .21, u + .21, -.02, .06, 6.28, 7.92, bevel=.01); m.solid([(u - .20, 7.90), (u + .20, 7.90), (u + .29, 8.34), (u - .29, 8.34)], -.02, .30); g.set_(g.crocket(), u - .05, .26, 7.94, scale=.8, tone=m.TRIM, turned=-pi/2)
    box(-a, a, -.02, d + .05, z1, 9.60, bevel=.01); box(-a, a, -.02, d + .12, 9.70, 9.80, bevel=.015); box(-a, a, -.02, d + .047, 9.601, 9.72, bevel=0); relief(-a, a, 9.55, 9.72, g.vine(-a, a, 9.55, 9.72, 2, size=.075), d + .05, .05, .024)

SLOPE = [(4.13, 18.00), (0, 24.36)]
def su(z): return 4.13*(24.36 - z)/6.36

def crown():
    """The gable over the corner front: two free piers, an open arcade with a hollow rail, and the pier that carries the knight."""
    zb = 22.12; e = su(zb); t = m.TRIM
    top = [(-HALF, CAP - .05), (HALF, CAP - .05), (HALF, 18.0), *SLOPE, (-SLOPE[0][0], 18.0), (-HALF, 18.0)]
    wins = [m.arch((i - 1.5)*1.0, .375, CAP + .09, CAP + .58, 10) for i in range(4)]; O = rose(2.22, 18.92, .92, 1.40, (1.12, 16.95), 1.10, wins); blocks(top, [O], 0., drips=[(-HALF, HALF, zb, .3, .8)], salt=3)
    edge([SLOPE[0], (0, 24.36), (-SLOPE[0][0], 18.0)], COPING, 0., shut=False, stone=1.); sheet([SLOPE[0], (0, 24.36), (-SLOPE[0][0], 18.0)], [], -.46, look=-1)
    run(-3.05, 3.05, 0., [(0, zb - .16), (.08, zb - .12), (.14, zb - .03), (.14, zb + .03), (.04, zb + .10), (0, zb + .11)])
    for s in (-1, 1):
        u = s*2.80; box(u - .20, u + .20, -.34, .16, 17.95, 22.05, bevel=.01); box(u - .198, u + .198, -.452, -.33, 20.1, 22.04, bevel=0); box(u - .32, u + .32, -.44, .28, 22.02, 22.18, bevel=.02); post(u, -.08, 22.16, 25.34, .40); box(u - .31, u + .31, -.05, .27, 17.86, 18.04, bevel=.02); shaft(u, .10, CAP + .08, 17.90, .15, cap=.42, foot=False)
        carved([(s*x, z) for x, z in ((2.98, 19.62), (2.98, 18.16), (3.88, 18.16))], 0., .08, 5); sheet([(s*x, z) for x, z in ((2.62, 22.1), (2.62, 20.35), (su(22.1) + .05, 22.1))], [], .0); carved([(s*x, z) for x, z in ((2.56, 21.86), (2.56, 20.62), (su(21.75) + .12, 21.86))], .0, .07, 6)
        sheet([(s*x, z) for x, z in ((2.62, 22.1), (2.62, 20.35), (su(22.1) + .05, 22.1))], [], -.44, look=-1); level(rect(s*2.07, 1.16, -.44, 0), 22.1)
        carved([(s*x, z) for x, z in ((.30, 23.55), (.30, 22.36), (e - .40, 22.36))], 0., .09, 7)
        # the open arcade: a hollow rail from the pier to the middle, small arches under it
        rail = lambda x: 24.62 - 1.05*(1 - ((x - .30)/2.30 - .55)**2/.3025*1.0) + .55*(1 - (x - .30)/2.30)*.35
        X = np.linspace(.26, 2.62, 16); up = [(x, rail(x)) for x in X]; U = [2.42, 1.98, 1.54, 1.12]; lo = []
        for i, x in enumerate(U):
            hi = rail(x) - .16; w = .16; s0 = hi - .20
            if s0 < 24.36 - x*6.36/4.13 + .15: continue
            lo.append((x, w, s0, hi))
        H = []; low = [(2.62, rail(2.62) - .60), *[(q[0], q[1]) for x, w, s0, hi in lo for q in [(x + w, s0), (x + w*.8, s0 + .10), (x, hi), (x - w*.8, s0 + .10), (x - w, s0)]]]; xe = low[-1][0] - .06; low += [(xe, low[-1][1]), (max(.62, xe - .42), 24.36 - max(.62, xe - .42)*6.36/4.13), (.26, 24.36 - .26*6.36/4.13)]
        plate([(s*x, z) for x, z in up + low], [], -.30, -.06, .012, back=True); edge([(s*x, z) for x, z in up][::-s], [(-.05, -.30), (-.05, .06), (.03, .10), (.08, .06), (.08, -.30), (-.05, -.30)], -.04, shut=False)
        for x, w, s0, hi in lo[1:] + [(lo[-1][0] - .44, 0, lo[-1][2], 0)]:
            x = x + .22; z_ = max(zb + .08, 24.36 - x*6.36/4.13 - .05); turned(s*x, -.18, [(.075, z_), (.075, z_ + .10), (.055, z_ + .14), (.055, s0 - .10), (.08, s0 + .02)], 8, False)
        grow(g.crocket(), s*.30, -.10, 24.25, -s*62, 1.35, mirror=s < 0)
    # the middle pier with its bearded head below and the knight on top
    box(-.20, .20, -.36, .22, 21.62, 25.0, bevel=.015); [box(-.20 - o, .20 + o, -.36 - o, .22 + o, z0, z1, bevel=.012) for z0, z1, o in ((24.95, 25.10, .06), (25.42, 25.56, .16), (25.56, 25.70, .10))]; c.bumpy(0, -.07, 25.08, 25.44, lambda w, q: .26 + .17*q**1.6 + .035*np.abs(np.cos(w*4)), 40, 6, top=True, foot=True)
    box(-.24, .24, -.02, .30, 21.50, 21.66, bevel=.02); b.put(maiden(), 0, .0, 21.06, tone=t, dirt=.45); b.put(knight(), 0, -.07, 25.68, tone=lin('c9bfae'))

@lru_cache(None)
def knight():
    """The knight on the gable: helmet, breastplate, the right arm across the body, the left hand on a long shield that stands on the ground."""
    k = b.clay((-.50, -.36, -.02), (.56, .42, 2.06), .021); add = lambda L, s=.03: b.many(k, L, s); W = b.way
    add([block((0, 0, .03), (.34, .28, .045), None, .01)], .005)
    for s, x0, x1, y in ((-1, -.13, -.17, .02), (1, .13, .15, .08)): add([limb((x0, .0, .98), (x1*.98, y + .02, .56), .115, .078), limb((x1*.98, y + .02, .56), (x1, y, .13), .080, .050), egg((x1*.98, y + .06, .55), (.065, .055, .065)), limb((x1, y - .02, .10), (x1*1.15, y + .15, .09), .055, .038)])
    add([egg((0, 0, 1.0), (.185, .135, .13)), egg((0, .01, 1.33), (.215, .150, .22)), egg((0, .0, 1.15), (.165, .125, .12)), egg((-.20, 0, 1.47), (.095, .09, .09)), egg((.20, 0, 1.47), (.095, .09, .09)), limb((0, 0, 1.50), (0, .01, 1.62), .06, .055)])
    add([egg((0, .02, 1.72), (.092, .105, .125)), egg((0, -.01, 1.78), (.110, .125, .105)), limb((0, -.10, 1.80), (0, .05, 1.92), .025, .020)], .012); add([block((0, .10, 1.70), (.06, .035, .03), None, .01)], .01)
    add(W([(-.22, 0, 1.45), (-.30, .06, 1.24), (-.10, .19, 1.20), (.06, .19, 1.26)], [.075, .066, .052, .042])); add(W([(.22, 0, 1.45), (.33, .03, 1.22), (.36, .14, 1.02)], [.075, .064, .045]))
    for i in range(10): a_ = tau*i/10; add([limb((.13*cos(a_), .10*sin(a_), 1.0), (.19*cos(a_), .15*sin(a_), .80), .05, .045)], .02)
    add([block((.37, .19, .60), (.155, .022, .34), None, .012), limb((.37, .19, .32), (.37, .19, .10), .13, .02, flat=.25), limb((.37, .215, .92), (.37, .215, .18), .016, .012)], .02); return k.skin(5200)

def lamp(u, z=4.0):
    """The grey iron lamps on arms beside the door."""
    t = SILVER*.8; m.solid([(u - .15, z + .22), (u + .15, z + .22), (u + .17, z), (u, z - .30), (u - .17, z)], -.01, .07, 'HeroPaint', t); tube([(u, .05, z), (u, .26, z - .03), (u, .52, z + .08)], [.05, .055, .035], 8, tone=t); turned(u, .52, [(.03, z - .16), (.05, z), (.16, z + .06), (.16, z + .10), (.05, z + .14), (.05, z + .30), (.09, z + .36), (.10, z + .40)], 10, False, 'HeroPaint', t)
    turned(u, .52, [(.095, z + .40), (.165, z + .86)], 6, True, 'HeroPane', (.8, .8, .8)); a = pi/6 + tau*np.arange(6)/6; [tube([(u + .097*cos(x), .52 + .097*sin(x), z + .40), (u + .168*cos(x), .52 + .168*sin(x), z + .86)], .012, 5, tone=t) for x in a]
    turned(u, .52, [(.20, z + .85), (.20, z + .90), (.13, z + 1.0), (.05, z + 1.06), (.05, z + 1.12), (.07, z + 1.16), (.01, z + 1.30)], 6, True, 'HeroPaint', t)

def planters():
    """Two pale stone pots with clipped box on the landing (photograph of 2024)."""
    import clipped
    for s in (-1, 1):
        z = p_.SILL - .01; turned(s*1.62, .52, [(.17, z), (.17, z + .05), (.13, z + .08), (.24, z + .20), (.27, z + .36), (.29, z + .42), (.31, z + .43), (.31, z + .48), (.24, z + .48), (.24, z + .42)], 20, False, tone=m.TRIM*1.05)
        clipped.ball(s*1.62, -.52, z + .42, .25, .48, each=260, size=.05)

def sign(u):
    """The golden plate with the name."""
    from letters import writing
    w, z0, z1 = .92, 2.36, 3.56; box(u - w/2, u + w/2, -.01, .035, z0, z1, mat='HeroPaint', tone=lin('c9c8c2'), bevel=.006); box(u - w/2 + .04, u + w/2 - .04, .02, .045, z0 + .04, z1 - .04, mat='HeroGold', tone=GOLD, bevel=.004); edge([(u + .33, z0 + .12), *map(tuple, arc((u, z1 - .46), .33, 0, 180, 14)), (u - .33, z0 + .12)], [(-.008, .0), (0, .006), (.008, .0)], .045, 'HeroPaint', lin('5a3a22'), shut=True)
    star_ = [(u + q*cos(pi/2 + i*pi/8), z1 - .46 + q*sin(pi/2 + i*pi/8)) for i in range(16) for q in (.13 if i % 2 == 0 else .065,)]; turned(u, .046, [(0, 0)], 3) if False else None; m.solid(disc(u, z1 - .46, .15, 20), .04, .054, 'HeroPaint', lin('2f6f5a')); m.solid(star_, .05, .064, 'HeroPaint', lin('e8e6de'))
    for t, z, q in (('SƏADƏT', z0 + .36, .27), ('SARAYI', z0 + .20, .25)): writing(t, u - q, u + q, z, .10, .046, .010, 'HeroPaint', lin('7a4a26'))

def front():
    with at(0, 0):
        planters()
        W = group_front(); r = ARCH['r'] + .96; H = closed(join([(r, DEEP - 1), (r, ARCH['z'])], arc((0, ARCH['z']), r, 0, 180, 40)[1:-1], [(-r, ARCH['z']), (-r, DEEP - 1)]))
        J = ARCH['r'] + .92
        plinth(-HALF - .085, -J); plinth(J, HALF + .085); wall(-HALF, HALF, 1.52, CAP - .05, 0., [H if False else m.grow(H, 0), W], drips=[(-HALF, HALF, CAP - .15, .35, .9), (-3.2, -2.5, 9.6, .4, .7), (2.5, 3.2, 9.6, .4, .7), (-3.3, -2.7, 8.3, .5, .9), (2.7, 3.3, 8.3, .5, .9)], salt=1)
        run(-HALF - .012, HALF + .012, 0., CROWN); run(-HALF - .012, HALF + .012, 0., THIN); portal(); hood(); great_balcony(); crown()
        for s in (-1, 1):
            u = s*POST; strip(u - .30, u + .30, 9.80, CAP + .02, -.02, .05); shaft(u, .22, 9.80, CAP - .18, .19, cap=.46, base=.58); box(u - .38, u + .38, 0, .52, CAP - .19, CAP + .02, bevel=.02); box(u - .34, u + .34, 0, .47, CAP + .01, CAP + .08, bevel=.01)
            turned(s*2.36, .0, [(.05, 9.8), (.05, LINE)], 8, False); lamp(s*3.62); sign(s*3.66)
            a_, b_ = sorted((s*3.12, s*(HALF + .001))); run(a_, b_, 0., [(0, 17.66), (.06, 17.70), (.12, 17.82), (.16, 17.90), (.16, 17.98), (0, 18.04)])
            # the flank of the front, back to the wall under the bay
            cheek(s*HALF, .002, -1.95, 1.52, 18.0, s); cheek(s*(HALF + .085), .085, -1.95, DEEP, 1.52, s)
            with at(s*HALF, .98, s): run(-.98, .98, 0., [(0, 17.66), (.06, 17.70), (.12, 17.82), (.16, 17.90), (.16, 17.98), (0, 18.04)]); run(-.98, .98, 0., FOOT)

def group_front():
    """The great window over the door: four lights."""
    half = 1.98; d = -.20; foot = 9.78; top = 15.68; edge([(half, foot), (half, top), (-half, top), (-half, foot)], GROUP, 0., shut=False, stone=1.1); z0, z1 = 9.80, 13.47
    lights(4, .76, 1.0, z0, z1, d, (.16, .32, .48, .635)); box(-half - .01, half + .01, d - .34, d + .02, z1, z1 + .22, bevel=.01); run(-half, half, d + .02, [(0, z1 + .18), (.05, z1 + .20), (.09, z1 + .26), (.09, z1 + .31), (0, z1 + .36)]); sheet(rect(0, 2*half, z1 + .20, top), [], d)
    [box(*sorted((s*1.88, s*(half + .01))), d - .34, d, z0, z1, bevel=0) for s in (-1, 1)]; box(-half - .3, half + .3, -.6, .30, 9.62, 9.79, bevel=0)
    for i in range(4): u = (i - 1.5)*.985; labyrinth(u - .42, u + .42, 14.06, 15.56, d)
    return rect(0, 2*(half + .24), foot - .02, top + .24)


# --- the eight-sided bays ---------------------------------------------------------------------------------------------------------------------------
def under_bay(s):
    a, b = [meet(chamfer(s), RIGHT if s > 0 else LEFT, d, d)[0] for d in (0., .085)]; a0, a1 = (-1.30, a) if s > 0 else (a, 1.30)
    with at(**chamfer(s)):
        O = m.arch(0, .47, 2.90, 5.10, 14); plinth(*((a0, b) if s > 0 else (b, a1))); wall(a0, a1, 1.52, EAVE + .1, 0., [m.grow(O, .10)], drips=[(-.7, .7, 2.72, .5, .6), (a0, a1, 6.6, .4, .8)], salt=15 + s); edge(O, [(0, -.34), (0, -.02), (.05, .02), (.11, .02), (.14, -SINK)], 0., stone=.7); window(O, -.20, cols=(.34, .66), bars=(.24, .48, .74), frame=.07, sash=.05, wood=WOODS*1.2); box(-.72, .72, -.36, .13, 2.70, 2.88, bevel=.02); balls([(-.60, .08, 2.93), (.60, .08, 2.93)], .055, 8)
        bracket(s)

def oct_pt(k, r, s, z):
    """Corner k (0 to 7) of the bay's plan, seen from the chamfer wall; r: half width. Corners 0..3 bound the three free faces, from the front side to the wing."""
    a = radians(40. - 45 - 22.5 + 45*k); R = r/cos(pi/8); x, y = R*sin(a), -R*cos(a); f = chamfer(s); w = np.array([s*(BAY[0] + x) - f['x'], BAY[1] + y - f['y']]); t = f['turn']*pi/2; return np.array([w[0]*cos(t) + w[1]*sin(t), w[0]*sin(t) - w[1]*cos(t), z])

def bracket(s):
    """Ribs that run from two carved stones beside the window out to the corners of the bay, with hollow shells between them."""
    zt = 6.98; top = [oct_pt(k, BAY[2] - .06, s, zt) for k in range(-1, 5)]; top = sorted(top, key=lambda p: p[0]); top = [p for p in top if p[1] > -.6]; feet = [np.array([e*.66, .10, 4.72]) for e in (-1, 1)]
    q = np.linspace(0, 1, 11); rib_ = lambda f, t: np.stack([f[0] + (t[0] - f[0])*q**1.5, f[1] + (t[1] - f[1])*q**1.9, f[2] + (t[2] - f[2])*q**.72], 1); L = {}
    for i, t in enumerate(top): L[i] = rib_(feet[0] if t[0] < 0 else feet[1], t)
    tone = m.TRIM*.92
    def shell(A, B, lift=0.):
        v = np.linspace(0, 1, 13)[:, None, None]; P = A[None]*(1 - v) + B[None]*v; P[..., 2] += lift*np.sqrt(np.maximum(1 - (2*v[..., 0] - 1)**2, 0))*(1 - q[None]**1.2); du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1); N = np.cross(du, dv); N = np.where((N[..., 1:2] < 0), -N, N); N /= np.maximum(np.linalg.norm(N, axis=2), 1e-9)[..., None]; m.put('HeroStone', P.reshape(-1, 3), N.reshape(-1, 3), m.grid_faces(len(q), 13), P[..., [0, 2]].reshape(-1, 2)/m.TILE, tone)
    n = len(top); mid = [i for i in range(n - 1) if (top[i][0] < 0) != (top[i + 1][0] < 0)][0]
    for i in range(n - 1): shell(L[i], L[i + 1], .62 if i == mid else 0.)
    for i in range(n): p = L[i] + [0, .015, 0]; tube(p, .042, 6, 'HeroStone', m.TRIM)
    A, B = L[mid], L[mid + 1]
    for a_, b_ in ((A, B), (B, A)): v = np.linspace(0, 1, 11)[:, None]; k = np.stack([np.interp(q, q, a_[:, j]) for j in range(3)], 1)*(1 - v) + np.stack([b_[:, j] for j in range(3)], 1)*v; k[:, 2] += .62*np.sqrt(np.maximum(1 - (2*v[:, 0] - 1)**2, 0))*(1 - q**1.2); tube(k + [0, .012, 0], .035, 6, 'HeroStone', m.TRIM)
    w = np.linspace(0, pi, 17); edge(np.stack([.60*np.cos(w), 5.02 + .66*np.sin(w)], 1), [(-.05, -.02), (-.05, .10), (.02, .13), (.08, .10), (.10, -.02)], 0., shut=False)
    for f in feet: box(f[0] - .19, f[0] + .19, -.02, .30, 4.60, 4.76, bevel=.02); g.set_(g.corbel(), f[0], .13, 4.62, scale=.72, tone=m.TRIM)
    level([(p[0], p[1]) for p in top] + [(top[-1][0], -.4), (top[0][0], -.4)], zt, up=False, tone=tone*.8)

def bay(s):
    """The bay itself: a pierced frieze, carved fields, tall windows below and short ones above, a parapet of crossing bars, a scaled dome with a small lantern."""
    x, y, r = s*BAY[0], BAY[1], BAY[2]; w = 2*r*np.tan(pi/8); h = w/2; Z = LEDGE
    ring = lambda prof, o=0., **k: m.moulding([tuple(np.array([R*sin(a_), R*cos(a_)])) for R in ((r + o)/cos(pi/8),) for a_ in [radians(-s*(40 + 22.5 + 45*i)) + pi for i in range(8)]][::1 if s < 0 else -1], prof, closed=True, **k)
    with at(x, y):
        P = lambda o: [((r + o)/cos(pi/8)*sin(radians(s*(40 + 22.5 + 45*i))), (r + o)/cos(pi/8)*cos(radians(s*(40 + 22.5 + 45*i)))) for i in range(8)]
        def rg(prof, **k): q = P(0); q = q if m.area(q) < 0 else q[::-1]; m.moulding(q, prof, closed=True, **k)
        rg([(-.20, 6.94), (-.02, 6.94), (.04, 6.98), (.04, 7.04), (-.02, 7.08)]); rg([(-.03, 7.05), (-.03, 7.46)], tint=.62); rg([(0, 7.44), (.10, 7.44), (.12, 7.50), (.05, 7.54), (.05, 7.70), (.16, 7.78), (.20, 7.84), (.20, 7.90), (.10, 7.98), (0, 8.00)]); rg([(0, 7.98), (0, 8.21)]); level(P(-.02), 6.95, up=False, tone=m.TRIM*.7); rg([(-.006, 7.9), (-.006, 9.55)], tint=.7)
        rg([(0, 13.96), (.06, 13.98), (.12, 14.05), (.12, 14.11), (.05, 14.20), (0, 14.22)]); rg([(0, 17.66), (.05, 17.68), (.08, 17.80), (.18, 17.92), (.24, 17.98), (.24, 18.06), (.10, 18.14), (.02, 18.16)]); rg([(-.20, 19.20), (.02, 19.20), (.06, 19.22), (.06, 19.36), (-.20, 19.38)])
        for i in range(-1, 4):
            with at(0, 0, s*(40 + 45*(i - 1))/90):
                d = r; free = 0 <= i <= 2; f = [rect(0, .88, 9.62, 13.72), rect(0, .88, 14.30, 15.84)]
                if not free:
                    wall(-h, h, 6.95, 19.25, d, bevel=None); continue
                blocks(rect(0, w, 8.20, 17.70), [m.grow(q, .02) for q in f], d, tint=1., drips=[(-h, h, 13.95, .3, .5), (-h, h, 17.6, .3, .6)], salt=i + 40); k = (int(dice.integers(16, 32)),)
                for q, bars_ in zip(f, ((.17, .34, .51, .68), ())): edge(q, [(0, -.24), (0, .0), (.03, .02), (.045, -.004)], d); window(q, d - .10, cols=(), bars=bars_, frame=.075, sash=.055, wood=WOODS, kind=k)
                box(-.50, .50, d - .2, d + .05, 9.52, 9.612, bevel=.01); carved(rect(0, .86, 8.46, 9.42), d, .06, 21 + i, .022); carved(rect(0, .90, 16.70, 17.52), d, .06, 31 + i, .022)
                for e in (-1, 1): carved([(e*q_, z_) for q_, z_ in ((.45, 16.50), (.45, 15.98), (.38, 16.02), (.30, 16.14), (.20, 16.22), (.08, 16.24), (.03, 16.28), (.03, 16.50))], d, .05, 41, .020)
                # frieze of hanging arches
                n = 4; q = w/n; H = [closed(join([(u - q*.36, 7.02), (u - q*.10, 7.02), (u - q*.10, 7.10)], [(u + q*.10, 7.10), (u + q*.10, 7.02), (u + q*.36, 7.02), (u + q*.36, 7.22)], arc((u, 7.22), q*.36, 20, 160, 8), [(u - q*.36, 7.22)])) for u in [(j - 1.5)*q for j in range(n)]]
                plate(rect(0, w + .08, 6.99, 7.46), [m.arch(u, q*.34, 7.0 + .02, 7.20, 8) for u in [(j - 1.5)*q for j in range(n)]], d - .03, d + .10, .01, rim=True); balls([((j - 2)*q, d + .06, 6.93) for j in range(n + 1)], .055, 8)
                # parapet
                sheet(rect(0, w, 18.12, 19.24), [], d + .02 - .10); sheet(rect(0, w, 18.12, 18.24), [], d + .02); L = [([(-h + .10, 18.24), (-h/3, 19.20)], False), ([(-h/3, 18.24), (h/3, 19.20)], False), ([(h/3, 18.24), (h - .10, 19.20)], False)]; L += [([(-q_[0], q_[1]) for q_ in l], False) for l, _ in L]
                for k_, (l, _) in enumerate(L): rib(l, .085, d - .08 + .002*k_, .10)
                relief(-h + .1, h - .1, 18.26, 19.18, g.vine(-h + .1, h - .1, 18.26, 19.18, 50 + i, size=.16), d - .08, .055, .026); [box(e*h - .10, e*h + .10, d - .12, d + .035, 18.10, 19.24, bevel=.01) for e in (-1, 1)]
        a_ = [radians(s*(40 + 22.5 + 45*(i - 1))) for i in range(-1, 3)]; R = r/cos(pi/8)
        for q in a_: u, d = R*sin(q)*.965, R*cos(q)*.965; turned(u, d, [(.13, 19.30), (.13, 19.48), (.09, 19.56), (.12, 19.72), (.15, 19.86), (.11, 20.02), (.06, 20.14), (.05, 20.26), (.085, 20.32), (.06, 20.40), (.01, 20.66)], 10, False)
        level(P(-.07), 19.235, tone=SLATE*.8); D = [(1.475, 19.18), (1.472, 19.60), (1.468, 20.00), (1.44, 20.40), (1.35, 20.75), (1.18, 21.08), (.95, 21.38), (.70, 21.68), (.52, 21.95), (.45, 22.15)]; angles = [s*40 + 22.5 + 45*i for i in range(9)]
        dome(D, angles); O_ = -radians(s*40) + pi/8 + pi/2; t = lin('d3cebf')
        turned(0, 0, [(.48, 22.08), (.48, 22.20), (.44, 22.22), (.44, 22.84), (.49, 22.92), (.56, 22.98), (.56, 23.10), (.46, 23.15)], 8, True, 'HeroPaint', t, start=O_)          # the neck: eight painted panels under a small cornice
        turned(0, 0, [(.46, 23.12), (.47, 23.26), (.43, 23.43), (.32, 23.61), (.20, 23.75), (.13, 23.86), (.17, 23.94), (.13, 24.04), (.06, 24.22)], 8, True, 'HeroPaint', SLATE*1.25, start=O_); turned(0, 0, [(.040, 24.15), (.030, 26.10)], 8, False, 'HeroPaint', t); balls([(0, 0, 26.16)], [.085], 10, 'HeroPaint', t)

def dome(D, angles, k=5, high=.24):
    """A many-sided dome with zinc diamonds; angles of its corners in degrees from the front."""
    l = np.hypot(*np.diff(np.array(D), axis=0).T).sum(); n = 2*round(l/high)/2
    for w0, w1 in zip(angles[:-1], angles[1:]):
        S = painted.gore(0, 0, 1., 1., w0, w1, D); a, b_ = np.meshgrid([0., 1.], np.linspace(0, 1, 21)); X, N = S(a.ravel(), b_.ravel()); m.put('HeroRoof', X - N*.012, N, m.grid_faces(2, 21), np.zeros((42, 2)), SLATE*.5)
        g.shingles(lambda q: S(np.clip(q[:, 0]/k, 0, 1), np.clip(q[:, 1]/n, 0, 1)), [(0, 0), (k, 0), (k, n), (0, n)], (1., 1.), SLATE, thick=.018)
    for w in angles[:-1]: tube([(r*sin(radians(w)), r*cos(radians(w)), z) for r, z in D], .024, 6, 'HeroRoof', SLATE*1.05)

def corner():
    # a round core of mortar in the corners of the slanting walls, so that no look slips through an open joint
    for s, W in ((-1, LEFT), (1, RIGHT)):
        C = chamfer(s); u, _ = meet(C, W); t = C['turn']*pi/2; turned(C['x'] + u*cos(t) - .02*s, -(C['y'] + u*sin(t)) - .13, [(.09, DEEP), (.09, EAVE)], 8, False, tone=m.MORTAR); turned(s*(HALF - .10), -1.84, [(.09, DEEP), (.09, EAVE)], 8, False, tone=m.MORTAR)
    front(); [f(s) for s in (-1, 1) for f in (under_bay, bay)]
