"""What the lanes of the Old City are made of: ashlar walls between two corners, windows, doors, balconies, iron fences, steps, domes, carpets, lamps, pots.
Everything here is in metres with x to the east and y to the north; `side(p, q)` gives the axes of one wall (u along it, d out of it, z up; the house lies to the left of the way from p to q).
A model imports this file, lays its parts and calls `finish`. Stones, copings and doors are those of ../shirvanshah-palace/parts.py, rough masonry is kit/relief.py."""
import sys, os, time
import numpy as np
from math import sin, cos, pi, tau, atan2, hypot, radians, floor, ceil
here = os.path.dirname(os.path.abspath(__file__)); up = os.path.dirname(here); sys.path[:0] = [here, os.path.join(up, 'kit'), os.path.join(up, 'shirvanshah-palace')]
import mason as m, finestone as fs, relief, glb, parts as p, land
from parts import side, Opening, GOLD, SAND, PALE, GREY, BROWN, IRON, DARK, look, coping, floor as slabs, lid, reveal
from mason import lin
from relief import noise2, line, arc

WOODS = [lin(c) for c in ('5b3a22', '6e3b1e', '4a2a1a', '7a4a28')]; BLACK = (.022, .023, .025); STEEL = (.05, .055, .065); WHITE = lin('c9c6bd'); CLAY = lin('8c4a30'); LEAF = np.array([lin(c) for c in ('3f5226', '4c6130', '364622', '5a6e38')])
P_ = '../../shirvanshah-palace/textures/'; M_ = O_ = '../../old-city/textures/'
LOOK = {'HeroStone': (P_ + 'ashlar', 1., 1.), 'HeroRough': (M_ + 'worn', 1., 1.), 'HeroPave': (P_ + 'pave', 1., 1.), 'HeroCarved': (P_ + 'carved', 1., 1.), 'HeroWood': (P_ + 'wood', 1., 1.), 'HeroPane': (O_ + 'pane', 1., 1.), 'HeroCarpet': (O_ + 'carpet', 1., 1.),
        'HeroIron': (None, .5, .35), 'HeroDark': (None, .9, 0.), 'HeroPlain': (None, .7, 0.), 'HeroCoat': (None, .9, 0.), 'HeroLamp': (None, .3, 0.)}
STONES = ('HeroStone', 'HeroRough', 'HeroPave', 'HeroCarved')
m.CELLS = getattr(m, 'CELLS', (8, 4))

def start():
    m.TILE = 2.2; m.TONES = np.array([GOLD, SAND, PALE, SAND*.94, GREY]); m.TRIM = SAND*1.; m.MORTAR = GOLD*.5; m.rng = np.random.default_rng(5)

def finish(name, folder, argv, build, hull, tint=(1., 1., 1.), light=1., wet=2.5, reach=1.6, even=0., rain=.30, bare=False, grime=0.):
    """Lays the model, shades it, lets rain and soot run, writes <name>.glb and <name>Hit.glb. grime: dirt that splashes up from the lane, long dark runs and blotches on old walls. bare: the materials keep their names and places but carry no pictures (houses that share one set)."""
    words, opt = glb.options(argv); quick = 'quick' in words; t0 = time.time(); CALM[0] = even; start(); build(); S = m.store; m.gather(); print('laid', round(time.time() - t0), 's', sum(len(s['F']) for s in S.values()), 'triangles')
    ao = glb.shade(S, opt.get('gpu'), quick, reach=reach, samples=24); T = np.array(tint)*light
    for k, s in S.items():
        P, N, C, a = s['V'].astype(float), s['N'], s['C'].astype(float), np.clip(ao[k], 0, 1)
        if k in STONES:
            big, small, fine = glb.noise3(P, 6., 1), glb.noise3(P*[1, 1, .5], .95, 2), glb.noise3(P, .24, 3); C = C*1.64*np.array([1.01, .995, .93])*T; ups = np.clip(np.abs(N[:, 2]), 0, 1); wall = 1 - ups
            left = 1 - .26*(big - .45) - .13*(small - .45) - .09*(fine - .5); left *= 1 - .42*np.clip((.80 - a)/.80, 0, 1)*(.55 + .8*small)
            run = np.clip((glb.noise3(P*[1, 1, .10], .42, 6) - .46)/.3, 0, 1)*np.clip((P[:, 2] - wet)/1.3, 0, 1); left *= 1 - rain*run*wall
            left *= 1 - .12*np.clip(N[:, 2] - .5, 0, 1)*2*(.4 + big)
            C = m.soiled(C, np.clip(left, .14, 1.15)); warm = np.clip((glb.noise3(P, 2.4, 5) - .50)/.28, 0, 1)[:, None]; C = C*(1 + warm*np.array([.01, -.04, -.12]))
        elif k in ('HeroWood', 'HeroIron', 'HeroPlain', 'HeroCoat', 'HeroCarpet'): C = C*(.62 + .38*a[:, None])
        if k in ('HeroPlain', 'HeroCoat') and len(P): wall = 1 - np.clip(np.abs(N[:, 2]), 0, 1); run = np.clip((glb.noise3(P*[1, 1, .10], .5, 6) - .46)/.3, 0, 1)*np.clip((P[:, 2] - wet)/1.3, 0, 1); C = C*(1 - (.16*run*wall + .10*(glb.noise3(P, 2.6, 7) - .45)))[:, None]          # rain on plaster
        if grime and k in STONES + ('HeroCoat',) and len(P):
            wall = 1 - np.clip(np.abs(N[:, 2]), 0, 1); q = glb.noise3(P*[1, 1, .7], .55, 11); foot = np.exp(-np.clip(P[:, 2], 0, 9)/.55)*(.35 + 1.1*q); run = np.clip((glb.noise3(P*[1, 1, .06], .75 if k == 'HeroCoat' else .30, 12) - .52)/.25, 0, 1)*np.clip((glb.noise3(P, 2.2, 13) - .35)/.3, 0, 1); blot = np.clip((glb.noise3(P*[1, 1, .8], 1.7, 14) - .55)/.25, 0, 1)
            C = C*(1 - np.clip(grime*wall*(.75*foot + .50*run + .42*blot), 0, .74))[:, None]*(1 - grime*.10*np.clip(foot + run, 0, 1)[:, None]*np.array([-.2, .2, .9]))
        s['C'] = np.clip(C, 0, 1)
    if 'who' in opt: np.savez(opt['who'], c=np.concatenate([s['V'][s['F']].mean(1) for s in S.values()]), w=np.concatenate([s['W'] for s in S.values()]), names=np.array(m.makers))
    m.weld(); glb.count(S, int(opt.get('heavy', 8))); out = opt.get('out', os.path.join(folder, name + '.glb')); use = {k: ((None, *v[1:]) if bare else v) for k, v in LOOK.items() if k in S}
    print(out, round(glb.write(out, name, S, use, os.path.join(here, 'textures'), flat=(O_ + 'pane',), glow={'HeroLamp': (1., .72, .42)})/1e6, 1), 'MB in', round(time.time() - t0), 's'); hull(); glb.write_hull(out, name)

