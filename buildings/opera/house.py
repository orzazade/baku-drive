"""The Azerbaijan State Academic Opera and Ballet Theatre, laid out from four photographs whose cameras were solved (README.md, "How the sizes were found").
x to the right along the front, y to the back, z up from the paving; metres; zero in the middle of the plan, like the first model."""
import numpy as np
from math import sin, cos, pi, tau, sqrt
import mason as m, brick, stucco, ornament as o, parts as p, gates
from mason import at, around, boxes, box, turned, solid, flat, rib, tube, rect, arch, disc, rng
from parts import GREY, DARK, PALE, OCHRE, BAND, TORUS, CREAM, ATTIC, GRANITE, STEPS, MARBLE, WOOD, OLDWOOD, DOOR, COPPER, IRON, METAL, mould, trace, arc

brick.TONES[:] = [(n, (.55*r + .45*.585, .95*(.55*g + .45*.42), .94*(.55*b + .45*.234))) for n, (r, g, b) in brick.TONES]      # photo 016 in the sun: 194 161 128; yellow ochre, one brick much like the next
def _look(n, rng, tones=brick.TONES): w = np.array([t[0] for t in tones]); T = np.array([t[1] for t in tones]); return T[rng.choice(len(T), n, p=w/w.sum())]*(1 + rng.normal(0, .045, n))[:, None], np.clip(rng.normal(0, .0016, n), -.003, .004)
brick.look = _look
YF, XS, YB = -26.30, 17.29, 26.44                # face of the brick in front and at the sides; the back wall
TOP = 15.95                                      # the wall between the piers ends here
MID = 1.12                                       # the middle of porch, great window and towers: not the middle of the front, the left bay is wider


# --- bays between brick piers, drawn on any side of the house -------------------------------------------------------------------------------------------------
def masked_pier(u0, u1, left, right, seed, d=0., iron=True):
    """Brick below, plaster with the winged mask above, a cut head and a spike."""
    p.pier(u0, u1, 4.0, 10.8, d, left, right, seed); c = (u0 + u1)/2; f = d + .012
    stucco.wall(u0 - (0 if left else .012), u1 + (0 if right else .012), 10.8, 15.48, f, (), GREY*1.15, .2)
    for u, q, dp in ((u0, 3, left), (u1, 1, right)):
        if dp:
            with at(u, 0, q): stucco.wall(*((d - dp, f) if q == 3 else (-f, -d + dp)), 10.8, 15.48, 0., (), GREY*1.15, .2); m.under([(d - dp, f) if q == 3 else (-f, -d + dp)], -.06, 0., 10.806, tone=DARK)
    m.under([(u0, u1)], d - .03, f, 10.8, tone=DARK); s = (u1 - u0)/1.74; o.pendant().lay(f, GREY*1.05, place=lambda a, b: (c + a*s, 14.15 + b), light=.55, seed=seed); p.flutes(c, 14.75, 15.50, f, tone=GREY*1.3)
    p.crown(u0, u1, f - 1.0, f, 15.48 if iron else 15.474, iron)

def hood(c, half, z, d, tone=GREY):
    """The flat arch over a bay, and the plaster field under it."""
    r = (half**2 + .62**2)/(2*.62); q = arc((c, z + .62 - r), r, c - half, c + half, 26); trace(q, [(0, -.03), (0, .05), (.06, .07), (.12, .13), (.17, .14), (.19, .10), (.24, .09), (.26, -.03)], d, tone*1.1, caps=False)

def attic(c, half, z, d, seed=5):
    """What is left of the old ochre paint above the flat arch: a skin with its lower edge under the moulding."""
    r = (half**2 + .62**2)/(2*.62); n = max(28, round(2*half/.1)); k = 5; u = np.linspace(c - half, c + half, n + 1); f = np.linspace(0, 1, k + 1)[:, None]; lo = z + .62 - r + np.sqrt(np.maximum(r*r - (u - c)**2, 0)) + .03; Z = lo + (TOP - .02 - lo)*f; U = np.broadcast_to(u, Z.shape)
    m.put('HeroStone', np.stack([U, np.full(Z.shape, d + .012), Z], 2).reshape(-1, 3), np.tile([0., 1., 0.], (Z.size, 1)), m.grid_faces(n + 1, k + 1), np.stack([U, Z], 2).reshape(-1, 2)/m.TILE, ATTIC)

def egg_frame(u0, u1, z0, spring, rise, half, d, deep, wall_top, seed, tone=GREY):
    """The bay itself: a wall with one tall opening, eggs round it, its reveal."""
    c = (u0 + u1)/2; w_ = .235 if half > 1 else .215; H = p.basket(c, half, z0, spring, rise); stucco.wall(u0, u1, 4.0, wall_top, d, [H] + seed[1], tone, .2); around(H, [(0, -deep - .14), (0, 0)], d, tone=tone*.95)
    for u, q in ((u0, 3), (u1, 1)):                                                                               # above the cut heads of the piers one sees how thick the wall is
        with at(u, 0, q): stucco.wall(*((d - .62, d + .012) if q == 3 else (-d - .012, -d + .62)), 15.3, wall_top, 0., (), tone, .3)
    p.eggs(H, .115, d, tone*1.02); q = p.basket(c, half + w_, z0, spring, rise + w_); trace(np.array(q[1:] + q[:1])[::-1], [(0, -.03), (0, .055), (.030, .06), (.034, -.03)], d, tone, caps=False); return H

def bay_wide(u0, u1, d, seed):
    """The left end of the front: a window as high as the house with two columns in it."""
    c = (u0 + u1)/2; w = 1.75; low = rect(c, 2.80, 4.30, 5.24); egg_frame(u0, u1, 5.62, 11.75, 1.52, w, d, .52, TOP, (seed, [low])); hood(c, (u1 - u0)/2, 14.10, d); attic(c, (u1 - u0)/2, 14.10, d); g = d - .52
    stucco.box(c - w, c + w, g - .1, d - .10, 9.92, 10.52, GREY, .25, sides=(False, False), foot=True); mould([(c - w, d - .10), (c + w, d - .10)], [(0, 9.98), (.03, 10.0), (.03, 10.08), (.055, 10.10), (.055, 10.20), (.08, 10.23), (0, 10.24)], GREY*1.1, caps=False); mould([(c - w, d - .10), (c + w, d - .10)], [(0, 10.38), (.05, 10.42), (.10, 10.44), (.10, 10.52), (-.3, 10.56)], GREY*1.15, caps=False)
    for s in (-1, 1):
        q = [(c + s*.64 + x, 10.50 + y) for x, y in ((-.26, 0), (.26, 0), (.26, .36), (.20, .44), (.0, .50), (-.20, .44), (-.26, .36))]; solid(q, g - .02, g + .28, tone=PALE*.9); boxes([(c + s*.64 + x, g + .285, 10.72) for x in (-.11, 0, .11)], (.035, .03, .30), tone=GREY*.7)
        p.shaft(c + s*.645, d - .28, 5.75, 9.94, .170, PALE*.72); box(c + s*.645 - .27, c + s*.645 + .27, g - .02, d + .008, 5.60, 5.76, tone=PALE*.8, bevel=.01)
        ped = c + s*.645; box(ped - .30, ped + .30, d - .35, d + .03, 4.315, 5.20, tone=GREY*1.2); box(ped - .34, ped + .34, d - .3, d + .10, 5.06, 5.24, tone=GREY*1.1); p.plait().lay(d + .10, GREY*1.15, place=lambda a, b, ped=ped: (ped + a*1.55, 5.15 + b*.75)); [turned([ped + e], [d + .05], [(.0, 4.93), (.06, 4.96), (.06, 5.05), (.0, 5.07)], 10, False, tone=GREY*1.1) for e in (-.27, .27)]; box(ped - .34, ped + .34, d - .3, d + .07, 4.32, 4.42, tone=GREY*1.2)
        for k in range(5): z = 6.28 + .335 + k*.70; p.ring(c + s*1.27, z, .335, g + .03)                      # the column of rings at both sides
    L = rect(c, 2*w + .01, 5.92, 9.94); m.window(L, g + .02, cols=(.265, .5, .735), bars=(.22, .42, .62, .82), frame=.10, sash=.045, wood=OLDWOOD, kind=(0, 1, 2, 8, 9, 16)); f = p.basket(c, w + .005, 10.54, 11.75, 1.526); m.window(f, g + .02, cols=(), bars=(), frame=.10, wood=OLDWOOD, kind=(0, 1, 8)); zc = 11.62
    p.ring(c, zc, .52, g + .03, .055, n=32); k = dict(d=g - .02, high=.055, mat='HeroWood', tone=OLDWOOD)
    q = [(c - .93, 10.6), (c - .93, 11.6)] + [(c + .93*cos(a), 11.62 + .93*sin(a)) for a in np.linspace(pi, 0, 19)[1:-1]] + [(c + .93, 11.6), (c + .93, 10.6)]; rib(q, .05, **k)
    for a in np.linspace(-.05*pi, 1.05*pi, 13): rib([(c + .54*cos(a), zc + .54*sin(a)), (c + .91*cos(a), zc + .91*sin(a))], .030, **k)
    for s in (-1, 1): rib([(c + s*.50, 11.42), (c + s*.92, 11.42)], .03, **k); rib([(c + s*.34, 11.16), (c + s*.92, 11.16)], .03, **k); rib([(c + s*.18, 10.65), (c + s*.18, 11.10)], .03, **k)
    stucco.box(c - w, c + w, g - .1, g + .10, 5.60, 5.95, GREY, .3, sides=(False, False)); stucco.box(c - w, c + w, g - .1, g + .16, 5.60, 5.70, GREY, .3, sides=(False, False))
    for a, r in ((2., .29), (22., .285), (43., .245), (61., .20), (76., .165), (90., .16)):
        for s in ((-1, 1) if a < 90 else (1,)): b = a*pi/180; R_ = 1.30 if a < 30 else 1.23 if a < 50 else 1.16; p.ring(c + s*R_*cos(b)*1.03, 11.20 + (.0 if a > 5 else 0) + (R_*sin(b)*1.30 if a > 5 else 0), r, g + .03)
    for s in (-1, 1): p.ring(c + s*1.33, 10.70 + .0, .24, g + .03)
    mould([(u0, d), (u1, d)], [(0, 5.42), (.05, 5.45), (.09, 5.50), (.09, 5.60), (-.55, 5.64)], PALE*.95, caps=False); around(low, [(0, -.34), (0, 0)], d, skip_foot=False, tone=GREY); m.window(low, d - .28, cols=(.345, .655), bars=(), frame=.08, wood=OLDWOOD, kind=(0, 1, 9)); mould([(u0, d), (u1, d)], [(0, 4.02), (.10, 4.05), (.10, 4.13), (0, 4.24)], PALE, caps=False)
    for s in (-1, 1): around(rect(c + s*1.675, .36, 4.98, 5.02), [(0, 0), (0, .03), (.015, .0)], d, skip_foot=False, tone=GREY)

