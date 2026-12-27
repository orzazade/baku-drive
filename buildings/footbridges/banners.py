"""Cloth advertisements 10 x 1.7 m for the side of a beam. Back at y = 0, the picture looks to -y."""
from parts import *


def banner(k):
    p = Piece(f'Banner{k + 1}', 'Cloth on the side of a beam, invented words', limit=3000, seed=41 + k); n, m = 40, 6; X, Z = np.linspace(-5, 5, n + 1), np.linspace(-.85, .85, m + 1); a, b = p.r.uniform(0, tau, 2)
    pull = lambda x, z: (1 - abs(x/5)**6)*(1 - abs(z/.85)**4); y = np.array([[-.012 - .014*pull(x, z)*(1 + .6*np.sin(x*2.1 + z*1.4 + a) + .4*np.sin(x*4.7 - z*2.2 + b)) for x in X] for z in Z]); Q = np.stack([np.tile(X, (m + 1, 1)), y, np.tile(Z[:, None], (1, n + 1))], 2)
    v1 = 1 - k/3 - .002; v0 = 1 - (k + 1)/3 + .002; p.grid('Print', Q, uv=(.001, v0, .999, v1)); e = [(.5, v0 + .01)]*4
    P = lambda x, z, y: (x, y, z)
    for i in range(n): p.quad('Print', [P(X[i], -.85, y[0, i]), P(X[i + 1], -.85, y[0, i + 1]), P(X[i + 1], -.85, 0), P(X[i], -.85, 0)], (0, 0, -1), e); p.quad('Print', [P(X[i], .85, y[-1, i]), P(X[i + 1], .85, y[-1, i + 1]), P(X[i + 1], .85, 0), P(X[i], .85, 0)], (0, 0, 1), e)
    for j in range(m): p.quad('Print', [P(-5, Z[j], y[j, 0]), P(-5, Z[j + 1], y[j + 1, 0]), P(-5, Z[j + 1], 0), P(-5, Z[j], 0)], (-1, 0, 0), e); p.quad('Print', [P(5, Z[j], y[j, -1]), P(5, Z[j + 1], y[j + 1, -1]), P(5, Z[j + 1], 0), P(5, Z[j], 0)], (1, 0, 0), e)
    for i in range(n):
        for j in range(m): p.quad('Print', [P(X[i], Z[j], 0), P(X[i + 1], Z[j], 0), P(X[i + 1], Z[j + 1], 0), P(X[i], Z[j + 1], 0)], (0, 1, 0), e)
    p.hit = []; return p


PIECES = [lambda k=k: banner(k) for k in range(3)]
