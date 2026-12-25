"""Dressed figures for house statues, on the clay of figure.py: a person as a list of poses (feet, arms, coat, head) and not as a hand-made shape.
Sizes as of a person 1.80 m tall. x to the right as the viewer sees them, y to the viewer, z up; `L` is the arm at the viewer's left, `R` the one at the right.
Example: national-library/figures.py."""
import numpy as np
from math import sin, cos, pi, tau
from figure import Clay, limb, bend, block, egg, cloth, head, hand, turn, full_beard

FINE = 1.                                            # below 1: coarser clay, for trials
MOST = (11500, 3600, 6600)                           # triangles of the body, the hands and the head
def clay(lo, hi, step): return Clay(lo, hi, step/FINE)
def drape(rows, folds, **k):
    """A garment with a few wide folds as given and many small ones between them."""
    return cloth(rows, [(n, a*1.25, b*1.4, s) for n, a, b, s in folds] + [(folds[0][0]*2 + 3, folds[0][1]*.30, .002, .4)], **k)


CHEST = [(.90, 0, -.01, .170, .125), (1.02, 0, 0, .160, .122), (1.12, 0, 0, .162, .124), (1.26, 0, .005, .188, .138), (1.38, 0, 0, .196, .130), (1.45, 0, -.01, .165, .105), (1.50, 0, -.02, .090, .080), (1.53, 0, -.025, .070, .070)]
FULL = [(.0, .262, .182), (.45, .246, .172), (.80, .230, .162), (1.15, .226, .155), (1.34, .236, .141), (1.44, .190, .116), (1.52, .102, .095)]          # a coat: height, half width, half depth


def shoes(b, feet):
    for x, y, out in feet: t = np.array([sin(out), cos(out), 0]); b.add(limb(np.array([x, y - .05, .045]) - t*.02, np.array([x, y, .036]) + t*.175, .050, .040), .03); b.add(block((x + t[0]*.065, y + t[1]*.065, .010), (.050, .150, .014), turn(out), .008), .01)


def trousers(b, feet, wide=.094, hem=.078, folds=.013, seed=0):
    """Two legs in cloth that breaks over the shoe, with a crease."""
    for i, (x, y, out) in enumerate(feet):
        hx = (-.085, .088)[i]; kx, ky = hx*.45 + x*.55, max(0, y) + .03; b.add(limb((hx, 0, .93), (kx, ky, .50), wide*1.10, wide*.86, folds*.35, 2.2, seed=seed + i), .04); b.add(limb((kx, ky, .50), (x, y + .01, .13), wide*.86, hem*.94, folds*.55, 3., seed=seed + i + 4), .03)
        b.add(limb((x, y + .005, .125), (x, y + .018, .100), hem*1.02, hem*1.06, folds*.8, 1.5, seed=seed + i + 9), .02); b.add(limb((kx, ky + .045, .80), (x*.8 + kx*.2, y + .062, .16), .016), .05)