def bay_narrow(u0, u1, d, seed, blind=False):
    """The narrow end bays, right in front and on both sides (there the windows are only plaster fields)."""
    c = (u0 + u1)/2; w = .66; low = rect(c, .96, 4.36, 5.10); hole = [rect(c, 1.24, 4.36, 5.20)] if blind else [low]; egg_frame(u0, u1, 5.62, 12.50, .78, w, d, .40, TOP, (seed, hole)); hood(c, (u1 - u0)/2, 14.10, d); attic(c, (u1 - u0)/2, 14.10, d); g = d - .40
    stucco.box(c - w, c + w, g - .1, d - .12, 9.98, 10.78, GREY, .25, sides=(False, False), foot=True); mould([(c - w, d - .12), (c + w, d - .12)], [(0, 10.70), (.05, 10.74), (.05, 10.80), (-.3, 10.84)], GREY*1.15, caps=False); o.wave(2).lay(d - .12, GREY, place=lambda a, b: (c - w + .06 + a*(2*w - .12)/1.24, 10.36 + b*.95), light=.55)
    up, dn = p.basket(c, .56, 10.80, 12.45, .66), rect(c, 1.12, 5.94, 9.98)
    if blind:
        stucco.wall(c - w - .06, c + w + .06, 5.55, 13.4, g + .02, (), GREY*.95, .25); box(c - .13, c + .13, g - .02, g + .16, 5.80, 9.72, tone=GREY*1.15); box(c - .19, c + .19, g - .02, g + .22, 9.70, 9.98, tone=GREY*1.2); box(c - .18, c + .18, g - .02, g + .22, 5.60, 5.86, tone=GREY*1.2)
        low = rect(c, 1.24, 4.36, 5.20); around(low, [(0, -.20), (0, 0)], d, skip_foot=False, tone=GREY); flat(rect(c, 1.26, 4.35, 5.21), d - .19, tone=GREY*.55); box(c - .28, c + .28, d - .25, d + .02, 4.37, 5.15, tone=GREY*1.1); box(c - .34, c + .34, d - .25, d + .09, 5.0, 5.19, tone=GREY*1.2); p.plait().lay(d + .09, GREY*1.15, place=lambda a, b: (c + a*1.5, 5.10 + b*.75))
    else:
        for h, k in ((up, dict(cols=(.27, .5, .73), bars=(.12, .29, .46, .63, .80))), (dn, dict(cols=(.27, .5, .73), bars=(.12, .34, .42, .52, .62, .72, .82, .92)))): m.window(h, g + .02, frame=.11, sash=.032, wood=OLDWOOD, kind=(0, 1, 2), **k)
        stucco.wall(c - w - .06, c + w + .06, 5.55, 13.4, g - .02, [m.grow(dn, -.03), m.grow(up, -.03)], GREY*.9, .3); around(low, [(0, -.26), (0, 0), (0, .04), (.09, .05), (.11, 0)], d, skip_foot=False, tone=GREY); m.window(low, d - .20, cols=(), bars=(), frame=.09, wood=OLDWOOD, kind=(1,))
    mould([(u0, d), (u1, d)], [(0, 5.42), (.05, 5.45), (.09, 5.50), (.09, 5.60), (-.45, 5.64)], PALE*.95, caps=False); mould([(u0, d), (u1, d)], [(0, 4.02), (.10, 4.05), (.10, 4.13), (0, 4.24)], PALE, caps=False)

def bay_door(u0, u1, d, c, seed, side):
    """Between end bay and tower: a door, the carved tablet, two windows, the running scroll between them."""
    w = .89; D, A, B = rect(c - .16*side, 1.24, .28, 4.62), rect(c, 2*w, 6.90, 9.88), rect(c, 2*w, 10.86, 12.72); stucco.wall(u0, u1, 1.88, TOP, d, [D, A, B], GREY*1.05, .2); p.stones(u0 - .2, u1 + .2, d + .06, -2., -3., 1.46, seed, False, False, holes=[rect(c - .16*side, 1.24, .26, 5.)]); stucco.wall(u0, u1, 1.4, 1.95, d + .03, [rect(c - .16*side, 1.24, .28, 5.)], TORUS, .2)
    for u, q in ((u0, 3), (u1, 1)):
        with at(u, 0, q): stucco.wall(*((d - .39, d) if q == 3 else (-d, -d + .39)), 15.3, TOP, 0., (), GREY, .3)
    q = [(u0, d), (u1, d)]; e = c - .16*side
    for a, b in ((u0, e - .80), (e + .80, u1)): mould([(a, d), (b, d)], [(0, 1.46), (.10, 1.48), (.12, 1.55), (.10, 1.62), (.05, 1.72), (.0, 1.92)], TORUS); mould([(a, d), (b, d)], [(0, 3.37), (.04, 3.39), (.04, 3.45), (0, 3.48)], BAND)
    around(D, [(0, -.62), (0, 0)], d, tone=OCHRE*1.05); around(D, [(0, 0), (0, .05), (.05, .06), (.06, .10), (.13, .10), (.14, .05), (.19, .05), (.21, 0)], d, tone=GREY*1.05); p.door(e - .62, e + .62, .28, 4.62, d - .60, 1, 1); m.slab(e - .70, e + .70, d - .62, d + .05, .285, mat='HeroStep', tint=STEPS/m.TRIM)
    for k, (z, r) in enumerate(((.15, .42), (.0, .74))): box(e - .78 - .02*k, e + .78 + .02*k, d - .05, d + r, z - .20, z + .145, mat='HeroStep', tone=STEPS, bevel=.015)
    solid([(e - .23, 4.72), (e + .23, 4.72), (e + .26, 5.30), (e - .26, 5.30)], d - .02, d + .12, tone=GREY*1.2); boxes([(e + x, d + .125, 5.02) for x in (-.09, 0, .09)], (.04, .035, .42), tone=GREY*1.45)
    T = rect(c, 1.58, 5.36, 6.32); around(T, [(0, 0), (0, .07), (.05, .08), (.07, .05), (.12, .05), (.14, 0)], d, skip_foot=False, tone=GREY); o.tablet().lay(d + .005, GREY*1.05, du=c, dv=5.84, light=.55, seed=seed); [box(c + s*.93 - .10, c + s*.93 + .10, d - .02, d + .09, 5.30, 6.36, tone=GREY) for s in (-1, 1)]
    mould([(c - 1.12, d), (c + 1.12, d)], [(0, 6.38), (.06, 6.41), (.10, 6.47), (.17, 6.49), (.17, 6.57), (0, 6.61)], GREY*1.25); n = 7; [around(rect(c - .75 + 1.5*k/(n - 1), .17, 6.66, 6.82), [(0, -.03), (0, .0), (0, .025), (.02, .0)], d, skip_foot=False, tone=PALE*1.1) for k in range(n)]
    for h, tr in ((A, 8.46), (B, None)): around(h, [(0, -.30), (0, 0)], d, skip_foot=False, tone=PALE*.9); p.sash(c - w, c + w, h[0][1], h[2][1], d - .20, 3, (.70,), transom=tr)
    for s in (-1, 1):
        for z0, z1 in ((6.90, 9.70), (10.86, 12.6)): x = c + s*(w + .06); box(x - .035, x + .035, d - .01, d + .035, z0, z1, tone=PALE*.75, bevel=.008)
    w2 = (u1 - u0)/2 + .05; stucco.box(u0 - .02, u1 + .02, d - .05, d + .05, 10.02, 10.80, GREY*.9, .25, sides=(False, False), foot=True); cu = (u0 + u1)/2; o.wave(4).lay(d + .05, GREY*1.1, place=lambda a, b: (cu - w2 + .02 + a*(2*w2 - .04)/2.48, 10.40 + b), light=.55, seed=seed); mould(q, [(.04, 9.94), (.09, 9.97), (.09, 10.03), (.0, 10.05)], GREY*1.1, caps=False); mould(q, [(.04, 10.72), (.10, 10.76), (.10, 10.82), (-.02, 10.86)], PALE*1.1, caps=False)
    mould(q, [(0, 12.98), (.04, 13.0), (.05, 13.10), (.10, 13.13), (.10, 13.20), (0, 13.24)], GREY*1.05, caps=False); mould(q, [(0, 14.02), (.05, 14.05), (.05, 14.14), (.12, 14.17), (.12, 14.28), (.20, 14.32), (.20, 14.44), (0, 14.52)], GREY*1.1, caps=False)

