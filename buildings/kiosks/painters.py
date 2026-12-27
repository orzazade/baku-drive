"""The painters' stands on Fountains Square: small huts of brown slats with a carved lattice of stars on top, canvases outside and inside, on a low wooden floor.

The front (-Y) is the wall of pictures towards the walkers. The hut is open at one end (+X or -X). Photo: README.md."""
from parts import *

SLAT, BOARD, DARK, CROWN = '93654f', '73503f', '46332a', 'b48f73'
A, D, H0, H1 = .76, 1.42, .13, 2.08      # half width, depth, floor, top of the walls


def slats(p, x0, y0, x1, y1, n=25, tint=SLAT, z0=H0, z1=H1):
    """A wall of overlapping boards between two points; outside is to the right when one walks from the first to the second."""
    d = np.array([x1 - x0, y1 - y0]); L = np.linalg.norm(d); h = (z1 - z0)/n
    with p.at(z=degrees(atan2(d[1], d[0])), at=(x0, y0, 0)):
        p.box('KioskWood', (0, .016, z0 - .01), (L, .034, z1 + .01), DARK)
        for i in range(n): z = z0 + i*h; c = np.minimum(lin(tint)*p.r.uniform(.72, 1.18), 1); q = p.r.uniform(0, .003); p.prism('KioskWood', [(-.012 - q, z), (.020, z + .004), (.020, z + h + .010), (-.001 - q, z + h - .002)], .004, L - .004, 'x', c)


def lattice(p, x0, y0, x1, y1, z0, z1, rows=2):
    """The crown: stars of two squares each, joined by short bars, in a frame."""
    d = np.array([x1 - x0, y1 - y0]); L = np.linalg.norm(d); s = (z1 - z0 - .03)/rows; n = int(round(L/s)); w = L/n; W = 'KioskWood'
    with p.at(z=degrees(atan2(d[1], d[0])), at=(x0, y0, 0)):
        for z in (z0, z1 - .022): p.box(W, (-.01, -.016, z), (L + .01, .016, z + .022), CROWN)
        for x in (-.012, L - .012): p.box(W, (x, -.018, z0 + .01), (x + .024, .018, z1 - .006), CROWN)
        b = .0085
        for i in range(n):
            for j in range(rows):
                cx, cz = (i + .5)*w, z0 + .015 + (j + .5)*s; R = s*.40; c = np.minimum(lin(CROWN)*p.r.uniform(.8, 1.15), 1)
                for q in range(2):
                    P = [np.array([cx + R*cos(k*pi/2 + pi/4 + q*pi/4), .0012*(2*q - 1)*2, cz + R*sin(k*pi/2 + pi/4 + q*pi/4)]) for k in range(4)]
                    for k in range(4): u, v = P[k], P[(k + 1) % 4]; e = (v - u)/np.linalg.norm(v - u)*b*.4; o = np.array([0, .0011*(k % 2), 0]); p.bar(W, u - e + o, v + e + o, b*1.5, .020, c)
                if i < n - 1: p.bar(W, (cx + R*.90, 0, cz), (cx + w - R*.90, 0, cz), b*1.4, .013, c)
                if j < rows - 1: p.bar(W, (cx, 0, cz + R*.90), (cx, 0, cz + s - R*.90), b*1.4, .013, c)


def canvas(p, x, z, w, h, n, y=-.018, frame=None, lean=None):
    """One picture: (x, z) is its middle, n which one; hung a little crooked."""
    u = art.cell('canvas', n, 5.); k = w/h; r = p.r
    if k < 1: m = (u[2] - u[0])*(1 - k)/2; u = (u[0] + m, u[1], u[2] - m, u[3])
    else: m = (u[3] - u[1])*(1 - 1/k)/2; u = (u[0], u[1] + m, u[2], u[3] - m)
    a = r.uniform(-2.2, 2.2)
    with p.at(y=a, x=-(r.uniform(1, 3) if lean is None else lean), at=(x, y, z)):
        p.box('KioskCanvas', (-w/2, -.024, -h/2), (w/2, .0, h/2), 'e6dfd0', faces={'y': (u, None, 'ffffff')})
        if frame: p.frame('KioskWood', -w/2 - .025, -h/2 - .025, w/2 + .025, h/2 + .025, -.034, .036, .032, frame)


