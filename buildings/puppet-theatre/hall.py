"""The Puppet Theatre in Baku, laid out from photographs (README.md, "How the sizes were found").
x to the right along the front, y to the back, z = 0 the paving before the front; the same middle and turn as the first model."""
import numpy as np
from math import sin, cos, asin, ceil, pi, tau, sqrt, atan2, hypot
import yard
import mason as m, carve as c, painted as p, baroque as b, ornament as o
from mason import window, boxes, box, flat, rib, tube, at, rect, arch, disc, lin
from carve import arc, plate, edge, balls
from painted import side, skin, deck, scales, gore, turned

dice = np.random.default_rng(1910)
Y, W = np.array([.665, .572, .382]), np.array([.765, .765, .720]); p.YELLOW, p.WHITE = Y, W; m.TRIM = W; m.MORTAR = W*.5
STONE = np.array([.530, .425, .268]); WOOD = np.array([.135, .040, .020]); ZINC = np.array([.300, .337, .338]); SLATE = np.array([.40, .41, .40]); LAMP = np.array([.42, .43, .44]); PIPE = W*.93; BRASS = np.array([.30, .20, .06]); BRONZE = np.array([.040, .036, .030])
PLINTH, HEAD, BEAM, FRIEZE, EDGE, LOW, RAIL = 1.75, 7.55, 7.88, 8.62, 9.32, 9.80, 10.62       # top of the stone foot, of the capitals, of the beam, of the frieze, of the cornice; foot and top of the balustrade
DEEP = -3.; OUT = .15                                                          # how far the pilasters stand out

# --- the plan: walls -------------------------------------------------------------------------------------------------------------------------------------
YF, YC, XL, XR = -18.55, -19.53, -13.76, 13.96                                 # front of the wings, of the middle part; left and right wall of the corner parts
XS, XSL, XD, XT = 13.86, -13.66, 14.06, 11.86                                  # right side, left side, the bay of the side door, the last part of the right side
YP, YE, YEL, YT = -13.84, 5.00, 2.70, 15.85                                    # where the corner parts end, where the sides step back (right, left), the back
def outline():
    """Names and corners of the wall pieces, against the clock."""
    L = [('wingL', XL, YF)]; q = lambda x0, s: [(x0 + s*.60*(1 - cos(w)), YF - .60*sin(w)) for w in np.linspace(0, pi/2, 9)]
    a = q(-3.33, 1); L += [('bend', *k) for k in a[:-1]] + [('step', *a[-1]), ('mid', -2.73, YC)]; z = q(8.60, -1)[::-1]; L += [('step', 8.00, YC)] + [('bend', *k) for k in z[:-1]] + [('wingR', *z[-1]), ('pavR', XR, YF), ('step', XR, YP), ('sideA', XS, YP), ('step', XS, -6.42), ('door', XD, -6.42), ('step', XD, -2.36), ('sideB', XS, -2.36), ('step', XS, YE), ('last', XT, YE), ('back', XT, YT), ('step', 7.75, YT), ('stage', 7.75, 18.40), ('step', -2.94, 18.40), ('backL', -2.94, 14.24), ('innerL', -7.50, 14.24), ('shoulder', -7.50, YEL), ('sideL', XSL, YEL), ('step', XSL, YP), ('pavL', XL, YP)]
    return [k[0] for k in L], np.array([k[1:] for k in L], float)

NAMES, P = outline(); N = len(P)
def piece(name): i = NAMES.index(name); return i, P[i], P[(i + 1) % N]
def local(name):
    """The axes of a named wall."""
    _, a, e = piece(name); return side(a, e)
def along(name, q):
    """A place on a wall given as x or y of the house -> metres from the start of the piece."""
    _, a, e = piece(name); k = 0 if abs(e[0] - a[0]) > abs(e[1] - a[1]) else 1; return abs(q - a[k])

# where the pilasters stand
FRONT = {'wingL': (-13.21, -8.18, -4.44), 'mid': (-2.09, .47, 4.75, 7.31), 'wingR': (9.72, 13.51)}
SIDES = {'pavR': (-18.11, -14.24), 'sideA': (-13.28, -11.02, -8.60), 'door': (-5.95, -2.81), 'sideB': (-.24, 2.17, 4.53), 'last': (7.42, 11.36, 15.34),
         'pavL': (-18.11, -14.24), 'sideL': (-13.28, -10.72, -8.16, -5.60, -3.04, -.48, 2.23), 'shoulder': (-13.19, -9.6), 'innerL': (3.4, 7.0, 10.4, 13.74), 'back': (11.39, 8.20), 'stage': (7.303, 2.40, -2.493), 'backL': (-3.5, -7.053)}
PIL = {**FRONT, **SIDES}
HOLES = {}
def hole(name, h): HOLES.setdefault(NAMES.index(name), []).append(h)


# --- windows ---------------------------------------------------------------------------------------------------------------------------------------------
col = lambda *C: tuple(x + 8*r for x in C for r in range(4))
CURTAIN, DARK, BLIND, HALF, ANY = col(4), col(0, 1), col(2), col(6), col(0, 1, 2, 4)      # columns of the atlas: curtains at both sides, dark rooms, thin curtains, a blind half way down
def sash(q, d, split=.55, kind=None, lower=2, frame=.075):
    """A red-brown window: one pane above the transom, two wings below. The room behind runs over the whole window."""
    a, z = np.min(q, 0), np.max(q, 0); w = WOOD*dice.uniform(.9, 1.15); u = (a[0] + z[0])/2; t = a[1] + (z[1] - a[1])*split; window(m.grow(q, .015), d, cols=(.5,)*(lower == 2 and not split), bars=(split,)*(split > 0), frame=frame, sash=.10, wood=w, kind=ANY if kind is None else kind)
    if split: box(a[0], z[0], d - .05, d + .025, t - .055, t + .055, mat='HeroWood', tone=w)
    if split and lower == 2: box(u - .055, u + .055, d - .05, d + .015, a[1] + .02, t, mat='HeroWood', tone=w)

