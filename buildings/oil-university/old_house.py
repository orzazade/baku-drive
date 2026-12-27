"""The old stone house of about 1900, two storeys, with two more laid on it in the 1930s: small yellow bricks between dressings of cut stone, brick piers, triple windows with half columns, two round gables, carved doorways."""
import numpy as np
from math import sin, cos, pi, tau, hypot
import mason as m, painted as P, hotel as H, blockhouse as b, carve as c
from shape import *
ANY, STEP = list(range(32)), .12         # rooms behind the panes; how far a pier stands out
WHITISH = np.array([.565, .540, .485])          # the top ledge was painted
S = STONE; UP = STONE*(1.10, 1.08, 1.04)      # the stone of the two later storeys is a little paler


# --- the wall itself ----------------------------------------------------------------------------------------------------------------------------------------------------
def plan():
    """The outline with its piers: from the tower along the avenue, round the corner, down the side street."""
    o = STEP; L = [(LEFT - .02, C4[1] + .02), (LEFT - .02, FRONT - o)]
    for a, e in PIERS[:-1]: L += ([] if a == LEFT else [(a, FRONT), (a, FRONT - o)]) + [(e, FRONT - o), (e, FRONT)]
    a, _ = PIERS[-1]; L += [(a, FRONT), (a, FRONT - o), (RIGHT + o, FRONT - o), (RIGHT + o, FRONT + .80), (RIGHT, FRONT + .80), (RIGHT, BEND - 1.0), (RIGHT + o, BEND - 1.0), (RIGHT + o, BEND), (RIGHT - .45, BEND)]
    return L


LINE = plan()


def dirt(z):          # the brick is greyest at the foot and under the ledges
    return YELLOW*np.interp(z, [-3, -.5, 1.5, 3.4, 3.9, 9, 10, 20], [.62, .66, .84, .82, .92, .90, 1., 1.])


def skin(holes):
    """holes: list of ('front' or 'street', shape in x or in metres from the corner)."""
    H_ = {}
    for i, (p, q) in enumerate(zip(LINE, LINE[1:])):
        for where, h in holes:
            if where == 'front' and p[1] == q[1] == FRONT:
                if p[0] - 1e-6 <= min(k[0] for k in h) and max(k[0] for k in h) <= q[0] + 1e-6: H_.setdefault(i, []).append([(x - p[0], z) for x, z in h])
            if where == 'street' and p[0] == q[0] == RIGHT:
                if p[1] <= FRONT + min(k[0] for k in h) and FRONT + max(k[0] for k in h) <= q[1] + 1e-6: H_.setdefault(i, []).append([(x - (p[1] - FRONT), z) for x, z in h])
    assert sum(map(len, H_.values())) == len(holes), 'a window sits on a pier'
    P.skin(LINE, [(0., z, dirt(z)) for z in (-3., -.5, .5, 1.6, 2.6, 3.5, 4.2, 5.5, 7., 8.2, 9.2, 10.6, 12.2, 13.8, 15.4, 17., 18.6, 19.4)], H_, mat='HeroBrick', step=1.3, high=1.6)


# --- windows ---------------------------------------------------------------------------------------------------------------------------------------------------------------
def sash(u, w, z, tone=None, bars=(.20, .74), cols=(.5,), kind=ANY, deep=.24, wood=None, open=.05):
    """The hole with its cut edge and a white sash in three rows."""
    p = H.rect(u, w, *z); t = S if tone is None else tone
    b.reveal(p, t*.92, .05, .006, deep); m.window(p, -deep, cols, bars, .055, .05, (b.WHITE if wood is None else np.asarray(wood))*H.dice.uniform(.90, 1.05), kind, .06)
    if open and b.dice.random() < open: b.tilted(u - w/2 + .06, u - .03, z[0] + (z[1] - z[0])*.20 + .05, z[0] + (z[1] - z[0])*.74 - .03, -deep, b.WHITE, kind)


def frame(u, w, z0, z1, wide, out, tone, foot=False):
    """A flat stone frame with a raised outer edge, open below."""
    t = tone*b.dice.uniform(.94, 1.05); p = H.rect(u, w, z0, z1); m.around(m.grow(p, .04), [(0, -.02), (0, out*.6), (wide*.62, out*.6), (wide*.66, out), (wide - .04, out), (wide - .04, -.02)], 0., skip_foot=not foot, tone=t, stone=9.)