# --- walls ---------------------------------------------------------------------------------------------------------------------------------
COAT = ['HeroPlain']          # the material of plastered walls; houses that stand in several colours give it a name of its own
JOINT = [.004, .006]          # rounding of the edges and depth of the joints of cut stone
CALM = [0.]          # 0: stones of many shades, 1: all alike. Each model sets it (build.py)
def calm(f):
    def g(*q): t, o = f(*q); t = np.asarray(t); return t*(1 - CALM[0]) + t.reshape(-1, 3).mean(0)*CALM[0], o
    return g
def ashlar(a, b, z0, z1, holes=(), kind='smooth', seed=1, low=.27, high=.37, length=(.35, .85), deep=None, core=(.04, .04), zs=None, drips=True, d=0., coat=None):
    """A wall of cut stone from corner a to b with its openings filled. coat: a colour, then it is plastered: no joints, one even skin."""
    if coat is not None:
        t_ = np.asarray(coat, float)
        def skin(*q): t, o = look(kind, seed)(*q); g = np.random.default_rng(seed + len(t)).normal(1, .012, len(t)); return np.broadcast_to(t_, (len(t), 3))*(g[:, None, None] if np.ndim(t) == 3 else g[:, None]) if np.ndim(t) == 2 else np.broadcast_to(t_, np.shape(t))*g.reshape((-1,) + (1,)*(np.ndim(t) - 1)), np.asarray(o)*0
        with side(a, b) as L:
            fs.wall(0, L, z0, z1, d, [o.poly for o in holes], zs=fs.heights(z0, z1, *((.8, 1.1) if COAT[0] == 'HeroPlain' else (.30, .42)), seed), look=skin, seed=seed*31, bevel=.0005, sink=.0005, length=(.9, 1.5) if COAT[0] == 'HeroPlain' else (.30, .50), mat=COAT[0])
            for o in holes: o.fill()
        return
    with side(a, b) as L:
        zs = fs.heights(z0, z1, low, high, seed) if zs is None else zs; dr = [(0, L, z1, .30, .55)] if drips else []; dr += [(o.u - o.w/2, o.u + o.w/2, o.z0, .34, .5) for o in holes]
        fs.wall(0, L, z0, z1, d, [o.poly for o in holes], zs=zs, look=calm(look(kind, seed)), seed=seed*31, bevel=JOINT[0], sink=JOINT[1], length=length, drips=dr, deep=deep, core=core); p.EDGE[0] = .006
        for o in holes: o.fill()
        p.EDGE[0] = .007