def rich(name, q, wide, w, blind=False):
    """The tall window with an oval, a lion and two ox skulls over it. wide: over all; w: the opening."""
    with local(name):
        u = along(name, q); e = (wide - 2.5)/2; h = w/2; top, foot = 5.42, 1.88; hl = rect(u, w, foot, top); s = lambda *L: [(u + x, z) for x, z in L] + [(u - x, z) for x, z in L[::-1]]
        lay0 = s((1.25 + e, PLINTH), (1.25 + e, 5.98), (1.12 + e, 5.98), (1.12 + e, 7.30)); lay1 = s((1.02 + e, PLINTH), (1.02 + e, 5.80), (.96 + e, 5.80), (.96 + e, 6.36))
        plate(lay0, [hl], -.34, .045, .010, tone=W); plate(lay1, [m.grow(hl, .001)], -.02, .095, .010, tone=W); hole(name, m.grow(hl, .05))
        if blind: flat(m.grow(hl, .04), -.20, tone=Y)
        else: sash(hl, -.20, kind=HALF)
        for g in (-1, 1):
            box(*sorted((u + g*(h + .30 + e*.6), u + g*(1.27 + e))), 0, .125, PLINTH - .006, 2.06, tone=W); rib([(u + g*(h + .26), 2.0), (u + g*(h + .26), 5.62), (u + g*(.80 + e*.8), 5.62), (u + g*(.80 + e*.8), 6.24), (u + g*.70, 6.24)], .035, .094, .022, tone=W)
            for i in range(26): b.put(o.link(), u + g*(1.135 + e), .040, 2.46 + .1312*i, tone=W, dirt=.5)
            b.put(o.link(), u + g*(1.09 + e), .055, 5.86, 1.1, tone=W, dirt=.5)
            b.put(o.skull(), u + g*(.565 + e*.45), .085, 6.27, 1., tone=W, dirt=.45, mirror=g < 0); b.put(o.sprig(), u + g*.03, .085, 6.80, (1.12, 1.2, 1.05), tone=W, dirt=.5, mirror=g < 0)
        edge(hl, [(0, .08), (.0, .115), (.05, .125), (.075, .115), (.075, .08)], 0, tone=W); box(u - h - .02, u + h + .02, -.30, .10, foot - .07, foot + .012, tone=W)
        [box(*sorted((u + g*.32, u + g*(.98 + e))), 0, .155, 6.36, 6.545, tone=W) for g in (-1, 1)]; boxes([(u + x, .075, 6.605) for x in np.arange(-.92 - e, .93 + e, .092) if abs(x) > .56], (.045, .09, .11), tone=W, bevel=.004); [box(*sorted((u + g*.54, u + g*(1.0 + e))), 0, .085, 6.54, 6.67, tone=W*.96) for g in (-1, 1)]
        line = [(u + 1.17 + e, 6.68), *[(u + .56*cos(w), 6.488 + .56*sin(w)) for w in np.radians([20, 35, *range(41, 144, 6), 145, 160])], (u - 1.17 - e, 6.68)]
        edge(line, [(-.03, -.04), (-.03, .09), (0, .11), (.03, .13), (.05, .20), (.06, .235), (.13, .245), (.15, .27), (.19, .32), (.225, .33), (.24, .31), (.24, -.04)], 0, tone=W, shut=False, soft=.9, ends=True)
        flat([(u - .56, 6.55), (u + .56, 6.55), *map(tuple, arc((u, 6.488), .575, 12, 168, 20))], .060, tone=W*.97)
        oval(u, 6.43, .245, .285, .095, beads=48); b.put(b.lion(True, 2600), u, .08, 6.92, (.80, .92, .80), tone=W, dirt=.55); b.put(o.festoon(), u, .085, 6.25, (1. + e*.35, 1, .92), tone=W, dirt=.5)

def oval(u, z, a, k, d, beads=0, ring=.095):
    """A rough yellow oval in a white ring."""
    q = arc((u, z), a, 0, 360, 48, rz=k)[:-1]; m.flat([tuple(x) for x in q], d + .05, tone=Y*.93); edge(q, [(-.006, .03), (0, .075), (.045, .075), (.055, .06), (ring, .065), (ring + .012, .045), (ring + .012, -.02)], d, tone=W)
    if beads: w = tau*np.arange(beads)/beads; balls(np.stack([u + (a + .022)*np.cos(w), np.full(beads, d + .082), z + (k + .022)*np.sin(w)], 1), .0185, 6, tone=W)

def narrow(q):
    """The two narrow windows beside the door, with the great shields over them."""
    with local('mid'):
        u = along('mid', q); hl = rect(u, .81, 1.88, 5.42); plate([(u - .70, PLINTH), (u + .70, PLINTH), (u + .70, 5.62), (u - .70, 5.62)], [hl], -.34, .06, .010, tone=W); hole('mid', m.grow(hl, .05)); sash(hl, -.20, kind=CURTAIN)
        edge(hl, [(0, .05), (.0, .085), (.05, .095), (.10, .085), (.14, .11), (.20, .11), (.20, .05)], 0, tone=W); box(u - .74, u + .74, 0, .105, PLINTH, 2.05, tone=W); box(u - .42, u + .42, -.3, .12, 1.80, 1.892, tone=W); box(u - .76, u + .76, 0, .13, 5.60, 5.68, tone=W)
        plate(rect(u, 1.40, 5.66, 7.38), [], -.02, .045, .010, tone=W); [box(*sorted((u + g*.36, u + g*.74)), 0, .09, 6.32, 6.54, tone=W) for g in (-1, 1)]; m.flat([tuple(x) for x in arc((u, 6.45), .235, 0, 360, 32, rz=.29)[:-1]], .052, tone=Y*.93); b.put(o.shield(), u, .024, 6.47, tone=W, dirt=.55)

def portal():
    """The door in its round arch, the great wreath with the letters over it."""
    with local('mid'):
        u = along('mid', 2.61); w, foot, top = 1.47, .74, 4.06; spring = 5.36; hl = rect(u, w, foot, top)
        inner = [(u - 1.48, foot - .02), (u + 1.48, foot - .02), (u + 1.48, spring), *[tuple(x) for x in arc((u, spring), 1.48, 0, 180, 36)][1:-1], (u - 1.48, spring)]
        plate(inner, [hl], -.40, .05, .010, tone=W); hole('mid', m.grow(hl, .05)); arch_ = lambda r: [(u + r, foot), (u + r, spring), *[tuple(x) for x in arc((u, spring), r, 0, 180, 40)][1:-1], (u - r, spring), (u - r, foot)]
        edge(arch_(1.30), [(-.03, .04), (-.02, .075), (0, .085), (.03, .13), (.10, .135), (.12, .11), (.17, .10), (.19, .07), (.19, -.03)], 0, tone=W, shut=False, soft=.9); edge(arch_(1.60), [(0, -.03), (0, .055), (.02, .07), (.09, .07), (.11, .055), (.11, -.03)], 0, tone=W, shut=False, soft=.9)
        edge([(u + w/2, foot), (u + w/2, top), (u - w/2, top), (u - w/2, foot)], [(0, .04), (0, .085), (.04, .10), (.10, .10), (.13, .13), (.19, .13), (.19, .04)], 0, tone=W, shut=False); box(u - 1.05, u + 1.05, 0, .19, 4.25, 4.33, tone=W); box(u - .98, u + .98, 0, .14, 4.18, 4.26, tone=W)
        door(u, w, foot, top, -.30, -.2); oval(u, 5.50, .505, .645, .03, 72, .06); b.put(o.wreath(), u, .040, 5.50, tone=W, dirt=.55); b.put(o.mask(), u, .02, 7.24, (1, 1, .92), tone=W, dirt=.5)
        for l, s, k in ((((-.25, .17), (-.17, .23), (-.12, .19), (-.10, .02), (-.17, -.10), (-.26, -.12), (-.28, -.07)), 1, 0), (((.09, .27), (.05, .20), (-.03, .09), (-.10, .05)), 1, 1), (((-.09, .06), (-.03, .03), (.01, -.08), (.07, -.10)), 1, 2), (((.0, -.03), (.06, .03), (.14, .02), (.26, .06)), 1, 3), (((.17, .03), (.13, -.12), (.08, -.24), (.01, -.27), (-.02, -.22)), 1, 4)): rib(c.join([(u + x*.95, 5.52 + z*.95) for x, z in l]), .042, .082 + .004*k, .018, 'HeroPaint', LAMP*1.5)
        for g in (-1, 1): plaque(u + g*2.14, 3.12, .52, .72)

