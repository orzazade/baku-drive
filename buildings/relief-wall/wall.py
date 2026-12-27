"""The relief wall on Rashid Behbudov street: a low wall with small brown tiles, behind it concrete plates in pairs, a low one with a flag and a taller one with a coat of arms.
x up the street, y away from it, z up from the pavement. Everything is laid level first and then sheared to the slope of the street, upright lines stay upright."""
import numpy as np
from math import tau, pi
import mason, bodies as b
from faced import Side, lin
from places import ONE, GRADE

FOOT, CAP, UNDER = -2.6, 1.15, 1.33                                  # foot, top of the low wall, underside of the plates
SAND, LEDGE, TILE, STEEL = np.array([.270, .232, .150]), np.array([.235, .200, .145]), np.array([1., 1., 1.]), lin('4a4844')
dice = np.random.default_rng(1)


def low(s, u0, u1):
    """The low wall: plinth, a band of small tiles, a ledge that stands out on both sides."""
    s.box(u0, u1, -.42, .10, FOOT, .16, 'HeroStone', LEDGE*.75); s.box(u0, u1, -.36, .055, .16, .27, 'HeroStone', LEDGE*.95); s.box(u0, u1, -.32, 0., .27, .93, 'HeroStep', TILE); s.box(u0, u1, -.36, .05, .93, 1.0, 'HeroStone', LEDGE*.9)
    n = max(1, round((u1 - u0)/1.4)); e = np.linspace(u0, u1, n + 1); s.box(e[:-1] + .003, e[1:] - .003, -.42, .12, 1.0, CAP, 'HeroStone', LEDGE*(1.05 + dice.normal(0, .03, n))[:, None])


def wave(P, n=9):
    """A soft line through the points P (Catmull-Rom)."""
    P = np.array(P, float); Q = np.vstack([2*P[0] - P[1], P, 2*P[-1] - P[-2]]); t = np.linspace(0, 1, n, endpoint=False)[:, None]; out = [.5*(2*Q[i] + (Q[i + 1] - Q[i - 1])*t + (2*Q[i - 1] - 5*Q[i] + 4*Q[i + 1] - Q[i + 2])*t**2 + (3*Q[i] - Q[i - 1] - 3*Q[i + 1] + Q[i + 2])*t**3) for i in range(1, len(P))]; return [tuple(q) for q in np.vstack(out + [P[-1:]])]


def ridge(s, P, o, wide=.085, out=.035, tone=SAND):
    """A raised line of the cloth: three faces, thin at both ends."""
    P = np.array(wave(P)); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; m = np.stack([-d[:, 1], d[:, 0]], 1); k = np.sin(np.linspace(0, pi, len(P)))**.5; w = np.array([-1., -.45, .45, 1.])*wide/2; h = np.array([-.006, 1., 1., -.006]); U = P[:, None, 0] + m[:, None, 0]*w; Z = P[:, None, 1] + m[:, None, 1]*w; s.surface(U, Z, o + np.where(h > 0, h*out*k[:, None] - .003, -.006), 'HeroStone', tone)


