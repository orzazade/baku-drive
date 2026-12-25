"""The Academy of Sciences in Baku (Mikayil Useynov, finished in 1966), measured in photographs (README.md, "How the sizes were found").
Sizes are given from the middle of the house: x to the right along the park front, y to the back, z up from the floor at the doors; metres. ROOT puts them
into the axes of the first model, where zero is the square in front of the steps."""
import numpy as np
from math import sin, cos, pi, tau, radians, hypot
import mason as m, gothic as g, letters
from mason import window, boxes, box, at, rect, lin, trim, under, point, around, moulding, flat, tube
from gothic import turned, sheet, level, cheek

T = np.array([lin(h) for h in ('cbbda2', 'c2b499', 'bcb098', 'd2c6ad', 'b4a890')])*(.95, 1., 1.09); m.TONES[:] = list(T*.45 + T.mean(0)*.55); m.TRIM = lin('ddd4c1'); m.MORTAR = T.mean(0)*.66
dice = np.random.default_rng(1966)
WHITE, FRAME, IRON, GILT, BRONZE, COOLER = lin('d9d4c4'), lin('6f5a48'), lin('5d5f60'), lin('c4b283'), lin('4a4238'), lin('dcdcd6')
RED = np.array([lin(h) for h in ('5f4b4d', '695354', '544446', '6e5759')])*(.92, 1., 1.05)        # porphyry of the piers and the foot
ROOT = dict(x=2.0, y=-.1, z=2.1)
DEEP, GROUND, TERRACE = -5.1, -2.1, -.9                                             # foot in the earth, square, terrace over the steps
BLOCK, HALF, TOP, LINE = 32.86, 19.2, 35.10, 31.73                                  # the wide middle blocks: plane, half width, cornice, thin ledge
SIDE = 23.0                                                                         # plane of the two long sides
TX, TI, TY, TJ, TTOP, TBAND = 24.25, 13.10, 30.12, 18.64, 41.35, 36.59               # towers: outer and inner side, front and back, cornice, band
BAR, BARX, BARY = 35.2, 30.4, 20.0                                                  # low bars at the four corners
BARTOP = {1: 22.75, -1: 21.2}                                                       # 1 the park front, -1 the back
LEDGE = {1: 15.2, -1: 13.7}                                                         # top of the white ledge over the arches
PITCH, PAIR = 5.38, 1.20
SINK = m.SINK

def wall(u0, u1, z0, z1, d, holes=(), **k):
    m.wall(u0, u1, z0, z1, d, holes, **k)
    zr = m.here[-1][0][2]
    if z0 + zr < m.NEAR - .5 and k.get('bevel', 1): H = [[tuple(map(float, p)) for p in h] for h in holes]; m.mortar(u0, u1, z0, min(z1, m.NEAR + .08), d - m.DEEP - .002, [h if m.area(h) > 0 else h[::-1] for h in H])

def opening(u, w, z0, z1, d=0., pointed=False, deep=.24, cols=(.5,), bars=(.72,), sill=True, cooler=0., wood=None):
    """A window with its cut edges, sill and, now and then, the box of a cooler under it. Returns the hole."""
    h = point(u, w, z0, z1, n=5, turn=62., rise=.95) if pointed else rect(u, w, z0, z1)
    around(h, [(0, -deep - .06), (0, 0)], d, skip_foot=False, stone=9, clean=.86); window(h, d - deep + .03, cols=cols, bars=bars, frame=.07, sash=.055, wood=FRAME*dice.uniform(.8, 1.2) if wood is None else wood)
    if sill: box(u - w/2 - .10, u + w/2 + .10, d - .03, d + .09, z0 - .13, z0 - .01, tone=trim(1)[0]*.95)
    if dice.random() < cooler:
        a = u + dice.choice((-.32, .05, .3))*w; z = z0 - .20; box(a - .41, a + .41, d + .06, d + .37, z - .56, z, mat='HeroPaint', tone=COOLER*dice.uniform(.78, 1.))
        turned_disc(a - .10, d + .372, z - .28, .21); box(a - .36, a + .36, d - .02, d + .08, z - .52, z - .46, mat='HeroPaint', tone=IRON)
    return h

def turned_disc(u, d, z, r, n=12):
    p = [(u + r*cos(tau*i/n), z + r*sin(tau*i/n)) for i in range(n)]; flat(p, d + .004, 'HeroPaint', COOLER*.28); around(p, [(0, 0), (0, .014), (.03, .014), (.03, 0)], d, 'HeroPaint', skip_foot=False, tone=COOLER*.7)

def strip(u0, u1, z0, z1, d, d0=0., sides=(1, 1)):
    """A flat pilaster standing d before a wall."""
    wall(u0, u1, z0, z1, d, bevel=None, joint=False)
    for u, s in ((u0, -1), (u1, 1)):
        if sides[0 if s < 0 else 1]: cheek(u, d0 - .05, d, z0, z1, s)

def broken(u0, u1, d, W, extra=0.):
    """The line of a ledge that steps out over the pilasters W: (from, to, how far)."""
    p = [(u0, d)]
    for a, b, o in W: p += [(a - extra, d), (a - extra, d + o), (b + extra, d + o), (b + extra, d)]
    p.append((u1, d)); q = [p[0]]
    for x in p[1:]:
        if hypot(x[0] - q[-1][0], x[1] - q[-1][1]) > 1e-4: q.append(x)
    return q