def plain_wall(a, b, z0, z1, mat='HeroStone', tone=None, d=0., turn=False):
    """A flat wall without stones, for places nobody comes near. In strips, so that dirt can change."""
    with side(a, b) as L:
        n = max(1, round(L/2.)); us = np.linspace(0, L, n + 1); k = max(1, round((z1 - z0)/2.)); zs = np.linspace(z0, z1, k + 1)
        for x0, x1 in zip(us[:-1], us[1:]):
            for y0, y1 in zip(zs[:-1], zs[1:]): m.flat([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], d, mat, SAND*.9 if tone is None else tone, back=turn)

ROUGHS = [lin(c) for c in ('a08c6c', '8d7b60', 'b09b78', '7c6c56')]
def rough(P, top, high, seed=1, course=.20, lengths=(.20, .52), tone=None, lidded=True, wear=1., who='rough'):
    """Closed outline P (points against the clock) of unshaped old stones; `high` metres are laid as stones, below that it is plain. top: a height or (x, y) -> height is not possible; walls that step are several."""
    P = [np.array(q, float) for q in P]; P = P if m.area([tuple(q) for q in P]) > 0 else P[::-1]; runs = [line(P[i], P[(i + 1) % len(P)]) for i in range(len(P))]; path = relief.Path([(r, r) for r in runs], lambda z: 0.*np.asarray(z, float)); n = max(1, round(high/course)); zs = np.concatenate([[top - high - 2.], np.linspace(top - high, top, n + 1)]); T = np.array(ROUGHS); rng = np.random.default_rng(seed)
    def lk(c, x, y):
        k = c.n; c.d[:] = rng.normal(0, .016*wear, k); c.joint[:] = rng.uniform(.008, .030, k)*wear; c.lump[:] = .009*wear; c.round[:] = .006; c.ragged[:] = .014*wear; c.mat[:] = 'HeroRough'; t = T[rng.integers(0, 4, k)]*.5 + T.mean(0)*.5; c.tone[:] = (t if tone is None else np.asarray(tone)*np.ones((k, 3)))*(1 + rng.normal(0, .13, k).clip(-.3, .3))[:, None]*.95; c.plain[:] = (c.z0 + c.z1)/2 < top - high; c.d[c.plain] = 0.
    m_ = (T.mean(0) if tone is None else np.asarray(tone)); relief.lay(path, zs, lambda i, z, u: lengths, lk, (), seed, lambda z: (5, 4), wave=.02, who=who, mortar=m_*.72, mortar_mat='HeroRough', plaster=m_)
    if lidded: relief.lid(relief.lay.top, top, m_*.85, 'HeroRough', who='top')
    return path

def strip(a, b, wide):
    """Outline of a straight wall whose outer face runs from a to b, thick to the left."""
    a, b = np.array(a, float), np.array(b, float); t = (b - a)/np.linalg.norm(b - a); n = np.array([-t[1], t[0]])*wide; return [a, b, b + n, a + n]

def dome(x, y, r, z, high=None, seed=1, lantern=True, joint=1.5, size=(.34, .5)):
    """A low dome of small slabs with light mortar, on its roof, with a pierced knob for light."""
    h = high or r*.92; keep, fs.JOINT = fs.JOINT, joint; n = max(6, round(r*4.2)); f = lambda t: (r*cos(t*pi/2*.985), z - .05 + (h + .05)*sin(t*pi/2*.985))
    try: fs.spun(x, -y, f, n, lambda *a: (lambda t, o: (t.mean(1, keepdims=True)*[.98, .92, .80]*1.02 + t*.06, o))(*look('smooth', seed)(*a)), seed, size=size, bevel=.022, sink=.004)
    finally: fs.JOINT = keep
    m.turned(x, -y, [(max((r - .022)*cos(t*pi/2), .002), z - .05 + (h + .026)*sin(t*pi/2)) for t in np.linspace(0, 1, 11)], 32, flat_sides=False, mat='HeroStone', tone=SAND*.5)          # a skin behind the joints
    if not lantern: m.turned(x, -y, [(r*.19, z + h - .12), (r*.18, z + h + .012), (r*.05, z + h + .035), (.002, z + h + .036)], 14, flat_sides=False, mat='HeroStone', tone=SAND)
    if lantern:
        s = .10 + .07*r; t = z + h; m.turned(x, -y, [(s*1.05, t - .10), (s*1.05, t + s*.5), (s*.95, t + s*1.2), (s*.7, t + s*1.75), (s*.3, t + s*2.05), (.002, t + s*2.1)], 14, flat_sides=False, mat='HeroStone', tone=PALE*.95)
        for i in range(7):
            a = tau*i/7 + .2
            for q, w in ((.55, 1.0), (1.15, .92)): m.boxes([(x + cos(a + q)*s*w, -y - sin(a + q)*s*w, t + s*q)], (s*.24, s*.24, s*.24), 'HeroDark', DARK, 0, turn=-(a + q))