def hood(u, w, z, high, out, tone):
    """A ledge over a window: frieze, two steps, plate."""
    h = high; H.side_view([(-.02, z), (.05, z), (.05, z + h*.30), (.10, z + h*.34), (.10, z + h*.50), (out*.62, z + h*.62), (out*.62, z + h*.70), (out, z + h*.78), (out, z + h*.94), (.02, z + h), (-.02, z + h)], u - w/2, u + w/2, tone*b.dice.uniform(.92, 1.05))


def sill(u, w, z, out, tone, feet=True):
    """The ledge under a window on two little fluted feet."""
    t = tone*b.dice.uniform(.90, 1.04); H.side_view([(-.02, z - .20), (.07, z - .20), (.09, z - .13), (out, z - .10), (out, z - .012), (-.02, z)], u - w/2, u + w/2, t)
    if feet:
        for s in (-1, 1): m.box(*sorted((u + s*(w/2 - .05), u + s*(w/2 - .31))), -.02, .06, z - .92, z - .20, tone=t*.98, bevel=.012); m.boxes([(u + s*(w/2 - .18) + k*.075, .062, z - .55) for k in (-1, 0, 1)], (.028, .02, .52), tone=t*.72, bevel=.004)


def single(u, row, w=WS, door=False):
    """What stands round one window. row: 0 the ground floor to 3."""
    z = (O1, O2, O3, O4)[row]; d = b.dice
    if row == 0:
        for s in (-1, 1):
            a, e = sorted((u + s*(w/2 + .03), u + s*(w/2 + .31))); t = S*d.uniform(.84, .98); m.box(a, e, -.02, .09, z[0], z[1] - .12, tone=t, bevel=.012); m.box(a - .03, e + .03, -.02, .13, z[0] - .006, z[0] + .20, tone=t*.95, bevel=.012)
            for k, (zz, o) in enumerate(((z[1] - .14, .13), (z[1] - .04, .17))): m.box(a - .02 - .02*k, e + .02 + .02*k, -.02, o, zz, zz + .10, tone=t, bevel=.012)
        hood(u, w + .74, z[1] + .06, .50, .24, S*.92); sill(u, w + .86, z[0], .13, S*.85, False)
        if door: brown_door(u, w)
        else: sash(u, w, z, S*.9)
    elif row == 1: frame(u, w, *z, .27, .075, S); hood(u, w + .74, z[1] + .26, .40, .26, S*.97); sill(u, w + .72, z[0], .17, S*.95); sash(u, w, z)
    elif row == 2: frame(u, w, *z, .25, .06, UP); hood(u, w + .62, z[1] + .27, .30, .17, UP); sill(u, w + .62, z[0] + .02, .14, UP); sash(u, w, z, UP)
    else:
        frame(u, w, *z, .25, .06, UP); sill(u, w + .56, z[0] + .01, .12, UP, False); t = UP*d.uniform(.95, 1.04); m.around(H.rect(u, w + .20, 14.36, z[0] - .28), [(-.09, -.02), (-.09, .03), (-.02, .05), (.05, .03), (.05, -.02)], 0., skip_foot=False, tone=t, stone=9.); sash(u, w, z, UP)


def brown_door(u, w):
    p = H.rect(u, w, -1.35, O1[1]); b.reveal(p, S*.9, .05, .006, .30); wood = np.array([.060, .026, .015])
    for s in (-1, 1):
        x = u + s*w/4; m.box(x - w/4 + .01, x + w/4 - .01, -.28, -.21, -1.33, 1.75, mat='HeroWood', tone=wood*b.dice.uniform(.9, 1.1), bevel=.008); [m.solid(H.rect(x, w/2 - .20, z, z + h), -.22, -.185, 'HeroWood', wood*1.35, .02) for z, h in ((-1.15, .85), (-.10, .85), (.90, .65))]
    m.box(u - w/2, u + w/2, -.29, -.18, 1.75, 1.87, mat='HeroWood', tone=wood*.9, bevel=.01); m.window(H.rect(u, w, 1.87, O1[1]), -.22, (.33, .67), (), .05, .04, wood, list(range(28, 32)), .05); m.box(u - w/2 - .3, u + w/2 + .3, -.32, .36, -3., -1.35, tone=S*.7, bevel=.015); m.box(u - w/2 - .3, u + w/2 + .3, .30, .70, -3., -1.52, tone=S*.66, bevel=.015)