def lids(W, z, low, wide=.016):
    """Closes the top of the pilasters under a ledge that steps out over them."""
    for a, b, o in W:
        if o > 0: box(a - wide + .004, b + wide - .004, -.03, o + .004, z - low, z + .034, tone=trim(1)[0], bevel=0.)

CORNICE = [(0, -.98), (.05, -.96), (.07, -.62), (.12, -.60), (.14, -.50), (.30, -.36), (.34, -.30), (.50, -.24), (.52, -.05), (.44, .0), (.0, .03)]      # heights under the top
THIN = [(0, -.42), (.05, -.40), (.08, -.24), (.17, -.14), (.22, -.12), (.22, -.03), (.0, .03)]
BELT = [(0, -.86), (.05, -.84), (.07, -.60), (.13, -.58), (.13, -.44), (.20, -.36), (.34, -.20), (.38, -.18), (.38, -.04), (.0, .03)]
CAP = [(0, -.72), (.05, -.70), (.06, -.50), (.14, -.36), (.16, -.30), (.26, -.22), (.26, -.04), (.0, .02)]
TCAP = [(0, -.52), (.06, -.50), (.08, -.40), (.20, -.38), (.20, -.20), (.32, -.12), (.32, .0), (.0, .03)]
def up(prof, z): return [(o, h + z) for o, h in prof]
def teeth(path, z, out, w=.16, gap=.30, h=.16):
    """Small blocks under a cornice."""
    for (a, b), (c_, e) in zip(path[:-1], path[1:]):
        L = hypot(c_ - a, e - b); n = int(L/gap)
        if n < 2: continue
        t = (np.arange(n) + .5)/n; k = ((c_ - a)/L, (e - b)/L); N = (-k[1], k[0]); boxes(np.stack([a + (c_ - a)*t + N[0]*out, b + (e - b)*t + N[1]*out, np.full(n, z)], 1), (w, .16, h) if abs(k[0]) > .5 else (.16, w, h), tone=trim(n)*.96, bevel=0.)

def spire(u, d, z, high=2.9, w=.62):
    """A block, a hollow neck and a thin eight-sided point."""
    box(u - w/2, u + w/2, d - w/2, d + w/2, z - .03, z + .62, tone=trim(1)[0]*.86); t = trim(1)[0]*.84
    turned(u, d, [(w*.60, z + .60), (w*.62, z + .72), (w*.44, z + .84), (w*.33, z + 1.05), (w*.27, z + 1.35), (w*.10, z + high - .10), (.075, z + high - .07), (.055, z + high), (.004, z + high + .04)], 8, True, tone=t)

def bulb(u, d, z, w=.42, high=1.25):
    """A post with a pointed bud."""
    box(u - w/2, u + w/2, d - w/2, d + w/2, z - .03, z + high*.52, tone=trim(1)[0]*.86); a = z + high*.52
    turned(u, d, [(w*.62, a - .02), (w*.62, a + .05), (w*.26, a + .09), (w*.24, a + .15), (w*.56, a + .27), (w*.60, a + .36), (w*.40, a + .50), (w*.13, a + .62), (.004, a + .70)], 10, False, tone=trim(1)[0]*.82)

def crown(half, z, d=0.):
    """What stands on the cornice of a long wall: points at the ends and between the pairs, buds over the middle of each pair."""
    for i in range(7): bulb((i - 3)*PITCH, d - .30, z)
    for i in range(6): spire((i - 2.5)*PITCH, d - .32, z)
    for s in (-1, 1): spire(s*(half - .36), d - .32, z)

# --- the long walls ---------------------------------------------------------------------------------------------------------------------------------
def pairs(front):
    """Pilasters of the long walls: wide between the pairs of windows, narrow within a pair."""
    W = [((i - .5)*PITCH - .50, (i - .5)*PITCH + .50, .17) for i in range(-2, 4)] + [(i*PITCH - .24, i*PITCH + .24, .11) for i in range(-3, 4)]
    return sorted(W)

def long_wall(half, side, front, low, returns=(0., 0.)):
    """Seven pairs of windows. side 1: the park front with its tall windows, -1 the back and the two long sides. low: where this wall begins."""
    e = LEDGE[side]; rows = [(15.30, 17.05), (18.50, 20.42), (22.25, 24.15)] if side > 0 else [(13.95, 15.74), (17.55, 19.36), (21.07, 23.0), (24.83, 26.83)]
    if low < e - 1: rows = [(a - 3.6*k, a - 3.6*k + 1.9) for k in (3, 2, 1) for a in (13.95,)] + rows
    arcs = (25.78, 31.22) if side > 0 else (28.48, 30.42); U = [(i*PITCH + s*PAIR) for i in range(-3, 4) for s in (-1, 1)]; H, drips = [], []
    for u in U:
        for a, b in rows: H.append(opening(u, 1.62, a, b, cooler=.24 if a > 14 else .06)); drips.append((u - .9, u + .9, a - .13, .34, 1.1))
        H.append(opening(u, 1.42 if side > 0 else 1.34, *arcs, pointed=True, bars=(.17, .34, .51, .68, .84) if side > 0 else (.55,), cooler=.10 if side > 0 else .45)); drips.append((u - .8, u + .8, arcs[0] - .13, .34, 1.2))
        H.append(opening(u, .80, 32.88, 33.72, bars=(), cols=(.5,), sill=False))
    drips += [(-half, half, LINE - .42, .30, 1.6), (-half, half, TOP - .98, .30, .9)]
    W = pairs(front); z0 = e if low >= e - 1 else low
    wall(-half, half, z0, TOP, 0., H, drips=drips, bevel=None if z0 > 3 else .008, salt=int(dice.integers(50)))
    for a, b, o in W: strip(a, b, e - .02 if low >= e - 1 else low, LINE - .30, o)
    a0, a1 = returns
    line = broken(-half, half, 0., W, .012); q = ([(-half, -a0)] if a0 else []) + line + ([(half, -a1)] if a1 else [])
    moulding(q, up(THIN, LINE), stone=1.3); lids(W, LINE, .34); q = ([(-half, -a0)] if a0 else []) + [(-half, 0.), (half, 0.)] + ([(half, -a1)] if a1 else [])
    moulding(q, up(CORNICE, TOP), stone=1.3); teeth(q, TOP - .70, .09)
    crown(half, TOP, 0.)

