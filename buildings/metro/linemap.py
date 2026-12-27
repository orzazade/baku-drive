"""The map of the lines as straps on the wall behind the track, with the name of the station over it. For the stations that show it since the 2020s; drawn anew, letters are cut out, no picture is needed."""
import numpy as np
import draw
from core import Part, shapes
from stations import flat

RED, GREEN, LIGHT, BLUE, WHITE = 'cf2233', '147a56', '23a04c', '1f56a6', 'f6f6f2'
W, D = .17, .012                     # width of a strap, how far it stands out
WEST = (('Həzi Aslanov', .07), ('Əhmədli', .72), ('Xalqlar Dostluğu', 1.18), ('Neftçilər', 1.94), ('Qara Qarayev', 2.42), ('Koroğlu', 3.05), ('Ulduz', 3.47), ('Nərimanov', 3.82), ('Gənclik', 4.38))
SOUTH = (('Nizami', .10), ('Elmlər Akademiyası', .50), ('İnşaatçılar', 1.36), ('20 Yanvar', 1.94), ('Memar Əcəmi', 2.46), ('Nəsimi', 3.12), ('Azadlıq prospekti', 3.55), ('Dərnəgül', 4.35))


def red_end(name, what, title, stops, seed=9, limit=16000):
    """A station at the end of the red line beyond 28 May: red over green up to 28 May, then red goes up to `stops` [(name, x)], green down to Nizami. The pin stands on the last stop.
    x from -4.4 to 7.0, z = 0 is the floor of the platform, y = 0 the wall; it looks to -y."""
    p = Part(name, what, seed=seed, limit=limit); s = lambda a, b, n=14: [(a[0] + (b[0] - a[0])*t, a[1] + (b[1] - a[1])*(3*t*t - 2*t**3)) for t in np.linspace(0, 1, n)]
    def strap(P, col, lay=0.):
        P = np.asarray(P, float); t = np.gradient(P, axis=0); t = t/np.linalg.norm(t, axis=1)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1)*W/2; y = -D - lay
        for i in range(len(P) - 1):
            a, b, c, d = P[i] - n[i], P[i + 1] - n[i + 1], P[i + 1] + n[i + 1], P[i] + n[i]; flat(p, 'Paint', [(q[0], y, q[1]) for q in (a, b, c, d)], (0, -1, 0), col)
            for u, v, k in ((a, b, -1), (d, c, 1)): flat(p, 'Paint', [(u[0], y, u[1]), (v[0], y, v[1]), (v[0], 0, v[1]), (u[0], 0, u[1])], (k*n[i][0], 0, k*n[i][1]), col, axes=(0, 1))
        for q, m, k in ((P[0], n[0], -1), (P[-1], n[-1], 1)): flat(p, 'Paint', [(q[0] - m[0], y, q[1] - m[1]), (q[0] + m[0], y, q[1] + m[1]), (q[0] + m[0], 0, q[1] + m[1]), (q[0] - m[0], 0, q[1] - m[1])], (k*m[1], 0, -k*m[0]), col, axes=(1, 2))
    def dot(x, z, lay=.004, r=.055, col=WHITE): c = shapes.circle(r, 18, x, z); p.oriented('Paint', [(a, -D - lay, b) for a, b in c], [(0, -1, 0)]*18, c, [(0, i, i + 1) for i in range(1, 17)], col)
    def label(t, x, z, high):
        """Flat letters that begin at x and stand on z: only their front, 5 mm over the strap at most."""
        V, F = draw.word(t); V = V*high/draw.cap(); a = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); F = np.where(a[:, None] < 0, F[:, ::-1], F)[np.abs(a) > 4e-8]; p.oriented('Paint', [(x + u, -D - .0035, z + v) for u, v in V], [(0, -1, 0)]*len(V), V.tolist(), [tuple(q) for q in F.tolist()], 'ffffff')
    def stop(t, x, z, high=.054): dot(x, z); label(t, x + .075, z - high/2, high)
    r, g, up, low, x0 = .62, .62 - W - .004, 1.04, .17, -4.4
    strap([(x0, r), (1.30, r)] + s((1.30, r), (2.25, up))[1:] + [(2.25 + .35 + stops[-1][1] + .75, up)], RED); strap([(x0, g), (1.30, g)] + s((1.30, g), (2.20, low))[1:] + [(7.0, low)], GREEN, .0006)
    strap([(-1.95, .145), (-1.05, .145)] + s((-1.05, .145), (-.30, g - .01))[1:], RED, -.0008); strap([(-.55, 1.20), (-.02, 1.20)] + s((-.02, 1.20), (.86, r + W + .004))[1:] + [(1.72, r + W + .004)], LIGHT, .0012)
    for t, x in WEST: stop(t, x0 + x, r)
    for t, x in SOUTH: stop(t, 2.20 + x, low)
    for t, x in stops: stop(t, 2.25 + .10 + x, up, .072)
    stop('Bakmil', -1.87, .145); stop('Xətai', -.47, 1.20); p.box('Paint', (.985, -D - .0035, r), (1.045, -D - .0014, r + W), WHITE, skip='Y'); dot(1.015, r, .0045); dot(1.015, r + W + .004, .0045); label('28 May', 1.09, r - .030, .060); label('Cəfər Cabbarlı', 1.09, r + W - .020, .048)
    x = 2.35 + stops[-1][1]; q = [(x, up + .02)] + [(x + .092*np.cos(a), up + .185 + .092*np.sin(a)) for a in np.linspace(-.45, np.pi + .45, 17)]; p.oriented('Paint', [(a, -D - .0055, b) for a, b in q], [(0, -1, 0)]*len(q), q, [(0, i, i + 1) for i in range(1, len(q) - 1)], BLUE); dot(x, up + .185, .0065, .036)
    p.writing(title, (1.75, 0, 1.375), .285, 'Metal', '94743f', .022, wide=2.5); return p