def hut(name, m, shut=False, seed=1, first=0):
    """m = 1: open towards +X, -1: towards -X."""
    p = Kiosk(name, 'Painters\' stand on Fountains Square, ' + ('shut for the night' if shut else 'open to the ' + ('right' if m > 0 else 'left')), limit=25000, seed=seed); p.glass = []; p.about = dict(sign=False); art.layout('painters'); W = 'KioskWood'; r = p.r; X = lambda a, b: sorted((m*a, m*b))
    # floor: boards on two beams, longer than the hut on the open side
    a, b = X(-.98, 1.42)
    for y in (.02, .70, D - .08): p.box(W, (a + .02, y, -.05), (b - .02, y + .07, .085), DARK)
    n = 12; h = (D + .10)/n
    for i in range(n): y = -.06 + i*h; c = np.minimum(lin('7f6350')*r.uniform(.75, 1.15), 1); p.box(W, (a + r.uniform(0, .012), y, .080), (b - r.uniform(0, .012), y + h - .006, .118 + r.uniform(0, .004)), c)
    # walls: corner posts, slats, plain boards inside
    for x in (-A, A - .06):
        for y in (0, D - .06): p.box(W, (x, y, .10), (x + .06, y + .06, 2.12), BOARD)
    slats(p, -A + .05, .02, A - .05, .02, 21, BOARD); slats(p, A - .05, D - .02, -A + .05, D - .02)
    if m > 0: slats(p, -A + .02, D - .05, -A + .02, .05)
    else: slats(p, A - .02, .05, A - .02, D - .05)
    if shut:
        if m > 0: slats(p, A - .02, .05, A - .02, D - .05)
        else: slats(p, -A + .02, D - .05, -A + .02, .05)
        x0, x1 = X(A - .005, A + .022); p.box(W, (x0, D/2 - .03, H0 + .02), (x1, D/2 + .03, H1), BOARD); x0, x1 = X(A + .01, A + .045); p.box('KioskMetal', (x0, D/2 - .09, 1.08), (x1, D/2 + .09, 1.12), 'b9bab4'); p.box('KioskMetal', (x0, D/2 - .03, 1.00), (X(0, A + .05)[1] if m > 0 else x1, D/2 + .03, 1.075), 'b08a3a', bevel=.005)
    # roof board, band under the crown, crown
    p.box(W, (-A + .02, .02, 2.055), (A - .02, D - .02, 2.095), '4a3a30'); p.belt(W, [(-.03, 2.05), (.022, 2.06), (.034, 2.085), (.034, 2.115), (.012, 2.128), (-.03, 2.13)], -A, 0, A, D, CROWN)
    for q in ((-A + .01, .012, A - .01, .012), (A - .012, .01, A - .012, D - .01), (A - .01, D - .012, -A + .01, D - .012), (-A + .012, D - .01, -A + .012, .01)): lattice(p, *q, 2.122, 2.385)
    # lamp under the roof and its cable
    p.rod('KioskMetal', [(0, D/2, 2.07), (0, D/2, 1.96)], .006, 5, '1a1a1a'); 
    with p.at(at=(0, D/2, 1.96)): p.lathe('KioskMetal', [(0, -.07), (.018, -.07), (.018, .01), (0, .014)], 7, '1a1a1a'); p.lathe('KioskLamp', [(0, -.16), (.022, -.153), (.032, -.125), (.022, -.09), (.012, -.066), (0, -.066)], 8, 'ffffff', sharp=80)
    for x in (-.38, .38): p.rod('KioskMetal', [(x, .02, 2.03), (x, -.20, 2.06)], .007, 5, '1a1a1a'); p.box('KioskMetal', (x - .10, -.245, 2.045), (x + .10, -.185, 2.075), '26241f'); p.box('KioskLamp', (x - .085, -.235, 2.036), (x + .085, -.195, 2.048), 'ffffff')      # two flat lights over the pictures
    if shut: return p
    # pictures: the street wall, the closed end, inside
    g = first; F = ('b08a4a', None, None, '2a201a', None, 'c9b88a')
    for x, z, w, h in (((-.50, 1.80, .36, .24), (-.12, 1.76, .32, .40), (.30, 1.76, .30, .38), (.60, 1.70, .19, .26), (-.48, 1.42, .40, .30), (.02, 1.22, .50, .44), (.50, 1.30, .28, .34), (-.44, .74, .46, .64), (.12, .62, .44, .56), (.55, .78, .26, .34)) if m > 0 else ((-.42, 1.62, .54, .74), (.12, 1.78, .34, .42), (.52, 1.72, .32, .42), (.10, 1.36, .30, .26), (.50, 1.24, .36, .34), (-.46, .86, .42, .54), (.02, .90, .36, .46), (.46, .72, .44, .54), (-.40, .40, .50, .28))): canvas(p, x, z, w, h, g % 16, frame=F[(g*5 + 1) % 6]); g += 5
    s = -m; turned = 90*s
    with p.at(z=turned, at=(s*A, D/2, 0)):      # the closed end, seen from outside
        for x, z, w, h in ((-.34, 1.60, .46, .56), (.22, 1.66, .42, .34), (.26, 1.16, .50, .38), (-.36, .90, .40, .52), (.18, .60, .36, .46)): canvas(p, x, z, w, h, g % 16, frame=F[(g*3 + 2) % 6]); g += 5
    # inside: boards on the walls, a tall sea piece at the end, small ones on the back, a stool, a box of paints
    for x, z, w, h, k in ((-.30, 1.50, .40, .50, 4), (.16, 1.56, .34, .42, 8), (-.28, .88, .44, .40, 12), (.20, .92, .40, .54, 3)): canvas(p, x, z, w, h, k, y=D - .075, lean=0)
    with p.at(z=-turned, at=(s*(A - .10), D/2, 0)): canvas(p, 0, 1.12, .92, 1.36, 6, y=.03, frame='c9b88a', lean=0)
    for x, y, c in ((m*.42, .95, '6b4a30'),):
        p.box(W, (x - .17, y - .15, .52), (x + .17, y + .15, .55), c)
        for i in (-1, 1): p.bar(W, (x - .15*i, y - .10, .115), (x + .15*i, y - .10, .525), .03, .025, c); p.bar(W, (x - .15*i, y + .10, .115), (x + .15*i, y + .10, .525), .03, .025, c)
    x = m*.08; p.box(W, (x - .20, .72, .115), (x + .20, 1.0, .22), 'a8835a'); [p.box('KioskGoods', (x - .18 + i*.045, .74 + (i % 2)*.05, .218), (x - .15 + i*.045, .86 + (i % 2)*.05, .240), ('c8281c', '2f6db3', 'f0b91e', '3f9a52', 'f4f4f0', '7a3f9a', '1c1c1c', 'e47f22')[i]) for i in range(8)]
    p.box('KioskPrint', (-.72 if m > 0 else .47, -.034, .16), (-.50 if m > 0 else .69, -.014, .325), 'ffffff', faces={'y': (art.spot('sale' if m < 0 else 'order'), None, None)}); return p


