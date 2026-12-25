"""Big plain houses of sawn stone with rows of windows: schools, institutes, offices of the years 1950 to 2000. Built on mason.py, painted.py and hotel.py.

Everything is in the axes of the house: x to the right of the front, y to the back, z up. Lines on the ground are walked so that the outside lies to the right.
`dress` sets the stone. `facade` lays one straight wall of stones round its windows, `win` makes a window for it, `rows` a whole field of them. `along` runs a moulding round corners,
`pipe`, `cooler` and `tilted` are the small things on such walls. `porch` is a flat roof over a door with a slanted or hollow front, `flight` a stair, `redroof` a low roof with small gables.
An example is `state-university/`."""
import numpy as np
from math import hypot, pi, tau, cos, sin
from contextlib import contextmanager
import mason as m, painted as P, hotel as H, metalroof, carve as c, letters

dice = np.random.default_rng(1964)      # own dice
WHITE, BRONZE, DARK, STEEL = np.array([.56, .57, .56]), np.array([.050, .046, .042]), np.array([.012, .013, .014]), np.array([.40, .41, .40])


def dress(stone, spread=((1., .30), (.94, .24), (1.06, .22), (.89, .14), (1.10, .10)), hue=.03, seed=1964, mortar=.52):
    """The colour of the stone (linear), how much its blocks differ in light (factor, share) and in hue, mortar: light of the joints. Starts all dice anew."""
    global dice, STONE
    STONE = np.asarray(stone, float); r = np.random.default_rng(seed); dice = np.random.default_rng(seed + 1); H.dice = np.random.default_rng(seed + 2); metalroof.dice = np.random.default_rng(seed + 3); m.rng = np.random.default_rng(seed + 4)
    m.SHARE = np.array([s for _, s in spread]); m.TONES = np.array([STONE*f*(1 + r.normal(0, hue)*np.array([.4, 0, -1.])) for f, _ in spread]); m.TRIM = STONE*1.02; m.MORTAR = STONE*mortar


def wide(a, b): return hypot(b[0] - a[0], b[1] - a[1])


@contextmanager
def tones(stone):
    """Other stone for a while: a band, a porch, a foot."""
    old = m.TONES, m.TRIM, m.MORTAR; f = np.asarray(stone, float)/m.TRIM; m.TONES, m.TRIM, m.MORTAR = m.TONES*f, m.TRIM*f, m.MORTAR*f
    try: yield
    finally: m.TONES, m.TRIM, m.MORTAR = old


# --- walls and windows -------------------------------------------------------------------------------------------------------------------------------------
def win(u, w, z0, z1, wood=WHITE, kind=None, cols=(.5,), bars=(), frame=None, wide=.05, out=.006, deep=.17, edge=.055, bar=.05, sill=.05, open=0., foot=True):
    """One window: middle u, width w, z0 to z1. wide, out: the border round it (.05 and .006: just the cut edge of the stone). sill: how far the ledge under it stands out (0: none).
    open: chance that one sash hangs open."""
    p = H.rect(u, w, z0, z1)
    def lay():
        t = m.TRIM if frame is None else np.asarray(frame); reveal(p, t, wide, out, deep); m.window(p, -deep, cols, bars, edge, bar, np.asarray(wood)*H.dice.uniform(.93, 1.05), kind, .06)
        if sill: H.side_view([(-deep + .02, z0 - .05), (sill, z0 - .055), (sill, z0 - .012), (-deep + .02, z0 + .012)], u - w/2 - .035, u + w/2 + .035, t*dice.uniform(.86, .98))
        if open and dice.random() < open:
            us = [0, *cols, 1.]; i = int(dice.integers(0, len(us) - 1)) if len(us) < 4 else 1; top = z0 + (z1 - z0)*(min(bars) if bars and min(bars) > .5 else 1.) - .03; tilted(u - w/2 + w*us[i] + .035, u - w/2 + w*us[i + 1] - .035, z0 + .05, top, -deep, wood, kind)
    return H.Cell(p, lay)