def drainpipe(u, d, z0, z1):
    k = dict(tone=GREY*1.35, **METAL); q = [(u, d, z) for z in (z0, 9.35)] + [(u + .03, d - .02, 9.55), (u + .03, d - .02, z1 - .25), (u, d + .05, z1)]; tube(q, .062, 10, **k); turned(u, d + .05, [(.07, z1 - .16), (.09, z1 - .12), (.15, z1 + .12), (.16, z1 + .20), (.0, z1 + .20)], 12, False, **k)
    for z in np.arange(z0 + .5, z1 - .4, 1.55): turned(u + (.03 if z > 9.4 else 0), d - (.02 if z > 9.4 else 0), [(.05, z - .05), (.080, z - .045), (.080, z + .045), (.05, z + .05)], 10, False, **k)


# --- the towers with their brick fronts ------------------------------------------------------------------------------------------------------------------------
def pylon(u0, u1, seed, inner):
    """inner: -1 if the great window lies to the left of it, 1 to the right. The front stands a hand further out than the end bays."""
    d, c = .10, (u0 + u1)/2; back = lambda s: -1.05 if s == inner else -.26; W = u1 - u0; p.base(u0, u1, d, -1.05, [c + .80*k for k in (-1, 0, 1)], seed, dark=.55 if inner == 1 or True else 1.)
    N = rect(c, 1.30, 5.58, 12.62); p.pier(u0, u1, 4.0, 12.62, d, -back(-1) + d, -back(1) + d, seed, [N]); a = .648
    for k in range(3):                                                                                          # the slit, stepped back three times
        e = d - .13*k
        for s, q in ((-1, 1), (1, 3)):
            with at(c + s*a, 0, q): brick.wall(*((-e + .007, -e + .13) if q == 1 else (e - .13, e - .007)), 5.58, 12.62, 0., (), seed + k*3 + q, shift=.13, core=(0, 0))
        b = a - .12
        if k < 2:
            for s in (-1, 1): brick.wall(*sorted((c + s*a, c + s*b)), 5.58, 12.62, e - .13, (), seed + 40 + k + s, shift=.07, core=(0, 0))
            a = b
    brick.wall(c - a, c + a, 5.58, 12.62, d - .39, [rect(c, .60, 11.60, 12.24)], seed + 60); H = rect(c, .60, 11.60, 12.24); around(H, [(0, -.25), (0, 0)], d - .39, skip_foot=False, tone=DARK*.5); flat(rect(c, .64, 11.58, 12.26), d - .62, tone=DARK*.15); boxes([(c + x, d - .44, 11.84) for x in (-.24, -.12, 0, .12, .24)], (.055, .08, .42), tone=DARK*.8); box(c - .30, c + .30, d - .55, d - .36, 11.98, 12.06, tone=DARK*.8)
    flat(rect(c, 2*a - .1, 9.18, 9.62), d - .36, tone=DARK*.5); boxes([(c, d - .345, 9.21 + .062*k) for k in range(7)], (2*a - .12, .07, .022), tone=GREY); box(c - .65, c + .65, d - .45, d + .02, 5.40, 5.60, tone=PALE*.9)
    for s in (-1, 1): stucco.box(*sorted((c + s*.43, c + s*.90)), d - .32, d + .05, 11.40, 12.275, GREY, .3, foot=True); stucco.box(*sorted((c + s*.50, c + s*.82)), d - .2, d + .03, 10.72, 11.42, GREY*.8, .3, foot=True)
    stucco.box(c - .90, c + .90, d - .5, d + .05, 12.27, 12.66, GREY, .3, foot=True); o.gate().lay(d + .055, GREY, du=c, dv=12.79, light=.55, seed=seed); solid([(c - .60, 5.52), (c + .60, 5.52), (c + .34, 4.62), (c - .34, 4.62)], d - .03, d + .20, tone=GREY*.8); o.corbel().lay(d + .195, GREY, du=c, dv=5.60, light=.55, seed=seed)
    q = [(u0, back(-1)), (u0, d), (u1, d), (u1, back(1))]; k = dict(caps=False)
    mould(q, [(0, 12.56), (.03, 12.60), (.03, 12.74), (.07, 12.77), (.07, 12.84), (.16, 12.92), (.20, 13.0), (.24, 13.03), (.24, 13.33), (.0, 13.40)], GREY*1.05, **k); n = round((W + .48)/.17); o.lattice(n).lay(d + .24, GREY*1.2, place=lambda a, b: (u0 - .24 + a*(W + .48)/(n*.17), 13.18 + b), light=.55)
    for s in (-1, 1):                                                                                           # the plait goes round to the sides
        L = d + .24 - back(s) - .1; j = round(L/.17)
        with at(u0 - .24 if s < 0 else u1 + .24, 0, 3 if s < 0 else 1): o.lattice(j).lay(0, GREY*1.2, place=lambda a, b: ((back(s) + .1 + a*L/(j*.17)) if s < 0 else (-d - .24 + a*L/(j*.17)), 13.18 + b), light=.55)
    f = d + .10; P = [(c, 1.76), (c - W/2 + .53, .98), (c + W/2 - .53, .98)]; H = [rect(a, w, 13.52, 14.56) for a, w in P]; stucco.wall(u0 - .1, u1 + .1, 13.36, 15.60, f, H, GREY*1.1, .2)
    for (a, w), h, R in zip(P, H, (o.panel(), o.corner(-1), o.corner(1))): around(h, [(0, -.09), (0, 0)], f, skip_foot=False, tone=GREY); flat(rect(a, w + .02, 13.51, 14.57), f - .085, tone=DARK*.45); R.lay(f - .08, GREY*1.1, du=a, dv=14.04, light=.55, seed=seed)
    for s in (-1, 1):
        with at(u0 - .1 if s < 0 else u1 + .1, 0, 3 if s < 0 else 1): stucco.wall(*((back(s), f) if s < 0 else (-f, -back(s))), 13.36, 15.60, 0., (), GREY*1.1, .2)
        with at(u0 - .1 if s < 0 else u1 + .1, 0, 3 if s < 0 else 1): x = f - .42 if s < 0 else -f + .42; bracket(x, 0.)
    for j in range(5): bracket(c + (j - 2)*.82, f)
    Q = [(u0 - .1, back(-1) - .1), (u0 - .1, f), (u1 + .1, f), (u1 + .1, back(1) - .1)]; mould(Q, [(0, 15.36), (.05, 15.40), (.10, 15.50), (.44, 15.56), (.50, 15.60), (.50, 16.06), (.42, 16.10), (-.40, 16.22)], GREY*1.05)
    W2 = W + 1.2; n = 11; o.rosettes(n, .49).lay(f + .50, OCHRE*.75 + GREY*.3, place=lambda a, b: (c - W2/2 + a*W2/(n*.49), 15.83 + b), light=.55, seed=seed)
    for s in (-1, 1):
        L = f + .5 - back(s) - .1; j = max(1, round(L/.49))
        with at(u0 - .60 if s < 0 else u1 + .60, 0, 3 if s < 0 else 1): o.rosettes(j, .49).lay(0, OCHRE*.75 + GREY*.3, place=lambda a, b: ((back(s) + .1 + a*L/(j*.49)) if s < 0 else (-f - .5 + a*L/(j*.49)), 15.83 + b), light=.55)
    with at(c, 0): tower(-2.05, seed)

