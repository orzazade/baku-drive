"""The two blocks in the north in their new dress: No. 1 of 1978 along the way, No. 2 of 1987 across it, pale stone in thin courses, dark window frames, a porch on double pillars to the north."""
import numpy as np
from math import cos, sin, pi
import mason as m, painted as P, hotel as H, blockhouse as b, carve as c, letters
from shape import *
AX0, AX1, AY0, AY1 = B1; BX0, BX1, BY0, BY1 = B2; T = np.array(NEW); RAIN = ((B1TOP - .5, .5), (B2TOP - .5, .5)); AGE = .55; FOOT = NORTHEAST - 3.; BR = b.BRONZE
ROOMS = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 0, 3, 6, 9] + [16, 17, 18, 19, 24, 25, 26, 27]*3 + [10, 12]; BANDS = (12.72, 23.86); BELT = .84
ATOPS = [B1WIN - STOREY*i for i in range(9)]; BTOPS = [B2WIN - STOREY*i for i in range(9)]


def glazed(u, z0, z1, w=2.05, frame=.10, **k): return b.win(u, w, z0, z1, BR, ROOMS, cols=(.35, .65), bars=(.74,), wide=frame, out=.035, edge=.05, bar=.045, sill=.10, open=.42, **k)


def side(a, e, us, tops, high, top, skip=lambda u, i: False, pipes=(), frame=.10, low=FOOT, belts=True, foot=()):
    """One wall with its windows, belts, the ledge under the lowest row and rain pipes."""
    L = b.wide(a, e); C = [glazed(u, z - high, z, frame=frame) for i, z in enumerate(tops) for u in us if not skip(u, i)]; b.facade(a, e, low, top - .5, C, course=.305, length=(.7, 1.3), drips=[(0, L, top - .5, .3, 1.2)], bevel=.006)
    with P.side(a, e):
        if belts: [b.band(L, z, BELT) for z in BANDS]
        for z in foot: m.boxes([(L/2, .02, z), (L/2, .035, z + .13)], [(L - .01, .09, .12), (L - .01, .12, .09)], tone=m.TRIM, bevel=.012)
    for u in pipes: b.pipe(a, e, u, -.4, top - .6, tone=T*.95, d=.17 if belts else .09)


def no1():
    L = AY1 - AY0; us, p, u = [], [], 5.9
    for i in range(28):
        if i == 4 or (i > 4 and (i - 4) % 6 == 0): p.append(u - 2.65/2 + .35); u += .70
        us.append(u); u += 2.65
    side((AX1, AY0), (AX1, AY1), us, ATOPS, B1HIGH, B1TOP, pipes=p + [.4], foot=(2.2,))                                             # to the way
    W = AX1 - AX0; n = [W - q for q in (2.65, 5.40, 8.20)]; side((AX1, AY1), (AX0, AY1), n, ATOPS, B1HIGH, B1TOP, frame=.17, foot=(2.2,))       # the end with the three letters
    with P.side((AX1, AY1), (AX0, AY1)):
        for i, q in enumerate('BDU'): b.signs(q, 2.45, 4.15, 32.55 - 3.02*i, 2.0, .04, .16, .19, np.array([.028, .030, .034]), 'HeroPaint')
    side((AX0, AY0), (AX1, AY0), [], [], B1HIGH, B1TOP, foot=(2.2,))
    # the yard side, on both sides of the other block
    q = [AY1 - (AY0 + v) for v in us]; q = [v for v in q if AY1 - v < BY0 - 1.3 or AY1 - v > BY1 + 1.3]; yard = lambda v, i: i == 8 and abs(AY1 - v - Q1) < 3.
    side((AX0, AY1), (AX0, AY0), q, ATOPS, B1HIGH, B1TOP, skip=yard, pipes=[L - v for v in p if AY0 + v < BY0], foot=(2.2,)); roof((AX0, AX1, AY0, AY1), B1TOP, 2.5, 'x')


