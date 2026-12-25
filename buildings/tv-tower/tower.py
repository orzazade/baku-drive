"""The tower itself: the concrete shaft with its small windows, the round body with the restaurant, the decks with their aerials, the red and white mast. x, y from the axis."""
import numpy as np
from math import cos, sin, pi, tau, radians
import shape as S
import mason, mosque as mq, glb
import curtain as cw, lattice as lt
from curtain import unit
from lattice import Face

CONCRETE, PLATE, GREY, DARK = (.86, .855, .83), (.76, .765, .755), (.30, .31, .32), (.020, .022, .025)
WHITE, RED, STEEL = (.74, .74, .73), (.47, .030, .030), (.34, .35, .36)


def lathe(prof, mat, tone, n=96, start=0., size=9.6, soft=.80, shut=False, weather=None):
    """A turned body or ring. prof: (radius, height), upwards on the outer side; shut: the profile comes back to its beginning."""
    p = list(prof) + ([prof[0]] if shut else []); a = start + tau*np.arange(n + 1)/n; R = max(r for r, _ in p); turns = max(1, round(tau*R/size)); up = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(p, float), axis=0).T))]) if shut or size < 9 else np.array([z for _, z in p], float)
    uv = np.stack(np.broadcast_arrays((a*turns/tau)[None], (up/size)[:, None]), 2); C = np.broadcast_to(np.asarray(tone, float), (len(p), n + 1, 3))
    if weather: P = np.stack([np.stack([r*np.cos(a), r*np.sin(a), np.full(n + 1, z)], 1) for r, z in p]); C = np.clip(C*weather(P.reshape(-1, 3)).reshape(len(p), n + 1, -1), 0, 1); C[:, -1] = C[:, 0]
    mq.loft([np.stack([max(r, .002)*np.cos(a[:-1]), -max(r, .002)*np.sin(a[:-1])], 1)[::1] for r, _ in p], [z for _, z in p], mat=mat, col=C, soft=soft, top=False, uv=uv)


def ring(r, z, thick, mat='Steel', tone=STEEL, n=72, k=6):
    """A round bar bent to a circle."""
    b = tau*np.arange(k)/k; lathe([(r + thick*cos(x), z + thick*sin(x)) for x in b], mat, tone, n, shut=True, size=2.4, soft=.3)


def polar(r, a, z): return np.array([r*cos(a), r*sin(a), z])


def rod(p, q, w, mat='Steel', tone=STEEL, deep=None):
    p, q = np.asarray(p, float), np.asarray(q, float); t = unit(q - p); e = unit(np.cross(t, [0, 0, 1.]) if abs(t[2]) < .95 else np.cross(t, [p[0] + .001, p[1], 0]) if np.hypot(p[0], p[1]) > .01 else np.array([1., 0, 0])); n = np.cross(t, e); d = deep or w
    cw.strip([p, q], [e]*2, [n]*2, ((-w/2, w/2), (-d/2, d/2)), mat=mat, tone=tone)


def box(c, a, size, mat='Steel', tone=STEEL):
    """A box at c, turned so that its depth points outwards at the angle a. size: across, deep, high."""
    e, n = np.array([-sin(a), cos(a), 0]), np.array([cos(a), sin(a), 0]); w, d, h = size; c = np.asarray(c, float); cw.strip([c - [0, 0, h/2], c + [0, 0, h/2]], [e]*2, [n]*2, ((-w/2, w/2), (-d/2, d/2)), mat=mat, tone=tone)


def rail(r, z, high=1.1, posts=48, w=.05, tone=WHITE, bars=3, mat='Paint'):
    for k in range(bars): ring(r, z + high*(k + 1)/bars, w*.55, mat, tone, n=72, k=4)
    for i in range(posts): a = tau*(i + .5)/posts; rod(polar(r, a, z - .05), polar(r, a, z + high), w, mat, tone)