def coat(b, hem, neck=1.52, wide=1., open_=None, folds=.018, seed=0, back=False, shell=.040):
    """From the shoulders down to `hem`. open_: half the angle left free in front, at the hem and at the chest (degrees), None for a closed one. back: a cloak that only covers the back."""
    Z = [hem] + [z for z, _, _ in FULL if z > hem + .08]; w, d = [np.interp(Z, [f[0] for f in FULL], [f[i] for f in FULL])*wide for i in (1, 2)]; y = np.interp(Z, [0, 1, 1.5], [-.045, -.040, -.033]); rows = [(z, 0, q, a, c) for z, q, a, c in zip(Z, y, w, d)]
    k = {} if open_ is None else dict(shell=shell, gap=lambda z: (np.interp(z, [hem, 1.15, 1.35, 1.5], [90 - open_[0], 90 - open_[1], 66, 78]), np.interp(z, [hem, 1.15, 1.35, 1.5], [90 + open_[0], 90 + open_[1], 114, 102])))
    if back: k = dict(shell=shell, gap=lambda z: (np.interp(z, [hem, 1.35, 1.5], [5, 18, 60]), np.interp(z, [hem, 1.35, 1.5], [175, 162, 120])))
    b.add(drape(rows, ((13, folds, .005, 1.), (6, folds*.8, .004, .6)), rim=.006, hem=.010, seed=seed, **k), .010)
    if open_ and not back and open_[1] > 3:           # a rolled edge along both sides of the opening, so that it casts a shadow
        for e in (-1, 1):
            Q = []
            for z in np.linspace(hem + .01, 1.30, 7): q = np.radians(np.interp(z, [hem, 1.15, 1.35], [open_[0], open_[1], 24])); a, c, y0 = np.interp(z, Z, w), np.interp(z, Z, d), np.interp(z, Z, y); Q.append((e*a*sin(q), y0 + c*cos(q) + .006, z))
            for g in bend(Q + [(e*.066, .118, 1.44)], .019): b.add(g, .006)


def jacket(b, hem=.80, open_=(26, 9), seed=0, wide=1., lapel=.085, buttons=1):
    """A suit jacket with lapels, flaps and buttons over shirt and tie."""
    b.add(cloth([(z, 0, x, a, c) for z, x, a, c in ((.90, -.015, .168, .118), (1.12, -.008, .160, .116), (1.38, -.006, .192, .124), (1.50, -.02, .092, .082))], ((5, .004, .003, .5),), seed=seed), .02); coat(b, hem, wide=wide*.96, open_=open_, folds=.010, seed=seed)
    for e in (-1, 1): b.add(block((e*.066, .128, 1.345), (lapel*.50, .010, .125), turn(e*.42, .10, e*.24), .006), .008); b.add(block((e*.070, .100, 1.478), (.038, .010, .030), turn(e*.55, .35, e*.45), .005), .008); b.add(block((e*.150, .118, hem + .20), (.052, .010, .020), turn(-e*.62), .005), .004)
    b.add(limb((0, .133, 1.44), (0, .150, 1.22), .016, .026), .006)
    for i in range(buttons): b.add(egg((0, .166, 1.08 - .11*i), .013), .004)


def sleeve(b, arm, r=(.080, .066, .049), creases=.020, seed=0, cuff=.006):
    """An arm in cloth. arm: shoulder, elbow, wrist."""
    a, e, w = [np.array(p, float) for p in arm]; a = a*[.93, 1, 1]; b.add(limb(a, e, r[0], r[1], creases*.8, 3.2, seed=seed), .04); b.add(limb(e, w, r[1], r[2], creases, 3.6, seed=seed + 3), .03); t = (w - e)/np.linalg.norm(w - e); b.add(limb(w - t*.05, w - t*.004, r[2] + cuff*.5, r[2] + cuff), .008)


def wavy(high=.98, thick=.36, sides=.17, back=.0, part=0.):
    """Hair combed back in thick waves. back: how far it falls behind."""
    def fn(at_, k, s, R):
        k.add(egg(at_(0, -.09, .70), np.array([thick, .415, .355])*s, R), .02*s)
        for i in range(7): u = (i - 3)/3; [k.add(g, .012*s) for g in bend([at_(u*.24 + part, .28 - .08*u*u, .85), at_(u*.27 + part, .22 - .10*u*u, high - .06*u*u), at_(u*.30 + part, .0, high + .06 - .10*u*u), at_(u*.33, -.27, high - .06 - .14*u*u)], [.040*s, .062*s, .062*s, .05*s])]
        for e in (-1, 1): k.add(egg(at_(e*.312, .0, .60 - back*.3), np.array([.055, .15, sides + back*.45])*s, R), .02*s)
        if back: k.add(egg(at_(0, -.26, .45 - back*.25), np.array([.33, .19, .25 + back*.4])*s, R), .04*s)
    return fn


