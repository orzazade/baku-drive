"""The Philharmonic hall in Baku, laid out from photographs (README.md, "How the sizes were found").
x to the right along the front, y to the back; the same middle as the first model. Heights in this file count from .35 m below the paving at the entrance (LIFT)."""
import numpy as np
from math import sin, cos, pi, tau, sqrt, atan2, hypot
import mason as m, carve as c, painted as p
from mason import window, boxes, box, flat, rib, tube, at, rect, arch, disc, lin
from carve import arc, plate, edge, relief, stroke, leaf, ribbon, curl, balls, capital, dish, dome, fruit
from painted import roses, wave, side, turned, rust, string, cornice, skin, deck, body, cut, ellipse, dentils, rail, pier, lattice, scales, gore, roof, swag, rosette, urn, bowl, ionic
from letters import writing
_rail = rail
def rail(*a, **k): k['n'] = min(k.get('n', 8), 7); return _rail(*a, **k)          # seven sides are enough for balusters and keep the file under 60 MB

dice = np.random.default_rng(1912)
Y, W = np.array([.635, .434, .172]), lin('d9d6cc'); p.YELLOW, p.WHITE = Y, W; m.TRIM = W; m.MORTAR = W*.5; m.TONES[:] = [W*k for k in (1, .985, 1.01, .97, 1.02)]
GOLD, SCALE, BROWN, RED, IRON, STONE = lin('c39a3c'), lin('978968'), lin('4c251a'), lin('4a211c'), lin('201e1c'), lin('b9b2a2')
OLD = lin('9a8450')          # scales that kept a little more of their gold: apse, bay, galleries
PIPE = lin('a08a5c'); LIFT, FOOT = .35, -6.9
X0 = 2.1                                    # the middle of hall, towers and dome
RY, RA, RB = -15.3, 13.8, 10.5              # ground floor ring: middle, half axes of the wall
DY, DA, DB = -13.8, 13.86, 8.8              # upper oval of the hall
TX, TY, TH = 14.57, -12.59, 2.23            # towers: from the middle, half width
LEDGE = 6.5
def right(y): return 31.75 - .03*(y + 11.47)       # Niyazi street does not run quite square to the front
def left(y): return -30.9 + .039*(y + 11.47)       # nor does the park side

# profile of the ground floor, foot to ledge
COURSE = .386364                            # one course of the lines in the plaster; twenty of them from the white band down into the ground
def low(rusty=True, start=1.25 - 20*COURSE):
    w = [(0, FOOT, Y)] + (rust(start, 1.25, COURSE) if rusty else [(0, 1.25, Y)]) + string(1.25, .27, .09) + (rust(1.53, 5.25) if rusty else [(0, 1.54, Y)]) + string(5.25, .36, .15) + [(0, 5.62, Y)] + LEDGES; return w
LEDGES = [(0, 5.98, W), (.05, 5.98, W), (.05, 6.04, W), (.10, 6.10, W), (.12, 6.18, W), (.27, 6.21, W), (.27, 6.31, W), (.36, 6.38, W), (.38, 6.44, W*.62), (0, LEDGE, W*.62)]
def upper(top, z0=LEDGE, s=11.1, k=11.7, high=.68, out=.40, cap=True):
    """Upper walls: yellow, a white band, a cornice, a breastwork with a white cap."""
    r = [(0, z0 - .25, Y), (0, s, W)] + string(s, .34, .10) + [(0, s + .35, Y)] + cornice(k, high, out)
    return r + [(0, k + high + .01, Y)] + ([(0, top - .34, W), (.05, top - .32, W), (.05, top - .20, W), (.10, top - .13, W), (.10, top - .05, W*.62), (0, top, W*.62)] if cap else [(0, top, Y)])
RAIN = [(LEDGE - .3, .20, .7), (5.25, .16, .6), (1.25, .15, .6)]