def rain(P):
    """Weather on the concrete: clouds of grey, dark runs under the body and under the windows."""
    z = P[:, 2]; a = np.arctan2(P[:, 1], P[:, 0]); Q = np.stack([np.cos(a)*6, np.sin(a)*6, z*.10], 1); f = 1 - .11*glb.noise3(Q, .55, 21)*np.clip(1.2 - (155 - z)/70, .25, 1) - .07*glb.noise3(P, 9., 22) - .05*glb.noise3(P, 2.4, 23) - .13*np.exp(-np.maximum(z, 0)/3.)
    return np.stack([f, f*(1 - .012*glb.noise3(P, 5., 24)), f*(1 - .035*glb.noise3(P, 6., 25))], 1)


def shaft():
    Z = np.unique(np.concatenate([[S.Z0, 0.], np.arange(1.2, 155., 1.2), [155.3]])); lathe([(S.shaft(z), z) for z in Z], 'Concrete', CONCRETE, 96, weather=rain)


def opening(a, z, w, h, round_=False):
    """A small dark window in the shaft with its frame and sill."""
    r = float(S.shaft(z)); 
    if round_:
        q = [(cos(t), sin(t)) for t in tau*np.arange(16)/16]; e, n = np.array([-sin(a), cos(a), 0]), np.array([cos(a), sin(a), 0]); c = polar(r, a, z); ringp = lambda k, d: np.array([c + e*x*k*w/2 + np.array([0, 0, 1.])*y*k*w/2 + n*d for x, y in q])
        A, B, C, D = ringp(1.25, -.12), ringp(1.25, .10), ringp(1., .10), ringp(1., .03)
        for X, Y, o in ((A, B, 1), (B, C, 0), (C, D, -1)):
            for i in range(16): j = (i + 1) % 16; f = np.array([X[i], X[j], Y[j], Y[i]]); m = f.mean(0) - c; m = m - (m@n)*n; cw.plate(f, n if o == 0 else unit(m)*o, 'Concrete', np.array(CONCRETE)*.9)
        cw.plate(D, n, 'Dark', DARK); return
    for x, zz, ww, hh in ((-w/2 - .07, z, .14, h + .28), (w/2 + .07, z, .14, h + .28), (0, z + h/2 + .07, w, .14), (0, z - h/2 - .07, w, .14)): box(polar(r - .05, a, zz) + np.array([-sin(a), cos(a), 0])*x, a, (ww, .34, hh), 'Concrete', np.array(CONCRETE)*.9)
    box(polar(r - .09, a, z), a, (w + .02, .24, h + .02), 'Dark', DARK); box(polar(r + .03, a, z), a, (.06, .06, h), 'Paint', WHITE)


def glazed(r, z0, z1, n, lean=0., mat_post='Paint', post=.12, tone=WHITE, kind='room', skip=None):
    """A band of windows round the tower: a dark skin, single panes, posts between them."""
    f = Face(lambda a, b: np.stack([(r + lean*(b - z0))*np.cos(a), (r + lean*(b - z0))*np.sin(a), b], -1), lambda P: P*[1, 1, 0], step=.02); A = tau*np.arange(n + 1)/n; lathe([(r - .10, z0), (r - .10 + lean*(z1 - z0), z1)], 'Dark', DARK, n)
    lt.panes(f, A, np.array([z0]), np.array([z1]), kind=kind); lt.uprights(f, A[:-1], np.array([z0]), np.array([z1]), post, .05, .12, mat=mat_post, tone=tone)