# --- the great arches ---------------------------------------------------------------------------------------------------------------------------------
STEP, OPEN, SPRING, PEAK, HEAD, FOOTING = 5.80, 3.74, 11.25, 13.50, 9.98, 8.85       # spacing, width, spring, top, underside of the white blocks, foot of the capitals
WIDE, INNER = 15.35, 6.4                                                              # half width of the hall behind the piers, its depth
def great(u, w=OPEN, z0=HEAD, top=PEAK, n=12):
    """Nearly round, with a slight point."""
    h = w/2; side = [(h*cos(a), SPRING + (top - SPRING)*(sin(a)*.86 + .14*(1 - cos(a)))) for a in np.linspace(0, pi/2, n + 1)]; side[-1] = (0., top)
    return [(u - h, z0), (u + h, z0)] + [(u + x, z) for x, z in side] + [(u - x, z) for x, z in side[-2::-1]]

def capital(u, d, w, z0=FOOTING, z1=HEAD, half=False):
    """A gilded capital in four steps with a row of leaves."""
    d1 = d + w/2; d0 = d - w/2; k = [(0., 0.), (.05, .03), (.05, .10), (.01, .13), (.03, .42), (.12, .66), (.12, .72), (.20, .78), (.20, 1.0)]
    turned(u, d, [((w/2 + a)*2**.5, z0 + (z1 - z0)*f) for a, f in k], 4, True, 'HeroPaint', tone=GILT, start=pi/4)
    n = 7; h = (z1 - z0)*.30
    for s, (x, y) in enumerate(((0, 1), (1, 0), (-1, 0), (0, -1))):
        t = (np.arange(n) - (n - 1)/2)*w/n*1.02; o = w/2 + .045; c = np.stack([u + x*o + abs(y)*t, d + y*o + abs(x)*t, np.full(n, z0 + (z1 - z0)*.27)], 1)
        boxes(c, (w/n*.62, .07, h) if y else (.07, w/n*.62, h), 'HeroPaint', tone=GILT*1.1, bevel=.02)

def porphyry(u, d, w, z0, z1, deep=None):
    """A square pier of dark red stone, laid in drums."""
    deep = deep or w; n = max(1, round((z1 - z0)/1.25)); Z = np.linspace(z0, z1, n + 1)
    boxes([(u, d, (a + b)/2) for a, b in zip(Z[:-1], Z[1:])], [(w, deep, b - a - .008) for a, b in zip(Z[:-1], Z[1:])], 'HeroStep', tone=RED[dice.integers(0, 4, n)]*dice.uniform(.85, 1.15, n)[:, None], bevel=.012)
    box(u - w/2 + .02, u + w/2 - .02, d - deep/2 + .02, d + deep/2 - .02, z0, z1, mat='HeroStep', tone=RED[2]*.5, bevel=0.)

def hood(poly, d, r=.62, foot=True):
    around(poly, [(0, 0), (0, .05), (.10, .05), (.12, .11), (r - .16, .11), (r - .12, .17), (r - .03, .17), (r, .02), (r, 0)], d, skip_foot=foot, tone=m.TRIM*.98)