def console(u, w, z0, z1, out, tone):
    """A scroll that carries: thin at the foot, rolled at the top, three grooves down its front."""
    h = z1 - z0; prof = [(-.02, z0), (.05, z0 + .01), (.09, z0 + .07*h), (.10, z0 + .20*h), (.13, z0 + .38*h), (out*.62, z0 + .58*h), (out*.92, z0 + .72*h), (out, z0 + .84*h), (out*.97, z0 + .94*h), (out*.88, z1), (-.02, z1)]; H.side_view(prof, u - w/2, u + w/2, tone)
    line = [q for q in prof[2:9]]
    for k in (-1, 1): m.tube([(u + k*w*.36, d + .012, z) for d, z in line], .022, 5, 'HeroStone', tone*1.05)
    for s in (-1, 1):
        with m.at(u + s*w/2, 0, 1. if s > 0 else 3.): m.solid(m.disc((out*.62)*(1 if s > 0 else -1), z0 + .80*h, h*.13, 14), -.01, .02, tone=tone*1.03, bevel=.008)


def triple(u, xs=1.90):
    """Three windows side by side between two piers: two half columns on scrolls on the second floor, small pillars below, plain stone above."""
    n = WN; hw = 2.36; mid = 1.17
    for z0, z1, t in ((O1[0] - .02, BELT12[0] - .02, S*.90), (O2[0] - .2, FRIEZE[1] - .02, S), (O3[0] - .22, 13.0, UP), (O4[0] - .22, CROWN[0] - .02, UP)):          # cut stone behind them instead of brick
        z = next(q for q in (O1, O2, O3, O4) if z0 < q[0] < z1); c.plate(H.rect(u, 2*hw - .03, z0, z1), [H.rect(u, WT, *z)] + [H.rect(u + s*xs, n, *z) for s in (-1, 1)], -.02, .045, .012, tone=t)
    for z, t in ((O1, S*.9), (O2, S), (O3, UP), (O4, UP)): [sash(u + x, w, z, t, cols=k) for x, w, k in ((0, WT, (.5,)), (-xs, n, ()), (xs, n, ()))]
    for i, z in enumerate((O3, O4)): sill(u, 2*hw, z[0] + .01, .13, UP, False); m.box(u - hw + .1, u + hw - .1, -.02, .05, z[0] - 1.05, z[0] - .30, tone=UP*.97, bevel=.015) if i == 0 else [m.box(u + x - w/2, u + x + w/2, -.02, .05, 14.40, 15.10, tone=UP*.97, bevel=.015) for x, w in ((0, 1.9), (-xs, .8), (xs, .8))]
    hood(u, 2*hw, O3[1] + .30, .28, .16, UP)
    # second floor: half columns on scrolls, a block of stone over them
    P.ionic([u - mid, u + mid], .20, O2[0] - .16, 7.98, .215, S*1.03, 18); m.box(u - mid - .36, u + mid + .36, -.02, .46, 7.98, 8.24, tone=S, bevel=.015); m.box(u - mid - .28, u + mid + .28, -.02, .38, 8.24, FRIEZE[1] + .02, tone=S*1.02, bevel=.015)
    H.side_view([(-.02, 7.90), (.10, 7.90), (.10, 8.02), (.22, 8.12), (.22, 8.22), (-.02, 8.26)], u - hw, u - mid - .36, S); H.side_view([(-.02, 7.90), (.10, 7.90), (.10, 8.02), (.22, 8.12), (.22, 8.22), (-.02, 8.26)], u + mid + .36, u + hw, S)
    H.side_view([(-.02, 4.70), (.10, 4.70), (.14, 4.80), (.24, 4.84), (.24, 4.92), (-.02, 4.94)], u - hw, u + hw, S*.95)
    for s in (-1, 1): m.box(u + s*mid - .34, u + s*mid + .34, -.02, .50, 4.76, O2[0] - .16, tone=S*.97, bevel=.015); console(u + s*mid, .36, 3.90, 4.765, .42, S*.92)
    # ground floor
    for x in (-mid, mid, -2.32, 2.32): w = .30 if abs(x) < 2 else .18; t = S*b.dice.uniform(.84, .96); m.box(u + x - w/2, u + x + w/2, -.02, .13, O1[0], O1[1] - .10, tone=t, bevel=.012); m.box(u + x - w/2 - .04, u + x + w/2 + .04, -.02, .19, O1[1] - .12, O1[1] + .04, tone=t, bevel=.012); m.box(u + x - w/2 - .03, u + x + w/2 + .03, -.02, .17, O1[0] - .006, O1[0] + .18, tone=t*.95, bevel=.012)
    hood(u, 2*hw, O1[1] + .06, .46, .26, S*.92); sill(u, 2*hw, O1[0], .15, S*.85, False)