def reveal(p, t, wide, out, deep):
    """The cut edge of the wall round a window and the dark sheet behind it; with `wide` from .10 on a raised frame as well."""
    if wide >= .10: H.surround(p, t, wide, out, deep, False); return
    m.around(m.grow(p, -.003), [(0, -deep - .10), (0, .003), (.03, .003), (.034, -.03)], 0., skip_foot=False, tone=np.asarray(t)*dice.uniform(.90, 1.02), stone=9.); m.flat([tuple(x) for x in m.grow(p, .03)], -deep - .095, 'HeroStone', DARK)


def tilted(u0, u1, z0, z1, d, wood, kind=None, lean=None):
    """A sash that hangs out at its foot, hinged at the top."""
    l = dice.uniform(.10, .24) if lean is None else lean; t = np.arctan2(l, z1 - z0); f = np.array([0, sin(t), -cos(t)]); n = np.array([0, cos(t), sin(t)]); o = np.array([0, d + .03, z1]); e = .045; h = z1 - z0; wood = np.asarray(wood)
    q = lambda u, s, k: tuple(np.array([u, 0, 0]) + o + f*s + n*k)
    for a, b, s0, s1 in ((u0, u0 + e, 0, h), (u1 - e, u1, 0, h), (u0 + e, u1 - e, 0, e), (u0 + e, u1 - e, h - e, h)):
        V = [q(a, s1, .04), q(b, s1, .04), q(b, s0, .04), q(a, s0, .04), q(a, s1, 0), q(b, s1, 0), q(b, s0, 0), q(a, s0, 0)]
        for i, nn in (((0, 1, 2, 3), n), ((4, 5, 6, 7), -n), ((0, 1, 5, 4), f), ((3, 2, 6, 7), -f), ((0, 3, 7, 4), (-1, 0, 0)), ((1, 2, 6, 5), (1, 0, 0))): m.put('HeroWood', [V[j] for j in i], [tuple(nn)]*4, m.quads(1), np.zeros((4, 2)), wood)
    k = int(H.dice.choice(kind)) if kind is not None else int(H.dice.integers(0, 32)); cx, cy = k % 8, k//8; uv = [((cx + x)/8, (cy + y)/4) for x, y in ((.3, .1), (.7, .1), (.7, .9), (.3, .9))]
    for off, nn in ((.026, n), (.014, -n)): m.put('HeroPane', [q(u0 + e, h - e, off), q(u1 - e, h - e, off), q(u1 - e, e, off), q(u0 + e, e, off)], [tuple(nn)]*4, m.quads(1), uv, (.6,)*3)


def rows(us, tops, w, high, **k):
    """A field of windows: middles along the wall, upper edges."""
    return [win(u, w, z - high, z, **k) for z in tops for u in us]


def facade(a, b, z0, z1, cells=(), holes=(), course=.40, length=(.55, 1.15), drips=(), bevel=.008, tint=1., grey=0., hide=(), joint=True):
    """A straight wall of stones from a to b with windows (from `win`) and other openings. Water runs from the ends of the window ledges."""
    L = wide(a, b); D = list(drips)
    for q in cells:
        h = np.array(q.hole); u0, u1, z = h[:, 0].min(), h[:, 0].max(), h[:, 1].min()
        if dice.random() < .55: s = dice.random() < .5; D.append((u0 - .10 if s else u1 - .16, u0 + .16 if s else u1 + .10, z - .05, dice.uniform(.10, .34), dice.uniform(.5, 1.5)))
    with P.side(a, b):
        m.wall(0, L, z0, z1, 0., [q.hole for q in cells] + list(holes), D, bevel=bevel, course=course, length=length, tint=tint, grey=grey, hide=hide, joint=joint)
        for q in cells: q.lay()


def back(points, z0, z1, tone=DARK, inn=.35, mat='HeroStone'):
    """A dark closed body inside the walls, so that no look goes through the house."""
    p = c.inset(c.closed(points), -inn); P.deck(p, z1, tone, mat); P.skin(p, [(0, z0, tone), (0, z1, tone)], closed=True, mat=mat, step=30., high=60.)


def along(line, prof, closed=False, tone=None, mat='HeroStone', **k):
    """A moulding along a line of the house. prof: (out, z) from foot to top."""
    pts = [(x, -y) for x, y in line]; q = dict(stone=1.3 if mat == 'HeroStone' else None, tint=1. if tone is None else np.asarray(tone, float)/m.TRIM, mitre=False); q.update(k); m.moulding(pts, prof, closed=closed, mat=mat, **q)


