"""How the land lies round the hall. `land` is the ground in the game, the one the walls, the dirt at the foot and the checks go by; `photo` is what the
photographs show (about 2 m higher at the back), only for test pictures that lie beside a photograph."""
import numpy as np

# measured in the game on 26 Dec 2026: metres over the model's zero at x -30, 0, 30; the last two rows carry the slope on
ROWS = np.array([(-60, -.1, -.1, -.1), (-40, -.2, -.2, -.2), (-25, -1.6, -1.2, -.6), (-15, -2.4, -2.4, -1.2), (0, -3.7, -3.6, -2.7), (30, -6.7, -6.8, -5.8), (43, -8.0, -8.1, -7.1), (75, -10.2, -10.3, -9.4)])


def land(x, y):
    """Height of the ground in metres; 0 is the paving at the entrance."""
    x, y = np.asarray(x, float), np.asarray(y, float); a, b, c = [np.interp(y, ROWS[:, 0], ROWS[:, i]) for i in (1, 2, 3)]; t = np.clip(x/30, -1, 1); return np.where(t < 0, b + (b - a)*t, b + (c - b)*t)


def photo(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); return -np.interp(y, [-30, -12, 18, 38, 43, 60, 73], [0, .9, 2.1, 4.6, 5.0, 6.1, 8.1])*np.where(y > -11, 1., np.clip((x - 8)/22, 0, 1))


def sheet(far=1500., high=land):
    """The land as corners and triangles."""
    x, y = np.meshgrid(np.r_[-far, np.arange(-90, 91, 6.), far], np.r_[-far, np.arange(-120, 121, 4.), far]); n = x.shape[1]; q = np.array([(i*n + j, i*n + j + 1, i*n + n + j + 1, i*n + n + j) for i in range(x.shape[0] - 1) for j in range(n - 1)])
    return np.stack([x, y, high(x, y)], 2).reshape(-1, 3), np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