def gable(u, w, half, rise, floor):
    """The bay under a round gable: one wide window on each of the upper floors, a window between scrolls over the door, a carved doorway."""
    inner = next(q for a, e in PIERS for q in (e,) if abs(e - u) < 2.6 and e < u); hw = u - inner - .02
    for z, t in ((O3, UP), (O4, UP)): cs = (.33, .67) if w > 2.2 else (.5,); c.plate(H.rect(u, 2*hw - .03, z[0] - .22, z[1] + (.42 if z is O3 else CROWN[0] - .02 - O4[1])), [H.rect(u, w, *z)], -.02, .045, .012, tone=t); sash(u, w, z, t, bars=(.26, .70), cols=cs); sill(u, w + .7, z[0] + .01, .15, UP); 
    frame(u, w, *O3, .22, .10, UP); hood(u, w + .5, O3[1] + .30, .28, .18, UP)
    z = (5.30, 7.70); wu = 1.62; frame(u, wu, *z, .26, .09, S); sash(u, wu, z); hood(u, wu + .9, 7.98, .20, .22, S); sill(u, wu + .62, 5.30, .13, S, False)
    for s in (-1, 1): m.box(*sorted((u + s*(wu/2 + .34), u + s*(wu/2 + .62))), -.02, .10, 4.2, 7.2, tone=S*.97, bevel=.015); console(u + s*(wu/2 + .48), .30, 7.18, 7.98, .28, S*1.02)
    portal(u, min(hw, 2.06), floor)
    # the gable: a wall with a round top, a thick round moulding, a roof behind it
    r = (half**2 + rise**2)/(2*rise); zc = CROWN[1] - .02 + rise - r; a0 = np.degrees(np.arctan2(CROWN[1] - .02 - zc, half)); ring = c.arc((u, zc), r, a0, 180 - a0, 26); t = UP*1.22
    m.solid([tuple(q) for q in ring], -.40, .10, tone=UP*(1.12, 1.02, .82)); c.edge(ring, [(-.52, .09), (-.50, .18), (-.36, .20), (-.30, .32), (-.16, .34), (-.10, .46), (.04, .46), (.12, .40), (.12, -.42), (-.06, -.42)], 0., tone=t, shut=False, ends=True)
    for s in (-1, 1): m.box(u + s*half*.45 - .13, u + s*half*.45 + .13, .06, .115, CROWN[1] + .28, CROWN[1] + .42, tone=(.05, .05, .05), bevel=.01)
    top = (u, 5.9, RIDGE - .05)                                                                     # how far back, in metres: the ridge of the roof
    for p, q in zip(ring[:-1], ring[1:]):
        A_, B_, T = np.array((p[0], -.30, p[1] + .10)), np.array((q[0], -.30, q[1] + .10)), np.array((u, -top[1], top[2])); n = np.cross(B_ - A_, T - A_); n = n if n[2] > 0 or (n[2] == 0) else -n; n = n if n@(A_ - (u, -.3, zc)) > 0 else -n; m.put('HeroRoof', [A_, B_, T], [tuple(n/np.linalg.norm(n))]*3, [[0, 1, 2]], np.zeros((3, 2)), TIN*1.15)