def no2():
    L = BX1 - BX0; us, p, u = [], [], 1.2
    for i in range(26):
        if i and i % 4 == 0: p.append(u - 2.66/2 + .22); u += .44
        us.append(u); u += 2.66
    us = [u for u in us if u < L - 1.2]; hidden = lambda u, i: i == 8 and 9.2 < u < 20.4
    side((BX1, BY1), (BX0, BY1), us, BTOPS, B2HIGH, B2TOP, skip=hidden, pipes=p, foot=(1.95, 6.5))
    side((BX0, BY0), (BX1, BY0), [L - u for u in us], BTOPS, B2HIGH, B2TOP, pipes=[L - u for u in p], foot=(1.95, 6.5)); side((BX0, BY1), (BX0, BY0), [4.6, 7.34, 10.08], BTOPS, B2HIGH, B2TOP, foot=(1.95, 6.5)); q = ((BX1, BY0), (BX1, BY1)); b.facade(*q, B1TOP - .6, B2TOP - .5, course=.305, length=(.7, 1.3))
    roof((BX0, BX1, BY0, BY1), B2TOP, 2.6, 'y')


def roof(box, z, rise, along):
    x0, x1, y0, y1 = box; line = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; b.along(line, [(-.03, z - .95), (.05, z - .93), (.05, z - .80), (.02, z - .78), (.02, z - .50), (.09, z - .44), (.09, z - .32), (.30, z - .15), (.30, z), (-.03, z)], closed=True); b.redroof(x0, x1, y0, y1, z, rise, REDTIN, .36); b.back(line, FOOT, z - .1)
    long_ = (y1 - y0) if along == 'x' else (x1 - x0)
    for s in ((((x1, y0), (x1, y1)), ((x0, y1), (x0, y0))) if along == 'x' else (((x1, y1), (x0, y1)), ((x0, y0), (x1, y0)))):
        with P.side(*s):
            for u in np.arange(7., long_ - 4, 10.6): dormer(u, z)
    k = (rise/((x1 - x0)/2 + .36)) if along == 'x' else (rise/((y1 - y0)/2 + .36))
    for f in (.22, .74):                                                    # the houses of the lifts and air pipes
        x, y = ((x0 + x1)/2, y0 + f*(y1 - y0)) if along == 'x' else (x0 + f*(x1 - x0), (y0 + y1)/2); m.boxes([(x, -y, z + rise + .2)], (4.6, 4.2, 3.4), tone=T*.86, bevel=.02); m.boxes([(x, -y, z + rise + 1.98)], (5.0, 4.6, .16), mat='HeroRoof', tone=np.array(REDTIN), bevel=.02); m.boxes([(x, -(y - 2.12), z + rise + 1.05)], (1.0, .06, 1.1), mat='HeroPaint', tone=(.10, .10, .10), bevel=.01)


def dormer(u, z):
    """A small round-headed window that stands on the edge of the roof."""
    w, h = .46, .75; arch = [(u - w, z + .02), (u + w, z + .02)] + [(u + w*cos(a), z + h + w*sin(a)) for a in np.linspace(0, pi, 11)]; i = [(u + (x - u)*.72, z + .14 + (v - z)*.76) for x, v in arch]; m.solid(arch, -1.9, -.42, tone=T*1.05, bevel=.02); m.solid(i, -.44, -.395, mat='HeroPaint', tone=(.035, .045, .055), bevel=.004); m.boxes([(u, -.39, z + .62)], (.05, .03, .95), mat='HeroPaint', tone=T, bevel=.004)


Q1 = -19.0          # middle of the porch of No. 1 on its yard side