def ledge(z, high=.24, out=.12): return [(-.03, z), (out*.45, z), (out*.45, z + high*.35), (out*.7, z + high*.45), (out, z + high*.62), (out, z + high*.92), (-.03, z + high)]
def crown(z, high=.6, out=.34): return [(-.03, z), (out*.16, z), (out*.16, z + high*.22), (out*.34, z + high*.34), (out*.34, z + high*.46), (out*.86, z + high*.56), (out*.86, z + high*.78), (out, z + high*.88), (out, z + high*.97), (-.03, z + high)]


# --- small things --------------------------------------------------------------------------------------------------------------------------------------------
def pipe(a, b, u, z0, z1, tone=STEEL, r=.055, d=.09):
    """A rain pipe with its clamps."""
    with P.side(a, b):
        m.tube([(u, d, z0), (u, d, z1)], r, 7, 'HeroPaint', np.asarray(tone)*dice.uniform(.9, 1.05)); n = max(1, round((z1 - z0)/3.)); z = np.linspace(z0 + .6, z1 - .6, n + 1); m.boxes(np.stack([np.full(n + 1, u), np.full(n + 1, d/2), z], 1), (2.6*r, d + .06, .035), mat='HeroPaint', tone=np.asarray(tone)*.8, bevel=.004)


def cooler(u, z, d=0., tone=(.52, .53, .51)):
    """The outer box of an air conditioner on its two brackets, in the axes of a wall (inside `painted.side`)."""
    w, h, t = .80, .55, .28; k = dice.uniform(.78, 1.03); T = np.asarray(tone)*k; o = dict(mat='HeroPaint'); m.boxes([(u, d + .07 + t/2, z + h/2)], (w, t, h), tone=T, bevel=.012, **o); f = d + .07 + t
    m.put('HeroPaint', [(u - .13 + .215*cos(a), f + .004, z + h/2 + .215*sin(a)) for a in np.linspace(0, tau, 21)[:-1]], np.tile([0, 1., 0], (20, 1)), [[0, i, i + 1] for i in range(1, 19)], np.zeros((20, 2)), T*.22)
    q = np.linspace(-.18, .18, 7); m.boxes(np.stack([np.full(7, u - .13), np.full(7, f + .010), z + h/2 + q], 1), np.stack([2*np.sqrt(.215**2 - q**2), np.full(7, .008), np.full(7, .010)], 1), tone=T*.9, bevel=.002, **o)
    m.boxes([(u - .27, d + .17, z - .025), (u + .27, d + .17, z - .025)], (.04, .36, .04), tone=T*.6, bevel=.004, **o); m.tube([(u + w/2 - .06, d + .20, z + .12), (u + w/2 + .07, d + .16, z + .05), (u + w/2 + .10, d + .035, z + .16), (u + w/2 + .09, d + .03, z + .62)], .018, 5, 'HeroPaint', T*.75)


def rail(line, z, high=.95, tone=(.42, .27, .05), posts=1.4, bars=3, mat='HeroPaint'):
    """A rail of round tubes along points (x, y) or (x, y, z of the floor)."""
    q = [(p[0], p[1], p[2] if len(p) > 2 else z) for p in line]; W = lambda p, h: (p[0], -p[1], p[2] + h); run = np.r_[0, np.cumsum([hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(q, q[1:])])]
    for i in range(bars): m.tube([W(p, high*(1 - i/bars)) for p in q], .024 if i == 0 else .013, 6, mat, tone)
    n = max(1, round(run[-1]/posts)); A = np.array(q, float)
    for s in np.linspace(0, run[-1], n + 1): p = [np.interp(s, run, A[:, i]) for i in range(3)]; m.tube([W(p, -.03), W(p, high)], .021, 6, mat, tone)


