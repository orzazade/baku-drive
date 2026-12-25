"""Round the carousel: the terrace with its railing, the ticket kiosk, the white awning over the way in, benches."""
import numpy as np
from math import pi, tau, radians, sin, cos, degrees, atan2, hypot
import shape as Z, mason, carve
from flatwork import bays, grid, vine, lathe, block, around, disc, unit, rng
from house import flower, scroll, rose, mix, WHITE, CREAM, GOLD, OLD, PINK, DEEP, LEAF, GREENP, IRON
SLAB, KERB, POLE = (1., 1., 1.), (1.30, 1.30, 1.28), (.62, .50, .150)
PANELS = 44; STEP = 360/PANELS; FIRST = 3.40 - Z.SEEN          # a post stood 3.4 degrees right of the photographer's line
GAP = -10                                                       # the panel left open for the way in (number from FIRST)
WAY = FIRST + (GAP + .5)*STEP
KA, KR = degrees(atan2(Z.KIOSK[0], -Z.KIOSK[1])) - Z.SEEN, hypot(*Z.KIOSK[:2])


def terrace():
    e = Z.EDGE; around([(e, Z.FOOT), (e, -.13)], 'Paving', (.80, .78, .74), 3.); around([(e, -.13), (e + .03, -.12), (e + .03, -.005), (e + .015, .012), (e - .33, .012), (e - .345, -.01)], 'Paving', KERB, 3.); around([(r, 0.) for r in (e - .315, 13.9, 13.2, 12., 10.8, 10., 9.5, 9.2, 8.8, 8.4, 8., 7.5, 6.9, 5., 0.)], 'Paving', SLAB, 3.); around([(0., Z.FOOT), (e, Z.FOOT)], 'Paving', SLAB, 6.); around([(9.42, -.02), (9.42, .006), (9.32, .006), (9.32, -.02)], 'Frame', (.13, .125, .115), 3.)
    def ramp():
        d0, d1, w, h = -.05, 2.35, 1.05, -Z.TERRACE - .02; top = np.array([[(u, d, z) for u in np.linspace(-w, w, 4)] for d, z in ((d0, -.012), (.8, h*.34 - .008), (1.6, h*.68 - .004), (d1, h))]); grid(top, 'Paving', KERB, way=(0, 0, 1))
        for s in (-1, 1): grid([[(s*w, d, Z.FOOT), (s*w, d, z)] for d, z in ((d0, -.012), (.8, h*.34 - .008), (1.6, h*.68 - .004), (d1, h))], 'Paving', KERB, way=(s, 0, 0))
        grid([[(u, d1, Z.FOOT), (u, d1, h)] for u in np.linspace(-w, w, 4)], 'Paving', KERB); grid([[(u, d, Z.FOOT) for u in (-w, w)] for d in (d0, d1)], 'Paving', KERB, way=(0, 0, -1))
    bays([WAY], ramp, bend=False, r=Z.EDGE)


def post(z0=-.06): lathe((0, 0), [(.034, z0), (.034, Z.RAIL[1] - .05), (.030, Z.RAIL[1] - .02), (.016, Z.RAIL[1])], 8, 'Paint', POLE)