# --- openings --------------------------------------------------------------------------------------------------------------------------------
def segment(u, w, z0, z1, rise):
    """Outline of a window under a flat arch. rise 0: straight; w/2: round."""
    if rise < .01: return m.rect(u, w, z0, z1)
    if rise >= w/2 - .01: return m.arch(u, w/2, z0, z1 - w/2, 12)
    R = (w*w/4 + rise*rise)/(2*rise); a = np.arcsin(w/2/R); return [(u - w/2, z0), (u + w/2, z0)] + [(u + R*sin(q), z1 - R + R*cos(q)) for q in np.linspace(a, -a, 9)]
def win(u, z0, w, h, rise=0., wood=0, cols=(.5,), bars=(.70,), deep=.20, kind=range(24), sill=True, frame=.07, grille=False, tone=None):
    wd = WOODS[wood] if np.ndim(wood) == 0 else np.asarray(wood); poly = segment(u, w, z0, z0 + h, rise)
    def f(o):
        reveal(o, deep + .12, tone); m.window(poly, -deep, cols, bars, frame=frame, sash=.045, wood=wd, kind=list(kind))
        m.flat([tuple(q) for q in m.grow(poly, .09)], -deep - .10, 'HeroDark', DARK)          # nobody sees past the frame into the empty house
        if sill: m.box(u - w/2 - .06, u + w/2 + .06, -deep - .04, .06, z0 - .09, z0 + .012, tone=PALE*.95, bevel=.008)
        if grille:
            for x in np.arange(u - w/2 + .10, u + w/2 - .05, .13): m.box(x - .008, x + .008, -.05, -.034, z0 + .01, z0 + h - rise*.75 - .02, mat='HeroIron', tone=BLACK, bevel=0)
            for z in np.arange(z0 + .25, z0 + h - rise - .05, .38): m.box(u - w/2 + .005, u + w/2 - .005, -.056, -.030, z - .009, z + .009, mat='HeroIron', tone=BLACK, bevel=0)
    return Opening(u, z0, w, h, f, poly)
def shopwin(u, z0, w, h, rise=0., wood=0, cols=(.33, .67), **k): return win(u, z0, w, h, rise, wood, cols, (.78,), kind=range(24, 32), sill=False, **k)
def door(u, z0, w, h, rise=0., wood=1, deep=.26, light=True, step=True):
    """Two panelled leaves, a pane above them, a knocker in the shape of a ring."""
    wd = WOODS[wood]; poly = segment(u, w, z0, z0 + h, rise); top = z0 + (min(h*.76, h - rise - .06) if light else h - rise*.6)
    def f(o):
        reveal(o, deep + .12, foot=True); a = m.grow(poly, .09); m.flat([tuple(q) for q in a], -deep - .10, 'HeroDark', DARK)
        if light: m.window([q for q in segment(u, w, top, z0 + h, rise)], -deep + .01, (.5,), (), frame=.06, wood=wd, kind=[0, 1, 5])
        for s in (-1, 1):
            x0, x1 = sorted((u + s*.006, u + s*(w/2 - .004))); m.box(x0, x1, -deep - .02, -deep + .02, z0 + .015, top, mat='HeroWood', tone=wd, bevel=.004); n = 3
            for i in range(n): c, e = z0 + .12 + (top - z0 - .16)*i/n, z0 + .04 + (top - z0 - .16)*(i + 1)/n; m.box(x0 + .09, x1 - .09, -deep + .015, -deep + .036, c, e, mat='HeroWood', tone=wd*1.12, bevel=.012)
            m.tube([(u + s*.10 + .045*sin(t), -deep + .055, z0 + 1.12 + .045*cos(t)) for t in np.linspace(0, tau, 11)], .008, 5, 'HeroIron', lin('6b5a30'))
        if step: m.box(u - w/2 - .12, u + w/2 + .12, -deep, .30, z0 - .17, z0 + .004, mat='HeroPave', tone=SAND*.85, bevel=.01)
    return Opening(u, z0, w, h, f, poly)
def niche_arch(u, z0, w, h, rise, fill): return Opening(u, z0, w, h, fill, segment(u, w, z0, z0 + h, rise))

def surround(u, z0, w, h, rise=0., wide=.16, out=.05, hood=None, tone=None):
    """A raised frame round a window; hood 'gable' or 'line' above it."""
    q = segment(u, w, z0, z0 + h, rise); p.around([tuple(v) for v in m.grow(q, .012)], [(0, -.015), (.004, out*.6), (.03, out), (wide - .03, out), (wide, out*.5), (wide, -.015)], 0., stone=.55, tone=tone)
    m.box(u - w/2 - wide - .035, u + w/2 + wide + .035, -.02, out + .032, z0 - .10, z0 + .006, tone=SAND if tone is None else tone, bevel=.01)
    if hood == 'gable':
        z = z0 + h + wide + .10; a = w/2 + wide + .06; m.solid([(u - a, z), (u + a, z), (u + a, z + .10), (u, z + .10 + a*.62), (u - a, z + .10)], 0., .10, tone=SAND); m.solid([(u - a*.7, z + .13), (u + a*.7, z + .13), (u, z + .13 + a*.42)], .10, .112, tone=SAND*.62)
    if hood == 'line': m.box(u - w/2 - wide - .05, u + w/2 + wide + .05, 0, .16, z0 + h + wide + .05, z0 + h + wide + .17, tone=SAND, bevel=.012)