def disc(u, z, r, d, tone, mat='HeroStone', out=.07, n=36, rim=None):
    """A round shield on a wall."""
    p = [(u + r*cos(tau*i/n), z + r*sin(tau*i/n)) for i in range(n)]; m.solid(p, d - .03, d + out, mat, np.asarray(tone, float), .012)
    if rim is not None: m.around(p, [(-.10*r, out - .01), (-.10*r, out + .025), (0, out + .035), (.06*r, out + .02), (.06*r, -.02)], d, mat, False, np.asarray(rim, float), 9.)


GLYPH = {**letters.GLYPH, '1': (.44, [([(.24, 0), (.24, 1)], 1), ([(.06, .74), (.22, .96)], 0)], [])}


def signs(text, u0, u1, z, high, d, out=.08, weight=.16, tone=(.42, .285, .10), mat='HeroGold'):
    """Heavy plain letters without feet, all strokes alike, flat in front, spread from u0 to u1."""
    gap = .12; w = sum((GLYPH[q][0] + gap if q != ' ' else .5) for q in text) - gap; k = (u1 - u0)/w; u = u0; t = np.asarray(tone, float)
    for q in text:
        if q == ' ': u += .5*k; continue
        g, S, _ = GLYPH[q]; h = weight*high/2
        for i, line in enumerate([a for a, _ in S if not (len(a) == 2 and abs(a[0][0] - a[1][0]) < .05 and abs(a[0][1] - a[1][1]) < .3)] + [[(x, 1.13), (x, 1.27)] for x in letters.DOTS.get(q, [])]):          # the small upright hooks of the roman letters stay away
            o = out + .0015*i; pts = [(u + x*k, z + h + y*(high - 2*h) if y <= 1 else z + y*high) for x, y in line]; c.edge(pts, [(-h, -.02), (-h, o - .008), (-h + .008, o), (h - .008, o), (h, o - .008), (h, -.02)], d, mat, t, shut=False, ends=True)
        u += (g + gap)*k


def drum(u, d, r, z0, high, tone, squash=.62, cap=.30):
    """The front half of a revolving door before a wall of glass: curved panes, posts, a ring on top. In the axes of a wall."""
    th = np.linspace(pi, 0, 13); pts = [(u + r*cos(a), d + r*squash*sin(a)) for a in th]; h = z0 + high; tone = np.asarray(tone, float)
    for k in range(12): (u0, d0), (u1, d1) = pts[k], pts[k + 1]; n = -np.array([d1 - d0, -(u1 - u0)]); n = n/np.linalg.norm(n); U = lambda q: (q/12*.8 + .1)/8; m.put('HeroPane', [(u0, d0, z0 + .06), (u1, d1, z0 + .06), (u1, d1, h), (u0, d0, h)], [(n[0], n[1], 0)]*4, m.quads(1), [(U(k), .03), (U(k + 1), .03), (U(k + 1), .22), (U(k), .22)], (.55,)*3)
    m.moulding(pts, [(-.02, h), (.06, h), (.06, h + cap), (-.02, h + cap)], mat='HeroWood', tint=tone/m.TRIM, stone=9.); m.put('HeroWood', [(a, b, h + cap) for a, b in pts], np.tile([0, 0, 1.], (13, 1)), [[0, k, k + 1] for k in range(1, 12)], np.zeros((13, 2)), tone)
    for k in (0, 3, 6, 9, 12): m.boxes([(pts[k][0], pts[k][1] + .01, (z0 + h)/2)], (.05, .06, high), mat='HeroWood', tone=tone, bevel=.006)


def terrace(u0, u1, d0, edges, tops, foot, tread, riser=None, side=0., mat='HeroStep'):
    """Steps as slabs laid on each other, in the axes of a wall. edges: how far each slab reaches out, highest first; tops: their heights; side: how much each lower slab is wider at both ends. riser: dark plates before the steps."""
    for i, (e, z) in enumerate(zip(edges, tops)):
        a, b = u0 - (side + .006)*i, u1 + (side + .006)*i; low = tops[i + 1] - .05 if i + 1 < len(tops) else foot; k = max(1, round((b - a)/3.2)); U = np.linspace(a, b, k + 1)
        for x, y in zip(U[:-1], U[1:]): m.boxes([((x + y)/2, (d0 + e)/2, (z + low)/2)], (y - x - .002, e - d0, z - low), mat=mat, tone=np.asarray(tread)*dice.uniform(.90, 1.08), bevel=.006)
        if riser is not None: m.boxes([((a + b)/2, e + .008, z - .045)], (b - a - .02, .03, .075), mat=mat, tone=np.asarray(riser), bevel=.004)