def portal(side):
    """Five arches on six red piers, the hall behind them with its doors and windows. Drawn for the park front; the back has the same, set lower."""
    e = LEDGE[1]; U = [(i - 2)*STEP for i in range(5)]; H = [great(u) for u in U]; P = [(i - 2.5)*STEP for i in range(6)]
    wall(-HALF, HALF, HEAD, e, 0., H, drips=[(-HALF, HALF, e - .86, .26, 1.4)])
    for s in (-1, 1): a, b = sorted((s*WIDE, s*HALF)); wall(a, b, TERRACE, HEAD, 0., drips=[(a, b, 11.0, .2, 2.)]); cheek(s*WIDE, -INNER, 0., TERRACE, HEAD, -s)
    prof = [(0, -INNER), (0, -INNER*.75), (0, -INNER*.5), (0, -INNER*.25), (0, 0)]
    for h in H: around(h, prof, 0., stone=.62, clean=.95)
    for u in U:                                       # white rings; where two meet they run into the white block over the pier
        r = great(u); ring = [p for p in r if p[1] >= SPRING - 1e-6]; white(ring, u)
    edges = [-WIDE] + [x for u in U for x in (u - OPEN/2, u + OPEN/2)] + [WIDE]
    under(list(zip(edges[::2], edges[1::2])), -INNER, 0., HEAD, tone=m.TRIM*.7)
    for a, b in zip(edges[::2], edges[1::2]):          # the blocks over the capitals
        a1, b1 = max(a, -WIDE) , min(b, WIDE); box(a1 + .004, b1 - .004, -.03, .10, HEAD - .02, SPRING + .02, tone=m.TRIM)
        moulding([(a1 - .0, 0.), (a1 - .0, .10), (b1, .10), (b1, 0.)], [(0, SPRING - .22), (.05, SPRING - .20), (.09, SPRING - .06), (.09, SPRING), (0, SPRING + .02)], tint=1.)
    for s in (-1, 1): moulding([(s*WIDE, 0.), (s*HALF, 0.)][::s], [(0, SPRING - .30), (.05, SPRING - .28), (.08, SPRING - .12), (.08, SPRING - .04), (0, SPRING + .02)])
    for i, u in enumerate(P):
        porphyry(u, -.80, 1.52, 0., FOOTING); capital(u, -.80, 1.46); porphyry(u, -INNER + .22, 1.30, 0., FOOTING, .50)
        turned_half(u, -INNER + .22)
    # the wall behind
    hole, HH = [], []
    for i, u in enumerate(U):
        q = [(x, z) for x, z in great(u, OPEN - .30, 11.80, PEAK - .16) if z >= SPRING]; lun = [(u - lune(11.80), 11.80), (u + lune(11.80), 11.80)] + [p for p in q if p[1] > 11.85]
        HH.append(lun); around(lun, [(0, -.22), (0, 0)], -INNER, skip_foot=False, stone=9, clean=.8); window(lun, -INNER - .2, cols=(.2, .4, .6, .8), bars=(.5,), wood=IRON*.6, frame=.06, kind=(0, 1, 8, 9))
        w = point(u, 2.16, 4.85, 9.85, n=7, turn=62., rise=1.0); HH.append(w); around(w, [(0, -.25), (0, 0)], -INNER, skip_foot=False, stone=9, clean=.85); window(w, -INNER - .22, cols=(.25, .5, .75), bars=(.2, .4, .6, .8), wood=IRON*.6, frame=.06, kind=(0, 1, 8, 9))
        ring = [p for p in w if p[1] > 7.9]; hoodline(ring, u, -INNER)
        for s in (-1, 1):
            x = u + s*1.42; box(x - .24, x + .24, -INNER - .02, -INNER + .34, 7.86, 8.10, mat='HeroPaint', tone=GILT); box(x - .20, x + .20, -INNER - .02, -INNER + .30, 4.62, 4.86, tone=m.TRIM*.95)
            turned(x, -INNER + .15, [(.17, 4.84), (.17, 4.95), (.125, 5.02), (.115, 7.50), (.15, 7.56), (.15, 7.62), (.19, 7.80), (.19, 7.88)], 10, False, tone=m.TRIM)
        box(u - 1.75, u + 1.75, -INNER - .02, -INNER + .36, 4.50, 4.64, tone=m.TRIM*.95)
        if i in (1, 2, 3):                             # doors in a dark red frame
            d = rect(u, 1.90, 0., 3.10); HH.append(d); around(d, [(0, -.42), (0, -.01), (0, .16)], -INNER, 'HeroStep', tone=RED[0]*.95); around(d, [(0, .16), (.18, .16), (.20, .22), (.52, .22), (.55, .16), (.62, .16), (.62, 0)], -INNER, 'HeroStep', tone=RED[1])
            box(u - 1.66, u + 1.66, -INNER - .02, -INNER + .32, 3.71, 4.02, mat='HeroStep', tone=RED[1]); box(u - 1.80, u + 1.80, -INNER - .02, -INNER + .44, 4.00, 4.16, mat='HeroStep', tone=RED[0]); door(u, 1.90, 3.10, -INNER - .30)
        else: HH.append(opening(u, 1.30, .95, 2.90, d=-INNER, bars=(.72,)))
    wall(-WIDE, WIDE, -.02, PEAK + .3, -INNER, HH, bevel=None, tint=.96)
    m.slab(-WIDE, WIDE, -INNER, .02, 0., mat='HeroStep', size=1.1, tint=.62)

def lune(z):
    """Half width of the vault at height z, a little inside it."""
    q = [(x, h) for x, h in great(0., OPEN - .30, 11., PEAK - .16) if x >= 0 and h >= SPRING]; q.sort(key=lambda p: p[1])
    return float(np.interp(z, [p[1] for p in q], [p[0] for p in q]))

def turned_half(u, d):
    w = 1.30; box(u - w/2 - .06, u + w/2 + .06, d - .22, d + .31, FOOTING, FOOTING + .28, mat='HeroPaint', tone=GILT*.9); box(u - w/2 - .01, u + w/2 + .01, d - .22, d + .27, FOOTING + .26, HEAD - .30, mat='HeroPaint', tone=GILT); box(u - w/2 - .16, u + w/2 + .16, d - .22, d + .40, HEAD - .32, HEAD + .01, mat='HeroPaint', tone=GILT*1.05)

def white(ring, u, w=.93):
    """The broad white band round an arch, in three steps, cut off half way to the next arch."""
    import carve as c
    prof = [(0, 0), (0, .08), (.12, .10), (.14, .17), (.56, .19), (.60, .27), (.82, .30), (.90, .24), (w, .20), (w, 0)]; path = ring if ring[0][0] > ring[-1][0] else ring[::-1]
    g.edge([(x, z) for x, z in path], prof, 0., tone=m.TRIM*1.02, shut=False)