def portal(u, hw, g):
    """A doorway of cut stone: two leaves under a light, scrolls, a frieze with a fluted keystone, blocks under the ledge, a three-cornered pediment with a shield, compasses and leaves."""
    w = 1.95 if hw > 1.8 else 1.60; z1 = 2.05; t = S*.95; k = hw - .03
    p = H.rect(u, w, g, z1); wood = np.array([.060, .028, .016]); q = w/2
    c.plate(H.rect(u, 2*k - .03, -3., 3.02), [H.rect(u, w, g, z1)], -.02, .10, .015, tone=t); b.reveal(p, t*.85, .05, .10, .46)
    for s in (-1, 1):
        x = u + s*q/2; m.box(x - q/2 + .01, x + q/2 - .01, -.44, -.36, g + .02, 1.45, mat='HeroWood', tone=wood*b.dice.uniform(.9, 1.1), bevel=.01)
        for z, h in ((g + .18, .55), (g + .86, 1.0)): m.solid(H.rect(x, q - .26, z, z + h), -.37, -.33, 'HeroWood', wood*1.35, .02)
        m.boxes([(u + s*.07, -.33, g + 1.1)], (.03, .06, .22), mat='HeroPaint', tone=(.30, .20, .07), bevel=.006)
        m.box(*sorted((u + s*(q + .115), u + s*(q + .42))), .08, .17, g - .02, 2.0, tone=t, bevel=.015); console(u + s*(q + .26), .28, 1.75, 3.00, .52, t*1.03)
    m.box(u - q, u + q, -.45, -.30, 1.45, 1.57, mat='HeroWood', tone=wood, bevel=.01); m.window(H.rect(u, w, 1.57, z1), -.36, (.25, .5, .75), (), .05, .04, wood, list(range(28, 32)), .05)
    m.around(m.grow(p, .10), [(0, .09), (0, .15), (.12, .19), (.16, .09)], 0., skip_foot=True, tone=t*1.04, stone=9.); c.plate(H.rect(u, w + .1, 2.34, 2.90), [H.rect(u + s*(w/4 + .09), w/2 - .30, 2.44, 2.80) for s in (-1, 1)], .09, .15, .02, tone=t); m.flat(H.rect(u, w, 2.40, 2.86), .101, 'HeroStone', t*.9)
    m.box(u - .15, u + .15, .09, .30, 2.36, 3.0, tone=t*1.05, bevel=.015); m.boxes([(u + x, .30, 2.70) for x in (-.09, -.03, .03, .09)], (.022, .02, .46), tone=t*.7, bevel=.004)
    H.side_view([(-.02, 3.0), (.40, 3.0), (.40, 3.10), (.30, 3.14), (.30, 3.34), (.72, 3.36), (.72, 3.46), (.80, 3.52), (.80, 3.60), (-.02, 3.62)], u - k, u + k, t*.92); n = 9; m.boxes([(u + (i - (n - 1)/2)*(2*k - .3)/(n - 1), .49, 3.24) for i in range(n)], (.17, .36, .18), tone=t, bevel=.012)
    h = 1.02; body = [(u - k + .05, 3.60), (u + k - .05, 3.60), (u, 3.60 + h)]; m.solid(body, -.02, .42, tone=t*1.02)                       # the pediment
    a = np.arctan2(h, k - .05)
    for s in (-1, 1): line = [(u + s*(k + .04), 3.60), (u, 3.60 + h + .02)]; line = line if s > 0 else line[::-1]; c.edge(line, [(-.24, .40), (-.24, .50), (-.14, .54), (-.12, .66), (0., .74), (.07, .80), (.07, -.02)], 0., tone=t*1.05, shut=False, ends=True)
    carving(u, 3.66, .44, t*1.08)
    for i in range(2): m.box(u - k + .15 - .3*i*(k > 1.8), u + k - .15 + .3*i*(k > 1.8), -.5 if i == 0 else .28, .34 + .34*i, -3., g - .17*i, tone=S*.72, bevel=.015)