def porch(a, e, u0, u1, depth, z0, z1, fl, words, letters_, glass, pillars, shield=None, stairs=None):
    """The new porch: a pale board with frames, dark edge below, double pillars with a black strip, a room of dark steel and glass with a drum of revolving doors."""
    t = np.subtract(e, a)/b.wide(a, e); n = np.array([t[1], -t[0]]); at = lambda u, d: tuple(np.array(a) + t*u + n*d); line = [at(u0, -.02), at(u0, depth), at(u1, depth), at(u1, -.02)]; h = z1 - z0; k = np.array(BLACK)
    b.porch(line, z0, z1, T, (.27, .29, .31), prof=[(0, z0 + .10), (0, z1 - .34), (.05, z1 - .30), (.05, z1 - .22), (.14, z1 - .10), (.14, z1)], stone=1.3); b.along(line, [(-.06, z0 + .06), (-.06, z0 - .02), (.012, z0 - .02), (.012, z0 + .10), (-.02, z0 + .10)], tone=k, mitre=False)
    W = u1 - u0
    with P.side(at(u0, depth), at(u1, depth)):
        for x0, x1 in ((.25, 1.75), (2.05, W - 2.05), (W - 1.75, W - .25)): m.around(H.rect((x0 + x1)/2, x1 - x0, z0 + .24, z1 - .46), [(0, -.02), (0, .02), (.03, .035), (.07, .035), (.10, -.02)], 0., skip_foot=False, tone=m.TRIM*1.03, stone=9.)
        for word, x0, x1 in words: b.signs(word, x0, x1, *letters_, .05, .10, .17, k, 'HeroPaint')
        if shield: b.disc(shield, letters_[0] + letters_[1]/2, letters_[1]*.72, .02, T*.72, out=.08, rim=k*4); m.boxes([(shield + x, .115, letters_[0] + letters_[1]*.45) for x in np.linspace(-.2, .2, 6)], (.03, .02, .2), tone=T*.35, bevel=.004)
    for q0, q1 in ((at(u0, 0), at(u0, depth)), (at(u1, depth), at(u1, 0))):
        with P.side(q0, q1): m.around(H.rect(depth/2, depth - .7, z0 + .24, z1 - .46), [(0, -.02), (0, .02), (.03, .035), (.07, .035), (.10, -.02)], 0., skip_foot=False, tone=m.TRIM*1.03, stone=9.)
    with P.side(a, e):
        P_ = depth - 1.0
        for u in pillars:
            for s in (-1, 1): m.boxes([(u + s*.33, P_, (fl + z0)/2 + .05)], (.46, .66, z0 - fl + .06), tone=T*b.dice.uniform(.96, 1.03), bevel=.015)
            m.boxes([(u, P_, (fl + z0)/2 + .05)], (.22, .60, z0 - fl + .06), mat='HeroStep', tone=k, bevel=.006); m.boxes([(u, P_, fl + .06), (u, P_, z0 - .10)], (1.16, .70, .13), mat='HeroStep', tone=k, bevel=.008)
        for u in np.arange(u0 + 1.4, u1 - .8, 2.9):
            for d in (depth - .45, depth - 2.4): m.boxes([(u, d, z0 - .05)], (.42, .24, .10), mat='HeroPaint', tone=k*2, bevel=.01)
        g0, g1, gd, drum = glass; zt = z0 + .03; S = np.array([.030, .031, .032]); m.boxes([((g0 + g1)/2, gd/2 - .15, (fl + zt)/2)], (g1 - g0 - .30, gd - .02, zt - fl), mat='HeroPaint', tone=S*.4, bevel=.01); m.boxes([(x, gd - .02, (fl + zt)/2) for x in (g0 + .08, drum - 2.3, drum + 2.3, g1 - .08)], (.16, .16, zt - fl - .01), mat='HeroPaint', tone=S, bevel=.01); m.boxes([((g0 + g1)/2, gd - .03, zt - .06), ((g0 + g1)/2, gd - .03, fl + .04)], [(g1 - g0 - .02, .13, .12), (g1 - g0 - .02, .13, .08)], mat='HeroPaint', tone=S, bevel=.008)
        cuts = np.array([g0, drum - 2.3, drum + 2.3, g1])
        for x0, x1 in zip(cuts[:-1], cuts[1:]): m.window(H.rect((x0 + x1)/2, x1 - x0 - .10, fl + .05, zt - .10), gd - .05, (.5,) if x1 - x0 < 3.6 else (.24, .5, .76), (.72,), .06, .05, S, [0, 3, 6, 9, 1], .05)
        b.drum(drum, gd - .02, 1.25, fl, 2.75, np.array([.10, .10, .10]), .75, .22)
        if stairs: b.terrace(*stairs, np.array([.19, .20, .21]), k)
    for q0, q1 in ((at(g0, 0), at(g0, gd)), (at(g1, gd), at(g1, 0))):
        with P.side(q0, q1): m.boxes([(gd/2, -.03, zt - .06), (gd/2, -.03, fl + .04)], [(gd - .2, .13, .12), (gd - .2, .13, .08)], mat='HeroPaint', tone=S, bevel=.008); m.window(H.rect(gd/2, gd - .16, fl + .05, zt - .10), -.05, (.5,), (.72,), .06, .05, S, [0, 3, 6, 9, 1], .05)