def cornice(P, z, out=.35, high=.5, closed=False, tone=None, teeth=True):
    """A crowning cornice with small teeth along a line of corners (house to the left)."""
    p.run(P, [z]*len(P), [(0, 0), (.05, .02), (.05, .10), (out*.45, .18), (out*.5, .26), (out*.9, .30), (out, .36), (out, high - .06), (out - .05, high), (-.05, high + .01)], closed=closed, stone=.9, tone=tone)
    if teeth:
        for a, b in zip(P[:-1], P[1:]) if not closed else zip(P, [*P[1:], P[0]]):
            with side(a, b) as L: us = np.arange(.18, L - .1, .30); m.boxes([(u, .075, z + .16) for u in us], (.13, .15, .16), 'HeroStone', SAND*.96, 0)
def belt(P, z, out=.09, high=.20, closed=False, tone=None): p.run(P, [z]*len(P), [(0, 0), (out*.5, .02), (out, high*.35), (out, high*.75), (out*.4, high), (0, high)], closed=closed, stone=.9, tone=tone)

# --- iron, wood, small things ---------------------------------------------------------------------------------------------------------------------
def balcony(u, z, w, deep=.95, wood=1, high=.95, curls=True):
    """A small open balcony: a floor on two brackets, a rail of bent bars."""
    m.box(u - w/2, u + w/2, 0, deep, z - .14, z, mat='HeroWood', tone=WOODS[wood]*.9, bevel=.01); m.box(u - w/2 - .03, u + w/2 + .03, 0, deep + .03, z - .19, z - .13, mat='HeroWood', tone=WOODS[wood]*.7, bevel=.01)
    for s in (-1, 1): x = u + s*(w/2 - .18); m.tube([(x, .02, z - .75), (x, .25, z - .62), (x, .55, z - .38), (x, deep - .12, z - .19)], .035, 6, 'HeroIron', BLACK)
    a, b = u - w/2 + .03, u + w/2 - .03; rail = [(a, .02), (a, deep - .03), (b, deep - .03), (b, .02)]; bars([(x, d, z) for x, d in rail], high, curls)
def bars(Q, high=.95, curls=True, step=.12, posts=True, tone=BLACK):
    """An iron rail along points (u, d, z) with bars; curls: every bar bulges at the foot and two scrolls stand between."""
    Q = np.array(Q, float); m.tube(Q + [0, 0, high], .022, 6, 'HeroIron', tone) if len(Q) > 2 else m.tube(np.array([Q[0], (Q[0] + Q[1])/2, Q[1]]) + [0, 0, high], .022, 6, 'HeroIron', tone); O = Q[:, :2].mean(0)
    for a, b in zip(Q[:-1], Q[1:]):
        L = np.linalg.norm(b - a); n = max(1, round(L/step)); t = (b - a)/L; out = np.array([t[1], -t[0], 0]); out = out if out[:2]@((a + b)[:2]/2 - O) >= 0 else -out
        for i in range(n + 1):
            c = a + (b - a)*i/n; big = posts and i in (0, n)
            if big or not curls: m.boxes([tuple(c + [0, 0, high/2])], (.028 if big else .014, .028 if big else .014, high), 'HeroIron', tone, 0)
            else: m.tube([c + [0, 0, .0], c + out*.05 + [0, 0, .12], c + out*.10 + [0, 0, .28], c + out*.03 + [0, 0, .52], c + [0, 0, .70], c + [0, 0, high]], .0075, 4, 'HeroIron', tone)
        mid = np.array([a, (a + b)/2, b]); m.tube(mid + [0, 0, .06], .011, 4, 'HeroIron', tone); m.tube(mid + [0, 0, high - .12], .009, 4, 'HeroIron', tone)
