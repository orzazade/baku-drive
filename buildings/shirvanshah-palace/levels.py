"""How high the ground lies round the palace, over the paving of the upper court (README.md, "Levels"). The model brings its own courts; this is for the pictures and the notes."""
import numpy as np
LOW, BATH, EAST = -7.0, -10.0, -1.6          # the lower court, the ledge before the baths, the lane before the gate of Murad
SPOTS = [(-17, 24, -3.6), (-19, 40, -1.9), (6, 44, -.6), (22, 42, 1.4), (30, 28, 1.9), (40, 18, 1.6), (50, 3, -.3), (57, -6, -1.3), (57, -17, EAST), (56, -29, -2.0), (34, -43, -4.2), (8, -47, -5.6), (-12, -24, -6.8), (-30, -25, -7.4), (-42, -20, -8.0), (-54, -26, -8.6), (-62, -16, -9.4), (-68, 8, -9.6),
         (-50, 14, -9.0), (-44, 11, -7.9), (-24, 15, -5.8), (-16, 14, -4.8), (120, -20, -9), (0, -120, -14), (-140, 0, -10), (0, 140, -3), (90, 60, -4), (80, -70, -8), (-80, 60, -7), (-70, -70, -11)]
PALACE = [(.8, -21.2), (-11.9, -20.8), (-18., -20.9), (-19.7, -22.1), (-22.4, -22.2), (-35.9, -21.9), (-39.5, -15.7), (-41.4, -16.8), (-53.2, -23.4), (-58.1, -16.7), (-64.6, 6.6), (-50.2, 9.6), (-46., 8.6), (-43.3, 7.8), (-20.2, 11.55), (-15.1, 12.4), (-13.2, 13.0), (-13.7, 16.9), (-16.6, 39.1), (-7., 39.2), (18., 38.9), (36., 16.2), (54.7, -9.3), (54.2, -17.4), (53.9, -28.1), (31.4, -40.3), (8.4, -44.8)]


def inside(x, y, P):
    p = np.array(P); c = np.zeros(len(x), bool)
    for a, b in zip(p, np.roll(p, -1, 0)):
        k = (a[1] > y) != (b[1] > y); c ^= k & (x < (b[0] - a[0])*(y - a[1])/np.where(k, b[1] - a[1], 1.) + a[0])
    return c


def height(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); S = np.array(SPOTS); d = (x[:, None] - S[:, 0])**2 + (y[:, None] - S[:, 1])**2; w = 1/(d + 1)**1.6; return (w*S[:, 2]).sum(1)/w.sum(1)


def land(x, y): return np.where(inside(np.asarray(x, float), np.asarray(y, float), PALACE), -17., height(x, y))


def mesh():
    """The land as triangles, with a hole where the palace stands: for check.py."""
    g = np.concatenate([np.arange(-150, -72, 6.), np.arange(-72, 62, .75), np.arange(62, 151, 6.)]); n = len(g); x, y = [a.ravel() for a in np.meshgrid(g, g)]; V = np.stack([x, y, height(x, y)], 1)
    i = (np.arange(n - 1)[:, None]*n + np.arange(n - 1)).ravel(); Q = np.stack([i, i + 1, i + n + 1, i + n], 1); c = V[Q].mean(1); Q = Q[~inside(c[:, 0], c[:, 1], PALACE)]; return V, np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
