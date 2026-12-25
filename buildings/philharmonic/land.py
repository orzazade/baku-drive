"""How the land lies round the hall, as the photographs show it: level at the entrance, falling along Niyazi street and to the back."""
import numpy as np


def land(x, y):
    """Height of the paving in metres; 0 is the paving at the entrance."""
    x, y = np.asarray(x, float), np.asarray(y, float); return -np.interp(y, [-30, -12, 18, 38, 43, 60, 73], [0, .9, 2.1, 4.6, 5.0, 6.1, 8.1])*np.where(y > -11, 1., np.clip((x - 8)/22, 0, 1))


def sheet(far=1500.):
    """The land as corners and triangles."""
    x, y = np.meshgrid(np.r_[-far, np.arange(-90, 91, 6.), far], np.r_[-far, np.arange(-120, 121, 4.), far]); n = x.shape[1]; q = np.array([(i*n + j, i*n + j + 1, i*n + n + j + 1, i*n + n + j) for i in range(x.shape[0] - 1) for j in range(n - 1)])
    return np.stack([x, y, land(x, y)], 2).reshape(-1, 3), np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