def star_fence(P, z, high=1.05, gap=2.2, tone=STEEL, skip=()):
    """The black fences of the square: posts with a knob, panels of crossing bars that make stars. P: points (x, y); z: a height or (x, y) -> height."""
    h = z if callable(z) else (lambda x, y: z)
    for j, (a, b) in enumerate(zip(P[:-1], P[1:])):
        if j in skip: continue
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = max(1, round(L/gap)); Q = [a + (b - a)*i/n for i in range(n + 1)]
        for i, q in enumerate(Q):
            z0 = float(h(*q)); m.turned(q[0], -q[1], [(.045, z0 - .25), (.045, z0 + high + .06), (.075, z0 + high + .08), (.075, z0 + high + .11), (.03, z0 + high + .14), (.055, z0 + high + .20), (.05, z0 + high + .26), (.012, z0 + high + .33), (.002, z0 + high + .335)], 8, flat_sides=False, mat='HeroIron', tone=tone)
            if i == n: continue
            r = Q[i + 1]; z1 = float(h(*r)); f = lambda s, k: (q[0] + (r[0] - q[0])*s, -(q[1] + (r[1] - q[1])*s), (z0 + (z1 - z0)*s) + k); l = L/n; tb = lambda A, B, w: m.tube([f(*A), f((A[0] + B[0])/2, (A[1] + B[1])/2), f(*B)], w, 4, 'HeroIron', tone)
            for k in (.10, .22, high - .12, high): tb((0, k), (1, k), .013 if k < high else .02)
            c = max(2, round(l/.33)); lo, hi = .22, high - .12
            for e in range(c): s0, s1 = e/c, (e + 1)/c; sm = (s0 + s1)/2; tb((s0, lo), (s1, hi), .0065); tb((s0, hi), (s1, lo), .0065); tb((s0, (lo + hi)/2), (sm, hi), .0065); tb((sm, hi), (s1, (lo + hi)/2), .0065); tb((s1, (lo + hi)/2), (sm, lo), .0065); tb((sm, lo), (s0, (lo + hi)/2), .0065)
def chain_posts(P, z, high=.85, gap=1.9):
    """Low eight-sided stone posts with a black chain between them."""
    h = z if callable(z) else (lambda x, y: z); Q = []
    for a, b in zip(P[:-1], P[1:]): a, b = np.array(a, float), np.array(b, float); n = max(1, round(np.linalg.norm(b - a)/gap)); Q += [a + (b - a)*i/n for i in range(n)]
    Q.append(np.array(P[-1], float))
    for q in Q: z0 = float(h(*q)); m.turned(q[0], -q[1], [(.13, z0 - .3), (.13, z0 + .08), (.10, z0 + .11), (.095, z0 + high - .16), (.075, z0 + high - .13), (.125, z0 + high - .06), (.115, z0 + high), (.002, z0 + high + .02)], 8, mat='HeroStone', tone=SAND*.93)
    for a, b in zip(Q[:-1], Q[1:]): za, zb = float(h(*a)), float(h(*b)); m.tube([(a[0] + (b[0] - a[0])*t, -(a[1] + (b[1] - a[1])*t), za + (zb - za)*t + high - .14 - .30*4*t*(1 - t)) for t in np.linspace(.05, .95, 9)], .017, 5, 'HeroIron', BLACK)
def lamp_wall(u, z, d=0.):
    """A lantern on a scrolled bracket."""
    m.box(u - .04, u + .04, d, d + .03, z - .35, z + .12, mat='HeroIron', tone=BLACK, bevel=.006); m.tube([(u, d + .02, z), (u, d + .30, z + .06), (u, d + .58, z)], .014, 6, 'HeroIron', BLACK); m.tube([(u, d + .02, z - .28), (u, d + .20, z - .22), (u, d + .32, z - .08), (u, d + .27, z), (u, d + .20, z - .04)], .011, 5, 'HeroIron', BLACK); lantern(u, d + .58, z - .02)
def lantern(u, d, z, s=1.):
    """The glass and its cap, foot at z."""
    m.turned(u, d, [(.002, z - .06*s), (.05*s, z - .03*s), (.06*s, z), (.10*s, z + .03*s)], 6, mat='HeroIron', tone=BLACK); m.turned(u, d, [(.085*s, z + .03*s), (.14*s, z + .30*s), (.10*s, z + .36*s), (.002, z + .38*s)], 6, mat='HeroLamp', tone=(.80, .74, .62)); m.turned(u, d, [(.17*s, z + .30*s), (.175*s, z + .325*s), (.10*s, z + .42*s), (.045*s, z + .47*s), (.03*s, z + .55*s), (.002, z + .60*s)], 6, mat='HeroIron', tone=BLACK)
def lamp_post(x, y, z, high=3.6, heads=1):
    """The black street lamp of the Old City: a fluted foot, a thin post, one lantern or three globes."""
    m.turned(x, -y, [(.17, z - .4), (.17, z + .12), (.13, z + .18), (.11, z + .55), (.075, z + .62), (.06, z + .70), (.045, z + .85), (.038, z + high - .35), (.06, z + high - .30), (.03, z + high - .22), (.03, z + high)], 12, flat_sides=False, mat='HeroIron', tone=BLACK)
    if heads == 1: lantern(x, -y, z + high, 1.35)
    else:
        for i in range(heads):
            a = tau*i/heads + .4; e = lambda r, h: (x + cos(a)*r, -y - sin(a)*r, z + high + h); m.tube([e(0, -.25), e(.18, -.33), e(.34, -.22), e(.40, -.02)], .018, 6, 'HeroIron', BLACK); r = .15; c = e(.40, .02); m.turned(c[0], c[1], [(.05, c[2] - .02), (.055, c[2] + .01)] + [(max(r*sin(t), .002), c[2] + .15 - r*cos(t)) for t in np.linspace(.45, pi, 10)], 18, flat_sides=False, mat='HeroLamp', tone=(.82, .80, .74))