def hoodline(ring, u, d, w=.52):
    path = ring if ring[0][0] > ring[-1][0] else ring[::-1]
    g.edge([(x, z) for x, z in path], [(0, 0), (0, .08), (.10, .09), (.12, .14), (w - .1, .14), (w, .09), (w, 0)], d, tone=m.TRIM*.98, shut=False)

def door(u, w, h, d):
    wood = lin('6a4526')
    for s in (-1, 1):
        a, b = sorted((u + s*.012, u + s*w/2)); box(a, b, d - .05, d, 0., h - .62, mat='HeroWood', tone=wood*dice.uniform(.9, 1.1), bevel=0.)
        for z0, z1 in ((.18, .85), (1.0, 2.3)): box(a + .14, b - .14, d - .01, d + .03, z0, z1, mat='HeroWood', tone=wood*1.12, bevel=.012)
        tube([(u + s*.10, d + .07, .95), (u + s*.10, d + .07, 1.35)], .018, 6, 'HeroPaint', GILT)
    box(u - w/2, u + w/2, d - .12, d - .06, 0., h - .60, mat='HeroWood', tone=wood*.2, bevel=0.)
    window(rect(u, w, h - .62, h), d + .02, cols=(.5,), bars=(), wood=wood, kind=(0, 1, 8, 9))

def sign(lines, uc, top=6.76, row=.57, high=.35, wide=.24):
    for i, t in enumerate(lines): w = sum(.62 if c == ' ' else 1. for c in t)*wide; letters.writing(t, uc - w/2, uc + w/2, top - high - i*row, high, .03, .05, 'HeroPaint', BRONZE)

# --- the four towers -------------------------------------------------------------------------------------------------------------------------------------
def tower_top(w0, w1, z0, holes=True, small=True):
    """One side of a tower from the band up: four pointed windows, cornice, rail."""
    uc = (w0 + w1)/2; H = [opening(uc + (i - 1.5)*2.47, 1.10, 37.03, 39.02, d=.06, pointed=True, bars=(.52,), cooler=.0) for i in range(4)]
    wall(w0 - .06, w1 + .06, TBAND, TTOP, .06, H, drips=[(w0, w1, TTOP - .5, .34, 1.3)] + [(h[0][0] - .1, h[1][0] + .1, 36.9, .25, .6) for h in H])
    if z0 < TBAND:
        rows = [(a, a + 1.97) for a in (32.76, 28.60, 24.84) if a > z0 + 1.2] if small else []
        R = [opening(uc + (i - 1.5)*2.47, 1.14, a, b, cooler=.12) for a, b in rows for i in range(4)]
        wall(w0, w1, z0, TBAND, 0., R, drips=[(w0, w1, TBAND, .58, 2.2)] + [(h[0][0] - .2, h[1][0] + .2, h[0][1] - .13, .28, 1.2) for h in R])

def rail(w0, w1, z, d):
    """Iron bars between the posts, two rails."""
    n = round((w1 - w0)/.21); t = w0 + (np.arange(n) + .5)*(w1 - w0)/n; boxes(np.stack([t, np.full(n, d), np.full(n, z + .47)], 1), (.045, .045, .80), 'HeroPaint', tone=WHITE*.9, bevel=0.)
    for h in (.09, .88): box(w0, w1, d - .035, d + .035, z + h - .03, z + h + .03, mat='HeroPaint', tone=WHITE*.9, bevel=0.)

def tower(sx, sy, front):
    """sx, sy: which corner. Its four sides, the cornice round them and what stands on it."""
    a, b, xc, yc = TX - TI, TY - TJ, sx*(TX + TI)/2, sy*(TY + TJ)/2; low = BARTOP[front]
    for turn, w, half in ((0, a/2, b/2), (1, b/2, a/2), (2, a/2, b/2), (3, b/2, a/2)):
        look = ((0, -1), (1, 0), (0, 1), (-1, 0))[turn]; outer = look[0]*sx > 0; front_ = look[1]*sy > 0
        with at(xc + look[0]*half, yc + look[1]*half, turn):
            if outer:                                      # the free side with windows in every storey; behind the bar it goes down to the earth
                tower_top(-w, w, low - .1); s = -sy        # towards the middle of the house
                k = BARY - TJ
            elif front_:                                   # over the block and the bar: plain
                tower_top(-w, w, TBAND); q = TX - HALF; e = sx*(1 if turn == 0 else -1); A, B = sorted((e*w, e*(w - q)))
                wall(A, B, low - .1, TBAND, 0., drips=[(A, B, TBAND, .58, 2.6)]); A, B = sorted((e*(w - q), -e*w)); wall(A, B, TOP - .3, TBAND, 0.)
            elif look[1]:                                  # to the middle of the house: a strip beside the long side
                tower_top(-w, w, TBAND); e = sx*(1 if turn == 0 else -1); A, B = sorted((e*w, e*(w - (TX - SIDE)))); wall(A, B, TOP - .3, TBAND, 0.); wall(A, B, DEEP, TOP - .3, 0.); A, B = sorted((e*(w - (TX - SIDE)), -e*w)); wall(A, B, TOP - .3, TBAND, 0.)
            else: tower_top(-w, w, TOP - .3, small=False)
            path = [(-w - .06, .06), (w + .06, .06)]; teeth(path, TTOP - .30, .13)
            for i in range(-1, 2): bulb(i*2*w/4, -.24, TTOP, .46, 1.62)
            P = [-w + .55, -w/2 - .23, -w/2 + .23, -.23, .23, w/2 - .23, w/2 + .23, w - .55]
            for i in range(0, 8, 2): rail(P[i], P[i + 1], TTOP, -.24)
    with at(xc, yc):
        q = [(-a/2 - .06, -b/2 - .06), (-a/2 - .06, b/2 + .06), (a/2 + .06, b/2 + .06), (a/2 + .06, -b/2 - .06)]
        moulding(q, up(TCAP, TTOP), closed=True, stone=1.3); q = [(x - np.sign(x)*.06, y - np.sign(y)*.06) for x, y in q]; moulding(q, [(0, TBAND - .10), (.05, TBAND - .08), (.10, TBAND - .02), (.10, TBAND + .02), (.05, TBAND + .04)], closed=True)
        roof(-a/2 - .05, a/2 + .05, -b/2 - .05, b/2 + .05, TTOP + .036)
        for x in (-1, 1):
            for y in (-1, 1): spire(x*(a/2 - .24), y*(b/2 - .24), TTOP, 3.35, .72)