def plaque(u, z, w, h):
    """A brass plate; its lines are only scratches, no words."""
    box(u - w/2, u + w/2, OUT - .02, OUT + .035, z - h/2, z + h/2, mat='HeroPaint', tone=BRONZE); g = np.random.default_rng(int(z*100))
    for i in range(8): l = w*g.uniform(.25, .42); boxes([(u, OUT + .036, z + h*(.36 - .1*i))], (2*l, .004, .022), 'HeroPaint', BRONZE*3.2, bevel=0)

def door(u, w, z0, z1, d, glass=0):
    """Two wings with panels, small panes on top."""
    t = WOOD*1.05; window(rect(u, w + .04, z0 - .02, z1 + .02), d - .02, cols=(.5,), bars=(), frame=.10, sash=.12, wood=t, kind=DARK)
    for g in (-1, 1):
        a = u + g*w/4; e = w/2 - .13; n = 5; H = (z1 - z0 - .24)/n
        for i in range(n):
            z = z0 + .12 + H*i; q = rect(a, e - .10, z + .07, z + H - .07)
            if i == n - 1 or glass and i: box(a - e/2, a - e/2 + .10, d - .06, d + .045, z, z + H, mat='HeroWood', tone=t); box(a + e/2 - .10, a + e/2, d - .06, d + .045, z, z + H, mat='HeroWood', tone=t); box(a - e/2, a + e/2, d - .06, d + .044, z + H - .09, z + H, mat='HeroWood', tone=t); box(a - e/2, a + e/2, d - .06, d + .044, z, z + .09, mat='HeroWood', tone=t)
            else: box(a - e/2, a + e/2, d - .06, d + .030, z, z + H + .004, mat='HeroWood', tone=t); edge(q, [(-.05, .02), (-.035, .05), (0, .055), (.0, .02)], d, 'HeroWood', t*1.1); box(a - e/2 + .13, a + e/2 - .13, d, d + .045, z + .16, z + H - .16, mat='HeroWood', tone=t*1.05)
        x = u + g*.10; tube([(x, d + .03, z0 + .95), (x, d + .12, z0 + .98), (x, d + .12, z0 + 1.45), (x, d + .03, z0 + 1.48)], .016, 8, tone=BRASS*1.6)

def lamp(u, z, w=.62, d=.23):
    """A flat lamp on two feet that lights the wall."""
    box(u - w/2, u + w/2, d - .045, d + .045, z + .035, z + .115, mat='HeroPaint', tone=LAMP); boxes([(u + g*w*.3, d - .10, z + .05) for g in (-1, 1)], (.03, .20, .025), 'HeroPaint', LAMP*.6, bevel=0)


# --- pilasters, brackets, cornice ----------------------------------------------------------------------------------------------------------------------------
W_ = .70
def pilaster(u, beam=False, w=W_, extra=0.):
    """A flat pillar with its foot, head, the bracket in the frieze above. beam: a short piece of beam of its own, where windows stand between."""
    h = w/2; q = [(-h, -.10), (h, -.10), (h, OUT), (-h, OUT)]; z = PLINTH - .01; R = [(.165, z), (.165, z + .11), (.150, z + .13), (.120, z + .17), (.085, z + .24), (.050, z + .28), (.045, z + .30), (.070, z + .32), (.078, z + .355), (.066, z + .39), (.030, z + .40), (.020, z + .44), (0, z + .455), (0, HEAD - .12)]
    with at(u, 0): column_skin(q, R, drips=[(HEAD - .5, .10, .7)])
    b.put(o.ionic(), u, OUT - .045, HEAD - .47, tone=W, dirt=.5)
    if beam: body3(u, h + .02, OUT, [(0, HEAD - .02), (0, HEAD + .10), (.015, HEAD + .11), (.015, HEAD + .19), (.05, HEAD + .22), (.09, HEAD + .27), (.09, HEAD + .33), (-.10, HEAD + .34)])
    body3(u, .27, .13, [(0, FRIEZE - .22), (.0, FRIEZE - .02), (.02, FRIEZE), (.03, FRIEZE + .06), (.10, FRIEZE + .11), (.10, FRIEZE + .19)]); body3(u, .21, .055, [(0, FRIEZE - .27), (0, FRIEZE - .2)])
    b.put(o.twins(), u, .03, FRIEZE - .20, tone=W, dirt=.5); body3(u, .22, .56, [(0, FRIEZE + .16), (0, FRIEZE + .33), (.02, FRIEZE + .35), (.03, FRIEZE + .42)]); body3(u, .14, .35, [(0, FRIEZE + .10), (0, FRIEZE + .17)])

def column_skin(q, R, drips=()):
    """A closed upright body in the axes of a wall. q: (u, d) with the clock seen from above in local axes; the profile R as in painted.skin."""
    o_, uu, dd = m.here[-1]; Q = [np.asarray(o_)[:2] + np.asarray(uu)[:2]*a + np.asarray(dd)[:2]*e for a, e in q]; Q = np.array(Q)
    if m.area(Q) < 0: Q = Q[::-1]
    with rest(): skin(Q, [(a, z, W) for a, z in R], None, True, drips=drips, high=1.6); deck(Q if R[-1][0] == 0 else p.cut(Q, R[-1][0]), R[-1][1], W); deck(p.cut(Q, R[0][0]), R[0][1], W, up=False)

def body3(u, h, out, R): column_skin([(u - h, -.10), (u + h, -.10), (u + h, out), (u - h, out)], R)