def bracket(u, d):
    """A snail-shaped console under the cornice."""
    pr = [(0, 14.78)] + [(.20 + .20*cos(a), 15.06 + .24*sin(a)) for a in np.linspace(-2.2, 1.2, 12)] + [(.40, 15.34), (.40, 15.56), (0, 15.56)]
    with at(u, 0, 1): solid([(-d - x if x else -d + .05, z) for x, z in pr], -.15, .15, tone=GREY*.95)
    o.console().lay(d + .395, GREY*1.05, place=lambda a, b: (u + a*.80, 15.13 + b*.92), light=.55); box(u - .18, u + .18, d - .02, d + .46, 15.42, 15.54, tone=GREY*1.1)

def tower(dc, seed):
    """From the cornice up: two boxes of plaster with strings of discs, a copper cushion of scales, a spike. dc: its middle."""
    def ring4(h, f):
        for q in range(4):
            with at(0, -dc, q): f(q, h)
    def walls(h, z0, z1, tone): ring4(h, lambda q, h: stucco.wall(-h, h, z0, z1, h, (), tone, .2))
    loop = lambda h: [(-h, h), (h, h), (h, -h), (-h, -h)]; walls(1.84, 15.5, 17.74, OCHRE*.72)
    with at(0, -dc): mould(loop(1.84), [(0, 17.42), (.035, 17.44), (.035, 17.78), (.07, 17.80), (.07, 18.10), (-.14, 18.18)], OCHRE*.72, closed=True); mould(loop(1.84), [(0, 16.02), (.05, 16.06), (.05, 16.16), (0, 16.2)], OCHRE*.7, closed=True)
    ring4(1.91, lambda q, h: o_beads(h, 17.95, q, seed)); walls(1.72, 18.1, 19.46, OCHRE)
    with at(0, -dc): mould(loop(1.72), [(0, 19.38), (.03, 19.42), (.10, 19.46), (.10, 19.80), (.12, 19.81), (.12, 19.98), (-.40, 20.03)], OCHRE*.8, closed=True)
    ring4(1.82, lambda q, h: o_beads(h, 19.63, q, seed + 1))
    with at(0, -dc): o.cartouche().lay(1.84, OCHRE*.55 + GREY*.3, place=lambda a, b: (a*1.05, 17.27 + b*.87), light=.55, seed=seed)
    k = dict(tone=COPPER, **METAL)
    with at(0, -dc):
        mould(loop(1.0), [(.36, 19.95), (.37, 20.02), (.42, 20.14), (.52, 20.30), (.60, 20.50), (.64, 20.70), (.72, 20.80), (.74, 20.82), (.74, 21.42), (.78, 21.44), (.78, 21.50), (.60, 21.54)], COPPER, closed=True, mat='HeroPaint')
        S = [(1.64, 21.48), (1.665, 21.85), (1.655, 22.2), (1.60, 22.55), (1.49, 22.88), (1.31, 23.20), (1.08, 23.48), (.82, 23.72), (.55, 23.92), (.40, 24.0)]
        for a, b in zip(S[:-1], S[1:]): p.frustum((-a[0], a[0], -a[0], a[0]), a[1], (-b[0], b[0], -b[0], b[0]), b[1], COPPER*.9, 'HeroPaint', top=False)
    ring4(0, lambda q, h: scales(S, seed + q)); ring4(1.74, lambda q, h: [solid([(x - .16, 21.10 - .16), (x + .16, 21.10 - .16), (x + .16, 21.26), (x - .16, 21.26)], h - .02, h + .012, 'HeroPaint', COPPER*1.3) or pyramid(x, 21.10, h + .012) for x in (-1.05, -.35, .35, 1.05)])
    with at(0, -dc):
        for z0, z1, h in ((23.96, 24.10, .46), (24.10, 24.62, .40)): p.frustum((-h, h, -h, h), z0, (-h, h, -h, h), z1, COPPER*1.1, 'HeroPaint')
        mould(loop(.40), [(0, 24.58), (.06, 24.62), (.12, 24.70), (.13, 24.76), (-.30, 24.80)], COPPER*1.2, closed=True, mat='HeroPaint'); ring4_ = [(x, q) for q in range(4) for x in (-.24, 0, .24)]
        turned(0, 0, [(.20, 24.76), (.16, 24.84), (.13, 24.90)] + [(.13 + .19*sin(a), 25.16 - .25*cos(a)) for a in np.linspace(.3, pi - .3, 9)] + [(.14, 25.42), (.24, 25.45), (.24, 25.50), (.15, 25.53)] + [(.10 + .18*sin(a), 25.74 - .20*cos(a)) for a in np.linspace(.3, pi - .4, 8)] + [(.14, 25.96), (.10, 26.02), (.075, 26.2), (.055, 27.75), (.085, 27.82), (.085, 27.87), (.0, 28.40)], 18, False, **k)
    for x, q in ring4_:
        with at(0, -dc, q): rib(disc(x, 24.36, .075, 10), .03, .39, .035, 'HeroPaint', COPPER*1.8, True)

def pyramid(u, z, d): w = .13; V = [(u - w, d, z - w), (u + w, d, z - w), (u + w, d, z + w), (u - w, d, z + w), (u, d + .055, z)]; T = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]; N = [(0, .9, -.4), (.4, .9, 0), (0, .9, .4), (-.4, .9, 0)]; m.put('HeroPaint', [V[i] for t in T for i in t], [n for n in N for _ in range(3)], np.arange(12).reshape(4, 3), np.zeros((12, 2)), COPPER*1.5)
def o_beads(h, z, q, seed): n = round(2*h/.31); p.beads(n, .31).lay(h, OCHRE*.78, place=lambda a, b: (-h + a*2*h/(n*.31), z + b), light=.55, seed=seed + q)

def scales(S, seed):
    """Copper scales in rows on one side of the cushion, each with a round lower edge that stands off a little."""
    r = np.random.default_rng(seed); A = np.array(S); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(A, axis=0).T))]); at_ = lambda t: (np.interp(t, s, A[:, 0]), np.interp(t, s, A[:, 1])); V, N, F, C, row = [], [], [], [], .30; n = int(s[-1]/row)
    for i in range(n):
        t0, t1 = s[-1]*i/n, s[-1]*(i + 1)/n + .05; (h0, z0), (h1, z1) = at_(t0 + .02), at_(min(t1, s[-1])); g = np.array([z1 - z0, h0 - h1]); g /= np.linalg.norm(g); w = .29; k = max(2, round(2*h0/w)); w = 2*h0/k
        for j in range(k):
            c = -h0 + (j + .5)*w; e = [(-.5, .55), (-.5, .25), (-.38, .08), (-.18, .0), (.18, .0), (.38, .08), (.5, .25), (.5, .55)]; T = [(x*w*.98, y*(t1 - t0)) for x, y in e] + [(.5*w*.98, t1 - t0), (-.5*w*.98, t1 - t0)]; b = len(V); L = t1 - t0; up = lambda y: .034*(1 - y/L) + .004; col = COPPER*r.uniform(.8, 1.7)*(1, 1, .98)
            for lift in (1, 0):
                for x, y in T: f = y/L; h = h0 + (h1 - h0)*f; z = z0 + (z1 - z0)*f; q = up(y) if lift else -.01; X = np.clip(c + x*(1 - .0*f), -h - .004, h + .004); V.append((X, h + g[0]*q, z + g[1]*q)); N.append((0, g[0], g[1])); C.append(col)
            m_ = len(T); F += [[b, b + a, b + a + 1] for a in range(1, m_ - 1)]; b2 = len(V)
            for a in range(m_):
                a2 = (a + 1) % m_; d_ = np.array([T[a2][1] - T[a][1], -(T[a2][0] - T[a][0])]); d_ /= max(np.linalg.norm(d_), 1e-9); nn = (d_[0], d_[1]*-g[1], d_[1]*g[0]); V += [V[b + a], V[b + a2], V[b + m_ + a2], V[b + m_ + a]]; N += [nn]*4; C += [col*.8]*4; F += [[b2 + 4*a, b2 + 4*a + 1, b2 + 4*a + 2], [b2 + 4*a, b2 + 4*a + 2, b2 + 4*a + 3]]
    V = np.array(V); m.put('HeroPaint', V, N, F, V[:, [0, 2]]/m.TILE, C)