# --- the low bars at the corners ------------------------------------------------------------------------------------------------------------------------------
def bar(sx, front):
    """front 1: beside the park front, -1 beside the back."""
    top, e = BARTOP[front], LEDGE[front]; Z = [t - 3.5*k for t in (20.9 - (0 if front > 0 else 1.6),) for k in range(6)]; low = TERRACE if front > 0 else GROUND
    U = [2.0 + i*2.65 for i in range(4)]; L = BARX - HALF; f = sx if front > 0 else -sx         # from the block outwards
    def side(u): return f*(u - L/2)
    with at(sx*(HALF + BARX)/2, -front*BAR, 0 if front > 0 else 2):
        H = [opening(side(u), 1.06, z - 1.9, z, cols=(.5,), bars=(.74,), cooler=.16) for u in U for z in Z if z - 1.9 > low + .5]
        W = sorted([tuple(sorted((side(u + .80), side(u + 1.85)))) + (.17,) for u in U[:3]] + [tuple(sorted((side(0.), side(1.15)))) + (.0,)]); W = [w for w in W if w[2] > 0]
        wall(-L/2, L/2, DEEP, top, 0., H, drips=[(-L/2, L/2, top - .7, .32, 1.2), (-L/2, L/2, e - .86, .3, 1.2)] + [(h[0][0] - .2, h[1][0] + .2, h[0][1] - .13, .26, 1.) for h in H])
        for a, b, o in W: strip(a, b, low, top - .45, o)
        back = BAR - BLOCK; path = broken(-L/2, L/2, 0., W, .012); inner = [(side(0.), -back)]; far = [(side(L), -(BAR - BARY))]
        path = (inner + path + far) if f > 0 else (far + path + inner)
        moulding(path, up(CAP, top), stone=1.2); moulding(path, up(BELT, e), stone=1.2); lids(W, top, .50); lids(W, e, .30); moulding(path, [(0, SPRING - .30 - (0 if front > 0 else 1.4)), (.05, SPRING - .28 - (0 if front > 0 else 1.4)), (.08, SPRING - .12 - (0 if front > 0 else 1.4)), (0, SPRING - (0 if front > 0 else 1.4))])
        for i, u in enumerate((3.35, 6.0, 8.65)): bulb(side(u), -.26, top, .40, 1.1)
        spire(side(.34), -.30, top, 2.45, .56); spire(side(L - .34), -.30, top, 2.45, .56)
        foot(-L/2, L/2, 0., low); [foot(a, b, o, low, .008, .012) for a, b, o in W]
    with at(sx*HALF, -front*(BAR + BLOCK)/2, 3 if sx > 0 else 1):     # the return beside the block
        w = (BAR - BLOCK)/2; wall(-w, w, DEEP, top, 0.); foot(-w, w, 0., low)
    with at(0, 0): box(*sorted((sx*(HALF + .0145), sx*(HALF + .10))), *sorted((front*(BLOCK - .10), front*(BLOCK + .30))), GROUND, top - .3, bevel=0., tone=m.MORTAR)      # mortar behind the inner corner
    D = BAR - BARY
    with at(sx*BARX, -front*(BAR + BARY)/2, 1 if sx > 0 else 3):
        k = 1 if (sx > 0) == (front > 0) else -1                         # +u goes away from the street front when k is 1
        H = [opening(i*2.95, 1.10, z - 1.9, z, cooler=.1) for i in (-1.4, 0., 1.4) for z in Z if z - 1.9 > 8.9]
        wall(-D/2, D/2, DEEP, top, 0., H, drips=[(-D/2, D/2, top - .7, .32, 1.2)] + [(h[0][0] - .2, h[1][0] + .2, h[0][1] - .13, .26, 1.) for h in H])
        for i in (-1, 0, 1): bulb(i*3.6, -.26, top, .40, 1.1)
        spire(k*(D/2 - .34), -.30, top, 2.45, .56)
    with at(sx*(TX + BARX)/2, -front*BARY, 2 if front > 0 else 0):       # the side to the middle of the house
        w = (BARX - TX)/2; H = [opening(i*1.4, 1.06, z - 1.9, z) for i in (-1, 1) for z in Z if z - 1.9 > GROUND + .5]; wall(-w, w, DEEP, top, 0., H); moulding([(-w, 0.), (w, 0.)], up(CAP, top)); foot(-w, w, 0., GROUND)
    with at(sx*TX, -front*(BARY + TJ)/2, 1 if sx > 0 else 3): w = (BARY - TJ)/2; wall(-w, w, DEEP, top - .1, 0.); foot(-w, w, 0., GROUND)
    roof(*sorted((sx*(HALF + .002), sx*(BARX - .006))), *sorted((-front*(TJ + .5), -front*(BAR - .006))), top + .036)
    with at(0, 0): [box(*sorted((sx*(BARX - .055), sx*(BARX - .0145))), *sorted((front*(y - e*.0145), front*(y - e*.055))), GROUND, top - .3, bevel=0., tone=m.MORTAR) for y, e in ((BAR, 1), (BARY, -1))]      # mortar behind the corners
    # what is left of the wing in the map data: lower than the trees
    end = 44. if sx > 0 else 48.; t2 = 8.6; y0, y1 = BARY + .3, BAR - .3; L2 = end - BARX
    with at(sx*(BARX + end)/2, -front*y1, 0 if front > 0 else 2): plain(L2/2, t2, front, low=GROUND)
    with at(sx*(BARX + end)/2, -front*y0, 2 if front > 0 else 0): plain(L2/2, t2, front, low=GROUND)
    with at(sx*end, -front*(y0 + y1)/2, 1 if sx > 0 else 3): plain((y1 - y0)/2, t2, front, low=GROUND)
    a, b = sorted((sx*BARX, sx*end)); q = [(a, -y1), (a, -y0), (b, -y0), (b, -y1)] if front > 0 else [(a, y0), (a, y1), (b, y1), (b, y0)]
    line = [(sx*BARX, y0), (sx*end, y0), (sx*end, y1), (sx*BARX, y1)]; line = [(x, front*y) for x, y in line]                                   # d runs to the front
    if sx*front > 0: line = line[::-1]
    moulding(line, up(CAP, t2), stone=1.2); roof(*sorted((sx*BARX, sx*end)), *sorted((-front*y0, -front*y1)), t2 + .036)