class rest:
    """Back to the axes of the house for a moment."""
    def __enter__(s): m.here.append(m.here[0])
    def __exit__(s, *a): m.here.pop()

def modillions(l, spots, z=FRIEZE):
    """Slanting blocks under the cornice between the brackets."""
    S = sorted(spots); E = [-.02] + S + [l + .02]
    for i, (a, e) in enumerate(zip(E[:-1], E[1:])):
        a, e = a + (.24 if i else .02), e - (.24 if i < len(E) - 2 else .02); n = int(round((e - a)/.53)); 
        if n < 1: continue
        for k in range(n):
            u = a + (e - a)*(k + .5)/n; q = [(u - .105, .12), (u + .105, .12), (u + .105, .44), (u - .105, .44)]; V = np.array([(x, d, zz) for zz, D in ((z + .42, .44), ) for x, d in q] + [(u - .085, .12, z + .20), (u + .085, .12, z + .20), (u + .085, .41, z + .285), (u - .085, .41, z + .285)]); block(V)
            box(u - .12, u + .12, .10, .465, z + .385, z + .442, tone=W, bevel=.004)

def block(V):
    """Six faces from four corners on top and four below."""
    F = [(4, 5, 6, 7), (4, 7, 3, 0), (5, 1, 2, 6), (7, 6, 2, 3)]; mid = V.mean(0)
    for f in F:
        q = V[list(f)]; n = np.cross(q[1] - q[0], q[2] - q[0]); n /= np.linalg.norm(n); n = n if n@(q.mean(0) - mid) > 0 else -n; m.put('HeroStone', q, np.tile(n, (4, 1)), [[0, 1, 2], [0, 2, 3]], q[:, [0, 2]]/m.TILE, W*.98)

WALL = [(0, DEEP, Y), (0, FRIEZE, Y), (.03, FRIEZE, W), (.03, FRIEZE + .04, W), (.06, FRIEZE + .08, W), (.09, FRIEZE + .10, W), (.09, FRIEZE + .20, W), (.12, FRIEZE + .21, W), (.12, FRIEZE + .42, W)]
LEDGE = [(.12, FRIEZE + .42, W*.93), (.60, FRIEZE + .442, W), (.60, FRIEZE + .52, W), (.62, FRIEZE + .54, W), (.62, FRIEZE + .57, W), (.68, FRIEZE + .60, W), (.74, FRIEZE + .65, W), (.76, FRIEZE + .67, W), (.76, EDGE - .015, W*.62), (.10, EDGE + .02, W*.62), (.10, LOW, Y)]
RAIN = [(HEAD - .02, .12, .9), (FRIEZE + .5, .20, .25), (EDGE + .48, .16, .4), (3.2, .10, 1.4), (EDGE + .01, .42, .30)]
def around(d):
    """The outline moved out by d. Where the front bends, a wide ledge cuts into the ledge of the wall beside it: the arc is cut short there."""
    t = np.roll(P, -1, 0) - P; t /= np.linalg.norm(t, axis=1)[:, None]; e = np.stack([t[:, 1], -t[:, 0]], 1); v = np.roll(e, 1, 0) + e; Q = P + v/np.maximum((v*e).sum(1), .3)[:, None]*d; w0 = asin(d/(.60 + d)); w = np.linspace(w0, pi/2 - w0, 9)
    i = NAMES.index('bend'); j = NAMES.index('wingR'); Q[i:i + 9] = np.stack([-2.73 - (.60 + d)*np.cos(w), YF - (.60 + d)*np.sin(w)], 1); Q[j - 8:j + 1] = np.stack([8.00 + (.60 + d)*np.cos(w), YF - (.60 + d)*np.sin(w)], 1)[::-1]; return Q

def ledge():
    """The cornice, row by row."""
    R = [around(d) for d, _, _ in LEDGE]; run = 0.
    for i in range(N):
        j = (i + 1) % N; l = float(np.hypot(*(R[0][j] - R[0][i]))); n = max(1, ceil(l/.6)); t = np.linspace(0, 1, n + 1)[:, None]
        for (A, B, (_, z0, tone), (_, z1, _)) in zip(R[:-1], R[1:], LEDGE[:-1], LEDGE[1:]):
            q = np.concatenate([A[i]*(1 - t) + A[j]*t, B[i]*(1 - t) + B[j]*t]); z = np.repeat([z0, z1], n + 1); V = np.stack([q[:, 0], -q[:, 1], z], 1); g = np.cross(V[n] - V[0], V[n + 1] - V[0]) + np.cross(V[2*n + 1] - V[n], V[n + 1] - V[n]); g /= -np.linalg.norm(g); u = run + np.tile(t[:, 0]*l, 2)
            m.put('HeroStone', V, np.tile(g, (len(V), 1)), m.grid_faces(n + 1, 2), np.stack([u, z if abs(g[2]) < .7 else (q*np.array([-(R[0][j] - R[0][i])[1], (R[0][j] - R[0][i])[0]])/max(l, 1e-6)).sum(1)], 1)/m.TILE, m.soiled(tone, m.drip(u, z, [(-1e9, 1e9, *d) for d in RAIN], i)))
        run += l

def walls():
    skin(P, WALL, HOLES, True, drips=RAIN, step=.6, high=.7); ledge()
    for i, k in enumerate(NAMES):
        a, e = P[i], P[(i + 1) % N]; l = float(np.hypot(*(e - a)))
        with side(a, e):
            us = [along(k, q) for q in PIL.get(k, ())]
            for u in us: pilaster(u, beam=k not in ('wingL', 'mid', 'wingR', 'pavR', 'pavL'))
            if k not in ('bend', 'step') : modillions(l, us)
            for u in us:
                if k in ('wingL', 'mid', 'wingR', 'pavR', 'sideA', 'door', 'sideB', 'last', 'pavL', 'sideL'): lamp(u, 2.24, .60, .30)
    # the beam over the heads, a body of its own that follows the bends of the front
    B = [(0, HEAD - .015, W), (0, HEAD + .09, W), (.02, HEAD + .10, W), (.02, HEAD + .19, W), (.04, HEAD + .20, W), (.04, HEAD + .24, W), (.08, HEAD + .27, W), (.10, HEAD + .30, W), (.10, HEAD + .32, W*.6), (0, BEAM, W*.7)]
    i0, i1 = NAMES.index('wingL'), NAMES.index('pavR'); Q = P[i0:i1 + 1].copy(); Q[0, 0] = -13.56; Q[-1, 0] = 13.86; band(Q, OUT + .01, B)
    band([(XR, YF + .09), (XR, -13.90)], OUT + .01, B); band([(XL, -13.90), (XL, YF + .09)], OUT + .01, B)
    for x, s in ((XR, 1), (XL, -1)): R = [(x - s*.4, YF), (x, YF), (x, YF + .4)]; band(R if s > 0 else R[::-1], .035, [(a*.9, z + .004, t) for a, z, t in B])