def fence():
    def leaf():
        w = Z.FENCE*np.tan(radians(STEP)/2) - .075; z0, z1, r = .09, Z.RAIL[0] - .02, .10; q = np.linspace(0, pi/2, 5); P = [(w - r + r*np.sin(a), z1 - r + r*np.cos(a)) for a in q] + [(w - r + r*np.cos(a), z0 + r - r*np.sin(a)) for a in q]; P = P + [(-u, z) for u, z in P[::-1]]; P = [(0., z1)] + P + [(0., z1)]; mason.tube([(u, 0, z) for u, z in P], .021, 6, 'Paint', POLE)
        n = 14
        for i in range(1, n): u = -w + 2*w*i/n; mason.tube([(u, 0, z0), (u, 0, .6), (u, 0, z1)], .0125, 5, 'Paint', POLE)
        for s in (-1, 1): [mason.tube([(s*(w - .01), 0, z), (s*(w + .07), 0, z)], .010, 4, 'Paint', POLE) for z in (.32, .92)]
    K = np.array([k for k in range(GAP - PANELS//2 + 1, GAP + PANELS//2) if k != GAP] + [GAP + PANELS//2]); bays(FIRST + (K + .5)*STEP, leaf, bend=False, r=Z.FENCE); bays(FIRST + np.arange(PANELS)*STEP, post, bend=False, r=Z.FENCE)
    def side():
        for s in (-1, 1):
            u = s*.96; mason.tube([(u, .06, .10), (u, .06, 1.02), (u, .16, 1.09), (u, 2.95, .78), (u, 3.05, .68), (u, 3.05, -.40)], .021, 6, 'Paint', POLE); mason.tube([(u, .06, .10), (u, 3.05, -.20)], .018, 6, 'Paint', POLE)
            for i in range(1, 19): d = .06 + 2.99*i/19; mason.tube([(u, d, .10 - .30*(d - .06)/2.99), (u, d, 1.095 - .31*(d - .06)/2.99)], .0115, 5, 'Paint', POLE)
    bays([WAY], side, bend=False, r=Z.FENCE)


def kiosk():
    """Six-sided: marble corners, cream walls with painted flowers, a wavy green edge with bronze masks, a dome of orange scales."""
    R = Z.KIOSK[2]; ap = R*cos(pi/6); half = R/2; h = 2.16; F = np.arange(6)*60 + 20.
    def wall(kind):
        def make():
            p = lambda u0, u1, d, z0, z1, m, t, s=.5: grid([[(u, d, z) for z in np.linspace(z0, z1, 5)] for u in np.linspace(u0, u1, 4)], m, t, uv=None)
            # u0..u1 at the middle: pier strips of marble at both ends, field between
            p(-half, -half + .16, 0, Z.FOOT, h + .05, 'Marble', WHITE); p(half - .16, half, 0, Z.FOOT, h + .05, 'Marble', WHITE); a, b = -half + .16, half - .16
            if kind == 'door':
                p(a, -.02, 0, Z.FOOT, h + .05, 'Paint', CREAM); p(-.02, b, 0, Z.FOOT, .03, 'Paint', CREAM); p(-.02, b, 0, 2.05, h + .05, 'Paint', CREAM); p(-.02, b, -.35, .0, 2.08, 'Paint', (.035, .028, .022)); [grid([[(u, d, z) for z in (.02, 1., 2.06)] for d in (0, -.36)], 'Paint', (.12, .10, .07), way=(s, 0, 0)) for u, s in ((-.02, 1), (b, -1))]; grid([[(u, d, .03) for d in (0, -.36)] for u in (-.03, b + .01)], 'Paint', (.12, .10, .07), way=(0, 0, 1)); grid([[(u, d, 2.05) for d in (0, -.36)] for u in (-.03, b + .01)], 'Paint', (.05, .04, .03), way=(0, 0, -1))
                block(-.55, -.05, .03, .07, .06, 2.09, 'Paint', (.30, .33, .36), .5); block(-.49, -.11, .065, .078, .13, 2.02, 'Paint', (.74, .42, .055), .5); block(-.05, -.01, -.02, .035, .03, 2.09, 'Paint', (.30, .33, .36), .7); return
            if kind == 'window':
                for z0, z1 in ((Z.FOOT, 1.02), (1.82, h + .05)): p(a, b, 0, z0, z1, 'Paint', CREAM)
                p(a, b, -.10, 1.0, 1.84, 'Pane', (.6, .6, .6)); [grid([[(u, d, z) for z in (1.0, 1.84)] for d in (0, -.11)], 'Paint', CREAM, way=(s, 0, 0)) for u, s in ((a, 1), (b, -1))]; grid([[(u, d, 1.02) for d in (0, -.11)] for u in (a, b)], 'Paint', CREAM, way=(0, 0, 1)); grid([[(u, d, 1.82) for d in (0, -.11)] for u in (a, b)], 'Paint', CREAM, way=(0, 0, -1)); block(a - .04, b + .04, -.02, .16, .97, 1.015, 'Paint', CREAM, .5); return
            p(a, b, 0, Z.FOOT, h + .05, 'Paint', CREAM); vine([(.16, 1.22), (.06, 1.42), (-.02, 1.62), (-.14, 1.86)], .010, .004, 0, 'Paint', OLD, LEAF, 12)
            for u, z, r, t in ((-.10, 1.72, .070, (.52, .48, .40)), (.05, 1.50, .078, (.55, .45, .38)), (-.03, 1.88, .045, (.42, .22, .17)), (.18, 1.36, .055, (.42, .22, .17)), (.17, 1.62, .040, (.52, .48, .40)), (-.20, 1.56, .040, (.42, .22, .17))): flower(u, z, 0, r, t, (.35, .25, .12), 6, u*9, .10)
            for u, z in ((.12, 1.27), (-.07, 1.56), (.10, 1.70), (-.17, 1.80)): disc((u, z), [(0, .06), (.028, .01), (0, -.05), (-.028, .01)], 0, 'Paint', [LEAF, OLD, OLD], [0, .6, 1.], [.006, .006, .004])
            q = np.linspace(0, tau, 40, endpoint=False); E = np.stack([.25*np.sign(np.sin(q))*np.abs(np.sin(q))**.45, .19*np.sign(np.cos(q))*np.abs(np.cos(q))**.45], 1)*(1 + .05*np.cos(8*q))[:, None]; disc((0, .62), E, 0, 'Landscape', (.8, .8, .8), [0, .5, 1.], [.006, .006, .006], uv=lambda P: np.stack([(2.5 + P[..., 0]/.60)/4, (1.5 + P[..., 1]/.46)/4], -1)); vine(np.vstack([E, E[:1]]) + [0, .62], .020, .022, 0, 'Paint', OLD, None, 41, shut=True, soft=False)
            for x in (-1, 1): scroll(np.array([(.10, .83), (.20, .855), (.28, .82), (.27, .76)])*[x, 1], .016, .024, 0, 9, both=False); scroll(np.array([(.10, .41), (.20, .385), (.28, .42), (.27, .48)])*[x, 1], .016, .024, 0, 9, both=False)
        return make
    for a, k in zip(F, ('flower', 'door', 'flower', 'flower', 'window', 'flower')): bays([a], wall(k), bend=False, r=ap)
    # the crest: each side a wave, thick, with a mask in green curls
    e = .10; w = (ap + e)*np.tan(pi/6); u = np.linspace(-w, w, 25); top = h + .40 + .16*np.cos(u/w*pi)*np.cos(u/w*pi*.5) - .04*np.abs(u/w)**3; col = (.66, .60, .40)
    def crest():
        k = np.linspace(0, 1, 5)[:, None]; one = np.ones((5, len(u))); out = .07*np.sin(k*pi*.5)**2*one; G = np.stack([u*(1 + out/(ap + e)), out, h - .02 + (top - h + .02)*k], -1); grid(G, 'Paint', mix(col, (.45, .60, .36), .12)); I = np.stack([u*(1 - .11/(ap + e))*one, -.11*one, G[..., 2]], -1); grid(I, 'Paint', col, way=(0, -1, 0)); grid(np.stack([G[-1], I[-1]]), 'Paint', (.64, .64, .55), way=(0, 0, 1)); grid(np.stack([G[0], I[0]]), 'Paint', col, way=(0, 0, -1))
        for s in (-1, 1): scroll(np.array([(.03, .30), (.14, .22), (.28, .19), (.38, .24), (.45, .33), (.40, .38), (.34, .33)])*[s, 1] + [0, h], .026, .035, .035, 18, mix(GREENP, OLD, .35), (.42, .40, .14), both=False, rear=True); scroll(np.array([(.10, .13), (.22, .09), (.33, .08), (.44, .14), (.48, .20)])*[s, 1] + [0, h], .022, .030, .02, 14, mix(GREENP, OLD, .35), (.42, .40, .14), both=False, rear=True); scroll(np.array([(.10, .40), (.20, .36), (.27, .30), (.22, .27)])*[s, 1] + [0, h], .020, .03, .05, 10, mix(GREENP, OLD, .35), (.42, .40, .14), both=False, rear=True)
        a = np.linspace(0, tau, 16, endpoint=False); disc((0, h + .28), np.stack([.095*np.sin(a), .17*np.cos(a)*(1 + .12*np.cos(3*a))], 1), .04, 'Paint', [mix(OLD, (.32, .17, .11), .7), mix(OLD, (.30, .15, .10), .6), OLD, OLD], [0, .45, .8, 1.], [.095, .08, .05, .0], back=-.03); vine([(-.09, h + .43), (0, h + .475), (.09, h + .43)], .022, .06, .06, 'Paint', OLD, GOLD, 8, sink=.05, rear=True); [scroll(np.array([(.05, .15), (.12, .20), (.145, .30), (.10, .37), (.07, .32)])*[s, 1] + [0, h], .022, .07, .02, 12, both=False, rear=True) for s in (-1, 1)]
    bays(F, crest, bend=False, r=ap + e)
    def corner(): lathe((0, 0), [(.055, h - .04), (.075, h + .02), (.060, h + .10), (.075, h + .26), (.085, h + .30), (.055, h + .34), (.045, h + .40), (.060, h + .44), (.040, h + .50), (.015, h + .56)], 10, 'Paint', [mix(col, LEAF, .15)]*5 + [GOLD, OLD, GOLD, OLD])
    bays(F + 30, corner, bend=False, r=(ap + e)/cos(pi/6) + .01); A = np.radians(90 - (F + 30)); hx = np.stack([np.cos(A), np.sin(A)], 1)*(R + .06); hx = np.vstack([hx, hx[:1]]); lid = lambda z, s, t: grid(np.stack([np.column_stack([hx*k, np.full(7, z)]) for k in (.02, .5, 1.)]), 'Paint', t, way=(0, 0, s)); lid(h + .22, 1, (.30, .27, .20)); lid(h + .015, -1, col)
    # dome: rows of scales, each row standing out a little over the next
    rows, n = 11, 30; H = h + .20; prof = lambda t: (.90*np.cos(t*pi/2)**.85 + .035, H + .74*t**.95*np.sin(.35 + t*(pi/2 - .35)))
    for i in range(rows):
        t0, t1 = i/rows, min(1, (i + 1.35)/rows); a = np.linspace(0, tau, n*4 + 1) + (i % 2)*tau/n/2; bite = np.abs(np.cos((a - (i % 2)*tau/n/2)*n/2)); (r0, z0), (r1, z1) = prof(t0), prof(t1); low = .030*(1 - bite); f = np.array([0, 1.])[:, None]; r = np.stack([r0 + .020 + 0*a, r1 + 0*a]); z = np.stack([z0 - low, z1 + 0*a]); c = np.array((.40, .115, .050))*(1 + .12*rng.normal(size=n))[(np.arange(n*4 + 1)//4) % n][None, :, None]*np.array([1.05, .60])[:, None, None]
        grid(np.stack([r*np.cos(a), r*np.sin(a), z], -1), 'Paint', c, way=np.stack([np.cos(a), np.sin(a), 0*a + .7], -1)[None]); grid(np.stack([np.stack([(r0 + .020)*np.cos(a), (r0 + .020)*np.sin(a), z0 - low], -1), np.stack([(r0 - .03)*np.cos(a), (r0 - .03)*np.sin(a), z0 - .0*low], -1)]), 'Paint', (.12, .035, .018), way=np.stack([np.cos(a)*.2, np.sin(a)*.2, 0*a - 1], -1)[None])
    q = h + .20 + .74; lathe((0, 0), [(.05, q - .06), (.10, q - .02), (.05, q + .01), (.11, q + .07), (.125, q + .12), (.09, q + .18), (.045, q + .20), (.075, q + .235), (.05, q + .27), (.035, q + .285), (.055, q + .315), (.03, q + .35), (.015, q + .40), (.004, q + .44)], 14, 'Paint', (.46, .10, .04))


def awning():
    """White cloth in a low vault on four yellow posts, a scalloped edge."""
    w, l0, l1, z = 1.30, -1.5, 3.6, 2.18; a = np.linspace(-1, 1, 17); d = np.linspace(l0, l1, 26); up = lambda a: z + .10 + .42*(1 - np.abs(a)**2.2); cloth = (.72, .72, .69); G = np.stack([np.broadcast_to(a*w, (26, 17)), np.broadcast_to(d[:, None], (26, 17)), up(a) - .025*np.sin(np.linspace(0, pi*5, 26))[:, None]**2*(1 - np.abs(a))], -1); grid(G, 'Paint', cloth, way=(0, 0, 1)); grid(G - [0, 0, .015], 'Paint', (.48, .47, .43), way=(0, 0, -1))
    def hem(P, o):
        x = np.linspace(0, 1, len(P)); lo = .11 + .035*np.abs(np.sin(x*pi*max(4, round(np.linalg.norm(P[-1] - P[0])/.16)))); o = np.asarray(o, float)
        for s in (1, -1): grid(np.stack([P + o*(.004*s), P + o*(.004*s) - lo[:, None]*[0, 0, 1.]]), 'Paint', cloth, way=o*s)
        grid(np.stack([P + o*(.004*s) - lo[:, None]*[0, 0, 1.] for s in (1, -1)]), 'Paint', cloth, way=(0, 0, -1)); grid(np.stack([P + o*(.004*s) + [0, 0, .002] for s in (1, -1)]), 'Paint', cloth, way=(0, 0, 1))
    for s in (-1, 1): y = np.linspace(l0, l1, 73); hem(np.stack([0*y + s*(w + .005), y, 0*y + up(1.) + .004], 1), (s, 0, 0)); u = np.linspace(-w, w, 49); hem(np.stack([u, 0*u + (l1 + .005 if s > 0 else l0 - .005), up(u/w) + .004], 1), (0, s, 0))
    for s in (-1, 1):
        for y in (l0 + .10, l1 - .10): lathe((s*(w - .06), y), [(.036, -.05 if y < 1.2 else -.60), (.036, z + .10)], 8, 'Paint', POLE)
        mason.tube([(s*(w - .06), l0 + .02, z + .085), (s*(w - .06), l1 - .02, z + .085)], .022, 6, 'Paint', POLE)
    for y in np.linspace(l0 + .1, l1 - .1, 5): x = np.linspace(-.95, .95, 9); mason.tube(np.stack([x*w, 0*x + y, up(x) - .045], 1), .016, 5, 'Paint', POLE)


def bench():
    for u in (-.75, 0, .75): block(u - .03, u + .03, -.22, .22, -.02, .40, 'Paint', IRON, .5); block(u - .03, u + .03, .194, .26, .38, .84, 'Paint', IRON, .5)
    for i in range(4): block(-.92, .92, -.215 + .11*i, -.125 + .11*i, .40, .435, 'Paint', (.12, .055, .028), .7)
    for i in range(4): block(-.92, .92, .165, .20, .47 + .10*i, .55 + .10*i, 'Paint', (.12, .055, .028), .7)


def build(): terrace(); fence(); bays([KA], kiosk, bend=False, r=KR); bays([WAY], awning, bend=False, r=12.7); bays([62., 100., 141., 180., -141., -112.], bench, bend=False, r=12.95)