def flag(s, o, kind):
    """The cloth, 6 cm before its plate. kind 0: three folds hang from the staff on the left; 1: the end flutters on the right."""
    t, i = SAND*1.03, SAND*.8
    if kind:
        s.plate([(.22, 1.86)] + wave([(.22, 1.86), (.75, 1.78), (1.35, 1.80), (2.1, 2.02), (2.62, 2.08), (2.95, 1.92)])[1:] + [(3.0, 2.12)] + wave([(3.02, 2.42), (3.3, 2.36), (3.62, 2.16), (3.82, 1.96)]) + [(3.86, 2.3)] + wave([(3.88, 2.62), (4.2, 2.58), (4.55, 2.40), (4.85, 2.16)]) + [(4.92, 3.45)] + wave([(4.92, 3.45), (4.3, 3.66), (3.5, 3.76), (2.4, 3.70), (1.4, 3.64), (.7, 3.68), (.20, 3.56)])[1:], o - .03, o + .075, 'HeroStone', t, i)
        ridge(s, [(.3, 3.18), (1.0, 3.30), (1.9, 3.24), (3.0, 3.30), (4.0, 3.26), (4.8, 3.02)], o + .075, tone=t); ridge(s, [(.3, 2.72), (1.0, 2.80), (1.9, 2.74), (3.0, 2.84), (3.9, 2.80), (4.8, 2.58)], o + .075, tone=t); ridge(s, [(.36, 1.95), (.42, 2.6), (.30, 3.46)], o + .075, .06, .03, t)
    else:
        s.plate([(.26, 2.50)] + wave([(.26, 2.50), (.45, 2.56), (.66, 2.46), (.90, 2.44)])[1:] + [(4.9, 2.2), (4.9, 3.55)] + wave([(4.9, 3.55), (4.0, 3.70), (3.0, 3.92), (1.9, 4.02), (.9, 4.0), (.45, 3.88), (.26, 3.6)])[1:], o - .03, o + .055, 'HeroStone', t*.98, i)
        s.plate([(.92, 2.14)] + wave([(.92, 2.14), (1.15, 2.20), (1.5, 2.12), (1.84, 2.04)])[1:] + [(4.885, 1.9), (4.885, 3.18)] + wave([(4.885, 3.18), (4.0, 3.30), (3.0, 3.48), (2.0, 3.52), (1.3, 3.50), (.92, 3.38)])[1:], o + .05, o + .105, 'HeroStone', t, i)
        s.plate([(1.86, 1.88)] + wave([(1.86, 1.88), (2.2, 1.95), (2.7, 1.86), (3.4, 1.70), (4.2, 1.62), (4.87, 1.60)])[1:] + [(4.87, 2.72)] + wave([(4.87, 2.72), (4.1, 2.84), (3.2, 3.02), (2.4, 3.06), (1.86, 2.98)])[1:], o + .10, o + .155, 'HeroStone', t*1.02, i)


def arms(s, u, z, o, kind):
    """A shield with a bent frame and a relief of our own: a tower, a sun over waves, a tree, mountains, a ship, a jug. Not the arms of any real town."""
    n, m = 60, 92; w, h = .70, 1.10; x, y = np.meshgrid(np.linspace(-1.12, 1.12, n), np.linspace(-1.12, 1.12, m)); form = kind % 3
    rim = np.maximum(np.abs(x) + .035*np.cos(y*pi*2.5 + form*pi), np.abs(y) + .03*np.cos(x*pi*2)) if form < 2 else (np.abs(x)**4 + np.abs(y)**4)**.25 + .03*np.cos(np.arctan2(y, x)*8)
    body = 1/(1 + np.exp((rim - 1.0)*60)); bow = np.exp(-((rim - .91)/.045)**2) + .6*np.exp(-((rim - .76)/.03)**2); q = lambda c, k=55.: 1/(1 + np.exp(-c*k)); R = np.hypot(x, y - .25); pic = kind % 6
    if pic == 0: g = q(.20 - np.abs(x))*q(.55 - np.abs(y)) + q(.26 - np.abs(x))*q(.09 - np.abs(y - .52)) - .5*q(.07 - np.abs(x))*q(.2 - np.abs(y + .35)) + .6*q(.08 - np.abs(y + .62 + .05*np.sin(x*12)))*q(.7 - np.abs(x))
    elif pic == 1: g = q(.24 - R) + .5*q(np.cos(np.arctan2(y - .25, x)*12) - .1, 8)*q(.5 - R)*q(R - .27) + .6*sum(q(.05 - np.abs(y + a + .05*np.sin(x*11 + a*9)))*q(.72 - np.abs(x)) for a in (.35, .52, .69))
    elif pic == 2: g = q(.06 - np.abs(x))*q(.55 - np.abs(y + .1)) + .8*q(.42 - np.hypot(x, y - .3) + .06*np.sin(x*21)*np.sin(y*19)) + .5*q(.07 - np.abs(y + .62))*q(.6 - np.abs(x))
    elif pic == 3: g = .8*q(.35 - np.abs(x + .2) - .55*(y + .3), 40)*q(y + .45) + .6*q(.30 - np.abs(x - .3) - .6*(y + .3), 40)*q(y + .45) + .7*q(.12 - np.hypot(x - .3, y - .5)) + .5*q(.06 - np.abs(y + .62))*q(.7 - np.abs(x))
    elif pic == 4: g = .9*q(.45 - np.hypot(x, (y - .05)*1.0))*q(-.12 - y) + .8*q(x*1. + .02)*q(.42 - x - .55*(y + .1), 40)*q(y + .06) + .7*q(.035 - np.abs(x + .02))*q(.42 - np.abs(y - .28)) + .5*sum(q(.04 - np.abs(y + a + .04*np.sin(x*12 + a*7)))*q(.72 - np.abs(x)) for a in (.52, .68))
    else: g = .9*q(.36 - np.hypot(x, (y + .15)*.85)) + .8*q(.11 - np.abs(x))*q(.3 - np.abs(y - .32)) + .7*q(.2 - np.abs(x))*q(.05 - np.abs(y - .6)) + .5*np.exp(-((np.hypot(x - .33, y - .15) - .2)/.05)**2)*q(x - .2)
    H = body*(.05 + .045*bow + .075*np.clip(g, 0, 1.2)*q(.72 - rim, 30)) - .012; s.surface(u + x*w, z + y*h, o + H, 'HeroStone', SAND*(.62 + .42*np.clip((H - .03)/.09, 0, 1))[..., None])
    s.box(u - .30, u + .30, -.02 + o, o + .05, z - 1.42, z - 1.28, 'HeroStone', SAND*.8); s.box(u - .16, u + .16, -.02 + o, o + .07, z - 1.45, z - 1.25, 'HeroStone', SAND*.78)