def beam(path, off, rows, z0, ext=.3, thick=.25, top=.012, **k):
    """A band that runs straight on before a wall, over the heads of columns: a closed body, off: how far its face stands before the wall."""
    P = np.array(path, float); t = np.diff(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; P[0] -= t[0]*ext; P[-1] += t[-1]*ext; e = np.stack([t[:, 1], -t[:, 0]], 1); a, b = np.concatenate([e[:1], e]), np.concatenate([e, e[-1:]]); v = a + b; M = v/(v*b).sum(1)[:, None]
    Q = np.concatenate([P + M*off, (P - M*thick)[::-1]]); R = [(0, z0, rows[0][2])] + [(o, z + top, c_) for o, z, c_ in rows]; skin(Q, R, None, True, **k); deck(Q, z0, rows[0][2], up=False); deck(Q, R[-1][1], STONE*.8); return Q

# --- windows ------------------------------------------------------------------------------------------------------------------------------------------
def sash(shape, d=-.16, cols=(.5,), bars=(.72,), wood=None, frame=.07, kind=None, sash_=.05):
    window(m.grow(shape, .02), d, cols=cols, bars=bars, frame=frame, sash=sash_, wood=BROWN*dice.uniform(.9, 1.15) if wood is None else wood, kind=kind)

def trim_(shape, wide=.10, deep=.30, tone=None, out=.014, skip=False):
    """The cheeks of an opening and a flat rim on the wall round it. Returns the hole to cut."""
    q = c.closed(shape); edge(q, [(0, -deep), (0, out), (wide, out), (wide, -.04)], 0, tone=Y if tone is None else tone); return m.grow(q, wide*.55)

def plainwin(u, w, z0, z1, cols=(.5,), bars=(.70,), sill=True, tone=None, kind=None, wide=.10):
    q = rect(u, w, z0, z1); sash(q, cols=cols, bars=bars, kind=kind); h = trim_(q, wide, tone=tone)
    if sill: box(u - w/2 - .09, u + w/2 + .09, -.12, .10, z0 - .075, z0 + .012, tone=W)
    return h

def lowarch(u, w, z0, z1, rise=.20, sill=True):
    """A cellar window with a flat arch."""
    r = (w*w/4 + rise*rise)/(2*rise); a = np.degrees(np.arcsin(w/2/r)); q = [(u - w/2, z0), (u + w/2, z0), *map(tuple, arc((u, z1 - r), r, 90 - a, 90 + a, 8))]; sash(q, cols=(.5,), bars=(.55,)); h = trim_(q, .09)
    if sill: box(u - w/2 - .08, u + w/2 + .08, -.12, .08, z0 - .07, z0 + .012, tone=W)
    return h

def fan(u, r, spring, d, wood, spokes=5, ring=.42):
    """The half round light over a transom: glass, spokes, a small half ring."""
    k = (int(dice.integers(0, 32)),); q = [(u - r - .02, spring), (u + r + .02, spring), *[(u + (r + .02)*cos(pi*i/18), spring + (r + .02)*sin(pi*i/18)) for i in range(1, 18)]]
    window(q, d, cols=(), bars=(), frame=.075, wood=wood, kind=k); a = pi*np.arange(1, spokes)/spokes
    for x in a: rib([(u + r*ring*cos(x), spring + r*ring*sin(x)), (u + (r - .05)*cos(x), spring + (r - .05)*sin(x))], .05, d - .06, .055, 'HeroWood', wood)
    rib(arc((u, spring), r*ring, 0, 180, 10), .05, d - .06, .062, 'HeroWood', wood); return k

def archwin(u, r, z0, spring, deep=.30, cols=(1/3, 2/3), bars=(.55,), white=True, imposts=.5, key=True, wood=None, frame=.17, door=False, blind=False):
    """A round window with a white arch round it, imposts at its sides and a keystone. Returns the hole."""
    q = arch(u, r, z0, spring, 20); wood = BROWN*dice.uniform(.9, 1.15) if wood is None else wood; d = -.18 if deep > .25 else -deep*.6
    if blind: flat(m.grow(q, .03), -.13, tone=W*.97); deep = .16
    else:
        k = fan(u, r, spring, d, wood); window(rect(u, 2*r + .04, z0 - .02, spring - .05), d, cols=cols, bars=bars, frame=.08, sash=.055, wood=wood, kind=k); box(u - r, u + r, d - .08, d + .03, spring - .07, spring + .05, mat='HeroWood', tone=wood)
    t = W if white else Y; edge(q, [(0, -deep), (0, .012), (.03, .012), (.03, -.05)], 0, tone=t)
    if white:
        edge([(u + r, spring), *[(u + r*cos(pi*i/22), spring + r*sin(pi*i/22)) for i in range(1, 22)], (u - r, spring)], [(-.006, -.05), (-.006, .02), (.02, .05), (frame*.55, .05), (frame*.62, .075), (frame, .085), (frame, -.05)], 0, tone=W, shut=False)
        if imposts:
            for s in (-1, 1): a, b = sorted((u + s*(r - .012), u + s*(r + imposts))); skin_box(a, b, spring - .26, spring + .02, .09)
        if key: m.solid([(u - .09, spring + r - .10), (u + .09, spring + r - .10), (u + .16, spring + r + frame + .19), (u - .16, spring + r + frame + .19)], -.05, .15, tone=W); box(u - .19, u + .19, -.05, .19, spring + r + frame + .16, spring + r + frame + .25, tone=W); rib([(u - .06, spring + r + .02), (u - .05, spring + r + frame + .1)], .05, .149, .03, tone=W); rib([(u + .06, spring + r + .02), (u + .05, spring + r + frame + .1)], .05, .149, .03, tone=W)
    return m.grow(q, .016)

def skin_box(a, b, z0, z1, out):
    """A short piece of string course: an impost."""
    h = z1 - z0; box(a, b, -.05, out*.55, z0, z0 + h*.45, tone=W); box(a - .005, b + .005, -.05, out*.75, z0 + h*.42, z0 + h*.75, tone=W); box(a - .015, b + .015, -.05, out, z0 + h*.72, z1, tone=W)

def pediment(u, w, z0, z1, top):
    """A small window with a frame, two scrolls and a gable, as at the feet of the towers."""
    q = rect(u, w, z0, z1); sash(q, bars=(.68,)); edge(q, [(0, -.30), (0, .05), (.03, .07), (.10, .07), (.13, .10), (.20, .10), (.20, -.05)], 0, tone=W); h = m.grow(q, .10); b = w/2 + .20
    for s in (-1, 1): box(*sorted((u + s*b, u + s*(b + .15))), -.05, .05, z0 - .20, z1 + .30, tone=W); box(*sorted((u + s*(b + .0), u + s*(b + .16))), -.05, .20, z1 + .30, z1 + .62, tone=W); balls([(u + s*(b + .08), .19, z1 + .37), (u + s*(b + .08), .21, z1 + .56)], .07, 8, tone=W)
    box(u - b, u + b, -.05, .04, z1 + .20, z1 + .62, tone=W); g = z1 + .62; e = b + .34; box(u - e - .04, u + e + .04, -.05, .32, g - .08, g + .10, tone=W); m.solid([(u - e + .1, g + .09), (u + e - .1, g + .09), (u, top - .10)], -.05, .10, tone=Y)
    edge([(u + e, g + .02), (u, top), (u - e, g + .02)], [(-.10, -.05), (-.10, .24), (-.03, .30), (.02, .30), (.02, -.05)], 0, tone=W, shut=False); box(u - b - .05, u + b + .05, -.05, .12, z0 - .26, z0 - .18, tone=W); return h


# --- the low floor, all round ------------------------------------------------------------------------------------------------------------------------------
PAIRS = [(28.2, 40.8), (53.5, 66.8), (77.5, 91.)]                  # where the columns of the ring stand, two and two with a window between them
def ring(a): return ellipse(X0, RY, RA, RB, a)
def outline():
    """The ground floor against the clock, and the names of its pieces."""
    L = []; add = lambda name, *q: L.append((name, q))
    add('porch', -20.4, -18.1); add('ring', *ring([-74.5])[0])
    for a in (-66.8, -53.5, -40.8, -28.2): add('gap' if a in (-53.5, -28.2) else 'pair', *ring([a])[0])
    L[1] = ('gap', L[1][1]); add('attic', X0 - 5.9, -24.6); add('front', X0 - 5.9, -26.2)
    for i, w in enumerate((-90, -54, -18, 18, 54, 90)): add('front' if i == 5 else 'apse', X0 + 3.6*sin(np.radians(w)), -26.2 - 2.6*cos(np.radians(w)))
    add('attic', X0 + 5.9, -26.2); add('gap', X0 + 5.9, -24.6)
    for a in (28.2, 40.8, 53.5, 66.8, 77.5): add('pair' if a in (28.2, 53.5, 77.5) else 'gap', *ring([a])[0])
    add('gap', X0 + 13.95, -15.10); add('tower', X0 + 17.05, -15.05); add('link', X0 + 17.05, -11.47); add('bayside', 23.6, -11.47); add('bay', 25.0, -13.8); add('bayside', 28.7, -13.8); add('c1front', 30.1, -11.47); add('c1', right(-11.47), -11.47)
    add('step', right(-6.3), -6.3); add('street', right(-6.3) - .14, -6.3); add('step', right(10.2) - .14, 10.2); add('c2', right(10.2), 10.2); add('c2back', right(14.9), 14.9); add('c2in', 21.75, 14.9); add('garden', 21.75, 9.3)
    add('c2in', -19.5, 9.3); add('c2backL', -19.5, 14.3); add('c2L', left(14.3), 14.3); add('step', left(10.2), 10.2); add('park', left(10.2) + .14, 10.2); add('step', left(-6.3) + .14, -6.3); add('c1L', left(-6.3), -6.3); add('frontL', left(-18.1), -18.1)
    return [n for n, _ in L], np.array([q for _, q in L])

def ground():
    names, P = outline(); n = len(P); H = {}; done = {}
    for i, k in enumerate(names):
        a, b = P[i], P[(i + 1) % n]; l = np.hypot(*(b - a)); h = H.setdefault(i, []); j = done[k] = done.get(k, -1) + 1
        with side(a, b):
            if k == 'pair': pair(l, h, a, b)
            elif k == 'tower': pipe(.42, FOOT, 5.95); h.append(plainwin(l*.62, .85, 2.45, 4.65)); h.append(lowarch(l*.62, .80, -.55, .35))
            elif k == 'link': h.append(plainwin(l*.62, .95, 2.45, 4.65)); h.append(lowarch(l*.55, 1.25, -1.25, .30, .3, False))
            elif k == 'bay': h.append(plainwin(l/2, 1.0, 2.45, 4.65)); h.append(lowarch(l/2, 1.0, -.45, .35, .22)); wedges(l/2, 1.0, 4.65)
            elif k == 'bayside': h.append(plainwin(l/2, .78, 2.45, 4.65)); h.append(lowarch(l/2, .72, -.45, .35, .18)); wedges(l/2, .78, 4.65)
            elif k in ('c1', 'c1L'): u = l/2; h.append(plainwin(u, 1.02, 2.55, 4.75, tone=W*.72)); wedges(u, 1.02, 4.75); [h.append(lowarch(u + x, .62, -1.35, .55, .14, False)) for x in (-.75, .75)]
            elif k in ('street', 'park'):
                for q in range(6): u = l*(q + .5)/6; h.append(plainwin(u, 1.12, 2.62, 4.75, tone=W*.72)); box(u - .06, u + .06, -.05, .07, 4.92, 5.16, tone=Y*.8); h.append(lowarch(u, .86, -1.35, .62, .22, False)); wedges(u, .86, .62)
            elif k in ('c2', 'c2L'): pipe(.25, FOOT, 5.95, .16); h.append(plainwin(l*.52, 1.0, 2.62, 4.75, tone=W*.72)); [h.append(lowarch(l*.52 + x, .60, -1.35, .55, .14, False)) for x in (-.75, .75)]
            elif k == 'c2in': h.append(plainwin(l*.5, 1.1, 2.62, 4.75, tone=W*.72))
            elif k in ('c2back', 'c2backL'): h.append(triple(l/2, 2.36, 5.02))
            elif k == 'garden': h += loggia(l)
            elif k == 'porch':
                for q in range(3): u = l*(q + .5)/3; h.append(arched_door(u, 1.12, .12, 3.75))
                ionic([l*q/3 + .28*(q == 0) - .28*(q == 3) for q in range(4)], .34, .38, 5.24, .27, tone=W); box(0, l, .30, .95, -4.6, .38, tone=RED, mat='HeroStep')
            elif k == 'frontL': h.append(archwin(l*.5, .9, 1.6, 3.5))
            elif k == 'apse' and j in (1, 2, 3) or k == 'apse' and j in (0, 4): niche(l/2, 1.02 if j == 2 else .82, 3.05, 4.55, h)
    plain = [i for i, k in enumerate(names) if k in ('street', 'park', 'pair', 'porch', 'garden')]; rest = [i for i in range(n) if i not in plain]; half = [i for i in plain if names[i] in ('street', 'park')]
    skin(P, low(), H, True, only=rest, drips=RAIN, step=1.25); skin(P, low(False), H, True, only=[i for i in plain if i not in half], drips=RAIN, step=1.25)
    r = [(0, FOOT, Y)] + rust(1.25 - 20*COURSE, 1.25, COURSE) + string(1.25, .27, .09) + [(0, 1.54, Y)] + string(5.25, .36, .15) + [(0, 5.62, Y)] + LEDGES; skin(P, r, H, True, only=half, drips=RAIN, step=1.25)
    deck(P, LEDGE - .001, STONE*.8, step=2.5); ringband(); beam([(21.75, 9.3), (-19.5, 9.3)], .60, OVER, 5.235); beam([(-20.55, -18.1), (X0 - 13.0, -18.1)], .60, OVER, 5.226, top=.02, drips=[(LEDGE - .3, .20, .7)])
    for i, k in enumerate(names):                    # little lamps under the ledge of the street wall
        if k in ('street', 'park'):
            a, b = P[i], P[(i + 1) % n]
            with side(a, b): boxes([(u, .20, 1.66) for u in np.arange(1.4, 16, 2.6)], (.62, .07, .05), 'HeroPaint', IRON*3)

def pipe(u, z0, z1, d=.12):
    """A rain pipe with its clamps."""
    turned(u, d, [(.055, z0), (.055, z1), (.10, z1 + .12), (.10, z1 + .22)], 10, False, 'HeroPaint', PIPE); boxes([(u, d*.5, z) for z in np.arange(z0 + .8, z1, 1.6)], (.15, d + .10, .05), 'HeroPaint', PIPE)

def lights(u0, u1, d, z, tone):
    """Flat lamps on a ledge that shine up the wall."""
    box(u0, u1, d - .06, d + .06, z + .09, z + .16, mat='HeroPaint', tone=tone); boxes([(u, d, z + .04) for u in (u0 + .15, u1 - .15)], (.05, .06, .12), 'HeroPaint', tone*.7)

def wedges(u, w, z):
    """Slanting lines over a window: the joints of a flat arch, cut into the plaster."""
    for x, s in ((-w*.42, -.10), (-w*.16, -.035), (w*.16, .035), (w*.42, .10)): rib([(u + x, z + .12), (u + x + s*1.2, z + .47)], .022, .001, .004, tone=Y*.45)

def niche(u, w, z0, z1, h):
    """A blind square with a white frame and a garland below it."""
    q = rect(u, w, z0 + .30, z1 - .1); flat(m.grow(q, .03), -.17, tone=Y*.95); edge(q, [(0, -.2), (0, .04), (.03, .06), (.10, .06), (.13, .09), (.16, .09), (.16, -.05)], 0, tone=W); h.append(m.grow(q, .08))
    for s in (-1, 1): boxes([(u + s*(w/2 + .13), .03, z) for z in (z0 + .30, z1 - .1)], (.16, .14, .16), tone=W)
    e = w/2 + .12; relief(u - e - .12, u + e + .12, z0 - .42, z0 + .22, lambda P: swag(P, (u - e*.86, z0 + .10), (u + e*.86, z0 + .10), .26, .15, 3, .38), .002, .085, .016, tone=W)

BASE = .34; OVER = string(5.25, .36, .13) + [(0, 5.62, Y)] + LEDGES
def ringband():
    """What stands before the wall of the ring: a plinth that carries the columns, and the band and the ledge over them, both one smooth curve."""
    for s in (-1, 1):
        A = [s*a for a in (25.4, 28.2, 31.35, 34.5, 37.65, 40.8, 44.0, 47.2, 50.35, 53.5, 56.8, 60.15, 63.5, 66.8, 70.4, 74.)] + ([77.5, 81., 84.5, 87.5] if s > 0 else []); P = list(ellipse(X0, RY, RA, RB, A)); P = P if s > 0 else P[::-1]
        beam(P, BASE, OVER, 5.235, drips=[(LEDGE - .3, .20, .7)]); beam(P, BASE, [(0, FOOT, Y), (0, 1.25, W), (.03, 1.26, W), (.05, 1.36, W), (.05, 1.44, W*.75), (0, 1.49, W)], FOOT - .02, drips=[(1.25, .18, .7)])

def pair(l, h, a, b):
    """Two Ionic columns before the ring with a wide window between them."""
    u = l/2; h.append(plainwin(u, 1.75, 2.0, 4.55, cols=(1/3, 2/3), bars=(.68,))); ionic([.10, l - .10], .11, 1.50, 5.24, .225, tone=W)
    for x in (.10, l - .10): box(x - .32, x + .32, -.1, BASE + .075, FOOT, 1.245, tone=W)

def triple(u, z0, z1):
    """Three lights between two columns, on the ground floor of the garden fronts."""
    hole = rect(u, 4.9, z0, z1); flat(m.grow(hole, .1), -.62, tone=Y*.8); edge(hole, [(0, -.62), (0, .012), (.08, .012), (.08, -.05)], 0, tone=W)
    for x, w in ((-1.72, 1.12), (0, 1.75), (1.72, 1.12)): q = rect(u + x, w, z0 + .04, z1 - .06); sash(q, -.50, cols=(.5,) if w > 1.5 else (), bars=(.70,)); edge(q, [(0, -.6), (0, -.42), (.10, -.42), (.10, -.6)], 0, tone=W)
    ionic([u - 1.02, u + 1.02], -.18, z0 - .02, z1 + .02, .20, tone=W); balus(u - 2.42, u + 2.42, -.02, z0 - .04, z0 + .82, [(u - 1.02, .5), (u + 1.02, .5)]); return m.grow(hole, .04)

def balus(u0, u1, d, z0, z1, posts=(), **k): rail(u0, u1, d, z0, z1, posts=posts, **k)

def arched_door(u, r, z0, spring, d=-.35):
    """A glazed arched door in a wide opening, as in the porch towards the entrance."""
    q = arch(u, r, z0, spring, 16); k = fan(u, r, spring, d, RED); window(rect(u, 2*r + .04, z0 - .02, spring - .05), d, cols=(.25, .5, .75), bars=(.36, .70), frame=.09, sash=.07, wood=RED, kind=k); box(u - r, u + r, d - .08, d + .03, spring - .07, spring + .05, mat='HeroWood', tone=RED); [box(*sorted((u + g*(r - .004), u + g*(r + .13))), -.1, .115, 1.24, 1.53, tone=W) for g in (-1, 1)]; edge(q, [(0, -.5), (0, .02), (.10, .02), (.10, -.05)], 0, tone=W); return m.grow(q, .06)

def loggia(l):
    """The wall under the upper terrace: doors to the garden between white columns."""
    H = []; k = 9; w = l/k
    for i in range(k): u = w*(i + .5); q = rect(u, w*.62, 2.30, 5.02); sash(q, -.30, cols=(.25, .5, .75), bars=(.30, .74), wood=BROWN); H.append(trim_(q, .12, .45, W))
    ionic([w*i for i in range(1, k)], .36, 2.28, 5.24, .24, tone=W); return H


# --- the hall ---------------------------------------------------------------------------------------------------------------------------------------------------
def drum():
    key = [35.8, 52.3, 69.5]; A = []
    for s in (-1, 1):
        for a in key: A += [s*a - 4.6, s*a + 4.6]
    A = sorted(A + [-26, 0, 26, 84, 97, 110, 123, 136, 149, 162, 175, 188, 201, 214, 227, 240, 253, 264]); A = [a for a in A if a > -84.5]; P = ellipse(X0, DY, DA, DB, A); n = len(P); H = {}
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; mid = (A[i] + A[(i + 1) % n])/2
        if min(abs(abs(mid) - x) for x in key) < .1:
            with side(a, b): u = np.hypot(*(b - a))/2; H[i] = [archwin(u, .97, 6.6, 9.75, blind=True, imposts=.22)]
        elif any(abs(abs(mid) - x) < .5 for x in (44.05, 60.9)) :
            l = np.hypot(*(b - a)); 
            with side(a, b): rosette(l/2, 10.62, .21, 0); skin_box(-.02, l + .02, 9.496, 9.774, .084)
    skin(P, upper(13.4), H, True, smooth=False, drips=[(11.7, .16, .8), (11.1, .12, .8)]); deck(P, 13.4, SCALE*.8); dentils(P, .05, .125, 11.86, 12.0, .10, .20, True)
    # balustrade of the terrace over the ring
    for s in (-1, 1):
        A = [25.9, 26.6, 30.0, 39.0, 42.6, 47.2, 51.9, 55.6, 64.6, 68.2, 72.2, 76.2, 79.6, 84.2]; K = 'yrRryyrRryyrr'; Q = ellipse(X0, RY, RA + .16, RB + .16, [s*a for a in A]); Q = Q if s > 0 else Q[::-1]; K = K if s > 0 else K[::-1]; z = LEDGE + .01
        for i, ((a, b), k) in enumerate(zip(zip(Q[:-1], Q[1:]), K)):
            l = np.hypot(*(b - a))
            with side(a, b):
                if k == 'y': box(-.02, l + .02, -.13, .05, z - .02, z + .98, tone=Y); box(.14, l - .14, -.1, .085, z + .20, z + .82, tone=Y) if l > .5 else None; box(-.03, l + .03, -.17, .12, z + .94 + .004*(i % 2), z + 1.036 + .004*(i % 2), tone=W)
                else: rail(0, l, -.03, z - .02, z + 1.04, .24, n=8, pitch=.21)
        for q, (k0, k1) in zip(Q, zip('.' + K, K + '.')):
            if k0 + k1 in ('yy', '.y', 'y.'): continue
            w = np.arctan2(q[0] - X0, -(q[1] - RY))
            with at(q[0], q[1], w/(pi/2)): pier(0, -.03, .24, .27, z - .02, z + 1.10, tone=W if 'R' in k0 + k1 else Y, over=.03)
    R = (ellipse(X0, RY, RA + .16, RB + .16, [84.2])[0], np.array([X0 + 17.0, -15.1]), np.array([X0 + 17.0, -11.6])); 
    for s in (-1, 1):
        Q = [np.array([X0 + s*(q[0] - X0), q[1]]) for q in R]; Q = Q if s > 0 else Q[::-1]
        for a, b in zip(Q[:-1], Q[1:]):
            l = np.hypot(*(b - a))
            with side(a, b): rail(0, l, -.01, LEDGE - .012, LEDGE + 1.03, .24); [pier(u, -.01, .40, .36, LEDGE, LEDGE + 1.12) for u in ((0, l) if b is Q[-1] else (0,))]

def dome_():
    """The oval dome with its ribs, a flat ring and the lantern."""
    n = 20; A = [360*i/n for i in range(n + 1)]; prof = [(1., 13.25), (.93, 14.05), (.84, 14.95), (.74, 15.80), (.63, 16.62), (.51, 17.38), (.395, 17.98)]
    roof(X0, -12.62, 13.1, 8.15, A, prof, (.42, .34), SCALE, ribs=.055, rib_tone=GOLD*.8)
    P = ellipse(X0, -12.62, 5.35, 3.4, A[:-1]); g = GOLD*.75; skin(P, [(0, 17.7, g), (0, 17.92, g), (.06, 17.96, g), (.06, 18.06, g), (.16, 18.12, g), (.16, 18.22, g*.7), (-.2, 18.25, g)], None, True, mat='HeroRoof'); dentils(P, .0, .12, 17.98, 18.07, .09, .18, True, g, 'HeroRoof')
    roof(X0, -12.62, 5.35, 3.4, A, [(1., 18.2), (.36, 19.0)], (.42, .34), SCALE, ribs=.04, rib_tone=GOLD*.7)
    with at(X0, -12.62):
        k = 1/cos(pi/12); g = GOLD*.85; turned(0, 0, [(2.30*k, 18.0), (2.30*k, 18.95), (2.22*k, 19.0), (2.22*k, 19.12), (2.02*k, 19.16), (2.02*k, 20.55), (2.10*k, 20.60), (2.10*k, 20.68), (2.28*k, 20.76), (2.28*k, 20.88), (2.05*k, 20.92)], 12, True, 'HeroRoof', g)
        a = pi/12 + tau*np.arange(12)/12; turned(2.03*k*np.cos(a), 2.03*k*np.sin(a), [(.075, 19.1), (.075, 20.6)], 6, False, 'HeroRoof', g*1.1)
        for i in range(12):
            with at(0, 0, i/3):
                boxes([(0, 2.03, z) for z in np.arange(19.36, 20.42, .115)], (.62, .07, .05), 'HeroRoof', g*.6, bevel=0); [box(s*.33 - .03, s*.33 + .03, 2.0, 2.08, 19.25, 20.5, mat='HeroRoof', tone=g) for s in (-1, 1)]
                q = [(-.40, 20.86), (.40, 20.86), *map(tuple, arc((0, 20.93), .40, 0, 180, 12))]; m.solid(q, 2.02, 2.20, 'HeroRoof', g); edge([(.40, 20.90), *map(tuple, arc((0, 20.93), .40, 0, 180, 12)), (-.40, 20.90)], [(-.07, -.05), (-.07, .05), (-.003, .05), (-.003, -.05)], 2.20, 'HeroRoof', g*1.1, shut=False); balls([(0, 2.22, 21.10)], .10, 8, 'HeroRoof', g)
        turned(0, 0, [(.18, 21.95), (.18, 22.06), (.05, 22.12), (.035, 22.2), (.022, 24.1)], 8, False, 'HeroRoof', g)
    roof(X0, -12.62, 2.12, 2.12, [30*i for i in range(13)], [(1., 20.90), (.88, 21.35), (.66, 21.72), (.36, 21.95), (.06, 22.03)], (.36, .26), SCALE*1.1, ribs=.03, rib_tone=GOLD*.8)

def attic():
    """The front of the hall: pairs of white columns, a round gable with a lyre, vases, and the apse with its scale roof."""
    y = -25.9; r = upper(13.4); d = [(11.7, .16, .8), (11.1, .12, .8)]; k = 2.72; R = 2.72; zc = 12.72
    for P in ([(X0 + k - .1, y), (X0 + 5.6, y), (X0 + 5.6, -19.)], [(X0 - 5.6, -19.), (X0 - 5.6, y), (X0 - k + .1, y)]): skin(P, r, drips=d, caps=True); dentils(P, .05, .125, 11.86, 12.0, .10, .20)
    for s in (-1, 1):
        a, b = sorted((X0 + s*3.82, X0 + s*5.68)); Q = [(a, -26.62), (b, -26.62), (b, -25.6), (a, -25.6)]; skin(Q, [(0, 11.0, W)] + r[2:], None, True); deck(Q, 11.0, W, up=False); deck(Q, 13.4, W); dentils(Q, .05, .125, 11.86, 12.0, .10, .20, True); deck([(a - .024, -26.6), (b + .024, -26.6), (b + .024, -25.2), (a - .024, -25.2)], 13.62, W); skin([(a - .024, -26.6), (b + .024, -26.6), (b + .024, -25.2), (a - .024, -25.2)], [(0, 13.3, W), (0, 13.62, W)], None, True)
        with at(X0, -26.25): us = [s*4.28, s*5.22]; box(*sorted((s*3.86, s*5.64)), -.45, .40, LEDGE - .2, 6.84, tone=W); columns(us, 0., 6.84, 11.02, .315); [urn(u, .02, 13.62, 1.62) for u in us]
    deck([(X0 - 5.6, y), (X0 - 1.9, y), (X0 - 1.9, y + .45), (X0 + 1.9, y + .45), (X0 + 1.9, y), (X0 + 5.6, y), (X0 + 5.6, -18.5), (X0 - 5.6, -18.5)], 13.396, SCALE*.7)
    # the middle: a slab with a round top, a recess with the lyre
    with at(X0, y):
        q = [(-k, 6.3), (k, 6.3), *map(tuple, arc((0, zc), R, 0, 180, 28))]; h = arch(0, 1.72, 7.2, 11.85, 24); plate(q, [h], -.60, .14, .01, tone=Y, back=True); flat(m.grow(h, .02), -.28, tone=Y)
        edge([(1.72, 7.0), *map(tuple, arc((0, 11.85), 1.72, 0, 180, 24)), (-1.72, 7.0)], [(-.02, -.40), (-.02, .02), (.02, .06), (.20, .06), (.25, .10), (.28, .10), (.28, -.05)], .14, tone=W, shut=False)
        edge([(R + 1.12, 13.05), *map(tuple, arc((0, zc), R, 7, 173, 28)), (-R - 1.12, 13.05)], [(-.16, -.05), (-.16, .08), (-.08, .14), (.06, .14), (.16, .26), (.30, .28), (.30, -.72), (-.05, -.72)], .14, tone=W, shut=False, soft=.7)
        box(-1.72, 1.72, -.32, -.20, 11.02, 11.10, tone=W); box(-1.72, 1.72, -.32, -.19, 11.66, 11.76, tone=W); flat(rect(0, 3.44, 11.08, 11.68), -.262, tone=Y); relief(-1.68, 1.68, 11.12, 11.64, scroll, -.262, .07, .016, tone=W); flat([(-1.7, 11.74), (1.7, 11.74), *map(tuple, arc((0, 11.85), 1.70, 2, 178, 20))], -.262, tone=Y); relief(-1.62, 1.62, 11.78, 13.5, lyre, -.262, .16, .018, tone=W)
        coat(0, 14.95, .22, 1.)
    # barrel roof behind the round gable
    for a0, a1 in ((4, 90), (90, 176)):
        def S(u, v, a0=a0, a1=a1):
            w = np.radians(a0 + (a1 - a0)*v if a0 < 90 else a1 - (a1 - a0)*v); yy = -25.35 + 7.*u; N = np.stack([np.cos(w), 0*w, np.sin(w)], 1); return np.stack([X0 + (R + .02)*np.cos(w), -yy, zc - .02 + (R + .02)*np.sin(w)], 1), N
        scales(S, (.42, .34), SCALE)
    # the apse
    w = [-90, -54, -18, 18, 54, 90]; ap = lambda o: np.array([(X0 + (3.6 + o)*sin(np.radians(a)), -26.0 - (2.6 + o)*cos(np.radians(a))) for a in w]); skin(ap(-.02), [(0, 6.3, Y), (0, 7.42, W)] + string(7.42, .34, .16)); deck(ap(0), 7.74, SCALE*.6)
    A = [(3.72, 7.74), (3.45, 8.2), (2.95, 8.62), (2.35, 8.92)]; prof = [(a/3.72, z) for a, z in A]; roof(X0, -26.0, 3.72, 2.72, w, prof, (.34, .27), OLD, ribs=.045, rib_tone=GOLD*.7)
    g = GOLD*.6; P = ellipse(X0, -26., 2.42, 1.80, w); skin(P, [(0, 8.7, g), (0, 8.92, g), (.10, 8.98, g), (.10, 9.06, g*.8), (-.12, 9.10, g)], mat='HeroRoof'); roof(X0, -26., 2.42, 1.80, w, [(1., 9.09), (.46, 9.42)], (.34, .27), OLD, ribs=.03, rib_tone=g); P = ellipse(X0, -26., 1.12, .85, w); skin(P, [(0, 9.3, g), (0, 9.60, g), (.10, 9.66, g), (.10, 9.74, g*.8), (0, 9.78, g)], mat='HeroRoof'); deck(P, 9.775, g, 'HeroRoof')

def columns(us, d, z0, z1, r):
    """Smooth white columns with leafy heads."""
    h = r*2.1; turned(us, d, [(r*1.45, z0), (r*1.45, z0 + .10), (r*1.36, z0 + .12), (r*1.42, z0 + .20), (r*1.30, z0 + .28), (r*1.10, z0 + .30), (r*1.20, z0 + .37), (r*1.02, z0 + .44), (r, z0 + 1.6), (r*.87, z1 - h - .10), (r*.98, z1 - h - .06), (r*.98, z1 - h)], 24, False, tone=W)
    for u in us: capital(u, d, z1 - h, z1, r*.90, square=r*1.30, nt=48, nz=12, neck=False)

def scroll(P):
    """A running vine."""
    h = np.zeros(P.shape[:-1])
    for i in range(6): u = -1.4 + i*.56; s = 1 if i % 2 else -1; h = np.maximum(h, stroke(P, curl((u, 11.38), .19, 90 + 90*s, 1.15, 16, s), np.linspace(.035, .022, 16))); h = np.maximum(h, dome(P, (u, 11.38), .05, .05)); h = np.maximum(h, leaf(P, (u + .14, 11.38), (u + .38, 11.38 + s*.14), .13, .8, 2))
    return h

def lyre(P):
    """The lyre with two swans among flowers."""
    h = np.zeros(P.shape[:-1]); z = 11.9
    for s in (-1, 1):
        h = np.maximum(h, stroke(P, [(s*.10, z + .12), (s*.34, z + .22), (s*.40, z + .48), (s*.27, z + .82), (s*.36, z + 1.08), (s*.44, z + 1.16)], [.05, .075, .075, .055, .05, .045])); h = np.maximum(h, stroke(P, curl((s*.44, z + 1.20), .09, 0, 1.1, 12, s), .03))
        h = np.maximum(h, stroke(P, [(s*1.02, z + .12), (s*.88, z + .28), (s*1.02, z + .46), (s*.90, z + .62), (s*.78, z + .54)], [.17, .12, .06, .05, .03])); h = np.maximum(h, leaf(P, (s*.95, z + .12), (s*1.36, z + .42), .26, .9, 3)); h = np.maximum(h, leaf(P, (s*.62, z + .60), (s*.70, z + 1.10), .24, .8, 3)); h = np.maximum(h, fruit(P, [(s*.50, z + .05), (s*.72, z + .16), (s*1.0, z + .02)], .20, 4 + s))
        h = np.maximum(h, stroke(P, curl((s*1.02, z + .82), .20, 90, 1.2, 16, s), .035))
    for i in range(5): h = np.maximum(h, .6*stroke(P, [(-.16 + i*.08, z + .16), (-.16 + i*.08, z + 1.05)], .018, 1., .3))
    h = np.maximum(h, stroke(P, [(-.38, z + 1.04), (.38, z + 1.04)], .045)); return np.maximum(h, .9*stroke(P, [(-.22, z + .08), (.22, z + .08)], .09))

def coat(u, z, d, k):
    """A shield with rolled edges and leaves, on top of a round gable."""
    m.solid([(u + x*k, z + y*k) for x, y in ((-.26, -.36), (0, -.52), (.26, -.36), (.34, .16), (.26, .48), (-.26, .48), (-.34, .16))], d - .30, d + .10, tone=W)
    def H(P):
        q = np.stack([(P[..., 0] - u)/k, (P[..., 1] - z)/k], -1); h = .9*stroke(q, [(0, -.30), (0, .30)], .24, 1., .5)
        for s in (-1, 1): h = np.maximum(h, stroke(q, curl((s*.36, .42), .20, 90, 1.3, 18, -s), .06)); h = np.maximum(h, stroke(q, [(s*.30, .34), (s*.38, 0), (s*.26, -.34), (s*.06, -.52)], [.07, .08, .07, .05])); h = np.maximum(h, leaf(q, (s*.28, -.28), (s*.62, -.62), .30, .9, 2)); h = np.maximum(h, leaf(q, (s*.36, .1), (s*.66, .30), .22, .8, 2))
        return np.maximum(h, leaf(q, (0, -.42), (0, -.80), .28, .9, 2))
    relief(u - .85*k, u + .85*k, z - .95*k, z + .75*k, H, d + .09, .14*k, .022, tone=W); box(u - .3*k, u + .3*k, d - .3, d + .06, z - .75*k, z + .40*k, tone=W)

def tower(s):
    """One of the two square towers."""
    x, h = X0 + s*TX, TH; Q = [(x - h, TY - h), (x + h, TY - h), (x + h, TY + h), (x - h, TY + h)]; H = {}; z1 = 19.62
    for i in range(4):
        with side(Q[i], Q[(i + 1) % 4]):
            q = arch(h, .19, 14.1, 17.05, 8); sash(q, -.20, (), (), frame=.04); H[i] = [trim_(q, .06, .3)]
            if i == 0 or i == (1 if s > 0 else 3): H[i].append(pediment(h, .92, 7.45, 9.2, 10.75))
    skin(Q, [(0, 6.2, Y), (0, z1, W), (.05, z1 + .01, W), (.05, z1 + .14, W*.7), (0, z1 + .18, W)], H, True, drips=[(19.4, .12, 1.4)]); deck(Q, z1 + .17, W*.7)
    with at(x, TY):
        zt = 24.02
        for i in range(4):
            with at(0, 0, i):
                e = h - .03; q = arch(0, .90, z1 + .15, 22.32, 18); plate([(-e, z1 + .1), (e, z1 + .1), (e, zt), (-e, zt)], [q], h - .50, h, 0, tone=Y, back=True)
                with at(0, -h): edge([(.90, 22.32), *map(tuple, arc((0, 22.32), .90, 0, 180, 18))][1:], [(-.006, -.05), (-.006, .03), (.03, .055), (.11, .055), (.13, .08), (.19, .08), (.19, -.05)], 0, tone=W, shut=False); [skin_box(*sorted((g*.885, g*1.34)), 22.08, 22.34, .08) for g in (-1, 1)]; m.solid([(-.09, 23.16), (.09, 23.16), (.17, 23.62), (-.17, 23.62)], -.05, .15, tone=W); box(-.2, .2, -.05, .19, 23.58, 23.68, tone=W); [rosette(g*1.10, 23.30, .17, 0) for g in (-1, 1)]
                [box(*sorted((g*1.36, g*(h - .02))), h - .30, h + .040, z1 + .12, zt, tone=W) for g in (-1, 1)]; balcony(h, z1 + .16)
        for g in (-1, 1):
            for f in (-1, 1): box(*sorted((g*(h - .52), g*(h + .045))), *sorted((f*(h - .52), f*(h + .045))), z1 + .12, zt, tone=W)
        deck([(-h + .3, -h + .3), (h - .3, -h + .3), (h - .3, h - .3), (-h + .3, h - .3)], zt - .1, W*.8, up=False); stair(z1 + .2, zt - .1)
        P = [(-h, -h), (h, -h), (h, h), (-h, h)]; skin(P, [(0, 23.85, W), (.07, 23.86, W), (.07, 24.0, W), (.13, 24.06, W), (.13, 24.16, W), (0, 24.18, Y), (0, 24.30, Y)] + cornice(24.30, .58, .42), None, True); deck(P, 24.87, W*.7)
        for i in range(4):
            with at(0, 0, i): rail(-h + .4, h - .4, h - .16, 24.87, 25.85, .26, n=6, pitch=.24); box(h - .62, h + .02, h - .62, h + .02, 24.80, 25.74, tone=W); box(h - .68, h + .08, h - .68, h + .08, 25.73, 25.93, tone=W)
        crown(24.87)

def balcony(h, z):
    """A small balcony on two scrolled brackets."""
    box(-1.22, 1.22, h - .05, h + .87, z - .16, z, tone=W); box(-1.30, 1.30, h - .05, h + .90, z - .09, z - .02, tone=W); b = [(-1.13, 0), (1.13, 0)]
    rail(-1.16, 1.16, h + .74, z, z + .95, .20, n=6, pitch=.22, posts=[(-1.08, .17), (1.08, .17)]); [box(*sorted((g*1.0, g*1.17)), h + .645, h + .835, z, z + .956, tone=W) for g in (-1, 1)]
    for g in (-1, 1):
        with at(g*1.08, -h, g): rail(-.655 if g > 0 else .02, -.02 if g > 0 else .655, 0, z - .004, z + .945, .20, n=6, pitch=.22)
        k = [(0, z - .15), (.72, z - .15), (.74, z - .28), (.66, z - .40), (.50, z - .42), (.40, z - .52), (.36, z - .70), (.22, z - .84), (.10, z - .80), (0, z - .94)]
        with at(g*.86, -h, 1): bracket(k)

def bracket(k):
    """A scroll seen from the side; the wall stands behind. In axes turned by a quarter, u runs into the wall."""
    m.solid([(-a, b) for a, b in k], -.13, .13, tone=W); [balls([(-.62, 0, k[1][1] - .15), (-.17, 0, k[7][1] + .10)], [.10, .11], 8, tone=W)]

def stair(z0, z1):
    turned(0, 0, [(.05, z0), (.05, z1)], 8, False, 'HeroPaint', IRON); n = 22; a = np.arange(n)*.42; boxes(np.stack([.42*np.cos(a), .42*np.sin(a), z0 + .2 + np.arange(n)*(z1 - z0 - .3)/n], 1), (.80, .24, .035), 'HeroPaint', IRON, turn=a); t = np.linspace(0, n*.42, 60); tube(np.stack([.84*np.cos(t), .84*np.sin(t), z0 + 1.0 + t/.42*(z1 - z0 - .3)/n*.86], 1), .018, 5, tone=IRON)

def crown(z):
    """Eight columns, a ring with garlands, a small crown of leaves and the golden cone."""
    R = 1.38; k = 1/cos(pi/8); a = pi/8 + tau*np.arange(8)/8; X, V = R*np.cos(a), R*np.sin(a); turned(0, 0, [(1.72, z - .02), (1.72, z + .22), (1.62, z + .24)], 8, True, tone=W); r = .165
    turned(X, V, [(r*1.4, z + .22), (r*1.4, z + .32), (r*1.1, z + .40), (r, z + .46), (r*.88, 28.16), (r, 28.2), (r, 28.24)], 14, False, tone=W); [capital(x, y, 28.24, 28.62, r*.86, square=r*1.35, nt=24, nz=7, neck=False) for x, y in zip(X, V)]
    e = (R + .16)*cos(pi/8); i_ = (R - .22)*cos(pi/8); P = [((e*k)*cos(q), (e*k)*sin(q)) for q in a]; I = [((i_*k)*cos(q), (i_*k)*sin(q)) for q in a]
    skin(P, [(0, 28.60, W), (.03, 28.60, W), (.03, 28.70, W), (0, 28.72, Y), (0, 29.32, W), (.05, 29.34, W), (.08, 29.42, W), (.26, 29.46, W), (.26, 29.56, W), (.36, 29.66, W), (.36, 29.74, W*.65), (0, 29.80, W)], None, True); deck(P, 28.605, W*.85, up=False)
    deck(P, 29.80, GOLD*.6, 'HeroRoof'); w = 2*e*np.tan(pi/8)
    for i in range(8):
        with at(0, 0, i/2):
            relief(-w/2 + .02, w/2 - .02, 28.72, 29.34, lambda q: np.maximum(swag(q, (-w/2 + .10, 29.18), (w/2 - .10, 29.18), .24, .16, i, 0), fruit(q, [(-w/2 + .08, 29.2), (-w/2 + .08, 28.84)], .13, i + 9)), e + .002, .09, .024, tone=W); u = np.arange(-2, 3)*.27
            for x in u: m.solid([(x - .13, 29.74), (x + .13, 29.74), (x + .12, 29.86), (x, 30.0), (x - .12, 29.86)], e + .16, e + .24, tone=W)
        with at(0, 0, i/2 + .25): m.solid([(-.13, 29.72), (.13, 29.72), (.17, 29.92), (.06, 30.02), (0, 30.18), (-.06, 30.02), (-.17, 29.92)], (e + .14)*k, (e + .26)*k, tone=W)
    g = GOLD; turned(0, 0, [(1.18, 29.78), (.98, 30.0), (.72, 30.5), (.50, 31.1), (.36, 31.75), (.36, 31.85), (.46, 31.92), (.46, 32.05), (.38, 32.10), (.38, 32.28), (.46, 32.34), (.46, 32.46), (.32, 32.56), (.20, 32.66), (.17, 32.78)], 8, True, 'HeroRoof', g*.9)
    turned(0, 0, [(.17, 32.74), (.24, 32.84), (.17, 32.92), (.22, 33.1), (.30, 33.5), (.33, 33.62)], 16, False, 'HeroRoof', g)
    for i in range(4): w_ = pi/4 + i*pi/2; q = curl((.50, 33.62), .15, 200, 1.4, 18, -1); tube([(cos(w_)*a_, sin(w_)*a_, b_) for a_, b_ in [(.20, 33.0), (.27, 33.3), (.33, 33.52), *map(tuple, q)]], np.r_[.05, .06, .06, np.linspace(.06, .03, 18)], 7, 'HeroRoof', g)
    c.bumpy(0, 0, 33.60, 34.74, lambda w, t: .36*np.sin(pi*np.clip(.20 + .80*t, 0, 1))**.75*(1 + .10*np.abs(np.sin(w*5 + t*9))*np.abs(np.sin(w*5 - t*9))) + .012, 60, 22, 'HeroRoof', g, foot=True, top=True)

def back():
    """The rear wall of the hall over the upper terrace: a row of arched windows, pediment doors, a balustrade with garlands."""
    b, y = 16.95, .5; X = [-b, -b + 3.95, -8.35, 8.35, b - 3.95, b]; P = []
    P = [(X0 + b, -10.8), (X0 + b, y), (X0 + 12.75, y), (X0 + 12.75, y - .22), (X0 + 6.55, y - .22), (X0 + 6.55, y), (X0 - 6.55, y), (X0 - 6.55, y - .22), (X0 - 12.75, y - .22), (X0 - 12.75, y), (X0 - b, y), (X0 - b, -10.8)]; H = {}
    def wins(i, us, **k):
        a, e = P[i], P[i + 1]
        with side(a, e): H[i] = [f(u) for u, f in us]; return hypot(e[0] - a[0], e[1] - a[1])
    aw = lambda r: (lambda u: archwin(u, r, 7.0, 9.75, cols=(1/3, 2/3), bars=(.35, .7), imposts=.34))
    H[1] = []; 
    with side(P[1], P[2]): H[1] = [pediment(2.1, 1.55, 6.9, 9.35, 10.95)]
    with side(P[9], P[10]): H[9] = [pediment(2.1, 1.55, 6.9, 9.35, 10.95)]
    for i in (3, 7):
        with side(P[i], P[i + 1]): H[i] = [aw(.98)(1.72), aw(.98)(4.62)]; ps([.18, 6.02], 6.6, 11.12, .2); [rosette(u, 10.62, .20, 0) for u in (.62, 3.17, 5.65)]
    with side(P[5], P[6]): H[5] = [aw(1.16)(6.55 + x) for x in (-3.95, 0, 3.95)]; columns([.28, 1.02, 4.55, 8.55, 12.08, 12.82], .10, 6.55, 11.12, .25); [rosette(6.55 + x, 10.62, .20, 0) for x in (-5.35, -2.55, -1.4, 1.4, 2.55, 5.35)]
    r = upper(12.44, cap=False); r = [q for q in r if q[1] < 12.38] + [(0, 12.40, W*.7)]; skin(P, r, H, drips=[(11.7, .16, .8), (11.1, .12, .8)], caps=True); deck(P, 12.40, STONE*.7); dentils(P, .05, .125, 11.86, 12.0, .10, .20)
    for i in range(1, 11 - 1):                      # balustrade; in the middle white panels with garlands
        a, e = P[i], P[i + 1]; l = hypot(e[0] - a[0], e[1] - a[1])
        if l < 1: continue
        with side(a, e):
            k = 3 if i == 5 else 2; w = l/k
            for q in range(k + 1): pier(np.clip(w*q, .25, l - .25), -.16, .52, .36, 12.38, 13.88 + .004*(i//2 % 2), tone=Y)
            for q in range(k):
                u0, u1 = w*q + .25, w*(q + 1) - .25
                if i == 5: box(u0, u1, -.24, -.08, 12.38, 13.62, tone=W*.94); um = (u0 + u1)/2; relief(u0 + .05, u1 - .05, 12.66, 13.58, lambda Q: np.maximum(np.maximum(swag(Q, (u0 + .35, 13.38), (um - .30, 13.38), .28, .20, q, .4), swag(Q, (um + .30, 13.38), (u1 - .35, 13.38), .28, .20, q + 3, .4)), np.maximum(dome(Q, (um, 13.10), .26, .36), leaf(Q, (um, 12.75), (um, 13.55), .5, .9, 3))), -.079, .10, .022, tone=W); box(u0, u1, -.32, 0, 13.60, 13.76, tone=W)
                else: rail(u0, u1, -.16, 12.38, 13.76, .28, pitch=.25, base=.25, fat=1.1)
    for x0, x1 in ((X0 - b, X0 - b), (X0 + b, X0 + b)):                              # and its two short ends
        with side((x0, -10.0), (x0, .1)) if x0 > X0 else side((x0, .1), (x0, -10.0)): rail(0, 10.0, -.16, 12.38, 13.76, .28, pitch=.25, posts=[(3.3, .5), (6.6, .5)], base=.25, fat=1.1); [pier(u, -.16, .50, .36, 12.38, 13.88) for u in (3.3, 6.6)]

def ps(us, z0, z1, w):
    """Flat pilasters with leafy heads."""
    for u in us: box(u - w, u + w, -.05, .10, z0 + .1, z1 - .42, tone=W); box(u - w*1.25, u + w*1.25, -.05, .14, z0, z0 + .22, tone=W); relief(u - w*1.2, u + w*1.2, z1 - .44, z1 - .04, lambda P: acanthus(P, u, z1 - .43, w*1.05, .38), .10, .10, .02, tone=W); box(u - w*.985, u + w*.985, -.05, .11, z1 - .43, z1 - .04, tone=W); box(u - w*1.3, u + w*1.3, -.05, .20, z1 - .07, z1 + .01, tone=W)

def acanthus(P, u, z, half, high):
    h = np.zeros(P.shape[:-1])
    for x, l in ((0, .62), (-.6, .55), (.6, .55)): h = np.maximum(h, leaf(P, (u + x*half, z + .01), (u + x*half*1.2, z + high*l), half*.55, .8, 2))
    for s in (-1, 1): h = np.maximum(h, stroke(P, curl((u + s*half*.70, z + high*.80), high*.17, 90 + s*90, 1.2, 14, -s), .03))
    return h


# --- the wings --------------------------------------------------------------------------------------------------------------------------------------------------
def block(P, face, top, posts, holes=None, pillars=True, z0=LEDGE, inner=()):
    """A corner block of a wing. P against the clock: front, right, back, left. face: the piece that looks to the street, with an arched window and a balustrade on top."""
    H = dict(holes or {}); n = 4; l = [np.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    with side(P[face], P[(face + 1) % 4]):
        u = l[face]/2; H[face] = [archwin(u, .74, 7.55, 9.72, cols=(1/3, 2/3), bars=(.32, .78), imposts=l[face]/2 - .74 - .92)]
        for a, b in ((.02, .90), (l[face] - .90, l[face] - .02)): box(a, b, -.1, .06, z0 - .1, 11.12, tone=W)
        [rosette(u + s*1.02, 10.72, .17, 0) for s in (-1, 1)]; rail(u - .74, u + .74, .06, z0 + .10, 7.46, .20, n=8, pitch=.2); box(u - .85, u + .85, -.1, .16, z0 - .05, z0 + .11, tone=W); box(u - .82, u + .82, -.15, .18, 7.44, 7.56, tone=W)
    r = upper(top, s=11.12, k=11.92, high=.68); skin(P, r, H, True, drips=[(11.9, .16, .8), (11.1, .12, .8)]); deck(P, top, STONE*.75); dentils(P, .05, .125, 12.08, 12.22, .10, .20, True)
    with side(P[face], P[(face + 1) % 4]):                       # the breastwork over the street: two white posts, balusters before a dark ground
        L = l[face]; [box(a, b, -.4, .07, 12.55, top + .02, tone=W) for a, b in ((-.02, .92), (L - .92, L + .02))]; [box(a - .06, b + .06, -.45, .15, top - .10, top + .08, tone=W) for a, b in ((-.02, .92), (L - .92, L + .02))]; rail(.92, L - .92, .12, 13.15, top - .16, .20, n=8, pitch=.2, base=.08); box(.9, L - .9, -.05, .20, 13.02, 13.16, tone=W); box(.9, L - .9, -.05, .24, top - .17, top - .05, tone=W)

def gable_front(l, top=14.55):
    """The garden front of a wing: paired pilasters, a window in three parts under an arch, a low gable with a garland."""
    u = l/2; H = []; ps([u - 3.62, u - 2.98, u + 2.98, u + 3.62], LEDGE - .03, 11.12, .22)
    q = arch(u, .98, 6.9, 9.72, 20); H.append(archwin(u, .98, 6.62, 9.72, cols=(1/3, 2/3), bars=(.62,), imposts=0, frame=.20))
    for s in (-1, 1):
        x = u + s*1.82; r = rect(x, 1.05, 6.62, 9.10); sash(r, cols=(), bars=()); H.append(trim_(r, .07, .3, W)); a, b = sorted((u + s*.996, u + s*2.72)); skin_box(a, b, 9.36, 9.80, .20); box(a + .004, b - .004, -.05, .06, 9.17, 9.38, tone=W)
        ionic([u + s*1.16], .12, 7.42, 9.20, .135, tone=W, n=14); box(*sorted((u + s*.99, u + s*1.34)), -.05, .30, 6.40, 7.43, tone=W); rosette(u + s*1.92, 10.62, .20, 0)
    rail(u - 2.45, u + 2.45, .16, 6.42, 7.42, .22, n=8, pitch=.22, posts=[(u - 1.16, .34), (u + 1.16, .34)]); [box(*sorted((u + s*2.45, u + s*2.68)), -.05, .28, 6.40, 7.44, tone=W) for s in (-1, 1)]
    e = 3.95; z = 12.60; t = z + 1.22; m.solid([(u - e, z - .05), (u + e, z - .05), (u, t)], -.05, .10, tone=Y); box(u - e - .20, u + e + .20, -.05, .43, z - .13, z + .02, tone=W)
    edge([(u + e + .12, z - .05), (u, t + .10), (u - e - .12, z - .05)], [(-.22, -.05), (-.22, .20), (-.10, .24), (-.08, .40), (.04, .46), (.04, -.05)], 0, tone=W, shut=False); relief(u - 1.75, u + 1.75, z + .06, z + .98, lambda P: np.maximum(np.maximum(swag(P, (u - 1.35, z + .34), (u - .26, z + .60), .16, .20, 3, .25), swag(P, (u + .26, z + .60), (u + 1.35, z + .34), .16, .20, 5, .25)), np.maximum(dome(P, (u, z + .46), .24, .34), leaf(P, (u, z + .12), (u, z + .88), .42, .9, 3))), .10, .12, .022, tone=W); return H

def woodbay(l, n=1, z0=6.62, top=11.72, lat=True, d=0.):
    """Dark wooden glazing: panels below, windows with a half round light, a net of laths above. In the axes of the wall; n parts."""
    w = l/n; B = BROWN; zg0, zg1, zl = 7.62, 10.42, 10.62; box(-.02, l + .02, d - .25, d - .05, z0 - .05, top, mat='HeroWood', tone=B*.8)
    for i in range(n + 1): u = np.clip(w*i, .08, l - .08); box(u - .09, u + .09, d - .22, d + .06, z0, top, mat='HeroWood', tone=B)
    for z, h, o in ((z0, .10, .10), (7.52, .12, .08), (zg1, .20, .06), (top - .16, .18, .14), (top - .02, .07, .22)): box(-.03, l + .03, d - .22, d + o, z, z + h, mat='HeroWood', tone=B)
    for i in range(n):
        a, b = w*i + .09, w*(i + 1) - .09; k = (int(dice.integers(0, 32)),); g = b - a; u = (a + b)/2; r = min(g*.26, .62); s = zg1 - r - .12
        window(rect(u, g + .02, zg0, zg1), d + .02, cols=(.25, .5, .75) if g > 1.6 else (.33, .67), bars=(.16, (s - zg0)/(zg1 - zg0)), frame=.06, sash=.045, wood=B, kind=k); rib(arc((u, s), r, 0, 180, 14), .055, d - .02, .06, 'HeroWood', B)
        for x in (45, 90, 135): rib([(u, s), (u + r*cos(np.radians(x)), s + r*sin(np.radians(x)))], .04, d - .02, .05, 'HeroWood', B)
        for x0, x1 in ((a + .06, u - .04), (u + .04, b - .06)):            # panels with a carved flower
            q = rect((x0 + x1)/2, x1 - x0, z0 + .18, 7.44); edge(q, [(0, -.03), (0, .03), (-.05, .04), (-.09, .0), (-.09, -.03)], d - .05, 'HeroWood', B); x = (x0 + x1)/2; dish((x, z0 + .52), [(0, .05), (.05, .055), (.07, .02), (.13, .05), (.17, .03), (.17, -.02)], 0, 360, 14, d - .05, mat='HeroWood', tone=B*1.2)
        if lat: q = rect(u, g, zl, top - .14); flat(q, d - .045, 'HeroWood', B*.35); lattice(q, .115, .035, d - .046, .035, B*1.1, 'HeroWood'); [box(x - .05, x + .05, d - .06, d + .03, zl - .05, top - .1, mat='HeroWood', tone=B) for x in (a + g/3, a + 2*g/3)] if g > 1.6 else None

def wing(s):
    """s = 1: along Niyazi street; -1: towards the park."""
    f = right if s > 0 else left; o = -.12*s; q = 1 if s > 0 else 3; inn = 21.75 if s > 0 else -19.5; mid = 23.3 if s > 0 else -21.2; y2 = 14.75 if s > 0 else 14.15
    def quad(ya, yb, xi, off=0.): e = [(f(ya) + o + off*s, ya), (f(yb) + o + off*s, yb)]; return [(xi, ya), e[0], e[1], (xi, yb)] if s > 0 else [e[0], (xi, ya), (xi, yb), e[1]]
    C1, C2 = quad(-11.35, -6.3, inn), quad(10.2, y2, inn); block(C1, q, 14.62, 2)
    with side(C2[2], C2[3]): h = {2: gable_front(np.hypot(C2[3][0] - C2[2][0], C2[3][1] - C2[2][1]))}
    with side(C2[3 if s > 0 else 1], C2[0 if s > 0 else 2]): h[3 if s > 0 else 1] = [archwin((y2 - 10.2)/2, .74, 7.55, 9.72, cols=(1/3, 2/3), bars=(.32, .78), imposts=.45)]
    block(C2, q, 14.62, 2, h)
    # the gallery between them, its roof falls to the street
    G = quad(-6.35, 10.25, mid, -.45); r = upper(12.2, s=11.12, k=11.55, high=.60, out=.25, cap=False); H = {}; i = 3 if s > 0 else 1
    with side(G[i], G[(i + 1) % 4]): L = np.hypot(G[(i + 1) % 4][0] - G[i][0], G[(i + 1) % 4][1] - G[i][1]); H[i] = [trim_(rect(L*(k + .5)/5, 2.5, 6.55, 10.7), .10, .25, W) for k in range(5)]; [window(rect(L*(k + .5)/5, 2.54, 6.53, 10.72), -.14, cols=(.25, .5, .75), bars=(.22, .74), frame=.10, sash=.07, wood=BROWN) for k in range(5)]
    skin(G, r, H, True, only=[i]); skin(G, [(0, 6.25, Y), (0, 11.72, Y)], None, True, only=[q for q in range(4) if q != i]); a, b = (G[1], G[2]) if s > 0 else (G[3], G[0]); l = np.hypot(b[0] - a[0], b[1] - a[1])
    with side(a, b):
        woodbay(l, 6, d=.78); depth = abs(f(2) + o - .45*s - mid); box(-.012, l + .012, -.2, .62, 6.4, 6.70, tone=Y*.7); box(-.006, l + .006, -.1, .60, 6.7, 11.70, mat='HeroWood', tone=BROWN*.6); boxes([(u, .62, 6.56) for u in np.arange(.5, l, .9)], (.16, .45, .20), 'HeroWood', BROWN)
        for u0, u1 in ((0, l/2), (l/2, l)):
            def S(u, v, u0=u0, u1=u1):
                o_, U, D = m.here[-1]; k = np.stack([u0 + (u1 - u0)*u, 1.06 - v*(depth + 1.30), 11.80 + 1.25*v], 1); n = np.array([0, 1.25, depth + 1.30]); n = n/np.linalg.norm(n); return k, np.tile(n, (len(k), 1))
            scales(S, (.55, .50), OLD)
        m.put('HeroRoof', [(x, d, z) for x in (-.008, l + .008) for d, z in ((1.06, 11.80), (-depth - .24, 13.05), (-depth - .24, 11.712), (1.06, 11.712))], [(-1, 0, 0)]*4 + [(1, 0, 0)]*4, [[0, 1, 2], [0, 2, 3], [4, 5, 6], [4, 6, 7]], np.zeros((8, 2)), GOLD*.5); m.put('HeroRoof', [(-.008, 1.06, 11.712), (l + .008, 1.06, 11.712), (l + .008, 1.06, 11.8), (-.008, 1.06, 11.8), (-.008, -depth - .24, 11.712), (l + .008, -depth - .24, 11.712), (l + .008, -depth - .24, 13.05), (-.008, -depth - .24, 13.05), (-.008, 1.06, 11.712), (l + .008, 1.06, 11.712), (l + .008, -depth - .24, 11.712), (-.008, -depth - .24, 11.712)], [(0, 1, 0)]*4 + [(0, -1, 0)]*4 + [(0, 0, -1)]*4, m.quads(3), np.zeros((12, 2)), GOLD*.5)
    # the link to the hall
    a, b = (X0 + 16.6, inn + .3) if s > 0 else (inn - .3, X0 - 16.6); Q = [(a, -10.6), (b, -10.6), (b, .207), (a, .207)]
    with side(Q[0], Q[1]): u = (b - a)/2; h = [archwin(u + .3*s, .80, 6.9, 9.72, cols=(1/3, 2/3), bars=(.35, .75), imposts=.35)]; [rosette(u + .3*s + e*1.05, 10.72, .17, 0) for e in (-1, 1)]
    with side(Q[2], Q[3]): h2 = [archwin(u, .80, 6.62, 9.72, cols=(1/3, 2/3), bars=(.35, .75), imposts=.35)]
    r = [k for k in upper(12.6, s=11.12, k=11.92, cap=False) if k[1] < 12.58] + [(0, 12.6, W*.6)]; skin(Q, r, {0: h, 2: h2}, True); deck(Q, 12.5995, STONE*.7); dentils(Q, .05, .125, 12.08, 12.22, .10, .20, True)
    # what is only on one side
    if s > 0:
        with at(0, 0):
            for x, y in ((22.75, -10.35), (right(-10.9) - .97, -10.35)): obelisk(x, -y, 14.60)
        bay()
    else:
        with side(C1[0], C1[1]): [edge(rect(5.7 + x, 1.5, 7.8, 9.9), [(0, -.02), (0, .02), (.04, .05), (.14, .05), (.14, -.05)], 0, tone=W) for x in (-3., 0, 3.)]
    # breastwork of the upper terrace beside the gallery is laid in garden()

def obelisk(x, d, z):
    """A stepped stump with an open iron lantern."""
    for i in range(4): e = .92 - .10*i; k = z - .1 + i*.66; box(x - e, x + e, d - e, d + e, k, k + .67, tone=Y, bevel=.01); box(x - e - .035, x + e + .035, d - e - .035, d + e + .035, k + .60, k + .68, tone=W*.92)
    zz = z + 2.56; I = lin('3b464a'); t = np.linspace(0, tau, 17)
    for r, h in ((.42, .06), (.30, .30), (.24, .85), (.30, 1.30), (.46, 1.62), (.42, 1.95), (.26, 2.10)): tube(np.stack([x + r*np.cos(t), d + r*np.sin(t), 0*t + zz + h], 1), .018, 5, 'HeroPaint', I)
    for a in np.arange(8)*tau/8: tube([(x + r*cos(a), d + r*sin(a), zz + h) for r, h in ((.42, -.06), (.42, .06), (.30, .30), (.24, .85), (.30, 1.30), (.46, 1.62), (.42, 1.95), (.26, 2.10))], .014, 5, 'HeroPaint', I)
    balls([(x + .75*g, d + .75*k, zz + .06) for g in (-1, 1) for k in (-1, 1)], .07, 8, 'HeroPaint', I)

def bay():
    """The wooden bay on the front corner, with its golden roof."""
    P = [(23.6, -11.30), (25.0, -13.62), (28.7, -13.62), (30.1, -11.30)]; body([(23.9, -11.2), (25.15, -13.3), (28.55, -13.3), (29.8, -11.2)], 6.3, 11.75, tone=BROWN*.6, mat='HeroWood')
    for a, b in zip(P[:-1], P[1:]):
        l = hypot(b[0] - a[0], b[1] - a[1])
        with side(a, b): woodbay(l, 1, d=.06)
    for x, y in P[1:3]: turned(x, -y - .04, [(.13, 6.6), (.13, 11.75)], 8, False, 'HeroWood', BROWN)
    e = cut(P + [(30.1, -10.5), (23.6, -10.5)], .32); skin(e, [(0, 11.66, BROWN), (0, 11.80, BROWN), (.07, 11.84, BROWN), (.07, 11.90, BROWN), (0, 11.92, BROWN)], None, True, mat='HeroWood'); deck(e, 11.915, GOLD*.6, 'HeroRoof'); deck(e, 11.665, BROWN, 'HeroWood', up=False)
    A = np.array([(23.35, -11.2), (24.85, -13.92), (28.85, -13.92), (30.35, -11.2)]); c_ = np.array([26.85, -11.0]); prof = [(1., 11.9), (.96, 12.35), (.85, 12.85), (.68, 13.25), (.50, 13.48)]
    for a, b in zip(A[:-1], A[1:]):
        def S(u, v, a=a, b=b):
            q = np.array(prof); l = np.r_[0, np.cumsum(np.hypot(np.diff(q[:, 0])*2.9, np.diff(q[:, 1])))]; l /= l[-1]; f = lambda v: (c_ + (a + (b - a)*u[:, None] - c_)*np.interp(v, l, q[:, 0])[:, None], np.interp(v, l, q[:, 1])); u, v = np.asarray(u, float), np.asarray(v, float)
            (X, z), (X1, z1), (X2, z2) = f(v), f(np.minimum(v + .01, 1)), f(np.maximum(v - .01, 0)); g = np.cross(np.tile([b[0] - a[0], -(b[1] - a[1]), 0], (len(u), 1)), np.stack([X1[:, 0] - X2[:, 0], -(X1[:, 1] - X2[:, 1]), z1 - z2], 1)); g /= np.linalg.norm(g, axis=1)[:, None]; g = np.where(g[:, 2:] < 0, -g, g); return np.stack([X[:, 0], -X[:, 1], z], 1), g
        scales(S, (.34, .27), OLD)
    for a in A: tube([(*(c_ + (a - c_)*r)*[1, -1], z) for r, z in prof], .045, 6, 'HeroRoof', GOLD*.7)
    B = c_ + (A - c_)*.52; B = np.concatenate([B, [[29., -10.4], [24.7, -10.4]]]); g = GOLD*.6; skin(B, [(0, 13.2, g), (0, 13.5, g), (.09, 13.56, g), (.09, 13.64, g*.8), (0, 13.68, g)], None, True, mat='HeroRoof'); deck(B, 13.675, g, 'HeroRoof'); D = c_ + (B - c_)*.55; skin(D, [(0, 13.6, g), (0, 13.86, g), (.07, 13.90, g), (0, 13.96, g)], None, True, mat='HeroRoof'); deck(D, 13.955, g, 'HeroRoof')


# --- the entrance pavilion --------------------------------------------------------------------------------------------------------------------------------------------
PX, PY, PR = -22.5, -37.3, 4.15
def octagon(r, x=PX, y=PY): return [(x + r*cos(pi/8 + i*pi/4 - pi/2 - pi/4), y + r*sin(pi/8 + i*pi/4 - pi/2 - pi/4)) for i in range(8)]
def pavilion():
    """Eight sides: carved doors, oval windows in curled frames, trellis, a frieze of garlands, a roof of golden scales with a lantern."""
    z = .10
    for i, r in enumerate((6.41, 6.08, 5.75, 5.42, 5.09)): t = -.50 + .15*i; Q = octagon(r); skin(Q, [(0, -3.4 if i == 0 else t - .16, RED), (0, t - .03, RED), (.03, t - .02, RED), (.03, t - .001, RED), (0, t, RED)], None, True, mat='HeroStep'); deck(Q, t - .0005, RED, 'HeroStep')
    m.warp = small
    try: _pavilion()
    finally: m.warp = None

def small(V, N):
    """The people at its doors in the photographs show that the pavilion is a little smaller than it was first drawn."""
    o, u, d = m.here[-1]; M = np.array([u, d, [0, 0, 1.]]); q = np.array([PX, PY, LIFT + .10]); return q + (o + V@M - q)*.92, N@M

def _pavilion():
    z = .10; P = octagon(PR); l = 2*PR*sin(pi/8); H = {}; zt = 4.12; g = l/2; dz = z + 2.86; gone = (3, 4)            # two sides stand inside the gallery behind
    for i in range(8):
        with side(P[i], P[(i + 1) % 8]):
            if i in gone: H[i] = []; continue
            q = rect(g, 1.72, z - .3, dz); h = [m.grow(q, .10)]; edge([(g + .86, z - .02), (g + .86, dz), (g - .86, dz), (g - .86, z - .02)], [(0, -.30), (0, .05), (.04, .08), (.10, .08), (.13, .11), (.17, .11), (.17, -.05)], 0, tone=W, shut=False); doors(g, 1.72, z, dz - .01)
            o = [(g + .50*cos(a), 3.52 + .33*sin(a)) for a in np.linspace(0, tau, 29)[:-1]]; edge(o, [(0, -.25), (0, .05), (.03, .07), (.06, .07), (.06, -.05)], 0, tone=W); h.append(m.grow(o, .03)); window(m.grow(o, .02), -.12, cols=(), bars=(), frame=.05, wood=BROWN)
            rib([(g + .24*cos(a), 3.52 + .15*sin(a)) for a in np.linspace(0, tau, 19)[:-1]], .03, -.19, .05, 'HeroWood', BROWN, closed=True); [rib([(g + .24*cos(a), 3.52 + .15*sin(a)), (g + .48*cos(a), 3.52 + .31*sin(a))], .03, -.19, .045, 'HeroWood', BROWN) for a in np.arange(8)*pi/4 + pi/8]
            relief(g - .84, g + .84, 2.98 + .03, 4.08, lambda P: rococo(P, g, 3.52), .001, .075, .018, tone=W)
            for s in (-1, 1):                                    # trellis between white strips
                a, b = sorted((g + s*1.12, g + s*(l/2 - .03))); box(*sorted((g + s*1.02, g + s*1.14)), -.05, .075, z - .02, zt, tone=W); f = rect((a + b)/2, b - a, z + .12, zt - .02); lattice(f, .128, .036, .003, .040, Y*1.04, slope=1.15); box(a - .01, b + .01, -.05, .07, z - .02, z + .15, tone=W); box(a, b, -.05, .07, zt - .05, zt, tone=W)
            box(g - 1.03, g + 1.03, -.05, .05, dz + .14, dz + .22, tone=W); H[i] = h
    for x, y in P: turned(x, -y, [(.17, z - .02), (.17, z + .16), (.12, z + .20), (.115, 3.0), (.15, 3.03), (.15, 3.10), (.13, 3.12)], 14, False, tone=W); turned(x, -y, [(.17, 3.10), (.17, zt)], 8, True, tone=W)
    r = [(0, -.2, Y), (0, zt, W), (.06, zt + .01, W), (.06, zt + .20, W), (.10, zt + .22, W), (.10, zt + .34, W), (.40, zt + .38, W), (.40, zt + .48, W), (.48, zt + .55, W), (.52, zt + .64, W*.62), (0, zt + .74, W), (0, zt + .80, Y), (0, 5.72, W), (.04, 5.73, W), (.04, 5.80, W), (.16, 5.88, W), (.26, 5.94, W), (.26, 6.02, W*.7), (0, 6.08, W)]
    skin(P, r, H, True, drips=[(zt, .10, .5)]); dentils(P, .05, .27, zt + .26, zt + .365, .10, .42, True); deck(P, 6.07, SCALE*.6)
    for i in range(8):
        with side(P[i], P[(i + 1) % 8]): lights(l/2 - .6, l/2 + .6, .30, zt + .72, W); relief(.05, l - .05, zt + .84, 5.70, lambda Q: garlands(Q, l), .002, .085, .019, tone=W)
    A = [22.5 + 45*i for i in range(9)]; roof(PX, PY, 4.42, 4.42, A, [(.99, 5.98), (.93, 6.42), (.80, 6.86), (.64, 7.24), (.50, 7.46)], (.36, .28), SCALE*1.05, ribs=.05, rib_tone=GOLD*.7); g_ = GOLD*.65
    o = octagon(2.36); skin(o, [(0, 7.2, g_), (0, 7.42, g_), (.09, 7.48, g_), (.09, 7.56, g_*.8), (0, 7.60, g_)], None, True, mat='HeroRoof'); roof(PX, PY, 2.36, 2.36, A, [(1., 7.59), (.62, 7.86), (.50, 8.16)], (.36, .28), SCALE, ribs=.035, rib_tone=g_)
    with at(PX, PY):
        turned(0, 0, [(1.22, 7.8), (1.22, 8.16), (1.30, 8.20), (1.30, 8.28), (1.08, 8.32), (1.08, 8.92), (1.20, 8.96), (1.28, 9.04), (1.28, 9.12), (1.0, 9.2), (.55, 9.34), (.1, 9.42)], 8, True, 'HeroRoof', g_)
        for i in range(8):
            with at(0, 0, i/2): boxes([(0, 1.01, w) for w in np.arange(8.40, 8.90, .09)], (.62, .08, .04), 'HeroRoof', g_*.6, bevel=0); [box(s*.36 - .04, s*.36 + .04, .96, 1.05, 8.3, 8.95, mat='HeroRoof', tone=g_) for s in (-1, 1)]

def rococo(P, u, z):
    """The frame round an oval window: a smooth cushion with a raised rim, a scroll at each corner, leaves in the middle of each side."""
    X, Z = P[..., 0] - u, P[..., 1] - z; a, b = np.abs(X), np.abs(Z); h = np.where((a < .575 + .075*(b/.40)**2) & (b < .375 + .055*(a/.60)**2), .42, 0.); t = np.linspace(-1, 1, 13)
    for s in (-1, 1):
        h = np.maximum(h, stroke(P, np.stack([u + .58*t, z + s*(.375 + .055*t**2)], 1), .045, .75)); h = np.maximum(h, stroke(P, np.stack([u + s*(.575 + .075*t**2), z + .38*t], 1), .045, .75))
        for e in (-1, 1): h = np.maximum(h, stroke(P, curl((u + s*.665, z + e*.435), .075, 90 - 90*s, 1.3, 16, s*e), np.linspace(.045, .022, 16))); h = np.maximum(h, leaf(P, (u + s*.585, z + e*.40), (u + s*.50, z + e*.50), .10, .9, 2)); h = np.maximum(h, leaf(P, (u + s*.64, z + e*.34), (u + s*.75, z + e*.27), .10, .9, 2)); h = np.maximum(h, stroke(P, curl((u + s*.30, z + e*.425), .045, 90, 1.1, 12, s*e), .026))
        h = np.maximum(h, leaf(P, (u - .02, z + s*.39), (u - .22, z + s*.45), .11, 1, 3)); h = np.maximum(h, leaf(P, (u + .02, z + s*.39), (u + .22, z + s*.45), .11, 1, 3)); h = np.maximum(h, dome(P, (u, z + s*.42), .05, .045)); h = np.maximum(h, leaf(P, (u + s*.60, z), (u + s*.65, z + .17), .09, 1, 2)); h = np.maximum(h, leaf(P, (u + s*.60, z), (u + s*.65, z - .17), .09, 1, 2))
    r = np.hypot(X/.545, Z/.375); return np.where(r < 1, 0, h)

def garlands(P, l):
    """Two strings of roses that hang from a wreath in the middle, with flying ribbons."""
    u = l/2; z = 5.50; h = np.maximum(swag(P, (.46, z), (u - .20, z), .30, .17, 2, .50, True), swag(P, (u + .20, z), (l - .46, z), .30, .17, 7, .50, True)); w = np.linspace(np.radians(125), np.radians(415), 21); h = np.maximum(h, roses(P, np.stack([u + .20*np.cos(w), z - .13 + .20*np.sin(w)], 1), .11, 4, 1.))
    for s in (-1, 1): h = np.maximum(h, .8*ribbon(P, wave((u + s*.10, z + .04), (u + s*.60, z + .13), 1.6, s*.055), .042)); h = np.maximum(h, .8*ribbon(P, wave((u + s*(l/2 - .46), z), (u + s*(l/2 - .92), z + .09), 1.4, s*.055), .04))
    return h

def doors(u, w, z0, z1):
    """Two dark leaves: a tall panel with a curved head, a round one below, carved leaves, brass knobs."""
    d = -.16; B = lin('38170a'); box(u - w/2 - .02, u + w/2 + .02, d - .12, d, z0 - .3, z1 + .02, mat='HeroWood', tone=B*.9); box(u - .035, u + .035, d - .02, d + .035, z0, z1, mat='HeroWood', tone=B)
    for s in (-1, 1):
        x = u + s*w/4; b = w/4 - .11; zt, zm, zr = z1 - .30, z0 + 1.22, z0 + .62; q = [(x - b, zm), (x + b, zm), (x + b, zt), *map(tuple, arc((x, zt + .30), hypot(b, .30), -90 + 0 + np.degrees(np.arctan2(b, .30)), -90 - np.degrees(np.arctan2(b, .30)), 8))]
        edge(q, [(.03, -.03), (.03, .02), (0, .035), (-.03, .02), (-.05, .0), (-.05, -.03)], d, 'HeroWood', B); plate(c.inset(c.closed(q), -.10), [], d - .02, d + .022, .015, 'HeroWood', B)
        for r0, h in ((.27, .035), (.17, .03)): edge([(x + r0*.86*cos(a), zr + r0*1.15*sin(a)) for a in np.linspace(0, tau, 25)[:-1]], [(-.03, -.03), (-.03, .01), (0, h), (.03, .01), (.03, -.03)], d, 'HeroWood', B)
        balls([(x, d - .03, zr)], .10, 10, 'HeroWood', B, squash=1.4)
        relief(x - b, x + b, z0 + .12, z0 + .32, lambda P: np.maximum(leaf(P, (x, z0 + .22), (x - b*.95, z0 + .24), .16, 1, 3), leaf(P, (x, z0 + .22), (x + b*.95, z0 + .24), .16, 1, 3)), d, .035, .015, 'HeroWood', B); relief(x - b, x + b, zr + .33, zm - .06, lambda P: np.maximum(np.maximum(leaf(P, (x, zr + .42), (x - b*.95, zr + .38), .15, 1, 3), leaf(P, (x, zr + .42), (x + b*.95, zr + .38), .15, 1, 3)), dome(P, (x, zr + .43), .06, .06)), d, .035, .015, 'HeroWood', B); relief(x - b, x + b, z1 - .26, z1 - .08, lambda P: np.maximum(leaf(P, (x, z1 - .16), (x - b*.95, z1 - .16), .14, 1, 3), leaf(P, (x, z1 - .16), (x + b*.95, z1 - .16), .14, 1, 3)), d, .035, .015, 'HeroWood', B)
        balls([(u + s*.10, d + .06, z0 + 1.0), (u + s*.10, d + .06, z0 + 1.42)], .032, 8, 'HeroGold', GOLD); turned(u + s*.10, d + .02, [(.012, z0 + 1.0), (.012, z0 + 1.42)], 6, False, 'HeroGold', GOLD)

def gallery():
    """The low house that links the pavilion with the hall: the wall with the name, and to the inside a row of arched windows between columns."""
    P = [(left(-36.4), -36.4), (-20.6, -36.4), (-20.6, -18.), (left(-18.) - .02, -18.)]; r = [(0, FOOT, Y)] + rust(-3.2, 3.95, .325) + string(3.95, .34, .12) + [(0, 4.30, Y), (0, 4.78, W)] + cornice(4.78, .46, .30); H = {}
    with side(P[1], P[2]):
        l = 18.4; H[1] = [archwin(5.6 + 2.9*i, .95, .55, 2.75, imposts=.22) for i in range(4)]; ionic([4.15 + 2.9*i for i in range(5)], .20, .20, 3.95, .19, tone=W); [box(4.15 + 2.9*i - .30, 4.15 + 2.9*i + .30, -.05, .50, -3.4, .22, tone=W) for i in range(5)]
    with side(P[3], P[0]):
        for i in range(5): u = 2.4 + 3.3*i; H.setdefault(3, []).append(plainwin(u, 1.05, 1.6, 3.3, tone=W*.8))
    skin(P, r, H, True, drips=[(3.95, .15, .7), (4.7, .1, .3)]); deck(P, 5.235, STONE*.75, step=2.5); beam([(-20.6, -33.7), (-20.6, -17.7)], .42, string(3.95, .34, .12) + [(0, 4.30, Y), (0, 4.78, W)] + cornice(4.78, .46, .30), 3.94, drips=[(4.7, .1, .3)]); I = GOLD*.16
    with side(P[0], P[1]):
        for t, a, b, z in (('MÜSLÜM MAQOMAYEV ADINA', 1.05, 4.10, 2.92), ('AZƏRBAYCAN DÖVLƏT', 1.38, 3.77, 2.60), ('FİLARMONİYASI', 1.72, 3.43, 2.28)): writing(t, a, b, z, .165, .0, .03, 'HeroPaint', I)


# --- the garden side ------------------------------------------------------------------------------------------------------------------------------------------------
YB = 43.0; FLOOR, ROUND = .45, 2.28
def garden():
    """The upper terrace, the stairs, the summer garden on the roof of the lower storey, and its walls to the streets."""
    # breastwork of the upper terrace
    with side((21.6, 9.86), (-19.35, 9.86)):
        l = 40.95; k = 9; w = l/k; rail(0, l, .0, LEDGE, LEDGE + 1., .28, posts=[(w*i, .5) for i in range(1, k)]); [pier(np.clip(w*i, .25, l - .25), 0, .48, .40, LEDGE, LEDGE + 1.1) for i in range(k + 1)]
    # the raised part before the hall with wide stairs
    a, b = -18.9, 21.1; y = 16.2; Q = [(a, 9.0), (b, 9.0), (b, y), (a, y)]; skin(Q, [(0, -3., Y), (0, 2.0, W), (.05, 2.02, W), (.05, 2.1, W), (.12, 2.2, W), (.12, ROUND - .03, W*.7), (0, ROUND, W)], None, True); deck(Q, ROUND - .001, STONE*.95, step=1.6); mid = (a + b)/2
    with side((b, y), (a, y)):
        l = b - a; s0, s1 = l/2 - 5.2, l/2 + 5.2; n = 12; h = (ROUND - FLOOR)/n
        for i in range(n): box(s0, s1, -.05, .34*(n - i), FLOOR - .2 if i == 0 else FLOOR + h*i - .02, FLOOR + h*(i + 1) - (.002 if i == n - 1 else 0), mat='HeroStep', tone=STONE*1.1, bevel=.015)
        for u0, u1 in ((0, s0 - .55), (s1 + .55, l)): k = 4; w = (u1 - u0)/k; rail(u0 + .012, u1 - .012, -.18, ROUND, ROUND + .95, .26, posts=[(u0 + w*i, .5) for i in range(1, k)]); [(pier(np.clip(u0 + w*i, u0 + .25, u1 - .25), -.18, .50, .42, ROUND, ROUND + 1.06), lampbowl(np.clip(u0 + w*i, u0 + .25, u1 - .25), -.18, ROUND + 1.06, i % 2)) for i in range(k + 1)]
        for u in (s0 - .28, s1 + .28): m.put('HeroStone', *slope(u, .34*n)); lampbowl(u, .34*n + .05, FLOOR + .52, 0)
    # the garden roof: one body with its walls
    E, over = rear_outline(); P, names = jog(E, over); H = {}; n = len(P); f = lambda y, o: right(y) + o; el = left(YB); ST = [(25., 13.), (f(13., -.35), 13.), (f(27., -.35), 27.), (f(27., -.20), 27.), (f(38.7, -.20), 38.7)]; hs = {}; top_ = FLOOR + .19; streetr = [(0, -9., Y)] + rust(-7.4, .05, .39) + cornice(.05, .55, .32) + [(0, .62, Y), (0, .64, Y)]
    for i, k in enumerate(names):
        a, e = P[i], P[(i + 1) % n]; l = np.hypot(*(e - a))
        with side(a, e):
            if k == 'corner': H[i] = [blindgate(l*.40, 1.22)]
            elif k == 'corner2': H[i] = [blindgate(l/2, .80, .22)]
            elif k == 'arch': H[i] = [bigarch(l/2, 1.22 if l > 2.9 else 1.0)]
            elif k == 'round': H[i] = [roundwin(l/2, -2.66, .40)]
            elif k == 'door': H[i] = [roundwin(l/2, -2.66, .40)] + [sidedoor(l/2, 1.35, -5.75, -3.75)]
            if k in ('arch', 'round'):                       # a column at both ends of a row and between its parts
                if names[i - 1] == 'ret' and k == 'arch': doric(.34)
                elif 'arch' in (k, names[i - 1]): doric(0.)
                if names[(i + 1) % n] == 'ret' and k == 'arch': doric(l - .34)
    with side(ST[1], ST[2]): hs[1] = [plainwin(u, .85, -1.65, -.62, bars=(.5,), tone=W*.72, kind=None) for u in (4.4, 6.9, 9.1, 11.3)]; [wedges(u, .85, -.62) for u in (4.4, 6.9, 9.1, 11.3)]
    with side(ST[3], ST[4]): hs[3] = [tallarch(4.2, .56, -2.25, -1.1), tallarch(6.25, .56, -6.3, -1.1, True), tallarch(8.2, .56, -2.25, -1.1)]
    skin(ST, streetr, hs, drips=[(.05, .18, .8)], caps=True); yard.parkwall(el, streetr); skin(E, ENT, None, True, only=[i for i in range(len(E)) if over[i] != 'inner'])
    top = [(0, -2.09, Y), (-.08, -2.08, Y), (-.08, FLOOR + .1, Y)]; g = [(0, -9., Y)] + rust(-7.4, -3.52, .39) + string(-3.52, .38, .12) + rust(-3.13, -2.12, .34) + top; pl = [(0, -9., Y), (0, -3.52, W)] + string(-3.52, .38, .12) + [(0, -3.12, Y)] + top
    skin(P, g, H, True, only=[i for i in range(n) if names[i] in ('pier', 'corner', 'corner2', 'door', 'ret')], drips=[(-2.1, .16, .8)]); skin(P, pl, H, True, only=[i for i in range(n) if names[i] in ('arch', 'round')], drips=[(-2.1, .16, .8)])
    deck(E, -2.1, W, up=False); deck(ST[:4] + [(f(38.6, -.2), 38.6)] + [tuple(q) for q, k in zip(E, over) if k != 'inner'][1:] + [(el, 40.6), (el - .1, 13.)], top_, STONE, step=1.8); frieze(E, over); parapet(ST); shell()

BACK = .36
def jog(E, names):
    """The arches stand a little behind the line of the piers; the band over them runs straight on."""
    P, L = [], []; low_ = lambda k: k in ('arch', 'round')
    for (x, y), k, b in zip(E, names, [names[-1]] + names[:-1]):
        if low_(k) != low_(b): P.append((x, y - BACK*low_(b))); L.append('ret'); y = y if not low_(k) else y - BACK; P.append((x, y)); L.append(k)
        else: P.append((x, y - BACK*low_(k))); L.append(k)
    return np.array(P), L

ENT = [(0, -2.1, W), (.04, -2.099, W), (.04, -1.90, W), (.07, -1.88, W), (.07, -1.70, W), (.12, -1.66, W), (.12, -1.60, W), (.03, -1.58, W), (.03, -1.04, W)] + [(o + .03, z, t) for o, z, t in cornice(-1.04, .52, .46)[1:-1]] + [(0, -.50, W*.7), (0, -.48, Y), (0, FLOOR + .19, Y)]

def rear_outline():
    """The part at the back with the white band, as a body of its own that reaches a little round both corners."""
    L = []; add = lambda k, x, y: L.append((k, (x, y))); f = lambda y, o: right(y) + o
    add('pier', f(38.6, -1.4), 38.6); add('corner', f(38.6, -.02), 38.6); R = f(YB, -.02)
    def group(x, y, parts):
        for k, w in parts: add(k, x, y); x -= w
        return x
    x = group(R, YB, [('pier', 1.15), ('round', 1.35), ('arch', 3.0), ('round', 1.35), ('pier', 3.0), ('round', 1.35), ('arch', 3.0), ('arch', 3.0), ('pier', .9)]); w = x - 5.75; add('door', x, YB); add('step2', 5.75, YB); L[-1] = ('pier', L[-1][1])
    x = group(5.75, YB + .95, [('pier', .75), ('arch', 3.1), ('round', 1.7), ('arch', 3.1), ('arch', 3.1), ('round', 1.7), ('arch', 3.1), ('pier', .75)]); add('pier', x, YB + .95); x = group(x, YB, [('pier', 1.4), ('arch', 3.0), ('round', 1.4), ('arch', 3.0), ('round', 1.4), ('arch', 3.0)]); add('pier', x, YB)
    e = left(YB) - .10; add('corner2', e, YB); add('pier', e, 40.6); add('inner', e + 1.4, 40.6); return np.array([q for _, q in L], float), [k for k, _ in L]

def frieze(P, names):
    """Grooved blocks in the white band of the garden storey, small blocks under its cornice, and the Doric columns."""
    n = len(P)
    for i, k in enumerate(names):
        if k == 'inner': continue
        a, b = P[i], P[(i + 1) % n]; l = np.hypot(*(b - a))
        if l < .5: continue
        with side(a, b):
            q = max(1, round(l/1.45)); us = (np.arange(q) + .5)*l/q
            for u in us: boxes([(u + x, .055, -1.31) for x in (-.13, 0, .13)], (.095, .07, .54), tone=W, bevel=.02); box(u - .21, u + .21, -.05, .10, -1.10, -1.03, tone=W)
            q = max(1, round(l/.48)); boxes([((j + .5)*l/q, .22, -.85 + .003*(i % 2)) for j in range(q)], (.17, .34, .10), tone=W)

def doric(u):
    d = .11; turned(u, d, [(.31, -9.), (.31, -5.0), (.33, -4.98), (.33, -4.90), (.27, -4.84), (.255, -4.4), (.215, -2.46), (.235, -2.44), (.235, -2.38), (.22, -2.36), (.24, -2.31), (.29, -2.23)], 20, False, tone=W); box(u - .31, u + .31, d - .31, d + .31, -2.235, -2.09, tone=W)

def bigarch(u, r):
    [box(*sorted((u + g*(r - .004), u + g*(r + .15))), -.1, .14, -3.535, -3.125, tone=W) for g in (-1, 1)]; s = -3.32; B = RED*.9; q = arch(u, r, -6.6, s, 18); k = fan(u, r, s, -.22, B); window(rect(u, 2*r + .04, -6.6, s - .05), -.22, cols=(.25, .5, .75), bars=(.30, .72), frame=.10, sash=.07, wood=B, kind=k); box(u - r, u + r, -.3, -.18, s - .07, s + .05, mat='HeroWood', tone=B)
    edge(q, [(0, -.38), (0, .012), (.03, .012), (.03, -.05)], 0, tone=W); edge([(u + r, s), *map(tuple, arc((u, s), r, 0, 180, 20)[1:-1]), (u - r, s)], [(-.006, -.05), (-.006, .03), (.03, .06), (.12, .06), (.14, .09), (.21, .09), (.21, -.05)], 0, tone=W, shut=False); return m.grow(q, .016)

def tallarch(u, r, z0, s, door=False):
    q = arch(u, r, z0, s, 14); sash(q, -.2, cols=(.5,), bars=(.24, .46, .62, .80) if door else (.62,), wood=RED*.8); wedges(u, 2*r, s + r); 
    if not door: box(u - r - .09, u + r + .09, -.12, .10, z0 - .08, z0 + .01, tone=W)
    return trim_(q, .10, .34, W*.75)

def blindgate(u, r, reach=.5):
    s = -3.15; q = arch(u, r, -8.9, s, 20); flat(m.grow(q, .03), -.10, tone=W*.97); edge(q, [(0, -.14), (0, .012), (.03, .012), (.03, -.05)], 0, tone=W); edge([(u + r, s), *map(tuple, arc((u, s), r, 0, 180, 20)[1:-1]), (u - r, s)], [(-.006, -.05), (-.006, .03), (.04, .06), (.16, .06), (.18, .09), (.26, .09), (.26, -.05)], 0, tone=W, shut=False); [skin_box(*sorted((u + g*(r - .01), u + g*(r + reach))), -3.48, -3.14, .13) for g in (-1, 1)]; return m.grow(q, .016)

def roundwin(u, z, r):
    q = disc(u, z, r, 22); edge(q, [(0, -.30), (0, .05), (.04, .07), (.10, .07), (.13, .10), (.17, .10), (.17, -.05)], 0, tone=W); window(m.grow(q, .02), -.16, cols=(.5,), bars=(.5,), frame=.05, wood=BROWN); return m.grow(q, .06)

def sidedoor(u, w, z0, z1):
    q = rect(u, w, z0 - 1.2, z1); window(rect(u, w + .04, z0 - 1.2, z1 + .02), -.18, cols=(.5,), bars=(.45, .8), frame=.12, wood=RED); return trim_(q, .10, .34, W)

def parapet(ST):
    """Yellow piers and white balusters round the garden, black lamps on the piers."""
    z = FLOOR + .19; top = 1.50; el = left(YB)
    for i in (1, 3, 0):
        a, b = np.array(ST[i:i + 2] if i else [(el, 25.2), (el - .1, 14.2)]); l = np.hypot(*(b - a)); o = 2.2 if i == 1 else .3
        with side(a, b):
            if i < 3: k = 5 if i else 4; w = (l - o)/k; [pier(np.clip(o + w*j, .3, l - .3), -.17, .55, .34, z, top + .02) for j in range(k + 1)]; rail(o, l, -.17, z - .02, top, .30, posts=[(o + w*j, .54) for j in range(1, k)]); [lampbowl(o + w*j, -.17, top + .02, j % 2) for j in range(1, k)]
            else: box(0, 2.3, -.34, 0, z, top - .08, tone=Y); box(5.4, l, -.34, 0, z, top - .08, tone=Y); box(-.02, 2.33, -.40, .06, top - .10, top + .02, tone=W); box(5.37, l + .02, -.40, .06, top - .10, top + .02, tone=W); rail(2.3, 5.4, -.17, z - .02, top, .30); [lampbowl(u, -.17, top + .02, 1) for u in (1.6, 6.3, 9.6)]
    # the garden front as three straight runs
    R = right(YB) - .02; e = left(YB) - .10
    for a, b, k in (((right(38.6) - .02, 38.6), (R, YB), 1), ((R, YB), (5.75, YB), 6), ((5.75, YB), (5.75, YB + .95), 0), ((5.75, YB + .95), (-11.55, YB + .95), 5), ((-11.55, YB + .95), (-11.55, YB), 0), ((-11.55, YB), (e, YB), 4), ((e, YB), (e + .05, 39.3), 1)):
        l = hypot(b[0] - a[0], b[1] - a[1])
        with side(a, b):
            if k < 2: box(.012, l - .012, -.35, -.012, z, top - .08, tone=Y); box(-.01, l + .01, -.41, .048, top - .104, top + .015, tone=W); continue
            w = (l - 1.6)/k; rail(.8, l - .8, -.17, z - .02, top, .30, posts=[(.8 + w*j, .62) for j in range(1, k)]); [box(x0, x1, -.34, 0, z, top - .08, tone=Y) for x0, x1 in ((0, .8), (l - .8, l))]; [box(x0, x1, -.40, .06, top - .10, top + .02, tone=W) for x0, x1 in ((-.02, .84), (l - .84, l + .02))]
            for j in range(k + 1): u = .8 + w*j if 0 < j < k else (.4 if j == 0 else l - .4); (pier(u, -.17, .62, .34, z, top + .02) if 0 < j < k else None); lamp(u, -.17, top + .01)

def lamp(u, d, z, k=1.):
    """A small black lantern with six panes."""
    turned(u, d, [(.09*k, z), (.09*k, z + .03*k), (.03*k, z + .06*k), (.03*k, z + .12*k), (.07*k, z + .14*k)], 8, False, 'HeroPaint', IRON); m.turned(u, d, [(.075*k, z + .14*k), (.135*k, z + .40*k)], 6, True, 'HeroPane', (.95, .9, .75)); a = pi/6 + tau*np.arange(6)/6
    for x in a: tube([(u + .078*k*cos(x), d + .078*k*sin(x), z + .13*k), (u + .138*k*cos(x), d + .138*k*sin(x), z + .41*k)], .010*k, 4, 'HeroPaint', IRON)
    turned(u, d, [(.17*k, z + .395*k), (.17*k, z + .42*k), (.07*k, z + .52*k), (.075*k, z + .55*k), (.02*k, z + .60*k), (.01*k, z + .68*k)], 6, True, 'HeroPaint', IRON)

def lampbowl(u, d, z, hand):
    """A white bowl with a bent iron arm and a lamp that hangs from it."""
    bowl(u, d, z, .46, tone=W); s = 1 if hand else -1; t = np.linspace(0, 1, 26); q = np.stack([u - s*.45*np.sin(pi*t)*(1 - .1*t) + s*.55*t**3, 0*t + d, z + .45 + 1.75*t - .35*t**5], 1); tube(q, .020, 5, tone=IRON); e = q[-1]; r = curl((e[0] + s*.18, e[2] - .02), .19, 180 if s > 0 else 0, 1.1, 14, -s); tube([(a, d, b) for a, b in r], .015, 5, tone=IRON); r = curl((u - s*.30, z + .75), .16, 0, 1.2, 14, s); tube([(a, d, b) for a, b in r], .014, 5, tone=IRON)
    x = e[0] + s*.36; tube([(x, d, e[2] - .02), (x, d, e[2] - .16)], .010, 4, tone=IRON); lamp(x, d, e[2] - .66, .8)

def slope(u, L):
    """The low wall beside the stairs."""
    q = [(-.1, FLOOR - .3), (L + .35, FLOOR - .3), (L + .35, FLOOR + .52), (L - .25, FLOOR + .52), (-.1, ROUND + .55)]; V, N, F = [], [], []; n = len(q)
    for x, s in ((u - .25, -1), (u + .25, 1)): b = len(V); V += [(x, d, z) for d, z in q]; N += [(s, 0, 0)]*n; F += [(b, b + 1, b + 2), (b, b + 2, b + 3), (b, b + 3, b + 4)]
    for i in range(n): (d0, z0), (d1, z1) = q[i], q[(i + 1) % n]; l = hypot(d1 - d0, z1 - z0); o = (0, (z1 - z0)/l, -(d1 - d0)/l); b = len(V); V += [(u - .25, d0, z0), (u + .25, d0, z0), (u + .25, d1, z1), (u - .25, d1, z1)]; N += [o]*4; F += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    V = np.array(V); return V, N, F, V[:, 1:]/m.TILE, Y

def shell():
    """The open-air stage: a wide arch over a wooden floor, a vault that narrows to the back, side walls with pilasters and vases."""
    x, y0, y1 = -17., 25., 39.4; yc = (y0 + y1)/2; w = (y1 - y0)/2; z0 = FLOOR + .1; foot = 1.4; R, hz = w - .75, 6.55
    with at(x, yc, 1):                                   # the arch looks to +x; u runs to the back of the garden
        A = lambda r, o=0.: [(r + o, foot), *[((r + o)*cos(a), foot + (hz + o)*sin(a)) for a in np.linspace(0, pi, 41)[1:-1]], (-r - o, foot)]
        q = [(R, z0), *A(R), (-R, z0)]; prof = [(-.0, -.45), (0, .06), (.08, .10), (.24, .10), (.26, .05), (.62, .05), (.64, .12), (.80, .16), (.90, .16), (.90, -.6)]; edge(q, prof[:4], 0, tone=W, shut=False); edge(q, prof[3:7], 0, tone=Y, shut=False); edge(q, prof[6:] + [(.52, -.6)], 0, tone=W, shut=False)
        s = A(R, .44); L = c.join(s); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; k = 30       # flowers and leaves along the band
        for i in range(k): t = (i + .5)*d[-1]/k; u, z = [np.interp(t, d, L[:, j]) for j in (0, 1)]; balls([(u, .06, z)], .085, 8, tone=W); u2, z2 = [np.interp(t + d[-1]/k/2, d, L[:, j]) for j in (0, 1)]; ang = atan2(z2 - z, u2 - u); [m.solid([(u2 + cos(ang + g)*a_ - sin(ang + g)*b_, z2 + sin(ang + g)*a_ + cos(ang + g)*b_) for a_, b_ in ((-.17, 0), (0, -.06), (.17, 0), (0, .06))], .04, .085 - .006*(g > 0), tone=W) for g in (.5, -.5)]
        # the vault inside and its roof
        n = 40; a = np.linspace(0, pi, n + 1); D = np.array([0., -1.5, -3.2, -5., -6.6, -7.8, -8.5]); f = np.array([1., .985, .94, .86, .72, .50, .20])
        def dome(r, h, back, off, inside):
            V = np.array([[(r*g*cos(t), dd*back + off, foot + h*g*sin(t)) for t in a] for dd, g in zip(D, f)]); du, dv = np.gradient(V, axis=1), np.gradient(V, axis=0); N = np.cross(du, dv); N /= np.maximum(np.linalg.norm(N, axis=2), 1e-9)[..., None]; c0 = np.array([0, -3., foot]); g = np.sign(((V - c0)*N).sum(2)); N *= g[..., None]; N = -N if inside else N; return V, N
        V, N = dome(R + .02, hz + .02, 1., -.30, True); m.put('HeroStone', V.reshape(-1, 3), N.reshape(-1, 3), m.grid_faces(n + 1, len(D)), V[..., :2].reshape(-1, 2)/m.TILE, W*.9); low_ = [(1, 1), (-1, -1)]
        for g in (1, -1): q = np.array([(g*R*r + g*.02, dd - .30) for dd, r in zip(D, f)]); k_ = len(q); m.put('HeroStone', np.concatenate([np.c_[q, np.full(k_, z0 - .1)], np.c_[q, np.full(k_, foot + .0)]]), np.tile([-g, .15, 0], (2*k_, 1)), [t for i in range(k_ - 1) for t in ((i, i + 1, k_ + i + 1), (i, k_ + i + 1, k_ + i))], np.zeros((2*k_, 2)), W*.9)
        e = f[-1]*R; m.put('HeroStone', [(-e - .1, -8.79, z0 - .1), (e + .1, -8.79, z0 - .1), (e + .1, -8.79, foot + 1.6), (-e - .1, -8.79, foot + 1.6)], [(0, 1, 0)]*4, m.quads(1), np.zeros((4, 2)), W*.9); box(-.55, .55, -8.9, -8.72, z0, z0 + 2.75, mat='HeroWood', tone=BROWN)
        for t0, t1 in ((2, 90), (90, 178)):
            def S(u, v, t0=t0, t1=t1):
                t = np.radians(t0 + (t1 - t0)*v if t0 < 90 else t1 - (t1 - t0)*v); dd = -.35 - 9.7*u; g = np.sqrt(1 - (.97*u)**2.4); X = np.stack([(R + .62)*g*np.cos(t), dd, foot + (hz + .62)*g*np.sin(t)], 1); N = np.stack([np.cos(t)/(R + .6), 0*t + .02, np.sin(t)/(hz + .6)], 1); return X, N/np.linalg.norm(N, axis=1)[:, None]
            scales(S, (.50, .42), SCALE*1.1, under=19)
        box(-R + .0, R, -8.6, -.12, z0 - .3, z0 + .62, mat='HeroWood', tone=lin('6a5238')); box(-w + .02, w - .02, -.16, .10, z0 - .3, z0 + .66, tone=Y)
    e = left(33) + .6; Q = [(e, y0 + .1), (x - .3, y0 + .1), (x - .3, y1 - .1), (e, y1 - .1)]; T = 4.35; H = {}
    r = [(0, FLOOR, Y), (0, 3.35, W), (.05, 3.36, W), (.05, 3.5, W), (0, 3.52, Y), (0, 3.72, W)] + cornice(3.72, .50, .34) + [(0, T - .12, Y), (0, T, W)]
    for a, b in ((Q[0], Q[1]), (Q[2], Q[3])): skin([a, b], r, caps=True)
    yard.stagehouse((e - .012, y1 - .09), (e - .012, y0 + .09), r)
    half = [(q, R*g*sqrt(max(0, 1 - ((T - foot)/(hz*g))**2)) + .26) for q in (1.2, 2.4, 3.6, 4.8, 6., 7., 7.6) for g in [np.interp(q - .3, -D[:], f)]]      # where the vault goes through the flat roof beside it
    back_ = [(e, y0 + .1), (x - 1.2, y0 + .1), *[(x - q, yc - b) for q, b in half], (x - 8.4, yc - .4), (x - 8.4, yc + .4), *[(x - q, yc + b) for q, b in half[::-1]], (x - 1.2, y1 - .1), (e, y1 - .1)]; deck([(q[0] - .012*(q[0] == e), q[1]) for q in back_], T - .002, STONE*.7)
    for a, b in ((Q[0], Q[1]), (Q[2], Q[3])):
        l = hypot(b[0] - a[0], b[1] - a[1])
        with side(a, b):
            for u in (.42, l/3, 2*l/3, l - .42): boxes([(u + g*.16, .06, 1.98) for g in (-1, 0, 1)], (.12, .14, 2.62), tone=W); box(u - .34, u + .34, -.05, .11, FLOOR, 3.3, tone=W); relief(u - .40, u + .40, 2.92, 3.34, lambda P: acanthus(P, u, 2.94, .30, .38), .10, .12, .022, tone=W); box(u - .42, u + .42, -.05, .22, 3.28, 3.38, tone=W); box(u - .40, u + .40, -.5, .16, 3.36, T + .06, tone=W); bowl(u, -.18, T + .05, .52, tone=W)
    with at(x, yc, 1):                                      # the ends of the arch stand on solid piers
        for g in (-1, 1): box(*sorted((g*(R + .02), g*(w - .02))), -.62, .13, FLOOR - .1, foot + .02, tone=W)


# --- all together ------------------------------------------------------------------------------------------------------------------------------------------------------
import yard
PARTS = dict(yard=yard.build, ground=ground, drum=drum, dome=dome_, attic=attic, towers=lambda: (tower(1), tower(-1)), back=back, wings=lambda: (wing(1), wing(-1)), pavilion=pavilion, gallery=gallery, garden=garden)
def build(parts=None):
    with at(0, 0, 0, LIFT):
        for k, f in PARTS.items():
            if not parts or k in parts: f()

def hull():
    """What cars bump into: plain blocks, nothing thinner than half a metre."""
    H = lambda q, z0, z1: m.hull_prism(q, z0 + LIFT, np.asarray(z1, float) + LIFT); B = lambda x0, x1, y0, y1, z0, z1: H([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1); F = FOOT
    H([*ellipse(X0, RY, RA + .3, RB + .3, [-74.5, -60, -45, -28.2, 28.2, 45, 60, 75, 90]), (X0 + 14., -11.), (X0 - 13., -11.)], F, LEDGE + .1); B(X0 - 5.9, X0 + 5.9, -26.2, -20., F, 13.4); H([(X0 + 3.6*sin(np.radians(w)), -26. - 2.8*cos(np.radians(w))) for w in (-90, -54, -18, 18, 54, 90)], F, 8.4)
    for y0, y1, f, g in ((-11.5, 14.9, right, 1), (-18.1, 14.3, left, -1)): H([(f(y0) + .34*g, y0 - .2), (f(y1) + .34*g, y1 + .3), (f(y1) - 3*g, y1 + .3), (f(y0) - 3*g, y0 - .2)][::g], 5.95, LEDGE + .1)
    H([(left(YB) - .5, 40.4), (right(38.6) - 1., 38.2), (right(38.6) + .4, 38.2), (right(YB) + .4, YB + .42), (6.2, YB + .42), (6.2, YB + 1.4), (-12., YB + 1.4), (-12., YB + .42), (left(YB) - .5, YB + .42)], -1.0, FLOOR + .19)
    B(X0 + 12., X0 + 17.1, -15.1, -8., F, LEDGE); B(-20.4, X0 - 10., -18.7, -8., F, LEDGE); H([(X0 + 15., -11.5), (right(-11.5), -11.5), (right(14.9), 14.9), (21.75, 14.9), (21.75, 9.3), (X0 + 15., 9.3)], F, LEDGE + .1); H([(23.6, -11.), (25., -13.9), (28.7, -13.9), (30.1, -11.)], F, 12.6)
    H([(left(-18.1), -18.1), (-19., -18.1), (-19., 9.3), (-19.5, 14.3), (left(14.3), 14.3)], F, LEDGE + .1); B(-20., 22., -12., 9.4, F, LEDGE); B(X0 - 16.95, X0 + 16.95, -10., .5, LEDGE - .5, 12.9)
    H(ellipse(X0, DY, DA, DB, np.arange(0, 360, 30)), LEDGE - .5, 13.4)
    for k, z0, z1 in ((.97, 12.9, 14.4), (.80, 14., 16.), (.58, 15.6, 17.8), (.38, 17.4, 18.8)): H(ellipse(X0, -12.62, 13.1*k, 8.15*k, np.arange(0, 360, 30)), z0, z1)
    o = lambda x, y, r: [(x + r*cos(pi/8 + i*pi/4), y + r*sin(pi/8 + i*pi/4)) for i in range(8)]; H(o(X0, -12.62, 2.2), 18., 21.8)
    for g in (-1, 1): x = X0 + g*TX; B(x - 2.3, x + 2.3, TY - 2.3, TY + 2.3, LEDGE - .5, 25.5); H(o(x, TY, 1.6), 25., 29.9); H(o(x, TY, .75), 29.4, 32.); H(o(x, TY, .42), 31.5, 34.6)
    for f, a, b, y in ((right, 21.75, 23.3, 14.8), (left, -19.5, -21.2, 14.2)):
        for y0, y1, xi, z in ((-11.4, -6., a, 14.6), (-6.5, 10.4, b, 12.4), (10.2, y, a, 14.6)): H([(xi, y0), (f(y0), y0), (f(y1), y1), (xi, y1)], LEDGE - .5, z)
    B(X0 + 16., 22.5, -10.7, .2, LEDGE - .5, 12.6); B(-20.2, X0 - 16., -10.7, .2, LEDGE - .5, 12.6); [B(x - .9, x + .9, -11.25, -9.45, 14., 17.1) for x in (22.75, right(-10.9) - .97)]
    H([(left(-36.4), -36.4), (-20.6, -36.4), (-20.6, -18.), (left(-18.), -18.)], F, 5.0); H([(left(-36.4) - .28, -36.7), (-20.2, -36.7), (-20.2, -18.), (left(-18.) - .28, -18.)], 4.4, 5.24); H(octagon(6.41), -3.4, -.35); H(octagon(5.75), -3.4, .1); H(octagon(4.0), -.4, 5.8); H(octagon(3.2), 5.2, 7.2); H(octagon(1.2), 6.8, 8.8)
    e, R = left(YB), right(YB); H([(e, 13.), (right(13.) - .3, 13.), (right(38.6) - .2, 38.6), (R, 38.6), (R, YB), (e, YB)], -8.8, FLOOR + .19); B(-11.55, 5.75, YB - 1., YB + .95, -8.8, FLOOR + .19)
    H([(right(15.) - .85, 15.), (right(15.) - .35, 15.), (right(38.6) - .2, 38.6), (right(38.6) - .7, 38.6)], 0., 1.5); B(R - .55, R, 38.6, YB, 0., 1.5); B(5.2, R, YB - .52, YB, 0., 1.5); B(-11.55, 5.75, YB + .43, YB + .95, 0., 1.5); B(e, -11., YB - .52, YB, 0., 1.5)
    B(-18.9, 21.1, 9., 16.2, 0., ROUND); B(-4.1, 6.3, 16., 20.3, 0., [ROUND, ROUND, FLOOR + .3, FLOOR + .3])
    e = left(33) + .6; B(e, -17., 25., 26.2, 0., 4.35); B(e, -17., 38.2, 39.4, 0., 4.35); B(e, e + 2.2, 26., 38.4, 0., 6.); B(e, -16.9, 26., 38.4, 0., 1.1); w = np.radians(np.linspace(0, 180, 9)); A = [(32.2 - 7.1*cos(a), 1.4 + 7.3*sin(a)) for a in w]
    yard.hull(H, B)
    for (y0, z0), (y1, z1) in zip(A[:-1], A[1:]): z = max(z0, z1); B(-27., -17., y0, y1, min(z0, z1) - .8 if min(z0, z1) > 2. else 1., [z0 + .05, z0 + .05, z1 + .05, z1 + .05])
