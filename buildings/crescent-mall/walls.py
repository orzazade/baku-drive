"""The four outer walls above the ground floor. Front: the low part with beige plates, louvres, windows and a brick-red entrance panel; the high part with four rows of dark
perforated plates between light bands, groups of light fins in front. East: upright plates in brown, black and beige. South: the same, a field of small white plates, two white portals.
Numbers are metres along each wall, read off the photographs (README.md)."""
import numpy as np
import shape as S
import curtain as cw, lattice as lt
from lattice import Face
from way import Way, boxes, band, wall as skin

BEIGE, DARKP, LIGHT, GREY, NAVY, BLACK = (.53, .455, .39), (.385, .332, .282), (.46, .47, .48), (.27, .27, .28), (.105, .125, .150), (.035, .040, .046)
RED, BROWN, COAL, WHITE, GLASSY = (.52, .225, .130), (.085, .052, .038), (.050, .046, .050), (.74, .74, .72), (.32, .38, .40)
r = np.random.default_rng(68)

# the front, high part: where the light fins stand in the four rows
FINS = [[(118.7, 122.4), (125.4, 128.7), (132.5, 136.5), (137.9, 138.8), (140.3, 144.4), (147.2, 149.4), (153.6, 155.4), (156.9, 161.2), (163.6, 165.6), (167., 167.8), (170.1, 174.7), (177.1, 180.4), (181.7, 186.7), (191.2, 196.), (200.2, 206.), (209.2, 210.1), (214.9, 218.6), (222.5, 226.4), (231., 233.4), (237.2, 241.)],
        [(119.6, 120.6), (127.8, 131.4), (134.8, 136.3), (137.8, 142.4), (147.5, 150.8), (155.2, 155.8), (159.6, 161.9), (165.1, 166.), (170.2, 172.3), (177.4, 178.4), (182.5, 185.7), (190.3, 192.4), (198., 202.1), (207.7, 209.), (213.4, 217.2), (224.4, 226.), (230.1, 234.6)],
        [(134.5, 136.2), (144., 145.1), (156.2, 158.6), (162.9, 167.9), (173.7, 177.9), (183.4, 189.5), (190.8, 192.5), (206.1, 209.9), (216.3, 218.), (223.6, 228.9), (236.2, 238.4)],
        [(135.4, 138.5), (143.7, 147.6), (158.4, 162.2), (167.6, 172.6), (178.1, 184.4), (190.1, 194.4), (200.5, 204.), (211.2, 213.4), (219.8, 224.7), (232.3, 235.1)]]
ROWS = [(22.88, 28.17), (17.78, 22.32), (12.28, 16.97), (S.SOFFIT + .56, 11.72)]          # they reach 2 cm into the bands
BANDS = [(28.15, 28.5, .10, GREY), (22.3, 22.9, .18, GREY), (16.95, 17.8, .16, GREY), (11.7, 12.3, .14, GREY), (S.SOFFIT, S.SOFFIT + .58, .175, GREY)]
RED_HIGH, RED_LOW = (147.6, 154.4, 6.25, 16.9, 12.15, 5), (11.1, 19.5, 6.25, 19.05, 12.66, 6)          # brick-red panels: from, to, foot, head, top of the dark fins, how many
LOUVRES = [(4.2, 7.7), (22.9, 26.4), (45.6, 49.1), (68.4, 71.9), (90.6, 94.1), (104.8, 108.1), (116.4, 119.9), (124.9, 131.6)]
WINDOWS = [(31.3, 34.7), (57.0, 60.4), (80.0, 83.4), (119.9, 124.9)]
BOARDS = [(97.2, 104.1, 7.15, 11.6), (108.7, 115.8, 7.0, 11.55)]          # two boards for posters, left empty