def smooth_hair(at_, k, s, R):
    """Short hair, parted."""
    k.add(egg(at_(0, -.10, .665), np.array([.350, .405, .365])*s, R), .02*s); k.add(egg(at_(.05, .14, .86), np.array([.25, .16, .11])*s, R), .03*s)
    for e in (-1, 1): k.add(egg(at_(e*.300, .05, .57), np.array([.040, .11, .14])*s, R), .02*s)


def fur_hat(high=1.08, wide=.40, lean=0.):
    """A hat of curly lambskin."""
    def fn(at_, k, s, R):
        k.add(limb(at_(0, -.06, .74), at_(lean, -.09, high - .10), wide*s, wide*.93*s), .02*s); k.cut(block(at_(lean, -.09, high + .47), np.array([.6, .6, .44])*s, R, .02*s), .10*s); r = np.random.default_rng(4)
        for i in range(70): a, z = r.uniform(0, tau), r.uniform(.66, high - .07); k.add(egg(at_(lean*(z - .7)*2 + wide*.97*sin(a), -.075 + wide*.97*cos(a), z), .050*s), .012*s)
        for i in range(16): a, q = r.uniform(0, tau), r.uniform(0, wide*.8); k.add(egg(at_(lean + q*sin(a), -.09 + q*cos(a), high - .01), .052*s), .012*s)
    return fn


def turban(tail=0):
    """Cloth wound round the head; tail: -1 or 1, an end hangs down on that side."""
    def fn(at_, k, s, R):
        k.add(egg(at_(0, -.07, .84), np.array([.37, .42, .26])*s, R), .02*s)
        for i, z in enumerate((.70, .78, .87, .95)): q = (.385, .40, .385, .30)[i]; pts = [at_(q*sin(t), -.07 + q*1.12*cos(t), z + .055*sin(t + i*2.2)) for t in np.linspace(0, tau, 13)]; [k.add(g, .010*s) for g in bend(pts, .066*s)]
        if tail: [k.add(g, .02*s) for g in bend([at_(tail*.36, .0, .72), at_(tail*.41, .03, .35), at_(tail*.36, .07, -.05), at_(tail*.33, .10, -.32)], [.06*s, .085*s, .08*s, .05*s])]
    return fn


HANG = lambda e, out=.30: ((e*.215, -.02, 1.39), (e*out, -.02, 1.125), (e*(out - .01), .05, .885), (0, .16, -1), (-e, .1, 0), .5)
def person(feet, dress, L, R, face, more=None, on_head=None, belly=0.):
    """feet: two (x, y, turned out). dress(b): lays the clothes. L, R: shoulder, elbow, wrist, way of the hand, way of the palm, how closed it is. face: what `figure.head` takes, with c and s.
    more(b, h): things on the body and in the hands. Returns skins for figure.lay."""
    b = clay((-.62, -.34, 0), (.62, .46, 1.72), .0112); shoes(b, feet); dress(b); h = clay((-.62, -.20, .55), (.62, .50, 2.05), .0068); torso = cloth([(z, x, y - .012*(1 - belly) + belly*max(0, 1 - abs(z - 1.05)/.3)*.04, a*.96 + belly*.02, c*.90 + belly*.03) for z, x, y, a, c in CHEST], ((6, .006, .003, .6),), seed=3); b.add(torso, .012)
    for i, (arm, e) in enumerate(((L, -1), (R, 1))):
        if arm: sleeve(b, arm[:3], seed=11 + 7*i); hand(h, arm[2], arm[3], arm[4], .186, arm[5], .08, e)
    if more: more(b, h)
    f = clay((-.24, -.26, 1.34), (.24, .28, 2.04), .0056); face = dict(face); c, s = face.pop('c', (0, .010, 1.548)), face.pop('s', .270); head(c, s, f, **face)
    return [b.skin(MOST[0]), h.skin(MOST[1]), f.skin(MOST[2])]