def plain(w, top, front, low):
    n = max(2, round(2*w/2.9)); U = (np.arange(n) - (n - 1)/2)*2*w/n; H = [opening(u, 1.2, z, z + 1.9, cooler=.08) for u in U for z in (1.6, 5.1)]
    wall(-w, w, DEEP, top, 0., H, drips=[(-w, w, top - .7, .32, 1.2)] + [(h[0][0] - .2, h[1][0] + .2, h[0][1] - .13, .26, 1.) for h in H]); foot(-w, w, 0., low)

def foot(u0, u1, d, low, top=0., over=.084):
    """The dark red foot of the walls, a little over the corners."""
    side = abs(m.here[-1][1][0]) > .5; over += .004*side; u0, u1 = u0 - over, u1 + over; top -= .004*side
    n = max(1, round((u1 - u0)/1.3)); X = np.linspace(u0, u1, n + 1); lo = DEEP
    boxes([((a + b)/2, d, (lo + top)/2) for a, b in zip(X[:-1], X[1:])], [(b - a, .16, top - lo) for a, b in zip(X[:-1], X[1:])], 'HeroStep', tone=RED[dice.integers(0, 4, n)]*dice.uniform(.85, 1.15, n)[:, None], bevel=.01)

def roof(x0, x1, y0, y1, z, tile=3.6):
    """A closed roof: a body and sheets of felt on it, each with its own shade. z is the top."""
    box(x0, x1, -y1, -y0, z - .40, z - .012, mat='HeroRoof', tone=m.TRIM*.40, bevel=0.); nx, ny = max(1, round((x1 - x0)/tile)), max(1, round((y1 - y0)/tile)); w, h = (x1 - x0)/nx, (y1 - y0)/ny
    c = [(x0 + (i + .5)*w, -y0 - (j + .5)*h, z - .03) for i in range(nx) for j in range(ny)]; boxes(c, (w - .008, h - .008, .06), 'HeroRoof', tone=m.tones(len(c), .5)*.62*(1 + dice.normal(0, .05, len(c)))[:, None], bevel=0.)

# --- all together ------------------------------------------------------------------------------------------------------------------------------------------------
def front():
    with at(0, -BLOCK):
        long_wall(HALF, 1, True, LEDGE[1], (BLOCK - TY, BLOCK - TY)); portal(1); ledge(1)
        sign(('AZƏRBAYCAN', 'MİLLİ', 'ELMLƏR', 'AKADEMİYASI'), -17.15); sign(('THE NATIONAL', 'ACADEMY', 'OF SCIENCES', 'OF AZERBAIJAN'), 17.0)
    steps()

def back():
    with at(0, BLOCK, 2):
        long_wall(HALF, -1, True, LEDGE[-1], (BLOCK - TY, BLOCK - TY))
        with at(0, 0, 0, LEDGE[-1] - LEDGE[1]): portal(-1); ledge(1)
    with at(0, BLOCK, 2): stair(WIDE + .9, LEDGE[-1] - LEDGE[1], GROUND, 1.0)

def ledge(side):
    e = LEDGE[1]; q = [(-HALF, 0.), (HALF, 0.)]; moulding(q, up(BELT, e), stone=1.3); teeth(q, e - .51, .16)

