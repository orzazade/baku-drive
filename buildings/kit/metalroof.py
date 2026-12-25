"""Low roofs of sheet metal with raised seams. Plan coordinates (x, y), y to the back; made for the Music Academy."""
import numpy as np
from math import hypot
import mason as m

dice = np.random.default_rng(1928)
ENDS = [[0, 2, 4], [0, 4, 6], [1, 5, 3], [1, 7, 5]]


def flat3(V): return [(x, -y, z) for x, y, z in V]


def slope(poly, tone, pitch=.72, first=.4, mat='HeroRoof'):
    """One slope (x, y, z) with seams that run down it."""
    V = np.array(poly, float); n = np.cross(V[1] - V[0], V[2] - V[1]); n /= np.linalg.norm(n); n = -n if n[2] < 0 else n
    flat = abs(n[2]) < .05; down = np.array([0, 0, 1.]) if flat else np.array([n[0], n[1], 0.]); down /= np.linalg.norm(down); s = np.array([n[1], -n[0], 0]) if flat else np.cross([0, 0, 1.], down); fall = down*n[2] - np.array([0, 0, 1])*hypot(n[0], n[1])
    m.put(mat, flat3(V), flat3([n]*len(V)), [[0, i, i + 1] for i in range(1, len(V) - 1)], np.stack([V@s, V@fall], 1)/m.TILE, tone*dice.uniform(.94, 1.06))
    if flat: return
    u = V@s
    for q in np.arange(u.min() + first, u.max(), pitch):
        cut = []
        for i in range(len(V)):
            j = (i + 1) % len(V)
            if (u[i] - q)*(u[j] - q) < 0: cut.append(V[i] + (V[j] - V[i])*(q - u[i])/(u[j] - u[i]))
        if len(cut) != 2 or np.linalg.norm(cut[0] - cut[1]) < .4: continue
        a, b = cut; h = n*.035; e = s*.012; W = np.array([a - e, b - e, a - e + h, b - e + h, a + e + h, b + e + h, a + e, b + e]); N = [-s, -s, -s + n, -s + n, s + n, s + n, s, s]
        m.put(mat, flat3(W), flat3(N), [[0, 1, 3], [0, 3, 2], [2, 3, 5], [2, 5, 4], [4, 5, 7], [4, 7, 6]] + ENDS, np.zeros((8, 2)), tone*.95)


def hip(x0, x1, y0, y1, z, rise, tone, gable=(), **k):
    """Four slopes over an oblong. gable: the sides ('w', 'e', 's', 'n') where the ridge runs through to the edge."""
    w, d = x1 - x0, y1 - y0; g = min(w, d)/2; A, B, C, D = (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)
    if w >= d: E, F = (x0 + (0 if 'w' in gable else g), (y0 + y1)/2, z + rise), (x1 - (0 if 'e' in gable else g), (y0 + y1)/2, z + rise); S = [A, B, F, E], [B, C, F], [C, D, E, F], [D, A, E]
    else: E, F = ((x0 + x1)/2, y0 + (0 if 's' in gable else g), z + rise), ((x0 + x1)/2, y1 - (0 if 'n' in gable else g), z + rise); S = [A, B, E], [B, C, F, E], [C, D, F], [D, A, E, F]
    for p in S: slope(p, tone, **k)