def aircon(u, z, d=0.):
    m.box(u - .40, u + .40, d + .06, d + .34, z, z + .55, mat='HeroPlain', tone=WHITE*.95, bevel=.02); q = m.disc(u - .10, z + .27, .20, 18); m.flat(q, d + .343, 'HeroDark', (.05, .05, .05)); m.boxes([(u + s*.3, d + .15, z - .03) for s in (-1, 1)], (.04, .34, .05), 'HeroIron', STEEL, 0)
    for r in (.07, .13, .19): m.tube([(u - .10 + r*cos(t), d + .348, z + .27 + r*sin(t)) for t in np.linspace(0, tau, 15)], .004, 4, 'HeroPlain', WHITE*.8)
def pipe(u, z0, z1, d=0., r=.05, tone=None):
    t = lin('9a917f') if tone is None else tone; m.tube([(u, d + r + .03, z1), (u, d + r + .03, (z0 + z1)/2), (u, d + r + .03, z0 + .25), (u, d + r + .16, z0 + .08)], r, 8, 'HeroPlain', t)
    for z in np.arange(z0 + .6, z1, 1.9): m.box(u - r - .02, u + r + .02, d, d + 2*r + .045, z - .02, z + .02, mat='HeroIron', tone=STEEL, bevel=0)