def carving(u, z, d, t):
    """Shield with crossed compasses, two flowers, leaf scrolls; ours, after the photograph."""
    m.solid([(u - .17, z + .60), (u - .19, z + .22), (u, z + .02), (u + .19, z + .22), (u + .17, z + .60)], d, d + .11, tone=t, bevel=.03); m.solid([(u - .20, z + .60), (u + .20, z + .60), (u + .13, z + .74), (u, z + .69), (u - .13, z + .74)], d, d + .12, tone=t, bevel=.03)
    c.balls([(u, d + .11, z + .42), (u - .07, d + .11, z + .30), (u + .07, d + .11, z + .30), (u, d + .10, z + .18)], .028, 8, tone=t)
    for s in (-1, 1):
        m.rib([(u - s*.30, z + .04), (u + s*.26, z + .56)], .05, d, .055, tone=t); m.rib([(u + s*.34, z + .06), (u + s*.10, z + .06)], .05, d, .05, tone=t); P.rosette(u + s*.52, z + .20, .13, d, t)
        for q, (x, zz, r, a, tr) in enumerate(((.80, .17, .13, 90, 1.5), (1.05, .10, .085, 90, 1.4))): m.rib(c.curl((u + s*x, z + zz), r, a, tr, 22, -s), .035, d, .05, tone=t)
        m.rib([(u + s*.40, z + .30), (u + s*.62, z + .38), (u + s*.84, z + .30)], .05, d, .045, tone=t); m.solid([(u + s*.24, z + .50), (u + s*.42, z + .52), (u + s*.36, z + .40), (u + s*.24, z + .36)][::s], d, d + .05, tone=t, bevel=.02)


# --- mouldings that run through -------------------------------------------------------------------------------------------------------------------------------------------------
def apart():
    """The outline cut where the doors stand."""
    out, now = [], [LINE[0]]
    for p, q in zip(LINE, LINE[1:]):
        for u, w in [(u, kay(u, half)) for u, _, half, _ in GABLE]:
            if p[1] == q[1] == FRONT and p[0] < u < q[0]: out.append(now + [(u - w + .02, FRONT)]); now = [(u + w - .02, FRONT)]
        v = FRONT + STREET[STREETDOOR]
        if p[0] == q[0] == RIGHT and p[1] < v < q[1]: out.append(now + [(RIGHT, v - WS/2 - .05)]); now = [(RIGHT, v + WS/2 + .05)]
        now = now + [q]
    return out + [now]


def kay(u, half): inner = max(e for a, e in PIERS if e < u); return min(u - inner - .02, 2.06) - .03


def ledges():
    L, S_ = LINE, S; go = lambda prof, tone, wet=.3, stone=1.5: b.along(L, prof, tone=tone, wet=wet, stone=stone)
    for part in apart():
        b.along(part, [(-.03, -3.), (.09, -3.), (.09, BASE - .10), (.05, BASE - .02), (.02, BASE), (-.03, BASE)], tone=S*.80, wet=.35, stone=1.2); b.along(part, [(-.03, BASE + .02), (.045, BASE + .02), (.045, -.02), (.025, .0), (-.03, .02)], tone=S*.84, wet=.3, stone=1.5)
    z0, z1 = BELT12; go([(-.03, z0 - .20), (.05, z0 - .20), (.05, z0 - .02), (.10, z0), (.10, z0 + .10), (.24, z0 + .20), (.24, z0 + .32), (.27, z0 + .36), (-.03, z1)], S*.90, .45)
    go([(-.03, z1 + .02), (.04, z1 + .02), (.04, z1 + .22), (-.03, z1 + .24)], S*.92)
    a = FRIEZE[0]; go([(-.03, a), (.05, a), (.05, a + .07), (.09, a + .10), (.09, a + .16), (.13, a + .19), (-.03, a + .22)], S)
    z0, z1 = DENTIL; go([(-.03, z0), (.09, z0), (.09, z0 + .08), (.15, z0 + .12), (.15, z0 + .33), (.50, z0 + .35), (.50, z0 + .47), (.55, z0 + .50), (.62, z0 + .60), (.62, z0 + .66), (-.03, z1 + .08)], S*.93, .50)
    P.dentils([(x, y) for x, y in L], .14, .44, z0 + .14, z0 + .345, .20, .43, tone=S*.95, edge=.0)
    z0, z1 = BELT34; go([(-.03, z0), (.06, z0), (.08, z0 + .08), (.16, z0 + .18), (.16, z0 + .30), (.20, z0 + .32), (-.03, z1)], UP, .3)
    z0, z1 = CROWN; go([(-.03, z0), (.05, z0), (.05, z0 + .34), (.10, z0 + .40), (.10, z0 + .52), (.30, z0 + .62), (.30, z0 + .96), (.36, z0 + 1.0), (.50, z0 + 1.24), (.50, z0 + 1.40), (-.45, z1), (-.45, z0 + .9)], WHITISH, .22, 2.4)
    b.along(L, [(.44, z1 - .10), (.53, z1 - .10), (.53, z1 + .13), (.46, z1 + .20), (.30, z1 + .13), (.30, z1 - .10)], tone=TIN*.22, mat='HeroPaint', caps=True)          # the dark tin along the gutter