def panel(s, k):
    """Panel k of the wall: its left end stands 30 cm further out than its right one, so that every joint is a dark step."""
    q = Side(s.at(.04, -.62), s.at(ONE - .05, -.92)); t = SAND*(1 + dice.normal(0, .02)); L = q.L; edge = t*.82; c = lambda u0, u1, a, z, sag: [(u, a + (z - a)*(u - u0)/(u1 - u0) - sag*np.sin(pi*(u - u0)/(u1 - u0))) for u in np.linspace(u0, u1, 13)]
    q.plate([(3.75, UNDER), (L, UNDER)] + c(3.75, L, 4.95, 4.42, -.07)[::-1], -.12, .0, 'HeroStone', t*.98, edge); q.plate([(0, UNDER - .02), (5.02, UNDER - .02)] + c(0, 5.02, 4.32, 4.02, .05)[::-1], .02, .15, 'HeroStone', t, edge)
    flag(q, .15, k % 2); arms(q, 6.36, 2.98, 0., k)
    u = np.array([.5, 2.4, 4.4, 5.9, L - .5]); q.box(u - .03, u + .03, -.24, -.125, FOOT + .5, 4.0, 'HeroPaint', STEEL); q.box(.3, 4.6, -.22, -.14, 3.2, 3.3, 'HeroPaint', STEEL); q.box(4.0, L - .3, -.215, -.145, 3.9, 3.98, 'HeroPaint', STEEL); q.box([.45, 2.35, 4.35], [.55, 2.45, 4.45], -.125, .025, [3.2]*3, [3.3]*3, 'HeroPaint', STEEL)


def lay(p):
    global dice
    n = p['panels']; L = n*ONE; s = Side((-L/2, 0), (L/2, 0)); dice = np.random.default_rng(40 + p['first']); low(s, -p['before'], L + p['after'])
    for i in range(n): panel(s.part(i*ONE, (i + 1)*ONE), p['first'] + i)


def shear():
    """Lays the wall on the slope of the street."""
    for S in mason.store.values(): S['V'] = np.asarray(S['V'], float).copy(); S['V'][:, 2] += GRADE*S['V'][:, 0]


def hull(p):
    L = p['panels']*ONE; x0, x1 = -L/2 - p['before'], L/2 + p['after']; mason.hull.clear()
    for a, c, y0, y1, z in ((x0, x1, -.12, .42, CAP), (-L/2, L/2, .43, 1.05, 4.6)): mason.hull_prism([(a, y0), (c, y0), (c, y1), (a, y1)], FOOT, [z + GRADE*a, z + GRADE*c, z + GRADE*c, z + GRADE*a])