def band(L, z, high, out=.11, step=.12):
    """A carved belt along a wall of length L (inside `painted.side`): ledges and between them a row of small stones."""
    t = m.TRIM; h = high
    for a, b, o in ((0, .12, .05), (.12, .22, .09), (.62, .74, .07), (.74, .90, out), (.90, 1., out*.6)): m.boxes([(L/2, o/2 - .02, z + h*(a + b)/2)], (L - .004, o + .04, h*(b - a) - .002), tone=t*1.02, bevel=.008)
    n = int(L/step); u = (np.arange(n) + .5)*L/n; m.boxes(np.stack([u, np.full(n, .012), np.full(n, z + h*.42)], 1), np.stack([np.full(n, step*.62), np.full(n, .065), np.where(np.arange(n) % 2, h*.30, h*.20)], 1), tone=t*.98, bevel=.008)


# --- roofs, porches, stairs -----------------------------------------------------------------------------------------------------------------------------------
def redroof(x0, x1, y0, y1, z, rise, tone=(.30, .050, .042), over=.12, gables=(), white=(.55, .55, .54), **k):
    """A low hipped roof of sheet metal over an oblong. gables: small white three-cornered dormers, (side 's' or 'n' or 'e' or 'w', place along it)."""
    x0, x1, y0, y1 = x0 - over, x1 + over, y0 - over, y1 + over; tone = np.asarray(tone, float); metalroof.hip(x0, x1, y0, y1, z, rise, tone, **k); P.deck([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z - .0, tone*.5, 'HeroRoof', up=False); g = min(x1 - x0, y1 - y0)/2; s = rise/g
    for side, at in gables:
        o, w, h = .45, .95, 1.05; base = z + o*s; run = h/s
        f = {'s': lambda u, v, zz: (at + u, y0 + o + v, zz), 'n': lambda u, v, zz: (at - u, y1 - o - v, zz), 'e': lambda u, v, zz: (x1 - o - v, at + u, zz), 'w': lambda u, v, zz: (x0 + o + v, at - u, zz)}[side]; A, B, T, R = f(-w, 0, base - .03), f(w, 0, base - .03), f(0, 0, base + h), f(0, run, base + h)
        def face(p, t, look, mat='HeroRoof'):
            n = np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0])); n = n/np.linalg.norm(n); n = n if n@look > 0 else -n; H.world(mat, p, n, [[0, 1, 2]], np.asarray(t))
        out = np.subtract(f(0, -1, 0), f(0, 0, 0)); face([A, B, T], white, out); up = np.array([0, 0, 1.]); face([A, T, R], tone, up); face([B, T, R], tone, up)
        i = lambda u, v, z_: f(u*.62, v, base + .10 + (z_)*(h*.62)); a_, b_, t_ = i(-w, -.012, 0), i(w, -.012, 0), i(0, -.012, 1); face([a_, b_, t_], DARK*2, out)


def flight(x0, x1, y_edge, y_top, z0, z1, n, tone, mat='HeroStep', nose=.02, foot=-3.):
    """Straight stairs to the back. y_edge: front of the lowest step, y_top: front of the highest, whose tread is the floor z1. Closed at the sides, walls down to foot."""
    y = np.linspace(y_edge, y_top, n); h = (z1 - z0)/n; tone = np.asarray(tone, float)
    for i in range(n):
        z = z0 + h*(i + 1); b = y[i + 1] + .02 if i < n - 1 else y_top + .06
        with m.at((x0 + x1)/2, y[i]):
            w = (x1 - x0)/2; k = max(1, round(2*w/1.6)); U = np.linspace(-w, w, k + 1); q = .10 + .05*dice.random()
            for u, v in zip(U[:-1], U[1:]):
                t = tone*dice.uniform(.90, 1.10); a, e = u + .002*(u > -w), v - .002*(v < w)
                H.side_view([(-(b - y[i]), z - .05), (-(b - y[i]), z), (nose - .006, z), (nose, z - .006), (nose, z - .038), (0, z - .04), (0, z - .05)], a, e, t, mat)
            m.put(mat, [(-w, 0, z - h if i else foot), (w, 0, z - h if i else foot), (w, 0, z - .05), (-w, 0, z - .05)], np.tile([0, 1., 0], (4, 1)), m.quads(1), np.array([(-w, z - h), (w, z - h), (w, z), (-w, z)])/m.TILE, tone*.82)
    for x, s in ((x0, -1.), (x1, 1.)):
        for i in range(n): b = y[i + 1] if i < n - 1 else y_top + .06; H.quad([(x, y[i], foot), (x, b, foot), (x, b, z0 + h*(i + 1) - .045), (x, y[i], z0 + h*(i + 1) - .045)], (s, 0, 0), mat, tone*.8)