def dressings():
    """Fluted blocks and flat pilasters: on the piers and between the windows of a group."""
    def fluted(u, w, z0, z1, o, t):
        m.box(u - w/2, u + w/2, o - .03, o + .082, z0, z1, tone=t, bevel=.012); n = 3; m.boxes([(u + (i - 1)*w*.27, o + .084, (z0 + z1)/2 + .04) for i in range(n)], (w*.10, .02, (z1 - z0)*.72), tone=t*.70, bevel=.004); m.box(u - w/2 - .03, u + w/2 + .03, o - .03, o + .12, z0 - .10, z0 + .01, tone=t, bevel=.012); m.boxes([(u + (i - 2)*w*.2, o + .10, z0 - .14) for i in range(5)], (w*.11, .05, .08), tone=t*.95, bevel=.008)
    F0, F1 = FRIEZE[0] + .26, DENTIL[0] + .02
    def on(a, e, o):                      # a pier: two fluted blocks above, a cap to the upper floors, plates of stone
        w = e - a
        for u in ((a + .30, e - .30) if w > 1.1 else ((a + e)/2,)): fluted(u, .40, F0, F1, o, S*b.dice.uniform(.94, 1.04))
        for z0, z1, t in ((4.62, 5.04, S*.95), (17.95, 18.50, UP), (12.95, 13.72, UP)): m.box(a - .01, e + .01, o - .03, o + .035, z0, z1, tone=t*b.dice.uniform(.95, 1.03), bevel=.012)
    with P.side((0., FRONT), (1., FRONT)):
        for a, e in PIERS: on(max(a, LEFT + .02), e, STEP)
        groups = [[x for x in SINGLE if p[1] < x < q[0]] for p, q in zip(PIERS, PIERS[1:])]
        for (p, q), g in zip(zip(PIERS, PIERS[1:]), groups):
            for x, y in zip(g, g[1:]): between((x + y)/2, min(.58, y - x - WS - .74))
            if g: [between(e, .22) for e in (p[1] + .16, q[0] - .16)]
    with P.side((RIGHT, FRONT), (RIGHT, BEND)):
        on(.0, .80, STEP); on(32.0, 33.0, STEP)
        for x, y in zip(STREET, STREET[1:]): between((x + y)/2, min(.62, y - x - WS - .74))
        between(29.6, .5)


def between(u, w):
    for z0, z1 in ((9.72, BELT34[0] + .02), (BELT34[1] - .02, CROWN[0] + .02)): t = UP*b.dice.uniform(.95, 1.05); m.box(u - w/2, u + w/2, -.02, .055, z0, z1, tone=t, bevel=.012); m.box(u - w/2 - .02, u + w/2 + .02, .005, .085, z1 - .62, z1 - .50, tone=t, bevel=.01) if w > .3 else None
    if w > .3:
        t = S*b.dice.uniform(.94, 1.04); F0 = FRIEZE[0] + .26; m.box(u - .16, u + .16, -.02, .10, F0, DENTIL[0] + .02, tone=t, bevel=.012); m.boxes([(u + k*.09, .10, 8.72) for k in (-1, 0, 1)], (.03, .02, .42), tone=t*.7, bevel=.004); m.box(u - .19, u + .19, -.02, .13, F0 - .09, F0 + .01, tone=t, bevel=.012)