# the east wall from the glass corner on: beige plates (metres from the corner, foot, head)
EAST = [(1.28, 60.6, 6.05, 10.09), (1.2, 57.5, 6.05, 11.42), (.6, 57.1, 12.43, 19.), (.64, 55.39, 6.05, 10.39), (1.2, 54.3, 13.55, 19.), (1.2, 52.5, 6.05, 12.47), (.43, 52.27, 14.44, 19.), (1.2, 49.3, 15.26, 19.), (.45, 48.76, 6.05, 11.89), (.45, 46.93, 6.05, 9.56), (1.1, 45.85, 6.05, 10.79), (.45, 45.4, 14.49, 19.), (1.13, 43.72, 6.05, 10.85), (.55, 43.1, 14.44, 19.),
        (1.13, 41.94, 6.05, 9.63), (.57, 41.34, 10.81, 19.), (1.1, 39.05, 12.47, 19.), (.5, 38.49, 6.05, 14.47), (1.1, 36.04, 6.05, 13.75), (.5, 35.47, 11.51, 19.), (1.1, 34.3, 6.05, 9.6), (1.1, 31.99, 6.05, 16.65), (.55, 30.13, 10.78, 19.), (1.05, 29.06, 6.05, 11.5), (.55, 27.19, 13.67, 19.), (1.05, 26.06, 6.05, 9.55), (.52, 25.35, 6.05, 11.46), (1.15, 22.39, 14.27, 19.), (.4, 23.74, 6.05, 9.51), (.5, 21.81, 6.05, 7.4),
        (1.15, 20.61, 6.05, 12.39), (1.15, 19.42, 13.19, 19.), (1.12, 17.65, 6.05, 13.61), (.57, 15.25, 6.05, 14.27), (1.1, 12.35, 13.44, 19.), (.5, 13.57, 6.05, 11.37), (1.2, 9.9, 6.05, 11.39), (.5, 9.41, 12.32, 19.), (1.2, 8.28, 6.05, 13.58)]
SLOTS = [(59.3, 60.7), (56.0, 57.4), (50.95, 52.1), (47.6, 48.75)]          # narrow windows between louvres near the south-east corner
SHIFT = 2.9                                  # the photograph counts from a corner that lies this much farther out