def carpet(Q, k, thick=.012, fold=0.):
    """A carpet between four corners (u, d, z), against the clock seen from the front; k: which of the eight."""
    Q = np.array(Q, float); n = np.cross(Q[1] - Q[0], Q[3] - Q[0]); n /= np.linalg.norm(n); a, b = 9, 13; s, t = np.meshgrid(np.linspace(0, 1, a), np.linspace(0, 1, b)); s, t = s.ravel(), t.ravel(); V = Q[0]*((1 - s)*(1 - t))[:, None] + Q[1]*(s*(1 - t))[:, None] + Q[2]*(s*t)[:, None] + Q[3]*((1 - s)*t)[:, None]
    w = fold*np.sin(s*9 + k)*(.35 + .65*(1 - t)); V = V + n*(thick + w + fold)[:, None] if fold else V + n*thick; uv = np.stack([(k % 4 + .004 + s*.992)/4, (k//4 + .002 + t*.996)/2], 1); F = m.grid_faces(a, b); g = np.cross(V[F[0][1]] - V[F[0][0]], V[F[0][2]] - V[F[0][0]]); F = np.asarray(F) if g@n > 0 else np.asarray(F)[:, ::-1]
    m.put('HeroCarpet', V, [n]*len(V), F, uv, (.95,)*3); m.put('HeroCarpet', V - n*thick*.9, [-n]*len(V), F[:, ::-1], uv, (.5,)*3)
    for r in ([*range(0, a)], [*range(a - 1, a*b, a)], [*range(a*b - 1, a*b - a - 1, -1)], [*range(a*b - a, -1, -a)]):
        e = V[r]; c = V.mean(0); d_ = np.cross(e[-1] - e[0], n); d_ /= np.linalg.norm(d_); d_ = d_ if d_@(e.mean(0) - c) > 0 else -d_; W = np.concatenate([e, e - n*thick*.9]); k_ = len(r); f = [x for i in range(k_ - 1) for x in ([i, i + 1, i + 1 + k_], [i, i + 1 + k_, i + k_])]; f = np.array(f); g = np.cross(W[f[0][1]] - W[f[0][0]], W[f[0][2]] - W[f[0][0]]); f = f if g@d_ > 0 else f[:, ::-1]; m.put('HeroCarpet', W, [d_]*len(W), f, np.concatenate([uv[r], uv[r]]), (.7,)*3)
def leaves(P, N, size, rng, tones=LEAF, mat='HeroPlain'):
    """Folded leaves on points."""
    n = len(P); size = np.broadcast_to(size, (n,)); a = rng.normal(size=(n, 3)); a -= (a*N).sum(1)[:, None]*N; a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(N, a); s = size[:, None]; C = np.repeat(np.asarray(tones)[rng.integers(0, len(tones), n)]*(.7 + .5*rng.random(n))[:, None], 4, 0)
    V = np.stack([P - a*s, P - b*s*.42 + N*s*.12, P + a*s, P + b*s*.42 + N*s*.12], 1).reshape(-1, 3); f = (np.array([[0, 1, 2], [0, 2, 3]])[None] + np.arange(n)[:, None, None]*4).reshape(-1, 3)
    for k in (1., -1.): relief.add(mat, V + np.repeat(N, 4, 0)*(.0012 if k > 0 else 0.), np.repeat(N, 4, 0)*k, f if k > 0 else f[:, ::-1], np.zeros((4*n, 2)), C*(1. if k > 0 else .8), who='leaves')
BLOOM = np.array([lin(c) for c in ('b8303f', 'c9486a', 'd8d2c4', 'c9a23a')])
def pot(x, y, z, r=.24, high=.34, seed=1, bloom=True, square=False, n=190):
    """A clay pot or a stone tub with a plant."""
    rng = np.random.default_rng(seed)
    if square: m.boxes([(x, -y, z + high/2)], (2*r, 2*r, high), 'HeroWood', lin('7a3f24'), .015); m.boxes([(x, -y, z + high - .02)], (2*r + .05, 2*r + .05, .05), 'HeroWood', lin('8a4a2c'), .01)
    else: m.turned(x, -y, [(r*.62, z - .01), (r*.68, z + .02), (r*.92, z + high*.8), (r*1.06, z + high*.82), (r*1.08, z + high), (r*.9, z + high), (r*.86, z + high - .05), (.002, z + high - .05)], 16, flat_sides=False, mat='HeroPlain', tone=CLAY)
    k = np.arange(n) + .5; h = 1 - 1.5*k/n; f = k*2.39996; q = np.sqrt(np.maximum(1 - h*h, 0)); N = np.stack([q*np.cos(f), q*np.sin(f), h], 1); P = np.array([x, y, z + high + r*.8]) + N*r*np.array([1.25, 1.25, 1.1])*(.75 + .3*rng.random(n))[:, None]; leaves(P, N, rng.uniform(.05, .085, n), rng)
    if bloom: j = rng.choice(n, n//4, False); leaves(P[j] + N[j]*.05, N[j], .035, rng, BLOOM[[seed % 4]])
def vine(P0, P1, z0, z1, d, seed=1, thick=260, side_=None):
    """Climbing leaves on a wall: inside side(), between u P0 and P1."""
    rng = np.random.default_rng(seed); n = int((P1 - P0)*(z1 - z0)*thick/4); u, z = rng.uniform(P0, P1, n), rng.uniform(z0, z1, n); keep = noise2(u, z, 1.1, seed) > .38; u, z = u[keep], z[keep]; o, eu, ed = m.here[-1]; q = o + u[:, None]*eu + (d + .05 + .12*rng.random(len(u)))[:, None]*ed + z[:, None]*np.array([0, 0, 1.]); N = ed + rng.normal(0, .45, (len(u), 3)); N /= np.linalg.norm(N, axis=1)[:, None]; leaves(q, N, rng.uniform(.06, .11, len(u)), rng)
def flight(a, b, wide, z0, z1, n, below=2, tone=None, seed=1, side_walls=False):
    """n steps from a towards b (their right edge), climbing from z0 to z1; the flight lies to the left. Solid down to the ground."""
    rng = np.random.default_rng(seed); t = SAND*.9 if tone is None else tone
    with side(a, b) as L:
        rise, tread = (z1 - z0)/n, L/n
        for i in range(-below, n):
            z = z0 + (i + 1)*rise; u = i*tread; e = L if i == n - 1 else u + tread + .03; cut = np.linspace(-wide, 0, max(2, round(wide/1.1)) + 1); cut[1:-1] += rng.uniform(-.15, .15, len(cut) - 2); m.box(u, e, -wide + .004, -.004, z0 - 1.6, z - .06, tone=t*.7, bevel=0)
            for c, d in zip(cut[:-1], cut[1:]): m.box(u - .025, e, c + .002, d - .002, z - .062, z, mat='HeroPave', tone=t*(1 + rng.normal(0, .05)), bevel=.008)
def bench(x, y, z, turn, long=1.6):
    """Wood on a cast frame; turn: the way it looks, degrees from east against the clock."""
    a = radians(turn); f = np.array([cos(a), sin(a)]); t = np.array([-f[1], f[0]]); c = np.array([x, y]); w = lin('6b4a33')
    with side(tuple(c - t*long/2), tuple(c + t*long/2), z):
        for i in range(4): m.box(0, long, .02 + i*.105, .11 + i*.105, .42, .455, mat='HeroWood', tone=w, bevel=.004)
        for i in range(3): m.box(0, long, -.075 - i*.022, -.045 - i*.022, .54 + i*.12, .63 + i*.12, mat='HeroWood', tone=w, bevel=.004)
        for u in (.12, long - .12): m.box(u - .022, u + .022, .38, .425, -.3, .60, mat='HeroIron', tone=BLACK, bevel=.004); m.box(u - .022, u + .022, -.045, .0, -.3, .52, mat='HeroIron', tone=BLACK, bevel=.004); m.box(u - .02, u + .02, -.03, .42, .375, .418, mat='HeroIron', tone=BLACK, bevel=.004); m.tube([(u, -.03, .45), (u, -.06, .62), (u, -.145, .92)], .02, 6, 'HeroIron', BLACK)
def bin_(x, y, z): m.turned(x, -y, [(.16, z), (.17, z + .02), (.19, z + .62), (.20, z + .64), (.20, z + .70), (.12, z + .74), (.002, z + .75)], 14, flat_sides=False, mat='HeroIron', tone=BLACK)
def street(x, y): return float(land.height(x, y))