def cellar(u, g):
    """A small barred window in the foot of the house."""
    z0, z1 = g + .28, min(g + 1.02, BASE - .16)
    if z1 - z0 < .3: return
    m.box(u - .33, u + .33, .06, .098, z0, z1, tone=(.018, .018, .018), bevel=.004); m.around(H.rect(u, .66, z0, z1), [(0, .07), (0, .125), (.07, .125), (.09, .06)], 0., skip_foot=False, tone=S*.78, stone=9.); m.boxes([(u + x, .112, (z0 + z1)/2) for x in np.linspace(-.25, .25, 5)], (.018, .018, z1 - z0), mat='HeroPaint', tone=(.03, .03, .03), bevel=.003)


def rainpipes():
    t = np.array([.21, .23, .25])
    def go(u, z1=CROWN[0] - .1):
        o = lambda z: z; pts = [(u, .66, z1 + 1.35), (u, .66, z1 + 1.0), (u, .13, z1 - .15)]; m.box(u - .15, u + .15, .54, .82, z1 + 1.30, z1 + 1.72, mat='HeroPaint', tone=t*.45, bevel=.02)
        for z, d in ((BELT34[0] + .1, .26), (DENTIL[0] + .2, .70), (BELT12[0], .34)): pts += [(u, .13, z + .62), (u, d, z + .40), (u, d, z - .22), (u, .13, z - .50)]
        m.tube(pts + [(u, .13, -1.2)], .055, 7, 'HeroPaint', t*b.dice.uniform(.85, 1.1)); m.boxes([(u, .07, z) for z in (1.1, 2.4, 5.6, 7.2, 11., 12.6, 15.2, 17.)], (.15, .14, .035), mat='HeroPaint', tone=t*.8, bevel=.004)
    with P.side((0., FRONT), (1., FRONT)): [go(u) for u in (-42.42, -32.62, -26.08, -16.07, -7.42, 6.92, 24.98, 33.02, 51.78)]
    with P.side((RIGHT, FRONT), (RIGHT, BEND)): [go(u) for u in (3.18, 12.6, 16.2, 26.2)]


def front():
    holes = []; R = H.rect; fl = {u: -.30 if u < 0 else -1.12 for u, *_ in GABLE}
    for u in SINGLE: holes += [('front', R(u, WS, *z)) for z in (O1, O2, O3, O4)]
    for u in TRIPLE: holes += [('front', R(u + x, w, *z)) for z in (O1, O2, O3, O4) for x, w in ((0, WT), (-1.9, WN), (1.9, WN))]
    for u, w, half, rise in GABLE: holes += [('front', R(u, w, *O3)), ('front', R(u, w, *O4)), ('front', R(u, 1.62, 5.30, 7.70)), ('front', R(u, 1.95 if half > 3.5 else 1.60, fl[u], 2.05))]
    for i, u in enumerate(STREET): holes += [('street', R(u, WS, *(z if not (i == STREETDOOR and z is O1) else (-1.35, O1[1])))) for z in (O1, O2, O3, O4)]
    skin(holes)
    with P.side((0., FRONT), (1., FRONT)):
        for u in SINGLE: [single(u, r) for r in range(4)]; cellar(u, ground(u, FRONT))
        for u in TRIPLE: triple(u); [cellar(u + x, ground(u, FRONT)) for x in (-1.2, 1.2)]
        for u, w, half, rise in GABLE: gable(u, w, half, rise, fl[u])
        for u in SINGLE:
            if b.dice.random() < .30: b.cooler(u + b.dice.choice([-1, 1])*.35, (O2, O3)[int(b.dice.integers(0, 2))][0] - .62, .16)
    with P.side((RIGHT, FRONT), (RIGHT, BEND)):
        for i, u in enumerate(STREET): [single(u, r, door=(r == 0 and i == STREETDOOR)) for r in range(4)]; cellar(u, -1.7) if i != STREETDOOR else None
        for i in (2, 5, 7): b.cooler(STREET[i] + .3, O2[0] - .62, .16)
    ledges(); dressings(); rainpipes()


def hull(): h = m.hull_box; h(LEFT, RIGHT, FRONT, -56.2, -3., RIDGE); h(48.4, RIGHT, -56.25, BEND, -3., RIDGE)