def band(path, off, rows, thick=.25):
    """A closed band before a wall along a line, `off` before it."""
    A = np.array(path, float); t = np.diff(A, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; e = np.stack([t[:, 1], -t[:, 0]], 1); a, z = np.concatenate([e[:1], e]), np.concatenate([e, e[-1:]]); v = a + z; M = v/np.maximum((v*z).sum(1), .3)[:, None]
    Q = np.concatenate([A + M*off, (A - M*thick)[::-1]]); skin(Q, rows, None, True, high=1.); deck(Q, rows[0][1], W*.95, up=False); deck(Q, rows[-1][1], W*.7)


# --- the stone foot --------------------------------------------------------------------------------------------------------------------------------------------
DOORS = {'mid': (2.61, .75, .72), 'door': (-4.48, .87, .80), 'stage': (4.85, .90, .33)}       # where a door cuts the stone foot: middle, half width, sill
def plinth():
    """The foot: a core, slabs before it, a thin edge on top. Blocks under the pilasters."""
    S = STONE; g = .055; Q = P; H = {}
    for k, (q, h, z) in DOORS.items(): u = along(k, q); H[NAMES.index(k)] = [[(u - h, z), (u + h, z), (u + h, 3.), (u - h, 3.)]]
    cel = [along('last', y) for y in (12.40, 14.45)]; q = NAMES.index('last'); 
    R = [(g, DEEP, S), (g, PLINTH - .10, S), (g + .025, PLINTH - .09, S*1.02), (g + .025, PLINTH - .02, S*1.02), (0, PLINTH + .005, S*1.02)]
    H[q] = [rect(u, .92, .55, 1.28) for u in cel]
    skin(P, R, H, True, mat='HeroStep', step=1.1, high=.9)
    for u in cel:
        with local('last'): flat(rect(u, 1., .50, 1.32), -.25, 'HeroStep', S*.16); edge(rect(u, .92, .55, 1.28), [(0, -.26), (0, g + .001), (.01, g + .001)], 0, 'HeroStep', S*.8)
    for k, Z in PIL.items():
        with local(k):
            i, a, e = piece(k); l = float(np.hypot(*(e - a)))
            for q in Z:
                u = along(k, q); u0, u1 = u - .56, u + .56; big = .42
                if k in ('wingL', 'pavR') and u < 1.2: u0 = -.0 if k == 'wingL' else 0.
                if k in ('wingR', 'pavL') and u > l - 1.2: u1 = l
                corner = {'wingL': (u0 <= 0, False), 'wingR': (False, u1 >= l), 'pavR': (u0 <= 0, False), 'pavL': (False, u1 >= l)}.get(k, (False, False))
                u0 -= big*corner[0]*(k in ('wingL',)); u1 += big*corner[1]*(k in ('wingR',))
                stoneblock(u0, u1, big, k)

def stoneblock(u0, u1, d, name):
    """Three courses of slabs round a block under a pilaster."""
    if name in FRONT: u0, u1 = u0 + .005, u1 - .005
    S = STONE; zs = [-.62, -.12, .36, .84, 1.30, PLINTH - .09]; g = .0016*(NAMES.index(name) % 5); box(u0 + .012, u1 - .012, -.07, d - .012, DEEP, PLINTH - .05, mat='HeroStep', tone=S*.6, bevel=0); box(u0 - .02, u1 + .02, -.05, d + .022, PLINTH - .088 - g, PLINTH + .004 + g, mat='HeroStep', tone=S*1.02, bevel=.006)
    for i, (a, e) in enumerate(zip(zs[:-1], zs[1:])):
        cut = u0 + (u1 - u0)*(.36 if i % 2 else .62) if (u1 - u0) > 1.2 else None; E = [u0, cut, u1] if cut else [u0, u1]
        for x, y in zip(E[:-1], E[1:]): box(x + .0015, y - .0015, -.05, d + dice.uniform(-.0015, .0015), a + .0015, e - .0015, mat='HeroStep', tone=S*dice.uniform(.965, 1.03)*np.array([1, dice.uniform(.99, 1.01), dice.uniform(.97, 1.02)]), bevel=.0015)

def slabs():
    """The slabs between the blocks."""
    zs = [-.62, -.12, .36, .84, 1.30, PLINTH - .105]
    for i, k in enumerate(NAMES):
        a, e = P[i], P[(i + 1) % N]; l = float(np.hypot(*(e - a)))
        if k in ('bend',) or l < .7: continue
        us = sorted(along(k, q) for q in PIL.get(k, ())); E = [.0] + [x for u in us for x in (u - .54, u + .54)] + [l]
        with side(a, e):
            for x0, x1 in zip(E[::2], E[1::2]):
                if x1 - x0 < .25: continue
                for r, (z0, z1) in enumerate(zip(zs[:-1], zs[1:])):
                    n = max(1, round((x1 - x0)/1.0)); X = np.linspace(x0, x1, n + 1); X[1:-1] += (.18 if r % 2 else -.18) + dice.uniform(-.08, .08, n - 1)
                    for s0, s1 in zip(X[:-1], X[1:]):
                        if k in DOORS and z1 > DOORS[k][2] and s1 > along(k, DOORS[k][0]) - DOORS[k][1] and s0 < along(k, DOORS[k][0]) + DOORS[k][1] or k == 'last' and z1 > .5 and any(s1 > along('last', y) - .47 and s0 < along('last', y) + .47 for y in (12.40, 14.45)): continue
                        box(s0 + .0015, s1 - .0015, -.02, .075 + dice.uniform(-.0015, .0015), z0 + .0015, z1 - .0015, mat='HeroStep', tone=STONE*dice.uniform(.965, 1.03)*np.array([1, dice.uniform(.99, 1.01), dice.uniform(.97, 1.02)]), bevel=.0015)


# --- openings of the sides -----------------------------------------------------------------------------------------------------------------------------------------
def tall(name, q, w=1.02, kind=None):
    with local(name):
        u = along(name, q); h = rect(u, w, 1.88, 4.90); edge(h, [(0, -.32), (0, .012), (.03, .012), (.03, -.05)], 0, tone=W); hole(name, m.grow(h, .016)); sash(h, -.24, .60, kind or CURTAIN); box(u - w/2 - .05, u + w/2 + .05, -.3, .03, 1.76, 1.892, tone=W); box(u - w/2 - .03, u + w/2 + .03, -.05, .045, 4.93, 5.07, tone=W*.98)
def small(name, q, w=1.10, z0=7.20, z1=8.52, split=0, lower=2):
    with local(name):
        u = along(name, q); h = rect(u, w, z0, z1); edge(h, [(0, -.20), (0, .008), (.02, .008), (.02, -.05)], 0, tone=Y); hole(name, m.grow(h, .01)); sash(h, -.10, split, None, lower, .085)

def openings():
    rich('wingL', -10.72, 3.04, 1.17); rich('wingL', -6.28, 2.5, 1.21); rich('wingR', 11.60, 2.58, 1.28); rich('pavR', -16.17, 2.5, 1.32, True); rich('pavL', -16.17, 2.5, 1.32, True); narrow(-.81); narrow(6.03); portal()
    for q in (-12.13, -9.81, -7.50): tall('sideA', q, 1.05)
    for q in (-1.53, .97, 3.36): tall('sideB', q, .94)
    for q in (-12.12, -9.78, -7.50): small('sideA', q)
    for q in (-1.50, .97, 3.32): small('sideB', q)
    for q in (-5.03, -3.75): small('door', q, .74, lower=1)
    with local('door'):
        u = along('door', -4.40 - .08); h = rect(u, 1.70, .84, 4.93); edge(h, [(0, -.40), (0, .012), (.12, .012), (.12, .05), (.14, .05), (.14, -.05)], 0, tone=W); hole('door', m.grow(h, .06)); door(u, 1.70, .84, 4.93, -.28); turned(u, .12, [(.02, 5.30), (.055, 5.33), (.055, 5.43), (.02, 5.46)], 8, False, 'HeroPaint', LAMP)
    for q in (8.30, 10.24, 12.22, 14.14): small('last', q, .92, lower=1)
    for q in (10.25, 12.20, 14.16): small('last', q, .78, 3.14, 4.82, .68, 1)
    # the left side and the back: no photograph shows them (README)
    for a, e in zip(SIDES['sideL'][:-1], SIDES['sideL'][1:]): tall('sideL', (a + e)/2, 1.02); small('sideL', (a + e)/2)
    small('shoulder', -11.4, 1.10); tall('shoulder', -11.4, 1.0)
    for a, e in zip(SIDES['innerL'][:-1], SIDES['innerL'][1:]): small('innerL', (a + e)/2, .92, lower=1); small('innerL', (a + e)/2, .78, 3.14, 4.82, .68, 1)
    small('back', 9.80, .92, lower=1); small('back', 9.80, .78, 3.14, 4.82, .68, 1); small('backL', -5.3, .92, lower=1); small('backL', -5.3, .78, 3.14, 4.82, .68, 1); small('stage', 4.85, .92, lower=1); small('stage', -.05, .92, lower=1)
    for y in (12.40, 14.45): hole('last', rect(along('last', y), .96, .50, 1.33))
    with local('stage'): u = along('stage', 4.85); box(u - 1.3, u + 1.3, -.05, 1.3, DEEP, .33, mat='HeroStep', tone=STONE); box(u - 1.3, u + 1.3, 1.25, 1.65, DEEP, .16, mat='HeroStep', tone=STONE); h = rect(u, 1.6, .35, 2.9); edge(h, [(0, -.3), (0, .012), (.10, .012), (.10, -.05)], 0, tone=W); hole('stage', m.grow(h, .05)); door(u, 1.6, .35, 2.9, -.22)


# --- the balustrade ---------------------------------------------------------------------------------------------------------------------------------------------------
TH = .30; IN = -.05
def parapet():
    """Low wall, posts with cushions, balusters between them; solid where the front bends."""
    Q = p.cut(P, .10)
    i0 = NAMES.index('bend'); solid = [k in ('bend', 'step') for k in NAMES]
    for i, k in enumerate(NAMES):
        a, e = P[i], P[(i + 1) % N]; l = float(np.hypot(*(e - a)))
        with side(a, e):
            if k in ('bend',) : continue
            if k == 'step' and l > 1.: box(.012, l - .012, -.195, .095, LOW - .03, RAIL - .012, tone=Y)          # a plain low wall where the house steps back
            us = [along(k, q) for q in PIL.get(k, ())]
            if k in ('wingL', 'mid', 'wingR', 'pavR', 'sideA', 'door', 'sideB', 'last', 'back', 'stage', 'backL', 'innerL', 'shoulder', 'sideL', 'pavL'): run(k, l, us)
    # the bends as one solid wall each
    for n0 in (NAMES.index('bend'), len(NAMES) - 1 - NAMES[::-1].index('bend')):
        idx = list(range(n0, n0 + 10)) if n0 == NAMES.index('bend') else list(range(n0 - 8, n0 + 2)); A = P[idx]; 
        band2(A)

def band2(A):
    t = np.diff(A, axis=0); L = np.linalg.norm(t, axis=1); A = A[np.r_[True, L > 1e-6]]; t = np.diff(A, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; A = np.concatenate([[A[0] - t[0]*0], A[1:-1], [A[-1]]]); e = np.stack([t[:, 1], -t[:, 0]], 1); a, z = np.concatenate([e[:1], e]), np.concatenate([e, e[-1:]]); v = a + z; M = v/np.maximum((v*z).sum(1), .5)[:, None]
    Q = np.concatenate([A + M*.10, (A - M*.20)[::-1]]); skin(Q, [(-.004, LOW - .01, Y), (-.004, LOW + .002, Y), (0, LOW + .004, Y), (0, RAIL - .06, Y), (.02, RAIL - .05, Y), (.02, RAIL - .009, Y*.8), (0, RAIL - .003, Y*.8)], None, True, high=1.); deck(Q, RAIL - .003, Y*.75)

def run(k, l, us):
    """The balustrade over one wall. d: its face is .10 before the wall."""
    f, r = .10, -.20; w = .37; RAIL = globals()['RAIL'] + .002*(NAMES.index(k) % 4); full = lambda x0, x1, z0, z1, t=Y, a=0., bev=.008: box(x0, x1, r - a, f + a, z0, z1, tone=t, bevel=bev)
    x0, x1 = (-.10 if k in CONVEX0 else 0.), (l + .10 if k in CONVEX1 else l); x0, x1 = x0 + .006, x1 - .006
    if k == 'mid': x0, x1 = .006, l - .006
    box(x0 + .004, x1 - .004, r - .004, f + .004, LOW - .02 - .002*(NAMES.index(k) % 4), LOW + .03 + .0017*(NAMES.index(k) % 5), tone=Y, bevel=.008); E = sorted(us)
    ends = [x0] + [q for u in E for q in (u - w, u + w)] + [x1]
    for u in E: full(u - w, u + w, LOW, RAIL + .10); box(u - .33, u + .33, r + .02, f + .015, RAIL + .09, RAIL + .16, tone=W); b.put(o.cushion(), u, (f + r)/2, RAIL + .15, (1., .82, 1.), tone=W, dirt=.45); b.put(o.drop(), u, f - .005, RAIL - .04, tone=W, dirt=.5)
    for x, y in zip(ends[::2], ends[1::2]):
        if y - x < .06: continue
        if y - x < .55: full(x + .002, y - .002, LOW, RAIL - .001); continue
        n = 2 if y - x > 2.35 else 1; pier = .36; s = (y - x - pier*(n - 1))/n
        full(x + .003, y - .003, RAIL - .13, RAIL - .02, Y, -.004); full(x, y, RAIL - .03, RAIL, Y*.9, .015)
        for j in range(n):
            q0 = x + j*(s + pier); q1 = q0 + s
            if j: full(q0 - pier, q0, LOW, RAIL - .1, a=-.008)
            panel(q0, q1, f, r)
            if k in LIT and q1 - q0 > .8: lamp((q0 + q1)/2, EDGE + .10, min(1.1, q1 - q0 - .3), .34)

LIT = ('wingL', 'mid', 'wingR', 'pavR', 'sideA', 'door', 'sideB', 'last')
CONVEX0 = ('wingL', 'pavR', 'last', 'back', 'stage', 'backL', 'shoulder', 'sideL', 'pavL'); CONVEX1 = ('wingR', 'pavR', 'last', 'back', 'stage', 'backL', 'innerL', 'sideL', 'pavL', 'shoulder')
def panel(x, y, f, r):
    """A white frame with turned balusters."""
    a, z = LOW + .02, RAIL - .12; g = .16; q = rect((x + y)/2, y - x - 2*g, a + .10, z - .07)
    box(x, y, r + .01, f - .01, a, a + .10, tone=W); box(x, y, r + .01, f - .01, z - .07, z, tone=W); box(x + .002, x + g, r + .014, f - .014, a + .05, z - .02, tone=W); box(y - g, y - .002, r + .014, f - .014, a + .05, z - .02, tone=W); w = y - x - 2*g; n = max(2, round(w/.185))
    p.balusters(x + g + (np.arange(n) + .5)*w/n, (f + r)/2, a + .095, z - .065, 10, .92, W); edge(rect((x + y)/2, y - x - .03, a + .015, z - .012), [(-.05, 0), (-.04, .012), (-.02, .018), (0, .012), (0, 0)], f - .01, tone=W)


# --- roofs --------------------------------------------------------------------------------------------------------------------------------------------------------------
def facet(q, size=(.42, .36), tone=SLATE):
    """One plane roof side: q four corners (x, y, z): eaves left, eaves right, top right, top left, seen from outside."""
    A, B, C, D = [np.array([x, -y, z], float) for x, y, z in q]; n = np.cross(B - A, (C + D)/2 - A); n /= np.linalg.norm(n); n = n if n[2] > 0 else -n
    def S(u, v): u, v = np.asarray(u, float)[:, None], np.asarray(v, float)[:, None]; X = (A + (B - A)*u)*(1 - v) + (D + (C - D)*u)*v; return X, np.tile(n, (len(X), 1))
    scales(S, size, tone, even=.07, blunt=.03)

def roofs():
    deck(p.cut(P, -.12), EDGE - .06, SLATE*.62, step=2.4)
    skin(p.cut(P, -.12)[::-1], [(0, EDGE - .08, Y*.8), (0, LOW, Y*.8)], None, True); ring()
    e, z = 9.42, 12.45; x0, x1, y0, y1, xm, a, k = -4.6, 9.8, -17.2, 13.0, 2.6, -13.4, 8.4
    facet([(x0, y0, e), (x1, y0, e), (xm + .02, a, z), (xm - .02, a, z)]); facet([(x1, y0, e), (x1, y1, e), (xm, k, z), (xm, a, z)]); facet([(x1, y1, e), (x0, y1, e), (xm - .02, k, z), (xm + .02, k, z)]); facet([(x0, y1, e), (x0, y0, e), (xm, a, z), (xm, k, z)])
    for q in ([(x0, y0, e), (xm, a, z)], [(x1, y0, e), (xm, a, z)], [(x0, y1, e), (xm, k, z)], [(x1, y1, e), (xm, k, z)], [(xm, a, z), (xm, k, z)]): tube([(x, -y, h + .02) for x, y, h in np.linspace(q[0], q[1], 9)], .075, 8, 'HeroRoof', SLATE*.85)
    skin([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(-.03, EDGE - .1, SLATE*.6), (-.03, e + .02, SLATE*.6)], None, True, mat='HeroRoof'); dome(-6.11, -16.0); dome(11.40, -16.0)

def ring():
    """The top of the wall behind the cornice, where the low wall stands."""
    A, B = p.cut(P, .10), p.cut(P, -.12); V, F = c.fill([c.closed(A), c.closed(B)]); m.put('HeroStone', np.stack([V[:, 0], -V[:, 1], np.full(len(V), LOW)], 1), np.tile([0, 0, 1.], (len(V), 1)), F, V/m.TILE, Y*.8)

def dome(x, y):
    """Four broad and four narrow sides under scales, a lantern, a cap in steps, a long needle."""
    t = np.degrees(atan2(1.07, 1.92)); A = [-t, t, 90 - t, 90 + t, 180 - t, 180 + t, 270 - t, 270 + t, 360 - t]; A = [-t, t, 90 - t, 90 + t, 180 - t, 180 + t, 270 - t, 270 + t, 360 - t]; R = hypot(1.07, 1.92)/1.92
    prof = [(2.06, 9.5), (2.05, 10.3), (1.99, 10.9), (1.90, 11.42), (1.76, 11.82), (1.56, 12.16), (1.30, 12.44), (1.02, 12.64), (.78, 12.76)]; z = ZINC
    p.roof(x, y, R, R, A, prof, (.19, .17), z, ribs=.051, rib_tone=z*1.12, thick=.012, even=.05, blunt=.02)
    q = lambda r: np.array([(x + r*R*sin(np.radians(a)), y - r*R*cos(np.radians(a))) for a in A[:-1]])
    def tier(rows, t_=z*1.08): r0 = rows[0][0]; skin(q(r0), [(a - r0, h, t_) for a, h in rows], None, True, mat='HeroRoof'); deck(q(rows[-1][0]), rows[-1][1], t_, 'HeroRoof'); deck(q(rows[0][0]), rows[0][1], t_, 'HeroRoof', up=False)
    tier([(.80, 12.66), (.80, 12.84), (.70, 12.90), (.66, 12.98), (.62, 13.00), (.62, 13.36), (.66, 13.38), (.66, 13.42), (.76, 13.50), (.84, 13.56), (.84, 13.70), (.80, 13.73), (.56, 13.80)])
    tier([(.57, 13.76), (.57, 13.90), (.50, 13.93), (.44, 14.02), (.42, 14.10), (.42, 14.14), (.37, 14.16), (.32, 14.26), (.31, 14.36), (.31, 14.42), (.24, 14.45), (.17, 14.56)])
    tier([(.17, 14.55), (.15, 14.63), (.125, 14.70), (.12, 14.80), (.06, 14.82)])
    for i in range(8):                                                    # panels of the lantern
        a, e = q(.62)[i], q(.62)[(i + 1) % 8]; l = float(np.hypot(*(e - a)))
        k = cos(asin(min(1., l/2/(.62*R)))); f = .18*R*k - .18                     # the wall of the lantern stands this far before the chord
        with side(a, e): edge(rect(l/2, l - .14, 13.07, 13.33), [(0, f - .01), (0, f + .018), (.03, f + .018), (.03, f - .01)], 0, 'HeroRoof', z*1.15)
    with at(x, y): turned(0, 0, [(.062, 14.75), (.055, 15.2), (.035, 16.6), (.006, 17.85)], 8, False, 'HeroRoof', z*.8)


# --- steps, pipes ------------------------------------------------------------------------------------------------------------------------------------------------------------
def steps():
    """Round steps before the front door, straight ones with a ramp at the side door."""
    S = STONE*np.array([1.12, 1.10, 1.08]); n = 5; h = .74/n
    for i in range(n):                                                    # a flat oval that ends at the wall
        r = .36*i; a, e, yy = 3.05 + r, 1.75 + r, YC - .05; t = np.linspace(0, pi, 41); Q = [(2.61 - a*cos(w)*1.0, yy - e*sin(w)**.62) for w in t]; Q = [(2.61 + a, yy + .3), ] and [*Q, (2.61 + a, YC + .2), (2.61 - a, YC + .2)]; z1 = .735 - h*i; Q = np.array(Q)
        skin(Q, [(-.03, z1 - h - .02 if i < n - 1 else DEEP, S*.9), (-.03, z1 - .045, S*.9), (0, z1 - .04, S), (0, z1 - .008, S), (-.008, z1, S)], None, True, mat='HeroStep', smooth=False, high=1.2); deck(p.cut(Q, -.008), z1, S, 'HeroStep', step=.9)
    X = XD + .42 - .1
    for i in range(3):
        z1 = .84 - .02 - .19*i; r = .36*i; Q = [(XD - .1, -7.0 - r*.8), (X + 1.35 + r, -7.0 - r*.8), (X + 1.35 + r, -1.2 + r*.9), (XD - .1, -1.2 + r*.9)]
        skin(Q, [(-.03, DEEP if i == 2 else z1 - .22, S*.9), (-.03, z1 - .045, S*.9), (0, z1 - .04, S), (0, z1 - .008, S), (-.008, z1, S)], None, True, mat='HeroStep'); deck(p.cut(Q, -.008), z1, S, 'HeroStep', step=.9)
    A = [(XS + .1, -10.3), (X + .75, -10.3), (X + .75, -6.9), (XS + .1, -6.9)]                                             # the ramp for wheels
    ramp(A, .10, .80, S)
    # rain pipes in the corners of the right side
    for y, x in ((-13.76, XS + .09), (5.12, XT + .10)): pipe(x, y)
    pipe(XSL - .09, -13.76)

def ramp(A, a, e, t):
    """A slope along y with upright sides."""
    A = np.array(A); H = [a, a, e, e]; T = np.array([(x, -y, h) for (x, y), h in zip(A, H)]); B = np.array([(x, -y, DEEP) for x, y in A]); n = np.cross(T[1] - T[0], T[2] - T[0]); n /= np.linalg.norm(n); n = n if n[2] > 0 else -n; m.put('HeroStep', T, np.tile(n, (4, 1)), [[0, 1, 2], [0, 2, 3]], T[:, :2]/m.TILE, t); mid = T.mean(0)
    for i in range(4): j = (i + 1) % 4; q = np.array([B[i], B[j], T[j], T[i]]); g = np.cross(q[1] - q[0], q[2] - q[0]); g /= np.linalg.norm(g); g = g if g@(q.mean(0) - mid)*1 > 0 else -g; m.put('HeroStep', q, np.tile(g, (4, 1)), [[0, 1, 2], [0, 2, 3]], np.stack([q[:, 0] + q[:, 1], q[:, 2]], 1)/m.TILE, t*.9)

def pipe(x, y):
    s = 1 if x > 0 else -1; tube([(x + s*.62, -y, 9.02), (x + s*.55, -y, 8.75), (x + s*.12, -y, 8.35), (x + s*.06, -y, 8.1), (x + s*.06, -y, 2.3), (x + s*.12, -y, 2.0), (x + s*.36, -y, 1.75), (x + s*.38, -y, 1.5), (x + s*.38, -y, .18)], .055, 10, 'HeroPaint', PIPE)
    boxes([(x + s*.03, -y, z) for z in (7.2, 5.6, 4.0, 2.6)], (.16, .15, .04), 'HeroPaint', PIPE*.9, bevel=0)


def build(parts=None):
    todo = dict(openings=openings, walls=walls, plinth=plinth, slabs=slabs, parapet=parapet, roofs=roofs, steps=steps, yard=yard.build)
    for k, f in todo.items():
        if not parts or k in parts or k == 'openings': f()

def hull():
    B = m.hull_box; B(XL - .76, XR + .76, YF - .76, YP, 9., RAIL); B(XL - .42, XR + .42, YF - .42, YP, DEEP, RAIL); B(-3., 8.3, YC - .42, YF, DEEP, RAIL); B(XSL - .42, XS + .42, YP, YEL, DEEP, RAIL); B(-7.92, XS + .42, YEL, YE, DEEP, RAIL); B(-7.92, XT + .42, YE, 14.66, DEEP, RAIL); B(-3.36, XT + .42, 14.66, YT + .42, DEEP, RAIL); B(-3.36, 8.17, YT + .42, 18.82, DEEP, RAIL)
    m.hull_prism([(-4.4, YF), (.6, -22.77), (4.6, -22.77), (9.6, YF)], DEEP, .5); B(XS, XD + 2.4, -7.6, -.5, DEEP, .6)
    B(yard.X0 - .1, yard.X1 + .1, yard.FENCE - .14, yard.FENCE + .42, DEEP, 1.)
    B(3.55, 6.15, 18.4, 20.05, DEEP, .33)
    for x in (-6.11, 11.40): B(x - 1.5, x + 1.5, -17.5, -14.5, RAIL - 1, 13.7)
