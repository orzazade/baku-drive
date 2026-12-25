"""The roof: one pale plate with round ends that reaches far over the balconies, open beams in front of the two glass walls, the plant house on top."""
import numpy as np
import shape as S
import curtain as cw
from curtain import unit
from flat import UP, Side, quad, poly, block, box
from tower import EDGE, ribbon, normals, tone, STONE

PLATE, BEAM, FELT = (.64, .60, .545), (.68, .64, .585), (.33, .325, .31)
Z0, Z1 = S.SOFFIT + .12, S.ROOF


def line(s, n=70):
    """The edge round one end, from the open beams in the west round the tip to the terrace in the east."""
    return S.eye(s, S.CROWN, S.GLASS_Y, n)


def build():
    xw, xe = S.EYE - S.CROWN[0], S.EYE + S.CROWN[1]; g = S.GLASS_Y; xp = float(S.eye(-1, S.LOFT, S.STONE_Y, 44)[-1][0])
    def edge(P, N): f = np.column_stack([N, N[:, 0]*0]); I = P - N*.35; ribbon(P, Z0 + .10, P, Z1 - .12, 'White', tone(EDGE, .01), f); ribbon(P, Z1 - .12, I, Z1, 'White', EDGE, UP + f*.3); ribbon(P, Z0 + .10, I, Z0, 'White', PLATE, -UP + f*.3); return I
    for s in (-1, 1):
        P = line(s); N = normals(P); N[0], N[-1] = (-1, 0), (1, 0); I = edge(P, N)
        cw.top(I if s < 0 else I[::-1], Z1, 'Roof', FELT, size=4.8); cw.top(I if s < 0 else I[::-1], Z0, 'White', PLATE, up=False, size=3.); quad([(xw + .35, s*g, Z0), (S.WEST, s*g, Z0), (S.WEST, s*g, Z1), (xw + .35, s*g, Z1)], (0, -s, 0), 'White', PLATE)
        cw.plate([(xw, s*g, Z0 + .10), (xw, s*g, Z1 - .12), (xw + .35, s*g, Z1), (xw + .35, s*g, Z0)] if s < 0 else [(xw, s*g, Z0 + .10), (xw + .35, s*g, Z0), (xw + .35, s*g, Z1), (xw, s*g, Z1 - .12)], (0, -s, 0), 'White', PLATE)
    edge(np.array([(xe, -g), (xe, g)]), np.array([(1., 0), (1., 0)])); x = S.WEST - .3; cw.top([(x, -g), (xe - .35, -g), (xe - .35, g), (x, g)], Z1, 'Roof', FELT, size=4.8); quad([(xp - .3, -g, Z0), (xe - .35, -g, Z0), (xe - .35, g, Z0), (xp - .3, g, Z0)], -UP, 'White', PLATE)
    quad([(x, -g, Z0), (x, g, Z0), (x, g, Z1), (x, -g, Z1)], (-1, 0, 0), 'White', PLATE); quad([(x, -g, Z0), (x, g, Z0), (x + .35, g, Z0), (x + .35, -g, Z0)], -UP, 'White', PLATE)
    # open beams: a deep one along the edge, one in the middle, eleven across, thin slats between
    n = 10
    for m, xg, xo in ((-1, S.WEST - .3, xw),):
        q = lambda a, b: (min(a, b), max(a, b)); box(*q(xo, xo - m*.55), -g, g, Z0 + .10, Z1 - .02, 'White', BEAM, bottom=True); xm = xo - m*2.55; box(*q(xm - .16, xm + .16), -g, g, Z0 + .20, Z1 - .15, 'White', BEAM, bottom=True)
        for y in np.linspace(-g, g, n + 1)[1:-1]: box(*q(xg, xo - m*.55), y - .13, y + .13, Z0 + .28, Z1 - .22, 'White', BEAM, bottom=True)
        for i in range(5): x = xo - m*(.92 + .33*i); box(x - .055, x + .055, -g, g, Z0 + .45, Z0 + .57, 'White', np.array(BEAM)*1.05, bottom=True)
        for i in range(3): x = xo - m*(3.1 + .55*i); box(x - .045, x + .045, -g, g, Z0 + .45, Z0 + .54, 'White', np.array(BEAM)*.9, bottom=True)
    # the plant house and machines, a low rail round the roof
    box(-20.5, -2.5, -15.5, 15.5, Z1 - .02, 93.1, 'White', (.60, .59, .57)); box(-22., -1., -17., 17., 93.1, 93.45, 'White', (.42, .42, .42), bottom=True); box(-15., -6., -6., 9., 93.4, 95.2, 'White', (.58, .575, .56)); box(-16., -5., -7., 10., 95.2, 95.5, 'White', (.40, .40, .40), bottom=True)
    s = Side((-20.5, 15.5), (-20.5, -15.5)); t = Side((-2.5, -15.5), (-2.5, 15.5))
    for w in (s, t):
        for a in np.arange(1.5, 29., 3.1): block(w, a, a + 2.3, 90.7, 92.7, 0., .04, 'Frame', (.20, .21, .22), skip='b'); [block(w, a + .06, a + 2.24, z, z + .09, .04, .09, 'Frame', (.34, .35, .36)) for z in np.arange(90.85, 92.6, .22)]
    r = cw.rng
    for x, y in ((-20., 22.), (-13., 23.), (-6., 21.), (-20., -23.), (-13., -22.), (-6., -24.), (-15., 30.), (-13., -31.)): w, d, h = r.uniform(1.6, 3.2), r.uniform(1.4, 2.4), r.uniform(1.0, 1.9); box(x - w, x + w, y - d, y + d, Z1 + .15, Z1 + h, 'White', tone((.52, .52, .51), .06)); box(x - w - .1, x + w + .1, y - d - .1, y + d + .1, Z1 - .02, Z1 + .15, 'Frame', (.2, .2, .2)); block(Side((x - w, y - d), (x + w, y - d)), .3, 2*w - .3, Z1 + .3, Z1 + h - .2, 0, .03, 'Frame', (.2, .21, .22)); 
    for x, y, h in ((-13., 5., 3.2), (-8., -3., 2.4)): cw.strip([(x, y, 95.45), (x, y, 95.5 + h)], [[1, 0, 0]]*2, [[0, 1, 0]]*2, ((-.05, .05), (-.05, .05)), tone=(.5, .5, .5))
