"""Steel windows of many small panes, cut openings and ledges, for plain plastered or stone halls. Local axes of the wall as in bodies.py inside `mason.at`:
x along the wall, y into the wall (out of it is negative), z up. Made for harbour-halls/, stone-museum/ and carousel/. It has its own dice."""
import numpy as np
from mathutils.geometry import tessellate_polygon
import mason as m
import bodies as b
from curtain import lay, unit

dice = np.random.default_rng(1961)
ATLAS = (4, 4)                     # rooms across and up in the picture of the glass


def rect(u0, u1, z0, z1): return [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]


def rim(L, y0, y1, mat, tone, soft=False, skip=(), cut=1):
    """The cut edge of a hole with the outline L (u, z), from depth y0 to y1; it looks into the hole. skip: numbers of the sides left out. cut: pieces in depth."""
    L = b._round(L); n = len(L); j = (np.arange(n) + 1) % n; w = L[j] - L; N = unit(np.stack([-w[:, 1], 0*w[:, 0], w[:, 0]], 1)); keep = [i for i in range(n) if i not in skip]; Y = np.linspace(y0, y1, cut + 1)
    for a, e in zip(Y[:-1], Y[1:]):
        p = lambda y: np.stack([L[:, 0], np.full(n, y), L[:, 1]], 1); P, Q = p(a), p(e); C = np.stack([P, P[j], Q[j], Q], 1)[keep]
        if soft:
            M = unit(N + np.roll(N, 1, 0)); G = np.stack([M, M[j], M[j], M], 1)[keep].reshape(-1, 3); V = C.reshape(-1, 3); lay(mat, V, G, m.quads(len(C)), b.place(V, G*[1, 0, 1], mat), np.broadcast_to(np.asarray(tone, float), V.shape))
        else: b.quads(C, N[keep], mat, tone)


def flat(L, y, mat, tone, out=True):
    """A flat face with the outline L (u, z) at depth y that looks out of the wall."""
    L = b._round(L); V = np.column_stack([L[:, 0], np.full(len(L), y), L[:, 1]]); T = np.array(tessellate_polygon([[(*q, 0.) for q in L]])); N = np.tile([0., -1 if out else 1, 0], (len(L), 1)); lay(mat, V, N, T, b.place(V, N, mat), np.broadcast_to(np.asarray(tone, float), V.shape))


def panes(U, Z, y, cell, mat='Pane', tone=1., tilt=.012, keep=None):
    """Glass as one flat quad for each small pane between the lines U and Z. All panes of a window share one room of the picture; each hangs a little crooked, so the sky breaks in them.
    keep(u, z): only panes whose middle it accepts."""
    U, Z = np.asarray(U, float), np.asarray(Z, float); i, j = [q.ravel() for q in np.meshgrid(np.arange(len(U) - 1), np.arange(len(Z) - 1))]; a, h = dice.normal(0, tilt, (2, len(i)))
    if keep is not None: ok = np.array([keep(.5*(U[p] + U[p + 1]), .5*(Z[q] + Z[q + 1])) for p, q in zip(i, j)]); i, j, a, h = i[ok], j[ok], a[ok], h[ok]
    C = np.stack([np.stack([U[i + p], np.full(len(i), y), Z[j + q]], 1) for p, q in ((0, 0), (1, 0), (1, 1), (0, 1))], 1); N = np.repeat(unit(np.stack([a, -np.ones(len(i)), h], 1)), 4, 0)
    cx, cz = cell % ATLAS[0], cell // ATLAS[0]; s = .012 + .976*np.stack([(C[..., 0] - U[0])/(U[-1] - U[0]), (C[..., 2] - Z[0])/(Z[-1] - Z[0])], -1); T = np.stack([(cx + s[..., 0])/ATLAS[0], (cz + s[..., 1])/ATLAS[1]], -1)
    e = np.repeat(tone*(1 + dice.normal(0, .05, len(i))), 4); lay(mat, C.reshape(-1, 3), N, m.quads(len(i)), T.reshape(-1, 2), np.clip(np.stack([e]*3, 1), 0, 1))


def steel(U, Z, y, wide=.05, out=.05, edge=.08, mat='Frame', tone=(.03, .033, .038), back=.03):
    """The bars of such a window: standing ones run through, lying ones stand 6 mm further back."""
    U, Z = np.asarray(U, float), np.asarray(Z, float); w = np.full(len(U), wide); w[[0, -1]] = edge; h = np.full(len(Z), wide); h[[0, -1]] = edge; lo, hi = U.copy() - w/2, U.copy() + w/2; lo[0], hi[0] = U[0], U[0] + edge; lo[-1], hi[-1] = U[-1] - edge, U[-1]
    b.box(lo, hi, y - out, y + back, Z[0] + .002, Z[-1] - .002, mat, tone); lo, hi = Z - h/2, Z + h/2; lo[0], hi[0] = Z[0], Z[0] + edge; lo[-1], hi[-1] = Z[-1] - edge, Z[-1]
    b.box(U[0] + .003, U[-1] - .003, y - out + .006, y + back - .006, lo, hi, mat, tone)


def window(u0, u1, z0, z1, across, up, y, cell, shine=1., **k):
    U, Z = np.linspace(u0, u1, across + 1), np.linspace(z0, z1, up + 1); panes(U, Z, y, cell, tone=shine); steel(U, Z, y, **k); flat(rect(u0, u1, z0, z1), y + .04, k.get('mat', 'Frame'), (.02, .02, .022))


def architrave(u0, u1, z0, z1, steps, mat, tone, y=0., foot=None, back=.02):
    """A stepped frame round a square opening: steps [(width, how far out)], from the opening outwards. foot: height where the sides begin.
    back: where its rear lies; the cut edge of the hole (`rim`) begins there."""
    a = 0.; f = z0 if foot is None else foot
    for w, o in steps:
        b.box([u0 - a - w, u1 + a], [u0 - a, u1 + a + w], y - o, y + back, f, z1 + a + w, mat, tone); b.box(u0 - a, u1 + a, y - o, y + back, z1 + a, z1 + a + w, mat, tone); a += w


def ledge(u0, u1, prof, mat, tone, y=0., deep=.06):
    """A profile [(out, z)] along a wall between u0 and u1 that turns round both ends."""
    b.along([(u1, y + deep, 0), (u1, y, 0), (u0, y, 0), (u0, y + deep, 0)], prof, mat, tone)


def round_it(x0, x1, y0, y1, prof, mat, tone):
    """A profile [(out, z)] all round an oblong."""
    x = .37*x0 + .63*x1; b.along([(x, y0, 0), (x0, y0, 0), (x0, y1, 0), (x1, y1, 0), (x1, y0, 0), (x, y0, 0)], prof, mat, tone, caps=False)