def body():
    """The round body from below: bands of upright ribs that grow outwards, a dark strip of glass under each next one, the open gallery on top."""
    under = float(S.shaft(155.2)) - .05; lathe([(under + .06, 154.6), (under + .25, 154.7), (under + .25, 155.3)], 'Concrete', CONCRETE, 96)
    for r, z0, z1, z2, rg, zg in S.STOREYS:
        last = not rg; lathe([(under, z0 + .02), (under + .35, z0), (r - .55, z1 - .22), (r - .12, z1 - .12), (r, z1), (r, z2 - .28), (r + .10, z2 - .25), (r + .10, z2), (r - .34, z2)] + ([(r - .34, S.DOME[0][1]), (S.DOME[0][0] - .02, S.DOME[0][1])] if last else [(rg - .3, z2 + .12)]), 'Plate', PLATE, 120, size=2.4, soft=.93)
        n = 8*round(tau*r/.95/8)
        for i in range(n): a = tau*(i + .5)/n; box(polar(r + .045, a, (z1 + z2)/2 - .1), a, (.17, .19, z2 - z1 - .34), 'Plate', np.array(PLATE)*1.03)
        if not last: glazed(rg, z2 + .02, zg + .3, 8*round(tau*rg/1.05/8), post=.12); under = rg - .1
    r, z = S.STOREYS[-1][0], S.STOREYS[-1][3]
    for i in range(20): a = tau*(i + .3)/20; rod(polar(r - .15, a, z - .02), polar(r - .15, a, z + r_(i)*1.0), .09); box(polar(r - .05, a, z + .20), a, (.55, .35, .40), 'Light', (.42, .46, .50))
    lathe(S.DOME, 'Plate', np.array(PLATE)*1.05, 120, size=2.4, soft=.6)


def r_(i): return .8 + .9*((i*7) % 5)/5


def dome_windows(n=S.HOODS):
    """Dormers with a dark window each, all round the dome."""
    for i in range(n):
        a = tau*(i + .5)/n + S.NICHE; e, o = np.array([-sin(a), cos(a), 0]), np.array([cos(a), sin(a), 0]); z0, z1 = 177.55, 179.75; r0, w = 12.75, .92
        q = [(-w, 0.), (w, 0.), (w, 1.45), (w*.62, z1 - z0), (-w*.62, z1 - z0), (-w, 1.45)]; f = lambda k, d: np.array([polar(r0 - .28*y, a, z0) + e*x*k + np.array([0, 0, 1.])*(y*k + (1 - k)*1.1) + o*d for x, y in q])
        A, B, C, D = f(1.2, -3.4), f(1.2, .05), f(1., .05), f(1., -.14); n_ = len(q); slope = unit(o + np.array([0, 0, .28]))
        for X, Y, s in ((A, B, 1), (B, C, 0), (C, D, -1)):
            for j in range(n_): k = (j + 1) % n_; g = np.array([X[j], X[k], Y[k], Y[j]]); m = np.cross(g[1] - g[0], g[3] - g[0]); c = g.mean(0) - f(.5, 0).mean(0); c -= (c@o)*o; m = slope if s == 0 else unit(m)*np.sign(m@c)*s; cw.plate(g, m, 'Plate', np.array(PLATE)*1.02)
        cw.plate(D, slope, 'Glass', (.7, .7, .7), uv=np.column_stack([(np.array([x for x, _ in q])/w*.45 + .5 + i % 8)/8, (np.array([y for _, y in q])/2.2*.9 + 2.05)/4])); rod(D[0] + e*w + o*.03, D[3:5].mean(0) + o*.03, .08, 'Paint', WHITE)