def floor(x0, x1, y0, y1, z, tone, mat='HeroStep', size=1.1):
    """A floor of slabs of one colour, each with its own shade."""
    m.slab(x0, x1, -y1, -y0, z, mat=mat, size=size); C = m.store[mat]['C']; k = len(C[-1])//4; C[-1] = (np.asarray(tone, float)*dice.uniform(.88, 1.1, k)[:, None]).repeat(4, 0)


def porch(line, z0, z1, tone, under, top=(.42, .43, .43), prof=None, mat='HeroStone', roof='HeroRoof', stone=1.2, soffit='HeroPaint', sheet=1.):
    """A flat roof over a door. line: its outer edge (x, y) from the wall round the front back to the wall, outside to the right; it may be hollow. Lays the front band (z0 to z1), the ceiling and the top."""
    p = [tuple(q) for q in line]; h = z1 - z0; pr = prof or [(0, z0), (0, z0 + .10*h), (-.05, z0 + .14*h), (-.05, z0 + .74*h), (.02, z0 + .78*h), (.02, z0 + .84*h), (.12, z0 + .90*h), (.12, z1)]
    along(p, pr, tone=tone, stone=stone, mat=mat, caps=False); q = c.closed(p); P.deck(q, z0 + .0005, np.asarray(under), soffit, up=False); e = pr[-1][0]; P.deck(q if abs(e) < 1e-6 else grown(p, e), z1 - .0005, np.asarray(tone)*.75, mat); return q


def grown(line, o):
    """An open line moved outwards by o; its ends run on in their own direction across."""
    p = np.array(line, float); t = np.diff(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.stack([t[:, 1], -t[:, 0]], 1); out = [p[0] + n[0]*o]
    for i in range(1, len(p) - 1): v = n[i - 1] + n[i]; out.append(p[i] + v*o/max(v@n[i], .3))
    return [tuple(q) for q in out + [p[-1] + n[-1]*o]]


def pillar(x, y, w, z0, z1, tone, panel=None, base=.22, cap=.28, grow=.10, mat='HeroStone', panel_mat='HeroStep', d=None):
    """A square pillar with foot and head; panel: a coloured strip let into each side."""
    w2 = (d or w); tone = np.asarray(tone)*dice.uniform(.96, 1.04); m.boxes([(x, -y, (z0 + z1)/2)], (w, w2, z1 - z0), mat=mat, tone=tone, bevel=.015)
    for a, b, g in ((z0, z0 + base, grow), (z0 + base, z0 + base*1.4, grow*.5), (z1 - cap*.45, z1, grow), (z1 - cap, z1 - cap*.45, grow*.55)) if base else (): m.boxes([(x, -y, (a + b)/2)], (w + 2*g, w2 + 2*g, b - a - .002), mat=mat, tone=tone*1.02, bevel=.02)
    if panel is not None:
        a, b = z0 + (base*1.4 + .22 if base else .0), z1 - (cap + .22 if cap else 0.)
        for dx, dy, L in ((0, -1, w), (0, 1, w), (-1, 0, w2), (1, 0, w2)): s = (w2 if dy else w)/2 + .005; m.boxes([(x + dx*s, -(y + dy*s), (a + b)/2)], ((L*.36, .03, b - a) if dy else (.03, L*.36, b - a)), mat=panel_mat, tone=np.asarray(panel), bevel=.006)