def face(way, d=0.): return Face(lambda a, z: way.at(a, z, d), lambda P: np.concatenate([near(way, P), 0*P[..., :1]], -1))
def near(way, P):
    """The outside direction of the piece of the line that lies nearest to each point."""
    q = P.reshape(-1, 3)[:, :2]; a, e = way.p[:-1], np.diff(way.p, axis=0); i = []
    for x in np.array_split(q, max(1, len(q)//20000)): t = np.clip(((x[:, None] - a)*e).sum(-1)/(e*e).sum(1), 0, 1); i.append(((x[:, None] - a - t[..., None]*e)**2).sum(-1).argmin(1))
    return way.seg[np.concatenate(i)].reshape(P.shape[:-1] + (2,))
def wall(way, a, b, *more, **words): skin(way, max(a, .16), min(b, way.long - .16), *more, **words)          # it stops short of the corners, so that its end does not stand in the next wall
def cells(way, u0, u1, wide): return way.cut(u0, u1, wide*1.25) if u1 - u0 > wide*1.25 else np.array([u0, u1])


def free(u0, u1, holes):
    """What is left of u0 to u1 between the holes."""
    x, out = u0, []
    for a, b in sorted((h[0], h[1]) for h in holes if h[1] > u0 and h[0] < u1):
        if a - x > .02: out.append((x, min(a, u1)))
        x = max(x, b)
    return out + ([(x, u1)] if u1 - x > .02 else [])


def louvre(way, u0, u1, z0, z1, n=2, d=.06, tone=NAVY, rails=True):
    """Level slats between light upright rails."""
    k = np.linspace(u0, u1, n + 1); Z = np.arange(z0 + .08, z1 - .14, .165); a, z = [x.ravel() for x in np.meshgrid(k[:-1], Z)]; w = (u1 - u0)/n; boxes(way, a + .05, a + w - .05, z, z + .13, d - .14, d, 'Frame', np.array(tone)*2., .05); wall(way, u0, u1, z0, z1, d - .13, tone=(.03, .035, .04))
    if rails: boxes(way, k - .055, k + .055, z0, z1, d - .15, d + .10, 'Frame', NAVY); boxes(way, k - .09, k - .06, z0, z1, d - .1, d + .13, 'Frame', LIGHT); boxes(way, k + .06, k + .09, z0, z1, d - .1, d + .13, 'Frame', LIGHT)


def window(way, u0, u1, z0, z1, n=2, rows=(0., .62, .76, 1.), back=-.12, kind='bare', tone=GLASSY):
    A = np.linspace(u0, u1, n + 1); Z = z0 + (z1 - z0)*np.array(rows); f = face(way, back); lt.panes(f, A, Z[:-1], Z[1:], kind=kind, tone=tone, tilt=.0012, bow=.0024, even=.05); boxes(way, A - .03, A + .03, z0 + .01, z1 - .01, back - .08, back + .05, 'Frame', BLACK); band_ = Z[1:-1]
    boxes(way, u0, u1, band_ - .03, band_ + .03, back - .08, back + .04, 'Frame', BLACK); [boxes(way, a, b, c, d, back - .1, .02, 'Frame', NAVY) for a, b, c, d in ((u0, u0 + .07, z0, z1), (u1 - .07, u1, z0, z1), (u0 + .07, u1 - .07, z0, z0 + .07), (u0 + .07, u1 - .07, z1 - .07, z1))]


def beige(way, u0, u1, z0=S.SOFFIT, z1=S.BOX, wide=1.68, tone=BEIGE):
    """Big light plates with open joints."""
    Z = [z0] + [z for z in (7.01, 11.72, 12.55, 17.39, 18.25) if z0 + .3 < z < z1 - .3] + [z1]; k = cells(way, u0, u1, wide); a, i = [x.ravel() for x in np.meshgrid(np.arange(len(k) - 1), np.arange(len(Z) - 1))]; Z = np.array(Z); boxes(way, k[a], k[a + 1], Z[i], Z[i + 1], -.10, 0., 'Plate', tone, .035, gap=.007)


def brick(way, u0, u1, z0, z1, fins, n):
    """The brick-red ribbed panel over an entrance, with dark upright fins that carry the canopy."""
    k = np.linspace(u0, u1, 7); boxes(way, k[:-1], k[1:], z0, z1, -.10, .06, 'Rib', RED, .03, gap=.003, own=False); x = np.linspace(u0 + .12, u1 - .12, n); boxes(way, x - .06, x + .06, z0 - .1, fins, .04, .42, 'Frame', BLACK); boxes(way, x - .10, x - .06, z0 - .1, fins, .30, .46, 'Frame', NAVY); boxes(way, x + .06, x + .10, z0 - .1, fins, .30, .46, 'Frame', NAVY)


def board(way, u0, u1, z0, z1):
    """A poster board with nothing on it."""
    boxes(way, u0, u1, z0, z1, -.05, .16, 'Frame', BLACK); boxes(way, u0 + .16, u1 - .16, z0 + .16, z1 - .16, .12, .19, 'Plate', (.30, .36, .37), .0)


def plates(way, u0, u1, z0, z1, light, mix=(.45, .55), holes=()):
    """Upright plates of many lengths in two dark tones; `light` are the beige ones (from, to, foot, head)."""
    marks = sorted({u0, u1} | {x for q in light for x in q[:2] if u0 < x < u1} | {x for h in holes for x in h[:2]}); K = []
    for a, b in zip(marks[:-1], marks[1:]): n = max(1, round((b - a)/1.13)) if b - a > .3 else 1; K += list(np.linspace(a, b, n + 1)[:-1])
    K = [k for i, k in enumerate(K) if i == 0 or k - K[i - 1] > .04]; K = np.array(K + [u1]); W = []
    for a, b in zip(K[:-1], K[1:]):
        m = (a + b)/2
        if any(h[0] < m < h[1] for h in holes): continue
        cut = [z0]; tall = r.random() < .3
        while cut[-1] < z1: cut.append(cut[-1] + (r.uniform(2.2, 6.4) if not tall else 20.))
        cut[-1] = z1
        if len(cut) > 2 and cut[-1] - cut[-2] < 1.: cut.pop(-2)
        lit = [q for q in light if q[0] - .05 < m < q[1] + .05]; Z = sorted({z for z in cut if not any(q[2] - .6 < z < q[3] + .6 for q in lit)} | {z0, z1} | {max(z0, min(z1, z)) for q in lit for z in q[2:]}); dark = r.random()
        for c, d in zip(Z[:-1], Z[1:]):
            dark = r.random(); on = any(q[2] - .05 < (c + d)/2 < q[3] + .05 for q in lit); W.append((a, b, c, d, *(np.array((.40, .375, .305)) if on else BROWN if dark < mix[0] else COAL)))
    W = np.array(W); boxes(way, W[:, 0], W[:, 1], W[:, 2], W[:, 3], -.10, 0., 'Plate', W[:, 4:], .07, gap=.006)


def front():
    w = S.FRONT; end = w.long
    # the low part
    top = lambda a: S.BOX if a < S.STEP - .1 else 16.95
    holes = LOUVRES + WINDOWS + [RED_LOW[:2]]; wall(w, 0, 131.6, S.SOFFIT, 16.9, -.30); wall(w, 0, S.STEP, 16.9, S.BOX, -.30)
    for a, b in free(0., S.STEP, holes) + free(S.STEP, 131.6, holes): beige(w, a, b, z1=top(a))
    for a, b in LOUVRES: louvre(w, a, b, S.SOFFIT, top(a), max(1, round((b - a)/1.7)))
    for a, b in WINDOWS: window(w, a, b, 7.01, 17.3 if a < 110 else 16.95, 2 if b - a < 4 else 3, (0., .30, .56, .66, 1.)); beige(w, a, b, S.SOFFIT, 7.01); a < 110 and beige(w, a, b, 17.39, S.BOX)
    brick(w, *RED_LOW[:5], RED_LOW[5]); [board(w, *b) for b in BOARDS]
    band(w, 0, S.STEP - .02, S.BOX, S.BOXCAP, -.55, .06, 'Frame', BLACK); band(w, 0, end, S.SOFFIT - .10, S.SOFFIT, -.40, .06, 'Frame', NAVY)
    # the high part: plates, bands, fins
    wall(w, S.STEP, end, 16.95, 28.5, -.30); wall(w, 131.6, end, S.SOFFIT, 16.95, -.30)
    for i, (z0, z1) in enumerate(ROWS):
        a0 = S.STEP if i < 2 else 131.6; hole = [RED_HIGH[:2]] if i > 1 else []
        for a, b in free(a0, end, hole + FINS[i]):
            k = cells(w, a, b, 1.45); boxes(w, k[:-1], k[1:], z0, z1, -.12, 0., 'Perf', DARKP, .06, gap=.008); x = np.array([a, b]) if b - a > 1.2 else np.array([a]); boxes(w, x - .025, x + .025, z0, z1, -.02, .05, 'Frame', GREY)
        for a, b in FINS[i]:
            for c, d in free(a, b, hole): boxes(w, c, d, z0, z1, -.12, -.01, 'Perf', np.array(DARKP)*.92, .04); x = np.arange(c + .05, d - .14, .29); boxes(w, x, x + .105, z0, z1, -.02, .17, 'Frame', LIGHT, .03)
    for z0, z1, out, tone in BANDS:
        for a, b in free(S.STEP if z0 > 16 else 131.6, end, [RED_HIGH[:2]] if z0 < 16.5 else []): band(w, a, b, z0, z1, -.14, out, 'Frame', tone)
        if S.SOFFIT < z0 < 28: [band(w, a, b, z1 - .02, z1 + .10, -.10, out + .10, 'Frame', NAVY) for a, b in free(S.STEP if z0 > 16 else 131.6, end, [RED_HIGH[:2]] if z0 < 16.5 else [])]
    brick(w, *RED_HIGH[:5], RED_HIGH[5]); a, b = RED_HIGH[:2]; boxes(w, [a - .14, b], [a, b + .14], S.SOFFIT, 16.95, -.14, .25, 'Frame', NAVY)
    k = np.array([[c + x*2.2 for x in range(3)] for c in (212.4,)]).ravel(); [boxes(w, k, k + 2., z, z + .95, .10, .24, 'Plate', (.62, .62, .60)) for z in (7.4, 8.6, 9.8, 13.0, 14.2)]          # white sign plates, left empty
    parapet(w, S.STEP, end)


def parapet(w, a, b, e=0.):
    band(w, a, b, S.LEDGE + e, S.WHITE, -.45, .26, 'Plate', (.56, .555, .55), 2.9); band(w, a, b, S.WHITE - e, S.CAP - e, -.60, .36, 'Frame', GREY); band(w, a, b, 27.9, S.LEDGE, -.60, -.28, 'Dark', BLACK)
    wall(w, a, b, S.DECK - .3, S.LEDGE + .2, -.46, 'Roof', (.24, .24, .235), -1.)


def curve():
    """The rounded east end of the high part over the low roof: dark ribbed plates under the light band."""
    w = S.CURVE; wall(w, 0, w.long, 16., 28.5, -.30); k = cells(w, 0, w.long, 1.45); boxes(w, k[:-1], k[1:], 22.88, 28.17, -.12, 0., 'Perf', DARKP, .06, gap=.008); boxes(w, k[:-1], k[1:], S.LOWDECK - .3, 22.32, -.12, 0., 'Perf', DARKP, .06, gap=.008); boxes(w, k[1:-1] - .03, k[1:-1] + .03, S.LOWDECK - .3, 28.17, -.02, .09, 'Frame', GREY)
    for z0, z1, out, tone in BANDS[:2]: band(w, 0, w.long, z0 + .006, z1 - .006, -.14, out, 'Frame', tone, 1.6)
    band(w, 0, w.long, S.LEDGE + .006, S.WHITE, -.45, .26, 'Plate', (.56, .555, .55), 1.6); band(w, 0, w.long, S.WHITE - .006, S.CAP - .006, -.60, .355, 'Frame', GREY, 1.6); band(w, 0, w.long, 27.9, S.LEDGE, -.60, -.28, 'Dark', BLACK, 1.6); wall(w, 0, w.long, S.DECK - .3, S.LEDGE + .2, -.46, 'Roof', (.24, .24, .235), -1.)


def west():
    w, end = S.WEST, S.WEST.long; wall(w, 0, end, S.SOFFIT, 28.5, -.30); F = [[(4.1, 8.2), (13.3, 15.), (20.2, 25.1), (31.4, 33.2), (38.7, 42.9), (47.5, 49.1)], [(2.4, 4.), (9.7, 13.4), (18.9, 20.6), (27.5, 32.4), (41.2, 43.5)], [(6.6, 10.9), (16.2, 17.9), (23.8, 28.1), (35.5, 40.3), (46.4, 48.)], [(3.2, 5.4), (12.4, 17.), (25.6, 27.3), (31.9, 34.6), (43.2, 47.4)]]
    for i, (z0, z1) in enumerate(ROWS):
        for a, b in free(0, end, F[i]): k = cells(w, a, b, 1.45); boxes(w, k[:-1], k[1:], z0, z1, -.12, 0., 'Perf', DARKP, .06, gap=.008)
        for a, b in F[i]: boxes(w, a, b, z0, z1, -.12, -.01, 'Perf', np.array(DARKP)*.92, .04); x = np.arange(a + .05, b - .14, .29); boxes(w, x, x + .105, z0, z1, -.02, .17, 'Frame', LIGHT, .03)
    for z0, z1, out, tone in BANDS:
        band(w, .012, end, z0 + .006, z1 - .006, -.14, out, 'Frame', tone)
        if S.SOFFIT < z0 < 28: band(w, .012, end, z1 - .02, z1 + .10, -.10, out + .10, 'Frame', NAVY)
    band(w, .012, end, S.SOFFIT - .108, S.SOFFIT - .008, -.40, .055, 'Frame', NAVY); parapet(w, 0, end, .008)


def east():
    w = S.EAST; L = w.long; u = lambda e: L - (np.asarray(e) - SHIFT)          # their count runs from the north-east corner
    edge = L - 3.75; light = [(L - (e + d - SHIFT), L - (e - SHIFT), z0, z1) for d, e, z0, z1 in EAST]; light = [(max(0., a), b, c, d) for a, b, c, d in light if b > .1]; slot = sorted((max(.3, L - (b - SHIFT)), L - (a - SHIFT)) for a, b in SLOTS)
    wall(w, 0, L, S.SOFFIT - .12, S.BOX, -.30); plates(w, 0., edge, S.SOFFIT - .112, S.BOX - .006, light, holes=slot)
    for a, b in slot:
        louvre(w, a, b, S.SOFFIT - .12, 7.15, 1, -.02, rails=False); louvre(w, a, b, 11.05, 12.6, 1, -.02, rails=False); louvre(w, a, b, 16.55, S.BOX, 1, -.02, rails=False); window(w, a, b, 7.15, 11.05, 1, (0., 1.), -.18); window(w, a, b, 12.6, 16.55, 1, (0., 1.), -.18)
    window(w, edge, L - .22, S.SOFFIT - .12, S.BOX, 2, (0., .075, .38, .52, .82, 1.), -.06); boxes(w, L - .22, L - .012, S.SOFFIT - .12, S.BOX, -.30, .02, 'Frame', LIGHT); boxes(w, edge - .08, edge, S.SOFFIT - .12, S.BOX, -.2, .06, 'Frame', GREY)
    band(w, 0, L, S.BOX + .006, S.BOXCAP - .008, -.55, .055, 'Frame', BLACK); band(w, 0, L, S.SOFFIT - .228, S.SOFFIT - .128, -.40, .05, 'Frame', NAVY)


def portal(w, a, b, high, out=6., rim=1.5, tone=WHITE):
    """A white frame that stands out from the wall, brown inside, glass doors at the back."""
    boxes(w, [a, b - rim], [a + rim, b], S.FOOT, high - rim, -.2, out, 'Plate', tone, .01); boxes(w, a, b, high - rim, high, -.2, out, 'Plate', tone, .01); i, j = a + rim, b - rim; k = np.linspace(i, j, 13); m = 5.4; boxes(w, k[:-1], k[1:], m, high - rim, .2, .45, 'Plate', BROWN, .10, gap=.006); wall(w, i, j, 0., high - rim, .19)
    x = np.linspace(i, j, 9); lt.panes(face(w, .5), x, [.12, 2.7], [2.7, m], kind='bare', tone=(.45, .52, .54), tilt=.0012, even=.05); boxes(w, x - .05, x + .05, .02, m, .40, .62, 'Frame', BLACK); boxes(w, i, j, [2.66, m - .1, .02], [2.76, m + .12, .14], .40, .64, 'Frame', BLACK)
    boxes(w, a - .6, b + .6, S.FOOT, .11, 3.27, out + 1.6, 'Stone', (.30, .295, .285), size=3.4)          # the floor before it
    x = np.linspace(i + .9, j - .9, 9); boxes(w, x - .10, x + .10, 6.2, high - rim, .44, .80, 'Plate', BEIGE)


def south():
    w = S.SOUTH; split = float(SW_X - (-8.55)); P1, P2 = (78., 105., 17.), (197., 222., 16.); end = w.long
    # west block: a field of small white upright plates, grey windows above on the west, a dark band under the parapet
    wall(w, 0, split, S.SOFFIT, 28.5, -.30); steps = [(4.5, 43., 15.6, 22.6), (43., 75., 22.9, 22.9)]; Z = np.linspace(S.SOFFIT, 22.9, 8); W = []
    for i, (z0, z1) in enumerate(zip(Z[:-1], Z[1:])):
        a0, a1 = (4.5 if z1 < 15.5 else 36. + 2.6*(i % 2) if z1 < 18.2 else 43. - 2.6*(i % 2)), (73. if z1 < 17.5 else 128.); x = np.arange(a0 + (.38 if i % 2 else 0.), a1, .92); W += [(q, q + r.choice([.42, .56, .56, .70]), z0 + .10, z1 - .10 - r.choice([0., .25, .5])) for q in x]
    W = np.array([q for q in W if not (q[1] > P1[0] - .3 and q[0] < P1[1] + .3 and q[2] < P1[2] + .1) and not (q[1] > 73.1 and q[0] < 78.)]); boxes(w, W[:, 0], W[:, 1], W[:, 2], W[:, 3], .02, .16, 'Plate', (.66, .67, .66), .05)
    k = w.cut(.2, split, 1.9); a, i = [x.ravel() for x in np.meshgrid(np.arange(len(k) - 1), np.arange(7))]; mid = (k[a] + k[a + 1])/2; glassy = (mid < 40) & (Z[i] > 15.) ; ok = ~glassy & ~((mid > 107.5) & (Z[i + 1] < 17.9)) & ~((mid > P1[0]) & (mid < P1[1]) & (Z[i + 1] < P1[2])); boxes(w, k[a][ok], k[a + 1][ok], Z[i][ok], Z[i + 1][ok], -.12, 0., 'Plate', (.145, .155, .155), .08, gap=.006)
    A = np.linspace(.2, float(k[np.searchsorted((k[:-1] + k[1:])/2, 40)]), 27); i0 = int(np.nonzero(Z > 15.)[0][0]); lt.panes(face(w, -.10), A, Z[i0:-1], Z[i0 + 1:], kind='room', tone=(.72, .80, .80), even=.06); boxes(w, A - .03, A + .03, Z[i0], Z[-1], -.2, -.02, 'Frame', BLACK); boxes(w, A[0], A[-1], Z[i0:] - .05, Z[i0:] + .05, -.2, -.01, 'Frame', BLACK)
    boxes(w, 0., .2, S.SOFFIT, 28.5, -.3, .05, 'Frame', GREY); boxes(w, [73.2, 77.6], [73.5, 77.9], S.SOFFIT, 22.9, -.1, .25, 'Frame', BLACK)
    G = w.cut(.2, split, 1.45); lt.panes(face(w, -.10), G, [23.2, 27.1], [27.1, 28.3], kind=['room', 'strip'], tone=(.70, .78, .80), even=.06); boxes(w, G - .03, G + .03, 23.2, 28.3, -.2, -.012, 'Frame', BLACK); band(w, .2, split, 22.9, 23.2, -.2, .22, 'Frame', GREY); band(w, .2, split, 27.06, 27.16, -.2, -.02, 'Frame', BLACK); band(w, .2, split, 28.3, 28.5, -.2, .08, 'Frame', GREY); band(w, 0, split, S.SOFFIT - .1, S.SOFFIT, -.4, .065, 'Frame', NAVY); parapet(w, 0, split)
    light = [(x, x + b, *z) for x, b, z in ((109.2, 1.1, (6.05, 12.1)), (111.9, .55, (10.4, 17.9)), (114.1, 1.1, (11.7, 17.9)), (117.4, .55, (6.05, 13.6)), (119.6, 1.1, (6.05, 9.7)), (121.3, .55, (9.2, 17.9)), (124.6, 1.1, (6.05, 14.4)), (127.3, .55, (12.8, 17.9)), (130.1, 1.1, (6.05, 11.2)), (132.4, 1.1, (11.9, 17.9)))]; b0 = float(k[np.searchsorted((k[:-1] + k[1:])/2, 107.5)]); plates(w, b0, split, S.SOFFIT, float(Z[np.searchsorted(Z, 17.9) - 1]), light)
    # low part: brown, black and beige plates like the east wall
    wall(w, split, end, S.SOFFIT - .12, S.BOX, -.30); light = []; x = split + 1.
    while x < end - 2.5:
        wide = r.choice([.55, 1.1, 1.1]); z = (S.SOFFIT - .12, r.uniform(9.5, 15.)) if r.random() < .55 else (r.uniform(10.5, 15.), S.BOX); light.append((x, x + wide, *z)); x += wide + r.choice([.55, 1.1, 1.65, 2.2, 3.3])
    dark = [(192., 197.)]; plates(w, split, end, S.SOFFIT - .12, S.BOX, light, holes=dark + [P2[:2]]); louvre(w, *dark[0], S.SOFFIT - .12, S.BOX, 3, tone=COAL); n = np.linspace(*P2[:2], 23); boxes(w, n[:-1], n[1:], P2[2] - .3, S.BOX, -.10, 0., 'Plate', COAL, .07, gap=.006)
    band(w, split, end, S.BOX, S.BOXCAP, -.55, .06, 'Frame', BLACK); band(w, split, end, S.SOFFIT - .22, S.SOFFIT - .12, -.40, .05, 'Frame', NAVY); portal(w, *P1); portal(w, *P2, out=4.5)


SW_X = S.SW[0]


def build(): front(); curve(); west(); south(); east()