def decks(r):
    """The drum over the dome, the upper platform like a dish, the lower one open and crowded with aerials."""
    R, z0, z1 = S.DRUM; lathe([(R, z0), (R, z1), (S.MAST[0][0] - .1, z1 + .35)], 'Paint', WHITE, 48, soft=.9)
    for z in np.arange(z0 + 2, z1 - 4, 2.4): ring(R + .02, z, .07, 'Paint', np.array(WHITE)*.85, 48, 4)
    rd, z = S.DECKS[1]; lathe([(R - .1, z - 4.0), (R + .5, z - 3.9), (rd - .8, z - 2.5), (rd, z - 2.3), (rd, z - .1), (rd - .1, z), (rd - .35, z), (rd - .35, z - .9), (R - .1, z - .9)], 'Paint', np.array(WHITE)*.80, 64, soft=.93)
    for i in range(24): a = tau*(i + .5)/24; box(polar(rd + .04, a, z - 1.2), a, (.16, .16, 1.9), 'Paint', np.array(WHITE)*.75)
    rl, y = S.DECKS[0]; lathe([(R - .1, y - .30), (rl, y - .30), (rl, y), (R - .1, y)], 'Steel', np.array(STEEL), 48, soft=.95); rail(rl - .1, y, 1.2, posts=36, w=.08, bars=3, tone=STEEL, mat='Steel'); lathe([(rl - 1., y + 2.6), (rl + .1, y + 2.6), (rl + .1, y + 2.8), (rl - 1., y + 2.8)], 'Steel', STEEL, 48, shut=True, size=2.4, soft=.9)
    for i in range(12): a = tau*(i + .5)/12; rod(polar(R - .05, a, y - 2.2), polar(rl - .6, a, y - .32), .18, 'Steel', STEEL); rod(polar(rl - .5, a, y - .05), polar(rl - .5, a, z - 2.5), .16); rod(polar(R - .05, a, y + 2.7), polar(rl - .9, a, y + 2.7), .12)
    for rd, z, n, lo in ((rl, y, 22, .3), (rl - .2, y + 2.7, 13, .8), (S.DECKS[1][0], S.DECKS[1][1], 15, .9)):
        top = z > 198
        for i in range(n):                     # aerials on poles that stand on the edge of the platform
            a = tau*(i + .25 + .4*r.random())/n; h = r.uniform(2.6, 5.4) if i % 5 else r.uniform(6., 9.5) if top else 5.; p = polar(rd + .15, a, z - r.uniform(.2, 1.6)); q = polar(rd + .15, a, z + h); rod(p, q, .14, 'Steel', STEEL); kind = r.integers(4)
            if kind == 0: [box(polar(rd + .42, a, z + h - 1.2 - 1.9*j), a, (.38, .20, 1.6), 'Paint', WHITE) for j in range(2 if h > 4.5 else 1)]
            elif kind == 1: [rod(polar(rd - .55, a, z + h - .3 - .5*j), polar(rd + .95, a, z + h - .3 - .5*j), .06) for j in range(5)]
            elif kind == 2: dish(polar(rd + .55, a, z + min(h*.45, 1.7)), a, r.uniform(.6, 1.2))
            else: box(polar(rd + .38, a, z + h*.7), a, (.5, .35, .9), 'Paint', np.array(WHITE)*.8)
    for a in (2.2, 5.1): box(polar(5.6, a, 199.2 + 4.2), a, (.75, .75, 8.4), 'Dark', (.05, .05, .055)); rod(polar(5.6, a, 207.), polar(5.6, a, 211.4), .12)       # two dark aerials that rise over the rim
    for i in range(8): a = tau*i/8 + .1; [box(polar(R + .28, a, zz), a, (1.1, .35, 1.6), 'Paint', WHITE) for zz in (191.2, 193.4)]


def dish(c, a, r):
    """A small drum aerial that looks outwards."""
    o, e = np.array([cos(a), sin(a), 0]), np.array([-sin(a), cos(a), 0]); q = lambda k, d: np.array([c + o*d + e*k*cos(t) + np.array([0, 0, k*sin(t)]) for t in tau*np.arange(14)/14]); A, B = q(r, -.25), q(r, .3)
    for i in range(14): j = (i + 1) % 14; g = np.array([A[i], A[j], B[j], B[i]]); cw.plate(g, unit(g.mean(0) - c - o*((g.mean(0) - c)@o)), 'Paint', WHITE)
    cw.plate(B, o, 'Paint', np.array(WHITE)*.95); cw.plate(A, -o, 'Paint', np.array(WHITE)*.7)