# --- the great window ---------------------------------------------------------------------------------------------------------------------------------------------
def centre(x0, x1):
    c = MID; z0 = 2.73; C = (c, z0); d = -.15; R = 10.62; a, b = c - 4.36, c + 4.36; top = [tuple(q) for q in arc(C, R, a, b, 36)]; H = [(a, 6.10), (b, 6.10)] + top[::-1]; g = d - .62
    A_ = arc(C, 13.15, x0 - .12, x1 + .12, 14); stucco.wall(x0 - .1, x1 + .1, 6.0, 16.6, d, [H] + [[tuple(q), (q[0], 17.), (r_[0], 17.), tuple(r_)] for q, r_ in zip(A_[:-1], A_[1:])], GREY*1.1, .22); around(H, [(0, -1.0), (0, 0)], d, tone=GREY)
    e = arc(C, R, x0 - .02, x1 + .02, 40); trace(e, [(.04, -.03), (.04, .05), (.42, .09), (.46, .16), (.56, .18), (.58, .12), (.66, .10), (.70, -.03)], d, PALE*.95, caps=False)
    r = 12.0; o.shells(7, 1.27).lay(d + .02, GREY, place=lambda u, v: (c + (r + v)*np.sin(u/r), z0 + (r + v)*np.cos(u/r)), light=.55, dark=.9)
    e = arc(C, 12.66, x0 - .02, x1 + .02, 44); trace(e, [(0, -.05), (.02, .06), (.20, .10), (.24, .16), (.34, .18), (.40, .30), (.42, .66), (.47, .70), (.49, .74), (.60, .76), (.62, .81), (.74, .83), (.77, .86), (.86, .87), (.88, .82), (1.0, .30), (1.02, -.6)], d, OCHRE*1.1 + GREY*.35)
    k = np.linspace(-.36, .36, 62); q = np.stack([c + 12.80*np.sin(k), z0 + 12.80*np.cos(k)], 1); [turned([u], [d + .11], [(.0, z - .085), (.045, z - .05), (.05, z + .02), (.0, z + .08)], 6, False, tone=GREY) for u, z in q if x0 < u < x1]
    # the low wall above it, set back, with its two blocks
    top = np.array(arc(C, 14.05, x0 - .2, x1 + .2, 40)); low = np.stack([top[:, 0], top[:, 1] - 1.6], 1)
    for f, s in ((-.45, 1.), (-1.05, -1.)): V = np.concatenate([np.stack([low[:, 0], np.full(41, f), low[:, 1]], 1), np.stack([top[:, 0], np.full(41, f), top[:, 1]], 1)]); m.put('HeroStone', V, np.tile([0, s, 0], (82, 1)), m.grid_faces(41, 2), V[:, [0, 2]]/m.TILE, OCHRE*.85)
    trace(top, [(-.12, .0), (-.10, .06), (.05, .08), (.08, .04), (.08, -.64), (.05, -.68), (-.10, -.66), (-.12, -.60)], -.45, OCHRE*.8, caps=False)
    for u in (c - 1.80, c + 1.80): z = z0 + sqrt(14.05**2 - 1.8**2); stucco.box(u - .46, u + .46, -1.15, -.36, z - .9, z + .62, OCHRE*.8, .3, back=True); box(u - .52, u + .52, -1.21, -.30, z + .60, z + .74, tone=OCHRE*.9)
    # posts, beam, sill
    posts = (c - 1.76, c + 1.76); w = .42
    for u in posts:
        stucco.box(u - w, u + w, g - .1, d - .22, 6.05, 13.32, GREY*1.2, .2); o.keystone().lay(d - .22, GREY*1.05, place=lambda a, b, u=u: (u + a, 12.02 + b*.98), light=.55)
    stucco.box(a, b, g - .1, d - .20, 9.96, 10.82, GREY, .25, sides=(False, False), foot=True); n = 14; o.wave(n).lay(d - .20, GREY*1.05, place=lambda q, v: (a + .03 + q*(b - a - .06)/(n*.62), 10.40 + v), light=.55); mould([(a, d - .20), (b, d - .20)], [(0, 9.94), (.05, 9.97), (.05, 10.04), (0, 10.07)], GREY*1.1, caps=False); mould([(a, d - .20), (b, d - .20)], [(0, 10.72), (.08, 10.76), (.08, 10.86), (-.5, 10.92)], PALE*1.1, caps=False)
    for i, (l, r_, k) in enumerate(((a + .28, posts[0] - w, 4), (posts[0] + w, posts[1] - w, 5), (posts[1] + w, b - .28, 4))):
        p.sash(l, r_, 6.12, 9.98, g + .02, k, (), transom=8.42, tone=WOOD*1.35); q = [(l, 10.86), (r_, 10.86)] + [tuple(t) for t in arc(C, R - .12, l, r_, 12)[::-1]]; m.window(q, g + .02, cols=[(j + 1)/k for j in range(k - 1)], bars=(.24,), frame=.08, sash=.05, wood=WOOD*1.35, kind=(0, 1, 2, 3, 8, 9, 11, 16, 19)); s = (r_ - l - .16)/k
        for j in range(k): u = l + .08 + (j + .5)*s; p.ring(u, z0 + sqrt((R - .20)**2 - (u - c)**2) - s/2 - (.02 + .06*abs(u - c)/4), s/2 - .01, g + .03, .030, WOOD*1.35)
        rib([tuple(t) for t in arc(C, R - .20, l, r_, 12)], .05, g - .03, .06, 'HeroWood', WOOD*1.35)
    for l, r_ in ((a, a + .30), (b - .30, b)): stucco.box(l, r_, g - .1, g + .14, 6.05, 13.2, PALE, .3, sides=(True, True))
    stucco.wall(a - .05, b + .05, 6.0, 13.4, g - .09, (), DARK*.4, 1.)