def porches():
    f, c_ = 1.30, COURT; up = [f - .13*i for i in range(6)] + [f - .65 - .13*i for i in range(1, 5)]; out = [7.4 + .34*i for i in range(5)] + [10.2] + [10.54 + .34*i for i in range(4)]; a, e = (BX1, BY1), (BX0, BY1)
    porch(a, e, 4.6, 24.6, 6.3, 4.30, 5.90, f, (('BAKI', 3.2, 5.2), ('DÖVLƏT', 5.9, 9.0), ('UNİVERSİTETİ', 9.9, 16.4)), (4.73, .62), (9.4, 20.2, 4.7, 14.6), (6.3, 11.9, 17.3, 23.0), 2.62 - .1, (.02, 33., 0., out, up, FOOT))
    for u in (1.2, 27.5): b.rail([(BX1 - u, BY1 + 11.5, c_ + .13), (BX1 - u, BY1 + 10.2, f - .65), (BX1 - u, BY1 + 8.9, f - .65), (BX1 - u, BY1 + 7.3, f)], 0, .95, (.03, .03, .032))
    # No. 1, on the yard side: the old porch stood here under nets when it was last photographed; ours wears the new dress of the other one
    a, e = (AX0, AY1), (AX0, AY0); q = AY1 - Q1; fl = 1.6; porch(a, e, q - 6.4, q + 6.4, 4.6, 4.60, 5.90, fl, (('1', 2.35, 2.55), ('SAYLI', 3.0, 4.7), ('TƏDRİS', 5.2, 7.4), ('BİNASI', 7.9, 9.9)), (4.97, .44), (q - 3.0, q + 3.0, 2.8, q), (q - 5.2, q - 1.9 - 1.6, q + 3.5, q + 5.2), None, (q - 7.4, q + 7.4, 0., [5.2 + .34*i for i in range(10)], [fl - .16*i for i in range(10)], FOOT))


PARTS = dict(no1=no1, no2=no2, porches=porches)


def build(parts=None):
    b.dress(NEW, ((1., .40), (.96, .24), (1.04, .20), (.91, .08), (1.07, .08)), .025, 1978, .60)
    for k, f in PARTS.items():
        if not parts or k in parts: f()


def hull():
    h = m.hull_box; h(AX0 - .36, AX1 + .36, AY0 - .36, AY1 + .36, FOOT, B1TOP + 1.2); h(BX0 - .36, BX1, BY0 - .36, BY1 + .36, FOOT, B2TOP + 1.2)
    h(BX1 - 24.6, BX1 - 4.6, BY1, BY1 + 6.44, 4.25, 5.9); [h(BX1 - u - .56, BX1 - u + .56, BY1 + 4.95, BY1 + 5.65, FOOT, 4.3) for u in (6.3, 11.9, 17.3, 23.0)]; h(BX1 - 20.2, BX1 - 9.4, BY1, BY1 + 4.7, FOOT, 4.3); h(BX1 - 33., BX1, BY1, BY1 + 7.4, FOOT, 1.30)
    m.hull_prism([(BX1 - 33., BY1 + 7.4), (BX1, BY1 + 7.4), (BX1, BY1 + 11.56), (BX1 - 33., BY1 + 11.56)], FOOT, [1.3, 1.3, .05, .05]); h(AX0 - 4.74, AX0, Q1 - 6.4, Q1 + 6.4, 4.55, 5.9); h(AX0 - 5.2, AX0, Q1 - 7.4, Q1 + 7.4, FOOT, 1.6); m.hull_ramp(AX0 - 8.26, AX0 - 5.2, Q1 - 7.4, Q1 + 7.4, FOOT, .1, 1.6, 'x'); [h(AX0 - 3.95, AX0 - 3.25, Q1 + v - .56, Q1 + v + .56, 0., 4.6) for v in (-5.2, -3.5, 3.5, 5.2)]