def mast():
    """Steel tubes with flanges, ladder and dipoles, red and white, thinner in four steps, and the round platforms at the steps."""
    end = {}
    for r, z0, z1, c in S.MAST:
        t = RED if c == 'r' else WHITE; lathe([(r, z0 - .001), (r, z1)], 'Paint', t, 24)
        for z in np.arange(z0 + 1.3, z1 - .4, 2.6 if r > .9 else 3.4): lathe([(r - .02, z - .10), (r + .09, z - .10), (r + .09, z + .10), (r - .02, z + .10)], 'Paint', np.array(t)*.92, 24, soft=.9)
        if r > .9:                             # panels with dipoles on four sides, as television masts have
            for z in np.arange(z0 + 1.3, z1 - 1.8, 2.6):
                for i in range(4): a = tau*i/4 + .4; box(polar(r + .16, a, z + 1.3), a, (r*.82, .22, 2.1), 'Paint', np.array(t)*.97); [rod(polar(r + .42, a, z + 1.3 + d) - r*.36*np.array([-sin(a), cos(a), 0]), polar(r + .42, a, z + 1.3 + d) + r*.36*np.array([-sin(a), cos(a), 0]), .07, 'Paint', np.array(t)*.9) for d in (-.65, 0., .65)]
        end[z1] = r
    for a_, b_ in zip(S.MAST[:-1], S.MAST[1:]):
        up = a_[0] > b_[0]; lathe([(a_[0], a_[2]), (a_[0] - .02, a_[2] + .05), (b_[0] - .02, a_[2] + .25)] if up else [(a_[0] - .02, a_[2] - .15), (b_[0] - .02, a_[2] - .02), (b_[0], a_[2])], 'Paint', WHITE if up or b_[3] == 'w' else RED, 24, soft=.95)
    lathe([(S.MAST[-1][0], S.TIP - .04), (.01, S.TIP)], 'Paint', WHITE, 24)
    for rr, z in S.RINGS:
        inner = min(r for r, z0, z1, _ in S.MAST if z0 <= z <= z1) - .05; w = max(.45, rr*.16); lathe([(rr - w, z - .12), (rr, z - .12), (rr, z), (rr - w, z)], 'Steel', STEEL, 48, shut=True, size=2.4, soft=.9)
        for i in range(8 if rr > 2 else 4): a = tau*(i + .5)/(8 if rr > 2 else 4); rod(polar(inner, a, z - .06), polar(rr - w + .1, a, z - .06), .14); rod(polar(inner, a, z - .06 - rr*.32), polar(rr - w*.6, a, z - .12), .10)
        ring(rr - .06, z + 1.1, .045, 'Steel', STEEL, 48, 4); ring(rr - .06, z + .55, .035, 'Steel', STEEL, 48, 4); [rod(polar(rr - .06, tau*i/16, z - .02), polar(rr - .06, tau*i/16, z + 1.1), .07) for i in range(16)]
        for i in range(4): a = tau*i/4 + .2; box(polar(rr + .05, a, z + .75), a, (.30, .30, .42), 'Lamp', (1., .10, .05))
    box((0, 0, S.TIP + .12), 0., (.30, .30, .34), 'Lamp', (1., .10, .05))


def windows():
    """Up each quarter, between the boxes of the foot: upright windows and round ones by turns, as the photographs show them; small lamps beside them."""
    for q in range(4):
        a = S.NICHE + q*pi/2
        for z, kind in ((65., 1), (82., 0), (102.5, 1), (123.3, 0), (145.5, 1)):
            opening(a, z, 1.0 if kind else 1.1, 1.0 if kind else 2.2, bool(kind)); box(polar(S.shaft(z) + .22, a + .42, z - .3), a + .42, (.45, .5, .35), 'Steel', STEEL)
        opening(a + pi/4, 24., 1., 2.); opening(a + pi/4, 44., 1., 1., True)


def build():
    r = np.random.default_rng(310); shaft(); windows(); body(); dome_windows(); decks(r); mast()