# --- porch, balcony, ramps ------------------------------------------------------------------------------------------------------------------------------------------
PX = (-3.92, -1.15, 2.42, 5.23); PW = .73; PF = 5.40; FLOOR = .76                                                   # left edges of the pillars, their width, their front (d), the floor
def porch(x0, x1):
    back = -.72; k = dict(look=p.granite_look, mat='HeroGranite', bevel=.004, sink=.004, length=(.45, .8), low=.28, high=.42); from finestone import wall as fine
    # the wall with three doors: granite between them, plaster beam above
    doors = [(x0 + .62, MID - 1.88, 2), (MID - 1.14, MID + 1.14, 3), (MID + 1.88, x1 - .62, 2)]; edges = [x0] + [e for a, b, _ in doors for e in (a, b)] + [x1]
    for i, (a, b) in enumerate(zip(edges[::2], edges[1::2])):
        fine(a, b, .3, 5.02, back, seed=70 + i, **k)
        for u, q, on in ((a, 3, i > 0), (b, 1, i < 3)):
            if on:
                with at(u, 0, q): fine(*((back - .42, back) if q == 3 else (-back, -back + .42)), .3, 5.02, 0., seed=80 + i, **k)
    for a, b, n in doors: p.door(a - .02, b + .02, FLOOR, 5.02, back - .34, n, 2 if n == 2 else 2, DOOR*(1.25 if n == 3 else 1.1))
    stucco.wall(x0, x1, 5.0, 6.1, back, (), PALE, .3); m.under([(x0, x1)], back - .45, back, 5.0, tone=PALE*.8); mould([(x0, back), (x1, back)], [(0, 4.98), (.05, 5.01), (.05, 5.10), (0, 5.14)], PALE*1.2, caps=False)
    # floor, steps
    m.slab(x0 - .02, x1 + .02, back - .5, .15, FLOOR, mat='HeroGranite', size=.6, tint=GRANITE*1.5/m.TRIM); m.slab(PX[0] - .02, PX[3] + PW + .02, .1, PF + .04, FLOOR + .002, mat='HeroGranite', size=.6, tint=GRANITE*1.5/m.TRIM); L, R = PX[0] - .02, PX[3] + PW + .02
    for i in range(5):
        z1 = FLOOR - i*.152; a, b, f = L + .30 - .34*(i + .0), R - .30 + .34*(i + .0), PF + .38*(i + 1) + .02
        if i == 0: a, b = L, R
        xs = [a]
        while xs[-1] < b: xs.append(xs[-1] + rng.uniform(1.1, 1.9))
        xs = np.array(xs); xs = a + (xs - a)*(b - a)/(xs[-1] - a); zl = -3. if i == 4 else z1 - .30
        for u, v in zip(xs[:-1], xs[1:]): box(u + .002, v - .002, PF - .3, f, zl, z1, mat='HeroStep', tone=STEPS*rng.uniform(.82, 1.12), bevel=.018)
    # pillars
    for i, u in enumerate(PX):
        f = PF; c = u + PW/2
        for q in range(4):
            with at(c, -(f - PW/2), q): fine(-PW/2, PW/2, .5, 4.52, PW/2, seed=90 + 4*i + q, **{**k, 'length': (.7, .75), 'low': .30, 'high': .36}); stucco.wall(-.36, .36, 4.5, 5.28, .36, (), GREY*.9, .3); o.capital().lay(.36 - .012*(q % 2), PALE*.85, place=lambda a, b, q=q: (a*(1 + .10*b/.8), 4.50 + b*.98 + .004*(q % 2)), light=.55, seed=i*4 + q)
        with at(c, -(f - PW/2)): mould([(-.36, .36), (.36, .36), (.36, -.36), (-.36, -.36)], [(0, 4.46), (.035, 4.48), (.035, 4.54), (0, 4.57)], PALE*.9, closed=True); mould([(-.40, .40), (.40, .40), (.40, -.40), (-.40, -.40)], [(-.05, 5.24), (.06, 5.26), (.10, 5.32), (.10, 5.40), (-.2, 5.42)], PALE, closed=True)
        # a poster in a plain frame on each pillar: drawings of our own
        A, B, z0, z1 = c - .56, c + .56, .86, 3.30; e = f + .10; box(A - .035, B + .035, f - .01, e, z0 - .035, z1 + .035, tone=IRON*2, **METAL); m.put('HeroPoster', [(A, e + .006, z0), (B, e + .006, z0), (B, e + .006, z1), (A, e + .006, z1)], [(0, 1, 0)]*4, m.quads(1), [(i/4, 0), ((i + 1)/4, 0), ((i + 1)/4, 1), (i/4, 1)], (1, 1, 1)); around(rect(c, 1.12, z0, z1), [(0, 0), (0, .02), (.035, .02), (.035, 0)], e, 'HeroPaint', skip_foot=False, tone=IRON*2.5)
    # slab, balustrade
    l, r, f = PX[0] - .30, PX[3] + PW + .30, PF + .26; m.slab(l + .02, r - .02, -.75, f - .02, 5.40, up=False, size=1.4, tint=PALE*1.5/m.TRIM); m.slab(l + .05, r - .05, -.80, f - .05, 6.12, mat='HeroStep', size=.8, tint=BAND/m.TRIM); q = [(l, .05), (l, f), (r, f), (r, .05)]; K = dict(caps=False)
    mould(q, [(-.02, 5.40), (.0, 5.40), (.03, 5.48), (.03, 5.56), (.10, 5.62), (.14, 5.70), (.14, 5.74), (.10, 5.77), (.10, 6.03), (.17, 6.06), (.19, 6.12), (.19, 6.18), (.06, 6.22), (-.40, 6.225)], PALE*.95, **K)
    n = round((r - l + .2)/.17); o.lattice(n).lay(f + .10, PALE*1.05, place=lambda a, b: (l - .10 + a*(r - l + .2)/(n*.17), 5.90 + b), light=.55); L_ = f + .1 - .1; j = round(L_/.17)
    for s in (-1, 1):
        with at(l - .10 if s < 0 else r + .10, 0, 3 if s < 0 else 1): o.lattice(j).lay(0, PALE*1.05, place=lambda a, b: ((.10 if s < 0 else -f - .10) + a*L_/(j*.17), 5.90 + b), light=.55)
    e = f - .16; a, b = l + .22, r - .22; n = 20; hw = .27
    for u in (a, b):
        stucco.box(u - hw, u + hw, e - 2*hw + .06, e + .06, 6.2, 7.06, PALE*.95, .3, back=True)
        for k_ in range(4):
            with at(u, -(e - hw + .06), k_): around(rect(0, .30, 6.35, 6.93), [(0, .0), (0, .018), (.03, .02), (.045, 0)], hw, skip_foot=False, tone=PALE)
        with at(u, -(e - hw + .06)): mould([(-hw, hw), (hw, hw), (hw, -hw), (-hw, -hw)], [(0, 7.0), (.05, 7.03), (.07, 7.08), (.07, 7.15), (-.27, 7.20)], PALE*1.05, closed=True); p.rail_lamp(0, 0, 7.18)
    for u0, u1, dd, turn in ((a + hw, b - hw, e - hw + .06, 0),):
        box(u0 - .02, u1 + .02, dd - .13, dd + .13, 6.20, 6.30, tone=PALE*1.05); box(u0 - .02, u1 + .02, dd - .15, dd + .15, 6.94, 7.08, tone=PALE*1.1, bevel=.02); p.balusters(u0 + (np.arange(n) + .5)*(u1 - u0)/n, np.full(n, dd), 6.295)
    for u in (a, b):
        box(u - .13, u + .13, .08, e - .45, 6.20, 6.30, tone=PALE*1.05); box(u - .15, u + .15, .08, e - .45, 6.94, 7.08, tone=PALE*1.1, bevel=.02); k_ = 10; p.balusters(np.full(k_, u), .16 + (np.arange(k_) + .5)*(e - .62)/k_, 6.295)
    # ceiling: a border and three round flowers with their lamps
    for x, y, w in ((l + .35, 0, 0),): around([(l + .55, 0), (r - .55, 0), (r - .55, 1), (l + .55, 1)], [(0, 0), (.001, .0)], -5., skip_foot=False, tone=PALE)
    for u in (MID - 2.6, MID, MID + 2.6): turned(u, 2.6, [(.62, 5.41), (.60, 5.36), (.50, 5.33), (.46, 5.36), (.36, 5.35), (.28, 5.31), (.0, 5.30)][::-1], 28, False, tone=OCHRE*.9); turned(u, 2.6, [(.0, 5.23), (.12, 5.25), (.17, 5.31), (.17, 5.33)], 16, False, tone=(.7, .7, .66), mat='HeroGlow'); [turned([u + .53*cos(w)], [2.6 + .53*sin(w)], [(.0, 5.30), (.06, 5.32), (.07, 5.36)], 6, False, tone=OCHRE) for w in np.linspace(0, tau, 16, endpoint=False)]
    for a_, b_, c_, d_ in ((l + .4, r - .4, .15, .33), (l + .4, r - .4, PF - .85, PF - .73)): box(a_, b_, c_, d_, 5.30, 5.42, tone=PALE*1.3)