def returns():
    """The narrow sides of the blocks between bar and tower."""
    for front in (1, -1):
        for sx in (-1, 1):
            with at(sx*HALF, -front*(BLOCK + TY)/2, 1 if sx > 0 else 3): w = (BLOCK - TY)/2; wall(-w, w, BARTOP[front] - .1, TOP, 0., drips=[(-w, w, LINE - .4, .3, 1.6)])

def sides():
    for sx in (-1, 1):
        with at(sx*SIDE, 0, 1 if sx > 0 else 3):
            long_wall(TJ, -1, False, DEEP); q = [(-TJ, 0.), (TJ, 0.)]; moulding(broken(-TJ, TJ, 0., pairs(False), .012), up(BELT, LEDGE[-1])); lids(pairs(False), LEDGE[-1], .30); foot(-TJ, TJ, 0., GROUND); [foot(a, b, o, GROUND, .008, .012) for a, b, o in pairs(False)]

def stair(half, z0, z1, d0, rise=.15, tread=.32):
    """Steps down from z0 to z1, on three sides, beginning d0 before the wall."""
    n = max(1, round((z0 - z1)/rise)); h = (z0 - z1)/n
    for i in range(n):
        o = i*tread; box(-half - o, half + o, -.4 - .011*i, d0 + o, DEEP - .011*i, z0 - i*h - (.0 if i else .004), mat='HeroStep', tone=lin('9a9187')*dice.uniform(.9, 1.08), bevel=.012)

def steps():
    with at(0, -BLOCK):
        d = BAR - BLOCK
        stair(WIDE - .06, -.004, TERRACE, .45); D = d + 1.25; n = 8; h = (TERRACE - GROUND)/n
        for i in range(n):
            o = i*.32; Z = TERRACE - i*h; w = 25. + o; cells(-w, w, -.3, D + o, Z, i)

def cells(a, b, d0, d1, z, i):
    box(a, b, d0 - .013*i, d1, DEEP - .2 - .011*i, z, mat='HeroStep', tone=lin('a59d92')*dice.uniform(.92, 1.06), bevel=.012)

def roofs():
    z = TOP + .036; roof(-HALF, HALF, -BLOCK, -TJ - .002, z); roof(-HALF, HALF, TJ + .002, BLOCK, z); roof(-SIDE, SIDE, -TJ, TJ, z)
    with at(0, 0):                                      # low houses over the stairs and lifts, and vents; not to be seen from any street
        for x, y, w, d, h in ((-7., 9., 6.5, 4.2, 2.7), (8., 9., 6.5, 4.2, 2.7), (0., -10., 9., 4.0, 2.4)):
            box(x - w/2, x + w/2, y - d/2, y + d/2, z - .1, z + h, tone=T.mean(0)*.9, bevel=0.); box(x - w/2 - .25, x + w/2 + .25, y - d/2 - .25, y + d/2 + .25, z + h - .02, z + h + .16, mat='HeroRoof', tone=lin('8d8a84'), bevel=0.)
        for i in range(14):
            x, y = dice.uniform(-18, 18), dice.uniform(-26, 26)
            if abs(y) - 9 < 4 and abs(y) > 5: y = 0.
            box(x - .4, x + .4, y - .4, y + .4, z - .1, z + dice.uniform(.6, 1.1), tone=T.mean(0)*.85, bevel=0.)

def towers():
    for sx in (-1, 1):
        for f in (1, -1): tower(sx, -f, f)
def bars():
    for sx in (-1, 1):
        for f in (1, -1): bar(sx, f)

def hull():
    """The plain shape that cars bump into."""
    x, y, z = ROOT['x'], ROOT['y'], ROOT['z']
    def B(x0, x1, y0, y1, z0, z1): m.hull_box(x0 + x, x1 + x, y0 + y, y1 + y, z0 + z, z1 + z)
    B(-HALF, HALF, -BLOCK + INNER, BLOCK - INNER, DEEP, TOP); B(-SIDE, SIDE, -TJ, TJ, DEEP, TOP)
    for f in (1, -1):
        s = -f; dz = 0 if f > 0 else LEDGE[-1] - LEDGE[1]; yy = lambda a, b: sorted((s*a, s*b))
        B(-HALF, HALF, *yy(BLOCK - INNER, BLOCK), HEAD + dz, TOP); B(-WIDE, WIDE, *yy(BLOCK - INNER, BLOCK + .4), DEEP, dz)
        for q in (-1, 1): B(*sorted((q*WIDE, q*HALF)), *yy(BLOCK - INNER, BLOCK), DEEP, HEAD + dz)
        for i in range(6): u = (i - 2.5)*STEP; B(u - .78, u + .78, *yy(BLOCK - .02, BLOCK - 1.6), dz, HEAD + dz)
        for q in (-1, 1):
            B(*sorted((q*TI, q*TX)), *yy(TJ, TY), DEEP, TTOP + .9); B(*sorted((q*HALF, q*BARX)), *yy(BARY, BAR), DEEP, BARTOP[f] + .5); B(*sorted((q*BARX, q*(44. if q > 0 else 48.))), *yy(BARY + .3, BAR - .3), DEEP, 8.6)
    for i in range(3): m.hull_box(-25 - i*.9 + x, 25 + i*.9 + x, -BAR - 1.25 - i*.85 + y, -BLOCK + .3 + y, DEEP + z, TERRACE + z - .4*i)
    m.hull_box(-WIDE - .5 + x, WIDE + .5 + x, -BLOCK - 1.5 + y, -BLOCK + .3 + y, DEEP + z, -.45 + z)