def rack():
    """A black folding rack with canvases leaning on it, as they stand between the huts."""
    p = Kiosk('PictureRack', 'Black folding rack with canvases leaning on it, front to -Y', limit=2500, seed=31); p.glass = []; p.about = dict(hit=dict(middle=(0, .1, .45), size=(1.3, .55, .9)), night=False); M = 'KioskMetal'; c = '1d1e20'; art.layout('painters')
    for x in (-.60, 0, .60): p.rod(M, [(x, -.14, -.03), (x, .12, .92)], .013, 5, c); p.rod(M, [(x, .36, -.03), (x, .135, .895)], .013, 5, c); p.rod(M, [(x, -.075, .20), (x, .30, .20)], .009, 5, c)
    for y, z in ((.12, .915), (-.075, .20), (.30, .20), (-.16, .20)): p.rod(M, [(-.62, y, z), (.62, y, z)], .010, 5, c)
    for x in (-.6, 0, .6): p.rod(M, [(x, -.16, .20), (x, -.07, .20)], .009, 5, c)
    for x, w, h, k in ((-.40, .40, .52, 1), (.02, .36, .60, 14), (.42, .42, .46, 10)): canvas(p, x, .225 + h/2, w, h, k, y=-.105 + .30*h*.5, lean=16)
    return p


def far():
    p = Kiosk('KioskPaintersFar', 'Plain shape of the painters\' stand for far away', limit=1500, seed=9); p.glass = []; p.about = dict(sign=False); art.layout('painters'); W = 'KioskWood'
    p.box(W, (-.98, -.06, -.05), (1.42, D + .04, .118), '7f6350', skip='z'); p.box(W, (-A, 0, .10), (A, D, 2.10), BOARD); p.belt(W, [(-.03, 2.05), (.034, 2.085), (.034, 2.12), (-.03, 2.13)], -A, 0, A, D, CROWN)
    for x0, y0, x1, y1 in ((-A, 0, A, .02), (-A, D - .02, A, D), (-A + .003, .015, -A + .02, D - .015), (A - .02, .015, A - .003, D - .015)): p.box(W, (x0, y0, 2.11), (x1, y1, 2.38), '6f5443')
    p.box(W, (A - .01, .10, .16), (A + .008, D - .10, 2.02), '241a15'); g = 0
    for x, z, w, h in ((-.36, 1.68, .60, .40), (.34, 1.70, .52, .42), (0, 1.20, .60, .42), (-.44, .72, .46, .62), (.24, .62, .50, .56)): canvas(p, x, z, w, h, g % 16, y=.006); g += 5
    with p.at(z=-90, at=(-A, D/2, 0)):
        for x, z, w, h in ((-.3, 1.5, .5, .6), (.3, 1.5, .4, .5), (0, .8, .6, .5)): canvas(p, x, z, w, h, g % 16, y=.006); g += 5
    return p


def make(): return [hut('KioskPainters', 1, seed=11), hut('KioskPaintersLeft', -1, seed=12, first=3), hut('KioskPaintersShut', 1, True, seed=13), rack(), far()]


HULL = [((-1.0, -.06, -.1), (1.0, 1.46, 2.38))]