CURVE = np.array([(-3.95, -31.42), (-7.9, -31.30), (-10.55, -33.12)])                                                # the wall beside the ramp: from the pillar out to the lamp
def ramps():
    n = 26; t = np.linspace(0, 1, n + 1)[:, None]; W = CURVE[0]*(1 - t)**2 + CURVE[1]*2*t*(1 - t) + CURVE[2]*t*t; T = np.gradient(W, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1); N = N if N[5, 1] < 0 else -N; out, inn = W + N*.21, W - N*.21; h = 1.20 - (1.20 - .74)*np.linspace(0, 1, n + 1)**1.15; X0, X1 = -9.95, -4.0
    floor = lambda x: np.clip((x - X0)/(X1 - X0), 0, 1)*FLOOR + .012
    for s in (1, -1):
        F = lambda P: np.stack([P[..., 0] if s > 0 else 2*MID - .10 - P[..., 0], -P[..., 1], P[..., 2]], -1)                           # to local (u, d, z) of a frame that looks to the front, zero at y = 0
        def sheet(A, B, ups, tone, mat='HeroGranite', cells=None):
            V = np.concatenate([A, B]); k = len(A); q = m.grid_faces(k, 2); g = np.asarray(ups, float); NN = np.tile(g, (2, 1)) if g.ndim == 2 else np.tile(g, (2*k, 1)); NN = np.stack([NN[:, 0]*(1 if s > 0 else -1), -NN[:, 1], NN[:, 2]], 1); m.put(mat, F(V), NN, q, np.stack([V[:, 0] + V[:, 1]*.3, V[:, 2] + V[:, 1]], 1)/m.TILE, tone)
        lift = lambda P, z: np.concatenate([P, np.broadcast_to(np.asarray(z, float), (len(P),))[:, None]], 1); NO = np.concatenate([N, np.zeros((n + 1, 1))], 1)
        for i in range(0, n, 1):
            c = GRANITE*rng.uniform(.88, 1.22); sl = slice(i, i + 2); sheet(lift(out[sl], -3.), lift(out[sl], h[sl] - .30), NO[sl], c); sheet(lift(out[sl] + N[sl]*.02, h[sl] - .27), lift(out[sl] + N[sl]*.02, h[sl] - .06), NO[sl], c*1.15); sheet(lift(out[sl], h[sl] - .30), lift(out[sl] + N[sl]*.02, h[sl] - .27), NO[sl]*.7 - [0, 0, .7], c*.8); sheet(lift(out[sl] + N[sl]*.02, h[sl] - .06), lift(out[sl] - N[sl]*.02, h[sl]), NO[sl]*.7 + [0, 0, .7], c*1.3)
            sheet(lift(out[sl] - N[sl]*.02, h[sl]), lift(inn[sl] + N[sl]*.02, h[sl]), (0, 0, 1.), c*1.35); sheet(lift(inn[sl] + N[sl]*.02, h[sl]), lift(inn[sl], h[sl] - .03), -NO[sl]*.7 + [0, 0, .7], c*1.2); sheet(lift(inn[sl], h[sl] - .03), lift(inn[sl], -3.), -NO[sl], c)
        # the way up: dark slabs with a white band along both sides and across the foot
        xs = np.concatenate([[X0, X0 + .22], np.linspace(X0 + .9, X1 + .1, 12)]); yi = np.interp(xs, inn[::-1, 0], inn[::-1, 1]); yb = np.full(len(xs), YF - .10); yi = np.where(xs < inn[-1, 0], inn[-1, 1], yi) + 0
        rows_ = [yb, yb - .42, yb - .64] + [yb - .64 + (yi + .62 - yb + .64)*f for f in (.25, .5, .75, 1.)] + [yi + .38, yi - .05]
        for r_ in range(len(rows_) - 1):
            for i in range(len(xs) - 1):
                white = r_ in (1, 7 - 0) and xs[i] >= X0 or (i == 0 and 1 <= r_ <= 7); P = np.array([(xs[i], rows_[r_][i]), (xs[i + 1], rows_[r_][i + 1])]); Q = np.array([(xs[i], rows_[r_ + 1][i]), (xs[i + 1], rows_[r_ + 1][i + 1])]); z = floor(xs[i:i + 2]); sheet(lift(P, z), lift(Q, z), (-.12, 0, .99), (MARBLE if white else GRANITE*1.5)*rng.uniform(.85, 1.12), 'HeroGranite')
        e_ = xs[-1]; A = np.array([(e_, yb[-1]), (e_, yi[-1] - .05)]); sheet(lift(A, FLOOR - .1), lift(A, FLOOR + .012), (1., 0, 0), GRANITE*1.4)
        for j_, g_ in ((0, -1), (-1, 1)): sheet(lift(np.stack([out[j_], inn[j_]]), -3.), lift(np.stack([out[j_], inn[j_]]), h[j_] - .02), tuple(T[j_]*g_) + (0.,), GRANITE)
        A = np.array([(X0, yb[0]), (X0, yi[0] - .45)]); sheet(lift(A, -3.), lift(A, .012), (-1., 0, 0), GRANITE)
        # the lamp's block, turned to the corner, and the lamp
        cx, cy = -10.80, -33.60; ang = np.radians(31)*(1 if s > 0 else -1); u, d = (cx if s > 0 else 2*MID - .10 - cx), -cy
        boxes([(u, d, -1.12)], (1.04, 1.04, 3.78), 'HeroGranite', GRANITE*1.1, .012, turn=ang*-1); boxes([(u, d, .845)], (.90, .90, .19), 'HeroStone', LAMPSTONE, .02, turn=ang*-1); boxes([(u, d, .66)], (1.08, 1.08, .06), 'HeroGranite', GRANITE*1.2, .01, turn=ang*-1); p.candelabrum(u, d, .94, -ang)
LAMPSTONE = np.array([.42, .35, .26])


# --- sides, back, roof ----------------------------------------------------------------------------------------------------------------------------------------------------
EAVES = [(0, TOP - .4), (.05, TOP - .36), (.10, TOP - .1), (.10, TOP + .02), (-.45, TOP + .09)]
def side(q, seed):
    """The side walls. Behind the first carved bay they are plain, light plaster with buttresses and slits, as the winter photograph shows; how the slits go on towards the back is a guess."""
    s = 1 if q == 1 else -1; f = lambda y: y*s                                            # along the wall: u to the right seen from outside
    with at(s*XS, 0, q):
        P = [(-26.30, -24.92), (-23.08, -21.70)]; a, b = [tuple(sorted(map(f, x))) for x in P]; corner_left = s > 0
        masked_pier(*a, 0 if s > 0 else .12, .12 if s > 0 else 0, seed, iron=False); masked_pier(*b, .12 if s > 0 else .5, .5 if s > 0 else .12, seed + 1, iron=False); bay_narrow(*sorted((f(-24.92), f(-23.08))), -.12, seed + 2, True)
        l, r = sorted((f(-26.30), f(-21.70))); n = 5; p.base(l, r, 0., -.5, [f(-26.30 + .55 + .87*k) for k in range(n)], seed + 3, left=s < 0, right=s > 0);
        d = -.24; ys = np.arange(-19.2, 26., 4.55); H = [rect(f(y + 2.27), .62, z0, z1) for y in ys[:-1] for z0, z1 in ((3.6, 5.6), (8.2, 11.4))]; l, r = sorted((f(-21.8), f(YB))); stucco.wall(l, r, 1.1, TOP, d, H, CREAM, .33)
        for i, h in enumerate(H): around(h, [(0, -.32), (0, 0)], d, skip_foot=False, tone=CREAM*.8); m.window(h, d - .24, cols=(.5,), bars=(.33, .66), frame=.07, wood=OLDWOOD*.8, kind=(0, 1, 2, 7, 15, 23)); box(h[0][0] - .06, h[1][0] + .06, d - .05, d + .07, h[0][1] - .09, h[0][1] - .004, tone=CREAM*.8)
        for y in ys: u = f(y); stucco.box(u - .45, u + .45, d - .02, d + .26, 1.1, TOP - .35, CREAM*1.05, .32); p.frustum((u - .45, u + .45, d, d + .26), TOP - .35, (u - .45, u + .45, d - .01, d), TOP - .08, CREAM*.7, top=False)
        stucco.wall(l - (0 if s > 0 else .12), r + (.12 if s > 0 else 0), -3., 1.1, d + .20, (), GREY*1.3, .5); m.under([(l, r)], d, d + .20, 1.1, True, tone=GREY)
        for y in ys: u = f(y); stucco.box(u - .47, u + .47, d + .1, d + .32, -3., 1.16, GREY*1.35, .5)
        for y in ys[1::3]: drain = f(y + .75); tube([(drain, d + .28, .3), (drain, d + .28, 1.2), (drain, d + .09, 1.4), (drain, d + .09, TOP - .5)], .06, 8, tone=GREY*1.6, **METAL)
        mould([(l, d), (r, d)], EAVES, CREAM*.7, mitre=-1); a_, b_ = sorted((f(-26.30), f(-21.70))); mould([(a_, -.12), (b_, -.12)], [(-.02, TOP - .04), (.06, TOP - .02), (.06, TOP + .004), (-.54, TOP + .012)], np.array([.30, .29, .28]), mat='HeroPaint')


def back():
    with at(0, YB, 2):
        d = 0.; w = XS - .24; H = [rect(0, 4.2, .9, 6.6)] + [rect(u, 1.1, z, z + 1.9) for u in (-13.5, -9.8, -6.1, 6.1, 9.8, 13.5) for z in (3.2, 7.0, 10.8)]; stucco.wall(-w, w, 1.08, TOP, d, H, CREAM*.95, .35); stucco.box(-w - .20, -2.106, d - .02, d + .12, -3., 1.094, GREY*1.3, .5, sides=(False, True)); stucco.box(2.106, w + .20, d - .02, d + .12, -3., 1.094, GREY*1.3, .5, sides=(True, False))
        for i, h in enumerate(H[1:]): around(h, [(0, -.3), (0, 0)], d, skip_foot=False, tone=CREAM*.8); m.window(h, d - .2, cols=(.5,), bars=(.7,), frame=.07, wood=OLDWOOD*.8); box(h[0][0] - .08, h[1][0] + .08, d - .05, d + .09, h[0][1] - .09, h[0][1] - .004, tone=CREAM*.8)
        around(H[0], [(0, -.5), (0, 0)], d, skip_foot=False, tone=CREAM*.7); flat(rect(0, 4.3, .85, 6.65), d - .42, 'HeroPaint', IRON*4); [box(x - .04, x + .04, d - .45, d - .36, .88, 6.6, tone=IRON*3, **METAL) for x in (-2.05, -1.05, 0, 1.05, 2.05)]; box(-2.3, 2.3, d - .05, d + 0.11, -3., .894, tone=GREY*1.2)
        for u in (-w + .45, -11.6, -7.9, -4.2, 4.2, 7.9, 11.6, w - .45): stucco.box(u - .4, u + .4, d - .02, d + .10, 1.085, TOP - .3, CREAM, .35)
        mould([(-w, d), (w, d)], EAVES, CREAM*.75, caps=False, mitre=-1)

def roof():
    """Behind the walls: a hipped iron roof over the hall, the stage house behind it, low roofs at its sides. Nothing on Commons shows it from above, so only its height over the street is sure."""
    k = dict(mat='HeroRoof'); T = np.array([.40, .39, .375]); f = XS - .50; y0, y1 = YF + .76, YB - .3
    def face(V, up=(0, 0, 1.)): V = np.array(V, float); n = np.cross(V[1] - V[0], V[2] - V[0]); n = n/np.linalg.norm(n); n = n if n@np.array(up) > 0 else -n; e = V[1] - V[0]; e = e/np.linalg.norm(e); g = np.cross(n, e); P = V - V[0]; m.put('HeroRoof', V*(1, -1, 1), np.tile(n*(1, -1, 1), (len(V), 1)), [[0, i, i + 1] for i in range(1, len(V) - 1)], np.stack([P@e, P@g], 1)/2.4, T)
    e = 15.72; rz = 18.6; a, b = y0 + 8.5, 0.3                                              # eaves, ridge of the hall
    face([(-f, y0, e), (f, y0, e), (3., a, rz), (-3., a, rz)]); hh = e + (f - 11.9)/(f - 3.)*(rz - e); face([(-f, y0, e), (-3., a, rz), (-3., b, rz), (-11.9, b, hh), (-f, b, e)]); face([(f, y0, e), (f, b, e), (11.9, b, hh), (3., b, rz), (3., a, rz)]); face([(-3., a, rz), (3., a, rz), (3., b, rz), (-3., b, rz)])
    h = e + (f - 11.9)/(f - 3.)*(rz - e); face([(-f, b, e), (-11.9, b, h), (-11.9, 18.2, h), (-f, y1, e)]); face([(f, b, e), (f, y1, e), (11.9, 18.2, h), (11.9, b, h)]); face([(-f, y1, e), (-11.9, 18.2, h), (11.9, 18.2, h), (f, y1, e)])
    for x in (-1, 1):                                                                        # inner sides of the parapets
        with at(x*f, 0, 3 if x > 0 else 1): stucco.wall(*sorted((-y0*x*-1, -y1*x*-1)) if False else (-y1, -y0) if x > 0 else (y0, y1), 15.4, TOP + .07, 0., (), CREAM*.7, 1.)
    with at(0, y0, 2): stucco.wall(-f, f, 15.4, TOP + .008, 0., (), OCHRE*.8, 1.)
    with at(0, YF): stucco.wall(-f, f, 15.3, TOP + .006, -.60, (), OCHRE*.8, 1.)
    with at(0, YF): m.under([(-f, f)], -.76, -.60, TOP + .006, True, tone=OCHRE*.8)                                    # closes the parapet from above
    for x in (-1, 1):
        with at(x*(f + .012), 0, 1 if x > 0 else 3): stucco.wall(*sorted((x*(y0 + .01), x*-21.6)), TOP - .06, TOP + .07, 0., (), CREAM*.7, 1.); m.under([tuple(sorted((x*(y0 + .01), x*-21.6)))], -.012, 0., TOP + .07, True, tone=CREAM*.7)      # and its outer side above the ledge, near the front
    with at(0, y1, 0): stucco.wall(-f, f, 15.4, TOP + .07, 0., (), CREAM*.7, 1.)
    zt = 21.5
    for q, w, c in ((0, 11.95, .2), (1, 9., 11.95), (2, 11.95, 18.2), (3, 9., 11.95)):       # the stage house
        with (at(0, .2) if q == 0 else at(0, 18.2, 2) if q == 2 else at(11.95 if q == 1 else -11.95, 9.2, q)):
            stucco.wall(-w, w, 15.0, zt, 0., (), CREAM*.92, .5); n = 6 if q % 2 == 0 else 4
            for i in range(n + 1): u = -w + .35 + i*(2*w - .7)/n; stucco.box(u - .35, u + .35, -.05, .12, 15.0, zt - .3, CREAM, .6)
    with at(0, 9.2): mould([(-11.95, 9.), (11.95, 9.), (11.95, -9.), (-11.95, -9.)], [(0, zt - .45), (.05, zt - .40), (.18, zt - .2), (.25, zt - .15), (.25, zt), (-.5, zt + .06)], CREAM*.85, closed=True)
    face([(-11.8, .35, zt), (11.8, .35, zt), (7., 9.2, 22.67), (-7., 9.2, 22.67)]); face([(-11.8, 18.05, zt), (-7., 9.2, 22.67), (7., 9.2, 22.67), (11.8, 18.05, zt)]); face([(-11.8, .35, zt), (-7., 9.2, 22.67), (-11.8, 18.05, zt)]); face([(11.8, .35, zt), (11.8, 18.05, zt), (7., 9.2, 22.67)])
    for x, y in ((-6., -9.), (6., -9.), (0., -14.5)): turned(x, -y, [(.42, 16.4), (.42, 19.0), (.55, 19.05), (.55, 19.15), (.0, 19.55)], 14, False, tone=T*.8, **METAL)
    # tin on the front parapet
    with at(0, YF): [mould([(a, -.12), (b, -.12)], [(-.02, TOP - .04), (.06, TOP - .02), (.06, TOP + .004), (-.54, TOP + .012)], np.array([.30, .29, .28]), caps=False, mat='HeroPaint') for a, b in ((-15.95, -12.05), (-10.44, -7.98), (10.22, 12.64), (14.10, 15.92))]


def front():
    with at(0, YF):
        L = [(-17.29, -15.93), (-12.05, -10.42)]; R = [(12.62, 14.10), (15.92, 17.29)]
        p.base(-17.29, -10.42, 0., -.5, [-16.55 + .80*k for k in range(8)], 11, left=False); masked_pier(*L[0], 0, .12, 21); masked_pier(*L[1], .12, .30, 22); bay_wide(L[0][1], L[1][0], -.12, 23)
        p.base(12.62, 17.29, 0., -.5, [13.62 + .80*k for k in range(4)], 12, right=False); masked_pier(*R[0], .30, .12, 24); masked_pier(*R[1], .12, 0, 25); bay_narrow(R[0][1], R[1][0], -.12, 26)
        bay_door(-10.42, -8.0, -.22, -9.28, 31, 1); bay_door(10.24, 12.62, -.22, 11.46, 32, -1); drainpipe(-8.16, -.06, 2.05, 14.7); drainpipe(10.40, -.06, 2.05, 14.7)
        pylon(-8.0, -3.78, 41, 1); pylon(6.02, 10.24, 42, -1); centre(-3.78, 6.02); porch(-3.78, 6.02)
    with at(0, 0): ramps()

PARTS = dict(front=front, left=lambda: side(3, 51), right=lambda: side(1, 61), back=back, roof=roof, gates=gates.gates)
def build(only=None):
    for k, f in PARTS.items():
        if not only or k in only: f()


def hull():
    gates.hull()
    B = m.hull_box; B(-17.40, 17.40, -26.42, 26.56, -3., 15.9); B(-11.95, 11.95, .2, 18.2, 15.9, 22.); [B(c - 1.9, c + 1.9, -26.6, -22.6, 15.9, 24.) for c in (-5.89, 8.13)]; [B(*sorted((k*16.6, k*17.68)), -26.8, -24.8, 11., 15.5) for k in (-1, 1)]          # the carving on the corners
    B(PX[0], PX[3] + PW, -31.74, -26.42, -3., FLOOR); [B(u, u + PW, -31.70, -30.97, FLOOR, 5.4) for u in PX]; B(PX[0] - .4, PX[3] + PW + .4, -32.1, -26.42, 5.4, 7.1)
    m.hull_prism([(-5.5, -33.64), (7.5, -33.64), (7.5, -31.74), (-5.5, -31.74)], -3., [.05, .05, FLOOR, FLOOR])
    for s in (1, -1):
        X = lambda x: x if s > 0 else 2*MID - .10 - x; m.hull_prism([(X(-9.95), -31.6), (X(PX[0]), -31.6), (X(PX[0]), -26.42), (X(-9.95), -26.42)], -3., [.02, FLOOR, FLOOR, .02])
        for a, b in (((-3.95, -31.42), (-7.4, -31.62)), ((-7.4, -31.62), (-10.4, -33.0))): a, b = np.array(a), np.array(b); t = (b - a)/np.linalg.norm(b - a); n = np.array([-t[1], t[0]])*.26; q = [a + n, b + n, b - n, a - n]; m.hull_prism([(X(x), y) for x, y in q], -3., 1.0)
        c, w = np.array([-10.80, -33.60]), .74; m.hull_prism([(X(c[0] + w*cos(v)), c[1] + w*sin(v)) for v in np.radians([31 + 45 + 90*i for i in range(4)])], -3., 5.)
